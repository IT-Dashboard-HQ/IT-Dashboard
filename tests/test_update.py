"""Prüft update.py mit echten Paketen aus tools/release.py: Update, Rückweg, kaputte Pakete, Start und Rückfall.
Aufruf: python3 tests/test_update.py"""
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import release  # noqa: E402

gut = schlecht = 0


def ok(was, stimmt):
    global gut, schlecht
    gut, schlecht = gut + bool(stimmt), schlecht + (not stimmt)
    print("ok  " if stimmt else "FEHLT", was)


def lauf(h, *arg):
    return subprocess.run([sys.executable, "-B", "-I", str(h / "it-dashboard/update.py"), *map(str, arg)], capture_output=True, text=True, encoding="utf-8", input="", timeout=200,
                          env={**os.environ, "HOME": str(h), "USERPROFILE": str(h), "DASHBOARD_HERMES": str(h), "PYTHONIOENCODING": "utf-8"})


def bild(h):
    return {str(p.relative_to(h)): p.read_bytes() for p in h.rglob("*") if p.is_file() and "backup" not in p.parts and "__pycache__" not in p.parts}


def umbauen(zip_alt, ziel, aendern, rechnen=True, samen=release.PROBE):
    """Kopie eines Pakets mit Änderungen. aendern(dict Name -> Bytes)"""
    with zipfile.ZipFile(zip_alt) as z:
        d = {n: z.read(n) for n in z.namelist()}
    p = json.loads(d.pop("it-dashboard/package-info.json"))
    aendern(d)
    if rechnen:
        p["dateien"] = {n: hashlib.sha256(x).hexdigest() for n, x in d.items()}
    with zipfile.ZipFile(ziel, "w") as z:
        for n, x in d.items():
            z.writestr(n, x)
        z.writestr("it-dashboard/package-info.json", json.dumps(p))
    if samen:
        release.sign.siegeln(ziel, samen)
    return ziel


