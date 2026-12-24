# Changelog

## 2026-12-24 (34)
- **Der Hase läuft jetzt auch in der Doku mit.** `tools/make_anim.py` (`ORDER`) und
  `tools/make_showcase.py` (`FIGS`) kannten nur `schwarz`, `orange`, `esel` – die Bilder in
  `docs/` zeigten drei Figuren, während das README vier nennt. Beide Werkzeuge um eine
  Zeile ergänzt, neu gebaut: `docs/figuren.gif` 134 → **212 KB** (32 Bilder, 12,8 s
  Schleife), `docs/figuren.png` **1610 × 162**. Der Hase hat dieselben Posenamen wie Katze
  und Esel (`walk1…walk6`, `sit1/sit2`, `sleep1/sleep2`), es brauchte keine Sonderbehandlung.
- **Hingesehen, nicht nur gerechnet** – nach der Regel aus `docs/art-schneiden.md`. Einzelne
  Frames aus `.tmp/gifframes/` angesehen: in Bild 7 (Gangphase) hoppt der Hase tatsächlich
  Luft, in Bild 26 (Schlaf) liegt er mit Zzz. Im Standbild sitzt er zwischen Esel und Rand
  sauber in seiner Karte, unten bündig.
- **Ein Fund, der keine Reparatur ist:** das Herz über dem Hasen ist ein gedämpfter Rosaton,
  während die Katzen rot/pink und der Esel rot herzen. Das ist kein Fehler im Rendern –
  `art/bunny/fx_heart.png` *ist* so gemalt (Katze `#ee5362`, Hase ein mauver Ton). Steht
  damit im README-Feld „Herz … behalten ihre Farbe" jede Figur ihres hat. Geschmacksfrage,
  nicht berührt.
- README: Alttext der GIF auf vier Figuren, und der Hinweis „der Hase ist in `figuren.gif`
  noch nicht enthalten" ist damit überflüssig – gestrichen.
- `docs/android-port.md` berichtigt: der Sprite-Export „~200 KiB für alle drei Figuren" ist
  jetzt **~420 KiB für vier** (nachgemessen: `schwarz`/`esel`/`bunny` je 136 KiB, `orange`
  12 KiB, `manifest.json` 4 KiB).
- **Nebenumstand für die nächste Session:** kein einzelnes Python auf dem Rechner hatte
  *beides* – `python3` (3.15) hat Pillow 13, aber kein `_tkinter`; `/usr/bin/python3`,
  `.venv` und `.venv-build` haben Tkinter, aber kein Pillow. Da `common/characters.py`
  beim Import `tkinter` zieht und die Bildwerkzeuge Pillow brauchen, lief nichts.
  `.venv/bin/python -m pip install pillow` schafft Abhilfe (13.0.0, `.venv` hat Tkinter).
  `docs/figuren.gif` braucht außerdem ffmpeg (`palettegen`).

## 2026-12-24 (33)
- **Der Ordner `neues_android_app_icon/` ist weg.** Er enthielt zwei Dateien: das
  Icon-Vorbild `cat_icon.jpeg` (1,3 MB) und `vorgehen.txt` – eine Checkliste, die ich mir
  vor dem Schnitt hatte geben lassen (Freistellen, Safe Zone 66 dp, Nearest Neighbor,
  Adaptive-Ebenen). Die Arbeit steht jetzt in `tools/make_android_icon.py`, die Checkliste
  braucht also niemand mehr, und die Datei ist gelöscht.
- **Das JPEG bleibt, es zieht nur um: `art/archiv/cat_icon.jpeg`.** Nicht gelöscht, weil es
  die *einzige* Quelle des Werkzeugs ist – `make_android_icon.py` ohne Argument liest es als
  Standardquelle, und die Adaptive-Ebenen in fünf Dichten, die Monochrome-Ebene und das
  Store-Icon 512 hängen alle daran. `art/archiv/` ist dafür der bestehende Platz: dort liegt
  schon `schwarze_katze_ki_sheet.png` (1,4 MB), die Vorlage der schwarzen Katze. Nachgesehen
  mit der Pfadrechnung des Skripts selbst (`ROOT` = eine Stufe über `tools/`):
  `art/archiv/cat_icon.jpeg`, vorhanden, 1,4 MB.
- **Zwei Verweise mitgezogen**: die Standardquelle und der Docstring in
  `tools/make_android_icon.py`, und `docs/android-review.md:34` („Adaptive-Ebenen in fünf
  Dichten aus …“). Der Eintrag im CHANGELOG (23) bleibt stehen, wie er ist – er beschreibt
  den 24. Dezember und nicht den heutigen Stand. Der neue Betrachter findet die Vorlage über
  die Ordnerkarte im README, die `art/archiv/` jetzt als „die Vorlagen, aus denen Figuren
  wurden“ beschreibt.
- README-Ordnerkarte außerdem vervollständigt: `make_android_icon.py` und `check_links.py`
  waren darin nicht aufgeführt.

## 2026-12-24 (32)
- **Das README ist von 429 auf 194 Zeilen geschrumpft – und die Länge lag nicht da, wo ich
  sie vermutet habe.** Nachgemessen vor dem Umbruch: `## Figuren malen` waren **229 Zeilen
  = 53 %**, die drei Plattformabschnitte zusammen **37 Zeilen = 9 %**. Also bringt die
  beliebte Idee („Plattform-Dokumente in die Ordner“) optisch fast nichts, das Art-Kapitel
  ist der Ballon. Umgezogen ist beides:
  - `docs/figuren-malen.md` (237 Zeilen) – das ganze Art-Kapitel, Wort für Wort, nur die
    Pfade von der Root nach `docs/` gebogen (`../art/…`, `art-schneiden.md`).
  - `windows/README.md` (53), `linux/README.md` (60), `android/README.md` (72) neu;
    `macos/README.md` (155) brauchte nichts – Entwicklungsumgebung, Bauen und Gatekeeper
    standen dort längst, das Root-README wiederholte sie nur.
  - GitHub rendert den README eines Ordners beim Hineinklicken, deshalb stehen Startbefehl,
    Buildkette, Einstellungenpfad und Eigenheiten jetzt dort, wo jemand steht, wenn er
    danach sucht. Im Root-README bleibt eine Tabelle mit vier Zeilen.
