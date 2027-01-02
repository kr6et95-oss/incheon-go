// 둘레 동네(tools/make_town.py 가 만든 *-town.glb)의 건물 벽: 창·유리문·가게 속을 무늬 그림 없이 셰이더로 그려요. (2026-12-24)
//   꼭짓점 자료  _FAC = (u, v, 칸 너비, 칸 높이)  u·v 는 벽을 창 칸으로 센 값(200 = 한 칸), 칸 크기는 cm
//                _FAS = (모양 번호, 씨앗, 창틀 색 번호, 가게 하나가 차지하는 칸 수)
//                창틀 색 번호 = 색 + 8 × (가게 속 번호 + 1). 가게 속: 0 슈퍼·잡화 · 1 책 · 2 약국 · 3 옷 · 4 한식 · 5 찻집 · 6 미용실 · 7 병원·접수대 · 8 정육 · 9 빵·떡·반찬 · 10 생선 · 11 금은·안경·휴대폰 · 12 연장 · 13 가게가 아닌 곳(민무늬 벽과 문. 15번 모양에서 가게 속을 정하지 않으면 늘 이것 — 역이나 학교 유리에 책장이 비치지 않게)
//                14 무엇인지 모르는 곳(물건을 지어내지 않아요: 가림막 유리·블라인드·커튼·불 꺼진 방. 정하지 않은 가게 유리는 늘 이것) · 15 사무실 · 16 빨래방 · 17 꽃집 · 18 중국집 · 19 분식 · 20 치킨·호프 · 21 횟집 · 22 세탁소 · 23 편의점 · 24 부동산 · 25 사진관 · 26 일식 · 27 고깃집 · 28 한복·이불 · 29 문구·장난감 · 30 학원. 번호를 고르는 표는 tools/shop_kinds.py
//                벽과 세간은 그림판(assets/walk/shops.webp, tools/shopart)에서 읽고, 벽 색·바닥·등·방 깊이·좌우는 가게마다 달라요
//   모양: 1 살림집 창 · 2 빌라 앞면(큰 창과 난간) · 3 상가 위층 · 4 아파트 앞면(베란다 창) · 5 아파트 뒷면 · 6 유리 벽 · 7 학교 · 8 창고 높은 창
//         9 가게 유리(속이 보여요) · 10 내린 셔터 · 11 건물 드나드는 문 · 12 오래된 2층 가게(나무 창) · 13 교회 아치 창 · 14 살림집 대문·현관 · 15 전시장처럼 넓은 유리
// 유리는 벽보다 안쪽에 있는 것처럼 보는 방향에 따라 밀려 보이고(창틀·창턱 두께), 가게는 진열장과 벽이 있는 방이 보여요. 멀어지면 고른 색으로 섞여 반짝이지 않아요.
export const TOWN_VERT_HEAD = `
#ifdef TOWN
attribute vec4 _fac; attribute vec4 _fas; varying vec4 vFac; varying vec4 vFas;
#endif`;
export const TOWN_VERT = `
#ifdef TOWN
vFac = vec4(_fac.xy / 200., _fac.zw / 100.); vFas = _fas;
#endif`;
export const TOWN_HEAD = `
#ifdef TOWN
varying vec4 vFac; varying vec4 vFas; vec3 townLit = vec3(0.);
#ifdef INSIDE
uniform vec4 uGap; float inKeep = 0.;      // 사람이 드나드는 가게 앞(walk-inside.js): 유리와 열린 문 자리만 남겨요. uGap = (문 왼쪽, 오른쪽, 높이, 열림)
#endif
float tBox(vec2 p, vec4 r, float a) { vec2 lo = smoothstep(r.xz - a, r.xz + a, p), hi = 1. - smoothstep(r.yw - a, r.yw + a, p); return lo.x * lo.y * hi.x * hi.y; }
uniform sampler2D uShopArt;      // 가게 속 그림판(tools/shopart): 위 30칸 뒷벽 4.0 × 2.35 m, 아래 25칸 세간 4.0 × 1.18 m
// 가게 속 번호(0~30) → 뒷벽 · 옆벽 · 안쪽 세간 · 앞쪽 세간 칸(-1 없음). 13·14 는 쓰지 않아요
const int SHOP_BACK[31] = int[31](0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 0, 0, 28, 26, 27, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25);
const int SHOP_SIDE[31] = int[31](0, 1, 2, 3, 29, 29, 29, 29, 8, 9, 10, 11, 12, 0, 0, 29, 26, 27, 13, 14, 15, 29, 17, 0, 29, 29, 29, 29, 23, 24, 1);
const int SHOP_FAR[31] = int[31](7, 24, 10, 8, 0, 5, 9, 10, 11, 12, 13, 14, 15, 0, 0, 16, 17, 18, 1, 20, 21, 0, 6, 7, 16, 14, 3, 2, 22, 23, 19);
const int SHOP_NEAR[31] = int[31](6, 24, -1, 8, 0, 4, -1, -1, -1, 12, -1, -1, 15, 0, 0, 16, 17, 18, 1, 20, 21, 0, -1, 6, -1, -1, 4, 2, -1, 23, 19);
const vec3 SHOP_WALL[11] = vec3[11](vec3(.70, .68, .63), vec3(.68, .62, .50), vec3(.58, .61, .62), vec3(.60, .64, .56), vec3(.52, .60, .66), vec3(.40, .48, .37), vec3(.66, .46, .40), vec3(.60, .44, .19), vec3(.38, .15, .10), vec3(.11, .16, .24), vec3(.13, .125, .12));
vec4 tArt(int n, vec2 p, float lod, float fu) {
  float top = mix(2.35, 1.18, fu), e = .012 + .5 * exp2(clamp(lod, 0., 5.)) / 102.; if (p.y > top) return vec4(0.); float m = mod(p.x, 8.); p = clamp(vec2(m < 4. ? m : 8. - m, p.y), vec2(e), vec2(4. - e, top - e)); int c = n % 5, r = n / 5 + 1;
  vec2 o = vec2(float(c) * 409., fu > .5 ? 1439. + float(r) * 121. : float(r) * 240. - 1.); return textureLod(uShopArt, (o + vec2(.5 + p.x * 102., -p.y * 102.)) / 2048., clamp(lod, 0., 5.)); }
vec3 tSash(float k) { return k < .5 ? vec3(.80, .81, .79) : k < 1.5 ? vec3(.075, .058, .047) : k < 2.5 ? vec3(.028, .032, .037) : k < 3.5 ? vec3(.44, .47, .49) : k < 4.5 ? vec3(.25, .13, .07) : vec3(.10, .22, .19); }
vec3 tGoods(float h) { return h < .16 ? vec3(.55, .10, .07) : h < .32 ? vec3(.62, .40, .08) : h < .46 ? vec3(.10, .25, .42) : h < .6 ? vec3(.12, .32, .16) : h < .8 ? vec3(.66, .62, .52) : vec3(.35, .22, .14); }
#endif`;
export const TOWN_COLOR = `
#ifdef TOWN
if (vFas.x > .5) {
  int st = int(vFas.x + .5); vec2 cs = max(vFac.zw, vec2(.4)), um = vFac.xy * cs; float px = max(max(fwidth(um.x), fwidth(um.y)), .0005);
  vec2 id = floor(vFac.xy), f = (vFac.xy - id) * cs; float sd = floor(vFas.y + .5), shopN = max(1., floor(vFas.w + .5));
  float hc = portHash(vec2(id.x * 1.31 + 3., sd * 2.17)), h1 = portHash(id * vec2(1.13, 1.71) + sd * 1.37), h2 = portHash(id * vec2(2.3, 1.1) + sd * .71 + 41.), sash = mod(floor(vFas.z + .5), 8.), kz = floor((vFas.z + .5) / 8.); if (st == 15 && (kz < .5 || kz > 13.5)) shopN = 40.;      // 가게가 아닌 넓은 유리는 안이 하나로 트인 방
  float cx = cs.x * .5, dep = .10, panes = 2., tr = -1., fw = .045, sill = 1., guard = 0.; vec4 r = vec4(0.); bool shop = false, open_ = true;
  if (st == 1) { if (hc < .20) open_ = false; else if (hc < .40) { r = vec4(cx - .34, cx + .34, 1.30, 1.95); panes = 1.; } else { float w = min(.82, cx - .25); r = vec4(cx - w, cx + w, .92, 2.12); } }
  else if (st == 2) { if (hc < .28) { r = vec4(cx - .45, cx + .45, 1.10, 2.0); } else { float w = min(1.18, cx - .2); r = vec4(cx - w, cx + w, .55, 2.18); panes = w > .9 ? 4. : 2.; guard = 1.; } }
  else if (st == 3) { float w = cx - .22; r = vec4(cx - w, cx + w, .82, cs.y - .42); panes = max(2., floor(w * 1.6)); tr = r.w - .42; dep = .16; }
  else if (st == 4) { r = vec4(.09, cs.x - .09, 1.02, cs.y - .26); panes = 4.; dep = .13; fw = .035; guard = 2.; }
  else if (st == 5) { if (hc < .34) { r = vec4(cx - .32, cx + .32, 1.35, 2.0); panes = 1.; } else { float w = min(.75, cx - .2); r = vec4(cx - w, cx + w, .98, 2.12); } }
  else if (st == 6) { r = vec4(.025, cs.x - .025, .62, cs.y - .02); panes = 1.; tr = 1.05; dep = .03; fw = .02; sill = 0.; }
  else if (st == 7) { r = vec4(.22, cs.x - .22, .92, cs.y - .45); panes = 4.; tr = r.w - .5; dep = .2; }
  else if (st == 8) { if (hc < .35) open_ = false; else { r = vec4(cx - 1.1, cx + 1.1, cs.y - 1.7, cs.y - .7); panes = 3.; } }
  else if (st == 9 || st == 15) { r = vec4(.03, cs.x - .03, st == 9 ? .10 : .30, cs.y - .30); panes = 1.; tr = st == 9 ? 2.25 : -1.; dep = .07; fw = .035; sill = 0.; shop = true; }
  else if (st == 10) { r = vec4(.10, cs.x - .10, .0, cs.y - .42); dep = .10; sill = 0.; }
  else if (st == 11) { float w = min(.95, cx - .1); r = vec4(cx - w, cx + w, .0, 2.55); tr = 2.12; dep = .30; sill = 0.; }
  else if (st == 12) { float w = cx - .30; r = vec4(cx - w, cx + w, .85, cs.y - .62); panes = max(2., floor(w * 2.2)); tr = r.w - .36; dep = .09; }
  else if (st == 13) { float w = min(.55, cx - .3); r = vec4(cx - w, cx + w, .9, cs.y - .8); dep = .22; panes = 2.; }
  else if (st == 16) { r = vec4(.13, cs.x - .13, .32, cs.y - .38); panes = 1.; dep = .05; sill = 0.; }
  else if (st == 14) { r = vec4(cx - .48, cx + .48, .0, 2.08); panes = 1.; dep = .12; sill = 0.; }
  else if (st == 17 || st == 18) { r = vec4(.0, cs.x, .0, cs.y); panes = 1.; dep = .05; fw = .02; sill = 0.; shop = st == 18; }      // 이미 창틀이 있는 자리의 유리 한 장(17 살림집·사무실 · 18 가게)
#ifdef INSIDE
  bool gap_ = uGap.w > .5 && um.x > uGap.x && um.x < uGap.y && f.y < uGap.z; if (gap_) r.z = 0.;
#endif
  vec3 wallC = diffuseColor.rgb; float ys = um.y;
  diffuseColor.rgb *= 1. - .30 * exp(-max(ys, 0.) * 1.9);                                                                      // 벽 아래: 땅에서 튄 때
  if (open_) {
    vec3 V = cameraPosition - vWalkPos, nw = normalize(sightNormal); if (dot(nw, V) < 0.) nw = -nw; V = normalize(V); vec3 tt = normalize(vec3(nw.z, 0., -nw.x));
    float vd = max(dot(V, nw), .09), a_ = px * .7, ins = tBox(f, r, a_), far_ = smoothstep(.05, .22, px); vec2 off = vec2(dot(V, tt), V.y) / vd;
    if (st == 13) { float ar = (r.y - r.x) * .5, dy = f.y - (r.w - ar); if (dy > 0.) ins *= 1. - smoothstep(ar - a_, ar + a_, length(vec2(f.x - cx, dy))); }
    if (st == 4) { float pn = 1. - smoothstep(r.z - a_, r.z + a_, f.y); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.90, .92, .95), pn); diffuseColor.rgb *= 1. - .30 * (1. - smoothstep(.02, .05 + px, f.y)) - .16 * (1. - smoothstep(.012, .03 + px, abs(f.x))) ; }
    if (st == 3 || st == 7 || st == 12) diffuseColor.rgb *= 1. - .20 * (1. - far_) * (1. - smoothstep(.015, .035 + px, abs(f.y - .06)));
    if (sill > .5 && st != 4) {                                                                                                // 창턱과 그 밑 그늘, 모서리에서 흘러내린 빗물 자국
      vec4 s_ = vec4(r.x - .07, r.y + .07, r.z - .075, r.z), u_ = vec4(r.x - .05, r.y + .05, r.z - .17, r.z - .075);
      diffuseColor.rgb = mix(diffuseColor.rgb, mix(wallC, vec3(.52, .51, .48), .6), tBox(f, s_, a_)); diffuseColor.rgb *= 1. - .34 * tBox(f, u_, a_ + .02);
      float dr = min(abs(f.x - r.x), abs(f.x - r.y)), dn = r.z - f.y; if (dn > 0.) diffuseColor.rgb *= 1. - .24 * (1. - far_) * exp(-dn * 1.5) * (1. - smoothstep(.02, .10, dr + .05 * portNoise(vec2(um.x * 9., um.y))));
    }
    if (ins > .002) {
      vec2 pg = f - off * dep; vec3 g_; float glassy = 0.;
      if (st == 16) {                                                                                                           // 한옥 벽: 기둥 사이 띠살문(창호지)과 흰 회벽, 아래는 머름
        float dz = step(.22, hc), wd_ = r.y - r.x, k4 = max(2., floor(wd_ / .62 + .5)), u_ = (f.x - r.x) / wd_ * k4, fu = abs(fract(u_) - .5), low = f.y - r.z; vec3 wood = vec3(.20, .105, .055) * (.8 + .4 * portNoise(vec2(f.x * 24., f.y * 1.5)));
        if (dz > .5) { vec2 lt = vec2(fract(u_) * wd_ / k4, low); float bars = max(1. - smoothstep(.007, .007 + a_, abs(fract(lt.x / .085) - .5) * .085), (step(.62, low) * step(low, .80) + step(1.12, low) * step(low, 1.30)) * (1. - smoothstep(.007, .007 + a_, abs(fract(low / .06) - .5) * .06))); g_ = mix(vec3(.72, .67, .55), wood, max(bars * (1. - far_), smoothstep(.44, .45, fu))); if (low < .34) g_ = wood; townLit += vec3(1., .72, .40) * (1. - max(bars, step(.445, fu))) * step(.34, low) * uNight * .55 * step(.4, h2) * ins; }
        else { g_ = vec3(.74, .71, .63) * (.93 + .1 * portNoise(um * 1.7)); if (abs(low - .95) < .05) g_ = wood; }
        g_ *= 1. - .45 * smoothstep(r.w - .5, r.w, f.y);
      } else if (st == 10) {                                                                                                           // 내린 셔터: 가로 골과 바랜 칠
        float rib = abs(fract(f.y / .085) - .5) * 2.; g_ = mix(vec3(.42, .44, .44), hc < .4 ? vec3(.16, .24, .33) : hc < .6 ? vec3(.23, .30, .22) : vec3(.40, .41, .40), .75);
        g_ *= 1. + (1. - far_) * .26 * (rib - .5); g_ *= .84 + .30 * portNoise(um * vec2(.9, .35) + sd); g_ *= .6 + .4 * smoothstep(0., .30, r.w - f.y); g_ *= 1. - .25 * smoothstep(.55, .8, portNoise(vec2(um.x * 3., um.y * .3)));
      } else {
        vec2 e_ = min(pg - r.xz, r.yw - pg); float W_ = r.y - r.x, k_ = (pg.x - r.x) / W_ * panes, km = floor(k_ + .5), dm = (km > .5 && km < panes - .5) ? abs(k_ - km) * W_ / panes : 9.;
        if (st == 13) { float ar = W_ * .5, dy = pg.y - (r.w - ar); if (dy > 0.) e_ = vec2(ar - length(vec2(pg.x - cx, dy))); }
        float edge = min(e_.x, e_.y), pn_ = floor(k_), hp = portHash(vec2(pn_, id.y) + id.x * 3.7 + sd);
        // 1) 방 안: 커튼·블라인드·어두운 방 (가게는 진열장이 있는 방)
        vec3 room = vec3(.030, .034, .040); float lit = 0., cover = 0.; vec2 pc = f - off * (dep + .28); vec3 tone = h2 < .55 ? vec3(1., .72, .40) : h2 < .8 ? vec3(1., .86, .64) : vec3(.76, .88, 1.);
        if (shop) {
          float gi = floor(vFac.x / shopN), hs = portHash(vec2(gi, sd) + 5.), X1 = shopN * cs.x, H_ = cs.y - .12, kd = kz > .5 ? kz - 1. : st == 15 ? 13. : 14.; bool blank_ = kd > 13.5 && kd < 14.5, bare_ = blank_ || kd > 12.5 && kd < 13.5;
          float h6 = portHash(vec2(gi * 1.3 + 2., sd * 1.7 + 3.)), h7 = portHash(vec2(gi * 2.1 + 7., sd + 13.)), h8 = fract(h6 * 17.3), h9 = fract(h7 * 23.1), D = 3.1 + (bare_ ? 1.6 : 2.3) * hs; vec3 q = vec3(um.x - gi * X1 - off.x * dep, pg.y, 0.), d_ = vec3(-off, 1.); if (bare_) hs = .62 + hs * .15;
          float tx = d_.x > 0. ? (X1 - q.x) / d_.x : q.x / max(-d_.x, 1.e-4), ty = d_.y > 0. ? (H_ - q.y) / d_.y : q.y / max(-d_.y, 1.e-4), t_ = min(D, min(tx, ty)); vec3 h_ = q + d_ * t_;
          int k = bare_ ? 0 : clamp(int(kd + .5), 0, 30); bool dine = k == 4 || k == 5 || k > 17 && k < 22 || k == 26 || k == 27, clean = k == 0 || k == 2 || k == 7 || k == 8 || k == 10 || k == 11 || k == 15 || k == 16 || k == 23 || k == 24 || k == 30;
          vec3 wl = bare_ ? vec3(.60, .61, .59) : SHOP_WALL[int(h6 * (clean ? 4.99 : 10.99))]; float cd = max(abs(dot(cameraPosition - vWalkPos, nw)), .3), lo_ = log2(max(sqrt(fwidth(um.x) * fwidth(um.y)), .0005) * .0498 * float(textureSize(uShopArt, 0).x));      // .0498 = 102 px/m ÷ 2048
          if (t_ == ty && d_.y > 0.) {                                                                                          // 천장과 등: 긴 형광등이나 동그란 매입등
            room = mix(wl, vec3(.62, .60, .56), .65) * .8; if (bare_ || h8 < .42) { float s_ = abs(fract(h_.z / 1.5) - .5) * 1.5; lit += 1.6 * (1. - smoothstep(.05, .10, s_)) * step(.25, fract(h_.x / 1.8)); } else lit += 1.9 * (1. - smoothstep(.07, .095, length(fract(vec2(h_.x - X1 * .5, h_.z) / 1.15) - .5) * 1.15));
          } else if (t_ == ty) {                                                                                                // 바닥: 마루널 · 네모 타일 · 인조석
            if (bare_) { vec2 c_ = floor(h_.xz / .45); room = vec3(.50, .52, .50) * (.42 + .14 * mod(c_.x + c_.y, 2.)); }
            else if (h9 < .42) { float b_ = floor(h_.x / .15), g3 = portHash(vec2(b_, floor((h_.z + b_ * .73) / 1.3))); room = mix(vec3(.20, .115, .062), vec3(.40, .26, .145), g3) * (1. - .45 * (1. - far_) * step(.94, fract(h_.x / .15))); }
            else if (h9 < .74) { vec2 c_ = floor(h_.xz / .42); room = mix(vec3(.42, .41, .38), h8 < .5 ? vec3(.20, .21, .21) : vec3(.36, .33, .28), mod(c_.x + c_.y, 2.) * (h7 < .5 ? 1. : .25)); }
            else room = vec3(.44, .43, .40) * (.86 + .26 * step(.62, portNoise(h_.xz * 24.)));
            room *= .8;
          } else {
            bool sd_ = t_ == tx; float al = sd_ ? h_.z : h_.x; room = wl * (h8 > .62 && h_.y < .98 ? .62 : 1.) * (h_.y < .10 ? .45 : 1.) * .9;
            if (bare_) { vec2 m_ = vec2(fract(al / 3.1), h_.y); if (m_.x > .36 && m_.x < .64 && m_.y < 2.1) room = m_.x > .375 && m_.x < .625 && m_.y < 2.06 ? vec3(.40, .42, .43) : vec3(.30, .31, .32); }      // 가게가 아닌 곳(역·학교·사무실): 민무늬 벽과 문
            else { vec4 a4 = tArt(sd_ ? SHOP_SIDE[k] : SHOP_BACK[k], vec2(al + (sd_ ? h7 * 3. : X1 < 4. ? h7 * (4. - X1) : h7 * 8.), h_.y), lo_ + log2(1. + t_ / cd), 0.); room = room * (1. - a4.a) + a4.rgb; }
          }
          if (!bare_ && px < .09) {                                                                                             // 세간: 안쪽 한 줄과 앞쪽 한 줄(가게마다 자리와 좌우가 달라요)
            for (int n_ = 0; n_ < 2; n_++) { int fu = n_ == 0 ? SHOP_FAR[k] : SHOP_NEAR[k]; if (fu < 0 || n_ == 1 && (h9 > .72 || D < 3.7)) continue; float tc = n_ == 0 ? D * (k == 5 || k == 26 || k == 7 ? .80 : .64) : 1.05 + .5 * h8; if (tc > t_ && n_ == 1 || tc > t_) continue; vec3 c3 = q + d_ * tc; if (c3.x < .06 || c3.x > X1 - .06 || c3.y < 0. || c3.y > 1.17) continue; vec4 a4 = tArt(fu, vec2(c3.x + (n_ == 0 ? h6 : h8) * 8., c3.y), lo_ + log2(1. + tc / cd), 1.); room = room * (1. - a4.a) + a4.rgb * (.96 - .22 * (1. - smoothstep(0., .5, c3.y))); if (a4.a > .5) t_ = tc; }
            if (dine && h7 < .7) { float tc = D * .42; vec3 c3 = q + d_ * tc; if (tc < t_ && c3.x > .2 && c3.x < X1 - .2 && c3.y < H_) { vec2 p_ = vec2((fract((c3.x + h9) / 1.25) - .5) * 1.25, c3.y - 1.98); float w_ = h9 < .5 ? .19 : .13; bool sh = h9 < .5 ? p_.y > -.02 && length(p_ * vec2(1., 1.5)) < w_ : length(p_ - vec2(0., .06)) < w_; if (sh || abs(p_.x) < .012 && p_.y > 0.) { room = sh ? (h9 < .25 ? vec3(.05) : h9 < .5 ? vec3(.42, .08, .05) : vec3(.80, .66, .42)) : vec3(.06); t_ = tc; if (sh && h9 >= .5) lit += .9; } else if (h9 < .5 && abs(p_.x) < .10 && p_.y < .01 && p_.y > -.06) { room = vec3(.95, .80, .52); lit += 1.; t_ = tc; } } }      // 식탁 위에 늘어뜨린 등
          }
#ifdef INSIDE
          if (gap_) blank_ = false; bool hid_ = blank_;
#else
          bool hid_ = false;
#endif
          if (blank_) {                                                                                                           // 무엇인지 모르는 곳: 물건을 지어내지 않고 가림막 유리·블라인드·커튼·불 꺼진 방으로
            float hb = portHash(vec2(gi * 1.7 + 11., sd)), h5 = portHash(vec2(gi + 3., sd * 1.9 + 7.)); vec2 pf = vec2(um.x - gi * X1, f.y) - off * (hb < .34 ? .01 : .14); float m_ = 0.; vec3 cc = vec3(.6); room *= .34; lit *= .10;
            if (hb < .34) { float y1 = mix(1.30, 2.05, h5); m_ = (1. - smoothstep(y1 - .006, y1 + .006 + a_, pf.y)) * .93; if (h5 > .5) m_ *= 1. - (1. - smoothstep(.012, .012 + a_, abs(pf.y - y1 + .10))) * (1. - far_) * .8; cc = vec3(.66, .70, .71) * (.90 + .10 * portNoise(pf * vec2(.8, .5) + sd)) * (.86 + .14 * smoothstep(0., 1.6, pf.y)); }      // 아래를 가린 뿌연 시트지
            else if (hb < .62) { float y0 = mix(.35, 1.75, h5 * h5); m_ = smoothstep(y0 - .008, y0 + .008 + a_, pf.y); float sl = abs(fract(pf.y / .05) - .5) * 2.; cc = (h5 < .4 ? vec3(.62, .60, .54) : h5 < .75 ? vec3(.56, .58, .59) : vec3(.50, .42, .33)) * (.88 + (1. - far_) * .26 * (sl - .5)); if (abs(pf.y - y0 - .02) < .022) cc *= .72; }      // 내린 블라인드
            else if (hb < .84) { float u_ = pf.x / .115, k5 = portHash(vec2(floor(u_), gi + 5.)); m_ = 1.; cc = (h5 < .5 ? vec3(.63, .62, .57) : vec3(.52, .55, .55)) * (.90 + .10 * k5) * (1. - .26 * (1. - far_) * (1. - smoothstep(.0, .10 + a_ * 8., min(fract(u_), 1. - fract(u_))))) * (.94 + .10 * fract(u_) * (1. - far_)); if (fract(pf.x / X1 + h5) > .90) m_ = 0.; }      // 세로 블라인드(한쪽은 조금 걷혀 있어요)
            room = mix(room, cc * .92, m_); t_ = .2; lit = step(.52, fract(h5 * 7.3)) * (m_ > .5 ? .62 : .22);
            room *= .72; townLit += cc * vec3(1., .88, .70) * lit * uNight * .85 * ins; lit = -.55;
          }
          room *= exp(-t_ * (bare_ ? .16 : .12)); lit += .55; room *= bare_ ? .62 : .84;
          townLit += room * lit * mix(vec3(1.), tone, .5) * (.10 + 2.3 * uNight) * step(.12, hs) * ins; if (lit > 1.) room += vec3(.5);
#ifdef INSIDE
          inKeep = hid_ ? 0. : 1.;
#endif
        } else if (st == 13) { vec2 c_ = pg / vec2(.16, .22); c_.x += .5 * mod(floor(c_.y), 2.); room = tGoods(portHash(floor(c_) + sd)) * .55; townLit += room * 1.5 * uNight * ins; }
        else if (st == 11) { room = vec3(.055, .055, .052) + .05 * smoothstep(1.4, 2.4, pc.y); townLit += vec3(1., .82, .58) * .32 * smoothstep(-.2, 2.4, pc.y) * uNight * ins; }
        else if (st == 14) { room = tSash(sash > 0. ? sash : 4.) * (.9 + .35 * portNoise(vec2(f.x * 30., f.y * 1.4))); vec2 p2 = abs(fract(pg / vec2(.48, .69)) - .5); room *= 1. - .35 * (1. - far_) * smoothstep(.40, .44, max(p2.x, p2.y)) + .2 * step(max(p2.x, p2.y), .3); }
        else {
          vec3 cur = h2 < .30 ? vec3(.62, .57, .47) : h2 < .52 ? vec3(.70, .69, .65) : h2 < .68 ? vec3(.36, .43, .47) : h2 < .84 ? vec3(.50, .37, .30) : vec3(.44, .47, .36);
          if (h1 < .30) cover = 0.; else if (h1 < .78) { float c0 = mix(.14, .52, fract(h1 * 9.)), u0 = (pc.x - r.x) / W_; cover = max(1. - smoothstep(c0 - .01, c0 + .01, u0), smoothstep(1. - c0 * .8 - .01, 1. - c0 * .8 + .01, u0)); cur *= .74 + .30 * sin(pc.x * 46. + sin(pc.y * 2.) * .6) * (1. - far_); }
          else { float b0 = mix(r.z, r.w, fract(h1 * 17.) * .8); cover = smoothstep(b0 - .01, b0 + .01, pc.y); cur *= .80 + .24 * (1. - far_) * (1. - smoothstep(.006, .02, px)) * sign(fract(pc.y / .05) - .5); }
          room = mix(room + .035 * smoothstep(1.2, 2.4, pc.y), cur * .42, cover); float on = step(portHash(id + sd * 3.1 + 77.), st == 3 ? .30 : .46);
          townLit += on * tone * mix(.55 + .35 * smoothstep(.6, 2.2, pc.y), .95, cover) * mix(vec3(1.), cur * 1.7, cover) * uNight * .95 * ins;
        }
        // 2) 유리에 비친 하늘과 건너편 지붕 줄 (유리짝마다 살짝 다른 각도)
        vec3 R_ = reflect(-V, nw); R_.y += (hp - .5) * .05; R_ += tt * (h1 - .5) * .10; float az = atan(R_.z, R_.x), roof = .10 + .20 * portNoise(vec2(az * 5. + 9., 2.)) + .10 * step(.5, portNoise(vec2(floor(az * 9.) * 1.7, 5.)));
        vec3 sky = mix(vec3(.56, .63, .68), vec3(.20, .35, .53), clamp(R_.y * 1.7, 0., 1.)), town_ = mix(vec3(.20, .185, .165), vec3(.30, .28, .25), portNoise(vec2(az * 14., R_.y * 9.)));
        sky = mix(town_, sky, smoothstep(roof - .015 - px, roof + .015 + px, R_.y)); sky *= 1. - .955 * uNight;
        float fr = .08 + .78 * pow(1. - vd, 3.6), refl = st == 14 || st == 13 ? 0. : clamp(fr + (shop ? .06 : .20), 0., .92); g_ = mix(room, sky, refl); glassy = st == 14 ? 0. : 1.;
        // 3) 창틀·살
        vec3 sc = tSash(sash); float mk = 1. - smoothstep(fw * .55, fw * .55 + a_, dm); if (tr > 0.) mk = max(mk, 1. - smoothstep(fw * .5, fw * .5 + a_, abs(pg.y - tr))); mk = max(mk, 1. - smoothstep(fw, fw + a_, edge));
        if (st == 9 && fract(id.x / shopN + .01) < 1. / shopN + .005) { float dd = min(abs(pg.x - cx), abs(abs(pg.x - cx) - min(.92, cx - .1))); if (pg.y < 2.25) mk = max(mk, 1. - smoothstep(.026, .026 + a_, dd)); vec2 hd = abs(vec2(abs(pg.x - cx) - .11, pg.y - 1.05)); mk = max(mk, step(hd.x, .014) * step(hd.y, .17)); }
        if (st == 14) mk = max(1. - smoothstep(.05, .05 + a_, edge), step(length(pg - vec2(r.y - .13, 1.0)), .035));
        sc *= .82 + .30 * smoothstep(-.3, 1., nw.y + dot(nw, vec3(.45, .4, .55))); g_ = mix(g_, sc, mk); glassy *= 1. - mk; townLit *= 1. - mk * ins;
#ifdef INSIDE
        if (gap_) { g_ = room; glassy = 0.; } else if (edge < .004 || mk > .4) inKeep = 0.;
#endif
        // 4) 벽 두께(옆면·위쪽 그늘·창턱 윗면)
        if (edge < 0.
#ifdef INSIDE
          && !gap_
#endif
        ) { bool sideX = e_.x < e_.y; g_ = wallC * (sideX ? .58 : pg.y > r.w ? .34 : .92); glassy = 0.; townLit *= 1. - ins; }
        g_ *= 1. - .42 * (1. - smoothstep(0., .30, r.w - pg.y)) * step(0., edge) * (st == 6 ? 0. : 1.);
        // 5) 난간: 빌라 큰 창 앞 쇠살 · 아파트 베란다 손잡이
        if (guard > .5 && guard < 1.5) { float top = r.z + .72, bar = 1. - smoothstep(.010, .010 + a_, abs(fract(f.x / .12) - .5) * .12), rail = 1. - smoothstep(.022, .022 + a_, min(abs(f.y - top), abs(f.y - r.z - .06))); float gm = max(rail, bar * step(f.y, top) * (1. - smoothstep(.02, .07, px))); g_ = mix(g_, hc < .6 ? vec3(.62, .63, .62) : vec3(.06, .055, .05), gm * step(f.y, top + .03)); glassy *= 1. - gm; townLit *= 1. - gm * step(f.y, top + .03) * ins; }
        if (guard > 1.5) { float rl = 1. - smoothstep(.02, .02 + a_, abs(f.y - r.z - .22)); g_ = mix(g_, vec3(.66, .67, .66), rl * .9); }
      }
      diffuseColor.rgb = mix(diffuseColor.rgb, g_, ins); plGloss = max(plGloss, glassy * ins * .92);
    }
  }
}
#ifdef INSIDE
if (inKeep < .5) discard;
#endif
#endif`;
export const TOWN_LIGHT = `
#ifdef TOWN
totalEmissiveRadiance += townLit;
#endif`;
