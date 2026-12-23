"""Misst in den Serien-Screenshots die Oberkante der Katze (dunkle Pixel).

Aufruf: .venv/bin/python tools/hop_analysis.py .tmp/hop
Reiner Standardbibliothek-PNG-Decoder (Filter 0-4), weil kein PIL im venv.
Die Katze sitzt bei y ~ 2374 (Ruhe) und huepft auf ~ 2324; Navigationsleiste
(dunkel!) und Statuszeile werden ueber den y-Bereich ausgeschlossen.
"""
import glob
import os
import struct
import sys
import zlib

Y0, Y1, STEP = 2280, 2556, 3


def decode_png(path):
    d = open(path, "rb").read()
    pos, idat = 8, b""
    w = h = colortype = 0
    while pos < len(d):
        ln = struct.unpack(">I", d[pos:pos + 4])[0]
        typ = d[pos + 4:pos + 8]
        data = d[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, _, colortype, _, _, _ = struct.unpack(">IIBBBBB", data)
        elif typ == b"IDAT":
            idat += data
        elif typ == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(idat)
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[colortype]
    stride = w * ch
    out = [bytearray(stride)] * h
    prev = bytearray(stride)

    def paeth(a, b, c):
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)

    rp = 0
    for y in range(h):
        f = raw[rp]
        rp += 1
        line = bytearray(raw[rp:rp + stride])
        rp += stride
        if f == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                c = prev[i - ch] if i >= ch else 0
                line[i] = (line[i] + paeth(a, prev[i], c)) & 255
        out[y] = line
        prev = line
    return w, h, ch, out


def cat_top(w, ch, rows):
    """Oberste Zeile mit neutralem Dunkel (Katzenfell, r~g~b < 60) im Katzen-Y-Bereich.
    Herz-Rand (#26050a) hat rotbraune Abweichung und wird so nicht mitgezaehlt."""
    for y in range(Y0, Y1, 1):
        row = rows[y]
        for x in range(0, w, STEP):
            o = x * ch
            r, g, b = row[o], row[o + 1], row[o + 2]
            if r < 60 and g < 60 and b < 60 and abs(r - g) < 10 and abs(g - b) < 10:
                return y
    return None


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else ".tmp/hop"
    files = sorted(glob.glob(os.path.join(folder, "f*.png")))
    tops = []
    for f in files:
        w, h, ch, rows = decode_png(f)
        tops.append((os.path.basename(f), cat_top(w, ch, rows)))
    rest = [t for _, t in tops if t]
    base = max(rest) if rest else 0
    for name, t in tops:
        mark = ""
        if t and base - t > 12:
            mark = f"  <-- {base - t} px hoeher als Ruhelage"
        print(f"{name}: Katze oben bei y={t}{mark}")


if __name__ == "__main__":
    main()
