# AUTOPHILES website (demo, stage 1)

Astro 5 static site, GSAP + ScrollTrigger + Lenis, self hosted Oswald, Work Sans and IBM Plex Mono. Built to the AUTOPHILES Website Build Guide and the Agency Handoff copy.

## Publish (no build needed, `dist` is already built)

```
cd ~/Desktop/autophiles-site
./prep-images.sh
npx firebase-tools hosting:channel:deploy demo --expires 30d
```

## Edit and rebuild

```
npm install        # once
npm run dev        # live preview at localhost:4321
npm run build      # rebuilds dist, then run ./prep-images.sh again and deploy
```

## Where things live

* Pages: `src/pages` (products come from one template, `src/pages/products/[handle].astro`)
* Copy and data: `src/data/products.js`, `src/data/faq.js`, `src/data/media.js`
* Design tokens and components: `src/styles/site.css` (rules in `DESIGN.md`)
* Motion: `src/scripts/motion.js`. Interactions, cart and forms: `src/scripts/interactions.js`
* Auto deploy on push: `.github/workflows/deploy.yml` (needs the one time keyless setup first)

## Demo only

The cart lives in the browser. Forms show a thank you but send nothing yet (Klaviyo or Apps Script next). Videos are poster slots. Gated items (Booster #2, Display Box, Rarity & Odds) are built and kept off the menus.
