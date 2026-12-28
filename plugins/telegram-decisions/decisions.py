"""Entscheidungen in Telegram.

Kein Modell beteiligt. Zwei Quellen, ein Ablauf:
  Anträge   GET  /api/entscheidung/offen            -> Nachricht mit Knöpfen
            POST /api/entscheidung-telegram         -> das Dashboard prüft den Code und entscheidet
  Befehle   Warteschlange von Hermes (approval.gate)
            POST /api/entscheidung-anzeige          -> genau diesen Text zeigen
            POST /api/entscheidung-befehl           -> das Dashboard prüft den Code
            nur bei 200: resolve_gateway_approval   -> Hermes führt aus oder lehnt ab

Regeln:
- Nur der Geschäftsführer (Erlaubnisliste von Telegram), nur sein Privatchat, auf Wunsch nur ein Thema darin.
- Einen Knopf zum Freigeben gibt es nur, wenn das Dashboard ausdrücklich `nur_dashboard: false` sagt und jedes Stück
  vorher zugestellt wurde. Fehlt ein Feld oder antwortet das Dashboard nicht, gibt es keinen.
- Der Code steht nie im Protokoll, nie in einer Datei und erreicht keinen Agenten. Protokolliert werden Nummer, Prüfsumme, Ergebnis.
- Ganz oben steht das Wichtigste in wenigen Zeilen. Der ganze Antrag und der ganze Befehl kommen weiter vollständig mit, zugeklappt: Ein Tipp öffnet sie.
- Alles läuft nacheinander in einem Thread. Hook und Knopf legen nur Aufgaben in die Schlange, das Gateway wartet nie darauf.
"""
from __future__ import annotations

import asyncio
import hashlib
import http.client
import json
import os
import queue
import re
import secrets
import threading
import time
from pathlib import Path

HERMES = Path(__file__).resolve().parents[2]   # <Hermes>/plugins/<dieser Ordner>/__init__.py
DASHBOARD = HERMES / "it-dashboard"
TOKEN = DASHBOARD / "approval-token"
ORDNER = HERMES / "state" / "telegram-decisions"


def _wert(name: str, sonst: int, hoechstens: int) -> int:
    """Eine Zahl aus settings.json des Dashboards. Fehlt sie oder ist sie Unsinn, gilt der Standard."""
    try:
        n = json.loads((DASHBOARD / "settings.json").read_text(encoding="utf-8")).get(name, sonst)
        return n if isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= hoechstens else sonst
    except (OSError, ValueError, AttributeError):
        return sonst


PORT = _wert("port", 8790, 65535) or 8790
THEMA = _wert("telegram_thema", 0, 2 ** 53)    # 0: kein Thema, alles im Hauptchat mit dem Bot
CODE_ZEIT = 120        # so lange gilt eine offene Frage nach dem Code
FRAGE_ZEIT = 600       # so lange wartet eine Rückfrage auf deinen Text
FRIST_BEFEHL = 600
TAKT_ANTRAG, TAKT_BEFEHL = 5, 2
RUHE = 20              # ein Antrag muss so lange unverändert sein, bevor er verschickt wird
KNOPF = re.compile(r"ent:(ja|nein|frage|neu|zur):([0-9a-f]{32})")
CODE = re.compile(r"\s*(\d{3})\s?(\d{3})\s*")
VERDECKT = re.compile(r"\*{3}|\[?redacted\]?", re.I)   # Hermes hat selbst schon etwas ausgeblendet
LESART = {"liest": "✅ Only reads, changes nothing.", "ablage": "✅ Only reads and puts the result into its working folder.", "aendert": "🔴 Can change or delete something.",
          "unklar": "🟡 The dashboard cannot say for sure what it does."}
NAMEN = {"main": "Leo (Head of IT)", "default": "Leo (Head of IT)", "pc": "Piper (PC)", "onprem": "Owen (On-prem)", "network": "Noah (Network)",
         "security": "Sam (Security)", "compliance": "Connie (Compliance)", "cloud": "Chloe (Cloud)", "docs": "Daisy (Docs)"}


def _wer(k):
    """Name und Rolle. Eigene Namen stehen in settings.json des Dashboards, sie gelten sofort."""
    fest = NAMEN.get(k)
    if not fest:
        return "An agent"
    try:
        neu = json.loads((TOKEN.parent / "settings.json").read_text(encoding="utf-8")).get("namen", {}).get("default" if k == "main" else k)
    except (OSError, ValueError, AttributeError):
        neu = None
    return "%s (%s" % (neu[:16], fest.split(" (", 1)[1]) if isinstance(neu, str) and neu.strip() else fest

