# Glossário da linguagem ubíqua

- **Data:** 25/10/2026. Revisão de 09/11/2026: termos da dissertação.
- **Status:** termos A1–A10 aprovados pelo autor em 25/10/2026. Termos B1–B11 e ajustes de A1–A10 aprovados pelo autor em 09/11/2026. Não reabrir sem pedido do autor.
- **Papel:** fonte única dos termos de `methodology/`, da [metodologia v1.0](../docs/metodologia-experimental-v1.0.md), do `README.md` e de `docs/next-steps/`. A dissertação e este repositório usam os mesmos termos.
- **Revisão de 09/11/2026:** a revisão da dissertação trocou vários termos da v0.3 (decisões X-01, X-04 e X-10 do mapa de revisão de 05/11/2026). Este glossário adota esses termos ([decisão](../docs/decisions/2026-11-09-metodologia-alinhada-a-dissertacao.md)). Os termos da v0.3 que saíram estão na §3.
- **Origem:** pedido do autor de 23/10/2026 ([plano até a v1](../docs/next-steps/2026-10-19-plano-ate-v1.md), item "Linguagem ubíqua") e auditoria de termos de 23/10/2026 (fora do Git).
- **Emenda:** a troca de termos nos arquivos congelados é a emenda de 25/10/2026 (v0.3, §12.4; [A3 da campanha principal](fuel-route/a3-campanha-principal.md), U27). Ela não muda regra, parâmetro, configuração ou resultado.

Regras de uso:

1. Use um termo para cada conceito. A §1 dá o termo único.
2. Troque um termo só quando o sentido da frase for o do conceito.
3. Não mude identificadores de código, chaves de JSON, subcomandos nem nomes de arquivo (§2).
4. Para ler registros históricos, use a tabela da §3. Não edite esses registros.
5. Os sentidos da §4 são permitidos. Eles não mudam o texto agora.

## 1. Termos únicos

### A1 — execução

- **Definição:** uma avaliação do modelo do cenário, com uma entrada e uma semente. É a unidade amostral e a unidade de custo.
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
- **Comparador:** a regra da AsaPy (`asapy_basic_stop`), no papel de comparador de diagnóstico, que representa a prática atual; e o Fixed (orçamento fixo), no papel de referência de orçamento fixo, base de comparação do custo. Nas rodadas finais, os dois ficam fora da declaração de adequação.
- **AsaPy-i:** a variante inspirada na AsaPy (`asapy_relative_change`). Foi o comparador da prática atual até a campanha principal de 20/10/2026 e fica só para a reprodução do estudo de origem.
- **Sai:** "comparador" para Naive e Confirmed; "baseline" em prosa; "AsaPy-inspired" e "heurística de estabilização" (use AsaPy-i). Para o conjunto orçamento fixo, Naive, Confirmed e AsaPy-i, use "quatro métodos locais", não "quatro comparadores".
- **Não muda:** os papéis do código (`candidate`, `diagnostic_baseline`, `fixed_budget_baseline`).

### A5 — estágio inicial

- **Definição:** a primeira amostra que C03 a C08 coletam antes da regra sequencial ou do dimensionamento. No combustível: C03 com 50 execuções; C04 com mínimo de 50, depois de 3 preliminares; C05 e C06 com 51; C07 e C08 com 10 grupos de 5.
- **Sai:** "piloto" nesse sentido ("piloto 51", "piloto de 10 grupos", "teste do piloto do C07").
- **Escopo:** "piloto" fica só para a fase piloto da Etapa 4: piloto nominal de 30/08/2026, pilotos v1 e v2.
- **Não muda:** `pilot_size`, `pilot_groups`, `--pilot-size`, `--pilot-groups`, `run_pilot.py`, `docs/decisions/2026-10-21-teste-do-piloto-do-c07.md`, `outputs/teste-c07-piloto-20261021/`.

### A6 — atende com tolerância e adequado, com ressalva de tolerância

