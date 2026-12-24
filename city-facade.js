// 배경 도시의 벽: 상자 하나에 층·창·발코니·간판을 셈으로 그려요. 걸어 보기의 둘레 도시(walk-3d.js)와 열차 창밖(transit-scenery.js)이 함께 써요.
// 상자마다 aSz = (가로, 높이, 세로, 종류 + 0~1 씨앗). 종류: 0 아파트 · 1 사무 빌딩 · 2 낮은 상가·빌라 · 3 옥상 구조물(민벽) · 4 벽돌 빌라(가게 없는 살림집) · 5 공장·창고(골함석 벽, 셔터, 색 지붕) · 6 컨테이너 더미
// 쓰는 쪽에 있어야 하는 것: wxHash(vec2) · wxNoise(vec2) 와 varying vP(상자 안 자리 m) · vN0(면 방향) · vS(aSz)
export const FACADE_VARY = "varying vec3 vP, vN0; varying vec4 vS;";
export const FACADE_VERT = "vP = position * aSz.xyz; vN0 = normal; vS = aSz;";
// 가게 간판의 한글: 첫소리·홀소리·받침 획을 선분으로 그려 글자를 만들어요. 실제 상호 대신 업종 이름 여덟 가지(분식·식당·문구·국수·만두·김밥·빙수·공방)만 써요. 멀어서 획이 안 보일 때는 고른 띠로 흐려져요
//   글자 번호 = 첫소리 × 100 + 홀소리 × 10 + 받침. 자음 0 ㄱ 1 ㄴ 2 ㅁ 3 ㅇ 4 ㅅ 5 ㅂ 6 ㄷ (받침 7 은 없음) · 홀소리 0 ㅏ 1 ㅓ 2 ㅣ 3 ㅗ 4 ㅜ
export const FACADE_HEAD = `float cyGlass = 0.; vec3 cyLit = vec3(0.);
float hgS(vec2 p, vec2 a, vec2 b) { vec2 d = b - a, q = p - a; return length(q - d * clamp(dot(q, d) / max(dot(d, d), 1e-5), 0., 1.)); }
float hgC(vec2 q, vec2 h, float t) {
  if (t < 1.) return min(hgS(q, vec2(-h.x, h.y), h), hgS(q, h, vec2(h.x * .8, -h.y)));
  if (t < 2.) return min(hgS(q, vec2(-h.x, h.y), -h), hgS(q, -h, vec2(h.x, -h.y)));
  if (t < 3.) { vec2 d = abs(q) - h; return abs(length(max(d, 0.)) + min(max(d.x, d.y), 0.)); }
  if (t < 4.) return abs(length(q / h) - 1.) * min(h.x, h.y);
  if (t < 5.) return min(hgS(q, vec2(0., h.y), -h), hgS(q, vec2(0., h.y * .2), vec2(h.x, -h.y)));
  if (t < 6.) return min(min(hgS(q, vec2(-h.x, h.y), -h), hgS(q, h, vec2(h.x, -h.y))), min(hgS(q, -h, vec2(h.x, -h.y)), hgS(q, vec2(-h.x, 0.), vec2(h.x, 0.))));
  return min(hgS(q, vec2(-h.x, h.y), h), min(hgS(q, vec2(-h.x, h.y), -h), hgS(q, -h, vec2(h.x, -h.y)))); }
float hgG(vec2 p, float r) {
  float a = floor(r / 100.) + .5, b = floor(mod(r, 100.) / 10.), e = mod(r, 10.) + .5, f = step(e, 7.), c = f * .085, h = mix(.225, .145, f), d;
  if (b < 2.5) { d = min(hgC(p - vec2(-.085, c), vec2(.105, h * .80), a), hgS(p, vec2(.13, c + h), vec2(.13, c - h))); if (b < .5) d = min(d, hgS(p, vec2(.13, c), vec2(.215, c))); else if (b < 1.5) d = min(d, hgS(p, vec2(.055, c), vec2(.13, c))); }
  else { float y = c - h * .66; d = min(hgC(p - vec2(0., c + h * .42), vec2(.125, h * .52), a), hgS(p, vec2(-.21, y), vec2(.21, y))); d = min(d, b < 3.5 ? hgS(p, vec2(0., y), vec2(0., y + h * .30)) : hgS(p, vec2(0., y), vec2(0., y - h * .42))); }
  return f > .5 ? min(d, hgC(p - vec2(0., -.18), vec2(.115, .052), e)) : d; }
vec2 hgW(float q) { return q < 1. ? vec2(541., 420.) : q < 2. ? vec2(420., 603.) : q < 3. ? vec2(241., 47.) : q < 4. ? vec2(40., 447.) : q < 5. ? vec2(201., 647.) : q < 6. ? vec2(22., 505.) : q < 7. ? vec2(523., 447.) : vec2(33., 503.); }`;
export const FACADE_COLOR = `{ float ty = floor(vS.w), sd = floor(fract(vS.w) * 97. + .5) / 97., px = max(length(dFdx(vP)), length(dFdy(vP))); bool sideX = abs(vN0.x) > .5; float u = sideX ? vP.z : vP.x, W = sideX ? vS.z : vS.x, y = vP.y; vec3 wall = diffuseColor.rgb, acc = .5 + .5 * cos(6.283 * (sd * 3. + vec3(0., .33, .62))); acc = mix(vec3(dot(acc, vec3(.33))), acc, .55) * .42;
  vec3 gl = mix(vec3(.05, .08, .11), vec3(.26, .36, .46), .25 + .5 * wxHash(vec2(floor(u / 3.), floor(y / 3.)) + sd * 40.)); float see = 1. - smoothstep(.35, 1.4, px), aa = clamp(px, .01, .5);
  if (ty > 4.5) {
    if (ty > 5.5) {   // 컨테이너 더미: 칸마다 다른 색, 세로 골과 테두리
      bool up = abs(vN0.y) > .5; vec3 o_ = vec3(vP.x + vS.x * .5, y, vP.z + vS.z * .5); vec2 c_ = up ? vec2(o_.x / 12.2, o_.z / 2.5) : (sideX ? vec2(o_.z / 2.5, y / 2.6) : vec2(o_.x / 12.2, y / 2.6)); vec2 f_ = fract(c_); float h_ = wxHash(floor(c_) + sd * 53. + (up ? 31. : 0.) + (sideX ? 17. : 0.) + vN0.z * 5. + vN0.x * 9.);
      wall = h_ < .22 ? vec3(.30, .055, .035) : h_ < .42 ? vec3(.035, .105, .24) : h_ < .56 ? vec3(.05, .19, .11) : h_ < .70 ? vec3(.42, .19, .035) : h_ < .84 ? vec3(.36, .36, .35) : vec3(.12, .13, .14);
      vec2 e_ = min(f_, 1. - f_) * (up ? vec2(12.2, 2.5) : sideX ? vec2(2.5, 2.6) : vec2(12.2, 2.6)); float r_ = sideX ? 0. : step(.5, fract(u / .28)) - .5; wall *= 1. + see * r_ * .22; wall *= mix(1., .45, see * (1. - smoothstep(.05, .12 + px, min(e_.x, e_.y)))); wall *= .85 + .25 * wxNoise(vec2(u * .4, y * .8));
    } else if (abs(vN0.y) > .5) {   // 공장 지붕: 골함석 색 지붕과 채광 줄
      bool lx = vS.x > vS.z; float a_ = lx ? vP.x : vP.z, b_ = lx ? vP.z : vP.x; wall = sd < .32 ? vec3(.055, .15, .30) : sd < .55 ? vec3(.075, .21, .13) : sd < .82 ? vec3(.27, .28, .29) : vec3(.30, .13, .08);
      wall *= .82 + .32 * wxNoise(vP.xz * .12) + .10 * wxNoise(vP.xz * .9); wall *= 1. + (1. - smoothstep(.1, .5, px)) * (step(.5, fract(a_ / .9)) - .5) * .22; wall = mix(wall, vec3(.42, .46, .47), step(.86, fract(a_ / 13. + sd)) * step(abs(b_), (lx ? vS.z : vS.x) * .38) * .8); wall *= 1. - .35 * (1. - smoothstep(.0, .25 + px, abs(b_)));
    } else {   // 공장 벽: 골함석, 높은 띠 창, 큰 셔터 문, 아래 시멘트 턱
      float rib = step(.5, fract(u / .45)) - .5, hiw = step(vS.y - 2.5, y) * step(y, vS.y - 1.3) * step(abs(u), W * .5 - 1.2) * step(.10, fract(u / 1.5)), bay = fract(u / 11. + sd * 3.) * 11., big = step(3.4, bay) * step(bay, 7.8) * step(y, min(4.6, vS.y - 3.)) * step(abs(u), W * .5 - 3.), hs = wxHash(vec2(floor(u / 11. + sd * 3.), sd * 31.));
      vec3 c = wall * (1. + rib * .16 * see) * (.80 + .30 * wxNoise(vec2(u * .5, y * .12))); c = mix(c, vec3(.30, .29, .27), step(y, .9)); c = mix(c, acc, step(vS.y - .9, y) * step(.5, fract(sd * 5.)) * .8); vec3 sh = (hs < .35 ? vec3(.10, .20, .33) : hs < .6 ? vec3(.32, .33, .34) : hs < .8 ? vec3(.09, .24, .16) : vec3(.045, .05, .055)) * (1. - .22 * see * step(.8, fract(y / .32)));
      c = mix(c, sh, big); c = mix(c, vec3(.62, .45, .05), big * step(y, .5) * step(.5, fract((u + y) / .5)) * see); c = mix(c, gl, hiw); wall = mix(mix(wall * .92, sh, big * .7), c, see); cyGlass = hiw * see; cyLit = vec3(.95, .93, .80) * hiw * step(hs, .4);
    }
  } else if (abs(vN0.y) > .5) { vec2 q = vec2(vS.x, vS.z) * .5 - abs(vP.xz); float ed = 1. - smoothstep(.35, .5 + px, min(q.x, q.y)); wall = (ty > 3.5 || (ty > 1.5 && ty < 2.5)) && sd < .7 ? vec3(.075, .20, .12) : wall * .62; wall *= .85 + .3 * wxNoise(vP.xz * .8); wall = mix(wall, vec3(.42, .41, .39), ed); }
  else if (ty < .5) {   // 아파트: 넓은 쪽은 발코니 창, 옆은 색 띠를 두른 벽
    float fl = y / 2.85, fy = fract(fl), top = smoothstep(vS.y - 6.2, vS.y - 5.9, y); wall = mix(wall, mix(wall, acc, .55), top);
    if (W > 24.) { float n = floor(W / 8.4 + .5), a = (u + W * .5) / W * n, fu = fract(a), big = step(.07, fu) * step(fu, .63), sm = step(.72, fu) * step(fu, .90) * step(.34, fy) * step(fy, .74), win = big * step(.24, fy) * step(fy, .86), id = wxHash(vec2(floor(a) + step(.66, fu) * .5, floor(fl)) + sd * 31.);
      float bar = 1. - step(.05, abs(fract(fu * 7.14 - .5) - .5) * 1.0 + step(.63, fu)); vec3 c = mix(wall, vec3(.47, .46, .44), big * (1. - step(.24, fy)) * .6); c = mix(c, gl, max(win, sm)); c = mix(c, wall * .9, win * bar * .7); c *= 1. - .28 * step(.95, fy); if (y < 3.) c = mix(c, vec3(.10), step(.2, fu) * step(fu, .8) * .7);
      wall = mix(mix(wall, gl, .34), c, see); cyGlass = max(win, sm) * see; cyLit = mix(vec3(1., .74, .42), vec3(.92, .94, 1.), step(.72, id)) * step(id, .5) * mix(.32, max(win, sm), see) * step(3., y); }
    else { wall = mix(wall, acc, step(abs(u), W * .16) * .62); wall *= .93 + .10 * wxNoise(vec2(u * 2., y * .3)); }
  } else if (ty < 1.5) {   // 사무 빌딩: 통유리와 가는 창틀
    float fl = y / 3.8, a = u / 1.7, fx = fract(a), fy = fract(fl), fr = max(step(.93, fx), max(step(.90, fy), step(fy, .06))), id = wxHash(vec2(floor(a / 3.), floor(fl)) + sd * 17.); vec3 g2 = mix(gl, wall, .35) * (.85 + .3 * id); wall = mix(g2, mix(g2, wall * .8, fr), see); cyGlass = .9 * (1. - fr * see); cyLit = vec3(1., .88, .66) * step(id, .26) * mix(.62, 1. - fr, see) * .8;
  } else if (ty < 2.5) {   // 낮은 상가·빌라: 1층 가게와 간판
    float fl = (y - 3.3) / 3.05, fy = fract(fl), a = u / 3.1, fu = fract(a), win = step(.20, fu) * step(fu, .80) * step(.28, fy) * step(fy, .78) * step(3.3, y), id = wxHash(vec2(floor(a), floor(fl)) + sd * 23.), sh = floor(u / 5.2), hs = wxHash(vec2(sh, sd * 60.)); vec3 c = mix(wall * (.92 + .1 * wxNoise(vec2(u * 1.5, y * .4))), gl, win);
    if (y < 3.3) { vec3 sg = hs < .15 ? vec3(.035, .085, .24) : hs < .28 ? vec3(.40, .05, .035) : hs < .40 ? vec3(.04, .20, .085) : hs < .50 ? vec3(.70, .43, .05) : hs < .62 ? vec3(.15, .085, .05) : vec3(.74, .73, .70); float su = fract(u / 5.2) * 5.2, ink = 0., pan = step(.10, su) * step(su, 5.10) * step(2.50, y) * step(y, 3.27);
      if (y > 2.45) { float s1 = (sideX ? -sign(vN0.x) : sign(vN0.z)) * (su - 2.6), a_ = s1 / .74 + 1., k_ = floor(a_); if (abs(a_ - 1.) < 1. && abs(y - 2.885) < .33) { vec2 w_ = hgW(fract(hs * 41.7 + sh * .13) * 8.); ink = mix(1. - smoothstep(.032 - px * .55, .036 + px * .55, hgG(vec2((fract(a_) - .5) * .74, y - 2.885) / 1.18, k_ < .5 ? w_.x : w_.y)), .40, smoothstep(.035, .11, px)); } }
      vec3 inn = mix(vec3(.10, .085, .07), vec3(.34, .27, .19), wxHash(vec2(floor(u / .9), floor(y / .7)) + hs * 7.)) * (.6 + .5 * y / 2.4), door = mix(inn, vec3(.30, .31, .32), step(.90, fract(u / 1.3))); float shut = step(.80, fract(hs * 7.3)); door = mix(door, vec3(.36, .37, .37) * (.86 + .14 * step(.5, fract(y / .11))), shut); door = mix(door, wall * .7, step(y, .3));
      c = y > 2.45 ? mix(mix(wall * .55, sg, pan), dot(sg, vec3(.33)) > .5 ? (hs > .82 ? vec3(.42, .04, .03) : sg * .12) : vec3(.86), ink * see) : mix(door, wall, step(su, .35)); cyLit = y > 2.45 ? c * .9 : inn * 2.6 * (1. - shut) * step(.35, su); } else cyLit = vec3(1., .76, .45) * win * step(id, .45);
    wall = mix(mix(wall, gl, .25), c, see); cyGlass = win * see; cyLit *= mix(.4, 1., see); }
  else if (ty > 3.5) {   // 벽돌 빌라: 층마다 베란다 창·작은 창, 가운데는 계단 창, 벽돌 줄눈과 가스관
    float fl = (y - .9) / 2.8, fy = fract(fl), half_ = abs(u), stair = step(half_, .95), big = step(1.7, half_) * step(half_, min(W * .5 - .7, 4.5)) * step(.16, fy) * step(fy, .74), sm = stair * step(.55, fy) * step(fy, .86), id = wxHash(vec2(floor(u / 3.1), floor(fl)) + sd * 23.), win = max(big, sm) * step(.9, y) * step(y, vS.y - .9);
    float br = 1. - smoothstep(.02, .09, px); vec2 bq = vec2(u / .21 + .5 * step(1., mod(y / .075, 2.)), y / .075), bf = fract(bq); vec3 c = wall * (1. + br * ((wxHash(floor(bq)) - .5) * .26 - .22 * max(step(.90, bf.x), step(.84, bf.y)))) * (.90 + .14 * wxNoise(vec2(u * .9, y * .3)));
    c = mix(c, vec3(.55, .53, .49), step(.93, fy) * step(.9, y)); float bar = step(.94, fract((u + 1.7) / 1.4)) + step(fy, .19) + step(.71, fy); c = mix(c, mix(gl, vec3(.62), min(bar, 1.) * big), win); c = mix(c, vec3(.62, .52, .10), step(abs(half_ - 1.3), .035) * step(.9, y) * see); if (y < .9) c = vec3(.30, .29, .27); if (stair > .5 && y < 2.5) c = mix(vec3(.10, .12, .14), vec3(.42, .43, .44), step(.84, abs(u)) + step(2.35, y));
    wall = mix(mix(wall, gl, .22), c, see); cyGlass = win * see * (1. - min(bar, 1.)); cyLit = vec3(1., .78, .48) * win * step(id, .5) * mix(.35, 1., see); }
  diffuseColor.rgb = wall; }`;
