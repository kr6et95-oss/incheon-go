// INCHEON GO! — 역·열차·버스의 사람들과, 교통카드를 쥔 내 손
//   사람은 tools/people/*.py 가 미리 빚어 둔 모형(people.bin)이에요: 손가락 마디까지 이어진 몸, 옷 주름, 구석의 그늘(꼭짓점마다)이 들어 있어요.
//   여기서는 피부·머리·옷 색을 입히고, 얼굴과 몸을 짝지어 세워요. 걷는 사람은 뼈대(어깨·팔꿈치·엉덩이·무릎·발목)를 움직여요.
import * as THREE from "three";
const V = new URL(import.meta.url).search, D = new Map(), { makeGait } = await import(`./gait.js${V}`);
try {
  const buf = await (await fetch(new URL(`./data/people.bin${V}`, import.meta.url), { signal: AbortSignal.timeout?.(20000) })).arrayBuffer(), n = new DataView(buf).getUint32(4, true), o = 8 + n;
  for (const e of JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)))) { const u8 = (k, l) => new Uint8Array(buf, o + e[k], l); D.set(e.k, { ...e, p: new Uint16Array(buf, o + e.p, e.n * 3), o: new Int8Array(buf, o + e.o, e.n * 3), c: u8("c", e.n), a: u8("a", e.n), b: u8("b", e.n), i: new Uint16Array(buf, o + e.i, e.t * 3), w: e.w == null ? null : u8("w", e.n * 3) }); }
} catch (e) { console.warn("사람 모형을 불러오지 못했어요:", e); }   // 못 불러와도 역과 차는 그대로 움직여요(사람만 없어요)
export const ready = () => D.size > 0;

