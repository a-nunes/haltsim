# A3 — Contrato de evidência de desenvolvimento: cenário 01

- **Versão:** `cenario01-dev-draft-2026-10-08`.
- **Status:** rascunho em preparação; não aprovado para execução nem congelado para a campanha principal.
- **Base:** [Metodologia v0.2](../../docs/metodologia-experimental-v0.2.md), [A1](a1-perfil-campanha.md), [A2](a2-candidatos.md), [checklist](checklist.md).
- **Autorização humana de 08/10/2026:** iniciar reconciliação e preparação; C03 é o mesmo candidato da shortlist, com nome ajustado para Chow–Robbins. Essa autorização não define valores científicos ainda abertos.

## 1. Escopo e bloqueios

O piloto de desenvolvimento deverá verificar execução, proveniência e operacionalização de A1–A5, medir recursos e orientar dimensionamento. Não seleciona vencedor nem autoriza transferência. A preliminar nominal de dimensionamento foi executada por autorização específica, conforme seção 3.2; nenhum piloto comparativo ou referência final foi executado.

Gate 2 aprovado em 08/10/2026 para desenvolvimento: C01–C08 e Naive/Confirmed elegíveis a A5; AsaPy-inspired baseline elegível; Fixed não elegível. C05–C08 serão avaliados como robustez empírica fora da hipótese normal original, sem extensão de garantia. Antes de executar, resolver as decisões da seção 8, aprovar a versão do piloto, revisar fidelidade dos ports e definir comandos/configurações completos. A campanha principal exige revisão posterior, Gate 3 e pacote imutável próprios.

## 2. Elementos herdados e aprovados

| Elemento | Registro aplicável |
|---|---|
| Estimando nominal | Esperança de `fuel_consumed` sintético na distribuição de A1, seção 3.1; rota 150 NM |
| Distribuição | H uniforme 10.000–35.000 ft, V uniforme 350–550 kt; vento normal 0/20 kt, ruído lognormal centrado sigma 0,03; independência é hipótese do desenho |
| Amostragem | MC; plano CSV persistido por campanha, compartilhado entre métodos para pareamento |
| Modo/custo | Online; chamadas efetivamente realizadas por método, sem cache compartilhado; referência/verificação contabilizadas separadamente |
| Cap | 300 chamadas, incluindo auxiliares; parâmetros próprios de aquisição não são invariantes do motor |
| Parâmetros científicos de desenvolvimento | C01–C08 conforme A2, seção 8 e nove decisões de 07/10; d absoluto não é calibrado pela média da campanha |
| Meta inicial | Semi-largura relativa 2%, nominal 95%; não define por si só requisitos S, taxa aceitável ou garantia sequencial |
| Papéis/elegibilidade | Decisão humana em A2, seção 9: C01–C08/Naive/Confirmed candidatos elegíveis; AsaPy diagnostic_baseline elegível; Fixed fixed_budget_baseline não elegível |

A hipótese normal de C05–C08 não está estabelecida para combustível. Eventual controle iid normal com média conhecida seria condição técnica adicional, não substituição do cenário nominal nem evidência de transferência; inclusão e parâmetros permanecem pendentes.

## 3. Condições e referência — decisões pendentes

| Condição | Estimando | Função | Situação |
|---|---|---|---|
| Combustível nominal | Média definida em A1 | Avaliação de desenvolvimento no cenário reutilizado | Distribuição aprovada; protocolo de julgamento pendente |
| Combustível adverso | Média própria da distribuição modificada | Sensibilidade a intervenção prospectiva e explicitada | Característica, intensidade e justificativa não escolhidas |
| Controle iid normal, se aprovado | Média conhecida por construção | Revisão técnica e avaliação dentro da hipótese normal | Inclusão, média, escala e desenho não aprovados |

