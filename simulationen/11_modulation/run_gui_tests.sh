#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/ew11-x /tmp/ew11-cache /tmp/ew11-mpl /tmp/ew11-fontcache
export XDG_CACHE_HOME=/tmp/ew11-cache MPLCONFIGDIR=/tmp/ew11-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/ew11-x/Xauthority DISPLAY=127.0.0.1:211 FONTCONFIG_FILE="$PWD/kapitel-em-wellen/11/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :211 -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-em-wellen/11/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-em-wellen/11/test_gui.py > kapitel-em-wellen/11/gui-tests.log 2>&1
