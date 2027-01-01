// INCHEON GO! — 아바타 옷장 (2027-01-01): 뒤에서 봐도 예쁜 옷과 머리. 주름·무늬·등판 그림, 새 윗옷·치마·가방, 걸음과 돌아서는 움직임을 따라 늦게 흔들리는 머리카락과 옷자락.
//   avatar.js 가 몸과 뼈대를 만들고, 여기서는 그 위에 얹는 모양과 천의 흔들림만 맡아요. 치수는 avatar.js 의 예전 몸 치수(엉덩이 0.46 · 목 0.835)예요 — 맨 끝에 fit() 이 새 몸매로 옮겨요.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
const PI = Math.PI, sst = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mixv = (a, b, t) => a + (b - a) * t;

// ── 흔들림: 머리카락과 옷자락은 몸보다 조금 늦게 따라와요 ─────────────────────────────
// sw = { value: [옆, 앞뒤, 돌아간 만큼, 위아래] } — animateAvatar 가 용수철처럼 셈해 넣어요. y0(안 흔들림) → y1(끝, 가장 많이), k: 세기
// oy(옷자락만): 이 조각의 0 이 몸에서 얼마나 높은지 — 앉으면 앞자락은 허벅지를 덮고 무릎에서 늘어지고, 뒷자락은 의자 위로 퍼져요. sw.sit = { value: [앉은 만큼, 엉덩이 높이, 허벅지 길이, 허벅지 굵기] }
const SIT = `uniform vec4 uSit; uniform vec2 uSitY;
float sitD_(vec3 p) { return max(0., uSit.y + uSit.w - p.y - uSitY.x); } float sitF_(vec3 p) { return smoothstep(-.30, .42, p.z / max(length(p.xz), .02)); }
vec3 sitP_(vec3 p) { float d = sitD_(p), f = sitF_(p), L = uSit.z, s = min(d, L), g = smoothstep(0., .09, d), r = length(p.xz), rw = mix(r, min(r, .118), g), o = uSitY.y * g, rb = min(r, max(.136, r - d * .32)); vec2 u = p.xz / max(r, .001);
  vec3 a = vec3(u.x * (mix(r, max(rb, .146), g) + o), p.y + d - .012 * g - s * .10 - max(0., d - L) * .96 + o * (1. - smoothstep(L - .02, L + .04, d)), u.y * rw + s * .92 + .022 * g + o), b = vec3(u.x * (rb + o), p.y + d - .105 * (1. - exp(-d / .105)) + o, u.y * (rb + o)); return mix(p, mix(b, a, f), uSit.x * step(.00001, d)); }
`;
export function swayable(m, sw, y0, y1, k = 1, oy = null, lay = 0) {   // lay: 겹쳐 입은 겉자락이 얼마나 바깥인지(m)
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey?.() || ""; m.userData.swayTo = (n) => swayable(n, sw, y0, y1, k, oy, lay); const sit = oy !== null && sw.sit;   // 같은 흔들림을 다른 재질(깊이 그림)에도
  m.onBeforeCompile = (sh, r) => { prev?.call(m, sh, r); sh.uniforms.uSwing = sw; sh.uniforms.uSwY = { value: new THREE.Vector3(y0, y1, k) }; if (sit) { sh.uniforms.uSit = sw.sit; sh.uniforms.uSitY = { value: new THREE.Vector2(oy, lay) }; }
    if (sit) sh.vertexShader = SIT + sh.vertexShader.replace("#include <beginnormal_vertex>", `#include <beginnormal_vertex>
{ float d_ = sitD_(position), f_ = sitF_(position), w_ = uSit.x * smoothstep(0., .035, d_) * mix(.8, .86 * (1. - smoothstep(uSit.z - .035, uSit.z + .035, d_)), f_); objectNormal = normalize(mix(objectNormal, vec3(0., 1., 0.), w_)); }`);
    sh.vertexShader = "uniform vec4 uSwing; uniform vec3 uSwY;\n" + sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
{ float sw_ = clamp((uSwY.x - position.y) / (uSwY.x - uSwY.y), 0., 1.15); sw_ *= sw_ * uSwY.z; transformed.xz += sw_ * (uSwing.xy + uSwing.z * vec2(-position.z, position.x)); transformed.y += sw_ * uSwing.w; ${sit ? "transformed = sitP_(transformed);" : ""} }`); };
  m.customProgramCacheKey = () => key + (sit ? "-swaysit" : "-sway"); return m;
}
/** 머릿결에 도는 둥근 빛띠(천사 고리): 가닥마다 높이가 조금씩 달라요. 받은 빛만큼만 밝아요 */
export function shine(m, k = 0.5) {
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey?.() || "";
  m.onBeforeCompile = (sh, r) => { prev?.call(m, sh, r); sh.uniforms.uShineK = { value: k }; sh.vertexShader = "varying vec3 vHairP;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvHairP = position;");
    sh.fragmentShader = "varying vec3 vHairP; uniform float uShineK;\n" + sh.fragmentShader.replace("#include <opaque_fragment>", `{ float ha_ = atan(vHairP.x, vHairP.z), hb_ = vHairP.y / (length(vHairP) > .7 ? 1. : .165) - .50 - .045 * sin(ha_ * 17.) - .03 * sin(ha_ * 41. + 1.); float band_ = smoothstep(.17, .02, abs(hb_)) * .9 + smoothstep(.10, .0, abs(hb_ + .30)) * .28, lit_ = saturate(dot(outgoingLight, vec3(.2126, .7152, .0722)) * 7.); outgoingLight += (diffuseColor.rgb * 1.5 + vec3(.05, .045, .04)) * band_ * lit_ * uShineK; }
#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => key + "-shine"; return m;
}
/** 용수철 한 걸음: speed 빠르기, side 좌우 무게, bob 위아래, ry 지금 바라보는 쪽(라디안) */
export function swing(u, sw, dt, t, { speed = 0, w = 0, run = 0, phase = 0, ry = 0, calm = false }) {
  const S = u.swingS || (u.swingS = { p: [0, 0, 0, 0], v: [0, 0, 0, 0], ry }); let dr = ry - S.ry; dr = Math.atan2(Math.sin(dr), Math.cos(dr)); S.ry = ry; if (dt <= 0) return;
  const om = Math.max(-7, Math.min(7, dr / dt)); u.om = (u.om || 0) + (om - (u.om || 0)) * Math.min(1, dt * 7); const air = calm ? 0 : 1, T = [(-0.015 * Math.sin(phase - 0.5) * (1 + run) * w + 0.0035 * Math.sin(t * 1.25 + u.seed)) * air, -Math.min(0.08, speed * 0.016) * w + 0.008 * Math.sin(phase * 2) * w * (1 + run), om * 0.075, (0.008 + 0.014 * run) * Math.sin(phase * 2 + 1.1) * w];
  const h = Math.min(dt, 0.05), n = h > 0.025 ? 2 : 1, q = h / n; for (let s = 0; s < n; s++) for (let i = 0; i < 4; i++) { S.v[i] += ((T[i] - S.p[i]) * (i === 2 ? 62 : 90) - S.v[i] * (i === 2 ? 7.5 : 9.5)) * q; S.p[i] += S.v[i] * q; }
  sw.value.set(S.p[0], S.p[1], Math.max(-0.75, Math.min(0.75, S.p[2])), S.p[3]);
}

// ── 주름 ─────────────────────────────────────────────────────────────────────
const nrm = (g) => { g.computeVertexNormals(); const q = g.attributes.position, n = g.attributes.normal, seen = new Map(), v = new THREE.Vector3();   // 돌림 모양의 이음매(처음과 끝)가 꺾여 보이지 않게 같은 자리의 빛 방향을 모아요
  for (let i = 0; i < q.count; i++) { const k = `${Math.round(q.getX(i) * 2e4)},${Math.round(q.getY(i) * 2e4)},${Math.round(q.getZ(i) * 2e4)}`; (seen.get(k) || seen.set(k, []).get(k)).push(i); } for (const L of seen.values()) if (L.length > 1) { v.set(0, 0, 0); for (const i of L) v.add(new THREE.Vector3().fromBufferAttribute(n, i)); v.normalize(); for (const i of L) n.setXYZ(i, v.x, v.y, v.z); } return g; };
/** 세로 주름: n 개. amp(y) 주름 깊이, kind "soft" 둥근 주름(한복 치마) | "knife" 한쪽으로 접은 주름(교복 치마) */
export function pleat(g, n, amp, kind = "soft", vary = 0) {
  const q = g.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), r = Math.hypot(x, z); if (r < 0.03) continue; const a = Math.atan2(x, z), f = ((a * n) / (2 * PI) % 1 + 1) % 1, wob = vary ? vary * Math.sin(a * 5 + 1.3) + vary * 0.6 * Math.sin(a * 11 + 4) : 0;
    const k = kind === "knife" ? (f < 0.8 ? f / 0.8 : 1 - (f - 0.8) / 0.2) - 0.5 : Math.sin((f + wob) * 2 * PI) * 0.5 - 0.1 * Math.cos((f + wob) * 4 * PI), d = amp(y) * k; q.setX(i, x * (1 + d / r)); q.setZ(i, z * (1 + d / r)); } return nrm(g);
}
const lathe = (pts, seg, zs = 1) => { let a = 0; for (let i = 0; i < pts.length; i++) { const [x1, y1] = pts[i], [x2, y2] = pts[(i + 1) % pts.length]; a += x1 * y2 - x2 * y1; } return new THREE.LatheGeometry((a < 0 ? pts.slice().reverse() : pts).map(([r, y]) => new THREE.Vector2(r, y)), seg).scale(1, 1, zs); };
/** 윤곽을 높이 방향으로 잘게 나눠요(주름이 아래로 부드럽게 이어지게) */
const fine = (pts, step = 0.022) => { const o = [pts[0]]; for (let i = 1; i < pts.length; i++) { const [r0, y0] = pts[i - 1], [r1, y1] = pts[i], n = Math.max(1, Math.ceil(Math.abs(y1 - y0) / step)); for (let k = 1; k <= n; k++) o.push([mixv(r0, r1, k / n), mixv(y0, y1, k / n)]); } return o; };
/** 무늬 자리(uv): 둘레 1 바퀴 = 0~1, 높이는 실제 길이로 */
const uvY = (g, y0, h) => { const q = g.attributes.position, n = q.count, A = new Float32Array(n * 2), old = g.attributes.uv; for (let i = 0; i < n; i++) { A[i * 2] = old ? old.getX(i) : Math.atan2(q.getX(i), q.getZ(i)) / (2 * PI) + 0.5; A[i * 2 + 1] = (q.getY(i) - y0) / h; } g.setAttribute("uv", new THREE.BufferAttribute(A, 2)); return g; };

