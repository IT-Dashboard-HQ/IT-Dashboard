# Hilfe

## Erste Hilfe bei fast allem

1. Drück im Browser `Strg + F5`.
2. Prüf, ob Hermes läuft. Oben im Dashboard steht „Hermes-Dienst läuft“.
3. Beende das Dashboard unter **Einstellungen** und starte es neu.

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
| Niemand arbeitet, obwohl etwas offen ist | Das Dashboard merkt das nach 15 Minuten: Klick unter „Deine Entscheidungen“ auf **Hier geht nichts weiter** und schick die vorbereitete Nachricht ab. Das passiert vor allem nach einem Neustart |
| „Noch nicht neu geprüft“ | Der Antrag wurde nach der Prüfung geändert. Klick auf „Neue Prüfung verlangen“ und warte, bis sie im Protokoll steht |
| „Vergleich nicht möglich“ | Dem Dashboard fehlt der frühere Stand, zum Beispiel nach dem Zurückspielen einer Sicherung. Auch hier hilft eine neue Prüfung |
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

Unter **Einstellungen** „Leuchten und Spiegelungen“ ausschalten, dann „Pixel“ gröber stellen. Im Browser muss die Hardwarebeschleunigung an sein.

## Alles sichern, umziehen, entfernen

- **Sichern:** den Ordner `it-dashboard` und den Ordner `knowledge` kopieren. Die Kopie enthält Zugangsdaten, also gut aufheben.
- **Entfernen:** „Mit Windows starten“ ausschalten, Dashboard beenden, Ordner `it-dashboard` löschen. Hermes bleibt.

## Nichts davon hilft?

Klick auf **Einstellungen**, **Problem melden**. Beschreib es, hak an, was dabei sein darf, dann öffnet sich das Formular auf GitHub fertig ausgefüllt. Startet das Dashboard nicht: [fehler melden](../../../../issues/new/choose). Bitte ohne Passwörter, Codes und Adressen.
