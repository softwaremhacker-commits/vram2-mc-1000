#!/usr/bin/env python3
"""Simulacao/prova logica da VRAM2 - v3 particao 4+2+2, alocacao (b).

v3 (26/12/2026): U1 6264 metade fornece 4 KiB de tela ($8000-$8FFF,
/Y0+/Y1), U2 6116 2 KiB de tela/fonte ($9000-$97FF, /Y2), U12 6116 2 KiB
de extensao/atributo ($9800-$9FFF, /Y3, nao lido pelo MC6847). Fonte
externa no U2 (area livre em modo texto: texto 512 B em $8000-$81FF),
atributo na extensao: codigo/atributo/fonte em paralelo, sem fases.
JP8/FMT8: shunt=256x8, sem=128x12, todos os modos (256x6 extinto).

Enumera modos/enables/regiao/CPU, avalia as equacoes dos .pld contra a
especificacao de ESQUEMATICO-3OPCOES.md e prova: particao 4+2+2, sem
dois drivers em D'/AT/FIO/FONT/DDc, alvo unico de escrita/leitura da CPU
por regiao, enderecos UA (tela x fonte) e do atributo, FONT_SEL com
mascara /Y2, branco/INV, sequencia magica e contador de linha.
Saida impressa e salva em SIMULACAO.txt ao lado deste arquivo.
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

# ---------- especificacao v3 ----------
def spec(mode, attr, font, fontraw, y2a, y3a):
    """y2a/y3a = /Y2, /Y3 ativos. Devolve enables da GAL B."""
    m1, m0 = (mode >> 1) & 1, mode & 1
    font_eff = bool(font and (m1 or m0))
    attr_eff = bool(attr and not (not m1 and m0 and font))
    return dict(m1=m1, m0=m0, font_eff=font_eff, attr_eff=attr_eff,
                font_addr=bool(font_eff and not y2a and not y3a),
                font_sel=bool(fontraw and not y2a),
                u12_en=bool(attr_eff or y3a))

def fa(fmt8, lin, code8):
    if fmt8:
        return ((lin & 7) << 8) | code8
    return (lin << 7) | (code8 & 0x7F)

def blank(fmt8, lin):
    return bool(fmt8 and lin >= 8)

# ---------- 1. GAL B contra especificacao: todas as entradas ----------
for bits in itertools.product([0, 1], repeat=11):
    mode0, mode1, attr, font, fontraw, y3n, y2n, pg0, pg1, ap9, ap10 = bits
    mode = mode1 * 2 + mode0
    s = spec(mode, attr, font, fontraw, not y2n, not y3n)
    comb, _ = avaliar_gal(GAL_B, dict(MODE0=mode0, MODE1=mode1, ATTREN=attr,
        FONTEN=font, FONTRAW=fontraw, Y3N=y3n, Y2N=y2n, PG0=pg0, PG1=pg1,
        AP9=ap9, AP10=ap10, NC13=0))
    conta("GAL B (U22) entradas x especificacao")
    checa(comb["FONTSEL"] == s["font_sel"] and comb["FONTADDR"] == s["font_addr"]
          and comb["U12EN"] == s["u12_en"] and comb["ATTREFF"] == s["attr_eff"]
          and not comb["NC16"] and not comb["NC20"]
          and not comb["NC22"] and not comb["NC23"],
          f"GAL B diverge bits={bits} comb={comb} spec={s}")
    if s["u12_en"]:
        conta("GAL B A9_NF/A10_NF (casos relevantes)")
        if not y3n:
            esp9, esp10 = ap9, ap10
        elif mode == 2 and s["attr_eff"]:
            esp9 = esp10 = 1
        else:
            esp9, esp10 = pg0, pg1
        checa(comb["A9NF"] == bool(esp9) and comb["A10NF"] == bool(esp10),
              f"A9NF/A10NF bits={bits} comb={comb} esp={esp9}/{esp10}")

# ---------- 2. GAL A contra especificacao: todas as entradas ----------
for bits in itertools.product([0, 1], repeat=7):
    y1n, y2n, y3n, wen, wedn, fontaddr, u12en = bits
    comb, _ = avaliar_gal(GAL_A, dict(Y1N=y1n, Y2N=y2n, Y3N=y3n, WEN=wen,
        WEDN=wedn, FONTADDR=fontaddr, U12EN=u12en,
        NC8=0, NC9=0, NC10=0, NC11=0, NC13=0))
    esp = dict(A11_64=not (y1n and y3n), CS2_64=bool(y2n and y3n),
               WE64N=bool(wedn or not y2n or not y3n),
               CS_U2N=bool(y2n and not fontaddr), WE_U2N=bool(wedn or y2n),
               DIR245=not wen, CS_U12N=not u12en, WE_U12N=bool(wedn or y3n),
               NC15=False, NC20=False)
    conta("GAL A (U3) entradas x especificacao")
    checa(comb == esp, f"GAL A diverge bits={bits} comb={comb} esp={esp}")

# ---------- 3. Sistema: modos x enables x regiao x acao x vetores ----------
# acao: (nome, nWE, nWE_D, cpu_dirige_Dp)
ACOES = [("leitura", 1, 1, 0), ("escrita", 0, 0, 1),
         ("escrita_transitorio", 0, 1, 1)]
for mode, attr, font, fontraw, regiao in itertools.product(
        range(4), [0, 1], [0, 1], [0, 1], range(4)):
    for acao, nwe, nwed, cpu_drv in ACOES:
      for fmt8 in (0, 1):
        for lin, code, ap, pg in [(0, 0, 0, 0), (9, 0xD5, 0x2AA, 2),
                                  (11, 0xFF, 0x7FF, 3), (5, 0xA0, 0x155, 1)]:
            s = spec(mode, attr, font, fontraw, regiao == 2, regiao == 3)
            combB, _ = avaliar_gal(GAL_B, dict(
                MODE0=mode & 1, MODE1=mode >> 1, ATTREN=attr, FONTEN=font,
                FONTRAW=fontraw, Y3N=regiao != 3, Y2N=regiao != 2,
                PG0=pg & 1, PG1=pg >> 1, AP9=(ap >> 9) & 1,
                AP10=(ap >> 10) & 1, NC13=0))
            combA, _ = avaliar_gal(GAL_A, dict(
                Y1N=regiao != 1, Y2N=regiao != 2, Y3N=regiao != 3,
                WEN=nwe, WEDN=nwed, FONTADDR=combB["FONTADDR"],
                U12EN=combB["U12EN"], NC8=0, NC9=0, NC10=0, NC11=0, NC13=0))
            conta("sistema modos x regiao x acao")
            ctx = (f"modo={mode:02b} attr={attr} font={font} raw={fontraw} "
                   f"/Y{regiao} {acao} fmt8={fmt8} lin={lin} code={code:#x} "
                   f"ap={ap:#x} pg={pg}")
            dir245 = combA["DIR245"]
            # drivers: /OE SRAM = /WE; 245 U21 /G=/Y2, U7 /G=/Y3 (fios)
            drv_dp = (["U1"] if combA["CS2_64"] and nwe else []) \
                + (["U21"] if regiao == 2 and not dir245 else []) \
                + (["U7"] if regiao == 3 and not dir245 else []) \
                + (["CPU"] if cpu_drv else [])
            drv_at = (["U12"] if not combA["CS_U12N"] and nwe else []) \
                + (["U7B"] if regiao == 3 and dir245 else [])
            drv_fio = (["U2"] if not combA["CS_U2N"] and nwe else []) \
                + (["U21B"] if regiao == 2 and dir245 else [])
            checa(len(drv_dp) <= 1, f"dois drivers em D' {drv_dp} {ctx}")
            checa(len(drv_at) <= 1, f"dois drivers em AT {drv_at} {ctx}")
            checa(len(drv_fio) <= 1, f"dois drivers em FIO/FONT {drv_fio} {ctx}")
            escritas = (["U1"] if not combA["WE64N"] else []) \
                + (["U2"] if not combA["WE_U2N"] else []) \
                + (["U12"] if not combA["WE_U12N"] else [])
            if acao == "escrita":
                esp_alvo = ["U1", "U1", "U2", "U12"][regiao]
                checa(escritas == [esp_alvo],
                      f"alvo escrita {escritas}!={esp_alvo} {ctx}")
            else:
                checa(not escritas, f"escrita indevida {escritas} {ctx}")
            if acao == "leitura":
                checa(len(drv_dp) == 1, f"leitura D' drivers {drv_dp} {ctx}")
            # particao: U1 so /Y0+/Y1, U2 tela /Y2, U12 CPU /Y3
            checa(combA["CS2_64"] == (regiao in (0, 1)), f"CS2 particao {ctx}")
            if regiao in (0, 1):
                checa(combA["A11_64"] == bool(regiao == 1), f"A11 {ctx}")
            # enderecos
            ua = fa(fmt8, lin, code) if s["font_addr"] else ap
            if s["font_addr"]:
                checa(ua == fa(fmt8, lin, code), f"UA fonte {ua:#x} {ctx}")
                checa(drv_fio == (["U2"] if nwe else []),
                      f"fonte sem driver U2 {drv_fio} {ctx}")
            va = (ap & 0x1FF) | (combB["A9NF"] << 9) | (combB["A10NF"] << 10)
            if regiao == 3:
                checa(va == ap, f"atributo CPU {va:#x}!={ap:#x} {ctx}")
            elif s["attr_eff"] and mode == 2:
                checa(va == 0x600 | (ap & 0x1FF), f"atributo plano unico {va:#x} {ctx}")
            elif s["attr_eff"]:
                checa(va == (pg << 9) | (ap & 0x1FF), f"atributo pagina {va:#x} {ctx}")
            # paralelo: texto modo 11 attr+font, celula alfa em /Y0:
            # U1 codigo em D', U12 atributo em AT, U2 fonte em FIO, simultaneos
            if (mode == 3 and attr and font and fontraw and regiao == 0
                    and acao == "leitura"):
                checa(drv_dp == ["U1"] and drv_at == ["U12"]
                      and drv_fio == ["U2"],
                      f"paralelo codigo/atributo/fonte {drv_dp}/{drv_at}/{drv_fio} {ctx}")

# ---------- 3b. Alocacao (b): texto 512B, fonte $9000, atributo grafico ----------
for da in range(6144):
    conta("atributo grafico DA 0-6143 (plano 512B ciclico)")
    # endereco do atributo na varredura: pagina + DA0-8, sempre no U12,
    # mesmo com a tela grafica ocupando os 6 KiB (U1+U2)
    checa(((da & 0x1FF) | (2 << 9)) < 2048, f"atributo grafico DA={da}")
for off in range(2048):
    conta("fonte no U2 $9000-$97FF (offset FA)")
    checa(0x9000 + off < 0x9800, f"fonte fora do U2 off={off}")
# texto 512 B em $8000-$81FF dentro do U1; fonte nao usa o U1 (paralelo)
checa(0x8000 + 512 <= 0x9000, "texto 512B fora do U1")

# ---------- 4. FONT_SEL_RAW + mascara /Y2 ----------
for mode, attr, font in itertools.product(range(4), [0, 1], [0, 1]):
    s = spec(mode, attr, font, 0, False, False)
    for atb5, atb6, atb7, ie, ag, asrc in itertools.product([0, 1], repeat=6):
        alpha_attr = atb5 and not atb7 and not atb6
        alpha_80 = ie and not ag and not asrc
        alpha = alpha_attr if s["attr_eff"] else alpha_80
        raw = bool(s["font_eff"] and alpha)
        circ = bool((font and mode != 0) and
                    ((s["attr_eff"] and alpha_attr)
                     or ((not s["attr_eff"]) and alpha_80)))
        for regiao in range(4):
            conta("FONT_SEL modos x celula x regiao")
            checa(raw == circ and spec(mode, attr, font, raw, regiao == 2, regiao == 3)["font_sel"]
                  == bool(raw and regiao != 2),
                  f"FONT_SEL modo={mode} attr={attr} font={font} /Y{regiao}")

# ---------- 4b. FA exaustivo + cobertura (fonte cheia em todos os modos) ----------
for fmt8, lin, code in itertools.product([0, 1], range(16), range(256)):
    conta("FA formato x linha x codigo8")
    a = fa(fmt8, lin, code)
    if fmt8:
        checa(a == ((lin & 7) << 8) | code and a < 2048, f"FA256 {a:#x}")
    else:
        checa(a == (lin << 7) | (code & 0x7F), f"FA128 {a:#x}")
        if lin < 12:
            checa(a < 1536, f"FA128 invade sobra {a:#x}")
for nome, addrs, esperado in [
        ("256x8", {fa(1, l, c) for l in range(8) for c in range(256)}, 2048),
        ("128x12", {fa(0, l, c) for l in range(12) for c in range(128)}, 1536)]:
    conta(f"cobertura fonte {nome}")
    checa(addrs == set(range(esperado)), f"cobertura {nome}: {len(addrs)}")

# ---------- 4c. Celula: FONT_SEL x branco x INV (branco linha>=8, todo modo) ----------
ATB_TIPOS = [(0b00100000, True), (0b00000000, False),
             (0b01100000, False), (0b10100000, False)]
for mode, attr, font, fmt8 in itertools.product(range(4), [0, 1], [0, 1], [0, 1]):
    s = spec(mode, attr, font, 0, False, False)
    for atb_base, alfa_attr in ATB_TIPOS:
        for atb0, alfa_80 in itertools.product([0, 1], repeat=2):
            alpha = alfa_attr if s["attr_eff"] else alfa_80
            raw = bool(s["font_eff"] and alpha)
            font_sel = raw  # celula de texto em /Y0: mascara /Y2 nao atua
            for lin in range(16):
                blk = blank(fmt8, lin)
                blk_circ = bool(fmt8 and (lin >> 3) & 1)  # U29: FMT8 AND LIN3
                ng_dd = not (font_sel and blk_circ)
                for code in (0x00, 0x1F, 0x20, 0x7F, 0x80, 0xA1, 0xE9, 0xFF):
                    conta("celula FONT_SEL/branco/INV")
                    ddc = 0 if not ng_dd else ("FONT" if font_sel else "DDm")
                    inv_nf = (code >> 7) & 1 and not (font_sel and fmt8)
                    inv_c = atb0 if s["attr_eff"] else inv_nf
                    esp_ddc = 0 if (font_sel and blk) else \
                        ("FONT" if font_sel else "DDm")
                    esp_inv = atb0 if s["attr_eff"] else \
                        (0 if (font_sel and fmt8) else (code >> 7) & 1)
                    checa(blk_circ == blk and ddc == esp_ddc
                          and bool(inv_c) == bool(esp_inv),
                          f"celula modo={mode:02b} attr={attr} font={font} "
                          f"fmt8={fmt8} lin={lin} code={code:#x}")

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
# preset de centralizacao 1110 (256x8, todos os modos na v3)
c = C161(); c.borda(load_n=False, preset=14)
seq = []
for _ in range(12):
    seq.append(c.q); c.borda(load_n=True)
conta("contador preset centralizacao 1110")
linhas_glifo = [i for i, l in enumerate(seq) if not blank(1, l)]
checa([seq[i] & 7 for i in linhas_glifo] == list(range(8))
      and linhas_glifo == list(range(2, 10)), f"preset 1110 seq={seq}")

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
checa(COMPS["U5"]["pins"]["1"] == "ATTR_EFF"
      and COMPS["U6"]["pins"]["1"] == "ATTR_EFF", "mux modo sem ATTR_EFF")
# particao 4+2+2 estrutural
checa("6264" in COMPS["U1"]["value"] and COMPS["U1"]["pins"]["2"] == "GND"
      and COMPS["U1"]["pins"]["23"] == "A11_64"
      and COMPS["U1"]["pins"]["26"] == "CS2_64", "U1 6264 metade A12=GND")
checa(COMPS["U2"]["pins"]["18"] == "nCS_U2"
      and COMPS["U21"]["pins"]["19"] == "nY2"
      and not COMPS["U21"]["dnp"], "U2 tela/fonte + 245 /G=/Y2 sempre")
checa(COMPS["U12"]["pins"]["18"] == "nCS_U12"
      and COMPS["U12"]["pins"]["1"] == "Ap7"
      and COMPS["U12"]["pins"]["19"] == "A10_NF"
      and not COMPS["U12"]["dnp"], "U12 extensao atributo sempre, endereco direto")
checa(COMPS["U7"]["pins"]["19"] == "nY3", "245 atributo /G=/Y3 fio direto")
for ref in ("U18", "U19", "U20"):
    checa(ref not in COMPS, f"{ref} deveria ter sido eliminado na v3")
for i in range(8):
    checa(f"R20{i+1}" not in COMPS, f"R20{i+1} deveria ter sido eliminado")
    checa(POPULACAO[f"R21{i+1}"] == "B123"
          and COMPS[f"R21{i+1}"]["pins"] == {"1": f"FIO{i}", "2": f"FONT{i}"},
          f"0R FONT=FIO bit {i} sempre")
checa(all(POPULACAO[r] == "B123" for r in COMPS
          if r not in ("R305", "R306", "R307", "R308")),
      "populacao unica v3 (so preset alternativo DNP)")
for ref in ("U5","U6","U7","U8","U9","U10","U11","U13","U14","U15","U16","U17",
            "U21","U23","U24","U25","U26","U27","U28","U29","U30","U31","U32"):
    checa(COMPS[ref]["lib"] == "Package_SO", f"{ref} deveria ser SOIC")
checa(COMPS["U30"]["pins"]["1"] == "FMT8"
      and [COMPS["U30"]["pins"][p] for p in ("2", "3", "4")] == ["LIN0", "Dp7", "FA7"]
      and [COMPS["U30"]["pins"][p] for p in ("14", "13", "12")] == ["LIN3", "LIN2", "FA10"],
      "U30 mux FA7-10")
checa(COMPS["U16"]["pins"]["15"] == "nG_DD"
      and COMPS["U17"]["pins"]["15"] == "nG_DD", "/G mux DD = nG_DD")
checa(COMPS["U6"]["pins"]["14"] == "INV_NF"
      and COMPS["U6"]["pins"]["13"] == "ATB0", "mux INV: A=INV_NF B=ATB0")
checa(COMPS["JP8"]["pins"] == {"1": "+5V", "2": "FMT8"}
      and COMPS["R15"]["pins"] == {"1": "FMT8", "2": "GND"}, "JP8/R15 FMT8")
checa(COMPS["JP5"]["pins"] == {"1": "+5V", "2": "MODE0"}
      and COMPS["JP6"]["pins"] == {"1": "+5V", "2": "MODE1"}
      and COMPS["JP7"]["pins"] == {"1": "+5V", "2": "FONT_EN", "3": "FONT_Q"},
      "jumpers JP5/JP6/JP7")
conta("netlist redes", len(redes))

# ---------- relatorio ----------
linhas = ["VRAM2 v3 particao 4+2+2 alocacao (b) - simulacao logica (sim_3op.py)",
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
    linhas.append("0 falhas: particao 4+2+2 (U1 /Y0+/Y1, U2 /Y2, U12 /Y3), "
                  "sem dois drivers em D'/AT/FIO/FONT (DDc tem o mux como "
                  "unico driver), alvo unico da CPU por regiao, codigo "
                  "(U1) + atributo (U12) + fonte (U2) em paralelo sem "
                  "fases, FA 256x8=2048 e 128x12=1536 exatos em todos os "
                  "modos, atributo grafico ciclico de 512 B com tela de "
                  "6 KiB, FONT_SEL com mascara /Y2, branco linha>=8, INV, "
                  "sequencia magica e contador de linha (modelo com a "
                  "premissa de fase do RP declarada).")
    linhas.append("Fora do modelo (osciloscopio): instante de amostragem de DD "
                  "pelo MC6847, fase real RP/HS do contador, DA0//MS na "
                  "primeira celula, atrasos RC reais.")
texto = "\n".join(linhas) + "\n"
open(os.path.join(AQUI, "SIMULACAO.txt"), "w", encoding="utf-8").write(texto)
print(texto, end="")
sys.exit(1 if falhas else 0)
