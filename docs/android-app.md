# Miezi für Android – Funktionen und Widrigkeiten

Stand: Dezember 2026. Dieses Dokument beschreibt, **was die Android-App kann** und
**welche besonderen Probleme** auf dem Weg aufgetaucht sind. Der Architektur- und
Meilensteinplan steht in [android-port.md](android-port.md); hier stehen Bedienung,
Verhalten und die gesammelten Fallstricke.

Getestet wird auf dem Emulator `emulator-5556` (1080×2400, Density 2.625) und auf
einem Xiaomi-Handy mit Android 16.

---

## Teil 1: Funktionen

### 1.1 Hauptbildschirm

Die App ist bewusst knapp: ein Startbildschirm, eine Einstellungsseite, ein Farb-
mischer – alles programmatisch gebaut, ohne AndroidX, nur `android.app.Activity`
und Framework-Views.

- **Zurück-Pfeil links oben** – „zurück" heisst auf der Startseite: App in den
  Hintergrund schicken (`moveTaskToBack`). Die Katze bleibt auf dem Schirm und
  läuft weiter – genau der gewünschte „-settings-done, weg damit"-Moment.
- **Statuszeile** – „Katze läuft." / „Katze schläft noch." (der Tiername folgt der
  gewählten Figur: Katze, Pixel-Katze, Esel). Der Zustand ist *geprüft*, nicht
  geglaubt: `Prefs.lastBeat` (siehe Widrigkeit 2.4).
- **Start/Stop-Knopf** – „Katze starten" / „Katze stoppen"; die Vorschau darüber
  (der *hero*) zeigt die Figur **in der gewählten Fellfarbe**, live umgefärbt.
