# A3 — Contrato de evidência da campanha principal: cenário 01

- **Versão:** `cenario01-principal-v1`, congelada em 20/10/2026 (tag `a3-campanha-principal-congelado`).
- **Status:** congelado no Gate 3 em 20/10/2026. O autor aprovou U01–U29 de forma explícita (v0.3, §14) e autorizou a campanha principal. Mudança depois desta data só por emenda datada (U27).
- **Base:** [metodologia v0.3](../../docs/metodologia-experimental-v0.3.md), lista única do A3 (§5.3); [A1](a1-perfil-campanha.md); [A2](a2-candidatos.md); decisões de 19/10/2026 em `docs/decisions/`.
- **Histórico:** o A3 do piloto fica em [a3-contrato-evidencia.md](a3-contrato-evidencia.md). Valores herdados dele estão marcados como "herdado".
- **Legenda:** **PENDENTE (Dn)** = decisão humana número `n` da lista da §2; **AUTO** = preenchido no congelamento, pela rodada ou pelo Git.

## 1. Lista única

| # | Item | Valor neste A3 | Origem |
|---|---|---|---|
| U01 | Referência e suficiência | Uma referência MC independente por condição. Nominal: `r = 1114.6116506227847` (165.676 execuções; semi-largura relativa 0,09999% a 99%). Adversas: mesma regra da nominal (preliminar de 10.000, tamanho final fixado antes, meta 0,1% a 99%). Cauda pesada: `r = 1164.8437767635767` (468.826 execuções; 0,0983%). Dependência: `r = 1115.2447813889169` (183.661 execuções, com 2 extensões; 0,099998%). Rodada de 20/10/2026: `outputs/referencias-adversas-20261020/`. Na dependência, a referência sorteia um fator do dia por execução (execuções independentes). Se a meta falhar, extensões sucessivas pela mesma regra até atingi-la | Herdado (A3 do piloto, §3) + `2026-10-20-referencia-dependencia-amostras-independentes.md` + `2026-10-20-extensao-da-referencia-ate-a-meta.md` |
| U02 | Condição nominal | Vento N(0, 20) kt; ruído lognormal σ 0,03; H uniforme 10.000–35.000 ft; V uniforme 350–550 kt; rota 150 NM; MC; `n_max` 300 | Herdado (A1) |
| U03 | Condições adversas | Cauda pesada: 5% dos voos com vento N(−200, 30) kt, `n_max` 800 (testa normalidade). Dependência: fator do dia lognormal σ 0,05 em blocos de 25 execuções, `n_max` 300 (testa independência) | `2026-10-19-condicoes-adversas-campanha-principal.md` |
| U04 | Candidatos elegíveis | C01, C03–C08, Naive, Confirmed e AsaPy-inspired (11 métodos com Fixed). C02 recebe `incompativel_com_perfil` sem rodar | `2026-10-19-c02-fora-e-asapy-mesma-regra.md` |
| U05 | Papéis neutros | C01, C03–C08, Naive, Confirmed: `candidate`. AsaPy-inspired: `diagnostic_baseline`, elegível ao A5 e comparador da prática atual. Fixed: `fixed_budget_baseline`, não elegível | Herdado (A2, §9) + decisão de 19/10 |
| U06 | Parâmetros dos critérios | Como no piloto v2: `n_min` 50, nível nominal 95%, `k_confirm` 2, limiar AsaPy 0,02, `d = 0,02 · r` da condição, fixado antes. Fixed usa `n_max` da condição | Herdado (configuração v2) |
| U07 | Batch e checkpoints | Lote de 5; checkpoints a cada lote a partir de `n_min` | Herdado |
| U08 | Seeds | Seed-mestra 20261008. Ramo novo: `SeedSequence(20261008, spawn_key=(3, condição, campanha, componente))`. Condição 0 nominal, 1 cauda pesada, 2 dependência. Componentes: 0 entradas, 1 vento, 2 ruído, 3 evento da mistura, 4 fator do dia. Referências adversas: `(0, condição, componente)` na preliminar e `(1, condição, componente)` na final. Propósitos 0–2 dos pilotos e 4 do caso simples (20/10/2026) não são reutilizados | Novo |
| U09 | Requisitos T | Lista da Classe T da v0.3. Pareamento exigido: os métodos de uma campanha usam o mesmo plano e os mesmos streams. Tolerâncias numéricas de repetição: campos exatos (entradas, ids, chaves de stream, contagens, estado); numéricos `rtol 1e-12`, `atol 1e-10` | Herdado (configuração v2) |
| U10 | Requisitos S | S1 conclusão nativa ≤ `n_max`, taxa ≥ 90% (limiar único). S2 incerteza declarada `h ≤ d · (1 + ε)`, taxa ≥ 90% (limiar único). Exatidão `|x̄ − r| ≤ d`, meta 95%, tolerância 93%, três resultados, para todos os métodos. Contenção do intervalo é diagnóstico D | Decisões de 19/10 |
| U11 | Métricas P | Custo realizado em execuções: distribuição e pares contra Fixed. Seleção condicional por condição: vence o candidato adequado com menor custo médio; custo médio idêntico é empate, e todos os empatados vencem. Sem limiar material (`δ = 0`, fixado antes). O intervalo t pareado da diferença é reportado ao lado, sem mudar a regra | Herdado + D4 (19/10/2026) |
| U12 | Diagnósticos D | Contenção condicional; disponibilidade de intervalo; distribuição dos estados terminais. Extensões não usadas: recuo pós-parada, falso platô, estabilidade local, sensibilidade a batch | `2026-10-19-favorecimento-e-itens-sem-definicao.md` |
| U13 | Precisão Monte Carlo | Taxas S: Wilson 95%. Médias (custo, erro contra `r`, economia): intervalo t 95% com erro-padrão Monte Carlo `s/√n`. Diferenças de custo entre métodos da mesma campanha: intervalo t pareado 95%. Medianas e quantis: só descrição | v0.3 §8 + D2 (19/10/2026) |
| U14 | Número de campanhas | 2.540 por condição e método | `2026-10-19-numero-de-campanhas.md` |
| U15 | Modo de avaliação | Parada operacional, como no piloto v2. Replay disponível pela biblioteca, sem uso nesta campanha; a equivalência entre os modos está coberta por teste | D5 (19/10/2026) |
| U16 | Semântica de custo | Unidade: execuções do cenário, incluindo auxiliares. `cost_status: realized`. Baseline: Fixed com `n_max` da condição | Herdado + D5 |
| U17 | Falhas e exclusões | Sem retry automático. Falha técnica preserva a evidência e interrompe para diagnóstico. `n_max_reached` e `budget_insufficient` entram nas taxas e falham S1. `source_exhausted` e `failed` são investigação T, não falha estatística | Herdado (A3 do piloto, §4 e §5.1) |
| U18 | Outliers | Nenhuma exclusão de outliers | Herdado |
| U19 | Semântica terminal | Avaliar o terminal completo antes do cap, inclusive em `n_max` exato. Sem atendimento e sem orçamento: `n_max_reached`. Pedido indivisível que não cabe: `budget_insufficient`. Intervalo ausente é ausência, não zero | Herdado (A3 do piloto, §4) |
| U20 | Estados A5 | 4 estados, precedência da v0.3, com a emenda de 20/10/2026: a falha conclusiva de um requisito S vence o inconclusivo de outro (`2026-10-20-falha-conclusiva-vence-inconclusivo.md`). "Atende com tolerância" → `adequado`, com ressalva automática. Ação recomendada pelo mapa fixo. Conjunto de comparação único com os 10 elegíveis (C01, C03–C08, Naive, Confirmed, AsaPy-inspired); a família (relativa, absoluta, estabilidade) é coluna informativa. Justificativa (Gate 2, "objetivos justificadamente comparáveis"): mesma saída, mesmos requisitos S e mesmo teto por condição | Decisões de 19/10 + D3 (19/10/2026) |
| U21 | Proveniência | AUTO: configuração, schemas, manifesto, versões, hashes, ambiente. Configuração: [`a3-campanha-principal-config.json`](a3-campanha-principal-config.json). O executor grava no manifesto o hash da configuração, a revisão, o estado da árvore e o hash de cada fonte | [Pacote pré-execução](pacote-pre-execucao.md), §1, §7 e §8 |
| U22 | Commit limpo | AUTO | [Pacote pré-execução](pacote-pre-execucao.md), §1–2 |
| U23 | Pacote de reprodução humana | [Pacote pré-execução](pacote-pre-execucao.md), conforme v0.3 §10.3: comandos, recursos, seeds, schemas, tolerâncias numéricas, lockfile e checksums | v0.3 §10.3 |
| U24 | Limites de transferência | Cenário sintético; consumo é métrica da bancada. Não vale para ASA/AsaPy original, outros modelos, outras intensidades das adversas, outros batches ou outro `n_max` | Decisões de 19/10 |
| U25 | Versão congelada do A3 | `cenario01-principal-v1` (cabeçalho deste arquivo e `protocol_version` da configuração); tag `a3-campanha-principal-congelado` | Gate 3, 20/10/2026 |
| U26 | Expectativas prévias | Registradas na §3, antes da rodada | D6 (19/10/2026) |
| U27 | Emendas | As emendas da v0.3 §12.4, de 09/10, 19/10 e 20/10. Emenda de 25/10/2026: troca de termos para a linguagem ubíqua do [glossário](../glossario.md), sem mudança de regra, parâmetro ou resultado; hashes recalculados no [pacote pré-execução](pacote-pre-execucao.md), §8 | v0.3 §12.4 |
| U28 | Sensibilidade e favorecimento | Checagem documental: (1) condições escolhidas sem rodar critérios (`outputs/adversa-caracterizacao-20261019/`); (2) um pressuposto por condição adversa; (3) comparador da prática atual fixado antes. Sensibilidade à intensidade: limitação declarada | `2026-10-19-favorecimento-e-itens-sem-definicao.md` |
| U29 | Avaliação da metodologia | Erro de recomendação: critério recomendado com exatidão observada < 93%. Práticas atuais: (1) AsaPy-inspired sempre; (2) confiar no critério (mais barato entre os critérios estatísticos que param sozinhos em ≥ 90%, pela taxa pontual; sem o AsaPy-inspired). Ablação: (1) sem Wilson; (2) sem "S antes de P"; (3) sem condições adversas | `2026-10-19-pratica-atual-e-ablacao.md` |

