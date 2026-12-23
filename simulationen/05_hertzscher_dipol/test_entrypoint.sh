#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/ew05-entry-x /tmp/ew05-cache /tmp/ew05-mpl /tmp/ew05-fontcache
export XDG_CACHE_HOME=/tmp/ew05-cache MPLCONFIGDIR=/tmp/ew05-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/ew05-entry-x/Xauthority DISPLAY=127.0.0.1:195 FONTCONFIG_FILE="$PWD/kapitel-em-wellen/05/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY";cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :195 -screen 0 1366x768x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > /tmp/ew05-entry-x/xvfb.log 2>&1 & xp=$!
trap 'kill "$app" "$xp" 2>/dev/null || true' EXIT
sleep 2
python kapitel-em-wellen/05/05_Hertzscher_Dipol.py >/tmp/ew05-entry-x/app.log 2>&1 & app=$!
for i in {1..15};do
 if xwininfo -root -tree 2>/dev/null | grep -q 'Hertzscher Dipol'; then
   xwininfo -root -tree | grep 'Hertzscher Dipol'; kill -0 "$app"; echo 'PASS: standalone .py entry point opens its actual Tk window.'; exit 0
 fi
 sleep 1
done
cat /tmp/ew05-entry-x/app.log
exit 1
