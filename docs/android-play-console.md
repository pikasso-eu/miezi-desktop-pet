# Miezi für Android – die Play-Console-Texte

Stand 24.12.2026. Fertige Entwürfe für die Freitext-Felder der Play Console zum
ersten Release (`applicationId eu.pikasso.miezi`, `versionName 1.0.0` –
`android/app/build.gradle.kts:21` und `:25`). Kein Tutorial, nur Text.

Alles in Blöcken ist zum wörtlichen Übernehmen gedacht; die Umbrüche in den
Mehrzeiler-Blöcken sind Teil des Textes (jeder Absatz steht in einer Zeile). Abgedeckt
sind die Play-Pflichtpunkte **C.1-3** (FGS-Begründung + Video), **C.1-9**
(Store-Texte), **C.1-10** (Datensicherheit, IARC, Zielgruppe, Datenschutz) und die
Vorarbeit zu **C.1-11** – `docs/android-review.md:279-288`.

**Kurzpfade** (alles unter `android/app/src/main/`): `AndroidManifest.xml` ·
`build.gradle.kts` (= `android/app/build.gradle.kts`) · `strings.xml` =
`res/values/strings.xml` (englischer Standard) · `strings-de` =
`res/values-de/strings.xml` · `Overlay.kt`, `Prefs.kt`, `MieziLog.kt`,
`MainActivity.kt` = `kotlin/eu/pikasso/miezi/…` · `backup_rules.xml` =
`res/xml/backup_rules.xml`

---

## 1. Foreground Service: Begründung „specialUse"

Grundlagen: Der Dienst ist als `foregroundServiceType="specialUse"` deklariert und
trägt den Untertyp `desktop_pet` (`AndroidManifest.xml:40-47`). Berechtigungen im
Manifest: Overlay, Vordergrunddienst, Vordergrunderlaubnis „specialUse", stille
Meldung, Autostart nach Neustart – **keine** Internetberechtigung
(`AndroidManifest.xml:6-13`). Der Takt steht, wenn der Bildschirm aus ist
(`Overlay.kt:299-300`, `Overlay.kt:431`) und wenn die Katze versteckt ist
(`Overlay.kt:431`; gemessen in `docs/android-test.md:46-47`). Gestartet und gestoppt
wird von Hand: Knopf „Katze starten"/„Katze stoppen" (`strings-de:26-27`) und
Meldungsaktion „Stopp" (`strings-de:133`).

Deutsch (386 Zeichen):

> Miezi ist ein Desktop-Pet: eine kleine Pixelkatze, die als sichtbares Overlay über Startbildschirm und anderen Apps läuft. Der specialUse-Dienst hält genau diese Anzeige am Leben – ohne Dienst ist das Tier weg. Nutzer starten und stoppen es ausdrücklich per Knopfdruck oder Meldungsaktion. Kein eigenständiger Hintergrundprozess: bei Bildschirm aus oder versteckter Katze ruht der Takt.

Englisch (378 Zeichen):

> Miezi is a desktop pet: a small pixel cat that walks as a visible overlay on top of the home screen and other apps. The specialUse service keeps exactly that view alive – without a service the animal is gone. Users explicitly start and stop it from the app or from the notification. No standalone background process: when the screen is off, or the cat is hidden, the tick stops.

Bewusst nicht enthalten: jedes Akku-Versprechen. Die App behauptet nirgends, Akku zu
sparen – die Meldung sagt nur „Katze läuft · tippen für Einstellungen" (`strings-de:129`,
`docs/android-test.md:103`), und der Hinweis zur Akku-Optimierung nennt ausdrücklich,
dass alles freiwillig ist (`strings-de:35`).

---

## 2. Drehbuch für das Funktionsvideo

Google will sehen, wofür der Dauer-Dienst da ist (`docs/android-review.md:279`).
Aufnahme mit Bordmitteln, eine Aufnahme für alles, fertig in zwei Minuten:

```sh
A="adb -s <gerät>"
$A shell appops set eu.pikasso.miezi SYSTEM_ALERT_WINDOW allow   # Overlay-Recht vorab
$A shell screenrecord --time-limit 170 /sdcard/miezi-demo.mp4    # eine Aufnahme, max. 3 min
# … jetzt das Drehbuch durchspielen …
$A pull /sdcard/miezi-demo.mp4 .
```

