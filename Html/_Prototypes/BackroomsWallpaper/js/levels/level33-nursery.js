/* ☆ Level 33 // The Nursery ☆ */
BR.defineLevel({
  id: 33, name: "LEVEL 33 // THE NURSERY",
  fog: [8, [90, 86, 70]], fade: "#fff0e0", portal: [255, 235, 200], ink: [255, 240, 220],
  flicker: 0.05, speed: 0.85, size: [15, 13], loops: 8, hum: [90, 0.03, 0.4],
  hint: "LULLABY · SOFT TOYS",
  wall: { type: "stripes", a: [255, 226, 170], b: [255, 200, 200], w: 6, grain: 6, board: true },
  floor: { type: "carpet", a: [200, 230, 210], grain: 14 },
  ceil: { type: "panels", a: [240, 226, 210], light: [255, 250, 235] }
});
