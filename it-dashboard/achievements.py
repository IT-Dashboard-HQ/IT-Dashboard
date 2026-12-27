"""Die 30 Erfolge des Dashboards, sechs Sternbilder mit je fünf Sternen.

Die meisten liest das Dashboard aus dem, was wirklich war: Änderungsprotokoll, Erreichbarkeit, Berichte,
Sicherung. Die übrigen findet man beim Herumklicken, die meldet die Seite. Gezählt wird mit Absicht nichts,
was zu Eile verleitet: keine Nachrichten, keine Kosten, keine schnellen Freigaben.

Gespeichert wird in achievements.json nur Kennung und Tag. Was einmal erreicht ist, bleibt.
"""
import json
import re
import threading
import time
from datetime import date, datetime, timedelta

from names import einsetzen

BILDER = [("kran", "The crane", "What you have built"), ("schild", "The shield", "How careful you are"), ("runde", "The round table", "Who takes part"),
          ("puls", "The heartbeat", "Whether everything runs"), ("uhr", "The hourglass", "How long you have been around"), ("kater", "The cat", "What you find by clicking around")]

# Kennung, Sternbild, Name, was man dafür tut, Spruch danach, Tipp (nur bei geheimen)
ERFOLGE = [
    ("bau1", "kran", "The first frame", "A project is finished and signed off.", "It hangs a little crooked. Connie already knows.", ""),
    ("bau5", "kran", "A handful", "Five projects are finished.", "Owen counted on his fingers.", ""),
    ("bau10", "kran", "Double digits", "Ten projects are finished.", "Daisy needs a new column.", ""),
    ("bau25", "kran", "Quarter of a hundred", "25 projects are finished.", "The crane now has a name: Gunther.", ""),
    ("bau50", "kran", "No wall space left", "50 projects are finished.", "From now on we stack them.", ""),
    ("frage", "schild", "Good question", "Ask back about a request before you decide.", "There are no stupid questions. Connie checked.", ""),
    ("nein", "schild", "No is an answer too", "Reject a request.", "Nobody was offended. Leo just briefly.", ""),
    ("anlauf", "schild", "Second attempt", "A project is finished whose plan had to be improved first.", "Version two is the new version one.", ""),
    ("doppelt", "schild", "Belt and braces", "The login asks for a second factor.", "Sam shed a tear. He says it was dust.", ""),
    ("tisch", "schild", "Clean slate", "Not a single open item is left.", "Quick, a photo. This never lasts.", ""),
    ("alle", "runde", "All aboard", "Everyone in the team has taken part in a finished project.", "There was cake. Exactly the same amount for everyone.", ""),
    ("geselle", "runde", "Fully trained", "Someone took part in three finished projects.", "The apprenticeship is over, the coffee stays bad.", ""),
    ("meister", "runde", "Expert certificate", "Someone took part in eight finished projects.", "It hangs framed next to the escape plan.", ""),
    ("haende", "runde", "All hands", "Six people from the team work on the same project.", "Six people, one opinion. Almost.", ""),
    ("altmeister", "runde", "Old school", "Everyone in the team took part in 15 finished projects each.", "Everything used to be better. That was yesterday.", ""),
    ("wieder", "puls", "Back again", "A device was gone and came back.", "Noah says it wasn't the network.", ""),
    ("ruhig", "puls", "Quiet week", "Measured for seven days, not a single outage.", "Too quiet, says Sam.", ""),
    ("schirm", "puls", "Parachute packed", "The latest backup is less than a week old.", "Hopefully nobody will ever need it.", ""),
    ("blatt", "puls", "Hot off the press", "The first weekly report has arrived.", "Smells like a newspaper. It's a PDF, though.", ""),
    ("abo", "puls", "Regular reader", "Four weekly reports have arrived.", "The crossword is still missing.", ""),
    ("woche", "uhr", "The first week", "The company is seven days old.", "Everyone can find the toilet by now.", ""),
    ("hundert", "uhr", "A hundred days", "The company is 100 days old.", "The honeymoon is over.", ""),
    ("jahr", "uhr", "One year!", "The company is one year old.", "With a candle. Sam stood by with the extinguisher.", ""),
    ("frueh", "uhr", "Early bird", "Stopped by between five and eight in the morning.", "Piper wasn't ready to talk yet.", "If you sleep in, you miss it."),
    ("fest", "uhr", "Happy holidays", "Stopped by on a holiday.", "Nice of you to come. Now off to your family.", "It comes only a few times a year."),
    ("kaffee", "kater", "A round for everyone", "Buy the team a coffee.", "Bribery, says Connie. And finishes the cup.", ""),
    ("rundgang", "kater", "Tour", "Look at every page of the dashboard once.", "Now you know where everything is.", ""),
    ("port", "kater", "Shut that port!", "Score 1,000 points on the slot machine.", "Sam might have a job for you.", ""),
    ("glocke", "kater", "Just because", "Rang the bell although nothing was finished.", "Everybody looked up. Everybody.", "Something that chimes hangs next to the wall of achievements."),
    ("kater", "kater", "It chose you", "Petted the cat.", "It acts as if nothing had happened.", "Four paws know more."),
]
GESPIELT = {"kaffee", "rundgang", "port", "glocke", "kater"}  # nur diese meldet die Seite selbst


