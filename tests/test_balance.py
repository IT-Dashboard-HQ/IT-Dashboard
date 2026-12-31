"""Prüft die Anzeige des Guthabens bei Nous. Fragt nichts im Netz ab. Läuft auf Englisch und auf Deutsch. Aufruf: python -I tests/test_balance.py"""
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
G = L.guthaben; D = L.HIER / "balance.json"
konto = lambda z=None, abo=None, an=True: O(logged_in=an, email="erika@example.com", org_name="Firma", user_id="u1", paid_service_access_info=z and O(**z), subscription=abo and O(**abo))
e = G.auswerten(konto({"purchased_credits_remaining": 12.345, "subscription_credits_remaining": 3.0, "total_usable_credits": 15.345}))
p("Betrag, Abo und Aufgeladenes", e == {"betrag": 15.35, "gekauft": 12.35, "abo": 3.0} or e == {"betrag": 15.35, "gekauft": 12.34, "abo": 3.0} or abs(e["betrag"] - 15.345) < .01, e)
p("Name, Mailadresse und Kennung bleiben draußen", set(e) == {"betrag", "gekauft", "abo"})
p("ohne Gesamtbetrag wird addiert", G.auswerten(konto({"purchased_credits_remaining": 4}, {"credits_remaining": 1.5}))["betrag"] == 5.5)
p("nicht angemeldet, kein Konto, kein Betrag: ehrlicher Satz statt null", all("fehler" in G.auswerten(k) for k in (None, konto(an=False), konto(), konto({"total_usable_credits": float("nan")}), konto({"total_usable_credits": True}))))
tag = lambda k: (datetime.fromtimestamp(J) - timedelta(days=k)).strftime("%Y-%m-%d"); T = {tag(k): {"pc": 1.0, "default": 1.0} for k in range(1, 6)} | {tag(0): {"pc": 50.0}}
p("Reichweite aus dem Schnitt der letzten Tage, heute zählt nicht mit", G.reichweite(20, T, J) == 10.0); p("unter drei Tagen mit Kosten kein Urteil", G.reichweite(20, {tag(1): {"pc": 1}, tag(2): {"pc": 1}}, J) is None); p("Tage ohne Arbeit verfälschen nichts", G.reichweite(10, {tag(1): {"pc": 2}, tag(4): {"pc": 2}, tag(6): {"pc": 2}}, J) == 5.0)
antwort = [{"betrag": 40.0, "gekauft": 40.0, "abo": 0}]; K = G.Guthaben(D, L.json_schreiben, lambda: antwort[0], lambda: True)
p("vor der ersten Abfrage: kein Betrag, keine Warnung", K.stand(T, J)["betrag"] is None and K.stand(T, J)["stufe"] == ""); K.holen(J); s = K.stand(T, J); p("genug da: keine Warnung", s["betrag"] == 40 and s["reicht"] == 20.0 and s["stufe"] == "" and not s["alt"], s)
for b, r, w in ((9.0, "", "nur geschätzt knapp, noch kein Hinweis"), (4.0, "knapp", "unter fünf Dollar"), (0, "leer", "aufgebraucht"), (-1, "leer", "im Minus")): antwort[0] = {"betrag": b}; K.holen(J); p(f"Warnung: {w}", K.stand(T, J)["stufe"] == r, K.stand(T, J))
antwort[0] = {"betrag": 4.0}; K.holen(J); p("unter fünf Dollar warnt auch ohne Vergleich", K.stand({}, J)["stufe"] == "knapp"); antwort[0] = {"fehler": "Nous war nicht erreichbar."}; K.holen(J + 60); s = K.stand(T, J + 60); p("Abfrage klappt nicht: der letzte Betrag bleibt stehen, mit Grund", s["betrag"] == 4.0 and "nicht erreichbar" in s["grund"], s)
s = K.stand(T, J + 9000); p("nach zwei Stunden gilt er als alt und warnt nicht mehr", s["alt"] and s["stufe"] == "", s); p("übersteht einen Neustart", G.Guthaben(D, L.json_schreiben, None, None).stand(T, J)["betrag"] == 4.0)
for kaputt in ("kaputt", "[]", '{"betrag": "x", "zeit": 1}', '{"betrag": 1}'): D.write_text(kaputt); p(f"kaputte Datei stört nicht: {kaputt}", G.Guthaben(D, L.json_schreiben, None, None).wert is None)
for schlecht in ({}, {"betrag": "12"}, {"betrag": float("inf")}): antwort[0] = schlecht; K.wert = None; p("unbrauchbare Antwort wird nicht gezeigt", not K.holen(J) and K.stand(T, J)["betrag"] is None)
# Gemessen statt geschätzt
def reihe(*B, h=6):
    x = [{}]; V = G.Guthaben(Path(tempfile.mkdtemp()) / "v.json", L.json_schreiben, lambda: x[0], lambda: True); A = J - (len(B) - 1) * h * 3600
    for i, b in enumerate(B): x[0] = {"betrag": b}; V.holen(A + i * h * 3600)
    return V, V.stand(T, J)
