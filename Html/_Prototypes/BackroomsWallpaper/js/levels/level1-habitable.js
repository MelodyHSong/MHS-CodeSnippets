/* ☆ Level 1 // Habitable Zone ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 1,
    name: "LEVEL 1 // HABITABLE ZONE",
    fogDist: 8.2,
    fogRGB: [24, 30, 36],
    fadeColor: "#d9e4ee",
    portalRGB: [185, 228, 255],
    ink: [220, 232, 242],
    flickerRate: 0.22,
    walkSpeed: 0.98,
    shimmer: false,
    mapSize: [15, 13],
    loops: 6,
    hum: { freq: 50, gain: 0.05, wobble: 0.2 },
    weatherHint: "AIR COOL · CONCRETE DUST",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const grain = (hash2(x, y, seed) - 0.5) * 18;
        const seam = (x === 0 || x === 32 || y === 32) ? -28 : 0;
        if (y >= 46 && y <= 50) {
          const diag = ((x + y) % 12 < 6);
          return diag ? [175, 148, 52] : [58, 58, 58];
        }
        const d = grain + seam + (y > 51 ? -22 : 0);
        return [118 + d, 126 + d, 134 + d];
      });
      const floor = paint((x, y) => {
        const n = (hash2(x, y, seed + 4) - 0.5) * 20;
        const tile = (x === 0 || y === 0) ? -20 : 0;
        return [76 + n + tile, 82 + n + tile, 88 + n + tile];
      });
      const ceil = paint((x, y) => {
        if (x >= 12 && x <= 51 && y >= 28 && y <= 35) return [224, 240, 255];
        if (x % 32 === 0 || y % 32 === 0) return [42, 48, 56];
        const cg = (hash2(x, y, seed + 11) - 0.5) * 12;
        return [92 + cg, 98 + cg, 106 + cg];
      });
      return { wall, floor, ceil };
    }
  });
})();
