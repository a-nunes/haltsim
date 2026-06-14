# Sandbox Aero — SIGE 2026

Sandbox experimental mínimo para avaliar critérios de parada em simulações estocásticas com sabor aeroespacial, no contexto do Artigo SIGE 2026 e da Fase 1 do mestrado.

## Propósito

Este projeto é uma bancada experimental intermediária para estudar, de forma local e reprodutível:

- amostragem por campanha com LHS e Monte Carlo;
- execução em batches;
- critérios de parada por orçamento fixo, naive FWCI, confirmed FWCI e heurística inspirada na AsaPy;
- geração de CSVs, histórico de convergência, resumo comparativo e insumos para tabelas/figuras do artigo.

## Escopo da v1

A v1 **não** integra ASA nem AsaPy real. Ela implementa um cenário autoral e simplificado de rota econômica estocástica, suficiente para comparar critérios de parada e apoiar a narrativa metodológica do SIGE.

Documentos centrais:

- `.compozy/specs/prd-sandbox-minimo.md`
- `.compozy/specs/sige-2026-sandbox-especificacao.md`
- `.compozy/handoff/pontos-em-aberto-sandbox.md`

Referências metodológicas:

- `.compozy/reference/referencias-criterios-parada-sandbox.md`
- `.compozy/reference/referencias-modelo-consumo.md`
- `.compozy/reference/context.md`

## Organização

- `.compozy/` — specs, handoffs, referências, ADRs, experimentos e tarefas do Compozy.
- `sandbox/` — código do sandbox e outputs locais.
- `sandbox/outputs/` — resultados gerados localmente; não versionar.

## Compozy e Skeeper

O Compozy foi inicializado para instalar skills e agentes no projeto.

O Skeeper rastreia documentação operacional em `.compozy/` usando o sidecar privado:

```text
git@github.com:a-nunes/sandbox-aero-specs.git
```

Fluxo esperado:

```bash
skeeper status
skeeper sync
```

Não fazer commit/push sem decisão explícita.
