#!/usr/bin/env bash
# Build and deploy Did The Agent Do It? to Cloudflare Pages.
# Requires env vars (never commit them):
#   CLOUDFLARE_API_TOKEN   - token with Account > Cloudflare Pages > Edit
#   CLOUDFLARE_ACCOUNT_ID  - defaults to the owner's account below if unset
# Kit secrets (KIT_API_KEY, KIT_TAG_ID / KIT_FORM_ID) live as encrypted env vars
# on the Pages project, not here. See scripts/set_pages_secrets.py.
set -euo pipefail
cd "$(dirname "$0")"
: "${CLOUDFLARE_API_TOKEN:?Set CLOUDFLARE_API_TOKEN}"
export CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-e09e649fcc6f6d17cbf3517cb33a31b3}"
export WRANGLER_SEND_METRICS=false
PROJECT="${PAGES_PROJECT:-didtheagentdoit}"
SITE_DIR="$(pwd)"

python3 build.py

# Wrangler v3 runs on Node 20; install it outside the repo once.
# (Run from the tool dir: wrangler needs a writable node_modules/.cache.)
WR_DIR="${WRANGLER_DIR:-$HOME/tools/wrangler}"
if [ ! -x "$WR_DIR/node_modules/.bin/wrangler" ]; then
  mkdir -p "$WR_DIR" && (cd "$WR_DIR" && npm init -y >/dev/null && npm i wrangler@3)
fi
# Run from the site dir so wrangler picks up ./functions (Pages Functions, e.g. /api/subscribe).
cd "$SITE_DIR"
mkdir -p node_modules/.cache  # wrangler cache dir (gitignored)
"$WR_DIR/node_modules/.bin/wrangler" pages deploy dist \
  --project-name "$PROJECT" --branch main --commit-dirty=true
echo "Live: https://didtheagentdoit.com  (also https://$PROJECT.pages.dev)"
