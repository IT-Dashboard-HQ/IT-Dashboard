"""Entscheidungen aus Telegram: Schlüssel des Plugins, eigener Authenticator-Code, Ausblenden.

Hier wird nur geprüft, ob eine Entscheidung wirklich vom Geschäftsführer kommt. Eintragen und verschicken macht
Entscheidungen in dashboard.py. Der Code hat ein eigenes Geheimnis: Damit kommt niemand ins Dashboard, und der
Code fürs Dashboard gibt hier nichts frei. Beide Dateien gehören in die Sperrliste der Agenten:

  approval-token   Schlüssel, mit dem sich das Plugin auf diesem PC ausweist
  approval-code.json    Geheimnis für die Authenticator-App, Schalter für Anträge und für Befehle

Weder Code noch Schlüssel stehen je in einer Antwort, einer Meldung oder im Protokoll.
"""
import hmac
import html
import json
import os
import re
import secrets
import subprocess
import threading
import time
from pathlib import Path

import login as zugang
import qr

HIER = Path(__file__).resolve().parent
TOKEN = HIER / "approval-token"
DATEI = HIER / "approval-code.json"

FRIST = {"kritisch": 600, "sonst": 1800}   # Sekunden ab dem Versand der Nachricht
ZURUECK = 60                               # so lange lässt sich eine Entscheidung zurücknehmen, so lange geht sie auch nicht raus
MAX_JE_ANFRAGE, MAX_GESAMT, SPERRZEIT = 3, 5, 300
TEIL, TEILE = 3500, 6                      # Zeichen je Nachricht, Nachrichten je Antrag
ADRESSEN_SPERREN = False                   # Plan Fassung 4: Nur ausgeblendete Zugangsdaten sperren das Freigeben. True sperrt auch bei Adressen
NONCE = re.compile(r"[0-9a-f]{32}")

SCHLOSS = threading.RLock()
_nonce = {}                                # Kennung -> {"n": Fehlversuche, "zu": verbraucht oder entwertet, "zeit"}
_fehler = {"n": 0, "bis": 0.0, "stufe": 0}
VORGEMERKT = {}


# --------------------------------------------------------------- Dateien

def _nur_ich(datei):
    """Nur dein Konto, SYSTEM und Administratoren dürfen die Datei lesen."""
    if os.name != "nt":
        os.chmod(datei, 0o600)
        return True
    konto = f"{os.environ.get('USERDOMAIN', '')}\\{os.environ.get('USERNAME', '')}"
    lauf = subprocess.run(["icacls", str(datei), "/inheritance:r", "/grant:r", f"{konto}:F", "*S-1-5-18:F", "*S-1-5-32-544:F"],
                          stdin=subprocess.DEVNULL, capture_output=True, creationflags=0x08000000)
    return lauf.returncode == 0


def _ablegen(datei, inhalt):
    """Erst die leere Datei schützen, dann füllen: Der Inhalt liegt nie offen da."""
    neu = datei.with_name(datei.name + ".neu")
    neu.unlink(missing_ok=True)
    neu.touch(mode=0o600)
    if not _nur_ich(neu):
        neu.unlink(missing_ok=True)
        raise OSError("File permissions could not be set")
    neu.write_text(inhalt, encoding="utf-8")
    for versuch in range(20):
        try:
            return os.replace(neu, datei)
        except PermissionError:  # Windows: gerade liest noch jemand
            time.sleep(0.05)
    os.replace(neu, datei)


def token_anlegen():
    if not TOKEN.exists():
        _ablegen(TOKEN, secrets.token_hex(32))


def token_stimmt(kopf):
    try:
        soll = TOKEN.read_text(encoding="utf-8").strip()
    except (OSError, ValueError):
        return False
    return bool(re.fullmatch(r"[0-9a-f]{64}", soll)) and hmac.compare_digest(soll.encode(), str(kopf or "").encode("utf-8", "replace"))


def _lesen():
    try:
        d = json.loads(DATEI.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) and isinstance(d.get("schluessel"), str) and d["schluessel"] else {}
    except (OSError, ValueError):
        return {}


def lage():
    """aus: nie eingerichtet oder unlesbar. pause: abgeschaltet. an."""
    d = _lesen()
    return "aus" if not d else "an" if d.get("an") is True else "pause"


