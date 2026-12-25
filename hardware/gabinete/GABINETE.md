# VRAM2 — cabimento no gabinete do CCE MC-1000

Preparado por Marcelo Coelho Silva.

Data: 25/12/2026. Complemento de Marcelo (25/12/2026, 16h29): *"Verificar se
os tamanhos da vram2 ligada à placa principal original, cabe dentro do
gabinete do MC 1000."* Desenho cotado da pilha de alturas:
[`pilha-alturas.svg`](pilha-alturas.svg). Base em planta:
[`../geometria/GEOMETRIA.md`](../geometria/GEOMETRIA.md); circuito e lista de
chips: [`../esquematico/ESQUEMATICO.md`](../esquematico/ESQUEMATICO.md).

## Veredito

**Cabe, condicional — com folga estimada de ≈6 mm na configuração
recomendada, e a condição é uma medida só: a altura livre sob o
teclado/tampa no exemplar.**

- Pilha recomendada (placa VRAM2 com a face inferior a **7,0 mm** acima da
  placa-mãe, soquete torneado comum de 40 pinos, MC6847 nele): topo do
  MC6847 a **16,7 mm** acima da face superior da placa-mãe. O mesmo vale
  para 6264/6116/GAL em soquete torneado no braço norte.
- Altura livre estimada sob teclado/tampa nessa região: **≈23 mm**
  (faixa honesta 18–30 mm, método na seção 4). Folga nominal
  23 − 16,7 = **≈6,3 mm**; no pior caso da faixa, ≈1,3 mm.
- Na pilha mínima (placa encostada no topo do soquete original, face
  inferior a 5,1 mm), o topo cai para **14,8 mm** e a folga nominal sobe
  para ≈8 mm — mas a folga *embaixo* da placa sobre os chips da placa-mãe
  fica em ≈0,3 mm, que não é folga: é contato esperando acontecer.
- A placa do Trucco já prova que uma pilha desse tipo fecha a tampa na
  posição do U19 (seção 4.2): o topo dela fica entre ≈14,8 e ≈17,3 mm
  conforme a construção da barra de pinos. A VRAM2 recomendada (16,7 mm)
  está dentro desse envelope provado, não além dele.
- **Não fechar layout/fabricação sem a conferência nº 1** (plastilina sob a
  tampa). Se o teto medido for menor que 18 mm, a saída é soquete de
  perfil baixo (topo 15,0 mm) ou placa mais baixa — tabela de limiares na
  seção 6. Se for 20 mm ou mais, soquete comum sobra.

O ponto que decide o desenho não é o teto: é o **plano da placa**
(`z_b`, altura da face inferior da VRAM2 acima da placa-mãe), que é
escolha de projeto via comprimento dos pinos torneados. Baixo demais
bate nos componentes debaixo; alto demais come a folga do teto. O ótimo
estimado é `z_b ≈ 7 mm`, nem o mínimo (5,1) nem a altura da plaquinha
original (≈9,4 ou mais).

## 1. Convenções e classes de medida

- `z = 0` na **face superior da placa-mãe**; z cresce para cima, em mm.
- Coordenadas em planta locais: origem no pino 1 do U18, x para leste,
  y para norte (traseira). Pela réplica (GEOMETRIA.md), U18 pino 1 está em
  (79,2; 63,8) e U19 pino 1 em (122,4; 64,0) nas coordenadas da placa-mãe
  de 204 × 171 mm — hipótese a conferir, ±1 mm.
- Contorno avaliado (dado na tarefa): faixa leste–oeste de
  **x local −7 a +101 mm** ligando U18 e U19, mais braço norte a partir do
  U18 até **y local ≈95 mm**. A largura da faixa e do braço não foram
  dadas; assumo faixa de y local −7 a +22 mm (fileiras a 15,24 mm mais
  ≈7 mm de margem de cada lado) e braço de x local −7 a +36 mm (≈43 mm de
  largura, como a plaquinha original). Se o layout fechar diferente,
  refazer a seção 5 com os números novos — as alturas não mudam.
- Classes: **F** = fato de fonte (datasheet/catálogo/documento);
  **E** = estimativa (fotogrametria, orçamento de gabinete, inferência),
  sempre com incerteza; **C** = a conferir no exemplar. Nenhuma cota
  vertical do MC-1000 tem fonte publicada — tudo que é do exemplar é E ou C.

