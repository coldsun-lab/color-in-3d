const fs = require("fs");
const path = require("path");
const { PRODUCTS, cors, stripe } = require("../lib/products");

const SESSION_RE = /^cs_(test|live)_[A-Za-z0-9]{10,200}$/;

// Returns { product } if the session is a paid checkout for one of our products, else { error, status }.
async function verify(sessionId) {
  if (!SESSION_RE.test(sessionId || "")) return { status: 400, error: "Missing or invalid session." };
  const { ok, status, data } = await stripe("checkout/sessions/" + encodeURIComponent(sessionId));
  if (!ok) return { status: status === 404 ? 404 : 502, error: "We couldn't find that order." };
  if (data.mode !== "payment") return { status: 403, error: "This order isn't a PDF purchase." };
  if (data.payment_status !== "paid") return { status: 402, error: "This order hasn't been paid yet." };
  const key = data.metadata && data.metadata.product;
  const product = PRODUCTS[key];
  if (!product) return { status: 403, error: "This order isn't a PDF purchase." };
  if (data.amount_total !== product.amount || data.currency !== "usd") {
    return { status: 403, error: "This order doesn't match a PDF product." };
  }
  return { key, product };
}

module.exports = async (req, res) => {
  cors(req, res);
  res.setHeader("Cache-Control", "private, no-store");
  if (req.method === "OPTIONS") return res.status(204).end();
  if (req.method !== "GET") return res.status(405).json({ error: "Use GET." });

  const url = new URL(req.url, "http://localhost");
  const sessionId = url.searchParams.get("session_id") || "";
  let result;
  try {
    result = await verify(sessionId);
  } catch (e) {
    console.error("verify failed", e.message);
    return res.status(500).json({ error: "Downloads aren't available right now." });
  }
  if (result.error) return res.status(result.status).json({ error: result.error });

  if (url.searchParams.get("probe") === "1") {
    return res.status(200).json({ ok: true, product: result.key, name: result.product.name, file: result.product.file });
  }

  const filePath = path.join(process.cwd(), "private", result.product.file);
  let pdf;
  try {
    pdf = fs.readFileSync(filePath);
  } catch (e) {
    console.error("pdf missing", result.product.file);
    return res.status(500).json({ error: "The file isn't available right now. Please contact Cold Sun." });
  }
  res.setHeader("Content-Type", "application/pdf");
  res.setHeader("Content-Disposition", `attachment; filename="${result.product.file}"`);
  res.setHeader("Content-Length", String(pdf.length));
  return res.status(200).end(pdf);
};
