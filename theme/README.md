# AUTOPHILES Shopify theme

This folder is the Shopify theme and the source of truth for the live site. The Astro demo in the rest of the repo is kept
for reference only; do not regenerate this folder from it.

Push with Shopify CLI from the repo root: `shopify theme push --path theme --store bambgt-xv --theme <id>`.

Layout: sections/*.liquid are the editable blocks (home-*, play-*, sb-*, about-*, faq-* and so on, named by page),
main-* are the standard Shopify pages (product, collection, cart, search, account), product-* are the product page
sections used by templates/product.*.json. Assets: ap.css is the stylesheet, ap.js the bundled scripts.
