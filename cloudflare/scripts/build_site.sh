#!/usr/bin/env bash
# Builds cloudflare/dist (the public static site) from cloudflare/site/ and copies the paid PDFs into cloudflare/private
# (bundled into the Worker, never into dist). Safe to rerun.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"   # cloudflare/
SITE="$HERE/site"   # cloudflare/site: the product site. Repo-root index.html and free-sample/index.html are the GitHub Pages redirects.
PDF_SRC="${PDF_SRC:-/workspace/coldsun-stripe-build/pdfs}"

DIST="$HERE/dist"
rm -rf "$DIST"
mkdir -p "$DIST"
for item in index.html style.css demo.js pdf-checkout.js assets pages sample free-sample thanks; do
  cp -R "$SITE/$item" "$DIST/"
done

mkdir -p "$HERE/private"
for f in cold-sun-color-in-3d-together-starter-pack.pdf cold-sun-color-in-3d-together-full-pdf.pdf; do
  if [ ! -f "$PDF_SRC/$f" ]; then
    echo "Missing paid PDF: $PDF_SRC/$f" >&2
    exit 1
  fi
  cp "$PDF_SRC/$f" "$HERE/private/$f"
done

# Safety check: no paid PDF may be inside the public assets directory.
if find "$DIST" -iname '*starter-pack*' -o -iname '*full-pdf*' -o -iname 'private' | grep -q .; then
  echo "Paid PDF found in dist; aborting." >&2
  exit 1
fi
echo "Built $DIST ($(find "$DIST" -type f | wc -l) files). Paid PDFs copied to cloudflare/private."
