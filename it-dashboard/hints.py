"""Was von selbst auffallen soll: Es geht nichts weiter, ein Mitarbeiter ist angehalten, der Tag wird ungewöhnlich teuer.
Dazu die Angaben für „Problem melden“. Hier wird nur gerechnet und gelesen, nichts angehalten und nichts verschickt."""

import json
import os
import platform
import re
import sys
import time
from collections import deque
from datetime import datetime, timedelta
from statistics import median

import remote_approval as fern

STILL, NACH_NEUSTART = 900, 300  # So lange darf nach einer Freigabe Ruhe sein. Kürzer, wenn Hermes danach neu gestartet wurde
NICHT_DRAN = re.compile(r"termin|verschoben|\bruht\b|wartet|zurückgestellt|reihenfolge|scheduled|postponed|on hold|waiting|appointment", re.I)
# Umgesetzt und abgenommen, es fehlt nur noch dein Blick: Dann steht die Arbeit nicht, sie wartet auf dich
BEI_DIR = re.compile(r"sichtpr\w*|visual check|your check", re.I)


class Ruhe:
    """Hinweise, die du weggeklickt hast. Gilt auf jedem Gerät und übersteht einen Neustart."""

    def __init__(self, datei):
        self.datei, self.weg = datei, {}
        try:
            d = json.loads(datei.read_text(encoding="utf-8"))
            self.weg = {str(k): float(v) for k, v in d.items()}
        except (OSError, ValueError, AttributeError, TypeError):
            pass

    def setzen(self, schluessel, schreiben):
        self.weg = {**{k: v for k, v in self.weg.items() if time.time() - v < 8 * 86400}, schluessel: time.time()}
        schreiben(self.datei, self.weg)


def geparkt(profile, jetzt):
    """Profile, die in Hermes angehalten sind und deshalb keine Aufträge bekommen. Erst nach zwei Minuten: Beim Neustart ist das kurz normal."""
    aus = []
    for p in sorted(profile.iterdir()) if profile.is_dir() else []:
        try:
            seit = (p / "gateway.parked").stat().st_mtime
        except OSError:
            continue
        if (p / "config.yaml").exists() and jetzt - seit > 120:
            aus.append({"id": f"geparkt:{p.name}:{int(seit)}", "art": "geparkt", "agent": p.name, "seit": seit})
    return aus


def stillstand(akten, entscheidungen, agenten, jetzt, hermes_ab=0, protokoll=0, beschaeftigt=False):
    """Du hast etwas freigegeben, laut Protokoll läuft es, aber niemand arbeitet daran. Nur Freigaben vom letzten Tag, Altes bleibt ruhig."""
    if beschaeftigt or any(a["zustand"] in ("arbeitet", "wartet") for a in agenten):
        return []
    ja = {}
    for e in entscheidungen:  # die letzte Entscheidung zählt
        if e["art"] in ("ja", "nein") and e["status"] not in ("fehler", "zurueckgenommen"):
            ja[e["id"]] = e["zeit"] if e["art"] == "ja" and e["status"] not in ("wartet", "unterwegs") else 0
    ja = {k: z for k, z in ja.items() if jetzt - z < 86400}
    regung, aus = max([protokoll, *(a["letzte_zeit"] or 0 for a in agenten)]), []
    for c in akten:
        if BEI_DIR.search(f"{c['titel']} {c['status']}"):
            continue
        if c["id"] not in ja or c["art"] not in ("laeuft", "entschieden") or NICHT_DRAN.search(c["status"] if c["art"] == "laeuft" else re.sub(r"(?i)wartet auf[^·]*", "", c["status"])):
            continue
        seit, neustart = max(regung, ja[c["id"]]), 0
        if hermes_ab > seit - 60:
            neustart = hermes_ab
        if jetzt - max(seit, neustart) > (NACH_NEUSTART if neustart else STILL):
            aus.append({"id": f"still:{c['id']}:{int(seit)}", "art": "still", "nr": c["id"], "titel": c["titel"], "seit": seit, "neustart": neustart or None})
    return aus


def kosten(tage, jetzt=None, grenze=None):
    """tage: {„2026-12-28“: {Agent: Betrag}}. Was üblich ist, lernt das Dashboard aus den letzten 14 Tagen. Vor fünf Tagen mit Kosten urteilt es nicht."""
    heute = datetime.fromtimestamp(jetzt or time.time())
    tag = lambda n: tage.get((heute - timedelta(days=n)).strftime("%Y-%m-%d"), {})
    je, frueher = tag(0), sorted(s for n in range(1, 15) if (s := sum(tag(n).values())) > 0)
    summe = sum(je.values())
    ueblich = median(frueher) if len(frueher) >= 5 else None
    # Zwei Bedingungen: mindestens doppelt so viel wie üblich und mehr als an vier von fünf Tagen. Unter einem halben Dollar mehr meldet sich nichts
    schwelle = max(2 * ueblich, frueher[int(len(frueher) * .8)], ueblich + .5) if ueblich is not None else None
    stufe = ""
    if grenze:
        stufe = "drueber" if summe >= grenze else "nahe" if summe >= .8 * grenze else ""
    if not stufe and schwelle and summe > schwelle:
        stufe = "ungewoehnlich"
    wer = max(je, key=je.get) if summe > 0 else None
    return {"heute": round(summe, 4), "ueblich": ueblich and round(ueblich, 4), "ab": schwelle and round(schwelle, 4), "tage": len(frueher), "grenze": grenze, "stufe": stufe,
            "wer": wer, "anteil": round(je[wer] / summe, 2) if wer else 0}


