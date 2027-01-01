// 걷는 동네의 신호등: 실제와 같은 차례로 바뀌어요 (2027-01-01)
//   찻길: 초록 → 노랑(3초) → 빨강 → 초록   ·   보행: 빨강 → 초록 → 초록 깜빡임 → 빨강
// 자리는 모형에 구워 둔 신호등 눈을 tools/find_signals.mjs 가 찾아 data/walk-signals.json 에 적어 둔 것이에요. 그 눈 위에 불빛만 얹어요(그리기 1번).
// 네거리에서는 나란한 길끼리 함께 초록이고, 건널목은 그 길과 나란한 차가 갈 때(가로지르는 차가 설 때) 초록이에요.
// 시각은 기기 시계를 써서, 함께 걷는 친구들에게도 같은 신호가 보여요. 차마다 켜지는 시간은 어림한 값이에요.
import * as THREE from "three";
const GREEN = 22, YELLOW = 3, CLEAR = 2, PHASE = GREEN + YELLOW + CLEAR, WALK0 = 1, STEADY = 8, WALK1 = 20.5, NEAR = 42;
let all = null; const load = () => (all ||= fetch("./data/walk-signals.json?v=20270101-w459").then((r) => (r.ok ? r.json() : {})).catch(() => ({})));
const nameOf = (u) => String(u || "").split("/").pop().split("?")[0].replace(/\.glb$/, "");
/** 이 장면이 쓰는 모형들(둘레 동네 · 손으로 그린 구역)의 신호등 */
export async function loadSignals(...urls) { const D = await load(), out = { v: [], p: [] }; for (const u of urls) { const q = D[nameOf(u)]; if (q) { out.v.push(...q.v); out.p.push(...q.p); } } return out.v.length + out.p.length ? out : null; }

