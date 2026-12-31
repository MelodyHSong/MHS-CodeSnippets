/* ☆ Level 0 // The Lobby ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 0,
    name: "LEVEL 0 // THE LOBBY",
    fogDist: 7.4,
    fogRGB: [52, 49, 30],
    fadeColor: "#f3ebd0",
    portalRGB: [255, 245, 195],
    ink: [243, 238, 210],
    flickerRate: 0.14,
    walkSpeed: 0.92,
    shimmer: false,
    mapSize: [13, 13],
    loops: 5,
    hum: { freq: 60, gain: 0.05, wobble: 0.4 },
    weatherHint: "HUM 60Hz · DAMP CARPET",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const grain = (hash2(x, y, seed) - 0.5) * 14;
        const stripe = (x % 8 < 2) ? -10 : 0;
        const chevron = (((x + y) % 16 === 0) || ((x - y + 64) % 16 === 0)) && y > 8 && y < 56 ? -13 : 0;
        const baseboard = y >= 57 ? -75 : (y === 56 ? -40 : 0);
        const trim = y <= 2 ? -25 : 0;
        const stain = (y > 42 && hash2(x >> 2, y >> 2, seed + 9) > 0.78) ? -18 : 0;
        const wd = grain + stripe + chevron + baseboard + trim + stain;
        return [184 + wd, 171 + wd * 0.92, 102 + wd * 0.65];
      });
      const floor = paint((x, y) => {
        const n = (hash2(x, y, seed + 3) - 0.5) * 24;
        const damp = (hash2(x >> 3, y >> 3, seed + 7) > 0.72) ? -16 : 0;
        return [128 + n + damp, 114 + n + damp, 72 + n * 0.7 + damp];
      });
      const ceil = paint((x, y) => {
        if (x >= 18 && x <= 45 && y >= 26 && y <= 37) return [248, 245, 224];
        if (x % 32 === 0 || y % 32 === 0) return [88, 84, 60];
        const cg = (hash2(x, y, seed + 5) - 0.5) * 10;
        return [156 + cg, 150 + cg, 112 + cg];
      });
      return { wall, floor, ceil };
    }
  });
})();
