"""Page style of the assistant: palette tokens, prose measure, browser surfaces and blocks.

The theme in ``.streamlit/config.toml`` colors the Streamlit widgets. This module adds what
the theme does not reach: the measure of prose, the text selection, the focus ring, the
sidebar tree, the stage stepper, the start screen and its guided path, the form card with
its field dividers, the summary table and the amber confirmation row of an irreversible
action. The colors repeat the theme palette (palette B, chosen by the author on 10/11/2026).
"""

import base64
import json
from pathlib import Path

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

IRREVERSIBLE_PREFIX = "irreversible-"  # key prefix of the amber block of an action
CONFIRMATION_COLUMNS = (5, 2)  # statement on the left, button on the right
HOME_KEY = "hs-home"  # the logo button that opens the start screen
_LOGO = Path(__file__).parent / "assets" / "haltsim-logo.svg"
_LOGO_URI = "data:image/svg+xml;base64," + base64.b64encode(_LOGO.read_bytes()).decode()
# Folder icons of the study tree: one 1.75 stroke, drawn as a mask in the text color.
_FOLDER_PATHS = {
    "closed": '<path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v9A1.5 1.5 0 0 1'
    ' 19.5 19h-15A1.5 1.5 0 0 1 3 17.5z"/>',
    "open": '<path d="M3 17.5V6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h7.5A1.5 1.5 0 0 1 20 8.5V10"/>'
    '<path d="M3 17.5 5.6 11a1.5 1.5 0 0 1 1.4-1h13.4a1 1 0 0 1 .9 1.4l-2.6 6.6a1.5 1.5 0 0 1-1.4'
    ' 1H4.5A1.5 1.5 0 0 1 3 17.5z"/>',
}


def _icon_uri(paths: str) -> str:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" '
        f'stroke-width="1.75" stroke-linejoin="round">{paths}</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


_FOLDER_URI = {name: _icon_uri(paths) for name, paths in _FOLDER_PATHS.items()}

