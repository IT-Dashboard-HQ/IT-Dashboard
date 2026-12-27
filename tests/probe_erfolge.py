"""Prüft die Erfolge (Dashboard 5.1). Läuft ohne Hermes, nur in einem Temp-Ordner."""
import json, re, sys, tempfile
from datetime import date, datetime, timedelta
from pathlib import Path
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard"))
import language as sprache; sprache.einschalten("de")
import achievements as E, dashboard as L
ok = n = 0
def p(was, gut):
    global ok, n; n += 1; ok += bool(gut); print("OK  " if gut else "FEHLER", was)
K = [e[0] for e in E.ERFOLGE]; J = datetime(2026, 12, 24, 20); T = ["default", "security", "pc", "docs", "onprem", "cloud"]
p("30 Erfolge, 6 Bilder mit je 5, alle Kennungen verschieden", len(K) == 30 == len(set(K)) and all(sum(e[1] == b[0] for e in E.ERFOLGE) == 5 for b in E.BILDER))
p("Name, Aufgabe und Spruch überall gefüllt", all(e[2] and e[3] and e[4] for e in E.ERFOLGE))
def lage(**x): return {"firma": {"beginn": "2026-12-22", "fertig": []}, "team": T, "entscheidungen": [], "akten": [], "zweifaktor": 0, "offen": 3, "verlauf": [], "sicherung": None, "berichte": 0, **x}
da = lambda l: {k for k, (a, z) in E.rechnen(l, J).items() if a >= z}
F = lambda n, wer=("pc", "security"): {"beginn": "2026-12-22", "fertig": [{"nr": str(i), "wer": list(wer)} for i in range(n)]}
p("neue Installation: nichts erreicht, kein Fehler", da(lage()) == set()); p("ohne Firmenbeginn und Team kein Fehler", da(lage(firma={"beginn": None, "fertig": []}, team=[])) == set())
R = E.rechnen(lage(), J); p("jeder Erfolg wird gerechnet oder gemeldet, keiner doppelt", set(R) | E.GESPIELT | {"frueh", "fest"} == set(K) and not set(R) & E.GESPIELT)
for z, soll in ((0, set()), (1, {"bau1"}), (4, {"bau1"}), (10, {"bau1", "bau5", "bau10"}), (50, {"bau1", "bau5", "bau10", "bau25", "bau50"})): p(f"{z} fertige Vorhaben", {k for k in da(lage(firma=F(z))) if k.startswith("bau")} == soll)
p("Rückfrage und Ablehnung", {"frage", "nein"} <= da(lage(entscheidungen=[{"art": "frage"}, {"art": "nein"}])) and not {"frage", "nein"} & da(lage(entscheidungen=[{"art": "ja"}])))
p("nachgebesserter Plan", "anlauf" in da(lage(akten=["Plan Fassung 2 (pc)"])) and "anlauf" not in da(lage(akten=["Plan Fassung 1 (pc)"])))
p("reiner Tisch zählt erst nach dem ersten Vorhaben", "tisch" not in da(lage(offen=0)) and "tisch" in da(lage(offen=0, firma=F(1))))
p("Team: alle dabei, 3, 8, je 15", "alle" in da(lage(firma=F(1, T))) and "alle" not in da(lage(firma=F(1))) and "geselle" in da(lage(firma=F(3))) and "meister" in da(lage(firma=F(8))) and "altmeister" not in da(lage(firma=F(15))) and "altmeister" in da(lage(firma=F(15, T))))
p("sechs am selben Vorhaben, Doppelte zählen einmal", "haende" in da(lage(firma=F(1, T))) and "haende" not in da(lage(firma=F(1, ["pc"] * 9))))
V = lambda tage, aus=None, ab=0: [[(J - timedelta(days=d, hours=h)).timestamp(), {"pi": 0 if aus == (d, h) else 1}] for d in range(tage, ab - 1, -1) for h in range(18, -1, -6)]
p("ruhige Woche nach sieben Tagen", "ruhig" in da(lage(verlauf=V(7)))); p("sechs Tage reichen nicht", "ruhig" not in da(lage(verlauf=V(5)))); p("ein Ausfall zählt neu", E.ruhige_tage(V(7, (3, 6)), J) == 2)
p("Lücke im Messen zählt neu", E.ruhige_tage([x for x in V(7) if datetime.fromtimestamp(x[0]).date() != date(2026, 12, 21)], J) == 2); p("heute ein Ausfall: null", E.ruhige_tage(V(7, (0, 6)), J) == 0)
p("Gerät weg und wieder da", "wieder" in da(lage(verlauf=V(2, (1, 6))))); p("noch weg zählt nicht", not E.zurueck([[1, {"pi": 1}], [2, {"pi": 0}]]))
p("Sicherung: 6 Tage ja, 7 Tage nein", "schirm" in da(lage(sicherung="2026-12-18")) and "schirm" not in da(lage(sicherung="2026-12-17")))
p("Alter der Firma", "woche" in da(lage(firma={"beginn": "2026-12-17", "fertig": []})) and "woche" not in da(lage()) and "jahr" in da(lage(firma={"beginn": "2025-12-24", "fertig": []})))
p("Ostern 2025 bis 2028", [E.ostern(j) for j in (2025, 2026, 2027, 2028)] == [date(2025, 4, 20), date(2026, 4, 5), date(2027, 3, 28), date(2028, 4, 16)]); p("Feiertage", E.feiertag(date(2026, 12, 24)) and E.feiertag(date(2026, 4, 6)) and not E.feiertag(date(2026, 12, 23)))
D = Path(tempfile.mkdtemp()) / "achievements.json"; l = lage(firma=F(5)); M = lambda: E.Erfolge(D, lambda: l, L.json_schreiben); X = M(); S = X.stand()["erfolge"]; je = {e["id"]: e for e in S if e["id"]}
p("Stand: Erreichtes mit Spruch und Zeit, Offenes mit Fortschritt", je["bau5"]["spruch"] and je["bau5"]["seit"] and je["bau10"]["stand"] == 5 and je["bau10"]["ziel"] == 10)
p("Geheime verraten weder Kennung noch Namen noch Aufgabe", sum(e["name"] == "Geheim" and e["id"] is None for e in S) == 4 and not any(w in json.dumps(S, ensure_ascii=False) for w in ("gestreichelt", "Feiertag vorbei", "ausgesucht")))
p("Datei enthält nur Kennung und Tag, keine Uhrzeit", all(k in K and isinstance(z, int) and datetime.fromtimestamp(z).strftime("%H%M%S") == "000000" for k, z in json.loads(D.read_text()).items()))
l = lage(); X.geprueft = 0; p("Erreichtes bleibt, auch wenn die Zahl sinkt", any(e["id"] == "bau5" and e["seit"] for e in X.stand()["erfolge"])); p("und nach einem Neustart", M().da == X.da)
p("Seite darf nur Spiel-Erfolge melden", X.melden({"id": "bau50"})["fehler"] and X.melden({"id": "frueh"})["fehler"] and X.melden({"id": ["x"]} if False else {"id": None})["fehler"] and "bau50" not in X.da); a = X.melden({"id": "kater"}); p("Kater: neu, beim zweiten Mal nicht", a == {"fehler": None, "neu": ["kater"]} and X.melden({"id": "kater"})["neu"] == [])
D.write_text("[1]"); p("kaputte Datei: kein Absturz", M().da == {}); D.write_text('{"bau1": 5, "fremd": 1}'); p("fremde Kennungen fallen weg", M().da == {"bau1": 5.0})
q = Path(L.__file__).read_text(encoding="utf-8"); g, h = q.index('return self.antwort(401, b\'{"fehler":"Login missing"}\''), q.index('"/api/erfolg": '); p("beide Wege stehen hinter der Anmeldung, Melden zusätzlich hinter dem eigenen Kopf", g < h and q.index('self.headers.get("X-Dashboard") != "1"') < h and q.count("erfolge.stand") == 1)
print(f"\n{ok} von {n} in Ordnung"); sys.exit(ok != n)
