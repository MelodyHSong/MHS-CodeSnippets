/* ☆ Level 31 // The Clockwork Halls ☆ */
BR.defineLevel({
  id: 31, name: "LEVEL 31 // THE CLOCKWORK HALLS",
  fog: [6.5, [26, 16, 6]], fade: "#f6e0a8", portal: [255, 210, 110], ink: [255, 220, 150],
  flicker: 0.1, speed: 0.85, size: [15, 15], loops: 9, hum: [58, 0.06, 2.0],
  hint: "TICKING · BRASS GEARS", hazards: ["steam", "pit"],
  wall: { type: "panels", a: [150, 110, 50], b: [70, 50, 20], vents: true },
  floor: { type: "grate", a: [60, 44, 24] },
  ceil: { type: "beams", a: [90, 64, 30], light: [255, 200, 100] }
});
