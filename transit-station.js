// INCHEON GO! — 전철역 안 걸어 다니기 (타기 전·내린 뒤)
// 출구 밖 → 계단·에스컬레이터·엘리베이터 → 대합실(충전기·안내판) → 개찰구(카드 찍기) → 방면을 보고 승강장 고르기 → 전광판 보고 열차 타기.
// 내린 뒤에는 거꾸로 걸어 나가요(출구 번호 고르기). 갈아타는 역에는 '갈아타는 곳' 통로가 있어요.
// 역 모양은 두 가지뿐이에요: 지하역(길 아래 대합실, 그 아래 승강장) · 지상역(땅 위 승강장, 선로 위에 걸친 대합실). 이름판·방면·노선 색·출구 안내만 역마다 달라요.
// 그리기 도구(사람·이름판·열차 겉모습)는 transit-cabin.js 의 것을 빌려 써요. transit.js 가 필요할 때 불러와요.
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
const Y1 = -4.5, Y2 = -9.5, EYE = 1.45, SPEED = 3.8, TURN = 2.1;   // 대합실 바닥, 승강장 바닥, 눈높이, 걷는 빠르기(m/s), 조이스틱으로 도는 빠르기(rad/s)
let S = null;
// 방면 이름: 인천 밖으로 이어지는 노선은 데이터의 마지막 역(송내 등) 대신 진짜 방면(서울·의정부 등)으로 — 전광판·안내판·힌트가 같은 말을 하게
const dirName = (d) => (d.toward ? d.toward.replace(/ 방면$/, "") : d.label);

function plate(K, text, w, h, bg, fg, sub) {   // 글자판(한 면)
  const t = K.canvasTex(512, Math.round((512 * h) / w), (x, W, H) => {
    x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle";
    let px = H * (sub ? 0.42 : 0.56); x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > W * 0.92 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; }
    x.fillText(text, W / 2, sub ? H * 0.36 : H / 2);
    if (sub) { let p2 = H * 0.2; x.font = `700 ${p2}px sans-serif`; while (x.measureText(sub).width > W * 0.94 && p2 > 8) { p2 -= 1; x.font = `700 ${p2}px sans-serif`; } x.fillText(sub, W / 2, H * 0.76); }
  });
  return new K.THREE.Mesh(new K.THREE.PlaneGeometry(w, h), new K.THREE.MeshBasicMaterial({ map: t }));
}
const put = (g, m, x, y, z, ry = 0) => { m.position.set(x, y, z); m.rotation.y = ry; g.add(m); return m; };

// 가볍게 그리기: 무늬 없는 단색 재질 덩어리들을 '꼭짓점 색' 하나짜리 덩어리로 합쳐요. 색마다 따로 그리던 것을 한 번에 그려요.
function fuse(THREE, root, min = 3) {
  for (const side of [THREE.DoubleSide, THREE.FrontSide]) {   // 양면 재질(역·차)과 앞면 재질(사람)을 따로 한 덩어리씩
    const pick = [], geos = [];
    for (const c of root.children) { const m = c.material; if (c.isMesh && m && m.isMeshLambertMaterial && !m.map && !m.transparent && !m.vertexColors && m.side === side && !(m.emissive && m.emissive.getHex()) && !c.userData.dyn) pick.push(c); }
    if (pick.length < min) continue;
    for (const c of pick) {
      c.updateMatrix(); const g = c.geometry.index ? c.geometry.toNonIndexed() : c.geometry.clone(); g.applyMatrix4(c.matrix);
      for (const k of Object.keys(g.attributes)) if (k !== "position" && k !== "normal") g.deleteAttribute(k);
      const n = g.attributes.position.count, col = new Float32Array(n * 3), k = c.material.color; for (let i = 0; i < n; i++) { col[i * 3] = k.r; col[i * 3 + 1] = k.g; col[i * 3 + 2] = k.b; }
      g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.setAttribute("aGl", new THREE.BufferAttribute(new Float32Array(n).fill(c.material.userData.gloss ?? 0.1), 1)); geos.push(g);
    }
    const merged = mergeGeometries(geos, false); geos.forEach((g) => g.dispose()); if (!merged) continue;
    for (const c of pick) { c.removeFromParent(); c.geometry.dispose(); }
    root.add(new THREE.Mesh(merged, new THREE.MeshLambertMaterial({ vertexColors: true, side })));
  }
}

// ── 역 안 조명: 천장 등의 모양대로 바닥·벽·사람이 밝아지고, 매끈한 바닥과 쇠·유리에는 등이 비쳐요 ──────────────────
// 진짜 조명 수십 개 대신, 자리(대합실·승강장·통로·터널·계단)마다 등의 배치를 식으로 계산해요. 그래서 땅속에는 햇빛이 들지 않고, 휴대폰에서도 가벼워요.
const LAMP = { flat: { mode: 0, c: [1, 0.945, 0.86] }, beam: { mode: 0, c: [1, 0.965, 0.9] }, lines: { mode: 1, z: 3.2, c: [0.93, 0.975, 1] }, wood: { mode: 1, z: 3.2, c: [1, 0.92, 0.79] }, baffle: { mode: 1, z: 2.7, c: [0.96, 0.98, 1] }, grid: { mode: 2, c: [0.985, 1, 0.93] } };
const LIGHT_HEAD = `uniform vec4 uMode; uniform vec3 uLampC; uniform vec4 uHead; uniform float uGlo; uniform float uTrain; uniform vec3 uWallC; uniform vec3 uBand; varying vec3 vStn; varying float vGl;
float down(float hi, float lo, float x) { return 1. - smoothstep(lo, hi, x); }
float boxIn(vec3 p, vec3 a, vec3 b) { vec3 q = step(a, p) * step(p, b); return q.x * q.y * q.z; }
float hallE(vec3 p, float up, float wl, float dn, float ax) {
  float h = clamp((p.y + 4.5) / 3.4, 0., 1.), d = uMode.x < .5 ? abs(mod(p.x + 2., 4.) - 2.) : uMode.x < 1.5 ? abs(abs(p.z) - uMode.y) : length(max(abs(vec2(mod(p.x + 2., 4.) - 2., mod(p.z, 2.2) - 1.1)) - vec2(1.2, .4), 0.)), pa = .5 + .5 * cos(3.14159 * min(d / 2., 1.)), sideA = max(smoothstep(0., 1.1, 8.05 - abs(p.z)), smoothstep(1.2, 1.8, p.x) * down(4.8, 4.2, p.x));
  return up * (.66 + .30 * pa) * mix(.60, 1., sideA) + wl * mix(.44, .92, smoothstep(0., .72, h)) * (.86 + .26 * pa * smoothstep(.35, 1., h)) * (1. - .22 * smoothstep(.9, 1., h)) * (1. - .07 * ax) + dn * (.50 + .55 * exp(-d * 2.4)) * mix(.75, 1., sideA);
}
float lampHall(vec2 q, float b) {
  float edge = down(6.05 + b, 5.85 - b, abs(q.y)) * smoothstep(-21.6 - b, -21.6 + b, q.x) * down(5.6 + b, 5.6 - b, q.x);
  if (uMode.x < .5) return down(.14 + b, .08 - min(b, .07), abs(mod(q.x + 2., 4.) - 2.)) * edge;
  if (uMode.x < 1.5) return down(.15 + b, .09 - min(b, .08), abs(abs(q.y) - uMode.y)) * smoothstep(-21.6 - b, -21.6 + b, q.x) * down(5.6 + b, 5.6 - b, q.x);
  return down(1.32 + b, 1.24 - b, abs(mod(q.x + 2., 4.) - 2.)) * down(.46 + b, .38 - b, abs(mod(q.y, 2.2) - 1.1)) * step(abs(q.y), 4.4) * smoothstep(-21.6 - b, -21.6 + b, q.x) * down(5.6 + b, 5.6 - b, q.x);
}`;
const LIGHT_BODY = `
  { vec3 p = vStn, nw = inverseTransformDirection(normal, viewMatrix), vw = normalize(cameraPosition - p), r = reflect(-vw, nw);
    float up = max(nw.y, 0.), dn = max(-nw.y, 0.), wl = 1. - abs(nw.y), ug = uMode.w, E = -1., S = 0., fr = pow(clamp(1. - dot(nw, vw), 0., 1.), 3.), gl = max(uGlo, vGl); vec3 add = vec3(0.); vec4 mir = vec4(0.); float tun = 1.;
    float hall = boxIn(p, vec3(-22.25, -4.95, -8.25), vec3(6.25, -.88, 8.25)), cor = boxIn(p, vec3(-36.3, -4.85, -2.25), vec3(-22.25, -1.65, 2.25)), low = step(p.y, -4.78) * step(-11.1, p.y) * step(abs(p.z), 9.35);
    float px = step(-34.35, p.x) * step(p.x, 14.35), under = step(-22.3, p.x) * step(p.x, 6.3); if (ug < .5) px *= max(under, step(4.6, abs(p.z)));
    if (uTrain > .5 && abs(abs(p.z) - 3.3) < 1.38 && p.y > -9.53 && p.y < -7.21) E = up * .84 + wl * mix(.66, .92, clamp((p.y + 9.5) / 2.2, 0., 1.)) + dn * .72;   // 열차 안: 땅속에서도 환해요
    else if (hall > .5) {
      E = hallE(p, up, wl, dn, abs(nw.x));
      if (r.y > .03) { float t = (-1.14 - p.y) / r.y; vec2 q = p.xz + r.xz * t; S = lampHall(q, .03 + t * mix(.10, .018, gl)); }
      if (up > .5 && gl > .3) {   // 매끈한 바닥에 비친 벽과 노선 색 띠
        float tz = (8. * sign(r.z) - p.z) / (abs(r.z) < .001 ? .001 : r.z), tx = ((r.x < 0. ? -22. : 6.) - p.x) / (abs(r.x) < .001 ? .001 : r.x), hx = p.x + r.x * tz, hy = p.y + 4.5 + r.y * min(tz, tx), bd = down(1.7, 1.3, hx) * (1. - smoothstep(-17.4, -16.9, hx) * down(-7.8, -8.2, hx)); vec3 rc = mix(mix(uWallC * mix(.34, .8, smoothstep(0., 2.2, hy)), uBand * .8, smoothstep(.86, .98, hy) * down(1.3, 1.18, hy) * step(tz, tx) * bd), vec3(.62), smoothstep(3.1, 3.6, hy));
        mir = vec4(rc, clamp(fr * gl * .62, 0., .5)); }
    } else if (cor > .5) {
      float h = clamp((p.y + 4.5) / 2.6, 0., 1.), d = abs(mod(p.x + 36.5, 5.) - 2.5); E = up * (.68 + .30 * exp(-d * .8)) + wl * mix(.46, .88, h) * (.82 + .3 * exp(-d * .9)) + dn * (.45 + .6 * exp(-d * 2.));
      if (r.y > .03) { float t = (-1.94 - p.y) / r.y; vec2 q = p.xz + r.xz * t; float b = .03 + t * mix(.10, .02, gl); S = down(.13 + b, .07 - min(b, .06), abs(mod(q.x + 36.5, 5.) - 2.5)) * down(1.25 + b, 1.1 - b, abs(q.y)); }
    } else if (low * px > .5) {
      float h = clamp((p.y + 9.5) / 4.6, 0., 1.), d = abs(abs(p.z) - 7.2), tr = down(5.0, 4.5, abs(p.z)), bed = down(-9.6, -10.3, p.y);
      E = up * (.66 + .34 * exp(-d * d * .30)) + wl * mix(.46, .94, smoothstep(0., .8, h)) + dn * (.36 + .7 * exp(-d * 1.5)); E *= mix(1., .62, tr) * mix(1., .46, bed); if (ug < .5) E = E * .60 + mix(.34, .50, 1. - under) * mix(1., .8, tr);
      if (r.y > .03) { float t = ((ug < .5 && under < .5 ? -6.08 : -5.05) - p.y) / r.y; vec2 q = p.xz + r.xz * t; float b = .03 + t * mix(.10, .018, gl); S = down(.16 + b, .09 - min(b, .08), abs(abs(q.y) - 7.2)) * down(2.42 + b, 2.3 - b, abs(mod(q.x + 2.5, 5.) - 2.5)) * step(-34., q.x) * step(q.x, 14.) * (1. - step(-17.6, q.x) * step(q.x, -7.4)); }
      if (up > .5 && gl > .3) { float tz = ((r.z * p.z > 0. ? 9. : 5.) * sign(p.z) - p.z) / (abs(r.z) < .001 ? .001 : r.z), hy = p.y + 9.5 + r.y * tz, out9 = step(0., r.z * p.z); vec3 rc = mix(uWallC * mix(.3, .8, smoothstep(0., 2., hy)), uBand * .8, out9 * smoothstep(.86, .98, hy) * down(1.3, 1.18, hy)); mir = vec4(mix(vec3(.55, .62, .66), rc, ug > .5 ? 1. : .3), clamp(fr * gl * .5, 0., .42) * step(hy, 4.4)); }
    } else if (ug > .5 && low > .5) {   // 터널: 띄엄띄엄 벽등
      float dx = mod(p.x + 2., 12.) - 6.; vec3 l = vec3(-dx, -7.2 - p.y, sign(p.z) * 4.75 - p.z); float l2 = dot(l, l); tun = .12; E = .035 + (.35 + .65 * max(dot(nw, normalize(l)), 0.)) * 1.5 / (1. + l2 * .55);
    } else if (ug > .5 && p.y < -.03 && p.y > -4.95 && abs(p.x) < 15.) {   // 출구 계단: 아래는 역의 불빛, 위로 갈수록 햇빛
      float k = clamp((p.y + 4.5) / 4.5, 0., 1.), e = max(p.x - 6.25, abs(p.z) - 8.25); vec3 pc = vec3(min(p.x, 6.25), min(p.y, -1.2), clamp(p.z, -8.25, 8.25)); outgoingLight = mix(diffuseColor.rgb * uLampC * .97 * mix(hallE(pc, up, wl, dn, abs(nw.x)), .72 * up + .64 * wl + .42 * dn, smoothstep(0., 2.6, e)), outgoingLight, smoothstep(.1, .95, k) * smoothstep(0., 2.6, e));
    }
    if (E < 0. && low < .5) outgoingLight = max(outgoingLight, diffuseColor.rgb * dn * .60);   // 바깥 지붕 밑: 땅에서 되비친 빛
    if (low > .5) for (int i = 0; i < 2; i++) { float s = i == 0 ? -1. : 1., on = i == 0 ? uHead.y : uHead.w, a = (p.x - (i == 0 ? uHead.x : uHead.z)) * -s; if (on > .01 && a > .6 && uTrain < .5) add += vec3(1., .93, .78) * on * smoothstep(.6, 6., a) * exp(-a * .034) * down(8.6, .4, abs(p.z - s * 3.3)) * mix(1., .14, step(5.03, abs(p.z))) * (.35 + .65 * max(-nw.x * -s, up)); }   // 들어오는 열차의 전조등
    if (E >= 0.) {
      outgoingLight = diffuseColor.rgb * (uLampC * E * .97 + add) + totalEmissiveRadiance;
      outgoingLight = mix(outgoingLight, mir.rgb * uLampC, mir.a); outgoingLight += uLampC * S * gl * (.15 + .8 * fr) + uLampC * (r.y > 0. ? .40 : .24) * gl * fr * .34 * (1. - step(.001, mir.a)) * tun;
      if (diffuseColor.a < .6) diffuseColor.a = min(.9, diffuseColor.a * .58 + S * .35 + fr * .34);
    } }
`;
/** 역의 재질에 조명을 입혀요. 사람 재질은 열차 안과 함께 쓰니 복사본에 입혀요 */
function lightUp(THREE, root, U, seen, train = 0) {
  root.traverse((o) => {
    if (!o.isMesh || Array.isArray(o.material) || !o.material.isMeshLambertMaterial || o.material.userData.stn) return; let m = seen.get(o.material);
    if (!m) { m = o.material.clone(); delete m.userData.lux; m.userData.stn = true; const glo = { value: m.vertexColors ? 0 : m.userData.gloss ?? 0.1 };
      m.onBeforeCompile = (s) => { Object.assign(s.uniforms, U, { uGlo: glo, uTrain: { value: train } }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute float aGl; varying vec3 vStn; varying float vGl;").replace("#include <project_vertex>", "#include <project_vertex>\nvStn = (modelMatrix * vec4(transformed, 1.)).xyz; vGl = aGl;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + LIGHT_HEAD).replace("#include <opaque_fragment>", LIGHT_BODY + "#include <opaque_fragment>"); };
      m.customProgramCacheKey = () => "station"; seen.set(o.material, m); }
    o.material = m;
  });
}

// ── 역마다 다른 모습: 노선마다 역 안(벽·바닥·천장)이 다르고, 동네마다 역 밖(건물·가게·길 바닥)이 달라요. 같은 노선·동네 안에서도 역 이름으로 조금씩 바꿔요 ──
const shade = (hex, f) => "#" + [1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(hex.slice(i, i + 2), 16) * f))).toString(16).padStart(2, "0")).join("");
const INSIDE = {   // 노선별 역 안: [벽 위, 벽 아래], 줄눈, 타일 크기(m), 바닥, 천장, 천장 모양(top), 바닥 안내선(guide)
  line1: { wall: ["#f6f4ee", "#e9e5da"], joint: "#a9a396", wtile: [0.3, 0.3], floor: "#bdb8ad", ceil: "#e6e3d9", top: "beam" },                  // 경인선: 작은 네모 타일, 콘크리트 보
  icn1: { wall: ["#efe3cf", "#dfd0b6"], joint: "#c4b598", wtile: [1.2, 0.6], floor: "#dcd9d2", ceil: "#f5f5f2", top: "flat" },                    // 인천 1호선: 베이지 돌판
  icn2: { wall: ["#fafbfc", "#eef1f3"], joint: "#c2cbd3", wtile: [1.2, 2.4], floor: "#d9dde0", ceil: "#fbfbfb", top: "lines", guide: true },      // 인천 2호선: 흰 금속판, 긴 조명 줄
  suin: { wall: ["#f4eedb", "#e6dcbf"], joint: "#c9bd98", wtile: [0.6, 0.6], floor: "#d3c8ae", ceil: "#f1ede0", top: "wood", guide: true },       // 수인분당선: 나무 살 천장
  line7: { wall: ["#dcdbd0", "#c9c8ba"], joint: "#a5a493", wtile: [0.9, 0.9], floor: "#b7b5a8", ceil: "#e2e2da", top: "grid" },                   // 7호선: 회색 돌, 격자 천장
  arex: { wall: ["#dfe6ec", "#cbd6df"], joint: "#a9b6c1", wtile: [2.4, 1.2], floor: "#8f969c", ceil: "#d5dbe0", top: "baffle", guide: true },     // 공항철도: 넓은 금속판, 짙은 바닥, 매달린 판
};
const OUTSIDE = {   // 동네별 역 밖: 건물(벽, 유리 둘, 불 켠 창, 창틀), 높이 배수, 가게, 길 바닥
  town: { hK: 1, bld: [["#d9d2c4", ["#6f8fa8", "#9fb9cc"], "#ffe6a3", "#b9b2a4"], ["#b9c1c8", ["#4f7391", "#86a9c4"], "#fff0c0", "#8f989f"], ["#cbb7a2", ["#5c7a8f", "#8fa9ba"], "#ffdf9a", "#a8937e"], ["#8fa3b3", ["#3d6585", "#7aa3c2"], "#fff3cf", "#6f8494"], ["#e3e0d8", ["#7a96aa", "#a9c0d0"], "#ffe9b0", "#c4c0b6"]], shops: ["빵집", "약국", "문구점", "분식", "꽃집", "서점", "카페", "과일가게", "안경점", "미용실"], ground: "#c9c5bd" },
  old: { hK: 0.55, bld: [["#a8553f", ["#5d7486", "#8fa4b3"], "#ffd98a", "#7a3c2c"], ["#c9a36b", ["#607a8a", "#93a9b5"], "#ffe2a0", "#9a7a4a"], ["#e6dcc4", ["#6c8597", "#9db3c0"], "#ffe6a3", "#bdb195"], ["#7d4a3a", ["#566d7d", "#8499a6"], "#ffd486", "#5c3428"], ["#bdb6a8", ["#647d8e", "#96acb9"], "#ffe9b0", "#989080"]], shops: ["중국집", "헌책방", "사진관", "찻집", "시계방", "양복점", "떡집", "철물점", "분식", "서점"], ground: "#c6b7a3" },
  songdo: { hK: 1.9, bld: [["#9fb4c4", ["#3f6f95", "#7fb0d2"], "#fff3cf", "#7e94a5"], ["#c5d2db", ["#4a7a9d", "#8cb9d6"], "#fff0c0", "#9fb0bc"], ["#7f9bb0", ["#345f82", "#6f9fc2"], "#fff6da", "#627f94"], ["#dfe6ea", ["#5a88a8", "#9cc3db"], "#ffeebc", "#b9c4cb"], ["#6f8ca3", ["#2f5878", "#6696ba"], "#fff3cf", "#566f84"]], shops: ["카페", "편의점", "빵집", "서점", "안경점", "꽃집", "은행", "병원", "약국", "식당"], ground: "#d2d3d1" },
  airport: { hK: 0.7, bld: [["#dfe5ea", ["#5a88a8", "#a5cbe2"], "#fff3cf", "#b3bec6"], ["#cfd8df", ["#4f7d9e", "#94bdd8"], "#fff0c0", "#a3aeb7"], ["#eef1f3", ["#6a93b0", "#b0d0e3"], "#ffeebc", "#c2cad0"], ["#bfcbd4", ["#44708f", "#86afcb"], "#fff6da", "#96a3ad"], ["#e6eaed", ["#5f8ba9", "#a2c6dc"], "#fff3cf", "#b8c1c8"]], shops: ["안내소", "환전소", "여행사", "편의점", "카페", "식당", "기념품", "약국", "서점", "빵집"], ground: "#d6d7d6" },
  sea: { hK: 0.6, bld: [["#eef2f4", ["#5c89a6", "#9ec3d9"], "#ffe9b0", "#c0c9ce"], ["#cfe0ea", ["#4c7a99", "#8db6cf"], "#fff0c0", "#a2b6c2"], ["#f1e6d2", ["#688aa0", "#a3bfcf"], "#ffe2a0", "#c7b999"], ["#b9d3de", ["#427090", "#82adc8"], "#fff3cf", "#8fa9b5"], ["#e9e2d6", ["#6f8fa3", "#a8c1cf"], "#ffe6a3", "#bfb6a6"]], shops: ["횟집", "어시장", "건어물", "칼국수", "낚시가게", "카페", "편의점", "분식", "빵집", "약국"], ground: "#cfcbc0" },
  apt: { hK: 1.5, bld: [["#e4dccb", ["#6f8fa8", "#a3bccd"], "#ffe6a3", "#c2b9a6"], ["#d8d2c4", ["#688aa2", "#9cb6c8"], "#fff0c0", "#b5ad9d"], ["#cfd6dc", ["#5b819c", "#93b2c8"], "#ffeebc", "#a8b1b8"], ["#e9e3d6", ["#7393aa", "#a8c0d0"], "#ffe9b0", "#c8c0b0"], ["#d2c8b6", ["#62859d", "#98b3c5"], "#ffe2a0", "#aea390"]], shops: ["빵집", "약국", "문구점", "분식", "꽃집", "세탁소", "카페", "과일가게", "학원", "미용실"], ground: "#cbc8c1" },
};
const AREA = { old: "인천,동인천,도원,제물포,도화,신포,숭의", songdo: "송도달빛축제공원,국제업무지구,센트럴파크,인천대입구,지식정보단지,테크노파크,캠퍼스타운,청라국제도시", airport: "인천공항2터미널,인천공항1터미널,공항화물청사,운서,영종", sea: "소래포구,월곶", town: "부평,부평시장,부평구청,주안,인천터미널,예술회관,인천시청,간석오거리,석바위시장,모래내시장,가정중앙시장,송내,상동,계산,작전,동암,간석,백운,송도,문학경기장" };
function themeFor(cfg) {
  const n = cfg.name || "", ln = cfg.lineName || ""; let h = 7; for (const ch of n) h = (h * 31 + ch.charCodeAt(0)) % 9973;
  const lk = cfg.kind === "stop" ? "icn1" : ln.includes("경인") ? "line1" : ln.includes("2호선") ? "icn2" : ln.includes("수인") ? "suin" : ln.includes("7호선") ? "line7" : ln.includes("공항철도") ? "arex" : "icn1";
  const ek = Object.keys(AREA).find((k) => AREA[k].split(",").includes(n)) || (cfg.kind === "stop" ? ["town", "apt", "old", "apt"][h % 4] : "apt");
  const I = INSIDE[lk], f = [1, 0.955, 1.02][h % 3];   // 같은 노선이라도 역마다 벽 밝기와 노선색 물들임이 조금 달라요
  return { key: lk + "/" + ek, h, wall: I.wall.map((c) => shade(c, f)), joint: I.joint, wtile: I.wtile, tint: [0.05, 0.1, 0.16][(h >> 2) % 3], floor: shade(I.floor, [1, 0.96][(h >> 4) % 2]), ceil: I.ceil, top: cfg.kind === "stop" ? "flat" : I.top, guide: I.guide, ...OUTSIDE[ek] };
}
// 질감: 그림판에 그린 타일·돌·아스팔트·건물 창 무늬. 재질의 userData.tile = [가로 m, 세로 m] 만큼마다 되풀이돼요(상자를 만들 때 크기에 맞춰 무늬 좌표를 늘려요).
function textures(K, color, TH) {
  const { THREE } = K; let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const mk = (w, h, draw, tile, o = {}) => { const t = K.canvasTex(w, h, draw); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; const m = new THREE.MeshLambertMaterial({ map: t, side: THREE.DoubleSide, ...o }); m.userData.tile = tile; return m; };
  const speck = (x, W, H, n, cols, big = 2) => { for (let i = 0; i < n; i++) { x.fillStyle = cols[i % cols.length]; x.globalAlpha = 0.2 + rnd() * 0.5; x.fillRect(rnd() * W, rnd() * H, 1 + rnd() * big, 1 + rnd() * big); } x.globalAlpha = 1; };
  const joint = (x, W, H, c, w = 2) => { x.fillStyle = c; x.fillRect(0, 0, W, w); x.fillRect(0, 0, w, H); };
  const stone = (base, cols, jc, tile, n = 900) => mk(128, 128, (x, W, H) => { x.fillStyle = base; x.fillRect(0, 0, W, H); speck(x, W, H, n, cols); joint(x, W, H, jc); }, tile);
  const lk = TH.key.split("/")[0], KIND = { icn1: "stone", icn2: "metal", suin: "stone", line7: "stone", arex: "metal", line1: "tile" }[lk] || "stone";
  const clad = (N, px, tile, c0, c1, jc, kind, vary, tint = 0) => mk(px, px, (x, W, H) => {   // 판을 N×N 장 깔아요: 장마다 색이 조금씩 다르고, 이음매는 한쪽이 밝고 한쪽이 어두워요
    const w = W / N, h = H / N;
    for (let r = 0; r < N; r++) for (let q = 0; q < N; q++) {
      const f = 1 + (rnd() - 0.5) * vary, X = q * w, Y = r * h, g = x.createLinearGradient(0, Y, 0, Y + h); g.addColorStop(0, shade(c0, Math.min(1.12, f))); g.addColorStop(1, shade(c1, Math.min(1.12, f))); x.fillStyle = g; x.fillRect(X, Y, w + 1, h + 1);
      if (kind === "metal") { for (let k = 0; k < w; k += 2) { x.fillStyle = rnd() < 0.5 ? "rgba(255,255,255,.05)" : "rgba(40,60,80,.022)"; x.fillRect(X + k, Y, 1, h); } }
      else if (kind === "tile") { x.fillStyle = "rgba(255,255,255,.35)"; x.fillRect(X + w * 0.12, Y + h * 0.1, w * 0.5, h * 0.07); }
      else for (let k = 0; k < (w * h) / 26; k++) { const v = rnd(); x.fillStyle = v < 0.45 ? "rgba(90,74,52,.13)" : v < 0.8 ? "rgba(255,255,255,.26)" : "rgba(60,55,50,.17)"; x.fillRect(X + rnd() * w, Y + rnd() * h, 1 + rnd() * 1.4, 1 + rnd() * 1.4); }
    }
    if (tint) { x.fillStyle = color; x.globalAlpha = tint; x.fillRect(0, 0, W, H); x.globalAlpha = 1; }
    const j = Math.max(1, px / 340); for (let k = 0; k < N; k++) { x.fillStyle = jc; x.fillRect(0, k * h, W, j * 1.5); x.fillRect(k * w, 0, j * 1.5, H); x.fillStyle = "rgba(255,255,255,.4)"; x.fillRect(0, k * h + j * 1.5, W, j * 0.8); x.fillRect(k * w + j * 1.5, 0, j * 0.8, H); }
  }, [tile[0] * N, tile[1] * N]);
  const facade = (wall, glass, lit, frame) => mk(256, 256, (x, W, H) => {
    x.fillStyle = wall; x.fillRect(0, 0, W, H); speck(x, W, H, 500, ["#00000022", "#ffffff22"], 3);
    for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { const wx = 14 + c * 84, wy = 22 + r * 128; x.fillStyle = frame; x.fillRect(wx - 3, wy - 3, 62, 86); const g = x.createLinearGradient(0, wy, 0, wy + 80); const on = rnd() < 0.22; g.addColorStop(0, on ? lit : glass[0]); g.addColorStop(1, on ? lit : glass[1]); x.fillStyle = g; x.fillRect(wx, wy, 56, 80); x.fillStyle = frame; x.fillRect(wx + 27, wy, 2, 80); x.fillStyle = "#ffffff30"; x.fillRect(wx + 4, wy + 4, 8, 60); }
    x.fillStyle = "#00000018"; x.fillRect(0, 124, W, 4); x.fillRect(0, 252, W, 4);
  }, [7.2, 6.4]);
  return {
    floor: clad(4, 512, [0.8, 0.8], shade(TH.floor, 1.02), shade(TH.floor, 0.99), shade(TH.floor, 0.76), "stone", 0.07), floor2: clad(4, 256, [0.6, 0.6], shade(TH.floor, 0.95), shade(TH.floor, 0.93), shade(TH.floor, 0.72), "stone", 0.06),
    plat: clad(4, 512, [0.6, 0.6], "#d4d2cc", "#cfcdc7", "#a5a199", "stone", 0.07), step: stone("#bfc1c2", ["#a3a6a8", "#dcdedf", "#8d9092"], "#9da0a2", [0.9, 0.9], 700),
    wall: clad(lk === "line1" ? 8 : lk === "suin" || lk === "line7" ? 4 : 2, 512, TH.wtile, TH.wall[0], TH.wall[1], TH.joint, KIND, KIND === "metal" ? 0.035 : 0.075, TH.tint * (KIND === "metal" ? 0.55 : 1)),
    ceil: mk(256, 256, (x, W, H) => { x.fillStyle = TH.ceil; x.fillRect(0, 0, W, H); x.fillStyle = shade(TH.ceil, 0.86); for (let k = 0; k < 16; k++) x.fillRect(0, 5 + k * 16, W, 3); x.fillStyle = "rgba(255,255,255,.55)"; for (let k = 0; k < 16; k++) x.fillRect(0, 8 + k * 16, W, 1); x.fillStyle = shade(TH.ceil, 0.8); for (let k = 0; k < 2; k++) x.fillRect(k * 128, 0, 2, H); }, [2.4, 2.4]),
    yellow: mk(64, 64, (x, W, H) => { x.fillStyle = "#f5c518"; x.fillRect(0, 0, W, H); x.fillStyle = "#d6a700"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.arc(8 + i * 16, 8 + j * 16, 4.5, 0, 7); x.fill(); } x.fillStyle = "#fbe07a"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.arc(7 + i * 16, 7 + j * 16, 2, 0, 7); x.fill(); } }, [0.3, 0.3]),
    ground: mk(128, 128, (x, W, H) => { x.fillStyle = TH.ground; x.fillRect(0, 0, W, H); const cols = [shade(TH.ground, 0.97), shade(TH.ground, 1.04), shade(TH.ground, 0.93), shade(TH.ground, 1.01)]; for (let r = 0; r < 8; r++) for (let c = 0; c < 4; c++) { x.fillStyle = cols[Math.floor(rnd() * 4)]; x.fillRect(c * 32 + (r % 2 ? 16 : 0) - 16, r * 16, 31, 15); x.fillRect(c * 32 + (r % 2 ? 16 : 0) + 112, r * 16, 31, 15); } speck(x, W, H, 300, ["#aaa59c", "#e0dbd2"]); }, [1.6, 1.6]),
    asphalt: mk(256, 256, (x, W, H) => { x.fillStyle = "#3c3f43"; x.fillRect(0, 0, W, H); speck(x, W, H, 5200, ["#47494d", "#34373a", "#505357"]); }, [3, 3]),
    concrete: mk(128, 128, (x, W, H) => { x.fillStyle = "#c6c8c9"; x.fillRect(0, 0, W, H); speck(x, W, H, 600, ["#b4b6b7", "#d6d8d9"], 3); }, [2.4, 2.4]),
    gravel: mk(128, 128, (x, W, H) => { x.fillStyle = "#8d887f"; x.fillRect(0, 0, W, H); speck(x, W, H, 2200, ["#6f6a62", "#a9a49a", "#5d5952", "#bab4aa"], 3); }, [1.5, 1.5]),
    bed: mk(128, 128, (x, W, H) => { x.fillStyle = "#4a4d50"; x.fillRect(0, 0, W, H); speck(x, W, H, 1600, ["#5a5d60", "#3a3d40", "#626568"], 3); x.fillStyle = "#00000014"; x.fillRect(0, 0, W, 2); }, [2.4, 2.4]),
    esc: mk(64, 64, (x, W, H) => { x.fillStyle = "#737b83"; x.fillRect(0, 0, W, H); x.fillStyle = "#4a5057"; for (let k = 0; k < 16; k++) x.fillRect(k * 4, 0, 1.5, H); }, [0.4, 0.4]),
    tunnel: mk(64, 64, (x, W, H) => { x.fillStyle = "#2c3035"; x.fillRect(0, 0, W, H); speck(x, W, H, 200, ["#383c41", "#22252a"], 3); x.fillStyle = "#1b1d20"; x.fillRect(0, 20, W, 2); x.fillRect(0, 26, W, 1.5); }, [3, 3]),
    bld: TH.bld.map((v) => facade(...v)),
  };
}
// 출구: 지하역은 동(1)·북(2)·남(3) 세 곳, 지상역은 북(1)·남(2) 두 곳. 대합실 벽을 뚫고 계단이 길까지 이어져요.
const exitDirs = (surface) => (surface ? ["N", "S"] : ["E", "N", "S"]);

