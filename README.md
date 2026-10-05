# Sandbox Aero — SIGE 2026

Sandbox experimental mínimo para avaliar critérios de parada em simulações estocásticas com sabor aeroespacial, no contexto do Artigo SIGE 2026 e da Fase 1 do mestrado.

## Propósito

Este projeto é uma bancada experimental intermediária para estudar, de forma local e reprodutível:

- amostragem por campanha com LHS e Monte Carlo;
- execução em batches;
- critérios de parada por orçamento fixo, naive FWCI, confirmed FWCI e heurística inspirada na AsaPy;
- observabilidade incremental para comparação de stopping e futuros insumos curados para tabelas/figuras do artigo.

## Escopo da v1

A v1 **não** integra ASA nem AsaPy real. Ela implementa um cenário autoral de rota econômica estocástica com modelo reduzido, normalizado, sintético e inspirado em Breguet, suficiente para comparar critérios de parada e apoiar a narrativa metodológica do SIGE sem reivindicar fidelidade aeronáutica validada.

Documentos centrais:

- `.compozy/specs/prd-sandbox-minimo.md`
- `.compozy/specs/sige-2026-sandbox-especificacao.md`
- `.compozy/handoff/pontos-em-aberto-sandbox.md`

Referências metodológicas:

- `.compozy/reference/referencias-criterios-parada-sandbox.md`
- `.compozy/reference/referencias-modelo-consumo.md`
- `.compozy/reference/context.md`

## Organização

- `.compozy/` — specs, handoffs, referências, ADRs, experimentos e tarefas do Compozy.
- `src/sandbox_aero/` — pacote Python do sandbox.
- `src/sandbox_aero/cli.py` — CLI `sandbox-aero`.
- `src/sandbox_aero/scenarios/` — cenários e funções de simulação.
- `src/sandbox_aero/sampling/` — geração de planos LHS e Monte Carlo.
- `src/sandbox_aero/stopping/` — critérios de parada.
- `src/sandbox_aero/experiments/` — orquestração de campanhas.
- `src/sandbox_aero/preprocessing/` — agregação e preparação de outputs.
- `tests/` — testes automatizados pragmáticos.
- [`metodology/`](metodology/README.md) — evidências A1–A5 e checklist incremental por cenário da aplicação da metodologia.
- `outputs/` — resultados gerados localmente; não versionar.

## Ambiente

Requisitos:

- Python `3.12`.
- `uv` para ambiente, dependências e execução.

Instalação:

```bash
rtk uv sync --all-groups
```

Verificação da versão do Python usada pelo ambiente:

```bash
rtk uv run python --version
```

## Comandos atuais

Validar testes:

```bash
rtk uv run pytest
```

Validar lint:

```bash
rtk uv run ruff check .
```

Formatar código quando necessário:

```bash
rtk uv run ruff format .
```

Executar a CLI mínima:

```bash
rtk uv run sandbox-aero --version
```

Pré-visualizar um plano amostral LHS ou Monte Carlo (MC):

```bash
rtk uv run sandbox-aero preview-sampling-plan --method {lhs,mc} --sample-count <n> --seed <seed> [--altitude-min-ft <ft>] [--altitude-max-ft <ft>] [--speed-min-kt <kt>] [--speed-max-kt <kt>]
```

Exemplo LHS pequeno:

```bash
rtk uv run sandbox-aero preview-sampling-plan --method lhs --sample-count 5 --seed 2026
```

Use `--method mc` para gerar o baseline Monte Carlo com a mesma interface. O comando imprime no terminal uma tabela com `sampling_method`, `sample_id`, `altitude_ft`, `speed_kt` e `seed`; ele não escreve arquivos nem cria outputs persistentes.

Gerar e salvar planos Monte Carlo, um CSV por campanha, **sem executar simulações**:

```bash
rtk uv run sandbox-aero generate-campaign-plans --method mc --campaign-count 3 --sample-count 300 --seed 2026 --output-dir outputs/campaign_plans/development_01
rtk uv run sandbox-aero inspect-campaign-plan --input-csv outputs/campaign_plans/development_01/campaign_0001.csv
```

