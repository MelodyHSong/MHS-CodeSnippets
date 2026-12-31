/* ☆ Maze generation, vision, pathfinding & collision ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const STEP_DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];

  // ☆ Recursive Backtracker + Open Rooms + Extra Loops ☆
  function generateMaze(w, h, loops, rooms) {
    const g = Array.from({ length: h }, () => Array(w).fill(1));
    const stack = [[1, 1]];
    g[1][1] = 0;
    const dirs = [[2, 0], [-2, 0], [0, 2], [0, -2]];

    while (stack.length > 0) {
      const [cx, cy] = stack[stack.length - 1];
      const shuffled = dirs.slice().sort(() => Math.random() - 0.5);
      let carved = false;
      for (let i = 0; i < shuffled.length; i++) {
        const nx = cx + shuffled[i][0];
        const ny = cy + shuffled[i][1];
        if (nx > 0 && nx < w - 1 && ny > 0 && ny < h - 1 && g[ny][nx] === 1) {
          g[cy + shuffled[i][1] / 2][cx + shuffled[i][0] / 2] = 0;
          g[ny][nx] = 0;
          stack.push([nx, ny]);
          carved = true;
          break;
        }
      }
      if (!carved) stack.pop();
    }

    // Open rooms (3×3 to 5×5 clearings) for variety and long sightlines
    for (let r = 0; r < rooms; r++) {
      const rw = BR.pick([3, 3, 5]);
      const rh = BR.pick([3, 3, 5]);
      const x0 = BR.rndInt(1, Math.max(1, w - 1 - rw));
      const y0 = BR.rndInt(1, Math.max(1, h - 1 - rh));
      for (let y = y0; y < y0 + rh && y < h - 1; y++) {
        for (let x = x0; x < x0 + rw && x < w - 1; x++) g[y][x] = 0;
      }
    }

    // Extra doorways so corridors loop
    let extra = 0;
    for (let tries = 0; tries < loops * 8 && extra < loops; tries++) {
      const x = 1 + Math.floor(Math.random() * (w - 2));
      const y = 1 + Math.floor(Math.random() * (h - 2));
      if (g[y][x] !== 1) continue;
      const horiz = g[y][x - 1] === 0 && g[y][x + 1] === 0 && g[y - 1][x] === 1 && g[y + 1][x] === 1;
      const vert = g[y - 1][x] === 0 && g[y + 1][x] === 0 && g[y][x - 1] === 1 && g[y][x + 1] === 1;
      if (horiz || vert) {
        g[y][x] = 0;
        extra++;
      }
    }
    return g;
  }

  // ☆ Full-map BFS distances (generation only: placing start/exit) ☆
  function bfsDistances(sx, sy) {
    const { mapW, mapH, grid } = S;
    const dist = Array.from({ length: mapH }, () => Array(mapW).fill(-1));
    const q = [[sx, sy]];
    dist[sy][sx] = 0;
    for (let head = 0; head < q.length; head++) {
      const [cx, cy] = q[head];
      for (let i = 0; i < 4; i++) {
        const nx = cx + STEP_DIRS[i][0];
        const ny = cy + STEP_DIRS[i][1];
        if (nx >= 0 && nx < mapW && ny >= 0 && ny < mapH && grid[ny][nx] === 0 && dist[ny][nx] === -1) {
          dist[ny][nx] = dist[cy][cx] + 1;
          q.push([nx, ny]);
        }
      }
    }
    return dist;
  }

  // ☆ The subject only plans over cells it has actually seen ☆
  // goal(x, y) -> bool. blocked(x, y) -> bool (optional). Returns a path of {x, y} (excluding the start) or null.
  function bfsKnown(sx, sy, goal, blocked, maxLen) {
    const { mapW, mapH, grid, explored } = S;
    const prev = new Int32Array(mapW * mapH).fill(-1);
    const depth = new Int32Array(mapW * mapH);
    const start = sy * mapW + sx;
    prev[start] = start;
    const q = [start];
    for (let head = 0; head < q.length; head++) {
      const cur = q[head];
      const cx = cur % mapW;
      const cy = (cur / mapW) | 0;
      if (cur !== start && goal(cx, cy)) {
        const out = [];
        let c = cur;
        while (c !== start) {
          out.push({ x: c % mapW, y: (c / mapW) | 0 });
          c = prev[c];
        }
        return out.reverse();
      }
      if (maxLen && depth[cur] >= maxLen) continue;
      for (let i = 0; i < 4; i++) {
        const nx = cx + STEP_DIRS[i][0];
        const ny = cy + STEP_DIRS[i][1];
        if (nx < 0 || nx >= mapW || ny < 0 || ny >= mapH) continue;
        const ni = ny * mapW + nx;
        if (prev[ni] !== -1 || grid[ny][nx] !== 0 || !explored[ny][nx]) continue;
        if (blocked && blocked(nx, ny)) continue;
        prev[ni] = cur;
        depth[ni] = depth[cur] + 1;
        q.push(ni);
      }
    }
    return null;
  }

  function isOpen(wx, wy) {
    const gx = Math.floor(wx);
    const gy = Math.floor(wy);
    if (gx < 0 || gx >= S.mapW || gy < 0 || gy >= S.mapH) return false;
    return S.grid[gy][gx] === 0;
  }

  function canStand(nx, ny) {
    const r = 0.2;
    return isOpen(nx - r, ny - r) && isOpen(nx + r, ny - r) && isOpen(nx - r, ny + r) && isOpen(nx + r, ny + r);
  }

  // ☆ Thick line-of-sight (hw = half-width) between two world points ☆
  function hasLOS(x0, y0, x1, y1, hw) {
    const dx = x1 - x0;
    const dy = y1 - y0;
    const len = Math.hypot(dx, dy);
    if (len < 0.001) return true;
    const nx = -dy / len * hw;
    const ny = dx / len * hw;
    const steps = Math.ceil(len / 0.1);
    for (let i = 1; i <= steps; i++) {
      const t = i / steps;
      const x = x0 + dx * t;
      const y = y0 + dy * t;
      if (!isOpen(x, y) || !isOpen(x + nx, y + ny) || !isOpen(x - nx, y - ny)) return false;
    }
    return true;
  }

  function markCell(gx, gy) {
    if (gx < 0 || gx >= S.mapW || gy < 0 || gy >= S.mapH || S.explored[gy][gx]) return;
    S.explored[gy][gx] = 1;
    if (S.grid[gy][gx] === 0) S.exploredOpen++;
    if (gx === S.exitX && gy === S.exitY) S.exitSeen = true;
  }

  function markExplored(px, py) {
    const gx = Math.floor(px);
    const gy = Math.floor(py);
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) markCell(gx + dx, gy + dy);
    }
  }

  // ☆ Cast a fan of rays in front of the subject, revealing what it can see ☆
  function castVision() {
    const p = S.player;
    const maxD = Math.min(S.level.fogDist, 9);
    const n = 49;
    for (let i = 0; i < n; i++) {
      const a = p.angle + (i / (n - 1) - 0.5) * 2.3;
      const cx = Math.cos(a) * 0.2;
      const cy = Math.sin(a) * 0.2;
      let x = p.x;
      let y = p.y;
      for (let d = 0; d < maxD; d += 0.2) {
        x += cx;
        y += cy;
        markCell(Math.floor(x), Math.floor(y));
        if (!isOpen(x, y)) break;
      }
    }
    markExplored(p.x, p.y);
  }

  function isFrontier(x, y) {
    if (S.grid[y][x] !== 0 || !S.explored[y][x]) return false;
    for (let i = 0; i < 4; i++) {
      const nx = x + STEP_DIRS[i][0];
      const ny = y + STEP_DIRS[i][1];
      if (nx >= 0 && nx < S.mapW && ny >= 0 && ny < S.mapH && !S.explored[ny][nx]) return true;
    }
    return false;
  }

  function countOpenNeighbors(gx, gy) {
    const { grid, mapW, mapH } = S;
    let c = 0;
    if (gy > 0 && grid[gy - 1][gx] === 0) c++;
    if (gy < mapH - 1 && grid[gy + 1][gx] === 0) c++;
    if (gx > 0 && grid[gy][gx - 1] === 0) c++;
    if (gx < mapW - 1 && grid[gy][gx + 1] === 0) c++;
    return c;
  }

  BR.maze = {
    generateMaze, bfsDistances, bfsKnown, isOpen, canStand, hasLOS,
    markExplored, castVision, isFrontier, countOpenNeighbors
  };
})();
