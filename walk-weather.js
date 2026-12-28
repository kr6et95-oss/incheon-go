// 걸어 보기의 날씨와 하늘 (2026-12-22): sky.js 가 알려 주는 지금 인천의 하늘을 장면에 옮겨요.
//  - 하늘 천장: 맑은 낮·노을·흐림·밤(별과 달), 층구름   - 비·눈: 카메라 둘레에만 내려요(그래픽 장치가 자리를 셈해 가벼워요)
//  - 젖은 바닥과 물웅덩이, 쌓인 눈: 위에서 본 '가장 높은 면' 지도로 지붕 밑·실내는 빼요   - 우산: 미추·내 아바타
// 옛 장면(색만 칠한 모형)의 바닥·벽 결을 그리는 조각(PLAIN_SURFACE)도 여기 있어요.
import * as THREE from "three";

const WHITE = (() => { const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); t.needsUpdate = true; return t; })();
/** 걷기 재질과 나무 재질이 함께 읽는 값 */
const NOISE = (() => {
  const px = new Uint8Array(65536), fr = (v) => v - Math.floor(v); for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { let a = fr(x * .1031), b = fr(y * .1031), c = a; const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33); a += d; b += d; c += d; px[y * 256 + x] = Math.min(255, Math.floor(fr((a + b) * c) * 256)); }
  const t = new THREE.DataTexture(px, 256, 256, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
})();
export const wxUniforms = { uNz: { value: NOISE }, uWet: { value: 0 }, uSnowK: { value: 0 }, uRainK: { value: 0 }, uCover: { value: WHITE }, uCoverBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uSea: { value: new THREE.Vector4(0, 0, 0, 0) } };   // uSea: 가을빛 · 겨울(잎이 짐) · 벚꽃 없음 · 철쭉 없음
// 풀 한 포기: 손바닥만 한 칸마다 다른 쪽으로 누운 짧은 풀잎. 두 방향 빗금만 엇갈리면 멍석처럼 보여서 칸마다 방향을 달리해요. 비탈에서는 비탈면을 따라 그려 길게 늘어지지 않아요
const SMALL = typeof matchMedia === "function" && (matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700);
export const TURF = `
float wxTuft(vec2 p, float c, float s) {
  vec2 q = p / c${SMALL ? " + .5 * (vec2(sin(p.y * 31. + s), sin(p.x * 27. + s * 2.)))" : " + .9 * (vec2(wxNoise(p * 9. + s), wxNoise(p.yx * 9. + s + 5.)) - .5)"}, i = floor(q); float a = wxHash(i + s) * 3.1416, b = wxHash(i + s + 7.); vec2 d = vec2(cos(a), sin(a));
  return wxNoise(vec2(dot(p, d) * 16. + b * 9., dot(p, vec2(-d.y, d.x)) * 76. + b * 31.)) * (.82 + .30 * b);
}
float wxBlade(vec3 q, vec3 n) {
  float top = smoothstep(.52, .78, abs(n.y)), b = 0.; vec2 g = q.xz, e = vec2(abs(n.x) > abs(n.z) ? q.z : q.x, q.y * 1.15);
  if (top > 0.) b += top * max(wxTuft(g, .13, 1.), ${SMALL ? "wxTuft(g + .31, .19, 17.)" : "max(wxTuft(g + .31, .19, 17.), wxTuft(g.yx + .77, .10, 41.) * .96)"});
  if (top < 1.) b += (1. - top) * max(wxTuft(e, .15, 5.), wxTuft(e + .37, .21, 23.));
  return b;
}`;
export const WX_HEAD = `
uniform vec4 uSea; uniform float uWet; uniform float uSnowK; uniform float uRainK; uniform sampler2D uCover; uniform vec4 uCoverBox; float wxTurf = 0.;   // wxTurf: 1 잔디라고 표시한 땅(빛깔을 어림하지 않고 철을 따라요) · -1 이미 철을 입힌 숲 지붕
uniform highp sampler2D uNz;   // 흩뿌린 값 256 × 256(NOISE). 무늬마다 셈하던 것을 그림 한 장에서 읽어요: 셰이더가 짧아져 처음 여는 시간과 그리는 시간이 함께 줄어요
float wxHash(vec2 p) { return texelFetch(uNz, ivec2(floor(p)) & 255, 0).r; }
float wxNoise(vec2 p) { vec2 i = floor(p), f = p - i; return textureLod(uNz, (i + f*f*(3.-2.*f) + .5) * .00390625, 0.).r; }
float wxTop(vec2 uv, float y) { vec4 c = texture2D(uCover, uv); return 1. - smoothstep(.9, 1.7, (c.r * 65280. + c.g * 255.) * .01 - 60. - y); }
float wxOpen(vec3 w) {   // 하늘이 보이는 자리면 1, 지붕·나무 밑이면 0. 지도 칸 넷을 부드럽게 섞어요(칸마다 흩뿌리면 처마 끝과 차양에 네모난 얼룩이 생겨요)
  if (uCoverBox.z <= 0.) return 1.; vec2 uv = (w.xz - uCoverBox.xy) * uCoverBox.zw; if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) return 1.;
  vec2 sz = vec2(textureSize(uCover, 0)), t = uv * sz + (vec2(wxNoise(w.xz * 1.3), wxNoise(w.zx * 1.3 + 9.)) - .5) * .7 - .5, i = floor(t), f = smoothstep(0., 1., t - i); i += .5;
  return mix(mix(wxTop(i / sz, w.y), wxTop((i + vec2(1., 0.)) / sz, w.y), f.x), mix(wxTop((i + vec2(0., 1.)) / sz, w.y), wxTop((i + 1.) / sz, w.y), f.x), f.y); }`;
