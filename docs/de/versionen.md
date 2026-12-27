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

1. Unter **Releases** nachsehen und die ZIP-Datei herunterladen. Lass sie in **Downloads** liegen.
2. Öffne die ZIP-Datei und doppelklick auf `Install.cmd`, genau wie beim ersten Mal.
3. Im Browser `Strg + F5` drücken.

Das Programm prüft die Datei zuerst und sichert alles, was es ersetzt. Einstellungen, Zugang, Berichte und Team bleiben, wie sie sind. Startet die neue Version nicht, kommt die alte von selbst zurück.

**Zurück zur alten Version:** `"Update dashboard.cmd" --undo` in der Eingabeaufforderung ausführen.

**Entscheidest du in Telegram?** Starte nach einem Update auch Hermes neu.

## Für Entwickler: eine Version veröffentlichen

1. Während der Arbeit jede Änderung sofort im Changelog unter „Unreleased“ eintragen, auf Englisch.
2. Nummer festlegen: Fehler behoben → letzte Zahl. Neue Funktion → mittlere Zahl. Bestehendes funktioniert anders oder Daten müssen umgezogen werden → erste Zahl.
3. `VERSION` in `dashboard.py` setzen und „Unreleased“ in `## [Nummer] - JJJJ-MM-TT` umbenennen.
4. Alle Tests ausführen.
5. Auf persönliche Daten prüfen: Namen, Adressen, Protokolle, Schlüssel. Eigene Muster kommen in `tests/privat.txt`, eines je Zeile, `test_paket_a.py` sucht danach.
6. `python3 tools/release.py` ausführen. Das baut die ZIP-Datei in `release/`.
7. Auf GitHub den Tag `vNummer` und das Release anlegen, Text aus dem Changelog übernehmen und die ZIP-Datei anhängen.

**Regeln**
- Ein veröffentlichtes Release wird nie nachträglich geändert. Stimmt etwas nicht, kommt eine neue letzte Zahl.
- Eine neue Version muss die Dateien der vorherigen lesen können.
- Sicherheitskorrekturen bekommen sofort ein eigenes Release.
