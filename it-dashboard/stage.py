"""Die Einrichtung zum Zuschauen: das Haus der IT-Abteilung bei Nacht, in jedem Büro geht das Licht an, sobald es bezogen ist.

Nur Anzeige. Zeichnet mit Farben und halben Zeichenblöcken direkt ins Fenster, ohne weitere Programme. Kann das Fenster das nicht
(zu klein, keine Farben, Ausgabe in eine Datei), liefert neu() nichts, und install.py schreibt wie gewohnt einfache Zeilen.
"""
import os
import random
import re
import shutil
import sys
import textwrap
import threading
import time

BREIT, HOCH = 98, 28
FARBE = {"default": "ff5d8f", "security": "ff7a45", "compliance": "9d83ff", "docs": "ffc145", "pc": "c3e04f", "network": "3fa9ff", "cloud": "2fd3dd", "onprem": "4fdc8c"}
HAUS = (("default", "security", "compliance", "docs"), ("pc", "network", "cloud", "onprem"))
HAAR = {"default": "7a4a2a", "security": "2b2b33", "compliance": "b98a4a", "docs": "8a3b2a", "pc": "d8693a", "network": "3a2a20", "cloud": "e8d9a8", "onprem": "9aa0aa"}
NAMEN = {"en": {"default": "Leo", "security": "Sam", "compliance": "Connie", "docs": "Daisy", "pc": "Piper", "network": "Noah", "cloud": "Chloe", "onprem": "Owen"},
         "de": {"default": "Leo", "security": "Sepp", "compliance": "Conny", "docs": "Dora", "pc": "Pia", "network": "Noah", "cloud": "Cleo", "onprem": "Otto"}}
ROLLE = {"en": {"default": "Head of IT", "security": "Security", "compliance": "Compliance", "docs": "Documentation", "pc": "PC", "network": "Network", "cloud": "Cloud", "onprem": "On-prem"},
         "de": {"default": "IT-Leiter", "security": "Security", "compliance": "Compliance", "docs": "Dokumentation", "pc": "PC", "network": "Netzwerk", "cloud": "Cloud", "onprem": "On-Prem"}}
T = {"en": {"gut": "Good to know", "minuten": "This takes two to three minutes.", "seit": "running for {}", "fertig": "Ready", "schief": "Stopped", "pause": "Paused",
            "tipps": ["Critical changes always wait for your approval.", "Everyone in the team can be renamed.", "The team only works when you give it a job.", "Your data stays on this computer. Only what the AI needs goes to your provider.",
                      "Before a change there is always a backup and a way back.", "Costs are shown every day under “AI and costs”.", "The office has a cat. It is not responsible for anything."]},
     "de": {"gut": "Gut zu wissen", "minuten": "Das dauert zwei bis drei Minuten.", "seit": "läuft seit {}", "fertig": "Fertig", "schief": "Angehalten", "pause": "Pause",
            "tipps": ["Kritische Änderungen warten immer auf deine Freigabe.", "Jeder im Team lässt sich umbenennen.", "Das Team arbeitet nur, wenn du ihm etwas aufträgst.", "Deine Daten bleiben auf diesem Computer. Nur was die KI braucht, geht an deinen Anbieter.",
                      "Vor jeder Änderung gibt es eine Sicherung und einen Weg zurück.", "Was es kostet, steht jeden Tag unter „KI und Kosten“.", "Im Büro wohnt ein Kater. Er ist für nichts zuständig."]}}
SCHRIFT = {"I": "###/.#./.#./.#./.#./.#./###", "T": "#####/..#../..#../..#../..#../..#../..#..", "-": ".../.../.../###/.../.../...", "D": "####./#...#/#...#/#...#/#...#/#...#/####.", "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
           "S": ".####/#..../#..../.###./....#/....#/####.", "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#", "B": "####./#...#/#...#/####./#...#/#...#/####.", "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.", "R": "####./#...#/#...#/####./#.#../#..#./#...#"}
