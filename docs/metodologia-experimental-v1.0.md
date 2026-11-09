# Metodologia de avaliação da adequação de critérios de parada v1.0

- **Data:** 09/11/2026.
- **Status:** aprovada pelo autor em 09/11/2026.
- **O que é:** a metodologia descrita no Cap. 4 da dissertação, na forma de 07/11/2026. Este documento e o Cap. 4 usam os mesmos termos, a mesma ordem e as mesmas regras.
- **Fonte:** Cap. 4 da dissertação e Apêndices A (limite de aceitação), D (itens do contrato) e F (listas de conferência), em `manuscript/dissertation/` no repositório do *survey*.
- **Relação com a v0.3:** este documento substitui a [v0.3](metodologia-experimental-v0.3.md) como descrição da metodologia. Nenhuma regra de decisão muda. As rodadas finais e as replicações rodaram sob o contrato congelado com a v0.3 e continuam válidas. A §14 lista o que mudou na descrição.
- **Por que a v0.3 não foi editada:** o congelamento do contrato grava o *hash* da v0.3 (`REPOSITORY_FILES` em `src/sandbox_aero/study/protocol_freeze.py`). Editar a v0.3 quebraria a conferência dos pacotes já congelados.
- **Decisões de origem:** [enxugamento da metodologia](decisions/2026-11-06-enxugamento-da-metodologia.md) (D1 a D8) e [alinhamento com a dissertação](decisions/2026-11-09-metodologia-alinhada-a-dissertacao.md).
- **Termos:** [glossário](../methodology/glossario.md). A história das versões, dos pilotos e das emendas fica na v0.3 (§12) e no Apêndice E da dissertação.

## 1. Finalidade

A metodologia é um procedimento auditável e reprodutível por versão. Ela avalia se um critério de parada é adequado a uma classe delimitada de campanhas de simulação. Ela transforma os requisitos da campanha em quatro produtos, nesta ordem: candidatos elegíveis, contrato de evidência, avaliação controlada e declaração de adequação.

A metodologia produz dois resultados relacionados, mas distintos:

1. **avaliação de adequação:** cada candidato elegível recebe um estado, como adequado ou inadequado, sob uma condição e um contrato de evidência específicos;
2. **apoio à seleção condicional:** os candidatos adequados são comparados sob contratos comparáveis. Custo, qualidade, incerteza e limitações ficam como dimensões separadas.

**Seleção condicional** significa recomendar um candidato só para o perfil, a condição, o estimando, o orçamento, a granularidade e os requisitos de fato avaliados. Não significa achar o melhor critério universal.

A metodologia é o artefato principal da pesquisa. O HaltSim é o artefato secundário: o ambiente sintético de avaliação que executa a metodologia (§13).

## 2. Princípios

1. **Compatibilidade antes de desempenho:** um método só vira candidato elegível quando objetivo terminal, pressupostos e classe de saída são compatíveis com a campanha.
2. **Pré-especificação:** requisitos, métricas, regras de decisão, teto, *fallback*, falhas e exclusões são definidos antes da campanha principal.
3. **Qualidade como restrição:** economia não compensa falha em requisito de adequação obrigatório.
4. **Inconclusão legítima:** falta de evidência não vira adequação nem inadequação.
5. **Validade técnica não é adequação:** uma rodada completa e correta não mostra que o candidato atende aos requisitos.
6. **Ordem decisória:** compatibilidade e elegibilidade vêm antes de validade, suficiência, adequação e custo.

## 3. Fluxo: seis etapas, três *Gates* e cinco artefatos

Um *Gate* é um ponto de verificação com uma pergunta. A aplicação só avança quando a resposta é "sim". Quando é "não", o usuário volta à etapa e completa o que falta.

| Etapa | Quem faz | O que faz | Artefato | *Gate* |
|---|---|---|---|---|
| 1. Caracterizar a campanha | Usuário | Descreve a campanha antes de escolher qualquer método | Perfil da campanha (A1) | *Gate* 1: o perfil basta para escolher os métodos? |
| 2. Classificar os métodos | Usuário | Preenche uma ficha por método, a partir do *survey* e das fontes primárias | Fichas dos métodos (A2) | *Gate* 2: os candidatos têm papel e elegibilidade definidos e são comparáveis? |
| 3. Preparar o contrato | Usuário | Fixa referência, condições, requisitos, preferências e número de campanhas | Contrato de evidência (A3), ainda não congelado | — |
| 4. Executar a avaliação | HaltSim | Piloto; depois do *Gate* 3, campanha principal com o contrato congelado | Contrato congelado | *Gate* 3, entre o piloto e a campanha principal: o contrato está completo, sem depender de resultados? |
| 5. Registrar os resultados e declarar a adequação | HaltSim | Calcula as taxas e aplica a ordem de decisão a cada candidato | Registro de resultados (A4) e declaração de adequação (A5) | — |
| 6. Avaliar a aplicabilidade externa | Usuário | Só com um caso externo: reavalia a adequação no destino | — | — |

Em cada *Gate*, o HaltSim confere o preenchimento, e o usuário aprova. A aprovação registra quem aprovou.

O piloto roda antes do *Gate* 3 e pode levar a uma revisão do contrato. O *Gate* 3 congela o contrato, e só depois roda a campanha principal. As Etapas 1 a 5 acontecem em ambiente controlado e produzem a evidência. A Etapa 6 avalia se a conclusão vale num caso externo, sem presumir que valha. Na dissertação, o caso externo é o ASA.

A comparação com a prática atual e a ablação avaliam a própria metodologia. Elas não são etapas de uso: quem aplica a metodologia num caso real não as refaz. Elas fazem parte da avaliação da pesquisa (Cap. 5 da dissertação, seção "Avaliação da própria metodologia").

## 4. Núcleo e pontos de extensão

A metodologia tem duas camadas.

- **Núcleo:** os elementos cuja forma não depende da família do critério avaliado. São as etapas e os *Gates*; a especificação, num contrato congelado antes da rodada, dos requisitos, das métricas e das regras de decisão; a repetição de campanhas independentes sob cada condição avaliada; e a ordem decisória que conduz à declaração de adequação.
- **Pontos de extensão:** elementos que o núcleo exige, mas cujo conteúdo cada família define. As famílias são as cinco do *survey*, definidas pela razão terminal do critério: suficiência de precisão ou incerteza; suficiência de decisão discreta; suficiência de risco ou perda; suficiência de estado operacional; e aquisição e parada conscientes de recursos.

A **instância da média** preenche os pontos de extensão para a estimação da média de uma resposta escalar. É a primeira instância e a única avaliada na dissertação.

| Ponto de extensão | O que define | Instância da média |
|---|---|---|
| Evento por campanha | O resultado de cada campanha sobre o qual o critério é julgado: binário, como um acerto, ou contínuo, como uma perda | O erro absoluto da média final em relação à referência não excede a semi-largura alvo: `|x̄ − r| ≤ d` |
| Referência | O valor contra o qual o evento é avaliado | Estimativa de alta precisão da média, obtida antes da rodada numa campanha própria, independente das campanhas avaliadas; uma por condição |
| Regra de julgamento | Como a frequência ou a média do evento é comparada com a meta e a tolerância | Intervalo de Wilson de 95% para a taxa do evento (§7.3) |
| Custo | A unidade do esforço amostral e o lugar do custo na decisão | Número de execuções, comparado só entre candidatos que atendem a todos os requisitos de adequação |
| Incerteza declarada | A medida de precisão que o critério informa ao parar | Semi-largura do intervalo final, comparada com um limite de aceitação fixado antes da rodada. Nas famílias cujos procedimentos não declaram intervalo, como a de risco ou perda, o ponto fica sem conteúdo |
| Geração das observações | O mecanismo que produz as observações dentro de uma campanha | Execuções independentes, acumuladas em lotes entre *checkpoints* |

A instância da média aplica-se a campanhas com estas características:

- o estimando é a média de uma resposta escalar;
- a resposta é positiva e afastada de zero, quando a meta de precisão é relativa;
- as execuções se acumulam em lotes ou *checkpoints* explícitos;
- a meta de precisão é uma semi-largura absoluta ou relativa de intervalo de confiança;
- o orçamento mínimo e o máximo são explícitos;
- o custo amostral é medido pelo número de execuções;
- as campanhas podem ser repetidas com sementes independentes;
- existe referência analítica, numérica ou empírica, ou a falta de referência é tratada de forma explícita;
- a avaliação usa parada operacional ou *replay*, com o modo e a natureza do custo, realizado ou virtual, registrados.

