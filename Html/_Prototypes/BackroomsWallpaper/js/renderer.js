/* ☆ Software raycaster, dust motes & minimap ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const { RW, RH, TEX_SIZE, FOV } = BR.CONFIG;

  const canvas = document.getElementById("view");
  canvas.width = RW;
  canvas.height = RH;
  const ctx = canvas.getContext("2d", { alpha: false });
  const imgData = ctx.createImageData(RW, RH);
  const buf32 = new Uint32Array(imgData.data.buffer);
  const zBuffer = new Float32Array(RW);

  const mapCanvas = document.getElementById("minimap");
  const mapCtx = mapCanvas.getContext("2d");

  // ☆ Slow-Drifting Dust Motes (screen-space, depth-less) ☆
  const MOTE_COUNT = 26;
  const motes = Array.from({ length: MOTE_COUNT }, () => ({
    x: Math.random() * RW,
    y: Math.random() * RH,
    vx: (Math.random() - 0.5) * 3,
    vy: 1 + Math.random() * 3,
    a: 0.12 + Math.random() * 0.22
  }));

  function updateMotes(dt) {
    for (const m of motes) {
      m.x += m.vx * dt;
      m.y += m.vy * dt;
      if (m.y >= RH) { m.y = 0; m.x = Math.random() * RW; }
      if (m.x < 0) m.x += RW;
      else if (m.x >= RW) m.x -= RW;
    }
  }

  function drawMotes() {
    const fog = S.level.fogRGB;
    const bright = fog[0] + fog[1] + fog[2] > 450 ? 0 : 255;
    for (const m of motes) {
      const idx = (m.y | 0) * RW + (m.x | 0);
      const base = buf32[idx];
      const a = m.a;
      const r = ((base & 255) * (1 - a) + bright * a) | 0;
      const g = (((base >>> 8) & 255) * (1 - a) + bright * a) | 0;
      const b = (((base >>> 16) & 255) * (1 - a) + bright * a) | 0;
      buf32[idx] = (255 << 24) | (b << 16) | (g << 8) | r;
    }
  }

  function renderFrame() {
    const { player, level, textures, fogPacked, grid, mapW, mapH } = S;
    const elapsedSec = S.elapsed;

    const dirX = Math.cos(player.angle);
    const dirY = Math.sin(player.angle);
    const planeX = -dirY * FOV;
    const planeY = dirX * FOV;

    const bobY = S.paused ? 0 : Math.sin(player.bobPhase) * 2.2;
    const horizon = Math.max(10, Math.min(RH - 11, Math.floor(RH / 2 + bobY)));

    const fogDist = level.fogDist;
    const [fogR, fogG, fogB] = level.fogRGB;
    const wallTex = textures.wall;
    const wallsByCell = textures.walls || null;
    const floorTex = textures.floor;
    const ceilTex = textures.ceil;
    const flickerRate = level.flickerRate;
    const shimmer = level.shimmer;

    const rayDirX0 = dirX - planeX;
    const rayDirY0 = dirY - planeY;
    const rayDirX1 = dirX + planeX;
    const rayDirY1 = dirY + planeY;
    const halfRH = 0.5 * RH;

    // ☆ Ceiling Casting ☆
    for (let y = 0; y < horizon; y++) {
      const rowDist = halfRH / (horizon - y);
      const rowStart = y * RW;

      if (rowDist > fogDist * 1.1) {
        buf32.fill(fogPacked, rowStart, rowStart + RW);
        continue;
      }

      const stepX = rowDist * (rayDirX1 - rayDirX0) / RW;
      const stepY = rowDist * (rayDirY1 - rayDirY0) / RW;
      let fx = player.x + rowDist * rayDirX0;
      let fy = player.y + rowDist * rayDirY0;

      const fog = Math.min(1, Math.pow(rowDist / fogDist, 1.3));
      const invFog = 1 - fog;
      const fr = fogR * fog;
      const fg = fogG * fog;
      const fb = fogB * fog;

      for (let x = 0; x < RW; x++) {
        const tx = ((fx * TEX_SIZE) | 0) & (TEX_SIZE - 1);
        const ty = ((fy * TEX_SIZE) | 0) & (TEX_SIZE - 1);
        const ti = ((ty << 6) + tx) * 3;

        let light = 1.0;
        const cellHash = (((fx | 0) * 73) ^ ((fy | 0) * 151)) & 31;
        if (cellHash < flickerRate * 32 && Math.sin(elapsedSec * (9 + cellHash) + cellHash) > 0.55) {
          light = 0.42;
        }

        const r = Math.min(255, (ceilTex[ti] * light * invFog + fr) | 0);
        const g = Math.min(255, (ceilTex[ti + 1] * light * invFog + fg) | 0);
        const b = Math.min(255, (ceilTex[ti + 2] * light * invFog + fb) | 0);
        buf32[rowStart + x] = (255 << 24) | (b << 16) | (g << 8) | r;

        fx += stepX;
        fy += stepY;
      }
    }

    buf32.fill(fogPacked, horizon * RW, horizon * RW + RW);

    // ☆ Floor Casting ☆
    for (let y = horizon + 1; y < RH; y++) {
      const rowDist = halfRH / (y - horizon);
      const rowStart = y * RW;

      if (rowDist > fogDist * 1.1) {
        buf32.fill(fogPacked, rowStart, rowStart + RW);
        continue;
      }

      const stepX = rowDist * (rayDirX1 - rayDirX0) / RW;
      const stepY = rowDist * (rayDirY1 - rayDirY0) / RW;
      let fx = player.x + rowDist * rayDirX0;
      let fy = player.y + rowDist * rayDirY0;

      const fog = Math.min(1, Math.pow(rowDist / fogDist, 1.3));
      const invFog = 1 - fog;
      const fr = fogR * fog;
      const fg = fogG * fog;
      const fb = fogB * fog;

      for (let x = 0; x < RW; x++) {
        const tx = ((fx * TEX_SIZE) | 0) & (TEX_SIZE - 1);
        const ty = ((fy * TEX_SIZE) | 0) & (TEX_SIZE - 1);
        const ti = ((ty << 6) + tx) * 3;

        let light = 0.94;
        if (shimmer) {
          light += Math.sin(fx * 5.2 + elapsedSec * 1.9) * Math.cos(fy * 5.2 - elapsedSec * 1.5) * 0.14;
        } else {
          const cellHash = (((fx | 0) * 73) ^ ((fy | 0) * 151)) & 31;
          if (cellHash < flickerRate * 32 && Math.sin(elapsedSec * (9 + cellHash) + cellHash) > 0.55) {
            light = 0.55;
          }
        }

        const r = Math.min(255, (floorTex[ti] * light * invFog + fr) | 0);
        const g = Math.min(255, (floorTex[ti + 1] * light * invFog + fg) | 0);
        const b = Math.min(255, (floorTex[ti + 2] * light * invFog + fb) | 0);
        buf32[rowStart + x] = (255 << 24) | (b << 16) | (g << 8) | r;

        fx += stepX;
        fy += stepY;
      }
    }

    // ☆ Wall Raycasting (DDA) ☆
    for (let x = 0; x < RW; x++) {
      const cameraX = (2 * x) / RW - 1;
      const rayDirX = dirX + planeX * cameraX;
      const rayDirY = dirY + planeY * cameraX;

      let mapX = Math.floor(player.x);
      let mapY = Math.floor(player.y);

      const deltaDistX = rayDirX === 0 ? 1e30 : Math.abs(1 / rayDirX);
      const deltaDistY = rayDirY === 0 ? 1e30 : Math.abs(1 / rayDirY);

      let stepX, stepY, sideDistX, sideDistY;
      if (rayDirX < 0) { stepX = -1; sideDistX = (player.x - mapX) * deltaDistX; }
      else { stepX = 1; sideDistX = (mapX + 1.0 - player.x) * deltaDistX; }
      if (rayDirY < 0) { stepY = -1; sideDistY = (player.y - mapY) * deltaDistY; }
      else { stepY = 1; sideDistY = (mapY + 1.0 - player.y) * deltaDistY; }

      let hit = false;
      let side = 0;
      let steps = 0;
      while (!hit && steps < 96) {
        if (sideDistX < sideDistY) { sideDistX += deltaDistX; mapX += stepX; side = 0; }
        else { sideDistY += deltaDistY; mapY += stepY; side = 1; }
        if (mapX < 0 || mapX >= mapW || mapY < 0 || mapY >= mapH || grid[mapY][mapX] > 0) hit = true;
        steps++;
      }

      const perpWallDist = Math.max(0.05, side === 0 ? sideDistX - deltaDistX : sideDistY - deltaDistY);
      zBuffer[x] = perpWallDist;

      const lineHeight = Math.floor(RH / perpWallDist);
      const drawStart = Math.max(0, Math.floor(-lineHeight / 2 + horizon));
      const drawEnd = Math.min(RH - 1, Math.floor(lineHeight / 2 + horizon));

      let wallX = side === 0 ? player.y + perpWallDist * rayDirY : player.x + perpWallDist * rayDirX;
      wallX -= Math.floor(wallX);

      let texX = Math.floor(wallX * TEX_SIZE);
      if ((side === 0 && rayDirX > 0) || (side === 1 && rayDirY < 0)) texX = TEX_SIZE - texX - 1;
      texX = Math.max(0, Math.min(TEX_SIZE - 1, texX));

      const shade = side === 1 ? 0.78 : 1.0;
      const fog = Math.min(1, Math.pow(perpWallDist / fogDist, 1.3));
      const invFog = 1 - fog;
      const fr = fogR * fog;
      const fg = fogG * fog;
      const fb = fogB * fog;

      const texStep = TEX_SIZE / lineHeight;
      let texPos = (drawStart - horizon + lineHeight / 2) * texStep;

      const cellV = mapX < 0 || mapX >= mapW || mapY < 0 || mapY >= mapH ? 1 : grid[mapY][mapX];
      const wTex = (wallsByCell && wallsByCell[cellV]) || wallTex;

      for (let y = drawStart; y <= drawEnd; y++) {
        const texY = (texPos | 0) & (TEX_SIZE - 1);
        texPos += texStep;
        const ti = ((texY << 6) + texX) * 3;
        const r = Math.min(255, (wTex[ti] * shade * invFog + fr) | 0);
        const g = Math.min(255, (wTex[ti + 1] * shade * invFog + fg) | 0);
        const b = Math.min(255, (wTex[ti + 2] * shade * invFog + fb) | 0);
        buf32[y * RW + x] = (255 << 24) | (b << 16) | (g << 8) | r;
      }
    }

    // ☆ Glowing Threshold Doorway Sprite (Depth-Tested) ☆
    const sx = S.exitX + 0.5 - player.x;
    const sy = S.exitY + 0.5 - player.y;
    const det = planeX * dirY - dirX * planeY;
    if (Math.abs(det) > 1e-6) {
      const invDet = 1.0 / det;
      const transformX = invDet * (dirY * sx - dirX * sy);
      const transformY = invDet * (-planeY * sx + planeX * sy);

      if (transformY > 0.16 && transformY < fogDist * 1.4) {
        const screenX = Math.floor((RW / 2) * (1 + transformX / transformY));
        const sH = Math.min(RH * 1.5, Math.abs(Math.floor(RH / transformY)) * 0.9);
        const sW = sH * 0.52;
        const startY = Math.max(0, Math.floor(horizon - sH / 2));
        const endY = Math.min(RH - 1, Math.floor(horizon + sH / 2));
        const startX = Math.max(0, Math.floor(screenX - sW / 2));
        const endX = Math.min(RW - 1, Math.floor(screenX + sW / 2));

        const [pr, pg, pb] = level.portalRGB;
        const pulse = 0.78 + Math.sin(elapsedSec * 3.4) * 0.18;

        for (let x = startX; x <= endX; x++) {
          if (transformY >= zBuffer[x]) continue;
          const u = (x - (screenX - sW / 2)) / sW;
          const edgeDist = Math.min(u, 1 - u);
          const frameBoost = edgeDist < 0.12 ? 1.0 : 0.75;

          for (let y = startY; y <= endY; y++) {
            const v = (y - (horizon - sH / 2)) / sH;
            const vEdge = Math.min(v, 1 - v);
            const band = 0.82 + 0.18 * Math.sin(v * 28 - elapsedSec * 6.5);
            const alpha = Math.min(0.95, Math.max(0.28, (vEdge < 0.08 || edgeDist < 0.12 ? 0.92 : 0.58) * pulse * band * frameBoost));

            const idx = y * RW + x;
            const base = buf32[idx];
            const nr = Math.min(255, ((base & 255) * (1 - alpha) + pr * alpha) | 0);
            const ng = Math.min(255, (((base >>> 8) & 255) * (1 - alpha) + pg * alpha) | 0);
            const nb = Math.min(255, (((base >>> 16) & 255) * (1 - alpha) + pb * alpha) | 0);
            buf32[idx] = (255 << 24) | (nb << 16) | (ng << 8) | nr;
          }
        }
      }
    }

    drawSprites(player, dirX, dirY, planeX, planeY, horizon, fogDist, fogR, fogG, fogB, elapsedSec);

    drawMotes();
    ctx.putImageData(imgData, 0, 0);
  }

  // ☆ Items & hazards: billboard sprites, depth-tested and fogged ☆
  const sprites = [];
  const tmp = [0, 0, 0];
  function drawSprites(player, dirX, dirY, planeX, planeY, horizon, fogDist, fogR, fogG, fogB, t) {
    const det = planeX * dirY - dirX * planeY;
    if (Math.abs(det) < 1e-6) return;
    const invDet = 1 / det;
    sprites.length = 0;
    const lim = fogDist * 1.3;

    const consider = (obj, type) => {
      const sx = obj.x - player.x;
      const sy = obj.y - player.y;
      const ty = invDet * (-planeY * sx + planeX * sy);
      if (ty < 0.2 || ty > lim) return;
      const tx = invDet * (dirY * sx - dirX * sy);
      sprites.push({ obj, type, tx, ty });
    };
    for (const it of S.items) if (!it.collected) consider(it, 0);
    for (const h of S.hazards) consider(h, 1);
    for (const o of S.scenery) consider(o, 2);
    sprites.sort((a, b) => b.ty - a.ty);

    for (const s of sprites) {
      const { obj, type, tx, ty } = s;
      const lineH = RH / ty;
      const screenX = (RW / 2) * (1 + tx / ty);
      let wUnits, hUnits, zUnits;
      let shapeFn;
      if (type === 0) {
        const bob = Math.sin(t * 2 + obj.phase) * 0.04;
        wUnits = 0.34; hUnits = 0.34; zUnits = 0.2 + bob;
        const model = obj.data.model;
        const c = obj.data.color;
        const rar = obj.data.rarity;
        const spin = Math.cos(t * 1.6 + obj.phase);
        shapeFn = (u, v, out) => {
          const sv = BR.collect.shape(model, u / (0.35 + 0.65 * Math.abs(spin) + 0.0001) , v);
          if (sv <= 0) {
            if (rar >= 2) {
              const g = 1 - Math.hypot(u, v) * 1.1;
              if (g > 0) { out[0] = c[0]; out[1] = c[1]; out[2] = c[2]; return g * 0.3 * (0.6 + 0.4 * Math.sin(t * 3 + obj.phase)); }
            }
            return 0;
          }
          const k = Math.min(1.35, sv);
          out[0] = Math.min(255, c[0] * k); out[1] = Math.min(255, c[1] * k); out[2] = Math.min(255, c[2] * k);
          return 1;
        };
      } else if (type === 2) {
        const K = BR.world.KINDS[obj.kind];
        wUnits = K.ww; hUnits = K.hh; zUnits = obj.z != null ? obj.z : K.z;
        shapeFn = (u, v, out) => BR.world.pixel(obj, u, v, t, out);
      } else {
        const K = BR.hazards.KINDS[obj.kind];
        wUnits = K.ww; hUnits = K.hh; zUnits = K.z;
        shapeFn = (u, v, out) => BR.hazards.pixel(obj, u, v, t, out);
      }
      const sH = lineH * hUnits;
      const sW = (RW / (2 * FOV * ty)) * wUnits;
      const floorY = horizon + lineH / 2;
      const bottom = floorY - lineH * zUnits;
      const top = bottom - sH;
      const x0 = Math.max(0, Math.floor(screenX - sW / 2));
      const x1 = Math.min(RW - 1, Math.floor(screenX + sW / 2));
      const y0 = Math.max(0, Math.floor(top));
      const y1 = Math.min(RH - 1, Math.floor(bottom));
      if (sW < 1 || sH < 1) continue;
      const fog = Math.min(1, Math.pow(ty / fogDist, 1.3));
      const inv = 1 - fog;
      for (let x = x0; x <= x1; x++) {
        if (ty >= zBuffer[x]) continue;
        const u = ((x - (screenX - sW / 2)) / sW) * 2 - 1;
        for (let y = y0; y <= y1; y++) {
          const v = ((y - top) / sH) * 2 - 1;
          const a = shapeFn(u, v, tmp);
          if (a <= 0) continue;
          const idx = y * RW + x;
          const base = buf32[idx];
          const cr = tmp[0] * inv + fogR * fog;
          const cg = tmp[1] * inv + fogG * fog;
          const cb = tmp[2] * inv + fogB * fog;
          const ia = 1 - a;
          const nr = Math.min(255, ((base & 255) * ia + cr * a) | 0);
          const ng = Math.min(255, (((base >>> 8) & 255) * ia + cg * a) | 0);
          const nb = Math.min(255, (((base >>> 16) & 255) * ia + cb * a) | 0);
          buf32[idx] = (255 << 24) | (nb << 16) | (ng << 8) | nr;
        }
      }
    }
  }

  // ☆ Translucent Sector Minimap (square cells, centered) ☆
  function renderMinimap() {
    if (!S.showMap || S.hudMode !== 0) return;
    const w = mapCanvas.width;
    const h = mapCanvas.height;
    // Window of VIEW×VIEW cells centred on the subject (maps can be 51×51)
    const VIEW = 21;
    const cell = Math.min(w, h) / VIEW;
    const cx0 = S.player.x - VIEW / 2;
    const cy0 = S.player.y - VIEW / 2;
    const ox = -cx0 * cell;
    const oy = -cy0 * cell;
    const ink = S.level.ink.join(", ");

    mapCtx.clearRect(0, 0, w, h);

    const xa = Math.max(0, Math.floor(cx0));
    const xb = Math.min(S.mapW - 1, Math.ceil(cx0 + VIEW));
    const ya = Math.max(0, Math.floor(cy0));
    const yb = Math.min(S.mapH - 1, Math.ceil(cy0 + VIEW));
    for (let y = ya; y <= yb; y++) {
      for (let x = xa; x <= xb; x++) {
        if (!S.explored[y][x]) continue;
        mapCtx.fillStyle = "rgba(" + ink + ", " + (S.grid[y][x] === 0 ? 0.28 : 0.08) + ")";
        mapCtx.fillRect(ox + x * cell, oy + y * cell, cell - 0.5, cell - 0.5);
      }
    }

    const dot = (x, y, style, r) => {
      if (x < xa || x > xb + 1 || y < ya || y > yb + 1) return;
      if (!S.explored[Math.floor(y)] || !S.explored[Math.floor(y)][Math.floor(x)]) return;
      mapCtx.fillStyle = style;
      mapCtx.beginPath();
      mapCtx.arc(ox + x * cell, oy + y * cell, r, 0, Math.PI * 2);
      mapCtx.fill();
    };
    for (const it of S.items) if (!it.collected) dot(it.x, it.y, "rgba(255, 215, 90, 0.9)", cell * 0.22);
    for (const hz of S.hazards) dot(hz.x, hz.y, "rgba(255, 70, 70, 0.9)", cell * 0.26);

    const pulse = 0.5 + 0.5 * Math.sin(S.elapsed * 4);
    if (S.exitSeen) {
      mapCtx.fillStyle = "rgba(255, 244, 178, " + (0.45 + pulse * 0.5) + ")";
      mapCtx.beginPath();
      mapCtx.arc(ox + (S.exitX + 0.5) * cell, oy + (S.exitY + 0.5) * cell, cell * (0.34 + pulse * 0.14), 0, Math.PI * 2);
      mapCtx.fill();
    }

    if (S.special && S.homeInfo) {
      mapCtx.fillStyle = "rgba(255, 170, 190, 0.85)";
      mapCtx.fillRect(ox + (S.homeInfo.doorX - 0.3) * cell, oy + (S.homeInfo.doorY + 0.1) * cell, cell * 1.6, cell * 0.8);
    }

    const px = ox + S.player.x * cell;
    const py = oy + S.player.y * cell;
    mapCtx.strokeStyle = "rgba(" + ink + ", 0.72)";
    mapCtx.lineWidth = 1.4;
    mapCtx.beginPath();
    mapCtx.moveTo(px, py);
    mapCtx.lineTo(px + Math.cos(S.player.angle) * cell * 1.15, py + Math.sin(S.player.angle) * cell * 1.15);
    mapCtx.stroke();

    mapCtx.fillStyle = "#ffffff";
    mapCtx.beginPath();
    mapCtx.arc(px, py, 2.6, 0, Math.PI * 2);
    mapCtx.fill();
  }

  BR.renderer = { canvas, mapCanvas, renderFrame, renderMinimap, updateMotes };
})();
