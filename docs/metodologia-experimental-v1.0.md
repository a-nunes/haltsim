# Metodologia de avaliação da adequação de critérios de parada

- **Versão:** 1.0.
- **Data:** 29 de novembro de 2026.

Este documento descreve a metodologia de avaliação da adequação de critérios de parada apresentada no Capítulo 4 da dissertação de mestrado de Artur Ligieri Nunes, no Instituto Tecnológico de Aeronáutica (Nunes, 2027). As etapas, as regras, os números, os itens do contrato e os estados são os da dissertação. Os apêndices da dissertação completam o texto: o Apêndice A traz a demonstração do limite de aceitação da incerteza declarada; o Apêndice C, os itens do contrato de evidência; o Apêndice E, as listas de conferência; e o Apêndice F, os algoritmos dos critérios de parada.

O HaltSim é a instanciação da metodologia em *software*. Ele aplica a metodologia à estimação da média de uma resposta escalar (§4 e §13).

Os contratos das rodadas da dissertação foram congelados sob uma descrição anterior da metodologia, a versão 0.3, com as mesmas regras de decisão. Essa descrição está disponível no histórico do repositório do HaltSim.

Os termos que o HaltSim usa na interface, na linha de comando e nos arquivos estão no glossário, em `methodology/glossario.md`.

## 1. Finalidade e alcance

Um **critério de parada** é uma regra que decide, com os dados já acumulados, se uma campanha de simulação continua ou termina (Law, 2015; Nunes et al., 2026). A decisão ocorre em pontos definidos da campanha, os *checkpoints*. Quando o critério para, ele devolve uma estimativa e, em geral, um intervalo.

A metodologia é um procedimento auditável e reprodutível por versão. Ela avalia se um critério de parada é adequado a uma classe delimitada de campanhas de simulação. Para isso, transforma os requisitos da campanha em quatro produtos, nesta ordem: candidatos elegíveis, contrato de evidência, avaliação controlada e declaração de adequação.

A metodologia produz dois resultados relacionados, mas distintos:

1. **avaliação de adequação:** cada candidato elegível recebe um estado, como adequado ou inadequado, sob uma condição e um contrato de evidência específicos;
2. **apoio à seleção condicional:** os candidatos adequados são comparados sob contratos comparáveis. Custo, qualidade, incerteza e limitações ficam como dimensões separadas.

**Seleção condicional** significa recomendar um critério só para o perfil, a condição, o estimando, o orçamento, a granularidade e os requisitos avaliados. Não significa escolher o melhor critério em geral.

**Alcance.** A metodologia tem duas camadas: um núcleo, cuja forma não depende da família do critério, e seis pontos de extensão, cujo conteúdo cada família define (§4). A instância da média preenche os pontos de extensão para a estimação da média de uma resposta escalar. Ela é a única implementada no HaltSim e avaliada na dissertação. As demais famílias exigem outro conteúdo nos pontos de extensão (§12). Uma conclusão obtida em ambiente controlado não vale, sozinha, para outro simulador ou outro domínio: quando há um caso externo, a transferência é avaliada na Etapa 6 (§8).

A metodologia é o artefato principal da pesquisa. O HaltSim é o artefato secundário: o ambiente sintético de avaliação que executa a metodologia (§13).

## 2. Princípios

1. **Compatibilidade antes de desempenho:** um método só vira candidato elegível quando objetivo terminal, pressupostos e classe de saída são compatíveis com a campanha.
2. **Pré-especificação:** requisitos, métricas, regras de decisão, teto, *fallback*, falhas e exclusões são definidos antes da campanha principal.
3. **Qualidade como restrição:** economia não compensa falha em requisito de adequação obrigatório.
4. **Inconclusão legítima:** falta de evidência não vira adequação nem inadequação.
5. **Validade técnica não é adequação:** uma rodada completa e correta não mostra que o candidato atende aos requisitos.
6. **Ordem decisória:** compatibilidade e elegibilidade vêm antes de validade, suficiência, adequação e custo.

## 3. Fluxo: seis etapas, três Gates e cinco artefatos

A aplicação da metodologia segue seis etapas e passa por três *Gates*. Um *Gate* é um ponto de verificação com uma pergunta. A aplicação só avança quando a resposta é "sim". Quando é "não", o usuário volta à etapa que preenche o artefato conferido e completa o que falta.

| Etapa | Quem faz | O que faz | Artefato | *Gate* |
|---|---|---|---|---|
| 1. Caracterizar a campanha | Usuário | Descreve a campanha antes de escolher qualquer método | Perfil da campanha (A1) | *Gate* 1, perfil suficiente: o perfil basta para escolher os métodos? |
| 2. Classificar os métodos | Usuário | Preenche uma ficha por método, a partir do *survey* e das fontes primárias | Fichas dos métodos (A2) | *Gate* 2, comparabilidade e elegibilidade: os candidatos têm papel e elegibilidade e são comparáveis? |
| 3. Preparar o contrato | Usuário | Fixa referência, condições, requisitos, preferências e número de campanhas | Contrato de evidência (A3) | — |
| 4. Executar a avaliação | HaltSim | Roda o piloto; depois do *Gate* 3, roda a campanha principal com o contrato congelado | — (o A3 é congelado no *Gate* 3) | *Gate* 3, contrato congelável, entre o piloto e a campanha principal: o contrato está completo, sem depender de resultados? |
| 5. Registrar os resultados e declarar a adequação | HaltSim | Calcula as taxas e aplica a ordem de decisão a cada candidato | Registro de resultados (A4) e declaração de adequação (A5) | — |
| 6. Avaliar a aplicabilidade externa | Usuário | Só com um caso externo: reavalia a adequação no destino | — | — |

Em cada *Gate*, o HaltSim confere o preenchimento, e o usuário aprova. A aprovação registra quem aprovou. No *Gate* 2, o HaltSim confere a primeira condição de comparabilidade, e o usuário confere as outras quatro (§8).

O piloto roda antes do *Gate* 3 e pode levar a uma revisão do contrato, com o que ele mostrou. O *Gate* 3 congela o contrato, e só depois roda a campanha principal. As Etapas 1 a 5 acontecem em ambiente controlado e produzem a evidência. A Etapa 6 avalia se a conclusão vale num caso externo, sem presumir que valha. Ela só ocorre quando existe esse caso, depois da declaração de adequação.

A comparação com a prática atual e a ablação avaliam a própria metodologia. Elas não são etapas de uso: quem aplica a metodologia num caso real não as refaz. Elas fazem parte da avaliação da pesquisa, na Seção 5.7 da dissertação.

## 4. Núcleo e pontos de extensão

A metodologia tem duas camadas.

- **Núcleo:** os elementos cuja forma não depende da família do critério de parada avaliado. São as etapas e os *Gates*; a especificação, num contrato congelado antes da rodada, dos requisitos, das métricas e das regras de decisão; a repetição de campanhas independentes sob cada condição avaliada; e a ordem decisória que conduz à declaração de adequação.
- **Pontos de extensão:** elementos que o núcleo exige, mas cujo conteúdo cada família define.

As famílias são as cinco do *survey* (Nunes et al., 2026), definidas pela razão terminal do critério, isto é, pelo que a parada deve provar quando ocorre:

1. suficiência de precisão ou incerteza;
2. suficiência de decisão discreta;
3. suficiência de risco ou perda;
4. suficiência de estado operacional;
5. aquisição e parada conscientes de recursos.

A **instância da média** preenche os pontos de extensão para a estimação da média de uma resposta escalar, a subfamília de estimação da média da família 1. É a primeira instância e a única avaliada na dissertação. Os seis pontos e o conteúdo que a instância da média dá a cada um são:

| Ponto de extensão | O que define | Instância da média |
|---|---|---|
| Evento por campanha | O resultado de cada campanha sobre o qual o critério é julgado: binário, como um acerto, ou contínuo, como uma perda | O erro absoluto da média final em relação à referência não excede a semi-largura alvo, fixada antes da rodada: $\lvert \bar{x} - r \rvert \le d$ |
| Referência | O valor contra o qual o evento é avaliado | Estimativa de alta precisão da média, obtida antes da rodada numa campanha própria, independente das campanhas avaliadas; uma por condição |
| Regra de julgamento | O procedimento que compara a frequência ou a média do evento, entre as campanhas, com a meta e o limite tolerado declarados | Intervalo de Wilson de 95% para a taxa de ocorrência do evento (§7.3) |
| Custo | A unidade de medida do esforço amostral e a posição do custo na decisão | Número de execuções, comparado só entre candidatos que atendem a todos os requisitos de adequação |
| Incerteza declarada | A medida de precisão que o critério informa ao parar | Semi-largura do intervalo de confiança final, comparada com um limite de aceitação fixado antes da rodada (§5.4). Nas famílias cujos procedimentos não declaram intervalo, como a de risco ou perda, o ponto fica sem conteúdo |
| Geração das observações | O mecanismo que produz as observações dentro de uma campanha | Execuções independentes, acumuladas em lotes entre *checkpoints* |

A instância da média aplica-se a campanhas com estas características:

- o interesse é a média de uma resposta escalar;
- a resposta é positiva e afastada de zero quando a meta é de precisão relativa;
- as execuções se acumulam em lotes, com pontos de decisão explícitos;
- a meta de precisão é uma largura absoluta ou relativa de intervalo;
- o orçamento mínimo e o máximo são explícitos, e o custo é o número de execuções;
- as campanhas podem ser repetidas com sementes independentes;
- existe referência analítica, numérica ou empírica, ou a falta de referência é tratada de forma explícita;
- a avaliação usa parada operacional ou *replay*, com o modo e a natureza do custo, realizado ou virtual, registrados.

Uma campanha sem essas características não fica excluída da metodologia. Ela exige outro conteúdo em um ou mais pontos de extensão:

| Caso | Pontos de extensão que mudam |
|---|---|
| Seleção da melhor alternativa ou comparação simultânea de várias alternativas simuladas | Evento por campanha e referência |
| Quantis ou eventos raros como estimando principal | Evento por campanha e referência |
| Várias saídas sujeitas a um requisito conjunto (Gong; Flegal, 2016) | Evento por campanha e regra de julgamento |
| Regime estacionário, séries temporais, dependência entre observações ou cadeias de Markov via Monte Carlo (MCMC) | Geração das observações |
| Otimização ou aquisição adaptativa de observações | Referência e geração das observações |

A transferência dos resultados para o ASA, a AsaPy ou outro domínio não é um ponto de extensão. Ela não é presumida: quando há um caso externo, ela é avaliada na Etapa 6. A dependência entre execuções pode, ainda, entrar na instância da média como condição adversa, para avaliar a robustez dos critérios à violação do pressuposto de independência. Ela não passa, com isso, a integrar as características cobertas.

**Nível de evidência.** As duas camadas têm níveis de evidência diferentes. A instância da média foi implementada no HaltSim e avaliada na dissertação. O núcleo e os pontos de extensão são uma divisão conceitual, sustentada por argumento a partir da leitura dos 54 estudos primários do *survey*, e não por execução. O HaltSim não implementa outra instância.

## 5. Grandezas e requisitos de adequação

Esta seção define as grandezas da instância da média e, em seguida, os requisitos de adequação que as usam. O exemplo-guia é o consumo de combustível na condição nominal das rodadas da dissertação. Nele, cada execução recebe um par altitude–velocidade, com altitude entre 10.000 e 35.000 ft e velocidade entre 350 e 550 kt, e devolve o combustível consumido, em unidades sintéticas. Os valores do exemplo são os fixados no contrato antes da rodada. Cada aplicação fixa os próprios valores no seu contrato de evidência.

### 5.1 Grandezas

- **Execução.** Uma avaliação do modelo do cenário com uma entrada e uma semente, que devolve uma resposta escalar $x_i$. A semente determina os termos aleatórios do modelo: a mesma entrada com a mesma semente reproduz a mesma resposta. A execução é a **unidade amostral** da metodologia.
- **Campanha.** Uma sequência de execuções independentes, acumuladas em pedidos. Depois de cada pedido há um *checkpoint*, em que o critério de parada decide, só com as execuções acumuladas até ali, se a campanha continua ou termina. O tamanho do pedido é do critério: as regras de limiar relativo e a regra da AsaPy pedem um lote de $b = 5$ execuções por vez; o C07 e o C08 pedem um grupo de $k = 5$; o C03 pede uma execução por vez depois do estágio inicial; e o Fixed pede as $n_{\max}$ execuções de uma vez. Alguns critérios só começam a decidir depois de um tamanho mínimo $n_{\min}$. A campanha termina quando o critério decide parar ou quando atinge o teto de $n_{\max}$ execuções. O número final de execuções da campanha é o tempo de parada $\nu$, igual ao custo da campanha. A campanha é a **unidade experimental**: a avaliação repete $N$ campanhas independentes de cada método sob cada condição. Os métodos de uma mesma campanha usam a mesma sequência de entradas e sementes (§9).
- **Condição.** O conjunto de fatores fixados para um grupo de campanhas: o modelo do cenário e as perturbações aplicadas a ele, o plano de entrada, o método de amostragem e o teto $n_{\max}$. No exemplo-guia, o consumo de combustível tem três condições: a nominal e duas adversas, a cauda longa e a dependência entre execuções. Cada condição tem a sua referência e a sua semi-largura alvo.
- **Unidade da declaração de adequação.** O par formado por um método elegível e uma condição, avaliado sob uma versão congelada do contrato de evidência.
- **Média final.** Ao parar com $\nu$ execuções, a campanha entrega a média final

