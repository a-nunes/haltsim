"""T3 contract screen: execution configuration and protocol items of the evidence contract (A3).

The person edits ``a3.execucao`` (the ``study-*`` configuration) and ``a3.protocolo``
(the A3 items that the configuration does not keep). The fields, the comparison set,
the derived values and the checks come from the core. The reference r and the check
and approval of Gate 3 are on T4.
"""

from dataclasses import replace
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_gates import precheck_gate3
from sandbox_aero.study.protocol_registry import comparison_set, new_condition
from sandbox_aero.study.protocol_schema import (
    CAMPAIGN_PARTS,
    CONDITION_KIND,
    CONDITION_MODEL_PARTS,
    CONDITION_PARTS,
    EXECUTION_TOP_PARTS,
    PROTOCOL_FIELDS,
    RATE_PARTS,
    RATE_REQUIREMENTS,
    REFERENCE_PLAN_PARTS,
    REQUIREMENT_PARTS,
    SCENARIO_PARTS,
    U_ITEMS,
    FieldSpec,
    Part,
    Source,
    adverse_parts,
)
from sandbox_aero.study_app import (
    forms,
    gate_panel,
    navigation,
    reference_screen,
    study_session,
    u_items_view,
)

KEY = "contract"
SECTION = "a3"
EXECUTION, PROTOCOL = "execucao", "protocolo"
CONDITIONS, MODEL, REFERENCE = "conditions", "model", "reference"
SEEDS, EXPECTATIONS = "used_seed_purposes", "prior_expectations"
# Protocol field whose parts come from the registry.
ADVERSE = "adverse_assumptions"
# Screen state: a revision that each write bumps, so the widgets start again from disk.
REVISION = "a3.revision"
_PROTOCOL = {spec.key: spec for spec in PROTOCOL_FIELDS}


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Preencha o contrato de evidência (A3, v1.0 §7.3): a configuração de execução e os "
        "itens do protocolo. Salve e faça a conferência prévia. A referência r e o Gate 3 "
        f"ficam na tela {navigation.title(reference_screen.KEY)}."
    )
    saved = study.registry[SECTION]
    key = f"{SECTION}.{st.session_state.get(REVISION, 0)}"
    execution = saved[EXECUTION] or {}
    shown_execution, protocol = _execution_input(execution, saved[PROTOCOL] or {}, key=key)
    protocol = _protocol_input(study.registry, protocol, key=key)
    shown = {**saved, EXECUTION: shown_execution, PROTOCOL: protocol}
    unsaved = shown != saved
    if unsaved:
        st.warning(
            "Há mudanças não salvas. Os valores derivados, a visão U01–U28 e a conferência "
            "prévia usam o A3 salvo."
        )
    if st.button("Salvar", type="primary"):
        _write(study, shown, f"A3 salvo em {study.registry_path}.")
    _condition_actions(study, execution.get(CONDITIONS) or [], disabled=unsaved)
    u_items_view.show_derived_values(study.registry)
    u_items_view.show_u_items(study.registry)
    st.header("Conferência prévia")
    st.caption(
        "Mostra as pendências do Gate 3 sem as da referência r, para orientar o "
        f"preenchimento. A conferência e a aprovação do Gate 3 ficam na tela "
        f"{navigation.title(reference_screen.KEY)}."
    )
    if st.button("Conferir antes da referência"):
        gate_panel.show_pendings(precheck_gate3(study.registry), "A conferência prévia")


