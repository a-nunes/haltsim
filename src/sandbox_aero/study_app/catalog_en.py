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
    "nav.unreadable": "The open study cannot be read. The Study item shows the error.",
    "nav.back": "Back",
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
    "screen.study": "Study",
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
    "progress.stage": "Stage",
    "progress.next": "Next step: {title} ({stage}).",
    "progress.go": "Go to {title}",
    "progress.complete": "Every stage is done. The adequacy declaration is in step {title}.",
    "session.no_study": (
        "No study is open. Open or copy a study in {title}, at the top of the sidebar."
    ),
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
    "resume.header": "3. Resume a run",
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
    "outcome.meets_with_tolerance": "meets with tolerance",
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
        "Condition {number} is not an object: {value}. Remove the condition."
    ),
    "contract.condition": "Condition {number}: {name}",
    "contract.requirements_help": (
        "In each requirement, target is the target m and tolerance is the tolerance t. With "
        "t = m, the requirement has a single threshold."
    ),
    "requirement.S1": "Completion rate (S1)",
    "requirement.S2": "Declared uncertainty (S2)",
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
        "methodology/fuel-route/a2-candidatos.md, §4 (decision D4)."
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
    "cards.up": "Move up",
    "cards.down": "Move down",
    "cards.moved": "Sheet {name} moved to position {position}.",
    "cards.confirm_remove": "I confirm the removal of the sheet {name}",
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
    "derived.invalid": "The derived values need a valid execution configuration. {error}",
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
    "session.unreadable": "The study in {folder} cannot be read: {error}",
    "session.not_saved": "The registry was not saved: {error}",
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
    "choice.heavy_tail": "heavy tail",
    "choice.day_factor": "day factor (dependence)",
    "choice.lhs": "LHS (Latin hypercube)",
    "choice.mc": "Monte Carlo",
    "config.protocol_version": "Frozen contract version",
    "config.master_seed": "Master seed",
    "config.label": "Label",
    "config.route_distance_nm": "Route distance, NM",
    "config.altitude_range_ft": "Altitude range, ft",
    "config.speed_range_kt": "Speed range, kt",
    "config.sampling_method": "Sampling method",
    "config.wind_mean_kt": "Wind mean, kt",
    "config.wind_standard_deviation_kt": "Wind standard deviation, kt",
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
    "config.tolerance": "Tolerance t",
    "config.name": "Condition name",
    "config.index": "Condition index",
    "config.n_max": "Cap",
    "config.kind": "Condition kind",
    "config.event_probability": "Event probability",
    "config.event_wind_mean_kt": "Wind mean in the event, kt",
    "config.event_wind_standard_deviation_kt": "Wind standard deviation in the event, kt",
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
    "progress.done": "Steps done",
    "progress.count": "{done} of {size}",
    "form.config_key": "Key in the exported configuration (a3-config.json): {name}",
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
        "Set the target m and the tolerance t of each adequacy requirement."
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
}
