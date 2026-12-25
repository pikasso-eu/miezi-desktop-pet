# Miezi für Android – die Play-Console-Texte

Stand 24.12.2026. Fertige Entwürfe für die Freitext-Felder der Play Console zum
ersten Release (`applicationId org.eu.pikasso.miezi`, `versionName 1.3.0` –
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
`MainActivity.kt` = `kotlin/org/eu/pikasso/miezi/…` · `backup_rules.xml` =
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
$A shell appops set org.eu.pikasso.miezi SYSTEM_ALERT_WINDOW allow   # Overlay-Recht vorab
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
| 8 | 1:25–1:45 | Einstellungsseite: Figur wechseln (Katze, Pixel-Katze, Esel, Hase), Fellfarbe, Farb-Mischer; dann die Meldung aufziehen und „Stopp" | Direktweg spart Klicken: `adb shell am start -n org.eu.pikasso.miezi/.MainActivity --es page settings` (`docs/android-test.md:10`) |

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
  nicht; ein Backup gibt es gar nicht erst (siehe unten).
- **Werbung und Tracking** (separate Fragen im App-Inhalt): beides **Nein**. Ohne Netz
  ist Verfolgen technisch ausgeschlossen.

**Fehler-Ringpuffer bleibt lokal.** `MieziLog` hält die letzten 50 Meldungen im
Arbeitsspeicher (`MieziLog.kt:19` und `:21`, Absicht im Kommentar `MieziLog.kt:8-16`).
Einziger Ausgang ist der Knopf „Interne Meldungen kopieren" im Info-Dialog: Der Text
geht in die Zwischenablage, damit der Nutzer ihn selbst in eine Support-Mail fügt
(`MainActivity.kt:415-423`, `strings-de:52-53`). Von allein verlässt nichts das Gerät –
auch nicht der Puffer (`docs/android-test.md:128-129`).

**Kein Backup – die Frage ist vom Tisch.** `android:allowBackup="false"`
(`AndroidManifest.xml:26`), die Regel-Dateien `backup_rules.xml` und
`data_extraction_rules.xml` sind damit fort. Nichts in der App verlässt das Gerät: die
Einstellungen samt den Zählern der Statistik (`Prefs.kt:19-20`, `:58-77`) bleiben in den
privaten App-Daten, Android schreibt nichts ins Google-Konto des Nutzers und überträgt
beim Geräte-Wechsel nichts. Play definiert „Erfassung" als das Übertragen von Daten von
einem Gerät weg – genau das geschieht nicht, also ist das Formular ohne jede
Auslegungsfrage auszufüllen. Das Auto-Backup, das die Einstellungen bisher ins Konto
legte, war der einzige Punkt, bei dem die Antwort nicht eindeutig belegt war
(`docs/android-review.md:281`).

Preis der Entscheidung: Wer auf ein neues Handy wechselt, fängt bei Miezi wieder bei null
an – Figur, Fell und die Zähler des Laufwegs wandern nicht mit.

```
Erfasst die App Daten?     Nein
Teilt die App Daten?       Nein
Verschlüsselt sie Daten?   entfällt – es wird nichts übertragen
Standortdaten?             Nein
Löschen möglich?           in der App (Zähler) und per App-Daten
```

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

Deutsch (72 Zeichen):

```
Eine Pixelkatze läuft über dein Handy – streichelbar, offline, immer da.
```

Englisch (80 Zeichen, exakt am Limit):

```
A pixel cat that walks along the edge of your phone screen, and loves to be pet.
```

> Die erste Fassung endete auf „… ohne Netz, ohne Werbung." / „… No internet, no ads." –
> die Console meldete darauf **„Darf keine Keywords enthalten, die den Preis oder eine
> Promotion angeben"** (support.google.com/googleplay/android-developer/answer/9866151,
> Abschnitt Kurzbeschreibung). „Werbung", „gratis", „frei", „kein Abo" – alles verbrannt,
> auch verneint. Die Lange Beschreibung darf das weiterhin sagen (nur die kurze ist
> keyword-_empfindlich); dort steht Werbefreiheit weiter ausdrücklich drin.

### Langbeschreibung (max. 4000 Zeichen)

