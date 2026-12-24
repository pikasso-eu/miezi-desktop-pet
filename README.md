# Miezi – Desktop-Pet

Eine kleine Pixel-Katze – und inzwischen auch ein Esel –, die oben auf dem
Browser-Fenster (Windows: Edge, macOS: Safari/Chrome/Edge) oder auf der Taskleiste
eines Monitors herumläuft, sich putzt, schläft und sich streicheln lässt.
Python + tkinter. Läuft unter **Windows**, **macOS** und **Linux** (macOS braucht
zusätzlich pyobjc für Fenstererkennung und Rendering, siehe [macos/README.md](macos/README.md);
Linux braucht gar nichts zusätzlich – die X11-Anbindung läuft über `ctypes` aus der
Standardbibliothek).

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
Braun) und „Eigene Farbe …“ mit Farbwähler. Augen, Nase, Herz und Zzz behalten ihre
Farbe. Umfärben lassen sich Figuren mit benannten Fellfarben (`"fur"` im
`CHARACTER`, z. B. die orange Katze), überwiegend dunkle Figuren wie die schwarze
Katze – und Figuren mit `"fur": "auto"`, bei denen der Konverter die Felltöne selbst
erkennt (so beim Esel). Nur Figuren ohne erkennbares Fell wäre der Menüpunkt ausgegraut.

Im Browser-Modus läuft sie auf der Oberkante des vordersten Browser-Fensters (bei
maximiertem Fenster in der Tab-Leiste, die Fensterknöpfe bleiben frei). Unter Windows
ist das Edge, unter macOS standardmäßig Safari (Menü „Browser“ für Chrome/Edge). Ohne
Browser-Fenster wartet sie auf dem zweiten Monitor. Unter Windows versteckt sie sich bei
Vollbild (Video, F11); unter macOS bleibt sie im echten Vollbild-Space unsichtbar (macOS
lässt normale App-Fenster dort nicht über Safari), in einem maximierten Safari-Fenster
läuft sie oben in der Tab-Leiste.
Einstellungen: `%APPDATA%\Miezi\settings.json` bzw. `~/Library/Application Support/Miezi/settings.json`,
Fehlerprotokoll: jeweils `error.log` daneben.

