# Checklist — Cenário 01: combustível sintético

- **Base:** [Metodologia experimental v0.2](../../docs/metodologia-experimental-v0.2.md) até o piloto; [v0.3](../../docs/metodologia-experimental-v0.3.md) a partir de 19/10/2026 (campanha principal).
- **Início:** 5 de outubro de 2026.
- **Estado atual (20/10/2026):** pilotos nominais v1 (08/10) e v2 (09/10) executados; v0.3 e A3 da campanha principal redigidos em 19/10; módulo `study/` na `develop`; referências das três condições prontas; caso simples do C03 executado; Gate 3 aprovado e A3 congelado (`cenario01-principal-v1`).
- **Próximo trabalho:** executar a campanha principal (Etapa 4B), autorizada pelo autor em 20/10/2026.
- **Histórico do estado:** o estado de 08/10/2026 ("reconciliação A1/A2; validar configuração de 400 campanhas/12 métodos") fica registrado no histórico abaixo.

## Evidências

| Artefato | Registro | Situação |
|---|---|---|
| A1 — Perfil | [a1-perfil-campanha.md](a1-perfil-campanha.md) | Perfil inicial e exceções de aquisição aprovadas reconciliados; RNG pendente para a rodada |
| A2 — Candidatos | [a2-candidatos.md](a2-candidatos.md) | Ports/decisões vinculados; identidade de C03 confirmada; Gate 2 de desenvolvimento aprovado em 08/10; seção 11 com a atualização para a campanha principal (20/10) |
| A3 — Contrato | Piloto: [a3-contrato-evidencia.md](a3-contrato-evidencia.md). Campanha principal: [a3-campanha-principal.md](a3-campanha-principal.md) | Piloto: contrato de desenvolvimento usado em 08 e 09/10. Principal: rascunho completo, aguardando Gate 3 |
| A4 — Resultados | Piloto: [a4-resultados.md](a4-resultados.md) e [a4-resultados-v2.md](a4-resultados-v2.md). Principal: previsto | Pilotos registrados (exploratórios); principal não iniciado |
| A5 — Adequação | Previsto: `a5-adequacao.md`, declarações por candidato/condição | Não iniciado. Caso simples do C03 (20/10) emitiu A5 só como teste da regra (`outputs/caso-simples-c03-20261020/`) |

Cada marcação deve apontar para uma evidência existente. Preencher um documento ou executar um comando, isoladamente, não significa concluir a etapa. Gates e decisões científicas exigem confirmação humana explícita.

## Etapa 1 — Caracterizar a campanha / A1

- [x] Confirmar cenário: combustível sintético, `synthetic-route-model-v1`.
- [x] Confirmar resposta: `fuel_consumed`, em unidades sintéticas.
- [x] Confirmar o tipo de estimando: média na campanha com altitude e velocidade variáveis, vento e ruído.
- [x] Identificar unidade amostral, ausência de decisão operacional externa definida, consequências de parar cedo/tarde e limites de transferência.
- [x] Definir distribuição conjunta e ranges das entradas, distância da rota e parâmetros estocásticos nominais — A1, seção 3.1, confirmação de 2026-10-05.
- [x] Definir amostragem e estrutura pretendida: MC, variáveis e execuções iid no desenho-alvo — A1, seção 3.1; sem alegar que a implementação já foi verificada.
- [x] Implementar geração e importação de um CSV MC por campanha, preservando exatamente entradas/seeds para reutilização — A1, seção 3.3; testes em `tests/sampling/test_campaign_plans.py`.
- [x] Revisar política de seeds e hipótese iid para triagem — A1, seção 3.5; risco de repetição calculado e limites registrados, sem afirmar independência comprovada.
- [x] Definir meta inicial de qualidade: semi-largura relativa de 2%, nível nominal de 95% e cobertura a avaliar — A1, seção 3.2; regras de julgamento finais pendentes em A3.
- [x] Definir modo de parada operacional e custo como execuções efetivamente realizadas até a parada — A1, seção 3.4, confirmação de 2026-10-05.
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

