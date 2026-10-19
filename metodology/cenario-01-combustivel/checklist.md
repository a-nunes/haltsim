# Checklist — Cenário 01: combustível sintético

- **Base:** [Metodologia experimental v0.2](../../docs/metodologia-experimental-v0.2.md).
- **Início:** 5 de outubro de 2026.
- **Estado atual:** reconciliação A1/A2 em 08/10/2026; oito ports e quatro comparadores online disponíveis. Gate 2 aprovado em 08/10/2026 para desenvolvimento, incluindo robustez C05–C08 e A5 da baseline AsaPy; A3 iniciado como rascunho não aprovado.
- **Próximo trabalho:** validar configuração nominal declarativa de 400 campanhas/12 métodos e preparar integração operacional antes de pedir autorização de execução. Referência pontual/S/dimensionamento aprovados; condições adicionais permanecem fora deste primeiro piloto.
- **Execuções novas:** preliminar nominal autorizada de 10.000 realizada com seed-mestra 20261008; resultados/proveniência em A3, seção 3.2. Não é referência final nem piloto comparativo. Smokes anteriores, piloto de agosto e SIGE histórico não concluem o piloto desta aplicação.

## Evidências

| Artefato | Registro | Situação |
|---|---|---|
| A1 — Perfil | [a1-perfil-campanha.md](a1-perfil-campanha.md) | Perfil inicial e exceções de aquisição aprovadas reconciliados; RNG pendente para execução |
| A2 — Candidatos | [a2-candidatos.md](a2-candidatos.md) | Ports/decisões vinculados; identidade de C03 confirmada; Gate 2 de desenvolvimento aprovado em 08/10 |
| A3 — Contrato | [a3-contrato-evidencia.md](a3-contrato-evidencia.md) | Rascunho de desenvolvimento iniciado; não congelado nem aprovado para piloto |
| A4 — Resultados | Previsto: `a4-resultados.md` + dados e manifesto da rodada | Não iniciado |
| A5 — Adequação | Previsto: `a5-adequacao.md`, declarações por candidato/condição | Não iniciado |

Cada marcação deve apontar para uma evidência existente. Preencher um documento ou executar um comando, isoladamente, não significa concluir a etapa. Gates e decisões científicas exigem confirmação humana explícita.

## Etapa 1 — Caracterizar a campanha / A1

- [x] Confirmar cenário: combustível sintético, `synthetic-route-model-v1`.
- [x] Confirmar resposta: `fuel_consumed`, em unidades sintéticas.
- [x] Confirmar o tipo de estimando: média na campanha com altitude e velocidade variáveis, vento e ruído.
- [x] Identificar unidade amostral, ausência de decisão operacional externa definida, consequências de parar cedo/tarde e limites de transferência.
- [x] Definir distribuição conjunta e ranges das entradas, distância da rota e parâmetros estocásticos nominais — A1, seção 3.1, confirmação de 2026-10-05.
- [x] Definir amostragem e estrutura pretendida: MC, variáveis e replicações iid no desenho-alvo — A1, seção 3.1; sem alegar que a implementação já foi verificada.
- [x] Implementar geração e importação de um CSV MC por campanha, preservando exatamente entradas/seeds para reutilização — A1, seção 3.3; testes em `tests/sampling/test_campaign_plans.py`.
- [x] Revisar política de seeds e hipótese iid para triagem — A1, seção 3.5; risco de repetição calculado e limites registrados, sem afirmar independência comprovada.
- [x] Definir meta inicial de qualidade: semi-largura relativa de 2%, nível nominal de 95% e cobertura a avaliar — A1, seção 3.2; regras de julgamento finais pendentes em A3.
- [x] Definir modo online e custo como execuções efetivamente realizadas até a parada — A1, seção 3.4, confirmação de 2026-10-05.
- [x] Definir limite de 300 execuções por campanha e lote de 5, com avaliação ao final de cada lote — A1, seção 3.4, confirmação de 2026-10-05.
- [x] Definir mínimo de 50 execuções antes de permitir parada — A1, seção 3.4, confirmação de 2026-10-05; primeira verificação após 10 lotes.
- [x] Definir cap/fallback: avaliar o critério antes do limite de 300; registrar parada pelo critério se atendido ou `n_max_reached` caso contrário; preservar estimativa e intervalo disponível — A1, seção 3.4, confirmação de 2026-10-05.
- [x] Revisar os campos de A1 para iniciar A2 — perfil e limitações na seção 3; continuação autorizada pelo usuário em 2026-10-05, sem aprovação de protocolo principal ou candidatos.