## 2. Decisões pendentes para o Gate 3

| # | Decisão | Itens |
|---|---|---|
| D1 | ✅ Confirmado pelo autor em 19/10/2026: valores herdados do piloto | U01 (regra das adversas), U06, U07, U08, U09 (inclui pareamento e tolerâncias numéricas), U17, U18, U19 |
| D2 | ✅ Confirmado pelo autor em 19/10/2026: intervalo t com EP Monte Carlo; t pareado para diferenças | U13 |
| D3 | ✅ Confirmado pelo autor em 19/10/2026: conjunto único com os 10 elegíveis | U20 |
| D4 | ✅ Confirmado pelo autor em 19/10/2026: menor custo médio vence; empate só com custo idêntico | U11 |
| D5 | ✅ Confirmado pelo autor em 19/10/2026: parada operacional (custo realizado) | U15, U16 |
| D6 | ✅ Aprovado pelo autor em 19/10/2026: expectativas da §3 | U26 |
| D7 | ✅ Aprovado pelo autor em 19/10/2026: versão enxuta | U29 |
| Gate 3 | ✅ Aprovado pelo autor em 20/10/2026: lista U01–U29, congelamento e rodada da campanha principal | U01–U29 |

## 3. Expectativas prévias (U26)

Registradas em 19/10/2026, antes da campanha principal. A nominal vem do piloto v2 (exploratório). As adversas vêm da teoria dos procedimentos e da caracterização do modelo (`outputs/adversa-caracterizacao-20261019/`). Errar uma expectativa não é falha; ela serve para comparar com o resultado.