Deutsch (2185 Zeichen):

```
Miezi & Friends – eine Katze zieht auf dein Handy ein

Sie läuft unten am Bildschirmrand entlang, über der Navigationsleiste, oder oben unter der Statusbar. Sie setzt sich, schläft ein, putzt sich, gähnt, dreht sich um. Und wenn du sie anfasst, freut sie sich: ein Herz, ein kleiner Hüpfer.

Das ist alles. Miezi ist ein Desktop-Pet, das vom Rechner aufs Handy gewechselt hat – ein kleines Pixelhaustier, das über deinen Apps wohnt und nichts will außer ein bisschen Zuwendung.

Drei Figuren, viele Felle
Zur Wahl stehen die schwarze Katze, die grober gezeichnete Pixel-Katze, ein Esel und ein grauer Hase, der nicht läuft, sondern hoppelt. Jede Figur trägt jedes Fell: Original, Grau, Rot, Creme, Weiß, Blaugrau, Braun. Oder du mischst selbst eine Farbe – Farbton, Sättigung, Helligkeit – und siehst ihr beim Umfärben zu.

Was man mit ihr machen kann
• Tippen: sie freut sich, ein Herz erscheint.
• Zweimal tippen: sie springt weg und hoppelt über den Schirm.
• Halten: ihr Menü – Etage, Größe, Schlafen legen, Kurz verstecken.
• Ziehen: hochheben und woanders absetzen. Nahe der Oberkante zieht sie oben ein, nahe der Unterkante unten.
• Oben steht sie aufrecht – oder hängt wie eine Fledermaus kopfüber an der Bildkante.

Miezis Leben
Die App merkt sich, was sie getrieben hat: wie viele Meter sie spaziert ist, wie lange sie geschlafen hat, wie oft sie gestreichelt und verschoben wurde. Alles sichtbar, alles auf dem Gerät, alles auf Wunsch zurückgesetzt.

Was die App nicht tut
Sie hat keinen Internetzugriff und kann deshalb nichts nach außen senden: keine Werbung, kein Tracking, kein Konto, kein Analysedienst. Deine Einstellungen und Zähler liegen allein auf dem Gerät – die App ist ohne Sicherung gebaut, nichts landet in einem Konto. Die stille Meldung in der Leiste dient nur dem Dienst, der die Katze am Leben hält; mit „Stopp" ist sie weg. Braucht sie Ruhe, versteckt sie sich für 15 Minuten oder eine Stunde – und kommt von allein zurück.

Miezi & Friends ist quelloffen (MIT-Lizenz) und auf Windows, macOS und Linux zu Hause. Auf dem Handy läuft sie ab Android 9. Einmal gestartet bleibt sie da, wenn du es willst: Autostart nach Neustart ist ein Schalter, kein Zwang.
```

Englisch (2015 Zeichen):

```
Miezi & Friends – a cat is moving into your phone

She walks along the bottom edge of the screen, above the navigation bar, or along the top under the status bar. She sits down, falls asleep, grooms herself, yawns, turns around. And when you touch her, she is pleased: a heart, a little hop.

That is the whole idea. Miezi is a desktop pet that moved from the computer to the phone – a small pixel animal living on top of your apps, wanting nothing but a bit of attention.

Four characters, many coats
You can choose the black cat, the coarser-drawn Pixel Cat, a donkey or a grey hare that hops instead of walking. Every character wears every coat: original, grey, red, cream, white, blue-grey, brown. Or you mix your own colour – hue, saturation, brightness – and watch her change while you slide.

What you can do with her
• Tap: she is happy, a heart appears.
• Tap twice: she hops away and scuttles across the screen.
• Hold: her menu – floor, size, go to sleep, hide for a while.
• Drag: pick her up and put her down elsewhere. Near the top edge she moves upstairs, near the bottom she moves down.
• Upstairs she stands upright – or hangs upside down from the edge, like a bat.

Miezi's life
The app remembers what she has been up to: metres walked, hours slept, how often she was petted and picked up. All visible, all on the device, all resettable.

What the app does not do
It has no internet access and therefore cannot send anything out: no ads, no tracking, no account, no analytics. Your settings and counters stay on the device alone – the app is built without any backup, nothing lands in an account. The silent notification in the bar exists only to keep the cat alive; tap „Stop" and she is gone. If she needs quiet, she hides for 15 minutes or an hour – and comes back on her own.

Miezi & Friends is open source (MIT licence) and at home on Windows, macOS and Linux. On the phone it runs from Android 9 up. Once started she stays if you want that: autostart after reboot is a switch, not a demand.
```