- **Atende com tolerância:** resultado de um requisito pela regra de julgamento com meta e tolerância: `L ≥ t` e `U < m`.
- **Adequado, com ressalva de tolerância:** estado da declaração `adequado_sob_condicoes_avaliadas` com a ressalva automática "exatidão entre 93% e 95%, abaixo do nível nominal". Não é um quinto estado da declaração.
- **Sai:** "adequado com tolerância".

### A7 — tolerância e termos vizinhos

- **Tolerância `t`:** a menor taxa de exatidão aceita na regra de julgamento com meta e tolerância (`t = 93%`). Use "tolerância" só neste sentido.
- **Margem de 2 pontos:** a distância `m − t` entre a meta e a tolerância.
- **Fator `(1 + ε)` do limite de aceitação:** o fator do limite de aceitação da incerteza declarada, `h ≤ d · (1 + ε)`. Na direção inversa, o fator é `1 / (1 − ε)`.
- **Tolerância numérica:** `rtol` e `atol` da comparação de repetição (U09).
- **Sai:** "tolerância" nos outros sentidos. Para o alvo de precisão, use "semi-largura relativa alvo" (`ε = 0,02`), "semi-largura alvo `d`" ou "largura total relativa" (C01, 0,04).
- **Não muda:** `fwci_tolerance_reached` (aqui "tolerance" é a semi-largura relativa alvo), `requirements.*.tolerance` (na taxa de conclusão e na incerteza declarada, igual ao `target`: limiar único), `rtol`, `atol`. Os nomes de arquivo `2026-10-19-regra-exatidao-tolerancia.md`, `2026-10-19-regua-s2-tolerancia.md` e `2026-10-19-atende-com-tolerancia-no-a5.md` ficam.

### A8 — replicação

- **Definição:** repetir campanhas com sementes independentes (alegação 1 da dissertação).
- **Sai:** "replicação" como unidade amostral. Nesse sentido, use "execução".
- **Escopo:** na literatura, "replication" pode ter os dois sentidos. Ao citar, diga qual.

### A9 — precisão absoluta

- **Definição:** a regra `h ≤ d`, com `d` fixado antes da rodada (C03–C08). O par é a precisão relativa, `h ≤ ε · x̄` (C01, Naive e Confirmed).
- **Sai:** "precisão fixa", "regra fixa", "critério fixo". Use "regra de precisão absoluta".
- **Escopo:** o limiar da regra é o **limiar de parada absoluto** (`h ≤ d`) ou o **limiar de parada relativo** (`h ≤ ε · x̄`) (B2). "Régua fixa" e "régua elástica" saem (§3). C03 a C08 são "procedimentos de intervalo de largura fixa", como na literatura (*fixed-width*).
- **Não muda:** `family: absolute` na configuração.

### A10 — parada operacional

- **Definição:** modo de avaliação em que a coleta para de fato quando o critério atinge estado terminal. Mede custo realizado. O outro modo é o replay (v1.0, §9).
- **Sai:** "online" como nome do modo ("modo online", "execução online", "parada online", "caminho online").
- **Não muda:** `evaluation_mode: operational_stop`, o subcomando `run-online-campaign`, `online_cli.py`, `tests/test_online_cli.py`, `examples/online_extension.py`, `outputs/online_demo/`, os arquivos `2026-10-07-online-confirmed-asapy.md` e `2026-10-19-repro-sobre-via-online.md`, e a âncora `#campanha-online-independente` do `README.md`.
- **Escopo:** na literatura, a parada operacional aparece como *live* ou *online* (v0.3, §4.4). Essa menção fica.

### B1 — limite de aceitação

- **Definição:** o limite que a semi-largura do intervalo final precisa respeitar no evento da incerteza declarada: `h ≤ d · (1 + ε)`. É o mesmo para todos os critérios (v1.0, §5.4).
- **Sai:** "régua do S2", "régua única do S2", "régua" nesse sentido.
- **Escopo:** não use "critério de aceitação", porque "critério" já é o critério de parada.

### B2 — limiar de parada

