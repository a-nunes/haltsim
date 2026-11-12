"""Help item: the full text of the methodology v1.0, with a section index.

The text is the repository document ``docs/metodologia-experimental-v1.0.md``, read as it
is. Each numbered section (``## 7. Artefatos``) is one expander; the section of the page
address (``?secao=7.1``) or of the index opens, and the page scrolls to it. The document
is in Portuguese; in English, one line above it says so.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

import streamlit as st

from sandbox_aero.study_app import navigation
from sandbox_aero.study_app.help_links import SECTION_QUERY
from sandbox_aero.study_app.i18n import PT_BR, language, t

KEY = navigation.HELP
METHODOLOGY = Path(__file__).parents[3] / "docs" / "metodologia-experimental-v1.0.md"
HEADING = re.compile(r"^(#{2,3})\s+(\d+(?:\.\d+)?)\.?\s+(.*)$")
TARGET_ID = "hs-help-target"  # element the page scrolls to


@dataclass(frozen=True)
class Section:
    """One numbered section of the document: ``7`` (level 2) or ``7.1`` (level 3)."""

    number: str
    title: str  # the heading text, with its number
    level: int
    body: str  # the Markdown after the heading, up to the next numbered heading


def methodology_sections(text: str) -> tuple[str, tuple[Section, ...]]:
    """The text before the first numbered section, then each numbered section in order."""
    preamble: list[str] = []
    sections: list[Section] = []
    lines: list[str] = preamble
    for line in text.splitlines():
        match = HEADING.match(line)
        if match is None:
            lines.append(line)
            continue
        if sections:
            sections[-1] = _with_body(sections[-1], lines)
        hashes, number, title = match.groups()
        sections.append(Section(number, f"{number} {title}".strip(), len(hashes), ""))
        lines = []
    if sections:
        sections[-1] = _with_body(sections[-1], lines)
    return "\n".join(preamble).strip(), tuple(sections)


def _with_body(section: Section, lines: list[str]) -> Section:
    return Section(section.number, section.title, section.level, "\n".join(lines).strip())


def render() -> None:
    back = st.session_state.get(navigation.HELP_FROM, navigation.STUDY)
    navigation.go_button(
        back,
        t("help.back", title=navigation.label(back)),
        key="help.back",
        icon=":material/arrow_back:",
    )
    st.title(t("help.title"))
    if language() != PT_BR:
        st.info(t("help.language"), icon=":material/translate:")
    try:
        text = METHODOLOGY.read_text(encoding="utf-8")
    except OSError:
        st.error(t("help.missing", path=METHODOLOGY.name))
        return
    preamble, sections = methodology_sections(text)
    target = _target(sections)
    st.write(t("help.intro"))
    if preamble:
        with st.expander(t("help.preamble")):
            st.markdown(_without_title(preamble))
    for section in sections:
        if section.level == 2:
            _top_section(section, sections, target)
    if target is not None:
        _scroll_to_target()


def _target(sections: tuple[Section, ...]) -> str | None:
    """The section to open: the index choice, else the page address; None for none."""
    numbers = [section.number for section in sections]
    chosen = st.selectbox(
        t("help.index"),
        numbers,
        index=numbers.index(st.query_params[SECTION_QUERY])
        if st.query_params.get(SECTION_QUERY) in numbers
        else None,
        format_func=lambda number: _title(sections, number),
        placeholder=t("help.choose"),
        key="help.section",
    )
    if chosen is not None and st.query_params.get(SECTION_QUERY) != chosen:
        st.query_params[SECTION_QUERY] = chosen
    return chosen


def _title(sections: tuple[Section, ...], number: str) -> str:
    section = next(section for section in sections if section.number == number)
    indent = "    " if section.level == 3 else ""
    return f"{indent}§{section.title}"


def _top_section(section: Section, sections: tuple[Section, ...], target: str | None) -> None:
    """One level-2 section in an expander, with its level-3 sections inside."""
    children = [s for s in sections if s.level == 3 and s.number.split(".")[0] == section.number]
    opened = target is not None and target.split(".")[0] == section.number
    with st.expander(f"§{section.title}", expanded=opened):
        if target == section.number:
            _mark_target()
        st.markdown(_demoted(section.body))
        for child in children:
            if target == child.number:
                _mark_target()
            st.markdown(f"#### {child.title}\n\n{_demoted(child.body)}")


def _demoted(markdown: str) -> str:
    """Headings inside a section sit below the section title."""
    return re.sub(r"^(#{1,5}) ", lambda match: f"{match[1]}## ", markdown, flags=re.MULTILINE)


def _without_title(preamble: str) -> str:
    return re.sub(r"^# .*$", "", preamble, count=1, flags=re.MULTILINE).strip()


def _mark_target() -> None:
    st.html(f'<span id="{TARGET_ID}"></span>')


def _scroll_to_target() -> None:
    """Scroll the page to the open section once it is drawn."""
    script = (
        "setTimeout(() => document.getElementById("
        f"{json.dumps(TARGET_ID)})?.scrollIntoView({{block: 'start'}}), 300);"
    )
    st.html(f"<script>{script}</script>", unsafe_allow_javascript=True)
