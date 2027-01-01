// INCHEON GO! — 첫 인트로의 필름(2027-01-01): 전철 안 장면을 영화처럼 그려요.
// ---------------------------------------------------------------------------
// 장면을 한 번 그린 뒤 깊이를 함께 읽어서
//   ① 창으로 드는 햇살 기둥과 먼지, 미추 등불의 번짐, 창밖의 안개, 색이 사라지고 돌아오는 물결(등불에서 잰 거리로)
//   ② 밝은 곳의 번짐(bloom)  ③ 초점 밖의 흐림(depth of field)  ④ 빛깔 다듬기·가장자리 어둠
// 을 얹어요. 느린 기기에서는 ③과 ①의 햇살 기둥부터 스스로 꺼요. 화면마다 값은 P 하나로 정해요.
import * as THREE from "three";

const VS = "varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }";
const DEPTH = `uniform sampler2D tD; uniform mat4 uInv; uniform vec3 uCam; uniform vec3 uBox; uniform vec4 uWin; uniform float uBoxOn;
vec3 wpos(vec2 uv, out float far) { float z = texture2D(tD, uv).x; far = step(.99999, z); vec4 p = uInv * vec4(uv * 2. - 1., z * 2. - 1., 1.); vec3 q = p.xyz / p.w; if (far > .5) { vec3 d = normalize(q - uCam); if (d.y < -.0015) { far = 0.; q = uCam + d * min(3000., (uCam.y + 2.92) / -d.y); } } return q; }   // 창밖의 땅은 깊이를 적지 않아서, 바닥 높이로 거리를 셈해요

float outside(vec3 p) { return uBoxOn < .5 ? 1. : 1. - step(abs(p.x), uBox.x + .035) * step(uBox.y - .06, p.y) * step(p.y, uBox.y + 2.34) * step(uBox.z - .2, p.z); }
float n3(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float vn(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(n3(i), n3(i + vec3(1, 0, 0)), f.x), mix(n3(i + vec3(0, 1, 0)), n3(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(n3(i + vec3(0, 0, 1)), n3(i + vec3(1, 0, 1)), f.x), mix(n3(i + vec3(0, 1, 1)), n3(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
`;
// ① 햇살 기둥(작은 그림에 그려 번지게) — 창 모양은 차 안 조명(transit-cabin.js 의 winZ)과 같아요
const VOL = DEPTH + `varying vec2 vUv; uniform vec4 uSun; uniform vec3 uSunC, uLampC; uniform vec4 uLamp; uniform float uT, uJ, uVol, uMist;
float winZ(float z) { float q = mod(z - uBox.z, uWin.z) - uWin.z * .5, a = abs(q); return max(smoothstep(.10, .16, a) * smoothstep(.56, .50, a), smoothstep(1.26, 1.34, a) * smoothstep(2.44, 2.38, a)); }
void main() { float far; vec3 p = wpos(vUv, far), d = p - uCam; float L = length(d); d /= max(L, 1e-4); vec3 o = vec3(0.);
  if (uVol > .001 && uBoxOn > .5) { vec3 inv = 1. / (d + 1e-5), a = (vec3(-uBox.x, uBox.y, uBox.z) - uCam) * inv, b = (vec3(uBox.x, uBox.y + 2.2, uBox.z + 40.) - uCam) * inv, mn = min(a, b), mx = max(a, b); float t0 = max(0., max(mn.x, max(mn.y, mn.z))), t1 = min(min(L, 9.), min(mx.x, min(mx.y, mx.z))), acc = 0.; if (t1 > t0) { float st = (t1 - t0) / 20., t = t0 + st * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))) + uJ); float sx = uSun.x > 0. ? 1. : -1.;
      for (int i = 0; i < 20; i++) { vec3 q = uCam + d * t; float k = (sx * uBox.x - q.x) / uSun.x; vec3 w = q + uSun.xyz * k; float m = smoothstep(uWin.x - .05, uWin.x + .05, w.y) * (1. - smoothstep(uWin.y - .05, uWin.y + .05, w.y)) * winZ(w.z); acc += m * st * (.62 + .76 * vn(q * vec3(2.2, 2.2, 1.6) + vec3(0., -uT * .05, uT * .09))) * exp(-k * .16); t += st; }
      float mu = max(dot(d, uSun.xyz), 0.); o += uSunC * acc * uSun.w * uVol * (.34 + 1.5 * pow(mu, 5.)); } }
  if (uLamp.w > .001) { vec3 l = uLamp.xyz - uCam; float a = dot(l, d), b = sqrt(max(dot(l, l) - a * a, .004)); o += uLampC * uLamp.w * (atan((L - a) / b) + atan(a / b)) / b * (.016 + .05 * uMist) * mix(.16, 1., smoothstep(.16, .55, length(p - uLamp.xyz))); }   // 미추 얼굴은 뿌예지지 않게
  gl_FragColor = vec4(o, 1.); }`;
