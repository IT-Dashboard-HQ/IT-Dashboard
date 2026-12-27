"""Prüft team.py mit einem nachgestellten Hermes: anlegen, nichts überschreiben, Abbruch, Rückweg, Schreibrechte.
Aufruf: python3 tests/test_team.py"""
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PureWindowsPath

HIER = Path(__file__).resolve().parent.parent / "it-dashboard"
sys.path.insert(0, str(HIER))
import team  # noqa: E402

FALSCH = '''#!%s
import os, sys, pathlib
h, a = pathlib.Path(os.environ["HERMES_HOME"]), sys.argv[1:]
open(h / "aufrufe.log", "a").write(" ".join(a) + "\\n")
if a[:2] == ["profile", "create"]:
    if a[2] == os.environ.get("KAPUTT"): sys.exit("kein Platz")
    n, wie = h / ("weg-" + a[2]), os.environ.get("ABRISS", "").split(",")
    if a[2] == wie[0] and (not n.exists() or "immer" in wie):
        n.write_text("")
        if "halb" in wie: (h / "profiles" / a[2]).mkdir(parents=True); (h / "profiles" / a[2] / "halb").write_text("")
        sys.exit("Error: lost the running gateway during the create (GatewayClientError); the running gateway may have created 'x'")
    (h / "profiles" / a[2]).mkdir(parents=True); (h / "profiles" / a[2] / "SOUL.md").write_text("Vorgabe")
if a[:2] == ["profile", "delete"]:
    if "klemmt" in os.environ.get("ABRISS", ""): sys.exit("in Benutzung")
    import shutil; shutil.rmtree(h / "profiles" / a[2])
if a[2:4] == ["approvals", "test"]: sys.exit(0 if os.environ.get("ALT") else 3)
if a[2:4] == ["config", "get"]: print("  - image_gen" if "toolsets" in a[4] else "600")
'''
gut = schlecht = 0


def ok(was, stimmt):
    global gut, schlecht
    gut, schlecht = gut + bool(stimmt), schlecht + (not stimmt)
    print("ok  " if stimmt else "FEHLT", was)


def lauf(hermes, *argumente, **umgebung):
    dash = hermes / "it-dashboard"
    return subprocess.run([sys.executable, "-I", str(dash / "team.py"), *argumente], capture_output=True, text=True, encoding="utf-8", input="",
                          env={**os.environ, "PATH": f"{hermes / 'b'}{os.pathsep}{os.environ['PATH']}", "DASHBOARD_HERMES": str(hermes), "HERMES_HOME": str(hermes), "PYTHONIOENCODING": "utf-8", **umgebung})


def bauen(ordner):
    h = Path(ordner)
    (h / "b").mkdir()
    (h / "it-dashboard").mkdir()
    for n in ("team.py", "templates"):
        os.symlink(HIER / n, h / "it-dashboard" / n) if n == "templates" else (h / "it-dashboard" / n).write_text((HIER / n).read_text(encoding="utf-8").replace("RUHE = 10 ", "RUHE = 0 "), encoding="utf-8")
    (h / "b" / "hermes").write_text(FALSCH % sys.executable)
    (h / "b" / "hermes").chmod(0o755)
    (h / "config.yaml").write_text("agent:\n  disabled_toolsets:\n    - image_gen\n")
    (h / "SOUL.md").write_text("Mein Agent")
    return h


for sprache in ("en", "de"):
    with tempfile.TemporaryDirectory() as o:
        h = bauen(o)
        a = lauf(h, "--language", sprache, "--show")
        ok(f"{sprache}: --show ändert nichts", a.returncode == 0 and not (h / "profiles").exists() and not (h / "knowledge").exists() and not (h / "aufrufe.log").exists())
        a = lauf(h, "--language", sprache)
        ok(f"{sprache}: ohne Ja passiert nichts", a.returncode == 1 and not (h / "profiles").exists() and (h / "SOUL.md").read_text() == "Mein Agent")
        (h / "profiles/pc").mkdir(parents=True)
        for d in ("SOUL.md", "config.yaml", "profile.yaml"):
            (h / "profiles/pc" / d).write_text(f"meins {d} hermes-bots")
        a = lauf(h, "--language", sprache, "--yes")
        ok(f"{sprache}: alle acht bereit", a.returncode == 0 and "8 " in a.stdout and "fehl" not in a.stdout)
        ok(f"{sprache}: vorhandener Agent unverändert", all((h / "profiles/pc" / d).read_text() == f"meins {d} hermes-bots" for d in ("SOUL.md", "config.yaml", "profile.yaml")))
        texte = [p.read_text(encoding="utf-8") for p in [*h.glob("profiles/*/SOUL.md"), h / "SOUL.md", *h.glob("knowledge/**/*.md")]]
        ok(f"{sprache}: keine Platzhalter übrig", not any(re.search(r"\{[A-ZÄÖÜ]+\}", t) for t in texte))
        ok(f"{sprache}: Handbuch und Protokoll liegen da", all((h / "knowledge" / p).exists() for p in ("open-items.md", "it-department/handbook.md", "it-department/changes.md", "it-department/projects.md")))
        ok(f"{sprache}: Entscheidungen und acht Merkhefte liegen da", (h / "knowledge/decisions.md").exists() and len(list((h / "knowledge/it-department/notebooks").glob("*.md"))) == 8 and "notebooks/onprem.md" in (h / "profiles/onprem/SOUL.md").read_text(encoding="utf-8"))
        ok(f"{sprache}: Leiter verliert seine eigenen Sperren nicht", '"image_gen"' in (h / "aufrufe.log").read_text())
        (h / "knowledge/open-items.md").write_text("mein Text")
        vorher = {p: p.read_bytes() for p in h.rglob("*") if p.is_file() and p.suffix in (".md", ".yaml")}
        a = lauf(h, "--language", sprache, "--yes")
        ok(f"{sprache}: zweiter Lauf ändert nichts", a.returncode == 0 and vorher == {p: p.read_bytes() for p in h.rglob("*") if p.is_file() and p.suffix in (".md", ".yaml")})
        a = lauf(h, "--language", sprache, "--undo", "--yes")
        ok(f"{sprache}: Rückweg", a.returncode == 0 and (h / "SOUL.md").read_text() == "Mein Agent" and "image_gen" in (h / "config.yaml").read_text() and not (h / "profile.yaml").exists())

