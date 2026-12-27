#!/usr/bin/env python3
"""Anmeldung für das IT-Dashboard: Passwort, dazu wahlweise Einmalcode (TOTP) und Rettungscodes.

Zugangsdaten liegen nur lokal in login.json: Passwort und Rettungscodes als Streuwert,
der Schlüssel für die Authenticator-App im Klartext, weil er zum Prüfen gebraucht wird.
Sitzungen leben nur im Arbeitsspeicher, ein Neustart meldet alle ab.
Braucht nur die Standardbibliothek. Erste Fassung vom IT-Leiter, 23.12.2026.
"""
import base64
import hashlib
import hmac
import html
import json
import os
import secrets
import threading
import time
from datetime import datetime
from pathlib import Path

import qr

HIER = Path(__file__).resolve().parent
DATEI = HIER / "login.json"
PROTOKOLL = HIER / "logins.log"

SITZUNGSDAUER = 12 * 3600
TOTP_SCHRITT = 30
TOTP_FENSTER = 1               # eine halbe Minute zurück und vor
MAX_FEHLER = 5
SPERRZEIT = 300                # Sekunden, verdoppelt sich bei jeder weiteren Sperre bis zu einer Stunde
RETTUNGSCODES = 10
PASSWORT_MINDESTLAENGE = 10
RUNDEN = 600_000               # PBKDF2-SHA256; ältere Einträge werden beim Anmelden nachgezogen
RUNDEN_ALT = 260_000
VORMERKDAUER = 900             # so lange wartet ein neuer Schlüssel auf seinen ersten Code
COOKIE = "it_dashboard_session"
COOKIE_SICHER = "__Host-it_dashboard_session"  # verschlüsselt: Der Browser schickt ihn nie im Klartext

SPERRE = threading.RLock()     # Datei und Listen
PRUEFUNG = threading.Lock()    # immer nur ein Anmeldeversuch zugleich, sonst greift die Bremse zu spät
SITZUNGEN = {}
FEHLER = {}
VORGEMERKT = {}
_gelesen = (None, None)


# --------------------------------------------------------------- Werkzeuge

def _streuwert(wert, salz, runden):
    return hashlib.pbkdf2_hmac("sha256", wert.encode("utf-8"), salz, runden)


def _eintrag(wert):
    salz = secrets.token_bytes(16)
    return {"salt": salz.hex(), "runden": RUNDEN, "hash": _streuwert(wert, salz, RUNDEN).hex()}


def _stimmt(wert, eintrag):
    return hmac.compare_digest(_streuwert(wert, bytes.fromhex(eintrag["salt"]), int(eintrag.get("runden", RUNDEN_ALT))),
                               bytes.fromhex(eintrag["hash"]))


def _lesen():
    """Zugangsdaten. None: es gibt noch keine. {}: Datei da, aber unlesbar, dann kommt niemand herein."""
    global _gelesen
    with SPERRE:
        for versuch in range(5):
            try:
                s = DATEI.stat()
                marke = (s.st_mtime_ns, s.st_size)
                if _gelesen[0] != marke:
                    if os.name != "nt" and s.st_mode & 0o077:  # von einer älteren Version: war für alle Konten des Rechners lesbar
                        os.chmod(DATEI, 0o600)
                    daten = json.loads(DATEI.read_text(encoding="utf-8"))
                    if not isinstance(daten, dict) or not {"passwort", "totp", "stand"} <= daten.keys():
                        raise ValueError("Credentials incomplete")
                    _gelesen = (marke, daten)
                return json.loads(json.dumps(_gelesen[1]))
            except FileNotFoundError:
                return None
            except (OSError, ValueError):
                time.sleep(0.05)
        return {}


def _schreiben(daten):
    with SPERRE:
        tmp = DATEI.with_suffix(".tmp")
        # Auf Linux und macOS nur für dein Konto lesbar: Darin steht das Geheimnis, aus dem die Codes entstehen. Unter Windows regelt das der Ordner
        griff = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(griff, "w", encoding="utf-8") as f:
            if os.name != "nt":
                os.fchmod(griff, 0o600)  # falls die Datei von einem abgebrochenen Lauf übrig ist
            f.write(json.dumps(daten, indent=1))
        for versuch in range(20):
            try:
                os.replace(tmp, DATEI)
                return
            except PermissionError:  # Windows: gerade liest noch jemand
                time.sleep(0.05)
        os.replace(tmp, DATEI)


