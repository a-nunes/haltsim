# A4 — Rodada final: cenário 02 (`air-engagement`)

- **Contrato:** [`cenario02-final-v1`](a3-rodada-final.md); o tempo até o abate usa `cenario02-tempo-abate-final-v1`.
- **Status:** seções 1 a 4 conferidas contra os dados em 03/11/2026 e corrigidas (revisão da dissertação, item A-07). Seção 5 aprovada pelo autor em 03/11/2026 (rodadas G19 e G23) ([decisão de 21/10/2026](../../docs/decisions/2026-10-21-autoria-da-interpretacao.md)).
- **Dados:** fora do Git, em `outputs/rodada-final-20261030-air-engagement/`. Manifesto do ASA: `manifest-asa.md`.
- **Comparação:** [protocolo e resultado](../haltsim-asa-comparison.md).

Legenda: A atende; T atende com tolerância; F falha conclusiva; I inconclusivo. Cada taxa usa 2.540 campanhas.

## 1. Execução

| Plataforma | Saída | Condição | `r` | N da referência | Campanhas | `n_max` | Modo e custo | Revisão | SHA-256 de `summary.json` |
|---|---|---|---:|---:|---:|---:|---|---|---|
| HaltSim | Erro do 1º míssil | Nominal | 18,4242 | 46.472 | 2.540 | 145 | parada operacional; `realized` | `691383b` | `0ba0b3e5e581…` |
| ASA | Erro do 1º míssil | Nominal | 18,4953 | 77.057 | 2.540 | 145 | replay de `n_max`; `virtual` | `82e0e2d` | `20968baf7012…` |
| HaltSim | Tempo até o abate | Nominal | 233,0948 | 83.702 | 2.540 | 145 | parada operacional; `realized` | `691383b` | `f223d1a14905…` |
| ASA | Tempo até o abate | Nominal | 232,6050 | 77.057 | 2.540 | 145 | replay de `n_max`; `virtual` | `82e0e2d` | `beb6219ba871…` |

## 2. Resultados por critério

