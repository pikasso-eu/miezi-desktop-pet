#!/usr/bin/env python3
"""Erzeugt docs/figuren.png: alle Figuren in Lauf-, Sitz- und Schlafpose fuer die README.

Aufruf im Projektordner:  python tools/make_showcase.py
"""
import sys
sys.path.insert(0, "common"); sys.path.insert(0, "tools")
from characters import CHARACTERS, compose, PUPIL, PUPIL_COLOR
from sheetlib import write_png

BG = (238, 240, 242, 255)
EDGE = (210, 214, 218, 255)
S = 2
PAD, GAP, FIG_GAP = 10, 12, 26

def hexrgb(c):
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)

def pose_img(look, name, fx):
    grid = compose(look, name, False, fx=fx)
    pal = {k: hexrgb(v) for k, v in look["PALETTE"].items()}
    pal[PUPIL] = hexrgb(PUPIL_COLOR)
    out = []
    for row in grid:
        out.append([(0, 0, 0, 0) if ch == "." else pal[ch] for ch in row])
    return out

def scaled(img):
    out = []
    for row in img:
        srow = [c for c in row for _ in range(S)]
        out.append(list(srow))
        out.append(list(srow))
    return out

FIGS = [("schwarz", [("walk1", None), ("sit1", "heart"), ("sleep1", "zzz")]),
        ("orange",  [("walk0", None), ("sit", "heart"), ("sleep0", "zzz")]),
        ("esel",    [("walk1", None), ("sit1", "heart"), ("sleep1", "zzz")]),
        ("bunny",   [("walk1", None), ("sit1", "heart"), ("sleep1", "zzz")])]

cards = []
for fid, poses in FIGS:
    look = CHARACTERS[fid]["looks"]["std"]
    imgs = [scaled(pose_img(look, n, fx)) for n, fx in poses]
    w = sum(len(i[0]) for i in imgs) + GAP * (len(imgs) - 1)
    h = max(len(i) for i in imgs)
    cards.append((imgs, w, h))

CW = sum(c[1] for c in cards) + PAD * 2 * len(cards) + FIG_GAP * (len(cards) - 1)
CH = max(c[2] for c in cards) + PAD * 2
canvas = [[BG] * CW for _ in range(CH)]
x = PAD
for imgs, w, h in cards:
    for y in range(CH):                      # Randkarte
        for xx in range(x - PAD, x + w + PAD):
            if y < 2 or y >= CH - 2 or xx == x - PAD or xx >= x + w + PAD - 1:
                canvas[y][xx] = EDGE
    px = x
    for img in imgs:
        oy = PAD + h - len(img)              # unten buendig (Bodenkante)
        for y, row in enumerate(img):
            for xx, c in enumerate(row):
                if c[3]:
                    canvas[oy + y][px + xx] = c
        px += len(img[0]) + GAP
    x += w + PAD + FIG_GAP
write_png("docs/figuren.png", canvas)
print("docs/figuren.png", CW, "x", CH)