$$\bar{x} = \bar{x}_\nu = \frac{1}{\nu}\sum_{i=1}^{\nu} x_i .$$

A ficha de cada método declara as exceções a essa forma. Por exemplo, o C04 (Steland–Chang) exclui da média as três execuções preliminares.

- **Referência e erro.** A referência $r$ é uma estimativa de alta precisão da média, obtida antes da rodada numa campanha própria, independente das campanhas avaliadas (§10). A referência só existe no ambiente sintético: numa campanha real, $r$ é desconhecida. O **erro** da campanha é $\bar{x} - r$, e o **erro absoluto** é $\lvert \bar{x} - r \rvert$. No exemplo-guia, $r = 1.115{,}08$.
- **Intervalo final e semi-largura.** Ao parar, o critério declara um intervalo de confiança final $[\bar{x} - h,\ \bar{x} + h]$, em que $h$ é a **semi-largura**, a metade da amplitude do intervalo. Cada critério calcula o próprio intervalo. Quando o critério não conclui, o intervalo pode não existir, e a ausência é registrada como tal, nunca como $h = 0$. A regra da AsaPy não calcula intervalo. Para ela, o registro usa o intervalo $t$ convencional de 95% das execuções acumuladas, só como diagnóstico.
- **Semi-largura alvo.** A semi-largura que a campanha pede é

$$d = \varepsilon\, r ,$$

em que $\varepsilon$ é a semi-largura relativa alvo. O valor de $\varepsilon$ é uma escolha de projeto, fixada por saída no contrato antes da rodada: 0,02 no consumo de combustível e na detecção, e 0,05 no engajamento. Ele não deriva de um requisito operacional. No exemplo-guia, $d = 0{,}02 \times 1.115{,}08 = 22{,}30$.

**Notação.** A tabela reúne os símbolos usados neste documento.

| Símbolo | Significado |
|---|---|
| $\mu$ | Média verdadeira da resposta escalar de uma execução, desconhecida; no ambiente sintético, a referência $r$ faz o seu papel |
| $x_i$ | Resposta escalar da $i$-ésima execução de uma campanha |
| $n$ | Número de execuções acumuladas na campanha até o *checkpoint* corrente |
| $\bar{x}_n$, $s_n$ | Média e desvio-padrão amostral, com denominador $n-1$, das $n$ primeiras execuções |
| $s$ | Desvio-padrão amostral, sem índice: na exclusão do C02 (§7.2), o da resposta na condição; no erro-padrão $s/\sqrt{N}$ do contrato (§7.3), o da medida entre as $N$ campanhas |
| $1-\alpha$ | Nível nominal dos intervalos; $1-\alpha = 95\%$ |
| $z$ | Quantil $1-\alpha/2$ da normal padrão; $z = 1{,}96$ para $1-\alpha = 95\%$ |
| $t_{n-1}$ | Quantil $1-\alpha/2$ da distribuição $t$ de Student com $n-1$ graus de liberdade |
| $h_n$ | Semi-largura do intervalo calculado com as $n$ primeiras execuções; cada critério define a sua |
| $h$ | Semi-largura do intervalo de confiança final; nas regras de limiar relativo, $h = h_\nu$, e nas de limiar absoluto, $h = d$ |
| $\nu$ | Número final de execuções de um critério numa campanha (tempo de parada), igual ao custo da campanha |
| $\bar{x}$ | Média final da campanha, $\bar{x} = \bar{x}_\nu$ |
| $r$ | Referência de cada saída em cada condição |
| $\varepsilon$ | Semi-largura relativa alvo |
| $d$ | Semi-largura alvo absoluta, $d = \varepsilon\, r$, fixada antes da rodada |
| $n_{\min}$, $n_{\max}$ | Número mínimo de execuções antes de a regra poder parar e teto de execuções da campanha |
| $b$ | Tamanho do lote pedido a cada *checkpoint* pelas regras de limiar relativo e pela regra da AsaPy |
| $k$ | Tamanho do grupo pedido de uma vez pelos critérios em grupos (C05 a C08) |
| $k_c$ | Número de *checkpoints* consecutivos com a precisão atendida que o Confirmed exige para parar |
| $N$ | Número de campanhas de um método numa condição |
| $\hat{p}$ | Taxa observada entre as campanhas; $p$ é a taxa verdadeira que $\hat{p}$ estima |
| $L$, $U$ | Limites inferior e superior do intervalo de Wilson bilateral de 95% de uma taxa |
| $m$ | Meta da regra de julgamento da exatidão ($m = 95\%$) |
| $\tau$ | Limite tolerado da regra de julgamento da exatidão ($\tau = 93\%$), com $\tau < m$ |
| $\ell$ | Limiar único da taxa de conclusão e da incerteza declarada ($\ell = 90\%$) |
| $\delta$ | Diferença material: diferença abaixo da qual dois candidatos são tratados como equivalentes; na seleção do contrato, $\delta = 0$ |
| $\mathrm{EP}$ | Erro-padrão Monte Carlo alvo de uma taxa, na fórmula do número de campanhas (§10) |
| $X^{(1)}$, $X^{(2)}$ | Saídas de dois critérios comparados por números aleatórios comuns (§9) |
| $\sigma_\eta$ | Desvio-padrão do logaritmo do ruído nominal do combustível ($\sigma_\eta = 0{,}03$) |
| $\sigma_\zeta$ | Desvio-padrão do logaritmo do fator do dia, na condição de dependência ($\sigma_\zeta = 0{,}05$) |
| $n^*$ | Tamanho ótimo de orçamento fixo, $n^* = (z\sigma/d)^2$, calculável só com o desvio-padrão verdadeiro $\sigma$ da resposta conhecido; fora da média escalar, o tamanho ótimo que só o oráculo conhece (§12) |
| $\theta$, $\hat{\theta}$ | Outro parâmetro da família 1, que não a média, e a sua estimativa (§12) |

### 5.2 Regras terminais

A **regra terminal** de um critério é a condição que ele verifica em cada *checkpoint* para decidir a parada. Os métodos avaliados usam três tipos.

- **Limiar de parada absoluto** (C03 a C08): procedimentos de intervalo de largura fixa. O critério para quando a variância estimada com as execuções acumuladas indica que a semi-largura $d$ foi atingida com a confiança declarada. Ele declara o intervalo $[\bar{x} - d,\ \bar{x} + d]$, de modo que $h = d$.
- **Limiar de parada relativo** (C01, Magnitude relativa; Naive, FWCI elementar; Confirmed, FWCI confirmado): o critério para no primeiro *checkpoint* em que

$$h_n \le \varepsilon\,\bar{x}_n .$$

O limiar acompanha a média observada. O C01 expressa a meta como largura total relativa de 0,04, que corresponde à semi-largura relativa de 0,02. A regra do C01 soma à largura total uma salvaguarda de $1/n$ e para quando $2h_n + 1/n \le 2\varepsilon\,\lvert \bar{x}_n \rvert$. O intervalo final não inclui a salvaguarda.

- **Estabilização relativa** (AsaPy): com $b$ o tamanho do lote e $\bar{x}_{n-b}$ e $s_{n-b}$ a média e o desvio-padrão do *checkpoint* anterior, o critério para no primeiro $n \ge 2b$ em que

$$\frac{\lvert \bar{x}_n - \bar{x}_{n-b} \rvert}{\lvert \bar{x}_{n-b} \rvert} < 0{,}02 \quad\text{e}\quad \frac{\lvert s_n - s_{n-b} \rvert}{\lvert s_{n-b} \rvert} < 0{,}02 .$$

Esse critério não controla $h$.

A condição exata de cada critério está no Apêndice F da dissertação (§14).

### 5.3 Requisitos de adequação

Cada requisito de adequação é julgado por uma taxa: a fração das $N$ campanhas em que um evento ocorre. As rodadas da dissertação usam três requisitos, os mesmos nos três cenários.

| Requisito | Evento por campanha | Regra de julgamento |
|---|---|---|
| Taxa de conclusão | O critério termina pela própria regra até $n_{\max}$, sem atingir o teto (`n_max_reached`) nem declarar orçamento insuficiente (`budget_insufficient`) | Limiar único $\ell = 90\%$ |
| Incerteza declarada | O intervalo final existe e $h \le d\,(1+\varepsilon)$ (§5.4) | Limiar único $\ell = 90\%$ |
| Exatidão | $\lvert \bar{x} - r \rvert \le d$ | Meta $m = 95\%$ e limite tolerado $\tau = 93\%$ (§7.3) |

A meta de 95% da exatidão é o nível nominal declarado pelos próprios procedimentos. O limite tolerado de 93% e o limiar de 90% das outras duas taxas são escolhas de projeto, fixadas no contrato antes da rodada.

Os nomes seguem a distinção do Vocabulário Internacional de Metrologia entre exatidão, precisão e incerteza (Inmetro, 2012): a semi-largura $h$ é uma incerteza, e não uma precisão.

A **contenção** de $r$ no intervalo final é um diagnóstico, e não um requisito de adequação. Um intervalo largo pode conter a referência mesmo quando a média final está fora da faixa de exatidão.

A exatidão e a incerteza declarada dependem de $r$, que só existe no ambiente sintético. Numa campanha real, os dois eventos não podem ser verificados. Os dois requisitos servem para avaliar critérios em ambiente controlado, antes do uso real.

### 5.4 Limite de aceitação da incerteza declarada

O evento da incerteza declarada usa o mesmo limite de aceitação para todos os critérios, $h \le d\,(1+\varepsilon)$, e não $h \le d$. O fator $(1+\varepsilon)$ compensa uma assimetria entre os limiares de parada. Os critérios de limiar absoluto declaram $h = d$. Os de limiar relativo param com $h \le \varepsilon\,\bar{x}$, e esse limiar excede $d$ quando $\bar{x} > r$. Com o limite $h \le d$, um critério relativo com a média exata poderia ser reprovado por efeito do próprio limiar de parada, e não por imprecisão.

**Proposição** (Proposição 4.1 da dissertação). Considere um critério de limiar de parada relativo que terminou pela própria regra, com $h \le \varepsilon\,\bar{x}$, $\varepsilon > 0$ e referência $r > 0$. Se a exatidão é atendida, isto é, $\lvert \bar{x} - r \rvert \le d$, então
$$h \le d\,(1+\varepsilon) .$$

A ideia da demonstração é curta. Pela exatidão, $\bar{x} \le r + d = (1+\varepsilon)\,r$. Pela regra de parada, $h \le \varepsilon\,\bar{x} \le \varepsilon\,(1+\varepsilon)\,r = d\,(1+\varepsilon)$. O Apêndice A da dissertação traz a demonstração passo a passo e a confere com os dados das rodadas.

Consequências:

- pela contrapositiva, um critério relativo que falha no limite também falhou na exatidão;
- o limite é apertado: ele é atingido quando $\bar{x} = (1+\varepsilon)\,r$ e $h = \varepsilon\,\bar{x}$, de modo que nenhum fator menor dá a mesma garantia;
- para os critérios de limiar absoluto, $h = d < d\,(1+\varepsilon)$, e o limite é sempre atendido quando há intervalo;
- o limite usa $d$, baseado em $r$, e não a média de cada campanha, para ser o mesmo para todos os critérios;
- o fator vem da definição dos limiares de parada, e não dos dados, e vale para qualquer $\varepsilon$. No exemplo-guia, o limite é $h \le 22{,}75$.

O Apêndice A registra também a direção inversa, que a metodologia não usa. Um critério de limiar absoluto julgado por um limite relativo à média precisaria do fator $1/(1-\varepsilon)$, que difere de $(1+\varepsilon)$ só em segunda ordem: $\varepsilon^2/(1-\varepsilon)$, ou 0,00041 com $\varepsilon = 0{,}02$.

## 6. Correspondência com o ADEMP

