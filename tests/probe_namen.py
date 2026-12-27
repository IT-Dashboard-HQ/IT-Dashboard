"""Prüft „Mitarbeiter umbenennen“. Aufruf: python -I probe_names.py [Ordner des Dashboards]. Arbeitet nur mit Testdaten."""
import json, shutil, sys, tempfile, types
from pathlib import Path
Q = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "it-dashboard"); T = Path(tempfile.mkdtemp()) / "d"; T.mkdir(); shutil.copytree(Q, T, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", "source")); sys.dont_write_bytecode = True; sys.path.insert(0, str(T))
import language as sprache; sprache.einschalten("de")
import report as bericht, achievements as erfolge, dashboard as L, names as N
n = [0, 0]
def p(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
G = dict(N.STAMM)
p("ohne Einstellung die ursprünglichen Namen", N.setzen(None) == {} and N.RUF == N.STAMM)
p("Name gilt überall, auch im Wochenbericht", N.setzen({"docs": "Dana"}) == {"docs": "Dana"} and bericht.RUF["docs"] == "Dana")
p("nur ganze Namen, mit Genitiv", N.einsetzen("Dora fragt. Doras Buch, Doradur.") == "Dana fragt. Danas Buch, Doradur."); N.setzen({"compliance": "Max"}); p("Genitiv nach x", N.einsetzen("Connys roter Stift") == "Max’ roter Stift")
p("zwei Namen tauschen", N.setzen({"default": "Pia", "pc": "Leo"}) == {"default": "Pia", "pc": "Leo"} and N.einsetzen("Leo ruft Pia") == "Pia ruft Leo")
p("gleiche Namen gelten nicht", N.setzen({"default": "Pia"}) == {}); N.setzen({})
for x in ("A", "x" * 17, "<b>Leo</b>", "Leo2", "a\nb;", 'O"Neil', "../x"): p(f"abgelehnt: {x!r}", N.pruefen("pc", x, G)[1] is not None)
for x in ("Zoë", "Anna-Lena", "O’Neil", "Max M.", "Jo"): p(f"erlaubt: {x}", N.pruefen("pc", x, G) == (x, None))
p("schon vergeben", "schon" in (N.pruefen("pc", "leo", G)[1] or "")); p("unbekannte Rolle", N.pruefen("chef", "Max", G)[1] is not None and N.pruefen(["x"], "Max", G)[1] is not None)
class S: __enter__ = __exit__ = lambda *a: None
(T / "settings.json").write_text('{"port": 8791, "fremd": 1}', encoding="utf-8")
o = types.SimpleNamespace(schloss=S(), wache=types.SimpleNamespace(), beobachtet=list, werte={"systeme": [], "sender": [], "pausiert": []}); o._geraete_sichern = lambda: L.Dashboard._geraete_sichern(o); ruf = lambda i, x: L.Dashboard.mitarbeiter_name(o, {"id": i, "name": x}); lies = lambda: json.loads((T / "settings.json").read_text(encoding="utf-8"))
p("speichern", ruf("leiter", " Lea ") == {"fehler": None, "name": "Lea"} and lies()["namen"] == {"default": "Lea"} and lies()["port"] == 8791 and lies()["fremd"] == 1, lies())
p("zweiter Name dazu", ruf("pc", "Paul")["name"] == "Paul" and lies()["namen"] == {"default": "Lea", "pc": "Paul"}); p("doppelt: abgelehnt, nichts geändert", ruf("docs", "Paul")["fehler"] and lies()["namen"] == {"default": "Lea", "pc": "Paul"})
p("leer: wieder der ursprüngliche", ruf("pc", "")["name"] == "Pia" and lies()["namen"] == {"default": "Lea"}); ruf("leiter", "Leo"); p("alles zurück: Eintrag verschwindet", "namen" not in lies())
N.setzen({"security": "Sam"}); p("Sprüche der Erfolge", "Sam" in N.einsetzen("Zu ruhig, findet Sepp.")); p("Tonfall beim Fragen", "Büro Sam" in N.einsetzen(L.TON["security"]))
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
