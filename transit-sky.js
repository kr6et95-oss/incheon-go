// INCHEON GO! — 타 보기의 하늘: 오늘의 하늘빛(sky.js)에 입체로 부푼 뭉게구름과 해무리를 그려요. 그림 한 장(구름 무늬)을 처음 한 번만 만들고, 화면에는 반구 하나만 그려서 가벼워요 (2026-12-31)
import * as THREE from "three";
const COARSE = matchMedia("(pointer: coarse)").matches;
const h2 = (x, y, s) => { let n = (x * 374761393 + y * 668265263 + s * 1274126177) | 0; n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
/** 가로세로로 이어지는 구름 무늬: R 부푼 덩이(둥근 알갱이를 켜켜이), G 잔결 */
function cloudTex() {
  const N = COARSE ? 256 : 512, D = new Uint8Array(N * N * 4), oct = (P, s) => { const g = new Float32Array(P * P); for (let i = 0; i < P * P; i++) g[i] = h2(i % P, (i / P) | 0, s); return (u, v) => { const x = u * P, y = v * P, i = x | 0, j = y | 0, f = x - i, e = y - j, a = f * f * (3 - 2 * f), b = e * e * (3 - 2 * e), q = (m, n) => g[(n % P) * P + (m % P)]; return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; }; };
  const cell = (P, s) => { const g = []; for (let i = 0; i < P * P; i++) g.push([h2(i % P, (i / P) | 0, s), h2(i % P, (i / P) | 0, s + 7)]); return (u, v) => { const x = u * P, y = v * P, i = Math.floor(x), j = Math.floor(y); let d = 9; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const m = ((i + a) % P + P) % P, n = ((j + b) % P + P) % P, q = g[n * P + m], ex = i + a + q[0] - x, ey = j + b + q[1] - y; d = Math.min(d, ex * ex + ey * ey); } return 1 - Math.min(1, Math.sqrt(d)); }; };
  const A = [oct(4, 1), oct(9, 2), oct(19, 3)], W = [cell(9, 4), cell(20, 5), cell(43, 6)], F = [oct(37, 8), oct(80, 9)];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / N, v = y / N, base = A[0](u, v) * .55 + A[1](u, v) * .3 + A[2](u, v) * .15, puff = W[0](u, v) * .55 + W[1](u, v) * .3 + W[2](u, v) * .15, r = Math.max(0, Math.min(1, base * .62 + puff * .52 - .06)), g = F[0](u, v) * .6 + F[1](u, v) * .4, i = (y * N + x) * 4; D[i] = r * 255; D[i + 1] = g * 255; D[i + 2] = 0; D[i + 3] = 255; }
  const t = new THREE.DataTexture(D, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
let tex = null;
export function makeSky(U) {   // U: { uWxC } 지평선 빛깔(창밖 물건이 멀리서 스며드는 빛과 같게)
  tex ||= cloudTex(); const u = { tC: { value: tex }, uHor: U.uWxC, uZen: { value: new THREE.Color(0x4a8fe0) }, uSun: { value: new THREE.Vector3(.4, .6, .5) }, uSunC: { value: new THREE.Color(0xfff0d6) }, uK: { value: new THREE.Vector4(1, .3, 0, 0) }, uT: U.uTm };   // uK: 해 세기 · 구름 양 · 밤 · 노을
  const m = new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, depthFunc: THREE.LessEqualDepth, vertexShader: "varying vec3 vD; void main() { vD = position; gl_Position = (projectionMatrix * modelViewMatrix * vec4(position, 1.)).xyww; }", fragmentShader: `varying vec3 vD; uniform sampler2D tC; uniform vec3 uHor, uZen, uSun, uSunC; uniform vec4 uK; uniform float uT;
void main() {
  vec3 d = normalize(vD); if (d.y < -.006) discard;   // 땅은 깊이를 적지 않으므로, 하늘이 땅을 덮어 칠하지 않게 지평선 아래는 비워요
  float el = max(d.y, 0.), day = 1. - uK.z; vec3 c = mix(uHor, uZen, pow(smoothstep(0., .58, el), .66));
  float sd = max(dot(d, normalize(uSun)), 0.); c += uSunC * uK.x * day * (pow(sd, 900.) * 9. + pow(sd, 60.) * .22 + pow(sd, 7.) * (.10 + .16 * uK.w));
  vec2 p = d.xz / (el + .17), q = p * .115 + vec2(uT * .00042, uT * .00016), s = normalize(uSun.xz + 1e-4) * .013; vec4 t = texture2D(tC, q), t2 = texture2D(tC, p * .39 + .37); float n = t.r * .84 + t2.r * .16, a0 = mix(.66, .36, uK.y), a = smoothstep(a0, a0 + .11, n), th = smoothstep(a0, a0 + .30, n);
  float n2 = texture2D(tC, q + s).r * .84 + t2.g * .16, li = clamp(.62 + (n - n2) * 3.4 - th * .30 + (t2.g - .5) * .16, 0., 1.);
  vec3 hi = mix(vec3(1.), uSunC, .42 + .4 * uK.w) * mix(1.12, .82, uK.y * uK.y), lo = mix(uZen, uHor, .62) * mix(.86, .74, uK.y) + vec3(.03, .01, .035) * day; vec3 k = mix(lo, hi, li); k = mix(k, mix(uZen, uHor, .5) * 1.25, uK.z * .92);
  c = mix(c, k, a * smoothstep(.012, .15, el) * mix(.94, .55, uK.z)); c = mix(uHor, c, smoothstep(-.01, .10, d.y));
  gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }); m.userData.keep = true;
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1000, 32, 20), m); mesh.renderOrder = 1000; mesh.frustumCulled = false; mesh.name = "sky";
  return { mesh, set(s) { if (!s) return; u.uZen.value.setHex(s.zenith); u.uSunC.value.setHex(s.sunC); const a = s.az * Math.PI / 180, e = Math.max(4, s.night > .6 ? 38 : s.alt) * Math.PI / 180; u.uSun.value.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); u.uK.value.set(s.sunK, Math.max(.14, s.cover ?? .3, s.over), s.night, s.gold); }, dispose() { mesh.geometry.dispose(); m.dispose(); mesh.removeFromParent(); } };
}
