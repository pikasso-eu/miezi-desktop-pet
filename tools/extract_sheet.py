#!/usr/bin/env python3
"""Zieht die Esel-Frame aus dem KI-Spritesheet und baut daraus art/esel/*.png.

Das Blatt (.tmp/sheet.png) liegt in Zeilen wie unsere Posen:
walk 6, sit 2, blink 1, sleep 2, jump 3, drag 2, fx_heart, fx_z, 4 x extra.
Je Frame: Hintergrund (dunkel) per Flutfuellen entfernen, Inhalt freistellen,
in die Zelle setzen (Fuessel-Posen buendig nach unten). Farbtreu, nur hart
beschnitten – es wird nichts umskaliert.
"""
import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sheetlib import read_png, write_png

ROWS = [
    ("walk", 38, 143, 1024), ("sit", 193, 306, 560), ("blink", 353, 459, 300),
    ("sleep", 506, 589, 560), ("jump", 599, 703, 700), ("drag", 745, 825, 560),
    ("fx_heart", 874, 903, 200), ("fx_z", 908, 935, 200),
    ("extra_eat", 1007, 1117, 560), ("extra_lie", 1185, 1261, 560),
    ("extra_yawn", 1293, 1400, 560), ("extra_sit2", 1431, 1522, 560),
]
FEET = ("walk", "sit", "blink", "sleep")
FX = ("fx_heart", "fx_z")
BG = 230            # sum(rgb) darunter = Hintergrund


def load(path):
    w, h, px = read_png(path)
    return w, h, px


def bright(p):
    return p[3] and (p[0] + p[1] + p[2]) > BG


def row_frames(w, px, y0, y1, xmax):
    cols = [0] * w
    for x in range(min(w, xmax)):
        for y in range(y0, y1):
            if bright(px(x, y)):
                cols[x] += 1
    frames, start = [], None
    gap = 0
    for x in range(xmax):
        if cols[x] > 2:
            if start is None:
                start = x
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= 6:
                if x - gap - start > 10:
                    frames.append((start, x - gap))
                start = None
    return frames


def extract_frame(w, h, px, x0, x1, y0, y1, xmax, pose_kind=""):
    """gibt (fw, fh, grid) mit Alpha zurueck; Hintergrund weggeflutet."""
    pad = 2
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(min(w, xmax), x1 + pad), min(h, y1 + pad)
    fw, fh = x1 - x0, y1 - y0
    fg = [[bool(bright(px(x, y))) for x in range(x0, x1)] for y in range(y0, y1)]
    alpha = [[True] * fw for _ in range(fh)]
    seen = [[False] * fw for _ in range(fh)]
    stack = [(x, y) for y in (0, fh - 1) for x in range(fw)] + \
            [(x, y) for x in (0, fw - 1) for y in range(fh)]
    for sx, sy in stack:
        if not fg[sy][sx] and not seen[sy][sx]:
            seen[sy][sx] = True
            alpha[sy][sx] = False
            st = [(sx, sy)]
            while st:
                cx, cy = st.pop()
                for nx, ny in ((cx-1,cy),(cx+1,cy),(cx,cy-1),(cx,cy+1)):
                    if 0 <= nx < fw and 0 <= ny < fh and not seen[ny][nx] and not fg[ny][nx]:
                        seen[ny][nx] = True
                        alpha[ny][nx] = False
                        st.append((nx, ny))
    # dunklen Rand-Hintergrund (AA) abtragen: dunkle Randpixel -> transparent
    if pose_kind == "":
        for _ in range(3):
            cut = [(x, y) for y in range(fh) for x in range(fw)
                   if alpha[y][x] and sum(px(x0 + x, y0 + y)[:3]) < 300
                   and any((yy < 0 or yy >= fh or xx < 0 or xx >= fw or not alpha[yy][xx])
                           for xx, yy in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)))]
            for x, y in cut:
                alpha[y][x] = False
    # Kleinstkomponenten (<10 px) sind Splitter/Streaks -> weg
    lab = [[0] * fw for _ in range(fh)]
    nlab, comps = 0, []
    for y in range(fh):
        for x in range(fw):
            if alpha[y][x] and not lab[y][x]:
                nlab += 1
                st, cells = [(x, y)], []
                lab[y][x] = nlab
                while st:
                    cx, cy = st.pop()
                    cells.append((cx, cy))
                    for nx, ny in ((cx-1,cy),(cx+1,cy),(cx,cy-1),(cx,cy+1)):
                        if 0 <= nx < fw and 0 <= ny < fh and alpha[ny][nx] and not lab[ny][nx]:
                            lab[ny][nx] = nlab
                            st.append((nx, ny))
                comps.append(cells)
    for cells in comps:
        if len(cells) < 10:
            for cx, cy in cells:
                alpha[cy][cx] = False
    # engsten Inhaltbbox
    ys = [y for y in range(fh) if any(alpha[y][x] for x in range(fw))]
    xs = [x for x in range(fw) if any(alpha[y][x] for y in range(fh))]
    y0b, y1b, x0b, x1b = min(ys), max(ys) + 1, min(xs), max(xs) + 1
    grid = []
    for y in range(y0b, y1b):
        row = []
        for x in range(x0b, x1b):
            r, g, b, a = px(x0 + x, y0 + y)
            if alpha[y][x] and pose_kind == "z":      # lila Zzz: r~hoch, b~hoch, g niedrig
                alpha[y][x] = b >= r - 10 and g < r - 20
            if alpha[y][x] and pose_kind == "heart":   # nur rotes Herz
                alpha[y][x] = r > g + 40 and r > b + 40
            row.append((r, g, b, 255) if alpha[y][x] else (0, 0, 0, 0))
        grid.append(row)
    return grid


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else ".tmp/sheet.png"
    w, h, px = load(path)
    frames = {}
    for pose, y0, y1, xmax in ROWS:
        fx = row_frames(w, px, y0, y1, xmax)
        kind = "z" if pose == "fx_z" else ("heart" if pose == "fx_heart" else "")
        frames[pose] = [extract_frame(w, h, px, a, b, y0, y1, xmax, kind) for a, b in fx]
        print(pose, len(frames[pose]), [f"{len(f[0])}x{len(f)}" for f in frames[pose]])
    CW = max(len(f[0]) for pose in frames for f in frames[pose]) + 2
    CH = max(len(f) for pose in frames for f in frames[pose]) + 2
    CW += CW % 2; CH += CH % 2
    print("zelle:", CW, CH)
    for pose, fl in frames.items():
        cells = []
        for f in fl:
            fh, fw = len(f), len(f[0])
            ox = (CW - fw) // 2
            oy = CH - fh if pose not in FX else 4   # Herz/Zzz oben, Rest unten buendig
            cell = [[(0, 0, 0, 0)] * CW for _ in range(CH)]
            for y in range(fh):
                for x in range(fw):
                    if f[y][x][3]:
                        cell[oy + y][ox + x] = f[y][x]
            cells.append(cell)
        strip = [[sum((c[y] for c in cells), []) for y in range(CH)]]
        write_png("art/esel/%s.png" % pose, strip[0])
    cfg = json.load(open("art/esel/figur.json"))
    cfg["cell"] = [CW, CH]
    json.dump(cfg, open("art/esel/figur.json", "w"), ensure_ascii=False, indent=2)
    print("geschrieben")


if __name__ == "__main__":
    main()
