"""Prüft das Update aus dem Dashboard, vom Fund auf GitHub bis zur neuen laufenden Version. GitHub ist nachgestellt, Dashboard und update.py sind echt.
Aufruf: python3 tests/test_aktuell.py      dauert rund eine Minute"""
import hashlib, io, json, os, re, shutil, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request, zipfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(REPO / "tools"), str(REPO / "it-dashboard")]; sys.dont_write_bytecode = True
import release, team, update
update.signature.SCHLUESSEL = (release.sign.oeffentlich(release.PROBE).hex(),)  # Testpakete, siehe tools/release.py
n = [0, 0]
def ok(was, gut, dazu=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else dazu)
def fehler(f, *a):
    try: f(*a)
    except update.Fehler: return True
    return False
JETZT = re.search(r'^VERSION = "([^"]+)"', (REPO / "it-dashboard/dashboard.py").read_text(encoding="utf-8"), re.M)[1]; T = Path(tempfile.mkdtemp())
def paket(version, aendern=None):
    z = release.bauen(T / "pakete", version)
    if aendern:
        q = zipfile.ZipFile(z); alle = {i: q.read(i) for i in q.namelist()}; q.close(); aendern(alle); p = json.loads(alle["it-dashboard/package-info.json"])
        p["dateien"] = {k: hashlib.sha256(v).hexdigest() for k, v in alle.items() if k != "it-dashboard/package-info.json"}; alle["it-dashboard/package-info.json"] = json.dumps(p).encode()
        with zipfile.ZipFile(z, "w") as q:
            for k, v in alle.items(): q.writestr(k, v)
        release.sign.siegeln(z, release.PROBE)
    return z.read_bytes()
P = update.PROJEKT
def github(version, daten, **mehr):
    a = {"name": f"it-dashboard-{version}.zip", "size": len(daten), "digest": "sha256:" + hashlib.sha256(daten).hexdigest(), "browser_download_url": f"https://github.com/{P}/releases/download/v{version}/it-dashboard-{version}.zip", **mehr.pop("datei", {})}
    log = f"# x\n\n## [Unreleased]\n\n- geheim\n\n## [{version}] - 2027-01-02\n\n### Before you update\nNothing **special**\n\n### Added\n- `A` <img src=x onerror=alert(1)>\n- [B](https://x)\n\n## [{JETZT}] - 2026-12-27\n\n- alt\n\n<!-- Vorlage\n\n## [{version}] - YYYY-MM-DD\n\n### Removed\n- nichts\n-->\n"
    return {f"https://api.github.com/repos/{P}/releases/latest": json.dumps({"tag_name": "v" + version, "assets": [a], **mehr}).encode(), a["browser_download_url"]: daten,
            f"https://raw.githubusercontent.com/{P}/v{version}/CHANGELOG.md": log.encode(), f"https://raw.githubusercontent.com/{P}/v{version}/CHANGELOG.de.md": log.encode()}

# Was angenommen wird und was nicht
update.HIER = T / "leer"; update.HIER.mkdir(); echt = update.hole
def netz(d): update.hole = lambda adresse, grenze, frist=15: d[adresse]
N = paket("9.1.0"); netz(github("9.1.0", N)); a = update.neueste()
ok("findet die neue Version", a["version"] == "9.1.0"); ok("lädt und prüft sie", update.laden(a).read_bytes() == N)
for was, d in (("Prüfsumme fehlt", github("9.1.0", N, datei={"digest": None})), ("fremde Adresse", github("9.1.0", N, datei={"browser_download_url": "https://example.com/it-dashboard-9.1.0.zip"})), ("Vorabversion", github("9.1.0", N, prerelease=True)), ("Entwurf", github("9.1.0", N, draft=True)), ("Datei heißt anders", github("9.1.0", N, datei={"name": "x.zip"})), ("Version mit Zusatz", github("9.1.0", N, tag_name="v9.1.0/../x")), ("kein JSON", {f"https://api.github.com/repos/{P}/releases/latest": b"<html>"})):
    netz(d); ok("abgelehnt: " + was, fehler(update.neueste))
