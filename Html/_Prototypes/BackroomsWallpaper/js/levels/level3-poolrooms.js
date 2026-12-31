/* ☆ Level 3 // The Poolrooms ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 3,
    name: "LEVEL 3 // THE POOLROOMS",
    fogDist: 9.0,
    fogRGB: [24, 54, 64],
    fadeColor: "#e6fbff",
    portalRGB: [220, 255, 252],
    ink: [214, 246, 250],
    flickerRate: 0.04,
    walkSpeed: 0.88,
    shimmer: true,
    mapSize: [17, 13],
    loops: 9,
    hum: { freq: 110, gain: 0.03, wobble: 2.2 },
    weatherHint: "HUMIDITY 92% · STILL WATER",
    buildTextures(seed) {
      const tn = (x, y) => (hash2(x >> 4, y >> 4, seed) - 0.5) * 16;
      const wall = paint((x, y) => {
        if (x % 16 === 0 || y % 16 === 0) return [108, 138, 146];
        const d = tn(x, y) + (hash2(x, y, seed + 1) - 0.5) * 8;
        return [186 + d, 224 + d, 228 + d];
      });
      const floor = paint((x, y) => {
        if (x % 16 === 0 || y % 16 === 0) return [52, 128, 148];
        const t = tn(x, y);
        return [86 + t * 0.6, 178 + t * 0.7, 198 + t * 0.8];
      });
      const ceil = paint((x, y) => {
        const sky = x >= 10 && x <= 53 && y >= 10 && y <= 53;
        if (sky && !(x % 22 === 0 || y % 22 === 0)) return [226, 250, 255];
        return [136, 172, 180];
      });
      return { wall, floor, ceil };
    }
  });
})();
