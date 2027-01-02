# Was ist neu

Alle Änderungen seit der ersten öffentlichen Version, das Neueste zuerst. Was die Zahlen für dich bedeuten: [Versionen und Updates](docs/de/versionen.md). English: [CHANGELOG.md](CHANGELOG.md).

## [Unveröffentlicht]

## [1.3.1] - 2027-01-02

### Behoben
- Ändert sich ein Antrag nach der Prüfung, siehst du es jetzt sofort: Was vorher dastand, ist rot und durchgestrichen, was neu ist, grün und fett, beides so groß wie der übrige Text
- Fettschrift und Code in Aufträgen sehen wieder richtig aus, ebenso die Versionsnummer unter „Einstellungen“

## [1.3.0] - 2026-12-31

### Neu
- Unter „Vorhaben“ kannst du alles mit einem Klick abschließen, stoppen oder anstoßen. Die Nachricht geht direkt an den IT-Leiter, ein paar Sekunden lang kannst du sie zurücknehmen. Eine Freigabe ist es nie, die gibt es weiter nur in der Mappe
- Du siehst, ob gerade wirklich jemand an einem Vorhaben arbeitet. Was fertig ist und nur noch deinen Blick braucht, steht unter „Wartet auf dich“
- „Guthaben bei Nous“ unter „KI und Kosten“, für alle, die Nous nutzen: wie viel noch da ist und wie lange es reicht, gemessen an dem, was Nous wirklich abbucht. Unter 5 Dollar oder bei weniger als 3 Tagen kommt ein Hinweis. Hermes fragt mit der Anmeldung nach, die es schon hat, höchstens 48-mal am Tag. Abschalten geht auch
- Die Glocke lässt sich unter „Einstellungen“ stumm schalten

### Geändert
- Feiert das Team an der Glocke, bleibt deine Ansicht, wo sie ist. Wer zusehen will, schaltet die Kamera unter „Einstellungen“ ein
- „Hier geht nichts weiter“ meldet sich auch bei Änderungen, die der IT-Leiter freigegeben hat, und ein Klick bringt die Arbeit wieder in Gang
- Vorbereitete Aufträge brauchen im Chat nur noch eine Zeile. Der ganze Text kommt auf Klick
- Das Team feiert seltener: Mehrere fertige Vorhaben sind eine Feier, danach ist die Glocke drei Stunden still

### Behoben
- „Geschlossen“ im Änderungsprotokoll zählt jetzt als fertig
- Verschneite Bäume haben keinen grünen Ring mehr an der Spitze

## [1.2.0] - 2026-12-30

### Sicherheit
- Updates sind unterschrieben. Ab dieser Version nimmt das Dashboard ein Update nur mit unserer Unterschrift an, auch eine Datei, die du selbst heruntergeladen hast. Der Schlüssel liegt nicht auf GitHub
- Ändert sich ein Antrag, nachdem Security und Compliance ihn geprüft haben, siehst du Wort für Wort, was anders ist, und freigeben geht erst nach einer neuen Prüfung. Bis dahin kommt er auch in Telegram nicht an. Danke an den ersten Nutzer auf Discord für die Idee
- In Telegram braucht ein Antrag eine vollständige Kurzfassung (Klartext, Risiko, Weg zurück, Dein Teil), sonst lässt er sich nur im Dashboard freigeben. Dasselbe gilt für einen Befehl ohne `# Was:` und `# Warum:`

### Neu
- „Hier geht nichts weiter“: ein Hinweis, wenn freigegebene Arbeit liegen bleibt, zum Beispiel nach einem Neustart von Hermes, oder wenn ein Agent angehalten ist. Ein Klick bereitet die Nachricht an den IT-Leiter vor
- „Heute im Vergleich“ unter „KI und Kosten“: Das Dashboard lernt, was ein normaler Tag kostet, und meldet sich, wenn es heute deutlich mehr wird. Einstellen musst du nichts, ein eigenes Tageslimit ist freiwillig. Es warnt nur und hält nichts an
- „Problem melden“ unter „Einstellungen“: Du hakst an, was dabei sein darf, siehst genau, was rausgeht, und das Formular auf GitHub öffnet sich fertig ausgefüllt. Was dabei öffentlich wird, steht direkt über den Knöpfen
- Aufträge zeigen, woher sie kommen, wenn es im Text steht (`Herkunft: …`), und Fettes ist fett
- Ein Hinweis, wenn laut Vorhaben etwas auf dich wartet, es aber keinen Antrag gibt
- „Kopieren“ an jeder Nachricht des IT-Leiters
- Eine Live-Demo auf der Webseite: das echte Dashboard mit erfundenen Daten, direkt im Browser

