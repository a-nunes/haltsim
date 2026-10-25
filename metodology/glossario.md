# Glossário da linguagem ubíqua

- **Data:** 25/10/2026.
- **Status:** termos A1–A10 aprovados pelo autor em 25/10/2026. Não reabrir sem pedido do autor.
- **Papel:** fonte única dos termos de `metodology/`, da [metodologia v0.3](../docs/metodologia-experimental-v0.3.md), do `README.md` e de `docs/next-steps/`. A dissertação deve usar os mesmos termos.
- **Origem:** pedido do autor de 23/10/2026 ([plano até a v1](../docs/next-steps/2026-10-19-plano-ate-v1.md), item "Linguagem ubíqua") e auditoria de termos de 23/10/2026 (fora do Git).
- **Emenda:** a troca de termos nos arquivos congelados é a emenda de 25/10/2026 (v0.3, §12.4; [A3 da campanha principal](cenario-01-combustivel/a3-campanha-principal.md), U27). Ela não muda regra, parâmetro, configuração ou resultado.

Regras de uso:

1. Use um termo para cada conceito. A §1 dá o termo único.
2. Troque um termo só quando o sentido da frase for o do conceito.
3. Não mude identificadores de código, chaves de JSON, subcomandos nem nomes de arquivo (§2).
4. Para ler registros históricos, use a tabela da §3. Não edite esses registros.
5. Os sentidos da §4 são permitidos. Eles não mudam o texto agora.

## 1. Termos únicos

### A1 — execução

- **Definição:** uma avaliação do modelo do cenário, com uma entrada e uma seed. É a unidade amostral e a unidade de custo.
- **Sai:** "chamada(s)" ao cenário; "amostra(s)" e "observação(ões)" quando contam execuções ("165.676 amostras", "8.192 observações"); "replicação" como unidade amostral (ver A8).
- **Escopo:** o custo conta todas as execuções do cenário, inclusive as auxiliares. Exemplo: as 3 execuções preliminares do C04 entram no custo e não entram na média.
- **Escopo:** o campo do A1 "Estrutura das observações" passa a "Estrutura das execuções".
- **Não muda:** `scenario_calls` (`cost_unit` do manifesto), `sample_count`, `--sample-count`, `sample_id`, `samples_used`, `observations.csv`, `receive(observations)`.

### A2 — par campanha–método

- **Definição:** uma campanha percorrida por um método. Exemplo: 400 campanhas × 12 métodos = 4.800 pares campanha–método.
- **Sai:** "execuções" nesse sentido ("4.800 execuções").
- **Escopo:** os registros históricos dos pilotos usam "execuções" nesse sentido. Leia pela §3.

### A3 — rodada

- **Definição:** a rodada inteira de um experimento. Um comando do protocolo grava a rodada num diretório próprio de `outputs/`, com manifesto. Exemplos: rodada do piloto v2, rodada de referência, rodada da campanha principal.
- **Ato:** para o ato, use os verbos "rodar" ou "executar".
- **Sai:** "execução" no sentido de rodada ("antes da execução", "nova execução", "execução da campanha principal", "manifesto da execução").
- **Escopo:** "pacote pré-execução" fica. É nome próprio do pacote (v0.3, §10.3).
- **Não muda:** `--run-dir`, "study run", `execution_complete`, `status` do manifesto.

### A4 — critério estatístico e comparador

- **Critério estatístico:** todo método que para por intervalo de confiança: C01–C08, Naive FWCI e Confirmed FWCI. O C02 continua critério estatístico. Ele só fica fora da campanha principal (`incompativel_com_perfil`, sem rodar).
- **Comparador:** o AsaPy-inspired (comparador da prática atual) e o orçamento fixo (comparador de custo).
- **Sai:** "comparador" para Naive e Confirmed. Para o conjunto orçamento fixo, Naive, Confirmed e AsaPy-inspired, use "quatro métodos locais", não "quatro comparadores".
- **Não muda:** os papéis do código (`candidate`, `diagnostic_baseline`, `fixed_budget_baseline`).

