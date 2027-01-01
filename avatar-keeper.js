// INCHEON GO! — 우리 캐릭터 '등불지기'의 모양: 초롱을 닮은 둥근 머리, 아래로 퍼지는 종 모양 몸, 등불빛이 비친 눈, 가닥이 보이는 머리카락, 가슴에 다는 기억등.
//   avatar.js 가 뼈대와 옷을 만들고, 여기서 얼굴·머리카락·손·신발·기억등의 모양과 몸매(fit)를 맡아요. 모두 직접 셈해 만든 모양이에요(사진·남의 캐릭터를 베끼지 않았어요).
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mixv = (a, b, t) => a + (b - a) * t;
const HA = 0.172, HB = 0.165, HC = 0.16;                      // 머리 반지름(옆·위아래·앞뒤) — avatar.js 와 같아요

// ── 몸매 ────────────────────────────────────────────────────────────────────
// 옷과 몸은 예전 치수(엉덩이 0.46 · 목 0.835)로 만든 다음 fit() 이 새 몸매로 옮겨요: 다리는 짧게, 몸은 종처럼, 머리는 크게. 키는 그대로(약 1.2)라 문·의자·이름표가 모두 맞아요
export const SIZE = 1.078, LEG = 0.72, BODY = 0.9, DEEP = 1.15, HEAD = [1.24, 1.2];
export const SHANK = 0.2 * LEG * SIZE, THIGH = 0.18 * LEG * SIZE, ANKLE = 0.0769 * SIZE, HIPY = SHANK + THIGH + ANKLE, HEEL = -0.092 * SIZE, BALL = 0.126 * SIZE;
const LOW = HIPY / SIZE - 0.455 * BODY + 0.012, LIMB = [1.2 * SIZE, LEG * SIZE, 1.2 * SIZE], ARM = [1.16 * SIZE, 0.92 * SIZE, 1.16 * SIZE];
/** 몸통 굵기: 어깨는 좁고 아랫단은 넓게 */
export const bell = (y) => { const t = Math.min(1, Math.max(0, (y - 0.45) / 0.38)); return 1.16 - 0.24 * t * t + 0.05 * Math.sin(PI * t); };
const warp = (p) => { const k = bell(p.y) * SIZE; return p.set(p.x * k, (p.y * BODY + LOW) * SIZE, p.z * k * DEEP); };
const warpN = (n, p) => { const k = bell(p.y), d = (bell(p.y + 1e-3) - bell(p.y - 1e-3)) / 2e-3, x = n.x / k, z = n.z / (k * DEEP); return n.set(x, (n.y - p.x * d * x - p.z * d * DEEP * z) / BODY, z).normalize(); };   // 굽힌 몸에 맞춘 빛 방향
const FIT = new Map(), num = (m) => m.elements.map((v) => Math.round(v * 1e5)).join();
function remake(g, key, mtx, move, turn) {                     // 같은 모양을 같은 자리로 옮긴 것은 한 번만 만들어 모두 같이 써요
  const id = g.uuid + key + num(mtx); if (FIT.has(id)) return FIT.get(id);
  const o = g.clone(), P = o.attributes.position, N = o.attributes.normal, nm = new THREE.Matrix3().getNormalMatrix(mtx), p = V(), n = V(), q = V(), M = g.morphAttributes.position?.map((a) => a.clone());
  for (let i = 0; i < P.count; i++) {
    p.fromBufferAttribute(P, i).applyMatrix4(mtx); if (N) n.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); const at = p.clone();
    if (N) { turn(n, at); N.setXYZ(i, n.x, n.y, n.z); } move(p); P.setXYZ(i, p.x, p.y, p.z);
    M?.forEach((a) => { q.fromBufferAttribute(a, i); q.add(V().fromBufferAttribute(g.attributes.position, i)).applyMatrix4(mtx); move(q).sub(p); a.setXYZ(i, q.x, q.y, q.z); });   // 치마가 부푸는 모양도 같이
  }
  if (M) { o.morphAttributes.position = M; o.morphTargetsRelative = true; } o.boundingBox = null; o.boundingSphere = null; FIT.set(id, o); return o;
}
const ONE = new THREE.Matrix4();
/** 예전 치수로 만든 몸을 새 몸매로. userData.fin: 이미 새 치수인 조각(신발), userData.alt: 바꿔 낄 모양(주먹), userData.pivot: 제자리에서 흔들리는 조각(긴 치마), userData.rigid: 통째로 옮기기만 하는 묶음(기억등) */
export function fit({ body, head, legs, arms, lantern }) {
  const limb = (o, S, key) => {
    const mv = (p) => p.set(p.x * S[0], p.y * S[1], p.z * S[2]), tn = (n) => n.set(n.x / S[0], n.y / S[1], n.z / S[2]).normalize(), F = [SIZE, SIZE, SIZE];
    for (const c of o.children) {
      if (c === lantern) { mv(c.position); c.scale.setScalar(1.06 * SIZE); continue; }
      if (c.userData.raw) continue;                          // 이미 새 몸매의 치수로 빚은 모양(손·신발)
      if (!c.isMesh) { mv(c.position); limb(c, S, key); continue; }
      c.updateMatrix(); if (c.userData.fin) { c.geometry = remake(c.geometry, "f", c.matrix, (p) => p.multiplyScalar(F[0]), (n) => n); } else { if (c.userData.alt) c.userData.alt = remake(c.userData.alt, key, c.matrix, mv, tn); c.geometry = remake(c.geometry, key, c.matrix, mv, tn); }
      c.position.set(0, 0, 0); c.rotation.set(0, 0, 0); c.scale.set(1, 1, 1);
    }
  };
  legs.forEach((h, i) => { limb(h, LIMB, "l"); h.position.set((i ? 0.076 : -0.076) * SIZE, HIPY, 0); });
  arms.forEach((h, i) => { limb(h, ARM, "a"); h.position.set((i ? 0.137 : -0.137) * SIZE, (0.752 * BODY + LOW) * SIZE, 0); });
  for (const c of body.children) {
    if (c === head || arms.includes(c) || c.userData.raw) continue;
    if (!c.isMesh) { warp(c.position); c.scale.multiplyScalar(SIZE); continue; }
    c.updateMatrix(); const at = c.position.clone();
    if (c.userData.pivot) { const y0 = (at.y * BODY + LOW) * SIZE; c.geometry = remake(c.geometry, "p" + at.y.toFixed(3), c.matrix, (p) => { warp(p); p.y -= y0; return p; }, warpN); c.position.set(0, y0, 0); }
    else { c.geometry = remake(c.geometry, "b", c.matrix, warp, warpN); c.position.set(0, 0, 0); }
    c.rotation.set(0, 0, 0); c.scale.set(1, 1, 1);
  }
  head.position.set(0, (0.812 * BODY + LOW) * SIZE, 0); head.scale.set(HEAD[0] * SIZE, HEAD[1] * SIZE, HEAD[0] * SIZE);
}

