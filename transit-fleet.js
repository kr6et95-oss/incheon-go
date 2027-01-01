// INCHEON GO! — 움직이는 인천 ② 지도 위 3D 열차·버스
//   MapLibre 지도 안에 그리는 층 하나예요(지도와 같은 깊이를 써서 건물 뒤로 가려져요).
//   멀리서는 빛나는 점과 꼬리, 가까이 가면 칸마다 문·창문이 있는 열차와 버스가 돼요. 땅속 열차는 비쳐 보이게 그려요.
//   멀리서 볼 때는 눈에 보이도록 실제보다 크게, 가까이 갈수록 실제 크기로 그려요.
import * as THREE from "three";
const V = new URL(import.meta.url).search;
const { OX, OY, MS, toLocal } = await import(`./transit-sim.js${V}`);
export const COARSE = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
const lerp = (a, b, t) => a + (b - a) * t, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), step = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const P = { body: 0, line: 1, win: 2, roof: 3, under: 4, door: 5, lamp: 6, tail: 7, shield: 8, led: 9, deck: 10, pillar: 11, bed: 12, neon: 13, slab: 14, canopy: 15, glowlamp: 16, seam: 17 };

// ── 모양 만들기 ─────────────────────────────────────────────────────────────
class Shape {
  constructor() { this.p = []; this.n = []; this.k = []; this.c = []; this.tint = null; }
  tri(a, b, c, part) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    for (const q of [a, b, c]) { this.p.push(q[0], q[1], q[2]); this.n.push(nx, ny, nz); this.k.push(part); if (this.tint) this.c.push(...this.tint); }
  }
  quad(a, b, c, d, part) { this.tri(a, b, c, part); this.tri(a, c, d, part); }
  box(x0, x1, y0, y1, z0, z1, part, top = part) {
    this.quad([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], part); this.quad([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], part);
    this.quad([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], part); this.quad([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], part);
    this.quad([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], top); this.quad([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], part);
  }
  done() {
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute("part", new THREE.Float32BufferAttribute(this.k, 1));
    if (this.c.length) g.setAttribute("tint", new THREE.Float32BufferAttribute(this.c, 3)); return g;
  }
}
/** 옆면: 띠(높이)와 칸(길이)으로 나눠 창·문·색 띠를 넣어요. side=+1 이면 x=+.5 */
function flank(G, side, bands, cells) {
  const x = 0.5 * side;
  for (const [z0, z1, kind] of cells) for (const [y0, y1, part] of bands) {
    let k = part; if (kind === "door") k = y0 >= 0.5 && y1 <= 0.72 ? P.win : P.door; else if (kind === "seam") k = P.seam; else if (kind === "wall" && part === P.win) k = bands.wall ?? P.body;
    const a = [x, y0, z0], b = [x, y0, z1], c = [x, y1, z1], d = [x, y1, z0]; if (side > 0) G.quad(b, a, d, c, k); else G.quad(a, b, c, d, k);
  }
}
const ROOF = [[-0.5, 0.8], [-0.475, 0.9], [-0.37, 0.965], [0, 1], [0.37, 0.965], [0.475, 0.9], [0.5, 0.8]];
function roof(G, z0, z1, part = P.roof, pts = ROOF) { for (let i = 0; i < pts.length - 1; i++) { const [xa, ya] = pts[i], [xb, yb] = pts[i + 1]; G.quad([xa, ya, z1], [xb, yb, z1], [xb, yb, z0], [xa, ya, z0], i === 0 || i === pts.length - 2 ? P.body : pts.length === 7 && (i === 1 || i === pts.length - 3) ? P.line : part); } }
function cap(G, z, dir, y0, part, pts = ROOF) { const c = [0, 0.5, z], ring = [[-0.5, y0], ...pts, [0.5, y0]]; for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length], A = [a[0], a[1], z], B = [b[0], b[1], z]; if (dir > 0) G.tri(c, B, A, part); else G.tri(c, A, B, part); } }
const CAR_BANDS = Object.assign([[0.1, 0.21, P.under], [0.21, 0.29, P.line], [0.29, 0.44, P.body], [0.44, 0.5, P.win], [0.5, 0.72, P.win], [0.72, 0.755, P.line], [0.755, 0.8, P.body]], { wall: P.body });
function carCells(z0, z1, doors) {   // 문 넷(머리 칸은 셋) · 문 사이마다 넓은 창
  const out = [], w = 0.068; let z = z0;
  for (const d of doors) { const a = d - w / 2; if (a - z > 0.05) { out.push([z, z + 0.012, "wall"], [z + 0.012, a - 0.012, "win"], [a - 0.012, a, "wall"]); } else if (a > z) out.push([z, a, "wall"]); out.push([a, d - 0.0025, "door"], [d - 0.0025, d + 0.0025, "seam"], [d + 0.0025, a + w, "door"]); z = a + w; }
  if (z1 - z > 0.05) out.push([z, z + 0.012, "wall"], [z + 0.012, z1 - 0.012, "win"], [z1 - 0.012, z1, "wall"]); else out.push([z, z1, "wall"]);
  return out;
}
function bogies(G) { for (const z of [-0.34, 0.34]) { G.box(-0.4, 0.4, 0, 0.13, z - 0.07, z + 0.07, P.under); } G.box(-0.36, 0.36, 0.05, 0.13, -0.2, 0.2, P.under); }
function carMid() {
  const G = new Shape(), cells = carCells(-0.5, 0.5, [-0.375, -0.125, 0.125, 0.375]); flank(G, 1, CAR_BANDS, cells); flank(G, -1, CAR_BANDS, cells); roof(G, -0.5, 0.5); cap(G, 0.5, 1, 0.1, P.under); cap(G, -0.5, -1, 0.1, P.under); bogies(G);
  G.box(-0.3, 0.3, 0.96, 1.05, -0.34, -0.14, P.roof); G.box(-0.3, 0.3, 0.96, 1.05, 0.14, 0.34, P.roof); return G.done();
}
function carEnd() {   // 머리 칸: 앞(+z)이 살짝 누운 유리 얼굴
  const G = new Shape(), zb = 0.43, cells = [...carCells(-0.5, 0.31, [-0.375, -0.125, 0.125]), [0.31, 0.33, "wall"], [0.33, 0.37, "win"], [0.37, zb, "wall"]];
  flank(G, 1, CAR_BANDS, cells); flank(G, -1, CAR_BANDS, cells); roof(G, -0.5, zb); cap(G, -0.5, -1, 0.1, P.under); bogies(G); G.box(-0.3, 0.3, 0.96, 1.05, -0.3, -0.06, P.roof);
  // 얼굴: 뒤 고리(zb) → 앞 고리. 높을수록 뒤로 누워요
  const zf = (y) => 0.5 - Math.max(0, y - 0.42) * 0.075, rows = [[0.1, 0.42, P.line], [0.42, 0.79, P.shield], [0.79, 0.9, P.led]], fx = 0.455;
  for (const [y0, y1, part] of rows) {
    G.quad([-fx, y0, zf(y0)], [fx, y0, zf(y0)], [fx, y1, zf(y1)], [-fx, y1, zf(y1)], part);
    const sp = part === P.led ? P.body : part === P.shield ? P.shield : P.line; G.quad([fx, y0, zf(y0)], [0.5, y0, zb], [0.5, Math.min(y1, 0.8), zb], [fx, y1, zf(y1)], sp); G.quad([-0.5, y0, zb], [-fx, y0, zf(y0)], [-fx, y1, zf(y1)], [-0.5, Math.min(y1, 0.8), zb], sp);
  }
  const top = [[-0.5, 0.8], [-0.475, 0.9], [-0.37, 0.965], [0, 1], [0.37, 0.965], [0.475, 0.9], [0.5, 0.8]]; for (let i = 0; i < top.length - 1; i++) { const a = top[i], b = top[i + 1], za = zf(0.9); G.tri([a[0], a[1], zb], [clamp(a[0], -fx, fx), 0.9, za], [b[0], b[1], zb], P.body); if (Math.abs(a[0] - b[0]) > 0.03) G.tri([clamp(a[0], -fx, fx), 0.9, za], [clamp(b[0], -fx, fx), 0.9, za], [b[0], b[1], zb], P.body); }
  for (const s of [-1, 1]) { const x = 0.31 * s, z = zf(0.3) + 0.003; G.quad([x - 0.085, 0.27, z], [x + 0.085, 0.27, z], [x + 0.085, 0.35, z], [x - 0.085, 0.35, z], P.lamp); }
  return G.done();
}
function carLite() {   // 멀리서 쓰는 가벼운 칸: 색 띠와 창만
  const G = new Shape(); G.box(-0.5, 0.5, 0.05, 0.45, -0.49, 0.49, P.line); G.box(-0.5, 0.5, 0.45, 0.78, -0.49, 0.49, P.win); G.box(-0.5, 0.5, 0.78, 1, -0.49, 0.49, P.body, P.line); G.box(-0.3, 0.3, 0.95, 1.06, -0.3, 0.3, P.body);
  for (const s of [-1, 1]) { const x = 0.3 * s; G.quad([x - 0.1, 0.2, 0.495], [x + 0.1, 0.2, 0.495], [x + 0.1, 0.4, 0.495], [x - 0.1, 0.4, 0.495], P.lamp); } return G.done();
}
function busShape() {   // 저상 시내버스: 오른쪽(-x)에 문 둘
  const G = new Shape(), B = Object.assign([[0.08, 0.4, P.line], [0.4, 0.5, P.win], [0.5, 0.72, P.win], [0.72, 0.8, P.win], [0.8, 0.86, P.line]], { wall: P.line }), pts = [[-0.5, 0.86], [-0.47, 0.96], [-0.38, 1], [0.38, 1], [0.47, 0.96], [0.5, 0.86]];
  const L = [[-0.5, -0.47, "wall"], [-0.47, -0.27, "win"], [-0.27, -0.26, "wall"], [-0.26, -0.06, "win"], [-0.06, -0.05, "wall"], [-0.05, 0.15, "win"], [0.15, 0.16, "wall"], [0.16, 0.34, "win"], [0.34, 0.35, "wall"], [0.35, 0.47, "win"], [0.47, 0.5, "wall"]];
  const R = [[-0.5, -0.47, "wall"], [-0.47, -0.27, "win"], [-0.27, -0.26, "wall"], [-0.26, -0.09, "win"], [-0.09, -0.04, "door"], [-0.04, -0.035, "seam"], [-0.035, 0.015, "door"], [0.015, 0.03, "wall"], [0.03, 0.2, "win"], [0.2, 0.21, "wall"], [0.21, 0.36, "win"], [0.36, 0.375, "wall"], [0.375, 0.42, "door"], [0.42, 0.425, "seam"], [0.425, 0.47, "door"], [0.47, 0.5, "wall"]];
  flank(G, 1, B, L); flank(G, -1, B, R);
  for (let i = 0; i < pts.length - 1; i++) { const [xa, ya] = pts[i], [xb, yb] = pts[i + 1]; G.quad([xa, ya, 0.5], [xb, yb, 0.5], [xb, yb, -0.5], [xa, ya, -0.5], P.roof); }
  G.box(-0.34, 0.34, 0.99, 1.07, -0.3, 0.02, P.roof);
  const face = (z, d) => { const q = (x0, x1, y0, y1, part, e = 0) => (d > 0 ? G.quad([x0, y0, z + e], [x1, y0, z + e], [x1, y1, z + e], [x0, y1, z + e], part) : G.quad([x1, y0, z - e], [x0, y0, z - e], [x0, y1, z - e], [x1, y1, z - e], part)); q(-0.5, 0.5, 0.08, d > 0 ? 0.32 : 0.46, P.line); q(-0.5, 0.5, d > 0 ? 0.32 : 0.46, 0.8, d > 0 ? P.shield : P.win); q(-0.5, 0.5, 0.8, 0.86, P.line); q(-0.42, 0.42, 0.86, 0.96, d > 0 ? P.led : P.roof); q(-0.44, -0.27, 0.16, 0.25, d > 0 ? P.lamp : P.tail, 0.002); q(0.27, 0.44, 0.16, 0.25, d > 0 ? P.lamp : P.tail, 0.002); };
  face(0.5, 1); face(-0.5, -1);
  for (const z of [-0.27, 0.27]) for (const s of [-1, 1]) G.box(s > 0 ? 0.36 : -0.505, s > 0 ? 0.505 : -0.36, 0, 0.2, z - 0.045, z + 0.045, P.under);
  return G.done();
}