export const CUT = {
  // 교복 치마: 한쪽으로 접은 주름 스무 개. 허리에서는 눌리고 아래로 갈수록 벌어져요
  skirt: (sg) => uvY(pleat(lathe(fine([[0.001, 0.3], [0.196, 0.3], [0.212, 0.303], [0.209, 0.318], [0.19, 0.38], [0.158, 0.44], [0.128, 0.462], [0.118, 0.5], [0.11, 0.53], [0.001, 0.53]]), sg(200), 0.8), 20, (y) => 0.013 * (1 - sst(0.3, 0.47, y)) + 0.002, "knife"), 0.3, 0.2),
  // 한복 치마: 가슴에서 잔주름을 잡아 아래로 퍼지는 둥근 주름
  chima: (sg) => pleat(lathe(fine([[0.001, 0.07], [0.238, 0.07], [0.25, 0.075], [0.25, 0.095], [0.235, 0.22], [0.21, 0.37], [0.18, 0.5], [0.158, 0.6], [0.152, 0.64], [0.001, 0.64]], 0.03), sg(216), 0.86), 24, (y) => 0.004 + 0.015 * sst(0.62, 0.28, y), "soft", 0.10).translate(0, -0.62, 0),
  cloak: (sg) => pleat(lathe(fine([[0.001, 0.29], [0.228, 0.29], [0.236, 0.296], [0.23, 0.36], [0.206, 0.5], [0.181, 0.62], [0.162, 0.72], [0.136, 0.79], [0.075, 0.828], [0.001, 0.832]], 0.03), sg(144), 0.84), 11, (y) => 0.017 * sst(0.72, 0.3, y), "soft", 0.12),
  cloakHem: (sg) => { const g = new THREE.TorusGeometry(0.231, 0.0125, sg(10, 5), sg(144)).rotateX(PI / 2).scale(1, 1, 0.84); return pleat(g, 11, () => 0.0165, "soft", 0.12).translate(0, 0.295, 0); },
  // 패딩: 누빈 줄마다 볼록해요
  puffer: (sg) => { const P = [[0.001, 0.45], [0.14, 0.45]], rows = [0.455, 0.522, 0.589, 0.656, 0.72, 0.778], base = [0.149, 0.152, 0.155, 0.157, 0.152, 0.128]; for (let k = 0; k < 5; k++) for (let j = 0; j <= 7; j++) { const t = j / 7, y = mixv(rows[k], rows[k + 1], t); P.push([mixv(base[k], base[k + 1], t) + 0.0175 * Math.pow(Math.sin(PI * t), 0.62), y]); } P.push([0.1, 0.81], [0.07, 0.83], [0.001, 0.833]); return lathe(P, sg(48), 0.84); },
  pufferArm: (sg, lo) => { const P = lo ? [[0.001, 0.045], [0.03, 0.043]] : [[0.001, 0.05], [0.034, 0.046]], Y = lo ? [0.03, -0.04, -0.1] : [0.03, -0.045, -0.112]; for (let k = 0; k < 2; k++) for (let j = 0; j <= 6; j++) { const t = j / 6; P.push([(lo ? 0.044 - 0.003 * k : 0.05) + 0.0125 * Math.pow(Math.sin(PI * t), 0.62), mixv(Y[k], Y[k + 1], t)]); } P.push([0.001, Y[2] - 0.001]); return lathe(P, sg(26)); },
  pufferNeck: (sg) => { const P = []; for (let j = 0; j <= 8; j++) { const t = j / 8; P.push([0.088 + 0.014 * Math.sin(PI * t), mixv(0.80, 0.858, t)]); } P.push([0.07, 0.855], [0.07, 0.80]); return lathe(P, sg(36), 0.95); },
  // 두루마기: 무릎 아래까지 내려오는 겉옷. 윗부분(어깨~허리)과 자락(허리 아래)으로 나눠 자락만 걸음을 따라 움직여요
  coatTop: (sg) => lathe([[0.001, 0.49], [0.15, 0.49], [0.1645, 0.4925], [0.1648, 0.497], [0.163, 0.512], [0.159, 0.6], [0.157, 0.68], [0.153, 0.74], [0.145, 0.78], [0.119, 0.812], [0.068, 0.832], [0.001, 0.835]], sg(40), 0.82),
  coatHem: (sg) => pleat(lathe(fine([[0.001, 0.14], [0.222, 0.14], [0.232, 0.145], [0.229, 0.17], [0.207, 0.32], [0.18, 0.44], [0.1625, 0.505], [0.15, 0.53], [0.001, 0.53]], 0.03), sg(120), 0.828), 8, (y) => 0.010 * sst(0.48, 0.18, y), "soft", 0.1).translate(0, -0.5, 0),
  // 개화기 양복 윗도리: 허리가 살짝 들어가고 엉덩이를 덮어요
  jacket: (sg) => lathe([[0.001, 0.365], [0.158, 0.365], [0.168, 0.37], [0.166, 0.41], [0.154, 0.5], [0.149, 0.57], [0.155, 0.66], [0.158, 0.72], [0.15, 0.772], [0.122, 0.81], [0.072, 0.83], [0.001, 0.833]], sg(44), 0.8),
  tee: (sg, T) => uvY(lathe(T, sg(40), 0.78), 0.46, 0.37),
  // 체험학습 조끼: 얇은 그물 조끼
  vest: (sg) => lathe([[0.001, 0.47], [0.149, 0.47], [0.152, 0.48], [0.153, 0.6], [0.157, 0.7], [0.153, 0.75], [0.1255, 0.804], [0.078, 0.8285], [0.001, 0.8288]], sg(44), 0.8),
  ring: (sg, r, y, h, zs = 0.8) => lathe([[r - 0.004, 0], [r, 0.0008], [r + 0.0012, h / 2], [r, h - 0.0008], [r - 0.004, h]], sg(56), zs).translate(0, y, 0),
};
/** 몸 겉면(앞 +1 · 뒤 −1)에 눌러 붙인 네모 판: 등판 그림·주머니·깃. prof(y) 반지름, zs 납작함 */
export function plate(w, h, y, prof, zs, side = 1, out = 0.0022, x0 = 0, nx = 14, ny = 10, shape = null) {
  const g = new THREE.PlaneGeometry(w, h, nx, ny), q = g.attributes.position; for (let i = 0; i < q.count; i++) { let x = q.getX(i), v = q.getY(i); if (shape) [x, v] = shape(x / w, v / h, w, h); const X = x + x0, Y = y + v, r = prof(Y) + out; q.setXYZ(i, side * X, Y, side * zs * Math.sqrt(Math.max(1e-5, r * r - X * X))); } g.computeVertexNormals(); return g;
}

