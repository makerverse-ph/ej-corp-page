#!/usr/bin/env python3
"""Regenerate every branch listing on the site from data/branches.json.

Edit data/branches.json (add, remove or change a location), then run:

    python3 scripts/build_branches.py

It rewrites, in place:
  - branches/index.html: directory cards, province jump links, map data, JSON-LD
  - index.html: the "Conveniently located" summary and its JSON-LD store
  - contact/index.html: the "Preferred branch" dropdown
  - every page: footer province links, organization JSON-LD, store counts

Only the parts between <!-- branches:NAME:start --> and <!-- branches:NAME:end -->
markers, the JSON-LD blocks, and phrases like "86 stores" are touched.
"""
import html
import json
import pathlib
import re
import unicodedata
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://www.ejagrivet.com"
PAGES = ["index.html", "about/index.html", "products/index.html", "branches/index.html",
         "contact/index.html", "404.html"]
HOURS = [{"@type": "OpeningHoursSpecification",
          "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
          "opens": "08:00", "closes": "18:00"}]

ICON = {
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
    "map": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M1 6v16l7-4 8 4 7-4V2l-7 4-8-4-7 4z"/><path d="M8 2v16M16 6v16"/></svg>',
}
TAGS = {"head-office": ("Head office", "tag hq"), "flagship": ("Flagship store", "tag hq"),
        "warehouse": ("Warehouse", "tag wh"), "branch": ("Branch", "tag")}

e = html.escape


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def tel(p):
    return "+63" + p[1:]


def show_phone(p):
    if p.startswith("09"):
        return f"{p[:4]}&nbsp;{p[4:7]}&nbsp;{p[7:]}"
    return f"({p[:3]})&nbsp;{p[3:6]}&nbsp;{p[6:]}"


def directions(loc):
    if loc.get("pin"):
        return loc["pin"]
    return "https://www.google.com/maps/search/?api=1&query=" + quote("EJ AGRI-VET " + loc["address"])


