"""Die Einrichtung zum Zuschauen: das Firmengelände bei Nacht, schräg von oben wie im Dashboard. In jedem Büro geht das Licht an, sobald es bezogen ist,
und wenn alles fertig ist, wird es Morgen.

Nur Anzeige. Zeichnet mit Farben und halben Zeichenblöcken direkt ins Fenster, ohne weitere Programme. Kann das Fenster das nicht
(zu klein, keine Farben, Ausgabe in eine Datei), liefert neu() nichts, und install.py schreibt wie gewohnt einfache Zeilen.
"""
import math
import os
import random
import re
import shutil
import sys
import textwrap
import threading
import time

BREIT, HOCH, BILD = 98, 29, 18  # BILD: so viele Zeilen hat die Zeichnung, darunter steht die Tafel
FARBE = {"default": "ff5d8f", "security": "ff7a45", "compliance": "9d83ff", "docs": "ffc145", "pc": "c3e04f", "network": "3fa9ff", "cloud": "2fd3dd", "onprem": "4fdc8c"}
HAUS = (("default", "security", "compliance", "docs"), ("pc", "network", "cloud", "onprem"))
HAAR = {"default": "7a4a2a", "security": "2b2b33", "compliance": "b98a4a", "docs": "8a3b2a", "pc": "d8693a", "network": "3a2a20", "cloud": "e8d9a8", "onprem": "9aa0aa"}
NAMEN = {"en": {"default": "Leo", "security": "Sam", "compliance": "Connie", "docs": "Daisy", "pc": "Piper", "network": "Noah", "cloud": "Chloe", "onprem": "Owen"},
         "de": {"default": "Leo", "security": "Sepp", "compliance": "Conny", "docs": "Dora", "pc": "Pia", "network": "Noah", "cloud": "Cleo", "onprem": "Otto"}}
ROLLE = {"en": {"default": "Head of IT", "security": "Security", "compliance": "Compliance", "docs": "Documentation", "pc": "PC", "network": "Network", "cloud": "Cloud", "onprem": "On-prem"},
         "de": {"default": "IT-Leiter", "security": "Security", "compliance": "Compliance", "docs": "Dokumentation", "pc": "PC", "network": "Netzwerk", "cloud": "Cloud", "onprem": "On-Prem"}}
T = {"en": {"gut": "Good to know", "minuten": "The installation takes 2 to 3 minutes.", "seit": "running for {}", "fertig": "Ready", "schief": "Stopped", "pause": "Paused",
            "tipps": ["Critical changes always wait for your approval.", "Everyone in the team can be renamed.", "The team only works when you give it a job.", "Your data stays on this computer. Only what the AI needs goes to your provider.",
                      "Before a change there is always a backup and a way back.", "Costs are shown every day under “AI and costs”.", "The office has a cat. It is not responsible for anything."]},
     "de": {"gut": "Gut zu wissen", "minuten": "Die Installation dauert 2 bis 3 Minuten.", "seit": "läuft seit {}", "fertig": "Fertig", "schief": "Angehalten", "pause": "Pause",
            "tipps": ["Kritische Änderungen warten immer auf deine Freigabe.", "Jeder im Team lässt sich umbenennen.", "Das Team arbeitet nur, wenn du ihm etwas aufträgst.", "Deine Daten bleiben auf diesem Computer. Nur was die KI braucht, geht an deinen Anbieter.",
                      "Vor jeder Änderung gibt es eine Sicherung und einen Weg zurück.", "Was es kostet, steht jeden Tag unter „KI und Kosten“.", "Im Büro wohnt ein Kater. Er ist für nichts zuständig."]}}