function build(K, cfg) {
  const { THREE, box, mat } = K, root = new THREE.Group(), st = new THREE.Group(), dyn = new THREE.Group(); root.add(st, dyn);
  const STOP = cfg.kind === "stop", YS = cfg.surface && !STOP ? Y2 : 0, UG = !cfg.surface || STOP;
  const TH = themeFor(cfg), TX = textures(K, cfg.color, TH);
  const M = { floor: TX.floor, floor2: TX.floor2, plat: TX.plat, wall: TX.wall, dark: TX.tunnel, steel: mat(0xb4bbc1), ceil: TX.ceil, line: mat(cfg.color), yellow: TX.yellow, ground: TX.ground, step: TX.step, asphalt: TX.asphalt, concrete: TX.concrete, bed: TX.bed, lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }), glass: new THREE.MeshLambertMaterial({ color: 0xbfe0ea, transparent: true, opacity: 0.3 }), bld: TX.bld, bench: mat(0x8a6a4a), green: mat(0x4f9a4a), green2: mat(0x6fb35f), gravel: TX.gravel, esc: TX.esc, belt: mat(0x15181b), machine: mat(0x2f6fb5), lift: mat(0x9aa9b4), white: mat(0xf7f8f8), skirt: mat(0x5a5f64), nose: mat(0xf5c518), paint: new THREE.MeshBasicMaterial({ color: 0xf3f4f4 }), red: mat(0xd8382e), blue: mat(0x2f6fb5), black: mat(0x1c1f22) };
  const gloss = { floor: { arex: 0.95, icn2: 0.9, line1: 0.5 }[TH.key.split("/")[0]] ?? 0.78, floor2: 0.7, plat: 0.72, step: 0.3, wall: { icn2: 0.6, arex: 0.65, line1: 0.45, line7: 0.4 }[TH.key.split("/")[0]] ?? 0.25, steel: 0.85, line: 0.35, glass: 0.95, lift: 0.7, machine: 0.5, white: 0.3, black: 0.4, red: 0.45, blue: 0.45, yellow: 0.12, dark: 0.1 };
  for (const k in gloss) if (M[k]) M[k].userData.gloss = gloss[k]; M.lamp.toneMapped = false;
  const feet = [];   // 바닥에 닿은 물건들: 밑동 둘레에 옅은 그림자를 깔아요
  const B = (x0, x1, y0, y1, z0, z1, m, g = st) => {
    if (g === st && y1 - y0 > 0.25 && !m.transparent && Math.abs(x1 - x0) < 6 && Math.abs(z1 - z0) < 6 && Math.abs((x1 - x0) * (z1 - z0)) > 0.008 && [YS, Y1, Y2].some((v) => Math.abs(y0 - v) < 0.02)) feet.push([Math.min(x0, x1), Math.max(x0, x1), Math.min(z0, z1), Math.max(z0, z1), y0, y1 - y0]);
    const w = Math.abs(x1 - x0), h = y1 - y0, d = Math.abs(z1 - z0), b = box(g, w, h, d, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m), t = m.userData?.tile;
    if (t) { const uv = b.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) { const f = i >> 2; uv.setXY(i, (uv.getX(i) * (f < 2 ? d : w)) / t[0], (uv.getY(i) * (f < 2 ? h : f < 4 ? d : h)) / t[1]); } }
    return b;
  };
  const grounded = () => {
  try {
    const P = [], C = [], I = []; for (const [x0, x1, z0, z1, y, h] of feet) {
      const r = Math.min(0.5, 0.12 + h * 0.3, 0.1 + Math.min(x1 - x0, z1 - z0)), a = Math.min(0.5, 0.26 + h * 0.16), xs = [x0 - r, x0 - r * 0.38, x0, x1, x1 + r * 0.38, x1 + r], zs = [z0 - r, z0 - r * 0.38, z0, z1, z1 + r * 0.38, z1 + r], k = [0, 0.36, 1, 1, 0.36, 0], n = P.length / 3; if (!STOP && Math.abs(y - Y2) < 0.02) for (let i = 0; i < 6; i++) if (Math.abs(z0) > 4.5 && Math.abs(z0) < 9.5) zs[i] = z0 > 0 ? Math.max(5.02, zs[i]) : Math.min(-5.02, zs[i]);   // 선로 위로는 넘어가지 않게
      if (!STOP && Math.abs(y - Y1) < 0.02 && x0 < -17 && x1 >= -17.05 && x1 < -16.9) for (let i = 0; i < 6; i++) xs[i] = Math.min(-17.02, xs[i]);   // 계단 구멍 위로도
      for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { P.push(xs[i], y + 0.0135, zs[j]); C.push(0, 0, 0, a * k[i] * k[j]); }
      for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) { const p = n + i * 6 + j; if ((i < 2) === (j < 2)) I.push(p, p + 1, p + 6, p + 1, p + 7, p + 6); else I.push(p, p + 7, p + 6, p, p + 1, p + 7); }
    }
    if (P.length) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); const o = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide })); root.add(o); }
  } catch (e) { console.warn("station feet", e); }
  };
  const crowns = new THREE.Group(), marks = new THREE.Group(); root.add(crowns, marks);   // 나무 잎·바닥 화살표: 따로 모아 한 덩어리로 합쳐요
  const soft = (stops, w = 64, h = 64, radial = true) => K.canvasTex(w, h, (g) => { const r = radial ? g.createRadialGradient(w / 2, h / 2, 1, w / 2, h / 2, w / 2 - 1) : g.createLinearGradient(0, 0, 0, h); stops.forEach(([o, c]) => r.addColorStop(o, c)); g.fillStyle = r; g.fillRect(0, 0, w, h); });
  const blobMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: soft([[0, "rgba(0,0,0,.42)"], [0.55, "rgba(0,0,0,.2)"], [1, "rgba(0,0,0,0)"]]) });
  const poolMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, map: soft([[0, "rgba(255,250,235,.22)"], [1, "rgba(255,250,235,0)"]]) });
  const aoMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: soft([[0, "rgba(0,0,0,.3)"], [1, "rgba(0,0,0,0)"]], 4, 64, false) });
  const shadeMat = new THREE.MeshBasicMaterial({ color: 0x1b2430, transparent: true, opacity: 0.17, depthWrite: false });
  const flat = (m, x, y, z, w, d, rz = 0) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.rotation.z = rz; o.position.set(x, y, z); marks.add(o); return o; };
  const blob = (x, y, z, w, d = w) => flat(blobMat, x, y + 0.022, z, w, d);   // 발밑 그림자
  const mural = (x, y, z, ry, w, h, k) => {   // 역마다 다른 벽화: 역 이름으로 색과 물결 모양을 정해요
    let sd = 0; for (const ch of cfg.name) sd = (sd * 31 + ch.charCodeAt(0)) % 9973; sd += k * 17; const r = () => (sd = (sd * 16807 + 11) % 2147483647) / 2147483647, hue = Math.floor(r() * 360);
    const t = K.canvasTex(512, Math.round((512 * h) / w), (g, W, H) => {
      const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, `hsl(${hue},55%,88%)`); bg.addColorStop(1, `hsl(${(hue + 40) % 360},60%,94%)`); g.fillStyle = bg; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 5; i++) { g.fillStyle = i % 2 ? cfg.color : `hsl(${(hue + i * 47) % 360},62%,${52 + i * 6}%)`; g.globalAlpha = 0.55; const base = H * (0.45 + i * 0.12), amp = 14 + r() * 22, ph = r() * 6, fr = 0.008 + r() * 0.012; g.beginPath(); g.moveTo(0, H); for (let px = 0; px <= W; px += 8) g.lineTo(px, base + Math.sin(px * fr + ph) * amp); g.lineTo(W, H); g.closePath(); g.fill(); }
      g.globalAlpha = 0.8; for (let i = 0; i < 7; i++) { g.fillStyle = i % 3 ? "#ffffff" : `hsl(${(hue + 180) % 360},70%,60%)`; g.beginPath(); g.arc(r() * W, r() * H * 0.5, 6 + r() * 20, 0, 7); g.fill(); }
      g.globalAlpha = 0.92; g.fillStyle = "#16222e"; g.textAlign = "left"; let px = 64; g.font = `900 ${px}px sans-serif`; while (g.measureText(cfg.name).width > W * 0.8 && px > 20) { px -= 4; g.font = `900 ${px}px sans-serif`; } g.fillText(cfg.name, 22, px + 10); g.font = "700 18px sans-serif"; g.fillText(`${cfg.lineName} · 우리 동네 역`, 24, px + 38); g.globalAlpha = 1;
    });
    const n = [Math.sin(ry), Math.cos(ry)]; put(st, new THREE.Mesh(new THREE.PlaneGeometry(w + 0.16, h + 0.16), M.white), x, y, z, ry); put(st, new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t })), x + n[0] * 0.012, y, z + n[1] * 0.012, ry);
  };
  const walkers = [], walker = (seed, pts, once) => { try { const m = K.mover(dyn, seed, pts[0], pts[1], "in"); try { fuse(THREE, m.o, 2); m.legs.forEach((l) => fuse(THREE, l, 2)); } catch { /* 그대로 그려요 */ } const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.95), blobMat); sh.rotation.x = -Math.PI / 2; dyn.add(sh); const w = { m, sh, pts, i: 0, u: 0, dir: 1, sp: 1.05 + (seed % 5) * 0.09, once, on: !once, ph: seed }; m.o.visible = sh.visible = w.on; walkers.push(w); return w; } catch { return null; } };
  const guide = new THREE.Group(), gm = new THREE.MeshBasicMaterial({ color: 0xffc81e }), cone = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.6, 14), gm); cone.rotation.x = Math.PI; cone.position.y = 0.3; const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.42, 10), gm); stem.position.y = 0.78; const ring = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.56, 24), new THREE.MeshBasicMaterial({ color: 0xffc81e, transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false })); ring.rotation.x = -Math.PI / 2; guide.add(cone, stem, ring); guide.visible = false; dyn.add(guide);
  const cuts = [];   // 소품이 차지한 자리(걸어서 통과하지 못하게): [x0, x1, z0, z1, y]
  const POSTERS = [["인천 GO! 탐험대", "시간 여행 탐험, 지금 출발!", "#0f4c81", "#ffd23f"], ["내리는 사람 먼저", "문 양옆에서 기다려요", "#2f7d4f", "#ffffff"], ["미추와 함께", "도시의 색을 되찾아라", "#7a3fa0", "#ffe27a"], ["계단에서는 천천히", "뛰지 않고 한 칸씩", "#c2512b", "#ffffff"], ["자리를 양보해요", "함께 타는 지하철", "#d6457a", "#ffffff"], ["노란 선 뒤에서", "안전하게 기다려요", "#22303c", "#f5c518"]];
  const poster = (k, x, y, z, ry, w = 1.5, h = 2.0) => {   // 벽 광고판(불이 들어온 틀 + 그림)
    const [a, b2, bg, fg] = POSTERS[k % POSTERS.length], t = K.canvasTex(256, Math.round((256 * h) / w), (c, W, H) => { const g = c.createLinearGradient(0, 0, W, H); g.addColorStop(0, bg); g.addColorStop(1, "#101820"); c.fillStyle = g; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.globalAlpha = 0.16; c.beginPath(); c.arc(W * 0.75, H * 0.3, W * 0.5, 0, 7); c.fill(); c.globalAlpha = 1; c.textAlign = "center"; let px = 34; c.font = `800 ${px}px sans-serif`; while (c.measureText(a).width > W * 0.88 && px > 12) { px -= 2; c.font = `800 ${px}px sans-serif`; } c.fillText(a, W / 2, H * 0.62); c.fillStyle = "#ffffff"; c.font = "700 16px sans-serif"; c.fillText(b2, W / 2, H * 0.74); c.fillStyle = fg; c.fillRect(W * 0.3, H * 0.8, W * 0.4, 4); });
    const fr = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.14, h + 0.14), M.lamp), p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t })), n = [Math.sin(ry), Math.cos(ry)];
    put(st, fr, x, y, z, ry); put(st, p, x + n[0] * 0.012, y, z + n[1] * 0.012, ry);
  };
  const front = (x, y, z, ry, w, h, draw) => put(st, new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: K.canvasTex(256, Math.round((256 * h) / w), draw) })), x, y, z, ry);
  const vending = (x, y, z, ry, c = "#d8382e") => {   // 음료 자판기
    const n = [Math.sin(ry), Math.cos(ry)], sx = Math.abs(n[0]) > 0.5, hw = 0.5, hd = 0.36; B(x - (sx ? hd : hw), x + (sx ? hd : hw), y, y + 1.9, z - (sx ? hw : hd), z + (sx ? hw : hd), mat(c)); cuts.push([x - 0.7, x + 0.7, z - 0.7, z + 0.7, y]);
    front(x + n[0] * (hd + 0.01), y + 1.0, z + n[1] * (hd + 0.01), ry, 0.9, 1.7, (g, W, H) => { g.fillStyle = "#11151a"; g.fillRect(0, 0, W, H); g.fillStyle = "#e9f6ff"; g.fillRect(14, 14, W - 28, H * 0.55); const cs = ["#e94f37", "#f6ae2d", "#33658a", "#55a630", "#f26419", "#86bbd8", "#8f2d56", "#ffffff"]; for (let r = 0; r < 3; r++) for (let q = 0; q < 6; q++) { g.fillStyle = cs[(r * 3 + q) % 8]; g.fillRect(26 + q * 36, 28 + r * (H * 0.17), 22, H * 0.12); g.fillStyle = "#00000030"; g.fillRect(26 + q * 36, 28 + r * (H * 0.17) + H * 0.12, 22, 5); } g.fillStyle = c; g.fillRect(14, H * 0.62, W - 28, H * 0.1); g.fillStyle = "#fff"; g.font = "800 22px sans-serif"; g.textAlign = "center"; g.fillText("시원한 음료", W / 2, H * 0.695); g.fillStyle = "#2a3138"; g.fillRect(40, H * 0.8, W - 80, H * 0.12); });
  };
  const bin = (x, y, z) => { B(x - 0.5, x - 0.04, y, y + 0.85, z - 0.2, z + 0.2, M.steel); B(x + 0.04, x + 0.5, y, y + 0.85, z - 0.2, z + 0.2, M.blue); B(x - 0.5, x + 0.5, y + 0.85, y + 0.9, z - 0.22, z + 0.22, M.black); };
  const incline = (ax, a, b, ya, yb, l, m, r = 0.035) => {   // 기울어진 막대(난간): 축 ax 를 따라 a(높이 ya) → b(높이 yb), 옆 자리 l
    const len = Math.hypot(b - a, yb - ya), o = new THREE.Mesh(new THREE.BoxGeometry(ax === "x" ? len : r * 2, r * 2, ax === "x" ? r * 2 : len), m);
    if (ax === "x") { o.position.set((a + b) / 2, (ya + yb) / 2, l); o.rotation.z = Math.atan2(yb - ya, b - a); } else { o.position.set(l, (ya + yb) / 2, (a + b) / 2); o.rotation.x = -Math.atan2(yb - ya, b - a); }
    st.add(o); return o;
  };
  const slab = (x0, x1, z0, z1, y0, y1, holes, m) => {   // 구멍 뚫린 판: 구멍 모서리마다 잘라, 구멍이 아닌 칸만 깔아요
    const xs = [...new Set([x0, x1, ...holes.flatMap((h) => [h[0], h[1]])])].filter((v) => v >= x0 && v <= x1).sort((a, b) => a - b), zs = [...new Set([z0, z1, ...holes.flatMap((h) => [h[2], h[3]])])].filter((v) => v >= z0 && v <= z1).sort((a, b) => a - b);
    for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < zs.length - 1; j++) { const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2; if (!holes.some((h) => cx > h[0] && cx < h[1] && cz > h[2] && cz < h[3])) B(xs[i], xs[i + 1], y0, y1, zs[j], zs[j + 1], m); }
  };
  // 계단: 위쪽 끝(top)에서 아래쪽 끝(bot)까지, 축은 x 또는 z. 한 단마다 바닥까지 꽉 찬 상자라서 밖에서 봐도 덩어리예요.
  const stairs = (ax, top, bot, yTop, yBot, l0, l1, n, m = M.step) => { const w = (top - bot) / n, h = (yTop - yBot) / n, lo = Math.min(yTop, yBot) - 0.3; for (let k = 0; k < n; k++) { const a = top - (k + 1) * w, b = top - k * w, low = k === (h > 0 ? n - 1 : 0), y = Math.max(lo + 0.05, yTop - (h > 0 ? k + 1 : k) * h) - (low ? 0.006 : 0);   /* 맨 아랫단은 바닥에 살짝 묻어요 */ if (ax === "x") B(a, b, lo, y, l0, l1, m); else B(l0, l1, lo, y, a, b, m); if (m !== M.esc) { if (low) continue; const e = h > 0 ? a : b, e2 = e + (h > 0 ? 1 : -1) * Math.sign(w) * 0.07; if (ax === "x") B(e, e2, y, y + 0.012, l0, l1, M.nose); else B(l0, l1, y, y + 0.012, e, e2, M.nose); } else if (ax === "x") { B(a, a + 0.035, y, y + 0.008, l0 + 0.09, l1 - 0.09, M.nose); B(a - 0.004, a, y - Math.abs(h) * 0.96, y - 0.01, l0 + 0.09, l1 - 0.09, M.riser ||= mat(0x464d54)); } }
    if (m !== M.esc) for (const l of [Math.min(l0, l1) + 0.12, Math.max(l0, l1) - 0.12]) incline(ax, top, bot, yTop + 0.95, yBot + 0.95, l, M.steel); };

  // ── 길 위(땅·찻길·건물·하늘) ──
  const holes = UG ? [[6, 14, -2.4, 2.4], [1.3, 4.7, -16, -8], [1.3, 4.7, 8, 16]] : [[-130, 110, -9.4, 9.4]];
  slab(-150, 150, -150, 150, YS - 0.3, YS, STOP ? [] : holes, M.ground);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(250, 24, 12), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, map: K.canvasTex(512, 256, (x, W, H) => { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#5b9be0"); g.addColorStop(0.45, "#a9d3f5"); g.addColorStop(0.52, "#e6f1f8"); g.addColorStop(1, "#e6f1f8"); x.fillStyle = g; x.fillRect(0, 0, W, H); x.fillStyle = "#ffffff"; let q = 5; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let k = 0; k < 16; k++) { const cx = r() * W, cy = 40 + r() * 60; x.globalAlpha = 0.5 + r() * 0.35; for (let j = 0; j < 5; j++) { x.beginPath(); const rx = 18 + r() * 10, ry = 7 + r() * 4; for (const w of [-W, 0, W]) { x.beginPath(); x.ellipse(cx + j * 14 - 28 + w, cy + (j % 2) * 4, rx, ry, 0, 0, 7); x.fill(); } } } x.globalAlpha = 1; }) })); sky.position.y = YS; dyn.add(sky);
  const shopMats = new Map(), shopGeo = new Map(), shared = (key, w, h, make) => { if (!shopMats.has(key)) shopMats.set(key, make()); const gk = w.toFixed(1) + "x" + h; if (!shopGeo.has(gk)) shopGeo.set(gk, new THREE.PlaneGeometry(Number(w.toFixed(1)), h)); return new THREE.Mesh(shopGeo.get(gk).clone(), shopMats.get(key)); };
  const SHOPS = TH.shops; let nb = TH.h % 5;   // 건물 차례도 역마다 달라요
  const building = (x0, x1, z0, z1, h, face) => {   // face: 가게 간판이 보는 쪽 [dx, dz]
    h = Math.max(5.5, h * TH.hK * (0.8 + ((TH.h >> (nb % 7)) & 3) * 0.14)); const m = M.bld[nb % M.bld.length]; B(x0, x1, YS, YS + h, z0, z1, m);
    { const xa = Math.min(x0, x1), xb = Math.max(x0, x1), za = Math.min(z0, z1), zb = Math.max(z0, z1), sx = h * 0.4; let zn = za - h * 0.26; if (!UG && za > 0) zn = Math.max(9.6, zn); flat(shadeMat, xa - sx / 2, YS + 0.045, (za + zb) / 2, sx, zb - za); if (zn < za) flat(shadeMat, (xa - sx + xb) / 2, YS + 0.045, (zn + za) / 2, xb - xa + sx, za - zn); }   // 해 반대쪽으로 드리운 건물 그림자
    if (face) { const along = face[0] ? Math.abs(z1 - z0) : Math.abs(x1 - x0), n = Math.max(1, Math.floor(along / 5)), cols = ["#d8382e", "#2f6fb5", "#2f7d4f", "#e08a1e", "#7a3fa0", "#1c1f22"]; for (let k = 0; k < n; k++) { const u = (k + 0.5) / n, px = face[0] ? (face[0] > 0 ? Math.max(x0, x1) + 0.03 : Math.min(x0, x1) - 0.03) : Math.min(x0, x1) + along * u, pz = face[0] ? Math.min(z0, z1) + along * u : face[1] > 0 ? Math.max(z0, z1) + 0.03 : Math.min(z0, z1) - 0.03; const sw = Math.min(4.2, along / n - 0.6), nm = SHOPS[(nb * 3 + k) % SHOPS.length], sc = cols[(nb + k) % cols.length]; put(st, shared(nm + sc, sw, 0.8, () => plate(K, nm, 4, 0.8, sc, "#ffffff").material), px, YS + 3.3, pz, Math.atan2(face[0], face[1])); put(st, shared("door", sw, 2.6, () => new THREE.MeshBasicMaterial({ map: K.canvasTex(256, 166, (g, W, H) => { g.fillStyle = "#2b3138"; g.fillRect(0, 0, W, H); const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, "#9fc3d8"); gr.addColorStop(1, "#5f8196"); g.fillStyle = gr; g.fillRect(8, 8, W * 0.62, H - 16); g.fillStyle = "#ffe9b0"; g.globalAlpha = 0.5; g.fillRect(8, H * 0.5, W * 0.62, H * 0.3); g.globalAlpha = 1; g.fillStyle = "#6b4a2e"; g.fillRect(W * 0.7, 14, W * 0.24, H - 22); g.fillStyle = "#d8c08a"; g.fillRect(W * 0.9, H * 0.5, 5, 14); }) })), px, YS + 1.5, pz, Math.atan2(face[0], face[1])); } }
    nb++;
  };
  const grateM = mat(0x34383c), tree = (x, z) => { B(x - 0.6, x + 0.6, YS + 0.01, YS + 0.05, z - 0.6, z + 0.6, grateM); blob(x - 0.5, YS + 0.03, z - 0.3, 4.2, 3.4); K.tree3(crowns, x, YS, z, Math.abs(x * 3 + z) | 0, 2.6); };   // 가로수: 바닥과 같은 높이의 쇠 보호판 + 줄기·가지·잎 뭉치
  const lampPost = (x, z, ry) => { B(x - 0.07, x + 0.07, YS, YS + 6, z - 0.07, z + 0.07, M.skirt); const n = [Math.sin(ry), Math.cos(ry)]; B(x + Math.min(0, n[0] * 1.6) - 0.05, x + Math.max(0, n[0] * 1.6) + 0.05, YS + 5.9, YS + 6, z + Math.min(0, n[1] * 1.6) - 0.05, z + Math.max(0, n[1] * 1.6) + 0.05, M.skirt); B(x + n[0] * 1.6 - 0.25, x + n[0] * 1.6 + 0.25, YS + 5.82, YS + 5.9, z + n[1] * 1.6 - 0.25, z + n[1] * 1.6 + 0.25, M.lamp); };
  // 자동차: 차체(아래) + 유리 낀 지붕 칸 + 바퀴·휠 + 앞등·뒷등. 길을 따라 달리고, 횡단보도 앞에서는 멈춰요(traffic).
  const traffic = [], xw = [], carGlass = mat(0x24313c), tire = mat(0x15181b), hubM = mat(0xb9c0c6), headM = new THREE.MeshBasicMaterial({ color: 0xfff6dc }), tailM = new THREE.MeshBasicMaterial({ color: 0xd8261f });
  const carModel = (c) => { const g = new THREE.Group(), body = mat(c);
    box(g, 4.4, 0.5, 1.78, 0, 0.6, 0, body); box(g, 4.2, 0.14, 1.7, 0, 0.3, 0, mat(0x2a2e33));   // 차체 · 아래 검은 띠
    { const sh = new THREE.Shape(); sh.moveTo(-1.62, 0.84); sh.lineTo(1.12, 0.84); sh.lineTo(0.42, 1.36); sh.lineTo(-1.2, 1.36); sh.closePath();   // 옆에서 본 유리 칸: 앞유리·뒷유리가 비스듬해요
      const gl = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.56, bevelEnabled: false }), carGlass); gl.position.z = -0.78; g.add(gl);
      box(g, 1.66, 0.07, 1.6, -0.39, 1.38, 0, body); for (const [x, w] of [[-1.42, 0.12], [-0.22, 0.1]]) box(g, w, 0.5, 1.6, x, 1.1, 0, body); }   // 지붕 · 기둥
    box(g, 1.1, 0.12, 1.7, 1.55, 0.88, 0, body); box(g, 0.7, 0.12, 1.7, -1.85, 0.88, 0, body);   // 보닛 · 트렁크
    for (const x of [-1.42, 1.38]) for (const z of [-0.8, 0.8]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.22, 16), tire); t.rotation.x = Math.PI / 2; t.position.set(x, 0.33, z); g.add(t); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.24, 12), hubM); h.rotation.x = Math.PI / 2; h.position.set(x, 0.33, z); g.add(h); }
    for (const z of [-0.62, 0.62]) { box(g, 0.03, 0.14, 0.34, 2.21, 0.72, z, headM); box(g, 0.03, 0.14, 0.3, -2.21, 0.74, z, tailM); }
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 2.4), blobMat); sh.rotation.x = -Math.PI / 2; sh.position.y = 0.02; g.add(sh); try { K.bake(g); fuse(THREE, g, 2); } catch { /* 그대로 */ } return g; };
  const car = (x, z, alongX, c) => {   // 오른쪽으로 다녀요: x 를 따라가는 길이면 가운데보다 +z 쪽은 +x 로, z 를 따라가는 길이면 가운데보다 -x 쪽이 +z 로
    const g = carModel(c), mid = alongX ? (Math.abs(z) > 20 ? Math.sign(z) * 36.5 : 0) : 40, dir = alongX ? (z > mid ? 1 : -1) : x < mid ? 1 : -1; g.rotation.y = alongX ? (dir > 0 ? 0 : Math.PI) : dir > 0 ? -Math.PI / 2 : Math.PI / 2; g.position.set(x, YS, z); dyn.add(g);
    traffic.push({ g, ax: alongX ? "x" : "z", dir, lane: alongX ? z : x, v: 7 + ((Math.abs(x * 7 + z * 3) | 0) % 5), lo: -140, hi: alongX && UG && !STOP && Math.abs(z) > 20 ? 40 : 140 }); };   // 지하역 남북 큰길은 동쪽 큰길과 만나는 네거리 한가운데서 돌아 나가요
  const road = (x0, x1, z0, z1, alongX) => {   // 왕복 4차로 찻길: 아스팔트 + 흰 점선 + 노란 중앙선 + 턱
    B(x0, x1, YS + 0.005, YS + 0.03, z0, z1, M.asphalt); const mid = alongX ? (z0 + z1) / 2 : (x0 + x1) / 2, half = Math.abs(alongX ? z1 - z0 : x1 - x0) / 2, a0 = alongX ? x0 : z0, a1 = alongX ? x1 : z1;
    const line = (off, w, m, dash) => { for (let a = a0; a < a1; a += dash ? 6 : a1 - a0) { const b = dash ? Math.min(a1, a + 3) : a1; if (alongX) B(a, b, YS + 0.03, YS + 0.036, mid + off - w, mid + off + w, m); else B(mid + off - w, mid + off + w, YS + 0.03, YS + 0.036, a, b, m); } };
    line(-0.12, 0.06, M.nose); line(0.12, 0.06, M.nose); line(-half / 2, 0.06, M.paint, true); line(half / 2, 0.06, M.paint, true);
    for (const s2 of [-1, 1]) { if (alongX) B(x0, x1, YS, YS + 0.16, mid + s2 * half, mid + s2 * (half + 0.2), M.concrete); else B(mid + s2 * half, mid + s2 * (half + 0.2), YS, YS + 0.16, z0, z1, M.concrete); }
  };
  const crosswalk = (x0, x1, z0, z1, alongX) => { xw.push([Math.min(x0, x1), Math.max(x0, x1), Math.min(z0, z1), Math.max(z0, z1)]); const n = Math.floor(Math.abs(alongX ? z1 - z0 : x1 - x0) / 1.1); for (let k = 0; k < n; k++) { if (alongX) B(x0, x1, YS + 0.031, YS + 0.038, z0 + 0.3 + k * 1.1, z0 + 0.85 + k * 1.1, M.paint); else B(x0 + 0.3 + k * 1.1, x0 + 0.85 + k * 1.1, YS + 0.031, YS + 0.038, z0, z1, M.paint); } };
  const CARS = [0xd9dde0, 0x2f3b47, 0xc94f4a, 0x3b6fb6, 0xf1f1ef, 0x4f5961];
  if (STOP) {   // ── 버스 정류장: 찻길 양쪽에 정류장 하나씩(가는 방향이 서로 반대), 횡단보도와 보행 신호 ──
    road(-150, 150, -7, 7, true); crosswalk(14, 18, -7, 7, true);
    const leds = { "-1": null, 1: null }, sig = {}, busOff = {}, busOn = {}, zones = [{ id: "cross", cross: true, x0: 14.2, x1: 17.8, z0: -7.3, z1: 7.3, y: 0 }];
    for (const s of [-1, 1]) {
      const side = cfg.sides[s], toRoad = s > 0 ? Math.PI : 0;
      [[-58, -44, 12], [-42, -26, 20], [-24, -10, 9], [-8, 8, 16], [10, 24, 26], [26, 40, 11], [42, 58, 18]].forEach(([a, b2, h]) => building(a + 0.6, b2 - 0.6, s * 13.6, s * 26, h, [0, -s]));
      for (let x = -50; x <= 50; x += 20) { lampPost(x, s * 7.7, toRoad); if (Math.abs(x - 9) > 4) tree(x + 9, s * 12.4); }
      [[-34, 1.8, 0], [38, 1.8, 3], [-70, 1.8, 5]].forEach(([x, z, k]) => car(s * x, s * z, true, CARS[(k + (s > 0 ? 1 : 0)) % 6]));
      B(-7, 7, 0.03, 0.045, s * 7.3, s * 7.65, M.yellow);
      // 정류장 지붕·유리벽·의자
      B(-3.2, 3.2, 2.5, 2.64, s * 8.2, s * 10.1, M.blue); B(-3.1, 3.1, 2.44, 2.5, s * 8.3, s * 10.0, M.white); B(-3, 3, 0.25, 2.44, s * 9.9, s * 9.96, M.glass);
      for (const x of [-3.05, 3.05]) { B(x - 0.06, x + 0.06, 0, 2.5, s * 9.85, s * 9.99, M.skirt); B(x - 0.06, x + 0.06, 0, 2.5, s * 8.35, s * 8.49, M.skirt); }
      for (let k = -2; k <= 1; k++) { B(k * 0.6 + 0.04, k * 0.6 + 0.56, 0.42, 0.5, s * 9.2, s * 9.7, M.bench); } B(-1.2, 1.2, 0, 0.42, s * 9.4, s * 9.5, M.steel); cuts.push([-1.5, 1.5, Math.min(s * 9.0, s * 10.1), Math.max(s * 9.0, s * 10.1), 0]);
      put(st, plate(K, side.label, 5.2, 0.62, "#1d2b3a", "#ffffff", `다음 정류장 ${side.next}`), 0, 2.98, s * 8.19, toRoad); put(st, plate(K, cfg.name, 3.2, 0.5, "#2f6fb5", "#ffffff"), 0, 2.98, s * 10.11, s > 0 ? 0 : Math.PI);
      // 정류장 표지 기둥(둥근 버스 표지 + 이름) · 서는 버스 안내판 · 도착 안내 전광판
      B(4.4, 4.52, 0, 3.0, s * 8.0, s * 8.12, M.skirt); for (const ry of [Math.PI / 2, -Math.PI / 2]) { put(st, plate(K, "버스", 0.7, 0.7, "#2f6fb5", "#ffffff"), 4.46 + Math.sin(ry) * 0.07, 2.75, s * 8.06, ry); put(st, plate(K, cfg.name, 1.0, 0.34, "#ffffff", "#16222e"), 4.46 + Math.sin(ry) * 0.07, 2.2, s * 8.06, ry); }
      put(st, plate(K, "이 정류장에 서는 버스", 1.6, 1.5, "#ffffff", "#16222e", side.buses.map((b) => b.ref).join(" · ") || "없음"), -2.1, 1.35, s * 9.88, toRoad); B(-2.95, -1.25, 0.55, 2.15, s * 9.9, s * 9.93, M.blue);
      { const c = document.createElement("canvas"); c.width = 512; c.height = 128; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; put(dyn, new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.6), new THREE.MeshBasicMaterial({ map: t })), 1.4, 2.05, s * 9.86, toRoad); B(0.15, 2.65, 1.72, 2.38, s * 9.88, s * 9.93, M.black); leds[s] = { c, t, key: "" }; }
      bin(6.2, 0, s * 9.6); blob(0, 0.01, s * 9.1, 7.4, 3.2);
      // 보행 신호등(건너편을 보고 서 있어요)
      B(13.5, 13.62, 0, 2.7, s * 7.5, s * 7.62, M.skirt); B(13.34, 13.78, 2.1, 2.95, s * 7.44, s * 7.68, M.black);
      const lamp = (c, y) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.15, 16), new THREE.MeshBasicMaterial({ color: c })); m.position.set(13.56, y, s * 7.43 - s * 0.006); m.rotation.y = s > 0 ? Math.PI : 0; dyn.add(m); return m; };
      sig[s] = { r: lamp(0xff3b30, 2.74), g: lamp(0x34d158, 2.32) };
      zones.push({ id: "walk", s, x0: -32, x1: 32, z0: Math.min(s * 7.3, s * 12.6), z1: Math.max(s * 7.3, s * 12.6), y: 0 });
      [[-20, 0, s * 11.2, 1.4], [4.2, 0, s * 10.8, s > 0 ? 3.0 : 0.1], [s * 2.4, 0, s * 9.3, s > 0 ? 3.14 : 0]].forEach(([x, y, z, yaw], k) => { try { K.human(st, x, y, z, yaw, 61 + k * 9 + (s > 0 ? 4 : 0), "stand"); blob(x, y, z, 0.95); cuts.push([x - 0.35, x + 0.35, z - 0.35, z + 0.35, y]); } catch { /* 괜찮아요 */ } });
      walker(201 + (s > 0 ? 9 : 0), [[-30, 0, s * 11.6], [30, 0, s * 11.6]]);
      busOff[s] = [walker(243 + (s > 0 ? 3 : 0), [[s * -1.6, 0.3, s * 5.9], [s * -1.6, 0, s * 7.9], [s * -9, 0, s * 10.9], [s * -30, 0, s * 11.3]], true), walker(257 + (s > 0 ? 3 : 0), [[s * -1.6, 0.3, s * 5.9], [s * -1.9, 0, s * 8.2], [s * 8, 0, s * 11.9], [s * 30, 0, s * 12.1]], true)].filter(Boolean);
      busOn[s] = [walker(271 + (s > 0 ? 3 : 0), [[s * 4.9, 0, s * 8.0], [s * 3.9, 0, s * 7.35], [s * 3.9, 0.3, s * 5.85]], true), walker(283 + (s > 0 ? 3 : 0), [[s * 5.9, 0, s * 8.35], [s * 3.9, 0, s * 7.35], [s * 3.9, 0.3, s * 5.85]], true)].filter(Boolean); for (const w of busOn[s]) { w.face = s > 0 ? -Math.PI / 2 : Math.PI / 2; go(w, true); }
    }
    for (const c of cuts) for (const q of zones) if (q.y != null && c[0] < q.x1 && c[1] > q.x0 && c[2] < q.z1 && c[3] > q.z0) (q.cuts ||= []).push(c);
    grounded();
    try { K.bake(st); fuse(THREE, st); } catch { /* 그대로 그려요 */ }
    for (const g of [crowns, marks]) try { K.bake(g); } catch { /* 그대로 그려요 */ }
    return { root, dyn, traffic, xw, flaps: [], psd: { "-1": [], 1: [] }, leds, lifts: [], escs: [], exits: [], YS: 0, cuts, walkers, alight: { "-1": [], 1: [] }, boarders: { "-1": [], 1: [] }, busOff, busOn, guide, ring, cone, stem, escTex: null, zones, stop: { sig, t: 0 } };
  }
  for (const s of [-1, 1]) {   // 북쪽·남쪽 큰길(동서로 뻗음) + 그 너머 건물
    road(-150, UG ? 34 : 150, s * 31, s * 42, true); crosswalk(0.5, 5.5, Math.min(s * 31, s * 42), Math.max(s * 31, s * 42), true);
    for (let x = -52; x <= 28; x += 16) { lampPost(x, s * 29.8, s > 0 ? 0 : Math.PI); if (Math.abs(x - 3) > 6) tree(x + 6, s * 29.2); }
    [[-22, 35.1, true, 0], [-40, 37.9, true, 1], [16, 40.6, true, 2], [26, 32.4, true, 3], [-58, 35.1, true, 4]].forEach(([x, z, ax, k]) => car(x, s * z, ax, CARS[(k + (s > 0 ? 2 : 0)) % 6]));
    [[-58, -44, 12], [-42, -26, 20], [-24, -10, 9], [-8, 8, 16], [10, 24, 26], [26, 40, 11], [42, 58, 18]].forEach(([a, b2, h]) => building(a + 0.6, b2 - 0.6, s * 44.5, s * 56, h, [0, -s]));
    [[-40, -7, 10], [13, UG ? 31 : 40, 14]].forEach(([a, b2, h], k) => building(a, b2, s * (UG ? 9.5 : 12.5), s * 28, h + (s > 0 ? 3 : 0), k ? [-1, 0] : [1, 0]));
    if (UG) building(-40, -8, s * 1.0, s * 8.6, 7, [0, s]);
  }
  if (UG) {   // 동쪽 큰길(남북으로 뻗음)
    road(34, 46, -150, 150, false); crosswalk(34, 46, -2.6, 2.6, false);
    for (let z = -24; z <= 24; z += 12) if (Math.abs(z) > 4) lampPost(32.6, z, Math.PI / 2);
    [[38.5, -14, 0], [41.5, 12, 1], [35.5, 22, 4], [44.5, -26, 5]].forEach(([x, z, k]) => car(x, z, false, CARS[k]));
    [[-58, -44, 14], [-30, -12, 22], [-10, 10, 12], [12, 30, 18], [44, 58, 10]].forEach(([a, b2, h]) => building(47.5, 58, a + 0.6, b2 - 0.6, h, [-1, 0]));
    B(31.4, 32.9, YS, YS + 0.12, 9.5, 13.5, M.concrete); B(31.5, 31.6, YS, YS + 2.5, 9.6, 13.4, M.glass); B(31.4, 33.0, YS + 2.5, YS + 2.62, 9.4, 13.6, M.blue); B(31.7, 32.2, YS + 0.42, YS + 0.5, 10, 13, M.bench); put(st, plate(K, "버스 정류장", 1.6, 0.4, "#2f6fb5", "#ffffff"), 32.95, YS + 2.3, 11.5, Math.PI / 2);
  }
  // ── 출구 계단(+ 동쪽 계단의 절반은 에스컬레이터) ──
  const exits = exitDirs(cfg.surface), escs = [];
  exits.forEach((d, k) => {
    const n = k + 1, info = cfg.exits?.[k], sub = info?.places?.length ? info.places.slice(0, 2).join(" · ") : cfg.lineName, s = d === "S" ? 1 : -1;
    if (d === "E") {
      stairs("x", 14, 6, YS, Y1, -2.2, 0, 18); stairs("x", 14, 6, YS, Y1, 0.1, 2.2, 18, M.esc);
      for (const z of [0.1, 2.2]) { const r = B(6, 14, 0, 0.12, z - 0.07, z + 0.07, M.belt); r.position.y = (Y1 + YS) / 2 + 1.0; r.rotation.z = Math.atan2(YS - Y1, 8); r.scale.x = Math.hypot(8, YS - Y1) / 8;
        const p = B(6, 14, 0, 0.86, z - 0.02, z + 0.02, M.glass); p.position.y = (Y1 + YS) / 2 + 0.5; p.rotation.z = r.rotation.z; p.scale.x = r.scale.x; const d = B(6, 14, 0, 0.16, z - 0.09, z + 0.09, M.steel); d.position.y = (Y1 + YS) / 2 + 0.06; d.rotation.z = r.rotation.z; d.scale.x = r.scale.x; }   // 손잡이 아래 유리 난간 + 스테인리스 받침(손잡이가 떠 있지 않게)
      for (const s2 of [-1, 1]) { B(6, 14, Y1, YS, s2 * 2.2, s2 * 2.4, M.wall); B(6, 14, YS, YS + 1.1, s2 * 2.2, s2 * 2.3, M.glass); for (const x of [6, 14]) B(x - 0.08, x + 0.08, YS, YS + 2.5, s2 * 2.3 - 0.08, s2 * 2.3 + 0.08, M.steel); }
      B(5.9, 6, YS, YS + 2.5, -2.3, 2.3, M.glass); B(5.4, 14.6, YS + 2.5, YS + 2.68, -2.7, 2.7, M.line); B(5.5, 14.5, YS + 2.44, YS + 2.5, -2.6, 2.6, M.white);
      B(15.2, 15.8, YS, YS + 3.4, -3.6, -3.35, M.black); put(st, plate(K, `${n}`, 0.5, 0.5, "#f5c518", "#10202b"), 15.5, YS + 3.0, -3.34, 0); put(st, plate(K, cfg.name, 0.5, 1.9, "#1d2b3a", "#ffffff"), 15.5, YS + 1.7, -3.34, 0);
      for (const z of [-3.4, 3.4]) for (const x of [15.4, 17]) if (z > 0 || x > 16) B(x - 0.09, x + 0.09, YS, YS + 0.8, z - 0.09, z + 0.09, M.skirt);
      put(st, plate(K, `${cfg.name}역 ${n}번 출구`, 4.6, 0.95, "#1d2b3a", "#ffffff", sub), 14.65, YS + 3.2, 0, Math.PI / 2); B(14.6, 14.66, YS + 2.68, YS + 2.76, -2.3, 2.3, M.line);
      put(st, plate(K, `나가는 곳 ${n}`, 2.6, 0.7, "#f2c21b", "#10202b", `${sub} · 오른쪽은 에스컬레이터`), 5.9, Y1 + 2.85, 0, -Math.PI / 2);
      for (const [x, z] of [[20, 7.6], [27, 7.6], [20, -7.6], [27, -7.6]]) tree(x, z); B(22.6, 24.4, YS + 0.42, YS + 0.5, 6.9, 7.4, M.bench); B(22.7, 22.8, YS, YS + 0.42, 6.95, 7.35, M.steel); B(24.2, 24.3, YS, YS + 0.42, 6.95, 7.35, M.steel); bin(29.5, YS, -5.6);
      B(6, 6.2, Y1 + 3.4, YS - 0.3, -2.4, 2.4, M.wall);   // 문틀 위
      // 에스컬레이터 위아래: 금속 발판 + 노란 빗살 + 둥글게 말려 들어가는 손잡이
      B(14, 14.9, YS, YS + 0.012, 0.16, 2.14, M.steel); B(5.1, 5.98, Y1, Y1 + 0.012, 0.16, 2.14, M.steel); B(14, 14.08, YS + 0.012, YS + 0.018, 0.16, 2.14, M.nose); B(5.9, 5.98, Y1 + 0.012, Y1 + 0.018, 0.16, 2.14, M.nose);
      for (const z of [0.1, 2.2]) for (const [x, y, dir] of [[6, Y1, -1], [14, YS, 1]]) { B(Math.min(x, x + dir * 0.4), Math.max(x, x + dir * 0.4), y + 1.0, y + 1.12, z - 0.07, z + 0.07, M.belt); const t = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.065, 8, 14, Math.PI), M.belt); t.position.set(x + dir * 0.4, y + 0.72, z); t.rotation.z = -dir * Math.PI / 2; st.add(t); const p = new THREE.Mesh(new THREE.CircleGeometry(0.33, 18, (-dir * Math.PI) / 2, Math.PI), M.steelD ||= Object.assign(mat(0xb4bbc1), { side: THREE.DoubleSide })); p.position.set(x + dir * 0.4, y + 0.72, z); st.add(p); B(Math.min(x, x + dir * 0.4), Math.max(x, x + dir * 0.4), y, y + 1.0, z - 0.02, z + 0.02, M.steel); }
      escs.push({ x0: 6, x1: 14, z0: 0.1, z1: 2.2 });
    } else {
      stairs("z", s * 16, s * 8, YS, Y1, 1.5, 4.5, 18);
      for (const x of [1.3, 4.5]) { if (UG) { B(x, x + 0.2, Y1, YS, s * 8, s * 16, M.wall); B(x, x + 0.1, YS, YS + 1.1, s * 8, s * 16, M.glass); } else { const r = B(x, x + 0.08, 0, 1.0, s * 8, s * 16, M.glass); r.position.y = (Y1 + YS) / 2 + 0.55; r.rotation.x = -s * Math.atan2(YS - Y1, 8); r.scale.z = Math.hypot(8, YS - Y1) / 8; } }
      if (UG) B(1.3, 4.7, Y1 + 3.38, YS - 0.3, s * 8.02, s * 8.215, M.wall);   // 문틀 위
      if (UG) { B(1.2, 4.8, YS + 2.5, YS + 2.68, s * 7.6, s * 16.6, M.line); for (const x of [1.4, 4.6]) for (const z of [8, 16]) B(x - 0.08, x + 0.08, YS, YS + 2.5, s * z - 0.08, s * z + 0.08, M.steel); }
      put(st, plate(K, `${cfg.name}역 ${n}번 출구`, 4.2, 0.9, "#1d2b3a", "#ffffff", sub), 3, UG ? YS + 3.15 : Y1 + 3.0, s * (UG ? 16.65 : 8.25), s > 0 ? 0 : Math.PI);
      put(st, plate(K, `나가는 곳 ${n}`, 2.6, 0.7, "#f2c21b", "#10202b", sub), 3, Y1 + 2.85, s * 7.9, s > 0 ? Math.PI : 0);
      for (const [x, z] of [[-2.6, 19], [8.8, 19], [-2.6, 26], [8.8, 26]]) tree(x, s * z);
      B(5.4, 6.0, YS, YS + 3.4, s * 17.2, s * 17.45, M.black); put(st, plate(K, `${n}`, 0.5, 0.5, "#f5c518", "#10202b"), 5.7, YS + 3.0, s * 17.46, s > 0 ? 0 : Math.PI); put(st, plate(K, cfg.name, 0.5, 1.9, "#1d2b3a", "#ffffff"), 5.7, YS + 1.7, s * 17.46, s > 0 ? 0 : Math.PI);
    }
  });

  // ── 대합실 ──
  B(-22, 6, Y1 - 0.3, Y1, -6.6, 6.6, M.floor); B(-22, 6, Y1 + 3.4, Y1 + 3.6, -8.2, 8.2, M.ceil);
  {   // 노선마다 다른 대합실 천장과 바닥 안내선 (머리 위·발밑이라 걷는 데 걸리지 않아요)
    const yc = Y1 + 3.4, dkM = mat(0x5b656f);
    if (TH.top === "beam") for (let x = -20; x <= 4; x += 4) { if (x === -4 || x === 4) continue; B(x + 1.75, x + 2.25, yc - 0.42, yc, -6.5, 6.5, M.concrete); }   // 안내판 바로 위의 보는 빼요
    else if (TH.top === "wood") { const w = mat(0xb98a55); for (let x = -21.4; x <= 5.4; x += 0.62) B(x - 0.05, x + 0.05, yc - 0.3, yc, -6.4, 6.4, w); }
    else if (TH.top === "baffle") { for (let x = -21; x <= 5; x += 1.3) B(x - 0.03, x + 0.03, yc - 0.3, yc, -6.4, 6.4, dkM); }
    else if (TH.top === "grid") { const g = mat(0x8d8f7e); for (let x = -20; x <= 4; x += 4) B(x + 1.85, x + 2.15, yc - 0.1, yc, -6.5, 6.5, g); for (const z of [-4.4, -2.2, 0, 2.2, 4.4]) B(-21.8, 5.8, yc - 0.1, yc, z - 0.12, z + 0.12, g); }
    else if (TH.top === "lines") { for (const z of [-3.2, 3.2]) B(-21.5, 5.5, yc - 0.06, yc, z - 0.11, z + 0.11, M.lamp); B(-21.5, 5.5, yc - 0.03, yc, -0.35, 0.35, M.line); }
    if (TH.guide) { flat(M.line, -12.2, Y1 + 0.019, 0.75, 18.6, 0.22); flat(M.line, 1.9, Y1 + 0.019, 0.75, 7.2, 0.22); }   // 개찰구를 지나는 길을 따라, 개찰구 앞뒤 두 토막
  }
  {
    const yl = Y1 + 3.36, L = LAMP[TH.top] || LAMP.flat, dk = mat(0x4a535b);
    if (TH.top === "beam") for (let x = -20; x <= 4; x += 4) for (const e of [-0.09, 0.09]) { B(x - 0.16, x + 0.16, yl - 0.02, yl + 0.04, -6, 6, dk); B(x + e - 0.035, x + e + 0.035, yl - 0.09, yl - 0.02, -5.9, 5.9, M.lamp); }   // 경인선: 형광등 두 줄
    else if (L.mode === 0) for (let x = -20; x <= 4; x += 4) B(x - 0.12, x + 0.12, yl, yl + 0.04, -6, 6, M.lamp);
    else if (L.mode === 1) { if (TH.top !== "lines") for (const z of [-L.z, L.z]) for (const [a, b] of TH.top === "wood" ? [[-21.6, -7.95], [-7.25, 5.6]] : [[-21.6, 5.6]]) B(a, b, yl - (TH.top === "wood" ? 0.32 : 0.02), yl + 0.04, z - 0.12, z + 0.12, M.lamp); }   // 방면 안내판 자리는 비워요
    else for (let x = -20; x <= 4; x += 4) for (const z of [-3.3, -1.1, 1.1, 3.3]) B(x - 1.28, x + 1.28, yl, yl + 0.04, z - 0.42, z + 0.42, M.lamp);   // 7호선: 네모난 등판
    // 벽과 기둥의 꾸밈: 노선마다 하나씩
    const lk = TH.key.split("/")[0], cyl = (r, y0, y1, x, z, m, n = 28) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, y1 - y0, n), m); o.position.set(x, (y0 + y1) / 2, z); st.add(o); return o; }, cm = mat({ icn2: 0xf3f6f8, arex: 0xb9c4cd, suin: 0xe9dfc6, line1: 0xe4dfd2 }[lk] ?? 0xdddddd); cm.userData.gloss = { icn2: 0.7, arex: 0.9 }[lk] ?? 0.35;
    for (const x of lk === "line7" ? [-10, -14] : [-10.6, -16.6]) for (const z of [-3.72, 3.72]) {
      const yt = Y1 + 3.4; cuts.push([x - 0.52, x + 0.52, z - 0.5, z + 0.5, Y1]); feet.push([x - 0.3, x + 0.3, z - 0.3, z + 0.3, Y1, 2]);
      if (lk === "icn1" || lk === "line7") { B(x - 0.32, x + 0.32, Y1, yt, z - 0.32, z + 0.32, M.wall); B(x - 0.335, x + 0.335, Y1, Y1 + 0.16, z - 0.335, z + 0.335, M.steel); B(x - 0.33, x + 0.33, Y1 + 1.0, Y1 + 1.16, z - 0.33, z + 0.33, M.line); B(x - 0.35, x + 0.35, yt - 0.14, yt - 0.06, z - 0.35, z + 0.35, M.steel); }
      else { cyl(0.31, Y1, yt, x, z, cm); cyl(0.33, Y1, Y1 + 0.16, x, z, M.steel); if (lk === "suin") { const w = mat(0xb98a55); w.userData.gloss = 0.2; for (let k = 0; k < 18; k++) { const a = (k / 18) * Math.PI * 2, b = B(-0.022, 0.022, Y1 + 1.3, yt, -0.022, 0.022, w); b.position.x = x + Math.cos(a) * 0.335; b.position.z = z + Math.sin(a) * 0.335; b.rotation.y = -a; } } cyl(0.318, Y1 + 1.0, Y1 + 1.16, x, z, M.line); if (lk === "arex" || lk === "icn2") cyl(0.36, yt - 0.12, yt - 0.06, x, z, M.lamp); else cyl(0.4, yt - 0.16, yt, x, z, M.steel, lk === "line1" ? 8 : 28); }
    }
    for (const s of [-1, 1]) {
      const wz = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)];
      if (lk === "icn2") for (let x = -18; x <= -6; x += 4) { const [a, b] = wz(7.95, 8); B(x - 0.035, x + 0.035, Y1 + 0.3, Y1 + 3.2, a, b, M.lamp); }
      if (lk === "suin") { const w = mat(0xb98a55), [a, b] = wz(7.9, 8); w.userData.gloss = 0.15; for (let x = -21.6; x < 1.2; x += 0.24) B(x, x + 0.13, Y1 + 2.95, Y1 + 3.36, a, b, w); }
      if (lk === "line7") { const [a, b] = wz(7.94, 8); for (const y of [2.85, 2.98, 3.11]) B(-22, 1.5, Y1 + y, Y1 + y + 0.05, a, b, M.steel); }
      if (lk === "arex") { const [a, b] = wz(7.9, 8); B(-22, 1.5, Y1 + 3.0, Y1 + 3.06, a, b, M.lamp); B(-22, 1.5, Y1 + 0.16, Y1 + 0.2, a, b, M.lamp); }
      if (lk === "line1") for (const [z, r, c] of [[7.0, 0.09, 0x8d959b], [7.3, 0.06, 0xb23a2e], [7.52, 0.05, 0x3f6f9f]]) { const pm = mat(c); pm.userData.gloss = 0.5; const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 27.6, 10), pm); o.rotation.z = Math.PI / 2; o.position.set(-8.1, Y1 + 3.2, s * z); st.add(o); }   // 천장 배관
    }
  }
  for (const s of [-1, 1]) { flat(aoMat, -10.25, Y1 + 0.018, s * 7.62, 23.5, 0.8, s > 0 ? Math.PI : 0); for (const z of [2.3 + 1.95, -2.3 - 1.95]) if (s > 0) mural(-21.94, Y1 + 1.75, z, Math.PI / 2, 3.7, 2.0, z > 0 ? 0 : 1); }
  for (const s of [-1, 1]) {
    B(-22, -17, Y1 - 0.3, Y1, s * 6.6, s * 8, M.floor); B(-8, 6, Y1 - 0.3, Y1, s * 6.6, s * 8, M.floor);
    B(-22, 1.5, Y1, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(4.5, 6, Y1, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(1.5, 4.5, Y1 + 2.5, Y1 + 3.4, s * 8, s * 8.2, M.wall); B(-22, 1.5, Y1 + 1.0, Y1 + 1.14, s * 7.97, s * 8, M.line);
    if (UG) B(6, 6.2, Y1, Y1 + 3.4, s * 2.2, s * 8.2, M.wall);
    if (cfg.xfer.length) B(-22.2, -22, Y1, Y1 + 3.4, s * 2, s * 8.2, M.wall);
  }
  if (!UG) {   // 지상역(선로 위 역사): 밖에서 보이는 겉면 — 유리 커튼월 · 지붕 처마 · 큰 역 이름판 · 받침 기둥
    B(6, 6.2, Y1, Y1 + 3.4, -8.2, 8.2, M.wall);
    const curtain = (w, h) => new THREE.MeshLambertMaterial({ map: K.canvasTex(256, 256, (g, W, H) => { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "#9fc0d6"); gr.addColorStop(0.5, "#5f86a3"); gr.addColorStop(1, "#3f6481"); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.fillStyle = "rgba(255,255,255,0.18)"; g.beginPath(); g.moveTo(40, 0); g.lineTo(120, 0); g.lineTo(60, H); g.lineTo(0, H); g.fill(); g.fillStyle = "#d5dade"; g.fillRect(0, 0, 8, H); g.fillRect(0, 0, W, 6); g.fillRect(0, H / 2 - 2, W, 4); }, Math.max(1, Math.round(w / 1.6)), Math.max(1, Math.round(h / 1.8))) });
    const face = (x0, x1, y0, y1, z, ry) => { const w = Math.abs(x1 - x0), h = y1 - y0; put(st, new THREE.Mesh(new THREE.PlaneGeometry(w, h), curtain(w, h)), (x0 + x1) / 2, (y0 + y1) / 2, z, ry); };
    for (const s of [-1, 1]) { const z = s * 8.215, ry = s > 0 ? 0 : Math.PI; face(-22, 1.5, Y1 - 0.5, Y1 + 3.6, z, ry); face(4.5, 6.2, Y1 - 0.5, Y1 + 3.6, z, ry); face(1.5, 4.5, Y1 + 2.5, Y1 + 3.6, z, ry); B(-22, 6.2, Y1 - 0.9, Y1 - 0.5, s * 8.0, s * 8.3, M.concrete);
      put(st, plate(K, `${cfg.name}역`, 6.4, 1.0, "#1d2b3a", "#ffffff", cfg.lineName), -9, Y1 + 4.55, s * 9.47, ry); for (let x = -20; x <= 4; x += 6) { if (Math.abs(x - 3) < 2) continue; const za = Math.min(s * 9.25, s * 9.7), zb = Math.max(s * 9.25, s * 9.7); B(x - 0.25, x + 0.25, Y2 - 0.3, Y1 - 0.5, za, zb, M.concrete); B(x - 0.22, x + 0.22, Y1 - 0.9, Y1 - 0.5, Math.min(s * 8.0, s * 9.7), Math.max(s * 8.0, s * 9.7), M.concrete); } }   // 역 이름판은 처마 앞, 기둥은 승강장 유리 울타리 바깥에서 역사 바닥을 받쳐요
    put(st, new THREE.Mesh(new THREE.PlaneGeometry(16.4, 4.1), curtain(16.4, 4.1)), 6.215, Y1 + 1.55, 0, Math.PI / 2);
    if (!cfg.xfer.length) put(st, new THREE.Mesh(new THREE.PlaneGeometry(16.4, 4.1), curtain(16.4, 4.1)), -22.215, Y1 + 1.55, 0, -Math.PI / 2);
    else { for (const s of [-1, 1]) put(st, new THREE.Mesh(new THREE.PlaneGeometry(6, 4.1), curtain(6, 4.1)), -22.215, Y1 + 1.55, s * 5.2, -Math.PI / 2); put(st, new THREE.Mesh(new THREE.PlaneGeometry(4.4, 1.0), curtain(4.4, 1.0)), -22.215, Y1 + 3.1, 0, -Math.PI / 2); }   // 갈아타는 통로 입구는 뚫어 둬요
    B(-23.2, 7.4, Y1 + 3.6, Y1 + 3.82, -9.4, 9.4, M.white); B(-23.25, 7.45, Y1 + 3.82, Y1 + 4.0, -9.45, 9.45, M.line); B(-22, 6.2, Y1 + 4.0, Y1 + 4.5, -2, 2, mat(0xd5dade));   // 처마 지붕 · 노선 색 띠 · 지붕 위 기계실
  }
  if (!cfg.xfer.length) B(-22.2, -22, Y1, Y1 + 3.4, -8.2, 8.2, M.wall);
  else {   // 갈아타는 곳 통로
    B(-22.2, -22, Y1 + 2.6, Y1 + 3.4, -2, 2, M.wall); B(-36, -22, Y1 - 0.3, Y1, -2.2, 2.2, M.floor2); B(-36, -22.2, Y1 + 2.6, Y1 + 2.8, -2.2, 2.2, M.ceil); B(-36.2, -36, Y1, Y1 + 2.6, -2.2, 2.2, M.wall);
    for (const s of [-1, 1]) { B(-36, -22.2, Y1, Y1 + 2.6, s * 2, s * 2.2, M.wall); cfg.xfer.forEach((l, k) => B(-36, -22, Y1 + 1.0 + k * 0.16, Y1 + 1.14 + k * 0.16, s * 1.97, s * 2, mat(l.color))); }
    for (let x = -34; x <= -24; x += 5) B(x - 0.1, x + 0.1, Y1 + 2.56, Y1 + 2.6, -1.2, 1.2, M.lamp);
    put(st, plate(K, `갈아타는 곳 ▶ ${cfg.xfer.map((l) => l.name).join(" · ")}`, 3.9, 0.72, cfg.xfer[0].color, "#ffffff"), -21.95, Y1 + 3.0, 0, Math.PI / 2);
    put(st, plate(K, cfg.xfer.map((l) => l.name).join(" · "), 3.4, 0.9, cfg.xfer[0].color, "#ffffff", "타는 곳으로 가는 길"), -35.95, Y1 + 1.7, 0, Math.PI / 2);
  }
  // 벽 아래 걸레받이, 광고판, 자판기, 보관함, 안내 센터, 분리수거함, 소화기
  for (const s of [-1, 1]) { B(-22, 1.5, Y1, Y1 + 0.12, s * 7.94, s * 8, M.skirt); for (const [k, x] of [[0, -12.5], [1, -4.6]]) poster(k + (s > 0 ? 2 : 0), x, Y1 + 1.9, s * 7.93, s > 0 ? Math.PI : 0); B(-19.6, -19.3, Y1 + 0.5, Y1 + 1.1, s * 7.8, s * 7.95, M.red); }
  vending(-0.1, Y1, -7.55, 0, "#d8382e"); vending(0.95, Y1, -7.55, 0, "#2f6fb5");
  B(-1.3, 1.3, Y1, Y1 + 1.9, 7.45, 7.95, M.steel); cuts.push([-1.4, 1.4, 7.2, 8, Y1]); front(0, Y1 + 0.95, 7.44, Math.PI, 2.6, 1.9, (g, W, H) => { g.fillStyle = "#c7ced4"; g.fillRect(0, 0, W, H); for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) { g.fillStyle = (r + c) % 5 ? "#e9edf0" : "#f6c453"; g.fillRect(6 + c * 41.5, 6 + r * (H / 4 - 1), 38, H / 4 - 8); g.fillStyle = "#59636b"; g.fillRect(34 + c * 41.5, 20 + r * (H / 4 - 1), 5, 12); } }); put(st, plate(K, "물품 보관함", 1.6, 0.36, "#22303c", "#ffffff"), 0, Y1 + 2.15, 7.44, Math.PI);
  B(-1.5, -0.2, Y1, Y1 + 1.0, 4.3, 7.1, M.white); B(-1.52, -0.17, Y1 + 0.98, Y1 + 1.03, 4.27, 7.12, M.steel); B(-1.52, -0.18, Y1 + 0.62, Y1 + 0.72, 4.28, 7.11, M.line); B(-1.48, -0.18, Y1, Y1 + 0.12, 4.28, 7.11, M.skirt); B(-1.4, -0.3, Y1 + 2.27, Y1 + 2.3, 4.5, 6.9, M.lamp); B(-0.27, -0.19, Y1 + 1.0, Y1 + 2.3, 4.29, 4.36, M.steel); B(-1.52, -1.44, Y1 + 1.0, Y1 + 2.3, 4.29, 4.36, M.steel);
  B(-0.62, -0.58, Y1 + 1.1, Y1 + 1.4, 5.95, 6.4, M.black); B(-0.63, -0.57, Y1 + 1.03, Y1 + 1.1, 6.12, 6.22, M.black); B(-0.55, -0.35, Y1 + 1.03, Y1 + 1.05, 5.2, 5.5, M.blue); try { K.human(st, -0.98, Y1, 5.55, Math.PI / 2, 77, "stand"); } catch { /* 괜찮아요 */ }
  front(-0.165, Y1 + 0.33, 5.7, Math.PI / 2, 1.5, 0.34, (g, W, H) => { g.fillStyle = "#1d2b3a"; g.fillRect(0, 0, W, H); g.fillStyle = "#ffffff"; g.font = "800 26px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("ⓘ 무엇이든 물어보세요", W / 2, H / 2 + 1); });
  B(-1.5, -0.2, Y1 + 1.0, Y1 + 2.3, 4.3, 4.36, M.glass); B(-0.26, -0.2, Y1 + 1.0, Y1 + 2.3, 4.3, 7.1, M.glass); B(-1.55, -0.15, Y1 + 2.3, Y1 + 2.5, 4.25, 7.15, M.line); cuts.push([-1.6, -0.1, 4.2, 7.2, Y1]); put(st, plate(K, "고객안내센터", 2.4, 0.42, "#1d2b3a", "#ffffff"), -0.14, Y1 + 2.75, 5.7, Math.PI / 2);
  bin(4.6, Y1, -1.0 - 1.6); bin(-10, Y1, 6.0); B(5.7, 5.9, Y1 + 0.5, Y1 + 1.1, -7.2, -6.9, M.red);
  // 개찰구: 울타리 + 기계 다섯 대(사이 네 칸) + 막는 날개
  const flaps = [];
  for (const s of [-1, 1]) { B(-2.05, -1.95, Y1, Y1 + 1.1, s * 3.3, s * 8, M.glass); B(-2.08, -1.92, Y1 + 1.1, Y1 + 1.16, s * 3.3, s * 8, M.steel); }
  const gateM = mat(0xd5dbdf), gateG = mat(0x1a2026), okLed = new THREE.MeshBasicMaterial({ color: 0x35d88a }); gateM.userData.gloss = 0.8; gateG.userData.gloss = 0.9;
  for (const z of [-3, -1.5, 0, 1.5, 3]) {   // 스테인리스 몸통 + 둥근 양 끝 + 검은 유리 윗면 + 초록 불빛 줄
    B(-2.76, -1.24, Y1, Y1 + 0.09, z - 0.13, z + 0.13, M.black); B(-2.65, -1.35, Y1 + 0.09, Y1 + 0.96, z - 0.14, z + 0.14, gateM); for (const x of [-2.65, -1.35]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.87, 18), gateM); c.position.set(x, Y1 + 0.525, z); st.add(c); }
    B(-2.5, -1.5, Y1 + 0.24, Y1 + 0.74, z - 0.146, z + 0.146, gateG); B(-2.65, -1.35, Y1 + 0.8, Y1 + 0.86, z - 0.143, z + 0.143, M.line); B(-2.62, -1.38, Y1 + 0.925, Y1 + 0.94, z - 0.143, z + 0.143, okLed);
    cuts.push([-2.95, -1.05, z - 0.26, z + 0.26, Y1]); B(-2.79, -1.21, Y1 + 0.96, Y1 + 1.0, z - 0.155, z + 0.155, gateG); for (const x of [-2.63, -1.37]) B(x - 0.13, x + 0.13, Y1 + 1.0, Y1 + 1.055, z - 0.125, z + 0.125, M.skirt);
  }
  {   // 막는 날개: 칸마다 양쪽 기계에서 나온 반투명 아크릴 두 장(가운데가 살짝 벌어져 있어요) · 기계 끝에는 초록 화살표 표시
    const acr = new THREE.MeshLambertMaterial({ color: 0x8fb0c4, transparent: true, opacity: 0.5 }), rim = mat(0x3a4a58);
    for (const z of [-2.25, -0.75, 0.75, 2.25]) { const g = new THREE.Group(); dyn.add(g); flaps.push(g); for (const e of [-1, 1]) { const a = z + e * 0.09, b = z + e * 0.58; B(-2.03, -1.97, Y1 + 0.45, Y1 + 1.0, Math.min(a, b), Math.max(a, b), acr, g); B(-2.04, -1.96, Y1 + 0.45, Y1 + 1.0, Math.min(a, a + e * 0.03), Math.max(a, a + e * 0.03), rim, g); } }
    const okM = new THREE.MeshBasicMaterial({ map: K.canvasTex(64, 64, (g, W, H) => { g.fillStyle = "#14191e"; g.fillRect(0, 0, W, H); g.fillStyle = "#3ddc84"; g.beginPath(); g.moveTo(32, 10); g.lineTo(52, 32); g.lineTo(40, 32); g.lineTo(40, 54); g.lineTo(24, 54); g.lineTo(24, 32); g.lineTo(12, 32); g.closePath(); g.fill(); }) });
    for (const z of [-3, -1.5, 0, 1.5, 3]) for (const [x, ry] of [[-1.195, Math.PI / 2], [-2.805, -Math.PI / 2]]) put(st, new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.2), okM), x, Y1 + 0.82, z, ry);
    const padM = new THREE.MeshBasicMaterial({ color: 0x2f9be0 }); for (const z of [-3, -1.5, 0, 1.5, 3]) for (const x of [-1.37, -2.63]) { const c = new THREE.Mesh(new THREE.CircleGeometry(0.08, 20), padM); c.rotation.x = -Math.PI / 2; c.position.set(x, Y1 + 1.065, z); st.add(c); }   // 카드 찍는 자리(파란 원)
  }
  put(st, plate(K, "타는 곳", 3.6, 0.8, "#1d3b6b", "#ffffff", "개찰구에 카드를 찍어요"), -1.88, Y1 + 2.85, 0, Math.PI / 2);
  put(st, plate(K, "나가는 곳", 3.6, 0.8, "#f2c21b", "#10202b", "Exit · 카드를 찍고 나가요"), -2.12, Y1 + 2.85, 0, -Math.PI / 2);
  B(-2.1, -1.9, Y1 + 3.25, Y1 + 3.4, -1.9, 1.9, M.steel);
  // 안내판(동쪽 벽): 노선도 · 나가는 곳 안내
  // 노선도: 지금 역을 가운데에 두고 앞뒤 역들을 선 위에 점으로(갈아타는 곳은 테두리, 목적지는 별) · 나가는 곳 안내: 출구 번호와 가까운 곳
  const D = cfg.diagram, lineMap = (w, h) => K.canvasTex(1024, Math.round((1024 * h) / w), (g, W, H) => {
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, W, H); g.fillStyle = cfg.color; g.fillRect(0, 0, W, 78); g.fillStyle = "#ffffff"; g.font = "800 40px sans-serif"; g.textBaseline = "middle"; g.fillText(`${cfg.lineName} 노선도`, 28, 40);
    if (!D) return; const n = D.names.length, span = 4, mid = D.goal >= 0 && Math.abs(D.goal - D.i) <= span * 2 ? Math.round((D.i + D.goal) / 2) : D.i, a = Math.max(0, Math.min(n - 1 - span * 2, mid - span)), b = Math.min(n - 1, a + span * 2), cnt = b - a + 1, x0 = 80, x1 = W - 200, y = H * 0.74, px = (k) => x0 + ((x1 - x0) * (k - a)) / Math.max(1, cnt - 1);
    g.strokeStyle = cfg.color; g.lineWidth = 16; g.lineCap = "round"; g.beginPath(); g.moveTo(a > 0 ? 20 : x0, y); g.lineTo(b < n - 1 ? W - 20 : x1, y); g.stroke();
    g.fillStyle = "#5b6167"; g.font = "700 28px sans-serif"; g.textAlign = "left"; if (a > 0) g.fillText(`◀ ${D.names[0]} 방면`, 20, H - 26); g.textAlign = "right"; if (b < n - 1) g.fillText(`${D.names[n - 1]} 방면 ▶`, W - 20, H - 26);
    for (let k = a; k <= b; k++) {
      const x = px(k), now = k === D.i, goal = k === D.goal; g.fillStyle = now ? cfg.color : "#ffffff"; g.strokeStyle = now ? "#10202b" : cfg.color; g.lineWidth = now ? 6 : 5; g.beginPath(); g.arc(x, y, now ? 26 : 16, 0, 7); g.fill(); g.stroke();
      if (goal) { g.fillStyle = "#f5b800"; g.font = "900 44px sans-serif"; g.textAlign = "center"; g.fillText("★ 목적지", x, y + 58); }
      g.save(); g.translate(x + 4, y - (now ? 38 : 28)); g.rotate(-0.7); g.textAlign = "left"; g.fillStyle = now ? "#10202b" : "#2a3640"; g.font = `${now || goal ? 800 : 700} ${now ? 40 : 32}px sans-serif`; g.fillText(D.names[k], 0, 0); g.restore();
    }
    g.fillStyle = "#10202b"; g.font = "800 30px sans-serif"; g.textAlign = "center"; g.fillText("지금 여기", px(D.i), y + (D.i === D.goal || Math.abs(D.i - D.goal) === 1 ? 104 : 60));
  });
  const exitMap = (w, h) => K.canvasTex(1024, Math.round((1024 * h) / w), (g, W, H) => {
    g.fillStyle = "#fff8dc"; g.fillRect(0, 0, W, H); g.fillStyle = "#f2c21b"; g.fillRect(0, 0, W, 78); g.fillStyle = "#10202b"; g.font = "800 40px sans-serif"; g.textBaseline = "middle"; g.fillText(`${cfg.name}역 나가는 곳`, 28, 40);
    const ex = cfg.exits || [], rowH = Math.min(150, (H - 100) / Math.max(1, ex.length));
    ex.forEach((e, k) => { const y = 100 + k * rowH + rowH / 2; g.fillStyle = "#f2c21b"; g.fillRect(28, y - 34, 68, 68); g.fillStyle = "#10202b"; g.font = "900 44px sans-serif"; g.textAlign = "center"; g.fillText(`${k + 1}`, 62, y + 2); g.textAlign = "left"; g.font = "800 30px sans-serif"; g.fillText(`${e.dir || ""} 출구`, 120, y - 16); g.font = "600 24px sans-serif"; g.fillStyle = "#3a4650"; g.fillText(e.places?.length ? e.places.slice(0, 3).join(" · ") : "가까운 탐험 장소가 없어요", 120, y + 20); });
  });
  const board = (draw, w, h, x, y, z, ry) => { const n = [Math.sin(ry), Math.cos(ry)]; put(st, new THREE.Mesh(new THREE.PlaneGeometry(w + 0.12, h + 0.12), M.steel), x, y, z, ry); put(st, new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: draw(w, h) })), x + n[0] * 0.01, y, z + n[1] * 0.01, ry); };
  board(lineMap, 2.6, 1.5, 5.92, Y1 + 1.75, -4.4, -Math.PI / 2); board(exitMap, 2.6, 1.5, 5.92, Y1 + 1.75, 4.4, -Math.PI / 2); board(lineMap, 2.8, 1.5, -13.98, Y1 + 1.75, 0, Math.PI / 2); board(exitMap, 2.8, 1.5, -14.24, Y1 + 1.75, 0, -Math.PI / 2); B(-14.24, -13.98, Y1 + 2.6, Y1 + 2.66, -1.55, 1.55, M.line); B(-14.26, -13.96, Y1, Y1 + 0.12, -1.52, 1.52, M.black); B(-14.2, -14.02, Y1, Y1 + 2.6, -1.5, 1.5, M.steel);
  // 교통카드 충전기 두 대(개찰구 북쪽 울타리 앞)
  for (const z of [-6.9, -5.7]) {
    B(-1.6, -0.9, Y1, Y1 + 1.82, z - 0.5, z + 0.5, M.machine); B(-1.62, -0.88, Y1, Y1 + 0.1, z - 0.51, z + 0.51, M.black); B(-0.92, -0.86, Y1 + 1.8, Y1 + 1.86, z - 0.5, z + 0.5, M.lamp); B(-1.0, -0.76, Y1 + 0.72, Y1 + 0.76, z - 0.42, z + 0.42, M.steel);
    front(-0.89, Y1 + 0.95, z, Math.PI / 2, 0.92, 1.66, (g, W, H) => {
      const rr = (x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }, tx = (t, x, y, f, c, al = "center") => { g.fillStyle = c; g.font = f; g.textAlign = al; g.textBaseline = "middle"; g.fillText(t, x, y); };
      const bg = g.createLinearGradient(0, 0, W, 0); bg.addColorStop(0, "#dfe5ea"); bg.addColorStop(0.5, "#f7f9fa"); bg.addColorStop(1, "#d3dae0"); g.fillStyle = bg; g.fillRect(0, 0, W, H); g.fillStyle = "#2f6fb5"; g.fillRect(0, 0, W, 46); tx("교통카드 충전 · 발매", W / 2, 24, "800 22px sans-serif", "#ffffff");
      rr(20, 60, 146, 128, 8, "#0c1822"); rr(26, 66, 134, 116, 5, "#e8f4ff"); tx("충전할 금액", 93, 84, "800 17px sans-serif", "#143049"); ["1,000", "3,000", "5,000", "10,000"].forEach((v, k) => { rr(32 + (k % 2) * 62, 100 + (k >> 1) * 38, 58, 32, 5, "#1f7fd1"); tx(v, 61 + (k % 2) * 62, 117 + (k >> 1) * 38, "800 16px sans-serif", "#ffffff"); });
      rr(180, 62, 58, 52, 6, "#22303c"); rr(190, 84, 38, 6, 3, "#000000"); tx("지폐", 209, 74, "700 12px sans-serif", "#9fe0ff"); rr(180, 124, 58, 64, 6, "#22303c"); g.fillStyle = "#000000"; g.fillRect(207, 146, 4, 26); tx("동전", 209, 136, "700 12px sans-serif", "#9fe0ff");
      rr(52, 214, 152, 60, 8, "#17212b"); rr(62, 222, 132, 44, 5, "#24506f"); tx("카드 올려놓는 곳", 128, 244, "800 15px sans-serif", "#bfe8ff"); rr(46, 316, 164, 72, 8, "#aab4bc"); rr(56, 328, 144, 48, 6, "#2a333b"); tx("거스름돈 · 카드 나오는 곳", 128, 402, "700 13px sans-serif", "#43505b"); g.fillStyle = "#f2c21b"; g.fillRect(0, H - 14, W, 6);
    });
  }
  B(-1.5, -0.9, Y1 + 1.82, Y1 + 2.4, -7.45, -5.15, M.machine); put(st, plate(K, "💳 교통카드 충전", 2.3, 0.5, "#2f6fb5", "#ffffff"), -0.88, Y1 + 2.15, -6.3, Math.PI / 2);
  // 엘리베이터: 길 ↔ 대합실 한 대, 대합실 ↔ 승강장 두 대. 문 앞에 서면 탈 수 있어요.
  const liftDoor = (label) => K.canvasTex(256, 420, (g, W, H) => {
    g.fillStyle = "#39434b"; g.fillRect(0, 0, W, H); g.fillStyle = cfg.color; g.fillRect(0, 0, W, 54); g.fillStyle = "#ffffff"; g.font = "800 30px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(`${label}  ⇅`, W / 2, 29);
    for (const e of [0, 1]) { const x = 14 + e * 115, gr = g.createLinearGradient(x, 0, x + 113, 0); gr.addColorStop(0, "#a4afb7"); gr.addColorStop(0.3, "#e9eef1"); gr.addColorStop(0.55, "#c3ccd2"); gr.addColorStop(1, "#9aa6ae"); g.fillStyle = gr; g.fillRect(x, 66, 113, H - 74); const wg = g.createLinearGradient(0, 100, 0, H - 60); wg.addColorStop(0, "#5d8299"); wg.addColorStop(0.5, "#a9c7d6"); wg.addColorStop(1, "#4b6d83"); g.fillStyle = "#59646c"; g.fillRect(x + 34, 96, 45, H - 170); g.fillStyle = wg; g.fillRect(x + 38, 100, 37, H - 178); g.fillStyle = "rgba(255,255,255,.35)"; g.beginPath(); g.moveTo(x + 40, 210); g.lineTo(x + 74, 130); g.lineTo(x + 74, 160); g.lineTo(x + 40, 240); g.fill(); }
    g.fillStyle = "#1d2429"; g.fillRect(W / 2 - 2, 66, 4, H - 74); g.fillStyle = "#f2c21b"; g.fillRect(14, H - 14, W - 28, 6);
  });
  const liftGlass = K.canvasTex(128, 256, (g, W, H) => { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "#dcebf2"); gr.addColorStop(0.45, "#a8c5d3"); gr.addColorStop(1, "#6f93a6"); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.fillStyle = "rgba(255,255,255,.34)"; g.beginPath(); g.moveTo(18, H); g.lineTo(70, 0); g.lineTo(100, 0); g.lineTo(48, H); g.fill(); g.strokeStyle = "#6d7a83"; g.lineWidth = 7; g.strokeRect(3, 3, W - 6, H - 6); g.lineWidth = 4; g.beginPath(); g.moveTo(0, H * 0.62); g.lineTo(W, H * 0.62); g.stroke(); });
  const liftGlassM = new THREE.MeshLambertMaterial({ map: liftGlass }); liftGlassM.userData.gloss = 0.9;
  const lifts = [], lift = (x0, x1, z0, z1, y, face, label) => {
    B(x0, x1, y, y + 2.6, z0, z1, M.lift); const za = Math.min(z0, z1), zb = Math.max(z0, z1), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = zb - za, fx = face[0], fz = face[1], px = cx + fx * (w / 2 + 0.02), pz = cz + fz * (d / 2 + 0.02), ry = Math.atan2(fx, fz);
    const dm = new THREE.MeshLambertMaterial({ map: liftDoor(label) }); dm.userData.gloss = 0.6; put(st, new THREE.Mesh(new THREE.PlaneGeometry(1.24, 2.03), dm), px, y + 1.03, pz, ry);
    put(st, plate(K, "🛗 엘리베이터", 1.3, 0.34, "#1d3b6b", "#ffffff"), px, y + 2.32, pz, ry);
    for (const [ax, az] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (ax !== fx || az !== fz) put(st, new THREE.Mesh(new THREE.PlaneGeometry((ax ? d : w) - 0.1, 2.3), liftGlassM), cx + ax * (w / 2 + 0.012), y + 1.25, cz + az * (d / 2 + 0.012), Math.atan2(ax, az));
    B(x0 - 0.04, x1 + 0.04, y + 2.5, y + 2.64, za - 0.04, zb + 0.04, M.line);
    return { x: cx + fx * (w / 2 + 0.9), y, z: cz + fz * (d / 2 + 0.9) };
  };
  const topAt = UG ? { box: [15.2, 16.8, 4.4, 6.0], face: [0, -1] } : { box: [6.2, 7.8, 17.2, 18.8], face: [0, 1] };
  lifts.push({ a: lift(...topAt.box, YS, topAt.face, "대합실"), b: lift(4.4, 6, 6.2, 7.8, Y1, [-1, 0], "길"), name: "길 ↔ 대합실" });
  for (const s of [-1, 1]) lifts.push({ a: lift(-21.4, -19.8, s * 6.6, s * 8, Y1, [0, -s], "승강장"), b: lift(-21.4, -19.8, s * 6.6, s * 8, Y2, [0, -s], "대합실"), name: "대합실 ↔ 승강장" });
  // 승강장으로 내려가는 계단 두 곳 + 방면 안내판
  const psd = { "-1": [], 1: [] }, leds = { "-1": null, 1: null }, leaf = {}, leafMat = new THREE.MeshLambertMaterial({ color: 0xcfe8f0, transparent: true, opacity: 0.45 });
  const arrowMat = new THREE.MeshBasicMaterial({ transparent: true, map: K.canvasTex(256, 154, (g, W, H) => { g.clearRect(0, 0, W, H); g.fillStyle = "#2f7d4f"; const ar = (cx, up) => { g.beginPath(); if (up) { g.moveTo(cx, 20); g.lineTo(cx + 26, 60); g.lineTo(cx + 10, 60); g.lineTo(cx + 10, 130); g.lineTo(cx - 10, 130); g.lineTo(cx - 10, 60); g.lineTo(cx - 26, 60); } else { g.moveTo(cx, 134); g.lineTo(cx + 26, 94); g.lineTo(cx + 10, 94); g.lineTo(cx + 10, 24); g.lineTo(cx - 10, 24); g.lineTo(cx - 10, 94); g.lineTo(cx - 26, 94); } g.closePath(); g.fill(); }; ar(40, true); ar(216, true); g.fillStyle = "#d8382e"; ar(128, false); }) });   // 문 앞 바닥: 타는 줄(양옆 초록) · 내리는 길(가운데 빨강)
  for (const s of [-1, 1]) {
    const d = cfg.dirs[s];
    stairs("x", -8, -17, Y1, Y2, s * 6.7, s * 7.9, 20); B(-17, -8, Y2, Y1 + 1.1, s * 6.6, s * 6.7, M.wall); B(-17.1, -17, Y1, Y1 + 1.1, s * 6.6, s * 8, M.wall); B(-17, -8, Y1 + 1.1, Y1 + 1.16, s * 6.58, s * 6.72, M.steel); incline("x", -8, -17, Y1 + 0.84, Y2 + 0.84, s * 6.712, M.lamp, 0.014);
    if (d) put(st, K.sign(s < 0 ? `${dirName(d)} 방면 ▶` : `◀ ${dirName(d)} 방면`, `다음 역 ${d.next}`, cfg.color, 4.4, 1.15), -7.6, Y1 + 2.72, s * 4.3, Math.PI / 2);
    else { put(st, plate(K, "열차가 서지 않아요", 3.6, 0.8, "#5b6167", "#ffffff", "이 역이 마지막 역이에요"), -7.6, Y1 + 2.8, s * 4.3, Math.PI / 2); B(-8.1, -7.9, Y1, Y1 + 1.1, s * 6.6, s * 8, M.yellow); }
    B(-7.7, -7.5, Y1 + 3.3, Y1 + 3.4, s * 2.2, s * 6.4, M.steel);
    put(st, plate(K, "⬆ 나가는 곳", 1.5, 0.55, "#f2c21b", "#10202b", cfg.xfer.length ? "갈아타는 곳" : "Exit"), -17.05, Y2 + 2.75, s * 7.3, -Math.PI / 2);
    // ── 승강장 ──
    B(-34, 14, Y2 - 1.2, Y2, s * 5, s * 9, M.plat); B(-34, 14, Y2, Y2 + 0.012, s * 5.5, s * 5.85, M.yellow); B(-34, 14, Y2 - 0.25, Y2 + 0.005, s * 4.992, s * 5.12, M.white);
    for (let x = -30; x <= 10; x += 5) { const a = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.9), arrowMat); a.rotation.x = -Math.PI / 2; a.rotation.z = s > 0 ? 0 : Math.PI; a.position.set(x, Y2 + 0.016, s * 6.45); marks.add(a); }
    vending(12.6, Y2, s * 8.5, s > 0 ? Math.PI : 0, s > 0 ? "#2f6fb5" : "#d8382e"); bin(-30.5, Y2, s * 8.6);
    if (UG) for (const [k, x] of [[4, 3.6], [5, -14.8]]) poster(k + (s > 0 ? 1 : 0), x, Y2 + 2.0, s * 8.94, s > 0 ? Math.PI : 0, 1.4, 1.8);
    if (UG) { B(-34, 14, Y2, Y1 - 0.3, s * 9, s * 9.2, M.wall); B(-34, 14, Y2 + 1.0, Y2 + 1.16, s * 8.97, s * 9, M.line); for (const x of [-34.2, 14]) B(x, x + 0.2, Y2, Y1 - 0.3, s * 5, s * 9, M.wall); B(-22, 6, Y1 - 0.5, Y1 - 0.3, s * 8, s * 9, M.ceil); for (let x = -30; x <= 10; x += 5) if (x < -18 || x > -7) { B(x - 2.3, x + 2.3, Y1 - 0.56, Y1 - 0.5, s * 7.08, s * 7.32, M.lamp); B(x - 2.34, x + 2.34, Y1 - 0.51, Y1 - 0.3, s * 7.03, s * 7.37, M.steel); } flat(aoMat, -10, Y2 + 0.02, s * 8.6, 48, 0.8, s > 0 ? Math.PI : 0); }
    else {   // 지상역: 벽 대신 울타리, 지붕은 기둥 위에. 하늘이 보여요.
      B(-34, 14, Y2, Y2 + 1.2, s * 9, s * 9.08, M.glass); B(-34, 14, Y2 + 1.2, Y2 + 1.27, s * 8.97, s * 9.11, M.steel); for (const x of [-34.1, 14]) B(x, x + 0.1, Y2, Y2 + 1.2, s * 5, s * 9, M.glass);
      for (const [a, b] of [[-34, -22], [6, 14]]) { B(a, b, Y2 + 3.5, Y2 + 3.62, s * 4.6, s * 9.4, M.line); B(a + 0.05, b - 0.05, Y2 + 3.44, Y2 + 3.5, s * 4.65, s * 9.35, M.white); for (let x = -30; x <= 10; x += 5) if (x - 2.3 > a && x + 2.3 < b) B(x - 2.3, x + 2.3, Y2 + 3.4, Y2 + 3.44, s * 7.08, s * 7.32, M.lamp); for (let x = a + 1; x <= b - 1; x += 5) B(x - 0.09, x + 0.09, Y2, Y2 + 3.5, s * 8.75, s * 8.93, M.steel); }
    }
    for (const x of [-28, -2, 9]) { put(st, K.sign(cfg.name, d ? `${dirName(d)} 방면 · 다음 역 ${d.next}` : "열차가 서지 않는 승강장", cfg.color, 3.4, 1.0), x, Y2 + 2.05, s * 8.9, s < 0 ? 0 : Math.PI); if (!UG) B(x - 1.75, x + 1.75, Y2 + 1.5, Y2 + 2.6, s * 8.92, s * 8.98, M.steel); }
    for (const x of [-26, 4]) { for (let k = -2; k <= 1; k++) { B(x + k * 0.56 + 0.04, x + k * 0.56 + 0.52, Y2 + 0.4, Y2 + 0.47, s * 8.15, s * 8.62, M.line); B(x + k * 0.56 + 0.04, x + k * 0.56 + 0.52, Y2 + 0.47, Y2 + 0.95, s * 8.62, s * 8.68, M.line); } B(x - 1.12, x + 1.12, Y2 + 0.3, Y2 + 0.4, s * 8.3, s * 8.5, M.steel); for (const e of [-1.0, 0.92]) B(x + e, x + e + 0.08, Y2, Y2 + 0.3, s * 8.3, s * 8.5, M.steel); }
    // 도착 안내 전광판(양면)
    if (d) { const c = document.createElement("canvas"); c.width = 512; c.height = 128; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.MeshBasicMaterial({ map: t }); for (const [x, ry] of [[-3.9, Math.PI / 2], [-4.1, -Math.PI / 2]]) put(dyn, new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.8), m), x, Y2 + 2.75, s * 7, ry); B(-4.08, -3.92, Y2 + 2.3, Y2 + 3.2, s * 5.38, s * 8.62, M.dark); B(-4.05, -3.95, Y2 + 3.2, Y2 + 3.6, s * 6.95, s * 7.05, M.steel); leds[s] = { c, t, key: "" }; }
    // 스크린도어: 유리벽 + 문 아홉 곳(문짝은 열차가 서면 열려요)
    const psdLedM = plate(K, "◀ 열리는 문 ▶", 0.8, 0.18, "#101418", "#ffb000").material;
    B(-34, 14, Y2 + 2.2, Y2 + 2.65, s * 4.92, s * 5.08, M.white); B(-34, 14, Y2 + 2.3, Y2 + 2.42, s * 4.9, s * 5.1, M.line); if (UG) { B(-34, 14, Y2 + 2.65, Y1 - 0.3, s * 4.95, s * 5.05, M.wall); B(-34, 14, Y2 + 2.65, Y2 + 2.71, s * 4.9, s * 5.1, M.steel); } let x0 = -34, dn = 0;
    for (let x = -30; x <= 10; x += 5) {
      B(x0, x - 0.85, Y2, Y2 + 2.2, s * 4.97, s * 5.03, M.glass); B(x - 0.9, x - 0.82, Y2, Y2 + 2.2, s * 4.93, s * 5.07, M.steel); B(x + 0.82, x + 0.9, Y2, Y2 + 2.2, s * 4.93, s * 5.07, M.steel); x0 = x + 0.85;
      for (const k of [-1, 1]) { const grp = (leaf[s + "" + k] ||= (() => { const g = new THREE.Group(); g.userData.x0 = 0; g.userData.k = k; dyn.add(g); psd[s].push(g); return g; })()); const a = x + k * 0.41 - 0.41, b = x + k * 0.41 + 0.41; B(a, b, Y2, Y2 + 2.2, s * 4.98, s * 5.02, leafMat, grp); B(a, b, Y2, Y2 + 0.16, s * 4.965, s * 5.035, M.steel, grp); B(a, b, Y2 + 2.12, Y2 + 2.2, s * 4.965, s * 5.035, M.steel, grp); const e = k < 0 ? a : b - 0.05; B(e, e + 0.05, Y2, Y2 + 2.2, s * 4.965, s * 5.035, M.steel, grp); B(a, b, Y2 + 1.3, Y2 + 1.36, s * 4.977, s * 5.023, M.line, grp); }   // 문짝: 유리 + 아래 발판·위 틀·바깥 세로틀 + 눈높이 노선 색 띠(유리에 부딪히지 않게)
      dn++; for (const side of [-1, 1]) put(st, plate(K, `${s > 0 ? 2 : 1}-${dn}`, 0.5, 0.22, "#1d2b3a", "#ffffff"), x - 0.5, Y2 + 2.52, s * (5 + side * 0.085), s * side > 0 ? 0 : Math.PI); put(st, new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.18), psdLedM), x + 0.25, Y2 + 2.52, s * 5.086, s > 0 ? 0 : Math.PI);   // 문 번호(승강장 쪽·선로 쪽) + 문 위 작은 안내 표시(승강장 쪽)
    }
    B(x0, 14, Y2, Y2 + 2.2, s * 4.97, s * 5.03, M.glass);
    for (const r of [-0.72, 0.72]) { B(-130, 110, Y2 - 1.12, Y2 - 1.06, s * 3.3 + r - 0.04, s * 3.3 + r + 0.04, M.steel); B(-130, 110, Y2 - 1.12, Y2 - 1.1, s * 3.3 + r - 0.08, s * 3.3 + r + 0.08, M.black); }
    for (let x = -46; x <= 26; x += 0.65) for (const r of [-0.72, 0.72]) B(x - 0.3, x + 0.3, Y2 - 1.2, Y2 - 1.12, s * 3.3 + r - 0.14, s * 3.3 + r + 0.14, M.concrete);   // 콘크리트 침목 받침(레일마다 한 덩이)
    B(-130, 110, Y2 - 1.2, Y2 - 1.192, s * 3.3 - 0.18, s * 3.3 + 0.18, M.black);   // 가운데 물길
    { const yc = Y2 + 3.55; B(-130, 110, yc, yc + 0.12, s * 3.3 - 0.05, s * 3.3 + 0.05, M.skirt); B(-130, 110, yc - 0.03, yc, s * 3.3 - 0.012, s * 3.3 + 0.012, mat(0xb87333)); for (let x = -46; x <= 26; x += 6) { B(x - 0.04, x + 0.04, yc + 0.12, UG ? Y1 - 0.3 : yc + 1.2, s * 3.3 - 0.04, s * 3.3 + 0.04, M.skirt); if (!UG && s > 0) B(x - 0.1, x + 0.1, Y2 - 1.2, yc + 1.3, -0.1, 0.1, M.skirt); if (!UG) B(x - 0.04, x + 0.04, yc + 1.2, yc + 1.28, Math.min(0, s * 3.4), Math.max(0, s * 3.4), M.skirt); } }   // 전차선(강체 가선 + 구리 선) · 매다는 쇠 · 지상역은 두 선로 사이 기둥에서 팔을 뻗어요
    if (UG) for (const [a, b] of [[-130, -34.2], [14.2, 110]]) B(a, b, Y2 - 1.5, Y1 - 0.3, s * 5, s * 5.3, M.dark);
  }
  if (UG) { for (let x = -122; x <= 106; x += 12) if (x < -35 || x > 15) for (const s of [-1, 1]) B(x - 0.3, x + 0.3, Y2 + 2.25, Y2 + 2.37, s * 4.9, s * 5, M.lamp); }   // 터널 벽등(12 m 마다)
  else for (const s of [-1, 1]) for (let x = -20; x <= 5; x += 5) if (x < -18 || x > -7) B(Math.max(-21.8, x - 2.3), Math.min(5.9, x + 2.3), Y1 - 0.56, Y1 - 0.5, s * 7.08, s * 7.32, M.lamp);   // 지상역: 역사 아래 승강장 등
  B(-130, 110, Y2 - 1.5, Y2 - 1.2, -5, 5, UG ? M.bed : M.gravel); B(-22, 6, Y1 - 0.5, Y1 - 0.3, -6.6, 6.6, M.ceil); for (const s of [-1, 1]) for (const [a, b] of [[-22, -17.1], [-8, 6]]) B(a, b, Y1 - 0.5, Y1 - 0.3, s * 6.6, s * 8, M.ceil);
  if (UG) { B(-34, -22, Y1 - 0.5, Y1 - 0.3, -9, 9, M.ceil); B(6, 14, Y1 - 0.5, Y1 - 0.3, -9, 9, M.ceil); for (const [a, b] of [[-130, -34], [14, 110]]) B(a, b, Y1 - 0.5, Y1 - 0.3, -5.3, 5.3, M.dark); }
  else { B(-130, 110, Y2 - 1.5, Y2 - 0.3, -9.4, -9, M.gravel); B(-130, 110, Y2 - 1.5, Y2 - 0.3, 9, 9.4, M.gravel); for (const [a, b] of [[-130, -34], [14, 110]]) for (const s of [-1, 1]) B(a, b, Y2 - 1.5, Y2 - 1.2, s * 5, s * 9, M.gravel); }
  for (let x = -21; x <= 5; x += 6.5) B(x - 0.22, x + 0.22, Y2 - 1.2, Y1 - 0.5, -0.22, 0.22, M.wall);
  // 사람들
  [[-6, Y1, 3, 1.2], [-12, Y1, -2, -1], [3, Y1, -1, 2.4], [-18, Y1, 4, 0.4], [1, Y1, 5.5, 3.3], [-26, Y2, -7.4, 0.2], [-4, Y2, -7.5, 0], [8, Y2, -7.8, -0.6], [-29, Y2, 8.1, 2.2], [1, Y2, 7.5, 3.14], [10, Y2, 7.6, 2.6]].forEach(([x, y, z, yaw], k) => { try { K.human(st, x, y, z, yaw, 31 + k * 7, "stand"); blob(x, y, z, 0.95); cuts.push([x - 0.35, x + 0.35, z - 0.35, z + 0.35, y]); } catch { /* 사람 없이도 괜찮아요 */ } });
  // 걸어 다니는 사람들: 정해진 길을 오가요. 열차에서 내리는 사람들은 문이 열릴 때 나와 계단 쪽으로 걸어가요.
  [[[5, Y1, -3.4], [0.6, Y1, -3.4], [0.6, Y1, 3.6], [5, Y1, 3.6]], [[-4, Y1, -4.6], [-19, Y1, -4.6]], [[-19, Y1, 4.9], [-5, Y1, 4.9]], [[-12.2, Y1, 2.6], [-3.4, Y1, 2.6]], [[-32, Y2, -6.15], [11, Y2, -6.15]], [[10, Y2, 6.15], [-32, Y2, 6.15]]].forEach((p, k) => walker(53 + k * 11, p));
  if (UG) walker(131, [[16, YS, -5.2], [30, YS, -5.2]]); walker(143, [[-3, YS, -23], [9, YS, -23]]); walker(157, [[9, YS, 24], [-3, YS, 24]]);
  const alight = { "-1": [], 1: [] }; for (const s of [-1, 1]) if (cfg.dirs[s]) [-25, -10, 0, 5].forEach((x, k) => { const w = walker(171 + k * 13 + (s > 0 ? 7 : 0), x < -17 ? [[x, Y2, s * 4.0], [x, Y2, s * 6.5], [-18.6, Y2, s * 7.3]] : [[x, Y2, s * 4.0], [x, Y2, s * 6.1], [-17.9, Y2, s * 6.1], [-18.5, Y2, s * 7.3]], true); if (w) alight[s].push(w); });
  const boarders = { "-1": [], 1: [] }; for (const s of [-1, 1]) if (cfg.dirs[s] && cfg.mode !== "out") [-20, -5, 5].forEach((x, k) => { const w = walker(229 + k * 17 + (s > 0 ? 5 : 0), [[x + 0.95, Y2, s * 6.35], [x + 0.3, Y2, s * 5.7], [x, Y2, s * 4.0]], true); if (w) { w.face = s < 0 ? 0 : Math.PI; go(w, true); boarders[s].push(w); } });   // 문 옆에 줄 서 있다가, 내리는 사람이 다 내리면 타요
  // 길 안내 표시: 다음에 갈 곳 위에서 통통 튀는 노란 화살표
  // ── 주요 역의 실제 특징(cfg.look): 1번 출구 앞에 그 역을 알아볼 수 있는 문과 조형물을 세워요. 걷는 길 바깥에 기둥을 둬서 아래로 지나다녀요 ──
  if (cfg.look) try {
    const L = cfg.look, AX = UG, a0 = UG ? 21.8 : -21.2, c0 = UG ? 0 : 3, hw = UG ? 7.0 : 7.6, ky = UG ? 0.85 : 0.68, dk = mat(0x2a3440), white = mat(0xf4f6f8);
    const Bg = (a, b, y0, y1, c, d, m) => (AX ? B(a0 + a, a0 + b, YS + y0 * ky, YS + y1 * ky, c0 + c, c0 + d, m) : B(c0 + c, c0 + d, YS + y0 * ky, YS + y1 * ky, a0 + a, a0 + b, m));
    const at = (o, a, y, c) => { o.position.set(AX ? a0 + a : c0 + c, YS + y * ky, AX ? c0 + c : a0 + a); st.add(o); return o; };
    const sign = (w, h, y, bg, fg, sub = L.sub) => (AX ? [Math.PI / 2, -Math.PI / 2] : [Math.PI, 0]).forEach((ry, k) => { const p = at(plate(K, L.text, w, h * ky, bg, fg, sub), (AX ? 0.33 : -0.33) * (k ? -1 : 1), y, 0); p.rotation.y = ry; });   // 들어올 때·나갈 때 모두 읽히게 두 면
    if (L.gate === "china") {   // 차이나타운 패루: 붉은 기둥, 초록 기와지붕 두 층
      const red = mat(0xc0392b), green = mat(0x2e7d5b), gold = mat(0xe8b923);
      for (const s of [-1, 1]) { Bg(-0.3, 0.3, 0, 5.0, s * hw - 0.3, s * hw + 0.3, red); Bg(-0.44, 0.44, 0, 0.5, s * hw - 0.44, s * hw + 0.44, M.concrete); Bg(-0.12, 0.12, 6.7, 6.95, s * 3.0 - 0.12, s * 3.0 + 0.12, gold); }
      Bg(-0.25, 0.25, 4.0, 4.5, -hw, hw, red); Bg(-0.25, 0.25, 4.9, 5.2, -hw - 0.3, hw + 0.3, red); Bg(-0.9, 0.9, 5.2, 5.42, -hw - 1.0, hw + 1.0, green); Bg(-0.6, 0.6, 5.42, 5.6, -hw - 0.6, hw + 0.6, green);
      Bg(-0.25, 0.25, 5.6, 6.3, -2.6, 2.6, red); Bg(-0.9, 0.9, 6.3, 6.52, -3.6, 3.6, green); Bg(-0.55, 0.55, 6.52, 6.7, -3.1, 3.1, green);
      sign(3.2, 0.62, 5.95, "#1c2f6b", "#f1c84b", "");   // 현판에는 글자만
    } else {   // 안내 아치: 짙은 기둥 둘 + 이름 띠
      const band = L.color || "#1d2b3a";
      for (const s of [-1, 1]) { Bg(-0.22, 0.22, 0, 4.6, s * hw - 0.22, s * hw + 0.22, dk); Bg(-0.36, 0.36, 0, 0.4, s * hw - 0.36, s * hw + 0.36, M.concrete); }
      Bg(-0.25, 0.25, 3.75, 4.95, -hw, hw, mat(band)); Bg(-0.3, 0.3, 4.95, 5.08, -hw - 0.2, hw + 0.2, dk);
      sign(hw * 1.75, 1.05, 4.35, band, "#ffffff");
      const y = 5.08;
      if (L.top === "plane") { Bg(-0.1, 0.1, y, y + 0.5, -0.1, 0.1, dk); Bg(-0.28, 0.28, y + 0.5, y + 1.06, -2.4, 2.2, white); Bg(-0.2, 0.2, y + 0.6, y + 0.96, 2.2, 2.6, white); Bg(-2.1, 2.1, y + 0.66, y + 0.76, -0.7, 0.3, white); Bg(-0.8, 0.8, y + 0.9, y + 0.98, -2.4, -1.9, white); Bg(-0.06, 0.06, y + 1.06, y + 1.8, -2.4, -1.75, mat(0x1f6fd0)); Bg(-0.29, 0.29, y + 0.82, y + 0.94, -1.6, 1.7, mat(0x24313c)); }
      else if (L.top === "ball") { at(new THREE.Mesh(new THREE.SphereGeometry(0.75, 16, 12), white), 0, y + 0.75, 0); for (const [a, h, c] of [[0.74, 0.1, 0], [-0.74, -0.1, 0], [0, 0.74, 0.1], [0.1, 0, 0.74], [0, -0.1, -0.74], [0.5, 0.5, 0.25], [-0.5, 0.45, -0.3], [-0.45, -0.45, 0.4], [0.4, -0.5, -0.35]]) at(new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), dk), a * 0.92, y + 0.75 + h * 0.92, c * 0.92); }
      else if (L.top === "bowls") { const g = mat(0xd5dbe1); for (const c of [-2.3, 0, 2.3]) { const m = at(new THREE.Mesh(new THREE.ConeGeometry(1.05, 1.2, 18), g), 0, y + 0.6, c); m.rotation.x = Math.PI; } }
      else if (L.top === "mountain") { const g = mat(0x3f8a4b); at(new THREE.Mesh(new THREE.ConeGeometry(2.3, 2.0, 7), g), 0, y + 1.0, 0.6); at(new THREE.Mesh(new THREE.ConeGeometry(1.5, 1.3, 6), mat(0x57a35f)), 0, y + 0.65, -2.0); }
      else if (L.top === "bus") { Bg(-0.5, 0.5, y + 0.18, y + 1.15, -1.7, 1.7, mat(0x2456c8)); Bg(-0.52, 0.52, y + 0.62, y + 0.98, -1.5, 1.5, mat(0x24313c)); for (const c of [-1.1, 1.1]) Bg(-0.54, 0.54, y, y + 0.36, c - 0.2, c + 0.2, dk); }
      else if (L.top === "boat") { Bg(-0.45, 0.45, y + 0.05, y + 0.5, -1.6, 1.6, mat(0x2f5d8a)); Bg(-0.3, 0.3, y + 0.5, y + 0.95, -0.1, 0.8, white); Bg(-0.04, 0.04, y + 0.5, y + 1.9, -0.75, -0.67, dk); Bg(-0.02, 0.02, y + 1.5, y + 1.85, -0.67, -0.15, mat(0xd8382e)); }
    }
  } catch (e) { console.warn("station look", e); }   // 꾸밈이 없어도 역은 그대로예요
  grounded();
  try { K.bake(st); fuse(THREE, st); } catch (e) { console.warn("station bake", e); }   // 합치지 못해도 그려져요
  const plates = [], wp = new THREE.Vector3(); st.updateMatrixWorld(true); st.traverse((o) => { if (o.isMesh && o.geometry.type === "PlaneGeometry" && o.material.map) plates.push({ o, y: o.getWorldPosition(wp).y }); });   // 글자판: 다른 층의 것은 안 그려요(frame)
  for (const g of [crowns, marks, ...Object.values(leaf)]) try { K.bake(g); } catch { /* 그대로 그려요 */ }
  const L = LAMP[TH.top] || LAMP.flat, U = { uMode: { value: new THREE.Vector4(L.mode, L.z || 0, 0, UG ? 1 : 0) }, uLampC: { value: new THREE.Vector3(...L.c) }, uHead: { value: new THREE.Vector4(0, 0, 0, 0) }, uWallC: { value: new THREE.Color(TH.wall[1]) }, uBand: { value: new THREE.Color(cfg.color) } }, seen = [new Map(), new Map()], light = STOP ? () => {} : (o, train = 0) => { try { lightUp(THREE, o, U, seen[train], train); } catch (e) { console.warn("station light", e); } };
  light(root);
  return { root, dyn, U, light, traffic, xw, flaps, psd, leds, lifts, escs, exits, YS, cuts, plates, walkers, alight, boarders, busOff: { "-1": [], 1: [] }, busOn: { "-1": [], 1: [] }, guide, ring, cone, stem, escTex: M.esc.map };
}

