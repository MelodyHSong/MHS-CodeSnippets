/* ☆ Level 34 // The Void Studio ☆ */
BR.defineLevel({
  id: 34, name: "LEVEL 34 // THE VOID STUDIO",
  fog: [9, [0, 0, 0]], fade: "#ffffff", portal: [255, 255, 255], ink: [255, 255, 255],
  flicker: 0.0, speed: 1.0, size: [17, 17], loops: 14, hum: [30, 0.03, 0.1],
  hint: "SILENCE · FLAT LIGHT", hazards: ["pit"],
  wall: { type: "checker", a: [240, 240, 240], b: [20, 20, 20], size: 16, grain: 4 },
  floor: { type: "checker", a: [230, 230, 230], b: [16, 16, 16], size: 32, grain: 4 },
  ceil: { type: "dark", a: [8, 8, 10], light: [255, 255, 255] }
});
