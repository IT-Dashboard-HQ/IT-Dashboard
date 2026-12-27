# -*- coding: utf-8 -*-
"""Der Wochenbericht: eine Seite HTML aus Zahlen, die das Dashboard schon hat. Ohne KI, ohne Kosten, ohne Netz.

daten(...)  sammelt, was in einer Kalenderwoche war
seite(d)    macht daraus eine druckfertige Seite (A4), alles steckt in der Datei
als_pdf()   lässt Edge oder Chrome daraus ein PDF machen, ohne Fenster und ohne Internet
"""
import html
import os
import re
import shutil
import subprocess
import tempfile
import time
from datetime import date, datetime, timedelta
from pathlib import Path

from names import RUF

HIER = Path(__file__).resolve().parent
AMT = {"default": "Head of IT", "security": "Security", "compliance": "Compliance", "network": "Network", "cloud": "Cloud", "onprem": "On-prem", "docs": "Documentation", "pc": "PC"}
MONAT = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
TAGE = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
e = lambda t: html.escape(str(t), quote=True)
sauber = lambda t: re.sub(r"\s*\(?\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b\)?", "", str(t))  # Adressen gehören nicht in einen Bericht, der weitergeschickt wird
GELD = "$#"  # Schreibweise eines Betrags, # ist die Zahl
geld = lambda n: GELD.replace("#", f"{n:.2f}".replace(".", ",") if GELD[0] == "#" else f"{n:.2f}")


def woche_aus(text=None, heute=None):
    """'2026-W52' oder nichts für die laufende Woche. Zurück kommen Montag und der Name."""
    heute = heute or date.today()
    m = re.fullmatch(r"(20\d\d)-W(\d\d)", text or "")
    try:
        montag = date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1) if m else heute - timedelta(days=heute.weekday())
    except ValueError:
        montag = heute - timedelta(days=heute.weekday())
    j, w, _ = montag.isocalendar()
    return montag, f"{j}-W{w:02d}"


def spanne(montag):
    so = montag + timedelta(days=6)
    return f"{montag.day} to {so.day} {MONAT[so.month]} {so.year}" if so.month == montag.month else f"{montag.day} {MONAT[montag.month]} to {so.day} {MONAT[so.month]} {so.year}"


def dauer(s):
    m = round(s / 60)
    return f"{m} min" if m < 60 else f"{m // 60} h {m % 60:02d} min"


def stimmen(d):
    """Ein Satz von jedem, nur aus Zahlen dieser Woche."""
    n, f, k = len(d["fertig"]), d["arbeit"], sum(d["kosten"])
    dabei = lambda a: sum(1 for x in d["fertig"] if a in x["wer"])
    aus = [g for g in d["geraete"] if g["ausfaelle"]]
    satz = lambda a: f"{dauer(f.get(a, 0))} of work, took part in {dabei(a)} of {n} projects." if n and dabei(a) and f.get(a, 0) >= 60 else f"{dauer(f[a])} of work." if f.get(a, 0) >= 60 else "I was on call this week."
    rest = ("nothing is running any more" if not d["laufend"] else "one is still running" if d["laufend"] == 1 else f"{d['laufend']} are still running") + (", nothing is waiting for you." if not d["warten"] else ", one is waiting for you." if d["warten"] == 1 else f", {d['warten']} are waiting for you.")
    return {
        "default": f"{n} projects done, {rest}" if n else f"Nothing completed, {rest}",
        "security": satz("security"), "compliance": f"The AI cost {geld(k)} this week. I have all the receipts." if k else satz("compliance"),
        "network": "All devices were there whenever I looked." if d["geraete"] and not aus else f"{aus[0]['name']} was gone once." if aus and aus[0]['ausfaelle'] == 1 else f"{aus[0]['name']} was gone {aus[0]['ausfaelle']} times." if aus else satz("network"),
        "onprem": f"The latest backup is from {int(d['sicherung'][8:])} {MONAT[int(d['sicherung'][5:7])]}." if d.get("sicherung") else satz("onprem"),
        "cloud": satz("cloud"), "docs": f"{d['neu']} new numbers in the log, all dated." if d["neu"] != 1 else "One new number in the log, dated.", "pc": satz("pc"),
    }


