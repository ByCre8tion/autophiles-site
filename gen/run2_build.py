import json
S = (" Shot on 35mm film, Kodak Gold 200 pushed one stop, handheld, imperfect framing, soft halation on highlights, slight vignetting, faint chromatic aberration. "
     "Faded vintage print grading: lifted charcoal blacks, warm cream highlights, muted palette with a faint green and amber cast, deep oxidized red accents, medium fine film grain. "
     "Real wear everywhere: scratches, grease, dust, fingerprints, chipped paint. Natural skin with pores, unposed, documentary, faces turned away or cropped by the frame. "
     "No logos, no readable text, no smiling at camera, no CGI look, no stock poses, no studio perfect light.")
SJ = S.replace("Kodak Gold 200", "Fujifilm Superia 400 with a slightly green cast")
BOX = ("the AUTOPHILES General Starter Deck box from the dieline reference: a rectangular two piece lift off lid box about 8.25 by 2.75 by 2 inches, built like a Cards Against Humanity box. "
       "The lid's top face is only the light blue vintage fuel pump graphic from the center panel of the dieline, kept exact. The lid's four sides are the navy panels with the cream lettering and the 110 octane badge from the dieline. "
       "The navy base under the lid holds the cards. Matte scuffed paperboard, ink sitting in the paper, no gloss")
CARDS = ("regular poker size playing cards, 2.5 by 3.5 inches with rounded corners and a thin white border; card backs are the blue blueprint truck design from the card references, "
         "card fronts the white General Trivia design from the template reference. The thin red line around the references is a print cut guide and must not appear on any card")
MATCH = (" Match the first image's light direction, hard flash shadows, film grain, faded print color and halation so it looks photographed in the scene, with correct perspective and scale. "
         "Keep every person, surface, light and everything else in the first image unchanged.")
LID = "5648f8c1-9b14-409e-98a9-5d8aee1272d9"; EXP = "83b9f679-7217-420d-99eb-107976c2a293"; BOOST = "368ba5dd-49ef-47b3-b775-e2427274df52"
GT = "497b8af3-4a19-441b-b75d-f7bd407179a7"; VT1 = "a8afcb3c-f2e5-4907-8120-6b287af33d64"; VT2 = "f1eda82f-460a-4634-9463-8f476354addb"
REF = {"box": [LID, VT1, GT], "cards": [VT1, VT2, GT], "boxcards": [LID, VT1, GT], "exp": [EXP], "boost": [BOOST], "expbox": [LID, EXP], "all": [LID, EXP, BOOST]}
AR = {"4:5": "3:4", "16:9": "16:9", "1:1": "1:1"}

shots = []
def add(key, ar, soul, prod=None, place=None, japan=False):
    shots.append(dict(key=key, ar=ar, soul=soul + (SJ if japan else S), prod=prod, place=place))

# A heroes
add("H1-garage-table", "16:9", "Hyper realistic raw documentary flash photograph. Four friends in their thirties and sixties around a steel workbench in a home garage, seen from across the bench, faces half turned away. One holds a small playing card up and reads it, one points at him mid argument, one leans back laughing with a can, one has arms crossed with a smirk. Work shirts, faded trucker cap, greasy denim jacket. The center of the bench is a clear empty patch of scratched steel the size of a shoebox, a red shop rag beside it, a few plain dark blue backed playing cards, a die, a receipt with pencil scores. Behind them a 1979 square body pickup with hood up, drop light, pegboard of wrenches, tires, wall calendar. Harsh on camera flash, tungsten drop light behind, open bay door showing deep blue night at far right. Dust in the flash beam, oil stains, faint smoke haze. People fill the right two thirds, the left third is a dark flat wall left empty.",
    "boxcards", "Place " + BOX + " standing open on the empty patch at the center of the bench, lid lifted off and resting beside the base, with " + CARDS + " spilling from the base; replace the plain blue cards already on the bench with these cards.")