GOLD, TEXT, LEISE, GRUEN, ROT, LINIE = (255, 193, 69), (230, 234, 255), (139, 150, 190), (95, 220, 147), (255, 110, 110), (62, 77, 130)
NACHT, ZIEGEL = (11, 16, 36), (38, 47, 84)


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
        self.sterne = [(self.zufall.random(), self.zufall.random(), self.zufall.random() * 9) for _ in range(90)]
        self.haeuser = [(self.zufall.randint(5, 11), self.zufall.randint(6, 15), self.zufall.random()) for _ in range(60)]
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
        return 17 + 10

    def _malen(self):
        with self.schloss:
            b, h = shutil.get_terminal_size()
            neu = (b, h) != self.groesse
            self.groesse = (b, h)
            self.bild += 1
            zeilen = self._haus(b) + self._tafel(b)
            aus = ["\x1b[?2026h", "\x1b[0m\x1b[2J" if neu else "\x1b7", "\x1b[?25l" if self.eingabe is None or neu else ""]
            grenze = 17 if self.eingabe is not None and not neu else len(zeilen)  # wer gerade tippt, wird nicht übermalt
            if neu:
                self.zuletzt = {}
            for i, z in enumerate(zeilen[:min(grenze, h)]):
                if self.zuletzt.get(i) != z:  # nur, was sich geändert hat
                    self.zuletzt[i] = z
                    aus.append(f"\x1b[{i + 1};1H{z}\x1b[0m")
            if self.eingabe is not None and neu:
                aus.append(f"\x1b[{17 + 9};{max(0, (b - 96) // 2) + 4}H\x1b[1;38;2;{GOLD[0]};{GOLD[1]};{GOLD[2]}m{self.eingabe}\x1b[0m\x1b[?25h")
            elif not neu:
                aus.append("\x1b8")
            aus.append("\x1b[?2026l")
            self._raus("".join(aus))

    def _haus(self, b):
        """17 Zeilen zu je zwei Bildpunkten: Himmel, Schriftzug, Dach, zwei Stockwerke, Straße."""
        H, n = 34, self.bild
        F = [[misch((8, 11, 30), (38, 34, 78), y / H) for _ in range(b)] for y in range(H)]

        def p(x, y, f, t=1.0):
            if 0 <= x < b and 0 <= y < H:
                F[y][x] = f if t >= 1 else misch(F[y][x], f, t)

        def kasten(x, y, w, h, f, t=1.0):
            for j in range(h):
                for i in range(w):
                    p(x + i, y + j, f, t)
        for sx, sy, s in self.sterne:
            hell = .35 + .5 * abs(((n * .12 + s) % 2) - 1)
            if not (int(sy * 20) < 9 and abs(sx * b - b / 2) < 38):  # nicht hinter der Schrift
                p(int(sx * b), int(sy * 20), (220, 228, 255), hell)
        for dy, w in enumerate((3, 5, 5, 5, 3)):  # Mond
            kasten(b - 14 + (5 - w) // 2, 2 + dy, w, 1, (250, 240, 205))
        p(b - 12, 4, (225, 212, 170)), p(b - 11, 5, (225, 212, 170))
        x = -2
        for w, h, s in self.haeuser:  # Nachbarhäuser
            kasten(x, 32 - h - 4, w, h + 4, (19, 24, 50))
            for j in range(32 - h - 2, 31, 3):
                for i in range(x + 1, x + w - 1, 2):
                    if (i * 7 + j * 13 + int(s * 97)) % 5 == 0:
                        p(i, j, (120, 104, 72))
            x += w + 1
            if x > b:
                break
        # Schriftzug
        wort = "IT-DASHBOARD"
        breite = sum(len(SCHRIFT[c].split("/")[0]) + 1 for c in wort) - 1
        x = (b - breite) // 2
        for c in wort:
            zeilen = SCHRIFT[c].split("/")
            for j, z in enumerate(zeilen):
                for i, q in enumerate(z):
                    if q == "#":
                        glanz = max(0, 1 - abs((x + i + j) - (n * 3 % (b * 2))) / 4)
                        p(x + i, 1 + j, misch(misch((255, 222, 120), (255, 122, 69), j / 6), (255, 255, 255), glanz * .8))
            x += len(zeilen[0]) + 1
        # Haus
        rw, links = 22, (b - (4 * 22 + 5)) // 2
        kasten(links - 1, 10, 4 * rw + 7, 2, (70, 82, 132))
        kasten(links, 12, 4 * rw + 5, 20, ZIEGEL)
        for etage, reihe in enumerate(HAUS):
            for i, k in enumerate(reihe):
                self._raum(p, kasten, k, links + 1 + i * (rw + 1), 12 + etage * 10, rw, n)
        kasten(0, 32, b, 1, (52, 60, 92)), kasten(0, 33, b, 1, (30, 35, 60))
        for bx in range(6, b, 24):  # Laternen und Bäume neben dem Haus
            if links - 5 < bx < links + 4 * rw + 9:
                continue
            kasten(bx, 25, 1, 7, (90, 98, 130)), kasten(bx - 1, 24, 3, 1, (255, 226, 150)), kasten(bx - 2, 25, 5, 5, (255, 214, 130), .12)
            if links - 13 < bx < links + 4 * rw:
                continue
            for j, w in enumerate((1, 3, 3, 5, 5)):
                kasten(bx + 8 - w // 2, 26 + j, w, 1, (34, 92, 66))
            p(bx + 8, 31, (92, 62, 40))
        for q in self.konfetti:
            q[1] += q[2]
            p(int(q[0] * b), int(q[1]), q[3])
        # Namen stehen auf den Geschossdecken
        schrift = {}
        for etage, reihe in enumerate(HAUS):
            for i, k in enumerate(reihe):
                name, an = f"{NAMEN[self.sprache][k]} · {ROLLE[self.sprache][k]}", self.licht[k]
                name = name if len(name) <= rw - 1 else NAMEN[self.sprache][k]
                ab = links + 1 + i * (rw + 1) + (rw - len(name)) // 2
                for j, c in enumerate(name):
                    schrift[10 + etage * 5, ab + j] = (c, rgb(FARBE[k]) if an == 2 else misch(ZIEGEL, TEXT, .85 if an == 1 else .38))
        aus = []
        for y in range(0, H, 2):
            z, vor, hinter = [], None, None
            for x in range(b):
                c, f = schrift.get((y // 2, x), ("▀", F[y][x]))
                g = F[y + 1][x]
                if g != hinter:
                    z.append(f"\x1b[48;2;{g[0]};{g[1]};{g[2]}m")
                    hinter = g
                if f != vor:
                    z.append(f"\x1b[38;2;{f[0]};{f[1]};{f[2]}m")
                    vor = f
                z.append(c)
            aus.append("".join(z))
        return aus

    def _raum(self, p, kasten, k, x, y, w, n):
        farbe, an = rgb(FARBE[k]), self.licht[k]
        if an < 2:
            kasten(x, y, w, 8, (17, 21, 44))
            kasten(x + 8, y + 5, 7, 1, (32, 38, 66)), kasten(x + 10, y + 3, 3, 2, (28, 34, 60))
            if an == 1:  # hier wird gerade eingerichtet: Taschenlampe
                mitte = x + 2 + int((w - 5) * abs(((n * .07) % 2) - 1))
                for j in range(8):
                    for i in range(-3, 4):
                        if x <= mitte + i < x + w:
                            p(mitte + i, y + j, farbe, max(0, .75 - abs(i) * .2))
                if n % 4 < 2:
                    p(x + 1, y, farbe)
            return
        for j in range(7):
            kasten(x, y + j, w, 1, misch(misch(farbe, (255, 240, 210), .15), (20, 24, 52), .5 + j * .035))
        kasten(x, y + 7, w, 1, misch(farbe, (24, 26, 50), .72))
        kasten(x + 9, y, 4, 1, (255, 246, 214)), kasten(x + 7, y + 1, 8, 2, (255, 240, 200), .16)  # Lampe
        # Schreibtisch, Bildschirm, Mensch
        kasten(x + 7, y + 5, 9, 1, (176, 122, 78)), p(x + 7, y + 6, (110, 74, 48)), p(x + 15, y + 6, (110, 74, 48))
        kasten(x + 12, y + 3, 3, 2, (24, 28, 52)), p(x + 13, y + 3, misch(farbe, (255, 255, 255), .5 if (n // 5 + x) % 3 else .9))
        nickt = 1 if (n // 9 + x) % 6 == 0 else 0
        kasten(x + 9, y + 1 + nickt, 2, 1, rgb(HAAR[k])), kasten(x + 9, y + 2 + nickt, 2, 1, (240, 200, 165)), kasten(x + 8, y + 3 + nickt, 4, 2 - nickt, misch(farbe, (255, 255, 255), .2))
        self._deko(p, kasten, k, x, y, n)

    @staticmethod
    def _deko(p, kasten, k, x, y, n):
        """Links etwas, woran man das Fach erkennt, rechts eine Pflanze oder ein Regal."""
        grau, weiss = (58, 66, 104), (236, 240, 255)
        if k == "onprem" or k == "network":
            for i in (1, 4) if k == "onprem" else (1,):
                kasten(x + i, y + 1, 2, 6, (26, 30, 54))
                for j in range(5):
                    p(x + i + (j + n // 3) % 2, y + 1 + j, (95, 220, 147) if (n // 2 + j * 3 + i) % 5 else (255, 193, 69))
            if k == "network":
                for j, w in enumerate((3, 1)):
                    kasten(x + 4 + j, y + 2 + j, w, 1, weiss, .4 + .5 * ((n // 4 + j) % 2))
        elif k == "cloud":
            kasten(x + 2, y + 2, 3, 1, weiss), kasten(x + 1, y + 3, 5, 1, weiss)
            p(x + 2 + n // 3 % 3, y + 4 + n // 3 % 2, (47, 211, 221))
        elif k == "docs":
            kasten(x + 1, y + 1, 5, 6, (96, 62, 40))
            for j in (1, 3, 5):
                for i in range(5):
                    p(x + 1 + i, y + j, [(255, 122, 69), (63, 169, 255), (157, 131, 255), (79, 220, 140), (255, 93, 143)][(i + j) % 5])
        elif k == "security":
            for j, w in enumerate((5, 5, 3, 1)):
                kasten(x + 1 + (5 - w) // 2, y + 1 + j, w, 1, weiss if j else (255, 193, 69))
        elif k == "compliance":
            kasten(x + 1, y + 1, 5, 4, weiss), kasten(x + 2, y + 2, 3, 1, grau), kasten(x + 2, y + 3, 2, 1, grau)
        elif k == "pc":
            kasten(x + 1, y + 1, 5, 3, (24, 28, 52)), kasten(x + 3, y + 4, 1, 1, grau)
            for i in range(3):
                p(x + 2 + i, y + 2, (195, 224, 79), .4 + .6 * ((n // 3 + i) % 3 == 0))
        else:
            kasten(x + 1, y + 1, 5, 3, (24, 28, 52))
            for i in range(4):
                kasten(x + 1 + i, y + 3 - (i * 2 + n // 8) % 3, 1, 1, (255, 193, 69))
        kasten(x + 19, y + 3, 2, 2, (54, 150, 92)), p(x + 18, y + 4, (72, 180, 110)), kasten(x + 19, y + 5, 2, 2, (190, 98, 62))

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
