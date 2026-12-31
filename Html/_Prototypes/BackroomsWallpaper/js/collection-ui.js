/* ☆ Collection menu: browse everything found so far ☆ */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const root = $("collection");
  const grid = $("col-grid");
  const stats = $("col-stats");
  const tabsEl = $("col-tabs");
  const sortBtn = $("col-sort");
  const resetBtn = $("col-reset");

  const TABS = ["all", "artifact", "curio", "collectable"];
  const SORTS = ["newest", "value", "rarity"];
  let tab = "all";
  let sort = "newest";
  let resetArmed = false;

  function icon(item) {
    const c = document.createElement("canvas");
    c.width = c.height = 40;
    const g = c.getContext("2d");
    const img = g.createImageData(40, 40);
    const col = item.color;
    for (let y = 0; y < 40; y++) {
      for (let x = 0; x < 40; x++) {
        const s = BR.collect.shape(item.model, (x - 19.5) / 17, (y - 19.5) / 17);
        if (s <= 0) continue;
        const k = Math.min(1.35, s);
        const i = (y * 40 + x) * 4;
        img.data[i] = Math.min(255, col[0] * k);
        img.data[i + 1] = Math.min(255, col[1] * k);
        img.data[i + 2] = Math.min(255, col[2] * k);
        img.data[i + 3] = 255;
      }
    }
    g.putImageData(img, 0, 0);
    return c;
  }

  function render() {
    const d = BR.collect.data;
    const R = BR.collect.RARITIES;
    stats.textContent =
      "SCORE " + d.score.toLocaleString() + " · " + d.items.length + " ITEMS · " + d.cleared + " LEVELS CLEARED · " +
      d.noclips + " NO-CLIPS · " + d.deaths + " DEATHS";
    tabsEl.querySelectorAll("button").forEach((b) => b.classList.toggle("on", b.dataset.tab === tab));
    sortBtn.textContent = "SORT: " + sort.toUpperCase();
    resetBtn.textContent = resetArmed ? "TAP AGAIN TO ERASE" : "RESET";

    let list = d.items.filter((i) => tab === "all" || i.cat === tab);
    if (sort === "value") list.sort((a, b) => b.value - a.value);
    else if (sort === "rarity") list.sort((a, b) => b.rarity - a.rarity || b.value - a.value);
    else list.sort((a, b) => b.time - a.time);
    list = list.slice(0, 150);

    grid.textContent = "";
    if (!list.length) {
      const e = document.createElement("div");
      e.className = "col-empty";
      e.textContent = "Nothing here yet. She'll find something.";
      grid.appendChild(e);
      return;
    }
    for (const it of list) {
      const card = document.createElement("div");
      card.className = "col-card";
      card.style.borderColor = R[it.rarity].color;
      card.appendChild(icon(it));
      const info = document.createElement("div");
      info.className = "col-info";
      const n = document.createElement("div");
      n.className = "col-name";
      n.style.color = R[it.rarity].color;
      n.textContent = it.name;
      const m = document.createElement("div");
      m.className = "col-meta";
      m.textContent = R[it.rarity].name + " " + BR.collect.CATEGORIES[it.cat].label + " · " + it.value + " PTS · " + it.level;
      const ds = document.createElement("div");
      ds.className = "col-desc";
      ds.textContent = it.desc;
      info.append(n, m, ds);
      card.appendChild(info);
      grid.appendChild(card);
    }
  }

  function open() {
    resetArmed = false;
    root.classList.add("open");
    render();
  }
  function close() { root.classList.remove("open"); }

  TABS.forEach((t) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.tab = t;
    b.textContent = t.toUpperCase();
    b.addEventListener("click", () => { tab = t; render(); });
    tabsEl.appendChild(b);
  });
  sortBtn.addEventListener("click", () => { sort = SORTS[(SORTS.indexOf(sort) + 1) % SORTS.length]; render(); });
  resetBtn.addEventListener("click", () => {
    if (!resetArmed) { resetArmed = true; render(); return; }
    BR.collect.reset();
    resetArmed = false;
    BR.hud.updateScore();
    render();
  });
  $("col-close").addEventListener("click", close);

  BR.collection = { open, close, toggle: () => (root.classList.contains("open") ? close() : open()) };
})();
