"""Interface texts in Brazilian Portuguese, with the terms of the dissertation."""

MESSAGES = {
    "app.name": "HaltSim",
    "app.subtitle": "ambiente sintético de avaliação",
    "app.local_only": "Protótipo local. Ele roda só nesta máquina.",
    "app.version": "Versão do protótipo: {version}",
    "nav.language": "Idioma",
    "nav.open_study": "Estudo aberto: {name}",
    "nav.unreadable": "O estudo aberto não pode ser lido. O item Estudo mostra o erro.",
    "nav.back": "Voltar",
    "nav.unsaved": (
        "Este passo tem mudanças não salvas. Salve antes de trocar de passo. A troca de passo"
        " descarta as mudanças."
    ),
    "nav.progress": "Progresso do estudo",
    "stage.short": "Etapa {number}",
    "stage.1": "Caracterizar a campanha",
    "stage.2": "Classificar os métodos",
    "stage.3": "Preparar o contrato",
    "stage.4": "Executar a avaliação",
    "stage.5": "Registrar os resultados e declarar a adequação",
    "screen.study": "Estudo",
    "screen.profile": "Perfil da campanha",
    "screen.cards": "Fichas dos métodos",
    "screen.contract": "Contrato de evidência",
    "screen.reference": "Referência",
    "screen.freeze": "Congelamento do contrato",
    "screen.campaign": "Piloto e campanha principal",
    "screen.results": "Resultados e declaração de adequação",
    "state.done": "concluída",
    "state.pending": "pendente",
    "state.attention": "precisa de revisão",
    "progress.stage": "Etapa",
    "progress.next": "Próximo passo: {title} ({stage}).",
    "progress.go": "Ir para {title}",
    "progress.complete": (
        "Todas as etapas estão concluídas. A declaração de adequação está no passo {title}."
    ),
    "session.no_study": (
        "Nenhum estudo aberto. Abra ou copie um estudo em {title}, no topo da barra lateral."
    ),
    "study.intro": (
        "O HaltSim é um ambiente sintético de avaliação. Ele aplica a metodologia para "
        "escolher critérios de parada de campanhas Monte Carlo."
    ),
    "study.stages": "Um estudo passa por cinco etapas:",
    "study.copy_demo": "Copiar o estudo de demonstração",
    "study.copy_demo_help": (
        "A cópia fica numa pasta nova, dentro de {folder}. Nenhum estudo é sobrescrito."
    ),
    "study.list": "Estudos na pasta de trabalho",
    "study.list_empty": "A pasta de trabalho ainda não tem estudos.",
    "study.other_options": "Outras opções",
    "study.switch": "Abrir, criar ou copiar outro estudo",
    "study.close": "Fechar estudo",
    "study.closed": "Estudo fechado: {name}.",
    "study.opened": "Estudo aberto: {name}.",
    "study.created": "Estudo criado: {name}.",
    "study.open_path": "Abrir pela pasta",
    "study.folder": "Pasta do estudo",
    "study.folder_missing": "Informe a pasta do estudo.",
    "study.open": "Abrir",
    "study.new": "Criar estudo vazio",
    "study.new_folder": "Pasta nova",
    "study.new_folder_missing": "Informe a pasta nova.",
    "study.create_empty": "Criar estudo vazio",
    "study.copy_example": "Copiar um exemplo",
    "study.example": "Exemplo",
    "study.example.demo": "Estudo de demonstração",
    "study.example.fuel": "Consumo de combustível",
    "study.copy_folder": "Pasta de trabalho nova",
    "study.copy": "Copiar exemplo",
    "section.a1": "perfil da campanha (A1)",
    "section.a2": "fichas dos métodos (A2)",
    "section.a3": "contrato de evidência (A3)",
    "gate.title": "Gate {gate} · {name}",
    "gate.1.name": "perfil suficiente",
    "gate.1.question": "o perfil basta para escolher os métodos?",
    "gate.2.name": "comparabilidade e elegibilidade",
    "gate.2.question": ("os candidatos têm papel e elegibilidade definidos e são comparáveis?"),
    "gate.3.name": "contrato congelável",
    "gate.3.question": "o contrato está completo, sem depender de resultados?",
    "gate.question": "Pergunta: {question}",
    "gate.unsaved": (
        "Há mudanças não salvas. A conferência e a aprovação usam a versão salva da seção "
        "{section}. Salve antes de aprovar."
    ),
    "gate.summary": (
        "**Confira o que você aprova.**\n\n"
        "- Gate {gate}: {name}.\n"
        "- Pergunta: {question}\n"
        "- Seção assinada: {section}, na versão salva.\n"
        "- SHA-256 da seção salva: `{hash}`.\n\n"
        "A aprovação grava o seu nome, a data e o SHA-256 completo. "
        "Uma mudança na seção invalida a aprovação."
    ),
    "gate.approver": "Nome de quem aprova",
    "gate.approver_help": "Digite o nome e clique no botão de aprovar. Um clique basta.",
    "gate.approve": "Aprovar Gate {gate}",
    "gate.approved": "Gate {gate} aprovado por {approver}. SHA-256 da seção: {hash}.",
    "gate.absent": "Aprovação do Gate {gate}: {state}. Nenhuma pessoa aprovou o Gate {gate}.",
    "gate.valid": (
        "Aprovação do Gate {gate}: {state}. {approver} aprovou em {when}. Seção assinada: "
        "{section}, SHA-256 `{hash}`."
    ),
    "gate.invalid": (
        "Aprovação do Gate {gate}: {state}. A seção {section} mudou depois da aprovação de "
        "{approver} em {when}. Confira e aprove de novo."
    ),
    "freeze.header": "Congelar",
    "freeze.already": (
        "A versão {version} já está congelada. Para congelar uma versão nova, mude a versão "
        "congelada do contrato (U25) no passo {title}."
    ),
    "freeze.new_version": (
        "Este estudo já tem uma versão congelada. Uma versão nova exige uma entrada nova nas "
        "emendas (U27), com data, mudança, motivo e decisão. Ela exige também uma nova "
        "aprovação do Gate 3."
    ),
    "freeze.folder": "Pasta nova, dentro de congelado/",
    "freeze.folder_help": "A pasta congelado/ fica dentro da pasta do estudo.",
    "freeze.gate": "  - Gate {gate} ({name}): {state}",
    "freeze.summary": (
        "**Confira o que você congela.**\n\n- Contrato de evidência (A3), versão congelada "
        "do contrato (U25): **{version}**.\n- Aprovações dos Gates:\n{gates}\n- O "
        "congelamento grava a pasta nova congelado/{folder}/. Ela recebe a configuração "
        "congelada (a3-config.json), o perfil (A1), as fichas (A2) e o contrato (A3) em "
        "Markdown e o manifesto com os SHA-256.\n\nNada é sobrescrito. Depois do "
        "congelamento, a campanha principal usa só esta versão."
    ),
    "freeze.confirm": "Confirmo o congelamento do contrato de evidência na versão {version}.",
    "freeze.button": "Congelar",
    "freeze.refused": "O contrato de evidência não foi congelado. {error}",
    "freeze.done": "Contrato de evidência versão {version} congelado em congelado/{folder}.",
    "campaign.intro": (
        "A campanha principal roda o study-campaign sobre a configuração congelada "
        "(v1.0, Etapa 4, campanha principal)."
    ),
    "campaign.summary": (
        "{campaigns} campanhas por condição × {methods} método(s) × {conditions} "
        "condição(ões) (U14), sobre o contrato congelado {version}. A rodada grava a pasta "
        "nova rodadas/{folder}/. Nada é sobrescrito."
    ),
    "campaign.completed": "Este estudo já tem uma campanha principal concluída: {runs}.",
    "campaign.another": "Rodar outra campanha principal",
    "campaign.button": "Rodar campanha principal",
    "reference.use": "Usar este r",
    "reference.in_use": "O contrato já usa este r na condição {condition}.",
    "format.percent": "{value} %",
    "format.joined": "{first} e {last}",
    "download.label": "{document} — {file}",
    "document.a1": "Perfil da campanha (A1)",
    "document.a2": "Fichas dos métodos (A2)",
    "document.a3": "Contrato de evidência (A3)",
    "common.save": "Salvar",
    "common.yes": "Sim",
    "common.no": "Não",
    "common.none": "nenhum",
    "unnamed": "sem nome",
    "column.item": "Item",
    "column.value": "Valor",
    "column.name": "Nome",
    "approval.valid": "válida",
    "approval.invalid": "inválida",
    "approval.absent": "ausente",
    "gate.check": "Conferir Gate {gate}",
    "gate.approver_missing": "Digite o nome de quem aprova. Depois, clique em Aprovar Gate {gate}.",
    "gate.column": "Gate",
    "gate.column.approval": "Aprovação",
    "gate.column.pendings": "Pendências",
    "gate.subject": "O Gate {gate}",
    "pendings.none": (
        "{subject} tem 0 pendências. A checagem confere presença, domínio e consistência. A "
        "aprovação continua com uma pessoa."
    ),
    "pendings.some": "{subject} tem {count} pendência(s).",
    "freeze.intro": (
        "Congele o contrato de evidência (A3) numa pasta nova (metodologia v1.0, §11). O "
        "congelamento exige os Gates 1–3 aprovados e válidos. Ele exige também a árvore Git "
        "limpa (commit limpo, U22). A versão vem da versão congelada do contrato (U25), na "
        "configuração de execução."
    ),
    "freeze.no_version": (
        "Falta a versão congelada do contrato (protocol_version, U25). Preencha a versão no "
        "passo {title}."
    ),
    "freeze.version_option": "Versão {version} ({folder})",
    "freeze.manifest": "Versão {version}: {folder}",
    "freeze.a3_hash": "SHA-256 do contrato (A3): `{hash}`",
    "freeze.revision": "Revisão do código: `{revision}`. Congelado em {when}.",
    "freeze.short_hash": "SHA-256 (início)",
    "freeze.full_hashes": "SHA-256 completos, no formato do sha256sum:",
    "freeze.file": "Arquivo",
    "freeze.tag_help": (
        "Comando de tag sugerido. O HaltSim não roda comandos Git. Se quiser a tag, rode o "
        "comando no terminal."
    ),
    "freeze.markdown": "Perfil (A1), fichas (A2) e contrato (A3) em Markdown, na pasta {folder}:",
    "frozen.none": (
        "Não há contrato congelado. A Etapa 4 roda só sobre um contrato congelado. Congele o "
        "contrato no passo {title}."
    ),
    "frozen.in_use": "Contrato congelado em uso",
    "frozen.blocked": "A Etapa 4 está bloqueada. {error}",
    "frozen.summary": (
        "Versão congelada do contrato: **{version}**  \nSHA-256 do contrato (A3): `{hash}`  "
        "\nConfiguração congelada: `{config}`"
    ),
    "campaign.screen_intro": (
        "Rode a Etapa 4 sobre o contrato congelado. A rodada piloto é opcional. Depois, rode "
        "a campanha principal. Você pode retomar uma rodada interrompida ou com falha. Cada "
        "rodada roda num processo separado, e a tela continua livre."
    ),
    "pilot.header": "1. Rodada piloto (opcional)",
    "pilot.intro": (
        "A rodada piloto é exploratória (metodologia v1.0, Etapa 4, piloto). Ela roda poucas "
        "campanhas, com um propósito de semente próprio. Os dados do piloto não entram na "
        "avaliação final."
    ),
    "pilot.warning": (
        "Antes de rodar: a rodada piloto grava o propósito de semente novo nas sementes "
        "(U08, used_seed_purposes). Isso muda o contrato, e a aprovação do Gate 3 perde a "
        "validade. Depois do piloto, a campanha principal fica bloqueada. Para liberar, "
        "registre a mudança nas emendas (U27) e congele uma versão nova no passo {title}."
    ),
    "pilot.name": "Nome da rodada piloto (a pasta começa com {prefix})",
    "pilot.count": "Campanhas da rodada piloto",
    "pilot.agree": (
        "Entendo que, depois do piloto, a campanha principal exige um contrato congelado novo."
    ),
    "pilot.button": "Rodar rodada piloto",
    "pilot.exists": "A rodada piloto {name} já existe. Escolha outro nome.",
    "pilot.refused": "A rodada piloto não foi iniciada. {error}",
    "pilot.started": "Rodada piloto {name} iniciada.",
    "campaign.header": "2. Campanha principal",
    "campaign.blocked": "A campanha principal está bloqueada. {error}",
    "campaign.name": "Nome da rodada da campanha principal",
    "campaign.refused": "A campanha principal não foi iniciada. {error}",
    "campaign.started": "Campanha principal {name} iniciada.",
    "runs.header": "Rodadas",
    "runs.none": "Nenhuma rodada iniciada neste estudo.",
    "runs.title": "{kind}: {name}",
    "run.kind.pilot": "Rodada piloto (exploratória)",
    "run.kind.main": "Campanha principal",
    "run.kind.evaluation": "Avaliação",
    "run.exit_code": " Código de saída: {code}.",
    "run.state": "Estado: {state}.{exit}",
    "run.state.running": "rodando",
    "run.state.done": "concluída",
    "run.state.failed": "falhou",
    "run.state.interrupted": "interrompida",
    "run.progress": (
        "Pares campanha–método concluídos: {pairs} (campanhas por condição: {campaigns}).  "
        "\nTempo decorrido: {seconds} s."
    ),
    "run.manifest_error": "Erro no manifesto da rodada: {error}",
    "run.folder": "Pasta: {folder}",
    "log.tail": "Últimas linhas do log",
    "log.empty": "(log vazio)",
    "resume.header": "3. Retomar uma rodada",
    "resume.none": "Nenhuma rodada interrompida ou com falha para retomar.",
    "resume.intro": (
        "O study-resume continua a rodada da campanha do ponto em que ela parou ou falhou."
    ),
    "resume.button": "Retomar {run}",
    "resume.started": "Retomada de {run} iniciada.",
    "process.exists": "O processo {job} já existe. Escolha outro nome.",
    "process.invalid_name": "Nome de processo inválido: {job}. Use um nome simples, sem barra.",
    "process.refused": "O processo não foi iniciado. {error}",
    "process.log": "{message} O log fica em {log}.",
    "process.running": "O processo está rodando. A tela confere o estado a cada {seconds} s.",
    "process.ok": "O processo terminou sem erro.",
    "process.no_exit": "O processo parou sem código de saída. Veja o log.",
    "process.failed": "O processo falhou com o código {code}. Veja o log.",
    "results.intro": (
        "Avalie a campanha principal. Depois, gere o registro de resultados (A4) e a "
        "declaração de adequação (A5). O HaltSim gera também as expectativas × resultado "
        "(U26) e a avaliação da metodologia, que avalia a pesquisa (metodologia v1.0, Etapa "
        "5 e §3). Antes de gerar, o HaltSim confere a avaliação contra o contrato congelado. "
        "Uma divergência bloqueia a declaração de adequação (metodologia v1.0, §7.4)."
    ),
    "results.files": "Arquivos do registro: A4, A5, expectativas × resultado e metodologia",
    "results.verdict.condition": "Condição: {condition}",
    "results.verdict.selected": (
        "Seleção condicional: {winners}. Candidatos adequados nesta condição: {adequate}."
    ),
    "results.verdict.no_winner": (
        "Seleção condicional: nenhum vencedor. Nenhum candidato é adequado nesta condição."
    ),
    "results.verdict.candidate": "Candidato",
    "results.verdict.state": "Declaração de adequação (A5)",
    "results.verdict.selected_mark": "selecionado",
    "results.verdict.caveats": "Ressalvas:",
    "results.verdict.no_caveats": "nenhuma.",
    "outcome.meets": "atende",
    "outcome.meets_with_tolerance": "atende com tolerância",
    "outcome.fails": "falha",
    "outcome.inconclusive": "inconclusivo",
    "a5.state.adequado_sob_condicoes_avaliadas": "adequado",
    "a5.state.inadequado_sob_condicoes_avaliadas": "inadequado",
    "a5.state.evidencia_insuficiente": "evidência insuficiente",
    "a5.state.incompativel_com_perfil": "incompatível",
    "a5.state.technically_invalid": "sem declaração (falha técnica)",
    "results.tab.a4": "Registro de resultados (A4)",
    "results.tab.a5": "Declaração de adequação (A5)",
    "results.tab.expectations": "Expectativas × resultado (U26)",
    "results.tab.methodology": "Avaliação da metodologia",
    "results.evaluate.header": "Avaliar a campanha principal (início da Etapa 5)",
    "results.evaluate.none": (
        "Nenhuma campanha principal concluída. A avaliação usa só a campanha principal, "
        "porque os dados do piloto não entram na avaliação final. Rode a campanha no passo "
        "{title}."
    ),
    "results.evaluate.run": "Campanha principal a avaliar",
    "results.evaluate.name": "Nome da avaliação",
    "results.evaluate.count": (
        "Número de campanhas: {count}, igual ao do contrato congelado {version} (U14)."
    ),
    "results.evaluate.button": "Rodar avaliação",
    "results.evaluate.refused": "A avaliação não foi iniciada. {error}",
    "results.evaluate.started": "Avaliação {name} iniciada.",
    "results.evaluations": "Avaliações",
    "results.record.header": "Declaração de adequação (A5)",
    "results.record.none": (
        "Não há avaliação concluída. Avalie a campanha principal no passo {title}."
    ),
    "results.record.evaluation": "Avaliação concluída",
    "results.record.frozen": "Contrato congelado da rodada",
    "results.record.folder": "Os quatro arquivos ficam na pasta nova {folder}.",
    "results.record.button": "Gerar registro (A4) e declaração (A5)",
    "results.record.refused": (
        "O registro de resultados (A4) e a declaração de adequação (A5) não foram gerados. {error}"
    ),
    "results.record.done": (
        "Registro de resultados (A4) e declaração de adequação (A5) gerados em {folder}."
    ),
    "results.record.files": "Arquivos gerados em {folder}.",
    "results.record.language": "Os arquivos ficam em português.",
    "reference.intro": (
        "Rode a referência r das condições sem r (referência e suficiência, U01; metodologia "
        "v1.0, §10). Use o r do último estágio que atingiu a meta de precisão. Depois, "
        "confira o Gate 3 e peça a aprovação de uma pessoa."
    ),
    "reference.all": "Todas as condições têm r.",
    "reference.conditions": "Condições",
    "reference.no_conditions": "O estudo não tem condições. Inclua as condições no passo {title}.",
    "reference.condition": "Condição",
    "reference.no_r": "sem r",
    "reference.source": "Fonte de r",
    "reference.run.header": "Rodar referência",
    "reference.missing": "Condições sem r: {conditions}.",
    "reference.run.name": "Nome da rodada de referência",
    "reference.run.button": "Rodar referência",
    "reference.run.exists": "A rodada de referência {name} já existe. Escolha outro nome.",
    "reference.run.refused": "A referência não foi iniciada. {error}",
    "reference.run.started": "Referência {name} iniciada.",
    "reference.runs": "Rodadas de referência",
    "reference.run.title": "Rodada {name}",
    "reference.last_stage": "**Condição {condition}:** último estágio concluído: {stage}.",
    "reference.target_met": "atingida",
    "reference.target_missed": "não atingida",
    "reference.stage": "Estágio",
    "reference.executions": "Execuções",
    "reference.mean": "Média",
    "reference.half_width": "Semi-largura relativa",
    "reference.target": "Meta de precisão",
    "reference.r": "r = {value}, do estágio {stage}.",
    "reference.fill_refused": "O r não foi preenchido. {error}",
    "reference.filled": "r da condição {condition} preenchido em {file}.",
    "reference.stage.preliminary": "preliminar",
    "reference.stage.final": "final",
    "reference.stage.extension": "extensão {number}",
    "contract.intro": (
        "Preencha o contrato de evidência (A3; metodologia v1.0, §7.3): a configuração de "
        "execução e os itens do contrato. Salve e faça a conferência prévia. A referência r "
        "e o Gate 3 ficam no passo {title}."
    ),
    "contract.unsaved": (
        "Há mudanças não salvas. Os valores derivados, os itens do contrato e a conferência "
        "prévia usam o contrato salvo."
    ),
    "contract.saved": "Contrato de evidência (A3) salvo em {file}.",
    "precheck.header": "Conferência prévia",
    "precheck.help": (
        "A conferência prévia mostra as pendências do Gate 3 sem as da referência r. Ela "
        "orienta o preenchimento. A conferência e a aprovação do Gate 3 ficam no passo "
        "{title}."
    ),
    "precheck.button": "Conferir antes da referência",
    "precheck.subject": "A conferência prévia",
    "contract.no_conditions": "O estudo não tem condições. Inclua a primeira condição abaixo.",
    "contract.references": (
        "O valor de r de cada condição vem da referência, no passo {title}. Aqui ele só aparece."
    ),
    "contract.r_missing": "falta: rode no passo {title}",
    "contract.condition_invalid": (
        "A condição {number} não é um objeto: {value}. Remova a condição."
    ),
    "contract.condition": "Condição {number}: {name}",
    "contract.requirements_help": (
        "Em cada requisito, target é a meta m e tolerance é a tolerância t. Com t = m, o "
        "requisito tem limiar único."
    ),
    "requirement.S1": "Taxa de conclusão (S1)",
    "requirement.S2": "Incerteza declarada (S2)",
    "requirement.accuracy": "Exatidão (accuracy)",
    "contract.items": "Itens do contrato fora da configuração de execução",
    "contract.items_help": "As sementes (U08) ficam na seção {section}.",
    "contract.section.scenario": "Cenário e amostragem",
    "contract.section.reference_plan": "Plano da referência",
    "contract.section.conditions": "Condições",
    "contract.section.requirements": "Requisitos de adequação",
    "contract.section.campaigns": "Campanhas e sementes",
    "contract.content_header": "Conteúdo do contrato",
    "contract.conditions_header": "Incluir ou remover condição",
    "contract.add_condition": "Incluir condição",
    "contract.condition_added": "Condição {number} incluída.",
    "contract.condition_to_remove": "Condição a remover",
    "contract.confirm_remove": "Confirmo a remoção da condição, com a referência r dela",
    "contract.remove_condition": "Remover condição",
    "contract.condition_removed": "Condição {number} removida: {name}.",
    "cards.intro": (
        "Inclua uma ficha por método (fichas dos métodos, A2; metodologia v1.0, §7.2). "
        "Salve, confira o Gate 2 e peça a aprovação de uma pessoa."
    ),
    "cards.markdown_help": (
        "Um campo descritivo aceita o texto ou a referência a um Markdown. Exemplo: "
        "methodology/fuel-route/a2-candidatos.md, §4 (decisão D4)."
    ),
    "cards.list": "Fichas",
    "cards.none": "O estudo não tem fichas. Inclua a primeira ficha abaixo.",
    "cards.number": "Nº",
    "cards.state": "Estado",
    "cards.pendings": "{count} pendência(s)",
    "cards.ok": "ok",
    "cards.editing": "Ficha em edição",
    "cards.card": "Ficha",
    "cards.saved": "Ficha {name} salva em {file}.",
    "cards.up": "Subir",
    "cards.down": "Descer",
    "cards.moved": "Ficha {name} movida para a posição {position}.",
    "cards.confirm_remove": "Confirmo a remoção da ficha {name}",
    "cards.remove": "Remover ficha",
    "cards.removed": "Ficha {name} removida.",
    "cards.extra_parameters": (
        "{keys}: não são parâmetros editáveis de {method}. Eles saem da ficha quando você salva."
    ),
    "cards.add_header": "Incluir ficha",
    "cards.new_method": "Método da ficha nova",
    "cards.add": "Incluir ficha",
    "cards.added": "Ficha {number} incluída: {method}.",
    "cards.comparison": "Conjunto de comparação",
    "cards.comparison_help": (
        "Estes métodos rodam na campanha (methods), na ordem das fichas. Os elegíveis "
        "recebem a declaração de adequação. Os comparadores e os não elegíveis ficam só no "
        "registro de resultados (A4)."
    ),
    "cards.excluded_help": (
        "Métodos excluídos (excluded_methods): eles não rodam. O motivo é a justificativa da "
        "compatibilidade preliminar (A2.05)."
    ),
    "cards.reason": "Motivo",
    "cards.no_methods": "Nenhum método roda.",
    "cards.no_excluded": "Nenhum método excluído.",
    "cards.no_answer": "sem resposta",
    "profile.intro": (
        "Preencha o perfil da campanha (A1; metodologia v1.0, §7.1). Salve, confira o Gate 1 "
        "e peça a aprovação de uma pessoa."
    ),
    "profile.saved": "Perfil da campanha (A1) salvo em {file}.",
    "derived.header": "Valores derivados",
    "derived.help": (
        "O HaltSim calcula cada valor pela regra, a partir do registro salvo. A pessoa "
        "confere a regra e as entradas."
    ),
    "derived.invalid": (
        "Os valores derivados precisam de uma configuração de execução válida. {error}"
    ),
    "derived.rule": "Regra",
    "derived.inputs": "Entradas",
    "items.header": "Itens do contrato (U01–U28)",
    "items.help": (
        "Para cada item do contrato: a fonte, o valor atual no registro salvo e as "
        "pendências do Gate 3, inclusive as da referência r."
    ),
    "items.source": "Fonte",
    "items.current": "Valor atual",
    "items.no_pending": "nenhuma",
    "items.to_fill": "a preencher",
    "source.CARD": "ficha do método (A2)",
    "source.EXECUTION": "configuração de execução",
    "source.CODE_RULE": "regra determinística no código",
    "source.PROTOCOL": "contrato (A3)",
    "source.FREEZE": "automático no congelamento",
    "session.no_registry": "A pasta {folder} não tem o arquivo {file}.",
    "session.unreadable": "Não foi possível ler o estudo em {folder}: {error}",
    "session.not_saved": "O registro não foi salvo: {error}",
    "form.justification": "Justificativa",
    "form.type": "Item {id} · Tipo: {kind} · metodologia v1.0, {section}",
    "form.example": "Exemplo do consumo de combustível: {example}",
    "form.choose": "Escolha",
    "form.list_note": "Separe os itens com '{separator}'.",
    "form.item": "Item {number}",
    "form.new_item": "Item novo",
    "type.AUTOMATIC": "automático",
    "type.DERIVED": "derivado",
    "type.DECISION": "decisão",
    "type.FREE_TEXT": "texto livre",
    "choice.candidate": "candidato",
    "choice.fixed_budget_baseline": "referência de orçamento fixo",
    "choice.diagnostic_baseline": "comparador de diagnóstico",
    "choice.compativel": "compatível",
    "choice.incerta": "incerta",
    "choice.incompativel_com_perfil": "incompatível com o perfil",
    "choice.operational_stop": "parada operacional",
    "choice.replay": "replay",
    "choice.nominal": "nominal",
    "choice.heavy_tail": "cauda pesada",
    "choice.day_factor": "fator do dia (dependência)",
    "choice.lhs": "LHS (hipercubo latino)",
    "choice.mc": "Monte Carlo",
    "config.protocol_version": "Versão congelada do contrato",
    "config.master_seed": "Semente mestra",
    "config.label": "Rótulo",
    "config.route_distance_nm": "Distância da rota, NM",
    "config.altitude_range_ft": "Faixa de altitude, ft",
    "config.speed_range_kt": "Faixa de velocidade, kt",
    "config.sampling_method": "Método de amostragem",
    "config.wind_mean_kt": "Média do vento, kt",
    "config.wind_standard_deviation_kt": "Desvio-padrão do vento, kt",
    "config.noise_sigma": "Sigma do ruído",
    "config.preliminary_purpose": "Propósito de semente da referência preliminar",
    "config.final_purpose": "Propósito de semente da referência final",
    "config.preliminary_sample_count": "Execuções da referência preliminar",
    "config.relative_half_width_target": "Semi-largura relativa alvo da referência",
    "config.confidence_level": "Nível de confiança",
    "config.purpose": "Propósito de semente",
    "config.count": "Número de campanhas",
    "config.relative_precision": "Semi-largura relativa alvo ε",
    "config.rate_confidence_level": "Nível de confiança do intervalo de Wilson das taxas",
    "config.mean_confidence_level": "Nível de confiança do intervalo da média",
    "config.target": "Meta m",
    "config.tolerance": "Tolerância t",
    "config.name": "Nome da condição",
    "config.index": "Índice da condição",
    "config.n_max": "Teto",
    "config.kind": "Tipo de condição",
    "config.event_probability": "Probabilidade do evento",
    "config.event_wind_mean_kt": "Média do vento no evento, kt",
    "config.event_wind_standard_deviation_kt": "Desvio-padrão do vento no evento, kt",
    "config.day_factor_sigma": "Sigma do fator do dia",
    "config.block_size": "Tamanho do bloco",
    "config.reference_block_size": "Tamanho do bloco na referência",
    "config.pilot_size": "Tamanho do estágio inicial",
    "config.batch_size": "Tamanho do lote",
    "config.relative_epsilon": "Semi-largura relativa alvo ε",
    "method.relative_magnitude.name": "Magnitude relativa (Flegal–Gong)",
    "method.relative_magnitude.description": (
        "para quando a largura total do intervalo fica pequena em relação à estimativa da média"
    ),
    "method.sts_relative.name": "STS relativo (Dong–Glynn)",
    "method.sts_relative.description": (
        "precisão relativa com lotes padronizados; não exige estimador consistente da variância"
    ),
    "method.chow_robbins.name": "Chow–Robbins",
    "method.chow_robbins.description": (
        "intervalo de largura fixa: estágio inicial e depois uma execução por vez, até a "
        "semi-largura atingir d"
    ),
    "method.steland_chang.name": "Steland–Chang, dois estágios",
    "method.steland_chang.description": (
        "três execuções preliminares estimam a escala; dois estágios principais dimensionam "
        "a amostra"
    ),
    "method.hu_multistage.name": "Hu, multiestágio",
    "method.hu_multistage.description": (
        "estágio inicial e grupos completos até a fronteira acelerada; depois, um complemento final"
    ),
    "method.hu_double_sequential.name": "Hu, duplo sequencial",
    "method.hu_double_sequential.description": (
        "grupos completos até a fronteira acelerada; depois, uma execução por vez"
    ),
    "method.grouped_contrast.name": "Mukhopadhyay–Wang, contrastes por grupo",
    "method.grouped_contrast.description": (
        "estima a variância por contrastes dentro de grupos consecutivos"
    ),
    "method.grouped_variance.name": "Mukhopadhyay–Wang, variância por grupo",
    "method.grouped_variance.description": (
        "estima a variância pela média das variâncias dentro dos grupos"
    ),
    "method.naive_fwci.name": "Naive FWCI",
    "method.naive_fwci.description": (
        "para no primeiro checkpoint em que a semi-largura relativa do intervalo t fica abaixo de ε"
    ),
    "method.confirmed_fwci.name": "Confirmed FWCI",
    "method.confirmed_fwci.description": (
        "como o Naive FWCI, mas exige k_confirm checkpoints consecutivos abaixo de ε"
    ),
    "method.asapy_relative_change.name": "AsaPy-i",
    "method.asapy_relative_change.description": (
        "variante inspirada na AsaPy: para quando a média e o desvio-padrão acumulados ficam "
        "estáveis entre lotes"
    ),
    "method.asapy_basic_stop.name": "Regra disponível na AsaPy (basic_stop)",
    "method.asapy_basic_stop.description": (
        "reimplementação local da regra basic_stop: estabilidade da média e do "
        "desvio-padrão, com comparação estrita"
    ),
    "method.fixed_budget.name": "Orçamento fixo",
    "method.fixed_budget.description": (
        "roda sempre até o orçamento n_max da condição; não usa intervalo"
    ),
    "nav.step_line": "Etapa {stage} · Passo {place} de {size}",
    "nav.next": "Seguir",
    "nav.save_and_next": "Salvar e seguir",
    "nav.opens": "Abre o passo {title}.",
    "nav.current": "Passo aberto",
    "nav.stage_state": "Situação da etapa: {state}.",
    "progress.done": "Passos concluídos",
    "progress.count": "{done} de {size}",
    "form.config_key": "Chave na configuração exportada (a3-config.json): {name}",
    "summary.title": "Resumo: {what}",
    "summary.earlier": "Resumo: {owner}, passos {steps}",
    "summary.sheet": "ficha {name}",
    "summary.empty": "não preenchido",
    "summary.frozen": "Versões congeladas do contrato",
    "summary.main_runs": "Campanhas principais concluídas",
    "summary.evaluations": "Avaliações concluídas",
    "summary.campaign": "campanha principal",
    "gate.confirm": "Confirmo a aprovação do Gate {gate} · {name}",
    "gate.confirm_help": (
        "A aprovação assina a seção {section} salva (SHA-256 {hash}…). Ela grava o seu nome e"
        " a data. Uma mudança na seção invalida a aprovação."
    ),
    "gate.confirm_missing": "Marque a confirmação. Depois, clique em Aprovar Gate {gate}.",
    "pendings.other": "Outras pendências",
    "pendings.open": "Abrir o passo {number}",
    "freeze.what": "O que o congelamento grava",
    "freeze.confirm_help": (
        "O congelamento grava a pasta nova congelado/{folder}/. Nada é sobrescrito."
    ),
    "campaign.confirm": "Confirmo a campanha principal sobre o contrato congelado",
    "cards.none_here": "O estudo não tem fichas. Inclua a primeira ficha no passo {title}.",
    "substep.profile.decision": "Decisão apoiada, estimando e unidade amostral",
    "substep.profile.condition": "Condição da campanha",
    "substep.profile.quality": "Meta de qualidade e consequências da parada",
    "substep.profile.budget": "Orçamento, teto e limites de domínio",
    "substep.profile.gate": "Gate 1 · perfil suficiente",
    "substep.cards.list": "Fichas dos métodos",
    "substep.cards.identity": "Identificação, papel e objetivo",
    "substep.cards.parameters": "Parâmetros, compatibilidade e elegibilidade",
    "substep.cards.family": "Família, pressupostos, garantia e riscos",
    "substep.cards.gate": "Conjunto de comparação e Gate 2",
    "substep.contract.items": "Itens do contrato fora da configuração",
    "substep.reference.r": "Referência r",
    "substep.reference.gate": "Gate 3 · contrato congelável",
    "substep.campaign.pilot": "Piloto (opcional)",
    "substep.campaign.main": "Campanha principal",
    "substep.results.evaluate": "Avaliar a campanha principal",
    "substep.profile.decision.intro": (
        "Diga qual decisão a campanha apoia, o que ela estima e o que é uma amostra."
    ),
    "substep.profile.condition.intro": (
        "Descreva a condição da campanha e escolha o modo de avaliação."
    ),
    "substep.profile.quality.intro": (
        "Defina a meta de qualidade e o que acontece quando a campanha para."
    ),
    "substep.profile.budget.intro": (
        "Defina o orçamento, o teto e os limites de domínio da campanha."
    ),
    "substep.profile.gate.intro": (
        "Confira as pendências do Gate 1 e peça a aprovação de uma pessoa."
    ),
    "substep.cards.list.intro": (
        "Inclua uma ficha por método e escolha a ficha que você vai editar."
    ),
    "substep.cards.identity.intro": (
        "Identifique o método da ficha, o papel dele e o objetivo terminal."
    ),
    "substep.cards.parameters.intro": (
        "Informe os parâmetros, a compatibilidade preliminar e a elegibilidade para a "
        "declaração de adequação."
    ),
    "substep.cards.family.intro": (
        "Registre a família, os pressupostos, a garantia declarada e os riscos conhecidos."
    ),
    "substep.cards.gate.intro": (
        "Confira o conjunto de comparação e as pendências do Gate 2. Depois, peça a aprovação"
        " de uma pessoa."
    ),
    "substep.contract.scenario.intro": "Defina o cenário sintético e o método de amostragem.",
    "substep.contract.reference_plan.intro": (
        "Defina como o HaltSim roda a referência r de cada condição."
    ),
    "substep.contract.conditions.intro": (
        "Defina as condições que a campanha avalia, com o teto de cada uma."
    ),
    "substep.contract.requirements.intro": (
        "Defina a meta m e a tolerância t de cada requisito de adequação."
    ),
    "substep.contract.campaigns.intro": (
        "Defina a versão do contrato, as sementes e o número de campanhas."
    ),
    "substep.contract.items.intro": (
        "Preencha os itens do contrato que a configuração de execução não guarda."
    ),
    "substep.contract.precheck.intro": (
        "Confira os valores derivados, os itens do contrato e as pendências antes da referência r."
    ),
    "substep.reference.r.intro": (
        "Rode a referência r das condições sem r. Use o r do último estágio que atingiu a "
        "meta de precisão."
    ),
    "substep.reference.gate.intro": (
        "Confira as pendências do Gate 3 e peça a aprovação de uma pessoa."
    ),
    "substep.freeze.intro": (
        "Congele o contrato de evidência numa pasta nova, antes da campanha principal."
    ),
    "substep.campaign.pilot.intro": (
        "Se quiser, rode uma rodada piloto exploratória sobre o contrato congelado."
    ),
    "substep.campaign.main.intro": (
        "Rode a campanha principal sobre o contrato congelado e acompanhe as rodadas."
    ),
    "substep.results.evaluate.intro": (
        "Avalie a campanha principal concluída contra o contrato congelado."
    ),
    "substep.results.declaration.intro": (
        "Gere o registro de resultados (A4) e a declaração de adequação (A5) da avaliação."
    ),
}
