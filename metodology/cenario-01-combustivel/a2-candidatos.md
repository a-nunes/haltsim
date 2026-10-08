# A2 — Triagem de procedimentos: cenário 01, combustível

- **Data:** 5 de outubro de 2026.
- **Status:** shortlist provisória de oito contribuições; Gate 2 aberto.
- **Perfil:** [A1](a1-perfil-campanha.md).
- **Acompanhamento:** [Checklist](checklist.md).
- **Escopo:** investigação documental. Nenhum novo critério implementado ou campanha executada.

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
| C03 | B10-C01 / 65 | Mukhopadhyay et al. (2020a), V1 não paramétrico | Absoluta | Pertinente à distribuição; tolerância e inspeção unitária diferem do contrato |
| C04 | B13-C01 / 87 | Steland e Chang (2021), duas etapas não paramétricas | Absoluta | Pertinente à distribuição; horizonte final calculado uma vez |
| C05 | B07S1-C02 / 40 | Hu (2021), família multietápica | Absoluta | Normalidade e arquitetura de etapas exigem tratamento explícito |
| C06 | B07S1-C03 / 41 | Hu (2022), P₁(k,ρ) | Absoluta | Normalidade; segunda fase unitária conflita com lote 5 |
| C07 | B10-C07 / 71 | Mukhopadhyay et al. (2020c), P₁,k agrupado | Absoluta | Grupos de 5 são possíveis; teoria depende de normalidade |
| C08 | B10-C09 / 73 | Mukhopadhyay et al. (2020d), P#₁,k agrupado | Absoluta | Grupos de 5 são possíveis; estimador de escala diferente, teoria normal |

São oito contribuições para investigação. Branches agrupados e parâmetros `k=5` são propostas de leitura/implementação, não variantes finais aprovadas.

## 4. Cartões preliminares

### C01 — Flegal e Gong (2015): T₂

- **Família/objetivo:** largura fixa por magnitude relativa para uma expectativa escalar.
- **Regra/evidência:** compara largura total de intervalo, acrescida de salvaguarda, com uma fração da magnitude da estimativa. Usa estimativa e variância assintótica.
- **Pressupostos/garantia:** alvo não nulo, limite funcional e consistência forte; Proposition 2 fornece terminação e cobertura assintóticas, não garantia finita automática em 300.
- **Modo:** sequencial online na aquisição da fonte. A especialização iid deve definir o estimador de variância, sem copiar batch means de MCMC automaticamente.
- **Pendências:** distinguir largura total de semi-largura; calibrar tolerância e salvaguarda; justificar inspeções de 5 e mínimo 50. Cap 300 não herda automaticamente a cobertura assintótica.
- **Evidência disponível:** simulações e comparações publicadas; procedimento/pacotes nomeados, sem pacote completo de código, versões e seeds.
- **Fonte:** `flegal2015relative.pdf`, pp. 3–5; ledger linha 37.

### C02 — Dong e Glynn (2019): extensão relativa STS

- **Família/objetivo:** intervalo sequencial por séries temporais padronizadas (STS), precisão relativa.
- **Regra/evidência:** após mínimo inicial, compara escala STS e valor crítico calibrado no stopping com tolerância vezes magnitude da média; saída multiplicativa.
- **Pressupostos/garantia:** aproximação forte e funcionais admissíveis; alegação assintótica. O caso de média positiva evita a inversão de extremos registrada para estimativas negativas, não resolve todas as lacunas.
- **Modo:** sequencial. Os grupos internos STS não são os lotes de aquisição.
- **Pendências:** mínimo inicial pode exceder 300; escolher funcional e crítico; verificar discretização em lotes de 5. Algorithm 1 cobre o ramo absoluto, não entrega uma implementação pronta do relativo.
- **Evidência disponível:** experimento relativo restrito a alvo positivo, sem comparação ou avaliação de robustez separadas para essa extensão.
- **Fonte:** `dong2019asymptotic.pdf`, pp. 5–8; ledger linha 35.

### C03 — Mukhopadhyay et al. (2020a): V1 não paramétrico

- **Família/objetivo:** FWCI sequencial de média, tolerância absoluta `d`.
- **Regra/evidência:** usa variância amostral com regularizador `1/n`, testa a fronteira a cada observação e emite média ± `d`.
- **Pressupostos/garantia:** iid, variância não degenerada e quarto momento. O artigo demonstra limite assintótico do **tempo de parada**; não demonstra nessa contribuição cobertura no índice aleatório.
- **Modo:** online com aquisição unitária.
- **Pendências:** `d` prospectivo e comparável; aquisição unitária versus lote 5; mínimo e cap. Substituir `d` por 2% da média acumulada cria uma regra diferente.
- **Evidência disponível:** vários pilotos e distribuições não normais; regra descrita, sem código/seeds reportados.
- **Fonte:** `mukhopadhyay2020eda.pdf`, pp. 7–8; ledger linha 66.

