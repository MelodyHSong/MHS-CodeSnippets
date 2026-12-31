/* ☆ Level 10 // The Parking Garage ☆ */
BR.defineLevel({
  id: 10, name: "LEVEL 10 // THE PARKING GARAGE",
  fog: [8, [18, 18, 20]], fade: "#d8d8d0", portal: [255, 240, 170], ink: [225, 225, 215],
  flicker: 0.3, speed: 0.95, size: [15, 15], loops: 8, hum: [48, 0.05, 0.5],
  hint: "ENGINE TICKING · OIL ON CONCRETE", hazards: ["pit"],
  wall: { type: "panels", a: [112, 112, 108], b: [66, 66, 64], board: true },
  floor: { type: "plain", a: [70, 70, 72], grain: 18 },
  ceil: { type: "beams", a: [80, 80, 78], light: [235, 235, 210] }
});