O primeiro comando cria um diretório novo com `campaign_0001.csv`, `campaign_0002.csv` etc. A seed da campanha é `seed + campaign_id - 1`; cada CSV contém `campaign_id`, `campaign_seed` e as cinco colunas do plano amostral. `--sample-count` determina as linhas disponíveis por campanha, não a quantidade de simulações executadas. Os mesmos argumentos geram os mesmos arquivos, mas campanhas distintas usam seeds distintas. Ranges opcionais são os mesmos do comando de preview.

`manifest.json` registra configuração, política de seeds, formato e SHA-256 dos CSVs. O diretório de destino não pode existir, para impedir sobrescrita de planos. Se houver falha de escrita, arquivos parciais permanecem sem manifesto completo; use outro destino após inspecioná-los. A seed inicial e as seeds de campanha devem caber em inteiro não negativo de 64 bits.

`inspect-campaign-plan` carrega e valida o arquivo, mostra sua identificação e as primeiras linhas e não gera novas amostras. Na biblioteca:

```python
from pathlib import Path
from sandbox_aero.sampling.campaign_plans import load_campaign_plan

plan = load_campaign_plan(Path("outputs/campaign_plans/development_01/campaign_0001.csv"))
```

A leitura preserva ordem, entradas e seeds, sem regeneração. O carregador exige um único identificador/seed de campanha, IDs de amostra consecutivos, método MC e números válidos. Os hashes podem ser conferidos contra o manifesto; o carregador valida o CSV, mas não verifica automaticamente o hash.

Esta feature reutiliza o gerador atual sem modificar MC/LHS ou a reprodução SIGE. Não implementa ampliação de CSV nem parada online. A geração atual permite coincidências de seeds por execução; a política estatística final ainda deve ser avaliada no protocolo. Manter o CSV salvo elimina a necessidade de regenerar o mesmo plano para cada critério. `run-batch-execution` ainda gera seu próprio plano: não o use supondo que ele importa este CSV ou aplica stopping.

Executar uma inspeção de batch execution em memória:

```bash
rtk uv run sandbox-aero run-batch-execution --method {lhs,mc} --sample-count <n> --batch-size <n> --seed <seed> [--altitude-min-ft <ft>] [--altitude-max-ft <ft>] [--speed-min-kt <kt>] [--speed-max-kt <kt>]
```

Exemplo LHS pequeno:

```bash
rtk uv run sandbox-aero run-batch-execution --method lhs --sample-count 5 --batch-size 2 --seed 2026
```

O comando gera o plano amostral em memória, executa os pontos em batches e imprime duas evidências no terminal: `Sample results`, com resultados por amostra executada, e `Batch progress`, com progresso simples por batch. Os resultados por amostra preservam os campos centrais (`sampling_method`, `batch_id`, `sample_id`, `seed`, `altitude_ft`, `speed_kt`, `fuel_consumed`, `time_of_flight`) e acrescentam diagnósticos sintéticos do modelo (`wind_component_kt`, `noise_factor`, `base_fuel_consumed`, `ground_speed_kt`, `lift_drag_ratio`). Ele não escreve arquivos, não cria outputs prontos para artigo e não implementa critérios de parada.

Comparar critérios de parada no nível de campanha:

```bash
rtk uv run sandbox-aero compare-stopping --sample-count 1000 --batch-size 50 --seed 2026
```

Por padrão, o comando MVP cruza os métodos de amostragem LHS e Monte Carlo (`mc`) com os quatro critérios planejados: `fixed_budget`, `naive_fwci`, `confirmed_fwci` e `asapy_relative_change`. A saída impressa é a tabela final de comparação, com campos como `sampling_method`, `evaluation_mode`, `stopping_method`, `final_state`, `stop_reason`, consumo de amostras/batches e evidências finais de incerteza ou estabilização quando aplicáveis.

A escrita de CSV é opt-in explícito por `--output-csv` e grava somente a tabela final de comparação:

```bash
rtk uv run sandbox-aero compare-stopping --sample-count 1000 --batch-size 50 --seed 2026 --output-csv outputs/stopping_comparison.csv
```

