# Metodologia Experimental para Avaliação e Seleção Condicional de Critérios de Parada v0.3

- **Status:** aprovada pelo autor em 19/10/2026; candidata ao congelamento do A3 (Gate 3) até 22/10/2026. As lacunas da §15 seguem abertas
- **Objeto:** adequação de critérios de parada em campanhas de simulação estocástica
- **Contribuição central:** uma metodologia experimental reprodutível e orientada por evidências para avaliar a adequação e apoiar a seleção condicional de critérios de parada
- **Instrumento inicial:** HaltSim
- **Base empírica da revisão:** Caso Zero retrospectivo, piloto nominal de 30/08/2026 e pilotos nominais exploratórios v1 (08/10/2026) e v2 (09/10/2026)
- **Estado de validação:** operacionalizada no recorte nominal; ainda não validada integralmente
- **Data:** 19 de outubro de 2026
- **Relação com a versão anterior:** substitui a v0.2 para aplicações futuras, sem alterar retrospectivamente seus protocolos ou resultados. A v0.2 fica preservada em `metodologia-experimental-v0.2.md`.
- **O que muda na v0.3:** enquadramento DSR (§1.1); correspondência com o ADEMP (§5.6); regra de exatidão e régua da incerteza declarada (§5.3); avaliação da própria metodologia (Etapa 7); pilotos de outubro declarados exploratórios e registro de emendas (§12.3 e §12.4); modos renomeados para parada operacional e replay, com precedentes e condições de validade (§4.4); lista única do A3 (U01–U29), usada também pelo Gate 3 e pela §14, e separação entre núcleo e extensões (§5.3).
- **Decisões de origem:** `docs/decisions/2026-10-19-regra-exatidao-tolerancia.md`, `2026-10-19-regua-s2-tolerancia.md`, `2026-10-19-avaliacao-da-metodologia.md` e `2026-10-19-modos-replay-parada-operacional.md`.

## 1. Finalidade e contribuição

Esta metodologia define um procedimento reproduzível para avaliar se um critério de parada é adequado a uma classe delimitada de campanhas de simulação. Ela transforma requisitos da campanha em candidatos elegíveis, contrato de evidência, avaliação controlada e declaração condicional.

A metodologia produz dois resultados relacionados, mas distintos:

1. **avaliação de adequação:** atribuição de um estado a cada candidato elegível, sob uma condição e um contrato de evidência específicos;
2. **apoio à seleção condicional:** comparação entre candidatos considerados adequados sob contratos comparáveis, preservando custo, qualidade, incerteza e limitações como dimensões separadas.

**Seleção condicional** significa recomendar um candidato somente para o perfil, a condição, o estimando, o orçamento, a granularidade e os requisitos efetivamente avaliados. Não significa identificar o melhor critério universal.

O HaltSim operacionaliza os contratos da metodologia. Ele é o instrumento experimental inicial, não a contribuição acadêmica principal. Experimentos controlados fornecem a evidência; aplicações externas avaliam transferência, sem presumi-la.

### 1.1 Enquadramento como pesquisa em ciência do design (DSR)

A metodologia é um artefato de DSR (*Design Science Research*). DSR é a pesquisa que constrói um artefato e avalia se ele resolve um problema. Um método de pesquisa também é um artefato (venable2012eating, p. 141, 148; hevner2004design).

O enquadramento tem três escolhas:

| Escolha | Valor | O que significa aqui | Fonte |
|---|---|---|---|
| Quadrante de contribuição | *Improvement* | Problema conhecido (quando parar uma campanha), solução nova (avaliar a adequação do critério) | gregor2013positioning, p. 342, 346 |
| Ponto de entrada do processo | *Problem-centered* | O processo começa no problema observado no Caso Zero | peffers2007design, p. 56 |
| Estratégia de avaliação | FEDS *Technical Risk & Efficacy* | Avaliação artificial primeiro, para controlar o risco técnico; avaliação naturalista depois | venable2016feds, p. 82–83 |

A contribuição tem dois níveis. O HaltSim é a instância (nível 1). A metodologia é o conhecimento de design (nível 2) (gregor2013positioning, p. 342).

Cada rodada é um episódio de avaliação FEDS:

| Episódio | Propósito | Paradigma |
|---|---|---|
| Caso Zero (SIGE 2026) | Motivação, *ex ante* | Artificial |
| Piloto nominal (08/2026) | Formativo | Artificial |
| Pilotos v1 e v2 (10/2026) | Formativo | Artificial |
| Campanha principal sob a v0.3 | Somativo | Artificial |
| ASA/AsaPy (fora da v1 da dissertação) | Somativo | Naturalista parcial |

Consequência: a campanha principal avalia a metodologia só em ambiente artificial. A validade naturalista fica como limitação declarada.

## 2. Escopo e unidades de análise

### 2.1 Escopo da versão 0.3

A versão 0.3 cobre campanhas com as seguintes características:

- interesse na média de uma resposta escalar;
- resposta positiva e afastada de zero quando houver precisão relativa;
- execuções acumuladas em batches ou checkpoints explícitos;
- meta de precisão expressa por largura absoluta ou relativa de intervalo;
- orçamento mínimo e máximo explícitos;
- custo amostral representado inicialmente pelo número de execuções;
- possibilidade de repetir campanhas com seeds independentes;
- referência analítica, numérica ou empírica disponível, ou ausência de referência explicitamente tratada;
- avaliação por parada operacional ou por replay, desde que o modo e a semântica de custo sejam registrados.

A versão 0.3 não cobre, sem extensão explícita:

- seleção da melhor alternativa entre alternativas simuladas;
- comparação simultânea de múltiplas alternativas;
- quantis ou eventos raros como estimando principal;
- múltiplas saídas com requisito conjunto;
- séries temporais, steady-state ou dependência temporal não tratada; Emenda de 19/10/2026: dependência entre execuções pode entrar como condição adversa de robustez, sem passar a ser perfil coberto (`docs/decisions/2026-10-19-condicoes-adversas-campanha-principal.md`);
- MCMC;
- otimização ou aquisição adaptativa;
- garantia de transferência para ASA, AsaPy ou domínio externo.

Esses casos não são rejeitados pela pesquisa. Eles estão fora do contrato executável desta versão.

### 2.2 Unidades que não devem ser confundidas

- **Unidade amostral:** uma execução independente identificada da simulação.
- **Unidade experimental:** uma campanha identificada por condição, configuração, plano e seed.
- **Unidade da declaração A5:** um candidato elegível, avaliado sob uma condição e uma versão congelada do contrato de evidência.

Uma linha de evento, snapshot ou registro intermediário não constitui automaticamente uma execução.

### 2.3 Condição da campanha e condição avaliada

A metodologia distingue dois níveis:

- **Condição da campanha:** base definida em A1 antes da seleção de métodos. Inclui cenário e versão, distribuição ou plano de entrada, resposta, estimando, método de amostragem, orçamento, unidade de custo, `n_min`, `n_max`, batch, granularidade dos checkpoints, modo de avaliação e referência, quando houver.
- **Condição avaliada por método:** estende a condição da campanha após A2 com identificador, versão, parâmetros, objetivo terminal e demais elementos específicos do método.

A declaração A5 usa a condição avaliada por método. O Gate 1 exige somente a condição da campanha; elementos específicos são acrescentados e congelados em A2/A3.

