"""Prüft: Änderungen an einem Antrag nach der Prüfung (Verlauf), Hinweise bei Stillstand und Kosten, „Problem melden“. In der deutschen Fassung. Aufruf: python -I tests/test_history.py"""
import json, re, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard")); sys.dont_write_bytecode = True
import language as sprache; sprache.einschalten("de")
import dashboard as L
L.HIER = Path(tempfile.mkdtemp()); L.HERMES = Path(tempfile.mkdtemp()); n = [0, 0]; J = time.time()
def p(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
class X: pass
W = L.HERMES / "knowledge/it-department"; W.mkdir(parents=True, exist_ok=True); K = L.HIER / "inbox"; (K / "abgeschickt").mkdir(parents=True, exist_ok=True)
B = X(); B.briefkasten = L.Briefkasten(B); B.briefkasten.ordner = K; verschickt = []; B.gespraech = X(); B.gespraech.neu = lambda d, *a: verschickt.append(d["text"]) or {"fehler": None, "id": str(len(verschickt))}; B._fertig = 0
B.genehmigungen = X(); B.genehmigungen.vorab = lambda: []; L.fern.befehle = lambda *a: True; E = L.Entscheidungen(B)
FA = L.Entscheidungen.__dict__["fern_antrag"].__func__
def lade(x): E.liste.clear(); (W / "changes.md").write_text(x, encoding="utf-8"); return L.aenderungen()[0]
V = L.Verlauf; UHR = [1_000_000.0]
def neuer(): [(L.HIER / f"request-history.{x}").unlink(missing_ok=True) for x in ("json", "since")]; v = V(); E.verlauf = v; E.liste.clear(); return v
def stelle(v, text, plus=60): UHR[0] += plus; c = lade(text); v.merken([c], UHR[0]); return c
def antrag(ziel="Pia startet einen PC neu", pr="security OK, compliance OK", status="wartet auf Freigabe des GF (Kritisch)", mehr=""): return f"### CHG-2027-080 · Neustart · {status}\nDatum: 2027-01-02\nZiel: {ziel}\n**Risiko/Bedenken:** Kurz weg\nPrüfung: {pr}\nZurück: Einschalten\n{mehr}"
v = neuer(); stelle(v, antrag(pr="offen", status="Entwurf")); stelle(v, antrag(status="in Prüfung")); c = stelle(v, antrag()); p("geprüft und nichts geändert: kein Hinweis", v.seit(c) is None, v.seit(c))
c = stelle(v, antrag("Pia startet alle PCs des Teams neu"), 60); g = v.seit(c); p("Neustart von einem PC auf alle, mitten im Warten: Warnung", g and g["warnung"] and g["seit"] == "pruefung", g); p("alt und neu stehen Wort für Wort da", g["punkte"] == [{"punkt": "Ziel", "worte": [["=", "Pia startet "], ["-", "einen PC "], ["+", "alle PCs des Teams "], ["=", "neu"]], "art": "anders"}], g["punkte"])
v2 = V(); p("übersteht einen Neustart des Dashboards", v2.seit(c) == g)
c = stelle(v, antrag("Pia startet alle PCs des Teams neu", "security OK, compliance OK (Fassung 2)"), 900); g = v.seit(c); p("neu geprüft: keine Warnung, die Änderung bleibt sichtbar", g and not g["warnung"] and g["seit"] == "vorlage" and g["neu_geprueft"] and g["punkte"][0]["punkt"] == "Ziel", g)
v = neuer(); stelle(v, antrag(status="in Prüfung")); c = stelle(v, antrag(status="in Prüfung", mehr="Vermerk: Tippfehler berichtigt\n"), 120); c = stelle(v, antrag(mehr="Vermerk: Tippfehler berichtigt\n"), 60); g = v.seit(c); p("kurz nach der Prüfung ergänzt, vor der Vorlage: nur ein Hinweis", g and not g["warnung"] and g["punkte"][0]["art"] == "neu", g)
v = neuer(); stelle(v, antrag(status="in Prüfung")); c = stelle(v, antrag("Alles neu starten"), 3600); p("eine Stunde nach der Prüfung geändert, vor der Vorlage: Warnung", v.seit(c)["warnung"], v.seit(c))
v = neuer(); stelle(v, antrag()); stelle(v, antrag(status="zurück an das Team, wird überarbeitet", pr="offen")) ; p("abgelehnt oder zurückgezogen: Verlauf ist weg", not v.akten); v = neuer(); stelle(v, antrag()); stelle(v, antrag("Zwei PCs neu starten", "offen", "in Prüfung")); c = stelle(v, antrag("Zwei PCs neu starten", "security OK, compliance OK, Fassung 2")); g = v.seit(c); p("zurückgezogen, überarbeitet, neu geprüft, wieder vorgelegt: zeigt den Unterschied zur ersten Vorlage", g and not g["warnung"] and g["seit"] == "vorlage" and g["neu_geprueft"], g)
v = neuer(); c = stelle(v, antrag()); c = stelle(v, antrag(pr="security OK mit Auflage, compliance OK")); p("nur die Prüfung geändert: kein Hinweis", v.seit(c) is None, v.seit(c)); c = stelle(v, antrag(pr="security OK mit Auflage, compliance OK").replace("**Risiko/Bedenken:** Kurz weg\n", "")); g = v.seit(c); p("gestrichenes Risiko fällt auf", g["warnung"] and g["punkte"] == [{"punkt": "Risiko/Bedenken", "worte": [["-", "Kurz weg"]], "art": "weg"}], g)
v = neuer(); c = stelle(v, antrag(pr="offen")); c = stelle(v, antrag("Alles neu starten", "offen")); g = v.seit(c); p("ohne Prüfung geändert: Hinweis ohne die Behauptung, es sei geprüft", g and not g["warnung"] and not g["neu_geprueft"], g)
a, b = "eins zwei drei " * 30, "eins zwei drei " * 15 + "NEU " + "eins zwei drei " * 15; w = V.worte(a, b); p("lange Punkte: gekürzt wird nur Gleiches", ["+", "NEU "] in w and sum(len(x) for _, x in w) < 200 and not any(z == "-" for z, _ in w), w)
for i in range(60): c = stelle(v, antrag(f"Lauf {i}", "offen"))
p("höchstens 40 Fassungen je Antrag", len(v.akten["CHG-2027-080"]) == 40 and v.akten["CHG-2027-080"][0]["punkte"][1][1] == "Pia startet einen PC neu")
# Im Fenster und in Telegram
v = neuer(); lade(antrag()); E.anheften(L.aenderungen()); (W / "changes.md").write_text(antrag("Alles neu starten"), encoding="utf-8"); c = E.anheften(L.aenderungen())[0]; p("Vorbehalt steht am Antrag", {"art": "geaendert", "luecke": False} in c["vorbehalt"] and c["geaendert"]["punkte"], c.get("vorbehalt"))
r = E.neu({"id": c["id"], "art": "ja", "stand": c["stand"]}); p("Freigeben geht erst nach neuer Prüfung", "Noch nicht neu geprüft" in (r["fehler"] or ""), r)
E.anheften(L.aenderungen()); (W / "changes.md").write_text(antrag("Alles neu starten", "security OK, compliance OK, Fassung 2", mehr="Klartext: x\nDein Teil: nichts\n"), encoding="utf-8"); c = E.anheften(L.aenderungen())[0]; a = FA(c); p("neu geprüft: kein Vorbehalt, Telegram nennt die geänderten Punkte", not c["vorbehalt"] and "Geändert seit der ersten Vorlage: Ziel" in a["hinweis"], (c["vorbehalt"], a["hinweis"]))
# Fassung 2: ausgeblendet, im Zweifel gesperrt, keine Freigabe ohne neue Prüfung
import hashlib as hh
fl = lambda g: json.dumps(g, ensure_ascii=False); GEH = "Passwort: Abcd1234efgh"
frisch = neuer
v = frisch(); stelle(v, antrag(mehr=f"Zugang: {GEH}, Ziel 192.168.1.20 und 192.168.1.20\n")); c = stelle(v, antrag(mehr="Zugang: Passwort: Wxyz9876stuv, Ziel 192.168.1.99 und 192.168.1.20\n")); g = v.seit(c); d = fl(g)
p("Vergleich: keine Zugangsdaten, keine Adressen", g["warnung"] and not any(x in d for x in ("Abcd1234", "Wxyz9876", "192.168")), d)
w = [x for q in g["punkte"] for x in q["worte"]]; p("aber sichtbar, dass sich beides geändert hat", ["-", "[Adresse-1] "] in w and ["+", "[Adresse-2] "] in w and any(z == "+" and "Zugangsdaten-2" in t for z, t in w), w)
p("auch in der Datei stehen keine Zugangsdaten", not any(x in v.datei.read_text(encoding="utf-8") for x in ("Abcd1234", "Wxyz9876"))); v2 = V(); v2._schluessel = v._schluessel; p("gleiche Zugangsdaten nach einem Neustart: keine falsche Warnung", len(v2.akten["CHG-2027-080"]) == 2 and not v2.merken([c], UHR[0]) and len(v2.akten["CHG-2027-080"]) == 2)
v = frisch(); c = stelle(v, antrag()); p("erster Start: offener Antrag bekommt seine Erstvorlage, keine Sperre", v.seit(c) is None); c = stelle(v, antrag("Alles neu starten")); p("und die nächste Änderung wird daran gemessen", v.seit(c)["warnung"] and v.seit(c)["seit"] == "pruefung")
def nochmal(): v = V(); E.verlauf = v; return v
v = frisch(); stelle(v, antrag()); v.datei.write_text("{kaputt", encoding="utf-8"); v = nochmal(); c = stelle(v, antrag()); g = v.seit(c); p("Verlauf unlesbar: Vergleich nicht möglich", g["warnung"] and g["seit"] == "luecke", g)
v = nochmal(); c = stelle(v, antrag()); p("bleibt auch nach einem weiteren Neustart gesperrt", v.seit(c)["seit"] == "luecke"); c = stelle(v, antrag("Alles neu starten")); g = v.seit(c); p("eine weitere Änderung hebt die Sperre nicht auf und wird gezeigt", g["seit"] == "luecke" and g["punkte"], g)
c = stelle(v, antrag("Alles neu starten", "security OK, compliance OK, neu geprüft gegen Fassung 2")); g = v.seit(c); p("neu geprüft: Sperre weg", not (g or {}).get("warnung"), g)
v = frisch(); stelle(v, antrag()); v.datei.unlink(); v = nochmal(); v.merken([], UHR[0]); c = stelle(v, antrag()); p("Verlauf verschwunden: gesperrt, auch wenn das Protokoll kurz nicht lesbar war", v.seit(c)["seit"] == "luecke")
v = frisch(); stelle(v, antrag()); roh = json.loads(v.datei.read_text(encoding="utf-8")); roh["CHG-2027-080"][0]["punkte"] = 5; roh["CHG-2027-081"] = []; v.datei.write_text(json.dumps(roh), encoding="utf-8"); v = nochmal(); c = stelle(v, antrag()); p("ein einzelner Eintrag beschädigt: dieser ist gesperrt", v.seit(c)["seit"] == "luecke")
p("Antrag ohne Eintrag im Verlauf: gesperrt", V.seit(neuer(), c)["seit"] == "luecke")
# Bis zum Knopf und bis Telegram
v = frisch(); lade(antrag(mehr="Klartext: x\nDein Teil: nichts\nRisiko: klein\n")); E.anheften(L.aenderungen()); (W / "changes.md").write_text(antrag("Alles neu starten"), encoding="utf-8"); c = E.anheften(L.aenderungen())[0]; vorher = len(E.liste)
r = E.neu({"id": c["id"], "art": "ja", "stand": c["stand"], "trotzdem": True}); p("ohne neue Prüfung keine Freigabe, auch nicht mit „trotzdem“", "Noch nicht neu geprüft" in (r["fehler"] or "") and len(E.liste) == vorher, r)
r = E.neu({"id": c["id"], "art": "nein", "stand": c["stand"], "text": "nein"}); p("Ablehnen geht immer", not r["fehler"], r); E.liste.clear()
fl_alt, L.fern.lage = L.fern.lage, lambda *a: "an"; p("Telegram bekommt ihn nicht", E.fern_offen()["offen"] == [])
def kracht(c): raise RuntimeError("x")
E.verlauf.seit = kracht; c = E.anheften(L.aenderungen())[0]; p("Fehler beim Vergleichen: gesperrt statt durchgelassen", c["vorbehalt"] == [{"art": "geaendert", "luecke": True}] and E.fern_offen()["offen"] == [], c["vorbehalt"])
v = frisch(); (W / "changes.md").write_text(antrag("Alles neu starten", "security OK, compliance OK, neu geprüft gegen Fassung 2"), encoding="utf-8"); p("neu geprüft: Telegram bekommt ihn", len(E.fern_offen()["offen"]) == 1); L.fern.lage = fl_alt
# Hinweise 5.19: Stillstand, angehalten, Kosten, Problem melden
import hints as I, os
def akte(art="laeuft", status="Umsetzung läuft", nr="CHG-2027-018"): return {"id": nr, "art": art, "status": status, "titel": "Kamera umziehen"}
def ja(vor=3600, art="ja", st="zugestellt", nr="CHG-2027-018"): return {"id": nr, "art": art, "status": st, "zeit": J - vor}
ruhig = [{"zustand": "bereit", "letzte_zeit": J - 2000}]; still = lambda a, e, g=ruhig, **k: I.stillstand(a, e, g, J, **k)
h = still([akte()], [ja()]); p("freigegeben und seit einer halben Stunde nichts: Hinweis", len(h) == 1 and h[0]["seit"] == J - 2000 and h[0]["neustart"] is None, h)
p("jemand arbeitet: kein Hinweis", not still([akte()], [ja()], [*ruhig, {"zustand": "arbeitet", "letzte_zeit": J - 2000}])); p("Leo hat noch etwas in der Reihe: kein Hinweis", not still([akte()], [ja()], beschaeftigt=True))
p("eine Rückfrage wartet auf dich: kein Hinweis", not still([akte()], [ja()], [{"zustand": "wartet", "letzte_zeit": J - 2000}])); p("erst nach 15 Minuten", not still([akte()], [ja()], [{"zustand": "bereit", "letzte_zeit": J - 800}]))
p("nach einem Neustart schon nach fünf", still([akte()], [ja()], [{"zustand": "bereit", "letzte_zeit": J - 800}], hermes_ab=J - 400)[0]["neustart"] == J - 400 and not still([akte()], [ja()], [{"zustand": "bereit", "letzte_zeit": J - 800}], hermes_ab=J - 200))
p("gerade erst freigegeben: kein Hinweis", not still([akte()], [ja(300)])); p("Protokoll gerade geschrieben: kein Hinweis", not still([akte()], [ja()], protokoll=J - 60))
p("ohne Freigabe oder nach drei Tagen: ruhig", not still([akte()], []) and len(still([akte()], [ja(90000)])) == 1 and not still([akte()], [ja(4 * 86400)]) and not still([akte()], [ja(), ja(100, "nein")]))
p("Termin, verschoben, wartet: ruhig", not any(still([akte(status=s)], [ja()]) for s in ("Umsetzung läuft, Termin 1. Januar", "verschoben", "läuft, wartet auf 017", "ruht")))
p("freigegeben, aber nie angefangen: Hinweis", len(still([akte("entschieden", "wartet auf Freigabe des GF")], [ja()])) == 1); p("es fehlt nur noch deine Sichtprüfung: ruhig", not still([{**akte(status="Sichtprobe GF offen"), "titel": "X umgesetzt 28.12. Abnahme Security ja"}], [ja()])); p("abgeschlossen: ruhig", not still([akte("fertig", "abgeschlossen")], [ja()]))
PR = L.HERMES / "profiles"; [((PR / x).mkdir(parents=True, exist_ok=True), (PR / x / "config.yaml").write_text("x"), (PR / x / "gateway.parked").write_text("")) for x in ("cloud", "doku")]; os.utime(PR / "cloud/gateway.parked", (J - 600,) * 2)
p("angehaltener Mitarbeiter, erst nach zwei Minuten", [x["agent"] for x in I.geparkt(PR, J)] == ["cloud"], I.geparkt(PR, J)); p("fehlender Ordner stört nicht", I.geparkt(PR / "nix", J) == [])
from datetime import datetime as D, timedelta as TD
tg = lambda k: (D.fromtimestamp(J) - TD(days=k)).strftime("%Y-%m-%d"); normal = {tg(k): {"default": 1.0, "pc": .5} for k in range(1, 9)}
k = I.kosten({**normal, tg(0): {"default": .5, "pc": 4.0}}, J); p("dreimal so teuer: Hinweis mit Namen", k["stufe"] == "ungewoehnlich" and k["wer"] == "pc" and k["ueblich"] == 1.5 and k["anteil"] == .89, k)
p("normaler Tag: ruhig", I.kosten({**normal, tg(0): {"pc": 2.9}}, J)["stufe"] == ""); p("vor fünf Tagen kein Urteil", I.kosten({tg(1): {"pc": .1}, tg(0): {"pc": 50}}, J)["stufe"] == ""); p("Centbeträge: ruhig", I.kosten({**{tg(q): {"pc": .05} for q in range(1, 9)}, tg(0): {"pc": .4}}, J)["stufe"] == "")
wild = {tg(q): {"pc": w} for q, w in enumerate([.5, .5, .5, .5, .5, .5, .5, 6, 7, 8], 1)}; p("teure Tage sind bei dir üblich: ruhig", I.kosten({**wild, tg(0): {"pc": 5}}, J)["stufe"] == "", I.kosten({**wild, tg(0): {"pc": 5}}, J))
p("eigenes Limit: bei 80 Prozent und beim Erreichen", [I.kosten({tg(0): {"pc": w}}, J, 5)["stufe"] for w in (3.9, 4.1, 5)] == ["", "nahe", "drueber"]); p("noch keine Kosten: kein Fehler", I.kosten({}, J)["wer"] is None)
rd = L.HIER / "hints.json"; R = I.Ruhe(rd); R.setzen("kosten:x", L.json_schreiben); p("weggeklickt bleibt weg, auch nach einem Neustart", "kosten:x" in I.Ruhe(rd).weg); rd.write_text("kaputt"); p("kaputte Datei: Hinweise kommen wieder", I.Ruhe(rd).weg == {})
os.environ["USERNAME"] = "Mustermann"; t = I.sauber("5.19 dm:8123456789:PC C:\\Users\\Erika Muster\\AppData und C:/Users/erika/x, 192.168.1.20, erika@example.com, Chat 8123456789, Mustermann, token=abcd1234efgh"); p("Problem melden: nichts Persönliches", not re.search(r"(?i)erika|muster|192\.168|example|8123456789|abcd1234", t) and "AppData" in t and "5.19" in t, t)
(L.HIER / "dashboard.log").write_text("Anmeldung von 10.0.0.5\nTraceback (most recent call last):\n  File \"C:\\Users\\erika\\x.py\", line 1, in lesen\nValueError: kaputt\nBrief: Mein Geheimplan\n", encoding="utf-8"); T = {x["id"]: x for x in I.problem("5.19", L.HIER, L.HERMES, {"laeuft": True, "version": "0.19"}, 8)}
p("nur Fehler, keine Briefe oder Anmeldungen", "ValueError: kaputt" in T["fehler"]["text"] and "line 1" in T["fehler"]["text"] and "Geheimplan" not in T["fehler"]["text"] and "Anmeldung" not in T["fehler"]["text"] , T["fehler"]); p("vorausgewählt ist nichts", not any("an" in x for x in T.values()))
# Fassung 2: Maskenprobe, fünf Fälle, jeweils ohne Ziffer im Passwort
for was, roh, weg in (("Wort-Passwort mit Gleichheitszeichen", "Error: login passwort=geheim fehlgeschlagen", ["geheim"]), ("net use", r"failed: net use Z: \\nas\daten sommerhaus /user:firma\erika", ["sommerhaus", "erika", "nas"]),
                      ("Netzwort und Kennwort in Anführungszeichen", 'netzwort: blaumeise\n"kennwort": "rot kehl chen"', ["blaumeise", "rot", "kehl", "chen"]), ("Passwort ist, Schalter", "Das Passwort ist apfelbaum\nschtasks /RU chef /RP kirschbaum\ntool /pass:birnbaum", ["apfelbaum", "chef", "kirschbaum", "birnbaum"]),
                      ("Bearer und Pfad mit doppelten Strichen", "db_password=>eiche\ntoken: Bearer lindenblatt\nFileNotFoundError: 'C:\\\\Users\\\\erika\\\\x.txt'", ["eiche", "linden", "erika"])):
    t = I.sauber(roh); p(f"Maskenprobe: {was}", not any(re.search(rf"(?<!aus){w}", t) for w in weg) and ("[ausgeblendet]" in t), t)
(L.HERMES / "logs").mkdir(exist_ok=True); (L.HERMES / "logs/errors.log").write_text("2026-12-28 19:00:00,1 ERROR x: smb passwort=geheim an 10.0.0.7\n2026-12-28 19:00:01,1 WARNING y: Brief Geheimplan\n", encoding="utf-8")
T = {x["id"]: x for x in I.problem("5.19", L.HIER, L.HERMES, {"laeuft": True, "version": "0.19"}, 8)}; t = T["hermes_fehler"]["text"]; p("Zeilen von Hermes gehen durch dieselbe Maske", "smb" in t and "geheim" not in t.replace("ausgeblendet", "") and "10.0.0.7" not in t and "Geheimplan" not in t, t)
(L.HIER / "dashboard.log").write_text('2026-12-24 12:00:28 Brief „Geheimplan - Fehler in den Skripten“ abgeschickt\nBrief „Geheimplan ohne Uhrzeit, Error“ abgeschickt\nLieber Leo,\nder Fehler im Geheimplan ist ein TimeoutError: bitte ansehen\nValueError: Geheimplan am Zeilenanfang\nTraceback im Geheimplan\n  eingerueckter Geheimplan mit Error\nState: [WinError 10053] Eine bestehende Verbindung wurde softwaregesteuert\nInbox: [Errno 2] No such file or directory: \'C:\\\\x\\\\Geheimplan.txt\'\nState: Geheimplan ohne Fehlerart, Fehler\nChat: Command \'[\'hermes\', \'-q\', \'Geheimplan\']\' returned Error\nChat: subprocess.TimeoutExpired: Command \'[\'hermes\', \'Geheimplan\']\' timed out\n/api/stand [Errno 104] reset\nTraceback (most recent call last):\n  File "C:\\Users\\erika\\x.py", line 12, in lesen\n    d = json.loads(text)\n        ~~~~^^^^^\n  File "y.py", line 3, in <module>\n    lies()\nKeyError: \'sprache\'\nTraceback (most recent call last):\n  File "y.py", line 3, in lies\n    lies()\nGeheimplan mitten im Traceback, Error\n    noch Geheimplan\njson.decoder.JSONDecodeError: Geheimplan nach dem Abbruch\n', encoding="utf-8"); (L.HERMES / "logs/errors.log").write_text("2026-12-29 18:00:31,489 ERROR tui_gateway.ws: ws ready frame send failed peer=10.0.0.7:5\n2026-12-29 18:00:31,489 WARNING a.b: Geheimplan\nfreier Geheimplan ERROR x\n2026-12-29 18:00:32,489 ERROR a.b: could not send “Geheimplan” to 'Geheimplan b' {'t': 'Geheimplan'}\nopenai.APITimeoutError: Geheimplan\n", encoding="utf-8")
Z = {x["id"]: x["text"] for x in I.problem("5.19", L.HIER, L.HERMES, {}, 8)}
p("Nur sicher erkannte Fehlerzeilen: Briefe mit und ohne Uhrzeit, mehrzeiliger Text, Dateinamen und Nachrichten bleiben draußen", "Geheimplan" not in Z["fehler"] + Z["hermes_fehler"] and "Leo" not in Z["fehler"], Z)
p("Echte Fehler bleiben lesbar", "State: [WinError 10053]" in Z["fehler"] and "line 12, in lesen" in Z["fehler"] and "KeyError: 'sprache'" in Z["fehler"] and "~~" not in Z["fehler"] and "ws ready frame send failed" in Z["hermes_fehler"], Z)
p("harmlose Fehler bleiben lesbar", I.sauber("ValueError: Antwort: leer, 3 von 5\n  File x.py, line 12, in lesen") == "ValueError: Antwort: leer, 3 von 5\n  File x.py, line 12, in lesen" and "5.19" in T["version"]["text"], I.sauber("ValueError: Antwort: leer, 3 von 5"))
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
