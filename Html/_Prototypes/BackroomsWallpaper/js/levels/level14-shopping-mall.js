/* ☆ Level 14 // The Shopping Mall ☆ */
BR.defineLevel({
  id: 14, name: "LEVEL 14 // THE SHOPPING MALL",
  fog: [10, [70, 64, 52]], fade: "#faf0d8", portal: [255, 250, 220], ink: [250, 238, 212],
  flicker: 0.04, speed: 1.0, size: [19, 15], loops: 12, hum: [88, 0.03, 0.4],
  hint: "MUZAK LOOP · CLOSED FOR INVENTORY", hazards: ["glass"],
  wall: { type: "panels", a: [222, 208, 180], b: [150, 136, 110], board: true },
  floor: { type: "tiles", a: [196, 176, 150], b: [150, 130, 104], size: 32 },
  ceil: { type: "skylight", a: [190, 180, 160], b: [120, 112, 98], light: [255, 252, 235] }
});