def _totp(schluessel, schritt):
    roh = base64.b32decode(schluessel + "=" * (-len(schluessel) % 8))
    z = hmac.new(roh, schritt.to_bytes(8, "big"), hashlib.sha1).digest()
    v = z[-1] & 0x0F
    return f"{(int.from_bytes(z[v:v + 4], 'big') & 0x7FFFFFFF) % 1_000_000:06d}"


def _schritt(schluessel, code, letzter=0):
    """Zu welcher halben Minute gehört dieser Code? None: zu keiner, oder er wurde schon benutzt."""
    ziffern = "".join(z for z in str(code or "") if z in "0123456789")
    jetzt, treffer = int(time.time() // TOTP_SCHRITT), None
    for s in range(jetzt - TOTP_FENSTER, jetzt + TOTP_FENSTER + 1):
        if hmac.compare_digest(_totp(schluessel, s), ziffern.rjust(6, "x")[:7]) and s > letzter:
            treffer = s
    return treffer


def notieren(ip, was):
    try:
        with PROTOKOLL.open("a", encoding="utf-8") as datei:
            datei.write(f"{datetime.now().isoformat(timespec='seconds')}\t{ip}\t{was}\n")
    except OSError:
        pass


def letzte_eintraege(n=8):
    try:
        zeilen = PROTOKOLL.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]
    except OSError:
        return []
    return [z.split("\t", 2) for z in reversed(zeilen) if z.count("\t") >= 2]


# --------------------------------------------------------------- Zugang

def vorhanden():
    """Gibt es einen Zugang? Eine beschädigte Datei zählt als vorhanden, sonst stünde die Einrichtung wieder offen."""
    return _lesen() is not None


def mfa_an():
    """Fragt die Anmeldung nach dem Code? Nur ein ausdrückliches false schaltet ihn aus. Fehlt der Eintrag, gilt er."""
    return _mfa(_lesen())


def _mfa(daten):
    return (daten or {}).get("mfa") is not False


def codes_uebrig():
    return len((_lesen() or {}).get("codes", []))


def gesperrt(ip):
    with SPERRE:
        return max(0, int(FEHLER.get(ip, {}).get("bis", 0) - time.time()) + 1) if ip in FEHLER else 0


def _gezaehlt(ip, gut):
    with SPERRE:
        if gut:
            FEHLER.pop(ip, None)
            return
        e = FEHLER.setdefault(ip, {"n": 0, "bis": 0, "stufe": 0})
        e["n"] += 1
        if e["n"] >= MAX_FEHLER:
            e.update(n=0, bis=time.time() + min(3600, SPERRZEIT * 2 ** e["stufe"]), stufe=min(e["stufe"] + 1, 10))


def _passwort(daten, passwort):
    return bool(daten) and _stimmt(str(passwort or "")[:1000], daten["passwort"])


def anmelden(ip, passwort, code="", rettung=None):
    """Prüft Passwort und zweiten Faktor. Gibt (gut, Sekunden Sperre) zurück und sagt nicht, was davon falsch war."""
    with PRUEFUNG:
        warten = gesperrt(ip)
        if warten:
            return False, warten
        daten = _lesen()
        gut, zweiter = _passwort(daten, passwort), None
        ohne = bool(daten) and not _mfa(daten)
        if ohne:
            zweiter = -1  # nur das Passwort zählt, auch wenn jemand einen Code mitschickt
        elif daten and rettung is None:
            zweiter = _schritt(daten["totp"]["schluessel"], code, int(daten["totp"].get("letzter", 0)))
        elif daten:
            sauber = "".join(z for z in str(rettung).upper() if z.isalnum())[:20]
            for nr, e in enumerate(daten.get("codes", [])):  # immer alle, sonst verrät die Dauer etwas
                if _stimmt(sauber, e):
                    zweiter = nr
        gut = gut and zweiter is not None
        if gut:
            if ohne:
                pass
            elif rettung is None:
                daten["totp"]["letzter"] = zweiter
            else:
                daten["codes"].pop(zweiter)
            if int(daten["passwort"].get("runden", RUNDEN_ALT)) < RUNDEN:
                daten["passwort"] = _eintrag(passwort)
            _schreiben(daten)
        _gezaehlt(ip, gut)
        notieren(ip, ("Login ok" if gut else "Login failed") + (" (without code)" if ohne else "" if rettung is None else " (Rettungscode)"))
        return gut, 0 if gut else gesperrt(ip)