A campanha principal de cada cenário é um estudo de simulação: ela repete campanhas sob condições controladas para comparar métodos. O ADEMP, a estrutura de Morris, White e Crowther (2019) para planejar e relatar esses estudos, organiza o estudo em cinco elementos: objetivos (*Aims*), mecanismo gerador dos dados (*Data-generating mechanisms*), estimandos (*Estimands*), métodos (*Methods*) e medidas de desempenho (*Performance measures*). Aqui, os métodos são os critérios de parada, e a unidade repetida é a campanha. A metodologia não pede um documento de planejamento à parte. São os campos do perfil da campanha, das fichas dos métodos e do contrato de evidência que, juntos, fixam cada elemento antes da rodada.

No exemplo-guia, os cinco elementos ficam assim:

- **objetivos:** saber quais critérios de parada são adequados para estimar a média do consumo de combustível na condição nominal, pelos três requisitos de adequação, e qual deles tem o menor custo médio entre os adequados;
- **mecanismo gerador dos dados:** o modelo de consumo do HaltSim, com altitude e velocidade sorteadas por Monte Carlo simples, vento e ruído do modelo. A cauda longa e a dependência entre execuções são as condições adversas;
- **estimando:** a média do consumo num voo de 150 NM, sob a distribuição nominal das entradas, comparada com a referência $r$;
- **métodos:** nove candidatos (C01, C03 a C08, Naive e Confirmed) e dois comparadores (AsaPy e Fixed), todos sobre as mesmas sequências de execuções;
- **medidas de desempenho:** as taxas dos três requisitos, julgadas pelo intervalo de Wilson, e o custo médio em execuções, com a sua incerteza Monte Carlo, em 2.540 campanhas por método.

A tabela liga cada campo dos três artefatos preenchidos antes da rodada ao elemento do ADEMP que ele garante. Um campo garante um elemento quando, sem ele, o elemento ficaria indefinido antes da rodada. O número entre parênteses é o do campo no artefato (§7). A última linha reúne os campos operacionais: eles organizam a decisão, delimitam a declaração final ou registram a rodada, mas não garantem nenhum elemento.

| Elemento do ADEMP | Perfil da campanha (A1) | Ficha do método (A2) | Contrato de evidência (A3) |
|---|---|---|---|
| Objetivos | Decisão apoiada (1); consequências da parada (6) | Objetivo terminal (3) | Requisitos de adequação (5) |
| Mecanismo gerador dos dados | Unidade amostral (3); condição da campanha (4) | Pressupostos (8) | Condições adversas (2); sensibilidade e favorecimento (14) |
| Estimando | Estimando (2) | — | Referência e suficiência (1) |
| Métodos | Orçamento (7); teto (8) | Identificação (1); papel experimental (2); parâmetros (4); compatibilidade preliminar (5); elegibilidade (6) | Candidatos elegíveis (3); parâmetros dos critérios (4); semântica terminal (9) |
| Medidas de desempenho | Meta de qualidade (5) | — | Preferências (6); precisão Monte Carlo (7); número de campanhas (8) |
| Operacional | Limites de domínio (9) | Família (7); garantia declarada (9); riscos conhecidos (10) | Estados da declaração (10); limites de transferência (11); expectativas prévias (12); emendas (13) |

A tabela mostra duas propriedades da correspondência. A primeira é que todo elemento é garantido por pelo menos dois artefatos. Os objetivos, por exemplo, começam na decisão apoiada do perfil e só ficam julgáveis com os requisitos de adequação do contrato. A segunda é que o número de repetições e a incerteza Monte Carlo das medidas, que a Tabela 1 de Morris, White e Crowther (2019) pede declarar no planejamento, ficam no contrato, fixados antes da rodada. A correspondência não muda a ordem de decisão: o ADEMP organiza o desenho do estudo, e os *Gates* decidem (§8).

## 7. Artefatos

A aplicação da metodologia produz cinco artefatos. Três são preenchidos antes da rodada: o perfil da campanha (A1), as fichas dos métodos (A2) e o contrato de evidência (A3). Os outros dois saem da rodada: o registro de resultados (A4) e a declaração de adequação (A5). As subseções descrevem cada artefato e dão os valores do exemplo-guia nos três primeiros.

### 7.1 Perfil da campanha (A1)

O perfil descreve a campanha antes da escolha de qualquer método. Ele tem nove campos.

| # | Campo | Conteúdo | Exemplo-guia |
|---|---|---|---|
| 1 | Decisão apoiada | A decisão externa que a estimativa apoia, ou a declaração de que ela não existe. A metodologia não inventa uma decisão: a falta dela é um resultado válido da caracterização e limita o alcance da conclusão | Não existe uma decisão operacional. A campanha serve para saber quando parar a estimação com a qualidade pedida e o menor custo |
| 2 | Estimando | A quantidade que a campanha estima. Na instância avaliada, é a média. Outra quantidade exige preencher os pontos de extensão (§4) | Média do combustível consumido num voo de 150 NM, sob a distribuição nominal das entradas |
| 3 | Unidade amostral | O que conta como uma observação | Uma execução do cenário, com as suas entradas e a sua semente |
| 4 | Condição da campanha | As entradas, a amostragem e as perturbações do modelo | Altitude uniforme de 10.000 a 35.000 ft; velocidade uniforme de 350 a 550 kt; Monte Carlo simples; vento normal de média 0 e desvio-padrão de 20 kt; ruído lognormal com $\sigma_\eta = 0{,}03$; entradas independentes entre si |
| 5 | Meta de qualidade | A precisão pedida à estimativa | Semi-largura relativa de 2% da média, com intervalo de 95% |
| 6 | Consequências da parada | O que se perde ao parar cedo demais ou tarde demais. O campo justifica os dois lados da avaliação: os requisitos de adequação cobrem a primeira perda, e o custo cobre a segunda | Cedo demais: estimativa imprecisa ou intervalo pouco confiável. Tarde demais: execuções além do necessário |
| 7 | Orçamento | O mínimo e o máximo de execuções, o lote e a unidade de custo | Mínimo de 50 e máximo de 300 execuções; lotes de 5; custo em execuções realizadas |
| 8 | Teto | O que acontece quando o critério não para até o máximo | Em 300 execuções, o critério ainda é avaliado. Se não parar, a campanha recebe `n_max_reached` e guarda a estimativa e o intervalo observados. Parar pelo critério não é o mesmo que ser adequado |
| 9 | Limites de domínio | As condições em que a conclusão não vale sem avaliação própria | Outros cenários, outros desenhos amostrais e outro simulador |

### 7.2 Fichas dos métodos (A2)

Cada método avaliado, candidato ou comparador, tem uma ficha. Os seis primeiros campos são usados na avaliação. Os quatro últimos descrevem o método e não entram em nenhuma regra.

| # | Campo | Conteúdo |
|---|---|---|
| 1 | Identificação | O rótulo do método e a sua fonte |
| 2 | Papel experimental | Candidato (`candidate`), referência de orçamento fixo (`fixed_budget_baseline`) ou comparador de diagnóstico (`diagnostic_baseline`). O papel não antecipa o resultado: termos como "recomendado" ou "preferido" são proibidos, e recomendações só aparecem na declaração de adequação |
| 3 | Objetivo terminal | A condição que o método tenta reconhecer para parar: precisão, estabilidade ou consumo do orçamento. Métodos com objetivos diferentes podem usar os mesmos dados, mas não são tratados como substitutos sem justificativa |
| 4 | Parâmetros | Os valores, as unidades e a justificativa, fixados antes da rodada |
| 5 | Compatibilidade preliminar | Se os pressupostos do método são compatíveis com o perfil, antes de qualquer dado: compatível, incerta ou incompatível com o perfil. Compatibilidade preliminar não é conclusão de adequação |
| 6 | Elegibilidade para a declaração de adequação | Se o método recebe declaração, contra que objetivo e por quê. Um método fora desse escopo continua na rodada e no registro de resultados, no papel declarado, sem um estado de adequação artificial |
| 7 | Família | A família metodológica do método |
| 8 | Pressupostos | Os dados que o método supõe. É o único campo descritivo que garante um elemento do ADEMP, o mecanismo gerador dos dados |
| 9 | Garantia declarada | Teórica, assintótica, empírica ou nenhuma |
| 10 | Riscos conhecidos | Os riscos registrados nas fontes, ou "não declarado" |

No exemplo-guia, as fichas ficam assim:

| Métodos | Papel | Objetivo terminal | Elegível à declaração |
|---|---|---|---|
| C01, Naive, Confirmed | Candidato | Precisão relativa | Sim |
| C03 a C08 | Candidato | Precisão absoluta | Sim |
| AsaPy | Comparador de diagnóstico | Estabilidade da média e do desvio-padrão | Não (prática atual) |
| Fixed | Referência de orçamento fixo | Consumir $n_{\max}$ execuções | Não |
| C02 | Candidato | Precisão relativa | Sim, mas incompatível com o perfil |

**Exclusão do C02.** O C02, a regra relativa de Dong e Glynn (2019), tem ficha, mas fica fora da rodada. A ficha o declara incompatível com o perfil, por orçamento. A constante crítica 3,45, fixada na calibração do método, exige cerca de 743 execuções na condição nominal. O C02 para quando 3,45 vezes a escala estimada fica abaixo de 2% da média, o que pede $n \approx \bigl(3{,}45\, s / (0{,}02\, r)\bigr)^2$, com o desvio-padrão $s$ e a referência $r$ da condição. A exigência passa do teto nas três condições do consumo de combustível. O motivo vem da fórmula do método, não do desempenho observado, e a conta é uma aproximação, não uma garantia. O estado é "incompatível com o perfil", e não "inadequado", porque a ficha mostra a falha antes da rodada, pela fórmula do próprio método e pelo teto do perfil. "Inadequado" é o estado que a rodada declara a partir dos dados. A implementação do C02 continua no HaltSim. Com a exclusão, o exemplo-guia avalia 11 métodos.

**AsaPy.** A regra da AsaPy (§5.2) representa a prática atual (Dantas et al., 2024). Ela é julgada pelos mesmos requisitos dos candidatos, o que permite comparar a prática atual com a escolha feita pela metodologia, mas não é elegível à declaração de adequação. O HaltSim reimplementa a regra real da biblioteca, a função `basic_stop`, com comparação estrita, sem mínimo de execuções, limiar de 0,02 e lote de 5. A variante inspirada na AsaPy, com mínimo de execuções e comparação não estrita, chama-se AsaPy-i (§14).

**Naive, Confirmed e Fixed.** O Naive e o Confirmed são regras do HaltSim, e não da literatura, e entram como candidatos. O Fixed sempre usa $n_{\max}$ execuções e é a base de comparação do custo no registro de resultados.

### 7.3 Contrato de evidência (A3)

O contrato de evidência fixa, antes da campanha principal, tudo o que decide o resultado. Ele é preparado na Etapa 3, pode ser revisado depois do piloto e é congelado no *Gate* 3.

**Quatro classes.** Os itens do contrato se dividem em quatro classes. Cada classe responde a uma pergunta.

| Classe | Pergunta | O que faz |
|---|---|---|
| Verificações técnicas | Posso confiar nos dados desta rodada? | Decidem se a rodada vale. Exemplos: configuração resolvida, esquemas válidos, sementes identificadas, pareamento entre métodos e duplicatas e ausências contadas. Uma falha técnica afeta a validade da rodada e não é atribuída ao candidato como falha estatística |
| Requisitos de adequação | O candidato atende à campanha? | Decidem o estado do candidato. Cada requisito tem o seu evento, o seu limite de aceitação e a sua regra de julgamento (§5.3) |
| Preferências | Entre os candidatos que atendem, qual é melhor? | Escolhem só entre os adequados. Na instância da média, a preferência é o custo |
| Diagnósticos | Por que o candidato se comportou assim? | Explicam sem decidir. Na instância da média: a contenção da referência no intervalo final, a disponibilidade do intervalo e a distribuição dos estados terminais. Um diagnóstico só decide a declaração se for promovido a requisito antes da rodada |

As perguntas seguem essa ordem. As verificações técnicas decidem se a rodada vale. Os requisitos de adequação decidem o estado do candidato. As preferências escolhem só entre os adequados, e os diagnósticos explicam sem decidir. Os valores numéricos, como $\varepsilon$, as metas e os limites tolerados, são escolhas de projeto. Cada aplicação fixa os seus no contrato, com justificativa, antes da rodada (Siepe et al., 2024).

**Itens de decisão.** O contrato tem 14 itens de decisão, que entram numa regra de decisão ou fixam a decisão antes da rodada. A coluna "#" é o número do item no formulário do contrato. A coluna "Código" é o código do item no HaltSim e nos contratos congelados (Apêndice C da dissertação).

