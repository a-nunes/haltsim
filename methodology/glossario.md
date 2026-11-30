# Glossário do HaltSim

Este glossário define os termos que o HaltSim usa na interface, na linha de comando e nos arquivos que ele grava. Os termos são os da dissertação e da [metodologia v1.0](../docs/metodologia-experimental-v1.0.md).

Cada termo tem um nome, uma definição curta e, quando existe, o identificador no código ou na configuração JSON. Os identificadores ficam em inglês e não mudam. As chaves de configuração são escritas como caminhos: `requirements.accuracy.target` é a chave `target` dentro de `accuracy`, dentro de `requirements`.

## 1. Grandezas da campanha

| Termo | Definição | No código ou na configuração |
|---|---|---|
| Execução | Uma avaliação do modelo do cenário com uma entrada e uma semente, que devolve uma resposta escalar. É a unidade amostral e a unidade de custo. | Custo em `scenario_calls`; contagem em `sample_count` |
| Campanha | Uma sequência de execuções independentes, acumuladas em pedidos, até o critério parar ou até o teto. É a unidade experimental. | `campaign_id`; pasta `campaigns/<id>/` da rodada |
| Número de campanhas (`N`) | Quantas campanhas de cada método rodam em cada condição. | `campaigns.count` |
| *Checkpoint* | O ponto depois de cada pedido em que o critério decide, só com as execuções acumuladas, se continua ou para. | — |
| Lote (`b`) | O número de execuções que as regras de limiar relativo e a regra da AsaPy pedem a cada *checkpoint*. | `batch_size` |
| Grupo (`k`) | O número de execuções que os critérios em grupos (C05 a C08) pedem de uma vez. | `group_size` |
| Estágio inicial | A primeira amostra que C03 a C08 coletam antes da regra sequencial ou do dimensionamento. | `pilot_size`, `pilot_groups`, `minimum_initial_size` |
| Mínimo de execuções (`n_min`) | O número de execuções antes do qual o critério não pode parar. | `n_min` |
| Teto (`n_max`) | O orçamento máximo de execuções de uma campanha. | `conditions[].n_max` |
| Cenário | O modelo sintético que produz as respostas: consumo de combustível numa rota, engajamento BVR ou detecção radar. | `scenario.kind`: `route`, `engagement`, `radar` |
| Saída | A resposta escalar avaliada. O engajamento BVR tem duas: erro do 1º míssil e tempo até o abate. | `scenario.response`: `first_miss_m`, `time_to_kill_s` |
| Condição | O conjunto de fatores fixados para um grupo de campanhas: modelo, perturbações, plano de entrada, amostragem e teto. Cada condição tem a sua referência. | `conditions[].name`; `conditions[].model.kind` |
| Condição nominal | A condição sem perturbação adicional. É a única do engajamento e da detecção. | `model.kind`: `nominal` |
| Condição adversa | Uma perturbação que testa um pressuposto dos critérios. O consumo de combustível tem duas: cauda longa e dependência entre execuções. | — |
| Cauda longa | Condição adversa que testa a normalidade: um vento de proa forte em uma fração pequena dos voos. | `model.kind`: `heavy_tail` (`event_probability`, `event_wind_mean_kt`, `event_wind_standard_deviation_kt`) |
| Dependência entre execuções | Condição adversa que testa a independência: um fator do dia comum a cada bloco de execuções. | `model.kind`: `day_factor` (`day_factor_sigma`, `block_size`, `reference_block_size`) |
| Semente | O valor que determina os termos aleatórios de uma execução. A mesma entrada com a mesma semente dá a mesma resposta. | `master_seed`; ramos em `reference_plan.*_purpose` e `campaigns.purpose` |
| Pareamento | Todos os métodos de uma campanha usam a mesma sequência de entradas e sementes (números aleatórios comuns). | — |
| Rodada | A rodada inteira de um experimento, gravada numa pasta própria com manifesto. Exemplos: rodada de referência, rodada da campanha principal. | `--output-dir`, `--run-dir`; `manifest.json` |
| Replicação | Repetir uma rodada com sementes independentes. | Contratos `a3-replica-*-config.json` |
| Média final (`x̄`) | A média das execuções da campanha na parada. A ficha do método declara as exceções; o C04 exclui as três execuções preliminares. | `estimate` |
| Referência (`r`) | Uma estimativa de alta precisão da média, obtida antes da rodada numa campanha própria, uma por condição. Só existe no ambiente sintético. | `conditions[].reference.value`; plano em `reference_plan` |
| Semi-largura relativa alvo (`ε`) | A precisão pedida, como fração da referência. É uma escolha de projeto: 0,02 no combustível e na detecção, 0,05 no engajamento. | `requirements.relative_precision`; `relative_epsilon` nos métodos relativos |
| Semi-largura alvo (`d`) | A precisão pedida, em unidades da resposta: `d = ε · r`. O HaltSim calcula `d` por condição. | `absolute_half_width` (derivado, nunca escrito na configuração) |
| Intervalo final e semi-largura (`h`) | O intervalo `[x̄ − h, x̄ + h]` que o critério declara ao parar. Sem intervalo, o registro grava ausência, nunca `h = 0`. | `interval` |
| Erro e erro absoluto | O erro é `x̄ − r`; o erro absoluto é o valor absoluto do erro. | `error_vs_reference` |
| Custo | O número de execuções que a campanha usou. | `cost`; unidade `scenario_calls`; tipo em `cost_status` |
| Estado terminal | Como a campanha de um método terminou. Ver a §1.1. | `status` |

