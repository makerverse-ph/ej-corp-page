# EJ AGRI-VET TRADING CORP. — corporate website

Static, dependency-free corporate site for **EJ AGRI-VET TRADING CORP.** (Dipolog City, Philippines),
rebuilt from the content of the current site at https://www.ejagrivet.com.

## Structure

```
index.html              Home
about/index.html        About us (mission, why choose us, what we offer)
products/index.html     Brands by category, with filter and "Inquire" links
branches/index.html     Branch directory, search and map (Leaflet + OpenStreetMap)
contact/index.html      Contact details, business hours, inquiry form
404.html                Not-found page
assets/css/styles.css   All styles
assets/js/main.js       Small progressive enhancements (menu, filters, map, form)
assets/img/             Logo, photos, brand logos (WebP), icons, Open Graph image
assets/fonts/           Self-hosted Plus Jakarta Sans and Inter (variable, latin)
assets/vendor/leaflet/  Self-hosted Leaflet 1.9.4 (BSD-2-Clause)
sitemap.xml, robots.txt, site.webmanifest, favicon.ico, apple-touch-icon.png
```

Every page is plain HTML with relative links, so it works both at
`https://<user>.github.io/ej-corp-page/` and at a custom domain root.

## Local preview

```sh
python3 -m http.server 8080
# open http://localhost:8080/
```

## Deployment (GitHub Pages)

`.github/workflows/deploy-pages.yml` publishes the site on every push to `main`
(including merged pull requests) and can also be run manually from the Actions tab.

One-time setup in the repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

### Custom domain (when ready)

1. Settings → Pages → Custom domain: `www.ejagrivet.com`, then enable **Enforce HTTPS**.
2. At the DNS provider, point `www` (CNAME) to `<user>.github.io`, and the apex domain
   (A records) to GitHub Pages' IPs as listed in the GitHub Pages documentation.

Canonical URLs, Open Graph tags, JSON-LD and `sitemap.xml` already use `https://www.ejagrivet.com/`.

## SEO checklist (built in)

- Unique `<title>` and meta description per page, canonical URLs, `lang="en-PH"`
- Open Graph and Twitter Card tags with a 1200×630 share image
- JSON-LD structured data: `Organization`, `WebSite`, `Store` per branch (address, geo, phone, hours),
  `BreadcrumbList`, `ItemList` of brands
- Real URLs for every page (each returns HTTP 200, unlike the old single-page app)
- `sitemap.xml` + `robots.txt`; Google Analytics tag `G-66R2MHP5ME` carried over from the old site
- Semantic HTML, one `<h1>` per page, skip link, keyboard-accessible menu, visible focus,
  `prefers-reduced-motion` support
- Performance: WebP images with `srcset`, lazy loading, explicit width/height, self-hosted fonts
  with preload, no frameworks, map script only on the branches page

## Editing content

- Phone numbers, email, hours: header/footer are repeated in each HTML page (search and replace across files).
- Brands: `products/index.html` (add a `<li class="brand-card" data-category="feeds|chemicals|vet|seeds">`
  and a 240×240 WebP logo in `assets/img/brands/`).
- Branches: edit `data/branches.json`, then run `python3 scripts/build_branches.py`. It regenerates the
  branch directory, map pins, JSON-LD `Store` entries, homepage summary, contact dropdown, footer links and
  store counts. Each location has `name`, `type` (`head-office`, `flagship`, `branch` or `warehouse`),
  `locality`, `province`, `address`, `phones`, and optionally `pin` (Google Maps link) with `lat`/`lng`
  (map pin; without them the location is listed but not on the map). `data/` and `scripts/` are not deployed.
- Update `<lastmod>` in `sitemap.xml` after content changes.

The contact form opens the visitor's email app addressed to `hq@ejagrivet.com` (no server needed).
To receive submissions directly, point the form at a form service (e.g. Formspree) later.
