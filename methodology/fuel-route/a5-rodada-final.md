# A5 — Declarações condicionais da rodada final: cenário 01 (`fuel-route`)

- **Contrato:** [`cenario01-final-v1`](a3-rodada-final.md).
- **Status:** estados e declarações conferidos contra as avaliações citadas no [A4](a4-rodada-final.md) em 03/11/2026, sem divergência (revisão da dissertação, item A-07); U24 citado como no A3 congelado. A seção de expectativas foi aprovada pelo autor em 03/11/2026 (rodada G21) ([decisão de 21/10/2026](../../docs/decisions/2026-10-21-autoria-da-interpretacao.md)).

## Campos comuns

- **Objetivo terminal:** média do consumo com semi-largura `d = 0,02 · r` e nível nominal de 95%.
- **Requisitos S:** S1 ≥ 90%; S2 ≥ 90%; exatidão com meta 95% e tolerância 93%; Wilson de 95%.
- **Modo:** HaltSim com parada operacional e custo `realized`. ASA com replay de `n_max` e custo `virtual`. Unidade: execuções do cenário.
- **Sem A5:** AsaPy e Fixed. Eles ficam só no A4.
- **Limite de transferência (U24), como no A3 congelado:** "Cenário sintético; consumo é métrica da bancada. Não vale para ASA/AsaPy original, outros modelos, outras intensidades das adversas, outros batches ou outro `n_max`." **Nota (03/11/2026):** a réplica no ASA veio depois, com protocolo próprio congelado em 30/10/2026 ([comparação](../haltsim-asa-comparison.md)); ela testa justamente a transferência que o U24 não cobre. O A3 fica como está.
- **Regra de seleção:** menor custo médio entre os candidatos adequados. Empate exato dá 2 vencedores.

## Resumo: estado A5 por candidato

| Candidato | Consumo, nominal, HaltSim | Consumo, cauda pesada, HaltSim | Consumo, dependência, HaltSim | Consumo, nominal, ASA |
|---|---|---|---|---|
| C01 | adequado | inadequado | inadequado | adequado |
| C03 | adequado | inadequado | inadequado | adequado |
| C04 | inadequado | inadequado | inadequado | inadequado |
| C05 | adequado | inadequado | inadequado | adequado |
| C06 | adequado | inadequado | inadequado | adequado |
| C07 | adequado | inadequado | inadequado | inadequado |
| C08 | adequado | inadequado | inadequado | adequado |
| Naive | adequado | inadequado | inadequado | adequado |
| Confirmed | adequado | inadequado | inadequado | adequado |
| C02 | `incompativel_com_perfil` | `incompativel_com_perfil` | `incompativel_com_perfil` | `incompativel_com_perfil` |
| **Seleção condicional** | C07 | nenhuma | nenhuma | C03, C06 |

## Declarações

### Consumo, nominal, HaltSim

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 242,62 |
| C03 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 240,14 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 211,54 |
| C05 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 242,66 |
| C06 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 240,14 |
| C07 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 231,39 |
| C08 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 242,20 |
| Naive | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 245,04 |
| Confirmed | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 250,23 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Consumo, cauda pesada, HaltSim

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 628,81 |
| C03 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 622,00 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 347,95 |
| C05 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 543,00 |
| C06 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 622,00 |
| C07 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 557,75 |
| C08 | inadequado | falha conclusiva: exatidão; não julgável: S1, S2 | nenhuma | rejeitar, para este perfil | I · I · F | 623,99 |
| Naive | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 631,44 |
| Confirmed | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 638,28 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Consumo, dependência, HaltSim

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | inadequado | falha conclusiva: exatidão; não julgável: S2 | nenhuma | rejeitar, para este perfil | A · I · F | 263,45 |
| C03 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 260,49 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 201,68 |
| C05 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 239,88 |
| C06 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 260,49 |
| C07 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 232,41 |
| C08 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 242,28 |
| Naive | inadequado | falha conclusiva: exatidão; não julgável: S2 | nenhuma | rejeitar, para este perfil | A · I · F | 265,83 |
| Confirmed | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 270,63 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Consumo, nominal, ASA

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 208,44 |
| C03 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 205,84 |
| C04 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 202,57 |
| C05 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 212,58 |
| C06 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 205,84 |
| C07 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 195,19 |
| C08 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 208,09 |
| Naive | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 210,80 |
| Confirmed | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 216,12 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 733 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

