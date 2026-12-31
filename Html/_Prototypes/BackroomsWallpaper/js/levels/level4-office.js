/* ☆ Level 4 // The Office Park ☆ */
(() => {
  const { hash2, paint } = BR;
  BR.registerLevel({
    id: 4,
    name: "LEVEL 4 // THE OFFICE PARK",
    fogDist: 8.0,
    fogRGB: [34, 38, 44],
    fadeColor: "#e4e6ea",
    portalRGB: [235, 240, 255],
    ink: [226, 230, 238],
    flickerRate: 0.18,
    walkSpeed: 0.94,
    shimmer: false,
    mapSize: [17, 15],
    loops: 10,
    hum: { freq: 120, gain: 0.035, wobble: 0.6 },
    weatherHint: "AC IDLE · STALE COFFEE",
    buildTextures(seed) {
      const wall = paint((x, y) => {
        // Fabric cubicle partition with a darker rail and a pinned-note panel
        const weave = ((x + y) % 2 === 0 ? 5 : -5) + (hash2(x, y, seed) - 0.5) * 10;
        if (y < 6) return [92 + weave * 0.4, 96 + weave * 0.4, 104 + weave * 0.4];
        if (y > 58) return [60, 62, 68];
        const note = x >= 26 && x <= 37 && y >= 20 && y <= 33;
        if (note) {
          const edge = x === 26 || x === 37 || y === 20 || y === 33;
          return edge ? [150, 140, 90] : [232, 224, 150 + (hash2(x, y, seed + 2) - 0.5) * 14];
        }
        return [138 + weave, 142 + weave, 150 + weave];
      });
      const floor = paint((x, y) => {
        const n = (hash2(x, y, seed + 4) - 0.5) * 16;
        const seam = (x % 32 === 0 || y % 32 === 0) ? -14 : 0;
        return [58 + n + seam, 70 + n + seam, 92 + n + seam];
      });
      const ceil = paint((x, y) => {
        const panel = x % 32 < 31 && y % 32 < 31;
        if (x >= 8 && x <= 55 && y >= 24 && y <= 39) {
          const slat = (x - 8) % 12 === 0 ? -30 : 0;
          return [244 + slat, 246 + slat, 240 + slat];
        }
        if (!panel) return [90, 92, 96];
        const cg = (hash2(x, y, seed + 6) - 0.5) * 12;
        return [190 + cg, 192 + cg, 192 + cg];
      });
      return { wall, floor, ceil };
    }
  });
})();