// 바탕: 창밖 밝기 · 안개 · 색 물결 · 햇살 얹기, a 에는 흐림 세기(초점에서 벗어난 만큼)
const PREP = DEPTH + `varying vec2 vUv; uniform sampler2D tC, tV; uniform float uOut, uFog, uT, uFoc, uAp, uRing, uGrIn, uGrOut, uR, uCool; uniform vec3 uFogC, uC; uniform vec2 uPx; uniform sampler2D tM; uniform float uFrost, uOutW, uWhite; uniform vec4 uGl;
void main() { float far; vec3 p = wpos(vUv, far); vec3 c = texture2D(tC, vUv).rgb; float fr = 0., wp = 0., rim = 0., sp = .5, hz = 0.; vec2 gm = vec2(.5); vec3 drop = vec3(0.); float dk = 0.;
  // 김 서린 창(왼쪽 창유리 x = -uBox.x): tM 은 손으로 닦은 자리(1). 닦지 않은 곳은 뿌옇게 번지고, 닦은 곳은 제 빛깔로 환해요
  if (uFrost > .001 && max(far, outside(p)) > .5) { vec3 d = normalize(p - uCam); if (d.x < -.04) { vec3 q = uCam + d * ((-uBox.x - uCam.x) / d.x); vec2 m = vec2((q.z - uGl.x) * uGl.y, (q.y - uGl.z) * uGl.w); float wv = vn(vec3(m * vec2(34., 12.), 1.)) * .6 + vn(vec3(m * vec2(90., 32.), 4.)) * .4, mk = texture2D(tM, m + (wv - .5) * vec2(.006, .016)).r; gm = m; if (m.x < 0. || m.x > 1. || m.y < 0. || m.y > 1.) mk = 0.; wp = smoothstep(.30, .66, mk + (wv - .5) * .07); fr = uFrost * (1. - wp); rim = smoothstep(.20, .40, mk) * (1. - smoothstep(.52, .80, mk)) * uFrost; sp = vn(vec3(m * vec2(560., 190.), 7.)); wp *= uFrost;
      float a0 = 6.2832 * n3(vec3(gl_FragCoord.xy, 1.)); vec3 b = c; for (int i = 0; i < 12; i++) { float r = sqrt((float(i) + .5) / 12.), a = a0 + float(i) * 2.39996; b += texture2D(tC, vUv + uPx * vec2(cos(a), sin(a)) * r * 13.).rgb; } c = mix(c, b / 13., fr);
      // 맺힌 물방울: 칸마다 하나씩, 크기와 자리가 제각각. 방울 속에는 바깥이 거꾸로 맑게 비쳐요
      for (int k = 0; k < 2; k++) { vec2 g = m * (k == 0 ? vec2(74., 25.) : vec2(150., 50.)) + float(k) * 7.3, i = floor(g), q = fract(g) - .5; float h = n3(vec3(i, 3. + float(k))), R = .10 + .27 * h * h; q = (q - (vec2(n3(vec3(i, 5.)), n3(vec3(i, 9.))) - .5) * .5) / R; float d2 = dot(q, q), on = step(h, k == 0 ? .50 : .72) * (1. - smoothstep(.72, 1., d2)) * max(fr, rim * .9); if (on > .01) { dk = on; drop = texture2D(tC, vUv - q * uPx * 7.).rgb * (.92 + .30 * q.y) + vec3(1., .98, .94) * smoothstep(.22, .05, length(q - vec2(-.34, .42))) * .55; } }
      hz = smoothstep(.56, .92, vn(vec3(m.x * 7. + m.y * 3., m.y * 130., 2.))) * wp; } }
  float ou = max(far, outside(p)), dist = length(p - uCam), r = length((p - uC) * vec3(1., 1., .86)); r = mix(r, 320. * (1. - exp(-r / 320.)), ou); if (far > .5) { dist = 900.; r = 318. + 260. * clamp((p.y - uCam.y) / length(p - uCam) * 1.5, 0., 1.); }   // 하늘은 지평선부터 위로 물들어요

  c *= mix(1., mix(uOut, uOutW, wp), ou); vec3 np = far > .5 ? normalize(p - uCam) * vec3(4., 9., 4.) : p * .06; float nz = vn(np + vec3(0., uT * .05, uT * .12)) * .62 + vn(np * 2.7 + vec3(uT * .2, 0., 3.)) * .38, in_ = smoothstep(uR * .78, uR, r + (nz - .5) * uR * .22 * ou);
  float g = mix(uGrIn, uGrOut * (1. - wp), ou) * in_; float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(c, l * vec3(.90, .97, 1.08) * .92, g);
  float f = uFog * (1. - wp * .96) * ou * in_ * (1. - exp(-max(0., dist - 2.) * (.018 + .05 * nz))); c = mix(c, uFogC * (.82 + .36 * nz), clamp(f, 0., .97));
  if (uFrost > .001) { float big = vn(vec3(gm * vec2(6., 2.2), 5.)), lampG = exp(-dot((gm - vec2(.5, -.1)) * vec2(4.2, 1.15), (gm - vec2(.5, -.1)) * vec2(4.2, 1.15))); c = mix(c, uFogC * (.78 + .12 * sp + .22 * big) + vec3(.34, .20, .06) * lampG, fr * .66); c = mix(c, mix(drop * 1.35, uFogC * 1.02, .45) * vec3(.94, .98, 1.03), dk * .62); c += vec3(.95, .98, 1.) * rim * (.07 + .20 * l); c = mix(c, uFogC * .95, hz * .20); c *= mix(vec3(1.), vec3(1.10, 1.0, .88), wp); }
  if (uWhite > .001) c = mix(c, vec3(4.2, 3.5, 2.5), ou * uWhite);   // 열린 문 밖의 환한 빛
  if (uRing > .001) { float q = (r - uR * .9) / (.05 * uR + .05); c += vec3(1., .74, .34) * (exp(-q * q) + .35 * exp(-q * q * .12)) * uRing * (.22 + .7 * l + .4 * nz) * step(r, uR * 1.02 + .1); }
  c *= mix(vec3(1.), vec3(.66, .82, 1.16), uCool * (1. - ou) * in_);
  vec3 v = texture2D(tV, vUv).rgb; for (int i = 0; i < 8; i++) { float a = float(i) * .7854; v += texture2D(tV, vUv + uPx * vec2(cos(a), sin(a)) * (i % 2 == 0 ? 1.3 : 2.6)).rgb; } c += v / 9.;
  float coc = clamp(abs(1. / max(dist, .2) - 1. / uFoc) * uAp, 0., 1.); gl_FragColor = vec4(min(c, vec3(24.)), coc * (dist > uFoc ? 1. : -1.)); }`;