## Etapa 2 — Classificar métodos / A2

- [x] Triar procedimentos do survey para o perfil A1 — oito opções provisórias em A2, seção 3, sem aprovação para implementar todas.
- [x] Consultar páginas pertinentes das oito fontes primárias e registrar regras, saídas, pressupostos e alcance das garantias — A2, seção 4.
- [x] Registrar recortes operacionais aprovados por branch, estimador e parâmetro — nove decisões de 07/10 vinculadas em A2, seção 8; revisão focal de fidelidade continua exigida antes do piloto.
- [x] Registrar disponibilidade, parâmetros, checkpoints e cap/fallback dos ports — A1, seção 3.4 e A2, seção 8; revisão executável da rodada ainda será fixada em A3.
- [x] Identificar papéis neutros, objetivos terminais, baselines e elegibilidade para A5 — decisão humana de 08/10 em A2, seção 9; AsaPy baseline elegível, Fixed não elegível.
- [x] Separar compatibilidade e hipóteses deliberadas de robustez — C05–C08 elegíveis no objeto empírico fora da hipótese normal original; limites e regras de suficiência encaminhados a A3.
- [x] Confirmar Gate 2 para desenvolvimento — A2, seção 9; grupos relativo/absoluto separados, comparação conjunta condicionada à referência e requisitos externos comuns em A3.

## Etapa 3 — Contrato de evidência / A3 de desenvolvimento

- [ ] Definir condições nominal e adversa, intensidades e função diagnóstica, antes de observar seus resultados.
- [ ] Definir referência por condição, sua incerteza, suficiência e limitações.
- [ ] Separar requisitos técnicos T, substantivos S, preferências P e diagnósticos D.
- [ ] Especificar métricas, limiares, incerteza e regras de atendimento, falha ou impossibilidade de julgamento.
- [ ] Fixar desenho, parâmetros, campanhas/seeds, orçamento, checkpoints e ordem entre critério e cap.
- [ ] Definir falhas, retries, exclusões, outliers, schemas e proveniência, incluindo registro/tratamento de seeds repetidas e separação entre campanhas e referência.
- [ ] Definir estados e regras A5, sem antecipar adequação ou superioridade.
- [ ] Registrar versão do protocolo do piloto, suas revisões permitidas e aprovação para executá-lo.

Esse protocolo identifica a rodada de desenvolvimento; não é o congelamento da campanha principal.

## Etapa 4A — Implementação e piloto

- [ ] Implementar somente o necessário para o protocolo, mantendo fidelidade às fontes.
- [ ] Verificar software: testes relevantes, suíte completa quando afetar lógica experimental, lint e formatação.
- [ ] Registrar comando real, código, configuração, ambiente e seeds da rodada.
- [ ] Executar piloto pequeno e preservar brutos, derivados, manifesto, hashes e falhas.
- [ ] Registrar runtime, recursos e variabilidade observada para orientar dimensionamento.
- [ ] Produzir A4/A5 do piloto conforme seu contrato, sem claims finais nem reutilização automática das contagens na campanha principal.
- [ ] Registrar o que foi excessivo, insuficiente ou ambíguo em A1–A5 e revisar somente com justificativa e confirmação humana.

## Congelamento principal — A3 / Gate 3

- [ ] Revisar A1/A2 e fechar condições, candidatos, parâmetros e regras após o desenvolvimento.
- [ ] Justificar referência, precisão Monte Carlo e número de campanhas ou regra prospectiva de expansão.
- [ ] Fechar requisitos T/S, métricas P, diagnósticos D e diferenças materiais para seleção condicional.
- [ ] Confirmar os elementos exigidos pela seção 14 da v0.2 e atendimento do Gate 3.
- [ ] Preservar A3 principal imutável e pacote pré-execução com instruções, código/configuração, lockfile, seeds, schemas, tolerâncias e checksums.
- [ ] Identificar commit e árvore limpa antes de executar; commit somente com pedido explícito.

## Etapa 4B — Campanha principal