def mfa_schalten(ip, an, passwort, code):
    """Code bei der Anmeldung ein- oder ausschalten. Beides braucht Passwort und einen gültigen Code aus der App.
    Beim Einschalten enden alle Sitzungen, beim Ausschalten bleiben sie. Gibt (gut, Sekunden Sperre) zurück."""
    with PRUEFUNG:
        warten = gesperrt(ip)
        if warten:
            return False, warten
        daten = _lesen()
        gut, t = _passwort(daten, passwort), (daten or {}).get("totp")
        s = _schritt(t["schluessel"], code, int(t.get("letzter", 0))) if t else None
        gut = gut and s is not None
        if gut:
            t["letzter"] = s
            daten["mfa"] = bool(an)
            if an:
                _neuer_stand(daten)
            else:
                _schreiben(daten)
        _gezaehlt(ip, gut)
        notieren(ip, ("Code at login " + ("switched on" if an else "switched off")) if gut else "Code at login: switching failed")
        return gut, 0 if gut else gesperrt(ip)


def bestaetigen(ip, passwort):
    """Passwort noch einmal prüfen, bevor am Zugang etwas geändert wird."""
    with PRUEFUNG:
        warten = gesperrt(ip)
        if warten:
            return False, warten
        gut = _passwort(_lesen(), passwort)
        _gezaehlt(ip, gut)
        if not gut:
            notieren(ip, "Wrong password while changing the login")
        return gut, 0 if gut else gesperrt(ip)


def passwort_pruefen(neu, wiederholung):
    if len(neu or "") < PASSWORT_MINDESTLAENGE:
        return f"The password needs at least {PASSWORT_MINDESTLAENGE} characters."
    if len(neu) > 1000:
        return "The password is too long."
    return "" if neu == wiederholung else "The two new passwords do not match."


def _neue_codes():
    klar = [secrets.token_hex(4).upper() for _ in range(RETTUNGSCODES)]
    return [f"{c[:4]}-{c[4:]}" for c in klar], [_eintrag(c) for c in klar]


def _neuer_stand(daten):
    """Alle Sitzungen enden, auch auf anderen Geräten."""
    daten["stand"] = secrets.randbelow(2 ** 40)
    _schreiben(daten)
    with SPERRE:
        SITZUNGEN.clear()


def vormerken(**was):
    """Neuer Schlüssel, der erst gilt, wenn die App damit einen richtigen Code gezeigt hat."""
    with SPERRE:
        for k in [k for k, v in VORGEMERKT.items() if v["bis"] < time.time()]:
            del VORGEMERKT[k]
        while len(VORGEMERKT) >= 20:
            VORGEMERKT.pop(next(iter(VORGEMERKT)))
        kennung = secrets.token_urlsafe(24)
        VORGEMERKT[kennung] = {"schluessel": base64.b32encode(secrets.token_bytes(20)).decode(), "bis": time.time() + VORMERKDAUER, "n": 0, **was}
        return kennung


def vorgemerkt(kennung):
    with SPERRE:
        v = VORGEMERKT.get(kennung)
        return v if v and v["bis"] > time.time() and v["n"] < 10 else None


def einloesen(kennung, code):
    """Der erste Code aus der App stimmt: Schlüssel übernehmen. Gibt neue Rettungscodes (nur wenn es noch keine gab) oder None."""
    with SPERRE:
        v = vorgemerkt(kennung)
        s = v and _schritt(v["schluessel"], code)
        if not s:
            if v:
                v["n"] += 1
            return None
        del VORGEMERKT[kennung]
        if "passwort" in v:  # Ersteinrichtung
            if vorhanden():
                return None
            klar, codes = _neue_codes()
            daten = {"angelegt": datetime.now().isoformat(timespec="seconds"), "passwort": v["passwort"], "codes": codes}
        else:
            klar, daten = [], _lesen()
            if not daten:
                return None
            if not daten.get("totp"):  # bisher ganz ohne Code: Rettungscodes gab es noch keine
                klar, daten["codes"] = _neue_codes()
        daten["totp"] = {"schluessel": v["schluessel"], "letzter": s}
        daten["mfa"] = True  # wer eine App verbindet, will den Code
        _neuer_stand(daten)
        return klar


