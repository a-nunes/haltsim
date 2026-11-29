"""Interface texts in Brazilian Portuguese, with the terms of the dissertation."""

MESSAGES = {
    "app.name": "HaltSim",
    "app.subtitle": "ambiente sintético de avaliação",
    "app.local_only": "Protótipo local. Ele roda só nesta máquina.",
    "app.version": "Versão do protótipo: {version}",
    "nav.language": "Idioma",
    "nav.open_study": "Estudo aberto: {name}",
    "nav.unreadable": "O estudo aberto não pode ser lido. O item Início mostra o erro.",
    "nav.back": "Voltar",
    "nav.home": "HaltSim",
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
    "screen.home": "Início",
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
    "session.no_study": "Nenhum estudo aberto. Abra ou copie um estudo em {title}.",
    "start.intro": (
        "O HaltSim aplica a metodologia para escolher critérios de parada de campanhas Monte Carlo."
    ),
    "start.stages": "As cinco etapas de um estudo",
    "start.resume.title": "Continuar de onde parou",
    "start.resume.go": "Continuar",
    "start.place": "{stage} · Passo {place} de {size}",
    "start.step": "Etapa {stage} · passo {place} de {size}",
    "start.all_done": "Todas as etapas concluídas",
    "start.dots": "{done} de {total} etapas concluídas",
    "start.begin": "Começar",
    "start.action.open.title": "Abrir outro estudo",
    "start.action.open.text": "Escolha um estudo salvo na pasta de trabalho.",
    "start.action.new.title": "Começar um estudo novo",
    "start.action.new.text": "Crie um estudo vazio e preencha as cinco etapas.",
    "start.action.copy.title": "Copiar um exemplo",
    "start.action.copy.text": "Comece de uma cópia de um estudo pronto. O exemplo não muda.",
    "path.label": "Caminho para começar",
    "path.step.1": "O que você quer fazer",
    "path.step.2": "Escolher",
    "path.step.3": "Confirmar",
    "path.next": "Continuar",
    "path.confirm.title": "Confirmar",
    "path.confirm.folder": "Pasta: {folder}",
    "path.confirm.opens_at": "O estudo abre no passo {title}.",
    "open.title": "Escolher um estudo",
    "open.intro": "Os estudos ficam na pasta de trabalho {folder}. Escolha um estudo da lista.",
    "open.empty": (
        "A pasta de trabalho ainda não tem estudos. Volte e comece um estudo novo ou copie um "
        "exemplo."
    ),
    "open.choose": "Escolher",
    "open.chosen": "Escolhido",
    "open.changed": "alterado em {date}",
    "open.unreadable": "Este estudo não pode ser lido.",
    "open.outside": "Abrir uma pasta fora da pasta de trabalho",
    "open.outside_hint": "/caminho/da/pasta",
    "open.outside_choose": "Escolher esta pasta",
    "open.confirm.intro": "O HaltSim abre este estudo. Nada no estudo muda.",
    "open.confirm.go": "Abrir estudo",
    "new.title": "Dar um nome ao estudo",
    "new.intro": "O nome do estudo é o nome da pasta dele. A pasta fica em {folder}.",
    "new.name": "Nome do estudo",
    "new.name_help": "Use letras sem acento, números, hífen ou sublinhado. Não use espaço.",
    "new.confirm.intro": "O HaltSim cria um estudo vazio nesta pasta.",
    "new.confirm.go": "Criar estudo",
    "name.empty": "Informe o nome do estudo.",
    "name.unsafe": (
        "O nome {name} tem caracteres que não podem ser usados. Use letras sem acento, "
        "números, hífen ou sublinhado."
    ),
    "name.taken": "A pasta {name} já existe. Escolha outro nome.",
    "copy.title": "Escolher um exemplo",
    "copy.intro": "Escolha um exemplo. Depois dê um nome à cópia.",
    "copy.name": "Nome da cópia",
    "copy.none": "A pasta {folder} não tem exemplos que o HaltSim consiga ler.",
    "copy.confirm.intro": (
        "O HaltSim copia o exemplo {example} para esta pasta. O exemplo não muda."
    ),
    "copy.confirm.opens": "A cópia abre no primeiro passo que não está concluído.",
    "copy.confirm.go": "Copiar exemplo",
    "example.demo.name": "Estudo de demonstração",
    "example.demo.text": (
        "Um estudo pequeno, com 4 métodos. O plano completo roda em menos de 1 minuto."
    ),
    "example.fuel.name": "Consumo de combustível",
    "example.fuel.text": "O cenário 01 da dissertação, com o consumo de combustível sintético.",
    "example.other.text": "Exemplo do arquivo {file}.",
    "study.close": "Fechar estudo",
    "study.closed": "Estudo fechado: {name}.",
    "study.opened": "Estudo aberto: {name}.",
    "study.created": "Estudo criado: {name}.",
    "study.folder": "Pasta do estudo",
    "study.folder_missing": "Informe a pasta do estudo.",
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
    "frozen.details": "Contrato congelado {version}: SHA-256 e configuração",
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
    "resume.header": "Retomar uma rodada",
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
    "process.busy": "Espere o fim de {runs}. O botão volta quando o processo termina.",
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
    "outcome.meets_with_tolerance": "atende com ressalva",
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
    "results.evaluate.done": (
        "A avaliação {name} terminou. Gere o registro de resultados (A4) e a declaração de "
        "adequação (A5) no passo {title}."
    ),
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
        "A condição {number} está num formato que o HaltSim não lê. Remova a condição."
    ),
    "contract.condition": "Condição {number}: {name}",
    "contract.requirements_help": (
        "Cada requisito de adequação é julgado por uma taxa: a fração das campanhas em que o "
        "evento ocorre. Dê a meta m e o limite tolerado τ de cada um. Com τ igual a m, o requisito "
        "tem limiar único."
    ),
    "requirement.S1": "Taxa de conclusão",
    "requirement.S2": "Incerteza declarada",
    "requirement.accuracy": "Exatidão",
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
        "docs/metodologia-experimental-v1.0.md, §7.2."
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
    "cards.moved": "Ficha {name} movida para a posição {position}.",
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
    "session.unreadable": (
        "O estudo em {folder} não pode ser lido. O arquivo {file} está danificado ou foi gravado "
        "por outra versão do HaltSim."
    ),
    "session.not_saved": (
        "O registro não foi salvo, porque o HaltSim recusou o conteúdo da seção. Recarregue a "
        "página e tente de novo."
    ),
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
    "choice.heavy_tail": "cauda longa",
    "choice.day_factor": "fator do dia (dependência)",
    "choice.lhs": "LHS (hipercubo latino)",
    "choice.mc": "Monte Carlo",
    "config.protocol_version": "Versão congelada do contrato",
    "config.master_seed": "Semente mestra",
    "config.label": "Rótulo",
    "config.route_distance_nm": "Distância da rota (NM)",
    "config.altitude_range_ft": "Faixa de altitude (ft)",
    "config.speed_range_kt": "Faixa de velocidade (kt)",
    "config.sampling_method": "Método de amostragem",
    "config.wind_mean_kt": "Média do vento (kt)",
    "config.wind_standard_deviation_kt": "Desvio-padrão do vento (kt)",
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
    "config.tolerance": "Limite tolerado τ",
    "config.name": "Nome da condição",
    "config.index": "Índice da condição",
    "config.n_max": "Teto",
    "config.kind": "Tipo de condição",
    "config.event_probability": "Probabilidade do evento",
    "config.event_wind_mean_kt": "Média do vento no evento (kt)",
    "config.event_wind_standard_deviation_kt": "Desvio-padrão do vento no evento (kt)",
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
        "Defina a meta m e o limite tolerado τ de cada requisito de adequação."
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
    "state.waiting": "aguarda a etapa {stage}",
    "nav.help": "Ajuda: metodologia",
    "nav.help_tip": "Abre o texto completo da metodologia v1.0, com um índice das seções.",
    "nav.save_draft": "Salvar rascunho",
    "nav.draft_help": (
        "Salva as mudanças deste passo sem conferir os campos obrigatórios. O passo continua "
        "aberto."
    ),
    "nav.blocked": (
        "O passo não foi salvo. Preencha os campos obrigatórios abaixo. Para guardar o que já "
        "escreveu, use Salvar rascunho."
    ),
    "help.title": "Ajuda: metodologia",
    "help.language": "O texto da metodologia está em português.",
    "help.intro": (
        "Este é o texto completo da metodologia v1.0, o documento "
        "docs/metodologia-experimental-v1.0.md do repositório. Escolha uma seção no índice."
    ),
    "help.index": "Índice das seções",
    "help.choose": "Escolha uma seção",
    "help.missing": "O arquivo da metodologia não foi encontrado: {path}.",
    "help.back": "Voltar a {title}",
    "help.preamble": "Apresentação do documento",
    "pendings.where": "Item {item} · metodologia v1.0, {section}",
    "pendings.detail": "Detalhe técnico: `{detail}`",
    "form.optional": "(opcional)",
    "form.required_note": "Os campos com * são obrigatórios.",
    "form.missing_field": "Falta preencher o campo {field}.",
    "form.missing_part": "Falta preencher {part} em {field}.",
    "form.missing_reason": "Falta a justificativa de {field}.",
    "form.range_lower": "Mínimo",
    "form.range_upper": "Máximo",
    "form.code_only": "Código: `{code}`. Sem valor, o procedimento usa o valor padrão.",
    "form.no_items": "Nenhum item até agora",
    "gaps.missing": "Falta preencher: {names}.",
    "gaps.invalid": "Corrija o valor de: {names}.",
    "gaps.no_conditions": "Inclua pelo menos uma condição.",
    "gaps.missing_in": "{group}: falta preencher {names}.",
    "gaps.invalid_in": "{group}: corrija o valor de {names}.",
    "gaps.condition": "Condição {number}",
    "gaps.sheet": "Ficha {name}",
    "gaps.open": "Preencha no passo {number}.",
    "derived.incomplete": (
        "Os valores derivados precisam da configuração de execução completa. Faltam os valores "
        "abaixo."
    ),
    "derived.refused": (
        "Os valores derivados não podem ser calculados, porque o HaltSim recusou um valor da "
        "configuração de execução. A conferência prévia, abaixo, diz o que corrigir."
    ),
    "items.incomplete": (
        "A configuração de execução está incompleta. A conferência prévia, abaixo, diz o que falta."
    ),
    "reference.incomplete": (
        "A referência roda sobre a configuração de execução completa. Antes, preencha os valores "
        "abaixo."
    ),
    "config.scenario_kind": "Tipo de cenário",
    "config.response": "Saída do engajamento",
    "config.rcs_range_m2": "Faixa da seção reta radar (RCS), m²",
    "config.n_min": "Tamanho mínimo",
    "config.k_confirm": "Confirmações consecutivas",
    "config.asapy_threshold": "Limiar da AsaPy",
    "choice.route": "consumo de combustível",
    "choice.engagement": "engajamento ar-ar",
    "choice.radar": "detecção radar",
    "choice.first_miss_m": "erro do 1º míssil (m)",
    "choice.time_to_kill_s": "tempo até o abate (s)",
    "contract.scenario_kind_first": (
        "Escolha o tipo de cenário. Depois, o formulário mostra só os campos desse tipo."
    ),
    "contract.nominal_only": (
        "Este tipo de cenário aceita só a condição nominal. As condições adversas existem só no "
        "consumo de combustível."
    ),
    "contract.no_adverse": "O estudo não tem condição adversa. O item fica vazio.",
    "cards.no_method": "sem método",
    "cards.no_pendings": "sem pendências",
    "cards.edit": "Editar",
    "cards.edit_help": "Abre a ficha {name} no passo {title}.",
    "cards.move_up": "Subir a ficha {name}",
    "cards.move_down": "Descer a ficha {name}",
    "cards.remove_title": "Remover a ficha?",
    "cards.remove_question": (
        "Tem certeza? A ficha {name} sai do estudo, com todos os campos dela. Esta ação não pode "
        "ser desfeita."
    ),
    "cards.remove_confirm": "Remover",
    "common.cancel": "Cancelar",
    "requirement.S1.help": (
        "Fração das campanhas em que o critério para pela própria regra até o teto, sem "
        "n_max_reached e sem orçamento insuficiente. Exemplo da demonstração: meta e limite "
        "tolerado de 0,9, um limiar único. Código: `{code}`."
    ),
    "requirement.S2.help": (
        "Fração das campanhas com intervalo final e semi-largura h ≤ d·(1+ε) (metodologia v1.0, "
        "§5.4). Exemplo da demonstração: meta e limite tolerado de 0,9. Código: `{code}`."
    ),
    "requirement.accuracy.help": (
        "Fração das campanhas em que a média final fica a até d da referência: |x̄ − r| ≤ d. "
        "Exemplo da demonstração: meta 0,95 e limite tolerado 0,85. Código: `{code}`."
    ),
    "gate.refused_pendings": (
        "O Gate {gate} não foi aprovado, porque ainda tem {count} pendência(s). Resolva as "
        "pendências acima e aprove de novo."
    ),
    "study.folder_exists": "A pasta {folder} já existe. Escolha uma pasta nova.",
    "config.protocol_version.help": (
        "Nome da versão do contrato que o congelamento grava (U25). Use um nome novo a cada versão "
        "congelada. Exemplo da demonstração: demonstracao-v1. Código: `{code}`."
    ),
    "config.master_seed.help": (
        "Número inteiro que gera todas as sementes do estudo. A referência e as campanhas derivam "
        "dele os seus fluxos de números aleatórios. Não mude o número depois do congelamento. "
        "Exemplo da demonstração: 20261008. Código: `{code}`."
    ),
    "config.scenario_kind.help": (
        "O modelo sintético que gera cada execução: consumo de combustível, engajamento ar-ar ou "
        "detecção radar. O tipo define os campos seguintes e as condições aceitas. Exemplo da "
        "demonstração: consumo de combustível. Código: `{code}`."
    ),
    "config.label.help": (
        "Nome curto do modelo do cenário. Ele fica gravado nos resultados. Exemplo da "
        "demonstração: synthetic-route-model-v1. Código: `{code}`."
    ),
    "config.route_distance_nm.help": (
        "Distância da rota de cada voo, em milhas náuticas. Ela é a mesma em todas as execuções. "
        "Exemplo da demonstração: 150. Código: `{code}`."
    ),
    "config.altitude_range_ft.help": (
        "Faixa da altitude de cruzeiro sorteada em cada execução, em pés. Dê o mínimo e o máximo; "
        "o mínimo fica abaixo do máximo. Exemplo da demonstração: 10.000 a 35.000. Código: "
        "`{code}`."
    ),
    "config.speed_range_kt.help": (
        "Faixa da velocidade sorteada em cada execução, em nós. Dê o mínimo e o máximo. Exemplo da "
        "demonstração: 350 a 550. Código: `{code}`."
    ),
    "config.sampling_method.help": (
        "Como o HaltSim sorteia as entradas dentro das faixas: Monte Carlo simples ou hipercubo "
        "latino (LHS). Exemplo da demonstração: Monte Carlo. Código: `{code}`."
    ),
    "config.wind_mean_kt.help": (
        "Média do vento da condição nominal, em nós. O vento segue uma distribuição normal. "
        "Exemplo da demonstração: 0. Código: `{code}`."
    ),
    "config.wind_standard_deviation_kt.help": (
        "Desvio-padrão do vento da condição nominal, em nós. Exemplo da demonstração: 20. Código: "
        "`{code}`."
    ),
    "config.noise_sigma.help": (
        "Desvio-padrão do ruído lognormal da resposta. Ele representa a variação que o modelo não "
        "explica. Exemplo da demonstração: 0,03. Código: `{code}`."
    ),
    "config.response.help": (
        "A saída do engajamento que a campanha estima: o erro do 1º míssil, em metros, ou o tempo "
        "até o abate, em segundos. Cada saída tem a sua referência. Exemplo das rodadas finais: "
        "erro do 1º míssil. Código: `{code}`."
    ),
    "config.rcs_range_m2.help": (
        "Faixa da seção reta radar (RCS) do alvo, sorteada em cada execução, em metros quadrados. "
        "Dê o mínimo e o máximo. Exemplo das rodadas finais: 1 a 10. Código: `{code}`."
    ),
    "config.preliminary_purpose.help": (
        "Número do fluxo de sementes da referência preliminar. Use um número que nenhuma outra "
        "rodada do estudo usa. Exemplo da demonstração: 10. Código: `{code}`."
    ),
    "config.final_purpose.help": (
        "Número do fluxo de sementes da referência final. Ele é diferente do número da preliminar "
        "e do número da campanha. Exemplo da demonstração: 11. Código: `{code}`."
    ),
    "config.preliminary_sample_count.help": (
        "Execuções da rodada preliminar da referência. Com elas, o HaltSim calcula o tamanho da "
        "referência final. Exemplo da demonstração: 1.000; nas rodadas finais, 10.000. Código: "
        "`{code}`."
    ),
    "config.relative_half_width_target.help": (
        "Meta de precisão da referência r: a semi-largura do intervalo dividida pela média. A "
        "referência precisa ser mais precisa que a semi-largura alvo dos critérios (metodologia "
        "v1.0, §10). Exemplo da demonstração: 0,002; nas rodadas finais, 0,001. Código: `{code}`."
    ),
    "config.confidence_level.help": (
        "Nível de confiança do intervalo, entre 0 e 1. Exemplo da demonstração: 0,99 no plano da "
        "referência e 0,95 nos métodos. Código: `{code}`."
    ),
    "config.purpose.help": (
        "Número do fluxo de sementes da campanha principal. Use um número que nenhuma rodada "
        "anterior usou (sementes, U08). Exemplo da demonstração: 12. Código: `{code}`."
    ),
    "config.count.help": (
        "Número de campanhas de cada método em cada condição (U14). A conferência prévia confere a "
        "regra do intervalo de Wilson (metodologia v1.0, §10). Exemplo da demonstração: 200; nas "
        "rodadas finais, 2.540. Código: `{code}`."
    ),
    "config.relative_precision.help": (
        "Semi-largura relativa alvo ε. A semi-largura alvo de cada condição é d = ε·r. Escolha ε "
        "antes da rodada, a partir da meta de qualidade do perfil. Exemplo da demonstração: 0,04; "
        "nas rodadas finais, 0,02 no combustível. Código: `{code}`."
    ),
    "config.rate_confidence_level.help": (
        "Nível de confiança do intervalo de Wilson que julga cada taxa: conclusão, incerteza "
        "declarada e exatidão. Exemplo da demonstração: 0,95. Código: `{code}`."
    ),
    "config.mean_confidence_level.help": (
        "Nível de confiança do intervalo t das médias de custo e de erro. Exemplo da demonstração: "
        "0,95. Código: `{code}`."
    ),
    "config.target.help": (
        "Meta m: a fração das campanhas em que o evento precisa ocorrer. Exemplo da demonstração: "
        "0,95 na exatidão. Código: `{code}`."
    ),
    "config.tolerance.help": (
        'Limite tolerado τ: entre τ e m, o resultado é "atende com ressalva". O limite tolerado '
        "não passa da meta. Com τ igual a m, o limiar é único. Exemplo da demonstração: 0,85 na "
        "exatidão e 0,9 nas outras taxas. Código: `{code}`."
    ),
    "config.name.help": (
        "Nome curto da condição. Ele aparece nos resultados e nas expectativas prévias. Exemplo da "
        "demonstração: nominal. Código: `{code}`."
    ),
    "config.index.help": (
        "Número inteiro da condição no fluxo de sementes. Cada condição tem um número diferente. "
        "Exemplo da demonstração: 0. Código: `{code}`."
    ),
    "config.n_max.help": (
        "Teto de execuções de uma campanha nesta condição (n_max). Sem parada até o teto, a "
        "campanha recebe n_max_reached. Exemplo da demonstração: 150. Código: `{code}`."
    ),
    "config.kind.help": (
        "O modelo da condição: nominal, cauda longa ou fator do dia (dependência). Uma condição "
        "adversa testa um pressuposto dos critérios. Exemplo da demonstração: nominal. Código: "
        "`{code}`."
    ),
    "config.event_probability.help": (
        "Probabilidade de um evento de vento forte em cada execução, na condição de cauda longa. "
        "Exemplo das rodadas finais: 0,05. Código: `{code}`."
    ),
    "config.event_wind_mean_kt.help": (
        "Média do vento no evento, em nós. Um valor negativo é vento de proa. Exemplo das rodadas "
        "finais: −200. Código: `{code}`."
    ),
    "config.event_wind_standard_deviation_kt.help": (
        "Desvio-padrão do vento no evento, em nós. Exemplo das rodadas finais: 30. Código: "
        "`{code}`."
    ),
    "config.day_factor_sigma.help": (
        "Desvio-padrão do fator do dia lognormal, comum às execuções de um bloco, na condição de "
        "dependência. Exemplo das rodadas finais: 0,05. Código: `{code}`."
    ),
    "config.block_size.help": (
        "Execuções que dividem o mesmo fator do dia na campanha. Exemplo das rodadas finais: 25. "
        "Código: `{code}`."
    ),
    "config.reference_block_size.help": (
        "Execuções por fator do dia na referência. Use 1: cada execução da referência sorteia o "
        "seu fator (metodologia v1.0, §10). Exemplo das rodadas finais: 1. Código: `{code}`."
    ),
    "config.pilot_size.help": (
        "Execuções do estágio inicial do procedimento, antes da primeira decisão. Exemplo da "
        "demonstração: 50 no Chow–Robbins. Código: `{code}`."
    ),
    "config.batch_size.help": (
        "Execuções acumuladas entre dois checkpoints. Exemplo da demonstração: 5. Código: `{code}`."
    ),
    "config.relative_epsilon.help": (
        "Semi-largura relativa alvo ε do critério: ele para quando h ≤ ε·x̄. Exemplo da "
        "demonstração: 0,04. Código: `{code}`."
    ),
    "config.n_min.help": (
        "Execuções antes do primeiro checkpoint em que o critério pode parar. Exemplo da "
        "demonstração: 50. Código: `{code}`."
    ),
    "config.k_confirm.help": (
        "Checkpoints consecutivos com a precisão atendida antes da parada. O contador volta a zero "
        "quando a precisão falha. Exemplo das rodadas finais: 2. Código: `{code}`."
    ),
    "config.asapy_threshold.help": (
        "Limiar das variações relativas da média e do desvio-padrão entre dois checkpoints. "
        "Exemplo da demonstração: 0,02. Código: `{code}`."
    ),
}
