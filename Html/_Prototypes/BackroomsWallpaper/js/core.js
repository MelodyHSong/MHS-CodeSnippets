/* ☆ Core: shared namespace, config, state & texture helpers ☆ */
(() => {
  "use strict";

  const BR = (window.BR = {});

  // ☆ Optional Weather Config (keep enabled: false for 100% offline use) ☆
  BR.CONFIG = {
    weather: {
      enabled: false,
      latitude: 0.0,
      longitude: 0.0,
      units: "fahrenheit", // "fahrenheit" or "celsius"
      refreshMinutes: 20
    },
    // ☆ Render settings (tune RW/RH lower on older Pi boards) ☆
    RW: 360,
    RH: 202,
    TEX_SIZE: 64,
    FOV: 0.66,
    TARGET_FPS: 30,
    // ☆ 0 = the subject searches for the exit for as long as it takes ☆
    LEVEL_TIMEOUT_SEC: 0,
    // ☆ Maps: base level size × mapScale (kept odd, capped at maxMap) ☆
    mapScale: 2.4,
    maxMap: 51,
    walkSpeedMult: 1.5,
    // ☆ Chances ☆
    NOCLIP_PER_SEC: 0.0007,        // ambient chance per second of a random no-clip
    NOCLIP_OUTSIDE_CHANCE: 0.2,    // when no-clipping, odds of landing in the Standard World
    HAZARD_NOCLIP_CHANCE: 0.3,     // after a fatal hazard: no-clip instead of dying
    SAVE_KEY: "backrooms-wp-save-v1",
    MAX_SAVED_ITEMS: 600
  };

  // Cycle levels (sorted by id) and special levels (reachable only by no-clip)
  BR.levels = [];
  BR.special = {};
  BR.registerLevel = (def) => {
    if (def.special) BR.special[def.special] = def;
    else BR.levels.push(def);
  };

  BR.rnd = (a, b) => a + Math.random() * (b - a);
  BR.rndInt = (a, b) => Math.floor(BR.rnd(a, b + 1));
  BR.pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
  BR.weightedPick = (entries) => {
    let total = 0;
    for (const e of entries) total += e.w;
    let r = Math.random() * total;
    for (const e of entries) { r -= e.w; if (r <= 0) return e; }
    return entries[entries.length - 1];
  };

  // ☆ Mutable runtime state shared across modules ☆
  BR.state = {
    levelIndex: 0,
    cycle: 1,
    level: null,
    textures: null,
    fogPacked: 0,

    grid: [],
    explored: [],
    mapW: 13,
    mapH: 13,
    exitX: 11,
    exitY: 11,
    route: [],
    routeIdx: 0,

    player: { x: 1.5, y: 1.5, angle: 0, bobPhase: 0 },

    paused: false,
    showMap: true,
    use24Hour: false,
    vhs: true,
    hudMode: 0, // 0: Full, 1: Clock Only, 2: Hidden
    manualTimer: 0,
    autoContinue: true,  // at home: walk to the threshold after resting (menu toggle, saved)
    scenery: [],         // Standard World sprites (flowers, butterflies, benches...)
    home: null,          // home state machine: { phase, timer, restClock, restGoal }
    pauseLookTimer: 0,
    lookCooldown: 0,
    lookBaseAngle: 0,
    levelTime: 0,
    totalDistance: 0,

    special: null,       // key of the special level we're in (e.g. "outside") or null
    resumeIndex: 0,      // where the cycle continues after leaving a special level
    items: [],
    hazards: [],
    exitSeen: false,
    openTotal: 1,
    exploredOpen: 0,
    direct: null,        // {x, y} straight-line target when something is in sight
    frontier: null,
    visionTimer: 0,
    planTimer: 0,
    stuckTimer: 0,
    stuckX: 0,
    stuckY: 0,
    transKind: "normal", // "normal" | "noclip" | "death"
    retry: false,

    transition: "in", // "none" | "out" | "in"
    transitionAlpha: 1,
    nextIndex: 1,
    nextIsWrap: false,

    elapsed: 0
  };

  const T = BR.CONFIG.TEX_SIZE;

  // ☆ Deterministic Pseudo-Random Hash ☆
  BR.hash2 = (x, y, seed) => {
    let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(seed, 1442695041);
    n = (n ^ (n >>> 13)) >>> 0;
    n = Math.imul(n, 1274126177) >>> 0;
    return ((n ^ (n >>> 16)) >>> 0) / 4294967295;
  };

  BR.packRGB = (r, g, b) => (255 << 24) | ((b & 255) << 16) | ((g & 255) << 8) | (r & 255);

  // ☆ Paint a TEX_SIZE² RGB texture from fn(x, y) -> [r, g, b] ☆
  BR.paint = (fn) => {
    const arr = new Uint8Array(T * T * 3);
    for (let y = 0; y < T; y++) {
      for (let x = 0; x < T; x++) {
        const c = fn(x, y);
        const i = (y * T + x) * 3;
        arr[i] = c[0] < 0 ? 0 : c[0] > 255 ? 255 : c[0] | 0;
        arr[i + 1] = c[1] < 0 ? 0 : c[1] > 255 ? 255 : c[1] | 0;
        arr[i + 2] = c[2] < 0 ? 0 : c[2] > 255 ? 255 : c[2] | 0;
      }
    }
    return arr;
  };

  // ☆ Smooth value noise (tileable over TEX_SIZE) for organic surfaces ☆
  BR.noise = (x, y, cell, seed) => {
    const n = T / cell;
    const gx = x / cell;
    const gy = y / cell;
    const x0 = Math.floor(gx);
    const y0 = Math.floor(gy);
    const fx = gx - x0;
    const fy = gy - y0;
    const sx = fx * fx * (3 - 2 * fx);
    const sy = fy * fy * (3 - 2 * fy);
    const h = (i, j) => BR.hash2(((i % n) + n) % n, ((j % n) + n) % n, seed);
    const top = h(x0, y0) * (1 - sx) + h(x0 + 1, y0) * sx;
    const bot = h(x0, y0 + 1) * (1 - sx) + h(x0 + 1, y0 + 1) * sx;
    return top * (1 - sy) + bot * sy;
  };

  BR.clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
})();
