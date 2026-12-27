"""Legt das Team in Hermes an: sieben Fachleute und den IT-Leiter. Start über „Create team.cmd“.

Erst zeigen, dann fragen, dann anlegen. Vorhandene Agenten und Dateien bleiben unberührt. IT-Leiter wird der
Haupt-Agent (default). Seine Dateien werden vorher gesichert, zurück geht es mit --undo.

Hermes selbst wird nur über sein eigenes Programm bedient (profile create, config get/set). Texte: templates/<Sprache>.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

HIER = Path(__file__).resolve().parent
HERMES = Path(os.environ.get("DASHBOARD_HERMES", HIER.parent))
WISSEN = HERMES / "knowledge"
ORDNUNG = ("default", "pc", "onprem", "network", "security", "compliance", "cloud", "docs")
FARBE = {"default": "#ff5d8f", "security": "#ff7a45", "compliance": "#9d83ff", "network": "#3fa9ff", "cloud": "#2fd3dd", "onprem": "#4fdc8c", "docs": "#ffc145", "pc": "#c3e04f"}

# Abgeschaltete Werkzeuge. Niemand plant Aufgaben, startet Unteragenten oder bedient den Bildschirm.
IMMER = ["cronjob", "delegation", "computer_use"]
PRUEFER = [*IMMER, "terminal", "code_execution", "browser", "connections"]
AUS = {
    "default": [*IMMER, "terminal", "file", "code_execution", "browser"], "pc": IMMER, "onprem": IMMER,
    "network": [*IMMER, "code_execution", "browser", "connections"], "security": PRUEFER, "compliance": PRUEFER, "cloud": PRUEFER, "docs": PRUEFER,
}
SCHREIBT = ("pc", "onprem")  # docs nur im Wissensordner, alle anderen gar nicht
GEHEIM = ["login.json", "approval-code.json", "approval-token", "key.pem", "auth.json"]

T = {
    "en": {
        "titel": "IT-Dashboard: create the team", "kein_hermes": "Hermes was not found. Set up Hermes Agent first and unpack the dashboard into its folder.\nExpected here: {}",
        "plan": "This is what will happen:", "neu": "will be created", "da": "already there, stays as it is", "leiter_neu": "your main Hermes agent takes on this role",
        "leiter_da": "already leads a team, stays as it is", "leiter_hinweis": "Your main agent gets new instructions and works without terminal, files and browser from then on.\nThe team does that for it. Its current files are backed up first, and --undo brings them back.",
        "ordner": "Folder for handbook and change log: {}", "nichts": "Everything is already in place.", "frage": "Create it now? [y/n] ", "ja": ("y", "yes"), "abbruch": "Nothing was changed.",
        "laeuft": "Creating {} ... ", "gut": "done", "fehler": "failed", "bereit": "{} of {} ready", "danach": "Next: close Hermes completely and start it again. Then run \"Start dashboard.cmd\".",
        "nicht_gut": "Not everything worked. You can simply run this program again. It only adds what is missing.", "sicherung": "Backup of your main agent: {}",
        "zurueck_kein": "There is no backup, so there is nothing to undo.", "zurueck_frage": "Put the previous files of your main agent back? [y/n] ", "zurueck_gut": "Your main agent is as it was before. Restart Hermes.",
        "zurueck_rest": "The other agents are still there. To delete one with all its chats, run: hermes profile delete <name>", "fehlt": "missing: {}",
        "schwach": "Note: this version of Hermes cannot limit file tools by folder yet. The reviewers therefore work without files,\nand Documentation keeps to its folder by instruction only.",
    },
    "de": {
        "titel": "IT-Dashboard: Team anlegen", "kein_hermes": "Hermes wurde nicht gefunden. Richte zuerst Hermes Agent ein und entpacke das Dashboard in dessen Ordner.\nErwartet hier: {}",
        "plan": "Das passiert:", "neu": "wird angelegt", "da": "gibt es schon, bleibt unverändert", "leiter_neu": "dein Haupt-Agent in Hermes übernimmt diese Rolle",
        "leiter_da": "führt schon ein Team, bleibt unverändert", "leiter_hinweis": "Dein Haupt-Agent bekommt neue Anweisungen und arbeitet dann ohne Terminal, Dateien und Browser.\nDas übernimmt das Team für ihn. Seine bisherigen Dateien werden vorher gesichert, --undo holt sie zurück.",
        "ordner": "Ordner für Handbuch und Änderungsprotokoll: {}", "nichts": "Es ist schon alles da.", "frage": "Jetzt anlegen? [j/n] ", "ja": ("j", "ja", "y", "yes"), "abbruch": "Es wurde nichts geändert.",
        "laeuft": "Lege {} an ... ", "gut": "fertig", "fehler": "fehlgeschlagen", "bereit": "{} von {} bereit", "danach": "Weiter: Beende Hermes ganz und starte es neu. Danach „Start dashboard.cmd“ ausführen.",
        "nicht_gut": "Es hat nicht alles geklappt. Du kannst das Programm einfach noch einmal starten. Es ergänzt nur, was fehlt.", "sicherung": "Sicherung deines Haupt-Agenten: {}",
        "zurueck_kein": "Es gibt keine Sicherung, also auch nichts zurückzuholen.", "zurueck_frage": "Die bisherigen Dateien deines Haupt-Agenten zurückholen? [j/n] ", "zurueck_gut": "Dein Haupt-Agent ist wieder wie vorher. Starte Hermes neu.",
        "zurueck_rest": "Die anderen Agenten sind noch da. Einen davon mit allen Chats löschen: hermes profile delete <Name>", "fehlt": "fehlt: {}",
        "schwach": "Hinweis: Diese Hermes-Version kann Dateiwerkzeuge noch nicht auf Ordner begrenzen. Die Prüfer arbeiten deshalb ohne Dateien,\nund die Dokumentation hält sich nur per Anweisung an ihren Ordner.",
    },
}


# Ohne Dateiwerkzeuge fragt man die Dokumentation
OHNE_DATEIEN = {
    "en": ("Read it with `read_file` before your first job.", "You have no file tools. If you need something from it, say so in your answer, and the Head of IT gets it from `docs`."),
    "de": ("Lies es mit `read_file`, bevor du den ersten Auftrag beginnst.", "Du hast keine Dateiwerkzeuge. Brauchst du etwas daraus, sag es in deiner Antwort, dann holt es der IT-Leiter bei `docs`."),
}


class Fehler(Exception):
    pass


def heim(kennung):
    return HERMES if kennung == "default" else HERMES / "profiles" / kennung


def lesen(datei):
    try:
        return datei.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return ""


def schreiben(datei, text):
    datei.parent.mkdir(parents=True, exist_ok=True)
    neben = datei.with_name(datei.name + ".neu")
    neben.write_text(text, encoding="utf-8", newline="\n")
    os.replace(neben, datei)


def programm():
    for name in ("hermes.exe", "hermes.cmd"):
        if (HERMES / "bin" / name).exists():
            return str(HERMES / "bin" / name)
    return shutil.which("hermes")


def hermes(*argumente, frist=300):
    lauf = subprocess.run([programm(), *argumente], stdin=subprocess.DEVNULL, capture_output=True, timeout=frist, cwd=str(Path.home()),
                          env={**os.environ, "HERMES_HOME": str(HERMES), "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    aus = lauf.stdout.decode("utf-8", "replace")
    if lauf.returncode:
        raise Fehler(((lauf.stderr.decode("utf-8", "replace").strip() or aus.strip()).splitlines() or [f"Hermes: {lauf.returncode}"])[-1][:300])
    return aus


# ---------------------------------------------------------------- Rechte

def nur_in(ordner):
    """Regeln, die Schreiben außerhalb eines Ordners sperren. Hermes kennt kein „nur dort“, und die strengste Regel gewinnt.
    Deshalb wird jede Abweichung vom erlaubten Anfang einzeln gesperrt, Zeichen für Zeichen."""
    def zeichen(c):
        return "[/\\]" if c == "/" else f"[{c}]" if c in "*?[" else c
    anfang, regeln, bisher = ordner.as_posix().rstrip("/").lower() + "/", [], ""
    for c in anfang:
        regeln.append(bisher + ("[!/\\]*" if c == "/" else f"[!{c}]*"))
        bisher += zeichen(c)
    return [*regeln, "*..*", bisher + "*:*", "*[!d]", "*[!m]d", "*[!.]md"]


def rechte(kennung):
    """approvals für config.yaml. Was das Dashboard geheim hält, liest kein Agent."""
    werkzeuge = {f"read_file(path=*{g}*)": "deny" for g in GEHEIM}
    if kennung == "docs":
        for w in ("write_file", "patch"):
            werkzeuge.update({f"{w}(path={m})": "deny" for m in nur_in(WISSEN)})
        werkzeuge["patch(patch=?*)"] = "deny"  # diese Form nennt ihre Dateien im Text statt in path
    elif kennung not in SCHREIBT:
        werkzeuge.update(write_file="deny", patch="deny")
    return {"mode": "manual", "timeout": 1800, "deny": [f"*{g}*" for g in GEHEIM], "tools": werkzeuge}


def haelt(kennung):
    """Setzt dieses Hermes Regeln je Werkzeug (approvals.tools) wirklich durch? Ältere Versionen übergehen sie ohne Meldung.
    Hermes prüft hier nur, es wird nichts geschrieben."""
    try:
        aus = subprocess.run([programm(), "-p", kennung, "approvals", "test", "--tool", "write_file", "--args", json.dumps({"path": "/probe/ausserhalb.txt"})], stdin=subprocess.DEVNULL,
                             capture_output=True, timeout=120, cwd=str(Path.home()), env={**os.environ, "HERMES_HOME": str(HERMES), "NO_COLOR": "1"}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.SubprocessError):
        return False
    return aus.returncode == 3  # 0 erlaubt, 2 fragt nach, 3 gesperrt


def yaml(wert, tiefe=0):
    """Nur was hier gebraucht wird: Texte, Zahlen, Listen und Tabellen. Texte in JSON-Schreibweise sind gültiges YAML."""
    ein = "  " * tiefe
    if isinstance(wert, dict):
        return "".join(f"{ein}{k if re.fullmatch(r'[a-z_]+', k) else json.dumps(k, ensure_ascii=False)}:" + (f"\n{yaml(v, tiefe + 1)}" if isinstance(v, (dict, list)) else f" {json.dumps(v, ensure_ascii=False)}\n") for k, v in wert.items())
    return "".join(f"{ein}- {json.dumps(v, ensure_ascii=False)}\n" for v in wert)


# Hermes stoppt Agenten, die sich gegenseitig schreiben, nach vier Nachrichten. Ein Vorhaben braucht mehr: Nummer, Plan, zwei Prüfungen, Umsetzung, Abnahme.
# Die Bremse bleibt an, nur mit Platz für einen ganzen Ablauf.
KETTE = {"bot_loop_guard": {"max_hops": 30, "max_events": 40}}


def kette(kennung):
    for k, v in KETTE["bot_loop_guard"].items():
        hermes("-p", kennung, "config", "set", f"gateway.bot_loop_guard.{k}", str(v))


def einstellen(kennung):
    """Ein frisches Profil hat diese Blöcke noch nicht, dann genügt Anhängen. Sonst geht es über Hermes."""
    datei, werte = heim(kennung) / "config.yaml", {"agent": {"disabled_toolsets": AUS[kennung], "gateway_timeout": 3600}, "approvals": rechte(kennung), "gateway": KETTE}
    text = lesen(datei)
    for name, w in werte.items():
        if not re.search(rf"^{name}\s*:", text, re.M):
            text = text.rstrip("\n") + ("\n" if text.strip() else "") + yaml({name: w})
            schreiben(datei, text)
        elif name == "agent":
            hermes("-p", kennung, "config", "set", "agent.disabled_toolsets", json.dumps(w["disabled_toolsets"]))
        elif name == "gateway":
            kette(kennung)
        else:
            hermes("-p", kennung, "config", "set", "approvals", json.dumps(w))
        text = lesen(datei)


# ---------------------------------------------------------------- Texte

def vorlage(sprache, name, ordner=None):
    return ((ordner or HIER / "templates") / sprache / name).read_text(encoding="utf-8")


def fuellen(text, **mehr):
    for k, v in {"WISSEN": WISSEN.as_posix(), "HEUTE": date.today().isoformat(), "SYSTEM": f"{platform.system()} {platform.release()}".strip(), **mehr}.items():
        text = text.replace("{" + k + "}", v)
    return text


def seele(sprache, kennung, rolle, ohne_dateien=False, ordner=None):
    if kennung == "default":
        return fuellen(vorlage(sprache, "head.md", ordner).replace("{GESPRAECH}", vorlage(sprache, "first-talk.md", ordner).strip()))
    text = vorlage(sprache, "agent.md", ordner)
    if ohne_dateien:
        text = text.replace(*OHNE_DATEIEN[sprache])
    return fuellen(text.replace("{AUFGABE}", rolle["aufgabe"]).replace("{REGELN}", rolle["regeln"]).replace("{TITEL}", rolle["titel"]).replace("{NAME}", kennung))


def erneuern(ablage):
    """Nach einem Update: Wer noch genau die mitgelieferten Anweisungen hat, bekommt die neuen. Wer eigene hat, behält sie.
    ablage ist die Sicherung des Updates, dort liegen die alten Vorlagen und danach auch die alten Anweisungen."""
    alt, glatt, aus = ablage / "programm/it-dashboard/templates", lambda s: "\n".join(z.rstrip() for z in s.strip().splitlines()), {"erneuert": [], "eigene": []}
    rollen = {(s, o): json.loads(vorlage(s, "roles.json", o)) for s in T for o in (alt, None)}
    for k in ORDNUNG:
        ziel = heim(k) / "SOUL.md"
        ist, paare = glatt(lesen(ziel)), []
        for s in T:
            for ohne in (False, True) if k != "default" else (False,):
                paare.append((glatt(seele(s, k, rollen[s, alt][k], ohne, alt)), seele(s, k, rollen[s, None][k], ohne)))
        if not ist or all(a == glatt(n) for a, n in paare):
            continue
        neu = next((n for a, n in paare if a == ist), None)
        if neu is None:
            if ("message_agent" in ist or k != "default") and not any(glatt(n) == ist for _, n in paare):
                aus["eigene"].append(k)
        elif glatt(neu) != ist:
            (ablage / "anweisungen").mkdir(exist_ok=True)
            shutil.copy2(ziel, ablage / "anweisungen" / f"{k}.md")
            schreiben(ziel, neu)
            aus["erneuert"].append({"id": k, "ziel": ziel.relative_to(HERMES).as_posix(), "kopie": f"{k}.md", "summe": hashlib.sha256(ziel.read_bytes()).hexdigest()})
    schreiben(ablage / "anweisungen.json", json.dumps(aus, indent=1))
    return aus


def ausweis(kennung, rolle):
    return yaml({"description": rolle["beschreibung"], "description_auto": False, "ui_meta": {"hermes-bots": {"title": rolle["titel"], "color": FARBE[kennung]}}})


# ---------------------------------------------------------------- Ablauf

def fuehrt_schon():
    return "message_agent" in lesen(HERMES / "SOUL.md")


def fehlt(kennung):
    """Dateien, ohne die ein Agent im Dashboard fehlt oder nicht weiß, was er tun soll."""
    luecken = [d for d in ("config.yaml", "SOUL.md") if not lesen(heim(kennung) / d).strip()]
    if "hermes-bots" not in lesen(heim(kennung) / "profile.yaml"):
        luecken.append("profile.yaml")
    if kennung == "default" and "SOUL.md" not in luecken and not fuehrt_schon():
        luecken.append("SOUL.md")
    return luecken


def zettel(kennung):
    """Liegt da, solange Hermes ein Profil anlegt. Außerhalb des Profils, denn das gibt es noch nicht."""
    return HIER / f"team-{kennung}.tmp"


def unterbrochen(kennung):
    """Hermes hat das Anlegen nicht zu Ende gebracht. Nur ein frischer Zettel zählt, sonst könnte es inzwischen ein eigenes Profil des Nutzers sein."""
    try:
        return heim(kennung).exists() and time.time() - zettel(kennung).stat().st_mtime < 86400
    except OSError:
        return False


def halb_fertig(kennung):
    return (heim(kennung) / "team-in-progress").exists() or unterbrochen(kennung)


RUHE = 10  # Sekunden


def ruhe(ziel):
    """Reißt nur die Verbindung ab, legt das Gateway trotzdem weiter an. Wartet, bis sich im Profil nichts mehr ändert."""
    vorher, seit, ende = None, time.time(), time.time() + 12 * RUHE
    while time.time() < ende and time.time() - seit < RUHE:
        try:
            jetzt = sum(1 for _ in ziel.rglob("*"))
        except OSError:
            jetzt = -1
        if jetzt != vorher:
            vorher, seit = jetzt, time.time()
        time.sleep(min(1, RUHE))


def profil(kennung, rolle):
    """Läuft das Gateway, legt Hermes ein Profil dort an. Geht dabei die Verbindung verloren, ist offen, ob es fertig wurde: Zugangsschlüssel oder Skills
    können fehlen. Dann kommt das angefangene Profil weg und es geht von vorn los."""
    ziel = heim(kennung)
    if unterbrochen(kennung):
        hermes("profile", "delete", kennung, "--yes")
    for versuch in range(3):
        zettel(kennung).write_text("", encoding="utf-8")
        try:
            hermes("profile", "create", kennung, "--no-alias", "--description", rolle["beschreibung"])
            break
        except (Fehler, subprocess.TimeoutExpired) as f:
            if isinstance(f, Fehler) and "gateway" not in str(f).lower():
                zettel(kennung).unlink(missing_ok=True)
                raise
            ruhe(ziel)
            if ziel.exists():
                hermes("profile", "delete", kennung, "--yes")
            if versuch == 2:
                raise
    if not ziel.is_dir():
        raise Fehler(f"{ziel}?")


def anlegen(sprache, kennung, rolle):
    ziel, merker = heim(kennung), heim(kennung) / "team-in-progress"
    if not merker.exists() and (not ziel.exists() or unterbrochen(kennung)):
        profil(kennung, rolle)
    merker.write_text("", encoding="utf-8")  # bricht es hier ab, macht der nächste Lauf weiter
    zettel(kennung).unlink(missing_ok=True)
    schreiben(ziel / "SOUL.md", seele(sprache, kennung, rolle))
    schreiben(ziel / "profile.yaml", ausweis(kennung, rolle))
    einstellen(kennung)
    hermes("-p", kennung, "config", "get", "approvals.timeout")  # liest Hermes die Datei?
    schwach = kennung not in SCHREIBT and not haelt(kennung)
    if schwach and kennung != "docs":  # dann lieber gar keine Dateiwerkzeuge als eine Sperre, die nicht greift
        hermes("-p", kennung, "config", "set", "agent.disabled_toolsets", json.dumps([*AUS[kennung], "file"]))
        schreiben(ziel / "SOUL.md", seele(sprache, kennung, rolle, ohne_dateien=True))
    merker.unlink()
    return schwach


def sicherungen():
    return sorted((HIER / "backup").glob("team-*"))


def leiter(sprache, rolle):
    ablage = HIER / "backup" / f"team-{time.strftime('%Y%m%d-%H%M%S')}"
    ablage.mkdir(parents=True)
    vorher = {d: (HERMES / d).exists() for d in ("SOUL.md", "config.yaml", "profile.yaml")}
    for d, da in vorher.items():
        if da:
            shutil.copy2(HERMES / d, ablage / d)
    schreiben(ablage / "before.json", json.dumps(vorher))
    aus = set(re.findall(r"^\s*-\s*['\"]?([a-z_]+)", hermes("-p", "default", "config", "get", "agent.disabled_toolsets"), re.M)) if re.search(r"^\s+disabled_toolsets\s*:", lesen(HERMES / "config.yaml"), re.M) else set()
    hermes("-p", "default", "config", "set", "agent.disabled_toolsets", json.dumps(sorted(aus | set(AUS["default"]))))
    kette("default")
    text = lesen(HERMES / "profile.yaml")
    if "hermes-bots" not in text:
        if text.strip() and not re.search(r"^ui_meta\s*:", text, re.M):
            schreiben(HERMES / "profile.yaml", text.rstrip("\n") + "\n" + yaml({"ui_meta": {"hermes-bots": {"title": rolle["titel"], "color": FARBE["default"]}}}))
        elif text.strip():
            schreiben(HERMES / "profile.yaml", re.sub(r"^ui_meta\s*:[ \t]*(\{\s*\})?[ \t]*$", lambda _: "ui_meta:\n" + yaml({"hermes-bots": {"title": rolle["titel"], "color": FARBE["default"]}}, 1).rstrip("\n"), text, count=1, flags=re.M))
        else:
            schreiben(HERMES / "profile.yaml", ausweis("default", rolle))
    schreiben(HERMES / "SOUL.md", seele(sprache, "default", rolle))  # zuletzt: daran erkennt der nächste Lauf, dass alles davor geklappt hat
    return ablage


def ordner_anlegen(sprache, rollen):
    for ziel, name in (("it-department/handbook.md", "handbook.md"), ("it-department/changes.md", "changes.md"), ("it-department/projects.md", "projects.md"), ("open-items.md", "open-items.md"), ("decisions.md", "decisions.md")):
        if not (WISSEN / ziel).exists():
            schreiben(WISSEN / ziel, fuellen(vorlage(sprache, name)))
    for k in ORDNUNG:
        heft = WISSEN / "it-department/notebooks" / f"{'head-of-it' if k == 'default' else k}.md"
        if not heft.exists():
            schreiben(heft, fuellen(vorlage(sprache, "notebook.md"), TITEL=rollen[k]["titel"]))


def gefragt(text, t, ja):
    if ja:
        return True
    try:
        return input(text).strip().lower() in t["ja"]
    except EOFError:
        return False


def sprache_waehlen(vorgabe):
    datei = HIER / "settings.json"
    try:
        werte = json.loads(lesen(datei) or "{}")
    except ValueError:
        return vorgabe or "en"
    if vorgabe or werte.get("sprache") in T:
        return vorgabe or werte["sprache"]
    try:
        wahl = "de" if input("Language / Sprache:  1 English   2 Deutsch  [1] ").strip().lower() in ("2", "de", "deutsch") else "en"
    except EOFError:
        return "en"
    schreiben(datei, json.dumps({**werte, "sprache": wahl}, ensure_ascii=False, indent=1))
    return wahl


def zurueck(t, ja):
    ablagen = sicherungen()
    if not ablagen:
        print(t["zurueck_kein"])
        return 1
    if not gefragt(t["zurueck_frage"], t, ja):
        print(t["abbruch"])
        return 1
    ablage = ablagen[-1]
    for d, da in json.loads(lesen(ablage / "before.json")).items():
        if da:
            shutil.copy2(ablage / d, HERMES / d)
        else:
            (HERMES / d).unlink(missing_ok=True)
    ablage.rename(ablage.with_name("zurueckgeholt-" + ablage.name))
    print(t["zurueck_gut"], t["zurueck_rest"], sep="\n")
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--language", choices=tuple(T))
    p.add_argument("--yes", action="store_true", help="do not ask")
    p.add_argument("--show", action="store_true", help="only show the plan")
    p.add_argument("--undo", action="store_true", help="restore the main agent")
    p.add_argument("--installer", action="store_true", help=argparse.SUPPRESS)  # install.py startet den Rest selbst
    a = p.parse_args()
    sys.stdout.reconfigure(errors="replace")
    sprache = sprache_waehlen(a.language)
    t = T[sprache]
    if not a.installer:
        print(f"\n{t['titel']}\n")
    if not programm() or not (HERMES / "config.yaml").exists() and not (HERMES / "profiles").exists() and not (HERMES / "state.db").exists():
        print(t["kein_hermes"].format(HERMES))
        return 2
    if a.undo:
        return zurueck(t, a.yes)
    rollen = json.loads(vorlage(sprache, "roles.json"))
    neu = [k for k in ORDNUNG[1:] if not heim(k).exists() or halb_fertig(k)]
    umstellen = not fuehrt_schon()
    if not a.installer:
        print(t["plan"] + "\n")
    for k in ORDNUNG if not a.installer else ():
        zustand = (t["leiter_neu"] if umstellen else t["leiter_da"]) if k == "default" else t["neu"] if k in neu else t["da"]
        print(f"  {'+' if k in neu or k == 'default' and umstellen else '='} {rollen[k]['titel']:<15} {zustand}")
    if not a.installer:
        print("\n" + t["ordner"].format(WISSEN))
    if umstellen and not a.installer:
        print("\n" + t["leiter_hinweis"])
    if a.show:
        return 0
    if neu or umstellen:
        if not gefragt("\n" + t["frage"], t, a.yes):
            print(t["abbruch"])
            return 1
        print()
    else:
        print("\n" + t["nichts"])
    ordner_anlegen(sprache, rollen)
    ablage, schwach, zuschauer = None, False, bool(os.environ.get("DASHBOARD_STAGE"))  # install.py zeigt es dann selbst
    for k in [*neu, *(["default"] if umstellen else [])]:
        melden = lambda stand, k=k: print(f"@{stand} {k}", flush=True) if zuschauer else None  # noqa: E731
        melden("an")
        print(t["laeuft"].format(rollen[k]["titel"]), end="\n" if zuschauer else "", flush=True)
        try:
            if k == "default":
                if any(not heim(x).exists() or halb_fertig(x) for x in ORDNUNG[1:]):
                    raise Fehler(t["fehlt"].format("team"))  # ein Leiter ohne Team könnte nichts mehr tun
                ablage = leiter(sprache, rollen[k])
            else:
                schwach |= anlegen(sprache, k, rollen[k])
            print(t["gut"])
            melden("gut")
        except (Fehler, OSError, subprocess.SubprocessError) as f:
            print(f"{t['fehler']}\n  {f}")
            melden("schief")
    bereit = 0
    for k in ORDNUNG:
        luecken = fehlt(k) if heim(k).exists() else ["profile"]
        bereit += not luecken and not halb_fertig(k)
        if luecken:
            print(f"  {rollen[k]['titel']}: " + t["fehlt"].format(", ".join(luecken)))
    print("\n" + t["bereit"].format(bereit, len(ORDNUNG)))
    if schwach:
        print(t["schwach"])
    if ablage:
        print(t["sicherung"].format(ablage))
    if bereit < len(ORDNUNG) or not a.installer:
        print(t["danach"] if bereit == len(ORDNUNG) else t["nicht_gut"])
    return 0 if bereit == len(ORDNUNG) else 1


if __name__ == "__main__":
    sys.exit(main())
