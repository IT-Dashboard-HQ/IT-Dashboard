"""Prüft marketplace/telegram-decisions mit dem Testwerkzeug von hermes_sdk. Telegram ist nachgebaut, das Dashboard ist das echte Programm.
Aufruf: python3 probe_marktplatz.py <Ordner dashboard> <Ordner marketplace> <Quelltext von Hermes>"""
import asyncio, importlib, json, re, sys, tempfile, threading, time, types
from pathlib import Path
sys.dont_write_bytecode = True; sys.path[:0] = [sys.argv[1], sys.argv[3]]
from hermes_sdk import hooks
from hermes_sdk.testing import FakeServices, TestHost
from hermes_sdk.platform import ButtonPress
import login as zugang, remote_approval as F, dashboard as L
sp = importlib.util.spec_from_file_location("mp", Path(sys.argv[2]) / "telegram-decisions/__init__.py", submodule_search_locations=[str(Path(sys.argv[2]) / "telegram-decisions")])
P = importlib.util.module_from_spec(sp); sys.modules["mp"] = P; sp.loader.exec_module(P); M = sys.modules["mp.decisions"]
L.STANDARD["systeme"] = [{"id": "pi", "name": "Raspberry Pi", "art": "pi"}]
PORT, ICH, ok, n = 8797, "12345678", 0, 0
def p(was, gut):
    global ok, n; n += 1; ok += bool(gut); print(("ok      " if gut else "FEHLER  ") + was, flush=True)
T = Path(tempfile.mkdtemp()); H = T / "hermes"; D = H / "it-dashboard"; (H / "knowledge/it-department").mkdir(parents=True); (H / "state").mkdir(); D.mkdir()
(D / "settings.json").write_text(json.dumps({"port": PORT, "telegram_thema": 44}))
L.HIER = D; L.HERMES = H; L.MESSWERTE.datei = D / "m.json"; F.TOKEN, F.DATEI = D / "approval-token", D / "approval-code.json"; zugang.DATEI, zugang.PROTOKOLL = D / "login.json", D / "logins.log"
L.hermes_stand = lambda: {"laeuft": True}; L.Auftraege.programm = staticmethod(lambda: "hermes"); CHG = H / "knowledge/it-department/changes.md"; A = {}
def protokoll():
    CHG.write_text("# Log\n\n" + "\n".join(f"### CHG-2026-{k} · Project {k} · reviewed, waiting for approval by the owner\nDate: 2026-12-24\nClass: {a}\nEffect: It works.\nIn plain words: It works.\nRisk: hardly any\nWay back: old file\nYour part: nothing\nPlan version 2: there\n{x}\n" for k, (a, x) in A.items()), encoding="utf-8")