### 1.1 Estados terminais de uma campanha

| Estado | Definição |
|---|---|
| `completed` | O critério parou pela própria regra. |
| `n_max_reached` | A campanha chegou ao teto sem o critério parar. Nunca conta como sucesso: falha na taxa de conclusão, e a estimativa disponível conta na exatidão. |
| `budget_insufficient` | O critério pediu um estágio ou um grupo que não cabe no orçamento restante. |
| `source_exhausted` | A fonte de entradas acabou antes do pedido. É uma falha técnica. |
| `failed` | Uma exceção na execução. É uma falha técnica: a evidência fica preservada e a rodada para, sem nova tentativa. |

Só `completed`, `n_max_reached` e `budget_insufficient` entram nas taxas. O motivo da parada fica em `stop_reason`, com o nome que cada método dá, por exemplo `absolute_width_reached` (C03) ou `fixed_budget_consumed` (Fixed).

## 2. Requisitos e julgamento

| Termo | Definição | No código ou na configuração |
|---|---|---|
| Requisito de adequação | Uma exigência que todo candidato precisa atender. Cada requisito é uma taxa: a fração das `N` campanhas em que um evento ocorre. | `requirements` |
| Taxa de conclusão (S1) | Fração das campanhas em que o critério termina pela própria regra, sem `n_max_reached` nem `budget_insufficient`. | `requirements.S1` |
| Incerteza declarada (S2) | Fração das campanhas em que o intervalo final existe e `h ≤ d · (1 + ε)`. | `requirements.S2` |
| Limite de aceitação | O limite `d · (1 + ε)` da incerteza declarada, o mesmo para todos os critérios. O fator `(1 + ε)` evita reprovar um critério relativo exato só pelo próprio limiar de parada. | — |
| Exatidão | Fração das campanhas em que o erro absoluto da média final não passa de `d`. | `requirements.accuracy` |
| Contenção da referência | Se o intervalo final contém `r`. É um diagnóstico, não um requisito. | `diagnostics.conditional_containment` |
| Intervalo de Wilson | O intervalo bilateral de 95% que julga cada taxa, com limite inferior `L` e superior `U`. | `requirements.rate_confidence_level`; `wilson` na saída |
| Limiar único (`ℓ`) | O valor que a taxa de conclusão e a incerteza declarada precisam alcançar (90%). Atende se `L ≥ ℓ`, falha se `U < ℓ`, inconclusivo nos outros casos. | `target` e `tolerance` iguais, em `S1` e `S2` |
| Meta (`m`) | A taxa de exatidão pedida (95%), o nível nominal dos próprios procedimentos. | `requirements.accuracy.target` |
| Limite tolerado (`τ`) | A menor taxa de exatidão aceita (93%), abaixo da meta. | `requirements.accuracy.tolerance` |
| Regra de julgamento com meta e limite tolerado | A regra da exatidão, com quatro resultados: atende, atende com ressalva, falha e inconclusivo. | `judge_interval` em `study/requirement_rules.py` |
| Resultado do requisito | Atende: `U ≥ m` e `L ≥ τ`. Atende com ressalva: `L ≥ τ` e `U < m`. Falha: `U < m` e `L < τ`. Inconclusivo: `L < τ` e `U ≥ m`. | `outcome`: `meets`, `meets_with_tolerance`, `fails`, `inconclusive` |
| Regra terminal | A condição que o critério verifica em cada *checkpoint* para parar. | `family` na configuração |
| Limiar de parada absoluto | O critério para quando a variância estimada indica que a semi-largura `d` foi atingida, e declara `h = d` (C03 a C08). | `family`: `absolute` |
| Limiar de parada relativo | O critério para no primeiro *checkpoint* em que `h ≤ ε · x̄` (C01, Naive, Confirmed). | `family`: `relative` |
| Estabilização relativa | O critério para quando a média e o desvio-padrão acumulados mudam menos de 2% entre dois *checkpoints*. Não controla `h` (regra da AsaPy). | `family`: `stability`; `asapy_threshold` |
| Verificações técnicas | Respondem: posso confiar nos dados desta rodada? Uma falha técnica invalida a rodada e não é atribuída ao candidato. | `technically_valid` |
| Preferências | Respondem: entre os candidatos adequados, qual é melhor? Na instância da média, a preferência é o custo médio. | — |
| Diagnósticos | Respondem: por que o candidato se comportou assim? Explicam sem decidir. | `diagnostics` |
| Seleção condicional | A escolha do candidato adequado de menor custo médio, válida só para o perfil, a condição e o contrato avaliados. Custos idênticos empatam. | `selection.winners` |
| Diferença material (`δ`) | A diferença de custo abaixo da qual dois candidatos empatam. Nas rodadas da dissertação, `δ = 0`. | — |