| Candidato | Nominal | Cauda pesada | Dependência |
|---|---|---|---|
| C03, C06, C08 | Adequado, com ressalva de tolerância (exatidão ~94%); C03 e C06 empatam em custo (~241 execuções) | Exatidão abaixo do nominal; adequado, com ressalva de tolerância, ou inadequado | Inadequado (exatidão ~72%) |
| C05 | Adequado, com ressalva de tolerância, ou inadequado (exatidão perto de 93%) | Como C03 | Inadequado |
| C04 | Inadequado (S1 ~88%: estima `n` cedo e passa do teto) | Pior que C03: em ~8% das campanhas, o estágio inicial de 50 não tem vento forte e subestima `n` | Inadequado |
| C07 | Entre adequado, com ressalva de tolerância, e inadequado (S1 ~93%) | Como C04 | Inadequado |
| C01, Naive, Confirmed | Adequado (exatidão ~95%; S2 passa com a régua `h ≤ d·(1+ε)`) | Como C03 | Inadequado |
| AsaPy-inspired | Inadequado (exatidão ~68%; S2 0%) | Inadequado | Inadequado |
| Vencedor | C03 e C06 empatados | Sem palpite numérico | Nenhum adequado |

Motivos:

- Dependência: os critérios param quando estimam semi-largura `d`. Com efeito de desenho 3,3, a semi-largura verdadeira é cerca de √3,3 ≈ 1,8 vez maior. Então só ~72% das médias ficam a até `d` de `r` (aproximação com blocos completos).
- Cauda pesada: a teoria dos procedimentos supõe normalidade; em amostra finita, regras sequenciais tendem a cobrir menos que o nominal (kawai2026sequential, p. 1). Não há base para número.
- Limiares: S1 e S2 (90%) são escolha de bancada aprovada em 08/10/2026 e toleram até 10% de campanhas sem conclusão ou com intervalo largo. Exatidão: 95% é o nível nominal dos procedimentos; a margem de 2 pontos cobre a subcobertura em amostra finita e é escolha de projeto.