- **„Damit Miezi zuverlässig läuft"** – Zeilen mit Häkchen-Status für die Overlay-
  Berechtigung („Über andere Apps") und Benachrichtigungen; Tippen öffnet die
  jeweilige Systemeinstellung.
- **„Damit Miezi zuverlässig läuft" auch hier** – die Akku-Zeile seit 24.12. ohne
  Berechtigung: `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` ist raus (Play lehnt die für ein
  Desktop-Pet erfahrungsgemäß ab). Stattdessen ein Dialog, der erklärt, wofür sie gut
  wäre, und zwei Sprünge anbietet: die Systemliste „Nicht optimieren" und die
  App-Infos – auf Xiaomi HyperOS der einzig brauchbare Weg. Die häufigste
  Todesursache Hintergrund-Katze ist damit nicht behoben, nur ehrlich benannt.
- **Fußzeile** `Einführung · Rechtliches · Info` – Onboarding erneut anzeigen;
  Datenschutz-Dialog mit anklickbarem Website-Link; Info-Dialog mit Submarke
  „Miezi & Friends", Version, Website (`pikasso.eu.org/miezi-desktop-pet.html`),
  GitHub und Support-Mail (`info@pikasso.eu.org`, öffnet das Mail-Programm).

### 1.2 Onboarding

Drei Schritte beim ersten Start: Willkommen (Was ist Miezi, wieso die Berechtigung),
Overlay-Freischaltung (Systemeinstellung, zurück-Tipp), Fertig. Lässt sich über die
Fußzeile („Einführung") jederzeit wiederholen.

### 1.3 Einstellungen

Alle Änderungen wirken **sofort** auf die laufende Katze (PurePrefs → `ACTION_SETTINGS`
→ `applySettings()`, kein Neustart nötig):

- **Figur** – vier gleich große Karten mit Sprite-Vorschau: Katze (schwarz),
  Pixel-Katze (orange, grober gezeichnet), Esel, Hase. Die Liste steht nicht mehr im
  Code, sie kommt aus dem Sprite-Manifest (`assets/sprites/manifest.json`) – ein neues
  Tier braucht damit nur seine JSON-Datei. Namen stehen in den Strings, unbekannte
  Figuren-Ids fallen aufs JSON-Label zurück (der Hase heißt dort „Hase"). Jede Karte zeigt
  das Tier **in seiner eigenen Fellfarbe**, nicht im Neutralbild.
- **Fellfarbe** – Teller-Reihe (horizontal scrollbar): Original, Grau, Rot, Creme,
  Weiss, Blaugrau, Braun und „Eigene". Jeder Teller in einer festen 64-dp-Spalte,
  Name zentriert darunter. Die aktive Farbe hat den Akzent-Ring. **Die Farbe gehoert einem
  Tier, nicht der App**: sie liegt als `color_<id>` in den Prefs (`Prefs.color(c, id)` mit
  Default auf die gewaehlte Figur), die Ueberschrift nennt das Tier („Fellfarbe · Hase"),
  und der Farb-Mischer startet mit dem Wert *dieses* Tieres. Der eine alte Schluessel `color`
  wandert beim ersten Start auf das gerade gewaehlte Tier und wird geloescht
  (`Prefs.migrateColourPerAnimal`, in Aktivitaet *und* Dienst – Autostart nach Neustart
  laeuft ohne Aktivitaet, und die Katze soll ihr Fell nicht nackt zeigen).
- **„Eigene" / Farb-Mischer** – drei Regler (Farbton, Sättigung, Helligkeit) mit
  live mitskalierendem Teller; Übernahme schreibt `#rrggbb` in die Prefs. Die
  Katze, die Startbild-Vorschau und der Teller tragen den Ton sofort.
- **Größe** – klein / mittel / gross (feste Faktoren; figurenabhängige Faktoren
  sind offen, siehe Teil 3).
- **Etage** – unten (über der Navigationsleiste) / oben (unter der Statusbar),
  aus `WindowInsets` ermittelt.
- **Oben-Stil** – *aufrecht* steht die Miezi oben, *Fledermaus* hängt sie kopfüber
  von der Oberkante.
- **Autostart nach Neustart** – `BootReceiver` startet den Dienst bei `BOOT_COMPLETED`,
  aber nur, wenn der Schalter gesetzt ist **und** die Overlay-Berechtigung besteht.
- **Statistik** – „Miezis Leben seit 24.12.2026" (Startdatum = Locale-formatiert),
  darunter gelaufene Meter, Verschopens, Streicheleinheiten, Schlafstunden, und
  „Zähler zurücksetzen" (dauerhaft, siehe Widrigkeit 3).

### 1.4 Die Katze auf dem Bildschirm (Overlay + Frontdienst)

Ein `TYPE_APPLICATION_OVERLAY`-View in Sprite-Rahmengröße; alles außerhalb des
Rahmens bleibt durchklickbar. 50-ms-Takt (20 tps), Zustandsmaschine 1:1 vom Desktop:

- **Verhalten** – alle 20 ms ein Tick; die Zufuhr würfelt je Zustand neu: beim
  **Spazieren** 8 % einschlafen (10–30 s), 62 % sich hinsetzen (1,5–6 s), 30 %
  umdrehen und weitergehen (2–8 s). Beim **Sitzen** 12 % einschlafen, sonst
  aufstehen und 2–10 s spazieren (dabei 40 % Richtungswechsel). Beim **Aufwachen**
  2–4 s dösen, dann normaler Alltag. Beim Sitzen chance 6/1000 pro Tick für eine
  **Einlage** (Putzen, Dehnen, Gähnen, Umdrehen – Sprite-Sequenzen aus den
  Character-JSONs). Schlafen atmet **in der Höhe** – ein Pixel, gemeinsame Bildmitte,
  die Füße bleiben auf der Unterkante; seitlich versetzt würde es als Gewackel gelesen.
  Das Zzz läuft in drei Phasen und trägt damit die Bewegung im Schlaf.
- **Streicheln** (kurzer Tap) – Herz-Effect, Freudenhüpfer, sie wacht auf und setzt
  sich hin; zählt als Streicheleinheit.
- **Zweit-Tap 0,3–2 s später** – sie springt der Hand aus: zuerst **zur Bildschirm-
  mitte**, 20–28 Einheiten weit. Bleibt man dran und tippt weiter, **hält sie die
  einmal eingeschlagene Richtung** und rennt so über den Bildschirm; am Rand (weniger
  als 6 Einheiten frei) dreht sie um. Eine neue Streichelkette setzt die Richtung
  zurück. Der Sprungbogen skaliert mit der Distanz.
- **Anheben** (Drag auf der Katze) – sie baumelt am Finger; abgesetzt entscheidet
  die Höhe, auf welcher Etage sie landet (obere/untere Bildschrittdrittel), dann
  reist sie auf ihre Etage zurück. Zählt als Verschopen.
- **Long-Press (500 ms) = Katzenmenü** (der Rechtsklick des Desktops): Etage um-
  schalten, Oben-Stil, Größe, Aufwachen/Schlafen legen, und ⚙ „Mehr Einstellungen",
  das die App auf der Einstellungsseite öffnet.
- **Etage wechseln von selbst** – wenn die Tastatur aufgeht oder sich die Insets
  ändern, reist die Katze wie auf dem Desktop auf die andere Etage (`surfKey`).
- **Umfärben** – `Sprites.recolorLook` färbt das Fell der gewählten Figur auf die
  Wunschfarbe um (Original = unangetastet); gilt für Lauf-, Sitz-, Schlaf-Sprites
  und die Startbild-Vorschau.

**Der Hase hoppelt – das Gangprofil.** Fortbewegung war ein fester Schub: `x += unit`
pro Tick, dazu lief das Bild weiter. Bei einer Katze stimmt das (Laufzyklus = Rollen),
bei einem Hoppsprung würde das Tier auf einem Laufband gleiten: der Hase kauert und
fliegt, während er gleichmäßig weiterwandert. Darum trägt jede Figur ein `gait`-Feld,
eine Zahl pro Laufbild – wie weit x in dem Bild vorrückt. Normalisiert auf Mittelwert 1
(`common/characters.py`), also ist der Hase im Schnitt so schnell wie die Katzen und sein
Laufweg bleibt mit dem der Katzen vergleichbar. Die Katzen stehen überall auf 1,0 und rollen
wie bisher. Auf dem Gerät: kauern 0,17 – abdrücken 0,6 – **fliegen 1,9** – fliegen 1,9 –
landen 1,0 – federn 0,44; nach jedem Bild steht die Katze bei 3, 6, 9 … der Hase bei
0,34, 1,54, 5,33, 9,12 – er hält an und schießt dann.

### 1.5 Frontdienst & Benachrichtigung

Stetige, stille Meldung (Kanal „Miezi läuft") mit drei Aktionen:

Der Kanal steht auf `IMPORTANCE_DEFAULT` und ist trotzdem still – `setSound(null, null)`,
keine Vibration, kein Launcher-Abzeichen. Der Grund ist auf dem Emulator aufgegangen: **unterhalb
von DEFAULT zeichnet Android kein Icon in die Statusleiste**, und die sitzende Katze mit dem
Herz ist genau das Bild, das den ganzen Tag neben der Uhr sitzen soll. Die Stufe bringt also
die Sichtbarkeit, der leere Kanal nimmt den Ton.

Das Small-Icon ist eine nachgezogene Silhouette derselben Katze (`ic_stat_miezi.xml`,
24 dp, Vektor): zwei Ohren, Kopf, breiter Sitzkörper, Herz oben rechts. Die Ohren müssen
über den Kopf hinausragen – innerhalb des Kopfkreises waren sie drei Pixel und die Form
las sich als Glocke.
**Schlafen**, **Etage**, **Stopp**. Der Text nennt das Tier beim Namen
(„Katze läuft – zum Streicheln antippen."). `START_STICKY`; jeder Intent legt die
Katze notfalls neu an (kein Dienst ohne Katze, siehe Widrigkeit 5).

### 1.6 Statistik (Gamification)

Die Katze zählt ihr Leben; der Overlay flusht alle 5 s und beim Ausblenden in die
`SharedPreferences`:

- **Laufweg** – `distPx += unit × gait[Bild]` pro Geh-Tick, **nur wenn die Katze läuft und der
  Bildschirm an ist**. Anzeige: `m / 100 dp = Meter` (≈ 2,1 Körperbreiten pro
  „Meter", Bummel-Tempo ≈ 0,24 m/s) – Dichte rausgerechnet, Gerätewechsel caveat
  bewusst hingenommen.
- **Schlafzeit** in Stunden, **Streicheleinheiten**, **Verschopens**.
- **Startdatum** `stats_since` – beim ersten Anlegen gesetzt, beim Zurücksetzen neu
  auf heute. **Zurücksetzen erreicht auch die laufende Katze** (`ACTION_STATS`).

### 1.7 Mehrsprachigkeit

Alle sichtbaren Texte in `res/values/strings.xml` und `res/values-de/strings.xml`;
Android wählt nach Telefonsprache. **Seit 24.12. ist Englisch der Default** in
`values/`, Deutsch liegt in `values-de/` – vorher war es umgekehrt, und ein
französisches Handy sah Deutsch (`values-en/` ist weg, 102 Schlüssel, eins zu eins
verglichen). Schreibweise vereinheitlicht: Größe, groß, Weiß. Launcher-Name bleibt
„Miezi" (sprachneutral). Das Katzenmenü teilt die Wert-Chips (unten/oben …) über
`%1$s`-Formatstrings.

### 1.8 Debug-Abkürzungen

- `am start -n org.eu.pikasso.miezi/.MainActivity --es page settings` (bzw. `picker`)
  springt direkt auf die Seite; im Warmstart via `onNewIntent` (mit `render()`).
- Prefs liegen in `shared_prefs/miezi.xml` (`run-as org.eu.pikasso.miezi cat …`).
- Herzschlag `last_beat` und Zähler lassen sich von der Shell aus beobachten.
  *(Seit 24.12.: `last_beat` und `running` gibt es nicht mehr – ob die Katze lebt,
  steht allein als `MieziService.alive` im Speicher. Die Zähler sind es weiterhin.)*

---

## Teil 2: Besondere Probleme und ihre Lösungen

Die Sammlung der echten Fallstricke – jeweils: Symptom → Ursache → Lösung.

### 2.1 Touch: zitternde Finger killten das Long-Press-Menü

Das Menü reagierte nie auf `adb input swipe x y x y 900` (und genauso wenig auf
unruhige echte Finger): jeder `ACTION_MOVE` – auch einer mit unveränderten
Koordinaten – hatte den Long-Press-Timer weggenommen. Lösung: Abbruch erst **ab
dragSlop-Pixel** Bewegung (`abs(dx)+abs(dy) > dragSlopPx`).

### 2.2 Die Katze lief im Dunkeln Meter

Der Tick läuft mit ausgeschaltetem Bildschirm weiter, und die Katze „lief" nachts
munter weiter und sammelte Laufweg. Lösung: `SCREEN_ON`/`SCREEN_OFF`-Broadcast
registrieren (kontext-registriert, keine Berechtigung nötig; Anfangszustand
`PowerManager.isInteractive`) und `distPx` nur bei hellem Bildschirm erhöhen.

### 2.3 „Zähler zurücksetzen" war nicht dauerhaft

Der Reset löschte die Prefs – aber die **laufende** Katze trug alle vier Zähler im
Speicher und schrieb sie beim nächsten 5-Sekunden-Flush fröhlich zurück. Lösung:
Der Reset-Button schickt `ACTION_STATS`; `reloadStats()` liest die Zähler neu, und
die Katze zählt ab null weiter (gemessen: 2920 px → Reset → 651 px = genau die
8 s Lauf ab null).

### 2.4 Herzschlag-Lüge nach Reboot

Die App prüft beim Öffnen, ob die Katze wirklich lebt (`elapsedRealtime - lastBeat
< 3 s`). Nach einem Reboot startet `elapsedRealtime` bei null – die Differenz zum
gespeicherten Puls ist **negativ** und bestand den Test: „Katze läuft.", obwohl
längst tot. Lösung: `since in 0..3_000`.

> **Seit 24.12. hinfällig.** Der Herzschlag schrieb jede Sekunde eine XML-Datei
> (rund 86 000 Schreibvorgänge am Tag) und ist darum ganz weg: `MieziService.alive`
> lebt im Speicher desselben Prozesses und ist nach jedem Prozess-Kill – Reboot
> inklusive – per Definition `false`. Die ganze Fehlerklasse ist damit nicht gelöst,
> sondern abgeschafft.

### 2.5 Dienst ohne Katze (Zombie-Meldung)

`START_STICKY` holte den Dienst nach App-Update/Reset-Intent zurück, aber jeder
Action-Zweig (`SLEEP`, `FLOOR`, `SETTINGS`, `STATS`) kehrte früh zurück, **bevor**
das Overlay angelegt wurde – Ergebnis: Meldung in der Leiste, keine Katze. Lösung:
`onStartCommand` legt das Overlay jetzt vor jeder Action-Verteilung an, falls keins
existiert.

### 2.6 Android 16: `ForegroundServiceDidNotStartInTimeException`

Jede Anlieferung beim `startForegroundService()` muss `startForeground()` sehen –
auch reine Action-Intents (`SETTINGS` von der neuen Seite warf es). Lösung: erst
`startForeground()`, dann Verzweigung. (Kommentar im Code, damit es keiner „optimiert".)

### 2.7 adb-Tippketten: zwei Taps > 2 Sekunden auseinander

Der Zweit-Tap muss 0,3–2 s nach dem ersten kommen. Zwei separate `adb shell input
tap`-Aufrufe sind durch den adb-Overhead schon >2 s auseinander – die Katze glaubt
zweimal gestreichelt zu werden (`pets` zählt brav hoch und verrät es). Ketten-Tests
müssen **in einer Shell** laufen: `input tap …; sleep 0.5; input tap …`.

### 2.8 Die Katze entzieht sich dem Tap

Eine laufende Katze wandert unter dem Finger weg. Zuverlässiges Testprotokoll:
Direkt vor dem Druck die Overlay-Position aus `dumpsys window windows` lesen
(`grep -oE "frame=\[…\]\[…\]"` – Achtung, das `parent=`-Rechteck matcht sonst
zuerst und man tippt ins Leere), erst einen Tap zum Hinsetzen, dann die Kette.

### 2.9 Warmer `am start` ruft kein `onNewIntent`

`am start --es page settings` auf die offene App meldet „intent has been delivered
to currently running top-most instance" – aber bei Standard-LaunchMode wird
`onNewIntent` dabei **nicht** gerufen. Test-Arbeit umständlich; mit `-f 67108864`
(`FLAG_ACTIVITY_CLEAR_TOP`) wird der Warmstart erzwungen. Zusätzlich: `onNewIntent`
rendert jetzt selbst (vorher blieb der Schirm auf dem alten Schritt stehen).

### 2.10 `install -r` tötet die Katze

Jeder Install killt den Prozess; `Prefs.running` bleibt `true` stehen, und innerhalb
der 3-Sekunden-Herzschlags-Toleranz zeigt die App noch „läuft". Nach dem Bauen
also: Herzschlag zweimal messen, bevor man Taps zählt – oder die Katze sauber
neu starten.

> **Seit 24.12. entschärft:** mit dem Herzschlag ist auch `running` aus den Prefs
> verschwunden. Der Install killt den Prozess, und `MieziService.alive` ist mit ihm
> weg – die App zeigt sofort „schläft noch". (Der Dienst wird dadurch nicht neu
> gestartet: Autostart greift erst beim nächsten Neustart, also Katze nach dem
> Installieren einmal an tippen.)

### 2.11 Emulator-Locale: lesen beim Booten

`settings put system system_locales en-US` wirkt erst nach `am force-stop` zuverlässig,
und **zurück** auf de-DE half nur ein Reboot (`cmd locale set` gibt es auf dem
Emulator nicht). Für Sprachtests also: Locale setzen → Reboot einplanen.

### 2.12 Xiaomi-Handy blockiert Input-Injektion

Auf dem Testhandy (`FAV4W459PB9L6PPJ`) sind `input tap/swipe` gesperrt und die
Verbindung verschwindet regelmäßig. Emulator ist das Arbeitspferd; aufs Handy geht
nur `install -r` + Start-Check.

### 2.13 Abgeschnittene Fellnamen („Blaugra")

Die Namen unter den Farbtellern waren TextViews ohne Layoutparameter – zu schmal
gemessen, linksbündig, das letzte Zeichen („u" / „y") fiel ab. Lösung: feste
64-dp-Spalten, Name `MATCH_PARENT` + `gravity CENTER`. Passt für alle deutschen
und englischen Fellnamen.

### 2.14 Formatstrings wachsen mit

Als `main_start` zu „Katze starten" (`%1$s starten`) wurde, übersah der Onboarding-
Aufruf den fehlenden Argument-Parameter (Kotlin meldet das zum Glück). Regel:
String-Refactoring immer mit `grep -rn R.string.<name>` über alle Aufrufstellen.

### 2.15 Play-Richtlinien & Impressum (rechtlich, nicht technisch)

- Datenschutzerklärung + Entwickler-Kontakt (Name, Support-E-Mail, Privacy-URL)
  gehören in die **Play Console**-Store-Einträge, nicht zwingend in die App.
- Die deutsche Impressumspflicht (§ 5 DDG, direkte Erreichbarkeit) erfüllt der
  „Rechtliches"-Dialog mit anklickbarem Website-Link.
- Die App hat **keinen Internetzugriff** (keine `INTERNET`-Permission) – das ist
  zugleich das beste Datenschutzargument im Rechtliches-Text.

### 2.16 Kleinigkeiten, die Zeit kosteten

- **Umlaut-Politik:** Kotlin-Quelldateien ASCII-only (`\u00f6`), `strings.xml` mit
  echten Umlauten; das Katzenmenü behält bewusst das Schweizer „Grösse".
- **Benachrichtigungs-Dialog** (Android 13 POST_NOTIFICATIONS) blockierte den
  ersten Emulator-Durchlauf – einmal „Erlauben" getippt, Ruhe.
- **`colorMenuCache`-Duplikat:** beim Refactoring entstand eine zweite Deklaration
  derselben Property – Compile-Fehler, der eine halbe Runde kostete.
- **Laufweg-Umrechnung:** `distPx` in Pixel, Anzeige in Meter über
  `/density/100` – Gerätewechsel nimmt die alte Pixeldichte mit (bewusst
  akzeptiert: „passt").

---

## Teil 3: Offen, entschieden, begraben

**Offen:**
- **Fehlerlog** – der Tick schluckt Exceptions noch kommentarlos (`catch (_: Exception)`);
  geplant: Ringpuffer interner Meldungen, einsehbar in der App, kein Netzwerk (datenschutzfrei).
- **Play-Store-Weg** – Release-Build (Signierung, `versionName`), Store-Einträge
  (Privacy-URL, Entwicklerkontakt – Support: `info@pikasso.eu.org`), Listing-Material.
- Die englischen Texte sind Erstübersetzung (britisch) – Feinschliff steht aus.

**Entschlossen:**
- **App-Blacklist** (Kapitel 6) kommt in einer spaeteren Version.
- **Figurenabhaengige Groessen**: Die Pixel-Katze wirkt allgemein etwas kleiner –
  so lassen, keine eigenen Faktoren.
- **„Miezi & Friends"** ist Submarke: begruessst im Onboarding und im Info-Dialog
  (Launcher-Name bleibt der sprachneutrale Kurzname „Miezi").

**Begaben – aber als Saat fuer eine spaetere Version (Tier-Persoenlichkeiten):**
Die begrabenen Gesten-Ideen koennen als *Charaktereigenschaften pro Figur*
wiederauferstehen – die Character-JSONs koennten ein `tapResponse`-Merkmal tragen:

- **aengstlich** – flieht beim Tap in die *andere* Richtung (vom Finger weg);
- **verschmust** – laeuft beim Tap *zum Finger hin*;
- der Klassiker bleibt: Flucht zur Mitte, Kette haelt die Richtung.

**Gedankenblasen** bleiben auf Eis, bis ein Reaktionsdesign steht (Wartet die Katze
auf eine Antwort des Nutzers?/blockiert die Blase? was tippt man darauf?).
**Zoomies** – gemeint waren die Raeuberstunde-Anfaelle (FRAPs: plotzlicher
Umschwung auf rennen, ~30 s, dann erschoepft hinsetzen) als Overlay-Gag; zu auf-
faellig verworfen, passte aber gut zu einem „wild"-Charaktermerkmal.
