# A2 — Triagem de procedimentos: cenário 01, combustível

- **Data:** 5 de outubro de 2026.
- **Status:** oito ports reconciliados com as decisões de 07/10/2026; Gate 2 aprovado pelo usuário em 08/10/2026 para o escopo de desenvolvimento da seção 9. A3 e rodada do piloto ainda não aprovados.
- **Perfil:** [A1](a1-perfil-campanha.md).
- **Acompanhamento:** [Checklist](checklist.md).
- **Atualização para a campanha principal:** seção 11 (20/10/2026). C02 fica `incompativel_com_perfil`; AsaPy-inspired vira comparador da prática atual; conjunto de comparação único com 10 elegíveis.
- **Escopo:** triagem e reconciliação documental. C01–C08 e quatro métodos locais estão implementados no caminho de parada operacional; smokes de software não constituem piloto científico nem aprovação A5.

## 1. Pergunta desta etapa

Quais procedimentos para uma média escalar merecem avaliação no cenário 01, considerando precisão, pressupostos, aquisição e orçamento?

O perfil atual usa MC, resposta positiva, semi-largura relativa alvo de 2%, nível nominal de 95%, mínimo 50, máximo 300 e lotes de 5. A resposta de combustível é uma composição não linear: normalidade de vento e ruído logarítmico não implica normalidade da resposta.

A triagem não escolhe o melhor método nem afirma que oito opções são executáveis sob esse contrato. Não alterar precisão absoluta para relativa, cadência ou estágios sem registrar a adaptação e seu efeito sobre a garantia.

## 2. Fontes e versão da triagem

Base local consultada em `stopping-criteria-survey`, fora deste repositório:

- Diretório das tabelas: `manuscript/ieee-access/v2-resubmission-benchcraft/supplementary/`.
- Tabela pública atual: `Operational_Contributions_and_Evidence_Profiles.csv`.
- Narrativas de garantia/limitação: `Operational_Contributions_and_Evidence_Profiles_Internal_Full.csv`.
- Correspondência dos IDs: `Operational_Contribution_Internal_Map.csv`.
- Ledger: `benchcraft/notes/post-interpretive/direct-runs/full-corpus-v0.4.0/s1-contribution-ledger.csv`.
- Fontes primárias: `references-local/pdfs-used-directly/01-primary-corpus/`.

O nome antigo `Supplementary_Table_S1.csv` não existe na pasta ativa. A exploração consultou uma cópia preservada, mas os IDs, citações e garantias desta nota foram confrontados com as tabelas ativas e o ledger. A tabela contém **95 contribuições operacionais de 54 estudos**, não 95 critérios independentes. A ordem abaixo não é ranking.

Identificadores SHA-256 das versões consultadas:

| Fonte | SHA-256 |
|---|---|
| Tabela pública | `cb5e0181b5ff15edefdcfd55fa2dedaba1c803c24ff08b49157bc31bd722242d` |
| Tabela interna completa | `4a8dabff272f0ebd3241c49d8a82eda75cb6e26a411f81b1f84e5e679e868f1d` |
| Mapa de IDs | `3ff96c1f0796d6faa61b9dec0e053c7df93a5ad70d49f96cc1120bbff4e9a80f` |
| Ledger | `60b0de56866ef1ca03558a9892d442445e78fd2b62ccb7b881f91f08f38efa67` |

As fontes continuam externas ao pacote de reprodução. Antes de implementar, preservar referências bibliográficas e regras verificáveis no registro versionado; não depender desses caminhos absolutos para executar o experimento. Não redistribuir PDFs sem autorização.

## 3. Shortlist provisória

Páginas abaixo são páginas físicas do PDF local. A leitura das fontes foi dirigida ao mecanismo e à garantia, não uma auditoria integral de todas as provas.

