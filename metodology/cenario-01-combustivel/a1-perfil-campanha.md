# A1 — Perfil da campanha: cenário 01, combustível

- **Início:** 5 de outubro de 2026.
- **Status:** perfil nominal reconciliado em 2026-10-08 com os recortes para parada operacional aprovados em 2026-10-07. Nenhum piloto científico novo executado; verificações de software não constituem avaliação de cobertura. Política de RNG e protocolo de evidência permanecem pendentes em A3.
- **Base:** [Metodologia experimental v0.2](../../docs/metodologia-experimental-v0.2.md).
- **Acompanhamento:** [Checklist da aplicação](checklist.md).
- **Finalidade:** aplicar a metodologia passo a passo, registrar decisões e evidências e identificar excessos e lacunas antes da campanha principal.
- **Natureza:** aplicação de desenvolvimento; este registro não congela A3 nem altera a metodologia ou os experimentos históricos.

## 1. Decisões já confirmadas

| Decisão | Alcance |
|---|---|
| Manter estimação da média de uma resposta escalar | Não incluir ranking & selection no núcleo atual |
| Trabalhar com uma shortlist de 6–8 procedimentos | Meta de triagem, não lista final aprovada nem quantidade obrigatória de métodos implementados |
| Investigar desempenho nominal e robustez | Distinguir condições dentro dos pressupostos de testes deliberados fora deles |
| Aplicar a metodologia gradualmente | Registrar cada etapa e revisar dificuldades antes do congelamento principal |
| Avaliar transferência para ambiente complexo posteriormente | ASA/AsaPy é aplicação externa prioritária, não garantia de transferência |

## 2. Primeiro cenário proposto

**Reutilizar o cenário sintético de consumo de combustível já implementado.** Confirmado em 2026-10-05, com interesse na média da campanha sobre entradas variáveis, vento e ruído. Ele permite começar sem criar outro simulador.

O cenário recebe distância da rota, altitude, velocidade e seed e retorna `fuel_consumed`, além de tempo de voo e diagnósticos de vento, ruído e aerodinâmica. A resposta é sintética, não consumo validado de uma aeronave real.

Fontes locais:

- `src/sandbox_aero/scenarios/route_scenario.py`: entradas, composição e saídas do cenário;
- `README.md`: campanha amostral, execução em batches e comandos existentes;
- `docs/2026-08-31-proximos-passos-metodologia.md`: proposta de condições nominal/adversa e reutilização dos candidatos.

## 3. A1 — Perfil inicial da campanha

| Campo | Definição ou situação |
|---|---|
| Decisão apoiada | Investigar quando encerrar a estimação com qualidade suficiente e menor custo; nenhuma decisão operacional aeronáutica downstream foi definida |
| Cenário | Confirmado: `synthetic-route-model-v1`, preservando o modelo atual na condição nominal |
| Resposta | `fuel_consumed`, escalar positivo, em unidades sintéticas |
| Estimando | Esperança de `fuel_consumed` para rota de 150 NM sob a distribuição nominal definida na seção 3.1; não é média de um grid nem consumo em condição fixa |
| Unidade amostral | Uma execução identificada do cenário, com suas entradas e seed |
| Estrutura das execuções | Desenho nominal pretendido: execuções iid com altitude, velocidade, vento e ruído independentes. Política de seeds/streams e implementação sequencial ainda precisam de verificação antes da rodada |
| Entradas | Confirmado em 2026-10-05: altitude uniforme entre 10.000–35.000 ft e velocidade uniforme entre 350–550 kt, independentes entre si; rota fixa de 150 NM |
| Amostragem | Monte Carlo confirmado para esta primeira aplicação. LHS permanece disponível no sandbox, mas não está incluído nesta rodada nem deve ser tratado como iid |
| Condição nominal | Preservar o modelo atual: vento normal com média 0 e desvio 20 kt, ruído multiplicativo lognormal centrado com sigma 0,03 e piso de velocidade de solo de 50 kt; detalhes na seção 3.1 |
| Condição adversa | Pendente; escolher característica e intensidade com base nos pressupostos dos candidatos, sem modificar o histórico |
| Meta de qualidade | Confirmada para desenvolvimento: semi-largura relativa de 2% e nível nominal de intervalo de 95%; avaliar cobertura entre campanhas, sem supor garantia sequencial. Regras substantivas, limiares de aceitação e incerteza ainda serão definidos em A3 |
| Custo | Número de execuções efetivamente realizadas por campanha até a parada; medir separadamente execuções de referência ou verificação |
| Modo | Parada operacional, confirmado: executar um lote, avaliar o critério e não iniciar outro lote após a parada; não interromper uma execução individual pela metade |
| Orçamento e checkpoints | Cap externo comum de 300 execuções. Perfil inicial: mínimo 50 e lote 5; não é restrição universal do motor. Recortes autorizados em 2026-10-07 preservam estágios iniciais, unidades, grupos e etapas próprios; quadro na seção 3.4 e registros em A2 |
| Cap e fallback | Confirmado: avaliar o critério antes do limite, inclusive em 300. Se a condição terminal do procedimento for atendida, registrar parada pelo critério; caso contrário, registrar `n_max_reached`. Preservar estimativa e intervalo observado, quando disponível. Parada pelo critério não equivale à declaração de adequação A5 |
| Referência | Pendente: tipo, construção, incerteza e suficiência |
| Parada precoce | Pode produzir estimativa imprecisa ou intervalo com confiabilidade insuficiente |
| Parada tardia | Consome execuções além das necessárias para o requisito definido |
| Limites de transferência | Não generalizar para outros cenários, desenhos amostrais, batches ou ASA/AsaPy sem avaliação própria |