with tempfile.TemporaryDirectory() as o:
    o = Path(o)
    h, pakete = o / "hermes", o / "pakete"
    (h / "Downloads").mkdir(parents=True)
    alt = release.bauen(pakete, "1.0.0")
    neu = release.bauen(pakete, "1.1.0")
    ok("Paket enthält keine persönlichen und keine Quelldateien", not any(x in n for n in zipfile.ZipFile(alt).namelist() for x in ("settings.json", "login.json", "source/", "node_modules", "backup")))
    umbauen(alt, o / "alt.zip", lambda d: d.update({"it-dashboard/frueher.txt": b"x"}))
    zipfile.ZipFile(o / "alt.zip").extractall(h)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    eigene = {"settings.json": json.dumps({"port": port, "sprache": "en", "systeme": []}), "login.json": "geheim", "achievements.json": "{}", "reports/a.pdf": "pdf"}
    for n, x in eigene.items():
        (h / "it-dashboard" / n).parent.mkdir(exist_ok=True)
        (h / "it-dashboard" / n).write_text(x)
    (h / "knowledge").mkdir()
    (h / "knowledge/open-items.md").write_text("meins")
    vorher = bild(h)

    a = lauf(h, "--yes", "--no-start")
    ok("Ohne ZIP-Datei: Hinweis, nichts geändert", a.returncode == 1 and "No newer ZIP" in a.stdout and bild(h) == vorher)
    for was, f, rechnen in (("falsche Prüfsumme", lambda d: d.update({"it-dashboard/dashboard.css": b"boese"}), False), ("Datei außerhalb", lambda d: d.update({"it-dashboard/../SOUL.md": b"x"}), True), ("Datei im Hermes-Ordner", lambda d: d.update({"SOUL.md": b"x"}), True),
                             ("Windows-Pfad", lambda d: d.update({"it-dashboard/..\\..\\x.md": b"x"}), True), ("defektes Programm", lambda d: d.update({"it-dashboard/report.py": b"def ("}), True), ("Programm fehlt", lambda d: d.pop("it-dashboard/dashboard.py"), True)):
        a = lauf(h, umbauen(neu, o / "schlecht.zip", f, rechnen), "--yes", "--no-start")
        ok(f"Abgelehnt: {was}", a.returncode == 1 and "not a valid" in a.stdout and bild(h) == vorher)
    (o / "kein.zip").write_bytes(b"kein zip")
    ok("Abgelehnt: keine ZIP-Datei", lauf(h, o / "kein.zip", "--yes").returncode == 1 and bild(h) == vorher)

    # Die Unterschrift: Prüfsummen allein genügen nicht, die kann jeder neu ausrechnen
    boese = lambda d: d.update({"it-dashboard/report.py": b"print('boese')\n"})  # noqa: E731
    umbauen(neu, o / "tausch.zip", boese, samen=None)
    with zipfile.ZipFile(neu) as z, zipfile.ZipFile(o / "tausch.zip", "a") as y:
        y.comment = z.comment
    for was, f in (("ohne Unterschrift", umbauen(neu, o / "ohne.zip", lambda d: None, samen=None)), ("geändert und mit fremdem Schlüssel unterschrieben", umbauen(neu, o / "fremd.zip", boese, samen=b"x" * 32)),
                   ("geändert, mit der Unterschrift des Originals", o / "tausch.zip")):
        a = lauf(h, f, "--yes", "--no-start")
        ok(f"Abgelehnt: {was}", a.returncode == 1 and "not signed by the project" in a.stdout and bild(h) == vorher)

    os.link(neu, h / "Downloads" / neu.name)
    vorher = bild(h)
    a = lauf(h)
    ok("Ohne Ja passiert nichts", a.returncode == 1 and "1.0.0 -> 1.1.0" in a.stdout and bild(h) == vorher)
    (h / "it-dashboard/dashboard.css").write_text("selbst geändert")
    vorher = bild(h)
    a = lauf(h, "--yes", "--no-start")
    nachher = bild(h)
    ok("Update aus Downloads", a.returncode == 0 and b'VERSION = "1.1.0"' in nachher["it-dashboard/dashboard.py"])
    ok("Selbst geänderte Datei wird genannt", "it-dashboard/dashboard.css" in a.stdout)
    ok("Eigene Dateien bleiben", all(nachher[f"it-dashboard/{n}"] == x.encode() for n, x in eigene.items()) and nachher["knowledge/open-items.md"] == b"meins")
    ok("Alte Programmdatei ist weg", "it-dashboard/frueher.txt" not in nachher)
    ok("Sicherung ohne Zugangsdaten", not list((h / "it-dashboard/backup").rglob("login.json")) and list((h / "it-dashboard/backup").rglob("settings.json")))
    a = lauf(h, "--undo", "--yes", "--no-start")
    ok("Rückweg stellt alles wieder her", a.returncode == 0 and bild(h) == vorher)
    ok("Kein zweites Zurück", lauf(h, "--undo", "--yes", "--no-start").returncode == 1 and bild(h) == vorher)
    lauf(h, "--yes", "--no-start")
    ok("Ältere Version wird abgelehnt", "older" in lauf(h, alt, "--yes", "--no-start").stdout)
    lauf(h, "--undo", "--yes", "--no-start")

    # Eine Version, die nicht startet
    vorher = bild(h)
    a = lauf(h, umbauen(neu, o / "stumm.zip", lambda d: d.update({"it-dashboard/names.py": b"raise SystemExit(1)\n"})), "--yes") if "--kurz" not in sys.argv else None
    if a:
        z = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=5).read())["version"]
        jetzt = bild(h)
        ok("Startet die neue nicht, läuft danach wieder die alte", a.returncode == 1 and "is back" in a.stdout and z == "1.0.0" and all(jetzt[n] == vorher[n] for n in json.loads(vorher["it-dashboard/package-info.json"])["dateien"]))
        subprocess.run(["pkill", "-f", str(h / "it-dashboard/dashboard.py")])
        a = lauf(h, "--yes")
        z = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=5).read())["version"]
        ok("Startet die neue, wird das gemeldet", a.returncode == 0 and "1.1.0 is running" in a.stdout and z == "1.1.0")
        subprocess.run(["pkill", "-f", str(h / "it-dashboard/dashboard.py")])

print(f"\n{gut} gut, {schlecht} schlecht")
sys.exit(bool(schlecht))
