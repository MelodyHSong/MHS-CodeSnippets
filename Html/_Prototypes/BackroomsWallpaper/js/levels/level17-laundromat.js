/* ☆ Level 17 // The Laundromat ☆ */
BR.defineLevel({
  id: 17, name: "LEVEL 17 // THE LAUNDROMAT",
  fog: [9, [60, 76, 80]], fade: "#eefcfc", portal: [230, 255, 255], ink: [220, 244, 244],
  flicker: 0.12, speed: 0.95, size: [15, 13], loops: 7, hum: [75, 0.05, 1.0],
  hint: "SPIN CYCLE · LINT IN THE AIR", hazards: ["water"],
  wall: { type: "tiles", a: [200, 226, 224], b: [150, 180, 180], size: 8, board: true },
  floor: { type: "checker", a: [220, 230, 235], b: [150, 170, 180], size: 16 },
  ceil: { type: "panels", a: [210, 224, 226], light: [255, 255, 255] }
});
