#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
node tests/core.test.js
python3 tests/e2e.py
