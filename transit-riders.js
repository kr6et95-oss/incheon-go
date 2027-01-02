// INCHEON GO! — 차 안에서 타고 내리는 손님
//   내릴 역이 가까워지면 자리에서 일어나 문 앞에 가서 서고, 문이 열리면 내려서 승강장(보도)을 걸어가요. 타는 사람은 문 옆에서 기다리다가 내리는 사람이 먼저 내린 뒤에 들어와 빈자리에 앉아요.
//   새 사람을 더 만들지 않고, 승강장을 걷던 그 사람이 그대로 차 안으로 들어와요(transit-station.js 의 걷는 사람과 몸을 주고받아요). 그래서 더 무거워지지 않아요.
//   좌표는 모두 차 모형의 것: x 오른쪽, z 뒤쪽(맨 앞이 0), 바닥 높이는 FL(z).
const TAU = Math.PI * 2, turn = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a)), ease = (q) => q * q * (3 - 2 * q);
/** 타고 내리는 손님이 쓸 자리를 미리 비워 둬요: 처음부터 앉아 있을 자리 n 개와 빈자리 m 개. 돌려주는 값: { sit, free, near(s): 이 자리나 바로 옆자리인가요 } */
export function reserve(seats, { n, m, seed, z0, z1, bus }) {
  const r = (k) => { const v = Math.sin((seed + 3) * 7.13 + k * 41.7) * 43758.5453; return v - Math.floor(v); }, ok = seats.map((s, k) => ({ s, k, o: r(k) })).filter(({ s }) => !s.end && !s.prio && s.z > z0 && s.z < z1 && (!bus || s.z < 7 || Math.abs(s.x) < .6)).sort((a, b) => a.o - b.o), got = [];
  for (const { s } of ok) { if (got.length >= n + m) break; if (got.every((q) => Math.hypot(q.x - s.x, q.z - s.z) > (bus ? .9 : 1.36))) got.push(s); }
  if (bus) got.sort((a, b) => a.z - b.z); const w = Math.min(m, Math.max(1, Math.floor(got.length / 3))), sit = got.slice(w), free = got.slice(0, w); return { sit, free, near: (s) => got.some((q) => q === s || Math.hypot(q.x - s.x, q.z - s.z) < .7) };
}
/** o: { P, lit(몸, "car" | "out"), root 차 모형, model, R reserve 의 결과, seats [{ free }] (model.seats 와 같은 차례), ups 서 있는 사람들 [{x, z}], bus, doors [z…], DX 문턱의 x, FL(z), seed } */
export function makeRiders(o) {
  const { P, root, model, R, bus, FL } = o, G = new root.constructor(), live = [], seatOf = new Map(model.seats.map((s, k) => [s, o.seats[k]])), pool = R.free.slice(), seen = []; root.add(G); G.userData.dyn = true; let plan = null, E = { x: 0, z: 2.5 };
  const front = (s) => (bus ? [Math.sign(s.x || 1) * .2, s.z - .2] : [s.x + Math.sin(s.yaw) * .46, s.z + Math.cos(s.yaw) * .46]), doorOf = (z, L) => L.reduce((a, b) => (Math.abs(b - z) < Math.abs(a - z) ? b : a), L[0]);
  const put = (r) => { const s = r.off || 0; r.W.o.position.set(r.x - Math.cos(r.yaw) * s, r.y ?? FL(r.z), r.z + Math.sin(r.yaw) * s); r.W.o.rotation.set(0, r.yaw, 0); };
  const seatPut = (r) => { if (r.off) r.off *= .8; const s = r.seat, q = ease(r.q), f = front(s), d = r.W.sit(r.q); r.x = f[0] + (s.x - f[0]) * q; r.z = f[1] + (s.z - f[1]) * q; r.y = FL(r.z) * (1 - q) + (s.y - d) * q; r.yaw = s.yaw; put(r); };
  const shade = (W) => { const m = o.shade?.(); if (!m) return null; W.o.add(m); return m; };
  const add = (W, st) => { const r = { W, st, x: 0, z: 0, y: null, yaw: 0, q: 0, k: 0, t: 0, path: null, seat: null }; W.o.userData.dyn = true; G.add(W.o); o.lit(P.plainWalk(W), "car"); W.o.visible = true; r.sh = shade(W); live.push(r); return r; };
  R.sit.forEach((s, k) => { const W = P.walker(G, P.fresh((o.seed || 0) * 3 + 17 + k * 29, "walk", null, seen)); if (!W.ms) return; const r = add(W, "sit"); r.seat = s; r.q = 1; seatOf.get(s).free = false; seatPut(r); });
  // 길: 통로 가운데로, 서 있는 사람 옆에서는 반대쪽으로 비켜서
  const lane = (z) => { let x = 0; if (bus && z > 7.1) return 0; for (const u of o.ups) if (Math.abs(u.z - z) < .9 && Math.abs(u.x) < .75) x = bus ? (u.x < 0 ? Math.max(x, u.x + .44) : Math.min(x, u.x - .44)) : x - Math.sign(u.x) * .2; const m = bus ? .34 : .24; return Math.max(-m, Math.min(m, x)); };
  const along = (z0, z1) => { const L = [], n = Math.max(1, Math.ceil(Math.abs(z1 - z0) / .9)); for (let k = 0; k <= n; k++) { const z = z0 + ((z1 - z0) * k) / n; L.push([lane(z), z]); } return L; };
  const clear = (p) => { let a = p[0]; for (const b of p.slice(1)) { const dx = b[0] - a[0], dz = b[1] - a[1], l = dx * dx + dz * dz || 1e-6, near = (x, z) => { const u = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / l)); return Math.hypot(a[0] + dx * u - x, a[1] + dz * u - z); }; if (near(E.x, E.z) < .62 || o.ups.some((u) => near(u.x, u.z) < .3)) return false; a = b; } return true; };
  const spot = (sd, D, n) => { const busy = o.ups.some((u) => Math.hypot(u.x - sd * 1.06, u.z - D - .23) < .5); return bus ? [sd * .62, D + (n ? .3 : -.2)] : [sd * .74, busy ? D - .34 : D + (n % 2 ? .3 : -.3) * (n ? 1 : .6)]; };   // 문 앞에 서는 자리
  const outWay = (s, sd, D, n) => { const f = front(s), q = spot(sd, D, n); return [f, ...along(f[1], D + (f[1] > D ? .5 : -.5) * (bus ? .6 : 1)), q]; };
  const inWay = (s, sd, D, x0) => { const f = front(s), a = bus ? [[sd * .5, D], [0, D + .62]] : [[sd * .8, D], [lane(D), D + Math.sign(f[1] - D) * .3]]; return [[x0, D], ...a, ...along(a[1][1], f[1]).slice(1), f]; };
  /** 한 걸음. 길 끝에 닿으면 참 */
  const walk = (r, dt, v = 1.12) => {
    const p = r.path; if (!p?.length) return true; let b = p[0], dx = b[0] - r.x, dz = b[1] - r.z, d = Math.hypot(dx, dz); while (d < .06 && p.length > 1) { p.shift(); b = p[0]; dx = b[0] - r.x; dz = b[1] - r.z; d = Math.hypot(dx, dz); }
    const want = Math.atan2(dx, dz), a = turn(r.yaw, want); if (d > .03) r.yaw += Math.sign(a) * Math.min(Math.abs(a), dt * (2.2 + Math.abs(a) * 4));
    const ex = E.x - r.x, ez = E.z - r.z, me = Math.hypot(ex, ez), ahead = me < .95 && ex * dx + ez * dz > 0; r.held = ahead ? (r.held || 0) + dt : Math.max(0, (r.held || 0) - dt);   // 내가 길을 막고 있으면 잠깐 기다려 줘요
    // 마주 오는 사람과는 서로 오른쪽으로 비켜 지나고, 서 있는 사람은 빈 쪽으로 돌아가고, 앞사람이 느리면 기다려요
    let mate = false, off = 0; const hx = d > .01 ? dx / d : 0, hz = d > .01 ? dz / d : 1; for (const q of live) if (q !== r && q.st !== "sit" && d > .12) { const mx = q.x - r.x, mz = q.z - r.z, f = mx * hx + mz * hz, sd = mz * hx - mx * hz; if (f < -.15 || f > 1.5 || Math.abs(sd) > .62) continue; if (q.k > .2 && Math.sin(q.yaw) * hx + Math.cos(q.yaw) * hz > .2) { if (f > 0 && f < .7) mate = true; } else off = q.k > .2 ? .27 : (sd > 0 ? -1 : 1) * .3; }
    r.off = (r.off || 0) + (off - (r.off || 0)) * Math.min(1, dt * 4);
    const go = Math.abs(a) > 1.1 || (ahead && r.held < 2.2) || (mate && (r.mate = (r.mate || 0) + dt) < 2.5) ? 0 : p.length > 1 || d > .35 ? 1 : .55; if (!mate) r.mate = 0; r.k += (go - r.k) * Math.min(1, dt * 7); const m = Math.min(d, v * r.k * dt); if (d > 1e-4) { r.x += (dx / d) * m; r.z += (dz / d) * m; }
    r.a = (r.a ?? r.W.a) + (m / r.W.stride) * TAU; r.W.step(r.a, r.k); put(r); r.W.o.visible = me > .42; if (d - m < .03 && p.length === 1) { r.path = null; return true; } return false;
  };
  const rest = (r, dt, yaw) => { if (r.off) r.off *= Math.exp(-dt * 4); const a = turn(r.yaw, yaw); r.yaw += Math.sign(a) * Math.min(Math.abs(a), dt * 3.4); if (r.k > 0) { r.k = Math.max(0, r.k - dt * 5); r.W.step(r.a ?? 0, r.k); } put(r); r.W.o.visible = Math.hypot(E.x - r.x, E.z - r.z) > .42; };
  const leave = (r) => { live.splice(live.indexOf(r), 1); r.sh?.removeFromParent(); };
  return {
    live, group: G, plan: () => plan,
    /** 다음에 설 곳이 창밖에 섰어요. port: { sd 문이 열리는 쪽(±1), outs: 내릴 수 있는 문 [z], max 내릴 수 있는 사람 수, give(몸, 문 z): 내린 사람을 승강장이 넘겨받기 } */
    arrive(port) { plan = { ...port, off: [] }; },
    depart() { plan = null; },
    /** left: 설 때까지 남은 시간(초, 모르면 큰 값), open: 문이 열린 만큼 0~1, want: 문을 여는 중인가요, eye: 내 자리 [x, z] */
    tick(dt, { left, open, want, eye }) {
      E.x = eye[0]; E.z = eye[1];
      if (plan && !plan.set && (left < 15 || open > .3)) {   // 누가 내리고 누가 탈지: 가까운 문으로, 내가 길을 막지 않는 데로
        plan.set = true; const sits = live.filter((r) => r.st === "sit"), nOff = Math.min(sits.length, plan.max ?? 2, o.low ? 1 : 2);
        if (nOff) for (const r of sits.sort((a, b) => Math.min(60, b.t) - Math.min(60, a.t) + 14 * (Math.sin(a.seat.z * 9.1 + openN) - Math.sin(b.seat.z * 9.1 + openN)))) { if (plan.off.length >= nOff) break; const D = doorOf(r.seat.z, plan.outs), w = outWay(r.seat, plan.sd, D, plan.off.filter((q) => q.D === D).length); if (D == null || !clear(w)) continue; plan.off.push(r); r.D = D; r.way = w; r.late = plan.off.length * .9; }
        openN++;
      }
      for (const r of live.slice()) {
        r.t += dt;
        if (r.st === "sit") { if (plan?.off.includes(r) && left < 12.5 - r.late) { r.st = "rise"; r.t = 0; } else { const far = Math.hypot(E.x - r.x, E.z - r.z); r.W.o.visible = far > .5; } }
        else if (r.st === "rise") { r.q = Math.max(0, r.q - dt / 1.15); seatPut(r); if (r.q <= 0) { const q = seatOf.get(r.seat); q.free = true; pool.push(r.seat); r.seat = null; r.y = null; r.st = "go"; r.path = r.way.slice(1); r.W.q = 0; r.W.step(0, 0); } }
        else if (r.st === "go") { if (walk(r, dt)) { r.st = "door"; r.t = 0; } }
        else if (r.st === "door") { const sd = plan?.sd ?? 1; rest(r, dt, sd * Math.PI / 2); if (plan && want && open > .86 && plan.outs.includes(r.D)) { r.st = "off"; r.path = [[sd * (o.DX - .3), r.D + (r.z - r.D) * .6], [sd * (o.DX + (bus ? .42 : .06)), r.D + (r.z - r.D) * .5]]; r.sd = sd; } }
        else if (r.st === "off") { const past = r.x * r.sd > o.DX - .12; if (!want && !past && open < .7) { r.st = "go"; r.path = [spot(r.sd, r.D, 0)]; continue; } if (bus) r.y = FL(r.z) + (o.SY - FL(r.z)) * Math.max(0, Math.min(1, (r.x * r.sd - o.DX + .2) / .5)); if (walk(r, dt, 1.25) || (past && !plan)) { leave(r); if (plan) plan.give(r.W, r.D, r); else r.W.o.removeFromParent(); } }
        else if (r.st === "on") { if (bus) { r.y = o.SY + (FL(r.z) - o.SY) * Math.max(0, Math.min(1, (o.DX + .1 - r.x * r.sd) / .4)); if (r.x * r.sd < o.DX - .4) r.y = null; } if (walk(r, dt)) { r.st = "sitting"; r.t = 0; r.k = 0; r.y = null; } }
        else if (r.st === "sitting") { const a = turn(r.yaw, r.seat.yaw); if (Math.abs(a) > .12) { rest(r, dt, r.seat.yaw); continue; } r.q = Math.min(1, r.q + dt / 1.05); seatPut(r); if (r.q >= 1) { r.st = "sit"; r.t = 0; } }
      }
    },
    /** 타는 사람이 기다리면 좋을 문들: 빈자리나 곧 빌 자리가 가까운 문부터 */
    gates(doors) { const c = new Map(doors.map((d) => [d, 0])); for (const s of [...pool, ...live.filter((r) => r.st === "sit").map((r) => r.seat)]) { const d = doorOf(s.z, doors); if (d != null) c.set(d, c.get(d) + 1); } return doors.filter((d) => c.get(d) && Math.abs(d - E.z) > 1.2).sort((a, b) => c.get(b) - c.get(a) || a - b); },
    /** 탈 사람이 앉을 자리 하나(문 D 에서 길이 트인 데). 없으면 null */
    want(sd, D) { const s = pool.filter((q) => seatOf.get(q).free && Math.abs(q.z - D) < (bus ? 9 : 6) && Math.hypot(q.x - E.x, q.z - E.z) > .9 && clear(inWay(q, sd, D, sd * (o.DX + .2)))).sort((a, b) => Math.abs(a.z - D) - Math.abs(b.z - D))[0]; if (!s) return null; pool.splice(pool.indexOf(s), 1); seatOf.get(s).free = false; return s; },
    back(s) { pool.push(s); seatOf.get(s).free = true; },
    /** 승강장에서 문턱까지 걸어온 사람을 차 안으로 맞아요 */
    board(W, seat, D, sd) { const r = add(W, "on"); r.sd = sd; r.seat = seat; r.x = sd * (o.DX + .1); r.z = D; r.yaw = -sd * Math.PI / 2; r.k = .9; r.a = W.a; r.path = inWay(seat, sd, D, sd * (o.DX + .1)).slice(1); put(r); return r; },
    free() { for (const r of live) r.W.o.removeFromParent(); live.length = 0; G.removeFromParent(); },
  };
}
let openN = 0;
