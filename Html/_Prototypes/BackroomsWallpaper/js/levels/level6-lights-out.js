/* ☆ Level 6 // Lights Out ☆ */
(() => {
  const { hash2, paint, noise } = BR;
  BR.registerLevel({
    id: 6,
    name: "LEVEL 6 // LIGHTS OUT",
    fogDist: 4.4,
    fogRGB: [3, 3, 5],
    fadeColor: "#1a1a22",
    portalRGB: [150, 190, 255],
    ink: [170, 180, 205],
    flickerRate: 0.5,
    walkSpeed: 0.7,
    shimmer: false,
    mapSize: [15, 15],
    loops: 3,
    hum: { freq: 38, gain: 0.08, wobble: 2.8 },
    weatherHint: "DARKNESS · SOMETHING BREATHES",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const n = noise(x, y, 16, seed) * 40 + noise(x, y, 4, seed + 1) * 20;
        const smudge = hash2(x >> 3, y >> 3, seed + 8) > 0.82 ? -14 : 0;
        const base = y >= 56 ? -20 : 0;
        const v = 70 + n + smudge + base;
        return [v, v * 0.96, v * 0.88];
      });
      const floor = paint((x, y) => {
        const n = noise(x, y, 8, seed + 3) * 36 + (hash2(x, y, seed) - 0.5) * 10;
        const puddle = noise(x, y, 32, seed + 5) > 0.66 ? -18 : 0;
        const v = 52 + n + puddle;
        return [v, v * 0.95, v * 0.9];
      });
      const ceil = paint((x, y) => {
        if (x >= 24 && x <= 39 && y >= 29 && y <= 34) return [200, 205, 190];
        const n = noise(x, y, 16, seed + 9) * 28;
        return [56 + n, 56 + n, 58 + n];
      });
      return { wall, floor, ceil };
    }
  });
})();
