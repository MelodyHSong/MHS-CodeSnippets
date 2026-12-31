/* ☆ Level 12 // The Hospital Wing ☆ */
BR.defineLevel({
  id: 12, name: "LEVEL 12 // THE HOSPITAL WING",
  fog: [9, [40, 52, 46]], fade: "#eefaf2", portal: [220, 255, 235], ink: [225, 245, 232],
  flicker: 0.1, speed: 0.9, size: [15, 17], loops: 7, hum: [100, 0.04, 0.2],
  hint: "ANTISEPTIC · DISTANT BEEPING",
  wall: { type: "plain", a: [196, 214, 200], board: true, trim: true },
  floor: { type: "tiles", a: [170, 190, 180], b: [130, 150, 140], size: 16 },
  ceil: { type: "panels", a: [200, 210, 204], light: [255, 255, 255] }
});
