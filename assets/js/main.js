/* EJ AGRI-VET TRADING CORP. — progressive enhancements (site works without JS) */
(function () {
  "use strict";
  document.documentElement.classList.remove("no-js");

  // Mobile navigation
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
        toggle.focus();
      }
    });
  }

  // Header shadow on scroll
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("is-scrolled", window.scrollY > 8); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Reveal on scroll
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("is-visible"); io.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-visible"); });
  }

  // Footer year
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  // Products: category filter (supports #feeds style deep links)
  var filterBtns = document.querySelectorAll(".filter-btn");
  if (filterBtns.length) {
    var cards = document.querySelectorAll(".brand-card");
    var countEl = document.getElementById("result-count");
    var applyFilter = function (cat, updateHash) {
      var shown = 0;
      filterBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filter === cat)); });
      cards.forEach(function (c) {
        var match = cat === "all" || c.dataset.category === cat;
        c.hidden = !match;
        if (match) shown++;
      });
      if (countEl) countEl.textContent = "Showing " + shown + " of " + cards.length + " brands";
      if (updateHash) history.replaceState(null, "", cat === "all" ? location.pathname : "#" + cat);
    };
    filterBtns.forEach(function (b) {
      b.addEventListener("click", function () { applyFilter(b.dataset.filter, true); });
    });
    var initial = location.hash.replace("#", "");
    var valid = Array.prototype.some.call(filterBtns, function (b) { return b.dataset.filter === initial; });
    applyFilter(valid ? initial : "all", false);
  }

  // Facebook Page Plugin: size to its container (Meta allows 180-500px wide)
  var fb = document.getElementById("fb-page");
  if (fb) {
    var w = Math.max(180, Math.min(500, Math.floor(fb.parentNode.clientWidth)));
    fb.width = w;
    fb.src = "https://www.facebook.com/plugins/page.php?href=" + encodeURIComponent(fb.dataset.page) +
      "&tabs=timeline&width=" + w + "&height=640&small_header=false&adapt_container_width=true&hide_cover=false&show_facepile=false";
  }

  // Branches: search filter
  var search = document.getElementById("branch-search");
  if (search) {
    var branchCards = document.querySelectorAll(".branch-card[data-search]");
    var status = document.getElementById("branch-status");
    search.addEventListener("input", function () {
      var q = search.value.trim().toLowerCase();
      var n = 0;
      branchCards.forEach(function (c) {
        var ok = !q || c.dataset.search.indexOf(q) !== -1;
        c.classList.toggle("is-hidden", !ok);
        if (ok) n++;
      });
      document.querySelectorAll(".branch-group").forEach(function (g) {
        g.classList.toggle("is-hidden", !g.querySelector(".branch-card:not(.is-hidden)"));
      });
      var empty = document.getElementById("branch-empty");
      if (empty) empty.hidden = n !== 0;
      if (status) status.textContent = "Showing " + n + " of " + branchCards.length + " locations";
    });
  }

  // Branches: interactive map (Leaflet, self-hosted, loaded only on this page)
  var mapEl = document.getElementById("branch-map");
  if (mapEl && window.L) {
    var data = JSON.parse(document.getElementById("branch-data").textContent);
    var map = L.map(mapEl, { scrollWheelZoom: false });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    L.Icon.Default.imagePath = mapEl.dataset.iconPath;
    var bounds = [];
    data.forEach(function (b) {
      var m = L.marker([b.lat, b.lng], { title: b.name, alt: b.name }).addTo(map);
      var p = document.createElement("div");
      var h = document.createElement("strong"); h.textContent = b.name; p.appendChild(h);
      var a = document.createElement("div"); a.textContent = b.address; p.appendChild(a);
      if (b.id) { var l = document.createElement("a"); l.href = "#" + b.id; l.textContent = "Phone and directions"; p.appendChild(l); }
      m.bindPopup(p);
      bounds.push([b.lat, b.lng]);
    });
    map.fitBounds(bounds, { padding: [40, 40] });
    var fb = mapEl.querySelector(".map-fallback");
    if (fb) fb.remove();
  }

  // Contact: prefill from ?brand= and compose an email (no server needed)
  var form = document.getElementById("contact-form");
  if (form) {
    var params = new URLSearchParams(location.search);
    var brand = params.get("brand");
    if (brand) {
      var subj = form.querySelector("#subject");
      var msg = form.querySelector("#message");
      if (subj) subj.value = "Product inquiry: " + brand.slice(0, 60);
      if (msg && !msg.value) msg.value = "Hello EJ AGRI-VET, I would like to ask about " + brand.slice(0, 60) + " products (availability and prices).\n\n";
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var v = function (id) { var el = form.querySelector("#" + id); return el ? el.value.trim() : ""; };
      var body = v("message") + "\n\n— " + v("name") + (v("phone") ? "\nPhone: " + v("phone") : "") + "\nEmail: " + v("email") + (v("branch") ? "\nPreferred branch: " + v("branch") : "");
      var href = "mailto:" + form.dataset.to + "?subject=" + encodeURIComponent(v("subject") || "Website inquiry") + "&body=" + encodeURIComponent(body);
      window.location.href = href;
      var note = document.getElementById("form-status");
      if (note) note.textContent = "Your email app should open with your message ready to send. If it doesn't, email us directly at " + form.dataset.to + ".";
    });
  }
})();
