// Starts Stripe Checkout for the printable PDFs.
(function () {
  var API = ""; // same origin: the Worker serves the site and /api/*
  var buttons = document.querySelectorAll(".pdf-buy");
  var status = document.getElementById("pdf-status");
  buttons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var label = btn.textContent;
      buttons.forEach(function (b) { b.disabled = true; });
      btn.textContent = "Opening checkout…";
      if (status) status.textContent = "";
      fetch(API + "/api/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ product: btn.dataset.product })
      })
        .then(function (r) { return r.json().then(function (d) { if (!r.ok || !d.url) throw new Error(d.error || "failed"); return d; }); })
        .then(function (d) { window.location.href = d.url; })
        .catch(function () {
          buttons.forEach(function (b) { b.disabled = false; });
          btn.textContent = label;
          if (status) status.textContent = "Sorry, checkout didn't open. Please try again in a minute, or get the paperback on Amazon.";
        });
    });
  });
  window.addEventListener("pageshow", function () {
    buttons.forEach(function (b) { b.disabled = false; });
  });
})();
