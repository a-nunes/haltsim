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

Interpretação segura desta slice:

- `fixed_budget` é baseline de custo, não critério adaptativo de convergência.
- `naive_fwci` é baseline first-hit por largura relativa de intervalo de confiança e deve ser interpretado com cautela; não é garantia de cobertura sequencial.
- `confirmed_fwci` é o critério operacional inicial recomendado para a v1, exigindo confirmações consecutivas, mas ainda deve ser lido como adaptação operacional da bancada.
- `asapy_relative_change` é uma heurística baseline inspirada em AsaPy; não integra AsaPy real e `asapy_threshold` não mede a mesma coisa que `relative_epsilon`.
- `n_max_reached` significa que o orçamento máximo configurado foi atingido antes da condição do critério; isso não é convergência.

Esta slice compara comportamento de stopping. Ela não calcula referência empírica, `N_ref`, erro contra referência, redução de custo, distância da melhor região, figuras, manifestos, relatórios prontos para artigo, integração ASA/AsaPy real nem simulação aeronáutica de alta fidelidade.

Executar a prova rápida do cenário smoke:

```bash
rtk uv run sandbox-aero smoke-scenario
```

Esse comando avalia um único ponto da bancada de rota sintética com modelo reduzido, normalizado e inspirado em Breguet. Ele imprime no terminal o rótulo `synthetic-route-model-v1`, os inputs usados (`route_distance_nm`, `altitude_ft`, `speed_kt`, `seed`), os outputs amostrais (`fuel_consumed`, `time_of_flight_hours`), diagnósticos concisos (`wind_component_kt`, `noise_factor`, `ground_speed_kt`, `lift_drag_ratio`) e o sinal `SUCCESS`. Ele não exige leitura de arquivos gerados e não é validação de um simulador aeronáutico.

Escopo: os comandos atuais oferecem inspeções locais da bancada sintética: versão, prévia de plano amostral, execução em batches em memória, comparação inicial de critérios de stopping e um smoke de cenário. Eles ainda não executam o workflow final de campanha com referência empírica, geração de artefatos do artigo, integração ASA/AsaPy real, nem simulador aeronáutico de alta fidelidade. Comandos de campanha v1 e geração de outputs serão documentados quando forem implementados.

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