def daten(montag, name, firma, vorhaben, kosten_tage, arbeit, verlauf, systeme, geplant, sicherung):
    von, bis = datetime(montag.year, montag.month, montag.day).timestamp(), datetime.combine(montag + timedelta(days=7), datetime.min.time()).timestamp()
    tage = [(montag + timedelta(days=i)).isoformat() for i in range(7)]
    offen = [v for v in vorhaben if v["spalte"] != "fertig"]
    geraete = []
    for s in systeme:
        proben = [(z, p[s["id"]]) for z, p in verlauf if von <= z < bis and s["id"] in p]
        if proben:
            wechsel = sum(1 for (_, a), (_, b) in zip([(0, 1), *proben], proben) if a and not b)
            felder = [[] for _ in range(56)]
            for z, an in proben:
                felder[min(55, int((z - von) / (bis - von) * 56))].append(an)
            geraete.append({"name": s["name"], "da": sum(a for _, a in proben) / len(proben), "ausfaelle": wechsel, "streifen": [sum(x) / len(x) if x else None for x in felder]})
    d = {"woche": name, "von": tage[0], "bis": tage[6], "spanne": spanne(montag), "firma": firma["name"], "gesamt": len(firma["fertig"]),
         "fertig": [f for f in firma["fertig"] if tage[0] <= f["tag"] <= tage[6]], "neu": sum(1 for v in vorhaben if v["id"] and tage[0] <= v["felder"].get("Date", "")[:10] <= tage[6]),
         "laufend": sum(1 for v in offen if v["spalte"] == "laeuft"), "warten": sum(1 for v in offen if v["spalte"] == "du"), "auf_dich": [{"nr": v["nr"], "titel": v["titel"], "du": v["du"]} for v in offen if v["spalte"] == "du"][:12],
         "laeuft": [{"nr": v["nr"], "titel": v["titel"]} for v in offen if v["spalte"] == "laeuft"][:20], "termin": sorted({v["termin"] for v in offen if v.get("termin")})[:1], "termin_zahl": 0,
         "kosten": [round(sum(sum(w.values()) for w in kosten_tage.get(t, {}).values()), 4) for t in tage],
         "tage_fertig": [sum(1 for f in firma["fertig"] if f["tag"] == t) for t in tage], "geparkt": sum(1 for v in offen if v["spalte"] == "ruht"), "im_termin": sum(1 for v in offen if v["spalte"] == "termin"),
         "monat": [MONAT[min(date.today(), montag + timedelta(days=6)).month], round(sum(sum(sum(w.values()) for w in x.values()) for t, x in kosten_tage.items() if t[:7] == min(date.today(), montag + timedelta(days=6)).isoformat()[:7]), 2)],
         "arbeit": {a: round(sum(max(0, min(b, bis) - max(x, von)) for x, b in L)) for a, L in arbeit.items()}, "geraete": geraete, "geplant": geplant[:4], "sicherung": sicherung}
    vor = [(montag - timedelta(days=i)).isoformat() for i in range(7, 0, -1)]
    d["vorwoche"] = {"fertig": sum(1 for f in firma["fertig"] if f["tag"] in vor), "kosten": round(sum(sum(sum(w.values()) for w in kosten_tage.get(t, {}).values()) for t in vor), 2)}
    if d["termin"]:
        d["termin_zahl"] = sum(1 for v in offen if v.get("termin") == d["termin"][0])
    d["stimmen"] = stimmen(d)
    return d


DATUM = "# @"  # Tag und Monat, # ist der Tag
tag_monat = lambda t: DATUM.replace("#", str(t.day)).replace("@", MONAT[t.month])
nur_zahl = lambda n: geld(n).replace("$", "").strip()
bereich = lambda L: ", ".join([AMT[a] for a in L if a in AMT and a not in ("default", "docs")][:3])
nummer = lambda nr: e(nr) if re.fullmatch(r"\d+", str(nr)) else ""