/** 법선이 정해진 뒤에 끼워요: 젖으면 짙고 매끈하게(웅덩이는 하늘이 비치게), 눈은 하늘을 보는 면에 소복이. water: 물인 곳(0/1) */
export const wxSurface = (water = "0.") => `
if (uSea.x + uSea.y > .01 && ${water} < .5 && wxTurf > -.5) { float gr_ = diffuseColor.g / max(diffuseColor.r, .004), gb_ = diffuseColor.g / max(diffuseColor.b, .004), k_ = smoothstep(.98, 1.10, gr_) * smoothstep(1.22, 1.5, gb_) * (1. - smoothstep(.62, .75, diffuseColor.g)); k_ = max(k_, wxTurf); if (k_ > .01) { float l_ = dot(diffuseColor.rgb, vec3(.33, .55, .12)), u_ = max(smoothstep(.52, .80, (vec4(normal, 0.) * viewMatrix).y), smoothstep(2.0, 2.5, gb_) * smoothstep(1.05, 1.16, gr_) * (1. - smoothstep(3.0, 3.6, gr_))); u_ = max(u_, wxTurf);   // 뒤쪽: 둥근 덩이로 그린 먼 숲은 옆면까지 함께 물들어요
 diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(1.36, 1.06, .58), vec3(1.18, 1.02, .66), wxNoise(vWalkPos.xz * .23 + 5.)) * l_ * .92, k_ * u_ * min(1., uSea.y * .88 + uSea.x * .35) * (.80 + .20 * wxNoise(vWalkPos.xz * .6))); } }   // 가을·겨울 잔디
if (uWet + uSnowK > .001 && ${water} < .5) {
  vec3 wxN = normalize((vec4(normal, 0.) * viewMatrix).xyz); float wxO = wxOpen(vWalkPos), wxB = wxNoise(vWalkPos.xz * .42), wxF = wxNoise(vWalkPos.xz * 3.3), wxU = smoothstep(.45, .9, wxN.y);
  float wxW = uWet * wxO * (1. - uSnowK), wxP = wxW * smoothstep(.93, .99, wxN.y) * smoothstep(.70, .80, wxB * .8 + wxF * .2);
  diffuseColor.rgb *= 1. - wxW * mix(.16, .40, wxU); roughnessFactor = mix(roughnessFactor, mix(.40, .045, wxP), wxW * mix(.35, .92, wxU));
  if (wxP > .02) { vec2 c_ = vWalkPos.xz * 2.2, id_ = floor(c_), f_ = fract(c_) - .5; float h_ = wxHash(id_), t_ = fract(uTime * (.9 + h_ * .5) + h_ * 7.), d_ = length(f_), r_ = sin((d_ - t_ * .5) * 46.) * smoothstep(.10, .0, abs(d_ - t_ * .5)) * (1. - t_) * uRainK; vec3 up_ = normalize(vec3(f_.x * r_ * 1.3, 1., f_.y * r_ * 1.3)); normal = normalize(mix(normal, (viewMatrix * vec4(up_, 0.)).xyz, wxP)); }   // 빗방울 동그라미
  float wxM = max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)), wxQ = wxM - min(diffuseColor.r, min(diffuseColor.g, diffuseColor.b)), wxR = (1. - smoothstep(.10, .20, wxM)) * (1. - smoothstep(.03, .08, wxQ)) * smoothstep(.9, .98, wxN.y);   // wxR: 차가 다녀 눈이 녹은 짙은 찻길
  float wxS = uSnowK * wxO * smoothstep(.34, .66, wxN.y + (wxF - .5) * .16 + (wxB - .5) * .06 - (1. - uSnowK) * .22); wxS *= 1. - wxR * .82; diffuseColor.rgb *= 1. - .30 * wxR * uSnowK * wxO; roughnessFactor = mix(roughnessFactor, .34, wxR * uSnowK * wxO * (1. - wxS));
  float wxG = 1. - smoothstep(.02, .07, max(length(dFdx(vWalkPos)), length(dFdy(vWalkPos)))), wxD = wxNoise(vWalkPos.xz * 1.1 + 3.);   // 눈 표면: 얕은 굴곡과 반짝이는 알갱이
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.86, .88, .91) * (.84 + .10 * wxF + .14 * wxD + .10 * wxG * (wxNoise(vWalkPos.xz * 47.) - .5)) + step(.985, wxHash(floor(vWalkPos.xz * 60.))) * wxG * .25, wxS * .97); roughnessFactor = mix(roughnessFactor, .92, wxS);
  if (wxS > .3 && wxN.y > .8) { vec2 e_ = vec2(.12, 0.); float n0_ = wxNoise(vWalkPos.xz * 1.9), nx_ = wxNoise((vWalkPos.xz + e_.xy) * 1.9) - n0_, nz_ = wxNoise((vWalkPos.xz + e_.yx) * 1.9) - n0_; normal = normalize(normal + (viewMatrix * vec4(-nx_ * 1.1, 0., -nz_ * 1.1, 0.)).xyz * wxS); }
}`;

