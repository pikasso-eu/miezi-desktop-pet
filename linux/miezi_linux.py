"""Miezi - ein kleines Desktop-Pet fuer Linux (Python + tkinter + X11, keine Zusatzpakete).

Modi (Rechtsklick auf die Katze):
  * Edge-Browser: laeuft oben auf dem Edge-Fenster. Ist kein Edge offen, wartet sie
    auf dem zweiten Monitor.
  * Monitor N: laeuft auf der Unterkante des gewaehlten Monitors.

Linksklick = streicheln, Ziehen = hochheben und woanders hinsetzen.
Start: Sie erscheint am Mauszeiger und huepft von dort zu ihrem Platz.

Transparenz entsteht hier nicht ueber eine Schlüssel-Farbe (die gibt Tk unter X11 nicht),
sondern ueber eine XShape-Maske: Das Fenster wird exakt auf die Silhouette des Bildes
beschnitten. Das braucht keinen Compositor, und Klicks ausserhalb der Katze gehen durch.
"""
import ctypes
import fcntl
import json
import math
import os
import random
import re
import subprocess
import sys
import time
import tkinter as tk
from tkinter import colorchooser

# Figuren und Bild-Zusammenbau sind plattformunabhaengig und liegen in ../common
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from characters import CHARACTERS, COLORS, KEY, can_recolor, compose, grid_to_photo, recolor  # noqa: E402
from hunt import MouseHunt  # noqa: E402
from links import GITHUB_URL, WEB_URL, open_url  # noqa: E402

# --------------------------------------------------------------------------- X11 (ctypes)
_ulong = ctypes.c_ulong
_cdll_x11 = None
for _name in ("libX11.so.6", "libX11.so"):
    try:
        _cdll_x11 = ctypes.CDLL(_name)
        break
    except OSError:
        pass
if _cdll_x11 is None:
    sys.exit("libX11 nicht gefunden - X11-Laufzeitbibliothek installieren (libx11-6).")