Batch e checkpoints fazem parte de ambos os níveis. Evidência produzida em uma granularidade não deve ser transferida silenciosamente para outra.

## 3. Princípios metodológicos

1. **Compatibilidade antes de desempenho:** um método só se torna candidato elegível quando objetivo terminal, pressupostos e classe de saída são compatíveis com a campanha.
2. **Pré-especificação:** requisitos, métricas, regras de decisão, cap, fallback, falhas e exclusões devem ser definidos antes da campanha principal.
3. **Qualidade como restrição:** economia não compensa falha em requisito substantivo obrigatório.
4. **Comparação multidimensional:** precisão, confiabilidade, erro, estabilidade e custo não devem ser fundidos em score universal.
5. **Conclusão condicional:** toda declaração identifica campanha, condição, estimando, requisitos, orçamento, evidência e limitações.
6. **Inconclusão legítima:** ausência de evidência não deve ser convertida em adequação ou inadequação.
7. **Proveniência:** cada resultado deve ser rastreável até configuração, código, seed, rodada, dados brutos e derivados.
8. **Separação de fases:** Caso Zero, piloto, congelamento, campanha principal e aplicação externa possuem papéis distintos.
9. **Validade técnica não é adequação substantiva:** uma rodada completa e correta não demonstra que um candidato atende aos requisitos da campanha.
10. **Neutralidade dos papéis:** o papel experimental não pode antecipar recomendação, preferência ou resultado.
11. **Condição integral:** cenário, amostragem, batch, checkpoints, parâmetros e modo de avaliação delimitam a evidência.
12. **Custo semanticamente qualificado:** custo realizado, custo virtual e economia contrafactual não são intercambiáveis.
13. **Ordem decisória:** compatibilidade e elegibilidade precedem validade, suficiência, adequação e custo.
14. **Reprodutibilidade sem dependência de LLM:** a execução, validação e interpretação normativa devem poder ser realizadas por humano a partir de artefatos versionados e instruções explícitas.

## 4. Vocabulário operacional e papéis

### 4.1 Papéis dos métodos

Cada método recebe um papel neutro no protocolo. Valores recomendados são:

- `candidate`: candidato ao objetivo substantivo definido em A1/A3;
- `fixed_budget_baseline`: comparador não adaptativo de orçamento;
- `diagnostic_baseline`: método mantido para diagnóstico de comportamento distinto.

Papéis não devem conter termos como `recommended`, `preferred`, `best` ou equivalentes. Recomendações pertencem ao A5, após a avaliação.

### 4.2 Objetivo terminal

Cada método deve declarar a condição que tenta reconhecer, por exemplo:

- precisão;
- estabilidade;
- consumo de orçamento;
- outro objetivo explicitamente suportado.

Métodos com objetivos terminais diferentes podem compartilhar dados e aparecer em A4, mas não devem ser apresentados como candidatos diretamente intercambiáveis sem justificativa explícita.

### 4.3 Escopo e elegibilidade para A5

Antes de julgar compatibilidade substantiva, A2 deve declarar se o método pertence ao escopo de candidatos que receberão A5 naquela aplicação:

- `eligible_for_a5: true | false`;
- objetivo terminal contra o qual foi julgada;
- justificativa.

Um método fora do escopo de A5 permanece na rodada e no A4 no papel declarado. Ele não recebe artificialmente um estado substantivo. Um baseline pode ser elegível quando perseguir o mesmo objetivo e o contrato assim determinar.

Para método elegível:

- incompatibilidade conclusiva com perfil, objetivo ou pressupostos produz `incompativel_com_perfil`;
- compatibilidade incerta deve ser resolvida antes da aprovação do Gate 2;
- se a incerteza for deliberadamente aceita pelo A3 como hipótese a avaliar e os dados não permitirem resolvê-la, o estado será `evidencia_insuficiente`, conforme regra congelada.

### 4.4 Modos de avaliação

A metodologia usa dois modos. Os nomes coincidem com os valores de `evaluation_mode` no código do HaltSim.

#### Parada operacional (`operational_stop`)

A coleta termina de fato quando o critério atinge estado terminal.

- mede custo realizado;
- não observa naturalmente comportamento posterior à parada;
- exige desenho adicional para estudar o contrafactual pós-parada.

#### Replay (`replay`)

A campanha roda até o teto e grava a trajetória por checkpoint. Depois, para cada critério, recupera-se o primeiro checkpoint em que ele teria parado.

- permite comparação pareada de todos os critérios sobre a mesma trajetória;
- permite diagnósticos pós-parada;
- produz custo amostral virtual;
- não demonstra redução realizada de runtime ou execuções.

#### Precedentes e validade do replay

O replay segue uma prática publicada. Prechelt (1998) registra, em execuções completas, quando cada critério teria parado, e avalia todos os critérios ao mesmo tempo para reduzir a variância da comparação (prechelt1998early, §2.3.1–2.3.2, p. 60–61; prechelt1998automatic, p. 764). O mesmo desenho aparece na avaliação de critérios de parada de *active learning* (bloodgood2009method, p. 44) e de revisão assistida por tecnologia (yang2021heuristic, §5.4; callaghan2020statistical).

O replay e a parada operacional dão o mesmo `n` final e a mesma estimativa quando duas condições valem:

1. **O critério é um tempo de parada.** A decisão de parar em `n` usa só a informação disponível até `n` (durrett2019probability, §4.2, p. 191).
2. **O critério não altera a trajetória.** As duas formas consomem os prefixos da mesma sequência de execuções. Yang et al. registram essa condição: as trajetórias ficam fixas porque os critérios não interferem no processo (yang2021heuristic, §5.4).

Se uma das condições falhar, o replay não representa a parada operacional. O A2 de cada candidato declara se as duas condições valem.

Rodar todos os critérios sobre a mesma sequência é o uso de números aleatórios comuns: os sistemas comparados recebem o mesmo fluxo de números aleatórios (glasserman1992some, p. 884). Isso reduz a variância da diferença entre critérios.

Na literatura, o replay aparece como "simulação" ou "*would have stopped*", e a parada operacional como "*live*" ou "*online*". A metodologia não usa "offline", porque em algoritmos evolutivos o termo tem outro sentido (trautmann2009statistical).

Atenção a um falso cognato. Em *active learning* e em revisão assistida por tecnologia, "*operational stopping criterion*" é um critério utilizável sem conhecer a resposta certa (laws2008stopping, p. 1; yang2021heuristic, §3.1). Aqui, "parada operacional" é o modo em que a coleta para de fato. Todos os critérios avaliados são operacionais naquele outro sentido.

Decisão de origem: `docs/decisions/2026-10-19-modos-replay-parada-operacional.md`.

## 5. Artefatos obrigatórios

A aplicação da metodologia produz cinco artefatos lógicos: A1–A5.

## 5.1 A1 — Perfil da campanha