// 색 번호: 0 피부 1 머리 2 윗옷 3 아래옷 4 신발 5 밑창 6 지퍼·넥타이 7 가방·모자 8 검정 9 휴대폰 화면 10 흰색 11 입술 12 속옷(셔츠) 13 쇠 14 손톱 15 소맷부리
const BASE = [0xefc3a2, 0x3a2a22, 0x3b5f8f, 0x2b3442, 0xe4e1da, 0xf3f2ee, 0xc4c9ce, 0x3a4048, 0x1b1c20, 0xd6efff, 0xf8f7f4, 0xc9705f, 0xefece5, 0xc4cad0, 0xf6d6c6, 0x27528f], BLUSH = new THREE.Color(0xdf7f68);
/** 긴 머리와 묶은 머리: 등 뒤로 늘어진 머리카락이 외투나 깃을 뚫지 않게, 옷의 등 겉면 바로 뒤로 밀어 얹어요. 옷의 등 겉면은 세모꼴을 칸(1.2 cm)에 훑어서 재요 */
function drape(P, I, body, head) {
  const nk = body.m?.neck; if (!nk) return; const Q = 0.012, W = 52, H = 56, x0 = nk[0] - W * Q / 2, y0 = nk[1] + 0.12 - H * Q, B = new Float32Array(W * H).fill(9);
  for (let t = 0; t < body.t * 3; t += 3) {
    if (body.c[I[t]] === 7) continue;   // 책가방은 빼고 재요: 머리카락은 가방 위로 솟지 않고 등과 가방 사이로 들어가요
    const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3, ya = P[a + 1], yb = P[b + 1], yc = P[c + 1]; if (Math.max(ya, yb, yc) < y0 || Math.min(ya, yb, yc) > y0 + H * Q || Math.min(P[a + 2], P[b + 2], P[c + 2]) > nk[2] + 0.03) continue;
    const ax = P[a], bx = P[b], cx = P[c], d = (yb - yc) * (ax - cx) + (cx - bx) * (ya - yc); if (Math.abs(d) < 1e-9) continue;
    const i0 = Math.max(0, Math.ceil((Math.min(ax, bx, cx) - x0) / Q - 0.5)), i1 = Math.min(W - 1, Math.floor((Math.max(ax, bx, cx) - x0) / Q - 0.5)), j0 = Math.max(0, Math.ceil((Math.min(ya, yb, yc) - y0) / Q - 0.5)), j1 = Math.min(H - 1, Math.floor((Math.max(ya, yb, yc) - y0) / Q - 0.5));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = x0 + (i + 0.5) * Q, y = y0 + (j + 0.5) * Q, u = ((yb - yc) * (x - cx) + (cx - bx) * (y - yc)) / d, v = ((yc - ya) * (x - cx) + (ax - cx) * (y - yc)) / d; if (u < -0.01 || v < -0.01 || u + v > 1.01) continue; const z = u * P[a + 2] + v * P[b + 2] + (1 - u - v) * P[c + 2], k = j * W + i; if (z < B[k]) B[k] = z; }
  }
  for (let i = 0; i < head.n; i++) {
    if (head.c[i] !== 1) continue; const k = (body.n + i) * 3, x = P[k], y = P[k + 1], z = P[k + 2]; if (y > nk[1] + 0.10 || z > nk[2] + 0.005) continue;
    const ci = Math.floor((x - x0) / Q), cj = Math.floor((y - y0) / Q); let bz = 9; for (let q = -2; q <= 2; q++) for (let r = -6; r <= 2; r++) { const m = ci + q, n = cj + r; if (m >= 0 && n >= 0 && m < W && n < H) bz = Math.min(bz, B[n * W + m] + Math.max(0, -1 - r) * 0.004); }   // 깃 바로 위의 머리카락도 미리 물러나 있어야 깃 끝이 비집고 나오지 않아요
    if (bz > 8) continue; const lim = bz - 0.007 - Math.min(0.022, Math.max(0, nk[2] - 0.02 - z) * 0.16); if (z > lim) P[k + 2] = lim;
  }
}
/** 모형 하나를 색 입힌 기하로 바꿔요. mtx: 자리 바꿈(머리를 목에 얹을 때) */
function paint(names, pal, mtxs) {
  const L = names.map((k) => D.get(k)), nv = L.reduce((s, e) => s + e.n, 0), nt = L.reduce((s, e) => s + e.t, 0), P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), G = new Float32Array(nv), I = nv < 65536 ? new Uint16Array(nt * 3) : new Uint32Array(nt * 3);
  const col = BASE.map((h, k) => new THREE.Color(pal[k] ?? h)), c = new THREE.Color(), v = new THREE.Vector3(), nm = new THREE.Matrix3(); let o = 0, q = 0;
  L.forEach((e, j) => {
    const M = mtxs?.[j]; if (M) nm.getNormalMatrix(M);
    for (let i = 0; i < e.n; i++) {
      v.set(e.p[i * 3] * e.s[0] + e.lo[0], e.p[i * 3 + 1] * e.s[1] + e.lo[1], e.p[i * 3 + 2] * e.s[2] + e.lo[2]); if (M) v.applyMatrix4(M); const k = (o + i) * 3; P[k] = v.x; P[k + 1] = v.y; P[k + 2] = v.z;
      v.set(e.o[i * 3], e.o[i * 3 + 1], e.o[i * 3 + 2]); if (M) v.applyMatrix3(nm); v.normalize(); N[k] = v.x; N[k + 1] = v.y; N[k + 2] = v.z;
      const id = e.c[i], a = id === 9 ? 1.5 : 0.36 + 0.64 * (e.a[i] / 255); c.copy(col[id]); if (id === 0) c.lerp(BLUSH, (e.b[i] / 255) * 0.36);
      C[k] = c.r * a; C[k + 1] = c.g * Math.pow(a, 1.12); C[k + 2] = c.b * Math.pow(a, 1.2); G[o + i] = id === 8 || id === 9 || id === 13 ? 0.7 : id === 1 ? 0.13 : id === 0 || id === 14 ? 0.12 : 0.04;
    }
    for (let i = 0; i < e.t * 3; i++) I[q++] = e.i[i] + o; o += e.n;
  });
  if (L[1] && /long|pony/.test(names[1])) drape(P, I, L[0], L[1]);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("normal", new THREE.BufferAttribute(N, 3)); g.setAttribute("color", new THREE.BufferAttribute(C, 3)); g.setAttribute("aGl", new THREE.BufferAttribute(G, 1)); g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
export const skinMat = new THREE.MeshLambertMaterial({ vertexColors: true }); skinMat.userData.keep = true; skinMat.userData.people = true;   // 모든 사람이 같은 재질을 써서 한 번에 그려져요