Drehbuch, 1:45 insgesamt:

| # | Zeit | Was im Bild ist | Was man dafür tippt |
|---|------|-----------------|---------------------|
| 1 | 0:00–0:12 | Startseite der App, darunter die Zeile „Über andere Apps · Gewährt" | nichts; oder im Onboarding Schritt 2 die Systemeinstellung öffnen und erlauben (`strings-de:14-15`) |
| 2 | 0:12–0:22 | Katze läuft über den Startbildschirm, unten am Rand über den Icons | „Katze starten", dann Home-Taste |
| 3 | 0:22–0:35 | Sie läuft, setzt sich, schläft kurz ein | die Katze einmal antippen: Herz und Hüpfer (`strings-de:19`) |
| 4 | 0:35–0:45 | Sie hoppelt davon und läuft über den Schirm | zweimal tippen, der zweite Tipp 0,3–2 s nach dem ersten (`docs/android-app.md:194-199`) |
| 5 | 0:45–0:58 | Sie baumelt am Finger und zieht auf die obere Etage | auf der Katze greifen, nach oben ziehen, loslassen (`docs/android-app.md:90-92`, `Overlay.kt:854-861`) |
| 6 | 0:58–1:12 | Ihr Menü öffnet sich; „Oben-Stil: Fledermaus" – sie hängt kopfüber an der Oberkante | 500 ms auf die Katze drücken, dann den Punkt antippen (`strings-de:71`, `strings-de:114`) |
| 7 | 1:12–1:25 | Toast „Miezi versteckt sich bis HH:MM", Katze weg; kurz darauf ist sie wieder da | im Menü „Kurz verstecken (15 min)", danach „Wieder zeigen" (`strings-de:118`, `strings-de:122`, `docs/android-test.md:46-48`) |
| 8 | 1:25–1:45 | Einstellungsseite: Figur wechseln (Katze, Pixel-Katze, Esel), Fellfarbe, Farb-Mischer; dann die Meldung aufziehen und „Stopp" | Direktweg spart Klicken: `adb shell am start -n eu.pikasso.miezi/.MainActivity --es page settings` (`docs/android-test.md:10`) |

Dreh-Hinweise aus der Praxis: eine laufende Katze wandert unter dem Finger weg – erst
antippen, bis sie sitzt, dann greifen (`docs/android-app.md:201-208`); auf dem
Xiaomi-Testgerät sind `input tap/swipe` gesperrt, dort von Hand drehen
(`docs/android-app.md:235-237`); `screenrecord` nimmt keinen Ton auf, das Video braucht
auch keinen.

---

## 3. Datensicherheit (Data Safety)

Kernantwort im Formular: **„Erfasst oder teilt Ihre App Nutzerdaten?" → Nein**, damit
bei allen Datenkategorien „Wird nicht erfasst". Begründung je Punkt:

- **Keine Datenerhebung:** Es gibt keinen Kanal nach außen. Das Manifest nennt keine
  `INTERNET`-Berechtigung (`AndroidManifest.xml:6-13`), und die App hat keine einzige
  Laufzeit-Abhängigkeit – kein Werbenetzwerk, keine Analyse, kein Absturzmelder
  (`build.gradle.kts:59-66`, bestätigt in `docs/android-review.md:37`).
- **Keine Weitergabe:** Ohne Erhebung gibt es nichts weiterzugeben – „Kein Tracking,
  keine Werbung, keine Drittanbieter" (`strings-de:44`).
- **Keine Verschlüsselung nötig:** Die Frage nach Verschlüsselung „bei der Übertragung"
  beantwortet sich selbst: es wird nichts übertragen. Die Einstellungen liegen in den
  privaten App-Daten (`Prefs.kt`).
- **Keine Standortdaten:** Keine Standort-Berechtigung im Manifest, kein Aufruf der
  Standort-API. „Ort" im Formular meint geografischen Standort; die „Etage" unten/oben
  ist ein Bildschirmrand.