| Campo | Conteúdo esperado |
|---|---|
| Decisão apoiada | Decisão externa apoiada pela estimativa ou declaração explícita de que ela não existe |
| Estimando | Média ou outra quantidade explicitamente suportada |
| Resposta | Nome, unidade, domínio e sinal esperado |
| Unidade amostral | O que constitui uma execução independente |
| Estrutura das execuções | Independência, dependência, estratificação ou desconhecida |
| Condição avaliada | Cenário, entradas, amostragem, orçamento, batch, checkpoints e modo |
| Meta de qualidade | Precisão, cobertura, erro ou risco exigido |
| Custo | Unidade de custo por execução e se será virtual ou realizado |
| Consequência da parada precoce | Efeito de informação insuficiente |
| Consequência da parada tardia | Efeito de custo excessivo |
| Orçamento | `n_min`, `n_max`, batch e checkpoints |
| Cap e fallback | Conduta quando a meta não é atendida |
| Limites de domínio | Condições em que a conclusão não deve ser transferida |

Não se deve inventar decisão downstream para preencher A1. A ausência de decisão externa é um resultado válido de caracterização e limita o alcance da aplicação.

## 5.2 A2 — Cartões de candidatos e baselines

Um cartão por método:

| Campo | Conteúdo esperado |
|---|---|
| Identificador | Nome e versão inequívoca da implementação |
| Família | Família metodológica |
| `method_role` | Papel experimental neutro |
| Objetivo terminal | Condição que o método tenta reconhecer |
| Classe de saída | Resultado produzido para a campanha |
| Evidência observada | Estatísticas utilizadas em cada checkpoint |
| Pressupostos | Condições necessárias ou plausíveis |
| Parâmetros | Valores, unidades e justificativas prospectivas |
| Garantia declarada | Teórica, assintótica, empírica ou nenhuma |
| Evidência disponível | Finite-sample, robustez, implementação e transferência |
| Modo suportado | Parada operacional, replay ou ambos; para replay, se o critério é tempo de parada e não altera a trajetória (§4.4) |
| Dependência de batch | Como batch/checkpoint afeta a regra |
| Cap e fallback | Comportamento sob não convergência |
| Baseline relacionado | Base de comparação necessária |
| Riscos conhecidos | Parada prematura, instabilidade, zero, dependência etc. |
| Compatibilidade preliminar | Compatível, incompatível ou incerta, com justificativa |
| `eligible_for_a5` | Sim ou não, objetivo avaliado e justificativa |
| Transferência proibida | Condições não cobertas pelo cartão |

Compatibilidade preliminar e elegibilidade não são conclusões de adequação.

## 5.3 A3 — Contrato de evidência

O contrato deve ser congelado antes da campanha principal e separar quatro classes.

### Classe T — Requisitos técnicos da rodada

Verificam se a evidência pode ser utilizada:

- configuração resolvida;
- schemas e chaves válidos;
- seeds identificadas;
- pareamento, quando exigido;
- duplicatas e ausências contabilizadas;
- arquivos obrigatórios;
- validação numérica;
- manifesto, hashes e proveniência;
- tratamento determinístico de falhas.

Falha técnica afeta validade ou completude da rodada. Ela não deve ser atribuída automaticamente ao candidato como falha estatística.

### Classe S — Requisitos substantivos de adequação

Verificam se o candidato atende às necessidades da campanha, por exemplo:

- precisão;
- erro;
- confiabilidade ou cobertura;
- risco de parada prematura;
- limite aceitável de `n_max_reached`.

Cada requisito deve especificar:

- métrica;
- limiar e sentido da comparação;
- unidade de análise;
- regra de incerteza;
- regra de atendimento;
- regra de falha;
- regra de impossibilidade de julgamento.

#### Notação

- `r`: referência da condição (§9).
- `x̄`: média final da campanha.
- `h`: semi-largura do intervalo final. É a metade da amplitude do intervalo.
- `ε`: precisão relativa pedida. No cenário 01, `ε = 0,02`.
- `d = ε · r`: semi-largura alvo, fixada antes da rodada.

Os valores numéricos abaixo (`ε`, metas e tolerâncias) são escolhas de projeto do cenário 01. Cada aplicação fixa os seus no A3, com justificativa, antes da rodada (siepe2024simulation, p. 10).

#### Regra de três resultados

Cada requisito S é uma taxa de campanhas que atendem a um evento. A taxa é julgada pelo intervalo de Wilson bilateral de 95%, com limites `L` e `U`. A regra de três resultados vale para a exatidão. O S1 e o S2 mantêm a regra de limiar único dos requisitos de desenvolvimento (`docs/decisions/2026-10-08-requisitos-s-desenvolvimento.md`): atende se `L ≥ limiar`, falha se `U < limiar`, e é inconclusivo nos demais casos.

Para uma meta `m` e uma tolerância `t < m`:

| Resultado | Condição |
|---|---|
| Atende | `U ≥ m` e `L ≥ t` |
| Atende com tolerância | `L ≥ t` e `U < m` |
| Falha | `U < m` e `L < t` |
| Inconclusivo | `L < t` e `U ≥ m` |

O A3 fixa o número de campanhas para que a largura do intervalo (`U − L`) fique abaixo de `m − t`. Com essa largura, o intervalo não cobre `t` e `m` ao mesmo tempo, e o caso inconclusivo não ocorre. Se ele ocorrer mesmo assim, o requisito não é julgável e o resultado segue a regra de suficiência (Etapa 5, passo 4). Não se arredonda para decidir.

A ideia de tolerância segue a garantia com tolerância fixa da literatura de seleção (eckman2021fixed, p. 7:5).

No A5, "atende com tolerância" conta como atendimento. O candidato pode receber `adequado_sob_condicoes_avaliadas`, com ressalva obrigatória e automática no campo de limitações: "exatidão entre 93% e 95%, abaixo do nível nominal". Motivo: em amostra finita, regras sequenciais tendem a cobrir menos que o nominal (kawai2026sequential, p. 1). A ressalva não desempata a seleção condicional (`docs/decisions/2026-10-19-atende-com-tolerancia-no-a5.md`).

#### Exatidão (S3 e S4 fundidos)

Nos critérios de largura fixa (C03–C08 no cenário 01) e nas regras de precisão relativa (C01, Naive e Confirmed), S3 e S4 formam um só requisito de **exatidão**:

- evento por campanha: `|x̄ − r| ≤ d`;
- meta `m = 95%`, o nível nominal declarado pelos próprios procedimentos;
- tolerância `t = 93%`;
- julgamento pela regra de três resultados.

Motivo da fusão: numa regra de largura fixa, a cobertura é ℙ(|μ_τ − μ| < ε) (kawai2026sequential, eqs. 2.1 e 2.9). Com `h ≈ d`, "o intervalo contém `r`" e "a média está a até `d` de `r`" são o mesmo evento. No piloto v2, os dois coincidiram campanha a campanha (C03: 376/376).

A mesma exatidão vale para métodos cujo intervalo não fica perto de `d`, como o AsaPy-inspired. Para todos, a contenção do intervalo é diagnóstico D, não requisito S: um intervalo largo contém `r` mesmo com média ruim (`docs/decisions/2026-10-19-c02-fora-e-asapy-mesma-regra.md`).

Nas regras de precisão relativa, `h ≈ ε · x̄`, que também fica perto de `d`. No piloto v2, S3 e S4 divergiram em no máximo 2/400 campanhas (C01, Naive e Confirmed). Emenda de 19/10/2026: `docs/decisions/2026-10-19-exatidao-regras-relativas.md`.

Limites:

- Nominal não é garantia. Regras sequenciais tendem a subcobrir em amostra finita (kawai2026sequential, p. 1).
- O evento mede exatidão contra `r`, não contra a média populacional exata.
- A margem de 2 pontos percentuais é escolha de projeto. Nenhuma fonte consultada dá esse número.

#### S2 — Incerteza declarada

O S2 se chamava "precisão" nos requisitos de desenvolvimento. Ele passa a se chamar **incerteza declarada**. A semi-largura `h` é a metade da amplitude do intervalo de abrangência, que o VIM classifica como incerteza de medição (inmetro2012vim, 2.26, nota 2, p. 24; 2.36, p. 26). No VIM, "precisão" é a concordância entre medições repetidas (2.15, p. 21). A mudança é só de nome.

Régua única para todos os critérios. A campanha atende ao S2 quando o intervalo final existe e

`h ≤ d · (1 + ε)`.

Os demais elementos do S2 (taxa mínima, regra de incerteza, tratamento de intervalo ausente) não mudam.

#### Derivação da régua do S2

**Regra relativa julgada pela régua fixa.** Uma regra de precisão relativa para no primeiro checkpoint em que `h ≤ ε · x̄`. Então:

`h ≤ ε · x̄ = ε · r + ε · (x̄ − r) ≤ ε · r + ε · |x̄ − r|`.

Se a exatidão é atendida (`|x̄ − r| ≤ ε · r`):

`h ≤ ε · r + ε · ε · r = ε · r · (1 + ε) = d · (1 + ε)`.

Consequência: numa regra relativa, falhar no S2 com o fator `(1 + ε)` da régua implica falhar na exatidão. O fator vem da definição da regra e da margem de exatidão, não dos dados. Ela vale para qualquer `ε` e qualquer cenário.

**Direção inversa (registrada, não usada na régua).** Uma regra de precisão absoluta para quando `h ≤ ε · r`. Se a exatidão é atendida, `x̄ ≥ r · (1 − ε)`, logo `r ≤ x̄ / (1 − ε)`. Então:

`h ≤ ε · r ≤ ε · x̄ / (1 − ε)`.

Julgada por uma régua relativa à média, a regra de precisão absoluta precisaria do fator `1 / (1 − ε)`, cerca de 1,0204 para `ε = 0,02`. A assimetria vem de dividir por `x̄` em vez de por `r`.

Por que a régua mudou: sem o fator `(1 + ε)`, a régua `d = ε · r` reprovava regras relativas por até 2,3% de `d`, e só quando `x̄ > r` (piloto v2: C01 270/400, Naive 284/400). A régua `ε · x̄` reprovaria as regras de precisão absoluta de forma simétrica, quando `x̄ < r` (piloto v2: C03 cairia de 400 para 215). Isso era efeito da régua, não imprecisão real.

Limite: `r` só existe na bancada. Numa campanha real, o S2 não pode ser verificado. Ele serve para avaliar critérios em ambiente controlado.

### Classe P — Métricas preferenciais

Diferenciam candidatos após o atendimento dos requisitos substantivos:

- custo;
- economia;
- dispersão do tamanho final;
- overshoot;
- wall-clock.

### Classe D — Diagnósticos

Ajudam a explicar comportamento, sem determinar adequação sozinhos:

- recuo pós-parada;
- trajetória da grandeza monitorada;
- sensibilidade a batch;
- falso platô;
- estabilidade local.

Um diagnóstico só pode determinar A5 quando tiver sido promovido prospectivamente a requisito substantivo com regra explícita.

### Lista única do A3 (U01–U29)

O A3 tem uma só lista de itens. O Gate 3 (§6) e os critérios de congelamento (§14) conferem esta mesma lista. Cada item é aprovado uma vez. Decisão de design de 19/10/2026 (`docs/decisions/2026-10-19-lista-unica-a3.md`).

| # | Item | Conteúdo mínimo |
|---|---|---|
| U01 | Referência e suficiência | Tipo, método, tamanho, seed, incerteza, critério de suficiência e limitações (§9) |
| U02 | Condição nominal | Cenário, entradas, amostragem, orçamento e função |
| U03 | Condições adversas | Intervenção, intensidade e pressuposto testado de cada uma; definidas antes, nunca reconstruídas a partir de resultados |
| U04 | Candidatos elegíveis | Métodos no escopo do A5 e motivo |
| U05 | Papéis neutros | Papel de cada método fora do escopo do A5 (§4.1) |
| U06 | Parâmetros dos critérios | Valores, unidades e justificativa prospectiva |
| U07 | Batch e checkpoints | Tamanho do lote e checkpoints elegíveis |
| U08 | Seeds | Política de seeds e ramo novo da campanha principal; nunca reutilizar planos de piloto |
| U09 | Requisitos T | Lista da Classe T e tolerâncias numéricas |
| U10 | Requisitos S | Evento, meta, tolerância, regra de incerteza e grupo de cada método |
| U11 | Métricas P | Custo e demais preferências, com semântica explícita |
| U12 | Diagnósticos D | Função, horizonte e regra de interpretação |
| U13 | Precisão Monte Carlo | Intervalo ou erro-padrão de cada métrica e método de reporte (§8) |
| U14 | Número de campanhas | Número e regra que o define (§8) |
| U15 | Modo de avaliação | Parada operacional ou replay; condições de validade do replay (§4.4) |
| U16 | Semântica de custo | Unidade, `cost_status`, baseline e denominador (§5.4) |
| U17 | Falhas e exclusões | Execuções ausentes, inválidas, duplicadas, exceções, retries, `source_exhausted`, `failed` e `n_max_reached` |
| U18 | Outliers | Regra prospectiva e preservação dos excluídos |
| U19 | Semântica terminal | Ordem dos eventos no checkpoint (ver abaixo) |
| U20 | Estados A5 | Estados possíveis, precedência e ação recomendada (§5.5) |
| U21 | Proveniência | Configuração, schemas, manifesto, versões, hashes e ambiente computacional |
| U22 | Commit limpo | Commit identificado e árvore limpa |
| U23 | Pacote de reprodução humana | Pacote pré-execução (§10.3) |
| U24 | Limites de transferência | Condições em que a conclusão não vale |
| U25 | Versão congelada do A3 | Identificador e hash |
| U26 | Expectativas prévias | Resultado esperado por candidato e motivo de cada limiar, registrados antes da rodada |
| U27 | Emendas | Registro datado de cada mudança feita depois de um piloto (§12.4) |
| U28 | Sensibilidade e favorecimento | Plano de sensibilidade (ou limitação declarada) e checagem documental: condições escolhidas sem rodar critérios; um pressuposto por condição adversa; comparador da prática atual fixado antes (`docs/decisions/2026-10-19-favorecimento-e-itens-sem-definicao.md`) |
| U29 | Avaliação da metodologia | Regras da prática atual e peças da ablação (Etapa 7) |

### Núcleo e extensões

- **Núcleo:** todo item que entra numa regra, num Gate ou na ordem decisória. Inclui as condições adversas. O núcleo sempre é preenchido.
- **Extensões:** recuo pós-parada (§7); diagnósticos D de sensibilidade a batch, falso platô e estabilidade local; métricas P além do custo (economia, dispersão do tamanho final, overshoot, wall-clock); aplicação externa (Etapa 6); reprodução independente (§10.4).
- Uma extensão só aparece quando o A3 a ativa. Uma extensão não ativada fica registrada como "não usada", com motivo.
- Um diagnóstico D só decide o A5 se for promovido a requisito S antes da rodada.

