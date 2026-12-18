#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SONICVIZ_PYTHON="${SONICVIZ_PYTHON:-python3}"
SONICVIZ_PREFIX="${SONICVIZ_PREFIX:-$HOME/.local/share/sonicviz}"
SONICVIZ_BIN_DIR="${SONICVIZ_BIN_DIR:-$HOME/.local/bin}"
"$SONICVIZ_PYTHON" -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
if ! command -v cava >/dev/null 2>&1 && [[ -z "${SONICVIZ_CAVA:-}" ]]; then
  echo 'Install CAVA first (macOS: brew install cava), or set SONICVIZ_CAVA.' >&2
  exit 1
fi
mkdir -p "$SONICVIZ_PREFIX" "$SONICVIZ_BIN_DIR"
"$SONICVIZ_PYTHON" -m venv "$SONICVIZ_PREFIX/venv"
"$SONICVIZ_PREFIX/venv/bin/python" -m pip install "$ROOT_DIR"
SONICVIZ_TARGET="$SONICVIZ_BIN_DIR/sonicviz"
if [[ -e "$SONICVIZ_TARGET" || -L "$SONICVIZ_TARGET" ]]; then
  if [[ ! -L "$SONICVIZ_TARGET" || "$(readlink "$SONICVIZ_TARGET")" != "$SONICVIZ_PREFIX/venv/bin/sonicviz" ]]; then
    echo "Existing command preserved: $SONICVIZ_TARGET. Choose another SONICVIZ_BIN_DIR." >&2
    exit 1
  fi
else
  ln -s "$SONICVIZ_PREFIX/venv/bin/sonicviz" "$SONICVIZ_TARGET"
fi
"$SONICVIZ_TARGET" --version
printf '\nInstalled: %s\nRun: %s\n' "$SONICVIZ_TARGET" "$SONICVIZ_TARGET"
