# Miezi für Linux

`linux/miezi_linux.py` portiert die Katze auf X11 – **ohne ein einziges Zusatzpaket**:
Tkinter, `ctypes` und ein paar Bordwerkzeuge (`wmctrl`, `xprop`, `xrandr`) reichen.
Damit läuft sie auch ohne Compositor und auf alter Hardware.
Zurück zu [Miezi – Desktop-Pet](../README.md).

## Starten und bauen

```
python3 linux/miezi_linux.py                   # direkt aus dem Quelltext (nur Tkinter nötig)
linux/build.sh                                 # baut linux/dist/Miezi (Ein-Datei-Binary)
DISPLAY=:0 ./linux/dist/Miezi                  # läuft ohne Python auf dem Zielrechner
PYTHON=/pfad/python linux/build.sh             # eigenes Python für den Bau
```

Fehlt Tkinter: `sudo apt install python3-tk`. `linux/build.sh` wandelt vorher die Figuren
(`tools/convert_sheet.py --all`) und bricht bei Fehlern im Bild ab; Zwischendateien gehen
nach `${TMPDIR:-/tmp}/miezi-build`.

**Tipp aus der Praxis:** das Binary auf der **ältesten Zielmaschine** bauen – dank deren
glibc läuft es auch auf älteren Distros. Der Release-Build entsteht auf Ubuntu 22.04
(glibc 2.35) und läuft deshalb ab Debian 12 / Ubuntu 22.04, sogar auf CPUs ohne SSE4.2.

## Wie die Technik entsteht

| Problem unter X11 | Lösung |
|---|---|
| Tk kennt unter X11 keine Schlüsselfarbe für Transparenz | **XShape-Maske**: das Fenster wird pro Frame exakt auf die Silhouette beschnitten (`XShapeCombineMask`, `SHAPE_BOUNDING` und `SHAPE_INPUT`). Kein Compositor nötig, und Klicks außerhalb der Katze gehen durch |
| Maske kommt sekundenversetzt an | Maske erst setzen, wenn Tks Zeichnung garantiert beim Server ist (`update_idletasks` + Roundtrip-Flush), jeder Tick endet mit `XFlush` |
| Fensterflächen und -titel | EWMH über `wmctrl -lpG` und `xprop` |
| Monitore | `xrandr --query`; Arbeitsfläche wird dem Monitor über seine X-Position zugeordnet (EWMH sortiert nicht garantiert) |
| Bewegung | `XMoveWindow` statt Tk-`geometry` – das hätte bei jedem Tick einen Resize-Formreset ausgelöst |
| Doppelstart | Einzelninstanz über `fcntl.flock` |
| Autostart | `~/.config/autostart/Miezi.desktop`, ohne Root-Rechte |

Der `#ff00ff`-Umriss der Figuren wird mit maskiert – das exakte Gegenstück zur
Windows-Schlüsselfarbe.

## Auf dem Desktop

| | |
|---|---|
| Einstellungen | `~/.config/Miezi/settings.json` (bzw. `$XDG_CONFIG_HOME/Miezi/`) |
| Fehlerprotokoll | `~/.config/Miezi/error.log` (bei über 512 KB wird nach `error.log.1` verschoben) |
| Browser-Modus | Standard-Browser des Systems; ohne Browser-Fenster wartet sie auf dem zweiten Monitor |
| Monitor-Modus | läuft auf der Unterkante des gewählten Monitors |

## Prüfen auf echter Hardware

`tools/netbook_test.sh` synchronisiert das Repo auf das Test-Netbook und fährt dort die
komplette Kette: Syntax, Figuren, Jagd-Logik, Tk-Fenster auf echtem X.

```
tools/netbook_test.sh                        # Default: varnholt@antix1.local, ~/miezi
MIEZI_HOST=user@rechner tools/netbook_test.sh
```

Getestet auf antiX 26 (Debian 13, IceWM) bis hinunter zu 1,9 GB RAM; läuft ohne
Compositor, auch unter IceWM und Fluxbox.
