# Reprodução do experimento SIGE 2026

Este diretório contém o código que produziu a evidência empírica relatada no artigo HaltSim submetido ao SIGE 2026.

## Reprodução exata do artigo

Os números publicados vêm do commit `61ff07b`, marcado com a tag `sige-2026-publicado`. Para reproduzi-los byte a byte:

```bash
git checkout sige-2026-publicado
uv sync
uv run python repro/sige-2026/run_empirical_coverage_study.py
```

## Divergência do código atual

O código atual reproduz a referência LHS byte a byte. O orçamento fixo, o Naive e o Confirmed têm as mesmas decisões, com diferença numérica máxima de 4,6e-13. O AsaPy-inspired diverge: 122 de 2.000 campanhas param em `n` diferente. Desde 05/10/2026 (commit `385b8a5`), a regra exige estabilidade da média e do desvio-padrão; o artigo usou só a média. Ver `docs/decisions/2026-10-19-reproducao-sige-2026.md`.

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