def _execution_input(
    execution: dict[str, Any], protocol: dict[str, Any], *, key: str
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Draw the sections of the execution configuration; U08 sits with the seeds."""
    shown = dict(execution)
    with st.expander(_title("Cenário e amostragem", "scenario")):
        _put_parts(shown, "scenario", SCENARIO_PARTS, key=key)
    with st.expander(_title("Referência", "reference_plan")):
        _put_parts(shown, "reference_plan", REFERENCE_PLAN_PARTS, key=key)
        _show_references(execution.get(CONDITIONS) or [])
    with st.expander(_title("Condições", CONDITIONS)):
        conditions = execution.get(CONDITIONS)
        if not conditions:
            st.info("O estudo não tem condições. Inclua a primeira condição abaixo de Salvar.")
        else:
            shown[CONDITIONS] = [
                _condition_input(condition, number, key=f"{key}.{CONDITIONS}.{number}")
                for number, condition in enumerate(conditions, start=1)
            ]
    with st.expander(_title("Requisitos", "requirements")):
        forms.put(
            shown, "requirements", _requirements_input(execution.get("requirements"), key=key)
        )
    with st.expander(_title("Campanhas e sementes", "campaigns")):
        shown = forms.parts_input(EXECUTION_TOP_PARTS, shown, key=f"{key}.top")
        _put_parts(shown, "campaigns", CAMPAIGN_PARTS, key=key)
        protocol = forms.section_input((_PROTOCOL[SEEDS],), protocol, key=f"{key}.{PROTOCOL}")
    return shown, protocol


def _show_references(conditions: list[Any]) -> None:
    st.caption(
        "O valor de r de cada condição vem da referência, na tela "
        f"{navigation.title(reference_screen.KEY)}. "
        "Ele só aparece aqui."
    )
    rows = []
    for condition in conditions:
        reference = (condition.get(REFERENCE) if isinstance(condition, dict) else None) or {}
        rows.append(
            {
                "Condição": str(condition.get("name") if isinstance(condition, dict) else None),
                "r": str(
                    reference.get(
                        "value", f"falta: rode na tela {navigation.title(reference_screen.KEY)}"
                    )
                ),
                "source": str(reference.get("source")),
            }
        )
    if rows:
        st.table(rows)


def _condition_input(condition: Any, number: int, *, key: str) -> Any:
    """Draw one condition and the model of its kind; the reference r stays as it is."""
    if not isinstance(condition, dict):
        st.error(f"A condição {number} não é um objeto: {condition!r}. Remova a condição.")
        return condition
    with st.container(border=True):
        st.subheader(f"Condição {number}: {condition.get('name') or 'sem nome'}")
        shown = forms.parts_input(CONDITION_PARTS, condition, key=key)
        model = condition.get(MODEL) or {}
        kind = forms.parts_input((CONDITION_KIND,), model, key=f"{key}.{MODEL}").get("kind")
        parts = CONDITION_MODEL_PARTS.get(kind, ())
        values = forms.parts_input(parts, model, key=f"{key}.{MODEL}.{kind}")
    if kind is None and not model:
        return shown  # an empty model stays as it is until a kind is chosen
    # Only the keys of the chosen kind stay: the registry refuses the keys of another kind.
    return {
        **shown,
        MODEL: {CONDITION_KIND.key: kind, **{part.key: values.get(part.key) for part in parts}},
    }


def _requirements_input(requirements: Any, *, key: str) -> dict[str, Any] | None:
    st.caption(
        "Em S1, S2 e accuracy, target é a meta m e tolerance é a tolerância t. Com t = m, "
        "o requisito tem limiar único."
    )
    original = requirements if isinstance(requirements, dict) else {}
    shown = forms.parts_input(REQUIREMENT_PARTS, original, key=f"{key}.requirements")
    for name in RATE_REQUIREMENTS:
        st.markdown(f"**{name}**")
        _put_parts(shown, name, RATE_PARTS, key=f"{key}.requirements")
    return shown if shown or requirements is not None else None


def _protocol_input(
    registry: dict[str, Any], protocol: dict[str, Any], *, key: str
) -> dict[str, Any]:
    """Draw the protocol items; U26 is a grid of eligible methods by condition."""
    conditions = [c for c in (registry[SECTION][EXECUTION] or {}).get(CONDITIONS) or [] if c]
    key = f"{key}.{PROTOCOL}"
    with st.expander("Protocolo (a3.protocolo)"):
        st.caption("O U08 (propósitos de semente já usados) fica em Campanhas e sementes.")
        for spec in PROTOCOL_FIELDS:
            if spec.key == EXPECTATIONS:
                rows = tuple(dict.fromkeys(comparison_set(registry)))
                names = (c.get("name") for c in conditions if isinstance(c.get("name"), str))
                grid = forms.grid_input(
                    spec,
                    protocol.get(spec.key),
                    rows=rows,
                    columns=tuple(dict.fromkeys(names)),
                    key=f"{key}.{spec.key}",
                )
                forms.put(protocol, spec.key, grid)
            elif spec.key != SEEDS:
                protocol = forms.section_input((_with_parts(spec, conditions),), protocol, key=key)
    return protocol


def _with_parts(spec: FieldSpec, conditions: list[Any]) -> FieldSpec:
    if spec.key == ADVERSE:
        return replace(spec, parts=adverse_parts(conditions))
    return spec


def _condition_actions(
    study: study_session.Study, conditions: list[Any], *, disabled: bool
) -> None:
    st.subheader("Incluir ou remover condição")
    if st.button("Incluir condição", disabled=disabled):
        number = len(conditions) + 1
        _write_conditions(study, [*conditions, new_condition()], f"Condição {number} incluída.")
    if not conditions:
        return
    number = st.selectbox(
        "Condição a remover",
        range(1, len(conditions) + 1),
        format_func=lambda n: f"{n}. {_condition_name(conditions[n - 1])}",
    )
    confirmed = st.checkbox("Confirmo a remoção da condição, com a referência r dela")
    if st.button("Remover condição", disabled=disabled or not confirmed):
        kept = [c for n, c in enumerate(conditions, start=1) if n != number]
        name = _condition_name(conditions[number - 1])
        _write_conditions(study, kept, f"Condição {number} removida: {name}.")


def _condition_name(condition: Any) -> str:
    return (condition.get("name") if isinstance(condition, dict) else None) or "sem nome"


def _title(label: str, name: str) -> str:
    """Section title with the A3 items that the configuration key ``name`` feeds."""
    items = [
        item.id
        for item in U_ITEMS
        for source in item.sources
        if source.kind is Source.EXECUTION
        and any(where.split(".")[0].removesuffix("[]") == name for where in source.where)
    ]
    return f"{label} ({name}) · {', '.join(dict.fromkeys(items))}"


def _put_parts(shown: dict[str, Any], name: str, parts: tuple[Part, ...], *, key: str) -> None:
    forms.put(shown, name, forms.parts_input(parts, shown.get(name), key=f"{key}.{name}"))


def _write_conditions(study: study_session.Study, conditions: list[Any], message: str) -> None:
    a3 = study.registry[SECTION]
    _write(study, {**a3, EXECUTION: {**(a3[EXECUTION] or {}), CONDITIONS: conditions}}, message)


def _write(study: study_session.Study, a3: dict[str, Any], message: str) -> None:
    if study_session.save_section(study, SECTION, a3):
        st.session_state[REVISION] = st.session_state.get(REVISION, 0) + 1
        study_session.flash(message)