A referência do combustível deve especificar tipo, método, tamanho, seeds, independência das campanhas, intervalo/incerteza e critério de suficiência. Não chamar referência empírica de verdade analítica. A média histórica 1115,607157420083 explica a escolha aprovada de d; não é automaticamente referência suficiente desta rodada.

A regra de contenção deve distinguir conter a estimativa pontual de referência de cobrir a média populacional. Definir prospectivamente o efeito da incerteza da referência sobre erro, contenção e decisão; não resolver a ambiguidade ignorando-a.

### 3.1 Referência MC e incerteza — orientação aprovada em 08/10/2026

[Decisão e justificativa](../../docs/decisions/2026-10-08-referencia-mc-e-incerteza.md).

Construir uma referência MC independente das campanhas de avaliação, sob a distribuição de cada condição de combustível. Dimensionar pela precisão necessária, não pela contagem de combinações inteiras de altitude e velocidade. Uma grade aproximada de 5 milhões de pontos discretiza entradas contínuas e não elimina a aleatoriedade de vento/ruído; esse número não foi aprovado como N_ref.

Sob hipótese iid e variância finita, calcular `mean_ref = sum(y_i)/N_ref` e `SE_ref = s_ref/sqrt(N_ref)`, com s_ref obtido pela variância amostral de denominador N_ref−1. Registrar o intervalo de incerteza da referência, seu método e nível. Amostra grande reduz erro Monte Carlo; não transforma a referência empírica em verdade exata.

**Escolhas aprovadas para a referência nominal em 08/10/2026:** semi-largura relativa máxima **0,1% (0,001)** e intervalo nominal de **99%**; etapa preliminar independente para estimar variabilidade, seguida de tamanho final fixado antes da referência final; streams separados para preliminar, referência e avaliação, com seeds persistidas. Dados preliminares não serão incorporados automaticamente à referência final. O nível 99% da referência não altera o nominal 95% dos procedimentos.

**Dimensionamento e suficiência a completar:** `N_ref ≈ (z × s_preliminar / delta_ref)²` é aproximação de planejamento, não garantia. Fixar tamanho preliminar, conversão prospectiva da tolerância relativa em delta_ref, arredondamento/mínimos, denominador do teste final, método do intervalo, limite computacional e seeds concretas. Preservar inconclusão quando a referência for insuficiente, salvo regra de ampliação previamente aprovada; nenhuma regra numérica de expansão está aprovada. Confirmar parâmetros da referência adversa quando sua distribuição for definida. A exigência inicial de sensibilidade foi revisada para o desenvolvimento na seção 3.5; a meta numérica não demonstra por si só suficiência para claims populacionais.

**Orientação inicial, posteriormente revisada na seção 3.5:** usar a média pontual nos relatórios principais quando a análise de sensibilidade mostrar que a incerteza da referência não altera materialmente o julgamento. Preservar essa incerteza e o resultado da verificação. Para métricas monotônicas, avaliar limites nos extremos do intervalo; para métricas não monotônicas, avaliar ou limitar sua variação em todo o intervalo. A taxa de contenção pode variar em pontos internos: os dois extremos isolados não bastam para provar invariância.

Se uma conclusão depender da posição da média dentro desse intervalo, aplicar a regra de ampliação previamente aprovada ou manter inconclusão. Não expandir seletivamente para favorecer um método. A sensibilidade não elimina a incerteza Monte Carlo das taxas entre campanhas nem autoriza chamar contenção da referência pontual de cobertura exata da média populacional.

O custo da referência é separado do custo dos procedimentos. Fixed300 continua baseline de orçamento. A referência pode apoiar comparação conjunta por métricas externas comuns, sem recalibrar tolerâncias nativas após observar os resultados.

### 3.2 Preliminar nominal autorizada

Em 08/10/2026, o usuário autorizou executar **10.000 amostras preliminares nominais** e aprovou a seed-mestra **20261008**. Essa autorização é restrita ao dimensionamento e à medição de recursos; não autoriza referência final ou piloto comparativo de procedimentos.

