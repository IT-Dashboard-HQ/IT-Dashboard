# Einstellungen

Du musst für nichts davon eine Datei bearbeiten.

## Das Menü (oben rechts)

Darstellung, Büroleben und Ton gelten für den Browser, in dem du gerade bist. Was unter „Dashboard“ steht, gilt für das ganze Programm, manches davon siehst du nur an diesem Computer.

### Darstellung

| Einstellung | Wirkung |
|---|---|
| Pixel | Wie grob das Bild gezeichnet wird. Gröber ist schneller. Beginnt sehr fein und wird auf langsamen Computern von selbst einmal gröber |
| Felder | Größe der Textfelder |
| Felder durchsichtig | Das Büro scheint durch |
| Leuchten und Spiegelungen | Schöner, aber anstrengender. **Ruckelt es, zuerst das ausschalten** |
| Kinomodus | Nur das Büro, Ende mit `Esc` |
| Kamera zurücksetzen | Zurück zur Ausgangsansicht |

### Büroleben

| Einstellung | Wirkung |
|---|---|
| Bewegtes Büro | Ausgeschaltet steht das Bild fast still und braucht kaum Rechenleistung |
| Pausenwitze | Erfundene Sprüche im Pausenraum |
| Kater und Dekoration | Das Tier und der Schmuck |

### Ton und Hinweise

| Einstellung | Wirkung |
|---|---|
| Ton bei Rückfragen | Klingelt, wenn jemand dein OK braucht |
| Bürogeräusche | Mit eigenem Regler, zu Beginn stumm |
| Windows-Hinweis dazu | Meldung, auch wenn das Fenster verdeckt ist |

### Freigaben und Zugang

| Einstellung | Wirkung |
|---|---|
| Ohne Rückfrage erlaubt | Zeigt, was ohne Frage laufen darf, und nimmt es auf Wunsch zurück. Hier schaltest du auch „Eine Stunde lang nicht mehr fragen“ ein, zu Beginn ist das aus |
| Passwort und Anmeldung | Öffnet eine eigene Seite, siehe unten |
| Freigaben in Telegram stoppen | Not-Aus. Wieder einschalten geht nur am Computer |
| Abmelden | Beendet die Sitzung in diesem Browser |

### Dashboard

| Einstellung | Wirkung |
|---|---|
| Problem melden | Sammelt, was beim Suchen eines Fehlers hilft. Du hakst jede Angabe selbst an |
| Version, Täglich nach Updates sehen | Siehe [Versionen und Updates](versionen.md) |
| Mit Windows starten | Startet das Dashboard bei der Windows-Anmeldung |
| English | Stellt die Sprache um. Das Dashboard startet neu, und du meldest dich wieder an. Nutzt du Freigaben in Telegram, starte auch Hermes neu |
| Dashboard beenden | Schaltet es ganz aus |

## Passwort und Anmeldung

| Einstellung | Wirkung |
|---|---|
| Passwort ändern | Meldet alle anderen Geräte ab |
| Code bei der Anmeldung | Zweiten Faktor ein- oder ausschalten. Braucht Passwort und gültigen Code |
| Neues Handy oder andere App | Neues Bild scannen. Die alte App gilt, bis die neue bestätigt ist |
| Rettungscodes erneuern | Zehn neue, die alten gelten nicht mehr |
| Freigaben in Telegram | Einrichten oder neuen Code erzeugen |
| Riskante Befehle in Telegram | Zu Beginn aus |
| Handy verbinden | Bild, Anleitung und Fingerabdruck |
| Zertifikat neu erstellen | Etwa alle zwei Jahre oder wenn dein Computer eine neue Adresse hat |
| Alle anderen Geräte abmelden | Sofort |

## Weitere Stellen

| Was | Wo |
|---|---|
| Geräte | Technik |
| Name der Firma | Firma, „Firma umbenennen“ |
| Namen der Mitarbeiter | IT-Abteilung, jemanden anklicken, „Umbenennen“. Leer heißt: wieder der ursprüngliche Name |
| Radiosender | Mein Büro, Radio, „Sender hinzufügen“ |
| Eigenes Tageslimit | KI und Kosten, „Eigenes Tageslimit, wenn du magst“. Nur ein Hinweis, angehalten wird nichts |
| Ton der Glocke | Einstellungen, „Glocke läutet“ |
| Kamera beim Feiern | Einstellungen, „Kamera fährt zur Feier an der Glocke“. Zu Beginn aus |
| Guthaben bei Nous | Einstellungen, „Guthaben bei Nous zeigen“. Aus heißt: Es wird nicht mehr abgefragt, und der letzte Betrag ist gelöscht |
| Dein Aussehen | Mein Büro, Spiegel |
| KI-Modell je Agent | in Hermes |

## Für Fortgeschrittene

In `settings.json` lassen sich diese Werte ändern. Danach das Dashboard neu starten, bei den Telegram-Werten auch Hermes.

| Wert | Bedeutung | Standard |
|---|---|---|
| `port` | Port des Dashboards | 8790 |
| `backup` | Ordner mit deinen Sicherungen, je Sicherung ein Unterordner `JJJJ-MM-TT`. Die Seite Technik zeigt dann die jüngste | leer |
| `telegram_thema` | Nummer des Telegram-Themas für Entscheidungen. `0` heißt: im Hauptchat mit dem Bot | 0 |

Alle anderen Werte schreibt das Dashboard selbst.

## Was wird wie lange gespeichert?

| Was | Dauer |
|---|---|
| Messwerte | 24 Stunden |
| Erreichbarkeit der Geräte | 7 Tage |
| Kosten | 90 Tage |
| Fotos vom Büro für den Bericht | höchstens 60 |
| Wochenberichte | 12 Monate |

## Verbindungen nach außen

| Ziel | Wann |
|---|---|
| Dein KI-Anbieter | über Hermes, wenn das Team arbeitet |
| 1.1.1.1 | jede Minute, um zu prüfen, ob das Internet da ist |
| GitHub | einmal am Tag, um nach einer neuen Version zu sehen. Lässt sich abschalten |
| Nous | jede halbe Stunde für dein Guthaben, über Hermes und mit dessen Anmeldung. Nur wenn du Nous nutzt, und es lässt sich abschalten |
| laut.fm, YouTube | nur, wenn du das Radio startest |
| Telegram | nur, wenn du es eingerichtet hast |

Das Dashboard sendet keine Nutzungsdaten an die Entwickler.