**Revisão de A1 para avançar:** o usuário autorizou em 2026-10-05 a continuação para A2 após a revisão da pendência de seeds. O perfil nominal especifica os campos do Gate 1; a revisão estatística está registrada na seção 3.5. Essa passagem permite a triagem, não aprova os candidatos, não comprova iid e não autoriza campanha principal. Referência e condição adversa serão definidas em A3.

### 3.1 Distribuição nominal confirmada

Desenho confirmado pelo usuário em 2026-10-05, preservando o cenário atual:

| Grandeza | Distribuição ou valor |
|---|---|
| Altitude H | Uniforme entre 10.000 e 35.000 ft |
| Velocidade V | Uniforme entre 350 e 550 kt |
| Distância D | 150 NM, constante |
| Vento W | Normal de média 0 e desvio-padrão 20 kt, sem truncamento |
| Ruído ε | Normal de média 0 e desvio-padrão 0,03 |
| Fator residual R | `exp(ε − 0,03²/2)`, positivo, lognormal com esperança 1 |
| Velocidade de solo G | `max(V + W, 50)` kt; piso na grandeza derivada, não truncamento do vento |

A distribuição-alvo assume independência entre H, V, W e ε e entre execuções. O estimando nominal é `μ = E[fuel_consumed(H, V, W, R; D=150)]` nessa distribuição e nessa versão do modelo. As marginais uniformes do código usam intervalos semiabertos no limite superior, sem diferença para a distribuição contínua ideal.

**Motivo:** manter uma bancada nominal já disponível, tornar explícita a população da qual estimamos a média e isolar intervenções adversas posteriores. A escolha não pretende representar frequências reais de operação aeronáutica.

MC foi confirmado para esta aplicação. Essa escolha não altera o papel histórico do LHS na v1 nem os protocolos arquivados. Normalidade do vento e do ruído logarítmico não implica normalidade de `fuel_consumed`, que resulta de composição não linear e mistura sobre as entradas.

**Fontes de implementação:** `src/sandbox_aero/sampling/plans.py`, `src/sandbox_aero/scenarios/route_scenario.py`, `src/sandbox_aero/models/stochastic.py`, `src/sandbox_aero/models/route_fuel.py` e `src/sandbox_aero/experiments/batch_execution.py`. Os valores existentes foram conferidos por inspeção estática, não por experimento novo.

### 3.2 Meta inicial de qualidade confirmada

- Semi-largura relativa alvo: **2%**.
- Nível nominal dos intervalos: **95%**.
- Cobertura/confiabilidade deverá ser avaliada entre campanhas, incluindo incerteza da referência e precisão Monte Carlo.
- A3 ainda definirá o denominador da métrica relativa, os limiares de aceitação, a regra de incerteza e os casos inconclusivos.