add("H2-track-tailgate", "16:9", "Hyper realistic candid photograph at a small dirt oval race track, golden hour. A father and teenage son sit on the dropped tailgate of a dusty 1990s pickup, seen from the side and slightly behind, faces in profile or hidden. The son holds a playing card, the father has a hand over his eyes thinking, boots dangling. Between them on the tailgate an empty clear space the size of a shoebox, a few plain blue backed cards, a cooler, a race fuel jug. Behind: trailers, a sprint car under a canopy, a half full grandstand, dust hanging in the air. Low sun from behind the truck, strong rim light, long shadows, lens flare at a top corner. Subjects in the right half, hazy sky on the left kept open.",
    "boxcards", "Place " + BOX + " standing on the empty space on the tailgate between them with the lid off beside it and " + CARDS + " fanned on the tailgate, replacing the plain blue cards.")
add("H3-dealership-bay", "16:9", "Hyper realistic photograph like a scanned print from a 1986 dealership newsletter. Three mechanics in matching gray coveralls on a lunch break, on milk crates and a rolling stool in a service bay, faces turned away or cut off. One holds a playing card at arm's length, one is mid shout with a sandwich, one wipes his hands on a rag looking down at cards. Between them a rolling tool cart whose lid is empty except a few plain blue cards, a die and a cold coffee. A Buick on the lift behind, fluorescent tubes, a blurred calendar, a parts counter window glowing. Flat fluorescent light mixed with hard on camera flash, greenish shadows. Tire marks on the painted floor. Wide 28mm, subjects low in the right half, plain cinder block wall upper left.",
    "boxcards", "Place " + BOX + " open on the tool cart lid among the men, lid beside the base, with " + CARDS + " dealt on the cart, replacing the plain blue cards.")
add("H4-kitchen-sunday", "16:9", "Hyper realistic family snapshot found in a drawer. A grandmother, a dad and two kids around a 1970s kitchen table with a vinyl cloth, seen from the doorway. Grandma holds a playing card and squints through reading glasses, a kid stands on a chair pointing, dad has his head in his hands laughing. The center of the table is clear except a few plain blue backed cards and a die, a pie dish, mismatched mugs, a wall phone with a long cord, a dark window reflecting the room. A single warm pendant lamp plus on camera flash, the rest of the kitchen in shadow. Crumbs on the cloth, steam from a mug, a fridge of magnets. Table and family in the lower right two thirds, the upper left is plain wall.",
    "boxcards", "Place " + BOX + " standing open at the center of the table like a centerpiece with " + CARDS + " spread on the cloth, replacing the plain blue cards.")

