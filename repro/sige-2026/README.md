# Reprodução do experimento SIGE 2026

Este diretório contém o código que produziu a evidência empírica relatada no artigo HaltSim submetido ao SIGE 2026.

## Execução completa

A partir da raiz do projeto:

```bash
uv run python repro/sige-2026/run_empirical_coverage_study.py
```

A configuração padrão executa 1.000 campanhas para cada combinação de LHS/Monte Carlo e quatro critérios de parada, produzindo 8.000 linhas. Usa referência LHS com `N_ref = 100000`, seed 3026, campanhas iniciando na seed 2026, `n_max = 300`, `n_min = 100` e batches de 3.

Três CSVs são escritos em `outputs/empirical_coverage/lhs_truth_n100000_budget300_batch3/`, fora do Git:

- `reference_results.csv`: as 100.000 observações LHS usadas para calcular o baseline empírico;
- `campaign_results.csv`: os 8.000 resultados finais das campanhas;
- `coverage_analysis.csv`: as oito linhas agregadas.

A cópia acadêmica imutável usada pelo manuscrito reside em `research/haltsim/experiments/sige-2026/` no workspace acadêmico.

## Figura

```bash
uv run python repro/sige-2026/generate_boxplot_amostras.py
```

O script lê o CSV completo e gera PNG, SVG e PDF em `outputs/article_figures/`.

## Teste reduzido

```bash
uv run pytest tests/repro/test_sige_2026_empirical_coverage.py
```

O teste usa configurações pequenas e diretório temporário. Ele não repete a execução completa.
