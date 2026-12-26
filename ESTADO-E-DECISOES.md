# Estado e decisões

Preparado por Marcelo Coelho Silva.

## Estado em 25/12/2026

Conceito nomeado e especificado em 25/12/2026 e, por ordem de Marcelo no
mesmo dia, **projetado**: esquemático completo com netlist pino a pino,
geometria cotada, verificação de cabimento no gabinete e layout KiCad
em fechamento de roteamento. Ver [PROJETO.md](PROJETO.md). Nada comprado
ou fabricado; fabricação só com aprovação expressa e depois das
conferências mecânicas no exemplar.

Fatos estabelecidos pelas fontes:

- Plaquinha de VRAM suspensa com 3× 6116 e espaço/trilhas para o quarto chip; alternativa de fábrica com 6264 único nos jumpers da placa-mãe.
- Conector da plaquinha é footprint compacto tipo DIP-28 numa extremidade, com /Y3 do quarto chip já decodificado no pino 27; escrita da CPU no plano de atributos pela janela $9800–$9FFF sob a concessão /MS existente.
- MC6847 soqueteado, com precedente de placa no soquete sem fio nem pino levantado.
- Precedente PC-6001 de atributos por célula comandando os pinos de modo, inclusive INT/EXT.
- Nas ROMs novas, `COLOR2` já muda a paleta do texto globalmente; atributos refinam por célula.
- Centros U18 × U19 a 50,8 mm na mesma linha (boardview da réplica de Clemar Folly Jr., não validada — hipótese a conferir).

## Decisões de Marcelo (25/12/2026)

1. **2 chips de memória**: 6264 (dados) + 6116 (atributos).
2. **MC6847 alojado na VRAM2** em interposer, substituindo a plaquinha.
3. **Compatibilidade física** com a placa principal e **cabimento no
   gabinete** como requisitos — verificado: cabe, condicional, folga
   estimada de ≈6,3 mm (GABINETE.md).

Decisões de desenho tomadas no projeto (reversíveis por jumper/DNP):
liga/desliga por jumper + sequência mágica, nasce desligado; latch de
atributo como footprint DNP para teste A/B; A/S pelo bit 7 como opção
de jumper, padrão porta $80.

## Pendências

- Fechar roteamento: rodada 25–26/12/2026 zerou clearance/solder-mask, mas restam 24 unconnected (11 redes de sinal + zona GND); gargalo e menor mudança em hardware/layout/LAYOUT.md. Gerbers parciais não fabricáveis.
- JEDEC das GALs gerado e verificado por equivalência exaustiva (hardware/esquematico/VERIFICACAO-JEDEC.md); suporte ATF22V10/GAL22V10 no XGecu T48 a conferir no Xgpro.
- Conferências no exemplar: cotas J1×J2, teto sob tampa (plastilina),
  obstáculos sob faixa/braço, caixa do RF, gênero/passo dos pinos,
  temporização da concessão e da fronteira da célula.
- Fabricação e compra só com aprovação expressa.
