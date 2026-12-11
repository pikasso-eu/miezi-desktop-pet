"""Schreibt eine fertige Figur (common/sprites/<id>.py) als Figuren-Ordner art/<id>/:
figur.json + ein Bildstreifen (PNG) pro Pose - das Format, das tools/convert_sheet.py liest
und das man z.B. in Piskel als Spritesheet bearbeiten kann.

Aufruf (im Projektordner):
    python tools/make_strips.py schwarz --rim "#5a5363"
    python tools/make_strips.py orange --out C:/temp/orange      (anderer Zielordner)

Ein vorhandener Ordner wird nicht ueberschrieben (sonst gingen Aenderungen verloren),
ausser mit --force. Benutzt wird der volle Satz (Groesse "Mittel").
"""
import argparse
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
import sheetlib as sl  # noqa: E402

CLEAR = (0, 0, 0, 0)


def rgba(c):
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)


def strip(look, names):
    """Bilder nebeneinander, jedes W x BODY_H, unten buendig."""
    w, h = look["W"], look["BODY_H"]
    out = [[CLEAR] * (w * len(names)) for _ in range(h)]
    for i, name in enumerate(names):
        rows = look["SPRITES"][name]
        top = h - len(rows)
        for y, line in enumerate(rows):
            for x, c in enumerate(line):
                if c != ".":
                    out[top + y][i * w + x] = rgba(look["PALETTE"][c])
    return out


def glyph(look, name):
    return [[CLEAR if c == "." else rgba(look["PALETTE"][c]) for c in line] for line in look["FX"][name]]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("id", help="Figur in common/sprites, z.B. schwarz")
    ap.add_argument("--out", help="Zielordner (Standard: art/<id>)")
    ap.add_argument("--rim", help="Randfarbe fuer figur.json, z.B. \"#5a5363\" (siehe README)")
    ap.add_argument("--force", action="store_true", help="vorhandenen Ordner ueberschreiben")
    a = ap.parse_args()

    mod = importlib.import_module("sprites." + a.id)
    C = mod.CHARACTER
    look_name = C["sizes"]["mittel"][0]
    look = mod.SETS[look_name]
    if "heart" not in look["FX"] or "z" not in look["FX"]:
        raise SystemExit(f"{a.id}: Effekte 'heart' und 'z' fehlen - diese Figur passt nicht ins Ordner-Format")
    out = a.out or os.path.join(sl.ART_DIR, a.id)
    if os.path.exists(os.path.join(out, sl.FIGURE_JSON)) and not a.force:
        raise SystemExit(f"{out} gibt es schon - nichts ueberschrieben (mit --force trotzdem)")
    os.makedirs(out, exist_ok=True)

    def unique(seq):
        return list(dict.fromkeys(seq))

    strips = {"walk": C["walk"], "sit": C["sit"], "sleep": unique(C["sleep"])}
    # optionale Posen nur, wenn die Figur eigene Bilder hat (sonst Ersatzbilder wie in der App)
    if C["blink"] != C["sit"][0]:
        strips["blink"] = [C["blink"]]
    for key in ("jump", "drag"):
        if C[key] != [C["walk"][0]]:
            strips[key] = C[key]
    for key, names in strips.items():
        sl.write_png(os.path.join(out, key + ".png"), strip(look, names))
    sl.write_png(os.path.join(out, "fx_heart.png"), glyph(look, "heart"))
    sl.write_png(os.path.join(out, "fx_z.png"), glyph(look, "z"))
    extras = {}
    for base, seq in C["extras"].items():
        names = unique(n for n, _ in seq)
        sl.write_png(os.path.join(out, f"extra_{base}.png"), strip(look, names))
        extras[base] = [[names.index(n) + 1, t] for n, t in seq]

    mittel = C["sizes"]["mittel"]
    conf = {
        "name": C["label"],
        "order": C.get("order", 50),
        "cell": [look["W"], look["BODY_H"]],
        "walk_ticks": C.get("walk_ticks", 2),
        "sizes": {k: v[1] for k, v in C["sizes"].items()},
        "small_from_half": C["sizes"]["klein"][0] != mittel[0],
        "rim": a.rim,
        "hop": f"sit{C['sit'].index(C['hop']) + 1}" if C.get("hop") in C["sit"] else None,
        "extras": extras,
    }
    conf = {k: v for k, v in conf.items() if v is not None}
    lines = ["{"]
    items = list(conf.items())
    for i, (k, v) in enumerate(items):
        end = "," if i < len(items) - 1 else ""
        if k == "extras" and v:
            lines.append('  "extras": {')
            ex = list(v.items())
            for j, (name, seq) in enumerate(ex):
                lines.append(f"    {json.dumps(name)}: {json.dumps(seq)}" + ("," if j < len(ex) - 1 else ""))
            lines.append("  }" + end)
        else:
            lines.append(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}{end}")
    lines.append("}")
    with open(os.path.join(out, sl.FIGURE_JSON), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"geschrieben: {out} ({', '.join(sorted(os.listdir(out)))})")


if __name__ == "__main__":
    main()