Uma campanha sem essas características não fica excluída da metodologia. Ela exige outro conteúdo em um ou mais pontos de extensão:

| Caso | Pontos de extensão que mudam |
|---|---|
| Seleção da melhor alternativa ou comparação simultânea de várias alternativas simuladas | Evento por campanha e referência |
| Quantis ou eventos raros como estimando principal | Evento por campanha e referência |
| Várias saídas sujeitas a um requisito conjunto | Evento por campanha e regra de julgamento |
| Regime estacionário, séries temporais, dependência entre observações ou MCMC | Geração das observações |
| Otimização ou aquisição adaptativa de observações | Referência e geração das observações |

A transferência dos resultados para o ASA, a AsaPy ou outro domínio não é um ponto de extensão. Ela não é presumida: quando há um caso externo, ela é avaliada na Etapa 6. A dependência entre execuções pode entrar na instância da média como condição adversa, para avaliar a robustez dos critérios à violação do pressuposto de independência. Com isso, ela não passa a integrar as características cobertas.

**Nível de evidência.** A instância da média foi implementada no HaltSim e avaliada nas rodadas finais. O núcleo e os pontos de extensão são uma divisão conceitual, sustentada por argumento a partir da leitura integral dos 54 estudos primários do *survey*, e não por execução. O HaltSim não implementa outra instância.

## 5. Grandezas e requisitos de adequação

As grandezas abaixo são as da instância da média. Os valores do exemplo-guia vêm do consumo de combustível na condição nominal das rodadas finais (campanha 4, com a regra da AsaPy e o C03).

### 5.1 Grandezas

- **Execução:** uma avaliação do modelo do cenário com uma entrada `x_i` e uma semente `s_i`, que devolve uma resposta escalar `y_i`. A semente determina os termos aleatórios do modelo: a mesma entrada com a mesma semente reproduz a mesma resposta. A execução é a **unidade amostral**.
- **Campanha:** uma sequência de execuções independentes, acumuladas em pedidos. Depois de cada pedido há um *checkpoint*. Nele, o critério decide, só com as execuções acumuladas até ali, se a campanha continua ou termina. A campanha termina quando o critério decide parar ou quando atinge o teto de `n_max` execuções. A campanha é a **unidade experimental**: a avaliação repete `N` campanhas independentes de cada método sob cada condição (`N = 2.540` no exemplo-guia). Os métodos de uma mesma campanha usam a mesma sequência de entradas e sementes.
- **Tamanho do pedido:** é do critério. As regras de limiar relativo e a AsaPy pedem um lote de 5 execuções por vez. O C07 e o C08 pedem um grupo de 5. O C03 pede uma execução por vez depois do estágio inicial. O Fixed pede as `n_max` execuções de uma vez. Alguns critérios só começam a decidir depois de um tamanho mínimo `n_min`.
- **Condição:** o conjunto de fatores fixados para um grupo de campanhas: o modelo do cenário e as perturbações aplicadas a ele, o plano de entrada, o método de amostragem e o teto `n_max`. O combustível tem três condições: nominal, cauda pesada e dependência. Cada condição tem a sua referência e a sua semi-largura alvo.
- **Unidade da declaração de adequação:** o par formado por um método elegível e uma condição, avaliado sob uma versão congelada do contrato de evidência.
- **Média final:** `x̄ = (1/n) · Σ y_i`, com `n` execuções na parada. A ficha de cada método declara as exceções. Exemplo: o C04 exclui da média as 3 execuções preliminares.
- **Referência `r`:** estimativa de alta precisão da média, obtida antes da rodada numa campanha própria, independente das campanhas avaliadas (§10). A referência só existe no ambiente sintético: numa campanha real, `r` é desconhecida. Exemplo: `r = 1.115,08`, com 171.312 execuções.
- **Erro:** `x̄ − r`. **Erro absoluto:** `|x̄ − r|`.
- **Intervalo final e semi-largura `h`:** ao parar, o critério declara `[x̄ − h, x̄ + h]`. Cada critério calcula o próprio intervalo. Quando o critério não conclui, o intervalo pode não existir. A ausência é registrada como ausência, nunca como `h = 0`. A regra da AsaPy não calcula intervalo: o registro usa o intervalo *t* convencional de 95% das execuções acumuladas, só como diagnóstico.
- **Semi-largura alvo:** `d = ε · r`, em que `ε` é a semi-largura relativa alvo. O valor de `ε` é uma escolha de projeto, fixada por saída no contrato antes da rodada: 0,02 no combustível e na detecção, 0,05 no engajamento. Exemplo: `d = 0,02 × 1.115,08 = 22,30`.

### 5.2 Regras terminais

A regra terminal de um critério é a condição que ele verifica em cada *checkpoint* para decidir a parada. Os métodos avaliados usam três tipos:

- **Limiar de parada absoluto** (C03 a C08): procedimentos de intervalo de largura fixa. O critério para quando a variância estimada indica que a semi-largura `d` foi atingida com a confiança declarada. Ele declara `[x̄ − d, x̄ + d]`, de modo que `h = d`.
- **Limiar de parada relativo** (C01, Magnitude relativa; Naive, FWCI elementar; Confirmed, FWCI confirmado): o critério para no primeiro *checkpoint* em que `h ≤ ε · x̄`. O limiar acompanha a média observada. O C01 expressa a meta como largura total relativa de 0,04, soma uma salvaguarda `p(n) = 1/n` e para quando `2h + 1/n ≤ 0,04 · |x̄|`. O intervalo final não inclui a salvaguarda.
- **Estabilização relativa** (AsaPy): com `x̄_k` e `s_k` a média e o desvio-padrão acumulados no `k`-ésimo *checkpoint*, o critério para no primeiro `k ≥ 2` em que `|x̄_k − x̄_{k−1}| / |x̄_{k−1}| < 0,02` e `|s_k − s_{k−1}| / |s_{k−1}| < 0,02`. Esse critério não controla `h`.

O algoritmo de cada critério está no Apêndice G da dissertação.

### 5.3 Requisitos de adequação

Cada requisito de adequação é julgado por uma taxa: a fração das `N` campanhas em que um evento ocorre. As rodadas finais usam três requisitos, os mesmos nos três cenários:

| Requisito | Evento por campanha | Regra de julgamento |
|---|---|---|
| Taxa de conclusão (S1) | O critério termina pela própria regra até `n_max`, sem atingir o teto (`n_max_reached`) nem declarar orçamento insuficiente (`budget_insufficient`) | Limiar único de 90% |
| Incerteza declarada (S2) | O intervalo final existe e `h ≤ d · (1 + ε)` | Limiar único de 90% |
| Exatidão | `|x̄ − r| ≤ d` | Meta `m = 95%` e tolerância `t = 93%` (§7.3) |

A meta de 95% da exatidão é o nível nominal declarado pelos próprios procedimentos. A tolerância de 93% e o limiar de 90% das outras duas taxas são escolhas de projeto, fixadas no contrato antes da rodada.

Os nomes seguem a distinção do VIM entre exatidão, precisão e incerteza: a semi-largura `h` é uma incerteza, e não uma precisão.

A **contenção** de `r` no intervalo final é um diagnóstico, e não um requisito. Um intervalo largo pode conter a referência mesmo quando a média final está fora da faixa de exatidão. Exemplo: na campanha 4, o intervalo *t* diagnóstico da regra da AsaPy contém `r`, mas o erro absoluto é 24,21 > 22,30.

A exatidão e a incerteza declarada dependem de `r`, que só existe no ambiente sintético. Numa campanha real, os dois eventos não podem ser verificados. Os dois requisitos servem para avaliar critérios em ambiente controlado, antes do uso real.

### 5.4 Limite de aceitação da incerteza declarada

O evento da incerteza declarada usa o mesmo limite de aceitação para todos os critérios: `h ≤ d · (1 + ε)`, e não `h ≤ d`. O fator `(1 + ε)` compensa uma assimetria entre os limiares de parada. Os critérios de limiar absoluto declaram `h = d`. Os de limiar relativo param com `h ≤ ε · x̄`, e esse limiar excede `d` quando `x̄ > r`. Com o limite `h ≤ d`, um critério relativo com a média exata poderia ser reprovado por efeito do próprio limiar de parada, e não por imprecisão.

