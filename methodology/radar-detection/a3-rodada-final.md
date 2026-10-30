# A3 — Contrato de evidência da rodada final: cenário 03

- **Versão:** `cenario03-final-v1`.
- **Status:** congelado no Gate 3, aprovado pelo autor em 30/10/2026. Decisão: [Gate 3 das rodadas finais](../../docs/decisions/2026-10-30-gate3-rodadas-finais.md).
- **Base:** [A3 do cenário 01](../fuel-route/a3-campanha-principal.md), [A1](a1-perfil-campanha.md), [A2](a2-candidatos.md), [rodadas finais](../../docs/decisions/2026-10-30-rodadas-finais.md) e [comparação](../haltsim-asa-comparison.md).
- **Configuração:** [`a3-rodada-final-config.json`](a3-rodada-final-config.json).

"Herdado" quer dizer: igual ao A3 do cenário 01.

| # | Item | Valor neste A3 |
|---|---|---|
| U01 | Referência | Uma por plataforma. Preliminar de 10.000 execuções, tamanho final fixado por ela, meta de 0,1% a 99%, extensões enquanto a meta falhar (cerca de 90.000 execuções) |
| U02 | Condição nominal | H uniforme 10.000–35.000 ft; V uniforme 350–550 kt; RCS uniforme 1–10 m²; MC; `n_max` 160 |
| U03 | Condições adversas | Nenhuma injetada |
| U04 | Candidatos | C01, C03–C08, Naive, Confirmed, AsaPy (regra real) e Fixed. C02 fica `incompativel_com_perfil` |
| U05 | Papéis | Herdado, com uma mudança: AsaPy sem elegibilidade para o A5 e comparador da prática atual |
| U06 | Parâmetros | Precisão de 2%: `d = 0,02 · r`. AsaPy: comparação `<`, sem `n_min`, limiar 0,02. Os demais são herdados |
| U07 | Batch | Lote de 5. Vale também para o AsaPy, que faz a 1ª comparação no 2º lote |
| U08 | Seeds | Seed-mestra 20261030; condição 20. Chaves: `(3, 20, campanha, componente)`, `(0, 20, componente)` e `(1, 20, componente)`. Componentes: 0 entradas e 5 seed do ASA |
| U09 | Requisitos T | Herdado. A campanha `c` tem as mesmas entradas nas 2 plataformas; o replay recusa qualquer diferença |
| U10 | Requisitos S | Herdado: S1 ≥ 90%, S2 ≥ 90%, exatidão com meta 95% e tolerância 93% |
| U11–U13 | Métricas e precisão Monte Carlo | Herdado |
| U14 | Campanhas | 2.540 |
| U15 | Modo de avaliação | HaltSim: parada operacional. ASA: replay de `n_max` inteiro |
| U16 | Custo | HaltSim: `realized`. ASA: `virtual` por critério. Unidade: execuções do cenário |
| U17 | Falhas e casos raros | Falha técnica é reexecutada no fim, e a contagem fecha com o DOE. `no_detection` conta no custo e fica fora da sequência. A taxa é reportada. No modelo do HaltSim, esse caso não ocorre, porque não ocorreu em 1.000 execuções |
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

Calibrado pela forma, com `asa/tools/calibrate_shapes.py`, sobre as 1.000 execuções da caracterização. Constantes: `src/sandbox_aero/models/radar.py`.

- **Forma:** `R = exp(4,62927) · RCS^0,19604 · exp(0,05479 · H / 10.000)`, com R² de 0,998 no logaritmo.
- **Ruído:** nenhum, como no ASA, onde a seed não muda a detecção.
- **Velocidade:** é sorteada, mas não entra na fórmula. Seu efeito medido é desprezível.
- **Diferença em relação ao A1:** o rascunho previa a equação do radar e o horizonte radar. O expoente ajustado do RCS é 0,196, não 0,25, e o horizonte não limita a faixa observada. Por isso a forma é empírica.

| Saída | Média ASA / modelo | CV ASA / modelo | Assimetria ASA / modelo |
|---|---|---|---|
| Distância da detecção (NM) | 158,5 / 158,4 | 0,116 / 0,117 | −0,54 / −0,43 |

## Expectativas prévias (U26)

Vêm da caracterização e da teoria dos procedimentos. Errar uma expectativa não é falha.

| Grupo | Expectativa |
|---|---|
| Candidatos | Forma limitada e sem cauda, com `n` de cerca de 130 e razão `n/n_max` de 0,8. Comportamento próximo ao da nominal do cenário 01 |
| AsaPy | Parada precoce e exatidão baixa, porque a regra mede estabilidade, não precisão |

## Gate 3

Aprovado pelo autor em 30/10/2026. A aprovação cobre este A3, o lote de 5 do AsaPy (U07) e as expectativas prévias (U26).