Interpretação segura do `compare-stopping`:

- `fixed_budget` é baseline de custo, não critério adaptativo de convergência.
- `naive_fwci` é baseline first-hit por largura relativa de intervalo de confiança e deve ser interpretado com cautela; não é garantia de cobertura sequencial.
- `confirmed_fwci` é o critério operacional inicial recomendado para a v1, exigindo confirmações consecutivas, mas ainda deve ser lido como adaptação operacional da bancada.
- `asapy_relative_change` é uma heurística baseline inspirada em AsaPy; não integra AsaPy real e `asapy_threshold` não mede a mesma coisa que `relative_epsilon`.
- `n_max_reached` significa que o orçamento máximo configurado foi atingido antes da condição do critério; isso não é convergência.

O comando `compare-stopping` compara comportamento de stopping. Ele não calcula referência empírica, `N_ref`, erro contra referência, redução de custo, distância da melhor região, figuras, manifestos, relatórios prontos para artigo, integração ASA/AsaPy real nem simulação aeronáutica de alta fidelidade.

Comparar campanhas paradas com referência empírica:

```bash
rtk uv run sandbox-aero compare-reference --sample-count 6 --batch-size 3 --reference-sample-count 12 --reference-mode smoke --seed 2026 --reference-seed 3026
```

Esse comando smoke usa contagens reduzidas para revisão rápida e deve ser tratado como evidência preliminar. Para evidência full, preserve `N_ref = 5000` com `--reference-sample-count 5000` e `--reference-mode full`:

```bash
rtk uv run sandbox-aero compare-reference --sample-count 1000 --batch-size 50 --reference-sample-count 5000 --reference-mode full --seed 2026 --reference-seed 3026
```

A CLI imprime primeiro o bloco `Reference summary` (tabela `reference_summary`) e depois o bloco `Reference comparison` (tabela `reference_comparison`); em termos do contrato, `reference_summary` aparece antes de `reference_comparison`. A `reference_summary` identifica a referência empírica usada por método, incluindo campos como `reference_id`, `reference_mode`, `reference_kind`, `reference_sampling_method`, `n_ref`, `reference_seed`, `reference_mean_fuel_consumed`, `reference_min_fuel_consumed`, `reference_best_altitude_ft` e `reference_best_speed_kt`. A `reference_comparison` reaproveita o contexto de stopping e acrescenta métricas como `reference_error`, `minimum_fuel_error`, `best_region_distance` e `cost_reduction`.

Interpretação segura do `compare-reference`:

- A referência empírica é uma aproximação de alta amostragem no domínio da bancada; não é `ground truth`, não é verdade de referência, não é ótimo verdadeiro, não é resultado validado de aeronave, não é saída ASA, não é saída de AsaPy real nem simulação aeronáutica de alta fidelidade.
- As referências são específicas por método de amostragem: linhas LHS são comparadas com referências LHS e linhas MC são comparadas com referências MC. Não há uma única referência global misturando métodos.
- `reference_error` é o sinal primário de comparação desta slice, pois mede o erro da média de `fuel_consumed` da campanha parada contra a média da referência do mesmo método.
- `minimum_fuel_error`, `best_region_distance` e `cost_reduction` são contexto de apoio para entender mínimo amostrado, proximidade sintética da melhor região e economia de amostras contra `n_ref`; eles não formam ranking.
- Esta slice não declara vencedor, não calcula score composto e não produz figuras, tabelas, legendas, conclusões ou recomendações prontas para artigo.

A escrita de CSV também é opt-in explícito: use `--reference-summary-csv <path>` para a tabela `reference_summary` e `--reference-comparison-csv <path>` para a tabela `reference_comparison`.

Reproduzir o experimento de 8.000 resultados relatado no SIGE 2026:

```bash
rtk uv run python repro/sige-2026/run_empirical_coverage_study.py
rtk uv run python repro/sige-2026/generate_boxplot_amostras.py
rtk uv run pytest tests/repro/test_sige_2026_empirical_coverage.py
```

