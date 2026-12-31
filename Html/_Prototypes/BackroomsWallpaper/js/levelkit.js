/* ☆ Level kit: data-driven texture patterns + BR.defineLevel() ☆ */
(() => {
  "use strict";
  const T = BR.CONFIG.TEX_SIZE;
  const { hash2, paint, noise } = BR;

  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const add = (c, d) => [c[0] + d, c[1] + d, c[2] + d];
  const sc = (c, k) => [c[0] * k, c[1] * k, c[2] * k];

  // ☆ Wall patterns: spec = { type, a, b, size, grain, board, trim, ... } ☆
  function wallFn(s, seed) {
    const a = s.a;
    const b = s.b || sc(a, 0.6);
    const sz = s.size || 16;
    const g = s.grain == null ? 12 : s.grain;
    const gr = (x, y, k) => (hash2(x, y, seed + (k || 0)) - 0.5) * g;
    let f;

    switch (s.type) {
      case "tiles":
        f = (x, y) => {
          if (x % sz === 0 || y % sz === 0) return b;
          const v = (hash2((x / sz) | 0, (y / sz) | 0, seed) - 0.5) * (s.variance == null ? 10 : s.variance);
          return add(a, v + gr(x, y, 1));
        };
        break;
      case "stripes": {
        const w = s.w || 8;
        f = (x, y) => add(((x / w) | 0) % 2 ? b : a, gr(x, y));
        break;
      }
      case "bricks": {
        const bh = s.size || 8;
        const bw = bh * 2;
        f = (x, y) => {
          const row = (y / bh) | 0;
          const xo = (x + (row % 2 ? bh : 0)) % bw;
          if (y % bh === 0 || xo === 0) return b;
          const v = (hash2(((x + (row % 2 ? bh : 0)) / bw) | 0, row, seed) - 0.5) * 22;
          return add(a, v + gr(x, y, 1));
        };
        break;
      }
      case "cinder":
        f = (x, y) => {
          const row = (y / 16) | 0;
          const xo = (x + (row % 2 ? 16 : 0)) % 32;
          if (y % 16 === 0 || xo === 0) return b;
          const hole = xo > 6 && xo < 12 && (y % 16) > 5 && (y % 16) < 11;
          return add(hole ? sc(a, 0.8) : a, gr(x, y) + (hash2(xo >> 4, row, seed) - 0.5) * 14);
        };
        break;
      case "panels":
        f = (x, y) => {
          const px = x % 32;
          const py = y % 32;
          if (px === 0 || py === 0) return b;
          let c = a;
          if (px < 3 || py < 3) c = sc(a, 1.1);
          else if (px > 29 || py > 29) c = sc(a, 0.88);
          if (s.vents && py >= 8 && py <= 20 && py % 3 === 0 && px >= 6 && px <= 26) c = sc(a, 0.55);
          return add(c, gr(x, y));
        };
        break;
      case "wainscot": {
        const split = s.split || 44;
        f = (x, y) => {
          if (y >= split) {
            const plank = x % 16 === 0 ? 0.7 : 1;
            const wav = Math.sin(x * 1.3 + hash2(x >> 2, 0, seed) * 6) * 6;
            return add(sc(b, plank), wav + gr(x, y));
          }
          return add(a, gr(x, y));
        };
        break;
      }
      case "diamond":
        f = (x, y) => {
          const d = Math.abs((x % 16) - 8) + Math.abs((y % 16) - 8);
          if (d < 5) return add(b, gr(x, y));
          if (d === 6) return sc(b, 0.7);
          return add(a, gr(x, y));
        };
        break;
      case "corrugated": {
        const depth = s.depth || 16;
        f = (x, y) => add(a, Math.sin(x * (Math.PI / 4)) * depth + gr(x, y));
        break;
      }
      case "organic":
        f = (x, y) => {
          const t = noise(x, y, 8, seed) * 0.7 + noise(x, y, 4, seed + 1) * 0.3;
          return add(mix(a, b, t), gr(x, y, 2));
        };
        break;
      case "checker":
        f = (x, y) => add((((x / sz) | 0) + ((y / sz) | 0)) % 2 ? b : a, gr(x, y));
        break;
      case "lockers":
        f = (x, y) => {
          const px = x % 16;
          if (px === 0 || px === 15 || y < 3 || y > 60) return b;
          if (y >= 6 && y <= 14 && px >= 4 && px <= 11 && y % 3 === 0) return sc(b, 0.8);
          if (px === 12 && y >= 30 && y <= 34) return [190, 190, 180];
          return add(a, gr(x, y));
        };
        break;
      default: // "plain"
        f = (x, y) => add(a, gr(x, y));
    }

    return (x, y) => {
      let c = f(x, y);
      if (s.board && y >= 57) c = sc(c, y === 57 ? 0.7 : 0.5);
      if (s.trim && y <= 2) c = sc(c, 0.75);
      return c;
    };
  }

  // ☆ Floor patterns ☆
  function floorFn(s, seed) {
    const a = s.a;
    const b = s.b || sc(a, 0.7);
    const sz = s.size || 16;
    const g = s.grain == null ? 14 : s.grain;
    const gr = (x, y, k) => (hash2(x, y, seed + 3 + (k || 0)) - 0.5) * g;
    switch (s.type) {
      case "tiles":
        return (x, y) => (x % sz === 0 || y % sz === 0 ? b : add(a, gr(x, y) + (hash2((x / sz) | 0, (y / sz) | 0, seed) - 0.5) * 8));
      case "checker":
        return (x, y) => add((((x / sz) | 0) + ((y / sz) | 0)) % 2 ? b : a, gr(x, y));
      case "grate":
        return (x, y) => add((x % 8 === 0 || y % 8 === 0) ? a : sc(a, 0.55), gr(x, y));
      case "planks":
        return (x, y) => {
          const row = (y / 8) | 0;
          if (y % 8 === 0 || (x + row * 19) % 32 === 0) return b;
          return add(a, gr(x, y) + (hash2(row, (x + row * 19) >> 5, seed) - 0.5) * 14);
        };
      case "dirt":
        return (x, y) => add(mix(a, b, noise(x, y, 8, seed + 4)), gr(x, y));
      case "carpet":
        return (x, y) => add(a, gr(x, y) + (hash2(x >> 3, y >> 3, seed + 7) > 0.72 ? -10 : 0));
      default:
        return (x, y) => add(a, gr(x, y));
    }
  }

  // ☆ Ceiling patterns (light is the fixture colour) ☆
  function ceilFn(s, seed) {
    const a = s.a;
    const b = s.b || sc(a, 0.55);
    const light = s.light || [248, 245, 224];
    const g = s.grain == null ? 10 : s.grain;
    const gr = (x, y, k) => (hash2(x, y, seed + 5 + (k || 0)) - 0.5) * g;
    switch (s.type) {
      case "skylight":
        return (x, y) => {
          if (x >= 10 && x <= 53 && y >= 10 && y <= 53) return (x % 22 === 0 || y % 22 === 0) ? b : light;
          return add(a, gr(x, y));
        };
      case "beams":
        return (x, y) => {
          if (x >= 22 && x <= 41 && y >= 28 && y <= 35) return light;
          return add(a, gr(x, y) + (y % 16 === 0 ? -16 : 0));
        };
      case "dark":
        return (x, y) => {
          if (x >= 26 && x <= 37 && y >= 30 && y <= 33) return light;
          return add(a, noise(x, y, 16, seed + 9) * 18 + gr(x, y));
        };
      case "stars":
        return (x, y) => {
          const h = hash2(x, y, seed + 12);
          if (h > 0.985) return light;
          if (h > 0.97) return sc(light, 0.5);
          return add(a, gr(x, y) * 0.5);
        };
      case "sky":
        return (x, y) => {
          const cloud = noise(x, y, 16, seed + 2) * 0.7 + noise(x, y, 8, seed + 3) * 0.3;
          const c = mix(a, b, y / T);
          return cloud > 0.58 ? mix(c, [255, 255, 255], Math.min(1, (cloud - 0.58) * 4)) : c;
        };
      case "fungus":
        return (x, y) => {
          const n = noise(x, y, 8, seed + 6);
          if (n > 0.78) return light;
          if (n > 0.7) return sc(light, 0.35);
          return add(a, noise(x, y, 8, seed + 5) * 30);
        };
      case "plain":
        return (x, y) => add(a, gr(x, y));
      default: // "panels"
        return (x, y) => {
          if (x >= 18 && x <= 45 && y >= 26 && y <= 37) return light;
          if (x % 32 === 0 || y % 32 === 0) return b;
          return add(a, gr(x, y));
        };
    }
  }

  // ☆ Build + register a level from a compact description ☆
  BR.defineLevel = (d) => {
    BR.registerLevel({
      id: d.id,
      special: d.special,
      name: d.name,
      fogDist: d.fog[0],
      fogRGB: d.fog[1],
      fadeColor: d.fade || "#eeeeee",
      portalRGB: d.portal || [255, 245, 200],
      ink: d.ink || [243, 238, 210],
      flickerRate: d.flicker == null ? 0.1 : d.flicker,
      walkSpeed: d.speed || 0.95,
      shimmer: !!d.shimmer,
      mapSize: d.size || [13, 13],
      loops: d.loops || 6,
      hum: { freq: d.hum[0], gain: d.hum[1], wobble: d.hum[2] },
      weatherHint: d.hint,
      hazards: d.hazards,
      buildTextures(seed) {
        return {
          wall: paint(wallFn(d.wall, seed)),
          floor: paint(floorFn(d.floor, seed + 100)),
          ceil: paint(ceilFn(d.ceil, seed + 200))
        };
      }
    });
  };
})();