// ── 차림새 ── [몸 모양, 어울리는 머리들]
const SKIN = [0xf2c9aa, 0xecbd9b, 0xe5b08b, 0xf5d3b8, 0xdca27c], HAIR = [0x33251e, 0x2a201c, 0x46322a, 0x5a3f2e, 0x2e2624, 0x6b4a34], GREY = [0xb9b8b4, 0xa3a29e, 0xcfcdc8, 0x8c8a86];
const COAT = [0x3d434d, 0xb49672, 0x5b5148, 0x74464c, 0x3f4d63, 0xd8cbb4, 0x4d5a45, 0x7b7f86], JACK = [0x3a4c68, 0x5f6c48, 0x3a3f48, 0x7a4a2e, 0x4a5a70, 0x2f6670, 0x345c55, 0x8f8a7e], PUFF = [0x3b4049, 0x2c4f86, 0x8f2e2a, 0xe7e2d6, 0x3f5b45, 0x5a4a7a, 0xc98a2b, 0x4a505a], HOOD = [0x9aa1a8, 0xd8b04c, 0x3d6fa8, 0xcf6a5a, 0xe9e5da, 0x4d7f62, 0x414853, 0x9a83bd], KNIT = [0xe9e2d4, 0xd9a3a3, 0x8fae9b, 0xb7c6da, 0xa8574c, 0x6b6f86, 0xe0c27a], SHIRT = [0xeef1f4, 0xb9cde2, 0xd9dfe4, 0xe8dccb];
const PANT = [0x36404f, 0x3f506b, 0x373c44, 0x5d5145, 0x46525f, 0x6f6a60, 0x2d3a52], SKIRT = [0x2a3448, 0x6d2a34, 0x3c3c40, 0x7c6a52, 0x4b5b4c], BAG = [0x2f5d9b, 0x23262b, 0x7b3a2c, 0x3c6a4a, 0xc9b48f, 0x8a2f38, 0xd9a43a], SNEAK = [0xe9e6df, 0x2a2c31, 0xbfc4c9, 0x7a6a58, 0x3c5a86], DRESS = [0x23201e, 0x3a2a20, 0x1c1c20];
const MH = ["m_short", "m_two", "m_glass", "m_cap", "m_short", "m_two"], FH = ["f_bob", "f_long", "f_pony", "f_beanie", "f_long"], KH = ["k_short", "k_long"];
const BODY = {   // [몸, 옷 색, 머리 무리, 치마?, 구두?, 고개 숙임]
  st_man: [JACK, "m"], st_coat: [COAT, "f", 0, 1, 0.34], st_strap: [JACK, "m", 0, 0, 0.3], st_pack: [HOOD, "k"], st_phone2: [PUFF, "m", 0, 0, 0.42], st_skirt: [KNIT, "f", 1, 1], st_pole: [PUFF, "m"], st_old: [JACK, "o", 0, 1],
  si_phone2: [PUFF, "m", 0, 0, 0.45], si_lap: [COAT, "f", 0, 1, 0.1], si_pack: [HOOD, "k", 0, 0, 0.12], si_knees: [JACK, "o", 0, 1, 0.05], si_arms: [JACK, "m", 0, 0, 0.42], si_skirt: [KNIT, "f", 1, 1, 0.4], si_shirt: [KNIT, "of", 0, 1, 0.05], drive: [SHIRT, "d", 0, 1, 0.06], pilot: [SHIRT, "d", 0, 1, 0.04],
  w_man: [JACK, "m"], w_coat: [COAT, "f", 0, 1], w_pack: [HOOD, "k"], w_puff: [PUFF, "m"],
};
export const POSE = { sit: ["si_phone2", "si_lap", "si_pack", "si_knees", "si_arms", "si_skirt", "si_shirt", "si_phone2"], stand: ["st_man", "st_coat", "st_phone2", "st_pack", "st_skirt", "st_old", "st_man", "st_phone2"], hold: ["st_strap", "st_pole", "st_strap"], walk: ["w_man", "w_coat", "w_pack", "w_puff"] };
const rnd = (s) => (n) => { const v = Math.sin(s * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); }, pick = (a, r) => a[Math.floor(r * a.length) % a.length];
function look(body, seed) {   // 씨앗마다 다른 차림: 색·머리·키
  const r = rnd(seed), [tops, who, skirt, dress, nod = 0] = BODY[body], old = who === "o" || who === "of", kid = who === "k" && r(21) < 0.45, skin = pick(SKIN, r(1)), head = who === "d" ? "m_short" : who === "o" ? "m_old" : who === "of" ? "f_old" : who === "f" ? pick(FH, r(2)) : who === "k" ? (kid ? pick(KH, r(2)) : pick(["m_two", "f_pony", "m_glass", "f_bob"], r(2))) : pick(MH, r(2)), fem = head[0] === "f" || head === "k_long";
  const top = who === "d" ? 0xbcd2e8 : pick(tops, r(3)), pal = { 0: skin, 1: old ? pick(GREY, r(4)) : pick(HAIR, r(4)), 2: top, 3: who === "d" ? 0x1f2733 : skirt ? pick(SKIRT, r(5)) : pick(PANT, r(5)), 4: dress ? pick(DRESS, r(6)) : pick(SNEAK, r(6)), 6: who === "d" ? 0x24406e : new THREE.Color(top).lerp(new THREE.Color(r(7) < 0.5 ? 0xf0f0f0 : 0x111111), 0.55).getHex(), 7: pick(BAG, r(8)), 11: fem ? 0xcb6c60 : new THREE.Color(skin).lerp(new THREE.Color(0xb85f52), 0.42).getHex() };
  return { head, pal, nod, k: kid ? 0.80 : fem ? 0.945 + r(9) * 0.04 : 0.975 + r(9) * 0.055, hs: kid ? 1.17 : 1.07, turn: (r(10) - 0.5) * 0.5, r };
}
const hm = (neck, nod, turn, s, lean = 0) => new THREE.Matrix4().makeTranslation(neck[0], neck[1] - 0.028, neck[2]).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(nod + lean * 0, turn, 0, "YXZ"))).multiply(new THREE.Matrix4().makeScale(s, s, s)).multiply(new THREE.Matrix4().makeTranslation(0, 0.15, 0.022));
/** 서 있거나 앉은 사람. "sit": 원점 = 앉는 면 가운데, 그 밖: 원점 = 발밑. 앞은 +z. opts: { body: 몸 이름, low: 멀리 있는 사람(가벼운 모형), drive, grab } */
/** 가까이 있는 사람끼리 얼굴·옷이 겹치지 않는 씨앗을 골라요. seen: 최근에 나온 사람들(이 함수가 채워요) */
export function fresh(seed, pose, body, seen) { let best = seed, bs = -1; for (let k = 0; k < 9; k++) { const s = seed + k * 37, b = body || pick(POSE[pose] || POSE.stand, rnd(s)(0)), K = look(b, s); let d = 0; for (const [i, q] of seen.entries()) { const w = i < 2 ? 3 : 1; d += (q.head !== K.head ? 2 * w : 0) + (q.top !== K.pal[2] ? 2 * w : 0) + (q.b !== b ? w : 0); } if (d > bs) { bs = d; best = s; } if (k === 0 && !seen.length) break; } const b = body || pick(POSE[pose] || POSE.stand, rnd(best)(0)), K = look(b, best); seen.unshift({ head: K.head, top: K.pal[2], b }); seen.length = Math.min(seen.length, 7); return best; }
export function human(parent, x, y, z, yaw, seed, pose = "sit", opts = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = yaw; parent.add(g); if (!D.size) return g; const r = rnd(seed), body = opts.body || (opts.drive ? "drive" : pick(POSE[pose] || POSE.stand, r(0))), K = look(body, seed), lo = opts.low ? ".lo" : "", b = D.get("b:" + body + lo), sit = body.startsWith("si") || body === "drive" || body === "pilot", G = opts.grab ? b?.m.g : null; if (!b) return g;   // grab: (x, z) 에 있는 손잡이·기둥을 손이 정확히 쥐도록 몸 자리를 거꾸로 셈해요
  if (G) { const c = Math.cos(yaw), q = Math.sin(yaw); g.position.x = x - (G[0] * c + G[2] * q); g.position.z = z - (G[2] * c - G[0] * q); }
  const m = new THREE.Mesh(paint(["b:" + body + lo, "h:" + K.head + lo], K.pal, [null, hm(b.m.neck, K.nod, opts.drive ? 0 : K.nod > 0.2 ? 0 : K.turn, K.hs)]), skinMat); g.add(m);
  if (sit && K.k < 0.9) { g.scale.setScalar(0.86); } else g.scale.setScalar(sit || G ? 1 : K.k); g.userData.people = true; return g;
}
// ── 걷는 사람: 뼈 13개(다리·팔 11 + 가슴·머리). 걸음은 gait.js 가 셈해요 ──
const PAR = [-1, 11, 1, 11, 3, 0, 5, 6, 0, 8, 9, 0, 11], CHEST = [0, 1.02, 0], GAITS = new Map();
const STAIRS = new Map();   // 계단 치수와 다리 길이가 같으면 걸음표를 같이 써요
function stairGait(J, st, s) { const key = `${J[5][1].toFixed(2)}|${(st.t / s).toFixed(2)}|${(st.h / s).toFixed(3)}|${st.up}`; if (!STAIRS.has(key)) STAIRS.set(key, makeGait({ thigh: J[5][1] - J[6][1], shank: J[6][1] - J[7][1], ankle: J[7][1], stand: J[5][1], stair: { t: st.t / s, h: st.h / s, up: st.up } })); return STAIRS.get(key); }
export function walker(parent, seed) {
  const o = new THREE.Group(); parent.add(o); if (!D.size) return { o, step() {}, rest() {} }; const r = rnd(seed), body = pick(POSE.walk, r(0)), K = look(body, seed), e = D.get("w:" + body), g = paint(["w:" + body, "h:" + K.head], K.pal, [null, hm(e.m.neck, 0.03, 0, K.hs)]), n = g.attributes.position.count, si = new Uint8Array(n * 4), sw = new Float32Array(n * 4), ss = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let i = 0; i < n; i++) {   // 골반에 붙어 있던 윗몸은 허리에서 가슴 뼈로 부드럽게 넘겨요(골반과 어깨가 엇갈려 돌게)
    if (i >= e.n) { si[i * 4] = 12; sw[i * 4] = 1; continue; } const w = e.w[i * 3 + 2] / 255, y = e.p[i * 3 + 1] * e.s[1] + e.lo[1], up = ss(0.93, 1.13, y); let c = 0; for (const [b, v] of [[e.w[i * 3], 1 - w], [e.w[i * 3 + 1], w]]) { if (v < 0.004) continue; if (b) { si[i * 4 + c] = b; sw[i * 4 + c++] = v; } else { if (up < 1) { si[i * 4 + c] = 0; sw[i * 4 + c++] = v * (1 - up); } if (up > 0) { si[i * 4 + c] = 11; sw[i * 4 + c++] = v * up; } } }
  }
  g.setAttribute("skinIndex", new THREE.BufferAttribute(si, 4)); g.setAttribute("skinWeight", new THREE.BufferAttribute(sw, 4));
  const J = [...e.m.J, CHEST, [0, e.m.neck[1] + 0.02, e.m.neck[2]]], B = J.map(() => new THREE.Bone()); J.forEach((q, k) => { const p = PAR[k]; if (p < 0) B[k].position.set(...q); else B[k].position.set(q[0] - J[p][0], q[1] - J[p][1], q[2] - J[p][2]); }); J.forEach((q, k) => { if (PAR[k] >= 0) B[PAR[k]].add(B[k]); });
  const m = new THREE.SkinnedMesh(g, skinMat); m.add(B[0]); m.updateMatrixWorld(true); m.bind(new THREE.Skeleton(B)); m.frustumCulled = false; o.add(m); o.scale.setScalar(K.k);
  const style = Math.floor(r(12) * 3), key = `${body}|${style}`; if (!GAITS.has(key)) GAITS.set(key, makeGait({ thigh: J[5][1] - J[6][1], shank: J[6][1] - J[7][1], ankle: J[7][1], stand: J[5][1], stride: [1.16, 1.22, 1.28][style] })); const G = GAITS.get(key), y0 = J[0][1] - J[5][1], arm = 0.72 + r(13) * 0.5, hx = J[8][0], r1 = Math.atan2(J[6][2] - J[5][2], J[5][1] - J[6][1]), r2 = Math.atan2(J[7][2] - J[6][2], J[6][1] - J[7][1]), LEN = J[5][1] - J[7][1];
  const W = { o, mesh: m, bones: B, stride: G.stride * K.k,   // 한 바퀴(두 걸음) 길이(m): 이만큼 나아갈 때 a 가 2π 만큼 커지면 발이 미끄러지지 않아요
    /** a: 걸음 자리(라디안), k: 걷는 정도 0~1 */
    step(a, k = 1, st = null) {   // st: 계단 { t, h, up, d 계단을 따라 간 거리(m), m 섞는 정도 0~1 }
      const p = a / 6.283185307, G2 = st ? stairGait(J, st, K.k) : null, m2 = st ? st.m : 0, ps = st ? (st.d / K.k + G2.x0 - st.t / K.k / 2) / G2.stride : 0, hy = st ? G.height(p, k) * (1 - m2) + G2.height(ps, 1) * m2 : G.height(p, k), M = G.body(p, k * (1 - m2), { arm }); if (st) { const M2 = G.body(ps, 0.7 * m2, { arm }); for (const q in M) M[q] += M2[q]; M.lean += (st.up > 0 ? 0.13 : -0.02) * m2; } B[0].position.set(M.sway, y0 + hy, 0); B[0].rotation.set(0, M.yaw, M.list); B[11].rotation.set(M.lean, M.twist, -M.list * 1.15); B[12].rotation.set(-M.lean * 0.8, -(M.yaw + M.twist) * 0.9, M.list * 0.15);
      for (const [b, q, s] of [[5, p, -1], [8, p + 0.5, 1]]) { const l = G.leg(q, k, hy); if (st) { const h1 = l.hip, k1 = l.knee, f1 = l.foot, l2 = G2.leg(ps + (s < 0 ? 0 : 0.5), 1, hy); l.hip = h1 + (l2.hip - h1) * m2; l.knee = k1 + (l2.knee - k1) * m2; l.foot = f1 + (l2.foot - f1) * m2; } const th = -(l.hip - r1), kn = -(l.hip - l.knee - r2) - th; B[b].rotation.set(th, -M.yaw * 0.8, (s * 0.052 - s * hx - M.sway) / LEN * k - M.list); B[b + 1].rotation.x = kn; B[b + 2].rotation.x = -l.foot - th - kn; }
      const A = (b, v, s) => { B[b].rotation.set(-v - 0.20, 0, s * (0.02 + 0.02 * k)); B[b + 1].rotation.x = 0.13 - (0.06 + 0.42 * Math.max(0, v + 0.05)) * k; }; A(1, M.armL, -1); A(3, M.armR, 1);
    }, rest() { W.step(0, 0); } };
  W.step(0, 0); return W;
}
/** 카드를 쥔 내 오른팔. 원점은 손목, 손가락은 -z. userData.card 에 카드 그림판을 붙여요 */
export function myArm({ skin = 0xefc3a2, top = 0x3b6fb0, cardMap = null, cardColor = 0x1b3f86 } = {}) {
  const G = new THREE.Group(), e = D.get("a:card"); if (!e) return G; const t = new THREE.Color(top); G.add(new THREE.Mesh(paint(["a:card"], { 0: skin, 2: top, 15: t.clone().multiplyScalar(0.72).getHex(), 14: new THREE.Color(skin).lerp(new THREE.Color(0xffe9e2), 0.55).getHex() }), new THREE.MeshLambertMaterial({ vertexColors: true })));
  const fw = new THREE.Vector3(...e.m.fw), N = new THREE.Vector3(...e.m.N), sh = new THREE.Shape(), w = 0.027, l = 0.0428, r = 0.0032; sh.moveTo(-w + r, -l); sh.lineTo(w - r, -l); sh.quadraticCurveTo(w, -l, w, -l + r); sh.lineTo(w, l - r); sh.quadraticCurveTo(w, l, w - r, l); sh.lineTo(-w + r, l); sh.quadraticCurveTo(-w, l, -w, l - r); sh.lineTo(-w, -l + r); sh.quadraticCurveTo(-w, -l, -w + r, -l);
  const cg = new THREE.ExtrudeGeometry(sh, { depth: 0.0012, bevelEnabled: false, curveSegments: 5 }), uv = cg.attributes.uv, ps = cg.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (ps.getY(i) + l) / (2 * l), (w - ps.getX(i)) / (2 * w)); const edge = new THREE.MeshLambertMaterial({ color: cardColor }), face = new THREE.MeshLambertMaterial(cardMap ? { map: cardMap } : { color: cardColor }), card = new THREE.Mesh(cg, [face, edge]);
  card.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(1, 0, 0), fw, N)); card.position.set(...e.m.o).addScaledVector(fw, 0.021).addScaledVector(N, -0.0016); G.add(card); G.userData = { card, fw, N, tip: card.position.clone().addScaledVector(fw, 0.02) }; return G;
}