**Proposição.** Considere um critério de limiar de parada relativo que terminou pela própria regra, com `h ≤ ε · x̄` e `ε > 0`. Se a exatidão é atendida, isto é, `|x̄ − r| ≤ d`, então `h ≤ d · (1 + ε)`.

**Demonstração.** Pela exatidão, `x̄ ≤ r + |x̄ − r| ≤ r + d = (1 + ε) · r`. Logo, `h ≤ ε · x̄ ≤ ε · (1 + ε) · r = d · (1 + ε)`.

Consequências:

- Pela contrapositiva, um critério relativo que falha no limite também falhou na exatidão.
- O limite é justo: ele é atingido quando `x̄ = (1 + ε) · r` e `h = ε · x̄`. Nenhum fator menor dá a mesma garantia.
- Para os critérios de limiar absoluto, `h = d < d · (1 + ε)`. O limite é sempre atendido quando há intervalo.
- O limite usa `d`, baseado em `r`, e não a média de cada campanha. Assim, ele é o mesmo para todos os critérios.
- O fator vem da definição dos limiares de parada, e não dos dados. Ele vale para qualquer `ε`. No combustível nominal, o limite é `h ≤ 22,75`.

**Direção inversa (registrada, não usada).** Um critério de limiar absoluto julgado por um limite relativo à média precisaria do fator `1 / (1 − ε)`: se a exatidão é atendida, `h = ε · r ≤ ε · x̄ / (1 − ε)`. Com `ε = 0,02`, o fator é cerca de 1,0204. A diferença entre os dois fatores é `ε² / (1 − ε)`, de segunda ordem em `ε`. A demonstração passo a passo e a conferência nas rodadas finais estão no Apêndice A da dissertação.

## 6. Correspondência com o ADEMP

A campanha principal de cada cenário é um estudo de simulação. O ADEMP (morris2019using) organiza esse estudo em cinco elementos: objetivos, mecanismo gerador dos dados, estimandos, métodos e medidas de desempenho. Aqui, os métodos são os critérios de parada, e a unidade repetida é a campanha. A metodologia não pede um documento de planejamento à parte: os campos do perfil, das fichas e do contrato fixam, juntos, cada elemento antes da rodada.

Um campo garante um elemento quando, sem ele, o elemento ficaria indefinido antes da rodada. O número entre parênteses é o do campo no formulário do artefato (§7). A última linha reúne os campos operacionais: eles organizam a decisão, delimitam a declaração final ou registram a rodada, mas não garantem nenhum elemento.

| Elemento do ADEMP | Perfil da campanha (A1) | Ficha do método (A2) | Contrato de evidência (A3) |
|---|---|---|---|
| Objetivos | Decisão apoiada (1); consequências da parada (6) | Objetivo terminal (3) | Requisitos de adequação (5) |
| Mecanismo gerador dos dados | Unidade amostral (3); condição da campanha (4) | Pressupostos (8) | Condições adversas (2); sensibilidade e favorecimento (14) |
| Estimando | Estimando (2) | — | Referência e suficiência (1) |
| Métodos | Orçamento (7); teto (8) | Identificação (1); papel experimental (2); parâmetros (4); compatibilidade preliminar (5); elegibilidade (6) | Candidatos elegíveis (3); parâmetros dos critérios (4); semântica terminal (9) |
| Medidas de desempenho | Meta de qualidade (5) | — | Preferências (6); precisão Monte Carlo (7); número de campanhas (8) |
| Operacional | Limites de domínio (9) | Família (7); garantia declarada (9); riscos conhecidos (10) | Estados da declaração (10); limites de transferência (11); expectativas prévias (12); emendas (13) |

Todo elemento é garantido por pelo menos dois artefatos. O número de repetições e a incerteza Monte Carlo das medidas, que a Tabela 1 de morris2019using pede declarar no planejamento, ficam no contrato, fixados antes da rodada. A correspondência não muda a ordem de decisão: o ADEMP organiza o desenho do estudo, e os *Gates* decidem.

## 7. Artefatos

A aplicação produz cinco artefatos. Três são preenchidos antes da rodada: o perfil da campanha (A1), as fichas dos métodos (A2) e o contrato de evidência (A3). Os outros dois saem da rodada: o registro de resultados (A4) e a declaração de adequação (A5).

### 7.1 Perfil da campanha (A1)

O perfil descreve a campanha antes da escolha de qualquer método. Tem 9 campos.

| # | Campo | Conteúdo | Exemplo-guia |
|---|---|---|---|
| 1 | Decisão apoiada | A decisão externa que a estimativa apoia, ou a declaração de que ela não existe. A falta de decisão é um resultado válido da caracterização e limita o alcance da conclusão | Nenhuma decisão aeronáutica real; a campanha serve para saber quando parar com a qualidade pedida e o menor custo |
| 2 | Estimando | A quantidade que a campanha estima. Outra quantidade além da média exige preencher os pontos de extensão | Combustível consumido num voo de 150 NM, sob a distribuição nominal das entradas |
| 3 | Unidade amostral | O que conta como uma observação | Uma execução do cenário, com as suas entradas e a sua semente |
| 4 | Condição da campanha | Entradas, amostragem e perturbações do modelo | Altitude uniforme em [10.000, 35.000] ft, velocidade uniforme em [350, 550] kt, Monte Carlo simples; vento normal de média zero e desvio-padrão de 20 kt; ruído lognormal com `σ = 0,03` |
| 5 | Meta de qualidade | A precisão pedida à estimativa | Semi-largura relativa de 2% da média, com intervalo de 95% |
| 6 | Consequências da parada | O que se perde ao parar cedo demais ou tarde demais. Os requisitos de adequação cobrem a primeira perda, e o custo cobre a segunda | Cedo: estimativa imprecisa ou intervalo pouco confiável. Tarde: execuções além do necessário |
| 7 | Orçamento | Mínimo e máximo de execuções, lote e unidade de custo | De 50 a 300 execuções, lotes de 5, custo em execuções realizadas |
| 8 | Teto | O que acontece quando o critério não para até o máximo. Parar pela própria regra não é o mesmo que ser adequado | O critério ainda é avaliado em 300; se não parar, a campanha recebe `n_max_reached` e guarda a estimativa e o intervalo observados |
| 9 | Limites de domínio | As condições em que a conclusão não vale sem avaliação própria | Outros cenários, outros desenhos amostrais e outro simulador |

### 7.2 Fichas dos métodos (A2)

Cada método avaliado, candidato ou comparador, tem uma ficha. Os 6 primeiros campos são usados na avaliação. Os 4 últimos descrevem o método e não entram em nenhuma regra.

| # | Campo | Conteúdo |
|---|---|---|
| 1 | Identificação | Rótulo do método e a sua fonte |
| 2 | Papel experimental | Candidato (`candidate`), referência de orçamento fixo (`fixed_budget_baseline`) ou comparador de diagnóstico (`diagnostic_baseline`). O papel não antecipa o resultado: termos como "recomendado" ou "preferido" são proibidos. Recomendações só aparecem na declaração de adequação |
| 3 | Objetivo terminal | A condição que o método tenta reconhecer para parar: precisão, estabilidade ou consumo do orçamento. Métodos com objetivos diferentes podem usar os mesmos dados, mas não são tratados como substitutos sem justificativa |
| 4 | Parâmetros | Valores, unidades e justificativa, fixados antes da rodada |
| 5 | Compatibilidade preliminar | Se os pressupostos do método são compatíveis com o perfil, antes de qualquer dado: compatível, incompatível ou incerta. Compatibilidade preliminar não é conclusão de adequação |
| 6 | Elegibilidade para a declaração de adequação | Se o método recebe declaração, contra que objetivo e por quê. Um método fora desse escopo continua na rodada e no registro de resultados, no papel declarado, sem estado de adequação artificial |
| 7 | Família | Família metodológica do método |
| 8 | Pressupostos | Que dados o método supõe. É o único campo descritivo que garante um elemento do ADEMP (mecanismo gerador dos dados) |
| 9 | Garantia declarada | Teórica, assintótica, empírica ou nenhuma |
| 10 | Riscos conhecidos | Riscos registrados nas fontes, ou "não declarado" |

