# Miezi für Android – MVP-Plan und Overlay-Architektur

Stand: Dezember 2026. M0 ist erledigt (Export-Skript unten), der Rest ist Plan.
Referenzimplementation für das Verhalten ist `linux/miezi_linux.py` (934 Zeilen,
vollständig gelesen); die Zustandsmaschine ist auf allen Plattformen gleich.

> Die Funktionen der fertigen App und die gesammelten Widrigkeiten stehen in
> [android-app.md](android-app.md).

> **Python-Version:** `tools/export_sprites_android.py` importiert `characters`,
> und das importiert tkinter. Das Homebrew-System-Python 3.15 hat kein `_tkinter`
> („Unsupported platform") – den Export deshalb mit dem Projektvenv laufen:
> `.venv/bin/python tools/export_sprites_android.py` (Python 3.13).

## 1. Was auf Android anders ist – und was gleich bleibt

Miezi ist auf dem Desktop ein Tk-Fenster ohne Titelleiste, das auf der Oberkante
eines fremden Fensters läuft. Auf Android gibt es weder fremde Fenstergeometrien
noch einen Mauszeiger – aber beides brauchen wir in der MVP-Version gar nicht:

| Desktop-Miezi | Miezi-Android MVP |
|---|---|
| Lauffläche = Browser-Oberkante / Taskleiste | Laufflächen = Statusbar-Unterkante (oben) und Navigationsleisten-Oberkante (unten), aus `WindowInsets`, ohne Sonderrechte |
| Maus-Jagd (`common/hunt.py`, Zeiger beobachten/jagen/ausweichen) | entfällt in v1 – es gibt keinen globalen Zeiger. Streicheln = Tap, Hochheben = Drag, Ausweichen = Wischer über die Katze |
| Rechtsklick-Menü | Long-Press-Menü (gleiche Punkte, ohne „Monitor“) |
| Vollbild → verstecken (`surface()` liefert `None`) | Tastatur offen + Etage unten → an die obere Etage reisen (Kapitel 5); Apps mit Ausblend-Liste (Kapitel 6) |
| `settings.json` | `SharedPreferences`/DataStore, gleiche Schlüssel plus `floor` statt `mode`/`monitor` |

**Unverändert übernommen** werden der ganze Charakter – Sprite-Sätze
`common/sprites/*.py`, Umfärben (`recolor`), die
Zustandsmaschine mit ihren Zufallsdauern, das Einlagen-System (Putzen, Strecken,
Gähnen, Umdrehen), Reise-Bogen, Freudenhüpfer, Herz und Zzz.

## 2. Verhalten: die Tick-Schleife wandert 1:1 mit

Der Kern von `Pet._tick()` ist reine Arithmetik auf `(x, y, relx, facing_left,
state, t)` und lässt sich Wort für Wort nach Kotlin übersetzen. Die Konstanten
stehen fest und ändern sich nicht:

- **Tickrate:** 50 ms (20 Bilder/s), `root.after` → `Handler.postDelayed`/`postOnAnimation`-Schleife; Fehler
  sterben nie (Miezis `try/except` + `log_error`-Dedupe „ein Fehler höchstens
  einmal pro Minute“ wandert als Muster mit).
  *(Seit 24.12. Ruhe-Modus: im Sitzen und Schlafen postet der Handler alle 100 ms,
  zählt `t` aber weiter in 50-ms-Einheiten weiter – alle oben genannten Tick-Zahlen
  (Blinken 70, Sit 80, Atmung 24, Herz 40) bleiben damit echtes Wandtempo, nur die
  Bilder werden dünner gesampelt. Laufen, Reisen, Hüpfen, Tragen bleiben bei vollen
  20 Hz. Bildschirm aus → Takt steht ganz.)*

- **Zustände:** `travel`, `drag`, `sit`, `walk`, `sleep` – plus die Querschnitte
  `hop_t` (Freudenhüpfer, 10 Ticks Sinus), `extra` (Einlage als Tick-Liste),
  `fx` (Herz 40 Ticks), Blinken alle 70 Ticks 3 Ticks lang, Sit-Variante alle
  80 Ticks, Schlaf-Atmung alle 24 Ticks, Zzz-Phase alle 12.
- **Übergänge** (`next_behavior`): walk→sleep 8 % / sit 35 % / umdrehen weiter;
  sit→sleep 12 % / walk 40–200 Ticks; sleep→sit 40–80. Die „sleepy“-Wahrscheinlichkeiten
  (35 % / 30 % Schlaf) bekommen wir auf Android geschenkt: Die Katze ist fast
  immer auf dem sichtbaren „Fallback-Monitor“ Handydisplay → von Anfang an sleepy.
- **Tempo:** Desktop-Einheit `unit = w / 40` px pro Tick fühlt sich auf dem
  Handy zu schnell an (Mittel-Katze = 90 dp breit → 45 dp/s ≈ 11 % Bildschirm-
  breite pro Sekunde; der Desktop rennt ~2–3 %). Android bewegt deshalb nur
  jeden 2. Tick: `unit = w / 40`, Schritt alle 2 Ticks → ~22 dp/s, wieder gemütlich.
  Die Laufbild-Folge läuft unbeeindruckt mit `walk_ticks` weiter (schwarz: 3).
- **Größen:** `CHARACTER["sizes"]` liefert `(look, zoom)`. Auf dem Handy sind
  die Desktop-Zooms zu klein (schwarz std = 62 px). Android-Mapping:
  `klein = std×3` (≈ 68 dp breit), `mittel = std×4` (≈ 90 dp), `gross = std×5`
  (≈ 113 dp) – bei ~2.75 Dichte; `orange`/`esel` analog eine Stufe höher wie
  auf dem Desktop.
- **Reise (`travel`):** Smoothstep + Sinusbogen (`travel_arc = min(30·unit,
  dist·0.35)`), `travel_steps` 6–36 – bleibt exakt so. Auch der Reset
  „abgesetzt → zurück auf ihren Platz“ (`surf_key`-Wechsel → `start_travel`).

## 3. Sprite-Pipeline: Python-Daten → Kotlin-Renderer

Die Sprites liegen bereits plattformneutral als Zeilen-Glyphen + Palette vor
(`SETS[...]["SPRITES"]`, `PALETTE`, `HEAD`, `FX_COL`). Android braucht daraus
Bitmaps, und zwar **zur Laufzeit** – denn „Eigene Farbe …“ soll weiterhin ohne
PNG-Vorrat umfärben.

1. **Export (Build-Zeit, Python):** `tools/export_sprites_android.py` schreibt
   jedes Sprite-Modul als JSON nach `android/app/src/main/assets/sprites/`
   (pro Figur eine Datei, dazu `manifest.json` mit Schluesselfarbe,
   Fellfarben-Menue, Reihenfolge). `--check` prueft ohne zu schreiben: Namen
   aus `CHARACTER` existieren, Zeilen passen in `W × (BODY_H+FX_H)`, alle
   Glyphen (auch Herz/Zzz) liegen in der Palette, `HEAD`/`FX_COL`-Anker im
   Bild; geschrieben wird erst nach Roundtrip-Kontrolle. Reine Datenarbeit,
   laeuft in der Sandbox (kein Tk-Fenster). ~420 KiB fuer alle vier Figuren.
2. **Renderer (Kotlin, erledigt):** `Sprites.kt` – Port von `compose()` (Zeilen
   polstern, spiegeln, Herz/Zzz stempeln – `FX_COL`/`HEAD`-Anker inklusive) und
   `recolor()` (HSV-Drehung der Fell-Töne, `colorsys`-Formel wortgetreu, Rim-
   Kontur und Pupillen-Pflege mit `§`). Bewusst **ohne Android-Klassen** (nur
   `org.json` zum Parsen), damit die Parität als reine JVM-Unit-Test läuft;
   `gridToArgb()` liefert ARGB-Felder, `Bitmap.createBitmap + setPixels` ist
   danach eine Zeile. Parity-Regeln, die der Test erzwungen hat: Python-`round()`
   ist Bankerunden (→ `Math.rint`); Herz/Zzz werden **nicht** gespiegelt (nur
   ihre Position); `javax.imageio` existiert nicht in android.jar, der Test
   liest die Golden-PNGs mit eigenem Mini-Decoder (`Png.kt`).
3. **Frame-Cache:** wie `Pet.frames` ein `MutableMap<(name, facing, fx, phase), Bitmap>`,
   gebaut on demand; der ganze schwarze Satz + Herz/Zzz sind < 1 MB RAM.
4. **Parity-Test:** `miezi_linux.py --preview posen.png` rendert bereits einen
   Posensheet. Ein Kotlin-Golden-Test rendert dieselben Posen und vergleicht
   Pixel gegen den Python-Sheet – damit ist der Port nachweislich identisch.

## 4. Overlay-Architektur

```
┌─────────────────────────────┐
│▓▓▓ Etage OBEN: Füße auf statusBars.bottom▓▓▓   ← Körper HÄNGT UNTER der Linie
│      (Katze läuft „auf“ der Statusbar, Kopf im App-Bereich)
│                             │
│        App-Inhalte          │
│                             │
│      (Katze steht ÜBER der  │
│       Navigationsleiste)    │
│▓▓▓ Etage UNTEN: Füße auf systemBars.bottom ▓▓▓
└─────────────────────────────┘
```

- **Service:** `MieziService : Service` als Foreground-Service
  (`foregroundServiceType="specialUse"`, Untertyp Desktop-Pet), `START_STICKY`,
  persistente Stille-Notification („Miezi läuft“ + Aktion „Schlafen legen“).
  `BootReceiver` startet bei Autostart-Eintrag neu. Screen-Off-Broadcast →
  Tick-Pause, Unlock → weiter (Akku).
- **Layer:** ein einziges Overlay-View (`TYPE_APPLICATION_OVERLAY`,
  `FLAG_NOT_FOCUSABLE | FLAG_NOT_TOUCH_MODAL`), Layout-Parameter = Sprite-Rahmen
  (inkl. FX-Marge oben), Bewegung pro Tick per `updateViewLayout(x, y)`.
  Vorteil: berührbar ist automatisch exakt das Katzrechteck, alles andere geht
  durch – Miezis X11-Input-Maske als Nebenprodukt der Fenstergröße.
  (Später optional: randloses Vollscreen-View + `onComputeInternalInsets`-
  Touchable-Region auf die Silhouette, dann berührt man auch die Zzz-Fahne nicht.)
- **Input:** `onTouchEvent`: Down→Release < 25 dp Weg = streicheln (Herz + hop,
  wie `on_release`); darüber = drag; Release → `start_travel` zurück auf die
  Etage. Long-Press (500 ms) → Menü. Ein Wischer schnell über die Katze
  (Bewegung > `FAST`-Analog inside ihrem Rechteck) → erschrockener Hüpfer
  (der `hunt.py`-Ausweich-Reflex, nur mit Touch-Quelle).
- **Etage = Lauffläche:** `surface()` wird zu `floorFor(mode)`:
  `oben` → beide Modi ankern an der **echten Bildschirmsoberkante y=0**
  (Statusbar-Inframes spielen keine Rolle – das Overlay zeichnet ohnehin
  darüber); `unten` → `floor = H - navBars.top`, Körper über der Linie.
  `surf_key` = Etage + Stil; Etagenwechsel = `start_travel` = Katze hüpft
  mit Bogen hinüber. **Zwei Modi für die obere Etage** (`topStyle`, im
  Long-Press-Menü umschaltbar):
  - `upright` (Standard, Nutzer-Wunsch „Kante küssen“): Katze steht aufrecht
    mit dem Kopf ganz oben am Bildschirmrand (y=0), Füße 71 px unter der
    Statusbar. Braucht `FLAG_LAYOUT_IN_SCREEN|FLAG_LAYOUT_NO_LIMITS`, damit
    das Fenster bis −fxH*scale negatives y reichen darf. Kompromiss: Herz/Zzz
    (FX-Zone über dem Kopf) liegen oben außerhalb des Bildschirms.
  - `hang` („Fledermaus“): Körper hängt kopfüber an der Bildschirmsoberkante
    (Bitmap zeilengespiegelt, Fusslinie = Frame-Zeile 0 bei y=0), Herz/Zzz
    bleiben sichtbar, Körper zeigt zur Mitte.
  **Zwei Regeln vom Nutzer festgelegt (2026-12-16):**
  - **Sprung-Richtung:** Der Hüpffer geht immer von den Füßen Richtung Kopf –
    unten und im Fledermaus-Modell zur Bildschirmmitte, in der aufrechten
    oberen Etage aus dem Bildschirm raus (Kopf voraus über die Kante).
  - **Drop-Etage:** Per Drag&Drop nah am Rand abgelegt (Mittelpunkt < 25 %
    bzw. > 75 % Bildschirmhöhe) wechselt die Etage automatisch; mittig
    abgelegt kehrt sie auf ihre aktuelle Etage zurück.
  - **Verscheuchen:** erster kurzer Tipp = Herz + Hüpfer. Zweiter kurzer
    Tipp 0,3–2 s danach (kein Doppelklick) = sie springt 12–19 Einheiten
    von der Hand weg zur Seite; sooft nachgetippt, sooft gehüpft. So kann
    man sie wegklicken, ohne den Balanceakt zwischen Drag-Schwelle und
    Long-Press-Menü. „Beenden“ darum nur noch in App und Notification.
- **Insets:** NICHT per `setOnApplyWindowInsetsListener` am Overlay-View –
  auf dem Geraet bewiesen liefert das Overlay-Fenster nur null-Insets (es
  schwebt ueber den Balken). Quelle ist `windowManager.currentWindowMetrics
  .windowInsets`: `systemBars()` fuer Status-/Navigationsleiste, `ime()` fuer
  die Tastatur, gepollt alle 40 Ticks (wie der Monitor-Poll `t % 40` auf dem
  Desktop). Rotation/Geteilter-Bildschirm -> Groessenänderung im Poll ->
  `start_travel`, `relx` wird eingeklemmt (`min(max(relx,0),max_rel)`).

## 5. Tastatur-Logik (das ANeko-Problem)

Die IME liegt in der Fensterhierarchie **über** normalen Overlays – unten würde
die Katze hinter Gboard verschwinden. Deshalb:

1. **Erkennen:** `currentWindowMetrics.windowInsets.getInsets(Type.ime()).bottom
   > 300`, gepollt alle 40 Ticks im Tick-Loop. Der urspruengliche Plan
   (Insets-Listener/Helper-View) funktioniert nicht: Overlays bekommen keine
   IME-Insets dispatcht. Keine Zusatzberechtigung, auf dem Geraet bewiesen
   (ime springt von 0 auf 1006 px, `kb=true`).
2. **Reagieren:** Tastatur geht auf **und** Etage == unten → `start_travel`
   auf die obere Etage; dort sitzt sie und „schaut zu“ (sit1/sit2-Blick
   wechselt ohnehin alle 80 Ticks). Tastatur zu → zurück. Ist „Schlafen“ aktiv
   oder Reise gerade unmöglich, bleibt sie liegen und wird vom System
   überdeckt – unsichtbar hinter der Tastatur ist harmlos, solange sie nicht
   *dort* herumläuft.
3. **Prävention:** Im Long-Press-Menü ist „Etage unten“ bei aktiver Tastatur
   trotzdem wählbar (Miezi verbietet nichts, sie verhält sich nur), aber die
   Standardeinstellung neuer Nutzer ist „oben“, bis die Etage explizit
   umgestellt wird.

## 6. App-Blacklist (Ausblenden nach App)

Wunsch aus der Praxis (2026-12-16): **In den Einstellungen sollen Apps
auswählbar sein, bei denen Miezi ausgeblendet wird** – der Android-Nachfolger
der Desktop-Regel „Vollbild → verstecken“ (`surface()` liefert `None`).

- **Auswahl-UI:** Liste aller launchbaren Apps (`queryIntentActivities`,
  ACTION_MAIN/CATEGORY_LAUNCHER, mit Icon), Mehrfachauswahl, dauerhaft
  gespeichert (SharedPreferences). Im Long-Press-Menü unter „Ausblenden bei…“.
- **Erkennen:** foreground-App über `UsageStatsManager.queryEvents` (letzte
  `ACTIVITY_RESUMED`-Meldung, Fenster ~10 s), gepollt alle 40 Ticks im Tick-
  Loop – dieselbe Frequenz wie der Insets-/Monitor-Poll. Kostet die Berechtigung
  „Nutzungsdaten“ (`PACKAGE_USAGE_STATS`, über `ACTION_USAGE_ACCESS_SETTINGS`,
  im Onboarding erklärt: „nur nötig, wenn du Apps zum Ausblenden wählen willst“).
- **Reagieren:** wie Desktop `show(False)`: Tick läuft weiter (Katze „wartet“),
  nur das Fenster geht unsichtbar (`params.alpha = 0f`), taucht per Fade oder
  Reise zurück auf, sobald die Blacklist-App den Vordergrund verlässt. Bei
  Reise-Läufen mitten im Wechsel: Reise zuerst zu Ende, dann ausblenden.
- **Kante:** Blacklist schlägt Etage – auch bei Tastatur offen bleibt sie weg.

## 7. Onboarding (ANeko-Reborn abgeschaut)

Vier Schritte, jeder mit *Was / Warum / Wo*:

1. **Über andere Apps** → `ACTION_MANAGE_OVERLAY_PERMISSION`; Erklärung:
   „ohne sie liegt Miezi nicht über deinen Apps, sondern gar nicht“.
2. **Benachrichtigungen** (Android 13+ `POST_NOTIFICATIONS`): „die stille
   Meldung hält den Wecker an, damit Android die Katze nicht nach 5 Minuten
   wegkillt“.
3. **Akku-Optimierung** → `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`; Hersteller-
   Kacheln (Xiaomi/Huawei: Autostart + „Hintergrund starten“ erlauben) nur
   zeigen, wenn erkannt.
4. **Los** → Service startet, Katze erscheint am letzten Startpunkt und hüpft
   auf ihre Etage (Miezis „Start am Mauszeiger“-Begrüßung, hier: mittig).

> **Umgesetzt (Dez 2026):** `MainActivity` führt als Dreisprung – Willkommen →
> Overlay-Recht → Los (fillViewport + Gewichte strecken jede Seite auf volle
> Höhe; Titel 30 sp, Körper 17 sp, Katze als echtes Sprite als Hero). Die zwei
> optionalen Punkte sind auf den Hauptbildschirm umgezogen („Damit Miezi
> zuverlässig läuft“: Overlay/Akku/Meldungen als Karten-Zeilen mit Status-Pille,
> Xiaomi-Hinweis im Fließtext) – die Akku-Ausnahme ist nur auf aggressiven ROMs
> nötig, die Meldungs-Erlaubnis nur für den Stopp-Knopf in der Leiste; der
> Frontdienst läuft ohne beides. `Prefs` haelt `onboarded` und das `running`-Flag
> (schreibt der Dienst). Das Long-Press-Menue der Katze ist im selben warmen
> Design als Creme-Karte gebaut (`MieziUi`: Palette, Buttons, Pills, Ripple,
"> `catHero`). Die Einstellungen-Seite der App (Figur mit Sprite-Vorschau,
> Fellfarben aus dem M0-Manifest, Groesse/Etage/Oben-Stil als Pillen, Autostart-
> Schalter inkl. BootReceiver-Implementierung) schreibt in `Prefs`; die laufenden
> Katze holt sich alles per `ACTION_SETTINGS` -> `applySettings()`. App-Blacklist
> (Kapitel 6) und Fehlerlog bleiben offen.

## 8. Projektgerüst (steht)

Das Gradle-Projekt liegt in `android/` und ist ein ganz normales Android-Studio-
Projekt: **Datei → Open → Ordner `android/` wählen**, beim ersten Sync holt sich
Studio, was fehlt. Bewusst konservativ verkabelt: AGP 8.9.3, Gradle 8.11.1
(Wrapper liegt im Repo), Kotlin 2.1.20, `compileSdk`/`targetSdk` 36, **minSdk 28**
(Android 9 – dieselbe Untergrenze wie ANeko Reborn). Keine AndroidX-/Compose-
Abhängigkeiten: das Geruest laeuft mit dem Framework (`android.app.Activity`,
Material-Theme aus dem OS), AndroidX kommt erst, wenn die Settings-UI es braucht.

```
android/
├── settings.gradle.kts / build.gradle.kts / gradle.properties
├── gradlew (+ Wrapper-Jar, Gradle 8.11.1)
├── app/build.gradle.kts          namespace org.eu.pikasso.miezi
└── app/src/main/
    ├── AndroidManifest.xml         Overlay-, Frontdienst-, Boot-, Notification-Rechte
    ├── assets/sprites/*.json       M0-Export (schwarz, orange, esel, manifest)
    ├── kotlin/org/eu/pikasso/miezi/    MainActivity (Platzhalter), MieziService
    │                               (still + START_STICKY), BootReceiver (noch leer)
    └── res/                        Strings, Theme, Vektor-Launcher-Icon (schwarze
                                    Katze, gelbe Augen, Creme-Hintergrund)
```

`MieziService` zeigt schon das Muster fuer M2/M3: stiller Frontdienst
(`foregroundServiceType="specialUse"` + Subtype `desktop_pet`), Aktion
„Schlafen legen“ in der Meldung, `START_STICKY`. Der `BootReceiver` bleibt
absichtlich leer, bis M5 die Autostart-Einstellung und die Overlay-Pruefung
liefert – ein Dienststart ohne `startForeground()` wirft sonst eine
`ForegroundServiceDidNotStartInTimeException`.

### Testgeraet angeschlossen (Xiaomi, Android 16)

Drei HyperOS-Bremsen, die man kennen muss (alle am Geraet einmal zu oeffnen,
nicht im Code):

1. **Installation:** Entwickleroptionen → „Ueber USB installieren“ an, sonst
   `INSTALL_FAILED_USER_RESTRICTED`; zusaetzlich Bestaetigungsdialog am Handy.
2. **Dienst starten:** `am start-foreground-service` wird ab Android 14 fuer
   nicht-exportierte Dienste abgewehrt – Start daher ueber die App
   („Katze starten“) oder spaeter ueber den Boot-Receiver.
3. **Eingaben injizieren:** `adb shell input tap` braucht „USB-Debugging
   (Sicherheitseinstellungen)“; ohne tippt der Mensch selbst (soll ja so).

Overlay-Rechte dagegen ohne Dialog setzbar: `adb shell appops set
org.eu.pikasso.miezi SYSTEM_ALERT_WINDOW allow` – praktisch, weil das vollstaendige
Onboarding (Kapitel 7) erst in M5 kommt.

### Touch-Modell: Wisch muss AUF der Katze beginnen

Desktop-Maus-Jagd pollt den Zeiger global (`winfo_pointerxy`) – die Maus kann
von ueberall kommen. Ein Android-Overlay empfaengt dagegen ausschliesslich
Gesten, deren ACTION_DOWN auf dem eigenen Fenster (der Sprite-Rahmengroesse!)
landet; ein Wisch, der daneben oder in der Navigationsleiste beginnt, er-
scheint der Katze als nichts. Die Uebersetzung von `hunt.py` Ausweichen lautet
daher: **schneller Fingerwisch, der auf ihr beginnt** (>= 9*unit px/Tick,
8 s Cooldown) -> erschrocken huepfen und von der Hand weg schauen. Ein
volltaendig globales Beruehrungs-Polling braeuchte einen Accessibility-Dienst
und bleibt optional. Bewiesen per Logcat: Wischer vom Rand trafen nie ein,
Tipser auf dem Koerper immer (DOWN/UP ohne MOVE dazwischen).

Der Freudenhuepfer laeuft auf Android mit 10*unit statt 5*unit: die Desktop-
Amplitude (11 % Koerperhoehe) ist auch dort fuer Menschen unsichtbar – der
nutzerbekannte „Sprung" ist der Reise-/Schreck-Huepfer. Kurvenform (Sinus,
10 Ticks) bleibt unveraendert.

