# Miezi für Android – Review vor dem ersten Play-Store-Release

Stand: 24.12.2026, Code-Stand `9bd051f` (`android/`, versionName 0.1.0).
Grundlage: Lektüre aller Kotlin-Quellen, Manifest, Gradle-Dateien, Ressourcen,
[android-app.md](android-app.md) und [android-port.md](android-port.md);
Unit-Tests `testDebugUnitTest`: 10/10 grün. Android-Lint ließ sich offline nicht
ausführen (Lint-Artefakt fehlt im Gradle-Cache) und sollte vor dem Release einmal
online laufen.

Aufbau: **A Programm**, **B User Experience**, je mit guten Dingen, schlechten
Dingen und Verbesserungen. **C** sortiert alles nach „vor dem Release / bald danach /
später".

> **Umgesetzt am 24.12.2026** (derselbe Tag, direkt nach diesem Review): alle
> **Code-Punkte aus C.1** – Zurück-Navigation (A.3-1), Akku-Berechtigung (A.3-10),
> Takt und Herzschlag (A.3-2, A.3-3), Benachrichtigung (A.3-7), Englisch als Standard
> (B.3-3) und das Release-Gerüst (A.3-8) – **und die C.2-Punkte** Gesten-Karte,
> „Kurz verstecken" + Vollbild-Rückzug + Rahmen am Körper, Kontrast und
> `contentDescription`, neutrale Pillen, Insets, Fehler-Ringpuffer, Figuren-Cache,
> Reset-Rückfrage und die Katze als Mischer-Vorschau. Lint läuft jetzt durch
> (`lintRelease` = *No issues found*).
> Zwei Abweichungen vom Review: der **Vollbild-Rückzug ist ein Schalter und
> standardmäßig aus** (randlos zeichnet heute fast jede App – die Katze darf nicht ohne
> ersichtlichen Grund verschwinden), und **Schlaf-Stunden zählen nur bei hellem
> Bildschirm**, weil mit dem Bildschirm auch der Takt ruht.
> Erster Lauf auf dem Emulator (API 36, Pixel 8): Katze läuft über den Startschirm, das
> neue Launcher-Icon sitzt in der App-Schublade, und die Statusleiste zeigt die neue
> Silhouette. Zwei Funde sind daraus geworden: die **Statusleisten-Icon-Stufe** (unter
> `IMPORTANCE_DEFAULT` zeichnet Android gar kein Icon – Kanal auf DEFAULT, dafür tonlos)
> und der **Kontrast der Systemleisten** (Uhr und Symbole standen weiss auf Papierton).
> Noch nachgetragen: **`allowBackup="false"`** (die Datensicherheits-Frage ist damit
> eindeutig zu beantworten, Preis: Einstellungen wandern nicht aufs neue Handy) und ein
> **neues Launcher-Icon** – das sitzende orange Kätzchen mit Herz auf Pastellmint,
> freigestellt und als Adaptive-Ebenen in fünf Dichten aus `art/archiv/cat_icon.jpeg`.
> Offensichtlich noch offen: alles, was nicht im Code liegt – C.1-3 (FGS-Begründung +
> Video), C.1-9 (Store-Material), C.1-10 (Console-Formulare), C.1-11 (Händleradresse),
> C.1-12 (12 Tester über 14 Tage). Prüfschritte auf echten Geräten:
> [android-test.md](android-test.md).

---

## A. Programm

### A.1 Gut