Métodos do exemplo-guia:

| Métodos | Papel | Objetivo terminal | Elegível à declaração |
|---|---|---|---|
| C01, Naive, Confirmed | Candidato | Precisão relativa | Sim |
| C03 a C08 | Candidato | Precisão absoluta | Sim |
| AsaPy | Comparador de diagnóstico | Estabilidade da média e do desvio-padrão | Não (prática atual) |
| Fixed | Referência de orçamento fixo | Consumir `n_max` execuções | Não |
| C02 | Candidato | Precisão relativa | Sim, mas incompatível com o perfil |

- **C02 fora das rodadas finais.** A ficha o declara incompatível com o perfil, por orçamento. A constante crítica 3,45 exige cerca de 743 execuções na condição nominal: `n ≈ (3,45 · s / (0,02 · r))²`. A exigência passa do teto nas três condições. O motivo vem da fórmula do método, não do desempenho observado. A implementação continua no HaltSim. Com a exclusão, o exemplo-guia avalia 11 métodos.
- **AsaPy.** A regra da AsaPy (`basic_stop`, dantas2024asapy) representa a prática atual. Ela é julgada pelos mesmos requisitos dos candidatos, mas não é elegível à declaração. As rodadas finais usam a regra real da biblioteca, reimplementada no HaltSim: comparação estrita, sem mínimo de execuções, limiar de 0,02 e lote de 5. A variante antiga, inspirada na AsaPy, chama-se AsaPy-i.
- **Naive e Confirmed** são regras do HaltSim, e não da literatura, e entram como candidatos.
- **Fixed** sempre usa `n_max` execuções e é a base de comparação do custo no registro de resultados.

### 7.3 Contrato de evidência (A3)

O contrato fixa, antes da campanha principal, tudo o que decide o resultado. Ele é preparado na Etapa 3, pode ser revisado depois do piloto e é congelado no *Gate* 3.

**Quatro classes.** Os itens do contrato se dividem em quatro classes. Cada classe responde a uma pergunta, nesta ordem:

| Classe | Pergunta | O que faz |
|---|---|---|
| Verificações técnicas | Posso confiar nos dados desta rodada? | Decidem se a rodada vale. Exemplos: configuração resolvida, esquemas válidos, sementes identificadas, pareamento entre métodos, duplicatas e ausências contadas. Uma falha técnica afeta a validade da rodada e não é atribuída ao candidato como falha estatística |
| Requisitos de adequação | O candidato atende à campanha? | Decidem o estado do candidato. Cada um tem evento, limite de aceitação e regra de julgamento (§5.3) |
| Preferências | Entre os candidatos que atendem, qual é melhor? | Escolhem só entre os adequados. Na instância da média, a preferência é o custo |
| Diagnósticos | Por que o candidato se comportou assim? | Explicam sem decidir. Nas rodadas finais: a contenção da referência no intervalo final, a disponibilidade do intervalo e a distribuição dos estados terminais. Um diagnóstico só decide a declaração se for promovido a requisito antes da rodada |

Os valores numéricos, como `ε`, as metas e as tolerâncias, são escolhas de projeto. Cada aplicação fixa os seus no contrato, com justificativa, antes da rodada (siepe2024simulation).

**Itens de núcleo.** O contrato tem 14 itens de núcleo. Eles entram numa regra de decisão ou fixam a decisão antes da rodada. A coluna "#" é o número do campo no formulário. A coluna "Código" liga o item à configuração e ao código do HaltSim.

| # | Código | Item | Conteúdo | Exemplo-guia |
|---|---|---|---|---|
| 1 | U01 | Referência e suficiência | Como `r` é obtida e quando ela basta: tipo, método, tamanho, semente, incerteza, critério de suficiência e limitações. A referência não é o valor verdadeiro | Empírica: `r = 1.115,08`, 171.312 execuções de sementes próprias, semi-largura relativa de 0,0983% a 99%, abaixo do critério de 0,1% |
| 2 | U03 | Condições adversas | Perturbações que testam um pressuposto dos critérios: intervenção, intensidade e pressuposto testado. Definidas antes da rodada, nunca a partir dos resultados | Cauda pesada (normalidade): vento de proa `N(−200, 30)` kt em 5% dos voos, teto de 800. Dependência (independência): fator do dia lognormal com `σ = 0,05`, comum a blocos de 25 execuções, teto de 300 |
| 3 | U04 | Candidatos elegíveis | Métodos no escopo da declaração de adequação, com o motivo | Os 9 candidatos. AsaPy e Fixed fora, como comparadores; C02 fora, por incompatibilidade com o perfil |
| 4 | U06 | Parâmetros dos critérios | Valores, unidades e justificativa | Nível de 95%. Limiar relativo: 2% da média. Limiar absoluto: `d = 22,30`, início em 50 execuções (51 no C05 e no C06). Confirmed: duas confirmações. AsaPy: regra real, limiar de 0,02, comparação estrita, sem mínimo |
| 5 | U10 | Requisitos de adequação | Evento, limite de aceitação, regra de julgamento e intervalo da taxa, os mesmos para todos os métodos | Os três da §5.3. Unidade de análise: a campanha. Cada taxa julgada pelo intervalo de Wilson bilateral de 95% |
| 6 | U11 | Preferências | Métrica de custo, regra de seleção, regra de empate e diferença material `δ` | Custo realizado, em execuções. Vence o menor custo médio; só um custo idêntico empata; `δ = 0` |
| 7 | U13 | Precisão Monte Carlo | Intervalo ou erro-padrão de cada medida e forma de relato | Taxas: Wilson de 95%. Médias de custo, de erro contra `r` e de economia: intervalo *t* de 95%. Diferenças de custo: *t* pareado de 95%. Medianas e quantis: só descritos |
| 8 | U14 | Número de campanhas | Número de campanhas de cada método em cada condição, com a regra que o define (§10) | 2.540, por cálculo exato do intervalo de Wilson |
| 9 | U19 | Semântica terminal | O que acontece no último *checkpoint* e quando não há intervalo: ordem dos eventos no *checkpoint*, estado no teto e intervalo ausente. A ordem muda motivos de parada e taxas; por isso, é implementada e testada de forma determinística | O critério ainda é avaliado no teto. Sem parada: `n_max_reached`. Pedido que não cabe no orçamento: `budget_insufficient`. Ausência de intervalo registrada como ausência, nunca como `h = 0` |
| 10 | U20 | Estados da declaração | Estados possíveis, ordem das perguntas e ação ligada a cada estado (§7.5) | Os 9 candidatos formam um só conjunto de comparação. A falha conclusiva vence o inconclusivo. Exatidão atendida com tolerância leva a "adequado", com ressalva |
| 11 | U24 | Limites de transferência | Condições em que a conclusão não vale | O consumo é métrica do ambiente sintético. A conclusão não vale para o ASA e a AsaPy originais, outros modelos, outras intensidades das condições adversas, outros lotes ou outro teto |
| 12 | U26 | Expectativas prévias | Resultado esperado por candidato e condição e motivo de cada limiar, registrados antes da rodada (siepe2024simulation). Não decidem nada: mostram, depois, o que a rodada confirmou ou contrariou | Esperava-se C01, Naive e Confirmed adequados e C04 inadequado. 95% é o nível nominal; 90% e 93% são escolhas de projeto |
| 13 | U27 | Emendas | Mudanças feitas depois de um piloto, cada uma com motivo, registradas antes da campanha principal | 13 emendas depois do piloto e uma troca de termos. As rodadas finais acrescentaram duas: a regra real da AsaPy e referências com sementes novas |
| 14 | U28 | Sensibilidade e favorecimento | Plano de sensibilidade, ou limitação declarada, e checagem de que as condições não favorecem um método | Sem plano de sensibilidade; limitação declarada. Condições adversas escolhidas sem rodar os critérios, um pressuposto por condição, comparador da prática atual fixado antes |

No exemplo-guia, o contrato deixou sete escolhas abertas para o *Gate* 3, como os valores herdados do piloto e a vitória do menor custo médio. O autor as fechou antes de congelar o contrato. O registro está no [A3 da campanha principal](../methodology/fuel-route/a3-campanha-principal.md), §2, base do A3 das rodadas finais ([*Gate* 3 das rodadas finais](decisions/2026-10-30-gate3-rodadas-finais.md)).

