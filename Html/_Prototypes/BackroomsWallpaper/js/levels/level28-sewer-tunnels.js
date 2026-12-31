/* ☆ Level 28 // The Sewer Tunnels ☆ */
BR.defineLevel({
  id: 28, name: "LEVEL 28 // THE SEWER TUNNELS",
  fog: [6, [8, 20, 12]], fade: "#d0e8c8", portal: [200, 255, 170], ink: [190, 230, 180],
  flicker: 0.1, speed: 0.8, shimmer: true, size: [17, 15], loops: 10, hum: [40, 0.06, 1.0],
  hint: "SLOW CURRENT · GREEN LIGHT", hazards: ["acid", "pit"],
  wall: { type: "bricks", a: [70, 92, 62], b: [34, 46, 34], size: 8 },
  floor: { type: "plain", a: [40, 70, 60], grain: 14 },
  ceil: { type: "dark", a: [30, 44, 34], light: [200, 255, 170] }
});
