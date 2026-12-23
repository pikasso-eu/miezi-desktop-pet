"""M3-Auswertung der Serien-Screenshots: laeuft die Katze (x-Wanderung),
schlaeft sie (Zzz-hell-lila ueber dem Kopf)?

Aufruf: .venv/bin/python tools/m3_behavior.py .tmp/m3
"""
import glob
import os
import sys

from hop_analysis import Y0, Y1, decode_png

ZZZ = (0xB3, 0xA3, 0xE6)   # helles Zzz-Lila aus der Palette


def analyze(w, ch, rows):
    """Liefert (katzen_x_mitte, zzz_anzahl) im Katzen-Y-Bereich."""
    xs, zzz = [], 0
    for y in range(Y0, Y1):
        row = rows[y]
        for x in range(0, w, 2):
            o = x * ch
            r, g, b = row[o], row[o + 1], row[o + 2]
            if r < 60 and g < 60 and b < 60 and abs(r - g) < 10 and abs(g - b) < 10:
                xs.append(x)
            elif abs(r - ZZZ[0]) < 24 and abs(g - ZZZ[1]) < 24 and abs(b - ZZZ[2]) < 24:
                zzz += 1
    cx = (min(xs) + max(xs)) // 2 if xs else None
    return cx, zzz


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else ".tmp/m3"
    files = sorted(glob.glob(os.path.join(folder, "f*.png")))
    prev = None
    for f in files:
        w, h, ch, rows = decode_png(f)
        cx, zzz = analyze(w, ch, rows)
        tags = []
        if zzz > 6:
            tags.append("SCHLAFT (Zzz)")
        if prev is not None and cx is not None and abs(cx - prev) > 25:
            tags.append(f"GEHT ({prev}->{cx})")
        state = " ".join(tags)
        print(f"{os.path.basename(f)}: x={cx} zzz={zzz} {state}")
        if cx is not None:
            prev = cx


if __name__ == "__main__":
    main()
