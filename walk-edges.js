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
  { w: .8, unit: .8, blend: true },      // 4 풀밭–흙: 풀이 듬성듬성해지며 흙으로 번지는 띠(잘라 붙인 듯한 줄이 보이지 않게)
  { w: .55, unit: .8, blend: true },     // 5 흙–포장: 흙이 포장 위로 얇게 흩어진 띠
  { w: .4, unit: 1, slope: true, tone: .12, col: lin("#bdb9b0"), side: null },   // 6 길 어귀: 길에서 차도로 비스듬히 눕힌 낮춤 경계석(폭과 높은 쪽은 자료에 적혀 있어요)
];
const STEP = { ...KIND[3], w: .15, up: .012, unit: 1, lay: false };
export async function loadEdges(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`경계 자료를 받지 못했어요 (${r.status})`); const d = await r.json(), out = []; let q = 0, h = 0;
  d.k.forEach(([kind, a, b, closed, ...grass], i) => { const n = d.n[i], P = new Float32Array(n * 4); let x = 0, z = 0, u = 0, v = 0; for (let e = 0; e < n; e++, q += 4) { x += d.p[q]; z += d.p[q + 1]; u += d.p[q + 2]; v += d.p[q + 3]; P.set([x * .01, z * .01, u * .002, v * .002], e * 4); } if (!KIND[kind]) return; const L = { kind, a, b, closed, P, n }; if (KIND[kind].blend) { L.ca = grass.slice(0, 4); L.cb = grass.slice(4, 8); L.H = Float32Array.from({ length: n * 4 }, () => (d.b?.[h++] || 0) * .002); } if (KIND[kind].slope) { L.w = grass[0] * .01; L.hi = grass[1]; } out.push(L); });   // H: 줄에서 양옆으로 조금·폭만큼 떨어진 땅이 줄보다 얼마나 높은지 [왼쪽 둘, 오른쪽 둘]
  out.walls = (d.w || []).map((q) => q.map((v) => v * .01));   // 몸이 뚫고 지나가던 울타리·놀이 기구·상자의 자리 [x0, z0, x1, z1, 아래, 위] (tools/check/walls.py): 걸을 곳 지도에서 막아요
  out.fill = (d.q || []).map((a) => { const n = (a.length - 4) / 3, P = new Float32Array(n * 3); let x = 0, y = 0, z = 0; for (let i = 0; i < n; i++) { x += a[4 + i * 3]; y += a[5 + i * 3]; z += a[6 + i * 3]; P.set([x * .01, y * .002, z * .01], i * 3); } return { c: a.slice(0, 4), P }; });   // 덮는 조각 [빛깔·재질 번호, 세모 …]
  for (const L of out) if (L.w) for (let i = 0; i < L.n - 1; i++) { plan(L); const [a, b, c, e] = [...slope(L, i, 0), ...slope(L, i, 1)]; out.fill.push({ lift: true, P: Float32Array.of(...a, ...b, ...e, ...a, ...e, ...c) }); }   // 눕힌 경계석도 보이는 높이로 디뎌요
  return out;
}
/** 눕힌 경계석: 줄의 i 번 토막에서 t 자리의 [높은 끝, 낮은 끝] */
function slope(L, i, t) {
  const { P, N, w, hi } = L, o = i * 4, u = i * 2, m = (a, b) => a + (b - a) * t, x = m(P[o], P[o + 4]), z = m(P[o + 1], P[o + 5]), yl = m(P[o + 2], P[o + 6]), yr = m(P[o + 3], P[o + 7]), nx = -hi * m(N[u], N[u + 2]), nz = -hi * m(N[u + 1], N[u + 3]);
  return [[x - nx * .05, (hi > 0 ? yl : yr) + .032, z - nz * .05], [x + nx * w, (hi > 0 ? yr : yl) + .024, z + nz * w]];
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
/** 줄 첫머리부터 꼭짓점까지의 거리 */
const run = (L) => { const o = new Float32Array(L.n); for (let i = 1; i < L.n; i++) o[i] = o[i - 1] + Math.hypot(L.P[i * 4] - L.P[i * 4 - 4], L.P[i * 4 + 1] - L.P[i * 4 - 3]); L.len = o[L.n - 1]; return o; };
const count = (L, i) => { const P = L.P, o = i * 4, l = Math.hypot(P[o + 4] - P[o], P[o + 5] - P[o + 1]); return l < .02 ? 0 : Math.max(1, Math.round(l / (KIND[L.kind].unit))); };
/** 줄 하나를 칸마다 나눠 적어요: [줄 번호, 토막 번호, 첫 돌, 끝 돌, 돌 수] — 돌 모양은 칸을 지을 때 셈해요 */
function sort(L, li, at) {
  const P = L.P; for (let i = 0; i < L.n - 1; i++) { const c = count(L, i), o = i * 4; let T0 = null, s0 = 0;
    for (let s = 0; s < c; s++) { const t = (s + .5) / c, T = at(P[o] + (P[o + 4] - P[o]) * t, P[o + 1] + (P[o + 5] - P[o + 1]) * t); if (T !== T0) { if (T0) T0.seg.push(li, i, s0, s, c); T0 = T; s0 = s; } } if (T0) T0.seg.push(li, i, s0, c, c); }
}
function build(T, list, mat, blend) {
  const pos = [], nor = [], col = [], ix = [];
  const quad = (a, b, c, d, n, C) => { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; if ((uy * vz - uz * vy) * n[0] + (uz * vx - ux * vz) * n[1] + (ux * vy - uy * vx) * n[2] < 0) [b, d] = [d, b]; const o = pos.length / 3; for (const p of [a, b, c, d]) { pos.push(p[0], p[1], p[2]); nor.push(n[0] * 127, n[1] * 127, n[2] * 127, 0); col.push(C.r * 255, C.g * 255, C.b * 255, STONE); } ix.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  const C = new THREE.Color(), D = new THREE.Color();
  for (let e = 0; e < T.seg.length; e += 5) { const L = plan(list[T.seg[e]]), i = T.seg[e + 1], c = T.seg[e + 4], { P, N, K, left } = L, o = i * 4, dx = P[o + 4] - P[o], dz = P[o + 5] - P[o + 1], len = Math.hypot(dx, dz), l = len / c;
   for (let s = T.seg[e + 2]; s < T.seg[e + 3]; s++) {
    const f = [s, s + 1].map((v) => { const t = v / c, h = v === 0 ? [N[i * 2], N[i * 2 + 1]] : v === c ? [N[i * 2 + 2], N[i * 2 + 3]] : [-dz / len, dx / len]; return [P[o] + dx * t, P[o + 1] + dz * t, P[o + 2] + (P[o + 6] - P[o + 2]) * t, P[o + 3] + (P[o + 7] - P[o + 3]) * t, h[0], h[1]]; });
    if (K.blend) {   // 두 바닥이 섞이는 띠: 가로로 다섯 점(바깥 끝은 비쳐서 둘레 땅과 이어져요). 어느 바닥으로 보일지는 blendShader 가 얼룩으로 골라요
      const { H, ca, cb } = L, B = T.mixer ||= { pos: [], nor: [], col: [], cob: [], mx: [], ix: [] }, o = B.pos.length / 3;
      const cap = (i0, v) => L.closed ? 1 : Math.min(1, (i0 ? L.len - v : v) / .7), base = L.at ||= run(L);   // 줄 끝에서는 서서히 사라져요(네모나게 잘린 끝이 보이지 않게)
      for (const p of f) { const t = p === f[0] ? s / c : (s + 1) / c, h = (q) => H[i * 4 + q] + (H[i * 4 + 4 + q] - H[i * 4 + q]) * t, v = base[i] + (base[i + 1] - base[i]) * t, k0 = Math.min(cap(0, v), cap(1, v));
        for (const [k, u, a] of [[1, 0, 0], [.42, 74, 255], [0, 128, 255], [-.42, 181, 255], [-1, 255, 0]]) { const y = k > 0 ? p[2] + h(k < 1 ? 0 : 1) : k < 0 ? p[3] + h(k > -1 ? 2 : 3) : Math.max(p[2], p[3]); B.pos.push(p[0] + p[4] * K.w * k, y + .014, p[1] + p[5] * K.w * k); B.nor.push(0, 127, 0, 0); B.col.push(...ca); B.cob.push(...cb); B.mx.push(u, a * k0); } }
      for (let e = 0; e < 4; e++) B.ix.push(o + e, o + e + 5, o + e + 1, o + e + 1, o + e + 5, o + e + 6);
      continue;
    }
    const rnd = Math.abs(Math.sin(f[0][0] * 12.9898 + f[0][1] * 78.233) * 43758.5453) % 1; C.copy(K.col).multiplyScalar(1 + (rnd - .5) * K.tone * 2); D.copy(C).multiplyScalar(.80);
    if (K.slope) {   // 비스듬한 윗면과 낮은 끝의 얇은 턱, 줄 양끝의 옆면
      const g = Math.min(.006, l * .1) / len, [a, b] = slope(L, i, s / c + g), [p, q] = slope(L, i, (s + 1) / c - g), h = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, ux = (b[0] - a[0]) / h, uz = (b[2] - a[2]) / h, r = (a[1] - b[1]) / h, k = 1 / Math.hypot(1, r), low = (v) => [v[0], v[1] - .05, v[2]];
      quad(a, p, q, b, [ux * r * k, k, uz * r * k], C); quad(low(b), low(q), q, b, [ux, 0, uz], D);
      for (const [e, A, B] of [[!i && !s, a, b], [i === L.n - 2 && s === c - 1, p, q]]) if (e) { const v = A === a ? -1 : 1; quad(low(B), [A[0], B[1] - .05, A[2]], A, B, [dx / len * v, 0, dz / len * v], D); }
      continue;
    }
    const tip = (t) => !L.closed && !K.lay && (t ? i === L.n - 2 && s === c - 1 : !i && !s);   // 줄이 끝나는 돌은 땅높이로 낮춰 놓아요(턱이 불쑥 끊기지 않게)
    const gap = K.lay ? 0 : Math.min(.006, l * .1) / l, E = [];
    for (const [t, g] of [[0, gap], [1, -gap]]) {
      const p = f[t], q = f[1 - t], m = p.map((v, i) => i < 4 ? v + (q[i] - v) * Math.abs(g) : v), [x, z, yl, yr, nx, nz] = m, hi = Math.max(yl, yr), flat = Math.abs(yl - yr) < .045, top = K.lay && left && !flat ? (left < 0 ? yr : yl) + K.up : tip(t) ? Math.min(hi, (left < 0 ? yr : yl) + .02) : hi + (flat ? K.flat : K.up);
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
  for (let e = 0; e < T.fill.length; e += 2) { const F = T.fill[e], i0 = T.fill[e + 1], c = F.c, P = F.P.subarray(i0, i0 + 9), o = pos.length / 3, ax = P[3] - P[0], ay = P[4] - P[1], az = P[5] - P[2], bx = P[6] - P[0], by = P[7] - P[1], bz = P[8] - P[2], d = ax * bz - az * bx, up = d < 0; let nx = 0, ny = 127, nz = 0;
    if (Math.abs(d) > .05 * Math.max(Math.hypot(ax, az), Math.hypot(bx, bz), Math.hypot(ax - bx, az - bz))) { const v = up ? 1 : -1, x = (ay * bz - az * by) * v, y = -d * v, z = (ax * by - ay * bx) * v, l = Math.hypot(x, y, z); if (y > .9 * l) { nx = x / l * 127; ny = y / l * 127; nz = z / l * 127; } }   // 비탈에서는 둘레 땅과 같은 밝기가 되도록 기울기대로(실낱 같은 세모는 반듯하게)
    for (let i = 0; i < 9; i += 3) { pos.push(P[i], P[i + 1], P[i + 2]); nor.push(nx, ny, nz, 0); col.push(...c); } ix.push(o, up ? o + 1 : o + 2, up ? o + 2 : o + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(nor), 4, true)); g.setAttribute("color", new THREE.BufferAttribute(new Uint8ClampedArray(col), 4, true));
  g.setIndex(pos.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(ix), 1) : new THREE.BufferAttribute(new Uint16Array(ix), 1)); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = false; m.matrixAutoUpdate = false; m.name = "walk-edges";
  if (T.mixer && blend) {
    const B = T.mixer, g = new THREE.BufferGeometry(); T.mixer = null; g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(B.pos), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Int8Array(B.nor), 4, true));
    g.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(B.col), 4, true)); g.setAttribute("colorB", new THREE.BufferAttribute(new Uint8Array(B.cob), 4, true)); g.setAttribute("mixv", new THREE.BufferAttribute(new Uint8Array(B.mx), 2, true)); g.setIndex(new THREE.BufferAttribute(new (B.pos.length / 3 > 65535 ? Uint32Array : Uint16Array)(B.ix), 1)); g.computeBoundingSphere();
    const b = new THREE.Mesh(g, blend); b.receiveShadow = true; b.matrixAutoUpdate = false; b.name = "walk-edges-mix"; b.renderOrder = 1; m.add(b);
  }
  return m;
}
/** 두 바닥이 섞이는 띠의 재질: 고운 얼룩으로 자리마다 한쪽 바닥을 골라 그 바닥의 결로 그려요(풀 포기와 흙이 엇갈려 번져요) */
export function blendShader(m) {
  const own = m.onBeforeCompile, key = m.customProgramCacheKey?.(); m.transparent = true; m.forceSinglePass = true; m.depthWrite = false; m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -6;
  m.onBeforeCompile = (sh, r) => {
    own.call(m, sh, r);
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nattribute vec4 colorB; attribute vec2 mixv; varying vec4 vColB; varying vec2 vMix;").replace("#include <begin_vertex>", "vColB = colorB; vMix = mixv;\n#include <begin_vertex>");
    if (!sh.vertexShader.includes("vMix = mixv")) sh.vertexShader = sh.vertexShader.replace("void main() {", "void main() {\nvColB = colorB; vMix = mixv;");
    sh.fragmentShader = sh.fragmentShader.replace(/\bvColor\b/g, "mixCol").replace("#include <color_fragment>", "diffuseColor *= mixCol;").replace("#include <opaque_fragment>", "diffuseColor.a = smoothstep(.0, .75, vMix.y);\n#include <opaque_fragment>")
      .replace("void main() {", `vec4 mixCol; varying vec4 vColB; varying vec2 vMix;
void main() {
  { vec2 q = vWalkPos.xz; float px = max(length(dFdx(q)), length(dFdy(q))), n = (wxNoise(q * 1.3 + 7.) - .5) * .50 + (wxNoise(q * 4.7 + 21.) - .5) * .36 * (1. - smoothstep(.05, .2, px)) + ((wxNoise(q * 15.) - .5) * .40 + (wxNoise(q * 41. + 3.) - .5) * .30) * (1. - smoothstep(.012, .05, px)), t = vMix.x + n;
    mixCol = t > .5 ? vColB : vColor; mixCol.rgb = mix(vColor.rgb, vColB.rgb, smoothstep(.36, .64, t)); }`);
  };
  m.customProgramCacheKey = () => key + "-mix"; return m;
}
/** 걷는 사람 둘레 far m 안의 칸만 돌을 놓아요. 한 번에 두 칸씩만 새로 만들어 멈칫하지 않게 해요 */
export function edgeLayer(list, mat, far = 80, blend = null) {
  const group = new THREE.Group(), tiles = new Map(); group.name = "walk-edges";
  const at = (x, z) => { const k = Math.floor(x / TILE) * 65536 + Math.floor(z / TILE); let T = tiles.get(k); if (!T) tiles.set(k, T = { seg: [], fill: [], mesh: null, x: (Math.floor(x / TILE) + .5) * TILE, z: (Math.floor(z / TILE) + .5) * TILE }); return T; };
  list.forEach((L, i) => sort(L, i, at)); for (const F of list.fill || []) if (!F.lift) for (let i = 0; i < F.P.length; i += 9) at((F.P[i] + F.P[i + 3] + F.P[i + 6]) / 3, (F.P[i + 2] + F.P[i + 5] + F.P[i + 8]) / 3).fill.push(F, i);   // 이웃 바닥 사이에 낀 자투리를 덮는 조각
  const all = [...tiles.values()]; let lx = 1e9, lz = 1e9, more = false;
  const update = (x, z, now = false) => {
    if (!now && !more && Math.hypot(x - lx, z - lz) < 3) return; lx = x; lz = z; more = false; let left = now ? 1e9 : 2;
    const near = all.filter((T) => Math.hypot(T.x - x, T.z - z) < far + TILE).sort((a, b) => Math.hypot(a.x - x, a.z - z) - Math.hypot(b.x - x, b.z - z));
    for (const T of near) if (!T.mesh) { if (left-- <= 0) { more = true; break; } T.mesh = build(T, list, mat, blend); group.add(T.mesh); }
    for (const T of all) if (T.mesh && Math.hypot(T.x - x, T.z - z) > far + TILE * 2.5) { T.mesh.removeFromParent(); T.mesh.traverse((o) => o.geometry.dispose()); T.mesh = null; }
  };
  return { group, update, count: () => all.reduce((n, T) => n + T.seg.length / 5, 0) };
}