## 2. Alturas típicas dos componentes (catálogo)

| Item | Altura acima da placa onde está montado | Classe | Fonte |
| --- | ---: | --- | --- |
| Soquete DIP estampado (dual-leaf) comum | **5,1 mm** (4,45–5,33 conforme a série) | F | TE 1-2199299-5: 5,1; TE DIPLOMATE DL: 5,33; outra série TE: 4,45 |
| Soquete DIP torneado (machined-pin) comum | **4,2 mm** | F | Mill-Max/Preci-Dip série 110; tira fêmea torneada: corpo 4,20 ±0,10 |
| Soquete torneado perfil baixo | **2,41–2,67 mm** | F | E-tec LOP/SLP: 2,41 (existe DIP-40 fileiras 15,24); Preci-Dip perfil baixo: 2,67 |
| Tira fêmea torneada 1×14 (tipo do U18, se for torneada) | **4,2 mm** de corpo | F (tipo) / C (exemplar) | idem acima; tipo no exemplar a conferir |
| Chip DIP plástico assentado direto na placa (soldado) | **4,4–5,3 mm** (máx. de datasheet); típico ≈4,6 | F | 6264: seated height máx. 4,45–4,95 conforme fabricante; GAL22V10 DIP-24: 5,33 máx.; DIP genérico: 5,08 máx. |
| Corpo do chip DIP acima do plano onde ele assenta (topo do soquete) | **≈3,9 mm** (3,6–4,3) | F/E | corpo A2 = 3,81 ±0,13 no PDIP-28 600 mil; o restante da seated height é o afastamento dos terminais, que some dentro do soquete |
| Pino torneado macho: comprimento útil de inserção | **≈3,0–3,5 mm** inseridos bastam; profundidade útil do contato ≈3,4 | F/E | tira fêmea torneada: inserção máx. 3,4, ponto de contato ≈2,5 abaixo do topo (série 1,27 mm, ordem de grandeza); pino macho torneado típico: 3,5 de pino útil |
| Barra de pinos com isolante (se usada em vez de pinos soltos) | isolante **2,5–3,0 mm** entre placa e soquete | F | barra 2,54 comum: isolante 2,50; macho torneado: 3,00 |
| Placa VRAM2 | **1,6 mm** (escolha) | — | tarefa |

Fontes web (consultadas em 25/12/2026):

- Comparativo estampado × torneado com alturas e referências a
  Assmann/TE/Mill-Max/Preci-Dip:
  https://f97.be/conexio/en/electronics/cx-10-036-dip-socket.html
- TE DIP-40 dual-leaf, altura 5,1 mm:
  https://datasheets.globalspec.com/ds/te-connectivity/1-2199299-5/ea1ee16d-dafc-45fc-a38d-9dd94f16638a
- E-tec LOP/SLP perfil baixo 2,41 mm, inclui DIP-40 de fileiras a 15,24:
  https://docs.rs-online.com/d92d/0900766b814f49fd.pdf
- Tira fêmea torneada, corpo 4,20 mm:
  https://techedom.com/product/2-54mm-pitch-machined-ic-socket-female-header-connector-straight-through-hole-4-20mm-profile-edom/
- 6264 PDIP-28 600 mil, corpo 3,81 e seated height:
  http://www.datasheet.hk/view_online.php?id=1932666&file=0467\as6c6264-55stcn_6676172.pdf
  e https://www.findchips.com/detail/HY6264ALLP-15/SK-Hynix-Inc (máx. 4,95)
- GAL22V10 DIP-24 seated height máx. 5,33:
  https://www.findchips.com/compare/GAL22V10D-15QPN--vs--5962-8984105LX
- Pino macho torneado, isolante 3,00 e pino útil 3,50:
  https://kirision.com/news/blog/machined-round-pin-vs-stamped-female-header/

Erro comum a evitar na conta: **não somar** soquete + pino inteiro +
placa + soquete + chip assentado. O pino inserido fica *dentro* do
soquete original (sobreposição de ≈3–3,5 mm) e as pernas do MC6847 ficam
*dentro* do soquete novo; do chip só conta o corpo (≈3,9) acima do topo
do soquete. Quem soma tudo acha ≈21 mm e conclui que não cabe; a pilha
real é ≈15–17 mm.

