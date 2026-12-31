/* ☆ Level 21 // The Warehouse ☆ */
BR.defineLevel({
  id: 21, name: "LEVEL 21 // THE WAREHOUSE",
  fog: [9, [14, 16, 18]], fade: "#dde2e6", portal: [255, 244, 200], ink: [220, 226, 232],
  flicker: 0.25, speed: 1.0, size: [19, 17], loops: 14, hum: [52, 0.05, 0.4],
  hint: "FORKLIFT BEEPS · NO SHIFT TODAY", hazards: ["pit"],
  wall: { type: "corrugated", a: [96, 104, 112], depth: 12 },
  floor: { type: "plain", a: [84, 84, 80], grain: 16 },
  ceil: { type: "beams", a: [50, 54, 60], light: [255, 244, 200] }
});
