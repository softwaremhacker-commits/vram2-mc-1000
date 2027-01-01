#!/usr/bin/env python3
"""Simulacao/prova logica da VRAM2 - TXH + mapa U12 + RH/CH/MCS, 2 chips.

28/12/2026: U1 6264 6 KiB de tela $8000-$97FF (/Y0+/Y1+/Y2, lido pelo
MC6847) + U12 6116 2 KiB $9800-$9FFF (/Y3, nao lido pelo MC6847) com
glifos 128x12 em $9800-$9DFF e atributos (um plano) $9E00-$9FFF.
Codigo no U1 em paralelo com a fase atributo do U12; atributo e glifo
no mesmo chip leem em fases (latch U8 captura ~150 ns, mux de endereco
do U12 troca para o glifo a ~240 ns). TXH: SG4 da COL32 com CSS=1 forca
ATTR_EFF (mux/INV pelo atributo, bit7 sem efeito sobre o INV),
ignorando o flip-flop/comando magico; CSS=0 e demais modos sem TXH.
Reconstrucao 31/12/2026: TXH %010xxx1x; normal %100xxxxx;
MCS %101xxxxx (TABG 2 bits/byte, GM forcado 110 CG6/111 RG6,
CSS paleta); RH %110xxxxx (GM RG 001/011/101/111) e CH %111xxxxx
(GM CG 000/010/100/110) com TABG 1 bit/byte so p/ paleta (CSS),
GM da COL32 sem forcar (sinal RHCH=AG80*AS80).
Otimizacao 31/12/2026 (pacotes 1 e 2; selecao so COL32 + TA +
flip-flop): nenhum jumper (ATTR_EN/FONT_EN = ATTR_Q/FONT_Q da GAL
de estado, AS_C sem atributo = AS80 direto); decodes TXH/RHCH/MCS/
ATTR_EFF e FONT_SEL na GAL B, A9/A10_NF e CLK574 na GAL A, REGION
na GAL de estado; sem U24-U29/U31/U32/U41, FONT=AT mesma rede com
um pull-down por bit. Enumera GALs contra a especificacao,
drivers/alvo da CPU, fases, enderecos, TXH, decode/GM/CSS dos
hibridos, TABG, sequencia magica, contador e netlist.
"""

import itertools, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from circuit_3op import COMPS, POPULACAO

AQUI = os.path.dirname(os.path.abspath(__file__))
falhas = []
contagem = {}

def conta(nome, n=1):
    contagem[nome] = contagem.get(nome, 0) + n

def checa(cond, msg):
    if not cond:
        falhas.append(msg)
    return cond

# ---------- avaliador de equacoes .pld ----------
def ler_equacoes(nome):
    eqs = {}
    for linha in open(os.path.join(AQUI, nome), encoding="utf-8"):
        linha = linha.strip()
        if linha.upper() == "DESCRIPTION":
            break
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(:=|=)\s*(.+)$", linha)
        if m and not linha.startswith(";"):
            eqs[m.group(1)] = (m.group(2) == ":=", m.group(3).split(";")[0].strip())
    return eqs

def avaliar(expr, env):
    toks = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[/()*+]", expr)
    pos = [0]
    def espiar():
        return toks[pos[0]] if pos[0] < len(toks) else None
    def ou():
        v = e_()
        while espiar() == "+":
            pos[0] += 1; w = e_(); v = bool(v or w)
        return v
    def e_():
        v = unario()
        while espiar() == "*":
            pos[0] += 1; w = unario(); v = bool(v and w)
        return v
    def unario():
        t = espiar(); pos[0] += 1
        if t == "/":
            return not unario()
        if t == "(":
            v = ou(); pos[0] += 1
            return v
        return bool(env[t])
    return ou()

def avaliar_gal(eqs, entradas, estado=None):
    estado = estado or {}
    env = dict(entradas); env.update(estado)
    comb = {n: False for n, (reg, _) in eqs.items() if not reg}
    for _ in range(10):
        novo = {n: avaliar(eqs[n][1], {**env, **comb}) for n in comb}
        if novo == comb:
            break
        comb = novo
    prox = {n: avaliar(e, {**env, **comb}) for n, (reg, e) in eqs.items() if reg}
    return comb, prox

GAL_A = ler_equacoes("gal-controle-a.pld")
GAL_B = ler_equacoes("gal-controle-b.pld")
GAL_E = ler_equacoes("gal-estado.pld")

# ---------- especificacao ----------
def spec(attr, font, y3a, attr_phase, ms_win, ag, as80, ie, css, atb765=0b001):
    """attr/font = flip-flops ATTR_Q/FONT_Q; y3a = /Y3 ativo;
    phase_eff = /ATTR_PHASE * /MS_WIN (fase glifo, interno a GAL B);
    ag/as80/ie/css = COL32; atb765 = ATB7/6/5 da TA."""
    txh = bool(not ag and as80 and not ie and css)
    rhch = bool(ag and as80)
    mcs = bool(ag and not as80 and ie)
    attr_raw = bool(txh or attr)
    attr_eff = bool(attr_raw and not rhch and not mcs)
    phase_eff = bool(not attr_phase and not ms_win)
    alfa = (atb765 == 0b001) if attr_eff else (ag, as80, ie) == (0, 0, 1)
    return dict(txh=txh, rhch=rhch, mcs=mcs, attr_raw=attr_raw,
                attr_eff=attr_eff, phase_eff=phase_eff,
                font_addr=bool(font and not y3a and (not attr_raw or phase_eff)),
                font_sel=bool(font and alfa),
                u12_en=bool(rhch or mcs or attr_raw or font or y3a))

