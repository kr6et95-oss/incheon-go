// INCHEON GO! — 살아 움직이는 미추 (2027-01-01)
// ---------------------------------------------------------------------------
// 우리 마스코트 그림(assets/michu/*.png)을 그대로 입체로 옮겼어요. 얼굴과 불꽃은 그림 파일이 아니라 셰이더가 그때그때 그려서,
// 눈을 깜빡이고 말할 때 입이 움직이고, 아주 가까이서 봐도 또렷해요. 뚜껑을 들어 인사하고, 손잡이 고리는 뛸 때마다 늦게 흔들려요.
//
//   const m = makeMichu();  scene.add(m.root);           // 키 0.60 m(고리까지), 발밑이 0, 앞은 +z
//   m.mood("happy"|"normal"|"surprised"|"worried"|"smile"), m.talk(true), m.look(x, y), m.blink(), m.wave(초), m.tip()
//   await m.hop([x, y, z], { h, t });                     // 통 뛰어 옮겨 가기
//   m.tick(dt, t)                                         // 장면마다 한 번
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const PX = 0.00092, V2 = (r, y) => new THREE.Vector2(r * PX, y * PX), clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), sst = (t) => t * t * (3 - 2 * t);
const lathe = (pts, n = 56) => new THREE.LatheGeometry(pts.map(([r, y]) => V2(r, y)), n);
const round = (P, k = 5) => {   // 꺾인 옆모습의 모서리를 둥글게: [반지름, 높이, 둥글림]
  const O = []; for (let i = 0; i < P.length; i++) { const [x, y, r = 0] = P[i]; if (!r || !i || i === P.length - 1) { O.push([x, y]); continue; } const a = P[i - 1], b = P[i + 1], da = Math.hypot(a[0] - x, a[1] - y), db = Math.hypot(b[0] - x, b[1] - y), ra = Math.min(r, da * 0.5), rb = Math.min(r, db * 0.5), A = [x + ((a[0] - x) * ra) / da, y + ((a[1] - y) * ra) / da], B = [x + ((b[0] - x) * rb) / db, y + ((b[1] - y) * rb) / db];
    for (let j = 0; j <= k; j++) { const t = j / k, u = 1 - t; O.push([u * u * A[0] + 2 * u * t * x + t * t * B[0], u * u * A[1] + 2 * u * t * y + t * t * B[1]]); } } return O; };

