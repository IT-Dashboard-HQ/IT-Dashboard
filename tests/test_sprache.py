"""Prüft Englisch und Deutsch: gleiche Auswertung des Protokolls, vollständige Übersetzung, keine deutschen Reste im Code.
Aufruf: python -I tests/test_language.py (danach noch einmal mit „de“ als Argument, das macht der Test selbst)"""
import ast, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
W = Path(__file__).resolve().parents[1]; D = W / "it-dashboard"; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import language as sprache
if len(sys.argv) > 1:
    sprache.einschalten(sys.argv[1]); import dashboard as L
    aus = {}
    for s in ("de", "en"):
        H = Path(tempfile.mkdtemp()); (H / "knowledge/it-department").mkdir(parents=True); shutil.copy(W / f"tests/daten/protokoll.{s}.md", H / "knowledge/it-department/changes.md"); L.HERMES = H
        aus[s] = [[v["nr"], v["spalte"], sorted(v["felder"]), [[x["wer"], x["was"], x["fertig"], x["tag"]] for x in v["weg"]]] for v in L.vorhaben()["vorhaben"]]
    aus["art"] = [c["art"] for c in L.aenderungen()]; aus["name"] = L.namen.RUF["pc"]; aus["fehler"] = L.namen.pruefen("x", "y", {})[1]; aus["sprache"] = L.SPRACHE
    print(json.dumps(aus)); sys.exit()
n = [0, 0]
def p(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
E = {s: json.loads(subprocess.run([sys.executable, "-I", "-B", __file__, s], capture_output=True, text=True, check=True).stdout) for s in ("en", "de")}
for s in E: p(f"{s}: deutsches und englisches Protokoll werden gleich gelesen", E[s]["de"] == E[s]["en"], [x for x in zip(E[s]["de"], E[s]["en"]) if x[0] != x[1]][:2])
ohne = lambda L: [[a, b, [[w, f, t] for w, _, f, t in d]] for a, b, _, d in L]
p("beide Sprachen kommen zum selben Stand", ohne(E["en"]["en"]) == ohne(E["de"]["de"]))
p("Stationen heißen in der eingestellten Sprache", [x[1] for x in E["en"]["en"][0][3]] == ["Number", "Plan", "Review", "Review", "Approval", "Execution", "Sign-off"] and [x[1] for x in E["de"]["de"][0][3]][2] == "Prüfung")
p("Namen und Meldungen", (E["en"]["name"], E["de"]["name"]) == ("Piper", "Pia") and E["en"]["fehler"].startswith("There is no") and E["de"]["fehler"].startswith("Diesen"), (E["en"]["fehler"], E["de"]["fehler"]))
# im Code stehen keine deutschen Anzeigetexte mehr; Muster, die beide Sprachen lesen, sind erlaubt
T = json.loads((D / "languages/de.json").read_text(encoding="utf-8")); rest = []
for q in [*(D / f"{m}.py" for m in sprache.MODULE), W / "plugins/telegram-decisions/decisions.py"]:
    baum = ast.parse(q.read_text(encoding="utf-8")); doc = {id(x.body[0].value) for x in ast.walk(baum) if isinstance(x, (ast.Module, ast.FunctionDef, ast.ClassDef)) and x.body and isinstance(x.body[0], ast.Expr)}
    rest += [(q.name, x.value[:70]) for x in ast.walk(baum) if isinstance(x, ast.Constant) and isinstance(x.value, str) and id(x) not in doc and re.search("[äöüÄÖÜ„]", x.value) and not re.search(r"[|\\\[]", x.value) and "Themas schickt" not in x.value and x.value not in ("läuft", "geprüft", "was läuft")]
p("Python: keine deutschen Reste", not rest, rest[:6])
werte = {**T["texte"], **{k: v for d in T["dateien"].values() for k, v in d.items()}}
p("Platzhalter stimmen überein", not [k for k, v in werte.items() if k.count("{}") != v.count("{}") or k.count("%s") != v.count("%s")])
p("beide Fassungen der Oberfläche sind gebaut", (D / "dashboard.js").exists() and (D / "dashboard.de.js").exists() and "Zu entscheiden" in (D / "dashboard.de.js").read_text(encoding="utf-8") and "Zu entscheiden" not in (D / "dashboard.js").read_text(encoding="utf-8"))
js = (D / "dashboard.js").read_text(encoding="utf-8"); reste = sorted(set(re.findall(r'"([^"\\]*[äöüÄÖÜß„][^"\\]*)"', js)))
p("Oberfläche: keine deutschen Reste", not [r for r in reste if r != "groß" and "sßxz" not in r], reste[:12])
import subprocess; p("Webseite zeigt den aktuellen Changelog, in beiden Sprachen", subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parents[1] / "tools/website.py"), "--pruefen"], capture_output=True).returncode == 0)
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