// ── 모양 도구 (n: 자세함 배수를 곱해 주는 함수) ─────────────────────────────────────
const lathe = (pts, seg, zs = 1) => { let a = 0; for (let i = 0; i < pts.length; i++) { const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length]; a += x1 * y2 - x2 * y1; } return new THREE.LatheGeometry((a < 0 ? pts.slice().reverse() : pts).map(([r, y]) => new THREE.Vector2(r, y)), seg).scale(1, 1, zs); };
const ell = (a, b, c, w, h) => new THREE.SphereGeometry(1, w, h).scale(a, b, c);
const strip = (g) => { const o = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(o.attributes)) if (k !== "position" && k !== "normal") o.deleteAttribute(k); return o; };
const join = (L) => { const M = L.map(strip), g = mergeGeometries(M); M.forEach((q) => q.dispose()); return g; };
const put = (g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V(1, 1, 1)));

// ── 얼굴: 평평한 모양을 머리 겉면에 눌러 붙여요 ──────────────────────────────────────
const headZ = (x, y) => HC * Math.sqrt(Math.max(0.02, 1 - (x / HA) ** 2 - (y / HB) ** 2));
const onFace = (g, cx, cy, out, dome = null) => { const q = g.attributes.position; for (let i = 0; i < q.count; i++) { const x0 = q.getX(i), y0 = q.getY(i), x = cx + x0, y = cy + y0; q.setXYZ(i, x, y, headZ(x, y) + out + q.getZ(i) + (dome ? dome[2] * Math.max(0, 1 - (x0 / dome[0]) ** 2 - (y0 / dome[1]) ** 2) : 0)); } g.computeVertexNormals(); return g; };
// 양끝이 가늘어지는 붓 자국 (속눈썹·눈썹·입)
const stroke = (pts, r, end, seg, rs, rz = 0) => { const c0 = Math.cos(rz), s0 = Math.sin(rz), cv = new THREE.CatmullRomCurve3(pts.map(([x, y]) => V(x * c0 - y * s0, x * s0 + y * c0, 0))), g = new THREE.TubeGeometry(cv, seg, r, rs, false), q = g.attributes.position; for (let i = 0; i <= seg; i++) { const c = cv.getPointAt(i / seg), f = end + (1 - end) * Math.pow(Math.max(0, Math.sin(PI * i / seg)), 0.7); for (let j = 0; j <= rs; j++) { const v = i * (rs + 1) + j; q.setXYZ(v, c.x + (q.getX(v) - c.x) * f, c.y + (q.getY(v) - c.y) * f, q.getZ(v) * f * 0.7); } } return g; };
// 색이 번지는 둥근 판: paint(x, y) → [r, g, b(, a)] (화면 색 0~1), x·y 는 -1~1
const disc = (a, b, n, rings, paint, alpha = false) => {
  const P = [0, 0, 0], T = [[0, 0]], I = []; for (let r = 1; r <= rings; r++) for (let k = 0; k < n; k++) { const t = (k / n) * PI * 2, x = Math.cos(t) * r / rings, y = Math.sin(t) * r / rings; P.push(x * a, y * b, 0); T.push([x, y]); }
  for (let k = 0; k < n; k++) I.push(0, 1 + k, 1 + (k + 1) % n); for (let r = 1; r < rings; r++) for (let k = 0; k < n; k++) { const A = 1 + (r - 1) * n + k, B = 1 + (r - 1) * n + (k + 1) % n; I.push(A, A + n, B, B, A + n, B + n); }
  const C = [], c = new THREE.Color(); for (const [x, y] of T) { const q = paint(x, y); c.setRGB(q[0], q[1], q[2], THREE.SRGBColorSpace); C.push(c.r, c.g, c.b); if (alpha) C.push(q[3]); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, alpha ? 4 : 3)); g.setIndex(I); return g;
};
const rgb = (h) => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255], lerp3 = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
// 눈빛: 짙은 밤빛 위에 아래쪽이 등불빛으로 물들어요
const NIGHT = [[0, "#160d0b"], [0.44, "#301a13"], [0.72, "#864619"], [1, "#f0a63a"]].map(([t, h]) => [t, rgb(h)]), AMBER = rgb("#ffd678"), INK = rgb("#0b0706");
const eyePaint = (x, y) => { const t = (1 - y) / 2; let k = 0; while (k < 2 && t > NIGHT[k + 1][0]) k++; let c = lerp3(NIGHT[k][1], NIGHT[k + 1][1], (t - NIGHT[k][0]) / (NIGHT[k + 1][0] - NIGHT[k][0]));
  c = lerp3(c, AMBER, 0.85 * Math.pow(1 - sm(0, 0.72, Math.hypot(x * 0.9, y + 0.72)), 1.3)); c = lerp3(c, INK, 1 - sm(0.8, 1.15, Math.hypot(x / 0.42, (y - 0.08) / 0.44))); return lerp3(c, INK, 0.7 * sm(0.72, 1.02, Math.hypot(x, y))); };
