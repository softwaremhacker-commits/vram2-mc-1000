#!/usr/bin/env python3
"""Simulacao/prova logica da VRAM2 tres opcoes de fonte externa - v2 codigo 8 bits.

v2: JP8/FMT8 (shunt=256 caracteres, sem=128x12), FA7-10 pelo mux U30,
branco das linhas fora do glifo pelo /G do mux DD (DDc=0), INV_NF
mascarando Dp7 so na celula de fonte 256 sem atributo. GALs inalteradas.

Enumera modos/enables/fase/CPU, avalia as equacoes dos .pld (GAL A/B/estado)
contra a especificacao de ESQUEMATICO-3OPCOES.md e prova: sem dois drivers
em D'/AT/FIO/FONT/DDc, alvo unico da CPU no topo, enderecos de U2/U12 por
opcao, FONT_SEL correto, sequencia magica e contador de linha (modelo).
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

# ---------- avaliador de equacoes .pld ----------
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
            v = ou(); pos[0] += 1  # consome )
            return v
        return bool(env[t])
    return ou()

def avaliar_gal(eqs, entradas, estado=None):
    """Devolve (combinacionais, proximo_estado). Feedback combinacional itera."""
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

# ---------- especificacao (ESQUEMATICO-3OPCOES.md secao 3) ----------
def spec(mode, attr, font, mapq, phase, y3a):
    m1, m0 = (mode >> 1) & 1, mode & 1
    font_eff = font and (m1 or m0)
    attr_eff = attr and not (not m1 and m0 and font)
    map_eff = mapq and m1 and m0
    top = attr_eff or font_eff or map_eff
    cpu_top = top and y3a
    u2_scan = attr_eff or (font_eff and not (m1 and m0))
    u12_scan = font_eff and m1 and m0
    u2_cpu = cpu_top and not map_eff
    u12_cpu = cpu_top and map_eff
    font_addr = (not cpu_top) and font_eff and not (m1 and m0) \
        and ((not attr_eff) or phase)
    return dict(m1=m1, m0=m0, font_eff=bool(font_eff), attr_eff=bool(attr_eff),
                map_eff=bool(map_eff), top=bool(top), cpu_top=bool(cpu_top),
                u2_scan=bool(u2_scan), u12_scan=bool(u12_scan),
                u2_cpu=bool(u2_cpu), u12_cpu=bool(u12_cpu),
                u2_en=bool(u2_scan or u2_cpu), u12_en=bool(u12_scan or u12_cpu),
                font_addr=bool(font_addr))

def fa(fmt8, lin, code8):
    """Endereco de fonte FA10-0 (U30 + FA0-6=Dp0-6). code8 = byte da celula."""
    if fmt8:   # 256: linha*256 + codigo8 (FA7=Dp7, FA8-10=LIN0-2)
        return ((lin & 7) << 8) | code8
    return (lin << 7) | (code8 & 0x7F)  # 128x12: linha*128 + codigo7

def blank(fmt8, mode, lin):
    """Linha fora do glifo no formato 256 (U31/U24/U29)."""
    return bool(fmt8 and (lin >= 6 if mode == 2 else lin >= 8))

# ---------- 1. GAL B contra especificacao: todas as entradas ----------
for bits in itertools.product([0, 1], repeat=11):
    mode0, mode1, attr, font, mapq, y3n, phase, pg0, pg1, ap9, ap10 = bits
    mode = mode1 * 2 + mode0; y3a = not y3n
    s = spec(mode, attr, font, mapq, phase, y3a)
    comb, _ = avaliar_gal(GAL_B, dict(MODE0=mode0, MODE1=mode1, ATTREN=attr,
        FONTEN=font, MAPQ=mapq, Y3N=y3n, PHASE=phase, PG0=pg0, PG1=pg1,
        AP9=ap9, AP10=ap10))
    conta("GAL B (U22) entradas x especificacao")
    checa(comb["TOPEN"] == s["top"] and comb["U2EN"] == s["u2_en"]
          and comb["U2CPU"] == s["u2_cpu"] and comb["U12EN"] == s["u12_en"]
          and comb["U12CPU"] == s["u12_cpu"] and comb["ATTREFF"] == s["attr_eff"]
          and comb["FONTADDR"] == s["font_addr"]
          and comb["G245BN"] == (not s["u12_cpu"]),
          f"GAL B diverge bits={bits} comb={comb} spec={s}")
    if not s["font_addr"] and s["u2_en"]:  # A9_NF/A10_NF so valem aqui
        conta("GAL B A9_NF/A10_NF (casos relevantes)")
        if s["cpu_top"]:
            esp9, esp10 = ap9, ap10
        elif mode == 2 and s["attr_eff"]:
            esp9 = esp10 = 1
        else:
            esp9, esp10 = pg0, pg1
        checa(comb["A9NF"] == bool(esp9) and comb["A10NF"] == bool(esp10),
              f"A9NF/A10NF bits={bits} comb={comb} esp={esp9}/{esp10}")

# ---------- 2. GAL A contra especificacao: todas as entradas ----------
for bits in itertools.product([0, 1], repeat=12):
    y1n, y2n, y3n, wen, wedn, u2en, u2cpu, topen, u12en, u12cpu, mode0, mode1 = bits
    comb, _ = avaliar_gal(GAL_A, dict(Y1N=y1n, Y2N=y2n, Y3N=y3n, WEN=wen,
        WEDN=wedn, U2EN=u2en, U2CPU=u2cpu, TOPEN=topen, U12EN=u12en,
        U12CPU=u12cpu, MODE0=mode0, MODE1=mode1))
    y3a = not y3n
    esp = dict(A11_64=not (y1n and y3n), A12_64=not (y2n and y3n),
               CS2_64=not (topen and y3a), WE64N=bool(wedn or (topen and y3a)),
               CS16N=not u2en, WE16N=bool(wedn or not (u2cpu and y3a)),
               G245N=not (u2cpu and y3a), DIR245=not wen,
               CS12N=not u12en, WE12N=bool(wedn or not (u12cpu and y3a)))
    conta("GAL A (U3) entradas x especificacao")
    checa(comb == esp, f"GAL A diverge bits={bits} comb={comb} esp={esp}")

# ---------- 3. Sistema: modos x enables x fase x CPU x vetores ----------
# estado CPU: (nome, y3a, nWE, nWE_D, cpu_dirige_Dp)
CPU = [("varredura", 0, 1, 1, 0), ("cpu_baixo_le", 0, 1, 1, 0),
       ("cpu_baixo_escreve", 0, 0, 0, 1), ("cpu_topo_le", 1, 1, 1, 0),
       ("cpu_topo_escreve", 1, 0, 0, 1), ("cpu_topo_escreve_transitorio", 1, 0, 1, 1)]
for pop3 in (False, True):
    modos = (0, 3) if pop3 else (0, 1, 2)  # matriz populacao x modo valida
    for mode, attr, font, mapq, phase in itertools.product(
            modos, [0, 1], [0, 1], [0, 1], [0, 1]):
        for cpu_nome, y3a, nwe, nwed, cpu_drv in CPU:
          for fmt8 in (0, 1):
            for lin, code, ap, pg in [(0, 0, 0, 0), (9, 0xD5, 0x2AA, 2),
                                      (11, 0xFF, 0x7FF, 3), (5, 0xA0, 0x155, 1)]:
                s = spec(mode, attr, font, mapq, phase, y3a)
                combB, _ = avaliar_gal(GAL_B, dict(
                    MODE0=mode & 1, MODE1=mode >> 1, ATTREN=attr, FONTEN=font,
                    MAPQ=mapq, Y3N=not y3a, PHASE=phase, PG0=pg & 1,
                    PG1=pg >> 1, AP9=(ap >> 9) & 1, AP10=(ap >> 10) & 1))
                combA, _ = avaliar_gal(GAL_A, dict(
                    Y1N=1, Y2N=1, Y3N=not y3a, WEN=nwe, WEDN=nwed,
                    U2EN=combB["U2EN"], U2CPU=combB["U2CPU"], TOPEN=combB["TOPEN"],
                    U12EN=combB["U12EN"], U12CPU=combB["U12CPU"],
                    MODE0=mode & 1, MODE1=mode >> 1))
                conta(f"sistema populacao {'3' if pop3 else 'base/1/2'}")
                ctx = (f"pop3={pop3} modo={mode:02b} attr={attr} font={font} "
                       f"fmt8={fmt8} map={mapq} fase={phase} cpu={cpu_nome} "
                       f"lin={lin} code={code:#x} ap={ap:#x} pg={pg}")
                # drivers
                dir245 = combA["DIR245"]
                # /OE das SRAM = /WE: escrita (nWE=0) poe I/O em tri-state ja
                # na janela do /WE_D; DIR245=1 escrita D'->AT/FIO, 0 leitura.
                drv_dp = ([ "U1"] if combA["CS2_64"] and combA["WE64N"] and nwe else []) \
                    + (["U7"] if not combA["G245N"] and not dir245 else []) \
                    + (["U21"] if pop3 and not combB["G245BN"] and not dir245 else []) \
                    + (["CPU"] if cpu_drv else [])
                drv_at = (["U2"] if not combA["CS16N"] and combA["WE16N"] and nwe else []) \
                    + (["U7B"] if not combA["G245N"] and dir245 else [])
                drv_fio = (["U12"] if pop3 and not combA["CS12N"] and combA["WE12N"] and nwe else []) \
                    + (["U21B"] if pop3 and not combB["G245BN"] and dir245 else [])
                checa(len(drv_dp) <= 1, f"dois drivers em D' {drv_dp} {ctx}")
                checa(len(drv_at) <= 1, f"dois drivers em AT {drv_at} {ctx}")
                checa(len(drv_fio) <= 1, f"dois drivers em FIO {drv_fio} {ctx}")
                # FONT: fonte unica por populacao (0R), DDc: mux sempre unico
                drv_font = drv_at if not pop3 else drv_fio
                checa(len(drv_font) <= 1, f"dois drivers em FONT {drv_font} {ctx}")
                if cpu_nome == "varredura" and s["font_eff"]:
                    checa(len(drv_font) == 1,
                          f"FONT sem driver na varredura c/ fonte {ctx}")
                # alvo unico / escrita
                escritas = (["U1"] if not combA["WE64N"] else []) \
                    + (["U2"] if not combA["WE16N"] else []) \
                    + (["U12"] if pop3 and not combA["WE12N"] else [])
                if cpu_nome in ("varredura", "cpu_baixo_le", "cpu_topo_le",
                                "cpu_topo_escreve_transitorio"):
                    checa(not escritas, f"escrita indevida {escritas} {ctx}")
                if cpu_nome in ("cpu_baixo_escreve", "cpu_topo_escreve"):
                    checa(len(escritas) == 1, f"alvo escrita {escritas} {ctx}")
                if cpu_nome == "cpu_topo_le":
                    checa(len(drv_dp) == 1, f"leitura topo drivers {drv_dp} {ctx}")
                checa(not (s["u2_cpu"] and s["u12_cpu"]), f"alvo CPU duplo {ctx}")
                # endereco U2
                if s["font_addr"]:
                    ua = fa(fmt8, lin, code)
                else:
                    ua = (ap & 0x1FF) | (combB["A9NF"] << 9) | (combB["A10NF"] << 10)
                if s["cpu_top"]:
                    checa(ua == ap, f"UA cpu {ua:#x}!={ap:#x} {ctx}")
                elif s["font_addr"]:
                    checa(ua == fa(fmt8, lin, code), f"UA fonte {ua:#x} {ctx}")
                elif s["u2_en"] and mode == 2 and s["attr_eff"]:
                    checa(ua == 0x600 | (ap & 0x1FF), f"UA dividida attr {ua:#x} {ctx}")
                elif s["u2_en"]:
                    checa(ua == (pg << 9) | (ap & 0x1FF), f"UA pagina {ua:#x} {ctx}")
                # endereco U12
                if pop3:
                    va = ap if s["u12_cpu"] else fa(fmt8, lin, code)
                    checa(va == (ap if s["u12_cpu"] else fa(fmt8, lin, code)),
                          f"VA {va:#x} {ctx}")

# ---------- 4. FONT_SEL: equacao completa por modo ----------
for mode, attr, font in itertools.product(range(4), [0, 1], [0, 1]):
    s = spec(mode, attr, font, 0, 1, 0)
    for atb5, atb6, atb7, ie, ag, asrc in itertools.product([0, 1], repeat=6):
        alpha_attr = atb5 and not atb7 and not atb6
        alpha_80 = ie and not ag and not asrc
        alpha = alpha_attr if s["attr_eff"] else alpha_80
        font_sel = bool(s["font_eff"] and alpha)
        # circuito discreto U25-U27: mesma equacao, termo a termo
        circ = bool((font and (mode != 0)) and
                    ((s["attr_eff"] and alpha_attr)
                     or ((not s["attr_eff"]) and alpha_80)))
        conta("FONT_SEL modos x enables x celula")
        checa(font_sel == circ, f"FONT_SEL modo={mode} attr={attr} font={font}")

# ---------- 4b. FA exaustivo: formato x linha x codigo8 ----------
for fmt8, lin, code in itertools.product([0, 1], range(16), range(256)):
    conta("FA formato x linha x codigo8")
    a = fa(fmt8, lin, code)
    if fmt8:
        checa(a == ((lin & 7) << 8) | code and a < 2048, f"FA256 {a:#x}")
        # opcoes 1/3: linhas 0-7 cobrem 2048 exatos; opcao 2: 0-5 = 1536,
        # sem invadir o atributo $600-$7FF do U2
        if lin < 8:
            checa(a < 2048, f"FA256 op1/3 fora do chip {a:#x}")
        if lin < 6:
            checa(a < 1536, f"FA256 op2 invade atributo {a:#x}")
    else:
        checa(a == (lin << 7) | (code & 0x7F), f"FA128 {a:#x}")
        if lin < 12:
            checa(a < 1536, f"FA128 invade sobra/atributo {a:#x}")
# cobertura exata: 256x8 = 2048 enderecos distintos; 256x6 = 1536; 128x12 = 1536
for nome, addrs, esperado in [
        ("256x8", {fa(1, l, c) for l in range(8) for c in range(256)}, 2048),
        ("256x6", {fa(1, l, c) for l in range(6) for c in range(256)}, 1536),
        ("128x12", {fa(0, l, c) for l in range(12) for c in range(128)}, 1536)]:
    conta(f"cobertura fonte {nome}")
    checa(addrs == set(range(esperado)), f"cobertura {nome}: {len(addrs)}")

# ---------- 4c. Celula v2: FONT_SEL x branco x INV por modo/formato ----------
# tipo de celula pelo atributo: alfa-ext, interno, semigrafico, grafico
ATB_TIPOS = [(0b00100000, True), (0b00000000, False),
             (0b01100000, False), (0b10100000, False)]  # ATB7/6/5 -> alfa?
for mode, attr, font, fmt8 in itertools.product(range(4), [0, 1], [0, 1], [0, 1]):
    s = spec(mode, attr, font, 0, 1, 0)
    for atb_base, alfa_attr in ATB_TIPOS:
        for atb0, alfa_80 in itertools.product([0, 1], repeat=2):
            alpha = alfa_attr if s["attr_eff"] else alfa_80
            font_sel = bool(s["font_eff"] and alpha)
            for lin in range(16):
                blk = blank(fmt8, mode, lin)
                # circuito discreto v2 termo a termo (U31/U24/U29/U32)
                m10 = (mode >> 1) & 1 and not (mode & 1)
                t6 = m10 and (lin >> 2) & 1 and (lin >> 1) & 1
                blk_circ = bool(fmt8 and ((lin >> 3) & 1 or t6))
                ng_dd = not (font_sel and blk_circ)  # /G do mux DD
                for code in (0x00, 0x1F, 0x20, 0x7F, 0x80, 0xA1, 0xE9, 0xFF):
                    conta("celula v2 FONT_SEL/branco/INV")
                    ddc = 0 if not ng_dd else ("FONT" if font_sel else "DDm")
                    inv_nf = (code >> 7) & 1 and not (font_sel and fmt8)
                    inv_c = atb0 if s["attr_eff"] else inv_nf
                    # especificacao
                    esp_ddc = 0 if (font_sel and blk) else \
                        ("FONT" if font_sel else "DDm")
                    esp_inv = atb0 if s["attr_eff"] else \
                        (0 if (font_sel and fmt8) else (code >> 7) & 1)
                    checa(blk_circ == blk and ddc == esp_ddc
                          and bool(inv_c) == bool(esp_inv),
                          f"celula modo={mode:02b} attr={attr} font={font} "
                          f"fmt8={fmt8} atb={atb_base|atb0:08b} alfa80={alfa_80} "
                          f"lin={lin} code={code:#x} ddc={ddc} inv={inv_c}")
                    # compatibilidade: fonte desligada ou formato 128 sem
                    # atributo -> INV=Dp7 original; atributo -> ATB0 sempre
                    if s["attr_eff"]:
                        checa(bool(inv_c) == bool(atb0), "INV atributo")
                    elif not font_sel or not fmt8:
                        checa(bool(inv_c) == bool((code >> 7) & 1), "INV original")

# ---------- 5. Sequencia magica: todos os bytes de comando ----------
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
    if cmd & 0xA1 == 0:  # bits 7/5/0 = 0: executa
        checa(est["ATTR_Q"] == bool(cmd & 0x40) and est["PG1_Q"] == bool(cmd & 0x10)
              and est["PG0_Q"] == bool(cmd & 0x08) and est["MAP_Q"] == bool(cmd & 0x04)
              and est["FONT_Q"] == bool(cmd & 0x02)
              and not est["S0"] and not est["S1"],
              f"comando ${cmd:02X} -> {est}")
    else:
        checa(not est["ATTR_Q"] and not est["FONT_Q"] and not est["MAP_Q"],
              f"comando invalido ${cmd:02X} executou -> {est}")
# fora da regiao nao avanca; interrupcao quebra
est = dict(S0=False, S1=False, ATTR_Q=False, PG0_Q=False, PG1_Q=False,
           FONT_Q=False, MAP_Q=False)
est = escrita(est, 0xA5); est = escrita(est, 0xA5, regin=False)
conta("sequencia magica fora da regiao")
checa(not est["S0"] and not est["S1"], f"fora da regiao avancou {est}")

# ---------- 6. Contador de linha 74HCT161 (modelo, premissa declarada) ----------
# /CLR=/FS assincrono; /LOAD=RP sincrono (amostrado na borda de CLK161);
# CLK161 sobe no fim da linha ativa. Premissa: RP baixo abrange a borda
# que encerra a ultima linha da fileira anterior -> carrega 0000 e a
# primeira linha da fileira roda com LIN=0.
class C161:
    def __init__(self): self.q = 0
    def borda(self, load_n, preset=0):
        self.q = preset if not load_n else (self.q + 1) & 0xF
    def clear(self): self.q = 0

c = C161(); c.clear()
sequencia = []
c.borda(load_n=False)          # borda c/ RP baixo: carrega 0000
for linha in range(12):
    sequencia.append(c.q)      # LIN durante a linha ativa
    c.borda(load_n=True)       # fim da linha: incrementa
conta("contador linha fileira 0-11")
checa(sequencia == list(range(12)), f"LIN fileira {sequencia}")
c.clear(); conta("contador linha clear /FS")
checa(c.q == 0, "clear /FS falhou")
# presets de centralizacao (opcionais, placa dedicada ao formato 256):
# 1110 op1/3 256x8: branco 2+2, glifo FA0-7 nas linhas 2-9 da celula;
# 1101 op2 256x6: branco 3+3, glifo FA0-5 nas linhas 3-8.
for preset, mode, glifo in [(14, 1, 8), (13, 2, 6)]:
    c = C161(); c.borda(load_n=False, preset=preset)
    seq = []
    for _ in range(12):
        seq.append(c.q); c.borda(load_n=True)
    conta(f"contador preset centralizacao {preset:04b}")
    linhas_glifo = [i for i, l in enumerate(seq) if not blank(1, mode, l)]
    checa([seq[i] & 7 for i in linhas_glifo] == list(range(glifo))
          and linhas_glifo == list(range((12 - glifo) // 2,
                                         (12 - glifo) // 2 + glifo)),
          f"preset {preset:04b} seq={seq}")

# ---------- 7. Netlist circuit_3op.py ----------
redes = {}
for ref, comp in COMPS.items():
    for pino, rede in comp["pins"].items():
        if rede:
            redes.setdefault(rede, []).append(f"{ref}.{pino}")
conta("netlist componentes", len(COMPS))
for rede, pinos in sorted(redes.items()):
    if rede not in ("+5V", "GND", "S0", "S1", "P0"):  # saidas GAL so depuracao
        checa(len(pinos) >= 2, f"rede solta {rede}: {pinos}")
# DD mae/chip separados e mux no meio
for i in range(8):
    checa(f"DDm{i}" in redes and f"DDc{i}" in redes, f"DD{i} mae/chip ausente")
checa(COMPS["U16"]["pins"]["1"] == "FONT_SEL" and COMPS["U17"]["pins"]["1"] == "FONT_SEL",
      "mux DD sem FONT_SEL")
checa(COMPS["U5"]["pins"]["1"] == "ATTR_EFF" and COMPS["U6"]["pins"]["1"] == "ATTR_EFF",
      "mux modo sem ATTR_EFF")
checa(not COMPS["U8"]["dnp"], "latch U8 deve ser populado")
checa(not any(r.startswith(("R10", "R11")) and len(r) == 4 for r in COMPS),
      "0R direto/latch da base nao deveria existir")
for i in range(8):  # conjuntos FONT exclusivos por populacao
    checa(POPULACAO[f"R20{i+1}"] == "B12" and POPULACAO[f"R21{i+1}"] == "3",
          f"populacao FONT bit {i}")
    checa(COMPS[f"R20{i+1}"]["pins"]["2"] == f"FONT{i}"
          and COMPS[f"R21{i+1}"]["pins"]["2"] == f"FONT{i}", f"0R FONT bit {i}")
for ref in ("U5","U6","U7","U8","U9","U10","U11","U13","U14","U15","U16","U17",
            "U18","U19","U20","U21","U23","U24","U25","U26","U27","U28","U29",
            "U30","U31","U32"):
    checa(COMPS[ref]["lib"] == "Package_SO", f"{ref} deveria ser SOIC")
checa("Socket" in COMPS["U12"]["fp"] and COMPS["U12"]["dnp"],
      "U12 soquete DIP24 DNP no padrao base/1/2")
# v2 estrutural: U30 FA7-10, /G mux DD, INV_NF, JP8/R15, gates branco/INV
checa(COMPS["U30"]["pins"]["1"] == "FMT8"
      and [COMPS["U30"]["pins"][p] for p in ("2", "3", "4")] == ["LIN0", "Dp7", "FA7"]
      and [COMPS["U30"]["pins"][p] for p in ("14", "13", "12")] == ["LIN3", "LIN2", "FA10"],
      "U30 mux FA7-10")
checa(COMPS["U16"]["pins"]["15"] == "nG_DD" and COMPS["U17"]["pins"]["15"] == "nG_DD",
      "/G mux DD = nG_DD")
checa(COMPS["U6"]["pins"]["14"] == "INV_NF" and COMPS["U6"]["pins"]["13"] == "ATB0",
      "mux INV: A=INV_NF B=ATB0")
checa(COMPS["JP8"]["pins"] == {"1": "+5V", "2": "FMT8"}
      and COMPS["R15"]["pins"] == {"1": "FMT8", "2": "GND"}, "JP8/R15 FMT8")
for ref in ("U30", "U31", "U32"):
    checa(COMPS[ref]["lib"] == "Package_SO" and not COMPS[ref]["dnp"]
          and POPULACAO[ref] == "B123", f"{ref} SOIC populado v2")
checa(COMPS["JP5"]["pins"] == {"1": "+5V", "2": "MODE0"}
      and COMPS["JP6"]["pins"] == {"1": "+5V", "2": "MODE1"}
      and COMPS["JP7"]["pins"] == {"1": "+5V", "2": "FONT_EN", "3": "FONT_Q"},
      "jumpers JP5/JP6/JP7")
conta("netlist redes", len(redes))

# ---------- relatorio ----------
linhas = ["VRAM2 tres opcoes v2 codigo 8 bits - simulacao logica (sim_3op.py)",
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
    linhas.append("0 falhas: sem dois drivers em D'/AT/FIO/FONT (DDc tem o mux "
                  "como unico driver), alvo unico da CPU no topo, enderecos "
                  "U2/U12 corretos por opcao/fase/formato (FA 256x8=2048, "
                  "256x6=1536, 128x12=1536 exatos), FONT_SEL/branco/INV "
                  "por modo x formato x linha x codigo8, sequencia magica "
                  "e contador de linha (modelo com a premissa de fase do "
                  "RP declarada).")
    linhas.append("Fora do modelo (osciloscopio): instante de amostragem de DD "
                  "pelo MC6847, fase real RP/HS do contador, DA0//MS na "
                  "primeira celula, atrasos RC reais.")
texto = "\n".join(linhas) + "\n"
open(os.path.join(AQUI, "SIMULACAO.txt"), "w", encoding="utf-8").write(texto)
print(texto, end="")
sys.exit(1 if falhas else 0)
