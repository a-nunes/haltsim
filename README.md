# Sandbox Aero (HaltSim)

O histórico deste repositório foi editado para retirar material reservado do ASA; ver [`HISTORICO-EDITADO.md`](HISTORICO-EDITADO.md).

Sandbox experimental mínimo para avaliar critérios de parada em simulações estocásticas com sabor aeroespacial, no contexto do Artigo SIGE 2026 e da Fase 1 do mestrado.

## Propósito

Este projeto é o HaltSim, um ambiente sintético de avaliação, local e reprodutível, para avaliar critérios de parada de campanhas Monte Carlo. Ele oferece:

- amostragem como porta, com adaptadores Monte Carlo (MC) e LHS;
- procedimentos de parada independentes, executados em parada operacional, em lotes;
- dois modos de avaliação: parada operacional e replay (trajetória gravada);
- resultados com manifesto, hashes e custo qualificado.

## Escopo

O HaltSim **não** integra o ASA nem a biblioteca AsaPy: a regra da AsaPy é reimplementada, e o ASA é avaliado à parte, por *replay*. Os cenários são modelos reduzidos e sintéticos: consumo de combustível numa rota (inspirado em Breguet), engajamento BVR e detecção radar. As métricas são do ambiente sintético, não contribuições científicas.

Documentos centrais:

- Metodologia: [`docs/metodologia-experimental-v1.0.md`](docs/metodologia-experimental-v1.0.md), a mesma do Cap. 4 da dissertação. O código e o assistente seguem a v1.0; a [v0.3](docs/metodologia-experimental-v0.3.md) fica como histórico (v1.0, §13).
- Decisões: [`docs/decisions/`](docs/decisions/).
- Aplicação por cenário: [`methodology/`](methodology/README.md).
- Termos (linguagem ubíqua): [`methodology/glossario.md`](methodology/glossario.md).
- Arquitetura: [`docs/analise-arquitetura/`](docs/analise-arquitetura/README.md).

## Organização

- `src/sandbox_aero/cli.py` — CLI `sandbox-aero`.
- `src/sandbox_aero/online_cli.py` — composição da campanha independente em parada operacional.
- `src/sandbox_aero/study_cli.py` — subcomandos do estudo de simulação (`study-*`).
- `src/sandbox_aero/study_app/` — assistente da metodologia (protótipo em Streamlit).
- `src/sandbox_aero/models/` — modelos puros dos cenários.
- `src/sandbox_aero/scenarios/` — cenários de rota, engajamento e radar, e adaptador de execução.
- `src/sandbox_aero/sampling/` — porta de amostragem (MC, LHS), planos salvos, fontes de amostras e trajetória gravada (replay).
- `src/sandbox_aero/stopping/` — contratos e procedimentos de parada, um módulo por procedimento.
- `src/sandbox_aero/experiments/` — runner da campanha e comparação de procedimentos.
- `src/sandbox_aero/reporting/campaign_results.py` — exportação e leitura verificada de resultados.
- `src/sandbox_aero/study/` — estudo de simulação da campanha principal: condições, referência, campanha pareada e avaliação.
- `repro/sige-2026/` — reprodução do artigo SIGE 2026.
- `tests/` — testes, espelhando o pacote.
- `outputs/` — resultados gerados localmente; não versionar.

## Ambiente

Requisitos: Python `3.12` e `uv`.

```bash
uv sync --all-groups
uv run pytest
uv run ruff check .
uv run ruff format .
uv run sandbox-aero --help
```

## Início rápido

Para abrir o assistente da metodologia pela primeira vez:

1. Instale o Python 3.12 e o `uv`.
2. Na raiz do repositório, rode `uv sync --all-groups`. O comando também instala o Streamlit (grupo `ui`).
3. Rode `uv run streamlit run src/sandbox_aero/study_app/main.py`.
4. Se o navegador não abrir sozinho, abra `http://localhost:8501`.
5. Siga o [plano de demonstração](#plano-de-demonstracao). A execução leva menos de 1 minuto.

## Planos de campanha

Gerar e salvar planos, um CSV por campanha, **sem executar simulações**:

```bash
uv run sandbox-aero generate-campaign-plans --method mc --campaign-count 3 --sample-count 300 --seed 2026 --output-dir outputs/campaign_plans/development_01
uv run sandbox-aero inspect-campaign-plan --input-csv outputs/campaign_plans/development_01/campaign_0001.csv
```

- `--method` aceita qualquer método registrado na porta de amostragem (`mc` ou `lhs`).
- A seed da campanha é `seed + campaign_id - 1`. Cada CSV contém `campaign_id`, `campaign_seed`, `sampling_method`, `sample_id`, `altitude_ft`, `speed_kt` e `seed`.
- `manifest.json` registra configuração, política de seeds e SHA-256 dos CSVs. O diretório de destino não pode existir.
- `inspect-campaign-plan` valida o arquivo e mostra as primeiras linhas, sem gerar amostras.
- Num plano LHS, um prefixo do plano não é um LHS. Um critério que para antes do fim usa só esse prefixo.

Para adicionar um método de amostragem, escreva uma função com a assinatura de `PointGenerator` em `sampling/plans.py` e registre o nome em `SAMPLING_METHODS`.

Na biblioteca:

```python
from pathlib import Path
from sandbox_aero.sampling.campaign_plans import load_campaign_plan

plan = load_campaign_plan(Path("outputs/campaign_plans/development_01/campaign_0001.csv"))
```

## Reprodução do SIGE 2026

```bash
uv run python repro/sige-2026/run_empirical_coverage_study.py
uv run python repro/sige-2026/generate_boxplot_amostras.py
uv run pytest tests/repro/test_sige_2026_empirical_coverage.py
```

O script usa o runner de parada operacional e os procedimentos atuais. A referência LHS e as decisões de orçamento fixo, Naive e Confirmed coincidem com o artigo. O AsaPy-inspired diverge, porque a regra mudou em 05/10/2026. Os números exatos do artigo vêm da tag `sige-2026-publicado`. Ver [`repro/sige-2026/README.md`](repro/sige-2026/README.md).

## Estudo de simulação (campanha principal)

O módulo `study/` roda a campanha principal do cenário 01. Uma configuração JSON define as condições, os métodos, as seeds e as regras do A3. Os subcomandos abaixo leem essa configuração:

```bash
uv run sandbox-aero study-reference --config <config.json> --output-dir outputs/<nova-referencia> --conditions heavy_tail dependence
uv run sandbox-aero study-set-reference --config <config.json> --reference-dir outputs/<nova-referencia>
uv run sandbox-aero study-campaign --config <config.json> --output-dir outputs/<nova-rodada>
uv run sandbox-aero study-resume --run-dir outputs/<rodada-interrompida>
uv run sandbox-aero study-evaluate --run-dir outputs/<rodada> --output-dir outputs/<nova-avaliacao> --campaigns 400
uv run sandbox-aero study-asa-reference --config <config.json> --results <results.csv.gz> --output <reference-summary.json>
uv run sandbox-aero study-replay --config <config.json> --results <results.csv.gz> --reference-summary <reference-summary.json> --output-dir outputs/<nova-avaliacao>
```

- `study-reference` roda a referência `r` de cada condição: preliminar, tamanho final fixado pela preliminar e, enquanto a meta falhar, extensões sucessivas (`extension-01`, `extension-02`, …). Grava `observations.csv`, `summary.json`, `manifest.json` e `verification-report.md` por etapa.
- `study-campaign` roda todos os métodos sobre as mesmas amostras de cada campanha (pareamento). A parada é operacional e o custo é realizado. `--conditions` e `--methods` escolhem subconjuntos, por exemplo só C03 na nominal.
- `--workers N` (em `study-campaign` e `study-resume`) roda as campanhas de cada condição em `N` processos. O padrão é 1, em sequência. Cada campanha tem as próprias seeds e o próprio diretório, então os arquivos são iguais aos de uma rodada em sequência. Só funciona no Linux. Use no máximo o número de núcleos livres; nesta máquina, 6.
- Equivalência do `--workers` (06/11/2026): as campanhas 1 a 50 dos 6 casos das rodadas finais, rodadas com 6 processos, ficaram iguais byte a byte às publicadas. A única diferença é a revisão do código no manifesto de cada método. Script e relatório: `outputs/paralelo-equivalencia-20261106/`.
- Cada campanha grava `plan.json`, um diretório por método (formato do piloto v2) e `record.json`. O `record.json` é gravado por último e marca a campanha como completa.
- `study-resume` continua uma rodada interrompida com a configuração gravada. Ele recusa código diferente do código da primeira tentativa. Uma campanha parcial é renomeada para `<id>.interrupted-<k>` e refeita.
- `study-evaluate` calcula S1, S2, exatidão, D, P, A5 e a seleção condicional nas campanhas `1..k`. Grava `summary.json`, `table.csv` e `manifest.json`.
- Uma falha técnica preserva a evidência e para a rodada, sem retry. `n_max_reached` nunca conta como sucesso.
- `study-set-reference` copia `r` da última etapa de `study-reference` para a configuração.
- `study-asa-reference` calcula `r` a partir das rodadas de referência do ASA.
- `study-replay` avalia uma rodada fechada do ASA por replay, com o `r` do ASA. A linha sem valor na saída principal fica fora da sequência e conta no custo.

O campo `scenario.kind` escolhe o cenário. O padrão é `route`. Os valores `engagement` e `radar` usam os modelos calibrados com `asa/tools/calibrate_shapes.py` e aceitam só a condição `nominal`. O `engagement` exige `response`: `first_miss_m` ou `time_to_kill_s`. O `radar` exige `rcs_range_m2`.

A condição sem referência `r` não roda: rode `study-reference` e depois `study-set-reference`. O passo a passo das rodadas finais está em [`methodology/rodadas-finais-execucao.md`](methodology/rodadas-finais-execucao.md). Uma configuração reduzida, só para testes, está em `tests/fixtures/study-config-reduced.json`.

## Assistente da metodologia (protótipo)

O assistente é um app Streamlit local. Ele leva uma pessoa por um plano completo da metodologia, da tela Início ao passo 5.2 Declaração de adequação, sem terminal. Ele é um adaptador de entrada, como a CLI: só chama o módulo `study/`. A decisão está em [`docs/decisions/2026-10-25-prototipo-streamlit.md`](docs/decisions/2026-10-25-prototipo-streamlit.md).

### Abrir e fechar o app

```bash
uv sync --all-groups
uv run streamlit run src/sandbox_aero/study_app/main.py
```

- Rode o comando na raiz do repositório. Só assim o Streamlit lê o `.streamlit/config.toml`. Esse arquivo limita o app a esta máquina (`localhost`), desliga a telemetria do Streamlit e define as cores do app.
- O app abre em `http://localhost:8501`. Para fechar o app, pressione `Ctrl+C` no terminal.
- O Streamlit fica no grupo de dependências `ui`. O `uv` instala os grupos `dev` e `ui` por padrão.

Sem navegador (por exemplo, numa sessão remota) ou noutra porta:

```bash
uv run streamlit run src/sandbox_aero/study_app/main.py --server.headless true --server.port 8502
curl -s localhost:8502/_stcore/health   # responde "ok" quando o app está no ar
```

Para usar outra pasta de trabalho, defina a variável `HALTSIM_WORK_FOLDER`. A pasta padrão é `outputs/estudos/`. Exemplo:

```bash
HALTSIM_WORK_FOLDER=/tmp/meus-estudos uv run streamlit run src/sandbox_aero/study_app/main.py
```

### Tela Início e caminho guiado

O app abre na tela Início. Sem estudo aberto, a tela não tem barra lateral. O logo e o seletor "Idioma" ficam no topo.

A tela Início mostra, de cima para baixo:

1. O nome HaltSim, o subtítulo e uma frase sobre o que o app faz.
2. As 5 etapas de um estudo, em cinza. É um mapa, não um progresso.
3. O quadro "Continuar de onde parou". Ele mostra o nome do estudo, a etapa e o passo onde o estudo abre, e 5 pontos de progresso: verde para etapa concluída, azul-escuro para a etapa atual e cinza para as outras. O botão "Continuar" abre o estudo nesse passo.
4. A seção "Começar", com 3 opções: "Abrir outro estudo", "Começar um estudo novo" e "Copiar um exemplo".
5. O link "Ajuda: metodologia".

O quadro "Continuar de onde parou" escolhe o estudo assim:

- Com um estudo aberto, o quadro mostra esse estudo. O botão "Fechar estudo" fecha o estudo.
- Sem estudo aberto, o quadro mostra o último estudo aberto no app.
- Sem esse registro, o quadro mostra o estudo da pasta de trabalho que mudou por último.
- Sem nenhum estudo legível, o quadro não aparece.

O passo do quadro é o último passo aberto nesse estudo. Sem esse registro, é o primeiro passo não concluído. O app grava o último estudo e o último passo no arquivo `ultimo-estudo.json`, na pasta de trabalho (`outputs/estudos/` por padrão). Um arquivo ausente ou danificado não bloqueia nada: o app usa a regra seguinte.

Cada opção de "Começar" abre um caminho guiado de 3 passos: "O que você quer fazer", "Escolher" e "Confirmar". O passo 1 é a própria opção. Cada tela pede uma decisão. "Voltar" fica à esquerda de "Continuar", no canto direito. "Voltar" no passo 2 volta à tela Início.

| Opção | Passo 2 · Escolher | Passo 3 · Confirmar |
|---|---|---|
| Abrir outro estudo | A pasta de trabalho aparece como árvore de pastas. Cada estudo mostra o nome, 5 pontos de progresso, a etapa e o passo ("Etapa 2 · passo 3 de 5") e a data da última mudança. Um estudo que o app não lê aparece com o aviso "Este estudo não pode ser lido.". "Abrir uma pasta fora da pasta de trabalho" aceita um caminho | Mostra o estudo, a pasta e o passo onde ele abre. "Abrir estudo" abre o estudo |
| Começar um estudo novo | Pede o nome do estudo. O nome é a pasta nova, dentro da pasta de trabalho. O app sugere um nome livre. Ele recusa um nome vazio, um nome com espaço, acento ou outro caractere fora de letras, números, hífen e sublinhado, e o nome de uma pasta que já existe | "Criar estudo" cria um estudo vazio e abre o passo 1.1 |
| Copiar um exemplo | Mostra um quadro para cada exemplo de `examples/` e o nome da cópia. O app sugere um nome livre | "Copiar exemplo" copia o exemplo e abre o primeiro passo não concluído |

Nada é sobrescrito: o núcleo recusa uma pasta que já existe. Um recarregamento da página sai do caminho guiado e volta à tela Início. O estudo aberto e o passo aberto continuam.

### Etapas, passos e idioma

O app divide cada etapa da metodologia em passos curtos. Cada passo mostra só os campos de um momento do trabalho:

| Etapa | Passos |
|---|---|
| 1 · Caracterizar a campanha | 1.1 Decisão apoiada, estimando e unidade amostral · 1.2 Condição da campanha · 1.3 Meta de qualidade e consequências da parada · 1.4 Orçamento, teto e limites de domínio · 1.5 Gate 1 · perfil suficiente |
| 2 · Classificar os métodos | 2.1 Fichas dos métodos · 2.2 Identificação, papel e objetivo · 2.3 Parâmetros, compatibilidade e elegibilidade · 2.4 Família, pressupostos, garantia e riscos · 2.5 Conjunto de comparação e Gate 2 |
| 3 · Preparar o contrato | 3.1 Cenário e amostragem · 3.2 Plano da referência · 3.3 Condições · 3.4 Requisitos de adequação · 3.5 Campanhas e sementes · 3.6 Itens do contrato fora da configuração · 3.7 Conferência prévia |
| 4 · Executar a avaliação | 4.1 Referência r · 4.2 Gate 3 · contrato congelável · 4.3 Congelamento do contrato · 4.4 Piloto (opcional) · 4.5 Campanha principal |
| 5 · Registrar os resultados e declarar a adequação | 5.1 Avaliar a campanha principal · 5.2 Declaração de adequação (A5) |

- O item Início fica antes das etapas. Ele abre a tela Início. O logo HaltSim também abre a tela Início.
- O item "Ajuda: metodologia" fica depois das etapas. Ele mostra o texto completo da metodologia v1.0 (`docs/metodologia-experimental-v1.0.md`), com um índice das seções. O texto está em português; em inglês, uma linha avisa isso.
- A barra lateral é uma árvore. A etapa aberta lista os passos dela, cada um com um ícone de estado: concluído (círculo com marca), pendente (círculo vazio), precisa de revisão (exclamação), aguarda uma etapa anterior (ampulheta) e passo aberto (ponto cheio, numa linha destacada). Uma etapa fechada mostra só o nome e o estado. Um clique nela abre o primeiro passo não concluído.
- As etapas seguem uma ordem. Enquanto uma etapa não está concluída, uma etapa posterior não aparece como concluída: ela mostra "aguarda a etapa N" na linha das etapas e na árvore. Os arquivos e as aprovações não mudam.
- Um passo fica pendente quando uma pendência de Gate aponta para um campo dele. Um passo de Gate, de referência, de congelamento ou de campanha segue o progresso do estudo.
- No topo de cada passo, uma linha mostra as 5 etapas. Uma etapa concluída é um círculo verde com uma marca branca. A etapa aberta é um círculo azul-escuro, com o nome em negrito. Cada etapa diz o estado em palavras.
- Acima do título, a linha "Etapa 2 · Passo 3 de 5" diz onde a pessoa está. Abaixo do título, uma frase diz o que fazer.
- Um passo começa com um resumo fechado ("Resumo: …"). O resumo mostra, em pares "campo: valor", o que os passos anteriores definiram.
- Cada campo mostra só o nome. Um campo obrigatório termina com "*"; um campo opcional termina com "(opcional)". O núcleo diz quais campos são obrigatórios: são os campos que a checagem do Gate exige.
- O ícone (?) ao lado do nome mostra o código do item, o tipo, a seção da metodologia e o exemplo do consumo de combustível. A seção é um link: ele abre a Ajuda nessa seção, numa aba nova. Num campo da configuração de execução, o (?) diz o que o valor significa, como escolher o valor e o exemplo da demonstração, com o código no fim.
- No fim do passo, "Voltar" abre o passo anterior. "Salvar e seguir" salva só os campos deste passo e abre o próximo, se os campos obrigatórios do passo estão preenchidos. Se falta algum, nada é salvo, o passo continua aberto, e o app diz o que falta, ao lado de cada campo e acima dos botões. "Salvar rascunho" salva sem essa conferência e não troca de passo. Os outros campos da seção ficam como estão. Um passo sem campos mostra "Seguir".
- Uma pendência aparece em palavras, sem código: "Orçamento: falta preencher a unidade de custo." O código do item, a seção da metodologia e um detalhe técnico, quando existe, ficam no (?) da pendência. Nenhuma mensagem técnica do sistema aparece na tela.
- O endereço da página guarda o estudo aberto (`?estudo=`) e o passo aberto (`?passo=`). Um recarregamento da página mantém os dois.
- O seletor "Idioma" troca a interface entre português e inglês. Ele fica na barra lateral; sem estudo aberto, fica no topo da tela Início. Os arquivos gerados (A1–A5) ficam em português.
- Uma troca de passo descarta as mudanças não salvas. Enquanto o passo tem mudança não salva, a barra lateral e o fim do passo mostram um aviso.
- O endereço da página também aceita a Ajuda numa seção: `?passo=help&secao=7.1`.
- Uma ação irreversível fica numa linha âmbar: aprovar um Gate, congelar o contrato, rodar a rodada piloto e rodar a campanha principal. À esquerda ficam a confirmação e uma frase sobre o que a ação grava. À direita fica o botão. O botão só age com a confirmação marcada.

Para mudar os passos, edite só `src/sandbox_aero/study_app/substeps.py`. Esse arquivo lista, para cada etapa, os passos em ordem. Cada passo diz a tela que o desenha (um módulo `*_screen.py`) e as partes que ele mostra: códigos de campo (`A1.05`), seções da configuração (`scenario`) ou painéis (`gate1`). Uma parte só muda de passo dentro da mesma tela. O nome de um passo novo entra nos dois catálogos (`catalog_pt_br.py` e `catalog_en.py`).

<a id="plano-de-demonstracao"></a>

### Plano de demonstração, passo a passo

Este roteiro usa o estudo de demonstração (`examples/estudo-demonstracao.json`). Ele percorre a metodologia inteira, e a execução leva menos de 1 minuto.

1. **Início:** clique na opção "Copiar um exemplo".
2. **Escolher:** o quadro "Estudo de demonstração" já está escolhido. O nome da cópia é um nome livre, por exemplo `estudo-demonstracao`. Clique em "Continuar".
3. **Confirmar:** clique em "Copiar exemplo". O app copia o estudo para uma pasta nova em `outputs/estudos/` e abre o passo 1.5 Gate 1 · perfil suficiente. Os passos 1.1 a 1.4 já estão concluídos. As etapas 2 e 3 já estão preenchidas, mas aguardam a etapa 1 até a aprovação do Gate 1.
4. **1.5 Gate 1:** na linha âmbar, marque a confirmação e digite o seu nome. Clique em "Aprovar Gate 1".
5. **2.5 Conjunto de comparação e Gate 2:** na barra lateral, clique em "2. Classificar os métodos". Aprove o Gate 2 da mesma forma.
6. **3.7 Conferência prévia:** leia os valores derivados e os itens do contrato (U01–U28). A demonstração não pede edição.
7. **4.1 Referência r:** clique em "Rodar referência" e espere cerca de 5 s. Clique em "Usar este r".
8. **4.2 Gate 3:** clique em "Seguir". Aprove o Gate 3 na linha âmbar.
9. **4.3 Congelamento do contrato:** marque a confirmação. Clique em "Congelar".
10. **4.5 Campanha principal:** marque a confirmação. Clique em "Rodar campanha principal" e espere cerca de 15 s.
11. **5.1 Avaliar a campanha principal:** clique em "Rodar avaliação" e espere cerca de 2 s.
12. **5.2 Declaração de adequação:** clique em "Gerar registro (A4) e declaração (A5)".
13. **5.2 Declaração de adequação:** leia a declaração de adequação. Abra "Arquivos do registro" para ler ou baixar os 4 arquivos.

Cada cópia do estudo de demonstração recebe uma pasta nova. Para repetir o roteiro, clique no logo HaltSim e copie o exemplo de novo.

### Fluxo geral do plano completo

Use este fluxo para um estudo próprio:

1. **Início:** comece um estudo novo, copie um exemplo ou abra outro estudo. O caminho guiado pede uma decisão por tela. Para voltar a um estudo, use o quadro "Continuar de onde parou".
2. **Etapa 1:** preencha o perfil da campanha (A1) nos passos 1.1 a 1.4. No passo 1.5, confira as pendências do Gate 1 e aprove com o seu nome.
3. **Etapa 2:** no passo 2.1, inclua uma ficha por método e escolha a ficha em edição. Preencha a ficha nos passos 2.2 a 2.4. Repita para cada ficha. No passo 2.5, confira o conjunto de comparação e aprove o Gate 2.
4. **Etapa 3:** preencha o contrato de evidência (A3) nos passos 3.1 a 3.6. No passo 3.7, confira os valores derivados, os itens U01–U28 e as pendências.
5. **Etapa 4:** rode a referência das condições sem `r` e clique em "Usar este r" (4.1). Aprove o Gate 3 (4.2). Congele o contrato numa pasta nova (4.3). A versão é a versão congelada do contrato (U25). O congelamento exige os Gates 1–3 válidos e a árvore Git limpa (U22). Rode a rodada piloto, se quiser (4.4), e a campanha principal (4.5). No passo 4.5, retome uma rodada interrompida ou com falha.
6. **Etapa 5:** avalie a campanha principal (5.1). Depois, gere o registro de resultados (A4) e a declaração de adequação (A5) (5.2).

Num passo de Gate, cada pendência aparece sob o passo que a resolve, com o botão "Abrir o passo". Uma pendência sem passo fica em "Outras pendências". Quando a configuração de execução está incompleta, os passos 3.7 e 4.1 dizem os valores que faltam e o passo que os guarda, por exemplo: "Falta preencher: faixa de altitude (ft) e faixa de velocidade (kt). Preencha no passo 3.1."

No passo 2.1, cada ficha é uma linha com o estado dela e os botões "Editar", subir, descer e "Remover ficha" (vermelho). "Remover ficha" abre uma caixa de confirmação; a ficha só sai depois de "Remover".

No passo 3.1, escolha primeiro o tipo de cenário: consumo de combustível, engajamento ar-ar ou detecção radar. Depois, o formulário mostra só os campos desse tipo. O engajamento pede a saída (erro do 1º míssil ou tempo até o abate); a detecção pede a faixa da seção reta radar (RCS). No passo 3.3, o engajamento e a detecção aceitam só a condição nominal. Os tipos de cenário e os campos de cada um vêm de um mapa único do núcleo (`SCENARIO_KIND_PARTS`, em `study/protocol_schema.py`). Um tipo novo entra nesse mapa e no `config.py`, e o passo 3.1 mostra o tipo sem outra mudança.

O passo 5.2 mostra a declaração de adequação de cada condição:

- A seleção condicional e os candidatos adequados.
- Uma tabela com cada candidato. Cada requisito (taxa de conclusão, incerteza declarada e exatidão) mostra o resultado em palavras: atende, atende com tolerância, falha ou inconclusivo. A última coluna mostra o estado da declaração de adequação.
- As ressalvas de cada candidato.

Os 4 arquivos ficam em "Arquivos do registro": registro de resultados (A4), declaração de adequação (A5), expectativas × resultado (U26) e avaliação da metodologia. Cada aba tem um botão de download com o nome do documento.

### Regras que a interface aplica pelo núcleo

- Uma aprovação perde a validade quando a seção aprovada muda.
- Uma rodada piloto grava o propósito de semente novo no U08. Depois dela, a campanha principal fica bloqueada até uma entrada nova no U27 e um congelamento novo (v1.0, Etapa 4, piloto).
- Os dados da rodada piloto não entram na avaliação final.
- Uma divergência entre a rodada, a avaliação e o A3 congelado bloqueia o A5 (v1.0, §7.4). O passo 5.2 mostra a mensagem do núcleo e não grava nada.

### Pasta do estudo

A pasta do estudo guarda tudo em arquivos. Nada é sobrescrito:

| Arquivo ou pasta | Conteúdo |
|---|---|
| `estudo.json` | Registro do estudo: A1, A2 e A3. É a fonte da verdade |
| `aprovacoes.json` | Gates aprovados, com nome, data e SHA-256 da seção |
| `referencia/<nome>/` | Rodadas do `study-reference` |
| `congelado/<versao>/` | `a3-config.json`, A1–A3 em Markdown e `manifest.json` |
| `rodadas/<nome>/` | Rodadas do `study-campaign`; a rodada piloto começa com `piloto-exploratorio-` |
| `avaliacoes/<nome>/` | Saídas do `study-evaluate` |
| `relatorios/<avaliacao>/` | `a4.md`, `a5.md`, `expectativas-vs-resultado.md` e `avaliacao-metodologia.md` |
| `logs/` | Log, registro e código de saída de cada processo |

Use uma pasta de trabalho fora do Git, por exemplo `outputs/estudos/<nome>/`. Assim, o estudo não suja a árvore e o congelamento passa no U22.

### Exemplos prontos

Dois registros de estudo prontos ficam em `examples/`:

- `estudo-cenario-01.json` reproduz o estudo da dissertação. A exportação do A3 é igual a `methodology/fuel-route/a3-campanha-principal-config.json`, sem a chave `status`. Os campos descritivos do A2 apontam para `a2-candidatos.md`.
- `estudo-demonstracao.json` é um estudo pequeno: condição nominal, 4 métodos (C03, Naive, AsaPy-i e orçamento fixo), `n_max` de 150 e 200 campanhas. A referência `r` fica vazia, para o passo 4.1 Referência r calcular.
- Tempo do plano completo de demonstração, medido em 25/10/2026 nesta máquina com os comandos `study-*`: cerca de 18 s. A referência leva 4,5 s (43.594 execuções), a campanha 11,6 s (65.954 execuções) e a avaliação 1,5 s.

### Testes lentos

Dois testes lentos rodam a execução de verdade e ficam fora da suíte padrão (marca `slow`):

- `tests/study/test_protocol_runs.py`: referência, campanha, rodada piloto e avaliação do estudo de demonstração, pelo adaptador de processos (cerca de 30 s).
- `tests/study_app/test_end_to_end.py`: o plano completo do estudo de demonstração, só pela interface e pela árvore da barra lateral, da tela Início (caminho "Copiar um exemplo") ao passo 5.2 (cerca de 30 s). Ele termina com o A5 gerado.

Para rodar os testes lentos:

```bash
uv run pytest -m slow -q
uv run pytest -m slow -q tests/study_app/test_end_to_end.py
```

### Problemas comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| O congelamento é recusado por causa do U22 | O repositório tem mudança não commitada | Faça o commit da mudança ou guarde-a com nome (`git stash push -m <nome> <arquivo>`). Depois, congele de novo |
| O congelamento recusa a pasta nova | A pasta já existe dentro de `congelado/` | Digite outro nome em "Pasta nova, dentro de congelado/" |
| O botão "Aprovar Gate" não aprova | A confirmação não está marcada ou falta o nome | Marque a confirmação, digite o nome e clique de novo |
| Uma edição sumiu depois de trocar de passo | A troca de passo descarta as mudanças não salvas | Refaça a edição e clique em "Salvar e seguir" ou "Salvar rascunho" antes de trocar de passo |
| "Salvar e seguir" não troca de passo | Falta um campo obrigatório (*) do passo | Preencha o que a lista acima dos botões diz, ou use "Salvar rascunho" para guardar o que já escreveu |
| Uma etapa concluída mostra "aguarda a etapa N" | Uma etapa anterior ainda não está concluída | Conclua a etapa N; a aprovação da etapa posterior continua gravada |
| Uma aprovação aparece como inválida | A seção aprovada mudou depois da aprovação | Confira e aprove o Gate de novo |
| A campanha principal está bloqueada | O registro mudou depois do congelamento, por exemplo depois de uma rodada piloto | Registre a mudança no U27, aprove o Gate 3 de novo e congele numa pasta nova no passo 4.3 Congelamento do contrato |
| O estado de uma rodada não muda | O passo só se atualiza sozinho enquanto a rodada roda | Recarregue a página |
| O botão de rodar está apagado e a tela diz "Espere o fim de …" | Outro processo do mesmo tipo ainda roda neste estudo | Espere o fim. O botão volta quando o processo termina; isso evita uma rodada duplicada |
| O quadro "Continuar de onde parou" não aparece | A pasta de trabalho não tem estudo legível | Comece um estudo novo ou copie um exemplo |
| Um estudo da árvore mostra "Este estudo não pode ser lido." | O `estudo.json` está danificado ou é de um esquema antigo (antes de 09/11/2026) | Copie um exemplo ou crie um estudo novo |
| O app não abre em `localhost:8501` | Outro processo usa a porta 8501 | Use o endereço "Local URL" que o terminal mostra, feche o outro app ou rode com `--server.port 8502` |
| Na primeira execução, o terminal pede um e-mail | É uma pergunta do próprio Streamlit | Pressione Enter, ou rode com `--server.headless true` |

<a id="campanha-online-independente"></a>

## Campanha independente em parada operacional

O caminho de parada operacional (subcomando `run-online-campaign`) lê um plano de campanha já salvo, sem gerar entradas. Para replay, use `record_trajectory` e `RecordedTrajectory` (`sampling/recorded_trajectory.py`): a trajetória é simulada uma vez e servida a cada procedimento. O manifesto registra `evaluation_mode` e `cost_status` (`realized` ou `virtual`).

```bash
uv run sandbox-aero generate-campaign-plans --method mc --campaign-count 1 --sample-count 300 --seed 2026 --output-dir outputs/online_demo/plans
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/naive --procedure naive_fwci --n-max 300 --n-min 50 --batch-size 5 --relative-epsilon 0.02 --confidence-level 0.95 --code-revision 097c0a9-dirty-development
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/fixed --procedure fixed_budget --n-max 300 --fixed-budget 300 --code-revision 097c0a9-dirty-development
```

Use diretórios novos e substitua `--code-revision` pela revisão/estado real do código. As configurações são exemplos de desenvolvimento, não aprovação de A3. O custo representa execuções realizadas; métodos separados repetem suas próprias execuções, sem cache compartilhado.

O resultado contém `observations.csv`, `events.json`, `outcome.json` e `manifest.json` com configuração resolvida, hash da fonte, versões declaradas, custo, tentativas e estado operacional. Intervalo ausente é `null`, não zero nem IC t inventado. `INCOMPLETE` indica falha de exportação; um manifesto pode registrar rodada `failed` com exportação completa. `load_campaign_result_files(Path(...))`, em `sandbox_aero.reporting.campaign_results`, verifica versão e hashes para reanálise sem cenário.

Estados: `completed`, `n_max_reached`, `source_exhausted`, `budget_insufficient` (pedido indivisível não cabe) e `failed`. Pedido parcial só é permitido pelo procedimento; naive exige lotes completos. No cap, terminal do método tem precedência. CLI retorna 1 em falha operacional, 2 para entrada/IO inválidos; cap/exaustão são resultados explícitos, não promessa de precisão.

Extensão explícita, sem plugins dinâmicos:

```bash
uv run python examples/online_extension.py
uv run pytest tests/reporting/test_campaign_results.py tests/experiments/test_procedure_comparison.py tests/test_online_cli.py
```

O exemplo compõe um cenário escalar técnico e compara aquisição 10+7 com orçamento fixo. Não é novo critério científico. Pela biblioteca, `compare_procedures` recebe fábricas de fontes/procedimentos novos e executor; `summarize_procedure_comparison` preserva saídas nativas sem ranking. Para modelos de combustível substituíveis, use `run_composed_route_scenario` e `execute_composed_route_sample` com `functools.partial`, como nos testes de composição. Não alterar o runner ao adicionar componentes.

### Organização dos procedimentos independentes

- `stopping/procedures.py`: somente contratos compartilhados (`Procedure`, `AcquisitionRequest`, `ProcedureOutcome`).
- `stopping/naive_fwci_procedure.py`: `NaiveFWCIConfig` e `NaiveFWCIProcedure`.
- `stopping/fixed_budget_procedure.py`: `FixedBudgetConfig` e `FixedBudgetProcedure`.

Para criar um procedimento, adicione um módulo Python próprio com configuração/estado locais e métodos `start()`, `receive(observations)` e `snapshot()`. Use as implementações acima como referência e conecte sua fábrica por `ProcedureSpec` na composição Python. Não é necessário alterar o runner ou os contratos para uma implementação que respeite essa API. A CLI não descobre arquivos automaticamente: expor um nome novo nela exige composição explícita.

```python
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
```

### C03 — Chow–Robbins

[Decisões e motivação](docs/decisions/2026-10-07-c03-chow-robbins.md), fonte/hipóteses e escolhas de desenvolvimento estão registradas no wiki de decisões. Implementação: `stopping/chow_robbins_procedure.py`, com `ChowRobbinsConfig` e `ChowRobbinsProcedure`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/chow_robbins --procedure chow_robbins --pilot-size 50 --absolute-half-width 22.31214314840166 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_chow_robbins_procedure.py tests/test_online_cli.py
```

O plano deve existir e o destino deve ser novo. Estágio inicial 50, seguido de aquisição unitária, quantil normal e variância amostral + 1/n. Intervalo nativo terminal é média ± d; sob cap sem atendimento, média disponível e intervalo ausente. `--n-min`, `--batch-size` e `--relative-epsilon` não parametrizam Chow–Robbins. Não confundir d absoluto com 2% dinâmicos ou garantia finita de cobertura.

### C04 — Steland–Chang

[Decisões e motivação](docs/decisions/2026-10-07-c04-steland-chang.md). Implementação própria em `stopping/steland_chang_procedure.py`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/steland_chang --procedure steland_chang --minimum-initial-size 50 --absolute-half-width 22.31214314840166 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_steland_chang_procedure.py tests/test_online_cli.py
```

Três preliminares separadas (incluídas no custo/cap), estágio inicial calculado e complementação dimensionada uma única vez. Média final exclui as três preliminares. Floor+1 e variância n−1 seguem o recorte registrado da fonte. Estágio que não cabe é recusado com `budget_insufficient`, sem consumir restante ou inventar intervalo nativo. O resultado fixed300 não alimenta o método: serve apenas para comparação posterior. Nenhuma garantia finita de cobertura a95% é declarada.

### C05 — Hu multietápico corrigido

[Decisões e motivação](docs/decisions/2026-10-07-c05-hu-multistage.md). Implementação própria em `stopping/hu_multistage_procedure.py`, com `HuMultistageConfig` e `HuMultistageProcedure`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/hu_multistage --procedure hu_multistage --pilot-size 51 --group-size 5 --rho 0.5 --absolute-half-width 22.31214314840166 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_hu_multistage_procedure.py tests/test_online_cli.py
```

Estágio inicial 51 → grupos5 → complementação inteira calculada uma vez; correção ε=(z²+5)/(2ρ) registrada no manifesto. Arredondamento final usa ceil, não floor+1. Todas as execuções entram na média. Intervalo só na conclusão; grupos/complementação não cabíveis são recusados sem uso de dados futuros. Método pressupõe iid normal: aplicação no combustível é exploratória fora dessa hipótese e não demonstra cobertura finita95%.

### C06 — Hu double-sequential

[Decisões e motivação](docs/decisions/2026-10-07-c06-hu-double-sequential.md). Módulo `stopping/hu_double_sequential_procedure.py`, configuração/estado próprios.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/hu_double_sequential --procedure hu_double_sequential --pilot-size 51 --group-size 5 --rho 0.5 --absolute-half-width 22.31214314840166 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_hu_double_sequential_procedure.py tests/test_online_cli.py
```

Estágio inicial 51 → grupos5 → unidades1; condição final verificada no próprio checkpoint da transição. Não contém correção ε, regularizador1/n ou horizonte congelado. Intervalo fixo só na conclusão. Hipótese iid normal e regime de estágio inicial crescente não são demonstrados no combustível; aplicação exploratória, sem garantia finita95%.

### C07 — Contrastes agrupados P₁,k

[Decisões e motivação](docs/decisions/2026-10-07-c07-grouped-contrast.md). Módulo `stopping/grouped_contrast_procedure.py`, config `GroupedContrastConfig`, implementação `GroupedContrastProcedure`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/grouped_contrast --procedure grouped_contrast --pilot-groups 10 --group-size 5 --absolute-half-width 22.31214314840166 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_grouped_contrast_procedure.py tests/test_online_cli.py
```

Estágio inicial de 10 grupos (50 pontos) → grupos5. Escala estimada por primeiro elemento de cada grupo menos média dos outros, com normalização da fonte; não variância global nem variância intragrupo comum. Preservar ordem do CSV. Média terminal usa todos os pontos; cap/refusal sem intervalo inventado. Fonte exige iid normal, k5 é parametrização local e combustível exploratório fora dessa hipótese.

### C08 — Variâncias intragrupo P#₁,k

[Decisões e motivação](docs/decisions/2026-10-07-c08-grouped-variance.md). Módulo `stopping/grouped_variance_procedure.py`, `GroupedVarianceConfig` e `GroupedVarianceProcedure`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/grouped_variance --procedure grouped_variance --pilot-groups 10 --group-size 5 --absolute-half-width 22.31214314840166 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_grouped_variance_procedure.py tests/test_online_cli.py
```

Escala é média das variâncias unbiased dos grupos consecutivos. Equivale aos contrastes quadráticos permutados da fonte, sem gerar permutações ou RNG adicional. Invariante à ordem dentro do grupo, não ao reagrupamento entre grupos. Estágio inicial 50 → grupos5; média final de todos os pontos e intervalo só terminal. Hipótese iid normal não comprovada no combustível; não inferir dominância por menor variância do estimador.

### C01 — Flegal–Gong T₂ iid relativo à magnitude

[Decisões e especialização iid](docs/decisions/2026-10-07-c01-relative-magnitude.md). Módulo `stopping/relative_magnitude_procedure.py`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/relative_magnitude --procedure relative_magnitude --n-min 50 --batch-size 5 --relative-width 0.04 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_relative_magnitude_procedure.py tests/test_online_cli.py
```

Epsilon0.04 mede largura **total** relativa; parada inclui salvaguarda1/n. IC normal observado não inclui salvaguarda e permanece disponível sob cap, sem sucesso fictício. Não usa t de Student ou estimador MCMC de autocorrelação. Alvo não nulo e condições assintóticas são pressupostos, não garantia finita95%.

### C02 — Dong–Glynn STSb relativo

[Decisões/calibração/discretização](docs/decisions/2026-10-07-c02-sts-relative.md). Módulo próprio `stopping/sts_relative_procedure.py`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/sts_relative --procedure sts_relative --relative-epsilon 0.02 --beta 0.725 --confidence-level 0.95 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_sts_relative_procedure.py tests/test_online_cli.py
```

Calibração STSb fixa m10/u3.45/nominal95%. Primeira inspeção230, depois10 em10. Reparticiona todo o prefixo em dez batches iguais; não usa t nem variância global. Fronteira estrita e intervalo terminal multiplicativo ±2%. Média não positiva fica inconclusiva e explicitada na definição; cap sem intervalo terminal inventado. Aproximação forte/positividade conjecturada não são demonstradas pelo port. Sem promessa finita de cobertura.

### Confirmed e AsaPy-inspired

[Decisões e preservação das regras locais](docs/decisions/2026-10-07-online-confirmed-asapy.md). Implementações separadas em `stopping/confirmed_fwci_procedure.py` e `stopping/asapy_inspired_procedure.py`.

As rodadas finais usam a regra real do AsaPy, `asapy_basic_stop`, em `stopping/asapy_basic_stop_procedure.py`: comparação `<`, sem `n_min`, limiar 0,02 ([decisão](docs/decisions/2026-10-30-rodadas-finais.md), item 10). A reprodução SIGE continua com `asapy_relative_change`.

```bash
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/confirmed --procedure confirmed_fwci --n-min 50 --batch-size 5 --relative-epsilon 0.02 --k-confirm 2 --n-max 300 --code-revision <revisao-e-estado>
uv run sandbox-aero run-online-campaign --input-csv outputs/online_demo/plans/campaign_0001.csv --output-dir outputs/online_demo/asapy --procedure asapy_relative_change --n-min 50 --batch-size 5 --asapy-threshold 0.02 --n-max 300 --code-revision <revisao-e-estado>
uv run pytest tests/stopping/test_online_local_baselines.py tests/test_online_cli.py
```

Confirmed exige confirmações FWCI consecutivas e reseta contador após falha. AsaPy-inspired exige estabilidade da média **e** do desvio acumulados em relação ao checkpoint anterior; denominador próximo de zero produz evidência indisponível, não sucesso. O IC t da heurística é diagnóstico, não sua regra terminal. Ambos preservam cap externo, não integram AsaPy real e não adicionam garantia sequencial.

## Compozy e Skeeper

O Compozy foi inicializado para instalar skills e agentes no projeto.

O Skeeper rastreia documentação operacional em `.compozy/` usando o sidecar privado:

```text
git@github.com:a-nunes/sandbox-aero-specs.git
```

Fluxo esperado antes e depois de alterar Markdown em `.compozy/`:

```bash
skeeper status
skeeper sync
```

Não fazer commit/push sem decisão explícita.
