# AUTOPHILES design source of truth

Follows Section 04 of the Website Build Guide. Change this file before changing a rule.

* **Idea:** a parts counter and a service manual. Vintage roadside garage, retro film photography, honest ink on paperboard. Analog is King.
* **Color:** Shop Ivory #F2EBDD, Ink Black #1A1A1A, Service Red #B3261E (the one accent: primary Pre-order button, active states, stamps), Charcoal #2B2B2B, Drafting Gray #9A968C. Product pages borrow their packaging color (Starter orange, Squarebody blue, Supra red) for one bar. Light mode only.
* **Surfaces:** textured, never flat. Paper fiber on ivory and kraft, fixed grain overlay at about 5.5%, film grain on photos.
* **Type:** Oswald 700 uppercase for display and section titles, Oswald 600 for card titles, Work Sans 400 body (16px minimum, 65 characters max), IBM Plex Mono 500 uppercase for labels, part numbers and card IDs. Tabular figures on prices and counters.
* **Shape:** 2px corners on buttons and inputs, 2 to 4px on photos and cards. No shadows, no glass, no gradients on interface parts. Hairline rules instead of boxes.
* **Devices:** ruled part labels (QTY, PART NO., LOT), parts tags, inspection stamps, drafting grids, coordinated stripes (navy, blue, orange), pump roller meters.
* **Motion:** GSAP + ScrollTrigger + Lenis (lerp 0.12, mouse and trackpad only). One move per section: title mask rise, hero words in sequence, cards dealt, pump meter roll, stamp press, line drawing wipe, footer words rise, die roll. Transform and opacity only on scroll. Lighter on touch and under 900px. Reduced motion rests in the final state.
* **Photos:** every image is a named slot. `src/data/media.js` USE_STANDINS switches the Higgsfield stand ins off for real photos.

## Polish pass (Dec 5, 2026)
- One signature: the roller pump meter, used for prices only. The inspection stamp appears once per page at most (accuracy section, About).
- Red marks only the buy button, the nav selection, focus rings and the key headline words ("Prove it.", "Make it official."). Numbers, bullets, labels and gift lines are ink.
- Small mono labels are sentence case with near zero tracking. Display headings stay uppercase Oswald.
- No grid paper, tricolor stripe or packaging color bars in the site chrome. Packaging colors live on the packaging photos.
- Section heads stack: label, title, then the supporting line directly under it.
- Credit: audit method from unslop by Damir Sokolovsky (@heydamir), CC BY 4.0.

## Motion pass (Dec 5, 2026)
- Hero: two line headline rises, box art wipes up, pump meter drops and rolls, the Inspected stamp slams down and jolts the box. Box tilts toward the cursor on desktop. Art and copy drift apart on scroll.
- Marquee band under the stripe, leans with scroll speed on desktop, pauses on hover, stops for reduced motion.
- Every card climbs: pinned on desktop, scroll steps through Q1, Q2, Q3 on the list and the GNX card together.
- Mode cards stack as sticky cards on desktop; the card underneath settles back as the next lands. Dealt in on phones.
- Accuracy paragraph fills in word by word as you read. Photos open from a frame as they scroll in.
- Vehicle Trivia card flips once on its own to show its front, unless it was already tapped.
- Grid paper, tricolor stripe, hero stamp and red accents restored.

## New home sections (Dec 5, 2026)
- Analog is King zoom (after the marquee): pinned on scroll, a small card grows to fill the screen while the camera pushes from the workbench shot to the open box to the cards, then shrinks back. Pattern after the 21st.dev hero scrub. Uses stills now; a real frame sequence (a short Higgsfield video cut into frames) can drop into `src/scripts/scrubzoom.js` later.
- Win the car. Fill your Garage. (after Pick your pace): React island `src/components/react/CarDropMenu.tsx`, adapted from Car Drop Menu by Aakash Mehra. Toy cars in brand colors; three.js loads only when the section scrolls into view.
- Think your car deserves a card? (after Analog is King): React island `src/components/react/VehicleFile.tsx`, adapted from the Frosted Folder Lookbook (kedhar components) into a manila vehicle file of the Polaroid stand ins.
- New copy to approve: "Win the car. Fill your Garage." and its line, the zoom captions, the folder cover text. Rules wording is taken from the Playbook.

## Refine pass (Dec 6, 2026)
- Premium through restraint. All overrides live in `src/styles/refine.css` (loads last); home markup edits in `src/pages/index.astro`.
- Wider container (1360) and balanced layouts: full width section heads split into title left, lead right on desktop; home FAQ is title left (sticky), list right; registration card is two columns.
- Props cut back: no candy stripe awning (quiet ink band), no stencil bridges, no parts tag clip/string/barcode (clean spec table), no ticket stubs or kraft boxes (ruled list), no flip digit tiles on stats, no blueprint title blocks, no folder tabs (underline tabs), no coupon style promo box. One stamp per page.
- Quieter material: no embossed headline shadows, no section vignettes or seams, lighter object shadows, flat buttons.
- Home: removed the hero box stamp and the row of five identical card backs; Squarebody band is a clean blue two column; vehicle file sits on a dark section instead of a black box on kraft.

## Deck rework (Dec 6, 2026)
Reference: aceofdiamonds.framer.website/studio. Language: printed playing cards, 1.5px ink rules, hard offset shadows, numbered mono labels ("01 The deck"), full-bleed ivory / ink / red / blue bands, B&W photos that colour on hover.
- `src/styles/deck.css` loads last (after refine.css); `src/scripts/deck.js` runs after motion.js.
- `PlayCard.astro`: card face with corner index, or back="vt" / back="gt".
- Home sections: hand-of-cards hero with giant red A, word-lit statement with photo chips, deck + spec card, mode cards dealt into a fan, pinned "Shuffle the deck" stat cards (desktop), sticky stacked round steps, ghost word, Cut the deck CTA.
- Card strip marquee + "Analog IS King" wordmark on every page (Base.astro).