# Schrift, Farben und Tabellen beider Fassungen. Nichts wird nachgeladen, Segoe UI ist bei Windows dabei.
STIL = """*{box-sizing:border-box;margin:0;padding:0}
body{font:400 10pt/1.45 "Segoe UI",system-ui,-apple-system,Arial,sans-serif;color:#1c2430;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:8mm;border-bottom:1.5pt solid #1f3a5f;padding-bottom:3mm;margin-bottom:5mm}
h1{font-size:21pt;font-weight:600;line-height:1.15;color:#1f3a5f}header p{color:#55606e}header div:last-child{text-align:right}header b{font-weight:600}
h2{font-size:12pt;font-weight:600;color:#1f3a5f;margin:7mm 0 1.6mm;break-after:avoid}h3{font-size:10pt;font-weight:600;margin:0 0 1.5mm}
.hin{color:#55606e;font-size:9pt;margin:0 0 1.6mm;break-after:avoid}.lead{font-size:11pt;line-height:1.5}
table{border-collapse:collapse;width:100%}th,td{text-align:left;vertical-align:top;padding:1.5mm 3mm 1.5mm 0;border-bottom:.5pt solid #d8dde4;font-weight:400}tr{break-inside:avoid}
thead th{font-size:8.5pt;font-weight:600;color:#55606e;border-bottom:.75pt solid #8a95a3;vertical-align:bottom}td small{display:block;color:#55606e;font-size:9pt}
th:last-child,td:last-child{padding-right:0}.r{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.nr{width:13mm;color:#55606e;font-variant-numeric:tabular-nums}.wann{width:36mm;white-space:nowrap;font-variant-numeric:tabular-nums}.ber{width:52mm}.tag{width:16mm}
.zahlen{display:grid;grid-template-columns:repeat(4,1fr);margin:5mm 0 0;border-top:.5pt solid #d8dde4;border-bottom:.5pt solid #d8dde4}.zahlen p{padding:3mm 3mm 3mm 4mm;border-left:.5pt solid #d8dde4}.zahlen p:first-child{border-left:0;padding-left:0}
.zahlen span,.zahlen small{display:block;color:#55606e;font-size:9pt}.zahlen b{display:block;font-size:17pt;line-height:1.3;font-weight:600;font-variant-numeric:tabular-nums}
.zwei{display:grid;grid-template-columns:74mm 1fr;gap:9mm;break-inside:avoid}svg{width:100%;height:auto;display:block}svg text{font:400 11px "Segoe UI",system-ui,Arial,sans-serif;fill:#55606e}svg .z{fill:#1c2430}
.s{width:70mm;white-space:nowrap;font-size:0;vertical-align:middle}.s i{display:inline-block;width:1.7%;height:3mm;margin-right:.08%;background:#3f7d5b}.s .n{background:#e4e8ed}.s .w{background:#c98a1b}.s .x{background:#b3261e}
.ganz{break-inside:avoid}.fuss{color:#55606e;font-size:8.5pt;margin-top:6mm}
@media screen{body{max-width:190mm;margin:0 auto;padding:12mm 8mm}}@media screen and (max-width:720px){body{padding:18px 14px}.zahlen{grid-template-columns:1fr 1fr}.zahlen p{border-left:0;padding-left:0}.zwei{display:block}.zwei svg{margin-bottom:6mm}.ber,.s{display:none}header{display:block}header div:last-child{text-align:left}}"""


SEITE = "Page"


def rahmen(firma, titel, inhalt):
    """Kopf der Datei, dazu die Fußzeile jeder gedruckten Seite."""
    firma = re.sub(r'["\\<>\r\n]', "", str(firma))
    blatt = f'@page{{size:A4;margin:16mm 17mm 18mm;@bottom-left{{content:"{firma}";font:8.5pt "Segoe UI",Arial,sans-serif;color:#55606e}}@bottom-right{{content:"{SEITE} " counter(page) " / " counter(pages);font:8.5pt "Segoe UI",Arial,sans-serif;color:#55606e}}}}'
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(titel)}</title><style>{blatt}{STIL}</style></head><body>{inhalt}</body></html>'


def balken(werte, text, name):
    """Ein Balken je Tag, die Zahl steht darüber."""
    B, H, o, u = 280, 170, 22, 148
    hoch = max(max(werte), .01)
    s = [f'<svg viewBox="0 0 {B} {H}" role="img" aria-label="{e(name)}">']
    for i, w in enumerate(werte):
        x, h = 4 + i * 40, (u - o) * w / hoch
        s.append(f'<rect x="{x}" y="{u - h:.1f}" width="30" height="{h:.1f}" fill="#1f3a5f"/><text x="{x + 15}" y="{u - h - 6:.1f}" text-anchor="middle" class="z">{text(w) if w else "–"}</text><text x="{x + 15}" y="{H - 6}" text-anchor="middle">{TAGE[i]}</text>')
    return "".join(s) + f'<line x1="0" x2="{B}" y1="{u}" y2="{u}" stroke="#8a95a3"/></svg>'


