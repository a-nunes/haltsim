"""Interface texts in English.

The English terms are provisional until the author validates them against the survey and
the SIGE 2026 paper. A missing key falls back to Portuguese.
"""

MESSAGES = {
    "app.name": "HaltSim",
    "app.subtitle": "synthetic evaluation environment",
    "app.local_only": "Local prototype. It runs only on this machine.",
    "app.version": "Prototype version: {version}",
    "nav.language": "Language",
    "nav.open_study": "Open study: {name}",
    "nav.unreadable": "The open study cannot be read. The Start item shows the error.",
    "nav.back": "Back",
    "nav.home": "HaltSim",
    "nav.unsaved": (
        "This step has unsaved changes. Save them before you change steps. A step change "
        "loses them."
    ),
    "nav.progress": "Study progress",
    "stage.short": "Stage {number}",
    "stage.1": "Characterize the campaign",
    "stage.2": "Classify the methods",
    "stage.3": "Prepare the contract",
    "stage.4": "Run the evaluation",
    "stage.5": "Record the results and declare adequacy",
    "screen.home": "Start",
    "screen.profile": "Campaign profile",
    "screen.cards": "Method sheets",
    "screen.contract": "Evidence contract",
    "screen.reference": "Reference",
    "screen.freeze": "Contract freeze",
    "screen.campaign": "Pilot and main campaign",
    "screen.results": "Results and adequacy declaration",
    "state.done": "done",
    "state.pending": "pending",
    "state.attention": "needs review",
    "session.no_study": "No study is open. Open or copy a study in {title}.",
    "start.intro": (
        "HaltSim applies the methodology to choose stopping criteria for Monte Carlo campaigns."
    ),
    "start.stages": "The five stages of a study",
    "start.resume.title": "Continue where you left off",
    "start.resume.go": "Continue",
    "start.place": "{stage} · Step {place} of {size}",
    "start.step": "Stage {stage} · step {place} of {size}",
    "start.all_done": "Every stage is done",
    "start.dots": "{done} of {total} stages done",
    "start.begin": "Get started",
    "start.action.open.title": "Open another study",
    "start.action.open.text": "Pick a study saved in the work folder.",
    "start.action.new.title": "Start a new study",
    "start.action.new.text": "Create an empty study and fill in the five stages.",
    "start.action.copy.title": "Copy an example",
    "start.action.copy.text": "Start from a copy of a ready study. The example does not change.",
    "path.label": "Path to get started",
    "path.step.1": "What you want to do",
    "path.step.2": "Choose",
    "path.step.3": "Confirm",
    "path.next": "Continue",
    "path.confirm.title": "Confirm",
    "path.confirm.folder": "Folder: {folder}",
    "path.confirm.opens_at": "The study opens at step {title}.",
    "open.title": "Choose a study",
    "open.intro": "Studies live in the work folder {folder}. Pick a study from the list.",
    "open.empty": (
        "The work folder has no studies yet. Go back and start a new study or copy an example."
    ),
    "open.choose": "Choose",
    "open.chosen": "Chosen",
    "open.changed": "changed on {date}",
    "open.unreadable": "This study cannot be read.",
    "open.outside": "Open a folder outside the work folder",
    "open.outside_hint": "/path/to/the/folder",
    "open.outside_choose": "Choose this folder",
    "open.confirm.intro": "HaltSim opens this study. Nothing in the study changes.",
    "open.confirm.go": "Open study",
    "new.title": "Name the study",
    "new.intro": "The study name is the name of its folder. The folder goes into {folder}.",
    "new.name": "Study name",
    "new.name_help": (
        "Use letters without accents, digits, hyphens or underscores. Do not use spaces."
    ),
    "new.confirm.intro": "HaltSim creates an empty study in this folder.",
    "new.confirm.go": "Create study",
    "name.empty": "Enter the study name.",
    "name.unsafe": (
        "The name {name} has characters that cannot be used. Use letters without accents, "
        "digits, hyphens or underscores."
    ),
    "name.taken": "The folder {name} already exists. Choose another name.",
    "copy.title": "Choose an example",
    "copy.intro": "Choose an example. Then name the copy.",
    "copy.name": "Name of the copy",
    "copy.none": "The folder {folder} has no example that HaltSim can read.",
    "copy.confirm.intro": (
        "HaltSim copies the example {example} into this folder. The example does not change."
    ),
    "copy.confirm.opens": "The copy opens at its first step that is not done.",
    "copy.confirm.go": "Copy example",
    "example.demo.name": "Demonstration study",
    "example.demo.text": "A small study with 4 methods. The full plan runs in less than 1 minute.",
    "example.fuel.name": "Fuel consumption",
    "example.fuel.text": "Scenario 01 of the dissertation, with the synthetic fuel consumption.",
    "example.other.text": "Example from the file {file}.",
    "study.close": "Close study",
    "study.closed": "Study closed: {name}.",
    "study.opened": "Study opened: {name}.",
    "study.created": "Study created: {name}.",
    "study.folder": "Study folder",
    "study.folder_missing": "Enter the study folder.",
    "section.a1": "campaign profile (A1)",
    "section.a2": "method sheets (A2)",
    "section.a3": "evidence contract (A3)",
    "gate.title": "Gate {gate} · {name}",
    "gate.1.name": "sufficient profile",
    "gate.1.question": "is the profile enough to choose the methods?",
    "gate.2.name": "comparability and eligibility",
    "gate.2.question": (
        "do the candidates have a defined role and eligibility, and are they comparable?"
    ),
    "gate.3.name": "contract ready to freeze",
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
    "gate.approver_help": "Type the name and click the approve button. One click is enough.",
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
        "Version {version} is already frozen. To freeze a new version, change the frozen "
        "contract version (U25) in step {title}."
    ),
    "freeze.new_version": (
        "This study already has a frozen version. A new version needs a new entry in the "
        "amendments (U27), with date, change, reason and decision. It also needs a new Gate "
        "3 approval."
    ),
    "freeze.folder": "New folder, inside congelado/",
    "freeze.folder_help": "The congelado/ folder is inside the study folder.",
    "freeze.gate": "  - Gate {gate} ({name}): {state}",
    "freeze.summary": (
        "**Check what you freeze.**\n\n- Evidence contract (A3), frozen contract version "
        "(U25): **{version}**.\n- Gate approvals:\n{gates}\n- The freeze writes the new "
        "folder congelado/{folder}/. It receives the frozen configuration (a3-config.json), "
        "the profile (A1), the method sheets (A2) and the contract (A3) in Markdown, and the "
        "manifest with the SHA-256 hashes.\n\nNothing is overwritten. After the freeze, the "
        "main campaign uses only this version."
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
        "{campaigns} campaigns per condition × {methods} method(s) × {conditions} "
        "condition(s) (U14), on the frozen contract {version}. The run records the new folder"
        " rodadas/{folder}/. Nothing is overwritten."
    ),
    "campaign.completed": "This study already has a completed main campaign: {runs}.",
    "campaign.another": "Run another main campaign",
    "campaign.button": "Run main campaign",
    "reference.use": "Use this r",
    "reference.in_use": "The contract already uses this r for the {condition} condition.",
    "format.percent": "{value}%",
    "format.joined": "{first} and {last}",
    "download.label": "{document} — {file}",
    "document.a1": "Campaign profile (A1)",
    "document.a2": "Method sheets (A2)",
    "document.a3": "Evidence contract (A3)",
    "common.save": "Save",
    "common.yes": "Yes",
    "common.no": "No",
    "common.none": "none",
    "unnamed": "unnamed",
    "column.item": "Item",
    "column.value": "Value",
    "column.name": "Name",
    "approval.valid": "valid",
    "approval.invalid": "invalid",
    "approval.absent": "absent",
    "gate.check": "Check Gate {gate}",
    "gate.approver_missing": "Type the approver name. Then click Approve Gate {gate}.",
    "gate.column": "Gate",
    "gate.column.approval": "Approval",
    "gate.column.pendings": "Pending items",
    "gate.subject": "Gate {gate}",
    "pendings.none": (
        "{subject} has 0 pending items. The check covers presence, domain and consistency. A "
        "person still gives the approval."
    ),
    "pendings.some": "{subject} has {count} pending item(s).",
    "freeze.intro": (
        "Freeze the evidence contract (A3) in a new folder (methodology v1.0, §11). The "
        "freeze needs Gates 1–3 approved and valid. It also needs a clean Git tree (clean "
        "commit, U22). The version comes from the frozen contract version (U25) in the "
        "execution configuration."
    ),
    "freeze.no_version": (
        "The frozen contract version (protocol_version, U25) is missing. Fill in the version "
        "in step {title}."
    ),
    "freeze.version_option": "Version {version} ({folder})",
    "freeze.manifest": "Version {version}: {folder}",
    "freeze.a3_hash": "Contract (A3) SHA-256: `{hash}`",
    "freeze.revision": "Code revision: `{revision}`. Frozen on {when}.",
    "freeze.short_hash": "SHA-256 (start)",
    "freeze.full_hashes": "Full SHA-256 values, in sha256sum format:",
    "freeze.file": "File",
    "freeze.tag_help": (
        "Suggested tag command. HaltSim runs no Git command. If you want the tag, run the "
        "command in a terminal."
    ),
    "freeze.markdown": (
        "Profile (A1), method sheets (A2) and contract (A3) in Markdown, in the {folder} folder:"
    ),
    "frozen.none": (
        "There is no frozen contract. Stage 4 runs only on a frozen contract. Freeze the "
        "contract in step {title}."
    ),
    "frozen.in_use": "Frozen contract in use",
    "frozen.details": "Frozen contract {version}: SHA-256 and configuration",
    "frozen.blocked": "Stage 4 is blocked. {error}",
    "frozen.summary": (
        "Frozen contract version: **{version}**  \nContract (A3) SHA-256: `{hash}`  \nFrozen "
        "configuration: `{config}`"
    ),
    "campaign.screen_intro": (
        "Run Stage 4 on the frozen contract. The pilot run is optional. Then run the main "
        "campaign. You can resume a run that stopped or failed. Each run goes in a separate "
        "process, and the screen stays free."
    ),
    "pilot.header": "1. Pilot run (optional)",
    "pilot.intro": (
        "The pilot run is exploratory (methodology v1.0, Stage 4, pilot). It runs a few "
        "campaigns, with its own seed purpose. The pilot data do not enter the final "
        "evaluation."
    ),
    "pilot.warning": (
        "Before you run it: the pilot run records its new seed purpose in the seeds (U08, "
        "used_seed_purposes). This changes the contract, and the Gate 3 approval becomes "
        "invalid. After the pilot, the main campaign is blocked. To unblock it, record the "
        "change in the amendments (U27) and freeze a new version in step {title}."
    ),
    "pilot.name": "Pilot run name (the folder starts with {prefix})",
    "pilot.count": "Campaigns of the pilot run",
    "pilot.agree": (
        "I understand that, after the pilot, the main campaign needs a new frozen contract."
    ),
    "pilot.button": "Run pilot",
    "pilot.exists": "The pilot run {name} already exists. Choose another name.",
    "pilot.refused": "The pilot run did not start. {error}",
    "pilot.started": "Pilot run {name} started.",
    "campaign.header": "2. Main campaign",
    "campaign.blocked": "The main campaign is blocked. {error}",
    "campaign.name": "Main campaign run name",
    "campaign.refused": "The main campaign did not start. {error}",
    "campaign.started": "Main campaign {name} started.",
    "runs.header": "Runs",
    "runs.none": "No run started in this study.",
    "runs.title": "{kind}: {name}",
    "run.kind.pilot": "Pilot run (exploratory)",
    "run.kind.main": "Main campaign",
    "run.kind.evaluation": "Evaluation",
    "run.exit_code": " Exit code: {code}.",
    "run.state": "State: {state}.{exit}",
    "run.state.running": "running",
    "run.state.done": "done",
    "run.state.failed": "failed",
    "run.state.interrupted": "interrupted",
    "run.progress": (
        "Completed campaign–method pairs: {pairs} (campaigns per condition: {campaigns}).  "
        "\nElapsed time: {seconds} s."
    ),
    "run.manifest_error": "Error in the run manifest: {error}",
    "run.folder": "Folder: {folder}",
    "log.tail": "Last lines of the log",
    "log.empty": "(empty log)",
    "resume.header": "Resume a run",
    "resume.none": "No stopped or failed run to resume.",
    "resume.intro": (
        "study-resume continues the campaign run from the point where it stopped or failed."
    ),
    "resume.button": "Resume {run}",
    "resume.started": "Resume of {run} started.",
    "process.exists": "The process {job} already exists. Choose another name.",
    "process.invalid_name": "Invalid process name: {job}. Use a plain name, without a slash.",
    "process.refused": "The process did not start. {error}",
    "process.log": "{message} The log is in {log}.",
    "process.running": "The process is running. The screen checks the state every {seconds} s.",
    "process.busy": "Wait for {runs} to end. The button comes back when the process ends.",
    "process.ok": "The process ended without error.",
    "process.no_exit": "The process stopped without an exit code. See the log.",
    "process.failed": "The process failed with code {code}. See the log.",
    "results.intro": (
        "Evaluate the main campaign. Then generate the results record (A4) and the adequacy "
        "declaration (A5). HaltSim also generates the expectations × result (U26) and the "
        "methodology assessment, which assesses the research (methodology v1.0, Stage 5 and "
        "§3). Before it generates them, HaltSim checks the evaluation against the frozen "
        "contract. A divergence blocks the adequacy declaration (methodology v1.0, §7.4)."
    ),
    "results.files": "Record files: A4, A5, expectations × result and methodology",
    "results.verdict.condition": "Condition: {condition}",
    "results.verdict.selected": (
        "Conditional selection: {winners}. Adequate candidates in this condition: {adequate}."
    ),
    "results.verdict.no_winner": (
        "Conditional selection: no winner. No candidate is adequate in this condition."
    ),
    "results.verdict.candidate": "Candidate",
    "results.verdict.state": "Adequacy declaration (A5)",
    "results.verdict.selected_mark": "selected",
    "results.verdict.caveats": "Caveats:",
    "results.verdict.no_caveats": "none.",
    "outcome.meets": "meets",
    "outcome.meets_with_tolerance": "meets with caveat",
    "outcome.fails": "fails",
    "outcome.inconclusive": "inconclusive",
    "a5.state.adequado_sob_condicoes_avaliadas": "adequate",
    "a5.state.inadequado_sob_condicoes_avaliadas": "inadequate",
    "a5.state.evidencia_insuficiente": "insufficient evidence",
    "a5.state.incompativel_com_perfil": "incompatible",
    "a5.state.technically_invalid": "no declaration (technical failure)",
    "results.tab.a4": "Results record (A4)",
    "results.tab.a5": "Adequacy declaration (A5)",
    "results.tab.expectations": "Expectations × result (U26)",
    "results.tab.methodology": "Methodology assessment",
    "results.evaluate.header": "Evaluate the main campaign (start of Stage 5)",
    "results.evaluate.none": (
        "No main campaign is complete. The evaluation uses only the main campaign, because "
        "the pilot data do not enter the final evaluation. Run the campaign in step "
        "{title}."
    ),
    "results.evaluate.run": "Main campaign to evaluate",
    "results.evaluate.name": "Evaluation name",
    "results.evaluate.count": (
        "Number of campaigns: {count}, equal to that of the frozen contract {version} (U14)."
    ),
    "results.evaluate.button": "Run evaluation",
    "results.evaluate.refused": "The evaluation did not start. {error}",
    "results.evaluate.started": "Evaluation {name} started.",
    "results.evaluate.done": (
        "Evaluation {name} ended. Generate the results record (A4) and the adequacy "
        "declaration (A5) in step {title}."
    ),
    "results.evaluations": "Evaluations",
    "results.record.header": "Adequacy declaration (A5)",
    "results.record.none": (
        "There is no completed evaluation. Evaluate the main campaign in step {title}."
    ),
    "results.record.evaluation": "Completed evaluation",
    "results.record.frozen": "Frozen contract of the run",
    "results.record.folder": "The four files go into the new folder {folder}.",
    "results.record.button": "Generate record (A4) and declaration (A5)",
    "results.record.refused": (
        "The results record (A4) and the adequacy declaration (A5) were not generated. {error}"
    ),
    "results.record.done": (
        "Results record (A4) and adequacy declaration (A5) generated in {folder}."
    ),
    "results.record.files": "Files generated in {folder}.",
    "results.record.language": (
        "HaltSim writes these files in Portuguese, the language of the methodology."
    ),
    "reference.intro": (
        "Run the reference r of the conditions without r (reference and sufficiency, U01; "
        "methodology v1.0, §10). Use the r of the last stage that met the precision target. "
        "Then check Gate 3 and ask a person for the approval."
    ),
    "reference.all": "Every condition has r.",
    "reference.conditions": "Conditions",
    "reference.no_conditions": "The study has no conditions. Add them in step {title}.",
    "reference.condition": "Condition",
    "reference.no_r": "no r",
    "reference.source": "Source of r",
    "reference.run.header": "Run the reference",
    "reference.missing": "Conditions without r: {conditions}.",
    "reference.run.name": "Reference run name",
    "reference.run.button": "Run reference",
    "reference.run.exists": "The reference run {name} already exists. Choose another name.",
    "reference.run.refused": "The reference did not start. {error}",
    "reference.run.started": "Reference {name} started.",
    "reference.runs": "Reference runs",
    "reference.run.title": "Run {name}",
    "reference.last_stage": "**Condition {condition}:** last completed stage: {stage}.",
    "reference.target_met": "met",
    "reference.target_missed": "not met",
    "reference.stage": "Stage",
    "reference.executions": "Executions",
    "reference.mean": "Mean",
    "reference.half_width": "Relative half-width",
    "reference.target": "Precision target",
    "reference.r": "r = {value}, from the {stage} stage.",
    "reference.fill_refused": "r was not filled in. {error}",
    "reference.filled": "r of the {condition} condition filled in {file}.",
    "reference.stage.preliminary": "preliminary",
    "reference.stage.final": "final",
    "reference.stage.extension": "extension {number}",
    "contract.intro": (
        "Fill in the evidence contract (A3; methodology v1.0, §7.3): the execution "
        "configuration and the contract items. Save and run the pre-check. The reference r "
        "and Gate 3 are in step {title}."
    ),
    "contract.unsaved": (
        "There are unsaved changes. The derived values, the contract items and the pre-check "
        "use the saved contract."
    ),
    "contract.saved": "Evidence contract (A3) saved in {file}.",
    "precheck.header": "Pre-check",
    "precheck.help": (
        "The pre-check shows the Gate 3 pending items without those of the reference r. It "
        "guides the filling. The check and the approval of Gate 3 are in step {title}."
    ),
    "precheck.button": "Check before the reference",
    "precheck.subject": "The pre-check",
    "contract.no_conditions": "The study has no conditions. Add the first one below.",
    "contract.references": (
        "The r of each condition comes from the reference, in step {title}. It only shows here."
    ),
    "contract.r_missing": "missing: run it in step {title}",
    "contract.condition_invalid": (
        "Condition {number} has a format that HaltSim cannot read. Remove the condition."
    ),
    "contract.condition": "Condition {number}: {name}",
    "contract.requirements_help": (
        "Each adequacy requirement is judged by a rate: the fraction of the campaigns in which the "
        "event occurs. Give the target m and the tolerated limit τ of each one. With τ equal to m, "
        "the requirement has a single threshold."
    ),
    "requirement.S1": "Completion rate",
    "requirement.S2": "Declared uncertainty",
    "requirement.accuracy": "Accuracy",
    "contract.items": "Contract items outside the execution configuration",
    "contract.items_help": "The seeds (U08) are in the {section} section.",
    "contract.section.scenario": "Scenario and sampling",
    "contract.section.reference_plan": "Reference plan",
    "contract.section.conditions": "Conditions",
    "contract.section.requirements": "Adequacy requirements",
    "contract.section.campaigns": "Campaigns and seeds",
    "contract.content_header": "Contract content",
    "contract.conditions_header": "Add or remove a condition",
    "contract.add_condition": "Add condition",
    "contract.condition_added": "Condition {number} added.",
    "contract.condition_to_remove": "Condition to remove",
    "contract.confirm_remove": "I confirm the removal of the condition, with its reference r",
    "contract.remove_condition": "Remove condition",
    "contract.condition_removed": "Condition {number} removed: {name}.",
    "cards.intro": (
        "Add one sheet per method (method sheets, A2; methodology v1.0, §7.2). Save, check "
        "Gate 2 and ask a person for the approval."
    ),
    "cards.markdown_help": (
        "A descriptive field takes the text or a reference to a Markdown file. Example: "
        "docs/metodologia-experimental-v1.0.md, §7.2."
    ),
    "cards.list": "Sheets",
    "cards.none": "The study has no sheets. Add the first sheet below.",
    "cards.number": "No.",
    "cards.state": "Status",
    "cards.pendings": "{count} pending item(s)",
    "cards.ok": "ok",
    "cards.editing": "Sheet being edited",
    "cards.card": "Sheet",
    "cards.saved": "Sheet {name} saved in {file}.",
    "cards.moved": "Sheet {name} moved to position {position}.",
    "cards.remove": "Remove sheet",
    "cards.removed": "Sheet {name} removed.",
    "cards.extra_parameters": (
        "{keys}: not editable parameters of {method}. They leave the sheet when you save."
    ),
    "cards.add_header": "Add a sheet",
    "cards.new_method": "Method of the new sheet",
    "cards.add": "Add sheet",
    "cards.added": "Sheet {number} added: {method}.",
    "cards.comparison": "Comparison set",
    "cards.comparison_help": (
        "These methods run in the campaign (methods), in the order of the sheets. The "
        "eligible ones receive the adequacy declaration. The comparators and the methods "
        "that are not eligible stay only in the results record (A4)."
    ),
    "cards.excluded_help": (
        "Excluded methods (excluded_methods): they do not run. The reason is the "
        "justification of the preliminary compatibility (A2.05)."
    ),
    "cards.reason": "Reason",
    "cards.no_methods": "No method runs.",
    "cards.no_excluded": "No method is excluded.",
    "cards.no_answer": "no answer",
    "profile.intro": (
        "Fill in the campaign profile (A1; methodology v1.0, §7.1). Save, check Gate 1 and "
        "ask a person for the approval."
    ),
    "profile.saved": "Campaign profile (A1) saved in {file}.",
    "derived.header": "Derived values",
    "derived.help": (
        "HaltSim computes each value by its rule, from the saved registry. A person checks "
        "the rule and the inputs."
    ),
    "derived.rule": "Rule",
    "derived.inputs": "Inputs",
    "items.header": "Contract items (U01–U28)",
    "items.help": (
        "For each contract item: the source, the current value in the saved registry and the "
        "Gate 3 pending items, including those of the reference r."
    ),
    "items.source": "Source",
    "items.current": "Current value",
    "items.no_pending": "none",
    "items.to_fill": "to fill in",
    "source.CARD": "method sheet (A2)",
    "source.EXECUTION": "execution configuration",
    "source.CODE_RULE": "deterministic rule in the code",
    "source.PROTOCOL": "contract (A3)",
    "source.FREEZE": "automatic at the freeze",
    "session.no_registry": "The folder {folder} has no {file} file.",
    "session.unreadable": (
        "The study in {folder} cannot be read. The file {file} is damaged or was written by "
        "another version of HaltSim."
    ),
    "session.not_saved": (
        "The registry was not saved, because HaltSim refused the content of the section. Reload "
        "the page and try again."
    ),
    "form.justification": "Justification",
    "form.type": "Item {id} · Type: {kind} · methodology v1.0, {section}",
    "form.example": "Fuel consumption example: {example}",
    "form.choose": "Choose",
    "form.list_note": "Separate the items with '{separator}'.",
    "form.item": "Item {number}",
    "form.new_item": "New item",
    "type.AUTOMATIC": "automatic",
    "type.DERIVED": "derived",
    "type.DECISION": "decision",
    "type.FREE_TEXT": "free text",
    "choice.candidate": "candidate",
    "choice.fixed_budget_baseline": "fixed-budget reference",
    "choice.diagnostic_baseline": "diagnostic comparator",
    "choice.compativel": "compatible",
    "choice.incerta": "uncertain",
    "choice.incompativel_com_perfil": "incompatible with the profile",
    "choice.operational_stop": "operational stop",
    "choice.replay": "replay",
    "choice.nominal": "nominal",
    "choice.heavy_tail": "long tail",
    "choice.day_factor": "day factor (dependence)",
    "choice.lhs": "LHS (Latin hypercube)",
    "choice.mc": "Monte Carlo",
    "config.protocol_version": "Frozen contract version",
    "config.master_seed": "Master seed",
    "config.label": "Label",
    "config.route_distance_nm": "Route distance (NM)",
    "config.altitude_range_ft": "Altitude range (ft)",
    "config.speed_range_kt": "Speed range (kt)",
    "config.sampling_method": "Sampling method",
    "config.wind_mean_kt": "Wind mean (kt)",
    "config.wind_standard_deviation_kt": "Wind standard deviation (kt)",
    "config.noise_sigma": "Noise sigma",
    "config.preliminary_purpose": "Seed purpose of the preliminary reference",
    "config.final_purpose": "Seed purpose of the final reference",
    "config.preliminary_sample_count": "Executions of the preliminary reference",
    "config.relative_half_width_target": "Target relative half-width of the reference",
    "config.confidence_level": "Confidence level",
    "config.purpose": "Seed purpose",
    "config.count": "Number of campaigns",
    "config.relative_precision": "Target relative half-width ε",
    "config.rate_confidence_level": "Confidence level of the Wilson interval of the rates",
    "config.mean_confidence_level": "Confidence level of the mean interval",
    "config.target": "Target m",
    "config.tolerance": "Tolerated limit τ",
    "config.name": "Condition name",
    "config.index": "Condition index",
    "config.n_max": "Cap",
    "config.kind": "Condition kind",
    "config.event_probability": "Event probability",
    "config.event_wind_mean_kt": "Wind mean in the event (kt)",
    "config.event_wind_standard_deviation_kt": "Wind standard deviation in the event (kt)",
    "config.day_factor_sigma": "Day factor sigma",
    "config.block_size": "Block size",
    "config.reference_block_size": "Block size in the reference",
    "config.pilot_size": "Initial stage size",
    "config.batch_size": "Batch size",
    "config.relative_epsilon": "Target relative half-width ε",
    "method.relative_magnitude.name": "Relative magnitude (Flegal–Gong)",
    "method.relative_magnitude.description": (
        "stops when the full interval width is small relative to the mean estimate"
    ),
    "method.sts_relative.name": "Relative STS (Dong–Glynn)",
    "method.sts_relative.description": (
        "relative precision with standardized batches; needs no consistent variance estimator"
    ),
    "method.chow_robbins.name": "Chow–Robbins",
    "method.chow_robbins.description": (
        "fixed-width interval: an initial stage, then one execution at a time until the "
        "half-width reaches d"
    ),
    "method.steland_chang.name": "Steland–Chang, two stages",
    "method.steland_chang.description": (
        "three preliminary executions estimate the scale; two main stages size the sample"
    ),
    "method.hu_multistage.name": "Hu, multistage",
    "method.hu_multistage.description": (
        "initial stage and complete groups up to the accelerated boundary; then one final "
        "complement"
    ),
    "method.hu_double_sequential.name": "Hu, double sequential",
    "method.hu_double_sequential.description": (
        "complete groups up to the accelerated boundary; then one execution at a time"
    ),
    "method.grouped_contrast.name": "Mukhopadhyay–Wang, group contrasts",
    "method.grouped_contrast.description": (
        "estimates the variance from contrasts inside consecutive groups"
    ),
    "method.grouped_variance.name": "Mukhopadhyay–Wang, group variance",
    "method.grouped_variance.description": (
        "estimates the variance from the mean of the within-group variances"
    ),
    "method.naive_fwci.name": "Naive FWCI",
    "method.naive_fwci.description": (
        "stops at the first checkpoint where the relative half-width of the t interval falls "
        "below ε"
    ),
    "method.confirmed_fwci.name": "Confirmed FWCI",
    "method.confirmed_fwci.description": (
        "like Naive FWCI, but needs k_confirm consecutive checkpoints below ε"
    ),
    "method.asapy_relative_change.name": "AsaPy-i",
    "method.asapy_relative_change.description": (
        "variant inspired by AsaPy: stops when the cumulative mean and standard deviation "
        "stay stable between batches"
    ),
    "method.asapy_basic_stop.name": "AsaPy rule (basic_stop)",
    "method.asapy_basic_stop.description": (
        "local reimplementation of the basic_stop rule: stability of the mean and standard "
        "deviation, with a strict comparison"
    ),
    "method.fixed_budget.name": "Fixed budget",
    "method.fixed_budget.description": (
        "always runs up to the budget n_max of the condition; uses no interval"
    ),
    "nav.step_line": "Stage {stage} · Step {place} of {size}",
    "nav.next": "Next",
    "nav.save_and_next": "Save and continue",
    "nav.opens": "Opens step {title}.",
    "nav.current": "Open step",
    "nav.stage_state": "Stage state: {state}.",
    "summary.title": "Summary: {what}",
    "summary.earlier": "Summary: {owner}, steps {steps}",
    "summary.sheet": "sheet {name}",
    "summary.empty": "not filled in",
    "summary.frozen": "Frozen contract versions",
    "summary.main_runs": "Completed main campaigns",
    "summary.evaluations": "Completed evaluations",
    "summary.campaign": "main campaign",
    "gate.confirm": "I confirm the approval of Gate {gate} · {name}",
    "gate.confirm_help": (
        "The approval signs the saved {section} section (SHA-256 {hash}…). It records your "
        "name and the date. A change in the section makes the approval invalid."
    ),
    "gate.confirm_missing": "Tick the confirmation. Then click Approve Gate {gate}.",
    "pendings.other": "Other pending items",
    "pendings.open": "Open step {number}",
    "freeze.what": "What the freeze records",
    "freeze.confirm_help": (
        "The freeze records the new folder congelado/{folder}/. Nothing is overwritten."
    ),
    "campaign.confirm": "I confirm the main campaign on the frozen contract",
    "cards.none_here": "The study has no sheets. Add the first sheet in step {title}.",
    "substep.profile.decision": "Supported decision, estimand and sampling unit",
    "substep.profile.condition": "Campaign condition",
    "substep.profile.quality": "Quality target and stopping consequences",
    "substep.profile.budget": "Budget, cap and domain limits",
    "substep.profile.gate": "Gate 1 · sufficient profile",
    "substep.cards.list": "Method sheets",
    "substep.cards.identity": "Identification, role and objective",
    "substep.cards.parameters": "Parameters, compatibility and eligibility",
    "substep.cards.family": "Family, assumptions, guarantee and risks",
    "substep.cards.gate": "Comparison set and Gate 2",
    "substep.contract.items": "Contract items outside the configuration",
    "substep.reference.r": "Reference r",
    "substep.reference.gate": "Gate 3 · contract ready to freeze",
    "substep.campaign.pilot": "Pilot (optional)",
    "substep.campaign.main": "Main campaign",
    "substep.results.evaluate": "Evaluate the main campaign",
    "substep.profile.decision.intro": (
        "State the decision that the campaign supports, what it estimates and what one sample is."
    ),
    "substep.profile.condition.intro": (
        "Describe the campaign condition and choose the evaluation mode."
    ),
    "substep.profile.quality.intro": (
        "Set the quality target and state what happens when the campaign stops."
    ),
    "substep.profile.budget.intro": (
        "Set the budget, the cap and the domain limits of the campaign."
    ),
    "substep.profile.gate.intro": "Check the Gate 1 pending items and ask a person to approve.",
    "substep.cards.list.intro": "Add one sheet per method and choose the sheet that you edit.",
    "substep.cards.identity.intro": (
        "Identify the method of the sheet, its role and its terminal objective."
    ),
    "substep.cards.parameters.intro": (
        "Give the parameters, the preliminary compatibility and the eligibility for the "
        "adequacy declaration."
    ),
    "substep.cards.family.intro": (
        "Record the family, the assumptions, the declared guarantee and the known risks."
    ),
    "substep.cards.gate.intro": (
        "Check the comparison set and the Gate 2 pending items. Then ask a person to approve."
    ),
    "substep.contract.scenario.intro": "Set the synthetic scenario and the sampling method.",
    "substep.contract.reference_plan.intro": (
        "Set how HaltSim runs the reference r of each condition."
    ),
    "substep.contract.conditions.intro": (
        "Set the conditions that the campaign evaluates, each with its cap."
    ),
    "substep.contract.requirements.intro": (
        "Set the target m and the tolerated limit τ of each adequacy requirement."
    ),
    "substep.contract.campaigns.intro": (
        "Set the contract version, the seeds and the number of campaigns."
    ),
    "substep.contract.items.intro": (
        "Fill in the contract items that the execution configuration does not keep."
    ),
    "substep.contract.precheck.intro": (
        "Check the derived values, the contract items and the pending items before the reference r."
    ),
    "substep.reference.r.intro": (
        "Run the reference r of the conditions without r. Use the r of the last stage that "
        "met the precision target."
    ),
    "substep.reference.gate.intro": "Check the Gate 3 pending items and ask a person to approve.",
    "substep.freeze.intro": (
        "Freeze the evidence contract in a new folder, before the main campaign."
    ),
    "substep.campaign.pilot.intro": (
        "If you want, run an exploratory pilot run on the frozen contract."
    ),
    "substep.campaign.main.intro": (
        "Run the main campaign on the frozen contract and follow the runs."
    ),
    "substep.results.evaluate.intro": (
        "Evaluate the completed main campaign against the frozen contract."
    ),
    "substep.results.declaration.intro": (
        "Generate the results record (A4) and the adequacy declaration (A5) of the evaluation."
    ),
    "state.waiting": "waits for stage {stage}",
    "nav.help": "Help: methodology",
    "nav.help_tip": "Opens the full text of the methodology v1.0, with an index of its sections.",
    "nav.save_draft": "Save draft",
    "nav.draft_help": (
        "Saves the changes of this step without the check of the required fields. The step stays "
        "open."
    ),
    "nav.blocked": (
        "The step was not saved. Fill in the required fields below. To keep what you wrote, use "
        "Save draft."
    ),
    "help.title": "Help: methodology",
    "help.language": "The methodology text is in Portuguese.",
    "help.intro": (
        "This is the full text of the methodology v1.0, the repository document "
        "docs/metodologia-experimental-v1.0.md. Choose a section in the index."
    ),
    "help.index": "Index of the sections",
    "help.choose": "Choose a section",
    "help.missing": "The methodology file was not found: {path}.",
    "help.back": "Back to {title}",
    "help.preamble": "Introduction of the document",
    "pendings.where": "Item {item} · methodology v1.0, {section}",
    "pendings.detail": "Technical detail: `{detail}`",
    "form.optional": "(optional)",
    "form.required_note": "Fields with * are required.",
    "form.missing_field": "Fill in the field {field}.",
    "form.missing_part": "Fill in {part} in {field}.",
    "form.missing_reason": "Add the justification of {field}.",
    "form.range_lower": "Minimum",
    "form.range_upper": "Maximum",
    "form.code_only": "Code: `{code}`. Without a value, the procedure uses its default.",
    "form.no_items": "No item so far",
    "gaps.missing": "Fill in: {names}.",
    "gaps.invalid": "Correct the value of: {names}.",
    "gaps.no_conditions": "Add at least one condition.",
    "gaps.missing_in": "{group}: fill in {names}.",
    "gaps.invalid_in": "{group}: correct the value of {names}.",
    "gaps.condition": "Condition {number}",
    "gaps.sheet": "Sheet {name}",
    "gaps.open": "Fill it in step {number}.",
    "derived.incomplete": (
        "The derived values need the complete execution configuration. The values below are "
        "missing."
    ),
    "derived.refused": (
        "The derived values cannot be computed, because HaltSim refused a value of the execution "
        "configuration. The pre-check below says what to correct."
    ),
    "items.incomplete": (
        "The execution configuration is incomplete. The pre-check below says what is missing."
    ),
    "reference.incomplete": (
        "The reference runs on the complete execution configuration. First, fill in the values "
        "below."
    ),
    "config.scenario_kind": "Scenario kind",
    "config.response": "Engagement output",
    "config.rcs_range_m2": "Radar cross section (RCS) range, m²",
    "config.n_min": "Minimum size",
    "config.k_confirm": "Consecutive confirmations",
    "config.asapy_threshold": "AsaPy threshold",
    "choice.route": "fuel consumption",
    "choice.engagement": "air-to-air engagement",
    "choice.radar": "radar detection",
    "choice.first_miss_m": "first-missile error (m)",
    "choice.time_to_kill_s": "time to kill (s)",
    "contract.scenario_kind_first": (
        "Choose the scenario kind. Then the form shows only the fields of that kind."
    ),
    "contract.nominal_only": (
        "This scenario kind accepts only the nominal condition. Adverse conditions exist only in "
        "fuel consumption."
    ),
    "contract.no_adverse": "The study has no adverse condition. The item stays empty.",
    "cards.no_method": "no method",
    "cards.no_pendings": "no pending items",
    "cards.edit": "Edit",
    "cards.edit_help": "Opens sheet {name} in step {title}.",
    "cards.move_up": "Move sheet {name} up",
    "cards.move_down": "Move sheet {name} down",
    "cards.remove_title": "Remove the sheet?",
    "cards.remove_question": (
        "Are you sure? Sheet {name} leaves the study, with all its fields. You cannot undo this "
        "action."
    ),
    "cards.remove_confirm": "Remove",
    "common.cancel": "Cancel",
    "requirement.S1.help": (
        "Fraction of the campaigns in which the criterion stops by its own rule before the cap, "
        "without n_max_reached and without an insufficient budget. Demonstration example: target "
        "and tolerated limit 0.9, a single threshold. Code: `{code}`."
    ),
    "requirement.S2.help": (
        "Fraction of the campaigns with a final interval and half-width h ≤ d·(1+ε) (methodology "
        "v1.0, §5.4). Demonstration example: target and tolerated limit 0.9. Code: `{code}`."
    ),
    "requirement.accuracy.help": (
        "Fraction of the campaigns in which the final mean is within d of the reference: |x̄ − r| "
        "≤ d. Demonstration example: target 0.95 and tolerated limit 0.85. Code: `{code}`."
    ),
    "gate.refused_pendings": (
        "Gate {gate} was not approved, because it still has {count} pending item(s). Clear the "
        "pending items above and approve again."
    ),
    "study.folder_exists": "The folder {folder} already exists. Choose a new folder.",
    "config.protocol_version.help": (
        "Name of the contract version that the freeze records (U25). Use a new name for each "
        "frozen version. Demonstration example: demonstracao-v1. Code: `{code}`."
    ),
    "config.master_seed.help": (
        "Integer that generates every seed of the study. The reference and the campaigns derive "
        "their random number streams from it. Do not change it after the freeze. Demonstration "
        "example: 20261008. Code: `{code}`."
    ),
    "config.scenario_kind.help": (
        "The synthetic model that produces each run: fuel consumption, air-to-air engagement or "
        "radar detection. The kind sets the next fields and the accepted conditions. Demonstration "
        "example: fuel consumption. Code: `{code}`."
    ),
    "config.label.help": (
        "Short name of the scenario model. The results record it. Demonstration example: "
        "synthetic-route-model-v1. Code: `{code}`."
    ),
    "config.route_distance_nm.help": (
        "Route distance of each flight, in nautical miles. It is the same in every run. "
        "Demonstration example: 150. Code: `{code}`."
    ),
    "config.altitude_range_ft.help": (
        "Range of the cruise altitude drawn in each run, in feet. Give the minimum and the "
        "maximum; the minimum is below the maximum. Demonstration example: 10,000 to 35,000. Code: "
        "`{code}`."
    ),
    "config.speed_range_kt.help": (
        "Range of the speed drawn in each run, in knots. Give the minimum and the maximum. "
        "Demonstration example: 350 to 550. Code: `{code}`."
    ),
    "config.sampling_method.help": (
        "How HaltSim draws the inputs inside the ranges: simple Monte Carlo or Latin hypercube "
        "(LHS). Demonstration example: Monte Carlo. Code: `{code}`."
    ),
    "config.wind_mean_kt.help": (
        "Wind mean of the nominal condition, in knots. The wind follows a normal distribution. "
        "Demonstration example: 0. Code: `{code}`."
    ),
    "config.wind_standard_deviation_kt.help": (
        "Wind standard deviation of the nominal condition, in knots. Demonstration example: 20. "
        "Code: `{code}`."
    ),
    "config.noise_sigma.help": (
        "Standard deviation of the lognormal noise of the response. It stands for the variation "
        "that the model does not explain. Demonstration example: 0.03. Code: `{code}`."
    ),
    "config.response.help": (
        "The engagement output that the campaign estimates: the first-missile error, in metres, or "
        "the time to kill, in seconds. Each output has its own reference. Final rounds example: "
        "first-missile error. Code: `{code}`."
    ),
    "config.rcs_range_m2.help": (
        "Range of the radar cross section (RCS) of the target, drawn in each run, in square "
        "metres. Give the minimum and the maximum. Final rounds example: 1 to 10. Code: `{code}`."
    ),
    "config.preliminary_purpose.help": (
        "Number of the seed stream of the preliminary reference. Use a number that no other run of "
        "the study uses. Demonstration example: 10. Code: `{code}`."
    ),
    "config.final_purpose.help": (
        "Number of the seed stream of the final reference. It differs from the number of the "
        "preliminary reference and of the campaign. Demonstration example: 11. Code: `{code}`."
    ),
    "config.preliminary_sample_count.help": (
        "Runs of the preliminary reference. From them, HaltSim computes the size of the final "
        "reference. Demonstration example: 1,000; in the final rounds, 10,000. Code: `{code}`."
    ),
    "config.relative_half_width_target.help": (
        "Precision target of the reference r: the half-width of the interval divided by the mean. "
        "The reference must be more precise than the target half-width of the criteria "
        "(methodology v1.0, §10). Demonstration example: 0.002; in the final rounds, 0.001. Code: "
        "`{code}`."
    ),
    "config.confidence_level.help": (
        "Confidence level of the interval, between 0 and 1. Demonstration example: 0.99 in the "
        "reference plan and 0.95 in the methods. Code: `{code}`."
    ),
    "config.purpose.help": (
        "Number of the seed stream of the main campaign. Use a number that no earlier run used "
        "(seeds, U08). Demonstration example: 12. Code: `{code}`."
    ),
    "config.count.help": (
        "Number of campaigns of each method in each condition (U14). The pre-check verifies the "
        "Wilson interval rule (methodology v1.0, §10). Demonstration example: 200; in the final "
        "rounds, 2,540. Code: `{code}`."
    ),
    "config.relative_precision.help": (
        "Target relative half-width ε. The target half-width of each condition is d = ε·r. Choose "
        "ε before the run, from the quality target of the profile. Demonstration example: 0.04; in "
        "the final rounds, 0.02 for fuel. Code: `{code}`."
    ),
    "config.rate_confidence_level.help": (
        "Confidence level of the Wilson interval that judges each rate: completion, declared "
        "uncertainty and accuracy. Demonstration example: 0.95. Code: `{code}`."
    ),
    "config.mean_confidence_level.help": (
        "Confidence level of the t interval of the cost and error means. Demonstration example: "
        "0.95. Code: `{code}`."
    ),
    "config.target.help": (
        "Target m: the fraction of the campaigns in which the event must occur. Demonstration "
        "example: 0.95 for accuracy. Code: `{code}`."
    ),
    "config.tolerance.help": (
        'Tolerated limit τ: between τ and m, the outcome is "meets with caveat". The tolerated '
        "limit does not exceed the target. With τ equal to m, the threshold is single. "
        "Demonstration example: 0.85 for accuracy and 0.9 for the other rates. Code: `{code}`."
    ),
    "config.name.help": (
        "Short name of the condition. It shows in the results and in the prior expectations. "
        "Demonstration example: nominal. Code: `{code}`."
    ),
    "config.index.help": (
        "Integer of the condition in the seed stream. Each condition has a different number. "
        "Demonstration example: 0. Code: `{code}`."
    ),
    "config.n_max.help": (
        "Run cap of one campaign in this condition (n_max). Without a stop before the cap, the "
        "campaign gets n_max_reached. Demonstration example: 150. Code: `{code}`."
    ),
    "config.kind.help": (
        "The model of the condition: nominal, long tail or day factor (dependence). An adverse "
        "condition tests one assumption of the criteria. Demonstration example: nominal. Code: "
        "`{code}`."
    ),
    "config.event_probability.help": (
        "Probability of a strong-wind event in each run, in the long-tail condition. Final rounds "
        "example: 0.05. Code: `{code}`."
    ),
    "config.event_wind_mean_kt.help": (
        "Wind mean in the event, in knots. A negative value is a headwind. Final rounds example: "
        "−200. Code: `{code}`."
    ),
    "config.event_wind_standard_deviation_kt.help": (
        "Wind standard deviation in the event, in knots. Final rounds example: 30. Code: `{code}`."
    ),
    "config.day_factor_sigma.help": (
        "Standard deviation of the lognormal day factor, shared by the runs of one block, in the "
        "dependence condition. Final rounds example: 0.05. Code: `{code}`."
    ),
    "config.block_size.help": (
        "Runs that share the same day factor in the campaign. Final rounds example: 25. Code: "
        "`{code}`."
    ),
    "config.reference_block_size.help": (
        "Runs per day factor in the reference. Use 1: each run of the reference draws its own "
        "factor (methodology v1.0, §10). Final rounds example: 1. Code: `{code}`."
    ),
    "config.pilot_size.help": (
        "Runs of the initial stage of the procedure, before its first decision. Demonstration "
        "example: 50 in Chow–Robbins. Code: `{code}`."
    ),
    "config.batch_size.help": (
        "Runs gathered between two checkpoints. Demonstration example: 5. Code: `{code}`."
    ),
    "config.relative_epsilon.help": (
        "Target relative half-width ε of the criterion: it stops when h ≤ ε·x̄. Demonstration "
        "example: 0.04. Code: `{code}`."
    ),
    "config.n_min.help": (
        "Runs before the first checkpoint at which the criterion may stop. Demonstration example: "
        "50. Code: `{code}`."
    ),
    "config.k_confirm.help": (
        "Consecutive checkpoints with the precision met before the stop. The counter goes back to "
        "zero when the precision fails. Final rounds example: 2. Code: `{code}`."
    ),
    "config.asapy_threshold.help": (
        "Threshold of the relative changes of the mean and the standard deviation between two "
        "checkpoints. Demonstration example: 0.02. Code: `{code}`."
    ),
}
