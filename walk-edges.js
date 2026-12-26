// 바닥과 바닥의 경계 마감: 차도와 보도 사이 경계석, 잔디밭을 두르는 녹지 경계석, 골목 가장자리의 콘크리트 측구, 포장이 바뀌는 자리의 띠돌.
// 줄 자리와 높이는 tools/make_edges.py 가 다 만든 장면의 바닥을 재서 assets/walk/edges/<장면>.json 에 적어 둬요. 여기서는 걷는 사람 둘레의 칸만 그때그때 돌을 놓고, 멀어지면 치워요.
// 눈에 보이는 마감일 뿐이라 걸을 곳 지도에는 들어가지 않아요(턱이 낮아 발에 걸리지 않아요).
import * as THREE from "three";
const TILE = 40, STONE = 121;   // 121: 다듬은 돌 결(walk-3d.js churchSurface)
const lin = (hex, k = 1) => new THREE.Color(hex).multiplyScalar(k);
// 종류마다: 폭(왼쪽·오른쪽 가운데 어느 바닥 쪽으로 놓는지는 바닥 종류로), 두 바닥 위로 솟는 높이, 돌 길이, 빛깔
const GRASS = 0, ASPH = 1;
const KIND = [
  { w: .17, up: .016, flat: .034, unit: 1, tone: .13, col: lin("#c3c0b7"), side: (c) => c !== ASPH },          // 0 차도–보도: 화강석 경계석(보도 쪽)
  { w: .13, up: .032, flat: .04, unit: 1, tone: .12, col: lin("#b7b4aa"), side: (c) => c === GRASS },          // 1 잔디–포장: 녹지 경계석(잔디 쪽)
  { w: .27, up: .011, flat: .011, unit: 2, tone: .10, col: lin("#a5a299"), side: (c) => c === ASPH, lay: true },   // 2 골목–마당: 콘크리트 측구(골목 쪽)
  { w: .12, up: .011, flat: .011, unit: 1.2, tone: .10, col: lin("#a9a69c"), side: null, lay: true },           // 3 포장이 바뀌는 자리: 낮은 띠돌(가운데)
  { w: .5, up: .012, flat: .012, unit: .55, tone: 0, col: null, side: (c) => c !== GRASS, fringe: true },       // 4 풀밭–흙: 흙 위로 들쭉날쭉 자라 나온 풀 가장자리(자로 그은 듯한 줄이 보이지 않게)
];
const STEP = { ...KIND[3], w: .15, up: .012, unit: 1, lay: false };
export async function loadEdges(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`경계 자료를 받지 못했어요 (${r.status})`); const d = await r.json(), out = []; let q = 0;
  d.k.forEach(([kind, a, b, closed, ...grass], i) => { const n = d.n[i], P = new Float32Array(n * 4); let x = 0, z = 0, u = 0, v = 0; for (let e = 0; e < n; e++, q += 4) { x += d.p[q]; z += d.p[q + 1]; u += d.p[q + 2]; v += d.p[q + 3]; P.set([x * .01, z * .01, u * .002, v * .002], e * 4); } if (KIND[kind]) out.push({ kind, a, b, closed, P, n, grass }); });
  out.walls = (d.w || []).map((q) => q.map((v) => v * .01));   // 몸이 뚫고 지나가던 울타리·놀이 기구·상자의 자리 [x0, z0, x1, z1, 아래, 위] (tools/check/walls.py): 걸을 곳 지도에서 막아요
  out.fill = (d.q || []).map((a) => { const n = (a.length - 4) / 3, P = new Float32Array(n * 3); let x = 0, y = 0, z = 0; for (let i = 0; i < n; i++) { x += a[4 + i * 3]; y += a[5 + i * 3]; z += a[6 + i * 3]; P.set([x * .01, y * .002, z * .01], i * 3); } return { c: a.slice(0, 4), P }; });   // 덮는 조각 [빛깔·재질 번호, 세모 …]
  return out;
}
/** 줄의 종류·놓는 쪽·꼭짓점마다 안쪽 방향(모서리는 두 선이 만나는 자리로 이어 맞춰요). 쓰는 줄만 그때그때 셈해요 */
function plan(L) {
  if (L.N) return L; let K = KIND[L.kind]; const { P, n } = L, N = new Float32Array(n * 2); let left = K.side ? (K.side(L.a) ? 1 : -1) : 0;
  if (L.kind === 3) { let d = 0; for (let i = 0; i < n; i++) d += P[i * 4 + 2] - P[i * 4 + 3]; if (Math.abs(d / n) > .03) { K = STEP; left = d > 0 ? 1 : -1; } }   // 높이가 다른 두 포장: 높은 쪽 가장자리에 턱돌
  const dir = (i) => { const j = i + 1, x = P[j * 4] - P[i * 4], z = P[j * 4 + 1] - P[i * 4 + 1], l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
  for (let i = 0; i < n; i++) {
    const a = i > 0 ? dir(i - 1) : L.closed ? dir(n - 2) : null, b = i < n - 1 ? dir(i) : L.closed ? dir(0) : null, p = a || b, q = b || a; let x = -(p[1] + q[1]), z = p[0] + q[0]; const l = Math.hypot(x, z);
    if (l < .35) { N[i * 2] = -q[1]; N[i * 2 + 1] = q[0]; continue; } x /= l; z /= l; const k = 1 / Math.max(.5, x * -q[1] + z * q[0]); N[i * 2] = x * k; N[i * 2 + 1] = z * k;
  }
  L.N = N; L.K = K; L.left = left; return L;
}
const count = (L, i) => { const P = L.P, o = i * 4, l = Math.hypot(P[o + 4] - P[o], P[o + 5] - P[o + 1]); return l < .02 ? 0 : Math.max(1, Math.round(l / (KIND[L.kind].unit))); };
/** 줄 하나를 칸마다 나눠 적어요: [줄 번호, 토막 번호, 첫 돌, 끝 돌, 돌 수] — 돌 모양은 칸을 지을 때 셈해요 */
function sort(L, li, at) {
  const P = L.P; for (let i = 0; i < L.n - 1; i++) { const c = count(L, i), o = i * 4; let T0 = null, s0 = 0;
    for (let s = 0; s < c; s++) { const t = (s + .5) / c, T = at(P[o] + (P[o + 4] - P[o]) * t, P[o + 1] + (P[o + 5] - P[o + 1]) * t); if (T !== T0) { if (T0) T0.seg.push(li, i, s0, s, c); T0 = T; s0 = s; } } if (T0) T0.seg.push(li, i, s0, c, c); }
}
function build(T, list, mat) {
  const pos = [], nor = [], col = [], ix = [];
  const quad = (a, b, c, d, n, C) => { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; if ((uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2] < 0) [b, d] = [d, b]; const o = pos.length / 3; for (const p of [a, b, c, d]) { pos.push(p[0], p[1], p[2]); nor.push(n[0] * 127, n[1] * 127, n[2] * 127, 0); col.push(C.r * 255, C.g * 255, C.b * 255, STONE); } ix.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  const C = new THREE.Color(), D = new THREE.Color();
  for (let e = 0; e < T.seg.length; e += 5) { const L = plan(list[T.seg[e]]), i = T.seg[e + 1], c = T.seg[e + 4], { P, N, K, left } = L, o = i * 4, dx = P[o + 4] - P[o], dz = P[o + 5] - P[o + 1], len = Math.hypot(dx, dz), l = len / c;
   for (let s = T.seg[e + 2]; s < T.seg[e + 3]; s++) {
    const f = [s, s + 1].map((v) => { const t = v / c, h = v === 0 ? [N[i * 2], N[i * 2 + 1]] : v === c ? [N[i * 2 + 2], N[i * 2 + 3]] : [-dz / len, dx / len]; return [P[o] + dx * t, P[o + 1] + dz * t, P[o + 2] + (P[o + 6] - P[o + 2]) * t, P[o + 3] + (P[o + 7] - P[o + 3]) * t, h[0], h[1]]; });
    if (K.fringe) {
      const c = L.grass?.length ? L.grass : [58, 82, 18], wide = (x, z) => { const h = Math.abs(Math.sin(x * 91.7 + z * 47.3) * 9631.7) % 1, big = .5 + .5 * Math.sin(x * .9 + z * 1.3) * Math.cos(x * .37 - z * .61); return .05 + .20 * big + .13 * h; };
      const node = (t) => { const p = f[0].map((v, q) => v + (f[1][q] - v) * t), w = wide(p[0], p[1]) * left, yl = left < 0 ? p[3] : p[2]; return [[p[0] - p[4] * .05 * left, Math.max(p[2], p[3]) + .014, p[1] - p[5] * .05 * left], [p[0] + p[4] * w, yl + .026, p[1] + p[5] * w]]; };
      let a = node(0); for (const t of [.22, .41, .63, .8, 1]) { const b = node(t), o = pos.length / 3, up = (b[0][0] - a[0][0]) * (b[1][2] - a[0][2]) - (b[0][2] - a[0][2]) * (b[1][0] - a[0][0]) < 0; for (const v of [a[0], b[0], b[1], a[1]]) { pos.push(...v); nor.push(0, 127, 0, 0); col.push(c[0], c[1], c[2], 123); } ix.push(...(up ? [o, o + 1, o + 2, o, o + 2, o + 3] : [o, o + 2, o + 1, o, o + 3, o + 2])); a = b; }
      continue;
    }
    const rnd = Math.abs(Math.sin(f[0][0] * 12.9898 + f[0][1] * 78.233) * 43758.5453) % 1; C.copy(K.col).multiplyScalar(1 + (rnd - .5) * K.tone * 2); D.copy(C).multiplyScalar(.80);
    const gap = K.lay ? 0 : Math.min(.006, l * .1) / l, E = [];
    for (const [t, g] of [[0, gap], [1, -gap]]) {
      const p = f[t], q = f[1 - t], m = p.map((v, i) => i < 4 ? v + (q[i] - v) * Math.abs(g) : v), [x, z, yl, yr, nx, nz] = m, hi = Math.max(yl, yr), flat = Math.abs(yl - yr) < .045, top = K.lay && left && !flat ? (left < 0 ? yr : yl) + K.up : hi + (flat ? K.flat : K.up);
      // 왼쪽(+): 줄의 진행 방향에서 왼쪽 바닥(a). 놓는 쪽으로 폭만큼
      const w0 = left ? (K.lay ? -.035 * left : 0) : -K.w / 2, w1 = left ? K.w * left : K.w / 2, in_ = left < 0 ? yr : yl, out = left < 0 ? yl : yr;   // in_: 돌이 얹히는 바닥, out: 건너편 바닥
      E.push({ a: [x + nx * w0, top, z + nz * w0], b: [x + nx * w1, K.lay && left ? in_ + K.up : top, z + nz * w1], in_, out, nx: nx * (left || 1), nz: nz * (left || 1) });
    }
    const [p, q] = E; quad(p.a, q.a, q.b, p.b, [0, 1, 0], C);
    if (K.lay) continue;
    const ln = Math.hypot(p.nx, p.nz) || 1, nx = p.nx / ln, nz = p.nz / ln;
    if (p.a[1] - p.out > .008) quad([p.a[0], p.out - .03, p.a[2]], [q.a[0], q.out - .03, q.a[2]], q.a, p.a, [-nx, 0, -nz], D);
    if (p.b[1] - p.in_ > .008) quad([p.b[0], p.in_ - .03, p.b[2]], [q.b[0], q.in_ - .03, q.b[2]], q.b, p.b, [nx, 0, nz], D);
  }}
  for (const [F, i0] of T.fill) { const c = F.c, P = F.P.subarray(i0, i0 + 9), o = pos.length / 3, up = (P[3] - P[0]) * (P[8] - P[2]) - (P[5] - P[2]) * (P[6] - P[0]) < 0; for (let i = 0; i < 9; i += 3) { pos.push(P[i], P[i + 1], P[i + 2]); nor.push(0, 127, 0, 0); col.push(...c); } ix.push(o, up ? o + 1 : o + 2, up ? o + 2 : o + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(nor), 4, true)); g.setAttribute("color", new THREE.BufferAttribute(new Uint8ClampedArray(col), 4, true));
  g.setIndex(pos.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(ix), 1) : new THREE.BufferAttribute(new Uint16Array(ix), 1)); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = false; m.matrixAutoUpdate = false; m.name = "walk-edges"; return m;
}
/** 걷는 사람 둘레 far m 안의 칸만 돌을 놓아요. 한 번에 두 칸씩만 새로 만들어 멈칫하지 않게 해요 */
export function edgeLayer(list, mat, far = 80) {
  const group = new THREE.Group(), tiles = new Map(); group.name = "walk-edges";
  const at = (x, z) => { const k = Math.floor(x / TILE) * 65536 + Math.floor(z / TILE); let T = tiles.get(k); if (!T) tiles.set(k, T = { seg: [], fill: [], mesh: null, x: (Math.floor(x / TILE) + .5) * TILE, z: (Math.floor(z / TILE) + .5) * TILE }); return T; };
  list.forEach((L, i) => sort(L, i, at)); for (const F of list.fill || []) for (let i = 0; i < F.P.length; i += 9) at((F.P[i] + F.P[i + 3] + F.P[i + 6]) / 3, (F.P[i + 2] + F.P[i + 5] + F.P[i + 8]) / 3).fill.push([F, i]);   // 이웃 바닥 사이에 낀 자투리를 덮는 조각
  const all = [...tiles.values()]; let lx = 1e9, lz = 1e9, more = false;
  const update = (x, z, now = false) => {
    if (!now && !more && Math.hypot(x - lx, z - lz) < 3) return; lx = x; lz = z; more = false; let left = now ? 1e9 : 2;
    const near = all.filter((T) => Math.hypot(T.x - x, T.z - z) < far + TILE).sort((a, b) => Math.hypot(a.x - x, a.z - z) - Math.hypot(b.x - x, b.z - z));
    for (const T of near) if (!T.mesh) { if (left-- <= 0) { more = true; break; } T.mesh = build(T, list, mat); group.add(T.mesh); }
    for (const T of all) if (T.mesh && Math.hypot(T.x - x, T.z - z) > far + TILE * 2.5) { T.mesh.removeFromParent(); T.mesh.geometry.dispose(); T.mesh = null; }
  };
  return { group, update, count: () => all.reduce((n, T) => n + T.seg.length / 5, 0) };
}