## 3. Artefatos, etapas e *Gates*

A metodologia tem seis etapas, três *Gates* e cinco artefatos. Um *Gate* é um ponto de verificação com uma pergunta: a aplicação só avança quando a resposta é "sim".

| Termo | Definição | No código ou na configuração |
|---|---|---|
| Perfil da campanha (A1) | Descreve a campanha antes da escolha de qualquer método, em 9 campos. | Seção A1 de `estudo.json` |
| Fichas dos métodos (A2) | Uma ficha por método, candidato ou comparador, com 10 campos. | Seção A2 de `estudo.json` |
| Contrato de evidência (A3) | Fixa, antes da campanha principal, tudo o que decide o resultado: referência, condições, candidatos, parâmetros, requisitos, preferências e número de campanhas. Os itens têm códigos U01 a U28. | `a3-config.json` congelado; `methodology/*/a3-*-config.json` |
| Registro de resultados (A4) | Guarda, por condição e método, as contagens, os resultados dos requisitos, o custo, os estados terminais, os diagnósticos e a proveniência. | `summary.json`, `table.csv`; rascunho `a4.md` |
| Declaração de adequação (A5) | Diz, para cada candidato elegível e cada condição, se o candidato serve à campanha. | Campo `a5` em `summary.json`; rascunho `a5.md` |
| Etapas | 1 Caracterizar a campanha; 2 Classificar os métodos; 3 Preparar o contrato; 4 Executar a avaliação; 5 Registrar os resultados e declarar a adequação; 6 Avaliar a aplicabilidade externa. | — |
| *Gate* 1 | Pergunta: o perfil basta para escolher os métodos? | `aprovacoes.json` |
| *Gate* 2 | Pergunta: os candidatos têm papel e elegibilidade definidos e são comparáveis? | `aprovacoes.json` |
| *Gate* 3 | Pergunta: o contrato está completo, sem depender de resultados? Fica entre o piloto e a campanha principal e congela o contrato. | `aprovacoes.json`; `status`: `frozen_gate3_<data>` |
| Congelamento | Grava o contrato, o perfil, as fichas e o manifesto numa versão identificada. Exige os três *Gates* válidos e a árvore Git limpa. | Pasta `congelado/<versão>/`; `protocol_version` |
| Piloto | Rodada antes do *Gate* 3. Verifica a implementação e pode levar a uma emenda do contrato. Os dados do piloto não entram na avaliação final. | Rodada `piloto-exploratorio-*` |
| Emenda | Mudança no contrato depois de um piloto, com motivo, registrada antes da campanha principal (item U27). | — |
| Campanha principal | A rodada com o contrato congelado, que produz a evidência da declaração. | `study-campaign` |
| Papel experimental | O papel do método na rodada: candidato, comparador de diagnóstico ou referência de orçamento fixo. O papel não antecipa o resultado. | `role`: `candidate`, `diagnostic_baseline`, `fixed_budget_baseline` |
| Comparador | Um método que roda e entra no registro de resultados, mas não recebe declaração. Nas rodadas da dissertação: a regra da AsaPy e o Fixed. | `eligible_for_a5`: `false` |
| Candidato elegível | Um método no escopo da declaração de adequação. | `eligible_for_a5`: `true` |
| Método excluído | Um método elegível que não roda, porque a ficha o declara incompatível com o perfil. | `excluded_methods` |
| Conjunto de comparação | Os candidatos que podem ser comparados entre si: mesmo objetivo terminal, mesma classe de saída, mesmo teto e mesmos requisitos. | `selection.comparison_set` |

