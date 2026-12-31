/* ☆ Level 16 // The Boiler Room ☆ */
BR.defineLevel({
  id: 16, name: "LEVEL 16 // THE BOILER ROOM",
  fog: [6, [34, 12, 8]], fade: "#f4c8a0", portal: [255, 170, 100], ink: [255, 200, 160],
  flicker: 0.3, speed: 0.85, size: [15, 15], loops: 9, hum: [40, 0.08, 1.4],
  hint: "TEMPERATURE CRITICAL · PIPES KNOCKING", hazards: ["steam", "fire"],
  wall: { type: "corrugated", a: [110, 70, 52], depth: 18 },
  floor: { type: "grate", a: [50, 44, 42] },
  ceil: { type: "beams", a: [58, 44, 40], light: [255, 130, 70] }
});
