#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/ew05-x /tmp/ew05-cache /tmp/ew05-mpl /tmp/ew05-fontcache
export XDG_CACHE_HOME=/tmp/ew05-cache MPLCONFIGDIR=/tmp/ew05-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/ew05-x/Xauthority DISPLAY=127.0.0.1:145 FONTCONFIG_FILE="$PWD/kapitel-em-wellen/05/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :145 -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-em-wellen/05/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-em-wellen/05/test_gui.py > kapitel-em-wellen/05/gui-tests.log 2>&1