const FACE = `
varying vec3 vMp; uniform vec4 uEye, uMou, uBro, uGz; uniform vec3 uCr, uLi, uInk, uCo, uFo, uFi; uniform float uTf, uGlow, uBl, uSw;
float fl_(vec2 p, float w, float h, float t) { float k = clamp(p.y / h, 0., 1.); p.x += (sin(k * 4.6 - t * 7.) * .16 + sin(k * 8. - t * 11.3) * .07) * w * k * k; float q = w * (sqrt(clamp(k * 3.2, 0., 1.)) * (1. - k * k) + .02) * (1. - .34 * k); return max(abs(p.x) - q, max(-p.y, p.y - h)); }
vec2 arc_(vec2 p, vec2 c, float r) { vec2 q = p - c; float d = abs(length(q) - r); vec2 e = vec2(abs(q.x) - r, q.y); return vec2(q.y > 0. ? d : length(e), 0.); }
`;
const FACE_MAIN = `
  float an_ = atan(vMp.x, vMp.z), fw_ = 1. - smoothstep(1.25, 1.5, abs(an_)); vec2 P_ = vec2(an_ * 205., (vMp.y - .2162) / ${PX}); float aa_ = max(fwidth(P_.y), .6), ink_ = 0., cor_ = 0.;
  vec3 vd_ = normalize(vMv); float gr_ = smoothstep(-175., 40., P_.y + 14. * sin(an_ * 2.));
  vec3 gls_ = mix(uLi, uCr, gr_); gls_ = mix(gls_, uCr * vec3(1.0, .86, .66), smoothstep(60., 170., P_.y) * .8);
  { vec2 c = vec2(uGz.x, 42. + uGz.y), p = vec2(abs(P_.x - uGz.x) - 76., P_.y - c.y); float s = sign(P_.x - uGz.x), o = uEye.x * (s > 0. ? uEye.z : uEye.w), ry = max(4.5, 35. * o), rx = mix(31., 27., smoothstep(.1, .5, o)), d = (length(p / vec2(rx, ry)) - 1.) * min(rx, ry);
    float e = 1. - smoothstep(-aa_, aa_, d), a = 1. - smoothstep(-aa_, aa_, arc_(p, vec2(0., -16.), 30.).x - 5.6); ink_ = max(ink_, mix(e, a, step(.5, uEye.y)) * fw_);
    vec2 hp = (vec2(P_.x - uGz.x - s * 76., p.y) - vec2(5. + uGz.x * .35, 14. * o)) / vec2(9.5, 11.); float hi = (1. - smoothstep(.75, 1.1, length(hp))) * step(uEye.y, .5) * smoothstep(.45, .8, o); ink_ *= 1. - hi; gls_ = mix(gls_, vec3(1.6), hi * e);
    vec2 bp = p - vec2(0., 52. + uBro.y); bp.y -= bp.x * uBro.x - bp.x * bp.x * .006; float b = length(vec2(max(abs(bp.x) - 20., 0.), bp.y)) - 4.6; ink_ = max(ink_, (1. - smoothstep(-aa_, aa_, b)) * uBro.z * fw_);
    vec2 cp = vec2(p.x - 66., p.y + 38.); float c1 = 1e3; for (int i = 0; i < 2; i++) { vec2 k = cp - vec2(-13. + 26. * float(i), 0.); k.x -= k.y * .55 * s; c1 = min(c1, length(vec2(k.x, max(abs(k.y) - 6., 0.))) - 3.6); } cor_ = max(cor_, (1. - smoothstep(-aa_, aa_, c1)) * uBl * fw_ * .85);
    gls_ = mix(gls_, gls_ * vec3(1.06, .78, .62), uBl * .38 * exp(-dot(cp, cp) / 900.)); }
  { vec2 p = P_ - vec2(uGz.x * 1.1, 6. + uGz.y * .8 + uGz.z); float w = uMou.x, x = clamp(p.x / w, -1., 1.), q = sqrt(max(0., 1. - x * x)), yT = uMou.y * (x * x - 1.) + uMou.w * uMou.z * .5 * q, yB = uMou.y * (x * x - 1.) - uMou.z * mix(1., .5, uMou.w) * q, sl = 2. * uMou.y * x / w, n = 1. / sqrt(1. + sl * sl);
    float d = max(p.y - yT, yB - p.y) * n, ex = max(abs(p.x) - w, 0.); d = d > 0. || ex > 0. ? length(vec2(ex, max(d, 0.))) : d; float line = 1. - smoothstep(-aa_, aa_, (uMou.z > 7. ? abs(d) : d) - 5.2), ins = (1. - smoothstep(-aa_, aa_, d)) * step(7., uMou.z); cor_ = max(cor_, ins * fw_); ink_ = max(ink_, line * fw_); }
  float in_ = max(0., dot(normalize(vMn), vd_)), rim_ = pow(1. - in_, 2.4); vec2 fp_ = P_ + vec2(-vd_.x * 46. * (1. - .3 * in_), vd_.y * 30.) - vec2(0., -158.); float fo_ = fl_(fp_, 60., 126. + 7. * sin(uTf * 9.), uTf), fi_ = fl_(fp_ - vec2(0., 5.), 33., 72. + 5. * sin(uTf * 12.), uTf + .4), ff_ = 1. - smoothstep(-2., 5., fo_), fi2 = 1. - smoothstep(-2., 6., fi_);
  ff_ *= fw_; fi2 *= fw_; float halo_ = exp(-dot(fp_ - vec2(0., 44.), fp_ - vec2(0., 44.)) / 9000.);
  vec3 em_ = gls_ * (.56 + .34 * halo_ + .10 * rim_) + uFo * halo_ * .16; em_ = mix(em_, uFo * 1.15, ff_ * .86); em_ = mix(em_, uFi * 1.55, fi2 * .92);
  { vec2 h = P_ - vec2(-104., 118.); h = vec2(h.x * .78 + h.y * .62, h.y * .78 - h.x * .62); float a = 1. - smoothstep(.72, 1.05, length(h / vec2(44., 17.))); a = max(a, 1. - smoothstep(.7, 1.1, length((P_ - vec2(-148., 74.)) / vec2(9., 11.)))); vec2 r = P_ - vec2(128., 108.); r = vec2(r.x * .80 - r.y * .60, r.y * .80 + r.x * .60); r.y += r.x * r.x * .004; a = max(a, (1. - smoothstep(.6, 1.05, length(r / vec2(7., 42.)))) * .8); em_ = mix(em_, vec3(1.25, 1.2, 1.05), a * .72); }
  em_ = mix(em_, uCo * .72, cor_); em_ *= 1. - ink_;
  { vec2 p = P_ - vec2(142., 34. - 26. * fract(uTf * .45)); p.y -= 6.; float r = 15. * (1. - .55 * smoothstep(-6., 26., p.y)), d = max(abs(p.x) - r * sqrt(clamp(1. - p.y / 30., 0., 1.)), max(-p.y - 15., p.y - 30.)); d = p.y < 0. ? length(p) - 15. : d; float a = (1. - smoothstep(-aa_, aa_, d)) * uSw * (1. - smoothstep(.75, 1., fract(uTf * .45))); em_ = mix(em_, vec3(.25, .72, .95), a); }
  diffuseColor.rgb = mix(gls_ * .26, uInk, ink_); diffuseColor.rgb = mix(diffuseColor.rgb, uCo * .3, cor_ * (1. - ink_)); totalEmissiveRadiance += em_ * uGlow;
`;
const MOOD = {   // 눈 뜸 · 웃는 눈 · 입 [너비, 휨, 벌림, 둥긂] · 눈썹 [기울기, 높이, 보임] · 볼 · 땀 · 팔 [오른쪽, 왼쪽] · 숙임
  normal: { e: 1, h: 0, m: [30, 19, 0, 0], b: [0, 0, 0], c: 0, s: 0, a: [0.5, 0.5], p: 0 },
  smile: { e: 1, h: 0, m: [36, 24, 0, 0], b: [0, 0, 0], c: 0.8, s: 0, a: [0.7, 0.7], p: 0 },
  happy: { e: 1, h: 1, m: [35, 3, 58, 0], b: [0, 0, 0], c: 1, s: 0, a: [2.1, 2.1], p: -0.05 },
  glad: { e: 1, h: 0, m: [34, 4, 46, 0], b: [0, 0, 0], c: 1, s: 0, a: [1.5, 1.5], p: -0.03 },
  surprised: { e: 1.12, h: 0, m: [17, 0, 52, 1], b: [0, 12, 1], c: 0, s: 0, a: [1.3, 1.3], p: -0.10 },
  worried: { e: 0.94, h: 0, m: [25, -17, 0, 0], b: [-0.42, 0, 1], c: 0, s: 1, a: [0.15, 0.15], p: 0.09 },
  sad: { e: 0.72, h: 0, m: [22, -14, 0, 0], b: [-0.46, -4, 1], c: 0, s: 0, a: [0.1, 0.1], p: 0.14 },
};

