# A1 — Perfil da campanha: detecção por radar de solo (rascunho)

Cenário 03. Status: rascunho de 30/10/2026. Os itens marcados como decididos vêm de [`2026-10-30-replica-haltsim-asa.md`](../../docs/decisions/2026-10-30-replica-haltsim-asa.md). Comparação entre plataformas: [`haltsim-asa-comparison.md`](../haltsim-asa-comparison.md).

## Perfil

| Item | Valor | Estado |
|---|---|---|
| Pergunta | média da distância da 1ª detecção do alvo pelo `Red_ADR` | decidido |
| Cenário ASA | `asa/radar_detection.json`, simulação [reservado: ASA] | feito |
| Situação | 1 F-16C voa reto na direção de um radar de solo que está a 220 NM | feito |
| Entradas | altitude 10.000–35.000 ft; velocidade 350–550 kt; RCS 1–10 m² | provisório |
| Amostragem | MC uniforme | decidido |
| Precisão relativa | 2% | decidido |
| `n_max` | 160 | decidido |
| Referência | MC, 0,1% a 99%, cerca de 90.000 execuções | decidido |
| Campanhas | 2.540 | decidido |
| Condições | nominal | decidido |

## Caracterização no ASA

Fonte: `outputs/asa-char-20261029/manifest.md` (1.000 execuções).

| Saída | Média | CV | Assimetria | Curtose | Faixa |
|---|---|---|---|---|---|
| Distância da detecção (NM) | 158,5 | 0,116 | −0,54 | −0,44 | 106,1 a 192,1 |

- Todas as execuções detectaram o alvo.
- A distância depende do RCS (correlação 0,92) e da altitude (0,35). A velocidade quase não importa (−0,03).
- A seed não muda a detecção. O cenário é determinístico.
- A mensagem `AsaNewAirTrackEventMsg` do `Red_ADR` traz `track_data.range`, em metros.

## Decisão de configuração

[reservado: ASA] e escala de 500 NM. Com [reservado: ASA], valor dos demos, o radar detecta o alvo assim que ele entra na escala, qualquer que seja a potência ou o RCS (`outputs/asa-probes-20261029/manifest.md`).

## Lacunas

- LACUNA: os intervalos de entrada foram escolhidos para a caracterização. Falta aprovação em A3.
- LACUNA: a unidade de [reservado: ASA] não está confirmada. O catálogo diz dB.
- LACUNA: forma exata do modelo no HaltSim. Ele usa a equação do radar e o horizonte radar, com constantes calibradas só na caracterização.