def gal_b(attr, font, y3n, attr_phase, ms_win, ag, as80, ie, css, atb765=0b001):
    return avaliar_gal(GAL_B, dict(
        ATTRPH=attr_phase, AG80=ag, ATTREN=attr, FONTEN=font, CSS80=css,
        Y3N=y3n, AS80=as80, IE80=ie, ATB7=(atb765 >> 2) & 1,
        ATB6=(atb765 >> 1) & 1, ATB5=atb765 & 1, MSWIN=ms_win))[0]

def fa(lin, code8):
    return (lin << 7) | (code8 & 0x7F)

# ---------- 1. GAL B contra especificacao: todas as 12 entradas ----------
for bits in itertools.product([0, 1], repeat=12):
    attr_phase, ag, attr, font, css, y3n, as80, ie, atb7, atb6, atb5, ms_win = bits
    atb765 = (atb7 << 2) | (atb6 << 1) | atb5
    s = spec(attr, font, not y3n, attr_phase, ms_win, ag, as80, ie, css, atb765)
    comb = gal_b(attr, font, y3n, attr_phase, ms_win, ag, as80, ie, css, atb765)
    conta("GAL B (U22) entradas x especificacao (decode/FONT_SEL/ATTR_EFF)")
    checa(comb["RHCH"] == s["rhch"] and comb["MCS"] == s["mcs"]
          and comb["ATTREFF"] == s["attr_eff"]
          and comb["FONTADDR"] == s["font_addr"]
          and comb["FONTSEL"] == s["font_sel"]
          and comb["U12EN"] == s["u12_en"]
          and not comb["NC19"] and not comb["NC20"]
          and not comb["NC22"] and not comb["NC23"],
          f"GAL B diverge bits={bits} comb={comb} spec={s}")

# ---------- 2. GAL A contra especificacao: todas as 10 entradas ----------
for bits in itertools.product([0, 1], repeat=10):
    y1n, y2n, y3n, wen, wedn, ap9, u12en, ap10, clkda, mspulse = bits
    comb, _ = avaliar_gal(GAL_A, dict(Y1N=y1n, Y2N=y2n, Y3N=y3n, WEN=wen,
        WEDN=wedn, AP9=ap9, U12EN=u12en, AP10=ap10, CLKDA=clkda,
        MSPULSE=mspulse))
    esp = dict(A11_64=not (y1n and y3n), A12_64=not y2n, CS2_64=bool(y3n),
               WE64N=bool(wedn or not y3n),
               A9NF=bool(ap9 or y3n), A10NF=bool(ap10 or y3n),
               CLK574=bool(clkda or mspulse), DIR245=not wen,
               CS_U12N=not u12en, WE_U12N=bool(wedn or y3n))
    conta("GAL A (U3) entradas x especificacao (A9/A10_NF, CLK574)")
    checa(comb == esp, f"GAL A diverge bits={bits} comb={comb} esp={esp}")

# ---------- 2b. GAL estado: entradas x estados contra especificacao ----------
for bits in itertools.product([0, 1], repeat=9):
    y3n, d7, d6, d5, a10, a9, d2, d1, d0 = bits
    for st in itertools.product([0, 1], repeat=4):
        s0, s1, attr_q, font_q = st
        comb, prox = avaliar_gal(GAL_E, dict(Y3N=y3n, D7=d7, D6=d6, D5=d5,
            A10=a10, A9=a9, D2=d2, D1=d1, D0=d0),
            dict(S0=s0, S1=s1, ATTR_Q=attr_q, FONT_Q=font_q))
        region = bool(not y3n and a10 and a9)
        p1 = bool(d7 and d5 and d2 and d0)
        p0 = bool(not d7 and not d5 and not d0)
        exec_ = bool(s1 and s0 and p0 and region)
        conta("GAL estado (U4) entradas x estados (REGION interno)")
        checa(comb["REGION"] == region and comb["P0"] == p0
              and comb["EXEC"] == exec_
              and not comb["NC17"] and not comb["NC18"] and not comb["NC20"]
              and prox["S0"] == bool(p1 and region)
              and prox["S1"] == bool(region and ((not s1 and s0 and p0)
                                                 or (s1 and not s0 and p1)))
              and prox["ATTR_Q"] == bool(d6 if exec_ else attr_q)
              and prox["FONT_Q"] == bool(d1 if exec_ else font_q),
              f"GAL estado diverge bits={bits} st={st} comb={comb} prox={prox}")

