#!/usr/bin/env python3
"""Uebertuenst die Clip-Art-Plaketten im Store-Mockup mit Pixel-Paketten im Miezi-Stil.

  python tools/make_pixel_badges.py IN.png OUT.png

Aus einem 1080x2400-Screenshot-Mockup (oranger Grund, zwei weisse Quadrat-Kacheln
mit „100 % FREE / OFFLINE"-Clip-Art, Google-Logo in der Suchleiste) werden:

1. die beiden Clip-Art-Kacheln flach mit dem Oranthon hinterlegt und durch flache
   Pixel-Plaketten ersetzt (Papiergrund, Tintenrand, Bernstein-Text in der 5x7-Font
   aus make_store_graphics.py, kleines Herz obendrauf);
2. die bunten Pixel des Google-„G" in der Suchleiste weiss uebermalt – nur die
   gesaettigten Farbpixel, Kopf und Ohren der Katze direkt darunter bleiben stehen.

Die Koordinaten passen zum vorliegenden Bild; der Hintergrund-Orange wird je Kachel
aus den Randpixeln gelesen, nicht hartkodiert.
"""
import sys
from PIL import Image

# 5x7-Pixelschrift – Glyphen aus tools/make_store_graphics.py, plus Ziffern und Prozent
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "%": ["##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"],
    " ": ["..", "..", "..", "..", "..", "..", ".."],
}
HEART = [".#.#.", "#####", "#####", ".###.", "..#.."]

PAPER = (251, 246, 236, 255)   # wie MieziUi-Seitenhintergrund
INK = (53, 48, 43, 255)         # Text / Rand
ACCENT = (143, 100, 32, 255)    # Bernstein dunkel
RED = (226, 60, 74, 255)         # Herzrot

# Kacheln im Quellbild (weisse Quadrate, gemessen) und ihr Mittelpunkt
TILES = [((152, 1832, 414, 2088), (283, 1960)), ((660, 1832, 924, 2088), (792, 1960))]
BADGES = [("100%", "FREE", "NO ADS"), ("100%", "OFFLINE", "NO INTERNET")]
# Google-„G" in der Suchleiste (reicht bis an die lila Zzz heran)
GBOX = (120, 2168, 205, 2248)


def text(s, scale, color):
    s = s.upper()
    rows = [""] * 7
    for ch in s:
        g = FONT[ch]
        for i in range(7):
            rows[i] += g[i] + "."
    return rows, len(rows[0]) * scale


def draw_text(px, x, y, s, scale, color):
    rows, _ = text(s, scale, color)
    for ry, row in enumerate(rows):
        for rx, c in enumerate(row):
            if c == "#":
                for dy in range(scale):
                    for dx in range(scale):
                        px[x + rx * scale + dx, y + ry * scale + dy] = color


def text_w(s, scale):
    return text(s, scale, INK)[1]


def fill_rect(px, box, color):
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color


def plaque(px, cx, cy, lines):
    """Flache Pixel-Plakette: Papierfeld, doppelter Rand, Herz, drei Textzeilen."""
    W, H = 320, 270
    x0, y0, x1, y1 = cx - W // 2, cy - H // 2, cx + W // 2 - 1, cy + H // 2 - 1
    fill_rect(px, (x0, y0, x1, y1), PAPER)
    for t in (6,):                       # Aussensaum Tinte
        fill_rect(px, (x0, y0, x1, y0 + t - 1), INK)
        fill_rect(px, (x0, y1 - t + 1, x1, y1), INK)
        fill_rect(px, (x0, y0, x0 + t - 1, y1), INK)
        fill_rect(px, (x1 - t + 1, y0, x1, y1), INK)
    for t in (3,):                       # Innenlinie Bernstein
        fill_rect(px, (x0 + 12, y0 + 12, x1 - 12, y0 + 12 + t - 1), ACCENT)
        fill_rect(px, (x0 + 12, y1 - 12 - t + 1, x1 - 12, y1 - 12), ACCENT)
        fill_rect(px, (x0 + 12, y0 + 12, x0 + 12 + t - 1, y1 - 12), ACCENT)
        fill_rect(px, (x1 - 12 - t + 1, y0 + 12, x1 - 12, y1 - 12), ACCENT)
    # Herz oben mittig
    hs = 6
    hw, hh = len(HEART[0]) * hs, len(HEART) * hs
    hx, hy = cx - hw // 2, y0 + 26
    for ry, row in enumerate(HEART):
        for rx, c in enumerate(row):
            if c == "#":
                fill_rect(px, (hx + rx * hs, hy + ry * hs, hx + rx * hs + hs - 1, hy + ry * hs + hs - 1), RED)
    # drei Zeilen: gross, mittel, klein – erste Tinte, zweite Bernstein, dritte Tinte
    scales = (9, 6, 4)
    colors = (INK, ACCENT, INK)
    y = hy + hh + 16
    for line, sc, col in zip(lines, scales, colors):
        w = text_w(line, sc)
        draw_text(px, cx - w // 2, y, line, sc, col)
        y += 7 * sc + 12


def main(src, dst):
    im = Image.open(src).convert("RGBA")
    px = im.load()
    for (tx0, ty0, tx1, ty1), (cx, cy) in TILES:
        bg = px[tx0 - 30, cy]           # Oranthon neben der Kachel
        fill_rect(px, (tx0 - 18, ty0 - 18, tx1 + 18, ty1 + 18), bg)
    for (cx, cy), lines in zip([t[1] for t in TILES], BADGES):
        plaque(px, cx, cy, lines)
    # Google-„G": Flood-Fill von G-Farben aus – die lila Zzz und das Maroon-Ohr der
    # Katze grenzen direkt ans Logo und bleiben darum farbausgeschlossen stehen.
    gx0, gy0, gx1, gy1 = GBOX
    white = px[400, 2200]                # Weiss der Suchleiste, frei von Motiv
    from collections import deque

    def gcolor(x, y):
        r, g, b, a = px[x, y]
        if not (gx0 <= x <= gx1 and gy0 <= y <= gy1):
            return False
        if max(r, g, b) - min(r, g, b) <= 35:        # weiss, grau, schwarz (Katze)
            return False
        if r > 230 and 150 < g < 210 and 90 < b < 130:   # Oranthon
            return False
        if b > 140 and r < 150 and g < 110:               # Zzz-Lila
            return False
        if r < 160 and g < 80 and b < 80:                 # Maroon-Ohrspitze
            return False
        return True

    q = deque()
    for sx, sy in [(150, 2210), (160, 2180), (160, 2235), (185, 2205)]:
        if gcolor(sx, sy):
            q.append((sx, sy))
    n = 0
    seen = set(q)
    while q:
        x, y = q.popleft()
        px[x, y] = white
        n += 1
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in seen and gcolor(nx, ny):
                seen.add((nx, ny))
                q.append((nx, ny))
    im.save(dst)
    print("G-Pixel entfernt:", n, "->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