def einrichten_ohne(kennung):
    """Ersteinrichtung nur mit Passwort. Die App lässt sich später verbinden."""
    with SPERRE:
        v = vorgemerkt(kennung)
        if not v or "passwort" not in v or vorhanden():
            return False
        del VORGEMERKT[kennung]
        _neuer_stand({"angelegt": datetime.now().isoformat(timespec="seconds"), "passwort": v["passwort"], "codes": [], "totp": None, "mfa": False})
        return True


def passwort_setzen(neu):
    daten = _lesen()
    if not daten:
        return False
    daten["passwort"] = _eintrag(neu)
    _neuer_stand(daten)
    return True


def codes_erneuern():
    daten = _lesen()
    if not daten:
        return []
    klar, daten["codes"] = _neue_codes()
    _schreiben(daten)
    return klar


def zuruecksetzen():
    """Notfall am PC: Der alte Zugang wird beiseitegelegt, die Einrichtung steht danach nur an diesem PC offen."""
    if DATEI.exists():
        os.replace(DATEI, DATEI.with_name("login.old.json"))
        notieren("PC", "Login reset")


# --------------------------------------------------------------- Sitzungen

def sitzung_neu():
    daten, token = _lesen() or {}, secrets.token_urlsafe(32)
    with SPERRE:
        for k in [k for k, v in SITZUNGEN.items() if v["bis"] < time.time()]:
            del SITZUNGEN[k]
        SITZUNGEN[hashlib.sha256(token.encode()).hexdigest()] = {"bis": time.time() + SITZUNGSDAUER, "stand": daten.get("stand")}
    return token


def sitzung_gueltig(token):
    if not token:
        return False
    with SPERRE:
        k = hashlib.sha256(token.encode()).hexdigest()
        e = SITZUNGEN.get(k)
        if not e:
            return False
        daten = _lesen()
        if e["bis"] < time.time() or not daten or daten["stand"] != e["stand"]:
            if daten != {}:
                SITZUNGEN.pop(k, None)
            return False
        return True


def sitzung_ende(token):
    with SPERRE:
        SITZUNGEN.pop(hashlib.sha256((token or "").encode()).hexdigest(), None)


def andere_beenden(token):
    with SPERRE:
        k = hashlib.sha256((token or "").encode()).hexdigest()
        n = len(SITZUNGEN) - (k in SITZUNGEN)
        for x in [x for x in SITZUNGEN if x != k]:
            del SITZUNGEN[x]
        return n


# --------------------------------------------------------------- Seiten

STIL = """
@font-face{font-family:Saira;src:url(/font/saira.woff2) format("woff2");font-weight:100 900;font-stretch:50% 125%}
*{box-sizing:border-box}
html{color-scheme:dark}
body{margin:0;min-height:100vh;display:grid;place-content:center;justify-items:center;background:#03050d;color:#eef1fb;
 font:400 16px/1.45 Saira,"Segoe UI",sans-serif;padding:28px 16px}
main{width:min(500px,calc(100vw - 32px));background:#0f1424;border:1px solid #2e3858;border-top:4px solid #e0b268;padding:26px 28px 28px}
h1{font-size:25px;font-weight:650;font-stretch:108%;line-height:1.2;margin:0 0 6px}
h2{font-size:18px;font-weight:600;margin:26px 0 4px}
p{margin:0 0 12px;color:#a7b1d1}
label{display:block;margin:14px 0 4px;color:#a7b1d1}
input{display:block;width:100%;margin-top:6px;padding:10px 12px;border:1px solid #3a4770;background:#1a2340;color:#eef1fb;font:inherit}
.code{font-size:22px;letter-spacing:5px;font-variant-numeric:tabular-nums}
:focus-visible{outline:3px solid #ffc145;outline-offset:2px}
button{margin-top:20px;padding:10px 20px;border:0;background:#e0b268;color:#221705;font:inherit;font-weight:600;cursor:pointer}
button:hover{background:#f3cd8c}
.still{background:#232c49;color:#eef1fb}.still:hover{background:#2f3a5e}
.fehler,.gut{padding:9px 13px;margin:14px 0 0}
.fehler{background:#3d1c26;border-left:4px solid #ff6b5e;color:#ffd5d0}.gut{background:#15331f;border-left:4px solid #4fdc8c;color:#c9f5da}
a{color:#a9cdff}
.qr{display:block;width:232px;height:232px;margin:14px 0;shape-rendering:crispEdges}
code,.kodex{font-family:Consolas,monospace}
.kodex{font-size:19px;color:#ffc145;word-spacing:4px;overflow-wrap:anywhere;user-select:all}
ol.codes{margin:10px 0 0;padding:0 0 0 26px;columns:2;font:600 18px/1.9 Consolas,monospace;color:#9fe3bd}
details{border-top:1px solid #2e3858}details:last-of-type{border-bottom:1px solid #2e3858}
summary{padding:12px 2px;cursor:pointer;font-weight:600}summary:hover{color:#ffc145}
details form,.anl{padding:0 0 20px}details p{margin:0}.anl ol{margin:0 0 12px;padding:0 0 0 22px;color:#a7b1d1}.anl li{margin:0 0 10px}.anl b{color:#eef1fb}.abdruck{display:block;font-size:15px;margin-top:4px}
table{width:100%;border-collapse:collapse;font-size:15px}td{padding:4px 12px 4px 0;color:#a7b1d1;vertical-align:top}td:last-child{padding-right:0;color:#eef1fb}
.reihe{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.reihe form{margin:0}
.fuss{margin:22px 0 0}
@media print{body{background:#fff}main{border:0}main,ol.codes,p,h1,h2{color:#000;background:#fff}button,.fuss{display:none}}
"""