### Erro do 1º míssil: HaltSim, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 100,00% A | 99,69% A | 94,25% A [93,3%; 95,1%] | 70,39 [70,05; 70,74] | 51,5% | 0 | 0 | adequado |
| C03 | 100,00% A | 100,00% A | 93,94% F [92,9%; 94,8%] | 67,44 [67,13; 67,75] | 53,5% | 0 | 0 | inadequado |
| C04 | 100,00% A | 100,00% A | 94,41% A [93,4%; 95,2%] | 71,22 [70,86; 71,58] | 50,9% | 0 | 0 | adequado |
| C05 | 100,00% A | 100,00% A | 95,75% A [94,9%; 96,5%] | 77,02 [76,66; 77,38] | 46,9% | 0 | 0 | adequado |
| C06 | 100,00% A | 100,00% A | 93,86% F [92,9%; 94,7%] | 67,37 [67,06; 67,68] | 53,5% | 0 | 0 | inadequado |
| C07 | 100,00% A | 100,00% A | 93,19% F [92,1%; 94,1%] | 68,54 [67,89; 69,20] | 52,7% | 0 | 0 | inadequado |
| C08 | 100,00% A | 100,00% A | 94,57% A [93,6%; 95,4%] | 69,50 [69,13; 69,86] | 52,1% | 0 | 0 | adequado |
| Naive | 100,00% A | 98,94% A | 94,57% A [93,6%; 95,4%] | 71,73 [71,38; 72,07] | 50,5% | 0 | 0 | adequado |
| Confirmed | 100,00% A | 99,88% A | 95,43% A [94,6%; 96,2%] | 76,84 [76,49; 77,18] | 47,0% | 0 | 0 | adequado |
| AsaPy | 100,00% A | 1,30% F | 80,91% F [79,3%; 82,4%] | 32,81 [32,39; 33,24] | 77,4% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 99,72% A [99,4%; 99,9%] | 145,00 [145,00; 145,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 210 execuções, acima do `n_max`.

### Erro do 1º míssil: ASA, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 100,00% A | 99,84% A | 94,76% A [93,8%; 95,6%] | 69,73 [69,36; 70,10] | 51,9% | 0 | 0 | adequado |
| C03 | 100,00% A | 100,00% A | 94,49% A [93,5%; 95,3%] | 66,52 [66,20; 66,84] | 54,1% | 0 | 0 | adequado |
| C04 | 100,00% A | 100,00% A | 94,41% A [93,4%; 95,2%] | 70,16 [69,80; 70,52] | 51,6% | 0 | 0 | adequado |
| C05 | 100,00% A | 100,00% A | 96,18% A [95,4%; 96,9%] | 75,82 [75,45; 76,19] | 47,7% | 0 | 0 | adequado |
| C06 | 100,00% A | 100,00% A | 94,65% A [93,7%; 95,5%] | 66,50 [66,18; 66,81] | 54,1% | 0 | 0 | adequado |
| C07 | 100,00% A | 100,00% A | 94,57% A [93,6%; 95,4%] | 68,05 [67,40; 68,69] | 53,1% | 0 | 0 | adequado |
| C08 | 100,00% A | 100,00% A | 94,45% A [93,5%; 95,3%] | 68,57 [68,19; 68,96] | 52,7% | 0 | 0 | adequado |
| Naive | 100,00% A | 99,33% A | 94,92% A [94,0%; 95,7%] | 71,00 [70,63; 71,37] | 51,0% | 0 | 0 | adequado |
| Confirmed | 100,00% A | 99,92% A | 95,71% A [94,8%; 96,4%] | 76,13 [75,77; 76,50] | 47,5% | 0 | 0 | adequado |
| AsaPy | 100,00% A | 2,05% F | 82,20% F [80,7%; 83,6%] | 32,98 [32,56; 33,41] | 77,3% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 99,65% A [99,3%; 99,8%] | 145,00 [145,00; 145,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 210 execuções, acima do `n_max`.

### Tempo até o abate: HaltSim, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 80,28% F | 83,23% F | 90,04% F [88,8%; 91,1%] | 91,16 [89,67; 92,65] | 37,1% | 501 | 0 | inadequado |
| C03 | 80,87% F | 80,87% F | 90,12% F [88,9%; 91,2%] | 88,54 [87,05; 90,02] | 38,9% | 486 | 0 | inadequado |
| C04 | 72,24% F | 72,24% F | 81,50% F [79,9%; 83,0%] | 68,94 [67,98; 69,90] | 52,5% | 0 | 705 | inadequado |
| C05 | 73,98% F | 73,98% F | 89,45% F [88,2%; 90,6%] | 84,34 [83,26; 85,41] | 41,8% | 0 | 661 | inadequado |
| C06 | 80,75% F | 80,75% F | 90,00% F [88,8%; 91,1%] | 88,99 [87,52; 90,47] | 38,6% | 448 | 41 | inadequado |
| C07 | 87,95% F | 87,95% F | 90,08% F [88,9%; 91,2%] | 78,19 [76,84; 79,55] | 46,1% | 306 | 0 | inadequado |
| C08 | 79,88% F | 79,88% F | 90,08% F [88,9%; 91,2%] | 90,38 [88,89; 91,88] | 37,7% | 511 | 0 | inadequado |
| Naive | 79,45% F | 82,56% F | 89,96% F [88,7%; 91,1%] | 92,41 [90,93; 93,90] | 36,3% | 522 | 0 | inadequado |
| Confirmed | 75,43% F | 81,65% F | 90,55% F [89,4%; 91,6%] | 98,24 [96,82; 99,66] | 32,2% | 624 | 0 | inadequado |
| AsaPy | 100,00% A | 41,93% F | 77,40% F [75,7%; 79,0%] | 62,29 [61,20; 63,39] | 57,0% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 96,38% A [95,6%; 97,0%] | 145,00 [145,00; 145,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 360 execuções, acima do `n_max`.

### Tempo até o abate: ASA, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 87,09% F | 88,39% F | 92,36% F [91,3%; 93,3%] | 83,38 [81,96; 84,80] | 42,5% | 328 | 0 | inadequado |
| C03 | 86,61% F | 86,61% F | 92,44% F [91,3%; 93,4%] | 81,13 [79,71; 82,55] | 44,0% | 340 | 0 | inadequado |
| C04 | 77,99% F | 77,99% F | 83,90% F [82,4%; 85,3%] | 65,64 [64,88; 66,40] | 54,7% | 0 | 559 | inadequado |
| C05 | 78,31% F | 78,31% F | 91,57% F [90,4%; 92,6%] | 78,45 [77,51; 79,38] | 45,9% | 0 | 551 | inadequado |
| C06 | 86,57% F | 86,57% F | 92,36% F [91,3%; 93,3%] | 81,60 [80,19; 83,01] | 43,7% | 321 | 20 | inadequado |
| C07 | 92,20% A | 92,20% A | 91,61% F [90,5%; 92,6%] | 73,42 [72,22; 74,62] | 49,4% | 198 | 0 | inadequado |
| C08 | 85,55% F | 85,55% F | 92,44% F [91,3%; 93,4%] | 83,01 [81,57; 84,44] | 42,8% | 367 | 0 | inadequado |
| Naive | 86,22% F | 87,91% F | 92,40% F [91,3%; 93,4%] | 84,98 [83,56; 86,40] | 41,4% | 350 | 0 | inadequado |
| Confirmed | 81,89% F | 86,93% F | 93,35% F [92,3%; 94,3%] | 91,22 [89,85; 92,60] | 37,1% | 460 | 0 | inadequado |
| AsaPy | 100,00% A | 43,46% F | 79,96% F [78,4%; 81,5%] | 60,91 [59,78; 62,03] | 58,0% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 97,87% A [97,2%; 98,4%] | 145,00 [145,00; 145,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 360 execuções, acima do `n_max`.

## 3. Comparação HaltSim × ASA

### Erro do 1º míssil

| Critério | Exatidão HaltSim | Exatidão ASA | Diferença [IC 95% de Newcombe, pareado] | Concordância | Custo HaltSim | Custo ASA | A5 HaltSim | A5 ASA |
|---|---:|---:|---|---|---:|---:|---|---|
| C01 | 94,25% | 94,76% | -0,51 [-1,78; 0,75] p.p. | concorda | 70,39 | 69,73 | adequado | adequado |
| C03 | 93,94% | 94,49% | -0,55 [-1,85; 0,74] p.p. | concorda | 67,44 | 66,52 | inadequado | adequado |
| C04 | 94,41% | 94,41% | 0,00 [-1,27; 1,27] p.p. | concorda | 71,22 | 70,16 | adequado | adequado |
| C05 | 95,75% | 96,18% | -0,43 [-1,53; 0,66] p.p. | concorda | 77,02 | 75,82 | adequado | adequado |
| C06 | 93,86% | 94,65% | -0,79 [-2,08; 0,50] p.p. | inconclusivo | 67,37 | 66,50 | inadequado | adequado |
| C07 | 93,19% | 94,57% | -1,38 [-2,71; -0,05] p.p. | inconclusivo | 68,54 | 68,05 | inadequado | adequado |
| C08 | 94,57% | 94,45% | 0,12 [-1,14; 1,37] p.p. | concorda | 69,50 | 68,57 | adequado | adequado |
| Naive | 94,57% | 94,92% | -0,35 [-1,59; 0,88] p.p. | concorda | 71,73 | 71,00 | adequado | adequado |
| Confirmed | 95,43% | 95,71% | -0,28 [-1,42; 0,87] p.p. | concorda | 76,84 | 76,13 | adequado | adequado |
| AsaPy | 80,91% | 82,20% | -1,30 [-3,46; 0,86] p.p. | inconclusivo | 32,81 | 32,98 | sem A5 | sem A5 |
| Fixed | 99,72% | 99,65% | 0,08 [-0,26; 0,43] p.p. | concorda | 145,00 | 145,00 | sem A5 | sem A5 |

### Tempo até o abate

| Critério | Exatidão HaltSim | Exatidão ASA | Diferença [IC 95% de Newcombe, pareado] | Concordância | Custo HaltSim | Custo ASA | A5 HaltSim | A5 ASA |
|---|---:|---:|---|---|---:|---:|---|---|
| C01 | 90,04% | 92,36% | -2,32 [-3,89; -0,76] p.p. | inconclusivo | 91,16 | 83,38 | inadequado | inadequado |
| C03 | 90,12% | 92,44% | -2,32 [-3,88; -0,77] p.p. | inconclusivo | 88,54 | 81,13 | inadequado | inadequado |
| C04 | 81,50% | 83,90% | -2,40 [-4,48; -0,32] p.p. | inconclusivo | 68,94 | 65,64 | inadequado | inadequado |
| C05 | 89,45% | 91,57% | -2,13 [-3,74; -0,51] p.p. | inconclusivo | 84,34 | 78,45 | inadequado | inadequado |
| C06 | 90,00% | 92,36% | -2,36 [-3,93; -0,80] p.p. | inconclusivo | 88,99 | 81,60 | inadequado | inadequado |
| C07 | 90,08% | 91,61% | -1,54 [-3,12; 0,05] p.p. | inconclusivo | 78,19 | 73,42 | inadequado | inadequado |
| C08 | 90,08% | 92,44% | -2,36 [-3,92; -0,81] p.p. | inconclusivo | 90,38 | 83,01 | inadequado | inadequado |
| Naive | 89,96% | 92,40% | -2,44 [-4,01; -0,88] p.p. | inconclusivo | 92,41 | 84,98 | inadequado | inadequado |
| Confirmed | 90,55% | 93,35% | -2,80 [-4,30; -1,30] p.p. | inconclusivo | 98,24 | 91,22 | inadequado | inadequado |
| AsaPy | 77,40% | 79,96% | -2,56 [-4,80; -0,31] p.p. | inconclusivo | 62,29 | 60,91 | sem A5 | sem A5 |
| Fixed | 96,38% | 97,87% | -1,50 [-2,45; -0,57] p.p. | inconclusivo | 145,00 | 145,00 | sem A5 | sem A5 |

## 4. Falhas e desvios

**HaltSim:** nenhuma falha técnica. Todas as campanhas fecharam. Os modelos do HaltSim não geram `no_shot` nem `no_detonation` (U17).

**ASA:** 455.357 execuções e 930 reexecuções, nenhum erro de serviço e 1 início de processo em cada etapa. Depois da correção, todas têm estado `ok`, sem `no_shot` e sem `no_detonation`.

1. Em 31/10/2026, em 2 janelas, o gravador do ASA perdeu mensagens em 922 execuções de 25 campanhas (353–365 e 2354–2365), com estado `finished`. O `manifest-asa.md` diz 26; a contagem de 03/11/2026, pela coluna `unit` de `campaigns-results.csv.gz`, dá 25. A causa não é conhecida.
2. A assinatura é 1 registro [reservado: ASA] 0, em vez de 3. O efeito foi: 839 execuções marcadas `no_shot`, com alvo abatido; 72 sem o lançamento; 11 com perda parcial.
3. A referência final teve 7 execuções com a mesma assinatura e nenhum `timeout`. As campanhas tiveram 9 `timeout` (`campaigns-summary.json`). Um deles, na campanha 548 (`experiment` 79394), não tem a assinatura e foi reexecutado à parte (`reexecution-01-timeout-*`); os outros 8 ficam nas campanhas das janelas.
4. Foram reexecutadas 930 execuções. As 929 repetiram abate e tempo até o abate. Os 200 controles fora das janelas repetiram todos os campos.
5. A avaliação usa `campaigns-results-corrected.csv.gz` e os resumos de referência `*-corrected.json`. Os arquivos originais ficam preservados.
6. Nas campanhas, 1.742 de 368.300 execuções (0,47%) terminaram com alvo não abatido. O tempo até o abate delas é 839,9 s, pelo item 9.

**Desvios do plano:**

1. O item 14 das [rodadas finais](../../docs/decisions/2026-10-30-rodadas-finais.md) entrou durante a rodada, em 31/10/2026, com aprovação do autor. O A3 não mudou. A regra entrou antes de qualquer avaliação do ASA neste cenário.
2. O tempo até o abate exigiu 2 extensões da referência, com chunk 50 × 2 batches.

## 5. Resumo interpretativo

**Aprovado pelo autor em 03/11/2026** (rodadas G19 e G23 da revisão da dissertação; mesmo conteúdo do Cap. 5).

**Erro do 1º míssil:**

1. As plataformas concordam em 8 de 11 critérios. Nenhum discorda. AsaPy, C06 e C07 ficam inconclusivos.
2. O estado A5 difere em C03, C06 e C07: inadequados no HaltSim e adequados no ASA. C03 e C06 têm exatidão de 93,9% no HaltSim e cerca de 94,5% no ASA. O intervalo de Wilson do HaltSim fica abaixo da meta de 95% e passa abaixo da tolerância de 93%. Por isso, a diferença pequena muda o estado.
3. A seleção muda: C08 no HaltSim e C06 no ASA. O C08 é adequado nas 2 plataformas. No ASA, ele custa 2,1 execuções a mais que o C06.
4. O modelo reproduz a forma: CV de 0,209 nas 2 plataformas, `n0` (tamanho do procedimento ideal do VAMP1RE) de 68 nas 2, e razão de custo de 1,01.

**Tempo até o abate:**

1. Os 11 pares ficam inconclusivos. Nenhum discorda.
2. O A5 coincide: nenhum candidato é adequado, nas 2 plataformas.
3. A exatidão do HaltSim fica de 1,5 a 2,8 pontos percentuais abaixo da do ASA, em todos os critérios.
4. O desvio padrão do HaltSim é 4,5% maior (65,44 s contra 62,64 s), e o `n0` é 122 contra 112. Esta é uma causa possível, não testada.
5. A cauda pesada natural aparece nas 2 plataformas: a exatidão cai em relação ao erro do 1º míssil.

**AsaPy:** para cedo nas 2 saídas, com exatidão de 77% a 82%. O S2 fica de 1% a 2% no erro do 1º míssil e de 42% a 44% no tempo até o abate.