A semi-largura relativa alvo de 2% é uma escolha inicial de bancada, não requisito operacional de aeronave. Para procedimentos de largura absoluta, A2/A3 devem justificar uma parametrização comparável definida antes das campanhas. Não converter 2% em semi-largura alvo absoluta usando a média observada depois dos resultados, nem reescrever silenciosamente a regra original.

### 3.3 Pendência técnica do desenho amostral

A implementação atual gera as entradas MC e, depois, seeds inteiras por execução no mesmo gerador do plano. Seeds podem colidir; uma repetição reaplica vento e ruído ao reiniciar o RNG do cenário. Mudar o tamanho do plano também muda as seeds atribuídas ao seu prefixo. O cenário sorteia vento e ruído sucessivamente em seu RNG local.

**Decisão refinada pelo usuário em 2026-10-05:** gerar um plano MC por campanha e salvá-lo em CSV. Todos os critérios usam esse mesmo arquivo naquela campanha, sem regeneração. Campanhas diferentes têm identificadores e seeds próprias. O requisito anterior de regenerar planos de tamanhos diferentes com prefixo estável deixa de ser necessário: o arquivo salvo preserva as linhas. Se futuramente houver ampliação, acrescentar linhas sem alterar as existentes; essa operação não está implementada nem é necessária para o limite atual de 300.

**Implementação:** `generate-campaign-plans` grava os CSVs e um manifesto de configuração e hashes; `load_campaign_plan` e `inspect-campaign-plan` carregam e validam as entradas sem executar o cenário. A seed de campanha é `seed_inicial + campaign_id - 1`. O gerador MC/LHS legado não foi alterado. Os testes verificam igualdade exata das entradas/seeds após gravação e leitura e recusa de sobrescrita.

Essa persistência resolve a reutilização dos mesmos dados de entrada. Não elimina colisões de seeds do gerador atual nem comprova independência estatística. A política foi revisada na seção 3.5; limitações e regras definidas antes da rodada permanecem explícitas. Preparar planos não autoriza executar a campanha principal. A parada operacional está implementada; o protocolo de avaliação ainda precisa de aprovação. As 1.000 campanhas discutidas são proposta, não dimensionamento principal congelado.

### 3.4 Parada operacional confirmada

Decisão humana de 2026-10-05:

- **Modo:** parada operacional; a campanha termina quando o procedimento atinge a condição terminal.
- **Limite:** no máximo **300 execuções por campanha**, não 300 campanhas.
- **Lote:** **5 execuções**. Os checkpoints elegíveis começam em 50 e seguem em 55, 60, …, 300.
- **Parada:** concluir o lote atual e não iniciar o seguinte. Cada execução individual produz seu resultado completo.
- **Mínimo antes de permitir parada (`n_min`):** **50 execuções**, confirmado pelo usuário em 2026-10-05. Corresponde a 10 lotes e é uma escolha inicial de desenvolvimento, não garantia estatística. Procedimentos que exijam estágio inicial maior devem respeitá-lo; regras de aquisição diferentes precisam ser avaliadas em A2/A3, sem adaptação silenciosa.
- **Custo:** contar somente as execuções efetivamente feitas naquela campanha; comparar com orçamento fixo sob o mesmo desenho. Tempo de execução exige medição própria.
- **Ao atingir o limite:** regra confirmada pelo usuário em 2026-10-05. Primeiro, avaliar a condição terminal completa do procedimento, incluindo confirmações ou estágios exigidos. Se atendida exatamente em 300, registrar parada pelo critério. Se não atendida, registrar `n_max_reached`, sem declarar sucesso. Não executar além de 300. Preservar a estimativa e o intervalo observado, quando disponível; registrar explicitamente sua ausência quando o procedimento não o fornecer. A3 deve reproduzir essa ordem e os testes devem verificá-la.
- **Interpretação:** parar pelo critério não demonstra adequação estatística. Essa conclusão depende das regras e evidências de A3–A5.

#### Reconciliação dos recortes aprovados em 07/10/2026

