"""Page style of the assistant: palette tokens, prose measure, browser surfaces and blocks.

The theme in ``.streamlit/config.toml`` colors the Streamlit widgets. This module adds what
the theme does not reach: the measure of prose, the text selection, the focus ring, the
sidebar tree, the stage stepper, the form card with its field dividers, the summary
table and the amber confirmation row of an irreversible action. The colors repeat the
theme palette (palette B, chosen by the author on 10/11/2026).
"""

import base64
import json
from pathlib import Path

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

IRREVERSIBLE_PREFIX = "irreversible-"  # key prefix of the amber block of an action
CONFIRMATION_COLUMNS = (5, 2)  # statement on the left, button on the right
HOME_KEY = "hs-home"  # the logo button that opens the study screen
_LOGO = Path(__file__).parent / "assets" / "haltsim-logo.svg"
_LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(_LOGO.read_bytes()).decode()

PALETTE = """
:root{
  --hs-ink:#1F3A5F;--hs-text:#14213D;--hs-muted:#4A5568;--hs-ring:#6B7586;
  --hs-surface:#F2F4F7;--hs-border:#D5DAE1;--hs-selection:#C9D6E8;--hs-row:#DCE5F1;
  --hs-amber:#B7791F;--hs-amber-text:#7A4F0F;--hs-amber-bg:#FBF3E4;
  --hs-green:#1E6B3A;--hs-green-ring:#A8CDB5;
  --hs-red:#B42318;--hs-red-hover:#912018;
}"""

