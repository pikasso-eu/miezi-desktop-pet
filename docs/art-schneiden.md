# Ein gemaltes Bildblatt in Streifen schneiden

Die Lehren aus dem Hasen (`tools/cut_bunny.py`, Vorlage `art/bunny.jpeg`). Sie gelten für
Vorlagen, die **gemalt** sind – JPEG, weiche Ränder, viele Mitteltöne. Pixel-Art, die
gleich im Raster gezeichnet ist (die Katzen, der Esel), braucht nichts davon; für die ist
das [Briefing für die Grafik](figuren-malen.md#briefing-für-die-grafik) der kürzere Weg.

## Die Kette

```sh
python3 tools/cut_bunny.py                          # art/<figur>.jpeg -> art/<figur>/*.png
/usr/bin/python3 tools/convert_sheet.py art/<figur>
/usr/bin/python3 tools/export_sprites_android.py
```

Der Schneider braucht Pillow und läuft mit dem Homebrew-`python3`; Konverter und Export
laufen mit `/usr/bin/python3` (Tk an Bord, kein Pillow nötig). Nach jedem Schnitt neu
durchlaufen – die Streifen und `common/sprites/<figur>.py` sind Erzeugnisse.

## Fünf Regeln, die hier Zeit gekostet haben

1. **Immer den gehärteten Alphakanal messen, nie den rohen.**
   `Image.getbbox()` zählt ein Pixel als gefüllt, sobald *irgendein* Kanal nicht null ist –
   und nach dem Lanczos-Skalieren liegt unter volltransparenten Pixeln noch die Farbe des
   Nachbarn. Auch der Alphakanal allein trügt: an den Rändern stehen Pixel mit Deckkraft
   1…127, und **denen gehört die Begrenzung**. Gemessen an einer Schlafzelle: `x 1..59`
   statt `x 2..57`. Darauf zentriert verschiebt nichts, weil beide Bilder gleichweit davon
   getragen werden, und nach der Quantisierung sind sie ohnehin weg. Also:
   `im.split()[3].point(lambda v: 255 if v >= 128 else 0).getbbox()`.

2. **Kein Farbfernungsband im Innern einer Zelle.**
   Gegen den gestrichelten Zellrahmen war eine Regel eingebaut: „lösche alles mit Abstand
   100…200 zum Papier". Das helle Fell des Hasen liegt bei 115…190 – Brust, Gesicht,
   Bauch und Schwanz waren durchsichtig, und *keine* Schwelle konnte das beheben: die
   Fehlersuche lief über Wärme +8 bis +16 und Abstand 15 bis 92, die Brust ging immer
   weg. Getilgt wird jetzt nur noch innerhalb fünf Pixel am Zellrand, wo der Rahmen liegt.
   Merksatz: **Struktur (Randzone, Baugröße) statt Farbabstand.**

3. **Rahmenreste erst nach der Quantisierung wegräumen.**
   Die Rahmenlinie ist auf Quellengröße *ein* 208-Pixel-Teil und entkommt jeder
   Splitterregel; beim Randabtrag nagelt `defringe` sie zu einer Punktreihe. Vor der
   Quantisierung halten die weichen Pixel die Körner zu Teilen von 6…33 Pixeln zusammen –
   erst als das Alpha hart wird, stehen sie als Einzelkörner da. Schwelle 12: das kleinste
   echte Teil der Figur sind 839 Pixel, der längste Rahmenrest 8.

4. **Effektbilder vor der Begrenzung ausmisten.**
   Zwei Ein-Pixel-Splitter streckten die Begrenzung des `fx_z` von 30 auf 64 Zeilen, und
   das Einpassen schrumpfte die Buchstaben auf 8 Pixel – das Zzz war im App nicht mehr zu
   lesen. Darum `drop_specks` **vor** `getbbox()`.

5. **Atmung in der Höhe, nicht seitlich.**
   Zwei Schlafbilder mit gleicher Bildmitte, gleicher Unterkante und einem Pixel
   Höhenunterschied werden als Atemzug gelesen (der Esel: 37 ↔ 39). Seitlich versetzte
   Bilder sind derselbe Abstand in die falsche Richtung und werden als Gewackel gelesen –
   ein Pixel reicht dafür. Ist die Vorlage zwei gleich hoch, hilft eine Streckung nach
   oben (`grow()`), die Füße bleiben auf der Unterkante.

## Prüfen mit Augen, nicht mit Schwellen

- **Alpha auf Magenta kompositieren und hinsehen.** Das Bild zeigt jedes Loch; keine Zahl
  der Welt zeigt, dass eine Brust fehlt.
- **Teile zählen:** der kleinste zusammenhängende Teil einer Zelle. Über 800 Pixel ist
  Figur, 1…12 ist Rahmen.
- **Kantenkontakt prüfen:** keine Figur darf eine Zellkante berühren (sonst schneidet die
  Zelle etwas ab).
- **`convert_sheet.py art/<figur> --check`** – meldet jede Datei mit Bildnummer.

## Was die Farbe nicht kann, und warum

Cremefarbenes Papier und helles Fell sind zu verwandt, um sie automatisch zu trennen:
beim Hasen liegt das helle Fell bei Wärme +0…+5 und Abstand 115…190 zum Grund, das Papier
bei +13…+19 und 4…9. Es gibt keine Schwelle, die das trennt – **die durchgehende dunkle
Kontur ist die einzige Trennung, die trägt.** Für das nächste Tier deshalb entweder auf
einen Grundton bestehen, der im Tier nicht vorkommt, oder gleich als Pixel-Art zeichnen
(README-Briefing, Punkte 2 und 3).
