// Cold Sun - Color in 3D Together
// Serves the static site and the Stripe checkout/download API.
// The paid PDFs are bundled into this script and are only returned after Stripe confirms payment.

import starterPdf from "../private/cold-sun-color-in-3d-together-starter-pack.pdf";
import fullPdf from "../private/cold-sun-color-in-3d-together-full-pdf.pdf";
import { localizeAmazonLinks } from "./amazon.js";

const PRODUCTS = {
  starter: {
    name: "Cold Sun \u2013 Color in 3D Together Starter Pack (8 coloring pages, PDF)",
    description: "Printable PDF. 8 isometric coloring pages plus a personal-use licence page. US Letter.",
    amount: 599,
    file: "cold-sun-color-in-3d-together-starter-pack.pdf",
    data: starterPdf,
  },
  full: {
    name: "Cold Sun \u2013 Color in 3D Together Full PDF (all 32 coloring pages)",
    description: "Printable PDF. All 32 isometric coloring pages without the blank backs, plus the intro pages and a personal-use licence page. US Letter.",
    amount: 799,
    file: "cold-sun-color-in-3d-together-full-pdf.pdf",
    data: fullPdf,
  },
};

// The paid PDF file names. The free sample PDFs have different names and stay public.
const PAID_NAMES = Object.values(PRODUCTS).map((p) => p.file.toLowerCase());

function json(obj, status = 200, extra = {}) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...extra },
  });
}

async function stripe(env, path, { method = "GET", form } = {}) {
  const key = env.STRIPE_SECRET_KEY;
  if (!key) throw new Error("STRIPE_SECRET_KEY is not set");
  const res = await fetch("https://api.stripe.com/v1/" + path, {
    method,
    headers: {
      Authorization: "Bearer " + key,
      ...(form ? { "Content-Type": "application/x-www-form-urlencoded" } : {}),
    },
    body: form ? form.toString() : undefined,
  });
  const data = await res.json();
  return { ok: res.ok, status: res.status, data };
}

async function createCheckout(request, env, url) {
  if (request.method !== "POST") return json({ error: "Use POST." }, 405);
  let body = {};
  const text = await request.text();
  try {
    body = JSON.parse(text);
  } catch {
    body = Object.fromEntries(new URLSearchParams(text));
  }
  const productKey = body && typeof body.product === "string" ? body.product : "";
  const product = Object.prototype.hasOwnProperty.call(PRODUCTS, productKey) ? PRODUCTS[productKey] : null;
  if (!product) return json({ error: "Unknown product." }, 400);

  // Success and cancel return to whatever host served this request (workers.dev, localhost, ...).
  const site = url.origin;
  const form = new URLSearchParams();
  form.set("mode", "payment");
  form.set("line_items[0][quantity]", "1");
  form.set("line_items[0][price_data][currency]", "usd");
  form.set("line_items[0][price_data][unit_amount]", String(product.amount));
  form.set("line_items[0][price_data][product_data][name]", product.name);
  form.set("line_items[0][price_data][product_data][description]", product.description);
  form.set("metadata[product]", productKey);
  form.set("payment_intent_data[metadata][product]", productKey);
  form.set("payment_intent_data[description]", product.name);
  form.set("success_url", site + "/thanks/?session_id={CHECKOUT_SESSION_ID}");
  form.set("cancel_url", site + "/#pdf");
  form.set("submit_type", "pay");
  // Show "Cold Sun" instead of the Stripe account's own business name on the checkout page.
  form.set("branding_settings[display_name]", "Cold Sun");
  form.set("payment_intent_data[statement_descriptor_suffix]", "COLD SUN");

  try {
    const { ok, data } = await stripe(env, "checkout/sessions", { method: "POST", form });
    if (!ok || !data.url) {
      console.error("stripe checkout error", data && data.error && data.error.message);
      return json({ error: "Could not start checkout. Please try again." }, 502);
    }
    return json({ url: data.url });
  } catch (e) {
    console.error("checkout failed", e.message);
    return json({ error: "Checkout is not available right now." }, 500);
  }
}

