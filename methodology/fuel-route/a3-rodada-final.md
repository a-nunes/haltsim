# A3 — Rodada final: cenário 01

- **Versão:** `cenario01-final-v1`.
- **Status:** congelado no Gate 3, aprovado pelo autor em 30/10/2026. Decisão: [Gate 3 das rodadas finais](../../docs/decisions/2026-10-30-gate3-rodadas-finais.md). O lado ASA já estava congelado em `outputs/rodada-final-20261030-fuel-route/freeze.json`.
- **Base:** [A3 da campanha principal](a3-campanha-principal.md), que continua congelado, e [rodadas finais](../../docs/decisions/2026-10-30-rodadas-finais.md).
- **Configuração:** [`a3-rodada-final-config.json`](a3-rodada-final-config.json).

Só os itens abaixo mudam. Os demais itens U01–U29 são os do A3 da campanha principal.

| # | Mudança |
|---|---|
| U01 | As referências das 3 condições são refeitas com as seeds novas. A configuração começa sem `r` |
| U04, U05 | O AsaPy real substitui o AsaPy-inspired. Ele não tem elegibilidade para o A5 e continua como comparador da prática atual |
| U06 | AsaPy: comparação `<`, sem `n_min`, limiar 0,02 |
| U07 | O AsaPy usa lote de 5 e faz a 1ª comparação no 2º lote |
| U08 | Seed-mestra 20261030. Mesmas chaves, propósitos e índices de condição 0, 1 e 2. O componente 5 é a seed do ASA |
| U15 | HaltSim: parada operacional. ASA: replay de `n_max` inteiro na nominal |
| U16 | ASA: custo `virtual` por critério |
| U17 | Falha técnica no ASA é reexecutada no fim |
| U20 | Conjunto de comparação com os 9 candidatos elegíveis |

**Prova de pareamento:** com esta configuração, `asa/tools/round_doe.py` gera conteúdo idêntico aos 2 DOEs congelados do `fuel-route`, por SHA-256 do CSV descompactado.

## Gate 3

Aprovado pelo autor em 30/10/2026, inclusive o lote de 5 do AsaPy (U07).
