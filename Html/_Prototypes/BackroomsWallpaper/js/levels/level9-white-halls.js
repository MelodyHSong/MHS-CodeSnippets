/* ☆ Level 9 // The White Halls ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 9,
    name: "LEVEL 9 // THE WHITE HALLS",
    fogDist: 10.0,
    fogRGB: [214, 218, 220],
    fadeColor: "#ffffff",
    portalRGB: [120, 255, 200],
    ink: [240, 244, 246],
    flickerRate: 0.0,
    walkSpeed: 1.05,
    shimmer: false,
    mapSize: [19, 19],
    loops: 16,
    hum: { freq: 90, gain: 0.025, wobble: 0.1 },
    weatherHint: "STERILE · 72°F · NO DUST",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const g = (hash2(x, y, seed) - 0.5) * 5;
        const panel = (x % 32 === 0 || y === 0) ? -16 : 0;
        const rail = (y >= 28 && y <= 30) ? -22 : 0;
        const v = 226 + g + panel + rail;
        return [v, v + 2, v + 3];
      });
      const floor = paint((x, y) => {
        const g = (hash2(x, y, seed + 3) - 0.5) * 6;
        const seam = (x % 32 === 0 || y % 32 === 0) ? -26 : 0;
        const check = ((x >> 5) + (y >> 5)) % 2 === 0 ? 8 : -6;
        const v = 196 + g + seam + check;
        return [v, v + 3, v + 4];
      });
      const ceil = paint((x, y) => {
        const g = (hash2(x, y, seed + 5) - 0.5) * 4;
        if (x >= 4 && x <= 59 && y >= 4 && y <= 59) return [255, 255, 255];
        return [180 + g, 186 + g, 190 + g];
      });
      return { wall, floor, ceil };
    }
  });
})();
