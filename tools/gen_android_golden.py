"""Erzeugt die Golden-Referenzbilder fuer den Kotlin-Renderer (M1).

Aufruf (im Projektordner, mit dem Projektvenv):
    .venv/bin/python tools/gen_android_golden.py

Die Bilder landen in android/app/src/test/resources/golden/ und vergleicht der
Test SpritesGoldenTest Pixel fuer Pixel mit dem Kotlin-Renderer. Bewusst ohne
Tk: die Pixelsemantik von characters.grid_to_photo wird 1:1 nachgebaut
(ganzzahlige Skalierung, Palettenfarben, "." und Schluesselfarbe -> voll
transparent) und als RGBA-PNG mit reiner Standardbibliothek geschrieben.

Posenliste = dieselbe Ableitung wie --preview in miezi_linux.py:
vier Laufbilder, Sitzen+Herz, Blinzeln, Schlafen+Zzz, Huepfen+Herz, Extras.
Extras werden nach Namen sortiert abgearbeitet, damit Python und Kotlin in
derselben Reihenfolge zeichnen.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import characters  # noqa: E402

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                       "android", "app", "src", "test", "resources", "golden")
KEY = characters.KEY.lower()
GAP = 2  # transparente Spalten zwischen den Posen (x scale)


def poses(ch):
    """Dieselbe Posen-Ableitung wie preview() in miezi_linux.py."""
    shots = [(n, False, None, 0) for n in (ch["walk"] * 2)[:4]]
    shots += [(ch["sit"][0], False, "heart", 1), (ch["blink"], False, None, 0),
              (ch["sleep"][0], False, "zzz", 1), (ch["sleep"][-1], True, "zzz", 2),
              (ch["jump"][-1], True, "heart", 1)]
    for key in sorted(ch["extras"]):
        shots += [(n, False, None, 0) for n in sorted({f for f, _ in ch["extras"][key]})]
    return shots


def argb(hexcol):
    return 0xFF000000 | int(hexcol[1:3], 16) << 16 | int(hexcol[3:5], 16) << 8 | int(hexcol[5:7], 16)


def render_strip(char_id, scale=1, color=None):
    """Alle Posen einer Figur nebeneinander; liefert (breite, hoehe, ARGB-Reihen)."""
    ch = characters.CHARACTERS[char_id]
    look = characters.recolor(ch, ch["looks"]["std"], color)
    pal = {k: (0 if v.lower() == KEY else argb(v)) for k, v in look["PALETTE"].items()}
    W, H = look["W"], look["BODY_H"] + look["FX_H"]
    cw, chh, gap = W * scale, H * scale, GAP * scale
    shots = poses(ch)
    width = len(shots) * cw + (len(shots) - 1) * gap
    px = [0] * (width * chh)
    x0 = 0
    for name, facing, fx, phase in shots:
        grid = characters.compose(look, name, facing, fx, phase)
        for y in range(H):
            row = grid[y]
            for x in range(W):
                v = pal.get(row[x], 0)  # "." -> transparent; Schluesselfarbe -> 0 (s. pal)
                for dy in range(scale):
                    base = (y * scale + dy) * width + x0 + x * scale
                    for dx in range(scale):
                        px[base + dx] = v
        x0 += cw + gap
    return width, chh, px


def write_png(path, width, height, px):
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # Filter None
        for v in px[y * width:(y + 1) * width]:
            raw += bytes(((v >> 16) & 255, (v >> 8) & 255, v & 255, (v >> 24) & 255))  # RGBA
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = [("schwarz_poses", "schwarz", 1, None),
            ("schwarz_scale2", "schwarz", 2, None),
            ("schwarz_grau", "schwarz", 1, "#8c8c94"),
            ("orange_poses", "orange", 1, None),
            ("esel_poses", "esel", 1, None),
            ("esel_grau", "esel", 1, "#8c8c94")]
    for name, char_id, scale, color in jobs:
        w, h, px = render_strip(char_id, scale, color)
        path = os.path.join(OUT_DIR, f"{name}.png")
        write_png(path, w, h, px)
        print(f"{os.path.relpath(path)}: {w}x{h}, {os.path.getsize(path) // 1024 + 1} KiB")


if __name__ == "__main__":
    main()