// ── 색칠(셰이더): 해·하늘·땅 빛, 유리의 하늘 비침, 밤에는 창문과 전조등이 켜져요 ───────────────────
const VERT = `
uniform float uPull; uniform vec3 uCam; attribute float part; attribute vec3 tint; attribute vec4 fx; varying float vPart; varying vec3 vT; varying vec3 vN; varying vec3 vP; varying vec4 vF;
void main(){
  vPart = part; vT = tint;
  #ifdef USE_INSTANCING
    vec3 a = instanceMatrix[0].xyz, b = instanceMatrix[1].xyz, c = instanceMatrix[2].xyz;
    vN = normalize(a * normal.x / dot(a, a) + b * normal.y / dot(b, b) + c * normal.z / dot(c, c)); vec4 w = instanceMatrix * vec4(position, 1.); vF = fx;
  #else
    vN = normal; vec4 w = vec4(position, 1.); vF = vec4(0.);
  #endif
  w = modelMatrix * w; vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w;
  if (uPull > 0.) { vec4 q = projectionMatrix * viewMatrix * vec4(w.xyz + normalize(uCam - w.xyz) * uPull, 1.); if (q.w > 0.) gl_Position.z = q.z / q.w * gl_Position.w; }   // 깊이만 카메라 쪽으로 당겨요: 지도의 역 건물이 승강장과 열차를 삼키지 않게
}`;
const FRAG = `
precision highp float; uniform vec3 uSun, uSunC, uSky, uGnd, uCam; uniform float uNight, uGhost, uTime, uFade, uDither; varying float vPart; varying vec3 vT; varying vec3 vN; varying vec3 vP; varying vec4 vF;
void main(){
  int p = int(vPart + .5); if ((p == 15 || p == 16) && uDither > .5 && mod(floor(gl_FragCoord.x) + floor(gl_FragCoord.y), 2.) < 1.) discard;   // 따라가는 동안 승강장 지붕은 반쯤 비쳐 보여요
  vec3 n = normalize(vN), v = normalize(uCam - vP), base = vec3(.90,.92,.94), emi = vec3(0.); float gloss = .3;
  if (p == 1) { base = vT; gloss = .4; emi = vT * uNight * .22; }
  else if (p == 2) { base = vec3(.018,.03,.042); gloss = 1.; emi = vec3(1.,.80,.50) * uNight * (1.0 + .35 * vF.z); }
  else if (p == 3) { base = vec3(.60,.63,.66); gloss = .1; }
  else if (p == 4) { base = vec3(.03,.033,.036); gloss = .05; }
  else if (p == 5) { base = mix(vec3(.62,.66,.70), vT, .16); gloss = .35; }
  else if (p == 6) { if (vF.x < 0.) { base = vec3(.5,.02,.02); emi = vec3(1.4,.05,.03) * (.35 + uNight); } else { base = vec3(.95); emi = vec3(1.7,1.6,1.35) * (.35 + uNight * 1.2) * step(.5, vF.x); } }
  else if (p == 7) { base = vec3(.45,.02,.02); emi = vec3(1.2,.04,.03) * (.15 + uNight); }
  else if (p == 8) { base = vec3(.010,.016,.022); gloss = 1.; emi = vec3(.9,.75,.5) * uNight * .10; }
  else if (p == 9) { base = vec3(.02); emi = vec3(1.,.48,.06) * .85; }
  else if (p == 10) { base = vec3(.62,.63,.63); gloss = .04; }
  else if (p == 11) { base = vec3(.52,.53,.53); gloss = .02; }
  else if (p == 12) { base = vec3(.30,.285,.27); gloss = 0.; }
  else if (p == 13) { base = vT; emi = vT * (.12 + uNight * 1.5); gloss = .2; }
  else if (p == 14) { base = vec3(.52,.52,.50); gloss = .06; emi = vec3(1.,.86,.62) * uNight * .5; }
  else if (p == 15) { base = mix(vec3(.75), vT, .55); gloss = .25; }
  else if (p == 16) { base = vec3(.7); emi = vec3(1.,.90,.70) * uNight * 1.3; }
  else if (p == 17) { base = vec3(.05); gloss = .1; }
  vec3 light = mix(uGnd, uSky, n.y * .5 + .5) + uSunC * max(dot(n, uSun), 0.); if (p < 10 && p != 4) light += vec3(.10, .115, .15) * uNight;   // 밤에도 차의 모습이 보이게
  vec3 r = reflect(-v, n); float f = .05 + .95 * pow(1. - max(dot(n, v), 0.), 5.);
  vec3 col = base * light + mix(uGnd, uSky, smoothstep(-.15, .55, r.y)) * f * gloss + uSunC * pow(max(dot(r, uSun), 0.), 60.) * gloss * .7 + emi;
  float a = uFade;
  if (uGhost > .5) { float rim = pow(1. - abs(dot(n, v)), 1.6); col = vT * (.55 + rim * 1.2) + vec3(.35) * rim + emi * .8 + (p == 2 || p == 8 ? vec3(.5) : vec3(0.)) * (1. - uNight) * .5; a = .5 + rim * .4; if (p == 14) { col = vT * .8; a = .34; } a *= uFade; if (uGhost > 1.5) a = .52 + rim * .45; else a *= 1. - vF.w; }
  col += vT * vF.y * (.25 + .2 * sin(uTime * 5.));
  col = col * 1.06 / (1. + max(vec3(0.), col - .75) * .55);
  gl_FragColor = vec4(pow(max(col, 0.), vec3(1. / 2.2)), a);
}`;
const PV = `attribute vec3 tint; attribute vec2 dot; varying vec3 vT; varying float vA; varying float vS; uniform float uDpr; void main(){ vT = tint; vA = dot.y; vS = step(dot.x, 0.); gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); gl_PointSize = abs(dot.x) * uDpr; }`;
const PF = `precision highp float; varying vec3 vT; varying float vA; varying float vS; uniform float uDark; void main(){ vec2 q = abs(gl_PointCoord - .5) * 2.; float d = mix(length(q), max(max(q.x, q.y), (q.x + q.y) * .74) * 1.06, vS); if (d > 1.) discard; float core = smoothstep(.40, .30, d), ring = smoothstep(.50, .42, d), halo = pow(1. - d, 2.2), hot = smoothstep(.26, .14, d);
  vec3 c = pow(vT, vec3(1. / 2.2)); vec3 day = mix(vec3(1.), c, core); float dayA = max(ring, halo * .28); vec3 nite = mix(c * 1.15, vec3(1.), hot * .6) ; float nA = max(smoothstep(.30, .20, d), halo * .75);
  float dk = uDark; vec3 col = mix(day, nite, dk); float a = mix(dayA, nA, dk) * vA; gl_FragColor = vec4(col * a, a * mix(1., .25 + hot * .6, dk)); }`;
