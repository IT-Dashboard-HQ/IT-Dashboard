"""Richtet das Dashboard ein oder erneuert es. Start über „Install.cmd“ in der ZIP-Datei, siehe install.ps1.

Fragt nur, was der Nutzer entscheiden muss: Sprache, ob es losgehen soll und, falls nötig, der KI-Anbieter.
Alles andere läuft von selbst: Dateien prüfen und kopieren, Hermes-Dienst, Team, Start, Verknüpfung.
Lässt sich beliebig oft starten. Was schon da ist, bleibt.
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

QUELLE = Path(__file__).resolve().parent
sys.path.insert(0, str(QUELLE))
import stage as buehne  # noqa: E402
import team  # noqa: E402
import update  # noqa: E402

HERMES = Path(os.environ.get("DASHBOARD_HERMES") or os.environ.get("HERMES_HOME") or Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "hermes")
ZIEL = HERMES / "it-dashboard"
OHNE_FENSTER = getattr(subprocess, "CREATE_NO_WINDOW", 0)

T = {
    "en": {
        "titel": "IT-Dashboard {}: setup", "neu": "This is what will happen:", "schritte": ["Copy the dashboard into the Hermes folder", "Create the team of eight agents", "Start the Hermes service, also at every Windows login", "Start the dashboard and open it in the browser"],
        "erneuern": "The dashboard is already here ({}). It will be updated to {}.\nSettings, login, reports and team stay. Nobody in the team should be working right now.",
        "leiter": "Your main Hermes agent becomes the head of IT. It then works without terminal, files and browser,\nbecause the team does that. Its files are backed up first.", "kosten": "One very short test message is sent to your AI provider.",
        "frage": "Start now? [Y/n] ", "abbruch": "Nothing was changed.", "aelter": "A newer version ({}) is already installed. Nothing was changed.", "kaputt": "The download is damaged: {}\nNothing was changed. Please download it again.",
        "jetzt": {"ki": "Asking the AI provider", "dateien": "Copying the dashboard", "team": "The team moves in", "dienst": "Starting the Hermes service", "start": "Starting the dashboard", "symbol": "Shortcut on the desktop"},
        "ki": "AI provider answers", "ki_fehlt": "The team cannot work without an AI provider.\nHermes asks for it next: pick a provider, sign in, pick a model. For everything else press Enter.\nNo account yet? Answer n, nothing was changed.", "ki_frage": "Connect one now? [Y/n] ", "ki_nein": "No AI provider yet, so setup ends here. Nothing was changed.\nOnce you have an account, run Install again. It asks you again then.", "ki_meldung": "Message from Hermes: {}",
        "dateien": "Dashboard copied", "dienst": "Hermes service running", "team": "Team of eight ready", "start": "Dashboard running", "symbol": "Shortcut “IT-Dashboard” on the desktop",
        "schief": "That did not work: {}\nRun Install again. It continues where it stopped.", "dienst_nein": "the Hermes service does not start", "team_nein": "the team is not complete", "start_nein": "the dashboard does not answer",
        "zurueck": "The new version did not start. Your previous version {} is running again.",
        "weiter": "\nWhat comes next:\n1. Create your login in the browser.\n2. Leo, the head of IT, gets to know you and asks what the team should look after.\n3. Later you open the dashboard with the shortcut on your desktop.",
        "fertig": "Done. The dashboard is open in your browser: http://localhost:{}", "danach": "First you create your login there. Then {} would like to get to know you.", "firewall": "\n  Windows may now ask about the firewall and “Python”. That is the dashboard, so that your phone can reach it later.\n  Allow private networks only. If you cancel, everything still works on this computer.\n",
    },
    "de": {
        "titel": "IT-Dashboard {}: Einrichtung", "neu": "Das passiert jetzt:", "schritte": ["Dashboard in den Hermes-Ordner kopieren", "Team aus acht Agenten anlegen", "Hermes-Dienst starten, auch bei jeder Windows-Anmeldung", "Dashboard starten und im Browser öffnen"],
        "erneuern": "Das Dashboard ist schon da ({}). Es wird auf {} erneuert.\nEinstellungen, Zugang, Berichte und Team bleiben. Im Team sollte gerade niemand arbeiten.",
        "leiter": "Dein Haupt-Agent in Hermes wird IT-Leiter. Er arbeitet dann ohne Terminal, Dateien und Browser,\ndenn das übernimmt das Team. Seine Dateien werden vorher gesichert.", "kosten": "Dabei geht eine sehr kurze Testnachricht an deinen KI-Anbieter.",
        "frage": "Loslegen? [J/n] ", "abbruch": "Es wurde nichts geändert.", "aelter": "Es ist schon eine neuere Version da ({}). Es wurde nichts geändert.", "kaputt": "Der Download ist beschädigt: {}\nEs wurde nichts geändert. Bitte lade ihn noch einmal herunter.",
        "jetzt": {"ki": "KI-Anbieter fragen", "dateien": "Dashboard kopieren", "team": "Das Team zieht ein", "dienst": "Hermes-Dienst starten", "start": "Dashboard starten", "symbol": "Verknüpfung auf dem Desktop"},
        "ki": "KI-Anbieter antwortet", "ki_fehlt": "Ohne KI-Anbieter kann das Team nicht arbeiten.\nHermes fragt gleich danach: Anbieter wählen, anmelden, Modell wählen. Sonst einfach Enter. Die Fragen sind englisch.\nNoch kein Konto? Antworte n, geändert ist nichts.", "ki_frage": "Jetzt verbinden? [J/n] ", "ki_nein": "Noch kein KI-Anbieter, darum endet die Einrichtung hier. Es wurde nichts geändert.\nSobald du ein Konto hast, starte Install noch einmal. Dann wirst du wieder gefragt.", "ki_meldung": "Meldung von Hermes: {}",
        "dateien": "Dashboard kopiert", "dienst": "Hermes-Dienst läuft", "team": "Team aus acht Agenten bereit", "start": "Dashboard läuft", "symbol": "Verknüpfung „IT-Dashboard“ auf dem Desktop",
        "schief": "Das hat nicht geklappt: {}\nStarte Install noch einmal. Es macht da weiter, wo es stehen blieb.", "dienst_nein": "der Hermes-Dienst startet nicht", "team_nein": "das Team ist nicht vollständig", "start_nein": "das Dashboard antwortet nicht",
        "zurueck": "Die neue Version ist nicht gestartet. Deine bisherige {} läuft wieder.",
        "weiter": "\nSo geht es weiter:\n1. Leg im Browser deinen Zugang an.\n2. Leo, der IT-Leiter, lernt dich kennen und fragt, worum sich das Team kümmern soll.\n3. Später öffnest du das Dashboard über die Verknüpfung auf dem Desktop.",
        "fertig": "Fertig. Das Dashboard ist im Browser offen: http://localhost:{}", "danach": "Leg dort zuerst deinen Zugang an. Danach möchte {} dich kennenlernen.", "firewall": "\n  Vielleicht fragt Windows jetzt nach der Firewall und „Python“. Das ist das Dashboard, damit es später auch dein Handy erreicht.\n  Erlaub nur private Netzwerke. Lehnst du ab, geht an diesem Computer trotzdem alles.\n",
    },
}
NEIN = ("n", "no", "nein")


class Schief(Exception):
    pass


def ja(text):
    """Enter heißt Ja. Ohne Tastatur heißt es Nein."""
    try:
        return input(text).strip().lower() not in NEIN
    except EOFError:
        return False


def hermes(*argumente, frist=180):
    """(Ergebniscode, Ausgabe). Über eine Datei: Der Dienst erbt sonst die Leitung, und das Warten endet nie."""
    with tempfile.TemporaryFile() as aus:
        try:
            code = subprocess.run([team.programm(), *argumente], stdin=subprocess.DEVNULL, stdout=aus, stderr=subprocess.STDOUT, timeout=frist, cwd=str(Path.home()),
                                  env={**os.environ, "HERMES_HOME": str(HERMES), "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"}, creationflags=OHNE_FENSTER).returncode
        except (OSError, subprocess.SubprocessError) as f:
            return -1, str(f)
        aus.seek(0)
        return code, aus.read().decode("utf-8", "replace")


def paket():
    """Liest die mitgelieferten Dateien und prüft jede gegen ihre Prüfsumme, bevor etwas angefasst wird."""
    try:
        p = json.loads((QUELLE / "package-info.json").read_text(encoding="utf-8"))
        inhalt = {n: (QUELLE.parent / n).read_bytes() for n in p["dateien"]}
    except (OSError, ValueError, KeyError, TypeError) as f:
        raise update.Fehler(str(f)) from f
    return p, update.pruefen(p, inhalt)


def kopieren(p, inhalt, alt):
    update.HIER, update.HERMES = ZIEL, HERMES
    if alt:
        return update.einspielen(p, inhalt, alt)
    for n, d in inhalt.items():
        update.ersetzen(HERMES / n, d)
    update.ersetzen(ZIEL / "package-info.json", json.dumps(p, indent=1).encode("utf-8"))


def sprache_merken(sprache):
    datei = ZIEL / "settings.json"
    werte = update.json_lesen(datei, {})
    if werte.get("sprache") != sprache:
        update.ersetzen(datei, json.dumps({**werte, "sprache": sprache}, ensure_ascii=False, indent=1).encode("utf-8"))


def internet(frist=0):
    """Gleich nach dem Einschalten ist das Netz oft noch nicht da. Wartet höchstens frist Sekunden."""
    ende = time.time() + frist
    while True:
        try:
            socket.create_connection(("1.1.1.1", 443), 3).close()
            return True
        except OSError:
            if time.time() >= ende:
                return False
            time.sleep(2)


def ki_antwortet():
    """Eine kurze Frage an den Haupt-Agenten. Der Test-Chat wird danach gelöscht."""
    code, aus = hermes("-p", "default", "chat", "-Q", "--format", "stream-json", "-q", "Installation test. Reply with the single word OK.", frist=240)
    if m := re.search(r"session_id: (\S+)", aus):
        hermes("-p", "default", "sessions", "delete", m[1], "--yes", frist=60)
    meldung = ""
    for z in aus.splitlines():
        try:
            e = json.loads(z)
        except ValueError:
            meldung = z.strip() or meldung if not z.startswith("session_id:") else meldung
            continue
        if isinstance(e, dict) and e.get("type") == "result":
            if not e.get("exit_code") and str(e.get("text") or "").strip():
                return None
            meldung = str(e.get("error") or e.get("text") or meldung)
    return (meldung or f"Hermes: {code}")[:300]


def dienst_laeuft():
    return "Gateway process running" in hermes("gateway", "status", frist=60)[1]


def dienst(neu_starten):
    status = hermes("gateway", "status", frist=60)[1]
    if "service not installed" in status:
        hermes("gateway", "install", "--start-now", "--start-on-login")
    elif "Gateway process running" not in status:
        hermes("gateway", "start")
    if neu_starten:
        hermes("gateway", "restart")
    for _ in range(20):
        if dienst_laeuft():
            return
        time.sleep(3)
    raise Schief("dienst_nein")


def dashboard(version):
    programm = Path(sys.executable)
    leise = programm.with_name("pythonw.exe")
    subprocess.Popen([str(leise if leise.exists() else programm), "-I", str(ZIEL / "dashboard.py"), "--unsichtbar", "--neu", "--browser"], cwd=str(ZIEL), stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=OHNE_FENSTER)
    time.sleep(3)  # ein laufendes Dashboard räumt erst seinen Platz
    for _ in range(45):
        if update.laeuft() == version:
            return
        time.sleep(2)
    raise Schief("start_nein")


def verknuepfung():
    """Auf dem Desktop und im Startmenü. Klappt es nicht, ist das kein Fehler."""
    if sys.platform != "win32":
        return False
    leise = Path(sys.executable).with_name("pythonw.exe")
    q = lambda s: "'" + str(s).replace("'", "''") + "'"  # noqa: E731
    befehl = (f"$s=New-Object -ComObject WScript.Shell;foreach($o in 'Desktop','Programs'){{$l=$s.CreateShortcut((Join-Path ([Environment]::GetFolderPath($o)) 'IT-Dashboard.lnk'));"
              f"$l.TargetPath={q(leise if leise.exists() else sys.executable)};$l.Arguments={q('-I dashboard.py --unsichtbar --browser')};$l.WorkingDirectory={q(ZIEL)};$l.IconLocation='shell32.dll,15';$l.Save()}}")
    try:
        return subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", befehl], capture_output=True, timeout=60, creationflags=OHNE_FENSTER).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def sprache_waehlen(b=None):
    da = update.json_lesen(ZIEL / "settings.json", {}).get("sprache")
    if da in T:
        return da
    vorgabe = "de" if os.environ.get("DASHBOARD_LANGUAGE", "").lower().startswith("de") else "en"
    try:
        zahl = 2 if vorgabe == "de" else 1
        wahl = (b.frage(["Language / Sprache", "", "1   English", "2   Deutsch"], [], f"[{zahl}] ") if b else input(f"Language / Sprache:  1 English   2 Deutsch  [{zahl}] ")).strip().lower()
    except EOFError:
        return vorgabe
    return "de" if wahl in ("2", "de", "deutsch") else "en" if wahl in ("1", "en", "english") else vorgabe


def team_anlegen(sprache, b):
    """Legt das Team an. Mit Bühne meldet team.py jeden Schritt, sonst schreibt es selbst ins Fenster."""
    befehl = [sys.executable, "-I", "-X", "utf8", str(ZIEL / "team.py"), "--language", sprache, "--yes", "--installer"]
    umgebung = {**os.environ, "DASHBOARD_HERMES": str(HERMES)}
    if not b:
        print()
        code = subprocess.run(befehl, env=umgebung).returncode
        print()
        return code, ""
    p = subprocess.Popen(befehl, env={**umgebung, "DASHBOARD_STAGE": "1"}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    rest, gruende = [""], []
    for z in p.stdout:
        if m := re.match(r"@(an|gut|schief) (\w+)", z):
            b.buero(m[2], {"an": 1, "gut": 2, "schief": 0}[m[1]])
            if m[1] == "schief":
                gruende.append(f"{buehne.ROLLE[sprache].get(m[2], m[2])}: {rest[-1][:200]}")
        elif z.strip():
            rest.append(buehne.klartext(z.strip()))
    return p.wait(), "\n".join(gruende) or rest[-1]


def main():
    for strom in (sys.stdout, sys.stderr):
        if hasattr(strom, "reconfigure"):
            strom.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    update.HIER, update.HERMES, team.HERMES, team.HIER, team.WISSEN = ZIEL, HERMES, HERMES, ZIEL, HERMES / "knowledge"
    b = buehne.neu("", "de" if os.environ.get("DASHBOARD_LANGUAGE", "").lower().startswith("de") else "en", [])
    if b:
        b.an()
    sprache = sprache_waehlen(b)
    t = T[sprache]

    def ende(gut, text):
        """Der letzte Satz. Mit Bühne im Rahmen unter dem Haus, sonst als Zeilen."""
        b.schluss(gut, text.strip().split("\n")) if b else print("\n" + text)
        return 0 if gut else 1

    try:
        p, inhalt = paket()
    except update.Fehler as f:
        return ende(False, t["kaputt"].format(f))
    alt = update.installiert() if (ZIEL / "dashboard.py").exists() else None
    if alt and update.zahl(alt) > update.zahl(p["version"]):
        return ende(False, t["aelter"].format(alt))
    teamda = team.fuehrt_schon() and all(team.heim(k).exists() and not team.halb_fertig(k) for k in team.ORDNUNG[1:])
    folge = [k for k in ("ki", "dateien", "team", "dienst", "start", "symbol") if not teamda or k not in ("ki", "team")]
    ankuendigung = t["erneuern"].format(alt, p["version"]).split("\n") if alt else [t["neu"], *(f"{i}. {s}" for i, s in enumerate(t["schritte"], 1))]
    dazu = [t["leiter"].replace("\n", " "), "", t["kosten"]] if not teamda else []

    def los(k):
        if b:
            b.schritt(k, 1)

    def fertig(k):
        b.schritt(k, 2) if b else print(f"  ✓ {t[k]}")

    if b:
        b.einrichten(p["version"], sprache, [(k, t["jetzt"][k], t[k]) for k in folge])
        if teamda:
            b.alle_da()
        weiter = lambda: b.frage(ankuendigung, dazu, t["frage"]).strip().lower() not in NEIN  # noqa: E731
        try:
            weiter = weiter()
        except EOFError:
            weiter = False
    else:
        print("\n" + t["titel"].format(p["version"]) + "\n")
        print(*ankuendigung[:1], *(ankuendigung[1:] if alt else (f"  {z}" for z in ankuendigung[1:])), sep="\n")
        if dazu:
            print("\n" + t["leiter"], t["kosten"], sep="\n")
        weiter = ja("\n" + t["frage"])
    if not weiter:
        return ende(False, t["abbruch"])
    b or print()
    try:
        if not teamda:
            los("ki")
            netz = internet()
            grund = ki_antwortet()
            if grund and not netz and internet(45):
                grund = ki_antwortet()
            while grund:  # auch nach der Hermes-Einrichtung: Wer den Anbieter dort überspringt, wird noch einmal gefragt
                meldung = t["ki_meldung"].format(buehne.klartext(grund))
                b or print(t["ki_fehlt"], meldung, sep="\n")
                if not (b.frage(t["ki_fehlt"].split("\n"), [meldung], t["ki_frage"]).strip().lower() not in NEIN if b else ja(t["ki_frage"])):
                    return ende(None, t["ki_nein"])
                b and b.aus(leeren=True)
                # Nur Anbieter und Modell. Ohne „model“ fragt Hermes auch nach Terminal, Nachrichtendiensten und Werkzeugen, das braucht hier niemand
                subprocess.run([team.programm(), "setup", "model"], env={**os.environ, "HERMES_HOME": str(HERMES)}, cwd=str(Path.home()))
                b.an() if b else print()
                if b:
                    b.beginn = time.time()  # die Zeit bei der Anmeldung zählt nicht mit
                grund = ki_antwortet()
            fertig("ki")
        los("dateien")
        ablage = kopieren(p, inhalt, alt)
        sprache_merken(sprache)
        fertig("dateien")
        if not teamda:
            los("team")
            code, grund = team_anlegen(sprache, b)
            if code:
                raise Schief("team_nein", grund)
            fertig("team")
        los("dienst")
        dienst(neu_starten=not teamda)
        fertig("dienst")
        los("start")
        if not alt:
            b.hinweis([z.strip() for z in t["firewall"].strip().split("\n")]) if b else print(t["firewall"])
        try:
            dashboard(p["version"])
        except Schief:
            if not ablage:
                raise
            update.zurueckholen(ablage)  # die neue Fassung startet nicht: die bisherige kommt zurück
            ablage.rename(ablage.with_name("fehlgeschlagen-" + ablage.name))
            dashboard(alt)
            return ende(False, t["zurueck"].format(alt))
        fertig("start")
        los("symbol")
        symbol = verknuepfung()
        if symbol:
            fertig("symbol")
    except Schief as f:
        return ende(False, t["schief"].format(t[f.args[0]]) + "".join(f"\n{x}" for x in f.args[1:] if x))
    except (OSError, update.Fehler) as f:
        return ende(False, t["schief"].format(f))
    text = t["fertig"].format(update.json_lesen(ZIEL / "settings.json", {}).get("port", 8790))
    if not (ZIEL / "login.json").exists():
        text += "\n" + ("\n".join(t["weiter"].split("\n")[:None if symbol else -1]) if b else t["danach"].format("Leo"))
    return ende(True, text)


if __name__ == "__main__":
    sys.exit(main())