export function makeMichu({ green = 0x38552f, env = null } = {}) {
  const root = new THREE.Group(), sq = new THREE.Group(), lean = new THREE.Group(); root.add(sq); sq.add(lean); root.name = "michu-live";
  const C = (h) => new THREE.Color(h), U = { uEye: { value: new THREE.Vector4(1, 0, 1, 1) }, uMou: { value: new THREE.Vector4(30, 19, 0, 0) }, uBro: { value: new THREE.Vector4(0, 0, 0, 0) }, uGz: { value: new THREE.Vector4(0, 0, 0, 0) }, uCr: { value: C(0xffe29a) }, uLi: { value: C(0x9ede1c) }, uInk: { value: C(0x17170c) }, uCo: { value: C(0xf4826c) }, uFo: { value: C(0xff9420) }, uFi: { value: C(0xffe945) }, uTf: { value: 0 }, uGlow: { value: 1 }, uBl: { value: 0 }, uSw: { value: 0 } };
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.5, clearcoat: 0.55, clearcoatRoughness: 0.06, envMap: env, envMapIntensity: env ? 0.7 : 1 });
  glassM.onBeforeCompile = (s) => { Object.assign(s.uniforms, U); s.vertexShader = "varying vec3 vMp, vMn, vMv;\n" + s.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvMp = position; vMn = normal; vMv = (inverse(modelMatrix) * vec4(cameraPosition, 1.)).xyz - position;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vMn, vMv;" + FACE).replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n" + FACE_MAIN).replace("#include <lights_physical_fragment>", "#include <lights_physical_fragment>\nmaterial.clearcoat *= 1. - .92 * ink_; material.specularColor *= 1. - .8 * ink_;"); };
  const gM = new THREE.MeshPhysicalMaterial({ color: green, emissive: green, emissiveIntensity: 0.34, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.22, envMap: env, envMapIntensity: env ? 0.6 : 1 }), ballM = new THREE.MeshPhysicalMaterial({ color: 0xa9d63a, emissive: 0x86b92a, emissiveIntensity: 0.34, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.15, envMap: env });
  // 몸: 둥근 유리. 그림의 옆모습(가장 넓은 곳이 가운데보다 조금 아래)
  const BP = []; for (let i = 0; i <= 44; i++) { const k = i / 44, y = 62 + k * 344, a = (y - 222) / (y < 222 ? 198 : 222); BP.push([205 * Math.sqrt(Math.max(0, 1 - a * a)) * (y > 222 ? 1 - 0.05 * sst(clamp((y - 222) / 190)) : 1), y]); }
  const body = new THREE.Mesh(lathe(BP, 72), glassM), base = new THREE.Mesh(lathe(round([[0, 0], [136, 0, 10], [141, 22, 16], [120, 66, 9], [60, 70]])), gM); lean.add(body, base);
  // 뚜껑: 챙 · 둥근 지붕 · 꼭지. 앞 가장자리를 축으로 살짝 들려요
  const cap = new THREE.Group(); cap.position.y = 396 * PX; lean.add(cap); cap.add(new THREE.Mesh(lathe(round([[0, 2], [150, 0, 12], [163, 20, 20], [139, 52, 10], [128, 56, 6], [121, 96, 34], [52, 112, 8], [47, 138, 16], [0, 146]], 7)), gM));
  const ring = new THREE.Group(); ring.position.y = 134 * PX; cap.add(ring); const hoop = new THREE.Mesh(new THREE.TorusGeometry(70 * PX, 15.5 * PX, 14, 44), gM); hoop.position.y = 66 * PX; ring.add(hoop);
  // 팔: 어깨 · 짧은 팔 · 동그란 손
  const arms = [1, -1].map((s) => { const sh = new THREE.Group(); sh.position.set(s * 176 * PX, 150 * PX, 34 * PX); lean.add(sh); const g = new THREE.CapsuleGeometry(20 * PX, 46 * PX, 6, 14); g.translate(0, 34 * PX, 0); const up = new THREE.Mesh(g, gM), hand = new THREE.Mesh(new THREE.SphereGeometry(38 * PX, 24, 16), ballM); hand.position.y = 84 * PX; sh.add(up, hand); return { s, sh, hand, a: 0.5, v: 0 }; });
  root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });

  const S = { mood: MOOD.normal, cur: { e: 1, h: 0, m: [30, 19, 0, 0], b: [0, 0, 0], c: 0, s: 0, p: 0 }, talk: false, mouth: 0, blink: 0, next: 1.5, gz: [0, 0], gt: [0, 0], wink: 0, wave: 0, tip: 0, tipT: 0, sx: 1, sv: 0, rg: [0, 0], rv: [0, 0], lp: new THREE.Vector3(), lv: new THREE.Vector3(), yaw: 0, yawTo: 0, roll: 0, rollTo: 0, jobs: [], glow: 1, glowTo: 1, arms: null, idle: 1, t: 0 };
  const api = {
    root, U, parts: { body, cap, ring, arms, base, lean }, head: 0.27, height: 0.60,
    mood(k) { S.mood = MOOD[k] || MOOD.normal; if ((S.mood.h > 0.5) !== (S.cur.h > 0.5)) S.blink = Math.max(S.blink, 0.01); return api; },
    talk(on) { S.talk = on; return api; }, look(x = 0, y = 0) { S.gt = [clamp(x, -1, 1) * 17, clamp(y, -1, 1) * 12]; return api; }, blink() { S.blink = 0.01; return api; },
    wave(sec = 1.6) { S.wave = sec; return api; }, tip(sec = 1.1) { S.tip = S.tipT = sec; return api; }, arms(r, l) { S.arms = r === undefined ? null : [r, l]; return api; }, turn(a) { S.yawTo = a; return api; }, tilt(a) { S.rollTo = a; return api; }, glow(v) { S.glowTo = v; return api; }, bump(v = 3) { S.sv -= v; return api; },
    place(x, y, z, yaw = 0) { root.position.set(x, y, z); S.yaw = S.yawTo = yaw; S.lp.copy(root.position); S.lv.set(0, 0, 0); return api; },
    /** 통 뛰기: 웅크렸다가(anti) 뛰어올라 내려앉아요. onLand: 발이 닿는 순간 */
    hop(to, { h = 0.16, t = 0.42, anti = 0.12, onLand } = {}) { return new Promise((res) => S.jobs.push({ to: to && new THREE.Vector3(...to), h, t, anti, k: -anti, onLand, res })); }, busy: () => S.jobs.length > 0, clear() { for (const j of S.jobs) j.res(); S.jobs.length = 0; },
    tick(dt, t) {
      dt = Math.min(dt, 0.05); S.t += dt; U.uTf.value = S.t; const M = S.mood, c = S.cur, k = (r) => 1 - Math.exp(-dt * r);
      c.e += (M.e - c.e) * k(14); c.h = S.blink > 0 && S.blink < 0.07 ? c.h : M.h; for (let i = 0; i < 4; i++) c.m[i] += (M.m[i] - c.m[i]) * k(16); for (let i = 0; i < 3; i++) c.b[i] += (M.b[i] - c.b[i]) * k(12); c.c += (M.c - c.c) * k(7); c.s += (M.s - c.s) * k(6); c.p += (M.p - c.p) * k(7);
      // 눈 깜빡임
      S.next -= dt; if (S.next < 0) { S.blink = 0.01; S.next = 1.8 + Math.random() * 3.2; if (Math.random() < 0.22) S.next = 0.28; } let bl = 1; if (S.blink > 0) { S.blink += dt; const q = S.blink / 0.15; bl = q < 1 ? Math.abs(Math.cos(q * Math.PI)) : 1; if (q >= 1) S.blink = 0; }
      S.gz[0] += (S.gt[0] - S.gz[0]) * k(13); S.gz[1] += (S.gt[1] - S.gz[1]) * k(13);
      // 말하기: 소리마디처럼 입이 벌어졌다 오므라져요
      const syl = S.talk ? Math.max(0, Math.sin(S.t * 15.5) * 0.62 + Math.sin(S.t * 9.7 + 1) * 0.46 + 0.12) : 0; S.mouth += (syl - S.mouth) * k(26);
      const op = S.mouth > 0.03 ? Math.max(c.m[2] * 0.45, S.mouth * 46) : c.m[2]; U.uEye.value.set(c.e * bl, c.h, 1, 1); U.uMou.value.set(c.m[0] * (S.mouth > 0.03 ? 0.90 : 1), c.m[1] * (1 - 0.72 * clamp(op / 30)), op, c.m[3]); U.uBro.value.set(c.b[0], c.b[1], c.b[2], 0); U.uGz.value.set(S.gz[0], S.gz[1], 0, 0); U.uBl.value = c.c; U.uSw.value = c.s;
      S.glow += (S.glowTo - S.glow) * k(4); U.uGlow.value = S.glow * (1 + 0.035 * Math.sin(S.t * 11) + 0.03 * Math.sin(S.t * 7.3));
      // 뛰기
      const J = S.jobs[0]; let air = 0; if (J) { if (!J.from) { J.from = root.position.clone(); J.to ||= J.from.clone(); } J.k += dt; if (J.k < 0) { S.sv += (-(1 - 0.74) * 130 - (S.sx - 1) * 60) * dt * 1.2; } else { const u = Math.min(1, J.k / J.t); air = 4 * u * (1 - u); root.position.lerpVectors(J.from, J.to, u); root.position.y += J.h * air; if (!J.up) { J.up = 1; S.sv = 2.6; } if (u >= 1) { S.sv = -3.3; S.jobs.shift(); J.onLand?.(); J.res(); } } }
      // 찌그러졌다 늘어나는 용수철 · 늦게 따라오는 고리
      S.sv += ((1 - S.sx) * 210 - S.sv * 13) * dt; S.sx = clamp(S.sx + S.sv * dt, 0.68, 1.34); const br = 1 + 0.012 * Math.sin(S.t * 2.4) * S.idle, sy = S.sx * br, sxz = 1 / Math.sqrt(sy); sq.scale.set(sxz, sy, sxz);
      const v = root.position.clone().sub(S.lp).divideScalar(Math.max(dt, 1e-3)); S.lp.copy(root.position); const ac = v.clone().sub(S.lv).multiplyScalar(0.5); S.lv.copy(v); S.yaw += Math.atan2(Math.sin(S.yawTo - S.yaw), Math.cos(S.yawTo - S.yaw)) * k(7); root.rotation.y = S.yaw; const cs = Math.cos(S.yaw), sn = Math.sin(S.yaw), az = ac.x * sn + ac.z * cs;
      S.rv[0] += (-S.rg[0] * 120 - S.rv[0] * 5.5 - clamp(az, -4, 4) * 9 + S.sv * 2.2) * dt; S.rg[0] = clamp(S.rg[0] + S.rv[0] * dt, -1.1, 1.1); ring.rotation.x = -0.16 + S.rg[0];
      // 몸 기울기 · 고개 갸웃
      S.roll += (S.rollTo - S.roll) * k(8); lean.rotation.set(c.p + clamp((v.x * sn + v.z * cs) * 0.10, -0.22, 0.22) + (S.talk ? Math.sin(S.t * 7.7) * 0.022 : 0), 0, S.roll + Math.sin(S.t * 1.6) * 0.016 * S.idle + (S.talk ? Math.sin(S.t * 5.1) * 0.028 : 0));
      // 팔: 기분에 맞는 높이 + 흔들기 + 뛸 때 위로
      S.wave = Math.max(0, S.wave - dt); S.tipT = Math.max(0, S.tipT - dt); const A = S.arms || M.a, tp = S.tip ? sst(clamp(Math.min((S.tip - S.tipT) / 0.28, S.tipT / 0.3))) : 0; arms.forEach((m, i) => { let a = A[i] + (S.talk ? Math.sin(S.t * 8.3 + i * 2) * 0.20 : Math.sin(S.t * 2.4 + i) * 0.05) + air * 0.9; if (!i && S.wave > 0) a = 2.25 + Math.sin(S.t * 17) * 0.42; if (!i && tp > 0) a = a + (2.62 - a) * tp; m.v += ((a - m.a) * 190 - m.v * 17) * dt; m.a += m.v * dt; m.sh.rotation.set(0.25 - 0.3 * clamp(m.a - 1, 0, 1), 0, -m.s * (Math.PI - 0.55 - m.a)); });
      cap.rotation.set(-0.30 * tp, 0, 0.10 * tp); cap.position.y = (396 + 34 * tp + clamp((S.sx - 1) * 60, 0, 12)) * PX;
    },
    dispose() { root.traverse((o) => { if (o.isMesh) o.geometry.dispose(); }); for (const m of [glassM, gM, ballM]) m.dispose(); root.removeFromParent(); },
  };
  void mergeGeometries; return api;
}
