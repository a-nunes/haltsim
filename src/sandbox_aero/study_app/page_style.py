"""Page style of the assistant: palette tokens, prose measure, browser surfaces and blocks.

The theme in ``.streamlit/config.toml`` colors the Streamlit widgets. This module adds what
the theme does not reach: the measure of prose, the text selection, the focus ring, the
stage stepper and the amber block of an irreversible action. The colors repeat the
theme palette (palette B, chosen by the author on 10/11/2026).
"""

import json

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

IRREVERSIBLE_PREFIX = "irreversible-"  # key prefix of the amber block of an action

PALETTE = """
:root{
  --hs-ink:#1F3A5F;--hs-text:#14213D;--hs-muted:#4A5568;--hs-ring:#6B7586;
  --hs-surface:#F2F4F7;--hs-border:#D5DAE1;--hs-selection:#C9D6E8;
  --hs-amber:#B7791F;--hs-amber-text:#7A4F0F;--hs-amber-bg:#FBF3E4;
}"""

STYLE = f"""<style>{PALETTE}
.hs-sr-only{{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;
  clip:rect(0 0 0 0);white-space:nowrap}}
::selection{{background:var(--hs-selection);color:var(--hs-text)}}
.stMainBlockContainer{{max-width:76rem;padding-top:3rem}}
[data-testid="stMarkdownContainer"] :is(p,li),
[data-testid="stAlertContentInfo"] p{{max-width:75ch}}
:is(button,a,summary,[role="tab"]):focus-visible{{
  outline:2px solid var(--hs-ink)!important;outline-offset:2px;box-shadow:none!important}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"]{{
  background:var(--hs-amber-bg);border:1px solid var(--hs-amber);border-radius:.5rem;
  padding:1rem 1.25rem}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] :is(p,li,label,strong){{color:var(--hs-amber-text)}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] button :is(p,strong){{color:inherit}}
.stepper{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));list-style:none;
  margin:0 0 .5rem;padding:0}}
.stepper li{{position:relative;display:flex;flex-direction:column;align-items:center;
  text-align:center;padding:0 .375rem;margin:0}}
.stepper li::before{{content:"";position:absolute;top:.9375rem;height:2px;
  left:calc(-50% + 1.25rem);right:calc(50% + 1.25rem);background:var(--hs-border)}}
.stepper li:first-child::before{{display:none}}
.stepper li.done + li.done::before{{background:var(--hs-ink)}}
.stepper .number{{box-sizing:border-box;width:2rem;height:2rem;border-radius:50%;
  display:grid;place-items:center;font-size:.875rem;font-weight:600;line-height:1;
  background:#fff;color:var(--hs-text);border:2px solid var(--hs-ring)}}
.stepper .done .number{{background:var(--hs-ink);border-color:var(--hs-ink);color:#fff}}
.stepper .attention .number{{border-color:var(--hs-amber);color:var(--hs-amber-text)}}
.stepper .current .number{{box-shadow:0 0 0 2px #fff,0 0 0 4px var(--hs-ink)}}
.stepper .name{{margin-top:.5rem;font-size:.8125rem;line-height:1.3;color:var(--hs-text);
  text-wrap:balance;overflow-wrap:anywhere}}
.stepper .current .name{{font-weight:700}}
.stepper .status{{font-size:.75rem;line-height:1.3;color:var(--hs-muted)}}
.stepper .attention .status{{color:var(--hs-amber-text)}}
</style>"""


def apply_style() -> None:
    """Add the page style; a style-only ``st.html`` takes no space on the page."""
    st.html(STYLE)


def set_document_language(code: str) -> None:
    """Set ``<html lang>`` to the session language, so a screen reader reads it right.

    Streamlit has no option for the page language; ``st.html`` runs this one-line script.
    """
    st.html(
        f"<script>document.documentElement.lang = {json.dumps(code)};</script>",
        unsafe_allow_javascript=True,
    )


def irreversible_block(name: str) -> DeltaGenerator:
    """Amber block that holds the summary, confirmation and button of an irreversible action."""
    return st.container(key=IRREVERSIBLE_PREFIX + name)
