"""Prüft install.py mit einem nachgestellten Hermes: neu einrichten, Anbieter fehlt, abbrechen, erneuern, kaputter Download.
Aufruf: python3 tests/test_install.py"""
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

FALSCH = '''#!%s
import os, sys, pathlib
h, a = pathlib.Path(os.environ["HERMES_HOME"]), sys.argv[1:]
open(h / "aufrufe.log", "a").write(" ".join(a) + "\\n")
an, ki = h / "dienst-an", h / "ki-da"
if a == ["setup", "model"] and (h / "erst-ueberspringen").exists(): (h / "erst-ueberspringen").unlink()
elif a == ["setup", "model"]: ki.write_text(""); print("setup")
if "chat" in a: print('{"type": "result", "exit_code": 0, "text": "OK"}\\nsession_id: s-1' if ki.exists() else "No provider configured"); sys.exit(0 if ki.exists() else 1)
if a[:2] == ["gateway", "status"]: print("✓ Gateway process running (PID: 1)" if an.exists() else "✗ Gateway service not installed")
if a[:2] == ["gateway", "install"] and not os.environ.get("DIENST_KAPUTT"): an.write_text("")
if a[:2] == ["profile", "create"]:
    (h / "profiles" / a[2]).mkdir(parents=True); (h / "profiles" / a[2] / "SOUL.md").write_text("Vorgabe")
if a[2:4] == ["approvals", "test"]: sys.exit(3)
if a[2:4] == ["config", "get"]: print("600")
'''
gut = schlecht = 0


def ok(was, stimmt, dazu=""):
    global gut, schlecht
    gut, schlecht = gut + bool(stimmt), schlecht + (not stimmt)
    print("ok  " if stimmt else "FEHLT", was, "" if stimmt else dazu)