| Opção | ID interno / público | Procedimento | Precisão original | Situação frente a A1 |
|---|---|---|---|---|
| C01 | B06-C04 / 36 | Flegal e Gong (2015), T₂, expectativa escalar | Relativa à magnitude | Próximo ao objetivo; verificar especialização iid, salvaguarda e inspeções |
| C02 | B06-C02 / 34 | Dong e Glynn (2019), extensão relativa STS | Relativa | Incerto: calibração e mínimo inicial podem não caber no orçamento |
| C03 | B10-C01 / 65 | Chow–Robbins, apresentado por Mukhopadhyay e Zhang (2020); antigo rótulo local V1 | Absoluta | Mesmo candidato da shortlist; nome reconciliado com o texto integral, aquisição unitária autorizada |
| C04 | B13-C01 / 87 | Steland e Chang (2021), duas etapas não paramétricas | Absoluta | Pertinente à distribuição; horizonte final calculado uma vez |
| C05 | B07S1-C02 / 40 | Hu (2021), família multietápica | Absoluta | Normalidade e arquitetura de etapas exigem tratamento explícito |
| C06 | B07S1-C03 / 41 | Hu (2022), P₁(k,ρ) | Absoluta | Normalidade; segunda fase unitária conflita com lote 5 |
| C07 | B10-C07 / 71 | Mukhopadhyay et al. (2020c), P₁,k agrupado | Absoluta | Grupos de 5 são possíveis; teoria depende de normalidade |
| C08 | B10-C09 / 73 | Mukhopadhyay et al. (2020d), P#₁,k agrupado | Absoluta | Grupos de 5 são possíveis; estimador de escala diferente, teoria normal |

A tabela preserva a triagem inicial; a seção 8 registra os recortes e parâmetros posteriormente aprovados para desenvolvimento. Oito implementações não equivalem a oito candidatos elegíveis ou adequados. Para C03, a confirmação humana de 08/10/2026 mantém B10-C01 / 65: a leitura integral identificou a implementação da regra original de Chow–Robbins. Houve ajuste de nome, não substituição, exclusão ou inclusão de candidato.

## 4. Cartões preliminares

### C01 — Flegal e Gong (2015): T₂

- **Família/objetivo:** largura fixa por magnitude relativa para uma expectativa escalar.
- **Regra/evidência:** compara largura total de intervalo, acrescida de salvaguarda, com uma fração da magnitude da estimativa. Usa estimativa e variância assintótica.
- **Pressupostos/garantia:** alvo não nulo, limite funcional e consistência forte; Proposition 2 fornece terminação e cobertura assintóticas, não garantia finita automática em 300.
- **Modo:** sequencial, em parada operacional, na aquisição da fonte. A especialização iid deve definir o estimador de variância, sem copiar batch means de MCMC automaticamente.
- **Pendências:** distinguir largura total de semi-largura; calibrar largura total relativa e salvaguarda; justificar inspeções de 5 e mínimo 50. Cap 300 não herda automaticamente a cobertura assintótica.
- **Evidência disponível:** simulações e comparações publicadas; procedimento/pacotes nomeados, sem pacote completo de código, versões e seeds.
- **Fonte:** `flegal2015relative.pdf`, pp. 3–5; ledger linha 37.

### C02 — Dong e Glynn (2019): extensão relativa STS

- **Família/objetivo:** intervalo sequencial por séries temporais padronizadas (STS), precisão relativa.
- **Regra/evidência:** após mínimo inicial, compara escala STS e valor crítico calibrado no stopping com semi-largura relativa vezes magnitude da média; saída multiplicativa.
- **Pressupostos/garantia:** aproximação forte e funcionais admissíveis; alegação assintótica. O caso de média positiva evita a inversão de extremos registrada para estimativas negativas, não resolve todas as lacunas.
- **Modo:** sequencial. Os grupos internos STS não são os lotes de aquisição.
- **Pendências:** mínimo inicial pode exceder 300; escolher funcional e crítico; verificar discretização em lotes de 5. Algorithm 1 cobre o ramo absoluto, não entrega uma implementação pronta do relativo.
- **Evidência disponível:** experimento relativo restrito a alvo positivo, sem comparação ou avaliação de robustez separadas para essa extensão.
- **Fonte:** `dong2019asymptotic.pdf`, pp. 5–8; ledger linha 35.

### C03 — Chow–Robbins, apresentado por Mukhopadhyay e Zhang (2020)

