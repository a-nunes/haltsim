# Síntese — Cenário 01: combustível sintético

- **Data:** 14/10/2026.
- **Base:** piloto nominal v2 (`outputs/pilot-nominal-400-v2-20261009-restart/`) e revisão de fidelidade contra os artigos em `.pdf/`.
- **Status:** leitura de desenvolvimento. Não é a campanha principal nem o A5 final.

## 1. Resposta curta

Três critérios funcionam bem neste cenário: **C03 (Chow–Robbins), C06 (Hu duplamente sequencial) e C08 (variância por grupos)**.

- Eles param com cerca de 241 execuções, contra 300 do orçamento fixo. A economia é de cerca de 20%.
- A média final fica a até 2% da referência em 94% das campanhas.
- O intervalo final contém a referência em 94% das campanhas.
- Os 8 critérios implementados seguem a regra dos artigos originais. Não encontramos erro de implementação.

O AsaPy-inspired é barato (54 execuções), mas para cedo demais. Em 1 de cada 3 campanhas, o erro passa de 2%.

## 2. A pergunta

> Se eu parar a campanha com o critério X, quantas execuções eu gasto, e quão boa fica a estimativa da média de consumo?

Uma **campanha** é uma sequência de execuções do modelo sintético com entradas aleatórias (altitude, velocidade, vento, ruído). O **critério de parada** decide quando a campanha já tem execuções suficientes.

## 3. Como testamos

1. Calculamos uma **referência**: a média "verdadeira" do consumo, estimada com 165.676 execuções. Valor: `r = 1114,61`.
2. Rodamos **400 campanhas** com cada um dos 12 critérios. Cada campanha tem no máximo 300 execuções.
3. Todos os critérios receberam a mesma sequência de execuções em cada campanha. Assim, a diferença entre eles vem só da regra de parada.
4. Medimos em cada campanha o custo (execuções gastas) e a qualidade do resultado (régua da seção 4).

Parâmetros principais: lote de 5 execuções, mínimo de 50 antes de parar, nível nominal de 95%, semi-largura alvo `d = 22,29` (2% de `r`).

## 4. A régua de qualidade

A régua foi fixada **antes** de rodar. Isso impede ajustar a régua depois de ver o resultado.

| Requisito | Pergunta | Meta |
|---|---|---|
| S1 — Conclusão | O critério parou sozinho antes de 300? | ≥ 90% das campanhas |
| S2 — Precisão | O intervalo final tem semi-largura ≤ 2% de `r`? | ≥ 90% |
| S3 — Exatidão | A média final está a até 2% de `r`? | ≥ 90% |
| S4 — Contenção | O intervalo final contém `r`? | ≥ 93% |

Com 400 campanhas, cada taxa tem incerteza. O **intervalo de Wilson** é uma faixa de 95% para a taxa verdadeira. Ele define três resultados:

- **Atende (A):** a faixa inteira está acima da meta.
- **Falha (F):** a faixa inteira está abaixo da meta.
- **Inconclusivo (I):** a faixa cruza a meta. Com 400 campanhas não dá para decidir.

Para S4, isso quer dizer: 383 ou mais campanhas atende; 361 ou menos falha; entre 362 e 382 é inconclusivo.

## 5. As implementações conferem com os artigos

Cada implementação foi comparada com a equação do artigo original. "Recorte aprovado" é uma escolha de aplicação já registrada em `docs/decisions/` (por exemplo, piloto de 50 ou teto de 300).

| Critério | Artigo | Veredito |
|---|---|---|
| C01 Magnitude relativa | Flegal & Gong (2015), regra T₂ | Fiel, com recorte aprovado |
| C02 STS relativo | Dong & Glynn (2019), seção 2.2 | Fiel, com recorte aprovado |
| C03 Chow–Robbins | Mukhopadhyay & Zhang (2020), eq. 3.3 | Fiel, com recorte aprovado |
| C04 Steland–Chang | Steland & Chang (2021), eqs. 2.4–2.5 | Fiel, com recorte aprovado |
| C05 Hu multiestágio | Hu (2021), eqs. 4–7 | Fiel, com recorte aprovado |
| C06 Hu duplamente sequencial | Hu (2022), eqs. 3.3–3.4 | Fiel |
| C07 Contraste por grupos | Mukhopadhyay & Zhang (2020a), eq. 4.4 | Fiel, com recorte aprovado |
| C08 Variância por grupos | Mukhopadhyay & Zhang (2020b), eq. 3.13 | Fiel, com recorte aprovado |
| Naive, Confirmed, AsaPy-inspired | Decisão `2026-10-07-online-confirmed-asapy.md` | Conforme a decisão |

### Por que C03 e C06 deram números idênticos

C03 e C06 param no mesmo `n` nas 400 campanhas. Isso é esperado. Não é erro.

- C06 coleta em grupos de 5 até chegar a cerca de metade do tamanho necessário (≈ 119 execuções). Depois coleta uma por vez.
- A partir desse ponto, C06 testa a mesma condição que C03: `n ≥ (z/d)² · s²`.
- C03 tem um termo extra `1/n`, mas ele é desprezível aqui.
- O próprio artigo de Hu (2022, Tabela 1) mostra o mesmo efeito. A vantagem de C06 é fazer **menos rodadas de coleta**, não usar menos execuções.

**Consequência:** C03 e C06 são, na prática, um só resultado neste cenário. Não os conte como duas confirmações independentes.

## 6. Resultados

Números do piloto v2, 400 campanhas por critério.

