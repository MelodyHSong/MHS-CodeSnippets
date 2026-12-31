/* ☆ Level 18 // The Movie Theater ☆ */
BR.defineLevel({
  id: 18, name: "LEVEL 18 // THE MOVIE THEATER",
  fog: [6, [8, 2, 4]], fade: "#2a0a10", portal: [255, 200, 150], ink: [245, 210, 190],
  flicker: 0.05, speed: 0.8, size: [17, 15], loops: 6, hum: [55, 0.05, 0.3],
  hint: "PROJECTOR WHIRR · STICKY FLOORS",
  wall: { type: "diamond", a: [60, 10, 18], b: [110, 40, 40], grain: 8 },
  floor: { type: "carpet", a: [72, 14, 24], grain: 20 },
  ceil: { type: "dark", a: [22, 16, 16], light: [255, 200, 150] }
});