# ---------- 3. Sistema: flip-flops x modo COL32 x regiao x acao x fase ----------
# Regioes /Y0-/Y3 (uma ativa); acoes: varredura, CPU le, CPU escreve.
# Drivers: Dp <- U1 (/Y0-/Y2) ou 245 U7 (/Y3) ou CPU (escrita);
# AT <- U12 (U12_EN) ou 245 U7 (CPU escreve /Y3); DDc <- mux DD unico.
MODOS = [(0,0,1,0),(0,1,0,0),(0,1,0,1),(1,0,0,0),(1,0,1,0),(1,1,0,0),(1,1,1,0)]
for attr, font, col, regiao, acao, attr_phase, ms_win in itertools.product(
        [0, 1], [0, 1], MODOS, range(4), range(3), [0, 1], [0, 1]):
    ag, as80, ie, css = col
    y = [regiao == i for i in range(4)]  # /Yi ativo
    cpu_wr = acao == 2
    wen = not cpu_wr
    wedn = wen  # /WE_D acompanha /WE fora da janela de setup (modelo)
    s = spec(attr, font, y[3], attr_phase, ms_win, ag, as80, ie, css)
    gb = gal_b(attr, font, not y[3], attr_phase, ms_win, ag, as80, ie, css)
    ga, _ = avaliar_gal(GAL_A, dict(Y1N=not y[1], Y2N=not y[2], Y3N=not y[3],
        WEN=wen, WEDN=wedn, AP9=0, U12EN=gb["U12EN"], AP10=0,
        CLKDA=0, MSPULSE=0))
    conta("sistema flip-flops x modo COL32 x regiao x acao x fase")
    u1_drive = ga["CS2_64"] and wen
    u1_wr = ga["CS2_64"] and not ga["WE64N"]
    u12_drive = not ga["CS_U12N"] and wen
    u12_wr = not ga["CS_U12N"] and not ga["WE_U12N"]
    g245 = y[3]
    dp_drivers = sum([bool(u1_drive), bool(g245 and wen), bool(cpu_wr)])
    at_drivers = sum([bool(u12_drive), bool(g245 and cpu_wr)])
    checa(dp_drivers == 1, f"Dp drivers={dp_drivers} a={attr} f={font} col={col} y={regiao} acao={acao}")
    checa(at_drivers <= 1, f"AT drivers={at_drivers} a={attr} f={font} col={col} y={regiao} acao={acao}")
    if cpu_wr:
        checa((u12_wr if y[3] else u1_wr) and not (u1_wr if y[3] else u12_wr),
              f"alvo escrita y={regiao} u1={u1_wr} u12={u12_wr}")
    checa(gb["FONTADDR"] == s["font_addr"] and gb["ATTREFF"] == s["attr_eff"],
          "FONT_ADDR_U12/ATTR_EFF diverge")
    if y[3]:
        checa(not gb["FONTADDR"], "CPU /Y3 com endereco de glifo")
    if regiao < 3:
        checa((ga["A11_64"], ga["A12_64"]) == [(0,0),(1,0),(0,1)][regiao],
              f"A11/A12 regiao={regiao} {ga['A11_64']}/{ga['A12_64']}")

# ---------- 3b. Mapa: glifos $9800-$9DFF, atributos $9E00-$9FFF ----------
vistos = set()
for lin in range(12):
    for code in range(256):
        a = fa(lin, code)
        conta("FA 128x12 (linha x codigo8)")
        checa(0 <= a <= 1535 and (code & 0x7F) == (a & 0x7F)
              and lin == (a >> 7), f"FA lin={lin} code={code} -> {a}")
        vistos.add(a)
checa(vistos == set(range(1536)), "glifos nao cobrem 1536 B exatos")
for cel in range(512):
    conta("atributo plano unico $9E00-$9FFF")
    checa(0x600 + cel == 0x9E00 - 0x9800 + cel and 0x600 + cel > 1535,
          f"atributo cel={cel}")
for regiao in range(3):
    conta("tela 6KiB /Y0-/Y2")
    checa(0x8000 + regiao * 0x800 + 0x7FF <= 0x97FF, "tela fora de $8000-$97FF")

# ---------- 4. FONT_SEL na GAL B: TA x COL32 x flip-flops (sem /Y2) ----------
# ALPHA: atributo -> ATB7/6/5=0/0/1; sem atributo -> AG/AS/IE=0/0/1.
for attr, font, atb, col, css in itertools.product(
        [0, 1], [0, 1], range(256), range(8), [0, 1]):
    ag, as80, ie = (col >> 2) & 1, (col >> 1) & 1, col & 1
    s = spec(attr, font, False, 0, 0, ag, as80, ie, css, atb >> 5)
    gb = gal_b(attr, font, 1, 0, 0, ag, as80, ie, css, atb >> 5)
    conta("FONT_SEL GAL B alfa TA/COL32 x flip-flops (codigo em /Y2 tambem)")
    checa(gb["FONTSEL"] == s["font_sel"] and gb["ATTREFF"] == s["attr_eff"],
          f"FONT_SEL attr={attr} font={font} atb={atb} col={col} css={css}")

# ---------- 4b. Celula: mux modo x INV (TA x COL32, AS80 direto) ----------
for attr_eff, atb, col80, code in itertools.product(
        [0, 1], range(256), range(64), [0, 0x40, 0x80, 0xC0]):
    # mux U5/U6: S=ATTR_EFF; A=COL32 (AG,AS80,IE,GM0,GM1,GM2,CSS,INV=Dp7)
    # B=atributo (ATB7..ATB0); sem JP4, A/S sem atributo e AS80.
    modo = atb if attr_eff else col80
    inv = (atb & 1) if attr_eff else bool(code & 0x80)
    conta("celula mux modo/INV")
    if attr_eff:
        checa(modo == atb and inv == (atb & 1),
              f"mux atributo atb={atb} code={code}")
    else:
        checa(inv == bool(code & 0x80), f"INV sem atributo code={code}")

# ---------- 4c. TXH: decode SG4+CSS na GAL B, fonte, plano, saida ----------
def txh_decode(ag, as80, ie, css):
    return bool(not ag and as80 and not ie and css)

for ag, as80, ie, css, attr in itertools.product([0, 1], repeat=5):
    conta("TXH decode COL32 na GAL B (16 combinacoes x flip-flop)")
    gb = gal_b(attr, 0, 1, 0, 0, ag, as80, ie, css)
    s = spec(attr, 0, False, 0, 0, ag, as80, ie, css)
    checa(gb["ATTREFF"] == s["attr_eff"]
          and (not txh_decode(ag, as80, ie, css) or gb["ATTREFF"]),
          f"TXH decode {(ag, as80, ie, css)} attr={attr}")