const DOWN = `varying vec2 vUv; uniform sampler2D tC; uniform vec2 uPx; uniform float uFirst;
vec3 s(vec2 o) { vec3 c = texture2D(tC, vUv + o * uPx).rgb; return uFirst > .5 ? c / (1. + max(c.r, max(c.g, c.b)) * .25) : c; }
void main() { vec3 c = s(vec2(0.)) * .125 + (s(vec2(-1., -1.)) + s(vec2(1., -1.)) + s(vec2(-1., 1.)) + s(vec2(1., 1.))) * .125 + (s(vec2(-2., 0.)) + s(vec2(2., 0.)) + s(vec2(0., -2.)) + s(vec2(0., 2.))) * .0625 + (s(vec2(-2., -2.)) + s(vec2(2., -2.)) + s(vec2(-2., 2.)) + s(vec2(2., 2.))) * .03125; if (uFirst > .5) { float l = max(c.r, max(c.g, c.b)), k = max(0., l - .55); c *= k * k / (k + .45) / max(l, 1e-4) * 1.6; } gl_FragColor = vec4(c, 1.); }`;
const UP = `varying vec2 vUv; uniform sampler2D tC; uniform vec2 uPx; uniform float uK;
void main() { vec3 c = vec3(0.); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += texture2D(tC, vUv + vec2(float(x), float(y)) * uPx).rgb * (x == 0 ? 2. : 1.) * (y == 0 ? 2. : 1.); gl_FragColor = vec4(c / 16. * uK, 1.); }`;
const DOF = `varying vec2 vUv; uniform sampler2D tC; uniform vec2 uPx; uniform float uMax;
void main() { vec4 c = texture2D(tC, vUv); float cs = abs(c.a) * uMax; vec3 o = c.rgb; float w = 1., an = 0., r = .55; for (int i = 0; i < TAPS; i++) { vec2 u = vUv + vec2(cos(an), sin(an)) * uPx * r; vec4 s = texture2D(tC, u); float q = abs(s.a) * uMax; if (s.a > c.a) q = clamp(q, 0., cs * 2.); float m = smoothstep(r - .7, r + .7, q); o += mix(o / w, min(s.rgb, vec3(9.)), m); w += 1.; an += 2.39996323; r += STEP / r; if (r > uMax) break; } gl_FragColor = vec4(o / w, clamp(max(cs, 0.) / 1.5, 0., 1.)); }`;
const LAST = `varying vec2 vUv; uniform sampler2D tC, tB, tF; uniform float uExp, uBloom, uVig, uT, uDof, uSat, uFade, uAsp, uBar; uniform vec3 uTint;
vec3 tone(vec3 c) { c *= uExp; float s = .76 - .04, x = min(c.r, min(c.g, c.b)), o = x < .08 ? x - 6.25 * x * x : .04; c -= o; float p = max(c.r, max(c.g, c.b)); if (p < s) return c; float d = 1. - s, n = 1. - d * d / (p + d - s); c *= n / p; float g = 1. - 1. / (.13 * (p - n) + 1.); return mix(c, vec3(n), g); }
void main() { vec4 c = texture2D(tC, vUv), f = texture2D(tF, vUv); vec3 o = uDof > .5 ? mix(c.rgb, f.rgb, f.a) : c.rgb; o += texture2D(tB, vUv).rgb * uBloom; o *= uTint; vec2 q = (vUv - .5) * vec2(min(uAsp, 1.6), 1.); o *= 1. - uVig * smoothstep(.25, 1.05, length(q) * 1.25); float l = dot(o, vec3(.2126, .7152, .0722)); o = max(vec3(0.), mix(vec3(l), o, uSat)); o = tone(o); o = mix(o, o * o * (3. - 2. * o), .22); o *= uFade; o *= step(uBar, min(vUv.y, 1. - vUv.y));
  gl_FragColor = vec4(mix(o * 12.92, 1.055 * pow(max(o, vec3(1e-5)), vec3(1. / 2.4)) - .055, step(.0031308, o)) + (fract(sin(dot(gl_FragCoord.xy + fract(uT) * 91., vec2(12.9898, 78.233))) * 43758.5453) - .5) * .012 * uFade, 1.); }`;

