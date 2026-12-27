"""Baut die ZIP-Datei für ein Release: python3 tools/release.py  ->  release/it-dashboard-<Version>.zip

Man öffnet sie und startet Install.cmd, das übernimmt den Rest (dashboard/install.py). Hinein kommt nur, was in Git steht. package-info.json nennt Version und Prüfsummen,
damit update.py weiß, welche Dateien zum Programm gehören.
"""
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def hinweise(changelog):
    """Je Version der Abschnitt „Before you update“, falls es einen gibt."""
    aus = {}
    for m in re.finditer(r"^## \[(\d+\.\d+\.\d+)\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog, re.M | re.S):
        if h := re.search(r"^### Before you update[^\n]*\n(.*?)(?=^### |\Z)", m.group(2), re.M | re.S):
            aus[m.group(1)] = h.group(1).strip()
    return aus


def bauen(ziel=None, version=None):
    git = subprocess.run(["git", "ls-files", "-z", "dashboard", "plugins"], cwd=REPO, capture_output=True, check=True).stdout.decode().split("\0")
    dateien = {}
    for p in filter(None, git):
        if p.startswith("dashboard/source/") or not (REPO / p).exists():
            continue
        dateien[re.sub(r"^dashboard/", "it-dashboard/", p)] = (REPO / p).read_bytes()
    dateien["Install.cmd"] = (REPO / "Install.cmd").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")  # Batch braucht Windows-Zeilenenden
    dateien["it-dashboard/LICENSE"] = (REPO / "LICENSE").read_bytes()
    programm = dateien["it-dashboard/dashboard.py"].decode("utf-8")
    if version:  # nur für Tests
        programm = re.sub(r'^VERSION = "[^"]+"', f'VERSION = "{version}"', programm, flags=re.M)
        dateien["it-dashboard/dashboard.py"] = programm.encode("utf-8")
    version = re.search(r'^VERSION = "([^"]+)"', programm, re.M).group(1)
    paket = {"version": version, "hinweise": hinweise((REPO / "CHANGELOG.md").read_text(encoding="utf-8")), "dateien": {p: hashlib.sha256(d).hexdigest() for p, d in sorted(dateien.items())}}
    ziel = Path(ziel or REPO / "release") / f"it-dashboard-{version}.zip"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        for p, d in sorted(dateien.items()):
            z.writestr(p, d)
        z.writestr("it-dashboard/package-info.json", json.dumps(paket, indent=1))
    return ziel


if __name__ == "__main__":
    print(bauen())