### A5 — estágio inicial

- **Definição:** a primeira amostra que C03 a C08 coletam antes da regra sequencial ou do dimensionamento. No cenário 01: C03 com 50 execuções; C04 com mínimo de 50, depois de 3 preliminares; C05 e C06 com 51; C07 e C08 com 10 grupos de 5.
- **Sai:** "piloto" nesse sentido ("piloto 51", "piloto de 10 grupos", "teste do piloto do C07").
- **Escopo:** "piloto" fica só para a fase piloto da Etapa 4: piloto nominal de 30/08/2026, pilotos v1 e v2.
- **Não muda:** `pilot_size`, `pilot_groups`, `--pilot-size`, `--pilot-groups`, `run_pilot.py`, `docs/decisions/2026-10-21-teste-do-piloto-do-c07.md`, `outputs/teste-c07-piloto-20261021/`.

### A6 — atende com tolerância e adequado, com ressalva de tolerância

- **Atende com tolerância:** resultado de um requisito pela regra de três resultados: `L ≥ t` e `U < m`.
- **Adequado, com ressalva de tolerância:** estado A5 `adequado_sob_condicoes_avaliadas` com a ressalva automática "exatidão entre 93% e 95%, abaixo do nível nominal". Não é um quinto estado A5.
- **Sai:** "adequado com tolerância".

### A7 — tolerância e termos vizinhos

- **Tolerância `t`:** a menor taxa de exatidão aceita na regra de três resultados (`t = 93%`). Use "tolerância" só neste sentido.
- **Margem de 2 pontos:** a distância `m − t` entre a meta e a tolerância.
- **Fator `(1 + ε)` da régua do S2:** o fator da régua `h ≤ d · (1 + ε)`. Na direção inversa, o fator é `1 / (1 − ε)`.
- **Tolerância numérica:** `rtol` e `atol` da comparação de repetição (U09).
- **Sai:** "tolerância" nos outros sentidos. Para o alvo de precisão, use "semi-largura relativa alvo" (`ε = 0,02`), "semi-largura alvo `d`" ou "largura total relativa" (C01, 0,04).
- **Não muda:** `fwci_tolerance_reached` (aqui "tolerance" é a semi-largura relativa alvo), `requirements.*.tolerance` (no S1 e no S2, igual ao `target`: limiar único), `rtol`, `atol`. Os nomes de arquivo `2026-10-19-regra-exatidao-tolerancia.md`, `2026-10-19-regua-s2-tolerancia.md` e `2026-10-19-atende-com-tolerancia-no-a5.md` ficam.

### A8 — replicação

- **Definição:** repetir campanhas com seeds independentes (alegação 1 da dissertação).
- **Sai:** "replicação" como unidade amostral. Nesse sentido, use "execução".
- **Escopo:** na literatura, "replication" pode ter os dois sentidos. Ao citar, diga qual.

### A9 — precisão absoluta

- **Definição:** a regra `h ≤ d`, com `d` fixado antes da rodada (C03–C08). O par é a precisão relativa, `h ≤ ε · x̄` (C01, Naive e Confirmed).
- **Sai:** "precisão fixa", "regra fixa", "critério fixo". Use "regra de precisão absoluta".
- **Escopo:** "régua fixa" e "régua elástica" ficam. Elas são propriedades da régua de julgamento, não nomes de regra de parada.
- **Não muda:** `family: absolute` na configuração.

### A10 — parada operacional

