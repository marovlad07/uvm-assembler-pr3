#!/bin/sh
set -eu
PROJECT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$PROJECT_DIR/src"
export PYTHONUTF8=1
exec python3 -m uvm "$@"
