# Pacote pré-execução da campanha principal: cenário 01

- **Status:** congelado no Gate 3 em 20/10/2026, com aprovação explícita do autor.
- **Base:** [metodologia v0.3](../../docs/metodologia-experimental-v0.3.md), §10.2 e §10.3; [A3 da campanha principal](a3-campanha-principal.md), U21–U23 e U25.
- **Regra:** uma pessoa executa a campanha só com este arquivo e o repositório no commit congelado. Ela não precisa de LLM nem de conhecimento tácito.

## 1. Identificação

| Item | Valor |
|---|---|
| Metodologia | v0.3 (`docs/metodologia-experimental-v0.3.md`) |
| Artefatos | [A1](a1-perfil-campanha.md), [A2](a2-candidatos.md), [A3](a3-campanha-principal.md) |
| Configuração | [`a3-campanha-principal-config.json`](a3-campanha-principal-config.json) |
| Versão do protocolo | `cenario01-principal-v1` (campo `protocol_version` da configuração) |
| Commit congelado | O commit da tag `a3-campanha-principal-congelado` (`git rev-parse a3-campanha-principal-congelado`) |
| Tag | `a3-campanha-principal-congelado` |

## 2. Instalação

Requisitos: Linux, Python 3.12 e `uv`.

1. Clone o repositório e faça checkout da tag congelada.
2. Instale as dependências exatamente pelo lockfile:

   ```bash
   uv sync --frozen --all-groups
   ```

3. Confira que a árvore está limpa: `git status --porcelain` não imprime nada.

## 3. Verificação e smoke

1. Rode a suíte e o lint:

   ```bash
   uv run pytest
   uv run ruff check .
   ```

2. Rode o smoke de 2 campanhas por condição, com a configuração reduzida de teste:

   ```bash
   uv run sandbox-aero study-campaign --config tests/fixtures/study-config-reduced.json --output-dir outputs/smoke-pre-execucao-<data>
   ```

   O smoke usa valores de `r` fictícios. Ele confere só a execução, não os resultados.

## 4. Execução

1. Rode as três condições num só comando. O executor roda as condições em sequência:

   ```bash
   uv run sandbox-aero study-campaign --config methodology/fuel-route/a3-campanha-principal-config.json --output-dir outputs/campanha-principal-<data>
   ```

2. Se a rodada parar, retome com a mesma pasta. O executor recusa código diferente e refaz a campanha parcial:

   ```bash
   uv run sandbox-aero study-resume --run-dir outputs/campanha-principal-<data>
   ```

3. Avalie as 2.540 campanhas:

   ```bash
   uv run sandbox-aero study-evaluate --run-dir outputs/campanha-principal-<data> --output-dir outputs/campanha-principal-<data>-avaliacao
   ```

Não rode duas condições em processos separados na mesma pasta: o manifesto da rodada é único.

## 5. Recursos estimados

Estimativa pelo smoke de 20 campanhas de 20/10/2026 (`outputs/smoke-20261020/`), multiplicada por 127:

| Condição | Duração |
|---|---|
| Nominal | cerca de 36 min |
| Cauda pesada | cerca de 2,1 h |
| Dependência | cerca de 44 min |
| Total, em sequência | cerca de 3,4 h |

- **CPU:** 1 núcleo (processo único).
- **RAM:** menos de 1 GB. Medidas: piloto v2 com 170 MiB; caso simples com 132 MB; referências adversas com 835 MB.
- **Disco:** cerca de 20 GB.

## 6. Seeds

Regra determinística (A3, U08): `SeedSequence(20261008, spawn_key=(3, condição, campanha, componente))`.

- Condições: 0 nominal, 1 cauda pesada, 2 dependência.
- Componentes: 0 entradas, 1 vento, 2 ruído, 3 evento da mistura, 4 fator do dia.
- O executor confere que os estados iniciais dos streams são distintos e grava o resultado em `stream_check`, no manifesto.

## 7. Schemas, fórmulas, invariantes e tolerâncias numéricas

| Item | Onde está |
|---|---|
| Schema da configuração | `src/sandbox_aero/study/config.py` (`load_study_config` valida e recusa campo inválido) |
| Registros por campanha e manifesto | `src/sandbox_aero/study/campaign_run.py` e `run_outputs.py` |
| Wilson e intervalo t | `src/sandbox_aero/study/monte_carlo_precision.py`; v0.3, §8 |
| Regras S (três resultados e limiar único) | `src/sandbox_aero/study/requirement_rules.py`; v0.3, §5.3; A3, U10 |
| Estados e ação do A5 | `src/sandbox_aero/study/adequacy.py`; A3, U20 |
| Avaliação da metodologia | `src/sandbox_aero/study/methodology_assessment.py`; A3, U29 |
| Invariantes | Pareamento: os métodos de uma campanha usam o mesmo plano e os mesmos streams (A3, U09). O manifesto grava hash da configuração, revisão, estado da árvore e hash de cada fonte do código |
| Tolerâncias numéricas de repetição | Campos exatos: entradas, ids, chaves de stream, contagens, estado. Numéricos: `rtol 1e-12`, `atol 1e-10` (A3, U09) |