netz({a["adresse"]: N[:-1] + b"x"}); ok("abgelehnt: Datei passt nicht zur Prüfsumme", fehler(update.laden, a)); falsch = paket("9.2.0"); netz({a["adresse"]: falsch}); ok("abgelehnt: andere Version in der Datei", fehler(update.laden, {**a, "groesse": len(falsch), "summe": hashlib.sha256(falsch).hexdigest()}))
netz(github("9.1.0", N)); w = update.neues("9.1.0", JETZT); ok("Neuerungen nur seit der eigenen Version, ohne Unveröffentlichtes", [v["version"] for v in w] == ["9.1.0"] and [t["titel"] for t in w[0]["teile"]] == ["Before you update", "Added"] and w[0]["teile"][0]["punkte"] == ["Nothing special"] and w[0]["teile"][1]["punkte"][1] == "B", w)
update.hole = echt
for x, soll in (("https://github.com/a", 1), ("https://objects.githubusercontent.com/a", 1), ("http://github.com/a", 0), ("https://github.com.evil.example/a", 0), ("https://evilgithubusercontent.com/a", 0), ("https://github.com:8443/a", 0), ("file:///etc/passwd", 0)): ok(f"Adresse {x}: {'ja' if soll else 'nein'}", update.erlaubte_adresse(x) == bool(soll))

# Die Nachricht nach dem Update gehört zu der Version, die wirklich läuft
import dashboard
dashboard.HIER = T / "leer"; A = dashboard.Aktualisierung()
def notiz(stand, von, nach): (T / "leer" / update.STATUS).write_text(json.dumps({"stand": stand, "von": von, "nach": nach, "zeit": time.time()})); return A.stand()["ergebnis"]
ok("Nachricht: gerade eingespielt", notiz("gut", "0.1.0", JETZT)); ok("keine von einem früheren Update", notiz("gut", "0.0.9", "0.1.0") is None); ok("Nachricht: zurückgeholt", notiz("zurueck", JETZT, "9.9.9")); ok("keine, wenn es danach doch geklappt hat", notiz("zurueck", "0.1.0", JETZT) is None)

# Ein ganzer Durchlauf
def frei():
    with socket.socket() as s: s.bind(("127.0.0.1", 0)); return s.getsockname()[1]
def rolle(k, o=None): return json.loads(team.vorlage("de", "roles.json", o))[k]
def einrichten(name):
    H = T / name; D = H / "it-dashboard"; zipfile.ZipFile(io.BytesIO(paket(JETZT))).extractall(H); port = frei(); (D / "settings.json").write_text(json.dumps({"port": port, "sprache": "de", "systeme": [{"id": "r", "name": "Mein Gerät", "art": "pi"}]}), encoding="utf-8")
    (D / "login.json").write_text('{"probe": 1}'); (H / "knowledge").mkdir(); team.HERMES, team.WISSEN = H, H / "knowledge"
    for k in team.ORDNUNG: (team.heim(k)).mkdir(parents=True, exist_ok=True); (team.heim(k) / "SOUL.md").write_text(team.seele("de", k, rolle(k)), encoding="utf-8")
    (team.heim("cloud") / "SOUL.md").write_text("Meine eigenen Anweisungen", encoding="utf-8"); return H, D, port
START = """import json, sys, base64; sys.path.insert(0, sys.argv[1]); d = {k: base64.b64decode(v) for k, v in json.load(open(sys.argv[2])).items()}
import language; language.einschalten(); import dashboard, update; update.hole = lambda a, g, f=15: d[a]
import time; warten = time.sleep; dashboard.time.sleep = lambda s: warten(min(s, 1)); sys.argv = ["dashboard.py"]; import login; login.vorhanden = lambda: True; login.sitzung_gueltig = lambda t: True; dashboard.main()"""
def anfrage(port, pfad, daten=None):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{pfad}", None if daten is None else json.dumps(daten).encode(), {"Content-Type": "application/json", "X-Dashboard": "1", "Origin": f"http://127.0.0.1:{port}", "Host": f"127.0.0.1:{port}"})
    try:
        with urllib.request.urlopen(r, timeout=30) as x: return json.loads(x.read())
    except urllib.error.HTTPError as f: return json.loads(f.read() or b"{}")
    except (OSError, ValueError): return {}
def warte(f, s=60):
    e = time.time() + s
    while time.time() < e:
        if x := f(): return x
        time.sleep(.3)
