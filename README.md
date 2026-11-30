# HaltSim

Ambiente sintético de avaliação de critérios de parada para campanhas de simulação Monte Carlo.

## O que é

O HaltSim executa campanhas de simulação sobre cenários sintéticos, aplica critérios de parada e grava os resultados com proveniência. Ele aplica a metodologia de avaliação e seleção condicional de critérios de parada: julga cada critério contra requisitos fixados antes da rodada e declara se ele é adequado à campanha.

O HaltSim é o artefato em *software* da dissertação:

> NUNES, Artur Ligieri. *Critérios de parada em campanhas de simulação estocástica: uma metodologia experimental para avaliação e seleção condicional*. Dissertação (Mestrado em Engenharia Eletrônica e Computação) – Instituto Tecnológico de Aeronáutica, São José dos Campos, 2027.

O HaltSim tem duas entradas, que chamam o mesmo núcleo:

- um assistente local, em Streamlit, que guia as etapas da metodologia;
- a linha de comando `sandbox-aero`.

O pacote Python se chama `sandbox_aero`. Os termos estão no [glossário](methodology/glossario.md). A metodologia está em [`docs/metodologia-experimental-v1.0.md`](docs/metodologia-experimental-v1.0.md), a mesma do Cap. 4 da dissertação.

## O que não é

- Não é um simulador aeronáutico validado. Os cenários são modelos reduzidos e sintéticos: consumo de combustível numa rota de 150 NM (inspirado em Breguet), engajamento BVR e detecção radar. Os números valem só para o ambiente sintético.
- Não integra o ASA (Ambiente de Simulação Aeroespacial) nem a biblioteca AsaPy, e não se conecta a eles.
- A regra de parada da AsaPy (`basic_stop`) é reimplementada no HaltSim, em `src/sandbox_aero/stopping/asapy_basic_stop_procedure.py`. O HaltSim não importa a AsaPy.
- A usabilidade do assistente não foi avaliada.

## Requisitos e instalação

