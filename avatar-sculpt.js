// INCHEON GO! — 아바타 조각: tools/avatar_sculpt.py 가 점토처럼 빚어 굳힌 머리카락·손·신발·바지를 읽어 와요 (assets/avatar/*.bin). 내 캐릭터만 써요.
//   part(파일, 이름) 이 아직 없으면 null — 그동안은 avatar.js 가 예전 모양으로 지어 두고, load() 가 끝나면 바꿔 끼워요.
import * as THREE from "three";
const BOX = new Map(), WAIT = new Map(), VQ = new URL(import.meta.url).search;
export const part = (file, name) => { const b = BOX.get(file); return b ? (name ? b.get(name) || null : b.values().next().value) : null; };
export const gone = (file) => BOX.get(file)?.size === 0;              // 받지 못한 파일(오프라인 등): 예전 모양을 그대로 써요
export function load(files) {
  return Promise.all([].concat(files).map((f) => { if (BOX.has(f)) return null; if (!WAIT.has(f)) WAIT.set(f, fetch(new URL(`./assets/avatar/${f}.bin${VQ}`, import.meta.url)).then((r) => { if (!r.ok) throw new Error(f + " " + r.status); return r.arrayBuffer(); }).then((b) => { BOX.set(f, unpack(b)); }).catch((e) => { console.warn("아바타 조각을 받지 못했어요", e); WAIT.delete(f); BOX.set(f, new Map()); setTimeout(() => { if (!BOX.get(f)?.size) BOX.delete(f); }, 20000); })); return WAIT.get(f); }));
}
function unpack(buf) {
  const dv = new DataView(buf), hl = dv.getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl))), M = new Map(), B = 8 + hl;
  for (const h of H) {
    if (h.n[0] === "@") { M.set(h.n, new Uint8Array(buf, B + h.at, h.v)); continue; }   // 머리카락이 얼굴에 드리우는 그늘
    let p = B + h.at; const n = h.v, pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
    for (let k = 0; k < 3; k++) { let v = 0; for (let i = 0; i < n; i++, p += 2) { v = (v + dv.getUint16(p, true)) & 0xffff; pos[i * 3 + k] = h.lo[k] + (v / 65535) * h.s[k]; } }
    const ox = new Int8Array(buf, p, n), oy = new Int8Array(buf, p + n, n); p += n * 2;
    for (let i = 0; i < n; i++) { let x = ox[i] / 127, y = oy[i] / 127; const z = 1 - Math.abs(x) - Math.abs(y), t = Math.max(-z, 0); x += x >= 0 ? -t : t; y += y >= 0 ? -t : t; const l = Math.hypot(x, y, z) || 1; nor[i * 3] = x / l; nor[i * 3 + 1] = y / l; nor[i * 3 + 2] = z / l; }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
    for (const [name, c] of h.x) { const s = c === 3 ? 4 : c, a = new Uint8Array(n * s); for (let k = 0; k < c; k++) for (let i = 0; i < n; i++) a[i * s + k] = dv.getUint8(p++); if (name === "uv") { const f = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++) f[i] = (a[i] / 255) * 4; g.setAttribute("uv", new THREE.BufferAttribute(f, 2)); } else g.setAttribute(name, new THREE.BufferAttribute(a, s, true)); }
    const I = n > 65535 ? new Uint32Array(h.i) : new Uint16Array(h.i); let v = 0; for (let i = 0; i < h.i; i++) { let z = 0, sh = 0, b; do { b = dv.getUint8(p++); z |= (b & 127) << sh; sh += 7; } while (b & 128); v += (z >>> 1) ^ -(z & 1); I[i] = v; }
    const sh = g.attributes.shade; if (sh) { const ti = g.attributes.tint, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const s = Math.round((sh.array[i] / 255) * 1.3 * 12) / 12, t = ti ? Math.round((ti.array[i] / 255) * 5) / 5 : 0; c[i * 3] = s; c[i * 3 + 1] = s * (1 - 0.2 * t); c[i * 3 + 2] = s * (1 - 0.24 * t); } g.setAttribute("color", new THREE.BufferAttribute(c, 3)); g.deleteAttribute("shade"); if (ti) g.deleteAttribute("tint"); }   // 친구와 동네 사람: 그늘과 결을 꼭짓점 빛깔로
    g.setIndex(new THREE.BufferAttribute(I, 1)); M.set(h.n, g);
  }
  return M;
}
const hook = (m, tag, f) => { const prev = m.onBeforeCompile, key = m.customProgramCacheKey?.() || ""; m.onBeforeCompile = (sh, r) => { prev?.call(m, sh, r); f(sh); }; m.customProgramCacheKey = () => key + tag; return m; };
const BUMP = (h) => `{ float h_ = ${h}; vec3 sx_ = dFdx(vViewPosition), sy_ = dFdy(vViewPosition), r1_ = cross(sy_, normal), r2_ = cross(normal, sx_); float d_ = dot(sx_, r1_); normal = normalize(abs(d_) * normal + sign(d_) * (dFdx(h_) * r1_ + dFdy(h_) * r2_)); }`;
/** 머릿결: 가닥을 따라 흐르는 가는 결, 뿌리는 짙고 끝은 밝게, 가닥마다 조금씩 다른 빛띠, 가닥 사이 그늘. clip: [높이, 뒤 기울기, 앞 기울기, 눌림] 보다 위는 그리지 않아요(모자 속) */
export function mane(m, { clip = null, band = 1 } = {}) {
  return hook(m, "-mane", (sh) => {
    sh.uniforms.uClip = { value: new THREE.Vector4(...(clip || [9, 0, 0, 0])) }; sh.uniforms.uBand = { value: band };
    sh.vertexShader = "attribute float ao; attribute vec4 hair; varying vec4 vMane; varying vec3 vManeP; uniform vec4 uClip;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvMane = vec4(hair.xyz, ao); vManeP = position; if (uClip.w > 0.) { float cl_ = uClip.x + uClip.y * min(position.z, 0.) + uClip.z * max(position.z, 0.); transformed.xz *= 1. - uClip.w * smoothstep(cl_ - .055, cl_, position.y); }");
    sh.fragmentShader = `varying vec4 vMane; varying vec3 vManeP; uniform vec4 uClip; uniform float uBand;
float mh(float n) { return fract(sin(n * 127.1) * 43758.5453); }
vec2 maneLine(float u, float id, float t) { float a = u * 46. + id * 40. + 1.3 * sin(t * 4. + id * 20.), b = a * 2.3 + id * 9., c = a * 5.1 + 2.; return vec2(.62 * sin(a) + .28 * sin(b) + .10 * sin(c), 46. * (.62 * cos(a) + .28 * 2.3 * cos(b) + .10 * 5.1 * cos(c))); }   // 높이와 기울기
` + sh.fragmentShader.replace("#include <clipping_planes_fragment>", "if (vManeP.y > uClip.x + uClip.y * min(vManeP.z, 0.) + uClip.z * max(vManeP.z, 0.)) discard;\n#include <clipping_planes_fragment>")
      .replace("#include <color_fragment>", `#include <color_fragment>
float mId = floor(vMane.z * 255. + .5), mR = mh(mId), mT = vMane.y, mFw = fwidth(vMane.x) * 46., mOn = 1. - smoothstep(.5, 1.6, mFw); vec2 mLv = maneLine(vMane.x, mR, mT) * mOn; float mLn = mLv.x, mAo = vMane.w;
{ vec3 c_ = diffuseColor.rgb; float g_ = mix(.80, 1.16, smoothstep(.02, .95, mT)) * (.975 + .05 * mR) * (1. + .045 * mLn); vec3 warm_ = vec3(1.05, .99, .93); c_ *= g_ * mix(vec3(1.), warm_, mT * .6); c_ *= mix(vec3(.34, .27, .27), vec3(1.), smoothstep(.1, .92, mAo)); diffuseColor.rgb = c_; }`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
{ vec3 sx_ = dFdx(vViewPosition), sy_ = dFdy(vViewPosition), r1_ = cross(sy_, normal), r2_ = cross(normal, sx_); float d_ = dot(sx_, r1_); vec3 gu_ = (dFdx(vMane.x) * r1_ + dFdy(vMane.x) * r2_) * sign(d_) / max(abs(d_), 1e-12); float gn_ = length(gu_); if (gn_ < 60.) normal = normalize(normal + gu_ * mLv.y * .00040); }`)
      .replace("#include <opaque_fragment>", `{ float y_ = vManeP.y / .165 - .47 + .09 * (mR - .5) - .05 * mLn - .05 * sin(atan(vManeP.x, vManeP.z) * 9.); float b_ = smoothstep(.20, .03, abs(y_)) + .35 * smoothstep(.12, .0, abs(y_ + .36)); b_ *= (.72 + .42 * mLn) * uBand; float l_ = saturate(dot(outgoingLight, vec3(.2126, .7152, .0722)) * 7.); outgoingLight += (diffuseColor.rgb * 1.55 + vec3(.06, .052, .045)) * max(b_, 0.) * l_ * .62 * smoothstep(.2, .8, mAo); }
#include <opaque_fragment>`);
  });
}
/** 구석 그늘: occ(0 트임 ~ 1 가려짐) 만큼 짙어져요. occ 가 없는 모양은 그대로예요. tint 는 살빛에 도는 붉은 기(코·귀) */
export const dim = (m, tint = [0.42, 0.36, 0.38]) => hook(m, "-dim", (sh) => { sh.uniforms.uDim = { value: new THREE.Vector3(...tint) }; sh.vertexShader = "attribute float occ; varying float vOcc;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvOcc = occ;"); sh.fragmentShader = "varying float vOcc; uniform vec3 uDim;\n" + sh.fragmentShader.replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.rgb *= mix(vec3(1.), uDim, smoothstep(.02, .95, vOcc));"); });
/** 살빛: 코끝·귀·턱 밑에 도는 붉은 기, 그늘로 넘어가는 자리는 회색이 아니라 따뜻하게 */
export const flesh = (m, blush = 0.6) => hook(m, "-flesh", (sh) => { sh.uniforms.uBlush = { value: blush }; sh.vertexShader = "attribute float tint; attribute float face; varying float vTint; varying vec4 vFace;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvTint = tint; vFace = vec4(position, face);"); sh.fragmentShader = "varying float vTint; varying vec4 vFace; uniform float uBlush;\n" + sh.fragmentShader.replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.rgb *= mix(vec3(1.), vec3(1.02, .80, .76), vTint); if (vFace.w > .5 && vFace.z > .02) { vec2 b_ = vec2((abs(vFace.x) - .106) / .040, (vFace.y + .070) / .0275); float k_ = exp(-dot(b_, b_) * 1.15) * uBlush * smoothstep(.02, .06, vFace.z); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.93, .13, .11), k_ * .9); }").replace("#include <opaque_fragment>", "{ float l_ = dot(outgoingLight, vec3(.2126, .7152, .0722)) / max(.02, dot(diffuseColor.rgb, vec3(.2126, .7152, .0722))), w_ = smoothstep(1.05, .25, l_); outgoingLight *= mix(vec3(1.), vec3(1.10, .955, .91), w_); }\n#include <opaque_fragment>"); });
/** 청바지: 빗금 짜임, 허벅지 앞과 무릎의 물 빠짐, 뒷주머니와 금빛 바늘땀 — 선 자세의 자리로 그려서 걸어도 천에 붙어 있어요 */
export const denim = (m) => hook(m, "-denim", (sh) => { sh.vertexShader = "varying vec3 vDen;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvDen = position;"); sh.fragmentShader = `varying vec3 vDen;
float dLine(float d, float w) { float f = fwidth(d); return 1. - smoothstep(w, w + max(f, .0004), abs(d)); }
` + sh.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
{ vec3 p_ = vDen; float s_ = sign(p_.x), ang_ = atan((p_.x - s_ * .0819), p_.z), y_ = p_.y; float q_ = y_ + (p_.x + p_.z) * .8, tw_ = sin(q_ * 2300.) * (1. - smoothstep(.3, 1.2, fwidth(q_) * 2300.)), nz_ = sin(ang_ * 23. + y_ * 210.) * sin(ang_ * 9. - y_ * 95.) * .5;
  float fr_ = smoothstep(.0, 1., cos(ang_)), wear_ = .22 * fr_ * exp(-pow((y_ - .272) / .07, 2.)) * smoothstep(.40, .29, y_) + .16 * fr_ * exp(-pow((y_ - .215) / .03, 2.)) + .2 * smoothstep(.2, 1., -p_.z / .13) * exp(-pow((y_ - .375) / .03, 2.)); wear_ *= .95 + .1 * nz_;
  vec3 c_ = diffuseColor.rgb; c_ = mix(c_, c_ * 1.5 + vec3(.16, .18, .20), wear_); c_ *= 1. + .05 * tw_ + .018 * nz_;
  float st_ = 0.; if (p_.z < -.02) { vec2 k_ = vec2(abs(p_.x) - .060, y_ - .386); float w_ = .0275 - .10 * max(0., -k_.y - .012); float box_ = max(abs(k_.x) - w_, abs(k_.y) - .025 - .0); c_ *= 1. - .10 * (1. - smoothstep(-.001, .001, box_)); c_ *= 1. - .35 * dLine(box_, .0008); st_ = max(st_, dLine(box_ + .0035, .0007)); }
  float side_ = .078 * sqrt(max(0., 2. * (1. - sin(ang_) * s_))); c_ *= 1. - .25 * dLine(side_, .0008) * step(y_, .40); st_ = max(st_, dLine(side_ - .0035, .0006) * step(y_, .36)); if (p_.z > 0.) st_ = max(st_, dLine((abs(p_.x) - .118) * .8 + (y_ - .395) * .55 - .0038, .0006) * step(.352, y_)); st_ *= step(.35, fract((y_ + p_.x * .7) * 190.)); c_ = mix(c_, vec3(.80, .50, .22), st_ * .8); diffuseColor.rgb = c_; }`); });
// ── 이음매 없이 굽는 몸: 팔꿈치와 무릎을 지나는 천과 살이 한 장으로 이어져요 ────────────────────────
export const BONE = { body: 0, hip: [1, 2], knee: [3, 4], sh: [5, 7], el: [6, 8] };
const sst = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** 꼭짓점마다 어느 마디를 얼마나 따라가는지. f(x, y, z) → [[마디, 세기], …] */
export function weigh(g, f) { const q = g.attributes.position, n = q.count, I = new Uint8Array(n * 4), W = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const L = f(q.getX(i), q.getY(i), q.getZ(i)).filter((e) => e[1] > 1e-3).slice(0, 4); let s = 0; for (const e of L) s += e[1]; L.forEach((e, k) => { I[i * 4 + k] = e[0]; W[i * 4 + k] = e[1] / (s || 1); }); } g.setAttribute("skinIndex", new THREE.BufferAttribute(I, 4)); g.setAttribute("skinWeight", new THREE.BufferAttribute(W, 4)); return g; }
export const armW = (i, elbow) => (x, y) => { const k = sst(-elbow + 0.032, -elbow - 0.030, y); return [[BONE.sh[i], 1 - k], [BONE.el[i], k]]; };
export const legW = (kneeY) => (x, y) => { const h = sst(0.412, 0.318, y), k = sst(kneeY + 0.034, kneeY - 0.032, y), r = sst(-0.022, 0.022, x); return [[BONE.hip[0], h * (1 - k) * (1 - r)], [BONE.hip[1], h * (1 - k) * r], [BONE.knee[0], h * k * (1 - r)], [BONE.knee[1], h * k * r], [0, 1 - h]].sort((a, b) => b[1] - a[1]); };
/** 둥근 관: 줄마다 [반지름, 높이(, 앞뒤 납작함, 옆으로 비낌)]. 겉면이 바깥을 봐요 */
export function tubeOf(rows, seg, x0 = 0) { const P = [], U = [], I = []; rows.forEach(([r, y, zs = 1, dx = 0], j) => { for (let i = 0; i <= seg; i++) { const a = (i / seg) * Math.PI * 2; P.push(x0 + dx + Math.sin(a) * r, y, Math.cos(a) * r * zs); U.push(i / seg, j / rows.length); } }); for (let j = 0; j < rows.length - 1; j++) for (let i = 0; i < seg; i++) { const a = j * (seg + 1) + i, b = a + seg + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); const n = g.attributes.normal; for (let j = 0; j < rows.length; j++) { const a = j * (seg + 1), b = a + seg, x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1; n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l); } return g; }
/** 줄을 부드럽게 잇기: 적은 줄 사이를 매끈한 곡선으로 잘게 나눠요 */
export function smoothRows(K, n) { const c = new THREE.CatmullRomCurve3(K.map(([r, y]) => new THREE.Vector3(r, y, 0)), false, "centripetal"), zs = K.map((k) => k[2] ?? 1), dx = K.map((k) => k[3] ?? 0), o = []; for (let i = 0; i <= n; i++) { const t = i / n, p = c.getPoint(t), f = t * (K.length - 1), j = Math.min(K.length - 2, Math.floor(f)), a = f - j; o.push([Math.max(1e-4, p.x), p.y, zs[j] + (zs[j + 1] - zs[j]) * a, dx[j] + (dx[j + 1] - dx[j]) * a]); } return o; }
/** 뼈대: 마디(물체)들과 선 자세. rest: 마디마다 [x, y, z] 만큼 옮기면 그 모양의 자리가 돼요 */
export function rig(bones, rest) { return new THREE.Skeleton(bones, rest.map(([x, y, z]) => new THREE.Matrix4().makeTranslation(-x, -y, -z))); }
export function skinMesh(g, m, sk, parent) { const o = new THREE.SkinnedMesh(g, m); o.bind(sk, new THREE.Matrix4()); o.castShadow = true; o.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.6, 0), 1.1); parent.add(o); return o; }

/** 모자 속에 들어가는 머리카락 세모를 덜어 낸 모양 (clip 은 mane 과 같아요) */
export function trim(g, c) { const o = g.clone(), p = g.attributes.position, I = g.index.array, L = [], up = (i) => p.getY(i) > c[0] + c[1] * Math.min(0, p.getZ(i)) + c[2] * Math.max(0, p.getZ(i)) + 0.004; for (let i = 0; i < I.length; i += 3) if (!(up(I[i]) && up(I[i + 1]) && up(I[i + 2]))) L.push(I[i], I[i + 1], I[i + 2]); if (c[3]) { const q = o.attributes.position = p.clone(); for (let i = 0; i < q.count; i++) { const z = p.getZ(i), l = c[0] + c[1] * Math.min(0, z) + c[2] * Math.max(0, z), k = 1 - c[3] * sst(l - 0.055, l, p.getY(i)); q.setX(i, p.getX(i) * k); q.setZ(i, z * k); } } o.setIndex(L); return o; }
/** 가까이 있는 것들이 드리우는 그늘을 미리 적어 둔 모양. f(x, y, z, nx, ny, nz) → 0~1 */
const SOAK = new Map();
export function soak(g, key, f) { const id = g.uuid + key; if (SOAK.has(id)) return SOAK.get(id); const o = g.clone(), p = o.attributes.position, n = o.attributes.normal, was = g.attributes.occ, a = new Uint8Array(p.count); for (let i = 0; i < p.count; i++) a[i] = Math.round(255 * Math.min(0.92, Math.max(0, f(p.getX(i), p.getY(i), p.getZ(i), n.getX(i), n.getY(i), n.getZ(i))) + (was ? was.array[i] / 255 : 0))); o.setAttribute("occ", new THREE.BufferAttribute(a, 1, true)); SOAK.set(id, o); return o; }
/** 공 하나가 가리는 정도 (가운데 c, 반지름 r) */
export const ballOcc = (c, r) => (x, y, z, nx, ny, nz) => { const dx = c[0] - x, dy = c[1] - y, dz = c[2] - z, d = Math.hypot(dx, dy, dz) || 1e-6, k = (nx * dx + ny * dy + nz * dz) / d, q = Math.min(1, r / Math.max(d, r * 0.72)); return Math.max(0, k * 0.72 + 0.28) * q * q; };

// ── 빚은 윗옷: 어깨에서 소매까지 한 장 (tools/avatar_tops.py). 선 자세는 팔을 rest 만큼 벌린 자세, 뼈대는 몸·어깨·팔꿈치 ────────
/** sw(팔을 따라가는 세기, 팔꿈치 아래인가) → 뼈대 번호와 세기 */
export function dressW(g) { if (g.attributes.skinIndex) return g; const p = g.attributes.position, a = g.attributes.sw, n = p.count, I = new Uint8Array(n * 4), W = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const r = p.getX(i) > 0 ? 3 : 1, w = a ? a.array[i * 2] / 255 : 0, k = a ? a.array[i * 2 + 1] / 255 : 0; I[i * 4] = 0; I[i * 4 + 1] = r; I[i * 4 + 2] = r + 1; W[i * 4] = 1 - w; W[i * 4 + 1] = w * (1 - k); W[i * 4 + 2] = w * k; } g.setAttribute("skinIndex", new THREE.BufferAttribute(I, 4)); g.setAttribute("skinWeight", new THREE.BufferAttribute(W, 4)); return g; }
/** 윗옷 뼈대: 팔을 벌린 선 자세에 맞춘 것 (팔다리 관의 뼈대와 따로 둬요) */
export function dressRig(body, arms, elbows, sx, sy, elb, rest) { const at = (i, e) => { const k = i ? 1 : -1, m = new THREE.Matrix4().makeTranslation(sx * k, sy, 0).multiply(new THREE.Matrix4().makeRotationZ(rest * k)); return (e ? m.multiply(new THREE.Matrix4().makeTranslation(0, -elb, 0)) : m).invert(); }; return new THREE.Skeleton([body, arms[0], elbows[0], arms[1], elbows[1]], [new THREE.Matrix4(), at(0), at(0, 1), at(1), at(1, 1)]); }
const DRESS = `varying vec3 vDr; varying float vSw; uniform vec3 uC2, uC3;
float dE(float d) { float f = max(fwidth(d), 1e-5); return smoothstep(-f * .75, f * .75, d); }                    // 안쪽(d > 0) 1
float dB(float x, float a, float b) { return dE(x - a) * dE(b - x); }                                             // a ~ b 띠
float dL(float d, float w) { float f = fwidth(d); return 1. - smoothstep(w, w + max(f, .0004), abs(d)); }         // 가는 줄
float dRib(float a, float n) { float t = a * n; return sin(t) * smoothstep(1.8, .5, fwidth(t)); }
`;
/** 옷감 무늬: 선 자세의 자리로 그려서 움직여도 천에 붙어 있어요. code 안에서 쓰는 것 — p 자리, q 팔 기준 자리(아래로 -y), sl 소매인가, an 둘레각, qa 팔 둘레각, c 빛깔, h 도드라짐(m), uC2·uC3 둘째·셋째 빛깔 */
export const dress = (m, rest, tag, code, c2 = "#ffffff", c3 = "#ffffff") => hook(m, "-dress:" + tag + rest, (sh) => {
  sh.uniforms.uC2 = { value: new THREE.Color(c2) }; sh.uniforms.uC3 = { value: new THREE.Color(c3) };
  sh.vertexShader = "attribute vec2 sw; varying vec3 vDr; varying float vSw;\n" + sh.vertexShader.replace("#include <begin_vertex>", "#include <begin_vertex>\nvDr = position; vSw = sw.x;");
  sh.fragmentShader = DRESS + sh.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
  float h = 0.; { vec3 p = vDr, c = diffuseColor.rgb; float s_ = p.x > 0. ? 1. : -1., sl = dE(vSw - .5), an = atan(p.x, p.z); vec2 r_ = vec2(p.x * s_ - ${(0.137 * 1.078).toFixed(5)}, p.y - .67892); vec3 q = vec3(r_.x * ${Math.cos(rest).toFixed(5)} + r_.y * ${Math.sin(rest).toFixed(5)}, -r_.x * ${Math.sin(rest).toFixed(5)} + r_.y * ${Math.cos(rest).toFixed(5)}, p.z); float qa = atan(q.x, q.z), body_ = 1. - sl;
  c *= 1. - .30 * dL(vSw - .5, .004) * smoothstep(.60, .64, p.y);
  ${code}
  diffuseColor.rgb = c; }`).replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\n" + BUMP("h"));
});