def _rahmen(titel, inhalt):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titel}</title><style>{STIL}</style></head><body><main>{inhalt}</main></body></html>""".encode("utf-8")


def _meldung(fehler="", warten=0, gut=""):
    if warten:
        fehler = f"Too many failed attempts. Wait another {'a minute' if warten <= 60 else f'{-(-warten // 60)} Minuten'}."
    return f'<p class="fehler" role="alert">{html.escape(fehler)}</p>' if fehler else f'<p class="gut" role="status">{html.escape(gut)}</p>' if gut else ""


def _passwortfeld(name="passwort", text="Password", neu=False, fokus=False):
    art = f'autocomplete="new-password" minlength="{PASSWORT_MINDESTLAENGE}"' if neu else 'autocomplete="current-password"'
    return f'<label>{text}<input name="{name}" type="password" {art} required{" autofocus" if fokus else ""}></label>'


CODEFELD = '<label>{}<input class="code" name="code" inputmode="numeric" pattern="[0-9 ]{{6,7}}" autocomplete="one-time-code" placeholder="000000" required{}></label>'


def seite_anmelden(fehler="", warten=0, weg=False):
    if _lesen() == {}:
        return _rahmen("IT Dashboard: login", """<h1>Login file damaged</h1><p>The dashboard cannot read your credentials and therefore lets nobody in.</p><p>On the PC, open the folder “dashboard” and run “Zugang neu anlegen”.</p>""")
    if not mfa_an():
        return _rahmen("IT Dashboard: login", f"""<h1>IT-Dashboard</h1>{_meldung(fehler, warten)}
<form method="post" action="/anmelden">{_passwortfeld(fokus=True)}<button>Sign in</button></form>
<p class="fuss">Forgot your password? On the PC, run “Zugang neu anlegen” in the folder “dashboard”.</p>""")
    if weg:
        return _rahmen("IT Dashboard: recovery code", f"""<h1>Sign in with recovery code</h1>
<p>Each code works once. You have {codes_uebrig()} left.</p>{_meldung(fehler, warten)}
<form method="post" action="/anmelden?weg=1">{_passwortfeld(fokus=True)}
<label>Recovery code<input class="code" name="rettung" autocapitalize="characters" autocomplete="off" placeholder="XXXX-XXXX" required></label>
<button>Sign in</button></form>
<p class="fuss"><a href="/anmelden">Sign in with the code from the app</a></p>
<p class="fuss">No codes left either? On the PC, run “Zugang neu anlegen” in the folder “dashboard”.</p>""")
    return _rahmen("IT Dashboard: login", f"""<h1>IT-Dashboard</h1>{_meldung(fehler, warten)}
<form method="post" action="/anmelden">{_passwortfeld(fokus=True)}{CODEFELD.format("Code from the authenticator app", "")}
<button>Sign in</button></form>
<p class="fuss"><a href="/anmelden?weg=1">Don't have your phone? Sign in with recovery code</a></p>""")


def _sprachwahl():
    """Steht in der jeweils anderen Sprache da, damit man sie findet."""
    return '<form method="post" action="/einrichtung"><input type="hidden" name="tun" value="sprache"><button class="still">Auf Deutsch umstellen</button></form>'


