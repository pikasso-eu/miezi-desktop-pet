"""Schneidet den Hasen-Bogen (art/bunny.jpeg) in den Figuren-Ordner art/bunny/.

Aufruf (im Projektordner):
    python tools/cut_bunny.py                 schneiden und schreiben
    python tools/cut_bunny.py --check         nur melden, nichts schreiben
    python tools/cut_bunny.py --cell 74x56    andere Zellgroesse testen

Der Bogen ist eine glatte Zeichnung, kein Pixelbild: 12 Zeilen, pro Pose eine, die Bilder
durch gestrichelte Kästen getrennt. Daraus werden Streifen à "cell" Pixel, wie
tools/convert_sheet.py sie verlangt (Tier schaut nach rechts, Fuss auf der Unterkante).

Drei Dinge muss das Werkzeug lösen, und jede davon hat schon mal jemanden überrascht:

* **Hintergrund freistellen** gescheht durch Flutfüllung von den Zellrändern, nie durch
  einen Farbfilter über das ganze Bild. Das helle Fell am Bauch liegt dicht an der
  Papierfarbe; ein Farbfilter frisst es von innen weg, die Flutfüllung erreicht es nicht.
* **Farben quantisieren.** convert_sheet.py baut die Palette aus den tatsächlich
  vorkommenden Farben (ein Zeichen pro Farbe). Ein glatt runterskaliierter JPEG hätte
  hunderte Töne und läuft gegen die Zeichenvorrat-Grenze; darum wird vor dem Schreiben
  auf höchstens 56 Töne ohne Dithering reduziert.* **Kanten ausbessern.** Beim Runterskalieren mischen sich Papierpixel in die Randpixel
  und hinterlassen einen cremigen Hof. Jeder halbwegs durchsichtige Pixel bekommt darum
  den Farbton seiner undurchsichtigen Nachbarn.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "art", "bunny.jpeg")
OUT = os.path.join(ROOT, "art", "bunny")

PAPER = (251, 246, 236)          # Papierton des Bogens
SENTINEL = (255, 0, 255)         # Merkzeichen für "freigestellt", in Figuren verboten
MAX_COLORS = 56                  # Platz im Zeichenvorrat von sheetlib.CHARS

# Zeile im Bogen -> (Pose-Datei, Anzahl Bilder). Die Reihenfolge ist die des Bogens.
ROWS = [("walk", 6), ("sit", 2), ("blink", 1), ("sleep", 2), ("jump", 3), ("drag", 2),
        ("fx_heart", 1), ("fx_z", 1), ("extra_putzen", 2), ("extra_strecken", 2),
        ("extra_gaehnen", 2), ("extra_umdrehen", 2)]

# Herz und Zzz sitzen neben einer Figur in derselben Zeile. Die Anteile sind an den
# gemessenen Spaltenlücken des Bogens gesetzt: Herz endet bei x 731 von 668..852, die
# Zzz bei x 707 – dahinter beginnt schlafende Katze (Dichte springt von 4 auf 9).
FX_PART = {"fx_heart": (0.0, 0.345), "fx_z": (0.0, 0.15)}   # Schnitt in die Lücke: 24..29

# Höhe der Effektbilder in Zeilen. convert_sheet.py nimmt die Höhe des Effekts plus zwei
# Zeilen als Effektbereich über dem Körper; der Esel hält das Herz bei 22 Zeilen, also
# richten sich Herz und Zzz des Hasen danach statt die ganze Zelle auszufüllen.
FX_ROWS = {"fx_heart": 22, "fx_z": 18}

FIGURE_JSON = {
    "name": "Hase",
    "order": 4,
    "cell": [62, 47],
    "walk_ticks": 2,
    "sizes": {"klein": 1, "mittel": 1, "gross": 2},
    "small_from_half": True,
    "fur": "auto",
    "hop": "walk3",               # das Bild ohne Bodenkontakt -> Freudenhüpfer
    "gait": [0.17, 0.60, 1.90, 1.90, 1.00, 0.44],
}


def ink(p, tol=170):
    """Ist dieser Pixel Farbstoff (und nicht Papier oder der helle gestrichelte Rahmen)?"""
    return abs(p[0] - PAPER[0]) + abs(p[1] - PAPER[1]) + abs(p[2] - PAPER[2]) > tol


def bands(im, min_h=40):
    """Zeilenbänder des Bogens über die Horizontale Projektion des Farbstoffs."""
    px = im.load()
    hits = [sum(1 for x in range(0, im.width, 3) if ink(px[x, y])) for y in range(im.height)]
    out, y = [], 0
    while y < im.height:
        if hits[y] > 3:
            y0 = y
            while y < im.height and hits[y] > 3:
                y += 1
            if y - y0 > min_h:
                out.append((y0, y))
        y += 1
    return out


def boxes(im, y0, y1, n):
    """Die n Zellen einer Zeile.

    Bevorzugt die gestrichelten Trenner als Kanten; reicht der Farbstoff von Bild zu Bild,
    wird gleichmäßig geteilt. Zurückgegeben werden Kästen *innerhalb* der Trenner, damit
    kein Reststrich in der Zelle bleibt.
    """
    px = im.load()
    xs, ys = [], []
    for y in range(y0, y1):
        for x in range(im.width):
            if ink(px[x, y]):
                xs.append(x)
                ys.append(y)
    left, right = min(xs), max(xs) + 1
    cw = (right - left) / float(n)
    grenzen = [int(left + i * cw) for i in range(n + 1)]
    # Gleichmaessig geteilt schneidet durch Zeichnungen durch: die gestreckte Vorderpfote
    # und der Sprung liefen bis an die Zelle, mehrere Bilder waren am Rand abgeschnitten.
    # Darum wird jede innere Grenze zur naechsten Spalte *ohne Farbstoff* gezogen.
    leer = [x for x in range(left, right)
            if not any(ink(px[x, y]) for y in range(y0, y1))]
    for i in range(1, n):
        nahe = [x for x in leer if abs(x - grenzen[i]) <= 34]
        if nahe:
            grenzen[i] = min(nahe, key=lambda x: abs(x - grenzen[i]))
    return [(grenzen[i] + 2, grenzen[i + 1] - 2) for i in range(n)]


def key_out(cell):
    """Papier von außen wegfüllen -> RGBA. Innen liegende Flecken bleiben stehen.

    Gefüllt wird von *jedem* Randpixel aus, nicht von ein paar Ecken: ein Scanned-JPEG
    hat Farbverlauf, und die PIL-Flutfüllung vergleicht die Toleranz gegen den Startpunkt
    – mit sechs Startpunkten blieben ganze Papierfelder stehen (sichtbar als heller
    Streifen neben der sitzenden Figur). Der Abstand hier geht gegen die feste Papierfarbe.

    Zusätzlich fallen alle Töne im Abstand 100..200 zur Papierfarbe weg. Das ist der
    Streifen, in dem die gestrichelten Zellrahmen des Bogens liegen (gemessen: 198..220
    warmes Grau), das eigentliche Fell beginnt erst bei 240. Nebenbei verschwindet damit
    das weiche Anti-Aliasing der Zeichnung – die Kante wird hart, wie im Hausstil üblich.
    """
    rgb = cell.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    # Gemessen am Bogen: Papier 0..59, Zellrahmen und weiche Kante 100..200, Fell ab 240.
    # 92 als Füllgrenze lässt dem Verlauf Luft, ohne ans Fell zu kommen.
    def paperish(p):
        # Papier ist warm (gemessen R-B = +13..+19), das weisse Fell auf Brust, Fang und
        # Schwanz ist kuehl (+0..+7). Dazwischen liegt der Verblendungsring der Kontur bei
        # +8..+10 – und ueber den ist die Flutfuellung bisher von aussen *durch die Kontur
        # hindurch* ins weisse Fell gelaufen: Brust, Fang und Schwanz waren Locher. Darum
        # fuellt erst ab +11, damit die Kontur eine Mauer bleibt.
        # Papier ist warm (gemessen R-B = +13..+19), das helle Fell des Hasen ist kuehl
        # und liegt dazu weit weg vom Papier (Brust (200,184,195) = Abstand 151). Die
        # Waerme allein trennt also sauber, der Abstand darf wieder grosszuegig sein.
        return (p[0] - p[2]) >= 11 and abs(p[0] - PAPER[0]) + abs(p[1] - PAPER[1]) + abs(p[2] - PAPER[2]) <= 92

    seen = [bytearray(w) for _ in range(h)]
    stack = []
    for x in range(w):
        for y in (0, h - 1):
            if paperish(px[x, y]) and not seen[y][x]:
                seen[y][x] = 1
                stack.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if paperish(px[x, y]) and not seen[y][x]:
                seen[y][x] = 1
                stack.append((x, y))
    while stack:
        x, y = stack.pop()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and paperish(px[nx, ny]):
                seen[ny][nx] = 1
                stack.append((nx, ny))
    # Zweite Stufe: von dem, was schon frei ist, in die verblendeten Papiertone hinein
    # wachsen. Das Papier zwischen den Ohren und entlang der Kontur ist durch die JPEG-
    # Unscharfe bis auf Waerme +8..+10 gemischt und entkommt der ersten Stufe. ueber
    # Waerme >= 8 gefaehrdet das das Fell nicht: das helle Fell des Hasen liegt bei
    # Waerme +0..+5 *und* bei Abstand 115..190, beides ausserhalb dieser Regel.
    def nearpaper(p):
        return (p[0] - p[2]) >= 8 and abs(p[0] - PAPER[0]) + abs(p[1] - PAPER[1]) + abs(p[2] - PAPER[2]) <= 92
    stack = [(x, y) for y in range(h) for x in range(w) if seen[y][x]]
    while stack:
        x, y = stack.pop()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and nearpaper(px[nx, ny]):
                seen[ny][nx] = 1
                stack.append((nx, ny))

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    o = out.load()
    for y in range(h):
        for x in range(w):
            if seen[y][x]:
                continue
            p = px[x, y]
            dist = abs(p[0] - PAPER[0]) + abs(p[1] - PAPER[1]) + abs(p[2] - PAPER[2])
            # Geloescht wird nur der Zellrahmen, und der liegt am Rand – nicht das Band
            # 100..200 partout. Das war der groebste Fehler dieses Schneiderchens und der
            # aelteste: das ganze helle Fell des Hasen sitzt in genau diesem Band (Brust
            # (200,184,195) = Abstand 151, Gesicht 115..190, Schwanz ebenso), also waren
            # Brust, Gesicht und Schwanz durchsichtig, egal wie die Papierregel heisst.
            # Die Zzz (violett, 267..282) und der helle Rand (115) waren mit drin.
            amrand = x < 5 or y < 5 or x >= w - 5 or y >= h - 5
            if amrand and 100 <= dist <= 200 and (p[0] - p[2]) >= -10:
                continue
            o[x, y] = (p[0], p[1], p[2], 255)
    return out


def defringe(im):
    """Halbdurchsichtige Randpixel bekommen den Ton ihrer undurchsichtigen Nachbarn."""
    px = im.load()
    w, h = im.size
    fix = []
    for y in range(h):
        for x in range(w):
            a = px[x, y][3]
            if 0 < a < 250:
                fix.append((x, y))
    for x, y in fix:
        rs = gs = bs = n = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and px[xx, yy][3] == 255:
                    r, g, b, _ = px[xx, yy]
                    rs += r
                    gs += g
                    bs += b
                    n += 1
        if n:
            px[x, y] = (rs // n, gs // n, bs // n, 255 if px[x, y][3] > 170 else px[x, y][3])
    return im


def drop_specks(im, min_px=4):
    """Zusammenhaengende Flecken unter min_px Pixel entfernen.

    Zwei Splitterpixel unten in der Zzz-Zelle (ein Rest des gestrichelten Zellrahmens)
    zogen die Begrenzung von 30 auf 64 Zeilen, und weil fit_fx die Begrenzung auf die
    Effekthoehe skaliert, schrumpften die Buchstaben auf wenige Pixel: das Z war nicht
    mehr zu erkennen.
    """
    w, h = im.size
    px = im.load()
    seen = [bytearray(w) for _ in range(h)]

    def komponente(x, y):
        stack, teil = [(x, y)], []
        seen[y][x] = 1
        while stack:
            cx, cy = stack.pop()
            teil.append((cx, cy))
            for nx, ny in ((cx+1, cy), (cx-1, cy), (cx, cy+1), (cx, cy-1)):
                if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny][3] > 0:
                    seen[ny][nx] = 1
                    stack.append((nx, ny))
        return teil

    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0 and not seen[y][x]:
                teil = komponente(x, y)
                if len(teil) < min_px:
                    for tx, ty in teil:
                        px[tx, ty] = (0, 0, 0, 0)
    return im


def fit_fx(cell, cw, ch, rows):
    """Effekt (Herz, Zzz) auf feste Zeilenhoehe, unten buendig in der Zelle."""
    sc = rows / float(cell.height)
    w = max(1, int(round(cell.width * sc)))
    small = cell.resize((w, rows), Image.LANCZOS)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.paste(small, ((cw - w) // 2, ch - rows))
    return defringe(out)


def global_palette(cells, k=MAX_COLORS):
    """Eine Palette für die *ganze* Figur.

    convert_sheet.py legt die Palette über alle Bilder an und braucht pro Farbton ein
    Zeichen; pro Bild quantisiert wären es bei 24 Zellen schnell 250 Töne. Darum wird
    ein Montagebild aller Zellen einmal quantisiert und alle Zellen danach ausgerichtet.
    """
    flat = [c for row in cells for c in row]
    cols = max(len(row) for row in cells)
    rows = len(flat) // cols + 1
    w = max(c.width for c in flat)
    h = max(c.height for c in flat)
    sheet = Image.new("RGB", (w * cols, h * rows), PAPER)
    i = 0
    for row in cells:
        for c in row:
            sheet.paste(c, ((i % cols) * w, (i // cols) * h), c)
            i += 1
    return sheet.quantize(colors=k, method=Image.MEDIANCUT, dither=Image.NONE)


def snap(cell, ref):
    """Zelle auf die gemeinsame Palette ziehen, Alpha hart auf zu/off."""
    rgb = Image.new("RGB", cell.size, PAPER)
    rgb.paste(cell, (0, 0), cell)
    hard = rgb.quantize(palette=ref, dither=Image.NONE).convert("RGB").convert("RGBA")
    apx = cell.split()[3].load()
    px = hard.load()
    for y in range(cell.height):
        for x in range(cell.width):
            r, g, b = px[x, y][:3]
            px[x, y] = (r, g, b, 255 if apx[x, y] >= 128 else 0)
    return hard


def n_colors(im):
    """Wie viele Farbtöne in den sichtbaren Pixeln stecken (für die Rückmeldung)."""
    data = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    return len({p[:3] for p in data if p[3] > 127})


def trim_halo(im, tiefe=5):
    """Den warmen Papier-Ring abtragen, den die strengere Papierregel stehen laesst.

    Nach der Fuellung ab Waerme +11 bleibt entlang der Kontur ein Streifen stehen, weil
    die JPEG-Kontur das Papier bis auf +8..+10 verblaesst. Der Streifen wird von der
    freien Kante her abgetragen – ueber die dunkle Kontur kommt er nicht hinueber, das
    weisse Fell im Innern bleibt also unberuehrt.
    """
    w, h = im.size
    px = im.load()

    def restlich(p):
        return (p[0] - p[2]) >= 8 and abs(p[0] - PAPER[0]) + abs(p[1] - PAPER[1]) + abs(p[2] - PAPER[2]) <= 70

    for _ in range(tiefe):
        loch = [(x, y) for y in range(h) for x in range(w)
                if px[x, y][3] > 0 and restlich(px[x, y])
                and any(0 <= xx < w and 0 <= yy < h and px[xx, yy][3] == 0
                        for xx, yy in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)))]
        if not loch:
            break
        for x, y in loch:
            px[x, y] = (0, 0, 0, 0)
    return im


def sichtbar(im):
    """Der Alphakanal, hart auf zu/off wie die Quantisierung es spaeter tut.

    Der Alphakanal allein reicht nicht: nach dem Lanczos-Skalieren stehen an den Raendern
    Pixel mit Deckkraft 1..127, und die machen die Begrenzung – gemessen an einer
    Schlafzelle x 1..59 statt x 2..57. Auf sie zentriert zu wollen, verschiebt nichts,
    weil sie beide Bilder gleichweit tragen; nach der Quantisierung sind sie weg.
    """
    return im.split()[3].point(lambda v: 255 if v >= 128 else 0)


def content_x(im):
    """Mittlere x-Kante des *sichtbaren* Inhalts einer Zelle (None wenn leer).

    Ueber getbbox() geht das nicht: das zaehlt ein Pixel nur als leer, wenn alle vier
    Kanaele 0 sind – und nach dem Lanczos-Skalieren liegt unter volltransparenten Pixeln
    noch die Farbe des Nachbarn. Da war die Begrenzung dann die ganze eingefuegte Box,
    bei beiden Bildern gleich, und die Zentrierung hat nichts verschoben.
    """
    bb = sichtbar(im).getbbox()
    return (bb[0] + bb[2] - 1) / 2.0 if bb else None


def shift_x(im, dx):
    """Zelle um dx Pixel seitlich verschieben – der Inhalt bleibt ganz erhalten."""
    if not dx:
        return im
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (dx, 0), im)
    return out


def grow(im, dh=1):
    """Den Inhalt einer Zelle um dh Pixel hoeher machen – nach oben, die Fuesse bleiben
    auf der Unterkante stehen.

    Der Esel hat zwei von Hand verschiedene Schlafbilder (37 und 39 Pixel hoch, gleiche
    Bildmitte, gleiche Unterkante) und wirkt dadurch schlafend. Der Hase hat im Bogen zwei
    Zeichnungen *gleicher* Hoehe; bei ihm erzeugt erst diese Streckung den Atemzug.
    Einen Pixel auf 25 Hoehe sind vier Prozent, das naechste Pixel auf der ganzen Kante.
    """
    bb = sichtbar(im).getbbox()
    if not bb or bb[1] - dh < 0:
        return im
    x0, y0, x1, y1 = bb
    teil = im.crop((x0, y0, x1, y1)).resize((x1 - x0, y1 - y0 + dh), Image.NEAREST)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(teil, (x0, y1 - teil.height), teil)
    return out


def breathe(frames, atmen=0):
    """Zwei Schlafbilder auf gemeinsame Bildmitte – und damit still.

    Im Bogen liegen die beiden Schlafbilder fuenf Pixel auseinandergeschoben, und weil die
    Zelle gleich mitwandert, war bei einem Bild der Rand abgeschnitten: die Katze wirkt
    schlafend nicht ruhig, sie wandert. Ein Pixel Versatz als Atemzug war der erste
    Versuch – nach dem Ansehen auf dem Handy: auch ein Pixel wird als Hin und Her gelesen,
    wenn der Koerfer sich sonst nicht ruehrt. Die Bewegung traegt hier das Zzz, das laeuft
    in drei Phasen; der schlfende Koerfer bleibt darum auf der gleichen Bildmitte.
    """
    m = [content_x(f) for f in frames]
    if any(v is None for v in m):
        return frames
    z = sum(m) / len(m)
    return [keep_inside(shift_x(fr, int(round(z - m[i])) + (atmen if i else 0)))
            for i, fr in enumerate(frames)]


def keep_inside(im):
    """Eine Zelle, deren Inhalt die Kante beruehrt, ein Pixel zurueckziehen.

    Ebenfalls nach dem Alphakanal, nicht nach getbbox(): sonst gilt die ganze eingefuegte
    Box als Inhalt, jede Zelle beruehrt eine Kante, und die Korrektur zieht zurueck, was
    gerade zentriert wurde.
    """
    bb = sichtbar(im).getbbox()
    if not bb:
        return im
    cw = im.width
    if bb[0] == 0 and bb[2] - 1 < cw - 1:
        return shift_x(im, 1)
    if bb[2] - 1 == cw - 1 and bb[0] > 0:
        return shift_x(im, -1)
    return im


def fit(cell, cw, ch):
    """Zellkasten des Bogens -> Zellgröße der Figur; unten bündig, Höhe des Kastens = Boden."""
    # Drei Prozent kleiner eingepasst: mehrere Bilder fullen den Kasten des Bogens aus,
    # und dann laeuft die Pfote auf der letzten Spalte der Zelle aus – eine hart
    # abgeschnittene Kante im Lauf. Die drei Prozent sind 1-2 Pixel Luft an beiden Seiten.
    sc = min(cw / float(cell.width), ch / float(cell.height)) * 0.97
    w, h = max(1, int(round(cell.width * sc))), max(1, int(round(cell.height * sc)))
    small = cell.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.paste(small, ((cw - w) // 2, ch - h))
    out = defringe(out)
    return keep_inside(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="nur melden, nichts schreiben")
    ap.add_argument("--cell", default="62x47", help='Zellgröße, z.B. "74x56"')
    a = ap.parse_args()
    cw, ch = (int(v) for v in a.cell.lower().split("x"))

    src = Image.open(SRC).convert("RGB")
    rows = bands(src)
    if len(rows) != len(ROWS):
        raise SystemExit(f"{len(rows)} Zeilen gefunden, erwartet {len(ROWS)} – Bogen geändert?")

    print(f"{SRC}  {src.width}x{src.height}  ->  {cw}x{ch} je Zelle")
    px = src.load()
    raw = {}
    for (name, count), (y0, y1) in zip(ROWS, rows):
        if name in FX_PART:                    # Herz und Zzz: nur der linke Teil der Zeile
            lo, hi = FX_PART[name]
            xs = [x for x in range(src.width) if any(ink(px[x, y]) for y in range(y0, y1))]
            left, right = min(xs), max(xs) + 1
            x0 = int(left + (right - left) * lo)
            x1 = int(left + (right - left) * hi)
            cells = [src.crop((x0, y0, x1, y1))]
        else:
            cells = [src.crop((bx[0], y0, bx[1], y1)) for bx in boxes(src, y0, y1, count)]
        cut = []
        for c in cells:
            # drop_specks galt nur den Effektbildern; die gestrichelten Zellrahmen stehen
            # als kurze Striche in den Zellen (gemessen: 1 Pixel an fester Spalte, bei
            # 57, 54, 45 – eine Punktreihe im fertigen Bild). Auf Quellengroesse sind das
            # 3..8 Pixel, darum hier 20: die kleinste Figur wiegt 900 Pixel, alles
            # darunter ist Rahmen. Erst nach trim_halo, weil der Ringabtrag erst Pixel
            # freilegt, die danach allein stehen. Effektbilder behalten ihre kleinere
            # eigenen Schwelle.
            k = drop_specks(trim_halo(key_out(c)), 20)
            if name in FX_PART:
                k = drop_specks(k)
                k = k.crop(k.getbbox())
                cut.append(fit_fx(k, cw, ch, FX_ROWS[name]))
            else:
                # Noch mal nach dem Einpassen: die Rahmenlinie ist auf Quellengroesse ein
                # einziges 208-Pixel-Teil und entkommt der Splitterregel, aber defringe
                # nagelt sie beim Randabtrag an, und uebrig bleibt eine Punktreihe – auf
                # Zielgroesse ist jeder dieser Punkte 1 Pixel, die kleinste Figur 900.
                cut.append(drop_specks(fit(k, cw, ch), 6))
        if name == "sleep":
            # Schlafen: gleiche Bildmitte, gleiche Unterkante, ein Pixel Hoehenunterschied.
            # Das ist der Esel-Trick – bei ihm wechselt nur die Hoehe (37 zu 39), und das
            # wird als Atemzug gelesen. Was der Hase im Bogen hat, sind zwei gleich hohe
            # Zeichenungen, die drei Pixel seitlich auseinanders stehen: seitlich gelesen =
            # Gewackel. Also zentrieren und das zweite Bild einen Pixel hoeher machen.
            if name == "sleep":
                cut = breathe(cut)
                cut = [cut[0], grow(cut[1], 1)]
        raw[name] = cut

    ref = global_palette(list(raw.values()))
    strips = {}
    for name, cut0 in raw.items():
        # Die endgueltige Säuberung gehoert hinter snap: davor haengt alles Weiche (Alpha
        # unter 128) noch an der Figur und laesst die Rahmenkoerner wie Teile von 6..33
        # Pixel aussehen; snap macht das Alpha hart, und ploetzlich stehen die harten Kerne
        # der Rahmenlinie als 1-Pixel-Koerner da. Erst hier ist das Bild das wirkliche.
        # Schwelle 12: das kleinste echte Teil der Figur sind 839 Pixel (Herz 354, Zzz
        # 243), der langste Rahmenrest 8.
        cut = [drop_specks(snap(c, ref), 12) for c in cut0]
        strip = Image.new("RGBA", (cw * len(cut), ch), (0, 0, 0, 0))
        for i, c in enumerate(cut):
            strip.paste(c, (cw * i, 0), c)
        strips[name] = strip
        print(f"  {name:<16} {len(cut)} Bild/er, {n_colors(strip)} Farben")
    alle = set()
    for s in strips.values():
        data = s.get_flattened_data() if hasattr(s, "get_flattened_data") else s.getdata()
        alle |= {p[:3] for p in data if p[3] > 127}
    print(f"  {'gesamt':<16} Palette der Figur: {len(alle)} Farben")

    if a.check:
        print("--check: nichts geschrieben")
        return
    os.makedirs(OUT, exist_ok=True)
    for name, strip in strips.items():
        path = os.path.join(OUT, name + ".png")
        strip.save(path)
    conf = dict(FIGURE_JSON)
    conf["cell"] = [cw, ch]
    with open(os.path.join(OUT, "figur.json"), "w") as f:
        json.dump(conf, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"geschrieben: {OUT} ({len(strips)} Streifen + figur.json)")


if __name__ == "__main__":
    main()