const flame = (a, b, seg) => { const s = new THREE.Shape(), c = Math.cos(0.18), d = Math.sin(0.18), at = (x, y) => { const X = 40 + x * c - y * d, Y = -66 + x * d + y * c; return [X / 128 * a, -Y / 170 * b]; }; s.moveTo(...at(0, -52)); s.bezierCurveTo(...at(34, -14), ...at(34, 34), ...at(0, 36)); s.bezierCurveTo(...at(-32, 34), ...at(-26, 2), ...at(-8, -14)); s.bezierCurveTo(...at(-2, -24), ...at(-4, -38), ...at(0, -52)); return new THREE.ShapeGeometry(s, seg); };
export const EYE = [0.066, -0.024];
// 눈 모양: b 크기, low 눈꺼풀이 내려온 정도, tilt 눈꼬리(올라가면 +), wing 눈꼬리 속눈썹, S 뜬 눈(-1 오른눈 · +1 왼눈). 0 동글 2 반짝 3 차분 4 또렷한 눈꼬리 5 순한 눈 6 윙크
const eyeK = (k) => ({ b: k === 2 ? 1.14 : k === 5 ? 1.06 : 1, low: k === 3 ? 0.74 : k === 4 ? 0.9 : k === 5 ? 0.94 : 1, tilt: k === 4 ? 0.17 : k === 5 ? -0.2 : 0, wing: k === 2 || k === 4, S: k === 6 ? [-1] : [-1, 1] });
/** 얼굴 조각 묶음. 재질마다 한 덩어리로 이어요(그리는 횟수를 줄여요). n: 자세함, fine: 내 캐릭터(가까이서 봐요) */
export const FACE = {
  // 눈동자(색 번짐) · 불꽃 모양 빛 · 속눈썹 · 감은 눈 · 웃는 눈
  eyes: (kind, n, lv) => { const { b, low, S } = eyeK(kind); return mergeGeometries(S.map((s) => onFace(disc(0.0255 * b, 0.035 * b * low, lv > 1 ? 10 : n(30), [14, 5, 3][lv], eyePaint), EYE[0] * s, EYE[1] - (1 - low) * 0.008, 0.0012, [0.0255 * b, 0.035 * b * low, 0.0055]))); },
  shine: (kind, n, fine) => { const { b, low, S } = eyeK(kind), A = 0.0255 * b, B = 0.035 * b * low, L = []; for (const s of S) { const x = EYE[0] * s, y = EYE[1] - (1 - low) * 0.008, dm = [A, B, 0.0055]; L.push(onFace(flame(A, B, n(10)), x, y, 0.0021, dm)); if (fine) { const d = new THREE.CircleGeometry(0.0036 * b, 14); d.translate(-0.31 * A, -0.39 * B, 0); L.push(onFace(d, x, y, 0.0019, dm)); } } return join(L); },
  lash: (kind, n) => { const { b, low, S, tilt, wing } = eyeK(kind), at = (s, P, r, end) => onFace(stroke(P.map(([x, y]) => [x * s, y]), r, end, n(28), n(8), tilt * s), EYE[0] * s, EYE[1] - (1 - low) * 0.006, 0.0042);
    return join(S.flatMap((s) => [at(s, [[-0.029 * b, 0.012], [-0.017 * b, 0.031 * b * low], [0.004, 0.0375 * b * low], [0.023 * b, 0.026 * b * low], [0.0325 * b, 0.01]], 0.0056, 0.28)].concat(wing ? [at(s, [[0.027 * b, 0.02 * low], [0.034 * b, 0.017 * low], [0.043 * b, 0.022 * low]], 0.0044, 0.25)] : []))); },
  shut: (kind, n) => { const { b, S, tilt } = eyeK(kind); return join(S.map((s) => onFace(stroke([[-0.026 * b, 0.005], [-0.014 * b, -0.006], [0, -0.0095], [0.014 * b, -0.006], [0.026 * b, 0.005]], 0.0056, 0.4, n(24), n(8), tilt * 0.6 * s), EYE[0] * s, EYE[1] - 0.004, 0.0025))); },
  smileEye: (n, S = [-1, 1]) => join(S.map((s) => onFace(stroke([[-0.026, -0.008], [-0.014, 0.01], [0, 0.015], [0.014, 0.01], [0.026, -0.008]], 0.0062, 0.3, n(28), n(8)), EYE[0] * s, EYE[1], 0.002))),
  brow: (kind, n) => { const rz = { 3: -0.12, 4: 0.2, 5: -0.26 }[kind] ?? 0.06, y = kind === 4 ? 0.043 : 0.046; return join([-1, 1].map((s) => onFace(stroke([[-0.018 * s, -0.002], [-0.004 * s, 0.005], [0.01 * s, 0.0045], [0.021 * s, -0.003]], 0.0048, 0.4, n(24), n(8), rz * s), 0.07 * s, y + (kind === 6 && s > 0 ? -0.006 : 0), 0.002))); },
  // 볼: 가운데가 진하고 가장자리로 갈수록 살빛에 스며요
  blush: (n) => mergeGeometries([-1, 1].map((s) => onFace(disc(0.039, 0.029, n(28), 6, (x, y) => { const r = Math.hypot(x, y); return [1, 0.36 + 0.06 * r, 0.33 + 0.06 * r, 0.62 * Math.pow(1 - sm(0, 1, r), 1.15)]; }, true), 0.104 * s, -0.07, 0.0062))),
  blushFlat: (skin, k, n) => mergeGeometries([-1, 1].map((s) => onFace(disc(0.036, 0.026, n(16), 2, (x, y) => lerp3(rgb(skin), [1, 0.4, 0.36], k * (1 - sm(0.1, 1, Math.hypot(x, y))))), 0.104 * s, -0.07, 0.0058))),
  smile: (n) => strip(onFace(stroke([[-0.0175, 0.004], [-0.009, -0.0065], [0, -0.0095], [0.009, -0.0065], [0.0175, 0.004]], 0.0046, 0.4, n(24), n(8)), 0, -0.08, 0.0016)),
  laugh: (n) => strip(onFace(new THREE.CircleGeometry(0.024, n(28), PI, PI), 0, -0.074, 0.0022)), tongue: (n) => strip(onFace(new THREE.CircleGeometry(0.0125, n(18), PI, PI), 0, -0.086, 0.0032)),
  oh: (n) => strip(onFace(new THREE.CircleGeometry(0.0115, n(20)).scale(1, 1.3, 1), 0, -0.083, 0.002)),
  flat: (n) => strip(onFace(stroke([[-0.016, 0.002], [-0.007, -0.0015], [0.004, -0.0015], [0.016, 0.0025]], 0.0038, 0.4, n(20), n(8)), 0, -0.081, 0.0016)),
  cat: (n) => strip(onFace(stroke([[-0.019, 0.003], [-0.014, -0.006], [-0.007, -0.0075], [0, 0.0005], [0.007, -0.0075], [0.014, -0.006], [0.019, 0.003]], 0.0042, 0.4, n(36), n(8)), 0, -0.078, 0.0016)),   // 냥 입
  lick: (n) => { const s = new THREE.Shape(); s.moveTo(-0.0085, 0); s.lineTo(0.0085, 0); s.bezierCurveTo(0.0095, -0.016, 0.006, -0.0195, 0, -0.0195); s.bezierCurveTo(-0.006, -0.0195, -0.0095, -0.016, -0.0085, 0); return strip(onFace(new THREE.ExtrudeGeometry(s, { depth: 0.0022, bevelEnabled: true, bevelThickness: 0.0016, bevelSize: 0.0014, bevelSegments: 2, curveSegments: n(10) }), 0.004, -0.0885, 0.0008)); },   // 메롱
  nose: (n) => put(ell(0.0105, 0.0078, 0.0075, n(16), n(12)), 0, -0.046, headZ(0, -0.046) - 0.001),
  head: (n) => { const g = ell(HA, HB, HC, n(40), n(30)), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / HB, z = p.getZ(i) / HC; p.setX(i, p.getX(i) * (1 + 0.045 * Math.exp(-(((y + 0.38) / 0.34) ** 2)) * sm(-0.4, 0.5, z + 0.3) - 0.03 * sm(-0.7, -1, y))); } g.computeVertexNormals(); return g; },   // 볼이 도톰한 초롱 모양
};