async function verify(env, sessionId) {
  // Only allow characters Stripe uses in session ids, so nothing odd is forwarded.
  if (!sessionId || !/^cs_(test|live)_[A-Za-z0-9]+$/.test(sessionId) || sessionId.length > 255) {
    return { status: 400, error: "Missing or invalid session." };
  }
  const { ok, status, data } = await stripe(env, "checkout/sessions/" + encodeURIComponent(sessionId));
  if (!ok) return { status: status === 404 ? 404 : 502, error: "We couldn't find that order." };
  if (data.mode !== "payment") return { status: 403, error: "This order isn't a PDF purchase." };
  if (data.payment_status !== "paid") return { status: 402, error: "This order hasn't been paid yet." };
  const key = data.metadata && data.metadata.product;
  const product = key && Object.prototype.hasOwnProperty.call(PRODUCTS, key) ? PRODUCTS[key] : null;
  if (!product) return { status: 403, error: "This order isn't a PDF purchase." };
  if (data.amount_total !== product.amount || data.currency !== "usd") {
    return { status: 403, error: "This order doesn't match a PDF product." };
  }
  return { key, product };
}

async function download(request, env, url) {
  if (request.method !== "GET" && request.method !== "HEAD") return json({ error: "Use GET." }, 405);
  const sessionId = url.searchParams.get("session_id") || "";
  let result;
  try {
    result = await verify(env, sessionId);
  } catch (e) {
    console.error("verify failed", e.message);
    return json({ error: "Downloads aren't available right now." }, 500);
  }
  if (result.error) return json({ error: result.error }, result.status, { "Cache-Control": "private, no-store" });

  const p = result.product;
  if (url.searchParams.get("probe") === "1") {
    return json({ ok: true, product: result.key, name: p.name, file: p.file }, 200, { "Cache-Control": "private, no-store" });
  }
  const bytes = p.data;
  if (!bytes || !bytes.byteLength) {
    return json({ error: "The file isn't available right now. Please contact Cold Sun." }, 500);
  }
  return new Response(request.method === "HEAD" ? null : bytes, {
    status: 200,
    headers: {
      "Content-Type": "application/pdf",
      "Content-Disposition": 'attachment; filename="' + p.file + '"',
      "Content-Length": String(bytes.byteLength),
      "Cache-Control": "private, no-store",
      "X-Robots-Tag": "noindex",
    },
  });
}

function looksLikePaidPdf(pathname) {
  let p = pathname;
  try { p = decodeURIComponent(pathname); } catch {}
  p = p.toLowerCase();
  return PAID_NAMES.some((n) => p.includes(n) || p.includes(n.replace(/\.pdf$/, ""))) || p.includes("/private/");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;

    if (path === "/api/checkout" || path === "/api/checkout/") return createCheckout(request, env, url);
    if (path === "/api/download" || path === "/api/download/") return download(request, env, url);
    if (path.startsWith("/api/")) return json({ error: "Not found." }, 404);

    // Defense in depth: the paid PDFs are not in the assets directory at all, but refuse such paths anyway.
    if (looksLikePaidPdf(path)) return new Response("Not found", { status: 404, headers: { "Cache-Control": "no-store" } });

    const asset = await env.ASSETS.fetch(request);
    if (request.method !== "GET") return asset;
    // Point Amazon links at the visitor's local Amazon store (country from Cloudflare).
    let country = request.cf && request.cf.country;
    // Local preview only (wrangler dev on localhost): ?amazon_country=DE simulates a visitor country.
    // Ignored on the deployed site, where the country always comes from Cloudflare.
    if ((url.hostname === "localhost" || url.hostname === "127.0.0.1") && url.searchParams.has("amazon_country")) {
      country = url.searchParams.get("amazon_country");
    }
    return localizeAmazonLinks(asset, country);
  },
};
