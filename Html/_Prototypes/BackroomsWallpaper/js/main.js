/* ☆ Game flow: level loading, hazards, no-clip, collecting & main loop ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const M = BR.maze;
  const H = BR.hud;
  const CFG = BR.CONFIG;
  const FRAME_MS = 1000 / CFG.TARGET_FPS;
  const HOME_GARDEN_MIN = 15;  // seconds she enjoys the garden after arriving, before heading to the cottage
  const HOME_GARDEN_MAX = 30;
  const HOME_REST_MIN = 30;    // seconds resting inside before auto-continue sets off again
  const HOME_REST_MAX = 60;

  BR.levels.sort((a, b) => a.id - b.id);

  const oddSize = (n) => {
    let v = Math.min(CFG.maxMap, Math.round(n));
    if (v % 2 === 0) v--;
    return Math.max(9, v);
  };

  const TRANS = {
    normal: { bg: null, ink: "#1c1a12" },
    noclip: { bg: "#06060f", ink: "#9fe8ff" },
    death: { bg: "#2a0508", ink: "#ffb3b3" }
  };

  // ☆ Reset per-map walking/planning state ☆
  function resetWalk() {
    S.route = [];
    S.routeIdx = 0;
    S.direct = null;
    S.frontier = null;
    S.visionTimer = 0;
    S.planTimer = 0;
    S.stuckTimer = 0;
    S.pauseLookTimer = 0;
    S.lookCooldown = 2.0;
    S.manualTimer = 0;
    S.levelTime = 0;
    S.planKey = null;
    S.homeRest = 0;
  }

  // ☆ The Standard World: an open meadow with her cottage, flowers & the threshold ☆
  function loadWorld() {
    const w = BR.world.build();
    S.mapW = w.w;
    S.mapH = w.h;
    S.grid = w.grid;
    S.explored = Array.from({ length: S.mapH }, () => Array(S.mapW).fill(1));
    let open = 0;
    for (let y = 0; y < S.mapH; y++) for (let x = 0; x < S.mapW; x++) if (S.grid[y][x] === 0) open++;
    S.openTotal = open;
    S.exploredOpen = open;
    S.exitSeen = true;
    S.exitX = w.portal.x;
    S.exitY = w.portal.y;
    S.homeInfo = w.home;
    S.scenery = w.scenery;
    S.hazards = [];
    S.items = [];
    S.home = { phase: "garden", timer: BR.rnd(HOME_GARDEN_MIN, HOME_GARDEN_MAX), restClock: 0, restGoal: BR.rnd(HOME_REST_MIN, HOME_REST_MAX), wait: 0 };

    const p = S.player;
    p.x = w.start.x + 0.5;
    p.y = w.start.y + 0.5;
    p.bobPhase = 0;
    p.angle = w.start.x < S.mapW / 2 ? 0 : Math.PI;
    resetWalk();
  }

  // ☆ Build a fresh random map for a level definition ☆
  function loadMap(level) {
    S.level = level;
    S.textures = level.buildTextures(S.cycle * 97 + S.levelIndex * 31 + Math.floor(Math.random() * 500));
    S.fogPacked = BR.packRGB(level.fogRGB[0], level.fogRGB[1], level.fogRGB[2]);
    S.scenery = [];
    S.home = null;
    S.homeInfo = null;
    if (S.special) { loadWorld(); return; }

    S.mapW = oddSize(level.mapSize[0] * CFG.mapScale);
    S.mapH = oddSize(level.mapSize[1] * CFG.mapScale);
    const area = S.mapW * S.mapH;
    const loops = Math.round(level.loops * CFG.mapScale * CFG.mapScale);
    S.grid = M.generateMaze(S.mapW, S.mapH, loops, Math.round(area / 260));
    S.explored = Array.from({ length: S.mapH }, () => Array(S.mapW).fill(0));

    const open = [];
    for (let y = 1; y < S.mapH - 1; y++) {
      for (let x = 1; x < S.mapW - 1; x++) if (S.grid[y][x] === 0) open.push({ x, y });
    }
    S.openTotal = open.length;
    S.exploredOpen = 0;
    S.exitSeen = false;

    const start = BR.pick(open);
    const dist = M.bfsDistances(start.x, start.y);
    const far = open
      .filter((c) => dist[c.y][c.x] >= 0)
      .sort((a, b) => dist[b.y][b.x] - dist[a.y][a.x])
      .slice(0, Math.max(3, Math.floor(open.length * 0.05)));
    const exit = BR.pick(far);
    S.exitX = exit.x;
    S.exitY = exit.y;

    const p = S.player;
    p.x = start.x + 0.5;
    p.y = start.y + 0.5;
    p.bobPhase = 0;
    const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter((d) => S.grid[start.y + d[1]][start.x + d[0]] === 0);
    const d = dirs.length ? BR.pick(dirs) : [1, 0];
    p.angle = Math.atan2(d[1], d[0]);

    resetWalk();

    M.markExplored(p.x, p.y);
    M.castVision();

    S.hazards = BR.hazards.spawn(level, start.x, start.y);
    S.items = BR.collect.spawn(level, start.x, start.y);
  }

  function startLevel(idx, label, kind) {
    const n = BR.levels.length;
    S.special = null;
    S.levelIndex = ((idx % n) + n) % n;
    loadMap(BR.levels[S.levelIndex]);
    afterLoad(label, kind);
  }

  // ☆ Home: arriving counts as a cycle cleared; she rests, then slips back in ☆
  function startSpecial(key, label, kind) {
    const arriving = !S.special;
    S.resumeIndex = arriving ? (S.levelIndex + 1) % BR.levels.length : S.resumeIndex;
    S.special = key;
    let bonus = 0;
    if (arriving) {
      S.cycle++;
      bonus = 200 + S.cycle * 25;
      BR.collect.bump("cleared");
      BR.collect.bump("score", bonus);
    }
    loadMap(BR.special[key]);
    afterLoad(label, kind);
    if (arriving) H.toast("HOME REACHED // CYCLE CLEARED  +" + bonus, "#bff5c0");
    H.statusLineEl.textContent = "RELAXING AT HOME";
  }

  function afterLoad(label, kind) {
    const level = S.level;
    const k = TRANS[kind || "normal"];
    H.el.transition.style.background = k.bg || level.fadeColor;
    H.el.transitionLabel.style.color = k.ink;
    H.el.transitionSub.style.color = k.ink;
    H.el.transitionLabel.textContent = label || level.name;
    H.el.transitionSub.textContent =
      (S.special ? "SECTOR ??" : "SECTOR " + String(S.levelIndex).padStart(2, "0")) + " · " + S.mapW + "×" + S.mapH + " GRID";
    S.transition = "in";
    S.transitionAlpha = 1;
    S.retry = false;

    BR.interior.hide(true);
    H.setLevelReadout(level, kind);
    H.updateScore();
    BR.audio.setLevel(level.hum);
    if (kind === "noclip") BR.face.setMood("shocked", 3.5, "Where... am I?");
    else if (kind === "death") BR.face.setMood("sleepy", 3, "ow... waking up, try again!");
    else if (S.special) BR.face.setMood("happy", 5, "I'm home! Time to relax~");
    else BR.face.setMood("curious", 2.5);
  }

  // ☆ Begin fade-out toward a destination: index, or "outside" ☆
  function beginExit(target, label, kind) {
    if (S.transition === "out") return;
    kind = kind || "normal";
    const wrapping = typeof target === "number" && target >= BR.levels.length;
    S.nextTarget = target;
    S.nextKind = kind;
    S.nextIsWrap = wrapping;
    S.nextLabel = label;
    const k = TRANS[kind];
    H.el.transition.style.background = wrapping && kind === "normal" ? "#f8f4e2" : k.bg || S.level.fadeColor;
    H.el.transitionLabel.style.color = k.ink;
    H.el.transitionSub.style.color = k.ink;
    H.el.transitionLabel.textContent = wrapping && kind === "normal" ? "ASCENDING BACK TO THE THRESHOLD..." : label || "THRESHOLD REACHED // DESCENDING";
    H.el.transitionSub.textContent = "";
    S.transition = "out";
    H.statusLineEl.textContent = kind === "noclip" ? "NO-CLIPPING..." : kind === "death" ? "RESETTING" : "CROSSING THRESHOLD";
  }

  function triggerExit(label) {
    beginExit(S.special ? S.resumeIndex : S.levelIndex + 1, label);
  }

  function reachExit() {
    if (S.transition === "out" || S.special) return;
    const bonus = 50 + S.levelIndex * 10;
    BR.collect.bump("cleared");
    BR.collect.bump("score", bonus);
    H.toast("LEVEL CLEARED  +" + bonus, "#fff4b2");
    BR.face.setMood("happy", 3, "Found it! Nyaa~");
    triggerExit();
  }

  function warp(delta) {
    const n = BR.levels.length;
    const base = S.special ? S.resumeIndex - 1 : S.levelIndex;
    const target = base + delta;
    beginExit(target < 0 ? n - 1 : target, delta > 0 ? "WARPING TO NEXT SECTOR" : "RETRACING STEPS");
  }

  function warpTo(idx) {
    if (idx >= BR.levels.length) return;
    beginExit(idx, "WARPING TO " + BR.levels[idx].name);
  }

  // ☆ No-clip through the floor into somewhere else (rarely: the Standard World) ☆
  function noclip(reason) {
    if (S.transition === "out") return;
    BR.collect.bump("noclips");
    let target;
    if (!S.special && BR.special.outside && Math.random() < CFG.NOCLIP_OUTSIDE_CHANCE) target = "outside";
    else {
      const n = BR.levels.length;
      do { target = BR.rndInt(0, n - 1); } while (n > 1 && !S.special && target === S.levelIndex);
    }
    const dest = target === "outside" ? BR.special.outside : BR.levels[target];
    BR.face.setMood("noclip", 3, "uh oh... noclipping!");
    beginExit(target, (reason ? reason + " // " : "NO-CLIP // ") + dest.name, "noclip");
  }

  function die(reason) {
    if (S.transition === "out" || S.special) return;
    BR.collect.bump("deaths");
    BR.face.setMood("dead", 3, "x_x");
    S.retry = true;
    const target = S.special ? S.resumeIndex : S.levelIndex;
    beginExit(target, reason + " // RETRYING WITH A FRESH MAP", "death");
  }

  // ☆ Hazard contact: she may just dodge it; otherwise no-clip or perish ☆
  function hazardHit(h) {
    h.armed = false;
    if (S.special) return;
    const K = BR.hazards.KINDS[h.kind];
    if (Math.random() > K.lethality) {
      BR.face.setMood("shocked", 2.5, "Whoa! That was close!");
      H.toast("NARROWLY AVOIDED: " + K.name, "#ffd0a0");
      return;
    }
    if (Math.random() < CFG.HAZARD_NOCLIP_CHANCE) noclip(K.noclip);
    else die(K.death);
  }

  function collect(it) {
    it.collected = true;
    const d = it.data;
    BR.collect.addItem(d);
    const r = BR.collect.RARITIES[d.rarity];
    H.toast(r.name + " " + BR.collect.CATEGORIES[d.cat].label + ": " + d.name + "  +" + d.value, r.color);
    H.pushItem(r.name + " " + d.name + " +" + d.value, r.color);
    H.updateScore();
    if (d.rarity >= 2) BR.face.setMood("excited", 2.5, "Ooh, shiny!");
    else if (S.transition !== "out") BR.face.setMood("happy", 1.4);
  }

  function updateTransition(dt) {
    if (S.transition === "out") {
      S.transitionAlpha = Math.min(1, S.transitionAlpha + dt * 1.15);
      H.el.transition.style.opacity = S.transitionAlpha.toFixed(3);
      if (S.transitionAlpha >= 1) {
        const t = S.nextTarget;
        if (t === "outside") startSpecial("outside", S.nextLabel || undefined, S.nextKind);
        else if (S.nextIsWrap && S.nextKind === "normal") {
          S.cycle++;
          startLevel(0, "RETURNING TO THE THRESHOLD // CYCLE " + String(S.cycle).padStart(2, "0"), "normal");
        } else startLevel(t, S.nextKind === "normal" ? undefined : S.nextLabel, S.nextKind);
      }
    } else if (S.transition === "in") {
      S.transitionAlpha = Math.max(0, S.transitionAlpha - dt * 0.72);
      H.el.transition.style.opacity = S.transitionAlpha.toFixed(3);
      if (S.transitionAlpha <= 0) S.transition = "none";
    }
  }

  BR.game = { startLevel, startSpecial, triggerExit, beginExit, reachExit, warp, warpTo, noclip, die, hazardHit, collect };

  let lastFrameTime = performance.now();
  let frameAccum = 0;
  let progressTimer = 0;

  // ☆ Main Loop (Capped to Keep Raspberry Pi Cool) ☆
  function tick(now) {
    requestAnimationFrame(tick);
    frameAccum += now - lastFrameTime;
    lastFrameTime = now;
    if (frameAccum < FRAME_MS) return;

    const dt = Math.min(0.1, frameAccum / 1000);
    frameAccum = 0;
    S.elapsed += dt;

    BR.explorer.updateExplorer(dt);
    if (S.special) BR.world.update(dt);
    if (!S.special && !S.paused && S.transition === "none" && Math.random() < CFG.NOCLIP_PER_SEC * dt) noclip("RANDOM NO-CLIP");
    updateTransition(dt);
    BR.renderer.updateMotes(dt);
    BR.renderer.renderFrame();
    BR.renderer.renderMinimap();
    BR.face.draw(dt);
    BR.interior.draw(dt);

    progressTimer += dt;
    if (progressTimer > 0.5) {
      progressTimer = 0;
      H.updateProgress();
    }
  }

  // ☆ Boot ☆
  startLevel(0, undefined, "normal");
  H.updateClock();
  setInterval(H.updateClock, 1000);
  setInterval(H.applyHudDrift, 60000);
  if (CFG.weather.enabled) {
    H.fetchWeather();
    setInterval(H.fetchWeather, CFG.weather.refreshMinutes * 60000);
  }
  requestAnimationFrame(tick);
})();