export function makeFilm(S, { coarse = matchMedia("(pointer: coarse)").matches } = {}) {
  const { renderer, LUX } = S, mat = (fragmentShader, uniforms, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...o });
  const P = { exposure: 1, bloom: 0.55, focus: 2, aperture: 0.5, out: 1.5, fog: 0, grayIn: 0, grayOut: 0, r: 0, ring: 0, cool: 0, vol: 1, mist: 0, vig: 0.5, sat: 1.06, fade: 1, bar: 0, box: 1, frost: 0, outW: 1.5, white: 0, mask: null, glass: [0, 1, 0, 1], tint: [1, 1, 1], fogC: [0.60, 0.66, 0.70], center: new THREE.Vector3() };
  const D = { tD: { value: null }, uInv: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() }, uBox: { value: new THREE.Vector3(1.43, S.FLOOR, S.ZF) }, uWin: LUX.uWin, uBoxOn: { value: 1 } }, T = { value: 0 }, v2 = () => ({ value: new THREE.Vector2() }), tx = () => ({ value: null }), f1 = (v = 0) => ({ value: v });
  const M = {
    vol: mat(VOL, { ...D, uSun: LUX.uSun, uSunC: LUX.uSunC, uLamp: LUX.uLamp, uLampC: LUX.uLampC, uT: T, uJ: f1(), uVol: f1(1), uMist: f1() }),
    prep: mat(PREP, { ...D, tC: tx(), tV: tx(), uOut: f1(1), uFog: f1(), uT: T, uFoc: f1(2), uAp: f1(), uRing: f1(), uGrIn: f1(), uGrOut: f1(), uR: f1(), uCool: f1(), uFogC: { value: new THREE.Vector3() }, uC: { value: P.center }, uPx: v2(), tM: tx(), uFrost: f1(), uOutW: f1(1.5), uWhite: f1(), uGl: { value: new THREE.Vector4() } }),
    down: mat(DOWN, { tC: tx(), uPx: v2(), uFirst: f1() }), up: mat(UP, { tC: tx(), uPx: v2(), uK: f1(1) }, { blending: THREE.AdditiveBlending, transparent: true }),
    dof: mat(DOF, { tC: tx(), uPx: v2(), uMax: f1(9) }, { defines: { TAPS: coarse ? 20 : 42, STEP: coarse ? "2.0" : "1.05" } }),
    last: mat(LAST, { tC: tx(), tB: tx(), tF: tx(), uExp: f1(1), uBloom: f1(), uVig: f1(), uT: T, uDof: f1(1), uSat: f1(1), uFade: f1(1), uAsp: f1(1), uBar: f1(), uTint: { value: new THREE.Vector3(1, 1, 1) } }),
  };
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), qs = new THREE.Scene(), qc = new THREE.Camera(); quad.frustumCulled = false; qs.add(quad); const H = THREE.HalfFloatType, rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(2, w | 0), Math.max(2, h | 0), { type: H, depthBuffer: false, generateMipmaps: false, ...o });
  let R = null, W = 0, HH = 0, q = { dof: true, vol: true, n: 0, sum: 0, lv: 0, k: 1 };
  const free = () => { if (!R) return; for (const t of [R.main, R.vol, R.prep, R.half, R.dof, ...R.b]) t.dispose(); R.main.depthTexture?.dispose(); R = null; };
  function size() { const v = renderer.getDrawingBufferSize(new THREE.Vector2()), k = coarse ? Math.min(1, 1500 / Math.max(v.x, v.y)) : Math.min(1, 2200 / Math.max(v.x, v.y)), w = Math.round(v.x * k * q.k), h = Math.round(v.y * k * q.k); if (R && w === W && h === HH) return; free(); W = w; HH = h;
    const main = rt(w, h, { depthBuffer: true, samples: coarse ? 2 : 4 }); main.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); R = { main, vol: rt(w / 3, h / 3), prep: rt(w, h), dof: rt(w / 2, h / 2), half: rt(w / 2, h / 2), b: [2, 4, 8, 16, 32, 64].map((d) => rt(w / d, h / d)) }; }
  const blit = (m, to, clear = true) => { quad.material = m; renderer.setRenderTarget(to); const ac = renderer.autoClear; renderer.autoClear = clear; renderer.render(qs, qc); renderer.autoClear = ac; }, set = (m, o) => { for (const k in o) m.uniforms[k].value = o[k]; };
  return {
    P, q, render(cam, dt) {
      size(); T.value = (T.value + dt) % 1000; cam.updateMatrixWorld(); D.uInv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); D.uCam.value.setFromMatrixPosition(cam.matrixWorld); D.uBoxOn.value = P.box; D.tD.value = R.main.depthTexture;
      const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; renderer.setRenderTarget(R.main); renderer.render(S.scene, cam);
      set(M.vol, { uJ: (T.value * 7.13) % 1, uVol: q.vol ? P.vol : 0, uMist: P.mist }); blit(M.vol, R.vol);
      M.prep.uniforms.uPx.value.set(1.2 / R.vol.width, 1.2 / R.vol.height); M.prep.uniforms.uFogC.value.set(...P.fogC); set(M.prep, { tC: R.main.texture, tV: R.vol.texture, uOut: P.out, uFog: P.fog, uFoc: P.focus, uAp: q.dof ? P.aperture : 0, uRing: P.ring, uGrIn: P.grayIn, uGrOut: P.grayOut, uR: Math.max(0.001, P.r), uCool: P.cool, tM: P.mask, uFrost: P.mask ? P.frost : 0, uOutW: P.outW, uWhite: P.white }); M.prep.uniforms.uGl.value.set(...P.glass); blit(M.prep, R.prep);
      let src = R.prep; R.b.forEach((t, i) => { M.down.uniforms.uPx.value.set(1 / src.width, 1 / src.height); set(M.down, { tC: src.texture, uFirst: i ? 0 : 1 }); blit(M.down, t); src = t; }); for (let i = R.b.length - 1; i > 0; i--) { M.up.uniforms.uPx.value.set(1 / R.b[i].width, 1 / R.b[i].height); set(M.up, { tC: R.b[i].texture, uK: 0.92 }); blit(M.up, R.b[i - 1], false); }
      if (q.dof && P.aperture > 0.001) { M.dof.uniforms.uPx.value.set(2 / W, 2 / HH); set(M.dof, { tC: R.prep.texture, uMax: Math.min(coarse ? 8 : 12, HH * 0.0125) }); blit(M.dof, R.dof); }
      M.last.uniforms.uTint.value.set(...P.tint); set(M.last, { tC: R.prep.texture, tB: R.b[0].texture, tF: R.dof.texture, uExp: P.exposure, uBloom: P.bloom / 3.4, uVig: P.vig, uDof: q.dof && P.aperture > 0.001 ? 1 : 0, uSat: P.sat, uFade: P.fade, uAsp: W / HH, uBar: P.bar }); renderer.setRenderTarget(null); blit(M.last, null); renderer.toneMapping = tm;
      q.sum += dt; if (++q.n >= 40) { const f = q.n / q.sum; q.n = q.sum = 0; if (f < 22 && q.lv < 4) { q.lv++; if (q.lv === 1) q.dof = false; else if (q.lv === 2) q.vol = false; else q.k = q.lv === 3 ? 0.75 : 0.56; } }   // 느리면 흐림부터, 그다음 햇살 기둥, 그래도 느리면 그림 크기를 줄여요
      return true;
    },
    dispose() { free(); quad.geometry.dispose(); for (const m of Object.values(M)) m.dispose(); },
  };
}