## 3. Pilha de alturas

### 3.1 No U19 (interposer do MC6847)

Modelo: `topo = z_b + 1,6 (placa) + h_soquete_novo + 3,9 (corpo do MC6847)`,
onde `z_b` é a altura da face inferior da VRAM2. O mínimo de `z_b` é a
altura do soquete original (a placa encosta nele, se os pinos forem do
comprimento certo); acima disso, `z_b` é escolha via pinos mais longos.

| Cenário | Soquete original | `z_b` | Soquete novo | Topo do MC6847 (z) | Classe |
| --- | ---: | ---: | ---: | ---: | --- |
| Original, sem VRAM2 (referência) | estampado 5,1 | — | — | **9,0** | E (tipo do soquete: C) |
| Original, sem VRAM2 | torneado 4,2 | — | — | **8,1** | E/C |
| VRAM2 mínima | estampado 5,1 | 5,1 | torneado 4,2 | **14,8** | E |
| VRAM2 mínima, tudo estampado | estampado 5,1 | 5,1 | estampado 5,1 | **15,7** | E |
| VRAM2 mínima, tudo torneado | torneado 4,2 | 4,2 | torneado 4,2 | **13,9** | E |
| **VRAM2 recomendada** | qualquer | **7,0** | torneado 4,2 | **16,7** | escolha |
| VRAM2 na altura da plaquinha original | qualquer | 9,4 | torneado 4,2 | **19,1** | E |
| VRAM2 recomendada + perfil baixo | qualquer | 7,0 | perfil baixo 2,5 | **15,0** | escolha |

Leituras:

- O acréscimo sobre o topo original do MC6847 é só
  `1,6 + h_soquete_novo` = **5,8 mm** com soquete torneado comum
  (6,7 estampado; 4,1 perfil baixo), na pilha mínima. É esse acréscimo
  que a placa do Trucco já demonstrou caber (seção 4.2).
- Pinos torneados embaixo da VRAM2: protrusão abaixo da face inferior =
  `(z_b − h_soquete_original) + inserção ≈3,2`. No recomendado
  (`z_b=7,0`, soquete original estampado 5,1): protrusão ≈5,1 mm no U19.
  Pino curto demais não alcança o contato; longo demais bate no fundo do
  soquete e levanta a placa — o comprimento se acerta depois de medir o
  soquete do exemplar (conferências 3–4).
- Se em vez de pinos soltos soldados na placa forem usadas barras de
  pinos com isolante, o isolante (2,5–3,0) entra na pilha entre placa e
  soquete, a menos que ele fique *acima* da placa ou seja removido.
  Pinos soltos torneados são a construção que mantém a conta acima.

### 3.2 No U18 e no braço norte (6264, 6116, GALs, lógica)

A placa é rígida e uma só: o mesmo `z_b` vale no U18, no U19 e no braço.
As tiras fêmeas do U18 têm altura própria (4,2 se torneadas, até ≈5,1 se
estampadas — C), em geral diferente da do soquete do U19. Quem manda no
`z_b` mínimo é o mais alto dos dois; o outro conector compensa com pino
mais longo. Exemplo no recomendado (`z_b=7,0`): pino do J1 com protrusão
≈(7,0−4,2)+3,2 = **6,0 mm** se as tiras forem torneadas de 4,2.

Topo dos chips do braço norte, por construção:

| Construção no braço | Topo (z) com `z_b=7,0` | com `z_b=5,1` | com `z_b=9,4` |
| --- | ---: | ---: | ---: |
| 6264/6116/GAL em soquete torneado 4,2 + corpo 3,9 | **16,7** | 14,8 | 19,1 |
| Em soquete estampado 5,1 + corpo 3,9 | 17,6 | 15,7 | 20,0 |
| Em soquete perfil baixo 2,5 + corpo 3,9 | 15,0 | 13,1 | 17,4 |
| Soldados direto na placa (seated ≈4,6) | 13,2 | 11,3 | 15,6 |
| Lógica HCT estreita soldada (≈4,6) | 13,2 | 11,3 | 15,6 |
| Chips por baixo do braço (face inferior) | placa topo 8,6; chip desce até ≈2,9 | — | placa topo 11,0; chip desce até ≈5,3 |

Armadilhas de altura fora dos chips (todas E, conferir no layout):

