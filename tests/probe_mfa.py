"""Prüft die abschaltbare MFA. Nur mit einer Wegwerf-Kopie des Dashboards ohne login.json starten: python -I probe_mfa.py <Ordner>"""
import http.client, json, re, sys, tempfile, threading, time, urllib.parse
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import language as sprache; sprache.einschalten("de")
import login as a, dashboard as L
weg = Path(tempfile.mkdtemp()); a.DATEI = weg / "login.json"; a.PROTOKOLL = weg / "logins.log"; a.RUNDEN = 1000
srv = L.Server(("127.0.0.1", 0), None); srv.server_close(); PORT = srv.server_address[1]
class Attrappe:
    def __getattr__(s, _): return s
    def __call__(s, *_): return {}
srv = L.Server(("127.0.0.1", PORT), L.handler(Attrappe(), PORT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
H = f"localhost:{PORT}"; n = [0, 0]
def pr(was, gut): n[not gut] += 1; print("ok  " if gut else "FEHL", was)
def hol(pfad, daten=None, k=None, ip="127.0.0.1", origin=None):
    c = http.client.HTTPConnection("127.0.0.1", PORT, source_address=(ip, 0), timeout=60); kopf = {"Host": H}
    if k: kopf["Cookie"] = "it_dashboard_session=" + k
    if daten is not None: kopf.update({"Origin": origin or "http://" + H, "Content-Type": "application/x-www-form-urlencoded"})
    c.request("GET" if daten is None else "POST", pfad, None if daten is None else urllib.parse.urlencode(daten), kopf)
    r = c.getresponse(); t = r.read().decode("utf-8", "replace")
    return r.status, t, r.getheader("Location"), (re.search("it_dashboard_session=([^;]*)", r.getheader("Set-Cookie") or "") or [0, ""])[1]
frei = lambda: json.loads(a.DATEI.read_text())
def code(s):
    """Ein Code, der noch nicht benutzt ist; der Zähler wird dafür zurückgestellt."""
    d = frei() if a.DATEI.exists() else None
    if d and d.get("totp"): d["totp"]["letzter"] = 0; a._schreiben(d)
    return a._totp(s, int(time.time() // 30))
drin = lambda k: hol("/zugang", k=k)[0] == 200
an = lambda pw, c=None, **x: hol("/anmelden", {"passwort": pw, **({"code": c} if c is not None else {})}, **x)
PW = "Pruefpasswort-1"
def anfang():
    r = hol("/einrichtung", {"tun": "passwort", "passwort": PW, "wiederholung": PW}); k = re.search('name="kennung" value="([^"]+)', r[1])[1]
    return r, k, a.VORGEMERKT[k]["schluessel"]
# Einrichtung ohne Code
r, k, s = anfang()
pr("Einrichtung bietet beides an", "Ohne Code fortfahren" in r[1] and 'class="qr"' in r[1])
pr("falsche Kennung legt nichts an", hol("/einrichtung", {"tun": "ohne", "kennung": "x"})[0] == 400 and not a.DATEI.exists())
pr("fremde Webseite legt nichts an", hol("/einrichtung", {"tun": "ohne", "kennung": k}, origin="http://boese.example")[0] == 403 and not a.DATEI.exists())
pr("fremdes Gerät legt nichts an", hol("/einrichtung", {"tun": "ohne", "kennung": k}, ip="127.0.0.2")[0] == 401 and not a.DATEI.exists())
r = hol("/einrichtung", {"tun": "ohne", "kennung": k}); k1 = r[3]
pr("übersprungener Schritt steht im Protokoll", "Zugang eingerichtet (ohne Code)" in a.PROTOKOLL.read_text(encoding="utf-8")); pr("ohne Code eingerichtet und angemeldet", r[0] == 303 and drin(k1) and frei()["mfa"] is False)
pr("Hinweis auch ohne verbundene App", "Code ist aus." in hol("/zugang", k=k1)[1]); pr("Einrichtung ist danach zu", hol("/einrichtung", {"tun": "ohne", "kennung": k})[2] == "/anmelden")
t = hol("/anmelden")[1]; pr("Anmeldeseite ohne Codefeld", 'name="code"' not in t and "Rettungscode" not in t)
pr("falsches Passwort abgelehnt", an("falsch")[0] == 401); pr("leeres Passwort abgelehnt", an("")[0] == 401)
pr("Passwort genügt", an(PW)[0] == 303)
pr("ohne App: Ausschalten und Einschalten per Code nicht möglich", all(hol("/zugang", {"tun": x, "passwort": PW, "code": "000000"}, k1)[0] == 400 for x in ("mfaan", "mfaaus")))
t = hol("/zugang", k=k1)[1]; pr("ohne App: Seite bietet Einschalten an", "Code bei der Anmeldung einschalten" in t and "Rettungscodes erneuern" not in t)
r = hol("/zugang", {"tun": "schluessel", "passwort": PW}, k1); k = re.search('name="kennung" value="([^"]+)', r[1])[1]; s = a.VORGEMERKT[k]["schluessel"]
pr("Weg ohne Code nur bei der Ersteinrichtung", "Ohne Code fortfahren" not in r[1])
r = hol("/zugang", {"tun": "code", "kennung": k, "code": code(s)}, k1); C = re.findall("<li>([0-9A-F]{4}-[0-9A-F]{4})", r[1]); k2 = r[3]
pr("App verbunden: zehn Rettungscodes, Code an", len(C) == 10 and frei()["mfa"] is True and drin(k2) and not drin(k1))
# Mit Code
pr("Anmeldeseite mit Codefeld", 'name="code"' in hol("/anmelden")[1])
pr("nur Passwort reicht nicht mehr", an(PW)[0] == 401 and an(PW, "")[0] == 401); pr("Passwort und Code", an(PW, code(s))[0] == 303)
pr("Rettungscode geht", hol("/anmelden?weg=1", {"passwort": PW, "rettung": C[0]})[0] == 303)
fremd = an(PW, code(s), ip="127.0.0.3")[3]
# Ausschalten
pr("Ausschalten ohne Anmeldung", hol("/zugang", {"tun": "mfaaus", "passwort": PW, "code": code(s)})[2] == "/anmelden" and a.mfa_an())
pr("Ausschalten von fremder Webseite", hol("/zugang", {"tun": "mfaaus", "passwort": PW, "code": code(s)}, k2, origin="http://boese.example")[0] == 403 and a.mfa_an())
pr("Ausschalten nur mit Passwort", hol("/zugang", {"tun": "mfaaus", "passwort": PW}, k2)[0] == 400 and a.mfa_an())
pr("Ausschalten mit falschem Passwort", hol("/zugang", {"tun": "mfaaus", "passwort": "falsch", "code": code(s)}, k2)[0] == 400 and a.mfa_an())
r = hol("/zugang", {"tun": "mfaaus", "passwort": PW, "code": code(s)}, k2)
pr("Ausschalten mit beidem, Sitzungen bleiben", r[0] == 200 and not a.mfa_an() and drin(k2) and drin(fremd))
pr("Schlüssel und Rettungscodes bleiben erhalten", frei()["totp"]["schluessel"] == s and len(frei()["codes"]) == 9)
pr("Passwort genügt", an(PW)[0] == 303); pr("falsches Passwort mit gültigem Code abgelehnt", an("falsch", code(s))[0] == 401)
pr("alte Rettungsseite verbraucht keinen Code", hol("/anmelden?weg=1", {"passwort": PW, "rettung": C[1]})[0] == 303 and len(frei()["codes"]) == 9)
pr("Seite zeigt: Code ist aus", "Code ist aus." in hol("/zugang", k=k2)[1])
# Einschalten
pr("Einschalten ohne gültigen Code", hol("/zugang", {"tun": "mfaan", "passwort": PW, "code": "000000"}, k2)[0] == 400 and not a.mfa_an())
r = hol("/zugang", {"tun": "mfaan", "passwort": PW, "code": code(s)}, k2)
pr("Einschalten: andere Geräte sind draußen", r[0] == 200 and a.mfa_an() and drin(r[3]) and not drin(fremd)); pr("Hinweis ist wieder weg", "Code ist aus." not in hol("/zugang", k=r[3])[1]); pr("Code wieder nötig", an(PW)[0] == 401 and an(PW, code(s))[0] == 303)
# Alte und kaputte Dateien
d = frei(); d.pop("mfa"); a._schreiben(d); pr("Datei von 5.2 ohne Eintrag: Code bleibt Pflicht", a.mfa_an() and an(PW)[0] == 401 and an(PW, code(s))[0] == 303)
for w in (None, 0, "", "false", []):
    d = frei(); d["mfa"] = w; a._schreiben(d); pr(f"mfa = {w!r} schaltet nichts aus", a.mfa_an() and a.anmelden("127.0.0.8", PW)[0] is False)
    a.FEHLER.clear()
a.DATEI.write_text("{kaputt"); pr("kaputte Datei: niemand kommt herein", an(PW)[0] == 401 and "beschädigt" in hol("/anmelden")[1])
# Bremse ohne Code
a.DATEI.unlink(); a.FEHLER.clear(); r, k, s = anfang(); hol("/einrichtung", {"tun": "ohne", "kennung": k})
for _ in range(5): r = an("falsch", ip="127.0.0.9")
pr("Sperre nach fünf Fehlversuchen, auch mit richtigem Passwort", r[0] == 429 and an(PW, ip="127.0.0.9")[0] == 429 and an(PW)[0] == 303)
p = a.PROTOKOLL.read_text(encoding="utf-8"); pr("Protokoll nennt Umschalten und „ohne Code“", all(x in p for x in ("Code bei der Anmeldung ausgeschaltet", "Code bei der Anmeldung eingeschaltet", "Anmeldung ok (ohne Code)", "Umschalten fehlgeschlagen")))
pr("Protokoll ohne Geheimnisse", PW not in p and s not in p)
print(f"{n[0]} von {sum(n)}"); sys.exit(n[1] > 0)