### Mehrsprachigkeit: Deutsch (Default) + Englisch

Alle sichtbaren Texte liegen in `res/values/strings.xml` (Deutsch, Default),
die englische Erstuebersetzung in `res/values-en/strings.xml` – Android waehlt
nach Telefonsprache, die App muss dafuer nichts tun. Das Katzenmenue (Long-
Press) war der letzte Ort mit hartkodiertem Deutsch; seine Zeilen holen die
Labels jetzt per `getString` (Etage/Oben-Stil/Grösse als `%1$s`-Formate,
damit die Chips die Werte unten/oben, aufrecht/Fledermaus, klein/mittel/gross
weiterhin teilen). Figuren- und Fellnamen bleiben datengetrieben (Ids aus den
Sprites), ihre Anzeigen stehen als `char_*`/`color_*` in den Strings –
unbekannte Ids und neue Farben fallen auf das JSON-Label zurueck.

### Ehrliche Statistik: Laufweg, Geburtstag, dauerhafter Reset

Drei Korrekturen an der Gamification (M5):

- **Laufweg nur bei hellem Bildschirm.** Der Takt laeuft auch mit ausgeschaltetem
  Bildschirm weiter – nachts unsichtbar Meter zu sammeln waer geschummelt. Der
  Overlay registriert `ACTION_SCREEN_ON/OFF` (lauffaehig, keine Berechtigung
  noetig, Initialzustand `PowerManager.isInteractive`) und zaehlt `distPx` nur,
  wenn an. Sitzende und schlafende Katza zaehlt ohnehin nicht (nur der walk-
  Zweig erhoeht).
