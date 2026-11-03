# A5 — Declarações condicionais da rodada final: cenário 03 (`radar-detection`)

- **Contrato:** [`cenario03-final-v1`](a3-rodada-final.md).
- **Status:** estados e declarações conferidos contra as avaliações citadas no [A4](a4-rodada-final.md) em 03/11/2026, sem divergência (revisão da dissertação, item A-07). A seção de expectativas foi aprovada pelo autor em 03/11/2026 (rodada G21) ([decisão de 21/10/2026](../../docs/decisions/2026-10-21-autoria-da-interpretacao.md)).

## Campos comuns

- **Objetivo terminal:** média da distância da detecção com semi-largura `d = 0,02 · r` e nível nominal de 95%.
- **Requisitos S:** S1 ≥ 90%; S2 ≥ 90%; exatidão com meta 95% e tolerância 93%; Wilson de 95%.
- **Modo:** HaltSim com parada operacional e custo `realized`. ASA com replay de `n_max` e custo `virtual`. Unidade: execuções do cenário.
- **Sem A5:** AsaPy e Fixed. Eles ficam só no A4.
- **Limite de transferência (U24):** modelo sintético calibrado pela forma. Não vale para outro cenário, outro `n_max` ou outro batch.
- **Regra de seleção:** menor custo médio entre os candidatos adequados. Empate exato dá 2 vencedores.

## Resumo: estado A5 por candidato

| Candidato | Distância da detecção, nominal, HaltSim | Distância da detecção, nominal, ASA |
|---|---|---|
| C01 | adequado | adequado |
| C03 | adequado | adequado com tolerância |
| C04 | inadequado | inadequado |
| C05 | inadequado | inadequado |
| C06 | adequado | adequado com tolerância |
| C07 | inadequado | inadequado |
| C08 | adequado | adequado |
| Naive | adequado | adequado |
| Confirmed | adequado | adequado |
| C02 | `incompativel_com_perfil` | `incompativel_com_perfil` |
| **Seleção condicional** | C06 | C06 |

## Declarações

### Distância da detecção, nominal, HaltSim

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 133,94 |
| C03 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 131,29 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 119,87 |
| C05 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 127,49 |
| C06 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 131,29 |
| C07 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 123,94 |
| C08 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 133,29 |
| Naive | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 136,01 |
| Confirmed | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 140,91 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 400 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

### Distância da detecção, nominal, ASA

| Candidato | Estado A5 | Motivo | Ressalvas | Ação recomendada | S1 · S2 · exatidão | Custo médio |
|---|---|---|---|---|---|---:|
| C01 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 132,90 |
| C03 | adequado com tolerância | todos os requisitos S atendidos | exatidão entre 93% e 95%, abaixo do nível nominal | adotar, sob as condições avaliadas | A · A · T | 130,23 |
| C04 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 119,64 |
| C05 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 127,05 |
| C06 | adequado com tolerância | todos os requisitos S atendidos | exatidão entre 93% e 95%, abaixo do nível nominal | adotar, sob as condições avaliadas | A · A · T | 130,22 |
| C07 | inadequado | falha conclusiva: S1, S2, exatidão | nenhuma | rejeitar, para este perfil | F · F · F | 122,91 |
| C08 | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 132,24 |
| Naive | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 134,97 |
| Confirmed | adequado | todos os requisitos S atendidos | nenhuma | adotar, sob as condições avaliadas | A · A · A | 139,88 |
| C02 | `incompativel_com_perfil` | a constante crítica 3,45 exige cerca de 400 execuções, acima do `n_max` | nenhuma | rejeitar, para este perfil | não rodou | — |

## Expectativas prévias (U26)

**Aprovado pelo autor em 03/11/2026** (rodada G21 da revisão da dissertação; mesmo conteúdo do Cap. 5). Leitura estrita, como no cenário 01, onde a expectativa tem regra. A linha "comportamento próximo ao da nominal do cenário 01" não tinha regra de leitura fixada antes e não é classificada: criar a regra depois de ver o resultado seria leitura *post hoc*.

Errar uma expectativa não é falha e não muda nenhum estado A5.

| Grupo | Expectativa | HaltSim | ASA | Classificação |
|---|---|---|---|---|
| Candidatos | `n` de cerca de 130 e razão `n/n_max` de 0,8 | `n0` 131; razão 0,82; C03 com custo 131,3 | `n0` 130; razão 0,81; C03 com custo 130,2 | confere nas 2 |
| Candidatos | Comportamento próximo ao da nominal do cenário 01 | 6 de 9 adequados; nominal do 01: 8 de 9 | 6 de 9 adequados; nominal do 01: 7 de 9 | sem regra de leitura |
| AsaPy | Parada precoce e exatidão baixa | custo 31,8; exatidão 64,6% | custo 32,1; exatidão 63,9% | confere nas 2 |

## Avaliação da metodologia (U29)

Erro de recomendação: critério recomendado com exatidão observada abaixo de 93%. Prática 2: critério mais barato com S1 pontual ≥ 90%, sem o AsaPy. Erro evitado: a forma de decidir erra, e a metodologia completa não erra.

### Distância da detecção: HaltSim, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | C06 | não | C06 94,41% | 131,29 | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 64,65% | 31,84 | sim | sim |
| Prática 2: confiar no critério | C06 | não | C06 94,41% | 131,29 | não | não |
| Ablação 1: sem Wilson | C06 | não | C06 94,41% | 131,29 | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 90,31% | 119,87 | sim | sim |
| Ablação 3: sem condições adversas | não se aplica | — | — | — | — | — |

### Distância da detecção: ASA, nominal

| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | Muda a decisão? | Erro evitado pela metodologia? |
|---|---|---|---|---:|---|---|
| Metodologia (S antes de P) | C06 | não | C06 94,13% | 130,22 | — | — |
| Prática 1: AsaPy sempre | AsaPy | sim | AsaPy 63,94% | 32,11 | sim | sim |
| Prática 2: confiar no critério | C06 | não | C06 94,13% | 130,22 | não | não |
| Ablação 1: sem Wilson | C06 | não | C06 94,13% | 130,22 | não | não |
| Ablação 2: sem S antes de P | C04 | sim | C04 90,00% | 119,64 | sim | sim |
| Ablação 3: sem condições adversas | não se aplica | — | — | — | — | — |
