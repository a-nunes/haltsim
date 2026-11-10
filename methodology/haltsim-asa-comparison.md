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
| Referência MC | 0,1% a 99% (148.632, fixada pela preliminar de 10.000) | 0,25% a 99% (77.057, com 2 extensões) | 0,1% a 99% (91.043, fixada pela preliminar de 10.000) |
| Campanhas | 2.540 | 2.540 | 2.540 |
| Execuções no ASA | 920.632 | 455.357 | 507.443 |
| Simulação ASA | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] |

**Pareamento entre plataformas:** a campanha `c` usa as mesmas entradas no HaltSim e no ASA. As rodadas finais usam `master_seed = 20261030`, com índice de condição 0 a 2 no `fuel-route`, 10 no `air-engagement` e 20 no `radar-detection` ([decisão](../docs/decisions/2026-10-30-rodadas-finais.md)).

## 3. Eixos de comparação

| Eixo | Medida por par | Fonte |
|---|---|---|
| Exatidão | diferença de taxa HaltSim − ASA, com IC 95% de Newcombe para dados pareados | `asa/tools/pool_compare.py` |
| Economia | `n` médio de parada; redução contra o Fixed | `cost` do `evaluation.json` |
| Conclusão | S1, S2, exatidão e estado A5 lado a lado | `table.csv` |
| Preço da validação | seção 5 | manifestos |

**Regra de concordância (congelada em 30/10/2026):**
- concorda: o IC da diferença de exatidão fica todo dentro de ±2 pontos percentuais;
- discorda: o IC fica todo fora de ±2 pontos percentuais;
- inconclusivo: nos demais casos.

**Forma do intervalo:** pareada (Newcombe, 1998b, método 10), porque a campanha `c` usa as mesmas entradas nas 2 plataformas. **Correção de 06/11/2026:** até essa data, o `pool_compare.py` calculava a forma para amostras independentes, contra o desenho pareado declarado acima. Os CSV dessa forma ficam como `comparison*-forma-independente.csv` ([decisão](../docs/decisions/2026-11-06-correcao-newcombe-pareado.md)).

A margem de 2 pontos percentuais é a folga entre meta (0,95) e tolerância (0,93) do A5. O estado A5 é informativo. O C07 trocou de estado entre réplicas iguais (`outputs/teste-banco-10k-20261029/RESULTADO.md`).

## 4. Controle do experimento

1. Congelar cenário, entradas, seeds, `n_max` e referência antes de cada rodada no ASA.
2. A calibração usa só `outputs/asa-char-20261029/`. Ninguém olha as saídas das campanhas do ASA antes de congelar os modelos de 02 e 03.
3. No ASA, cada campanha executa `n_max` inteiro. Os critérios rodam depois, por replay.
4. Fazer a mesma análise de transferência para o tempo até o abate, como teste de robustez natural.
5. Nenhum caso isolado interrompe a rodada. `no_shot`, `no_detonation` e `no_detection` são registrados e pulados; falha técnica é reexecutada no fim. A perda de mensagens do gravador conta como falha técnica.

## 5. Tabela comparativa de tempo e recursos

Esta é a tabela que a dissertação precisa apresentar. Uma linha por cenário × plataforma × etapa (referência, campanhas, avaliação).

| Campo | HaltSim (notebook) | ASA |
|---|---|---|
| Execuções realizadas | contagem do manifesto | contagem do manifesto; conferir com [reservado: ASA] |
| Tempo de relógio | `/usr/bin/time -v` | início e fim de cada bloco |
| CPU | tempo de usuário + sistema | soma de `processing` nas transações ([reservado: ASA]) |
| Memória | pico de RSS | não exposta pelo serviço |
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

### Vazão medida antes das rodadas

Vazão e custo do executor no ASA (30/10/2026, `outputs/asa-throughput-20261030/`), com 11.800 execuções e nenhuma falha técnica:

| Cenário | Chunk × batches | Execuções por segundo | CPU por execução | AsaCoin por execução |
|---|---|---|---|---|
| `fuel-route` | 50 × 4 | 15,82 | [reservado: ASA] | [reservado: ASA] |
| `fuel-route` | 25 × 8 | 17,85 | [reservado: ASA] | [reservado: ASA] |
| `air-engagement` | 50 × 4 | 15,54 | [reservado: ASA] | [reservado: ASA] |
| `air-engagement` | 25 × 8 | 15,46 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 50 × 1 | 4,56 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 50 × 2 | 8,16 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 25 × 4 | 10,15 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 50 × 4 | 11,96 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 100 × 1 | 4,53 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 100 × 2 | 7,84 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 25 × 8 | 13,10 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 100 × 4 | 12,57 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 50 × 8 | 13,04 | [reservado: ASA] | [reservado: ASA] |
| `radar-detection` | 25 × 16 | 13,58 | [reservado: ASA] | [reservado: ASA] |

Cada batch rende cerca de 4,5 execuções/s no radar, com qualquer chunk. O teto do serviço é de cerca de 13/s nesse cenário. Acima do teto, só o custo cresce. Cada célula durou de 40 s a 130 s, e a carga de outros usuários não é conhecida.

### Valores medidos nas rodadas finais

Cada valor vem de medição direta, exceto os marcados como estimados (separação do consumo por condição, abaixo). O que não foi coletado aparece como lacuna ([rodadas finais](../docs/decisions/2026-10-30-rodadas-finais.md), item 7).

Fontes: `time-*.txt`, `campaign.log` e `disk.txt` do HaltSim; `*-events.jsonl`, `*-summary.json` e `*-costs.json` do ASA; `manifest-asa.md` de cada cenário; `rodada-final-20261030-haltsim-recursos.md`.

**HaltSim (notebook, 0 AsaCoin, nenhuma falha):**

| Saída | Etapa | Chamadas do modelo | Tempo de relógio | CPU (s) | Pico de RSS | Disco | Vazão |
|---|---|---:|---:|---:|---:|---:|---:|
| Consumo | Referência, 3 condições | 838.057 | 3 min 19 s | 190,7 | 862 MiB | 160 MB | 4.217/s |
| Consumo | Campanhas, nominal | 6.297.489 | 46 min 14 s | 2.747,0 (estimada) | lacuna | 4,2 GB | 2.270/s |
| Consumo | Campanhas, 3 condições | 28.233.295 | 2 h 51 min 12 s | 10.160,6 | 180 MiB | 20 GB | 2.749/s |
| Consumo | Avaliação, 3 condições | — | 4 s | 5,2 | 198 MiB | — | — |
| Erro do 1º míssil | Referência | 56.472 | 11 s | 9,9 | 202 MiB | 4,9 MB | 5.020/s |
| Erro do 1º míssil | Campanhas | 2.077.364 | 6 min 53 s | 403,4 | 172 MiB | 1,4 GB | 5.031/s |
| Erro do 1º míssil | Avaliação | — | 5 s | 6,0 | 173 MiB | — | — |
| Tempo até o abate | Referência | 93.702 | 18 s | 16,3 | 235 MiB | 8,0 MB | 5.297/s |
| Tempo até o abate | Campanhas | 2.510.756 | 9 min 44 s | 568,4 | 171 MiB | 1,5 GB | 4.303/s |
| Tempo até o abate | Avaliação | — | 4 s | 5,4 | 173 MiB | — | — |
| Distância da detecção | Referência | 101.826 | 10 s | 10,1 | 220 MiB | 7,9 MB | 9.954/s |
| Distância da detecção | Campanhas | 3.479.487 | 14 min 08 s | 807,6 | 170 MiB | 1,4 GB | 4.105/s |
| Distância da detecção | Avaliação | — | 5 s | 5,9 | 173 MiB | — | — |

Cada critério roda o modelo nas próprias amostras. Por isso, as chamadas somam os 11 critérios. As amostras distintas por condição são 2.540 × `n_max`.

**Separação do consumo por condição (estimativas registradas em 09/11/2026):**

No consumo, a referência, as campanhas e a avaliação rodaram as 3 condições em sequência, cada etapa num só processo. Só os totais das etapas foram medidos. A separação abaixo é estimada:

- **Referência:** o tempo de cada condição é a diferença entre os `completed_at` das suas etapas em `reference/<condição>/<etapa>/manifest.json`. O início é o fim do processo (`time-reference.txt`) menos o tempo de relógio. Sobram 0,7 s de encerramento.
- **Campanhas, relógio:** medido por condição no `campaign.log`.
- **Campanhas, CPU:** medida só para as 3 condições juntas (10.160,6 s). O processo usou CPU em 98,9% do relógio. A CPU de cada condição é estimada pela fração do relógio das campanhas que ela ocupou.
- **Avaliação (4 s):** cobre as 3 condições e não é separada.

| Condição | Referência | Campanhas | Referência + campanhas | Fração do relógio das campanhas | CPU das campanhas (s), estimada |
|---|---:|---:|---:|---:|---:|
| Nominal | 40 s | 46 min 14 s | 46 min 53 s | 27,0% | 2.747,0 |
| Cauda pesada | 1 min 54 s | 1 h 43 min 31 s | 1 h 45 min 25 s | 60,5% | 6.151,2 |
| Dependência | 44 s | 21 min 15 s | 21 min 59 s | 12,4% | 1.262,4 |

**ASA:**

| Cenário | Etapa | Execuções | Tempo de relógio | CPU (s) | `storage` | `db` | AsaCoins | Chunk × batches | Vazão | Falhas técnicas |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| Consumo | Referência | 158.632 | 2 h 36 min 00 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 25 × 8 | 16,9/s | 0 |
| Consumo | Campanhas | 762.000 | 21 h 08 min 48 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 25 × 8; 24 unidades em 50 × 8 | 10,0/s | 0 |
| Engajamento | Referência | 87.057 | 1 h 30 min 29 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 50 × 4; extensões 50 × 2 | 16,0/s | 7 perdas |
| Engajamento | Campanhas | 368.300 | 5 h 33 min 55 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 50 × 4 | 18,4/s | 922 perdas; 1 `timeout` sem perda |
| Engajamento | Reexecução | 930 | 3 min 11 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 50 × 2 | 4,9/s | 0 |
| Radar | Referência | 101.043 | 2 h 19 min 24 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 25 × 8 e 50 × 4 | 12,1/s | 2 `timeout` |
| Radar | Campanhas | 406.400 | 7 h 23 min 41 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 50 × 4 | 15,3/s | 10 `timeout` |
| Radar | Reexecução | 12 | 7 s | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | [reservado: ASA] | 20 × 1 | 1,6/s | 0 |

- As unidades de `storage` e `db` são as do serviço. O serviço não as declara.
- Uma perda é uma execução com a assinatura do gravador (item 14). As 930 reexecuções são 922 + 7 + 1.
- No radar, as cobranças da referência final e das campanhas coincidem com o saldo antes e depois da etapa: [reservado: ASA] AsaCoins. Elas foram lidas em 03/11/2026, com o `round_costs.py` que lê o histórico em pedaços.

**Avaliação do ASA por replay (notebook, 0 AsaCoin):**

| Saída | Tempo de relógio | CPU (s) | Pico de RSS |
|---|---:|---:|---:|
| Consumo | 8 min 02 s | 482,5 | 369 MiB |
| Erro do 1º míssil | 1 min 23 s | 83,3 | 273 MiB |
| Tempo até o abate | 1 min 58 s | 118,0 | 281 MiB |
| Distância da detecção | 3 min 36 s | 216,1 | 284 MiB |

O replay do consumo rodou sozinho. Os outros 3 rodaram juntos, em 3 processos.

**Preço da validação por cenário:**

| Cenário | HaltSim: tempo | HaltSim: AsaCoins | ASA: tempo | ASA: AsaCoins | Razão de tempo ASA/HaltSim |
|---|---:|---:|---:|---:|---:|
| Consumo, nominal | 46 min 57 s | 0 | 23,88 h | [reservado: ASA] | 31 |
| Engajamento, 2 saídas | 17 min 15 s | 0 | 7,04 h | [reservado: ASA] | 24 |
| Radar | 14 min 23 s | 0 | 9,78 h | [reservado: ASA] | 41 |
| **Total** | **1 h 18 min 35 s** | **0** | **40,70 h** | **[reservado: ASA]** | **31** |