// 재질 번호로 고르는 땅의 결: 96 자연 바위(세 방향에서 본 얼룩·잔금·이끼라 가파른 면에서도 늘어지지 않아요) · 123 잔디. 옛 장면과 새 동네가 같은 결을 써요
export const GROUND_TONES = `${TURF}
vec3 rockCell(vec2 p) {   // 갈라진 바위 덩이: x 덩이 사이 금까지 거리, y 덩이마다 다른 값, z 덩이 안에서의 기울기
  vec2 i = floor(p), f = fract(p), bo = vec2(0.), bc = vec2(0.); float d1 = 9., d2 = 9.;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)), o = g + .12 + .76 * vec2(wxHash(i + g), wxHash(i + g + 37.)) - f; float d = max(abs(o.x) + .32 * abs(o.y), abs(o.y) + .22 * abs(o.x)); if (d < d1) { d2 = d1; d1 = d; bo = o; bc = i + g; } else if (d < d2) d2 = d; }
  return vec3(d2 - d1, wxHash(bc + 5.), dot(bo, vec2(wxHash(bc + 11.), wxHash(bc + 23.)) - .5));
}
vec3 rockTone(vec3 c, vec3 q, vec3 n, float px) {
  vec2 a = q.xz + q.y * vec2(.71, .53), b = vec2(q.y * 1.3 + q.x * .6, q.z - q.x * .5), u = abs(n.y) > .74 ? q.xz : vec2(abs(n.x) > abs(n.z) ? q.z : q.x, q.y); u.y += u.x * .30;   // 결이 비스듬히 누운 바위
  float big = wxNoise(a * .55 + 3.) * .6 + wxNoise(b * 1.3 + 11.) * .4, near_ = 1. - smoothstep(.015, .06, px), k1 = 1. - smoothstep(.10, .55, px), k2 = 1. - smoothstep(.03, .15, px);
  u += (vec2(wxNoise(u * 1.1), wxNoise(u.yx * 1.1 + 9.)) - .5) * .55; float vein = smoothstep(.22, .62, wxNoise(u * .8 + 33.)); c *= .74 + .40 * big + near_ * ((wxNoise(a * 26.) - .5) * .26 + (wxNoise(b * 43.) - .5) * .18);
  if (k1 > .01) { vec3 r = rockCell(u * vec2(.62, 1.15)); c *= 1. + k1 * ((r.y - .5) * .26 + r.z * .34); c = mix(c, c * vec3(1.10, .98, .84), k1 * step(.72, r.y) * .7); c *= 1. - k1 * (.16 + .32 * vein) * (1. - smoothstep(.0, .055 + px * .5, r.x)); }
  if (k2 > .01) { vec3 r = rockCell(u * vec2(2.3, 4.4) + 50.); c *= 1. + k2 * ((r.y - .5) * .16 + r.z * .22); c *= 1. - k2 * .24 * (1. - vein * .8) * (1. - smoothstep(.0, .09 + px * 2., r.x)); }
  c = mix(c, c * vec3(.80, 1.02, .72), smoothstep(.35, .85, n.y) * smoothstep(.48, .78, wxNoise(q.xz * 1.1 + 8.)) * .7); return c * mix(vec3(1.), vec3(.70, .76, .86), smoothstep(-.1, -.6, n.y));
}
vec3 turfTone(vec3 c, vec3 q, vec3 n, float px) {
  wxTurf = 1.;
  #define TSEE(w) (1. - smoothstep((w) * .34, (w) * 1.15, px))
  vec2 g = q.xz, e = vec2(abs(n.x) > abs(n.z) ? q.z : q.x, q.y); float top = smoothstep(.62, .86, abs(n.y)), fine = 1. - smoothstep(.16, .62, px * 17.), blade = fine > .01 ? wxBlade(q, n) : .7; g += vec2(.6, .8) * q.y * (1. - top);
  float tuft = wxNoise(g * 11. + 3.) * .55 + wxNoise(g.yx * 5.3 + 17.) * .45, clump = wxNoise(g * 2.1 + 5.) * .6 + wxNoise(g.yx * .83 + 29.) * .4, dry = wxNoise(g * .47 + 61.) * .6 + wxNoise(g * 1.9 + 7.) * .4;
  c *= .90 + .20 * clump + fine * (blade - .70) * .85 + TSEE(.16) * (tuft - .5) * .60 + TSEE(.45) * (wxNoise(g * 3.7 + 41.) - .5) * .26;
  c = mix(c, c * vec3(1.30, 1.05, .82), .52 * smoothstep(.44, .84, dry + (tuft - .5) * .22)); return mix(c, c * vec3(.70, .84, .66), .50 * smoothstep(.56, .76, wxNoise(g * .9 + 83.) * .7 + tuft * .3));
}`;
// ── 옛 장면의 바닥·벽 결: 꼭짓점 색으로 재료를 어림해 풀잎·모래·보도블록·아스팔트·벽돌·돌담·나뭇결을 그려요 ──
// 멀어지면 무늬가 한 픽셀보다 작아지기 전에 없애서 어른거리지 않아요.
export const PLAIN_SURFACE = `
float pl_pane = 0.; int pl_t = 255;
#ifdef USE_COLOR_ALPHA
pl_t = int(vColor.a * 255. + .5);
#endif
#ifdef PANE
pl_pane = step(.02, vPane.x);
#endif
float pl_px = max(length(dFdx(vWalkPos)), length(dFdy(vWalkPos))); vec3 pl_n = normalize(cross(dFdx(vWalkPos), dFdy(vWalkPos)));
if (walkWater < .5 && pl_px < 1.6) {   // 한 화소가 1.6 m 를 넘는 먼 곳은 건너뛰어요(가볍게)
  vec3 pl_c = diffuseColor.rgb; vec2 pl_p = vWalkPos.xz;
  float pl_mx = max(pl_c.r, max(pl_c.g, pl_c.b)), pl_mn = min(pl_c.r, min(pl_c.g, pl_c.b)), pl_s = (pl_mx - pl_mn) / max(pl_mx, .001);
  #define PLSEE(w) (1. - smoothstep((w) * .35, (w) * 1.1, pl_px))
  float pl_big = wxNoise(pl_p * .11) * .6 + wxNoise(pl_p * .47 + 9.) * .4; bool pl_up = abs(pl_n.y) > .72 || (abs(pl_n.y) > .40 && pl_s > .30 && pl_c.g > pl_c.b * 1.3 && pl_c.r < pl_c.g * 1.35); vec2 pl_w = vec2(abs(pl_n.x) > abs(pl_n.z) ? vWalkPos.z : vWalkPos.x, vWalkPos.y);
  if (pl_t == 96) pl_c = rockTone(pl_c, vWalkPos, pl_n * sign(dot(pl_n, cameraPosition - vWalkPos)), pl_px); else if (pl_t == 123) pl_c = turfTone(pl_c, vWalkPos, abs(pl_n.y) * vec3(0., 1., 0.) + vec3(pl_n.x, 0., pl_n.z), pl_px);
  else if (pl_t == 117 || pl_t == 110) {   // 나무 널: 117 가로결 · 110 세로결
    vec2 q_ = pl_up ? pl_p : pl_w; if (pl_t == 110) q_ = q_.yx; float bd = q_.y / .15, id = floor(bd), e_ = min(fract(bd), 1. - fract(bd)) * .15, gr = wxNoise(vec2(q_.x * 2.1 + id * 7.3, q_.y * 46.));
    pl_c *= .92 + .16 * wxHash(vec2(id, 3.)) + PLSEE(.03) * (gr - .5) * .34 + PLSEE(.12) * (wxNoise(vec2(q_.x * .7 + id, q_.y * 9.)) - .5) * .18; pl_c *= 1. - .42 * PLSEE(.12) * (1. - smoothstep(.003, .009 + pl_px, e_));
  }
  else if (pl_t == 98) pl_c *= .93 + .10 * pl_big + PLSEE(.03) * ((wxNoise(pl_p * 58.) - .5) * .38 + step(.95, wxHash(floor(pl_p * 46.))) * .16);   // 98: 빛깔을 입힌 아스팔트(자전거 길)
  else if (pl_t == 97) {   // 97: 물 빠진 갯벌 — 물골, 잔물결 자국, 게 구멍, 젖어 번들거리는 자리
    vec2 q = pl_p + 1.6 * (vec2(wxNoise(pl_p * .23), wxNoise(pl_p.yx * .23 + 9.)) - .5); float r1 = abs(wxNoise(vec2(q.x * .62, q.y * .17) + 5.) - .5), r2 = abs(wxNoise(vec2(q.x * 1.7, q.y * .5) + 31.) - .5), wet = smoothstep(.46, .74, wxNoise(pl_p * vec2(.31, .16) + 17.));
    pl_c *= .82 + .34 * pl_big + PLSEE(.10) * (wxNoise(q * vec2(4.2, 11.)) - .5) * .30 + PLSEE(.04) * (wxNoise(pl_p * 27.) - .5) * .20; pl_c *= 1. - .40 * PLSEE(.5) * (1. - smoothstep(.0, .075, r1)) - .22 * PLSEE(.2) * (1. - smoothstep(.0, .06, r2));
    pl_c *= 1. - .5 * PLSEE(.05) * step(.965, wxHash(floor(pl_p * 5.) + 3.)) * (1. - smoothstep(.05, .10, length(fract(pl_p * 5.) - .5) * .4)); pl_c = mix(pl_c, pl_c * vec3(.74, .84, .96) + vec3(.018, .024, .030), wet * .75);
  }
  else if (pl_t == 109) {   // 109: 돌로 쌓은 호안 — 줄지어 놓은 돌과 물때
    vec2 g = vec2(pl_p.x, pl_p.y * 1.0) / vec2(.92, .56); g.x += mod(floor(g.y), 2.) * .5 + (wxHash(vec2(floor(g.y), 7.)) - .5) * .3; vec2 id = floor(g), f = abs(fract(g) - .5); float h = wxHash(id), gap = max(smoothstep(.462, .49, f.x), smoothstep(.435, .48, f.y)), k = PLSEE(.32), al = smoothstep(uWaterY + 1.5, uWaterY + .35, vWalkPos.y);
    pl_c *= (.88 + .20 * pl_big) * (1. + k * (h - .5) * .34) * (1. - k * gap * .46) * (1. + PLSEE(.05) * (wxNoise(pl_p * 23.) - .5) * .30); pl_c = mix(pl_c, pl_c * vec3(.62, .70, .56), al * (.55 + .45 * wxNoise(pl_p * 1.3)));
  }
  else if (pl_t == 116) pl_c *= .97 + .06 * pl_big;   // 116: 칠한 판·천장처럼 무늬 없이 매끈한 면
  else if (abs(pl_n.y) > .72 && dot(pl_n, cameraPosition - vWalkPos) * pl_n.y < 0.) {   // 올려다본 면(천장·처마 밑): 보도블록 줄눈 대신, 밝은 천장은 네모 판 이음매만 가늘게
    vec2 g = pl_p / vec2(1.2, .6), f = abs(fract(g) - .5) * vec2(1.2, .6); float w_ = .004 + pl_px * .5, k = PLSEE(.35) * (1. - smoothstep(.22, .34, pl_s)) * smoothstep(.16, .30, pl_mx), gap = max(smoothstep(.6 - w_ - .003, .6 - w_ * .4, f.x), smoothstep(.3 - w_ - .003, .3 - w_ * .4, f.y));
    pl_c *= (.96 + .07 * pl_big) * (1. - .16 * k * gap) * (1. + PLSEE(.03) * (wxNoise(pl_p * 41.) - .5) * .06);
  }
  else if (pl_up) {
    if (pl_c.g > pl_c.r * 1.06 && pl_c.g > pl_c.b * 1.22) {   // 풀밭: 풀잎 획 + 포기 얼룩 + 마른 자리. 짙은 숲 바닥은 떨기나무와 그늘이 뭉글뭉글 — 둘 사이는 부드럽게 이어요
      float wood_ = smoothstep(1.18, 1.42, pl_c.g / max(pl_c.r, .001)) * smoothstep(1.2, 1.4, pl_c.g / max(pl_c.b, .001)) * (1. - smoothstep(.17, .23, pl_c.g)); vec3 base_ = pl_c;
      pl_p += vec2(.6, .8) * vWalkPos.y * (1. - smoothstep(.62, .9, abs(pl_n.y))); float tuft = wxNoise(pl_p * 8. + 3.), clump = wxNoise(pl_p * 1.7 + 5.), dry = wxNoise(pl_p * .5 + 61.), blade = PLSEE(.09) > .01 ? wxBlade(vWalkPos, pl_n) : .68;
      pl_c *= .84 + .30 * clump + PLSEE(.09) * (blade - .66) * .9 + PLSEE(.2) * (tuft - .5) * .5; pl_c = mix(pl_c, pl_c * vec3(1.36, 1.06, .74), .55 * smoothstep(.55, .78, dry)); pl_c = mix(pl_c, pl_c * vec3(.68, .84, .66), .45 * smoothstep(.58, .8, clump * .7 + tuft * .3));
      if (wood_ > .01) { float a_ = wxNoise(pl_p * .34 + 4. * wxNoise(pl_p * .09)), b_ = wxNoise(pl_p * 1.1 + 13.), k = PLSEE(2.4); base_ *= mix(1., .48 + 1.05 * smoothstep(.22, .78, a_ * .66 + b_ * .34), k) * (1. + PLSEE(.25) * (wxNoise(pl_p * 6.) - .5) * .5) * (1. + PLSEE(.09) * (blade - .62) * .55); base_ = mix(base_, base_ * vec3(1.35, 1.12, .7), .5 * smoothstep(.5, .75, wxNoise(pl_p * .06 + 31.))); pl_c = mix(pl_c, base_, wood_); }
    } else if ((pl_s < .09 && pl_mx < .30) || (pl_s < .26 && pl_c.b >= pl_c.r && pl_mx < .38)) {   // 아스팔트: 고운 돌 알갱이 + 넓은 얼룩 + 가는 금
      pl_c *= .90 + .20 * pl_big + PLSEE(.03) * ((wxNoise(pl_p * 58.) - .5) * .55 + (step(.93, wxHash(floor(pl_p * 46.))) * .42)); float cr = abs(wxNoise(pl_p * .7 + 31.) - .5); pl_c *= 1. - .22 * PLSEE(.08) * (1. - smoothstep(.0, .008, cr)) * step(.55, wxNoise(pl_p * .13));
    #ifdef HALL
    } else if (pl_s < .34) {   // 실내: 매끈하게 닦은 큰 화강석 판
      vec2 g = pl_p / 1.2, id = floor(g), f = abs(fract(g) - .5); float h = wxHash(id), w_ = max(.004, pl_px * .7), k = PLSEE(.5), gap = max(smoothstep(.5 - w_ - .003, .5 - w_ * .3, f.x), smoothstep(.5 - w_ - .003, .5 - w_ * .3, f.y));
      pl_c *= (.95 + .08 * h) * (1. - k * gap * .30) * (1. + PLSEE(.012) * (wxNoise(pl_p * 160.) - .5) * .34 + PLSEE(.03) * (wxNoise(pl_p * 62. + 7.) - .5) * .16); plGloss = 1. - gap;
    #endif
    } else if (pl_s < .36) {   // 회색·미색 바닥: 어긋나게 놓은 보도블록
      vec2 g = pl_p / vec2(.60, .30); g.x += mod(floor(g.y), 2.) * .5; vec2 id = floor(g), f = abs(fract(g) - .5); float h = wxHash(id), gap = max(smoothstep(.476, .492, f.x), smoothstep(.452, .484, f.y)), k = PLSEE(.22);
      pl_c *= (.93 + .14 * pl_big) * (1. + k * (h - .5) * .16) * (1. - k * gap * .30) * (1. + PLSEE(.03) * (wxNoise(pl_p * 52.) - .5) * .22);
    } else if (pl_c.r > pl_c.g && pl_c.g > pl_c.b) {   // 흙길·모래: 자갈 + 발자국 얼룩
      pl_c *= .86 + .28 * pl_big + PLSEE(.04) * (wxNoise(pl_p * 34.) - .5) * .34 + PLSEE(.12) * (wxNoise(pl_p * 6.) - .5) * .22; float pb = step(.955, wxHash(floor(pl_p * 15.))) * (1. - smoothstep(.18, .30, length(fract(pl_p * 15.) - .5))); pl_c = mix(pl_c, pl_c * 1.5 + .03, pb * PLSEE(.05) * .7);
    } else if (pl_c.b * 1.35 > max(pl_c.r, pl_c.g) || pl_c.r > pl_c.g * 1.35 || pl_mx > .62) pl_c *= .95 + .10 * pl_big;   // 칠한 바닥·철판: 거의 그대로
    else {   // 풀과 흙 사이: 듬성듬성한 풀, 드러난 흙
      float tuft = wxNoise(pl_p * 8. + 3.), clump = wxNoise(pl_p * 1.7 + 5.), blade = PLSEE(.09) > .01 ? wxTuft(pl_p, .15, 3.) : .6; pl_c *= .86 + .28 * clump + PLSEE(.09) * (blade - .6) * .5 + PLSEE(.2) * (tuft - .5) * .4 + PLSEE(.04) * (wxNoise(pl_p * 34.) - .5) * .24; pl_c = mix(pl_c, pl_c * vec3(.78, 1.02, .66), .6 * smoothstep(.5, .75, clump * .6 + tuft * .4));
    }
  } else if (abs(pl_n.y) < .5 && pl_pane < .5) {
    float str = wxNoise(vec2(pl_w.x * 2.3, pl_w.y * .22)), fine = wxNoise(pl_w * 31.);
    if (pl_s > .42 && pl_s < .82 && pl_mx < .55 && pl_c.r > pl_c.g * 1.55 && pl_c.g < pl_c.b * 2.1 && pl_c.g > pl_c.b * .95) {   // 붉은 벽돌
      vec2 g = pl_w / vec2(.23, .078); g.x += mod(floor(g.y), 2.) * .5; vec2 id = floor(g), f = abs(fract(g) - .5); float h = wxHash(id), mo = max(smoothstep(.455, .485, f.x), smoothstep(.40, .46, f.y)), k = PLSEE(.075);
      pl_c *= 1. + k * (h - .5) * .5; pl_c = mix(pl_c, vec3(.52, .47, .42) * (.5 + pl_mx), mo * k * .62); pl_c *= .92 + .16 * str;
    #ifndef HALL
    } else if (pl_s < .16 && pl_mx < .52) {   // 돌담·콘크리트: 큰 판 이음매와 물때
      vec2 g = pl_w / vec2(1.2, .6); g.x += mod(floor(g.y), 2.) * .5; vec2 id = floor(g), f = abs(fract(g) - .5); float mo = max(smoothstep(.488, .497, f.x), smoothstep(.476, .492, f.y)), k = PLSEE(.12);
      pl_c *= (.90 + .20 * str) * (1. + k * (wxHash(id) - .5) * .14) * (1. - k * mo * .28) * (1. + PLSEE(.04) * (fine - .5) * .20);
    #endif
    } else if (pl_c.r > pl_c.g && pl_c.g > pl_c.b && pl_s > .35 && pl_mx < .42) {   // 나무 기둥·널
      pl_c *= 1. + PLSEE(.05) * (wxNoise(vec2(pl_w.x * 46., pl_w.y * 2.6)) - .5) * .48; pl_c *= .94 + .12 * str;
    } else pl_c *= (.95 + .10 * str) * (1. + PLSEE(.04) * (fine - .5) * .10);   // 회벽·페인트
  }
  diffuseColor.rgb = mix(pl_c, diffuseColor.rgb, smoothstep(.8, 1.6, pl_px));
}`;