- **Zwei echte Funde beim Messen, teurer als die Struktur.** (1) **Android kam im README
  nirgends vor** – das Wort „android“ fiel kein einziges Mal (der einzige Treffer war
  `DISPLAY`, weil ich case-insensitive nach `play` gesucht hatte). Kopftext: „Läuft unter
  Windows, macOS und Linux“, Ordnerkarte: `common windows macos linux tools art docs`.
  Dabei liegen 50 Dateien Kotlin im Repo, mit Signatur, Store-Icon und fünf eigenen
  Dokumenten. (2) **Der Hase fehlte in der Figuren-Tabelle** – drei Zeilen, erster Satz
  „Pixel-Katze und inzwischen auch ein Esel“, GIF-Alttext „drei Figuren“, der Hase erst ab
  Zeile 228 im Text über Schneidekosten. Jetzt vierte Zeile mit `art/bunny/` und dem
  Hinweis, dass `tools/make_anim.py` nur schwarz/orange/esel zählt – die Animation zeigt
  ihn also weiterhin nicht, und der Alttext muss nicht lügen.
- **Farbe pro Tier jetzt auch im Bedienungstext** erwähnt (Zeile 39 sprach noch von *einer*
  Fellfarbe für die App, seit (26)/(27) gehört sie pro Tier).
- **`tools/check_links.py`** – prüft alle relativen Markdown-Links auf existierende Datei
  und existierende Überschrift (GitHub-Slug: Kleinbuchstaben, Umlaute bleiben, Leerzeichen
  → Bindestrich). 40 Links, alle grün. Nötig geworden, weil der Umbruch drei Links
  berührt: `CONTRIBUTING.md:64` (`README.md#figuren-malen` → `docs/figuren-malen.md`),
  `docs/art-schneiden.md:6` (`../README.md#briefing-für-die-grafik` →
  `figuren-malen.md#…`) und die interne Verlinkung im README. Der einzige vom Prüfer
  gemeldete Treffer ist `../../releases` – Absicht: von der Root-README-Datei aus
  aufgelöst sind das genau zwei Stufen `blob/main`, also die Releases-Seite des Repos.
- Kette unverändert grün: `compileall`, `convert_sheet.py --all --check` (alles in
  Ordnung), `tests/test_hunt.py` (sechs Prüfungen).

## 2026-12-24 (31)
- **Neues Dokument: `docs/art-schneiden.md`** – die Lehren aus dem Hasen für das nächste
  gemalte Bildblatt: Kette (Schneider mit Pillow, Konverter ohne), gehärteter Alphakanal
  statt `getbbox()`, kein Farbfernungsband im Zellinnern, Rahmenreste erst nach der
  Quantisierung, Splitter vor der Effekt-Begrenzung, Atmung in der Höhe, Prüfen auf
  Magenta mit Augen. Verlinkt aus dem README-Briefing und aus `CLAUDE.md` (dort drei
  Kurzregeln, damit der nächste Schnitt sie vor dem ersten Farbschwellen-Griff liest).
- **Mac-Build**: `macos/dist/Miezi.app` neu gebaut (11 MB, `.venv-build`, PyInstaller mit
  `PYINSTALLER_CONFIG_DIR` in den Workspace umgelenkt) und gestartet – die alte
  eingefrorene Instanz sah weder die Farbe pro Tier noch die Höhenatmung.
- **Doku**: `docs/android-app.md` beschreibt den Schlaf jetzt richtig (ein Pixel Höhe,
  gemeinsame Bildmitte, Füße auf der Unterkante; Zzz in drei Phasen). Die Posen-Übersicht
  `art/moegliche_posen.svg` zieht die neue Schlaf-Regel automatisch nach.

## 2026-12-24 (30)
- **Die Schlafregel heißt: in der Höhe atmen, nicht seitlich wandern.** Ich hatte „Schlaf:
  ein Bild" als Regel ins Briefing geschrieben – zu grob. Nachgemessen: der Esel wechselt
  bei gleicher Bildmitte (x 23) und gleicher Unterkante nur die Höhe 37 ↔ 39 Pixel, und
  *das* ist der Atemzug, den alle schön finden. Seitlich versetzte Bilder sind derselbe
  Abstand in die falsche Richtung. Regel im Briefing, in der Pose-Tabelle und in
  `sheetlib.POSES` umgestellt. (Eine frühere Messung schrieb der schwarzen Katze dasselbe
  Übel zu – drei Pixel seitlich. Stimmt nicht: ich hatte die Zellhöhe für die Bildbreite
  gehalten und damit quer durch zwei Bilder geschnitten. Sauber gemessen liegen ihre zwei
  Bilder 0,5 Pixel auseinander. Die Katze ist sauber.)