def kopf(d, mit_name=True):
    stand = datetime.now().strftime("%Y-%m-%d, %H:%M")
    zusatz = f"As of {stand}, week still in progress" if d["bis"] >= date.today().isoformat() else f"As of {stand}"
    name = f'<p><b>{e(d["firma"])}</b></p>' if mit_name else ""
    return f'<header><div><h1>Weekly report</h1><p>{e(d["spanne"])}</p></div><div>{name}<p>Week {int(d["woche"][-2:])}/{d["woche"][:4]}</p><p>{zusatz}</p></div></header>'


def zusammenfassung(d):
    """Zwei bis fünf Sätze, nur aus Zahlen dieser Woche."""
    n, k, aus = len(d["fertig"]), sum(d["kosten"]), [g for g in d["geraete"] if g["ausfaelle"]]
    s = ["No project was completed." if not n else "One project was completed and signed off." if n == 1 else f"{n} projects were completed and signed off."]
    if d["laufend"]:
        s.append("One more is in progress." if d["laufend"] == 1 else f"{d['laufend']} more are in progress.")
    s.append("One item needs your input." if d["warten"] == 1 else f"{d['warten']} items need your input." if d["warten"] else "Nothing needs your input.")
    if d["geraete"]:
        s.append("No outages were measured on the monitored devices." if not aus else f"Outages were measured on: {', '.join(g['name'] for g in aus)}.")
    if k:
        s.append(f"AI costs came to {geld(k)}.")
    return " ".join(s)


