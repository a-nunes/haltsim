# Comparação HaltSim × ASA

Protocolo da réplica nas duas plataformas ([decisão](../docs/decisions/2026-10-30-replica-haltsim-asa.md)). A tabela final desta comparação é o resultado central do OE4.

## 1. Questão e hipótese

**Questão:** a conclusão de adequação obtida no HaltSim prevê a obtida no ASA, para a mesma campanha, a um custo muito menor?

**Hipótese:** a adequação depende da forma da resposta (CV, assimetria, cauda, dependência), não do simulador que a gera.

**Unidade de análise:** par cenário × critério.

**Critérios levados ao ASA:** todos os da campanha principal. O desenho é pareado, então 11 métodos custam o mesmo que 1. A regra AsaPy real (`<`, sem `n_min`, limiar 0,02) substitui o port e entra como comparador por replay.

## 2. Parâmetros por cenário

| Item | `fuel-route` | `air-engagement` | `radar-detection` |
|---|---|---|---|
| Saída principal | `fuel_consumed` (lb) | erro do 1º míssil (m) | distância da detecção (NM) |
| Saída secundária | — | tempo até o abate (s) | — |
| Entradas | H 10.000–35.000 ft; V 350–550 kt | H 15.000–40.000 ft; V 350–550 kt; seed do ASA | H 10.000–35.000 ft; V 350–550 kt; RCS 1–10 m² |
| Ruído próprio do ASA | não | sim | não |
| Precisão relativa | 2% | 5% | 2% |
| `n_max` | 300 | 145 | 160 |
| Referência MC | 0,1% a 99% (≈ 132.000) | 0,25% a 99% (≈ 80.000) | 0,1% a 99% (≈ 90.000) |
| Campanhas | 2.540 | 2.540 | 2.540 |
| Execuções no ASA | ≈ 894.000 | ≈ 448.000 | ≈ 496.000 |
| Simulação ASA | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] |

**Pareamento entre plataformas:** a campanha `c` usa as mesmas entradas no HaltSim e no ASA. As rodadas finais usam `master_seed = 20261030`, com índice de condição 0 a 2 no `fuel-route`, 10 no `air-engagement` e 20 no `radar-detection` ([decisão](../docs/decisions/2026-10-30-rodadas-finais.md)).

## 3. Eixos de comparação

| Eixo | Medida por par | Fonte |
|---|---|---|
| Exatidão | diferença de taxa HaltSim − ASA, com IC 95% de Newcombe | `asa/tools/pool_compare.py` |
| Economia | `n` médio de parada; redução contra o Fixed | `cost` do `evaluation.json` |
| Conclusão | S1, S2, exatidão e estado A5 lado a lado | `table.csv` |
| Preço da validação | seção 5 | manifestos |

**Regra de concordância (congelada em 30/10/2026):**
- concorda: o IC da diferença de exatidão fica todo dentro de ±2 pontos percentuais;
- discorda: o IC fica todo fora de ±2 pontos percentuais;
- inconclusivo: nos demais casos.

A margem de 2 pontos percentuais é a folga entre meta (0,95) e tolerância (0,93) do A5. O estado A5 é informativo. O C07 trocou de estado entre réplicas iguais (`outputs/teste-banco-10k-20261029/RESULTADO.md`).

## 4. Controle do experimento

1. Congelar cenário, entradas, seeds, `n_max` e referência antes de cada rodada no ASA.
2. A calibração usa só `outputs/asa-char-20261029/`. Ninguém olha as saídas das campanhas do ASA antes de congelar os modelos de 02 e 03.
3. No ASA, cada campanha executa `n_max` inteiro. Os critérios rodam depois, por replay.
4. Fazer a mesma análise de transferência para o tempo até o abate, como teste de robustez natural.
5. Nenhum caso isolado interrompe a rodada. `no_shot` é registrado e pulado; falha técnica é reexecutada no fim.

