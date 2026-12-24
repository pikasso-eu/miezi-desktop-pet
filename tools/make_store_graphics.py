#!/usr/bin/env python3
"""Erzeugt die Store-Bilder fuer Google Play aus den echten Sprite-Rastern.

  python tools/make_store_graphics.py                 -> art/store/icon-512.png
                                                          art/store/feature-1024x500-de.png
                                                          art/store/feature-1024x500-en.png
  python tools/make_store_graphics.py --out /tmp/x    -> wohin sonst

Beide Bilder entstehen aus demselben Raster, aus dem auch die App zeichnet
(common/characters.py), mit harten Pixeln und in den Farben von MieziUi – kein
gescanntes, kein erzeugtes Bild. Die Google-Feature-Grafik ist je Sprache des
Store-Eintrags erlaubt, deshalb gibt es sie auf Deutsch und auf Englisch.

Laeuft mit dem Python, das Tk hat (`/usr/bin/python3`), weil characters.py tkinter
importiert (nur der Import, es wird kein Tk() erzeugt – das crasht in Sandboxen).
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "common"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from characters import CHARACTERS, compose, PUPIL, PUPIL_COLOR   # noqa: E402
from sheetlib import write_png                                    # noqa: E402

# Farben: dieselben Konstanten wie MieziUi.kt
PAPER = (251, 246, 236, 255)   # 0xFFFBF6EC  Seitenhintergrund
CREAM = (230, 210, 166, 255)   # 0xFFE6D2A6  Fellfarbe Creme, auch Launcher-Hintergrund
INK = (53, 48, 43, 255)        # 0xFF35302B  Text
ACCENT = (143, 100, 32, 255)   # 0xFF8F6420  Bernstein dunkel
TRANS = (0, 0, 0, 0)

# Der Umriss der Store-Icon-Figur: die schwarze Katze, wie sie auf dem Launcher sitzt
ICON_POSE = "sit"

# Wortmarke und Beiname je Sprache des Store-Eintrags
TAGLINES = {"de": "EINE KATZE FÜR UNTERWEGS", "en": "IT LIVES ON YOUR SCREEN"}


def hexrgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def pose(look, name, fx=None, facing_left=False, phase=0):
    """Ein Einzelbild als RGBA-Zeilen, Herz und Zzz im Kopfband inklusive."""
    grid = compose(look, name, facing_left, fx=fx, fx_phase=phase)
    pal = {k: hexrgb(v) for k, v in look["PALETTE"].items()}
    pal[PUPIL] = hexrgb(PUPIL_COLOR)
    return [[TRANS if c == "." else pal[c] for c in row] for row in grid]


def crop(img):
    """Auf die bemalten Pixel beschneiden – das Kopfband ist oft leer."""
    ys = [y for y, row in enumerate(img) if any(p[3] for p in row)]
    xs = [x for row in img for x, p in enumerate(row) if p[3]]
    return [row[min(xs):max(xs) + 1] for row in img[min(ys):max(ys) + 1]]


def scale_nearest(img, s):
    """Hart hochskalieren, beide Richtungen – nichts wird weich, keine Kante verrutscht."""
    out = []
    for row in img:
        wide = [p for p in row for _ in range(s)]
        for _ in range(s):
            out.append(list(wide))
    return out


def blank(w, h, color=TRANS):
    return [[color] * w for _ in range(h)]


def paste(canvas, img, ox, oy):
    """Drueberkleben, wo das Bild malt – die Pixel sind hart, nichts wird weich."""
    for y, row in enumerate(img):
        ty = oy + y
        if not (0 <= ty < len(canvas)):
            continue
        line = canvas[ty]
        for x, (r, g, b, a) in enumerate(row):
            tx = ox + x
            if a and 0 <= tx < len(line):
                line[tx] = (r, g, b, 255)


def shadow(canvas, img, ox, ground_y, strength=84):
    """Weicher Schlagschatten auf dem Boden, damit die Figuren darauf stehen."""
    xs = [x for x in range(len(img[0])) if any(row[x][3] for row in img)]
    if not xs:
        return
    left, right = min(xs) + ox, max(xs) + ox
    mid, half = (left + right) / 2.0, max(1.0, (right - left) / 2.0)
    for x in range(int(left - half * 0.3), int(right + half * 0.3) + 1):
        if not (0 <= x < len(canvas[0])):
            continue
        d = abs(x - mid) / (half * 1.3)
        if d > 1.0:
            continue
        k = (1.0 - d) ** 2
        for dy in range(4):
            y = ground_y + dy
            if not (0 <= y < len(canvas)):
                continue
            r, g, b, _ = canvas[y][x]
            f = 1.0 - (strength / 255.0) * k * (1.0 - dy * 0.28)
            canvas[y][x] = (int(r * f), int(g * f), int(b * f), 255)


# --------------------------------------------------------------------------- Schrift
# Grobe 5x7-Pixelbuchstaben: zu dem Raster passt kein Fontsatz, und die Umlaute
# kommen eine Zeile hoeher untergebracht, damit „FUER" nicht nach Flucht aussieht.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "Ä": [".#.#.", ".....", ".###.", "#...#", "#####", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "Ö": [".#.#.", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "Ü": [".#.#.", ".....", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    " ": ["..", "..", "..", "..", "..", "..", ".."],
}


def text(s, scale, color):
    """Wort als RGBA-Raster. Ein Zeichen, das die Schrift nicht hat, ist ein Fehler."""
    s = s.upper()
    for ch in s:
        if ch not in FONT:
            raise SystemExit("Buchstabe %r ist in der Pixel-Schrift nicht enthalten" % ch)
    rows = [""] * 7
    for ch in s:
        g = FONT[ch]
        for i in range(7):
            rows[i] += g[i] + "."          # ein Punkt Abstand zwischen den Zeichen
    w = len(rows[0])
    out = blank(w * scale, 7 * scale, TRANS)
    for y in range(7):
        for x in range(w):
            if rows[y][x] == "#":
                for dy in range(scale):
                    for dx in range(scale):
                        out[y * scale + dy][x * scale + dx] = color
    return out


# --------------------------------------------------------------------------- Icon 512
def icon(path):
    size = 512
    canvas = blank(size, size, CREAM)
    ch = CHARACTERS["schwarz"]
    cat = crop(pose(ch["looks"]["std"], ch[ICON_POSE][0]))
    cat = scale_nearest(cat, 7)            # 47x47 -> 329: 64 % der Kante, bleibt in der Kreiszone
    paste(canvas, cat, (size - len(cat[0])) // 2, (size - len(cat)) // 2 + 6)
    write_png(path, canvas)
    print("  icon-512.png            %dx%d" % (size, size))


# --------------------------------------------------------------------------- Feature 1024x500
def feature(path, lang):
    W, H = 1024, 500
    floor = 428                            # Oberkante Fussboden – wie die Etage der App
    canvas = blank(W, H, PAPER)
    dark = tuple(int(c * 0.86) for c in CREAM[:3])
    mid = tuple(int(c * 0.93) for c in CREAM[:3])
    for y in range(H):
        for x in range(W):
            if y == floor:
                canvas[y][x] = dark + (255,)
            elif y > floor:
                canvas[y][x] = CREAM if y > floor + 1 else mid + (255,)

    # Wortmarke links oben, darunter der Beiname in Bernstein
    word = text("MIEZI & FRIENDS", 7, INK)
    paste(canvas, word, 74, 54)
    tag = text(TAGLINES[lang], 3, ACCENT)
    paste(canvas, tag, 78, 54 + len(word) + 26)

    # die drei Figuren, wie sie leben: laufend, schmust, schlaeft
    acts = [("schwarz", CHARACTERS["schwarz"]["walk"][0], None, False),
            ("orange", CHARACTERS["orange"]["sit"][0], "heart", False),
            ("esel", CHARACTERS["esel"]["sleep"][0], "zzz", True)]
    s = 4
    imgs = [scale_nearest(crop(pose(CHARACTERS[f]["looks"]["std"], n, fx=fx, facing_left=l)), s)
            for f, n, fx, l in acts]

    # gleichmaessig ueber die Breite verteilen, rechte Figur schliesst mit Rand ab
    margin, gap = 84, 64
    total = sum(len(i[0]) for i in imgs) + gap * (len(imgs) - 1)
    x = max(margin, (W - total) // 2)
    for img in imgs:
        paste(canvas, img, x, floor - len(img))
        shadow(canvas, img, x, floor + 2)
        x += len(img[0]) + gap
    write_png(path, canvas)
    print("  feature-1024x500-%s.png %dx%d" % (lang, W, H))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "art", "store"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    icon(os.path.join(a.out, "icon-512.png"))
    for lang in ("de", "en"):
        feature(os.path.join(a.out, "feature-1024x500-%s.png" % lang), lang)


if __name__ == "__main__":
    main()
