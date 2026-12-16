# Cloudflare setup: what Liang needs to do (about 10 minutes)

1. Sign up: open https://dash.cloudflare.com/sign-up and create a free account with coldsun.lab@gmail.com.
   Verify the email. Do NOT add a payment method; the free Workers plan is enough.
2. Pick the workers.dev subdomain when the dashboard asks (Workers & Pages -> your subdomain).
   Use something like "coldsun" so the site is https://color-in-3d.coldsun.workers.dev.
   Don't use a personal name.
3. Give access, either way:
   A) API token (preferred): My Profile -> API Tokens -> Create Token -> template "Edit Cloudflare Workers".
      Account permissions: Workers Scripts = Edit. Keep Account Settings = Read if the template has it.
      Continue to summary -> Create Token -> copy it. Tell the assistant it's ready, or save it as a secret.
      Don't paste it into chat if you can avoid it.
   B) Browser login on the box: tell the assistant, it runs wrangler login on the box screen,
      and you approve the Cloudflare authorization page yourself.
4. After that the assistant runs:
   STRIPE_SECRET_KEY="$STRIPE_SECRET_KEY_AITBO_TEST" bash cloudflare/deploy_cloudflare.sh
   and tests the live test-mode checkout.
