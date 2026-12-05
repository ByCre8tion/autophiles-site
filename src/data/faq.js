// FAQ copy from the Agency Handoff, Page Copy section. Groups match the guide's filter chips.
export const faq = [
  { g: 'preorders', q: 'When will my order ship?', a: 'Pre-orders are estimated to ship in spring 2027 [replace with month once confirmed]. We’ll email you production updates. If the date changes, we’ll tell you right away and you can cancel for a full refund.' },
  { g: 'preorders', q: 'When am I charged?', a: 'In full, at checkout.' },
  { g: 'preorders', q: 'Can I cancel?', a: 'Yes. Any time before your order ships, for a full refund. Email info@autophilesgame.com.' },
  { g: 'preorders', q: 'Where do you ship?', a: 'US addresses only for now.' },
  { g: 'preorders', q: 'What does shipping cost?', a: '[Shipping rule pending. Recommended: flat $5.99, free on orders over $50.]' },
  { g: 'preorders', q: 'How do I get the free Squarebody Syndicate Expansion?', a: 'Add a Starter Deck to your cart. The expansion is added free, one per Starter Deck, while the offer lasts. [End date pending]' },
  { g: 'game', q: 'How many people can play?', a: 'Track Day: 2–6. Sunday Drive: 2–8. Garage Talk: as many as fit in the garage.' },
  { g: 'game', q: 'How long does a game take?', a: 'Sunday Drive runs about 6–20 minutes. Track Day runs about 25–70 minutes, depending on player count.' },
  { g: 'game', q: 'What ages is it for?', a: '[Age grade pending counsel decision]. Sunday Drive is built for mixed tables of casual fans and enthusiasts.' },
  { g: 'game', q: 'Do I need to be a car expert?', a: 'No. Q1 is True/False, so anyone has a shot. Experts just win more.' },
  { g: 'game', q: 'What’s the difference between GT and VT?', a: 'General Trivia asks about the car world. Vehicle Trivia asks about the exact car pictured on the back.' },
  { g: 'game', q: 'Do boosters and expansions work alone?', a: 'They’re built to shuffle into a Starter Deck. Any stack of cards works for Garage Talk.' },
  { g: 'game', q: 'I think a card is wrong.', a: 'Tell us on the Card Correction page. Accuracy is our whole thing, so we take it seriously.' },
  { g: 'else', q: 'Are you affiliated with any car brand?', a: 'No. Vehicle names are used only to identify the vehicles. All trademarks belong to their owners, and AUTOPHILES isn’t affiliated with or endorsed by any manufacturer.' },
  { g: 'else', q: 'Do you sell to shops?', a: 'Yes, soon. See Shops & Garages.' },
  { g: 'else', q: 'Can I send it as a gift?', a: 'Yes. Add a gift note at checkout.' },
];
export const homeFaq = [0, 1, 2, 9, 5].map(i => faq[i]);
