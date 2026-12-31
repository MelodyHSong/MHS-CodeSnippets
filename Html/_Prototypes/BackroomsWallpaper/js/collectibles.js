/* ☆ Collectibles: random artifacts / curios / collectables, models, save data ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const CFG = BR.CONFIG;

  const RARITIES = [
    { name: "COMMON", w: 55, min: 5, max: 30, color: "#cfcfc4" },
    { name: "UNCOMMON", w: 25, min: 30, max: 90, color: "#7fe07f" },
    { name: "RARE", w: 12, min: 90, max: 250, color: "#6fb4ff" },
    { name: "EPIC", w: 6, min: 250, max: 700, color: "#c58aff" },
    { name: "LEGENDARY", w: 2, min: 700, max: 2000, color: "#ffc34d" }
  ];

  const CATEGORIES = {
    artifact:    { label: "ARTIFACT", mult: 2.0, models: ["idol", "gem", "orb", "tablet", "ring"] },
    curio:       { label: "CURIO", mult: 1.2, models: ["key", "vial", "ring", "cube", "orb"] },
    collectable: { label: "COLLECTABLE", mult: 1.0, models: ["star", "cube", "ring", "gem", "vial"] }
  };

  const ADJ = ["Hollow", "Humming", "Gilded", "Dusty", "Forgotten", "Glass", "Whispering", "Faded", "Sunken", "Static",
    "Moth-eaten", "Velvet", "Warped", "Lukewarm", "Glittering", "Cracked", "Pale", "Looping", "Fluorescent", "Damp",
    "Tangerine", "Quiet", "Wobbly", "Ancient", "Pristine", "Sleepy", "Unlabeled", "Polite"];
  const MAT = ["Brass", "Porcelain", "Obsidian", "Amber", "Plastic", "Copper", "Ivory", "Neon", "Concrete", "Wax",
    "Jade", "Chrome", "Wool", "Crystal", "Cardboard", "Silver", "Rubber", "Bone", "Cedar", "Quartz"];
  const NOUNS = {
    artifact: ["Idol", "Sigil", "Relic", "Totem", "Tablet", "Chalice", "Mask", "Compass", "Orb", "Reliquary", "Crown", "Talisman"],
    curio: ["Music Box", "Snow Globe", "Keychain", "Thimble", "Pocket Watch", "Postcard", "Ticket Stub", "Button", "Marble",
      "Whistle", "Spool", "Lighter", "Cassette", "Locket"],
    collectable: ["Trading Card", "Bottlecap", "Figurine", "Sticker Sheet", "Plushie", "Token", "Coin", "Enamel Pin",
      "Mini Cat Statue", "Patch", "Poster", "Dice"]
  };
  const CONDITIONS = ["Mint", "Worn", "Chipped", "Pristine", "Scuffed", "Sealed", "Faded", "Dented", "Glowing faintly", "Slightly damp"];
  const FLAVOR = [
    "Smells faintly of old carpet.", "Hums at exactly 60 hertz.", "Warm to the touch for no reason.",
    "Has a tiny paw print on it.", "Rattles when nobody is looking.", "The label is in a language that doesn't exist.",
    "Feels heavier than it should.", "Reflects a different room.", "Someone wrote 'KEEP' on the back.",
    "Tastes of static, probably.", "Makes the lights flicker a little less.", "Purrs, very faintly.",
    "Left behind by someone who left in a hurry.", "Catalogued nowhere.", "Seems to be shaped like a memory."
  ];

  const shortName = (levelName) => (levelName.split("// ")[1] || levelName).replace(/^THE /, "");
  const titleCase = (s) => s.toLowerCase().replace(/(^|\s)\S/g, (c) => c.toUpperCase());

  function hslToRgb(h, s, l) {
    const a = s * Math.min(l, 1 - l);
    const f = (n) => {
      const k = (n + h / 30) % 12;
      return l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1));
    };
    return [Math.round(f(0) * 255), Math.round(f(8) * 255), Math.round(f(4) * 255)];
  }

  // ☆ Fully random item: name, category, rarity, value, model, colour, description ☆
  function generate(level, depth) {
    const catKey = BR.weightedPick([{ k: "artifact", w: 25 }, { k: "curio", w: 40 }, { k: "collectable", w: 35 }]).k;
    const cat = CATEGORIES[catKey];
    const rIdx = RARITIES.indexOf(BR.weightedPick(RARITIES));
    const rar = RARITIES[rIdx];
    const noun = BR.pick(NOUNS[catKey]);
    const place = titleCase(shortName(level.name));
    const style = Math.random();
    let name;
    if (style < 0.5) name = BR.pick(ADJ) + " " + BR.pick(MAT) + " " + noun;
    else if (style < 0.8) name = noun + " of the " + place;
    else name = BR.pick(MAT) + " " + noun + " №" + BR.rndInt(1, 999);

    const value = Math.round(BR.rnd(rar.min, rar.max) * cat.mult * (1 + depth * 0.02));
    const color = hslToRgb(BR.rndInt(0, 359), BR.rnd(0.45, 0.9), BR.rnd(0.5, 0.68));
    return {
      id: Date.now().toString(36) + Math.random().toString(36).slice(2, 7),
      name,
      cat: catKey,
      rarity: rIdx,
      value,
      model: BR.pick(cat.models),
      color,
      level: place,
      desc: BR.pick(CONDITIONS) + ". " + BR.pick(FLAVOR),
      time: Date.now()
    };
  }

  // ☆ Place items on random open cells (they are found by exploring) ☆
  function spawn(level, startX, startY) {
    const cells = [];
    for (let y = 1; y < S.mapH - 1; y++) {
      for (let x = 1; x < S.mapW - 1; x++) {
        if (S.grid[y][x] === 0 && Math.abs(x - startX) + Math.abs(y - startY) > 3 && !(x === S.exitX && y === S.exitY)) {
          cells.push({ x, y });
        }
      }
    }
    const count = BR.clamp(Math.round(cells.length / 60), 4, 18);
    const depth = S.special ? 10 : S.levelIndex;
    const out = [];
    for (let tries = 0; tries < count * 10 && out.length < count; tries++) {
      const c = BR.pick(cells);
      if (out.some((i) => i.cx === c.x && i.cy === c.y)) continue;
      out.push({
        cx: c.x, cy: c.y, x: c.x + 0.5, y: c.y + 0.5,
        collected: false,
        data: generate(level, depth),
        phase: Math.random() * 6.28
      });
    }
    return out;
  }

  // ☆ Model silhouettes: returns brightness (0 = transparent) for u,v in -1..1 ☆
  function shape(model, u, v) {
    const r = Math.sqrt(u * u + v * v);
    switch (model) {
      case "gem": {
        if (Math.abs(u) * 0.95 + Math.abs(v) > 0.92) return 0;
        return 1.15 - Math.abs(u) * 0.5 + (v < -0.15 ? 0.15 : -0.1) + (u < 0 ? 0.1 : -0.05);
      }
      case "orb": {
        if (r > 0.82) return 0;
        const hl = Math.max(0, 1 - Math.hypot(u + 0.3, v + 0.3) * 2.4);
        return 1.05 - r * 0.55 + hl * 0.5;
      }
      case "cube": {
        if (Math.abs(u) > 0.66 || Math.abs(v) > 0.66) return 0;
        if (Math.abs(u) > 0.56 || Math.abs(v) > 0.56) return 0.62;
        return v < -0.2 ? 1.2 : 0.95;
      }
      case "ring": {
        if (r < 0.4 || r > 0.8) return 0;
        return 0.8 + 0.4 * Math.sin(Math.atan2(v, u) * 1.0 + 0.8) + (r < 0.48 || r > 0.72 ? -0.2 : 0);
      }
      case "star": {
        if (Math.pow(Math.abs(u), 0.6) + Math.pow(Math.abs(v), 0.6) > 0.95) return 0;
        return 1.2 - r * 0.6;
      }
      case "vial": {
        const neck = Math.abs(u) < 0.17 && v > -0.85 && v < -0.2;
        const body = Math.hypot(u, Math.max(0, v - 0.2)) < 0.46 && v > -0.2;
        const cork = Math.abs(u) < 0.2 && v >= -0.95 && v <= -0.8;
        if (cork) return 0.55;
        if (!neck && !body) return 0;
        const liquid = v > 0.15;
        return (liquid ? 1.15 : 0.7) - Math.abs(u) * 0.3 + (u < -0.15 ? 0.2 : 0);
      }
      case "tablet": {
        if (Math.abs(u) > 0.52 || Math.abs(v) > 0.78) return 0;
        const rune = Math.abs(u) < 0.34 && Math.abs(v) < 0.6 && (Math.floor((v + 1) * 5) % 2 === 0) && Math.sin(u * 14 + v * 5) > -0.2;
        return rune ? 0.45 : 0.9 + (Math.abs(u) > 0.44 ? -0.25 : 0);
      }
      case "key": {
        const head = Math.hypot(u, v + 0.45);
        if (head < 0.32 && head > 0.14) return 1.1;
        if (Math.abs(u) < 0.1 && v > -0.15 && v < 0.85) return 0.95;
        if (u > 0.1 && u < 0.36 && ((v > 0.5 && v < 0.62) || (v > 0.72 && v < 0.85))) return 0.85;
        return 0;
      }
      case "idol": {
        if (Math.hypot(u, v + 0.5) < 0.28) return 1.15 - Math.hypot(u + 0.1, v + 0.6) * 0.5;
        if (v > -0.2 && v < 0.85 && Math.abs(u) < 0.2 + (v + 0.2) * 0.3) return 0.8 + (u < 0 ? 0.15 : 0);
        return 0;
      }
      default:
        return 0;
    }
  }

  // ☆ Persistent save (localStorage, safe if unavailable) ☆
  const blank = () => ({ score: 0, items: [], deaths: 0, noclips: 0, cleared: 0, found: 0 });
  let data = blank();
  try {
    const raw = localStorage.getItem(CFG.SAVE_KEY);
    if (raw) data = Object.assign(blank(), JSON.parse(raw));
  } catch (_e) { /* fresh save */ }

  function save() {
    if (data.items.length > CFG.MAX_SAVED_ITEMS) {
      data.items.sort((a, b) => b.rarity - a.rarity || b.value - a.value);
      data.items.length = CFG.MAX_SAVED_ITEMS;
    }
    try { localStorage.setItem(CFG.SAVE_KEY, JSON.stringify(data)); } catch (_e) { /* ignore */ }
  }

  function addItem(item) {
    data.items.push(item);
    data.score += item.value;
    data.found++;
    save();
  }

  function bump(field, amount) {
    data[field] += amount || 1;
    save();
  }

  function reset() {
    data = blank();
    save();
  }

  BR.collect = { RARITIES, CATEGORIES, generate, spawn, shape, addItem, bump, reset, get data() { return data; } };
})();