const RV = `attribute vec4 tint; varying vec4 vT; void main(){ vT = tint; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`;
const RF = `precision highp float; varying vec4 vT; uniform float uNight; void main(){ vec3 c = pow(vT.rgb, vec3(1. / 2.2)); c = mix(c, c * 1.15 + .08, uNight); float a = vT.a * vT.a * mix(.75, .9, uNight); gl_FragColor = vec4(c * a, a * mix(.9, .15, uNight)); }`;
const QV = `attribute vec4 fx; attribute vec3 tint; varying vec2 vU; varying vec4 vF; varying vec3 vT; void main(){ vU = position.xz * 2.; vF = fx; vT = tint; gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position, 1.); }`;
const QF = `precision highp float; varying vec2 vU; varying vec4 vF; varying vec3 vT; uniform float uNight, uTime; void main(){
  if (vF.x < .5) { float d = length(max(abs(vU) - vec2(.55, .82), 0.) / vec2(.45, .18)); float a = (1. - smoothstep(0., 1., d)) * .42 * (1. - uNight * .6); gl_FragColor = vec4(0., 0., 0., a); }
  else if (vF.x < 1.5) { float t = vU.y * .5 + .5, w = mix(.22, 1., t), s = smoothstep(w, w * .15, abs(vU.x)); float a = s * pow(1. - t, 1.5) * smoothstep(0., .05, t) * uNight * vF.y; gl_FragColor = vec4(vec3(1., .93, .74) * a, a * .1); }
  else { float d = length(vU), k = fract(uTime * .55), r = mix(.45, .98, k), a = smoothstep(.07, .0, abs(d - r)) * (1. - k) + smoothstep(.035, .0, abs(d - .5)) * .9; vec3 c = mix(pow(vT, vec3(1./2.2)), vec3(1.), .35); gl_FragColor = vec4(c * a, a * .7); } }`;
const PREMUL = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation };

const uniforms = () => ({ uSun: { value: new THREE.Vector3(0.4, 0.8, 0.4) }, uSunC: { value: new THREE.Color() }, uSky: { value: new THREE.Color() }, uGnd: { value: new THREE.Color() }, uCam: { value: new THREE.Vector3() }, uNight: { value: 0 }, uTime: { value: 0 }, uDpr: { value: 1 }, uDark: { value: 0 } });

