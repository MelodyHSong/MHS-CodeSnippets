/* ☆ Level 23 // The Attic ☆ */
BR.defineLevel({
  id: 23, name: "LEVEL 23 // THE ATTIC",
  fog: [5.5, [28, 20, 12]], fade: "#f0dcc0", portal: [255, 226, 170], ink: [240, 218, 180],
  flicker: 0.15, speed: 0.8, size: [15, 13], loops: 6, hum: [36, 0.05, 0.6],
  hint: "CREAKING BEAMS · SUNLIGHT SLATS", hazards: ["pit"],
  wall: { type: "stripes", a: [120, 92, 60], b: [104, 78, 50], w: 4, grain: 16 },
  floor: { type: "planks", a: [96, 72, 48], b: [60, 44, 30] },
  ceil: { type: "beams", a: [84, 62, 40], light: [255, 226, 170] }
});
