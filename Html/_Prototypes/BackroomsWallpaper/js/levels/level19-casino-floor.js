/* ☆ Level 19 // The Casino Floor ☆ */
BR.defineLevel({
  id: 19, name: "LEVEL 19 // THE CASINO FLOOR",
  fog: [7, [14, 6, 20]], fade: "#fff0c0", portal: [255, 225, 120], ink: [255, 230, 150],
  flicker: 0.2, speed: 0.85, size: [19, 15], loops: 12, hum: [95, 0.04, 1.8],
  hint: "SLOTS CHIMING · NO WINDOWS", hazards: ["glass"],
  wall: { type: "diamond", a: [10, 90, 60], b: [200, 170, 70], grain: 8 },
  floor: { type: "carpet", a: [90, 24, 110], grain: 26 },
  ceil: { type: "stars", a: [14, 10, 18], light: [255, 220, 120] }
});
