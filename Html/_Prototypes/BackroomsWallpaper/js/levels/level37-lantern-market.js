/* ☆ Level 37 // The Lantern Market ☆ */
BR.defineLevel({
  id: 37, name: "LEVEL 37 // THE LANTERN MARKET",
  fog: [6.5, [30, 14, 6]], fade: "#ffd8a0", portal: [255, 190, 90], ink: [255, 214, 170],
  flicker: 0.25, speed: 0.85, size: [17, 15], loops: 12, hum: [72, 0.04, 1.2],
  hint: "WOOD SMOKE · PAPER LANTERNS", hazards: ["fire"],
  wall: { type: "bricks", a: [150, 90, 60], b: [70, 40, 30], size: 8 },
  floor: { type: "planks", a: [110, 80, 56], b: [60, 40, 28] },
  ceil: { type: "beams", a: [90, 56, 36], light: [255, 170, 80] }
});
