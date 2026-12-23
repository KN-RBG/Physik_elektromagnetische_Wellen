#!/bin/bash
set -e
cd "$(dirname "$0")"
base="$(realpath ../..)"
mkdir -p /tmp/ew08-x /tmp/ew08-cache /tmp/ew08-mpl
export XDG_CACHE_HOME=/tmp/ew08-cache MPLCONFIGDIR=/tmp/ew08-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export FONTCONFIG_FILE="$base/kapitel-schwingungen/10/fonts.conf"
export XAUTHORITY=/tmp/ew08-x/Xauthority
export DISPLAY=127.0.0.1:193
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
"$base/sim05-local/tools/xvfb/usr/bin/Xvfb" :193 -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true' EXIT
sleep 2
python -X faulthandler -u test_gui.py |& tee gui-tests.log
