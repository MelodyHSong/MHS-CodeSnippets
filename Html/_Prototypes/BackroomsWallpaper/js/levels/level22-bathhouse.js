/* ☆ Level 22 // The Bathhouse ☆ */
BR.defineLevel({
  id: 22, name: "LEVEL 22 // THE BATHHOUSE",
  fog: [7, [90, 84, 76]], fade: "#fff0dc", portal: [255, 240, 210], ink: [255, 236, 206],
  flicker: 0.0, speed: 0.8, shimmer: true, size: [15, 15], loops: 8, hum: [80, 0.03, 1.5],
  hint: "STEAM · WARM STONE", hazards: ["water", "steam"],
  wall: { type: "tiles", a: [214, 196, 166], b: [160, 140, 110], size: 8 },
  floor: { type: "tiles", a: [160, 150, 134], b: [110, 100, 88], size: 16 },
  ceil: { type: "panels", a: [190, 176, 150], light: [255, 244, 214] }
});