/** 한 종류의 탈것 묶음(여러 대를 한 번에 그려요) */
class Herd {
  constructor(geo, max, mat) {
    const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); if (geo.index) g.setIndex(geo.index);
    this.tint = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage); this.fx = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute("tint", this.tint); g.setAttribute("fx", this.fx);
    this.mesh = new THREE.InstancedMesh(g, mat, max); this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.mesh.frustumCulled = false; this.max = max; this.n = 0;
  }
  clear() { this.n = 0; }
  /** 앞(+z) = (tx,ty,tz) 방향. w·h·l 은 폭·높이·길이 */
  add(x, y, z, tx, ty, tz, w, h, l, col, a = 0, b = 0, c = 0, d = 0) {
    const i = this.n; if (i >= this.max) return; this.n++; const m = this.mesh.instanceMatrix.array, o = i * 16, f = Math.hypot(tx, tz) || 1, sx = tx / f, sz = tz / f, q = Math.hypot(1, ty);
    m[o] = sz * w; m[o + 1] = 0; m[o + 2] = -sx * w; m[o + 3] = 0; m[o + 4] = (-sx * ty * h) / q; m[o + 5] = h / q; m[o + 6] = (-sz * ty * h) / q; m[o + 7] = 0; m[o + 8] = (sx * l) / q; m[o + 9] = (ty * l) / q; m[o + 10] = (sz * l) / q; m[o + 11] = 0; m[o + 12] = x; m[o + 13] = y; m[o + 14] = z; m[o + 15] = 1;
    this.tint.array.set(col, i * 3); const F = this.fx.array; F[i * 4] = a; F[i * 4 + 1] = b; F[i * 4 + 2] = c; F[i * 4 + 3] = d;
  }
  flush() { const M = this.mesh, n = this.n; M.count = n; M.visible = n > 0; if (!n) return; for (const [a, k] of [[M.instanceMatrix, 16], [this.tint, 3], [this.fx, 4]]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * k); a.needsUpdate = true; } }
}

/** 선로 높이와 땅속 여부: 땅속 구간 끝에서 스르르 올라와요 */
export function level(info, p) {
  let d = 1e9; for (const [a, b] of info.under) { if (p >= a && p <= b) return { y: 0, under: true, k: a <= 0 && p - a < b - p ? 1 : b >= info.track.len - 5 && b - p < p - a ? 1 : Math.min(1, Math.min(p - a, b - p) / 70) }; d = Math.min(d, Math.abs(p - a), Math.abs(p - b)); }
  return { y: info.rise * step(20, 320, d), under: false, k: 1 };
}
const FOUR = new Set(["line1", "arex"]);   // 급행(직통)과 일반 열차가 서로 뚫고 지나가지 않게 선로를 둘씩 그려요: 안쪽은 급행, 바깥쪽(승강장 쪽)은 일반
const LEFT = new Set(["line1", "suin", "arex"]);   // 국철 계열은 왼쪽, 도시철도는 오른쪽으로 달려요

/** 고가 다리·승강장(움직이지 않는 것) */
function buildStatic(sim) {
  const out = [], a = {}; const rgb = (hex) => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };
  for (const info of sim.tracks.values()) {
    const G = new Shape(), X = new Shape(), id = info.line.id, tr = info.track, mono = id === "wolmi", hw = mono ? 1.1 : id === "maglev" ? 3.8 : id === "incheon2" ? 4.4 : FOUR.has(id) ? 8.4 : 5, low = info.rise < 3; G.tint = X.tint = rgb(info.line.color);
    if (info.rise > 0) {
      let prev = null, sincePillar = 0; const gap = 24;
      for (let s = 0; s <= tr.len; s += gap) {
        const L = level(info, s); if (L.under) { prev = null; continue; } L.y = Math.max(L.y, 0.2);
        tr.at(s, a); const y = L.y - 0.12, nx = -a.tz, nz = a.tx, pt = (o, h) => [a.x + nx * o, h, a.z + nz * o], cur = { t0: pt(-hw, y), t1: pt(hw, y), p0: pt(-hw - 0.35, y + (low ? 0 : 0.85)), p1: pt(hw + 0.35, y + (low ? 0 : 0.85)), b0: pt(low ? -hw - 2 : -hw - 0.35, low || y < 4 ? 0 : y - 1.5), b1: pt(low ? hw + 2 : hw + 0.35, low || y < 4 ? 0 : y - 1.5), n0: pt(-hw - 0.4, y + 0.55), n1: pt(hw + 0.4, y + 0.55), m0: pt(-hw - 0.4, y + 0.25), m1: pt(hw + 0.4, y + 0.25) };
        if (prev) {
          G.quad(prev.t0, prev.t1, cur.t1, cur.t0, P.bed); if (low) { G.quad(prev.b0, prev.t0, cur.t0, cur.b0, P.pillar); G.quad(prev.t1, prev.b1, cur.b1, cur.t1, P.pillar); }
          else { G.quad(prev.b0, prev.p0, cur.p0, cur.b0, P.deck); G.quad(prev.p1, prev.b1, cur.b1, cur.p1, P.deck); G.quad(prev.p0, prev.t0, cur.t0, cur.p0, P.deck); G.quad(prev.t1, prev.p1, cur.p1, cur.t1, P.deck); G.quad(prev.b1, prev.b0, cur.b0, cur.b1, P.pillar); G.quad(prev.m0, prev.n0, cur.n0, cur.m0, P.neon); G.quad(prev.n1, prev.m1, cur.m1, cur.n1, P.neon); }
        }
        prev = cur; sincePillar += gap;
        if (!low && L.y > 4.4 && sincePillar >= (mono ? 24 : 40)) { sincePillar = 0; const w = mono ? 0.55 : 1.1, top = y - 1.5; G.box(a.x - w, a.x + w, 0, top, a.z - w, a.z + w, P.pillar); }
      }
    }
    for (const [ua, ub] of info.under) for (const [s, d] of [[ua, -1], [ub, 1]]) {   // 굴 입구: 콘크리트 문틀과 어두운 안쪽
      if (s < 60 || s > tr.len - 60) continue; tr.at(s, a); const fx = a.tx * d, fz = a.tz * d, nx = -fz, nz = fx, q = (o, h, e) => [a.x + nx * o + fx * e, h, a.z + nz * o + fz * e], w = hw + 1.4, h1 = 7.2, slab = (o0, o1, y0, y1, part) => { G.quad(q(o1, y0, 3), q(o0, y0, 3), q(o0, y1, 3), q(o1, y1, 3), part); G.quad(q(o0, y0, -9), q(o0, y0, 3), q(o0, y1, 3), q(o0, y1, -9), part); G.quad(q(o1, y0, 3), q(o1, y0, -9), q(o1, y1, -9), q(o1, y1, 3), part); G.quad(q(o0, y1, 3), q(o0, y1, -9), q(o1, y1, -9), q(o1, y1, 3), part); };
      slab(-w - 1.2, -w, 0, h1 + 1.2, P.deck); slab(w, w + 1.2, 0, h1 + 1.2, P.deck); slab(-w - 1.2, w + 1.2, h1, h1 + 1.2, P.deck); G.quad(q(w + 1.2, h1 + 0.35, 3.05), q(-w - 1.2, h1 + 0.35, 3.05), q(-w - 1.2, h1 + 0.8, 3.05), q(w + 1.2, h1 + 0.8, 3.05), P.neon); G.quad(q(w, 0, -6), q(-w, 0, -6), q(-w, h1, -6), q(w, h1, -6), P.under);
    }
    // 승강장: 땅 위 역은 지붕까지, 땅속 역은 비쳐 보이는 판
    const half = Math.min(110, (info.cars * info.carLen) / 2 + 8), names = new Set();
    for (const st of info.stops) {
      if (names.has(st.name)) continue; names.add(st.name); const L = level(info, st.s), n = Math.max(2, Math.ceil(half / 14)), T = L.under ? X : G, in0 = mono ? 1.5 : FOUR.has(id) ? 7.1 : 3.8, out0 = mono ? 4.2 : in0 + 4.4;
      let pr = null; for (let k = -n; k <= n; k++) {
        const s = st.s + (half * k) / n; tr.at(s, a); const nx = -a.tz, nz = a.tx, y = L.under ? 0 : level(info, clamp(s, 0, tr.len)).y, at = (o, h) => [a.x + nx * o, h, a.z + nz * o]; const c = {};
        for (const sd of [1, -1]) c[sd] = [at(in0 * sd, y + 0.95), at(out0 * sd, y + 0.95), at(in0 * sd, y - 0.2), at(out0 * sd, y - 0.2), at((in0 - 0.4) * sd, y + 5.2), at((out0 + 0.3) * sd, y + 5.0), at((in0 - 0.4) * sd, y + 4.9), at((out0 + 0.3) * sd, y + 4.7)];
        if (L.under) { c.e = [at(-8, 0.4), at(8, 0.4)]; if (pr) T.quad(pr.e[0], pr.e[1], c.e[1], c.e[0], P.slab); }
        else if (pr) for (const sd of [1, -1]) {
          const A = pr[sd], B = c[sd], q = (i, j, part, flip) => (sd > 0) !== Boolean(flip) ? T.quad(A[i], A[j], B[j], B[i], part) : T.quad(A[j], A[i], B[i], B[j], part);
          q(0, 1, P.slab); q(2, 0, P.neon); q(1, 3, P.deck); if (Math.abs(k * 2 - 1) < n * 1.7) { q(4, 5, P.canopy); q(6, 7, P.glowlamp, true); q(5, 7, P.neon); q(6, 4, P.neon); }
        }
        if (!L.under && k % 2 === 0 && Math.abs(k) < n * 0.8) for (const sd of [1, -1]) { const o = (out0 - 0.7) * sd, px = a.x + nx * o, pz = a.z + nz * o; T.box(px - 0.16, px + 0.16, y + 0.9, y + 4.9, pz - 0.16, pz + 0.16, P.body); }
        pr = c;
      }
    }
    out.push({ id, solid: G.done(), ghost: X.done() });
  }
  return out;
}

