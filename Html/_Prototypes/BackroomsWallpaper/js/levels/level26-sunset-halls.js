/* ☆ Level 26 // The Sunset Halls ☆ */
BR.defineLevel({
  id: 26, name: "LEVEL 26 // THE SUNSET HALLS",
  fog: [11, [180, 120, 150]], fade: "#ffd8e8", portal: [255, 255, 200], ink: [255, 222, 232],
  flicker: 0.0, speed: 0.9, shimmer: true, size: [19, 15], loops: 12, hum: [120, 0.02, 0.2],
  hint: "NOSTALGIA · DREAM LOGIC",
  wall: { type: "stripes", a: [240, 150, 170], b: [190, 130, 200], w: 8, grain: 8 },
  floor: { type: "checker", a: [255, 200, 200], b: [210, 170, 220], size: 16 },
  ceil: { type: "sky", a: [255, 180, 150], b: [150, 120, 200] }
});