export function makeSignals(D) {
  const S = [...D.v.map((q) => ({ v: true, x: q[0], y: q[1], z: q[2], nx: q[3], nz: q[4] })), ...D.p.map((q) => ({ v: false, x: q[0], yr: q[1], y: q[2], z: q[3], nx: q[4], nz: q[5] }))];
  // 가까운 것끼리 한 교차로로 묶고, 첫 차 신호가 보는 쪽을 기준으로 두 갈래(0·1)로 나눠요
  const J = []; for (const s of S) { if (s.j) continue; const g = { list: [], off: 0 }, todo = [s]; J.push(g); s.j = g; while (todo.length) { const a = todo.pop(); g.list.push(a); for (const b of S) if (!b.j && Math.hypot(a.x - b.x, a.z - b.z) < NEAR) { b.j = g; todo.push(b); } } const a = g.list.find((q) => q.v) || { nx: -s.nz, nz: s.nx }; g.ax = a.nx; g.az = a.nz; g.off = Math.abs(Math.round(a.nx * 31 + g.list[0].x * 7 + g.list[0].z * 13)) % (PHASE * 2); for (const q of g.list) q.k = Math.abs(q.nx * g.ax + q.nz * g.az) > 0.707 ? 0 : 1; }
  const clock = (g) => ((Date.now() / 1000 + g.off) % (PHASE * 2) + PHASE * 2) % (PHASE * 2);
  /** 차 신호: "g" 초록 · "y" 노랑 · "r" 빨강 */
  const car = (s) => { const u = clock(s.j) - s.k * PHASE; return u < 0 || u >= PHASE ? "r" : u < GREEN ? "g" : u < GREEN + YELLOW ? "y" : "r"; };
  /** 보행 신호: "g" 초록 · "b" 깜빡임 · "r" 빨강 */
  const walk = (s) => { const u = clock(s.j) - s.k * PHASE; return u < WALK0 || u >= WALK1 ? "r" : u < WALK0 + STEADY ? "g" : "b"; };
  const ON = { r: new THREE.Color(0xff3626), y: new THREE.Color(0xffb400), g: new THREE.Color(0x22e07a) }, OFF = { r: new THREE.Color(0x2a0d0b), y: new THREE.Color(0x2b2009), g: new THREE.Color(0x0b2317) };
  const n = S.reduce((k, s) => k + (s.v ? 3 : 2), 0), geo = new THREE.CircleGeometry(1, 20), mat = new THREE.MeshBasicMaterial({ toneMapped: false, fog: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), im = new THREE.InstancedMesh(geo, mat, n), o = new THREE.Object3D(); im.name = "walk-signals-nowalk"; let i = 0;
  for (const s of S) { s.i = i; o.rotation.set(0, Math.atan2(s.nx, s.nz), 0); const tx = s.nz, tz = -s.nx;   // t: 신호등을 마주 보고 섰을 때 오른쪽(빨강이 왼쪽 끝)
    for (const [dt, y, r] of s.v ? [[-0.42, s.y, 0.165], [0, s.y, 0.165], [0.42, s.y, 0.165]] : [[0, s.yr, 0.13], [0, s.y, 0.13]]) { o.position.set(s.x + tx * dt + s.nx * 0.02, y, s.z + tz * dt + s.nz * 0.02); o.scale.setScalar(r); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, OFF.r); i++; } s.st = ""; }
  im.computeBoundingSphere(); im.castShadow = im.receiveShadow = false;
  const paint = () => { let ch = false; const blink = Date.now() % 1000 < 500; for (const s of S) { const st = s.v ? car(s) : (s.w = walk(s)) === "b" ? (blink ? "g" : "x") : s.w; if (st === s.st) continue; s.st = st; ch = true; if (s.v) ["r", "y", "g"].forEach((c, k) => im.setColorAt(s.i + k, st === c ? ON[c] : OFF[c])); else { im.setColorAt(s.i, st === "r" ? ON.r : OFF.r); im.setColorAt(s.i + 1, st === "g" ? ON.g : OFF.g); } } if (ch) im.instanceColor.needsUpdate = true; };
  paint(); const peds = S.filter((s) => !s.v), cars = S.filter((s) => s.v);
  // 건널목: 마주 보는 보행 신호 한 쌍 사이
  const cross = []; for (let a = 0; a < peds.length; a++) for (let b = a + 1; b < peds.length; b++) { const A = peds[a], B = peds[b], dx = B.x - A.x, dz = B.z - A.z, al = dx * A.nx + dz * A.nz, la = Math.abs(dx * A.nz - dz * A.nx); if (A.nx * B.nx + A.nz * B.nz < -0.85 && al > 5 && al < 42 && la < 7) cross.push({ A, B, L: Math.hypot(dx, dz), ux: dx / Math.hypot(dx, dz), uz: dz / Math.hypot(dx, dz) }); }
  /** 달리는 차의 길(점들과 잰 거리)에서, 지켜야 할 신호와 서는 자리 */
  const stopsOn = (at, len) => { const out = []; for (const s of cars) { let best = null; for (let d = 0; d <= len; d += 2) { const p = at(d), h = Math.hypot(p[0] - s.x, p[1] - s.z); if (h < 9 && (!best || h < best.h)) best = { h, d, p }; } if (!best) continue; const q = at(Math.min(len, best.d + 1)), e = at(Math.max(0, best.d - 1)), l = Math.hypot(q[0] - e[0], q[1] - e[1]) || 1; if (((q[0] - e[0]) * s.nx + (q[1] - e[1]) * s.nz) / l < -0.75 && best.d > 12) out.push({ s: best.d - 7.2, on: s }); } return out.length ? out : null; };

  // ── 소리와 한마디 ──────────────────────────────────────────────────────
  // 음향신호기(시각장애인을 위한 소리): 경찰청 규격의 차례 — '딩동댕' → "…녹색불이 켜졌습니다. 건너가도 좋습니다." → 귀뚜라미 소리 → 깜빡이면 "점멸 신호로 바뀌었습니다."
  let snd = null, near = null, was = "", tickAt = 0, chirpAt = 0, side = 1, told = 0, waited = new Map();
  const engine = async () => { if (snd) return snd; const m = await import("./transit-sound.js?v=20270101-w459"); return (snd = m.makeRideSound(() => window.IncheonSound?.context || null, () => { const q = window.IncheonSound?.settings; return q ? Math.min(1, Number(q.volume ?? 0.7) / 0.7) * Math.min(1, Number(q.sfxVol ?? 1)) : 1; })); };
  const speak = (say) => { const q = window.IncheonSound?.settings; if (q && (!q.sfx || !(q.volume > 0)) || window.speechSynthesis?.speaking) return; window.IncheonVoice?.announce?.([{ lang: "ko", say, show: say }]); };
  /** 매 장면: me 내 자리 · movers 움직이는 것들 · say(큰 글, 작은 글) 화면에 띄우는 한마디 */
  function tick(now, me, movers, say) {
    if (now > tickAt) {
      tickAt = now + 0.12; paint(); let d = 8; near = null; for (const s of peds) { const h = Math.hypot(s.x - me.x, s.z - me.z); if (h < d && Math.abs(s.y - 2.55 - me.y) < 3) { d = h; near = s; } }
      const st = near ? near.w : ""; if (st !== was) { const from = was; was = st; if (near) engine().catch(() => null); if (st === "g" && from === "r") { snd?.dingdong(0, 0.9); chirpAt = now + 5.2; setTimeout(() => speak("횡단보도에 녹색불이 켜졌습니다. 건너가도 좋습니다."), 1000); } else if (st === "b" && from === "g") speak("점멸 신호로 바뀌었습니다."); else if (st === "r" && !from && now > (waited.get(near.i) || 0)) { waited.set(near.i, now + 90); setTimeout(() => near?.w === "r" && speak("잠시만 기다려 주십시오."), 900); } }
      if (now > told) for (const c of cross) { const dx = me.x - c.A.x, dz = me.z - c.A.z, a = dx * c.ux + dz * c.uz, l = Math.abs(dx * c.uz - dz * c.ux); if (a < 2 || a > c.L - 2 || l > 3.6 || Math.abs(me.y - c.A.y + 2.55) > 2.5 || c.A.w === "g") continue; told = now + 12; if (c.A.w === "r") say?.("🚦 빨간불이에요!", "인도에서 초록불을 기다렸다가 건너요"); else if (a < 4 || a > c.L - 4) say?.("🚦 초록불이 깜빡여요", "새로 건너지 말고 다음 초록불을 기다려요"); break; }
    }
    if (near && snd && (near.w === "g" || near.w === "b") && now > chirpAt) { chirpAt = now + 1.5; side = -side; snd.cricket(side * 0.45, side > 0 ? 0.8 : 0.45); }   // 1초 울리고 0.5초 쉬어요. 이쪽과 건너편이 번갈아
    // 내 옆을 지나가는 차 소리
    if (movers) for (const it of movers) { if (it.kind !== "drive" || it.air || !it.obj) continue; const p = it.obj.position, dx = p.x - me.x, dz = p.z - me.z, h = dx * dx + dz * dz; if (h > 32 * 32) { it.rang = false; continue; } if (it.rang || h > 15 * 15 || it.v < 3) continue; it.rang = true; if (snd) { const yaw = me.yaw || 0, r = (dx * Math.cos(yaw) - dz * Math.sin(yaw)) / (Math.sqrt(h) || 1); snd.car({ v: it.v, near: Math.max(3, Math.sqrt(h) * 0.5), p0: Math.max(-0.9, Math.min(0.9, r)), vol: 0.8 }); } else engine().catch(() => null); }
  }
  return { mesh: im, tick, stopsOn, car, walk, list: S, cross, free() { geo.dispose(); mat.dispose(); im.dispose(); snd?.stop(); } };
}
