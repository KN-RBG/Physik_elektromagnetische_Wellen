#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/ew04-x /tmp/ew04-cache /tmp/ew04-mpl /tmp/ew04-fontcache
export XDG_CACHE_HOME=/tmp/ew04-cache MPLCONFIGDIR=/tmp/ew04-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cat >/tmp/ew04-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/ew04-fontcache</cachedir>
<alias><family>Arial</family><prefer><family>Liberation Sans</family><family>DejaVu Sans</family></prefer></alias>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/ew04-fonts.conf
export XAUTHORITY=/tmp/ew04-x/Xauthority
export EW04_DISPLAY=${EW04_DISPLAY:-146}
export DISPLAY=127.0.0.1:$EW04_DISPLAY
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :$EW04_DISPLAY -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-em-wellen/04/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-em-wellen/04/test_gui.py > kapitel-em-wellen/04/gui-tests.log 2>&1
