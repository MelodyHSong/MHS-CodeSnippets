/* ☆ Her cottage interior: a cosy procedural room shown while she rests at home ☆ */
(() => {
  "use strict";
  const cv = document.getElementById("interior");
  const ctx = cv.getContext("2d");
  const W = (cv.width = BR.CONFIG.RW);
  const H = (cv.height = BR.CONFIG.RH);

  const FLOOR_Y = Math.round(H * 0.7);
  let target = 0;
  let alpha = 0;
  let t = 0;
  const steam = Array.from({ length: 7 }, (_, i) => ({ p: i / 7 }));
  const zs = Array.from({ length: 3 }, (_, i) => ({ p: i / 3 }));

  const rgba = (c, a) => "rgba(" + (c[0] | 0) + "," + (c[1] | 0) + "," + (c[2] | 0) + "," + a + ")";
  const rect = (x, y, w, h, fill) => { ctx.fillStyle = fill; ctx.fillRect(x, y, w, h); };
  const ell = (x, y, rx, ry, fill, rot) => {
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry, rot || 0, 0, Math.PI * 2); ctx.fillStyle = fill; ctx.fill();
  };

  function skyColors() {
    const hr = new Date().getHours() + new Date().getMinutes() / 60;
    if (hr < 5.5 || hr >= 20.5) return { top: [14, 20, 52], bot: [40, 44, 90], night: true, tint: 0.35 };
    if (hr < 7.5 || hr >= 18.5) return { top: [250, 150, 110], bot: [255, 214, 150], night: false, tint: 0.12 };
    return { top: [110, 176, 246], bot: [208, 236, 255], night: false, tint: 0 };
  }

  function drawRoom() {
    // Back wall (wood panelling) and floor planks
    rect(0, 0, W, FLOOR_Y, "#b98a58");
    for (let x = 0; x < W; x += 18) rect(x, 0, 1, FLOOR_Y, "rgba(70,40,20,0.28)");
    rect(0, FLOOR_Y - 34, W, 3, "#8a5c36");
    rect(0, FLOOR_Y - 31, W, 31, "#a97849");
    rect(0, FLOOR_Y, W, H - FLOOR_Y, "#7e5232");
    for (let y = FLOOR_Y + 6; y < H; y += 9) rect(0, y, W, 1, "rgba(40,20,10,0.3)");
    for (let x = 0; x < W; x += 38) rect(x + ((((x / 38) | 0) % 2) ? 12 : 0), FLOOR_Y, 1, H - FLOOR_Y, "rgba(40,20,10,0.22)");
    rect(0, FLOOR_Y - 3, W, 4, "#5e3a20");
    // Rug
    ell(W * 0.47, H * 0.88, 130, 17, "#b04868");
    ell(W * 0.47, H * 0.88, 112, 13, "#d9748f");
    ell(W * 0.47, H * 0.88, 74, 8, "#f2b6c4");
  }

  function drawWindow() {
    const x = 28;
    const y = 26;
    const w = 78;
    const h = 66;
    const sky = skyColors();
    const g = ctx.createLinearGradient(0, y, 0, y + h);
    g.addColorStop(0, rgba(sky.top, 1));
    g.addColorStop(1, rgba(sky.bot, 1));
    rect(x, y, w, h, g);
    if (sky.night) {
      for (let i = 0; i < 14; i++) rect(x + ((i * 37) % (w - 4)) + 2, y + ((i * 23) % (h - 24)) + 2, 1.5, 1.5, "rgba(255,255,230," + (0.5 + 0.5 * Math.sin(t * 2 + i)) + ")");
      ell(x + w - 20, y + 16, 7, 7, "#f4f0d0");
    } else {
      const cx = x + ((t * 3) % (w + 30)) - 15;
      ell(cx, y + 18, 13, 4.5, "rgba(255,255,255,0.9)");
      ell(cx + 8, y + 15, 9, 4, "rgba(255,255,255,0.9)");
    }
    // distant meadow
    ctx.beginPath();
    ctx.moveTo(x, y + h);
    ctx.quadraticCurveTo(x + w * 0.35, y + h - 24, x + w * 0.7, y + h - 12);
    ctx.lineTo(x + w, y + h - 14);
    ctx.lineTo(x + w, y + h);
    ctx.closePath();
    ctx.fillStyle = sky.night ? "#1c3a2c" : "#6ab255";
    ctx.fill();
    // frame + mullions
    rect(x - 4, y - 4, w + 8, 4, "#7a4e2c"); rect(x - 4, y + h, w + 8, 5, "#7a4e2c");
    rect(x - 4, y - 4, 4, h + 9, "#7a4e2c"); rect(x + w, y - 4, 4, h + 9, "#7a4e2c");
    rect(x + w / 2 - 1.5, y, 3, h, "#7a4e2c"); rect(x, y + h / 2 - 1.5, w, 3, "#7a4e2c");
    // curtains
    ctx.beginPath(); ctx.moveTo(x - 6, y - 6); ctx.quadraticCurveTo(x + 12, y + h / 2, x - 6, y + h + 4); ctx.lineTo(x - 6, y - 6);
    ctx.fillStyle = "#e58aa6"; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + w + 6, y - 6); ctx.quadraticCurveTo(x + w - 12, y + h / 2, x + w + 6, y + h + 4); ctx.lineTo(x + w + 6, y - 6);
    ctx.fill();
    // sill flowers
    for (let i = 0; i < 5; i++) {
      const fx = x + 8 + i * 15;
      rect(fx, y + h - 6, 2, 8, "#3f8a3a");
      ell(fx + 1, y + h - 9, 4, 4, ["#ff7aa2", "#ffd35a", "#fff", "#b58aff", "#ff9a52"][i]);
    }
  }

  function drawFireplace() {
    const x = 262;
    const y = 54;
    const w = 72;
    const h = FLOOR_Y - y;
    rect(x - 8, y - 10, w + 16, 12, "#6e4a30");
    rect(x, y, w, h, "#8e8a86");
    for (let r = 0; r < 7; r++) for (let c = 0; c < 4; c++) rect(x + c * 18 + (r % 2 ? 8 : 0), y + r * 12, 16, 1, "rgba(0,0,0,0.25)");
    rect(x + 12, y + 18, w - 24, h - 18, "#1a0f0a");
    ctx.beginPath(); ctx.arc(x + w / 2, y + 18, (w - 24) / 2, Math.PI, 0); ctx.fillStyle = "#1a0f0a"; ctx.fill();
    rect(x + 16, y + h - 6, w - 32, 6, "#4a2c1a");
    for (let i = 0; i < 6; i++) {
      const fx = x + 20 + i * ((w - 40) / 5);
      const fh = 16 + 10 * Math.sin(t * 9 + i * 2.1) + (i % 2) * 6;
      ctx.beginPath();
      ctx.moveTo(fx - 6, y + h - 6);
      ctx.quadraticCurveTo(fx + Math.sin(t * 7 + i) * 3, y + h - 6 - fh, fx, y + h - 8 - fh);
      ctx.quadraticCurveTo(fx + 3, y + h - 6 - fh * 0.5, fx + 6, y + h - 6);
      ctx.fillStyle = i % 2 ? "#ff9a2e" : "#ff6a1e";
      ctx.fill();
      ell(fx, y + h - 12, 3, fh * 0.28, "#ffe27a");
    }
    // mantle items
    ell(x + 14, y - 14, 5, 5, "#ffd35a"); rect(x + 32, y - 24, 5, 14, "#e58aa6"); ell(x + 56, y - 15, 5, 6, "#8ad0ff");
  }

  function drawBed() {
    const x = 104;
    const y = FLOOR_Y - 46;
    rect(x - 8, y - 22, 12, 72, "#7a4e2c");            // headboard
    rect(x + 118, y + 2, 10, 48, "#7a4e2c");           // footboard
    rect(x, y + 20, 124, 26, "#e8d6c0");               // mattress
    ell(x + 22, y + 16, 21, 8, "#fff4f4");             // pillow
    // she sleeps with her head on the pillow
    const breath = Math.sin(t * 1.6) * 0.8;
    ell(x + 22, y + 11 + breath * 0.3, 11, 10, "#ffe3d0");
    ctx.beginPath(); ctx.arc(x + 22, y + 9, 12, Math.PI * 0.95, Math.PI * 2.05); ctx.fillStyle = "#9a7bd6"; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + 10, y + 3); ctx.lineTo(x + 12, y - 9); ctx.lineTo(x + 19, y); ctx.fillStyle = "#9a7bd6"; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + 34, y + 3); ctx.lineTo(x + 32, y - 9 + (Math.sin(t * 0.9) > 0.9 ? 2 : 0)); ctx.lineTo(x + 25, y); ctx.fill();
    ctx.strokeStyle = "#5a3a4a"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(x + 17, y + 11, 2.4, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.arc(x + 27, y + 11, 2.4, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
    ell(x + 22, y + 16, 1.6, 1, "#f08aa0");
    // quilt
    ctx.beginPath();
    ctx.moveTo(x + 22, y + 22);
    ctx.quadraticCurveTo(x + 62, y + 14 + breath, x + 120, y + 24);
    ctx.lineTo(x + 120, y + 48);
    ctx.lineTo(x + 22, y + 48);
    ctx.closePath();
    ctx.fillStyle = "#f08aa8"; ctx.fill();
    for (let i = 0; i < 6; i++) for (let j = 0; j < 2; j++) rect(x + 30 + i * 15, y + 28 + j * 9, 7, 7, ((i + j) % 2) ? "#ffd0dc" : "#d96a90");
    // tail swishing over the footboard
    ctx.strokeStyle = "#9a7bd6"; ctx.lineWidth = 5; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x + 118, y + 30);
    ctx.quadraticCurveTo(x + 140, y + 20 + Math.sin(t * 1.5) * 6, x + 136, y + 4 + Math.sin(t * 1.5 + 1) * 5); ctx.stroke();
    ctx.lineCap = "butt";
    // floating Zzz
    ctx.font = "bold 12px monospace";
    for (const z of zs) {
      z.p = (z.p + 0.0035) % 1;
      ctx.fillStyle = "rgba(255,255,255," + (1 - z.p) * 0.85 + ")";
      ctx.fillText("z", x + 40 + z.p * 28 + Math.sin(z.p * 8) * 3, y - 6 - z.p * 36);
    }
  }

  function drawTable() {
    const x = 18;
    const y = FLOOR_Y - 30;
    rect(x, y, 56, 5, "#8a5c36");
    rect(x + 4, y + 5, 4, 30, "#6e4a30"); rect(x + 48, y + 5, 4, 30, "#6e4a30");
    rect(x + 14, y - 12, 16, 12, "#f4f0e8");              // cup
    rect(x + 14, y - 13, 16, 2, "#c9a384");
    ell(x + 44, y - 4, 7, 4, "#e58aa6");                 // saucer / treat
    for (const s of steam) {
      s.p = (s.p + 0.004) % 1;
      ctx.fillStyle = "rgba(255,255,255," + (0.5 * (1 - s.p)) + ")";
      ctx.beginPath();
      ctx.arc(x + 22 + Math.sin(s.p * 9 + t) * 3, y - 16 - s.p * 30, 2 + s.p * 3, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawShelf() {
    const x = 124;
    const y = 44;
    rect(x, y, 112, 4, "#6e4a30");
    rect(x + 6, y + 4, 4, 6, "#5a3a22"); rect(x + 102, y + 4, 4, 6, "#5a3a22");
    const items = (BR.collect && BR.collect.data && BR.collect.data.items) || [];
    const last = items.slice(-5);
    for (let i = 0; i < 5; i++) {
      const it = last[i];
      const c = it && it.color ? it.color : [180 + i * 10, 150, 120];
      const sx = x + 14 + i * 19;
      if (it) {
        ell(sx, y - 7, 6, 7, rgba(c, 1));
        ell(sx - 2, y - 9, 2, 2.5, "rgba(255,255,255,0.55)");
      } else {
        rect(sx - 5, y - 11, 10, 11, "#d9c7a8");
      }
    }
  }

  function drawPlant() {
    const x = 236;
    const y = FLOOR_Y - 8;
    rect(x - 8, y - 12, 16, 16, "#a8573a");
    for (let i = 0; i < 6; i++) {
      const a = -Math.PI / 2 + (i - 2.5) * 0.4 + Math.sin(t * 1.2 + i) * 0.04;
      ctx.strokeStyle = i % 2 ? "#3f9a3f" : "#58b04c"; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(x, y - 12);
      ctx.quadraticCurveTo(x + Math.cos(a) * 14, y - 12 + Math.sin(a) * 18, x + Math.cos(a) * 20, y - 12 + Math.sin(a) * 30);
      ctx.stroke();
    }
  }

  function drawLight() {
    // warm hearth glow and a soft vignette
    const flick = 0.85 + 0.15 * Math.sin(t * 8) * Math.sin(t * 3.1);
    const g = ctx.createRadialGradient(298, FLOOR_Y - 14, 6, 298, FLOOR_Y - 14, 230);
    g.addColorStop(0, "rgba(255,170,70," + 0.34 * flick + ")");
    g.addColorStop(1, "rgba(255,170,70,0)");
    rect(0, 0, W, H, g);
    const sky = skyColors();
    if (sky.tint) rect(0, 0, W, H, "rgba(20,24,70," + sky.tint + ")");
    const v = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.95);
    v.addColorStop(0, "rgba(0,0,0,0)");
    v.addColorStop(1, "rgba(20,8,4,0.5)");
    rect(0, 0, W, H, v);
  }

  function show() { target = 1; }
  function hide(instant) {
    target = 0;
    if (instant) { alpha = 0; cv.style.opacity = 0; }
  }

  function draw(dt) {
    t += dt;
    alpha += (target - alpha) * Math.min(1, dt * 2.4);
    if (Math.abs(target - alpha) < 0.01) alpha = target;
    cv.style.opacity = alpha.toFixed(3);
    if (alpha <= 0) return;
    drawRoom();
    drawWindow();
    drawShelf();
    drawFireplace();
    drawTable();
    drawPlant();
    drawBed();
    drawLight();
  }

  BR.interior = { show, hide, draw, isShown: () => alpha > 0.9, isHidden: () => alpha < 0.05 };
})();