Requisitos: Python 3.12 e [`uv`](https://docs.astral.sh/uv/).

Na raiz do repositório:

```bash
uv sync --all-groups
uv run sandbox-aero --help
```

O `uv sync` instala as dependências (`numpy`, `pandas`, `scipy`, `matplotlib`) e os grupos `dev` (`pytest`, `ruff`) e `ui` (`streamlit`). As versões exatas ficam em `uv.lock`.

## Início rápido: o assistente

```bash
uv run streamlit run src/sandbox_aero/study_app/main.py
```

- Rode o comando na raiz do repositório, para o Streamlit ler `.streamlit/config.toml`. Esse arquivo limita o app a esta máquina (`localhost`) e desliga a telemetria do Streamlit.
- O app abre em `http://localhost:8501`. Para fechar, pressione `Ctrl+C` no terminal.
- Os estudos ficam em `outputs/estudos/`. Para usar outra pasta, defina `HALTSIM_WORK_FOLDER`.

Para percorrer a metodologia com o estudo de demonstração (`examples/estudo-demonstracao.json`):

1. Na tela Início, clique em "Copiar um exemplo", escolha "Estudo de demonstração" e confirme. O app copia o estudo para uma pasta nova e abre o passo 1.5.
2. Aprove o *Gate* 1 (passo 1.5) e o *Gate* 2 (passo 2.5): marque a confirmação e digite o seu nome.
3. No passo 4.1, clique em "Rodar referência" e depois em "Usar este r".
4. Aprove o *Gate* 3 (passo 4.2) e congele o contrato (passo 4.3).
5. Rode a campanha principal (passo 4.5) e a avaliação (passo 5.1).
6. No passo 5.2, gere o registro de resultados (A4) e a declaração de adequação (A5).

O estudo de demonstração tem a condição nominal do consumo de combustível, 4 métodos (C03, Naive, AsaPy-i e Fixed), `n_max = 150` e 200 campanhas. O congelamento exige a árvore Git limpa: deixe a pasta de trabalho fora do Git, como a padrão (`outputs/` está no `.gitignore`).

O outro exemplo, `examples/estudo-cenario-01.json`, reproduz o estudo da campanha principal do consumo de combustível. A exportação do contrato dele é igual a `methodology/fuel-route/a3-campanha-principal-config.json`, sem a chave `status`.

## Linha de comando

Os subcomandos `study-*` leem uma configuração JSON do estudo: cenário, condições, métodos, sementes e requisitos. A configuração reduzida `tests/fixtures/study-config-reduced.json` serve para experimentar: 2 campanhas por condição. Copie-a antes, porque `study-set-reference` reescreve a configuração.

```bash
mkdir -p outputs
cp tests/fixtures/study-config-reduced.json outputs/config.json

# 1. Referência r de cada condição
uv run sandbox-aero study-reference --config outputs/config.json --output-dir outputs/referencia
uv run sandbox-aero study-set-reference --config outputs/config.json --reference-dir outputs/referencia

# 2. Campanha: todos os métodos sobre as mesmas execuções de cada campanha
uv run sandbox-aero study-campaign --config outputs/config.json --output-dir outputs/rodada

# 3. Avaliação: requisitos, declaração de adequação e seleção condicional
uv run sandbox-aero study-evaluate --run-dir outputs/rodada --output-dir outputs/avaliacao
```

O que cada subcomando faz:

| Subcomando | O que faz | Grava |
|---|---|---|
| `study-reference` | Roda a referência de cada condição: etapa preliminar, etapa final e, enquanto a meta de precisão falhar, extensões (`extension-01`, `extension-02`, …). `--conditions` escolhe condições. | Por etapa: `observations.csv`, `summary.json`, `manifest.json`, `verification-report.md` |
| `study-set-reference` | Copia `r` da última etapa para a configuração. | A própria configuração |
| `study-campaign` | Roda as campanhas pareadas, com parada operacional e custo realizado. `--conditions` e `--methods` escolhem subconjuntos. `--workers N` roda as campanhas de cada condição em `N` processos (só no Linux). | `config-snapshot.json`, `manifest.json` e, por campanha, `plan.json`, uma pasta por método e `record.json` |
| `study-resume` | Continua uma rodada interrompida (`--run-dir`) com a configuração gravada. Recusa código diferente do código da primeira tentativa. | A mesma rodada |
| `study-evaluate` | Calcula taxa de conclusão, incerteza declarada, exatidão, diagnósticos, custo, declaração de adequação e seleção condicional. `--campaigns k` avalia só as campanhas `1..k`. | `summary.json`, `table.csv`, `manifest.json` |
| `study-asa-reference` | Calcula `r` a partir das rodadas de referência gravadas por um simulador externo (`--results`). | Resumo da referência (`--output`) |
| `study-replay` | Avalia por *replay* uma rodada fechada de um simulador externo, que rodou `n_max` execuções por campanha (`--results`), com a referência de `study-asa-reference` (`--reference-summary`). O custo é virtual. | `records.jsonl`, `summary.json`, `table.csv`, `manifest.json` |

O formato do arquivo de resultados do *replay* é o que `load_round_results` lê, em `src/sandbox_aero/study/asa_replay.py`. Uma rodada com linhas sem resultado é recusada.

Regras comuns:

- Os comandos que criam uma rodada ou uma avaliação exigem uma pasta de saída nova e não sobrescrevem arquivos.
- Uma falha técnica preserva a evidência e para a rodada, sem nova tentativa. O comando sai com código 1.
- `n_max_reached` nunca conta como sucesso.

Outros subcomandos, fora do fluxo do estudo:

- `generate-campaign-plans` grava um CSV de entradas por campanha, sem executar simulações; `inspect-campaign-plan` valida um CSV salvo.
- `run-online-campaign` roda um método sobre um plano salvo, em parada operacional. `--procedure` aceita os nomes no código do [glossário](methodology/glossario.md), §6, exceto `asapy_basic_stop`.

Use `uv run sandbox-aero <subcomando> --help` para ver as opções.

## Organização do código

| Pasta | Conteúdo |
|---|---|
| `src/sandbox_aero/models/` | Modelos puros dos cenários: atmosfera, aerodinâmica, consumo na rota, engajamento, radar e ruído |
| `src/sandbox_aero/scenarios/` | Cenários de rota, engajamento e radar e o adaptador de execução |
| `src/sandbox_aero/sampling/` | Amostragem (Monte Carlo e LHS), planos salvos, fontes de entradas e trajetória gravada (*replay*) |
| `src/sandbox_aero/stopping/` | Contratos dos procedimentos de parada e um módulo por método |
| `src/sandbox_aero/experiments/` | Executor da campanha e comparação de procedimentos |
| `src/sandbox_aero/reporting/` | Exportação e leitura verificada de resultados |
| `src/sandbox_aero/study/` | Estudo de simulação: condições, referência, campanha pareada, avaliação, declaração de adequação, *Gates* e congelamento |
| `src/sandbox_aero/study_app/` | Assistente em Streamlit, em português e inglês |
| `src/sandbox_aero/cli.py`, `study_cli.py`, `online_cli.py` | Linha de comando |
| `tests/` | Testes, na mesma estrutura do pacote |
| `examples/` | Estudos prontos para o assistente e um exemplo de extensão em Python (`online_extension.py`) |
| `repro/sige-2026/` | Reprodução do artigo SIGE 2026 |
| `methodology/` | Os contratos de evidência congelados das rodadas da dissertação (`<cenário>/a3-*-config.json`), as configurações dos pilotos (`fuel-route/piloto-nominal-config*.json`) e o glossário |
| `docs/` | A metodologia v1.0 |

As rodadas da dissertação foram congeladas sob a v0.3 da metodologia, que tem as mesmas regras de decisão da v1.0. Os pacotes congelados dessas rodadas gravam o *hash* da v0.3. Ela saiu da versão atual e está no histórico do repositório: `git log -- docs/metodologia-experimental-v0.3.md` mostra os *commits* em que ela existe. O congelamento atual grava o *hash* da v1.0.

As pastas de `methodology/` são `fuel-route/` (consumo de combustível), `air-engagement/` (engajamento BVR) e `radar-detection/` (detecção radar). Cada uma tem o contrato da rodada final e os das duas replicações. O consumo de combustível tem também o da campanha principal.

## Reprodução dos resultados da dissertação

- **Contratos:** os 13 arquivos `methodology/*/a3-*-config.json`. Cada um é a configuração congelada de uma rodada e não é editado.
- **Dados:** os dados das rodadas ficam no repositório `haltsim-data`: <https://github.com/a-nunes/haltsim-data>, DOI [10.5281/zenodo.24667448](https://doi.org/10.5281/zenodo.24667448).
- **Código:** o manifesto de cada rodada grava o *commit* do código (`code.revision`), o estado da árvore de trabalho, o SHA-256 de cada arquivo-fonte do pacote e as versões do Python e do NumPy.
- **Commits:** os manifestos gravam os *hashes* de antes da edição do histórico. A tabela "commit original → publicado" está em [`HISTORICO-EDITADO.md`](HISTORICO-EDITADO.md). A lista completa está em [`HISTORICO-EDITADO-commits.csv`](HISTORICO-EDITADO-commits.csv).

Para repetir uma rodada: faça `git checkout` do *commit* publicado que corresponde ao do manifesto, rode `uv sync` e use os subcomandos `study-*` com o contrato da rodada. Compare as saídas com os dados publicados.

## Reprodução do artigo SIGE 2026

Os números do artigo vêm da tag `sige-2026-publicado`:

```bash
git checkout sige-2026-publicado
uv sync
uv run python repro/sige-2026/run_empirical_coverage_study.py
```

No código atual, a referência LHS, o Fixed, o Naive e o Confirmed têm as mesmas decisões do artigo. A AsaPy-i diverge: a regra atual exige estabilidade da média e do desvio-padrão, e o artigo usou só a média. Detalhes, a figura e o teste reduzido estão em [`repro/sige-2026/README.md`](repro/sige-2026/README.md).

## Testes

```bash
uv run pytest                # suíte padrão, sem os testes lentos
uv run pytest -m slow -q     # testes lentos
uv run ruff check .
uv run ruff format .
```

## Histórico editado

O histórico do Git foi editado antes da publicação para retirar material reservado. Ver [`HISTORICO-EDITADO.md`](HISTORICO-EDITADO.md).

## Licença

O código é distribuído sob a licença MIT. O texto está em [`LICENSE`](LICENSE).

Os dados das rodadas, no repositório `haltsim-data`, usam a licença CC BY 4.0.

## Como citar

Software (versão da dissertação):

> NUNES, Artur Ligieri. **HaltSim**: ambiente sintético de avaliação de critérios de parada em campanhas de simulação estocástica. Versão dissertacao-2027. [*S. l.*]: Zenodo, 2026. *Software*. DOI: [10.5281/zenodo.24667442](https://doi.org/10.5281/zenodo.24667442).

Dados das rodadas:

> NUNES, Artur Ligieri. **haltsim-data**: dados das rodadas de avaliação do HaltSim. Versão 1.0. [*S. l.*]: Zenodo, 2026. Conjunto de dados. DOI: [10.5281/zenodo.24667448](https://doi.org/10.5281/zenodo.24667448).

Dissertação:

> NUNES, Artur Ligieri. **Critérios de parada em campanhas de simulação estocástica**: uma metodologia experimental para avaliação e seleção condicional. Dissertação (Mestrado em Engenharia Eletrônica e Computação) – Instituto Tecnológico de Aeronáutica, São José dos Campos, 2027.

O DOI 10.5281/zenodo.24667441 aponta sempre para a versão mais recente do software; o DOI 10.5281/zenodo.24667447, para a versão mais recente dos dados.