// 걸을 수 있는 곳: 평평한 곳(y) 또는 계단(축 ax 를 따라 높이가 달라져요). 같은 자리에 층이 겹치면 지금 높이와 가까운 쪽으로.
function zonesOf(cfg, built) {
  const YS = built.YS, Z = [
    { id: "unpaid", x0: -1.55, x1: 5.9, z0: -7.7, z1: 7.7, y: Y1, cuts: [[-1.6, -0.75, -7.6, -5.0], [4.3, 6, 6.1, 7.8]] }, { id: "gate", x0: -2.45, x1: -1.55, z0: -2.7, z1: 2.7, y: Y1, gate: true },
    { id: "paid", x0: -21.6, x1: -2.45, z0: -6.3, z1: 6.3, y: Y1, cuts: [[-14.6, -13.6, -1.8, 1.8]] },
  ];
  built.exits.forEach((d, k) => {
    const s = d === "S" ? 1 : -1, n = k + 1;
    if (d === "E") Z.push({ id: "street", exit: n, x0: 14, x1: 31, z0: -6.5, z1: 6.5, y: YS, cuts: [[15.1, 16.9, 4.3, 6.1]] }, { id: "stairA", exit: n, ax: "x", x0: 5.9, x1: 14, z0: -1.95, z1: -0.1, ya: Y1, yb: YS }, { id: "stairA", exit: n, esc: true, ax: "x", x0: 5.9, x1: 14, z0: 0.3, z1: 1.95, ya: Y1, yb: YS });
    else Z.push({ id: "street", exit: n, x0: -4, x1: 10, z0: Math.min(s * 16, s * 28), z1: Math.max(s * 16, s * 28), y: YS, cuts: s > 0 && cfg.surface ? [[6.1, 7.9, 17.1, 18.9]] : [] }, { id: "stairA", exit: n, ax: "z", x0: 1.75, x1: 4.25, z0: Math.min(s * 7.7, s * 16), z1: Math.max(s * 7.7, s * 16), ya: s > 0 ? Y1 : YS, yb: s > 0 ? YS : Y1 });
  });
  if (cfg.xfer.length) Z.push({ id: "corridor", x0: -35.6, x1: -21.6, z0: -1.7, z1: 1.7, y: Y1 });
  for (const s of [-1, 1]) {
    const mm = (a, b) => [Math.min(s * a, s * b), Math.max(s * a, s * b)], [a, b] = mm(6.3, 7.7), [pa, pb] = mm(5.45, 8.7), [ba, bb] = mm(5.45, 6.4), [sa, sb] = mm(6.85, 7.75), [la, lb] = mm(6.5, 8.1);
    Z.push({ id: "paid", x0: -7.85, x1: -2.45, z0: a, z1: b, y: Y1 });
    if (cfg.dirs[s]) Z.push({ id: "stairB", s, ax: "x", x0: -17, x1: -7.85, z0: sa, z1: sb, ya: Y2, yb: Y1 });
    Z.push({ id: "plat", s, x0: -33.6, x1: -17, z0: pa, z1: pb, y: Y2, cuts: [[-21.5, -19.7, la, lb]] }, { id: "plat", s, x0: -17.2, x1: -7.7, z0: ba, z1: bb, y: Y2 }, { id: "plat", s, x0: -7.9, x1: 13.6, z0: pa, z1: pb, y: Y2 });
  }
  for (const c of built.cuts) for (const q of Z) if (q.y != null && Math.abs(q.y - c[4]) < 0.3 && c[0] < q.x1 && c[1] > q.x0 && c[2] < q.z1 && c[3] > q.z0) (q.cuts ||= []).push(c);
  return Z;
}
function stand(x, z, y) {   // 그 자리에 설 수 있으면 { zone, y }
  let best = null;
  for (const q of S.zones) {
    if (x < q.x0 || x > q.x1 || z < q.z0 || z > q.z1) continue;
    if (q.cuts?.some((c) => x > c[0] && x < c[1] && z > c[2] && z < c[3])) continue;
    const qy = q.y ?? (q.ax === "z" ? q.ya + ((q.yb - q.ya) * (z - q.z0)) / (q.z1 - q.z0) : q.ya + ((q.yb - q.ya) * (x - q.x0)) / (q.x1 - q.x0)), d = Math.abs(qy - y);
    if (d < 0.7 && (!best || d < best.d)) best = { zone: q, y: qy, d };
  }
  return best;
}