// ── 무늬 ─────────────────────────────────────────────────────────────────────
const TEX = new Map(), hex = (c, k = 1, to = "#ffffff", t = 0) => "#" + new THREE.Color(c).multiplyScalar(k).lerp(new THREE.Color(to), t).getHexString();
function tex(key, w, h, draw, rep = null) { if (TEX.has(key)) return TEX.get(key); const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } t.userData.keep = true; TEX.set(key, t); return t; }
export const PRINT = {
  plaid: (c) => tex("plaid" + c, 128, 128, (x, w) => { x.fillStyle = c; x.fillRect(0, 0, w, w); const B = (o, s, col, a) => { x.globalAlpha = a; x.fillStyle = col; x.fillRect(o, 0, s, w); x.fillRect(0, o, w, s); }; B(14, 40, hex(c, 0.55), 0.55); B(30, 8, "#fff4dd", 0.6); B(84, 6, hex(c, 0.45), 0.8); B(98, 3, "#ffd9a0", 0.75); x.globalAlpha = 1; }, [10, 2.4]),
  stripe: (c) => tex("stripe" + c, 8, 128, (x, w, h) => { x.fillStyle = "#fbf6ea"; x.fillRect(0, 0, w, h); x.fillStyle = c; for (const y of [10, 42, 74, 106]) x.fillRect(0, y, w, 13); }, [1, 2]),
  denim: (c) => tex("denim" + c, 512, 512, (x, w) => { x.fillStyle = hex(c, 1.0, "#5f7fae", 0.35); x.fillRect(0, 0, w, w); let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 26000; i++) { const a = R() * w, b = R() * w; x.strokeStyle = R() < 0.5 ? "rgba(255,255,255,.07)" : "rgba(10,16,34,.085)"; x.beginPath(); x.moveTo(a, b); x.lineTo(a + 4, b - 4); x.stroke(); } const g = x.createLinearGradient(w * 0.3, 0, w * 0.7, 0); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(0.5, "rgba(235,242,255,.24)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, w, w); }, [1, 1]),
  text: (t, c, big) => tex(`t${t}${c}`, 512, 256, (x, w, h) => { x.clearRect(0, 0, w, h); x.fillStyle = c; x.textAlign = "center"; x.textBaseline = "middle"; x.font = `900 ${big}px "Pretendard Variable", Pretendard, "Arial Black", sans-serif`; const L = t.split("\n"); L.forEach((q, i) => x.fillText(q, w / 2, h / 2 + (i - (L.length - 1) / 2) * big * 1.02)); }),
  lantern: (c) => tex("lan" + c, 256, 256, (x, w) => { x.clearRect(0, 0, w, w); x.strokeStyle = x.fillStyle = c; x.lineWidth = 10; x.lineCap = "round"; x.beginPath(); x.arc(128, 40, 20, PI, 0); x.stroke(); x.fillRect(88, 56, 80, 14); x.fillRect(88, 176, 80, 14); x.beginPath(); x.moveTo(92, 70); x.bezierCurveTo(44, 96, 44, 152, 92, 176); x.lineTo(164, 176); x.bezierCurveTo(212, 152, 212, 96, 164, 70); x.closePath(); x.stroke(); for (const k of [-1, 1]) { x.beginPath(); x.moveTo(128 + k * 12, 70); x.quadraticCurveTo(128 + k * 34, 123, 128 + k * 12, 176); x.stroke(); } x.beginPath(); x.moveTo(128, 190); x.lineTo(128, 236); x.stroke(); }),   // 등불지기 표시(우리 그림)
};
/** 바탕색 위에서 또렷한 글자색 */
export const inkOn = (c) => { const q = new THREE.Color(c); return 0.299 * Math.sqrt(q.r) + 0.587 * Math.sqrt(q.g) + 0.114 * Math.sqrt(q.b) > 0.72 ? "#2b3142" : "#fff8e8"; };

// ── 땋은 머리 ───────────────────────────────────────────────────────────────────
/** 세 가닥 땋기: P 는 가운데 줄 [[x, y, z], …](머리 가운데 기준), r 굵기, n 마디 수. 마디마다 왼쪽·오른쪽 도톰한 잎이 엇갈려요 */
export function braid(P, r, n, sg) {
  const cv = new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(...p))), L = [], up = new THREE.Vector3(), o = new THREE.Object3D();
  n = Math.max(3, Math.round(cv.getLength() / (r * 1.62)));
  for (let i = 0; i < n * 2; i++) { const t = (i + 0.7) / (n * 2), c = cv.getPointAt(t), d = cv.getTangentAt(t), s = i % 2 ? 1 : -1, k = r * (1.08 - 0.44 * t) * (i < 1 ? 0.85 : 1), g = new THREE.SphereGeometry(1, sg(14, 8), sg(10, 6)), q = g.attributes.position;
    for (let v = 0; v < q.count; v++) { const y = q.getY(v), w = 1 - 0.34 * y * y; q.setXYZ(v, q.getX(v) * k * 0.74 * w, y * k * 1.5, q.getZ(v) * k * 0.82 * w * (1 + 0.055 * Math.cos(Math.atan2(q.getX(v), q.getZ(v)) * 6))); } g.computeVertexNormals();   // 잎마다 가는 머릿결 골
    o.position.copy(c); o.up.set(0, 0, -1); o.lookAt(up.copy(c).add(d)); o.rotateX(PI / 2); o.updateMatrix(); g.rotateZ(0.68 * s).translate(0.44 * k * s, 0, 0.1 * k).applyMatrix4(o.matrix); L.push(g); }
  const g = mergeGeometries(L); L.forEach((q) => q.dispose()); return g;
}
/** 댕기: 땋은 끝에 물린 비단 띠. 두 가닥이 나란히 늘어지고 끝은 제비부리처럼 뾰족해요 */
export function daenggi(x, y, z, w, len, sg) {
  const L = []; for (const s of [-1, 1]) { const g = new THREE.BoxGeometry(w, len, 0.005, 1, sg(10, 4), 1), q = g.attributes.position; for (let i = 0; i < q.count; i++) { const v = 0.5 - q.getY(i) / len, e = sst(0.82, 1, v); q.setXYZ(i, q.getX(i) * (0.82 + 0.3 * v) * (1 - 0.0 * e), q.getY(i) - len / 2 + (Math.abs(q.getX(i)) > w * 0.2 ? e * w * 0.55 : 0), q.getZ(i) - 0.012 * Math.sin(v * PI)); } g.rotateZ(0.10 * s).translate(x + 0.011 * s, y, z); L.push(g); }
  const k = new THREE.SphereGeometry(1, sg(14, 8), sg(10, 6)).scale(w * 0.72, w * 0.5, w * 0.5).translate(x, y + 0.004, z); L.push(k.toNonIndexed(), ...[]); const M = L.map((g) => { const q = g.index ? g.toNonIndexed() : g; q.computeVertexNormals(); return q; }), g = mergeGeometries(M); return g;
}

