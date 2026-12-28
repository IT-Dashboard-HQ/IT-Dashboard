# Claude als technischer Partner (optional)

Das Dashboard läuft auch ohne. Diese Seite ist für dich, wenn du jemanden **außerhalb** des Teams willst, der Aufträge für dich schreibt, Anträge erklärt und Ergebnisse prüft.

Dein Team läuft in Hermes. Claude läuft in einer eigenen App und sieht nur die Ordner, die du verbindest. Treffpunkt ist der **Auftragseingang**: Claude legt dort einen Auftrag als Textdatei ab, du liest ihn im Dashboard, und **erst dein Klick schickt ihn los**.

## Einrichten

1. Installiere die **Claude Desktop-App** und melde dich an. Die Webseite allein reicht nicht, sie kommt nicht an die Ordner auf deinem Computer.
2. Beginne ein neues Gespräch, wähle **Ordner hinzufügen** und verbinde diese zwei:
   - `%LOCALAPPDATA%\hermes\it-dashboard\inbox` (der Auftragseingang)
   - `%LOCALAPPDATA%\hermes\knowledge\it-department` (das Änderungsprotokoll und die Notizen deines Teams)
3. Schick den Text unten als erste Nachricht.

**Verbinde nur diese zwei.** Im Ordner darüber liegt auch deine Anmeldung. Die braucht Claude nie.

## Die erste Nachricht

> Du bist mein technischer Partner. Mein IT-Team läuft in Hermes und wird vom IT-Leiter geführt. Du gibst dem Team nie selbst Anweisungen.
>
> Wenn etwas zu tun ist, schreib einen Auftrag an den IT-Leiter als Textdatei (`.txt`, UTF-8, höchstens 4.000 Zeichen) in den Ordner `inbox`. Der Dateiname ist der Betreff. Geht es um einen bestehenden Antrag, gehört seine Nummer in den Dateinamen, zum Beispiel `Neues Paket für 052.txt`.
>
> Ein Auftrag sagt, was geschehen soll, warum, und woran man erkennt, dass es geklappt hat. Die erste Zeile nennt, woher er kommt, zum Beispiel `Herkunft: Chat mit Claude, 05.01.2027`. Er enthält nie eine Freigabe, ein Passwort, einen Code oder einen Schlüssel. Freigeben tue nur ich, im Dashboard.
>
> Im Ordner `it-department` liest du bitte nur. `changes.md` ist das Änderungsprotokoll.

✅ **Es hat geklappt, wenn** du um einen kleinen Testauftrag bittest und er im Dashboard unter **Deine Entscheidungen** erscheint.

## Wenn ein Antrag überholt ist

Manchmal wartet ein Antrag auf dich, während schon etwas Neueres unterwegs ist. Das Dashboard markiert ihn dann mit **Besser noch nicht freigeben** und erinnert dich nicht mehr daran. Das passiert, wenn

- in deinem Auftragseingang ein Auftrag mit der Nummer des Antrags liegt, den du noch nicht abgeschickt hast
- du so einen Auftrag geschickt hast und das Team den Antrag seither nicht aktualisiert hat
- im Antrag der Weg zurück noch offen ist

Das Fenster zeigt die nächsten Schritte der Reihe nach, zum Beispiel: zuerst den neueren Auftrag abschicken, dann warten. Der Antrag meldet sich von selbst wieder, sobald er fertig ist. Bist du sicher, geht auch **Trotzdem freigeben**.

**Ein Fall ist anders:** Wurde der Antrag nach der Prüfung geändert oder kann das Dashboard das nicht mehr vergleichen, gibt es kein „Trotzdem freigeben“. Klick auf **Neue Prüfung verlangen**. Steht die neue Prüfung im Protokoll, kannst du freigeben.

Für die ersten zwei Fälle muss die Nummer im Dateinamen oder am Anfang des Textes stehen. Der dritte geht auch ohne Assistenten.

**Kommt ein Auftrag erst nach der Freigabe,** soll der Assistent das in einer eigenen Zeile sagen: `Wann: nach der Freigabe`. Der Antrag zeigt dann die Reihenfolge statt der Warnung: erst entscheiden, dann den Auftrag abschicken.

## Gut zu wissen

- **Von wem ist ein Auftrag?** Jedes Programm auf deinem Computer kann eine Datei in den Auftragseingang legen. Das Dashboard kann den Absender nicht prüfen. Lies deshalb den ganzen Text, bevor du ihn abschickst. Eine Zeile `Herkunft: …` am Anfang zeigt es dir an, sie ist aber nur eine Behauptung des Textes.
- **Andere Assistenten** gehen auch, wenn sie eine Textdatei in diesen Ordner schreiben können.
- **Datenschutz:** Was Claude in den verbundenen Ordnern liest, geht an den Anbieter Anthropic. Im Änderungsprotokoll können Namen und Adressen aus deinem Zuhause stehen.
- **Kosten:** Claude hat einen eigenen Tarif mit eigenen Grenzen, getrennt vom Anbieter deines Teams.
