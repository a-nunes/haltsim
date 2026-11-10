"""Interface texts in Brazilian Portuguese, with the terms of the dissertation."""

MESSAGES = {
    "app.name": "HaltSim",
    "app.subtitle": "ambiente sintético de avaliação",
    "app.local_only": "Protótipo local. Ele roda só nesta máquina.",
    "app.version": "Versão do protótipo: {version}",
    "nav.label": "Telas",
    "nav.language": "Idioma",
    "nav.open_study": "Estudo aberto: {name}",
    "nav.unreadable": "O estudo aberto não pode ser lido. A tela Estudo mostra o erro.",
    "nav.back": "Voltar: {title}",
    "nav.forward": "Seguir: {title}",
    "nav.progress": "Progresso do estudo",
    "nav.before_stages": "Antes das etapas",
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
    "progress.step": "Tela",
    "progress.stage": "Etapa",
    "progress.state": "Situação",
    "progress.next": "Próximo passo: {title} ({stage}).",
    "progress.go": "Ir para {title}",
    "progress.complete": (
        "Todas as etapas estão concluídas. A declaração de adequação está na tela {title}."
    ),
    "session.no_study": "Nenhum estudo aberto. Abra ou copie um estudo na tela {title}.",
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
    "gate.title": "Gate {gate}: {name}",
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
    "gate.approver_help": "Digite o nome e tecle Enter. Depois, o botão de aprovar fica ativo.",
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
        "do protocolo (U25) na tela {title}."
    ),
    "freeze.new_version": (
        "Este estudo já tem uma versão congelada. Uma versão nova exige uma entrada nova no "
        "U27 (data, mudança, motivo e decisão) e uma nova aprovação do Gate 3."
    ),
    "freeze.folder": "Pasta nova, dentro de congelado/",
    "freeze.folder_help": "A pasta congelado/ fica em {folder}.",
    "freeze.gate": "  - Gate {gate} ({name}): {state}",
    "freeze.summary": (
        "**Confira o que você congela.**\n\n"
        "- Contrato de evidência (A3), versão do protocolo (U25): **{version}**.\n"
        "- Aprovações dos Gates:\n{gates}\n"
        "- O congelamento grava a pasta nova congelado/{folder}/ com a configuração congelada "
        "(a3-config.json), o A1, o A2 e o A3 em Markdown e o manifesto com os SHA-256.\n\n"
        "Nada é sobrescrito. Depois do congelamento, a campanha principal usa só esta versão."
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
        "**Confira o que você roda.**\n\n"
        "- {campaigns} campanhas por condição × {methods} método(s) × {conditions} condição(ões) "
        "(U14).\n"
        "- Contrato de evidência congelado: versão **{version}**.\n"
        "- A rodada grava a pasta nova rodadas/{folder}/. Nada é sobrescrito."
    ),
    "campaign.completed": "Este estudo já tem uma campanha principal concluída: {runs}.",
    "campaign.another": "Rodar outra campanha principal",
    "campaign.button": "Rodar campanha principal",
    "reference.use": "Usar este r",
    "reference.in_use": "O contrato já usa este r na condição {condition}.",
}