- **„Miezis Leben seit 24.12.2026".** Neuer Prefs-Key `stats_since`: beim ersten
  Anlegen gesetzt, beim Zuruecksetzen neu auf heute. Die Ueberschrift der
  Statistiksektion formatiert ihn Locale-richtig (`DateFormat.MEDIUM`: de
  `24.12.2026`, en `24 Dec 2026`).
- **Reset wird dauerhaft.** Der laufende Overlay traegt alle vier Zaehler im
  Speicher und fluenscht alle 5 s – ein Reset in den Einstellungen war dadurch
  nach spaetestens einer Runde weg. Der Reset-Button schickt jetzt `ACTION_STATS`
  an den Dienst, der Overlay liest die Zaehler per `reloadStats()` neu und zaehlt
  ab 0 weiter. Nebenbei: jeder Dienst-Intent (nicht nur der Start) legt jetzt
  das Overlay an, falls der Dienst ohne Katze hochgekommen ist – kein
  Zombie-Dienst mit Meldung ohne Katze mehr.

Dabei mit ueberprueft: der Herzschlag-Check in `onResume` – nach einem Reboot
startet `elapsedRealtime` bei null, die Differenz zum letzten Puls war *negativ*
und wurde als „lebt" gedeutet. `since in 0..3_000` macht den Check dicht.

