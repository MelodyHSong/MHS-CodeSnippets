/* ☆ Level 13 // The School Hallway ☆ */
BR.defineLevel({
  id: 13, name: "LEVEL 13 // THE SCHOOL HALLWAY",
  fog: [8, [36, 36, 28]], fade: "#e8e4cc", portal: [255, 250, 190], ink: [232, 228, 200],
  flicker: 0.15, speed: 0.95, size: [17, 13], loops: 8, hum: [60, 0.045, 0.3],
  hint: "BELL OVERDUE · WAXED FLOORS",
  wall: { type: "lockers", a: [56, 98, 150], b: [30, 50, 80] },
  floor: { type: "checker", a: [190, 185, 160], b: [140, 135, 112], size: 16 },
  ceil: { type: "panels", a: [180, 176, 150], light: [255, 252, 224] }
});
