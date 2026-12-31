/* ☆ Level 11 // The Subway Station ☆ */
BR.defineLevel({
  id: 11, name: "LEVEL 11 // THE SUBWAY STATION",
  fog: [8.5, [30, 34, 32]], fade: "#e4ece6", portal: [210, 255, 230], ink: [225, 238, 230],
  flicker: 0.2, speed: 1.0, size: [17, 13], loops: 8, hum: [70, 0.05, 0.3],
  hint: "NEXT TRAIN: NEVER", hazards: ["wire"],
  wall: { type: "tiles", a: [220, 224, 214], b: [120, 128, 120], size: 16, board: true },
  floor: { type: "checker", a: [150, 150, 140], b: [110, 110, 104], size: 16 },
  ceil: { type: "panels", a: [150, 155, 150], light: [230, 245, 255] }
});
