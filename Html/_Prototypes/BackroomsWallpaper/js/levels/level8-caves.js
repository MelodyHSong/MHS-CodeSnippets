/* ☆ Level 8 // The Cave System ☆ */
(() => {
  const { hash2, paint, noise } = BR;
  BR.registerLevel({
    id: 8,
    name: "LEVEL 8 // THE CAVE SYSTEM",
    fogDist: 6.0,
    fogRGB: [10, 9, 12],
    fadeColor: "#cfd8c8",
    portalRGB: [170, 255, 190],
    ink: [196, 224, 200],
    flickerRate: 0.0,
    walkSpeed: 0.78,
    shimmer: true,
    mapSize: [19, 15],
    loops: 14,
    hum: { freq: 32, gain: 0.07, wobble: 0.9 },
    weatherHint: "DRIPPING · LOW CEILING",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const strata = Math.sin(y * 0.55 + noise(x, y, 16, seed) * 6) * 10;
        const n = noise(x, y, 8, seed + 1) * 44 + noise(x, y, 4, seed + 2) * 18;
        const crack = noise(x, y, 16, seed + 3) > 0.74 ? -22 : 0;
        const v = 62 + n + strata + crack;
        return [v * 1.05, v * 0.98, v * 0.9];
      });
      const floor = paint((x, y) => {
        const n = noise(x, y, 8, seed + 4) * 34 + (hash2(x, y, seed) - 0.5) * 14;
        const wet = noise(x, y, 16, seed + 7) > 0.7;
        if (wet) return [30 + n * 0.4, 42 + n * 0.5, 52 + n * 0.6];
        return [66 + n, 56 + n * 0.9, 44 + n * 0.7];
      });
      const ceil = paint((x, y) => {
        const n = noise(x, y, 8, seed + 5) * 38;
        // Bioluminescent fungus spots serve as the "light fixtures"
        const spotN = noise(x, y, 8, seed + 6);
        if (spotN > 0.78) return [90, 255, 200];
        if (spotN > 0.7) return [30, 120, 100];
        return [44 + n, 40 + n, 40 + n];
      });
      return { wall, floor, ceil };
    }
  });
})();
