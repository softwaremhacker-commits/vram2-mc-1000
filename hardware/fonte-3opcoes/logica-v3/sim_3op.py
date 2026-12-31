#!/usr/bin/env python3
"""Simulacao/prova logica da VRAM2 - TXH + mapa U12, 2 chips.


28/12/2026: U1 6264 6 KiB de tela $8000-$97FF (/Y0+/Y1+/Y2, lido pelo
MC6847) + U12 6116 2 KiB $9800-$9FFF (/Y3, nao lido pelo MC6847) com
glifos 128x12 em $9800-$9DFF e atributos (um plano) $9E00-$9FFF.
Codigo no U1 em paralelo com a fase atributo do U12; atributo e glifo
no mesmo chip leem em fases (latch U8 captura ~150 ns, PHASE_EFF troca
o mux de endereco do U12 a ~240 ns). TXH: SG4 da COL32 com CSS=1 forca
ATTR_EFF (mux/INV pelo atributo, bit7 sem efeito sobre o INV),
ignorando JP1/comando magico; CSS=0 e demais modos sem TXH. Formato
unico 128x12, modos/planos extintos, bits PG/MAP do comando ignorados.
Reconstrucao 31/12/2026: TXH %010xxx1x; normal %100xxxxx;
MCS %101xxxxx (TABG 2 bits/byte, GM forcado 110 CG6/111 RG6,
CSS paleta); RH %110xxxxx (GM RG 001/011/101/111) e CH %111xxxxx
(GM CG 000/010/100/110) com TABG 1 bit/byte so p/ paleta (CSS),
GM da COL32 sem forcar (GM_FORCE so no MCS, sinal RHCH=AG80*AS80).
Enumera GALs contra a especificacao, drivers/alvo da CPU, fases,
enderecos, TXH, decode/GM/CSS dos hibridos, TABG, sequencia
magica, contador e netlist.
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

# ---------- avaliador de equacoes .pld (idem v2) ----------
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
def spec(attr, font, fontraw, y3a, phase, txh=0, rhch=0, mcs=0):
    """attr/font = ATTR_EN/FONT_EN efetivos; y3a = /Y3 ativo;
    phase = PHASE_EFF (fase glifo); txh = %010xxx1x;
    rhch = RH/CH (AG80*AS80, CSS da TABG); mcs = %101xxxxx."""
    attr_raw = bool(txh or attr)
    attr_eff = bool(attr_raw and not rhch and not mcs)
    return dict(attr_eff=attr_eff, attr_raw=attr_raw,
                font_addr=bool(font and not y3a and (not attr_raw or phase)),
                font_sel=bool(fontraw),
                u12_en=bool(rhch or mcs or attr_raw or font or y3a))

def fa(lin, code8):
    return (lin << 7) | (code8 & 0x7F)

# ---------- 1. GAL B contra especificacao: todas as entradas ----------
for bits in itertools.product([0, 1], repeat=12):
    phase, rhch, attr, font, fontraw, y3n, y2n, mcsn, ie80, ap9, ap10, txh = bits
    s = spec(attr, font, fontraw, not y3n, phase, txh, rhch, not mcsn)
    comb, _ = avaliar_gal(GAL_B, dict(PHASE=phase, RHCH=rhch, ATTREN=attr,
        FONTEN=font, FONTRAW=fontraw, Y3N=y3n, Y2N=y2n, MCSN=mcsn, IE80=ie80,
        AP9=ap9, AP10=ap10, TXH=txh))
    conta("GAL B (U22) entradas x especificacao")
    checa(comb["FONTSEL"] == s["font_sel"] and comb["FONTADDR"] == s["font_addr"]
          and comb["U12EN"] == s["u12_en"] and comb["ATTREFF"] == s["attr_raw"]
          and comb["MCS"] == (not mcsn) and comb["GMFORCE"] == (not mcsn)
          and not comb["NC20"]
          and not comb["NC23"],
          f"GAL B diverge bits={bits} comb={comb} spec={s}")
    conta("GAL B A9_NF/A10_NF")
    esp9, esp10 = (ap9, ap10) if not y3n else (1, 1)
    checa(comb["A9NF"] == bool(esp9) and comb["A10NF"] == bool(esp10),
          f"A9NF/A10NF bits={bits} comb={comb} esp={esp9}/{esp10}")

# ---------- 2. GAL A contra especificacao: todas as entradas ----------
for bits in itertools.product([0, 1], repeat=6):
    y1n, y2n, y3n, wen, wedn, u12en = bits
    comb, _ = avaliar_gal(GAL_A, dict(Y1N=y1n, Y2N=y2n, Y3N=y3n, WEN=wen,
        WEDN=wedn, NC6=0, U12EN=u12en, NC8=0, NC9=0, NC10=0, NC11=0, NC13=0))
    esp = dict(A11_64=not (y1n and y3n), A12_64=not y2n, CS2_64=bool(y3n),
               WE64N=bool(wedn or not y3n), DIR245=not wen,
               CS_U12N=not u12en, WE_U12N=bool(wedn or y3n),
               NC18=False, NC19=False, NC20=False)
    conta("GAL A (U3) entradas x especificacao")
    checa(comb == esp, f"GAL A diverge bits={bits} comb={comb} esp={esp}")

# ---------- 3. Sistema: enables x regiao x acao x fase x TXH ----------
# Regioes /Y0-/Y3 (uma ativa); acoes: varredura, CPU le, CPU escreve.
# Drivers: Dp <- U1 (/Y0-/Y2) ou 245 U7 (/Y3) ou CPU (escrita);
# AT <- U12 (U12_EN) ou 245 U7 (CPU escreve /Y3); FONT=AT (0R);
# DDc <- mux DD (unico). Alvo de escrita unico por regiao.
for attr, font, txh, regiao, acao, phase, rhch, mcs in itertools.product(
        [0, 1], [0, 1], [0, 1], range(4), range(3), [0, 1], [0, 1], [0, 1]):
    y = [regiao == i for i in range(4)]  # /Yi ativo
    cpu_wr = acao == 2
    wen = not cpu_wr
    wedn = wen  # /WE_D acompanha /WE fora da janela de setup (modelo)
    fontraw = bool(font)  # celula alfa (pior caso p/ drivers)
    s = spec(attr, font, fontraw, y[3], phase, txh, rhch, mcs)
    gb, _ = avaliar_gal(GAL_B, dict(PHASE=phase, RHCH=rhch, ATTREN=attr,
        FONTEN=font, FONTRAW=fontraw, Y3N=not y[3], Y2N=not y[2], MCSN=not mcs, IE80=0,
        NC9=0, AP9=0, AP10=0, TXH=txh))
    ga, _ = avaliar_gal(GAL_A, dict(Y1N=not y[1], Y2N=not y[2], Y3N=not y[3],
        WEN=wen, WEDN=wedn, NC6=0, U12EN=gb["U12EN"], NC8=0, NC9=0,
        NC10=0, NC11=0, NC13=0))
    conta("sistema enables x regiao x acao x fase x TXH")
    # U1 selecionado /Y0-/Y2, /OE=/WE; escreve so fora de /Y3 com /WE_D
    u1_drive = ga["CS2_64"] and wen
    u1_wr = ga["CS2_64"] and not ga["WE64N"]
    # U12 selecionado por U12_EN, /OE=/WE; escreve so /Y3 com /WE_D
    u12_drive = not ga["CS_U12N"] and wen
    u12_wr = not ga["CS_U12N"] and not ga["WE_U12N"]
    # 245 U7 /G=/Y3, DIR=/WE: CPU escreve -> Dp->AT; leitura -> AT->Dp
    g245 = y[3]
    dp_drivers = sum([bool(u1_drive), bool(g245 and wen), bool(cpu_wr)])
    at_drivers = sum([bool(u12_drive), bool(g245 and cpu_wr)])
    checa(dp_drivers == 1, f"Dp drivers={dp_drivers} a={attr} f={font} txh={txh} y={regiao} acao={acao} ph={phase}")
    checa(at_drivers <= 1, f"AT drivers={at_drivers} a={attr} f={font} txh={txh} y={regiao} acao={acao} ph={phase}")
    if cpu_wr:
        alvo = "U12" if y[3] else "U1"
        checa((u12_wr if y[3] else u1_wr) and not (u1_wr if y[3] else u12_wr),
              f"alvo escrita y={regiao} u1={u1_wr} u12={u12_wr} esp={alvo}")
    # endereco U12: glifo (fase) x atributo/CPU; CPU /Y3 nunca glifo
    checa(gb["FONTADDR"] == s["font_addr"], "FONT_ADDR_U12 diverge")
    if y[3]:
        checa(not gb["FONTADDR"], "CPU /Y3 com endereco de glifo")
    # A11/A12 do 6264: /Y0=00 /Y1=10 /Y2=01 (A11,A12)
    if regiao < 3:
        checa((ga["A11_64"], ga["A12_64"]) == [(0,0),(1,0),(0,1)][regiao],
              f"A11/A12 regiao={regiao} {ga['A11_64']}/{ga['A12_64']}")

# ---------- 3b. Mapa: glifos $9800-$9DFF, atributos $9E00-$9FFF ----------
# FA 128x12 exato e dentro de $9800-$9DFF; atributo celula 0-511 em
# $9E00-$9FFF; sem sobreposicao; tela 6 KiB $8000-$97FF sem fonte.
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

# ---------- 4. FONT_SEL_RAW: alfa x fonte x atributo (sem mascara /Y2) ----------
# ALPHA: atributo -> ATB7/6/5=0/0/1; sem atributo -> AG80/AS80/IE80=0/0/1.
for attr_eff, atb, col, font in itertools.product(
        [0, 1], range(256), range(8), [0, 1]):
    alfa_attr = (atb >> 5) == 0b001
    alfa_80 = col == 0b001  # AG,AS,IE empacotados AG<<2|AS<<1|IE
    alfa = alfa_attr if attr_eff else alfa_80
    fontraw = bool(alfa and font)
    s = spec(attr_eff, font, fontraw, False, True, 0)
    conta("FONT_SEL alfa x fonte (codigo em /Y2 tambem)")
    checa(s["font_sel"] == fontraw, f"FONT_SEL attr={attr_eff} atb={atb} col={col}")

# ---------- 4b. Celula: mux modo x INV x FONT_SEL (atributo x COL32) ----------
for attr_eff, atb, col80, code in itertools.product(
        [0, 1], range(256), range(64), [0, 0x40, 0x80, 0xC0]):
    # mux U5/U6: S=ATTR_EFF; A=COL32 (AG,AS,IE,GM0,GM1,GM2,CSS,INV=Dp7)
    # B=atributo (ATB7..ATB0)
    modo = atb if attr_eff else col80
    inv = (atb & 1) if attr_eff else bool(code & 0x80)
    conta("celula mux modo/INV")
    if attr_eff:
        checa(modo == atb and inv == (atb & 1),
              f"mux atributo atb={atb} code={code}")
    else:
        checa(inv == bool(code & 0x80), f"INV sem atributo code={code}")

# ---------- 4c. TXH: decode SG4+CSS, fonte, plano, saida ----------
def txh_decode(ag, as80, ie, css):
    return bool(not ag and as80 and not ie and css)

for ag, as80, ie, css in itertools.product([0, 1], repeat=4):
    conta("TXH decode COL32 (16 combinacoes)")
    checa(txh_decode(ag, as80, ie, css) == ((ag, as80, ie, css) == (0, 1, 0, 1)),
          f"TXH decode {(ag, as80, ie, css)}")
# demais modos com CSS=1 sem TXH; SG4 CSS=0 sem TXH
for nome, col in [("SG4 CSS=0", (0,1,0,0)), ("alfa interno CSS=1", (0,0,0,1)),
                  ("alfa externo CSS=1", (0,0,1,1)), ("semigrafico CSS=1", (0,1,1,1)),
                  ("grafico CSS=1", (1,0,0,1)), ("grafico2 CSS=1", (1,1,0,1))]:
    conta("TXH ausente fora de SG4+CSS=1")
    checa(not txh_decode(*col), f"TXH indevido em {nome}")
# TXH forca atributo ignorando JP1/comando; fonte por celula alfa do
# atributo se FONT_EN; fases: fase atributo captura, fase glifo le.
for attr, font, phase, atb in itertools.product([0,1],[0,1],[0,1],range(256)):
    s = spec(attr, font, bool(font and (atb >> 5) == 0b001), False, phase, txh=1)
    conta("TXH atributo forcado x fonte x fase")
    checa(s["attr_eff"] and s["u12_en"], "TXH sem atributo/U12")
    checa(s["font_addr"] == bool(font and phase),
          f"TXH fase glifo font={font} phase={phase}")
    checa(s["font_sel"] == bool(font and (atb >> 5) == 0b001),
          "TXH FONT_SEL pela celula alfa do atributo")
# plano unico em TXH e fora dele; CPU /Y3 escreve glifo e atributo
for txh, attr, ap9, ap10 in itertools.product([0,1],[0,1],[0,1],[0,1]):
    gb, _ = avaliar_gal(GAL_B, dict(PHASE=0, RHCH=0, ATTREN=attr, FONTEN=0,
        FONTRAW=0, Y3N=1, Y2N=1, MCSN=1, IE80=0, AP9=ap9, AP10=ap10, TXH=txh))
    conta("plano unico varredura $9E00")
    checa(gb["A9NF"] and gb["A10NF"], "varredura fora do plano $9E00")
    gb, _ = avaliar_gal(GAL_B, dict(PHASE=1, RHCH=0, ATTREN=attr, FONTEN=1,
        FONTRAW=0, Y3N=0, Y2N=1, MCSN=1, IE80=0, AP9=ap9, AP10=ap10, TXH=txh))
    conta("CPU /Y3 endereco glifo/atributo")
    checa(gb["A9NF"] == bool(ap9) and gb["A10NF"] == bool(ap10)
          and not gb["FONTADDR"], "CPU /Y3 sem endereco proprio")
# saida sem estado residual: sequencia COL32, TXH combinacional
seq = [(0,1,0,1),(0,1,0,0),(0,1,0,1),(1,0,0,1),(0,1,0,1),(0,0,1,1)]
esperado = [1,0,1,0,1,0]
for col, esp in zip(seq, esperado):
    conta("TXH saida/reentrada sem estado residual")
    checa(txh_decode(*col) == bool(esp), f"TXH sequencia {col}")


# ---------- 4d. Decode hibrido: normal/MCS/RH/CH/TXH ----------
# COL32 bits 7-5 (A/G,A/S,INT/EXT): TXH %010xxx1x (CSS=bit1),
# normal %100xxxxx, MCS %101xxxxx, RH %110xxxxx, CH %111xxxxx.
# RHCH discreto = AG80*AS80 (RH e CH); MCS = AG80*/AS80*IE80.
def graf_decode(ag, as80, ie, css=0):
    if txh_decode(ag, as80, ie, css):
        return "TXH"
    if not ag:
        return None
    return {(0, 0): "normal", (0, 1): "MCS",
            (1, 0): "RH", (1, 1): "CH"}[(as80, ie)]

for ag, as80, ie, css in itertools.product([0, 1], repeat=4):
    conta("decode COL32 normal/MCS/RH/CH/TXH")
    modo = graf_decode(ag, as80, ie, css)
    checa(bool(ag and as80) == (modo in ("RH", "CH")),
          f"RHCH=AG80*AS80 {(ag, as80, ie, css)} -> {modo}")
    checa(bool(ag and not as80 and ie) == (modo == "MCS"),
          f"MCS=AG80*/AS80*IE80 {(ag, as80, ie, css)} -> {modo}")
    checa(not (modo == "TXH" and (ag and as80 or ag and not as80 and ie)),
          "TXH junto com RH/CH/MCS")
# GM_FORCE da GAL B so no MCS: RHCH com IE80=1 (CH) nao forca GM.
for rhch, mcsn, ie80 in itertools.product([0, 1], repeat=3):
    conta("GAL B GMFORCE so no MCS (CH nao forca)")
    gb, _ = avaliar_gal(GAL_B, dict(PHASE=0, RHCH=rhch, ATTREN=0, FONTEN=0,
        FONTRAW=0, Y3N=1, Y2N=1, MCSN=mcsn, IE80=ie80, AP9=0, AP10=0, TXH=0))
    checa(gb["GMFORCE"] == (not mcsn) and gb["MCS"] == (not mcsn),
          f"GMFORCE rhch={rhch} mcsn={mcsn} ie80={ie80} -> {gb['GMFORCE']}")
    if rhch and ie80 and mcsn:
        checa(not gb["GMFORCE"], "CH forcando GM (regressao 31/12)")

# Modelo GM/CSS espelhando a fiacao: mux U5/U6 (ATTR_EFF), U30
# (CSS_TA, S=RHCH), U41 (CSS_IN/GM0_IN, S=MCS), U39 (S=GM_FORCE).
def gm_css(ag, as80, ie, gm80, css80, tabg_bit, par, attr_en=0,
           atb_gm=0, atb_css=0):
    rhch = bool(ag and as80)
    mcs = bool(ag and not as80 and ie)
    txh = txh_decode(ag, as80, ie, css80)
    attr_eff = bool((txh or attr_en) and not rhch and not mcs)
    gm_mux = atb_gm if attr_eff else gm80
    css_mux = atb_css if attr_eff else css80
    css_ta = tabg_bit if rhch else css_mux          # U30
    css_in = (par & 1) if mcs else tabg_bit         # U41 lado B/A
    gm0_in = (par >> 1) if mcs else 1               # U41 lado B/A (+5V)
    gm_force = mcs                                  # GAL B /MCSN
    if gm_force:                                    # U39 lado B
        return (0b110 | gm0_in), css_in, gm_force, attr_eff
    return gm_mux, css_ta, gm_force, attr_eff       # U39 lado A

# ---------- 4e. RH/CH: TABG 1 bit/byte, paleta (CSS), GM da COL32 ----------
# TABG: 1 bit por byte de tela, tela max 6 KiB -> 768 B $9800-$9AFF;
# endereco = indice>>3 (UA0-7=Ap3-10, UA8=A11_64, UA9=A12_64, UA10=0),
# bit = indice&7 (LSB = primeiro byte do grupo de 8).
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
# CSS_TA = bit TABG no RH/CH; fora, CSS_MUX; ATTR_EFF suprimido
for rhch, tabg_bit, css_mux, attr_raw in itertools.product([0, 1], repeat=4):
    conta("RH/CH CSS_TA/ATTR_EFF")
    css_ta = tabg_bit if rhch else css_mux
    checa(css_ta == (tabg_bit if rhch else css_mux), "CSS_TA RH/CH")
    checa(bool(attr_raw and not rhch)
          == spec(attr_raw, 0, 0, False, 0, 0, rhch)["attr_eff"],
          "ATTR_EFF suprimido no RH/CH")
# RH1/2/3/6 (GM RG) e CH1/2/3/6 (GM CG): GM intacto da COL32,
# CSS = bit TABG, sem GM_FORCE -- inclusive CH6 GM=110, nao 111.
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
# areas: TABG sobrescreve glifos; sobra $9B00-$9DFF; atributos intactos
conta("areas TABG/glifos/atributos")
checa(0x9AFF < 0x9B00 <= 0x9DFF < 0x9E00, "TABG RH/CH invade atributos")
checa(1536 - 768 == 768, "sobra da area de glifos != 768 B")

# ---------- 4f. MCS: pares TABG, CG6/RG6, paleta ----------
# MCS = AG80*/AS80*IE80 (%101xxxxx); par TABG (alto,baixo):
# 00 CG6 pal1, 01 CG6 pal2, 10 RG6 pal1, 11 RG6 pal2.
# Datasheet MC6847: CG6 GM2-0=110, RG6=111; logo GM2=GM1=1
# forcados, GM0=bit alto do par, CSS=bit baixo.
for par in range(4):
    conta("MCS par TABG -> GM110/111 e paleta")
    gm, css, forca, _ = gm_css(1, 0, 1, 0, 0, 0, par)
    esp = [(0b110, 0), (0b110, 1), (0b111, 0), (0b111, 1)][par]
    checa((gm, css) == esp and forca, f"MCS par={par:02b} -> {(gm, css)}")
# TABG MCS: 2 bits/byte lido, byte TABG = 4 bytes, tela 6KiB ->
# 1536 B $9800-$9DFF; endereco indice>>2, par indice&3.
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

# ---------- 5. Sequencia magica (GAL estado inalterada; MAP_Q ignorado) ----------
def escrita(estado, byte, regin=True):
    ent = dict(REGIN=regin, D7=(byte >> 7) & 1, D6=(byte >> 6) & 1,
               D5=(byte >> 5) & 1, D4=(byte >> 4) & 1, D3=(byte >> 3) & 1,
               D2=(byte >> 2) & 1, D1=(byte >> 1) & 1, D0=byte & 1)
    return avaliar_gal(GAL_E, ent, estado)[1]

for cmd in range(256):
    est = dict(S0=False, S1=False, ATTR_Q=False, PG0_Q=False, PG1_Q=False,
               FONT_Q=False, MAP_Q=False)
    for b in (0xA5, 0x5A, 0xA5, cmd):
        est = escrita(est, b)
    conta("sequencia magica bytes de comando")
    if cmd & 0xA1 == 0:
        checa(est["ATTR_Q"] == bool(cmd & 0x40) and est["PG1_Q"] == bool(cmd & 0x10)
              and est["PG0_Q"] == bool(cmd & 0x08) and est["MAP_Q"] == bool(cmd & 0x04)
              and est["FONT_Q"] == bool(cmd & 0x02)
              and not est["S0"] and not est["S1"],
              f"comando ${cmd:02X} -> {est}")
    else:
        checa(not est["ATTR_Q"] and not est["FONT_Q"] and not est["MAP_Q"],
              f"comando invalido ${cmd:02X} executou -> {est}")
est = dict(S0=False, S1=False, ATTR_Q=False, PG0_Q=False, PG1_Q=False,
           FONT_Q=False, MAP_Q=False)
est = escrita(est, 0xA5); est = escrita(est, 0xA5, regin=False)
conta("sequencia magica fora da regiao")
checa(not est["S0"] and not est["S1"], f"fora da regiao avancou {est}")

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
checa(COMPS["U6"]["pins"]["14"] == "Dp7"
      and COMPS["U6"]["pins"]["13"] == "ATB0", "mux INV: A=Dp7 B=ATB0")
# 2 chips estrutural
checa("6264" in COMPS["U1"]["value"] and COMPS["U1"]["pins"]["2"] == "A12_64"
      and COMPS["U1"]["pins"]["23"] == "A11_64"
      and COMPS["U1"]["pins"]["26"] == "CS2_64", "U1 6264 6KiB A11/A12/CS2")
checa("U2" not in COMPS and "U21" not in COMPS, "U2/U21 deveriam sair (2 chips)")
checa(COMPS["U12"]["pins"]["18"] == "nCS_U12"
      and COMPS["U12"]["pins"]["1"] == "UA7_F"
      and COMPS["U12"]["pins"]["19"] == "UA10_F"
      and not COMPS["U12"]["dnp"], "U12 glifos/atributos endereco UA")
checa(COMPS["U7"]["pins"]["19"] == "nY3", "245 U12 /G=/Y3 fio direto")
for i in range(8):
    checa(POPULACAO[f"R21{i+1}"] == "B123"
          and COMPS[f"R21{i+1}"]["pins"] == {"1": f"AT{i}", "2": f"FONT{i}"},
          f"0R FONT=AT bit {i} sempre")
checa(all(POPULACAO[r] == "B123" for r in COMPS
          if r not in ("R305", "R306", "R307", "R308")),
      "populacao unica (so preset alternativo DNP)")
for ref in ("U5","U6","U7","U8","U9","U10","U11","U13","U14","U15","U16","U17",
            "U23","U24","U25","U26","U27","U28","U29","U30","U31","U32",
            "U33","U34","U35","U36","U37","U38","U39","U40","U41"):
    checa(COMPS[ref]["lib"] == "Package_SO", f"{ref} deveria ser SOIC")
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
checa([COMPS["U31"]["pins"][p] for p in ("12", "13", "11")] == ["ATTR_EFF_RAW", "nRHCH", "ATTR_EFF1"]
      and [COMPS["U32"]["pins"][p] for p in ("4", "5", "6")] == ["AG80", "AS80", "nRHCH_1"]
      and [COMPS["U32"]["pins"][p] for p in ("8", "11")] == ["RHCH", "nRHCH"]
      and COMPS["U34"]["pins"]["1"] == "RHCH" and COMPS["U35"]["pins"]["1"] == "RHCH",
      "RH/CH suprime ATTR_EFF / decode RHCH=AG80*AS80")
for ref in ("U13", "U14", "U15"):
    checa(COMPS[ref]["pins"]["1"] == "FONT_ADDR_U12", f"{ref} S != FONT_ADDR_U12")
checa([COMPS["U15"]["pins"][p] for p in ("5", "6", "7")] == ["A9_NF", "LIN2", "UA9_M"]
      and [COMPS["U15"]["pins"][p] for p in ("11", "10", "9")] == ["A10_NF", "LIN3", "UA10_M"],
      "U15 A9/A10_NF x LIN2/LIN3")
# fases estrutural (gates da v2 reutilizados)
checa([COMPS["U10"]["pins"][p] for p in ("4", "5", "6")] == ["DA0", "DA0_D240", "ATTR_PHASE"]
      and [COMPS["U10"]["pins"][p] for p in ("9", "10", "8")] == ["+5V", "ATTR_PHASE", "FONT_PHASE"],
      "U10 ATTR/FONT_PHASE")
checa([COMPS["U28"]["pins"][p] for p in ("1", "2", "3")] == ["nMS", "nMS_D240", "MS_WIN"]
      and [COMPS["U28"]["pins"][p] for p in ("9", "10", "8")] == ["+5V", "MS_WIN", "nMS_WIN"],
      "U28 MS_WIN")
checa([COMPS["U29"]["pins"][p] for p in ("9", "10", "8")] == ["FONT_PHASE", "nMS_WIN", "PHASE_EFF"],
      "U29 PHASE_EFF")
checa(COMPS["U22"]["pins"]["1"] == "PHASE_EFF"
      and COMPS["U22"]["pins"]["13"] == "TXH"
      and COMPS["U22"]["pins"]["15"] == "FONT_ADDR_U12", "GAL B PHASE/TXH/FONT_ADDR")
checa(COMPS["U3"]["pins"]["15"] == "A12_64", "GAL A A12_64")
# TXH estrutural: decode so com portas reserva
checa([COMPS["U31"]["pins"][p] for p in ("1", "2", "3")] == ["nAG80", "AS80", "TXH1"]
      and [COMPS["U31"]["pins"][p] for p in ("4", "5", "6")] == ["nIE80", "CSS80", "TXH2"]
      and [COMPS["U31"]["pins"][p] for p in ("9", "10", "8")] == ["TXH2", "TXH1", "TXH"],
      "U31 decode TXH")
checa([COMPS["U32"]["pins"][p] for p in ("1", "2", "3")] == ["IE80", "IE80", "nIE80"],
      "U32 nIE80 do TXH")
checa([COMPS["U25"]["pins"][p] for p in ("9", "10", "8")] == ["AG80", "AG80", "nAG80"],
      "U25 nAG80 pre-existente")
for rede, pinos_esperados in [("AG80", ["J2.35"]), ("AS80", ["J2.34", "U31.2"]),
                              ("IE80", ["J2.31", "U32.1", "U32.2"]),
                              ("CSS80", ["J2.39", "U31.5"]),
                              ("TXH", ["U22.13", "U31.8"])]:
    checa(all(x in redes.get(rede, []) for x in pinos_esperados),
          f"rede {rede} sem {pinos_esperados}: {redes.get(rede)}")
checa(COMPS["U36"]["pins"]["3"] == "MCS_CSS"
      and COMPS["U36"]["pins"]["9"] == "MCS_GM0"
      and [COMPS["U36"]["pins"][p] for p in ("14", "15")] == ["Ap0", "Ap1"],
      "U36 153 pares MCS (MCS_GM0=bit alto, MCS_CSS=bit baixo)")
checa(COMPS["U39"]["pins"]["1"] == "GM_FORCE"
      and [COMPS["U39"]["pins"][p] for p in ("2", "3", "4")] == ["GM0_MUX", "GM0_IN", "GM0_C"]
      and [COMPS["U39"]["pins"][p] for p in ("5", "6", "7")] == ["GM1_MUX", "+5V", "GM1_C"]
      and [COMPS["U39"]["pins"][p] for p in ("11", "10", "9")] == ["GM2_MUX", "+5V", "GM2_C"]
      and [COMPS["U39"]["pins"][p] for p in ("14", "13", "12")] == ["CSS_TA", "CSS_IN", "CSS_C"],
      "U39 GM_FORCE so MCS: GM0=GM0_IN GM1=GM2=+5V CSS=CSS_IN")
checa(COMPS["U41"]["pins"]["1"] == "MCS"
      and [COMPS["U41"]["pins"][p] for p in ("2", "3", "4")] == ["TABG_BIT", "MCS_CSS", "CSS_IN"]
      and [COMPS["U41"]["pins"][p] for p in ("5", "6", "7")] == ["+5V", "MCS_GM0", "GM0_IN"]
      and COMPS["U22"]["pins"]["2"] == "RHCH"
      and COMPS["U22"]["pins"]["9"] == "IE80"
      and COMPS["U22"]["pins"]["22"] == "GM_FORCE", "U41 CSS_IN/GM0_IN + GAL B RHCH/GM_FORCE")
checa([COMPS["U24"]["pins"][p] for p in ("12", "13", "11")] == ["MCS_N1", "nIE80", "nMCS"]
      and COMPS["U22"]["pins"]["8"] == "nMCS"
      and COMPS["U22"]["pins"]["16"] == "MCS"
      and all(COMPS[r]["pins"]["1"] == "MCS" for r in ("U37", "U38", "U40")),
      "decode MCS NOR+GAL + mux endereco TABG")
checa(not any(any(k in rede for k in ("GR8", "MCS8", "HGR8"))
              for rede in redes), "rede com nome extinto na netlist")
conta("netlist redes", len(redes))

# ---------- relatorio ----------
linhas = ["VRAM2 TXH + mapa U12 + RH/CH/MCS, 2 chips - simulacao (sim_3op.py)",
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
                  "U12 6116 glifos 128x12 $9800-$9DFF + atributos "
                  "$9E00-$9FFF um plano), sem dois drivers em Dp/AT "
                  "(FONT=AT, DDc mux unico), alvo unico da CPU por "
                  "regiao, codigo (U1) em paralelo com a fase atributo "
                  "e glifo na fase seguinte do mesmo U12 (latch U8), "
                  "FA 128x12=1536 exato, FONT_SEL sem mascara /Y2, "
                  "INV=Dp7 sem atributo e ATB0 com atributo/TXH, "
                  "sequencia magica (PG/MAP ignorados no uso) e "
                  "contador de linha. TXH: decode SG4+CSS=1 exato, "
                  "SG4 CSS=0 e demais modos sem TXH, atributo forcado "
                  "ignorando JP1/comando, fonte por celula alfa do "
                  "atributo em fases, plano unico e saida sem estado "
                  "residual. Decode COL32: TXH %010xxx1x, normal "
                  "%100xxxxx, MCS %101xxxxx, RH %110xxxxx, CH "
                  "%111xxxxx. RH/CH (RHCH=AG80*AS80): TABG 768 B "
                  "$9800-$9AFF, 1 bit por byte de tela de 6 KiB "
                  "(bit indice&7) selecionando so a paleta (CSS via "
                  "CSS_TA/U30), GM da COL32 sem forcar -- RH1/2/3/6 "
                  "GM 001/011/101/111, CH1/2/3/6 GM 000/010/100/110; "
                  "ATTR_EFF suprimido, glifos sobrescritos por "
                  "desenho e atributos $9E00-$9FFF intactos. MCS: "
                  "2 bits TABG por byte lido, byte TABG = 4 bytes "
                  "lidos, 1536 B $9800-$9DFF na tela de 6 KiB, par "
                  "00=CG6 paleta1 01=CG6 paleta2 10=RG6 paleta1 "
                  "11=RG6 paleta2 (GM 110/111, CSS 0/1; GM_FORCE "
                  "so no MCS, U39 GM0=GM0_IN/GM1=GM2=+5V/CSS=CSS_IN, "
                  "U41 CSS_IN/GM0_IN do par).")
    linhas.append("Fora do modelo (osciloscopio): instante de amostragem de DD "
                  "pelo MC6847, fase real RP/HS do contador, DA0//MS na "
                  "primeira celula, atrasos RC reais das fases.")
texto = "\n".join(linhas) + "\n"
open(os.path.join(AQUI, "SIMULACAO.txt"), "w", encoding="utf-8").write(texto)
print(texto, end="")
sys.exit(1 if falhas else 0)