A condição adversa da campanha principal deve ser definida prospectivamente. Ela não deve ser reconstruída a partir de resultados já observados.

### Semântica do checkpoint terminal

A3 deve estabelecer a ordem exata dos eventos em cada checkpoint:

1. quais checkpoints são elegíveis;
2. como `n_min` é aplicado;
3. se a condição do critério é avaliada antes ou depois do cap;
4. como classificar uma condição satisfeita exatamente em `n_max`;
5. quando emitir `n_max_reached`;
6. qual fallback e qual evidência são preservados.

Essa ordem deve ser implementada e testada de forma determinística, pois decisões diferentes em `n_max` alteram motivos de parada e taxas reportadas.

## 5.4 A4 — Registro canônico de resultados

A4 é um registro lógico composto por:

1. dados brutos e derivados;
2. manifesto e proveniência;
3. resumo interpretativo curto.

O resumo não substitui os dados estruturados; os dados estruturados não substituem a interpretação delimitada. Divergência não resolvida entre dados, manifesto e resumo impede a emissão de A5.

Para cada combinação de condição e método, registrar no mínimo:

- campanhas planejadas, realizadas, válidas, inválidas, ausentes, duplicadas e repetidas;
- requisitos técnicos atendidos ou violados;
- requisitos substantivos atendidos, violados ou não julgáveis;
- incerteza Monte Carlo das métricas principais;
- referência, erro contra referência e limitação da referência;
- distribuição do tamanho final, não apenas média;
- taxa de `n_max_reached`;
- motivo de parada;
- custo e dispersão;
- falhas e desvios do protocolo;
- diagnósticos previstos;
- ligação entre brutos, derivados e resumo.

### Qualificação do custo

Toda métrica de custo deve declarar:

- unidade;
- `cost_status: realized | virtual`;
- baseline;
- denominador;
- se a economia é realizada ou contrafactual;
- se runtime ou execuções foram efetivamente evitados.

Em replay, `samples_used` é custo virtual e a economia contra a trajetória completa é contrafactual.

## 5.5 A5 — Declaração condicional de adequação

### Unidade normativa

Deve existir no máximo uma declaração A5 por candidato elegível, condição avaliada e versão congelada do contrato de evidência.

Uma rodada pode produzir várias declarações A5. A5 não é um único estado global da rodada.

### Estados

- `adequado_sob_condicoes_avaliadas`;
- `inadequado_sob_condicoes_avaliadas`;
- `evidencia_insuficiente`;
- `incompativel_com_perfil`.

Não há estado adicional para baseline. Um baseline não elegível permanece no A4 sem receber A5.

### Campos obrigatórios

1. candidato, versão e `method_role`;
2. objetivo terminal e elegibilidade;
3. perfil da campanha;
4. condição completa;
5. versão congelada do contrato;
6. estado A5;
7. requisitos substantivos;
8. evidência observada e incerteza;
9. custo semanticamente qualificado;
10. limitações;
11. condições proibidas de transferência;
12. ação recomendada, gerada pelo estado: `adequado` → adotar, sob as condições avaliadas; `inadequado` ou `incompativel_com_perfil` → rejeitar, para este perfil; `evidencia_insuficiente` → investigar (`docs/decisions/2026-10-19-acao-recomendada-a5.md`).

`incompativel_com_perfil` decorre da incompatibilidade entre perfil, objetivo terminal ou pressupostos, não apenas de desempenho desfavorável.

## 5.6 Correspondência A1–A3 × ADEMP

ADEMP é o roteiro para planejar e relatar estudos de simulação. A sigla vem de *Aims*, *Data-generating mechanisms*, *Estimands*, *Methods* e *Performance measures* (morris2019using, Tabela 1). Siepe et al. (2024) transformam o roteiro em modelo de pré-registro (siepe2024simulation).

A campanha principal é um estudo de simulação. Por isso, A1–A3 cobrem os cinco elementos do ADEMP:

| ADEMP | Pergunta | Artefato | Campos |
|---|---|---|---|
| Objetivos (*Aims*) | O que o estudo quer saber? | A1, A3 | Decisão apoiada, meta de qualidade; requisitos S |
| Mecanismo gerador dos dados | Como os dados são gerados? | A1, A3 | Condição da campanha (cenário, entradas, amostragem); condições nominal e adversa; seeds |
| Estimandos | Qual quantidade se quer estimar? | A1, A3 | Estimando e resposta; referência `r` e sua incerteza (§9) |
| Métodos | Quais métodos são comparados? | A2, A3 | Cartões, papéis, elegibilidade e parâmetros; desenho |
| Medidas de desempenho | Como o desempenho é medido? | A3 | Classes S, P e D; regra de três resultados; incerteza Monte Carlo (§8) |

O planejamento ADEMP pede itens que a v0.2 não exigia. A v0.3 os inclui na lista única do A3 (§5.3):

1. erro-padrão Monte Carlo alvo e número de campanhas (morris2019using) — U13 e U14;
2. expectativas prévias e motivo de cada limiar (siepe2024simulation, p. 10) — U26;
3. regras de falha e exclusão, incluindo `source_exhausted`, `failed` e `n_max_reached` — U17;
4. ambiente computacional (sistema operacional, versões e commit) — U21 e U22;
5. registro de emendas datadas — U27;
6. plano de sensibilidade e checagem de favorecimento do mecanismo gerador — U28;
7. ramo de seeds novo para a campanha principal — U08.

A correspondência não muda a ordem decisória (Etapa 5). O ADEMP organiza o desenho; os Gates decidem.

## 6. Processo operacional e Gates

## Etapa 1 — Caracterizar a campanha

Preencher A1. Nenhum método é escolhido nesta etapa.

### Gate 1 — Perfil suficiente

Avançar somente se estiverem definidos:

- unidade amostral;
- estimando;
- decisão externa ou ausência explicitamente declarada;
- meta de qualidade;
- condição da campanha;
- modo: parada operacional ou replay;
- orçamento, batch, checkpoints e fallback;
- unidade de custo;
- consequência de parar cedo;
- limites de transferência.

Caso contrário, a definição do estudo é insuficiente e deve ser corrigida antes de selecionar candidatos.

## Etapa 2 — Classificar métodos, compatibilidade e elegibilidade

Usar o survey e fontes primárias para preencher A2. O practitioner map pode orientar a triagem, mas não substitui leitura dos métodos nem avaliação experimental.

### Gate 2 — Comparabilidade e elegibilidade prospectiva

Aplicar a ordem:

1. identificar papel;
2. identificar objetivo terminal;
3. definir se o método pertence ao escopo de candidatos que receberão A5;
4. para método no escopo, verificar compatibilidade preliminar com A1;
5. resolver incerteza de compatibilidade ou congelar no A3 como hipótese explicitamente avaliável;
6. formar o conjunto de comparação substantiva;
7. manter métodos fora do escopo de A5 em A4 como baselines ou diagnósticos.

Elegibilidade é definida prospectivamente e não garante compatibilidade final nem adequação. `incompativel_com_perfil` permanece alcançável quando incompatibilidade conclusiva é estabelecida para método incluído no escopo de A5. Método previamente mantido apenas como baseline não elegível permanece em A4 e não recebe esse estado.

