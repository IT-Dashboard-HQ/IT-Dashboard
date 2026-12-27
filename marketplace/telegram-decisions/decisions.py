"""Approve or reject requests of the IT-Dashboard in Telegram. No model involved.

  GET  /api/entscheidung/offen      -> message with buttons
  POST /api/entscheidung-telegram   -> the dashboard checks the code and decides

This is the build for the Hermes plugin catalog. It uses only hermes_sdk and never touches Hermes's own
approvals: risky commands are decided in the dashboard or in Hermes, not here.

Rules:
- Only the first user in TELEGRAM_ALLOWED_USERS, only in that user's private chat, optionally only one topic in it.
- There is an Approve button only if the dashboard explicitly says `nur_dashboard: false` and every part was delivered.
- The code never appears in a log or a file and reaches no agent.
- Everything runs one after the other in one task. Hook and button only put work into the queue.
"""
from __future__ import annotations

import asyncio
import http.client
import json
import os
import queue
import re
import secrets
import time
from pathlib import Path

from hermes_sdk import HookContext, Plugin, Services, SetupContext, hooks
from hermes_sdk.platform import ButtonPress, button_data

plugin = Plugin()

DASHBOARD = TOKEN = ORDNER = Path()   # set in _start


def _wert(name: str, sonst: int, hoechstens: int) -> int:
    """Eine Zahl aus settings.json des Dashboards. Fehlt sie oder ist sie Unsinn, gilt der Standard."""
    try:
        n = json.loads((DASHBOARD / "settings.json").read_text(encoding="utf-8")).get(name, sonst)
        return n if isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= hoechstens else sonst
    except (OSError, ValueError, AttributeError):
        return sonst


PORT = 8790
THEMA = 0    # 0: kein Thema, alles im Hauptchat mit dem Bot
CODE_ZEIT = 120        # so lange gilt eine offene Frage nach dem Code
FRAGE_ZEIT = 600       # so lange wartet eine Rückfrage auf deinen Text
TAKT_ANTRAG = 5
RUHE = 20              # ein Antrag muss so lange unverändert sein, bevor er verschickt wird
PREFIX = "itdecide"
KNOPF = re.compile(r"(ja|nein|frage|neu|zur):([0-9a-f]{32})")
DEUTSCH = {"Code falsch": "Wrong code", "Gesperrt": "Locked", "Anfrage entwertet": "Question cancelled", "Anfrage verbraucht": "Question used up",
           "Abgelaufen": "Expired", "Klein": "Small", "Kritisch": "Critical"}
CODE = re.compile(r"\s*(\d{3})\s?(\d{3})\s*")
def _leiter() -> str:
    """Name of the head of IT. Users can rename him in the dashboard."""
    try:
        neu = json.loads((DASHBOARD / "settings.json").read_text(encoding="utf-8")).get("namen", {}).get("default")
    except (OSError, ValueError, AttributeError):
        neu = None
    return neu[:16] if isinstance(neu, str) and neu.strip() else "Leo"


_dienste: Services | None = None
_ziel = ""             # chat of the owner, always from the allow list, never from a message
_aufgaben: queue.Queue = queue.Queue()
_z: dict = {"antraege": {}}   # survives a restart, never contains text or a code
_frage: dict | None = None                    # offene Frage nach Code oder Text, nur im Speicher
_gesehen: dict = {}                           # Fassung -> seit wann unverändert, nur im Speicher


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
            if not isinstance(inhalt, dict):
                return a.status, {}
            for x in [inhalt, *(x for x in inhalt.get("offen") or [] if isinstance(x, dict))]:   # a German dashboard answers in German
                for feld in ("fehler", "klasse"):
                    if isinstance(x.get(feld), str):
                        x[feld] = DEUTSCH.get(x[feld], x[feld])
            return a.status, inhalt
        finally:
            c.close()
    except (OSError, ValueError, http.client.HTTPException) as f:
        if not isinstance(f, (FileNotFoundError, ConnectionRefusedError)):
            _log("Dashboard %s: %s" % (weg.rsplit("/", 1)[-1], type(f).__name__))
        return 0, {}


# ------------------------------------------------------------------ Telegram

