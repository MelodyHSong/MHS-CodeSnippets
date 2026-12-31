/* ☆ Level 32 // The Aquarium ☆ */
BR.defineLevel({
  id: 32, name: "LEVEL 32 // THE AQUARIUM",
  fog: [7.5, [4, 26, 50]], fade: "#d0f0ff", portal: [160, 240, 255], ink: [190, 235, 255],
  flicker: 0.0, speed: 0.8, shimmer: true, size: [17, 15], loops: 10, hum: [60, 0.04, 2.6],
  hint: "BUBBLES · BLUE LIGHT", hazards: ["water"],
  wall: { type: "organic", a: [20, 70, 120], b: [40, 140, 170] },
  floor: { type: "tiles", a: [40, 100, 140], b: [20, 60, 100], size: 16 },
  ceil: { type: "skylight", a: [30, 90, 130], b: [20, 60, 100], light: [160, 230, 255] }
});
