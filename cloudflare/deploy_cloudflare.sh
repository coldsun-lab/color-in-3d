#!/usr/bin/env bash
# Deploy the Cold Sun site + Stripe checkout to Cloudflare Workers (free plan).
#
# Auth, either:
#   export CLOUDFLARE_API_TOKEN=...            (optionally CLOUDFLARE_ACCOUNT_ID=...)
#   or run: npx wrangler login                 (browser login, once)
#
# Stripe key: set STRIPE_SECRET_KEY in the environment (test key now, live key later).
#   If it is not set, the script keeps whatever secret is already on the Worker.
#
# Usage:  STRIPE_SECRET_KEY="$STRIPE_SECRET_KEY_AITBO_TEST" bash cloudflare/deploy_cloudflare.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

WR="${WRANGLER:-/workspace/coldsun-cf/node_modules/.bin/wrangler}"
[ -x "$WR" ] || WR="npx -y wrangler@4"

echo "==> Building site and copying paid PDFs into cloudflare/private (not into the public assets)"
bash scripts/build_site.sh

if [ -z "${CLOUDFLARE_API_TOKEN:-}" ]; then
  if "$WR" whoami 2>&1 | grep -qi 'not authenticated'; then
    echo "Not logged in. Set CLOUDFLARE_API_TOKEN or run: $WR login" >&2
    exit 1
  fi
fi

echo "==> Deploying Worker 'color-in-3d'"
OUT="$("$WR" deploy 2>&1 | tee /dev/stderr)"

if [ -n "${STRIPE_SECRET_KEY:-}" ]; then
  echo "==> Setting secret STRIPE_SECRET_KEY"
  printf '%s' "$STRIPE_SECRET_KEY" | "$WR" secret put STRIPE_SECRET_KEY >/dev/null
  echo "Secret set."
else
  echo "==> STRIPE_SECRET_KEY not in environment; leaving the existing Worker secret unchanged."
  echo "    To set it: printf '%s' \"$STRIPE_SECRET_KEY_AITBO_TEST\" | $WR secret put STRIPE_SECRET_KEY"
fi

URL="$(printf '%s\n' "$OUT" | grep -oE 'https://[a-z0-9.-]+\.workers\.dev' | head -1 || true)"
echo
echo "Deployed. Site URL: ${URL:-see the wrangler output above}"
