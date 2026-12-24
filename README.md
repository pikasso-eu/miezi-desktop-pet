# Miezi – Desktop-Pet

Eine kleine Pixel-Katze – und inzwischen drei weitere Tiere –, die oben auf dem
Browser-Fenster (Windows: Edge, macOS: Safari/Chrome/Edge) oder auf der Taskleiste
eines Monitors herumläuft, sich putzt, schläft und sich streicheln lässt. Auf dem Desktop
**Python + tkinter**, auf dem Handy **Kotlin**. Läuft unter **Windows**, **macOS** und
**Linux** (macOS braucht zusätzlich pyobjc für Fenstererkennung und Rendering, siehe
[macos/README.md](macos/README.md); Linux braucht gar nichts zusätzlich – die X11-Anbindung
läuft über `ctypes` aus der Standardbibliothek) und als eigene App auf
**Android** ([android/README.md](android/README.md)).

> 🌐 **Alle Projekte von Dirk Varnholt – und damit auch Miezi – stehen auf
> [pikasso.eu.org](https://pikasso.eu.org/)**. Die Projektseite zu Miezi liegt darunter
> und ist zusätzlich als Website dieses Repositories eingetragen; im Rechtsklick-Menü der
> App führt **Info → Projektseite** direkt dahin (daneben **Info → GitHub**).

## Figuren

![Schwarze Katze, orange Katze und Esel – laufen, sitzen, schlafen](docs/figuren.gif)

| Figur | Quelle | Besonderes |
|---|---|---|
| **Schwarze Katze** | `art/schwarz/` | Standardfigur; gelbe Augen, rosa Innenohren |
| **Orange Katze** | `art/orange/` | aus Grundformen erzeugt (`tools/gen_cat_sprites.py`) |
| **Esel** | `art/esel/` | KI-gearbeiteter Pixelart-Satz; vier Einlagen: Gähnen, Putzen, Strecken, Umdrehen |
| **Hase** | `art/bunny/` (aus `art/bunny.jpeg` geschnitten) | hoppelt statt zu gehen – sein Gangprofil `gait` trägt zwei Bilder ohne Bodenkontakt |

Die Animation oben zeigt die drei ersten Figuren; der Hase ist in `docs/figuren.gif` noch
nicht enthalten (`tools/make_anim.py` zählt `schwarz`, `orange`, `esel`).

Alle Figuren kennen die Posen aus der Übersicht
[art/moegliche_posen.svg](art/moegliche_posen.svg) – Laufen, Sitzen, Schlafen, Blinzeln,
Hüpfen, Tragen, Herz und Zzz. Umgeschaltet wird im Rechtsklick-Menü unter **Figur**.

## Bedienung

| Aktion | Wirkung |
|---|---|
| Linksklick | streicheln (Herz, kleiner Hüpfer) |
| Ziehen | hochheben und absetzen – sie hüpft danach zurück auf ihren Platz |
| Maus in ihrer Nähe | sie schaut den Zeiger an; liegt er eine Weile still neben ihr, läuft sie zu ihm und hüpft am Ziel; bei schnellen Bewegungen über ihr hinweg weicht sie erschrocken aus (abschaltbar: Rechtsklick → **Maus-Jagd**) |
| Rechtsklick | Menü: Browser-Modus (Windows: Edge; macOS: Safari/Chrome/Edge; Linux: Standard-Browser) oder Monitor, **Figur**, **Farbe**, Größe, Schlafen legen, **Maus-Jagd**, **Autostart**, **Info** (Projektseite, GitHub), Beenden |

Unter **Farbe** gibt es feste Fellfarben (Original, Grau, Rot, Creme, Weiß, Blaugrau,
Braun) und „Eigene Farbe …“ mit Farbwähler. Die Fellfarbe gehört **pro Tier** – die Katze
kann blau sein und der Hase bleibt beim Originalfell. Augen, Nase, Herz und Zzz behalten
ihre Farbe. Umfärben lassen sich Figuren mit benannten Fellfarben (`"fur"` im
`CHARACTER`, z. B. die orange Katze), überwiegend dunkle Figuren wie die schwarze
Katze – und Figuren mit `"fur": "auto"`, bei denen der Konverter die Felltöne selbst
erkennt (so beim Esel). Nur Figuren ohne erkennbares Fell wäre der Menüpunkt ausgegraut.

Im Browser-Modus läuft sie auf der Oberkante des vordersten Browser-Fensters (bei
maximiertem Fenster in der Tab-Leiste, die Fensterknöpfe bleiben frei). Unter Windows
ist das Edge, unter macOS standardmäßig Safari (Menü „Browser“ für Chrome/Edge). Ohne
Browser-Fenster wartet sie auf dem zweiten Monitor. Unter Windows versteckt sie sich bei
Vollbild (Video, F11); unter macOS bleibt sie im echten Vollbild-Space unsichtbar (macOS
lässt normale App-Fenster dort nicht über Safari), in einem **maximierten** Safari-Fenster
läuft sie sichtbar in der Tab-Leiste – die Technik dazu in
[macos/README.md](macos/README.md#so-funktioniert-es-jetzt).
Einstellungen: `%APPDATA%\Miezi\settings.json`, `~/Library/Application Support/Miezi/settings.json`
bzw. `~/.config/Miezi/settings.json`, Fehlerprotokoll: jeweils `error.log` daneben.

## Ordner

```
common/              plattformunabhängig (Windows, macOS und Linux)
  characters.py      Figuren laden, Einzelbilder zusammensetzen (Spiegeln, Herz, Zzz)
  links.py           Adressen von Projektseite und GitHub + „im Browser öffnen" fürs Menü
  sprites/           eine Datei pro Figur (erzeugt von tools/), __init__.py = Verzeichnis
windows/
  miezi.py           die App für Windows (Fenster, Edge-Erkennung, Autostart über Win32)
  build.cmd          baut windows\Miezi.exe
  README.md          Starten, Bauen, Modi, SmartScreen
macos/
  miezi_mac.py       die App für macOS (Quartz für Fenster, LaunchAgent für Autostart)
  build.sh + Miezi.spec  baut macos/dist/Miezi.app (ohne Dock-Symbol)
  README.md          Verhalten, Technik (Core-Animation-Layer), Vollbild-Grenze, Gatekeeper
linux/
  miezi_linux.py     die App für Linux (X11 per ctypes: XShape-Masken, EWMH-Flächen, XDG-Autostart)
  build.sh + Miezi.spec  baut linux/dist/Miezi (Ein-Datei-Binary)
  README.md          X11-Technik, Compositor-los, Netbook-Test
android/             eigene App für Android in Kotlin – siehe android/README.md
tools/               Werkzeuge, die Sprites erzeugen (laufen nur beim Entwickeln)
  convert_sheet.py   Figuren-Ordner art/<figur>/ -> common/sprites/<figur>.py (prüft und meldet Fehler)
  make_overview.py   zeichnet art/moegliche_posen.svg (Übersicht aller Posen)
  make_strips.py     umgekehrt: vorhandene Figur -> Bildstreifen in art/<figur>/ (Startpunkt für neue Tiere)
  gen_cat_sprites.py orange Katze aus Grundformen
  make_showcase.py   zeichnet docs/figuren.png (Standbild aller drei Figuren)
  make_anim.py       erzeugt docs/figuren.gif (die drei Figuren laufen, sitzen, schlafen)
  extract_sheet.py   Bildblatt (Zeilen = Posen) -> Streifen für art/<figur>/
  cut_bunny.py       gemaltes JPEG (art/bunny.jpeg) -> Streifen in art/bunny/
  pixelize.py        ein KI-Bild -> Pixelraster in Zellengröße
  comfy_run.py       ComfyUI (Desktop) über die API ansteuern
  workflows/         SDXL-Design-Workflows für Figuren-Studien
  make_icon.py       Programm-Icons aus der Sitzpose der schwarzen Katze
  make_android_icon.py  Android-Icon: art/archiv/cat_icon.jpeg -> Adaptive-Ebenen und Store-Icon
  export_sprites_android.py  common/sprites/*.py -> assets/sprites/*.json für Kotlin
  check_links.py     prüft alle relativen Markdown-Links (Datei und Überschrift)
  sheetlib.py        gemeinsame Helfer (PNG lesen/schreiben, Farben, Posen-Liste, Figuren-Verzeichnis)
  archiv/            convert_black_cat.py – so entstand die Katze einmal aus dem KI-Bild (nur noch Muster)
art/
  schwarz/ orange/ esel/ bunny/   ein PNG-Streifen pro Pose + figur.json
  moegliche_posen.svg  Übersicht: welche Posen es gibt, Pflicht/optional, wie viele Bilder
  archiv/            die Vorlagen, aus denen Figuren wurden: schwarze_katze_ki_sheet.png, cat_icon.jpeg
  store/             Store-Icon und Feature-Grafiken (tools/make_store_graphics.py)
  miezi.ico / miezi.icns   Programm-Icons für EXE und App (von tools/make_icon.py erzeugt)
docs/                Lange Texte (figuren-malen.md, art-schneiden.md, android-*.md)
                     und Bilder für die Doku (figuren.gif, figuren.png)
```

So hängt es zusammen:

```
art/<figur>/*.png + figur.json ──tools/convert_sheet.py──▶ common/sprites/<figur>.py ──▶ App / EXE
                                                        └──tools/export_sprites_android.py──▶ Android-App
```

`windows\build.cmd`, `macos/build.sh` bzw. `linux/build.sh` erledigen alles in einem Schritt:
Figuren umwandeln (bei Fehlern im Bild bricht der Build ab), Übersicht und Programm-Icon
neu zeichnen, EXE/App bauen. Wie man eine Figur ändert oder neu anlegt, steht in
[docs/figuren-malen.md](docs/figuren-malen.md).

Das Programm-Icon zeigt das erste Sitzbild (`sit.png`, Bild 1); eine andere Pose:
`python tools\make_icon.py --frame putzen2`.

Die App braucht zur Laufzeit nur `common/` und ihren Plattformordner – keine PNGs.

## Starten und bauen

| Plattform | aus dem Quelltext | Build | Details |
|---|---|---|---|
| **Windows** | `python windows\miezi.py` | `windows\build.cmd` → `windows\Miezi.exe` | [windows/README.md](windows/README.md) |
| **macOS** | `.venv/bin/python macos/miezi_mac.py` | `macos/build.sh` → `macos/dist/Miezi.app` | [macos/README.md](macos/README.md) |
| **Linux** | `python3 linux/miezi_linux.py` | `linux/build.sh` → `linux/dist/Miezi` | [linux/README.md](linux/README.md) |
| **Android** | – | `android/gradlew assembleDebug` | [android/README.md](android/README.md) |

Jede Versionsnummer direkt aus dem Quelltext starten und ein Vorschaubild einiger Posen
erzeugen (`--preview bild.png schwarz mittel [#fellfarbe]`) steht im jeweiligen
Ordner-README.

## Fertige Programme (Releases)

Fertige Builds gibt es auf der [Releases-Seite](../../releases): `Miezi.exe`
(Windows), `Miezi-macOS-arm64.zip` (Apple Silicon; Intel-Macs bauen nach
der Anleitung oben – GitHub stellt keine Intel-macOS-Runner mehr bereit) und
`Miezi-linux-amd64.zip` (x86-64, gebaut auf Ubuntu 22.04 – läuft ab Debian 12 /
Ubuntu 22.04, sogar auf CPUs ohne SSE4.2; noch ältere Systeme bauen
nach der Anleitung oben). Eine
neue Version erscheint von allein, sobald ein Versions-Tag gepusht wird – die
GitHub-Runner bauen auf echten Windows-, Mac- und Linux-Systemen mit denselben
Skripten wie oben:

```
git tag v1.0.0
git push origin v1.0.0        # → Actions bauen EXE + ZIPs und hängen sie an den Release
```

Vor jedem Push und Pull Request prüft die CI (`.github/workflows/ci.yml`)
Syntax, alle Bildstreifen in `art/` (`convert_sheet.py --all --check`) und die
Jagd-Logik (`tests/test_hunt.py`) – auf jedem Betriebssystem. Android baut sie nicht;
Gradle läuft lokal (`android/README.md`).

Die Dateien sind **unsigniert**: Windows-SmartScreen und macOS-Gatekeeper
zeigen beim ersten Start einen Warnhinweis (Windows: „Weitere Informationen →
Trotzdem ausführen“, macOS: Rechtsklick → Öffnen). Das ist bei Projekten
ohne Zertifikat normal und im Release-Text dokumentiert.

## Figuren malen

Ausführlich in **[docs/figuren-malen.md](docs/figuren-malen.md)** – in der Reihenfolge der
Kosten: welche Posen Pflicht sind, die Regeln an die Streifen, das
[Briefing für die Grafik](docs/figuren-malen.md#briefing-für-die-grafik), der Esel-Weg von
der Vorlage zum Satz Streifen, eine Pose in Piskel ändern, ein neues Tier anlegen, und die
`figur.json` Feld für Feld.

Kurz: jede Figur ist ein Ordner in `art/`, **pro Pose eine PNG** mit allen Bildern dieser
Pose in einer Reihe, dazu `figur.json`. Geprüft wird mit
`python tools/convert_sheet.py art/<figur> --check`, das meldet jeden Verstoß mit
Dateiname und Bildnummer. Ist die Vorlage ein gemaltes Blatt statt Pixel-Art, vor dem
ersten Griff in Farbschwellen [docs/art-schneiden.md](docs/art-schneiden.md) lesen.

## Mitwirken

Fehlerberichte und neue Tiere sind willkommen. **Bitte vorher
[CONTRIBUTING.md](CONTRIBUTING.md) lesen.** Die wichtigste Regel in Kurzform:

> **Kein Pull Request ohne vorher freigegebenes Issue.** PRs ohne Issue
> können ohne Kommentar geschlossen werden. Auf Issues und PRs wird nach
> Möglichkeit geantwortet – eine Antwort ist nicht zugesagt, und Schweigen
> ist keine Einladung zum Pingen. Inaktive Beiträge werden nach einer Frist
> automatisch geschlossen.

## Lizenz

[MIT](LICENSE) © 2026 Dirk Varnholt. Sicherheitslücken bitte vertraulich
melden, siehe [SECURITY.md](SECURITY.md).