### C04 — Steland e Chang (2021): duas etapas

- **Família/objetivo:** intervalo não paramétrico de largura absoluta fixa.
- **Regra/evidência:** dimensiona estágio inicial, estima variância e calcula uma vez o tamanho final. Coleta a complementação e emite média ± `d`.
- **Pressupostos/garantia:** hipóteses iid e de momentos/limite aleatório; resultados assintóticos de cobertura, consistência e eficiência. Condições de segunda ordem são mais fortes.
- **Modo:** coleta em etapas. Não é inspeção contínua após cada lote; online não exige, por definição, testar precisão em toda observação.
- **Pendências:** origem e inclusão das três observações iniciais; mínimo inicial, arredondamento, cap e precisão absoluta. Validar se esse desenho será admitido no contrato, sem forçá-lo a first-hit.
- **Evidência disponível:** avaliação sob normal, t(5) e uniforme, incluindo resultados desfavoráveis; algoritmo em alto nível, sem pacote de código.
- **Fonte:** `steland2021high.pdf`, pp. 5–11; ledger linha 88.

### C05 — Hu (2021): P(ρ,k,ε)

- **Família/objetivo:** FWCI multietápico para média normal, precisão absoluta.
- **Regra/evidência:** coleta grupos até etapa intermediária, congela a variância, dimensiona e executa a complementação final.
- **Pressupostos/garantia:** normal iid; eficiência e expansão de cobertura assintóticas com restrições por branch. Não afirmar cobertura finita mínima de 95%.
- **Modo:** online em etapas, não first-hit contínuo até o final.
- **Pendências:** branch e parâmetros; piloto exige forma `m=k·m₀+1` — com k=5, 50 não atende essa congruência. Complementação pode não ser múltipla de 5. Não alterar A1 silenciosamente.
- **Evidência disponível:** simulações em parâmetros diferentes e perturbação de condições estruturais; equações implementáveis, sem código fornecido.
- **Fonte:** `hu2021improving.pdf`, pp. 2–4; ledger linha 41.

### C06 — Hu (2022): P₁(k,ρ)

- **Família/objetivo:** FWCI normal de precisão absoluta com aquisição dupla.
- **Regra/evidência:** usa grupos até etapa intermediária e depois coleta/testa observação por observação até parar.
- **Pressupostos/garantia:** normal iid e regime assintótico com piloto crescente; terminação e expansões de tamanho/cobertura. Há subcobertura finita reportada.
- **Modo:** online; segunda fase unitária faz parte da regra.
- **Pendências:** congruência do piloto, parâmetros, precisão e cap. Manter lote 5 até o fim modifica P₁; precisa de decisão explícita, não simples ajuste técnico.
- **Evidência disponível:** comparações e simulações; regra equacional reproduzível, sem software fornecido.
- **Fonte:** `hu2022double.pdf`, pp. 6–8; ledger linha 42.

### C07 — Mukhopadhyay et al. (2020c): P₁,k

- **Família/objetivo:** FWCI normal agrupado de precisão absoluta.
- **Regra/evidência:** forma contrastes internos por grupo, estima variância e testa após cada grupo completo; emite média de todas as observações ± `d`.
- **Pressupostos/garantia:** normal iid, k fixo e piloto conforme o resultado utilizado; terminação, eficiência e cobertura assintóticas.
- **Modo:** online em grupos. k=5 permite investigar mínimo de 10 grupos e teto de 60 grupos, sujeito às demais hipóteses.
- **Pendências:** definir `d`, piloto e estimador exatos. A evidência publicada concentra-se em outros valores de k; não chamar k=5 de validação finita já demonstrada. Existem configurações com subcobertura material.
- **Evidência disponível:** simulações e MATLAB mencionado; código não fornecido.
- **Fonte:** `mukhopadhyay2020purelya.pdf`, pp. 21–28; ledger linha 72.

### C08 — Mukhopadhyay et al. (2020d): P#₁,k