- [x] Definir condições nominal e adversa, intensidades e função diagnóstica, antes de observar seus resultados. — Piloto só nominal (A3 do piloto, §3 e §8). Principal: U02–U03, com adversas escolhidas sem rodar critérios em 19/10 (`outputs/adversa-caracterizacao-20261019/`).
- [x] Definir referência por condição, sua incerteza, suficiência e limitações. — A3 do piloto, §3.1–3.5; A3 principal, U01 (três referências prontas em 20/10).
- [x] Separar requisitos técnicos T, substantivos S, preferências P e diagnósticos D. — A3 do piloto, §5; A3 principal, U09–U12.
- [x] Especificar métricas, limiares, incerteza e regras de atendimento, falha ou impossibilidade de julgamento. — A3 do piloto, §5.1; A3 principal, U10 e U13 (regra de três resultados).
- [x] Fixar desenho, parâmetros, campanhas/seeds, orçamento, checkpoints e ordem entre critério e cap. — A3 do piloto, §4, §4.1 e §7.1; A3 principal, U06–U08, U14 e U19.
- [x] Definir falhas, retries, exclusões, outliers, schemas e proveniência, incluindo registro/tratamento de seeds repetidas e separação entre campanhas e referência. — A3 principal, U08, U17–U19 e U21; o executor confere estados iniciais distintos dos streams (`stream_check` no manifesto).
- [x] Definir estados e regras A5, sem antecipar adequação ou superioridade. — A3 do piloto, §6; A3 principal, U20 (com a emenda de 20/10).
- [x] Registrar versão do protocolo do piloto, suas revisões permitidas e aprovação para executá-lo. — `piloto-nominal-config.json` e `piloto-nominal-config-v2.json`; decisões `2026-10-08-configuracao-piloto-nominal.md` e `2026-10-09-alinhamento-d-s2-piloto.md`; rodada autorizada em 08/10 (A4, cabeçalho).

Esse protocolo identifica a rodada de desenvolvimento; não é o congelamento da campanha principal.

## Etapa 4A — Implementação e piloto

- [x] Implementar somente o necessário para o protocolo, mantendo fidelidade às fontes. — Piloto: `run_pilot.py` nas rodadas; principal: módulo `study/` (20/10). Limite: a revisão focal de fidelidade dos ports ainda não foi feita (A4 do piloto).
- [x] Verificar software: testes relevantes, suíte completa quando afetar lógica experimental, lint e formatação. — Piloto: 269 testes relevantes e Ruff (A4). `study/`: 494 testes e Ruff na `develop` (merge `45ef52e`, 20/10).
- [x] Registrar comando real, código, configuração, ambiente e seeds da rodada. — Cabeçalhos dos A4 v1 e v2; `manifest.json` de cada rodada.
- [x] Executar piloto pequeno e preservar brutos, derivados, manifesto, hashes e falhas. — `outputs/pilot-nominal-400-20261008/` e `outputs/pilot-nominal-400-v2-20261009-restart/` (tentativa parcial v2 preservada).
- [x] Registrar runtime, recursos e variabilidade observada para orientar dimensionamento. — v1: 546 s, 171 MiB; v2: 396 s, 170 MiB. Smoke de 20/10: estimativa de cerca de 3,4 h e 20 GB para 2.540 campanhas nas três condições.
- [ ] Produzir A4/A5 do piloto conforme seu contrato, sem claims finais nem reutilização automática das contagens na campanha principal. — A4 v1 e v2 feitos. A5 do piloto não emitido: o piloto v2 ficou exploratório (v0.3, §12.4). As contagens do piloto não entram na campanha principal.
- [x] Registrar o que foi excessivo, insuficiente ou ambíguo em A1–A5 e revisar somente com justificativa e confirmação humana. — v0.3 (19/10), emendas datadas na §12.4 e decisões de 19 e 20/10 em `docs/decisions/`.

## Congelamento principal — A3 / Gate 3

- [x] Revisar A1/A2 e fechar condições, candidatos, parâmetros e regras após o desenvolvimento. — A2, seção 11 (20/10); A1 sem mudança (perfil nominal herdado em U02); A3 principal, U02–U07.
- [x] Justificar referência, precisão Monte Carlo e número de campanhas ou regra prospectiva de expansão. — A3 principal, U01, U13 e U14 (2.540 campanhas, justificativa corrigida em 20/10).
- [x] Fechar requisitos T/S, métricas P, diagnósticos D e diferenças materiais para seleção condicional. — A3 principal, U09–U12 (sem limiar material, `δ = 0`).
- [x] Confirmar os elementos exigidos pela seção 14 da v0.2 e atendimento do Gate 3. — Na v0.3, §14: o autor aprovou U01–U29 de forma explícita em 20/10/2026 (A3 principal, §2).
- [x] Preservar A3 principal imutável e pacote pré-execução com instruções, código/configuração, lockfile, seeds, schemas, tolerâncias numéricas e checksums. — `a3-campanha-principal.md` (`cenario01-principal-v1`), `a3-campanha-principal-config.json` e `pacote-pre-execucao.md`.
- [x] Identificar commit e árvore limpa antes de executar; commit somente com pedido explícito. — Tag `a3-campanha-principal-congelado`; commit pedido pelo autor em 20/10/2026.

## Etapa 4B — Campanha principal

- [ ] Executar as condições e campanhas previstas com a versão congelada.
- [ ] Preservar brutos imutáveis e registrar campanhas planejadas, realizadas, válidas, inválidas e ausentes.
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