# B product (scenes shot empty, product dropped in pass 2)
P = [
 ("P1-concrete-floor", "4:5", "Empty stained concrete shop floor shot from floor level at 50mm, a painted cinder block wall with a faded parking stripe behind, a rolling toolbox out of focus, hard on camera flash throwing a crisp shadow, a drop of oil on the floor. Nothing in the center of the frame.",
  "box", "Place " + BOX + " standing upright on its short end on the concrete at the center, filling about 70 percent of the frame height, lid top face toward camera."),
 ("P2-workbench-wrenches", "4:5", "Old wooden workbench from above left with an open roll of combination wrenches, a shop rag and a coffee can of bolts, a clear empty area in the middle of the bench, warm drop light from the upper left plus flash fill.",
  "boxcards", "Place " + BOX + " on the clear area of the bench with the lid lifted off beside it, the base showing " + CARDS + " inside, three cards leaning against the box."),
 ("P3-sedan-trunk", "4:5", "The open trunk of a 1964 American sedan from above with flash, worn trunk carpet, a jack, a spare tire, a tire iron, a folded road map, chrome trunk lip catching the light, an evening parking lot behind. A clear patch of carpet in the middle.",
  "box", "Place " + BOX + " lying flat on the clear patch of trunk carpet, lid top graphic facing up."),
 ("P4-under-hood", "4:5", "A muscle car fender with the hood up, air cleaner and valve covers in soft focus behind, a grease stained fender cover draped on the fender with a clear flat spot, hard flash and deep shadows into the engine bay.",
  "box", "Place " + BOX + " resting on the fender cover, lid top graphic toward camera, slightly angled."),
 ("P5-parts-counter", "4:5", "A scratched laminate parts counter beside an old cash register, a spool of receipt paper, a rotary phone and a rack of air fresheners, fluorescent light from above and flash from the front, a clear spot on the counter at center.",
  "box", "Place " + BOX + " standing on the counter at the clear spot with a blank paper price tag on a string hanging off it."),
 ("P6-tire-stack", "4:5", "A stack of four worn tires in a tire shop, tread detail sharp, flat top of the stack empty, a balancing machine blurred behind, rubber dust on the floor, side light from a roll up door with flash fill.",
  "box", "Place " + BOX + " sitting on top of the tire stack."),
 ("P7-glovebox", "4:5", "Extreme close up of the open glovebox of a 1980s truck shot from the passenger seat with flash, a tire gauge, registration papers and a cassette tape inside, cracked dashboard vinyl, an empty gap in the glovebox.",
  "box", "Place " + BOX + " wedged into the glovebox gap among the papers."),
 ("P8-lineup", "16:9", "A long empty stretch of concrete floor against a corrugated metal wall like an old gas station island, a hose reel on the wall, golden hour side light raking across, long shadows, nothing on the floor.",
  "box", "Place three copies of " + BOX + " standing upright on their short ends side by side like pumps at a station island, one slightly rotated, with long raking shadows."),
 ("P9-cards-on-rag", "4:5", "A red shop rag spread on a steel bench shot from directly above with flash, a six sided die resting on the rag, a few plain blue backed playing cards fanned in an arc, every fiber sharp.",
  "cards", "Replace the plain blue cards with about twenty " + CARDS + " fanned in an arc, backs showing, one card flipped face up."),
 ("P10-card-in-hand", "4:5", "A mechanic's hand with grease in the knuckle creases and a scratched wedding band holding one plain blue backed playing card toward the camera at arm's length, 28mm so the hand feels close, flash on the hand, the shop blurred behind.",
  "cards", "Replace the plain card in the hand with one of the " + CARDS + ", the blue blueprint truck back facing camera, no red cut line."),
 ("P11-steel-tray", "1:1", "A dented steel parts tray from above with loose spark plugs and a socket, a parts store receipt with pencil marks tucked under it, an empty slot in the tray, flash from above.",
  "cards", "Place a deck of " + CARDS + " standing in the empty slot of the tray."),
 ("P12-worn-deck-macro", "4:5", "Macro close up of the corner of a stack of plain blue backed playing cards, edges softened and grayed from play, one card with a coffee ring, paper fiber visible, a thumb entering frame, raking flash from the side.",
  "cards", "Make the stack a worn deck of " + CARDS + ", the top card showing the blueprint truck back, edges still softened."),
 ("P13-card-on-dash", "4:5", "One plain blue backed playing card lying on the cracked dashboard of a 1979 square body pickup, windshield and a dusty road blown out by sun, a pine tree air freshener hanging in frame.",
  "cards", "Replace the plain card with one of the " + CARDS + " lying face down showing the blueprint truck back."),
 ("P14-diner-counter", "1:1", "A chrome edged diner counter beside a ketchup bottle and a half empty coffee, neon from the window reflecting in the counter, flash fill, a few plain blue backed cards and a die on the counter.",
  "cards", "Replace the plain cards with a small stack of " + CARDS + ", one face up."),
 ("P15-booster-pegboard", "4:5", "A pegboard wall of real auto parts packs on hooks: wiper blades, fuses, a fan belt, one hook empty in the middle, fluorescent light plus flash, dust on the pegboard.",
  "boost", "Hang the AUTOPHILES Supra MK4 booster pack from the reference, artwork identical, on the empty hook among the parts packs."),
 ("P16-expansion-stockroom", "4:5", "A dusty stockroom shelf of plain cardboard parts boxes, a handwritten shelf label, one box open showing a gasket, a gap on the shelf, flash.",
  "exp", "Place the AUTOPHILES Squarebody Syndicate expansion box from the reference, artwork identical, in the gap on the shelf among the parts boxes."),
 ("P17-flat-lay", "1:1", "Top down flat lay on stained concrete, nothing on it but a folded cream paper sheet, a six sided die and a few plain blue backed cards arranged loosely, flash from above with hard shadows.",
  "boxcards", "Add " + BOX + " opened: lid beside the base, the base holding two decks of " + CARDS + " divided by a cream divider card, a few cards loose, the folded paper beside it. Replace the plain cards."),
 ("P18-stool-bulb", "4:5", "A wooden shop stool alone in a dark garage under a bare hanging bulb as the only light, deep shadow all around, moths near the bulb, seat empty.",
  "box", "Place " + BOX + " standing on its short end on the stool seat, lit by the bulb from above."),
 ("P19-truck-bed-meet", "16:9", "A pickup bed at a dusk car meet with a cooler and a folding chair, the meet behind: lowered trucks, a crowd in silhouette, string lights, dusk sky, flash on the bed, empty space on the bed floor.",
  "box", "Place " + BOX + " standing upright in the truck bed beside the cooler."),
 ("P20-rainy-windshield", "4:5", "A parked car's dashboard shot from outside through a rain streaked windshield at night, wipers mid sweep, a gas station canopy light behind, flash reflecting in the drops, the dashboard empty.",
  "box", "Place " + BOX + " on the dashboard seen through the wet glass."),
]
for k, ar, s, p, pl in P: add(k, ar, "Hyper realistic product photograph that looks like a real candid photo. " + s, p, pl)