def _tg(tun: str, still: bool = False, **kw):
    """One call to the Bot API. Returns the result or None. Errors are logged by name only: the address contains the token."""
    token = (_dienste.secrets.get("TELEGRAM_BOT_TOKEN") or "").strip() if _dienste else ""
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token) or not _ziel:
        _log("Telegram: not connected")
        return None
    for versuch in range(1 if still else 3):
        try:
            a = _dienste.http.request("POST", "https://api.telegram.org/bot%s/%s" % (token, tun), json={"chat_id": int(_ziel), **kw}, timeout=25)
            if a.status == 200:
                d = a.json()
                return d.get("result") if isinstance(d, dict) and d.get("ok") is True else None
            _log("Telegram %s: status %d (attempt %d)" % (tun, a.status, versuch + 1))
            if a.status != 429 and a.status < 500:
                return None
            time.sleep(2 * (versuch + 1))
        except Exception as f:   # sent or not is unknown: a second attempt could mean a second message
            _log("Telegram %s: %s" % (tun, type(f).__name__))
            return None
    return None


def _tasten(knoepfe):
    return {"inline_keyboard": [[{"text": text, "callback_data": button_data(PREFIX, daten)} for text, daten in zeile] for zeile in knoepfe or []]}


def _sende(text: str, knoepfe=None, antwort: str = "") -> int | None:
    feld = {"force_reply": True, "input_field_placeholder": antwort} if antwort else _tasten(knoepfe) if knoepfe else None
    m = _tg("sendMessage", text=text[:4096], **({"message_thread_id": THEMA} if THEMA else {}), **({"reply_markup": feld} if feld else {}))
    return m.get("message_id") if isinstance(m, dict) else None


def _loesche(ids) -> bool:
    return all([_tg("deleteMessage", still=True, message_id=int(i)) is not None for i in ids or []])


def _ersetze(e: dict, text: str, knoepfe=None) -> None:
    """Aus allen Stücken einer Anfrage wird eine Zeile."""
    ids, e["ids"] = e.get("ids") or [], []
    if ids:
        _loesche(ids[:-1])
        if _tg("editMessageText", still=True, message_id=ids[-1], text=text, reply_markup=_tasten(knoepfe)) is not None:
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
    for i, text in enumerate(stuecke):
        m = _sende(text, knoepfe if i == len(stuecke) - 1 else None)
        if not m:
            _loesche(ids)
            return []
        ids.append(m)
        if i < len(stuecke) - 1:   # nach dem letzten nicht warten: Dort hängen schon die Knöpfe
            time.sleep(1.1)
    return ids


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
    kopf = "Your decision: %s\n%s\n\nClass %s%s, valid until %s" % (
        nr, str(a.get("titel") or "")[:400], "Critical" if kritisch else a["klasse"], ", plan version %s" % a["plan"] if a.get("plan") else "", _uhr(bis))
    if a.get("wirkung"):
        kopf += "\n\nEffect: " + str(a["wirkung"])[:700]
    if a.get("auflagen"):
        kopf += "\n\nConditions: " + str(a["auflagen"])[:700]
    stuecke = [kopf] + (["Part %d of %d\n\n%s" % (i + 1, len(teile), t) for i, t in enumerate(teile)] if kritisch and darf else [])
    ende = str(a.get("hinweis") or "") or ("" if darf else "Approval only in the dashboard. Look at it there.")
    if not kritisch and darf and not a.get("hinweis"):
        ende = "You can see the whole request in the dashboard."
    if ende and len(stuecke[-1]) + len(ende) < 4000:
        stuecke[-1] += "\n\n" + ende
    elif ende:
        stuecke.append(ende)
    knoepfe = [[("Approve", "ja:" + nonce)] if darf else [], [("Reject", "nein:" + nonce)] + ([("Ask back", "frage:" + nonce)] if not kritisch else [])]
    ids = _verschicken(stuecke, [z for z in knoepfe if z])
    _z["antraege"][nr] = {"nonce": nonce, "fassung": fassung, "bis": bis, "ids": ids, "offen": bool(ids), "darf": darf, "zeit": time.time(), "stand": "offen" if ids else "fehler"}
    _log("%s: %s" % (nr, "delivered, %d parts" % len(ids) if ids else "NOT delivered"))
    _sichern()


