"""Prüft das Plugin telegram-decisions.
Nur im Temporärordner. Telegram und die Warteschlange von Hermes sind nachgebaut, das Dashboard ist das echte Programm.
Aufruf: python.exe -I probe_plugin.py <Ordner mit dashboard.py> <Ordner des Plugins>      dauert rund zwei Minuten
"""
import asyncio, contextvars, importlib.util, io, contextlib, json, os, re, sys, tempfile, threading, time, types
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
import language as sprache; sprache.einschalten("de")  # geprüft wird die deutsche Fassung
import login as zugang, remote_approval as F, dashboard as L
L.STANDARD["systeme"] = [{"id": "pi", "name": "Raspberry Pi", "art": "pi"}, {"id": "k", "name": "Kamera Flur", "art": "kamera"}]
PORT, ICH, ok, n = 8796, "12345678", 0, 0
def p(was, gut):
    global ok, n; n += 1; ok += bool(gut); print(("ok      " if gut else "FEHLER  ") + was, flush=True)
def warte(f, s=12):
    e = time.time() + s
    while time.time() < e:
        if f(): return True
        time.sleep(.05)
    return bool(f())
# --- echtes Dashboard im Temporärordner
T = Path(tempfile.mkdtemp()); H = T / "hermes"; (H / "knowledge/it-department").mkdir(parents=True); (H / "state").mkdir()
L.HIER = T; L.HERMES = H; L.MESSWERTE.datei = T / "m.json"; F.TOKEN, F.DATEI = T / "approval-token", T / "approval-code.json"; zugang.DATEI, zugang.PROTOKOLL = T / "login.json", T / "logins.log"
L.hermes_stand = lambda: {"laeuft": True}; L.Auftraege.programm = staticmethod(lambda: "hermes"); CHG = H / "knowledge/it-department/changes.md"; ANTRAEGE = {}; KURZ = "Klartext: Kurz gesagt.\nRisiko: Kaum.\nZurück: Alte Datei.\nDein Teil: Nichts.\n"; kurzteil = lambda x: "" if "Klartext:" in x or x.startswith("OHNE") else KURZ
def protokoll():
    CHG.write_text("# Protokoll\n\n" + "\n".join(f"### CHG-2026-{k} · Vorhaben {k} · geprüft · wartet auf Freigabe des Geschäftsführers\nDatum: 2026-12-24\nKlasse: {a}\nWirkung: Danach geht es.\n{kurzteil(x)}Plan Fassung 2: da\n{x}\n" for k, (a, x) in ANTRAEGE.items()), encoding="utf-8")