V, s = reihe(20, 19.5, 19, 18.5, 18); p("nach einem Tag zählt, was Nous abgebucht hat", s["gemessen"] and s["reicht"] == 9.0 and s["stufe"] == "", s); p("davor gilt die Schätzung, ohne Hinweis", (lambda s: not s["gemessen"] and s["stufe"] == "" and s["reicht"])(reihe(20, 8)[1]))
s = reihe(30, 25, 20, 15, 10)[1]; p("gemessen unter drei Tagen: Hinweis", s["reicht"] == .5 and s["stufe"] == "knapp", s); s = reihe(10, 9, 30, 29, 28)[1]; p("Aufladen zählt nicht als Verbrauch", s["reicht"] == 9.3 and s["stufe"] == "", s)
s = reihe(10, 10, 10, 10, 10)[1]; p("nichts abgebucht: keine Division durch null, Schätzung bleibt", not s["gemessen"] and s["stufe"] == "", s); p("der Verlauf verlässt die Datei nicht", "verlauf" not in s); p("der Verlauf übersteht einen Neustart", G.Guthaben(V.datei, L.json_schreiben, None, None).stand(T, J)["reicht"] == 9.0)
V, s = reihe(*[50 - i * .01 for i in range(900)], h=.5); p("er bleibt klein: acht Tage, höchstens alle zwei Stunden", len(V.wert["verlauf"]) <= 97 and V.wert["verlauf"][0][0] > J - 9 * 86400, len(V.wert["verlauf"])); D.write_text('{"betrag": 9, "zeit": %f, "verlauf": [1, "x", [1], [null, 2]]}' % J); p("kaputter Verlauf stört nicht", G.Guthaben(D, L.json_schreiben, None, None).stand(T, J)["betrag"] == 9)
D.write_text('{"betrag": 17.73, "gekauft": 17.73, "abo": 0.0, "zeit": %f, "tag": "2026-12-30", "heute": 1}' % J); s = G.Guthaben(D, L.json_schreiben, None, None).stand(T, J); p("Datei aus 5.26 passt weiter", s["betrag"] == 17.73 and s["stufe"] == "", s)
# Auflagen von Security und Compliance: Tageskappe, Pause nach Fehlern, Ausschalter, Logzeile
log = []; an = [True]; antwort[0] = {"betrag": 7.77}; Q = Path(tempfile.mkdtemp()) / "g.json"; neu = lambda: G.Guthaben(Q, L.json_schreiben, lambda: antwort[0], lambda: True, lambda: an[0], log.append); M = neu(); Mittag = datetime(2026, 12, 30, 12).timestamp()
z = 0
while M.darf(Mittag): M.holen(Mittag); z += 1
p("höchstens 48 Abfragen am Tag", z == 48, z); p("ein Neustart setzt den Zähler nicht zurück", not neu().darf(Mittag)); p("am nächsten Tag geht es weiter", M.darf(Mittag + 86400)); p("eine Logzeile je Abfrage, ohne Betrag", len(log) == 48 and "48 of 48" in log[-1] and not any("7,77" in x or "7.77" in x for x in log))
antwort[0] = {"fehler": "x"}; z = 0
while M.darf(Mittag + 86400): M.holen(Mittag + 86400); z += 1
p("nach sechs Fehlern hintereinander Pause bis morgen", z == 6 and "until tomorrow" in log[-1], (z, log[-1])); p("danach wieder", M.darf(Mittag + 2 * 86400))
an[0] = False; p("ausgeschaltet: keine Abfrage, kein Betrag, keine Warnung", not M.darf(Mittag + 2 * 86400) and M.stand(T, J)["betrag"] is None and M.stand(T, J)["stufe"] == "" and M.stand(T, J)["grund"] == ""); M.vergessen(); p("und der letzte Betrag bleibt nicht liegen", not Q.exists() and M.wert is None)
# Der echte Weg über ein eigenes Programm, mit einem nachgebauten Hermes
H = Path(tempfile.mkdtemp()); P = H / "hermes-agent" / "hermes_cli"; P.mkdir(parents=True); (P / "__init__.py").write_text(""); (P.parent / "hermes_bootstrap.py").write_text("print('Lärm beim Laden')", encoding="utf-8")
def hermes(t): (P / "nous_account.py").write_text(t, encoding="utf-8"); return G.fragen(sys.executable, Path(L.__file__).parent, H, 0)
p("eigenes Programm: nur Zahlen kommen zurück", hermes("from types import SimpleNamespace as O\ndef stored_token_account_info(): return O(logged_in=True, email='erika@example.com', paid_service_access_info=O(total_usable_credits=7.5), subscription=None)") == {"betrag": 7.5, "gekauft": None, "abo": None})
e = hermes("def stored_token_account_info(): raise RuntimeError('Bearer abc123geheim')"); p("Fehler: nur die Art, kein Inhalt", "RuntimeError" in e["fehler"] and "geheim" not in json.dumps(e), e); p("ältere Hermes-Version: klarer Satz", Z("Hermes-Version", "Hermes version") in hermes("x = 1")["fehler"]); p("kein Python: klarer Satz", Z("nicht geantwortet", "did not answer") in G.fragen("gibtsnicht", H, H, 0)["fehler"])
roh = (Path(L.__file__).parent / "balance.py").read_text(encoding="utf-8"); p("erneuert die Anmeldung nicht und öffnet keine Zugangsdatei", "stored_token_account_info" in roh and not re.search(r"auth\.json|force_fresh|\.env\b", roh))
if not DE:
    import subprocess
    r = subprocess.run([sys.executable, "-I", __file__, "de"], capture_output=True, text=True, encoding="utf-8"); p("dasselbe auf Deutsch", r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:])
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