## 4. Histórico

| Data | Ação |
|---|---|
| 2026-10-19 | Rascunho criado a partir da lista única da v0.3 e das decisões de 19/10/2026 |
| 2026-10-19 | D1–D7 decididos pelo autor; faltam os valores das referências adversas (dependem do código) e os itens AUTO do congelamento |
| 2026-10-20 | U01: referência da dependência com um fator do dia por execução (decisão do autor) |
| 2026-10-20 | U20: falha conclusiva vence o inconclusivo no A5 (decisão do autor; emenda da v0.3) |
| 2026-10-20 | U01: extensões da referência até atingir a meta de 0,1% (decisão do autor) |
| 2026-10-20 | U29: "confiar no critério" sem o AsaPy-inspired, pela taxa pontual (decisão do autor) |
| 2026-10-20 | U01: referências das adversas calculadas (cauda pesada e dependência); faltam só os itens AUTO do congelamento |
| 2026-10-20 | U08: propósito 4 reservado ao caso simples. U21–U23: configuração e pacote pré-execução propostos para o Gate 3. U27: emenda de 20/10 |
| 2026-10-20 | Gate 3 aprovado pelo autor; A3 congelado como `cenario01-principal-v1` |
| 2026-10-25 | U27: emenda de linguagem ubíqua (decisão do autor). Só troca termos; regras, parâmetros, configuração e resultados não mudam |