PALETTE = """
:root{
  --hs-ink:#1F3A5F;--hs-text:#14213D;--hs-muted:#4A5568;--hs-ring:#6B7586;
  --hs-surface:#F2F4F7;--hs-border:#D5DAE1;--hs-selection:#C9D6E8;--hs-row:#DCE5F1;
  --hs-amber:#B7791F;--hs-amber-text:#7A4F0F;--hs-amber-bg:#FBF3E4;
  --hs-green:#1E6B3A;--hs-green-ring:#A8CDB5;
  --hs-red:#B42318;--hs-red-hover:#912018;
  --hs-green-bg:#EEF6F1;--hs-dot:#C3CAD4;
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
/* Start screen: a centered column with the name, the stage map and the cards. */
.st-key-hs-topbar{{margin:-1rem 0 1.5rem}}
.st-key-hs-topbar .stElementContainer{{width:auto}}
.st-key-hs-start{{max-width:56rem;margin:0 auto;gap:1rem}}
.st-key-hs-start > .stElementContainer h1{{text-align:center;font-size:3rem;line-height:1.1;
  letter-spacing:-.02em;padding:0}}
.st-key-hs-start > .stElementContainer [data-testid="stMarkdownContainer"] p{{
  text-align:center;margin-inline:auto;text-wrap:balance}}
.st-key-hs-start h2{{font-size:1.5rem;padding:1rem 0 0}}
.hs-subtitle{{text-align:center;font-size:1.375rem;color:var(--hs-muted);margin:-.75rem 0 0}}
.hs-stage-map{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));list-style:none;
  max-width:44rem;margin:.25rem auto .75rem;padding:0}}
.hs-stage-map li{{position:relative;display:flex;flex-direction:column;align-items:center;
  text-align:center;margin:0;padding:0 .25rem}}
.hs-stage-map li + li::before{{content:"";position:absolute;top:.875rem;height:1px;
  left:calc(-50% + 1.125rem);right:calc(50% + 1.125rem);background:var(--hs-border)}}
.hs-stage-map .number{{width:1.75rem;height:1.75rem;border-radius:50%;display:grid;
  place-items:center;font-size:.8125rem;color:var(--hs-muted);background:var(--hs-surface);
  border:1px solid var(--hs-border)}}
.hs-stage-map .name{{margin-top:.375rem;font-size:.75rem;line-height:1.3;color:var(--hs-muted);
  text-wrap:balance}}

/* "Continuar de onde parou": pale green card, green heading, the study name in bold. */
.st-key-hs-resume{{background:var(--hs-green-bg);border:1px solid var(--hs-green);
  border-radius:.75rem;padding:1.25rem 1.5rem}}
.st-key-hs-resume h2{{font-size:1.125rem!important;color:var(--hs-green);padding:0!important}}
.st-key-hs-resume [data-testid="stMarkdownContainer"] p{{text-align:left!important}}
.st-key-hs-resume strong{{font-size:1.375rem;color:var(--hs-text)}}
.st-key-hs-resume [data-testid="stCaptionContainer"] p{{color:var(--hs-text);font-size:.9375rem}}
.hs-dots{{display:flex;flex-wrap:wrap;align-items:center;gap:.25rem .75rem}}
.hs-dot-row{{display:inline-flex;gap:.375rem}}
.hs-dot{{width:.75rem;height:.75rem;border-radius:50%;background:var(--hs-dot)}}
.hs-dot.done{{background:var(--hs-green)}}
.hs-dot.current{{background:var(--hs-ink)}}
.hs-dots-text{{font-size:.875rem;color:var(--hs-muted)}}

/* Action cards: icon, title and one sentence; the title button covers the whole card. */
[class*="st-key-hs-action-"]{{position:relative;gap:.25rem;padding:1.25rem;
  transition:border-color .15s ease-out,background-color .15s ease-out}}
[class*="st-key-hs-action-"]:hover{{border-color:var(--hs-ink);background:var(--hs-surface)}}
[class*="st-key-hs-action-"]:focus-within{{outline:2px solid var(--hs-ink);outline-offset:2px}}
[class*="st-key-hs-action-"] :is(.stElementContainer,.stButton,
  [data-testid="stTooltipHoverTarget"],button){{position:static}}
[class*="st-key-hs-action-"] button::after{{content:"";position:absolute;inset:0}}
[class*="st-key-hs-action-"] button:focus-visible{{outline:none!important}}
[class*="st-key-hs-action-"] button{{padding:0;min-height:0;justify-content:flex-start}}
[class*="st-key-hs-action-"] button p{{font-size:1.0625rem;font-weight:600;color:var(--hs-text);
  text-align:left}}
[class*="st-key-hs-action-"] [role="img"]{{font-size:2rem;color:var(--hs-ink)}}
[class*="st-key-hs-action-"] [data-testid="stCaptionContainer"] p{{color:var(--hs-muted)}}
.st-key-hs-help-link button p{{color:var(--hs-ink);text-decoration:underline;
  text-underline-offset:.2em}}

/* Guided path: three connected steps, the folder tree and the example choice. */
.hs-path{{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;
  list-style:none;margin:0 0 1.5rem;padding:0;gap:.5rem 0}}
.hs-path li{{display:flex;align-items:center;gap:.5rem;margin:0}}
.hs-path li + li::before{{content:"";width:clamp(1rem,6vw,4rem);height:1px;
  background:var(--hs-border);margin:0 .75rem}}
.hs-path .number{{box-sizing:border-box;width:2rem;height:2rem;border-radius:50%;display:grid;
  place-items:center;font-size:.875rem;font-weight:600;background:#fff;color:var(--hs-muted);
  border:1px solid var(--hs-ring)}}
.hs-path .number .check{{width:.4375rem;height:.8125rem;margin-top:-.1875rem;border:solid #fff;
  border-width:0 2.5px 2.5px 0;transform:rotate(45deg)}}
.hs-path .done .number{{background:var(--hs-green);border-color:var(--hs-green)}}
.hs-path .current .number{{background:var(--hs-ink);border-color:var(--hs-ink);color:#fff}}
.hs-path .text{{display:flex;flex-direction:column;line-height:1.25}}
.hs-path .name{{font-size:.875rem;color:var(--hs-muted)}}
.hs-path .current .name{{font-weight:700;color:var(--hs-text)}}
.hs-path .status{{font-size:.75rem;color:var(--hs-green)}}
.hs-path .status:empty{{display:none}}
.st-key-hs-path-footer{{margin-top:1.5rem}}
.st-key-hs-folder-tree{{gap:.25rem;padding:1rem 1.25rem}}
.hs-tree-root{{display:flex;align-items:center;gap:.5rem;margin:0;font-size:1rem}}
.hs-folder{{display:inline-block;width:1.375rem;height:1.375rem;flex:none;
  background:var(--hs-ink);-webkit-mask:url("{_FOLDER_URI["closed"]}") center/contain no-repeat;
  mask:url("{_FOLDER_URI["closed"]}") center/contain no-repeat}}
.hs-folder.open{{-webkit-mask-image:url("{_FOLDER_URI["open"]}");
  mask-image:url("{_FOLDER_URI["open"]}")}}
.st-key-hs-tree-studies{{margin-left:.6875rem;padding-left:1.25rem;gap:.125rem;
  border-left:1px solid var(--hs-border)}}
[class*="st-key-hs-study-"]{{position:relative;padding:.375rem .5rem;border-radius:.375rem}}
[class*="st-key-hs-study-"]::before{{content:"";position:absolute;left:-1.25rem;top:50%;
  width:1rem;height:1px;background:var(--hs-border)}}
[class*="st-key-hs-study-"]:hover{{background:var(--hs-surface)}}
[class*="st-key-hs-study-chosen-"],[class*="st-key-hs-study-chosen-"]:hover{{
  background:var(--hs-row)}}
.hs-study{{display:flex;flex-wrap:wrap;align-items:center;gap:.375rem 1rem}}
.hs-study-name{{font-size:1rem;min-width:13rem;overflow-wrap:anywhere}}
.hs-changed{{font-size:.875rem;color:var(--hs-muted);margin-left:auto}}
[class*="st-key-hs-example-"]{{padding:1rem 1.25rem}}
[class*="st-key-hs-example-chosen-"]{{border-color:var(--hs-ink)!important;
  box-shadow:0 0 0 1px var(--hs-ink)}}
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