for nome, col in [("SG4 CSS=0", (0,1,0,0)), ("alfa interno CSS=1", (0,0,0,1)),
                  ("alfa externo CSS=1", (0,0,1,1)), ("semigrafico CSS=1", (0,1,1,1)),
                  ("grafico CSS=1", (1,0,0,1)), ("grafico2 CSS=1", (1,1,0,1))]:
    conta("TXH ausente fora de SG4+CSS=1")
    checa(not txh_decode(*col), f"TXH indevido em {nome}")
    checa(not gal_b(0, 0, 1, 0, 0, *col)["ATTREFF"],
          f"ATTR_EFF indevido em {nome} sem flip-flop")
# TXH forca atributo ignorando flip-flop/comando; fonte por celula
# alfa do atributo se FONT_Q; fases: captura, depois glifo.
for attr, font, phase, atb in itertools.product([0,1],[0,1],[0,1],range(256)):
    gb = gal_b(attr, font, 1, not phase, 0, 0, 1, 0, 1, atb >> 5)
    conta("TXH atributo forcado x fonte x fase")
    checa(gb["ATTREFF"] and gb["U12EN"], "TXH sem atributo/U12")
    checa(gb["FONTADDR"] == bool(font and phase),
          f"TXH fase glifo font={font} phase={phase}")
    checa(gb["FONTSEL"] == bool(font and (atb >> 5) == 0b001),
          "TXH FONT_SEL pela celula alfa do atributo")
# plano unico (GAL A A9/A10_NF) e CPU /Y3 com endereco proprio
for ap9, ap10, clkda, mspulse in itertools.product([0,1], repeat=4):
    ga, _ = avaliar_gal(GAL_A, dict(Y1N=1, Y2N=1, Y3N=1, WEN=1, WEDN=1,
        AP9=ap9, U12EN=0, AP10=ap10, CLKDA=clkda, MSPULSE=mspulse))
    conta("plano unico varredura $9E00 + CLK574 (GAL A)")
    checa(ga["A9NF"] and ga["A10NF"] and ga["CLK574"] == bool(clkda or mspulse),
          "varredura fora do plano $9E00 ou CLK574 diverge")
    ga, _ = avaliar_gal(GAL_A, dict(Y1N=1, Y2N=1, Y3N=0, WEN=1, WEDN=1,
        AP9=ap9, U12EN=1, AP10=ap10, CLKDA=clkda, MSPULSE=mspulse))
    gb = gal_b(1, 1, 0, 0, 0, 0, 0, 1, 0)
    conta("CPU /Y3 endereco glifo/atributo")
    checa(ga["A9NF"] == bool(ap9) and ga["A10NF"] == bool(ap10)
          and not gb["FONTADDR"], "CPU /Y3 sem endereco proprio")
seq = [(0,1,0,1),(0,1,0,0),(0,1,0,1),(1,0,0,1),(0,1,0,1),(0,0,1,1)]
esperado = [1,0,1,0,1,0]
for col, esp in zip(seq, esperado):
    conta("TXH saida/reentrada sem estado residual")
    checa(txh_decode(*col) == bool(esp), f"TXH sequencia {col}")
    checa(gal_b(0, 0, 1, 0, 0, *col)["ATTREFF"] == bool(esp),
          f"ATTR_EFF sequencia {col} sem flip-flop")

# ---------- 4d. Decode hibrido na GAL B: normal/MCS/RH/CH/TXH ----------
def graf_decode(ag, as80, ie, css=0):
    if txh_decode(ag, as80, ie, css):
        return "TXH"
    if not ag:
        return None
    return {(0, 0): "normal", (0, 1): "MCS",
            (1, 0): "RH", (1, 1): "CH"}[(as80, ie)]

for ag, as80, ie, css, attr in itertools.product([0, 1], repeat=5):
    conta("decode COL32 normal/MCS/RH/CH/TXH na GAL B")
    modo = graf_decode(ag, as80, ie, css)
    gb = gal_b(attr, 0, 1, 0, 0, ag, as80, ie, css)
    checa(gb["RHCH"] == (modo in ("RH", "CH")),
          f"RHCH {(ag, as80, ie, css)} -> {modo}")
    checa(gb["MCS"] == (modo == "MCS"),
          f"MCS {(ag, as80, ie, css)} -> {modo}")
    if modo in ("RH", "CH", "MCS"):
        checa(not gb["ATTREFF"], f"ATTR_EFF nao suprimido em {modo}")
    if modo == "TXH":
        checa(gb["ATTREFF"], "TXH sem ATTR_EFF")

# Modelo GM/CSS espelhando a fiacao: mux U5/U6 (ATTR_EFF), U30
# (CSS_TA, S=RHCH), U36 direto no U39 (S=MCS, sem U41/GM_FORCE).
def gm_css(ag, as80, ie, gm80, css80, tabg_bit, par, attr_en=0,
           atb_gm=0, atb_css=0):
    rhch = bool(ag and as80)
    mcs = bool(ag and not as80 and ie)
    txh = txh_decode(ag, as80, ie, css80)
    attr_eff = bool((txh or attr_en) and not rhch and not mcs)
    gm_mux = atb_gm if attr_eff else gm80
    css_mux = atb_css if attr_eff else css80
    css_ta = tabg_bit if rhch else css_mux          # U30
    if mcs:                                         # U39 lado B (U36 direto)
        return (0b110 | (par >> 1)), (par & 1), mcs, attr_eff
    return gm_mux, css_ta, mcs, attr_eff            # U39 lado A

# ---------- 4e. RH/CH: TABG 1 bit/byte, paleta (CSS), GM da COL32 ----------
vistos = set()
for indice in range(6144):
    conta("TABG RH/CH bit por byte de tela 6KiB")
    tabg = indice >> 3
    bit = indice & 7
    checa(0 <= tabg < 768 and 0x9800 + tabg <= 0x9AFF, f"TABG indice={indice}")
    ap = indice & 0x7FF
    a11 = 1 if 2048 <= indice < 4096 else 0
    a12 = 1 if indice >= 4096 else 0
    ua = (ap >> 3) | (a11 << 8) | (a12 << 9)
    checa(ua == tabg and (ap & 7) == bit, f"TABG sinais indice={indice} ua={ua}")
    vistos.add(tabg)