- **Definição:** o valor que a regra terminal de um critério compara para decidir a parada. **Absoluto:** `h ≤ d` (C03 a C08). **Relativo:** `h ≤ ε · x̄` (C01, Naive e Confirmed).
- **Sai:** "régua de parada", "régua fixa", "régua elástica".
- **Escopo:** separe "limiar de parada" do limiar de 90% da taxa de conclusão e da incerteza declarada. Este é o "limiar único" da regra de julgamento.

### B3 — requisitos de adequação pelo nome

- **Termos:** **taxa de conclusão** (S1), **incerteza declarada** (S2; "taxa de incerteza declarada" quando vier com número) e **exatidão**.
- **Sai:** "S1", "S2", "S3" e "S4" no texto corrido; "requisitos S"; "requisitos substantivos".
- **Escopo:** os códigos S1 e S2 ficam em tabelas densas e entre parênteses na primeira menção. S3 e S4 só existem nos registros dos pilotos (§3).

### B4 — classes do contrato

- **Termos:** cada classe pelo nome e pela pergunta. **Verificações técnicas:** posso confiar nos dados desta rodada? **Requisitos de adequação:** o candidato atende à campanha? **Preferências:** entre os que atendem, qual é melhor? **Diagnósticos:** por que o candidato se comportou assim?
- **Sai:** "Classe T", "Classe S", "Classe P", "Classe D", "requisito técnico", "métrica P", "diagnóstico D", "falha T".

### B5 — artefatos pelo nome

- **Termos:** **perfil da campanha** (A1), **fichas dos métodos** (A2; uma ficha por método, candidato ou comparador), **contrato de evidência** (A3), **registro de resultados** (A4) e **declaração de adequação** (A5).
- **Sai:** "cartão" e "cartões"; "A1" a "A5" no texto corrido; "estado A5" (use "estado da declaração"); "escopo do A5" (use "escopo da declaração").
- **Não muda:** os nomes de arquivo (`a1-perfil-campanha.md`, `a2-candidatos.md`, `a3-rodada-final.md` etc.) e os identificadores do código (`CARD_FIELDS`, `cards_screen.py`). A tela do assistente passou a "T2 Fichas".

### B6 — regra de julgamento com meta e tolerância

- **Definição:** a regra que julga a taxa de exatidão pelo intervalo de Wilson contra a meta `m` e a tolerância `t`. Tem quatro resultados: atende, atende com tolerância, falha e inconclusivo (v1.0, §7.3).
- **Sai:** "regra de três resultados".

### B7 — ambiente sintético de avaliação

- **Definição:** o HaltSim, onde a referência `r` existe e os critérios são avaliados sob condições controladas.
- **Sai:** "bancada", "bancada em software".
- **Escopo:** no contraste com o ASA, use "ambiente sintético" e "simulador de destino".

### B8 — semente e comparador

- **Semente:** o valor que determina os termos aleatórios de uma execução ou de um fluxo.
- **Comparador:** ver A4.
- **Sai:** "seed" e "baseline" em prosa.
- **Não muda:** `seed`, `seeds`, `diagnostic_baseline`, `fixed_budget_baseline` e demais identificadores de código.

### B9 — cenários e saídas pelo nome

- **Termos:** **consumo de combustível**; **engajamento BVR**, com as saídas **erro do 1º míssil** e **tempo até o abate**; **detecção radar**.
- **Sai:** "cenário 01", "cenário 02", "cenário 03".
- **Não muda:** as pastas `fuel-route/`, `air-engagement/` e `radar-detection/`.

### B10 — núcleo e pontos de extensão

- **Núcleo:** os elementos da metodologia cuja forma não depende da família do critério avaliado (v1.0, §4).
- **Pontos de extensão**, pelo nome: **evento por campanha**, **referência**, **regra de julgamento**, **custo**, **incerteza declarada** e **geração das observações**.
- **Instância da média:** o conteúdo dos seis pontos para a média de uma resposta escalar. É a única avaliada.
- **Sai:** "ponto 1" a "ponto 6"; "núcleo e extensões" no sentido da v0.3 (itens que entram em regra × itens opcionais).

