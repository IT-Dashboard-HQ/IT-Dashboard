"""Verschlüsselung für das Dashboard im Heimnetz: Zertifikat anlegen und Verbindungen absichern.

Die Verschlüsselung selbst macht OpenSSL aus Python (Modul ssl). Hier steht nur, was Python nicht
mitbringt: zwei Schlüssel ziehen und zwei Zertifikate schreiben (ECDSA P-256, X.509).
Danach prüft OpenSSL das Ergebnis mit einer echten Probeverbindung. Erst dann wird es gespeichert.

Zwei Schutzmaßnahmen, weil dieses Zertifikat auf dem Handy als vertrauenswürdig installiert wird:
- Der Schlüssel der Zertifizierungsstelle wird nie gespeichert. Er stellt genau ein Zertifikat aus
  und ist danach weg. Niemand kann mit ihr später weitere Zertifikate ausstellen.
- Sie gilt ausdrücklich nur für die Adresse dieses PCs, nicht für Seiten im Internet.
"""
import base64
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import shutil
import ssl
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

ORDNER = Path(__file__).resolve().parent / "certificate"
STELLE, KETTE, SCHLUESSEL, ANGABEN = "it-dashboard-ca.crt", "certificate.pem", "key.pem", "details.json"
TAGE = 820                     # iPhones lehnen Serverzertifikate über 825 Tage ab
PLATZHALTER = "it-dashboard.home.arpa"  # einziger erlaubter Name, home.arpa ist für Heimnetze reserviert und führt nie ins Internet
SPERRE = threading.Lock()


# --------------------------------------------------------------- ECDSA auf der Kurve P-256

P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
     0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)


def _plus(a, b):
    if a is None or b is None:
        return a or b
    if a[0] == b[0]:
        if (a[1] + b[1]) % P == 0:
            return None
        m = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P)
    else:
        m = (b[1] - a[1]) * pow(b[0] - a[0], -1, P)
    x = (m * m - a[0] - b[0]) % P
    return x, (m * (a[0] - x) - a[1]) % P


def _mal(k, punkt=G):
    summe = None
    while k:
        if k & 1:
            summe = _plus(summe, punkt)
        punkt, k = _plus(punkt, punkt), k >> 1
    return summe


def _einmalzahl(d, pruef):
    """RFC 6979: Die Einmalzahl folgt aus Schlüssel und Inhalt, sie kann sich nie unbemerkt wiederholen."""
    x, h = d.to_bytes(32, "big"), (int.from_bytes(pruef, "big") % N).to_bytes(32, "big")
    k, v = b"\0" * 32, b"\1" * 32
    for trenner in (b"\0", b"\1"):
        k = hmac.new(k, v + trenner + x + h, "sha256").digest()
        v = hmac.new(k, v, "sha256").digest()
    while True:
        v = hmac.new(k, v, "sha256").digest()
        zahl = int.from_bytes(v, "big")
        if 0 < zahl < N:
            return zahl
        k = hmac.new(k, v + b"\0", "sha256").digest()
        v = hmac.new(k, v, "sha256").digest()


def unterschreiben(d, daten):
    pruef = hashlib.sha256(daten).digest()
    k = _einmalzahl(d, pruef)
    r = _mal(k)[0] % N
    s = pow(k, -1, N) * (int.from_bytes(pruef, "big") + r * d) % N
    return _folge(_zahl(r), _zahl(s))


def neuer_schluessel():
    d = secrets.randbelow(N - 1) + 1
    x, y = _mal(d)
    return d, b"\4" + x.to_bytes(32, "big") + y.to_bytes(32, "big")


# --------------------------------------------------------------- ASN.1 (DER)