def befehle():
    """Riskante Befehle in Telegram: eigener Schalter, aus, bis der Test bestanden ist."""
    return _lesen().get("befehle") is True


def schalten(an, auch_befehle=None):
    with SCHLOSS:
        d = _lesen()
        if not d:
            return False
        d["an"] = bool(an)
        if auch_befehle is not None:
            d["befehle"] = bool(auch_befehle)
        _ablegen(DATEI, json.dumps(d))
        return True


# --------------------------------------------------------------- Einrichten, nur am PC

def vormerken():
    with SCHLOSS:
        VORGEMERKT.clear()
        kennung = secrets.token_urlsafe(24)
        VORGEMERKT[kennung] = {"schluessel": zugang.base64.b32encode(secrets.token_bytes(20)).decode(), "bis": time.time() + 900, "n": 0}
        return kennung


def vorgemerkt(kennung):
    v = VORGEMERKT.get(kennung)
    return v if v and v["bis"] > time.time() and v["n"] < 10 else None


def einloesen(kennung, code):
    with SCHLOSS:
        v = vorgemerkt(kennung)
        s = v and zugang._schritt(v["schluessel"], code)
        if not s:
            if v:
                v["n"] += 1
            return False
        del VORGEMERKT[kennung]
        _ablegen(DATEI, json.dumps({"schluessel": v["schluessel"], "letzter": s, "an": True, "befehle": befehle()}))
        _fehler.update(n=0, bis=0.0, stufe=0)
        return True


def seite_schluessel(kennung, fehler=""):
    s = VORGEMERKT[kennung]["schluessel"]
    return zugang._rahmen("IT Dashboard: code for Telegram", f"""<h1>Code for approvals in Telegram</h1>
<p>Scan the picture with your authenticator app. A new entry “IT-Approval” appears there. It is only for Telegram, your entry for the dashboard stays as it is.</p>
<p>It is safest on a different device than Telegram.</p>
{qr.svg(f"otpauth://totp/IT-Approval:Telegram?secret={s}&issuer=IT-Approval")}
<details><summary>Type the key by hand</summary><p class="kodex">{" ".join(s[i:i + 4] for i in range(0, len(s), 4))}</p><p>Type: time-based.</p></details>
{zugang._meldung(fehler)}<form method="post" action="/zugang"><input type="hidden" name="tun" value="ferncode"><input type="hidden" name="kennung" value="{html.escape(kennung)}">
{zugang.CODEFELD.format("Code from “IT-Approval”", " autofocus")}<button>Confirm</button></form><p class="fuss"><a href="/zugang">Cancel</a></p>""")


def abschnitt(form, am_pc):
    """Der Teil auf der Seite „Passwort und Anmeldung“."""
    l = lage()
    if not am_pc:
        return ""
    stand = {"aus": "Not set up yet. Until then you decide only in the dashboard.", "an": "Switched on. Every decision in Telegram needs the code from “IT-Approval”.",
             "pause": "Switched off. Buttons in Telegram do nothing at the moment."}[l]
    teile = [form("fern", "Approvals in Telegram" + ("" if l == "aus" else ": new code"), stand + (" You get a separate picture to scan." if l == "aus" else " With a new picture, the old entry stops working."),
                  zugang._passwortfeld(text="Password"), "Set up" if l == "aus" else "New picture")]
    if l == "pause":
        teile.append(form("fernan", "Switch approvals in Telegram back on", "The entry in your app stays valid.", zugang._passwortfeld(text="Password"), "Switch on"))
    if l != "aus":
        an = befehle()
        teile.append(form("fernbef", f"Risky commands in Telegram: {'an' if an else 'aus'}", "Hermes asks you before risky commands. " + ("This currently works in Telegram too, always with a code." if an else "When switched on, you can answer this in Telegram too, always with a code. Switch it on only once the team has passed the test.") + " The dashboard recognises passwords in a command by common patterns. In an unusual form, one can appear in the chat.",
                          zugang._passwortfeld(text="Password"), "Switch off" if an else "Switch on"))
    return "".join(teile)


# --------------------------------------------------------------- Code prüfen