# C lifestyle
L = [
 ("L1-lake-tailgate", "16:9", "Five friends in their twenties on and around a dropped tailgate at a lake pull off at sunset, one standing on the bumper holding a card up, the rest shouting answers, bodies turned away. An empty spot on the tailgate, beer cans, a speaker.", "boxcards", "Place " + BOX + " open on the tailgate with " + CARDS + " beside it."),
 ("L2-dad-under-car", "4:5", "A dad on a creeper half under a lifted car, only his legs and one grease stained arm visible, reaching out to take a plain card from a small kid crouching by the wheel. An empty patch of floor beside them.", "boxcards", "Place " + BOX + " open on the floor beside the kid and make the card " + CARDS + "."),
 ("L3-swap-meet", "4:5", "An older man in a mesh cap and a boy at a folding table at an outdoor swap meet, hubcaps and carburetors for sale around them, the center of the table clear, the boy reading a plain card to the grandpa who scratches his chin, harsh midday sun with flash fill.", "boxcards", "Place " + BOX + " open on the table and make the cards " + CARDS + "."),
 ("L4-pit-crew", "16:9", "Four pit crew members in dirty matching team shirts sitting on tire stacks in a pit stall, a race car on jack stands behind, a toolbox lid between them clear except plain blue cards, one laughing head thrown back, one holding a card like a referee.", "boxcards", "Place " + BOX + " open on the toolbox lid and replace the plain cards with " + CARDS + "."),
 ("L5-gas-station-couple", "4:5", "A couple in the front seats of an old station wagon at a gas station at dusk shot through the open driver window with flash, she reads a plain card from the passenger seat, he leans on the wheel thinking, the dashboard top clear, pump island lights behind.", "boxcards", "Place " + BOX + " on the dashboard and make the card " + CARDS + "."),
 ("L6-driveway-teens", "16:9", "Three teenagers on the hood and curb beside a project car in a suburban driveway at night, hood up, a phone flashlight propped up, plain blue cards dealt on the hood with a clear spot, orange street lamp cast.", "boxcards", "Place " + BOX + " open on the hood and replace the plain cards with " + CARDS + "."),
 ("L7-shop-lunch", "4:5", "Two mechanics on a bench outside a shop bay door with lunch boxes, one holding a plain card, the other mid bite looking skeptical, a tow truck behind, hard noon sun, space on the bench between them.", "boxcards", "Place " + BOX + " on the bench between them and make the card " + CARDS + "."),
 ("L8-living-room-floor", "16:9", "A family sprawled on a 1990s living room carpet, a kid on his stomach chin in hands, dad propped on an elbow, a TV off behind, lamp light and flash fill, a clear patch of carpet in the middle with a few plain blue cards.", "boxcards", "Place " + BOX + " open on the carpet in the middle and replace the plain cards with " + CARDS + "."),
 ("L9-diner-booth", "16:9", "Six people crammed in a diner booth and pulled up chairs, jackets with blank patches, plain blue cards across the table between plates, one standing to argue, a waitress passing blurred, a clear spot at the table center.", "boxcards", "Place " + BOX + " open at the center of the table and replace the plain cards with " + CARDS + "."),
 ("L10-campfire-trucks", "16:9", "A group around a campfire with two trucks nose in behind them, headlights on low, someone holding a plain card up to a headlight to read it, sparks in the air, a cooler lid empty near the fire.", "boxcards", "Place " + BOX + " on the cooler lid and make the card " + CARDS + "."),
 ("L11-trucker-dawn", "4:5", "A trucker at a rest stop picnic table at dawn, rig behind, coffee thermos, reading a plain card alone with a grin, cab door open, the table top clear beside him.", "boxcards", "Place " + BOX + " open on the table and make the card " + CARDS + "."),
 ("L12-womens-garage-night", "16:9", "Four women in their thirties and forties in a home garage with a vintage Mustang, one in coveralls on a stool, one leaning on the fender, plain blue cards on a rolling cart with a clear spot, mid argument with hands gesturing, drop light and flash.", "boxcards", "Place " + BOX + " open on the cart and replace the plain cards with " + CARDS + "."),
]
for k, ar, s, p, pl in L: add(k, ar, "Hyper realistic candid photograph, 35mm film. " + s, p, pl)