### B11 — etapas e prática atual

- **Etapas:** 1 Caracterizar a campanha; 2 Classificar os métodos; 3 Preparar o contrato; 4 Executar a avaliação (fase piloto, *Gate* 3, fase campanha principal); 5 Registrar os resultados e declarar a adequação; 6 Avaliar a aplicabilidade externa.
- **Prática atual:** "regra disponível na AsaPy" (decisão do autor de 07/11/2026, na revisão da dissertação).
- **Sai:** "Etapa 7", "sete etapas", "Congelar o contrato" como nome da Etapa 3, "Produzir A4 e avaliar A5", "AsaPy sempre" como nome da prática.
- **Escopo:** a comparação com a prática atual e a ablação são avaliação da pesquisa, não etapas de uso.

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

Use esta tabela para ler os registros históricos (`docs/decisions/`, a [metodologia v0.3](../docs/metodologia-experimental-v0.3.md), os A1–A5 congelados de cada cenário, `a3-contrato-evidencia.md`, `a4-resultados.md`, `a4-resultados-v2.md`, `sintese.md`, configurações dos pilotos).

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
| tolerância `(1 + ε)`; fator `(1 + ε)` da régua do S2 | fator `(1 + ε)` do limite de aceitação | Troca de 09/11/2026 |
| régua do S2, régua única do S2 | limite de aceitação da incerteza declarada | Troca de 09/11/2026 (B1) |
| régua de parada, régua fixa, régua elástica | limiar de parada absoluto, limiar de parada relativo | Troca de 09/11/2026 (B2) |
| régua do erro, régua do U29 | regra de contagem dos erros | O U29 saiu da metodologia |
| S1, S2 (texto corrido) | taxa de conclusão, incerteza declarada | Troca de 09/11/2026 (B3) |
| S3, S4 | exatidão (S3 e S4 fundidos em 19/10/2026) | Só nos registros dos pilotos |
| Classe T, S, P, D; requisitos T e S; métricas P; diagnósticos D | verificações técnicas, requisitos de adequação, preferências, diagnósticos | Troca de 09/11/2026 (B4) |
| cartão, cartões de candidatos e baselines | ficha, fichas dos métodos | Troca de 09/11/2026 (B5) |
| estado A5, escopo do A5 | estado da declaração, escopo da declaração | Troca de 09/11/2026 (B5) |
| regra de três resultados | regra de julgamento com meta e tolerância | Troca de 09/11/2026 (B6) |
| bancada, bancada em software | ambiente sintético de avaliação | Troca de 09/11/2026 (B7) |
| seed, baseline (prosa) | semente, comparador | Troca de 09/11/2026 (B8) |
| cenário 01, 02, 03 | consumo de combustível, engajamento BVR, detecção radar | Troca de 09/11/2026 (B9) |
| AsaPy-inspired, heurística de estabilização | AsaPy-i | Troca de 09/11/2026 (A4) |
| Etapa 7 | avaliação da própria metodologia (avaliação da pesquisa) | Saiu da metodologia (D1 do enxugamento) |
| Etapa 3 "Congelar o contrato" | Etapa 3 "Preparar o contrato"; o *Gate* 3 congela depois do piloto | Troca de 09/11/2026 (B11) |
| núcleo e extensões (v0.3, §5.3) | núcleo e pontos de extensão (sentido novo) | Troca de 09/11/2026 (B10) |
| metodologia v0.3 (como nome da metodologia) | a metodologia | Na dissertação, sem número de versão |

## 4. Sentidos permitidos

Estes sentidos ficam no texto atual. Em texto novo, prefira o termo da coluna "Preferir".