- [ ] Executar as condições e campanhas previstas com a versão congelada.
- [ ] Preservar brutos imutáveis e registrar execuções planejadas, realizadas, válidas, inválidas e ausentes.
- [ ] Registrar falhas, retries, exclusões e desvios; não ajustar critérios ou métricas por conveniência dos resultados.
- [ ] Verificar requisitos técnicos, completude e rastreabilidade da rodada.

## Etapa 5 — Resultados e conclusão / A4–A5

- [ ] Produzir A4 com métricas previstas, incerteza Monte Carlo, referência, distribuição de custo/tamanho final e taxa de `n_max_reached`.
- [ ] Qualificar custo realizado ou virtual e ligar dados, manifesto e síntese sem divergências pendentes.
- [ ] Emitir A5 por candidato elegível, condição e versão do contrato, aplicando a precedência da v0.2.
- [ ] Comparar preferências somente entre candidatos adequados e comparáveis; preservar empate ou trade-offs quando necessário.
- [ ] Registrar limites, condições proibidas de transferência e ações recomendadas.
- [ ] Preservar pacote pós-resultados ligado ao pré-execução, com relatório de verificação e checksums.

## Reprodução e reutilização

- [ ] Registrar comandos literais e requisitos para uma execução sem conhecimento tácito ou dependência de LLM.
- [ ] Demonstrar repetibilidade e comparar campos exatos, numéricos e metadados segundo tolerâncias congeladas.
- [ ] Realizar reprodução por pessoa que não escreveu o runner nem executou a rodada original, sem auxílio de LLM; registrar identidade/papel, data, ambiente, comandos, divergências e resultado.
- [ ] Registrar lições de aplicação: o que manter, simplificar ou corrigir, sem reescrever evidências históricas.
- [ ] Confirmar encerramento controlado do cenário 01 e prontidão para iniciar A1 do cenário 02, sem presumir adequação dos métodos no novo cenário.

Preparar um pacote não conclui reprodução independente. Até a execução por outro humano, registrar essa evidência como pendente.

## Etapa 6 — Aplicação externa prioritária

- [ ] Confirmar caso externo e compatibilidade após a conclusão controlada.
- [ ] Adaptar infraestrutura/coleta sem alterar silenciosamente os procedimentos.
- [ ] Definir contrato externo e registrar diferenças de domínio e referência.
- [ ] Executar e reavaliar adequação; medir custo real quando disponível.
- [ ] Preservar evidências, limites e conclusão de aplicabilidade/transferência.

Esta etapa pertence à aplicação externa. Iniciar um segundo cenário controlado não a conclui nem obriga a executá-la antes desse cenário. Enquanto ela estiver pendente, não declarar a metodologia completa incluindo transferência externa.

## Histórico de avanços, decisões e desvios

