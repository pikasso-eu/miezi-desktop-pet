# Figuren malen

Zurück zu [Miezi – Desktop-Pet](../README.md). Alle Befehle in diesem Dokument laufen aus
dem **Repo-Stamm**, Pfade sind relativ zum Repo geschrieben.

Jede Figur ist ein Ordner in `art/`. Darin liegt **pro Pose eine PNG-Datei** mit allen
Bildern dieser Pose nebeneinander in **einer** Reihe, jedes Bild genau gleich groß. Dazu
kommt `figur.json` mit Name, Bildgröße und dem Ablauf der Einlagen. Das Beispiel ist die
schwarze Katze in [`art/schwarz/`](../art/schwarz):

![Mögliche Posen – am Beispiel der schwarzen Katze](../art/moegliche_posen.svg)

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

## Briefing für die Grafik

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
[art-schneiden.md](art-schneiden.md) sammelt die Regeln, die das Zuschneiden
solcher Vorlagen billig machen (gehärteter Alphakanal, keine Farbfernungs­bänder im
Zellinnern, Rahmenreste nach der Quantisierung, Prüfen auf Magenta).

Nachgemessen am Hasen (`art/bunny.jpeg`, cremefarbener Grund): das helle Fell liegt bei
Wärme +0…+5 und einem Farbabstand von 115…190 zum Grund, das Papier selbst bei +13…+19
und 4…9. Das ist zu nah für jede automatische Farbauswahl – die Kontur ist die einzige
Trennung, die trägt.

## Neue Figur aus KI-Bildern (der Esel-Weg)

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
   Posen-Übersicht [`art/moegliche_posen.svg`](../art/moegliche_posen.svg) einer Chat-KI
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

## Eine Pose ändern – mit Piskel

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

## Neues Tier anlegen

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

Ein viertes Tier ist der Hase – er ist nicht über `art/bunny/`-Streifen aus einer
Pixel-Vorlage entstanden, sondern aus einem gemalten JPEG (`art/bunny.jpeg`), zugeschnitten
von `tools/cut_bunny.py`. Die Lehren daraus stehen in
[art-schneiden.md](art-schneiden.md).

## Tipps für KI-generierte Bilder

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