Candidatos entram na mesma comparação substantiva somente quando:

- perseguem o mesmo objetivo terminal ou objetivos justificadamente comparáveis;
- produzem a mesma classe de saída;
- operam sob o mesmo teto de custo ou têm custo normalizável;
- podem ser julgados pelos mesmos requisitos S;
- diferenças de aquisição, estimador e stopping estão identificadas.

Métodos de objetivo distinto podem compartilhar A4 como baseline ou diagnóstico, sem serem tratados como substitutos.

## Etapa 3 — Congelar o contrato de evidência

Preencher A3, registrar versão imutável e separar T, S, P e D.

### Gate 3 — Protocolo congelável

O protocolo está pronto quando outra pessoa pode determinar, sem consultar resultados, todos os itens U01–U29 da lista única do A3 (§5.3). O Gate 3 confere a lista inteira.

## Etapa 4 — Executar avaliação

### Fase 4A — Piloto

O piloto serve para:

- verificar implementação e schemas;
- medir runtime e uso de recursos;
- estimar variabilidade necessária ao orçamento;
- detectar falhas numéricas e de proveniência;
- verificar se A1–A5 e os Gates são executáveis;
- revisar somente aspectos permitidos pelo protocolo.

Resultados do piloto podem fundamentar revisão do protocolo, mas não claims finais. Toda alteração deve ser registrada e congelada antes da campanha principal.

### Fase 4B — Campanha principal

Após congelamento:

- executar condições previstas;
- usar commit identificado e árvore limpa;
- preservar brutos imutáveis;
- registrar desvios;
- não alterar métricas, exclusões ou regras com base na conveniência dos resultados;
- não recalibrar parâmetros usando os resultados principais sem novo protocolo.

## Etapa 5 — Produzir A4 e avaliar A5

Aplicar a ordem decisória por candidato:

1. **Escopo A5:** se o método não pertence ao escopo de candidatos elegíveis, não emitir A5; mantê-lo em A4 no papel declarado.
2. **Compatibilidade:** para método elegível, incompatibilidade conclusiva com perfil, objetivo ou pressupostos implica `incompativel_com_perfil`.
3. **Validade técnica:** falha T não resolvida torna a combinação tecnicamente inválida em A4 e impede A5; ela não é convertida em falha substantiva nem em `evidencia_insuficiente`.
4. **Suficiência:** somente com evidência tecnicamente válida, se referência, campanhas, incerteza, compatibilidade incerta prevista ou métricas não permitem julgar requisito S, concluir `evidencia_insuficiente` e identificar a causa. Exceção (emenda de 20/10/2026): se outro requisito S falha de forma conclusiva, vale o passo 5, porque nenhuma evidência adicional tornaria o candidato adequado.
5. **Falha substantiva:** falha conclusiva em ao menos um requisito S implica `inadequado_sob_condicoes_avaliadas`.
6. **Adequação:** atendimento de todos os requisitos S com evidência suficiente implica `adequado_sob_condicoes_avaliadas`.
7. **Preferências:** comparar custo e demais métricas P somente entre candidatos adequados e comparáveis.
8. **Seleção condicional:** recomendar somente sob diferença material pré-especificada; caso contrário, preservar empate, equivalência prática ou fronteira de trade-offs.

Pequena diferença numérica não deve ser convertida em superioridade sem limiar material e análise de incerteza definidos previamente.

## Etapa 6 — Avaliar aplicabilidade externa

Somente depois da conclusão controlada:

- verificar compatibilidade do caso externo;
- adaptar coleta e infraestrutura sem alterar silenciosamente o critério;
- medir custo real quando disponível;
- registrar diferenças de domínio;
- reavaliar, não presumir, a adequação.

Nenhum resultado do piloto nominal sustenta transferência para ASA, AsaPy, LHS, outros modelos ou uso operacional.

## Etapa 7 — Avaliar a própria metodologia

A metodologia é a contribuição principal. Por isso, ela também é avaliada, além dos critérios de parada. A DSR exige evidência sobre o próprio artefato (venable2012eating, p. 149; larsen2025validity, p. 1272, 1275).

São duas análises sobre os dados gravados da campanha principal. Não há rodada nova. As regras das duas ficam no A3 antes da rodada.

1. **Comparação com a prática atual.** Decidir com os mesmos dados de duas formas:
   - sem a metodologia: regras de prática documentadas, como o protocolo do Caso Zero, o orçamento fixo e a regra própria de cada critério;
   - com a metodologia: A3, requisitos S e depois preferências P.

   Contar as recomendações erradas de cada forma contra a referência `r`.
2. **Ablação.** Repetir a decisão sem uma peça por vez. Exemplos de peça: intervalo de Wilson, ordem S antes de P, separação T/S e contrato fixado antes. Registrar a decisão resultante e o erro que a peça evita.

O resultado pode mostrar que a metodologia funciona ou que não funciona. Os dois resultados são relatados.

Limites:

- As regras de prática atual vêm de práticas documentadas. Elas não podem ser escolhidas para perder (pawel2024pitfalls, Tabela 1).
- Os dados dos pilotos não servem para esta avaliação, porque a v0.3 foi desenhada olhando esses dados.
- A ablação isola peças da v0.3. Ela não explica a evolução entre a v0.2 e a v0.3, que mudou várias peças ao mesmo tempo.

## 7. Diagnóstico de recuo pós-parada

Recuo pós-parada é um diagnóstico opcional que verifica se uma condição satisfeita no ponto terminal deixa de ser satisfeita posteriormente.

Quando usado, A3 deve definir:

- grandeza monitorada;
- condição originalmente satisfeita;
- horizonte posterior;
- unidade de checkpoint;
- se uma única violação caracteriza recuo;
- tratamento de oscilações;
- disponibilidade em parada operacional ou em replay;
- papel do diagnóstico na decisão.

Em replay, o diagnóstico usa dados posteriores que não estariam disponíveis sob parada operacional. Ele não deve ser apresentado como propriedade observada de uma campanha que realmente parou, salvo desenho específico.

## 8. Incerteza Monte Carlo e suficiência

Taxas de cobertura, precisão, falha e `n_max_reached` são estimativas Monte Carlo. Médias de custo e erro também têm incerteza.

A3 da campanha principal deve definir:

- métrica principal cuja incerteza será controlada;
- intervalo ou erro-padrão utilizado;
- precisão Monte Carlo desejada;
- quantidade inicial de campanhas;
- regra prospectiva de expansão, se permitida;
- limite computacional máximo;
- estado `evidencia_insuficiente` quando o limite impedir conclusão.

Na v0.3, o número de campanhas sai do erro-padrão Monte Carlo alvo. Para uma taxa esperada `p` e um erro-padrão alvo `EP` (morris2019using, eq. 1):

`n_campanhas = p · (1 − p) / EP²`.

