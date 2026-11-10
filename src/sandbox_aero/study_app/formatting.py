"""Numbers, dates and paths as the interface shows them, in the session language.

Portuguese uses a dot for thousands and a comma for decimals (1.114,72); English uses the
opposite (1,114.72). A date shows to the minute, in local time. A path inside the study
folder shows relative to it, so the screen does not repeat the long absolute part.
"""

from datetime import datetime
from pathlib import Path

from sandbox_aero.study_app.i18n import PT_BR, language

SIGNIFICANT_DIGITS = 6  # digits of a float without a fixed number of decimals
DATE_TIME_FORMATS = {PT_BR: "%d/%m/%Y %H:%M"}
DATE_FORMATS = {PT_BR: "%d/%m/%Y"}
EN_DATE_TIME, EN_DATE = "%Y-%m-%d %H:%M", "%Y-%m-%d"


def number(value: float | int, *, decimals: int | None = None) -> str:
    """``value`` with thousands separators; ``decimals`` fixes the decimal places."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        return str(value)
    if decimals is not None:
        text = f"{value:,.{decimals}f}"
    elif isinstance(value, int):
        text = f"{value:,}"
    else:
        text = f"{value:,.{SIGNIFICANT_DIGITS}g}"
    if language() != PT_BR:
        return text
    return text.translate(str.maketrans({",": ".", ".": ","}))


def date_time(text: str) -> str:
    """An ISO 8601 date or date and time, to the minute; other text stays as it is."""
    try:
        moment = datetime.fromisoformat(text)
    except (TypeError, ValueError):
        return str(text)
    if "T" not in text and " " not in text.strip():
        return moment.strftime(DATE_FORMATS.get(language(), EN_DATE))
    if moment.tzinfo is not None:
        moment = moment.astimezone()  # local time of the machine that runs the app
    return moment.strftime(DATE_TIME_FORMATS.get(language(), EN_DATE_TIME))


def study_path(path: Path | str, folder: Path) -> str:
    """``path`` relative to the study ``folder`` when it is inside it; else as it is."""
    try:
        return Path(path).absolute().relative_to(folder.absolute()).as_posix()
    except ValueError:
        return str(path)
