/* ☆ Level 7 // The Server Rooms ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 7,
    name: "LEVEL 7 // THE SERVER ROOMS",
    fogDist: 7.0,
    fogRGB: [4, 12, 18],
    fadeColor: "#bfe9ee",
    portalRGB: [120, 255, 230],
    ink: [170, 240, 235],
    flickerRate: 0.06,
    walkSpeed: 1.0,
    shimmer: false,
    mapSize: [17, 15],
    loops: 12,
    hum: { freq: 180, gain: 0.04, wobble: 0.15 },
    weatherHint: "FANS 8400RPM · COLD AISLE",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const g = (hash2(x, y, seed) - 0.5) * 8;
        const unitY = y % 8;
        const bezel = unitY === 0 ? -20 : 0;
        const vent = (x >= 6 && x <= 40 && unitY >= 2 && unitY <= 5 && x % 3 === 0) ? -30 : 0;
        const col = (x < 2 || x > 61) ? 12 : 0;
        let r = 30 + g + bezel + vent + col;
        let gg = 34 + g + bezel + vent + col;
        let b = 40 + g + bezel + vent + col;
        // Blinking-looking status LEDs frozen per-texture with per-slot colour
        if (x >= 48 && x <= 56 && unitY === 3 && x % 2 === 0) {
          const k = hash2(x >> 1, y >> 3, seed + 4);
          if (k < 0.5) { r = 40; gg = 230; b = 120; }
          else if (k < 0.8) { r = 60; gg = 200; b = 255; }
          else { r = 255; gg = 170; b = 40; }
        }
        return [r, gg, b];
      });
      const floor = paint((x, y) => {
        const g = (hash2(x, y, seed + 3) - 0.5) * 10;
        const seam = (x % 32 === 0 || y % 32 === 0) ? -14 : 0;
        const perf = ((x % 8 === 4) && (y % 8 === 4)) ? -22 : 0;
        return [46 + g + seam + perf, 52 + g + seam + perf, 58 + g + seam + perf];
      });
      const ceil = paint((x, y) => {
        if (x >= 14 && x <= 49 && y >= 29 && y <= 34) return [190, 245, 255];
        const tray = (y >= 4 && y <= 14) ? 1 : 0;
        const g = (hash2(x, y, seed + 6) - 0.5) * 8;
        if (tray) return [20 + g + (y % 3 === 0 ? 10 : 0), 24 + g, 30 + g];
        return [40 + g, 46 + g, 54 + g];
      });
      return { wall, floor, ceil };
    }
  });
})();