def ostern(jahr):
    a, b, c = jahr % 19, jahr // 100, jahr % 100
    d = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    e = (32 + 2 * (b % 4) + 2 * (c // 4) - d - c % 4) % 7
    f = d + e - 7 * ((a + 11 * d + 22 * e) // 451) + 114
    return date(jahr, f // 31, f % 31 + 1)


def feiertag(t):
    o = ostern(t.year)
    return (t.month, t.day) in ((1, 1), (12, 24), (12, 25), (12, 26), (12, 31)) or t in (o, o + timedelta(days=1))


def rechnen(l, jetzt):
    """Kennung -> (Stand, Ziel). Erreicht ist, was sein Ziel hat."""
    fertig = l["firma"]["fertig"]
    n, team = len(fertig), l["team"]
    dabei = {a: sum(a in f["wer"] for f in fertig) for a in team}
    e = {f"bau{z}": (n, z) for z in (1, 5, 10, 25, 50)}
    arten = [d.get("art") for d in l["entscheidungen"]]
    e["frage"], e["nein"] = ("frage" in arten, 1), ("nein" in arten, 1)
    e["anlauf"] = (any(re.search(r"(?:Fassung|version)\s+(?:[2-9]|\d\d)\b", t) for t in l["akten"]), 1)
    e["doppelt"] = (bool(l["zweifaktor"]), 1)
    e["tisch"] = (n > 0 and l["offen"] == 0, 1)
    e["alle"] = (sum(z > 0 for z in dabei.values()), len(team) or 1)
    e["geselle"], e["meister"] = ((max(dabei.values(), default=0), z) for z in (3, 8))
    e["altmeister"] = (sum(z >= 15 for z in dabei.values()), len(team) or 1)
    e["haende"] = (max((len(set(f["wer"]) & set(team)) for f in fertig), default=0), 6)
    e["wieder"] = (zurueck(l["verlauf"]), 1)
    e["ruhig"] = (ruhige_tage(l["verlauf"], jetzt), 7)
    e["schirm"] = (bool(l["sicherung"]) and (jetzt.date() - date.fromisoformat(l["sicherung"])).days < 7, 1)
    e["blatt"], e["abo"] = ((l["berichte"], z) for z in (1, 4))
    try:
        alter = (jetzt.date() - date.fromisoformat(l["firma"]["beginn"] or "")).days
    except ValueError:
        alter = 0
    e.update(woche=(alter, 7), hundert=(alter, 100), jahr=(alter, 365))
    return {k: (int(a), z) for k, (a, z) in e.items()}


def zurueck(verlauf):
    weg = set()
    for _, probe in verlauf:
        for k, an in probe.items():
            if not an:
                weg.add(k)
            elif k in weg:
                return True
    return False


def ruhige_tage(verlauf, jetzt):
    """Volle Tage vor heute, an denen gemessen wurde und nichts fehlte, ohne Lücke gezählt.
    Der Verlauf reicht sieben mal 24 Stunden zurück, der älteste Tag ist also immer angeschnitten."""
    tage = {}
    for zeit, probe in verlauf:
        if probe:
            t = datetime.fromtimestamp(zeit).date()
            tage[t] = tage.get(t, True) and all(probe.values())
    n, t = 0, jetzt.date() - timedelta(days=1)
    if tage.get(jetzt.date()) is False:
        return 0
    while tage.get(t):
        n, t = n + 1, t - timedelta(days=1)
    return min(n, 7)


class Erfolge:
    def __init__(self, datei, lage, schreiben):
        self.datei, self.lage, self.schreiben = datei, lage, schreiben
        self.schloss, self.geprueft, self.werte = threading.RLock(), 0, {}
        try:
            da = json.loads(datei.read_text(encoding="utf-8"))
            kennungen = {e[0] for e in ERFOLGE}
            self.da = {k: float(z) for k, z in da.items() if k in kennungen}
        except (OSError, ValueError, TypeError, AttributeError):
            self.da = {}

    def _neu(self, kennungen):
        neu = [k for k in kennungen if k not in self.da]
        if neu:
            heute = round(datetime.combine(date.today(), datetime.min.time()).timestamp())  # nur der Tag, keine Uhrzeit
            self.da.update({k: heute for k in neu})
            self.schreiben(self.datei, self.da)
        return neu

    def pruefen(self, sofort=False):
        with self.schloss:
            if not sofort and time.time() - self.geprueft < 45:
                return
            self.geprueft = time.time()
            self.werte = rechnen(self.lage(), datetime.now())
            self._neu(k for k, (a, z) in self.werte.items() if a >= z)

    def stand(self, _=None):
        self.pruefen()
        with self.schloss:
            liste = []
            for k, bild, name, wie, spruch, tipp in ERFOLGE:
                seit = self.da.get(k)
                e = {"id": k, "bild": bild, "seit": seit}
                if seit:
                    e.update(name=name, text=wie, spruch=einsetzen(spruch))
                else:  # Geheimes bleibt geheim, auch für den, der im Browser nachsieht
                    a, z = self.werte.get(k, (0, 1))
                    e.update(id=None if tipp else k, name="Secret" if tipp else name, text=tipp or wie, geheim=bool(tipp), stand=None if tipp or z == 1 else min(a, z), ziel=None if tipp or z == 1 else z)
                liste.append(e)
            return {"bilder": [dict(zip(("id", "name", "text"), b)) for b in BILDER], "erfolge": liste}

    def melden(self, d):
        """Was man beim Klicken findet. Ein Besuch zählt nach der Uhr des Servers."""
        k = d.get("id")
        with self.schloss:
            if k == "besuch":
                jetzt = datetime.now()
                neu = self._neu([n for n, an in (("frueh", 5 <= jetzt.hour < 8), ("fest", feiertag(jetzt.date()))) if an])
            elif k in GESPIELT:
                neu = self._neu([k])
            else:
                return {"fehler": "There is no such achievement."}
        return {"fehler": None, "neu": neu}
