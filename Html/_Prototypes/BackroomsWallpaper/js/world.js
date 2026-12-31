/* ☆ The Standard World: meadow layout, cottage, flowers & scenery sprites ☆
   Grid values: 0 open, 1 hedge, 2 cottage wall, 3 door, 4 window, 5 tree. */
(() => {
  "use strict";
  const S = BR.state;
  const W = 43;
  const H = 43;

  const FLOWER_COLORS = [[255, 120, 160], [255, 214, 90], [250, 248, 245], [176, 134, 255], [255, 150, 74], [120, 190, 255], [255, 92, 112]];
  const WING_COLORS = [[255, 170, 70], [120, 200, 255], [255, 140, 200], [250, 240, 120]];

  // Sprite footprints (world units), used by the renderer like hazard kinds
  const KINDS = {
    flower: { ww: 0.26, hh: 0.34, z: 0 },
    tuft: { ww: 0.34, hh: 0.2, z: 0 },
    butterfly: { ww: 0.24, hh: 0.2, z: 0.5 },
    bench: { ww: 0.95, hh: 0.55, z: 0 },
    lamp: { ww: 0.36, hh: 1.15, z: 0 }
  };

  function tryBuild() {
    const g = Array.from({ length: H }, () => Array(W).fill(0));
    for (let x = 0; x < W; x++) { g[0][x] = 1; g[H - 1][x] = 1; }
    for (let y = 0; y < H; y++) { g[y][0] = 1; g[y][W - 1] = 1; }

    // Cottage: 7×3 footprint at the north; the south face holds windows and the door
    const cx = W >> 1;
    for (let y = 4; y <= 6; y++) for (let x = cx - 3; x <= cx + 3; x++) g[y][x] = 2;
    [2, 4, 2, 3, 2, 4, 2].forEach((v, i) => { g[6][cx - 3 + i] = v; });
    const home = { doorX: cx, doorY: 6, frontX: cx, frontY: 7 };

    // The threshold stands at one side of the meadow
    const west = Math.random() < 0.5;
    const px = west ? BR.rndInt(4, 6) : W - 1 - BR.rndInt(4, 6);
    const py = BR.rndInt(24, 36);
    const portal = { x: px, y: py };
    const start = { x: px + (west ? 2 : -2), y: py };

    const reserved = (x, y) =>
      (Math.abs(x - cx) <= 8 && y >= 2 && y <= 13) || (Math.abs(x - px) <= 3 && Math.abs(y - py) <= 3);

    // Obstacles keep two cells of breathing room so the meadow stays open and connected
    const place = (cells, val) => {
      for (const [x, y] of cells) {
        if (x < 3 || y < 3 || x > W - 4 || y > H - 4 || reserved(x, y)) return false;
        for (let dy = -2; dy <= 2; dy++) {
          for (let dx = -2; dx <= 2; dx++) {
            const nx = x + dx;
            const ny = y + dy;
            if (g[ny][nx] > 0 && ny > 0 && nx > 0 && ny < H - 1 && nx < W - 1 && !cells.some((c) => c[0] === nx && c[1] === ny)) return false;
          }
        }
      }
      for (const [x, y] of cells) g[y][x] = val;
      return true;
    };
    for (let i = 0, placed = 0; i < 400 && placed < 34; i++) {
      if (place([[BR.rndInt(3, W - 4), BR.rndInt(3, H - 4)]], 5)) placed++;
    }
    for (let i = 0, placed = 0; i < 200 && placed < 6; i++) {
      const len = BR.rndInt(4, 8);
      const x0 = BR.rndInt(3, W - 4);
      const y0 = BR.rndInt(3, H - 4);
      const horiz = Math.random() < 0.5;
      const cells = [];
      for (let k = 0; k < len; k++) cells.push(horiz ? [x0 + k, y0] : [x0, y0 + k]);
      if (place(cells, 1)) placed++;
    }

    // Everything open must be reachable
    const seen = Array.from({ length: H }, () => Array(W).fill(false));
    const q = [[start.x, start.y]];
    seen[start.y][start.x] = true;
    for (let head = 0; head < q.length; head++) {
      const [x, y] = q[head];
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const nx = x + dx;
        const ny = y + dy;
        if (g[ny][nx] === 0 && !seen[ny][nx]) { seen[ny][nx] = true; q.push([nx, ny]); }
      }
    }
    let open = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (g[y][x] === 0) open++;
    if (q.length !== open) return null;

    const scenery = [];
    const openAt = (x, y) => g[Math.floor(y)] && g[Math.floor(y)][Math.floor(x)] === 0;
    const spot = () => ({ x: BR.rnd(2, W - 2), y: BR.rnd(2, H - 2) });

    for (let p = 0; p < 30; p++) {
      const c = spot();
      const color = BR.pick(FLOWER_COLORS);
      const n = BR.rndInt(4, 9);
      for (let k = 0; k < n; k++) {
        const x = c.x + BR.rnd(-1.3, 1.3);
        const y = c.y + BR.rnd(-1.3, 1.3);
        if (openAt(x, y)) scenery.push({ kind: "flower", x, y, color, phase: Math.random() * 6.28 });
      }
    }
    for (let k = 0; k < 90; k++) {
      const c = spot();
      if (openAt(c.x, c.y)) scenery.push({ kind: "tuft", x: c.x, y: c.y, color: [70, 150, 60], phase: Math.random() * 6.28 });
    }
    for (let k = 0; k < 9; k++) {
      const c = spot();
      scenery.push({
        kind: "butterfly", x: c.x, y: c.y, ax: c.x, ay: c.y, r: BR.rnd(1, 3), sp: BR.rnd(0.4, 0.9),
        color: BR.pick(WING_COLORS), phase: Math.random() * 6.28, z: 0.5, fly: true
      });
    }
    scenery.push({ kind: "bench", x: cx - 5.5, y: 8.5, color: [150, 100, 60], phase: 0 });
    scenery.push({ kind: "bench", x: cx + 5.5, y: 8.5, color: [150, 100, 60], phase: 0 });
    scenery.push({ kind: "lamp", x: cx - 2.5, y: 7.6, color: [255, 214, 140], phase: 0 });
    scenery.push({ kind: "lamp", x: cx + 2.5, y: 7.6, color: [255, 214, 140], phase: 1.7 });
    for (let k = 0; k < 8; k++) {
      const x = cx + BR.rnd(-2.2, 2.2);
      const y = 7.7 + BR.rnd(-0.1, 0.5);
      scenery.push({ kind: "flower", x, y, color: BR.pick(FLOWER_COLORS), phase: Math.random() * 6.28 });
    }

    return { grid: g, w: W, h: H, home, portal, start, scenery };
  }

  function build() {
    for (let i = 0; i < 30; i++) {
      const w = tryBuild();
      if (w) return w;
    }
    throw new Error("Standard World generation failed");
  }

  function update(dt) {
    for (const o of S.scenery) {
      if (!o.fly) continue;
      o.phase += dt * o.sp;
      o.x = o.ax + Math.cos(o.phase * 1.3) * o.r;
      o.y = o.ay + Math.sin(o.phase * 1.7) * o.r * 0.8;
      o.z = 0.45 + Math.sin(o.phase * 3) * 0.12;
      if (o.x < 1.2 || o.y < 1.2 || o.x > W - 1.2 || o.y > H - 1.2) { o.ax = W / 2; o.ay = H / 2; }
    }
  }

  const GREEN = [64, 146, 58];

  // Per-pixel sprite shader: u, v in [-1, 1] (v = -1 is the top). Returns alpha, writes colour into out.
  function pixel(o, u, v, t, out) {
    const set = (c, k) => { const m = k || 1; out[0] = c[0] * m; out[1] = c[1] * m; out[2] = c[2] * m; return 1; };
    switch (o.kind) {
      case "flower": {
        const sway = Math.sin(t * 1.4 + o.phase) * 0.12 * (0.5 - v * 0.5);
        const uu = u - sway;
        const dy = v + 0.45;
        const r = Math.hypot(uu, dy);
        if (r < 0.2) return set([255, 222, 90]);
        if (r < 0.52 * (0.72 + 0.28 * Math.cos(Math.atan2(dy, uu) * 5 + o.phase))) return set(o.color, 0.85 + 0.3 * r);
        if (Math.abs(uu) < 0.07 && v > 0.05) return set(GREEN, 0.9);
        if (v > 0.35 && Math.abs(uu - (v - 0.35) * 0.6) < 0.07) return set(GREEN, 1.1);
        return 0;
      }
      case "tuft": {
        const h = (v + 1) / 2;
        for (let i = 0; i < 3; i++) {
          const lean = (i - 1) * 0.35 + Math.sin(t * 1.6 + o.phase + i) * 0.08;
          const bx = -0.45 + i * 0.45 + (1 - h) * lean;
          if (h > 0.05 && Math.abs(u - bx) < 0.2 * h) return set(o.color, 0.8 + 0.25 * (1 - h) + i * 0.05);
        }
        return 0;
      }
      case "butterfly": {
        const flap = Math.abs(Math.sin(t * 12 + o.phase));
        if (Math.abs(u) < 0.07 && Math.abs(v) < 0.5) return set([50, 36, 40]);
        const du = (Math.abs(u) - 0.45) / (0.42 * flap + 0.06);
        const dv = v / 0.62;
        if (du * du + dv * dv < 1) return set(o.color, 0.85 + 0.2 * (1 - Math.abs(dv)));
        return 0;
      }
      case "bench": {
        const wood = [150, 100, 60];
        if (v > -0.15 && v < 0.0 && Math.abs(u) < 0.95) return set(wood, 1.1);
        if (v > -0.75 && v < -0.35 && Math.abs(u) < 0.9) return set(wood, (((u + 2) * 5) | 0) % 2 ? 0.85 : 1);
        if (v >= 0 && v < 0.9 && (Math.abs(u - 0.75) < 0.09 || Math.abs(u + 0.75) < 0.09)) return set(wood, 0.7);
        return 0;
      }
      case "lamp": {
        const gv = v + 0.75;
        const r = Math.hypot(u, gv);
        const pulse = 0.85 + 0.15 * Math.sin(t * 2 + o.phase);
        if (r < 0.34) return set(o.color, pulse * (1.1 - r));
        if (Math.abs(u) < 0.1 && v > -0.5) return set([54, 56, 62]);
        if (v > 0.9 && Math.abs(u) < 0.4) return set([54, 56, 62]);
        if (r < 0.8) { out[0] = o.color[0]; out[1] = o.color[1]; out[2] = o.color[2]; return (0.8 - r) * 0.25 * pulse; }
        return 0;
      }
      default:
        return 0;
    }
  }

  BR.world = { W, H, KINDS, build, update, pixel };
})();
