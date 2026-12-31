/* ☆ Pointer, keyboard & drawer controls ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const $ = (id) => document.getElementById(id);
  const drawer = BR.hud.el.drawer;
  const status = BR.hud.statusLineEl;

  let dragging = false;
  let lastPointerX = 0;

  BR.renderer.canvas.addEventListener("pointerdown", (e) => {
    dragging = true;
    lastPointerX = e.clientX;
    drawer.classList.remove("open");
  });

  window.addEventListener("pointermove", (e) => {
    if (!dragging) return;
    S.player.angle += (e.clientX - lastPointerX) * 0.0055;
    lastPointerX = e.clientX;
    S.manualTimer = 8.0;
  });

  const endDrag = () => { dragging = false; };
  window.addEventListener("pointerup", endDrag);
  window.addEventListener("pointercancel", endDrag);

  let cursorTimer = null;
  window.addEventListener("mousemove", (e) => {
    if (e.pointerType === "touch") return;
    document.body.classList.add("show-cursor");
    clearTimeout(cursorTimer);
    cursorTimer = setTimeout(() => document.body.classList.remove("show-cursor"), 2200);
  });

  function togglePause(btn) {
    S.paused = !S.paused;
    if (btn) btn.textContent = S.paused ? ">> Resume Walk" : "|| Pause Walk";
    status.textContent = S.paused ? "PAUSED" : "EXPLORING CORRIDORS";
  }

  function toggleFullscreen() {
    const root = document.documentElement;
    if (!document.fullscreenElement && root.requestFullscreen) root.requestFullscreen().catch(() => {});
    else if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
  }

  function cycleHud() {
    S.hudMode = (S.hudMode + 1) % 3;
    BR.hud.el.hud.classList.toggle("minimal", S.hudMode === 1);
    BR.hud.el.hud.classList.toggle("hidden", S.hudMode === 2);
  }

  $("menu-toggle").addEventListener("click", (e) => {
    e.stopPropagation();
    drawer.classList.toggle("open");
  });

  $("btn-next").addEventListener("click", () => {
    drawer.classList.remove("open");
    BR.game.warp(1);
  });

  $("btn-prev").addEventListener("click", () => {
    drawer.classList.remove("open");
    BR.game.warp(-1);
  });

  $("btn-collection").addEventListener("click", () => {
    drawer.classList.remove("open");
    BR.collection.open();
  });

  $("btn-outside").addEventListener("click", () => {
    drawer.classList.remove("open");
    BR.game.noclip("MANUAL NO-CLIP");
  });

  // ☆ Auto-Continue: after resting at home, set off for more treasure (saved) ☆
  const AUTO_KEY = "backrooms-wp-autocontinue";
  try { const v = localStorage.getItem(AUTO_KEY); if (v !== null) S.autoContinue = v === "1"; } catch (e) { /* storage unavailable */ }
  const autoBtn = $("btn-auto");
  function syncAutoBtn() { autoBtn.textContent = "⟳ Auto-Continue: " + (S.autoContinue ? "On" : "Off") + " (A)"; }
  function toggleAuto() {
    S.autoContinue = !S.autoContinue;
    try { localStorage.setItem(AUTO_KEY, S.autoContinue ? "1" : "0"); } catch (e) { /* storage unavailable */ }
    syncAutoBtn();
    BR.hud.toast(S.autoContinue ? "Auto-Continue on: she'll head out after resting" : "Auto-Continue off: she'll stay home");
  }
  autoBtn.addEventListener("click", toggleAuto);
  syncAutoBtn();

  $("btn-pause").addEventListener("click", (e) => togglePause(e.currentTarget));

  $("btn-map").addEventListener("click", () => {
    S.showMap = !S.showMap;
    BR.renderer.mapCanvas.style.display = S.showMap ? "block" : "none";
  });

  $("btn-clock").addEventListener("click", () => {
    S.use24Hour = !S.use24Hour;
    BR.hud.updateClock();
  });

  $("btn-vhs").addEventListener("click", () => {
    S.vhs = !S.vhs;
    BR.hud.el.vhs.classList.toggle("off", !S.vhs);
  });

  $("btn-audio").addEventListener("click", (e) => {
    const on = BR.audio.toggle();
    e.currentTarget.textContent = on ? "♪ Ambience: On" : "♪ Ambience: Off";
  });

  $("btn-hud").addEventListener("click", cycleHud);
  $("btn-full").addEventListener("click", () => {
    drawer.classList.remove("open");
    toggleFullscreen();
  });

  // ☆ Keyboard Shortcuts (Convenient While Testing on Desktop/Pi) ☆
  window.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase();
    if (e.key === "ArrowRight") { S.player.angle += 0.14; S.manualTimer = 8.0; }
    else if (e.key === "ArrowLeft") { S.player.angle -= 0.14; S.manualTimer = 8.0; }
    else if (e.key === " ") togglePause($("btn-pause"));
    else if (k === "a") toggleAuto();
    else if (k === "n") BR.game.warp(1);
    else if (k === "p") BR.game.warp(-1);
    else if (k === "m") $("btn-map").click();
    else if (k === "h") cycleHud();
    else if (k === "f") toggleFullscreen();
    else if (k === "c") BR.collection.toggle();
    else if (k === "o") BR.game.beginExit("outside", "NO-CLIP // " + BR.special.outside.name, "noclip");
    else if (k === "x") BR.game.noclip("MANUAL NO-CLIP");
    else if (e.key === "Escape") BR.collection.close();
    else if (k >= "0" && k <= "9" && k.length === 1) BR.game.warpTo(Number(k));
  });
})();
