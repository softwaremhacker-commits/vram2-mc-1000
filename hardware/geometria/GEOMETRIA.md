# Geometria — conector da plaquinha de VRAM × soquete do MC6847

Preparado por Marcelo Coelho Silva.

Data: 25/12/2026. Desenho cotado: [`geometria.svg`](geometria.svg) (vista de cima, placa-mãe com a borda traseira/expansão em cima; cotas em mm).

## Placar

- **Correção de premissa importante:** o conector de 28 pinos **não** é um bloco 2×14 no meio da plaquinha, nem duas fileiras nas duas extremidades dela. É um **footprint compacto tipo DIP-28** (duas fileiras de 14, passo 2,54 mm, fileiras a 15,24 mm) numa **extremidade** da plaquinha; a plaquinha sai em balanço para trás, sobre a placa-mãe — daí o "trampolim". Quem prova: Victor Trucco, ao trocar a plaquinha por um 6264, diz "primeiro precisamos remover os conectores originais; no lugar, colocamos um soquete comum de 28 pinos" — ou seja, os conectores originais ocupam exatamente o lugar de um soquete DIP-28 comum. A foto sem plaquinha do repositório da réplica mostra duas tiras fêmeas de 14 vias lado a lado nesse ponto (U18), e a foto com plaquinha mostra a placa longa saindo desse ponto até quase a borda traseira.
- **Distância conector × MC6847 (réplica de Clemar Folly Jr., a conferir no exemplar):** centros a **50,8 mm** um do outro, na mesma linha leste–oeste (Δy = 0,2 mm); pino 1 a pino 1 = **43,18 mm**; coluna de pinos mais próxima (pinos 14/15 do conector × pinos 1/40 do MC6847) a **10,16 mm**. Os dois têm a mesma orientação: eixo longo leste–oeste, pino 1 no canto sudoeste (frente-esquerda, olhando da frente da máquina).
- **Plaquinha original (fotogrametria, ±5 mm):** ≈ **108 × 43 mm**, chips por baixo, extremidade livre quase encostando na borda traseira, passando sobre Z80 e RAM. Só o conector a apoia — nenhum outro apoio aparece nas fotos.
- **Altura livre sob teclado/tampa e altura da plaquinha: sem fonte.** Nenhuma fonte consultada traz medida vertical. É o item nº 1 da lista de conferências no exemplar.

## Fontes e método

Locais: `~/workspace/projects/vram2/*.md`; `~/workspace/projects/mc1000-esquemas/RELATORIO.md`, folhas n35 (plaquinha 39726-0: esquemático + fotolitos) e n36, `CCE_MC-1000.kicad_sch`, `mc-1000_esquema-original.png`; `~/workspace/projects/mc1000-site-usuarios/ANALISE.md`.

Web pública: site dos usuários (Mods/Hardware), página do Victor Trucco (só via trechos de busca — a página em si não abriu no fetch; nada aqui depende de foto dela), e o repositório da réplica de Clemar Folly Jr. (`github.com/clemarfolly/MC-1000`), de onde vieram, pelo conector GitHub: o **boardview** `boardview/CCE_MC-1000_Rev1.brd` (posição de cada pino, em mils — 100 mil = 2,54 mm; contorno 8031×6732 mil = 204,0×171,0 mm, conferindo com os 204×171 mm declarados), o README de fabricação e as fotos `Fotos Originais/MC-1000_F1.jpg` (sem plaquinha, tiras vermelhas do U18 visíveis), `MC-1000_F2.jpg` (com plaquinha) e `MC-1000_F3.jpg` (com 6264 no lugar).

Ressalvas de fonte, sem exceção:

1. A réplica foi desenhada **sem acesso à placa original**, a partir do fotolito do manual e de fotos, e **não foi produzida nem validada**. As coordenadas abaixo são da réplica: servem como hipótese cotada para conferir, não como medida do exemplar. A grade é de 100 mil (2,54 mm), então nem a réplica promete melhor que ~±1 mm contra o original.
2. Na réplica, U18 é um **6264 em footprint DIP28_15.24** — o autor aboliu a plaquinha. A posição só vale para o conector da plaquinha porque o Trucco afirma que o soquete DIP-28 comum entra "no lugar" dos conectores originais, e porque a foto F1 mostra as duas tiras nesse ponto. Se no exemplar as tiras estiverem deslocadas em relação ao footprint do 6264, a cota muda.
3. Os fotolitos da folha n35 **não estão em escala utilizável** para medir a plaquinha: a razão entre passo de pino e distância entre fileiras dos 6116 no desenho não fecha com nenhum encapsulamento DIP-24 (largo: fileiras a 15,24 mm). Servem para topologia (4 posições de chip, conector numa extremidade, texto "CCE IND BRAS 39726-0" nessa extremidade), não para cota. A folha n36, aliás, não é a placa-mãe: o fotolito 39731-1 com edge 2×25 e 8×4864 é a expansão de RAM — não usar para geometria da placa-mãe.
4. Fotogrametria da plaquinha: mapeamento afim grosseiro da foto F2 usando os cantos da placa-mãe (204×171 mm) como referência, com a plaquinha elevada (mais perto da câmera, escala um pouco maior) e perspectiva não corrigida. Incerteza declarada: **±5 mm** em cada dimensão/posição da plaquinha. A razão comprimento/largura do fotolito n35 (2,56) confere com a da foto (108/43 = 2,51), o que sustenta a ordem de grandeza, não os milímetros.

Sistema de coordenadas usado abaixo e no SVG: origem no canto sudoeste da placa-mãe (frente-esquerda), x para leste (direita, olhando da frente), y para norte (traseira, borda da expansão). É a orientação das fotos F1/F2.

## Medidas

### Fato de fonte

| Item | Valor | Fonte |
|---|---|---|
| Placa-mãe da réplica | 204,1 × 171,1 mm, dupla face, 1,6 mm | README de fabricação da réplica |
| Conector da plaquinha | 28 pinos, 2 fileiras de 14; pinagem completa (pino 1 = /Y0 … pino 27 = /Y3, pino 28 = /Y2) | Folha n35 / RELATORIO §7 |
| Conectores originais ocupam o lugar de um soquete DIP-28 comum | — | Trucco (trecho de busca) |
| Footprint U18 na réplica | DIP28, fileiras a 15,24 mm (600 mil), passo 2,54 mm | `CCE_MC-1000.kicad_sch` (DIP28_15.24) + boardview |
| Footprint U19 (MC6847) na réplica | DIP40, fileiras a 15,24 mm, passo 2,54 mm | idem (DIP40_15.24) + boardview |
| MC6847 soqueteado; placa do Trucco entra no soquete, chip vai para a placa, sem levantar pino nem soldar fio; na placa dele o soquete novo fica nos furos da esquerda e a barra de pinos nos da direita, PLD em direção oposta ao VDP | — | Trucco / INTERPOSER.md |
| 6116 (HM6116P-3) | DIP-24 largo: fileiras a 15,24 mm, passo 2,54 mm, corpo ≈31,75×13,7 mm, altura assentado ≈4,6–5,7 mm | busca web (datasheet/resumo de encapsulamento) |
| Plaquinha suspensa "como um trampolim" no meio da placa-mãe, 3× 6116 + espaço/trilhas do 4º | — | Site dos usuários (Mods) |

### Coordenadas da réplica (boardview, mil → mm) — hipótese a conferir

| Ponto | x (mm) | y (mm) |
|---|---:|---:|
| U18 pino 1 | 79,2 | 63,8 |
| U18 pino 14 | 112,2 | 63,8 |
| U18 pino 15 | 112,2 | 79,0 |
| U18 pino 28 | 79,2 | 79,0 |
| **U18 centro** | **95,7** | **71,4** |
| U19 pino 1 | 122,4 | 64,0 |
| U19 pino 20 | 170,6 | 64,0 |
| U19 pino 21 | 170,6 | 79,2 |
| U19 pino 40 | 122,4 | 79,2 |
| **U19 centro** | **146,5** | **71,6** |

Orientação dos dois, idêntica: eixo longo leste–oeste (paralelo à borda traseira); fileira da frente (sul) com pinos 1→14 (U18) e 1→20 (U19) de oeste para leste; fileira de trás (norte) com 28→15 e 40→21 de oeste para leste. Pino 1 no canto sudoeste; entalhe do chip voltado para oeste. Nas fotos, o MC6847 está com o texto legível da frente e o entalhe à esquerda, e o rótulo U19 à esquerda do chip — coerente com a réplica.

Distâncias derivadas (aritmética sobre a tabela, não medida nova):