# --------------------------------------------------------------- Problem melden

# Strenger als in fernfreigabe.py: Hier zählt jedes Wort nach „Passwort“, auch ohne Ziffer. Ausgeblendet wird bis zum Zeilenende, lieber zu viel als zu wenig
WORT = r"[\w-]*(?:passwor[td]|kennwort|passwd|passphrase|\bpwd|geheimnis|secret|token|netz\w*wort|api[-_ ]?key|credentials?|zugangsdaten)[\w-]*"
STRENG = [(re.compile(m, re.I), e) for m, e in (
    (r"(\bcommand:? ['\"]?\[)[^\n]*", r"\1hidden]"),  # Python nennt bei einem Abbruch den ganzen Aufruf, darin kann eine Nachricht stehen
    (rf"({WORT}[\"'`\]]*\s*(?:=>|[=:]|\b(?:ist|is|lautet)\b)\s*)\S[^\n]*", r"\1[hidden]"),
    (r"(\bnet1?(?:\.exe)?[\"']?\s+(?:use|user)\b)[^\n]*", r"\1 [hidden]"),
    (r"(\b(?:cmdkey|runas|psexec\w*|sshpass|winexe|smbclient)(?:\.exe)?\b)[^\n]*", r"\1 [hidden]"),
    (r"((?<![\w/])/(?:pass(?:word)?|user|u|p|rp|ru):?\s*[:=]\s*)\S+", r"\1[hidden]"),
    (r"((?<![\w/])/r[pu]\s+)\S+", r"\1[hidden]"),
    (r"(?<![\w:\\])\\{2,4}[\w.-]+\\{1,2}[^\s\"'<>|]+", "[network share]"),
)]


def sauber(text):
    """Ohne Zugangsdaten, Adressen, Mailadressen, Windows-Namen und lange Nummern. Durch diese Funktion geht jede Angabe, auch die von Hermes."""
    for m, ersatz in STRENG:
        text = m.sub(ersatz, text)
    text = fern.ausblenden(text)[0]
    text = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[mail address]", text)
    text = re.sub(r"(?i)([\\/]users[\\/]+|[\\/]home[\\/]+)[^\\/\s\"'<>|:]+(?: [^\\/\s\"'<>|:]+(?=[\\/]))?", r"\1[name]", text)
    for name in {os.environ.get("USERNAME"), os.environ.get("COMPUTERNAME"), platform.node()}:
        if name and len(name) > 2:
            text = re.sub(rf"(?i)(?<![\w]){re.escape(name)}(?![\w])", "[name]", text)
    return re.sub(r"(?<!\d)\d{7,}(?!\d)", "[number]", text)


def letzte_zeilen(datei, muster=None, hoechstens=20, nie=None):
    """Das Ende eines Protokolls, höchstens 400 KB davon werden gelesen."""
    try:
        with datei.open("rb") as f:
            f.seek(max(0, datei.stat().st_size - 400_000))
            zeilen = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return ""
    aus, folge = deque(maxlen=hoechstens), False
    for z in zeilen:
        treffer = not muster or bool(muster.search(z))
        folge = "Traceback (most recent" in z or folge and (z.startswith((" ", "\t")) or not z.strip())
        if (treffer or folge) and not (nie and nie.search(z)) and z.strip(" \t~^"):  # ohne die Zeilen, die nur unterstreichen
            aus.append(z[:300])
    return "\n".join(aus).strip()


FEHLER = re.compile(r"error|exception|traceback|fehler|failed|not readable", re.I)
# Mit Uhrzeit am Anfang steht dort nur, was jemand getan hat: Briefe mit ihrem Betreff, Freigaben, Anmeldungen. Ein Betreff kann selbst „Fehler“ enthalten
VERMERK = re.compile(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ")
HERMES_FEHLER = re.compile(r" (?:ERROR|CRITICAL) |^\w+(?:Error|Exception)\b")


def problem(version, hier, hermes, stand, profile):
    """Die Angaben zum Ankreuzen. Vorausgewählt ist nichts. Gelesen wird erst, wenn du das Fenster öffnest."""
    # Aus dem Protokoll des Dashboards nur Fehler, nie die Zeilen über Briefe und Anmeldungen
    eigene = letzte_zeilen(hier / "dashboard.log", FEHLER, nie=VERMERK)
    fremd = letzte_zeilen(hermes / "logs/errors.log", HERMES_FEHLER, 8)
    ja = lambda x: "is connected" if x == "connected" else x or "not set up"
    teile = [
        {"id": "version", "titel": "Version of the dashboard", "text": f"IT-Dashboard {version}"},
        {"id": "windows", "titel": "Computer and Python", "text": f"{platform.system()} {platform.release()} ({platform.version()}), Python {sys.version.split()[0]}"},
        {"id": "hermes", "titel": "Hermes", "text": f"Hermes {stand.get('version') or 'unknown'}, {'is running' if stand.get('laeuft') else 'is not running'}, {profile} agents, Telegram: {ja(stand.get('telegram'))}"},
        {"id": "fehler", "titel": "Last errors of the dashboard", "text": eigene or "No errors in the log."},
        {"id": "hermes_fehler", "titel": "Last errors of Hermes", "text": fremd or "No errors in the log."},
    ]
    return [{**t, "text": sauber(t["text"])} for t in teile]
