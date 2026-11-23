"""The sub-steps of each stage (Etapa): the one place that groups the forms into steps.

A stage is a list of sub-steps in order. A sub-step names its screen and the parts that
it shows, in order. A part is a schema field id (``A1.05``, ``A2.04``, ``U26``), a
section of the execution configuration (``scenario``) or a panel of the screen
(``gate1``, ``sheet_list``, ``freeze``). To regroup the forms, edit this file only: move
parts between the sub-steps of one screen, split a sub-step or join two. The screens draw
whatever parts the sub-step lists; the navigation, the step numbers ("2.3"), the state
icons and the summaries follow this map.

A part belongs to its screen: a field of the campaign profile (A1) can only move between
the sub-steps of the ``profile`` screen. ``summary`` lists what the collapsed summary at
the top of the sub-step shows: ``earlier`` (the fields of the earlier sub-steps of the
same screen), ``profile``, ``sheets``, ``contract`` or ``campaign``. An ``optional``
sub-step is never the next step that the study screen points to.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SubStep:
    key: str  # stable key: the session, the page address and the tests use it
    name: str  # catalog key of the name
    screen: str  # key of the screen that draws the parts
    parts: tuple[str, ...]
    summary: tuple[str, ...] = ()
    optional: bool = False

    @property
    def intro(self) -> str:
        """Catalog key of the one-sentence instruction under the title."""
        return f"substep.{self.key}.intro"


@dataclass(frozen=True)
class Stage:
    number: int
    substeps: tuple[SubStep, ...]


# The contract items outside the execution configuration (A3), except the used seeds.
CONTRACT_ITEMS = ("U01", "U03", "U09", "U11", "U17", "U18", "U24", "U26", "U27", "U28")

STAGES: tuple[Stage, ...] = (
    Stage(
        1,
        (
            SubStep(
                "profile.decision",
                "substep.profile.decision",
                "profile",
                ("A1.01", "A1.02", "A1.03"),
            ),
            SubStep(
                "profile.condition",
                "substep.profile.condition",
                "profile",
                ("A1.04",),
                ("earlier",),
            ),
            SubStep(
                "profile.quality",
                "substep.profile.quality",
                "profile",
                ("A1.05", "A1.06"),
                ("earlier",),
            ),
            SubStep(
                "profile.budget",
                "substep.profile.budget",
                "profile",
                ("A1.07", "A1.08", "A1.09"),
                ("earlier",),
            ),
            SubStep("profile.gate", "substep.profile.gate", "profile", ("gate1",), ("earlier",)),
        ),
    ),
    Stage(
        2,
        (
            SubStep("cards.list", "substep.cards.list", "cards", ("sheet_list",), ("profile",)),
            SubStep(
                "cards.identity",
                "substep.cards.identity",
                "cards",
                ("A2.01", "A2.02", "A2.03"),
                ("profile",),
            ),
            SubStep(
                "cards.parameters",
                "substep.cards.parameters",
                "cards",
                ("A2.04", "A2.05", "A2.06"),
                ("earlier",),
            ),
            SubStep(
                "cards.family",
                "substep.cards.family",
                "cards",
                ("A2.07", "A2.08", "A2.09", "A2.10"),
                ("earlier",),
            ),
            SubStep(
                "cards.gate",
                "substep.cards.gate",
                "cards",
                ("comparison_set", "gate2"),
                ("sheets",),
            ),
        ),
    ),
    Stage(
        3,
        (
            SubStep(
                "contract.scenario",
                "contract.section.scenario",
                "contract",
                ("scenario",),
                ("profile", "sheets"),
            ),
            SubStep(
                "contract.reference_plan",
                "contract.section.reference_plan",
                "contract",
                ("reference_plan",),
                ("profile", "sheets"),
            ),
            SubStep(
                "contract.conditions",
                "contract.section.conditions",
                "contract",
                ("conditions",),
                ("profile", "sheets"),
            ),
            SubStep(
                "contract.requirements",
                "contract.section.requirements",
                "contract",
                ("requirements",),
                ("profile", "sheets"),
            ),
            SubStep(
                "contract.campaigns",
                "contract.section.campaigns",
                "contract",
                ("execution", "campaigns", "U08"),
                ("profile", "sheets"),
            ),
            SubStep(
                "contract.items",
                "substep.contract.items",
                "contract",
                CONTRACT_ITEMS,
                ("profile", "sheets"),
            ),
            SubStep(
                "contract.precheck",
                "precheck.header",
                "contract",
                ("derived_values", "contract_items", "precheck"),
                ("contract",),
            ),
        ),
    ),
    Stage(
        4,
        (
            SubStep(
                "reference.r",
                "substep.reference.r",
                "reference",
                ("reference_r",),
                ("contract",),
            ),
            SubStep(
                "reference.gate", "substep.reference.gate", "reference", ("gate3",), ("contract",)
            ),
            SubStep("freeze", "screen.freeze", "freeze", ("freeze",), ("contract",)),
            SubStep(
                "campaign.pilot",
                "substep.campaign.pilot",
                "campaign",
                ("pilot",),
                ("contract",),
                optional=True,
            ),
            SubStep(
                "campaign.main",
                "substep.campaign.main",
                "campaign",
                ("main_campaign",),
                ("contract",),
            ),
        ),
    ),
    Stage(
        5,
        (
            SubStep(
                "results.evaluate",
                "substep.results.evaluate",
                "results",
                ("evaluate",),
                ("campaign",),
            ),
            SubStep(
                "results.declaration",
                "results.record.header",
                "results",
                ("declaration",),
                ("campaign",),
            ),
        ),
    ),
)
