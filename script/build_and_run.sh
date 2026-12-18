#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
# Stop only this checkout's development instance, never CAVA or installed SonicViz.
if [[ -f .venv/sonicviz.pid ]]; then
  SONICVIZ_PID="$(cat .venv/sonicviz.pid)"
  if [[ "$SONICVIZ_PID" =~ ^[0-9]+$ ]] && ps -p "$SONICVIZ_PID" -o command= | rg -F "$ROOT_DIR/.venv/bin/python -m sonicviz.app" >/dev/null; then
    kill "$SONICVIZ_PID" 2>/dev/null || true
  fi
fi
if [[ ! -x .venv/bin/python ]]; then "${SONICVIZ_PYTHON:-python3}" -m venv .venv; fi
.venv/bin/python -m pip install -e . > .venv/install.log
if [[ "${1:-}" == '--verify' ]]; then
  exec .venv/bin/python -m sonicviz.app --config "$ROOT_DIR/.venv/test-preferences.json" --graphics --self-test "$ROOT_DIR/work/validation"
fi
printf '%s\n' "$$" > .venv/sonicviz.pid
exec "$ROOT_DIR/.venv/bin/python" -m sonicviz.app "$@"