function hud(host) {
  const el = document.createElement("div"); el.className = "station";
  el.innerHTML = `<canvas class="station-view"></canvas>
    <div class="station-sign"><b class="station-badge"></b><span class="station-hint"></span></div>
    <div class="station-card" title="교통카드 잔액"></div>
    <div class="station-joy"><i></i><b class="jl">↺</b><b class="jr">↻</b></div>
    <div class="station-btns"><button type="button" data-st="act" hidden></button><button type="button" data-st="skip">⏭ 건너뛰기</button><button type="button" data-st="quit" title="그만두기">✕</button></div>
    <div class="station-panel glass" hidden><div class="station-panel-body"></div><button type="button" data-st="shut">닫기</button></div>
    <div class="station-fade"></div>`;
  host.append(el); return el;
}
function hint(big, small) { const h = S.el.querySelector(".station-hint"), key = big + "|" + small; if (S.hintKey === key) return; S.hintKey = key; h.innerHTML = `<b></b><small></small>`; h.firstChild.textContent = big; h.lastChild.textContent = small || ""; }
function setAct(label, fn) { const b = S.el.querySelector('[data-st="act"]'); if (S.actLabel !== label) { S.actLabel = label; b.hidden = !label; b.textContent = label || ""; } S.act = fn; }
const won = (n) => `${Math.round(n).toLocaleString()}원`;
function paintCard() { S.el.querySelector(".station-card").textContent = `💳 ${won(S.cfg.balance())}`; }
function led(s, a, b, hot) {   // 전광판: 윗줄(행선지) · 아랫줄(상태)
  const L = S.built.leds[s], key = a + "|" + b + "|" + hot; if (!L || L.key === key) return; L.key = key; const x = L.c.getContext("2d");
  x.fillStyle = "#0a0c0e"; x.fillRect(0, 0, 512, 128); x.textBaseline = "middle"; x.textAlign = "left";
  let px = 44; x.font = `800 ${px}px sans-serif`; while (x.measureText(a).width > 488 && px > 16) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillStyle = hot ? "#ff5a4d" : "#ffb000"; x.fillText(a, 12, 38);
  px = 34; x.font = `700 ${px}px sans-serif`; while (x.measureText(b).width > 488 && px > 14) { px -= 2; x.font = `700 ${px}px sans-serif`; } x.fillStyle = "#7dffa0"; x.fillText(b, 12, 94); L.t.needsUpdate = true;
}