## 5. Tabela comparativa de tempo e recursos

Esta é a tabela que a dissertação precisa apresentar. Uma linha por cenário × plataforma × etapa (referência, campanhas, avaliação).

| Campo | HaltSim (notebook) | ASA |
|---|---|---|
| Execuções realizadas | contagem do manifesto | contagem do manifesto; conferir com [reservado: ASA] |
| Tempo de relógio | `/usr/bin/time -v` | início e fim de cada bloco |
| CPU | tempo de usuário + sistema | soma de `processing` nas transações ([reservado: ASA]) |
| Memória | pico de RSS | não coletado |
| Disco | `du` do diretório da rodada | soma de `storage` e `db` nas transações; `du` local |
| Custo | 0 AsaCoin | soma de `total` nas transações; saldo antes e depois |
| Concorrência | 1 processo (ou número de processos) | `chunk_size`, batches simultâneos |
| Vazão | execuções por segundo | execuções por segundo |
| Falhas | exceções, retentativas | estados `failed`, `error`, `timeout`; retomadas |
| Interrupções | reinícios da máquina | [reservado: ASA], kernel, token, janela de manutenção |
| Preparação | horas e linhas de código do modelo | horas de montagem; execuções de piloto e sondas |
| Revisões | commit, `uv.lock`, Python, NumPy | versões de asapy, [reservado: ASA] e serviço ASA |

**Regra:** registrar esses campos durante a rodada. Eles não se recuperam depois com a mesma qualidade.

### Máquina do HaltSim

Intel Core i7-8550U a 1,80 GHz, 4 núcleos e 8 threads, 15 GiB de RAM, Linux 7.0.0-38, Python 3.12.

O hardware do serviço ASA não é coletado e não entra na tabela. Só entra o que se mede diretamente.

### Valores já medidos

**HaltSim** (campanha principal, 20/10/2026, `outputs/campanha-principal-20261020-logs/execution-stderr.log`): 3 condições, 2.540 campanhas, 11 métodos, 1 processo. Tempo de relógio de 2 h 05 min 46 s, CPU de 7.522 s e pico de RSS de 150 MB.

**ASA**, custo por execução:

| Rodada | Execuções | Concorrência | CPU por execução | AsaCoin por execução |
|---|---|---|---|---|
| Combustível, campanha 1 | 300 | chunk 50, 1 batch | [reservado: ASA] | [reservado: ASA] |
| Engajamento, piloto | 14 | chunk 14, 1 batch | [reservado: ASA] | [reservado: ASA] |
| Radar, sonda | 8 | chunk 8, 1 batch | [reservado: ASA] | [reservado: ASA] |
| Engajamento, caracterização | 750 | chunk 100, 2 batches | [reservado: ASA] | [reservado: ASA] |
| Radar, caracterização | 750 | chunk 100, 2 batches | [reservado: ASA] | [reservado: ASA] |
| Engajamento, 1º chunk | 250 | chunk 250, 2 batches | [reservado: ASA] | [reservado: ASA] |
| Radar, 1º chunk | 250 | chunk 250, 2 batches | [reservado: ASA] | [reservado: ASA] |

**ASA**, vazão agregada:

| Configuração | Execuções por segundo | Observação |
|---|---|---|
| chunk 50, 1 batch | ≈ 9,6 | limitada pela espera fixa de 5 s de [reservado: ASA] |
| chunk 100, 2 batches | ≈ 11 | |
| chunk 250, 2 batches | ≈ 13 | a leitura dos registros falha |

A vazão quase não cresce com a concorrência, mas o custo cresce. Isso é medido em poucas rodadas e precisa de um teste próprio.

**Projeção:** cerca de 1,84 milhão de execuções no ASA, de 39 h a 53 h nas vazões acima, e de [reservado: ASA] AsaCoins conforme a concorrência. Os valores de 02 e 03 com chunk 50 ainda não foram medidos.