Planejamento aproximado: `N_ref = ceil((z_0.995 × s_preliminar / (0,001 × abs(mean_preliminar)))²)`. O resultado será apresentado antes de executar a referência final. Não impor teto científico arbitrário agora; medir custo da preliminar e decidir viabilidade da referência a partir dessas medições. Método do intervalo final e teste completo de suficiência continuam pendentes.

Preservar script operacional, observações, configuração, streams, revisão/estado do código e hashes em diretório novo sob `outputs/`. Usar a composição existente do cenário, sem modificar o gerador histórico. A derivação concreta dos streams e o comando são registrados no manifesto da preliminar antes da execução.

**Preliminar executada:** artefatos em `outputs/preliminary-nominal-20261008-20261008T2145/`; comando `uv run python outputs/preliminary-nominal-20261008-20261008T2145/run_preliminary.py`. Código de domínio: HEAD `f354ab76677ca9f764e232dee46aeb827adf84ed`, com alterações documentais não commitadas; manifesto preserva hashes do código, script e patch. Python 3.12.3, NumPy 2.4.6. Streams PCG64 derivados por `SeedSequence(20261008, spawn_key=(0,0,componente))`, com componentes 0=entradas, 1=vento, 2=ruído; propósito 0=preliminar e condição 0=nominal. O RNG interno construído pelo cenário é ignorado pelos callbacks compostos; não há seeds aleatórias de 31 bits por execução.

| Resultado preliminar | Valor |
|---|---|
| Chamadas realizadas / falhas | 10.000 / 0 |
| Média | 1115,187544859595 |
| Desvio-padrão amostral | 175,36025684340996 |
| Erro-padrão | 1,75360256843410 |
| Intervalo normal aproximado nominal de 99% | [1110,670563977044; 1119,704525742146] |
| Semi-largura relativa observada | 0,4050422643% |
| N_ref aproximado para planejamento | 164.060 novas observações independentes |
| Tempo de simulação / total do script | 3,324 s / 4,129 s |
| Pico RSS do processo | 40,43 MiB |

A preliminar não atinge a meta final de 0,1% e não é a referência final. O N_ref acima usa quantil normal 2,5758293035489, delta de planejamento 1,115187544859595 e arredondamento para cima, sem margem adicional; é estimativa de planejamento, não garantia nem autorização de execução. A taxa observada projeta aproximadamente 55 s de simulação para 164.060 chamadas, excluindo IO e variações da máquina. Os artefatos medidos somam aproximadamente 1,78 MB, sem contar manifesto; não extrapolar o pico de memória linearmente como garantia.

Validações realizadas: Ruff do script; 10.000 linhas e IDs sequenciais; valores finitos/positivos e ranges; recálculo de média/desvio a partir do CSV; hashes dos artefatos e ausência de alteração dos arquivos-fonte durante a rodada. Suíte completa não reexecutada, pois não houve mudança em src ou tests. Nenhum procedimento de parada foi comparado e nenhum A5 foi emitido.

### 3.3 Referência nominal de tamanho fixo executada

Após a preliminar, o usuário autorizou as amostras adicionais necessárias. Foram executadas **164.060 novas chamadas**, sem incorporar as 10.000 preliminares. Artefatos: `outputs/reference-nominal-20261008-20261008T214815/`; comando `uv run python outputs/reference-nominal-20261008-20261008T214815/run_reference.py`. Seed-mestra 20261008, streams PCG64 por `SeedSequence(..., spawn_key=(1,0,componente))`, distintos da preliminar; componentes 0=entradas, 1=vento, 2=ruído. Mesma composição nominal e código de domínio da preliminar; manifesto registra revisão, estado Git, versões e hashes.

