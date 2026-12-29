"""Baut die Live-Demo für die Webseite: docs/demo/app.html und app.de.html mit der echten Oberfläche aus it-dashboard/.
Von Hand gepflegt sind docs/demo/demo.js, docs/demo/index.html und docs/de/demo/index.html, aufgenommen sind scenes.*.json.
Nach jeder Änderung an der Oberfläche: python3 tools/demo.py      Nur prüfen: --pruefen"""
import hashlib
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VON, NACH = REPO / "it-dashboard", REPO / "docs/demo"
# Nichts verlässt die Seite: keine fremden Adressen, kein Radio, keine Formulare
POLITIK = "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'"


def bauen():
    aus = {}
    for sprache, quelle in (("en", "dashboard.js"), ("de", "dashboard.de.js")):
        js = (VON / quelle).read_text(encoding="utf-8")
        for seite in ('"/anmelden"', '"/zugang"'):   # diese Seiten gibt es in der Demo nicht
            if seite not in js:
                raise SystemExit(f"{quelle}: {seite} nicht gefunden")
            js = js.replace(seite, '"#"')
        # Der Knopf in der gelben Leiste öffnet einen Antrag: Dafür braucht die Seite die Funktion, die sonst nur das Dashboard selbst kennt
        i = js.index('"aria-labelledby":"ma-t"')
        m = list(re.finditer(r"async function ([\w$]+)\(", js[:i]))[-1]
        if i - m.start() > 700:
            raise SystemExit(f"{quelle}: die Funktion für den Antrag nicht gefunden")
        aus[quelle] = js[:m.start()] + f"window.demoMappe={m[1]};" + js[m.start():]
        t = (VON / "index.html").read_text(encoding="utf-8")
        if sprache == "de":
            t = t.replace('<html lang="en">', '<html lang="de">').replace("Setting up the office …", "Das Büro wird eingerichtet …")
        t, n = re.subn(r'<script[^>]*src="dashboard\.js"[^>]*></script>', f'<script src="demo.js"></script>\n<script src="{quelle}" defer></script>', t)
        t, m = re.subn(r'<meta charset="utf-8">', f'<meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="{POLITIK}">\n<meta name="robots" content="noindex">\n'
                       f'<script>if (top === self) location.replace("{"./" if sprache == "en" else "../de/demo/"}")</script>', t, count=1)
        if (n, m) != (1, 1):
            raise SystemExit("index.html sieht anders aus als erwartet")
        t = t.replace("</head>", "<style>#radio{display:none!important}</style>\n</head>", 1)
        aus["app.html" if sprache == "en" else "app.de.html"] = t
    aus["dashboard.css"] = (VON / "dashboard.css").read_text(encoding="utf-8").replace("url(font/", "url(../font/")
    # Ein Kürzel in jeder Adresse, sonst mischt der Browser nach einem Update bis zu zehn Minuten lang alte und neue Dateien
    kurz = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()[:10]  # noqa: E731
    lesen = lambda n: (NACH / n).read_text(encoding="utf-8")  # noqa: E731
    skript = re.sub(r'"scenes\.(de|en)\.json(\?v=\w+)?"', lambda m: f'"scenes.{m[1]}.json?v={kurz(lesen(f"scenes.{m[1]}.json"))}"', lesen("demo.js"))
    aus["demo.js"] = skript
    for n, js in (("app.html", "dashboard.js"), ("app.de.html", "dashboard.de.js")):
        aus[n] = aus[n].replace('src="demo.js"', f'src="demo.js?v={kurz(skript)}"').replace(f'src="{js}"', f'src="{js}?v={kurz(aus[js])}"').replace('href="dashboard.css"', f'href="dashboard.css?v={kurz(aus["dashboard.css"])}"')
        if aus[n].count("?v=") != 3:
            raise SystemExit(f"{n}: nicht alle Adressen gefunden")
    for seite, app in (("index.html", "app.html"), ("../de/demo/index.html", "app.de.html")):
        t, n = re.subn(r'(<iframe src="[^"?]*)(\?v=\w+)?"', lambda m: f'{m[1]}?v={kurz(aus[app])}"', lesen(seite))
        if n != 1:
            raise SystemExit(f"{seite}: Rahmen nicht gefunden")
        aus[seite] = t
    return aus


def main():
    alt = [n for n, t in bauen().items() if not (NACH / n).is_file() or (NACH / n).read_text(encoding="utf-8") != t]
    if "--pruefen" in sys.argv:
        if alt:
            raise SystemExit("Die Demo ist nicht aktuell, bitte python3 tools/demo.py: " + ", ".join(alt))
        print("Demo aktuell")
        return
    for n, t in bauen().items():
        (NACH / n).write_text(t, encoding="utf-8", newline="\n")
    print("Demo gebaut:", ", ".join(alt) or "unverändert")


if __name__ == "__main__":
    main()
