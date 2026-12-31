"""Wie viel Guthaben auf dem Nous-Konto noch da ist.

Das Dashboard startet dieses Programm kurz mit dem Python von Hermes. Hermes fragt selbst bei Nous nach, mit der Anmeldung,
die es gerade hat, und erneuert sie dabei nicht. Zurück kommen nur Zahlen. Aufladen oder ändern kann es nichts."""

import json
import math
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta

ALLE, NOCHMAL, FRISCH = 1800, 300, 7200  # alle halbe Stunde; nach einem Fehler früher; danach gilt die Zahl als alt
AM_TAG, FEHLER = 48, 6                   # höchstens so viele Abfragen am Tag; nach so vielen Fehlern hintereinander ist bis morgen Pause
KNAPP_TAGE, KNAPP = 3, 5.0               # Warnung: unter fünf Dollar, oder es reicht gemessen für weniger als drei Tage
MERKEN, ABSTAND = 8 * 86400, 7000         # so lange und höchstens so oft wird ein Betrag für die Messung aufgehoben


def zahl(w):
    return round(float(w), 2) if isinstance(w, (int, float)) and not isinstance(w, bool) and math.isfinite(w) else None


def auswerten(konto):
    """Aus der Antwort von Nous nur die Beträge. Name, Mailadresse und Kennungen bleiben draußen."""
    if konto is None or not getattr(konto, "logged_in", False):
        return {"fehler": "f-login"}
    z, abo = getattr(konto, "paid_service_access_info", None), getattr(konto, "subscription", None)
    f = lambda o, n: zahl(getattr(o, n, None))
    gekauft, vom_abo, alles = f(z, "purchased_credits_remaining"), f(z, "subscription_credits_remaining"), f(z, "total_usable_credits")
    if vom_abo is None:
        vom_abo = f(abo, "credits_remaining")
    if alles is None and (gekauft is not None or vom_abo is not None):
        alles = round((gekauft or 0) + (vom_abo or 0), 2)
    if alles is None:
        return {"fehler": "f-amount"}
    return {"betrag": alles, "gekauft": gekauft, "abo": vom_abo}


def reichweite(betrag, tage, jetzt=None):
    """Für wie viele Tage es noch reicht. Gerechnet wird mit dem Schnitt der letzten sieben Tage, ohne heute und ohne Tage, an denen nichts lief."""
    heute = datetime.fromtimestamp(jetzt or time.time())
    summen = [s for n in range(1, 8) if (s := sum(tage.get((heute - timedelta(days=n)).strftime("%Y-%m-%d"), {}).values())) > 0]
    return round(max(0, betrag) / (sum(summen) / len(summen)), 1) if len(summen) >= 3 else None


def gemessen(verlauf, betrag, jetzt):
    """Für wie viele Tage es reicht, gerechnet mit dem, was Nous wirklich abgebucht hat. Aufladen zählt nicht mit. Erst nach einem ganzen Tag, vorher None."""
    V = verlauf + [[jetzt, betrag]]
    weg, tage = sum(max(0, a[1] - b[1]) for a, b in zip(V, V[1:])), (V[-1][0] - V[0][0]) / 86400
    return round(max(0, betrag) / (weg / tage), 1) if tage >= 1 and weg > 0 else None


def heil(verlauf):
    return [[z, b] for z, b in (x for x in verlauf if isinstance(x, list) and len(x) == 2) if zahl(z) is not None and zahl(b) is not None] if isinstance(verlauf, list) else []