def _antraege() -> None:
    status, d = _dashboard("GET", "/api/entscheidung/offen")
    if status != 200 or not isinstance(d.get("offen"), list) or not isinstance(d.get("aus"), bool):
        return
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
            _ersetze(e, "%s: expired, nothing has happened." % nr, [[("Request again", "neu:" + e["nonce"])]])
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


# ------------------------------------------------------------------ Knopf, Code, Rückfrage

def _finde(nonce: str):
    for art in _z:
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
        ids, bis = [_sende("%s: Now write your question as the next message here. You don't need a code for that." % k, antwort="Your question back")], time.time() + FRAGE_ZEIT
    else:
        ids, bis = [_sende("%s %s: Now send the 6-digit code “IT-Approval” from your authenticator app. You have two minutes." % ("Approve" if was == "ja" else "Reject", k), antwort="Code from IT-Approval")], time.time() + CODE_ZEIT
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
        _sende("Nothing is waiting for a code right now. Tap Approve or Reject first. The code was not passed on to anyone.")
        return
    art, k, e = _finde(f["nonce"])
    if not e or not e.get("offen") or time.time() > e["bis"]:
        _loesche(f["ids"])
        _frage = None
        return
    status, d = _dashboard("POST", "/api/entscheidung-telegram", {"art": f["was"], "id": k, "fassung": e["fassung"], "nonce": e["nonce"], "code": code, "gueltig_bis": int(e["bis"])})
    del code
    fehler = str(d.get("fehler") or "")
    if status == 409 and fehler == "Wrong code":
        _meldung("The code was wrong or already used. Wait for the next one and send it again.")
        return
    _loesche(f["ids"])
    _frage = None
    if status != 200 or d.get("ok") is not True:
        _abgelehnt(k, e, status, fehler)
        return
    e.update(offen=False, stand="entschieden", zeile="%s: %s at %s." % (k, "approved" if f["was"] == "ja" else "rejected", _uhr(time.time())))
    _ersetze(e, e["zeile"] + "\nGoes to %s in one minute." % _leiter(), [[("Undo", "zur:" + e["nonce"])]])
    e["knopf_bis"] = time.time() + 55
    _log("%s: %s, code checked: yes" % (k, f["was"]))
    _sichern()


def _abgelehnt(k, e, status, fehler) -> None:
    _log("%s: not accepted, %s %s" % (k, status, fehler or "no reason given"))
    if fehler == "Locked":
        _sende("Too many wrong codes. Approvals in Telegram are locked for a few minutes. You can go on in the dashboard.")
    elif fehler in ("Question cancelled", "Question used up", "Expired"):
        e["stand"] = "abgelaufen"
        _ersetze(e, "%s: %s Nothing has happened." % (k, "expired." if fehler == "Expired" else "invalid after three wrong codes."), [[("Request again", "neu:" + e["nonce"])]])
        _sichern()
    elif status == 0:
        _sende("%s: The dashboard is not answering right now. Please check there before you try again." % k)
    else:
        _sende("%s: not accepted (%s). Please decide in the dashboard." % (k, fehler or "Error %s" % status))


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
    _sende("%s: Your question goes to %s. The request stays open." % (k, _leiter()) if status == 200 else "%s: The question did not go through (%s)." % (k, d.get("fehler") or "Dashboard not reachable"))
    _log("%s: question %s" % (k, "ja" if status == 200 else "nein"))


# ------------------------------------------------------------------ Arbeitsthread

def _pflege() -> None:
    """Abgelaufene Frage nach dem Code wegräumen, Knopf zum Zurücknehmen nach einer Minute entfernen."""
    global _frage
    jetzt = time.time()
    if _frage and jetzt > _frage["bis"]:
        _loesche(_frage["ids"])
        _frage = None
    for e in _z["antraege"].values():
        if e.get("knopf_bis") and jetzt > e["knopf_bis"]:
            e.pop("knopf_bis")
            if e.get("stand") == "entschieden":
                _ersetze(e, e["zeile"])
            _sichern()