checa(vistos == set(range(768)), "TABG RH/CH nao cobre 768 B exatos")
for tela in (1024, 1536, 2048, 3072, 6144):
    conta("TABG RH/CH tamanho por tela")
    checa(tela // 8 == {1024: 128, 1536: 192, 2048: 256,
                        3072: 384, 6144: 768}[tela]
          and 0x9800 + tela // 8 - 1 <= 0x9AFF, f"TABG RH/CH tela {tela}")
for rhch, tabg_bit, css_mux, attr_raw in itertools.product([0, 1], repeat=4):
    conta("RH/CH CSS_TA/ATTR_EFF")
    css_ta = tabg_bit if rhch else css_mux
    checa(css_ta == (tabg_bit if rhch else css_mux), "CSS_TA RH/CH")
    # RHCH=AG*AS: com AG=AS=rhch e ATTR_EN=attr_raw, ATTR_EFF suprimido
    gb = gal_b(attr_raw, 0, 1, 0, 0, rhch, rhch, 0, 0)
    checa(gb["ATTREFF"] == bool(attr_raw and not rhch),
          "ATTR_EFF suprimido no RH/CH (GAL B)")
for nome, ie, gms in (("RH", 0, (0b001, 0b011, 0b101, 0b111)),
                      ("CH", 1, (0b000, 0b010, 0b100, 0b110))):
    for gm80, tabg_bit, css80, attr_en in itertools.product(
            gms, [0, 1], [0, 1], [0, 1]):
        conta(f"{nome}1/2/3/6 GM da COL32, CSS da TABG")
        gm, css, forca, attr_eff = gm_css(1, 1, ie, gm80, css80,
                                          tabg_bit, 0, attr_en)
        checa(gm == gm80 and css == tabg_bit and not forca
              and not attr_eff,
              f"{nome} gm80={gm80:03b} tabg={tabg_bit} -> GM={gm:03b} CSS={css}")
conta("areas TABG/glifos/atributos")
checa(0x9AFF < 0x9B00 <= 0x9DFF < 0x9E00, "TABG RH/CH invade atributos")
checa(1536 - 768 == 768, "sobra da area de glifos != 768 B")

# ---------- 4f. MCS: pares TABG, CG6/RG6, paleta ----------
for par in range(4):
    conta("MCS par TABG -> GM110/111 e paleta")
    gm, css, forca, _ = gm_css(1, 0, 1, 0, 0, 0, par)
    esp = [(0b110, 0), (0b110, 1), (0b111, 0), (0b111, 1)][par]
    checa((gm, css) == esp and forca, f"MCS par={par:02b} -> {(gm, css)}")
vistos = set()
for indice in range(6144):
    conta("TABG MCS par por byte lido 6KiB")
    tabg = indice >> 2
    par_pos = indice & 3
    checa(0 <= tabg < 1536 and 0x9800 + tabg <= 0x9DFF, f"MCS TABG {indice}")
    ap = indice & 0x7FF
    a11 = 1 if 2048 <= indice < 4096 else 0
    a12 = 1 if indice >= 4096 else 0
    ua = (ap >> 2) | (a11 << 9) | (a12 << 10)
    checa(ua == tabg and (ap & 3) == par_pos, f"MCS sinais {indice} ua={ua}")
    vistos.add(tabg)
checa(vistos == set(range(1536)), "TABG MCS nao cobre 1536 B")
for tela in (1024, 1536, 2048, 3072, 6144):
    conta("TABG MCS tamanho por tela")
    checa(tela // 4 == {1024: 256, 1536: 384, 2048: 512,
                        3072: 768, 6144: 1536}[tela]
          and 0x9800 + tela // 4 - 1 <= 0x9DFF, f"TABG MCS tela {tela}")

# ---------- 4g. GM/CSS por modo, todas as combinacoes ----------
for ag, as80, ie, gm80, css80, tabg_bit, par, attr_en, atb_gm, atb_css in \
        itertools.product([0, 1], [0, 1], [0, 1], range(8), [0, 1],
                          [0, 1], range(4), [0, 1], range(8), [0, 1]):
    conta("GM/CSS por modo (normal/MCS/RH/CH/TXH x COL32 x TABG)")
    modo = graf_decode(ag, as80, ie, css80)
    gm, css, forca, attr_eff = gm_css(ag, as80, ie, gm80, css80,
                                      tabg_bit, par, attr_en,
                                      atb_gm, atb_css)
    if modo in ("RH", "CH"):
        esp = (gm80, tabg_bit, False)
    elif modo == "MCS":
        esp = (0b110 | (par >> 1), par & 1, True)
    elif attr_eff:
        esp = (atb_gm, atb_css, False)
    else:
        esp = (gm80, css80, False)
    checa((gm, css, forca) == esp,
          f"modo={modo} col=({ag},{as80},{ie},GM{gm80:03b},CSS{css80}) "
          f"tabg={tabg_bit} par={par:02b} attr={attr_en} "
          f"-> GM={gm:03b} CSS={css} forca={forca} esp={esp}")
    if modo in ("RH", "CH", "MCS"):
        checa(not attr_eff, f"ATTR_EFF nao suprimido em {modo}")