Para a regra de três resultados, a largura do intervalo de 95% deve ficar abaixo de `m − t`. Isso dá `EP ≤ (m − t) / (2 · 1,96)`. Exemplo ilustrativo, sem valor normativo: com `p = 0,95` e `m − t = 2` pontos percentuais, `EP ≈ 0,0051` e `n_campanhas ≈ 1.825` por condição. O número exato e a taxa esperada usada no cálculo ficam no A3. Emenda de 19/10/2026, corrigida em 20/10/2026: para a regra de três resultados, o número de campanhas deve cumprir duas condições, por cálculo exato do Wilson. O caso inconclusivo não pode ocorrer, e a largura deve ficar < `m − t` em toda a faixa entre `t` e `m`. Isso dispensa escolher `p`. No cenário 01, a primeira condição vale a partir de 2.146 campanhas e a segunda a partir de 2.505; o A3 fixa 2.540 campanhas por condição (`docs/decisions/2026-10-19-numero-de-campanhas.md`).

Contagens pequenas como `5/5` não demonstram cobertura ou confiabilidade. O número de campanhas não deve ser herdado automaticamente do piloto ou do Caso Zero.

## 9. Referências e verdades

A metodologia distingue:

- **verdade analítica:** quantidade conhecida por construção;
- **referência numérica:** aproximação de alta precisão com incerteza quantificada;
- **referência empírica:** campanha de alta amostragem usada como base de comparação;
- **ausência de referência:** situação em que somente critérios internos podem ser avaliados.

A3 deve definir:

- estimando da referência;
- método, tamanho e seed;
- incerteza;
- critério prospectivo de suficiência;
- uso da estimativa pontual;
- efeito da incerteza sobre erro, contenção e decisão;
- necessidade ou não de referências independentes;
- limitações.

Referência empírica não deve ser chamada de ground truth. O `N_ref=5000` do piloto pertence àquela rodada e não é default da campanha principal.

## 10. Proveniência, auditabilidade e reprodutibilidade

Cada rodada deve registrar:

- ID e data;
- commit e estado da working tree;
- hashes de código, configuração e dados;
- versão do Python e dependências;
- cenário e modelos;
- candidatos, versões, papéis e parâmetros;
- política de seeds;
- ambiente computacional;
- campanhas planejadas e realizadas;
- arquivos produzidos;
- falhas, retries e desvios;
- relação entre brutos e derivados;
- comando ou procedimento executável.

### 10.1 Auditabilidade

Uma rodada é auditável quando é possível determinar exatamente o que foi executado, ainda que dependa de commit, patch e hashes para reconstrução.

### 10.2 Reprodutibilidade por versão

A campanha principal deve iniciar em commit identificado e árvore limpa. Configuração, código e instruções precisam estar integralmente representados por revisão identificada e artefatos versionados.

Patch de working tree pode complementar piloto ou rodada excepcional, mas não substitui árvore limpa na campanha principal.

### 10.3 Pacotes pré-execução e pós-resultados

A validade da metodologia não pode depender de agente LLM. Para a campanha principal, código, protocolo e instruções devem ser preservados em snapshots imutáveis associados a identificador e SHA-256.

#### Pacote pré-execução

Congelado antes da campanha principal, contém:

- README com comandos literais de instalação, smoke, execução e verificação;
- estimativa de CPU, RAM, disco e duração;
- versão da metodologia e A1–A3;
- código/runner e configuração que serão executados;
- plano de seeds ou regra determinística de derivação;
- schemas, fórmulas, invariantes e tolerâncias numéricas;
- lockfile e requisitos de ambiente;
- checksums.

#### Pacote pós-resultados

Referencia imutavelmente o pacote pré-execução e acrescenta:

- dados brutos e derivados necessários para auditar resultados divulgados;
- manifesto da rodada;
- A4 e declarações A5 emitidas;
- falhas, desvios e relatório de verificação;
- checksums dos novos artefatos.

O pacote não deve depender de caminho absoluto, arquivo local não listado, conhecimento tácito ou serviço externo depois da instalação das dependências. Container, banco de dados, CI remoto e orquestrador distribuído não são requisitos mínimos.

### 10.4 Repetibilidade e reprodução independente

- **Repetibilidade:** nova rodada pela mesma equipe, com o mesmo código, configuração, ambiente lógico e seeds.
- **Reprodução independente:** nova rodada por pessoa que não escreveu o runner nem realizou a rodada original, a partir do pacote publicado e sem conhecimento tácito ou auxílio de LLM.

A comparação deve separar:

- campos exatos: planos, seeds, identificadores, contagens, motivos de parada e estados;
- campos numéricos: tolerâncias numéricas absolutas/relativas congeladas no A3;
- metadados variáveis: timestamps, hostname, caminhos e runtime, salvo quando forem requisitos substantivos.

Hashes demonstram integridade dos bytes, não reprodução. Antes de uma rodada independente documentada, a formulação permitida é: **pacote preparado para reprodução independente; reprodução humana ainda não demonstrada**.

### 10.5 Independência de LLM

Execução, validações determinísticas e aplicação das regras de decisão não devem depender de LLM. LLM pode auxiliar redação, triagem, crítica ou geração inicial de código, mas não substitui evidência, cálculo ou decisão humana responsável.

Declaração de assistência, autoria e uso de ferramentas deve seguir as normas do projeto, instituição e veículo de publicação. Essa governança não faz parte do mecanismo estatístico de avaliação dos critérios.

## 11. Relação com o HaltSim

O HaltSim deve implementar os contratos necessários à metodologia, não funcionalidades especulativas. A versão necessária à campanha principal deve permitir:

- perfis/configurações explícitos;
- métodos com papéis neutros e elegibilidade A5;
- critérios com evidência de checkpoint auditável;
- execução em batches;
- cap e `n_max_reached`;
- referências identificadas;
- campanhas repetidas e seeds;
- modo de avaliação (parada operacional ou replay) explicitamente registrado;
- resultados brutos e agregados;
- requisitos T e S separados;
- custo virtual versus realizado;
- manifesto de rodada;
- reporting por requisito, não score universal.

O runner específico do piloto não deve ser transformado automaticamente em framework geral. A implementação só deve crescer quando o protocolo principal exigir.

## 12. Evidência confirmada pelo piloto e alcance da revisão

### 12.1 O piloto confirmou

- A1–A5 puderam ser preenchidos no recorte nominal;
- os Gates detectaram lacunas concretas antes da rodada;
- a rodada preservou evidência por seed, configuração, arquivo e hash;
- papéis distintos evitaram equiparar estabilidade, precisão e orçamento;
- custo, precisão, erro, contenção e estabilidade permaneceram separados;
- a regra de inconclusão impediu transformar cinco campanhas em claim final;
- o replay pareado localizou pontos terminais e permitiu diagnóstico posterior;
- batch e checkpoint afetaram a interpretação;
- a semântica de custo precisava ser explicitada.

### 12.2 O piloto não confirmou

- validade completa da metodologia;
- adequação ou inadequação dos candidatos FWCI;
- superioridade entre Naive e Confirmed FWCI;
- cobertura nominal sob optional stopping;
- comportamento em condição adversa;
- economia operacional realizada;
- parada operacional;
- reprodução independente por segundo humano;
- transferência para LHS, ASA, AsaPy ou outro domínio;
- aplicabilidade a uma decisão externa real.

Resultados do piloto justificam as mudanças estruturais da v0.2. Eles não constituem defaults, calibração ou evidência geral sobre os critérios.

### 12.3 Pilotos v1 e v2 de outubro de 2026: exploratórios