- **Família/objetivo:** FWCI sequencial de média, precisão absoluta `d`.
- **Regra/evidência:** usa variância amostral com regularizador `1/n`, testa a fronteira a cada execução e emite média ± `d`.
- **Pressupostos/garantia:** iid, variância não degenerada e quarto momento. O artigo demonstra limite assintótico do **tempo de parada**; não demonstra nessa contribuição cobertura no índice aleatório.
- **Modo:** parada operacional com aquisição unitária.
- **Pendências:** `d` prospectivo e comparável; aquisição unitária versus lote 5; mínimo e cap. Substituir `d` por 2% da média acumulada cria uma regra diferente.
- **Evidência disponível:** vários pilotos e distribuições não normais; regra descrita, sem código/seeds reportados.
- **Fonte:** `mukhopadhyay2020eda.pdf`, pp. 7–8; ledger linha 66.

### C04 — Steland e Chang (2021): duas etapas

- **Família/objetivo:** intervalo não paramétrico de largura absoluta fixa.
- **Regra/evidência:** dimensiona estágio inicial, estima variância e calcula uma vez o tamanho final. Coleta a complementação e emite média ± `d`.
- **Pressupostos/garantia:** hipóteses iid e de momentos/limite aleatório; resultados assintóticos de cobertura, consistência e eficiência. Condições de segunda ordem são mais fortes.
- **Modo:** coleta em etapas. Não é inspeção contínua após cada lote; a parada operacional não exige, por definição, testar precisão em toda execução.
- **Pendências:** origem e inclusão das três execuções iniciais; mínimo inicial, arredondamento, cap e precisão absoluta. Validar se esse desenho será admitido no contrato, sem forçá-lo a first-hit.
- **Evidência disponível:** avaliação sob normal, t(5) e uniforme, incluindo resultados desfavoráveis; algoritmo em alto nível, sem pacote de código.
- **Fonte:** `steland2021high.pdf`, pp. 5–11; ledger linha 88.

### C05 — Hu (2021): P(ρ,k,ε)

- **Família/objetivo:** FWCI multietápico para média normal, precisão absoluta.
- **Regra/evidência:** coleta grupos até etapa intermediária, congela a variância, dimensiona e executa a complementação final.
- **Pressupostos/garantia:** normal iid; eficiência e expansão de cobertura assintóticas com restrições por branch. Não afirmar cobertura finita mínima de 95%.
- **Modo:** parada operacional em etapas, não first-hit contínuo até o final.
- **Pendências:** branch e parâmetros; estágio inicial exige forma `m=k·m₀+1` — com k=5, 50 não atende essa congruência. Complementação pode não ser múltipla de 5. Não alterar A1 silenciosamente.
- **Evidência disponível:** simulações em parâmetros diferentes e perturbação de condições estruturais; equações implementáveis, sem código fornecido.
- **Fonte:** `hu2021improving.pdf`, pp. 2–4; ledger linha 41.

### C06 — Hu (2022): P₁(k,ρ)

- **Família/objetivo:** FWCI normal de precisão absoluta com aquisição dupla.
- **Regra/evidência:** usa grupos até etapa intermediária e depois coleta/testa execução por execução até parar.
- **Pressupostos/garantia:** normal iid e regime assintótico com estágio inicial crescente; terminação e expansões de tamanho/cobertura. Há subcobertura finita reportada.
- **Modo:** parada operacional; segunda fase unitária faz parte da regra.
- **Pendências:** congruência do estágio inicial, parâmetros, precisão e cap. Manter lote 5 até o fim modifica P₁; precisa de decisão explícita, não simples ajuste técnico.
- **Evidência disponível:** comparações e simulações; regra equacional reproduzível, sem software fornecido.
- **Fonte:** `hu2022double.pdf`, pp. 6–8; ledger linha 42.

### C07 — Mukhopadhyay et al. (2020c): P₁,k

- **Família/objetivo:** FWCI normal agrupado de precisão absoluta.
- **Regra/evidência:** forma contrastes internos por grupo, estima variância e testa após cada grupo completo; emite média de todas as execuções ± `d`.
- **Pressupostos/garantia:** normal iid, k fixo e estágio inicial conforme o resultado utilizado; terminação, eficiência e cobertura assintóticas.
- **Modo:** parada operacional em grupos. k=5 permite investigar mínimo de 10 grupos e teto de 60 grupos, sujeito às demais hipóteses.
- **Pendências:** definir `d`, estágio inicial e estimador exatos. A evidência publicada concentra-se em outros valores de k; não chamar k=5 de validação finita já demonstrada. Existem configurações com subcobertura material.
- **Evidência disponível:** simulações e MATLAB mencionado; código não fornecido.
- **Fonte:** `mukhopadhyay2020purelya.pdf`, pp. 21–28; ledger linha 72.