- **Löschen:** Der Nutzer löscht in der App („Zähler zurücksetzen" `strings-de:95`, mit
  Rückfrage `strings-de:96-97`) oder räumt die App-Daten. Eine Kopie bei uns gibt es
  nicht; die Gerätesicherung im Google-Konto des Nutzers siehe Prüfpunkt unten.
- **Werbung und Tracking** (separate Fragen im App-Inhalt): beides **Nein**. Ohne Netz
  ist Verfolgen technisch ausgeschlossen.

**Fehler-Ringpuffer bleibt lokal.** `MieziLog` hält die letzten 50 Meldungen im
Arbeitsspeicher (`MieziLog.kt:19` und `:21`, Absicht im Kommentar `MieziLog.kt:8-16`).
Einziger Ausgang ist der Knopf „Interne Meldungen kopieren" im Info-Dialog: Der Text
geht in die Zwischenablage, damit der Nutzer ihn selbst in eine Support-Mail fügt
(`MainActivity.kt:415-423`, `strings-de:52-53`). Von allein verlässt nichts das Gerät –
auch nicht der Puffer (`docs/android-test.md:128-129`).

**Prüfpunkt Auto-Backup – hier steht keine Gewissheit.** `android:allowBackup="true"`
(`AndroidManifest.xml:26`) mit `fullBackupContent` auf genau eine Datei: die
SharedPreferences `miezi.xml` (`backup_rules.xml:5-6`), ebenso für Cloud-Backup und
Gerät-zu-Gerät-Übertrag (`res/xml/data_extraction_rules.xml:4-11`). In dieser Datei
stehen die Einstellungen **und** die Zähler der Statistik (`Prefs.kt:19-20`, `:58-77`) –
die früheren Lauf-Zustände `running`/`last_beat` sind dagegen fort (`Prefs.kt:12-16`).
Das heißt: Android sichert diese eine Datei im Rahmen seiner automatischen Sicherung in
das Google-Konto des Nutzers; `docs/android-test.md:108` prüft, dass es genau diese eine
Datei ist. Play definiert „Erfassung" als das Übertragen von Daten von einem Gerät weg –
ob ein systemseitiges Backup in das Konto des Nutzers darunter unter „App-Backups" bzw.
„gerätespeichert" anzukreuzen ist, ist **nicht eindeutig belegt**. Vorgehen:

1. Formular wie oben ausfüllen („nichts erfasst, nichts geteilt") – das ist die
   Antwort, die dem tatsächlichen Verhalten der App am nächsten kommt.
2. Beim Durchgehen der Console prüfen, ob Zusatzfragen erscheinen (etwa zu
   App-Backups oder zu „nur auf dem Gerät gespeichert") und dort nach eigener
   Einschätzung antworten; im Zweifel die Backup-Datei als „App-Daten" mit Zweck
   „App-Funktionen" angeben.
3. Wer die Frage ganz vom Tisch haben will: `android:allowBackup="false"`. Preis: Die
   Einstellungen wandern nicht mehr auf ein neues Gerät. Entscheidung unten bei „Noch
   zu entscheiden".

Zwei Stellen von Google, gegen die das abzugleichen ist: „Erfassung" = Daten von einem
Gerät weg übertragen –
[Play-Console-Hilfe zur Datensicherheit](https://support.google.com/googleplay/android-developer/answer/10787469);
die automatische Sicherung legt die Daten im Google-Drive-Bereich des Nutzers ab –
[Android-Doku Auto Backup](https://developer.android.com/identity/data/autobackup).

---

## 4. Inhaltsbewertung (IARC)

Der Fragebogen wird durchgehend mit **Nein** beantwortet. Ein Satz je Feld:

- **Gewalt** – nein: ein Pixelhaustier läuft, sitzt, schläft; nichts tut irgendwem weh.
- **Nacktheit / sexuelle Inhalte** – nein: keine entsprechenden Figuren oder Posen.
- **Drogen, Alkohol, Tabak** – nein: keine Darstellung, kein Konsum.
- **Derbe Sprache** – nein: die App zeigt ausschließlich Menütexte (`strings-de`).
- **Glücksspiel, auch simuliert** – nein: kein Einsatz, kein Zufallsgewinn, keine Währung.
- **Käufe / virtuelle Gegenstände** – nein: kostenlos, keine Käufe in der App.
- **Werbung** – nein: keine Werbung und keine Werb-Bibliotheken (`build.gradle.kts:59-66`).
- **Chat / Nutzer interagieren miteinander** – nein: es gibt keine Kommunikation.
- **Von Nutzern erzeugte Inhalte / Teilen von Informationen** – nein: die gemischte Fellfarbe bleibt in der App.
- **Web-Browser in der App** – nein: Links öffnet die App in der System-App (`MainActivity.kt:425-432`).
- **Nachverfolgung / Tracking** – nein: ohne Netz ist Verfolgen unmöglich.

Zwei Felder, bei denen man kurz nachdenkt:

- **Ort / Standort (auch für Werbung)** – **Nein**. Es gibt keine
  Standort-Berechtigung und keinen Aufruf der Standort-API (`AndroidManifest.xml:6-13`).
  Der Bildschirmrand, an dem Miezi läuft, ist kein Standort.
- **Chat / Nutzer-Interaktion** – **Nein**. Die Katze antwortet auf Berührung (Herz,
  Hüpfer – `strings-de:19`), aber das ist ein Tier aus Sprites, kein zweiter Mensch;
  und ohne Internetberechtigung wäre alles andere technisch ausgeschlossen
  (`docs/android-app.md:260-261`).

---

## 5. Zielgruppe

Ankreuzen: **nicht für Kinder** – die Altersstufen ab 13 ankreuzen, kein Haken bei
„Kinder" (unter 13). Begründung:

- Nichts an Miezi ist kindgerichtet. Store-Texte, Screenshots und Onboarding sprechen
  Erwachsene an, die ein Haustier auf dem Rechner hatten (`strings-de:9`: „eine Katze
  zieht auf dein Handy ein"; `docs/android-app.md:1-9`). Keine Lerninhalte, keine
  Kinderstimmen, keine Werbung in Kindermedien, keine kindgerechte Gestaltung.
- Es spricht auch nichts dagegen, sie *nicht* für Kinder zu erklären: Die App hat kein
  Gefahrenpotenzial – sie ist harmlos, aber nicht für Kinder gemacht.
- Gegen die Zielgruppe „Kinder" sprechen die Families-Pflichten, die damit automatisch
  greifen: erweiterte Inhalts- und Werberichtlinien, zusätzliche Datensicherheits-
  angaben, laufende Selbstverpflichtung bei der Zielgruppenangabe und eine Prüfung, die
  das Projekt ohne Anlass mittrüge. `docs/android-review.md:286` hält genau das fest:
  „nicht ,für Kinder' ankreuzen, sonst gelten die Families-Regeln".

---

## 6. Store-Texte

### Kurzbeschreibung (max. 80 Zeichen)

Deutsch (78 Zeichen – das Limit ist 80, der Name steht schon im App-Titel):

```
Eine Pixelkatze läuft über dein Handy – streichelbar, ohne Netz, ohne Werbung.
```

Englisch (80 Zeichen, exakt am Limit):

```
A pixel cat that walks along the edge of your phone screen. No internet, no ads.
```

### Langbeschreibung (max. 4000 Zeichen)

Deutsch (2187 Zeichen):

```
Miezi & Friends – eine Katze zieht auf dein Handy ein

Sie läuft unten am Bildschirmrand entlang, über der Navigationsleiste, oder oben unter der Statusbar. Sie setzt sich, schläft ein, putzt sich, gähnt, dreht sich um. Und wenn du sie anfasst, freut sie sich: ein Herz, ein kleiner Hüpfer.

Das ist alles. Miezi ist ein Desktop-Pet, das vom Rechner aufs Handy gewechselt hat – ein kleines Pixelhaustier, das über deinen Apps wohnt und nichts will außer ein bisschen Zuwendung.

Drei Figuren, viele Felle
Zur Wahl stehen die schwarze Katze, die grober gezeichnete Pixel-Katze und ein Esel. Jede Figur trägt jedes Fell: Original, Grau, Rot, Creme, Weiß, Blaugrau, Braun. Oder du mischst selbst eine Farbe – Farbton, Sättigung, Helligkeit – und siehst ihr beim Umfärben zu.

Was man mit ihr machen kann
• Tippen: streicheln. Sie hüpfet, ein Herz erscheint.
• Zweimal tippen: sie springt dir von der Hand und hoppelt über den Schirm.
• Halten: ihr Menü – Etage, Größe, Schlafen legen, Kurz verstecken.
• Ziehen: hochheben und woanders absetzen. Nahe der Oberkante zieht sie oben ein, nahe der Unterkante unten.
• Oben steht sie aufrecht – oder hängt wie eine Fledermaus kopfüber an der Bildkante.

Miezis Leben
Die App merkt sich, was sie getrieben hat: wie viele Meter sie spaziert ist, wie lange sie geschlafen hat, wie oft sie gestreichelt und verschoben wurde. Alles sichtbar, alles auf dem Gerät, alles auf Wunsch zurückgesetzt.

Was die App nicht tut
Sie hat keinen Internetzugriff und kann deshalb nichts nach außen senden: keine Werbung, kein Tracking, kein Konto, kein Analysedienst. Deine Einstellungen und Zähler liegen auf dem Gerät und wandern nur dorthin, wohin dein Handy sie selbst mitnimmt, wenn du Geräte-Backups eingeschaltet hast. Die stille Meldung in der Leiste dient nur dem Dienst, der die Katze am Leben hält; mit „Stopp" ist sie weg. Braucht sie Ruhe, versteckt sie sich für 15 Minuten oder eine Stunde – und kommt von allein zurück.

Miezi & Friends ist quelloffen (MIT-Lizenz) und auf Windows, macOS und Linux zu Hause. Auf dem Handy läuft sie ab Android 9. Einmal gestartet bleibt sie da, wenn du es willst: Autostart nach Neustart ist ein Schalter, kein Zwang.
```

Englisch (1997 Zeichen):

```
Miezi & Friends – a cat is moving into your phone

She walks along the bottom edge of the screen, above the navigation bar, or along the top under the status bar. She sits down, falls asleep, grooms herself, yawns, turns around. And when you touch her, she is pleased: a heart, a little hop.

That is the whole idea. Miezi is a desktop pet that moved from the computer to the phone – a small pixel animal living on top of your apps, wanting nothing but a bit of attention.

Three characters, many coats
You can choose the black cat, the coarser-drawn Pixel Cat or a donkey. Every character wears every coat: original, grey, red, cream, white, blue-grey, brown. Or you mix your own colour – hue, saturation, brightness – and watch her change while you slide.

What you can do with her
• Tap: a stroke. She hops, a heart appears.
• Tap twice: she jumps off your hand and scuttles across the screen.
• Hold: her menu – floor, size, go to sleep, hide for a while.
• Drag: pick her up and put her down elsewhere. Near the top edge she moves upstairs, near the bottom she moves down.
• Upstairs she stands upright – or hangs upside down from the edge, like a bat.

Miezi's life
The app remembers what she has been up to: metres walked, hours slept, how often she was petted and picked up. All visible, all on the device, all resettable.

What the app does not do
It has no internet access and therefore cannot send anything out: no ads, no tracking, no account, no analytics. Your settings and counters stay on the device and only go where your phone takes them, if you have device backups switched on. The silent notification in the bar exists only to keep the cat alive; tap „Stop" and she is gone. If she needs quiet, she hides for 15 minutes or an hour – and comes back on her own.

Miezi & Friends is open source (MIT licence) and at home on Windows, macOS and Linux. On the phone it runs from Android 9 up. Once started she stays if you want that: autostart after reboot is a switch, not a demand.
```

Beide Texte nennen keine Zahlenkolonnen und keine SDK-Stufen – die Fakten stehen in
`build.gradle.kts:18-25` und gehören nicht in ein Ladenblatt.

---

## 7. Versionshinweise (What's new) für 1.0.0

Das Feld in der Console fasst **500 Zeichen je Sprache** – beide Texte bleiben knapp
darunter (Zählung inklusive der Zeilenumbrüche).

Deutsch (494 Zeichen):

```
Erster Release: Miezi läuft auf dem Handy, als Overlay über deinen Apps.

• Drei Figuren – Katze, Pixel-Katze, Esel – in sieben Fellfarben plus eigener Farbe.
• Zwei Etagen: unten über der Navigationsleiste, oben unter der Statusbar, auch Fledermaus.
• Streicheln, zweimal tippen, hochheben, absetzen; halten öffnet ihr Menü.
• „Kurz verstecken" für 15 Minuten oder eine Stunde.
• Laufweg, Schlaf und Streicheleinheiten zählt sie lokal, zurücksetzbar.
• Ohne Internet, ohne Werbung, ohne Konto.
```

Englisch (493 Zeichen):

```
First release: Miezi now lives on your phone – as an overlay over your home screen and apps.

• Three characters – cat, Pixel Cat, donkey – in seven coats plus your own colour.
• Two floors: bottom above the navigation bar, top under the status bar, also hanging like a bat.
• Stroke her, tap twice, pick her up and set her down; hold for her menu.
• „Hide for a while" – 15 minutes or an hour.
• She counts metres walked, sleep and pets – local, resettable.
• No internet, no ads, no account.
```

---

## 8. Datenschutzerklärung – der Android-Absatz

Zusätzlich zur Desktop-Fassung. Die Projektseite nennt
`pikasso.eu.org/miezi-desktop-pet.html` (`strings-de:46-47`), die bestehende Erklärung
liegt unter `pikasso.eu.org/datenschutz.html`
(`github-profiles/pikasso-dotgithub/profile/README.md:69`). Fließtext ohne HTML:

**Deutsch**

**Die Android-App „Miezi"**

Neben der Desktop-Version für Windows, macOS und Linux gibt es Miezi & Friends auch als
App für Android. Kurz gefasst: Die App kann keine Daten senden, weil sie keinen Zugang
zum Netz hat.

**Kein Netzwerkzugang** – Die App ist ohne Internetberechtigung gebaut; das Manifest der
Android-App nennt keine `INTERNET`-Berechtigung
(`android/app/src/main/AndroidManifest.xml`). Sie enthält keine Bibliotheken Dritter –
keine Werbung, keine Analyse, keine Absturzmelder, keine Social-Media-Anbindung. Android
verweigert der App jedes Netzwerk, unabhängig davon, was der Nutzer tut.

**Was auf dem Gerät liegt** – Gespeichert werden die Einstellungen (Figur, Fellfarbe,
Größe, Etage, Autostart, Vollbild-Rückzug) und die Zähler der Statistik (Laufweg,
Schlafzeit, gestreichelt, verschoben). Beides liegt in den privaten App-Daten auf dem
Gerät. Die Zähler lassen sich in der App zurücksetzen, die Einstellungen verschwinden
mit dem Löschen der App-Daten.

**Backups** – Die App nimmt am automatischen Backup von Android teil. Dabei sichert das
Betriebssystem – nicht die App – genau eine Datei: die App-Einstellungen samt den
Zählern der Statistik. Dieses Backup liegt im Konto des Nutzers und folgt den
Backup-Einstellungen seines Geräts; beim Umzug auf ein neues Handy wandert es mit. An
diesen Zahlen ist kein Personenbezug: kein Name, keine Adresse, keine Kennung, kein
Standort. Wer das nicht will, schaltet die Gerätesicherung aus oder nimmt Miezi in den
Backup-Einstellungen von Android aus.

**Fehlermeldungen** – Die App führt ein kurzes Gedächtnis interner Meldungen: die
letzten fünfzig Zeilen, im Arbeitsspeicher. Diese Meldungen verlassen das Gerät nicht
von selbst. Im Info-Dialog gibt es den Knopf „Interne Meldungen kopieren"; der Text
landet in der Zwischenablage und nur dann in einer Support-Mail, wenn der Nutzer diese
selbst schreibt und einfügt.

**Support** – Kontakt ausschließlich über eine freiwillige E-Mail an
info@pikasso.eu.org (`strings-de:50-51`). Die App fragt keine Kontaktdaten ab; es gibt
kein Konto und keine Registrierung. Was du uns schreibst, bleibt eine normale E-Mail.

**Standort** – Die App erfragt keinen Standort und kann keinen lesen. „Etage unten" und
„Etage oben" beschreiben Ränder des Bildschirms.

**Quelltext** – Der vollständige Code liegt öffentlich auf GitHub unter
`pikasso-eu/miezi-desktop-pet`, lizenziert unter MIT. Jede Aussage dieser Erklärung
lässt sich dort nachprüfen.

**English**

**The Android app „Miezi"**

Alongside the desktop versions for Windows, macOS and Linux, Miezi & Friends also exists
as an Android app. In short: the app cannot send data, because it has no way to reach
the network.

**No network access** – The app is built without the internet permission; its manifest
lists no `INTERNET` permission. It contains no third-party libraries – no advertising,
no analytics, no crash reporters, no social media links. Android denies the app any
network, whatever the user does.

**What is stored on the device** – Stored are the settings (character, coat colour,
size, floor, autostart, fullscreen withdrawal) and the statistics counters (distance
walked, sleep, pets, moves). Both sit in the app's private data on the device. Counters
can be reset inside the app; settings go away when you clear the app data.

**Backups** – The app takes part in Android's automatic backup. There the operating
system – not the app – saves exactly one file: the app settings along with the
statistics counters. That backup lives in the user's own account and follows the backup
settings of their device; when moving to a new phone, it travels along. The figures carry
no personal reference: no name, no address, no identifier, no location. To avoid it, turn
the device backup off or exclude Miezi in Android's backup settings.

**Error messages** – The app keeps a short memory of internal messages: the last fifty
lines, in memory. These messages never leave the device on their own. The info dialog
offers „Copy internal messages"; the text goes to the clipboard and only into a support
mail if the user writes that mail and pastes it.

**Support** – Contact only through a voluntary e-mail to info@pikasso.eu.org. The app
asks for no contact details; there is no account and no registration. Whatever you send
us stays an ordinary e-mail.

**Location** – The app never asks for a location and cannot read one. „Floor bottom" and
„floor top" describe edges of the screen.

**Source code** – The complete code is public on GitHub at
`pikasso-eu/miezi-desktop-pet`, licensed under MIT. Every claim in this policy can be
checked there.

---

## Noch zu entscheiden

Punkte, die nur Dirk klären kann:

- **Händlerstatus und Adresse (EU-DSA)** – wer als Händler auftritt, dessen Adresse
  wird öffentlich angezeigt; welches Konto und welche Adresse genannt werden, ist die
  schwer rückgängig zu machende Entscheidung (`docs/android-review.md:287`, C.1-11).
- **Datenschutz-URL für die Console** – die bestehende Erklärung unter
  `pikasso.eu.org/datenschutz.html` muss vorher den Android-Absatz aus Teil 8 erhalten;
  eingetragen wird dann die URL selbst.
- **Altersfreigabe und Zielgruppen-Haken** – welche Altersstufen außer „nicht für
  Kinder" angekreuzt werden (13+, 18+), und ob die App damit in der Suche für
  Minderjährige sichtbar bleibt.
- **Auto-Backup in der Datensicherheit** – bei „nichts erfasst" bleiben und die
  Backup-Frage offen beantworten, oder `allowBackup="false"` setzen und die Frage
  abschneiden (Teil 3, Prüfpunkt).
- **Testphase** – bei einem privaten Entwicklerkonto nach November 2023: 12 Tester über
  14 Tage vor dem Produktions-Release; das bestimmt den Termin
  (`docs/android-review.md:288`, `docs/android-test.md:135`).
- **Store-Material** – Icon 512×512 und Feature-Grafik 1024×500 (de und en) liegen als
  PNG in `art/store/`, erzeugt von `tools/make_store_graphics.py`. **Fehlt: vier bis
  acht Screenshots** – Katze auf dem Homescreen, Einstellungen, Fledermaus-Modus,
  Katzenmenü, Farb-Mischer. Die gehen nur auf dem Gerät
  (`docs/android-review.md:285`, Aufnahme in `docs/android-test.md`).
