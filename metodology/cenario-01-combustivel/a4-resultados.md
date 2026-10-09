# A4 — Piloto nominal de desenvolvimento

- **Data:** 08/10/2026; execução autorizada explicitamente pelo usuário após configuração.
- **Rodada:** `outputs/pilot-nominal-400-20261008/`.
- **Contrato:** A3 de desenvolvimento e snapshot `config-snapshot.json`; não campanha principal.
- **Comando:** `uv run python outputs/pilot-nominal-400-20261008/run_pilot.py --execute`.
- **Código:** HEAD `f354ab76677ca9f764e232dee46aeb827adf84ed` com alterações documentais; script operacional/hash e estado Git no manifesto. Nenhuma alteração em src/tests.

## Execução e validade técnica observada

400 campanhas nominais, 12 métodos, 4.800 execuções; **1.120.859 chamadas realizadas**, zero falhas técnicas, retries ou exclusões. Tempo total546,28s (9,10min); pico RSS170,64MiB. Streams por campanha/componentes conforme config, reiniciados por método; prefixos de respostas e diagnósticos conferidos exatamente entre métodos, sem cache de simulações. Referência fixa1114.6116506227847, separada das campanhas.

Planos de entrada JSON em `plans/`, exports nativos por campanha/método em `campaigns/`, pontuações em `campaign-scores.json`, agregado em `summary.json`, configuração/manifesto/log/script/patch na raiz da rodada. Seeds dos campos legados são marcadores de compatibilidade; as chaves dos streams no payload controlam os sorteios. Não importar esses planos pelo loader CSV legado.

Validações: Ruff e auto-check do script;269testes relevantes aprovados em4,99s;4.800exports carregados com verificação de hashes/contagens/estados; custo reconciliado; fontes preservadas durante a execução. Não houve auditoria científica integral dos ports nem suíte completa nova. Revisão focal de fidelidade permanece necessária antes de A5 final.

## Requisitos S — contagens de sucesso em400

A/P/F abaixo: atendimento/inconclusivo/falha conclusiva pelos limites Wilson95%. Os números são sucessos/400, não cobertura populacional demonstrada.

| Método | Custo médio realizado | Conclusões | S1 | S2 | S3 | S4 |
|---|---:|---:|---|---|---|---|
| C01 relative_magnitude | 243,49 | 400 | 400 A | 270 F | 378 A | 378 P |
| C02 sts_relative | 291,80 | 85 | 85 F | 41 F | 395 A | 83 F |
| C03 chow_robbins | 240,98 | 400 | 400 A | 0 F | 377 A | 377 P |
| C04 steland_chang | 217,00 | 353 | 353 P | 0 F | 357 P | 328 F |
| C05 hu_multistage | 242,32 | 386 | 386 A | 0 F | 370 P | 362 P |
| C06 hu_double_sequential | 240,98 | 400 | 400 A | 0 F | 377 A | 377 P |
| C07 grouped_contrast | 231,60 | 372 | 372 A | 0 F | 372 A | 345 F |
| C08 grouped_variance | 242,65 | 398 | 398 A | 0 F | 378 A | 376 P |
| naive_fwci | 245,94 | 400 | 400 A | 284 F | 380 A | 379 P |
| confirmed_fwci | 251,10 | 399 | 399 A | 365 P | 380 A | 380 P |
| asapy_relative_change | 54,30 | 400 | 400 A | 0 F | 271 F | 376 P |
| fixed_budget | 300,00 | 400 | 400 A | 0 F | 395 A | 0 F |

Fixed não é elegível a A5; seus scores são diagnósticos. Saídas e decisões numéricas completas estão no resumo JSON.

## Limite de comparação revelado pelo piloto

S2 compara a semi-largura ao limiar externo `0,02 × r = 22.292233012455696`. C03–C08 usam d=22.31214314840166 aprovado antes da nova referência. Seus intervalos terminais excedem mecanicamente o limiar em aproximadamente 0,0893%. Nenhum intervalo de largura 2d pode atender S2 sob o contrato atual. **Os 0/400 em S2 não demonstram defeito dos algoritmos.** O conflito entre parametrização histórica e limiar externo exige revisão humana; não recalibrar d ou alterar S2 retroativamente.

Naive/C01 usam sua própria média na regra relativa nativa: atendê-la não assegura S2 com denominador externo r. AsaPy reconhece estabilidade, não precisão: custo baixo não prova qualidade superior; 271/400 atendem S3.

A classificação S automática é provisória: dez métodos elegíveis têm ao menos uma falha conclusiva; confirmed tem inconclusões. Não constitui A5 final ou seleção. Revisão focal de fidelidade/compatibilidade e diagnóstico do contrato permanecem necessários. Nenhum candidato atende todos S com evidência suficiente; não declarar preferência por custo.

## Próximas ações

1. Examinar conflito S2/d e decidir prospectivamente uma nova versão, sem reescrever esta rodada.
2. Revisar fidelidade dos ports antes de A5 final.
3. Preservar inconclusões e estados: C02 315 cap; C04/C05 47/14 recusas de orçamento; C07/C08 28/2 cap; confirmed 1 cap.
4. Definir adversa/controle normal antes de nova execução, sem expansão automática.