Beide Texte nennen keine Zahlenkolonnen und keine SDK-Stufen – die Fakten stehen in
`build.gradle.kts:18-25` und gehören nicht in ein Ladenblatt.

---

## 6b. Überarbeitung der Store-Texte – ASO-Feinschliff (Stand 25.12.2026)

Die App ist live (0 Downloads, erste Tage). Anlass: Vergleich mit entfernten
Ähnlichen, die 500+ Downloads haben (ANeko: Shimeji Desktop Pets, Pixel Petverse,
Pawcket – alle mit Keyword-Titeln, Emoji-Struktur und „How it works"-Block).
Erkenntnis in zwei Sätzen: **Die Lange Beschreibung liest kein Mensch, aber Play
indexiert sie für die Suche – und der Titel ist das eigentliche Suchfeld.** Deshalb:
Struktur und Keywords von den Wettbewerbern übernehmen, ihre Sätze nicht; die
literale Stimme bleibt.

**Was sich gegenüber Teil 6 ändert (beide Sprachen gleichmäßig):**

1. **Keywords in die ersten ~150 Zeichen.** Der Erstabsatz trägt jetzt desktop pet,
   pixel cat, shimeji, overlay-Sinn („lives on top of your apps"), offline. Der
   poetische Einstieg („a cat is moving into your phone") bleibt, aber eine
   Absatzlänge tiefer.
2. **„Shimeji" ist neu im Text** – das Suchwort der Nische fehlte bisher völlig.
3. **„How it works" in drei Schritten** – der Abbruchmoment nach der Installation
   („wo ist die Katze?!") wird vorweggenommen; der Knopfname ist wörtlich
   `%1$s starten` → „Miezi starten" (`strings-de:26`).
4. **„Für wen sie ist"** – Nostalgie-Pet-Besitzer und Datenschutz-Müde; genau die
   Leute suchen diese Worte.
5. **„Was die App nicht tut" wandert nach vorn** – kein Wettbewerber kann eine
   fehlende `INTERNET`-Berechtigung im Manifest vorweisen; das ist die Überschrift,
   nicht der Nachsatz.
6. **GitHub-URL in den Text** (`github.com/pikasso-eu/miezi-desktop-pet`) – macht
   das „quelloffen" prüfbar und ist eigener Traffic-Kanal.

Längen: DE 3052, EN 2820 Zeichen (Limit 4000).

**Kurzbeschreibung.** Die live stehende EN-Fassung ist charmant, enthält aber kein
„desktop pet". Tausch-Vorschläge (Preis-Keywords bleiben draußen – „offline" ist
erlaubt, „free/no ads" nicht, Teil-6-Kasten). Mit „Shimeji" – der Gattungsbegriff
ist als Beschreiber frei und das Suchwort der Nische, ein Vorkommen pro Feld genügt:

```
Shimeji desktop pet – a pixel cat that walks along your phone screen.   (69)
A desktop pet pixel cat that walks along your phone screen – fully offline.   (75)
```

```
Shimeji-Desktop-Pet: Eine Pixelkatze läuft über dein Handy.   (59)
Desktop-Pet: Eine Pixelkatze läuft über dein Handy – offline, streichelbar.   (75)
```

**App-Titel (30 Zeichen).** Größter einzelner Hebel, bisher ungenutzt: „Miezi &
Friends" hat keinen Suchwert. **Entschieden (25.12.): `Miezi & Friends · Pixel Pet`**
(27 Zeichen) – der vollständige Name bleibt, „Pixel Pet" kommt als Suchwort daneben.
Auf „Shimeji" im Titel wird bewusst verzichtet; es bleibt bei der einen Nennung im
ersten Satz der Langbeschreibung. Verworfen als Alternativen waren:

```
Miezi – Shimeji Desktop Pet      (27 Zeichen) – verworfen
Miezi – Desktop Pet Cat          (23 Zeichen)
```

**Langbeschreibung Deutsch (3052 Zeichen):**

```
Miezi ist ein Desktop-Pet für dein Handy – eine Pixelkatze, die über deinen Apps wohnt, so wie die Shimeji-Tiere von 2005. Sie läuft am Bildschirmrand entlang, über der Navigationsleiste oder unter der Statusbar, und nichts an ihr braucht das Internet.

So funktioniert es
1. Miezi öffnen und „Miezi starten" tippen.
2. Miezi erlauben, über andere Apps zu zeichnen – ein Schalter, beim ersten Start erklärt.
3. Sie ist da: läuft am Rand über Startbildschirm, Chats und Browser.

Für wen sie ist
Leute, die Anfang der 2000er ein Desktop-Pet auf dem Familienrechner hatten. Leute, die ein kleines lebendiges Ding auf dem Bildschirm wollen, das nichts verlangt: kein Konto, keine Werbung, keine Daten. Und alle, die Pixelkunst mögen, die atmet, schläft und sich freut, wenn man sie anfasst.

Was die App nicht tut
Sie hat keine Internetberechtigung und kann deshalb nichts nach außen senden: keine Werbung, kein Tracking, kein Konto, kein Analysedienst. Deine Einstellungen und Zähler liegen allein auf dem Gerät – die App ist ohne Sicherung gebaut, nichts landet in einem Konto. Die stille Meldung in der Leiste dient nur dem Dienst, der die Katze am Leben hält; mit „Stopp" ist sie weg. Braucht sie Ruhe, versteckt sie sich für 15 Minuten oder eine Stunde – und kommt von allein zurück.

Eine Katze zieht auf dein Handy ein
Sie setzt sich, schläft ein, putzt sich, gähnt, dreht sich um. Und wenn du sie anfasst, freut sie sich: ein Herz, ein kleiner Hüpfer. Das ist die ganze Idee. Miezi ist ein Desktop-Pet, das vom Rechner aufs Handy gewechselt hat – ein kleines Pixelhaustier, das über deinen Apps wohnt und nichts will außer ein bisschen Zuwendung.

Vier Figuren, viele Felle
Zur Wahl stehen die schwarze Katze, die grober gezeichnete Pixel-Katze, ein Esel und ein grauer Hase, der nicht läuft, sondern hoppelt. Jede Figur trägt jedes Fell: Original, Grau, Rot, Creme, Weiß, Blaugrau, Braun. Oder du mischst selbst eine Farbe – Farbton, Sättigung, Helligkeit – und siehst ihr beim Umfärben zu.

Was man mit ihr machen kann
• Tippen: sie freut sich, ein Herz erscheint.
• Zweimal tippen: sie springt weg und hoppelt über den Schirm.
• Halten: ihr Menü – Etage, Größe, Schlafen legen, Kurz verstecken.
• Ziehen: hochheben und woanders absetzen. Nahe der Oberkante zieht sie oben ein, nahe der Unterkante unten.
• Oben steht sie aufrecht – oder hängt wie eine Fledermaus kopfüber an der Bildkante.

Miezis Leben
Die App merkt sich, was sie getrieben hat: wie viele Meter sie spaziert ist, wie lange sie geschlafen hat, wie oft sie gestreichelt und verschoben wurde. Alles sichtbar, alles auf dem Gerät, alles auf Wunsch zurückgesetzt.

Frei im wörtlichen Sinne
Miezi & Friends ist quelloffen (MIT-Lizenz), der volle Quelltext liegt öffentlich auf GitHub: github.com/pikasso-eu/miezi-desktop-pet. Jedes Versprechen auf dieser Seite lässt sich dort nachprüfen. Die App ist auf Windows, macOS und Linux zu Hause; auf dem Handy läuft sie ab Android 9. Einmal gestartet bleibt sie da, wenn du es willst: Autostart nach Neustart ist ein Schalter, kein Zwang.
```

**Langbeschreibung Englisch (2820 Zeichen):**

```
Miezi is a desktop pet for your phone – a pixel cat that lives on top of your apps, like the shimeji pets of 2005. She walks along the edge of your screen, above the navigation bar or under the status bar, and nothing about her needs the internet.

How it works
1. Open Miezi and tap „Start Miezi".
2. Allow Miezi to draw over other apps – one switch, explained on first start.
3. She is there: walking along the edge of every screen, across your home screen, chats and browser.

Who she is for
People who had a desktop pet on the family computer in the early 2000s. People who want a small living thing on their screen that asks for nothing: no account, no ads, no data. And anyone who likes pixel art that breathes, sleeps and is pleased when you touch it.

What the app does not do
It has no internet permission at all, so it cannot send anything out: no ads, no tracking, no account, no analytics. Your settings and counters stay on the device alone – the app is built without any backup, nothing lands in an account. The silent notification in the bar exists only to keep the cat alive; tap „Stop" and she is gone. If she needs quiet, she hides for 15 minutes or an hour – and comes back on her own.

A cat is moving into your phone
She sits down, falls asleep, grooms herself, yawns, turns around. And when you touch her, she is pleased: a heart, a little hop. That is the whole idea. Miezi is a desktop pet that moved from the computer to the phone – a small pixel animal living on top of your apps, wanting nothing but a bit of attention.

Four characters, many coats
You can choose the black cat, the coarser-drawn Pixel Cat, a donkey or a grey hare that hops instead of walking. Every character wears every coat: original, grey, red, cream, white, blue-grey, brown. Or you mix your own colour – hue, saturation, brightness – and watch her change while you slide.

What you can do with her
• Tap: she is happy, a heart appears.
• Tap twice: she hops away and scuttles across the screen.
• Hold: her menu – floor, size, go to sleep, hide for a while.
• Drag: pick her up and put her down elsewhere. Near the top edge she moves upstairs, near the bottom she moves down.
• Upstairs she stands upright – or hangs upside down from the edge, like a bat.

Miezi's life
The app remembers what she has been up to: metres walked, hours slept, how often she was petted and picked up. All visible, all on the device, all resettable.

Open source, free in the literal sense
Miezi & Friends is open source (MIT licence) – the full source is public on GitHub: github.com/pikasso-eu/miezi-desktop-pet. Every promise on this page can be checked there. The app is at home on Windows, macOS and Linux; on the phone it runs from Android 9 up. Once started she stays if you want that: autostart after reboot is a switch, not a demand.
```

**Zu den Screenshots.** Das neue Charakterbild liegt überarbeitet als
`art/store/screenshots/07-charaktere-pixelbadges.png` (1080×2400): die Clip-Art-
Plaketten sind durch flache Pixel-Plaketten im Miezi-Stil ersetzt (`tools/
make_pixel_badges.py`), das Google-Logo in der Suchleiste ist entfernt. Reihung in
der Console: erst `01-katze-homescreen` („so fühlt es sich an"), dann dieses
(„das sind die Charaktere"), dann die übrigen. Die weißen Sticker-Panels bleiben
bewusst stehen – erst nach dem Homescreen-Shot lesen sie sich als Besetzung, nicht
als Sticker-App.

**Was die Store-Seite nicht leistet.** 0→500 Downloads kommen aus dem Traffic,
nicht aus den Texten: r/shimeji, r/DesktopPets, Show HN, Itch-Community. Und das
Vorführ-Video (`art/store/miezi-demo.mp4`, 24.12.) als Store-Video hochladen –
bewegte Pixelkatzen verkaufen besser als jedes Standbild.

---

## 7. Versionshinweise (What's new) für 1.3.0

Das Feld in der Console fasst **500 Zeichen je Sprache** – beide Texte bleiben knapp
darunter (Zählung inklusive der Zeilenumbrüche).

Deutsch (494 Zeichen):

```
Erster Release: Miezi läuft auf dem Handy, als Overlay über deinen Apps.

• Vier Figuren – Katze, Pixel-Katze, Esel, Hase – in sieben Fellfarben plus eigener Farbe.
• Zwei Etagen: unten über der Navigationsleiste, oben unter der Statusbar, auch Fledermaus.
• Streicheln, zweimal tippen, hochheben, absetzen; halten öffnet ihr Menü.
• „Kurz verstecken" für 15 Minuten oder eine Stunde.
• Laufweg, Schlaf und Streicheleinheiten zählt sie lokal, zurücksetzbar.
• Ohne Internet, ohne Werbung, ohne Konto.
```

Englisch (493 Zeichen):

```
First release: Miezi now lives on your phone – as an overlay over your home screen and apps.

• Four characters – cat, Pixel Cat, donkey, hare – in seven coats plus your own colour.
• Two floors: bottom above the navigation bar, top under the status bar, also hanging like a bat.
• Stroke her, tap twice, pick her up and set her down; hold for her menu.
• „Hide for a while" – 15 minutes or an hour.
• She counts metres walked, sleep and pets – local, resettable.
• No internet, no ads, no account.
```

---

## 7b. Versionshinweise (What's new) für 1.3.1

Feld wieder 500 Zeichen je Sprache. Die App-Änderungen seit 1.3.0 sind klein und
zwei Stück: der nachgezeichnete Hase (Sprung, Gang, Sitzen, Zzz – auf dem Handy wie
auf dem Desktop sichtbar) und die Tipps zu Meldungen und Akku, die jetzt dorthin
springen, wo man Miezi tatsächlich an- und abschalten kann.

Deutsch (480 Zeichen):

```
Der Hase hat eine Frischzellenkur: Sprung, Gang, Sitzen und sein Schlaf-Zzz sind von Hand nachgezeichnet – er hoppelt jetzt flüssiger über den Bildschirm.

• Neue Sprungbilder: Absprung, Flug und Landung wirken leichter.
• Sitzen aufrechter, die Ohren größer; das Zzz schwebt sauber über seinem Kopf.
• Tipps zu Meldungen und Akku führen jetzt an die richtige Stelle in den Systemeinstellungen – vorher liefen sie ins Leere.
• Ohne Internet, ohne Werbung, ohne Konto – wie vorher.
```

Englisch (429 Zeichen):

```
The hare got a retouch: jump, gait, sitting and his sleep-Zzz are redrawn by hand – he hops across your screen more smoothly now.

• New jump frames: take-off, flight and landing look lighter.
• More upright sitting poses, bigger ears; his Zzz sleeps neatly above his head.
• Tips for notifications and battery now lead to the right system settings – before, they went nowhere.
• No internet, no ads, no account – same as before.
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

**Backups** – Die App nimmt an keiner Sicherung teil; sie ist mit
`android:allowBackup="false"` gebaut. Es wird nichts in ein Konto geschrieben, beim
Wechsel auf ein neues Handy wandert nichts mit, und es bleibt auch nichts auf einem
Server liegen. Die Einstellungen und die Zähler der Statistik leben allein in den
privaten App-Daten des Geräts und sind weg, wenn der Nutzer die App-Daten löscht.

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

**Backups** – The app takes part in no backup at all; it is built with
`android:allowBackup="false"`. Nothing is written into an account, nothing travels when
you move to a new phone, and nothing is left on a server. The settings and the statistics
counters live only in the device's private app data and are gone when you clear the app
data.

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
- **Testphase** – bei einem privaten Entwicklerkonto nach November 2023: 12 Tester über
  14 Tage vor dem Produktions-Release; das bestimmt den Termin
  (`docs/android-review.md:288`, `docs/android-test.md:135`).
- **Store-Material** – Icon 512×512 und Feature-Grafik 1024×500 (de und en) liegen als
  PNG in `art/store/`, erzeugt von `tools/make_store_graphics.py`. **Screenshots sind
  da** – sechs in `art/store/screenshots/`, alle 1080 × 2400 vom Emulator (Pixel 8,
  API 36): Katze auf dem Homescreen, Katzenmenü, Fledermaus-Modus, Einstellungen mit
  allen vier Figuren, Farb-Mischer, stille Meldung mit ihren Aktionen. Die Aufnahme
  geht auch ohne echtes Gerät: `adb exec-out screencap -p`; Katzenort holt man sich
  exakt aus `dumpsys window` (`frame=`), nicht aus dem Bildschirmgefühl – und die
  flatternden Pixel-Fledermäuse über dem Startbildschirm sind das eigene
  Schwarm-Live-Wallpaper, nicht Miezi.