Unter macOS ist Safari der Standard; das Menü **Browser** stellt auf Chrome/Edge um.
Die Katze zeichnet dort über einen Core-Animation-Layer (Tk 9 kann keine transparenten
Fenster mit Alpha-Bildern). Im echten macOS-Vollbild bleibt sie unsichtbar, weil macOS
ein normales App-Fenster nicht in den Safari-Space lässt; in einem **maximierten**
Safari-Fenster läuft sie sichtbar in der Tab-Leiste. Details und die Technik stehen in
[macos/README.md](macos/README.md#so-funktioniert-es-jetzt).

## Ordner

```
common/              plattformunabhängig (Windows, macOS und Linux)
  characters.py      Figuren laden, Einzelbilder zusammensetzen (Spiegeln, Herz, Zzz)
  links.py           Adressen von Projektseite und GitHub + „im Browser öffnen" fürs Menü
  sprites/           eine Datei pro Figur (erzeugt von tools/), __init__.py = Verzeichnis
windows/
  miezi.py           die App für Windows (Fenster, Edge-Erkennung, Autostart über Win32)
  build.cmd          baut windows\Miezi.exe
macos/
  miezi_mac.py       die App für macOS (Quartz für Fenster, LaunchAgent für Autostart)
  build.sh + Miezi.spec  baut macos/dist/Miezi.app (ohne Dock-Symbol)
linux/
  miezi_linux.py     die App für Linux (X11 per ctypes: XShape-Masken, EWMH-Flächen, XDG-Autostart)
  build.sh + Miezi.spec  baut linux/dist/Miezi (Ein-Datei-Binary)
tools/               Werkzeuge, die Sprites erzeugen (laufen nur beim Entwickeln)
  convert_sheet.py   Figuren-Ordner art/<figur>/ -> common/sprites/<figur>.py (prüft und meldet Fehler)
  make_overview.py   zeichnet art/moegliche_posen.svg (Übersicht aller Posen)
  make_strips.py     umgekehrt: vorhandene Figur -> Bildstreifen in art/<figur>/ (Startpunkt für neue Tiere)
  gen_cat_sprites.py orange Katze aus Grundformen
  make_showcase.py   zeichnet docs/figuren.png (Standbild aller drei Figuren)
  make_anim.py       erzeugt docs/figuren.gif (die drei Figuren laufen, sitzen, schlafen)
  extract_sheet.py   Bildblatt (Zeilen = Posen) -> Streifen für art/<figur>/
  pixelize.py        ein KI-Bild -> Pixelraster in Zellengröße
  comfy_run.py       ComfyUI (Desktop) über die API ansteuern
  workflows/         SDXL-Design-Workflows für Figuren-Studien
  make_icon.py       Programm-Icons aus der Sitzpose der schwarzen Katze
  sheetlib.py        gemeinsame Helfer (PNG lesen/schreiben, Farben, Posen-Liste, Figuren-Verzeichnis)
  archiv/            convert_black_cat.py – so entstand die Katze einmal aus dem KI-Bild (nur noch Muster)
art/
  schwarz/           Quelle der schwarzen Katze: ein PNG-Streifen pro Pose + figur.json
  orange/            orange Katze – ebenso aufgebaut
  esel/              Esel – KI-Pixelart-Satz, ebenso aufgebaut
  moegliche_posen.svg  Übersicht: welche Posen es gibt, Pflicht/optional, wie viele Bilder
  archiv/            schwarze_katze_ki_sheet.png – das ursprüngliche KI-Bild
  miezi.ico / miezi.icns   Programm-Icons für EXE und App (von tools/make_icon.py erzeugt)
docs/                Bilder für die Doku (figuren.gif = laufende Tiere, figuren.png = Standbild)
```

So hängt es zusammen:

```
art/<figur>/*.png + figur.json ──tools/convert_sheet.py──▶ common/sprites/<figur>.py ──▶ App / EXE
```

`windows\build.cmd`, `macos/build.sh` bzw. `linux/build.sh` erledigen alles in einem Schritt: Figuren
umwandeln (bei Fehlern im Bild bricht der Build ab), Übersicht und Programm-Icon neu
zeichnen, EXE/App bauen. Wie man eine Figur ändert oder neu anlegt, steht unten unter
[Figuren malen](#figuren-malen).

Das Programm-Icon zeigt das erste Sitzbild (`sit.png`, Bild 1); eine andere Pose:
`python tools\make_icon.py --frame putzen2`.

Die App braucht zur Laufzeit nur `common/` und ihren Plattformordner – keine PNGs.

## Starten und bauen (Windows)

```
python windows\miezi.py                      # direkt aus dem Quelltext
windows\build.cmd                            # baut windows\Miezi.exe (PyInstaller wird bei Bedarf installiert)
python windows\miezi.py --preview bild.png schwarz mittel   # Vorschaubild einiger Posen
python windows\miezi.py --preview bild.png schwarz mittel #8c8c94   # dasselbe in einer Fellfarbe
```

Die EXE ist eigenständig, auf dem Ziel-PC wird kein Python gebraucht.

## Starten und bauen (macOS)

```
brew install python-tk@3.13                      # Tkinter für Homebrew-Python (einmalig)
python3 -m venv .venv
.venv/bin/pip install pyobjc-framework-Quartz pyobjc-framework-Cocoa pyinstaller
.venv/bin/python macos/miezi_mac.py              # direkt aus dem Quelltext
PYTHON="$PWD/.venv/bin/python" macos/build.sh    # baut macos/dist/Miezi.app
open macos/dist/Miezi.app                        # oder per Doppelklick
```

Details zu Verhalten, Vollbild-Grenze, Gatekeeper und Autostart:
[macos/README.md](macos/README.md).

## Starten und bauen (Linux)

```
python3 linux/miezi_linux.py                   # direkt aus dem Quelltext (nur Tkinter nötig)
linux/build.sh                                 # baut linux/dist/Miezi (Ein-Datei-Binary)
DISPLAY=:0 ./linux/dist/Miezi                  # läuft ohne Python auf dem Zielrechner
```

Die Katze wird über die XShape-Erweiterung freiformig maskiert – das funktioniert ohne
Compositor (auch auf IceWM, Fluxbox oder alten Grafichips) und macht die Kontur
klick-durchlässig. Flächen erkennt sie über EWMH (`wmctrl`/`xprop`), Monitore über
`xrandr`; Autostart legt eine XDG-.desktop-Datei an. Getestet auf antiX 26
(Debian 13, IceWM) bis hinunter zu 1,9 GB RAM. Tipp: Das Binary auf der ältesten
Zielmaschine bauen – dank deren glibc läuft es auch auf älteren Distros.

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
Jagd-Logik (`tests/test_hunt.py`) – auf jedem Betriebssystem.

Die Dateien sind **unsigniert**: Windows-SmartScreen und macOS-Gatekeeper
zeigen beim ersten Start einen Warnhinweis (Windows: „Weitere Informationen →
Trotzdem ausführen“, macOS: Rechtsklick → Öffnen). Das ist bei Projekten
ohne Zertifikat normal und im Release-Text dokumentiert.

## Figuren malen

Jede Figur ist ein Ordner in `art/`. Darin liegt **pro Pose eine PNG-Datei** mit allen
Bildern dieser Pose nebeneinander in **einer** Reihe, jedes Bild genau gleich groß. Dazu
kommt `figur.json` mit Name, Bildgröße und dem Ablauf der Einlagen. Das Beispiel ist die
schwarze Katze in [`art/schwarz/`](art/schwarz):

![Mögliche Posen – am Beispiel der schwarzen Katze](art/moegliche_posen.svg)

Die Übersicht wird beim Bauen aus derselben Liste erzeugt, nach der auch geprüft wird
(`POSES` in `tools/sheetlib.py`). Was dort steht, gilt:

| Datei | Pflicht | Bilder | wofür |
|---|---|---|---|
| `walk.png` | ja | 4–8 | Laufzyklus, läuft als Schleife |
| `sit.png` | ja | 1–3 | Sitzen; mehrere Bilder = schaut mal hierhin, mal dorthin |
| `blink.png` | – | 1 | Augen zu; ohne Datei wird nicht geblinzelt |
| `sleep.png` | ja | 1–2 | Schlafen; zwei Bilder atmen *in der Höhe* (gleiche Bildmitte, gleiche Unterkante) – seitlich versetzt wirkt Wackeln |
| `jump.png` | – | 1–3 | Hinhüpfen: Absprung, Flug, Landung; ohne Datei ein Laufbild |
| `drag.png` | – | 1–2 | beim Herumziehen mit der Maus; ohne Datei ein Laufbild |
| `fx_heart.png` | ja | 1 | Herz beim Streicheln, erscheint über dem Kopf |
| `fx_z.png` | ja | 1 | Zzz beim Schlafen, erscheint über dem Kopf |
| `extra_<name>.png` | – | 1–6 | Einlagen beim Sitzen (Putzen, Gähnen …), beliebig viele Dateien |

`fx_heart.png` und `fx_z.png` sind einzelne kleine Bilder in beliebiger Größe; die
leeren Ränder werden abgeschnitten.

**Regeln** – die Prüfung meldet jeden Verstoß mit Dateiname und Bildnummer:

- **Größe**: jede Datei genau so hoch wie ein Bild (`cell` in `figur.json`, bei der
  schwarzen Katze 62 × 47) und eine ganze Zahl von Bildern breit (`walk.png` mit 6
  Bildern = 372 × 47). Die Bildgröße nicht ändern, nur innerhalb malen.
- **Hintergrund durchsichtig, harte Kanten**: jedes Pixel ganz deckend oder ganz
  durchsichtig, kein Schatten, kein Leuchten. Halbdurchsichtiges zählt ab Deckkraft 128
  als deckend (Hinweis in der Prüfung).
- **Kein Magenta** (`#ff00ff`): diese Farbe macht unter Windows das Fenster durchsichtig.
- Die Figur **schaut nach rechts** (die App spiegelt selbst), **Füße auf der
  Unterkante** (bei `walk`, `sit`, `blink`, `sleep` gibt es sonst einen Hinweis), Kopf in
  allen Laufbildern an derselben Stelle (sonst wackelt er).
- Höchstens ca. 80 Farben (mehr wird automatisch reduziert).

### Briefing für die Grafik

Was beim Hasen Zeit gekostet hat, steht hier, damit es niemand noch einmal durchläuft.
Reihenfolge = Wichtigkeit.

1. **Pixel-Art, nicht gemalt.** Am endgültigen Raster arbeiten: ein Bild ist 62 × 47,
   also in 124 × 94 (das Doppelte) zeichnen und hart halbieren. Eine gemalte Vorlage –
   der Hase ist ein JPEG – bringt beim Herunterrechnen 40…50 Mitteltöne mit, weiche
   Übergänge an den Rändern und wirkt neben den Katzen sofort unsauber. Flache Flächen,
   keine Verläufe, kein Weichzeichnen, kein Antialiasing.
2. **Durchgehende dunkle Kontur** um alles, was zum Tier gehört – auch um helle Stellen
   wie Brust, Fang, Bauch, Schwanzspitze und Innenseite der Löffel. Ohne die Kontur ist
   helles Fell vom hellen Grund nicht zu trennen (unten nachgemessen). Die Kontur muss
   *geschlossen* sein: eine einzige Stelle, wo das helle Fell ohne Linie in den Grund
   übergeht, genügt, und beim Freistellen fehlt dann ein ganzes Stück Tier.
3. **Ein Grundton, der im Tier gar nicht vorkommt**, ohne Muster und ohne Verlauf –
   ein reines Magenta oder ein gesättigtes Grün. Cremefarbenes Papier ist der teure Fall:
   Es liegt so nah am hellen Fell, dass keine Farbkregel die beiden trennt (unten
   nachgemessen). Auf dem Design-Blatt ist Magenta erlaubt; nur in den fertigen Streifen
   darf es nicht stehen (es macht unter Windows das Fenster durchsichtig).
4. **Kein Rahmen um die Posen.** Kein Kasten, keine gestrichelte Hilfslinie, keine
   Nummern. Was davon im Bild bleibt, steht später als Punktreihe im Sprite – die
   Reste sind im fertigen Tier als linienförmige Körner sichtbar und nur mühsam zu
   entfernen. Zahlen und Pfeile lieber außerhalb der Bilddatei notieren.
5. **Herz und Zzz als eigene kleine Bilder**, ohne Rahmen, ca. 21 × 19, mittig über dem
   Kopf platziert. Sie liegen in einer eigenen Zeile über der Figur und werden nicht
   mit der Figur zusammen geschnitten.
6. **Zwei Schlafbilder: in der Höhe atmen, nicht seitlich wandern.** Der Esel ist das
   Vorbild – beide Bilder haben dieselbe Bildmitte (x 23) und dieselbe Unterkante, nur die
   Höhe wechselt 37 ↔ 39 Pixel. *Das* wird als Atemzug gelesen, und es ist schön. Seitlich
   versetzte Bilder sind derselbe Abstand in die falsche Richtung und werden als Hin und
   Her gelesen. Ein einzelnes Bild ist die sichere Wahl, wenn keiner von beiden Fällen
   sauber gelingt – die Bewegung trägt dann das Zzz, wie beim Hasen.
7. **Höchstens ein Dutzend Farbtöne** für das ganze Tier, dazu ein Ton für die Kontur.
   Die Prüfung reduziert über ca. 80, aber flach ist näher am Look der Katzen.
8. **Abgabe**: PNGs mit echtem Alpha (ein Streifen pro Pose, Bilder seitlich aneinander)
   oder ein Blatt, aus dem `tools/extract_sheet.py` die Streifen schneidet. Danach
   `python tools/convert_sheet.py art/<figur> --check` – die Prüfung nennt jede
   Datei mit Bildnummer, die etwas moniert.

Falls das Blatt trotzdem schon gemalt ist und nicht im Raster gezeichnet wurde:
[docs/art-schneiden.md](docs/art-schneiden.md) sammelt die Regeln, die das Zuschneiden
solcher Vorlagen billig machen (gehärteter Alphakanal, keine Farbfernungs­bänder im
Zellinnern, Rahmenreste nach der Quantisierung, Prüfen auf Magenta).

Nachgemessen am Hasen (`art/bunny.jpeg`, cremefarbener Grund): das helle Fell liegt bei
Wärme +0…+5 und einem Farbabstand von 115…190 zum Grund, das Papier selbst bei +13…+19
und 4…9. Das ist zu nah für jede automatische Farbauswahl – die Kontur ist die einzige
Trennung, die trägt.

### Neue Figur aus KI-Bildern (der Esel-Weg)

So ist der Esel entstanden – der Ablauf hat sich bewährt und wiederholt sich genauso:

1. **Design-Blatt erzeugen** (ComfyUI Desktop): ein Bild mit dem Charakter in mehreren
   Posen, flache Farben, heller Hintergrund. **Die Figur braucht einen durchgehenden
   dunklen Rand um alles, was zu ihr gehört** – auch um helle Stellen wie Brust, Fang,
   Bauch und Schwanzspitze. Ohne den Rand ist das nicht zu retten: beim Hasen liegt das
   helle Fell bei einem Abstand von 115…190 zum cremefarbenen Papier und ist damit
   *farbgleich genug*, dass keine Farbkregel es vom Hintergrund trennt; nur die Kontur
   sagt, wo innen und außen ist. Fehlt sie, fallen beim Freistellen Brust, Gesicht und
   Schwanz durch. Vorlagen-Prompt:
   `tools/workflows/esel_design_sdxl_desktop.json` (läuft auch direkt in der Desktop-App).
2. **In Posen-Streifen umwandeln lassen**: das Design-Blatt **und** diese
   Posen-Übersicht [`art/moegliche_posen.svg`](art/moegliche_posen.svg) einer Chat-KI
   geben, sinngemäß: *„Bitte alle Posen einschließlich optionaler Posen aus der SVG
   umsetzen. Pixelart, Zellraster 62 × 47, volle Pixel, transparenter Hintergrund,
   pro Pose eine PNG als Streifen."* Ergebnis ist ein Satz Streifen (ggf. als ZIP) –
   beim Esel waren das alle Pflichtposen plus vier Einlagen.
3. **Prüfen und einsetzen**: Streifen nach `art/<figur>/` legen, `figur.json` anlegen
   (`cell` wie bei den Katzen), dann `python tools/convert_sheet.py art/<figur> --check`.
   Die Prüfung sagt präzise, was nachzubessern ist.
4. **Nacharbeiten, falls nötig** – die Werkzeuge dafür liegen in `tools/`:
   `convert_sheet.py` prüft/registriert; halbdurchsichtige Kanten härten, Herz/Zzz auf
   Katzenformat (ca. 21 × 19) schrumpfen und Laufbilder bodenbündig setzen sind die
   typischen Korrekturen. Ist das Lieferformat kein sauberes Zellraster, hilft
   `tools/extract_sheet.py` (Bildblatt mit Zeilen = Posen → Streifen); einzelne Bilder
   pixelisiert `tools/pixelize.py`; ComfyUI steuert `tools/comfy_run.py`.

**Lizenz**: nur selbst generierte oder eindeutig gemeinfreie Vorlagen ins Repo –
KI-erzeugte Asset-Sätze gehören uns, fremde Pixel-Vorlagen nicht.

### Eine Pose ändern – mit Piskel

Beispiel: der Schwanz beim Putzen der schwarzen Katze. Jeder Pixel-Editor geht
(Aseprite, LibreSprite, GIMP …); hier der Weg mit dem kostenlosen
[Piskel](https://www.piskelapp.com) im Browser:

1. **Öffnen**: auf piskelapp.com **Create Sprite**, rechts **Import** (Ordner-Symbol) →
   *Import From Picture* → **Browse images** → `art/schwarz/extra_putzen.png`.
2. Im Dialog **Import as spritesheet** wählen, *Frame size* **62** × **47**, *Offset* 0 × 0
   → **next** → *Replace your sprite* → **Replace**. Links stehen jetzt die einzelnen
   Bilder als Frames, jedes genau so groß wie ein Bild der Figur.
3. **Malen.** Die Leinwand nicht vergrößern oder verkleinern. Neue Bilder einer Pose
   als neuen Frame anlegen.
4. **Speichern**: rechts **Export** → Reiter **PNG** → *Scale* auf **1** lassen,
   *Columns* = Anzahl der Frames (dann ist *Rows* = 1, alle Bilder in einer Reihe) →
   unter *Spritesheet file export* **Download**.
5. Die heruntergeladene Datei als `art/schwarz/extra_putzen.png` speichern (alte
   Datei ersetzen, Name genau so).
6. **Bauen**: `windows\build.cmd` (macOS: `macos/build.sh`). Fertig.

Vorher nur prüfen und ansehen, ohne zu bauen:

```
python tools\convert_sheet.py art\schwarz --check     # meldet Fehler und Hinweise, schreibt nichts
python tools\convert_sheet.py art\schwarz             # schreibt common\sprites\schwarz.py
python windows\miezi.py --preview vorschau.png schwarz mittel
python windows\miezi.py                               # ausprobieren
```

### Neues Tier anlegen

1. Den Ordner `art/schwarz/` kopieren, z.B. nach `art/graue_katze/`. Der Ordnername
   ist die interne Kennung (Kleinbuchstaben, Ziffern, `_`).
2. In `figur.json` mindestens `name` ändern, bei anderer Bildgröße auch `cell`.
3. Die Bilder übermalen wie oben. Optionale Posen, die das Tier nicht haben soll,
   einfach löschen; neue Einlagen als `extra_<name>.png` dazulegen.
4. `windows\build.cmd`. Der Konverter schreibt `common/sprites/graue_katze.py` und trägt
   die Figur in `common/sprites/__init__.py` ein, danach steht sie im Menü „Figur“. Code
   muss nicht angepasst werden. Zum Entfernen Ordner und `.py` löschen und
   `python tools\sheetlib.py` aufrufen.

Soll eine andere fertige Figur der Ausgangspunkt sein, zerlegt
`python tools\make_strips.py orange --out art\rote_katze` sie in Bildstreifen für einen
neuen Ordner (danach `name` in `figur.json` ändern). Nicht nach `art\orange` schreiben:
die orange Katze entsteht aus `tools/gen_cat_sprites.py`, ein Ordner gleichen Namens
würde sie beim Bauen ersetzen.

`figur.json` der schwarzen Katze:

```json
{
  "name": "Schwarze Katze",
  "order": 1,
  "cell": [62, 47],
  "walk_ticks": 3,
  "sizes": {"klein": 1, "mittel": 1, "gross": 2},
  "small_from_half": true,
  "rim": "#5a5363",
  "hop": "sit1",
  "extras": {
    "putzen": [[1, 10], [2, 6], [1, 4], [2, 6], [1, 4], [2, 6], [1, 10]],
    "strecken": [[1, 12], [2, 30], [1, 10]],
    "gaehnen": [[1, 6], [2, 20], [1, 6]],
    "umdrehen": [[1, 8], [2, 40], [1, 8]]
  }
}
```

| Feld | Bedeutung |
|---|---|
| `name` | Anzeigename im Menü „Figur“ (Pflicht) |
| `cell` | Größe eines Bildes in Pixeln [Breite, Höhe] (Pflicht) |
| `order` | Reihenfolge im Menü (kleiner = weiter oben, Standard 50) |
| `walk_ticks` | Tempo des Laufzyklus: Bildwechsel alle n × 50 ms (Standard 2) |
| `sizes` | Vergrößerung für Klein/Mittel/Groß bei 100 % Windows-Skalierung |
| `small_from_half` | `true`: „Klein“ bekommt eine eigene halbe Auflösung statt Vergrößerung 1 |
| `rim` | optional: Farbe wie `"#5a5363"` für den äußersten Rand – hilft dunklen Tieren auf dunklem Grund |
| `hop` | optional: Bild für den Hüpfer beim Streicheln, als Pose + Nummer (Standard `sit1`) |
| `extras` | Ablauf jeder Einlage als [Bildnummer, Dauer in 50-ms-Takten]; ohne Eintrag jedes Bild einmal 10 Takte |
| `alpha_min` | optional: ab welcher Deckkraft (0–255) ein Pixel zählt (Standard 128) |

Die Laufgeschwindigkeit ergibt sich aus der Körperbreite, muss also nicht eingestellt
werden.

### Tipps für KI-generierte Bilder

KI-Bilder sehen wie Pixel-Art aus, haben aber fast nie ein exaktes Raster: die Bilder
liegen frei verteilt, oft mit Schein-Effekten, Beschriftung und leicht unterschiedlichen
Größen. In Piskel aufräumen: als einzelnes Bild importieren, auf die echte Pixelgröße
verkleinern, jede Pose in die Bildgröße der Figur schieben, Ränder hart machen, Effekte
und Text entfernen. Wie die schwarze Katze aus ihrem KI-Bild
(`art/archiv/schwarze_katze_ki_sheet.png`) automatisch entstand, zeigt
`tools/archiv/convert_black_cat.py` – ein Muster für einen eigenen Konverter.

Im Prompt hilft: „transparenter Hintergrund, keine Beschriftung, kein Leuchten, festes
Raster mit gleich großen Zellen, Tier schaut nach rechts, Füße auf der Zellunterkante,
**durchgehende dunkle Kontur um den ganzen Körper, auch um helle Fellflächen**".

Die Kontur ist keine Geschmacksfrage, sondern die einzige verlässliche Trennung zwischen
Tier und Grund. Helle Fellflächen – weiße Brust, heller Fang, Schwanzspitze, Bauch –
liegen sehr nah am Papier, beim Hasen gemessen bei Wärme +0…+5 und Abstand 115…190 gegen
+13…+19 und Abstand 4…9 für das Papier: *nahe* genug, um jede automatische Farbauswahl
zu überlisten. Wo die Kontur fehlt, führt der Übergang vom hellen Fell direkt ins Papier,
und die Freistellung frisst Brust, Gesicht und Schwanz. Ein sicherer zweiter Weg: die
Figuren von vornherein auf einen **bunten, nicht cremefarbenen Grund** setzen (etwa ein
reines Magenta), dann ist das Freistellen eine einzige Farbabstandsfrage.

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