def seite_neustart(adresse):
    return _rahmen("IT Dashboard", f"""<meta http-equiv="refresh" content="4;url={html.escape(adresse)}"><h1>One moment</h1><p>The dashboard restarts in the new language.</p>""")


def seite_einrichten(fehler=""):
    return _rahmen("IT Dashboard: set up your login", f"""<h1>Set up your login</h1>
<p>Choose a password. In the next step you can connect an authenticator app.</p>{_meldung(fehler)}
<form method="post" action="/einrichtung"><input type="hidden" name="tun" value="passwort">
{_passwortfeld(text=f"Password, at least {PASSWORT_MINDESTLAENGE} characters", neu=True, fokus=True)}{_passwortfeld("wiederholung", "Repeat password", neu=True)}
<button>Continue</button></form>{_sprachwahl()}""")


def seite_schluessel(kennung, ziel, fehler=""):
    s = VORGEMERKT[kennung]["schluessel"]
    erst = ziel == "/einrichtung"
    alt = "" if erst or not mfa_an() else "<p>Until you confirm the new code, your current app stays valid.</p>"
    ohne = f"""<h2>Prefer just a password?</h2><p>The password is then enough to sign in and approve requests, from other devices in your network too. You can switch the code on later.</p>
<form method="post" action="/einrichtung"><input type="hidden" name="tun" value="ohne"><input type="hidden" name="kennung" value="{kennung}"><button class="still">Continue without code</button></form>""" if erst else ""
    return _rahmen("IT Dashboard: connect authenticator", f"""<h1>Connect authenticator</h1>
<p>Scan the picture with the app (for example Microsoft or Google Authenticator), then enter the code it shows.</p>{alt}
{qr.svg(f"otpauth://totp/IT-Dashboard?secret={s}&issuer=IT-Dashboard")}
<details><summary>Type the key by hand</summary><p class="kodex">{" ".join(s[i:i + 4] for i in range(0, len(s), 4))}</p><p>Type: time-based.</p></details>
{_meldung(fehler)}<form method="post" action="{ziel}"><input type="hidden" name="tun" value="code"><input type="hidden" name="kennung" value="{kennung}">
{CODEFELD.format("Code from the app", " autofocus")}<button>Confirm</button></form>{ohne}
<p class="fuss"><a href="{'/einrichtung' if ziel == '/einrichtung' else '/zugang'}">Cancel</a></p>""")


def seite_codes(codes, ersteinrichtung=False):
    return _rahmen("IT Dashboard: recovery codes", f"""<h1>{"Your login is set up" if ersteinrichtung else "New recovery codes"}</h1>
<p>With one of these codes and your password you can get in when you don't have your phone. Each works once.{"" if ersteinrichtung else " The old codes no longer work."}</p>
<p><b>Write them down now or print the page.</b> They are shown only this once.</p>
<ol class="codes">{"".join(f"<li>{c}</li>" for c in codes)}</ol><p class="fuss"><a href="/">Continue to the dashboard</a></p>""")


def seite_hinweis(port):
    return _rahmen("IT Dashboard: setup missing", f"""<h1>No login set up yet</h1>
<p>This works only on the PC the dashboard runs on. There, open <span class="kodex">http://localhost:{port}</span></p>""")


def _schutzteil(s, form):
    """Verschlüsselung fürs Handy: am PC mit Anleitung, auf anderen Geräten nur der Stand."""
    if not s.get("bis"):
        return form("zertifikat", "Connect phone", "There is no certificate yet. Until then the dashboard is reachable only on this PC.", _passwortfeld(text="Password"), "Create certificate") if s.get("am_pc") else ""
    bis = datetime.fromtimestamp(s["bis"]).strftime("%Y-%m-%d")
    if not s.get("am_pc"):
        return f'<p class="fuss">This connection is encrypted. The certificate is valid until {bis}.</p>' if s.get("sicher") else ""
    adresse = f"https://{s['adressen'][0]}:{s['port']}"
    knapp = "" if s["bis"] - time.time() > 45 * 86400 else f'<p class="fehler">The certificate expires on {bis}. Create a new one below.</p>'
    fremd = "" if not s.get("ip") or s["ip"] in s["adressen"] else f'<p class="fehler">Your PC now has the address {s["ip"]}, the certificate is for {s["adressen"][0]}. Create a new one below.</p>'
    return f"""<details><summary>Connect phone</summary><div class="anl">
<p>Once per phone. After that you can open <b>{adresse}</b> there without a warning.</p>{knapp}{fremd}{qr.svg(f"{adresse}/it-dashboard-ca.crt")}
<ol><li>Connect the phone to the Wi-Fi and scan the picture, on an iPhone in Safari. The browser warns you the first time, which is normal: the certificate is still missing. Open the page anyway.</li>
<li><b>Android:</b> The file is downloaded. In the settings, search for “Install certificate” and choose “CA certificate”. Android then says that the network may be monitored. It says that for every certificate of your own.<br>
<b>iPhone:</b> Allow the download. In the settings, open and install “Profile downloaded”, then switch it on under General, About, Certificate Trust Settings.</li>
<li>Compare the fingerprint (SHA-256) with the one on the phone. Only if they match is it your certificate:<span class="kodex abdruck">{s["abdruck"]}</span></li></ol>
<p>Valid until {bis}, only for this address. Nobody can issue further certificates with it.</p></div></details>
{form("zertifikat", "Create certificate again", "Needed when it expires, when the PC has a new address or when a stranger has used the PC. You then have to install it on the phone again.", _passwortfeld(text="Password"), "Create new certificate")}"""


