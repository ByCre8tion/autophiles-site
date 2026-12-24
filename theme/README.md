# AUTOPHILES Shopify theme

This folder is the Shopify theme and the source of truth for the live site. The Astro demo in the rest of the repo is kept
for reference only; do not regenerate this folder from it.

Push with Shopify CLI from the repo root: `shopify theme push --path theme --store bambgt-xv --theme <id>`.

Layout: sections/*.liquid are the editable blocks (home-*, play-*, sb-*, about-*, faq-* and so on, named by page),
main-* are the standard Shopify pages (product, collection, cart, search, account), product-* are the product page
sections used by templates/product.*.json. Assets: ap.css is the stylesheet, ap.js the bundled scripts.


## Customizer layout (Dec 2026 pass)
- Header, Announcement bar and Footer are section groups (`sections/header-group.json`, `sections/footer-group.json`) and show in the customizer sidebar on every page.
- Theme settings hold only Colors, Brand (favicon) and Products and pre-orders.
- Every content section has plain labels: Subheading number / Subheading / Show subheading, Heading line 1..3, Body text, Paragraph N, Image N, Button N label / link.
- Home: Hero, Statement (text editable in four pieces around three images), Product spotlight (product picker), Product grid (collection), Polaroid rows (blocks: Row 1 / Row 2, image + caption), Deal yourself in.
- `tools/theme-polish.py` is the label and name sweep; rerun it after regenerating sections.