| Resultado da referência | Valor |
|---|---|
| Chamadas / falhas | 164.060 / 0 |
| Média | 1114,6041616668838 |
| Desvio-padrão amostral | 176,12953141285982 |
| Erro-padrão | 0,43484134067762703 |
| Intervalo normal aproximado nominal de 99% | [1113,4840845991719; 1115,7242387345957] |
| Semi-largura relativa | **0,1004910179%** |
| Meta de semi-largura | 0,1% — **não atendida** |
| Tempo de simulação / total | 22,517 s / 25,914 s |
| Pico RSS do processo | 131,99 MiB |

Verificação independente: 164.060 linhas, IDs sequenciais, valores finitos/positivos, média/desvio recalculados do CSV, hashes e chaves de streams distintos da preliminar; Ruff aprovado. Artefatos medidos: aproximadamente 28,81 MB, excluindo manifesto. Sem alterações em src/tests e sem suíte completa reexecutada.

O tamanho planejado foi aproximado e a variabilidade observada ficou ligeiramente maior. Não arredondar 0,100491% para declarar atendimento a 0,1%. Reestimar o tamanho pela mesma fórmula com estes resultados sugere 165.676 no total, mas esse cálculo pós-resultados não é regra de expansão aprovada nem garantia de suficiência. A rodada permanece preservada como referência candidata; não houve ampliação adaptativa, análise de sensibilidade A5 ou aprovação de suficiência material.

### 3.4 Extensão autorizada da referência nominal

Após o resultado insuficiente da seção 3.3, o usuário autorizou coletar as amostras adicionais necessárias. Foram realizadas **1.616 novas chamadas**, totalizando **165.676 observações da referência**, sem incorporar a preliminar. Diretório: `outputs/reference-nominal-20261008-extension-01/`; comando `uv run python outputs/reference-nominal-20261008-extension-01/extend_reference.py`.

Os streams da referência foram continuados reconstruindo apenas seus sorteios anteriores, conferidos exatamente contra altitude, velocidade, vento e ruído persistidos. Nenhuma das 164.060 chamadas anteriores do cenário foi reexecutada. CSV original e manifesto preservados; extensão contém novos dados e CSV combinado com prefixo verificado.

- Média combinada: **1114,6116506227847**.
- Desvio amostral: 176,12207638128234; erro-padrão: 0,4326971120512674.
- Intervalo normal aproximado nominal99%: **[1113,4970967220022; 1115,7262045235673]**.
- Semi-largura relativa: **0,0999948188%**, atendendo numericamente ao limite de 0,1%.
- Tempo das novas chamadas: 0,159 s, sem incluir reconstrução RNG, leitura e exportação.
- Verificações: Ruff, prefixo imutável, contagens/IDs, estatísticas recalculadas e hashes aprovados.

**Desvio registrado:** o tamanho da extensão foi definido após observar a precisão da referência inicial. Não é o desenho original de tamanho final totalmente fixado pela preliminar. A fórmula convencional continua sendo aproximação nominal; não afirmar garantia de cobertura99% após essa expansão dependente dos dados. A meta numérica foi atendida, mas sensibilidade material e requisitos A5 ainda precisam de avaliação. Não houve expansão adicional após esse atendimento.

### 3.5 Referência pontual aprovada para desenvolvimento

[Decisão humana e limites](../../docs/decisions/2026-10-08-referencia-pontual-no-desenvolvimento.md), aprovada em 08/10/2026. Esta seção substitui, para o desenvolvimento nominal, a exigência anterior de sensibilidade obrigatória da seção 3.1.

Fixar **r = 1114.6116506227847** para erro, largura relativa e contenção. Usar precisão integral do resumo, sem arredondamento intermediário. Não propagar a incerteza de r em cada cálculo e não exigir sensibilidade para iniciar o piloto. Preservar uma vez a incerteza e o desvio da expansão adaptativa como limitações.

A métrica S4 será denominada **taxa de entrega de intervalo com contenção da referência empírica**, não cobertura populacional demonstrada. A5 julgará os requisitos aprovados contra essa referência, sem confirmar garantias teóricas. A incerteza Monte Carlo das taxas entre campanhas permanece necessária.