SCHRIFT = {"I": "###/.#./.#./.#./###", "T": "###/.#./.#./.#./.#.", "-": ".../.../###/.../...", "D": "##./#.#/#.#/#.#/##.", "A": ".#./#.#/###/#.#/#.#",
           "S": ".##/#../.#./..#/##.", "H": "#.#/#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "O": ".#./#.#/#.#/#.#/.#.", "R": "##./#.#/##./#.#/#.#"}
GOLD, TEXT, LEISE, GRUEN, ROT, LINIE = (255, 193, 69), (230, 234, 255), (139, 150, 190), (95, 220, 147), (255, 110, 110), (62, 77, 130)
BODEN, STRASSE, GEHWEG = (24, 56, 46), (26, 29, 54), (98, 102, 138)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def misch(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def farben_an():
    """Windows schaltet Farben in alten Fenstern erst auf Wunsch ein."""
    if os.name != "nt":
        return True
    import ctypes
    k = ctypes.windll.kernel32
    griff, art = k.GetStdHandle(-11), ctypes.c_ulong()
    return bool(k.GetConsoleMode(griff, ctypes.byref(art)) and k.SetConsoleMode(griff, art.value | 4))


class Flaeche:
    """Bildpunkte, und darauf ein Raster schräg von oben: u läuft nach rechts unten, v nach links unten."""
    def __init__(self, b, farbe):
        self.b, self.h = b, BILD * 2
        self.breit = min(b, 160)
        self.links = (b - self.breit) // 2
        self.ex, self.ey = (8.8 if self.breit >= 116 else 7.6), 4.35
        self.x0, self.y0 = self.links + (62 if self.breit >= 116 else 58) + max(0, self.breit - 120) // 2, 7.2
        self.f = [[farbe] * b for _ in range(self.h)]

    def kopie(self):
        k = object.__new__(Flaeche)
        k.__dict__.update(self.__dict__, f=[z[:] for z in self.f])
        return k

    def ort(self, u, v, z=0):
        return self.x0 + (u - v) * self.ex, self.y0 + (u + v) * self.ey - z

    def mitte(self, u, v):
        x, y = self.ort(u + .6, v + .5)
        return round(x), round(y)

    def p(self, x, y, f, t=1.0):
        x, y = int(x), int(y)
        if 0 <= x < self.b and 0 <= y < self.h:
            self.f[y][x] = f if t >= 1 else misch(self.f[y][x], f, t)

    def k(self, x, y, w, h, f, t=1.0):
        for j in range(h):
            for i in range(w):
                self.p(x + i, y + j, f, t)

    def strich(self, a, e, f):
        n = int(max(abs(e[0] - a[0]), abs(e[1] - a[1]), 1))
        for i in range(n + 1):
            self.p(round(a[0] + (e[0] - a[0]) * i / n), round(a[1] + (e[1] - a[1]) * i / n), f)

    def vieleck(self, ecken, f):
        ys = [q[1] for q in ecken]
        for y in range(max(0, int(min(ys)) - 1), min(self.h, int(max(ys)) + 2)):
            m, xs = y + .5, []
            for (x0, y0), (x1, y1) in zip(ecken, (*ecken[1:], ecken[0])):
                if (y0 <= m) != (y1 <= m):
                    xs.append(x0 + (m - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, e in zip(xs[::2], xs[1::2]):
                for x in range(max(0, math.ceil(a - .5)), min(self.b, math.ceil(e - .5))):
                    self.f[y][x] = f

    def feld(self, u0, v0, u1, v1, f):
        self.vieleck((self.ort(u0, v0), self.ort(u1, v0), self.ort(u1, v1), self.ort(u0, v1)), f)

    def kasten3d(self, u0, v0, u1, v1, h, oben, vorn, seite):
        o = self.ort
        self.vieleck((o(u0, v1, h), o(u1, v1, h), o(u1, v1), o(u0, v1)), vorn)
        self.vieleck((o(u1, v0, h), o(u1, v1, h), o(u1, v1), o(u1, v0)), seite)
        self.vieleck((o(u0, v0, h), o(u1, v0, h), o(u1, v1, h), o(u0, v1, h)), oben)

    def schein(self, cx, cy, r, f, t):
        for y in range(max(0, int(cy - r)), min(self.h, int(cy + r) + 1)):
            for x in range(max(0, int(cx - r)), min(self.b, int(cx + r) + 1)):
                d = math.hypot(x - cx, y - cy)
                if d < r:
                    self.f[y][x] = misch(self.f[y][x], f, t * (1 - d / r) ** 1.6)


def neu(version, sprache, schritte):
    """Die Bühne, oder None, wenn dieses Fenster sie nicht zeigen kann."""
    try:
        if not (sys.stdout.isatty() and sys.stdin.isatty()) or os.environ.get("NO_COLOR") or os.environ.get("DASHBOARD_PLAIN") or os.environ.get("TERM") == "dumb":
            return None
        b, h = shutil.get_terminal_size()
        return Buehne(version, sprache, schritte) if b >= BREIT and h >= HOCH and farben_an() else None
    except Exception:  # Schmuck darf die Einrichtung nie aufhalten
        return None


class Buehne:
    def __init__(self, version, sprache, schritte):
        self.version, self.sprache, self.t = version, sprache, T[sprache]
        self.schritte = [[k, jetzt, fertig, 0] for k, jetzt, fertig in schritte]  # 0 offen, 1 läuft, 2 fertig, 3 gescheitert
        self.licht = {k: 0 for r in HAUS for k in r}
        self.text, self.eingabe, self.ende, self.beginn, self.bild = None, None, None, time.time(), 0
        self.schloss, self.faden, self.groesse, self.zufall = threading.RLock(), None, None, random.Random(7)
        self.vorrat = {}
        self.konfetti, self.merk, self.zuletzt = [], None, {}

    # ------------------------------------------------ Bedienung durch install.py
    def an(self):
        with self.schloss:
            self.groesse = None
            self.laeuft = True
        self.faden = threading.Thread(target=self._takt, daemon=True)
        self.faden.start()

    def aus(self, leeren=False):
        """Hält das Bild an und gibt das Fenster frei."""
        self.laeuft = False
        if self.faden:
            self.faden.join(2)
            self.faden = None
        if leeren:
            self._raus("\x1b[0m\x1b[2J\x1b[H\x1b[?25h")
        else:
            self._malen()
            self._raus(f"\x1b[0m\x1b[{min(self._boden() + 1, shutil.get_terminal_size()[1])};1H\x1b[?25h")

    def einrichten(self, version, sprache, schritte):
        """Sprache und Schritte stehen erst fest, wenn das Bild schon da ist."""
        with self.schloss:
            self.version, self.sprache, self.t = version, sprache, T[sprache]
            self.schritte = [[k, jetzt, fertig, 0] for k, jetzt, fertig in schritte]

    def schritt(self, name, stand):
        with self.schloss:
            for s in self.schritte:
                if s[0] == name:
                    s[3] = stand

    def buero(self, name, stand):
        with self.schloss:
            if name in self.licht:
                self.licht[name] = stand

    def alle_da(self):
        with self.schloss:
            self.licht = dict.fromkeys(self.licht, 2)

    def frage(self, links, rechts, zeile):
        """Zeigt Text in zwei Spalten und wartet auf eine Eingabe. Das Bild lebt dabei weiter."""
        with self.schloss:
            self.text = (links, rechts)
            self.eingabe = zeile
            self.groesse = None
        self._malen()
        try:
            return input()
        finally:
            with self.schloss:
                self.text = self.eingabe = None
                self.groesse = None
                self.beginn = time.time()

    def hinweis(self, zeilen):
        """Etwas Wichtiges, das statt der Tipps stehen bleibt, bis es vorbei ist."""
        with self.schloss:
            self.merk = zeilen

    def schluss(self, gut, zeilen):
        """Das letzte Bild. Bei Erfolg feiert das Haus kurz."""
        with self.schloss:
            self.ende = (gut, zeilen)
            if gut:
                self.konfetti = [[self.zufall.random(), -self.zufall.random() * 26, .4 + self.zufall.random() * .7, rgb(self.zufall.choice(list(FARBE.values())))] for _ in range(130)]
            else:
                for s in self.schritte:
                    if s[3] == 1:
                        s[3] = 3
        time.sleep(4.5 if gut and self.faden else .2)
        self.konfetti = []
        self.aus()

    # ------------------------------------------------ Zeichnen
    def _takt(self):
        while self.laeuft:
            try:
                self._malen()
            except Exception:  # lieber ein stehendes Bild als eine abgebrochene Einrichtung
                return
            time.sleep(.12)

    @staticmethod
    def _raus(text):
        sys.stdout.write(text)
        sys.stdout.flush()

    def _boden(self):
        return BILD + 10

    def _malen(self):
        with self.schloss:
            b, h = shutil.get_terminal_size()
            neu = (b, h) != self.groesse
            self.groesse = (b, h)
            self.bild += 1
            zeilen = self._gelaende(b) + self._tafel(b)
            aus = ["\x1b[?2026h", "\x1b[0m\x1b[2J" if neu else "\x1b7", "\x1b[?25l" if self.eingabe is None or neu else ""]
            grenze = BILD if self.eingabe is not None and not neu else len(zeilen)  # wer gerade tippt, wird nicht übermalt
            if neu:
                self.zuletzt = {}
            for i, z in enumerate(zeilen[:min(grenze, h)]):
                if self.zuletzt.get(i) != z:  # nur, was sich geändert hat
                    self.zuletzt[i] = z
                    aus.append(f"\x1b[{i + 1};1H{z}\x1b[0m")
            if self.eingabe is not None and neu:
                aus.append(f"\x1b[{BILD + 9};{max(0, (b - 96) // 2) + 4}H\x1b[1;38;2;{GOLD[0]};{GOLD[1]};{GOLD[2]}m{self.eingabe}\x1b[0m\x1b[?25h")
            elif not neu:
                aus.append("\x1b8")
            aus.append("\x1b[?2026l")
            self._raus("".join(aus))

    def _gelaende(self, b):
        """BILD Zeilen zu je zwei Bildpunkten. Was sich nicht bewegt, wird nur neu gezeichnet, wenn ein Licht angeht oder das Fenster sich ändert."""
        fertig = bool(self.ende and self.ende[0])
        stand = (b, fertig, self.sprache, tuple(self.licht.values()))
        if self.vorrat.get("stand") != stand:
            self.vorrat = {"stand": stand, "flaeche": self._ruhig(b, fertig)}
        f = self.vorrat["flaeche"].kopie()
        self._bewegt(f, fertig)
        for q in self.konfetti:
            q[1] += q[2]
            f.p(int(q[0] * b), int(q[1]), q[3])
        schrift = {}
        for i, k in enumerate(k for reihe in HAUS for k in reihe):
            an = self.licht[k]
            zeile = ("□ ", "▶ ", "■ ")[an]
            for j, c in enumerate(f"{zeile}{NAMEN[self.sprache][k]:<7}{ROLLE[self.sprache][k]}"):
                schrift[5 + i, f.links + 2 + j] = (c, rgb(FARBE[k]) if an == 2 else TEXT if an else (104, 116, 160))
        aus = []
        for y in range(0, BILD * 2, 2):
            z, vor, hinter = [], None, None
            for x in range(b):
                c, v = schrift.get((y // 2, x), ("▀", f.f[y][x]))
                g = f.f[y + 1][x]
                if g != hinter:
                    z.append(f"\x1b[48;2;{g[0]};{g[1]};{g[2]}m")
                    hinter = g
                if v != vor:
                    z.append(f"\x1b[38;2;{v[0]};{v[1]};{v[2]}m")
                    vor = v
                z.append(c)
            aus.append("".join(z))
        return aus

    def _ruhig(self, b, fertig):
        """Wiese, Straßen, Nachbarn, Parkplatz und die acht Büros mit ihrem Licht."""
        f, z = Flaeche(b, BODEN), random.Random(3)
        for _ in range(b * 3):
            f.p(z.randrange(b), z.randrange(f.h), (44, 96, 66), z.choice((.25, .5)))
        weit = b / f.ex / 2 + 4
        f.feld(-weit, -12, weit, -3.4, (18, 42, 40))
        for v0, v1, c in ((-3.4, -3.2, GEHWEG), (-3.2, -1.5, STRASSE), (-1.5, -1.25, GEHWEG), (4.1, 4.35, GEHWEG), (4.35, 6.6, STRASSE)):
            f.feld(-weit, v0, weit, v1, c)
        for u in range(int(-weit), int(weit)):
            f.feld(u, -2.42, u + .45, -2.3, (170, 170, 196))
            f.feld(u, 5.3, u + .45, 5.42, (170, 170, 196))
        for x, y, w, h, c in ((95, 0, 13, 7, (54, 38, 72)), (110, 1, 14, 12, (42, 52, 84)), (76, -3, 13, 5, (46, 40, 78)), (128, -2, 16, 11, (54, 38, 72)), (148, 2, 15, 12, (42, 52, 84))):  # Nachbarhäuser
            x += f.links + (f.breit - 120)
            f.k(x, y, w, h, c), f.k(x, y, w, 1, misch(c, (255, 255, 255), .2))
            for j in range(y + 2, y + h - 1, 2):
                for i in range(x + 1, x + w - 1, 2):
                    f.p(i, j, (255, 214, 130) if z.random() < .4 else (24, 26, 52))
        f.feld(1.6, 2.65, 3.7, 4.1, (70, 74, 108))
        for i in range(5):
            f.feld(1.65 + i * .5, 2.75, 1.7 + i * .5, 4, (150, 154, 186))
        for u, v, c in ((1.95, 3.2, (255, 193, 69)), (2.5, 3.3, (63, 140, 240)), (3.1, 3.4, (236, 238, 250))):
            x, y = f.ort(u, v)
            f.k(x - 3, y - 1, 8, 2, c), f.k(x - 1, y - 3, 5, 2, misch(c, (255, 255, 255), .25)), f.k(x, y - 2, 3, 1, (150, 210, 240)), f.k(x - 2, y + 1, 2, 1, (16, 18, 34)), f.k(x + 3, y + 1, 2, 1, (16, 18, 34))
        for x, y, h in ((112, 19, 6), (118, 24, 6), (107, 14, 5), (20, 24, 6), (132, 16, 6), (141, 21, 6), (152, 18, 5)):
            x += f.links + (f.breit - 120 if x > 60 else 0)
            for j, w in enumerate((1, 3, 3, 5, 5, 7)[:h]):
                f.k(x - w // 2, y + j, w, 1, misch((26, 96, 70), (16, 62, 52), j / 6)), f.p(x - w // 2, y + j, (62, 150, 100))
            f.p(x, y + h, (92, 62, 40))
        if fertig:  # Morgen: alles heller und wärmer
            for zeile in f.f:
                for x, c in enumerate(zeile):
                    zeile[x] = (min(255, int(c[0] * 1.2 + 34)), min(255, int(c[1] * 1.2 + 30)), min(255, int(c[2] * 1.1 + 16)))
        f.feld(-.3, -.3, 4.3, 2.3, (92, 98, 140) if fertig else (58, 64, 104))
        for d, c in ((.5, (96, 110, 220)), (1.5, (28, 32, 62))):  # Lichtkante
            for (u, v), (s, t) in (((-.3, 2.3), (4.3, 2.3)), ((4.3, 2.3), (4.3, -.3))):
                f.strich(f.ort(u, v, -d), f.ort(s, t, -d), c)
        for i, k in sorted(enumerate(k for reihe in HAUS for k in reihe), key=lambda q: q[0] % 4 + q[0] // 4):
            self._buero(f, k, i % 4, i // 4)
        for y, zeile in enumerate(f.f):  # links ruhig, dort stehen Name und Team. Oben reicht der dunkle Grund bis hinter den Schriftzug
            ab = f.links + (50 if y < 9 else 24 + max(0, 26 - (y - 8) * 5))
            for x in range(min(b, ab + 9)):
                if x < f.links + 24 or not self._haus(f, x, y):
                    zeile[x] = misch(zeile[x], (9, 12, 28), 1 if x < ab and y < 9 else .93 if x < ab else .93 - (x - ab) * .1)
        x = f.links + 2
        for tief, c in ((1, None), (0, 1)):
            x = f.links + 2
            for q in "IT-DASHBOARD":
                for j, zeile in enumerate(SCHRIFT[q].split("/")):
                    for i, an in enumerate(zeile):
                        if an == "#":
                            f.p(x + i + tief, 2 + j + tief, misch((255, 232, 150), (255, 128, 72), j / 4) if c else (8, 12, 26))
                x += 4
        return f

    @staticmethod
    def _haus(f, x, y):
        """Gehört dieser Bildpunkt zum Haus? Darauf fällt kein Schatten."""
        for hoch in (0, 3, 6):
            d, e = (x - f.x0) / f.ex, (y + hoch - f.y0) / f.ey
            if -.35 < (e + d) / 2 < 4.4 and -.35 < (e - d) / 2 < 2.4:
                return True
        return False

    def _buero(self, f, k, u, v):
        farbe, an, hinten, links = rgb(FARBE[k]), self.licht[k], 3 if v else 6, 3 if u else 6  # nur die Außenwände sind hoch, sonst verdecken sie die Büros dahinter
        dunkel = {2: 0, 1: .62, 0: .84}[an]
        d = lambda c: misch(c, (14, 18, 44), dunkel)  # noqa: E731
        a, e, g, o = (f.ort(u + s, v + t) for s, t in ((.04, .04), (.96, .04), (.96, .96), (.04, .96)))
        hoch = lambda q, h: (q[0], q[1] - h)  # noqa: E731
        f.vieleck((a, e, g, o), d(misch(farbe, (28, 28, 54), .42)))
        f.vieleck((hoch(a, hinten), hoch(e, hinten), e, a), d(misch(farbe, (255, 240, 215), .3)))
        f.vieleck((hoch(a, links), hoch(o, links), o, a), d(misch(farbe, (30, 28, 60), .18)))
        f.strich(hoch(a, hinten), hoch(e, hinten), misch((236, 240, 255), (14, 18, 44), dunkel * .7)), f.strich(hoch(a, links), hoch(o, links), misch((200, 206, 236), (14, 18, 44), dunkel * .7))
        if not v:
            x, y = f.ort(u + .5, v + .04)
            f.k(x - 1, y - 3, 4, 2, (18, 22, 44))
        x, y = f.mitte(u, v)
        if an == 2:
            f.schein(x, y - 1, 6, (255, 236, 190), .28)
        if an != 1:
            f.vieleck(((x - 4, y), (x, y - 2), (x + 5, y + .5), (x + 1, y + 2.5)), d((206, 150, 98))), f.k(x + 1, y - 2, 3, 2, (20, 24, 46))
        if an == 2:
            px, py = f.ort(u + .16, v + .78)
            f.k(px, py - 3, 2, 2, (72, 190, 116)), f.k(px, py - 1, 2, 1, (190, 98, 62))

    def _bewegt(self, f, fertig):
        """Straßenbahn, Laternen, die Leute in ihren Büros, wer gerade einzieht, und der Kater."""
        n = self.bild
        lauf = n % 260 / 260 * 34 - 17  # die Bahn kommt etwa alle halbe Minute vorbei
        f.kasten3d(lauf, -2.75, lauf + 1.9, -2.2, 4, (238, 240, 250), (206, 48, 54), (150, 34, 44))
        for i in range(5):
            x, y = f.ort(lauf + .15 + i * .36, -2.2, 2)
            f.k(x, y - 1, 2, 1, (255, 226, 160))
        for i, (u, v) in enumerate(((1.9, 4.3), (5.2, 1.2), (1.3, -1.1), (5.3, -1.1))):
            x, y = (int(q) for q in f.ort(u, v, 7))
            aus = fertig or i == 1 and n % 190 in (3, 4, 7, 8, 9, 13, 90, 91, 95)  # diese eine hat einen Wackelkontakt
            if not aus:
                f.schein(x, y + 5, 8, (255, 214, 130), .55)
            f.k(x, y, 1, 7, (130, 138, 170)), f.k(x - 1, y - 1, 3, 1, (110, 116, 146) if aus else (255, 244, 196))
        for i, k in enumerate(k for reihe in HAUS for k in reihe):
            an, farbe, (x, y) = self.licht[k], rgb(FARBE[k]), f.mitte(i % 4, i // 4)
            if an == 2:
                nickt = 1 if (n // 9 + i * 2) % 7 == 0 else 0
                f.k(x - 1, y - 4 + nickt, 2, 1, rgb(HAAR[k])), f.k(x - 1, y - 3 + nickt, 2, 1, (240, 200, 165)), f.k(x - 2, y - 2 + nickt, 4, 1, misch(farbe, (255, 255, 255), .45))
                f.p(x + 2, y - 2, misch(farbe, (255, 255, 255), .5 if (n // 5 + i) % 3 else .9))
                if i < 4:
                    wx, wy = f.ort(i % 4 + .5, .04)
                    f.k(wx + (n // 7 + i) % 2, wy - 3, 2, 1, (150, 240, 255))
            elif an == 1:
                f.schein(x, y - 2, 6, farbe, .25 + .2 * abs(n % 12 / 6 - 1))
                f.k(x - 4, y - 2, 4, 3, (196, 146, 90)), f.k(x - 4, y - 2, 4, 1, (226, 180, 120))
                hub = n // 4 % 2
                f.k(x + 1, y - 4 + hub, 2, 1, rgb(HAAR[k])), f.k(x + 1, y - 3 + hub, 2, 1, (240, 200, 165)), f.k(x + 1, y - 2 + hub, 2, 2, misch(farbe, (255, 255, 255), .15)), f.k(x + 1, y, 2, 1, (40, 46, 80))
        t = n % 700 / 700  # der Kater geht vorne über die Wiese, bleibt sitzen und geht weiter
        u = 5.3 - (t / .4 if t < .4 else 1 if t < .6 else 1 + (t - .6) / .4) * 1.1
        x, y = f.ort(u + .4, 3.3)
        geht = not .4 < t < .6 and n // 3 % 2
        f.k(x, y, 3, 1, (240, 150, 70)), f.p(x - 1, y - 1, (240, 150, 70)), f.p(x + 3, y - (1 if n // 6 % 2 else 0), (214, 120, 50)), f.p(x + geht, y + 1, (190, 104, 44)), f.p(x + 2 - geht, y + 1, (190, 104, 44))

    def _tafel(self, b):
        """Die Tafel unter dem Haus: Schritte und Balken, eine Frage oder das Ergebnis."""
        links, innen, t = " " * max(0, (b - 96) // 2), 92, self.t

        def f(farbe, text, fett=False):
            return f"\x1b[{'1' if fett else '22'};38;2;{farbe[0]};{farbe[1]};{farbe[2]}m{text}"

        def zeile(inhalt, laenge):
            return links + f(LINIE, "│ ") + inhalt + " " * max(0, innen - laenge) + f(LINIE, " │")

        def spalten(l, r, breite=48):
            aus = []
            for i in range(8):
                (ta, la), (tb, lb) = l[i] if i < len(l) else ("", 0), r[i] if i < len(r) else ("", 0)
                aus.append(zeile(ta + " " * max(0, breite - la) + tb, max(breite, la) + lb))
            return aus
        dauer = int(time.time() - self.beginn)
        uhr = f"{dauer // 60}:{dauer % 60:02}"
        if self.ende:
            gut, zeilen = self.ende
            kopf, wort = (GRUEN, t["fertig"]) if gut else (GOLD, t["pause"]) if gut is None else (ROT, t["schief"])  # None: nichts ist schiefgegangen, es fehlt nur noch etwas
        else:
            kopf, wort = GOLD, f"IT-Dashboard {self.version}".strip()
        oben = links + f(LINIE, "╭─ ") + f(kopf, wort, True) + f(LINIE, " " + "─" * (innen - len(wort) - 1) + "╮")
        if self.ende:
            inhalt = [(f(kopf if i == 0 else TEXT, w, i == 0), len(w)) for i, z in enumerate(zeilen) for w in (textwrap.wrap(z, innen, subsequent_indent="   " if z[:1].isdigit() else "") or [""])][:8]
            mitte = spalten(inhalt, [], 0)
        elif self.text:
            l = [(f(GOLD if i == 0 else TEXT, w, i == 0), len(w)) for i, z in enumerate(self.text[0]) for w in (textwrap.wrap(z, 46, subsequent_indent="   ") or [""])]
            r = [(f(LEISE, w), len(w)) for z in self.text[1] for w in (textwrap.wrap(z, 43) or [""])]
            mitte = spalten(l[:7], r[:7])
        else:
            l = []
            for _, jetzt, fertig, stand in self.schritte:
                zeichen, farbe, was = [("○", LEISE, jetzt), ("·•●●•·"[self.bild // 2 % 6], GOLD, jetzt), ("✓", GRUEN, fertig), ("✗", ROT, jetzt)][stand]
                l.append((f(farbe, zeichen, True) + f(LEISE if stand == 0 else TEXT, " " + was, stand == 1), len(was) + 2))
            tipp = t["tipps"][dauer // 9 % len(t["tipps"])]
            r = [(f(TEXT, w), len(w)) for z in self.merk for w in textwrap.wrap(z, 43)] if self.merk else [(f(GOLD, t["gut"], True), len(t["gut"])), *((f(TEXT, w), len(w)) for w in textwrap.wrap(tipp, 43)), ("", 0), (f(LEISE, t["minuten"]), len(t["minuten"]))]
            mitte = spalten(l, r)[:7] + [self._balken(zeile, f, uhr)]
        return [oben, *mitte, links + f(LINIE, "╰" + "─" * (innen + 2) + "╯")]

    def _balken(self, zeile, f, uhr):
        ganz = sum({2: 1.0, 1: .15}.get(s[3], 0) if s[0] != "team" else 1.0 if s[3] == 2 else sum(v == 2 for v in self.licht.values()) / 8 * .95 for s in self.schritte) / max(1, len(self.schritte))
        rest = f"{round(ganz * 100):>4} %   {self.t['seit'].format(uhr)}"
        breite = 92 - len(rest)
        voll = ganz * breite
        aus = []
        for i in range(breite):
            farbe = misch((255, 193, 69), (255, 93, 143), i / breite)
            aus.append(f(farbe, "━") if i < voll else f((40, 50, 88), "━"))
        return zeile("".join(aus) + f(TEXT, rest), 92)


def klartext(text):
    """Ein Text ohne Farbzeichen, für Meldungen anderer Programme."""
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text)
