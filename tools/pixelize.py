#!/usr/bin/env python3
"""Wandelt ein KI-gestütztes Esel-Bild in ein Pixel-Sprite-Raster um.

Aufruf:  python tools/pixelize.py <bild.png> [quadrant]   (tl|tr|bl|br, default bl)

Der Quell-Frame muss ein einzelnes Tier vor hellem Hintergrund zeigen.
Das Bild wird freigestellt (heller Hintergrund -> transparent), auf die
Spielfigur-Groesse 62x47 herunterskaliert (Flaechenmittel), auf die Palette
von gen_esel.py quantisiert und als PNG + ASCII-Raster ausgegeben.
"""
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sheetlib import read_png, write_png
from gen_esel import PAL

W, H = 62, 47


def load(path):
    w, h, px = read_png(path)
    return [[px(x, y) for x in range(w)] for y in range(h)]


def crop_quadrant(px, q):
    h, w = len(px), len(px[0])
    hh, ww = h // 2, w // 2
    r0, r1 = (0, hh) if q[0] == "t" else (hh, h)
    c0, c1 = (0, ww) if q[1] == "l" else (ww, w)
    return [row[c0:c1] for row in px[r0:r1]]


def is_bg(p):
    return min(p[0], p[1], p[2]) >= 232 or p[3] == 0


def bbox_fg(px):
    rows = [y for y, row in enumerate(px) if any(not is_bg(p) for p in row)]
    cols = [x for x in range(len(px[0])) if any(not is_bg(px[y][x]) for y in range(len(px)))]
    return min(rows), max(rows) + 1, min(cols), max(cols) + 1


def nearest(c):
    best, bd = None, 1 << 30
    for ch, p in PAL.items():
        d = (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2 + (c[2] - p[2]) ** 2
        if d < bd:
            best, bd = ch, d
    return best


def pixelize(px):
    y0, y1, x0, x1 = bbox_fg(px)
    src = px[y0:y1]
    src = [row[x0:x1] for row in src]
    sh, sw = len(src), len(src[0])
    sc = min(H / sh, W / sw)
    dw, dh = max(1, int(sw * sc)), max(1, int(sh * sc))
    ox = (W - dw) // 2
    oy = H - dh  # Fusse auf Unterkante
    grid = [["."] * W for _ in range(H)]
    for gy in range(dh):
        sy0, sy1 = int(gy * sh / dh), max(int(gy * sh / dh) + 1, int((gy + 1) * sh / dh))
        for gx in range(dw):
            sx0, sx1 = int(gx * sw / dw), max(int(gx * sw / dw) + 1, int((gx + 1) * sw / dw))
            rs = gs = bs = n = 0
            for yy in range(sy0, sy1):
                for xx in range(sx0, sx1):
                    p = src[yy][xx]
                    if not is_bg(p):
                        rs += p[0]; gs += p[1]; bs += p[2]; n += 1
            cells = (sy1 - sy0) * (sx1 - sx0)
            if n >= cells * 0.5:
                grid[oy + gy][ox + gx] = nearest((rs // n, gs // n, bs // n))
    # Despeckle: Einzelganger durch Mehrheitsfarbe der Nachbarn ersetzen
    for _ in range(2):
        g2 = [row[:] for row in grid]
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                c = grid[y][x]
                if c == ".":
                    continue
                nb = [grid[y - 1][x], grid[y + 1][x], grid[y][x - 1], grid[y][x + 1]]
                if all(v != c for v in nb):
                    from collections import Counter
                    top = Counter(v for v in nb if v != ".").most_common(1)
                    if top:
                        g2[y][x] = top[0][0]
        grid = g2
    return grid


def main():
    path = sys.argv[1]
    q = sys.argv[2] if len(sys.argv) > 2 else "bl"
    px = load(path)
    px = crop_quadrant(px, q)
    grid = pixelize(px)
    out = ".tmp/esel_pixel_%s.png" % q
    out_px = [[PAL[c] + (255,) if c != "." else (0, 0, 0, 0) for c in row] for row in grid]
    write_png(out, out_px)
    print(out)
    for row in grid:
        print("".join(row))


if __name__ == "__main__":
    main()
