/* ☆ Level 38 // The Crystal Vault ☆ */
BR.defineLevel({
  id: 38, name: "LEVEL 38 // THE CRYSTAL VAULT",
  fog: [7, [18, 6, 34]], fade: "#f0d8ff", portal: [230, 170, 255], ink: [230, 190, 255],
  flicker: 0.0, speed: 0.8, shimmer: true, size: [15, 15], loops: 9, hum: [150, 0.03, 1.6],
  hint: "RESONANCE · FACETED LIGHT", hazards: ["glass"],
  wall: { type: "organic", a: [90, 40, 150], b: [200, 140, 255] },
  floor: { type: "tiles", a: [60, 30, 100], b: [30, 14, 60], size: 16 },
  ceil: { type: "fungus", a: [40, 20, 70], light: [230, 170, 255] }
});