- Centro a centro: **Δx = 50,8 mm, Δy = 0,2 mm** (praticamente alinhados).
- Pino 1 a pino 1: **43,18 mm**.
- Vão entre colunas de pinos vizinhas (U18 pinos 14/15 em x=112,2 × U19 pinos 1/40 em x=122,4): **10,16 mm** — é o espaço livre entre os dois corpos para uma ponte VRAM2 leste–oeste, antes de contar corpo de soquete/conector.
- Extensão dos pinos: U18 33,02 mm (13 passos) × 15,24 mm entre fileiras; U19 48,26 mm (19 passos) × 15,24 mm.

### Inferência fotogramétrica (foto F2, ±5 mm)

- **Plaquinha ≈ 108 mm (frente–trás) × 43 mm (leste–oeste).** Borda da frente ≈9–10 mm à frente do centro do conector (logo à frente da fileira sul de pinos); borda de trás a ≈2 mm da borda traseira da placa-mãe; bordas laterais em x≈69 e x≈112 mm — ou seja, a borda leste da plaquinha fica aproximadamente sobre a coluna dos pinos 14/15, e sobra margem maior a oeste do pino 1 (onde fica a faixa de terra e o texto 39726-0 na foto). Essa assimetria é a parte menos confiável da fotogrametria: conferir no exemplar antes de usar como cota de recorte.
- **Chips por baixo da plaquinha**, face de solda para cima (a foto mostra só pads e trilhas; nenhum corpo de chip por cima). Quatro posições ao longo do comprimento, eixo longo dos 6116 atravessado (leste–oeste), coerente com corpo de 31,75 mm cabendo na largura de ≈43 mm.
- **Apoio único no conector**, extremidade de trás livre sobre Z80 (U13), RAM (U4–U11) e perto dos dedos da expansão. Nenhum pé, espaçador ou parafuso aparece nas fotos F1/F2. "Trampolim" é balanço, não ponte apoiada nas duas pontas.
- O que fica **sob** a faixa da plaquinha (x≈69–112, do conector até a borda traseira), pela réplica: Z80 U13, RAM U6/U7/U8, capacitores de desacoplamento e, na borda traseira, diodos/capacitor da fonte (D1/D2/C1) e os dedos da expansão J3. Qualquer VRAM2 que repita esse formato herda esse mapa de obstáculos por baixo; a altura dos componentes sob ela manda na altura mínima da placa.

### Sem fonte — a conferir no exemplar

- Altura livre sob o teclado/tampa sobre U18, sobre U19 e sobre a extremidade livre da plaquinha (a tampa é inclinada; a cota muda com y).
- Altura da plaquinha original: comprimento dos pinos do conector, altura das tiras fêmeas na placa-mãe, distância placa-mãe → face inferior da plaquinha e → face superior, folga entre chips de baixo e componentes da placa-mãe.
- Tipo exato dos pinos da plaquinha (redondo torneado? quadrado? comprimento, diâmetro) e das tiras fêmeas (altura do corpo, profundidade útil).
- Dimensões exatas da plaquinha, posição do conector em relação às bordas dela, espessura.
- Soquete do MC6847 no exemplar: tipo (torneado/estampado), altura do corpo, e se o chip está mesmo em soquete em todas as revisões.
- Deslocamento e dimensões da plaquinha do Trucco (soquete à esquerda, pinos à direita — quanto de offset, em mm, não consta em nenhuma fonte acessível).

## Implicação para a VRAM2

A ponte entre os dois pontos é curta e reta: 50,8 mm centro a centro, mesma linha, mesma orientação, vão de 10,16 mm entre colunas vizinhas. Uma placa VRAM2 em "L" ou "T" — faixa leste–oeste ligando conector e soquete do MC6847, com a parte de memórias saindo para trás a partir do conector como a original — respeita o mapa de obstáculos conhecido. O que **não** dá para fechar sem o exemplar é a pilha vertical: altura do soquete do MC6847 + placa + soquete novo + chip, contra a tampa/teclado; e a altura do conector da plaquinha contra os componentes sob a faixa traseira. A placa do Trucco prova que **alguma** pilha interposer cabe sob a tampa na posição do U19, mas sem cota — não prova que cabe a pilha da VRAM2 com memórias e lógica.

## Conferências mecânicas no exemplar (numeradas)

Ferramentas: paquímetro (0,05 mm), régua metálica, esquadro, lâminas calibradoras ou tiras de papel/cartão de espessura conhecida, massa de modelar ou plastilina, lanterna, câmera do celular com régua no quadro.