with tempfile.TemporaryDirectory() as o:
    o = Path(o)
    h, neu = o / "hermes", o / "ausgepackt"
    (h / "b").mkdir(parents=True)
    (h / "b/hermes").write_text(FALSCH % sys.executable, encoding="utf-8")
    (h / "b/hermes").chmod(0o755)
    (h / "config.yaml").write_text("model: x\n")
    zip_ = release.bauen(o, "1.0.0")
    zipfile.ZipFile(zip_).extractall(neu)
    ok("Install.cmd liegt ganz oben und hat Windows-Zeilenenden", b"\r\n" in (neu / "Install.cmd").read_bytes() and b"\r\r" not in (neu / "Install.cmd").read_bytes())
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]

    def lauf(eingabe, **mehr):
        r = subprocess.run([sys.executable, "-B", "-I", str(neu / "it-dashboard/install.py")], capture_output=True, text=True, encoding="utf-8", input=eingabe, timeout=200,
                           env={**os.environ, "PATH": f"{h / 'b'}{os.pathsep}{os.environ['PATH']}", "HOME": str(o), "BROWSER": "true", "DASHBOARD_HERMES": str(h), "HERMES_HOME": str(h), "DASHBOARD_LANGUAGE": "de", **mehr})
        return r.returncode, r.stdout + r.stderr

    c, a = lauf("\nn\n")
    ok("Nein: nichts geändert", c == 1 and "nichts geändert" in a and not (h / "it-dashboard").exists() and not (h / "profiles").exists(), a)
    c, a = lauf("\n\nn\n")
    ok("Kein KI-Anbieter: hört vor dem Kopieren auf und sagt, was fehlt", c == 1 and "No provider configured" in a and not (h / "it-dashboard").exists() and not (h / "profiles").exists(), a)
    ok("Kein KI-Anbieter: sagt vorher, dass es ohne nicht geht", "Ohne KI-Anbieter kann das Team nicht arbeiten" in a and "Dann wirst du wieder gefragt" in a, a)
    (h / "erst-ueberspringen").write_text("")
    c, a = lauf("\n\n\nn\n")
    ok("Anbieter in Hermes übersprungen: fragt noch einmal, statt abzubrechen", c == 1 and a.count("Jetzt verbinden?") == 2 and not (h / "it-dashboard").exists(), a)
    (h / "it-dashboard").mkdir()
    (h / "it-dashboard/settings.json").write_text(json.dumps({"port": port}))
    c, a = lauf("\n\n\n", DIENST_KAPUTT="")
    print(a)
    log = (h / "aufrufe.log").read_text()
    ok("Alles in einem Lauf, nur mit Enter", c == 0 and a.count("✓") == 5 and "8 von 8 bereit" in a and "\x1b[" not in a and "Fertig." in a, a)
    ok("Anbieter wurde verbunden, Testchat gelöscht", "\nsetup model\n" in log and "sessions delete s-1 --yes" in log)
    ok("Dienst eingerichtet und nach dem Anlegen neu gestartet", "gateway install --start-now --start-on-login" in log and log.rfind("gateway restart") > log.rfind("profile create"))
    ok("Dashboard antwortet", json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=5).read())["version"] == "1.0.0")
    ok("Sprache gemerkt, Einstellungen bleiben", json.loads((h / "it-dashboard/settings.json").read_text()) == {"port": port, "sprache": "de"})
    ok("Telegram-Plugin liegt bereit, Install.cmd nicht im Hermes-Ordner", (h / "plugins/telegram-decisions/plugin.yaml").exists() and not (h / "Install.cmd").exists())
    (h / "it-dashboard/dashboard.css").write_text("alt")
    (h / "aufrufe.log").write_text("")
    c, a = lauf("\n")
    log = (h / "aufrufe.log").read_text()
    ok("Zweiter Lauf erneuert, legt nichts neu an und fragt die KI nicht", c == 0 and "profile create" not in log and "chat" not in log and (h / "it-dashboard/dashboard.css").read_text() != "alt" and any((h / "it-dashboard/backup").glob("update-*")), a + log)
    p, prog = json.loads((neu / "it-dashboard/package-info.json").read_text()), neu / "it-dashboard/dashboard.py"
    heil, zettel = prog.read_bytes(), (neu / "it-dashboard/package-info.json").read_text()
    subprocess.run(["pkill", "-f", str(h / "it-dashboard/dashboard.py")])
    prog.write_bytes(heil.replace(b'VERSION = "1.0.0"', b'VERSION = "1.0.9"').replace(b"def main():", b"def main():\n    raise SystemExit(1)\n\n\ndef frueher():"))
    p["version"], p["dateien"]["it-dashboard/dashboard.py"] = "1.0.9", __import__("hashlib").sha256(prog.read_bytes()).hexdigest()
    (neu / "it-dashboard/package-info.json").write_text(json.dumps(p))
    c, a = lauf("\n", TEMPO="1")
    ok("Neue Fassung startet nicht: die alte läuft wieder", c == 1 and "läuft wieder" in a and (h / "it-dashboard/dashboard.py").read_bytes() == heil and b"1.0.0" in urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=5).read(), a)
    prog.write_bytes(heil)
    (neu / "it-dashboard/package-info.json").write_text(zettel)
    (neu / "it-dashboard/dashboard.css").write_text("kaputt")
    vorher = (h / "it-dashboard/dashboard.css").read_bytes()
    c, a = lauf("\n")
    ok("Beschädigter Download wird abgelehnt", c == 1 and "beschädigt" in a and (h / "it-dashboard/dashboard.css").read_bytes() == vorher, a)
    subprocess.run(["pkill", "-f", str(h / "it-dashboard/dashboard.py")])
import re
with tempfile.TemporaryDirectory() as o:  # die Startdatei findet nur, was im ZIP auch so heißt
    namen = zipfile.ZipFile(release.bauen(Path(o), "1.0.0")).namelist()
    ziele = [z.replace("\\", "/") for z in re.findall(r"(?:%~dp0|')([\w-]+[\\/]install\.ps1)", (REPO / "Install.cmd").read_text(encoding="utf-8"))]
    ok("Install.cmd nennt nur Dateien aus dem ZIP", len(ziele) >= 3 and set(ziele) <= set(namen), str(ziele))
dateien, soll = release.sammeln()   # „Code“, „Download ZIP“ muss sich genauso installieren lassen
ist = json.loads((REPO / release.INFO).read_text(encoding="utf-8")) if (REPO / release.INFO).exists() else {}
ok("package-info.json im Repo ist aktuell (sonst: python3 tools/release.py --info)", ist == soll and all((REPO / n).read_bytes() == d for n, d in dateien.items()))
ok("Install.cmd und die anderen .cmd haben Windows-Zeilenenden", all(d.count(b"\n") == d.count(b"\r\n") for n, d in dateien.items() if n.endswith(".cmd")))
print(f"\n{gut} gut, {schlecht} schlecht")
sys.exit(schlecht > 0)
