// Products sold as printable PDFs. Prices are in US cents.
const PRODUCTS = {
  starter: {
    name: "Cold Sun – Color in 3D Together Starter Pack (8 coloring pages, PDF)",
    description: "Printable PDF. 8 isometric coloring pages plus a personal-use licence page. US Letter.",
    amount: 599,
    file: "cold-sun-color-in-3d-together-starter-pack.pdf",
  },
  full: {
    name: "Cold Sun – Color in 3D Together Full PDF (all 32 coloring pages)",
    description: "Printable PDF. All 32 isometric coloring pages without the blank backs, plus the intro pages and a personal-use licence page. US Letter.",
    amount: 1199,
    file: "cold-sun-color-in-3d-together-full-pdf.pdf",
  },
};

const SITE = "https://coldsun-lab.github.io/color-in-3d";
const ALLOWED_ORIGINS = new Set([
  "https://coldsun-lab.github.io",
  "http://localhost:8000",
  "http://127.0.0.1:8000",
]);

function cors(req, res) {
  const origin = req.headers.origin;
  if (origin && ALLOWED_ORIGINS.has(origin)) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Vary", "Origin");
  }
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
}

async function stripe(path, { method = "GET", form } = {}) {
  const key = process.env.STRIPE_SECRET_KEY;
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

module.exports = { PRODUCTS, SITE, cors, stripe };