def seite(d, ordner=HIER):
    fertig, k, vor = sorted(d["fertig"], key=lambda f: (f["tag"], str(f["nr"]))), sum(d["kosten"]), d["vorwoche"]
    knapp = lambda t: re.sub(r"\s*[(—].*$", "", t) if len(t) > 110 else t
    leer = lambda t: f'<p class="hin">{t}</p>'
    zahl = lambda name, wert, dazu="": f"<p><span>{name}</span><b>{wert}</b><small>{dazu}</small></p>"
    mehr = lambda alle, da: leer(f"And {alle - da} more, see the dashboard.") if alle > da else ""
    zahlen = zahl("Completed", len(fertig), f"Previous week: {vor['fertig']}" if vor["fertig"] else f"{d['gesamt']} in total") + zahl("In progress", d["laufend"], f"{d['geparkt']} on hold" if d["geparkt"] else "")
    zahlen += zahl("AI costs", geld(k), f"Previous week: {geld(vor['kosten'])}" if vor["kosten"] else f"{d['monat'][0]}: {geld(d['monat'][1])}") + zahl("Working time", dauer(sum(d["arbeit"].values())), "all departments")

    dazu = lambda t: f"<small>{e(t)}</small>" if t else ""
    mit = any(nummer(v["nr"]) for v in d["auf_dich"])
    du = "".join("<tr>" + (f'<td class="nr">{nummer(v["nr"])}</td>' if mit else "") + f'<td>{e(sauber(v["titel"]))}{dazu(sauber(v["du"]))}</td></tr>' for v in d["auf_dich"])
    laeuft = "".join(f'<tr><td class="nr">{nummer(v["nr"])}</td><td>{e(sauber(knapp(v["titel"])))}</td></tr>' for v in d["laeuft"])
    plan = "".join(f'<tr><td class="wann">{datetime.fromtimestamp(g["zeit"]).strftime("%Y-%m-%d, %H:%M")}</td><td>{e(re.sub(r"^(?:CHG-[0-9]{4}-)?[0-9]{3} ", "", re.sub(r"^CHG-[0-9]{4}-", "", g["name"])).replace("woechentlich", "weekly"))}</td></tr>' for g in d["geplant"])
    if d["termin"]:
        t = date.fromisoformat(d["termin"][0])
        plan += f'<tr><td class="wann">{tag_monat(t)} {t.year}</td><td>' + ("One project scheduled" if d["termin_zahl"] == 1 else f"{d['termin_zahl']} projects scheduled") + "</td></tr>"

    weg = lambda g: "none" if not g["ausfaelle"] else g["ausfaelle"]
    streifen = lambda g: "".join(f'<i class="{"n" if x is None else "a" if x > .99 else "w" if x > .5 else "x"}"></i>' for x in g["streifen"])
    geraete = "".join(f'<tr><td>{e(g["name"])}</td><td class="s">{streifen(g)}</td><td class="r">{nur_zahl(100 * g["da"])} %</td><td class="r">{weg(g)}</td></tr>' for g in d["geraete"])
    sicherung = ""
    if d.get("sicherung"):
        t = date.fromisoformat(d["sicherung"])
        sicherung = f"<p>Latest backup: {tag_monat(t)} {t.year}</p>"
    dabei = lambda a: sum(1 for f in fertig if a in f["wer"])
    aufwand = "".join(f'<tr><td>{AMT[a]}</td><td>{e(RUF[a])}</td><td class="r">{dabei(a) or "–"}</td><td class="r">{dauer(s) if s >= 60 else "–"}</td></tr>' for a, s in sorted(((a, d["arbeit"].get(a, 0)) for a in RUF), key=lambda x: -x[1]))
    liste = "".join(f'<tr><td class="nr">{nummer(f["nr"])}</td><td>{e(sauber(knapp(f["titel"])))}</td><td class="ber">{bereich(f["wer"])}</td><td class="r tag">{date.fromisoformat(f["tag"]).strftime("%d %b")}</td></tr>' for f in fertig)

    teile = [kopf(d), f'<p class="lead">{e(zusammenfassung(d))}</p><div class="zahlen">{zahlen}</div>',
             "<h2>Needs your input</h2>", f"<table>{du}</table>{mehr(d['warten'], len(d['auf_dich']))}" if du else leer("No open items."),
             "<h2>In progress</h2>", f"<table>{laeuft}</table>{mehr(d['laufend'], len(d['laeuft']))}" if laeuft else leer("Nothing in progress."),
             "<h2>Next dates</h2>", f"<table>{plan}</table>" if plan else leer("Nothing scheduled."), "<h2>Operations</h2>"]
    if geraete:
        teile[-1] = '<div class="ganz">' + teile[-1] + f'<p class="hin">Monday to Sunday. Green: reachable, yellow: at times, red: not reachable, grey: not measured. The share refers to the measurements taken.</p><table><thead><tr><th>Device</th><th>Course of the week</th><th class="r">Reachable</th><th class="r">Outages</th></tr></thead><tbody>{geraete}</tbody></table></div>'
    teile.append(f'<div class="fuss" style="margin-top:3mm;font-size:10pt">{sicherung}</div>' if sicherung else "" if geraete else leer("Nothing measured."))
    teile.append(f'<h2>Costs and effort</h2><div class="zwei"><div><h3>AI costs per day in US dollars</h3>{balken(d["kosten"], nur_zahl, "AI costs per day")}</div><table><thead><tr><th>Department</th><th>Responsible</th><th class="r">Projects</th><th class="r">Time</th></tr></thead><tbody>{aufwand}</tbody></table></div>')
    teile.append("<h2>Completed projects</h2>" + (f'<p class="hin">Completed means: carried out and signed off by a different department.</p><table><thead><tr><th>No.</th><th>Project</th><th class="ber">Departments</th><th class="r">Date</th></tr></thead><tbody>{liste}</tbody></table>' if fertig else leer("None this week.")))
    teile.append('<p class="fuss">All figures come from the dashboard and were compiled without AI.</p>')
    return rahmen(d["firma"], f"Weekly report {d['woche']}", "".join(teile))


HINWEIS = "Confidential. Contains no credentials, addresses or security findings; details only in the dashboard. Sent via Telegram, do not forward."


