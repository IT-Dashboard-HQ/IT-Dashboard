"""Unterschreibt eine Version. Läuft nur auf dem Rechner des Besitzers, der Schlüssel verlässt ihn nie.

  python tools/sign.py --new-key            legt den Schlüssel an, einmal
  python tools/sign.py it-dashboard-….zip   unterschreibt die Datei (ohne Angabe: die neueste neben diesem Programm)
  python tools/sign.py --check …zip         zeigt, ob die Unterschrift stimmt

Der Schlüssel liegt in „IT-Dashboard signing key“ im Benutzerordner, geschützt mit einer Passphrase (scrypt). Ohne sie ist die Datei wertlos, auch eine Kopie davon.
"""
import base64
import ctypes
import getpass
import hashlib
import hmac
import json
import os
import re
import secrets
import sys
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(p) for p in (HIER, HIER.parent / "it-dashboard") if (p / "signature.py").exists()]
import signature as S  # noqa: E402

ORT = Path(os.environ.get("IT_DASHBOARD_KEY", Path.home() / "IT-Dashboard signing key" / "release-key.json"))
INFO = "it-dashboard/package-info.json"
try:
    DE = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff == 7
except AttributeError:
    DE = os.environ.get("LANG", "").startswith("de")


def t(en, de):
    return de if DE else en


# ---------------------------------------------------------------- Rechnen

def teile(samen):
    h = hashlib.sha512(samen).digest()
    a = int.from_bytes(h[:32], "little") & (1 << 254) - 8 | 1 << 254
    return a, h[32:]


def oeffentlich(samen):
    return S._packen(S._mal(teile(samen)[0], S.G))


def unterschreiben(samen, text):
    a, vorn = teile(samen)
    pub, r = S._packen(S._mal(a, S.G)), S._zahl(vorn, text)
    rr = S._packen(S._mal(r, S.G))
    return rr + ((r + S._zahl(rr, pub, text) * a) % S.L).to_bytes(32, "little")


# ---------------------------------------------------------------- Schlüsseldatei

def ableiten(phrase, salz):
    d = hashlib.scrypt(phrase.encode("utf-8"), salt=salz, n=2 ** 17, r=8, p=1, maxmem=2 ** 28, dklen=64)
    return d[:32], d[32:]


def verschliessen(samen, phrase):
    salz = secrets.token_bytes(32)  # je Datei neu: Der abgeleitete Schlüssel wird nur für diesen einen Wert benutzt
    a, b = ableiten(phrase, salz)
    zu = bytes(x ^ y for x, y in zip(samen, a))
    return {"what": "IT-Dashboard signing key. Never upload, never share.", "public": oeffentlich(samen).hex(), "salt": salz.hex(), "locked": zu.hex(), "check": hmac.new(b, salz + zu, "sha256").hexdigest()}


def oeffnen(d, phrase):
    salz, zu = bytes.fromhex(d["salt"]), bytes.fromhex(d["locked"])
    a, b = ableiten(phrase, salz)
    if not hmac.compare_digest(hmac.new(b, salz + zu, "sha256").hexdigest(), d["check"]):
        return None
    samen = bytes(x ^ y for x, y in zip(zu, a))
    return samen if oeffentlich(samen).hex() == d["public"] else None


# ---------------------------------------------------------------- ZIP-Datei

def siegeln(datei, samen):
    with zipfile.ZipFile(datei) as z:
        angaben = z.read(INFO)
    with zipfile.ZipFile(datei, "a") as z:
        z.comment = S.MARKE + base64.b64encode(unterschreiben(samen, S.KOPF + angaben))


def lesen(datei, schluessel):
    """(Version, Unterschrift stimmt)"""
    with zipfile.ZipFile(datei) as z:
        angaben = z.read(INFO)
        return json.loads(angaben)["version"], S.echt(angaben, z.comment, schluessel)


# ---------------------------------------------------------------- Bedienung

