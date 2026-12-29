# Einrichtung Schritt für Schritt

Plane etwa 30 Minuten ein. Du brauchst keine Vorkenntnisse. Nach jedem Schritt steht, woran du erkennst, dass er geklappt hat.

**Inhalt:** [1 Installieren](#1-installieren) · [2 Zugang](#2-zugang-anlegen) · [3 Kennenlernen](#3-das-kennenlern-gespräch) · [4 Geräte](#4-geräte-eintragen) · [5 Erster Auftrag](#5-dein-erster-auftrag) · [6 Handy](#6-handy-verbinden-optional) · [7 Telegram](#7-freigaben-in-telegram-optional) · [8 Claude](#8-claude-als-technischer-partner-optional)

## 1. Installieren

1. Öffne auf GitHub rechts **Releases** und lade die Datei `it-dashboard-….zip` herunter, nicht „Source code“. Lass sie in **Downloads** liegen.
2. Öffne die ZIP-Datei und doppelklick auf **`Install.cmd`**. Entpacken oder kopieren musst du nichts.
3. Beantworte die Fragen. Enter heißt immer Ja.

| Frage | Wann sie kommt |
|---|---|
| Sprache | beim ersten Mal |
| Hermes Agent installieren? | nur, wenn es fehlt. Das Dashboard braucht dieses kostenlose Programm, es kommt direkt vom Hersteller |
| KI-Anbieter verbinden? | nur, wenn noch keiner verbunden ist. Ohne ihn kann das Team nicht arbeiten, weiter geht es, sobald er antwortet |
| Loslegen? | immer. Du siehst vorher, was passiert |

Der Rest läuft von selbst: Dateien prüfen und kopieren, Hermes-Dienst starten, Team anlegen, Dashboard starten, Verknüpfung auf den Desktop legen.

- **Windows warnt vor einem unbekannten Programm?** Klick auf „Weitere Informationen“, dann „Trotzdem ausführen“. Das Programm ist nicht signiert.
- **Dein Haupt-Agent in Hermes wird IT-Leiter.** Er arbeitet dann ohne Terminal, Dateien und Browser, denn das übernimmt das Team. Seine Dateien werden vorher gesichert. Agenten, die du schon hast, bleiben unverändert.
- **Etwas ging schief?** Starte `Install.cmd` noch einmal. Es macht da weiter, wo es stehen blieb.
- **Kosten:** Setz bei deinem KI-Anbieter ein **monatliches Ausgabenlimit**. Acht Agenten verbrauchen mehr als ein einzelner Chat.
- **Windows fragt nach der Firewall?** Erlaub nur **private Netzwerke**.
- **Als Lesezeichen** taugt `http://localhost:8790`, nicht `127.0.0.1`.
- **Doch nicht?** Führ im Ordner `it-dashboard` in der Eingabeaufforderung `"Create team.cmd" --undo` aus. Dann ist dein Haupt-Agent wieder wie vorher.

✅ **Geklappt, wenn** sich der Browser öffnet und „Zugang einrichten“ zeigt.

## 2. Zugang anlegen

1. Wähl ein Passwort mit mindestens zehn Zeichen.
2. Entscheide, ob die Anmeldung zusätzlich einen Code verlangt:
   - **Mit Code (empfohlen):** Scann das Bild mit Microsoft oder Google Authenticator und gib den Code ein.
   - **Ohne Code:** Klick auf „Ohne Code fortfahren“. Dann genügt das Passwort, auch für Freigaben. Umstellen kannst du das jederzeit.
3. Mit Code bekommst du zehn **Rettungscodes**. Druck sie oder leg sie in deinen Passwortmanager. Sie werden nur einmal gezeigt.

✅ **Geklappt, wenn** du das Büro siehst.

## 3. Das Kennenlern-Gespräch

Beim ersten Start erscheint ein Balken: **Leo möchte dich kennenlernen**. Klick auf **Starten**. Er stellt dir fünf kurze Fragen, zum Beispiel, worum sich das Team kümmern soll, welche Geräte dir wichtig sind und was es auf keinen Fall anfassen darf. Du kannst jede Frage überspringen.

Danach zeigt er dir eine Zusammenfassung. **Erst wenn du sie bestätigst, wird etwas gespeichert.** Das Gespräch lässt sich jederzeit wiederholen: Schreib ihm „Lass uns das Kennenlern-Gespräch noch einmal machen“.

✅ **Geklappt, wenn** deine Zusammenfassung stimmt und du „Passt“ geantwortet hast.

## 4. Geräte eintragen

Internet, Router und dein Computer sind schon da, der Router wird automatisch gefunden. Alles andere trägst du unter **Technik**, **Gerät hinzufügen** ein:

![Gerät hinzufügen](../images/de/add-device.jpg)

1. Name und Adresse eintragen.
2. Auf **Verbindung testen** klicken.
3. Auf **Hinzufügen** klicken.

Du kennst die Adresse nicht? So findest du sie: [Geräte](geraete.md#die-adresse-finden)

✅ **Geklappt, wenn** beim Gerät grün „läuft“ steht.

## 5. Dein erster Auftrag

Öffne **Mein Büro** und schreib dem IT-Leiter etwas Harmloses:

> Verschafft euch einen Überblick über meinen Computer und meine Geräte. Ändert nichts. Sag mir die drei wichtigsten Dinge, die euch auffallen.

Unter **IT-Abteilung** siehst du dabei zu, unter **Ablauf** steht jeder Schritt.

✅ **Geklappt, wenn** ein Bericht mit drei Punkten kommt. **Damit bist du fertig.** Der Rest ist freiwillig.

## 6. Handy verbinden (optional)

Am Computer: **Einstellungen**, **Passwort und Anmeldung**, **Handy verbinden**. Dort stehen ein Bild zum Scannen und die Anleitung für Android und iPhone. Beim ersten Mal warnt der Browser, das ist normal.

**Vergleich den Fingerabdruck**, bevor du das Zertifikat installierst. Das Handy muss im selben WLAN sein.

✅ **Geklappt, wenn** sich die Seite am Handy ohne Warnung öffnet.

## 7. Freigaben in Telegram (optional)

1. In der Hermes-App: **Messaging**, **Telegram**, „Create with QR“.
2. Eingabeaufforderung öffnen, `hermes plugins enable telegram-decisions` ausführen und Hermes neu starten. Das Plugin war beim Herunterladen dabei.
3. Am Computer: **Einstellungen**, **Passwort und Anmeldung**, **Freigaben in Telegram**, **Einrichten**. Scann das Bild. In deiner App entsteht der Eintrag „IT-Freigabe“.
4. Probier es mit einem Testantrag aus: Lehn ihn ab und schick zuerst absichtlich einen falschen Code.
5. **Riskante Befehle in Telegram** schaltest du erst danach ein.

Sichere auch dein Telegram-Konto: zweistufige Bestätigung und Code-Sperre einschalten.

✅ **Geklappt, wenn** der falsche Code abgewiesen und der richtige angenommen wird.

## 8. Claude als technischer Partner (optional)

Jemand außerhalb des Teams, der Aufträge für dich schreibt und Anträge erklärt: [Claude als technischer Partner](assistent.md)

---

Etwas hängt? [Hilfe](hilfe.md)