def _codehinweis():
    return "" if mfa_an() else '<p class="fehler" role="note"><b>Code is off.</b> Your password alone is enough, for approvals too.</p>'


def _codeteil(form):
    """Der Abschnitt für den Code bei der Anmeldung: an, aus oder noch keine App verbunden."""
    felder = _passwortfeld(text="Password") + CODEFELD.format("Code from the authenticator app", "")
    handy = lambda titel, text: form("schluessel", titel, text, _passwortfeld(text="Password"), "Continue")
    if not (_lesen() or {}).get("totp"):
        return handy("Switch on the code at login", "You connect an authenticator app and get ten recovery codes. The login then also asks for the code.")
    if not mfa_an():
        return (form("mfaan", "Switch on the code at login", "The login then asks for password and code again. All other devices are signed out.", felder, "Switch on")
                + handy("Switch on with a new phone or another app", "You get a new picture to scan. As soon as you confirm the first code, the code is switched on."))
    return (form("mfaaus", "Switch off the code at login", "Your password is then enough, on other devices in your network too. Whoever knows it can do everything in the dashboard, including approving requests and risky commands. "
                 "What you approve in Telegram still needs its own code.", felder, "Switch off")
            + handy("New phone or another authenticator app", "You get a new picture to scan. The old app stays valid until the new one is confirmed.")
            + form("codes", f"Renew recovery codes, {codes_uebrig()} left", "You get ten new codes, the old ones then stop working.", _passwortfeld(text="Password"), "Create new codes"))


def seite_zugang(fehler="", warten=0, gut="", offen="", schutz=None, mehr=None):
    form = lambda tun, titel, text, felder, knopf: f"""<details{" open" if offen == tun else ""}><summary>{titel}</summary><form method="post" action="/zugang">
<input type="hidden" name="tun" value="{tun}"><p>{text}</p>{_meldung(fehler, warten) if offen == tun else ""}{felder}<button>{knopf}</button></form></details>"""
    zeile = lambda z, ip, was: f"<tr><td>{html.escape(datetime.fromisoformat(z).strftime('%Y-%m-%d %H:%M'))}<td>{html.escape('this PC' if ip in ('PC', '127.0.0.1') else ip)}<td>{html.escape(was)}"
    log = ""
    for e in letzte_eintraege():
        try:
            log += zeile(*e)
        except ValueError:
            pass
    return _rahmen("IT Dashboard: password and login", f"""<h1>Password and login</h1>{_meldung(gut=gut)}{_codehinweis()}<div style="height:16px"></div>
{form("passwort", "Change password", "All other devices are then signed out.", _passwortfeld(text="Current password") + _passwortfeld("neu", f"New password, at least {PASSWORT_MINDESTLAENGE} characters", neu=True) + _passwortfeld("wiederholung", "Repeat new password", neu=True), "Change password")}
{_codeteil(form)}
{mehr(form) if mehr else ""}{_schutzteil(schutz or {}, form)}
<h2>Recent logins</h2><table>{log}</table>
<div class="reihe"><form method="post" action="/zugang"><input type="hidden" name="tun" value="andere"><button class="still">Sign out all other devices</button></form>
<form method="post" action="/abmelden"><button class="still">Sign out</button></form></div>
<p class="fuss"><a href="/">Back to the dashboard</a></p>""")
