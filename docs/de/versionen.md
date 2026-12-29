# Versionen und Updates

## Was die Nummern bedeuten

`1.4.2` heißt: große Version **1**, Funktionsstand **4**, Korrektur **2**.

| Änderung | Beispiel | Was du tun musst |
|---|---|---|
| Letzte Zahl | 1.0.0 → 1.0.1 | Nichts, nur Fehler behoben |
| Mittlere Zahl | 1.0.1 → 1.1.0 | Nichts, es gibt Neues |
| Erste Zahl | 1.9.0 → 2.0.0 | „Vor dem Update“ im Changelog lesen |

Was neu ist, steht im [Changelog](../../CHANGELOG.de.md).

## Neue Version holen

**Ab Version 1.1.0:** Das Dashboard meldet sich, wenn es eine neue Version gibt. Klick auf **Ansehen**, dann auf **Jetzt aktualisieren**. Nach etwa einer Minute lädt die Seite von selbst neu, und du meldest dich wieder an. Das geht an dem PC, auf dem das Dashboard läuft.

**Von Version 1.0.0 aus, oder wenn du es lieber von Hand machst:**

1. Unter **Releases** nachsehen und die ZIP-Datei herunterladen. Lass sie in **Downloads** liegen.
2. Öffne die ZIP-Datei und doppelklick auf `Install.cmd`, genau wie beim ersten Mal. Es erkennt deine Einrichtung und tauscht nur das Programm aus.
3. Im Browser `Strg + F5` drücken.

Auf beiden Wegen wird die Datei zuerst geprüft und alles gesichert, was ersetzt wird. Einstellungen, Zugang, Geräte, Berichte, Chats und Team bleiben, wie sie sind. Startet die neue Version nicht, kommt die alte von selbst zurück.

**Ist die Datei wirklich von uns?** Ab Version 1.2.0 ist jedes Release unterschrieben. Das Dashboard nimmt ein Update nur mit unserer Unterschrift an, egal woher die Datei kommt. Der Schlüssel liegt nicht auf GitHub. Wer sich dort Zugang verschafft, kann dir also keine veränderte Version unterschieben. Eine ganz neue Installation kann das nicht prüfen, lade deshalb immer von der Release-Seite dieses Projekts.

**Anweisungen der Agenten:** Wer noch die mitgelieferten Anweisungen hat, bekommt die neuen, mit Sicherung. Hast du oder dein Team sie geändert, bleiben sie, und das Dashboard nennt diese Agenten.

**Nach neuen Versionen sehen:** Einmal am Tag fragt das Dashboard bei GitHub nach der neuesten Versionsnummer. Über dich wird nichts gesendet, GitHub sieht nur deine Internetadresse, wie bei jeder Webseite. Ohne deinen Klick wird nichts geladen oder geändert. Abschalten kannst du es unter **Einstellungen**, **Täglich nach Updates sehen**.

**Zurück zur alten Version:** `"Update dashboard.cmd" --undo` in der Eingabeaufforderung ausführen.

**Entscheidest du in Telegram?** Starte nach einem Update auch Hermes neu.

## Für Entwickler: eine Version veröffentlichen

1. Während der Arbeit jede Änderung sofort im Changelog unter „Unreleased“ eintragen, auf Englisch.
2. Nummer festlegen: Fehler behoben → letzte Zahl. Neue Funktion → mittlere Zahl. Bestehendes funktioniert anders oder Daten müssen umgezogen werden → erste Zahl.
3. `VERSION` in `dashboard.py` setzen und „Unreleased“ in `## [Nummer] - JJJJ-MM-TT` umbenennen.
4. Alle Tests ausführen.
5. Auf persönliche Daten prüfen: Namen, Adressen, Protokolle, Schlüssel. Eigene Muster kommen in `tests/privat.txt`, eines je Zeile, `test_paket_a.py` sucht danach.
6. `python3 tools/release.py` ausführen. Das baut die ZIP-Datei in `release/`.
7. Unterschreiben: `python3 tools/sign.py`. Das kann nur, wer den Schlüssel hat. Die Unterschrift steht im Kommentar der ZIP-Datei, es bleibt eine einzige Datei. Ohne sie nimmt kein Dashboard das Update an.
8. Auf GitHub den Tag `vNummer` und das Release anlegen, Text aus dem Changelog übernehmen und die ZIP-Datei anhängen.

**Regeln**
- Ein veröffentlichtes Release wird nie nachträglich geändert. Stimmt etwas nicht, kommt eine neue letzte Zahl.
- Der Schlüssel kommt nie auf GitHub oder in einen Chat. In `signature.py` lässt sich ein zweiter öffentlicher Schlüssel eintragen, um den ersten Schritt für Schritt abzulösen.
- Eine neue Version muss die Dateien der vorherigen lesen können.
- Sicherheitskorrekturen bekommen sofort ein eigenes Release.
