# GitHub Pages redirect (prepared, NOT applied, NOT on main)

github-pages-redirect.patch replaces index.html and free-sample/index.html with small pages that
meta-refresh (plus a JS replace that keeps ?query and #hash) and set a canonical link to the new Cloudflare site.

https://NEW-SITE-HOST is a placeholder. The real address will be https://color-in-3d.<account-subdomain>.workers.dev.

When the Cloudflare site is live and tested:
    cd <repo on branch cloudflare>
    NEW=https://color-in-3d.<account-subdomain>.workers.dev
    sed "s#https://NEW-SITE-HOST#NEWURL#g" cloudflare/github-pages-redirect/github-pages-redirect.patch > /tmp/redirect.patch
    (then replace NEWURL in /tmp/redirect.patch with the real address)
    git checkout -b gh-pages-redirect cloudflare
    git apply /tmp/redirect.patch
    git commit -am "Redirect GitHub Pages to the Cloudflare site"
    # push gh-pages-redirect, review, then merge into main (Liang decides).

Note: GitHub Pages can't send real 301 redirects; meta-refresh + canonical is the usual workaround.
