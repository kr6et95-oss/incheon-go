// 둘레 동네(tools/make_town.py 가 만든 *-town.glb)의 건물 벽: 창·유리문·가게 속을 무늬 그림 없이 셰이더로 그려요. (2026-12-24)
//   꼭짓점 자료  _FAC = (u, v, 칸 너비, 칸 높이)  u·v 는 벽을 창 칸으로 센 값(200 = 한 칸), 칸 크기는 cm
//                _FAS = (모양 번호, 씨앗, 창틀 색 번호, 가게 하나가 차지하는 칸 수)
//                창틀 색 번호 = 색 + 8 × (가게 속 번호 + 1). 가게 속: 0~2 선반 · 3 옷걸이 · 4·5 식당·찻집 · 6 거울 · 7 접수대 · 8 정육 · 9 빵·떡·반찬 · 10 생선 · 11 금은·안경 · 12 연장 · 2 약국 · 13 가게가 아닌 곳(민무늬 벽과 문. 15번 모양에서 가게 속을 정하지 않으면 늘 이것 — 역이나 학교 유리에 책장이 비치지 않게)
//                14 무엇인지 모르는 곳(물건을 지어내지 않아요: 가림막 유리·블라인드·커튼·불 꺼진 방. 정하지 않은 가게 유리는 늘 이것) · 15 사무실 · 16 빨래방 · 17 꽃집. 번호를 고르는 표는 tools/shop_kinds.py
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
float tBox(vec2 p, vec4 r, float a) { vec2 lo = smoothstep(r.xz - a, r.xz + a, p), hi = 1. - smoothstep(r.yw - a, r.yw + a, p); return lo.x * lo.y * hi.x * hi.y; }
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
          float gi = floor(vFac.x / shopN), hs = portHash(vec2(gi, sd) + 5.), X1 = shopN * cs.x, D = 3.4 + 1.6 * hs, H_ = cs.y - .12; vec3 q = vec3(um.x - gi * X1 - off.x * dep, pg.y, 0.), d_ = vec3(-off, 1.);
          float tx = d_.x > 0. ? (X1 - q.x) / d_.x : q.x / max(-d_.x, 1.e-4), ty = d_.y > 0. ? (H_ - q.y) / d_.y : q.y / max(-d_.y, 1.e-4), t_ = min(D, min(tx, ty)); vec3 h_ = q + d_ * t_;
          float kd = kz > .5 ? kz - 1. : st == 15 ? 13. : 14.; bool blank_ = kd > 13.5 && kd < 14.5; if (blank_) kd = 13.; if (kd > 5.5 && kd < 7.5 || kd == 11.) hs = .25 + hs * .3; else if (kd > 12.5) hs = .62 + hs * .15; vec3 base = hs < .3 ? vec3(.60, .56, .49) : hs < .6 ? vec3(.46, .34, .24) : hs < .8 ? vec3(.52, .56, .57) : vec3(.38, .43, .36);
          if (t_ == ty && d_.y > 0.) { room = base * .85; float s_ = abs(fract(h_.z / 1.5) - .5) * 1.5; lit += 1.6 * (1. - smoothstep(.05, .10, s_)) * step(.25, fract(h_.x / 1.8)); }
          else if (t_ == ty) { vec2 c_ = floor(h_.xz / .45); room = base * (.42 + .14 * mod(c_.x + c_.y, 2.)); }
          else {                                                                                                                 // 벽: 진열장 · 옷걸이 · 식당 차림판 · 미용실 거울 (가게마다 달라요)
            float al = t_ == tx ? h_.z : h_.x; room = base * .62;
            if (kd == 2.) { vec2 c_ = vec2(al / .13, h_.y / .29), cf = fract(c_); float hg = portHash(floor(c_) + gi * 5. + sd); room = vec3(.74, .76, .74); if (h_.y > .8 && h_.y < 2.15) { room = vec3(.60, .62, .61); if (cf.x > .06 && cf.x < .94 && cf.y > .08 && cf.y < .50 + .34 * hg) room = mix(vec3(.84, .86, .84), hg < .3 ? vec3(.20, .44, .62) : hg < .5 ? vec3(.62, .20, .16) : hg < .7 ? vec3(.24, .52, .36) : vec3(.78, .70, .46), step(.35, fract(hg * 7.)) * step(cf.y, .34) * .8); if (cf.y < .07) room = vec3(.80); } }
            else if (kd < 2.5) { vec2 c_ = kd == 1. ? vec2(al / .055, h_.y / .33) : vec2(al / .38, h_.y / .46), ci = floor(c_), cf = fract(c_); float hg = portHash(ci + gi * 7. + sd); if (h_.y < 2.0) { room = base * .30; if (cf.y > .10 && cf.y < .45 + .45 * hg && cf.x > .07 && cf.x < .93) room = tGoods(fract(hg * 5.7 + hs)) * (.55 + .45 * fract(hg * 13.)); if (cf.y < .09) room = vec3(.42, .37, .30); } }
            else if (kd < 3.5) { float cx_ = al / .085, hg = portHash(vec2(floor(cx_), gi)); room = vec3(.60, .57, .52); if (h_.y > .55 + .22 * hg && h_.y < 1.58) room = mix(tGoods(hg), vec3(.10, .10, .12), step(.62, fract(hg * 7.))) * (.6 + .5 * abs(fract(cx_) - .5)); if (abs(h_.y - 1.62) < .022) room = vec3(.08); if (h_.y > 1.9 && h_.y < 2.02) room = vec3(.34, .26, .18); }
            else if (kd < 5.5) { room = h_.y < 1.05 ? vec3(.30, .18, .10) * (.85 + .3 * step(.5, fract(al * 5.))) : vec3(.66, .58, .44); vec2 m_ = vec2(fract(al / 1.05), h_.y); if (m_.x > .12 && m_.x < .88 && m_.y > 1.62 && m_.y < 2.12) { room = mix(vec3(.75, .72, .62), vec3(.55, .12, .08), step(.72, portHash(vec2(floor(al / 1.05), gi)))); if (fract(m_.y * 9.) < .38 && m_.x > .2 && m_.x < .8) room *= .45; } }
            else if (kd < 6.5) { room = vec3(.70, .72, .71); vec2 m_ = abs(vec2(fract(al / 1.3) - .5, h_.y - 1.48)) - vec2(.29, .51); float e_m = max(m_.x * 1.3, m_.y), w_m = .012 + px * 1.5; room = mix(room, vec3(.10), 1. - smoothstep(0., w_m, e_m)); room = mix(room, vec3(.36, .45, .50) * (.85 + .3 * fract(al / 1.3)), 1. - smoothstep(-.035 - w_m, -.035, e_m)); if (h_.y < .82 && h_.y > .74) room = vec3(.30, .22, .16); }
            else if (kd < 7.5) { room = vec3(.72, .74, .73); vec2 m_ = vec2(fract(al / 1.5), h_.y); float hg = portHash(vec2(floor(al / 1.5), gi + 3.)); if (m_.x > .25 && m_.x < .78 && m_.y > 1.15 && m_.y < 1.95) room = m_.x > .28 && m_.x < .75 && m_.y > 1.19 && m_.y < 1.91 ? mix(vec3(.80, .82, .80), tGoods(hg), step(m_.y, 1.42 + .2 * hg)) : vec3(.35); if (h_.y < .9) room *= .86; }
            else if (kd < 11.5) { room = kd == 11. ? vec3(.66, .62, .54) : vec3(.70, .70, .66); vec2 m_ = vec2(fract(al / 1.2), h_.y); if (m_.x > .10 && m_.x < .90 && m_.y > 1.68 && m_.y < 2.2) { room = kd == 8. ? vec3(.48, .06, .05) : kd == 10. ? vec3(.06, .20, .36) : vec3(.40, .22, .10); if (fract(m_.y * 8.) < .4 && m_.x > .18 && m_.x < .82) room = vec3(.82, .80, .72); } else if (h_.y < 1.4 && abs(fract(h_.y / .2) - .5) > .46) room *= .7; }
            else if (kd == 15.) { room = vec3(.66, .66, .62) * (h_.y < .10 ? .5 : 1.); vec2 m_ = vec2(fract(al / 2.9), h_.y); float hg = portHash(vec2(floor(al / 2.9), gi + sd)); if (m_.x < .40 && m_.y < 1.25 && m_.y > .06) { vec2 dr = abs(fract(vec2(m_.x / .10, m_.y / .40)) - .5); room = vec3(.46, .48, .48) * (max(dr.x, dr.y) > .47 ? .6 : 1.) * (dr.x < .16 && abs(fract(m_.y / .40) - .72) < .035 ? .55 : 1.); } else if (m_.x > .48 && m_.x < .92 && m_.y > 1.05 && m_.y < 1.95) { vec2 e2 = min(m_ - vec2(.48, 1.05), vec2(.92, 1.95) - m_) * vec2(2.9, 1.); room = min(e2.x, e2.y) < .025 ? vec3(.30) : hg < .5 ? mix(vec3(.70, .74, .62), vec3(.46, .60, .68), step(.52, portNoise(vec2(al * 3.1, h_.y * 3.7) + hg * 40.))) * (abs(portNoise(vec2(al * 5., h_.y * 6.) + 9.) - .5) < .035 ? .7 : 1.) : vec3(.80, .81, .80); } }      // 사무실: 서류함과 벽 지도·칠판
            else if (kd == 16.) { room = vec3(.76, .78, .79); vec2 c_ = vec2(al / .78, h_.y / .98), m_ = (fract(c_) - .5) * vec2(.78, .98); if (h_.y < 1.96) { float d2 = length(m_ - vec2(0., .02)); room = vec3(.66, .69, .71) * (max(abs(m_.x) - .36, abs(m_.y) - .46) > 0. ? .55 : 1.); if (d2 < .27) room = d2 > .22 ? vec3(.80, .82, .84) : vec3(.10, .13, .16) + .10 * step(.6, portNoise(m_ * 14. + floor(c_) * 7.)); if (m_.y > .34 && m_.y < .42 && m_.x > .04 && m_.x < .28) room = vec3(.14, .26, .40); } }      // 빨래방: 두 층으로 쌓은 둥근 문
            else if (kd > 16.5) { room = vec3(.52, .50, .44); vec2 c_ = vec2(al / .34, h_.y / .62), cf = fract(c_); float hg = portHash(floor(c_) + gi * 3. + sd); if (h_.y < 1.9) { room = vec3(.26, .24, .20); float lf = portNoise(vec2(al * 15., h_.y * 15.)), top = .34 + .5 * hg; if (cf.y < .30 && abs(cf.x - .5) < .30) room = hg < .5 ? vec3(.50, .52, .52) : vec3(.46, .26, .17); else if (cf.y >= .26 && cf.y < top + .3 * lf && abs(cf.x - .5) < .30 + .2 * lf) room = mix(vec3(.10, .24, .09), hg < .3 ? vec3(.72, .26, .34) : hg < .55 ? vec3(.80, .70, .30) : hg < .75 ? vec3(.80, .78, .76) : vec3(.20, .38, .14), smoothstep(.44, .56, portNoise(vec2(al * 27., h_.y * 27.)))) * (.75 + .7 * lf); if (cf.y < .05) room = vec3(.36, .29, .20); } }      // 꽃집: 화분과 꽃 양동이
            else if (kd > 12.5) { room = vec3(.60, .61, .59) * (h_.y < .10 ? .45 : 1.); vec2 m_ = vec2(fract(al / 3.1), h_.y); if (m_.x > .36 && m_.x < .64 && m_.y < 2.1) room = m_.x > .375 && m_.x < .625 && m_.y < 2.06 ? vec3(.40, .42, .43) : vec3(.30, .31, .32); }      // 가게가 아닌 곳(역·학교·사무실): 민무늬 벽과 문
            else { room = vec3(.44, .38, .28); vec2 c_ = vec2(al / .26, h_.y / .30), cf = fract(c_); float hg = portHash(floor(c_) + gi * 3. + sd); if (h_.y > .85 && h_.y < 2.3 && hg > .25) { float w_ = hg > .6 ? .10 : .26; if (abs(cf.x - .5) < w_ && cf.y > .12 && cf.y < .88) room = hg > .8 ? vec3(.55, .12, .08) : hg > .5 ? vec3(.34, .36, .38) : vec3(.12, .13, .14); } if (h_.y < .82) room = vec3(.26, .18, .11) * (.8 + .3 * step(.5, fract(al * 1.6))); }
            if (kd == 5.) {                                                                                                       // 찻집: 안쪽 벽은 어두운 차림판과 커피 내리는 자리, 옆벽은 민무늬
              float hm = portHash(vec2(gi + 9., sd)); vec3 wl = hm < .35 ? vec3(.70, .67, .60) : hm < .65 ? vec3(.44, .30, .20) : vec3(.34, .39, .37); room = wl * (.94 + .10 * portNoise(vec2(al * 1.1, h_.y * .9) + sd)) * (h_.y < .12 ? .55 : 1.);
              if (t_ != tx) { vec2 m_ = vec2((h_.x - X1 * .5) / min(X1 * .42, 2.2), h_.y);
                if (abs(m_.x) < 1. && m_.y > 1.95 && m_.y < 2.62) { vec2 pn = vec2(fract((m_.x + 1.) * 1.5), (m_.y - 1.95) / .67); room = vec3(.045, .045, .05); if (pn.x > .12 && pn.x < .84 && pn.y > .14 && pn.y < .86 && fract(pn.y * 7.) < .34 && portHash(vec2(floor((m_.x + 1.) * 1.5) + floor(pn.y * 7.) * 3., gi)) > pn.x - .35) room = vec3(.74, .72, .66); }
                else if (m_.y > 1.42 && m_.y < 1.80 && abs(m_.x) < 1.) { float cu = al / .13, hg = portHash(vec2(floor(cu), gi)); if (m_.y < 1.455) room = vec3(.34, .22, .13); else if (abs(fract(cu) - .5) < .32 && m_.y < 1.52 + .16 * hg) room = hg < .5 ? vec3(.80, .79, .75) : hg < .75 ? vec3(.28, .20, .15) : vec3(.42, .46, .40); }
              } }
            if (kd > 2.5 && kd < 4.5 && abs(h_.x - X1 * .5) < X1 * .2 && h_.y > 2.22 && h_.y < 2.62 && t_ != tx) room = tGoods(hs) * 1.1;
          }
          if (d_.y < 0. || kd > 7.5) { float tt_ = d_.y < 0. ? (q.y - .74) / -d_.y : 99.; vec3 c3 = q + d_ * tt_; float kd2 = kd;                         // 식탁(식당·찻집)과 계산대
            if (q.y > .74 && tt_ < t_ && kd2 > 3.5 && kd2 < 5.5 && fract(c3.x / 1.45) > .22 && fract(c3.x / 1.45) < .78 && fract(c3.z / 1.5) > .30 && fract(c3.z / 1.5) < .80) { room = vec3(.50, .36, .22); t_ = tt_; }
            else if (kd2 > 7.5 && kd2 < 11.5) { float tc = .75; c3 = q + d_ * tc; if (tc < t_ && c3.y < 1.18 && c3.x > .12 && c3.x < X1 - .12) { t_ = tc; vec2 c_ = vec2(c3.x / .20, (c3.y - .42) / .25), ci = floor(c_), cf = fract(c_) - .5; float hg = portHash(ci + gi * 5. + sd); if (c3.y < .42) room = vec3(.55, .57, .58); else if (abs(c3.y - .44) < .02 || c3.y > 1.14 || abs(cf.y + .5) < .06) room = vec3(.60, .62, .62); else { vec3 g1 = kd2 == 8. ? mix(vec3(.50, .06, .05), vec3(.72, .30, .26), hg) : kd2 == 9. ? mix(vec3(.62, .38, .14), hg > .7 ? vec3(.75, .70, .58) : vec3(.46, .20, .08), fract(hg * 5.)) : kd2 == 10. ? mix(vec3(.42, .48, .52), vec3(.66, .70, .72), hg) : mix(vec3(.70, .50, .16), vec3(.72, .74, .76), step(.5, hg)); float d2 = length(cf * vec2(1., kd2 == 11. ? 1.6 : 1.15)); room = mix(vec3(.80, .80, .76), g1 * (1.25 - d2), 1. - smoothstep(kd2 == 11. ? .16 : .38, kd2 == 11. ? .20 : .44, d2)); lit += .9; } } }
            else { float tc = 1.45; c3 = q + d_ * tc; if (tc < t_ && c3.y < .95 && kd2 != 3. && (kd2 < 3.5 || kd2 == 7. || kd2 > 11.5 && kd2 < 12.5) && fract(c3.x / X1 + hs) > .30) { room = mix(vec3(.36, .27, .19), vec3(.62, .60, .55), step(.5, fract(hs * 5.))) * (.55 + .45 * step(.88, c3.y)); t_ = tc; } } }
          if (kd > 3.5 && kd < 5.5) for (int n_ = 0; n_ < 3; n_++) {                                                              // 식탁 다리와 의자(상판만 떠 보이지 않게): 식탁 줄마다 세운 얇은 판
            float tc = .825 + 1.5 * float(n_); if (tc > t_ || tc > D - .25) break; vec3 c3 = q + d_ * tc; float x_ = abs(fract(c3.x / 1.45) - .5) * 1.45, u_ = abs(x_ - .56); if (c3.x < .2 || c3.x > X1 - .2 || c3.y < 0.) continue;
            if (c3.y < .72 && x_ < .035 || c3.y < .05 && x_ < .20) { room = vec3(.16, .16, .17); t_ = tc; break; }
            if (u_ < .17 && (c3.y > .42 && c3.y < .47 || c3.y > .64 && c3.y < .86) || u_ > .13 && u_ < .165 && c3.y < .86) { room = (kd > 4.5 ? vec3(.46, .30, .17) : vec3(.34, .33, .33)) * (c3.y > .6 ? 1.15 : .8); t_ = tc; break; }
          }
          if (kd == 5.) { float tc = D - .85; vec3 c3 = q + d_ * tc; float x_ = abs(c3.x - X1 * .5), w5 = min(X1 * .40, 2.1); if (tc > 1.2 && tc < t_ && x_ < w5 && c3.y > 0.) { if (c3.y < 1.06) { room = c3.y > 1.01 ? vec3(.70, .67, .60) : mix(vec3(.42, .29, .19), vec3(.30, .20, .13), step(.5, fract(c3.x / .22))); t_ = tc; } else if (c3.y < 1.46 && abs(x_ - w5 * .5) < .30) { room = c3.y > 1.40 || c3.y < 1.14 ? vec3(.10) : vec3(.58, .60, .61); t_ = tc; } } }
          if (kd == 15.) for (int n_ = 0; n_ < 2; n_++) {                                                                         // 책상 앞판과 모니터
            float tc = 1.05 + 1.65 * float(n_); if (tc > t_ || tc > D - .3) break; vec3 c3 = q + d_ * tc; float g2 = floor(c3.x / 1.7), x_ = abs(fract(c3.x / 1.7) - .5) * 1.7; if (c3.x < .25 || c3.x > X1 - .25 || c3.y < 0.) continue;
            if (x_ < .68 && c3.y < .74) { room = (c3.y > .70 ? vec3(.62, .54, .42) : vec3(.40, .40, .39)) * (c3.y < .06 ? .4 : 1.); t_ = tc; break; }
            if (x_ < .28 && c3.y > .84 && c3.y < 1.18 || x_ < .03 && c3.y < .86 && c3.y > .74) { room = vec3(.055, .06, .065); t_ = tc; break; }
          }
          if (blank_) {                                                                                                           // 무엇인지 모르는 곳: 물건을 지어내지 않고 가림막 유리·블라인드·커튼·불 꺼진 방으로
            float hb = portHash(vec2(gi * 1.7 + 11., sd)), h5 = portHash(vec2(gi + 3., sd * 1.9 + 7.)); vec2 pf = vec2(um.x - gi * X1, f.y) - off * (hb < .34 ? .01 : .14); float m_ = 0.; vec3 cc = vec3(.6); room *= .34; lit *= .10;
            if (hb < .34) { float y1 = mix(1.30, 2.05, h5); m_ = (1. - smoothstep(y1 - .006, y1 + .006 + a_, pf.y)) * .93; if (h5 > .5) m_ *= 1. - (1. - smoothstep(.012, .012 + a_, abs(pf.y - y1 + .10))) * (1. - far_) * .8; cc = vec3(.66, .70, .71) * (.90 + .10 * portNoise(pf * vec2(.8, .5) + sd)) * (.86 + .14 * smoothstep(0., 1.6, pf.y)); }      // 아래를 가린 뿌연 시트지
            else if (hb < .62) { float y0 = mix(.35, 1.75, h5 * h5); m_ = smoothstep(y0 - .008, y0 + .008 + a_, pf.y); float sl = abs(fract(pf.y / .05) - .5) * 2.; cc = (h5 < .4 ? vec3(.62, .60, .54) : h5 < .75 ? vec3(.56, .58, .59) : vec3(.50, .42, .33)) * (.88 + (1. - far_) * .26 * (sl - .5)); if (abs(pf.y - y0 - .02) < .022) cc *= .72; }      // 내린 블라인드
            else if (hb < .84) { float u_ = pf.x / .115, k5 = portHash(vec2(floor(u_), gi + 5.)); m_ = 1.; cc = (h5 < .5 ? vec3(.63, .62, .57) : vec3(.52, .55, .55)) * (.90 + .10 * k5) * (1. - .26 * (1. - far_) * (1. - smoothstep(.0, .10 + a_ * 8., min(fract(u_), 1. - fract(u_))))) * (.94 + .10 * fract(u_) * (1. - far_)); if (fract(pf.x / X1 + h5) > .90) m_ = 0.; }      // 세로 블라인드(한쪽은 조금 걷혀 있어요)
            room = mix(room, cc * .92, m_); t_ = .2; lit = step(.52, fract(h5 * 7.3)) * (m_ > .5 ? .62 : .22);
            room *= .72; townLit += cc * vec3(1., .88, .70) * lit * uNight * .85 * ins; lit = -.55;
          }
          room *= exp(-t_ * .16); lit += .55; room *= .62;
          townLit += room * lit * mix(vec3(1.), tone, .5) * (.10 + 2.3 * uNight) * step(.12, hs) * ins; if (lit > 1.) room += vec3(.5);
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
        // 4) 벽 두께(옆면·위쪽 그늘·창턱 윗면)
        if (edge < 0.) { bool sideX = e_.x < e_.y; g_ = wallC * (sideX ? .58 : pg.y > r.w ? .34 : .92); glassy = 0.; townLit *= 1. - ins; }
        g_ *= 1. - .42 * (1. - smoothstep(0., .30, r.w - pg.y)) * step(0., edge) * (st == 6 ? 0. : 1.);
        // 5) 난간: 빌라 큰 창 앞 쇠살 · 아파트 베란다 손잡이
        if (guard > .5 && guard < 1.5) { float top = r.z + .72, bar = 1. - smoothstep(.010, .010 + a_, abs(fract(f.x / .12) - .5) * .12), rail = 1. - smoothstep(.022, .022 + a_, min(abs(f.y - top), abs(f.y - r.z - .06))); float gm = max(rail, bar * step(f.y, top) * (1. - smoothstep(.02, .07, px))); g_ = mix(g_, hc < .6 ? vec3(.62, .63, .62) : vec3(.06, .055, .05), gm * step(f.y, top + .03)); glassy *= 1. - gm; townLit *= 1. - gm * step(f.y, top + .03) * ins; }
        if (guard > 1.5) { float rl = 1. - smoothstep(.02, .02 + a_, abs(f.y - r.z - .22)); g_ = mix(g_, vec3(.66, .67, .66), rl * .9); }
      }
      diffuseColor.rgb = mix(diffuseColor.rgb, g_, ins); plGloss = max(plGloss, glassy * ins * .92);
    }
  }
}
#endif`;
export const TOWN_LIGHT = `
#ifdef TOWN
totalEmissiveRadiance += townLit;
#endif`;
