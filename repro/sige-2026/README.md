# Reprodução do experimento do artigo SIGE 2026

Esta pasta tem o código que produziu a evidência empírica do artigo do HaltSim no SIGE 2026.

## Reprodução exata do artigo

Os números publicados vêm da versão marcada com a tag `sige-2026-publicado`. Para reproduzi-los byte a byte:

```bash
git checkout sige-2026-publicado
uv sync
uv run python repro/sige-2026/run_empirical_coverage_study.py
```

## Diferença no código atual

O código atual reproduz a referência LHS byte a byte. O orçamento fixo, o Naive e o Confirmed tomam as mesmas decisões do artigo, com diferença numérica máxima de 4,6e-13. A AsaPy-i diverge: 122 de 2.000 campanhas param em `n` diferente. Desde 05/10/2026, a regra exige estabilidade da média e do desvio-padrão; o artigo usou só a média.

## Execução completa

Na raiz do repositório:

```bash
uv run python repro/sige-2026/run_empirical_coverage_study.py
```

A configuração padrão roda 1.000 campanhas para cada combinação de amostragem (LHS ou Monte Carlo) e critério de parada (quatro critérios). São 8.000 linhas de resultado. A referência é LHS, com `N_ref = 100000` e semente 3026. As campanhas começam na semente 2026, com `n_max = 300`, `n_min = 100` e lotes de 3. As opções estão em `--help`.

O script grava três CSV em `outputs/empirical_coverage/lhs_truth_n100000_budget300_batch3/`, fora do Git:

- `reference_results.csv`: as 100.000 observações LHS da referência empírica;
- `campaign_results.csv`: os 8.000 resultados finais das campanhas;
- `coverage_analysis.csv`: as oito linhas agregadas.

## Figura

```bash
uv run python repro/sige-2026/generate_boxplot_amostras.py
```

O script lê `campaign_results.csv` e grava a figura em PNG, SVG e PDF em `outputs/article_figures/`.

## Teste reduzido

```bash
uv run pytest tests/repro/test_sige_2026_empirical_coverage.py
```

O teste usa configurações pequenas e uma pasta temporária. Ele não repete a execução completa.
