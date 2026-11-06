# A5 — Declarações condicionais da rodada final: cenário 02 (`air-engagement`)

- **Contrato:** [`cenario02-final-v1`](a3-rodada-final.md); o tempo até o abate usa `cenario02-tempo-abate-final-v1`.
- **Status:** estados e declarações conferidos contra as avaliações citadas no [A4](a4-rodada-final.md) em 03/11/2026, sem divergência (revisão da dissertação, item A-07). A seção de expectativas foi aprovada pelo autor em 03/11/2026 (rodada G21) ([decisão de 21/10/2026](../../docs/decisions/2026-10-21-autoria-da-interpretacao.md)).

## Campos comuns

- **Objetivo terminal:** média da saída com semi-largura `d = 0,05 · r` e nível nominal de 95%, nas 2 saídas.
- **Requisitos S:** S1 ≥ 90%; S2 ≥ 90%; exatidão com meta 95% e tolerância 93%; Wilson de 95%.
- **Modo:** HaltSim com parada operacional e custo `realized`. ASA com replay de `n_max` e custo `virtual`. Unidade: execuções do cenário.
- **Sem A5:** AsaPy e Fixed. Eles ficam só no A4.
- **Limite de transferência (U24):** modelo sintético calibrado pela forma. Não vale para outro cenário, outro `n_max` ou outro batch.
- **Regra de seleção:** menor custo médio entre os candidatos adequados. Empate exato dá 2 vencedores.

## Resumo: estado A5 por candidato

| Candidato | Erro do 1º míssil, nominal, HaltSim | Erro do 1º míssil, nominal, ASA | Tempo até o abate, nominal, HaltSim | Tempo até o abate, nominal, ASA |
|---|---|---|---|---|
| C01 | adequado | adequado | inadequado | inadequado |
| C03 | inadequado | adequado | inadequado | inadequado |
| C04 | adequado | adequado | inadequado | inadequado |
| C05 | adequado | adequado | inadequado | inadequado |
| C06 | inadequado | adequado | inadequado | inadequado |
| C07 | inadequado | adequado | inadequado | inadequado |
| C08 | adequado | adequado | inadequado | inadequado |
| Naive | adequado | adequado | inadequado | inadequado |
| Confirmed | adequado | adequado | inadequado | inadequado |
| C02 | `incompativel_com_perfil` | `incompativel_com_perfil` | `incompativel_com_perfil` | `incompativel_com_perfil` |
| **Seleção condicional** | C08 | C06 | nenhuma | nenhuma |

## Declarações

### Erro do 1º míssil, nominal, HaltSim

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 70,39 |
| C03 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 67,44 |
| C04 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 71,22 |
| C05 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 77,02 |
| C06 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 67,37 |
| C07 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 68,54 |
| C08 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 69,50 |
| Naive | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 71,73 |
| Confirmed | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 76,84 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 210 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Erro do 1º míssil, nominal, ASA

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 69,73 |
| C03 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 66,52 |
| C04 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 70,16 |
| C05 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 75,82 |
| C06 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 66,50 |
| C07 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 68,05 |
| C08 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 68,57 |
| Naive | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 71,00 |
| Confirmed | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 76,13 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 210 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Tempo até o abate, nominal, HaltSim

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 91,16 |
| C03 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 88,54 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 68,94 |
| C05 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 84,34 |
| C06 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 88,99 |
| C07 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 78,19 |
| C08 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 90,38 |
| Naive | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 92,41 |
| Confirmed | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 98,24 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 360 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Tempo até o abate, nominal, ASA

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 83,38 |
| C03 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 81,13 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 65,64 |
| C05 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 78,45 |
| C06 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 81,60 |
| C07 | inadequado | falha conclusiva: exatidão | nenhuma | rejeitar, para este perfil | A · A · F | 73,42 |
| C08 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 83,01 |
| Naive | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 84,98 |
| Confirmed | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 91,22 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 360 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

## Expectativas prévias (U26)

**Aprovado pelo autor em 03/11/2026** (rodada G21 da revisão da dissertação; mesmo conteúdo do Cap. 5). Leitura estrita, como no cenário 01 ([decisão](../../docs/decisions/2026-10-21-leitura-estrita-das-expectativas.md)).

Errar uma expectativa não é falha e não muda nenhum estado A5.

| Saída | Expectativa | HaltSim | ASA | Classificação |
|---|---|---|---|---|
| Erro do 1º míssil | `n` de cerca de 68; candidatos adequados; custo perto de 70 a 100 | `n0` 68; 6 de 9 adequados; custo dos adequados de 69,5 a 77,0 | `n0` 68; 9 de 9 adequados; custo de 66,5 a 76,1 | HaltSim: não confere (3 inadequados). ASA: confere |
| Tempo até o abate | Cauda pesada; `n` de cerca de 116; exatidão abaixo da nominal | `n0` 122; C06 com 90,0% contra 93,9% no erro do 1º míssil | `n0` 112; C06 com 92,4% contra 94,6% no erro do 1º míssil | confere nas 2 |
| AsaPy, nas 2 saídas | Parada precoce e exatidão baixa | custo 32,8 e 62,3; exatidão 80,9% e 77,4% | custo 33,0 e 60,9; exatidão 82,2% e 80,0% | confere nas 2 |

## Avaliação da metodologia (U29)

Erro de recomendação: critério recomendado com exatidão observada abaixo de 93%. Prática 2: critério mais barato com S1 pontual ≥ 90%, sem o AsaPy. Erro evitado: a forma de decidir erra, e a metodologia completa não erra.

### Erro do 1º míssil: HaltSim, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | C08 | não | C08 94,57% | 69,50 | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 80,91% | 32,81 | sim | sim |
| Prática 2: confiar no critério | C06 | não | C06 93,86% | 67,37 | sim | não |
| Ablação 1: sem Wilson | C06 | não | C06 93,86% | 67,37 | sim | não |
| Ablação 2: sem S antes de P | C06 | não | C06 93,86% | 67,37 | sim | não |
| Ablação 3: sem condições adversas | não se aplica | — | — | — | — | — |

### Erro do 1º míssil: ASA, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | C06 | não | C06 94,65% | 66,50 | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 82,20% | 32,98 | sim | sim |
| Prática 2: confiar no critério | C06 | não | C06 94,65% | 66,50 | não | não |
| Ablação 1: sem Wilson | C06 | não | C06 94,65% | 66,50 | não | não |
| Ablação 2: sem S antes de P | C06 | não | C06 94,65% | 66,50 | não | não |
| Ablação 3: sem condições adversas | não se aplica | — | — | — | — | — |

### Tempo até o abate: HaltSim, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | nenhuma | não | — | — | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 77,40% | 62,29 | sim | sim |
| Prática 2: confiar no critério | nenhuma | não | — | — | não | não |
| Ablação 1: sem Wilson | nenhuma | não | — | — | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 81,50% | 68,94 | sim | sim |
| Ablação 3: sem condições adversas | não se aplica | — | — | — | — | — |

### Tempo até o abate: ASA, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | nenhuma | não | — | — | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 79,96% | 60,91 | sim | sim |
| Prática 2: confiar no critério | C07 | sim | C07 91,61% | 73,42 | sim | sim |
| Ablação 1: sem Wilson | nenhuma | não | — | — | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 83,90% | 65,64 | sim | sim |
| Ablação 3: sem condições adversas | não se aplica | — | — | — | — | — |
