"""Prüft, ob eine Version wirklich vom Projekt stammt: Ed25519 nach RFC 8032, nur mit Python selbst.

Unterschrieben wird package-info.json, darin stehen Version und Prüfsumme jeder Datei. Die Unterschrift steht im Kommentar der ZIP-Datei: So bleibt es eine einzige
Datei, und ältere Versionen des Dashboards können sie weiter lesen. Der geheime Schlüssel liegt nur beim Besitzer des Projekts, nicht bei GitHub. Wer sich dort
Zugang verschafft, kann deshalb eine Datei hochladen, aber keine, die ein Dashboard annimmt. Unterschreiben: tools/sign.py
"""
import base64
import binascii
import hashlib

# Öffentliche Schlüssel des Projekts. Mehrere sind möglich, damit sich ein Schlüssel ablösen lässt: erst beide, später nur den neuen
SCHLUESSEL = ("476d9b8a15e48a6bc5cf4ad5c782f4eca2b94fb5b66d5b209ced087d5415da07",)

MARKE = b"IT-Dashboard signature 1: "
KOPF = b"IT-Dashboard release 1\n"

P, L = 2 ** 255 - 19, 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
WURZEL = pow(2, (P - 1) // 4, P)


def _plus(a, b):
    e, f = (a[1] - a[0]) * (b[1] - b[0]) % P, (a[1] + a[0]) * (b[1] + b[0]) % P
    g, h = 2 * a[3] * b[3] * D % P, 2 * a[2] * b[2] % P
    x, y, z, t = f - e, h - g, h + g, f + e
    return x * y % P, z * t % P, y * z % P, x * t % P


def _mal(s, q):
    r = (0, 1, 1, 0)
    while s:
        if s & 1:
            r = _plus(r, q)
        q, s = _plus(q, q), s >> 1
    return r


def _x(y, zeichen):
    if y >= P:
        return None
    xx = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P:
        x = x * WURZEL % P
    if (x * x - xx) % P or not x and zeichen:
        return None
    return P - x if x & 1 != zeichen else x


GY = 4 * pow(5, P - 2, P) % P
GX = _x(GY, 0)
G = (GX, GY, 1, GX * GY % P)


def _packen(q):
    z = pow(q[2], P - 2, P)
    return (q[1] * z % P | (q[0] * z % P & 1) << 255).to_bytes(32, "little")


def _entpacken(b):
    n = int.from_bytes(b, "little")
    y, x = n & (1 << 255) - 1, None
    x = _x(y, n >> 255)
    return None if x is None else (x, y, 1, x * y % P)


def _zahl(*teile):
    return int.from_bytes(hashlib.sha512(b"".join(teile)).digest(), "little") % L


def stimmt(oeffentlich, text, unterschrift):
    """True nur, wenn diese Unterschrift mit genau diesem Schlüssel für genau diesen Text gemacht wurde."""
    if len(oeffentlich) != 32 or len(unterschrift) != 64:
        return False
    a, r, s = _entpacken(oeffentlich), _entpacken(unterschrift[:32]), int.from_bytes(unterschrift[32:], "little")
    if not a or not r or s >= L or _packen(_mal(8, a)) == _packen((0, 1, 1, 0)):  # auch keine entarteten Schlüssel
        return False
    links, rechts = _mal(s, G), _plus(r, _mal(_zahl(unterschrift[:32], oeffentlich, text), a))
    return (links[0] * rechts[2] - rechts[0] * links[2]) % P == 0 and (links[1] * rechts[2] - rechts[1] * links[2]) % P == 0


def echt(angaben, kommentar, schluessel=None):
    """angaben: package-info.json, wie sie in der ZIP-Datei steht. kommentar: der Kommentar der ZIP-Datei."""
    if not kommentar.startswith(MARKE):
        return False
    try:
        u = base64.b64decode(kommentar[len(MARKE):], validate=True)
        return any(stimmt(bytes.fromhex(k), KOPF + angaben, u) for k in (SCHLUESSEL if schluessel is None else schluessel))
    except (binascii.Error, ValueError):
        return False
