"""Exportiert die Sprites nach Android: common/sprites/*.py -> JSON-Dateien fuer Kotlin.

Aufruf (im Projektordner):
    python tools/export_sprites_android.py             -> android/app/src/main/assets/sprites/
    python tools/export_sprites_android.py --out DIR   anderes Ausgabeziel
    python tools/export_sprites_android.py --check     nur pruefen und berichten, nichts schreiben

Pro Figur entsteht eine JSON-Datei (schwarz.json, orange.json, esel.json), dazu eine
manifest.json mit globalen Dingen: Schluesselfarbe, Fellfarben-Menue, Reihenfolge.
Die Dateien enthalten das *aufgeloeste* CHARACTER (dieselben Defaults wie
characters.load_characters) und alle SETS komplett - Kotlin muss kein Python-Default
kennen und keine .py-Module einlesen.

Der Export prueft nebenbei die Figuren durch: Namen aus CHARACTER existieren in den
Sprites jeder groessennutzten Ansicht, Zeilen passen in W x (BODY_H+FX_H), jedes
Glyph liegt in der Palette, Kopf-Anker (HEAD) und Effekt-Spalten (FX_COL) im Bild.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import characters  # noqa: E402  (import tkinter ohne Tk() ist ungefaehrlich)

DEFAULT_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                           "android", "app", "src", "main", "assets", "sprites")
FORMAT_VERSION = 1


def resolve(char_id, c):
    """CHARACTER + Looks in die Export-Form: Defaults aufgeloest, looks separat."""
    ch = {k: v for k, v in c.items() if k != "looks"}
    # load_characters hat die Defaults bereits gesetzt; sicherheitshalber nochmal pruefen
    for key in ("walk_ticks", "blink", "hop", "extras"):
        assert key in ch, f"{char_id}: Default {key} fehlt nach load_characters"
    return {"id": char_id, "character": ch, "can_recolor": characters.can_recolor(c),
            "looks": c["looks"]}


def check_char(char_id, ch, looks, problems):
    """Alle Querverweise der Figur durchgehen; Probleme sammeln, nicht abbrechen."""
    def err(msg):
        problems.append(f"{char_id}: {msg}")

    used_looks = set()
    for size, (look_name, zoom) in ch["sizes"].items():
        if look_name not in looks:
            err(f"Groesse {size} zeigt auf unbekannte Ansicht {look_name!r}")
        elif not isinstance(zoom, int) or zoom < 1:
            err(f"Groesse {size}: ungerader Zoom-Faktor {zoom!r}")
        else:
            used_looks.add(look_name)
    for size in ("klein", "mittel", "gross"):
        if size not in ch["sizes"]:
            err(f"Groesse {size!r} fehlt in sizes")

    def sprite_names():
        yield "walk", ch["walk"]
        yield "sit", ch["sit"]
        yield "sleep", ch["sleep"]
        yield "jump", ch["jump"]
        yield "drag", ch["drag"]
        yield "blink", [ch["blink"]]
        yield "hop", [ch["hop"]]
        for seq_name, seq in ch["extras"].items():
            yield f"extra:{seq_name}", [n for n, _ in seq]

    for look_name, look in looks.items():
        W, H = look["W"], look["BODY_H"] + look["FX_H"]
        sprites_, palette, head = look["SPRITES"], look["PALETTE"], look.get("HEAD", {})
        for what, names in sprite_names():
            if look_name not in used_looks:
                continue  # nur die Ansichten pruefen, die die Groessen auch nutzen
            for n in names:
                if n not in sprites_:
                    err(f"{look_name}: {what} referenziert fehlendes Sprite {n!r}")
        for n, rows in sprites_.items():
            if len(rows) > H:
                err(f"{look_name}/{n}: {len(rows)} Zeilen > Bildhoehe {H}")
            for y, r in enumerate(rows):
                if len(r) > W:
                    err(f"{look_name}/{n}: Zeile {y} ist {len(r)} > W {W}")
                for g in set(r):
                    if g != "." and g not in palette:
                        err(f"{look_name}/{n}: Glyph {g!r} nicht in der Palette")
            if n in head:
                hx, hy = head[n]
                if not (0 <= hx < W and 0 <= hy < H):
                    err(f"{look_name}/{n}: HEAD-Anker ({hx},{hy}) ausserhalb {W}x{H}")
        for fx_name, rows in look["FX"].items():
            for y, r in enumerate(rows):
                if len(r) > W:
                    err(f"{look_name}: FX {fx_name} Zeile {y} ist {len(r)} > W {W}")
                for g in set(r):
                    if g != "." and g not in palette:
                        err(f"{look_name}: FX {fx_name} Glyph {g!r} nicht in der Palette")
        for prefix in look.get("FX_COL", {}):
            col = look["FX_COL"][prefix]
            if not (0 <= col < W):
                err(f"{look_name}: FX_COL[{prefix!r}]={col} ausserhalb 0..{W - 1}")
        for name in look.get("HEAD", {}):
            if name not in sprites_:
                err(f"{look_name}: HEAD kennt unbekanntes Sprite {name!r}")


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, sort_keys=True, separators=(",", ":"))
    # Roundtrip: Datei muss beim Einlesen wieder exakt der Struktur entsprechen
    with open(path, encoding="utf-8") as f:
        back = json.load(f)
    if back != json.loads(json.dumps(data, sort_keys=True)):
        raise SystemExit(f"Roundtrip-Fehler in {path}")
    return os.path.getsize(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=DEFAULT_OUT, help="Zielordner (Default: android-Assets)")
    ap.add_argument("--check", action="store_true", help="nur pruefen, nichts schreiben")
    args = ap.parse_args()

    problems = []
    exported = []
    for char_id, c in characters.CHARACTERS.items():  # schon sortiert: order, dann label
        data = resolve(char_id, c)
        mine = []
        check_char(char_id, data["character"], data["looks"], mine)
        problems += mine
        if mine:
            continue
        if not args.check:
            os.makedirs(args.out, exist_ok=True)
            n_sprites = sum(len(l["SPRITES"]) for l in data["looks"].values())
            size = dump(os.path.join(args.out, f"{char_id}.json"), data)
            exported.append((char_id, len(data["looks"]), n_sprites, size))

    manifest = {"format": FORMAT_VERSION, "key_color": characters.KEY,
                "colors": [[label, col] for label, col in characters.COLORS],
                "characters": list(characters.CHARACTERS)}
    if problems:
        print("Fehler - nichts geschrieben:")
        for p in problems:
            print("  -", p)
        return 1

    if args.check:
        print("Pruefung ok:", ", ".join(characters.CHARACTERS), "-",
              "keine Verweisfehler gefunden")
        return 0

    msize = dump(os.path.join(args.out, "manifest.json"), manifest)
    print(f"geschrieben nach {os.path.relpath(args.out)}:")
    for char_id, n_looks, n_sprites, size in exported:
        print(f"  {char_id}.json: {n_looks} Ansicht(en), {n_sprites} Bilder, {size / 1024:.0f} KiB")
    print(f"  manifest.json: {msize} Bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
