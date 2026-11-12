"""English texts of the artifact schema: field labels and help, part labels, contract items.

The core schema (``study/protocol_schema.py``) holds the Portuguese texts, so the app keys
the English ones by field id: ``field.<id>.label``, ``field.<id>.help``,
``field.<id>.part.<key>`` and ``item.<id>``. A missing key shows the Portuguese text of the
core. The fuel scenario examples stay in Portuguese: they are data of a study. The English
terms are provisional until the author validates them.
"""

MESSAGES = {
    # Campaign profile (A1)
    "field.A1.01.label": "Supported decision",
    "field.A1.01.help": (
        "State the external decision that the estimate supports. If there is none, state "
        "that. Do not invent a decision."
    ),
    "field.A1.02.label": "Estimand",
    "field.A1.02.help": (
        "State the estimated quantity. A quantity other than the mean needs the extension "
        "points (v1.0 §4)."
    ),
    "field.A1.03.label": "Sampling unit",
    "field.A1.03.help": (
        "State what counts as one observation, that is, how the observations arise inside "
        "the campaign."
    ),
    "field.A1.04.label": "Campaign condition",
    "field.A1.04.help": (
        "Describe the scenario, the inputs, the sampling and the model perturbations. Choose "
        "the mode: operational stop (operational_stop) or replay. Budget, batch and "
        "checkpoints go in A1.07."
    ),
    "field.A1.04.part.scenario": "Scenario",
    "field.A1.04.part.inputs": "Inputs",
    "field.A1.04.part.sampling": "Sampling",
    "field.A1.04.part.nominal_condition": "Nominal condition",
    "field.A1.04.part.mode": "Mode",
    "field.A1.05.label": "Quality target",
    "field.A1.05.help": (
        "State the precision asked of the estimate: absolute or relative precision, coverage, "
        "error or risk."
    ),
    "field.A1.06.label": "Stopping consequences",
    "field.A1.06.help": (
        "State what is lost by stopping too early and by stopping too late. The adequacy "
        "requirements cover the first loss, and the cost covers the second."
    ),
    "field.A1.07.label": "Budget",
    "field.A1.07.help": (
        "Give the minimum size (n_min), the run cap (n_max), the batch size (batch_size), the "
        "eligible checkpoints and the cost unit. The realized or virtual cost comes from the "
        "mode (A1.04)."
    ),
    "field.A1.07.part.n_min": "Minimum size",
    "field.A1.07.part.n_min.help": (
        "Number of runs before the first checkpoint at which the criterion may stop (n_min). "
        "Example: 50."
    ),
    "field.A1.07.part.n_max": "Run cap",
    "field.A1.07.part.n_max.help": (
        "Largest number of runs of the campaign (n_max). When it reaches the cap without "
        "stopping by its own rule, the campaign gets n_max_reached. Example: 300."
    ),
    "field.A1.07.part.batch_size": "Batch size",
    "field.A1.07.part.batch_size.help": (
        "Runs gathered between two checkpoints (batch_size). Example: 5."
    ),
    "field.A1.07.part.checkpoints": "Eligible checkpoints",
    "field.A1.07.part.checkpoints.help": (
        "The points at which the stopping criterion decides whether the campaign goes on or "
        "ends. Example: at each batch, from the minimum size on: 50, 55, …, 300."
    ),
    "field.A1.07.part.cost_unit": "Cost unit",
    "field.A1.07.part.cost_unit.help": (
        "What counts as the cost of the campaign. Example: scenario runs carried out, "
        "auxiliary ones included."
    ),
    "field.A1.08.label": "Cap",
    "field.A1.08.help": (
        "State what happens when the criterion does not stop before the cap n_max. Stopping "
        "by its own rule is not the same as being adequate."
    ),
    "field.A1.09.label": "Domain limits",
    "field.A1.09.help": (
        "State the conditions in which the conclusion does not hold without its own evaluation."
    ),
    # Method sheets (A2)
    "field.A2.01.label": "Identification",
    "field.A2.01.help": (
        "Choose the method implemented in HaltSim and give a short label. State the source in "
        "the justification. The version (module SHA-256 and commit revision) comes at the "
        "freeze."
    ),
    "field.A2.01.part.name": "Method",
    "field.A2.01.part.label": "Label",
    "field.A2.02.label": "Method role",
    "field.A2.02.help": (
        "Choose the role: candidate, fixed-budget reference or diagnostic comparator. The role "
        "does not recommend the method: the recommendation is in the adequacy declaration."
    ),
    "field.A2.03.label": "Terminal objective",
    "field.A2.03.help": (
        "State the condition that the method tries to recognize: absolute or relative "
        "precision, stability, budget use or another supported objective."
    ),
    "field.A2.04.label": "Parameters",
    "field.A2.04.help": (
        "Give the parameters of the procedure, with units. Justify the values before the run. "
        "The target half-width d and the budget of the fixed budget come from the condition."
    ),
    "field.A2.05.label": "Preliminary compatibility",
    "field.A2.05.help": (
        "Choose compatible, uncertain or incompatible with the profile, and justify it. If it "
        "is uncertain, record in the justification the hypothesis that the contract "
        "evaluates. A method incompatible with the profile does not run and stays among the "
        "excluded methods."
    ),
    "field.A2.06.label": "Eligibility for the adequacy declaration",
    "field.A2.06.help": (
        "State whether the method receives an adequacy declaration. In the justification, "
        "state the evaluated objective."
    ),
    "field.A2.07.label": "Family",
    "field.A2.07.help": (
        "State the methodological family. The value is an informative column of the results record."
    ),
    "field.A2.08.label": "Assumptions",
    "field.A2.08.help": (
        "State what the method assumes about the data: the necessary or plausible conditions."
    ),
    "field.A2.09.label": "Declared guarantee",
    "field.A2.09.help": (
        "State whether the guarantee is theoretical, asymptotic, empirical or none."
    ),
    "field.A2.10.label": "Known risks",
    "field.A2.10.help": (
        "State risks such as premature stopping, instability, zero value or dependence. If the "
        "sources declare no risks, write that they do not."
    ),
    # Evidence contract (A3): items outside the execution configuration
    "field.U01.label": "Reference and sufficiency: sufficiency criterion and limits",
    "field.U01.help": (
        "State the sufficiency criterion of the reference r and its limits. The value of r "
        "and the reference plan are in the execution configuration."
    ),
    "field.U03.label": "Adverse conditions: assumption tested by each condition",
    "field.U03.help": (
        "For each adverse condition, state the assumption that it tests. Define it before the "
        "run. The model and the intensity are in the execution configuration."
    ),
    "field.U08.label": "Seeds: seed purposes already used",
    "field.U08.help": (
        "List the seed purposes of the earlier runs. The main campaign uses a new branch and "
        "does not reuse the plans of the pilots."
    ),
    "field.U09.label": "Technical checks: numeric tolerances",
    "field.U09.help": (
        "Give rtol and atol of the repetition comparison. Inputs, ids, stream keys, counts "
        "and states have an exact comparison."
    ),
    "field.U11.label": "Preferences: conditional selection and δ",
    "field.U11.help": (
        "State the selection rule among the adequate methods and the material difference δ. "
        "Fix both before the run."
    ),
    "field.U11.part.rule": "Selection rule",
    "field.U11.part.delta": "δ",
    "field.U17.label": "Failures and exclusions",
    "field.U17.help": (
        "State how to treat missing, invalid and duplicate executions, exceptions, retries, "
        "source_exhausted, failed and n_max_reached."
    ),
    "field.U18.label": "Outliers",
    "field.U18.help": (
        "State the outlier rule, fixed in advance, and how the excluded values stay preserved."
    ),
    "field.U24.label": "Transfer limits",
    "field.U24.help": (
        "State the conditions in which the conclusion does not hold. Start from A1.09."
    ),
    "field.U26.label": "Prior expectations",
    "field.U26.help": (
        "For each eligible candidate (label) and each condition, state the expected result "
        "and the reason. Record it before the run. A wrong expectation is not a failure."
    ),
    "field.U27.label": "Amendments",
    "field.U27.help": (
        "Record each change made after a pilot or after the freeze: date, change, reason and "
        "decision."
    ),
    "field.U27.part.date": "Date",
    "field.U27.part.change": "Change",
    "field.U27.part.reason": "Reason",
    "field.U27.part.decision": "Decision",
    "field.U28.label": "Sensitivity and favoritism",
    "field.U28.help": (
        "Give the sensitivity plan or declare the limitation. Answer the check: conditions "
        "chosen without running criteria; one assumption per adverse condition; comparator "
        "of the current practice fixed in advance."
    ),
    # Contract items (U01–U28)
    "item.U01": "Reference and sufficiency",
    "item.U02": "Nominal condition",
    "item.U03": "Adverse conditions",
    "item.U04": "Eligible candidates",
    "item.U05": "Neutral roles",
    "item.U06": "Criterion parameters",
    "item.U07": "Batch and checkpoints",
    "item.U08": "Seeds",
    "item.U09": "Technical checks",
    "item.U10": "Adequacy requirements",
    "item.U11": "Preferences",
    "item.U13": "Monte Carlo precision",
    "item.U14": "Number of campaigns",
    "item.U15": "Evaluation mode",
    "item.U16": "Cost semantics",
    "item.U17": "Failures and exclusions",
    "item.U18": "Outliers",
    "item.U19": "Terminal semantics",
    "item.U20": "Declaration states",
    "item.U21": "Provenance",
    "item.U22": "Clean commit",
    "item.U23": "Reproduction package",
    "item.U24": "Transfer limits",
    "item.U25": "Frozen contract version",
    "item.U26": "Prior expectations",
    "item.U27": "Amendments",
    "item.U28": "Sensitivity and favoritism",
}