- **Eletrolítico radial** de 10 µF (C11/C16 do esquemático) em pé tem
  7–11 mm acima da face superior da placa: topo até `z_b+1,6+11` =
  19,6 no recomendado — **mais alto que o MC6847**. Usar cerâmico,
  tântalo baixo ou deitar o eletrolítico. Teto de projeto para qualquer
  passivo: ≤6 mm acima da face superior (topo ≤14,6 no recomendado).
- **Jumpers JP1–JP4** com shunt: ≈6–6,5 mm acima da face superior,
  topo ≈15,1 no recomendado — abaixo do MC6847, ok, mas não empilhar
  jumper sob a parte mais baixa do teclado sem conferir.
- **LED** em pé e resistores axiais em pé idem: deitar ou limitar a 6 mm.

### 3.3 Embaixo da placa: o que manda no `z_b` mínimo útil

Componentes da placa-mãe sob a faixa e sob o braço (mapa em
GEOMETRIA.md: 74LS244 à frente do U19; Z80 U13 e RAM U6–U8 sob o braço;
capacitores de desacoplamento; diodos/capacitor da fonte e dedos da
expansão na borda traseira):

| Obstáculo sob a VRAM2 | Topo estimado (z) | Classe |
| --- | ---: | --- |
| DIP soldado direto (Z80, RAM, 244 se soldados) | ≈4,6 típico, até 5,3 | F (faixa) / C (exemplar) |
| DIP em soquete na placa-mãe (se algum estiver) | 8,1–9,0 | E/C |
| Capacitor cerâmico disco em pé / desacoplamento | 5–8 | E/C |
| Capacitor eletrolítico da fonte (traseira) | 10–16, posição exata desconhecida | E/C |
| Caudas de solda dos soquetes da própria VRAM2, para baixo | 0,5–1,5 abaixo da face inferior se não aparadas | E |

Folga embaixo = `z_b − topo do obstáculo − caudas`. Com `z_b=5,1` e DIP
soldado de 4,8: ≈0,3 mm antes das caudas — inviável sem mapa de
obstáculos conferido e caudas aparadas rente. Com **`z_b=7,0`**: ≈2,2 mm
sobre DIP soldado, cobre cerâmico de até ≈6,5, e ainda deixa o topo em
16,7. Se houver chip soqueteado ou eletrolítico alto sob o braço, nem
7,0 basta naquele ponto — aí ou o contorno desvia, ou o `z_b` sobe e o
topo vai junto (seção 6).

### 3.4 A plaquinha original como prova de envelope

A plaquinha original (≈108 × 43 mm, fotogrametria ±5 mm) tem os 6116
**por baixo**, em balanço a partir do conector, extremidade livre quase
na borda traseira, sobre Z80 e RAM (GEOMETRIA.md). Disso sai um limite
inferior para a altura dela, mesmo sem nenhuma medida vertical publicada:

- chip por baixo desce ≈4,1 mm abaixo da face inferior dela
  (corpo 3,9 + afastamento);
- para limpar DIP soldado de ≈4,8 na placa-mãe com 0,5 de folga:
  face inferior dela a **z ≥ ≈9,4**, face superior a **z ≥ ≈11,0** —
  e isso *cabe* sob a tampa ao longo de todo o braço até a traseira (F:
  é a máquina de fábrica). Se a RAM sob ela for soqueteada, os números
  sobem para ≈13,1/14,7 (E/C).
- Logo: o envelope provado de fábrica ao longo do braço norte é pelo
  menos z ≈11 (provavelmente mais), e o envelope provado no U19 pelo
  Trucco é z ≈14,8–17,3. A VRAM2 recomendada põe 16,7 nos dois lugares:
  dentro do provado no U19, acima do mínimo provado no braço — o braço é
  onde a conferência de teto mais importa, porque lá o teto é a tampa
  traseira (sem teclado) e a altura dela é desconhecida.

## 4. Altura livre sob teclado/tampa

Nenhuma fonte publica a cota interna. Três vias independentes, todas E:

### 4.1 Orçamento do gabinete

- Gabinete total **44 mm** de altura: é o número do folheto do Rabbit
  RX83, mesma família/mesma carcaça (212 × 175 × 44 mm), lançado depois
  como GEM 1000 e como CCE MC-1000 — **não é medida do MC-1000**; a
  estimativa anterior de 44–45 mm fica declarada como tal (E).
  Fonte: https://archive.org/details/RabbitComputerRX83FlyerfromSummer1983CES