### Geändert
- Nachrichten in Telegram sind kurz und gut lesbar: oben fett das Wichtigste, darunter zugeklappt der ganze Antrag oder Befehl. Fragen, die du im Dashboard beantwortet hast, verschwinden still
- Der IT-Leiter gliedert längere Nachrichten mit kurzen Titeln. Lange Absätze stehen Satz für Satz untereinander
- Die Einrichtung fragt nur noch nach KI-Anbieter und Modell, nicht mehr nach allem anderen in Hermes. Sie sagt klar, dass das Team einen Anbieter braucht, fragt noch einmal nach, wenn du ihn in Hermes übersprungen hast, und endet ruhig, wenn du noch keinen hast
- Die Einrichtung zeigt das ganze Firmengelände bei Nacht, von oben wie im Dashboard. Ein Büro nach dem anderen geht an, und wenn alles fertig ist, wird es hell
- „Ansicht“ oben rechts heißt jetzt „Einstellungen“ und ist nach Themen sortiert
- Rot steht „Achtung“ nur noch bei echten Warnungen, nicht mehr bei Wörtern in einem Befehl

### Behoben
- Ergebnisse, die spät eintreffen, werden auch nach einem zweiten Neustart richtig nachgereicht
- Ein geschlossenes Browserfenster hinterlässt keinen langen Fehler mehr im Protokoll
- Am Handy sind alle Seiten und die Einstellungen erreichbar. Bisher ragten sie rechts aus dem Bild

## [1.1.2] - 2026-12-28

Bitte bald aktualisieren. In manchen Fällen wurde dir ein Antrag unvollständig angezeigt.

### Sicherheit
- „Ganzer Antrag“ zeigt jetzt jede Zeile eines Antrags. Fett geschriebene Punkte wie ein Risiko, Sätze ohne Überschrift und Textblöcke fehlten. In Telegram standen sie immer da
- Ändert sich irgendeine Zeile, während du den Antrag liest, gilt deine Freigabe nicht mehr und du siehst zuerst den neuen Text. Bisher blieben Änderungen in den fehlenden Zeilen unbemerkt

### Behoben
- Ein Antrag erscheint auch dann, wenn das Team in der Überschrift nach „wartet auf Freigabe“ noch etwas anhängt, zum Beispiel „Plan Fassung 2“

### Geändert
- „Besser noch nicht freigeben“ zeigt jetzt die nächsten Schritte der Reihe nach. „Auftrag öffnen“ fällt auf, „Ablehnen“ und „Trotzdem freigeben“ treten zurück
- Ein Auftrag kann sagen, dass er erst nach der Freigabe dran ist, mit einer eigenen Zeile `Wann: nach der Freigabe`. Der Antrag zeigt dann die richtige Reihenfolge statt einer Warnung
- „Ohne Rückfrage erlaubt“ zeigt, seit wann ein Befehl erlaubt ist
- „Freigaben in Telegram stoppen“ braucht zwei Klicks, ein Fehlklick schaltet nichts mehr ab
- Alles, was das Dashboard von selbst an den IT-Leiter schreibt, beginnt mit „Keine Freigabe, keine Entscheidung“
- Nach dem ersten Start werden nur Ergebnisse nachgereicht, die ab dann fertig werden

## [1.1.1] - 2026-12-27

Bitte bald aktualisieren. Danke an @W4-NERF, der die Lücken gefunden und geschlossen hat.