| # | Código | Item | Conteúdo | Exemplo-guia |
|---|---|---|---|---|
| 1 | U01 | Referência e suficiência | Como a referência $r$ é obtida e quando ela basta: tipo, método, tamanho, semente, incerteza, critério de suficiência e limitações (§10) | Referência empírica, por Monte Carlo com sementes próprias; $r = 1.115{,}08$; critério de suficiência: semi-largura relativa de no máximo 0,1% a 99% de confiança; limitação: não é o valor verdadeiro |
| 2 | U03 | Condições adversas | As perturbações que testam um pressuposto dos critérios, com intervenção, intensidade e pressuposto testado; definidas antes da rodada, nunca a partir dos resultados | Cauda longa, que testa a normalidade: vento de proa forte em 5% dos voos, normal de média −200 kt e desvio-padrão de 30 kt, com teto de 800. Dependência, que testa a independência: fator do dia lognormal com $\sigma_\zeta = 0{,}05$, comum a blocos de 25 execuções, com teto de 300 |
| 3 | U04 | Candidatos elegíveis | Os métodos no escopo da declaração de adequação, com o motivo | C01, C03 a C08, Naive e Confirmed no escopo. AsaPy e Fixed fora, como comparadores da prática atual e do custo. C02 fora, por incompatibilidade com o perfil |
| 4 | U06 | Parâmetros dos critérios | Os valores de cada critério, com unidades e justificativa | Nível de 95%. C01 e Naive: semi-largura de 2% da média e mínimo de 50. Confirmed: como o Naive, com 2 confirmações. C03 a C08: $d = 0{,}02\, r = 22{,}30$, com início em 50 execuções (51 no C05 e no C06). AsaPy: limiar de 0,02, comparação estrita, sem mínimo |
| 5 | U10 | Requisitos de adequação | O evento por campanha, o limite de aceitação, a regra de julgamento e o intervalo da taxa de cada requisito, os mesmos para todos os métodos | Os três requisitos da §5.3. Unidade de análise: a campanha. Cada taxa é julgada pelo intervalo de Wilson bilateral de 95% |
| 6 | U11 | Preferências | O que decide entre os candidatos adequados: métrica de custo, regra de seleção, regra de empate e diferença material $\delta$ | Custo realizado, em execuções. Vence o menor custo médio entre os adequados; só um custo idêntico empata; $\delta = 0$ |
| 7 | U13 | Precisão Monte Carlo | Como se mede a incerteza de cada medida e como ela é relatada | Taxas: intervalo de Wilson de 95%. Médias de custo e de erro contra $r$: intervalo $t$ de 95%, com erro-padrão $s/\sqrt{N}$. Diferenças de custo: intervalo $t$ pareado de 95%. Medianas e quantis: só descritos |
| 8 | U14 | Número de campanhas | O número de campanhas de cada método em cada condição, com a regra que o define (§10) | 2.540, pelo cálculo exato do intervalo de Wilson |
| 9 | U19 | Semântica terminal | O que acontece no último *checkpoint* e quando não há intervalo. A ordem dos eventos no *checkpoint* muda motivos de parada e taxas; por isso, ela é implementada e testada de forma determinística | O critério ainda é avaliado no teto. Campanha que não para: `n_max_reached`. Pedido que não cabe no orçamento: `budget_insufficient`. Intervalo ausente: registrado como ausência, nunca como $h = 0$ |
| 10 | U20 | Estados da declaração | Os estados possíveis, a ordem em que as perguntas do contrato são feitas e a ação ligada a cada estado (§7.5) | Um só conjunto de comparação. Precedência: escopo, compatibilidade, verificações técnicas, suficiência, requisitos de adequação e preferências. A falha conclusiva vence o inconclusivo. Exatidão atendida com ressalva leva a "adequado", com ressalva automática. Ação por mapa fixo, a partir do estado |
| 11 | U24 | Limites de transferência | As condições em que a conclusão não vale | O consumo é uma métrica do ambiente sintético. A conclusão não vale para o ASA e a AsaPy originais, outros modelos, outras intensidades das condições adversas, outros lotes ou outro teto |
| 12 | U26 | Expectativas prévias | O resultado esperado de cada candidato em cada condição e o motivo de cada limiar, registrados antes da rodada (Siepe et al., 2024). Elas não decidem nada: servem para mostrar, depois, o que a rodada confirmou ou contrariou | O estado esperado de cada candidato. 95% é o nível nominal; 90% e 93% são escolhas de projeto |
| 13 | U27 | Emendas | As mudanças feitas depois de um piloto, cada uma com motivo, registradas antes da campanha principal | Registro de cada emenda, com o motivo |
| 14 | U28 | Sensibilidade e favorecimento | O plano de sensibilidade, ou a limitação declarada quando não há plano, e a checagem de que as condições não favorecem um método | Sem plano de sensibilidade; limitação declarada. Condições adversas escolhidas sem rodar os critérios, um pressuposto por condição adversa e comparador da prática atual fixado antes |

**Itens de conferência.** Outros 13 itens configuram a rodada ou garantem a sua rastreabilidade. Eles ficam fora do formulário do contrato.

| Código | Item | Conteúdo mínimo |
|---|---|---|
| U02 | Condição nominal | Cenário, entradas, amostragem, orçamento e função |
| U05 | Papéis neutros | Papel de cada método fora do escopo da declaração |
| U07 | Lote e *checkpoints* | Tamanho do lote e *checkpoints* elegíveis, tirados dos parâmetros das fichas |
| U08 | Sementes | Política de sementes e ramo novo da campanha principal; nunca reutilizar planos de piloto |
| U09 | Verificações técnicas | Lista das verificações e tolerâncias numéricas |
| U15 | Modo de avaliação | Parada operacional ou *replay*; condições de validade do *replay* (§9) |
| U16 | Semântica de custo | Unidade, `cost_status`, base de comparação e denominador |
| U17 | Falhas e exclusões | Execuções ausentes, inválidas e duplicadas, exceções, novas tentativas, `source_exhausted`, `failed` e `n_max_reached` |
| U18 | *Outliers* | Regra prospectiva e preservação dos excluídos |
| U21 | Proveniência | Configuração, esquemas, manifesto, versões, *hashes* e ambiente computacional |
| U22 | *Commit* limpo | *Commit* identificado e árvore de trabalho limpa |
| U23 | Pacote de reprodução | Pacote congelado antes da campanha (§11) |
| U25 | Versão congelada do contrato | Identificador e *hash* |

Os códigos U12 e U29 não são usados. A numeração tem esses dois saltos para que os contratos que usam os códigos continuem legíveis. Por isso, o contrato tem 27 itens, de U01 a U28, sem o U12.

**Regra de julgamento com meta e limite tolerado.** Cada requisito de adequação é uma taxa entre campanhas. Com um número finito de campanhas, a taxa observada $\hat{p}$ é uma estimativa da taxa verdadeira $p$ do critério. A metodologia julga cada taxa pelo intervalo de Wilson bilateral de 95%, com limite inferior $L$ e limite superior $U$ (Wilson, 1927). Para uma taxa observada $\hat{p}$ em $N$ campanhas e o quantil normal $z$, o intervalo é
$$\frac{\hat{p} + \dfrac{z^2}{2N}}{1 + \dfrac{z^2}{N}} \;\pm\; \frac{z}{1 + \dfrac{z^2}{N}}\sqrt{\frac{\hat{p}\,(1-\hat{p})}{N} + \frac{z^2}{4N^2}} .$$
O intervalo de Wilson está entre os recomendados para uma proporção binomial, ao contrário do intervalo de Wald, cuja cobertura é errática (Brown; Cai; DasGupta, 2001).

A taxa de conclusão e a incerteza declarada usam um limiar único $\ell = 90\%$. O requisito é atendido se $L \ge \ell$, falha se $U < \ell$ e é inconclusivo nos demais casos.

A exatidão usa uma meta $m = 95\%$ e um limite tolerado $\tau = 93\%$, com $\tau < m$. O julgamento tem quatro resultados, três conclusivos e um inconclusivo.

| Resultado | Condição | Leitura |
|---|---|---|
| Atende | $U \ge m$ e $L \ge \tau$ | O intervalo alcança a meta e fica acima do limite tolerado |
| Atende com ressalva | $L \ge \tau$ e $U < m$ | O intervalo fica todo entre o limite tolerado e a meta |
| Falha | $U < m$ e $L < \tau$ | O intervalo desce abaixo do limite tolerado e não alcança a meta |
| Inconclusivo | $L < \tau$ e $U \ge m$ | O intervalo cobre o limite tolerado e a meta ao mesmo tempo |

A regra da exatidão é mais exigente que o limiar único das outras duas taxas, e a diferença é intencional. Na exatidão, o ônus da prova é do candidato: para ser adequado, ele precisa mostrar, pelo limite inferior, que a exatidão é de pelo menos $\tau$. Se o intervalo não alcança a meta e também não mostra $\tau$, a regra conclui pela falha, em vez de pedir mais evidência. Com 93% cravados, por exemplo, o intervalo é $[91{,}93\%;\ 93{,}92\%]$, e a exatidão falha. A escolha é conservadora, porque a declaração serve para recomendar um critério. Ela muda o estado e a ação, mas nunca torna adequado um candidato que o limiar único deixaria de fora.

O resultado inconclusivo exige um intervalo mais largo que $m - \tau = 2$ pontos percentuais. Por isso, o contrato fixa o número de campanhas para que a largura $U - L$ fique abaixo desse valor (item 8 do contrato e §10). Se o caso inconclusivo ocorrer mesmo assim, o requisito não é julgável, e a declaração segue a regra de suficiência (§7.5). Não se arredonda para decidir.

Com 2.540 campanhas e $z = 1{,}96$, três taxas mostram os resultados conclusivos. Com 2.413 campanhas exatas, a taxa é $\hat{p} = 95{,}0\%$, o intervalo é $[94{,}08\%;\ 95{,}78\%]$, e a exatidão é atendida. Com 2.388 campanhas exatas ($\hat{p} = 94{,}0\%$), o intervalo é $[93{,}03\%;\ 94{,}87\%]$, e a exatidão é atendida com ressalva. Com 2.362 ($\hat{p} = 93{,}0\%$), o intervalo é $[91{,}93\%;\ 93{,}92\%]$, e ela falha.

A faixa entre o limite tolerado e a meta vem da seleção de sistemas com restrição estocástica (Andradóttir; Kim, 2010). Nela, o decisor fixa uma faixa em torno do limite da restrição, dentro da qual aceita declarar o sistema tanto viável quanto inviável. A faixa pode ficar toda de um lado do limite, e a restrição pode ser sobre uma probabilidade. Aqui, a faixa fica abaixo da meta, entre $\tau$ e $m$. A metodologia muda duas coisas: julga a taxa pelo intervalo de Wilson, com número fixo de campanhas, em vez do procedimento sequencial da fonte, e admite o resultado inconclusivo, que esse procedimento não tem.

Na declaração de adequação, a exatidão atendida com ressalva conta como atendida, e o candidato pode ser declarado adequado. Nesse caso, a declaração registra nas limitações a ressalva "exatidão entre 93% e 95%, abaixo do nível nominal", para que "adequado" não seja lido como "atingiu 95%". A ressalva não muda o estado nem pesa na escolha entre os adequados.

**Wilson e limite tolerado tratam incertezas diferentes.** O intervalo de Wilson e o limite tolerado parecem fazer a mesma coisa, mas não fazem.

- O **intervalo de Wilson** trata a incerteza da *avaliação*. Uma taxa de 94% medida em 2.540 campanhas, e não em infinitas, mudaria um pouco em outra rodada, com outras sementes. O intervalo diz até onde a taxa verdadeira do critério pode estar. Essa incerteza diminui quando o número de campanhas cresce.
- O **limite tolerado** trata uma propriedade do *critério*. Com poucas execuções, a cobertura real de uma regra sequencial costuma ficar abaixo do nível nominal, e a causa frequente é a parada antes da hora (Kawai, 2026). Uma taxa verdadeira de 94% pode ser o comportamento real do critério, e não um erro da avaliação. O limite tolerado declara quanto abaixo do nominal ainda se aceita. Essa diferença não diminui com mais campanhas.

**Taxa muito acima da meta.** A regra olha só para baixo: uma taxa muito acima da meta também atende. Em regras de cobertura, uma cobertura mais alta costuma vir com rodadas mais longas (Law; Kelton, 1982), e a regra ótima é a de menor tamanho esperado entre as que entregam ao menos a cobertura nominal (Singham, 2014). Uma cobertura muito acima do nível nominal pode, portanto, indicar amostragem a mais. Na instância da média, esse gasto aparece no custo, que decide entre os adequados, e não muda o estado da declaração.

### 7.4 Registro de resultados (A4)

O registro de resultados guarda, para cada condição e cada método, o que a rodada produziu. Ele tem três partes: os dados brutos e derivados, o manifesto com a proveniência e um resumo curto. O resumo não substitui os dados estruturados. Uma divergência não resolvida entre dados, manifesto e resumo impede a declaração de adequação.

Para cada condição e cada método, o registro guarda:

