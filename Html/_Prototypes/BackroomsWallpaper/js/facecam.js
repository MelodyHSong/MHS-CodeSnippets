/* ☆ Face cam: a procedurally drawn cat girl who reacts to what happens ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const cv = document.getElementById("facecam");
  const ctx = cv.getContext("2d");
  const capEl = document.getElementById("face-caption");
  const W = (cv.width = 128);
  const H = (cv.height = 128);

  const IDLE = [
    "just a little further...", "these walls all look the same~", "nya?", "is that the exit?", "my paws are tired",
    "smells like carpet", "hmm, left or right...", "i can hear the lights humming", "wanderin' along~",
    "i'll find it eventually", "lalala~", "so many corridors"
  ];

  const HOME_IDLE = [
    "the breeze is lovely~", "look at all the flowers!", "no more yellow...", "purr purr~", "sunshine feels so nice",
    "I love it here", "a butterfly!", "home sweet home", "i could stay forever"
  ];

  let mood = "neutral";
  let moodTimer = 0;
  let caption = "";
  let capTimer = 0;
  let blink = 0;
  let nextBlink = 2;
  let earTwitch = 0;
  let nextEar = 4;
  let idleTimer = 6;
  let look = 0;
  let lastAngle = 0;
  let t = 0;

  function setMood(name, secs, cap) {
    mood = name;
    moodTimer = secs || 3;
    if (cap) say(cap, Math.max(2.4, secs || 3));
  }

  function say(text, secs) {
    caption = text;
    capTimer = secs || 3;
    capEl.textContent = text;
    capEl.style.opacity = 1;
    if (BR.hud && BR.hud.pushSay) BR.hud.pushSay(text);
  }

  const rgb = (c, a) => "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + (a === undefined ? 1 : a) + ")";

  function ellipse(x, y, rx, ry, fill, rot) {
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, rot || 0, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();
  }

  function tri(ax, ay, bx, by, cx, cy, fill) {
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.lineTo(bx, by);
    ctx.lineTo(cx, cy);
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
  }

  function eye(cx, cy, open, lookX, m) {
    if (m === "dead") {
      ctx.strokeStyle = "#4a2a3a";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(cx - 6, cy - 6); ctx.lineTo(cx + 6, cy + 6);
      ctx.moveTo(cx + 6, cy - 6); ctx.lineTo(cx - 6, cy + 6);
      ctx.stroke();
      return;
    }
    if (m === "noclip") {
      ctx.strokeStyle = "#ffb347";
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (let a = 0; a < 12; a += 0.4) {
        const r = a * 0.75;
        const x = cx + Math.cos(a + t * 8) * r;
        const y = cy + Math.sin(a + t * 8) * r;
        if (a === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      return;
    }
    if (m === "happy") {
      ctx.strokeStyle = "#4a2a3a";
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.arc(cx, cy + 3, 6, Math.PI * 1.1, Math.PI * 1.9);
      ctx.stroke();
      return;
    }
    const sleepy = m === "sleepy";
    const big = m === "shocked" ? 1.25 : m === "excited" ? 1.12 : 1;
    const o = open * (sleepy ? 0.45 : 1);
    if (o < 0.12) {
      ctx.strokeStyle = "#4a2a3a";
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(cx - 6, cy + 1); ctx.lineTo(cx + 6, cy + 1);
      ctx.stroke();
      return;
    }
    ellipse(cx, cy, 7.5 * big, 9 * o * big, "#fffaf0");
    ellipse(cx + lookX * 2.6, cy + 0.5, 5.6 * big, 7.6 * o * big, "#f2a93b");
    ellipse(cx + lookX * 2.6, cy + 0.5, (m === "shocked" ? 1.4 : 2.4), 5.8 * o * big, "#2a1a24");
    ellipse(cx + lookX * 2.6 - 2, cy - 2.5 * o, 1.9, 1.9, "#ffffff");
    if (m === "excited") ellipse(cx + lookX * 2.6 + 2, cy + 2, 1.1, 1.1, "#ffffff");
    if (sleepy) {
      ctx.fillStyle = "#e9b7c3";
      ctx.fillRect(cx - 8, cy - 10, 16, 5);
    }
  }

  function mouth(m) {
    ctx.strokeStyle = "#8a4458";
    ctx.fillStyle = "#c2566f";
    ctx.lineWidth = 1.8;
    const x = 64, y = 85;
    ctx.beginPath();
    if (m === "shocked") { ctx.ellipse(x, y + 2, 3.4, 4.4, 0, 0, Math.PI * 2); ctx.fill(); return; }
    if (m === "dead") { ctx.moveTo(x - 5, y + 3); ctx.lineTo(x + 5, y + 3); ctx.stroke(); return; }
    if (m === "excited" || m === "happy") {
      ctx.moveTo(x - 7, y - 1);
      ctx.quadraticCurveTo(x, y + 9, x + 7, y - 1);
      ctx.closePath();
      ctx.fill();
      return;
    }
    if (m === "curious") { ctx.arc(x, y + 1, 2.2, 0, Math.PI * 2); ctx.stroke(); return; }
    if (m === "sleepy") { ctx.moveTo(x - 3, y + 2); ctx.quadraticCurveTo(x, y + 4, x + 3, y + 2); ctx.stroke(); return; }
    // little "w" cat mouth
    ctx.moveTo(x - 6, y);
    ctx.quadraticCurveTo(x - 3, y + 5, x, y);
    ctx.quadraticCurveTo(x + 3, y + 5, x + 6, y);
    ctx.stroke();
  }

  function draw(dt) {
    t += dt;
    const level = S.level;
    if (!level) return;
    const ink = level.ink;

    // idle timers
    if (moodTimer > 0) { moodTimer -= dt; if (moodTimer <= 0) mood = "neutral"; }
    if (capTimer > 0) { capTimer -= dt; if (capTimer <= 0) capEl.style.opacity = 0; }
    nextBlink -= dt;
    if (nextBlink <= 0) { blink = 0.16; nextBlink = 1.6 + Math.random() * 3.6; }
    if (blink > 0) blink -= dt;
    nextEar -= dt;
    if (nextEar <= 0) { earTwitch = 0.3; nextEar = 3 + Math.random() * 6; }
    if (earTwitch > 0) earTwitch -= dt;
    idleTimer -= dt;
    if (idleTimer <= 0) {
      idleTimer = 14 + Math.random() * 22;
      if (mood === "neutral" && capTimer <= 0 && !S.paused) {
        say(BR.pick(S.special ? HOME_IDLE : IDLE), 3);
        if (Math.random() < 0.3) { mood = "curious"; moodTimer = 2; }
      }
    }
    if (!S.special && S.levelTime > 150 && mood === "neutral" && Math.random() < 0.0005) setMood("sleepy", 5, "so... long...");

    // follow the turning direction with her eyes
    let dA = S.player.angle - lastAngle;
    lastAngle = S.player.angle;
    dA = Math.atan2(Math.sin(dA), Math.cos(dA));
    look += (BR.clamp(dA * 40, -1, 1) - look) * Math.min(1, dt * 6);

    const open = blink > 0 ? 0 : 1;
    const bob = Math.sin(t * 1.8) * 1.2 + (S.paused ? 0 : Math.sin(S.player.bobPhase) * 0.8);

    // background: tinted room glow
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, rgb(ink, 0.35));
    g.addColorStop(1, rgb(ink, 0.12));
    ctx.fillStyle = "#14110d";
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.save();
    ctx.translate(0, bob);

    const hair = mood === "dead" ? "#8f88a6" : "#b9a2f0";
    const hairDark = mood === "dead" ? "#6f6886" : "#8f78d6";
    const skin = mood === "dead" ? "#e6dbd5" : "#ffe1d0";

    // back hair + shoulders
    ellipse(64, 70, 44, 46, hair);
    ellipse(64, 138, 52, 30, "#fff5f7");
    ellipse(64, 124, 24, 8, skin);

    // ears (twitch)
    const tw = earTwitch > 0 ? Math.sin(earTwitch * 50) * 3 : 0;
    tri(22, 48, 28, 6 + tw, 58, 28, hairDark);
    tri(106, 48, 100, 6 - tw, 70, 28, hairDark);
    tri(29, 41, 31, 15 + tw, 49, 30, "#ffb6c9");
    tri(99, 41, 97, 15 - tw, 79, 30, "#ffb6c9");

    // face
    ellipse(64, 68, 34, 36, skin);

    // bangs
    ctx.fillStyle = hair;
    ctx.beginPath();
    ctx.moveTo(28, 66);
    ctx.quadraticCurveTo(30, 28, 64, 24);
    ctx.quadraticCurveTo(98, 28, 100, 66);
    ctx.quadraticCurveTo(92, 50, 82, 46);
    ctx.quadraticCurveTo(76, 58, 66, 44);
    ctx.quadraticCurveTo(54, 56, 46, 46);
    ctx.quadraticCurveTo(36, 50, 28, 66);
    ctx.fill();
    ctx.fillStyle = hairDark;
    ctx.fillRect(24, 64, 6, 30);
    ctx.fillRect(98, 64, 6, 30);

    // eyes, blush, nose, mouth, whiskers
    eye(49, 68, open, look, mood);
    eye(79, 68, open, look, mood);
    ellipse(40, 82, 7, 3.4, "rgba(255,130,150,0.55)");
    ellipse(88, 82, 7, 3.4, "rgba(255,130,150,0.55)");
    tri(61, 78, 67, 78, 64, 81, "#e58a9e");
    mouth(mood);
    ctx.strokeStyle = "rgba(90,60,70,0.55)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (const s of [-1, 1]) {
      for (const dy of [-2, 3]) {
        ctx.moveTo(64 + s * 22, 83 + dy * 0.6);
        ctx.lineTo(64 + s * 42, 80 + dy * 2);
      }
    }
    ctx.stroke();

    if (mood === "shocked") { ellipse(100, 44, 2, 5, "#7fd8ff"); }
    if (mood === "sleepy") {
      ctx.fillStyle = "rgba(255,255,255,0.7)";
      ctx.font = "bold 13px monospace";
      ctx.fillText("z", 100 + Math.sin(t * 2) * 2, 40 - ((t * 8) % 14));
    }

    // choker + bell
    ctx.fillStyle = "#e0415f";
    ctx.fillRect(48, 106, 32, 5);
    ellipse(64, 114, 4.2, 4.2, "#ffd34d");
    ctx.fillStyle = "#b8860b";
    ctx.fillRect(62.5, 113, 3, 4);
    ctx.restore();

    // mood tints
    if (mood === "dead") { ctx.fillStyle = "rgba(120,0,20,0.35)"; ctx.fillRect(0, 0, W, H); }
    else if (mood === "noclip") {
      ctx.fillStyle = "rgba(255,255,255," + (0.08 + 0.14 * Math.random()) + ")";
      ctx.fillRect(0, 0, W, H);
      for (let i = 0; i < 5; i++) {
        ctx.fillStyle = "rgba(" + (Math.random() * 255 | 0) + ",255,255,0.35)";
        ctx.fillRect(0, Math.random() * H, W, 2 + Math.random() * 4);
      }
    }

    // scanlines + vignette
    ctx.fillStyle = "rgba(0,0,0,0.18)";
    for (let y = 0; y < H; y += 3) ctx.fillRect(0, y, W, 1);
    const v = ctx.createRadialGradient(64, 64, 40, 64, 64, 92);
    v.addColorStop(0, "rgba(0,0,0,0)");
    v.addColorStop(1, "rgba(0,0,0,0.55)");
    ctx.fillStyle = v;
    ctx.fillRect(0, 0, W, H);
  }

  BR.face = { setMood, say, draw };
})();
