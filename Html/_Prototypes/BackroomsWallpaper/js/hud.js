/* ☆ HUD: clock, weather, level readout & burn-in drift ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const $ = (id) => document.getElementById(id);

  const el = {
    hud: $("hud"),
    vhs: $("vhs-overlay"),
    transition: $("transition"),
    transitionLabel: $("transition-label"),
    transitionSub: $("transition-sub"),
    clockTime: $("clock-time"),
    clockDate: $("clock-date"),
    weatherLine: $("weather-line"),
    levelTitle: $("level-title"),
    levelMeta: $("level-meta"),
    progressBar: $("level-progress-bar"),
    statusLine: $("status-line"),
    drawer: $("drawer"),
    scoreLine: $("score-line"),
    histItems: $("hist-items"),
    histSay: $("hist-say"),
    toast: $("toast")
  };

  function updateClock() {
    const now = new Date();
    let h = now.getHours();
    const m = String(now.getMinutes()).padStart(2, "0");
    let ampm = "";
    if (!S.use24Hour) {
      ampm = h >= 12 ? "PM" : "AM";
      h = h % 12 || 12;
    }
    el.clockTime.innerHTML = String(h).padStart(2, "0") + ":" + m + (ampm ? '<span id="clock-ampm">' + ampm + "</span>" : "");
    el.clockDate.textContent = now.toLocaleDateString(undefined, { weekday: "short", month: "short", day: "2-digit" }).toUpperCase();
  }

  function applyHudDrift() {
    const dx = Math.floor(Math.random() * 5) - 2;
    const dy = Math.floor(Math.random() * 5) - 2;
    el.hud.style.transform = "translate(" + dx + "px, " + dy + "px)";
  }

  // ☆ Tint the HUD to match the current level ☆
  function applyLevelTheme(level) {
    document.documentElement.style.setProperty("--ink", "rgb(" + level.ink.join(",") + ")");
    document.documentElement.style.setProperty("--ink-rgb", level.ink.join(", "));
  }

  function setLevelReadout(level, kind) {
    applyLevelTheme(level);
    el.levelTitle.textContent = level.name;
    el.levelMeta.textContent = S.special
      ? "CYCLE " + String(S.cycle).padStart(2, "0") + " · DEPTH ???"
      : "CYCLE " + String(S.cycle).padStart(2, "0") + " · DEPTH " + (S.levelIndex + 1) + "/" + BR.levels.length;
    if (!BR.CONFIG.weather.enabled) el.weatherLine.textContent = level.weatherHint;
    el.statusLine.textContent = kind === "noclip" ? "NO-CLIP COMPLETE" : kind === "death" ? "FRESH MAP GENERATED" : "EXPLORING CORRIDORS";
  }

  // ☆ Thin progress bar: how much of the map has been explored ☆
  function updateProgress() {
    const pct = BR.clamp(S.exploredOpen / Math.max(1, S.openTotal), 0, 1) * 100;
    el.progressBar.style.width = pct.toFixed(0) + "%";
  }

  function updateScore() {
    const d = BR.collect.data;
    el.scoreLine.textContent = "SCORE " + d.score.toLocaleString() + " · " + d.items.length + " ITEMS";
  }

  // ☆ Recent items & dialogue (newest first, last three of each) ☆
  const HIST_MAX = 3;
  const hist = { items: [], say: [] };
  function renderHist(kind, node) {
    node.textContent = "";
    if (!hist[kind].length) {
      const d = document.createElement("div");
      d.className = "hist-empty";
      d.textContent = "—";
      node.appendChild(d);
      return;
    }
    for (const e of hist[kind]) {
      const d = document.createElement("div");
      d.textContent = e.text;
      if (e.color) d.style.color = e.color;
      node.appendChild(d);
    }
  }
  function pushHist(kind, text, color) {
    const list = hist[kind];
    if (list.length && list[0].text === text) return;
    list.unshift({ text, color });
    if (list.length > HIST_MAX) list.pop();
    renderHist(kind, kind === "items" ? el.histItems : el.histSay);
  }
  const pushItem = (text, color) => pushHist("items", text, color);
  const pushSay = (text) => pushHist("say", text);

  let toastTimer = null;
  function toast(text, color) {
    el.toast.textContent = text;
    el.toast.style.color = color || "";
    el.toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.toast.classList.remove("show"), 3200);
  }

  // ☆ Optional Live Weather Fetch (Open-Meteo, no API key needed) ☆
  async function fetchWeather() {
    const cfg = BR.CONFIG.weather;
    if (!cfg.enabled) return;
    try {
      const u = cfg.units === "celsius" ? "celsius" : "fahrenheit";
      const sym = u === "celsius" ? "C" : "F";
      const url =
        "https://api.open-meteo.com/v1/forecast?latitude=" + encodeURIComponent(cfg.latitude) +
        "&longitude=" + encodeURIComponent(cfg.longitude) +
        "&current=temperature_2m,relative_humidity_2m,weather_code&temperature_unit=" + u;
      const res = await fetch(url);
      if (!res.ok) throw new Error("Weather unavailable");
      const cur = (await res.json()).current;
      const code = cur.weather_code;
      const label =
        code === 0 ? "CLEAR" : code <= 3 ? "CLOUDY" : code <= 49 ? "FOG" :
        code <= 67 ? "RAIN" : code <= 77 ? "SNOW" : code <= 82 ? "SHOWERS" : "STORM";
      el.weatherLine.textContent = Math.round(cur.temperature_2m) + "°" + sym + " · " + label + " · " + cur.relative_humidity_2m + "% RH";
    } catch (_err) {
      el.weatherLine.textContent = S.level.weatherHint;
    }
  }

  BR.hud = {
    el,
    statusLineEl: el.statusLine,
    updateClock,
    applyHudDrift,
    setLevelReadout,
    updateProgress,
    updateScore,
    toast,
    pushItem,
    pushSay,
    fetchWeather
  };
  renderHist("items", el.histItems);
  renderHist("say", el.histSay);
})();
