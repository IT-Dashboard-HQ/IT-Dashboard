"""QR-Code als SVG, nur mit der Standardbibliothek. Byte-Modus, Fehlerkorrektur M, Versionen 1 bis 10 (bis 213 Zeichen).

Der Authenticator-Schlüssel soll nicht abgetippt werden und den PC auch nicht verlassen,
deshalb entsteht das Bild hier und nicht bei einem Dienst im Netz.
"""
# je Version: Prüfwörter je Block, Blockgrößen (Datenwörter)
BLOECKE = {1: (10, [16]), 2: (16, [28]), 3: (26, [44]), 4: (18, [32] * 2), 5: (24, [43] * 2), 6: (16, [27] * 4),
           7: (18, [31] * 4), 8: (22, [38] * 2 + [39] * 2), 9: (22, [36] * 3 + [37] * 2), 10: (26, [43] * 4 + [44])}
MITTEN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50]}
MASKEN = [lambda x, y: (x + y) % 2, lambda x, y: y % 2, lambda x, y: x % 3, lambda x, y: (x + y) % 3, lambda x, y: (x // 3 + y // 2) % 2,
          lambda x, y: x * y % 2 + x * y % 3, lambda x, y: (x * y % 2 + x * y % 3) % 2, lambda x, y: ((x + y) % 2 + x * y % 3) % 2]


def _mal(a, b):
    r = 0
    for i in range(7, -1, -1):
        r = (r << 1) ^ ((r >> 7) * 0x11D)
        r ^= ((b >> i) & 1) * a
    return r


def _pruefwoerter(daten, n):
    teiler, wurzel = [0] * (n - 1) + [1], 1
    for _ in range(n):
        for j in range(n):
            teiler[j] = _mal(teiler[j], wurzel) ^ (teiler[j + 1] if j + 1 < n else 0)
        wurzel = _mal(wurzel, 2)
    rest = [0] * n
    for b in daten:
        f = b ^ rest.pop(0)
        rest.append(0)
        rest = [r ^ _mal(t, f) for r, t in zip(rest, teiler)]
    return rest


def _woerter(roh):
    for v, (pruef, groessen) in BLOECKE.items():
        platz, laenge = sum(groessen), 8 if v < 10 else 16
        if 4 + laenge + 8 * len(roh) <= platz * 8:
            break
    else:
        raise ValueError("Text too long for the QR code")
    bits = "0100" + format(len(roh), f"0{laenge}b") + "".join(format(b, "08b") for b in roh)
    bits += "0" * min(4, platz * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    daten = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    daten += [(0xEC, 0x11)[i % 2] for i in range(platz - len(daten))]
    bloecke, i = [], 0
    for g in groessen:
        bloecke.append(daten[i:i + g])
        i += g
    ecc = [_pruefwoerter(b, pruef) for b in bloecke]
    aus = [b[i] for i in range(max(groessen)) for b in bloecke if i < len(b)]
    return v, aus + [e[i] for i in range(pruef) for e in ecc]


def matrix(text):
    v, woerter = _woerter(text.encode("utf-8"))
    n = 17 + 4 * v
    feld = [[False] * n for _ in range(n)]
    fest = [[False] * n for _ in range(n)]

    def setze(x, y, an):
        feld[y][x], fest[y][x] = bool(an), True

    for i in range(n):
        setze(6, i, i % 2 == 0)
        setze(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if 0 <= cx + dx < n and 0 <= cy + dy < n:
                    setze(cx + dx, cy + dy, max(abs(dx), abs(dy)) not in (2, 4))
    m = MITTEN[v]
    for i, cy in enumerate(m):
        for j, cx in enumerate(m):
            if (i, j) not in ((0, 0), (0, len(m) - 1), (len(m) - 1, 0)):
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        setze(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)

    def format_schreiben(maske):
        wert = rest = maske  # Stufe M hat die Kennung 00
        for _ in range(10):
            rest = (rest << 1) ^ ((rest >> 9) * 0x537)
        b = [((wert << 10 | rest) ^ 0x5412) >> i & 1 for i in range(15)]
        for i in range(6):
            setze(8, i, b[i])
        setze(8, 7, b[6]), setze(8, 8, b[7]), setze(7, 8, b[8])
        for i in range(9, 15):
            setze(14 - i, 8, b[i])
        for i in range(8):
            setze(n - 1 - i, 8, b[i])
        for i in range(8, 15):
            setze(8, n - 15 + i, b[i])
        setze(8, n - 8, True)

    format_schreiben(0)
    if v >= 7:
        rest = v
        for _ in range(12):
            rest = (rest << 1) ^ ((rest >> 11) * 0x1F25)
        for i in range(18):
            an = (v << 12 | rest) >> i & 1
            setze(n - 11 + i % 3, i // 3, an)
            setze(i // 3, n - 11 + i % 3, an)
    bits = [w >> i & 1 for w in woerter for i in range(7, -1, -1)]
    k = 0
    for rechts in range(n - 1, 0, -2):
        rechts -= rechts <= 6
        for senk in range(n):
            y = n - 1 - senk if (rechts + 1) & 2 == 0 else senk
            for x in (rechts, rechts - 1):
                if not fest[y][x] and k < len(bits):
                    feld[y][x] = bool(bits[k])
                    k += 1

    def strafe(f):
        s = 0
        for reihen in (f, list(zip(*f))):
            for r in reihen:
                lauf = 1
                for a, b in zip(r, r[1:]):
                    lauf = lauf + 1 if a == b else 1
                    s += 3 if lauf == 5 else lauf > 5
                t = "".join("1" if z else "0" for z in r)
                s += 40 * sum(t.startswith(p, i) for p in ("10111010000", "00001011101") for i in range(n))
        s += 3 * sum(f[y][x] == f[y][x + 1] == f[y + 1][x] == f[y + 1][x + 1] for y in range(n - 1) for x in range(n - 1))
        return s + 10 * int(abs(sum(map(sum, f)) * 20 - n * n * 10) / (n * n))

    beste = None
    for nr, maske in enumerate(MASKEN):
        format_schreiben(nr)
        f = [[feld[y][x] ^ (not fest[y][x] and maske(x, y) == 0) for x in range(n)] for y in range(n)]
        s = strafe(f)
        if beste is None or s < beste[0]:
            beste = (s, f)
    return beste[1]


def svg(text, rand=4):
    f = matrix(text)
    n = len(f) + 2 * rand
    weg = "".join(f"M{x + rand} {y + rand}h1v1h-1z" for y, r in enumerate(f) for x, an in enumerate(r) if an)
    return f'<svg class="qr" viewBox="0 0 {n} {n}" role="img" aria-label="QR code for the authenticator app"><path fill="#fff" d="M0 0h{n}v{n}H0z"/><path fill="#000" d="{weg}"/></svg>'