- [ ] Registrar comandos literais e requisitos para uma rodada sem conhecimento tácito ou dependência de LLM.
- [ ] Demonstrar repetibilidade e comparar campos exatos, numéricos e metadados segundo tolerâncias numéricas congeladas.
- [ ] Realizar reprodução por pessoa que não escreveu o runner nem executou a rodada original, sem auxílio de LLM; registrar identidade/papel, data, ambiente, comandos, divergências e resultado.
- [ ] Registrar lições de aplicação: o que manter, simplificar ou corrigir, sem reescrever evidências históricas.
- [ ] Confirmar encerramento controlado do cenário 01 e prontidão para iniciar A1 do cenário 02, sem presumir adequação dos métodos no novo cenário.

Preparar um pacote não conclui reprodução independente. Até a rodada por outro humano, registrar essa evidência como pendente.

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
| 2026-10-05 | Organização das evidências | Pedido humano de pasta `methodology`, artefatos e checklist; registro A1 movido para esta pasta | Criado acompanhamento incremental; nenhum novo experimento ou Gate concluído |
| 2026-10-05 | A1 — distribuição e amostragem | A1, seção 3.1; confirmação humana de uniformes independentes H/V, rota 150 NM, MC e preservação de vento/ruído | Definido o estimando nominal; LHS fora desta aplicação inicial, sem alterar protocolo histórico |
| 2026-10-05 | A1 — meta inicial | A1, seção 3.2; confirmação humana de precisão relativa 2% e nível nominal 95% | Meta de desenvolvimento registrada; aceitação, cobertura e incerteza ainda exigem A3 |
| 2026-10-05 | Pendência técnica / desenho iid | A1, seção 3.3; inspeção estática de sampling e cenário | Seeds atuais admitem colisão e dependem do tamanho do plano; verificar política antes da rodada, sem declarar rodada realizada |
| 2026-10-05 | Requisito de sequência estável | A1, seção 3.3; usuário confirmou preservar seeds ao ampliar o plano | Preservar também IDs, altitude e velocidade do trecho inicial; implementação e testes pendentes |
| 2026-10-05 | Modo, limite e lotes | A1, seção 3.4; usuário escolheu interromper a campanha, `n_max=300` e lote 5 | Parada operacional ao final do lote, custo realizado; mínimo antes da parada e regra no limite pendentes |
| 2026-10-05 | Mínimo antes da parada | A1, seção 3.4; usuário aprovou `n_min=50` | Primeira verificação elegível após 10 lotes; valor de desenvolvimento, sem garantia estatística e sem substituir exigências próprias de cada procedimento |
| 2026-10-05 | Regra no limite | A1, seção 3.4; usuário aprovou avaliar critério antes do cap | Condição completa atendida em 300: parada pelo critério; caso contrário: `n_max_reached`. Preservar resultados, sem confundir parada com adequação A5 |
| 2026-10-05 | Planos persistidos | A1, seção 3.3; `sampling/campaign_plans.py`, comandos documentados no README e testes de round-trip | CSV por campanha e manifesto, leitura exata e recusa de sobrescrita; sem execução de simulações, ampliação ou parada operacional. Gerador histórico intacto |
| 2026-10-05 | Verificação da feature de persistência | 676 testes aprovados, Ruff e build; smoke real em `outputs/campaign_plans/feature-smoke-biqaWv/plans/` e relatório em `outputs/campaign_plans/feature-smoke-biqaWv/verification-report.md` | 3 planos de 300 linhas, seeds de campanha 2026–2028, leitura e hashes conferidos; zero simulações. Não é piloto experimental nem aprovação do Gate 1 |

| 2026-10-05 | Revisão de A1 e passagem à triagem | A1, seção 3.5; usuário autorizou prosseguir para A2 | Hipótese de RNG e risco de repetição registrados; perfil suficiente para triagem, sem comprovação iid ou aprovação de rodada. Tratamento de seeds repetidas permanece em A3 |
| 2026-10-05 | A2 — shortlist documental | A2, seções 2–4, IDs do survey/ledger e páginas dos PDFs locais | Oito opções identificadas; seis absolutas, quatro dependentes de normalidade e conflitos de aquisição explícitos. Nenhuma implementação autorizada; Gate 2 aberto |

| 2026-10-07 | Ports para parada operacional e recortes de desenvolvimento | Nove registros em `docs/decisions/2026-10-07-*.md`, vinculados em A2, seção 8; implementações/CLI no README | Oito ports científicos e quatro métodos locais disponíveis; não fecha elegibilidade/Gate 2 nem comprova adequação |
| 2026-10-08 | Identidade de C03 | Confirmação humana nesta retomada; A2, seções 3 e 8 | Mesmo candidato B10-C01 / 65; nome Chow–Robbins conforme leitura integral, sem substituição de shortlist |
| 2026-10-08 | Reconciliação e preparação de A3 | A1, seção 3.4; A2, seções 8–10; rascunho A3 | Decisões anteriores incorporadas; papéis/elegibilidade/comparabilidade propostos, sem fechamento automático de Gate 2 ou autorização de piloto |