## Expectativas prévias (U26)

**Aprovado pelo autor em 03/11/2026** (rodada G21 da revisão da dissertação; mesmo conteúdo do Cap. 5).

Errar uma expectativa não é falha e não muda nenhum estado A5.

O A3 da rodada final herda as expectativas da campanha principal. A leitura é estrita ([decisão](../../docs/decisions/2026-10-21-leitura-estrita-das-expectativas.md)). Ela foi feita só no HaltSim, nas 3 condições. Detalhe: `outputs/pos-resultado-rodadas-finais/fuel-route/expectativas-vs-resultado.md`.

| Classificação | Linhas |
|---|---:|
| confere | 23 |
| não confere | 7 |
| sem dado | 3 |
| sem palpite | 1 |

- As 7 linhas que não conferem são da nominal: C03, C06, C08, C05, C07, o empate de custo e o vencedor. Os candidatos saíram adequados sem ressalva. O vencedor foi o C07.
- As 3 linhas sem dado citam o AsaPy-inspired, que o AsaPy real substituiu nesta rodada.

## Avaliação da metodologia (U29)

Erro de recomendação: critério recomendado com exatidão observada abaixo de 93%. Prática 2: critério mais barato com S1 pontual ≥ 90%, sem o AsaPy. Erro evitado: a forma de decidir erra, e a metodologia completa não erra.

### Consumo: HaltSim, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | C07 | não | C07 94,17% | 231,39 | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 50,98% | 33,37 | sim | sim |
| Prática 2: confiar no critério | C07 | não | C07 94,17% | 231,39 | não | não |
| Ablação 1: sem Wilson | C07 | não | C07 94,17% | 231,39 | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 89,72% | 211,54 | sim | sim |
| Ablação 3: sem condições adversas | C07 | não | C07 94,17% | 231,39 | não | não |

### Consumo: HaltSim, cauda pesada

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | nenhuma | não | — | — | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 40,51% | 49,30 | sim | sim |
| Prática 2: confiar no critério | C03, C06 | sim | C03 91,46%; C06 91,46% | 622,00; 622,00 | sim | sim |
| Ablação 1: sem Wilson | nenhuma | não | — | — | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 71,85% | 347,95 | sim | sim |
| Ablação 3: sem condições adversas | C07 | sim | C07 89,13% | 557,75 | sim | sim |

### Consumo: HaltSim, dependência

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | nenhuma | não | — | — | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 31,73% | 34,49 | sim | sim |
| Prática 2: confiar no critério | C07 | sim | C07 68,27% | 232,41 | sim | sim |
| Ablação 1: sem Wilson | nenhuma | não | — | — | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 62,80% | 201,68 | sim | sim |
| Ablação 3: sem condições adversas | C07 | sim | C07 68,27% | 232,41 | sim | sim |

### Consumo: ASA, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | C03, C06 | não | C03 94,80%; C06 94,80% | 205,84; 205,84 | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 55,63% | 34,92 | sim | sim |
| Prática 2: confiar no critério | C07 | sim | C07 92,64% | 195,19 | sim | sim |
| Ablação 1: sem Wilson | C04 | não | C04 93,15% | 202,57 | sim | não |
| Ablação 2: sem S antes de P | C07 | sim | C07 92,64% | 195,19 | sim | sim |
| Ablação 3: sem condições adversas | C03, C06 | não | C03 94,80%; C06 94,80% | 205,84; 205,84 | não | não |