- as campanhas planejadas, realizadas, válidas, inválidas, ausentes, duplicadas e repetidas;
- as verificações técnicas atendidas ou violadas;
- o resultado de cada requisito de adequação: atende, atende com ressalva, falha ou inconclusivo;
- a incerteza Monte Carlo das medidas principais;
- a referência, o erro contra a referência e a limitação da referência;
- a distribuição do tamanho final, e não só a média;
- o estado terminal de cada campanha, inclusive `n_max_reached` e `budget_insufficient`;
- o custo e a sua dispersão;
- as falhas e os desvios do protocolo;
- os diagnósticos;
- a ligação entre dados brutos, derivados e resumo.

Toda medida de custo declara a unidade, o tipo, realizado (`realized`) ou virtual (`virtual`), e a base de comparação. No *replay*, o número de execuções usadas é custo virtual (§9). No exemplo-guia, o custo é contado em execuções realizadas, porque a avaliação usa parada operacional, e a base de comparação do custo é o Fixed, com o $n_{\max}$ da condição. Os comparadores ficam no registro de resultados, fora da declaração de adequação.

### 7.5 Declaração de adequação (A5)

A declaração de adequação diz, para cada candidato elegível e cada condição avaliada, se o candidato serve à campanha. Há no máximo uma declaração por candidato, condição e versão congelada do contrato. Uma rodada produz várias declarações, e nenhuma delas é um estado global da rodada.

**Estados.** A declaração tem um de quatro estados.

| Estado | Nome no código | Ação recomendada |
|---|---|---|
| Adequado sob as condições avaliadas | `adequado_sob_condicoes_avaliadas` | Adotar, sob as condições avaliadas |
| Inadequado sob as condições avaliadas | `inadequado_sob_condicoes_avaliadas` | Rejeitar, para este perfil |
| Evidência insuficiente | `evidencia_insuficiente` | Investigar |
| Incompatível com o perfil | `incompativel_com_perfil` | Rejeitar, para este perfil |

O estado "incompatível com o perfil" vem do perfil, do objetivo terminal ou dos pressupostos do método, e não de desempenho ruim. Os comparadores não recebem estado e ficam só no registro de resultados.

**Campos.** Cada declaração tem doze campos:

1. candidato, versão e papel;
2. objetivo terminal e elegibilidade;
3. perfil da campanha;
4. condição completa;
5. versão congelada do contrato;
6. estado;
7. requisitos de adequação;
8. evidência observada e incerteza;
9. custo;
10. limitações, inclusive a ressalva automática;
11. condições em que a conclusão não vale;
12. ação recomendada.

**Regra da declaração.** As perguntas são feitas na ordem da tabela, e a primeira resposta "não" define o estado e a ação recomendada. A ação sai do estado por um mapa fixo, sem julgamento humano. Isso evita decidir depois de ver os resultados (Pawel; Kook; Reeve, 2024, Tabela 1, E5 e R1).

| # | Pergunta, nesta ordem | Se a resposta for "não", o candidato recebe | Ação recomendada |
|---|---|---|---|
| 1 | O método está no escopo da declaração? | Nenhuma declaração; fica no registro de resultados, no papel declarado | — |
| 2 | É compatível com o perfil, o objetivo e os pressupostos da campanha? | Incompatível com o perfil | Rejeitar, para este perfil |
| 3 | Posso confiar nos dados desta rodada? | Nenhuma declaração: a combinação é tecnicamente inválida, e a falha não é atribuída ao candidato | — |
| 4 | A evidência permite julgar todos os requisitos? | Evidência insuficiente, com a causa, a menos que outro requisito falhe de forma conclusiva | Investigar |
| 5 | O candidato atende à campanha, isto é, a todos os requisitos de adequação? | Inadequado sob as condições avaliadas | Rejeitar, para este perfil |
| — | Respondeu "sim" a todas | Adequado sob as condições avaliadas, com ressalva automática se a exatidão ficou entre o limite tolerado e a meta | Adotar, sob as condições avaliadas |

**Exceção: a falha conclusiva vence o inconclusivo.** Na pergunta 4, se um requisito é inconclusivo, mas outro falha de forma conclusiva, o estado é "inadequado", e o motivo cita os dois requisitos. Pela ordem literal, o requisito inconclusivo daria "evidência insuficiente", com a ação "investigar". Mas nenhuma evidência a mais sobre esse requisito tornaria o candidato adequado, porque a falha já impede esse estado. A exceção vale só entre requisitos de adequação. Quando a referência ou as campanhas não permitem julgar nenhum requisito, a pergunta 4 continua antes da 5.

**Seleção entre os adequados.** As preferências comparam só os candidatos adequados. Um candidato só é recomendado sob uma diferença material fixada antes da rodada. Sem ela, a declaração preserva o empate, a equivalência prática ou a fronteira de compromissos. No exemplo-guia, o contrato fixa a regra: vence o candidato adequado de menor custo médio, com diferença material zero ($\delta = 0$), e só um custo médio idêntico empata. Com $\delta = 0$, a regra não usa a incerteza do custo. O intervalo pareado de cada diferença de custo é relatado como informação.

**A regra no exemplo-guia.** Dos 12 métodos com ficha, a AsaPy e o Fixed são comparadores e não recebem declaração (pergunta 1). O C02 é incompatível com o perfil (pergunta 2). Os nove candidatos restantes seguem para as perguntas 3 a 5, e os adequados entre eles passam à seleção.

## 8. Processo operacional e Gates

A aplicação segue as seis etapas da §3. Um *Gate* é aprovado por uma pessoa, depois que o HaltSim confere o preenchimento, e a aprovação registra quem aprovou. Uma resposta "não" volta à etapa que preenche o artefato conferido. As listas a seguir resumem o que cada *Gate* confere. A versão completa está no Apêndice E da dissertação.

**Etapa 1 — Caracterizar a campanha.** O usuário descreve a campanha no perfil (§7.1), antes de escolher qualquer método.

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

**Etapa 2 — Classificar os métodos.** O usuário preenche uma ficha por método (§7.2), a partir do *survey* (Nunes et al., 2026) e das fontes primárias. O mapa prático do *survey* orienta a triagem, mas não substitui a leitura dos métodos nem a avaliação experimental.

*Gate* 2 — comparabilidade e elegibilidade. Pergunta: os candidatos têm papel e elegibilidade e são comparáveis? O *Gate* 2 segue esta ordem para cada método:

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

O HaltSim confere a condição 1. O usuário confere as condições 2 a 5 e registra a conferência na ficha. No exemplo-guia, os nove candidatos formam um só conjunto de comparação, e a família de cada critério fica como informação.

**Etapa 3 — Preparar o contrato.** O usuário preenche o contrato de evidência (§7.3): fixa a referência, as condições, os requisitos, as preferências e o número de campanhas. O contrato ainda não está congelado: o piloto da Etapa 4 pode revisá-lo.

**Etapa 4 — Executar a avaliação.** A etapa tem duas fases, separadas pelo *Gate* 3.

- **Piloto:** o HaltSim testa a implementação e os esquemas de dados, mede o tempo e os recursos, estima a variabilidade para o orçamento e detecta falhas numéricas e de proveniência. Os resultados do piloto podem fundamentar uma revisão do contrato, registrada como emenda, mas não sustentam alegações finais.
- ***Gate* 3 — contrato congelável.** Pergunta: o contrato está completo, sem depender de resultados? O *Gate* 3 confere que os itens do contrato estão preenchidos e faz checagens calculadas em cinco deles: a referência e a sua suficiência (U01), os parâmetros dos critérios (U06), a política de sementes (U08), o número de campanhas (U14) e as expectativas prévias (U26). A aprovação grava o nome de quem aprovou, a data e o *hash* da seção aprovada; a versão congelada do contrato fica no manifesto do congelamento. Se a resposta é "sim", o contrato é congelado. Se é "não", o contrato volta à Etapa 3 e é revisado com o que o piloto mostrou.
- **Campanha principal:** roda com o contrato congelado, com *commit* identificado e árvore de trabalho limpa. Os dados brutos ficam imutáveis, e os desvios são registrados. Métricas, exclusões e regras não mudam depois de vistos os resultados, e parâmetros não são recalibrados sem um contrato novo.

**Etapa 5 — Registrar os resultados e declarar a adequação.** O HaltSim calcula as taxas e produz o registro de resultados de cada condição e cada método (§7.4). Depois, aplica a ordem de decisão a cada candidato e produz a declaração de adequação (§7.5).

**Etapa 6 — Avaliar a aplicabilidade externa.** A etapa só ocorre quando há um caso externo, depois da declaração. Ela verifica a compatibilidade do caso externo, adapta a coleta sem mudar o critério em silêncio, mede o custo real quando possível e reavalia a adequação, sem presumi-la. Nenhum resultado do ambiente sintético sustenta, sozinho, a transferência para o ASA, a AsaPy ou outro domínio.

## 9. Modos de avaliação: replay e parada operacional

A metodologia usa dois modos de avaliação, que diferem no que o custo mede: custo realizado ou custo virtual. Os nomes coincidem com os valores do campo `evaluation_mode` no HaltSim: `operational_stop` e `replay`.

- **Parada operacional (`operational_stop`):** a coleta termina de fato quando o critério chega a um estado terminal. O modo mede o **custo realizado**: as execuções que o critério de fato consumiu. Ele não observa o que aconteceria depois da parada. Estudar esse contrafactual exige um desenho adicional.
- ***Replay* (`replay`):** a campanha roda até o teto e grava a trajetória, *checkpoint* a *checkpoint*. Depois, para cada critério, recupera-se o primeiro *checkpoint* em que ele teria parado. O modo permite comparar todos os critérios, de forma pareada, sobre a mesma trajetória. Ele mede o **custo virtual**: o número de execuções que o critério teria usado. Ele não demonstra redução realizada de tempo ou de execuções.

**Condições de validade.** O *replay* e a parada operacional dão o mesmo tamanho final e a mesma estimativa quando duas condições valem.

1. **O critério é um tempo de parada.** A decisão de parar em $n$ usa só a informação disponível até $n$. Em termos formais, "a decisão de parar no tempo $n$ deve ser mensurável em relação à informação conhecida naquele tempo" (Durrett, 2019, p. 191, tradução nossa). Um critério que olhasse execuções futuras violaria essa condição.
2. **O critério não altera a trajetória.** Os dois modos consomem prefixos da mesma sequência de execuções. Nenhum critério muda as entradas, as sementes ou a ordem das execuções. Yang, Lewis e Frieder (2021, seção 5.4) adotam a mesma condição: os métodos de parada só observam o processo iterativo e, por isso, ele segue a mesma trajetória qualquer que seja o método.

Com as duas condições, o critério em parada operacional vê exatamente o prefixo que veria no *replay*. Logo, ele para no mesmo *checkpoint* e entrega a mesma estimativa. Se uma das condições falhar, o *replay* não representa a parada operacional. No HaltSim, um teste automatizado confere que o *replay* dá o mesmo resultado que a parada operacional para todos os procedimentos compostos.

**Pareamento por números aleatórios comuns.** Rodar todos os critérios sobre a mesma sequência de execuções é usar números aleatórios comuns. A técnica busca reduzir a variância da diferença criando dependência positiva entre as saídas dos critérios comparados (Glasserman; Yao, 1992):
$$\mathrm{Var}\bigl[X^{(1)} - X^{(2)}\bigr] = \mathrm{Var}\bigl[X^{(1)}\bigr] + \mathrm{Var}\bigl[X^{(2)}\bigr] - 2\,\mathrm{Cov}\bigl[X^{(1)}, X^{(2)}\bigr] ,$$
em que $X^{(1)}$ e $X^{(2)}$ são as saídas de dois critérios. Se a covariância é positiva, a variância da diferença cai. Com a mesma sequência de execuções em cada campanha, a diferença entre critérios vem só da regra de parada. O pareamento vale nos dois modos. Na parada operacional, cada critério roda sobre o mesmo plano e os mesmos fluxos de números aleatórios da campanha. No *replay*, todos leem a mesma trajetória gravada.

## 10. Incerteza Monte Carlo, número de campanhas e referência

As taxas dos requisitos de adequação e a taxa de `n_max_reached` são estimativas Monte Carlo. Médias de custo e de erro também têm incerteza. O contrato de evidência define a métrica principal cuja incerteza é controlada, o intervalo ou o erro-padrão usado, a precisão Monte Carlo desejada, o número inicial de campanhas, a regra de expansão, se houver, e o limite computacional. O HaltSim não declara evidência insuficiente quando o limite computacional impede a conclusão: esse caso fica com quem aplica a metodologia.

**Número de campanhas.** O número de campanhas vem de um cálculo exato do intervalo de Wilson (§7.3). Ele deve cumprir duas condições:

1. o resultado inconclusivo não pode ocorrer;
2. a largura do intervalo de 95% deve ficar menor que $m - \tau$ em toda a faixa de taxas entre $\tau$ e $m$.

