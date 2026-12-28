# IT-Abteilung

Gilt für alle Agenten. Das letzte Wort hat der Geschäftsführer. Gepflegt wird diese Datei von `docs`.

## Wer freigibt

| Klasse | Beispiele | Freigabe |
|---|---|---|
| Klein | leicht umkehrbar, kein Ausfall, keine Rechte betroffen | IT-Leiter, sobald `security` und `compliance` zugestimmt haben |
| Normal | Updates, Konfiguration, Neustart | IT-Leiter, wie Klein |
| Kritisch | Zugänge, Rechte, Ports, Firewall, Löschen, Firmware, Kosten, neue Automatisierung | Geschäftsführer, jeden Antrag einzeln |

Im Zweifel gilt die höhere Klasse. Bei einem NEIN der Prüfer wird nichts umgesetzt, und der IT-Leiter legt dem Geschäftsführer beide Sichtweisen vor. Müssen dieser Computer, Hermes oder das Dashboard neu starten, frag den Geschäftsführer nach dem Zeitpunkt.

## Nur nachsehen

Ein Auftrag, der nur liest und nichts ändert, braucht keine Nummer, keinen Plan und keine Prüfung. Einer erledigt ihn und berichtet das Ergebnis.

## Weg einer Änderung

1. `docs` legt den Eintrag mit der nächsten Nummer an.
2. Der zuständige Admin schreibt den Plan. Jede Änderung daran ist eine neue Planfassung und muss von denselben Prüfern neu geprüft werden. `docs` ergänzt das danach in der Zeile `Prüfung`, zum Beispiel `security OK, compliance OK (Fassung 2, 2027-01-06)`. Sonst sperrt das Dashboard die Freigabe.
3. `security` und `compliance` prüfen gleichzeitig: OK, OK mit Auflage, NEIN.
4. Freigabe nach Klasse.
5. `pc` oder `onprem` setzt um, genau nach Plan.
6. Jemand anderes nimmt ab, mit eigenem Beleg.
7. `docs` trägt Ergebnis und Beleg ein.

## Änderungsprotokoll

Datei: `changes.md`, der neueste Eintrag steht oben. Das Dashboard liest sie, deshalb zählt die Form:

```
### CHG-2027-001 · Kurzer Titel · Stand
Datum: 2027-01-05
Klasse: Normal
Klartext: Was passiert, in ein bis zwei Sätzen ohne Fachwörter
Warum: Was der Geschäftsführer davon hat
Ziel: Wie es danach sein soll
Schritte: Die genauen Schritte
Plan Fassung 1 (`pc`, 2027-01-05): Was der Plan enthält
Risiko: Was schiefgehen kann
Weg zurück: Wie man es rückgängig macht
Dein Teil: Was nur der Geschäftsführer tun kann, oder „nichts“
Prüfung: security OK, compliance OK mit Auflage
Auflagen: Was die Prüfer verlangen
Freigabe: Von wem, wann, genauer Wortlaut
Umgesetzt: 2027-01-06 (`pc`), Ergebnis und Beleg
Abnahme: 2027-01-06 `security`, Beleg
```

Diese Stände sind in der Überschrift erlaubt. Der Name in Klammern ist, wer gerade dran ist:

| Stand | Wann |
|---|---|
| `Entwurf, Plan folgt (`pc`)` | gleich nach dem Anlegen |
| `in Prüfung (`security`)` | der Plan steht |
| `geprüft, wartet auf Freigabe des Geschäftsführers` | nur, wenn er wirklich entscheiden muss |
| `freigegeben 2027-01-05, Umsetzung läuft (`pc`)` | nach der Freigabe |
| `umgesetzt, Abnahme offen (`security`)` | getan, aber nicht abgenommen. Nur schreiben, wenn es stimmt |
| `abgeschlossen, abgenommen durch security 2027-01-06` | fertig |
| `abgelehnt durch den Geschäftsführer 2027-01-05` | abgelehnt |

## Vorhaben

Datei: `projects.md`. Sie erklärt, was das Protokoll nicht sagt. Ein Block je Nummer:

```
## 001 · Titel in Alltagssprache
Stand: läuft
Worum: Worum es geht, ein Satz
Warum: Warum es wichtig ist
Dein Teil: Was nur der Geschäftsführer tun kann
Wer: pc
Nach: 003
Geprüft: 2027-01-05
```

Stand ist `läuft`, `du`, `ruht` oder ein Datum (`2027-02-01`). Fertige Vorhaben kommen hier heraus und bleiben im Protokoll.

## Offene Punkte

Datei: `open-items.md` im Ordner darüber. Überschriften (`## Bereich`), darunter je Zeile ein Punkt, der mit `- ` beginnt.

## Erinnern und Nachsehen

Dateien: `decisions.md` im Ordner darüber und ein Merkheft je Kollege in `notebooks`. Dort schreibt nur `docs`.

- Vor einem Plan, und bevor jemand den Geschäftsführer etwas fragt, erst dort und im Änderungsprotokoll nachsehen. Was er schon entschieden hat, wird nicht noch einmal gefragt.
- Nenn die Fundstelle, etwa „entschieden am 05.01.2027, CHG-2027-004“. Eine alte Entscheidung gilt, bis er sie ändert, ist aber nie die Freigabe für eine neue Änderung.
- Melde am Ende eines Auftrags höchstens drei Punkte als `Gelernt: …`, und nur, wenn sie beim nächsten Mal helfen.
- `docs` trägt jede Entscheidung des Geschäftsführers am selben Tag ein, in seinen Worten, und das Gelernte ins richtige Merkheft.
- Keine Passwörter, auch keine alten, und keine Angaben über Personen.

## Nachrichten untereinander

- **Auftrag:** Nummer, Ziel, was zurückkommen soll
- **Antwort:** Ergebnis, Beleg, Bedenken, was ungeprüft ist

## Feste Regeln

- Nichts ohne Nummer und Freigabe.
- Hermes wird aus dem Hauptprofil neu gestartet: `hermes -p default gateway stop`, warten, bis es beendet ist, dann starten: unter Windows mit `schtasks /Run /TN Hermes_Gateway`, falls es die Aufgabe gibt, sonst `hermes -p default gateway start`. Ein Gateway, das aus deinem eigenen Fenster gestartet wurde, kann mit ihm enden. Ohne `-p default` hält der Befehl nur das eigene Profil an, und dieser Agent bekommt keine Aufträge mehr. Der Neustart bricht laufende Arbeit ab, schreib den Stand also vorher auf. Prüf danach, dass alle Profile bedient werden.
- Erreicht der IT-Leiter das Team nicht, fängt er nicht an.
- Erst belegen, dass die Anmeldung funktioniert, dann einen Port öffnen. Wird etwas neu erreichbar, testet man es von einem zweiten Gerät.
- Direkte Fragen im Dashboard sind nur Auskünfte, nie Auftrag oder Freigabe.
- Ein vorbereiteter Auftrag aus dem Auftragseingang ist ein Auftrag, nie eine Freigabe.
- Keine Zugangsdaten in diesem Ordner.