- **Definição:** modo de avaliação em que a coleta para de fato quando o critério atinge estado terminal. Mede custo realizado. O outro modo é o replay (v0.3, §4.4).
- **Sai:** "online" como nome do modo ("modo online", "execução online", "parada online", "caminho online").
- **Não muda:** `evaluation_mode: operational_stop`, o subcomando `run-online-campaign`, `online_cli.py`, `tests/test_online_cli.py`, `examples/online_extension.py`, `outputs/online_demo/`, os arquivos `2026-10-07-online-confirmed-asapy.md` e `2026-10-19-repro-sobre-via-online.md`, e a âncora `#campanha-online-independente` do `README.md`.
- **Escopo:** na literatura, a parada operacional aparece como *live* ou *online* (v0.3, §4.4). Essa menção fica.

## 2. Identificadores que não mudam

Código, chaves de JSON e CSV, subcomandos, caminhos e nomes de arquivo ficam como estão. A troca vale só para a prosa. Casos visíveis ao usuário:

| Identificador | Leitura em prosa |
|---|---|
| `scenario_calls`, "N scenario calls" | execuções do cenário |
| `sample_count`, `--sample-count`, "Samples per plan" | execuções do plano |
| `--run-dir`, "study run", "Run" no rascunho gerado do A4 | rodada |
| "733 runs" no `reason` do C02 em `a3-campanha-principal-config.json` | 733 execuções |
| `pilot_size`, `pilot_groups` | estágio inicial |
| `run-online-campaign`, `online_cli.py` | campanha independente em parada operacional |
| `fwci_tolerance_reached` | semi-largura relativa alvo atingida |
| `rtol`, `atol` | tolerância numérica |

O `a3-campanha-principal-config.json` não muda. O código o lê, e o hash dele está no manifesto da rodada principal.

## 3. Termo antigo → termo único

Use esta tabela para ler os registros históricos (`docs/decisions/`, `a3-contrato-evidencia.md`, `a4-resultados.md`, `a4-resultados-v2.md`, `sintese.md`, configurações dos pilotos).

| Termo antigo | Termo único | Exemplo de leitura |
|---|---|---|
| chamada(s), chamadas do cenário | execução(ões) | "300 chamadas" = 300 execuções |
| N amostras, N observações (contagem) | N execuções | "165.676 amostras" = 165.676 execuções |
| replicação (unidade amostral) | execução | "replicações iid" = execuções iid |
| N execuções (campanhas × métodos) | N pares campanha–método | "4.800 execuções" = 4.800 pares campanha–método |
| execução (a rodada) | rodada | "antes da execução" = antes da rodada |
| comparador (Naive, Confirmed) | critério estatístico | "comparadores locais do mesmo objetivo" = critérios estatísticos locais |
| quatro comparadores (Fixed, Naive, Confirmed, AsaPy) | quatro métodos locais | — |
| piloto (de C03 a C08) | estágio inicial | "piloto 51" = estágio inicial de 51 |
| adequado com tolerância | adequado, com ressalva de tolerância | — |
| tolerância de 2 pontos | margem de 2 pontos | — |
| tolerância `(1 + ε)` | fator `(1 + ε)` da régua do S2 | — |
| tolerâncias, tolerâncias de repetição (`rtol`, `atol`) | tolerâncias numéricas | — |
| tolerância relativa 0,02; tolerância vezes magnitude | semi-largura relativa alvo | C02: `epsilon = 0,02` |
| tolerância absoluta `d` | semi-largura alvo `d` (precisão absoluta) | C03–C08 |
| precisão fixa, regra fixa, critério fixo | precisão absoluta, regra de precisão absoluta | — |
| online, modo online, execução online, parada online | parada operacional | "Ports online" = ports para parada operacional |
| S2 precisão | S2 incerteza declarada | Troca feita pela v0.3 (§5.3) |

## 4. Sentidos permitidos

Estes sentidos ficam no texto atual. Em texto novo, prefira o termo da coluna "Preferir".