Com $\tau = 93\%$ e $m = 95\%$, a primeira condição vale a partir de 2.146 campanhas, e a segunda, a partir de 2.505. O contrato do exemplo-guia fixa 2.540 campanhas por condição e método. Com 2.540 campanhas, a taxa de conclusão e a incerteza declarada, de limiar único em 90%, têm intervalo de Wilson com semi-largura de cerca de 1,2 ponto percentual.

O ponto de partida é a fórmula de Morris, White e Crowther (2019, eq. 1) para o número de repetições de um estudo de simulação, com uma taxa esperada $p$ no lugar da cobertura esperada e um erro-padrão alvo $\mathrm{EP}$:
$$N = \frac{p\,(1-p)}{\mathrm{EP}^2} .$$
Para a regra de julgamento com meta e limite tolerado, a largura do intervalo de 95% deve ficar abaixo de $m - \tau$. Isso dá $\mathrm{EP} \le (m - \tau)/(2 \times 1{,}96)$. Com $p = 0{,}95$ e $m - \tau = 2$ pontos percentuais, $\mathrm{EP} \approx 0{,}0051$ e $N \approx 1.825$ campanhas por condição. A fórmula usa a aproximação normal e exige escolher $p$. O cálculo exato dispensa essa escolha, e por isso a metodologia o usa. A diferença importa: com 1.825 campanhas, a largura do intervalo de Wilson em 93% é de 2,35 pontos percentuais, acima de $m - \tau$.

**Referências.** A referência pode ser analítica, quando a quantidade é conhecida por construção; numérica, quando é uma aproximação de alta precisão com incerteza quantificada; ou empírica, quando vem de uma campanha de alta amostragem. Sem referência, só critérios internos podem ser avaliados. O contrato define, para a referência:

- o estimando;
- o método, o tamanho e a semente;
- a incerteza;
- o critério de suficiência, fixado antes;
- o uso da estimativa pontual;
- o efeito da incerteza sobre o erro, a contenção e a decisão;
- a necessidade de referências independentes;
- as limitações.

Uma referência empírica não é chamada de "valor verdadeiro" (*ground truth*).

Na instância da média avaliada na dissertação, cada saída tem uma referência empírica Monte Carlo própria em cada condição, independente das campanhas avaliadas. Todas seguem uma só regra: uma rodada preliminar de 10.000 execuções, o tamanho final fixado antes e a meta de semi-largura relativa de 0,1% a 99% de confiança.

**Referência mais precisa que o critério.** A referência precisa ser mais precisa que a incerteza que o critério declara. Sem isso, a exatidão do critério não é julgável. Um dos estudos do *survey* julga um método com uma referência menos precisa que o próprio método (Dang et al., 2021, Tabela 6). No exemplo-guia, a semi-largura relativa da referência é de 0,1%, a 99% de confiança, e a semi-largura alvo dos critérios é de 2% de $r$, 20 vezes maior. A regra vale para qualquer instância da metodologia: ela faz parte do ponto de extensão da referência (§12).

**Extensões sucessivas da referência.** Enquanto a referência de uma condição não atinge a meta de precisão, o executor faz uma nova extensão, em três passos:

1. calcula o tamanho planejado com a amostra acumulada;
2. continua os mesmos fluxos de números aleatórios da rodada até esse tamanho;
3. avalia a meta de novo.

Cada extensão fica registrada com manifesto próprio. Assim, toda referência usada na campanha atende à meta. A regra tem um limite: estender até atingir a precisão também é uma regra de parada sequencial, e a cobertura de 99% do intervalo da referência não é garantida. O relatório de verificação de cada extensão registra essa ressalva.

**Referência da condição de dependência.** Na referência da condição de dependência, cada execução sorteia o seu próprio fator do dia. Na configuração do HaltSim, isso é `reference_block_size = 1`. A campanha continua com blocos de 25 execuções. O fator do dia é multiplicativo e tem média 1. Por isso, a média da resposta é a mesma com blocos ou sem blocos, e só o cálculo da precisão muda. A regra de tamanho da referência usa a fórmula de amostras independentes. Com blocos de 25, o efeito de desenho é 3,3, e essa fórmula subestimaria a semi-largura em $\sqrt{3{,}3} \approx 1{,}82$ vez, de modo que a meta de 0,1% não seria real. Com a escolha, a regra da referência é a mesma nas três condições. A dependência entre execuções existe só na campanha, onde ela testa o pressuposto de independência dos critérios. Uma condição de dependência em que o fator não seja multiplicativo com média 1 exige outra análise.

## 11. Proveniência e reprodutibilidade

Cada rodada grava um manifesto que liga os resultados à configuração, ao código e aos dados que os produziram.

A metodologia exige **reprodutibilidade por versão**: configuração, código e instruções ficam numa revisão identificada. No HaltSim, o congelamento do contrato recusa uma árvore de trabalho com mudanças não registradas. A rodada não a recusa: ela grava o estado da árvore e, se houver, o *patch* das mudanças.

**Registro de cada rodada.** O manifesto de cada rodada registra: identificador e data; *commit* e estado da árvore de trabalho; *hashes* de código, configuração e dados; as versões do Python e do NumPy; cenário e modelos; candidatos, versões, papéis e parâmetros; política de sementes; campanhas planejadas e realizadas; arquivos produzidos; falhas, novas tentativas e desvios; relação entre brutos e derivados; e o comando executável. O manifesto não tem campo para o sistema operacional.

**Auditabilidade e repetibilidade.** A metodologia distingue, além da reprodutibilidade por versão, duas propriedades.

- A **auditabilidade** é a possibilidade de determinar exatamente o que foi executado, mesmo que a reconstrução dependa de *commit*, *patch* e *hashes*.
- A **repetibilidade** é a execução de novo pela mesma equipe, com o mesmo código, configuração, ambiente e sementes.

**Pacotes.** A campanha principal produz dois pacotes, identificados por SHA-256.

- O **pacote pré-execução** é congelado antes da campanha. No HaltSim, o congelamento grava a configuração, o perfil, as fichas e o contrato em Markdown e o manifesto. Os comandos de instalação e execução, a estimativa de recursos, as fórmulas e as tolerâncias numéricas ficam num documento escrito à mão.
- O **pacote pós-resultados** referencia o pacote pré-execução e acrescenta dados brutos e derivados, manifesto, registro de resultados, declarações de adequação, falhas, desvios e relatório de verificação.

**Comparação entre rodadas.** A metodologia prevê comparar uma nova rodada com a original em três grupos de campos:

- campos exatos: planos, sementes, identificadores, contagens, motivos de parada e estados;
- campos numéricos, com as tolerâncias numéricas congeladas no contrato;
- metadados variáveis: horários, nome da máquina, caminhos e tempo de execução.

O HaltSim guarda as tolerâncias, mas não tem uma ferramenta que compare rodadas com elas. *Hashes* mostram a integridade dos bytes, não a reprodução.

## 12. Alcance fora da média escalar

Esta seção retoma o núcleo e os pontos de extensão da §4 e mostra o que muda em cada família fora da média escalar. A base é a leitura dos 54 estudos primários do *survey* (Nunes et al., 2026).

**Os seis pontos de extensão em outras famílias.** A tabela lista, para cada ponto, o conteúdo da instância da média e exemplos das outras famílias. Na tabela, $\delta$ é a diferença que a aplicação considera indiferente.

| Ponto de extensão | O que define | Instância da média | Outras famílias (exemplos) |
|---|---|---|---|
| Evento por campanha | O que conta como acerto numa campanha | $\lvert \bar{x} - r \rvert \le d$ | Decisão discreta: saída aceitável, isto é, a melhor alternativa ou uma a até $\delta$ dela. Risco: perda realizada ou *regret* contra o oráculo, um valor contínuo. Estado operacional: um evento por saída. Recursos: lacuna ou erro relativo até uma tolerância. Outros parâmetros da família 1: $\lvert \hat{\theta} - \theta \rvert \le d$ ou evento conjunto |
| Referência | O que precisa ser conhecido para julgar o evento | $r$ empírica, uma por condição | Ordem verdadeira das alternativas; tamanho ótimo $n^*$ do oráculo; ótimo, função ou evento raro; estado verdadeiro, quase nunca observável |
| Regra de julgamento | Como a taxa ou a média do evento é julgada contra meta e limite tolerado | Intervalo de Wilson, com meta e limite tolerado | Risco: média com intervalo $t$, com a mesma lógica nos limites. Estado operacional: meta vinda da aplicação, com julgamento nos dois sentidos. Regra de agregação entre componentes |
| Custo | Unidade de custo e lugar do custo na decisão | Número de execuções, comparado só depois dos requisitos de adequação | Risco: custo amostral dentro do objetivo (risco = perda + custo). Recursos: tempo ou transmissões, com custo diferente por amostra |
| Incerteza declarada | O que o critério declara ao parar | $h \le d\,(1+\varepsilon)$ | Não se aplica em 16 dos 24 estudos das famílias 2 a 5; nenhum procedimento da família 3 declara intervalo |
| Geração das observações | Como as observações nascem dentro da campanha | Execuções independentes, acumuladas em lotes | Corrida longa em regime estacionário, com aquecimento e lote decididos pelo procedimento; dependência AR(1) ou de Markov; alocação ou aquisição que depende das respostas anteriores |

**Teste de generalidade.** A dissertação testa essa divisão no contrato de evidência. Ela preenche os 14 itens de decisão para o exemplo-guia e para uma campanha hipotética de outra família: a estimação do quantil de 95% do tempo de espera numa fila, com um procedimento como o Sequest (Alexopoulos et al., 2019). Só mudam de forma os itens ligados a quatro pontos de extensão: referência, evento por campanha, custo e geração das observações. Nos itens 3, 4 e 11, muda só o conteúdo de cada campanha: os candidatos, os parâmetros e os limites de transferência. Os demais itens ficam iguais.

**Geração das observações.** Em 13 estudos da família 1, as observações de uma campanha não são execuções independentes. Há três casos: análise de regime estacionário com uma corrida longa (Alexopoulos et al., 2019; Dong; Glynn, 2019); dependência entre observações, como num processo AR(1) (Sajjadipanah; Mahmoudi; Zamani, 2021); e alocação adaptativa, em que a próxima observação depende das anteriores (Bandyopadhyay; Biswas, 2015; Park, 2016; Gürel et al., 2025). O mesmo ponto aparece nas famílias 3 e 5 (Karmakar; Mukhopadhyay, 2019; Semelhago et al., 2022; Zhao et al., 2021). Nos estudos com réplicas, as campanhas são tratadas como independentes entre si; Zhao et al. (2021) rodam uma execução por caso. Por isso, a campanha continua como unidade experimental, e o intervalo de Wilson entre campanhas continua válido. O que muda é a estrutura dentro da campanha. Com ela mudam quatro itens do contrato: lote e *checkpoints* (U07), sementes (U08), o pareamento entre métodos nas verificações técnicas (U09) e o modo de avaliação (U15). O exemplo-guia preenche esse ponto com execuções independentes. A unidade amostral da §5.1 é, portanto, conteúdo da instância da média, e não regra do núcleo.

**O que vale em cada família.** A tabela mostra, para cada parte da metodologia, o que acontece fora da média escalar.

| Parte da metodologia | Fora da média escalar | Pontos de extensão | Evidência (24 estudos das famílias 2 a 5) |
|---|---|---|---|
| Etapas 4 e 6; verificações técnicas e diagnósticos | Valem para qualquer família, com ajustes pontuais | Geração das observações | Valem como estão em 15 (Etapa 4), 21 (Etapa 6), 16 (verificações técnicas) e 17 (diagnósticos) dos 24 estudos |
| Etapas 1, 2, 3 e 5; condições nominal e adversas; taxa de conclusão | Vale a estrutura; o conteúdo dos artefatos muda em todas as famílias | Todos, menos a incerteza declarada | Valem como estão em no máximo 9 dos 24 estudos; nos demais, adaptam |
| Estados da declaração e seleção condicional; ordem "requisitos antes do custo" | Valem como estão nas famílias 2 e 5; adaptam nas famílias 3 e 4 | Regra de julgamento e custo | A família 3 põe o custo dentro do objetivo em 10 dos 11 estudos |
| Incerteza declarada; evento $\lvert \bar{x} - r \rvert \le d$ | Específicos da média escalar | Evento por campanha, referência e incerteza declarada | A incerteza declarada não se aplica em 16 dos 24 estudos; o evento de exatidão adapta ou não se aplica em todos |

Na família 1, 13 estudos pedem conteúdo próprio na geração das observações, 2 em parte, e os outros 23 cabem nos outros cinco pontos. Os 24 estudos das famílias 2 a 5 e os 38 da família 1 somam 62, mais que os 54 do *survey*, porque 8 estudos têm contribuições nas duas partes.