def replace_marked(text, name, new, path):
    pat = re.compile(rf"(<!-- branches:{name}:start -->)(.*?)(<!-- branches:{name}:end -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"{path}: missing marker branches:{name}")
    return pat.sub(lambda m: m.group(1) + new + m.group(3), text, count=1)


def replace_ldjson(text, fn):
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', text, re.S)
    data = json.loads(m.group(2))
    fn(data)
    out = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return text[:m.start(2)] + out + text[m.end(2):]


def card(loc, heading="h4", reveal=False, compact=False):
    label, cls = TAGS[loc["type"]]
    phones = " · ".join(f'<a href="tel:{tel(p)}">{show_phone(p)}</a>' for p in loc["phones"])
    search = " ".join([loc["name"], label, loc["address"], loc["province"]]).lower()
    attrs = "" if compact else f' id="{loc["id"]}" data-search="{e(search)}"'
    rows = [f'<li>{ICON["pin"]}<span>{e(loc["address"])}</span></li>',
            f'<li>{ICON["phone"]}<span>{phones}</span></li>']
    if loc.get("email"):
        rows.append(f'<li>{ICON["mail"]}<a href="mailto:{loc["email"]}">{loc["email"]}</a></li>')
    actions = ""
    if not compact:
        actions = (f'\n          <div class="branch-actions">'
                   f'<a class="btn btn-green" href="{e(directions(loc))}" target="_blank" rel="noopener">{ICON["map"]}Directions<span class="sr-only"> to {e(loc["name"])}, {e(loc["locality"])} (opens Google Maps)</span></a>'
                   f'<a class="btn btn-outline" href="tel:{tel(loc["phones"][0])}">{ICON["phone"]}Call<span class="sr-only"> {e(loc["name"])}</span></a></div>')
    sub = "" if loc["locality"] in loc["name"] else f' <span class="branch-town">{e(loc["locality"])}</span>'
    return (f'<article class="card branch-card{" reveal" if reveal else ""}"{attrs}>\n'
            f'          <span class="{cls}">{label}</span><{heading}>{e(loc["name"])}{sub}</{heading}>\n'
            f'          <ul class="branch-meta">{"".join(rows)}</ul>{actions}\n'
            f'        </article>')


def store_ld(loc):
    parts = [p.strip() for p in loc["address"].split(",")]
    street = ", ".join(p for p in parts if p not in (loc["locality"], loc["province"])) or loc["locality"]
    s = {"@type": "Store", "@id": f"{SITE}/branches/#{loc['id']}",
         "name": f"EJ AGRI-VET — {loc['name']}" + ("" if loc["locality"] in loc["name"] else f", {loc['locality']}"),
         "parentOrganization": {"@id": f"{SITE}/#organization"}, "url": f"{SITE}/branches/#{loc['id']}",
         "image": f"{SITE}/assets/img/photos/branches-1080.jpg", "telephone": tel(loc["phones"][0]),
         "priceRange": "₱", "openingHoursSpecification": HOURS,
         "address": {"@type": "PostalAddress", "streetAddress": street, "addressLocality": loc["locality"],
                     "addressRegion": loc["province"], "addressCountry": "PH"}}
    if "lat" in loc:
        s["geo"] = {"@type": "GeoCoordinates", "latitude": loc["lat"], "longitude": loc["lng"]}
    if loc.get("pin"):
        s["hasMap"] = loc["pin"]
    return s


def main():
    data = json.loads((ROOT / "data/branches.json").read_text(encoding="utf-8"))
    locs = data["locations"]
    provinces = [p for p in data["provinces"] if any(l["province"] == p for l in locs)]
    head = next(l for l in locs if l["type"] == "head-office")
    stores = [l for l in locs if l["type"] in ("branch", "flagship")]
    rank = {"head-office": 0, "flagship": 1, "branch": 2, "warehouse": 3}

    def in_prov(p):
        return sorted((l for l in locs if l["province"] == p), key=lambda l: (rank[l["type"]], l["name"].lower()))

    n_stores = len(stores)

    # Branches page
    p = ROOT / "branches/index.html"
    t = p.read_text(encoding="utf-8")
    jump = "".join(f'<li><a href="#{slug(pr)}">{e(pr)} <span>{len(in_prov(pr))}</span></a></li>' for pr in provinces)
    t = replace_marked(t, "jump", f'<ul class="province-jump">{jump}</ul>', p)
    groups = []
    for pr in provinces:
        items = in_prov(pr)
        word = "location" if len(items) == 1 else "locations"
        groups.append(f'<section class="branch-group" id="{slug(pr)}" aria-labelledby="g-{slug(pr)}">\n'
                      f'      <h3 class="group-title" id="g-{slug(pr)}">{e(pr)} <span>{len(items)} {word}</span></h3>\n'
                      f'      <div class="branch-grid">' + "".join(card(l) for l in items) + '</div>\n    </section>')
    t = replace_marked(t, "grid", "\n    " + "\n    ".join(groups) + "\n    ", p)
    mapdata = []
    for l in locs:
        if "lat" not in l or l["type"] == "flagship" and "lat" in head and (l["lat"], l["lng"]) == (head["lat"], head["lng"]):
            continue
        name = "Head Office & Flagship Store" if l is head else l["name"] + ("" if l["locality"] in l["name"] else f", {l['locality']}")
        mapdata.append({"id": l["id"], "name": name, "address": l["address"], "lat": l["lat"], "lng": l["lng"]})
    t = re.sub(r'(<script type="application/json" id="branch-data">)(.*?)(</script>)',
               lambda m: m.group(1) + json.dumps(mapdata, ensure_ascii=False).replace("</", "<\\/") + m.group(3), t, flags=re.S)

    def ld_branches(d):
        d["@graph"] = [g for g in d["@graph"] if g["@type"] != "Store"] + [store_ld(l) for l in stores]
    t = replace_ldjson(t, ld_branches)
    p.write_text(t, encoding="utf-8")

    # Homepage summary
    p = ROOT / "index.html"
    t = p.read_text(encoding="utf-8")
    # Count only stores (not the head office or warehouses) so the tiles add up to n_stores.
    counts = {pr: sum(1 for l in stores if l["province"] == pr) for pr in provinces}
    tiles = "".join(f'<li><a class="card province-card" href="branches/#{slug(pr)}"><strong>{e(pr)}</strong>'
                    f'<span>{counts[pr]} {"store" if counts[pr] == 1 else "stores"}</span></a></li>'
                    for pr in provinces)
    t = replace_marked(t, "summary", f'\n    <div class="loc-summary">{card(head, "h3", True, True)}'
                       f'<ul class="province-grid reveal">{tiles}</ul></div>\n    ', p)
    flagship = next(l for l in stores if l["type"] == "flagship")
    t = replace_ldjson(t, lambda d: d.__setitem__("@graph", [g for g in d["@graph"] if g["@type"] != "Store"] + [store_ld(flagship)]))
    p.write_text(t, encoding="utf-8")

    # Contact dropdown
    p = ROOT / "contact/index.html"
    t = p.read_text(encoding="utf-8")
    opts = "".join(f'<optgroup label="{e(pr)}">' + "".join(
        f'<option>{e(l["name"] + ("" if l["locality"] in l["name"] else ", " + l["locality"]))}</option>'
        for l in in_prov(pr) if l["type"] != "warehouse") + "</optgroup>" for pr in provinces)
    t = replace_marked(t, "options", '<option value="">Any branch</option>' + opts, p)
    p.write_text(t, encoding="utf-8")

    # Every page: footer links, organization JSON-LD, counts
    desc = f"Agricultural and veterinary supplies distributor headquartered in Dipolog City, with {n_stores} stores across Mindanao."
    for rel in PAGES:
        p = ROOT / rel
        t = p.read_text(encoding="utf-8")
        pre = "./" if rel.count("/") == 0 else "../"
        links = "".join(f'<li><a href="{pre}branches/#{slug(pr)}">{e(pr)}</a></li>' for pr in provinces)
        t = replace_marked(t, "footer", f"<ul>{links}</ul>", p)

        def ld_org(d):
            for g in d["@graph"]:
                if g["@type"] == "Organization":
                    g["description"] = desc
                    g["address"]["streetAddress"] = "2F, Gomez St., Barra"
        t = replace_ldjson(t, ld_org)
        t = re.sub(r"\b\d+ stores across Mindanao", f"{n_stores} stores across Mindanao", t)
        t = re.sub(r'(<strong data-store-count>)\d+(</strong>)', rf"\g<1>{n_stores}\g<2>", t)
        p.write_text(t, encoding="utf-8")
    print(f"{len(locs)} locations ({n_stores} stores) in {len(provinces)} provinces; {len(mapdata)} map pins")


if __name__ == "__main__":
    main()