- **Família/objetivo:** FWCI normal agrupado com estimador de escala permutado, precisão absoluta.
- **Regra/evidência:** usa média das variâncias intragrupo, testa por grupo e emite média ± `d`.
- **Pressupostos/garantia:** normal iid, k fixo e condições do piloto; cobertura e eficiência assintóticas. Ganho do estimador não prova dominância finita de cobertura ou custo.
- **Modo:** online em grupos; k=5 e piloto de 10 grupos merecem avaliação, não aprovação automática.
- **Pendências:** tolerância, branch, piloto e cap. A expansão de cobertura exige pelo menos seis grupos; respeitar as demais condições da fonte.
- **Evidência disponível:** simulações com k=5 e comparações; acumuladores e regras descritos, sem código/seeds fornecidos.
- **Fonte:** `mukhopadhyay2020purelyb.pdf`, pp. 15–20; ledger linha 74.

### Campos comuns ainda abertos nos oito cartões

- **Identificador/versão de implementação:** nenhum port novo existe. Associar a cada procedimento seu ID de fonte, branch e revisão de código quando implementado.
- **Papel pretendido:** candidato em investigação. Papel definitivo e `eligible_for_a5` ainda não atribuídos; não tratar pendência como false nem como aprovação.
- **Comparador:** orçamento fixo sob o mesmo desenho; os baselines locais podem fornecer diagnóstico adicional.
- **Cap/fallback proposto por A1:** avaliar condição terminal completa antes de cap; se não atendida até 300, preservar saída disponível e registrar `n_max_reached`. Essa limitação é do protocolo, não garantia original dos artigos.
- **Transferência proibida:** não estender garantias para precisão relativa, discretização, truncamento ou distribuição não cobertos pela fonte. No combustível, os quatro procedimentos normais seriam testes deliberados fora de seus pressupostos, se incluídos.
- **Compatibilidade preliminar:** incerta até resolver tolerância, aquisição e hipóteses. Pertinência à média escalar não basta para elegibilidade final.

## 5. Baselines existentes, separados da shortlist

| Método local | Papel proposto | Regra | Limite |
|---|---|---|---|
| Fixed budget | `fixed_budget_baseline` | Executar o orçamento definido | Não indica precisão nem convergência |
| Naive FWCI | Baseline de precisão a classificar em A2 | Primeiro checkpoint elegível com semi-largura relativa abaixo do limiar | IC t convencional não garante cobertura no stopping |
| Confirmed FWCI | Comparador local a classificar em A2 | Exigir confirmações consecutivas de precisão | Adaptação operacional, não novo método com prova sequencial |
| AsaPy-inspired | `diagnostic_baseline` | Estabilidade relativa da média e do desvio-padrão | Estabilidade não garante precisão |

Fontes: `src/sandbox_aero/stopping/criteria.py` e `contracts.py`. Os papéis históricos do código não antecipam os papéis neutros da v0.2. `k_confirm` e limiar de estabilidade ainda precisam de aprovação para esta aplicação; seus defaults não são decisões do protocolo. As oito opções do survey não incluem automaticamente esses quatro comparadores.

## 6. Exclusões nesta triagem

- **Wu (2021), B13-C05:** pertinente a erro relativo da média, mas inspeção em 30, nível nominal de 99%, derivação com fragilidade e pouca diversidade frente ao baseline plug-in. Não priorizado nesta shortlist; não declarado inutilizável.
- **SPSTS, B02-C02:** estágio inicial de 8.192 observações já excede o teto 300.
- **T₃ de Flegal/Gong:** tolerância relativa à escala da distribuição, não à magnitude da média; não equivale ao objetivo atual de 2%.
- Contrastes, múltiplas fontes, quantis e seleção: exigem outros contratos; não aumentar a lista com mudança do estimando.

## 7. Decisões necessárias antes do Gate 2

1. Como comparar precisão absoluta e relativa? Definir tolerâncias prospectivas com referência independente ou manter comparações separadas; não usar resultados finais para escolher `d`.
2. Admitiremos coleta em duas/multietapas e fases unitárias? Se sim, registrar exceções ou revisar a condição, com autorização humana. A1 atualmente fixa lote 5.
3. Quais procedimentos normais serão incluídos como teste fora dos pressupostos? Isso é avaliação de sensibilidade, não preservação automática da garantia.
4. Quais branches, parâmetros, estimadores e versões serão implementados?
5. Como julgar métodos sob cap 300 e decidir elegibilidade A5? Parada por precisão e alcance de orçamento não são intercambiáveis.

**Gate 2 permanece aberto.** A shortlist amplia as opções sem autorizar oito implementações. A leitura operacional detalhada e as decisões de compatibilidade devem preceder o protocolo A3.
