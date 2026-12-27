# Hilfe

## Erste Hilfe bei fast allem

1. Drück im Browser `Strg + F5`.
2. Prüf, ob Hermes läuft. Oben im Dashboard steht „Hermes-Dienst läuft“.
3. Beende das Dashboard unter **Ansicht** und starte es neu.

## Starten und Anmelden

| Problem | Lösung |
|---|---|
| Die Seite öffnet sich nicht | Verknüpfung „IT-Dashboard“ auf dem Desktop doppelklicken. Letzte Zeilen in `dashboard.log` ansehen |
| Port ist belegt | In `settings.json` einen anderen Port eintragen, zum Beispiel 8791 |
| Ich muss mich zweimal anmelden | Du öffnest `127.0.0.1`. Nimm `http://localhost:8790` |
| Passwort vergessen | Am Computer `New login.cmd` starten. Dein Team und deine Daten bleiben erhalten |
| Handy mit Authenticator weg | „Mit Rettungscode anmelden“ |
| „Zu viele Fehlversuche“ | Abwarten, die Zeit steht dabei |
| Der Code stimmt nie | Uhrzeit am Handy auf automatisch stellen |

## Team

| Problem | Lösung |
|---|---|
| Niemand arbeitet, obwohl etwas offen ist | Dem IT-Leiter schreiben: „Bitte weitermachen, was ist noch offen?“ Das passiert vor allem nach einem Neustart |
| Der IT-Leiter antwortet nicht | Guthaben beim KI-Anbieter prüfen, dann den Hermes-Dienst |
| Eine Frage ist abgelaufen | Der Befehl lief nicht. Oben im Balken auf „Noch einmal fragen“ klicken |
| Ein Antrag wirkt unklar | Auf „Rückfrage“ klicken. Das ist keine Freigabe |
| Zu teuer | Unter „KI und Kosten“ nachsehen, wer am meisten verbraucht. In Hermes ein günstigeres Modell wählen |

## Geräte

| Problem | Lösung |
|---|---|
| „Antwortet nicht“, obwohl es läuft | Adresse geändert? Port richtig? [Adresse finden](geraete.md#die-adresse-finden) |
| Ständig rotes Licht | Gerät pausieren, wenn es länger aus ist |

## Handy und Telegram

| Problem | Lösung |
|---|---|
| Handy erreicht die Seite nicht | Gleiches WLAN? Gastnetz und VPN trennen oft. Windows-Firewall: privates Netz erlauben |
| Warnung im Browser | Zertifikat noch nicht installiert, oder dein Computer hat eine neue Adresse |
| In Telegram kommt nichts an | Eingerichtet? Not-Aus gedrückt? Nachsehen unter „Passwort und Anmeldung“ |
| „Dieser Knopf gilt nicht mehr“ | Der Antrag wurde geändert oder ist schon entschieden. Die neue Nachricht nehmen |

## Es ruckelt

Unter **Ansicht** „Leuchten und Spiegelungen“ ausschalten, dann „Pixel“ gröber stellen. Im Browser muss die Hardwarebeschleunigung an sein.

## Alles sichern, umziehen, entfernen

- **Sichern:** den Ordner `it-dashboard` und den Ordner `knowledge` kopieren. Die Kopie enthält Zugangsdaten, also gut aufheben.
- **Entfernen:** „Mit Windows starten“ ausschalten, Dashboard beenden, Ordner `it-dashboard` löschen. Hermes bleibt.

## Nichts davon hilft?

[Fehler melden](../../../../issues/new/choose). Bitte ohne Passwörter, Codes und Adressen.
