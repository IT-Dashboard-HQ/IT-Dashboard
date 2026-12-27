"""Prüft die Liste der Befehle, die Hermes selbst erlaubt hat: Zählung, kein Geheimnis in der Antwort, nichts geändert, nichts bleibt liegen. Aufruf: python -I tests/test_auto_approved.py"""
import glob, hashlib, http.client, io, json, os, sqlite3, sys, tempfile, threading, time
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard")); sys.dont_write_bytecode = True
H = Path(tempfile.mkdtemp()); os.environ["DASHBOARD_HERMES"] = str(H)
import auto_approved as D, dashboard as L
L.HERMES = H; n = [0, 0]
def p(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
z = lambda b, s=(): D.anzeigen(b, s, L.fern.GEHEIM, L.fern.ADRESSE)
r = z("dir C:\\Temp /s"); p("harmlos: Rest nach dem Klick", r["programm"] == "dir" and r["details"] and "Temp" in r["befehl"] and not r["maskiert"], r)
r = z("ls " + "ab " * 200); p("höchstens 160 Zeichen", r["gekuerzt"] and len(r["befehl"]) <= 163 and r["laenge"] == 603, r); r = z("ping 10.1.2.3"); p("Adresse ersetzt", "10.1" not in r["befehl"] and r["details"], r)
SCHLECHT = ['echo passwort=geheim', 'echo kennwort: geheim', 'net use \\\\srv\\share geheim', 'dir \\\\server\\c$', 'findstr "mein Passwort ist x y" a.txt', 'type C:\\Users\\Anna\\a.txt', 'ls /home/pi', 'tool -u anna', 'tool --user=anna', 'echo a@example.com',
            'echo sk-abcdefghijklmnop1234', 'echo 0123456789abcdef0123456789abcdef', 'dir & python -c "x"', 'PW=geheim ls', 'echo %API%', 'echo $GEHEIMWORT', 'nslookup nas.fritz.box', 'echo Cookie: sessionid=ab', 'C:\\tools\\powershell.exe -c x', '"C:\\Program Files\\Git\\bin\\bash.exe" -c x', 'echo YWJjZGVmZ2hpamtsbW5vcHFyc3R1dnd4eXo0NTY=', 'tool --token abc', 'x' * 60, '', '%%%']
for b in SCHLECHT: r = z(b); p("ausgeblendet: " + b[:34], r["maskiert"] and not r["befehl"] and not r["details"] and "geheim" not in json.dumps(r).lower() and "PW" not in r["programm"], r)
r = z("type login.json", ["*login.json*"]); p("Sperrliste gilt auch hier", r["maskiert"] and not r["befehl"], r)
(H / "config.yaml").write_text("approvals:\n  mode: smart\n  deny:\n    - '*login.json*'\n    # x\n    - \"*key.pem*\"\n  timeout: 1800\nother:\n  - nein\n", encoding="utf-8"); p("Sperrliste gelesen", D.sperrliste(H / "config.yaml") == ["*login.json*", "*key.pem*"], D.sperrliste(H / "config.yaml"))
jetzt = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0); J = jetzt.timestamp()
def bank(ordner, zeilen):
    ordner.mkdir(parents=True, exist_ok=True); db = sqlite3.connect(ordner / "state.db"); db.execute("pragma journal_mode=wal"); db.execute("create table sessions(id text, title text)"); db.execute("create table messages(id integer primary key, session_id text, role text, content text, tool_calls text, tool_call_id text, tool_name text, timestamp real)")
    for ruf, zeit, befehl, mal in zeilen:
        if befehl is not None: db.execute("insert into messages(session_id,role,content,tool_calls,timestamp) values('s1','assistant','',?,?)", (json.dumps([{"id": ruf, "function": {"name": "terminal", "arguments": json.dumps({"command": befehl})}}]), zeit - 1))
        for k in range(mal): db.execute("insert into messages(session_id,role,content,tool_call_id,tool_name,timestamp) values('s1','tool',?,?,'terminal',?)", (json.dumps({"output": "x", "exit_code": 0, "approval": "Command was flagged (script execution via -c flag) and auto-approved by smart approval."}), ruf, zeit + k))
    db.commit(); return db