## 9. Meilensteine

| # | Ergebnis | Beweist |
|---|---|---|
| M0 ✓ | `tools/export_sprites_android.py` → `android/app/src/main/assets/sprites/*.json` (3 Figuren + Manifest, inkl. Validator) | Sprite-Daten sind wirklich plattformneutral |
| M0b ✓ | Gradle-Gerüst in `android/` (AGP 8.9.3 / Gradle 8.11.1 / Kotlin 2.1.20, minSdk 28), `assembleDebug` läuft → lauffähiges APK mit Sprites | Android Studio kann das Projekt direkt öffnen |
| M1 ✓ | `Sprites.kt` (compose/recolor/gridToArgb) + `SpritesGoldenTest`: 6 Golden-Streifen (alle 3 Figuren, grau umfärbt, 2× skaliert) + 4 Detail-Tests, `testDebugUnitTest` 10/10 | Katze sieht identisch aus |
| M2 ✓ | `MieziOverlay.kt`: Overlay im `MieziService` (View in Sprite-Rahmengroesse, 50-ms-Takt, Reise-Bogen, Herz+Huepfer, Drag), laeuft auf echtem Geraet (Xiaomi, Android 16) – Katze sitzt auf der Navigationsleiste ueber allen Apps | Fenstermechanik sitzt |
| M2 | Overlay-Service + View, statische Katze, Drag/Tap/Hüpfer | Fenstermechanik sitzt |
| M3 ✓ | Tick-Loop komplett portiert (`next_behavior`/`walk`/`sleep`+Zzz/blink/extras/travel/heart, Schlaf-Aktion in der Notification); per Screenshot-Serie auf dem Geraet bestaetigt: Katze laeuft die Kante ab (x wandert, dreht an Raendern um) und schlaeft mit pulsierendem Zzz | Miezi fühlt sich an wie Miezi |
| M4 ✓ | Etagen aus echten Insets: unten stehen / oben Fledermaus-hängend (Bitmap kopfueber), Tastatur-Rueckzug (ime-Inset > 300 px -> Reise nach oben, zu -> zurueck), Rotation via 40-Tick-Poll, Notification-Aktion „Etage wechseln". Insets-Quelle ist `currentWindowMetrics` – das Overlay-Fenster selbst erhaelt laut Geraet nur null-Insets | Rand-Konzept trägt den Alltag |
| M5 | Long-Press-Menü, Settings (Figur/Farbe/Größe/Etage + **App-Blacklist**, Kapitel 6), Onboarding, Boot, Notification, Fehlerlog | installierbares Produkt |
| M5 ◐ | Onboarding-Wizard, Hauptbildschirm, Long-Press-Menue als Creme-Karte und Einstellungen-Seite (Figur mit Sprite-Vorschau, Fellfarben inkl. „Eigene Farbe …“ als HSV-Regler, Groesse/Etage/Oben-Stil, Autostart + BootReceiver) stehen; Gamification: die Katza zaehlt gelaufene Meter, Schlafzeit, Streicheleinheiten und Verschopens (Prefs, alle 5 s geflusht). Offen: App-Blacklist, Fehlerlog | — |