protokoll(); l = L.Dashboard({**json.loads(json.dumps(L.STANDARD)), "sender": []}); E = l.entscheidungen; zugang._schreiben({"passwort": zugang._eintrag("probe-passwort-1"), "codes": [], "stand": 1}); F.token_anlegen()
S = L.Server(("127.0.0.1", PORT), L.handler(l, PORT)); threading.Thread(target=S.serve_forever, daemon=True).start(); k = F.vormerken(); G = F.VORGEMERKT[k]["schluessel"]; F.einloesen(k, zugang._totp(G, int(time.time() // 30)))
def code():
    d = F._lesen(); d.update(letzter=0); F.DATEI.write_text(json.dumps(d)); F._fehler.update(n=0, bis=0.0, stufe=0); return zugang._totp(G, int(time.time() // 30))
def falsch():
    c = {zugang._totp(G, int(time.time() // 30) + i) for i in range(-2, 3)}; return next(x for x in ("123456", "234567", "345678", "456789", "567890", "678901") if x not in c)
chat, alles, nr, adressen, kaputt = {}, [], [100], set(), [False]
class Http:
    def request(s, art, url, *, json=None, timeout=30.0, **_):
        adressen.add(url.rsplit("/", 1)[0]); tun = url.rsplit("/", 1)[1]; assert art == "POST" and json["chat_id"] == int(ICH)
        if kaputt[0]: raise OSError("https://api.telegram.org/bot1:GEHEIM")
        z = [(b["text"], b["callback_data"]) for x in (json.get("reply_markup") or {}).get("inline_keyboard", []) for b in x]; assert all(len(d.encode()) <= 64 for _, d in z)
        r = True
        if tun == "sendMessage": assert json["message_thread_id"] == 44 and 0 < len(json["text"]) <= 4096; nr[0] += 1; chat[nr[0]] = (json["text"], z); alles.append(json["text"]); r = {"message_id": nr[0]}
        elif tun == "deleteMessage": chat.pop(json["message_id"], None)
        elif tun == "editMessageText": chat[json["message_id"]] = (json["text"], z); alles.append(json["text"])
        else: raise AssertionError(tun)
        return types.SimpleNamespace(status=200, json=lambda: {"ok": True, "result": r})
M.RUHE, M.TAKT_ANTRAG = .3, .3
async def warte(f, s=12):
    e = time.time() + s
    while time.time() < e:
        if f(): return True
        await asyncio.sleep(.05)
    return bool(f())
sicht = lambda s: any(s in t for t, _ in chat.values())
knopf = lambda text: next(((i, d) for i, (_, z) in sorted(chat.items(), reverse=True) for t, d in z if t == text), (None, None))
def dienste(liste=ICH + ", 555", rolle="gateway"): return FakeServices(profile_home=H, process_role=rolle, secrets={"TELEGRAM_BOT_TOKEN": "1:GEHEIM", "TELEGRAM_ALLOWED_USERS": liste}, http=Http())
async def los():
    A["901"] = ("Normal", "Goal: one"); protokoll()
    for d, was in ((dienste("abc"), "unbrauchbare Erlaubnisliste"), (dienste(rolle="cli"), "außerhalb des Gateways")):
        async with TestHost(P.plugin, services=d): await asyncio.sleep(2)
        p(was + ": nichts wird verschickt", not chat)
    async with TestHost(P.plugin, services=dienste()) as h:
        mid = [5000]
        def schreib(text, wer=ICH, thema="44", ch=ICH):
            mid[0] += 1; r = h.fire_hook(hooks.gateway.before_dispatch, hooks.Inbound(ingress_variant="messaging", source_view={"platform": "telegram", "chat_id": ch, "user_id": wer, "thread_id": thema}, message_id=str(mid[0]), text=text)); return r[0]
        taste = next(x for x in P.plugin.endpoints if x.prefix == "itdecide").callback
        async def tippe(text=None, wer=ICH, ziel=None):
            i, d = ziel or knopf(text); return await taste(h._bound, ButtonPress("telegram", ICH, wer, d.split(":", 1)[1], str(i), "44"))
        frage = lambda: M._frage
        p("Antrag kommt an, drei Knöpfe", await warte(lambda: knopf("Approve")[0]) and knopf("Reject")[0] and knopf("Ask back")[0]); alt = knopf("Approve")
        p("fremder Absender: Knopf tut nichts", await tippe("Approve", wer="999") and not frage())
        await tippe("Approve"); await warte(frage); r = schreib(falsch()); p("Code erreicht keinen Agenten", r and r["action"] == "skip")
        p("falscher Code entscheidet nichts", await warte(lambda: sicht("code was wrong")) and not E.liste); p("ohne Code keine Entscheidung", not E.liste)
        c = code(); schreib(c); p("richtiger Code: freigegeben", await warte(lambda: sicht("approved at")) and E.liste[-1]["art"] == "ja" and E.liste[-1]["weg"] == "telegram")
        p("alter Knopf ist tot", await tippe(ziel=alt)); await tippe("Undo"); p("zurücknehmen", await warte(lambda: E.liste[-1]["status"] == "zurueckgenommen") and await warte(lambda: knopf("Approve")[0]))
        await tippe("Ask back"); await warte(frage); r = schreib("What does it cost?"); p("Rückfrage geht durch, Antrag bleibt offen", r["action"] == "skip" and await warte(lambda: sicht("Your question goes to")) and knopf("Approve")[0])
        p("normale Nachricht geht weiter", schreib("What is open?") is None); p("fremdes Konto geht das Plugin nichts an", schreib("123456", wer="999") is None and schreib("123456", ch="-5") is None)
        await tippe("Reject"); await warte(frage); schreib(code()); p("ablehnen", await warte(lambda: E.liste[-1]["art"] == "nein"))
        r = schreib(code()); p("Code ohne offene Frage erreicht niemanden", r["action"] == "skip" and await warte(lambda: sicht("Nothing is waiting for a code")))
        A.clear(); chat.clear(); A["902"] = ("Critical", "\n".join(f"Step {i}: " + "x" * 90 for i in range(90))); protokoll(); await warte(lambda: knopf("Approve")[0])
        p("Kritisch: ganzer Text, Knöpfe nur am letzten Stück", all(any(f"Step {i}:" in t for t, _ in chat.values()) for i in range(90)) and sum(bool(z) for _, z in chat.values()) == 1 and not knopf("Ask back")[0])
        await tippe("Approve"); await warte(frage)
        for _ in range(3): schreib(falsch()); await asyncio.sleep(1)
        p("drei falsche Codes: ungültig", await warte(lambda: sicht("invalid after three wrong codes")) and not knopf("Approve")[0])
        A.clear(); protokoll(); chat.clear(); code(); A["904"] = ("Normal", "Password: Sommer2026x"); protokoll(); p("Zugangsdaten: kein Approve, Reject schon", await warte(lambda: knopf("Reject")[0]) and not knopf("Approve")[0] and not any("Sommer" in t for t in alles))
        A.clear(); protokoll(); chat.clear(); kaputt[0] = True; A["906"] = ("Normal", "Goal: six"); protokoll(); await asyncio.sleep(3); kaputt[0] = False
        log = (h.services.data_dir / "log.txt").read_text() + "".join(x.read_text() for x in h.services.data_dir.glob("*.json")); p("weder Token noch Code im Protokoll oder in Dateien", "GEHEIM" not in log and c not in log and "OSError" in log)
        p("nur Telegram und nur mit dem eigenen Token angesprochen", adressen == {"https://api.telegram.org/bot1:GEHEIM"})
    z = len(alles); A["907"] = ("Normal", "Goal: seven"); protokoll(); await asyncio.sleep(2); p("nach dem Ausschalten ist Ruhe", len(alles) == z)
asyncio.run(los()); print(f"{ok} von {n} in Ordnung"); sys.exit(ok != n)