def seite_kurz(d, ordner=HIER):
    """Die Fassung zum Verschicken über Telegram. Nur Anzahlen, Termine, Zustand und Monatssumme.
    Bewusst eine eigene Seite: Was hier nicht ausdrücklich steht, kann auch nicht hineinrutschen."""
    zahl = lambda name, wert: f"<p><span>{name}</span><b>{wert}</b></p>"
    zeile = lambda a, b: f'<tr><td>{a}</td><td class="r">{b}</td></tr>'
    alt = (date.today() - date.fromisoformat(d["sicherung"])).days if d.get("sicherung") else None
    sicherung = "none found" if alt is None else ("from today" if alt <= 0 else "1 day old" if alt == 1 else f"{alt} days old") + (", fine" if alt <= 8 else ", overdue")
    aus = sum(g["ausfaelle"] for g in d["geraete"])
    lauf = datetime.fromtimestamp(d["geplant"][0]["zeit"]) if d["geplant"] else None
    termin = date.fromisoformat(d["termin"][0]) if d["termin"] else None
    naechstes = "One item needs your input. Details are in the dashboard." if d["warten"] == 1 else f"{d['warten']} items need your input. Details are in the dashboard." if d["warten"] else "Nothing needs your input."
    zeilen = zeile("Outages", "none measured" if not aus else aus) + zeile("Latest backup", sicherung) + zeile(f"AI costs in {d['monat'][0]}", geld(d["monat"][1]))
    zeilen += (zeile("Next scheduled run", lauf.strftime("%Y-%m-%d, %H:%M")) if lauf else "") + (zeile("Next scheduled date", f"{tag_monat(termin)}, {d['termin_zahl']} projects") if termin else "")
    zahlen = zahl("Completed", len(d["fertig"])) + zahl("In progress", d["laufend"]) + zahl("Scheduled", d["im_termin"]) + zahl("On hold", d["geparkt"])
    return rahmen("", f"Weekly report {d['woche']}, short version", f"""{kopf(d, False)}<p class="lead">{naechstes}</p><div class="zahlen">{zahlen}</div>
<h2>Completed projects per day</h2><div style="width:105mm;max-width:100%">{balken(d["tage_fertig"], str, "Completed projects per day")}</div>
<h2>Status</h2><table>{zeilen}</table><p class="fuss">{HINWEIS}</p><p class="fuss" style="margin-top:1mm">Created by the dashboard, without AI.</p>""")


def aufraeumen(ordner):
    """Berichte nach 12 Monaten löschen, dazu liegen gebliebene Temp-Ordner eigener Läufe. Nur Dateien mit genau diesem Muster."""
    for f in Path(ordner).glob("Weekly report *.pdf"):
        m = re.fullmatch(r"(?:Wochenbericht|Weekly report) (20\d\d-W\d\d)(?: kurz| short)?\.pdf", f.name)
        if m and woche_aus(m.group(1))[1] == m.group(1) and (date.today() - woche_aus(m.group(1))[0]).days > 372:
            f.unlink(missing_ok=True)
    for f in Path(tempfile.gettempdir()).glob("dashboard-bericht-*"):
        try:
            if f.is_dir() and not f.is_symlink() and time.time() - f.stat().st_mtime > 3600:
                shutil.rmtree(f, ignore_errors=True)
        except OSError:
            continue


def browser():
    """Edge ist bei Windows dabei, Chrome geht auch."""
    for basis in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        for rest in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
            p = Path(os.environ.get(basis) or "/gibtsnicht") / rest
            if p.is_file():
                return str(p)
    return shutil.which("google-chrome") or shutil.which("chromium")


def als_pdf(inhalt, ziel, sekunden=60):
    """Schreibt die Seite als PDF. Gibt einen Fehlertext zurück oder None."""
    programm = browser()
    if not programm:
        return "Edge or Chrome is needed to create the PDF."
    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="dashboard-bericht-", ignore_cleanup_errors=True) as ordner:
        quelle, roh = Path(ordner) / "bericht.html", Path(ordner) / "bericht.pdf"
        quelle.write_text(inhalt, encoding="utf-8")
        befehl = [programm, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions", "--disable-background-networking", "--disable-sync", "--disable-component-update", "--disable-domain-reliability", "--no-pings", "--no-pdf-header-footer",
                  f"--user-data-dir={Path(ordner) / 'profil'}", f"--print-to-pdf={roh}", quelle.as_uri()]
        if os.name != "nt" and hasattr(os, "geteuid") and os.geteuid() == 0:
            befehl.insert(1, "--no-sandbox")  # nur beim Testen in einem Container
        try:
            lauf = subprocess.run(befehl, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=sekunden, creationflags=0x08000000 if os.name == "nt" else 0)
        except (OSError, subprocess.TimeoutExpired) as fehler:
            print("Weekly report: browser", type(fehler).__name__)
            return "The PDF could not be created."
        if not roh.is_file() or roh.read_bytes()[:5] != b"%PDF-":
            print("Weekly report: browser ended with", lauf.returncode)
            return "The PDF could not be created."
        shutil.copyfile(roh, ziel)
    return None