STYLE = f"""<style>{PALETTE}
.hs-sr-only{{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;
  clip:rect(0 0 0 0);white-space:nowrap}}
/* The logo is a button: its label stays for screen readers, the image shows the name. */
.st-key-hs-home .stButton button{{width:13rem;height:3rem;justify-content:flex-start;
  border:0;background:url("{_LOGO_URI}") left center/auto 2.25rem no-repeat;
  color:transparent;padding:0}}
.st-key-hs-home .stButton button:hover{{background-color:transparent;opacity:.85}}
::selection{{background:var(--hs-selection);color:var(--hs-text)}}
.stMainBlockContainer{{max-width:76rem;padding-top:2.5rem}}
[data-testid="stMarkdownContainer"] :is(p,li),
[data-testid="stAlertContentInfo"] p{{max-width:75ch}}
:is(button,a,summary,[role="tab"]):focus-visible{{
  outline:2px solid var(--hs-ink)!important;outline-offset:2px;box-shadow:none!important}}

/* Sidebar tree: one row per sub-step, the icon colored by state, the open row highlighted. */
.st-key-hs-tree{{gap:.125rem}}
.st-key-hs-tree [data-testid="stTooltipHoverTarget"]{{justify-content:flex-start!important}}
.st-key-hs-tree .stButton button{{width:100%;justify-content:flex-start;text-align:left;
  min-height:2.25rem;padding:.375rem .5rem;border-radius:.375rem;color:var(--hs-text)}}
.st-key-hs-tree .stButton button > div{{justify-content:flex-start;width:100%}}
.st-key-hs-tree .stButton button p{{text-align:left;line-height:1.3;white-space:normal;
  margin:0}}
.hs-stage-open{{margin:.5rem 0 .125rem;padding:.375rem .5rem 0;font-size:.875rem;
  color:var(--hs-text);border-top:1px solid var(--hs-border)}}
.st-key-hs-tree .stButton button:hover{{background:var(--hs-surface);color:var(--hs-ink)}}
[class*="st-key-hs-nav-current"] .stButton button{{background:var(--hs-row);
  color:var(--hs-ink);font-weight:600}}
[class*="st-key-hs-nav-done"] [data-testid="stIconMaterial"]{{color:var(--hs-green)}}
[class*="st-key-hs-nav-attention"] [data-testid="stIconMaterial"]{{color:var(--hs-amber)}}
[class*="st-key-hs-nav-pending"] [data-testid="stIconMaterial"]{{color:var(--hs-ring)}}
[class*="st-key-hs-nav-current"] [data-testid="stIconMaterial"]{{color:var(--hs-ink)}}
[class*="st-key-hs-nav-waiting"] [data-testid="stIconMaterial"]{{color:var(--hs-muted)}}
[class*="st-key-hs-nav-stage-waiting"] [data-testid="stCaptionContainer"] p{{
  color:var(--hs-muted)}}
.st-key-hs-nav-help-help,.st-key-hs-nav-current-help{{border-top:1px solid var(--hs-border);
  margin-top:.5rem;padding-top:.375rem}}
[class*="st-key-hs-nav-stage"] .stButton button p{{font-weight:600}}
[class*="st-key-hs-nav-stage"]{{border-top:1px solid var(--hs-border);padding-top:.375rem;
  gap:0}}
[class*="st-key-hs-nav-stage"] [data-testid="stCaptionContainer"]{{
  margin:-.25rem 0 .25rem 2.25rem}}
[class*="st-key-hs-nav-stage"] [data-testid="stCaptionContainer"] p{{margin:0}}
[class*="st-key-hs-nav-stage-done"] [data-testid="stCaptionContainer"] p{{color:var(--hs-green)}}
[class*="st-key-hs-nav-stage-attention"] [data-testid="stCaptionContainer"] p{{
  color:var(--hs-amber-text)}}
[class*="st-key-hs-substeps-"]{{position:relative;gap:.125rem}}
[class*="st-key-hs-substeps-"]::before{{content:"";position:absolute;left:1.0625rem;
  top:1rem;bottom:1rem;width:1px;background:var(--hs-border)}}
[class*="st-key-hs-substeps-"] [data-testid="stIconMaterial"]{{position:relative;
  background:var(--hs-surface);border-radius:50%}}
[class*="st-key-hs-substeps-"] [class*="st-key-hs-nav-current"] [data-testid="stIconMaterial"]{{
  background:var(--hs-row)}}

/* Form card of a sub-step: one border, a thin line between the fields. */
.st-key-hs-form{{background:#fff}}
[class*="st-key-hs-field-"]{{padding-top:.75rem}}
[class*="st-key-hs-field-"]:not(:first-child){{border-top:1px solid var(--hs-border)}}
[class*="st-key-hs-field-"] [class*="st-key-hs-field-"]{{border-top:0;padding-top:0}}

/* Summary: "campo: valor" rows inside a collapsed expander. */
.hs-summary{{width:100%;border-collapse:collapse;font-size:.875rem;line-height:1.4}}
.hs-summary th,.hs-summary td{{text-align:left;vertical-align:top;padding:.375rem .5rem;
  border-bottom:1px solid var(--hs-border)}}
.hs-summary th{{width:28%;font-weight:600;color:var(--hs-text)}}
.hs-summary td{{color:var(--hs-text)}}
.hs-summary tr:last-child :is(th,td){{border-bottom:0}}

/* Confirmation row of an irreversible action: amber 1px border, pale amber background. */
[class*="st-key-{IRREVERSIBLE_PREFIX}"]{{
  background:var(--hs-amber-bg);border:1px solid var(--hs-amber);border-radius:.5rem;
  padding:1rem 1.25rem}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] .stCheckbox label p{{font-weight:600;
  color:var(--hs-amber-text)}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] [data-testid="stCaptionContainer"] p{{
  color:var(--hs-amber-text);font-style:italic}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] :is(p,li,label,strong){{color:var(--hs-amber-text)}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] button :is(p,strong){{color:inherit}}
[class*="st-key-{IRREVERSIBLE_PREFIX}"] [data-testid="stColumn"]:last-child{{
  display:flex;justify-content:flex-end}}

/* Action buttons: "Abrir o passo" is an outlined ink button; a removal is red. */
[class*="st-key-hs-open-"] .stButton button{{border:1px solid var(--hs-ink);
  color:var(--hs-ink);font-weight:600;background:#fff}}
[class*="st-key-hs-open-"] .stButton button:hover{{background:var(--hs-row)}}
[class*="st-key-hs-danger-"] .stButton button{{background:var(--hs-red);
  border-color:var(--hs-red);color:#fff}}
[class*="st-key-hs-danger-"] .stButton button:hover{{background:var(--hs-red-hover);
  border-color:var(--hs-red-hover);color:#fff}}
[class*="st-key-hs-danger-"] .stButton button p{{color:#fff}}
/* Icon-only buttons (up and down): the text stays for screen readers only. */
[class*="st-key-hs-icon-"] .stButton button [data-testid="stMarkdownContainer"]{{
  position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);
  white-space:nowrap}}
[class*="st-key-hs-icon-"] .stButton button{{min-width:2.5rem;padding:.375rem .5rem}}

/* Stage stepper: done = filled green with a white check; current = filled ink. */
.stepper{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));list-style:none;
  margin:0 0 1.25rem;padding:0}}
.stepper li{{position:relative;display:flex;flex-direction:column;align-items:center;
  text-align:center;padding:0 .375rem;margin:0}}
.stepper li::before{{content:"";position:absolute;top:1.125rem;height:2px;
  left:calc(-50% + 1.5rem);right:calc(50% + 1.5rem);background:var(--hs-border)}}
.stepper li:first-child::before{{display:none}}
.stepper li.reached::before,.stepper li.done + li.done::before{{background:var(--hs-ink)}}
.stepper .number{{box-sizing:border-box;width:2.25rem;height:2.25rem;border-radius:50%;
  display:grid;place-items:center;font-size:.9375rem;font-weight:600;line-height:1;
  background:#fff;color:var(--hs-text);border:2px solid var(--hs-ring)}}
.stepper .number .check{{width:.5rem;height:.9375rem;margin-top:-.1875rem;
  border:solid #fff;border-width:0 3px 3px 0;transform:rotate(45deg)}}
.stepper .done .number{{background:var(--hs-green);border-color:var(--hs-green);color:#fff;
  box-shadow:0 0 0 3px var(--hs-green-ring)}}
.stepper .attention .number{{border-color:var(--hs-amber);color:var(--hs-amber-text)}}
.stepper .current .number{{background:var(--hs-ink);border-color:var(--hs-ink);color:#fff;
  box-shadow:0 0 0 3px var(--hs-selection)}}
.stepper .name{{margin-top:.5rem;font-size:.8125rem;line-height:1.3;color:var(--hs-text);
  text-wrap:balance;overflow-wrap:anywhere}}
.stepper .current .name{{font-weight:700}}
.stepper .status{{font-size:.75rem;line-height:1.3;color:var(--hs-muted)}}
.stepper .done .status{{color:var(--hs-green)}}
.stepper .attention .status{{color:var(--hs-amber-text)}}
.stepper .waiting:not(.current) .number{{border-style:dashed;color:var(--hs-muted)}}
.stepper .waiting .status{{color:var(--hs-muted)}}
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
    """Amber block that holds the confirmation row of an irreversible action."""
    return st.container(key=IRREVERSIBLE_PREFIX + name)


def confirmation_row() -> list[DeltaGenerator]:
    """Left column for the checkbox, statement and short line; right column for the button."""
    return st.columns(CONFIRMATION_COLUMNS, vertical_alignment="center")
