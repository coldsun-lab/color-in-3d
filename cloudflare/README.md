# Cloudflare Worker: Cold Sun - Color in 3D Together (site + Stripe checkout)

One Cloudflare Worker with Static Assets serves the whole product site and the checkout API.
Free plan, no card needed, no R2. Expected URL: https://color-in-3d.<account-subdomain>.workers.dev

## Layout
- wrangler.jsonc: Worker config. assets.directory = ./dist, run_worker_first = true, PDFs imported as Data modules.
- src/worker.js: routes /api/checkout and /api/download; everything else goes to the static assets.
- scripts/build_site.sh: builds ./dist from the repo root (index.html, style.css, demo.js, pdf-checkout.js,
  assets/, pages/, sample/, free-sample/, thanks/) and copies the two paid PDFs into ./private/.
  grid/, README, checkout/ (old Vercel code) and cloudflare/ are not published.
- private/: the paid PDFs at deploy time. Gitignored.
- deploy_cloudflare.sh: build + deploy + set secret + print URL.
- github-pages-redirect/: prepared redirect patch for the old GitHub Pages site (not applied).

## How the paid PDFs are protected
The paid PDFs are bundled into the Worker script, not uploaded as static assets, so there is no public
URL for them. They are returned only by /api/download after Stripe says the Checkout Session is paid,
is one of our two products, and has the right amount. run_worker_first sends every request through the
Worker, which also returns 404 for any path containing a paid PDF's file name or "private/".
The build script aborts if a paid PDF ever ends up in dist/.
The free PDFs (sample/everything-is-relative.pdf, free-sample/cold-sun-free-printable-3-shapes.pdf) stay public.

## Local test (no Cloudflare account needed)
    bash cloudflare/scripts/build_site.sh
    cd cloudflare
    umask 077; printf 'STRIPE_SECRET_KEY=%s\n' "$STRIPE_SECRET_KEY_AITBO_TEST" > .dev.vars
    /workspace/coldsun-cf/node_modules/.bin/wrangler dev --local --port 8787
    # .dev.vars is gitignored. Delete it when done.

## Deploy
    STRIPE_SECRET_KEY="$STRIPE_SECRET_KEY_AITBO_TEST" bash cloudflare/deploy_cloudflare.sh
Needs CLOUDFLARE_API_TOKEN (and optionally CLOUDFLARE_ACCOUNT_ID) or a previous wrangler login.
Going live later: rerun with STRIPE_SECRET_KEY set to the live key.

## Notes
- Success/cancel URLs use the request's own origin, so they work on localhost and on the final workers.dev host.
- The site calls /api/* on the same origin.
- Canonical/og URLs in index.html and free-sample/index.html still point to coldsun-lab.github.io. Update them
  once the final hostname is known (optional for sales, good for search).
- The share image/link in demo.js now use the address the page is served from.