with tempfile.TemporaryDirectory() as o:
    h = bauen(o)
    a = lauf(h, "--language", "en", "--yes", KAPUTT="cloud")
    ok("Fehler bei einem: der Haupt-Agent bleibt, wie er ist", a.returncode == 1 and (h / "SOUL.md").read_text() == "Mein Agent" and "6 of 8 ready" in a.stdout)
    a = lauf(h, "--language", "en", "--yes")
    ok("Zweiter Versuch ergänzt den Rest", a.returncode == 0 and "8 of 8 ready" in a.stdout)

for wie in ("pc", "pc,halb"):
    with tempfile.TemporaryDirectory() as o:
        h = bauen(o)
        a = lauf(h, "--language", "en", "--yes", ABRISS=wie)
        ok(f"Verbindung zum Gateway reißt ab ({wie}): neuer Anlauf, alle bereit", a.returncode == 0 and "8 of 8 ready" in a.stdout and not (h / "profiles/pc/halb").exists() and not list((h / "it-dashboard").glob("*.tmp")))
with tempfile.TemporaryDirectory() as o:
    h = bauen(o)
    a = lauf(h, "--language", "en", "--yes", ABRISS="pc,halb,immer,klemmt")
    ok("Bleibt es dabei: Haupt-Agent unverändert", a.returncode == 1 and (h / "SOUL.md").read_text() == "Mein Agent" and (h / "profiles/pc/halb").exists())
    a = lauf(h, "--language", "en", "--yes")
    ok("Neuer Start räumt den halben Agenten weg und macht fertig", a.returncode == 0 and "8 of 8 ready" in a.stdout and not (h / "profiles/pc/halb").exists())

for sprache in ("en", "de"):
    with tempfile.TemporaryDirectory() as o:
        h = bauen(o)
        a = lauf(h, "--language", sprache, "--yes", ALT="1")
        log = (h / "aufrufe.log").read_text()
        ok(f"{sprache}: altes Hermes: Prüfer ohne Dateien, mit Hinweis", a.returncode == 0 and team.T[sprache]["schwach"].splitlines()[0] in a.stdout
           and all(re.search(rf'-p {k} config set agent.disabled_toolsets .*"file"', log) and "read_file" not in (h / f"profiles/{k}/SOUL.md").read_text(encoding="utf-8") for k in ("security", "compliance", "cloud", "network")))
        ok(f"{sprache}: altes Hermes: pc und docs behalten Dateien", not re.search(r"-p (pc|docs|onprem) config set agent", log) and "read_file" in (h / "profiles/docs/SOUL.md").read_text(encoding="utf-8"))

R = team.nur_in(PureWindowsPath(r"C:\Users\Max [1]\AppData\Local\hermes\knowledge"))
zu = lambda p: any(fnmatch.fnmatchcase(p.lower(), m) for m in R)
W = r"C:\Users\Max [1]\AppData\Local\hermes\knowledge"
for p in (W + r"\open-items.md", W.replace("\\", "/") + "/it-department/changes.md", W.upper() + r"\AUFTRAG.MD"):
    ok(f"docs darf: {p}", not zu(p))
for p in (W + r"\x.py", W + r"\..\SOUL.md", W + r"2\a.md", r"C:\Users\Max [1]\AppData\Local\hermes\SOUL.md", "notiz.md", "~/a.md", r"D:\a.md", W + r"\a.md:x.md", "/c/Users/a.md"):
    ok(f"docs darf nicht: {p}", zu(p))
ok("Nur pc und onprem ändern Dateien", all(("write_file" in team.rechte(k)["tools"]) == (k not in ("pc", "onprem", "docs")) for k in team.ORDNUNG[1:]))
ok("Beide Sprachen haben dieselben Rollen", all(json.loads(team.vorlage(s, "roles.json")).keys() == set(team.ORDNUNG) for s in ("en", "de")))
ok("Beide Sprachen haben dieselben Texte", team.T["en"].keys() == team.T["de"].keys())
print(f"\n{gut} gut, {schlecht} schlecht")
sys.exit(bool(schlecht))
