/* ☆ Level 2 // Pipe Dreams ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 2,
    name: "LEVEL 2 // PIPE DREAMS",
    fogDist: 6.4,
    fogRGB: [28, 16, 12],
    fadeColor: "#f0c9a8",
    portalRGB: [255, 198, 125],
    ink: [248, 214, 176],
    flickerRate: 0.28,
    walkSpeed: 0.86,
    shimmer: false,
    mapSize: [15, 15],
    loops: 7,
    hum: { freq: 42, gain: 0.07, wobble: 1.1 },
    weatherHint: "PRESSURE HIGH · STEAM DRIFT",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const grain = (hash2(x, y, seed) - 0.5) * 20;
        const rib = Math.sin(x * 0.78) * 16;
        if ((y >= 11 && y <= 17) || (y >= 36 && y <= 41)) {
          const curve = Math.sin(((y % 12) / 12) * Math.PI) * 32;
          return [92 + curve + grain * 0.4, 72 + curve * 0.7, 56 + curve * 0.5];
        }
        const rust = hash2(x >> 2, y >> 2, seed + 17) > 0.66 ? 18 : 0;
        return [88 + rib + grain + rust, 64 + rib * 0.8 + grain, 52 + rib * 0.6 + grain];
      });
      const floor = paint((x, y) => {
        const grate = (x % 8 === 0 || y % 8 === 0) ? 18 : -8;
        const fn = (hash2(x, y, seed + 8) - 0.5) * 12;
        return [52 + grate + fn, 42 + grate + fn, 38 + grate + fn];
      });
      const ceil = paint((x, y) => {
        if (x >= 20 && x <= 43 && y >= 27 && y <= 36) return [255, 198, 128];
        const cg = (hash2(x, y, seed + 2) - 0.5) * 10;
        const beam = (y % 16 === 0) ? -16 : 0;
        return [58 + cg + beam, 44 + cg + beam, 38 + cg + beam];
      });
      return { wall, floor, ceil };
    }
  });
})();
