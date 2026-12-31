/* ☆ Level 24 // The Basement ☆ */
BR.defineLevel({
  id: 24, name: "LEVEL 24 // THE BASEMENT",
  fog: [6, [12, 12, 12]], fade: "#d8d8d0", portal: [255, 240, 170], ink: [210, 210, 200],
  flicker: 0.3, speed: 0.85, size: [15, 15], loops: 7, hum: [46, 0.06, 0.9],
  hint: "DRIPPING · MILDEW", hazards: ["water", "wire"],
  wall: { type: "cinder", a: [130, 130, 126], b: [90, 90, 86] },
  floor: { type: "plain", a: [64, 64, 62], grain: 18 },
  ceil: { type: "beams", a: [60, 56, 52], light: [255, 240, 170] }
});