### C08 — Mukhopadhyay et al. (2020d): P#₁,k

- **Família/objetivo:** FWCI normal agrupado com estimador de escala permutado, precisão absoluta.
- **Regra/evidência:** usa média das variâncias intragrupo, testa por grupo e emite média ± `d`.
- **Pressupostos/garantia:** normal iid, k fixo e condições do estágio inicial; cobertura e eficiência assintóticas. Ganho do estimador não prova dominância finita de cobertura ou custo.
- **Modo:** parada operacional em grupos; k=5 e estágio inicial de 10 grupos merecem avaliação, não aprovação automática.
- **Pendências:** semi-largura alvo `d`, branch, estágio inicial e cap. A expansão de cobertura exige pelo menos seis grupos; respeitar as demais condições da fonte.
- **Evidência disponível:** simulações com k=5 e comparações; acumuladores e regras descritos, sem código/seeds fornecidos.
- **Fonte:** `mukhopadhyay2020purelyb.pdf`, pp. 15–20; ledger linha 74.

### Campos comuns ainda abertos nos oito cartões

- **Identificador/versão de implementação:** os oito ports existem; nomes, módulos, parâmetros e decisões estão na seção 8. A revisão de código da rodada deve ser fixada em A3; o HEAD observado na reconciliação é `f354ab7`, não um protocolo científico congelado.
- **Papel pretendido:** candidato em investigação. Papel definitivo e `eligible_for_a5` ainda não atribuídos; não tratar pendência como false nem como aprovação.
- **Comparador:** orçamento fixo sob o mesmo desenho; os baselines locais podem fornecer diagnóstico adicional.
- **Cap/fallback proposto por A1:** avaliar condição terminal completa antes de cap; se não atendida até 300, preservar saída disponível e registrar `n_max_reached`. Essa limitação é do protocolo, não garantia original dos artigos.
- **Transferência proibida:** não estender garantias para precisão relativa, discretização, truncamento ou distribuição não cobertos pela fonte. No combustível, os quatro procedimentos normais seriam testes deliberados fora de seus pressupostos, se incluídos.
- **Compatibilidade preliminar:** incerta até resolver semi-largura alvo, aquisição e hipóteses. Pertinência à média escalar não basta para elegibilidade final.

## 5. Baselines existentes, separados da shortlist

| Método local | Papel proposto | Regra | Limite |
|---|---|---|---|
| Fixed budget | `fixed_budget_baseline` | Executar o orçamento definido | Não indica precisão nem convergência |
| Naive FWCI | Baseline de precisão a classificar em A2 | Primeiro checkpoint elegível com semi-largura relativa abaixo do limiar | IC t convencional não garante cobertura no stopping |
| Confirmed FWCI | Critério estatístico local a classificar em A2 | Exigir confirmações consecutivas de precisão | Adaptação operacional, não novo método com prova sequencial |
| AsaPy-inspired | `diagnostic_baseline` | Estabilidade relativa da média e do desvio-padrão | Estabilidade não garante precisão |

Fontes: `src/sandbox_aero/stopping/criteria.py` e `contracts.py`. Os papéis históricos do código não antecipam os papéis neutros da v0.2. `k_confirm` e limiar de estabilidade ainda precisam de aprovação para esta aplicação; seus defaults não são decisões do protocolo. As oito opções do survey não incluem automaticamente esses quatro métodos locais.

## 6. Exclusões nesta triagem

- **Wu (2021), B13-C05:** pertinente a erro relativo da média, mas inspeção em 30, nível nominal de 99%, derivação com fragilidade e pouca diversidade frente ao baseline plug-in. Não priorizado nesta shortlist; não declarado inutilizável.
- **SPSTS, B02-C02:** estágio inicial de 8.192 execuções já excede o teto 300.
- **T₃ de Flegal/Gong:** largura relativa à escala da distribuição, não à magnitude da média; não equivale ao objetivo atual de 2%.
- Contrastes, múltiplas fontes, quantis e seleção: exigem outros contratos; não aumentar a lista com mudança do estimando.