**Itens de conferência.** Outros 13 itens configuram a rodada ou garantem a sua rastreabilidade. Eles ficam fora do formulário.

| Código | Item | Conteúdo mínimo |
|---|---|---|
| U02 | Condição nominal | Cenário, entradas, amostragem, orçamento e função |
| U05 | Papéis neutros | Papel de cada método fora do escopo da declaração |
| U07 | Lote e *checkpoints* | Tamanho do lote e *checkpoints* elegíveis, tirados dos parâmetros das fichas |
| U08 | Sementes | Política de sementes e ramo novo da campanha principal; nunca reutilizar planos de piloto |
| U09 | Verificações técnicas | Lista das verificações e tolerâncias numéricas. As tolerâncias ficam registradas, mas nenhuma rodada nova foi comparada com elas |
| U15 | Modo de avaliação | Parada operacional ou *replay*; condições de validade do *replay* (§9) |
| U16 | Semântica de custo | Unidade, `cost_status`, base de comparação e denominador |
| U17 | Falhas e exclusões | Execuções ausentes, inválidas e duplicadas, exceções, novas tentativas, `source_exhausted`, `failed` e `n_max_reached` |
| U18 | *Outliers* | Regra prospectiva e preservação dos excluídos |
| U21 | Proveniência | Configuração, esquemas, manifesto, versões, *hashes* e ambiente computacional |
| U22 | *Commit* limpo | *Commit* identificado e árvore de trabalho limpa |
| U23 | Pacote de reprodução | Pacote congelado antes da campanha (§11) |
| U25 | Versão congelada do contrato | Identificador e *hash* |

Os códigos U12 (diagnósticos) e U29 (avaliação da metodologia) não são mais usados. Os diagnósticos ficam na classe própria. A avaliação da metodologia saiu do contrato com a antiga Etapa 7.

**Regra de julgamento com meta e tolerância.** Com um número finito de campanhas, a taxa observada é uma estimativa da taxa verdadeira do critério. A metodologia julga cada taxa pelo intervalo de Wilson bilateral de 95%, com limite inferior `L` e limite superior `U`.

- A taxa de conclusão e a incerteza declarada usam um limiar único `ℓ = 90%`. O requisito é atendido se `L ≥ ℓ`, falha se `U < ℓ` e é inconclusivo nos demais casos.
- A exatidão usa uma meta `m = 95%` e uma tolerância `t = 93%`, com `t < m`. O julgamento tem quatro resultados, três conclusivos e um inconclusivo:

| Resultado | Condição | Leitura |
|---|---|---|
| Atende | `U ≥ m` e `L ≥ t` | O intervalo alcança a meta e fica acima da tolerância |
| Atende com tolerância | `L ≥ t` e `U < m` | O intervalo fica todo entre a tolerância e a meta |
| Falha | `U < m` e `L < t` | O intervalo desce abaixo da tolerância e não alcança a meta |
| Inconclusivo | `L < t` e `U ≥ m` | O intervalo cobre a tolerância e a meta ao mesmo tempo |

O resultado inconclusivo exige um intervalo mais largo que `m − t = 2` pontos percentuais. Por isso, o contrato fixa o número de campanhas para que `U − L` fique abaixo desse valor (item 8). Se o caso inconclusivo ocorrer mesmo assim, o requisito não é julgável, e a declaração segue a regra de suficiência (§7.5). Não se arredonda para decidir.

Exemplos com 2.540 campanhas e `z = 1,96`: 2.413 campanhas exatas (95,0%) dão `[94,08%; 95,78%]`, e a exatidão é atendida; 2.388 (94,0%) dão `[93,03%; 94,87%]`, atendida com tolerância; 2.362 (93,0%) dão `[91,93%; 93,92%]`, falha.

A faixa de tolerância vem da seleção de sistemas com restrição estocástica (andradottir2010fully). Nela, o decisor fixa uma faixa em torno do limite da restrição, dentro da qual aceita declarar o sistema tanto viável quanto inviável. A faixa pode ficar toda de um lado do limite, e a restrição pode ser sobre uma probabilidade. Aqui, a faixa fica abaixo da meta, entre `t` e `m`. A metodologia muda duas coisas: julga a taxa pelo intervalo de Wilson, com número fixo de campanhas, em vez do procedimento sequencial da fonte; e admite o resultado inconclusivo, que esse procedimento não tem.

Na declaração de adequação, a exatidão atendida com tolerância conta como atendida, e o candidato pode ser declarado adequado. A declaração registra nas limitações a ressalva "exatidão entre 93% e 95%, abaixo do nível nominal". A ressalva não muda o estado nem pesa na escolha entre os adequados.

**Wilson e tolerância tratam incertezas diferentes.**

- O **intervalo de Wilson** trata a incerteza da *avaliação*: uma taxa medida em 2.540 campanhas mudaria um pouco em outra rodada, com outras sementes. Essa incerteza diminui quando o número de campanhas cresce.
- A **tolerância** trata uma propriedade do *critério*: com poucas execuções, a cobertura real de uma regra sequencial costuma ficar abaixo do nível nominal (kawai2026sequential). A tolerância declara quanto abaixo do nominal ainda se aceita. Essa diferença não diminui com mais campanhas.

**Taxa muito acima da meta.** A regra olha só para baixo: uma taxa muito acima da meta também atende. Uma cobertura muito acima do nível nominal pode indicar amostragem a mais. Na instância da média, esse gasto aparece no custo, que decide entre os adequados, e não muda o estado da declaração.

### 7.4 Registro de resultados (A4)

O registro guarda, para cada condição e cada método, o que a rodada produziu. Ele tem três partes: os dados brutos e derivados, o manifesto com a proveniência e um resumo curto. O resumo não substitui os dados estruturados. Uma divergência não resolvida entre dados, manifesto e resumo impede a declaração de adequação.

Para cada condição e cada método, o registro guarda:

- as campanhas planejadas, realizadas, válidas, inválidas, ausentes, duplicadas e repetidas;
- as verificações técnicas atendidas ou violadas;
- o resultado de cada requisito de adequação: atende, atende com tolerância, falha ou inconclusivo;
- a incerteza Monte Carlo das medidas principais;
- a referência, o erro contra a referência e a limitação da referência;
- a distribuição do tamanho final, e não só a média;
- o estado terminal de cada campanha, inclusive `n_max_reached` e `budget_insufficient`;
- o custo e a sua dispersão;
- as falhas e os desvios do protocolo;
- os diagnósticos;
- a ligação entre dados brutos, derivados e resumo.

Toda medida de custo declara a unidade, o tipo (`cost_status`: `realized` ou `virtual`) e a base de comparação. Nas rodadas finais, o custo é contado em execuções realizadas, porque elas usam parada operacional. A base de comparação do custo é o Fixed, com o `n_max` da condição. No *replay*, o número de execuções usadas é custo virtual.

Os comparadores (AsaPy e Fixed) ficam no registro, fora da declaração. Como não declaram intervalo final, a sua taxa de incerteza declarada é zero.

### 7.5 Declaração de adequação (A5)

A declaração diz, para cada candidato elegível e cada condição avaliada, se o candidato serve à campanha. Há no máximo uma declaração por candidato, condição e versão congelada do contrato. Uma rodada produz várias declarações, e nenhuma delas é um estado global da rodada.

**Estados.**

| Estado | Nome no código |
|---|---|
| Adequado sob as condições avaliadas | `adequado_sob_condicoes_avaliadas` |
| Inadequado sob as condições avaliadas | `inadequado_sob_condicoes_avaliadas` |
| Evidência insuficiente | `evidencia_insuficiente` |
| Incompatível com o perfil | `incompativel_com_perfil` |

"Incompatível com o perfil" vem do perfil, do objetivo terminal ou dos pressupostos do método, e não de desempenho ruim. Os comparadores não recebem estado e ficam só no registro de resultados.

**Campos.** Cada declaração tem 12 campos:

1. candidato, versão e papel;
2. objetivo terminal e elegibilidade;
3. perfil da campanha;
4. condição completa;
5. versão congelada do contrato;
6. estado;
7. requisitos de adequação;
8. evidência observada e incerteza;
9. custo;
10. limitações, inclusive a ressalva automática de tolerância;
11. condições em que a conclusão não vale;
12. ação recomendada.

**Regra da declaração.** As perguntas são feitas nesta ordem. A primeira resposta "não" define o estado e a ação recomendada. A ação sai do estado por um mapa fixo, sem julgamento humano. Isso evita decidir depois de ver os resultados (pawel2024pitfalls, Tabela 1, E5 e R1).

| # | Pergunta, nesta ordem | Se a resposta for "não", o candidato recebe | Ação recomendada |
|---|---|---|---|
| 1 | O método está no escopo da declaração? | Nenhuma declaração; fica no registro de resultados, no papel declarado | — |
| 2 | É compatível com o perfil, o objetivo e os pressupostos da campanha? | Incompatível com o perfil | Rejeitar, para este perfil |
| 3 | Posso confiar nos dados desta rodada? | Nenhuma declaração: a combinação é tecnicamente inválida, e a falha não é atribuída ao candidato | — |
| 4 | A evidência permite julgar todos os requisitos? | Evidência insuficiente, com a causa, a menos que outro requisito falhe de forma conclusiva | Investigar |
| 5 | O candidato atende à campanha, isto é, a todos os requisitos de adequação? | Inadequado sob as condições avaliadas | Rejeitar, para este perfil |
| — | Respondeu "sim" a todas | Adequado sob as condições avaliadas, com ressalva automática se algum requisito foi atendido com tolerância | Adotar, sob as condições avaliadas |

**Exceção: a falha conclusiva vence o inconclusivo.** Na pergunta 4, se um requisito é inconclusivo, mas outro falha de forma conclusiva, o estado é "inadequado", e o motivo cita os dois requisitos. Nenhuma evidência a mais sobre o requisito inconclusivo tornaria o candidato adequado, porque a falha já impede esse estado. A exceção vale só entre requisitos de adequação. Quando a referência ou as campanhas não permitem julgar nenhum requisito, a pergunta 4 continua antes da 5.

**Seleção entre os adequados.** As preferências comparam só os candidatos adequados. Um candidato só é recomendado sob uma diferença material fixada antes da rodada. Sem ela, a declaração preserva o empate, a equivalência prática ou a fronteira de compromissos. No exemplo-guia, vence o candidato adequado de menor custo médio, com `δ = 0`, e só um custo médio idêntico empata. Com `δ = 0`, a regra não usa a incerteza do custo. O intervalo pareado de cada diferença é relatado como informação.

**A regra no exemplo-guia.** Dos 12 métodos com ficha, a AsaPy e o Fixed são comparadores e não recebem declaração (pergunta 1). O C02 é incompatível com o perfil (pergunta 2). Os 9 restantes passam pelas verificações técnicas e têm evidência suficiente para julgar os três requisitos (perguntas 3 e 4). O C04 falha nos três requisitos e é inadequado (pergunta 5). Os outros 8 são adequados, sem ressalva. Entre os 8, o C07 tem o menor custo médio, 231,39 execuções, e é o recomendado.

## 8. Processo operacional e *Gates*

**Etapa 1 — Caracterizar a campanha.** O usuário preenche o perfil (§7.1). Nenhum método é escolhido nesta etapa.

*Gate* 1 — perfil suficiente. Pergunta: o perfil basta para escolher os métodos? O perfil basta quando declara:

- a unidade amostral, isto é, como as observações nascem dentro da campanha;
- o estimando;
- a decisão externa apoiada, ou a declaração de que ela não existe;
- a meta de qualidade;
- a condição da campanha;
- o modo de avaliação;
- o orçamento, o lote, os *checkpoints* e a conduta no teto;
- a unidade de custo;
- a consequência de parar cedo;
- os limites de domínio.

Se não basta, o perfil é completado antes da escolha dos candidatos.

**Etapa 2 — Classificar os métodos.** O usuário preenche uma ficha por método (§7.2), a partir do *survey* (nunes2026stopping) e das fontes primárias. O mapa prático do *survey* orienta a triagem, mas não substitui a leitura dos métodos nem a avaliação experimental.

*Gate* 2 — comparabilidade e elegibilidade. Pergunta: os candidatos têm papel e elegibilidade definidos e são comparáveis? O *Gate* 2 segue esta ordem para cada método:

1. identificar o papel;
2. identificar o objetivo terminal;
3. definir se o método entra no escopo da declaração de adequação;
4. para o método no escopo, verificar a compatibilidade preliminar com o perfil;
5. resolver a incerteza de compatibilidade, ou registrá-la no contrato como hipótese avaliável;
6. formar o conjunto de comparação;
7. manter os métodos fora do escopo no registro de resultados, como comparadores.

Candidatos entram no mesmo conjunto de comparação só quando:

1. perseguem o mesmo objetivo terminal, ou objetivos justificadamente comparáveis;
2. produzem a mesma classe de saída;
3. operam sob o mesmo teto de custo, ou têm custo normalizável;
4. podem ser julgados pelos mesmos requisitos de adequação;
5. têm identificadas as diferenças de aquisição, estimador e regra de parada.

O HaltSim confere a condição 1. O usuário confere as condições 2 a 5 e registra a conferência na ficha. No exemplo-guia, os 9 candidatos formam um só conjunto de comparação, e a família de cada critério fica como informação.

**Etapa 3 — Preparar o contrato.** O usuário preenche o contrato de evidência (§7.3) e separa os itens nas quatro classes. O contrato ainda não está congelado: o piloto da Etapa 4 pode revisá-lo.

**Etapa 4 — Executar a avaliação.** A etapa tem duas fases, separadas pelo *Gate* 3.

- **Piloto:** verifica a implementação e os esquemas de dados, mede tempo e recursos, estima a variabilidade para o orçamento e detecta falhas numéricas e de proveniência. Os resultados do piloto podem fundamentar uma revisão do contrato, registrada como emenda, mas não sustentam alegações finais.
- ***Gate* 3 — contrato congelável.** Pergunta: o contrato está completo, sem depender de resultados? Se está, o contrato é congelado. O *Gate* confere que os itens estão preenchidos e faz checagens calculadas em cinco deles: referência e suficiência (U01), parâmetros dos critérios (U06), sementes (U08), número de campanhas (U14) e expectativas prévias (U26). A aprovação grava o nome de quem aprovou e a versão congelada do contrato.
- **Campanha principal:** roda depois do congelamento, com *commit* identificado e árvore de trabalho limpa. Os dados brutos ficam imutáveis, e os desvios são registrados. Métricas, exclusões e regras não mudam depois de vistos os resultados. Parâmetros não são recalibrados sem um contrato novo.

**Etapa 5 — Registrar os resultados e declarar a adequação.** O registro de resultados é produzido para cada condição e cada método (§7.4). A declaração segue a regra da §7.5.

**Etapa 6 — Avaliar a aplicabilidade externa.** Só ocorre quando há um caso externo, depois da declaração. Ela verifica a compatibilidade do caso externo, adapta a coleta sem mudar o critério em silêncio, mede o custo real quando possível e reavalia a adequação, sem presumi-la. Nenhum resultado do ambiente sintético sustenta, sozinho, transferência para o ASA, a AsaPy ou outro domínio. Na dissertação, a Etapa 6 corresponde à réplica no ASA, nos três cenários.

## 9. Modos de avaliação: *replay* e parada operacional

Os dois modos diferem no que o custo mede. Os nomes coincidem com os valores de `evaluation_mode` no HaltSim.

- **Parada operacional (`operational_stop`):** a coleta termina de fato quando o critério chega a um estado terminal. O modo mede o **custo realizado**: as execuções que o critério de fato consumiu. Ele não observa o que aconteceria depois da parada.
- ***Replay* (`replay`):** a campanha roda até o teto e grava a trajetória, *checkpoint* a *checkpoint*. Depois, para cada critério, recupera-se o primeiro *checkpoint* em que ele teria parado. O modo permite comparar todos os critérios, de forma pareada, sobre a mesma trajetória. Ele mede o **custo virtual**: o número de execuções que o critério teria usado. Ele não demonstra redução realizada de tempo ou de execuções.

**Condições de validade.** Os dois modos dão o mesmo tamanho final e a mesma estimativa quando duas condições valem:

1. **O critério é um tempo de parada:** a decisão de parar em `n` usa só a informação disponível até `n` (durrett2019probability, §4.2, p. 191).
2. **O critério não altera a trajetória:** os dois modos consomem prefixos da mesma sequência de execuções. Nenhum critério muda as entradas, as sementes ou a ordem das execuções (yang2021heuristic, §5.4).

Se uma das condições falhar, o *replay* não representa a parada operacional. No HaltSim, um teste automatizado confere que o *replay* dá o mesmo resultado que a parada operacional para todos os procedimentos compostos.

**Pareamento por números aleatórios comuns.** Rodar todos os critérios sobre a mesma sequência de execuções reduz a variância da diferença entre critérios. O pareamento vale nos dois modos. Na parada operacional, cada critério roda sobre o mesmo plano e os mesmos fluxos de números aleatórios da campanha. No *replay*, todos leem a mesma trajetória gravada.

**Modo usado na dissertação.** Nas rodadas finais, o HaltSim usou parada operacional, com custo realizado. No ASA, cada campanha executou `n_max` inteiro, e os critérios rodaram depois, por *replay*, com custo virtual.

## 10. Incerteza Monte Carlo, número de campanhas e referência

As taxas dos requisitos de adequação e a taxa de `n_max_reached` são estimativas Monte Carlo. Médias de custo e de erro também têm incerteza. O contrato define a métrica principal cuja incerteza é controlada, o intervalo ou o erro-padrão usado, a precisão Monte Carlo desejada, o número inicial de campanhas, a regra de expansão, se houver, e o limite computacional. O HaltSim não declara evidência insuficiente quando o limite computacional impede a conclusão: esse caso fica com quem aplica a metodologia.

**Número de campanhas.** O número vem de um cálculo exato do intervalo de Wilson. Ele deve cumprir duas condições:

1. o resultado inconclusivo não pode ocorrer;
2. a largura do intervalo de 95% deve ficar menor que `m − t` em toda a faixa de taxas entre `t` e `m`.

Com `t = 93%` e `m = 95%`, a primeira condição vale a partir de 2.146 campanhas, e a segunda a partir de 2.505. O contrato fixa 2.540 campanhas por condição e método. Com 2.540 campanhas, a taxa de conclusão e a taxa de incerteza declarada têm intervalo de Wilson com semi-largura de cerca de 1,2 ponto percentual.

O ponto de partida é a fórmula de morris2019using (eq. 1): `n_campanhas = p · (1 − p) / EP²`. Para a regra com meta e tolerância, `EP ≤ (m − t) / (2 × 1,96)`. Com `p = 0,95` e `m − t = 2` pontos, `EP ≈ 0,0051` e `n_campanhas ≈ 1.825`. A fórmula usa a aproximação normal e exige escolher `p`. O cálculo exato dispensa essa escolha, e por isso a metodologia o usa. Com 1.825 campanhas, a largura do intervalo de Wilson em 93% é de 2,35 pontos percentuais, acima de `m − t`.

**Referências.** A referência pode ser:

- **analítica:** a quantidade é conhecida por construção;
- **numérica:** aproximação de alta precisão, com incerteza quantificada;
- **empírica:** vem de uma campanha de alta amostragem.

Sem referência, só critérios internos podem ser avaliados. O contrato define, para a referência: o estimando; o método, o tamanho e a semente; a incerteza; o critério de suficiência, fixado antes; o uso da estimativa pontual; o efeito da incerteza sobre o erro, a contenção e a decisão; a necessidade de referências independentes; e as limitações. Uma referência empírica não é chamada de "valor verdadeiro".

Nas rodadas finais, cada saída tem uma referência empírica Monte Carlo própria, independente das campanhas avaliadas. Todas seguem a mesma regra: uma rodada preliminar de 10.000 execuções, o tamanho final fixado antes e a meta de semi-largura relativa de 0,1% a 99%.

**Referência mais precisa que o critério.** A referência precisa ser mais precisa que a incerteza que o critério declara. Sem isso, a exatidão do critério não é julgável. No combustível, a semi-largura relativa da referência é de 0,1% a 99%, e a semi-largura alvo dos critérios é de 2% de `r`, 20 vezes maior. A regra vale para qualquer instância: ela faz parte do ponto de extensão da referência.

**Extensões sucessivas da referência.** Enquanto a referência de uma condição não atinge a meta, o executor faz uma nova extensão:

1. calcula o tamanho planejado com a amostra acumulada;
2. continua os mesmos fluxos de números aleatórios da rodada até esse tamanho;
3. avalia a meta de novo.

Cada extensão fica registrada com manifesto próprio. A regra tem um limite: estender até atingir a precisão também é uma regra de parada sequencial, e a cobertura de 99% do intervalo da referência não é garantida. O relatório de verificação de cada extensão registra essa ressalva. Nas rodadas finais do combustível, só a referência da cauda pesada precisou de extensões: duas, de 415.787 para 450.582 e depois para 451.955 execuções.

**Referência da condição de dependência.** Na referência, cada execução sorteia o seu próprio fator do dia (`reference_block_size = 1`). A campanha continua com blocos de 25 execuções. O fator do dia é multiplicativo e tem média 1. Por isso, a média da resposta é a mesma com blocos ou sem blocos, e só o cálculo da precisão muda. Com blocos de 25, o efeito de desenho é 3,3: a fórmula de amostras independentes subestimaria a semi-largura em `√3,3 ≈ 1,82` vez. Com a escolha, a regra da referência é a mesma nas três condições. Uma condição de dependência em que o fator não seja multiplicativo com média 1 exige outra análise.

## 11. Proveniência e reprodutibilidade

A metodologia exige **reprodutibilidade por versão**: configuração, código e instruções ficam numa revisão identificada. No HaltSim, o congelamento do contrato recusa uma árvore de trabalho com mudanças não registradas. A rodada não a recusa: ela grava o estado da árvore e, se houver, o *patch* das mudanças.

**Registro de cada rodada.** O manifesto registra: identificador e data; *commit* e estado da árvore de trabalho; *hashes* de código, configuração e dados; as versões do Python e do NumPy; cenário e modelos; candidatos, versões, papéis e parâmetros; política de sementes; campanhas planejadas e realizadas; arquivos produzidos; falhas, novas tentativas e desvios; relação entre brutos e derivados; e o comando executável. O manifesto não tem campo para o sistema operacional.

**Auditabilidade e repetibilidade.**

- **Auditabilidade:** é possível determinar exatamente o que foi executado, mesmo que a reconstrução dependa de *commit*, *patch* e *hashes*.
- **Repetibilidade:** a mesma equipe executa de novo, com o mesmo código, configuração, ambiente e sementes.

**Pacotes.** A campanha principal produz dois pacotes, identificados por SHA-256.

- **Pacote pré-execução:** congelado antes da campanha. No HaltSim, o congelamento grava a configuração, o perfil, as fichas e o contrato em Markdown e o manifesto. Os comandos de instalação e execução, a estimativa de recursos, as fórmulas e as tolerâncias numéricas ficam num documento escrito à mão (`methodology/fuel-route/pacote-pre-execucao.md`).
- **Pacote pós-resultados:** referencia o pacote pré-execução e acrescenta dados brutos e derivados, manifesto, registro de resultados, declarações de adequação, falhas, desvios e relatório de verificação.

**Comparação entre rodadas.** A metodologia prevê comparar uma nova rodada com a original em três grupos de campos: campos exatos (planos, sementes, identificadores, contagens, motivos de parada e estados); campos numéricos, com as tolerâncias numéricas congeladas no contrato; e metadados variáveis (horários, nome da máquina, caminhos e tempo de execução). O HaltSim guarda as tolerâncias, mas não tem um comparador de rodadas que as use. *Hashes* mostram a integridade dos bytes, não a reprodução.

## 12. Alcance fora da média escalar

A base é a leitura integral dos 54 estudos primários do *survey*, que somam 95 contribuições nas cinco famílias, com uma ficha de leitura por estudo. A análise completa está no Cap. 4 da dissertação, seção "Alcance: núcleo e pontos de extensão". Exemplos do conteúdo dos pontos de extensão em outras famílias:

| Ponto de extensão | Outras famílias (exemplos) |
|---|---|
| Evento por campanha | Decisão discreta: a melhor alternativa, ou uma a até `δ` dela. Risco: perda realizada ou *regret* contra o oráculo, um valor contínuo. Estado operacional: um evento por saída. Recursos: lacuna ou erro relativo até `δ` |
| Referência | Ordem verdadeira das alternativas; tamanho ótimo `n*` do oráculo; ótimo, função ou evento raro; estado verdadeiro, quase nunca observável |
| Regra de julgamento | Risco: média com intervalo *t*, com a mesma lógica nos limites. Estado operacional: meta vinda da aplicação, com julgamento nos dois sentidos. Regra de agregação entre componentes |
| Custo | Risco: custo amostral dentro do objetivo (risco = perda + custo). Recursos: tempo ou transmissões, com custo diferente por amostra |
| Incerteza declarada | Não se aplica em 16 dos 24 estudos das famílias 2 a 5; nenhum procedimento da família de risco ou perda declara intervalo |
| Geração das observações | Corrida longa em regime estacionário; dependência AR(1) ou de Markov; alocação ou aquisição que depende das respostas anteriores |

Teste de generalidade: os 14 itens do contrato foram preenchidos para o exemplo-guia e para uma campanha hipotética de outra família, o quantil de 95% do tempo de espera numa fila, com um procedimento como o Sequest (alexopoulos2019sequest). Só mudam os itens ligados a quatro pontos: referência, evento por campanha, custo e geração das observações.

Em resumo, as Etapas 4 e 6, as verificações técnicas e os diagnósticos se mantêm para qualquer família. Só a incerteza declarada e o evento de exatidão contra `r` são específicos da média escalar. As demais partes se adaptam conforme a família. A fronteira do escopo não está no estimando: ela está na razão terminal e na forma da garantia.

## 13. HaltSim

O HaltSim é a instanciação da metodologia em *software*. Ele executa campanhas, aplica os critérios de parada e grava os resultados com proveniência. O HaltSim não é uma ponte para o ASA e não tem como objetivo conectar-se a ele.

O HaltSim implementa os contratos de que a metodologia precisa, e não funções especulativas. Para a campanha principal, ele precisa de 13 contratos, em três blocos:

- **entrada:** perfis e configurações explícitos; métodos com papéis neutros e elegibilidade para a declaração de adequação; referências identificadas; campanhas repetidas e sementes;
- **execução:** critérios com evidência auditável em cada *checkpoint*; execução em lotes; teto e `n_max_reached`; modo de avaliação registrado;
- **relato:** resultados brutos e agregados; verificações técnicas e requisitos de adequação separados; custo virtual separado do realizado; manifesto da rodada; relato por requisito, sem escore universal.

A implementação só cresce quando o protocolo exige. A arquitetura e os comandos estão no [README](../README.md).

**Subcomandos do módulo `study/`.** Quatro formam o fluxo da campanha principal:

- `study-reference` roda a referência `r` de cada condição: a rodada preliminar, o tamanho final e as extensões sucessivas;
- `study-campaign` roda todos os métodos sobre as mesmas execuções de cada campanha, com parada operacional e custo realizado;
- `study-resume` continua uma rodada interrompida com a configuração gravada e recusa código diferente do código da primeira tentativa;
- `study-evaluate` calcula a taxa de conclusão, a incerteza declarada, a exatidão, os diagnósticos, o custo, a declaração de adequação e a seleção condicional.

Os outros três são `study-set-reference`, `study-asa-reference` e `study-replay`.

**Código e esta descrição.** Desde 09/11/2026, o código segue este documento (branch `refactor/codigo-metodologia-v1`):

- o esquema dos formulários (`study/protocol_schema.py`) e o assistente (`study_app/`) usam o perfil com 9 campos, as fichas com 10, o contrato sem U12 e os nomes da §7, como a tela "T2 Fichas";
- a avaliação da metodologia é relatada como avaliação da pesquisa, e não como item U29 do contrato;
- o congelamento grava o *hash* deste documento (`REPOSITORY_FILES`).

Ficam como estão, porque são registros ou identificadores:

- os contratos congelados e as declarações das rodadas (`methodology/<cenário>/a3-*.md` e `a5-*.md`), que chamam a avaliação da metodologia de U29;
- os identificadores de código e de configuração, como `eligible_for_a5`, `evaluated_condition` e `cap_and_fallback`.

Um estudo do assistente criado antes de 09/11/2026 não abre com o código atual, porque o registro tem os campos antigos. Ele é reproduzido no *commit* gravado no seu congelamento, como pede a reprodutibilidade por versão (§11).

## 14. Mudanças em relação à v0.3

Nenhuma regra de decisão, parâmetro, configuração ou resultado muda. As mudanças são de descrição: o texto foi enxugado e passou a descrever o que o código faz.

| Na v0.3 | Neste documento | Origem |
|---|---|---|
| Sete etapas; Etapa 7 avalia a própria metodologia | Seis etapas. A comparação com a prática atual e a ablação viraram avaliação da pesquisa | D1 |
| Etapa 3 "Congelar o contrato"; *Gate* 3 antes da Etapa 4 | Etapa 3 "Preparar o contrato"; o *Gate* 3 fica entre o piloto e a campanha principal e congela o contrato | Alinhamento |
| Etapa 5 "Produzir A4 e avaliar A5" | Etapa 5 "Registrar os resultados e declarar a adequação" | Alinhamento |
| 14 princípios | 6 princípios, os que decidem | D2 |
| Perfil com 13 campos | 9 campos. Saem resposta, estrutura das execuções e consequência da parada tardia; a unidade de custo entra no orçamento | D3 |
| Cartões com 18 campos | Fichas com 6 campos de núcleo e 4 descritivos. Sai, entre outros, o "modo suportado", que nenhum código lia | D4 |
| Lista única U01–U29 | 14 itens de núcleo, no formulário, e 13 de conferência. Saem U12 e U29 | D5 |
| Subitens dos *Gates* no texto | Listas de conferência; o texto diz o que o HaltSim confere e o que fica com o usuário | D6 |
| Enquadramento DSR, episódios, pilotos e emendas (§1.1, §12) | Ficam na v0.3 e nos Caps. 3 e 5 e no Apêndice E da dissertação | D7 |
| Classes T, S, P e D | Verificações técnicas, requisitos de adequação, preferências e diagnósticos, cada uma com a sua pergunta | Alinhamento |
| Requisitos S1, S2 e exatidão | Taxa de conclusão, incerteza declarada e exatidão; os códigos S1 e S2 ficam só nas tabelas | Alinhamento |
| "Régua" do S2; "régua fixa" e "régua elástica" | Limite de aceitação da incerteza declarada; limiar de parada absoluto e relativo | Alinhamento |
| "Regra de três resultados" | Regra de julgamento com meta e tolerância, com quatro resultados | Alinhamento |
| Tolerância apoiada em eckman2021fixed | Faixa de tolerância apoiada em andradottir2010fully, com as duas diferenças declaradas | Alinhamento |
| "Núcleo e extensões": núcleo = itens que entram em regra; extensões = itens opcionais | Núcleo = elementos que não dependem da família; seis pontos de extensão com nome pela função | Alinhamento |
| "Escopo da versão 0.3" e lista do que "não cobre" | Instância da média e o que exige preencher um ponto de extensão | Alinhamento |
| Correspondência com o ADEMP por grupos de campos | Correspondência campo a campo, com os campos operacionais | Alinhamento |
| Métricas preferenciais além do custo (economia, dispersão, *overshoot*, *wall-clock*); diagnósticos de recuo pós-parada, falso platô e estabilidade local; §7 do recuo pós-parada | Saem. A preferência é o custo; os diagnósticos são os três das rodadas finais | Enxugamento |
| Denominador do custo, economia contrafactual e execuções evitadas no registro | Saem do registro; o código não os tem | D8 |
| Independência de LLM (princípio 14 e §10.5) | Sai | Enxugamento |
| AsaPy-inspired como comparador da prática atual | Regra real da AsaPy (`basic_stop`); a variante inspirada chama-se AsaPy-i | Emenda das rodadas finais |
| "Bancada"; "cenário 01, 02 e 03" | Ambiente sintético de avaliação; combustível, engajamento e detecção | Alinhamento |