# D textures
T = [
 ("T1-pegboard", "16:9", "A garage pegboard wall hung with wrenches, hooks and a drop light, the center third left empty, flash lit, dust in the holes."),
 ("T2-concrete-top-down", "1:1", "Top down plate of oil stained shop concrete with a drain, a few bolts, a shop rag corner."),
 ("T3-paperboard-macro", "1:1", "Macro of thick uncoated cream paperboard with one printed black rule and one red ink mark, fiber visible, a fingerprint smudge."),
 ("T4-pump-rollers", "4:5", "Extreme close up of a 1970s gas pump mechanical price wheel mid roll, numbers blurred by motion, chipped enamel, flash reflections."),
 ("T5-inspected-stamp", "1:1", "A red rubber stamp impression of the word INSPECTED on a yellowed carbon copy work order, pen marks, a coffee ring, uneven ink."),
 ("T6-spark-plug", "1:1", "A used spark plug with carbon on the electrode lying on a red rag, macro, flash."),
 ("T7-blueprint-wheel", "16:9", "A white line technical drawing of a steel wheel and tire on faded blueprint paper pinned to a corkboard, creases, a thumbtack, flash glare on a corner."),
]
for k, ar, s in T: add(k, ar, "Hyper realistic photograph. " + s)

# E vehicles
V = [("V1-model-t", "1908 Ford Model T, brass era black, wooden spoke wheels, on a dust road"), ("V2-bel-air", "1957 Bel Air, two tone turquoise and ivory, chrome dulled with age"),
     ("V3-charger", "1969 Charger, matte faded orange with one primer fender"), ("V4-squarebody", "1979 square body pickup, two tone brown and tan, lifted an inch, mud on the rockers"),
     ("V5-gnx", "1987 Buick GNX, all black, period correct wheels, a thin layer of dust"), ("V6-supra", "1994 Supra, dark red, slight rake, under a sodium street lamp at night"),
     ("V7-cybertruck", "2024 Cybertruck, unpainted steel, parked at the same old shop")]
for k, s in V: add(k, "16:9", f"Hyper realistic photograph of a {s}, alone, three quarter front view, parked on cracked asphalt at golden hour in front of a corrugated metal shop, long shadow, dust, no people, no readable badges.")