# ---------- 5. Sequencia magica (REGION interno; bits PG/MAP ignorados) ----------
def escrita(estado, byte, regiao=True):
    ent = dict(Y3N=not regiao, A10=regiao, A9=regiao,
               D7=(byte >> 7) & 1, D6=(byte >> 6) & 1, D5=(byte >> 5) & 1,
               D2=(byte >> 2) & 1, D1=(byte >> 1) & 1, D0=byte & 1)
    return avaliar_gal(GAL_E, ent, estado)[1]

for cmd in range(256):
    est = dict(S0=False, S1=False, ATTR_Q=False, FONT_Q=False)
    for b in (0xA5, 0x5A, 0xA5, cmd):
        est = escrita(est, b)
    conta("sequencia magica bytes de comando (bits 4/3/2 ignorados)")
    if cmd & 0xA1 == 0:
        checa(est["ATTR_Q"] == bool(cmd & 0x40)
              and est["FONT_Q"] == bool(cmd & 0x02)
              and not est["S0"] and not est["S1"],
              f"comando ${cmd:02X} -> {est}")
    else:
        checa(not est["ATTR_Q"] and not est["FONT_Q"],
              f"comando invalido ${cmd:02X} executou -> {est}")
est = dict(S0=False, S1=False, ATTR_Q=False, FONT_Q=False)
est = escrita(est, 0xA5); est = escrita(est, 0xA5, regiao=False)
conta("sequencia magica fora da regiao")
checa(not est["S0"] and not est["S1"], f"fora da regiao avancou {est}")
for y3n, a10, a9 in itertools.product([0, 1], repeat=3):
    comb, _ = avaliar_gal(GAL_E, dict(Y3N=y3n, A10=a10, A9=a9, D7=0, D6=0,
        D5=0, D2=0, D1=0, D0=0), dict(S0=0, S1=0, ATTR_Q=0, FONT_Q=0))
    conta("REGION interno GAL estado (/Y3 x A'10 x A'9)")
    checa(comb["REGION"] == bool(not y3n and a10 and a9),
          f"REGION y3n={y3n} a10={a10} a9={a9}")

# ---------- 6. Contador de linha 74HCT161 (modelo, premissa declarada) ----------
class C161:
    def __init__(self): self.q = 0
    def borda(self, load_n, preset=0):
        self.q = preset if not load_n else (self.q + 1) & 0xF
    def clear(self): self.q = 0

c = C161(); c.clear()
sequencia = []
c.borda(load_n=False)
for linha in range(12):
    sequencia.append(c.q)
    c.borda(load_n=True)
conta("contador linha fileira 0-11")
checa(sequencia == list(range(12)), f"LIN fileira {sequencia}")
c.clear(); conta("contador linha clear /FS")
checa(c.q == 0, "clear /FS falhou")

# ---------- 7. Netlist circuit_3op.py ----------
redes = {}
for ref, comp in COMPS.items():
    for pino, rede in comp["pins"].items():
        if rede:
            redes.setdefault(rede, []).append(f"{ref}.{pino}")
conta("netlist componentes", len(COMPS))
for rede, pinos in sorted(redes.items()):
    if rede not in ("+5V", "GND", "S0", "S1", "P0"):
        checa(len(pinos) >= 2, f"rede solta {rede}: {pinos}")
for i in range(8):
    checa(f"DDm{i}" in redes and f"DDc{i}" in redes, f"DD{i} mae/chip ausente")
checa(COMPS["U16"]["pins"]["1"] == "FONT_SEL"
      and COMPS["U17"]["pins"]["1"] == "FONT_SEL", "mux DD sem FONT_SEL")
checa(COMPS["U16"]["pins"]["15"] == "GND"
      and COMPS["U17"]["pins"]["15"] == "GND", "/G mux DD != GND (sem branco)")
checa(COMPS["U5"]["pins"]["1"] == "ATTR_EFF"
      and COMPS["U6"]["pins"]["1"] == "ATTR_EFF", "mux modo sem ATTR_EFF")
checa(COMPS["U5"]["pins"]["5"] == "AS80", "AS sem atributo != AS80 direto (JP4)")
checa(COMPS["U6"]["pins"]["14"] == "Dp7"
      and COMPS["U6"]["pins"]["13"] == "ATB0", "mux INV: A=Dp7 B=ATB0")
checa("6264" in COMPS["U1"]["value"] and COMPS["U1"]["pins"]["2"] == "A12_64"
      and COMPS["U1"]["pins"]["23"] == "A11_64"
      and COMPS["U1"]["pins"]["26"] == "CS2_64", "U1 6264 6KiB A11/A12/CS2")
checa("U2" not in COMPS and "U21" not in COMPS, "U2/U21 deveriam sair (2 chips)")
checa("6116" in COMPS["U12"]["value"] and "70ns" in COMPS["U12"]["value"]
      and COMPS["U12"]["pins"]["18"] == "nCS_U12"
      and COMPS["U12"]["pins"]["1"] == "UA7_F"
      and COMPS["U12"]["pins"]["19"] == "UA10_F"
      and not COMPS["U12"]["dnp"], "U12 6116 70ns glifos/atributos endereco UA")
checa(COMPS["U7"]["pins"]["19"] == "nY3", "245 U12 /G=/Y3 fio direto")
# otimizacao estrutural: sem jumpers, sem gates de decode, sem U41
checa(not any(r.startswith("JP") for r in COMPS), "jumper remanescente")
for ref in ("U24", "U25", "U26", "U27", "U28", "U29", "U31", "U32", "U41"):
    checa(ref not in COMPS, f"{ref} deveria sair na otimizacao")
