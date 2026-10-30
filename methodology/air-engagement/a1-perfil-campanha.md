# A1 — Perfil da campanha: engajamento ar-ar 1×1

Cenário 02. Status: aprovado pelo autor em 30/10/2026, junto com o Gate 3. Os itens marcados como decididos vêm de [`2026-10-30-replica-haltsim-asa.md`](../../docs/decisions/2026-10-30-replica-haltsim-asa.md). Comparação entre plataformas: [`haltsim-asa-comparison.md`](../haltsim-asa-comparison.md).

## Perfil

| Item | Valor | Estado |
|---|---|---|
| Pergunta | média do erro do 1º míssil | decidido |
| Saída secundária | tempo até o abate, como cauda pesada natural | decidido |
| Cenário ASA | `asa/engagement_duck.json`, simulação [reservado: ASA] | feito |
| Situação | 1 F-16C azul em CAP com AIM-120 contra 1 alvo vermelho em voo reto | feito |
| Entradas | altitude do alvo 15.000–40.000 ft; velocidade 350–550 kt; seed do ASA | decidido |
| Amostragem | MC uniforme | decidido |
| Precisão relativa | 5% | decidido |
| `n_max` | 145 | decidido |
| Referência | MC, 0,25% a 99%, cerca de 80.000 execuções | decidido |
| Campanhas | 2.540 | decidido |
| Condições | nominal; tempo até o abate como robustez natural | decidido |

## Caracterização no ASA

Fonte: `outputs/asa-char-20261029/manifest.md` (1.000 execuções).

| Saída | Média | CV | Assimetria | Curtose | Faixa |
|---|---|---|---|---|---|
| Erro do 1º míssil (m) | 18,45 | 0,210 | −0,15 | −1,00 | 9,4 a 25,0 |
| Tempo até o abate (s) | 233,0 | 0,275 | 5,47 | 41,7 | 184,8 a 839,9 |

- 900 execuções tiveram 1 disparo, 85 tiveram 2 e 15 tiveram 3.
- O alvo foi abatido em 995 de 1.000.
- O erro do 1º míssil tem correlação de −0,16 com a altitude e de −0,07 com a velocidade. Ele é dominado pelo ruído do ASA.
- O abate depende de um sorteio: na rodada piloto, um míssil com erro de 10,9 m não abateu.

## Lacunas

- Decidido: alvo não abatido recebe o tempo do fim da simulação, sem excluir a execução ([decisão](../../docs/decisions/2026-10-30-rodadas-finais.md)). Isso ocorreu em 5 de 1.000 execuções.
- Decidido: execução sem disparo recebe a marca `no_shot`, conta no custo e fica fora da sequência do erro do 1º míssil. Ela não interrompe a rodada ([decisão](../../docs/decisions/2026-10-30-rodadas-finais.md)). Isso não ocorreu em 1.000 execuções.
- Resolvido: o modelo do HaltSim foi calibrado só com a caracterização. A forma está no [A3](a3-rodada-final.md).