- Placa-mãe 204 × 171 mm (réplica, F de fonte secundária) num gabinete de
  212 × 175: a placa quase encosta nas paredes (≈4 mm por lado na
  largura; na profundidade as contas nem fecham com parede de 2 mm, sinal
  de que as cotas do folheto são arredondadas — não usar para folga de
  milímetro).
- Descontos estimados: face superior da placa-mãe a 8–12 mm acima da
  face externa inferior (parede inferior ≈2, afastadores, caudas de
  solda, dedos de expansão); teto interno (face inferior do teclado ou
  da tampa) a 6–10 mm abaixo da face externa superior na região do
  teclado (parede ≈2, placa do teclado 1,6, teclas chiclete e curso).
- Altura livre sobre a placa-mãe = 44 − (8…12) − (6…10) = **22–30 mm**,
  nominal ≈26 na altura máxima do gabinete. A carcaça é inclinada
  (teclado em cunha): na faixa U18/U19, a ≈40% da profundidade a partir
  da frente, a altura externa pode ser 0–4 mm menor que o máximo.
  Adoto **teto ≈23 mm, faixa 18–30 mm** sobre a faixa; sobre o braço
  norte traseiro, sem teclado, o teto tende ao topo da faixa, mas a
  inclinação da tampa traseira é desconhecida (C).

### 4.2 Prova prática: placa do Trucco no soquete