_bot = _schleife = None
_ziel = ""             # Chat des Geschäftsführers. Beim Verbinden und im Hook lesbar, in einem eigenen Thread nicht (secret_scope)
_aufgaben: queue.Queue = queue.Queue()
_thread = None
_z: dict = {"antraege": {}, "befehle": {}}   # Kennung -> Eintrag. Überlebt einen Neustart, enthält nie Text oder Code
_frage: dict | None = None                    # offene Frage nach Code oder Text, nur im Speicher
_gesehen: dict = {}                           # Fassung -> seit wann unverändert, nur im Speicher
_befehle_an = False
_vorab, _zuerst = False, {}   # Hat der Nutzer im Dashboard etwas vorab erlaubt, wartet eine Nachricht kurz: Vielleicht erübrigt sie sich
_themen: list = []                           # (Thema, frühestens): aus Versehen entstandene Themen, die einen Code im Namen tragen


# ------------------------------------------------------------------ Dateien

def _log(text: str) -> None:
    try:
        ORDNER.mkdir(parents=True, exist_ok=True)
        with open(ORDNER / "log.txt", "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text[:200] + "\n")
    except OSError:
        pass


def _laden() -> None:
    try:
        d = json.loads((ORDNER / "zustand.json").read_text(encoding="utf-8"))
        for art in _z:
            if isinstance(d.get(art), dict):
                _z[art] = {k: v for k, v in d[art].items() if isinstance(v, dict) and isinstance(v.get("nonce"), str) and isinstance(v.get("ids"), list)}
    except (OSError, ValueError, AttributeError):
        pass


def _sichern() -> None:
    grenze = time.time() - 86400
    for art in _z:  # Erledigtes nach einem Tag vergessen
        _z[art] = {k: v for k, v in _z[art].items() if v.get("offen") or v.get("zeit", 0) > grenze}
    try:
        ORDNER.mkdir(parents=True, exist_ok=True)
        tmp = ORDNER / "zustand.tmp"
        fd = os.open(tmp, os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(_z, f)
        os.replace(tmp, ORDNER / "zustand.json")
    except OSError as f:
        _log("Save state: %s" % type(f).__name__)


# ------------------------------------------------------------------ Dashboard

def _dashboard(methode: str, weg: str, d: dict | None = None):
    """(Status, Antwort). (0, {}) heißt nicht erreichbar. http.client nimmt keinen Proxy, der Schlüssel bleibt also auf diesem PC."""
    try:
        schluessel = TOKEN.read_text(encoding="utf-8").strip()
        if not re.fullmatch(r"[0-9a-f]{64}", schluessel):
            return 0, {}
        c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=15)
        try:
            c.request(methode, weg, json.dumps(d).encode("utf-8") if d is not None else None,
                      {"Host": "localhost:%d" % PORT, "X-Dashboard-Token": schluessel, "Content-Type": "application/json"})
            a = c.getresponse()
            inhalt = json.loads(a.read().decode("utf-8"))
            return a.status, inhalt if isinstance(inhalt, dict) else {}
        finally:
            c.close()
    except (OSError, ValueError, http.client.HTTPException) as f:
        if not isinstance(f, (FileNotFoundError, ConnectionRefusedError)):
            _log("Dashboard %s: %s" % (weg.rsplit("/", 1)[-1], type(f).__name__))
        return 0, {}


# ------------------------------------------------------------------ Telegram

def _tg(tun: str, still: bool = False, **kw):
    """Ein Aufruf bei Telegram. Gibt das Ergebnis oder None. Fehler stehen mit Namen im Protokoll, nie mit Inhalt."""
    if _bot is None or _schleife is None or not _ziel:
        _log("Telegram: not connected")
        return None

    async def ruf():
        return await getattr(_bot, tun)(chat_id=int(_ziel), **kw)

    for versuch in range(1 if still else 3):
        try:
            return asyncio.run_coroutine_threadsafe(ruf(), _schleife).result(timeout=25)
        except Exception as f:
            _log("Telegram %s: %s (attempt %d)" % (tun, type(f).__name__, versuch + 1))
            if type(f).__name__ in ("TimeoutError", "TimedOut", "BadRequest", "Forbidden"):
                return None  # ein zweiter Versuch brächte nichts oder eine doppelte Nachricht
            time.sleep(float(getattr(f, "retry_after", 0) or 2 * (versuch + 1)))
    return None


def _tasten(knoepfe):
    if not knoepfe:
        return None
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    return InlineKeyboardMarkup([[InlineKeyboardButton(text, callback_data=daten) for text, daten in zeile] for zeile in knoepfe])


def _antwortfeld(hinweis: str):
    """Öffnet am Handy gleich das Antwortfeld in diesem Thema. Sonst legt Telegram für den Code leicht ein neues Thema an."""
    try:
        from telegram import ForceReply
        return ForceReply(input_field_placeholder=hinweis)
    except Exception as f:
        _log("Reply field: %s" % type(f).__name__)
        return None


def _breite(text: str) -> int:
    """Telegram zählt in UTF-16, ein Zeichen wie 🔔 zählt dort doppelt."""
    return len(text.encode("utf-16-le")) // 2


# Das Wort vor dem Doppelpunkt am Zeilenanfang wird fett: „What:“, „Your part:“. Uhrzeiten nicht
FETT = re.compile(r"^[^\w\n]{0,4}([^\W\d_][^:.!?\n]{0,38}:(?=\s|$))", re.M)


def _auszeichnung(oben: str, unten: str):
    """Begriffe oben fett, der untere Teil als aufklappbares Zitat. Der Text bleibt reiner Text, nichts darin wird als Formatierung gelesen."""
    try:
        from telegram import MessageEntity
        fett = [MessageEntity(type="bold", offset=_breite(oben[:m.start(1)]), length=_breite(m[1])) for m in FETT.finditer(oben)]
        return (fett + ([MessageEntity(type="expandable_blockquote", offset=_breite(oben), length=_breite(unten))] if unten else [])) or None
    except Exception as f:
        _log("Formatting: %s" % type(f).__name__)
        return None


def _sende(text: str, knoepfe=None, antwort: str = "", unten: str = "", leise: bool = False) -> int | None:
    """unten: kommt vollständig mit, aber zugeklappt. leise: ohne Ton, für die Stücke vor der eigentlichen Nachricht."""
    if _breite(text + unten) > 4096:   # nie still kürzen: Ein Knopf setzt voraus, dass alles angekommen ist
        _log("Message too long, not sent")
        return None
    m = _tg("send_message", text=text + unten, **({"message_thread_id": THEMA} if THEMA else {}), reply_markup=_antwortfeld(antwort) if antwort else _tasten(knoepfe),
            entities=_auszeichnung(text, unten), **({"disable_notification": True} if leise else {}))
    return getattr(m, "message_id", None)


def _loesche(ids) -> bool:
    return all([_tg("delete_message", still=True, message_id=int(i)) is not None for i in ids or []])


def _ersetze(e: dict, text: str, knoepfe=None) -> None:
    """Aus allen Stücken einer Anfrage wird eine Zeile."""
    ids, e["ids"] = e.get("ids") or [], []
    if ids:
        _loesche(ids[:-1])
        if _tg("edit_message_text", still=True, message_id=ids[-1], text=text, reply_markup=_tasten(knoepfe)) is not None:
            e["ids"] = ids[-1:]
            return
        _loesche(ids[-1:])
    neu = _sende(text, knoepfe)
    e["ids"] = [neu] if neu else []


def _uhr(t: float) -> str:
    return time.strftime("%H:%M", time.localtime(t))


def _verschicken(stuecke, knoepfe) -> list:
    """Alle Stücke der Reihe nach, Knöpfe nur am letzten. Fehlt eines, wird alles zurückgenommen: kein Knopf ohne ganzen Text."""
    ids = []
    for i, (oben, unten) in enumerate(stuecke):
        letztes = i == len(stuecke) - 1
        m = _sende(oben, knoepfe if letztes else None, unten=unten, leise=not letztes)
        if not m:
            _loesche(ids)
            return []
        ids.append(m)
        if i < len(stuecke) - 1:   # nach dem letzten nicht warten: Dort hängen schon die Knöpfe
            time.sleep(1.1)
    return ids


def _anordnen(kurz: str, titel: str, teile) -> list:
    """Das Kurze mit den Knöpfen steht immer zuletzt, also unten im Chat. Passt alles in eine Nachricht, ist es nur eine."""
    if len(teile) == 1 and _breite(kurz) + _breite(teile[0]) < 4000:
        return [(kurz + "\n\n" + titel + ":\n", teile[0])]
    return [("%s, part %d of %d:\n" % (titel, i + 1, len(teile)), t) for i, t in enumerate(teile)] + [(kurz, "")]


def _zeilen(d, *felder) -> str:
    """„Name: Text“ je Zeile, nur was da ist."""
    d = d if isinstance(d, dict) else {}
    return "\n\n".join("%s: %s" % (name, d[k][:260]) for k, name in felder if isinstance(d.get(k), str) and d[k].strip())


# ------------------------------------------------------------------ Anträge

def _antrag_senden(a: dict) -> None:
    nr, fassung = a.get("id"), a.get("fassung")
    if not isinstance(nr, str) or not isinstance(fassung, str):
        return
    kritisch = a.get("klasse") not in ("Small", "Normal")   # im Zweifel die strengere
    frist = min(int(a.get("rest_sekunden") or 600), 600 if kritisch else 1800)
    teile = a.get("text_teile") if isinstance(a.get("text_teile"), list) and all(isinstance(t, str) for t in a["text_teile"]) else []
    darf = a.get("nur_dashboard") is False and isinstance(a.get("ausgeblendet"), bool) and bool(teile)
    nonce, bis = secrets.token_hex(16), time.time() + frist
    handy = a.get("handy") if isinstance(a.get("handy"), dict) else {}
    kurz = "🔔 Your decision: %s\n%s\n\n%s%s · until %s" % (
        nr, str(handy.get("name") or a.get("titel") or "")[:200], "Critical" if kritisch else a["klasse"], " · plan %s" % a["plan"] if a.get("plan") else "", _uhr(bis))
    punkte = _zeilen(handy, ("was", "What"), ("risiko", "Risk"), ("zurueck", "Way back"), ("du", "Your part")) or _zeilen({"w": str(a.get("wirkung") or "")[:260]}, ("w", "What"))
    if punkte:
        kurz += "\n\n" + punkte
    kurz += "\n\n" + (str(a.get("hinweis") or "") or ("" if darf else "Approval only in the dashboard. Look at it there."))
    kurz = kurz.rstrip()
    if kritisch and darf:   # der ganze Antrag
        stuecke = _anordnen(kurz, "Whole request", teile)
    else:
        mehr = "\n\n".join(x for x in ("Effect: " + str(a["wirkung"])[:700] if a.get("wirkung") else "", "Conditions: " + str(a["auflagen"])[:700] if a.get("auflagen") else "", "You can see the whole request in the dashboard.") if x)
        stuecke = [(kurz + "\n\nDetails:\n", mehr)]
    knoepfe = [[("Approve", "ent:ja:" + nonce)] if darf else [], [("Reject", "ent:nein:" + nonce)] + ([("Ask back", "ent:frage:" + nonce)] if not kritisch else [])]
    ids = _verschicken(stuecke, [z for z in knoepfe if z])
    _z["antraege"][nr] = {"nonce": nonce, "fassung": fassung, "bis": bis, "ids": ids, "offen": bool(ids), "darf": darf, "zeit": time.time(), "stand": "offen" if ids else "fehler"}
    _log("%s: %s" % (nr, "delivered, %d parts" % len(ids) if ids else "NOT delivered"))
    _sichern()


def _antraege() -> None:
    global _befehle_an, _vorab
    status, d = _dashboard("GET", "/api/entscheidung/offen")
    if status != 200 or not isinstance(d.get("offen"), list) or not isinstance(d.get("aus"), bool):
        _befehle_an = False   # ohne Dashboard kein Knopf. Offene Nachrichten laufen einfach ab
        return
    _befehle_an = d.get("befehle") is True and not d["aus"]
    _vorab = d.get("vorab") is True
    offen, jetzt = {a.get("id"): a for a in d["offen"] if isinstance(a, dict)}, time.time()
    for nr, e in list(_z["antraege"].items()):
        if not e.get("offen"):
            continue
        if d["aus"]:
            _schliessen(e, "%s: Deciding in Telegram is switched off. You can do it in the dashboard." % nr)
        elif nr not in offen:
            _schliessen(e, "%s: already decided or withdrawn." % nr)
        elif offen[nr].get("fassung") != e["fassung"]:
            _schliessen(e, "%s: The request has been changed, the new version is on its way." % nr, "alt")
        elif jetzt > e["bis"] and e.get("stand") == "offen":
            e["stand"] = "abgelaufen"
            _ersetze(e, "%s: expired, nothing has happened." % nr, [[("Request again", "ent:neu:" + e["nonce"])]])
            _sichern()
    for nr, a in offen.items():
        e, fassung = _z["antraege"].get(nr), a.get("fassung")
        if _gesehen.get(nr, (None,))[0] != fassung:
            _gesehen[nr] = (fassung, jetzt)   # das Team schreibt vielleicht noch daran
        if e and e["fassung"] == fassung and (e.get("stand") != "fehler" or jetzt - e["zeit"] < 60):
            continue
        if jetzt - _gesehen[nr][1] >= RUHE:
            _antrag_senden(a)


def _schliessen(e: dict, text: str, stand: str = "zu") -> None:
    global _frage
    if _frage and _frage["nonce"] == e["nonce"]:
        _loesche(_frage["ids"])
        _frage = None
    e["offen"], e["stand"] = False, stand
    _ersetze(e, text)
    _sichern()


# ------------------------------------------------------------------ Befehle

def _warteschlange() -> dict | None:
    """{request_id: (session_key, Befehl, Begründung, Ordner)} über alle Profile. Nur lesend, unter der Sperre von Hermes.
    Auflage security: wirft der Zugriff auf innere Namen eine Ausnahme -> None (keine Befehls-Nachrichten), nur Logzeile."""
    try:
        from approval import gate
        da = {}
        with gate._lock:
            for sitzung, liste in gate._gateway_queues.items():
                for e in liste:
                    d = e.data
                    if e.result is None and isinstance(d.get("request_id"), str):
                        da[d["request_id"]] = (sitzung, str(d.get("command") or ""), str(d.get("description") or ""), str(d.get("cwd") or "unknown"))
        return da
    except Exception as f:
        _log("Queue: %s" % type(f).__name__)
        return None


def _streu(befehl: str, ordner: str) -> str:
    return hashlib.sha256((befehl + "\n" + ordner).encode("utf-8")).hexdigest()


def _befehl_senden(rid: str, sitzung: str, befehl: str, grund: str, ordner: str, bis: float | None = None) -> None:
    wer = _wer((sitzung.split(":") + ["", ""])[1])
    nonce, bis = secrets.token_hex(16), bis or time.time() + FRIST_BEFEHL
    status, a = _dashboard("POST", "/api/entscheidung-anzeige", {"befehl": befehl, "verzeichnis": ordner, "agent": (sitzung.split(":") + ["", ""])[1], "grund": grund}) if befehl.strip() else (0, {})
    teile = a.get("text_teile")
    gut = status == 200 and a.get("hash") == _streu(befehl, ordner) and isinstance(teile, list) and bool(teile) and all(isinstance(t, str) for t in teile)
    darf = gut and a.get("nur_dashboard") is False and isinstance(a.get("ausgeblendet"), bool) and not VERDECKT.search(befehl)
    kopf, ende = "⚠️ %s asks: May I run this?" % wer, "\n\nIn Telegram until %s, after that only in the dashboard. Nothing happens without an answer." % _uhr(bis)
    if not gut:
        stuecke, knoepfe = [(kopf + "\n\nCannot be displayed. Please decide in the dashboard." + ende, "")], None
    else:
        handy = a.get("handy") if isinstance(a.get("handy"), dict) else {}
        kurz = kopf + "\n\n" + LESART.get(handy.get("stufe"), LESART["unklar"])
        punkte = _zeilen(handy, ("was", "What, says the agent"), ("warum", "Why, says the agent"), ("grund", "Hermes says"))
        kurz += ("\n\n" + punkte if punkte else "") + ende
        hinweis = str(a.get("hinweis") or "")
        if not darf and not a.get("nur_dashboard"):
            hinweis = "Hermes has hidden something in the command. Approval only in the dashboard. Look at it there."
        if hinweis:
            kurz += "\n\n" + hinweis
        stuecke = _anordnen(kurz, "Whole command", teile)
        knoepfe = [([("Allow once", "ent:ja:" + nonce)] if darf else []) + [("Reject", "ent:nein:" + nonce)]]
    ids = _verschicken(stuecke, knoepfe)
    _z["befehle"][rid] = {"nonce": nonce, "hash": _streu(befehl, ordner), "sitzung": sitzung, "wer": wer, "bis": bis, "ids": ids, "offen": bool(ids), "darf": darf,
                          "zeit": time.time(), "stand": "offen" if ids else "fehler"}
    _log("Command %s: %s" % (_streu(befehl, ordner)[:12], "zugestellt" if ids else "NOT delivered"))
    _sichern()


def _befehle() -> None:
    global _frage
    da = _warteschlange()
    if da is None:      # innere Namen nicht verfügbar: nur Logzeile, keine Befehls-Nachrichten
        return
    for rid, e in list(_z["befehle"].items()):
        if e.get("offen") and rid not in da:   # beantwortet, abgelaufen oder zurückgezogen
            if _frage and _frage["nonce"] == e["nonce"]:
                _loesche(_frage["ids"])
                _frage = None
            _loesche(e["ids"])
            e.update(offen=False, ids=[], stand="zu")
            if time.time() >= e["bis"] - 5:   # niemand hat geantwortet. Sonst ist es im Dashboard entschieden, dann verschwindet die Frage einfach
                _sende("Too late: The command from %s has expired in Telegram. Nothing was allowed." % e["wer"])
            _sichern()
    for rid in [r for r in _zuerst if r not in da]:
        del _zuerst[rid]
    if _befehle_an:
        for rid, (sitzung, befehl, grund, ordner) in da.items():
            if rid not in _z["befehle"] and (not _vorab or time.time() - _zuerst.setdefault(rid, time.time()) > 15):
                _befehl_senden(rid, sitzung, befehl, grund, ordner)


def _gebunden(rid: str, e: dict) -> bool:
    """Wartet genau dieser Befehl noch? Vor dem Code und noch einmal vor dem Auflösen."""
    d = (_warteschlange() or {}).get(rid)
    return bool(d) and d[0] == e["sitzung"] and _streu(d[1], d[3]) == e["hash"]


# ------------------------------------------------------------------ Knopf, Code, Rückfrage

def _finde(nonce: str):
    for art in ("antraege", "befehle"):
        for k, e in list(_z[art].items()):   # läuft auch in der Schleife von Telegram
            if e["nonce"] == nonce:
                return art, k, e
    return None, None, None


def _knopf(was: str, nonce: str) -> None:
    global _frage
    art, k, e = _finde(nonce)
    if not e:
        return
    if was == "zur":
        if art == "antraege" and e.get("stand") == "entschieden":
            status, d = _dashboard("POST", "/api/entscheidung-telegram", {"art": "zuruecknehmen", "id": k, "nonce": nonce})
            if status == 200:
                e.update(stand="alt", offen=False)
                _gesehen.pop(k, None)
                _ersetze(e, "%s: undone at %s. The request will come again in a moment." % (k, _uhr(time.time())))
                _z["antraege"].pop(k, None)
            else:
                _ersetze(e, e["zeile"] + "\nIt was too late to undo.")
            _log("%s: undo %s" % (k, "ja" if status == 200 else "too late"))
            _sichern()
        return
    if was == "neu":
        if art == "antraege" and e.get("stand") == "abgelaufen":
            _loesche(e["ids"])
            status, d = _dashboard("GET", "/api/entscheidung/offen")
            a = next((a for a in d.get("offen") or [] if isinstance(a, dict) and a.get("id") == k), None) if status == 200 and d.get("aus") is False else None
            if a:
                _antrag_senden(a)
            else:
                e.update(offen=False, stand="zu", ids=[])
                _sende("%s is no longer open, or the dashboard cannot be reached right now." % k)
                _sichern()
        return
    if not e.get("offen") or e.get("stand") != "offen" or time.time() > e["bis"] or was == "ja" and e.get("darf") is not True or was == "frage" and art != "antraege":
        return
    if _frage:
        _loesche(_frage["ids"])
    if was == "frage":
        ids, bis = [_sende("%s: Write your question now. No code needed." % k, antwort="Your question back")], time.time() + FRAGE_ZEIT
    else:
        tat = ("freigeben" if was == "ja" else "ablehnen") if art == "antraege" else ("allow once" if was == "ja" else "ablehnen")
        ids, bis = [_sende("%s %s?\nNow send the code “IT-Approval” from your authenticator app. You have two minutes." % (k if art == "antraege" else "Command from " + e["wer"], tat), antwort="Code from IT-Approval")], time.time() + CODE_ZEIT
    _frage = {"nonce": nonce, "was": was, "bis": bis, "ids": [i for i in ids if i]}


def _meldung(text: str) -> None:
    """Hinweis unter der offenen Frage. Verschwindet mit ihr."""
    m = _sende(text, antwort="Code from IT-Approval")
    if m and _frage:
        _frage["ids"].append(m)


def _code(message_id, code: str) -> None:
    """Erst löschen, dann prüfen lassen. Der Code lebt nur in dieser Variable."""
    global _frage
    if not _loesche([message_id]):
        _log("Deleting: no")
    f = _frage
    if not f or f["was"] == "frage" or time.time() > f["bis"]:
        _sende("Nothing is waiting for a code right now. Tap a button first. The code was not passed on to anyone.")
        return
    art, k, e = _finde(f["nonce"])
    if not e or not e.get("offen") or time.time() > e["bis"]:
        _loesche(f["ids"])
        _frage = None
        return
    if art == "befehle" and not _gebunden(k, e):
        _loesche(f["ids"] + e["ids"])
        _frage = None
        e.update(offen=False, ids=[], stand="zu")
        _sende("The command from %s is no longer waiting or has changed. Nothing was allowed in Telegram." % e["wer"])
        _log("Command %s: binding does not match, code not used" % e["hash"][:12])
        _sichern()
        return
    if art == "antraege":
        status, d = _dashboard("POST", "/api/entscheidung-telegram", {"art": f["was"], "id": k, "fassung": e["fassung"], "nonce": e["nonce"], "code": code, "gueltig_bis": int(e["bis"])})
    else:
        status, d = _dashboard("POST", "/api/entscheidung-befehl", {"request_id": k, "hash": e["hash"], "ergebnis": "once" if f["was"] == "ja" else "deny", "code": code, "nonce": e["nonce"], "gueltig_bis": int(e["bis"])})
    del code
    fehler = str(d.get("fehler") or "")
    if status == 409 and fehler == "Wrong code":
        _meldung("Code wrong or already used. Wait for the next one.")
        return
    _loesche(f["ids"])
    _frage = None
    if status != 200 or d.get("ok") is not True:
        _abgelehnt(art, k, e, status, fehler)
        return
    if art == "antraege":
        e.update(offen=False, stand="entschieden", zeile="%s: %s at %s." % (k, "approved" if f["was"] == "ja" else "rejected", _uhr(time.time())))
        _ersetze(e, e["zeile"] + "\nGoes to %s in one minute." % _wer("default").split(" (")[0], [[("Undo", "ent:zur:" + e["nonce"])]])
        e["knopf_bis"] = time.time() + 55
        _log("%s: %s, code checked: yes" % (k, f["was"]))
    else:
        from approval.gate import resolve_gateway_approval
        n = resolve_gateway_approval(e["sitzung"], "once" if f["was"] == "ja" else "deny", request_id=k) if _gebunden(k, e) else 0
        _loesche(e["ids"])
        e.update(offen=False, ids=[], stand="entschieden")
        _sende("Command from %s: %s at %s." % (e["wer"], "allowed once" if f["was"] == "ja" else "rejected", _uhr(time.time())) if n == 1
               else "The command from %s had already expired. Nothing was run." % e["wer"])
        _log("Command %s: %s, code checked: yes, resolved: %d" % (e["hash"][:12], f["was"], n))
    _sichern()


def _abgelehnt(art, k, e, status, fehler) -> None:
    name = k if art == "antraege" else "Command from " + e["wer"]
    _log("%s: not accepted, %s %s" % (k if art == "antraege" else "Command " + e["hash"][:12], status, fehler or "no reason given"))
    if fehler == "Locked":
        _sende("Too many wrong codes. Approvals in Telegram are locked for a few minutes. You can go on in the dashboard.")
    elif fehler in ("Question cancelled", "Question used up", "Expired"):
        if art == "antraege":
            e["stand"] = "abgelaufen"
            _ersetze(e, "%s: %s Nothing has happened." % (k, "expired." if fehler == "Expired" else "invalid after three wrong codes."), [[("Request again", "ent:neu:" + e["nonce"])]])
            _sichern()
        else:
            _loesche(e["ids"])
            e.update(offen=False, ids=[], stand="zu")
            _sende("%s: This request is no longer valid in Telegram. Nothing was allowed. You can still decide in the dashboard." % name)
            _sichern()
    elif status == 0:
        _sende("%s: The dashboard is not answering right now. Please check there before you try again." % name)
    else:
        _sende("%s: not accepted (%s). Please decide in the dashboard." % (name, fehler or "Error %s" % status))


def _rueckfrage(message_id, text: str) -> None:
    global _frage
    f, _frage = _frage, None
    if not f:
        return
    _loesche(f["ids"])
    art, k, e = _finde(f["nonce"])
    if not e or not e.get("offen"):
        _sende("The question came too late, the request is no longer open.")
        return
    status, d = _dashboard("POST", "/api/entscheidung-telegram", {"art": "frage", "id": k, "fassung": e["fassung"], "nonce": secrets.token_hex(16), "text": text[:2000], "gueltig_bis": int(e["bis"])})
    _sende("%s: Your question goes to %s. The request stays open." % (k, _wer("default").split(" (")[0]) if status == 200 else "%s: The question did not go through (%s)." % (k, d.get("fehler") or "Dashboard not reachable"))
    _log("%s: question %s" % (k, "ja" if status == 200 else "nein"))


# ------------------------------------------------------------------ Arbeitsthread

def _pflege() -> None:
    """Abgelaufene Frage nach dem Code wegräumen, Knopf zum Zurücknehmen nach einer Minute entfernen."""
    global _frage
    jetzt = time.time()
    if _frage and jetzt > _frage["bis"]:
        _loesche(_frage["ids"])
        _frage = None
    for t in [t for t in _themen if jetzt >= t[1]]:
        _themen.remove(t)
        _log("Topic with a code in its name deleted: %s" % ("ja" if _tg("delete_forum_topic", still=True, message_thread_id=t[0]) else "nein"))
    for e in _z["antraege"].values():
        if e.get("knopf_bis") and jetzt > e["knopf_bis"]:
            e.pop("knopf_bis")
            if e.get("stand") == "entschieden":
                _ersetze(e, e["zeile"])
            _sichern()


def _arbeit() -> None:
    _laden()
    a = b = 0.0
    while True:
        try:
            aufgabe = _aufgaben.get(timeout=1)
        except queue.Empty:
            aufgabe = None
        try:
            if aufgabe:
                aufgabe[0](*aufgabe[1:])
            if _bot is None or not _ziel:
                continue
            _pflege()
            if time.time() - a >= TAKT_ANTRAG:
                a = time.time()
                _antraege()
            if time.time() - b >= TAKT_BEFEHL:
                b = time.time()
                _befehle()
        except Exception as f:
            _log("Error: %s in %s" % (type(f).__name__, aufgabe[0].__name__ if aufgabe else "Tick"))
        finally:
            aufgabe = None   # nichts mit einem Code darin liegen lassen


# ------------------------------------------------------------------ Anschluss an Hermes

def _erlaubt() -> str:
    """Kennung des Geschäftsführers aus der Erlaubnisliste. Beim Verbinden ist bei Hermes noch kein Profil gebunden, dann gibt
    get_env_value nichts heraus. Deshalb danach genau dieser eine Wert aus der .env des Hauptprofils, mit dem Leser von Hermes."""
    def erste(wert) -> str:
        k = str(wert or "").split(",")[0].strip()
        return k if k.isascii() and k.isdigit() else ""

    try:
        from hermes_cli.config import get_env_value
        if k := erste(get_env_value("TELEGRAM_ALLOWED_USERS")):
            return k
    except Exception:
        pass
    try:
        from hermes_cli.config import load_env_file
        return erste(load_env_file(HERMES / ".env").get("TELEGRAM_ALLOWED_USERS"))
    except Exception as f:
        _log("ID: %s" % type(f).__name__)
        return ""


def _vor_dem_agenten(event=None, **_):
    """pre_gateway_dispatch: Ein Code und eine angeforderte Rückfrage erreichen nie einen Agenten."""
    global _ziel
    try:
        if not _ziel:   # beim Verbinden nicht lesbar gewesen. Der Wert kommt immer aus der Erlaubnisliste, nie aus der Nachricht
            _ziel = _erlaubt()
        s = getattr(event, "source", None)
        platform = getattr(s, "platform", None)
        if str(getattr(platform, "value", platform)) != "telegram" or not _ziel or str(getattr(s, "chat_id", "")) != _ziel or str(getattr(s, "user_id", "")) != _ziel:
            return None
        text, mid, f = str(getattr(event, "text", "") or ""), getattr(event, "message_id", None), _frage
        hier = not THEMA or str(getattr(s, "thread_id", "")) == str(THEMA)
        if (c := CODE.fullmatch(text)) and (hier or f):
            _aufgaben.put((_code, mid, c.group(1) + c.group(2)))
            return {"action": "skip", "reason": "Code"}
        if hier and f and f["was"] == "frage" and time.time() < f["bis"] and text.strip() and not text.startswith("/"):
            _aufgaben.put((_rueckfrage, mid, text.strip()))
            return {"action": "skip", "reason": "Ask back"}
    except Exception as fehler:
        _log("Hook: %s" % type(fehler).__name__)
        if CODE.fullmatch(str(getattr(event, "text", "") or "")):
            return {"action": "skip", "reason": "Code"}
    return None


async def _getippt(update, context) -> None:
    q = update.callback_query
    m, nachricht = KNOPF.fullmatch(q.data or ""), q.message
    gut = bool(m) and bool(_ziel) and str(q.from_user.id) == _ziel and nachricht is not None and str(nachricht.chat.id) == _ziel
    eintrag = _finde(m.group(2))[2] if gut else None
    for _ in range(30):   # sehr schnell getippt: Die Nachricht ist schon da, ihr Eintrag folgt gleich
        if not gut or eintrag and eintrag["ids"]:
            break
        await asyncio.sleep(.1)
        eintrag = _finde(m.group(2))[2]
    passt = {"neu": "abgelaufen", "zur": "entschieden"}.get(m.group(1), "offen") if gut else ""
    gut = bool(eintrag) and nachricht.message_id in eintrag["ids"] and eintrag.get("stand") == passt   # nur der Knopf, der gerade gilt
    try:
        await q.answer("" if gut else "This button is no longer valid.")
    except Exception as f:
        _log("Button: %s" % type(f).__name__)
    if gut:
        _aufgaben.put((_knopf, m.group(1), m.group(2)))


async def _thema_neu(update, context) -> None:
    """Wer einen Code außerhalb eines Themas schickt, bekommt von Telegram ein neues Thema mit dem Code als Namen. Nur solche werden gelöscht:
    vom Geschäftsführer angelegt, in seinem Chat, Name genau sechs Ziffern. Vier Sekunden Abstand, damit der Code selbst vorher ankommt."""
    try:
        m = update.effective_message
        name, thema = str(getattr(getattr(m, "forum_topic_created", None), "name", "") or ""), getattr(m, "message_thread_id", None)
        if _ziel and str(m.chat.id) == _ziel and str(m.from_user.id) == _ziel and isinstance(thema, int) and thema != THEMA and CODE.fullmatch(name):
            _themen.append((thema, time.time() + 4))
    except Exception as f:
        _log("New topic: %s" % type(f).__name__)


def register(ctx):
    ctx.register_hook("pre_gateway_dispatch", _vor_dem_agenten)

    def entscheidungen(native, adapter):
        global _bot, _schleife, _ziel, _thread
        from telegram.ext import CallbackQueryHandler
        _bot, _schleife, _ziel = native.bot, asyncio.get_running_loop(), _erlaubt() or _ziel
        native.add_handler(CallbackQueryHandler(_getippt, pattern=r"^ent:"))
        try:   # eigene Gruppe: läuft neben den Handlern von Hermes, ersetzt keinen
            from telegram.ext import MessageHandler, filters
            native.add_handler(MessageHandler(filters.StatusUpdate.FORUM_TOPIC_CREATED, _thema_neu), group=31)
        except Exception as f:
            _log("Topics cannot be tidied up: %s" % type(f).__name__)
        if not _ziel:
            _log("Start: no ID in the allow list, nothing will be sent")
        if _thread is None:
            _thread = threading.Thread(target=_arbeit, name="entscheidungen-telegram", daemon=True)
            _thread.start()
            _log("Start")

    ctx.register_platform_handler("telegram", entscheidungen)