Não inferir superioridade por diferenças pequenas de contenção. Claims sobre cobertura populacional mínima ou diferenças pequenas que dependam da posição da referência exigem avaliação de seu efeito antes da conclusão; tal análise pode usar os resultados já existentes. A referência adversa e seus parâmetros continuam pendentes.

A aprovação inicial desta simplificação não abrangia os demais elementos S. Posteriormente, o usuário aprovou todos os demais elementos da tabela S, registrados na seção 5.1. Nenhuma nova execução foi autorizada por essas aprovações.

## 4. Desenho e semântica terminal

- Fixar quantidade de campanhas independentes, IDs, seeds e precisão Monte Carlo antes da execução. Rodadas repetidas da seed 2026 não contam como novas replicações independentes.
- Preservar entradas/seeds e ordem do CSV em cada comparação; cada método executa sua própria campanha, sem observar futuro ou resultado fixed300 para decidir.
- Aplicar pilotos, grupos e etapas aprovados em A2, sem forçar first-hit a C04/C05 ou lote 5 a fases unitárias.
- Avaliar terminal completo antes do cap, inclusive se alcançado exatamente em 300. Sem atendimento e sem orçamento restante: `n_max_reached`.
- Recusar pedido indivisível não cabível antes da execução: `budget_insufficient`. Não agrupar esse estado silenciosamente com `n_max_reached`.
- Registrar `source_exhausted` e `failed` separadamente; definir denominadores e tratamento de cada estado antes do piloto.
- Registrar chamadas totais e dados efetivamente usados na estimativa; C04 exclui três preliminares da média, não do custo.
- Intervalo nativo ausente é ausência, não zero ou intervalo convencional fabricado. Definir tratamento tanto na análise terminal quanto na análise de todas as campanhas, sem selecionar apenas conclusões bem-sucedidas.

A política de seeds deve cobrir repetições dentro/entre campanhas e referência. CSV persistido garante reutilização, não independência. Tratamento de colisões, retries e exclusões será prospectivo; não regenerar seletivamente resultados desfavoráveis.

### 4.1 Dimensionamento aprovado do piloto nominal

[Decisão humana](../../docs/decisions/2026-10-08-dimensionamento-piloto-nominal.md): **400 campanhas independentes por método**, 12 métodos, nominal somente, cap300 chamadas. São4.800 execuções campanha×método pareadas; teto1.440.000 chamadas, sem referência/verificação. Planos independentes entre campanhas e reutilizados entre métodos da mesma campanha; chamadas separadas, sem cache compartilhado.

Seed-mestra20261008, ramo de avaliação separado de preliminar/referência; derivação concreta por campanha e componente ainda pendente. Referência nominal pontual da seção3.5. Não há expansão automática: manter inconclusão e planejar eventual rodada posterior prospectivamente. Condição adversa/controle normal ficam fora deste primeiro piloto, sem encerrar sua definição para etapas futuras.

Wilson95% para400 campanhas válidas: taxa90% → [86,67%;92,57%]; taxa93% → [90,07%;95,11%]; taxa95% → [92,40%;96,74%]. Incerteza aproximadamente2–3p.p. perto dos limiares e semi-largura máxima aproximadamente4,9p.p. em50%; não é garantia de resultado conclusivo. Atendimento exige ao menos372/400 sucessos para limiar90% e383/400 para93%. Se a validade técnica mudar o denominador, recalcular e verificar suficiência, sem descartar falhas por conveniência.

A projeção de3,3minutos somente de simulação para o teto usa taxa da referência, não representa duração total do piloto. Medir overhead e recursos reais. Configurações, T/falhas, P/D, comandos, revisão dos ports e aprovação executável permanecem pendentes; a aprovação do dimensionamento não inicia a execução.

## 5. T/S/P/D — estrutura para aprovação

As linhas abaixo organizam o contrato; não instituem limiares nem critérios científicos novos sem confirmação humana.

