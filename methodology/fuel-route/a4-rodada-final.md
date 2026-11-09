# A4 — Rodada final: cenário 01 (`fuel-route`)

- **Contrato:** [`cenario01-final-v1`](a3-rodada-final.md).
- **Status:** seções 1 a 4 conferidas contra os dados em 03/11/2026 e corrigidas (revisão da dissertação, item A-07). Seção 5 aprovada pelo autor em 03/11/2026 (rodadas G19 e G23) ([decisão de 21/10/2026](../../docs/decisions/2026-10-21-autoria-da-interpretacao.md)).
- **Dados:** fora do Git, em `outputs/rodada-final-20261030-fuel-route/`. Manifesto do ASA: `manifest-asa.md`.
- **Comparação:** [protocolo e resultado](../haltsim-asa-comparison.md).

Legenda: A atende; T atende com tolerância; F falha conclusiva; I inconclusivo. Cada taxa usa 2.540 campanhas.

## 1. Execução

| Plataforma | Saída | Condição | `r` | N da referência | Campanhas | `n_max` | Modo e custo | Revisão | SHA-256 de `summary.json` |
|---|---|---|---:|---:|---:|---:|---|---|---|
| HaltSim | Consumo | Nominal | 1.115,0802 | 171.312 | 2.540 | 300 | parada operacional; `realized` | `7e59409` | `dd771cc9fae6…` |
| HaltSim | Consumo | Cauda pesada | 1.164,7043 | 451.955 | 2.540 | 800 | parada operacional; `realized` | `7e59409` | `dd771cc9fae6…` |
| HaltSim | Consumo | Dependência | 1.115,8022 | 184.790 | 2.540 | 300 | parada operacional; `realized` | `7e59409` | `dd771cc9fae6…` |
| ASA | Consumo | Nominal | 584,7299 | 148.632 | 2.540 | 300 | replay de `n_max`; `virtual` | `82e0e2d` | `3b216f4cc7d3…` |

## 2. Resultados por critério

