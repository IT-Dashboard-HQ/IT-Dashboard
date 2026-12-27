"""Beantwortet eine offene Rückfrage von Hermes („Darf ich diesen Befehl ausführen?“).

Das Dashboard startet dieses Programm kurz mit dem Python von Hermes. Es meldet sich wie die
Hermes-App über die Verbindung an, die Hermes selbst mitbringt (hermes_cli.gateway_client),
und öffnet dafür keine Zugangsdaten. Auftrag als JSON auf stdin, Ergebnis als JSON auf stdout.

tun = pruefen     nur verbinden
tun = lesen       Befehl und Begründung einer offenen Frage holen
tun = antworten   Frage beantworten, wahl = once oder deny
"""
import asyncio
import json
import os
import sys


async def lauf(auftrag):
    from hermes_cli.gateway_client import connect_gateway
    async with connect_gateway() as hermes:
        if auftrag["tun"] == "pruefen":
            return {"ok": True}
        bild = await hermes.rpc("session.resume", session_id=auftrag["sitzung"], omit_messages=True)
        frage = next((f for f in bild.get("prompts") or [] if f.get("prompt_id") == auftrag["frage"]), None)
        if not frage:
            return {"weg": True}
        if auftrag["tun"] == "lesen":
            return {"befehl": str(frage.get("command") or ""), "grund": str(frage.get("description") or ""),
                    "wahl": list(frage.get("choices") or []), "bis": frage.get("deadline_at"),
                    "datei": str((frage.get("edit") or {}).get("path") or "") if isinstance(frage.get("edit"), dict) else ""}
        if auftrag["wahl"] not in ("once", "deny") or auftrag["wahl"] not in (frage.get("choices") or []):
            return {"fehler": "Hermes does not allow this answer here."}
        antwort = await hermes.rpc("approval.respond", session_id=auftrag["sitzung"], prompt_id=frage["prompt_id"],
                                   execution_generation=frage["execution_generation"], choice=auftrag["wahl"])
        return {"ergebnis": (antwort or {}).get("status") if isinstance(antwort, dict) else None}


def main():
    auftrag = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    for name in ("PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV"):
        os.environ.pop(name, None)
    os.environ["HERMES_HOME"] = auftrag["heim"]
    os.environ["HERMES_DISABLE_LAZY_INSTALLS"] = "1"  # nur nachfragen, keine Hermes-Aktualisierung anstoßen
    sys.path.insert(0, auftrag["programm"])
    sys.argv = ["hermes"]
    aus, sys.stdout = sys.stdout, sys.stderr  # was Hermes beim Laden schreibt, gehört nicht ins Ergebnis
    try:
        import hermes_bootstrap  # noqa: F401  bereitet Pfade und Pakete vor, wie beim Befehl hermes
        ergebnis = asyncio.run(asyncio.wait_for(lauf(auftrag), 40))
    except SystemExit as fehler:
        ergebnis = {"fehler": f"Hermes could not be loaded ({fehler.code})."}
    except Exception as fehler:
        ergebnis = {"fehler": f"{type(fehler).__name__}: {fehler}"[:300]}
    aus.write(json.dumps(ergebnis) + "\n")
    aus.flush()


main()