for rede in ("FONT0", "FONT_SEL_RAW", "ATTR_EFF_RAW", "GM_FORCE", "AS_SRC",
             "PG0", "PG1", "MODE0", "MODE1", "FMT8", "REGION_IN", "nMCS",
             "nRHCH", "TXH", "CSS_IN", "GM0_IN", "ALPHA", "PHASE_EFF",
             "FONT_PHASE", "nMS_WIN", "ATTR_Q", "FONT_Q", "MAP_Q"):
    checa(rede not in redes, f"rede extinta remanescente: {rede}")
checa(COMPS["U4"]["pins"]["16"] == "ATTR_EN"
      and COMPS["U4"]["pins"]["19"] == "FONT_EN"
      and COMPS["U4"]["pins"]["21"] == "REGION"
      and COMPS["U4"]["pins"]["2"] == "nY3"
      and COMPS["U4"]["pins"]["6"] == "Ap10"
      and COMPS["U4"]["pins"]["7"] == "Ap9",
      "GAL estado: ATTR/FONT direto + REGION interno")
checa(COMPS["U22"]["pins"]["2"] == "AG80" and COMPS["U22"]["pins"]["7"] == "AS80"
      and COMPS["U22"]["pins"]["8"] == "IE80"
      and COMPS["U22"]["pins"]["5"] == "CSS80"
      and COMPS["U22"]["pins"]["14"] == "RHCH"
      and COMPS["U22"]["pins"]["16"] == "MCS"
      and COMPS["U22"]["pins"]["18"] == "FONT_SEL"
      and COMPS["U22"]["pins"]["21"] == "ATTR_EFF"
      and "ATF22V10C-7" in COMPS["U22"]["value"],
      "GAL B -7: COL32 direto, RHCH/MCS/FONT_SEL/ATTR_EFF")
checa(COMPS["U3"]["pins"]["18"] == "A9_NF" and COMPS["U3"]["pins"]["19"] == "A10_NF"
      and COMPS["U3"]["pins"]["20"] == "CLK574"
      and COMPS["U3"]["pins"]["6"] == "Ap9" and COMPS["U3"]["pins"]["8"] == "Ap10",
      "GAL A: A9/A10_NF + CLK574")
for i in range(8):
    # FONT=AT mesma rede no mux DD; um pull-down por bit
    checa(COMPS["U16" if i < 4 else "U17"]["pins"][str((3, 6, 10, 13)[i % 4])] == f"AT{i}",
          f"mux DD bit {i} B != AT{i}")
    checa(POPULACAO[f"R41{i+1}"] == "B123"
          and COMPS[f"R41{i+1}"]["pins"] == {"1": f"AT{i}", "2": "GND"},
          f"pull-down AT bit {i} unico")
    checa(f"R21{i+1}" not in COMPS and f"R40{i+1}" not in COMPS,
          f"resistor FONT/AT nao fundido bit {i}")
checa(all(POPULACAO[r] == "B123" for r in COMPS
          if r not in ("R305", "R306", "R307", "R308")),
      "populacao unica (so preset alternativo DNP)")
# graus: ACT no caminho critico, HCT com fabricante fora dele
for ref in ("U5","U6","U8","U10","U13","U14","U15","U16","U17",
            "U30","U33","U34","U35","U36","U37","U38","U39","U40"):
    checa("74ACT" in COMPS[ref]["value"] and "TI SN74ACT" in COMPS[ref]["value"]
          and COMPS[ref]["lib"] == "Package_SO", f"{ref} deveria ser ACT TI SOIC")
for ref in ("U7","U9","U11","U23"):
    checa("74HCT" in COMPS[ref]["value"] and "TI SN74HCT" in COMPS[ref]["value"]
          and COMPS[ref]["lib"] == "Package_SO", f"{ref} deveria ser HCT TI SOIC")
checa(COMPS["U30"]["pins"]["1"] == "RHCH"
      and [COMPS["U30"]["pins"][p] for p in ("2", "3", "4")] == ["UA8_M", "A11_64", "UA8"]
      and [COMPS["U30"]["pins"][p] for p in ("14", "13", "12")] == ["CSS_MUX", "TABG_BIT", "CSS_TA"],
      "U30 RH/CH UA8/CSS_TA")
checa(COMPS["U33"]["pins"]["11"] == "TABG_BIT"
      and [COMPS["U33"]["pins"][p] for p in ("3", "1", "2")] == ["Ap0", "Ap1", "Ap2"]
      and [COMPS["U33"]["pins"][p] for p in ("7", "6", "5", "4")] == ["AT0", "AT1", "AT2", "AT3"],
      "U33 151 bit TABG")
checa([COMPS["U34"]["pins"][p] for p in ("2", "3", "4")] == ["UA0_M", "Ap3", "UA0"]
      and [COMPS["U35"]["pins"][p] for p in ("14", "13", "12")] == ["UA7_M", "Ap10", "UA7"],
      "U34/U35 endereco TABG")
checa(COMPS["U34"]["pins"]["1"] == "RHCH" and COMPS["U35"]["pins"]["1"] == "RHCH"
      and all(COMPS[r]["pins"]["1"] == "MCS" for r in ("U37", "U38", "U39", "U40")),
      "selects RHCH/MCS da GAL B (U39 S=MCS, sem GM_FORCE)")
for ref in ("U13", "U14", "U15"):
    checa(COMPS[ref]["pins"]["1"] == "FONT_ADDR_U12", f"{ref} S != FONT_ADDR_U12")
checa([COMPS["U15"]["pins"][p] for p in ("5", "6", "7")] == ["A9_NF", "LIN2", "UA9_M"]
      and [COMPS["U15"]["pins"][p] for p in ("11", "10", "9")] == ["A10_NF", "LIN3", "UA10_M"],
      "U15 A9/A10_NF x LIN2/LIN3")
