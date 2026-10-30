# A3 — Contrato de evidência da rodada final: cenário 02

- **Versões:** `cenario02-final-v1` (erro do 1º míssil) e `cenario02-tempo-abate-final-v1` (tempo até o abate).
- **Status:** congelado no Gate 3, aprovado pelo autor em 30/10/2026. Decisão: [Gate 3 das rodadas finais](../../docs/decisions/2026-10-30-gate3-rodadas-finais.md).
- **Base:** [A3 do cenário 01](../fuel-route/a3-campanha-principal.md), [A1](a1-perfil-campanha.md), [A2](a2-candidatos.md), [rodadas finais](../../docs/decisions/2026-10-30-rodadas-finais.md) e [comparação](../haltsim-asa-comparison.md).
- **Configurações:** [`a3-rodada-final-config.json`](a3-rodada-final-config.json) e [`a3-rodada-final-tempo-abate-config.json`](a3-rodada-final-tempo-abate-config.json). As 2 diferem só em `response` e na versão.

"Herdado" quer dizer: igual ao A3 do cenário 01.

| # | Item | Valor neste A3 |
|---|---|---|
| U01 | Referência | Uma por plataforma. Preliminar de 10.000 execuções, tamanho final fixado por ela, meta de 0,25% a 99%, extensões enquanto a meta falhar. O tempo até o abate dita o tamanho no ASA (cerca de 80.000 execuções). As 2 saídas usam as mesmas linhas |
| U02 | Condição nominal | H uniforme 15.000–40.000 ft; V uniforme 350–550 kt; MC; `n_max` 145 |
| U03 | Condições adversas | Nenhuma injetada. O tempo até o abate é a cauda pesada natural |
| U04 | Candidatos | C01, C03–C08, Naive, Confirmed, AsaPy (regra real) e Fixed. C02 fica `incompativel_com_perfil` |
| U05 | Papéis | Herdado, com uma mudança: AsaPy sem elegibilidade para o A5 e comparador da prática atual |
| U06 | Parâmetros | Precisão de 5% nas 2 saídas: `d = 0,05 · r`, `relative_width` 0,10, `relative_epsilon` 0,05. AsaPy: comparação `<`, sem `n_min`, limiar 0,02. Os demais são herdados |
| U07 | Batch | Lote de 5. Vale também para o AsaPy, que faz a 1ª comparação no 2º lote |
| U08 | Seeds | Seed-mestra 20261030; condição 10. Chaves: `(3, 10, campanha, componente)`, `(0, 10, componente)` e `(1, 10, componente)`. Componentes: 0 entradas, 5 seed do ASA, 6 erro do míssil, 7 desfecho dos disparos, 8 tempo extra. Os componentes 6 a 8 existem só no HaltSim |
| U09 | Requisitos T | Herdado. A campanha `c` tem as mesmas entradas nas 2 plataformas; o replay recusa qualquer diferença |
| U10 | Requisitos S | Herdado: S1 ≥ 90%, S2 ≥ 90%, exatidão com meta 95% e tolerância 93% |
| U11–U13 | Métricas e precisão Monte Carlo | Herdado |
| U14 | Campanhas | 2.540 |
| U15 | Modo de avaliação | HaltSim: parada operacional. ASA: replay de `n_max` inteiro |
| U16 | Custo | HaltSim: `realized`. ASA: `virtual` por critério. Unidade: execuções do cenário |
| U17 | Falhas e casos raros | Falha técnica é reexecutada no fim, e a contagem fecha com o DOE. `no_shot` e `no_detonation` contam no custo e ficam fora da sequência do erro do 1º míssil. No tempo até o abate, essas execuções ficam na sequência. A taxa de cada caso é reportada. Nos modelos do HaltSim, esses casos não ocorrem, porque não ocorreram em 1.000 execuções |
| U18 | Outliers | Herdado: nenhuma exclusão |
| U19 | Semântica terminal | Herdado |
| U20 | Estados A5 | Herdado. Conjunto de comparação com os 9 candidatos elegíveis |
| U21–U23 | Proveniência e reprodução | Herdado, com o [roteiro de execução](../rodadas-finais-execucao.md). `freeze.json` guarda os hashes do lado ASA |
| U24 | Limites de transferência | Modelo sintético calibrado pela forma. Não vale para outro cenário, outro `n_max` ou outro batch |
| U25 | Versão congelada | Versão do cabeçalho; o commit fica em `freeze.json` |
| U26 | Expectativas prévias | Seção abaixo |
| U27 | Emendas | Nenhuma |
| U28 | Favorecimento | Calibração só com `outputs/asa-char-20261029/`, antes de abrir qualquer saída de campanha do ASA |
| U29 | Avaliação da metodologia | Herdado, com o AsaPy real como prática 1. A ablação "sem condições adversas" não se aplica |

## Modelo do HaltSim

Calibrado pela forma, com `asa/tools/calibrate_shapes.py`, sobre as 1.000 execuções da caracterização. Constantes: `src/sandbox_aero/models/engagement.py`.

- **Erro do 1º míssil:** uniforme entre um piso e 25 m. O piso cai com a altitude e a velocidade.
- **Tempo até o abate:** tempo do 1º disparo linear em altitude e velocidade, mais um tempo extra por disparo adicional.
- **Desfecho:** probabilidades fixas, iguais às contagens observadas. O alvo não abatido recebe 839,9 s.

| Saída | Média ASA / modelo | CV ASA / modelo | Assimetria ASA / modelo |
|---|---|---|---|
| Erro do 1º míssil (m) | 18,45 / 18,45 | 0,210 / 0,210 | −0,15 / −0,10 |
| Tempo até o abate (s) | 233,0 / 233,3 | 0,275 / 0,282 | 5,47 / 5,38 |

**Limite:** os 5 alvos não abatidos estavam a 30.800 ft ou mais. O modelo não usa essa dependência, porque 5 casos não sustentam uma curva.

## Expectativas prévias (U26)

Vêm da caracterização e da teoria dos procedimentos. Errar uma expectativa não é falha.

| Saída | Expectativa |
|---|---|
| Erro do 1º míssil | Forma quase uniforme e `n` de cerca de 68. Candidatos com adequação e custo perto de 70 a 100 execuções |
| Tempo até o abate | Cauda pesada e `n` de cerca de 116. Exatidão abaixo da nominal, como na cauda pesada do cenário 01. Sem palpite numérico |
| AsaPy, nas 2 saídas | Parada precoce e exatidão baixa, porque a regra mede estabilidade, não precisão |

## Gate 3

Aprovado pelo autor em 30/10/2026. A aprovação cobre este A3, o lote de 5 do AsaPy (U07), a precisão de 5% no tempo até o abate (U06) e as expectativas prévias (U26).
