# Geräte

Alles, was in deinem Netz eine Adresse hat, kannst du eintragen: NAS, Drucker, Kamera, Raspberry Pi, Smart-Home-Zentrale, Server. Das geht in einer Minute und ohne eine Datei zu öffnen.

## Eintragen

**Technik**, dann **Gerät hinzufügen**:

| Feld | Was hinein soll | Beispiel |
|---|---|---|
| Name | So heißt es überall im Dashboard | Drucker im Büro |
| Adresse | Adresse im eigenen Netz | 192.168.1.60 |
| Art | Bestimmt das Symbol | Drucker |
| Wofür | Freiwillig, hilft dem Team | Steht im Arbeitszimmer |

**Name und Adresse genügen.** Einen Port musst du nicht kennen. Das Dashboard prüft per Ping, ob das Gerät online ist, und legt einen Knopf an, wenn es eine Webseite findet.

**Verbindung testen** zeigt sofort, ob das Gerät antwortet und was es anbietet. Hinzufügen kannst du es auch, wenn es gerade aus ist.

## Die Adresse finden

- **Im Router:** Öffne seine Seite und such nach „Geräte“, „Netzwerk“ oder „DHCP“. Dort stehen Name und Adresse nebeneinander.
- **Am Gerät:** meist unter Netzwerk, WLAN oder Info.
- **Tipp:** Gib wichtigen Geräten im Router eine **feste Adresse**. Sonst ändert sie sich irgendwann, und das Dashboard meldet einen Ausfall.

## Einen bestimmten Dienst beobachten (freiwillig)

Ein Raspberry Pi kann online sein, obwohl Home Assistant darauf steht. Willst du auch das wissen, klapp **Einen bestimmten Dienst beobachten** auf und gib dessen Port ein. Dasselbe Gerät darfst du mehrmals eintragen: einmal ohne Port und einmal je Dienst.

| Gerät | Port |
|---|---|
| Alles mit einer Webseite | 80 oder 443 |
| Home Assistant | 8123 |
| Drucker | 80, 443 oder 9100 |
| Kamera | 80, 443 oder 554 |
| MQTT | 1883 |
| Linux-Server mit SSH | 22 |

## Was das Dashboard damit macht

Es schickt alle 30 Sekunden einen Ping oder öffnet kurz eine Verbindung zu dem Dienst, den du gewählt hast. Fügst du ein Gerät ohne Port hinzu, sucht es einmal nach üblichen Diensten wie einer Webseite, nur auf diesem Gerät. Es meldet sich **nirgends an** und ändert nichts. Erst nach zwei Fehlversuchen hintereinander gilt ein Gerät als weg. Dann geht im Büro das rote Licht an.

## Pausieren und entfernen

- **Pausieren** ist für Geräte, die länger aus sind. Es gibt dann keinen Alarm.
- **Entfernen** löscht nur den Eintrag, nicht das Gerät.
- Internet und dein Computer lassen sich nicht pausieren.

## Soll das Team ein Gerät betreuen?

Eintragen heißt nur: beobachten. Soll das Team auch etwas daran tun, sag es dem IT-Leiter:

> Ich habe ein NAS eingetragen. Was braucht ihr von mir, damit On-Prem es betreuen kann?

Das Team schlägt dann einen Zugang mit möglichst wenig Rechten vor und stellt dafür einen Antrag. **Schick nie ein Passwort in den Chat.**

## Grenzen

Höchstens 200 Geräte mit je einem geprüften Dienst. Alle werden gleichzeitig geprüft, ein ausgefallenes bremst die anderen also nicht. Ist ein Gerät länger weg, fragt das Dashboard seltener nach, höchstens aber alle 60 Sekunden.