def gesperrt():
    return max(0, int(_fehler["bis"] - time.time()) + 1) if _fehler["bis"] > time.time() else 0


def code_pruefen(nonce, code):
    """None: stimmt, die Kennung ist verbraucht. Sonst der Grund. Ein Code gilt einmal und für eine Entscheidung."""
    with SCHLOSS:
        jetzt = time.time()
        for k in [k for k, v in _nonce.items() if v["zeit"] < jetzt - 7200]:
            del _nonce[k]
        d = _lesen()
        if not d or d.get("an") is not True:
            return "Turned off"
        if gesperrt():
            return "Locked"
        e = _nonce.setdefault(nonce, {"n": 0, "zu": False, "zeit": jetzt})
        if e["zu"]:
            return "Question used up"
        s = zugang._schritt(d["schluessel"], code, int(d.get("letzter", 0)))
        if s is None:
            e["n"] += 1
            e["zu"] = e["n"] >= MAX_JE_ANFRAGE
            _fehler["n"] += 1
            if _fehler["n"] >= MAX_GESAMT:
                _fehler.update(n=0, bis=jetzt + min(3600, SPERRZEIT * 2 ** _fehler["stufe"]), stufe=min(_fehler["stufe"] + 1, 10))
            return "Question cancelled" if e["zu"] else "Wrong code"
        d["letzter"] = s
        _ablegen(DATEI, json.dumps(d))  # erst merken, dass er verbraucht ist, dann gelten lassen
        e["zu"] = True
        _fehler.update(n=0, bis=0.0, stufe=0)
        return None


# --------------------------------------------------------------- Was nicht in Telegram stehen darf

GEHEIM = [re.compile(m, re.I | re.S) for m in (
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)",
    r"\b\d{8,11}:[A-Za-z0-9_-]{30,}\b",                                                    # Telegram-Bot
    r"\b(?:sk|pk|ghp|gho|ghs|github_pat|glpat|xox[abpr]|hf|nous)[-_][A-Za-z0-9_-]{16,}\b",  # übliche API-Schlüssel
    r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_-]+)?",                   # JWT
    r"(?<=://)[^\s/@:]+:[^\s/@]+(?=@)",                                                    # Zugang in einer Adresse
    r"(?:\b(?:passwor[td]|kennwort|passwd|pwd|passphrase|token|secret|geheimnis|api[-_ ]?key|bearer)\b[\"'`]?\s*(?:=|:|ist|lautet|\s)\s*[\"'`]?)(?=[^\s\"'`]*\d)(?=[^\s\"'`]*[A-Za-z])[^\s\"'`,;)]{8,}",
    r"(?<![\w-])--?(?:password|passwd|pass|pwd|token|secret|api-?key|passphrase)(?:=|\s+)[\"']?(?![-$%<{\[|])[^\s\"'`]{3,}",       # Schalter in einer Befehlszeile
    r"\b[A-Z][A-Z0-9_]*(?:PASSWORD|PASSWD|TOKEN|SECRET|API_KEY)=[\"']?(?![$%<{\[|.])[^\s\"'`]{3,}",                                    # Umgebungsvariable
    r"(?<![\w-])(?:-u|--user)(?:=|\s+)[\"']?[^\s:\"'`$%<{]+:[^\s\"'`]+",                                                          # curl -u name:wort
    r"\b(?:mysql|mysqldump|mysqladmin|mariadb|mariadb-dump|7z|7za)(?:\.exe)?\b[^\n|;&]*?\s-p(?![$%<{])[^\s\"'`]+",                              # Programme, bei denen -p ein Passwort ist
    r"\bsshpass\s+-p\s*(?![$%<{])\S+|\bdocker\s+login\b[^\n|;&]*?\s-p[=\s]*(?![$%<{])\S+|\b(?:plink|pscp|psftp)(?:\.exe)?\b[^\n|;&]*?\s-pw\s+\S+|\bmosquitto_(?:pub|sub|rr)\b[^\n|;&]*?(?-i:\s-P)\s*(?![$%<{])\S+",
    r"\bAuthorization\s*:\s*\w+\s+[^\s\"'`<$%{]{6,}",
)]
ADRESSE = [re.compile(m, re.I) for m in (r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?(?::\d{1,5})?(?![\w.]*\d)", r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b",
                                         r"(?<![\w:])(?:[0-9a-f]{1,4}:){3,7}[0-9a-f]{1,4}\b|(?<![\w:])(?:[0-9a-f]{1,4}:){1,6}:[0-9a-f:]{0,30}")]


