# Registro das aplicações da metodologia

Esta pasta reúne as evidências curadas da aplicação da metodologia. A descrição atual é a [metodologia v1.0](../docs/metodologia-experimental-v1.0.md), a mesma do Cap. 4 da dissertação. Os registros desta pasta foram feitos sob a [v0.2](../docs/metodologia-experimental-v0.2.md) e a [v0.3](../docs/metodologia-experimental-v0.3.md) e não são editados: leia os termos antigos pela §3 do [glossário](glossario.md). Cada cenário tem seu próprio perfil, protocolo, resultados interpretados e checklist.

## Aplicações

| Pasta | Cenário | Estado |
|---|---|---|
| [`fuel-route/`](fuel-route/checklist.md) | Consumo de combustível em rota de 150 NM | A1–A5 da campanha principal concluídos. Rodada final executada nas 2 plataformas: [A3](fuel-route/a3-rodada-final.md), [A4](fuel-route/a4-rodada-final.md) e [A5](fuel-route/a5-rodada-final.md), com interpretação em revisão |
| [`air-engagement/`](air-engagement/a1-perfil-campanha.md) | Engajamento BVR 1×1: erro do 1º míssil e tempo até o abate | A1 e A2 concluídos. Rodada final executada nas 2 plataformas: [A3](air-engagement/a3-rodada-final.md), [A4](air-engagement/a4-rodada-final.md) e [A5](air-engagement/a5-rodada-final.md), com interpretação em revisão |
| [`radar-detection/`](radar-detection/a1-perfil-campanha.md) | Detecção radar de solo | A1 e A2 concluídos. Rodada final executada nas 2 plataformas: [A3](radar-detection/a3-rodada-final.md), [A4](radar-detection/a4-rodada-final.md) e [A5](radar-detection/a5-rodada-final.md), com interpretação em revisão |

A comparação entre plataformas e seu resultado estão em [`haltsim-asa-comparison.md`](haltsim-asa-comparison.md). O passo a passo está em [`rodadas-finais-execucao.md`](rodadas-finais-execucao.md).

## Evidências por cenário

A metodologia define cinco artefatos lógicos, A1–A5. A numeração não aumenta a cada rodada; piloto e campanha principal precisam de versões e IDs distintos.

| Artefato | Conteúdo | Nome previsto |
|---|---|---|
| A1 | Perfil da campanha | `a1-perfil-campanha.md` |
| A2 | Fichas dos métodos | `a2-candidatos.md` |
| A3 | Contrato de evidência | `a3-contrato-evidencia.md` |
| A4 | Registro de resultados, proveniência e síntese | `a4-resultados.md` |
| A5 | Declaração de adequação, por candidato elegível e condição | `a5-adequacao.md` |

As rodadas finais usam os nomes `a3-rodada-final.md`, `a4-rodada-final.md` e `a5-rodada-final.md`. Arquivos são criados conforme a etapa avança, não como evidências vazias. Um Markdown A4 referencia os dados e o manifesto; não os substitui. Reprodução independente e aplicação externa são evidências complementares, com registros próprios quando realizadas, sem inventar A6 ou alterar a metodologia.

## Como manter o checklist

1. Registrar a decisão ou evidência no artefato correspondente.
2. Marcar somente o item efetivamente concluído e acrescentar data, referência e limite da evidência ao histórico do checklist.
3. Manter pendências, bloqueios e desvios explícitos. Alterações que invalidem um item exigem reabri-lo, sem apagar seu histórico.
4. Não substituir A3 congelado, brutos ou conclusões históricas: revisões posteriores recebem nova versão ou rodada.
5. Não marcar uma etapa inteira quando apenas um trecho estiver completo.

Dados brutos, CSVs, figuras, logs, snapshots e pacotes gerados permanecem em `outputs/`, fora do Git. Nesta pasta ficam os registros curados, links, IDs, comandos reais e identificadores de integridade necessários para rastreá-los. Um caminho local em `outputs/` não basta para demonstrar reprodução: o pacote deve ser preservado e disponibilizado ao reprodutor de forma explícita.

## Reutilização em outros cenários

Para iniciar o cenário seguinte, criar sua pasta e usar a mesma sequência de A1–A5 e critérios de conclusão do checklist. Redefinir perfil, distribuição, referência, parâmetros e elegibilidade; não copiar resultados nem presumir transferência.

Distinguir sempre:

- aplicação controlada concluída;
- pacote preparado e repetibilidade demonstrada;
- reprodução independente demonstrada;
- aplicação externa avaliada.

O registro do consumo de combustível é o exemplo documentado (o exemplo-guia do Cap. 4 da dissertação). Executar um segundo cenário avaliará a reutilização do processo; não provará validade universal.