protokoll(); l = L.Dashboard({**json.loads(json.dumps(L.STANDARD)), "sender": []}); E = l.entscheidungen; zugang._schreiben({"passwort": zugang._eintrag("probe-passwort-1"), "codes": [], "stand": 1}); F.token_anlegen()
S = L.Server(("127.0.0.1", PORT), L.handler(l, PORT)); threading.Thread(target=S.serve_forever, daemon=True).start(); k = F.vormerken(); G = F.VORGEMERKT[k]["schluessel"]; F.einloesen(k, zugang._totp(G, int(time.time() // 30)))
def code():
    d = F._lesen(); d.update(letzter=0); F.DATEI.write_text(json.dumps(d)); F._fehler.update(n=0, bis=0.0, stufe=0); return zugang._totp(G, int(time.time() // 30))
def falsch():
    c = {zugang._totp(G, int(time.time() // 30) + i) for i in range(-2, 3)}; return next(x for x in ("123456", "234567", "345678", "456789", "567890", "678901") if x not in c)
# --- nachgebautes Hermes und Telegram
class Eintrag:
    def __init__(s, rid, befehl, grund="recursive delete", **x): s.data = {"request_id": rid, "command": befehl, "description": grund, **x}; s.result = None; s.card_deny_only = True
gate = types.ModuleType("approval.gate"); gate._lock = threading.RLock(); gate._gateway_queues = {}; geloest = []
def resolve(sitzung, wahl, resolve_all=False, reason=None, request_id=None):
    with gate._lock:
        q = gate._gateway_queues.get(sitzung) or []; e = next((e for e in q if e.data["request_id"] == request_id), None)
        if not e: return 0
        q.remove(e); e.result = wahl; geloest.append((request_id, wahl)); return 1
gate.resolve_gateway_approval = resolve; ap = types.ModuleType("approval"); ap.gate = gate; SCOPE = contextvars.ContextVar("s", default=False)
cfg = types.ModuleType("hermes_cli.config")
def wert(k):
    if not SCOPE.get(): raise RuntimeError("UnscopedSecretError")
    return ICH
cfg.get_env_value = wert; umgebung = {"TELEGRAM_ALLOWED_USERS": ICH + ", 555"}; gelesen = []; cfg.load_env_file = lambda pfad: gelesen.append(Path(pfad)) or umgebung; tg, te = types.ModuleType("telegram"), types.ModuleType("telegram.ext"); tg.InlineKeyboardButton = lambda t, callback_data: (t, callback_data); tg.InlineKeyboardMarkup = lambda z: [b for x in z for b in x]; tg.MessageEntity = lambda type, offset, length: (type, offset, length); te.CallbackQueryHandler = lambda f, pattern: (f, pattern); tg.ForceReply = lambda input_field_placeholder: ANTWORT(); te.filters = types.SimpleNamespace(StatusUpdate=types.SimpleNamespace(FORUM_TOPIC_CREATED="neu")); te.MessageHandler = lambda filt, f: themen.append(f) or ("neu", f)
sys.modules.update({"approval": ap, "approval.gate": gate, "hermes_cli": types.ModuleType("hermes_cli"), "hermes_cli.config": cfg, "telegram": tg, "telegram.ext": te})
class ANTWORT(list): pass
klappen = []; chat, weg, kaputt, alles, nr, themen, felder, geloescht = {}, [], [0], [], [100], [], [], []
class BadRequest(Exception): pass
class Bot:
    async def send_message(s, chat_id, text, message_thread_id, reply_markup=None, entities=None, disable_notification=False):
        if kaputt[0]: kaputt[0] -= 1; raise BadRequest("x")
        klappen.append((text, entities, disable_notification)); assert chat_id == int(ICH) and message_thread_id == 44 and 0 < len(text) <= 4096 and all(len(d.encode()) <= 64 for _, d in reply_markup or [])
        nr[0] += 1; chat[nr[0]] = (text, reply_markup or []); alles.append(text); felder.append((text, isinstance(reply_markup, ANTWORT))); return types.SimpleNamespace(message_id=nr[0])
    async def delete_message(s, chat_id, message_id): weg.append(message_id); chat.pop(message_id, None); return True
    async def delete_forum_topic(s, chat_id, message_thread_id): geloescht.append((chat_id, message_thread_id)); return True
    async def edit_message_text(s, chat_id, message_id, text, reply_markup=None):
        if message_id not in chat: raise BadRequest("x")
        chat[message_id] = (text, reply_markup or []); alles.append(text); return True
PF = Path(sys.argv[2]) / "decisions.py"; sp = importlib.util.spec_from_file_location("ent", PF, loader=sprache.Lader("ent", str(PF))); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
M.THEMA = 44; M.PORT, M.TOKEN, M.ORDNER, M.RUHE, M.TAKT_ANTRAG, M.TAKT_BEFEHL = PORT, F.TOKEN, T / "zustand", .3, .3, .2; echt = time.sleep; M.time = types.SimpleNamespace(time=time.time, sleep=lambda s: echt(min(s, .02)), strftime=time.strftime, localtime=time.localtime)
loop = asyncio.new_event_loop(); threading.Thread(target=loop.run_forever, daemon=True).start(); reg = {}; griff = []
M.register(types.SimpleNamespace(register_hook=lambda a, f: reg.update({a: f}), register_platform_handler=lambda a, f: reg.update({a: f})))
def imloop(c, scope=True):
    async def x(): SCOPE.set(scope); r = c(); return await r if asyncio.iscoroutine(r) else r
    return asyncio.run_coroutine_threadsafe(x(), loop).result(30)
# Wie im echten Betrieb: Beim Verbinden ist kein Profil gebunden, get_env_value wirft
verbinde = lambda: imloop(lambda: reg["telegram"](types.SimpleNamespace(bot=Bot(), add_handler=lambda h, group=0: griff.append(h) if h[0] != "neu" else themen.append(group)), None), False)
umgebung = {}; verbinde(); p("keine Kennung in der Liste: nichts wird verschickt", M._ziel == "" and "keine Kennung" in (M.ORDNER / "log.txt").read_text(encoding="utf-8"))
umgebung = {"TELEGRAM_ALLOWED_USERS": "abc"}; M._ziel = ""; p("unbrauchbarer Eintrag gilt nicht", M._erlaubt() == ""); umgebung = {"TELEGRAM_ALLOWED_USERS": ICH + ", 555"}
p("spätere Nachricht holt die Kennung nach, aus der Liste und nicht vom Absender", (imloop(lambda: reg["pre_gateway_dispatch"](event=types.SimpleNamespace(text="hallo", message_id=1, source=types.SimpleNamespace(platform=types.SimpleNamespace(value="telegram"), chat_id="999", user_id="999", thread_id="44"))), False), M._ziel == ICH)[1])
M._ziel = ""; griff.clear(); verbinde(); p("Verbinden ohne gebundenes Profil: Kennung kommt aus der .env des Hauptprofils", M._ziel == ICH and all(g == M.HERMES / ".env" for g in gelesen))
def knopf(text): return next(((i, d) for i, (_, z) in sorted(chat.items(), reverse=True) for t, d in z if t == text), (None, None))
def tippe(text=None, wer=ICH, ziel=None):
    i, d = ziel or knopf(text); antwort = []
    async def ans(t=""): antwort.append(t)
    imloop(lambda: griff[0][0](types.SimpleNamespace(callback_query=types.SimpleNamespace(data=d, from_user=types.SimpleNamespace(id=int(wer)), message=types.SimpleNamespace(message_id=i, chat=types.SimpleNamespace(id=int(ICH))), answer=ans)), None)); return antwort
mid = [5000]
def schreib(text, wer=ICH, thema="44", chatid=ICH):
    mid[0] += 1; t = time.time(); r = imloop(lambda: reg["pre_gateway_dispatch"](event=types.SimpleNamespace(text=text, message_id=mid[0], source=types.SimpleNamespace(platform=types.SimpleNamespace(value="telegram"), chat_id=chatid, user_id=wer, thread_id=thema))), False); schreib.dauer = time.time() - t; return r
sicht = lambda s: any(s in t for t, _ in chat.values()); weg_ist = lambda: not any(e.get("offen") for e in M._z["befehle"].values()) and not knopf("Einmal erlauben")[0]
aus = io.StringIO()
with contextlib.redirect_stderr(aus):
    # Anträge
    ANTRAEGE["901"] = ("Normal", "Ziel: eins"); protokoll(); p("Antrag kommt an, mit drei Knöpfen", warte(lambda: knopf("Freigeben")[0]) and knopf("Ablehnen")[0] and knopf("Rückfrage")[0] and sicht("Deine Entscheidung: CHG-2026-901"))
    p("Nachricht nennt Klasse, Planfassung und Frist", any("Normal · Plan 2 · bis" in t for t, _ in chat.values()))
    alt = knopf("Freigeben"); p("fremder Absender: Knopf tut nichts", tippe("Freigeben", wer="999") == ["Dieser Knopf gilt nicht mehr."] and M._frage is None)
    tippe("Freigeben"); p("Knopf fragt nach dem Code", warte(lambda: sicht("den Code „IT-Freigabe“"))); r = schreib(falsch()); p("Code erreicht keinen Agenten, der Hook wartet nicht", r == {"action": "skip", "reason": "Code"} and schreib.dauer < .5)
    p("falscher Code: Hinweis, nichts entschieden", warte(lambda: sicht("Code falsch")) and not E.liste); p("Code-Nachricht gelöscht, auch die falsche", mid[0] in weg)
    schreib(code()); p("richtiger Code: freigegeben", warte(lambda: sicht("CHG-2026-901: freigegeben um")) and E.liste[-1]["art"] == "ja" and E.liste[-1]["weg"] == "telegram"); p("alles andere ist weg, eine Zeile bleibt", len(chat) == 1 and not knopf("Freigeben")[0] and mid[0] in weg)
    p("alter Knopf ist tot", tippe(ziel=alt) == ["Dieser Knopf gilt nicht mehr."]); tippe("Zurücknehmen"); p("zurücknehmen geht, Antrag kommt noch einmal", warte(lambda: E.liste[-1]["status"] == "zurueckgenommen") and warte(lambda: knopf("Freigeben")[0]))
    tippe("Rückfrage"); warte(lambda: sicht("Schreib jetzt deine Frage") and M._frage); r = schreib("Was kostet das?"); p("Rückfrage geht durch, erreicht keinen Agenten, Antrag bleibt offen", r["action"] == "skip" and warte(lambda: sicht("Deine Rückfrage geht an Leo")) and E.liste[-1]["art"] == "frage" and knopf("Freigeben")[0])
    p("normale Nachricht danach geht an Leo", schreib("Was ist offen?") is None); tippe("Ablehnen"); warte(lambda: sicht("den Code „IT-Freigabe“")); schreib(code()[:3] + " " + zugang._totp(G, int(time.time() // 30))[3:]); p("ablehnen, Code mit Leerzeichen", warte(lambda: sicht("CHG-2026-901: abgelehnt um")) and E.liste[-1]["art"] == "nein")
    e = M._z["antraege"]["CHG-2026-901"]; e["knopf_bis"] = 1; p("Knopf zum Zurücknehmen verschwindet", warte(lambda: not knopf("Zurücknehmen")[0]))
    r = schreib(code()); p("Code ohne offene Frage: gelöscht, erreicht niemanden", r["action"] == "skip" and warte(lambda: sicht("Gerade wartet nichts auf einen Code"))); p("Code von fremdem Konto oder aus anderem Chat geht das Plugin nichts an", schreib("123456", wer="999") is None and schreib("123456", chatid="999") is None)
    ANTRAEGE.clear(); ANTRAEGE["902"] = ("Kritisch", "\n".join(f"Schritt {i}: " + "x" * 90 for i in range(90))); chat.clear(); protokoll(); warte(lambda: knopf("Freigeben")[0]); t = [chat[i][0] for i in sorted(chat)]; p("Kritisch: ganzer Text in Stücken, Knöpfe nur am letzten, keine Rückfrage", len(t) >= 4 and all(f"Schritt {i}:" in "".join(t) for i in range(90)) and [bool(chat[i][1]) for i in sorted(chat)] == [False] * (len(t) - 1) + [True] and not knopf("Rückfrage")[0])
    e = M._z["antraege"]["CHG-2026-902"]; e["bis"] = 1; p("Frist vorbei: abgelaufen, nur noch neu anfordern", warte(lambda: sicht("CHG-2026-902: abgelaufen, es ist nichts passiert") and len(chat) == 1) and not knopf("Freigeben")[0]); tippe("Neu anfordern"); p("neu anfordern: neue Nachricht, neue Kennung", warte(lambda: knopf("Freigeben")[0]) and M._z["antraege"]["CHG-2026-902"]["nonce"] != e["nonce"])
    tippe("Freigeben"); warte(lambda: M._frage); ANTRAEGE["902"] = ("Kritisch", "Ziel: geändert"); protokoll(); p("Antrag geändert: alte Knöpfe weg, neue Fassung kommt", warte(lambda: sicht("Der Antrag wurde geändert")) and warte(lambda: knopf("Freigeben")[0]) and M._frage is None)
    tippe("Freigeben"); warte(lambda: M._frage); x = code()
    for _ in range(3): schreib(falsch()); echt(.6)
    p("drei falsche Codes: Anfrage ungültig, neu anfordern möglich", warte(lambda: sicht("nach drei falschen Codes ungültig")) and knopf("Neu anfordern")[0] and not knopf("Freigeben")[0])
    ANTRAEGE.clear(); protokoll(); chat.clear(); ANTRAEGE["903"] = ("Normal", "Ziel: 192.168.1.77 am Raspberry Pi"); protokoll(); p("Adresse ausgeblendet: Hinweis da, Freigeben geht", warte(lambda: knopf("Freigeben")[0]) and sicht("Eine Adresse ist ausgeblendet") and not sicht("192.168"))
    ANTRAEGE.clear(); ANTRAEGE["904"] = ("Normal", "Passwort: Sommer2026x"); protokoll(); p("Zugangsdaten: kein Freigeben, Ablehnen schon", warte(lambda: sicht("Zugangsdaten sind ausgeblendet")) and warte(lambda: knopf("Ablehnen")[0]) and not knopf("Freigeben")[0] and not sicht("Sommer2026x")); p("im Dashboard erledigt: Nachricht wird zu einer Zeile", (ANTRAEGE.clear(), protokoll(), warte(lambda: sicht("CHG-2026-904: schon entschieden")))[2])
    # Fehler beim Senden, fehlende Felder
    chat.clear(); kaputt[0] = 0; ANTRAEGE["905"] = ("Kritisch", "\n".join("y" * 95 for _ in range(80))); e2 = Bot.send_message; z = [0]
    async def stolpern(s, **kw):
        z[0] += 1
        if z[0] == 3: raise BadRequest("x")
        return await e2(s, **kw)
    Bot.send_message = stolpern; protokoll(); p("ein Stück kommt nicht an: alles zurück, kein Knopf", warte(lambda: M._z["antraege"].get("CHG-2026-905", {}).get("stand") == "fehler") and not chat); Bot.send_message = e2
    M._z["antraege"]["CHG-2026-905"]["zeit"] = 0; p("nach einer Minute neuer Versuch", warte(lambda: knopf("Freigeben")[0])); ANTRAEGE.clear(); protokoll(); warte(lambda: sicht("905: schon"))
    chat.clear(); M._antrag_senden({"id": "CHG-2026-999", "fassung": "x", "klasse": "Normal", "titel": "ohne Feld", "text_teile": ["a"], "rest_sekunden": 600}); p("Feld nur_dashboard fehlt: kein Freigeben", knopf("Ablehnen")[0] and not knopf("Freigeben")[0]); M._z["antraege"].clear()
    # Befehle
    chat.clear(); q = lambda rid, b, s="agent:pc:local:dm:x", **x: gate._gateway_queues.setdefault(s, []).append(Eintrag(rid, b if not b.strip() or b.startswith("#") or rid.startswith("ohne") else "# Was: Test\n# Warum: Probe\n" + b, **x)); q("r1", "rm -rf C:/tmp/leer"); echt(1.2); p("Befehle ab Werk aus: nichts wird geschickt", not chat and not M._z["befehle"])
    F.schalten(True, True); p("Schalter an: Befehl kommt mit ganzem Text, Agent und Grund", warte(lambda: knopf("Einmal erlauben")[0]) and sicht("rm -rf C:/tmp/leer") and sicht("Pia (PC)") and sicht("Löscht Dateien oder ganze Ordner.") and sicht("Ordner: unbekannt")); p("nie dauerhaft erlauben", not any(w in t.lower() for _, z in chat.values() for t, _ in z for w in ("immer", "always", "session")))
    tippe("Einmal erlauben"); warte(lambda: M._frage); schreib(falsch()); p("falscher Code: Befehl läuft nicht", warte(lambda: sicht("Code falsch")) and not geloest); schreib(code()); p("richtiger Code: genau einmal erlaubt", warte(lambda: geloest == [("r1", "once")]) and warte(lambda: sicht("Befehl von Pia (PC): einmal erlaubt"))); p("der Befehl steht danach nicht mehr im Chat", not sicht("rm -rf"))
    q("r2", "rm -rf C:/tmp/zwei"); warte(lambda: knopf("Einmal erlauben")[0]); tippe("Ablehnen"); warte(lambda: M._frage); schreib(code()); p("ablehnen", warte(lambda: geloest[-1:] == [("r2", "deny")]))
    q("r3", "rm -rf C:/tmp/drei"); warte(lambda: knopf("Einmal erlauben")[0]); tippe("Einmal erlauben"); warte(lambda: M._frage); gate._gateway_queues.clear(); p("Befehl wartet nicht mehr: aufgeräumt, nichts erlaubt", warte(lambda: weg_ist()) and geloest[-1:] == [("r2", "deny")] and M._frage is None)
    q("r4", "rm -rf C:/tmp/vier"); warte(lambda: knopf("Einmal erlauben")[0]); tippe("Einmal erlauben"); warte(lambda: M._frage); gate._gateway_queues["agent:pc:local:dm:x"][0].data["command"] = "rm -rf C:/"; vorher = len(E.liste); schreib(code()); p("Befehl unter der Hand geändert: Hinweis, Code bleibt unverbraucht, nichts läuft", warte(lambda: sicht("oder hat sich geändert")) and M._frage is None and F._lesen()["letzter"] == 0 and geloest[-1:] == [("r2", "deny")] and len(E.liste) == vorher); gate._gateway_queues.clear(); warte(lambda: M._frage is None)
    chat.clear(); q("r5", "curl -u ich:geheim http://x"); p("Zugangsdaten im Befehl: kein Erlauben", warte(lambda: knopf("Ablehnen")[0]) and not knopf("Einmal erlauben")[0] and not sicht("geheim")); gate._gateway_queues.clear(); warte(lambda: weg_ist())
    chat.clear(); q("r6", "mach --mit *** weiter"); p("Hermes hat selbst etwas ausgeblendet: kein Erlauben", warte(lambda: knopf("Ablehnen")[0]) and not knopf("Einmal erlauben")[0]); gate._gateway_queues.clear(); warte(lambda: weg_ist())
    chat.clear(); q("r7", "ping 192.168.1.100"); p("Adresse im Befehl: Hinweis, Erlauben geht", warte(lambda: knopf("Einmal erlauben")[0]) and sicht("Eine Adresse ist ausgeblendet") and not sicht("192.168")); gate._gateway_queues.clear(); warte(lambda: weg_ist())
    d = M._dashboard; M._dashboard = lambda m, w, x=None: (0, {}) if w.endswith("anzeige") else d(m, w, x); chat.clear(); q("r8", "rm -rf C:/tmp/acht"); p("Anzeige nicht verfügbar: gar kein Knopf", warte(lambda: sicht("Anzeige nicht verfügbar")) and not knopf("Einmal erlauben")[0] and not knopf("Ablehnen")[0]); M._dashboard = d; gate._gateway_queues.clear(); warte(lambda: weg_ist())
    q("r9", "rm -rf C:/tmp/neun"); warte(lambda: knopf("Einmal erlauben")[0]); tippe("Einmal erlauben"); warte(lambda: M._frage); M._dashboard = lambda m, w, x=None: (500, {"fehler": "Interner Fehler"}) if w.endswith("befehl") else d(m, w, x); schreib(code()); p("Fehler im Dashboard beim Code: nichts läuft", warte(lambda: sicht("nicht angenommen")) and geloest[-1:] == [("r2", "deny")]); M._dashboard = d; gate._gateway_queues.clear(); warte(lambda: not any(e["offen"] for e in M._z["befehle"].values()))
    # Sofort getippt, während Telegram die Antwort auf das Senden noch schuldet
    e3 = Bot.send_message
    async def zaeh(s, **kw):
        m = await e3(s, **kw); await asyncio.sleep(.4 if kw.get("reply_markup") else 0); return m
    Bot.send_message = zaeh; chat.clear(); q("rs", "rm -rf C:/tmp/schnell"); warte(lambda: knopf("Einmal erlauben")[0]); frueh = not M._z["befehle"].get("rs"); a = tippe("Einmal erlauben"); p("sofort getippt: Knopf gilt trotzdem", frueh and a == [""] and warte(lambda: M._frage)); Bot.send_message = e3; gate._gateway_queues.clear(); warte(lambda: weg_ist() and M._frage is None)
    t0 = time.time(); p("erfundener Knopf bleibt ungültig", tippe(ziel=(nr[0], "ent:ja:" + "0" * 32)) == ["Dieser Knopf gilt nicht mehr."] and time.time() - t0 < 5 and M._frage is None)
    # Aus Versehen entstandene Themen
    p("Fragen nach Code und Rückfrage öffnen das Antwortfeld, sonst nichts", all(f == ("den Code „IT-Freigabe“" in t or "deine Frage. Ein" in t or "Code falsch" in t) for t, f in felder) and any(f for _, f in felder))
    def thema(name, tid, wer=ICH, chatid=ICH): imloop(lambda: themen[0](types.SimpleNamespace(effective_message=types.SimpleNamespace(forum_topic_created=types.SimpleNamespace(name=name), message_thread_id=tid, chat=types.SimpleNamespace(id=int(chatid)), from_user=types.SimpleNamespace(id=int(wer)))), None), False)
    for a in (("/status", 201), ("PC", 202), ("12345", 203), ("1234567", 204), ("Code 123456", 205), ("123456", 44), ("123456", 206, "999"), ("123456", 207, ICH, "999")): thema(*a)
    thema("625462", 301); thema("477 679", 302); echt(1); vorher = list(geloescht); p("Thema mit Code im Namen: gelöscht, nach kurzem Abstand, alle anderen bleiben", not vorher and warte(lambda: len(geloescht) == 2, 8) and sorted(geloescht) == [(int(ICH), 301), (int(ICH), 302)] and 31 in themen)
    # Zugriff auf Hermes bricht: keine Nachricht, nichts läuft
    chat.clear(); schloss = gate._lock; del gate._lock; gate._gateway_queues.setdefault("agent:pc:local:dm:x", []).append(Eintrag("rx", "rm -rf C:/tmp/elf")); echt(1.2); p("Warteschlange nicht lesbar: keine Nachricht, nichts erlaubt", not chat and M._warteschlange() is None and geloest[-1:] == [("r2", "deny")]); gate._gateway_queues.clear(); gate._lock = schloss
    # Kurz fürs Handy (5.16): Das Wichtigste offen, der ganze Text vollständig, aber zugeklappt
    u16 = lambda x: len(x.encode("utf-16-le")) // 2
    def offen(text, ent):
        ent = [x for x in ent or [] if x[0] != "bold"]
        roh = text.encode("utf-16-le"); a = ent[0][1] * 2 if ent else len(roh); e = a + ent[0][2] * 2 if ent else a; return (roh[:a] + roh[e:]).decode("utf-16-le"), roh[a:e].decode("utf-16-le")
    ANTRAEGE.clear(); protokoll(); echt(.8); chat.clear(); klappen.clear(); voll = "\n".join(f"Punkt {i}: " + "🔔 zz " * 12 for i in range(60)); ANTRAEGE["907"] = ("Kritisch", "Klartext: Das **Dashboard** wird sicherer. Danach läuft alles wie immer.\nRisiko: Kurz nicht erreichbar.\nZurück: alte Dateien zurück\nDein Teil: Nichts.\n" + voll); protokoll(); warte(lambda: knopf("Freigeben")[0]); K = [offen(t, e) + (l,) for t, e, l in klappen]
    p("Kritisch: der ganze Antrag kommt mit, zugeklappt", len(K) > 1 and all(f"Punkt {i}:" in "".join(z for _, z, _ in K) for i in range(60)) and not any("Punkt" in o for o, _, _ in K)); p("Stücke davor kommen ohne Ton, die letzte Nachricht mit", [l for _, _, l in K] == [True] * (len(K) - 1) + [False])
    fett = lambda t, e: [t.encode("utf-16-le")[a * 2:(a + l) * 2].decode("utf-16-le") for art, a, l in e or [] if art == "bold"]
    p("Begriffe sind fett, sonst nichts", fett(*klappen[-1][:2])[:6] == ["Deine Entscheidung:", "Was:", "Risiko:", "Weg zurück:", "Dein Teil:"] and all(x.endswith((":", "?")) and "\n" not in x for t, e, _ in klappen for x in fett(t, e)))
    o = K[-1][0]; p("letzte Nachricht: Name, Was, Risiko, Zurück, ohne Sternchen", all(x in o for x in ("CHG-2026-907", "Kritisch · Plan 2 · bis", "Was: Das Dashboard wird sicherer.", "Risiko: Kurz", "Weg zurück: alte Dateien")) and "*" not in o); p("offen stehen höchstens 700 Zeichen", all(len(x) < 700 for x, _, _ in K)); p("nichts ist zu lang für Telegram", all(u16(t) <= 4096 for t, _, _ in klappen))
    ANTRAEGE.clear(); protokoll(); warte(lambda: sicht("907: schon")); chat.clear(); klappen.clear(); q("k1", 'powershell -Command "Remove-Item C:/tmp/k1"', "agent:pc:local:dm:x"); warte(lambda: knopf("Einmal erlauben")[0]); o, z = offen(*klappen[-1][:2]); p("Befehl: Einschätzung und deutscher Grund offen, ganzer Befehl zugeklappt", "🔴 Kann etwas ändern oder löschen." in o and "Löscht Dateien oder ganze Ordner." in o and "Remove-Item" in z and "Remove-Item" not in o)
    p("Befehl: Begriffe fett, Uhrzeit nicht", (lambda f: any(x.endswith("fragt:") for x in f) and "Hermes sagt:" in f and "Ganzer Befehl:" in f and not any("Bis" in x for x in f))(fett(*klappen[-1][:2]))); gate._gateway_queues.clear(); warte(lambda: weg_ist()); chat.clear(); klappen.clear(); q("k2", "ls -la /c/Users"); warte(lambda: knopf("Einmal erlauben")[0]); p("Lesebefehl wird als solcher gezeigt", "✅ Liest nur" in klappen[-1][0]); gate._gateway_queues.clear(); warte(lambda: weg_ist())
    chat.clear(); klappen.clear(); q("k3", "ls -la $(rm x)"); warte(lambda: knopf("Einmal erlauben")[0]); p("Trick hinter den Kopfzeilen gilt nicht als Lesen", "✅ Liest nur" not in klappen[-1][0]); gate._gateway_queues.clear(); warte(lambda: sicht("wartet nicht mehr"))
    # 5.17: im Dashboard entschieden heißt still verschwinden, abgelaufen heißt Bescheid sagen
    chat.clear(); n0 = len(alles); q("s1", "rm -rf C:/tmp/s1"); warte(lambda: knopf("Einmal erlauben")[0]); n1 = len(alles); gate._gateway_queues.clear(); warte(lambda: weg_ist()); echt(.5); p("im Dashboard entschieden: Frage verschwindet, keine neue Nachricht", not chat and len(alles) == n1)
    q("s2", "rm -rf C:/tmp/s2"); warte(lambda: knopf("Einmal erlauben")[0]); M._z["befehle"]["s2"]["bis"] = time.time(); gate._gateway_queues.clear(); p("abgelaufen: eine Zeile sagt es", warte(lambda: sicht("ist in Telegram abgelaufen. Es wurde nichts erlaubt")) and not knopf("Einmal erlauben")[0])
    # Ohne vollständige Kurzfassung kein Freigeben (Auflage zu 061)
    ANTRAEGE.clear(); chat.clear(); ANTRAEGE["908"] = ("Kritisch", "OHNE: x\nKlartext: Etwas.\nZurück: y\nDein Teil: nichts"); protokoll(); p("Antrag ohne Risiko: Hinweis, kein Freigeben, Ablehnen schon", warte(lambda: knopf("Ablehnen")[0]) and sicht("In der Kurzfassung fehlt: Risiko.") and not knopf("Freigeben")[0])
    ANTRAEGE.clear(); protokoll(); warte(lambda: sicht("908: schon")); chat.clear(); q("ohne1", "rm -rf C:/tmp/k7"); p("Befehl ohne Was und Warum: kein Erlauben, Ablehnen schon", warte(lambda: knopf("Ablehnen")[0]) and sicht("In der Kurzfassung fehlt: Was, Warum.") and not knopf("Einmal erlauben")[0]); gate._gateway_queues.clear(); warte(lambda: sicht("wartet nicht mehr"))
    # Not-Aus, Neustart, Protokoll
    ANTRAEGE["906"] = ("Normal", "Ziel: Ende"); protokoll(); warte(lambda: knopf("Freigeben")[0]); M._sichern(); alt = json.loads((M.ORDNER / "zustand.json").read_text()); M._z = {"antraege": {}, "befehle": {}}; M._laden(); p("nach einem Neustart gilt die alte Nachricht weiter, nichts doppelt", M._z["antraege"]["CHG-2026-906"]["nonce"] == alt["antraege"]["CHG-2026-906"]["nonce"])
    l.fern_aus({"an": False}); p("Not-Aus: Knöpfe weg", warte(lambda: sicht("ist ausgeschaltet")) and not knopf("Freigeben")[0]); chat.clear(); q("ra", "rm -rf C:/tmp/zehn"); echt(1); p("Not-Aus: auch keine Befehle", not chat)
    datei = (M.ORDNER / "log.txt").read_text(encoding="utf-8") + (M.ORDNER / "zustand.json").read_text(); p("Protokoll und Zustand ohne Code, Befehl, Kennung, Schlüssel", not re.search(r"\b\d{6}\b", re.sub(r"\d\d:\d\d:\d\d|2026-\d\d-\d\d|\d+\.\d+", "", datei)) and not any(x in datei for x in ("rm -rf", "geheim", ICH, F.TOKEN.read_text(), "Vorhaben")))
    p("kein Codetext in einer Nachricht", not any(re.search(r"\b\d{6}\b", t) for t in alles)); p("keine Fehler im Takt", "Fehler:" not in datei)
print(f"\n{ok} von {n} in Ordnung"); sys.stdout.flush()
if ok != n: print((M.ORDNER / "log.txt").read_text(encoding="utf-8")[-1500:]); sys.stdout.flush()
os._exit(ok != n)