## 8. Checksums (SHA-256)

| Arquivo | SHA-256 |
|---|---|
| `uv.lock` | `55c0fa50cf288765ccb61966d2e91705a3bdfba23470d0a69b5e7b49d9ac7ef4` |
| `a3-campanha-principal-config.json` | `a6a166ae202f7c5552f75bd67fd92a575d1af8d687be8f67c5f282e7516600b0` |
| `a1-perfil-campanha.md` | `48bade68be0f515ad5dd34d8cdce20f8346c7d3c343857fa89141457759a6678` |
| `a2-candidatos.md` | `d97d9a9b0eb6459cb9deb7ea7fcd6e3a2fde66f39c1a3cc435fecce43dfb99b6` |
| `a3-campanha-principal.md` | `f308dc83ad0126a827d6e7891540bce8b63f6a9b2866474546da8e1e6dcd84ef` |
| `docs/metodologia-experimental-v0.3.md` | `6b332f65a6cf74d65b6923eb7401dfe86a57f6a73bd1c8258407d75081c0e4c5` |
| Referência nominal: `outputs/reference-nominal-20261008-extension-01/summary.json` | `3555f894c667123b003f8e1cfc8a0f65e9793e179dda749d4266c40e3f148d82` |
| Referência cauda pesada: `outputs/referencias-adversas-20261020/run/heavy_tail/final/summary.json` | `aabe1b0654a59885c28fb955f68843afef841dff43ef36991ecbb95bb9c68d3d` |
| Referência dependência: `outputs/referencias-adversas-20261020/run/dependence/extension-02/summary.json` | `37878111d51959072d7b1c62ebb859eba0a6831a155446690a9b968ee7951905` |

**Emenda de 25/10/2026 (linguagem ubíqua).** A1, A2, A3 e v0.3 mudaram só nos termos ([glossário](../glossario.md); A3, U27; v0.3, §12.4). Regras, parâmetros, configuração e resultados não mudaram. A tabela acima traz os hashes novos. Para conferir a tag `a3-campanha-principal-congelado`, use os hashes antigos:

| Arquivo | SHA-256 antigo (Gate 3, 20/10/2026) | SHA-256 novo (25/10/2026) |
|---|---|---|
| `a1-perfil-campanha.md` | `5b933edf4804332804914d53cbbf587ec4ab622e36a5bfc957700d113c9aaa38` | `48bade68be0f515ad5dd34d8cdce20f8346c7d3c343857fa89141457759a6678` |
| `a2-candidatos.md` | `f166633931a4f0353b338eebe194c0e6736dc84801a4436ed63e68cb2a3af0d6` | `d97d9a9b0eb6459cb9deb7ea7fcd6e3a2fde66f39c1a3cc435fecce43dfb99b6` |
| `a3-campanha-principal.md` | `585ceb2c61e265e221f8aabced3cf1234831f974ab06a31458cf962b13358495` | `f308dc83ad0126a827d6e7891540bce8b63f6a9b2866474546da8e1e6dcd84ef` |
| `docs/metodologia-experimental-v0.3.md` | `26125be88a72d0c2b0f45ac12b851d4cc74219bb6b64479f5c9e0effd0f8a6b4` | `328a4be38f61bb728b3e396e503d5e6b4da4c3ef9ccaac220cbd1d51fc4ee358` |

**Emenda de 30/10/2026 (nomes de pastas).** A pasta `metodology/` virou `methodology/`, e `cenario-01-combustivel/` virou `fuel-route/` ([decisão](../../docs/decisions/2026-10-30-nomes-das-pastas-de-metodologia.md)). Só o texto dos caminhos mudou. A1, A2, A3 e a config mantêm o hash. A v0.3 mudou de `328a4be38f61…` para `6b332f65a6cf…`, porque cita esses caminhos.

Os arquivos das referências ficam em `outputs/`, fora do Git. Para refazê-los, rode `study-reference` com a configuração e confira o hash.

## 9. Limites

- A estimativa de duração vem de 20 campanhas e pode variar com a carga da máquina.
- O pacote pós-resultados (v0.3, §10.3) é montado depois da rodada e referencia este arquivo pelo commit congelado.