checa([COMPS["U10"]["pins"][p] for p in ("1", "2", "3")] == ["DA0_D150", "DA0_D240", "CLK_DA"]
      and [COMPS["U10"]["pins"][p] for p in ("4", "5", "6")] == ["DA0", "DA0_D240", "ATTR_PHASE"]
      and [COMPS["U10"]["pins"][p] for p in ("9", "10", "8")] == ["nMS", "nMS_D240", "MS_WIN"]
      and [COMPS["U10"]["pins"][p] for p in ("12", "13", "11")] == ["nMS_D150", "nMS_D240", "MS_PULSE"],
      "U10 XOR unico: CLK_DA/ATTR_PHASE/MS_WIN/MS_PULSE")
checa(COMPS["U22"]["pins"]["1"] == "ATTR_PHASE"
      and COMPS["U22"]["pins"]["13"] == "MS_WIN"
      and COMPS["U22"]["pins"]["15"] == "FONT_ADDR_U12", "GAL B fase/FONT_ADDR")
checa(COMPS["U36"]["pins"]["3"] == "MCS_CSS"
      and COMPS["U36"]["pins"]["9"] == "MCS_GM0"
      and [COMPS["U36"]["pins"][p] for p in ("14", "15")] == ["Ap0", "Ap1"],
      "U36 153 pares MCS (MCS_GM0=bit alto, MCS_CSS=bit baixo)")
checa([COMPS["U39"]["pins"][p] for p in ("2", "3", "4")] == ["GM0_MUX", "MCS_GM0", "GM0_C"]
      and [COMPS["U39"]["pins"][p] for p in ("5", "6", "7")] == ["GM1_MUX", "+5V", "GM1_C"]
      and [COMPS["U39"]["pins"][p] for p in ("11", "10", "9")] == ["GM2_MUX", "+5V", "GM2_C"]
      and [COMPS["U39"]["pins"][p] for p in ("14", "13", "12")] == ["CSS_TA", "MCS_CSS", "CSS_C"],
      "U39 S=MCS: GM0/CSS direto do U36 (sem U41), GM1=GM2=+5V")
checa(not any(any(k in rede for k in ("GR8", "MCS8", "HGR8"))
              for rede in redes), "rede com nome extinto na netlist")
conta("netlist redes", len(redes))

# ---------- relatorio ----------
linhas = ["VRAM2 TXH + mapa U12 + RH/CH/MCS, 2 chips, logica otimizada - simulacao (sim_3op.py)",
          "Preparado por Marcelo Coelho Silva.", ""]
total = 0
for nome, n in contagem.items():
    linhas.append(f"- {nome}: {n} casos")
    total += n
linhas.append(f"- TOTAL: {total} casos, {len(falhas)} falhas")
if falhas:
    linhas.append("")
    linhas.append("FALHAS:")
    linhas += [f"  {f}" for f in falhas[:50]]
else:
    linhas.append("")
    linhas.append("0 falhas: 2 chips (U1 6264 6 KiB tela $8000-$97FF, "
                  "U12 6116 70ns glifos 128x12 $9800-$9DFF + atributos "
                  "$9E00-$9FFF um plano), sem dois drivers em Dp/AT "
                  "(FONT=AT mesma rede, DDc mux unico), alvo unico da "
                  "CPU por regiao, codigo (U1) em paralelo com a fase "
                  "atributo e glifo na fase seguinte do mesmo U12 "
                  "(latch U8), FA 128x12=1536 exato, FONT_SEL na GAL B "
                  "sem buffers e sem mascara /Y2, INV=Dp7 sem atributo "
                  "e ATB0 com atributo/TXH, sequencia magica (bits "
                  "PG/MAP ignorados e nao armazenados, REGION interno "
                  "na GAL de estado) e contador de linha. Selecao so "
                  "COL32 + TA + flip-flops ATTR_Q/FONT_Q: nenhum "
                  "jumper, AS80 direto sem atributo. TXH: decode "
                  "SG4+CSS=1 exato na GAL B, SG4 CSS=0 e demais modos "
                  "sem TXH, atributo forcado ignorando flip-flop/"
                  "comando, fonte por celula alfa do atributo em "
                  "fases, plano unico e saida sem estado residual. "
                  "Decode COL32: TXH %010xxx1x, normal %100xxxxx, "
                  "MCS %101xxxxx, RH %110xxxxx, CH %111xxxxx, todos "
                  "na GAL B (sem U31/U32); RH/CH TABG 768 B "
                  "$9800-$9AFF, 1 bit por byte de tela de 6 KiB "
                  "selecionando so a paleta (CSS via CSS_TA/U30), GM "
                  "da COL32 sem forcar -- RH1/2/3/6 GM 001/011/101/111, "
                  "CH1/2/3/6 GM 000/010/100/110; ATTR_EFF suprimido, "
                  "glifos sobrescritos por desenho e atributos "
                  "$9E00-$9FFF intactos. MCS: 2 bits TABG por byte "
                  "lido, 1536 B $9800-$9DFF na tela de 6 KiB, par "
                  "00=CG6 paleta1 01=CG6 paleta2 10=RG6 paleta1 "
                  "11=RG6 paleta2 (GM 110/111, CSS 0/1; U39 S=MCS, "
                  "GM0/CSS direto do U36, sem U41/GM_FORCE).")
    linhas.append("Fora do modelo (osciloscopio): instante de amostragem de DD "
                  "pelo MC6847, fase real RP/HS do contador, DA0//MS na "
                  "primeira celula, atrasos RC reais das fases.")
texto = "\n".join(linhas) + "\n"
open(os.path.join(AQUI, "SIMULACAO.txt"), "w", encoding="utf-8").write(texto)
print(texto, end="")
sys.exit(1 if falhas else 0)