/** 하늘 천장의 재질: 색은 sky.js 가 준 낮빛으로 그리고, 밤빛(material.color)은 지금까지처럼 밖에서 곱해요 */
export const skyUniforms = { uZen: { value: new THREE.Color(0x4a8fe0) }, uHor: { value: new THREE.Color(0xcfe2f0) }, uGnd: { value: new THREE.Color(0x6d7166) }, uSunAt: { value: new THREE.Vector3(0, 1, 0) }, uGold: { value: 0 }, uOver: { value: 0 }, uStar: { value: 0 }, uMoonAt: { value: new THREE.Vector3(0, .6, -.8).normalize() }, uMoon: { value: .3 }, uSunDisc: { value: 1 }, uFlash: { value: 0 }, uCov: { value: .25 }, uSkyT: { value: 0 } };
export function skyMaterial({ puff = 0 } = {}) {   // puff 1: 뭉게구름을 하늘 그림에 함께 그려요(3D 구름이 없는 역 앞 거리)
  const m = new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, depthWrite: false });
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, skyUniforms, { uPuff: { value: puff } });
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vDir;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvDir = position;").replace("#include <project_vertex>", "#include <project_vertex>\ngl_Position.z = gl_Position.w;");   // 언제나 가장 먼 깊이: 맨 나중에 그려도 먼 산과 바다를 덮지 않아요
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>
varying vec3 vDir; uniform vec3 uZen, uHor, uGnd, uSunAt, uMoonAt; uniform float uGold, uOver, uStar, uMoon, uSunDisc, uFlash, uSkyT, uPuff, uCov;
float skH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float skN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(skH(i), skH(i+vec2(1.,0.)), f.x), mix(skH(i+vec2(0.,1.)), skH(i+vec2(1.,1.)), f.x), f.y); }`)
      .replace("#include <color_fragment>", `vec3 d_ = normalize(vDir); float y_ = d_.y, up_ = max(y_, 0.);