| Classe | Campo a fechar | Evidência necessária |
|---|---|---|
| T | Identidade do código/configuração/ambiente | Commit e estado reais, lockfile, configuração resolvida, hashes e versões |
| T | Integridade e pareamento | IDs únicos, CSVs/manifestos verificáveis, ordem e seeds preservadas, contagens reconciliadas |
| T | Execução e exportação | Brutos/eventos/outcome/manifesto; custo, tentativas, falhas, ausências e estados contabilizados |
| T | Fidelidade e validade numérica | Revisão focal da fonte, testes de contrato pertinentes, tolerâncias e regras para valores não finitos |
| S | Precisão | Definir denominador, intervalo considerado, limiar, taxa exigida, unidade e regra de incerteza |
| S | Confiabilidade/contenção | Definir referência, efeito de sua incerteza, denominador incluindo truncamentos e regra de aceitação/falha |
| S | Erro e risco de parada prematura, se exigidos | Métrica, limiar, taxa e decisão inconclusiva; não confundir erro com largura |
| S | Limite de não conclusão, se exigido | Definir estados incluídos, taxa aceitável e incerteza |
| P | Custo realizado | Distribuição de chamadas; economia contra fixed300, denominador explícito; comparar só adequados/comparáveis |
| P | Diferença material | Limiar e análise de incerteza pareada antes de declarar preferência |
| D | Aquisição e truncamento | Checkpoints, pedidos recusados, tamanho usado versus custo total, disponibilidade de intervalo |
| D | Trajetórias observadas | Somente prefixo realmente executado; diagnóstico pós-parada exige desenho/custo adicional aprovado |

Para cada S, preencher: métrica, limiar/sentido, unidade, intervalo ou erro-padrão, atendimento, falha conclusiva e impossibilidade de julgamento. Nominal 95% não é automaticamente taxa mínima aceitável de cobertura. Pequeno piloto não demonstra cobertura por obter 5/5 ou qualquer contagem semelhante.

### 5.1 Requisitos S aprovados para desenvolvimento

O usuário aprovou todos os demais elementos da tabela S após aprovar o uso pontual da referência. [Registro da decisão](../../docs/decisions/2026-10-08-requisitos-s-desenvolvimento.md). Unidade de análise: campanha independente por método e condição. Para o nominal, `r = 1114.6116506227847`; intervalo disponível `[L,U]` e estimativa final `mean_final`. Não alterar regras nativas dos procedimentos para obter atendimento.

| ID | Evento de sucesso por campanha | Taxa mínima |
|---|---|---|
| S1 — Conclusão | Procedimento conclui sua regra nativa em até 300 chamadas | 90% |
| S2 — Precisão | Intervalo final disponível com `(U−L)/(2r) <= 0,02` | 90% |
| S3 — Exatidão | Estimativa final disponível com `abs(mean_final−r)/r <= 0,02` | 90% |
| S4 — Entrega com contenção | Intervalo final disponível com `L <= r <= U` | 93% |

Denominador: todas as campanhas tecnicamente válidas da combinação, incluindo não conclusões e intervalos ausentes; não restringir às campanhas que terminaram por sucesso. Campanhas planejadas, inválidas e ausentes permanecem contabilizadas em A4. Exclusões técnicas não são automáticas: seguem T e regras de suficiência/completude ainda a fechar antes da execução. Evidência técnica inválida não sustenta A5.

Para cada taxa, calcular intervalo bilateral de Wilson nominal de 95%: atendido se limite inferior >= limiar; falha conclusiva se limite superior < limiar; caso contrário, inconclusivo. Comparações inclusivas no limite, sem arredondamento intermediário. Esses intervalos são individuais; não fornecem controle simultâneo de 95% entre requisitos/métodos. Dimensionamento nominal aprovado na seção 4.1: 400 campanhas, com precisão aproximada e inconclusão permitida; não há controle simultâneo adicional aprovado.

