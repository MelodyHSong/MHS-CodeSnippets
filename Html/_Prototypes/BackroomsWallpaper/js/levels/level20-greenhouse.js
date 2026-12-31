/* ☆ Level 20 // The Greenhouse ☆ */
BR.defineLevel({
  id: 20, name: "LEVEL 20 // THE GREENHOUSE",
  fog: [9, [20, 44, 24]], fade: "#e0f8e0", portal: [220, 255, 200], ink: [215, 245, 215],
  flicker: 0.0, speed: 0.85, size: [17, 15], loops: 10, hum: [64, 0.03, 0.8],
  hint: "WARM MIST · SOMETHING IN BLOOM", hazards: ["acid"],
  wall: { type: "tiles", a: [150, 200, 160], b: [70, 110, 80], size: 16, variance: 8 },
  floor: { type: "dirt", a: [70, 52, 34], b: [50, 80, 40] },
  ceil: { type: "skylight", a: [120, 170, 130], b: [70, 110, 80], light: [240, 255, 230] }
});