As decisões de implementação posteriores admitem aquisição unitária, grupos e etapas dimensionadas. Não impor lote 5 a procedimentos cuja regra original é diferente. O cap conta todas as execuções do cenário, inclusive auxiliares; a quantidade usada na estimativa deve ser registrada separadamente.

| Procedimento | Aquisição de desenvolvimento autorizada | Precisão/saída |
|---|---|---|
| C01 — T₂ iid | Mínimo 50, checkpoints de 5 | Largura total relativa 0,04, salvaguarda 1/n; IC normal observado |
| C02 — STSb relativo | Primeiro checkpoint 230, depois de 10 em 10 | Semi-largura relativa 0,02; intervalo multiplicativo somente terminal |
| C03 — Chow–Robbins | Estágio inicial 50, depois unidades | Média ± d somente terminal; regularizador 1/n |
| C04 — Steland–Chang | 3 preliminares, estágio inicial dimensionado com mínimo principal 50, complementação inteira | Média principal ± d somente terminal; preliminares excluídas da estimativa, incluídas no custo |
| C05 — Hu corrigido P5 | Estágio inicial 51, grupos 5, complementação congelada | Média ± d somente terminal |
| C06 — Hu P₁ | Estágio inicial 51, grupos 5, depois unidades | Média ± d somente terminal |
| C07/C08 — Agrupados | Estágio inicial de 10 grupos de 5, depois grupos de 5 | Média ± d somente terminal; estimadores de escala distintos |
| Naive/Confirmed FWCI | Mínimo 50, checkpoints de 5 | Semi-largura relativa 0,02; confirmed exige confirmações |
| AsaPy-inspired | Checkpoints de 5, mínimo local 50 | Estabilidade de média e desvio; IC apenas diagnóstico |
| Fixed budget | Orçamento próprio, referência comparativa de 300 execuções | Consumo de orçamento, não reconhecimento de precisão |

