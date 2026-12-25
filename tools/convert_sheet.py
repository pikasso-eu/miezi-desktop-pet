"""Macht aus einem Figuren-Ordner eine Figur fuer die App: common/sprites/<id>.py

Aufruf (im Projektordner):
    python tools/convert_sheet.py art/schwarz          eine Figur (id = Ordnername)
    python tools/convert_sheet.py --all                alle Ordner art/*/ mit figur.json
    python tools/convert_sheet.py art/schwarz --check  nur pruefen, nichts schreiben

Ein Figuren-Ordner enthaelt figur.json und pro Pose einen Bildstreifen (PNG): die Bilder
der Pose nebeneinander, jedes genau "cell" gross (z.B. 62 x 47), Tier schaut nach rechts,
Fuesse auf der Unterkante. Welche Dateien es gibt und welche Pflicht sind: siehe README.md
("Figuren bearbeiten") und die Uebersicht art/moegliche_posen.svg. Beispiel: art/schwarz/.

Frueheres Format (ein grosses Sheet + JSON mit "rows"), weiterhin lesbar:
    python tools/convert_sheet.py art/mein_tier.png mein_tier [--json art/mein_tier.json]
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sheetlib as sl

ANIMS = ("walk", "sit", "blink", "sleep", "jump", "drag", "fx", "extra")
MAGENTA = (255, 0, 255)  # macht unter Windows das Fenster durchsichtig - in Figuren verboten


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Problems:
    """Sammelt Fehler und Hinweise, damit man alle auf einmal sieht statt nur den ersten."""

    def __init__(self, label):
        self.label, self.errors, self.warnings = label, [], []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    def report(self):
        for m in self.errors:
            print(f"  FEHLER   {m}")
        for m in self.warnings:
            print(f"  Hinweis  {m}")
        if not self.errors and not self.warnings:
            print("  alles in Ordnung")
        return not self.errors


# --------------------------------------------------------------------------- Ordner-Format
def load_png(path, alpha_min, probs, name):
    """PNG -> Raster mit (r, g, b) oder None. Meldet Halbtransparenz und Magenta."""
    try:
        w, h, px = sl.read_png(path)
    except SystemExit as exc:
        probs.error(f"{name}: {exc}")
        return None
    semi = magenta = 0
    grid = []
    for y in range(h):
        line = []
        for x in range(w):
            r, g, b, a = px(x, y)
            if 0 < a < 255:
                semi += 1
            if a >= alpha_min and (r, g, b) == MAGENTA:
                magenta += 1
                a = 0
            line.append((r, g, b) if a >= alpha_min else None)
        grid.append(line)
    if semi:
        probs.warn(f"{name}: {semi} halbdurchsichtige Pixel – ab Deckkraft {alpha_min} zählen sie als "
                   f"deckend, darunter als durchsichtig (Kanten besser hart malen)")
    if magenta:
        probs.error(f"{name}: {magenta} Pixel in Magenta #ff00ff – die Farbe ist für Durchsichtigkeit "
                    f"reserviert, bitte eine andere nehmen")
    return grid


def read_folder(folder, conf, probs):
    """Liest art/<id>/*.png -> frames, fx, groups, extras (wie read_sheet)."""
    cw, ch = conf["cell"]
    alpha_min = conf.get("alpha_min", 128)
    rim = hex_rgb(conf["rim"]) if conf.get("rim") else None
    files = {f[:-4]: os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".png")}
    known = [p[0] for p in sl.POSES if not p[0].endswith("*")]
    for name in sorted(files):
        if name not in known and not name.startswith("extra_"):
            probs.warn(f"{name}.png: unbekannter Dateiname, wird ignoriert "
                       f"(erlaubt: {', '.join(known)}, extra_<name>)")

    frames, fx, groups, extras = {}, {}, {}, {}

    def strip(key, label, lo, hi):
        """Bildstreifen key.png -> Liste der Bildnamen (key1, key2, ...) oder None."""
        name = key + ".png"
        g = load_png(files[key], alpha_min, probs, name)
        if g is None:
            return None
        h, w = len(g), len(g[0])
        if h != ch:
            hint = " – mehrere Reihen? Alle Bilder in EINER Reihe nebeneinander speichern" if h % ch == 0 else ""
            probs.error(f"{name}: {h} Pixel hoch, erwartet {ch} (\"cell\" in {sl.FIGURE_JSON}){hint}")
            return None
        if w % cw:
            probs.error(f"{name}: {w} Pixel breit – das sind keine ganzen Bilder à {cw} Pixel "
                        f"({w // cw} Bilder und {w % cw} Pixel Rest)")
            return None
        base = key[6:] if key.startswith("extra_") else key
        names = []
        for i in range(w // cw):
            cell = [line[i * cw:(i + 1) * cw] for line in g]
            if not any(any(line) for line in cell):
                probs.error(f"{name}, Bild {i + 1}: leer")
                continue
            if key in sl.FEET_POSES and not any(cell[-1]):
                gap = next(k for k in range(1, ch + 1) if any(cell[-k]) or k == ch) - 1
                probs.warn(f"{name}, Bild {i + 1}: Füße nicht auf der Unterkante "
                           f"(unterste {gap} Zeile{'n' if gap != 1 else ''} leer) – die Figur schwebt")
            n = f"{base}{i + 1}"
            frames[n] = sl.add_rim(cell, rim) if rim else cell
            names.append(n)
        if names and not lo <= len(names) <= hi:
            probs.warn(f"{name}: {len(names)} Bilder, vorgesehen sind {lo}–{hi} ({label})")
        return names

    for key, need, lo, hi, label, _ in sl.POSES:
        if key == "extra_*":
            continue
        if key not in files:
            if need:
                probs.error(f"{key}.png fehlt – {label} ist Pflicht")
            continue
        if key.startswith("fx_"):
            g = load_png(files[key], alpha_min, probs, key + ".png")
            if g is not None:
                c = sl.crop(g)
                if c == [[None]]:
                    probs.error(f"{key}.png: leer")
                else:
                    fx[key[3:]] = c
            continue
        names = strip(key, label, lo, hi)
        if names:
            groups[key] = names

    # Einlagen: zuerst in der Reihenfolge aus figur.json, dann weitere Dateien alphabetisch
    seqs = conf.get("extras", {})
    found = [k[6:] for k in files if k.startswith("extra_")]
    for base in seqs:
        if base not in found:
            probs.error(f"\"extras\" in {sl.FIGURE_JSON} nennt {base!r}, aber extra_{base}.png fehlt")
    _, _, lo, hi, label, _ = sl.POSES[-1]
    for base in [b for b in seqs if b in found] + sorted(b for b in found if b not in seqs):
        if not re.fullmatch(r"[a-z][a-z0-9_]*", base):
            probs.error(f"extra_{base}.png: Name bitte nur aus Kleinbuchstaben, Ziffern und _")
            continue
        names = strip("extra_" + base, label, lo, hi)
        if not names:
            continue
        seq = seqs.get(base) or [[i + 1, 10] for i in range(len(names))]
        bad = [k for k, _ in seq if not 1 <= k <= len(names)]
        if bad:
            probs.error(f"\"extras\".{base} in {sl.FIGURE_JSON}: Bild {bad[0]} gibt es nicht "
                        f"(extra_{base}.png hat {len(names)} Bilder)")
            continue
        extras[base] = [(f"{base}{k}", ticks) for k, ticks in seq]
    return frames, fx, groups, extras, rim


# --------------------------------------------------------------------------- frueheres Sheet-Format
def read_sheet(sheet, conf, probs):
    """Ein grosses Sheet mit festem Raster, eine Zeile pro Animation (Beschreibung in conf["rows"])."""
    w, h, px = sl.read_png(sheet)
    cw, ch = conf["cell"]
    pix = conf.get("pixel", 1)
    gap = conf.get("gap", 0)  # Abstand zwischen Zellen in Sheet-Pixeln
    rim = hex_rgb(conf["rim"]) if conf.get("rim") else None
    alpha_min = conf.get("alpha_min", 128)

    def cell(row, col):
        x0, y0 = col * (cw * pix + gap), row * (ch * pix + gap)
        if x0 + cw * pix > w or y0 + ch * pix > h:
            raise SystemExit(f"Zelle Zeile {row + 1}, Spalte {col + 1} liegt ausserhalb des Sheets "
                             f"({w}x{h}) - stimmen cell/pixel/gap und die Anzahl der Bilder?")
        grid = []
        off = 0
        for gy in range(ch):
            line = []
            for gx in range(cw):
                mid = px(x0 + gx * pix + pix // 2, y0 + gy * pix + pix // 2)
                if pix > 1:
                    off += sum(1 for dy in range(pix) for dx in range(pix)
                               if px(x0 + gx * pix + dx, y0 + gy * pix + dy) != mid)
                line.append(mid[:3] if mid[3] >= alpha_min else None)
            grid.append(line)
        if off:
            probs.warn(f"Zeile {row + 1}, Bild {col + 1}: {off} Bildpunkte passen nicht ins "
                       f"{pix}x{pix}-Raster und gehen verloren")
        if not any(any(line) for line in grid):
            raise SystemExit(f"Zelle Zeile {row + 1}, Spalte {col + 1} ist leer")
        return grid

    frames, fx, groups, extras = {}, {}, {}, {}
    for r, row in enumerate(conf["rows"]):
        anim = row["anim"]
        if anim not in ANIMS:
            raise SystemExit(f"Zeile {r + 1}: unbekannte Animation {anim!r} (erlaubt: {', '.join(ANIMS)})")
        if anim == "fx":
            for i, name in enumerate(row["frames"]):
                fx[name] = sl.crop(cell(r, i))
            continue
        base = row["name"] if anim == "extra" else anim
        names = []
        for i in range(row["frames"]):
            n = f"{base}{i + 1}"
            g = cell(r, i)
            frames[n] = sl.add_rim(g, rim) if rim else g
            names.append(n)
        if anim == "extra":
            seq = row.get("seq") or [[i + 1, 10] for i in range(len(names))]
            extras[base] = [(f"{base}{k}", ticks) for k, ticks in seq]
        else:
            groups[anim] = names
    for need in ("walk", "sit", "sleep"):
        if need not in groups:
            probs.error(f"Pflicht-Animation fehlt: {need}")
    if "heart" not in fx or "z" not in fx:
        probs.error("Zeile mit anim \"fx\" und frames [\"heart\", \"z\"] fehlt")
    return frames, fx, groups, extras, rim


# --------------------------------------------------------------------------- gemeinsam
def build(conf, frames, fx, groups, extras, rim):
    """Bilder -> (CHARACTER, SETS) fuer common/sprites/<id>.py."""
    sizes = conf.get("sizes", {"klein": 1, "mittel": 2, "gross": 3})
    sets = {"std": sl.make_look(frames, fx, keep=(rim,) if rim else ())}
    char_sizes = {k: ("std", v) for k, v in sizes.items()}
    if conf.get("small_from_half"):  # "Klein" = eigene halbe Aufloesung statt Vergroesserung
        half = {n: sl.halve(g) for n, g in frames.items()}
        if rim:
            half = {n: sl.add_rim(g, rim) for n, g in half.items()}
        sets["lo"] = sl.make_look(half, {n: sl.crop(sl.halve(g)) for n, g in fx.items()},
                                  keep=(rim,) if rim else ())
        char_sizes["klein"] = ("lo", 1)

    sleep = groups["sleep"] * 2 if len(groups["sleep"]) == 1 else groups["sleep"][:2]
    character = {
        "label": conf["name"],
        "order": conf.get("order", 50),
        "sizes": char_sizes,
        "walk": groups["walk"], "walk_ticks": conf.get("walk_ticks", 2),
        "sit": groups["sit"],
        "blink": groups.get("blink", groups["sit"])[0],
        "sleep": sleep,
        "jump": groups.get("jump", [groups["walk"][0]]),
        "drag": groups.get("drag", [groups["walk"][0]]),
        "hop": conf.get("hop", groups["sit"][0]),
        "extras": extras,
    }
    if conf.get("gait"):
        # Fortbewegungsprofil ueber den Laufzyklus, eine Zahl pro Bild. Bei Tieren, deren
        # "Gang" ein Hoppsprung ist, rueckt x waehrend der Luftbilder schnell vor und beim
        # Kauern fast nicht. Hier landen die rohen Werte; normalisiert wird in
        # common/characters.py, damit der Durchschnitt wieder genau 1 ist (= altes Tempo).
        g = list(conf["gait"])
        if len(g) != len(groups["walk"]):
            probs.error(f"\"gait\": {len(g)} Werte, aber {len(groups['walk'])} Laufbilder")
        elif any(v <= 0 for v in g):
            probs.error("\"gait\": Werte muessen grosser als 0 sein (sonst steht das Tier still)")
        else:
            character["gait"] = [float(v) for v in g]
    if conf.get("fur") == "auto":
        # Menue "Farbe": alle gedeckten Mitteloene sind Fell (KI-Paletten ohne benannte
        # Farben). Helles Creme (Schnauze, ab Helligkeit 0.9) und dunkles (Maehne, Hufe,
        # Konturen, unter 0.3) bleiben aussen vor; recolor() skaliert die Helligkeit.
        import colorsys
        fur, count = set(), {}
        for look in sets.values():
            for k, c in look["PALETTE"].items():
                r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
                h, s, v = colorsys.rgb_to_hsv(r, g, b)
                if s < 0.23 and 0.3 <= v <= 0.9:
                    fur.add(k)
        for look in sets.values():
            for rows in look["SPRITES"].values():
                for line in rows:
                    for c in line:
                        if c in fur:
                            count[c] = count.get(c, 0) + 1
        # recolor() nutzt fur[0] als Grundton -> der haeufigste Fellton steht vorn.
        # Bei gleicher Haefigkeit nachzeichen den Palettenbuchstaben nach: die Fur-Liste
        # kommt aus einem set, dessen Reihenfolge per Hash randomisiert ist – ohne
        # zweiten Schluessel wuerde der Menue-Umfang zwischen Laeufen flackern (esel.json
        # erwischte es so: J/Y tauschten nur wegen des Seeds die Plaetze).
        character["fur"] = sorted(fur, key=lambda k: (-count.get(k, 0), k))
    return character, sets


def convert(char_id, source, conf, reader, src, out_dir, check):
    probs = Problems(char_id)
    print(f"{char_id}: {source}")
    for key in ("name", "cell"):
        if key not in conf:
            probs.error(f"{sl.FIGURE_JSON}: Eintrag {key!r} fehlt")
    if probs.errors:
        return probs.report()
    frames, fx, groups, extras, rim = reader(src, conf, probs)
    if conf.get("hop") and conf["hop"] not in frames:
        probs.error(f"\"hop\": Bild {conf['hop']!r} gibt es nicht")
    if not probs.report():
        return False
    character, sets = build(conf, frames, fx, groups, extras, rim)
    for s_name, s in sets.items():
        print(f"  {s_name}: {s['W']}x{s['BODY_H']} (+{s['FX_H']} Effektzeilen), {len(s['PALETTE'])} Farben")
    if not check:
        sl.write_module(char_id, "tools/convert_sheet.py aus " + source, character, sets, out_dir)
    return True


def folder_job(folder):
    folder = os.path.normpath(folder)
    char_id = os.path.basename(folder)
    with open(os.path.join(folder, sl.FIGURE_JSON), encoding="utf-8") as f:
        conf = json.load(f)
    try:  # Quelle fuer die Kopfzeile: relativ zum Projekt, sonst (anderes Laufwerk) absolut
        rel = os.path.relpath(folder, sl.ROOT)
    except ValueError:
        rel = os.path.abspath(folder)
    if rel.startswith(".."):
        rel = os.path.abspath(folder)
    return char_id, rel.replace(os.sep, "/") + "/", conf, read_folder, folder


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", nargs="?", help="Figuren-Ordner (art/<id>) oder altes Sheet (PNG)")
    ap.add_argument("id", nargs="?", help="nur beim alten Sheet: Figur-Kennung (a-z, 0-9, _)")
    ap.add_argument("--all", action="store_true", help="alle Ordner art/*/ mit figur.json umwandeln")
    ap.add_argument("--check", action="store_true", help="nur pruefen, nichts schreiben")
    ap.add_argument("--json", help="nur beim alten Sheet: Beschreibung (Standard: <sheet>.json)")
    ap.add_argument("--out-dir", default=sl.SPRITE_DIR, help="Zielordner (Standard: common/sprites)")
    a = ap.parse_args()

    jobs = []
    if a.all:
        for d in sorted(os.listdir(sl.ART_DIR)):
            if os.path.isfile(os.path.join(sl.ART_DIR, d, sl.FIGURE_JSON)):
                jobs.append(folder_job(os.path.join(sl.ART_DIR, d)))
        if not jobs:
            raise SystemExit(f"keine Figuren-Ordner mit {sl.FIGURE_JSON} unter art/")
    elif a.source and os.path.isdir(a.source):
        if not os.path.isfile(os.path.join(a.source, sl.FIGURE_JSON)):
            raise SystemExit(f"{a.source}: {sl.FIGURE_JSON} fehlt (Beispiel: art/schwarz/{sl.FIGURE_JSON})")
        jobs.append(folder_job(a.source))
    elif a.source and a.id:
        conf_path = a.json or os.path.splitext(a.source)[0] + ".json"
        with open(conf_path, encoding="utf-8") as f:
            conf = json.load(f)
        jobs.append((a.id, os.path.basename(a.source), conf, read_sheet, a.source))
    else:
        ap.error("Figuren-Ordner, --all oder altes Sheet + id angeben")

    ok = True
    for char_id, source, conf, reader, src in jobs:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", char_id):
            print(f"{char_id}: Name bitte nur aus Kleinbuchstaben, Ziffern und _ (z.B. hund oder graue_katze)")
            ok = False
            continue
        ok = convert(char_id, source, conf, reader, src, a.out_dir, a.check) and ok
    if not ok:
        raise SystemExit("Abbruch: bitte die FEHLER oben beheben.")


if __name__ == "__main__":
    main()
