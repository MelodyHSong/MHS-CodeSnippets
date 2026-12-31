/* ☆ Level 5 // Terror Hotel ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 5,
    name: "LEVEL 5 // THE GRAND HOTEL",
    fogDist: 6.8,
    fogRGB: [26, 8, 10],
    fadeColor: "#e8c9a0",
    portalRGB: [255, 214, 140],
    ink: [244, 218, 176],
    flickerRate: 0.1,
    walkSpeed: 0.8,
    shimmer: false,
    mapSize: [17, 17],
    loops: 6,
    hum: { freq: 55, gain: 0.04, wobble: 0.3 },
    weatherHint: "ROOM SERVICE · NO GUESTS",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        const g = (hash2(x, y, seed) - 0.5) * 10;
        // Wooden wainscot below, damask wallpaper above
        if (y >= 44) {
          const plank = (x % 16 === 0) ? -26 : 0;
          const grainLine = Math.sin(x * 1.3 + hash2(x >> 2, 0, seed) * 6) * 8;
          const rail = y === 44 || y === 45 ? 30 : 0;
          return [96 + plank + grainLine + rail + g, 56 + plank * 0.6 + grainLine * 0.5 + rail * 0.6, 34 + plank * 0.4 + rail * 0.3];
        }
        const dx = Math.abs((x % 16) - 8);
        const dy = Math.abs((y % 16) - 8);
        const diamond = dx + dy < 5;
        const ring = dx + dy === 6;
        if (diamond) return [150 + g, 112 + g, 58 + g];
        if (ring) return [120 + g, 40 + g, 44 + g];
        return [104 + g, 24 + g, 32 + g];
      });
      const floor = paint((x, y) => {
        const g = (hash2(x, y, seed + 3) - 0.5) * 14;
        const border = (x % 32 < 3 || y % 32 < 3) ? 1 : 0;
        const motif = Math.abs((x % 32) - 16) + Math.abs((y % 32) - 16) < 6 ? 1 : 0;
        if (border) return [150 + g, 112 + g, 50 + g];
        if (motif) return [124 + g, 30 + g, 36 + g];
        return [70 + g, 16 + g, 24 + g];
      });
      const ceil = paint((x, y) => {
        const cx = Math.abs(x - 32);
        const cy = Math.abs(y - 32);
        const g = (hash2(x, y, seed + 5) - 0.5) * 8;
        if (cx < 7 && cy < 7) return [255, 226, 160];
        if (cx < 10 && cy < 10) return [160, 120, 60];
        const molding = (x < 3 || y < 3) ? -22 : 0;
        return [120 + g + molding, 100 + g + molding, 76 + g + molding];
      });
      return { wall, floor, ceil };
    }
  });
})();