1. **Keine einzige Laufzeit-Abhängigkeit, keine `INTERNET`-Berechtigung.** Kleines
   APK, schneller Build, kaum Angriffsfläche, und das Datenschutz-Formular im Play
   Store („keine Daten erhoben, keine geteilt") lässt sich ehrlich ausfüllen.
2. **`Sprites.kt` ist frei von Android-Klassen** und wird gegen goldene PNGs vom
   Python-Desktop getestet (`SpritesGoldenTest`, 10 Fälle). Gleiches Aussehen auf
   allen Plattformen ist damit belegt, nicht nur behauptet.
3. **Die Regeln für Vordergrunddienste sind sauber umgesetzt:** `startForeground()`
   vor jeder Verzweigung (Android 16), `foregroundServiceType="specialUse"` mit
   `PROPERTY_SPECIAL_USE_FGS_SUBTYPE`, `PendingIntent`s mit `FLAG_IMMUTABLE`,
   Kanal mit `IMPORTANCE_LOW`.
4. **Die Etagen kommen aus echten Insets** (`currentWindowMetrics`, Statusbar,
   Navigationsleiste, IME), dazu Rückzug bei offener Tastatur und neue Berechnung
   bei Rotation. Das ist robuster als die übliche Schätzung über
   `navigation_bar_height`.
5. **Eine Quelle für Einstellungen:** Menü, Benachrichtigung und Einstellungsseite
   schreiben in `Prefs`, das Overlay holt sie per `applySettings()`. Es gibt keine
   doppelte Zustandshaltung.
6. **Die Touch-Logik ist durchdacht:** Drag-Slop statt „jede Bewegung", saubere
   Behandlung von `ACTION_CANCEL` (kein Hängenbleiben in der Drag-Animation),
   Abklingzeit nach dem Erschrecken, Etagenwechsel beim Ablegen.
7. **Randfälle sind erkannt und dokumentiert:** Herzschlag nach Reboot (negative
   Differenz), Dienst ohne Katze nach `START_STICKY`, Zähler-Reset gegen den
   5-s-Flush. `android-app.md` ist als Fehlerkatalog sehr wertvoll.
8. **Aktuelle Ziel-API** (`targetSdk 36`, `minSdk 28`) – erfüllt die Play-Vorgaben
   auch über 2026 hinaus.
9. **Bewusst schlanke Struktur:** 7 Dateien und rund 2 200 Zeilen. Wer neu
   dazukommt, versteht das Projekt an einem Nachmittag.

### A.2 Schlecht

1. **System-Zurück unter Android 16 schließt die App.** Bei `targetSdk 36` ruft
   Android 16 `onBackPressed()` nicht mehr auf (Predictive Back ist Pflicht).
   `MainActivity` steuert die Seitennavigation (Einstellungen → Start, Farbmischer
   → Einstellungen, Onboarding zurück) nur darüber. **Auf dem Emulator
   (Android 16) belegt:** Einstellungsseite öffnen, `KEYCODE_BACK` senden, und der
   Launcher erscheint. Die App-Instanz ist danach beendet. Die **Pfeile „←" in der
   App funktionieren** (auch auf dem Xiaomi), weil sie per `onClick` navigieren.
   Betroffen ist nur die System-Geste bzw. -Taste, und die benutzen die meisten
   Nutzer.
2. **Der Takt läuft dauerhaft mit 20 Hz,** auch wenn sich nichts ändert und auch bei
   ausgeschaltetem Bildschirm (solange die CPU wach ist). Jeder Tick ruft
   `setImageBitmap()` und `updateViewLayout()` auf, auch wenn Bild und Position
   gleich bleiben. Das kostet Akku, und Akku-Klagen sind bei Overlay-Apps der
   häufigste Grund für 1-Stern-Bewertungen.
3. **Herzschlag schreibt jede Sekunde auf die Platte.** `Prefs.setLastBeat()` wird
   jede Sekunde aufgerufen, und jedes `apply()` schreibt die ganze XML-Datei neu.
   Bei laufender Katze sind das rund 86 000 Schreibvorgänge pro Tag. Unnötig, denn
   Activity und Dienst laufen **im selben Prozess**: Ein statisches
   `MieziService.instance != null` ist die ehrliche Antwort, und nach einem
   Prozess-Kill ist es von selbst weg.
4. **Fehler werden still verschluckt** (`catch (_: Exception) {}` im Tick, beim
   Öffnen von URLs und Einstellungen). Läuft auf einem Gerät etwas schief, merkt es
   niemand, nicht einmal Logcat.
5. **Große Klassen und Zustände als Strings.** `MieziOverlay` (700 Zeilen) mischt
   Zustandsmaschine, Rendering, Touch und Menü; `MainActivity` (800 Zeilen) baut die
   ganze Oberfläche programmatisch. Zustände sind Strings (`"sit"`, `"walk"`,
   `"travel"`), Seiten sind magische Zahlen (`step = -1/-2/-3`). Ein Tippfehler
   kompiliert ohne Warnung.
6. **Die Einstellungsseite parst bei jedem Tippen die Sprite-JSONs neu.** `render()`
   baut alles neu auf und ruft `catHero()` viermal auf, je 97 KB JSON plus
   Umfärben. Auf schwachen Geräten ruckelt jeder Tipp auf einen Farbteller.
7. **Benachrichtigung ohne `contentIntent` und mit veraltetem Text.** Tippen auf die
   *Meldung in der Benachrichtigungsleiste* tut nichts, obwohl ihr Text „zum
   Streicheln antippen" verspricht. Gemeint ist im Text die Katze, gelesen wird er
   als Hinweis auf die Meldung. Das Streicheln der Katze selbst funktioniert
   (Hüpfer und Herzchen). Nach einem
   Figurenwechsel steht dort weiter der alte Tiername, weil die Meldung nur beim
   Start gebaut wird.
8. **Der Release-Build ist noch nicht vorbereitet:** keine `signingConfig`,
   `isMinifyEnabled = false`, kein `android:roundIcon` im Manifest (die Datei gibt
   es), keine 512-px-PNG für das Store-Icon, `allowBackup="true"` ohne
   `dataExtractionRules` (Backup nimmt `running`/`last_beat` mit aufs neue Gerät).
9. **Tests nur für Sprites.** Zustandsmaschine, Etagenlogik (`frameTop`,
   `effFloor`), Fluchtsprung-Richtung und Herzschlag-Prüfung sind ungetestet. Das
   ist genau der Teil, der bei Änderungen bricht.
10. **Play-Risiko durch `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`.** Google erlaubt
    diese Berechtigung nur für eng definierte Fälle (Messenger, Gerätesteuerung …).
    Ein Desktop-Pet gehört nicht dazu, und die Prüfung kann die App deshalb
    ablehnen.

### A.3 Verbesserungen

1. **Zurück-Navigation reparieren.** Schnell: `android:enableOnBackInvokedCallback="false"`
   an `<application>` (alte Semantik bleibt). Sauber: `onBackInvokedDispatcher.registerOnBackInvokedCallback(...)`
   (API 33+) mit Rückfall auf `onBackPressed` für API 28–32.
2. **Takt sparsamer machen:** Ticker bei `SCREEN_OFF` anhalten und bei `SCREEN_ON`
   wieder starten; `setImageBitmap` nur bei geändertem Bild-Schlüssel,
   `updateViewLayout` nur bei geänderter Position. Wenn sie sitzt oder schläft,
   reichen 5 Hz.
3. **Herzschlag streichen** und durch einen statischen Zustand im Dienst ersetzen
   (`companion object { @Volatile var alive = false }`, gesetzt in `show()`/`hide()`).
   `running` in den Prefs wird dann überflüssig.
4. **Statt Fehler zu verschlucken:** `Log.w("Miezi", …, e)` und einen kleinen
   Ringpuffer der letzten 50 Fehler (in `android-app.md` schon geplant), der im
   Info-Dialog per „Fehlerbericht kopieren" in die Support-Mail geht.
   Absturz- und ANR-Zahlen liefert die Play Console ohnehin.
5. **Zustände typisieren:** `enum class State { SIT, WALK, SLEEP, TRAVEL, DRAG }`,
   `enum class Page { ONBOARDING_0..2, HOME, SETTINGS, PICKER }`. Das Menü und den
   Touch-Handler aus `MieziOverlay` in eigene Dateien ziehen. Das ist mechanische
   Arbeit mit wenig Risiko.
6. **Geparste Figuren cachen:** ein kleines `object CharacterCache` mit
   `(charId) -> (CharacterDef, looks)` und `(charId, color, sprite, scale) -> Bitmap`.
   Overlay und Activity nutzen es gemeinsam.
7. **Benachrichtigung:** `setContentIntent(` Activity öffnen `)` und nach
   `applySettings()` mit `notify(NOTIFICATION_ID, buildNotification())` neu bauen.
   Den Text ehrlich formulieren („Tippen für Einstellungen").
8. **Release-Gerüst anlegen:** Upload-Key und `signingConfig` aus
   `keystore.properties` (nicht einchecken), `bundleRelease` (AAB), R8 einschalten
   (der Code nutzt keine Reflexion), `roundIcon` ergänzen,
   `data_extraction_rules.xml` nur mit den Einstellungen.
9. **Unit-Tests für die Logik:** Die Zustandsmaschine aus `MieziOverlay` in eine
   reine Kotlin-Klasse `PetEngine` (ohne View) ziehen, wie es `android-port.md`
   vorsieht. Dann lassen sich Etagen, Reise und Sprung wie die Sprites als
   JVM-Tests prüfen.
10. **Akku-Berechtigung entfernen.** Statt des Direktdialogs
    `Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS` öffnen (braucht keine
    Berechtigung) und einen Satz dazuschreiben, was dort zu tun ist. Auf dem
    Xiaomi öffnen Akku- und Benachrichtigungs-Zeile heute schon nur den
    HyperOS-eigenen Dialog. Auf Xiaomi/HyperOS entscheiden ohnehin eher
    „Autostart" und „Akku-Sparmodus: Keine Einschränkungen" in den App-Infos, ob
    die Katze überlebt. Ein Sprung nach `ACTION_APPLICATION_DETAILS_SETTINGS` mit
    einem kurzen Hinweistext hilft dort mehr als der Standard-Dialog.

---

## B. User Experience

### B.1 Gut

1. **Charme ab der ersten Sekunde:** Das Onboarding zeigt die echte Figur aus den
   Sprite-Daten (kein Mockup), in der gewählten Fellfarbe. Die warme Creme-Bernstein-
   Palette ist in App, Menü und Icon durchgezogen.
2. **Kurzes Onboarding (3 Schritte),** das erklärt, *warum* die Overlay-Berechtigung
   nötig ist. Akku und Benachrichtigungen sind bewusst optional und erschlagen den
   Neuling nicht.
3. **Viele Interaktionen:** Streicheln (Herz und Hüpfer), Erschrecken beim schnellen
   Wischen, Fluchtsprung mit Richtungskette, Hochheben mit Etagenwechsel,
   Long-Press-Menü. Das fühlt sich lebendig an.
4. **Die Katze weicht der Tastatur aus.** Damit ist das größte Ärgernis
   vergleichbarer Apps (ANeko) gelöst.
5. **Einstellungen wirken sofort** auf die laufende Katze, ohne Neustart und ohne
   Speichern-Knopf.
6. **Viel Gestaltungsspielraum:** drei Figuren, sieben Fellfarben plus freier
   HSV-Ton, drei Größen, zwei Etagen, Fledermaus-Modus.
7. **Statistik mit Geburtstag** („Miezis Leben seit …") gibt einen Grund
   wiederzukommen, ohne aufdringlich zu sein.
8. **Datenschutz offen erklärt:** Der Dialog „Rechtliches" sagt klar „kein Internet,
   kein Tracking". Das schafft Vertrauen bei einer App mit Overlay-Recht.
9. **Schnellaktionen in der Benachrichtigung** (Schlafen, Etage, Stopp), ohne die App
   zu öffnen.
10. **Zweisprachig (de/en)** mit sauber parametrisierten Tiernamen.

### B.2 Schlecht

1. **Die Gesten sind unsichtbar.** Doppeltippen (Fluchtsprung), Long-Press (Menü),
   Hochheben und schnelles Wischen erklärt nirgends jemand. Die meisten Nutzer
   finden höchstens das Streicheln.
2. **Die Katze kann Bedienelemente anderer Apps verdecken** (Tab-Leisten,
   Senden-Knöpfe, Player-Steuerung). Das ist **abgemildert**: Meist läuft sie
   weiter, und zweimal Antippen lässt sie wegspringen (auf dem Xiaomi bestätigt).
   Drei Reste bleiben. (a) Der erste Tipp gilt als Streicheln, sie setzt sich dann
   2–4 s *genau dort* hin. Wer das Wegspringen nicht kennt, erlebt also zuerst das
   Gegenteil. (b) Der **ganze rechteckige Rahmen** schluckt Taps, auch die
   durchsichtige Fläche über dem Kopf, die für Zzz und Herz reserviert ist. Bei
   „groß" ist das eine unsichtbare tote Zone. (c) Bei Vollbild-Videos und Spielen
   läuft sie einfach mit.
3. **Wer weder Deutsch noch Englisch eingestellt hat, sieht Deutsch.** `values/` ist
   Deutsch, also bekommen französische, spanische oder polnische Telefone die
   deutsche App. Für einen weltweiten Store ist Englisch der richtige Rückfall.
4. **Uneinheitliche Schreibweisen im Deutschen:** „Größe" (Einstellungen) neben
   „Grösse" (Menü), „gross", „Weiss". Das Schweizer ß-los ist gewollt, wirkt in
   einer deutschen Store-App aber wie ein Tippfehler.
5. **Barrierefreiheit fehlt weitgehend:** Weißer Text auf Bernstein (`#C9913F`) hat
   nur etwa **2,8:1** Kontrast (WCAG verlangt 4,5:1). Keine `contentDescription`,
   der Pfeil „←" ist ein Text-Zeichen, gewählte Chips werden TalkBack nicht als
   ausgewählt gemeldet. Einen Dunkelmodus gibt es nicht.
6. **Rote „✗ Noch nicht"-Pillen bei optionalen Punkten.** Akku-Optimierung und
   Benachrichtigungen sind optional, sehen aber wie Fehler aus. Das erzeugt das
   Gefühl, etwas sei kaputt.
7. **Ungewohnte Navigation:** Der Pfeil „←" links oben auf der *Startseite* schickt
   die App in den Hintergrund. Pfeile bedeuten auf Android „eine Ebene zurück",
   hier gibt es aber keine. Dazu kommt das Zurück-Problem aus A.2-1.
8. **Ränder nicht behandelt:** Ab Android 15 zeichnet jede App bis unter Status- und
   Navigationsleiste. Die Seiten arbeiten mit festen 40/32-dp-Abständen statt
   Insets. Bei 3-Tasten-Navigation oder großer Schrift kann unten Inhalt unter der
   Leiste liegen.
9. **Benachrichtigung verspricht etwas, das nicht passiert** („zum Streicheln
   antippen"), siehe A.2-7.
10. **Kleinigkeiten im Ablauf:** „Zähler zurücksetzen" löscht ohne Rückfrage. Der
    Farbmischer zeigt einen Kreis statt der umgefärbten Katze. Der Willkommenstext
    endet mit „Eine Berechtigung ist nötig – wieso?", ohne dort die Antwort zu
    geben.

### B.3 Verbesserungen

1. **Gesten-Karte nach dem ersten Start:** Ein vierter Onboarding-Schritt oder ein
   einmaliger Tipp-Dialog beim ersten Long-Press: „Tippen = streicheln · zweimal
   tippen = sie springt weg · halten = Menü · ziehen = tragen". Dasselbe als
   „Gesten"-Abschnitt in den Einstellungen.
2. **Wegspringen schon beim ersten Tipp auf Bedienelemente erlauben?** Eine
   Möglichkeit: Steht sie unten über dem Bereich, in dem Apps ihre Knöpfe haben,
   springt sie beim ersten Tipp ein Stück zur Seite und streichelt sich nicht
   fest. Mindestens aber gehört „zweimal tippen = wegspringen" in die
   Gesten-Karte (B.3-1).
   **„Kurz verstecken" (15 min / 1 h)** als Aktion in Benachrichtigung und
   Katzenmenü. Dazu den Overlay-Rahmen auf den Körper zuschneiden (fx-Zone nur
   während Zzz/Herz einblenden). Eine einfache Vollbild-Erkennung (Statusbar-Inset
   = 0 → ausblenden) deckt Videos und Spiele ab, ohne die geplante App-Blacklist
   vorzuziehen.
3. **Englisch als Standard:** `values/strings.xml` ← Englisch,
   `values-de/strings.xml` ← Deutsch. Optional `values-de-rCH` für die Schweizer
   Schreibweise, dann darf „Grösse" bleiben, wo es hingehört.
4. **Schreibweise vereinheitlichen** (Größe, groß, Weiß) und die englischen Texte
   einmal gegenlesen lassen (laut `android-app.md` noch Erstübersetzung).
5. **Barrierefreiheit:** Akzent für Buttons auf etwa `#8F6420` abdunkeln (≥ 4,5:1)
   oder dunkle Schrift auf Bernstein verwenden. `contentDescription` für Pfeile,
   Figurenkarten und Farbteller setzen, Chips mit `isSelected = true`. Den
   Dunkelmodus der App-Seiten kann man später nachreichen.
6. **Optionale Punkte neutral darstellen:** grau „Aus" statt rot „✗ Noch nicht".
   Rot nur für die Overlay-Berechtigung, ohne die nichts geht.
7. **Startseite:** Den Pfeil links oben weglassen (Home/Zurück erledigen das) oder
   durch einen klaren Knopf ersetzen („Fertig – Miezi bleibt auf dem Schirm").
8. **Insets beachten:** `setOnApplyWindowInsetsListener` auf den `ScrollView`, Padding
   = `systemBars()`-Insets + Design-Abstand. Mit 3-Tasten-Navigation und
   Schriftgröße 200 % im Emulator gegentesten.
9. **Benachrichtigung:** Tippen öffnet die App, Text passend dazu, Tiername
   aktualisiert sich (siehe A.3-7).
10. **Feinschliff:** Bestätigungsdialog vor dem Zähler-Reset; im Farbmischer die
    Katze selbst als Vorschau (`catHero` mit `color`); den Willkommenstext so
    formulieren, dass er auf den nächsten Schritt verweist („Im nächsten Schritt
    erklären wir, wofür Miezi eine Berechtigung braucht.").

---

## C. Fahrplan zum Play Store

### C.1 Vor dem ersten Release (Blocker oder hohes Risiko)

| # | Punkt | Warum |
|---|-------|-------|
| 1 | Zurück-Navigation unter Android 16 (A.3-1) | Funktionsfehler auf aktuellen Geräten |
| 2 | `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` entfernen (A.3-10) | Ablehnungsrisiko in der Play-Prüfung |
| 3 | **FGS-Erklärung „specialUse"** in der Play Console vorbereiten: kurze Begründung („Desktop-Pet läuft als Overlay; der Dienst hält das sichtbare Tier am Leben, der Nutzer startet und stoppt ihn ausdrücklich") und **Video** der Funktion | Pflichtangabe; ohne sie keine Freigabe |
| 4 | Englisch als Standardsprache (B.3-3) | Alle anderen Locales sehen sonst Deutsch |
| 5 | Takt und Herzschlag sparsamer (A.3-2, A.3-3) | Akku-Bewertungen, Play-Vitals („excessive wakeups") |
| 6 | Benachrichtigung: `contentIntent` und richtiger Text (A.3-7) | Sichtbares Versprechen, das nicht eingelöst wird |
| 7 | Release-Gerüst: Upload-Key, Play App Signing, AAB, R8, `roundIcon`, versionName `1.0.0` (A.3-8) | Technische Voraussetzung |
| 8 | Lint einmal online laufen lassen (`./gradlew lintRelease`) | Findet Manifest- und Ressourcenfehler, die hier offline nicht prüfbar waren |
| 9 | Store-Material: Icon 512×512 PNG, Feature-Grafik 1024×500, 4–8 Screenshots (Katze auf Homescreen, Einstellungen, Fledermaus-Modus, Menü), Kurz- und Langbeschreibung de/en | Pflicht im Store-Eintrag |
| 10 | Play-Console-Formulare: Datensicherheit („keine Daten"), Inhaltsbewertung (IARC), Zielgruppe (**nicht** „für Kinder" ankreuzen, sonst gelten die Families-Regeln), Datenschutz-URL, die ausdrücklich die Android-App nennt | Pflicht |
| 11 | **Händlerstatus/Adresse** (EU-DSA): Wer als „Händler" auftritt, dessen Adresse wird öffentlich angezeigt. Vorher klären, welche Adresse und welches Konto | Rechtliche Folge, schwer rückgängig zu machen |
| 12 | **Testpflicht bei neuen privaten Entwicklerkonten:** Konten, die nach November 2023 angelegt wurden, brauchen vor dem Produktions-Release einen geschlossenen Test mit mindestens 12 Testern über 14 Tage | Bestimmt den frühesten Release-Termin, also jetzt Tester sammeln |

### C.2 Bald danach (1.1)

- Gesten-Karte (B.3-1) und „Kurz verstecken" plus Vollbild-Erkennung (B.3-2)
- Kontrast und `contentDescription` (B.3-5), neutrale Pillen (B.3-6), Insets (B.3-8)
- Fehler-Ringpuffer mit „Fehlerbericht kopieren" (A.3-4)
- Figuren-Cache für flüssige Einstellungen (A.3-6)
- Bestätigung beim Zähler-Reset, Katze als Vorschau im Farbmischer (B.3-10)

### C.3 Später

- `PetEngine` herausziehen und Logik-Tests schreiben (A.3-5, A.3-9)
- App-Blacklist (bereits geplant), Tier-Persönlichkeiten, Dunkelmodus
- Weitere Sprachen (dann zahlt sich Englisch als Standard aus)

---

## Kurzfazit

Technisch ist Miezi für Android in besserem Zustand als viele Erstveröffentlichungen:
keine Abhängigkeiten, keine Netzwerkberechtigung, saubere Vordergrunddienst-Logik,
getestete Sprite-Parität und eine sehr gute Doku. Vor dem Store fehlen vor allem
**drei Code-Punkte** (Zurück-Navigation unter Android 16, Akku-Berechtigung,
sparsamerer Takt), **eine Sprachentscheidung** (Englisch als Standard) und der
**Formular- und Material-Teil der Play Console**. Den größten Zeitbedarf hat
wahrscheinlich die 14-tägige Testphase bei einem neuen Entwicklerkonto, darum lohnt
es sich, die Tester schon jetzt zu sammeln.
