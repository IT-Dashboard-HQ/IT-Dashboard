"""Der selbst gefundene Router darf erst Alarm auslösen, wenn er schon einmal geantwortet hat. Aufruf: python -I tests/test_router.py"""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "it-dashboard")); sys.dont_write_bytecode = True
import dashboard as L
L.HIER = Path(tempfile.mkdtemp()); n = [0, 0]; da = set(); echt = L.ping; pings = set(); L.ping = lambda a, frist=1.5: 2.0 if a in pings else None; L.socket.create_connection = lambda ziel, timeout=0: (_ for _ in ()).throw(ConnectionRefusedError() if ziel[0] == "192.0.2.77" else TimeoutError())
def p(was, gut): n[not gut] += 1; print("ok  " if gut else "FEHL", was)
L.Wache.verbinden = staticmethod(lambda a, port: 3.0 if (a, port) in da else None); L.standardgateway = lambda: "192.0.2.1"; L._router = (None, 0)
S = L.standardgeraete(); r = next(s for s in S if s["id"] == "router"); eigen = {"id": "nas", "name": "NAS", "art": "server", "zweck": "", "adresse": "192.0.2.9", "dienste": [{"name": "Web", "port": 443, "alle_sekunden": 0}]}
r["dienste"][0]["alle_sekunden"] = 0; w = L.Wache([r, eigen])
class X: pass
def zeig(): w.stand = {k: {**v, "zeit": 1} for k, v in w.stand.items()}; w._letzte_probe = 0; w.runde(); x = X(); x.wache = w; x.werte = {"systeme": [r, eigen], "pausiert": []}; return {s["id"]: s for s in L.Dashboard.systeme(x)}
s = zeig(); s = zeig()
p("nie erreichter Router: kein Ausfall", s["router"]["online"] is None and s["router"]["stumm"]); p("kein Eintrag im Verlauf", all("router" not in q for _, q in w.verlauf))
p("eigenes Gerät meldet Ausfall sofort", s["nas"]["online"] is False and w.verlauf[-1][1]["nas"] == 0)
da.add(("192.0.2.1", 53)); s = zeig(); p("antwortet nur auf Port 53: gilt als erreichbar", s["router"]["online"] is True)
da.clear(); zeig(); s = zeig(); p("danach weg: jetzt ein Ausfall", s["router"]["online"] is False and w.verlauf[-1][1]["router"] == 0)
p("bleibt nach einem Neustart so", not L.Wache([r]).stumm(r))
# Geräte ohne Port: Name und Adresse genügen
W = L.Wache([]); p("Ping genügt", W.erreichen("192.0.2.50", {"port": 0}) is None and (pings.add("192.0.2.50"), W.erreichen("192.0.2.50", {"port": 0}))[1] == 2.0)
p("kein Ping, aber eine Absage: Gerät ist da", W.erreichen("192.0.2.77", {"port": 0}) is not None)
da |= {("192.0.2.50", 8123), ("192.0.2.50", 22)}; e = W.erkunden("192.0.2.50"); p("findet, was der Pi anbietet", e["ms"] == 2.0 and e["namen"] == ["Home Assistant", "SSH"])
Y = X(); Y.wache = W; Y.werte = {"systeme": [], "pausiert": []}; Y._geraete_sichern = lambda: None; Y._geraet_lesen = L.Dashboard._geraet_lesen
def neu(**d): L.Dashboard.geraet_neu(Y, d); return Y.werte["systeme"][-1]
g = neu(name="Pi", adresse="192.0.2.50", port=""); p("Pi ohne Port: beobachtet wird, ob er da ist, der Knopf öffnet Home Assistant", g["dienste"][0]["port"] == 0 and g["link"] == "http://192.0.2.50:8123")
g = neu(name="ESP", adresse="192.0.2.99"); p("ESP32 ohne alles: geht auch, wenn er gerade aus ist", g["dienste"][0]["port"] == 0 and "link" not in g)
g = neu(name="Pi Web", adresse="192.0.2.50", port="8123", web="on"); p("mit Port wie bisher", g["dienste"][0]["port"] == 8123 and g["link"].endswith(":8123"))
p("unsinniger Port wird abgelehnt", all(L.Dashboard._geraet_lesen({"adresse": "192.0.2.1", "port": x})[1] for x in ("abc", "70000", "-1")))
p("echter Ping an diesen PC", echt("127.0.0.1") is not None or not __import__("shutil").which("ping"))
print(f"{n[0]} von {sum(n)} in Ordnung"); sys.exit(n[1] > 0)