class Guthaben:
    def __init__(self, datei, schreiben, fragen, laeuft, an=lambda: True, vermerken=lambda text: None):
        self.datei, self.schreiben, self.fragen, self.laeuft, self.an, self.vermerken = datei, schreiben, fragen, laeuft, an, vermerken
        self.tag, self.heute, self.pannen = "", 0, 0
        try:
            d = json.loads(datei.read_text(encoding="utf-8"))
            self.wert = d if zahl(d["betrag"]) is not None and zahl(d["zeit"]) is not None else None
            if self.wert:
                self.wert["verlauf"] = heil(d.get("verlauf"))
            if isinstance(d.get("tag"), str) and isinstance(d.get("heute"), int):  # ein Neustart setzt den Zähler nicht zurück
                self.tag, self.heute = d["tag"], d["heute"]
        except (OSError, ValueError, KeyError, TypeError):
            self.wert = None
        self.fehler = ""

    def darf(self, jetzt=None):
        """Eingeschaltet, Hermes läuft, und heute ist noch etwas übrig."""
        tag = datetime.fromtimestamp(jetzt or time.time()).strftime("%Y-%m-%d")
        if tag != self.tag:
            self.tag, self.heute, self.pannen = tag, 0, 0
        return bool(self.an() and self.laeuft() and self.heute < AM_TAG and self.pannen < FEHLER)

    def holen(self, jetzt=None):
        self.heute += 1
        e = self.fragen()
        self.fehler = str(e.get("fehler") or "")
        if self.fehler or zahl(e.get("betrag")) is None:
            self.fehler = self.fehler or "Hermes did not answer."
            self.pannen += 1
            self.vermerken(f"Credit at Nous: request {self.heute} of {AM_TAG} without a result" + (", pause until tomorrow" if self.pannen >= FEHLER else ""))
            return False
        self.pannen = 0
        self.vermerken(f"Credit at Nous: request {self.heute} of {AM_TAG} worked")  # ohne Betrag
        jetzt, verlauf = jetzt or time.time(), (self.wert or {}).get("verlauf") or []
        neu = {k: zahl(e.get(k)) for k in ("betrag", "gekauft", "abo")}
        verlauf = [x for x in verlauf if jetzt - MERKEN < x[0] <= jetzt]
        if not verlauf or jetzt - verlauf[-1][0] >= ABSTAND or neu["betrag"] > verlauf[-1][1]:  # nach dem Aufladen beginnt es beim neuen Betrag
            verlauf.append([jetzt, neu["betrag"]])
        self.wert = neu | {"zeit": jetzt, "tag": self.tag, "heute": self.heute, "verlauf": verlauf}
        try:
            self.schreiben(self.datei, self.wert)
        except OSError as f:
            print("Credit:", f)
        return True

    def stand(self, tage, jetzt=None):
        jetzt = jetzt or time.time()
        if not self.an():
            return {"betrag": None, "stufe": "", "grund": ""}
        if not self.wert:
            return {"betrag": None, "stufe": "", "grund": self.fehler}
        w = {k: v for k, v in self.wert.items() if k != "verlauf"}
        echt = gemessen(self.wert.get("verlauf") or [], w["betrag"], w["zeit"])
        r = echt if echt is not None else reichweite(w["betrag"], tage, jetzt)
        alt = jetzt - w["zeit"] > FRISCH
        stufe = "" if alt else "leer" if w["betrag"] <= 0 else "knapp" if w["betrag"] < KNAPP or echt is not None and echt < KNAPP_TAGE else ""
        return {**w, "reicht": r, "gemessen": echt is not None, "alt": alt, "stufe": stufe, "grund": self.fehler}

    def vergessen(self):
        """Ausgeschaltet: Der letzte Betrag bleibt nicht liegen."""
        self.wert, self.fehler = None, ""
        self.datei.unlink(missing_ok=True)

    def laufen(self):
        time.sleep(30)
        while True:
            gut = False
            try:
                if not self.an():
                    self.vergessen()
                gut = self.darf() and self.holen()
            except Exception as f:  # eine Zahl darf das Dashboard nicht aufhalten
                print("Credit:", type(f).__name__)
            time.sleep(ALLE if gut else NOCHMAL)


def klartext(e):
    """Das eigene Programm kennt die gewählte Sprache nicht und meldet nur ein Kürzel. Den Satz dazu gibt es hier."""
    k, _, art = str(e.get("fehler") or "").partition(":")
    satz = {"f-login": "Hermes is not logged in to Nous right now.", "f-amount": "Nous did not state an amount.", "f-offline": "Nous could not be reached.",
            "f-version": "This Hermes version does not state the credit.", "f-read": f"The credit could not be read ({art})."}
    return {"fehler": satz.get(k, "Hermes did not answer.")} if k else e


def fragen(python, hier, hermes, ohne_fenster):
    """Startet diese Datei mit dem Python von Hermes."""
    try:
        lauf = subprocess.run([python, "-I", str(hier / "balance.py")], input=json.dumps({"heim": str(hermes), "programm": str(hermes / "hermes-agent")}).encode("utf-8"),
                              capture_output=True, timeout=60, creationflags=ohne_fenster)
        return klartext(json.loads(lauf.stdout.decode("utf-8", "replace").strip().splitlines()[-1]))
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return {"fehler": "Hermes did not answer."}


def main():
    auftrag = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    for name in ("PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV"):
        os.environ.pop(name, None)
    os.environ["HERMES_HOME"] = auftrag["heim"]
    os.environ["HERMES_DISABLE_LAZY_INSTALLS"] = "1"  # nur nachfragen, keine Hermes-Aktualisierung anstoßen
    sys.path.insert(0, auftrag["programm"])
    sys.argv = ["hermes"]
    aus, sys.stdout = sys.stdout, sys.stderr  # was Hermes beim Laden schreibt, gehört nicht ins Ergebnis
    ergebnis = {"fehler": "f-offline"}

    def lesen():
        nonlocal ergebnis
        try:
            import hermes_bootstrap  # noqa: F401  bereitet Pfade und Pakete vor, wie beim Befehl hermes
            from hermes_cli.nous_account import stored_token_account_info
            ergebnis = auswerten(stored_token_account_info())
        except ImportError:
            ergebnis = {"fehler": "f-version"}
        except BaseException as f:
            ergebnis = {"fehler": "f-read:" + type(f).__name__}
    faden = threading.Thread(target=lesen, daemon=True)
    faden.start()
    faden.join(40)
    aus.write(json.dumps(ergebnis) + "\n")
    aus.flush()
    os._exit(0)  # ein hängender Abruf darf nichts aufhalten


if __name__ == "__main__":
    main()
