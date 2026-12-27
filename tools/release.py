"""Baut die ZIP-Datei für ein Release: python3 tools/release.py  ->  release/it-dashboard-<Version>.zip

Man öffnet sie und startet Install.cmd, das übernimmt den Rest (it-dashboard/install.py). Hinein kommt nur, was in Git steht. package-info.json nennt Version und Prüfsummen,
damit update.py weiß, welche Dateien zum Programm gehören. Sie und die Kopie der Lizenz liegen auch im Repo: So lässt sich auch „Code“, „Download ZIP“ installieren.
Nach jeder Änderung am Programm: python3 tools/release.py --info      (tests/test_install.py meldet, wenn es vergessen wurde)
"""
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INFO = "it-dashboard/package-info.json"


def hinweise(changelog):
    """Je Version der Abschnitt „Before you update“, falls es einen gibt."""
    aus, changelog = {}, re.sub(r"<!--.*?-->", "", changelog, flags=re.S)  # ohne die Vorlage
    for m in re.finditer(r"^## \[(\d+\.\d+\.\d+)\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog, re.M | re.S):
        if h := re.search(r"^### Before you update[^\n]*\n(.*?)(?=^### |\Z)", m.group(2), re.M | re.S):
            aus[m.group(1)] = h.group(1).strip()
    return aus


def sammeln(version=None):
    """Alle Dateien des Programms und die Angaben dazu."""
    git = subprocess.run(["git", "ls-files", "-z", "it-dashboard", "plugins"], cwd=REPO, capture_output=True, check=True).stdout.decode().split("\0")
    dateien = {p: (REPO / p).read_bytes() for p in filter(None, git) if not p.startswith("it-dashboard/source/") and p != INFO and (REPO / p).exists()}
    dateien["Install.cmd"] = (REPO / "Install.cmd").read_bytes()
    dateien["it-dashboard/LICENSE"] = (REPO / "LICENSE").read_bytes()
    programm = dateien["it-dashboard/dashboard.py"].decode("utf-8")
    if version:  # nur für Tests
        programm = re.sub(r'^VERSION = "[^"]+"', f'VERSION = "{version}"', programm, flags=re.M)
        dateien["it-dashboard/dashboard.py"] = programm.encode("utf-8")
    version = re.search(r'^VERSION = "([^"]+)"', programm, re.M).group(1)
    return dateien, {"version": version, "hinweise": hinweise((REPO / "CHANGELOG.md").read_text(encoding="utf-8")), "dateien": {p: hashlib.sha256(d).hexdigest() for p, d in sorted(dateien.items())}}


def info():
    """Schreibt package-info.json und die Kopie der Lizenz ins Repo."""
    dateien, paket = sammeln()
    (REPO / "it-dashboard/LICENSE").write_bytes(dateien["it-dashboard/LICENSE"])
    (REPO / INFO).write_bytes(json.dumps(paket, indent=1).encode("utf-8"))


def bauen(ziel=None, version=None):
    dateien, paket = sammeln(version)
    ziel = Path(ziel or REPO / "release") / f"it-dashboard-{paket['version']}.zip"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        for p, d in sorted(dateien.items()):
            z.writestr(p, d)
        z.writestr(INFO, json.dumps(paket, indent=1))
    return ziel


if __name__ == "__main__":
    info()
    if "--info" not in sys.argv:
        print(bauen())
