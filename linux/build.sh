#!/bin/bash
# Baut linux/dist/Miezi (Ein-Datei-Binary) aus linux/miezi_linux.py.
# Aufruf:  linux/build.sh          (oder mit eigenem Python: PYTHON=/pfad/python linux/build.sh)
# Ergebnis: linux/dist/Miezi       - auf dem Ziel-Linux wird kein Python gebraucht.
# Tipp: auf der aeltesten Zielmaschine bauen (hier: Atom-Netbook, Debian 13), dann
# laeuft das Binary dank alter glibc auch auf aelteren Distros.
set -e
cd "$(dirname "$0")"

PY="${PYTHON:-python3}"

if ! "$PY" -c "import tkinter" >/dev/null 2>&1; then
  echo "Tkinter fehlt. Debian/Ubuntu:  sudo apt install python3-tk"
  exit 1
fi
if ! "$PY" -m PyInstaller --version >/dev/null 2>&1; then
  echo "PyInstaller fehlt - installiere es ..."
  "$PY" -m pip install pyinstaller
fi

# Figuren aus art/<figur>/ (Bildstreifen + figur.json) umwandeln - bricht bei Fehlern im Bild ab.
"$PY" ../tools/convert_sheet.py --all

WORK="${TMPDIR:-/tmp}/miezi-build"
"$PY" -m PyInstaller --clean --noconfirm --workpath "$WORK/build" --distpath ./dist Miezi.spec

echo
echo "Fertig: $(pwd)/dist/Miezi"
