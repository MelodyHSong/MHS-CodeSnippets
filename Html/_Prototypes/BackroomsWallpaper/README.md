# Backrooms Threshold // Idle Wallpaper

Open `BackroomsWP.html` in a browser (works from `file://`, fully offline).

A cat-girl explorer wanders randomly generated Backrooms levels. She has no map: she searches until she
finds the exit, and heads straight for it (or for any item) as soon as it is in line of sight.

## Structure
```
BackroomsWP.html       entry point (loads everything below)
css/style.css          styling
js/core.js             namespace, config, shared state, helpers
js/levelkit.js         BR.defineLevel(): data-driven wall / floor / ceiling textures
js/levels/levelN-*.js  one file per level (levels 0-39), plus special-outside.js (the Standard World look)
js/world.js            Standard World generator: meadow, hedges, trees, flowers, butterflies, her cottage
js/interior.js         cosy cottage interior canvas shown while she rests
js/maze.js             maze generation, vision, BFS over known cells, collision
js/hazards.js          hazard kinds, spawning, sprite pixels
js/collectibles.js     random item generator, model shapes, localStorage save
js/explorer.js         autonomous exploring / line-of-sight beeline
js/renderer.js         raycaster, sprites, dust motes, windowed minimap
js/audio.js            optional WebAudio ambience (off by default)
js/facecam.js          procedurally drawn cat-girl face cam
js/hud.js              clock, weather, readouts, score line, toasts
js/collection-ui.js    collection menu
js/input.js            touch / keyboard / drawer controls
js/main.js             level flow, hazards, no-clip, main loop
legacy/                the original single-file version
```

## Features
- **40 levels** (0-39), maps scaled up (`mapScale`, up to 51x51) and regenerated every visit.
- **Exploration**: she only knows what she has seen; unexplored frontiers are visited until the exit appears.
- **Hazards** (no entities): sinkholes, acid, live wire, steam, deep water, flames, thin ice, broken glass.
  Touching one may be a near miss, a no-clip, or a death (death = retry the level on a fresh map).
- **No-clip**: tiny ambient chance per second, or via hazards, landing in a random level or (rarely) the
  Outside "Standard World".
- **Standard World = home / safe zone**: a wide open meadow with flowers, butterflies, hedges, trees, benches,
  lamps and her cottage. No hazards, items, exit hunting or random no-clip. She strolls and sits (15-30 s),
  walks to her door and rests inside a cosy room. Reaching home counts as a cycle cleared (`cleared` +1,
  bonus score).
  - **Auto-Continue** (menu button or `A`, saved): On = after resting 30-60 s she heads to the threshold for
  more treasure; Off = she stays home resting. Tuning: `HOME_*` in `js/main.js` / `js/explorer.js`.
- **Death is not permanent**: she wakes up and retries the level on a fresh map.
- **History panel** (bottom-right): last 3 items found and last 3 things she said.
- **Thinking pause**: she stops briefly at real junctions or plan changes (`THINK_*` in `js/explorer.js`).
- **Collectables**: artifacts, curios and collectables with random names, rarities, values and models. Saved in
  `localStorage` and viewable in the Collection menu; the total feeds the global score.

## Tuning
All in `BR.CONFIG` (`js/core.js`): `mapScale`, `maxMap`, `walkSpeedMult`, `NOCLIP_PER_SEC`,
`NOCLIP_OUTSIDE_CHANCE`, `HAZARD_NOCLIP_CHANCE`, `LEVEL_TIMEOUT_SEC` (0 = search forever).
Hazard lethality is per kind in `js/hazards.js`.

## Adding a level
Add a `BR.defineLevel({...})` entry in a new `js/levels/levelNN-name.js` file (copy an existing one) and add its
`<script>` line to the HTML. Include `hazards: ["pit", ...]` to give it dangers.

## Controls
Drag / arrows look (auto resumes) · Space pause · N / P next / previous · 0-9 jump to level · C collection ·
X force no-clip · O jump Outside · A auto-continue · M minimap · H HUD mode · F fullscreen · MENU button for the rest.