vec3 sky_ = y_ >= 0. ? mix(uHor, uZen, pow(up_, .6)) : mix(uHor, uGnd, min(1., -y_ * 4.));
float sd_ = max(dot(d_, uSunAt), 0.); sky_ += (vec3(1.0, .42, .12) * pow(sd_, 5.) * .55 + vec3(1.0, .62, .25) * pow(sd_, 40.) * .8) * uGold * (1. - uOver * .8) * smoothstep(-.12, .05, y_);
sky_ += vec3(1.0, .95, .82) * (pow(sd_, 900.) * 6. + pow(sd_, 60.) * .16) * uSunDisc;
if (uOver > .01 && y_ > .01) { vec2 q_ = d_.xz / (y_ + .16) * 1.15 + uSkyT * vec2(.010, .004); float n_ = skN(q_) * .5 + skN(q_ * 2.3 + 4.) * .3 + skN(q_ * 5.1 + 9.) * .2; sky_ *= 1. + (n_ - .5) * .42 * uOver * smoothstep(.01, .22, y_); }   // 층구름 결
if (uPuff > .5 && uOver < .9 && y_ > .03) { vec2 q_ = d_.xz / (y_ + .22) * 1.5 + uSkyT * vec2(.006, .002); float n_ = skN(q_) * .52 + skN(q_ * 2.1 + 3.) * .27 + skN(q_ * 4.4 + 8.) * .14 + skN(q_ * 9. + 2.) * .07, e_ = mix(.70, .34, uCov), c_ = smoothstep(e_, e_ + .20, n_) * smoothstep(.03, .16, y_) * (1. - uOver); sky_ = mix(sky_, mix(uHor * .92, vec3(1.02, 1.0, .98), smoothstep(e_, e_ + .32, n_)) * mix(vec3(1.), vec3(1.05, .80, .66), uGold), c_ * .92); }   // 뭉게구름
diffuseColor.rgb *= sky_;
if (uStar > .01 && y_ > .02) {   // 별과 달
  vec2 s_ = vec2(atan(d_.z, d_.x) * 57., asin(y_) * 57.); vec2 c_ = floor(s_ * .62), f_ = fract(s_ * .62) - .5; float h_ = skH(c_), tw_ = .7 + .3 * sin(uSkyT * 2. + h_ * 60.); vec2 o_ = (vec2(skH(c_ + 3.), skH(c_ + 8.)) - .5) * .7;
  diffuseColor.rgb += vec3(.85, .92, 1.) * step(.86, h_) * smoothstep(.10, .0, length((f_ - o_) * vec2(cos(asin(y_)), 1.))) * tw_ * (.35 + h_ * .8) * uStar * smoothstep(.02, .25, y_);
  vec3 ax_ = normalize(cross(uMoonAt, vec3(0., 1., 0.))), ay_ = cross(ax_, uMoonAt); vec2 m_ = vec2(dot(d_, ax_), dot(d_, ay_)) / .030; float r_ = length(m_);
  if (dot(d_, uMoonAt) > 0. && r_ < 9.) { float disc_ = 1. - smoothstep(.94, 1.02, r_), z_ = sqrt(max(0., 1. - r_ * r_)), a_ = uMoon * 6.28318, lit_ = smoothstep(-.06, .10, dot(vec3(m_, z_), vec3(sin(a_), 0., -cos(a_)))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.25, 1.2, 1.02) * (.86 + .2 * skN(m_ * 3.2 + 5.)) * lit_ + diffuseColor.rgb * (1. - lit_), disc_ * uStar); diffuseColor.rgb += vec3(.5, .56, .72) * exp(-r_ * .75) * .22 * uStar * (1. - disc_) * (.25 + .75 * sin(uMoon * 3.14159)); }
}
diffuseColor.rgb += vec3(.75, .82, 1.) * uFlash;`); };
  m.customProgramCacheKey = () => "walk-sky"; return m;
}

// ── 비와 눈 ──
const BOX = new THREE.Vector3(34, 20, 34);
function makeRain(low) {
  const N = low ? 700 : 1500, P = new Float32Array(N * 6), E = new Float32Array(N * 2), S = new Float32Array(N * 2); let s = 5; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < N; i++) { const x = r() * BOX.x, y = r() * BOX.y, z = r() * BOX.z, v = r(); for (const e of [0, 1]) { P.set([x, y, z], i * 6 + e * 3); E[i * 2 + e] = e; S[i * 2 + e] = v; } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("e", new THREE.BufferAttribute(E, 1)); g.setAttribute("s", new THREE.BufferAttribute(S, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uBox: { value: BOX }, uWindV: { value: new THREE.Vector3() }, uC: { value: new THREE.Color(0xdde8f4) }, uK: { value: 0 }, uHole: { value: 0 } },
    vertexShader: `attribute float e, s; uniform float uT, uK, uHole; uniform vec3 uBox, uWindV; varying float vA; void main() { vec3 vel = vec3(uWindV.x, -(11. + s * 4.), uWindV.z); vec3 q = mod(position + vel * uT - cameraPosition, uBox) - uBox * .5; float far = length(q.xz); q -= vel * e * (.030 + s * .016);
      vA = (.16 + .32 * s) * (1. - smoothstep(11., 17., far)) * smoothstep(uHole, uHole + 1.6, far + .2) * step(fract(s * 37.), uK) * (1. - e * .75); gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + q, 1.); }`,
    fragmentShader: "uniform vec3 uC; varying float vA; void main() { if (vA < .01) discard; gl_FragColor = vec4(uC, vA); }" });
  const o = new THREE.LineSegments(g, m); o.frustumCulled = false; o.renderOrder = 8; return o;
}
function makeSnow(low) {
  const N = low ? 900 : 2200, P = new Float32Array(N * 3), S = new Float32Array(N); let s = 11; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647); for (let i = 0; i < N; i++) { P.set([r() * BOX.x, r() * BOX.y, r() * BOX.z], i * 3); S[i] = r(); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(P, 3)); g.setAttribute("s", new THREE.BufferAttribute(S, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uBox: { value: BOX }, uWindV: { value: new THREE.Vector3() }, uC: { value: new THREE.Color(0xffffff) }, uK: { value: 0 }, uHole: { value: 0 }, uPx: { value: 1 } },
    vertexShader: `attribute float s; uniform float uT, uK, uHole, uPx; uniform vec3 uBox, uWindV; varying float vA; void main() { vec3 vel = vec3(uWindV.x * .8, -(.9 + s * .8), uWindV.z * .8); vec3 p = position + vel * uT + vec3(sin(uT * (.6 + s) + s * 40.), 0., cos(uT * (.5 + s) + s * 70.)) * .55; vec3 q = mod(p - cameraPosition, uBox) - uBox * .5; float far = length(q);
      vA = (1. - smoothstep(12., 17., length(q.xz))) * smoothstep(uHole + .4, uHole + 2., far) * step(fract(s * 37.), uK); vec4 v = viewMatrix * vec4(cameraPosition + q, 1.); gl_Position = projectionMatrix * v; gl_PointSize = clamp((.055 + s * .05) * uPx / max(.6, -v.z), 1.2, 16.); }`,
    fragmentShader: "uniform vec3 uC; varying float vA; void main() { float d = length(gl_PointCoord - .5); if (d > .5 || vA < .01) discard; gl_FragColor = vec4(uC, vA * smoothstep(.5, .18, d) * .92); }" });
  const o = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 8; return o;
}
/** 바닥에 튀는 빗방울: 대원 둘레의 하늘이 트인 땅에 작은 왕관 물방울 */
function makeSplashes(low) {
  const n = low ? 40 : 90, geo = new THREE.PlaneGeometry(.16, .09); geo.translate(0, .045, 0); const c = document.createElement("canvas"); c.width = 64; c.height = 36; const g = c.getContext("2d"); g.strokeStyle = "#fff"; g.lineCap = "round"; g.lineWidth = 2; for (const [x, h] of [[-20, 10], [-11, 20], [0, 27], [11, 20], [20, 10]]) { g.beginPath(); g.moveTo(32 + x * .35, 34); g.quadraticCurveTo(32 + x * .7, 34 - h, 32 + x, 34 - h); g.stroke(); }
  const im = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, opacity: .5, side: THREE.DoubleSide }), n); im.frustumCulled = false; im.renderOrder = 3; im.userData = { at: Array.from({ length: n }, () => ({ t: Math.random(), x: 0, y: -99, z: 0 })) }; return im;
}
/** 옛 장면의 창유리: 창 하나하나를 따로 알아보고(이어진 삼각형 무리) pane 자리에 저마다 다른 값을 적어 둬요(0 = 창이 아님). 밤에 어떤 창은 켜지고 어떤 창은 꺼져요 */
export function litPanes(mesh) {
  const g = mesh.geometry, P = g.attributes.position, I = g.index; if (!I || !P) return; if (!g.attributes.pane) g.setAttribute("pane", new THREE.BufferAttribute(new Uint8Array(P.count), 1, true)); const C = g.attributes.pane;
  const up = new Int32Array(P.count).map((_, i) => i), find = (a) => { while (up[a] !== a) { up[a] = up[up[a]]; a = up[a]; } return a; }, key = new Map(), v = new THREE.Vector3(), box = new Map();
  for (const i of new Set(I.array)) { const k = `${P.getX(i)},${P.getY(i)},${P.getZ(i)}`, j = key.get(k); if (j === undefined) key.set(k, i); else up[find(i)] = find(j); }
  for (let t = 0; t < I.count; t += 3) { const a = find(I.getX(t)); up[find(I.getX(t + 1))] = a; up[find(I.getX(t + 2))] = find(a); }
  for (const i of key.values()) { const r = find(i); let b = box.get(r); if (!b) box.set(r, b = new THREE.Box3()); b.expandByPoint(v.fromBufferAttribute(P, i).applyMatrix4(mesh.matrixWorld)); }
  const tag = new Map(), s = new THREE.Vector3(), c = new THREE.Vector3(); for (const [r, b] of box) { b.getSize(s); b.getCenter(c); const w = Math.hypot(s.x, s.z), ok = s.y > .55 && s.y < 6 && w > .4 && w < 14, h = Math.abs(Math.sin(c.x * 12.9 + c.y * 78.2 + c.z * 37.7) * 43758.5) % 1; tag.set(r, ok ? Math.round(8 + h * 240) : 0); }
  for (const i of new Set(I.array)) C.array[i] = tag.get(find(i)) || 0; C.needsUpdate = true;
}
/** 옛 장면의 가로등 자리: 등불 유리 색(연노랑)인 꼭짓점을 모아요 → [[x, y, z], …] */
export function findLamps(root) {
  const cell = new Map(), v = new THREE.Vector3(); root.updateMatrixWorld(true);
  root.traverse((o) => { if (!o.isMesh || /-people-/.test((o.name || "") + (o.parent?.name || ""))) return; const P = o.geometry.attributes.position, C = o.geometry.attributes.color; if (!C) return;
    for (let i = 0; i < P.count; i++) { const r = C.getX(i); if (r < .42) continue; const g = C.getY(i) / r, b = C.getZ(i) / r; if (g < .82 || g > .97 || b < .27 || b > .6) continue; v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); const k = `${Math.round(v.x / 1.6)},${Math.round(v.z / 1.6)}`, q = cell.get(k); if (q) { q[0] += v.x; q[1] += v.y; q[2] += v.z; q[3]++; q[4] = Math.min(q[4], v.y); q[5] = Math.max(q[5], v.y); } else cell.set(k, [v.x, v.y, v.z, 1, v.y, v.y]); } });
  const out = []; for (const q of cell.values()) { const p = [q[0] / q[3], q[1] / q[3], q[2] / q[3]]; if (q[5] - q[4] < 1.6 && !out.some((o) => Math.hypot(o[0] - p[0], o[2] - p[2]) < 2.2)) out.push(p); } return out;
}
/** 가로등 불빛: 바닥에 번지는 빛 웅덩이와 등 둘레의 빛무리 */
export function makeLampGlow(list, grid, max = 160) {
  const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [s, a] of [[0, 1], [.18, .72], [.42, .30], [.72, .07], [1, 0]]) gr.addColorStop(s, `rgba(255,255,255,${a})`); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); const map = new THREE.CanvasTexture(c);
  const L = list.map(([a, b, d]) => { const y = grid?.floorNear?.(a, d, b - 3) ?? grid?.dropAt?.(a, d, b); return [a, b, d, y]; }).filter((q) => q[3] != null && q[1] - q[3] > 1.8 && q[1] - q[3] < 9).slice(0, max), g = new THREE.Group(); g.visible = false; if (!L.length) return g;
  const geo = new THREE.PlaneGeometry(1, 1); geo.rotateX(-Math.PI / 2); const m = new THREE.MeshBasicMaterial({ map, color: 0xffc678, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 });
  const im = new THREE.InstancedMesh(geo, m, L.length), d = new THREE.Object3D(); L.forEach(([a, b, e, y], i) => { d.position.set(a, y + .05, e); const r = 7.5 + (b - y) * 1.1; d.scale.set(r, 1, r); d.updateMatrix(); im.setMatrixAt(i, d.matrix); }); im.renderOrder = 2; im.computeBoundingSphere(); g.add(im);
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.Float32BufferAttribute(L.flatMap((q) => q.slice(0, 3)), 3)); const pts = new THREE.Points(pg, new THREE.PointsMaterial({ map, color: 0xffd89a, size: 2.6, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: true })); pts.renderOrder = 3; g.add(pts);
  g.userData = { count: L.length, set: (k) => { g.visible = k > .02; m.opacity = k * .72; pts.material.opacity = k * .8; }, free: () => { im.dispose(); geo.dispose(); m.dispose(); pg.dispose(); pts.material.dispose(); map.dispose(); } }; return g;
}
/** 우산: 살 여덟에 걸린 얇은 천 + 손잡이. 원점은 손잡이 끝 */
export function makeUmbrella(color = 0xf2b52c, r = .62) {
  const g = new THREE.Group(), P = [], C = [], base = new THREE.Color(color), light = base.clone().lerp(new THREE.Color(0xffffff), .28), I = [], K = 16, R = 6;
  for (let j = 0; j <= R; j++) for (let i = 0; i <= K; i++) { const u = j / R, a = (i / K) * Math.PI * 2, dip = i % 2 ? .035 * u * u : 0, rr = r * Math.sin(u * 1.18) / Math.sin(1.18) * (i % 2 ? .965 : 1); P.push(Math.cos(a) * rr, .30 * r * (Math.cos(u * 1.42) - 1) * 1.55 - dip * r, Math.sin(a) * rr); const c = (Math.floor(i / 2) % 2 ? light : base); C.push(c.r, c.g, c.b); }
  for (let j = 0; j < R; j++) for (let i = 0; i < K; i++) { const a = j * (K + 1) + i, b = a + 1, c = a + K + 1, d = c + 1; I.push(a, b, c, b, d, c); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); geo.setIndex(I); geo.computeVertexNormals();
  const top = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide })); top.position.y = r * 1.62; top.castShadow = true; g.add(top); const steel = new THREE.MeshStandardMaterial({ color: 0x59636b, roughness: .4, metalness: .5 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(.011, .011, r * 1.7, 6), steel); pole.position.y = r * .85; g.add(pole); const tip = new THREE.Mesh(new THREE.ConeGeometry(.014, .07, 6), steel); tip.position.y = r * 1.66; g.add(tip); return g;
}

/** 걸어 보기가 켜질 때 한 번 만들어요. 돌려주는 것: { set(하늘), tick(dt, …), cover(걸을 곳 지도), k } */
export function createWeather({ scene, low, uniforms }) {
  const rain = makeRain(low), snow = makeSnow(low), splash = makeSplashes(low), dummy = new THREE.Object3D(), k = { sun: 1, amb: 1, fog: 0, over: 0, gold: 0, sunC: new THREE.Color(0xfff0d6), haze: new THREE.Color(0xc9dbe6), sunAt: null, live: false }; for (const o of [rain, snow, splash]) { o.visible = false; scene.add(o); }
  let S = null, indoor = false, grid = null, dirty = false, manual = false, dark = 0, flash = 0, nextFlash = 4, hole = 0, holeAt = 0;
  const dir = (az, alt) => { const a = az * Math.PI / 180, h = alt * Math.PI / 180; return new THREE.Vector3(Math.sin(a) * Math.cos(h), Math.sin(h), -Math.cos(a) * Math.cos(h)); };
  return {
    k, get sky() { return S; },
    cover(g) { grid = g; dirty = true; },   // 장면이 바뀌었어요
    bake() {   // '가장 높은 면' 지도를 한 장 만들어요(지붕 밑에는 비·눈이 닿지 않게). 젖거나 눈이 올 때만
      dirty = false; const g = grid, T = g?.topMap?.(low ? 512 : 1024); wxUniforms.uCover.value !== WHITE && wxUniforms.uCover.value.dispose(); if (!T) { wxUniforms.uCover.value = WHITE; wxUniforms.uCoverBox.value.set(0, 0, 0, 0); return; }
      const t = new THREE.DataTexture(T.px, T.w, T.h, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.NearestFilter; t.needsUpdate = true; wxUniforms.uCover.value = t; wxUniforms.uCoverBox.value.set(T.x0, T.z0, 1 / T.sx, 1 / T.sz);
    },
    set(s, inside) { S = s; indoor = inside; const out = inside ? 0 : 1, u = skyUniforms; k.live = true;
      u.uZen.value.setHex(s.dayZenith); u.uHor.value.setHex(s.dayHorizon); u.uOver.value = s.over; u.uCov.value = Math.min(.9, s.cover); u.uSunAt.value.copy(dir(s.az, s.alt)); u.uMoon.value = s.moon;
      this.night(dark, manual);
      if (dirty && out && (s.wet > 0 || s.white > 0)) this.bake(); wxUniforms.uWet.value = out * s.wet; wxUniforms.uSnowK.value = out * s.white; wxUniforms.uRainK.value = out * s.rain; { const q = s.season; wxUniforms.uSea.value.set(q ? q.autumn : 0, q ? q.winter : 0, q ? q.noBlossom : 0, q ? q.noAzalea : 0); } k.sun = inside ? 1 : s.sunK; k.amb = inside ? 1 : s.ambK; k.fog = out * Math.max(s.fog, s.snow * .55, s.rain * .32, s.dust * .4); k.over = out * s.over; k.gold = out * s.gold; k.sunC.setHex(s.daySun); k.haze.setHex(s.dayFog); k.wind = s.wind; k.sunAt = !inside && s.alt < 26 && s.alt > -4 ? { d: dir(s.az, Math.max(13, s.alt)), k: Math.min(1, (26 - s.alt) / 12) } : null;
      rain.visible = out * s.rain > .04; splash.visible = rain.visible; snow.visible = out * s.snow > .04; const a = (s.windDir + 180) * Math.PI / 180, v = Math.min(9, s.wind) * .55; for (const o of [rain, snow]) o.material.uniforms.uWindV.value.set(Math.sin(a) * v, 0, -Math.cos(a) * v); rain.material.uniforms.uK.value = .3 + s.rain * .7; snow.material.uniforms.uK.value = .3 + s.snow * .7;
    },
    /** 밤낮은 단추로도 바뀌어요. hand: 사람이 고른 밤낮인지(그때는 노을 없이) */
    night(k_, hand) { dark = k_; manual = hand; if (!S) return; const u = skyUniforms; u.uStar.value = Math.max(0, k_ - .35) / .65 * (1 - S.over); u.uSunDisc.value = (1 - k_) * Math.max(0, 1 - S.over * 1.25) * (1 - S.fog); u.uGold.value = hand ? 0 : S.gold; const up = S.moonAt.alt; u.uMoonAt.value.copy(hand && up < 14 ? dir(150, 38) : dir(S.moonAt.az, up)); },
    tick(dt, t, me, h, camera, height, night, calm) {
      skyUniforms.uSkyT.value = calm ? 0 : t; if (!S) return; const wetNow = rain.visible || snow.visible;
      if (wetNow && t > holeAt) { holeAt = t + .5; const c = grid?.ceilingAbove?.(me.x, me.z, h), cam = grid?.camBlocked?.(camera.position.x, camera.position.z, camera.position.y); hole = c != null && c - h < 14 ? 9 : cam ? 4 : 0; }   // 지붕 밑에 서 있으면 둘레의 비를 걷어요
      for (const o of [rain, snow]) if (o.visible) { const u = o.material.uniforms; u.uT.value = t % 4000; u.uHole.value += (hole - u.uHole.value) * Math.min(1, dt * 3); if (u.uPx) u.uPx.value = height; u.uC.value.setHex(o === rain ? 0xdde8f4 : 0xffffff).multiplyScalar(1 - .55 * night); }
      if (splash.visible) { for (const [i, q] of splash.userData.at.entries()) { q.t += dt * 3.6; if (q.t > 1) { q.t = Math.random() * .3; const a = Math.random() * 6.28, r = 1 + Math.sqrt(Math.random()) * 11; q.x = me.x + Math.cos(a) * r; q.z = me.z + Math.sin(a) * r; const y = grid?.floorNear?.(q.x, q.z, h); q.y = y == null || grid.ceilingAbove?.(q.x, q.z, y) != null || Math.random() > .35 + S.rain * .65 ? -99 : y; } const s = Math.sin(q.t * Math.PI); dummy.position.set(q.x, q.y + .01, q.z); dummy.rotation.y = Math.atan2(camera.position.x - q.x, camera.position.z - q.z); dummy.scale.set(.6 + q.t, s, 1); dummy.updateMatrix(); splash.setMatrixAt(i, dummy.matrix); } splash.instanceMatrix.needsUpdate = true; splash.material.color.setScalar(1 - .6 * night); }
      if (S.thunder && !indoor && !calm) { nextFlash -= dt; if (nextFlash < 0) { flash = 1; nextFlash = 6 + Math.random() * 12; } } flash *= Math.exp(-dt * 6); if (flash < .01) flash = 0; skyUniforms.uFlash.value = flash * .8; k.flash = flash; void uniforms;
    },
  };
}