// ── 머리카락 가닥: 가마에서 머리 겉면을 따라 흘러내리는 도톰한 가닥. a0→a1 방위(0 = 앞), e0→e1 높이각 ──────────────
function strand(o, nn, mm) {
  const { a0, a1 = a0, e0, e1, w, d = 0.017, r0 = 1.045, r1 = 1.075, puff = 0.03, tip = 0.02, curl = 0, drop = 0, blunt = 0.16, wave = 0, wp = 0, wr = Math.abs(wave) * 0.45 } = o, n = nn, m = mm, P = [], I = [];
  const pt = (t) => { const e = mixv(e0, e1, t), a = mixv(a0, a1, Math.pow(t, 1.25)) + curl * sm(0.6, 1, t) + wave * Math.sin(t * 15 + wp) * sm(0.3, 0.55, t), r = mixv(r0, r1, t) + wr * Math.cos(t * 15 + wp) * sm(0.3, 0.55, t) + wr * 2 * sm(0.72, 1, t) + puff * Math.sin(PI * Math.min(1, t * 1.1)) * 0.8 + tip * sm(0.72, 1, t); return V(Math.sin(a) * Math.cos(e) * HA * r, Math.sin(e) * HB * r - drop * Math.pow(t, 1.6), Math.cos(a) * Math.cos(e) * HC * r); };
  for (let i = 0; i <= n; i++) {
    const t = i / n, c = pt(t), T = pt(Math.min(1, t + 0.02)).sub(pt(Math.max(0, t - 0.02))).normalize(), N = V(c.x / HA ** 2, (c.y + drop * Math.pow(t, 1.6) * 0.9) / HB ** 2, c.z / HC ** 2).normalize(); N.addScaledVector(T, -N.dot(T)).normalize();
    const S = V().crossVectors(T, N).normalize(), f = Math.pow(Math.sin(PI * Math.min(1, 0.12 + t * 0.62)), 0.8) * (1 - Math.pow(Math.max(0, (t - 0.52) / 0.48), 1.9) * (1 - blunt)), W = w * f, D = d * (0.55 + 0.45 * f) * (1 - 0.75 * sm(0.8, 1, t));
    for (let k = 0; k < m; k++) { const th = (k / m) * PI * 2, x = Math.cos(th), y = Math.sin(th), Y = y > 0 ? Math.pow(y, 0.86) : y * 0.5; P.push(c.x + S.x * W * x + N.x * D * Y, c.y + S.y * W * x + N.y * D * Y, c.z + S.z * W * x + N.z * D * Y); }
  }
  for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) { const A = i * m + k, B = i * m + (k + 1) % m; I.push(A, A + m, B, B, A + m, B + m); }
  const c0 = P.length / 3, a = pt(0), z = pt(1); P.push(a.x, a.y, a.z, z.x, z.y, z.z); for (let k = 0; k < m; k++) I.push(c0, k, (k + 1) % m, c0 + 1, n * m + (k + 1) % m, n * m + k);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const rnd = (s) => { let x = s * 9301 + 49297; return () => (x = (x * 9301 + 49297) % 233280) / 233280; };
