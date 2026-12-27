"""Bringt das Dashboard auf eine neue Version und bei Bedarf zurück. Start über „Update dashboard.cmd“.

Geändert werden nur Dateien, die zum Programm gehören (package-info.json). Einstellungen, Zugang, Berichte und das Team bleiben.
Vorher kommt alles, was ersetzt wird, nach backup/update-…. Startet die neue Version nicht, kommt die alte von selbst zurück.
Aus dem Internet wird nichts geladen: Die ZIP-Datei holt der Nutzer von der Release-Seite.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
HERMES = Path(os.environ.get("DASHBOARD_HERMES", HIER.parent))
ERLAUBT = ("it-dashboard/", "plugins/telegram-decisions/")
DATEN = ("settings.json", "achievements.json", "decisions.json", "jobs.json", "plain-words.json", "costs.json", "history.json")  # Kopie zur Sicherheit, ohne Zugangsdaten
MARKE = r"it-dashboard-(\d+\.\d+\.\d+)( \(\d+\))?\.zip"

T = {
    "en": {
        "titel": "IT-Dashboard: update", "keine": "No newer ZIP file found. Download \"it-dashboard-….zip\" from the release page.\nIt is looked for in Downloads and in the folder {}.\nYou can also drag the file onto \"Update dashboard.cmd\".",
        "kaputt": "This file is not a valid dashboard package: {}\nNothing was changed. Download it again from the release page.", "von": "{} -> {}", "aelter": "This version is older than yours. To go back, use --undo.", "gleich": "This version is already installed. Its files will be renewed.",
        "vorher": "Before you update ({}):", "eigene": "You changed these files yourself. They will be replaced, your copies are kept in the backup:", "bleibt": "Your settings, login, reports and team stay as they are. The dashboard restarts, so nobody in the team should be working right now.",
        "frage": "Update now? [y/n] ", "ja": ("y", "yes"), "abbruch": "Nothing was changed.", "gut": "Version {} is running. Press Ctrl + F5 in the browser.", "gut_ohne": "Version {} is installed. Quit the dashboard and start it again.", "plugin": "If you decide in Telegram: restart Hermes too.",
        "zurueckgerollt": "That did not work: {}\nYour previous version {} is back.", "startet": "Starting ...", "kein_start": "the new version did not start",
        "nichts": "There is no backup to go back to.", "zurueck": "Go back from {} to {}? [y/n] ", "daten": "Your settings from before the update are also in: {}", "sicherung": "Backup: {}", "schlimm": "The old files could not be put back completely. They are here: {}",
    },
    "de": {
        "titel": "IT-Dashboard: aktualisieren", "keine": "Keine neuere ZIP-Datei gefunden. Lade „it-dashboard-….zip“ von der Release-Seite herunter.\nGesucht wird in Downloads und im Ordner {}.\nDu kannst die Datei auch auf „Update dashboard.cmd“ ziehen.",
        "kaputt": "Diese Datei ist kein gültiges Paket: {}\nEs wurde nichts geändert. Lade sie noch einmal von der Release-Seite herunter.", "von": "{} -> {}", "aelter": "Diese Version ist älter als deine. Zurück geht es mit --undo.", "gleich": "Diese Version ist schon installiert. Ihre Dateien werden erneuert.",
        "vorher": "Vor dem Update ({}):", "eigene": "Diese Dateien hast du selbst geändert. Sie werden ersetzt, deine Fassung liegt danach in der Sicherung:", "bleibt": "Einstellungen, Zugang, Berichte und Team bleiben, wie sie sind. Das Dashboard startet neu, deshalb sollte im Team gerade niemand arbeiten.",
        "frage": "Jetzt aktualisieren? [j/n] ", "ja": ("j", "ja", "y", "yes"), "abbruch": "Es wurde nichts geändert.", "gut": "Version {} läuft. Drück im Browser Strg + F5.", "gut_ohne": "Version {} ist installiert. Beende das Dashboard und starte es neu.", "plugin": "Falls du in Telegram entscheidest: Starte auch Hermes neu.",
        "zurueckgerollt": "Das hat nicht geklappt: {}\nDeine bisherige Version {} ist wieder da.", "startet": "Starte ...", "kein_start": "die neue Version ist nicht gestartet",
        "nichts": "Es gibt keine Sicherung, zu der es zurückgeht.", "zurueck": "Von {} zurück auf {}? [j/n] ", "daten": "Deine Einstellungen von vor dem Update liegen auch hier: {}", "sicherung": "Sicherung: {}", "schlimm": "Die alten Dateien ließen sich nicht vollständig zurückholen. Sie liegen hier: {}",
    },
}


class Fehler(Exception):
    pass


def json_lesen(datei, sonst):
    try:
        return json.loads(datei.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return sonst


def summe(datei):
    try:
        return hashlib.sha256(datei.read_bytes()).hexdigest()
    except OSError:
        return None


def zahl(version):
    return tuple(int(x) for x in re.findall(r"\d+", version)[:3])


def installiert():
    m = re.search(r'^VERSION = "([^"]+)"', (HIER / "dashboard.py").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "0"


def ort(name):
    """Pfad aus dem Paket -> Datei. „dashboard“ ist der Ordner, in dem dieses Programm liegt, wie er auch heißt."""
    return HIER / name[len("it-dashboard/"):] if name.startswith("it-dashboard/") else HERMES / name


def finden():
    gefunden = {}
    for ordner in (Path.home() / "Downloads", HERMES, HIER):
        try:
            for f in ordner.iterdir():
                if m := re.fullmatch(MARKE, f.name):
                    gefunden.setdefault(zahl(m.group(1)), f)
        except OSError:
            pass
    beste = max(gefunden, default=None)
    return gefunden[beste] if beste and beste > zahl(installiert()) else None


def paket_lesen(datei):
    """Prüft alles, bevor etwas angefasst wird, und liefert (paket, {Name: Inhalt})."""
    try:
        with zipfile.ZipFile(datei) as z:
            if sum(i.file_size for i in z.infolist()) > 200_000_000:
                raise Fehler("size")
            inhalt = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    except (OSError, zipfile.BadZipFile, RuntimeError, EOFError) as f:
        raise Fehler(f"ZIP ({f})") from f
    try:
        paket = json.loads(inhalt.pop("it-dashboard/package-info.json"))
    except (KeyError, ValueError) as f:
        raise Fehler("package-info.json") from f
    return paket, pruefen(paket, inhalt)


def pruefen(paket, inhalt):
    """Jede Datei gegen ihre Prüfsumme. Liefert die Dateien, die ins Ziel gehören."""
    try:
        namen, version = paket["dateien"], paket["version"]
    except (KeyError, ValueError, TypeError) as f:
        raise Fehler("package-info.json") from f
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version) or set(namen) != set(inhalt):
        raise Fehler("package-info.json")
    for name, daten in inhalt.items():
        if name != "Install.cmd" and not name.startswith(ERLAUBT) or "\\" in name or ":" in name or any(t in ("", ".", "..") for t in name.split("/")):
            raise Fehler(name)
        if hashlib.sha256(daten).hexdigest() != namen[name]:
            raise Fehler(name)
        if name.endswith(".py"):
            try:
                compile(daten, name, "exec")
            except (SyntaxError, ValueError) as f:
                raise Fehler(name) from f
    if "it-dashboard/dashboard.py" not in inhalt:
        raise Fehler("dashboard.py")
    return {n: d for n, d in inhalt.items() if n != "Install.cmd"}  # die liegt nur in der ZIP-Datei


def ersetzen(ziel, daten):
    ziel.parent.mkdir(parents=True, exist_ok=True)
    neben = ziel.with_name(ziel.name + ".neu")
    neben.write_bytes(daten)
    for versuch in range(10):  # ein Virenscanner hält eine Datei gern kurz fest
        try:
            return os.replace(neben, ziel)
        except PermissionError:
            if versuch == 9:
                raise
            time.sleep(.5)


def einspielen(paket, inhalt, alt):
    """Sichert, was sich ändert, und tauscht es aus. Liefert die Sicherung."""
    plugin_da = (HERMES / "plugins/telegram-decisions").is_dir()
    neu = {n: d for n, d in inhalt.items() if n.startswith("it-dashboard/") or plugin_da}
    neu["it-dashboard/package-info.json"] = json.dumps(paket, indent=1).encode("utf-8")
    bisher = json_lesen(HIER / "package-info.json", {}).get("dateien", {})
    weg = [n for n in bisher if n not in neu and n.startswith(ERLAUBT) and ".." not in n and ort(n).is_file() and (plugin_da or n.startswith("it-dashboard/"))]
    ablage = HIER / "backup" / f"update-{time.strftime('%Y%m%d-%H%M%S')}-{alt}"
    merkzettel = {"alt": alt, "neu": paket["version"], "ersetzt": [], "dazu": []}
    for n in [*neu, *weg]:
        if ort(n).is_file():
            (ablage / "programm" / n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ort(n), ablage / "programm" / n)
            merkzettel["ersetzt"].append(n)
        else:
            merkzettel["dazu"].append(n)
    (ablage / "data").mkdir(parents=True, exist_ok=True)
    for d in DATEN:
        if (HIER / d).is_file():
            shutil.copy2(HIER / d, ablage / "data" / d)
    (ablage / "sicherung.json").write_text(json.dumps(merkzettel, indent=1), encoding="utf-8")
    try:
        for n, d in neu.items():
            ersetzen(ort(n), d)
        for n in weg:
            ort(n).unlink()
    except OSError:
        zurueckholen(ablage)
        raise
    return ablage


def zurueckholen(ablage):
    z = json_lesen(ablage / "sicherung.json", None)
    if not z:
        raise Fehler("sicherung.json")
    for n in z["ersetzt"]:
        ersetzen(ort(n), (ablage / "programm" / n).read_bytes())
    for n in z["dazu"]:
        ort(n).unlink(missing_ok=True)
    return z


def laeuft():
    port = json_lesen(HIER / "settings.json", {}).get("port", 8790)
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{int(port)}/api/version", timeout=4) as r:
            return json.loads(r.read()).get("version")
    except (OSError, ValueError, TypeError):
        return None


def starten(version, frist=60):
    """Startet das Dashboard. Ein laufendes löst es selbst ab. Wahr, sobald die gewünschte Version antwortet."""
    subprocess.Popen([sys.executable, "-I", str(HIER / "dashboard.py"), "--unsichtbar"], cwd=str(HIER), stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    ende = time.time() + frist
    while time.time() < ende:
        time.sleep(1)
        if laeuft() == version:
            return True
    return False


def gefragt(text, t, ja):
    if ja:
        return True
    try:
        return input(text).strip().lower() in t["ja"]
    except EOFError:
        return False


def zurueck(t, a):
    ablagen = sorted((HIER / "backup").glob("update-*"))
    z = ablagen and json_lesen(ablagen[-1] / "sicherung.json", None)
    if not z:
        print(t["nichts"])
        return 1
    if not gefragt(t["zurueck"].format(installiert(), z["alt"]), t, a.yes):
        print(t["abbruch"])
        return 1
    zurueckholen(ablagen[-1])
    ablage = ablagen[-1].rename(ablagen[-1].with_name("zurueckgeholt-" + ablagen[-1].name))
    lief = a.no_start or not print(t["startet"]) and starten(z["alt"])
    print(t["gut_ohne" if a.no_start or not lief else "gut"].format(z["alt"]))
    print(t["daten"].format(ablage / "data"))
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("zip", nargs="?", help="it-dashboard-x.y.z.zip")
    p.add_argument("--yes", action="store_true", help="do not ask")
    p.add_argument("--undo", action="store_true", help="go back to the previous version")
    p.add_argument("--no-start", action="store_true", help="do not start the dashboard afterwards")
    a = p.parse_args()
    sys.stdout.reconfigure(errors="replace")
    t = T.get(json_lesen(HIER / "settings.json", {}).get("sprache"), T["en"])
    print(f"\n{t['titel']}\n")
    if a.undo:
        return zurueck(t, a)
    datei = Path(a.zip) if a.zip else finden()
    if not datei:
        print(t["keine"].format(HERMES))
        return 1
    try:
        paket, inhalt = paket_lesen(datei)
    except Fehler as f:
        print(t["kaputt"].format(f))
        return 1
    alt, neu = installiert(), paket["version"]
    print(datei, t["von"].format(alt, neu), sep="\n")
    if zahl(neu) < zahl(alt):
        print(t["aelter"])
        return 1
    if neu == alt:  # läuft sie schon, gäbe es nichts abzulösen
        print(t["gleich"])
        a.no_start = True
    for v, text in sorted((paket.get("hinweise") or {}).items(), key=lambda x: zahl(x[0])):
        if zahl(alt) < zahl(v) <= zahl(neu):
            print("\n" + t["vorher"].format(v), text, sep="\n")
    eigene = [n for n, s in json_lesen(HIER / "package-info.json", {}).get("dateien", {}).items() if n.startswith("it-dashboard/") and summe(ort(n)) not in (s, None)]
    if eigene:
        print("\n" + t["eigene"], *(f"  {n}" for n in eigene), sep="\n")
    print("\n" + t["bleibt"])
    if not gefragt("\n" + t["frage"], t, a.yes):
        print(t["abbruch"])
        return 1
    try:
        ablage = einspielen(paket, inhalt, alt)
    except OSError as f:
        print(t["zurueckgerollt"].format(f, alt))
        return 1
    if (HERMES / "plugins/telegram-decisions").is_dir():
        print(t["plugin"])
    if a.no_start:
        print(t["gut_ohne"].format(neu), t["sicherung"].format(ablage), sep="\n")
        return 0
    print(t["startet"])
    if starten(neu):
        print(t["gut"].format(neu), t["sicherung"].format(ablage), sep="\n")
        return 0
    try:
        zurueckholen(ablage)
    except (OSError, Fehler):
        print(t["schlimm"].format(ablage))
        return 2
    ablage.rename(ablage.with_name("fehlgeschlagen-" + ablage.name))
    starten(alt, 30)
    print(t["zurueckgerollt"].format(t["kein_start"], alt))
    return 1


if __name__ == "__main__":
    sys.exit(main())
