# A4 — Piloto nominal v2 com d alinhado a S2

Data:09/10/2026. Rodada completa: `outputs/pilot-nominal-400-v2-20261009-restart/`. [Decisão](../../docs/decisions/2026-10-09-alinhamento-d-s2-piloto.md); [configuração v2](piloto-nominal-config-v2.json). Comando: `uv run python outputs/pilot-nominal-400-v2-20261009-restart/run_pilot.py --execute`.

400campanhas×12métodos, 4.800exports, 1.122.015chamadas, zero falhas técnicas.396,44s; pico RSS169,75MiB. Ruff/auto-check aprovados; todos exports verificados por loader com hashes, contagens/estados/custo reconciliados. Nenhuma mudança src/tests; suíte anterior269testes permanece evidência da primeira execução, não teste novo desta rodada.

Mesmos planos da [primeira rodada](a4-resultados.md); não representam400novas replicações independentes dela. Preliminar/referência separadas. Tentativa parcial v2 preservada e não incluída nas contagens abaixo.

## Sucessos por requisito em400campanhas

A=atendido; I=inconclusivo; F=falha conclusiva, conforme Wilson95%. Sem A5 final.

| Método | Custo médio | S1 | S2 | S3 | S4 |
|---|---:|---|---|---|---|
| C01 | 243,49 | 400 A | 270 F | 378 A | 378 I |
| C02 | 291,80 | 85 F | 41 F | 395 A | 83 F |
| C03 | 241,35 | 400 A | 400 A | 376 A | 376 I |
| C04 | 216,75 | 352 I | 352 I | 356 I | 327 F |
| C05 | 243,50 | 388 A | 388 A | 374 A | 367 I |
| C06 | 241,35 | 400 A | 400 A | 376 A | 376 I |
| C07 | 232,32 | 371 I | 371 I | 372 A | 344 F |
| C08 | 243,14 | 398 A | 398 A | 377 A | 375 I |
| Naive | 245,94 | 400 A | 284 F | 380 A | 379 I |
| Confirmed | 251,10 | 399 A | 365 I | 380 A | 380 I |
| AsaPy-inspired | 54,30 | 400 A | 0 F | 271 F | 376 I |
| Fixed | 300,00 | 400 A | 0 F | 395 A | 0 F |

## Interpretação limitada

O conflito mecânico d/S2 foi eliminado: todos intervalos terminais C03–C08 atendem largura-alvo; ausências de intervalo continuam falhas S2. C04 e C07 não comprovam taxa mínima S2 por não conclusões e incerteza.

Nenhum elegível comprova todos S. C03/C05/C06/C08 e Confirmed têm ao menos uma inconclusão sem falha conclusiva; C01/C02/C04/C07/Naive/AsaPy têm falhas conclusivas em requisitos. Fixed não é elegível. Essa é leitura dos requisitos S, não substitui precedência T/compatibilidade/revisão para A5.

S4 continua contenção da referência empírica, não cobertura populacional. Nenhuma superioridade por custo declarada. Preservar inconclusões; não ampliar automaticamente campanhas. Revisão focal dos ports e desenho adverso/controle normal permanecem próximos passos possíveis com decisão humana.
