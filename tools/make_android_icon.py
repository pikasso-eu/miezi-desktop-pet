#!/usr/bin/env python3
"""Baut aus dem neuen Kätzchen-Bild das komplette Android-Icon.

  python3 tools/make_android_icon.py                     -> Res-Layer, Store-Icon, Vorschau
  python3 tools/make_android_icon.py pfad/zum/bild.png   -> eine andere Quelle

Die Quelle (`neues_android_app_icon/cat_icon.jpeg`) zeigt die sitzende Katze mit dem
Pixelherz auf pastellfarbenem Mint. Das Werkzeug

  1. halbiert das 2048er-Bild hart auf 1024 (bei Pixelkunst die einzige Verkleinerung
     ohne Kantenfraß),
  2. legt den Hintergrund frei – als Flutfüllung von außen, nicht als Farbfilter über
     das ganze Bild: das creme Fell (#f7f0e6) ist vom Mint (#d3ebe9) nur rund 44
     Farbwerte entfernt, ein globaler Filter fräße die Brust aus dem Bild,
  3. setzt das Motiv in die Adaptive-Ebenen 108 … 432 px (mdpi … xxxhdpi) und in die
     Monochrome-Ebene – so groß, dass jeder einzelne bemalte Pixel im sichtbaren Kreis
     liegt (Herzspitze und Pfoten dürfen kein Launcher anschneidet),
  4. schreibt das Store-Icon 512 × 512 mit Mint als Grund (Play rundet selbst),
  5. legt eine Kontrolle bei: dieselbe Grafik durch Kreis-, Quadrat- und Squircle-Maske.

Der Hintergrund bleibt eine reine Farbressource (`ic_launcher_background` in
`res/values/colors.xml`), damit das Mint jederzeit mit einer Zeile änderbar ist.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")
MINT = (211, 235, 233, 255)                       # #d3ebe9, auch ic_launcher_background
DPI = [("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)]
SAFE = 0.315                                       # sichere Zone: 34 dp Radius von 108 dp
                                                               # (Google nennt 66 dp, sichtbar sind 72 dp)


def load(path):
    """JPEG oder PNG, hart auf die Hälfte gesetzt – Pillow kann beides."""
    im = Image.open(path).convert("RGBA")
    if im.width >= 2048:
        im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    return im


def key_background(im, thresh=70):
    """Hintergrund durchsichtig – von vier Randpunkten aus, zusammenhangend.

    Pillow vergleicht jede Flutfuellung gegen den Startpunkt, darum bleibt das helle
    Fell im Inneren sicher stehen: es haengt nicht mit dem Rand zusammen.
    """
    w, h = im.size
    for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2)]:
        ImageDraw.floodfill(im, xy, (0, 0, 0, 0), thresh=thresh)
    return im


def reach(im):
    """Weitester bemalter Pixel vom Mittelpunkt – in Bildpunkten des Motivs."""
    w, h = im.size
    alpha = im.getchannel("A").load()
    cx, cy, best = w / 2.0, h / 2.0, 0.0
    for y in range(h):
        for x in range(w):
            if alpha[x, y]:
                d = (x - cx) ** 2 + (y - cy) ** 2
                if d > best:
                    best = d
    return best ** 0.5


def fit(im, canvas, maxr, safe_ratio=SAFE, base_fill=1.0):
    """Seitenskala so gross wie moeglich, ohne dass ein Pixel aus dem Kreis ragt."""
    base = canvas / 108.0 * base_fill
    return min(base_fill, (canvas * safe_ratio) / (maxr * base)) * base


def layer(im, side, scale, black=False):
    """Eine Adaptive-Ebene: Motiv hart skaliert, Mittelpunkt ins Zentrum der Kante."""
    w, h = im.size
    tw, th = max(1, int(w * scale)), max(1, int(h * scale))
    art = im.resize((tw, th), Image.NEAREST)
    if black:
        solid = Image.new("RGBA", art.size, (0, 0, 0, 0))
        solid.putalpha(art.getchannel("A"))
        art = solid
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(art, ((side - tw) // 2, (side - th) // 2), art)
    return out


def store_icon(im, maxr, size=512):
    """Play-Icon: Mint als Grund, Motiv gross zentriert – Play rundet selbst."""
    w, h = im.size
    base = size * 0.94 / max(w, h)
    scale = min(base, (size * 0.44) / maxr)
    tw, th = int(w * scale), int(h * scale)
    out = Image.new("RGBA", (size, size), MINT)
    art = im.resize((tw, th), Image.NEAREST)
    out.paste(art, ((size - tw) // 2, (size - th) // 2), art)
    return out


def masks(im, scale108, path, side=288):
    """Kontrolle aus vorgehen.txt Punkt 5: dieselbe Grafik durch Kreis, abgerundetes
    Quadrat und Squircle. Der rote Kreis ist die Zone, die jeder Launcher zeigt –
    Herzspitze und Pfoten muessen innerhalb bleiben."""
    fg = layer(im, side, scale108 * side / 108.0)
    solid = Image.new("RGBA", (side, side), MINT)
    solid.alpha_composite(fg)
    strip = Image.new("RGBA", (side * 3 + 48, side + 24), (250, 246, 236, 255))
    r = side * SAFE
    for n, kind in enumerate(("Kreis", "Quadrat", "Squircle")):
        mask = Image.new("L", (side, side), 0)
        d = ImageDraw.Draw(mask)
        if kind == "Kreis":
            d.ellipse((0, 0, side - 1, side - 1), fill=255)
        elif kind == "Quadrat":
            d.rounded_rectangle((0, 0, side - 1, side - 1), radius=int(side * 0.22), fill=255)
        else:
            d.rounded_rectangle((0, 0, side - 1, side - 1), radius=int(side * 0.36), fill=255)
        tile = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        tile.paste(solid, (0, 0), mask)
        ImageDraw.Draw(tile).ellipse((side / 2 - r, side / 2 - r, side / 2 + r, side / 2 + r),
                                     outline=(196, 87, 74, 220), width=3)
        strip.alpha_composite(tile, (n * (side + 24), 12))
    strip.save(path)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        ROOT, "neues_android_app_icon", "cat_icon.jpeg")
    print("Quelle %s" % src)
    im = load(src)
    print("  %dx%d" % im.size)
    key_background(im)
    # Der Zahltest taugt nichts: das creme Fell ist vom Mint nur 44 Farbwerte entfernt,
    # der Zaehler haelt also halbe Brust fuer Hintergrund. Die Ecken sind der Beweis.
    corners = [im.getpixel(xy)[3] for xy in ((0, 0), (im.width - 1, 0), (0, im.height - 1),
                                             (im.width - 1, im.height - 1))]
    clear = sum(1 for y in range(0, im.height, 4) for x in range(0, im.width, 4)
                if not im.getpixel((x, y))[3]) * 100.0 / len(range(0, im.height, 4)) ** 2
    print("  Ecken alpha %s, frei sind %.0f%% der Flaeche" % (corners, clear))
    box = im.getbbox()
    im = im.crop(box)
    maxr = reach(im)
    print("  Motiv %dx%d, weitester bemalter Pixel %.1f vom Mittelpunkt" % (*im.size, maxr))

    # Kontrolle: auf Grau sieht man jeden stehen gelassenen Saum
    probe = Image.new("RGBA", im.size, (128, 128, 128, 255))
    probe.alpha_composite(im)
    probe.save("/tmp/cat-keyed.png")
    print("  Kontrolle: /tmp/cat-keyed.png")

    scale108 = fit(im, 108, maxr)
    masks(im, scale108, "/tmp/icon-masken.png")
    print("  Maskenprobe: /tmp/icon-masken.png")
    for name, side in DPI:
        scale = fit(im, side, maxr)
        for kind, black in (("ic_launcher_foreground", False), ("ic_launcher_monochrome", True)):
            d = os.path.join(RES, "drawable-%s" % name)
            os.makedirs(d, exist_ok=True)
            layer(im, side, scale, black).save(os.path.join(d, "%s.png" % kind))
        print("  %-7s %4d px, Motiv %.0f px hoch auf %d dp (%.0f%% der Kante)"
              % (name, side, im.height * scale, side, im.height * scale * 100 / side))

    icon = store_icon(im, maxr)
    store = os.path.join(ROOT, "art", "store", "icon-512.png")
    os.makedirs(os.path.dirname(store), exist_ok=True)
    icon.save(store)
    print("  Store-Icon %s" % store)


if __name__ == "__main__":
    main()