const rgbCache = new Map(); const rgbOf = (hex) => { let c = rgbCache.get(hex); if (!c) { const k = new THREE.Color(hex); c = [k.r, k.g, k.b]; rgbCache.set(hex, c); } return c; };

// ── 내가 탄 차(밖에서 보기): 역과 차 안에서 보던 그 모형 그대로 지도 위를 달려요(transit-vehicles.js) ──
class Mine {
  constructor(run, U) { this.U = U; this.pull = run.kind === "bus" ? 3 : 24; this.M = new Map(); this.run = run; this.g = new THREE.Group(); this.g.visible = false; this.cars = []; this.ok = false; this.dead = false; }
  async load(scene) {
    const [VH, PP] = await Promise.all([import(`./transit-vehicles.js${V}`), import(`./transit-people.js${V}`)]); await PP.ready(); if (this.dead) return; const R = this.run, box = (inner, L, y) => { const o = new THREE.Group(); inner.position.set(0, y, -L / 2); o.add(inner); o.matrixAutoUpdate = false; this.g.add(o); return o; };
    if (R.kind === "bus") {
      const n = R.stops.length, m = VH.makeBus({ color: R.color, ref: R.src.ref || String(R.name).replace(/번 버스$/, ""), dest: R.stops[n - 1] || "", stops: Array.from({ length: Math.min(6, n) }, (_, j) => R.stops[Math.round((j * (n - 1)) / Math.max(1, Math.min(6, n) - 1))]), view: "out" }); const seen = [];
      for (const [k, q] of [...PP.sitters(m.seats, 6, 3)].entries()) PP.human(m.group, q.x, q.y, q.z, q.yaw, PP.fresh(k * 5 + 3, "sit", null, seen), "sit", { low: true }); PP.human(m.group, m.driver.x, m.driver.y, m.driver.z, m.driver.yaw, 7, "sit", { drive: true, low: true }); this.cars = [box(m.group, VH.BUS.L, 0)]; this.L = VH.BUS.L;
    } else {
      const m = VH.makeTrain({ id: R.info.line.id, color: R.color, cars: Math.min(3, R.cars), view: "out", names: R.stops, dest: R.dir > 0 ? R.src.stations?.at(-1)?.[0] : R.src.stations?.[0]?.[0], near: 1 }), CL = m.CL, N = Math.min(3, R.cars), parts = Array.from({ length: N }, () => new THREE.Group()); this.L = CL;
      m.group.updateMatrixWorld(true); m.group.traverse((o) => {   // 한 덩어리 열차를 칸마다 나눠요(굽은 선로를 따라 꺾이게)
        if (!o.isMesh) return; const P = o.geometry.attributes.position, I = o.geometry.index, by = Array.from({ length: N }, () => []); for (let i = 0; i < I.count; i += 3) { const a = I.getX(i), b = I.getX(i + 1), c = I.getX(i + 2), z = (P.getZ(a) + P.getZ(b) + P.getZ(c)) / 3 + o.position.z; by[Math.max(0, Math.min(N - 1, Math.floor(z / CL)))].push(a, b, c); }
        by.forEach((ix, k) => { if (!ix.length) return; const g = new THREE.BufferGeometry(); for (const n in o.geometry.attributes) g.setAttribute(n, o.geometry.attributes[n]); g.setIndex(ix); const e = new THREE.Mesh(g, o.material); e.renderOrder = o.renderOrder; e.position.copy(o.position); e.position.z -= k * CL; parts[k].add(e); }); });
      for (let i = 0; i < R.cars; i++) { const k = i === 0 ? 0 : i === R.cars - 1 ? N - 1 : Math.min(1, N - 1); this.cars.push(box(i === 0 || i === R.cars - 1 ? parts[k] : parts[k].clone(), CL, 1.1)); }
    }
    this.g.traverse((o) => { o.frustumCulled = false; if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map((m) => this.mat(m)) : this.mat(o.material); }); scene.add(this.g); this.ok = true;
  }
  mat(m) {   // 지도의 역 건물·선로에 파묻히지 않게 깊이만 카메라 쪽으로 당긴 복제 재질(다른 열차들과 같은 방법)
    let c = this.M.get(m); if (c) return c; c = m.clone(); c.userData = { keepMap: Boolean(m.userData.keep) }; c.onBeforeCompile = (s) => { m.userData.pre?.(s); s.uniforms.uCam = this.U.uCam; s.uniforms.uPull = { value: this.pull }; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nuniform vec3 uCam; uniform float uPull;").replace("#include <project_vertex>", "#include <project_vertex>\n{ vec4 tp = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\ntp = instanceMatrix * tp;\n#endif\nvec3 wp = (modelMatrix * tp).xyz; vec4 q = projectionMatrix * viewMatrix * vec4(wp + normalize(uCam - wp) * uPull, 1.); if (q.w > 0.) gl_Position.z = q.z / q.w * gl_Position.w; }"); }; c.customProgramCacheKey = () => "mine" + (m.userData.pre ? m.userData.key : ""); this.M.set(m, c); return c;
  }
  put(i, x, y, z, tx, ty, tz, sx, sz) { const o = this.cars[i]; if (!o) return; o.visible = true; const l = Math.hypot(tx, ty, tz) || 1; tx /= l; ty /= l; tz /= l; const h = Math.hypot(tx, tz) || 1, rx = -tz / h, rz = tx / h, uy = h, Ux = -tx * ty / h, Uz = -tz * ty / h; o.matrix.set(rx * sx, Ux * sx, -tx * sz, x, 0, uy * sx, -ty * sz, y, rz * sx, Uz * sx, -tz * sz, z, 0, 0, 0, 1); o.matrixWorldNeedsUpdate = true; }
  clear() { for (const c of this.cars) c.visible = false; }
  free() { this.dead = true; this.g.removeFromParent(); this.g.traverse((o) => { o.geometry?.dispose(); for (const m of [o.material].flat()) if (m) { if (!m.userData.keepMap) m.map?.dispose(); m.dispose(); } }); }
}

export class Fleet {
  constructor(map, sim) {
    this.map = map; this.sim = sim; this.on = false; this.selected = null; this.solo = null; this.showBus = true; this.chase = false; this.sky = { alt: 40, az: 180 }; this.M = new THREE.Matrix4(); this.Mi = new THREE.Matrix4(); this.c = [0, 0]; this.fade = 1; this.labels = [];
    const self = this; this.layer = { id: "incheon-go-fleet", type: "custom", renderingMode: "3d", onAdd(m, gl) { self.init(m, gl); }, render(gl, args) { if (self.on) self.render(gl, args); }, onRemove() { self.renderer?.dispose(); self.renderer = null; } };
  }
  install() {   // 건물(3D)을 다 그린 다음, 글자보다 먼저 그려야 건물 뒤로 가려지고 노선 위로 지나가요
    if (this.map.getLayer(this.layer.id)) return; const L = this.map.getStyle()?.layers || []; let k = -1; L.forEach((l, i) => { if (l.type === "fill-extrusion") k = i; }); this.map.addLayer(this.layer, L.slice(k + 1).find((l) => l.type === "symbol")?.id);
  }
  init(m, gl) {
    this.renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: true }); this.renderer.autoClear = false; this.camera = new THREE.Camera(); this.scene = new THREE.Scene(); this.U = uniforms();
    this.dither = { value: 0 }; const mat = (o = {}) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...this.U, uGhost: { value: o.xray ? 2 : o.ghost ? 1 : 0 }, uFade: { value: 1 }, uPull: { value: o.pull ?? 24 }, uDither: this.dither }, ...(o.xray ? { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor } : {}), transparent: Boolean(o.ghost) && !o.xray, depthWrite: !o.ghost, depthTest: !o.ghost || Boolean(o.xray), depthFunc: o.xray ? THREE.GreaterDepth : THREE.LessEqualDepth, side: o.side || THREE.FrontSide });
    const solid = mat(), busM = mat({ pull: 3 }), ghost = mat({ ghost: true }), xray = mat({ ghost: true, xray: true }), xrayB = mat({ ghost: true, xray: true, pull: 3 }), S = COARSE ? 0.5 : 1; this.mat = { solid, ghost };
    const mid = carMid(), end = carEnd(), lite = carLite(), bus = busShape();
    this.h = { mid: new Herd(mid, 900, solid), end: new Herd(end, 400, solid), lite: new Herd(lite, 1500, solid), midG: new Herd(mid, 700, ghost), endG: new Herd(end, 300, ghost), liteG: new Herd(lite, 1200, ghost), bus: new Herd(bus, 1400 * S, busM), midX: new Herd(mid, 40, xray), endX: new Herd(end, 8, xray), busX: new Herd(bus, 4, xrayB) };
    const plane = new THREE.BufferGeometry(); plane.setAttribute("position", new THREE.Float32BufferAttribute([-0.5, 0, 0.5, 0.5, 0, 0.5, 0.5, 0, -0.5, -0.5, 0, -0.5], 3)); plane.setIndex([0, 1, 2, 0, 2, 3]);
    this.h.q = new Herd(plane, 2600 * S, new THREE.ShaderMaterial({ vertexShader: QV, fragmentShader: QF, uniforms: this.U, ...PREMUL, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide })); this.h.q.mesh.renderOrder = 1;
    for (const k of ["midG", "endG", "liteG"]) this.h[k].mesh.renderOrder = 4; for (const k of ["midX", "endX", "busX"]) this.h[k].mesh.renderOrder = -2;   // 비쳐 보이는 모습은 차를 그리기 전에(건물에 가린 곳에만)
    for (const k in this.h) this.scene.add(this.h[k].mesh);
    { const s = new THREE.DirectionalLight(0xfff4de, 2.1); s.position.set(-0.5, 0.9, 0.55); this.scene.add(new THREE.HemisphereLight(0xffffff, 0x9a948a, 1.9), s); }   // 내가 탄 차를 비추는 빛(나머지는 스스로 밝기를 셈해요)
    // 빛 점
    const N = 3200; this.pt = { n: 0, pos: new Float32Array(N * 3), tint: new Float32Array(N * 3), dot: new Float32Array(N * 2), max: N }; const pg = new THREE.BufferGeometry(); for (const [k, a, s] of [["position", this.pt.pos, 3], ["tint", this.pt.tint, 3], ["dot", this.pt.dot, 2]]) pg.setAttribute(k, new THREE.BufferAttribute(a, s).setUsage(THREE.DynamicDrawUsage));
    this.points = new THREE.Points(pg, new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, uniforms: this.U, ...PREMUL, depthTest: false })); this.points.frustumCulled = false; this.points.renderOrder = 6; this.scene.add(this.points);
    // 빛 꼬리
    const TN = 260 * 14; this.tl = { pos: new Float32Array(TN * 2 * 3), tint: new Float32Array(TN * 2 * 4), n: 0, max: 260 }; const tg = new THREE.BufferGeometry(); tg.setAttribute("position", new THREE.BufferAttribute(this.tl.pos, 3).setUsage(THREE.DynamicDrawUsage)); tg.setAttribute("tint", new THREE.BufferAttribute(this.tl.tint, 4).setUsage(THREE.DynamicDrawUsage));
    const ix = []; for (let r = 0; r < 260; r++) for (let j = 0; j < 13; j++) { const o = (r * 14 + j) * 2; ix.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } tg.setIndex(ix); this.trail = new THREE.Mesh(tg, new THREE.ShaderMaterial({ vertexShader: RV, fragmentShader: RF, uniforms: this.U, ...PREMUL, depthTest: false, side: THREE.DoubleSide })); this.trail.frustumCulled = false; this.trail.renderOrder = 3; this.scene.add(this.trail);
    // 고가·승강장
