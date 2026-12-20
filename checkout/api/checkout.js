const { PRODUCTS, SITE, cors, stripe } = require("../lib/products");

module.exports = async (req, res) => {
  cors(req, res);
  res.setHeader("Cache-Control", "no-store");
  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "POST") return res.status(405).json({ error: "Use POST." });

  let body = req.body;
  if (typeof body === "string") {
    try { body = JSON.parse(body); } catch { body = Object.fromEntries(new URLSearchParams(body)); }
  }
  const productKey = body && typeof body.product === "string" ? body.product : "";
  const product = PRODUCTS[productKey];
  if (!product) return res.status(400).json({ error: "Unknown product." });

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
  form.set("success_url", `${SITE}/thanks/?session_id={CHECKOUT_SESSION_ID}`);
  form.set("cancel_url", `${SITE}/#pdf`);
  form.set("submit_type", "pay");
  // Show "Cold Sun" instead of the Stripe account's own business name on the checkout page.
  form.set("branding_settings[display_name]", "Cold Sun");
  form.set("payment_intent_data[statement_descriptor_suffix]", "COLD SUN");

  try {
    const { ok, data } = await stripe("checkout/sessions", { method: "POST", form });
    if (!ok || !data.url) {
      console.error("stripe checkout error", data && data.error && data.error.message);
      return res.status(502).json({ error: "Could not start checkout. Please try again." });
    }
    return res.status(200).json({ url: data.url });
  } catch (e) {
    console.error("checkout failed", e.message);
    return res.status(500).json({ error: "Checkout is not available right now." });
  }
};