### Sicherheit
- Die Prüfung, ob ein riskanter Befehl nur liest, ist strenger. Mehrere Schreibweisen, mit denen ein ändernder Befehl als Nachsehen durchging, gelten nicht mehr als harmlos. Das zählt, wenn du reines Nachsehen für eine Stunde erlaubst: Solche Befehle kommen jetzt wieder zu dir
- Ein Befehl für PowerShell wird jetzt genau so gelesen, wie ihn die Shell weitergibt, auch wenn Anführungszeichen mitten im Wort stehen
- Unter Linux und macOS kann nur noch dein eigenes Konto die Datei mit deinen Anmeldedaten lesen
- Zweite Prüfung: Hält das Dashboard einen PowerShell-Befehl für reines Nachsehen, muss jetzt auch die PowerShell auf deinem Computer zustimmen. Sie zerlegt den Befehl nur und führt nichts aus. Sind sich beide nicht einig oder antwortet PowerShell nicht, kommt die Frage zu dir
- „Eine Stunde lang nicht mehr fragen“ ist aus, bis du es einschaltest, unter „Ansicht“, „Ohne Rückfrage erlaubt“
- Fehlt Hermes, holt es der Installer von der Adresse, die Nous Research in seiner Anleitung nennt

## [1.1.0] - 2026-12-27

### Neu
- Update mit einem Klick: Das Dashboard meldet sich, wenn es eine neue Version gibt, zeigt, was neu ist, sichert alles, aktualisiert und startet neu. Startet die neue Version nicht, kommt die alte von selbst zurück
- Nach einem Update bekommen Agenten mit den mitgelieferten Anweisungen die neuen. Anweisungen, die du selbst geändert hast, bleiben
- Unter „Ansicht“: deine Version, nach einer neuen suchen und ein Schalter für den täglichen Blick zu GitHub

### Behoben
- Installer: Ist das Internet noch nicht da, wartet er und versucht es noch einmal. Antwortet der KI-Anbieter nicht, steht der Grund gleich dabei

## [1.0.0] - 2026-12-27

Erste öffentliche Version.

### Neu
- Team aus acht Agenten mit festen Aufgaben und Rechten
- Über Anträge und riskante Befehle entscheiden, im Dashboard und in Telegram
- Erklärt riskante Befehle in Klartext und prüft selbst, ob sie nur lesen
- Seiten für Geräte, KI und Kosten, Vorhaben und Ablauf
- Eigene Geräte eintragen, testen, pausieren und entfernen. Name und Adresse genügen, der Router wird von selbst gefunden
- Installer, der alles einrichtet, von Hermes bis zur Verknüpfung, und nur fragt, was du entscheiden musst. Dabei siehst du, wie ein Büro nach dem anderen hell wird
- Das Team merkt sich etwas: deine Entscheidungen und ein Notizbuch je Mitarbeiter, dort wird nachgesehen, bevor dich jemand noch einmal fragt
- Anmeldung mit Passwort, freiwilligem zweitem Faktor und Wiederherstellungscodes
- Verschlüsselter Zugriff vom Handy im eigenen Netz
- 3D-Firma mit Gelände, IT-Abteilung und deinem eigenen Büro
- Liste der Befehle, die Hermes von sich aus erlaubt hat, mit Programm und Länge, nie mit Zugangsdaten
- Anträge, die überholt oder noch nicht fertig sind, sagen das und erinnern dich nicht mehr
- Anleitung für Claude als freiwilligen technischen Partner, der Aufträge im Briefkasten vorbereitet
- Programm, das das Team anlegt, mit Vorschau und Weg zurück
- Update-Programm mit Sicherung und Weg zurück
- Kennenlernen mit dem IT-Leiter bei der Einrichtung
- Wochenbericht als PDF, 30 Erfolge in der Sternwarte, Radio
- Englisch und Deutsch, jederzeit umschaltbar
- Jeder Mitarbeiter lässt sich umbenennen
- Ein Garten, der mit fertigen Vorhaben und Erfolgen wächst

### Bekannte Grenzen
- Nur Windows
- Das Team hat genau acht feste Rollen
- Höchstens 200 Geräte mit je einem geprüften Dienst

[Unveröffentlicht]: ../../compare/v1.3.1...HEAD
[1.3.1]: ../../releases/tag/v1.3.1
[1.3.0]: ../../releases/tag/v1.3.0
[1.2.0]: ../../releases/tag/v1.2.0
[1.1.2]: ../../releases/tag/v1.1.2
[1.1.1]: ../../releases/tag/v1.1.1
[1.1.0]: ../../releases/tag/v1.1.0
[1.0.0]: ../../releases/tag/v1.0.0
