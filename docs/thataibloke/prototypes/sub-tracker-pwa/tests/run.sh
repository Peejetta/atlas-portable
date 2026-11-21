#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "== core tests =="
node "$ROOT/tests/core.test.js"
echo
echo "== e2e / PWA checks =="
python3 "$ROOT/tests/e2e.py"
