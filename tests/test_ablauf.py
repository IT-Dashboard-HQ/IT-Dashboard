"""Prüft: Ergebnisse, die Hermes nicht zustellt, werden nachgereicht. Freigaben ohne neue Frage gelten nur für Lesebefehle. Aufruf: python -I tests/test_ablauf.py"""
import json, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard")); sys.dont_write_bytecode = True
import dashboard as L
L.HIER = Path(tempfile.mkdtemp()); L.HERMES = Path(tempfile.mkdtemp()); n = [0, 0]; J = time.time()
def p(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
def lage(erhalten, chat): return {"default": (0, {"erhalten": erhalten, "chat": []}), "pc": (0, {"chat": chat, "erhalten": []})}
class X: pass
N = L.Nachreichen(X()); N.ab = 0; auf = ["1", J - 2400, "hermes", "", "Please run the check", "", "fest"]; ant = ["2", J - 300, "", "hermes", "Result: über 48 GB free.\nEdge uses the processor.", "", "fest"]
p("spätes Ergebnis wird erkannt", [x[:2] for x in N.offen(lage([], [auf, ant]), J)] == [("2", "pc")])
p("als JSON zugestellt: nicht noch einmal", not N.offen(lage([(J - 295, "[SYSTEM] " + json.dumps({"reply": ant[4]}))], [auf, ant]), J))
p("normal zugestellt: nicht noch einmal", not N.offen(lage([(J - 295, "Message from X (@pc): " + ant[4])], [auf, ant]), J))
p("Zwischenschritt zählt nicht", not N.offen(lage([], [auf, [*ant[:5], "zwischen", "fest"]]), J)); p("erst nach zwei Minuten", not N.offen(lage([], [auf, ["2", J - 30, *ant[2:]]]), J))
p("ohne gewünschte Antwort: nichts", not N.offen(lage([], [[*auf[:4], "[no reply needed] ok", "", "fest"], ant]), J)); p("Fragen aus dem Dashboard zählen nicht", not N.offen(lage([], [[*auf[:6], "frage"], [*ant[:6], "frage"]]), J))
N.merken(["2"]); p("nur einmal", not N.offen(lage([], [auf, ant]), J) and L.Nachreichen(X()).erledigt == ["2"])
p("Anhang verschwindet aus deinem Text", L.STAND_MARKE.split("Hello\n\n" + L.STAND_KOPF + "\nState")[0] == "Hello")
# Freigaben
G = L.Genehmigungen(X()); G.bereit = True; fragen = {}; geantwortet = []
G.dashboard.agenten_schloss = lambda: G.schloss2; import threading; G.schloss2 = threading.RLock(); G.dashboard.als_json = lambda: None; G.dashboard.agenten = X(); G.dashboard.agenten.speicher = {}
protokoll = []; L.zugang.notieren = lambda *a: protokoll.append(" ".join(map(str, a)))
def frage(k, b): fragen[k] = b; G.dashboard.agenten.speicher = {"pc": (0, {"anfrage": {"prompt_id": k, "session_id": "s", "kind": "approval"}, "genehmigung_bis": time.time() + 99})}
def helfer(heim, **a):
    if a["tun"] == "lesen": return {"befehl": fragen[a["frage"]], "grund": "", "wahl": ["once", "deny"], "bis": 0, "datei": ""}
    geantwortet.append((a["frage"], a["wahl"])); return {"ergebnis": "resolved"}
G._helfer = helfer; O = L.HERMES / "profiles/pc/cache/scratch"; O.mkdir(parents=True); S = O / "a.ps1"; S.write_text("Get-Process", encoding="utf-8"); C = f'powershell -File "{S.as_posix()}"'
frage("1", C); e = G.lesen({"id": "1"}); p("Prüfung liegt bei", e["pruefung"]["stufe"] == "liest" and e["pruefung"]["skripte"][0]["text"] == "Get-Process")
S.write_text("Remove-Item x", encoding="utf-8"); r = G.antworten({"id": "1", "wahl": "once", "abdruck": e["pruefung"]["abdruck"]}, "t"); p("Skript inzwischen geändert: läuft nicht", r["fehler"] and r.get("neu") and not geantwortet)
S.write_text("Get-Process", encoding="utf-8"); p("ohne Abdruck kein Ja", G.antworten({"id": "1", "wahl": "once"}, "t")["fehler"] and not geantwortet)
G.stunde_an, G._parser = lambda: True, lambda t: "OK"  # beides prüft test_parser.py
G.einmal(); p("ohne Erlaubnis antwortet nichts von selbst", not geantwortet)
p("dein Ja geht durch", not G.antworten({"id": "1", "wahl": "once", "abdruck": e["pruefung"]["abdruck"]}, "t")["fehler"] and geantwortet == [("1", "once")])
frage("2", f'echo x; powershell -File "{S.as_posix()}"'); G.einmal(); p("„Nur dieses Mal“ erlaubt nichts Weiteres, auch nicht dasselbe Skript", geantwortet[-1] == ("1", "once"))
S.write_text("Get-Service", encoding="utf-8"); frage("3", C); G.einmal(); p("anderes Skript: fragt", geantwortet[-1][0] == "1")
e = G.lesen({"id": "3"}); G.antworten({"id": "3", "wahl": "once", "abdruck": e["pruefung"]["abdruck"], "dazu": "stunde"}, "t"); S.write_text("Get-Volume", encoding="utf-8"); frage("4", C); G.einmal(); p("eine Stunde: neues Leseskript läuft", geantwortet[-1] == ("4", "once"))
S.write_text("Stop-Service x", encoding="utf-8"); frage("5", C); G.einmal(); p("eine Stunde: Änderndes fragt trotzdem", geantwortet[-1][0] == "4")
e = G.lesen({"id": "5"}); r = G.antworten({"id": "5", "wahl": "once", "abdruck": e["pruefung"]["abdruck"], "dazu": "immer"}, "t"); p("Änderndes lässt sich nicht dauerhaft erlauben", r["fehler"] and geantwortet[-1][0] == "4")
G.stunde.clear(); frage("6", "ls -la"); e = G.lesen({"id": "6"}); G.antworten({"id": "6", "wahl": "once", "abdruck": e["pruefung"]["abdruck"], "dazu": "immer"}, "t"); frage("7", "ls -la"); G.einmal(); frage("8", "ls -l"); G.einmal(); p("immer: genau dieser Befehl, kein anderer", geantwortet[-1] == ("7", "once") and len(G.immer()) == 1)
L.json_schreiben(G.datei, [{"agent": "pc", "abdruck": L.befehl.pruefen("rm -rf x")["abdruck"]}]); frage("9", "rm -rf x"); G.einmal(); p("gefälschter Eintrag erlaubt nichts Änderndes", geantwortet[-1][0] == "7")
L.json_schreiben(G.datei, [{"agent": "pc", "abdruck": "a"}]); G.erlaubnis_weg({"agent": "pc", "abdruck": "a"}); p("zurücknehmen", not G.immer())
# Auflagen von Security und Compliance
G.stunde["pc"] = time.time() + 99; S.write_text("$o = $PSScriptRoot\nGet-Process | Out-File \"$o\\a.txt\"", encoding="utf-8"); frage("10", C); G.einmal(); e = G.lesen({"id": "10"}); p("die Stunde gilt nicht für Skripte, die Dateien anlegen", e["pruefung"]["stufe"] == "ablage" and geantwortet[-1][0] != "10")
r = G.antworten({"id": "10", "wahl": "once", "abdruck": e["pruefung"]["abdruck"], "dazu": "stunde"}, "t"); p("und lässt sich dafür auch nicht ankreuzen", r["fehler"] and geantwortet[-1][0] != "10")
G.stunde.clear(); S.write_text("# What: Reads the list for anna@example.com\nGet-Process", encoding="utf-8"); G2 = f'powershell -NoProfile -File "{S.as_posix()}" -Titel Kundenname'; frage("11", G2); e = G.lesen({"id": "11"}); r = G.antworten({"id": "11", "wahl": "once", "abdruck": e["pruefung"]["abdruck"], "dazu": "immer"}, "t"); roh = G.datei.read_text(encoding="utf-8") + json.dumps(G.erlaubnisse())
p("gespeichert und gezeigt wird nie der Befehl", not r["fehler"] and "Kundenname" not in roh and "sommer" not in roh and "Get-Process" not in roh and G.immer()[-1]["programm"] == "powershell" and G.immer()[-1]["laenge"] == len(G2), roh[:300])
alt = json.loads(G.datei.read_text(encoding="utf-8")); alt[-1]["befehl"] = "curl -u a:Geheimwort1"; L.json_schreiben(G.datei, alt); p("ein alter Eintrag mit Befehl kommt nicht nach draußen", "Geheimwort1" not in json.dumps(G.erlaubnisse())); L.json_schreiben(G.datei, [])
p("Protokoll: Grund ja, Befehl nein", any("autom" in z for z in protokoll) and not any(w in z for z in protokoll for w in ("powershell", "Get-", "ls -la", ".ps1")), protokoll[-3:])
# Erlaubtes meldet sich nicht noch einmal
def zeige(k): x = [{"id": "pc", "zustand": "wartet", "anfrage": {"id": k, "art": "approval"}, "genehmigung_bis": time.time() + 99, "grund": "x", "taetigkeit": "", "seit": 1}]; G.verbergen(x); return x[0]["zustand"]
G.stunde.clear(); p("ohne Erlaubnis erscheint die Frage sofort", zeige("20") == "wartet")
G.stunde["pc"] = time.time() + 99; S.write_text("Get-Process", encoding="utf-8"); frage("21", C); p("mit Erlaubnis: kein Hinweis, solange geprüft wird", zeige("21") == "arbeitet")
G.einmal(); p("auch danach nicht, bis Hermes die Antwort verbucht hat", geantwortet[-1] == ("21", "once") and zeige("21") == "arbeitet")
S.write_text("Stop-Service x", encoding="utf-8"); frage("22", C); vorher = zeige("22"); G.einmal(); p("Änderndes erscheint, sobald es geprüft ist", vorher == "arbeitet" and zeige("22") == "wartet")
frage("23", "ls"); zeige("23"); G.zuerst["23"] -= 30; p("hängt die Prüfung, erscheint die Frage nach 25 Sekunden", zeige("23") == "wartet")
G._helfer = lambda heim, **a: helfer(heim, **a) if a["tun"] == "lesen" else {"fehler": "x"}; frage("24", "ls"); zeige("24"); G.einmal(); p("nimmt Hermes das automatische Ja nicht an, wirst du gefragt", zeige("24") == "wartet"); G._helfer = helfer
# Anträge, die du besser noch nicht freigibst
import os; from datetime import datetime
W = L.HERMES / "knowledge/it-department"; W.mkdir(parents=True, exist_ok=True); K = L.HIER / "inbox"; (K / "sent").mkdir(parents=True, exist_ok=True)
B = X(); B.briefkasten = L.Briefkasten(B); B.briefkasten.ordner = K; verschickt = []; B.gespraech = X(); B.gespraech.neu = lambda d, *a: verschickt.append(d["text"]) or {"fehler": None, "id": str(len(verschickt))}; B._fertig = 0
E = L.Entscheidungen(B); feld = {k: v for k, v in L.KLARTEXT.items()}
def antrag(zurueck, kurz="", titel="Update 1"): (W / "changes.md").write_text(f"### CHG-2027-052 · {titel} · waiting for approval by the owner\nClass: Normal\nGoal: x\nBack: {zurueck}\n" + (f"{feld['zurueck']}: {kurz}\n" if kurz else ""), encoding="utf-8")
def lies(): return next(c for c in E.anheften(L.aenderungen()))
arten = lambda: [g["art"] for g in lies().get("vorbehalt", [])]
antrag("open"); p("ohne Weg zurück: nicht fertig", arten() == ["unfertig"], arten()); antrag("open, to be settled in the plan", "restore the 13 saved files"); p("Weg zurück steht in der Kurzfassung: fertig", arten() == [], arten())
antrag("open the old folder and copy it back"); p("ein Satz, der mit open beginnt, ist kein offener Punkt", arten() == [], arten()); antrag("restore")
(K / "Two points (011, 052, times).txt").write_text("Please have a look.", encoding="utf-8"); p("neuerer Auftrag im Eingang", arten() == ["brief"], arten())
c = lies(); r = E.neu({"id": c["id"], "art": "ja", "stand": c["stand"]}); p("Freigeben geht dann nicht nebenbei", r["fehler"] and not verschickt); B.genehmigungen = X(); B.genehmigungen.vorab = lambda: []; L.fern.lage = lambda *a: "an"; L.fern.befehle = lambda *a: True; E.fern_antrag = lambda c: {"text_teile": [c["id"]]}; mit = E.fern_offen()["offen"]
os.remove(K / "Two points (011, 052, times).txt"); (K / "Port 1052, version 0.52, CHG-2025-052.txt").write_text("1.052 and 052.3", encoding="utf-8"); p("fremde Zahlen zählen nicht", arten() == [], arten()); os.remove(K / "Port 1052, version 0.52, CHG-2025-052.txt")
time.sleep(1.1); (K / f"sent/{datetime.now():%Y-%m-%d %H%M%S} ab12 052 new package.txt").write_text("x", encoding="utf-8"); time.sleep(.01); E2 = L.Entscheidungen(B); p("danach geschickt: das Team arbeitet es noch ein, auch nach einem Neustart", [g["art"] for g in next(c for c in E2.anheften(L.aenderungen()))["vorbehalt"]] == ["neuer"], arten())
time.sleep(1.1); antrag("restore", titel="Update 2"); p("neu vorgelegt: Hinweis ist weg", arten() == [], arten()); p("Telegram bietet nur reife Anträge an", not mit and len(E.fern_offen()["offen"]) == 1, mit)
c = lies(); r = E.neu({"id": c["id"], "art": "ja", "stand": c["stand"]}); p("dann geht die Freigabe normal", not r["fehler"] and len(verschickt) == 1, r)
E.liste.clear(); antrag("open"); c = lies(); r = E.neu({"id": c["id"], "art": "ja", "stand": c["stand"], "trotzdem": True}); p("ausdrücklich trotzdem freigeben geht", not r["fehler"] and len(verschickt) == 2, r)
# Ein Auftrag, der erst nach der Freigabe dran ist
E.liste.clear(); time.sleep(.01); antrag("restore the old files", titel="Update 3")
for x in (K / "sent").glob("*.txt"): os.remove(x)
D = K / "Test after 052.txt"
for z in ("When: after the approval", "Wann: nach der Freigabe"): D.write_text(f"About 052.\n{z}\nPlease run the test.", encoding="utf-8"); c = lies(); p("Auftrag für danach: keine Warnung, aber sichtbar: " + z, c["vorbehalt"] == [] and [w["titel"] for w in c["danach"]] == ["Test after 052"], c)
D.write_text("About 052. The words when after the approval are only in a sentence.", encoding="utf-8"); c = lies(); p("nur die eigene Zeile zählt", [g["art"] for g in c["vorbehalt"]] == ["brief"] and c["danach"] == [], c); os.remove(D)
# Was das Dashboard selbst schreibt, ist gekennzeichnet
p("Kennzeichnung", all(k.endswith("Not an approval, not a decision.]") and L.STAND_MARKE.match(k) for k in (L.STAND_KOPF, L.NACH_KOPF)) and not L.Briefkasten.FREIGABE.search(L.STAND_KOPF + L.NACH_KOPF))
(L.HIER / "delivered.json").unlink(missing_ok=True); p("beim ersten Start wird nichts Altes nachgereicht", L.Nachreichen(X()).ab > J - 1)
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
