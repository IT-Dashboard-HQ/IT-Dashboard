"""Prüft die gemeinsame Sperre für den Bot Chat (CHG-2027-033). Läuft ohne Hermes, nur in einem Temp-Ordner."""
import json, os, subprocess, sys, tempfile, threading, time, types
from pathlib import Path
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard"))
import language as sprache; sprache.einschalten("de")
import dashboard as L
T = Path(tempfile.mkdtemp()); L.HERMES = T; L.HIER = T; D = T / "state" / "botchat.lock"; S = L.BotchatSperre; ok = n = 0
def p(was, gut):
    global ok, n; n += 1; ok += bool(gut); print("OK  " if gut else "FEHLER", was)
def warte(f, s=8):
    e = time.time() + s
    while time.time() < e:
        if f(): return True
        time.sleep(.05)
    return False
a, b = S("dashboard-chat"), S("bruecke")
p("nehmen legt die Datei an, auch wenn der Ordner fehlt", a.nehmen() and D.exists())
p("Inhalt: pid, zeit, wer, kennung", set(json.loads(D.read_text())) == {"pid", "zeit", "wer", "kennung"})
p("ein Zweiter bekommt sie nicht", not b.nehmen())
b.geben(); p("wer sie nicht hat, kann sie nicht löschen", D.exists())
a.geben(); p("geben löscht sie", not D.exists())
p("danach ist der Nächste dran", b.nehmen()); b.geben()
D.write_text('{"wer":"bruecke","kennung":"x"}'); os.utime(D, (time.time() - 1300,) * 2); c = S("dashboard-chat")
p("älter als 20 Minuten wird verworfen", c.nehmen() and json.loads(D.read_text())["wer"] == "dashboard-chat" and len(list(D.parent.iterdir())) == 1); c.geben()
D.write_text("kaputt"); p("kaputter Inhalt, aber frisch: bleibt gesperrt", not S("x").nehmen()); os.unlink(D)
S.TAKT = .2; c = S("dashboard-chat"); c.nehmen(); os.utime(D, (time.time() - 1100,) * 2); p("der Zeitstempel wird im Lauf erneuert", warte(lambda: time.time() - D.stat().st_mtime < 5)); c.geben()
D.write_text('{"wer":"dashboard-chat"}'); S.aufraeumen(); p("Neustart räumt die eigene Sperre weg", not D.exists())
D.write_text('{"wer":"bruecke"}'); S.aufraeumen(); p("Neustart lässt fremde Sperren liegen", D.exists()); os.unlink(D)
code = f"import sys,time\nsys.path.insert(0,{str(Path(L.__file__).parent)!r})\nimport dashboard as L\nfrom pathlib import Path\nL.HERMES=Path({str(T)!r})\nz=0\nfor i in range(60):\n s=L.BotchatSperre('p')\n if s.nehmen():\n  f=Path({str(T/'drin')!r})\n  f.open('x').close(); time.sleep(.002); f.unlink(); z+=1; s.geben()\n else: time.sleep(.003)\nprint(z)"
P = [subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(4)]; E = [q.communicate() for q in P]
p("vier Programme gleichzeitig: nie zwei zugleich drin", all(q.returncode == 0 for q in P) and sum(int(e[0]) for e in E) > 20)
# Chat und Aufträge im Dashboard
lage = types.SimpleNamespace(z="frei"); LS = types.SimpleNamespace(leitung=threading.Lock(), schloss=threading.RLock(), zustand=lambda k: lage.z, _fertig=None, gesehene_auftraege=lambda: set(),
    entscheidungen=types.SimpleNamespace(merken=lambda *a: None, weg=lambda *a: None), handgriffe=types.SimpleNamespace(merken=lambda *a: None, weg=lambda *a: None), briefkasten=types.SimpleNamespace(zurueck=lambda *a: None))
G = L.Gespraech(LS); drin = []; G._fuehren = lambda m: (drin.append((m["an"], D.exists() and json.loads(D.read_text())["wer"])), G.lauf.update(status="fertig"))
G.start(); neu = lambda an: G.warten.append({"id": an, "an": an, "text": "Test", "ab": 0})
D.write_text('{"wer":"bruecke"}'); neu("default"); time.sleep(1.2); p("Brücke schreibt gerade: Dashboard wartet", not drin and len(G.warten) == 1)
os.unlink(D); p("Brücke fertig: Nachricht geht raus, mit eigener Sperre", warte(lambda: drin) and drin[0] == ("default", "dashboard-chat")); p("Sperre ist danach weg", warte(lambda: not D.exists()))
D.write_text('{"wer":"bruecke"}'); neu("security"); p("Fragen an andere warten nicht auf die Sperre", warte(lambda: len(drin) == 2)); os.unlink(D)
lage.z = "arbeitet"; neu("default"); time.sleep(.8); p("IT-Leiter arbeitet: keine Sperre genommen", not D.exists() and len(drin) == 2); lage.z = "frei"; warte(lambda: len(drin) == 3)
def kracht(m): raise OSError("weg")
G._fuehren = kracht; neu("default"); p("Fehler beim Senden: Sperre ist trotzdem weg", warte(lambda: not G.warten and G.lauf["status"] == "fehler") and warte(lambda: not D.exists()))
A = L.Auftraege(LS); ges = []; A.senden = lambda x: (ges.append(json.loads(D.read_text())["wer"]), (0, "ok", ""))[1]
D.write_text('{"wer":"bruecke"}'); A.liste = [{"id": "1", "punkt": "x", "bereich": "b", "text": "t", "roh": "r", "zeit": 1, "status": "wartet", "gesendet": None, "ende": None, "antwort": "", "fehler": ""}]; A.start(); time.sleep(1.8)
p("Auftrag wartet auf die Brücke", not ges); os.unlink(D); p("Auftrag geht danach raus, mit eigener Sperre", warte(lambda: ges) and ges == ["dashboard-auftrag"]); p("Sperre ist danach weg", warte(lambda: not D.exists() and A.liste[0]["status"] == "uebergeben"))
print(f"\n{ok} von {n} in Ordnung"); sys.stdout.flush(); os._exit(ok != n)