- O tempo soma referência, campanhas e avaliação. No ASA, ele exclui as pausas entre etapas.
- No consumo, o HaltSim conta só a condição nominal: a referência e as campanhas dessa condição, pela separação acima, mais a avaliação, de 4 s, que cobre as 3 condições.
- O ASA executa `n_max` inteiro em cada campanha. O HaltSim para cada critério no próprio `n`.
- **Conferência do custo:** a soma das etapas até o fim das campanhas do radar dá [reservado: ASA] AsaCoins. O saldo caiu [reservado: ASA] AsaCoins, de [reservado: ASA] para [reservado: ASA]. A diferença de [reservado: ASA] AsaCoins não tem etapa atribuída. Os 200 controles da reexecução são candidatos. A reexecução dos 12 `timeout` do radar veio depois e custou [reservado: ASA] AsaCoin.

**Demais campos:**

- **Concorrência no HaltSim:** 1 processo nas referências. Nas campanhas, 2 processos simultâneos. A máquina não estava dedicada: carga média de 12,31 em 8 threads, às 15:04 de 30/10/2026. Os tempos têm esse viés.
- **Interrupções no ASA:** consumo com 3 paradas planejadas e 2 tentativas revertidas; radar com 2 inícios de processo na preliminar; engajamento sem parada. A sessão do navegador expirou em 30/10/2026, e o executor não parou.
- **Vazão no ASA:** no consumo, a vazão caiu de 17/s para 8/s; a causa não foi confirmada, e o filtro de tipo já estava ativo quando a vazão era de 15,8/s. A leitura sem filtro manteve de 15/s a 18/s nos outros 2 cenários.
- **Preparação no HaltSim:** 250 linhas de código no engajamento, 133 no radar e 156 na calibração. O modelo de 01 já existia.
- **Preparação no ASA:** 3 pilotos de 8 a 16 execuções, sondas, 2.000 execuções de caracterização ([reservado: ASA] AsaCoins) e 11.800 execuções de vazão.
- **Revisões no HaltSim:** rodadas em `691383b`; `uv.lock` `c38abbb000d6…`; Python 3.12.3; NumPy 2.4.6.
- **Revisões no ASA:** asapy 0.1.8; [reservado: ASA]. Executores [reservado: ASA] (`1ac1418`) e [reservado: ASA] (`fe2355a`).

**Lacunas:**

1. As horas de preparação não foram medidas, nas 2 plataformas.
2. A memória no ASA não entra na tabela: o serviço não expõe esse dado ao usuário (avaliação do autor, 03/11/2026).
3. No consumo, CPU e RSS do HaltSim foram medidos só para as 3 condições juntas. A CPU por condição é estimada (separação acima); o RSS por condição não tem estimativa.

## 6. Resultado da comparação

**Status:** as tabelas vêm de `comparison*.csv` (forma pareada desde 06/11/2026), `summary.json` e `report.json`. A leitura é rascunho do Claude e aguarda a revisão do autor ([decisão de 21/10/2026](../docs/decisions/2026-10-21-autoria-da-interpretacao.md)). Detalhe por critério: `a4-rodada-final.md` e `a5-rodada-final.md` de cada cenário.

### Exatidão e estado A5

| Saída | Concorda | Discorda | Inconclusivo | Critérios que discordam | Critérios inconclusivos | A5 igual | Seleção HaltSim | Seleção ASA |
|---|---:|---:|---:|---|---|---:|---|---|
| Consumo | 8 | 2 | 1 | AsaPy, C04 | C07 | 8 de 9 | C07 | C03, C06 |
| Erro do 1º míssil | 8 | 0 | 3 | nenhum | AsaPy, C06, C07 | 6 de 9 | C08 | C06 |
| Tempo até o abate | 0 | 0 | 11 | nenhum | todos os 11 | 9 de 9 | nenhuma | nenhuma |
| Distância da detecção | 11 | 0 | 0 | nenhum | nenhum | 9 de 9 | C06 | C06 |
| **Total** | **27** | **2** | **15** | | | **32 de 36** | | |

