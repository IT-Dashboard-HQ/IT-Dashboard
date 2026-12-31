"""Was du unter „Vorhaben“ mit einem Klick tust: abschließen, stoppen, anstoßen.

Jeder Klick ist eine Nachricht von dir an den IT-Leiter, nichts weiter. Das Dashboard ändert keine Datei des Teams
und hält keinen laufenden Befehl an. Hier steht nur, was du wann geklickt hast, damit die Seite es sofort zeigt
und nicht erst, wenn das Team es eingetragen hat. Eine Freigabe ist es nie, die gibt es nur in der Mappe."""

import hashlib
import json
import re
import threading
import time
from datetime import datetime

TAG, KURZ = 86400, 1800  # So lange gilt dein Klick auf der Seite, auch wenn das Protokoll noch etwas anderes sagt. Anstoßen: eine halbe Stunde
ARTEN = ("abschluss", "stopp", "weiter")
ABGENOMMEN = re.compile(r"(?<!nicht )\babgenommen\b|(?<!not )(?<!not yet )\bsigned off\b", re.I)


def stand(v):
    """Kürzel für das, was du gerade gesehen hast. Nach einem Klick auf Altes fragt die Seite noch einmal."""
    return hashlib.sha256(json.dumps([v["id"], v["status"], v["felder"]], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def wortlaut(v, art, fehlt=()):
    name = f"{v['id']} ({v['titel']})" if v["id"] else f"The project “{v['titel']}”"
    if art == "abschluss":
        text = (f"{name} is closed for me. "
                + ("Please enter it as completed in the change log and set it to finished in the projects. " if v["id"] else "Please take it off the list of projects. ")
                + "Please move open remarks to the notes so that nothing gets lost. Whatever is still waiting for an approval is not approved by this and will not be carried out.")
        if fehlt:
            text += f" According to the log this is still missing: {', '.join(fehlt)}. I am aware of that, please note it when you close it."
    elif art == "stopp":
        text = (f"I am stopping {name}. From now on please do no more work on it and install nothing new. If something is half changed, bring it into a safe state. "
                "Then tell me briefly what applies now, and enter “on hold” until I start it again.")
    else:
        text = (f"Please carry on now: {name}. First check what is already done, and do nothing twice. If you are finished, enter it. "
                "This is not an approval. If one is still missing, present the request to me.")
    return f"{text}\n\n(Way: dashboard, {datetime.now():%Y-%m-%d}, click under “Projects”.)"


class Handgriffe:
    def __init__(self, datei, schreiben, senden):
        self.datei, self.schreiben, self.senden, self.schloss, self.liste = datei, schreiben, senden, threading.RLock(), []
        try:
            d = json.loads(datei.read_text(encoding="utf-8"))
            self.liste = [e for e in d if isinstance(e, dict) and e.get("art") in ARTEN and isinstance(e.get("zeit"), (int, float)) and isinstance(e.get("nr"), str)]
        except (OSError, ValueError, TypeError):
            pass
        for e in self.liste:  # das Dashboard wurde zwischendurch beendet
            if e.get("status") in ("wartet", "unterwegs"):
                e["status"] = "gesendet" if e["status"] == "unterwegs" else "fehler"

    def _sichern(self):
        self.liste = self.liste[-100:]
        self.schreiben(self.datei, self.liste)

    def merken(self, nachricht, status):
        with self.schloss:
            for e in self.liste:
                if e["nachricht"] == nachricht:
                    e["status"] = status
                    self._sichern()

    def weg(self, nachricht):
        with self.schloss:
            if any(e["nachricht"] == nachricht for e in self.liste):
                self.liste = [e for e in self.liste if e["nachricht"] != nachricht]
                self._sichern()

    def anheften(self, vorhaben, jetzt=None):
        """Setzt jedes Vorhaben dorthin, wo es nach deinem letzten Klick hingehört. Sagt das Protokoll dasselbe, ist der Klick erledigt."""
        jetzt = jetzt or time.time()
        with self.schloss:
            letzte = {e["nr"]: dict(e) for e in self.liste}
        for v in vorhaben:
            v["stand"], v["tat"] = stand(v), None
            if v["spalte"] == "laeuft" and v.get("abgenommen"):  # fertig und abgenommen, es fehlt nur noch dein Blick
                v["spalte"], v["blick"] = "du", True
            e = letzte.get(v["nr"])
            if not e or v["spalte"] == "fertig" or v["spalte"] == "ruht" and e["art"] == "stopp":
                continue
            alter, ziel = jetzt - e["zeit"], {"abschluss": "fertig", "stopp": "ruht"}.get(e["art"])
            if e["status"] == "fehler":
                if alter < TAG:
                    v["tat"] = {**e, "alt": False}
            elif ziel and alter < 7 * TAG:
                v["tat"] = {**e, "alt": alter >= TAG}
                if alter < TAG:
                    v["spalte"], v["blick"] = ziel, False
            elif not ziel and alter < KURZ:
                v["tat"] = {**e, "alt": False}
        return vorhaben

    def ruhig(self, jetzt=None):
        """Nummern, die du gerade abgeschlossen oder gestoppt hast. Dort soll kein Hinweis auf Stillstand kommen."""
        jetzt = jetzt or time.time()
        with self.schloss:
            letzte = {e["nr"]: e for e in self.liste}
        return {nr for nr, e in letzte.items() if e["art"] != "weiter" and e["status"] != "fehler" and jetzt - e["zeit"] < TAG}

    def tun(self, d, vorhaben):
        art, v = d.get("art"), next((v for v in vorhaben if v["nr"] == d.get("nr")), None)
        if art not in ARTEN or not v:
            return {"fehler": "Request not understood"}
        if v["id"] and v["spalte"] == "du" and not v.get("blick"):
            return {"fehler": "You decide about this request in the folder."}
        if v["spalte"] == "fertig":
            return {"fehler": "This is already completed."}
        if art == "stopp" and v["spalte"] == "ruht":
            return {"fehler": "This is already on hold."}
        if v["tat"] and v["tat"]["art"] == art and v["tat"]["status"] != "fehler" and not v["tat"]["alt"]:
            return {"fehler": "You have just sent that."}
        if art == "abschluss" and d.get("stand") != v["stand"]:
            return {"fehler": "Something has just changed here. Please have another look."}
        fehlt = [n for n in ("Done", "Sign-off") if v["id"] and not v.get("blick") and re.match(r"\W*(?:offen|nichts|keine|läuft|open|nothing|none|not yet|running|$)", v["felder"].get(n) or "", re.I)]
        fehlt = [{"Done": "Execution"}.get(n, n) for n in fehlt]
        if art == "abschluss" and fehlt and d.get("trotzdem") is not True:
            return {"fehler": None, "fehlt": fehlt}
        with self.schloss:
            n = self.senden(wortlaut(v, art, fehlt))
            if n["fehler"]:
                return n
            self.liste.append({"nr": v["nr"], "art": art, "zeit": time.time(), "status": "wartet", "nachricht": n["id"]})
            self._sichern()
        return {"fehler": None, "id": n["id"]}