Nos recortes C03–C08, `d = 22.31214314840166` e nível nominal 0,95 foram aprovados para desenvolvimento. O valor deriva de 2% de uma referência histórica, não da média acumulada da campanha; não equivale a meta relativa dinâmica nem resolve a referência de A3. Fontes e parâmetros completos: [A2, reconciliação](a2-candidatos.md#8-reconciliação-dos-ports-em-08102026).

A ordem terminal antes do cap é preservada. Pedido indivisível que não cabe é recusado antes da execução (`budget_insufficient`), mesmo com custo menor que 300. `source_exhausted` e `failed` são estados distintos de `n_max_reached`; intervalo nativo ausente não é substituído por zero ou IC inventado. A3 deve especificar como todos os estados entram nas métricas, sem excluir truncamentos seletivamente.

Não haverá trajetória completa pós-parada por padrão. Um diagnóstico que exija dados posteriores deverá ter desenho separado e seu custo registrado. Este orçamento não define o número de campanhas independentes nem o tamanho da referência.

### 3.5 Revisão da política de seeds — alcance e limites

A política implementada usa seeds de campanha consecutivas e distintas. Cada plano MC sorteia entradas e seeds por execução e é preservado em CSV. O cenário reinicia um RNG local por execução e sorteia vento e ruído. Fontes: `sampling/plans.py:91–130`, `sampling/campaign_plans.py:56–62` e `scenarios/route_scenario.py:65–69` em `src/sandbox_aero/`.

Sob o modelo ideal de sorteios uniformes independentes das seeds em `0, …, 2147483646`, para 300 execuções:

- número de seeds possíveis: `M = 2147483647`;
- número esperado de pares com seed igual: `300 × 299 / (2M) ≈ 0,0000208849`;
- probabilidade de ao menos uma repetição: `1 − ∏(1 − i/M)`, para `i=0,…,299`, aproximadamente **0,00208847%**.

O cálculo é teórico, não resultado de campanhas executadas. Uma repetição possível em sorteios com reposição não prova, por si só, que os sorteios são dependentes. Contudo, ao reiniciar o simulador com a mesma seed, vento e ruído se repetem; o protocolo deve registrar esse mecanismo e não confundir seeds distintas com prova de independência. A adequação dos streams de um PRNG é uma hipótese de implementação, não uma garantia estatística derivada desses testes.

**Conclusão da revisão:** a preservação dos CSVs e identificação das campanhas permitem iniciar a triagem A2 sem criar um novo algoritmo de expansão. Isso não encerra a avaliação de RNG para a campanha principal.

**Pendência para A3, antes de executar:** definir registro e tratamento prospectivo de seeds repetidas dentro e entre campanhas, sem descartar ou refazer resultados por conveniência. Definir também campanhas/seeds da referência. Usar a mesma sequência dentro de uma campanha é pareamento deliberado entre critérios; não usar o mesmo plano como se fossem várias campanhas independentes. Se uma política nova for exigida, versioná-la sem mudar o gerador histórico.

## 4. Matriz inicial de trabalho

| Cenário | Condição | Quantidade analisada | Pergunta | Situação |
|---|---|---|---|---|
| Combustível sintético | Nominal | Média de `fuel_consumed` sob a distribuição da seção 3.1 | Como os procedimentos se comportam sob o perfil de referência? | Distribuição, MC, meta inicial, modo de parada operacional, mínimo 50, limite 300, lote 5 e regra no limite confirmados; planos persistidos disponíveis; parada operacional implementada com aquisições próprias; política de seeds e avaliação científica pendentes |
| Mesmo modelo, com intervenção explícita | Adversa | Média da resposta sob a condição adversa | Qual característica altera precisão, confiabilidade ou custo? | Intervenção e intensidade pendentes |

A condição adversa define sua própria distribuição e média de referência. Não comparar seu erro com a média da condição nominal como se fossem o mesmo alvo.

## 5. Sequência de aplicação

1. Confirmar o primeiro cenário e completar A1, começando pela distribuição das entradas e pelo significado da média.
2. Preencher A2 e formar a shortlist de 6–8 procedimentos compatíveis, a partir do survey e das fontes primárias; registrar também baselines e diagnósticos.
3. Definir A3 para a rodada de desenvolvimento, com condições, métricas, parâmetros, orçamento e regras explícitas.
4. Implementar somente o necessário e executar um piloto pequeno, identificado e reproduzível.
5. Registrar A4, limites de conclusão em A5 e dificuldades da aplicação; revisar o protocolo com justificativa.
6. Congelar A3 da campanha principal antes de executá-la; deixar aplicação externa para depois da conclusão controlada.

Uma hipótese de robustez fora dos pressupostos deve ser registrada prospectivamente em A2/A3. Executabilidade não equivale a compatibilidade, e desempenho empírico não estende automaticamente a garantia teórica original.

## 6. Diário da aplicação

| Data | Etapa | Ação e evidência | Resultado ou pendência |
|---|---|---|---|
| 2026-10-05 | Preparação / A1 | Consulta à v0.2, ao README e à API do cenário; criação deste registro | Identificado um cenário reutilizável. Proposta de combustível e perfil parcial, sem rodada nova |
| 2026-10-05 | Diagnóstico metodológico | A descrição genérica de “média de combustível” admite entradas fixas ou aleatórias | Explicitar o estimando antes de selecionar procedimentos; não tratar essa escolha como detalhe de implementação |
| 2026-10-05 | Decisão humana / A1 | Escolhida “Média na campanha” em vez de “Média em condição fixa” | Primeiro cenário: combustível com altitude e velocidade variáveis, vento e ruído; definir distribuição e ranges a seguir |

Nas próximas etapas, registrar a evidência no artefato correspondente e atualizar o checklist com data e referência. Este diário preserva a abertura de A1; o histórico das demais etapas ficará no checklist e em A2–A5. Artefatos gerados ficam em `outputs/`, ligados pelo ID da rodada. Resultados não devem ser preenchidos antes da rodada.

## 7. Revisão da metodologia durante a aplicação

Registrar problemas concretos, sem expandir a documentação preventivamente:

| Questão | Evidência a registrar |
|---|---|
| O que foi excessivo? | Campo ou etapa redundante, com exemplo observado |
| O que faltou? | Ambiguidade ou informação ausente que impediu executar ou interpretar |
| O que precisa melhorar? | Ajuste proposto, motivo e etapa afetada |

Nenhuma revisão normativa da v0.2 foi feita nesta abertura. Ajustes futuros devem preservar a distinção entre protocolo de desenvolvimento e protocolo congelado da campanha principal.