## 2026-12-24 (29)
- **README: Briefing für die Grafik** (neuer Abschnitt vor „Neue Figur aus KI-Bildern").
  Acht Punkte in der Reihenfolge der Kosten: Pixel-Art statt gemalter Vorlage (am
  endgültigen Raster arbeiten, 124 × 94 zeichnen, hart halbieren), durchgehende
  geschlossene Kontur auch um helle Fellflächen, ein Grundton, der im Tier gar nicht
  vorkommt, kein Rahmen und keine Nummern um die Posen, Herz und Zzz als eigene kleine
  Bilder, ein Schlafbild, ein Dutzend Farbtöne, Abgabe als Streifen mit echtem Alpha.
  Dazu die Messung am Hasen, damit „Kontur" nicht als Geschmack gilt. Schlaf-Zeile in
  der Pose-Tabelle auf „ein Bild reicht – die Bewegung trägt das Zzz" gestellt.

## 2026-12-24 (28)
- **README: eine Figur braucht eine durchgehende dunkle Kontur.** Steht jetzt beim
  Design-Blatt („Der Esel-Weg", Schritt 1) und in den Tipps für KI-generierte Bilder,
  auch im Vorlagen-Prompt-Satz. Grund ist der Hase: sein helles Fell liegt bei Wärme
  +0…+5 und Abstand 115…190 gegen +13…+19 und 4…9 für das Papier – zu nah, als dass
  eine Farbkregel es trennen könnte, und ohne Kontur führt der Übergang direkt ins
  Papier, also fraß die Freistellung Brust, Gesicht und Schwanz. Dazu der sichere
  zweite Weg im Text: Figuren gleich auf einen bunten, nicht cremefarbenen Grund setzen
  (reines Magenta), dann ist Freistellen eine einzige Farbabstandsfrage.

## 2026-12-24 (27)
- **Die Farbe gehört jetzt auch auf dem Desktop einem Tier.** Mac, Linux und Windows kannten
  wie Android einen Wert für die ganze App: Katze auf Blau gestellt, und der Hase war auch
  blau. `settings.json` trägt nun `colors` – ein Wörterbuch pro Figur – und `current_color()`
  holt den Wert des *gewählten* Tieres. `color` bleibt als **Spiegel** der aktuellen Figur
  stehen, damit alte Stände und das `preview()`-Kommando unverändert lesen. Der eine alte
  gemeinsame Wert wandert beim ersten Laden auf das damals gewählte Tier.
- **Kein Erbfall:** ein Tier ohne eigenen Eintrag bleibt beim Originalfell und erbt nicht das
  Blau der Katze, die man gerade verlassen hat. Das war der erste Entwurf und ist verworfen –
  genau das war ja der Fehler.
- **Geprüft, ohne Tk zu starten** (Tk wirft die Agent-Sandbox heraus, siehe CLAUDE.md): der
  Mac-Modulimport läuft durch, `load_settings` und `Pet.current_color` sind auf dem echten
  Codepfad durchgespielt – altes `#3FB4FF` wird zu `colors["schwarz"] = "#3fb4ff"`, der Hase
  bleibt `None`, zurück zur Katze wieder Blau, ein kaputter Wert wird `None`. Linux und Windows
  lassen sich auf dem Mac nicht importieren (X11, ctypes-Windows), also sind `load_settings`
  und `current_color` **wörtlich aus der Quelldatei** geholt und ausgeführt worden – gleiche
  Schritte, gleiches Ergebnis. Die Datei `windows/miezi.py` bleibt durchgängig CRLF (799
  Zeilen, keine einzige einzelne LF).

## 2026-12-24 (26)
- **Jedes Tier traegt seine eigene Farbe.** Die Fellfarbe war ein Wert fuer die ganze App:
  die Katze auf Blau gestellt, und der Hase war auch blau. Jetzt liegt sie pro Tier in den
  Prefs (`color_<id>`, `Prefs.color(c, id)` mit Default auf die gewaehlte Figur), die
  Ueberschrift der Sektion nennt das Tier – **„Fellfarbe · Hase"** – und der Farb-Mischer
  startet mit dem Wert *dieses* Tieres. Der eine alte Schluessel `color` wandert beim ersten
  Start auf das gerade gewaehlte Tier und wird geloescht (`migrateColourPerAnimal`, in
  Aktivitaet *und* Dienst: Autostart nach Neustart laeuft ohne Aktivitaet, und die Katze soll
  ihr Fell nicht nackt zeigen). Auf dem Emulator nachgeprueft: altes `color #3fb4ff` beim
  Esel wird zu `color_esel`, der Hase bleibt beim Originalfell.
- **Und man sieht es sofort.** Die Figurenkarten malen jedes Tier in seiner eigenen Farbe –
  schwarze Katze, orange Pixel-Katze, blauer Esel, grauer Hase –, ohne umschalten zu muessen.

## 2026-12-24 (25)
- **Die Startseite muss nicht mehr geschoben werden.** Bei Systemschrift 1,15 rutschte die
  Fusszeile („Einführung · Rechtliches · Info") unter den Rand – auf dem Xiaomi des Nutzers
  mit grosser Schrift ist das der normale Fall. Gemessen und gestrichen: Helden-Sprite 8 → 6
  Bildpunkte, Trennlinie 30 → 16 dp, Abschnittsabstand 22 → 14 dp, Perm-Zeilen 16 → 12 dp
  Innen- und 12 → 8 dp Aussenabstand, Primaerknopf 28 → 20 dp, Fusszeile 22 → 12 dp,
  Seitenrand unten 24 → 12 dp. Ende jetzt: bei Schrift 1,0 bei 1990, bei 1,15 bei 2110, bei
  **1,3 bei 2186 von 2400** – alles ohne Scrollen, geprüft mit `uiautomator`-Bounds vor und
  nach einem Wisch (nichts bewegt sich = nichts zu scrollen).
- **Drei Texte, die jemand beim Lesen störten.** In der Gestenliste: „sie hüpfet" → **„sie
  freut sich"**, „sie springt dir von der Hand" → **„sie springt weg"**, „Halten: Menü mit
  Etage, Größe und Schlafen" → **„Halten: einfache Einstellungen"** – die Katze tut das eine,
  und das andere ist für den ersten Blick zu viel. Der Vollbild-Schalter heisst nicht
  „Im Vollbild zurücktreten" sondern **„Bei Vollbild ausblenden"**, und sein Erklärtext
  lässt den Satz „Bleibt aus, weil heute fast alles randlos zeichnet" weg: wer es anmacht,
  merkt es schon. Englische Texte mitgezogen, Play-Langbeschreibung neu gemessen (de 2197,
  en 2025 Zeichen).
- **Nebenbei ein Schnittfehler entdeckt – am Startbild.** Neben dem sitzenden Hasen stand ein
  heller Streifen: die Flutfüllung des Schneiders startete an sechs Punkten und verglich ihre
  Toleranz gegen den Startpunkt, ein JPEG-Papier hat aber Verlauf – ganze Papierfelder blieben
  stehen. Jetzt startet die Breitensuche von **jedem Randpixel** gegen die feste Papierfarbe
  (Grenze 92, gemessen: Papier bis 59, Fell ab 240). Nebengewinn: die Figurenpalette sinkt
  von 49 auf **39 Töne**, weil die Papierreste keine Farben mehr belegt haben. Kette grün:
  `assembleDebug testDebugUnitTest assembleRelease bundleRelease lintRelease`.

## 2026-12-24 (24)
- **Der Hase ist da – vierte Figur, und er hoppelt.** `art/bunny.jpeg` (1792×2214, glatte
  Zeichnung) wird über `tools/cut_bunny.py` zur Figur: Zeilen und Zellen aus der
  Farbprojektion geschnitten, Papier per **Flutfüllung von den Zellrändern** freigestellt
  (das helle Bauchfell liegt nah an der Papierfarbe, ein Farbfilter fräße es von innen
  weg), die gestrichelten Zellrahmen über ihre Farbdistanz gelöscht (100–200, Fell erst ab
  240 – härftet zugleich die Kanten), dann **eine Palette für alle 24 Bilder** auf 49 Töne
  (pro Bild quantisiert wären es ein Zeichenvorrat-Sprengung mit 240), Alpha hart auf
  zu/off. `convert_sheet.py` daraus `common/sprites/bunny.py`: std 62×47 + 24 Effektzeilen,
  lo 31×23, Posen deckungsgleich mit dem Esel (6 Gang, 2 Sitz, 1 Blink, 2 Schlaf, 3 Sprung,
  2 Drag, vier Extras, Herz und Zzz). Herz und Zzz auf Eselhöhe statt Zellhöhe – sonst
  wächst der Effektbereich auf 49 Zeilen.
- **Gangprofil `gait` statt Laufband.** Der Hase hat keinen Gang, sondern sechs
  Hoppsprungbilder, davon zwei ohne Bodenkontakt. Die Fortbewegung war ein fester Schub
  (`x += unit` pro Tick) – damit gleitet ein Hüpfender. Neu: eine Zahl pro Laufbild,
  normalisiert auf Mittelwert 1 (`common/characters.py`), also unverändertes Tempo und
  unveränderter Laufweg. Auf dem Gerät: kauern 0,17 – abdrücken 0,6 – **fliegen 1,9** –
  fliegen 1,9 – landen 1,0 – federn 0,44; die Katze nach jedem Bild bei 3/6/9/12, der
  Hase bei 0,34/1,54/5,33/9,12. Eingetragen in linux, macos, windows und android
  (`CharacterDef.gait`, im JSON fehlend = gleichmäßig), `figur.json` schreibt es,
  `convert_sheet` prüft Länge und Vorzeichen. Der Freudenhüpfer nach dem Streicheln nutzt
  jetzt das echte Luftbild (`hop: walk3`).
- **Figurenliste kommt aus dem Manifest.** Die Einstellungen kannten drei Figuren als
  feste Liste im Code – der Hase wäre unsichtbar geblieben. Jetzt liest `MainActivity`
  `characters` aus `assets/sprites/manifest.json`, und `charName` fällt für unbekannte ids
  aufs Sprite-Label zurück, „Hase" also aus der JSON. Geprüft auf dem Emulator: vier
  Karten, Startseite sagt „Hase schläft noch.", Knopf „Hase starten", und er sitzt im Gras.
- **Nebenbei bestätigt:** der Kanal heißt auf einem Gerät mit alter Fassung jetzt
  `miezi.v2` mit `mImportance=3, mSound=null, mShowBadge=false` – der Upgrade-Pfad aus
  `cb5c642` wirkt also. Kette grün: `clean assembleDebug testDebugUnitTest assembleRelease
  bundleRelease lintRelease`, *No issues found*, Release-APK 310 KB.

## 2026-12-24 (23)
- **Android vor dem Store: das Review wird abgearbeitet.** `docs/android-review.md`
  brachte 12 Punkte für „vor dem Release" und 6 für „bald danach" – die Code-Punkte
  sind jetzt drin, **Lint läuft sauber durch** (`lintRelease`: *No issues found*).
- **Zurück-Navigation unter Android 16** (A.3-1): bei `targetSdk 36` ruft Android 16
  `onBackPressed()` nicht mehr auf – die App schloss beim System-„zurück". Neu:
  `OnBackInvokedDispatcher` (API 33+) **und** `android:enableOnBackInvokedCallback`,
  die alte Überschreibung bleibt für Android 9–12. Auf der Startseite heißt „zurück"
  jetzt wie beim Pfeil: App in den Hintergrund, Miezi bleibt.
- **Akku-Berechtigung raus** (A.3-10): `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` ist
  Play-ablehnungsgefährlich für ein Desktop-Pet. Ersetzt durch einen Erklär-Dialog mit
  zwei Sprüngen (Systemliste „Nicht optimieren" / App-Infos für Xiaomi-HyperOS).
- **Kein Herzschlag mehr** (A.3-3): der Takt schrieb jede Sekunde die Prefs-XML neu –
  rund 86 000 Schreibvorgänge am Tag. Ob die Katze lebt, steht jetzt als
  `MieziService.alive` im Speicher desselben Prozesses; `running` und `last_beat`
  sind aus den Prefs verschwunden (und damit auch aus dem Backup).
- **Sparsamer Takt** (A.3-2): Bildschirm aus → Takt steht, Bildschirm an → weiter.
  Im Sitzen und Schlafen 10 Hz statt 20 Hz (`t` zählt trotzdem in 50-ms-Einheiten,
  alle Zustandszeiten bleiben echtes Wandtempo). Bild wird nur gesetzt, wenn sich die
  Frame-Id ändert, das Fenster nur bewegt, wenn sie wirklich woanders steht.
- **Rahmen am Körper** (B.2-2): ohne laufenden Effekt endet das Overlay-Fenster an der
  Silhouette – die durchsichtige Fläche über dem Kopf schluckt keine Taps mehr.
  Dazu **„Kurz verstecken" (15 min / 1 h)** in Katzenmenü und Meldung.
- **Vollbild-Rückzug – als Schalter, standardmäßig aus** (B.3-2): sind Status- *und*
  Navigationsinset 0, tritt Miezi ab, ein 2-Sekunden-Wächter holt sie zurück (sonst
  schläft der Takt seinen eigenen Tod). Blieb aber aus, weil heute fast jede App
  randlos zeichnet und „die Katze ist einfach weg" mehr irritiert als hilft —
  Einstellungen → „Im Vollbild zurücktreten".
- **Englisch ist die Standardsprache** (B.3-3/B.3-4): `values/` = Englisch,
  `values-de/` = Deutsch. Ein französisches Handy sah vorher Deutsch. Schreibweise
  vereinheitlicht (Größe, groß, Weiß).
- **Benachrichtigung** (A.3-7): Tippen öffnet die App (`contentIntent`), der Text
  verspricht nichts mehr („läuft · tippen für Einstellungen"), und der Tiername zieht
  nach einem Figurenwechsel mit.
- **Fehler hörbar** (A.3-4): `MieziLog` – Logcat plus Ringpuffer der letzten 50
  Meldungen, aus dem Info-Dialog in die Zwischenablage für die Support-Mail. Die
  stillen `catch (_: Exception) {}` sind weg.
- **Flüssige Einstellungen** (A.3-6): `CharacterCache` hält Figuren, umgefärbte Looks
  und Vorschaubilder; die Einstellungsseite parst die 97-KB-JSONs nicht mehr bei jedem
  Tipp. Der Farb-Mischer zeigt jetzt die Katze selbst statt eines farbigen Kreises.
- **Bedienbarkeit** (B.3-5/6/8/10): Akzent auf `#8F6420` abgedunkelt (weiß darauf
  5,2:1), `contentDescription` und `isSelected` an Pfeilen, Figurenkarten und Tellern,
  graue „Aus"-Pillen für die optionalen Punkte, Insets-Padding an allen Seiten,
  Rückfrage vor dem Zähler-Reset, Gesten-Karte als vierter Onboarding-Schritt **und**
  in den Einstellungen.
- **Release-Gerüst** (A.3-8): `signingConfig` aus `keystore.properties` (nicht
  eingecheckt), R8 + Ressourcenschrumpfung an, `roundIcon` mit Monochrome-Ebene,
  `data_extraction_rules` auf die Einstellungen, `versionName 1.0.0`.

- **Signatur und Store-Bilder**: Upload-Key `android/miezi-upload.jks` mit
  `keystore.properties` (beide in `.gitignore`) – `assembleRelease` und `bundleRelease`
  liefern jetzt signiert (APK im v2-Schema, AAB mit `MIEZI-UP.RSA`). Store-Icon
  512×512 und Feature-Grafik 1024×500 (de/en) entstehen aus den echten Sprites in
  `tools/make_store_graphics.py` → `art/store/`; die Pixel-Wortmarke hat eine selbst
  gezeichnete 5×7-Schrift, weil zu dem Raster kein Fontsatz passt.
- **Play-Console-Texte** in `docs/android-play-console.md`: specialUse-Begründung de/en,
  Drehbuch fürs Funktionsvideo, Datensicherheit (mit dem ehrlichen Prüfpunkt Auto-Backup),
  IARC, Zielgruppe, Kurz- und Langbeschreibung, Versionshinweise und der Android-Absatz
  der Datenschutzerklärung. Die deutsche Kurzbeschreibung war 81 Zeichen – eines zu viel.
- **Kein Backup mehr** (A.3-8): `android:allowBackup="false"`, die Regel-Dateien
  `backup_rules.xml` und `data_extraction_rules.xml` sind fort. Die Einstellungen samt den
  Zählern bleiben damit ausschließlich auf dem Gerät – und die Datensicherheit der Play
  Console ist ohne Auslegungsfrage auszufüllen, denn „Erfassung" heißt: Daten wandern von
  einem Gerät weg. Preis: Wer das Handy wechselt, fängt bei Miezi bei null an.
- **Neues Launcher-Icon**: das sitzende orange Kätzchen mit dem Pixelherz auf Pastellmint
  (`neues_android_app_icon/cat_icon.jpeg`). `tools/make_android_icon.py` stellt es frei –
  als Flutfüllung von außen, denn das creme Fell ist vom Mint nur 44 Farbwerte entfernt,
  ein Farbfilter über das ganze Bild hätte die Brust weggefressen –, setzt es hart
  skaliert in die Adaptive-Ebenen 108 … 432 px und in die Monochrome-Ebene und legt das
  Store-Icon 512 neu auf. Die Größe ist nicht geschätzt: so lang skaliert, bis der
  weiteste bemalte Pixel die sichere Zone (66 dp von 108 dp) berührt – Herzspitze und
  Pfoten schneidet kein Launcher ab. Der Hintergrund bleibt eine Farbressource, und eine
  Maskenprobe (Kreis, Quadrat, Squircle) zeigt das Ergebnis vor jedem Gerät. Braucht
  Pillow (`pip install --user --break-system-packages pillow`).
- **Erster Lauf auf dem Emulator** (API 36, Pixel 8): Katze läuft über den Startschirm,
  das neue Icon sitzt in der Schublade, die Silhouette in der Statusleiste ist die neue
  Katze mit Herz. Zwei Funde:
  - Die Statusleiste zeigte **kein** Icon – Android zeichnet eines erst ab
    `IMPORTANCE_DEFAULT`. Der Kanal steht jetzt dort, ist aber ausdruecklich tonlos und
    ohne Launcher-Punkt (`setSound(null, null)`, `enableVibration(false)`,
    `setShowBadge(false)`): sichtbar, immer noch still. Am Gerät gepueft –
    `mImportance=3, mSound=null, mShowBadge=false`.
  - Uhr, Netz und Akku standen **weiss auf Papierton** (`#fbf6ec`), kaum zu lesen.
    `MainActivity` setzt jetzt die helle Leistenzeichnung (`APPEARANCE_LIGHT_STATUS_BARS`
    und `…_NAVIGATION_BARS`, darunter die alten `systemUiVisibility`-Flaggen fuer API 28
    und 29).
  - Ausserdem: die Ohren der Statusleisten-Silhouette lagen innerhalb des Kopfkreises und
    die Form las sich als Glocke – jetzt ragen sie 14 Einheiten ueber den Scheitel.

## 2026-12-16 (22)
- **Drittes Betriebssystem: Linux.** `linux/miezi_linux.py` portiert die Katze auf
  X11 – ohne ein einziges Zusatzpaket: Fensterform und Klick-durch-via `XShapeCombineMask`
  (ctypes gegen libX11/libXext), Flächen über EWMH (`wmctrl`/`xprop`), Monitore über
  `xrandr`, Autostart per XDG-.desktop, Einzelninstanz per `flock`. Läuft damit auch
  ohne Compositor und auf alter Hardware (getestet: antiX 26 / Debian 13, IceWM,
  Atom-Netbook mit 1,9 GB RAM).
- **Masken-Disziplin**: die Maske wird pro Frame gesetzt, aber erst nachdem Tks
  Zeichnung garantiert beim Server ist (`update_idletasks` + Roundtrip-Flush), und
  jeder Tick endet mit `XFlush` – ohne diesen Flush kam die Maske sekundenversetzt an
  („die Katze ist nur teilweise zu sehen“). Bewegung per `XMoveWindow`, weil Tk-`geometry`
  bei jedem Tick einen Resize-Formreset ausgelöst hätte. Der KEY-farbene Umriss der
  Figuren (#ff00ff) wird mit maskiert – exaktes Gegenstück zu Windows’ `-transparentcolor`.
- **Bauen**: `linux/build.sh` + `linux/Miezi.spec` (Ein-Datei-Binary, PyInstaller);
  der Release-Workflow hängt künftig `Miezi-linux-amd64.zip` an jeden Tag-Release,
  inkl. Smoke-Test auf virtuellem X-Server (`xvfb-run`).
- **Testwerkzeug**: `tools/netbook_test.sh` synct das Repo aufs Test-Netbook und fährt
  die komplette Prüfkette (compileall, Figuren, Jagd, Tk-Fenster, Compositor-Status).

## 2026-12-12 (21)
- **Pfad nach draußen**: Die README verlinkt gleich unter der Überschrift die
  übergeordnete Pikasso-Seite ([pikasso.eu.org](https://pikasso.eu.org/)); die
  Miezi-Detailseite ist zusätzlich als Website des Repositories eingetragen.
- **Menüpunkt „Info"** in beiden Apps: **Projektseite** und **GitHub** öffnen im
  Standard-Browser. Die Adressen liegen an einem Ort in `common/links.py`;
  `open_url()` nutzt auf dem Mac `/usr/bin/open` (keine Automationsabfrage, funktioniert
  in der gefrorenen .app) und sonst `webbrowser` – Fehler bleiben stumm, ein Link darf
  die Katze nie beenden.

## 2026-12-12 (20)
- **Doku zeigt, wer läuft**: `docs/figuren.gif` (alle drei Figuren laufen, sitzen mit
  wippendem Herz, schlafen mit steigendem Zzz – Schleife aus den echten Sprite-
  frames, `tools/make_anim.py`, Tempo ein Viertel = 12,8-s-Schleife) und das Standbild `docs/figuren.png`
  (`tools/make_showcase.py`) eröffnen die README; Einleitung, Fellfarben-Absatz und
  Ordnerbaum nennen den Esel jetzt selbstverständlich mit.

## 2026-12-12 (19)
- **Esel im Menü „Farbe"**: `figur.json` bekommt `"fur": "auto"` – der Konverter
  erkennt gedeckte Mitteltöne (Sättigung < 0.23, Helligkeit 0.3–0.9) als Fell;
  Mähne, Hufe, Ohren und Schnauze bleiben, die Schattierung folgt der relativen
  Helligkeit. `recolor()` wählt den Grundton-Fallback, falls `std`- und `lo`-Palette
  verschiedene Schlüssel haben.

## 2026-12-11 (18)
- **Neue Figur „Esel"** (`art/esel/`): ein selbst generierter Pixelart-Asset-Satz im
  Raster der Katzen (62×47): 6 Frame Laufzyklus, Sitzen mit Blickwechsel, Blinzeln,
  Schlafen (liegend, atmend), Sprung, Tragen, Herz und Zzz – plus vier Einlagen
  (Gähnen, Putzen, Strecken, Umdrehen). Herz/Zzz auf Katzenformat gebracht,
  Alpha-Kanten gehärtet, Laufbilder bodenbündig ausgerichtet; im Menü **Figur → Esel**.
- `tools/extract_sheet.py`: gewinnt Frames aus einem Bildblatt (Zeilen = Posen) und
  baut daraus die Streifen (Flutfüllen, Rand-Erosion, Komponentenbereinigung) –
  nützlich, wenn künftige Asset-Blätter noch nicht zellengerecht geliefert werden.
- `tools/pixelize.py` (KI-Bild -> Pixelraster), `tools/comfy_run.py` (ComfyUI-API)
  und zwei Workflow-JSONs unter `tools/workflows/` als Werkzeugkiste für neue Figuren.

## 2026-12-11 (17)
- **Maus-Jagd**: Die Katze bemerkt den Mauszeiger. Im Sitzen dreht sie sich zu
  ihm, wenn er in Reichweite liegt; liegt er eine Weile still neben ihr, läuft
  sie zu seiner Stelle und macht am Ziel einen kleinen Sprung; fährt die Maus
  schnell über sie hinweg, weicht sie erschrocken aus und schaut weg. Danach
  Pause (Cooldown), damit es nicht nervt. Rechtsklick → **Maus-Jagd** schaltet
  es ab (bleibt in `settings.json` gespeichert). Logik gemeinsam in
  `common/hunt.py`, in beiden Plattformen gleich eingebunden; Tests in
  `tests/test_hunt.py` (laufen ohne GUI, auch im CI).
- **CI** (`.github/workflows/ci.yml`): Jeder Push auf `main` und jeder PR
  prüft Syntax (`compileall`), alle Bildstreifen in `art/`
  (`convert_sheet.py --all --check`) und die Jagd-Logik. Die Bauten bleiben
  beim Tag-Push in `release.yml`.

## 2026-12-11 (16)
- `.gitignore`: `CLAUDE.md` und `.claude/` (lokale Anweisungen und Einstellungen
  für Claude Code) kommen nicht ins Repo.

## 2026-12-08 (15)
- Neues Format für Figuren: ein Ordner `art/<figur>/` mit einer PNG-Datei pro
  Pose (`walk.png`, `sit.png`, …, `fx_heart.png`, `extra_<name>.png`, alle
  Bilder in einer Reihe) und `figur.json`. Lässt sich direkt in Piskel als
  Spritesheet öffnen und speichern, kein vergrößertes 4×4-Raster mehr.
  Quelle der schwarzen Katze ist jetzt `art/schwarz/`; `common/sprites/schwarz.py`
  ist daraus pixelgleich neu erzeugt (nur die Kopfzeile ändert sich).
- `tools/convert_sheet.py` neu: liest Figuren-Ordner (`art/schwarz`, `--all`),
  `--check` prüft nur. Meldet alle Probleme auf einmal mit Datei und
  Bildnummer: falsche Höhe/Breite, leere Bilder, fehlende Pflichtdateien,
  Magenta, Einlagen-Ablauf mit nicht vorhandenen Bildern (FEHLER, Abbruch);
  halbdurchsichtige Pixel, unbekannte Dateinamen, schwebende Füße, ungewöhnliche
  Bildanzahl (Hinweis). Das alte Ein-Bild-Sheet geht weiter und warnt jetzt
  bei Pixeln außerhalb des Rasters.
- Pflicht/optional und Bildanzahl stehen an einer Stelle (`POSES` in
  `tools/sheetlib.py`); daraus zeichnet `tools/make_overview.py` die Übersicht
  `art/moegliche_posen.svg`, die im README eingebunden ist.
- `tools/make_strips.py`: zerlegt eine fertige Figur in Bildstreifen
  (Startpunkt für neue Tiere).
- `windows\build.cmd` und `macos/build.sh` wandeln vor dem Bauen alle Figuren
  um und zeichnen Übersicht und Icon neu; ein FEHLER bricht den Build ab.
- Archiviert: KI-Bild nach `art/archiv/`, `convert_black_cat.py` nach
  `tools/archiv/` (schreibt nur noch dorthin). Entfernt: `art/vorlage_katze.png`,
  `.json`, `_raster.png` und `tools/make_template.py`.
- README: neuer Abschnitt „Figuren malen“ mit Piskel-Anleitung am Beispiel der
  schwarzen Katze; CONTRIBUTING und PR-Vorlage angepasst.

## 2026-12-08 (14)
- Schwarze Katze nachbearbeitet: „Putzen“, Bild 2 hat jetzt einen Schwanz.
  Quelle ist ab jetzt `art/vorlage_katze.png`;
  `common/sprites/schwarz.py` wird mit `tools/convert_sheet.py` daraus erzeugt
  (vorher `tools/convert_black_cat.py` aus dem KI-Sheet). Dabei ändern sich die
  internen Bildnamen (`sit1` statt `idle1`, `putzen2` statt `groom2`, Satz
  `std` statt `hi`), Verhalten und Menü bleiben gleich.
- `art/vorlage_katze.json`: Name „Schwarze Katze“, Reihenfolge 1, Randfarbe
  `"rim": "#5a5363"` – so bekommt auch „Klein“ (halbe Auflösung) wieder einen
  sauberen Rand, der beim Umfärben zur dunklen Kontur wird.
- Mittel/Groß sind bis auf den Schwanz pixelgleich zur bisherigen Katze. „Klein“
  wird jetzt aus dem großen Bild halbiert statt direkt aus dem KI-Sheet; die
  Bilder weichen dort leicht ab, das Herz ist eine Zeile niedriger.
- `tools/make_icon.py` und `tools/make_template.py` lesen Satz und Sitzbild aus
  `CHARACTER`, statt `hi`/`idle1` fest zu erwarten; `make_template.py` behält die
  Randfarbe der JSON. Das Programm-Icon (Sitzpose) bleibt unverändert.
- `convert_black_cat.py` und `make_template.py` warnen im Kopf, dass sie die
  Nachbearbeitung überschreiben würden; README entsprechend ergänzt.

## 2026-11-24 (13)
- macOS: Rechtsklick öffnet das Menü wieder – Tcl/Tk 9 hat die Knöpfe auf dem Mac
  vereinheitlicht (TIP #474: rechts ist jetzt Button 3, vorher Button 2). Beide
  Knöpfe sind jetzt gebunden, außerdem weiterhin Ctrl+Linksklick. Mit der
  Magic Mouse funktioniert der Rechtsklick (Sekundärklick) damit direkt.

## 2026-11-24 (12)
- Neues Menü **Farbe** (Windows und macOS): feste Fellfarben (Original, Grau,
  Rot, Creme, Weiss, Blaugrau, Braun) und „Eigene Farbe …“ über den
  Farbwähler von tkinter. Gespeichert als `"color"` in `settings.json`
  (`null` = Original), beim Laden geprüft.
- `common/characters.py`: `recolor()` färbt nur die Palette um. Figuren mit
  `"fur"` im `CHARACTER` (orange Katze) bekommen die Zielfarbe mit der
  relativen Helligkeit ihrer Fellfarben. Dunkle Figuren ohne Farbnamen
  (schwarze Katze) bekommen einen Helligkeitsverlauf der Zielfarbe; der helle
  Rand wird zur dunklen Kontur, dunkle Pixel neben den Augen bleiben als
  Pupillen dunkel. Andere Figuren: Menü ausgegraut.
- `tools/gen_cat_sprites.py` schreibt `"fur"` für die orange Katze,
  `common/sprites/orange.py` neu erzeugt (nur dieses Feld neu).
- `--preview` nimmt eine Farbe als optionales viertes Argument.

## 2026-11-24 (11)
- `error.log` wird gedrosselt: dieselbe Meldung höchstens einmal pro Minute,
  mit Zähler der unterdrückten Wiederholungen. Vorher schrieb ein dauerhafter
  Fehler in der Tick-Schleife alle 50 ms eine Zeile. Über 512 KB wird die
  Datei nach `error.log.1` verschoben (Windows und macOS).
- `settings.json` wird beim Laden geprüft: ungültige Werte für `mode`,
  `monitor`, `size` und `char` (falscher Typ, negativer Monitor, unbekannte
  Größe) fallen auf den Standard zurück, statt die Katze bei jedem Takt
  scheitern zu lassen.

## 2026-11-24 (10)
- Release-Workflow `.github/workflows/release.yml`: ein Tag (`v1.0.0`) genügt –
  GitHub-Runner bauen `windows/build.cmd` (EXE) und `macos/build.sh`
  (App, als ZIP via `ditto`) und hängen die Dateien an den GitHub-Release.
  Hinweis auf SmartScreen/Gatekeeper im Release-Text.
- macOS-Jobs laufen auf `macos-latest` (die Images macos-13/14 hat GitHub
  retiret); ein reiner Intel-Job entfällt, da GitHub keine Intel-macOS-Runner
  mehr anbietet – Intel-Macs nutzen die Quelltext-Bauanleitung.
- README um Abschnitt „Fertige Programme (Releases)“ ergänzt.

## 2026-11-24 (9)
- Neue Programm-Icons: `tools/make_icon.py` rendert die Sitzpose der schwarzen
  Katze aus `common/sprites/schwarz.py` und schreibt `art/miezi.ico`
  (Windows: 16/24/32/48 als BMP + 256 px PNG) und `art/miezi.icns`
  (macOS: 16–1024 px, PNG-Einträge) – nur Standardbibliothek.
- `windows/build.cmd` und `macos/build.sh` erzeugen die Icons vor jedem Build
  neu; `Miezi.spec` bindet die `.icns` in die App ein, PyInstaller die `.ico`
  in die EXE. (Die laufenden Fenster sind `overrideredirect`, deshalb gibt es
  kein laufzeitabhängiges Taskleisten-Icon – das Icon gehört zur Datei.)

## 2026-11-24 (8)
- Für GitHub vorbereitet: Git-Historie neu aufgebaut (frisches Repository
  ohne die alte Historie), MIT-Lizenz ergänzt.
- Doku für Mitarbeit: `CONTRIBUTING.md` (Regeln inkl. „kein PR ohne
  freigegebenes Issue“, keine Antwortpflicht), PR- und Issue-Vorlagen unter
  `.github/`, `CODE_OF_CONDUCT.md`, `SECURITY.md`.
- Workflow `stale.yml`: inaktive Issues (30 + 14 Tage) und PRs (21 + 14
  Tage) werden automatisch mit Standardtext geschlossen – der Maintainer muss
  dafür nicht antworten.
- README um „Mitwirken“ und „Lizenz“ ergänzt; `.gitignore` um
  System-/Editor-Reste (`.DS_Store`, `Thumbs.db`, …) erweitert.

## 2026-11-23 (7)
- macOS: Safari ist der Standard-Browser; der Menüpunkt „Browser“ stellt auf Safari,
  Chrome oder Edge um, `MIEZI_BROWSER` ergänzt andere. Im echten macOS-Vollbild bleibt
  die Katze unsichtbar (macOS lässt ein normales App-Fenster nicht in den Safari-Space);
  in einem maximierten Safari-Fenster läuft sie oben in der Tab-Leiste.
- macOS: Die Frames gehen über einen Core-Animation-Layer (CGImage, straight Alpha)
  statt über das Tk-Label – kein schwarzer Kasten und keine überlagerten Einzelbilder
  mehr. Bei Fehlern fällt sie sichtbar aufs Label zurück.
- macOS: Layer-Rahmen wird pro Frame gesetzt, Bilddaten liegen in CFData (sichere
  Lebensdauer), `CGImageCreate`-Fehler werden geloggt statt still ein leeres Bild zu setzen.

## 2026-11-23 (6)
- macOS-Version umgesetzt: `macos/miezi_mac.py` läuft wie die Windows-Version (Edge-Kante,
  Monitor-Modus, Streicheln, Ziehen, Menü) – Quartz für Fenster-/Bildschirm-Erkennung,
  echte Alpha-Bilder statt KEY-Farbe, Rechtsklick = Button 2, Autostart über LaunchAgent,
  Einzel-Instanz über flock-Sperrdatei. `windows/miezi.py` bleibt unberührt.
- `macos/build.sh` + `macos/Miezi.spec` bauen `macos/dist/Miezi.app` (LSUIElement, kein
  Dock-Symbol; beim Quelltext-Start erledigt setActivationPolicy das).
- `common/characters.py`: `grid_to_photo(..., transparent=None)` jetzt ein einziger
  put-Aufruf statt Schleife pro Pixel (leere Felder lässt Tk unverändert = durchsichtig).
- `MIEZI_BROWSER=<App-Name>` stellt die Kanten-Erkennung auf einen anderen Browser um
  (Test ohne installiertes Edge).
- READMEs und CHANGELOG angepasst.

## 2026-11-23 (5)
- Neuer Ordneraufbau: `common/` (plattformunabhängig: Figuren, Bild-Zusammenbau),
  `windows/` (App + build.cmd, die EXE liegt jetzt in `windows\Miezi.exe`), `macos/` (Plan für
  die Mac-Version), `art/` (Sheets), `tools/`.
- Figuren sind eigene Module in `common/sprites/` und werden über `__init__.py` (von den
  Werkzeugen gepflegt) automatisch ins Menü übernommen – kein Code-Eingriff für neue Tiere.
- Vorlage `art/vorlage_katze.png` (+ `.json`, + Ansicht mit Raster) und allgemeiner Konverter
  `tools/convert_sheet.py`; Probe: Vorlage → Konverter ergibt bitgenau die schwarze Katze.
- README.md mit Anleitung „Neues Tier einbinden“, macos/README.md mit Portierungsplan.
- Schwarze Katze: Kopf aller Lauf- und Sitzbilder jetzt exakt in derselben Spalte (vorher
  wackelte er durch Rundung bei einigen Bildern um 1 Pixel).
- Autostart-Eintrag zieht beim ersten Start der verschobenen EXE automatisch mit um.

## 2026-11-23 (4)
- Schwarze Katze ist jetzt die Standardfigur.
- Menüpunkt „Mit Windows starten“: Eintrag unter HKCU\…\Run (nur eigener Benutzer,
  keine Adminrechte). Wird die EXE verschoben, zieht der Eintrag beim nächsten Start mit.

## 2026-11-23 (3)
- Zweite Figur „Schwarze Katze“ (Rechtsklick → Figur), aus einem KI-generierten Spritesheet:
  6 Laufbilder, Sitzen mit Umherschauen und Blinzeln, atmendes Schlafen, Sprung (3 Bilder)
  beim Hinhüpfen, 2 Bilder beim Herumziehen.
- Beim Sitzen gelegentliche Einlagen: Putzen, Strecken, Gähnen, Umdrehen.
- Größen der schwarzen Katze: Klein 31 px (eigene halbe Auflösung), Mittel 62 px, Groß 124 px.
- Aufgehellte Kontur, damit sie auf dunklem Edge-Design sichtbar bleibt.
- tools/convert_black_cat.py rechnet das Sheet auf sein Pixelraster herunter, richtet die
  Bilder am Kopf aus und erzeugt black_cat_sprites.py (nur Standardbibliothek).
- Orange Katze unverändert.

## 2026-11-23 (2)
- Katze in doppelter Auflösung (40x26-Raster statt 20x13): Schattierung, Glanzkanten,
  grüne Augen mit Lichtpunkt, Wangen, weißer Brustlatz und Pfoten.
- Laufzyklus mit 4 statt 2 Bildern, atmende Schlafanimation, größere Herz-/Zzz-Effekte.
- Sprites werden von tools/gen_cat_sprites.py aus Grundformen erzeugt (cat_sprites.py).
- Größen jetzt Klein/Mittel/Groß = 40/80/120 px Breite (bei 100 % Skalierung).
- Claude-Krabbe und Figurenmenü entfernt.
- build.ps1 durch build.cmd ersetzt (PowerShell-Skripte sind per Richtlinie gesperrt);
  die EXE landet jetzt direkt im Projektordner.

## 2026-11-23
- Erste Version: Desktop-Pet „Miezi“ (Python/tkinter, Pixel-Katze 20 px Raster).
- Modi: läuft oben auf dem Edge-Fenster oder auf der Taskleiste eines gewählten Monitors;
  ohne Edge-Fenster wartet sie auf dem zweiten Monitor.
- Zweite Figur „Claude-Krabbe“ wählbar.
- build.ps1 baut eine eigenständige Miezi.exe (PyInstaller, kein Python nötig).