| Critério | Custo médio | Parou sozinho | Precisão (S2) | Exatidão (S3) | Contém `r` (S4) | Leitura |
|---|---:|---:|---:|---:|---:|---|
| C03 Chow–Robbins | 241 | 400 A | 400 A | 376 A | 376 I | Bom |
| C06 Hu duplamente seq. | 241 | 400 A | 400 A | 376 A | 376 I | Bom (= C03) |
| C08 Variância por grupos | 243 | 398 A | 398 A | 377 A | 375 I | Bom |
| C05 Hu multiestágio | 244 | 388 A | 388 A | 374 A | 367 I | Bom, um pouco abaixo |
| Confirmed (baseline) | 251 | 399 A | 365 I | 380 A | 380 I | Razoável |
| C04 Steland–Chang | 217* | 352 I | 352 I | 356 I | 327 F | Sofre com o teto |
| C07 Contraste por grupos | 232 | 371 I | 371 I | 372 A | 344 F | Sofre com o teto |
| Naive (baseline) | 246 | 400 A | 284 F | 380 A | 379 I | Régua desalinhada |
| C01 Magnitude relativa | 243 | 400 A | 270 F | 378 A | 378 I | Régua desalinhada |
| C02 STS relativo | 292 | 85 F | 41 F | 395 A | 83 F | Inadequado aqui |
| AsaPy-inspired | 54 | 400 A | 0 F | 271 F | 376 I | Para cedo demais |
| Fixed (300 sempre) | 300 | — | 0 F | 395 A | 0 F | Referência de custo |

\* O custo de C04 inclui 48 campanhas abandonadas com 53 execuções. Entre as 352 que concluíram, o custo médio é cerca de 239.

## 7. O que cada resultado quer dizer

**C03, C06, C08 — bons.** Param sozinhos em quase todas as campanhas, sempre com a precisão pedida. O erro e a contenção ficam em 94%. O S4 é inconclusivo só porque 94% está perto demais da meta de 93%.

**C05 — bom, um pouco abaixo.** O último estágio coleta tudo de uma vez, com uma margem extra. Em 12 campanhas, a margem passou de 300 e a campanha bateu no teto.

**C04 e C07 — sofrem com o teto de 300.** O tamanho necessário (≈ 237) fica perto do teto.

- C04 estima o tamanho final cedo, com só 50 execuções. Em 12% das campanhas, a estimativa passou de 300 e o estágio final foi recusado.
- C07 estima a variância com poucos graus de liberdade. Em 7% das campanhas, ele não chegou à parada antes de 300.
- As duas falhas são previstas pela teoria dos métodos. Com teto maior, eles provavelmente funcionariam.

**C01 e Naive — a régua está desalinhada com a regra deles.** Esses critérios buscam semi-largura de 2% **da média estimada**. A régua S2 mede 2% **da referência `r`**. Quando a média estimada fica acima de `r`, o intervalo passa da meta.

- Evidência no C01: as 130 falhas de S2 têm média estimada acima de `r`. Nenhuma campanha com média abaixo de `r` falhou.
- A qualidade real deles (S3 e S4) é parecida com a de C03.

**C02 — inadequado neste cenário.** A regra exige uma constante crítica alta (3,45). Com o desvio deste cenário, ela precisaria de cerca de 733 execuções. Com teto de 300, só para por sorte (21%). Uma simulação independente deu 20%.

**AsaPy-inspired — para cedo demais.** Com 50 execuções, acrescentar 5 quase não muda a média nem o desvio. Por isso 202 campanhas pararam exatamente em 50. Nesse ponto, o erro típico ainda é cerca de 2,2%.

**Fixed — referência de custo.** Sempre gasta 300 e não produz intervalo. Mostra quanto os critérios economizam.

## 8. Limites desta leitura

- **Cenário sintético.** O consumo é uma métrica da bancada, não um resultado aeronáutico.
- **Uma condição só.** Testamos só a condição nominal. Vento forte ou ruído maior podem mudar o ranking.
- **S4 não é cobertura teórica.** Ele mede se o intervalo contém a referência empírica, não a média populacional exata.
- **Ajuste motivado pelos dados.** O valor de `d` foi corrigido depois do piloto v1. O v2 usa os mesmos 400 planos do v1, então não é uma confirmação independente.
- **Garantias dos artigos são assintóticas.** Nenhum artigo garante cobertura com amostra finita, e vários supõem dados normais.

## 9. Próximas decisões

1. **Escolher a régua de S2 para C01 e Naive.** Opção: medir a semi-largura relativa à média estimada, como o método faz. Isso muda a régua e precisa de nova decisão.
2. **Definir o teto.** Com teto de 300, C04 e C07 ficam penalizados. Decidir se o teto faz parte do problema real ou é só um limite da bancada.
3. **Testar uma condição adversa.** Exemplo: vento com desvio maior. Isso mostra se C03/C08 continuam bons.
4. **Rodar a campanha principal com planos novos.** Ela deve ter régua congelada e seeds novas, para servir de confirmação independente.

## 10. Onde estão os dados

| O quê | Onde |
|---|---|
| Rodada v2 completa | `outputs/pilot-nominal-400-v2-20261009-restart/` |
| Taxas e intervalos de Wilson | `summary.json` nessa pasta |
| Resultado por campanha | `campaign-scores.json` e `campaigns/<id>/<método>/` |
| Configuração da rodada | `piloto-nominal-config-v2.json` |
| Régua aprovada | `docs/decisions/2026-10-08-requisitos-s-desenvolvimento.md` |
| Recortes por critério | `docs/decisions/2026-10-07-c0*.md` |
| Artigos originais | `.pdf/` |