| Termo | Sentido permitido | Preferir em texto novo |
|---|---|---|
| execução | Ato de executar ou camada de software ("tempo de execução", "execução em batches", "adaptador de execução") | O verbo "rodar" ou "executar" |
| execução | *Run* da literatura (por exemplo, "execuções completas" de Prechelt) | "run", com nota de literatura |
| amostra | Ponto do plano amostral, antes de rodar (`sample_id`, "fontes de amostras", "sem gerar amostras") | "ponto do plano" |
| amostra | Termo estatístico ("amostra finita", "variância amostral") | — |
| observação | Valor recebido por um procedimento no código (`observations.csv`, `receive(observations)`) | — |
| comparador | Sentido genérico no modelo do A2 ("Comparador necessário") e na v0.3 §9 ("usada como comparador") | Nome do papel ou "baseline" |
| replicação | Na literatura, os dois sentidos | Diga qual sentido |
| tolerância | "Tolerância fixa" da literatura de seleção (eckman2021fixed) | — |
| meta | Meta `m` (95%); "meta de precisão"; meta da referência (0,1% a 99%); meta de qualidade do A1; coluna "Meta" | Meta `m` só para a taxa; "semi-largura alvo `d`"; "semi-largura relativa alvo da referência" |
| nominal | Condição nominal; nível nominal (95%); configuração nominal; "abaixo do nominal" | Sempre "condição nominal" ou "nível nominal" |
| rodada | Etapa de coleta de um procedimento multietápico ("rodadas de coleta") | "etapa de coleta" |
| bloco | 25 execuções com o mesmo fator do dia (condição dependência) | "bloco" só neste sentido; "lote" para o resto |
| referência | "Referência de custo", "referência comparativa" (orçamento fixo) | "baseline de custo" ou "comparador de custo" |
| regra fixa | Regra determinística no código ("Regra fixa no código") | "regra determinística" |
| estado, status | Estado terminal; estado A5; estado da rodada no manifesto; estado da árvore Git | Sempre qualificar |
| falha | Falha técnica (T); falha no requisito; estado `failed` | Sempre qualificar |
| condição | Condição da campanha; condição nominal ou adversa; condições de validade do replay; condição terminal | Qualificar as duas primeiras |
| precisão | Precisão absoluta ou relativa; precisão Monte Carlo (U13); precisão do VIM | Nunca "precisão" sozinha |
| candidato | Papel `candidate`; candidato elegível ao A5 (inclui o AsaPy-inspired) | "candidato elegível" quando o AsaPy-inspired entra |
| lote | Lote da campanha; lote interno de um procedimento (C05) | "estágio" ou "etapa de coleta" para o lote interno |
| batch | Lote da campanha (`batch_size`, "Batch e checkpoints" do U07) | "lote" |
| cap | Teto `n_max` | "teto" |
| Fixed, Fixed budget, fixed300 | Orçamento fixo | "orçamento fixo" |
| fator do dia | Mecanismo da condição dependência (`day_factor`) | "dependência" para a condição |
| regra de três resultados | Nome fixo, embora a regra tenha quatro resultados; o número de campanhas evita o inconclusivo | — |
| Fase 4A/4B, Etapa 4A/4B | Subfases da Etapa 4 | "Etapa 4, fase piloto" e "Etapa 4, fase campanha principal" |
| semente | Seed | "seed" |
| stream | Fluxo de números aleatórios | "fluxo" em prosa; `stream` no código |
| meia-largura, half-width | Semi-largura | "semi-largura" |
| ponto de decisão | Checkpoint | "checkpoint" |
| linha de base | Baseline | "baseline" |
| Naive, Confirmed | Naive FWCI, Confirmed FWCI | Nome completo na primeira vez, curto depois |

## 5. Lacunas

- **Largura fixa.** A v0.3 diz "critérios de largura fixa" (§5.3) e "regra de largura fixa" (§5.3, §12.4). O termo vem da literatura (*fixed-width*). Ele não está na lista do A9. Fica até decisão do autor.
- **Dissertação.** O quadro do A1 no Cap. 4 ainda usa "Estrutura das observações" e "replicação independente". A v0.3 e o A1 já usam "execução".