def _der(art, inhalt):
    n = len(inhalt)
    laenge = bytes([n]) if n < 128 else (lambda b: bytes([128 | len(b)]) + b)(n.to_bytes((n.bit_length() + 7) // 8, "big"))
    return bytes([art]) + laenge + inhalt


def _folge(*teile):
    return _der(0x30, b"".join(teile))


def _zahl(z):
    return _der(2, z.to_bytes(z.bit_length() // 8 + 1, "big"))


def _oid(text):
    a, b, *rest = map(int, text.split("."))
    aus = bytes([a * 40 + b])
    for z in rest:
        teile = [z & 127]
        while z := z >> 7:
            teile.append(z & 127 | 128)
        aus += bytes(reversed(teile))
    return _der(6, aus)


def _bits(inhalt, frei=0):
    return _der(3, bytes([frei]) + inhalt)


def _zeit(t):
    return _der(0x17, t.strftime("%y%m%d%H%M%SZ").encode()) if t.year < 2050 else _der(0x18, t.strftime("%Y%m%d%H%M%SZ").encode())


def _name(cn):
    return _folge(_der(0x31, _folge(_oid("2.5.4.3"), _der(0x0C, cn.encode("utf-8")))))


def _zusatz(oid, inhalt, zwingend=False):
    return _folge(_oid(oid), _der(1, b"\xff") if zwingend else b"", _der(4, inhalt))


ECDSA = _folge(_oid("1.2.840.10045.4.3.2"))
KURVE = _folge(_oid("1.2.840.10045.2.1"), _oid("1.2.840.10045.3.1.7"))


def _kennung(oeffentlich):
    return hashlib.sha1(oeffentlich).digest()  # nur eine Kennung, keine Sicherheitsfunktion


def _zertifikat(name, aussteller, oeffentlich, unterschrift, ab, bis, zusaetze):
    kern = _folge(_der(0xA0, _zahl(2)), _zahl(secrets.randbits(127) | 1 << 126), ECDSA, _name(aussteller), _folge(_zeit(ab), _zeit(bis)),
                  _name(name), _folge(KURVE, _bits(oeffentlich)), _der(0xA3, _folge(*zusaetze)))
    return _folge(kern, ECDSA, _bits(unterschreiben(unterschrift, kern)))


def _pem(art, der):
    b = base64.b64encode(der).decode()
    return f"-----BEGIN {art}-----\n" + "\n".join(b[i:i + 64] for i in range(0, len(b), 64)) + f"\n-----END {art}-----\n"


def ausstellen(adressen, jetzt=None):
    """Zertifizierungsstelle und ein Zertifikat für diese IPv4-Adressen. Der Schlüssel der Stelle verlässt diese Funktion nicht."""
    ips = [ipaddress.IPv4Address(a).packed for a in adressen]
    jetzt = jetzt or datetime.now(timezone.utc)
    ab, bis = jetzt - timedelta(days=1), jetzt + timedelta(days=TAGE)
    stelle, stelle_offen = neuer_schluessel()
    server, server_offen = neuer_schluessel()
    cn = f"IT-Dashboard {jetzt.strftime('%Y-%m-%d')}"
    nur = _folge(_der(0xA0, b"".join([_folge(_der(0x87, ip + b"\xff" * 4)) for ip in ips] + [_folge(_der(0x82, PLATZHALTER.encode()))])))
    ca = _zertifikat(cn, cn, stelle_offen, stelle, ab, bis, [
        _zusatz("2.5.29.19", _folge(_der(1, b"\xff"), _zahl(0)), True),          # darf ausstellen, aber keine weitere Stelle
        _zusatz("2.5.29.15", _bits(b"\x06", 1), True),                            # nur Zertifikate und Sperrlisten unterschreiben
        _zusatz("2.5.29.30", nur, True),                                          # nur für diese Adressen
        _zusatz("2.5.29.14", _der(4, _kennung(stelle_offen)))])
    blatt = _zertifikat("Dashboard", cn, server_offen, stelle, ab, bis, [
        _zusatz("2.5.29.19", _folge(), True),
        _zusatz("2.5.29.15", _bits(b"\x80", 7), True),                            # nur unterschreiben
        _zusatz("2.5.29.37", _folge(_oid("1.3.6.1.5.5.7.3.1"))),                  # nur als Server
        _zusatz("2.5.29.17", _folge(*[_der(0x87, ip) for ip in ips], _der(0x82, PLATZHALTER.encode()))),  # Apple verlangt zusätzlich einen Namen
        _zusatz("2.5.29.35", _folge(_der(0x80, _kennung(stelle_offen)))),
        _zusatz("2.5.29.14", _der(4, _kennung(server_offen)))])
    geheim = _folge(_zahl(0), KURVE, _der(4, _folge(_zahl(1), _der(4, server.to_bytes(32, "big")), _der(0xA1, _bits(server_offen)))))
    return ca, blatt, geheim, bis


# --------------------------------------------------------------- Anlegen, prüfen, laden

def _kontext(ordner):
    k = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    k.minimum_version = ssl.TLSVersion.TLSv1_2
    k.set_ciphers("ECDHE+AESGCM:ECDHE+CHACHA20")
    k.options |= ssl.OP_NO_COMPRESSION | ssl.OP_NO_RENEGOTIATION
    k.set_alpn_protocols(["http/1.1"])
    k.load_cert_chain(ordner / KETTE, ordner / SCHLUESSEL)
    return k


def probe(ordner, adresse):
    """Eine echte Verbindung im Speicher: Nimmt ein Gerät, das nur diese Stelle kennt, das Zertifikat an?"""
    kunde = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    kunde.load_verify_locations(cadata=(ordner / STELLE).read_bytes())
    a, b = ssl.MemoryBIO(), ssl.MemoryBIO()
    s, k = _kontext(ordner).wrap_bio(a, b, server_side=True), kunde.wrap_bio(b, a, server_hostname=adresse)
    offen = [k, s]
    for _ in range(12):
        for seite in list(offen):
            try:
                seite.do_handshake()
                offen.remove(seite)
            except ssl.SSLWantReadError:
                pass
        if not offen:
            return
    raise ssl.SSLError("Test connection failed")


def anlegen(adressen):
    """Neues Zertifikat erstellen. Das alte bleibt gültig, bis das neue die Probe bestanden hat."""
    with SPERRE:
        neu = ORDNER.with_name("certificate.new")
        shutil.rmtree(neu, ignore_errors=True)
        neu.mkdir()
        try:
            ca, blatt, geheim, bis = ausstellen(adressen)
            (neu / STELLE).write_bytes(ca)
            (neu / KETTE).write_text(_pem("CERTIFICATE", blatt), encoding="ascii")
            griff = os.open(neu / SCHLUESSEL, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(griff, "w", encoding="ascii") as datei:
                datei.write(_pem("PRIVATE KEY", geheim))
            (neu / ANGABEN).write_text(json.dumps({"adressen": list(adressen), "bis": bis.timestamp()}), encoding="utf-8")
            for a in adressen:
                probe(neu, a)
            ORDNER.mkdir(exist_ok=True)
            for name in (SCHLUESSEL, KETTE, STELLE, ANGABEN):
                os.replace(neu / name, ORDNER / name)
        finally:
            shutil.rmtree(neu, ignore_errors=True)


def laden():
    """Fertiger Kontext für Verbindungen aus dem Heimnetz, oder None, wenn es kein brauchbares Zertifikat gibt."""
    try:
        return _kontext(ORDNER)
    except (OSError, ValueError):  # ssl.SSLError ist ein OSError
        return None


def stelle():
    try:
        return (ORDNER / STELLE).read_bytes()
    except OSError:
        return b""


def angaben():
    """Was auf der Seite „Passwort und Anmeldung“ steht."""
    try:
        a = json.loads((ORDNER / ANGABEN).read_text(encoding="utf-8"))
        abdruck = hashlib.sha256(stelle()).hexdigest().upper()
        return {"adressen": [str(x) for x in a["adressen"]], "bis": float(a["bis"]), "abdruck": " ".join(abdruck[i:i + 4] for i in range(0, 64, 4))}
    except (OSError, ValueError, KeyError, TypeError):
        return None
