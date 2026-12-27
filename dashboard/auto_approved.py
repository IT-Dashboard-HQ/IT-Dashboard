# What: Lists the commands that Hermes allowed by itself (Smart Approval), read-only
# Why: So that you can see what ran without a question to you
"""Befehle, die Hermes selbst durchgewinkt hat. Nur lesen: Hier wird nichts ausgeführt, nichts freigegeben und nichts gespeichert.

Ein Befehl kann Zugangsdaten enthalten. Darum zeigt die Liste nur, welches Programm lief und wie lang der Befehl war. Den Rest gibt es
gekürzt und nur, wenn keine der Regeln unten anschlägt. Im Zweifel bleibt er weg: Eine Liste von Mustern ist nie vollständig.
"""
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from fnmatch import fnmatch

LISTE_TAGE, ZAEHLUNG_TAGE, HOECHSTENS, REST = 7, 14, 200, 160
MARKE = re.compile(r"auto-approved by smart approval", re.I)
# Programme, denen man Code oder Zugangsdaten mitgibt: davon nie die Argumente. Aufgeteilt statt einzeln, damit keine Übersetzung sie anfasst
CODE = set("powershell pwsh cmd bash sh zsh wsl python python3 py pythonw node npx deno ruby perl php curl wget ssh scp sftp plink pscp putty netsh schtasks reg docker podman "
           "mysql mysqldump mariadb psql sqlite3 sqlcmd mongo redis-cli net net1 wmic mshta cscript wscript rundll32 runas psexec sshpass mosquitto_pub mosquitto_sub mosquitto_passwd "
           "openssl gpg git gh az aws gcloud kubectl setx export set env cmdkey vaultcmd certutil bitsadmin hermes invoke-webrequest invoke-restmethod iwr irm iex invoke-expression".split())
NICHT_ZEIGEN = [re.compile(m, re.I) for m in (
    r"passwor|kennwort|passwd|\bpwd\b|\bpass\b|passphrase|token|secret|geheim|api[-_ ]?key|bearer|credential|zugangsdaten|\bauth|cookie|session_?id|private|\bkey\b|schl(?:ü|ue)ssel",
    r"(?<![\w-])(?:-u|-p|-pw|--user(?:name)?|/user|/u)\b|\buser(?:name)?\s*[=:]|\blogin\b",
    r"[^\s@]+@[^\s@]+\.\w",                                   # E-Mail, Benutzer auf einem Rechner
    r"\\\\[^\s\\]+\\|[a-z][a-z0-9+.-]*://",                      # Freigaben und Adressen mit Schema
    r"\b[0-9a-f]{32,}\b|[A-Za-z0-9+/_-]{32,}={0,2}",          # lange Zeichenketten ohne Namen
    r"\b(?:[a-z0-9-]+\.)+(?:com|net|org|io|de|at|ch|eu|tech|dev|app|cloud|local|lan|home|internal|arpa|fritz\.box)\b",
    r"[\\/](?:users|home|benutzer)[\\/]",                       # im Pfad steht der Benutzername
    r"\$\{?\w|%\w+%|`",                                        # Platzhalter und verschachtelte Aufrufe
)]


def programm(befehl):
    """Das erste Wort, ohne Pfad und Endung. Leer, wenn es kein gewöhnlicher Programmname ist, etwa weil davor ein Wert gesetzt wird."""
    m = re.match(r"\s*(?:&\s*)?(?:\"([^\"]+)\"|'([^']+)'|(\S+))", befehl)
    wort = re.split(r"[\\/]", next((g for g in m.groups() if g), "").rstrip(";,"))[-1] if m else ""
    wort = re.sub(r"\.(?:exe|cmd|bat|ps1|sh|py)$", "", wort, flags=re.I)
    return wort if re.fullmatch(r"[A-Za-z][A-Za-z0-9_+-]{0,23}", wort) else ""


def anzeigen(befehl, sperren=(), geheim=(), adresse=()):
    """Was von einem Befehl in der Liste stehen darf. Der Befehl selbst verlässt diese Funktion nie ungeprüft."""
    aus = {"programm": programm(befehl), "laenge": len(befehl), "befehl": "", "gekuerzt": False, "maskiert": False, "grund_maskiert": [], "details": False}
    worte = {re.sub(r"\.(?:exe|cmd|bat)$", "", re.split(r"[\\/]", w)[-1]) for w in re.split(r"[\s;|&(){}\"'`<>=]+", befehl.lower())}
    if not aus["programm"]:
        aus.update(maskiert=True, grund_maskiert=["unknown"])
    elif aus["programm"].lower() in CODE or worte & CODE:
        aus.update(maskiert=True, grund_maskiert=["code"])
    elif any(m.search(befehl) for m in (*NICHT_ZEIGEN, *geheim)) or any(fnmatch(befehl.lower(), s.lower()) for s in sperren):
        aus.update(maskiert=True, grund_maskiert=["credentials"])
    else:
        text = befehl.strip()[len(re.match(r"\s*(?:\"[^\"]+\"|'[^']+'|\S+)", befehl)[0].strip()):]
        for m in adresse:
            text = m.sub("[address]", text)
        text = re.sub(r"\s+", " ", "".join(z if z.isprintable() else " " for z in text)).strip()
        if text:
            aus.update(details=True, gekuerzt=len(text) > REST, befehl=text[:REST].rstrip() + (" …" if len(text) > REST else ""))
    return aus