## 7. Decisões necessárias antes do Gate 2

1. Como comparar precisão absoluta e relativa? Definir semi-larguras alvo prospectivas com referência independente ou manter comparações separadas; não usar resultados finais para escolher `d`.
2. Admitiremos coleta em duas/multietapas e fases unitárias? Se sim, registrar exceções ou revisar a condição, com autorização humana. A1 atualmente fixa lote 5.
3. Quais procedimentos normais serão incluídos como teste fora dos pressupostos? Isso é avaliação de sensibilidade, não preservação automática da garantia.
4. Quais branches, parâmetros, estimadores e versões serão implementados?
5. Como julgar métodos sob cap 300 e decidir elegibilidade A5? Parada por precisão e alcance de orçamento não são intercambiáveis.

As questões acima preservam o registro de 05/10/2026. Aquisições, branches, estimadores e parametrizações de desenvolvimento foram autorizados posteriormente; o fechamento científico do Gate 2 não decorre dessa autorização. Pendências atuais e proposta de decisão estão abaixo.

## 8. Reconciliação dos ports em 08/10/2026

Cada linha liga o recorte aprovado ao módulo em `src/sandbox_aero/stopping/`. As pendências dos cartões da seção 4 são históricas quando já resolvidas por estas decisões; pressupostos e limites de garantia continuam vigentes. Nível nominal de desenvolvimento: 0,95; cap externo: 300 execuções. Para C03–C08, `d = 22.31214314840166`, aprovado prospectivamente a partir da referência histórica, sem conversão pela média observada da rodada.

| ID | Nome de composição / módulo | Recorte e parâmetros aprovados | Decisão |
|---|---|---|---|
| C01 | `relative_magnitude` / `relative_magnitude_procedure.py` | T₂ iid; mínimo 50, checkpoint 5, largura total relativa 0,04, p(n)=1/n | [C01](../../docs/decisions/2026-10-07-c01-relative-magnitude.md) |
| C02 | `sts_relative` / `sts_relative_procedure.py` | STSb; m=10, crítico 3,45, beta=0,725, semi-largura relativa 0,02; primeiro 230, passo 10 | [C02](../../docs/decisions/2026-10-07-c02-sts-relative.md) |
| C03 | `chow_robbins` / `chow_robbins_procedure.py` | Estágio inicial 50, unidades, variância n−1 + 1/n; mesmo candidato B10-C01 / 65 | [C03](../../docs/decisions/2026-10-07-c03-chow-robbins.md) |
| C04 | `steland_chang` / `steland_chang_procedure.py` | 3 preliminares separadas, mínimo principal 50; duas etapas, floor+1, variância n−1 | [C04](../../docs/decisions/2026-10-07-c04-steland-chang.md) |
| C05 | `hu_multistage` / `hu_multistage_procedure.py` | P5 corrigido; estágio inicial 51, k=5, rho=0,5, epsilon=(z²+5)/(2rho); horizonte congelado, ceil | [C05](../../docs/decisions/2026-10-07-c05-hu-multistage.md) |
| C06 | `hu_double_sequential` / `hu_double_sequential_procedure.py` | P₁; estágio inicial 51, k=5, rho=0,5; grupos→unidades, sem correção ou horizonte congelado | [C06](../../docs/decisions/2026-10-07-c06-hu-double-sequential.md) |
| C07 | `grouped_contrast` / `grouped_contrast_procedure.py` | P₁,k; estágio inicial de 10 grupos, k=5; contraste primeiro versus média dos restantes; ordem preservada | [C07](../../docs/decisions/2026-10-07-c07-grouped-contrast.md) |
| C08 | `grouped_variance` / `grouped_variance_procedure.py` | P#₁,k; estágio inicial de 10 grupos, k=5; média das variâncias unbiased intragrupo, sem RNG extra | [C08](../../docs/decisions/2026-10-07-c08-grouped-variance.md) |

