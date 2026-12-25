# Circuito original da VRAM do MC-1000

Preparado por Marcelo Coelho Silva.

Leitura do esquemático da CCE/Eltec (*Esquemas Elétricos — Linha Completa de Informática*, folhas n35–n38), conferida contra a recriação da placa-mãe de Clemar Folly Jr. desenhada a partir do fotolito e desse manual.

## Segmento próprio de vídeo

A VRAM mora num segmento próprio de barramento, com endereços A′0–A′12 e dados D′0–D′7:

- O MC6847 endereça direto, DA0–DA12 em A′0–A′12, e lê D′0–D′7. O pino INV também está ligado em D′7: é daí que o bit 7 do dado comanda o inverso no texto.
- A CPU só entra nesse segmento por buffers tri-state, e só durante o blanking. Fora disso, o segmento é exclusivamente do MC6847 e a varredura nunca espera a CPU.

## Ponte da CPU

- **Endereço:** dois 74LS244 levam A0–A12 da CPU para A′0–A′12. Os 74LS157 da placa são o multiplexador linha/coluna da DRAM principal, não da VRAM.
- **Dado:** um 74LS245 entre D0–D7 da CPU e D′0–D′7, com direção pelo /RD.
- **Arbitragem por wait state:** pedido de acesso é endereço em $8000–$9FFF com /BANK baixo (bit 0 da porta $80 em 0). Na área ativa da tela, um buffer 74LS125 puxa /WAIT e a CPU congela; no blanking, o sinal /MS habilita os 244/245 e põe DA0–DA12 do MC6847 em tri-state pelo pino 12 dele. Não há snow nem acesso simultâneo: cada acesso da CPU à VRAM espera o próximo blanking.

## Latch da porta $80

O 74374 guarda o byte escrito em $80–$9F: Q0 é o /BANK (bit 0), e Q1–Q7 comandam CSS, GM0, GM1, GM2, INT/EXT, A/S e A/G do MC6847, nessa ordem. /BANK e /MS não saem no conector de expansão — é por isso que a expansão oficial EM-1000 não honra a comutação VRAM/RAM da janela.

## A plaquinha e o conector de 28 pinos

A folha n35 traz o esquemático da plaquinha: três 6116, capacitores de desacoplamento e o conector de 28 pinos em duas fileiras de 14. Os chip selects /Y0, /Y1 e /Y2 já chegam decodificados da placa-mãe (pinos 1, 2 e 28), o /WE é comum (pino 23), e o **pino 27 recebe o /Y3 do quarto chip já decodificado**, na faixa $9800–$9FFF. O desenho mostra três chips; o espaço físico e as trilhas do quarto são fato do site dos usuários e dos fotolitos.

Na configuração alternativa de chip único, pontos de solda trocam quatro pinos e um 6264 de 8 KiB fica sempre selecionado, protegido pelo /WE em pull-up.

## A janela $8000–$9FFF

O bit 0 da porta $80 seleciona o que a CPU vê na janela: bit 0 em 0 mostra a VRAM como RAM comum, legível e gravável por qualquer instrução do Z80A; bit 0 em 1 devolve a RAM atrás da janela, contínua com o restante da memória. O MC6847 lê a VRAM de forma transparente ao Z80A mesmo com a janela em RAM: manter a janela em RAM no repouso não para a varredura da tela.

Dois comportamentos do original merecem registro:

- A RAM interna de 64 KiB atrás da janela **não é desabilitada** pelo /BANK no desenho original: escrita na VRAM espelha na RAM e leitura tem a RAM respondendo junto — o mesmo comportamento conhecido da EM-1000, só que interno.
- Com 6 KiB de VRAM, a área real é $8000–$97FF; $9800–$9FFF só existe com o quarto chip — exatamente onde a VRAM2 põe o plano de atributos, gravável pela CPU como RAM comum sob a mesma concessão /MS com wait state.