def sperrliste(datei):
    """Die Muster unter approvals.deny in einer config.yaml. Sie werden nur angewendet, nie angezeigt."""
    muster, an, tief = [], False, 0
    for z in datei.read_text(encoding="utf-8").splitlines():
        if not z.strip() or z.lstrip().startswith("#"):
            continue
        ein = len(z) - len(z.lstrip())
        if ein == 0:
            an = z.startswith("approvals:")
            tief = 0
        elif an and re.match(r"\s+deny:", z):
            tief = ein
            muster += [a or b for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", z)]
        elif an and tief and ein >= tief and z.lstrip().startswith("-"):
            muster.append(z.lstrip()[1:].strip().strip("'\""))
        elif an and tief:
            tief = 0
    return [m for m in muster if m]


def durchgewinkt(inhalt):
    """Steht im Ergebnis eines Werkzeugs, dass Hermes selbst zugestimmt hat? Ein Text, der darüber nur berichtet, zählt nicht."""
    try:
        d = json.loads(inhalt)
        return isinstance(d, dict) and bool(MARKE.search(str(d.get("approval") or d.get("note") or "")))
    except ValueError:
        return bool(MARKE.search(inhalt[-600:]))


def lesen(db, ab):
    """[(Aufruf, Zeit, Werkzeug, Sitzung, Befehl oder None)], je Aufruf einmal, mit der ersten Zeit."""
    spalten = {z[1] for z in db.execute("pragma table_info(messages)")}
    werkzeug = "tool_name" if "tool_name" in spalten else "''"
    funde = {}
    for ruf, zeit, name, sitzung, inhalt in db.execute(
            f"select tool_call_id, timestamp, {werkzeug}, session_id, content from messages where role='tool' and timestamp>? "
            "and content like '%auto-approved by smart approval%' order by timestamp", (ab,)):
        if ruf not in funde and durchgewinkt(inhalt or ""):
            funde[ruf] = [zeit, name or "", sitzung, None]
    if funde:
        for (aufrufe,) in db.execute("select tool_calls from messages where role='assistant' and tool_calls is not null and timestamp>?", (ab - 86400,)):
            try:
                for a in json.loads(aufrufe):
                    f = funde.get(a.get("id") or a.get("call_id"))
                    if f and f[3] is None:
                        werte = (a.get("function") or {}).get("arguments") or "{}"
                        werte = json.loads(werte) if isinstance(werte, str) else werte
                        befehl = werte.get("command") or werte.get("code")
                        f[3] = befehl if isinstance(befehl, str) else None
            except (ValueError, AttributeError, TypeError):
                continue
    return [(k, *v) for k, v in funde.items()]


def uebersicht(profile, oeffnen, geheim=(), adresse=(), jetzt=None):
    """profile: [(Kennung, Ordner)]. oeffnen(datei) ist ein Kontext und liefert eine Datenbank, die nur gelesen wird."""
    jetzt = jetzt or datetime.now()
    heute = jetzt.replace(hour=0, minute=0, second=0, microsecond=0)
    ab, ab_liste = (heute - timedelta(days=ZAEHLUNG_TAGE - 1)).timestamp(), (heute - timedelta(days=LISTE_TAGE - 1)).timestamp()
    alle, unlesbar, sperren, ohne_sperren = [], [], [], False
    for _, ordner in profile:
        try:
            if (ordner / "config.yaml").exists():
                sperren += sperrliste(ordner / "config.yaml")
        except (OSError, ValueError):
            ohne_sperren = True  # ohne die Liste wird kein Rest gezeigt
    for kennung, ordner in profile:
        if not (ordner / "state.db").exists():
            continue
        try:
            with oeffnen(ordner / "state.db") as db:
                alle += [(kennung, *f) for f in lesen(db, ab)]
        except Exception as fehler:
            print("Auto-approved commands, not readable:", kennung, type(fehler).__name__)  # nie der Inhalt
            unlesbar.append(kennung)
    alle.sort(key=lambda f: f[2], reverse=True)
    zahl = Counter((f"{datetime.fromtimestamp(f[2]):%Y-%m-%d}", f[0]) for f in alle)
    fenster, liste = [f for f in alle if f[2] >= ab_liste], []
    for kennung, ruf, zeit, name, sitzung, befehl in fenster[:HOECHSTENS]:
        z = {"zeit": zeit, "profil": kennung, "werkzeug": name if re.fullmatch(r"[a-z_]{1,40}", name) else "", "sitzung": sitzung if re.fullmatch(r"[\w:.-]{1,80}", str(sitzung)) else ""}
        if befehl is None:
            z.update(programm="", laenge=0, befehl="", gekuerzt=False, maskiert=False, grund_maskiert=[], details=False, fehlt=True)
        else:
            z.update(anzeigen(befehl, sperren, geheim, adresse))
            if ohne_sperren and z["details"]:
                z.update(befehl="", details=False, maskiert=True, grund_maskiert=["unknown"])
        liste.append(z)
    return {"liste": liste, "tage": [{"datum": d, "profil": p, "anzahl": n} for (d, p), n in sorted(zahl.items(), reverse=True)], "anzahl_fenster": len(fenster),
            "anzahl_gesamt": len(alle), "gezeigt": len(liste), "unlesbar": unlesbar, "liste_tage": LISTE_TAGE, "zaehlung_tage": ZAEHLUNG_TAGE, "zeit": jetzt.timestamp()}
