"""Wie die Mitarbeiter heißen. Der Nutzer kann jeden Namen ändern, gespeichert wird in settings.json unter „namen“.

Die Namen sind nur Anzeige. Hermes und die Agenten kennen weiter die Rollen, an Rechten und Aufgaben ändert sich nichts.
"""
import re

STAMM = {"default": "Leo", "security": "Sam", "compliance": "Connie", "network": "Noah", "cloud": "Chloe", "onprem": "Owen", "docs": "Daisy", "pc": "Piper"}
RUF = dict(STAMM)  # gilt gerade
LAENGE = 16


def pruefen(kennung, name, gerade):
    """(sauberer Name oder "" für den ursprünglichen, Fehlertext oder None)"""
    if not isinstance(kennung, str) or kennung not in STAMM:
        return "", "There is no such employee."
    name = re.sub(r"\s+", " ", name if isinstance(name, str) else "").strip()
    if not name or name == STAMM[kennung]:
        name, gilt = "", STAMM[kennung]
    else:
        gilt = name
    if name and not (2 <= len(name) <= LAENGE and re.fullmatch(r"[^\W\d_]+(?:[ '’-][^\W\d_]+)*\.?", name)):
        return "", f"Two to {LAENGE} characters, letters, hyphen and spaces only."
    if any(k != kennung and n.casefold() == gilt.casefold() for k, n in gerade.items()):
        return "", f"Someone else is already called {gilt}."
    return name, None


def setzen(eigene):
    """Übernimmt gespeicherte Namen. Was nicht passt, wird übergangen, dann gilt der ursprüngliche."""
    neu = dict(STAMM)
    for k, n in (eigene if isinstance(eigene, dict) else {}).items():
        sauber, fehler = pruefen(k, n, {})
        if sauber and not fehler:
            neu[k] = sauber
    if len({n.casefold() for n in neu.values()}) == len(neu):  # Tauschen geht, zwei gleiche nicht
        RUF.update(neu)
    else:
        RUF.update(STAMM)
    return eigene_namen()


def eigene_namen():
    return {k: n for k, n in RUF.items() if n != STAMM[k]}


def einsetzen(text):
    """Tauscht in einem festen Text des Dashboards die ursprünglichen Namen aus. Nie auf Nachrichten oder Protokolle anwenden."""
    nach = {STAMM[k]: n for k, n in RUF.items()}

    def tausch(m):
        neu = nach[m[1]]
        return neu if not m[2] else neu + ("’" if neu[-1] in "sßxz" else "s")
    return re.sub(rf"\b({'|'.join(nach)})(s?)\b", tausch, text)
