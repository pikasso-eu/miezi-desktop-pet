#!/usr/bin/env python3
"""Erzeugt docs/figuren.gif: die vier Figuren laufen, sitzen, schlafen (echte Frames).

Ablauf in einer Endlosschleife (2,5 Bilder/s = ein Viertel des Tempos): 12 Bilder laufen, 8 Bilder sitzen
( Herz wippt, Blick wechselt ), 12 Bilder schlafen ( atmen, Zzz steigen ).
Braucht ffmpeg fuer die Farbpaletten-Erzeugung.
Aufruf im Projektordner:  python tools/make_anim.py
"""
import os, subprocess, sys
sys.path.insert(0, "common"); sys.path.insert(0, "tools")
from characters import CHARACTERS, compose, PUPIL, PUPIL_COLOR
from sheetlib import write_png

BG = (238, 240, 242, 255)
EDGE = (210, 214, 218, 255)
S, PAD, GAP, FIG_GAP = 2, 10, 12, 26
TMP = ".tmp/gifframes"

POSES = {
    "schwarz": {"walk": ["walk%d" % i for i in range(1, 7)], "sit": ["sit1", "sit2"],
                "sleep": ["sleep1", "sleep2"]},
    "orange":  {"walk": ["walk%d" % i for i in range(4)], "sit": ["sit"],
                "sleep": ["sleep0", "sleep1"]},
    "esel":    {"walk": ["walk%d" % i for i in range(1, 7)], "sit": ["sit1", "sit2"],
                "sleep": ["sleep1", "sleep2"]},
    "bunny":   {"walk": ["walk%d" % i for i in range(1, 7)], "sit": ["sit1", "sit2"],
                "sleep": ["sleep1", "sleep2"]},
}
ORDER = ["schwarz", "orange", "esel", "bunny"]

def hexrgb(c):
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)

def pose_img(look, name, fx, phase):
    grid = compose(look, name, False, fx=fx, fx_phase=phase)
    pal = {k: hexrgb(v) for k, v in look["PALETTE"].items()}
    pal[PUPIL] = hexrgb(PUPIL_COLOR)
    return [[(0, 0, 0, 0) if ch == "." else pal[ch] for ch in row] for row in grid]

def scaled(img):
    out = []
    for row in img:
        srow = [c for c in row for _ in range(S)]
        out.append(list(srow)); out.append(list(srow))
    return out

# Kartenmasse (Layout wie figuren.png: pro Figur drei Posen nebeneinander)
cards = []
for fid in ORDER:
    look = CHARACTERS[fid]["looks"]["std"]
    imgs = [scaled(pose_img(look, POSES[fid]["walk"][0], None, 0)),
            scaled(pose_img(look, POSES[fid]["sit"][0], "heart", 0)),
            scaled(pose_img(look, POSES[fid]["sleep"][0], "zzz", 0))]
    w = sum(len(i[0]) for i in imgs) + GAP * (len(imgs) - 1)
    cards.append((w, max(len(i) for i in imgs)))
CW = sum(c[0] for c in cards) + PAD * 2 * len(cards) + FIG_GAP * (len(cards) - 1)
CH = max(c[1] for c in cards) + PAD * 2

def frame(specs):
    """specs: figur -> {walk|sit|sleep: (posename, fx, phase)}; malt die komplette Karte."""
    canvas = [[BG] * CW for _ in range(CH)]
    x = PAD
    for (fid, (w, h)) in zip(ORDER, cards):
        for y in range(CH):
            for xx in range(x - PAD, x + w + PAD):
                if y < 2 or y >= CH - 2 or xx == x - PAD or xx >= x + w + PAD - 1:
                    canvas[y][xx] = EDGE
        look = CHARACTERS[fid]["looks"]["std"]
        px = x
        for slot in ("walk", "sit", "sleep"):
            name, fx, phase = specs[fid][slot]
            img = scaled(pose_img(look, name, fx, phase))
            oy = PAD + h - len(img)
            for y, row in enumerate(img):
                for xx, c in enumerate(row):
                    if c[3]:
                        canvas[oy + y][px + xx] = c
            px += len(img[0]) + GAP
        x += w + PAD + FIG_GAP
    return canvas

def spec(active, f):
    """alle drei Spalten; die aktive Spalte bekommt Pose/Fx/Phase des Augenblicks."""
    sp = {}
    for fid in ORDER:
        p = POSES[fid]
        sp[fid] = {"walk": (p["walk"][f % len(p["walk"])], None, 0),
                   "sit":  (p["sit"][(f // 4) % len(p["sit"])], "heart", f % 2),
                   "sleep": (p["sleep"][(f // 4) % len(p["sleep"])], "zzz", f % 3)}
        if active == "sit":
            sp[fid]["walk"] = (p["walk"][0], None, 0)
            sp[fid]["sleep"] = (p["sleep"][0], "zzz", 0)
        if active == "walk":
            sp[fid]["sit"] = (p["sit"][0], "heart", 0)
            sp[fid]["sleep"] = (p["sleep"][0], "zzz", 0)
        if active == "sleep":
            sp[fid]["walk"] = (p["walk"][0], None, 0)
            sp[fid]["sit"] = (p["sit"][0], "heart", 0)
    return sp

os.makedirs(TMP, exist_ok=True)
N = 32
for f in range(N):
    active = "walk" if f < 12 else ("sit" if f < 20 else "sleep")
    write_png("%s/f%03d.png" % (TMP, f), frame(spec(active, f)))
print("Frames gerendert:", N)

pal = "/tmp/figuren-pal.png"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "2.5",
                "-i", TMP + "/f%03d.png", "-vf", "palettegen=stats_mode=diff", pal], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "2.5",
                "-i", TMP + "/f%03d.png", "-i", pal,
                "-lavfi", "paletteuse=dither=bayer:bayer_scale=4", "-loop", "0",
                "docs/figuren.gif"], check=True)
kb = os.path.getsize("docs/figuren.gif") // 1024
print("docs/figuren.gif", kb, "KB,", N, "Bilder = 12,8 s Schleife")