def _erlaubt() -> str:
    """First entry of the Telegram allow list."""
    try:
        k = str(_dienste.secrets.get("TELEGRAM_ALLOWED_USERS") or "").split(",")[0].strip() if _dienste else ""
    except Exception as f:
        _log("ID: %s" % type(f).__name__)
        return ""
    return k if k.isascii() and k.isdigit() else ""


def _runde() -> None:
    """Work off the queue, then look for new requests."""
    global _naechste, _ziel
    while True:
        try:
            aufgabe = _aufgaben.get_nowait()
        except queue.Empty:
            break
        try:
            aufgabe[0](*aufgabe[1:])
        except Exception as f:
            _log("Error: %s in %s" % (type(f).__name__, aufgabe[0].__name__))
        finally:
            aufgabe = None   # leave nothing with a code in it
    _ziel = _erlaubt()   # removed from the allow list: silent at once
    if _ziel:
        _pflege()
        if time.time() >= _naechste:
            _naechste = time.time() + TAKT_ANTRAG
            _antraege()


_naechste = 0.0


async def _arbeit() -> None:
    while True:
        try:
            await asyncio.to_thread(_runde)
        except Exception as f:
            _log("Error: %s" % type(f).__name__)
        await asyncio.sleep(.5)


# ------------------------------------------------------------------ Hermes

@plugin.setup
def _start(ctx: SetupContext) -> None:
    global _dienste, DASHBOARD, TOKEN, ORDNER, PORT, THEMA, _ziel
    _dienste = ctx.services
    DASHBOARD = ctx.services.profile_home / "it-dashboard"
    TOKEN, ORDNER = DASHBOARD / "approval-token", ctx.services.data_dir
    PORT, THEMA = _wert("port", 8790, 65535) or 8790, _wert("telegram_thema", 0, 2 ** 53)
    _ziel = _erlaubt()
    if ctx.services.process_role != "gateway" or not DASHBOARD.is_dir():
        return   # only the gateway receives messages, and only the profile with the dashboard has requests
    _laden()
    _log("Start" if _ziel else "Start: no ID in the allow list, nothing will be sent")
    ctx.spawn(_arbeit(), "it-dashboard-decisions")


@plugin.on(hooks.gateway.before_dispatch)
def _vor_dem_agenten(ctx: HookContext, event: hooks.Inbound) -> hooks.GatewayAction | None:
    """A code and a requested question never reach an agent."""
    text = event.text or ""
    c = CODE.fullmatch(text)
    try:
        s, ziel, f = event.source_view, _ziel or _erlaubt(), _frage
        if str(s.get("platform")) != "telegram" or not ziel or str(s.get("chat_id")) != ziel or str(s.get("user_id")) != ziel:
            return None
        hier = not THEMA or str(s.get("thread_id")) == str(THEMA)
        if c and (hier or f):
            _aufgaben.put((_code, event.message_id, c.group(1) + c.group(2)))
            return hooks.Skip("Code")
        if hier and f and f["was"] == "frage" and time.time() < f["bis"] and text.strip() and not text.startswith("/"):
            _aufgaben.put((_rueckfrage, event.message_id, text.strip()))
            return hooks.Skip("Ask back")
    except Exception as fehler:
        _log("Hook: %s" % type(fehler).__name__)
        if c:
            return hooks.Skip("Code")
    return None


@plugin.button(PREFIX)
async def _getippt(services: Services, press: ButtonPress) -> str | None:
    m = KNOPF.fullmatch(press.payload)
    gut = bool(m) and bool(_ziel) and press.user_id == _ziel and press.chat_id == _ziel
    eintrag = _finde(m.group(2))[2] if gut else None
    for _ in range(30):   # tapped very quickly: the message is there, its entry follows in a moment
        if not gut or eintrag and eintrag["ids"]:
            break
        await asyncio.sleep(.1)
        eintrag = _finde(m.group(2))[2]
    passt = {"neu": "abgelaufen", "zur": "entschieden"}.get(m.group(1), "offen") if gut else ""
    if not eintrag or press.message_id not in [str(i) for i in eintrag["ids"]] or eintrag.get("stand") != passt:
        return "This button is no longer valid."
    _aufgaben.put((_knopf, m.group(1), m.group(2)))
    return None
