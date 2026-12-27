# Team und Freigaben

## Wer macht was?

| Im Büro | Rolle | Kümmert sich um | Darf selbst ändern |
|---|---|---|---|
| Leo | IT-Leiter | verteilt Aufträge, berichtet dir | nein |
| Pia | PC | deinen Computer | ja, nur dort |
| Otto | On-Prem | Server und Geräte im Haus | ja, nur dort |
| Noah | Netzwerk | WLAN, Erreichbarkeit | nein, plant und misst |
| Sepp | Security | prüft jede Änderung auf Lücken | nein |
| Conny | Compliance | Regeln, Datenschutz, Sicherungen | nein |
| Cleo | Cloud | externe Dienste, Domains, Kosten | nein |
| Dora | Dokumentation | Protokoll und Nummern | nur die Dokumentation |

Alle lassen sich umbenennen: **IT-Abteilung**, jemanden anklicken, **Umbenennen**. Das ändert nur die Anzeige, Rollen und Rechte bleiben gleich.

Wer prüft, setzt nicht um. Wer umsetzt, nimmt nicht selbst ab.

## Der Weg einer Änderung

`Nummer` → `Plan` → `Prüfung Security` → `Prüfung Compliance` → `Freigabe` → `Umsetzung` → `Abnahme`

Im Büro siehst du das als Mappe, die von Tisch zu Tisch getragen wird. Ein Klick auf die Mappe zeigt, wo sie gerade liegt.

## Wer gibt frei?

| Klasse | Beispiele | Freigabe |
|---|---|---|
| Klein | leicht umkehrbar, kein Ausfall | IT-Leiter, wenn beide Prüfer zustimmen |
| Normal | Updates, Konfiguration, Neustart | IT-Leiter, wenn beide Prüfer zustimmen |
| **Kritisch** | Zugänge, Rechte, Firewall, Löschen, Kosten | **immer du** |

Im Zweifel gilt die höhere Klasse. Bei einem Nein der Prüfer wird nichts umgesetzt.

## Zwei Arten von Fragen an dich

- **Antrag:** eine geplante Änderung. Er wartet, bis du Zeit hast. Du siehst, was passiert, was schiefgehen kann und wie es zurückgeht.
- **Riskanter Befehl:** Ein Agent ist mitten in der Arbeit, und Hermes hält ihn an. Ohne deine Antwort läuft der Befehl nicht. Du hast 30 Minuten Zeit, in Telegram 10. Danach lässt du mit einem Klick noch einmal fragen.

**Achte bei einem riskanten Befehl auf die Farbe.** Das Dashboard liest Befehl und Skript selbst:

| Farbe | Bedeutung |
|---|---|
| Grün | Liest nur. Du kannst genau diesen Befehl immer erlauben, oder Nachsehen für eine Stunde, wenn du das eingeschaltet hast |
| Gelb | Das Dashboard ist nicht sicher. **Im Zweifel ablehnen** |
| Rot | Kann etwas ändern oder löschen. Kommt jedes Mal zu dir |

Als Lesen zählt das Dashboard nur Befehle, die es ausdrücklich kennt. Unbekanntes und alles, was nach Zugangsdaten aussieht, ist gelb. Bei PowerShell-Befehlen muss auch die PowerShell auf deinem Computer zustimmen. Irren kann sich so eine Prüfung trotzdem, sieh dir den Befehl also auch selbst an. Die Stunde gilt für einen Mitarbeiter und nur für Befehle, die nichts ändern und keine Dateien anlegen.

## Was die Rechte wirklich sperren

Diese Grenzen setzt Hermes selbst durch, egal was einem Agenten gesagt wird:

- **IT-Leiter:** kein Terminal, keine Dateien, kein Browser
- **Security, Compliance, Cloud:** kein Terminal, Dateien nur lesen
- **Dokumentation:** schreibt nur Textdateien im Ordner `knowledge`
- **Netzwerk:** Dateien nur lesen. Zum Messen hat es ein Terminal. Dass es dort nichts ändert, ist eine Anweisung, keine Sperre
- **PC und On-Prem:** dürfen ändern. Vor riskanten Befehlen fragt Hermes dich

**Mit Hermes 1.0.8 oder älter** lassen sich Dateiwerkzeuge noch nicht auf Ordner begrenzen. Security, Compliance, Cloud und Netzwerk arbeiten dann ohne Dateiwerkzeuge, und die Dokumentation hält sich nur per Anweisung an ihren Ordner. `Create team.cmd` sagt dir, ob das bei dir so ist.

## Was sich das Team merkt

- **Entscheidungen:** Was du entschieden hast, steht in `knowledge/decisions.md`. Das Team sieht dort nach, bevor es dich fragt. So beantwortest du nichts zweimal.
- **Merkhefte:** Jeder Mitarbeiter hat eines in `knowledge/it-department/notebooks`, mit Eigenheiten deiner Geräte und dem, was geholfen hat.
- Beides ist einfacher Text. Du kannst ihn jederzeit lesen, berichtigen oder löschen. Passwörter gehören nicht hinein.

## Gute Aufträge

| Statt | Besser |
|---|---|
| „Mach das WLAN besser“ | „Im Schlafzimmer bricht das WLAN abends ab. Findet heraus, warum, und schlagt zwei Lösungen vor.“ |
| „Räum den PC auf“ | „Zeigt mir, was am meisten Platz braucht. Löscht noch nichts.“ |

Sag dazu, ob das Team nur nachsehen oder auch etwas ändern soll.

## Kann ich das Team vergrößern?

In 1.0 sind es genau diese acht Rollen. Rollen, die du nicht brauchst, bekommen einfach keine Aufträge und kosten dann nichts.