`n_max_reached` e `budget_insufficient` falham em S1, mas S2–S4 usam a saída realmente disponível. Intervalo ausente falha em S2/S4; estimativa ausente não atende S3, respeitada antes a validade T. Estimativa sob cap pode atender S3. `failed`, falhas de exportação e `source_exhausted` inesperado em plano completo exigem investigação T, não classificação automática como falha estatística.

S4 mede entrega com contenção da referência empírica, não cobertura populacional ou cobertura condicionada à existência de intervalo. Mais de 7% de campanhas sem intervalo impede atingir a taxa populacional-alvo desse evento mesmo com todos os intervalos disponíveis contendo r. Contenção entre intervalos disponíveis será diagnóstico separado, com denominador explícito.

O limiar 93% admite dois pontos percentuais abaixo do nominal 95% como escolha de bancada, não garantia teórica ou requisito aeronáutico. S2 (largura), S3 (erro) e S4 (contenção) são requisitos distintos. AsaPy-inspired recebe o mesmo julgamento externo da qualidade de sua saída; seu IC continua diagnóstico na regra de estabilidade.

Falha conclusiva de qualquer S, após compatibilidade, validade T e suficiência, implica inadequação sob as condições avaliadas. Atendimento de todos S com evidência suficiente permite adequação; sem falha conclusiva e com requisito não julgável, preservar evidência insuficiente. Custo permanece em P, comparado apenas entre adequados e comparáveis. Não há vencedor ou A5 emitido nesta aprovação.

## 6. A5 e comparações

Aplicar a precedência da v0.2: escopo → compatibilidade → validade T → suficiência → falha/atendimento S → preferências P. Falha técnica não vira falha estatística do candidato. Baseline não elegível permanece em A4, sem A5.

Estados possíveis para elegíveis: `incompativel_com_perfil`, `evidencia_insuficiente`, `inadequado_sob_condicoes_avaliadas`, `adequado_sob_condicoes_avaliadas`. Nenhum está atribuído nesta preparação.

Decisão de Gate 2: grupos relativo (C01/C02/Naive/Confirmed) e absoluto (C03–C08) separados inicialmente. AsaPy-inspired recebe A5 como baseline de estabilidade, julgada pela qualidade externa de sua estimativa; não afirmar que sua regra terminal garante precisão. Comparação cruzada será preparada a partir de referência quantificada e requisitos S comuns, com saídas justificadamente comparáveis. C05–C08 recebem A5 no objeto empírico de robustez aprovado, não na garantia normal original; distinguir esses objetos ao aplicar compatibilidade. Custos de smokes não autorizam ranking universal. Regras ainda pendentes impedem declarações finais de adequação.

## 7. Artefatos e execução

Outputs devem ficar em diretório novo sob `outputs/`, ligado ao ID e versão aprovada da rodada. Preservar planos e manifesto, brutos por método, eventos, outcome, manifesto de execução, falhas e derivados ligados aos hashes. Reanálise online usa exports próprios, não `build_article_package` do SIGE.

