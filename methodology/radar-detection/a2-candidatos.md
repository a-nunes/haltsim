# A2 — Candidatos: cenário 03, detecção por radar

- **Status:** aprovado pelo autor em 30/10/2026, junto com o Gate 3.
- **Base:** [A2 do cenário 01](../fuel-route/a2-candidatos.md), seções 9 e 11. Os cartões dos oito candidatos valem aqui sem mudança, porque os ports não mudam.
- **Decisões:** [réplica HaltSim × ASA](../../docs/decisions/2026-10-30-replica-haltsim-asa.md) e [rodadas finais](../../docs/decisions/2026-10-30-rodadas-finais.md).

## 1. Candidatos e papéis

| Método | Papel | `eligible_for_a5` | Estado e motivo |
|---|---|---|---|
| C01, C03–C08, Naive, Confirmed | `candidate` | `true` | Sem mudança de papel |
| C02 | `candidate` | não roda | `incompativel_com_perfil`, por orçamento (seção 2) |
| AsaPy (regra real) | `diagnostic_baseline` | `false` | Comparador da prática atual; substitui o AsaPy-inspired (item 10 das rodadas finais) |
| Fixed | `fixed_budget_baseline` | `false` | Baseline de custo, com `n_max` 160 |

## 2. Compatibilidade com o perfil

- **Precisão relativa de 2%:** `d = 0,02 · r`. Os parâmetros relativos são os do cenário 01.
- **C02:** a constante crítica 3,45 exige `n ≈ (3,45 · CV / ε)²` execuções. Com o CV da caracterização, isso dá cerca de 400 execuções. O valor passa do teto de 160.
- **Demais candidatos:** o tamanho exigido é de cerca de 130 execuções. Ele cabe no teto.
- **Pilotos:** `n_min` 50 e pilotos de 50 ou 51 execuções cabem no teto. Valem os valores do A3 do cenário 01.

## 3. Validade do replay (ASA)

O ASA executa `n_max` inteiro em cada campanha. Os critérios rodam depois, por replay. As 2 condições da [decisão de 19/10/2026](../../docs/decisions/2026-10-19-modos-replay-parada-operacional.md) valem para todos os métodos:

1. cada critério é um tempo de parada: decide só com as observações já recebidas;
2. nenhum critério altera a trajetória: as entradas da campanha vêm do DOE, antes de qualquer decisão.
