# A4 — Rodada final: cenário 03 (`radar-detection`)

- **Contrato:** [`cenario03-final-v1`](a3-rodada-final.md).
- **Status:** seções 1 a 4 conferidas contra os dados em 03/11/2026 e corrigidas (revisão da dissertação, item A-07). Seção 5 aprovada pelo autor em 03/11/2026 (rodadas G19 e G23) ([decisão de 21/10/2026](../../docs/decisions/2026-10-21-autoria-da-interpretacao.md)).
- **Dados:** fora do Git, em `outputs/rodada-final-20261030-radar-detection/`. Manifesto do ASA: `manifest-asa.md`.
- **Comparação:** [protocolo e resultado](../haltsim-asa-comparison.md).

Legenda: A atende; T atende com tolerância; F falha conclusiva; I inconclusivo. Cada taxa usa 2.540 campanhas.

## 1. Execução

| Plataforma | Saída | Condição | `r` | N da referência | Campanhas | `n_max` | Modo e custo | Revisão | SHA-256 de `summary.json` |
|---|---|---|---:|---:|---:|---:|---|---|---|
| HaltSim | Distância da detecção | Nominal | 158,5032 | 91.826 | 2.540 | 160 | parada operacional; `realized` | `691383b` | `1806a767efa4…` |
| ASA | Distância da detecção | Nominal | 158,4766 | 91.043 | 2.540 | 160 | replay de `n_max`; `virtual` | `82e0e2d` | `1b0b6b1c579a…` |

## 2. Resultados por critério