Comandos individuais existentes: [README — campanha online](../../README.md#campanha-online-independente). O comando completo da rodada científica, suas condições/configurações e eventual agregação repetida ainda não estão definidos neste contrato; exemplos de software não são comandos aprovados do piloto. Não presumir que a CLI legada execute automaticamente esta matriz.

Registrar campanhas planejadas/realizadas/válidas/inválidas/ausentes, ambiente, custo da referência e runtime. Aprovar regras de retries, outliers, exclusões e preservação dos registros originais. Nenhuma implementação nova é autorizada por uma linha pendente deste rascunho.

### 7.1 Configuração nominal preparada — sem execução

A autorização humana permite preparar até a configuração e determina parar antes da execução. Artefato declarativo: [piloto-nominal-config.json](piloto-nominal-config.json); [registro das escolhas](../../docs/decisions/2026-10-08-configuracao-piloto-nominal.md). `execution.authorized=false`.

Streams por `SeedSequence(20261008, spawn_key=(2,0,campaign_id,component_id))`, campanhas1–400 e componentes0=entradas,1=vento,2=ruído. O plano e streams são idênticos entre métodos da mesma campanha; fontes/procedimentos exclusivos, sem cache de resultados. Propósito2 não reutiliza propósitos0/1. Não usar seeds aleatórias31bits; conferir chaves/estados iniciais únicos antes de executar.

Nesta configuração: Confirmed k_confirm2 e AsaPy threshold0,02, mínimo50/lote5/nominal95%; demais parâmetros conforme A2/decisões anteriores. Sem recalibração de d. Regras de preparação: nenhum retry automático, nenhuma exclusão de outliers, preservar falhas e interromper para diagnóstico. Exigir completude400por método e validade T antes de A5; truncamentos válidos continuam nas taxas.

Reportar P/D sem vencedor por diferença pequena: custos realizados e pareados, distribuição dos estados, disponibilidade de intervalo e contenção condicional; não simular pós-parada. Limiar material P permanece não definido, portanto não declarar seleção por custo.

O JSON não é comando executável de campanha. A CLI existente não consome automaticamente essa matriz/streams. Preparação/validação não executa o cenário. Integração operacional, revisão focal de fidelidade e autorização de execução são os próximos gates; não reivindicar pacote principal congelado.

## 8. Decisões humanas para completar o piloto

1. Operacionalizar a decisão aprovada de Gate 2: requisitos externos comuns para robustez e AsaPy, hipóteses avaliáveis e limites da comparação conjunta; condições adicionais exigem declaração própria.
2. Escolher condição adversa e decidir se haverá controle iid normal adicional.
3. Completar a referência MC da seção 3.1: tamanho preliminar, regra completa de N_ref e suficiência, método do intervalo nominal de 99% para tolerância relativa 0,1%, orçamento e política executável de seeds; confirmar parâmetros por condição adicional.
4. Operacionalizar S1–S4 aprovados na seção 5.1; completar regras T de validade/completude e suficiência antes de aplicar as taxas. Não alterar os limiares aprovados sem nova decisão humana.
5. Operacionalizar o dimensionamento aprovado na seção 4.1: 400 campanhas nominais por método, sem expansão automática; medir custo real e preservar insuficiência quando aplicável.
6. Aprovar plano de seeds/colisões/referência, falhas/retries/outliers e parâmetros dos comparadores locais (inclusive k_confirm e threshold).
7. Completar T, P/D, comandos/configuração e tolerâncias; revisar fidelidade dos ports e aprovar versão do piloto antes de executar.

## 9. Histórico

| Data | Ação | Limite |
|---|---|---|
| 2026-10-08 | Rascunho iniciado por orientação humana; elementos aprovados separados das decisões pendentes | Na abertura, Gate 2 ainda aberto; sem execução autorizada ou congelamento principal |
| 2026-10-08 | Gate 2 aprovado com robustez C05–C08 e baseline AsaPy elegíveis; grupos relativos/absolutos separados | A3 ainda pendente; média de referência apoiará comparação conjunta somente com requisitos e incerteza definidos |
| 2026-10-08 | Orientação de referência MC independente aprovada; decisão vinculada na seção 3.1 | Na aprovação inicial, tamanho e tolerâncias ainda abertos; sensibilidade deve justificar uso pontual |
| 2026-10-08 | Usuário aprovou 0,1% relativo, intervalo nominal 99%, preliminar independente, tamanho final pré-fixado e streams separados | Naquele momento, tamanhos numéricos e seeds concretas pendentes; expansão somente com regra prospectiva aprovada |
| 2026-10-08 | Usuário autorizou preliminar nominal de 10.000 e seed-mestra 20261008 | Autorização restrita à preliminar; referência final depende de dimensionamento e avaliação do custo |