// ── 옷주름: 팔꿈치·무릎·허리에 부드럽게 잡힌 천의 주름(빛 방향만 바꿔요 — 세모는 늘지 않아요) ──────────────
/** 모양에 주름 자리를 적어요: f(x, y, z) → 0~1. 적지 않은 모양은 주름이 없어요 */
export function crease(g, f) { const o = g.clone(), q = o.attributes.position, a = new Float32Array(q.count); for (let i = 0; i < q.count; i++) a[i] = f(q.getX(i), q.getY(i), q.getZ(i)); o.setAttribute("fold", new THREE.BufferAttribute(a, 1)); return o; }
export function folds(m, k = 1) {
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey?.() || "";
  m.onBeforeCompile = (sh, r) => { prev?.call(m, sh, r); sh.uniforms.uFoldK = { value: k };
    sh.vertexShader = "attribute float fold; varying vec4 vFoldP;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvFoldP = vec4(position, fold);");
    sh.fragmentShader = `varying vec4 vFoldP; uniform float uFoldK;
float foldH(vec3 p) { float a = atan(p.x, p.z); float q = p.y * 118. + 2.1 * sin(a * 2. + 1.1) + 1.25 * sin(a * 3. - .6) + .5 * sin(a * 7. + 2.); float w = sin(q) + .45 * sin(q * .53 + a * 2. + 1.7); return sign(w) * pow(abs(w) * .7, 1.35) * (.55 + .45 * sin(a * 3. + p.y * 31.)); }
` + sh.fragmentShader.replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
if (vFoldP.w > .01) { float fw_ = fwidth(vFoldP.y) * 118., hK_ = vFoldP.w * uFoldK * .0042 * (1. - smoothstep(.7, 1.9, fw_)), h_ = foldH(vFoldP.xyz) * hK_; vec3 sx_ = dFdx(vViewPosition), sy_ = dFdy(vViewPosition), r1_ = cross(sy_, normal), r2_ = cross(normal, sx_); float d_ = dot(sx_, r1_); vec3 gr_ = sign(d_) * (dFdx(h_) * r1_ + dFdy(h_) * r2_); normal = normalize(abs(d_) * normal + gr_); }`); };
  m.customProgramCacheKey = () => key + "-fold"; return m;
}
export const CREASE = {
  torso: (x, y) => 0.5 * sst(0.56, 0.475, y) + 0.3 * sst(0.07, 0.13, Math.abs(x)) * sst(0.6, 0.68, y) * sst(0.79, 0.73, y), hood: (x, y) => 0.7 * sst(0.6, 0.5, y) + 0.35 * sst(0.07, 0.14, Math.abs(x)) * sst(0.6, 0.68, y),
  upper: (x, y) => 0.95 * sst(-0.045, -0.125, y), fore: (x, y) => 0.95 * sst(-0.055, 0.01, y) + 0.75 * sst(-0.065, -0.1, y), thigh: (x, y) => 0.85 * sst(-0.07, -0.16, y) + 0.35 * sst(-0.03, 0.03, y), shin: (x, y) => 0.85 * sst(-0.06, 0.01, y) + 0.95 * sst(-0.10, -0.17, y),
};

// ── 겉면을 따라가는 띠와 판 ────────────────────────────────────────────────────────────
/** 돌림 모양의 높이별 반지름 */
export function profOf(g, zs = 1) { const q = g.attributes.position, M = new Map(); for (let i = 0; i < q.count; i++) { const y = Math.round(q.getY(i) * 1e4) / 1e4, r = Math.hypot(q.getX(i), q.getZ(i) / zs); if (!(M.get(y) >= r)) M.set(y, r); } const L = [...M].sort((a, b) => a[0] - b[0]); return (y) => { for (let i = 1; i < L.length; i++) if (y <= L[i][0]) { const [y0, r0] = L[i - 1], [y1, r1] = L[i]; return r0 + (r1 - r0) * Math.max(0, Math.min(1, (y - y0) / (y1 - y0 || 1))); } return L[L.length - 1][1]; }; }
const hoop = (prof, y, h, zs, seg, out) => { const P = [[prof(y) - 0.003, y - 0.0006]]; for (let k = 0; k <= 4; k++) P.push([prof(y + h * k / 4) + out * (k % 4 ? 1.25 : 1), y + h * k / 4]); P.push([prof(y + h) - 0.003, y + h + 0.0006]); return lathe(P, seg, zs); };
/** 겉면에 두른 줄무늬: ys 는 줄 아랫단 높이들 */
export const hoops = (g, ys, h, zs, seg, out = 0.0016) => { const p = profOf(g, zs), L = ys.map((y) => hoop(p, y, h, zs, seg, out)), o = mergeGeometries(L); L.forEach((q) => q.dispose()); return o; };
const V3 = (p) => new THREE.Vector3(...p), strip = (g) => { const o = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(o.attributes)) if (k !== "position" && k !== "normal") o.deleteAttribute(k); return o; }, join = (L) => mergeGeometries(L.map(strip));
const ell = (a, b, c, w, h) => new THREE.SphereGeometry(1, w, h).scale(a, b, c);
/** 겉면을 따라 그은 가는 선(솔기·지퍼): pts = [[x, y], …], side 앞 +1 뒤 −1 */
export const seam = (pts, prof, zs, side, r, sg, out = 0.001) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(x, y, side * zs * Math.sqrt(Math.max(1e-5, (prof(y) + out) ** 2 - x * x))))), sg(28, 8), r, sg(6, 4));

export const PROF = {
  pelvis: (y) => lerp([[0.384, 0.05], [0.397, 0.1], [0.411, 0.124], [0.43, 0.134], [0.448, 0.132], [0.47, 0.125]], y),
  jacket: (y) => lerp([[0.365, 0.166], [0.41, 0.166], [0.5, 0.154], [0.57, 0.149], [0.66, 0.155], [0.72, 0.158], [0.772, 0.15], [0.81, 0.122], [0.83, 0.072]], y),
  vest: (y) => lerp([[0.47, 0.151], [0.6, 0.153], [0.7, 0.157], [0.75, 0.153], [0.804, 0.1255], [0.8285, 0.078]], y),
};
function lerp(P, y) { if (y <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (y <= P[i][0]) return mixv(P[i - 1][1], P[i][1], (y - P[i - 1][0]) / (P[i][0] - P[i - 1][0])); return P[P.length - 1][1]; }

Object.assign(CUT, {
  // 양복 앞: V 로 보이는 셔츠와 그 둘레를 따라 접힌 깃
  shirtV: (sg) => plate(0.112, 0.125, 0.742, PROF.jacket, 0.8, 1, 0.0018, 0, sg(10, 4), sg(10, 4), (u, v, w, h) => [u * w * (v + 0.5), v * h]),
  lapel: (sg) => join([1, -1].map((s) => { const g = plate(0.05, 0.14, 0.738, PROF.jacket, 0.8, 1, 0.0058, 0, sg(6, 3), sg(14, 6), (u, v, w, h) => { const t = v + 0.5, wd = 0.007 + 0.03 * sst(0, 0.62, t) * (t > 0.66 ? 1 - 0.5 * sst(0.66, 0.7, t) + 0.25 * sst(0.72, 1, t) : 1); return [s * (t * 0.054 + (u + 0.5) * wd), v * h]; }); if (s < 0) { const I = g.index.array; for (let i = 0; i < I.length; i += 3) { const q = I[i]; I[i] = I[i + 1]; I[i + 1] = q; } g.computeVertexNormals(); } return g; })),
  // 멜빵바지: 앞 가슴받이, 등에서 엇갈린 어깨끈, 허리 (윗옷 겉면 prof 를 따라가요)
  bib: (sg, prof, zs) => plate(0.15, 0.135, 0.625, prof, zs, 1, 0.005, 0, sg(16, 6), sg(10, 4), (u, v, w, h) => [u * w * (1 - 0.14 * (v + 0.5)), v * h]),
  bibWaist: (sg, prof, zs) => { const P = [[0.001, 0.449], [prof(0.465) - 0.004, 0.449], [prof(0.465) + 0.005, 0.4525]]; for (let k = 0; k <= 5; k++) { const y = 0.465 + 0.02 * k; P.push([prof(y) + 0.005, y]); } P.push([prof(0.567) - 0.004, 0.567]); return lathe(P, sg(44), zs); },
  bibStraps: (sg, prof, zs) => join([1, -1].map((s) => { const z = (x, y, o) => zs * Math.sqrt(Math.max(1e-5, (prof(y) + o) ** 2 - x * x)), c = new THREE.CatmullRomCurve3([[0.054 * s, 0.68, z(0.054, 0.68, 0.006)], [0.06 * s, 0.75, z(0.06, 0.75, 0.007)], [0.064 * s, 0.806, z(0.064, 0.8, 0.008)], [0.066 * s, 0.838, 0.006], [0.058 * s, 0.805, -z(0.058, 0.8, 0.008)], [0.03 * s, 0.74, -z(0.03, 0.74, 0.007)], [-0.012 * s, 0.65, -z(0.012, 0.65, 0.007 + 0.002 * s)], [-0.05 * s, 0.56, -z(0.05, 0.56, 0.006)]].map(V3)), g = new THREE.TubeGeometry(c, sg(44, 14), 0.0135, sg(8, 5)); const q = g.attributes.position, n = sg(44, 14), m = sg(8, 5) + 1, N = new THREE.Vector3(), p = new THREE.Vector3(); for (let i = 0; i <= n; i++) { const o = c.getPointAt(i / n); N.set(o.x * 0.75, (o.y - 0.7) * (o.y > 0.79 ? 3.2 : 0), o.z).normalize(); for (let j = 0; j < m; j++) { p.fromBufferAttribute(q, i * m + j).sub(o); p.addScaledVector(N, -p.dot(N) * 0.72).add(o); q.setXYZ(i * m + j, p.x, p.y, p.z); } } g.computeVertexNormals(); return g; })),
  bibButtons: (sg, prof, zs) => join([[0.054, 0.672, 1], [-0.054, 0.672, 1], [0.05, 0.566, -1], [-0.05, 0.566, -1]].map(([x, y, s]) => ell(0.0095, 0.0095, 0.005, sg(12, 6), sg(8, 5)).translate(x, y, s * (zs * Math.sqrt((prof(y) + 0.006) ** 2 - x * x) + 0.007)))),
  // 등에 단 갈매기 날개: 어깨뼈에서 펼친 깃털 세 줄. 흰 깃과 잿빛 끝
  wing: (sg, tip) => { const L = []; const put = (len, w, a, x, y, z, gray) => { if (gray !== tip) return; const g = ell(w, len / 2, 0.0085, sg(12, 6), sg(12, 6)), q = g.attributes.position; for (let i = 0; i < q.count; i++) { const t = q.getY(i) / (len / 2); q.setX(i, q.getX(i) * (0.78 + 0.28 * t)); } g.computeVertexNormals(); g.translate(0, len / 2, 0).rotateZ(a).translate(x, y, z); L.push(g); };
    for (let k = 0; k < 7; k++) { const t = k / 6; put(0.235 - 0.085 * t * t, 0.026, -0.62 - 1.55 * t, 0.018 + 0.012 * t, 0.03 - 0.02 * t, -0.006 - 0.002 * k, k < 3); } for (let k = 0; k < 6; k++) { const t = k / 5; put(0.15 - 0.05 * t, 0.0255, -0.66 - 1.5 * t, 0.014, 0.022 - 0.012 * t, -0.017, false); } for (let k = 0; k < 4; k++) { const t = k / 3; put(0.088, 0.025, -0.72 - 1.35 * t, 0.01, 0.014, -0.026, false); } if (!tip) L.push(ell(0.027, 0.03, 0.016, sg(12, 6), sg(10, 5)).translate(0.012, 0.008, -0.022)); return join(L); },
  // 조개 가방: 부채꼴 골이 진 껍데기. 위쪽 경첩에서 아래로 펼쳐져요
  shell: (sg) => { const n = sg(72, 30), m = sg(12, 6), P = [], I = []; const at = (i, j, f) => { const a = mixv(-1.28, 1.28, i / n), r = j / m, rib = Math.abs(Math.cos(a * 4.9)), R = 0.2 * Math.cos(a) * (1 + 0.035 * rib * r), h = 0.078 * Math.pow(Math.sin(PI * (0.12 + 0.88 * (1 - 0.94 * r))), 0.8) * Math.pow(Math.cos(a), 0.55) * (0.88 + 0.16 * rib); return [Math.sin(a) * r * R * 0.98, 0.095 - Math.cos(a) * r * R, f > 0 ? -h * (r < 1 ? 1 : 0.1) : 0.012]; };
    for (const f of [1, -1]) { const b = P.length / 3; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) P.push(...at(i, j, f)); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const A = b + i * (m + 1) + j, B = A + m + 1; I.push(...(f > 0 ? [A, B, A + 1, B, B + 1, A + 1] : [A, A + 1, B, B, A + 1, B + 1])); } } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; },
  shellRim: (sg) => { const L = []; for (let k = 0; k <= 36; k++) { const a = mixv(-1.3, 1.3, k / 36), R = 0.199 * Math.cos(a) * (1 + 0.035 * Math.abs(Math.cos(a * 4.9))); L.push(new THREE.Vector3(Math.sin(a) * R, 0.095 - Math.cos(a) * R, 0.004)); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L), sg(90, 36), 0.0075, sg(8, 5)); },
  shellTop: (sg) => join([new THREE.CapsuleGeometry(0.0165, 0.075, sg(6, 3), sg(14, 7)).rotateZ(PI / 2).translate(0, 0.098, -0.004), new THREE.TorusGeometry(0.02, 0.0048, sg(7, 4), sg(18, 9), PI).translate(0, 0.112, -0.004)]),
});

/** 묶은 머리 다발: 뿌리(0,0,0)에서 −y 로 늘어지는 여러 가닥. w 굵기, len 길이, out 바깥으로 둥글게 나간 정도(+z 쪽) */
export function tail(w, len, out, sg, n = 7) {
  const L = []; for (let k = 0; k < n; k++) { const a = k ? (k / (n - 1)) * 2 * PI : 0, c = k ? 1 : 0, sx = Math.sin(a) * c, sz = Math.cos(a) * c, l = len * (k ? 0.86 + 0.12 * Math.sin(k * 2.7) : 1), m = sg(12, 5), h = sg(20, 8), P = [], I = [];
    for (let i = 0; i <= h; i++) { const t = i / h, f = Math.sin(PI * Math.min(1, 0.16 + 0.60 * t)) * (1 - Math.pow(Math.max(0, (t - 0.55) / 0.45), 1.8) * 0.94), sp = 0.52 * w * Math.sin(PI * Math.min(1, 0.1 + 0.68 * t)) * (1 - 0.55 * sst(0.6, 1, t)), cx = sx * sp + 0.05 * w * Math.sin(t * 7 + k), cz = sz * sp * 0.8 + out * Math.sin(PI * Math.min(1, t * 0.86 + 0.06)) , cy = 0.02 - l * t;
      for (let j = 0; j < m; j++) { const b = (j / m) * 2 * PI, r = w * (k ? 0.56 : 0.78) * f * (1 + 0.06 * Math.cos(b * 5)); P.push(cx + Math.cos(b) * r, cy, cz + Math.sin(b) * r * 0.86); } }
    for (let i = 0; i < h; i++) for (let j = 0; j < m; j++) { const A = i * m + j, B = i * m + (j + 1) % m; I.push(A, B, A + m, B, B + m, A + m); } const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); L.push(g); }
  const g = mergeGeometries(L); L.forEach((q) => q.dispose()); return g;
}

/** 팔 바깥쪽을 따라 내려오는 줄 (체육복): g 는 그 마디의 모양 */
export const armLine = (g, y0, y1, side, sg) => { const p = profOf(g), L = []; for (let k = 0; k <= 8; k++) { const y = mixv(y0, y1, k / 8); L.push(new THREE.Vector3((p(y) - 0.0012) * side, y, 0)); } const c = new THREE.CatmullRomCurve3(L), o = new THREE.TubeGeometry(c, sg(18, 6), 0.0062, sg(8, 5)), q = o.attributes.position; for (let i = 0; i < q.count; i++) { const e = p(q.getY(i)) * side; q.setX(i, e + (q.getX(i) - e) * 0.42); } o.computeVertexNormals(); return o; };
/** 두꺼운 옷 위의 긴 머리: 등 쪽 머리끝을 바깥으로 밀어요 */
export const puffOut = (g, d, keep = false) => { const q = g.attributes.position; for (let i = 0; i < q.count; i++) { const k = sst(-0.07, -0.24, q.getY(i)), x = q.getX(i), z = q.getZ(i), r = Math.hypot(x, z) || 1, b = sst(0.35, -0.35, z / r); q.setXYZ(i, x + (x / r) * d * 0.45 * k, q.getY(i), z - d * k * b); } if (!keep) g.computeVertexNormals(); return g; };

/** 곧은 땋은 머리(길이 1, 굵기 1, −y 로)를 길 P 에 맞춰 휘어요. 끝으로 갈수록 가늘어져요 */
export function bend(g0, P, r) {
  const g = g0.clone(), q = g.attributes.position, n = g.attributes.normal, cv = new THREE.CatmullRomCurve3(P.map(V3)), K = 60, C = [], T = [], X = [], Z = [], v = new THREE.Vector3();
  for (let i = 0; i <= K; i++) { C.push(cv.getPointAt(i / K)); const t = cv.getTangentAt(i / K); T.push(t); const x = new THREE.Vector3(0, 0, -1).cross(t).negate(); if (x.lengthSq() < 0.05) x.set(1, 0, 0); x.normalize(); X.push(x); Z.push(new THREE.Vector3().crossVectors(t, x).normalize()); }
  for (let i = 0; i < q.count; i++) { const t = Math.max(0, Math.min(1, -q.getY(i))), f = t * K, j = Math.min(K - 1, Math.floor(f)), a = f - j, k = r * (1.06 - 0.4 * t), mixV = (A, o) => o.copy(A[j]).lerp(A[j + 1], a), c = mixV(C, new THREE.Vector3()), x = mixV(X, new THREE.Vector3()), z = mixV(Z, new THREE.Vector3()), d = mixV(T, new THREE.Vector3()), ex = -q.getY(i) - t;
    v.copy(c).addScaledVector(x, q.getX(i) * k).addScaledVector(z, q.getZ(i) * k).addScaledVector(d, ex * 0.3); q.setXYZ(i, v.x, v.y, v.z); v.set(0, 0, 0).addScaledVector(x, n.getX(i)).addScaledVector(z, n.getZ(i)).addScaledVector(d, -n.getY(i)).normalize(); n.setXYZ(i, v.x, v.y, v.z); }
  return g;
}