Essa execução usa referência LHS com `N_ref = 100000`, 1.000 campanhas por combinação, `n_max = 300` e batch 3. É computacionalmente cara. Os outputs permanecem fora do Git; a cópia acadêmica usada pelo manuscrito é preservada separadamente com hashes e proveniência. Esse estudo não deve ser confundido com os pacotes comparativos `build-article-package` abaixo, que usam outro desenho experimental.

Gerar um pacote local de outputs para revisar o fluxo de reporting:

```bash
rtk uv run sandbox-aero build-article-package --run-id smoke_article_package --package-mode smoke --output-root outputs/article_ready --sample-count 6 --batch-size 3 --sampling-method lhs --sampling-method mc --reference-sample-count 12 --reference-mode smoke --seed 2026 --reference-seed 3026 --confidence-level 0.95 --relative-epsilon 0.02 --n-min 3 --k-confirm 2 --asapy-threshold 0.02 --fixed-budget 6
```

Esse comando smoke gera uma rodada reduzida para validar o fluxo de empacotamento. A interface implementada aceita as opções `--run-id`, `--package-mode`, `--output-root`, `--sample-count`, `--batch-size`, `--seed`, `--sampling-method`, `--reference-sample-count`, `--reference-seed`, `--altitude-min-ft`, `--altitude-max-ft`, `--speed-min-kt`, `--speed-max-kt`, `--confidence-level`, `--relative-epsilon`, `--n-min`, `--k-confirm`, `--asapy-threshold`, `--fixed-budget` e `--reference-mode`.

Para uma rodada completa de demonstração do reporting, use `--package-mode full`, preserve `N_ref = 5000` com `--reference-sample-count 5000` e use um `--run-id` novo. Esse pacote não reproduz o experimento SIGE 2026:

```bash
rtk uv run sandbox-aero build-article-package --run-id full_article_candidate --package-mode full --output-root outputs/article_ready --sample-count 1000 --batch-size 50 --reference-sample-count 5000 --reference-mode full --seed 2026 --reference-seed 3026
```

O pacote é sempre um artefato local sob `outputs/article_ready/<run_id>/`, não é versionado e não publica nem sincroniza dados com Notion, Overleaf, GitHub releases, armazenamento externo ou qualquer outro destino de rede. O `run_id` precisa ser seguro para nome de diretório; se o diretório da rodada já existir e não estiver vazio, o comando falha para evitar sobrescrita acidental.

Layout esperado do pacote:

```text
outputs/article_ready/<run_id>/
├── manifest.json
├── crosswalk.csv
├── data/
│   ├── reference_summary.csv
│   └── reference_comparison.csv
├── tables/
│   ├── table_1_experimental_configuration.csv
│   └── table_2_method_comparison.csv
└── figures/
    ├── figure_1_conceptual_scenario.pdf
    ├── figure_2_experimental_cycle.pdf
    └── figure_3_primary_result.pdf
```

Artefatos obrigatórios:

- caminhos relativos esperados: `manifest.json`, `crosswalk.csv`, `data/reference_summary.csv`, `data/reference_comparison.csv`, `tables/table_1_experimental_configuration.csv`, `tables/table_2_method_comparison.csv`, `figures/figure_1_conceptual_scenario.pdf`, `figures/figure_2_experimental_cycle.pdf` e `figures/figure_3_primary_result.pdf`.
- `manifest.json`: identifica `run_id`, modo (`smoke` ou `full`), configuração, seeds, métodos, arquivos produzidos e caveats metodológicos.
- `crosswalk.csv`: liga cada exhibit do artigo aos arquivos, dados-fonte, métodos, campos usados e caveats.
- CSVs de dados em `data/`: `reference_summary.csv` e `reference_comparison.csv`.
- CSVs de tabelas em `tables/`: `table_1_experimental_configuration.csv` e `table_2_method_comparison.csv`.
- Figuras vetoriais PDF em `figures/`: `figure_1_conceptual_scenario.pdf`, `figure_2_experimental_cycle.pdf` e `figure_3_primary_result.pdf`.

Interpretação segura do `build-article-package`:

- `smoke` é somente validação local de fluxo e demonstração reduzida; não trate como evidência SIGE 2026.
- `full` demonstra o fluxo completo de reporting, mas não é a evidência do experimento SIGE 2026 e requer revisão humana antes de qualquer uso externo.
- O sandbox continua sendo uma bancada estocástica simplificada, sintética e local; não é simulador aeronáutico de alta fidelidade, não integra ASA real e não integra AsaPy real.
- As figuras e tabelas ajudam a revisar a bancada e seus critérios; elas não declaram vencedor, não automatizam conclusões do artigo e não publicam artefatos.

Comandos de verificação usados para esta atualização de documentação:

```bash
rtk uv run sandbox-aero build-article-package --run-id task07_smoke_20260617 --package-mode smoke --output-root outputs/article_ready --sample-count 6 --batch-size 3 --sampling-method lhs --sampling-method mc --reference-sample-count 12 --reference-mode smoke --seed 2026 --reference-seed 3026 --confidence-level 0.95 --relative-epsilon 0.02 --n-min 3 --k-confirm 2 --asapy-threshold 0.02 --fixed-budget 6
rtk uv run pytest tests/test_readme_documentation.py tests/test_slice_tracker_documentation.py tests/test_cli.py::test_cli_build_article_package_reduced_real_command_writes_complete_smoke_package tests/reporting/test_package.py
COVERAGE_FILE=outputs/article_ready/task07_coverage.coverage rtk uv run --with coverage coverage run -m pytest tests/test_readme_documentation.py tests/test_slice_tracker_documentation.py tests/test_cli.py::test_cli_build_article_package_reduced_real_command_writes_complete_smoke_package tests/reporting/test_package.py
COVERAGE_FILE=outputs/article_ready/task07_coverage.coverage rtk uv run --with coverage coverage report --include='tests/test_readme_documentation.py,tests/test_slice_tracker_documentation.py'
rtk uv run pytest
rtk uv run ruff check .
rtk uv run ruff format --check .
```

Evidência local registrada em 2026-06-17: o smoke CLI acima retornou sucesso e produziu `manifest.json`, `crosswalk.csv`, os dois CSVs de dados, os dois CSVs de tabelas e as três figuras PDF vetoriais sob `outputs/article_ready/task07_smoke_20260617/`. A validação local registrou testes direcionados de documentação/CLI/reporting com `28 passed`, cobertura dos testes de documentação tocados com `100%`, suíte completa com `651 passed`, `ruff check .` com `All checks passed!` e `ruff format --check .` com `55 files already formatted`.

Executar a prova rápida do cenário smoke:

```bash
rtk uv run sandbox-aero smoke-scenario
```

Esse comando avalia um único ponto da bancada de rota sintética com modelo reduzido, normalizado e inspirado em Breguet. Ele imprime no terminal o rótulo `synthetic-route-model-v1`, os inputs usados (`route_distance_nm`, `altitude_ft`, `speed_kt`, `seed`), os outputs amostrais (`fuel_consumed`, `time_of_flight_hours`), diagnósticos concisos (`wind_component_kt`, `noise_factor`, `ground_speed_kt`, `lift_drag_ratio`) e o sinal `SUCCESS`. Ele não exige leitura de arquivos gerados e não é validação de um simulador aeronáutico.

Escopo: os comandos atuais oferecem inspeções locais da bancada sintética: versão, prévia de plano amostral, execução em batches em memória, comparação inicial de critérios de stopping, comparação com referência empírica, pacote local de outputs do artigo e um smoke de cenário. Eles não executam integração ASA/AsaPy real, simulador aeronáutico de alta fidelidade, publicação externa, escrita de manuscrito, upload para Overleaf/Notion ou sincronização de artefatos gerados.

## Compozy e Skeeper

O Compozy foi inicializado para instalar skills e agentes no projeto.

O Skeeper rastreia documentação operacional em `.compozy/` usando o sidecar privado:

```text
git@github.com:a-nunes/sandbox-aero-specs.git
```

Fluxo esperado antes e depois de alterar Markdown em `.compozy/`:

```bash
rtk skeeper status
rtk skeeper sync
```

Não fazer commit/push sem decisão explícita.