class X11:
    """Das bisschen X11, das die Katze braucht: Zeigerstand, Anheben, Form-Maske."""

    SHAPE_BOUNDING, SHAPE_INPUT, SHAPE_SET = 0, 1, 0

    def __init__(self):
        self.x = _cdll_x11
        p = ctypes.c_void_p
        ptr_i = ctypes.POINTER(ctypes.c_int)
        ptr_u = ctypes.POINTER(_ulong)
        ptr_ui = ctypes.POINTER(ctypes.c_uint)
        # Window/Pixmap/Drawing sind auf 64-Bit-Systemen 64 Bit gross: ohne argtypes
        # schnappt ctypes sie auf 32 Bit ab und Xlib sieht Fremdfenster-Ids.
        self.x.XOpenDisplay.restype = p
        self.x.XDefaultRootWindow.argtypes = [p]
        self.x.XDefaultRootWindow.restype = _ulong
        self.x.XQueryPointer.argtypes = [p, _ulong, ptr_u, ptr_u, ptr_i, ptr_i, ptr_i, ptr_i, ptr_ui]
        self.x.XRaiseWindow.argtypes = [p, _ulong]
        self.x.XCreateBitmapFromData.argtypes = [p, _ulong, ctypes.c_char_p, ctypes.c_uint, ctypes.c_uint]
        self.x.XCreateBitmapFromData.restype = _ulong
        self.x.XQueryTree.argtypes = [p, _ulong, ptr_u, ptr_u, ctypes.POINTER(ctypes.POINTER(_ulong)),
                                      ctypes.POINTER(ctypes.c_uint)]
        self.x.XFree.argtypes = [ctypes.c_void_p]
        self.dpy = ctypes.c_void_p(self.x.XOpenDisplay(None))
        if not self.dpy:
            sys.exit("Kein X-Server erreichbar (DISPLAY gesetzt?)")
        # Xlib wirft bei Fehlern sonst die Programmebene raus (BadWindow = Ende). Schlucken.
        self._dbg = bool(os.environ.get("MIEZI_DEBUG"))
        self._xerr = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)(
            self._on_xerror)
        self.x.XSetErrorHandler(self._xerr)
        self.root = self.x.XDefaultRootWindow(self.dpy)
        try:
            self.ext = ctypes.CDLL("libXext.so.6")
            self.ext.XShapeQueryExtension.argtypes = [p, ptr_i, ptr_i]
            self.ext.XShapeCombineMask.argtypes = [p, _ulong, ctypes.c_int, ctypes.c_int, ctypes.c_int, _ulong, ctypes.c_int]
            ev, er = ctypes.c_int(), ctypes.c_int()
            if not self.ext.XShapeQueryExtension(self.dpy, ctypes.byref(ev), ctypes.byref(er)):
                self.ext = None
        except OSError:
            self.ext = None

    def pointer(self):
        """Mausposition in Root-Koordinaten (x, y)."""
        r = _ulong()
        ch = _ulong()
        rx, ry = ctypes.c_int(), ctypes.c_int()
        wx, wy = ctypes.c_int(), ctypes.c_int()
        mask = ctypes.c_uint()
        self.x.XQueryPointer(self.dpy, self.root, ctypes.byref(r), ctypes.byref(ch),
                             ctypes.byref(rx), ctypes.byref(ry), ctypes.byref(wx), ctypes.byref(wy),
                             ctypes.byref(mask))
        return rx.value, ry.value

    def raise_win(self, wid):
        self.x.XRaiseWindow(self.dpy, wid)

    def flush(self):
        # Xlib puffert requests: ohne Flush kommen Maske/Move erst beim naechsten
        # Roundtrip (oder garnicht) beim Server an - die Katze ist schon gemalt,
        # die Maske haengt hinterher (Magenta-Kasten, abgeschnittene Katze).
        self.x.XFlush(self.dpy)

    def move(self, wid, x, y):
        # Tk-eigenes geometry("+x+y") schickt wohl doch Groessen-Flags mit - und jeder
        # Resize setzt die Bounding-Form zurueck. Direkt ueber X11 ist es ein reiner Move.
        self.x.XMoveWindow.argtypes = [ctypes.c_void_p, _ulong, ctypes.c_int, ctypes.c_int]
        self.x.XMoveWindow(self.dpy, wid, x, y)

    def _on_xerror(self, dpy, ev):
        """X-Fehler schlucken (Xlib-Default: Programm-Aus). Bei MIEZI_DEBUG die ersten acht zeigen."""
        if self._dbg and getattr(self, "_xerr_n", 0) < 8:
            b = ctypes.string_at(ev, 40)
            rid = int.from_bytes(b[16:20], "little")
            print(f"X-Fehler code={b[32]} request={b[33]} minor={b[34]} res={rid:#x}")
            self._xerr_n = getattr(self, "_xerr_n", 0) + 1
        return 0

    def parent_of(self, wid):
        """Das Tk-Widget-Fenster haengt unter einem unsichtbaren Tk-Top-Level-Fenster;
        XShape und Raise muessen an dessen Eltern-Fenster (das sichtbare)."""
        root_r, par = _ulong(), _ulong()
        kids = ctypes.POINTER(_ulong)()
        n = ctypes.c_uint()
        if self.x.XQueryTree(self.dpy, wid, ctypes.byref(root_r), ctypes.byref(par),
                             ctypes.byref(kids), ctypes.byref(n)):
            if n.value:
                self.x.XFree(kids)
            if par.value:
                return par.value
        return wid

    def bitmap(self, w, h, data):
        return self.x.XCreateBitmapFromData(self.dpy, self.root, data, w, h)

    def extents(self, wid):
        """Ground truth der Bounding-Form: Anzahl + erstes Rechteck (n=1 volle Groeße = weg)."""
        nr, order = ctypes.c_int(), ctypes.c_int()
        self.ext.XShapeGetRectangles.argtypes = [ctypes.c_void_p, _ulong, ctypes.c_int,
                                                  ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
        self.ext.XShapeGetRectangles.restype = ctypes.c_void_p
        ptr = self.ext.XShapeGetRectangles(self.dpy, ctypes.c_ulong(wid), 0, ctypes.byref(nr),
                                            ctypes.byref(order))
        f = ctypes.string_at(ptr, 8)
        a, b, c, d = (int.from_bytes(f[i * 2:i * 2 + 2], "little", signed=True) for i in range(4))
        self.x.XFree(ptr)  # Xlib-Allokation, sonst Debug-Leck
        return f"n={nr.value} ({a},{b},{c}x{d})"

    def shape(self, wid, pm):
        """Fensterform und Eingabemaske auf die Silhouette setzen (Bounding + Input)."""
        if not self.ext:
            return
        self._shape_n = getattr(self, "_shape_n", 0) + 1
        if self._dbg and self._shape_n <= 30:
            print(f"shape#{self._shape_n} ({wid:#x}, maske={pm:#x})")
        self.ext.XShapeCombineMask(self.dpy, wid, self.SHAPE_BOUNDING, 0, 0, pm, self.SHAPE_SET)
        self.ext.XShapeCombineMask(self.dpy, wid, self.SHAPE_INPUT, 0, 0, pm, self.SHAPE_SET)


x11 = X11()


def _xid(widget):
    """X-Fenster-Id eines Tk-Widgets (je nach Tk-Version Zahl oder "0x..."-Zeichenkette)."""
    v = widget.winfo_id()
    return int(v, 0) if isinstance(v, str) else int(v)


def mask_bytes(grid, scale, w, h, skip=frozenset()):
    """1-Bit-Maske des Bildes als Pixmap-Daten: Zeilen LSBFirst, auf 32 Bit aufgefuellt -
    genau das Format, das XCreateBitmapFromData erwartet. Draussen sind "."-Zellen und
    alle Zellen in `skip` (deren Farbe = KEY: auf Windows per -transparentcolor weg,
    hier per Maske - sonst bleibt z.B. der rosa Rand um die schwarze Katze sichtbar)."""
    row_bytes = ((w + 7) // 8 + 3) // 4 * 4
    out = bytearray()
    for y in range(h):
        row = grid[y // scale]
        line = bytearray(row_bytes)
        for x in range(w):
            c = row[x // scale]
            if c != "." and c not in skip:
                line[x // 8] |= 1 << (x % 8)
        out += line
    return bytes(out)


# --------------------------------------------------------------------------- Monitore
def _xrandr_monitors():
    """Verbundene Monitore als [{"full": (l,t,r,b), "primary": bool}, ...], links zuerst."""
    try:
        out = subprocess.run(["xrandr", "--query"], capture_output=True, text=True, timeout=3).stdout
    except Exception:
        return []
    mons = []
    for line in out.splitlines():
        m = re.match(r"^\S+ connected( primary)?(?:\s+\d+x\d+\+\d+\+\d+)?\s+(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", line)
        if not m:
            continue
        x, y = int(m.group(4)), int(m.group(5))
        w, h = int(m.group(2)), int(m.group(3))
        mons.append({"full": (x, y, x + w, y + h), "work": (x, y, x + w, y + h),
                     "primary": bool(m.group(1))})
    mons.sort(key=lambda mm: (mm["full"][0], mm["full"][1]))
    return mons


def _workareas():
    """_NET_WORKAREA des Root-Fensters: [(l,t,r,b), ...] in Monitor-Reihenfolge."""
    try:
        out = subprocess.run(["xprop", "-root", "_NET_WORKAREA"], capture_output=True, text=True, timeout=3).stdout
        nums = [int(v) for v in re.findall(r"-?\d+", out.split("=", 1)[1])]
    except Exception:
        return []
    return [(nums[i], nums[i + 1], nums[i] + nums[i + 2], nums[i + 1] + nums[i + 3])
            for i in range(0, len(nums) - 3, 4)]


def get_monitors():
    mons = _xrandr_monitors()
    if not mons:
        r = tk._default_root
        w, h = r.winfo_screenwidth(), r.winfo_screenheight()
        mons = [{"full": (0, 0, w, h), "work": (0, 0, w, h), "primary": True}]
    areas = _workareas()
    for i, mon in enumerate(mons):
        l, t, r, b = mon["full"]
        # Arbeitsflaeche dem Monitor anhand seiner X-Position zuordnen (EWMH sortiert nicht garantiert)
        best = min(areas, key=lambda a: abs(a[0] - l)) if areas else None
        if best and best[2] > best[0] and best[3] > best[1]:
            mon["work"] = (max(best[0], l), max(best[1], t), min(best[2], r), min(best[3], b))
    return mons


def monitor_of_point(x, y):
    for m in get_monitors():
        l, t, r, b = m["full"]
        if l <= x < r and t <= y < b:
            return m
    return get_monitors()[0] if get_monitors() else None


# --------------------------------------------------------------------------- Fremdfenster (EWMH)
def _wmctrl_windows():
    """Gefuehrte Fenster: {id: {"rect": (l,t,r,b), "pid": int, "title": str}} in Stapel-Reihenfolge."""
    try:
        out = subprocess.run(["wmctrl", "-lpG"], capture_output=True, text=True, timeout=3).stdout
    except Exception:
        return {}
    wins = {}
    for line in out.splitlines():
        parts = line.split(None, 8)
        if len(parts) < 9:
            continue
        wid, _desk, pid, x, y, w, h = parts[0], parts[1], int(parts[2]), int(parts[3]), int(parts[4]), int(parts[5]), int(parts[6])
        wins[wid] = {"rect": (x, y, x + w, y + h), "pid": pid, "title": parts[8].strip()}
    return wins


def _active_window():
    try:
        out = subprocess.run(["xprop", "-root", "_NET_ACTIVE_WINDOW"], capture_output=True, text=True, timeout=3).stdout
        ids = re.findall(r"0x[0-9a-fA-F]+", out)
        return ids[-1] if ids else None
    except Exception:
        return None


def _hidden(wid):
    try:
        out = subprocess.run(["xprop", "-id", wid, "_NET_WM_STATE"], capture_output=True, text=True, timeout=3).stdout
        return "HIDDEN" in out
    except Exception:
        return False


EDGE_PROCS = ("msedge", "microsoftedge", "microsoft-edge")


def _proc_name(pid):
    try:
        with open(f"/proc/{pid}/comm", encoding="utf-8") as f:
            return f.read().strip().lower()
    except OSError:
        return ""


def is_usable_edge_window(wid, wins):
    w = wins.get(wid)
    if not w or w["rect"][2] - w["rect"][0] < 300 or w["rect"][3] - w["rect"][1] < 150:
        return False
    if not w["title"] or _hidden(wid):
        return False
    return _proc_name(w["pid"]) in EDGE_PROCS


def edge_windows():
    wins = _wmctrl_windows()
    return [wid for wid in wins if is_usable_edge_window(wid, wins)], wins


# --------------------------------------------------------------------------- Einstellungen
SETTINGS_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")), "Miezi")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")
DEFAULTS = {"mode": "edge", "monitor": 1, "size": "mittel", "char": "schwarz", "color": None,
            "hunt": True}


def load_settings():
    s = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            s.update(data)
    except Exception:
        pass
    # Von Hand bearbeitete oder kaputte Werte nicht bis in die Tick-Schleife durchlassen
    if s["mode"] not in ("edge", "monitor"):
        s["mode"] = DEFAULTS["mode"]
    if type(s["monitor"]) is not int or s["monitor"] < 0:
        s["monitor"] = DEFAULTS["monitor"]
    if s["size"] not in ("klein", "mittel", "gross"):
        s["size"] = DEFAULTS["size"]
    if not isinstance(s["char"], str):
        s["char"] = DEFAULTS["char"]  # unbekannte Figur-IDs faengt apply_size ab
    s["color"] = valid_color(s["color"])
    # Die Fellfarbe gehoert einem Tier, nicht der App: die Katze kann auf Blau stehen und
    # der Hase bleibt sein eigenes Grau. Der eine alte, allen Tieren gemeinsame Wert
    # wandert einmalig auf das Tier, das gerade gewaehlt ist; der Schluessel `color`
    # bleibt als Spiegel der aktuellen Figur stehen, alte Stande lesen also weiter.
    farben = s.get("colors")
    farben = dict(farben) if isinstance(farben, dict) else {}
    if s["char"] not in farben:
        farben[s["char"]] = s["color"]
    s["colors"] = {k: valid_color(v) for k, v in farben.items()}
    s["hunt"] = bool(s.get("hunt", True))
    return s


def valid_color(color):
    """"#rrggbb" (klein geschrieben) oder None = Originalfarben."""
    if isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        return color.lower()
    return None


def save_settings(s):
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2)
    except Exception:
        pass


# --------------------------------------------------------------------------- Autostart
# XDG Autostart: ~/.config/autostart/Miezi.desktop, ohne Root-Rechte.
AUTOSTART_FILE = os.path.join(os.path.expanduser("~"), ".config", "autostart", "Miezi.desktop")


def autostart_command():
    if getattr(sys, "frozen", False):  # als PyInstaller-Binary
        return sys.executable
    return f'"{sys.executable}" "{os.path.abspath(__file__)}"'


def autostart_get():
    try:
        with open(AUTOSTART_FILE, encoding="utf-8") as f:
            for line in f:
                if line.startswith("Exec="):
                    return line[5:].strip()
    except OSError:
        pass
    return None


def autostart_set(on):
    try:
        if on:
            os.makedirs(os.path.dirname(AUTOSTART_FILE), exist_ok=True)
            with open(AUTOSTART_FILE, "w", encoding="utf-8") as f:
                f.write("[Desktop Entry]\nType=Application\nName=Miezi\n"
                        f"Exec={autostart_command()}\nX-GNOME-Autostart-enabled=true\n")
        else:
            try:
                os.remove(AUTOSTART_FILE)
            except FileNotFoundError:
                pass
    except OSError as exc:
        log_error(exc)


LOG_REPEAT_S = 60  # dieselbe Meldung hoechstens einmal pro Minute
LOG_MAX_BYTES = 512 * 1024  # darueber wird error.log nach error.log.1 verschoben
_log_last = {}  # Meldung -> Zeitpunkt der letzten Ausgabe
_log_skipped = {}  # Meldung -> seitdem unterdrueckt


def log_error(exc):
    """Fehler ins error.log. Ein dauerhafter Fehler in der Tick-Schleife kaeme sonst alle
    50 ms - Wiederholungen werden gezaehlt und nur einmal pro Minute geschrieben."""
    msg = repr(exc)
    now = time.monotonic()
    last = _log_last.get(msg)
    if last is not None and now - last < LOG_REPEAT_S:
        _log_skipped[msg] = _log_skipped.get(msg, 0) + 1
        return
    if len(_log_last) > 100:
        _log_last.clear()
        _log_skipped.clear()
    _log_last[msg] = now
    skipped = _log_skipped.pop(msg, 0)
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        path = os.path.join(SETTINGS_DIR, "error.log")
        try:
            if os.path.getsize(path) > LOG_MAX_BYTES:
                os.replace(path, path + ".1")
        except OSError:
            pass
        extra = f" (seit der letzten Meldung {skipped}x wiederholt)" if skipped else ""
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}{extra}\n")
    except Exception:
        pass


# --------------------------------------------------------------------------- Pet
TICK_MS = 50


class Pet:
    def __init__(self):
        self.settings = load_settings()
        self.root = tk.Tk()
        self.root.title("Miezi")
        self.root.overrideredirect(True)
        self.root.config(bg=KEY)
        self.lbl = tk.Label(self.root, bg=KEY, bd=0, highlightthickness=0, cursor="hand2")
        self.lbl.pack()

        self.dpi = 96  # Tk rechnet unter X11 in physischen Pixeln
        self.frames = {}
        self.grids = {}
        self.masks = {}
        self.mask_key = None
        self.apply_size()

        self.root.update_idletasks()
        self.root.update()
        self.xid = _xid(self.root)
        self.top_xid = x11.parent_of(self.xid)  # das sichtbare Tk-Top-Level-Fenster
        self.lbl_xid = _xid(self.lbl)
        if os.environ.get("MIEZI_DEBUG"):
            print(f"window-ids: xid={self.xid:#x} top={self.top_xid:#x} lbl={self.lbl_xid:#x} "
                  f"shape-ext={'ja' if x11.ext else 'NEIN'}")

        self.monitors = get_monitors()
        self.edge_wid = None
        self.edge_wins = {}
        self.edge_scan_t = -999
        self.visible = True

        # Start am Mauszeiger
        px, py = x11.pointer()
        self.x, self.y = px - self.w // 2, py - self.h // 2
        self.facing_left = random.random() < 0.5
        self.t = 0
        self.surf_key = None
        self.relx = 0
        self.state = None
        self.start_travel()
        self.fx, self.fx_until = None, 0
        self.hop_t = -1
        self.extra = None  # laufende Einlage (Liste von Bildnamen) + Position
        self.extra_i = 0
        self.press = None
        self.hunt = MouseHunt()  # Maus-Jagd (common/hunt.py)

        for widget in (self.root, self.lbl):
            widget.bind("<ButtonPress-1>", self.on_press)
            widget.bind("<B1-Motion>", self.on_motion)
            widget.bind("<ButtonRelease-1>", self.on_release)
            widget.bind("<Button-3>", self.on_menu)

        self.menu = tk.Menu(self.root, tearoff=0)
        self.mode_var = tk.StringVar()
        self.size_var = tk.StringVar(value=self.settings["size"])
        self.char_var = tk.StringVar(value=self.settings["char"])
        self.color_var = tk.StringVar(value=self.current_color() or "")
        self.autostart_var = tk.BooleanVar()
        self.hunt_var = tk.BooleanVar(value=self.settings["hunt"])
        cmd = autostart_get()
        if cmd and getattr(sys, "frozen", False) and cmd != autostart_command():
            autostart_set(True)  # Binary wurde verschoben -> Eintrag auf neuen Pfad
        self.root.after(TICK_MS, self.tick)

    # ---------------------------------------------------------------- Fenster
    def apply_size(self):
        if self.settings.get("char") not in CHARACTERS:
            self.settings["char"] = DEFAULTS["char"] if DEFAULTS["char"] in CHARACTERS else next(iter(CHARACTERS))
        self.char = CHARACTERS[self.settings["char"]]
        look_name, zoom = self.char["sizes"].get(self.settings["size"], self.char["sizes"]["mittel"])
        self.look = recolor(self.char, self.char["looks"][look_name], self.current_color())
        self.scale = max(1, round(zoom))
        self.frames.clear()
        self.grids.clear()
        self.masks.clear()
        self.mask_key = None
        self.size_key = None  # Groesse (neu) gesetzt? -> naechster _draw macht geometry + Maske
        self.w = self.look["W"] * self.scale
        self.h = (self.look["BODY_H"] + self.look["FX_H"]) * self.scale
        self.body_h = self.look["BODY_H"] * self.scale
        self.key_codes = frozenset(c for c, col in self.look["PALETTE"].items()
                                   if str(col).lower() == KEY.lower())
        self.unit = self.w / 40  # Bewegungseinheit = 1/40 Koerperbreite (orange Katze: = scale)

    def frame(self, name, fx=None, phase=0):
        key = (name, self.facing_left, fx, phase)
        img = self.frames.get(key)
        if img is None:
            grid = compose(self.look, name, self.facing_left, fx, phase)
            img = grid_to_photo(grid, self.scale, self.look["PALETTE"])
            self.frames[key] = img
            self.grids[key] = grid
            self.masks[key] = x11.bitmap(self.w, self.h,
                                         mask_bytes(grid, self.scale, self.w, self.h, self.key_codes))
        return img

    def drag_frame(self):
        frames = self.char["drag"]
        return frames[(self.t // 6) % len(frames)]

    def jump_frame(self, p):
        frames = self.char["jump"]
        k = 0 if p < 0.15 else (2 if p > 0.85 else 1)
        return frames[min(k, len(frames) - 1)]

    def show(self, on):
        if self.visible != on:
            if on:
                self.root.deiconify()
            else:
                self.root.withdraw()
            self.visible = on

    # ---------------------------------------------------------------- Untergrund
    def pick_monitor(self, index):
        if not self.monitors:
            self.monitors = get_monitors()
        index = max(0, min(index, len(self.monitors) - 1))
        return self.monitors[index]

    def fallback_monitor(self):
        """Ohne Edge: auf den zweiten Monitor (falls vorhanden), sonst Hauptmonitor."""
        for m in self.monitors:
            if not m["primary"]:
                return m
        return self.monitors[0]

    def find_edge(self):
        if self.t - self.edge_scan_t >= 8 or not is_usable_edge_window(self.edge_wid, self.edge_wins):
            self.edge_scan_t = self.t
            wids, self.edge_wins = edge_windows()
            fg = _active_window()
            if fg in wids:
                self.edge_wid = fg
            elif self.edge_wid not in wids:
                self.edge_wid = wids[0] if wids else None
        return self.edge_wid

    def surface(self):
        """Liefert (key, left, right, floor_y) oder None = verstecken."""
        if self.t % 40 == 0:
            self.monitors = get_monitors()
        if self.settings["mode"] == "edge":
            wid = self.find_edge()
            if wid:
                l, t, r, b = self.edge_wins[wid]["rect"]
                mon = monitor_of_point((l + r) // 2, (t + b) // 2)
                fl, ft, fr, fb = mon["full"]
                if l <= fl and t <= ft and r >= fr and b >= fb:
                    return None  # Vollbild (Video, F11) -> nicht stoeren
                if t - mon["work"][1] >= self.body_h:
                    # Platz ueber dem Fenster: auf der Oberkante laufen
                    return (("edge", wid), l, r, t + self.scale)
                # Maximiert: in der Tab-Leiste laufen, Fenster-Knoepfe rechts frei lassen
                return (("edge", wid), l + 8, r - 150, t + self.body_h + 2)
            mon = self.fallback_monitor()
        else:
            mon = self.pick_monitor(self.settings["monitor"])
        l, t, r, b = mon["work"]
        return (("mon", mon["full"]), l, r, b)

    # ---------------------------------------------------------------- Verhalten
    def set_state(self, state, ticks_min=0, ticks_max=0):
        self.state = state
        self.state_until = self.t + random.randint(ticks_min, ticks_max)

    def start_travel(self):
        self.state = "travel"
        self.travel_from = (self.x, self.y)
        self.travel_p = 0.0
        self.travel_steps = None

    def next_behavior(self, sleepy=False):
        roll = random.random()
        if self.state == "walk":
            if roll < (0.35 if sleepy else 0.08):
                self.set_state("sleep", 200, 600)
            elif roll < 0.7:
                self.set_state("sit", 30, 120)
            else:
                self.facing_left = not self.facing_left
                self.set_state("walk", 40, 160)
        elif self.state == "sleep":
            self.set_state("sit", 40, 80)
        else:
            if roll < (0.3 if sleepy else 0.12):
                self.set_state("sleep", 200, 600)
            else:
                if random.random() < 0.4:
                    self.facing_left = not self.facing_left
                self.set_state("walk", 40, 200)

    # ---------------------------------------------------------------- Tick
    def tick(self):
        try:
            self._tick()
        except Exception as exc:  # nie die Schleife sterben lassen
            log_error(exc)
        finally:
            x11.flush()  # Maske/Move/Raise sofort zum Server, nicht verzögert
        self.root.after(TICK_MS, self.tick)

    def _tick(self):
        self.t += 1
        if x11._dbg and self.t % 20 == 0:
            st = x11.extents(self.top_xid)
            if st != getattr(self, "_last_rects", None):
                print(f"t={self.t} tick-start {self.state}: {getattr(self, '_last_rects', '?')} -> {st}")
                self._last_rects = st
        surf = self.surface()
        if surf is None:
            self.show(False)
            return
        self.show(True)
        key, left, right, floor = surf
        if self.t % 2 == 0:
            x11.raise_win(self.top_xid)  # override-redirect: kein WM, das das uebernimmt

        max_rel = max(0, right - self.w - left)
        ch = self.char
        name, fx, phase, yoff = ch["sit"][0], None, 0, 0
        if self.state != "sit":
            self.extra = None

        if self.state == "drag":
            name = self.drag_frame()
        elif self.state == "travel":
            tx = min(max(self.travel_from[0], left), left + max_rel)
            ty = floor - self.h
            if self.travel_steps is None:
                dist = math.hypot(tx - self.travel_from[0], ty - self.travel_from[1])
                self.travel_steps = max(6, min(36, dist / (6 * self.unit)))
                self.travel_arc = min(30 * self.unit, dist * 0.35)
                self.facing_left = tx < self.travel_from[0]
            self.travel_p = min(1.0, self.travel_p + 1 / self.travel_steps)
            p = self.travel_p
            e = p * p * (3 - 2 * p)
            fx0, fy0 = self.travel_from
            self.x = round(fx0 + (tx - fx0) * e)
            self.y = round(fy0 + (ty - fy0) * e - math.sin(p * math.pi) * self.travel_arc)
            name = self.jump_frame(p)
            if p >= 1.0:
                self.surf_key = key
                self.relx = tx - left
                self.set_state("sit", 10, 30)
        else:
            if key != self.surf_key:
                self.start_travel()
                return self._draw(self.jump_frame(0))
            sleepy = key[0] == "mon" and self.settings["mode"] == "edge"
            if self.settings["hunt"]:
                self.hunt.step(self, *self.root.winfo_pointerxy())
            if self.t >= self.state_until and self.hop_t < 0 and not self.extra:
                self.next_behavior(sleepy)
            if self.state == "walk":
                if self.hunt.active:  # der Zeiger wird gejagt: er ist das Ziel
                    target = self.hunt.target_relx(self, left, max_rel)
                    if abs(self.relx - target) <= self.unit:
                        self.hunt.end(self, pounce=True)  # am Ziel: kleiner Sprung
                    else:
                        self.facing_left = target < self.relx
                walk = ch["walk"]
                fi = (self.t // ch["walk_ticks"]) % len(walk)
                name = walk[fi]
                # Gangprofil ueber den Zyklus: eine Katze rollt gleichmaessig (ueberall 1),
                # ein Hoppler schubst in der Luft und kauert fast auf der Stelle. Der
                # Mittelwert ist 1, darum bleibt das Tempo und die Laufstrecke in der Statistik.
                self.relx += (-1 if self.facing_left else 1) * self.unit * ch["gait"][fi]
                if self.relx <= 0:
                    self.relx, self.facing_left = 0, False
                elif self.relx >= max_rel:
                    self.relx, self.facing_left = max_rel, True
                if not self.hunt.active and random.random() < 0.004:
                    self.facing_left = not self.facing_left
            elif self.state == "sleep":
                name = ch["sleep"][(self.t // 24) % len(ch["sleep"])]  # Atmen
                fx, phase = "zzz", (self.t // 12) % 3
            else:
                if not self.extra and ch["extras"] and self.hop_t < 0 and random.random() < 0.006:
                    seq = random.choice(list(ch["extras"].values()))
                    self.extra = [n for n, ticks in seq for _ in range(ticks)]
                    self.extra_i = 0
                if self.extra:
                    name = self.extra[self.extra_i]
                    self.extra_i += 1
                    if self.extra_i >= len(self.extra):
                        self.extra = None
                elif (self.t % 70) < 3:
                    name = ch["blink"]
                else:
                    name = ch["sit"][(self.t // 80) % len(ch["sit"])]  # mal hierhin, mal dorthin schauen
            if max_rel == 0:
                self.relx = 0
            self.relx = min(max(self.relx, 0), max_rel)
            if self.hop_t >= 0:  # Freudenhuepfer nach dem Streicheln
                k = self.hop_t / 10
                yoff = -round(math.sin(k * math.pi) * 5 * self.unit)
                self.hop_t = self.hop_t + 1 if self.hop_t < 10 else -1
                name = ch["hop"] if self.hop_t > 0 else ch["sit"][0]
            self.x = left + round(self.relx)
            self.y = floor - self.h + yoff

        if self.t < self.fx_until and fx is None:
            fx, phase = self.fx, (self.t // 6) % 2
        self._draw(name, fx, phase)

    def _draw(self, name, fx=None, phase=0):
        key = (name, self.facing_left, fx, phase)
        self.lbl.config(image=self.frame(name, fx, phase))
        if (self.w, self.h) != self.size_key:
            self.root.geometry(f"{self.w}x{self.h}+{int(self.x)}+{int(self.y)}")
            self.size_key = (self.w, self.h)
            self.root.update_idletasks()
            self.root.winfo_pointerxy()  # Resize abgeschlossen, Puffer leer -> Maske haelt
            self.mask_key = None
        else:
            x11.move(self.top_xid, int(self.x), int(self.y))
        if key != self.mask_key:
            # Reihenfolge garantieren: Tk zeichnet ueber seine eigene X-Verbindung und
            # schickt das erst beim Naechsten-Rundlauf raus. Erst die Zeichnung abarbeiten
            # und den Puffer leeren (der Roundtrip von winfo_pointerxy flusht Xlib), dann
            # die Maske umstellen - sonst schneidet sie auf langsamen Rechnern die Katze ab.
            self.root.update_idletasks()
            self.root.winfo_pointerxy()
            x11.shape(self.top_xid, self.masks[key])
            x11.shape(self.xid, self.masks[key])
            x11.shape(self.lbl_xid, self.masks[key])
            self.mask_key = key
            if x11._dbg:
                st = x11.extents(self.top_xid)
                if st != getattr(self, "_last_rects", None):
                    print(f"t={self.t} nach-shape {self.state}: {getattr(self, '_last_rects', '?')} -> {st}")
                    self._last_rects = st

    # ---------------------------------------------------------------- Maus
    def on_press(self, ev):
        self.press = (ev.x_root, ev.y_root, self.x, self.y, False)

    def on_motion(self, ev):
        if not self.press:
            return
        px, py, sx, sy, dragging = self.press
        if not dragging and abs(ev.x_root - px) + abs(ev.y_root - py) > 6:
            dragging = True
            self.state = "drag"
            self.hop_t = -1
        if dragging:
            self.x, self.y = sx + ev.x_root - px, sy + ev.y_root - py
            self.press = (px, py, sx, sy, True)
            self._draw(self.drag_frame())

    def on_release(self, _ev):
        if not self.press:
            return
        dragging = self.press[4]
        self.press = None
        if dragging:
            self.surf_key = None  # irgendwo abgesetzt -> zurueck auf ihren Platz
            self.start_travel()
        elif self.state not in ("travel", "drag"):
            self.fx, self.fx_until = "heart", self.t + 40
            self.hop_t = 0
            self.extra = None
            self.set_state("sit", 40, 80)

    # ---------------------------------------------------------------- Menue
    def on_menu(self, ev):
        self.monitors = get_monitors()
        m = self.menu
        m.delete(0, "end")
        mode = self.settings["mode"]
        self.mode_var.set("edge" if mode == "edge" else f"mon{self.settings['monitor']}")
        m.add_radiobutton(label="Im Edge-Browser (oben)", variable=self.mode_var, value="edge",
                          command=lambda: self.set_mode("edge"))
        for i, mon in enumerate(self.monitors):
            label = f"Monitor {i + 1}" + (" (Hauptmonitor)" if mon["primary"] else "")
            m.add_radiobutton(label=label, variable=self.mode_var, value=f"mon{i}",
                              command=lambda i=i: self.set_mode("monitor", i))
        m.add_separator()
        chars = tk.Menu(m, tearoff=0)
        for c, conf in CHARACTERS.items():
            chars.add_radiobutton(label=conf["label"], variable=self.char_var, value=c,
                                  command=lambda c=c: self.set_char(c))
        m.add_cascade(label="Figur", menu=chars)
        colors = tk.Menu(m, tearoff=0)
        col = self.current_color()
        self.color_var.set(col or "")
        for label, color in COLORS:
            colors.add_radiobutton(label=label, variable=self.color_var, value=color or "",
                                   command=lambda c=color: self.set_color(c))
        if col and col not in dict(COLORS).values():
            colors.add_radiobutton(label=f"Eigene ({col})", variable=self.color_var, value=col)
        colors.add_separator()
        colors.add_command(label="Eigene Farbe ...", command=self.pick_color)
        m.add_cascade(label="Farbe", menu=colors,
                      state="normal" if can_recolor(self.char) else "disabled")
        sizes = tk.Menu(m, tearoff=0)
        for s, label in (("klein", "Klein"), ("mittel", "Mittel"), ("gross", "Gross")):
            sizes.add_radiobutton(label=label, variable=self.size_var, value=s,
                                  command=lambda s=s: self.set_size(s))
        m.add_cascade(label="Groesse", menu=sizes)
        m.add_command(label="Schlafen legen", command=lambda: self.set_state("sleep", 600, 1200))
        self.hunt_var.set(self.settings["hunt"])
        m.add_checkbutton(label="Maus-Jagd", variable=self.hunt_var, command=self.set_hunt)
        m.add_separator()
        self.autostart_var.set(autostart_get() is not None)
        m.add_checkbutton(label="Autostart", variable=self.autostart_var,
                          command=lambda: autostart_set(self.autostart_var.get()))
        info = tk.Menu(m, tearoff=0)
        info.add_command(label="Projektseite", command=lambda: open_url(WEB_URL))
        info.add_command(label="GitHub", command=lambda: open_url(GITHUB_URL))
        m.add_cascade(label="Info", menu=info)
        m.add_command(label="Beenden", command=self.root.destroy)
        try:
            m.tk_popup(ev.x_root, ev.y_root)
        finally:
            m.grab_release()

    def set_mode(self, mode, monitor=None):
        self.settings["mode"] = mode
        if monitor is not None:
            self.settings["monitor"] = monitor
        save_settings(self.settings)
        self.surf_key = None  # loshuepfen

    def set_size(self, size):
        old_h = self.h
        self.settings["size"] = size
        save_settings(self.settings)
        self.apply_size()
        self.y += old_h - self.h

    def set_char(self, char):
        old_h = self.h
        self.settings["char"] = char
        self.settings["color"] = self.current_color()   # Spiegel: Fell des neuen Tieres
        save_settings(self.settings)
        self.extra = None
        self.apply_size()
        self.y += old_h - self.h

    def current_color(self):
        """Fellfarbe des *gewaehlten* Tieres; None = Originalfarben.

        Die Farbe gehoert einem Tier, nicht der App. Der eine alte, allen Tieren
        gemeinsame Wert ist beim Laden auf das damals gewaehlte Tier umgezogen; ein Tier
        ohne eigenen Eintrag bleibt beim Originalfell – es erbt nicht die Farbe des
        Tieres, das man gerade verlassen hat.
        """
        farben = self.settings.get("colors") or {}
        return farben.get(self.settings["char"])

    def set_color(self, color):
        col = valid_color(color)
        self.settings.setdefault("colors", {})[self.settings["char"]] = col
        self.settings["color"] = col          # Spiegel: der alte Schluessel bleibt gueltig
        save_settings(self.settings)
        self.color_var.set(col or "")
        self.apply_size()

    def set_hunt(self):
        self.settings["hunt"] = bool(self.hunt_var.get())
        save_settings(self.settings)
        if not self.settings["hunt"] and self.hunt.active:
            self.hunt.end(self)  # Jagt sie noch, bricht sie sofort ab

    def pick_color(self):
        _rgb, color = colorchooser.askcolor(color=self.current_color() or "#8c8c94",
                                            parent=self.root, title="Fellfarbe")
        if color:
            self.set_color(color)

    def run(self):
        self.root.mainloop()


def preview(path, char=DEFAULTS["char"], size="mittel", color=None):
    """Vorschaubild einiger Posen: miezi_linux.py --preview datei.png [figur-id] [klein|mittel|gross] [#rrggbb]
    (figur-id = Dateiname in common/sprites, z.B. schwarz oder orange)"""
    root = tk.Tk()
    root.withdraw()
    ch = CHARACTERS[char]
    look_name, _ = ch["sizes"][size]
    look = recolor(ch, ch["looks"][look_name], valid_color(color))
    walk = (ch["walk"] * 2)[:4]
    shots = [(n, False, None, 0) for n in walk] + [
        (ch["sit"][0], False, "heart", 0), (ch["blink"], False, None, 0),
        (ch["sleep"][0], False, "zzz", 1), (ch["sleep"][-1], True, "zzz", 2),
        (ch["jump"][-1], True, "heart", 1)]
    shots += [(n, False, None, 0) for seq in ch["extras"].values() for n in sorted({f for f, _ in seq})]
    W, H = look["W"], look["BODY_H"] + look["FX_H"]
    scale, gap = (5 if W <= 40 else 3), 2
    palette = dict(look["PALETTE"])
    palette[" "] = "#eeeeee"  # Hintergrund statt Transparenz (Leerzeichen kommt in keiner Palette vor)
    sheet = tk.PhotoImage(width=len(shots) * (W + gap) * scale, height=H * scale)
    sheet.put("#dddddd", to=(0, 0, sheet.width(), sheet.height()))
    for i, (name, left, fx, ph) in enumerate(shots):
        grid = [r.replace(".", " ") for r in compose(look, name, left, fx, ph)]
        sheet.tk.call(sheet, "copy", grid_to_photo(grid, scale, palette), "-to", i * (W + gap) * scale, 0)
    sheet.write(path, format="png")
    root.destroy()


def single_instance():
    """Eine Katze pro Rechner - ueber eine Lockdatei statt Windows-Mutex."""
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        fh = open(os.path.join(SETTINGS_DIR, "miezi.lock"), "w")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return False
    return fh  # gegriffen halten, bis das Programm endet


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        preview(*sys.argv[2:6])
        sys.exit(0)
    if not single_instance():  # laeuft schon
        sys.exit(0)
    Pet().run()
