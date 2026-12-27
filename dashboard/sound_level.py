"""Schreibt zwanzigmal je Sekunde den Ausgabepegel von Windows: links und rechts, 0 bis 1.

Es wird nur die Lautstärke gelesen, die auch der Windows-Mixer anzeigt, und zwar die
des lautesten Ausgabegeräts. Kein Ton wird aufgenommen. Das Dashboard startet das Programm, solange im Chefbüro Musik läuft.
"""
import ctypes
import sys
import time
import uuid

ZEIGER = ctypes.POINTER(ctypes.c_void_p)


def guid(text):
    return ctypes.create_string_buffer(uuid.UUID(text).bytes_le, 16)


def ruf(objekt, nummer, *arten):
    """Methode aus der Tabelle eines COM-Objekts."""
    tabelle = ctypes.cast(objekt, ctypes.POINTER(ZEIGER))[0]
    return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *arten)(tabelle[nummer])


def pruefen(ergebnis):
    if ergebnis < 0:
        raise OSError(f"0x{ergebnis & 0xFFFFFFFF:08x}")


def frei(objekt):
    if objekt:
        ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(ctypes.cast(objekt, ctypes.POINTER(ZEIGER))[0][2])(objekt)


def oeffnen():
    """Pegelmesser aller aktiven Ausgabegeräte. Der Browser spielt nicht immer auf dem Standardgerät."""
    liste, geraete, zahl, messer = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_uint(), []
    pruefen(ctypes.windll.ole32.CoCreateInstance(
        guid("BCDE0395-E52F-467C-8E3D-C4579291692E"), None, 23, guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), ctypes.byref(liste)))
    pruefen(ruf(liste, 3, ctypes.c_int, ctypes.c_ulong, ZEIGER)(liste, 0, 1, ctypes.byref(geraete)))
    pruefen(ruf(geraete, 3, ctypes.POINTER(ctypes.c_uint))(geraete, ctypes.byref(zahl)))
    for i in range(zahl.value):
        geraet, m, n = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_uint()
        try:
            pruefen(ruf(geraete, 4, ctypes.c_uint, ZEIGER)(geraete, i, ctypes.byref(geraet)))
            pruefen(ruf(geraet, 3, ctypes.c_char_p, ctypes.c_ulong, ctypes.c_void_p, ZEIGER)(
                geraet, guid("C02216F6-8C67-4B5B-9D00-D008E73E0064"), 23, None, ctypes.byref(m)))
            pruefen(ruf(m, 4, ctypes.POINTER(ctypes.c_uint))(m, ctypes.byref(n)))
            messer.append((m, n.value, (ctypes.c_float * max(1, n.value))()))
        except OSError:
            pass  # Gerät gerade nicht bereit
        frei(geraet)
    frei(geraete)
    frei(liste)
    return messer


def pegel(messer):
    links = rechts = 0
    for m, n, werte in messer:
        pruefen(ruf(m, 5, ctypes.c_uint, ctypes.POINTER(ctypes.c_float))(m, n, werte))
        l, r = werte[0], werte[1 if n > 1 else 0]
        if l + r > links + rechts:
            links, rechts = l, r
    return links, rechts


def main():
    ctypes.windll.ole32.CoInitializeEx(None, 0)
    messer, bis = [], 0
    while True:
        try:
            if time.monotonic() >= bis:  # alle 30 Sekunden, damit neu angesteckte Geräte dazukommen
                alt, messer, bis = messer, oeffnen(), time.monotonic() + 30
                for m, _, _ in alt:
                    frei(m)
            links, rechts = pegel(messer)
        except OSError:  # Gerät weg
            links, rechts, bis = 0, 0, 0
            time.sleep(1)
        sys.stdout.write(f"{links:.3f} {rechts:.3f}\n")
        sys.stdout.flush()
        time.sleep(0.05)


main()
