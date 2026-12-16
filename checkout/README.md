# coldsun-checkout (Vercel functions for the printable PDFs)

Serverless backend for selling the two printable PDF editions of *Color in 3D Together* by Cold Sun.

- POST /api/checkout with JSON {"product":"starter"} or {"product":"full"} creates a Stripe Checkout Session and returns {"url": ...}. Success goes to https://coldsun-lab.github.io/color-in-3d/thanks/?session_id={CHECKOUT_SESSION_ID}.
- GET /api/download?session_id=... checks with Stripe that the session is paid, is one of our two products, and has the right amount, then sends the matching PDF. Add &probe=1 to get JSON instead of the file (used by the thank-you page).
- Prices and names live in lib/products.js.

## Private PDFs

The PDFs are NOT committed (private/*.pdf is in .gitignore). They live on the box in
/workspace/coldsun-stripe-build/pdfs/ and are copied into checkout/private/ before deploying.
Build script: /workspace/coldsun-stripe-build/build_pdfs.py (source: /workspace/coloring-book-kdp/book-latest/interior_draft.pdf).

- Starter Pack: 9 pages = licence page + book pages 17, 19, 21, 23, 25, 31, 33, 35 (8 coloring pages; avoids p15 "Everything is relative" and p27, whose shapes are in the free 3-shape sample).
- Full PDF: 41 pages = title, licence, copyright, p5, p8, p9, p11, p13, the 32 coloring pages (odd pages 15-45 and 47-77), and the closing page 79.

## Deploy

    cd checkout
    cp /workspace/coldsun-stripe-build/pdfs/*.pdf private/
    npx vercel deploy --prod --yes --token "$VERCEL_TOKEN_AITBO" --scope <team>

Deploy from the CLI, not from Git: a Git-based deploy would not contain the PDFs.

## Environment

- STRIPE_SECRET_KEY: Stripe secret (or restricted) key. Test key now; to go live, replace it with the live key and redeploy.

The Checkout page name is set per session with branding_settings[display_name]=Cold Sun, and the card statement suffix is COLD SUN.
