/* ☆ Level 27 // The Snow Station ☆ */
BR.defineLevel({
  id: 27, name: "LEVEL 27 // THE SNOW STATION",
  fog: [8, [170, 186, 204]], fade: "#f0f8ff", portal: [200, 255, 255], ink: [235, 245, 255],
  flicker: 0.05, speed: 0.8, size: [17, 15], loops: 9, hum: [34, 0.05, 0.5],
  hint: "-14°C · WIND ON THE GLASS", hazards: ["ice"],
  wall: { type: "panels", a: [200, 214, 226], b: [130, 150, 170] },
  floor: { type: "plain", a: [190, 200, 214], grain: 10 },
  ceil: { type: "beams", a: [150, 164, 180], light: [240, 250, 255] }
});
