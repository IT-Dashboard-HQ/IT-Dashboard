"""Schreibt CHANGELOG.md und CHANGELOG.de.md in die Webseiten docs/index.html und docs/de/index.html.
Der Changelog wird nur in den beiden .md-Dateien gepflegt. Danach: python3 tools/website.py      Nur prüfen: --pruefen"""
import html
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SEITEN = (("CHANGELOG.md", "docs/index.html", "Not released yet"), ("CHANGELOG.de.md", "docs/de/index.html", "Noch nicht veröffentlicht"))


def bauen(text, offen):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    aus = []
    for m in re.finditer(r"^## \[([^\]]+)\](?: - (\S+))?\n(.*?)(?=^## |^\[|\Z)", text, re.M | re.S):
        name, datum, rumpf = m.groups()
        if not re.search(r"^- ", rumpf, re.M):
            continue   # noch nichts Unveröffentlichtes
        teile = [f"<h4>{html.escape(t)}</h4><ul>" + "".join(f"<li>{html.escape(z)}</li>" for z in re.findall(r"^- (.+)$", l, re.M)) + "</ul>"
                 for t, l in re.findall(r"^### (.+?)\n(.*?)(?=^### |\Z)", rumpf, re.M | re.S)]
        wann = datum if datum and datum[0].isdigit() else offen
        aus.append(f"<details{'' if aus else ' open'}><summary><b>{html.escape(name)}</b> <span>{wann}</span></summary>{''.join(teile)}</details>")
    return "\n".join(aus)


def main():
    alt = False
    for quelle, ziel, offen in SEITEN:
        p = REPO / ziel
        t = p.read_text(encoding="utf-8")
        neu, n = re.subn(r"(<!-- changelog -->).*?(<!-- /changelog -->)", lambda m: m[1] + "\n" + bauen((REPO / quelle).read_text(encoding="utf-8"), offen) + "\n" + m[2], t, flags=re.S)
        assert n == 1, ziel
        if neu != t:
            alt = True
            if "--pruefen" not in sys.argv:
                p.write_text(neu, encoding="utf-8")
                print("aktualisiert:", ziel)
    if alt and "--pruefen" in sys.argv:
        print("Der Changelog auf der Webseite ist alt. Bitte tools/website.py aufrufen.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
