#!/bin/bash
set -e
cd "$(dirname "$0")/.."
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/ew07-mpl}" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
"${PYTHON_BIN:-python}" -u tests/test_gui.py > tests/gui-tests.log 2>&1