def lauf(name, aendern):
    import base64
    H, D, port = einrichten(name); neu = paket("9.1.0", aendern); (T / "netz.json").write_text(json.dumps({k: base64.b64encode(v).decode() for k, v in github("9.1.0", neu).items()}))
    p = subprocess.Popen([sys.executable, "-c", START, str(D), str(T / "netz.json")], cwd=str(D), env={**os.environ, "DASHBOARD_HERMES": str(H), "HERMES_HOME": str(H)}, stdout=open(T / f"{name}.log", "w"), stderr=subprocess.STDOUT)
    da = warte(lambda: anfrage(port, "/api/version").get("version") == JETZT); ok(f"{name}: alte Version läuft", da, (T / f"{name}.log").read_text()[-600:]); return H, D, port, p
def neue_anweisung(alle):
    for s in ("en", "de"): k = f"it-dashboard/templates/{s}/agent.md"; alle[k] += b"\nNeue Regel.\n"
H, D, port, p = lauf("gut", neue_anweisung)
ok("Suche findet sie", anfrage(port, "/api/update-suchen", {}).get("version") == "9.1.0"); e = anfrage(port, "/api/update"); ok("Einzelheiten", e.get("version") == "9.1.0" and e["neues"][0]["version"] == "9.1.0" and e["eigene"] == [], e)
ok("Andere Version als gezeigt: abgelehnt", anfrage(port, "/api/update", {"version": "9.0.0"}).get("fehler")); r = anfrage(port, "/api/update", {"version": "9.1.0"}); ok("Klick wird angenommen", r.get("fehler") is None and r, r)
ok("Neue Version läuft von selbst", warte(lambda: anfrage(port, "/api/version").get("version") == "9.1.0", 90), (D / "dashboard.log").read_text()[-800:] if (D / "dashboard.log").exists() else ""); ok("Alte Instanz ist beendet", warte(lambda: p.poll() is not None, 5))
ok("Status gut", warte(lambda: update.json_lesen(D / update.STATUS, {}).get("stand") == "gut", 20)); s = json.loads((D / "settings.json").read_text(encoding="utf-8")); ok("Einstellungen, Geräte und Zugang unberührt", s["port"] == port and s["systeme"][0]["name"] == "Mein Gerät" and (D / "login.json").read_text() == '{"probe": 1}')
fertig = lambda: list((D / "backup").glob("update-*/anweisungen.json"))
ok("Anweisungen angepasst", warte(fertig, 45)); time.sleep(.5); seele = lambda k: (team.heim(k) / "SOUL.md").read_text(encoding="utf-8")
ok("Wer die mitgelieferten hatte, hat die neuen", all("Neue Regel." in seele(k) for k in team.ORDNUNG if k not in ("default", "cloud"))); ok("Eigene Anweisungen bleiben", seele("cloud") == "Meine eigenen Anweisungen"); z = json.loads(fertig()[0].read_text()); ok("und das wird gesagt", z["eigene"] == ["cloud"] and len(z["erneuert"]) == 6, z)
(team.heim("pc") / "SOUL.md").write_text(seele("pc") + "Zusatz", encoding="utf-8"); subprocess.run([sys.executable, "-I", str(D / "update.py"), "--undo", "--yes", "--no-start"], env={**os.environ, "DASHBOARD_HERMES": str(H)}, capture_output=True)
ok("Zurück: alte Version, alte Anweisungen, spätere eigene Änderungen bleiben", f'VERSION = "{JETZT}"' in (D / "dashboard.py").read_text(encoding="utf-8") and "Neue Regel." not in seele("docs") and seele("pc").endswith("Zusatz"))
subprocess.run(["pkill", "-f", str(D)])
def kaputt(alle): alle["it-dashboard/dashboard.py"] = alle["it-dashboard/dashboard.py"].replace(b"def main():", b"def main():\n    raise SystemExit(1)\n\n\ndef alt():", 1)
H, D, port, p = lauf("kaputt", kaputt); u = (D / "update.py"); u.write_text(u.read_text(encoding="utf-8").replace("120 if seite else 60", "8"), encoding="utf-8"); anfrage(port, "/api/update-suchen", {}); anfrage(port, "/api/update", {"version": "9.1.0"})
ok("Neue startet nicht: alte Version kommt von selbst wieder", warte(lambda: p.poll() is not None and anfrage(port, "/api/version").get("version") == JETZT, 90)); ok("Status zurueck", update.json_lesen(D / update.STATUS, {}).get("stand") == "zurueck"); ok("Anweisungen unberührt", "Neue Regel." not in seele("pc"))
subprocess.run(["pkill", "-f", str(D)]); shutil.rmtree(T, ignore_errors=True); print(f"{n[0]} gut, {n[1]} schlecht"); sys.exit(bool(n[1]))