const dm = mat({ side: THREE.DoubleSide }), um = mat({ ghost: true, side: THREE.DoubleSide }); this.statics = buildStatic(this.sim).map((s) => { const o = { id: s.id, deck: new THREE.Mesh(s.solid, dm), under: new THREE.Mesh(s.ghost, um) }; o.under.renderOrder = 2; for (const m2 of [o.deck, o.under]) { m2.frustumCulled = false; this.scene.add(m2); } return o; }); this.underMat = um;
  }
  /** 하늘과 해: 높이에 따라 빛깔이 이어져서 바뀌어요 */
  setSky({ alt, az }) { this.sky = { alt, az }; }
  light() {
    const { alt, az } = this.sky, U = this.U, day = step(-4, 14, alt), night = 1 - step(-9, 0.5, alt), glow = step(-10, 0, alt) * (1 - step(4, 20, alt)), a = az * 0.0174533, e = Math.max(12, alt) * 0.0174533;
    U.uSun.value.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)).normalize(); U.uNight.value = night;
    U.uSunC.value.setRGB(1.25 * day + 0.55 * glow, 1.16 * day + 0.28 * glow, 1.0 * day + 0.12 * glow); U.uSky.value.setRGB(0.62 * day + 0.34 * glow + 0.055, 0.74 * day + 0.28 * glow + 0.075, 0.9 * day + 0.36 * glow + 0.14); U.uGnd.value.setRGB(0.3 * day + 0.16 * glow + 0.03, 0.31 * day + 0.12 * glow + 0.035, 0.31 * day + 0.12 * glow + 0.06);
  }
  render(gl, args) {
    const arr = args.defaultProjectionData?.mainMatrix || args.projectionMatrix; if (!arr || !this.renderer) return;
    const map = this.map, ctr = map.getCenter(), [cx, cz] = toLocal(ctr.lng, ctr.lat), zoom = map.getZoom(), mpp = 1 / (MS * 512 * 2 ** zoom); this.c = [cx, cz]; this.mpp = mpp; this.zoom = zoom;
    this.M.fromArray(arr).multiply(new THREE.Matrix4().set(MS, 0, 0, OX + cx * MS, 0, 0, MS, OY + cz * MS, 0, MS, 0, 0, 0, 0, 0, 1)); this.Mi.copy(this.M).invert();
    const q = new THREE.Vector4(0, 0, 1, 0).applyMatrix4(this.Mi); this.U.uCam.value.set(q.x / q.w, q.y / q.w, q.z / q.w); this.U.uTime.value = (performance.now() / 1000) % 1000; this.U.uDpr.value = map.getPixelRatio?.() ?? 1; this.light();
    this.fill(zoom, mpp, cx, cz);
this.dither.value = this.chase ? 1 : 0; this.underMat.uniforms.uFade.value = step(12.6, 14, zoom); for (const o of this.statics) { const off = this.sim.off.has(o.id); o.deck.visible = zoom > 13 && !off; o.under.visible = zoom > 12.6 && !off && o.under.geometry.attributes.position.count > 0; for (const m of [o.deck, o.under]) { m.position.set(-cx, 0, -cz); m.updateMatrixWorld(); } }
    this.camera.projectionMatrix.copy(this.M); this.renderer.resetState(); const vp = gl.getParameter(gl.VIEWPORT); this.renderer.setViewport(vp[0], vp[1], vp[2], vp[3]); this.renderer.render(this.scene, this.camera); this.renderer.resetState();
  }
  point(x, y, z, col, size, a) { const p = this.pt, i = p.n; if (i >= p.max || a <= 0.01) return; p.n++; p.pos[i * 3] = x; p.pos[i * 3 + 1] = y; p.pos[i * 3 + 2] = z; p.tint.set(col, i * 3); p.dot[i * 2] = size; p.dot[i * 2 + 1] = a; }
  drawRail(v, zoom, mpp, cx, cz) {
    const r = v.run, info = r.info, tr = r.track, col = rgbOf(r.color), dir = r.dir, h = this.h, sel = v.key === this.selected || v.key === "solo" ? 1 : 0, dx0 = v.x - cx, dz0 = v.z - cz, far = Math.hypot(dx0, dz0), L0 = level(info, v.p), a = this._a || (this._a = {}), b = this._b || (this._b = {});
    const tiny = lerp(0.62, 1, step(9.4, 11.2, zoom)), wpx = lerp(6.4, 3.6, step(12.5, 15.8, zoom)) * tiny, W = Math.max(info.line.id === "incheon2" || info.line.id === "maglev" ? 2.7 : info.line.id === "wolmi" ? 2.4 : 3.1, wpx * mpp), H = 3.8 * Math.max(1, (W / 3.1) * 0.9), nat = r.cars * r.carLen, Ls = Math.max(1, (lerp(17 + r.cars * 2.3, 14 + r.cars * 2, step(12, 15, zoom)) * tiny * mpp) / nat), sp = r.carLen * Ls, side = (r.plan.loop ? 0 : LEFT.has(info.line.id) ? 1 : -1) * Math.max(FOUR.has(info.line.id) && !r.plan.express ? 5.3 : 2.05, W * 0.6);
    // 오른쪽 = 가는 방향에서 (-tz, tx)
    const lit = zoom < 14.2, fade = 1 - step(14.6, 15.5, zoom);
    if (fade > 0) this.point(dx0 + v.tz * side, L0.y + H * 0.6, dz0 - v.tx * side, col, (this.U.uDark.value > 0.4 ? 32 : 24) * tiny * (sel ? 1.5 : 1), fade * (L0.under ? 0.62 : 0.95));
    if (zoom < 14.6 && this.tl.n < this.tl.max && v.v > 0.3) {   // 빛 꼬리: 지나온 길을 따라
      const T = this.tl, len = 54 * tiny * mpp * (sel ? 1.6 : 1), o = T.n * 14; T.n++; const f2 = 1 - step(13.6, 14.6, zoom);
      for (let j = 0; j < 14; j++) { const k = j / 13, p = v.p - dir * (sp * r.cars * 0.3 + len * k); tr.at(p, a); const tx = a.tx * dir, tz = a.tz * dir, w = W * 0.62 * (1 - k * 0.75), x = a.x - cx + tz * side, z = a.z - cz - tx * side, al = (1 - k) * f2 * (L0.under ? 0.6 : 1), q = (o + j) * 2; for (const [m, sg] of [[0, 1], [1, -1]]) { const i = (q + m) * 3, c = (q + m) * 4; T.pos[i] = x - tz * w * sg; T.pos[i + 1] = L0.y + 0.4; T.pos[i + 2] = z + tx * w * sg; T.tint[c] = col[0]; T.tint[c + 1] = col[1]; T.tint[c + 2] = col[2]; T.tint[c + 3] = al; } }
    }
    if (far > 4200 * mpp + nat && zoom > 12) return;
    const n = r.cars, hl = this.chase ? 0 : sel, beamOn = this.U.uNight.value > 0.2;
    for (let i = 0; i < n; i++) {
      const p = v.p + dir * ((n - 1) / 2 - i) * sp, half = sp * 0.36; tr.at(p + half, a); tr.at(p - half, b); let tx = (a.x - b.x) * dir, tz = (a.z - b.z) * dir; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l; const LA = level(info, p + half * dir), LB = level(info, p - half * dir), y = (LA.y + LB.y) / 2, under = LA.under && LB.under, gone = under ? 1 - Math.min(LA.k, LB.k) : 0, x = (a.x + b.x) / 2 - cx + tz * side, z = (a.z + b.z) / 2 - cz - tx * side, ty = (LA.y - LB.y) / (2 * half);
      const first = i === 0, last = i === n - 1, seed = ((v.i * 7 + i * 13) % 17) / 17, len = sp * 0.972;
      const mine = v.key === "solo" && this.mine?.ok && zoom > 15.4 && !under; if (mine) this.mine.put(i, x, y, z, tx, ty, tz, W / 3.0, sp / this.mine.L);
      else if (lit) h[under ? "liteG" : "lite"].add(x, y, z, tx, ty, tz, W, H, len, col, first ? 1 : 0, hl, seed, gone);
      else if (first) h[under ? "endG" : "end"].add(x, y, z, tx, ty, tz, W, H, len, col, 1, hl, seed, gone);
      else if (last) h[under ? "endG" : "end"].add(x, y, z, -tx, -ty, -tz, W, H, len, col, -1, hl, seed, gone);   // 꼬리 칸은 돌려 세워요(빨간 불)
      else h[under ? "midG" : "mid"].add(x, y, z, tx, ty, tz, W, H, len, col, 0, hl, seed, gone);
      if (sel && !lit && !under) h[first || last ? "endX" : "midX"].add(x, y, z, last && !first ? -tx : tx, last && !first ? -ty : ty, last && !first ? -tz : tz, W, H, len, col, 0, 0, seed);   // 고른 열차는 건물에 가려도 비쳐 보여요
      if (zoom > 14.2 && !under) h.q.add(x, 0.12, z, tx, 0, tz, W * 2.1, 1, len * 1.12, col, 0);
      if (first && beamOn && !under && zoom > 13.4) h.q.add(x + tx * (len / 2 + 34), y + 0.35, z + tz * (len / 2 + 34), tx, 0, tz, 20, 1, 68, col, 1, 0.75);
    }
    if (sel && !this.chase) h.q.add(dx0 + v.tz * side, L0.y + 0.3, dz0 - v.tx * side, 0, 0, 1, Math.max(nat * Ls * 1.25, 70 * mpp), 1, Math.max(nat * Ls * 1.25, 70 * mpp), col, 2);
  }
  drawBus(v, zoom, mpp, cx, cz) {
    const col = rgbOf(v.run.color), sel = v.key === this.selected || v.key === "solo" ? 1 : 0, x0 = v.x - cx, z0 = v.z - cz, far = Math.hypot(x0, z0), fade = 1 - step(14.4, 15.4, zoom), W = Math.max(2.5, lerp(5, 3.2, step(13, 16, zoom)) * mpp), side = -Math.max(2.4, W * 0.7), x = x0 + v.tz * side, z = z0 - v.tx * side;
    if (fade > 0 && far < 6000 * mpp) this.point(x, 3, z, col, -lerp(8, 15, step(9.5, 13.5, zoom)) * (sel ? 2 : 1), fade * (sel ? 1 : 0.92));
    if (zoom > 13.6 && far < 3000 * mpp + 60) { const L = Math.max(11, 11 * mpp), H = 3.2 * Math.max(1, (W / 2.5) * 0.9); if (v.key === "solo" && this.mine?.ok && zoom > 15.4) this.mine.put(0, x, 0.05, z, v.tx, 0, v.tz, W / 2.5, L / 11); else this.h.bus.add(x, 0.05, z, v.tx, 0, v.tz, W, H, L, col, 1, this.chase ? 0 : sel, ((v.i * 5) % 11) / 11); if (sel) this.h.busX.add(x, 0.05, z, v.tx, 0, v.tz, W, H, L, col); this.h.q.add(x, 0.1, z, v.tx, 0, v.tz, W * 1.8, 1, L * 1.15, col, 0); if (this.U.uNight.value > 0.2 && zoom > 14.4) this.h.q.add(x + v.tx * (L / 2 + 11), 0.3, z + v.tz * (L / 2 + 11), v.tx, 0, v.tz, 9, 1, 22, col, 1, 0.6); }
    if (sel && !this.chase) this.h.q.add(x, 0.4, z, 0, 0, 1, Math.max(34, 60 * mpp), 1, Math.max(34, 60 * mpp), col, 2);
  }
  fill(zoom, mpp, cx, cz) {
    if (this.mine && this.mine.key !== this.solo) { this.mine.free(); this.mine = null; } if (this.solo && !this.mine) { this.mine = new Mine(this.solo.run, this.U); this.mine.key = this.solo; this.mine.load(this.scene).then(() => this.map.triggerRepaint()).catch((e) => console.warn("내가 탄 차:", e)); } if (this.mine) { this.mine.clear(); this.mine.g.visible = zoom > 15.4; }
    for (const k in this.h) this.h[k].clear(); this.pt.n = 0; this.tl.n = 0;
    if (this.showBus) for (const v of this.sim.buses) this.drawBus(v, zoom, mpp, cx, cz);
    for (const v of this.sim.vehicles) this.drawRail(v, zoom, mpp, cx, cz);
    if (this.solo) { const S = this.solo; this.selected = null; S.run.kind === "bus" ? this.drawBus(S, zoom, mpp, cx, cz) : this.drawRail(S, zoom, mpp, cx, cz); }
    for (const k in this.h) this.h[k].flush();
    const g = this.points.geometry; g.setDrawRange(0, this.pt.n); this.points.visible = this.pt.n > 0; for (const [k, s] of [["position", 3], ["tint", 3], ["dot", 2]]) { const a = g.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, this.pt.n * s); a.needsUpdate = true; }
    const t = this.trail.geometry; t.setDrawRange(0, this.tl.n * 78); this.trail.visible = this.tl.n > 0; for (const [k, s] of [["position", 3], ["tint", 4]]) { const a = t.attributes[k]; a.clearUpdateRanges(); a.addUpdateRange(0, this.tl.n * 28 * s); a.needsUpdate = true; }
  }
  /** 화면 자리(px): 탈것·역을 누를 때와 이름표에 써요 */
  screen(x, y, z) { const e = this.M.elements, X = x - this.c[0], Z = z - this.c[1], w = e[3] * X + e[7] * y + e[11] * Z + e[15]; if (w <= 0) return null; const c = this.map.getContainer(); return [((e[0] * X + e[4] * y + e[8] * Z + e[12]) / w + 1) * 0.5 * c.clientWidth, (1 - (e[1] * X + e[5] * y + e[9] * Z + e[13]) / w) * 0.5 * c.clientHeight]; }
  pick(px, py, r = 18) {
    let best = null, bd = r; const test = (v, y, bias) => { const s = this.screen(v.x, y, v.z); if (!s) return; const d = Math.hypot(s[0] - px, s[1] - py) + bias; if (d < bd) { bd = d; best = v; } };
    for (const v of this.sim.vehicles) {
      const L = level(v.run.info, v.p).y; test(v, L + 2, 0);
      if (this.zoom > 14) { const a = {}, n = v.run.cars; for (let i = 0; i < n; i++) { v.run.track.at(v.p + ((n - 1) / 2 - i) * v.run.carLen, a); const s = this.screen(a.x, L + 2, a.z); if (s) { const d = Math.hypot(s[0] - px, s[1] - py); if (d < bd) { bd = d; best = v; } } } }
    }
    if (this.showBus && this.zoom > 11) for (const v of this.sim.buses) test(v, 2, 5); return best;
  }
}