offen = [bank(H, [("a1", J, "dir", 2), ("a2", J - 60, "echo passwort=UltraGeheim77", 1), ("a3", J - 120, None, 1), ("alt", J - 20 * 86400, "dir", 1)]), bank(H / "profiles/pc", [(f"p{i}", J - 86400 - i, "powershell -c Get-Date", 1) for i in range(230)] + [("w", J - 9 * 86400, "dir", 1)])]
(H / "profiles/pc/config.yaml").write_text("approvals:\n  deny: []\n", encoding="utf-8")
offen[0].execute("insert into messages(session_id,role,content,tool_call_id,tool_name,timestamp) values('s1','tool',?,'nur','read_file',?)", (json.dumps({"content": "Plan: auto-approved by smart approval"}), J)); offen[0].commit()
finger = lambda: {str(f): hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in sorted(glob.glob(str(H) + "/**/state.db*", recursive=True)) if not f.endswith("-shm")}; vorher = finger(); reste = lambda: set(glob.glob(tempfile.gettempdir() + "/dashboard-*")); rv = reste(); dateien = {str(x) for x in L.HIER.iterdir()}
aus = io.StringIO()
with redirect_stdout(aus): r = L.smart_freigaben()
T = json.dumps(r, ensure_ascii=False); tag = lambda d: f"{jetzt - timedelta(days=d):%Y-%m-%d}"; zahl = {(x["datum"], x["profil"]): x["anzahl"] for x in r["tage"]}
p("je Aufruf einmal gezählt, Bericht darüber zählt nicht", zahl.get((tag(0), "default")) == 3, zahl); p("Tageszahl vollständig", sum(v for (d, a), v in zahl.items() if a == "pc") == 231, zahl); p("nur die letzten 200, die Zahl dazu stimmt", r["gezeigt"] == 200 and r["anzahl_fenster"] == 233 and r["anzahl_gesamt"] == 234, [r[k] for k in ("gezeigt", "anzahl_fenster", "anzahl_gesamt")])
p("ohne Gegenstück: nicht erfunden", [x for x in r["liste"] if x.get("fehlt")][0]["programm"] == "", r["liste"][:3]); p("kein Geheimnis in Antwort und Ausgabe", "UltraGeheim" not in T + aus.getvalue() and "passwort" not in T and "Get-Date" not in T and "script execution" not in T)
p("Datenbanken unverändert", finger() == vorher); p("keine Kopie bleibt liegen", reste() == rv, reste() - rv); p("keine neue Datei im Dashboard", {str(x) for x in L.HIER.iterdir()} == dateien)
echt = L.sqlite3.connect
def zu(ziel, *a, **k):
    if "uri" in k and "/pc/state.db" in str(ziel): raise sqlite3.OperationalError("locked")
    return echt(ziel, *a, **k)
L.sqlite3.connect = zu; r = L.smart_freigaben(); p("gesperrt: liest aus einer Kopie und räumt sie weg", r["anzahl_gesamt"] == 234 and reste() == rv, r["anzahl_gesamt"]); L.sqlite3.connect = echt
kopieren = L.shutil.copyfile; L.sqlite3.connect = zu; L.shutil.copyfile = lambda *a: (_ for _ in ()).throw(OSError("UltraGeheim77")); aus = io.StringIO()
with redirect_stdout(aus): r = L.smart_freigaben()
L.sqlite3.connect = echt; L.shutil.copyfile = kopieren; p("nicht lesbar: sagt es, ohne Inhalt, ohne Rest", r["unlesbar"] == ["pc"] and "UltraGeheim" not in aus.getvalue() and reste() == rv and r["anzahl_gesamt"] == 3, [r["unlesbar"], aus.getvalue()])
# Über das Netz: nur angemeldet, nur von der eigenen Seite
class X:
    werte = {"port": 0}
    def __getattr__(self, k): return X()
    def __call__(self, *a, **k): return {}
an = [False]; L.zugang.vorhanden = lambda: True; L.zugang.sitzung_gueltig = lambda t: an[0]; s = L.Server(("127.0.0.1", 0), None); P = s.server_address[1]; s.RequestHandlerClass = L.handler(X(), P); threading.Thread(target=s.serve_forever, daemon=True).start()
def ruf(**k):
    c = http.client.HTTPConnection("127.0.0.1", P, timeout=20); kopf = {"Content-Type": "application/json", "Host": f"127.0.0.1:{P}", "Origin": f"http://127.0.0.1:{P}", "X-Dashboard": "1", **k}; c.request("POST", "/api/smart-freigaben", b"{}", {a: b for a, b in kopf.items() if b}); a = c.getresponse(); return a.status, a.getheader("Cache-Control"), a.read()
p("ohne Anmeldung 401", ruf()[0] == 401); an[0] = True; a = ruf(); p("angemeldet, nicht zwischengespeichert", a[0] == 200 and a[1] == "no-store" and json.loads(a[2])["gezeigt"] == 200, a[:2]); p("fremde Seite 403", ruf(Origin="http://boese.example")[0] == 403); p("ohne eigenen Kopf 403", ruf(**{"X-Dashboard": None})[0] == 403)
s.shutdown(); [d.close() for d in offen]; print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