Victor Trucco fez uma placa que entra direto no soquete original do
MC6847, com soquete novo de 40 pinos para o chip e barra de pinos para a
placa-mãe, PLD GAL22V10 na mesma placa, sem levantar pino nem soldar fio
(F, relato dele: https://www.victortrucco.com/Diversos/MC1000/MC1000).
A pilha dela na posição do U19 é a mesma conta da seção 3.1:
14,8 mm se os pinos forem soltos e a placa encostar no soquete original
estampado; até ≈17,3 mm se a barra de pinos tiver isolante de 2,5 entre
placa e soquete. Ele relata a máquina rodando com a placa; que a tampa
fechava é inferência razoável, não fato declarado (E). Vale como prova
de que **alguma** pilha de ≈15–17 mm cabe no U19 — não prova folga
restante nem diz nada do braço norte.

### 4.3 Teclado cobre a região U18/U19?

O teclado é uma placa de circuito impresso com teclas chiclete (50
teclas), desconectado na frente ao abrir a tampa (F, relato do Trucco).
A faixa da VRAM2 fica a y global ≈57–86 mm da borda frontal da
placa-mãe, ou seja, 33–50% da profundidade. Um teclado de 5 fileiras de
chiclete ocupa tipicamente 90–110 mm de profundidade a partir da frente:
**provavelmente a faixa U18/U19 fica sob a parte traseira do teclado**,
e o braço norte (y global até ≈159) sai debaixo do teclado e fica sob a
tampa traseira (E, incerteza ±20 mm na borda traseira do teclado — C,
conferência nº 2). Consequência prática: o teto sobre o MC6847 é a face
inferior da placa do teclado, que é plana e conhecida depois de medir;
sobre o braço, é a tampa, possivelmente inclinada e com nervuras.

## 5. Contorno em planta contra os vizinhos

Coordenadas globais na placa-mãe (local + (79,2; 63,8); réplica, ±1 mm):

| Borda da VRAM2 | Local | Global | Vizinho e folga |
| --- | ---: | ---: | --- |
| Oeste da faixa e do braço | x=−7 | x=72,2 | 72,2 mm até a borda oeste da placa-mãe; ROM/Z80 a oeste do braço (GEOMETRIA) — folga lateral ampla, C no detalhe |
| Leste da faixa | x=+101 | x=180,2 | 23,8 mm até a borda leste da placa-mãe; corpo do MC6847 termina em x≈173, margem ≈7 mm além do chip; conector de joystick da lateral direita e saídas RF/vídeo da lateral direita: corpo do DE-9 avança tipicamente 15–20 mm para dentro da borda, borda interna estimada x≈184–189, folga estimada **4–9 mm** (E/C) |
| Sul da faixa (assumido) | y=−7 | y=56,8 | 74LS244 à frente do U19: se o corpo deles passar de y=56,8, ficam sob a faixa e a altura deles entra na conta da seção 3.3 (C) |
| Norte da faixa (assumido) | y=+22 | y=85,8 | Módulo de RF a leste/atrás do MC6847: se a caixa metálica começar antes de y=85,8 na faixa de x 150–180, há conflito em planta ou de altura (caixa de RF tipicamente 10–15 mm alta) — **item crítico a conferir** (C) |
| Leste do braço (assumido) | x=+36 | x=115,2 | Sobre a coluna dos pinos 14/15 do U18 (x=112,2), como a plaquinha original; a leste ficam 244s/RF, fora do braço (E/C) |
| Norte do braço | y=+95 | y=158,8 | 12,2 mm até a borda traseira; dedos da expansão 2×25 na borda traseira: se os dedos começarem antes de y=158,8, o braço passa sobre eles (a plaquinha original ia até y≈169, sobre essa região, então envelope em planta provado além do braço — F/E). Capacitor/diodos da fonte na traseira sob o braço: altura é o risco, não a planta (C) |

Fechar a tampa: em planta a VRAM2 está inteira dentro do contorno da
placa-mãe (x 72–180 de 204; y 57–159 de 171), sem avançar sobre paredes,
conectores laterais ou dedos de expansão além do que a plaquinha
original já ocupava. O único vizinho que pode invadir o contorno é a
caixa do RF no canto nordeste da faixa e, em altura, o capacitor da
fonte sob a extremidade do braço. Ambos são conferência, não cálculo.

## 6. Alternativas se não couber, com altura ganha

Ganhos sobre a configuração recomendada (topo 16,7; `z_b=7,0`; soquete
torneado comum), salvo indicação:

| Mudança | Altura ganha | Consequência |
| --- | ---: | --- |
| Soquete novo perfil baixo (2,41–2,67) no U19 e nos chips do braço | **1,5–1,8 mm** | vida de contato declarada menor (100 ciclos no E-tec LOP) |
| Baixar o plano da placa `z_b` 7,0 → 5,1 (pinos mais curtos) | **1,9 mm** | Sem peça nova; paga com folga embaixo ≈0,3 mm sobre DIP soldado — só com mapa de obstáculos conferido e caudas aparadas |
| Soquete torneado sem corpo: receptáculos soltos soldados nos furos da placa, cabeça rente | **≈3,2–3,7 mm** | 40 receptáculos soltos por soquete, alinhamento com gabarito (o próprio chip), solda um a um; perde a moldura que guia o chip |
| MC6847 soldado direto na VRAM2 (sem soquete novo) | **4,2 mm** | Perde reversibilidade e troca do chip; calor de solda no chip de vídeo; **não recomendado** |
| 6264/6116 soldados direto no braço (manter GAL em soquete) | **4,2 mm** no braço | SRAM não precisa sair; troca vira dessolda. GAL soldada ganha o mesmo mas perde reprogramação — manter GAL em soquete, de preferência perfil baixo |
| Chips do braço por baixo da placa (como a original) | topo do braço cai para `z_b+1,6`; com `z_b=9,4`, **5,7 mm** contra o recomendado | Exige `z_b≥≈9,4` (levanta o U19 para 19,1), montagem e manutenção por baixo, pinagem espelhada a conferir chip a chip |
| Placa de 1,0 mm em vez de 1,6 | **0,6 mm** | Flexão maior numa placa de 108 mm apoiada em dois conectores; fabricação semelhante |
| Trocar soquete estampado por torneado (se o desenho partir do estampado) | **0,9 mm** | Torneado já é a recomendação |

**Menor mudança que resolve, em ordem:** (1) pinos no comprimento certo
para `z_b≈7` com soquetes torneados comuns — é a recomendação e não
custa nada além do acerto de comprimento; (2) se o teto medido ficar
entre 16,5 e 18,5 mm, soquete perfil baixo no U19 (topo 15,0);
(3) se ficar abaixo de 16,5, perfil baixo + `z_b` mínimo (topo 13,1) ou
receptáculos sem corpo; (4) soldar o MC6847 só em último caso.

Limiares de decisão pela altura livre medida no exemplar (teto sobre
U19 e sobre o braço, o menor dos dois manda; folga de segurança 1,5 mm
já incluída):

| Teto medido | Construção que cabe |
| ---: | --- |
| ≥ 18,2 mm | Recomendada: `z_b=7,0`, soquetes torneados comuns (topo 16,7) |
| 16,5–18,2 mm | Perfil baixo no U19 e no braço (topo 15,0), ou `z_b=5,1` com torneado comum (14,8) se o embaixo permitir |
| 14,6–16,5 mm | Perfil baixo + `z_b=5,1` (topo 13,1) |
| < 14,6 mm | Receptáculos sem corpo ou MC6847 soldado; rever o conceito de plano da placa |

## 7. Conferências no exemplar (numeradas)

Ferramentas: paquímetro, régua metálica, esquadro, plastilina/massa de
modelar, lâminas ou tiras de cartão de espessura conhecida, lanterna,
câmera com régua no quadro. As de altura (1–6) decidem o veredito; as de
planta (7–10) fecham o contorno. Complementam, sem repetir, as 14 de
GEOMETRIA.md — onde houver sobreposição, vale a medida mais direta.

1. **Altura livre (teto) sobre U19, sobre U18 e sobre a extremidade do
   braço.** Bolinha de plastilina de altura conhecida (≈20 mm) sobre o
   MC6847, fechar a tampa com os parafusos, abrir e medir a espessura
   esmagada; repetir sobre o conector U18 e sobre um ponto a
   y global ≈155 mm (extremidade do braço, com a plaquinha original
   removida e um calço de altura conhecida no lugar). Somar a altura do
   ponto de apoio para obter o teto acima da placa-mãe em cada lugar.
   É a medida que confirma ou derruba a folga de ≈6 mm.
2. **Borda traseira do teclado.** Com a tampa aberta, distância da borda
   frontal da placa-mãe à borda traseira da placa do teclado, e se ela
   cobre U18/U19. Fotografia de cima com régua.
3. **Soquete do MC6847:** tipo (estampado/torneado), altura do corpo
   acima da placa-mãe, altura do topo do chip montado (esperado 8,1 ou
   9,0 conforme o tipo).
4. **Tiras fêmeas do U18:** tipo, altura do corpo, e profundidade útil
   (até onde um pino entra sem forçar). Junto com o item 3, fixa o
   comprimento de protrusão dos pinos da VRAM2 para `z_b=7,0`.
5. **Plaquinha original montada:** altura da face inferior e da superior
   junto ao conector e na extremidade livre; folga entre os 6116 de
   baixo e o topo do Z80/RAM (lâminas de cartão). Confirma o envelope
   z≈9,4/11,0 inferido e o empeno do balanço.
6. **Obstáculo mais alto sob a faixa e sob o braço**, com a plaquinha
   fora: listar e medir (Z80, RAM — soldados ou soqueteados? —, 244s,
   cerâmicos, capacitor e diodos da fonte na traseira). Decide se
   `z_b=7,0` basta embaixo ou se o contorno/`z_b` muda.
7. **Caixa do RF:** posição dos cantos (x, y a partir das bordas da
   placa-mãe) e altura. Decide o canto nordeste da faixa.
8. **Joystick lateral direito e saídas RF/vídeo:** quanto o corpo dos
   conectores avança para dentro a partir da borda leste, e a altura
   deles na faixa de y 57–86.
9. **Dedos da expansão e capacitor da fonte:** y onde começam os dedos;
   posição e altura do capacitor grande em relação ao braço
   (x global 72–115).
10. **Gabinete por fora:** altura externa na frente, no meio e atrás
    (cunha), e profundidade/largura reais — substitui o folheto do RX83
    por medida do MC-1000 e calibra o orçamento da seção 4.1.

## 8. O que continua aberto

- O veredito é condicional por uma medida (item 1). Todo o resto —
  pilha, contorno, alternativas — está fechado em número e só espera
  essa cota e o mapa de obstáculos (item 6).
- Tipo e altura reais do soquete do U19 e das tiras do U18 (itens 3–4)
  movem a pilha mínima entre 13,9 e 15,7 mm, mas não movem a
  recomendada, porque nela quem fixa o plano é o comprimento do pino.
- Largura real da faixa e do braço no layout final: se diferirem do
  assumido na seção 1, refazer a seção 5.