function makeTrain(s) {   // 승강장 s 쪽 선로의 열차: 안이 들여다보이고(바닥·의자·손잡이·앉은 승객), 스크린도어와 맞는 자리마다 문짝이 진짜로 열려요
  const K = S.K, { THREE, box, mat } = K, cfg = S.cfg, H = new THREE.Group(), g = new THREE.Group(), dL = new THREE.Group(), dR = new THREE.Group(); H.add(g, dL, dR);
  const M = { body: mat(0xe9edf0), band: mat(cfg.color), dark: mat(0x1c2126), glass: new THREE.MeshLambertMaterial({ color: 0x9fc8dc, transparent: true, opacity: 0.26 }), floor: mat(0x8f969d), seat: mat(cfg.color), steel: mat(0xcbd2d8), inn: mat(0xf4f5f3), lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }), under: mat(0x2a2e33), leaf: mat(0xdde2e6), pink: mat(0xe86aa6) };
  const Bx = (x0, x1, y0, y1, z0, z1, m, gr = g) => box(gr, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m);
  const N = 9, L0 = -(N * 5 + 2.5), L1 = N * 5 + 2.5, W = 1.45, HT = 2.28;   // 문은 5 m 마다(스크린도어 간격), 앞뒤로 아홉 개씩
  Bx(L0, L1, -0.12, 0, -W, W, M.floor); Bx(L0, L1, HT, HT + 0.32, -W, W, M.body); Bx(L0, L1, -1.0, -0.12, -W + 0.12, W - 0.12, M.under);
  Bx(L0, L1, 0, HT, -W, -W + 0.06, M.inn); Bx(L0, L1, 0.95, 1.7, -W + 0.06, -W + 0.075, M.dark); Bx(L0, L1, HT - 0.04, HT, -0.45, 0.45, M.lamp); Bx(L0, L1, HT - 0.05, HT, 0.5, W - 0.06, M.inn); Bx(L0, L1, HT - 0.05, HT, -W + 0.06, -0.5, M.inn);
  for (let k = -N; k <= N; k++) {
    const c = k * 5;
    for (const [a, b] of [[c - 2.5, c - 0.65], [c + 0.65, c + 2.5]]) { Bx(a, b, 0, 0.85, W - 0.06, W, M.body); Bx(a, b, 0.5, 0.62, W, W + 0.012, M.band); Bx(a, b, 1.75, HT, W - 0.06, W, M.body); Bx(a + 0.12, b - 0.12, 0.85, 1.75, W - 0.04, W - 0.02, M.glass); Bx(a, a + 0.12, 0.85, 1.75, W - 0.06, W, M.body); Bx(b - 0.12, b, 0.85, 1.75, W - 0.06, W, M.body); }
    Bx(c - 0.65, c + 0.65, 1.95, HT, W - 0.06, W, M.body);
    for (const [gr, a, b] of [[dL, c - 0.65, c], [dR, c, c + 0.65]]) { Bx(a, b, 0, 1.95, W - 0.04, W + 0.004, M.leaf, gr); Bx(a + 0.12, b - 0.1, 0.95, 1.72, W + 0.004, W + 0.012, M.dark, gr); Bx(a, b, 0.5, 0.62, W + 0.004, W + 0.014, M.band, gr); }   // 문짝(왼쪽·오른쪽으로 갈라져 열려요)
    for (const dx of [-0.78, 0.78]) Bx(c + dx - 0.02, c + dx + 0.02, 0, HT, W - 0.36, W - 0.32, M.steel);
    const pr = ((k % 4) + 4) % 4 === 0 ? M.pink : M.seat;
    Bx(c + 0.95, c + 4.05, 0.4, 0.48, -W + 0.06, -W + 0.55, pr); Bx(c + 0.95, c + 4.05, 0.48, 0.95, -W + 0.06, -W + 0.14, pr); Bx(c + 0.95, c + 4.05, 0.4, 0.48, W - 0.55, W - 0.08, M.seat); Bx(c + 0.95, c + 4.05, 1.86, 1.9, -0.72, -0.68, M.steel); Bx(c + 0.95, c + 4.05, 1.86, 1.9, 0.68, 0.72, M.steel);
    if (((k % 4) + 4) % 4 === 2) Bx(c + 2.44, c + 2.56, -0.1, HT + 0.32, W - 0.02, W + 0.02, M.dark);   // 칸 사이
    if (Math.abs(k) <= 4) { try { K.human(g, c + 1.5 + (k & 1) * 0.6, 0.48, -W + 0.32, 0, 91 + k * 7, "sit"); if (k % 2 === 0) K.human(g, c + 3.4, 0.48, -W + 0.32, 0, 17 + k * 5, "sit"); if (((k % 3) + 3) % 3 === 0) K.human(g, c - 1.3, 0, 0.15, 0.6, 43 + k * 3, "stand"); } catch { /* 사람 없이도 괜찮아요 */ } }
  }
  for (const [e, d] of [[L0, -1], [L1, 1]]) { Bx(Math.min(e, e + d * 0.5), Math.max(e, e + d * 0.5), -0.6, HT + 0.32, -W, W, M.body); Bx(Math.min(e + d * 0.5, e + d * 0.53), Math.max(e + d * 0.5, e + d * 0.53), 1.0, 2.0, -W + 0.2, W - 0.2, M.dark); Bx(Math.min(e + d * 0.5, e + d * 0.54), Math.max(e + d * 0.5, e + d * 0.54), 0.2, 0.36, -W + 0.2, W - 0.2, M.band); }
  {   // 앞쪽 전조등(빛무리까지) · 뒤쪽 빨간 꼬리등
    const red = new THREE.MeshBasicMaterial({ color: 0xff3b30 }); for (const z of [-1.0, 0.72]) { Bx(L0 - 0.55, L0 - 0.5, 0.44, 0.6, z, z + 0.28, M.lamp); Bx(L1 + 0.5, L1 + 0.55, 0.44, 0.6, z, z + 0.28, red); }
    const glow = K.canvasTex(64, 64, (c) => { const r = c.createRadialGradient(32, 32, 1, 32, 32, 32); r.addColorStop(0, "rgba(255,246,220,.95)"); r.addColorStop(0.25, "rgba(255,240,205,.4)"); r.addColorStop(1, "rgba(255,240,205,0)"); c.fillStyle = r; c.fillRect(0, 0, 64, 64); }), gm = new THREE.MeshBasicMaterial({ map: glow, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    for (const z of [-0.86, 0.86]) { const o = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.7), gm); o.rotation.y = -Math.PI / 2; o.position.set(L0 - 0.6, 0.52, z); H.add(o); }
  }
  for (const gr of [g, dL, dR]) try { K.bake(gr); fuse(THREE, gr, 2); } catch { /* 그대로 그려요 */ }
  H.userData.doors = [dL, dR]; H.rotation.y = s > 0 ? 0 : Math.PI; H.position.set(s * 170, Y2, s * 3.3); H.visible = false; S.built.light?.(H, 1); S.scene.add(H); return H;
}
const slide = (T, open, d = 0.62) => { const dd = T?.userData.doors; if (dd) { dd[0].position.x = -d * open; dd[1].position.x = d * open; } };
const go = (w, hold) => { if (!w) return; w.i = 0; w.u = 0; w.dir = 1; w.on = true; w.hold = Boolean(hold); };   // 걷는 사람을 길 처음에 세워요(hold: 서서 기다림)
// 열차 돌리기: 기다림 → 들어옴 → 내리는 사람 → 타는 시간 → 문 닫고 떠남 → 다음 열차. 급행이 있는 역에서는 급행과 일반이 번갈아 와요.
function runTrain(s, dt, here) {
  const cfg = S.cfg, d = cfg.dirs[s]; let U = S.run[s]; if (!d) return null;
  if (!U) { if (!here) return null; U = S.run[s] = { state: "wait", t: 0, n: 0, open: 0, T: makeTrain(s) }; }
  const T = U.T, ex = d.express && U.n % 2 === 0 ? d.express : null, dest = ex ? `급행 ${ex.label}행` : (d.express ? "일반 " : "") + (d.toward || `${d.label}행`), sec = (v) => Math.max(1, Math.ceil(v));
  U.t += S.panel && (U.state === "open" || U.state === "alight") ? 0 : dt; U.express = Boolean(ex);   // 안내·문제를 보는 동안은 문이 열린 채 기다려요
  if (U.state === "wait") { T.visible = false; const left = (U.n ? 9 : 6) - U.t; led(s, dest, left > 4 ? `전 역 출발 · 약 ${sec(left + 6)}초 뒤 도착` : "곧 도착해요 · 노란 선 뒤로", false); if (left <= 0) { U.state = "come"; U.t = 0; T.visible = true; if (here) cfg.onSound?.("arrive", { express: Boolean(ex), dest: ex ? ex.label : d.label }); } }
  else if (U.state === "come") { const k = Math.min(1, U.t / 6.5), e = 1 - (1 - k) ** 3; T.position.x = s * 170 * (1 - e) - 10 * e; led(s, dest, "열차가 들어오고 있어요", true); if (k >= 1) { U.state = "alight"; U.t = 0; S.built.alight[s].forEach((w, j) => setTimeout(() => S && go(w), 500 + j * 350)); if (here) cfg.onSound?.("door"); } }
  else if (U.state === "alight") { led(s, dest, "내리는 사람이 먼저예요", false); if (U.t > 3.2) { U.state = "open"; U.t = 0; for (const w of S.built.boarders[s]) w.hold = false; } }
  else if (U.state === "open") { led(s, dest, ex ? `서는 역: ${ex.stops.slice(0, 4).join(" · ")}` : "문이 열렸어요 · 타는 중", false); if (U.t > 22) { U.state = "go"; U.t = 0; if (here) cfg.onSound?.("door"); } }
  else if (U.state === "go") { led(s, dest, "문이 닫혀요 · 다음 열차를 타요", true); if (U.t > 1.6) { const k = U.t - 1.6; T.position.x = -10 - s * k * k * 2.2; if (k > 9) { U.state = "wait"; U.t = 0; U.n++; for (const w of S.built.boarders[s]) go(w, true); } } }
  const target = U.state === "alight" || U.state === "open" ? 1 : 0; U.open += (target - U.open) * Math.min(1, dt * 3);
  for (const p of S.built.psd[s]) p.position.x = p.userData.x0 + p.userData.k * 0.78 * U.open;
  slide(T, Math.max(0, U.open * 1.25 - 0.25));   // 스크린도어가 먼저, 열차 문이 바로 따라 열려요
  return U;
}