Os pilotos nominais v1 e v2 são **exploratórios**. Eles não confirmam nenhum resultado.

| Piloto | Data | Saída | Situação |
|---|---|---|---|
| v1 | 08/10/2026 | `outputs/pilot-nominal-400-20261008/` | `d` herdado de configuração histórica, desalinhado com o S2 |
| v2 | 09/10/2026 | `outputs/pilot-nominal-400-v2-20261009-restart/` | `d = 0,02 · r`; mesmos 400 planos e streams do v1 |

Motivos:

1. O valor de `d` mudou depois do v1, com base no resultado do v1.
2. O v2 reutilizou os planos do v1. As duas rodadas não são replicações independentes e não se somam.
3. As regras de exatidão e da incerteza declarada (§5.3) foram desenhadas depois de olhar o v2.

Consequências:

- A mudança de `d` é registrada como emenda datada (pawel2024pitfalls, Tabela 1, E4; p. 4).
- A campanha principal usa um ramo de seeds novo. Ela não reutiliza planos de piloto.
- Os dados dos pilotos não entram na avaliação da própria metodologia (Etapa 7).

### 12.4 Registro de emendas

Uma emenda é uma mudança no protocolo feita depois de ver dados de piloto. Cada emenda fica datada, com motivo e evidência, e é congelada no A3 antes da campanha principal (pawel2024pitfalls, Tabela 2, p. 8).

| Data | Emenda | Motivo | Registro |
|---|---|---|---|
| 09/10/2026 | `d` de C03–C08 passa a `0,02 · r` da condição, fixado antes da rodada | Conflito entre `d` histórico e régua do S2 no v1 | `docs/decisions/2026-10-09-alinhamento-d-s2-piloto.md` |
| 19/10/2026 | S3 e S4 fundidos em exatidão nos critérios de largura fixa; meta 95%, tolerância 93%, três resultados | S3 e S4 coincidiram campanha a campanha no v2 | `docs/decisions/2026-10-19-regra-exatidao-tolerancia.md` |
| 19/10/2026 | Régua única do S2 `h ≤ d · (1 + ε)`; S2 renomeado para incerteza declarada | Efeito de régua sobre regras relativas no v2 | `docs/decisions/2026-10-19-regua-s2-tolerancia.md` |
| 19/10/2026 | Dependência entre execuções admitida como condição adversa (§2.1) | Testar o pressuposto i.i.d. de C03–C08 | `docs/decisions/2026-10-19-condicoes-adversas-campanha-principal.md` |
| 19/10/2026 | S3 e S4 fundidos também nas regras de precisão relativa | S3 e S4 divergiram em ≤ 2/400 campanhas no v2 | `docs/decisions/2026-10-19-exatidao-regras-relativas.md` |
| 19/10/2026 | Contenção do intervalo passa de requisito S a diagnóstico D; mesma exatidão para todos os métodos | Intervalo largo contém `r` com média ruim (AsaPy-inspired no v2) | `docs/decisions/2026-10-19-c02-fora-e-asapy-mesma-regra.md` |
| 19/10/2026 | "Atende com tolerância" leva a `adequado` com ressalva automática | Lacuna da §15 | `docs/decisions/2026-10-19-atende-com-tolerancia-no-a5.md` |
| 19/10/2026 | Ação recomendada do A5 gerada pelo estado (mapa fixo) | v0.3 não ligava estado e ação | `docs/decisions/2026-10-19-acao-recomendada-a5.md` |
| 19/10/2026 | Número de campanhas pela largura exata do Wilson (2.540 no cenário 01) | Eliminar o inconclusivo na faixa 93–95% | `docs/decisions/2026-10-19-numero-de-campanhas.md` |
| 20/10/2026 | No A5, a falha conclusiva de um requisito S vence o inconclusivo de outro (Etapa 5, passo 4) | Nenhuma evidência adicional tornaria o candidato adequado | `docs/decisions/2026-10-20-falha-conclusiva-vence-inconclusivo.md` |
| 25/10/2026 | Troca de termos para a linguagem ubíqua. Nenhuma regra, parâmetro ou resultado muda | Um termo por conceito, por decisão do autor depois da campanha principal. Os dados gravados não mudam | `metodology/glossario.md` (fonte dos termos); hashes recalculados em `metodology/cenario-01-combustivel/pacote-pre-execucao.md`, §8 |

A avaliação da própria metodologia (Etapa 7) é um acréscimo, não uma emenda. Ela não muda regra já aplicada a dados.

## 13. Limites e disciplina de claims

### 13.1 Claims metodológicos atualmente permitidos

- a metodologia foi operacionalizável no recorte nominal do piloto;
- A1–A5 e os Gates produziram artefatos e decisões auditáveis;
- a metodologia preservou inconclusão legítima;
- o piloto revelou ambiguidades estruturais tratadas na especificação da v0.2, ainda pendentes de teste prospectivo.

### 13.2 Claims dependentes da campanha principal

- que a metodologia distingue candidatos sob diferenças materiais;
- que detecta falhas em condição adversa;
- que sustenta seleção condicional em mais de uma condição;
- que as métricas possuem precisão Monte Carlo suficiente;
- que uma recomendação específica é suportada;
- que a metodologia decide melhor que a prática atual (Etapa 7);
- que cada peça da metodologia evita um erro de decisão (ablação, Etapa 7).

### 13.3 Claims externos dependentes de estudo próprio

- redução real de wall-clock ou AsaCoins;
- aplicabilidade ASA/AsaPy;
- transferência para contexto aeronáutico ou operacional;
- validade para outros estimandos, cenários, batches ou dependências.

Sucesso técnico da rodada não deve ser apresentado como adequação substantiva nem validação completa da metodologia.

## 14. Critérios para congelar a campanha principal

Antes da campanha principal, cada item U01–U29 da lista única do A3 (§5.3) deve ser aprovado explicitamente.

A lista única substitui os 21 itens da v0.2 e os 5 acréscimos da v0.3. A correspondência item a item está em `docs/analise-usabilidade/classificacao-itens-v0.3.md`, §5.2.

Nenhum desses elementos deve ser inferido retrospectivamente dos resultados principais.

## 15. Decisões ainda abertas

A v0.3 não decide, por si só:

- quais candidatos, derivados dos critérios e das 95 contribuições operacionais mapeadas no survey, entrarão na campanha principal;
- qual condição adversa será usada;
- qual batch representará a aplicação principal;
- qual tamanho e política de referência serão adotados;
- quais limiares materiais distinguirão candidatos adequados;
- se a campanha principal usará parada operacional, replay ou os dois.

A v0.3 já decide a regra do número de campanhas e da precisão Monte Carlo (§8). O número exato fica no A3.

Lacunas que a v0.3 deixa marcadas para o autor:

- ~~**Exatidão nas regras relativas.**~~ Resolvida em 19/10/2026: S3 e S4 fundidos também nas regras relativas (`docs/decisions/2026-10-19-exatidao-regras-relativas.md`).
- ~~**"Atende com tolerância" no A5.**~~ Resolvida em 19/10/2026: `adequado`, com ressalva automática (`docs/decisions/2026-10-19-atende-com-tolerancia-no-a5.md`).

Essas decisões pertencem ao protocolo da campanha principal, devem receber justificativa científica e aprovação humana explícita e precisam ser congeladas antes da rodada.