| Data | Etapa/item | Evidência | Resultado ou limite |
|---|---|---|---|
| 2026-10-05 | Abertura e itens iniciais de A1 | A1, seções 2, 3 e diário de abertura | Cenário, resposta e tipo de estimando confirmados; distribuição e desenho ainda pendentes |
| 2026-10-05 | Organização das evidências | Pedido humano de pasta `metodology`, artefatos e checklist; registro A1 movido para esta pasta | Criado acompanhamento incremental; nenhum novo experimento ou Gate concluído |
| 2026-10-05 | A1 — distribuição e amostragem | A1, seção 3.1; confirmação humana de uniformes independentes H/V, rota 150 NM, MC e preservação de vento/ruído | Definido o estimando nominal; LHS fora desta aplicação inicial, sem alterar protocolo histórico |
| 2026-10-05 | A1 — meta inicial | A1, seção 3.2; confirmação humana de precisão relativa 2% e nível nominal 95% | Meta de desenvolvimento registrada; aceitação, cobertura e incerteza ainda exigem A3 |
| 2026-10-05 | Pendência técnica / desenho iid | A1, seção 3.3; inspeção estática de sampling e cenário | Seeds atuais admitem colisão e dependem do tamanho do plano; verificar política antes da execução, sem declarar rodada realizada |
| 2026-10-05 | Requisito de sequência estável | A1, seção 3.3; usuário confirmou preservar seeds ao ampliar o plano | Preservar também IDs, altitude e velocidade do trecho inicial; implementação e testes pendentes |
| 2026-10-05 | Modo, limite e lotes | A1, seção 3.4; usuário escolheu interromper a campanha, `n_max=300` e lote 5 | Parada online ao final do lote, custo realizado; mínimo antes da parada e regra no limite pendentes |
| 2026-10-05 | Mínimo antes da parada | A1, seção 3.4; usuário aprovou `n_min=50` | Primeira verificação elegível após 10 lotes; valor de desenvolvimento, sem garantia estatística e sem substituir exigências próprias de cada procedimento |
| 2026-10-05 | Regra no limite | A1, seção 3.4; usuário aprovou avaliar critério antes do cap | Condição completa atendida em 300: parada pelo critério; caso contrário: `n_max_reached`. Preservar resultados, sem confundir parada com adequação A5 |
| 2026-10-05 | Planos persistidos | A1, seção 3.3; `sampling/campaign_plans.py`, comandos documentados no README e testes de round-trip | CSV por campanha e manifesto, leitura exata e recusa de sobrescrita; sem execução de simulações, ampliação ou parada online. Gerador histórico intacto |
| 2026-10-05 | Verificação da feature de persistência | 676 testes aprovados, Ruff e build; smoke real em `outputs/campaign_plans/feature-smoke-biqaWv/plans/` e relatório em `outputs/campaign_plans/feature-smoke-biqaWv/verification-report.md` | 3 planos de 300 linhas, seeds de campanha 2026–2028, leitura e hashes conferidos; zero simulações. Não é piloto experimental nem aprovação do Gate 1 |

| 2026-10-05 | Revisão de A1 e passagem à triagem | A1, seção 3.5; usuário autorizou prosseguir para A2 | Hipótese de RNG e risco de repetição registrados; perfil suficiente para triagem, sem comprovação iid ou aprovação de execução. Tratamento de seeds repetidas permanece em A3 |
| 2026-10-05 | A2 — shortlist documental | A2, seções 2–4, IDs do survey/ledger e páginas dos PDFs locais | Oito opções identificadas; seis absolutas, quatro dependentes de normalidade e conflitos de aquisição explícitos. Nenhuma implementação autorizada; Gate 2 aberto |

| 2026-10-07 | Ports online e recortes de desenvolvimento | Nove registros em `docs/decisions/2026-10-07-*.md`, vinculados em A2, seção 8; implementações/CLI no README | Oito ports científicos e quatro comparadores disponíveis; não fecha elegibilidade/Gate 2 nem comprova adequação |
| 2026-10-08 | Identidade de C03 | Confirmação humana nesta retomada; A2, seções 3 e 8 | Mesmo candidato B10-C01 / 65; nome Chow–Robbins conforme leitura integral, sem substituição de shortlist |
| 2026-10-08 | Reconciliação e preparação de A3 | A1, seção 3.4; A2, seções 8–10; rascunho A3 | Decisões anteriores incorporadas; papéis/elegibilidade/comparabilidade propostos, sem fechamento automático de Gate 2 ou autorização de piloto |

| 2026-10-08 | Decisão humana / Gate 2 de desenvolvimento | A2, seção 9; usuário manteve robustez C05–C08, incluiu AsaPy em A5 e aprovou separação relativo/absoluto | Gate 2 fechado neste escopo; referência e comparação conjunta serão operacionalizadas em A3, sem autorização de piloto ou campanha principal |

| 2026-10-08 | Referência nominal | A3, seções 3.2–3.5; preliminar 10.000 e referência 165.676 em diretórios outputs identificados | Referência pontual aprovada para desenvolvimento; extensão adaptativa e incerteza preservadas, sem claim de cobertura populacional |
| 2026-10-08 | Requisitos S e dimensionamento | A3, seções 5.1/4.1 e decisões datadas correspondentes | S1–S4 aprovados; 400 campanhas nominais por método, sem expansão automática |
| 2026-10-08 | Preparação autorizada até configuração | A3, seção 7.1; `piloto-nominal-config.json` e decisão de configuração | Configuração declarativa preparada; validação de streams/referência sem cenário; execução bloqueada e integração operacional pendente |

Adicionar uma linha ao concluir/reabrir item ou registrar desvio. Incluir versão/ID da rodada e seção/arquivo da evidência quando houver execução.