def neuer_schluessel():
    if ORT.exists():
        print(t(f"There already is a key: {ORT}\nIt was not touched.", f"Es gibt schon einen Schlüssel: {ORT}\nEr wurde nicht angefasst."))
        return 1
    print(t("Choose a passphrase, at least four words or 16 characters. You do not see it while typing.\nKeep it in your password manager. Nobody can restore it.",
            "Denk dir eine Passphrase aus, mindestens vier Wörter oder 16 Zeichen. Beim Tippen siehst du nichts, das ist normal.\nHeb sie im Passwortmanager auf. Niemand kann sie wiederherstellen."))
    while True:
        a = getpass.getpass(t("Passphrase: ", "Passphrase: "))
        if len(a) < 16:
            print(t("Too short, please at least 16 characters.", "Zu kurz, bitte mindestens 16 Zeichen."))
        elif a != getpass.getpass(t("Again: ", "Noch einmal: ")):
            print(t("Not the same. Once more.", "Das war nicht gleich. Bitte noch einmal."))
        else:
            break
    samen = secrets.token_bytes(32)
    ORT.parent.mkdir(parents=True, exist_ok=True)
    with os.fdopen(os.open(ORT, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        json.dump(verschliessen(samen, a), f, indent=1)
    if oeffnen(json.loads(ORT.read_text(encoding="utf-8")), a) != samen:
        ORT.unlink()
        print(t("Reading it back failed. Nothing was kept.", "Beim Zurücklesen stimmte etwas nicht. Es wurde nichts behalten."))
        return 1
    offen = ORT.with_name("public-key.txt")
    offen.write_text(oeffentlich(samen).hex() + "\n", encoding="utf-8")
    print(t(f"\nDone.\n1. Keep a copy of this file in a safe place, for example your password manager: {ORT}\n2. Public part, may be seen by anyone: {offen}",
            f"\nFertig.\n1. Heb eine Kopie dieser Datei sicher auf, zum Beispiel im Passwortmanager: {ORT}\n2. Der öffentliche Teil, den darf jeder sehen: {offen}"))
    return 0


def finden():
    gefunden = {}
    for ordner in (HIER, HIER.parent / "release", Path.cwd()):
        for f in ordner.glob("it-dashboard-*.zip"):
            if m := re.fullmatch(r"it-dashboard-(\d+)\.(\d+)\.(\d+)\.zip", f.name):
                gefunden[tuple(map(int, m.groups()))] = f
    return gefunden[max(gefunden)] if gefunden else None


def main(arg):
    if arg[:1] == ["--new-key"]:
        return neuer_schluessel()
    pruefen = arg[:1] == ["--check"]
    arg = arg[1:] if pruefen else arg
    datei = Path(arg[0]) if arg else finden()
    if not datei or not datei.is_file():
        print(t("No file it-dashboard-….zip found.", "Keine Datei it-dashboard-….zip gefunden."))
        return 1
    if not ORT.exists():
        print(t("There is no key yet. Start with --new-key.", "Es gibt noch keinen Schlüssel. Starte zuerst „1 Schluessel anlegen“."))
        return 1
    d = json.loads(ORT.read_text(encoding="utf-8"))
    version, gut = lesen(datei, (d["public"],))
    if not pruefen:
        print(t(f"Signing version {version}\n{datei}", f"Unterschreibe Version {version}\n{datei}"))
        for _ in range(3):
            samen = oeffnen(d, getpass.getpass("Passphrase: "))
            if samen:
                break
            print(t("That is not the right passphrase.", "Das ist nicht die richtige Passphrase."))
        else:
            return 1
        siegeln(datei, samen)
        version, gut = lesen(datei, (d["public"],))
    print(f"SHA-256: {hashlib.sha256(datei.read_bytes()).hexdigest()}")
    print(t("The signature is right." if gut else "NOT SIGNED with your key.", "Die Unterschrift stimmt." if gut else "NICHT mit deinem Schlüssel unterschrieben."))
    return 0 if gut else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