| Termo | Sentido permitido | Preferir em texto novo |
|---|---|---|
| execução | Ato de executar ou camada de software ("tempo de execução", "execução em batches", "adaptador de execução") | O verbo "rodar" ou "executar" |
| execução | *Run* da literatura (por exemplo, "execuções completas" de Prechelt) | "run", com nota de literatura |
| amostra | Ponto do plano amostral, antes de rodar (`sample_id`, "fontes de amostras", "sem gerar amostras") | "ponto do plano" |
| amostra | Termo estatístico ("amostra finita", "variância amostral") | — |
| observação | Valor recebido por um procedimento no código (`observations.csv`, `receive(observations)`) | — |
| comparador | Sentido genérico no modelo do A2 ("Comparador necessário") e na v0.3 §9 ("usada como comparador") | Nome do papel |
| replicação | Na literatura, os dois sentidos | Diga qual sentido |
| tolerância | "Tolerância fixa" da literatura de seleção (eckman2021fixed) | — |
| meta | Meta `m` (95%); "meta de precisão"; meta da referência (0,1% a 99%); meta de qualidade do A1; coluna "Meta" | Meta `m` só para a taxa; "semi-largura alvo `d`"; "semi-largura relativa alvo da referência" |
| nominal | Condição nominal; nível nominal (95%); configuração nominal; "abaixo do nominal" | Sempre "condição nominal" ou "nível nominal" |
| rodada | Etapa de coleta de um procedimento multietápico ("rodadas de coleta") | "etapa de coleta" |
| bloco | 25 execuções com o mesmo fator do dia (condição dependência) | "bloco" só neste sentido; "lote" para o resto |
| referência | "Referência de custo", "referência comparativa" (orçamento fixo); papel "referência de orçamento fixo" | "base de comparação do custo" |
| regra fixa | Regra determinística no código ("Regra fixa no código") | "regra determinística" |
| estado, status | Estado terminal; estado da declaração; estado da rodada no manifesto; estado da árvore Git | Sempre qualificar |
| falha | Falha técnica; falha no requisito; estado `failed` | Sempre qualificar |
| condição | Condição da campanha; condição nominal ou adversa; condições de validade do replay; condição terminal | Qualificar as duas primeiras |
| precisão | Precisão absoluta ou relativa; precisão Monte Carlo (U13); precisão do VIM | Nunca "precisão" sozinha |
| candidato | Papel `candidate`; candidato elegível à declaração | "candidato elegível" |
| lote | Lote da campanha; lote interno de um procedimento (C05) | "estágio" ou "etapa de coleta" para o lote interno |
| batch | Lote da campanha (`batch_size`, "Batch e checkpoints" do U07) | "lote" |
| cap | Teto `n_max` | "teto" |
| Fixed, Fixed budget, fixed300 | Orçamento fixo | "orçamento fixo" |
| fator do dia | Mecanismo da condição dependência (`day_factor`) | "dependência" para a condição |
| Fase 4A/4B, Etapa 4A/4B | Subfases da Etapa 4 | "Etapa 4, fase piloto" e "Etapa 4, fase campanha principal" |
| stream | Fluxo de números aleatórios | "fluxo" em prosa; `stream` no código |
| meia-largura, half-width | Semi-largura | "semi-largura" |
| ponto de decisão | Checkpoint | "checkpoint" |
| linha de base, baseline | Comparador | "comparador" |
| Naive, Confirmed | Naive FWCI, Confirmed FWCI | Nome completo na primeira vez, curto depois |

## 5. Lacunas

- ~~**Largura fixa.**~~ Resolvida em 09/11/2026: C03 a C08 são "procedimentos de intervalo de largura fixa", como na literatura e no Cap. 4 da dissertação; o limiar deles é o limiar de parada absoluto (A9 e B2).
- ~~**Dissertação.**~~ Resolvida: o Cap. 4 usa "execução" e "unidade amostral", e o campo "Estrutura das observações" saiu do perfil.
- ~~**Código.**~~ Resolvida em 09/11/2026: o esquema dos formulários, o assistente e o teste `tests/study/test_protocol_schema.py` seguem estes termos. O teste agora proíbe "seed", "cartão", "régua", "bancada", "AsaPy-inspired" e "três resultados" nos rótulos e nas ajudas.
