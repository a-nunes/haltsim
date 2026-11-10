"""Interface texts in English.

The English terms are provisional until the author validates them against the survey and
the SIGE 2026 paper. A missing key falls back to Portuguese.
"""

MESSAGES = {
    "app.name": "HaltSim",
    "app.subtitle": "synthetic evaluation environment",
    "app.local_only": "Local prototype. It runs only on this machine.",
    "app.version": "Prototype version: {version}",
    "nav.label": "Screens",
    "nav.language": "Language",
    "nav.open_study": "Open study: {name}",
    "nav.unreadable": "The open study cannot be read. The Study screen shows the error.",
    "nav.back": "Back: {title}",
    "nav.forward": "Next: {title}",
    "nav.progress": "Study progress",
    "nav.before_stages": "Before the stages",
    "stage.short": "Stage {number}",
    "stage.1": "Characterize the campaign",
    "stage.2": "Classify the methods",
    "stage.3": "Prepare the contract",
    "stage.4": "Run the evaluation",
    "stage.5": "Record the results and declare adequacy",
    "screen.study": "Study",
    "screen.profile": "Campaign profile",
    "screen.cards": "Method cards",
    "screen.contract": "Evidence contract",
    "screen.reference": "Reference",
    "screen.freeze": "Contract freeze",
    "screen.campaign": "Pilot and main campaign",
    "screen.results": "Results and adequacy declaration",
    "state.done": "done",
    "state.pending": "pending",
    "state.attention": "needs review",
    "progress.step": "Screen",
    "progress.stage": "Stage",
    "progress.state": "Status",
    "progress.next": "Next step: {title} ({stage}).",
    "progress.go": "Go to {title}",
    "progress.complete": "Every stage is done. The adequacy declaration is on the {title} screen.",
    "session.no_study": "No study is open. Open or copy a study on the {title} screen.",
    "study.intro": (
        "HaltSim is a synthetic evaluation environment. It applies the methodology to "
        "choose stopping criteria for Monte Carlo campaigns."
    ),
    "study.stages": "A study goes through five stages:",
    "study.copy_demo": "Copy the demonstration study",
    "study.copy_demo_help": (
        "The copy goes into a new folder inside {folder}. No study is overwritten."
    ),
    "study.list": "Studies in the work folder",
    "study.list_empty": "The work folder has no studies yet.",
    "study.other_options": "Other options",
    "study.switch": "Open, create or copy another study",
    "study.close": "Close study",
    "study.closed": "Study closed: {name}.",
    "study.opened": "Study opened: {name}.",
    "study.created": "Study created: {name}.",
    "study.open_path": "Open by folder",
    "study.folder": "Study folder",
    "study.folder_missing": "Enter the study folder.",
    "study.open": "Open",
    "study.new": "Create an empty study",
    "study.new_folder": "New folder",
    "study.new_folder_missing": "Enter the new folder.",
    "study.create_empty": "Create empty study",
    "study.copy_example": "Copy an example",
    "study.example": "Example",
    "study.example.demo": "Demonstration study",
    "study.example.fuel": "Fuel consumption",
    "study.copy_folder": "New work folder",
    "study.copy": "Copy example",
    "section.a1": "campaign profile (A1)",
    "section.a2": "method cards (A2)",
    "section.a3": "evidence contract (A3)",
    "gate.title": "Gate {gate}: {name}",
    "gate.1.name": "sufficient profile",
    "gate.1.question": "is the profile enough to choose the methods?",
    "gate.2.name": "comparability and eligibility",
    "gate.2.question": (
        "do the candidates have a defined role and eligibility, and are they comparable?"
    ),
    "gate.3.name": "freezable contract",
    "gate.3.question": "is the contract complete, without depending on results?",
    "gate.question": "Question: {question}",
    "gate.unsaved": (
        "There are unsaved changes. The check and the approval use the saved version of the "
        "{section} section. Save before you approve."
    ),
    "gate.summary": (
        "**Check what you approve.**\n\n"
        "- Gate {gate}: {name}.\n"
        "- Question: {question}\n"
        "- Signed section: {section}, as saved.\n"
        "- SHA-256 of the saved section: `{hash}`.\n\n"
        "The approval records your name, the date and the full SHA-256. "
        "A change in the section invalidates the approval."
    ),
    "gate.approver": "Approver name",
    "gate.approver_help": "Type the name and press Enter. Then the approve button turns on.",
    "gate.approve": "Approve Gate {gate}",
    "gate.approved": "Gate {gate} approved by {approver}. Section SHA-256: {hash}.",
    "gate.absent": "Gate {gate} approval: {state}. No person approved Gate {gate}.",
    "gate.valid": (
        "Gate {gate} approval: {state}. {approver} approved it on {when}. Signed section: "
        "{section}, SHA-256 `{hash}`."
    ),
    "gate.invalid": (
        "Gate {gate} approval: {state}. The {section} section changed after the approval by "
        "{approver} on {when}. Check it and approve again."
    ),
    "freeze.header": "Freeze",
    "freeze.already": (
        "Version {version} is already frozen. To freeze a new version, change the protocol "
        "version (U25) on the {title} screen."
    ),
    "freeze.new_version": (
        "This study already has a frozen version. A new version needs a new U27 entry (date, "
        "change, reason and decision) and a new Gate 3 approval."
    ),
    "freeze.folder": "New folder, inside congelado/",
    "freeze.folder_help": "The congelado/ folder is in {folder}.",
    "freeze.gate": "  - Gate {gate} ({name}): {state}",
    "freeze.summary": (
        "**Check what you freeze.**\n\n"
        "- Evidence contract (A3), protocol version (U25): **{version}**.\n"
        "- Gate approvals:\n{gates}\n"
        "- The freeze writes the new folder congelado/{folder}/ with the frozen configuration "
        "(a3-config.json), A1, A2 and A3 in Markdown and the manifest with the SHA-256 "
        "hashes.\n\n"
        "Nothing is overwritten. After the freeze, the main campaign uses only this version."
    ),
    "freeze.confirm": "I confirm the freeze of the evidence contract at version {version}.",
    "freeze.button": "Freeze",
    "freeze.refused": "The evidence contract was not frozen. {error}",
    "freeze.done": "Evidence contract version {version} frozen in congelado/{folder}.",
    "campaign.intro": (
        "The main campaign runs study-campaign on the frozen configuration "
        "(v1.0, Stage 4, main campaign)."
    ),
    "campaign.summary": (
        "**Check what you run.**\n\n"
        "- {campaigns} campaigns per condition × {methods} method(s) × {conditions} condition(s) "
        "(U14).\n"
        "- Frozen evidence contract: version **{version}**.\n"
        "- The run writes the new folder rodadas/{folder}/. Nothing is overwritten."
    ),
    "campaign.completed": "This study already has a completed main campaign: {runs}.",
    "campaign.another": "Run another main campaign",
    "campaign.button": "Run main campaign",
    "reference.use": "Use this r",
    "reference.in_use": "The contract already uses this r for the {condition} condition.",
}
