"""Erzeugt art/moegliche_posen.svg: alle Posen einer Figur mit Dateiname, Pflicht/optional,
erlaubter Bildanzahl und Bedeutung - gezeigt an einem Figuren-Ordner (Standard: art/schwarz).

Aufruf (im Projektordner):  python tools/make_overview.py [art/schwarz]

Die Bilder werden als PNG eingebettet (keine externen Dateien), GitHub zeigt die SVG im README.
Die Texte kommen aus sheetlib.POSES - dieselbe Liste, nach der tools/convert_sheet.py prueft.
"""
import base64
import json
import os
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sheetlib as sl  # noqa: E402

ZOOM = 2
PAD = 16
TEXT_W = 420
ROW_GAP = 14
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
COL = {"bg": "#f6f6f8", "row": "#ffffff", "line": "#d8d8de", "text": "#222228", "dim": "#5c5c66",
       "must": "#b3261e", "opt": "#2e6b30", "cell": "#c9c9d2"}


def png_size(path):
    w, h, _ = sl.read_png(path)
    return w, h


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(sl.ART_DIR, "schwarz")
    with open(os.path.join(folder, sl.FIGURE_JSON), encoding="utf-8") as f:
        conf = json.load(f)
    cw, ch = conf["cell"]
    rows = []  # (datei, pflicht, anzahl, name, bedeutung, pfad oder None)
    for key, need, lo, hi, label, meaning in sl.POSES:
        count = f"{lo} Bild" if lo == hi == 1 else f"{lo}–{hi} Bilder"
        if key == "extra_*":
            extras = sorted(f[:-4] for f in os.listdir(folder) if f.startswith("extra_") and f.endswith(".png"))
            order = list(conf.get("extras", {}))
            extras.sort(key=lambda e: (order.index(e[6:]) if e[6:] in order else len(order), e))
            for i, e in enumerate(extras):
                rows.append((e + ".png", False, count, f"{label}: {e[6:]}",
                             meaning if i == 0 else "Ablauf und Dauer: \"extras\" in figur.json",
                             os.path.join(folder, e + ".png")))
            if not extras:
                rows.append(("extra_<name>.png", False, count, label, meaning, None))
            continue
        path = os.path.join(folder, key + ".png")
        rows.append((key + ".png", need, count, label, meaning, path if os.path.exists(path) else None))

    max_w = max([png_size(r[5])[0] for r in rows if r[5]] + [cw])
    width = PAD * 3 + TEXT_W + max_w * ZOOM
    out, y = [], PAD + 58
    for file, need, count, label, meaning, path in rows:
        img_h = (png_size(path)[1] if path else ch) * ZOOM
        h = max(img_h, 78) + 12
        out.append(f'<rect x="{PAD}" y="{y}" width="{width - 2 * PAD}" height="{h}" rx="6" '
                   f'fill="{COL["row"]}" stroke="{COL["line"]}"/>')
        tx = PAD + 12
        out.append(f'<text x="{tx}" y="{y + 24}" font-size="17" font-weight="600" fill="{COL["text"]}">'
                   f'{escape(label)}</text>')
        badge, color = ("Pflicht", COL["must"]) if need else ("optional", COL["opt"])
        out.append(f'<text x="{tx}" y="{y + 44}" font-size="13" fill="{COL["dim"]}">'
                   f'<tspan font-family="Consolas, monospace" fill="{COL["text"]}">{escape(file)}</tspan>'
                   f'  ·  <tspan fill="{color}" font-weight="600">{badge}</tspan>  ·  {escape(count)}</text>')
        out.append(f'<text x="{tx}" y="{y + 64}" font-size="13" fill="{COL["dim"]}">{escape(meaning)}</text>')
        ix, iy = PAD * 2 + TEXT_W, y + 6 + (h - 12 - img_h) // 2
        if path:
            w, hh = png_size(path)
            data = base64.b64encode(open(path, "rb").read()).decode("ascii")
            if not file.startswith("fx_"):  # Bildgrenzen im Streifen zeigen
                for i in range(w // cw):
                    out.append(f'<rect x="{ix + i * cw * ZOOM}" y="{iy}" width="{cw * ZOOM}" height="{ch * ZOOM}" '
                               f'fill="none" stroke="{COL["cell"]}" stroke-dasharray="4 3"/>')
            out.append(f'<image x="{ix}" y="{iy}" width="{w * ZOOM}" height="{hh * ZOOM}" '
                       f'image-rendering="pixelated" style="image-rendering:pixelated;image-rendering:crisp-edges" '
                       f'href="data:image/png;base64,{data}"/>')
        else:
            out.append(f'<text x="{ix}" y="{y + h // 2 + 5}" font-size="13" fill="{COL["dim"]}">'
                       f'(bei dieser Figur nicht vorhanden – die App nimmt ein Ersatzbild)</text>')
        y += h + ROW_GAP
    height = y + PAD
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="{FONT}">',
            f'<rect width="{width}" height="{height}" fill="{COL["bg"]}"/>',
            f'<text x="{PAD}" y="{PAD + 22}" font-size="22" font-weight="700" fill="{COL["text"]}">'
            f'Mögliche Posen – am Beispiel {escape(conf["name"])}</text>',
            f'<text x="{PAD}" y="{PAD + 44}" font-size="13" fill="{COL["dim"]}">'
            f'Eine PNG-Datei pro Pose im Ordner art/&lt;figur&gt;/, Bilder nebeneinander, jedes '
            f'{cw} × {ch} Pixel, Blick nach rechts, Füße auf der Unterkante. Gestrichelt: Bildgrenzen.</text>']
    path = os.path.join(sl.ART_DIR, "moegliche_posen.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(head + out + ["</svg>"]) + "\n")
    print("geschrieben:", path)


if __name__ == "__main__":
    main()
