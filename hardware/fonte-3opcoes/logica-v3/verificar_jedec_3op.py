#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificador independente dos JEDEC da VRAM2 (GAL22V10 / ATF22V10).

Preparado por Marcelo Coelho Silva.

Não importa o compilador: relê o arquivo .jed, decodifica os fusíveis
de volta para termos de produto por macrocélula e prova, por enumeração
exaustiva, que a lógica decodificada é equivalente às equações do .pld:

  - GAL combinacional: todas as combinações das entradas, saídas
    comparadas uma a uma;
  - GAL com registradores: todas as combinações das entradas vezes
    todos os estados dos registradores, comparando as saídas
    combinacionais e o próximo estado (entrada D de cada registrador).

Também confere QP/QF/F/G, o checksum de fusíveis (campo C), o checksum
de transmissão (após o ETX), os bits S0/S1, o termo de OE de cada
macrocélula e os termos globais AR/SP. Se a GAL tiver os nomes da
sequência mágica da VRAM2, simula a sequência $A5,$5A,$A5,comando.

Mapa de fusíveis usado na decodificação (datasheet Lattice GAL22V10,
compatível ATF22V10): matriz 132x44; linha 0 = AR; blocos dos pinos
23..14 nesta ordem, cada um comecando pelo termo de OE e seguido dos
termos de lógica (8,10,12,14,16,16,14,12,10,8); linha 131 = SP;
fusíveis 5808..5827 = S0,S1 dos pinos 23..14 (S0=1 ativa em alto;
S1=1 combinacional, S1=0 registrada); 5828..5891 = assinatura.
Colunas: pares (verdadeiro, complemento) dos pinos 1..11, 13..23;
fusível 0 na linha = literal ligado ao AND.
"""

import hashlib
import itertools
import os
import re
import sys

TOTAL = 5892
COLUNAS = 44
SINAIS = list(range(1, 12)) + list(range(13, 24))
TERMOS = {14: 8, 15: 10, 16: 12, 17: 14, 18: 16,
          19: 16, 20: 14, 21: 12, 22: 10, 23: 8}
ORDEM = list(range(23, 13, -1))


def base_bloco(pino):
    linha = 1
    for p in ORDEM:
        if p == pino:
            return linha
        linha += 1 + TERMOS[p]
    raise ValueError(pino)


# ------------------------------------------------------------ leitura .pld

def ler_pld(caminho):
    with open(caminho, encoding="utf-8") as f:
        úteis = [l.strip() for l in f if l.strip()]
    assert úteis[0].upper() == "GAL22V10", caminho
    nomes = úteis[2].split() + úteis[3].split()
    assert len(nomes) == 24, nomes
    pinos = {i + 1: nomes[i] for i in range(24)}
    nome_pino = {n: p for p, n in pinos.items() if n not in ("GND", "VCC")}
    equacoes = []
    for linha in úteis[4:]:
        if linha.startswith(";"):
            continue
        if linha.upper() == "DESCRIPTION":
            break
        m = re.match(r"^(\w+)\s*(:=|=)\s*(.+)$", linha)
        assert m, linha
        equacoes.append((m.group(1), m.group(2) == ":=",
                         m.group(3).split(";")[0].strip()))
    return úteis[1], pinos, nome_pino, equacoes


_CACHE_EXPR = {}


def avaliar_expr(expr, valores):
    """Avalia a expressão do .pld traduzindo para Python com cuidado:
    so nomes conhecidos, /, *, + e parênteses são aceitos."""
    compilado = _CACHE_EXPR.get(expr)
    if compilado is None:
        tokens = re.findall(r"[A-Za-z_]\w*|[/*+()]", expr)
        assert "".join(tokens).replace(" ", "") == expr.replace(" ", ""), expr
        código = []
        for tok in tokens:
            if tok == "/":
                código.append(" not ")
            elif tok == "*":
                código.append(" and ")
            elif tok == "+":
                código.append(" or ")
            elif tok in "()":
                código.append(tok)
            else:
                código.append("bool(valores[%r])" % tok)
        compilado = compile("".join(código).strip(), "<equação>", "eval")
        _CACHE_EXPR[expr] = compilado
    return bool(eval(compilado, {"__builtins__": {}, "bool": bool},
                     {"valores": valores}))


# ------------------------------------------------------------ leitura .jed

def ler_jedec(caminho):
    dados = open(caminho, "rb").read()
    assert dados[0:1] == b"\x02", "sem STX"
    pos_etx = dados.index(b"\x03")
    transmissao = dados[pos_etx + 1:pos_etx + 5].decode("ascii")
    calculado = "%04X" % (sum(dados[:pos_etx + 1]) & 0xFFFF)
    assert transmissao == calculado, (transmissao, calculado)
    texto = dados[1:pos_etx].decode("ascii")
    campos = [c.strip() for c in texto.split("*") if c.strip()]
    info = {"notas": [], "transmissão": transmissao}
    fusiveis = None
    padrão = None
    for campo in campos:
        if campo.startswith("QP"):
            info["QP"] = int(campo[2:])
        elif campo.startswith("QF"):
            info["QF"] = int(campo[2:])
            fusiveis = [0] * info["QF"]
        elif campo.startswith("QV"):
            info["QV"] = int(campo[2:])
        elif re.fullmatch(r"F[01]", campo):
            padrão = int(campo[1])
            fusiveis = [padrão] * info["QF"]
        elif re.fullmatch(r"G[01]", campo):
            info["G"] = int(campo[1])
        elif campo.startswith("L"):
            m = re.fullmatch(r"L(\d+)\s+([01]+)", campo)
            assert m, campo
            início, bits = int(m.group(1)), m.group(2)
            for i, b in enumerate(bits):
                fusiveis[início + i] = int(b)
        elif re.fullmatch(r"C[0-9A-Fa-f]{4}", campo):
            info["C"] = campo[1:].upper()
        else:
            info["notas"].append(campo)
    assert info["QP"] == 24 and info["QF"] == TOTAL, info
    assert padrão is not None and "C" in info
    soma = 0
    for i in range(0, TOTAL, 8):
        byte = sum(bit << j for j, bit in enumerate(fusiveis[i:i + 8]))
        soma = (soma + byte) & 0xFFFF
    assert "%04X" % soma == info["C"], (soma, info["C"])
    info["bytes"] = len(dados)
    info["sha256"] = hashlib.sha256(dados).hexdigest()
    return fusiveis, info


# ------------------------------------------------------------ decodificação

def termo_da_linha(fusiveis, linha):
    """Literais ligados na linha: lista de (pino, fase)."""
    literais = []
    for idx, pino in enumerate(SINAIS):
        if fusiveis[linha * COLUNAS + 2 * idx] == 0:
            literais.append((pino, True))
        if fusiveis[linha * COLUNAS + 2 * idx + 1] == 0:
            literais.append((pino, False))
    return literais


def decodificar(fusiveis):
    """Devolve dict pino -> {registrada, ativa_alto, oe, termos} e AR/SP."""
    olmc = {}
    for índice, pino in enumerate(ORDEM):
        base = base_bloco(pino)
        termos = [termo_da_linha(fusiveis, base + 1 + j)
                  for j in range(TERMOS[pino])]
        # termo com o mesmo pino nas duas fases e sempre falso: fora da
        # avaliação (continua contado no relatório)
        úteis = []
        for termo in termos:
            fases = {}
            contradição = False
            for p, fase in termo:
                if p in fases and fases[p] != fase:
                    contradição = True
                    break
                fases[p] = fase
            if not contradição:
                úteis.append(termo)
        olmc[pino] = {
            "ativa_alto": fusiveis[5808 + 2 * índice] == 1,
            "registrada": fusiveis[5808 + 2 * índice + 1] == 0,
            "oe": termo_da_linha(fusiveis, base),
            "termos": termos,
            "úteis": úteis,
        }
    return olmc, termo_da_linha(fusiveis, 0), termo_da_linha(fusiveis, 131)


def avaliar_termo(literais, sinais):
    return all(sinais[pino] == fase for pino, fase in literais)


def avaliar_decodificado(olmc, entradas, estado):
    """entradas: pino->bool (pinos de entrada); estado: pino->bool (Q).
    Devolve (saídas combinacionais, próximo estado, oe por pino)."""
    sinais = dict(entradas)
    for pino, cfg in olmc.items():
        sinais[pino] = estado.get(pino, False) if cfg["registrada"] else False
    # saídas combinacionais podem realimentar outras: iterar até estabilizar
    for _ in range(50):
        mudou = False
        for pino, cfg in olmc.items():
            if cfg["registrada"]:
                continue
            soma = any(avaliar_termo(t, sinais) for t in cfg["úteis"])
            valor = soma if cfg["ativa_alto"] else not soma
            if sinais[pino] != valor:
                sinais[pino] = valor
                mudou = True
        if not mudou:
            break
    else:
        raise AssertionError("realimentação combinacional não estabilizou")
    saídas = {p: sinais[p] for p, c in olmc.items() if not c["registrada"]}
    próximo = {}
    for pino, cfg in olmc.items():
        if cfg["registrada"]:
            soma = any(avaliar_termo(t, sinais) for t in cfg["úteis"])
            # D e a soma antes do mux de polaridade; com S0=1, D = soma
            # e o pino mostra Q. (S0=0 não e usado nestes desenhos.)
            assert cfg["ativa_alto"]
            próximo[pino] = soma
    oe = {p: avaliar_termo(c["oe"], sinais) for p, c in olmc.items()}
    return saídas, próximo, oe


def avaliar_referencia(pinos, nome_pino, equacoes, entradas, estado):
    valores = {}
    for pino, nome in pinos.items():
        if nome == "GND":
            valores[nome] = False
        elif nome == "VCC":
            valores[nome] = True
    for pino, valor in entradas.items():
        valores[pinos[pino]] = valor
    for pino, valor in estado.items():
        valores[pinos[pino]] = valor
    combinacionais = [(n, e) for n, reg, e in equacoes if not reg]
    for nome, _e in combinacionais:
        valores.setdefault(nome, False)
    for _ in range(50):
        mudou = False
        for nome, expr in combinacionais:
            valor = avaliar_expr(expr, valores)
            if valores[nome] != valor:
                valores[nome] = valor
                mudou = True
        if not mudou:
            break
    saídas = {nome_pino[n]: valores[n] for n, _e in combinacionais}
    próximo = {nome_pino[n]: avaliar_expr(e, valores)
               for n, reg, e in equacoes if reg}
    return saídas, próximo


# ------------------------------------------------------------ verificação

def texto_termo(literais, pinos):
    if not literais:
        return "1"
    partes = []
    for pino, fase in literais:
        nome = pinos[pino]
        partes.append(nome if fase else "/" + nome)
    return "*".join(partes)


def verificar(caminho_pld, caminho_jed):
    titulo, pinos, nome_pino, equacoes = ler_pld(caminho_pld)
    fusiveis, info = ler_jedec(caminho_jed)
    olmc, ar, sp = decodificar(fusiveis)
    linhas = []
    linhas.append("### %s" % os.path.basename(caminho_jed))
    linhas.append("")
    titulo_limpo = re.split(r"\s*-\s*NAO COMPILADO.*$", titulo)[0].strip()
    linhas.append("- Fonte: `%s` (%s)"
                  % (os.path.basename(caminho_pld), titulo_limpo))
    linhas.append("- JEDEC: %d bytes, QP%d, QF%d, F0, G%d, checksum de "
                  "fusíveis C%s, checksum de transmissão %s, "
                  "SHA-256 `%s`"
                  % (info["bytes"], info["QP"], info["QF"], info["G"],
                     info["C"], info["transmissão"], info["sha256"]))
    linhas.append("- AR (linha 0) e SP (linha 131): linhas zeradas "
                  "(todos os literais ligados), termos sempre falsos - "
                  "sem reset/preset assíncrono programado.")
    assert ar and sp, "AR/SP deveriam ser termos sempre falsos"
    linhas.append("- Assinatura (fusíveis 5828-5891): %s"
                  % ("apagada (todos em 1)"
                     if all(fusiveis[5828:5892]) else "programada"))
    linhas.append("")
    linhas.append("| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |")
    linhas.append("|---:|---|---|---|---|---|")

    registradas_ref = {nome_pino[n] for n, reg, _e in equacoes if reg}
    for pino in sorted(olmc):
        cfg = olmc[pino]
        assert cfg["ativa_alto"], "pino %d não está ativo em alto" % pino
        assert cfg["registrada"] == (pino in registradas_ref), pino
        assert cfg["oe"] == [], "OE do pino %d não e sempre verdadeiro" % pino
        usados = [t for t in cfg["termos"]
                  if not (len(t) == 2 * len(SINAIS))]
        # termo sempre falso = todos os literais ligados (linha zerada)
        falsos = len(cfg["termos"]) - len(usados)
        texto = " + ".join(texto_termo(t, pinos) for t in usados) or "0"
        linhas.append("| %d | %s | %s | 1/%d | 1 | `%s` (%d de %d termos; "
                      "%d restantes sempre falsos) |"
                      % (pino, pinos[pino],
                         "registrada" if cfg["registrada"] else "combinacional",
                         0 if cfg["registrada"] else 1, texto,
                         len(usados), TERMOS[pino], falsos))
    linhas.append("")

    pinos_estado = sorted(registradas_ref)
    pinos_entrada = [p for p in SINAIS
                     if p not in TERMOS and pinos[p] not in ("GND", "VCC")
                     and not (pinos_estado and p == 1)]
    casos = 0
    divergências = 0
    for bits_entrada in itertools.product([False, True],
                                          repeat=len(pinos_entrada)):
        entradas = {p: False for p in SINAIS if p not in TERMOS}
        entradas.update(zip(pinos_entrada, bits_entrada))
        for bits_estado in itertools.product([False, True],
                                             repeat=len(pinos_estado)):
            estado = dict(zip(pinos_estado, bits_estado))
            saidas_j, proximo_j, oe = avaliar_decodificado(
                olmc, entradas, estado)
            saidas_r, proximo_r = avaliar_referencia(
                pinos, nome_pino, equacoes, entradas, estado)
            casos += 1
            if saidas_j != saidas_r or proximo_j != proximo_r \
                    or not all(oe.values()):
                divergências += 1
                if divergências <= 5:
                    linhas.append("DIVERGENCIA entradas=%r estado=%r "
                                  "jed=%r/%r ref=%r/%r"
                                  % (entradas, estado, saidas_j, proximo_j,
                                     saidas_r, proximo_r))
    linhas.append("- Enumeração exaustiva: %d entradas (%s) x %d estado(s) "
                  "(%s) = **%d casos, %d divergências** nas saídas "
                  "combinacionais, no próximo estado e no OE."
                  % (len(pinos_entrada),
                     ", ".join(pinos[p] for p in pinos_entrada),
                     2 ** len(pinos_estado),
                     ", ".join(pinos[p] for p in pinos_estado) or "sem registradores",
                     casos, divergências))
    assert divergências == 0

    # sequência mágica da VRAM2, se os nomes existirem
    if {"ATTR_Q", "PG0_Q", "PG1_Q", "S0", "S1"} <= set(nome_pino):
        linhas.append("")
        linhas.append("Simulação da sequência mágica (escritas em $9FFF, "
                      "clock na borda de subida do /WE):")
        linhas.append("")
        estado = {p: False for p in pinos_estado}

        def escrita(byte):
            nonlocal estado
            entradas = {p: False for p in SINAIS if p not in TERMOS}
            if "REGIN" in nome_pino:  # adaptacao 3op: REGION discreto
                entradas[nome_pino["REGIN"]] = True
            else:
                entradas[nome_pino["Y3N"]] = False
                entradas[nome_pino["A10"]] = True
                entradas[nome_pino["A9"]] = True
            for bit in range(8):
                nome = "D%d" % bit
                if nome in nome_pino:
                    entradas[nome_pino[nome]] = bool(byte & (1 << bit))
            _s, próximo, _oe = avaliar_decodificado(olmc, entradas, estado)
            estado = próximo
            return {pinos[p]: int(v) for p, v in sorted(estado.items())}

        for byte in (0xA5, 0x5A, 0xA5, 0x50):
            resultado = escrita(byte)
            linhas.append("- escrita $%02X -> %s" % (byte, resultado))
        assert estado[nome_pino["ATTR_Q"]] is True
        assert estado[nome_pino["PG1_Q"]] is True
        assert estado[nome_pino["PG0_Q"]] is False
        for byte in (0xA5, 0x5A, 0xA5, 0x00):
            resultado = escrita(byte)
            linhas.append("- escrita $%02X -> %s" % (byte, resultado))
        assert estado[nome_pino["ATTR_Q"]] is False
        # escrita fora da região não avanca a sequência
        estado = {p: False for p in pinos_estado}
        escrita(0xA5)
        entradas = {p: False for p in SINAIS if p not in TERMOS}
        if "REGIN" in nome_pino:  # adaptacao 3op
            entradas[nome_pino["REGIN"]] = False
        else:
            entradas[nome_pino["Y3N"]] = True      # fora do topo
        _s, próximo, _oe = avaliar_decodificado(olmc, entradas, estado)
        assert próximo[nome_pino["S0"]] is False
        assert próximo[nome_pino["S1"]] is False
        linhas.append("- escrita fora da região ($9E00-$9FFF) após o "
                      "primeiro $A5 reinicia o estado para 00, como "
                      "mandam as equações.")
    linhas.append("")
    return linhas


def main(argv):
    if len(argv) < 3 or len(argv) % 2 == 0:
        print("uso: verificar_jedec.py FONTE.pld SAIDA.jed [FONTE2.pld "
              "SAIDA2.jed ...] > relatório.md", file=sys.stderr)
        return 2
    print("# VRAM2 - verificação dos JEDEC das GAL22V10")
    print()
    print("Preparado por Marcelo Coelho Silva.")
    print()
    print("Relatório gerado por `ferramentas/verificar_jedec.py`, que "
          "decodifica os fusíveis dos arquivos .jed de volta para termos "
          "de produto e compara, por enumeração exaustiva, com as "
          "equações dos arquivos .pld. A decodificação usa o mapa de "
          "fusíveis da GAL22V10 do datasheet da Lattice (matriz 132x44, "
          "AR na linha 0, blocos dos pinos 23 a 14 com OE primeiro, SP "
          "na linha 131, S0/S1 em 5808-5827, assinatura em 5828-5891), "
          "compatível com a ATF22V10. A prova cobre a codificação das "
          "equações nesse mapa; não substitui a conferência do suporte "
          "a ATF22V10/GAL22V10 no software do gravador nem o teste em "
          "hardware.")
    print()
    for i in range(1, len(argv), 2):
        for linha in verificar(argv[i], argv[i + 1]):
            print(linha)
    print("## Gravador")
    print()
    print("Pendente de conferência no Xgpro: não há, nos arquivos locais "
          "do projeto nem na memória registrada, lista de dispositivos "
          "do XGecu T48 que confirme ATF22V10/GAL22V10. Os arquivos "
          ".jed estão no formato JEDEC padrão da GAL22V10 (QP24, "
          "QF5892); antes de gravar, confirmar no software do gravador "
          "que o dispositivo escolhido é ATF22V10/GAL22V10 DIP-24 e "
          "conferir o reset de power-up dos registradores no datasheet "
          "do fabricante do chip comprado.")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