# F Japan
J = [
 ("J1-daikoku-night", "16:9", "A multi level parking area at night packed with tuned Japanese cars, hazard lights blinking, a group of guys in puffer jackets squatting between two cars around a clear patch of wet asphalt with a few plain blue cards, flash hard, sodium and LED mixed light, wet reflections.", "boxcards", "Place " + BOX + " open on the asphalt between them and replace the plain cards with " + CARDS + "."),
 ("J2-tokyo-garage", "4:5", "A narrow two car garage in a residential Tokyo backstreet, a kei truck and a 90s coupe nose to nose, a father and son on stools at a wheeled tool cabinet whose top is clear, a vending machine glowing outside the door.", "boxcards", "Place " + BOX + " open on the tool cabinet with " + CARDS + " beside it."),
 ("J3-izakaya-counter", "16:9", "Four friends at a wooden izakaya counter after a mountain drive, car keys on the counter among skewers and beer glasses, lanterns, steam, one reading a plain card to the chef who leans in, a clear spot on the counter.", "boxcards", "Place " + BOX + " on the clear spot of the counter and make the card " + CARDS + "."),
 ("J4-touge-dawn", "16:9", "A mountain pass turnout at first light, fog in the valley, three cars parked, a group sitting on the guardrail with canned coffee and plain cards, one car roof clear and empty.", "boxcards", "Place " + BOX + " on the car roof and make the cards " + CARDS + "."),
 ("J5-tatami-table", "4:5", "A low wooden table on tatami, a cast iron teapot and two cups, paper screen light from the side, a model car on a shelf behind, the center of the table clear.", "box", "Place " + BOX + " on the clear center of the table."),
 ("J6-osaka-shop", "4:5", "The counter of a small Osaka tuning shop, a wall of wheels behind, a cat asleep on a tire, fluorescent light and flash, the counter top clear.", "box", "Place " + BOX + " standing on the counter."),
]
for k, ar, s, p, pl in J: add(k, ar, "Hyper realistic candid photograph in Japan. " + s, p, pl, japan=True)

# G extras
X = [
 ("X1-porch-unboxing", "4:5", "An open brown shipping carton on a front porch, packing paper spilling out, a dog's nose entering frame, morning light, the inside of the carton visible and empty.", "box", "Place " + BOX + " half out of the carton among the packing paper."),
 ("X2-correction-desk", "16:9", "A cluttered editor's desk with a magnifier, stacked car reference books, a printed card proof with red pen marks, a red INSPECTED stamp impression, lamp light.", None, None),
 ("X3-counter-display", "4:5", "A parts store counter beside a register with a small empty cardboard countertop display tray, a hand reaching toward it, fluorescent light.", "box", "Fill the display tray with four copies of " + BOX + " standing on end, the hand reaching for one."),
 ("X4-die-macro", "1:1", "A cream six sided die mid tumble on a steel bench, motion blur, flash freezing the leading edge.", None, None),
 ("X5-squarebody-collab", "16:9", "The tailgate of a square body pickup at dusk with a truck club gathered behind in silhouette, the tailgate clear.", "expbox", "Place " + BOX + " and the AUTOPHILES Squarebody Syndicate expansion box from the reference, artwork identical, side by side on the tailgate."),
 ("X6-404-shelf", "16:9", "An empty parts shelf with one handwritten paper tag turned away so it is unreadable, dust, flash.", None, None),
 ("X7-mailbox", "16:9", "A rural mailbox at the end of a dirt road in morning light, door open, empty inside.", "box", "Place " + BOX + " poking out of the open mailbox."),
 ("X8-camcorder", "16:9", "A 1990s camcorder on a tripod in a garage pointed at a table game in progress, the small flip screen glowing with the scene of friends around a table.", None, None),
]
for k, ar, s, p, pl in X: add(k, ar, "Hyper realistic photograph. " + s, p, pl)

# Build soul requests: 2 variants each. index = shot*10 + variant
soul = []
for i, sh in enumerate(shots):
    for v in (0, 1):
        soul.append({"index": i * 10 + v, "params": {"model": "soul_2", "aspect_ratio": AR[sh["ar"]], "quality": "2k", "prompt": sh["soul"]}})
out = {"shots": shots, "REF": REF, "MATCH": MATCH}
for c in range(0, len(soul), 12): out[f"soul_{c // 12}"] = soul[c:c + 12]
out["n_soul_chunks"] = (len(soul) + 11) // 12
json.dump(out, open("/home/claude/gen/run2.json", "w"))
print(len(shots), "shots", len(soul), "soul jobs", out["n_soul_chunks"], "chunks", sum(1 for s in shots if s["prod"]) * 2, "pass2 jobs")
print(len(json.dumps(out)))