| 2026-10-08 | Decisão humana / Gate 2 de desenvolvimento | A2, seção 9; usuário manteve robustez C05–C08, incluiu AsaPy em A5 e aprovou separação relativo/absoluto | Gate 2 fechado neste escopo; referência e comparação conjunta serão operacionalizadas em A3, sem autorização de piloto ou campanha principal |

| 2026-10-08 | Referência nominal | A3, seções 3.2–3.5; preliminar 10.000 e referência 165.676 em diretórios outputs identificados | Referência pontual aprovada para desenvolvimento; extensão adaptativa e incerteza preservadas, sem claim de cobertura populacional |
| 2026-10-08 | Requisitos S e dimensionamento | A3, seções 5.1/4.1 e decisões datadas correspondentes | S1–S4 aprovados; 400 campanhas nominais por método, sem expansão automática |
| 2026-10-08 | Preparação autorizada até configuração | A3, seção 7.1; `piloto-nominal-config.json` e decisão de configuração | Configuração declarativa preparada; validação de streams/referência sem cenário; rodada bloqueada e integração operacional pendente |

| 2026-10-08 | Piloto nominal v1 | `a4-resultados.md`; `outputs/pilot-nominal-400-20261008/` | 400 campanhas × 12 métodos, zero falhas técnicas. Revelou conflito entre `d` e o limiar do S2 |
| 2026-10-09 | Piloto nominal v2 | `a4-resultados-v2.md`; `outputs/pilot-nominal-400-v2-20261009-restart/` | `d` alinhado ao S2; mesmos planos; exploratório |
| 2026-10-19 | Metodologia v0.3 e A3 da campanha principal | `docs/metodologia-experimental-v0.3.md`; `a3-campanha-principal.md`; decisões de 19/10 | Lista única U01–U29; D1–D7 decididos pelo autor; Gate 3 pendente |
| 2026-10-20 | Código, referências e caso simples | Merge `45ef52e` na `develop`; `outputs/referencias-adversas-20261020/`; `outputs/caso-simples-c03-20261020/` | Módulo `study/` com 494 testes; referências das três condições; C03 adequado na nominal com as duas regras |
| 2026-10-20 | A2 e checklist | A2, seção 11; este checklist | Atualização pedida pelo autor; Etapa 3 e Fase 4A marcadas com evidência |
| 2026-10-20 | Gate 3 | A3 principal, §2; `pacote-pre-execucao.md`; tag `a3-campanha-principal-congelado` | Autor aprovou U01–U29 e autorizou a campanha principal; A3 congelado como `cenario01-principal-v1` |
| 2026-10-25 | Linguagem ubíqua | [`glossario.md`](../glossario.md); emenda U27 (A3 principal e v0.3, §12.4); `pacote-pre-execucao.md`, §8 | Termos trocados em A1–A3, v0.3 e documentos editáveis; hashes recalculados. Regras, parâmetros, configuração e resultados não mudam |
| 2026-11-01 | Rodada final nas 2 plataformas | [`a4-rodada-final.md`](a4-rodada-final.md); [`a5-rodada-final.md`](a5-rodada-final.md); [comparação](../haltsim-asa-comparison.md), seções 5 e 6 | 2.540 campanhas no ASA, sem falha técnica. 8 critérios concordam, nenhum discorda e 3 ficam inconclusivos. Interpretação aguarda revisão do autor |

Adicionar uma linha ao concluir/reabrir item ou registrar desvio. Incluir versão/ID da rodada e seção/arquivo da evidência quando houver rodada.

## Réplica no ASA (30/10/2026)

- [x] Cenário `asa/fuel_route_150nm.json` montado e aceito (simulação [reservado: ASA]).
- [x] Rodada piloto e campanha 1 nominal executadas (`outputs/asa-pilot-20261029-[reservado: ASA]/`, `outputs/asa-campaign-20261029-nominal-c0001/`).
- [x] Referência ASA pela regra U01: 148.632 execuções, depois da preliminar de 10.000 (`outputs/rodada-final-20261030-fuel-route/reference-summary.json`).
- [x] 2.540 campanhas no ASA, com as mesmas entradas do HaltSim (`outputs/rodada-final-20261030-fuel-route/manifest-asa.md`).
- [x] Comparação em [`haltsim-asa-comparison.md`](../haltsim-asa-comparison.md), seções 5 e 6. Interpretação em revisão pelo autor.
