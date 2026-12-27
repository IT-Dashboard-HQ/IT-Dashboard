"""Approve or reject from Telegram. The work is done in decisions.py.

This file only picks the language: English as written, or German if the dashboard is set to it.
"""
import importlib.util
from pathlib import Path

_HIER = Path(__file__).resolve().parent
_SPRACHE = _HIER.parents[1] / "it-dashboard" / "language.py"


def _laden():
    pfad, lader = _HIER / "decisions.py", None
    try:
        spec = importlib.util.spec_from_file_location("_dashboard_sprache", _SPRACHE)
        sprache = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sprache)
        if sprache.eingestellt() != "en":
            lader = sprache.Lader("telegram_decisions", str(pfad))
            lader.get_code("telegram_decisions")  # klappt das nicht, bleibt es bei Englisch
    except Exception:
        lader = None
    spec = importlib.util.spec_from_file_location("telegram_decisions", pfad, loader=lader) if lader else importlib.util.spec_from_file_location("telegram_decisions", pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


register = _laden().register