function style(H) {
  const L = [], R = rnd(H * 7 + 3), j = (a) => (R() - 0.5) * a, e = (y) => Math.asin(Math.max(-0.99, Math.min(0.99, y)));
  const back = (y1, n, w, extra = {}) => { for (let k = 0; k < n; k++) { const t = k / (n - 1), a = mixv(1.66, 2 * PI - 1.66, t); L.push({ a0: PI + (a - PI) * 0.5, a1: a, e0: 1.15, e1: e(y1) + j(0.05), w: w + j(0.004), d: 0.03, puff: 0.05, ...extra }); } };
  if (H === 0) {                                               // 짧은 머리: 옆으로 크게 쓸어 넘긴 앞머리, 살짝 뻗친 정수리
    [[-0.86, 0.2, 0.072], [-0.42, 0.33, 0.078], [0.06, 0.4, 0.078], [0.52, 0.4, 0.07]].forEach(([a, y, w]) => L.push({ a0: a * 0.3 + 0.95, a1: a, e0: 1.18, e1: e(y), w, puff: 0.075, tip: 0.03, curl: -0.16, d: 0.034, blunt: 0.22 }));
    for (const s of [-1, 1]) L.push({ a0: 0.95 * s, a1: 1.1 * s, e0: 1, e1: e(-0.16), w: 0.044, puff: 0.045, d: 0.024 }, { a0: 1.25 * s, a1: 1.46 * s, e0: 1.05, e1: e(0.16), w: 0.056, puff: 0.055, d: 0.028 });
    back(-0.6, 7, 0.07); L.push({ a0: 2.4, a1: 0.5, e0: 1.3, e1: 1.02, w: 0.04, puff: 0.1, tip: 0.1, d: 0.024 }, { a0: 2.8, a1: 1.5, e0: 1.25, e1: 0.98, w: 0.036, puff: 0.09, tip: 0.08, d: 0.022 });
  } else if (H === 8) {                                        // 댕기머리: 가운데 가르마에서 귀 위를 지나 뒤로 곱게 빗어 넘긴 머리
    for (const s of [-1, 1]) [[0.05, 0.64, 1.5, 0.16, 0.05, 0.03], [0.1, 0.84, 1.95, -0.12, 0.062, 0.035], [0.16, 1.04, 2.4, -0.4, 0.07, 0.042], [0.4, 1.24, 2.86, -0.62, 0.076, 0.05]].forEach(([a0, e0, a1, y1, w, puff]) => L.push({ a0: a0 * s, a1: a1 * s, e0, e1: e(y1), w, puff, d: 0.026, tip: -0.01, blunt: 0.5, r0: 1.05, r1: 1.06 }));
    for (const s of [-1, 1]) L.push({ a0: 1.0 * s, a1: 3.0 * s, e0: 1.34, e1: e(-0.66), w: 0.078, puff: 0.055, d: 0.03, blunt: 0.5, r0: 1.05, r1: 1.06 }, { a0: 2.2 * s, a1: 2.86 * s, e0: 1.36, e1: e(-0.5), w: 0.07, puff: 0.052, d: 0.03, blunt: 0.5, r0: 1.05, r1: 1.06 }); L.push({ a0: PI, a1: PI, e0: 1.3, e1: e(-0.66), w: 0.064, puff: 0.06, d: 0.03, blunt: 0.6 }); for (const s of [-1, 1]) L.push({ a0: 0.62 * s, a1: 1.06 * s, e0: e(0.5), e1: e(-0.16), w: 0.016, puff: 0.03, tip: 0.02, curl: 0.06 * s, d: 0.011 });
  } else if (H === 10) {                                       // 가르마 머리: 이마 가운데에서 양쪽으로 둥글게 갈라져 내려오는 앞머리
    for (const s of [-1, 1]) L.push({ a0: 0.06 * s, a1: 0.6 * s, e0: 1.2, e1: e(0.3), w: 0.058, puff: 0.1, tip: 0.05, curl: 0.2 * s, d: 0.034, blunt: 0.25 }, { a0: 0.14 * s, a1: 0.98 * s, e0: 1.22, e1: e(0.06), w: 0.068, puff: 0.1, tip: 0.045, curl: 0.16 * s, d: 0.036, blunt: 0.25 }, { a0: 0.95 * s, a1: 1.3 * s, e0: 1.1, e1: e(-0.1), w: 0.058, puff: 0.07, d: 0.03, tip: 0.02 }, { a0: 1.3 * s, a1: 1.6 * s, e0: 1.1, e1: e(0.02), w: 0.06, puff: 0.065, d: 0.03, tip: 0.02 });
    back(-0.58, 8, 0.07, { puff: 0.065, tip: 0.025 });
  } else if (H === 1 || H === 2 || H === 4 || H === 9 || H === 11) {                  // 단발·긴 머리·양갈래: 가지런한 앞머리 다섯 덩이 + 볼을 감싸는 옆머리
    [-0.74, -0.38, -0.02, 0.34, 0.7].forEach((a, i) => L.push({ a0: a * 0.55, a1: a, e0: 1.2, e1: e(0.35 + (i === 2 ? 0.05 : 0) + 0.02 * Math.cos(i * 2.4)), w: 0.064, puff: 0.065, tip: 0.014, blunt: 0.5, d: 0.03 }));
    const tied = H === 4 || H === 9, low = tied ? -0.6 : -0.98, dr = H === 1 ? 0.05 : H === 2 ? 0.2 : H === 11 ? 0.235 : 0, wv = H === 11 ? 0.15 : 0;
    for (const s of [-1, 1]) for (const [a, k, w] of tied ? [[1.02, 0.8, 0.044], [1.34, 1, 0.062]] : [[1.02, 0.8, 0.044], [1.34, 1, 0.062], [1.66, 1, 0.06]]) L.push({ a0: a * s * 0.8, a1: a * s * 1.02, e0: 1.05, e1: e(tied ? -0.1 : low * 0.68), w, puff: 0.065, tip: H === 1 ? -0.05 : -0.01, drop: dr * k, d: 0.032, blunt: 0.4, wave: wv * s, wp: a * 3 });
    back(tied ? -0.7 : low, 7, 0.076, { puff: 0.07, tip: H === 1 ? -0.06 : 0, drop: dr * 1.05, d: 0.034, blunt: 0.42, wave: wv * 0.3, wr: wv * 0.42, wp: 1 });
  } else if (H === 3 || H === 6) {                             // 묶은 머리·올림 머리: 이마에서 뒤통수로 흐르는 굵은 가닥, 이마 옆 잔머리
    for (let k = 0; k < 6; k++) { const a = mixv(-1.2, 1.2, k / 5); L.push({ a0: a, a1: a * 1.2 + (a > 0 ? 0.3 : -0.3), e0: e(0.46 + 0.1 * (1 - Math.abs(a) / 1.2)), e1: 1.25, w: 0.058, r0: 1.05, r1: 1.07, puff: 0.045, tip: 0, blunt: 0.8, d: 0.028 }); }
    for (const s of [-1, 1]) L.push({ a0: 0.7 * s, a1: 1.02 * s, e0: e(0.6), e1: e(-0.14), w: 0.024, puff: 0.055, tip: 0.02, curl: 0.05 * s, d: 0.016 }, { a0: 1.3 * s, a1: 1.5 * s, e0: 1, e1: e(0.12), w: 0.054, puff: 0.045, d: 0.026 });
    back(-0.62, 7, 0.07);
  }
  return L;
}
/** 이 머리 모양에 얹을 가닥이 있나 (곱슬·까까머리·두건, 모자를 눌러쓴 짧은 머리는 껍질만) */
export const hasLocks = (H, hat) => H !== 5 && H !== 7 && hat !== 4 && !(hat && hat < 9 && (H === 0 || H === 3 || H === 4 || H === 6 || H === 8 || H === 9 || H === 10));
/** 가닥을 모두 한 덩어리로. capped: 모자를 썼으면 앞머리를 빼고 모자 밑에서 시작해요 */
export function locks(H, capped, lv) { const [n, m] = [[H === 11 ? 26 : 20, 13], [8, 5], [7, 5]][lv], L = []; for (let o of style(H)) { if (capped && Math.abs(o.a1) < 0.95) continue; if (capped) o = { ...o, a0: o.a1, e0: Math.min(o.e0, 0.22), r0: 0.98, puff: (o.puff || 0.03) * 0.5, w: o.w * 0.9 }; L.push(strand(o, n, m)); } const g = mergeGeometries(L); L.forEach((q) => q.dispose()); return g; }

