/* ☆ Level 30 // The Catacombs ☆ */
BR.defineLevel({
  id: 30, name: "LEVEL 30 // THE CATACOMBS",
  fog: [5.5, [10, 8, 6]], fade: "#e8e0c8", portal: [255, 240, 190], ink: [235, 225, 190],
  flicker: 0.15, speed: 0.75, size: [17, 17], loops: 8, hum: [30, 0.07, 0.7],
  hint: "COLD STONE · OLD DUST", hazards: ["pit"],
  wall: { type: "bricks", a: [170, 158, 128], b: [100, 92, 72], size: 8 },
  floor: { type: "dirt", a: [80, 70, 52], b: [60, 52, 40] },
  ceil: { type: "dark", a: [40, 36, 28], light: [255, 220, 150] }
});
