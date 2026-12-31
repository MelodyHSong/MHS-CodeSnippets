/* ☆ Level 39 // The Gilded Atrium ☆ */
BR.defineLevel({
  id: 39, name: "LEVEL 39 // THE GILDED ATRIUM",
  fog: [11, [120, 108, 70]], fade: "#fff6d0", portal: [255, 240, 170], ink: [255, 246, 210],
  flicker: 0.0, speed: 0.95, size: [19, 19], loops: 16, hum: [85, 0.03, 0.3],
  hint: "MARBLE ECHOES · POLISHED BRASS",
  wall: { type: "diamond", a: [210, 190, 120], b: [250, 235, 180], grain: 6 },
  floor: { type: "checker", a: [240, 236, 220], b: [170, 150, 100], size: 32, grain: 6 },
  ceil: { type: "skylight", a: [230, 215, 160], b: [170, 150, 100], light: [255, 252, 235] }
});