Em resumo, as Etapas 4 e 6, as verificações técnicas e os diagnósticos se mantêm para qualquer família. Só a incerteza declarada e o evento de exatidão contra $r$ são específicos da média escalar. As demais partes se adaptam conforme a família.

A fronteira do escopo não está no estimando. Ela está na razão terminal e na forma da garantia. Zhuang e Bhattacharjee (2021) estimam uma média, mas sob risco, e o estudo já exige adaptação.

## 13. HaltSim

O HaltSim é a instanciação da metodologia em *software*. Ele é um pacote Python (`sandbox_aero`) que executa campanhas, aplica os critérios de parada e grava os resultados com proveniência. O HaltSim não é uma ponte para o ASA e não se conecta a ele, nem à biblioteca AsaPy: a regra da AsaPy é reimplementada no HaltSim.

**O que a metodologia exige do HaltSim.** O HaltSim implementa as interfaces de que a metodologia precisa, e não funções especulativas. Para a campanha principal, ele precisa de 13 interfaces, em três blocos:

- **entrada:** perfis e configurações explícitos; métodos com papéis neutros e elegibilidade para a declaração de adequação; referências identificadas; e campanhas repetidas e sementes;
- **execução:** critérios com evidência auditável em cada *checkpoint*; execução em lotes; teto e `n_max_reached`; e modo de avaliação registrado;
- **relato:** resultados brutos e agregados; verificações técnicas e requisitos de adequação separados; custo virtual separado do realizado; manifesto da rodada; e relato por requisito, sem escore universal.

A implementação só cresce quando o protocolo exige.

**Arquitetura.** O HaltSim usa uma arquitetura de portas e adaptadores, também chamada hexagonal (Cockburn, 2005). O princípio é: *o procedimento decide; o motor executa*. O centro da arquitetura depende de três interfaces pequenas, as portas: uma fonte de entradas (`SampleSource`), um executor de cenário (`ScenarioExecutor`) e um procedimento de parada (`Procedure`). As implementações concretas dependem dessas interfaces, e não o contrário. Cada procedimento guarda o próprio estado, calcula a própria estatística e pede o número de execuções de que precisa. Assim, critérios de dois estágios, multiestágio e por grupos convivem sem mudar o motor. O executor da campanha registra o estado terminal de cada campanha de cada método:

| Estado terminal | Significado |
|---|---|
| `completed` | O critério parou pela própria regra |
| `n_max_reached` | A campanha chegou ao teto sem o critério parar. Nunca conta como sucesso: na taxa de conclusão, conta como não conclusão |
| `budget_insufficient` | O critério pediu um estágio ou um grupo que não cabe no orçamento restante. Na taxa de conclusão, conta como não conclusão |
| `source_exhausted` | A fonte de entradas acabou antes do pedido. É uma falha técnica |
| `failed` | Uma exceção na execução. É uma falha técnica: a evidência fica preservada, e a rodada para, sem nova tentativa |

No *replay*, a trajetória é simulada uma vez e gravada, e cada procedimento recebe um cursor novo sobre as respostas gravadas. O adaptador nunca executa o cenário de novo e recusa entradas fora da gravação. O manifesto registra o modo (`evaluation_mode`) e o tipo de custo (`cost_status`).

**Módulo do estudo de simulação.** A campanha principal roda no módulo `study/`, também em portas e adaptadores. O módulo tem cinco partes: as condições; a referência por condição; a campanha pareada; a avaliação dos requisitos de adequação e da declaração; e a avaliação da própria metodologia, que avalia a pesquisa e não é etapa de uso (§3). Uma configuração JSON define o cenário, as condições, os métodos, as sementes e as regras do contrato.

**Linha de comando.** O HaltSim tem dois pontos de entrada, que chamam o mesmo núcleo: a linha de comando `sandbox-aero` e um protótipo de interface local. Os sete subcomandos do estudo leem a configuração JSON. Quatro formam o fluxo da campanha principal: `study-reference`, `study-campaign`, `study-resume` e `study-evaluate`. Os outros três são `study-set-reference`, `study-asa-reference` e `study-replay`.

| Subcomando | O que faz | O que grava |
|---|---|---|
| `study-reference` | Roda a referência $r$ de cada condição: a rodada preliminar, o tamanho final e as extensões sucessivas (§10) | `config-snapshot.json` na pasta da rodada e, por estágio, `observations.csv` (`additional_observations.csv` nas extensões), `summary.json`, `manifest.json` e `verification-report.md` |
| `study-set-reference` | Copia $r$ do último estágio da referência para a configuração | A própria configuração |
| `study-campaign` | Roda todos os métodos sobre as mesmas execuções de cada campanha, com parada operacional e custo realizado | `config-snapshot.json`, `working-tree.patch` e `manifest.json`; por campanha, `plan.json`, os resultados de cada método e `record.json`; e `records.jsonl` por condição |
| `study-resume` | Continua uma rodada interrompida com a configuração gravada e recusa código diferente do código da primeira tentativa | A mesma rodada |
| `study-evaluate` | Calcula a taxa de conclusão, a incerteza declarada, a exatidão, os diagnósticos, o custo, a declaração de adequação e a seleção condicional, num prefixo das campanhas da rodada (por padrão, todas) | `summary.json`, `table.csv` e `manifest.json` |
| `study-asa-reference` | Calcula $r$ a partir das rodadas de referência gravadas por um simulador externo | Resumo da referência |
| `study-replay` | Avalia por *replay* uma rodada fechada de um simulador externo, que rodou $n_{\max}$ execuções por campanha; o custo é virtual | `records.jsonl`, `summary.json`, `table.csv` e `manifest.json` |

Os comandos que criam uma rodada ou uma avaliação exigem uma pasta de saída nova e não sobrescrevem arquivos. Uma falha técnica preserva a evidência e para a rodada, sem nova tentativa. Use `uv run sandbox-aero <subcomando> --help` para ver as opções de cada subcomando.

**Protótipo de interface.** O protótipo de interface é um app local em Streamlit, aberto com `uv run streamlit run src/sandbox_aero/study_app/main.py` na raiz do repositório. Ele funciona como adaptador de entrada, como a linha de comando: só chama o módulo `study/` e não tem regra própria. O app guia as Etapas 1 a 5 em passos numerados, confere os *Gates* e roda os subcomandos num processo separado. Cada estudo fica numa pasta própria, dentro de `outputs/estudos/` ou da pasta definida em `HALTSIM_WORK_FOLDER`. A tabela mostra onde cada artefato é gerado.

| Etapa | Passos no app | Artefato | Arquivos na pasta do estudo |
|---|---|---|---|
| 1 | 1.1 a 1.4: campos do perfil; 1.5: *Gate* 1 | Perfil da campanha (A1) | Seção A1 de `estudo.json`; aprovação em `aprovacoes.json` |
| 2 | 2.1 a 2.4: fichas; 2.5: conjunto de comparação e *Gate* 2 | Fichas dos métodos (A2) | Seção A2 de `estudo.json`; aprovação em `aprovacoes.json` |
| 3 | 3.1 a 3.6: configuração de execução e itens do contrato; 3.7: conferência prévia | Contrato de evidência (A3) | Seção A3 de `estudo.json` |
| 4 | 4.1: referência $r$; 4.2: *Gate* 3; 4.3: congelamento; 4.4: piloto, opcional; 4.5: campanha principal | Contrato congelado | `referencia/<nome>/`; aprovação em `aprovacoes.json`; `congelado/<versão>/`, com `a3-config.json`, `a1.md`, `a2.md`, `a3.md` e `manifest.json`; `rodadas/<nome>/`, com o piloto em `rodadas/piloto-exploratorio-<nome>/` |
| 5 | 5.1: avaliação; 5.2: registro de resultados e declaração de adequação | Registro de resultados (A4) e declaração de adequação (A5) | `avaliacoes/<nome>/`, com `summary.json` (inclui a declaração de cada método), `table.csv` e `manifest.json`; `relatorios/<nome>/`, com os rascunhos `a4.md` e `a5.md`, `expectativas-vs-resultado.md` e `avaliacao-metodologia.md` |

No HaltSim, um piloto feito depois do congelamento cancela a aprovação do *Gate* 3 e exige uma nova versão congelada, de modo que a versão usada na campanha principal é sempre posterior ao piloto.

Cada aprovação de *Gate* grava o nome de quem aprovou, a data e o *hash* SHA-256 da seção aprovada, e perde a validade quando a seção muda. O congelamento exige os três *Gates* aprovados e válidos e a árvore de trabalho limpa. O manifesto do congelamento grava o *hash* SHA-256 dos arquivos congelados, deste documento e do arquivo de versões das dependências (`uv.lock`). Antes de gerar o registro de resultados e a declaração de adequação, o HaltSim confere a avaliação contra o contrato congelado, e uma divergência bloqueia a declaração (§7.4). O registro de resultados e a declaração de adequação gerados são rascunhos, que o usuário revisa.

Cada item dos artefatos tem um de quatro tipos, e o app trata cada tipo de um modo:

- **automático:** a rodada gera o valor sem decisão (*hash*, *commit*, ambiente, contagens). O item aparece preenchido e sem edição;
- **derivado:** uma regra determinística calcula o valor a partir de dados e de decisões já tomadas (intervalo de Wilson, resultado do julgamento, estado da declaração, número de campanhas). O item mostra a regra e as entradas;
- **decisão:** escolha humana que muda o experimento e exige justificativa. O item pede valor e justificativa e bloqueia o *Gate* se faltar;
- **texto livre:** descrição ou justificativa sem efeito em regra. O item traz um exemplo do consumo de combustível; quando não se aplica, escreva isso com o motivo.

O app roda só na máquina local, sem servidor, *login* nem vários usuários. A Etapa 6 e o modo *replay* ficam fora dele e usam a linha de comando. O protótipo não muda nenhuma regra da metodologia.

## 14. Métodos implementados no HaltSim

A tabela lista os métodos implementados no HaltSim. O nome no código é o valor da chave `name` de cada método na configuração JSON. O módulo de cada método fica em `src/sandbox_aero/stopping/<nome no código>_procedure.py`, exceto o da AsaPy-i, que fica em `asapy_inspired_procedure.py`. A família é a do *survey* (§4). O algoritmo de cada método, com o que a implementação muda em relação à fonte, está no Apêndice F da dissertação.

| Código | Nome | Nome no código | Regra terminal | Família do *survey* | Fonte |
|---|---|---|---|---|---|
| C01 | Magnitude relativa | `relative_magnitude` | Limiar relativo | 1, contribuição transversal | Regra $T_2$ de Flegal e Gong (2015) |
| C02 | STS relativo | `sts_relative` | Limiar relativo | 1, estimação da média | Dong e Glynn (2019) |
| C03 | Chow–Robbins | `chow_robbins` | Limiar absoluto | 1, estimação da média | Chow e Robbins (1965), na forma de Mukhopadhyay e Zhang (2020) |
| C04 | Steland–Chang | `steland_chang` | Limiar absoluto | 1, estimação da média | Steland e Chang (2021) |
| C05 | Hu multiestágio | `hu_multistage` | Limiar absoluto | 1, estimação da média | Hu (2021) |
| C06 | Hu duplamente sequencial | `hu_double_sequential` | Limiar absoluto | 1, estimação da média | Hu (2022) |
| C07 | Contraste por grupos | `grouped_contrast` | Limiar absoluto | 1, estimação da média | Mukhopadhyay e Wang (2020a) |
| C08 | Variância por grupos | `grouped_variance` | Limiar absoluto | 1, estimação da média | Mukhopadhyay e Wang (2020b) |
| Naive | FWCI elementar | `naive_fwci` | Limiar relativo | 1, estimação da média | Regra do HaltSim (Nunes; Dantas; Dias, 2026) |
| Confirmed | FWCI confirmado | `confirmed_fwci` | Limiar relativo | 1, estimação da média | Regra do HaltSim (Nunes; Dantas; Dias, 2026), inspirada nos procedimentos de cruzamentos múltiplos de Mukhopadhyay e Poruthotage (2013) |
| Fixed | Orçamento fixo | `fixed_budget` | — (usa sempre $n_{\max}$ execuções) | — | Regra do HaltSim |
| AsaPy | Regra da AsaPy | `asapy_basic_stop` | Estabilização relativa | Fora da família 1; o guia do *survey* liga a estabilização à família 4 | Heurística de Dantas et al. (2024, seção 3.2), implementada na AsaPy como `basic_stop` (ASA-Simulation, 2024) |
| AsaPy-i | Variante inspirada na AsaPy | `asapy_relative_change` | Estabilização relativa | Fora da família 1; o guia do *survey* liga a estabilização à família 4 | Regra do HaltSim (Nunes; Dantas; Dias, 2026) |

FWCI: intervalo de confiança de largura fixa (*fixed-width confidence interval*). STS: séries temporais padronizadas (*standardized time series*). A AsaPy-i difere da regra da AsaPy em dois pontos: exige o mínimo $n_{\min}$ e usa comparação não estrita.

