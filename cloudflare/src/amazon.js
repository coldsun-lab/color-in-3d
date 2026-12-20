// Amazon country routing: send each visitor to the Amazon store for their country.
// The static HTML keeps the US link (https://www.amazon.com/dp/B0HSJ2X2YC) as the default, so without the
// Worker, or for countries without a local store, the link still works. Links that should follow the
// visitor's country are marked with data-amazon-local; the "Other Amazon stores" list links are fixed.

export const AMAZON_ASIN = "B0HSJ2X2YC";

// Store key -> Amazon domain. Every domain below was checked on 19 Dec 2026 and shows this book.
export const AMAZON_STORES = {
  US: { domain: "www.amazon.com", label: "United States" },
  CA: { domain: "www.amazon.ca", label: "Canada" },
  UK: { domain: "www.amazon.co.uk", label: "United Kingdom" },
  IE: { domain: "www.amazon.ie", label: "Ireland" },
  DE: { domain: "www.amazon.de", label: "Germany" },
  FR: { domain: "www.amazon.fr", label: "France" },
  ES: { domain: "www.amazon.es", label: "Spain" },
  IT: { domain: "www.amazon.it", label: "Italy" },
  NL: { domain: "www.amazon.nl", label: "Netherlands" },
  BE: { domain: "www.amazon.com.be", label: "Belgium" },
  PL: { domain: "www.amazon.pl", label: "Poland" },
  SE: { domain: "www.amazon.se", label: "Sweden" },
  JP: { domain: "www.amazon.co.jp", label: "Japan" },
  AU: { domain: "www.amazon.com.au", label: "Australia" },
  MX: { domain: "www.amazon.com.mx", label: "Mexico" },
};

// Visitor country (ISO 3166-1 alpha-2, as Cloudflare reports it) -> store key.
export const COUNTRY_TO_STORE = {
  US: "US", PR: "US", GU: "US", VI: "US", AS: "US", MP: "US",
  CA: "CA",
  GB: "UK", GG: "UK", JE: "UK", IM: "UK",
  IE: "IE",
  DE: "DE", AT: "DE", CH: "DE", LI: "DE", LU: "DE",
  FR: "FR", MC: "FR",
  ES: "ES", AD: "ES",
  IT: "IT", SM: "IT", VA: "IT",
  NL: "NL",
  BE: "BE",
  PL: "PL",
  SE: "SE",
  JP: "JP", TW: "JP",
  AU: "AU",
  MX: "MX",
};

export function storeForCountry(country) {
  const c = typeof country === "string" ? country.trim().toUpperCase() : "";
  return Object.prototype.hasOwnProperty.call(COUNTRY_TO_STORE, c) ? COUNTRY_TO_STORE[c] : "US";
}

export function amazonUrl(store) {
  const s = AMAZON_STORES[store] || AMAZON_STORES.US;
  return "https://" + s.domain + "/dp/" + AMAZON_ASIN;
}

const US_LOCAL_LINK = 'data-amazon-local href="https://www.amazon.com/dp/' + AMAZON_ASIN + '"';
function localLink(store) { return 'data-amazon-local href="' + amazonUrl(store) + '"'; }

// Replaces a literal string inside text nodes (used for the contents of <noscript>).
class ReplaceInText {
  constructor(from, to) { this.from = from; this.to = to; this.carry = ""; }
  text(chunk) {
    let s = this.carry + chunk.text;
    this.carry = "";
    s = s.split(this.from).join(this.to);
    if (!chunk.lastInTextNode) {
      // Hold back a tail that could be the start of a match split across chunks.
      for (let n = Math.min(this.from.length - 1, s.length); n > 0; n--) {
        if (this.from.startsWith(s.slice(s.length - n))) { this.carry = s.slice(s.length - n); s = s.slice(0, s.length - n); break; }
      }
    }
    chunk.replace(s, { html: true });
    if (chunk.lastInTextNode && this.carry) { chunk.after(this.carry, { html: true }); this.carry = ""; }
  }
}

class SetHref {
  constructor(href) { this.href = href; }
  element(el) { el.setAttribute("href", this.href); }
}

class MarkCurrentStore {
  constructor(store) { this.store = store; }
  element(el) {
    if (el.getAttribute("data-store") === this.store) el.setAttribute("aria-current", "true");
  }
}

// Rewrites the Amazon links in an HTML response for the given country. Other responses pass through.
export function localizeAmazonLinks(response, country) {
  const type = response.headers.get("Content-Type") || "";
  if (!type.includes("text/html")) return response;
  const store = storeForCountry(country);
  let rw = new HTMLRewriter().on("ul[data-amazon-stores] li[data-store]", new MarkCurrentStore(store));
  if (store !== "US") rw = rw.on("a[data-amazon-local]", new SetHref(amazonUrl(store)));
  let out = rw.transform(response);
  if (store !== "US") {
    // HTMLRewriter treats <noscript> contents as plain text, so fix the noscript Amazon link by string replace.
    out = new HTMLRewriter().onDocument(new ReplaceInText(US_LOCAL_LINK, localLink(store))).transform(out);
  }
  // 304 Not Modified (and HEAD) responses can carry immutable headers; they have no body to rewrite anyway.
  if (out.status !== 200) return out;
  // The page differs by country, so shared caches must key on it.
  const res = new Response(out.body, out);
  res.headers.append("Vary", "CF-IPCountry");
  return res;
}