// ── 팔·손·신발·바짓단 ───────────────────────────────────────────────────────────
const armPart = (r0, r1, len, seg) => { const P = []; for (let k = 0; k <= 7; k++) { const a = k / 7 * PI / 2; P.push([r0 * Math.sin(a) + 1e-4, r0 * Math.cos(a)]); } for (let k = 1; k < 10; k++) { const t = k / 10; P.push([mixv(r0, r1, t * t * (3 - 2 * t)), -len * t]); } for (let k = 0; k <= 7; k++) { const a = k / 7 * PI / 2; P.push([r1 * Math.cos(a) + 1e-4, -len - r1 * Math.sin(a)]); } return lathe(P, seg); };
export const upperBare = (n) => armPart(0.031, 0.0345, 0.055, n(26)).translate(0, -0.045, 0), foreBare = (n) => armPart(0.0345, 0.0275, 0.105, n(26));   // 울룩불룩하지 않은 매끈한 팔
/** 손가락을 살포시 모은 통통한 손. s: 1 왼팔(+x) -1 오른팔 */
export function hand(fist, s, n) {
  const far = n(100) < 90, cap = (r, l) => new THREE.CapsuleGeometry(r, l, far ? 2 : 4, far ? 6 : 10);   // far: 동네 사람 손은 손가락 한 마디로
  const L = [put(ell(0.0295, 0.0285, 0.0215, n(18), n(12)), 0, 0.004, 0)], F = [[-0.0188, 0.021, 0.0088], [-0.0064, 0.0255, 0.0094], [0.0064, 0.0245, 0.0092], [0.0184, 0.0185, 0.0084]];   // 네 손가락: 가지런히 모아 살짝 굽혀요
  for (const [x, l, r] of F) { if (fist) L.push(put(ell(r * 1.12, 0.0165, 0.0165, far ? 6 : 12, far ? 5 : 9), x * -s * 0.98, -0.0175, 0.0085, -0.5, 0, x * 2)); else if (far) L.push(put(cap(r, l), x * -s, -0.0275 - l * 0.38, 0.003, -0.25, 0, x * -s * 5)); else L.push(put(cap(r, l * 0.62), x * -s, -0.0275 - l * 0.12, 0.0016, -0.1, 0, x * -s * 5), put(cap(r * 0.93, l * 0.34), x * -s * 1.09, -0.0275 - l * 0.72, 0.0052, -0.5, 0, x * -s * 3)); }
  L.push(put(cap(0.0094, 0.0155), -0.0285 * s, fist ? -0.006 : -0.005, 0.0115, fist ? -0.5 : -0.25, 0, (fist ? -0.35 : -0.62) * s)); return put(join(L), 0, -0.143, 0.004);
}
// 신발은 새 치수로 바로 만들어요(userData.fin). 발목(원점)에서 바닥까지 0.0769
const mold = (a, b, c, y, z, n) => { const q = ell(a, b, c, n(26), n(15)), p = q.attributes.position; for (let k = 0; k < p.count; k++) { p.setX(k, p.getX(k) * (1 + 0.1 * sm(-0.2, 0.7, p.getZ(k) / c))); if (p.getY(k) < -0.4 * b) p.setY(k, -0.4 * b + (p.getY(k) + 0.4 * b) * 0.2); } q.computeVertexNormals(); return put(q, 0, y, z); };
const done = (L) => join(L).scale(1.2, 1, 1.2).translate(0, -0.0344, 0), B0 = -0.034;
export const SHOE = {
  // 밑창과, 앞코를 반듯하게 감싼 고무
  sole: (n) => { const t = mold(0.0572, 0.0482, 0.0912, B0 + 0.026, 0.018, n), q = t.attributes.position, z0 = 0.064; for (let i = 0; i < q.count; i++) if (q.getZ(i) < z0) { const k = sm(z0, -0.02, q.getZ(i)); q.setXYZ(i, q.getX(i) * (1 - 0.75 * k), B0 + 0.02 + (q.getY(i) - B0 - 0.02) * (1 - 0.75 * k), z0); } const f = (1 - ((z0 - 0.018) / 0.0912) ** 2) ** 0.5; for (let i = 0; i < q.count; i++) if (q.getZ(i) === z0) { const r = Math.hypot(q.getX(i) / 0.0572, (q.getY(i) - B0 - 0.026) / 0.0482); if (r > f) { q.setX(i, q.getX(i) * f / r); if (q.getY(i) > B0 + 0.026) q.setY(i, B0 + 0.026 + (q.getY(i) - B0 - 0.026) * f / r); } } t.computeVertexNormals(); return done([mold(0.06, 0.024, 0.098, B0 + 0.004, 0.02, n), t]); },
  up: (n) => done([mold(0.055, 0.046, 0.089, B0 + 0.026, 0.018, n), put(new THREE.TorusGeometry(0.043, 0.0085, n(6), n(24)).rotateX(PI / 2).scale(1, 1, 1.12), 0, B0 + 0.07, -0.008)]),
  heel: (n) => done([mold(0.0578, 0.04, 0.0515, B0 + 0.0285, -0.0225, n), ...[-1, 1].flatMap((s) => [0.006, 0.026].map((z) => put(new THREE.CapsuleGeometry(0.0042, 0.021, n(4), n(8)).scale(0.5, 1, 1), 0.0525 * s, B0 + 0.036, z, 0.42, 0, -0.2 * s)))]),   // 뒤축을 감싼 천 + 옆면 빗금 두 줄
  lace: (n) => done([[0.066, 0.034], [0.06, 0.052], [0.05, 0.068]].map(([y, z]) => put(new THREE.CapsuleGeometry(0.0042, 0.03, n(4), n(8)).rotateZ(PI / 2), 0, B0 + y, z, -0.5))),
  // 꽃신: 코가 살짝 들린 고무신
  flower: (n) => { const g = mold(0.054, 0.036, 0.092, B0 + 0.02, 0.02, n), p = g.attributes.position; for (let k = 0; k < p.count; k++) { const z = p.getZ(k) - 0.02; if (z > 0.05) p.setY(k, p.getY(k) + ((z - 0.05) / 0.042) ** 2 * 0.022); } g.computeVertexNormals(); return done([g]); },
  trim: (n) => done([put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[-0.044, 0.036, -0.045], [-0.046, 0.03, 0.02], [0, 0.03, 0.062], [0.046, 0.03, 0.02], [0.044, 0.036, -0.045], [0, 0.04, -0.066]].map((p) => V(...p)), true), n(60), 0.005, n(8), true), 0, B0 + 0.006, 0.008)]),
};
export const rollCuff = (n) => lathe([[0.05, -0.206], [0.06, -0.207], [0.0635, -0.203], [0.064, -0.164], [0.0615, -0.158], [0.052, -0.16]], n(36));   // 한 번 접은 바짓단
export const hem = (n) => new THREE.TorusGeometry(0.137, 0.0085, n(10), n(56)).rotateX(PI / 2).scale(1, 0.9, 0.78).translate(0, 0.468, 0);                        // 티셔츠 밑단
export const fitY = (y) => (y * BODY + LOW) * SIZE;   // 예전 몸 높이 → 새 몸매 높이
export const band = (y, n) => lathe([[0.1397, 0], [0.1422, 0.001], [0.1422, 0.013], [0.1397, 0.014]], n(48), 0.78).translate(0, y, 0);                            // 티셔츠 줄무늬

