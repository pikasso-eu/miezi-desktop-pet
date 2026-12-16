#!/bin/bash
# Synchronisiert das Repo auf das Test-Netbook (antiX/Debian) und laeuft dort
# die CI-Pruefungen: Syntax, Figuren, Jagd-Logik, Tk-Fenster auf echtem X.
#
# Aufruf:   tools/netbook_test.sh              (sync + Pruefungen)
#           MIEZI_HOST=user@rechner tools/netbook_test.sh
# Extras:   SSH_OPTS="-o UserKnownHostsFile=..." tools/netbook_test.sh
set -e
cd "$(dirname "$0")/.."

HOST="${MIEZI_HOST:-varnholt@antix1.local}"
SSH="ssh ${SSH_OPTS:-}"
DIR="${MIEZI_DIR:-~/miezi}"

echo "== Sync nach $HOST =="
rsync -az --delete \
  --exclude '.venv' --exclude '.venv-build' --exclude '.tmp' --exclude '.tmp-build' \
  --exclude '__pycache__' --exclude '.DS_Store' --exclude 'macos/dist' \
  --exclude 'windows/Miezi.exe' --exclude 'github-profiles' \
  -e "$SSH" ./ "$HOST":$DIR/

echo "== Pruefungen auf dem Netbook =="
$SSH "$HOST" "cd $DIR && \
  python3 -m compileall -q common linux macos windows tools tests && \
  python3 tools/convert_sheet.py --all --check >/dev/null && echo 'Figuren: ok' && \
  python3 tests/test_hunt.py >/dev/null && echo 'Jagd: ok' && \
  DISPLAY=:0 python3 -c 'import tkinter as tk; r=tk.Tk(); r.update(); r.destroy(); print(\"Tk-Fenster: ok\")' && \
  (pgrep -x picom >/dev/null && echo 'Compositor: picom an' || echo 'Compositor: AUS (picom & fuer Transparenztests starten)')"

echo "Alles bereit auf $HOST"