function makeBus(s, bus) {   // 정류장 s 쪽 찻길의 버스: 유리창과 문 너머로 안(운전석·의자·손잡이·승객)이 보이고, 앞문·뒷문이 진짜로 열려요
  const K = S.K, { THREE, box, mat } = K, H = new THREE.Group(), g = new THREE.Group(), dA = new THREE.Group(), dB = new THREE.Group(); H.add(g, dA, dB);
  const M = { body: mat(bus.color), white: mat(0xf2f3f4), dark: mat(0x14181c), glass: new THREE.MeshLambertMaterial({ color: 0x9fc8dc, transparent: true, opacity: 0.24 }), floor: mat(0x43484d), seat: mat(0x9b2335), yellow: mat(0xf2c21b), inn: mat(0xe6e9eb), lamp: new THREE.MeshBasicMaterial({ color: 0xffffff }) };
  const Bx = (x0, x1, y0, y1, z0, z1, m, gr = g) => box(gr, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m);
  const FL = 0.36, RF = 2.95, W = 1.25, X0 = -5.4, X1 = 5.4;   // 앞은 +x, 오른쪽(보도 쪽)은 +z
  Bx(X0, X1, FL - 0.08, FL, -W, W, M.floor); Bx(X0, X1, RF - 0.12, RF, -W, W, M.white); Bx(X0, X1, 0.2, FL - 0.08, -W, W, M.body); Bx(X0, X1, RF - 0.16, RF - 0.12, -0.3, 0.3, M.lamp);
  Bx(X0, X1, FL, 1.3, -W, -W + 0.06, M.body); Bx(X0, X1, 1.3, 2.3, -W, -W + 0.05, M.dark); Bx(X0, X1, 2.3, RF, -W, -W + 0.06, M.white);
  Bx(X0, X0 + 0.06, FL, RF, -W, W, M.body); Bx(X0 - 0.01, X0, 1.5, 2.3, -W + 0.2, W - 0.2, M.dark);
  Bx(X1 - 0.06, X1, FL, 1.25, -W, W, M.body); Bx(X1 - 0.04, X1 - 0.02, 1.25, 2.45, -W + 0.08, W - 0.08, M.glass); Bx(X1 - 0.06, X1, 2.45, RF, -W, W, M.dark); for (const z of [-W, W - 0.08]) Bx(X1 - 0.06, X1, 1.25, 2.45, z, z + 0.08, M.dark);
  for (const [a, b] of [[X0, -2.2], [-1.0, 3.4], [4.4, X1]]) { Bx(a, b, FL, 1.3, W - 0.06, W, M.body); Bx(a, b, 1.06, 1.18, W, W + 0.012, M.white); Bx(a, b, 2.3, RF, W - 0.06, W, M.white); Bx(a, b, 1.3, 2.3, W - 0.04, W - 0.02, M.glass); for (let x = a; x <= b + 0.01; x += Math.max(0.5, (b - a) / Math.max(1, Math.round((b - a) / 1.5)))) Bx(Math.min(b - 0.07, x), Math.min(b, x + 0.07), 1.3, 2.3, W - 0.06, W, M.dark); }
  for (const [a, b] of [[-2.2, -1.0], [3.4, 4.4]]) { Bx(a, b, 2.36, RF, W - 0.06, W, M.white); const m = (a + b) / 2; for (const [gr, p, q] of [[dA, a, m], [dB, m, b]]) { Bx(p, q, FL, 2.36, W - 0.035, W - 0.015, M.glass, gr); for (const e of [p, q - 0.045]) Bx(e, e + 0.045, FL, 2.36, W - 0.05, W, M.dark, gr); Bx(p, q, FL, FL + 0.5, W - 0.05, W, M.dark, gr); Bx(p, q, 2.3, 2.36, W - 0.05, W, M.dark, gr); } }   // 앞문·뒷문 문짝
  for (const x of [-3.4, 3.2]) for (const z of [-W + 0.02, W - 0.3]) { Bx(x - 0.5, x + 0.5, 0, 1.0, z, z + 0.28, M.dark); Bx(x - 0.22, x + 0.22, 0.28, 0.72, z - 0.01, z + 0.29, M.white); }
  // 안: 운전석과 기사님, 카드 단말기, 손잡이 기둥, 의자와 손님
  Bx(4.25, 4.8, FL, FL + 0.5, -0.95, -0.35, M.dark); Bx(4.2, 4.28, FL + 0.5, FL + 1.25, -0.95, -0.35, M.dark); Bx(4.9, 5.25, FL + 0.6, FL + 0.95, -1.0, -0.2, M.dark);
  Bx(3.15, 3.3, FL, FL + 1.05, 0.45, 0.6, M.yellow); Bx(3.1, 3.35, FL + 1.05, FL + 1.3, 0.4, 0.65, M.dark);
  for (const x of [3.3, 4.5, -0.9, -2.3]) Bx(x - 0.02, x + 0.02, FL, RF - 0.12, 0.72, 0.76, M.yellow); Bx(X0 + 0.4, 3.2, RF - 0.42, RF - 0.38, -0.5, -0.46, M.yellow); Bx(X0 + 0.4, 3.2, RF - 0.42, RF - 0.38, 0.46, 0.5, M.yellow);
  const seat = (x, z) => { Bx(x - 0.22, x + 0.22, FL + 0.4, FL + 0.48, z - 0.22, z + 0.22, M.seat); Bx(x - 0.26, x - 0.2, FL + 0.48, FL + 1.0, z - 0.22, z + 0.22, M.seat); }; let n = 0;
  for (let x = -4.7; x <= 2.7; x += 0.88) { seat(x, -W + 0.34); if ((n++ * 5) % 3 !== 1) try { K.human(g, x, FL + 0.48, -W + 0.34, Math.PI / 2, 23 + n * 9, "sit"); } catch { /* 괜찮아요 */ } }
  for (const x of [-4.7, -3.82, -2.94, -0.2, 0.68, 1.56, 2.44]) { seat(x, W - 0.34); if ((n++ * 7) % 4 === 0) try { K.human(g, x, FL + 0.48, W - 0.34, Math.PI / 2, 57 + n * 5, "sit"); } catch { /* 괜찮아요 */ } }
  try { K.human(g, 4.5, FL + 0.5, -0.65, Math.PI / 2, 7, "sit", { drive: true }); K.human(g, 0.6, FL, 0.1, -0.4, 39, "stand"); } catch { /* 괜찮아요 */ }
  // 번호판(전광판): 앞·옆·뒤
  put(g, plate(K, `${bus.ref}`, 1.5, 0.36, "#0b0b0b", "#ffb000"), X1 + 0.012, 2.7, 0, Math.PI / 2); put(g, plate(K, `${bus.ref}`, 1.0, 0.3, "#0b0b0b", "#ffb000"), 2.5, 2.62, W + 0.012, 0); put(g, plate(K, `${bus.ref}`, 0.9, 0.3, "#0b0b0b", "#ffb000"), X0 - 0.012, 2.55, 0, -Math.PI / 2);
  for (const z of [-0.85, 0.85]) Bx(X1, X1 + 0.02, 0.5, 0.68, z - 0.16, z + 0.16, M.lamp);
  for (const gr of [g, dA, dB]) try { K.bake(gr); fuse(THREE, gr, 2); } catch { /* 그대로 그려요 */ }
  H.userData.doors = [dA, dB]; H.rotation.y = s > 0 ? 0 : Math.PI; H.position.set(-s * 110, 0, s * 5.2); S.scene.add(H); return H;
}
const drop = (o) => { S.scene.remove(o); o.traverse((m) => { m.geometry?.dispose(); m.material?.map?.dispose(); m.material?.dispose(); }); };   // 떠난 버스는 그림·모양까지 치워요(계속 쌓이지 않게)
function runBus(s, dt) {   // 기다림 → 들어옴 → 문 열림 → 떠남 → 다음 버스(번호가 번갈아 와요)
  const cfg = S.cfg, list = cfg.sides[s].buses; if (!list.length) { led(s, "이 방향 버스가 없어요", "길 건너 정류장을 봐요", false); return null; }
  const U = (S.run[s] ||= { state: "wait", t: 0, n: 0 }), bus = list[U.n % list.length], nx = list[(U.n + 1) % list.length]; U.t += S.panel && U.state === "open" ? 0 : dt; U.bus = bus;
  if (U.state === "wait") { const left = (U.n ? 7 : 4) - U.t; led(s, `${bus.ref}번  ${left > 1 ? `약 ${Math.ceil(left + 5)}초 뒤 도착` : "곧 도착"}`, list.length > 1 ? `다음 버스: ${nx.ref}번` : "", false); if (left <= 0) { if (U.T) drop(U.T); U.T = makeBus(s, bus); U.state = "come"; U.t = 0; if (S.zone.s === s) cfg.onSound?.("bus", bus); } }
  else if (U.state === "come") { const k = Math.min(1, U.t / 5), e = 1 - (1 - k) ** 3; U.T.position.x = -s * 110 * (1 - e); led(s, `${bus.ref}번  진입 중`, "한 걸음 물러서요", true); if (k >= 1) { U.state = "open"; U.t = 0; U.sent = false; S.built.busOff[s].forEach((w, j) => { if (j <= U.n % 2) setTimeout(() => S && go(w), 700 + j * 600); }); if (S.zone.s === s) cfg.onSound?.("door"); } }
  else if (U.state === "open") { led(s, `${bus.ref}번  도착`, `${bus.to} 방면 · 앞문으로 타요`, false); if (!U.sent && U.t > 2.4) { U.sent = true; const w = S.built.busOn[s][U.n % 2]; if (w) w.hold = false; } if (U.t > 11) { U.state = "go"; U.t = 0; if (S.zone.s === s) cfg.onSound?.("door"); } }
  else { led(s, `${bus.ref}번  출발`, list.length > 1 ? `다음 버스: ${nx.ref}번` : "다음 차를 기다려요", true); if (U.t > 1) { const k = U.t - 1; U.T.position.x = s * k * k * 2; if (k > 8) { drop(U.T); U.T = null; U.state = "wait"; U.t = 0; go(S.built.busOn[s][U.n % 2], true); U.n++; } } }
  U.open = (U.open || 0) + ((U.state === "open" ? 1 : 0) - (U.open || 0)) * Math.min(1, dt * 3.2); slide(U.T, U.open, 0.46);
  return U;
}
function moveTraffic(dt) {   // 차들: 제 차로를 달리다 끝에서 처음으로. 횡단보도 앞에서는 보행 신호가 초록이거나 내가 건너려 할 때 멈추고, 앞차와 거리를 둬요.
  const B = S.built, P = S.p, stop = Boolean(B.stop);
  for (const c of B.traffic || []) {
    const o = c.g.position, cur = c.ax === "x" ? o.x : o.z; let nxt = cur + c.dir * c.v * dt;
    for (const r of B.xw) {
      const [a0, a1, p0, p1] = c.ax === "x" ? [r[0], r[1], r[2], r[3]] : [r[2], r[3], r[0], r[1]]; if (c.lane < p0 || c.lane > p1) continue;
      const onIt = P.x > r[0] - 2 && P.x < r[1] + 2 && P.z > r[2] - 2 && P.z < r[3] + 2, near = (stop && !S.red) || onIt, before = c.dir > 0 ? cur + 2.3 <= a0 - 0.4 : cur - 2.3 >= a1 + 0.4;   // 신호가 빨강으로 바뀌어도 내가 아직 건너는 중이면 기다려요
      if (near && before) nxt = c.dir > 0 ? Math.min(nxt, Math.max(cur, a0 - 0.6 - 2.3)) : Math.max(nxt, Math.min(cur, a1 + 0.6 + 2.3));   // 멈춤선을 조금 넘었으면 뒤로 물러나지 않고 그 자리에 서요
    }
    for (const d of B.traffic) if (d !== c && d.ax === c.ax && d.dir === c.dir && Math.abs(d.lane - c.lane) < 1) { const dp = d.ax === "x" ? d.g.position.x : d.g.position.z; if (c.dir * (dp - cur) > 0 && c.dir * (dp - nxt) < 6.8) nxt = c.dir > 0 ? Math.min(nxt, Math.max(cur, dp - 6.8)) : Math.max(nxt, Math.min(cur, dp + 6.8)); }
    if (nxt > c.hi) nxt = c.lo; else if (nxt < c.lo) nxt = c.hi;
    if (c.ax === "x") o.x = nxt; else o.z = nxt;
  }
}
function stopFrame(dt, busy) {   // 버스 정류장에서 할 일. 정류장을 떠났으면 true
  const cfg = S.cfg, P = S.p, T = S.built.stop, q = S.zone, near = (x, z, r) => Math.hypot(P.x - x, P.z - z) < r; let act = null, fn = null;
  T.t += S.panel ? 0 : dt; const cyc = T.t % 18, green = cyc > 10; S.red = !green; for (const s of [-1, 1]) { T.sig[s].r.visible = !green; T.sig[s].g.visible = green && (cyc < 15.5 || Math.floor(T.t * 3) % 2 === 0); }
  if (q.id === "cross" && !S.asked.cross) { S.asked.cross = true; quiz("crosswalk"); }
  S.gateBump = Math.max(0, (S.gateBump || 0) - dt);
  if (cfg.mode !== "out") for (const s of [-1, 1]) {
    const U = runBus(s, dt); if (!U || U.state !== "open" || q.id !== "walk" || q.s !== s || !near(s * 3.9, s * 7.6, 3)) continue; const b = U.bus;
    act = `🚌 ${b.ref}번 버스 타기 (앞문)`; fn = () => { const go = () => walkInto({ x: s * 3.9, z: s * 6.55 }, s > 0 ? 0 : Math.PI, () => cfg.onBoard(b)); if (!S.asked.busLine) { S.asked.busLine = true; quiz("busLine").then(() => { if (S && U.state === "open") go(); }); } else go(); };
  }
  else if (S.leaving) { const U = S.leaving; U.t += dt; U.open += ((U.t < 1.6 ? 1 : 0) - U.open) * Math.min(1, dt * 3.2); slide(U.T, U.open, 0.46); if (U.t > 3) { const k = U.t - 3; U.T.position.x = U.s * k * k * 2; } led(U.s, `${cfg.bus?.ref || ""}번  출발`, "버스가 떠난 뒤에 움직여요", true); }
  if (!act && q.id === "walk" && near(-2.1, q.s * 9.2, 1.9)) { act = "🚌 서는 버스 보기"; fn = () => openPanel(cfg.sides[q.s].html); }
  if (cfg.mode === "out" && !S.fired && (Math.abs(P.x) > 15.5 || (q.id === "walk" && q.s !== S.startSide))) { S.fired = true; leaveWith(() => cfg.onExit()); return true; }
  setAct(busy ? null : act, fn);
  const G = S.built.guide; G.visible = false;
  if (S.gateBump > 0) hint("🚦 빨간불이에요! 기다려요", "초록불이 켜지면 좌우를 살피고 건너요");
  else if (q.id === "cross") hint(S.red ? "곧 빨간불이에요 — 어서 건너요" : "초록불 — 좌우를 살피며 건너요", "횡단보도 안으로, 뛰지 않고 빠르게");
  else if (cfg.mode === "out") { hint(`${cfg.name}에 내렸어요`, "버스가 떠난 뒤에 움직여요 · 정류장을 벗어나면 끝나요"); S.gT = (S.gT || 0) + dt; G.visible = !busy; G.position.set(-16, 1.75 + Math.abs(Math.sin(S.gT * 3.2)) * 0.28, S.startSide * 9.6); G.rotation.y = S.gT * 1.5; S.built.ring.position.y = -G.position.y + 0.03; }
  else { const side = cfg.sides[q.s], U = S.run[q.s], ok = q.s === cfg.rightSide;
    S.sideT = S.sideS === q.s ? (S.sideT || 0) + dt : 0; S.sideS = q.s;   // 한쪽 정류장에 머문 시간(잘못 섰으면 10초 뒤에 알려 줘요)
    const eta = U?.state === "wait" && U.bus?.ref === cfg.wantRef ? `${cfg.wantRef}번 약 ${Math.max(1, Math.ceil((U.n ? 7 : 4) - U.t + 5))}초 뒤 도착` : `${cfg.wantRef}번을 기다려요`;
    hint(`${side.label} 정류장`, U?.state === "open" ? `${U.bus.ref}번이 왔어요 — 내가 탈 번호인지 확인하고 앞문으로 가요` : ok && S.sideT > 8 ? `✅ ${cfg.goalName} 가는 쪽이 맞아요 · ${eta}` : !ok && S.sideT > 10 ? "↔ 길 건너 정류장이 맞아요 · 횡단보도로 건너가요" : `${cfg.goalName}에 가려면 ${cfg.wantRef}번 · 어느 쪽 정류장인지 '다음 정류장'을 보고 골라요`); }
  return false;
}
// 문으로 걸어 들어가는 움직임: 문 앞까지 스르르 걸어가며 화면이 어두워지고, 다 가면 then 을 불러요(차 안으로 이어져요)
function walkInto(to, yawTo, then) {
  if (!S || S.anim) return; let d = yawTo - S.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
  S.anim = { t: 0, dur: 1.15, x0: S.p.x, z0: S.p.z, x1: to.x, z1: to.z, yaw0: S.yaw, dyaw: d, pitch0: S.pitch, then }; S.keys = {}; S.joy.x = S.joy.y = 0;
}
function frame(now) {
  if (!S) return; S.raf = requestAnimationFrame(frame);
  const dt = Math.max(0, Math.min(0.05, (now - S.last) / 1000 || 0.016)); S.last = now; const P = S.p, cfg = S.cfg, YS = S.built.YS;
  if (S.built.plates && !cfg.surface) { const mv = /stair|lift|esc/.test(S.zone?.id || ""), lo = mv ? -6 : -0.9, hi = mv ? 9.6 : 5.6; for (const q of S.built.plates) { const d = q.y - P.y; q.o.visible = d > lo && d < hi; } }   // 지하역: 내가 있는 층의 글자판만 그려요(계단에서는 위아래 층까지)
  // 걷기: 조이스틱·방향키. 벽에 닿으면 미끄러지듯 한 축씩 움직여요. 에스컬레이터 위에서는 저절로 올라가요.
  let mx = S.joy.x + (S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0), mz = S.joy.y + (S.keys.w ? 1 : 0) - (S.keys.s ? 1 : 0); const ml = Math.hypot(mx, mz);
  if (S.keys.q) S.yaw += dt * 1.8; if (S.keys.e) S.yaw -= dt * 1.8;
  if (S.anim) {
    const A = S.anim; A.t += dt / A.dur; const k = Math.min(1, A.t), e = k * k * (3 - 2 * k);
    P.x = A.x0 + (A.x1 - A.x0) * e; P.z = A.z0 + (A.z1 - A.z0) * e; S.yaw = A.yaw0 + A.dyaw * Math.min(1, e * 1.6); S.pitch = A.pitch0 * (1 - e); S.bob += dt * 9;
    S.el.querySelector(".station-fade").style.opacity = Math.max(0, (k - 0.55) / 0.42);
    if (k >= 1) { const f = A.then; leaveWith(f); return; }
  }
  const busy = S.panel || S.fade > 0 || Boolean(S.anim);
  let dx = 0, dz = 0;
  if (ml > 0.05 && !busy) {
    if (ml > 1) { mx /= ml; mz /= ml; }
    // 조이스틱: 민 쪽으로 몸이 돌아가며 걸어요(시점이 손가락을 따라가요). 키보드 A·D 는 예전처럼 옆걸음.
    const jx = S.joy.x, kx = ((S.keys.d ? 1 : 0) - (S.keys.a ? 1 : 0)) / Math.max(1, ml); if (Math.abs(jx) > 0.05) S.yaw -= Math.sign(jx) * Math.abs(jx) ** 1.4 * TURN * dt;
    const fx = -Math.sin(S.yaw), fz = -Math.cos(S.yaw), rx = Math.cos(S.yaw), rz = -Math.sin(S.yaw), fw = mz < 0 ? mz * 0.6 : mz;   // 뒤로는 천천히
    dx = (fx * fw + rx * kx) * SPEED * dt; dz = (fz * fw + rz * kx) * SPEED * dt;
  }
  if (S.zone.esc && !busy) { const up = (YS > Y1 ? 1 : -1) * (S.cfg.mode === "out" ? 1 : -1); dx = up * 1.1 * dt + dx * 0.25; dz *= 0.25; if (!S.asked.escalator) { S.asked.escalator = true; quiz("escalator"); } }   // 들어갈 때는 내려가는, 나올 때는 올라가는 에스컬레이터
  if (dx || dz) for (const [ax, az] of [[dx, dz], [dx, 0], [0, dz]]) {
    if (!ax && !az) continue; const t = stand(P.x + ax, P.z + az, P.y); if (!t) continue;
    if (t.zone.gate && !S.tapped) { S.gateBump = 1.2; continue; }
    if (t.zone.cross && S.zone.id !== "cross" && S.red) { S.gateBump = 1.2; if (!S.asked.redSlip) { S.asked.redSlip = true; S.cfg.onSlip?.("red"); } continue; }
    P.x += ax; P.z += az; P.y = t.y; S.zone = t.zone; S.bob += Math.hypot(ax, az) * 2.4; break;
  }
  moveTraffic(dt);
  if (S.built.stop) { if (stopFrame(dt, busy)) return; } else {
  const q = S.zone, id = q.id, near = (x, z, r) => Math.hypot(P.x - x, P.z - z) < r; let act = null, fn = null;
  S.gateBump = Math.max(0, (S.gateBump || 0) - dt);
  // 안내판·충전기 가까이
  if (id === "unpaid" && near(5, -4.4, 2.6)) { act = "🗺 노선도 보기"; fn = () => openPanel(cfg.mapHtml); }
  else if (id === "unpaid" && near(5, 4.4, 2.6)) { act = "🚪 나가는 곳 안내 보기"; fn = () => openPanel(cfg.exitHtml); }
  else if (id === "unpaid" && near(-0.2, -6.3, 2.2)) { act = "💳 교통카드 충전하기"; fn = openCharge; }
  else if (id === "paid" && P.x < -14.1 && near(-14, 0, 3.2)) { act = "🚪 나가는 곳 안내 보기"; fn = () => openPanel(cfg.exitHtml); }
  else if (id === "paid" && near(-14, 0, 3.2)) { act = "🗺 노선도 보기"; fn = () => openPanel(cfg.mapHtml); }
  // 엘리베이터
  for (const L of S.built.lifts) for (const [from, to] of [[L.a, L.b], [L.b, L.a]]) if (Math.abs(P.y - from.y) < 0.6 && near(from.x, from.z, 1.5)) { act = `🛗 엘리베이터 타기 (${L.name})`; fn = () => ride(to); }
  // 개찰구
  const atGate = (id === "unpaid" && P.x < 0.6 && Math.abs(P.z) < 3.4) || (id === "paid" && P.x > -4.6 && Math.abs(P.z) < 3.4);
  if (!S.tapped && atGate && ((cfg.mode !== "out" && id === "unpaid") || (cfg.mode === "out" && id === "paid"))) { act = "💳 카드 찍기"; fn = tap; }
  // 승강장: 열차와 전광판
  if (cfg.mode !== "out") for (const s of [-1, 1]) {
    const here = id === "plat" && q.s === s, U = runTrain(s, dt, here); if (!U || !here) continue; const d = cfg.dirs[s];
    if (U.state === "come" && Math.abs(P.z) < 5.9 && !S.asked.yellow) { S.asked.yellow = true; cfg.onSlip?.("yellow"); S.warn = 3; }
    if (U.state === "alight" && Math.abs(P.z) < 6.9) S.waitOff = 0.5;   // 내리는 사람이 먼저 — 다 내릴 때까지 '타기'를 보여 주지 않아요
    if (U.state === "open" && Math.abs(P.z) < 6.9) { const ex = U.express ? d.express : null; act = `🚇 ${ex ? `급행 ${ex.label}행` : (d.express ? "일반 " : "") + (d.toward || `${d.label}행`)} 열차 타기`; fn = () => board(d, ex, U); }
  }
  else if (S.leaving) { const U = S.leaving; U.t += dt; if (U.t > 1.6) { const k = U.t - 1.6; U.T.position.x = -10 - U.s * k * k * 2.2; } U.open += ((U.t < 1.1 ? 1 : 0) - U.open) * Math.min(1, dt * 3); for (const p of S.built.psd[U.s]) p.position.x = p.userData.x0 + p.userData.k * 0.78 * U.open; slide(U.T, U.open); }
  if (id === "corridor" && cfg.mode === "out" && P.x < -33.5 && !S.fired) { S.fired = true; leaveWith(() => cfg.onTransfer()); return; }
  if (id === "street" && cfg.mode === "out" && !S.fired && (q.x1 > 20 ? P.x > 19 : Math.abs(P.z) > 20)) { S.fired = true; const t = S.tapped, n = q.exit; leaveWith(() => cfg.onExit(t, n)); return; }
  setAct(busy ? null : act, fn);
  // 길 알려 주기
  S.warn = Math.max(0, (S.warn || 0) - dt);
  if (S.gateBump > 0) hint(S.lowBal ? "삐빅! 잔액이 부족해요" : "삐빅! 카드를 먼저 찍어요", S.lowBal ? "북쪽 울타리 앞 충전기에서 카드를 충전해요" : "개찰구 앞에서 '카드 찍기'를 눌러요");
  else if (S.warn > 0) hint("⚠️ 노란 선 뒤로 물러나요!", "열차가 들어올 때는 노란 선 안쪽에 서 있어요");
  else if (S.waitOff > 0) { S.waitOff -= dt; hint("내리는 사람이 먼저예요", "문 양옆에 비켜서서, 다 내린 뒤에 타요"); }
  else if (cfg.mode === "out") {
    const tip = cfg.goalExit ? `${cfg.goalPlace}에 가려면 몇 번 출구일까요? 안내판을 봐요` : "나가고 싶은 출구로 올라가요";
    if (id === "plat" || id === "stairB") hint(`${cfg.name}역에 내렸어요`, "노란 '나가는 곳' 표지가 있는 계단이나 엘리베이터로 올라가요");
    else if (id === "paid" || id === "gate") hint(S.tapped ? "삑! 하차 태그 완료" : "개찰구에서 카드를 찍고 나가요", S.tapped ? (cfg.fareText || tip) : cfg.xfer.length ? `갈아타려면 카드를 찍지 말고 '갈아타는 곳' 통로로 가요` : "노란 '나가는 곳' 안내판을 따라가요");
    else if (id === "corridor") hint("갈아타는 곳", `${cfg.xfer.map((l) => l.name).join(" · ")} 타는 곳으로 가는 길이에요`);
    else if (id === "unpaid") hint(cfg.goalExit ? `${cfg.goalPlace} 가는 출구를 찾아요` : "나가는 곳", S.tapped && cfg.fareText ? `${cfg.fareText} · 안내판에서 출구 번호를 봐요` : cfg.goalExit ? "안내판에서 출구 번호를 봐요" : tip);   // 큰 줄은 할 일, 요금은 작은 줄로
    else if (id === "stairA") hint(`나가는 곳 ${q.exit}`, q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : "계단을 다 올라가면 밖이에요");
    else hint(`${q.exit}번 출구`, "조금 더 걸어 나가요");
  } else {
    const goal = cfg.goalName ? `목적지: ${cfg.goalName}역` : "";
    if (id === "street") hint(`${cfg.name}역 ${cfg.lineName}`, `출구 계단으로 들어가요 · ${goal}`);
    else if (id === "stairA") hint("대합실로 가요", q.esc ? "에스컬레이터: 손잡이를 잡고 서서 가요" : goal);
    else if (id === "unpaid") hint(S.tapped ? "삑! 승차 태그 완료" : "개찰구에서 카드를 찍어요", S.tapped ? "개찰구를 지나가요" : `잔액 ${won(cfg.balance())} · 벽의 노선도에서 ${cfg.goalName || "목적지"}역이 어느 쪽인지 볼 수 있어요`);
    else if (id === "corridor") hint("갈아타는 통로", "앞으로 걸어가면 타는 곳이 나와요");
    else if (id === "paid" || id === "gate") hint("어느 방면 승강장일까요?", `${goal} · 안내판의 '○○ 방면'과 다음 역을 보고 계단을 골라요`);
    else if (id === "stairB") hint(`${dirName(cfg.dirs[q.s])} 방면 승강장`, `다음 역 ${cfg.dirs[q.s].next}`);
    else if (id === "plat") { const d = cfg.dirs[q.s], U = S.run[q.s]; hint(d ? `${dirName(d)} 방면 승강장` : "열차가 서지 않는 승강장", !d ? "반대쪽 승강장으로 가요" : !U ? "" : U.state === "open" || U.state === "alight" ? `${U.express ? "급행이에요 — 서는 역을 전광판에서 확인해요 · " : ""}노란 선 가까이 가서 '타기'를 눌러요` : U.state === "go" ? "문이 닫혔어요 · 다음 열차를 기다려요" : `전광판을 봐요 · 다음 역 ${d.next}`); }
  }
  }
  for (const f of S.built.flaps) f.visible = !S.tapped;
  for (const w of S.built.walkers) {   // 걷는 사람들
    if (!w.on) { w.m.o.visible = w.sh.visible = false; continue; }
    if (w.hold) { const a = w.pts[0], vis = Math.abs(a[1] - P.y) < 4.2 && Math.hypot(a[0] - P.x, a[2] - P.z) < 40; w.m.o.visible = w.sh.visible = vis; w.m.o.position.set(a[0], a[1], a[2]); w.m.o.rotation.y = w.face ?? 0; w.m.legs[0].rotation.x = w.m.legs[1].rotation.x = 0; w.sh.position.set(a[0], a[1] + 0.024, a[2]); continue; }
    const a = w.pts[w.i], b = w.pts[w.i + w.dir]; if (!b) { if (w.once) { w.on = false; continue; } w.dir = -w.dir; continue; }
    const len = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, cx = a[0] + (b[0] - a[0]) * w.u - P.x, cz = a[2] + (b[2] - a[2]) * w.u - P.z, dd = Math.hypot(cx, cz);
    const yield_ = dd < 1.3 && Math.abs(a[1] - P.y) < 1.5 && cx * (b[0] - a[0]) + cz * (b[2] - a[2]) < 0;   // 내 쪽으로 걸어오다 부딪힐 것 같으면 멈춰서 비켜 주길 기다려요
    if (!yield_) w.u += (w.sp * dt) / len; if (w.u >= 1) { w.u = 0; w.i += w.dir; continue; }
    const x = a[0] + (b[0] - a[0]) * w.u, z = a[2] + (b[2] - a[2]) * w.u, st2 = (w.ph += yield_ ? 0 : dt * w.sp * 5.2);
    const dP = Math.hypot(x - P.x, z - P.z); w.m.o.visible = w.sh.visible = Math.abs(a[1] - P.y) < 4.2 && dP < 40 && dP > 0.45;   // 같은 층, 가까운 사람만 그려요(내 몸과 겹치면 숨겨요)
    w.m.o.position.set(x, a[1] + Math.abs(Math.sin(st2)) * 0.03, z); w.m.o.rotation.y = Math.atan2(b[0] - a[0], b[2] - a[2]); w.m.legs[0].rotation.x = Math.sin(st2) * 0.55; w.m.legs[1].rotation.x = -Math.sin(st2) * 0.55; w.sh.position.set(x, a[1] + 0.024, z);
  }
  if (S.built.escTex) S.built.escTex.offset.x -= dt * 2.4 * (S.cfg.mode === "out" ? 1 : -1);   // 발판 무늬도 타는 방향과 같이 흘러요
  if (!S.built.stop) { // 길 안내 표시
    const q = S.zone, id = q.id, G = S.built.guide, s2 = q.s, ex = S.built.exits[(q.exit || 1) - 1], es = ex === "S" ? 1 : -1; let t = null;
    if (cfg.mode === "out") {
      if (id === "plat") t = [-17.4, Y2, s2 * 7.3]; else if (id === "stairB") t = [-7.5, Y1, s2 * 7.3]; else if (id === "paid" && !S.tapped && !cfg.xfer.length) t = [-3.1, Y1, 0.75]; else if (id === "stairA") t = ex === "E" ? [13.6, YS, -1] : [3, YS, es * 16.4]; else if (id === "street") t = ex === "E" ? [20.5, YS, 0] : [3, YS, es * 21.5];
    } else if (id === "street") t = ex === "E" ? [13.4, YS, -1] : [3, YS, es * 16.5];
    else if (id === "stairA") t = ex === "E" ? [6.4, Y1, -1] : [3, Y1, es * 8.3];
    else if (id === "unpaid") t = S.lowBal ? [-0.2, Y1, -6.3] : [-1.3, Y1, 0.75];
    else if (id === "corridor") t = [-22.4, Y1, 0];
    else if (id === "stairB") t = [-17.4, Y2, s2 * 7.3];
    else if (id === "plat" && cfg.dirs[s2]) t = [Math.max(-30, Math.min(10, Math.round((P.x + 30) / 5) * 5 - 30)), Y2, s2 * 6.25];
    // 바로 곁(2.4 m 안)에서는 머리 위 화살표가 눈앞을 덮으니 숨기고, 바닥 고리로만 알려 줘요
    if (t) { const d = Math.hypot(P.x - t[0], P.z - t[2]), far = S.built.cone.visible ? d > 2.4 : d > 3.2; S.built.cone.visible = S.built.stem.visible = far; }   // 숨김 2.4 m · 다시 보임 3.2 m(경계에서 깜빡이지 않게)
    G.visible = Boolean(t) && !busy; if (t) { S.gT = (S.gT || 0) + dt; G.position.set(t[0], t[1] + 1.75 + Math.abs(Math.sin(S.gT * 3.2)) * 0.28, t[2]); G.rotation.y = S.gT * 1.5; S.built.ring.position.y = -(1.75 + Math.abs(Math.sin(S.gT * 3.2)) * 0.28) + 0.03; }
  }
  // 엘리베이터 타는 동안: 화면이 잠깐 어두워졌다 밝아져요
  if (S.fade > 0) { S.fade -= dt; const k = S.fade; if (S.liftTo && k < 0.7) { P.x = S.liftTo.x; P.y = S.liftTo.y; P.z = S.liftTo.z; S.zone = stand(P.x, P.z, P.y)?.zone || S.zone; S.liftTo = null; cfg.onSound?.("ding"); } S.el.querySelector(".station-fade").style.opacity = k > 0.7 ? Math.min(1, (1.4 - k) / 0.5) : Math.max(0, k / 0.5); }
  // 눈
  const cam = S.camera; cam.position.set(P.x, P.y + EYE + Math.sin(S.bob) * 0.025, P.z); cam.rotation.set(S.pitch, S.yaw, 0);
  const cv = S.canvas, w = cv.clientWidth || 1, h = cv.clientHeight || 1, pr = S.renderer.getPixelRatio();
  if (cv.width !== Math.round(w * pr) || cv.height !== Math.round(h * pr)) { S.renderer.setSize(w, h, false); cam.aspect = w / h; cam.fov = Math.max(66, Math.min(82, (2 * Math.atan(0.7 / cam.aspect) * 180) / Math.PI)); cam.updateProjectionMatrix(); }   // 세로로 긴 폰 화면: 옆 시야가 좁아지지 않게 세로 시야각을 넓혀요
  if (S.built.U) {   // 들어오는 열차의 전조등 · 땅속에서는 먼 곳이 어둡게
    const H = S.built.U.uHead.value; for (const s of [-1, 1]) { const R = S.run[s], on = R?.state === "come" ? Math.min(1, R.t) : R && (R.state === "alight" || R.state === "open") ? 0.25 : 0, x = (R?.T?.position.x ?? 0) - s * 47.5; if (s < 0) { H.x = x; H.y = on * 3.2; } else { H.z = x; H.w = on * 3.2; } }
    const deep = !cfg.surface && P.y < -2.2 ? 1 : 0; S.deep = S.deep == null ? deep : S.deep + (deep - S.deep) * Math.min(1, dt * 3); const k = S.deep, F = S.scene.fog; F.color.setRGB(0.737 * (1 - k) + 0.010 * k, 0.841 * (1 - k) + 0.012 * k, 0.913 * (1 - k) + 0.016 * k); F.near = 70 - 30 * k; F.far = 235 - 95 * k;
  }
  S.renderer.render(S.scene, cam);
}
function tap() {
  if (!S || S.tapped) return; const cfg = S.cfg;
  if (cfg.mode !== "out" && cfg.balance() < cfg.needFare) { S.lowBal = true; S.gateBump = 2.5; cfg.onSound?.("deny"); return; }
  S.lowBal = false; S.tapped = true; cfg.onTap?.(); paintCard();
}
function openPanel(html) { const p = S.el.querySelector(".station-panel"); p.querySelector(".station-panel-body").innerHTML = html || "<p>안내가 없어요</p>"; p.hidden = false; S.panel = true; S.keys = {}; S.joy.x = S.joy.y = 0; }
function closePanel() { if (!S) return; S.el.querySelector(".station-panel").hidden = true; S.panel = false; }
function openCharge() { openPanel(`<h3>💳 교통카드 충전</h3><p class="st-note">지금 잔액 <b>${won(S.cfg.balance())}</b> · 이번에 탈 때 기본 요금은 <b>${won(S.cfg.needFare)}</b>이에요. 얼마를 충전할까요?</p><p class="st-charge">${[1000, 3000, 5000, 10000].map((v) => `<button type="button" data-charge="${v}">+ ${won(v)}</button>`).join("")}</p><p class="st-note">진짜 역에서는 기계에 카드를 올려놓고 돈을 넣어요. 카드를 먼저 올리고, 충전이 끝날 때까지 떼지 않아요.</p>`); }
function ride(to) { if (!S || S.fade > 0) return; const go = () => { S.fade = 1.4; S.liftTo = to; }; if (!S.asked.elevator) { S.asked.elevator = true; quiz("elevator").then(go); } else go(); }
function quiz(key) { if (!S?.cfg.onQuiz) return Promise.resolve(); S.panel = true; S.keys = {}; S.joy.x = S.joy.y = 0; return S.cfg.onQuiz(key).then(() => { if (S) S.panel = false; }); }
function board(d, ex, U) { const go = () => { const s = S.zone.s || (S.p.z < 0 ? -1 : 1), x = Math.max(-30, Math.min(10, Math.round((S.p.x + 30) / 5) * 5 - 30)); S.cfg.onSound?.("step"); walkInto({ x, z: s * 4.35 }, s < 0 ? Math.PI : 0, () => S_board(d, ex)); }; if (!S.asked.alight) { S.asked.alight = true; quiz("alight").then(() => { if (S && U.state === "open") go(); }); } else go(); }
let S_board = () => {};
function leaveWith(fn) { const f = fn; leave(); f(); }
function leave() {
  if (!S) return; cancelAnimationFrame(S.raf); removeEventListener("keydown", S.onKey); removeEventListener("keyup", S.onKey); removeEventListener("blur", S.onBlur);
  S.scene.traverse((o) => { o.geometry?.dispose(); if (o.material) { o.material.map?.dispose(); o.material.dispose(); } }); S.renderer.dispose(); try { S.renderer.forceContextLoss(); } catch { /* 괜찮아요 */ } S.el.remove(); S = null;
}

