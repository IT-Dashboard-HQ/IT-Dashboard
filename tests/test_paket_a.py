"""Neutrale Vorgaben, gleichzeitige Prüfung, „wartet“, Einstellungen des Telegram-Plugins. Aufruf: python -I tests/test_paket_a.py"""
import importlib.util, json, re, shutil, sys, tempfile, time
from pathlib import Path
W = Path(__file__).resolve().parents[1]; T = Path(tempfile.mkdtemp()); shutil.copytree(W / "it-dashboard", T / "it-dashboard", ignore=shutil.ignore_patterns("node_modules", "__pycache__")); sys.path.insert(0, str(T / "it-dashboard"))
import dashboard as L
n = [0, 0]
def pr(was, gut, x=""): n[not gut] += 1; print("ok  " if gut else "FEHL", was, "" if gut else x)
# nichts Persönliches
EIGEN = Path(__file__).with_name("privat.txt")  # eigene Namen, Adressen und Gerätenamen als Muster, eines je Zeile. Steht in .gitignore
MUSTER = re.compile("|".join([r"[A-Z]:\\Users\\(?!you\b|max\b|name\b|me\b|<)\w+", *(EIGEN.read_text(encoding="utf-8").split("\n") if EIGEN.exists() else [])]).strip("|"), re.I)
funde = [(str(p.relative_to(W)), m.group(0)) for p in W.rglob("*") if p.is_file() and p.suffix in (".py", ".js", ".md", ".cmd", ".html", ".yaml", ".yml", ".css", ".json") and "node_modules" not in p.parts and "__pycache__" not in p.parts and ".git" not in p.parts and p.name != Path(__file__).name for m in MUSTER.finditer(p.read_text(encoding="utf-8", errors="replace"))]
pr("nichts Persönliches im Repo", not funde, sorted(set(funde))[:12])
# Router finden
DE = "===\r\nIPv4-Routentabelle\r\nAktive Routen:\r\n     Netzwerkziel    Netzwerkmaske          Gateway    Schnittstelle Metrik\r\n          0.0.0.0          0.0.0.0      10.8.0.1       10.8.0.7     90\r\n          0.0.0.0          0.0.0.0    192.168.1.1     192.168.1.20     25\r\n===\r\n"
pr("Router aus der Routentabelle, kleinste Metrik gewinnt", L.gateway_aus(DE) == "192.168.1.1"); pr("ohne Route kein Router", L.gateway_aus("nichts") is None)
L.standardgateway = lambda: None; pr("ohne Router: nur Internet und Computer", [s["id"] for s in L.einstellungen()["systeme"]] == ["internet", "pc"])
L._router = (None, 0); rufe = []; L.standardgateway = lambda: (rufe.append(1), "192.168.1.1")[1]; (T / "it-dashboard/settings.json").write_text(json.dumps({"eigene": [{"id": "nas", "name": "NAS", "art": "server", "adresse": "192.168.1.5", "dienste": [{"name": "x", "port": 80}]}]}), encoding="utf-8")
pr("eigene Geräte kommen dazu", [s["id"] for s in L.einstellungen()["systeme"]] == ["internet", "router", "pc", "nas"])
L.einstellungen(); L.einstellungen(); pr("Router wird nur einmal gesucht", len(rufe) == 1, len(rufe))
# Sicherungsordner
pr("ohne Einstellung keine Sicherung", L.letzte_sicherung() is None); (T / "sich/2027-01-02").mkdir(parents=True); (T / "sich/2027-01-09").mkdir(); (T / "sich/alt").mkdir()
(T / "it-dashboard/settings.json").write_text(json.dumps({"sicherung": str(T / "sich")}), encoding="utf-8"); pr("jüngste Sicherung im eingestellten Ordner", L.letzte_sicherung() == "2027-01-09")
# gleichzeitig prüfen
def geraete(k): return [{"id": f"g{i}", "name": f"g{i}", "adresse": f"10.0.0.{i}", "dienste": [{"name": "x", "port": 80, "alle_sekunden": 30}]} for i in range(k)]
L.Wache.verbinden = staticmethod(lambda a, p: (time.sleep(.25), None)[1] if int(a.rsplit(".", 1)[1]) % 2 else 5.0)
w = L.Wache(geraete(40)); t = time.time(); w.runde(); d = time.time() - t
pr(f"40 Geräte, 20 davon weg: {d:.2f} s statt 5 s", d < 1.2); pr("Ergebnis je Gerät stimmt", all(w.online(f"g{i}") == (i % 2 == 0) for i in range(40)))
t = time.time(); w.runde(); pr("gleich danach ist nichts fällig", time.time() - t < .1)
w2 = L.Wache(geraete(2)); L.Wache.verbinden = staticmethod(lambda a, p: (setattr(w2, "systeme", w2.systeme[:1]) if a.endswith(".1") else None, 5.0)[1]); w2.runde(); pr("während der Prüfung entfernt: kein Eintrag bleibt", set(k for k, _ in w2.stand) == {"g0"})
# „wartet“
g = lambda t: L.wartet_auf_freigabe(t.lower(), t.split("·")[-1].strip().lower())
for t, soll in (("Titel · geprüft, wartet auf Freigabe des Geschäftsführers, Plan Fassung 2 liegt vor", True), ("Titel · freigegeben 24.12.2026 (Geschäftsführer) · Umsetzung jetzt, wartet auf die Einrichtung durch den Geschäftsführer", False), ("Titel · freigegeben · neue Fassung, wartet auf die neue Freigabe", True),
                ("Titel · wartet auf Entscheidung des Nutzers", True), ("Titel · wartet", True), ("Titel · nicht freigegeben · wartet", True), ("Titel · Freigabe des Geschäftsführers offen", True), ("Titel · in Arbeit", False), ("Titel · abgeschlossen", False)): pr(f"{soll!s:5} {t[:75]}", g(t) is soll)
# Plugin
def plugin(werte):
    H = Path(tempfile.mkdtemp()); (H / "plugins/telegram-decisions").mkdir(parents=True); (H / "it-dashboard").mkdir(); z = H / "plugins/telegram-decisions/decisions.py"; shutil.copy(W / "plugins/telegram-decisions/decisions.py", z)
    if werte is not None: (H / "it-dashboard/settings.json").write_text(werte if isinstance(werte, str) else json.dumps(werte), encoding="utf-8")
    s = importlib.util.spec_from_file_location("p", z); M = importlib.util.module_from_spec(s); s.loader.exec_module(M); return M, H
M, H = plugin(None); pr("Plugin findet seinen Hermes-Ordner selbst", M.HERMES == H and M.TOKEN == H / "it-dashboard/approval-token"); pr("ohne Einstellungen: Port 8790, kein Thema", (M.PORT, M.THEMA) == (8790, 0))
M, _ = plugin({"port": 8791, "telegram_thema": 44}); pr("Port und Thema aus den Einstellungen", (M.PORT, M.THEMA) == (8791, 44))
for x in ("kaputt", {"telegram_thema": "44"}, {"telegram_thema": -1}, {"telegram_thema": True}): M, _ = plugin(x); pr(f"Unsinn ({x}) gilt nicht", M.THEMA == 0)
print(f"{n[0]} von {sum(n)}"); sys.stdout.flush(); import os; os._exit(n[1] > 0)