## 4. Modos de avaliação

| Termo | Definição | No código ou na configuração |
|---|---|---|
| Parada operacional | A coleta para de fato quando o critério chega a um estado terminal. Mede o custo realizado. | `evaluation_mode`: `operational_stop`; `cost_status`: `realized` |
| *Replay* | A campanha roda até o teto e grava a trajetória. Depois, cada critério lê a trajetória e para no primeiro *checkpoint* em que teria parado. Mede o custo virtual. | `evaluation_mode`: `replay`; `cost_status`: `virtual` |
| Custo realizado | As execuções que o critério de fato consumiu. | `realized` |
| Custo virtual | As execuções que o critério teria usado sobre uma trajetória gravada. Não demonstra economia real de tempo ou de execuções. | `virtual` |
| Condições de validade do *replay* | Os dois modos dão o mesmo resultado quando o critério decide só com as execuções já feitas e não altera a trajetória (entradas, sementes e ordem). | — |

## 5. Estados da declaração

| Estado | Definição | Nome no código | Ação recomendada |
|---|---|---|---|
| Adequado sob as condições avaliadas | O candidato atende a todos os requisitos de adequação. | `adequado_sob_condicoes_avaliadas` | Adotar, sob as condições avaliadas |
| Adequado, com ressalva | Não é um estado à parte: é o estado adequado quando a exatidão foi atendida com ressalva. As limitações registram a ressalva com o limite tolerado e a meta do contrato; nas rodadas da dissertação (τ = 93%, m = 95%), "exatidão entre 93% e 95%, abaixo do nível nominal". | `adequado_sob_condicoes_avaliadas` com a ressalva em `limitations` | Adotar, sob as condições avaliadas |
| Inadequado sob as condições avaliadas | Pelo menos um requisito falha de forma conclusiva. A falha conclusiva vence o inconclusivo. | `inadequado_sob_condicoes_avaliadas` | Rejeitar, para este perfil |
| Evidência insuficiente | Algum requisito é inconclusivo, e nenhum falha. | `evidencia_insuficiente` | Investigar |
| Incompatível com o perfil | O perfil, o objetivo terminal ou os pressupostos do método não combinam com a campanha. Não vem de desempenho. | `incompativel_com_perfil` | Rejeitar, para este perfil |
| Sem declaração | O método está fora do escopo da declaração, ou a rodada é tecnicamente inválida para ele. | `state`: `null`; `reason`: `outside_a5_scope` ou `technically_invalid` | — |

A ação recomendada sai do estado por uma regra fixa (`recommended_action`).

## 6. Métodos avaliados