Os quatro métodos locais têm módulos próprios: `fixed_budget_procedure.py`, `naive_fwci_procedure.py`, `confirmed_fwci_procedure.py` e `asapy_inspired_procedure.py`. [A decisão dos dois últimos](../../docs/decisions/2026-10-07-online-confirmed-asapy.md) autoriza os ports locais, não aprova automaticamente `k_confirm=2` ou `asapy_threshold=0,02` para A3. A CLI e os comandos reais estão no [README](../../README.md#campanha-independente-em-parada-operacional).

**Saídas e truncamento:** C03–C08 e C02 emitem intervalo nativo somente ao concluir; C01 preserva IC normal observado sob cap; naive/confirmed preservam IC t observado, e AsaPy usa IC t diagnóstico. C04 exclui as três preliminares da média, mas não do custo. `completed`, `n_max_reached`, `budget_insufficient`, `source_exhausted` e `failed` são estados operacionais distintos; nenhum constitui A5 por si só.

**Evidência de software:** o handoff de 08/10 registra 862 testes e verificações Ruff/build aprovados no HEAD `f354ab7`; não foram reexecutados nesta reconciliação documental. Smokes anteriores usam repetidamente MC seed 2026: não são campanhas independentes para estimar cobertura. Fidelidade do port continua sujeita a revisão focal antes do piloto científico.

## 9. Decisão humana do Gate 2 — 08/10/2026

**Status: aprovado para desenvolvimento.** O usuário manteve C05–C08 no escopo A5 para investigar robustez fora dos pressupostos, incluiu AsaPy-inspired em A5 como baseline e aprovou a separação inicial relativo/absoluto. Condições adicionais, requisitos S e comparação conjunta serão definidos em A3, sem autorização automática de execução.

A proposta anterior excluía C05–C08 e AsaPy de A5. A decisão humana substitui essa proposta, sem alterar os ports ou atribuir adequação. No caso dos métodos normais, o objeto é o desempenho empírico da aplicação fora da hipótese original, não a validação ou extensão de sua garantia teórica.

| Métodos | Papel aprovado | Objetivo terminal / saída | eligible_for_a5 | Compatibilidade preliminar e justificativa |
|---|---|---|---|---|
| C01–C04 | `candidate` | Precisão da média / estimativa e intervalo nativo | `true` | Incerta: hipótese iid/condições assintóticas, referência e requisitos comuns precisam ser operacionalizados em A3; não há garantia finita herdada do port |
| C05–C08 | `candidate` | Precisão absoluta / estimativa e intervalo nativo | `true` | Robustez empírica fora da hipótese iid normal original, não estabelecida no combustível; A5 julga requisitos da aplicação, sem estender garantia teórica |
| Naive/Confirmed FWCI | `candidate` | Precisão relativa / estimativa e IC t observado | `true` | Critérios estatísticos locais do mesmo objetivo, sem garantia sequencial; requisitos S serão iguais dentro de cada comparação autorizada |
| Fixed budget | `fixed_budget_baseline` | Consumir 300 execuções / estimativa e saída disponível | `false` | Referência de custo realizado, não reconhece precisão; não é referência independente da média populacional |
| AsaPy-inspired | `diagnostic_baseline` | Estabilidade de média e desvio / estimativa e IC diagnóstico | `true` | Baseline elegível por decisão humana; A5 avalia qualidade externa da estimativa produzida pela regra de estabilidade, não presume que estabilidade implique precisão |

**Comparabilidade aprovada:** manter inicialmente separados o grupo relativo (C01/C02/naive/confirmed) e o absoluto (C03–C08). AsaPy permanece baseline de estabilidade, não integrante automático desses grupos. Todos podem compartilhar A4, planos pareados e teto de custo; não produzir ranking universal. O usuário aprovou preparar em A3 uma média de referência para apoiar comparação conjunta. Essa referência deve ter incerteza e suficiência explícitas; a campanha fixed300 não é automaticamente referência populacional independente. Comparação substantiva cruzada, inclusive com AsaPy, depende de requisitos externos S comuns, classe de saída e tratamento de intervalos ausentes/truncamento. Não alterar as regras nativas nem recalibrar d pela média observada após a avaliação.

**Hipóteses encaminhadas a A3:** avaliar desempenho empírico de C05–C08 fora da hipótese normal é objetivo deliberado de robustez. A ausência de normalidade estabelecida não é aprovação da teoria, nem veto automático a esse experimento. A3 deve separar incompatibilidade com a garantia original de incompatibilidade com o objetivo empírico definido: este último admite a condição fora dos pressupostos. Incerteza que impeça julgar S leva a `evidencia_insuficiente`; incompatibilidade conclusiva com o perfil/objetivo de aplicação aprovado segue a precedência da v0.2. Não reescrever a v0.2 nem declarar adequação nesta decisão.

**AsaPy e publicação:** o usuário solicita A5 para comparar qualidade e custo com a baseline associada a metodologia publicada. O código avaliado aqui é a heurística local AsaPy-inspired, não AsaPy real. A3 deve identificar fonte, versão e correspondência da adaptação antes de atribuir resultados ao método publicado. A exclusividade de publicação não foi estabelecida: C01–C08 também derivam de fontes publicadas. As prévias de implementação não autorizam afirmar desempenho melhor/pior.

**Gate 2 fechado para este escopo de desenvolvimento em 08/10/2026**, por decisão humana registrada acima, com hipóteses deliberadamente encaminhadas ao A3. Não equivale a A3 completo, Gate 3, aprovação do piloto ou autorização da campanha principal.

## 10. Histórico da reconciliação

| Data | Registro | Alcance |
|---|---|---|
| 2026-10-07 | Nove decisões vinculadas na seção 8 | Ports e recortes de desenvolvimento aprovados; não congelam A3/A5 |
| 2026-10-08 | Confirmação humana sobre C03 | Mesmo candidato da shortlist, renomeado Chow–Robbins conforme texto integral; sem substituição |
| 2026-10-08 | Reconciliação A1/A2/checklist e início de A3 | Atualização documental autorizada; Gate 2 e rodada do piloto ainda dependem de aprovação específica |
| 2026-10-20 | Seção 11: C02 `incompativel_com_perfil`; AsaPy-inspired como comparador da prática atual; conjunto único com 10 elegíveis | Registra decisões de 19 e 20/10/2026 aprovadas pelo autor; atualização pedida pelo autor em 20/10/2026 |

## 11. Atualização para a campanha principal — 19 e 20/10/2026

Esta seção registra no A2 as decisões de 19/10/2026 sobre candidatos. Ela não muda os ports nem a seção 9, que continua válida para o piloto. A campanha principal segue o [A3 da campanha principal](a3-campanha-principal.md).

| Método | Papel | `eligible_for_a5` | Estado e motivo |
|---|---|---|---|
| C02 | `candidate` | não roda | `incompativel_com_perfil`, por orçamento. A constante crítica 3,45 exige cerca de 733 execuções. Isso passa do teto nas três condições: nominal (300), cauda pesada (cerca de 1.970 contra 800) e dependência (300). O motivo vem da fórmula do método, não de desempenho observado. A implementação continua no código |
| C01, C03–C08, Naive, Confirmed | `candidate` | `true` | Sem mudança de papel |
| AsaPy-inspired | `diagnostic_baseline` | `true` | Mesma exatidão dos demais (meta 95%, tolerância 93%). Também é o comparador da prática atual na avaliação da própria metodologia (prática 1) |
| Fixed | `fixed_budget_baseline` | `false` | Sem mudança: baseline de custo |

- **Conjunto de comparação:** um só conjunto, com os 10 elegíveis. A família (relativa, absoluta, estabilidade) vira coluna informativa. Isso substitui a separação inicial relativo/absoluto da seção 9 para a campanha principal. Justificativa: mesma saída, mesmos requisitos S e mesmo teto por condição (A3 da campanha principal, U20).
- **Contenção:** deixa de ser requisito S para todos os métodos e vira diagnóstico D.
- **Prática 2 da avaliação da metodologia ("confiar no critério"):** usa só os critérios estatísticos. O AsaPy-inspired fica de fora, porque já é a prática 1 (decisão de 20/10/2026).

Decisões: [C02 fora e AsaPy com a mesma régua](../../docs/decisions/2026-10-19-c02-fora-e-asapy-mesma-regra.md); [exatidão nas regras relativas](../../docs/decisions/2026-10-19-exatidao-regras-relativas.md); ["confiar no critério" sem o AsaPy-inspired](../../docs/decisions/2026-10-20-confiar-no-criterio-sem-asapy.md).