### Distância da detecção: HaltSim, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 97,40% A | 99,09% A | 94,72% A [93,8%; 95,5%] | 133,94 [133,36; 134,51] | 16,3% | 66 | 0 | adequado |
| C03 | 98,62% A | 98,62% A | 94,41% A [93,4%; 95,2%] | 131,29 [130,76; 131,83] | 17,9% | 35 | 0 | adequado |
| C04 | 86,69% F | 86,69% F | 90,31% F [89,1%; 91,4%] | 119,87 [118,67; 121,07] | 25,1% | 0 | 338 | inadequado |
| C05 | 86,69% F | 86,69% F | 93,19% F [92,1%; 94,1%] | 127,49 [126,61; 128,38] | 20,3% | 0 | 338 | inadequado |
| C06 | 98,62% A | 98,62% A | 94,41% A [93,4%; 95,2%] | 131,29 [130,75; 131,83] | 17,9% | 35 | 0 | adequado |
| C07 | 85,43% F | 85,43% F | 92,01% F [90,9%; 93,0%] | 123,94 [122,72; 125,16] | 22,5% | 370 | 0 | inadequado |
| C08 | 96,89% A | 96,89% A | 94,29% A [93,3%; 95,1%] | 133,29 [132,67; 133,91] | 16,7% | 79 | 0 | adequado |
| Naive | 96,34% A | 98,98% A | 95,00% A [94,1%; 95,8%] | 136,01 [135,45; 136,58] | 15,0% | 93 | 0 | adequado |
| Confirmed | 92,40% A | 99,41% A | 94,88% A [94,0%; 95,7%] | 140,91 [140,37; 141,44] | 11,9% | 193 | 0 | adequado |
| AsaPy | 100,00% A | 0,00% F | 64,65% F [62,8%; 66,5%] | 31,84 [31,38; 32,30] | 80,1% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 96,89% A [96,1%; 97,5%] | 160,00 [160,00; 160,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 400 execuções, acima do `n_max`.

### Distância da detecção: ASA, nominal

| Critério | S1 | S2 | Exatidão [Wilson 95%] | Custo médio [IC 95%] | Redução contra o Fixed | `n_max_reached` | `budget_insufficient` | Estado A5 |
|---|---|---|---|---:|---:|---:|---:|---|
| C01 | 97,56% A | 99,53% A | 94,37% A [93,4%; 95,2%] | 132,90 [132,31; 133,49] | 16,9% | 62 | 0 | adequado |
| C03 | 98,78% A | 98,78% A | 94,13% T [93,2%; 95,0%] | 130,23 [129,68; 130,77] | 18,6% | 31 | 0 | adequado com tolerância |
| C04 | 87,32% F | 87,32% F | 90,00% F [88,8%; 91,1%] | 119,64 [118,46; 120,83] | 25,2% | 0 | 322 | inadequado |
| C05 | 87,48% F | 87,48% F | 93,31% F [92,3%; 94,2%] | 127,05 [126,17; 127,92] | 20,6% | 0 | 318 | inadequado |
| C06 | 98,78% A | 98,78% A | 94,13% T [93,2%; 95,0%] | 130,22 [129,68; 130,77] | 18,6% | 31 | 0 | adequado com tolerância |
| C07 | 86,14% F | 86,14% F | 91,97% F [90,8%; 93,0%] | 122,91 [121,69; 124,14] | 23,2% | 352 | 0 | inadequado |
| C08 | 97,05% A | 97,05% A | 94,25% A [93,3%; 95,1%] | 132,24 [131,61; 132,87] | 17,3% | 75 | 0 | adequado |
| Naive | 96,61% A | 98,78% A | 94,72% A [93,8%; 95,5%] | 134,97 [134,39; 135,55] | 15,6% | 86 | 0 | adequado |
| Confirmed | 93,07% A | 99,49% A | 95,12% A [94,2%; 95,9%] | 139,88 [139,33; 140,43] | 12,6% | 176 | 0 | adequado |
| AsaPy | 100,00% A | 0,00% F | 63,94% F [62,0%; 65,8%] | 32,11 [31,64; 32,58] | 79,9% | 0 | 0 | sem A5 |
| Fixed | 100,00% A | 0,00% F | 96,89% A [96,1%; 97,5%] | 160,00 [160,00; 160,00] | 0,0% | 0 | 0 | sem A5 |

C02 não rodou: a constante crítica 3,45 exige cerca de 400 execuções, acima do `n_max`.

## 3. Comparação HaltSim × ASA

### Distância da detecção

| Critério | Exatidão HaltSim | Exatidão ASA | Diferença [IC 95% de Newcombe, pareado] | Concordância | Custo HaltSim | Custo ASA | A5 HaltSim | A5 ASA |
|---|---:|---:|---|---|---:|---:|---|---|
| C01 | 94,72% | 94,37% | 0,35 [-0,04; 0,76] p.p. | concorda | 133,94 | 132,90 | adequado | adequado |
| C03 | 94,41% | 94,13% | 0,28 [-0,12; 0,68] p.p. | concorda | 131,29 | 130,23 | adequado | adequado com tolerância |
| C04 | 90,31% | 90,00% | 0,31 [-0,15; 0,79] p.p. | concorda | 119,87 | 119,64 | inadequado | inadequado |
| C05 | 93,19% | 93,31% | -0,12 [-0,56; 0,32] p.p. | concorda | 127,49 | 127,05 | inadequado | inadequado |
| C06 | 94,41% | 94,13% | 0,28 [-0,12; 0,68] p.p. | concorda | 131,29 | 130,22 | adequado | adequado com tolerância |
| C07 | 92,01% | 91,97% | 0,04 [-0,41; 0,49] p.p. | concorda | 123,94 | 122,91 | inadequado | inadequado |
| C08 | 94,29% | 94,25% | 0,04 [-0,35; 0,43] p.p. | concorda | 133,29 | 132,24 | adequado | adequado |
| Naive | 95,00% | 94,72% | 0,28 [-0,13; 0,70] p.p. | concorda | 136,01 | 134,97 | adequado | adequado |
| Confirmed | 94,88% | 95,12% | -0,24 [-0,64; 0,15] p.p. | concorda | 140,91 | 139,88 | adequado | adequado |
| AsaPy | 64,65% | 63,94% | 0,71 [-0,21; 1,62] p.p. | concorda | 31,84 | 32,11 | sem A5 | sem A5 |
| Fixed | 96,89% | 96,89% | 0,00 [-0,27; 0,27] p.p. | concorda | 160,00 | 160,00 | sem A5 | sem A5 |

## 4. Falhas e desvios

**HaltSim:** nenhuma falha técnica. Todas as campanhas fecharam. O modelo do HaltSim não gera `no_detection` (U17).

**ASA:** 507.443 execuções, nenhuma falha pendente, nenhum erro de serviço e nenhum `no_detection`. A referência preliminar teve 2 inícios de processo, pela troca de 25 × 8 para 50 × 4; as demais etapas tiveram 1.

1. Doze execuções tiveram estado `timeout`, com relatório completo: 2 na referência final e 10 nas campanhas. Pelo item 12, todas foram reexecutadas. As 12 repetiram a saída exatamente.
2. Nenhuma execução da referência final e das campanhas tem a assinatura da perda do gravador. **Lacuna:** a preliminar leu com filtro de tipo, então a assinatura não pode ser verificada nela.
3. Em 01/11/2026, o `round_costs.py` foi encerrado com código 137 ao ler o histórico de cobranças. O contêiner do [reservado: ASA] tem limite de 4 GiB, e a função do cliente lia o histórico inteiro de uma vez. Em 03/11/2026, a versão nova leu o histórico em pedaços. As cobranças coincidem com o saldo antes e depois de cada etapa: [reservado: ASA] AsaCoins na referência final e [reservado: ASA] nas campanhas. Na referência final, o saldo caiu [reservado: ASA]: os [reservado: ASA] a mais são a reexecução do cenário 02, feita no mesmo período (`manifest-asa.md`; `reexecution-01-*-costs.json` do cenário 02).

**Desvios do plano:**

1. O roteiro previa 25 × 8. A referência final e as campanhas usaram 50 × 4, com leitura sem filtro de tipo, porque a leitura filtrada levava 11 s contra 0,03 s. As 6 execuções conhecidas repetiram com diferença 0,0.
2. O executor mudou de [reservado: ASA] para [reservado: ASA] (commit `fe2355a`). Registro: `freeze.json`.

## 5. Resumo interpretativo

**Aprovado pelo autor em 03/11/2026** (rodadas G19 e G23 da revisão da dissertação; mesmo conteúdo do Cap. 5).

Concordância corrigida em 06/11/2026 para a forma pareada do intervalo de Newcombe ([decisão](../../docs/decisions/2026-11-06-correcao-newcombe-pareado.md)).

1. É o caso de maior concordância: os 11 critérios concordam.
2. O A5 coincide nos 9 candidatos. Os adequados são C01, C03, C06, C08, Naive e Confirmed, nas 2 plataformas.
3. A seleção coincide: C06. Ele custa 131,3 execuções no HaltSim e 130,2 no ASA, contra 160 do Fixed.
4. O modelo reproduz a forma: `r` difere 0,02%, o CV é 0,117 no HaltSim e 0,116 no ASA, e a razão de custo é 1,01.
5. O C06 tem exatidão de 94,41% no HaltSim e de 94,13% no ASA. O estado é adequado no HaltSim e adequado com tolerância no ASA. A seleção não muda.
6. O AsaPy para com 31,84 execuções no HaltSim e 32,1 no ASA, com exatidão de 64,65% e 63,9%. O S2 é 0%.
7. **Limite:** a saída é determinística nas 2 plataformas, e a calibração usou 1.000 execuções do próprio ASA.