1. **Altura livre sobre U19 e sobre U18.** Com a tampa/teclado montados e parafusados, medir do topo da placa-mãe à face interna da tampa/teclado sobre o centro do MC6847 e sobre o centro do conector. Método sem abrir depois: bolinha de plastilina de altura conhecida sobre o chip, fechar a tampa, abrir e medir a espessura esmagada com o paquímetro. Repetir sobre a extremidade livre da plaquinha (borda traseira), onde a tampa é mais alta ou mais baixa conforme a inclinação.
2. **Altura da plaquinha montada.** Plaquinha encaixada: distância da face superior da placa-mãe à face inferior e à face superior da plaquinha, junto ao conector e na extremidade livre (a diferença denuncia empeno/inclinação do balanço). Medir com paquímetro de profundidade ou lâminas entre placa-mãe e plaquinha, sem forçar.
3. **Folga chips × placa-mãe.** Com a plaquinha encaixada, passar lâminas/tiras de cartão entre os 6116 de baixo e o topo do Z80 e das RAM; registrar a maior espessura que passa sem levantar a plaquinha. É a folga que a VRAM2 precisa preservar ou superar.
4. **Dimensões da plaquinha fora da máquina.** Comprimento, largura, espessura; distância de cada borda à fileira de pinos mais próxima e ao pino 1; posição das quatro posições de chip. Fotografar frente e verso com régua metálica encostada, câmera perpendicular.
5. **Pinos do conector da plaquinha.** Comprimento livre abaixo da placa, diâmetro (paquímetro, sem apertar), seção redonda ou quadrada, material/cor. Contar e confirmar 2×14 e qual pino é o 1 (continuidade com /Y0 ou marca na placa).
6. **Tiras fêmeas na placa-mãe (U18).** Altura do corpo acima da placa-mãe, largura, comprimento; passo conferido medindo do pino 1 ao 14 e dividindo por 13 (esperado 33,02/13 = 2,54 mm); distância entre fileiras (esperado 15,24 mm). Confirmar se são duas tiras 1×14 separadas ou um soquete DIP-28 inteiro.
7. **Posição do conector na placa-mãe.** Distância do pino 1 às bordas oeste e sul da placa-mãe (esperado pela réplica: x=79,2, y=63,8 mm) e do pino 14/15 à borda leste. Medir com régua/esquadro a partir das bordas, não de componentes vizinhos.
8. **Soquete do MC6847 (U19).** Confirmar que é soquete (não chip soldado), tipo de contato, altura do corpo, altura do topo do chip montado acima da placa-mãe. Posição do pino 1 às bordas oeste/sul (esperado x=122,4, y=64,0 mm) e orientação do entalhe.
9. **Distância conector × soquete.** Pino 1 a pino 1 (esperado 43,18 mm) e vão entre a coluna 14/15 e a coluna 1/40 (esperado 10,16 mm), medidos com paquímetro entre centros estimados dos furos/pinos. É a cota que governa a ponte da VRAM2.
10. **Obstáculos sob a faixa traseira.** Com a plaquinha fora, listar o componente mais alto sob a faixa x≈69–112 mm do conector à borda traseira (Z80, RAM, capacitores, diodos da fonte) e medir a altura de cada um acima da placa-mãe. Fotografar a área com régua.
11. **Obstáculos ao redor de U19.** Altura e distância do módulo de RF (à direita/atrás do MC6847), do conector de joystick e dos 74LS244 à frente — limitam quanto a placa interposer pode crescer para cada lado além do footprint DIP-40.
12. **Teclado.** Distância da face inferior da placa do teclado à placa-mãe na região de U18/U19, e se o teclado cobre essa região ou só a metade da frente. Medir com plastilina como no item 1, ou com a tampa aberta e esquadro, descontando a espessura da tampa.
13. **Folga lateral da plaquinha.** Distância das bordas laterais da plaquinha montada ao módulo de RF (leste) e aos ROM/Z80 (oeste), e da extremidade livre aos dedos da expansão e ao capacitor grande da fonte.
14. **Repetibilidade do encaixe.** Quantas vezes a plaquinha entra/sai sem folga perceptível e se ela balança lateralmente encaixada (deslocamento da extremidade livre com toque leve, medido contra régua). Decide se a VRAM2 precisa de apoio mecânico próprio.

## O que continua aberto

- Nenhuma cota vertical tem fonte: itens 1–3 e 12 são bloqueantes para fechar a pilha do interposer.
- As coordenadas em planta são da réplica não validada; itens 6–9 confirmam ou corrigem cada uma no exemplar.
- A plaquinha do Trucco não tem dimensões publicadas acessíveis; o offset soquete×pinos dele não deve ser copiado sem medida.
