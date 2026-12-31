/* ☆ Level 29 // The Neon Arcade ☆ */
BR.defineLevel({
  id: 29, name: "LEVEL 29 // THE NEON ARCADE",
  fog: [7, [6, 2, 16]], fade: "#f4d0ff", portal: [255, 60, 220], ink: [255, 150, 255],
  flicker: 0.2, speed: 0.95, size: [17, 15], loops: 10, hum: [140, 0.04, 2.4],
  hint: "INSERT COIN · 8-BIT CHIPTUNES", hazards: ["wire"],
  wall: { type: "panels", a: [18, 14, 34], b: [200, 40, 220] },
  floor: { type: "checker", a: [20, 16, 40], b: [10, 10, 24], size: 16 },
  ceil: { type: "stars", a: [10, 8, 22], light: [120, 255, 255] }
});