Danach offene Punkte für v2: Touch-Jagd-Ersatz (Ausweichen verfeinern), Klettern
an den Seitenwänden zwischen den Etagen (dafür bräuchte es neue Sprites –
Miezi hat keine Kletterbilder), Sideloading-Release via GitHub-Releases wie bei
den Desktop-Versionen, später Play Store. Dazu geplant: **Miezi & Friends** – weitere Mitbewohner aus dem Sprite-Fundus (der Esel ist bereits konvertiert) und neue Figuren wie Elefant oder Krake, die sich die Etagen teilen. **Der Hase ist seit 2026-12-24 vierte Figur** – geschnitten aus `art/bunny.jpeg` (`tools/cut_bunny.py`), mit Hoppsprung-Gangprofil (`gait`).

## 10. Risiken (kurz)

- **OEM-Autostart-Killer** (Xiaomi & Co.): bekanntes Overlay-Problem, ANeko
  dokumentiert es; Onboarding-Schritt 3 + Doku-Seite.
- **Gesture-Navigation:** Katzrechteck über der Geste = seltener Konflikt;
  Gegenmittel: Touch nur im Rechteck, und die Katze weicht schnellen Wischern
  aus (vorhandener Reflex!).
- **IME-Erkennung** auf OEM-Tastaturen (Samsung) mit proprietären Insets:
  Fallback auf `visibleFrame`-Polling alle 40 Ticks.
