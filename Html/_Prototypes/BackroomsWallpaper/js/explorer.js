/* ☆ Autonomous explorer: searches the unknown map, beelines to what it can see ☆ */
(() => {
  "use strict";
  const S = BR.state;
  const M = BR.maze;
  const status = () => BR.hud.statusLineEl;

  const HALF_WIDTH = 0.26;   // clearance used for straight-line checks
  const ITEM_SIGHT = 9;      // how far it notices items in a straight line
  const ITEM_PATH_MAX = 18;  // max walk (cells) it will detour for a known item

  const TURN_MAX = 1.5;      // max turn speed (rad/s); lower = calmer camera
  const TURN_EASE = 3;       // how quickly the turn speed ramps up/down
  const THINK_MIN = 0.6;     // thinking pause length (s)
  const THINK_MAX = 1.4;
  const THINK_COOLDOWN = 6;  // min seconds between pauses
  const THINK_LINES = ["hmm... which way?", "let me think...", "left or right...", "this way? maybe?", "hmm hm hm..."];
  const HOME_REST_MIN_S = 30;   // seconds resting inside before auto-continue
  const HOME_REST_MAX_S = 60;
  const HOME_SPEED = 0.55;      // relaxed stroll
  const HOME_LINES = ["so peaceful~", "the breeze is nice", "sunshine...", "I love it here", "purr purr~", "no more yellow..."];

  const center = (c) => c + 0.5;

  // ☆ Stop and "think": a brief pause with a gentle look around before choosing ☆
  function startThink() {
    const dur = BR.rnd(THINK_MIN, THINK_MAX);
    S.pauseLookTimer = dur;
    S.pauseLookTotal = dur;
    S.lookBaseAngle = S.player.angle;
    S.lookCooldown = THINK_COOLDOWN;
    BR.face.setMood("curious", dur, Math.random() < 0.3 ? BR.pick(THINK_LINES) : null);
  }

  // Pause when the plan changes to a different goal that needs a real change of heading
  // (never when the exit is in sight)
  function notePlan(key, path) {
    const prev = S.planKey;
    S.planKey = key;
    if (!prev || key === prev || key === "exit" || S.lookCooldown > 0 || S.pauseLookTimer > 0 || !path || !path.length) return;
    const n = path[Math.min(1, path.length - 1)];
    const a = Math.atan2(center(n.y) - S.player.y, center(n.x) - S.player.x);
    if (Math.abs(Math.atan2(Math.sin(a - S.player.angle), Math.cos(a - S.player.angle))) > 0.6) startThink();
  }

  // Hazards the subject has noticed and chooses to avoid
  function avoided(x, y) {
    for (const h of S.hazards) {
      if (h.armed && h.avoid && h.cx === x && h.cy === y && S.explored[y][x]) return true;
    }
    return false;
  }

  function pathTo(goal, maxLen) {
    const px = Math.floor(S.player.x);
    const py = Math.floor(S.player.y);
    return M.bfsKnown(px, py, goal, avoided, maxLen) || M.bfsKnown(px, py, goal, null, maxLen);
  }

  function nearestItem(requireSight) {
    const p = S.player;
    let best = null;
    let bestD = Infinity;
    for (const it of S.items) {
      if (it.collected || !S.explored[it.cy][it.cx]) continue;
      const d = Math.hypot(it.x - p.x, it.y - p.y);
      if (d >= bestD) continue;
      if (requireSight && (d > ITEM_SIGHT || !M.hasLOS(p.x, p.y, it.x, it.y, HALF_WIDTH))) continue;
      best = it;
      bestD = d;
    }
    return best;
  }

  // ☆ Home: a gentle state machine. garden -> toDoor -> inside -> leaving -> toPortal ☆
  const HOME_SIT_MIN = 4;
  const HOME_SIT_MAX = 9;

  function homeStatus(text) { status().textContent = text; }

  // Walk toward a cell centre along a BFS route; returns true on arrival
  function homeGo(dt, gx, gy) {
    const p = S.player;
    const key = gx + "," + gy;
    const gcx = center(gx);
    const gcy = center(gy);
    if (Math.hypot(gcx - p.x, gcy - p.y) < 0.2) { S.route = []; return true; }
    const sameCell = Math.floor(p.x) === gx && Math.floor(p.y) === gy;
    if (!sameCell && (S.homeGoalKey !== key || S.routeIdx >= S.route.length)) {
      S.homeGoalKey = key;
      S.route = pathTo((x, y) => x === gx && y === gy) || [];
      S.routeIdx = 0;
      if (!S.route.length) { S.homeGoalKey = null; return false; }
    }
    if (sameCell) { S.route = []; S.routeIdx = 0; S.homeGoalKey = null; }
    for (let k = 3; k >= 1; k--) {
      const n = S.route[S.routeIdx + k];
      if (n && M.hasLOS(p.x, p.y, center(n.x), center(n.y), HALF_WIDTH)) { S.routeIdx += k; break; }
    }
    const node = S.route[S.routeIdx];
    const tx = node ? center(node.x) : gcx;
    const ty = node ? center(node.y) : gcy;
    if (node && Math.hypot(tx - p.x, ty - p.y) < 0.14) { S.routeIdx++; return false; }
    const diff = turnToward(Math.atan2(ty - p.y, tx - p.x), dt);
    const align = BR.clamp((0.62 - Math.abs(diff)) / 0.4, 0, 1);
    const step = S.level.walkSpeed * BR.CONFIG.walkSpeedMult * HOME_SPEED * align * dt;
    const mx = Math.cos(p.angle) * step;
    const my = Math.sin(p.angle) * step;
    if (M.canStand(p.x + mx, p.y)) p.x += mx;
    if (M.canStand(p.x, p.y + my)) p.y += my;
    p.bobPhase += step * 5.2;
    S.totalDistance += step;

    if (align > 0.05) S.stuckTimer += dt;
    else { S.stuckTimer = 0; S.stuckX = p.x; S.stuckY = p.y; }
    if (S.stuckTimer > 1.5) {
      if (Math.hypot(p.x - S.stuckX, p.y - S.stuckY) < 0.15) { S.route = []; S.homeGoalKey = null; }
      S.stuckX = p.x;
      S.stuckY = p.y;
      S.stuckTimer = 0;
    }
    return false;
  }

  function pickStrollCell() {
    const p = S.player;
    for (let i = 0; i < 60; i++) {
      const x = BR.rndInt(2, S.mapW - 3);
      const y = BR.rndInt(2, S.mapH - 3);
      const d = Math.hypot(x + 0.5 - p.x, y + 0.5 - p.y);
      if (S.grid[y][x] === 0 && d >= 5 && d <= 16) return { x, y };
    }
    return null;
  }

  function setPhase(ph) { S.home.phase = ph; S.home.wait = 0; S.route = []; S.homeGoalKey = null; }

  function homeUpdate(dt) {
    const h = S.home;
    const p = S.player;
    if (!h || S.transition !== "none") return;
    const hi = S.homeInfo;

    switch (h.phase) {
      case "garden": {
        h.timer -= dt;
        if (h.sitting > 0) {
          h.sitting -= dt;
          h.sitClock = (h.sitClock || 0) + dt;
          turnToward(h.sitBase + Math.sin(h.sitClock * 0.7) * 0.9, dt);
          homeStatus("ENJOYING THE VIEW");
          if (h.sitting <= 0) h.target = null;
          break;
        }
        if (h.timer <= 0) { setPhase("toDoor"); BR.face.say("time for a rest at home~", 3); break; }
        if (!h.target) h.target = pickStrollCell();
        homeStatus("STROLLING // SAFE ZONE");
        if (!h.target || homeGo(dt, h.target.x, h.target.y)) {
          h.sitting = BR.rnd(HOME_SIT_MIN, HOME_SIT_MAX);
          h.sitClock = 0;
          h.sitBase = p.angle;
          BR.face.setMood(Math.random() < 0.5 ? "happy" : "sleepy", h.sitting, BR.pick(HOME_LINES));
          h.target = h.target || { x: 0, y: 0 };
        }
        break;
      }
      case "toDoor": {
        homeStatus("HEADING HOME");
        if (!h.arrived) {
          if (homeGo(dt, hi.frontX, hi.frontY)) h.arrived = true;
          break;
        }
        const diff = turnToward(-Math.PI / 2, dt);
        if (Math.abs(diff) < 0.12) {
          h.wait += dt;
          if (h.wait > 0.5) {
            h.arrived = false;
            setPhase("inside");
            h.restClock = 0;
            h.restGoal = BR.rnd(HOME_REST_MIN_S, HOME_REST_MAX_S);
            BR.interior.show();
            BR.face.setMood("happy", 4, "home sweet home... zzz");
          }
        }
        break;
      }
      case "inside": {
        h.restClock += dt;
        homeStatus(S.autoContinue ? "RESTING AT HOME" : "RESTING AT HOME // AUTO OFF");
        if (S.autoContinue && h.restClock >= h.restGoal) {
          BR.interior.hide();
          setPhase("leaving");
          p.x = center(hi.frontX);
          p.y = center(hi.frontY);
          p.angle = Math.PI / 2;
          BR.face.setMood("excited", 3, "ready for more treasure!");
        }
        break;
      }
      case "leaving": {
        homeStatus("READY FOR MORE TREASURE");
        h.wait += dt;
        if (h.wait > 1.2) setPhase("toPortal");
        break;
      }
      case "toPortal": {
        if (!S.autoContinue) { setPhase("toDoor"); break; }
        homeStatus("READY FOR MORE TREASURE");
        if (homeGo(dt, S.exitX, S.exitY)) {
          BR.face.setMood("sleepy", 3, "back to the yellow...");
          BR.game.beginExit(S.resumeIndex, "RE-ENTERING THE BACKROOMS");
        }
        break;
      }
    }
  }

  // ☆ Decide what to do next: exit in sight > items > known exit > explore ☆
  function plan() {
    const p = S.player;
    const exitX = center(S.exitX);
    const exitY = center(S.exitY);
    const exitDist = Math.hypot(exitX - p.x, exitY - p.y);

    if (exitDist <= S.level.fogDist * 1.25 && M.hasLOS(p.x, p.y, exitX, exitY, HALF_WIDTH)) {
      S.exitSeen = true;
      if (!S.direct || S.direct.kind !== "exit") BR.face.setMood("excited", 3, "The exit! Nya~!");
      S.direct = { x: exitX, y: exitY, kind: "exit" };
      S.route = [];
      status().textContent = "EXIT IN SIGHT";
      return;
    }

    const seen = nearestItem(true);
    if (seen) {
      S.direct = { x: seen.x, y: seen.y, kind: "item" };
      S.route = [];
      S.planKey = "i" + seen.cx + "," + seen.cy;
      status().textContent = "SOMETHING SHINY";
      return;
    }
    S.direct = null;

    const known = nearestItem(false);
    if (known) {
      const path = pathTo((x, y) => x === known.cx && y === known.cy, ITEM_PATH_MAX);
      if (path) {
        notePlan("i" + known.cx + "," + known.cy, path);
        S.route = path; S.routeIdx = 0; status().textContent = "GOING FOR A SHINY THING"; return;
      }
    }

    if (S.exitSeen && S.explored[S.exitY][S.exitX]) {
      const path = pathTo((x, y) => x === S.exitX && y === S.exitY);
      if (path) { notePlan("known-exit", path); S.route = path; S.routeIdx = 0; status().textContent = "HEADING FOR THE EXIT"; return; }
    }

    // Explore: stick with the current frontier cell until it's resolved
    let path = null;
    if (S.frontier && M.isFrontier(S.frontier.x, S.frontier.y)) {
      path = pathTo((x, y) => x === S.frontier.x && y === S.frontier.y);
    }
    if (!path) {
      S.frontier = null;
      path = pathTo((x, y) => M.isFrontier(x, y));
      if (path && path.length) S.frontier = path[path.length - 1];
    }
    if (path) {
      if (S.frontier) notePlan("f" + S.frontier.x + "," + S.frontier.y, path);
      S.route = path; S.routeIdx = 0;
    } else { S.route = []; }
    status().textContent = "EXPLORING CORRIDORS";
  }

  function checkInteractions() {
    const p = S.player;
    for (const it of S.items) {
      if (!it.collected && Math.hypot(it.x - p.x, it.y - p.y) < 0.5) BR.game.collect(it);
    }
    for (const h of S.hazards) {
      if (h.armed && Math.hypot(h.x - p.x, h.y - p.y) < 0.42) {
        BR.game.hazardHit(h);
        if (S.transition === "out") return true;
      }
    }
    if (!S.special && Math.hypot(center(S.exitX) - p.x, center(S.exitY) - p.y) < 0.6) {
      BR.game.reachExit();
      return true;
    }
    return false;
  }

  function turnToward(targetAngle, dt) {
    const diff = Math.atan2(Math.sin(targetAngle - S.player.angle), Math.cos(targetAngle - S.player.angle));
    const desired = BR.clamp(diff * 2.0, -TURN_MAX, TURN_MAX);
    S.turnVel = (S.turnVel || 0) + (desired - (S.turnVel || 0)) * Math.min(1, dt * TURN_EASE);
    S.player.angle += S.turnVel * dt;
    return diff;
  }

  function updateExplorer(dt) {
    if (S.paused || S.transition === "out") return;
    const p = S.player;

    if (S.special) { homeUpdate(dt); return; }

    S.levelTime += dt;
    if (BR.CONFIG.LEVEL_TIMEOUT_SEC > 0 && S.levelTime > BR.CONFIG.LEVEL_TIMEOUT_SEC) {
      BR.game.triggerExit("SECTOR UNSTABLE // SHIFTING");
      return;
    }

    S.visionTimer -= dt;
    if (S.visionTimer <= 0) { M.castVision(); S.visionTimer = 0.18; }

    if (checkInteractions()) return;

    if (S.manualTimer > 0) {
      S.manualTimer -= dt;
      status().textContent = "TOUCH OVERRIDE // AUTO RESUMES";
      if (S.manualTimer <= 0) { S.route = []; S.direct = null; S.planTimer = 0; }
      return;
    }

    if (S.lookCooldown > 0) S.lookCooldown -= dt;

    // ☆ Thinking pause: stand still, glance around a little ☆
    if (S.pauseLookTimer > 0) {
      S.pauseLookTimer -= dt;
      const elapsed = (S.pauseLookTotal || 1) - S.pauseLookTimer;
      turnToward(S.lookBaseAngle + Math.sin(elapsed * 2.4) * 0.3, dt);
      status().textContent = "THINKING...";
      return;
    }

    S.planTimer -= dt;
    if (S.planTimer <= 0 || (!S.direct && S.routeIdx >= S.route.length)) {
      plan();
      S.planTimer = 0.3;
    }

    let tx;
    let ty;
    if (S.direct) {
      tx = S.direct.x;
      ty = S.direct.y;
    } else if (S.routeIdx < S.route.length) {
      // Cut corners: jump ahead to the furthest upcoming node we can see directly
      for (let k = 3; k >= 1; k--) {
        const n = S.route[S.routeIdx + k];
        if (n && M.hasLOS(p.x, p.y, center(n.x), center(n.y), HALF_WIDTH)) { S.routeIdx += k; break; }
      }
      const node = S.route[S.routeIdx];
      tx = center(node.x);
      ty = center(node.y);
      if (Math.hypot(tx - p.x, ty - p.y) < 0.14) {
        S.routeIdx++;
        const next = S.route[S.routeIdx];
        if (next && !S.special && S.lookCooldown <= 0 && M.countOpenNeighbors(node.x, node.y) >= 3) {
          const a = Math.atan2(center(next.y) - p.y, center(next.x) - p.x);
          if (Math.abs(Math.atan2(Math.sin(a - p.angle), Math.cos(a - p.angle))) > 0.5) startThink();
        }
        return;
      }
    } else {
      S.route = [];
      return;
    }

    const dx = tx - p.x;
    const dy = ty - p.y;
    const diff = turnToward(Math.atan2(dy, dx), dt);

    // Walk only when facing roughly the right way; otherwise turn in place
    const align = BR.clamp((0.62 - Math.abs(diff)) / 0.4, 0, 1);
    const step = S.level.walkSpeed * BR.CONFIG.walkSpeedMult * (S.special ? HOME_SPEED : 1) * align * dt;
    const mx = Math.cos(p.angle) * step;
    const my = Math.sin(p.angle) * step;

    if (M.canStand(p.x + mx, p.y)) p.x += mx;
    if (M.canStand(p.x, p.y + my)) p.y += my;

    p.bobPhase += step * 5.2;
    S.totalDistance += step;
    M.markExplored(p.x, p.y);

    // ☆ Stuck detection: re-plan from scratch if barely moving (turning in place doesn't count) ☆
    if (align > 0.05) S.stuckTimer += dt;
    else { S.stuckTimer = 0; S.stuckX = p.x; S.stuckY = p.y; }
    if (S.stuckTimer > 1.5) {
      if (Math.hypot(p.x - S.stuckX, p.y - S.stuckY) < 0.15) {
        S.route = [];
        S.direct = null;
        S.frontier = null;
        S.planTimer = 0;
      }
      S.stuckX = p.x;
      S.stuckY = p.y;
      S.stuckTimer = 0;
    }
  }

  BR.explorer = { updateExplorer };
})();
