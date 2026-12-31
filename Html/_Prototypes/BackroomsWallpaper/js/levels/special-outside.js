/* ☆ Special: the Standard World (home / safe zone) ☆
   An open meadow built by js/world.js. Grid cell values: 1 hedge, 2 cottage wall, 3 door, 4 window, 5 tree. */
(() => {
  const { hash2, paint, noise } = BR;
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const add = (c, d) => [c[0] + d, c[1] + d, c[2] + d];

  BR.defineLevel({
    special: "outside", id: 100, name: "OUTSIDE // THE STANDARD WORLD",
    fog: [22, [178, 212, 238]], fade: "#dff1ff", portal: [255, 250, 205], ink: [240, 255, 240],
    flicker: 0.0, speed: 1.0, size: [43, 43], loops: 0, hum: [180, 0.012, 0.3],
    hint: "BLUE SKY · A REAL BREEZE",
    wall: { type: "organic", a: [34, 92, 40], b: [80, 142, 54], grain: 16 },
    floor: { type: "dirt", a: [58, 126, 46], b: [104, 164, 62], grain: 12 },
    ceil: { type: "sky", a: [96, 160, 240], b: [214, 236, 255] }
  });

  const level = BR.special.outside;
  const baseBuild = level.buildTextures;

  // Cottage eaves: shingled roof band across the top of every house wall texture
  const roof = (x, y) => {
    if (y > 15) return null;
    if (y >= 13) return [70, 44, 36];
    const row = (y / 4) | 0;
    const xo = (x + (row % 2 ? 4 : 0)) % 8;
    const edge = y % 4 === 3 || xo === 0;
    const v = (hash2((x + (row % 2 ? 4 : 0)) >> 3, row, 5) - 0.5) * 18;
    return edge ? [96, 42, 38] : [168 + v, 74 + v * 0.5, 58 + v * 0.4];
  };

  const stucco = (seed) => (x, y) => {
    const r = roof(x, y);
    if (r) return r;
    if (y >= 52) return add([128, 124, 118], (hash2(x >> 2, y >> 2, seed) - 0.5) * 30);
    if (x % 32 < 2) return [112, 76, 46];
    return add([236, 218, 182], (hash2(x, y, seed + 1) - 0.5) * 12);
  };

  level.buildTextures = (seed) => {
    const t = baseBuild(seed);
    const wallFn = stucco(seed);

    const door = paint((x, y) => {
      const r = roof(x, y);
      if (r) return r;
      if (x >= 14 && x <= 49 && y >= 20) {
        const arch = y < 30 && Math.hypot(x - 31.5, y - 30) > 17.5;
        if (!arch) {
          if (Math.hypot(x - 42, y - 40) < 2.2) return [236, 198, 90];
          const panel = (x >= 19 && x <= 44 && ((y >= 26 && y <= 38) || (y >= 43 && y <= 58)));
          const edge = panel && (x === 19 || x === 44 || y === 26 || y === 38 || y === 43 || y === 58);
          const wood = [150, 94, 52];
          const k = edge ? 0.7 : panel ? 1.08 : 1;
          return add([wood[0] * k, wood[1] * k, wood[2] * k], (hash2(x, y >> 3, seed) - 0.5) * 14);
        }
      }
      return wallFn(x, y);
    });

    const win = paint((x, y) => {
      const r = roof(x, y);
      if (r) return r;
      if (x >= 12 && x <= 51 && y >= 22 && y <= 46) {
        if (x <= 14 || x >= 49 || y <= 24 || y >= 44 || (x >= 30 && x <= 33) || (y >= 33 && y <= 35)) return [112, 76, 46];
        const g = (y - 24) / 20;
        return mix([255, 236, 170], [255, 190, 110], g);
      }
      if (y >= 47 && y <= 53 && x >= 8 && x <= 55) {
        const bloom = hash2(x >> 2, 3, seed + 4);
        if (y <= 49 && bloom > 0.35) return bloom > 0.7 ? [255, 120, 160] : [255, 214, 90];
        return [96, 62, 40];
      }
      return wallFn(x, y);
    });

    const houseWall = paint(wallFn);

    const tree = paint((x, y) => {
      const trunk = Math.abs(x - 32 + Math.sin(y * 0.3) * 1.5) < 6;
      if (y >= 44 && trunk) return add([100, 66, 40], (x % 5 === 0 ? -16 : 0) + (hash2(x, y >> 2, seed) - 0.5) * 12);
      const leaf = noise(x, y, 8, seed + 9) * 0.7 + noise(x, y, 4, seed + 10) * 0.3;
      const c = mix([28, 84, 36], [96, 166, 62], leaf);
      return y >= 44 ? add(c, -28) : add(c, (hash2(x, y, seed + 2) - 0.5) * 14);
    });

    t.walls = { 2: houseWall, 3: door, 4: win, 5: tree };
    return t;
  };
})();