| Rótulo | Nome | Origem | Regra terminal | Nome no código |
|---|---|---|---|---|
| C01 | Magnitude relativa | Regra T₂ de Flegal e Gong | Limiar relativo | `relative_magnitude` |
| C02 | STS relativo | Dong e Glynn | Limiar relativo | `sts_relative` |
| C03 | Chow–Robbins | Chow e Robbins, na forma de Mukhopadhyay e Zhang | Limiar absoluto | `chow_robbins` |
| C04 | Steland–Chang | Steland e Chang | Limiar absoluto | `steland_chang` |
| C05 | Hu multiestágio | Hu | Limiar absoluto | `hu_multistage` |
| C06 | Hu duplamente sequencial | Hu | Limiar absoluto | `hu_double_sequential` |
| C07 | Contraste por grupos | Mukhopadhyay e Wang | Limiar absoluto | `grouped_contrast` |
| C08 | Variância por grupos | Mukhopadhyay e Wang | Limiar absoluto | `grouped_variance` |
| Naive | FWCI elementar (intervalo de confiança de largura fixa) | Regra do HaltSim | Limiar relativo | `naive_fwci` |
| Confirmed | FWCI confirmado: exige `k_c` *checkpoints* seguidos com a precisão atendida | Regra do HaltSim | Limiar relativo | `confirmed_fwci` (`k_confirm`) |
| AsaPy | Regra da AsaPy (`basic_stop`), reimplementada no HaltSim: comparação estrita, sem mínimo de execuções, limiar 0,02 | Biblioteca AsaPy | Estabilização relativa | `asapy_basic_stop` |
| AsaPy-i | Variante inspirada na AsaPy, com mínimo de execuções. Fica para a reprodução do artigo SIGE 2026 e dos pilotos. | Regra do HaltSim | Estabilização relativa | `asapy_relative_change` |
| Fixed | Orçamento fixo: usa sempre `n_max` execuções. É a base de comparação do custo. | Regra do HaltSim | — | `fixed_budget` |

Nas rodadas da dissertação, C01, C03 a C08, Naive e Confirmed são os 9 candidatos elegíveis. O C02 tem ficha, mas é incompatível com o perfil: a constante crítica do método exige mais execuções que o teto. A regra da AsaPy e o Fixed são comparadores. O pseudocódigo de cada método está no Apêndice G da dissertação. Cada módulo fica em `src/sandbox_aero/stopping/<nome no código>_procedure.py`, exceto o da AsaPy-i (`asapy_inspired_procedure.py`).

## 7. Termos antigos nos contratos congelados e na metodologia v0.3

A [metodologia v1.0](../docs/metodologia-experimental-v1.0.md) usa os termos da dissertação. Os contratos congelados (`methodology/*/a3-*-config.json`) não são editados: o *hash* de cada um está gravado nos pacotes congelados e nos manifestos das rodadas. Eles usam alguns termos anteriores, assim como a metodologia v0.3, que está no histórico do repositório (`docs/metodologia-experimental-v0.3.md`). A tabela dá a leitura atual.

| Na metodologia v0.3 ou no contrato congelado | Leitura atual |
|---|---|
| "tolerância `t`" (metodologia v0.3) | limite tolerado `τ` |
| "atende com tolerância" (metodologia v0.3) | atende com ressalva |
| `"label": "AsaPy-inspired"` (só em `fuel-route/a3-campanha-principal-config.json`) | AsaPy-i (`asapy_relative_change`) |
| "runs" no `reason` do C02 ("needs about 733 runs") | execuções |
| `cenario01`, `cenario02`, `cenario02-tempo-abate`, `cenario03` em `protocol_version` | consumo de combustível; engajamento BVR (erro do 1º míssil); engajamento BVR (tempo até o abate); detecção radar |
| `pilot_size`, `pilot_groups` | estágio inicial |
| `S1`, `S2` | taxa de conclusão, incerteza declarada |
| `tolerance` | limite tolerado na exatidão; em `S1` e `S2`, igual a `target`: limiar único |
| `diagnostic_baseline`, `fixed_budget_baseline` | comparador de diagnóstico, referência de orçamento fixo |
| `eligible_for_a5`, `a5_state` | elegível à declaração de adequação, estado da declaração |