def ausblenden(text):
    """(Text ohne Geheimes und Adressen, was ausgeblendet wurde)"""
    weg = []
    for m in GEHEIM:
        text, n = m.subn("[ausgeblendet]", text)
        if n:
            weg.append("zugangsdaten")
    for m in ADRESSE:
        text, n = m.subn("[Adresse]", text)
        if n:
            weg.append("adresse")
    return text, sorted(set(weg))


def adressen(text, namen=()):
    """(Wie viele Adressen im Text stehen, welche bekannten Geräte er beim Namen nennt).
    Nur Namen, die wörtlich dastehen, höchstens drei. Aus einer Adresse wird nie ein Name abgeleitet."""
    for m in GEHEIM:
        text = m.sub("", text)
    stellen = [(m.start(), n) for n in dict.fromkeys(namen) if n and (m := re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", text, re.I))]
    return sum(len(m.findall(text)) for m in ADRESSE), [n for _, n in sorted(stellen)][:3]


def kurz_pflicht(sicht, fehlt):
    """Ohne vollständige Kurzfassung kein Freigeben in Telegram. Ablehnen geht immer."""
    if fehlt and not sicht["nur_dashboard"]:
        grund = f"The short version is missing: {', '.join(fehlt)}."
        sicht.update(nur_dashboard=True, grund=grund, hinweis=f"{grund} Approval only in the dashboard. Look at it there.")


def ansicht(roh, namen=()):
    """Ein Text, wie er in Telegram stehen darf, und ob dort freigegeben werden kann. Das entscheidet nur das Dashboard, nie das Plugin."""
    text, weg = ausblenden(roh)
    teile, (n, genannt) = teilen(text), adressen(roh, namen)
    grund = ("The text is not readable." if not teile else "The text is too long for Telegram." if len(teile) > TEILE else "Credentials are hidden." if "zugangsdaten" in weg
             else "An address is hidden." if weg and ADRESSEN_SPERREN else "")
    hinweis = ((f"Concerns: {', '.join(genannt)}. " if genannt else "") + ("One address is" if n == 1 else f"{n} addresses are") + " hidden. ") if n else ""
    return {"text_teile": teile[:TEILE], "ausgeblendet": bool(weg), "maskiert": bool(weg), "ausgeblendet_was": weg, "adressen": n, "betrifft": genannt if n else [], "nur_dashboard": bool(grund), "grund": grund,
            "hinweis": f"{'Something is missing here: ' if 'zugangsdaten' in weg and len(teile) <= TEILE else ''}{grund} Approval only in the dashboard. Look at it there." if grund else hinweis + "Approval is possible." if n else ""}


def knapp(text, laenge):
    """Ein kurzer Satz fürs Handy: ohne Geheimes, Adressen und Sternchen, gekürzt am Satz- oder Wortende. Gekürztes endet mit „…“."""
    text = re.sub(r"\s+", " ", re.sub(r"\*\*|`", "", ausblenden(str(text or ""))[0])).strip()
    if len(text) <= laenge:
        return text
    satz = max(text.rfind(z, laenge // 2, laenge) for z in (". ", "! ", "? "))
    return text[:satz + 1] + " …" if satz > 0 else text[:max(text.rfind(" ", 0, laenge - 1), laenge // 2)].rstrip(" ,;:–—-(") + " …"


def teilen(text, laenge=TEIL):
    """In Stücke am Zeilenende, notfalls am Wortende. Es geht kein Zeichen verloren außer Leerraum an der Trennstelle."""
    teile, rest = [], text.strip()
    while len(rest) > laenge:
        i = max(rest.rfind("\n", laenge // 2, laenge), -1)
        i = i if i > 0 else rest.rfind(" ", laenge // 2, laenge)
        i = i if i > 0 else laenge
        teile.append(rest[:i].rstrip())
        rest = rest[i:].lstrip()
    return teile + ([rest] if rest else [])