// cfg: { mode: "in" | "out" | "xfer", surface, name, lineName, color, style, cars, goalName, dirs: { [-1]: {label, next, d, express?: {label, stops}}, [1]: … }, xfer: [{name, color}],
//        platform(+1/-1, 내릴 때 선 승강장), exits: [{ places: [이름…] }], goalExit, goalPlace, mapHtml, exitHtml, fareText, needFare, balance(), onCharge(원),
//        onTap, onBoard(d, express), onExit(tapped, 출구 번호), onTransfer(), onQuit(), onSkip(), onSound(kind, info), onQuiz(key) → Promise, onSlip(key) }
function enter(host, cfg) {
  leave(); const K = window.IncheonCabin?.kit; if (!K) throw new Error("no kit");
  const { THREE } = K, el = hud(host), canvas = el.querySelector("canvas");
  try { enterIn(K, THREE, el, canvas, cfg); } catch (e) { if (S?.el === el) leave(); else { el.__renderer?.dispose(); el.__renderer?.forceContextLoss?.(); el.remove(); } throw e; }   // 그리기를 못 하면 화면을 덮은 채 남지 않게 치우고, 부른 쪽이 바로 타기로 넘어가요
}
function enterIn(K, THREE, el, canvas, cfg) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); el.__renderer = renderer; renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, matchMedia("(pointer: coarse)").matches ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0xe6f1f8); scene.fog = new THREE.Fog(0xdfecf5, 70, 235); scene.add(new THREE.HemisphereLight(0xffffff, 0x8c8479, 1.7)); const sun = new THREE.DirectionalLight(0xfff4de, 1.4); sun.position.set(0.55, 1, 0.35); scene.add(sun);
  // 땅빛을 조금 짙게 하고 해는 살짝 낮춰요: 바닥과 벽이 하얗게 뜨지 않고 면이 갈려 보이게
  const camera = new THREE.PerspectiveCamera(72, 1, 0.08, 320); camera.rotation.order = "YXZ";
  const built = build(K, cfg); scene.add(built.root);
  S = { K, cfg, el, canvas, renderer, scene, camera, built, zones: null, run: {}, asked: {}, joy: { x: 0, y: 0 }, keys: {}, yaw: Math.PI / 2, pitch: -0.05, bob: 0, fade: 0, last: performance.now(), tapped: cfg.mode === "xfer", panel: false };
  S.zones = built.zones || zonesOf(cfg, built); S_board = (d, ex) => cfg.onBoard(d.d, Boolean(ex));
  // 처음 서는 곳
  if (cfg.kind === "stop") { const out = cfg.mode === "out", sd = out ? cfg.side || 1 : 1; S.startSide = sd; S.p = { x: out ? -sd * 1.6 : 10, y: 0, z: sd * (out ? 7.75 : 10.6) }; S.yaw = out ? (sd > 0 ? Math.PI : 0) + 0.5 : Math.PI / 2 - 0.25; if (out && cfg.bus) { const T = makeBus(sd, cfg.bus); T.position.x = 0; S.leaving = { T, s: sd, t: 0, open: 1 }; setTimeout(() => S && go(built.busOff[sd][0]), 500); } }
  else if (cfg.mode === "in") { if (cfg.surface) { S.p = { x: 3, y: built.YS, z: cfg.look ? -27.8 : -25 }; S.yaw = Math.PI; } else S.p = { x: cfg.look ? 30.6 : 26, y: 0, z: -1 }; }   // 꾸민 역은 문이 한눈에 들어오게 조금 뒤에서 시작해요
  else if (cfg.mode === "xfer") { S.p = { x: -33, y: Y1, z: 0 }; S.yaw = -Math.PI / 2; }
  else { const s = cfg.platform || -1; S.p = { x: -25, y: Y2, z: s * 5.8 }; S.yaw = -Math.PI / 2 - s * 0.22; const T = makeTrain(s); T.visible = true; T.position.x = -10; S.leaving = { T, s, t: 0, open: 1 }; built.alight[s].forEach((w, j) => setTimeout(() => S && go(w), 300 + j * 450)); }   // 계단 아래 앞에서, 계단을 보고 서요
  S.zone = stand(S.p.x, S.p.z, S.p.y)?.zone || S.zones[0];
  el.style.setProperty("--c", cfg.color); el.querySelector(".station-badge").textContent = cfg.kind === "stop" ? "🚏" : `${cfg.name}역`; paintCard();
  // 조작: 왼쪽 아래 조이스틱(민 쪽으로 돌며 걸어요) · 화면 끌기(손가락 가는 쪽을 봐요) · 방향키/WASD
  const joy = el.querySelector(".station-joy"), knob = joy.firstChild; let jp = null, look = null;
  const move = (e) => { const r = joy.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } S.joy.x = x; S.joy.y = -y; knob.style.transform = `translate(${x * R * 0.55}px, ${y * R * 0.55}px)`; };
  joy.addEventListener("pointerdown", (e) => { jp = e.pointerId; joy.setPointerCapture(jp); e.stopPropagation(); move(e); });
  joy.addEventListener("pointermove", (e) => { if (e.pointerId === jp && S) move(e); });
  for (const ev of ["pointerup", "pointercancel"]) joy.addEventListener(ev, (e) => { if (e.pointerId !== jp || !S) return; jp = null; S.joy.x = S.joy.y = 0; knob.style.transform = ""; });
  el.addEventListener("pointerdown", (e) => { if (look || e.target.closest("button, .station-joy, .station-panel, .manner")) return; look = { id: e.pointerId, x: e.clientX, y: e.clientY }; el.setPointerCapture?.(e.pointerId); });
  // 끈 만큼만 더해요(덮어쓰지 않아요) — 다른 손가락으로 조이스틱을 돌리는 중이어도 둘이 함께 돌아가요
  el.addEventListener("pointermove", (e) => { if (!look || e.pointerId !== look.id || !S) return; const dx = e.clientX - look.x, dy = e.clientY - look.y; look.x = e.clientX; look.y = e.clientY; S.yaw -= dx * 0.006; S.pitch = Math.max(-0.7, Math.min(0.6, S.pitch - dy * 0.004)); });
  for (const ev of ["pointerup", "pointercancel"]) el.addEventListener(ev, (e) => { if (look && e.pointerId === look.id) look = null; });
  const KEY = { ArrowUp: "w", ArrowDown: "s", ArrowLeft: "q", ArrowRight: "e", w: "w", s: "s", a: "a", d: "d", W: "w", S: "s", A: "a", D: "d", q: "q", e: "e" };
  S.onKey = (e) => { if (S && e.type === "keydown" && e.key === "Escape" && !S.el.querySelector(".station-panel").hidden) { closePanel(); return; }   // Esc: 열린 안내판 닫기
    if (!S || S.panel) return; const k = KEY[e.key]; if (k) { S.keys[k] = e.type === "keydown"; e.preventDefault(); } else if (e.type === "keydown" && (e.key === " " || e.key === "Enter") && S.act) { e.preventDefault(); S.act(); } };
  addEventListener("keydown", S.onKey); addEventListener("keyup", S.onKey);
  S.onBlur = () => { if (S) { S.keys = {}; S.joy.x = S.joy.y = 0; knob.style.transform = ""; } }; addEventListener("blur", S.onBlur);   // 다른 창으로 갔다 오면 누른 키가 남아 계속 걷지 않게
  el.addEventListener("click", (e) => {
    const b = e.target.closest("[data-st], [data-charge]"); if (!b || !S) return; const k = b.dataset.st;
    if (b.dataset.charge) { cfg.onCharge?.(Number(b.dataset.charge)); S.lowBal = false; paintCard(); openCharge(); }
    else if (k === "act") S.act?.(); else if (k === "shut") closePanel();
    else if (k === "quit") leaveWith(() => cfg.onQuit?.()); else if (k === "skip") leaveWith(() => cfg.onSkip?.());
  });
  if (cfg.mode === "out") { S.fade = 0.6; el.querySelector(".station-fade").style.opacity = 1; }   // 차에서 내리면 화면이 밝아지며 시작해요
  S.raf = requestAnimationFrame(frame);
}
window.IncheonStation = { enter, leave, active: () => Boolean(S), state: () => S, host: () => S?.el };
