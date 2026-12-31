/* ☆ Level 36 // The Observatory ☆ */
BR.defineLevel({
  id: 36, name: "LEVEL 36 // THE OBSERVATORY",
  fog: [8, [4, 6, 20]], fade: "#d0d8ff", portal: [190, 210, 255], ink: [190, 210, 255],
  flicker: 0.0, speed: 0.85, size: [15, 15], loops: 8, hum: [44, 0.04, 0.2],
  hint: "CLEAR SKY · COLD LENS", hazards: ["pit"],
  wall: { type: "panels", a: [34, 44, 86], b: [18, 22, 50] },
  floor: { type: "checker", a: [40, 50, 90], b: [24, 30, 64], size: 16 },
  ceil: { type: "stars", a: [6, 8, 26], light: [255, 250, 230] }
});
