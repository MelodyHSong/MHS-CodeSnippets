/* ☆ Level 35 // The Tape Archive ☆ */
BR.defineLevel({
  id: 35, name: "LEVEL 35 // THE TAPE ARCHIVE",
  fog: [7, [18, 20, 24]], fade: "#dfe3e8", portal: [200, 230, 255], ink: [215, 222, 232],
  flicker: 0.1, speed: 0.9, size: [17, 15], loops: 8, hum: [100, 0.04, 0.3],
  hint: "REELS SPINNING · INDEX MISSING",
  wall: { type: "lockers", a: [120, 124, 130], b: [60, 62, 66] },
  floor: { type: "tiles", a: [90, 92, 96], b: [60, 62, 66], size: 16 },
  ceil: { type: "panels", a: [100, 108, 116], light: [210, 235, 255] }
});