- **Play-Store-Policy:** `SYSTEM_ALERT_WINDOW`-Pets sind erlaubt (Digital
  Cosmos Shimeji lebt seit 2016 dort); Privacy-Feld „keine Daten“ passt.

## 11. Was aus dem Repo wandert wie rüber

| Quelle | Ziel | Aufwand |
|---|---|---|
| `common/sprites/*.py` | JSON-Assets (M0) | Export-Skript, kein Port |
| `characters.py`: `compose`, `recolor`, `fx_column`, `can_recolor` | `Sprites.kt` | ~200 Zeilen, 1:1 |
| `miezi_linux.py`: `Pet`-Tick-Schleife, `next_behavior`, `surface`, `travel`, Touch | `PetEngine.kt` + `MieziService.kt` | Kernarbeit, Konstanten unverändert |
| `hunt.py` | Teile: `FAST`/Ausweichen als Touch-Ersatz; Jagen/Beobachten v1 aus | klein |
| `links.py` | `Links.kt` (URLs gleich!) | Minuten |
| `settings.json`-Schema | DataStore: `char,color,size,floor,autostart` | klein |
| `log_error`-Dedupe | `MieziLog.kt` | klein |

**Farbe pro Tier (beide Welten gleich):** die Fellfarbe ist kein Wert für die ganze App,
sondern gehört einem Tier. Desktop: `settings.json` trägt `colors` als Wörterbuch
`{"schwarz": "#3fb4ff", "bunny": null}`; `color` bleibt als Spiegel der *aktuell gewählten*
Figur stehen, damit alte Stände und das `preview()`-Kommando unverändert lesen. Android:
`Prefs.color(c, id)` unter `color_<id>`. Überall gilt derselbe Satz: **ein Tier ohne eigenen
Eintrag bleibt beim Originalfell** – es erbt nicht die Farbe des Tieres, das man gerade
verlassen hat. Der eine alte gemeinsame Wert wandert beim ersten Laden auf das damals
gewählte Tier (`Prefs.migrateColourPerAnimal`, `load_settings`).
