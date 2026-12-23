# Fungo journal widget — handoff (Dec 19 2026)

All 25 3D levels are live (Dec 19): one day per level, 3 to 5 cards each, in cards.json order. Skipped: hidden retro sublevels, the cut Clay Beach, and the 2D classic levels (The Canopy, The Climb, etc.). Everything needed to keep going is in `pipeline/`, full-res, nothing shrunk.

## What it is
iPhone widget "Fungo Journal" (Claude widget artifact, slug `5acb3af5-f2d5-4691-9ac9-c2f6b25649e3`, last version `1797628057-bdda`, url https://claude.ai/artifact/CDGsRPdK4q9dA4kTHdQFPQ). It reads `cards.json` from this repo (`https://raw.githubusercontent.com/euchalik/fungo-snaps/main/`) and shows two-sided polaroid cards: photo + caption on the front, a short note on the back. One level a day; next card every 30 min from today's day group; re-reads the list every 3 h (so new days appear with no republish). Small/large: tap flips. Medium: front and back side by side.
- `cards.json`: `{"days":[{"cards":[{"f":"cards/snow_f.jpg","b":"cards/snow_b.jpg"}, ...]}, ...]}` — add one day per level.
- Live now: `cards/snow_*`, `cards/man_*`, `cards/lights_*`.

## Eric's rules (all stated by him)
- Fungo is an unearthly traveler finding things and exploring them. "It's not about levels, it's about content."
- NO level names, NO "Day" labels, NO over-labeling. No "…" / "!!" punctuation. Captions vary in form ("Snow!", "Fungo and the sea", "Fungo found apples", "Is that the Earth...?").
- Polaroid look: real polaroid edges, slight tilt, vignette on the photo, Fungo font (Tanglewood, `pipeline/card/tanglewood.ttf`) drawn into the image.
- Each level's own body colors and eye rings (never force classic red).
- Poses must vary. QUALITY CHECK EVERY POSE: no distortion, no arm through the head, no squashed body. He has rejected distorted/horn-like arms several times.
- Check grammar of every note. Send previews at phone portrait size. Be terse. Don't claim done what isn't checked.

## Week 1 content plan (approved: "Sound good", then Carousel/Practice/Savanna swapped out; there is NO Savanna level)
caption / what the photo shows / note on the back
**1 Snowfall (LIVE)** — Snow! / arms open, snow falling / Tiny cold flakes kept falling from the sky. Fungo tried to catch every one. He caught four. — A very tall friend / waving up at the snowman / The snowman didn't wave back. Fungo waved again, just in case. — Little glowing fruit? / pointing at the fence lights / They hang on a string and glow like fruit. Fungo almost tried to eat one.
**2 Beach (rendered, awaiting Eric's OK: `pipeline/card/beach_cards_awaiting_ok.jpg`; sea is small and mid-blink, party has no crabs in frame, sunglasses shot failed)** — Fungo and the sea / at the water's edge, pointing at a jumping dolphin / The water goes all the way out and never stops. Something jumped out of it and went right back in. — Sideways friend / leaning in to a crab / The crab only walks sideways. Fungo tried it and fell over. — Who lives here? / small in front of the sandcastle, waving at the door / Someone built a whole house out of sand. Nobody answered the door. — Very big sunglasses / reaching up to the giant sunglasses / Too big to wear. Just right for hiding under. — Crab dance party / arms out on the dance floor with crabs / The crabs had the moves. Fungo had the enthusiasm.
**3 Leaf Pile** — Crunch / jumping into the pile, leaves flying / Every leaf made a sound. He made sure to step on all of them. — Someone's watching / peeking at the squirrel / The squirrel held an acorn and did not share it. — A tunnel! / peeking into a tunnel in the pile / It was dark inside and smelled like fall. He went in anyway.
**4 Supermarket** — Fungo found apples / reaching toward the apple pile / A whole mountain of red. One apple had a worm in it. They stared at each other for a long time. — Cold aisle / by the open freezer, frost / His breath turned into tiny clouds. He made a lot of them. — The moving floor / on the checkout belt / The floor moved on its own. He rode it to the end, twice.
**5 Orbit** — Is that the Earth...? / pointing down at the Earth / It was under his feet the whole time. From up here it looks very blue and very quiet. — Tiny island / alone on a small floating island / Just enough room for one Fungo. — Big jump / midair between islands / He didn't look down. Well, maybe a little.
**6 Bath Time** — Rubber duck! / on the duck's back, arms open / The duck was soft, squeaky and very yellow. It didn't seem to mind the company. — Captain Bear / waving at the bear in the paddle boat / The bear had his own boat and a striped shirt. Fungo waved. The bear kept smiling. — Bubbles / reaching up at a soap bubble / Every bubble he touched popped. He kept trying anyway. — The waterfall / pointing at the faucet pouring / He pulled a handle and a waterfall came out of the wall. It stopped on its own, so he did it again. — Letters on the wall / peeking at the foam letters / Giant letters stuck on the wall. Some of them sank when he stepped on them.
**7 Stork Marsh** — A very long neck / looking up at a stork / The stork was mostly legs and neck. It looked at Fungo like he might be a snack. — Taking a ride / riding the stork's back / He climbed on and the stork walked off with him. He did not know where they were going. — Into the reeds / peeking through tall reeds / The reeds were taller than everything. Something splashed nearby.
Later weeks: everything Fungo can find (snail, squirrel, leaves, sandcastle, crab, snow, tree, Pie Guy, flowers, floating and walking zat, NPCs, the TV, the monsters). Take level names from the game's `LEVELS`, never from old notes.

## Pipeline (`pipeline/`)
- **Game build to shoot from:** `pipeline/poses/index_with_zfPose_hook.html` = the game copy with the local-only pose hook (`window.__zfPose={n, t, full, hold}`; code also in `poses/zfPose_hook.js`). The published game (repo euchalik/super-fungo) does NOT have the hook or the Find clips. Use with `poses/fungo_zb_selfie.json` as the model file `fungo_zb.json` (and regenerate `fungo_zb.gz.wasm` = `gzip -9 -n -c fungo_zb.json`, or the game loads old clips). Needs the rest of the game's files from euchalik/super-fungo next to it.
- **Poses (Blender, bpy):** `poses/selfie.py` adds Selfie* and Find* clips. Find poses are upper body only (no `full`): FindCatch (arms open wide, palms up — approved on the snow card), FindWave, FindReach, FindPoint, FindPeek. FindCheer clips the head: don't use. QC: `poses/clip.py` (arm verts inside head/body hull; head must be 0) and `poses/qc.py` (Workbench, 3 angles).
- **Shooting:** `shoot/find.js` with a spec (`shoot/specs/spec_*.json`: level, finds [{id, x tile or "js:expr", fx, pose, look, face, cam{cx,dist,ch,lx,lh,fov}, vars:[cams], settle, wait}]). Run: `SPEC=spec.json test/run_srv2.sh <game dir> env NODE_PATH=$(npm root -g) node find.js` (localhost:8798, swiftshader, about 4 min per level load). Raw shots land in `shoot/finds/` (all raw shots so far are there). Notes: teleport leaves him squashed, the script holds `Z.landT=99`; camera at about his eye height (ch ~1.1); avoid the pond (he sinks) and slopes. `shoot/scout.js` scouts frames.
- **Cards:** `card/pola.py <list.json>` makes `<id>_f.jpg` / `<id>_b.jpg` (900x900) from `[{id, src, cap, note, ang, z, cx, cy}]`. Examples: `card/a.json`, `card/beachday.json`.
- **Publish a day:** copy the card jpgs to `cards/`, add a day to `cards.json`, push. The widget picks it up within 3 h. The widget code itself (`pipeline/widget/`) only needs republishing if its behavior changes (iphone-widget-builder skill; checker `check.mjs`).

## Next steps
1. Get Eric's OK on Beach (fix sea: bigger, eyes open; party: crabs in frame; reshoot sunglasses), then add Day 2.
2. Shoot and card days 3–7 in order, pose QC each, send phone-size previews, add each approved day.
3. The snowman wave/point shots were hunched; recheck any Snowfall reshoot.

## Generative journal (Dec 23)
- A scheduled task ("Fungo journal entry", every 3 hours at :19, Pacific) shoots one live entry per run in the level of the day, following gen/RUN.md.
- gen/plan.py picks the level (rotation by date, override with LEVEL), shoots candidates with the safe clips, writes sheet.jpg and plan.json. gen/card.py renders the polaroid and appends to journal.json (last 200 entries; fields id, day, level, t, f, b, cap, note).
- The widget reads journal.json first (newest first), then the old cards.json deck. Arrows go back and forward, the double arrow jumps to newest, tap flips.
