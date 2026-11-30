# Contratos de evidência

Esta pasta guarda os 13 contratos de evidência congelados das rodadas da dissertação e as configurações dos pilotos. Os contratos são registros congelados, e a dissertação cita o SHA-256 deles (Tabela C.2). Por isso eles não são editados, e alguns textos deles citam documentos internos de trabalho que não fazem parte desta publicação.

## Contratos

Cada contrato é a configuração congelada de uma rodada: cenário, condições, valor de referência `r` de cada condição, métodos, sementes e requisitos. O contrato foi registrado no repositório antes do início da rodada.

| Pasta | Cenário | Contratos |
|---|---|---|
| `fuel-route/` | consumo de combustível na rota de 150 NM | `a3-campanha-principal-config.json` (campanha de 20/10/2026), `a3-rodada-final-config.json`, `a3-replica-1-config.json`, `a3-replica-2-config.json` |
| `air-engagement/` | engajamento BVR: erro do 1º míssil e tempo até o abate | `a3-rodada-final-config.json`, `a3-rodada-final-tempo-abate-config.json`, `a3-replica-1-config.json`, `a3-replica-1-tempo-abate-config.json`, `a3-replica-2-config.json`, `a3-replica-2-tempo-abate-config.json` |
| `radar-detection/` | detecção radar de solo | `a3-rodada-final-config.json`, `a3-replica-1-config.json`, `a3-replica-2-config.json` |

## Ligação com a dissertação e com os dados

- O manifesto de cada rodada grava o SHA-256 do contrato que ela usou (`config_sha256`).
- A Tabela C.2 da dissertação cobre as 12 rodadas finais e replicações. Para cada uma, ela dá os 12 primeiros caracteres desse SHA-256 e o *commit* em que o contrato foi registrado.
- O contrato da campanha de 20/10/2026 está na tag `a3-campanha-principal-congelado`. Essa campanha passou a exploratória.
- Os manifestos e os dados das rodadas estão no repositório de dados `haltsim-data`: <https://github.com/a-nunes/haltsim-data>, DOI [10.5281/zenodo.24667448](https://doi.org/10.5281/zenodo.24667448). A pasta `contratos/` desse repositório tem uma cópia de cada contrato, com o mesmo SHA-256.
- Os manifestos gravam os *commits* de antes da edição do histórico. O *commit* publicado de cada um está em [`HISTORICO-EDITADO.md`](../HISTORICO-EDITADO.md).

Para conferir um contrato, calcule o SHA-256 dele e compare com o `config_sha256` do manifesto e com a Tabela C.2:

```bash
sha256sum methodology/fuel-route/a3-rodada-final-config.json
```

## Pilotos

As configurações dos dois pilotos da condição nominal do consumo de combustível estão em `fuel-route/`:

- `piloto-nominal-config.json`: o piloto v1, de 08/10/2026;
- `piloto-nominal-config-v2.json`: o piloto v2, de 09/10/2026, com os mesmos planos do v1 e um novo valor de `d`.

Os dois pilotos são exploratórios (§12.3 da metodologia v0.3, que está no histórico do repositório).

## Termos

Os contratos foram congelados sob a metodologia v0.3, que tem as mesmas regras de decisão da v1.0 e está no histórico do repositório. Eles usam alguns termos antigos. O [glossário](glossario.md) dá o termo atual de cada um (§7). A descrição atual da metodologia é a [v1.0](../docs/metodologia-experimental-v1.0.md).
