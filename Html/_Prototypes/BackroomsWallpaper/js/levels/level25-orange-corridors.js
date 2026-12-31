/* ☆ Level 25 // The Orange Corridors ☆ */
BR.defineLevel({
  id: 25, name: "LEVEL 25 // THE ORANGE CORRIDORS",
  fog: [8, [70, 34, 10]], fade: "#ffd9a8", portal: [255, 240, 200], ink: [255, 226, 190],
  flicker: 0.1, speed: 0.95, size: [17, 15], loops: 8, hum: [66, 0.05, 0.3],
  hint: "WARM · VERY WARM",
  wall: { type: "plain", a: [220, 120, 40], board: true, trim: true },
  floor: { type: "carpet", a: [170, 80, 30], grain: 18 },
  ceil: { type: "panels", a: [230, 150, 80], light: [255, 240, 200] }
});