## 15. Referências

ALEXOPOULOS, Christos; GOLDSMAN, David; MOKASHI, Anup C.; TIEN, Kai-Wen; WILSON, James R. Sequest: a sequential procedure for estimating quantiles in steady-state simulations. **Operations Research**, v. 67, n. 4, p. 1162-1183, 2019. DOI: 10.1287/opre.2018.1829.

ANDRADÓTTIR, Sigrún; KIM, Seong-Hee. Fully sequential procedures for comparing constrained systems via simulation. **Naval Research Logistics**, v. 57, p. 403-421, 2010. DOI: 10.1002/nav.20408.

ASA-SIMULATION. **AsaPy**: módulo execution_controller. [*S. l.*]: GitHub, 2024. Repositório ASA-Simulation/asapy, *commit* 77928c1. Disponível em: https://github.com/ASA-Simulation/asapy/blob/77928c1794ac366fdfa9adfbaeea8dd82ea29292/asapy/execution_controller.py. Acesso em: 16 nov. 2026.

BANDYOPADHYAY, Uttam; BISWAS, Atanu. Sequential and two-stage fixed-width confidence interval estimation in response-adaptive designs. **Sequential Analysis**, v. 34, n. 3, p. 350-363, 2015. DOI: 10.1080/07474946.2015.1063261.

BROWN, Lawrence D.; CAI, T. Tony; DASGUPTA, Anirban. Interval estimation for a binomial proportion. **Statistical Science**, v. 16, n. 2, p. 101-133, 2001. DOI: 10.1214/ss/1009213286.

CHOW, Y. S.; ROBBINS, Herbert. On the asymptotic theory of fixed-width sequential confidence intervals for the mean. **The Annals of Mathematical Statistics**, v. 36, n. 2, p. 457-462, 1965. DOI: 10.1214/aoms/1177700156.

COCKBURN, Alistair. **The hexagonal (ports & adapters) architecture**. [*S. l.*]: Humans and Technology, 2005. HaT Technical Report 2005.02. Disponível em: https://alistair.cockburn.us/hexagonal-architecture/. Acesso em: 21 out. 2026.

DANG, Chao; WEI, Pengfei; SONG, Jingwen; BEER, Michael. Estimation of failure probability function under imprecise probabilities by active learning–augmented probabilistic integration. **ASCE-ASME Journal of Risk and Uncertainty in Engineering Systems, Part A: Civil Engineering**, v. 7, n. 4, 04021054, 2021. DOI: 10.1061/AJRUA6.0001179.

DANTAS, Joao P. A.; SILVA, Samara R.; GOMES, Vitor C. F.; COSTA, Andre N.; SAMERSLA, Adrisson R.; GERALDO, Diego; MÁXIMO, Marcos R. O. A.; YONEYAMA, Takashi. AsaPy: a Python library for aerospace simulation analysis. *In*: ACM SIGSIM CONFERENCE ON PRINCIPLES OF ADVANCED DISCRETE SIMULATION, 38., 2024, Atlanta. **Proceedings** [...]. Atlanta: ACM, 2024. p. 15-24. DOI: 10.1145/3615979.3656063.

DONG, Jing; GLYNN, Peter W. The asymptotic validity of sequential stopping rules for confidence interval construction using standardized time series. *In*: WINTER SIMULATION CONFERENCE (WSC), 2019, National Harbor. **Proceedings** [...]. National Harbor: IEEE, 2019. p. 332-343. DOI: 10.1109/WSC40007.2019.9004929.

DURRETT, Rick. **Probability**: theory and examples. 5. ed. Cambridge: Cambridge University Press, 2019. DOI: 10.1017/9781108591034.

FLEGAL, James M.; GONG, Lei. Relative fixed-width stopping rules for Markov chain Monte Carlo simulations. **Statistica Sinica**, v. 25, n. 2, p. 655-675, 2015. DOI: 10.5705/ss.2013.209.

GLASSERMAN, Paul; YAO, David D. Some guidelines and guarantees for common random numbers. **Management Science**, v. 38, n. 6, p. 884-908, 1992. DOI: 10.1287/mnsc.38.6.884.

GONG, Lei; FLEGAL, James M. A practical sequential stopping rule for high-dimensional Markov chain Monte Carlo. **Journal of Computational and Graphical Statistics**, v. 25, n. 3, p. 684-700, 2016. DOI: 10.1080/10618600.2015.1044092.

GÜREL, Sungur; ŞAHIN, Murat; UYSAL, İbrahim; İBILEME, Ali; GÜNDÜZ, Tuba. Adaptive selection algorithm and standard error termination rule in comparative judgement: an application for assessing writing skills. **Education and Science**, v. 50, p. 93-110, 2025. DOI: 10.15390/eb.2025.14123.

HU, Jun. Improving Hall's accelerated sequential procedure: generalized multistage fixed-width confidence intervals for a normal mean. **Methodology and Computing in Applied Probability**, v. 23, n. 3, p. 823-835, 2021. DOI: 10.1007/s11009-020-09786-x.

HU, Jun. A double-sequential sampling scheme. **Communications in Statistics - Theory and Methods**, v. 51, n. 18, p. 6319-6333, 2022. DOI: 10.1080/03610926.2020.1860225.

INSTITUTO NACIONAL DE METROLOGIA, QUALIDADE E TECNOLOGIA (INMETRO). **Vocabulário Internacional de Metrologia**: conceitos fundamentais e gerais e termos associados (VIM 2012). 1. ed. luso-brasileira. Rio de Janeiro: Inmetro, 2012. Tradução de JCGM 200:2012.

KARMAKAR, Bikram; MUKHOPADHYAY, Indranil. Risk-efficient sequential estimation of multivariate random coefficient autoregressive process. **Sequential Analysis**, v. 38, n. 1, p. 26-45, 2019. DOI: 10.1080/07474946.2019.1574441.

KAWAI, Reiichiro. Sequential stopping rules malfunctioning. **Monte Carlo Methods and Applications**, 2026. No prelo. DOI: 10.1515/mcma-2026-3018.

LAW, Averill M. **Simulation modeling and analysis**. 5. ed. New York: McGraw-Hill Education, 2015.

LAW, Averill M.; KELTON, W. David. Confidence intervals for steady-state simulations II: a survey of sequential procedures. **Management Science**, v. 28, n. 5, p. 550-562, 1982. DOI: 10.1287/mnsc.28.5.550.

MORRIS, Tim P.; WHITE, Ian R.; CROWTHER, Michael J. Using simulation studies to evaluate statistical methods. **Statistics in Medicine**, v. 38, n. 11, p. 2074-2102, 2019. DOI: 10.1002/sim.8086.

MUKHOPADHYAY, Nitis; PORUTHOTAGE, Sankha Muthu. Sequential fixed-width confidence interval procedures for the mean under multiple boundary crossings. **Sequential Analysis**, v. 32, n. 1, p. 83-109, 2013. DOI: 10.1080/07474946.2013.751851.

MUKHOPADHYAY, Nitis; WANG, Zhe. Purely sequential FWCI and MRPE problems for the mean of a normal population by sampling in groups with illustrations using breast cancer data. **Sequential Analysis**, v. 39, n. 2, p. 176-213, 2020a. DOI: 10.1080/07474946.2020.1766893.

MUKHOPADHYAY, Nitis; WANG, Zhe. Purely sequential estimation problems for the mean of a normal population by sampling in groups under permutations within each group and illustrations. **Sequential Analysis**, v. 39, n. 4, p. 484-519, 2020b. DOI: 10.1080/07474946.2020.1826786.

MUKHOPADHYAY, Nitis; ZHANG, Chen. EDA on the asymptotic normality of the standardized sequential stopping times, part-II: distribution-free models. **Sequential Analysis**, v. 39, n. 3, p. 367-398, 2020. DOI: 10.1080/07474946.2020.1823193.

NUNES, Artur Ligieri. **Critérios de parada em campanhas de simulação estocástica**: uma metodologia experimental para avaliação e seleção condicional. 2027. Dissertação (Mestrado em Engenharia Eletrônica e Computação) – Instituto Tecnológico de Aeronáutica, São José dos Campos, 2027.

NUNES, Artur Ligieri; DANTAS, Joao P. A.; DIAS, Luiz Alberto Vieira. HaltSim: uma ferramenta de avaliação para critérios de parada em simulações estocásticas. *In*: SIMPÓSIO DE APLICAÇÕES OPERACIONAIS EM ÁREAS DE DEFESA (SIGE), 28., 2026, São José dos Campos. **Anais** [...]. São José dos Campos: Instituto Tecnológico de Aeronáutica, 2026. p. 110-115. ISSN 1983-7402. Disponível em: https://www.sige.ita.br/edicoes-anteriores/2026/TRABALHOS/Artigos-com-ISSN/haltsim-uma-ferramenta-de-avaliacao-para-criterios-de-parada-em-simulacoes-estocasticas.pdf. Acesso em: 23 out. 2026.

NUNES, Artur Ligieri; MOREIRA, Guilherme; DANTAS, Joao P. A.; DIAS, Luiz Alberto Vieira. Stopping criteria in simulation: a survey of methods, applications, challenges, and future directions. **IEEE Access**, v. 14, p. 163138-163158, 2026. DOI: 10.1109/ACCESS.2026.3744986.

PARK, Eunsik. Comparison of sequential estimation in response-adaptive designs with and without covariate-adjustment. **Communications for Statistical Applications and Methods**, v. 23, n. 4, p. 287-296, 2016. DOI: 10.5351/csam.2016.23.4.287.

PAWEL, Samuel; KOOK, Lucas; REEVE, Kelly. Pitfalls and potentials in simulation studies: questionable research practices in comparative simulation studies allow for spurious claims of superiority of any method. **Biometrical Journal**, v. 66, n. 1, 2200091, 2024. DOI: 10.1002/bimj.202200091.

SAJJADIPANAH, Soudabe; MAHMOUDI, Eisa; ZAMANI, Mohammadsadegh. Two-stage procedure in a first-order autoregressive process and comparison with a purely sequential procedure. **Sequential Analysis**, v. 40, n. 4, p. 466-481, 2021. DOI: 10.1080/07474946.2021.2010404.

SEMELHAGO, Mark; NELSON, Barry L.; SONG, Eunhye; WÄCHTER, Andreas. Object-oriented implementation and parallelization of the rapid Gaussian Markov improvement algorithm. *In*: WINTER SIMULATION CONFERENCE (WSC), 2022, Singapore. **Proceedings** [...]. Singapore: IEEE, 2022. p. 3158-3169. DOI: 10.1109/WSC57314.2022.10015429.

SIEPE, Björn S.; BARTOŠ, František; MORRIS, Tim P.; BOULESTEIX, Anne-Laure; HECK, Daniel W.; PAWEL, Samuel. Simulation studies for methodological research in psychology: a standardized template for planning, preregistration, and reporting. **Psychological Methods**, 2024. Publicação *online* antecipada. DOI: 10.1037/met0000695.

SINGHAM, Dashi I. Selecting stopping rules for confidence interval procedures. **ACM Transactions on Modeling and Computer Simulation**, v. 24, n. 3, p. 1-18, 2014. DOI: 10.1145/2627734.

STELAND, Ansgar; CHANG, Yuan-Tsung. High-confidence nonparametric fixed-width uncertainty intervals and applications to projected high-dimensional data and common mean estimation. **Sequential Analysis**, v. 40, n. 1, p. 97-124, 2021. DOI: 10.1080/07474946.2021.1847966.

WILSON, Edwin B. Probable inference, the law of succession, and statistical inference. **Journal of the American Statistical Association**, v. 22, n. 158, p. 209-212, 1927. DOI: 10.1080/01621459.1927.10502953.

YANG, Eugene; LEWIS, David D.; FRIEDER, Ophir. Heuristic stopping rules for technology-assisted review. *In*: ACM SYMPOSIUM ON DOCUMENT ENGINEERING (DocEng '21), 21., 2021, [*on-line*]. **Proceedings** [...]. New York: ACM, 2021. p. 1-10. DOI: 10.1145/3469096.3469873.

ZHAO, Yuan; HAN, Yihong; LIU, Yi; XIE, Kaigui; LI, Wenyuan; YU, Juan. Cross-entropy-based composite system reliability evaluation using subset simulation and minimum computational burden criterion. **IEEE Transactions on Power Systems**, v. 36, n. 6, p. 5198-5209, 2021. DOI: 10.1109/TPWRS.2021.3073478.

ZHUANG, Yan; BHATTACHARJEE, Debanjan. Minimum risk point estimation of the size of a finite population under mark–recapture strategy. **Sequential Analysis**, v. 40, n. 2, p. 243-258, 2021. DOI: 10.1080/07474946.2021.1912522.
