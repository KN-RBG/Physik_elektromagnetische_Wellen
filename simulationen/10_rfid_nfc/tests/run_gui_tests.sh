#!/bin/bash
set -e
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
# Standard Linux Xvfb or bundled cloud test binary; can be overridden.
xvfb="${XVFB_EXECUTABLE:-$(command -v Xvfb || true)}"
if [[ -z "$xvfb" && -x "$here/../../sim05-local/tools/xvfb/usr/bin/Xvfb" ]]; then xvfb="$here/../../sim05-local/tools/xvfb/usr/bin/Xvfb"; fi
[[ -x "$xvfb" ]] || { echo "Xvfb nicht gefunden; XVFB_EXECUTABLE setzen oder test_gui.py auf sichtbarem Desktop ausführen."; exit 1; }
display_no="${XVFB_DISPLAY_NUMBER:-161}"
temp="$(mktemp -d /tmp/ew10-test.XXXXXX)"
mkdir -p "$temp/cache" "$temp/mpl" "$temp/fonts"
export XDG_CACHE_HOME="$temp/cache" MPLCONFIGDIR="$temp/mpl" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cat >"$temp/fontconfig.xml" <<EOF
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir><dir>/usr/share/fonts/truetype/liberation</dir>
<cachedir>$temp/fonts</cachedir><include ignore_missing="yes">/etc/fonts/conf.d</include>
</fontconfig>
EOF
export FONTCONFIG_FILE="$temp/fontconfig.xml" XAUTHORITY="$temp/Xauthority" DISPLAY="127.0.0.1:$display_no"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
"$xvfb" ":$display_no" -screen 0 "${XVFB_SCREEN_SIZE:-1366x768x24}" -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u test_gui.py > gui-tests.log 2>&1
