"""Prüft die Knöpfe unter „Projects“, den Hinweis auf Stillstand und erledigte Stände. Läuft auf Englisch und auf Deutsch. Aufruf: python -I tests/test_projects.py"""
import json, re, sys, tempfile, time
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as O
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard")); sys.dont_write_bytecode = True
DE = "de" in sys.argv[1:]; Z = lambda d, e: d if DE else e
import language; language.einschalten("de") if DE else None
import dashboard as L
L.HIER = Path(tempfile.mkdtemp()); L.HERMES = Path(tempfile.mkdtemp()); n = [0, 0]; J = time.time()
def p(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
W = L.HERMES / "knowledge/it-department"; W.mkdir(parents=True)
def art(k): (W / "changes.md").write_text(f"### CHG-2027-099 · Test · {k}\nDate: 2027-01-05\n", encoding="utf-8"); return L.aenderungen()[-1]["art"]
for k in ("closed 2027-01-06", "completed", "signed off by security 2027-01-06", "geschlossen 06.01.2027", "abgeschlossen"): p(f"„{k}“ ist fertig", art(k) == "fertig", art(k))
for k in ("not closed", "not yet closed", "disclosed to the team", "nicht geschlossen", "angeschlossen", "ausgeschlossen"): p(f"„{k}“ ist nicht fertig", art(k) != "fertig", art(k))
# Stillstand auch bei Freigaben des IT-Leiters
import hints as I
tag = lambda k: (datetime.fromtimestamp(J) - timedelta(days=k)).strftime("%Y-%m-%d"); ruhig = [{"zustand": "bereit", "letzte_zeit": J - 2000}]; still = lambda s, a="laeuft": I.stillstand([{"id": "CHG-2027-018", "art": a, "status": s, "titel": "Move the camera"}], [], ruhig, J)
p("vom IT-Leiter freigegeben, nichts passiert: Hinweis", len(still(f"approved {tag(1)}, execution running")) == 1); p("älter als drei Tage, nicht freigegeben, falsches Datum: ruhig", not still(f"approved {tag(5)}") and not still(f"not approved {tag(1)}") and not still("approved 2027-99-99"))
# Abschließen, stoppen, anstoßen
import project_actions as G
F = [k for k in (Z("Umgesetzt", "Done"), Z("Abnahme", "Sign-off"))]; FEHLT = Z(["Umsetzung", "Abnahme"], ["Execution", "Sign-off"])
hd = L.HIER / "project-actions.json"; hd.unlink(missing_ok=True); raus = []
def senden(text): raus.append(text); return {"fehler": None, "id": f"n{len(raus)}"}
def vh(sp="laeuft", nr="066", ab=False, id_=True, **f): return {"nr": nr, "id": f"CHG-2027-{nr}" if id_ else None, "titel": "Was ist neu", "status": "Umsetzung läuft", "spalte": sp, "abgenommen": ab, "felder": f or {F[0]: "nichts", F[1]: "open"}}
H = G.Handgriffe(hd, L.json_schreiben, senden); sicht = lambda *v: H.anheften([*v]); klick = lambda art, v, **k: H.tun({"nr": v["nr"], "art": art, "stand": G.stand(v), **k}, sicht(v))
r = klick("abschluss", vh()); p("Abschließen fragt nach, wenn laut Protokoll etwas fehlt, und verschickt nichts", r == {"fehler": None, "fehlt": FEHLT} and not raus and not H.liste, r)
r = klick("abschluss", vh(), trotzdem=True); p("mit „Trotzdem“ geht es raus und nennt, was fehlt", r["id"] == "n1" and Z("schließe ich ab", "is closed for me") in raus[0] and ", ".join(FEHLT) in raus[0], raus)
p("der Abschluss ist keine Freigabe", Z("nicht freigegeben und wird nicht umgesetzt", "not approved by this and will not be carried out") in raus[0]); p("sofort unter Erledigt", sicht(vh())[0]["spalte"] == "fertig"); p("nach einem Tag ohne Eintrag wieder da", (lambda v: v["spalte"] == "laeuft" and v["tat"]["alt"])(H.anheften([vh()], J + 90000)[0]))
p("zweimal dasselbe geht nicht", klick("abschluss", vh(), trotzdem=True)["fehler"]); H.weg("n1"); p("zurückgenommen: alles wie vorher", sicht(vh())[0]["spalte"] == "laeuft" and sicht(vh())[0]["tat"] is None and not H.liste)
r = klick("stopp", vh()); p("Stoppen: sofort geparkt, klare Ansage", sicht(vh())[0]["spalte"] == "ruht" and Z("nicht weiter daran", "no more work on it") in raus[-1] and Z("spielt nichts Neues ein", "install nothing new") in raus[-1]); p("dort kein Hinweis auf Stillstand", H.ruhig() == {"066"})
r = klick("weiter", vh()); p("Anstoßen nach dem Stoppen: der letzte Klick zählt", r["fehler"] is None and sicht(vh())[0]["spalte"] == "laeuft" and not H.ruhig()); p("Anstoßen ist keine Freigabe", Z("Das ist keine Freigabe", "This is not an approval") in raus[-1] and Z("legt mir den Antrag vor", "present the request to me") in raus[-1])
p("Anstoßen gilt eine halbe Stunde", H.anheften([vh()], J + 4000)[0]["tat"] is None)
v = sicht(vh(ab=True, nr="046", **{F[0]: "2026-12-25", F[1]: "ja"}))[0]; p("abgenommen und noch offen: wartet auf deinen Blick", v["spalte"] == "du" and v["blick"]); r = klick("abschluss", vh(ab=True, nr="046", **{F[0]: "2026-12-25", F[1]: "ja"})); p("dein Blick: ein Klick reicht", r["fehler"] is None and r.get("id"), r)
p("über einen offenen Antrag entscheidet nur die Mappe", all(klick(x, vh("du", nr="070"), trotzdem=True)["fehler"] for x in G.ARTEN)); p("Erledigtes, Unbekanntes und falsche Angaben: nein", klick("stopp", vh("fertig", nr="071"))["fehler"] and H.tun({"nr": "999", "art": "stopp"}, [])["fehler"] and klick("ja", vh(nr="072"))["fehler"])
p("Abschließen nur auf dem Stand, den du siehst", H.tun({"nr": "073", "art": "abschluss", "stand": "alt", "trotzdem": True}, sicht(vh(nr="073")))["fehler"])
H.merken("n3", "fehler"); H.senden = lambda t: {"fehler": "Hermes läuft gerade nicht."}; m = len(H.liste); p("Hermes aus: Fehler, nichts gemerkt", klick("stopp", vh(nr="074"))["fehler"].startswith("Hermes") and len(H.liste) == m)
H2 = G.Handgriffe(hd, L.json_schreiben, senden); p("übersteht einen Neustart, Unverschicktes gilt als nicht angekommen", len(H2.liste) == m and not any(e["status"] == "wartet" for e in H2.liste)); hd.write_text("kaputt"); p("kaputte Datei stört nicht", G.Handgriffe(hd, L.json_schreiben, senden).liste == [])
p("die eigenen Texte enthalten kein Freigabe-Wort, das der Auftragseingang sperren würde", not any(L.Briefkasten.FREIGABE.search(t) for t in raus), [t for t in raus if L.Briefkasten.FREIGABE.search(t)])
if not DE:
    import subprocess
    r = subprocess.run([sys.executable, "-I", __file__, "de"], capture_output=True, text=True, encoding="utf-8"); p("dasselbe auf Deutsch", r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:])
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
