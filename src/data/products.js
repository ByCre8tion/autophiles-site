// Product data from the Agency Handoff, Product Pages section. Prices [DECIDED]. Ship month [VERIFY].
export const SHIP = 'Est. ship spring 2027';
export const products = [
  {
    id: 'starter', handle: 'general-starter-deck', name: 'General Starter Deck', title: 'AUTOPHILES General Starter Deck', price: 29.99, accent: 'starter',
    badge: 'Pre-order', short: 'The full game in one fuel pump box. 200 cards, one die, three ways to play, and every era of car worth arguing about.',
    img: 'r-pk-starter', shots: [['r-pk-starter', 'The fuel pump box'], ['r-pk-starter-front', 'Front'], ['r-pk-starter-cards', 'With the cards'], ['r-box-open', 'Open box'], ['r-flatlay', 'The cards']],
    long: [
      'AUTOPHILES is the trivia game for people who can name a car by its taillights, and for everyone at the table who can’t yet.',
      'The General Starter Deck mixes two decks in one. General Trivia covers the whole car world: history, motorsport, shop talk and culture. Vehicle Trivia puts one exact car on the back of every card and asks you about it: platform, engine, nickname, the stuff that separates a Fox Body from a fox in the henhouse. The lineup runs from prewar to modern EVs, and from American muscle and trucks to Euro luxury and JDM legends.',
      'Every card climbs from an easy True/False to multiple choice to a direct answer only the real ones get. Play Track Day when you want stakes, Sunday Drive when the kids are in, and Garage Talk when you just want to argue.',
      'It comes in a box printed as a 1970s–90s analog fuel pump, grade plate reading SUPER LEADED 110 OCTANE.',
    ],
    bullets: ['202 poker size cards (2.5 × 3.5 in): 100 General Trivia, 100 Vehicle Trivia, a QR card and a decal card', '3 questions per card: True/False, multiple choice A–D, direct answer', '3 ways to play: Track Day (2–6 players), Sunday Drive (2–8), Garage Talk (any number)', 'Play time: about 6–20 min (Sunday Drive) to 25–70 min (Track Day)', 'Regions: American, Euro/UK, JDM/Asian', 'Ages: 14 and up'],
    inside: [['202', 'Cards'], ['1', 'Six-sided die'], ['1', 'Divider'], ['1', 'Folded quick rules sheet']],
    specs: [['Card size', '2.5 × 3.5 in'], ['Players', '2–8'], ['Play time', '6–70 min'], ['SKU', 'AP-G3-STR-GEN']],
    free: true, buy: true,
  },
  {
    id: 'expansion', handle: 'squarebody-syndicate-expansion', name: 'Squarebody Syndicate Expansion', title: 'Squarebody Syndicate Expansion', price: 14.99, accent: 'sb',
    badge: 'Free with Starter Deck', short: '52 new cards. One deep subject. Shuffle it in.',
    img: 'r-pk-expansion', shots: [['r-pk-expansion', 'Box'], ['r-pk-duo', 'With the Starter Deck'], ['r-pk-exp-card', 'A Vehicle Trivia card'], ['r-sb-box', 'Box, open']],
    long: ['Expansions go all in on one corner of car culture: 25 Vehicle Trivia cards and 25 General Trivia cards in a factory parts box. Built to shuffle into any Starter Deck.', 'Free with every Starter Deck pre-order, or add one on its own.'],
    bullets: ['25 Vehicle Trivia cards (Squarebody trucks)', '25 General Trivia cards', '1 QR card and 1 decal card', 'Paper banded, in a factory parts style box'],
    inside: [['52', 'Cards'], ['25', 'Vehicle Trivia'], ['25', 'General Trivia'], ['2', 'QR and decal cards']],
    specs: [['Cards', '52'], ['Box', 'Base 4.41 × 2.678 × 1.417 in'], ['SKU', 'AP-G3-EXP-SB01']],
    gm: true, buy: true,
  },
  {
    id: 'booster', handle: 'squarebody-syndicate-booster', name: 'Squarebody Syndicate Booster', title: 'Squarebody Syndicate Booster Pack', price: 4.99, accent: 'sb',
    badge: 'Pre-order', short: 'Ten cards built for the 1973–87 GM truck faithful.',
    img: 'r-pk-sbpack', shots: [['r-pk-sbpack', 'Booster pack'], ['r-pk-sbpack-front', 'Front'], ['r-pk-fan', 'Squarebody cards'], ['r-pk-card1974', 'A Squarebody card']],
    long: ['AUTOPHILES teamed up with Squarebody Syndicate to put the Rounded Line era on the table. This booster shuffles straight into your Starter Deck with four Squarebody trucks to win in Vehicle Trivia, four General Trivia cards, plus a QR card and a decal card.', 'Think you know the difference between a Scottsdale and a Silverado? Or what GMC called the bed Chevy called Fleetside? Prove it.'],
    bullets: ['4 Vehicle Trivia cards (1973–87 GM trucks)', '4 General Trivia cards', '1 QR card and 1 decal card', 'Sealed in a parts counter wrap'],
    inside: [['10', 'Cards'], ['4', 'Vehicle Trivia'], ['4', 'General Trivia'], ['2', 'QR and decal cards']],
    specs: [['Cards', '10'], ['Wrap', '3.625 × 2.625 × 0.375 in'], ['SKU', 'AP-G3-BST-SB01']],
    gm: true, buy: true,
  },
  {
    id: 'jeep', handle: 'jeep-expansion', name: 'Jeep Expansion', title: 'Jeep Expansion 1 (Willys/Jeep)', price: 14.99, accent: 'sb', gate: true,
    badge: 'Notify me', short: 'Fifty two cards for the Willys and Jeep faithful. Still in the shop.',
    img: 'r-pk-expansion', shots: [['r-pk-expansion', 'Expansion box, Squarebody shown. Jeep box art pending'], ['r-pk-duo', 'With the Starter Deck']],
    long: ['Expansions go all in on one corner of car culture. This one is Willys and Jeep: 25 Vehicle Trivia cards and 25 General Trivia cards in a factory parts box, built to shuffle into any Starter Deck.', 'The cards are being built and checked. Drop your email and you’ll be first to know when it’s ready.'],
    bullets: ['25 Vehicle Trivia cards (Willys and Jeep)', '25 General Trivia cards', '1 QR card and 1 decal card', 'Factory parts style box'], inside: [], specs: [['Cards', '52'], ['Status', 'Still in the shop']],
    buy: false,
  },
  {
    id: 'box', handle: 'squarebody-syndicate-booster-box', name: 'Booster Display Box (24)', title: 'Squarebody Syndicate Booster Display Box (24 packs)', price: 119.76, accent: 'sb', gate: true,
    badge: 'Notify me', short: 'Twenty four sealed packs. Open them on camera.',
    img: 'r-pk-display', shots: [['r-pk-display', 'Booster display box'], ['r-pk-fan', 'Squarebody cards']],
    long: ['The whole drop in one box: 24 sealed Squarebody Syndicate Booster packs, each with 10 cards. Goes live once production is confirmed.'],
    bullets: ['24 sealed Squarebody Syndicate Booster packs'], inside: [], specs: [['Status', 'Notify me']],
    gm: true, buy: false,
  },
];
export const byId = Object.fromEntries(products.map(p => [p.id, p]));