// ── 기억등: 가슴에 다는 작은 초롱(한복에는 노리개로). 걸어 보기에서 기억 조각을 찾을수록 밝아져요 ────────────────────
export const PIN = {
  glow: (n) => ell(0.0175, 0.021, 0.0145, n(20), n(14)),
  gold: (n) => join([1, -1].map((s) => put(new THREE.CylinderGeometry(0.0085, 0.012, 0.006, n(16)), 0, 0.0205 * s, 0, s > 0 ? 0 : PI)).concat(put(new THREE.TorusGeometry(0.006, 0.0018, n(6), n(14)), 0, 0.029, 0))),
  red: () => join([-1, 0, 1].map((k) => put(new THREE.CylinderGeometry(0.0018, 0.0012, 0.026, 5), k * 0.0032, -0.0365, 0, 0, 0, k * 0.12))),
  at: (top) => ({ 1: [0.08, 0.715, 0.118], 2: [0.066, 0.7, 0.115], 3: [0.072, 0.7, 0.136], 4: [-0.045, 0.555, 0.145], 7: [0.078, 0.7, 0.139], 9: [0.07, 0.69, 0.1185], 10: [0.088, 0.685, 0.1085], 11: [0.082, 0.7, 0.114], 12: [0.082, 0.7, 0.117] }[top] || [0.066, 0.7, 0.112]),
};
let haloTex = null;
/** 기억등 둘레에 번지는 빛 */
export const halo = () => haloTex || (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, "rgba(255,206,120,.95)"); g.addColorStop(0.3, "rgba(255,180,84,.42)"); g.addColorStop(1, "rgba(255,160,60,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); haloTex = new THREE.CanvasTexture(c); haloTex.colorSpace = THREE.SRGBColorSpace; return haloTex; })();
/** 찾은 기억 조각 수 → 밝기 0~1. 첫 조각부터 눈에 띄게, 그 뒤로는 천천히 */
export const pinLevel = (n) => (n > 0 ? Math.min(1, 0.22 + 0.78 * Math.sqrt(Math.min(1, n / 120))) : 0);
