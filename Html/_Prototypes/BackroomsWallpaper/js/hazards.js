/* ☆ Hazards (no entities): environmental dangers that can end a run or slip the subject elsewhere ☆ */
(() => {
  "use strict";
  const S = BR.state;

  // lethality: odds that stepping on an armed hazard actually gets her
  // ww/hh/z: sprite width/height/lift as fractions of wall size
  const KINDS = {
    pit:   { name: "SINKHOLE", ww: 0.85, hh: 0.16, z: 0.0, lethality: 0.55, death: "FELL INTO A SINKHOLE", noclip: "THE FLOOR GAVE WAY" },
    acid:  { name: "ACID POOL", ww: 0.8, hh: 0.13, z: 0.0, lethality: 0.5, death: "DISSOLVED IN AN ACID POOL", noclip: "SANK THROUGH THE ACID" },
    wire:  { name: "LIVE WIRE", ww: 0.5, hh: 0.6, z: 0.4, lethality: 0.4, death: "ELECTROCUTED BY A LIVE WIRE", noclip: "THE SPARKS FOLDED SPACE" },
    steam: { name: "STEAM VENT", ww: 0.6, hh: 0.7, z: 0.0, lethality: 0.35, death: "SCALDED BY A STEAM VENT", noclip: "LOST IN THE STEAM" },
    water: { name: "DEEP WATER", ww: 0.85, hh: 0.14, z: 0.0, lethality: 0.4, death: "SWEPT AWAY BY DEEP WATER", noclip: "SLIPPED UNDER THE WATERLINE" },
    fire:  { name: "OPEN FLAMES", ww: 0.42, hh: 0.55, z: 0.0, lethality: 0.5, death: "CAUGHT IN OPEN FLAMES", noclip: "THE HEAT WARPED THE WALLS" },
    ice:   { name: "THIN ICE", ww: 0.85, hh: 0.14, z: 0.0, lethality: 0.5, death: "BROKE THROUGH THIN ICE", noclip: "FELL THROUGH THE ICE" },
    glass: { name: "BROKEN GLASS", ww: 0.7, hh: 0.12, z: 0.0, lethality: 0.3, death: "CUT BY BROKEN GLASS", noclip: "THE REFLECTIONS SWALLOWED HER" }
  };

  // Hazards for the original levels (new levels define their own `hazards`)
  const LEGACY = { 2: ["steam", "wire"], 3: ["water"], 5: ["pit"], 6: ["pit", "glass"], 7: ["wire"], 8: ["pit", "water"] };

  function kindsFor(level) {
    return level.hazards || LEGACY[level.id] || [];
  }

  // ☆ Place hazards on random open cells away from the start and exit ☆
  function spawn(level, startX, startY) {
    const kinds = kindsFor(level);
    if (!kinds.length) return [];
    const cells = [];
    for (let y = 1; y < S.mapH - 1; y++) {
      for (let x = 1; x < S.mapW - 1; x++) {
        if (S.grid[y][x] !== 0) continue;
        if (Math.abs(x - startX) + Math.abs(y - startY) < 6) continue;
        if (x === S.exitX && y === S.exitY) continue;
        cells.push({ x, y });
      }
    }
    const count = BR.clamp(Math.round(cells.length * 0.012), 4, 16);
    const out = [];
    for (let tries = 0; tries < count * 12 && out.length < count; tries++) {
      const c = BR.pick(cells);
      if (out.some((h) => Math.abs(h.cx - c.x) + Math.abs(h.cy - c.y) < 4)) continue;
      out.push({
        kind: BR.pick(kinds),
        cx: c.x, cy: c.y, x: c.x + 0.5, y: c.y + 0.5,
        armed: true,
        avoid: Math.random() < 0.6,   // 40% of the time she just doesn't notice it
        seed: Math.random() * 100
      });
    }
    return out;
  }

  // ☆ Sprite pixel: writes rgb into out, returns alpha (0 = transparent) ☆
  // u: -1..1 across, v: -1..1 top→bottom
  function pixel(h, u, v, t, out) {
    const k = h.kind;
    const r2 = u * u + v * v;
    switch (k) {
      case "pit": {
        if (r2 > 1) return 0;
        const rim = r2 > 0.72;
        out[0] = rim ? 70 : 4; out[1] = rim ? 58 : 4; out[2] = rim ? 50 : 6;
        return 1;
      }
      case "acid": {
        if (r2 > 1) return 0;
        const bub = Math.sin(u * 9 + t * 3 + h.seed) * Math.cos(v * 9 - t * 2.4);
        const g = 0.65 + 0.35 * bub;
        out[0] = 60 * g; out[1] = 255 * g; out[2] = 70 * g;
        return r2 > 0.8 ? 0.65 : 0.9;
      }
      case "water": {
        if (r2 > 1) return 0;
        const rip = 0.5 + 0.5 * Math.sin(Math.sqrt(r2) * 16 - t * 3 + h.seed);
        out[0] = 40 + rip * 40; out[1] = 110 + rip * 60; out[2] = 190 + rip * 50;
        return r2 > 0.8 ? 0.55 : 0.8;
      }
      case "ice": {
        if (r2 > 1) return 0;
        const crack = Math.abs(Math.sin((u + v * 0.6) * 11 + h.seed)) < 0.06;
        out[0] = crack ? 255 : 170; out[1] = crack ? 255 : 220; out[2] = 255;
        return crack ? 1 : 0.65;
      }
      case "glass": {
        if (r2 > 1) return 0;
        const spark = Math.sin(u * 23 + h.seed) * Math.sin(v * 19 - h.seed) > 0.82;
        const tw = 0.5 + 0.5 * Math.sin(t * 5 + u * 13);
        out[0] = out[1] = out[2] = spark ? 255 : 150 + 40 * tw;
        return spark ? 1 : 0.4;
      }
      case "wire": {
        // Frayed cable hanging down with flickering sparks at the tip
        const onCable = Math.abs(u) < 0.07 && v < 0.55;
        const sparkX = u - Math.sin(t * 40 + h.seed) * 0.5;
        const spark = v > 0.35 && sparkX * sparkX + (v - 0.8) * (v - 0.8) < 0.18 && Math.sin(t * 31 + u * 9) > 0.1;
        if (spark) { out[0] = 255; out[1] = 250; out[2] = 170; return 1; }
        if (onCable) { out[0] = 30; out[1] = 30; out[2] = 34; return 1; }
        return 0;
      }
      case "steam": {
        const w = 0.35 + (v + 1) * 0.25 * (0.6 + 0.4 * Math.sin(t * 1.7 + h.seed));
        const drift = Math.sin(t * 1.3 + v * 4 + h.seed) * 0.2;
        const d = Math.abs(u - drift);
        if (d > w) return 0;
        out[0] = out[1] = out[2] = 235;
        return (1 - d / w) * 0.5 * (0.6 + 0.4 * Math.sin(t * 3 + v * 6));
      }
      case "fire": {
        const flick = Math.sin(t * 12 + h.seed + v * 3) * 0.14;
        const w = (1 - (v + 1) / 2) * 0.55 + 0.35;
        const d = Math.abs(u + flick);
        const top = (v + 1) / 2;       // 0 at top, 1 at base
        const taper = w * (0.25 + 0.75 * top);
        if (d > taper) return 0;
        const core = d < taper * 0.5;
        out[0] = 255; out[1] = core ? 220 : 120 + top * 60; out[2] = core ? 90 : 20;
        return 0.92;
      }
      default:
        return 0;
    }
  }

  BR.hazards = { KINDS, spawn, pixel };
})();
