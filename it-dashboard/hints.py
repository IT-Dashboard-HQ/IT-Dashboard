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

STILL, NACH_NEUSTART, FRISCH = 900, 300, 3 * 86400  # So lange darf nach einer Freigabe Ruhe sein. Kürzer, wenn Hermes danach neu gestartet wurde. Älter als drei Tage: ruhig
FREI = re.compile(r"(?i)\b(?:freigegeben|(?<!not )(?<!not yet )approved)\s+(?:am\s+|on\s+)?(?:(\d{1,2})\.(\d{1,2})\.(\d{4})|(\d{4})-(\d{2})-(\d{2}))")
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


def frei_seit(c):
    """Wann ein Antrag laut Protokoll freigegeben wurde. Gewöhnliche Änderungen gibt der IT-Leiter frei, davon weiß das Dashboard nur aus der Überschrift."""
    m = FREI.search(f"{c['titel']} · {c['status']}")
    try:
        return datetime(*((int(m[3]), int(m[2]), int(m[1])) if m[1] else (int(m[4]), int(m[5]), int(m[6])))).timestamp() if m else 0
    except (ValueError, OverflowError, OSError):
        return 0


def stillstand(akten, entscheidungen, agenten, jetzt, hermes_ab=0, protokoll=0, beschaeftigt=False):
    """Etwas ist freigegeben, von dir oder vom IT-Leiter, laut Protokoll läuft es, aber niemand arbeitet daran. Nur Freigaben der letzten drei Tage, Altes bleibt ruhig."""
    if beschaeftigt or any(a["zustand"] in ("arbeitet", "wartet") for a in agenten):
        return []
    ja = {}
    for e in entscheidungen:  # die letzte Entscheidung zählt
        if e["art"] in ("ja", "nein") and e["status"] not in ("fehler", "zurueckgenommen"):
            ja[e["id"]] = e["zeit"] if e["art"] == "ja" and e["status"] not in ("wartet", "unterwegs") else 0
    for c in akten:  # was du selbst entschieden hast, geht vor
        if c["id"] not in ja and c["art"] == "laeuft":
            ja[c["id"]] = frei_seit(c)
    ja = {k: z for k, z in ja.items() if jetzt - z < FRISCH}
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


# Woher eine Fehlerzeile im eigenen Protokoll stammen kann. In den Text kommt nur, was sicher eine Fehlermeldung des Programms ist. Alles andere bleibt draußen:
# Briefe mit ihrem Betreff, Freigaben, Anmeldungen, Ausgaben von Hermes und jede Zeile, die hier niemand kennt
STELLEN = (r"Instructions after the update|Genehmigung antworten|Telegram-Schlüssel|Answer permission|Genehmigung lesen|Telegram approval|"
           r"Telegram, reading|Telegram-Freigabe|Read permission|Verschlüsselung|Erreichbarkeit|Genehmigungen|Weekly report|Wochenbericht|"
           r"Reachability|Telegram key|Update check|Briefkasten|Certificate|Genehmigung|Nachreichen|Permissions|Encryption|Passing on|Permission|"
           r"Zertifikat|Autostart|Changelog|Messwerte|Aufträge|Readings|Auftrag|History|Update|Inbox|Stand|State|Chat|Jobs|Ping|Job")  # je nach Sprache steht das englische oder das deutsche Wort im Protokoll
ART = r"(?:\[(?:WinError|Errno) -?\d+\]|(?:[a-z_]+\.)*[A-Z]\w*(?:Error|Exception|Expired|Timeout|Refused|Reset)\b)"
EIGENER = re.compile(rf"(?:(?:{STELLEN}):|/api/[a-z-]+) {ART}")
SCHLUSS = re.compile(rf"{ART}(?::|$)")
HERMES_ZEILE = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d+ (?:ERROR|CRITICAL) (?:\[[\w-]+\] )?[\w.]+: ")


def knapp(zeile):
    """Eine Fehlermeldung ohne das, was sie zitiert: In Anführungszeichen und Klammern können ein Dateiname, ein Betreff oder eine Nachricht stehen."""
    zeile = re.sub(r"'[^']*(?:'|$)|\"[^\"]*(?:\"|$)|„[^“]*(?:“|$)|“[^”]*(?:”|$)|\{.*", lambda m: m[0] if re.fullmatch(r"['\"]\w{1,30}['\"]", m[0]) else "[…]", zeile)
    return zeile if len(zeile) <= 160 else zeile[:159] + "…"


def fehlerzeilen(datei, anfang, hoechstens=20):
    """Die letzten Fehler aus einem Protokoll, höchstens 400 KB davon werden gelesen. Ein Traceback gilt nur in seiner genauen Form, die erste fremde Zeile beendet ihn."""
    try:
        with datei.open("rb") as f:
            f.seek(max(0, datei.stat().st_size - 400_000))
            zeilen = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return ""
    aus, spur, stelle = deque(maxlen=hoechstens), False, False
    for z in zeilen:
        if z == "Traceback (most recent call last):":
            spur, stelle = True, False
            aus.append(z)
        elif spur and re.fullmatch(r'  File "[^"]+", line \d+, in [\w<>.]+', z):
            stelle = True
            aus.append(z)
        elif spur and stelle and re.match(r"    \S", z):  # die eine Zeile Programm zu dieser Stelle, danach nur noch Unterstreichung
            stelle = False
            if z.strip(" ~^"):
                aus.append(z[:200])
        elif spur and z.startswith("    ") and not z.strip(" ~^"):
            continue
        elif spur and SCHLUSS.match(z):
            spur = False
            aus.append(knapp(z))
        else:
            spur = False
            if anfang.match(z):
                aus.append(knapp(z))
    return "\n".join(aus)


def problem(version, hier, hermes, stand, profile):
    """Die Angaben zum Ankreuzen. Vorausgewählt ist nichts. Gelesen wird erst, wenn du das Fenster öffnest."""
    eigene = fehlerzeilen(hier / "dashboard.log", EIGENER)
    fremd = fehlerzeilen(hermes / "logs/errors.log", HERMES_ZEILE, 8)
    ja = lambda x: "is connected" if x == "connected" else x or "not set up"
    teile = [
        {"id": "version", "titel": "Version of the dashboard", "text": f"IT-Dashboard {version}"},
        {"id": "windows", "titel": "Computer and Python", "text": f"{platform.system()} {platform.release()} ({platform.version()}), Python {sys.version.split()[0]}"},
        {"id": "hermes", "titel": "Hermes", "text": f"Hermes {stand.get('version') or 'unknown'}, {'is running' if stand.get('laeuft') else 'is not running'}, {profile} agents, Telegram: {ja(stand.get('telegram'))}"},
        {"id": "fehler", "titel": "Last errors of the dashboard", "text": eigene or "No errors in the log."},
        {"id": "hermes_fehler", "titel": "Last errors of Hermes", "text": fremd or "No errors in the log."},
    ]
    return [{**t, "text": sauber(t["text"])} for t in teile]