### Forma da resposta

| Saída | `r` HaltSim | `r` ASA | CV HaltSim | CV ASA | `n0` HaltSim | `n0` ASA | Razão de custo do C03 (HaltSim/ASA) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Consumo | 1.115,0802 | 584,7299 | 0,158 | 0,147 | 240 | 207 | 1,17 |
| Erro do 1º míssil | 18,4242 | 18,4953 | 0,209 | 0,209 | 68 | 68 | 1,01 |
| Tempo até o abate | 233,0948 | 232,6050 | 0,281 | 0,269 | 122 | 112 | 1,09 |
| Distância da detecção | 158,5032 | 158,4766 | 0,117 | 0,116 | 131 | 130 | 1,01 |

O CV é o desvio padrão dividido pela média. O `n0` é o tamanho do procedimento ideal do VAMP1RE.

### VAMP1RE

| Saída | 1º lugar HaltSim | 1º lugar ASA | Spearman das posições | KS p de Δ, HaltSim | KS p de Δ, ASA |
|---|---|---|---:|---:|---:|
| Consumo | C01 | C01 | 0,955 | 0,192 | 0,919 |
| Erro do 1º míssil | C03 | C06 | 0,945 | 0,318 | 0,365 |
| Tempo até o abate | Fixed | Fixed | 0,973 | 0,855 | 0,175 |
| Distância da detecção | Naive | C01 | 0,964 | 0,052 | 0,018 |

O VAMP1RE é informativo ([decisão](../docs/decisions/2026-10-30-vamp1re-contraponto.md)). No radar do ASA, o KS rejeita a uniformidade de Δ a 5%. Tabelas: `outputs/vamp1re-rodada-final-20261030/`.

### Resposta à questão

A conclusão do HaltSim prevê a do ASA em parte, a um custo muito menor.

1. **Radar:** prevê. Exatidão, estados A5 e seleção coincidem.
2. **Erro do 1º míssil:** prevê a exatidão em 8 de 11 critérios. O estado A5 difere em 3 critérios, e a seleção muda de C08 para C06. O C08 é adequado nas 2 plataformas.
3. **Consumo:** prevê a exatidão em 8 de 11 critérios. C04 e AsaPy discordam, com o ASA mais exato, mas nenhum dos dois serve nas 2 plataformas. A seleção do HaltSim falha: o C07 tem exatidão de 92,64% no ASA, abaixo da tolerância. Este modelo não tem calibração, e o CV difere.
4. **Tempo até o abate:** o A5 coincide, porque nenhum candidato é adequado. A exatidão não fica comprovada: o HaltSim fica de 1,5 a 2,7 pontos percentuais abaixo do ASA, em todos os critérios.
5. **Economia:** o custo por critério acompanha o CV. A razão de custo fica perto de 1,01 quando o CV coincide e chega a 1,17 no consumo, onde o CV difere.
6. **Preço:** o ASA levou cerca de 30 vezes o tempo do HaltSim e cerca de [reservado: ASA] AsaCoins.

### Limites

1. Três cenários num simulador são demonstração, não garantia de transferência.
2. A calibração de 02 e 03 usou 2.000 execuções do ASA. A afirmação é: um piloto pequeno mais o HaltSim preveem a validação completa.
3. Inconclusivo não é concordância. Dos 15 pares inconclusivos, 11 são do tempo até o abate.
4. Os 2 pares que discordam são do consumo, a saída sem calibração.
5. O custo no ASA é `virtual`, por replay. No HaltSim, é `realized`.
6. O C07 trocou de estado entre réplicas iguais antes destas rodadas. A diferença dele aqui não sustenta uma conclusão isolada.
7. No consumo, a assinatura da perda do gravador não foi verificada, porque a leitura usou filtro de tipo.