### Consumo: HaltSim, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 99,92% A | 99,29% A | 95,20% A [94,3%; 96,0%] | 242,62 [241,86; 243,38] | 19,1% | 2 | 0 | adequado |
| C03 | 99,92% A | 99,92% A | 95,08% A [94,2%; 95,9%] | 240,14 [239,35; 240,93] | 20,0% | 2 | 0 | adequado |
| C04 | 87,48% F | 87,48% F | 89,72% F [88,5%; 90,8%] | 211,54 [208,88; 214,20] | 29,5% | 0 | 318 | inadequado |
| C05 | 97,05% A | 97,05% A | 94,76% A [93,8%; 95,6%] | 242,66 [241,45; 243,87] | 19,1% | 0 | 75 | adequado |
| C06 | 99,92% A | 99,92% A | 95,08% A [94,2%; 95,9%] | 240,14 [239,35; 240,93] | 20,0% | 2 | 0 | adequado |
| C07 | 93,11% A | 93,11% A | 94,17% A [93,2%; 95,0%] | 231,39 [229,51; 233,27] | 22,9% | 175 | 0 | adequado |
| C08 | 99,76% A | 99,76% A | 94,80% A [93,9%; 95,6%] | 242,20 [241,30; 243,10] | 19,3% | 6 | 0 | adequado |
| Naive | 99,92% A | 99,29% A | 95,35% A [94,5%; 96,1%] | 245,04 [244,27; 245,80] | 18,3% | 2 | 0 | adequado |
| Confirmed | 99,88% A | 99,92% A | 95,51% A [94,6%; 96,3%] | 250,23 [249,47; 250,99] | 16,6% | 3 | 0 | adequado |
| AsaPy | 100,00% A | 0,00% F | 50,98% F [49,0%; 52,9%] | 33,37 [32,91; 33,83] | 88,9% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 97,52% A [96,8%; 98,1%] | 300,00 [300,00; 300,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max`.

### Consumo: HaltSim, cauda pesada

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 92,52% A | 93,74% A | 91,65% F [90,5%; 92,7%] | 628,81 [624,58; 633,03] | 21,4% | 190 | 0 | inadequado |
| C03 | 91,26% A | 91,26% A | 91,46% F [90,3%; 92,5%] | 622,00 [617,43; 626,56] | 22,3% | 222 | 0 | inadequado |
| C04 | 73,90% F | 73,90% F | 71,85% F [70,1%; 73,6%] | 347,95 [338,94; 356,97] | 56,5% | 0 | 663 | inadequado |
| C05 | 85,75% F | 85,75% F | 88,11% F [86,8%; 89,3%] | 543,00 [537,56; 548,45] | 32,1% | 0 | 362 | inadequado |
| C06 | 91,26% A | 91,26% A | 91,46% F [90,3%; 92,5%] | 622,00 [617,43; 626,56] | 22,3% | 222 | 0 | inadequado |
| C07 | 84,96% F | 84,96% F | 89,13% F [87,9%; 90,3%] | 557,75 [550,78; 564,72] | 30,3% | 382 | 0 | inadequado |
| C08 | 91,10% I | 91,10% I | 91,42% F [90,3%; 92,4%] | 623,99 [619,39; 628,60] | 22,0% | 226 | 0 | inadequado |
| Naive | 92,32% A | 93,54% A | 91,77% F [90,6%; 92,8%] | 631,44 [627,24; 635,64] | 21,1% | 195 | 0 | inadequado |
| Confirmed | 91,46% A | 93,78% A | 92,01% F [90,9%; 93,0%] | 638,28 [634,13; 642,42] | 20,2% | 217 | 0 | inadequado |
| AsaPy | 100,00% A | 0,00% F | 40,51% F [38,6%; 42,4%] | 49,30 [48,45; 50,15] | 93,8% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 96,34% A [95,5%; 97,0%] | 800,00 [800,00; 800,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max`.

### Consumo: HaltSim, dependência

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 95,35% A | 90,63% I | 72,28% F [70,5%; 74,0%] | 263,45 [262,60; 264,29] | 12,2% | 118 | 0 | inadequado |
| C03 | 94,17% A | 94,17% A | 71,50% F [69,7%; 73,2%] | 260,49 [259,56; 261,42] | 13,2% | 148 | 0 | inadequado |
| C04 | 80,59% F | 80,59% F | 62,80% F [60,9%; 64,7%] | 201,68 [198,57; 204,79] | 32,8% | 0 | 493 | inadequado |
| C05 | 84,25% F | 84,25% F | 69,80% F [68,0%; 71,6%] | 239,88 [238,16; 241,60] | 20,0% | 0 | 400 | inadequado |
| C06 | 94,17% A | 94,17% A | 71,50% F [69,7%; 73,2%] | 260,49 [259,56; 261,42] | 13,2% | 148 | 0 | inadequado |
| C07 | 91,65% A | 91,65% A | 68,27% F [66,4%; 70,0%] | 232,41 [230,53; 234,29] | 22,5% | 212 | 0 | inadequado |
| C08 | 99,45% A | 99,45% A | 69,80% F [68,0%; 71,6%] | 242,28 [241,33; 243,22] | 19,2% | 14 | 0 | inadequado |
| Naive | 94,45% A | 90,04% I | 72,52% F [70,8%; 74,2%] | 265,83 [265,00; 266,66] | 11,4% | 141 | 0 | inadequado |
| Confirmed | 91,30% A | 94,69% A | 72,76% F [71,0%; 74,5%] | 270,63 [269,83; 271,43] | 9,8% | 221 | 0 | inadequado |
| AsaPy | 100,00% A | 0,00% F | 31,73% F [30,0%; 33,6%] | 34,49 [34,02; 34,96] | 88,5% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 75,31% F [73,6%; 77,0%] | 300,00 [300,00; 300,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max`.

### Consumo: ASA, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 100,00% A | 99,69% A | 94,96% A [94,0%; 95,7%] | 208,44 [207,63; 209,24] | 30,5% | 0 | 0 | adequado |
| C03 | 100,00% A | 100,00% A | 94,80% A [93,9%; 95,6%] | 205,84 [204,98; 206,70] | 31,4% | 0 | 0 | adequado |
| C04 | 96,54% A | 96,54% A | 93,15% F [92,1%; 94,1%] | 202,57 [200,68; 204,46] | 32,5% | 0 | 88 | inadequado |
| C05 | 99,96% A | 99,96% A | 94,65% A [93,7%; 95,5%] | 212,58 [211,35; 213,80] | 29,1% | 0 | 1 | adequado |
| C06 | 100,00% A | 100,00% A | 94,80% A [93,9%; 95,6%] | 205,84 [204,98; 206,70] | 31,4% | 0 | 0 | adequado |
| C07 | 98,31% A | 98,31% A | 92,64% F [91,6%; 93,6%] | 195,19 [193,11; 197,28] | 34,9% | 43 | 0 | inadequado |
| C08 | 100,00% A | 100,00% A | 94,92% A [94,0%; 95,7%] | 208,09 [207,15; 209,04] | 30,6% | 0 | 0 | adequado |
| Naive | 100,00% A | 99,37% A | 95,31% A [94,4%; 96,1%] | 210,80 [210,00; 211,61] | 29,7% | 0 | 0 | adequado |
| Confirmed | 100,00% A | 99,80% A | 95,63% A [94,8%; 96,4%] | 216,12 [215,32; 216,91] | 28,0% | 0 | 0 | adequado |
| AsaPy | 100,00% A | 0,00% F | 55,63% F [53,7%; 57,6%] | 34,92 [34,44; 35,40] | 88,4% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 98,27% A [97,7%; 98,7%] | 300,00 [300,00; 300,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max`.

## 3. Comparação HaltSim × ASA

### Consumo

| Critério | Exatidão HaltSim | Exatidão ASA | Diferença [IC 95% de Newcombe, pareado] | Concordância | Custo HaltSim | Custo ASA | A5 HaltSim | A5 ASA |
|---|---:|---:|---|---|---:|---:|---|---|
| C01 | 95,20% | 94,96% | 0,24 [-0,65; 1,12] p.p. | concorda | 242,62 | 208,44 | adequado | adequado |
| C03 | 95,08% | 94,80% | 0,28 [-0,64; 1,19] p.p. | concorda | 240,14 | 205,84 | adequado | adequado |
| C04 | 89,72% | 93,15% | -3,43 [-4,70; -2,17] p.p. | discorda | 211,54 | 202,57 | inadequado | inadequado |
| C05 | 94,76% | 94,65% | 0,12 [-0,84; 1,07] p.p. | concorda | 242,66 | 212,58 | adequado | adequado |
| C06 | 95,08% | 94,80% | 0,28 [-0,64; 1,19] p.p. | concorda | 240,14 | 205,84 | adequado | adequado |
| C07 | 94,17% | 92,64% | 1,54 [0,46; 2,62] p.p. | inconclusivo | 231,39 | 195,19 | adequado | inadequado |
| C08 | 94,80% | 94,92% | -0,12 [-1,02; 0,78] p.p. | concorda | 242,20 | 208,09 | adequado | adequado |
| Naive | 95,35% | 95,31% | 0,04 [-0,82; 0,90] p.p. | concorda | 245,04 | 210,80 | adequado | adequado |
| Confirmed | 95,51% | 95,63% | -0,12 [-0,98; 0,74] p.p. | concorda | 250,23 | 216,12 | adequado | adequado |
| AsaPy | 50,98% | 55,63% | -4,65 [-6,87; -2,42] p.p. | discorda | 33,37 | 34,92 | sem A5 | sem A5 |
| Fixed | 97,52% | 98,27% | -0,75 [-1,34; -0,19] p.p. | concorda | 300,00 | 300,00 | sem A5 | sem A5 |

## 4. Falhas e desvios

**HaltSim:** nenhuma falha técnica. Todas as campanhas fecharam.

**ASA:** 920.632 execuções, nenhuma falha e nenhum erro de serviço.

1. As campanhas tiveram 4 inícios de processo, por 3 paradas planejadas com `STOP` (fonte: `manifest-asa.md`). Nenhuma execução se perdeu.
2. Duas tentativas com o executor alterado cobriram 48 unidades. Elas pioraram a vazão e foram revertidas. Entradas, seeds e extração não mudaram.
3. A vazão caiu de cerca de 15/s para cerca de 8/s. A causa não foi confirmada (`manifest-asa.md`): o filtro de tipo já estava ativo quando a vazão era de 15,8/s. Esse cenário manteve o filtro até o fim.
4. **Lacuna:** a leitura filtrada não permite verificar a assinatura da perda do gravador (item 14). As 762.000 execuções têm valor de consumo, porque ele vem do relatório final.

**Desvio do plano:** a referência do ASA usou 148.632 execuções, não as cerca de 132.000 previstas (plano do commit `71a6b12`). A preliminar fixou esse tamanho pela regra U01.

## 5. Resumo interpretativo

**Aprovado pelo autor em 03/11/2026** (rodadas G19 e G23 da revisão da dissertação; mesmo conteúdo do Cap. 5).

Concordância corrigida em 06/11/2026 para a forma pareada do intervalo de Newcombe ([decisão](../../docs/decisions/2026-11-06-correcao-newcombe-pareado.md)).

1. As plataformas concordam em 8 de 11 critérios. C04 e AsaPy discordam, com o ASA mais exato; nenhum dos dois serve nas 2 plataformas. O C07 fica inconclusivo.
2. O estado A5 difere só no C07: adequado no HaltSim e inadequado no ASA.
3. A seleção muda. O HaltSim seleciona o C07. O ASA seleciona C03 e C06, empatados. O C07 tem exatidão de 92,64% no ASA, abaixo da tolerância de 93%. Neste cenário, a seleção do HaltSim não se transfere ao ASA.
4. C03 e C06 são adequados nas 2 plataformas.
5. O custo difere porque a forma difere. O CV (desvio padrão dividido pela média) é 0,158 no HaltSim e 0,147 no ASA. A razão dos quadrados é 1,16, e a razão de custo do C03 é 1,17. Este modelo não tem calibração.
6. O AsaPy para com 33,37 execuções no HaltSim e 34,9 no ASA, com exatidão de 50,98% e 55,6%. O S2 é 0% nas 2 plataformas.
7. Na cauda pesada e na dependência, só no HaltSim, nenhum critério é selecionado.
