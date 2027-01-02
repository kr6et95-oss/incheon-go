// INCHEON GO! — 타 보기의 차 안(버스·전철 실내)과 창밖의 터널·역·찻길
// 3D 지도 위에 투명한 그림판을 한 장 더 얹고, 그 위에 실내를 그려요. 창문은 뚫려 있어서 그 너머로 지도(바깥 풍경)가 보여요.
// 차와 사람과 거리 모형은 transit-vehicles.js · transit-people.js · transit-street.js 가 만들고, 전철역은 transit-station.js 가 지은 진짜 그 역을 창밖에 세워요.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
const VQ = new URL(import.meta.url).search, [P, V, St, Sc, Rd] = await Promise.all([import(`./transit-people.js${VQ}`), import(`./transit-vehicles.js${VQ}`), import(`./transit-street.js${VQ}`), import(`./transit-scenery.js${VQ}`).catch((e) => { console.warn("창밖 풍경", e); return null; }), import(`./transit-riders.js${VQ}`)]);
let city = null, geo = null, cityN = 0;   // city: 지도 자료로 세운 길가·동네(transit-city.js), geo: 지금 자리 { P [lng, lat], s 노선 거리, h 방향(라디안) }

let renderer = null, scene = null, camera = null, cabin = null, canvas = null, swayT = 0, ride = null;   // ride: 지금 탄 차 { kind, id, model, off, seats }
const eye = { x: 0, y: 0, z: 0 }, COARSE = matchMedia("(pointer: coarse)").matches;
const mat = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide, ...o });
// ── 실내 조명: 천장의 긴 등이 바닥·기둥·의자를 비추고, 매끈한 곳에는 등이 비쳐요. 낮에 땅 위를 달리면 창으로 든 햇빛이 바닥과 의자에 창 모양으로 떨어져요 ──
// 진짜 조명을 여러 개 두는 대신 재질마다 계산 몇 줄만 더해서 휴대폰에서도 가벼워요. 역에 들어서면 터널과 선로는 역이 있는 만큼 잘라 내요(uClip).
const LUX = { uCab: { value: new THREE.Vector4(0, 1.45, -1.3, 0.94) }, uCabZ: { value: new THREE.Vector2(-2.6, 200) }, uTube: { value: new THREE.Vector2(0.665, 0.066) }, uCave: { value: 0 }, uRun: { value: 0 }, uSun: { value: new THREE.Vector4(0.5, 0.6, -0.4, 1) }, uWin: { value: new THREE.Vector4(-0.44, 0.36, 5, 0) }, uClip: { value: new THREE.Vector2(1e4, -1e4) }, uScn: { value: new THREE.Vector2(-19, 19) }, uFade: { value: new THREE.Vector3(270, 335, 420) }, uSwy: { value: new THREE.Vector4(0, 0, 0, 0) }, uStrap: { value: 0.7 }, uHz: { value: new THREE.Vector2(900, 0) }, uFm: { value: new THREE.Vector4(1, 1, 1, 1) }, uSunC: { value: new THREE.Vector3(1.35, 1.22, 1) }, uLamp: { value: new THREE.Vector4(0, 0, 0, 0) }, uLampC: { value: new THREE.Vector3(1, .74, .38) } };   // uFm: 첫 인트로에서 실내등의 빛깔(rgb)과 켜진 만큼(w) · uSunC 창으로 드는 햇빛 빛깔 · uLamp 미추의 등불(자리, 세기)
   // uSwy: 손잡이와 선 사람이 흔들리는 기울기(옆·앞뒤)와 잔흔들림 · uStrap: 손잡이가 매달린 높이 · uFade: 창밖 풍경이 먼 데서 알갱이로 사라지는 거리(시작·끝)와 하늘빛이 스미는 거리
const LUX_HEAD = `uniform vec4 uCab; uniform vec2 uCabZ; uniform vec2 uTube; uniform float uCave, uRun, uGloss, uKind; uniform vec4 uSun; uniform vec4 uWin; uniform vec2 uClip; uniform vec2 uScn; uniform vec3 uFade; uniform vec2 uHz; uniform vec4 uFm, uLamp; uniform vec3 uSunC, uLampC; varying vec3 vLux; varying float vGl;
${St.WX_GLSL}float tubeS(float x, float b) { float d = abs(abs(x) - uTube.x) - uTube.y; return 1. - smoothstep(-b, b, d); }
float winZ(float z) { if (uWin.w > .5) { float q = abs(fract((z - uCabZ.x) / uWin.z) - .5) * 2.; return smoothstep(1., .88, q); } float q = mod(z - uCabZ.x, uWin.z) - uWin.z * .5; float a = abs(q); float d = smoothstep(.10, .16, a) * smoothstep(.56, .50, a); float w = smoothstep(1.26, 1.34, a) * smoothstep(2.44, 2.38, a); return max(d, w); }
`;
// 흔들림: 손잡이(aGl 이 2 를 넘는 꼭짓점)는 매달린 곳에서 멀수록, 선 사람은 발과 손을 붙인 채 허리가 흔들려요. 출발하고 설 때 뒤와 앞으로 쏠려요
const LUX_SWAY = `if (uKind < .5 && (aGl > 1.5 || uDry > .5)) { vec3 w_ = (modelMatrix * vec4(transformed, 1.)).xyz; vec2 k_ = vec2(0.);
  if (aGl > 1.5) { float l_ = max(0., uStrap - w_.y); k_ = (uSwy.xy + uSwy.w * vec2(sin(uSwy.z * 5.1 + w_.z * 2.3), .7 * sin(uSwy.z * 4.3 + w_.z * 3.1))) * l_; }
  else { float h_ = max(0., w_.y - uCab.z), q_ = max(0., h_ * (1.95 - h_)); k_ = (uSwy.xy * .20 + uSwy.w * .22 * vec2(sin(uSwy.z * 2.7 + w_.z * 1.3), .5 * sin(uSwy.z * 2.1 + w_.z * .9))) * q_; }
  transformed += transpose(mat3(modelMatrix)) * vec3(k_.x, 0., k_.y); }
`;
const LUX_BODY = `
  { vec3 wk = vec3(.5);
#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
    wk = vColor.rgb;
#endif
    vec3 p = vLux, nw = inverseTransformDirection(normal, viewMatrix), vw = normalize(cameraPosition - p); float gl = max(uGloss, vGl);
    if (uKind > .95 && p.z > uClip.x && p.z < uClip.y && (uKind > 1.5 || (uKind < 1.35 && p.x > uScn.x && p.x < uScn.y))) discard;   // 역이 차지한 만큼(uClip 앞뒤 · uScn 왼쪽 오른쪽)만 선로와 풍경(1.3)을 비워요. 풍경의 땅(1.4)은 그대로
    if (uKind > 1.2 && uKind < 1.5) { float fz = -p.z; if (fz > uFade.x && wxH(floor(gl_FragCoord.xy)) < smoothstep(uFade.x, uFade.y, fz)) discard; }   // 먼 끝은 알갱이로 스르르 나타나요
    float inside = step(abs(p.x - uCab.x), uCab.y + .10) * step(uCab.z - .10, p.y) * step(p.y, uCab.w + .16) * step(uCabZ.x - .35, p.z) * step(p.z, uCabZ.y);
    if (uKind < .5 && inside > .5) {
      vec3 r = reflect(-vw, nw); float H = uCab.w - uCab.z, h = clamp((p.y - uCab.z) / H, 0., 1.), x = p.x - uCab.x, up = max(nw.y, 0.), dn = max(-nw.y, 0.), wl = 1. - abs(nw.y), day = (1. - uCave) * uDay;
      float e = 0.; for (int i = 0; i < 2; i++) { vec2 d = vec2((i == 0 ? -uTube.x : uTube.x) - x, uCab.w - .02 - p.y); float l = length(d); e += max(dot(nw.xy, d / max(.02, l)), 0.) / (.62 + l * .85); }
      float d0 = max(abs(abs(x) - uTube.x) - uTube.y, 0.), side = smoothstep(0., .30, uCab.y - abs(x)), E = up * (.50 + .10 * side) + wl * mix(.40, .60, smoothstep(0., .8, h)) + dn * (.50 + .40 * exp(-d0 * 2.6)) + e * .27; E *= mix(.62, 1., smoothstep(-.02, .42, h + wl * .12));
      { float cx = uCab.y - abs(x), cy = uCab.w - p.y, cz = p.z - uCabZ.x - .25, ax = abs(nw.x), az = abs(nw.z); E *= 1. - .20 * exp(-max(cx, 0.) * 6.5) * (1. - ax) - .13 * exp(-max(cy, 0.) * 7.) * wl - .16 * exp(-max(cz, 0.) * 4.5) * (1. - az); }   // 벽과 벽, 벽과 천장이 만나는 구석은 어둑해요
      E = mix(E, E * .80 + day * (.24 * up + .20 * wl * smoothstep(0., .5, h) + .14 * dn), day);
      vec3 col = diffuseColor.rgb * vec3(1., .992, .975) * E * uFm.rgb;
      if (day * uSun.w > .01 && uSun.y > .02) {   // 창으로 드는 햇빛: 해 쪽으로 되짚어 가서 창을 지나면 밝아요
        float sx = uSun.x > 0. ? 1. : -1., t = (sx * (uCab.y - .02) - x) / uSun.x, wy = p.y + uSun.y * t, wz = p.z + uSun.z * t, m = step(.03, t) * smoothstep(uWin.x - .03, uWin.x + .03, wy) * (1. - smoothstep(uWin.y - .03, uWin.y + .03, wy)) * winZ(wz) * max(dot(nw, uSun.xyz), 0.); col += diffuseColor.rgb * uSunC * m * uSun.w * day; }
      if (uLamp.w > .001) { vec3 lv = uLamp.xyz - p; float ll = dot(lv, lv); lv /= sqrt(ll); col += (diffuseColor.rgb * (max(dot(nw, lv), 0.) * .86 + .14) + pow(max(dot(r, lv), 0.), 22.) * gl * .55) * uLampC * uLamp.w / (.10 + ll) * smoothstep(64., 16., ll); }
      float fr = pow(clamp(1. - dot(nw, vw), 0., 1.), 3.6), S = 0.; if (r.y > .02) { float t = (uCab.w - .02 - p.y) / r.y; S = tubeS(x + r.x * t, .012 + t * mix(.16, .016, gl)) * step(uCabZ.x, p.z + r.z * t) * smoothstep(.02, .20, r.y); }
      col += vec3(1., .985, .95) * uFm.w * S * gl * (.13 + .85 * fr) + vec3(.80, .88, .95) * gl * fr * mix(.10, .30, day) * (1. - step(.6, dn));
      if (diffuseColor.a < .6) { float q = S * mix(.10, .42, uCave) + fr * mix(.12, .26, uCave); col = mix(outgoingLight * .5, vec3(.90, .95, 1.), clamp(q * 1.5, 0., 1.)); diffuseColor.a = min(.88, diffuseColor.a * mix(.5, 1., uCave) + q);
        if (uWx.w > .04 && wl > .6 && uCave < .5 && ((abs(nw.x) > .6 && abs(x) > uCab.y - .14) || (abs(nw.z) > .6 && p.z < uCabZ.x + .4))) {   // 창에 맺혀 흘러내리는 빗방울
          vec2 u = (abs(nw.x) > .6 ? vec2(p.z, p.y) : p.xy) * vec2(34., 21.); float cn = floor(u.x), sp = wxH(vec2(cn, 3.)); u.y += uTm * (.12 + sp * sp * 2.4); vec2 c = floor(u), f = fract(u) - .5; float h2 = wxH(c + 5.); vec2 q2 = f - (vec2(wxH(c + 3.), wxH(c + 7.)) - .5) * .5; float dd = length(q2 * vec2(1., .75)), rr = .09 + .17 * wxH(c + 11.), m2 = step(h2, .12 + .34 * uWx.w) * smoothstep(rr, rr * .55, dd), hl = smoothstep(rr * .5, 0., length(q2 - vec2(-.04, .06)));
          col = mix(col, uWxC * (.55 + .6 * step(q2.y, 0.)) + hl * .5, m2); diffuseColor.a = max(diffuseColor.a, m2 * .34); }
      }
      outgoingLight = col + totalEmissiveRadiance;
    } else if (uKind > 1.5) {   // 터널: 10 m 마다 있는 벽등
      float dz = mod(p.z - uRun + 5., 10.) - 5., sd = p.x > -1.9 ? 1. : -1.; vec3 lp = vec3(-1.9 + sd * (uKind - .12), 1.02, p.z - dz), d = lp - p; float l2 = dot(d, d), nd = max(dot(nw, normalize(d)), 0.); vec3 r = reflect(-vw, nw), dl = normalize(d);
      outgoingLight = diffuseColor.rgb * vec3(1., .86, .64) * ((nd * 3.6 + .5) / (.40 + l2 * .40) * 1.25 + .055) + vec3(1., .85, .6) * pow(max(dot(r, dl), 0.), 24.) * gl * .5 / (.3 + l2 * .2) + diffuseColor.rgb * vec3(.9, .95, 1.) * smoothstep(-60., -4., p.z) * step(p.z, -2.) * .10;
    } else if (uKind > .8) { outgoingLight = wxOut(outgoingLight, diffuseColor.rgb, p, nw, vw, 0., wk); if (uKind > 1.2 && uHz.y > .01 && uWx.z > .02) { vec3 hd = p - vec3(0., -1.1, -3.4); float hz = -hd.z; if (hz > 0.) { float hl = length(hd.xy - vec2(0., -.012 * hz)) / (1.3 + hz * .20); outgoingLight += diffuseColor.rgb * vec3(1., .93, .78) * uWx.z * 2.6 * exp(-hl * hl * 1.4) / (1. + hz * hz * .0007); } }   // 밤: 열차 전조등
      if (uKind > 1.2) outgoingLight = mix(outgoingLight, uWxC, uHz.y > .01 ? uHz.y * (1. - exp(-max(0., length(p.xz) - 45.) / uHz.x)) : clamp((length(p.xz) - 60.) / uFade.z, 0., .62)); }
    outgoingLight = mix(vec3(dot(outgoingLight, vec3(.2126, .7152, .0722))), outgoingLight, .86); }
`;
const CL = [new Map(), new Map(), new Map(), new Map(), new Map(), new Map()];   // 0 차 안 · 1 거리 · 2 터널 · 3 들어오는 차의 겉모습(잘라 내지 않아요) · 4 선로(서서히 사라져서 재질을 따로 둬요)
function lit(m, kind = 0) {   // 재질의 복제본에 조명 계산을 얹어요(역 화면과 같은 재질을 나눠 쓰므로 원본은 건드리지 않아요). kind 0 차와 거리, 1 선로(역에서 잘라 냄), 2 터널
  if (!m?.isMeshLambertMaterial || m.userData.lux || m.userData.stn) return m; let c = CL[kind].get(m); if (c) return c; c = m.clone(); if (m.userData.leaf) c.color = m.color; c.userData = { ...m.userData, lux: true }; const own = { uGloss: { value: m.vertexColors ? 0 : m.userData.gloss ?? 0.12 }, uKind: { value: kind === 5 && String(m.userData.key).startsWith("ground") ? 1.4 : [0, 1, TW, 0.9, 1, 1.3][kind] }, uPan: { value: m.userData.win || 0 }, uDry: { value: m.userData.people ? 1 : 0 } }; c.addEventListener("dispose", () => { if (CL[kind].get(m) === c) CL[kind].delete(m); });
  c.onBeforeCompile = (s) => { m.userData.pre?.(s); Object.assign(s.uniforms, LUX, St.SKYU, own); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute float aGl; varying vec3 vLux; varying float vGl; uniform vec4 uSwy; uniform float uStrap, uKind, uDry; uniform vec4 uCab;").replace("#include <project_vertex>", LUX_SWAY + "#include <project_vertex>\nvec4 lx_ = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nlx_ = instanceMatrix * lx_;\n#endif\nvLux = (modelMatrix * lx_).xyz; vGl = aGl > 1.5 ? aGl - 2. : aGl;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + LUX_HEAD).replace("#include <opaque_fragment>", LUX_BODY + "#include <opaque_fragment>"); };
  c.customProgramCacheKey = () => "lux9" + (m.userData.key || ""); CL[kind].set(m, c); m.addEventListener("dispose", () => { CL[kind].delete(m); c.dispose(); }); return c;
}
const litAll = (root, kind) => { root.traverse((o) => { if (o.isMesh) o.material = Array.isArray(o.material) ? o.material.map((m) => lit(m, kind)) : lit(o.material, kind); }); return root; };
function box(g, w, h, d, x, y, z, m) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); g.add(b); return b; }
// 그림판에 그린 무늬·글자
function canvasTex(w, h, draw, rx = 1, ry = 1) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rx !== 1 || ry !== 1) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); } return t; }

function board(text, w, h, bg, fg, sub = "") {
  const t = canvasTex(512, Math.round((512 * h) / w), (x, W, H) => { x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle"; let px = H * (sub ? 0.44 : 0.6); x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > W * 0.92 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillText(text, W / 2, sub ? H * 0.38 : H / 2); if (sub) { x.font = `600 ${H * 0.2}px sans-serif`; x.fillText(sub, W / 2, H * 0.78); } });
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }));
}
function sign(text, sub, color, w, h) {   // 역 이름판: 흰 바탕 + 노선 색 띠 + 큰 역 이름 + 앞뒤 역
  const c = document.createElement("canvas"); c.width = 512; c.height = Math.round((512 * h) / w); const x = c.getContext("2d"), H = c.height;
  x.fillStyle = "#ffffff"; x.fillRect(0, 0, 512, H); x.fillStyle = color; x.fillRect(0, H * 0.72, 512, H * 0.28);
  x.fillStyle = "#111"; x.textAlign = "center"; x.textBaseline = "middle"; let px = H * 0.5; x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > 470 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; }
  x.fillText(text, 256, H * 0.38); if (sub) { x.fillStyle = "#fff"; x.font = `700 ${H * 0.17}px sans-serif`; x.fillText(sub, 256, H * 0.86); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }));
}

// ── 안내 화면(다음 역): 열차는 넓은 화면, 버스는 앞쪽 전광판도 함께 바뀌어요 ──
let lcdTex = null, ledTex = null, infoText = ["", "", ""], infoCol = "#2f6fb5";
const FN = '"Pretendard Variable", Pretendard, "Noto Sans KR", sans-serif', fitT = (x, t, w, px, wt = 800) => { let q = px; do { x.font = `${wt} ${q}px ${FN}`; q -= 2; } while (x.measureText(t).width > w && q > 10); };
let infoPage = 0, infoAt = 0;
function drawInfo() {   // 열차 화면: 위에 노선 이름, 가운데 지금 알림, 아래는 앞으로 설 역들과 (번갈아) 가까운 랜드마크
  if (lcdTex) {
    const c = lcdTex.image, x = c.getContext("2d"), W = c.width, H = c.height, o = isRail ? ride?.o : null, N = o?.names || [], up = o?.dir ? o.dir > 0 : o?.dest !== N[0], step = up ? 1 : -1, next = [], skip = []; if (N.length > 1 && o.now >= 0) for (let i = o.now; i >= 0 && i < N.length && next.length < 6; i += step) { if (o.stops && i !== o.now && !o.stops.includes(N[i])) skip.push([next.length, N[i]]); else next.push([N[i], i]); }   // 급행은 서는 역만 이름을 적고, 지나치는 역은 작은 점으로
    x.fillStyle = "#f7f9fa"; x.fillRect(0, 0, W, H); x.fillStyle = infoCol; x.fillRect(0, 0, W, H * 0.22); x.fillStyle = V.inkOn(infoCol); x.textBaseline = "middle"; x.textAlign = "left"; fitT(x, infoText[1] || "인천 GO!", W * 0.58, H * 0.135, 800); x.fillText(infoText[1] || "인천 GO!", 24, H * 0.115); x.textAlign = "right"; const to = o?.dest ? (/방면$/.test(o.dest) ? o.dest : `${o.dest}행`) : "INCHEON GO!"; fitT(x, to, W * 0.34, H * 0.125, 700); x.fillText(to, W - 24, H * 0.115);
    const strip = next.length > 0, my = strip ? 0.43 : 0.60; x.fillStyle = "#17212b"; x.textAlign = "center"; fitT(x, infoText[0], W * 0.93, H * (strip ? 0.27 : 0.38), 900); x.fillText(infoText[0], W / 2, H * my);
    if (strip && infoPage && infoText[2]) { x.fillStyle = "#e9f1ee"; x.beginPath(); x.roundRect(20, H * 0.64, W - 40, H * 0.29, 16); x.fill(); x.fillStyle = "#0d5c48"; fitT(x, infoText[2], W * 0.90, H * 0.155, 800); x.fillText(infoText[2], W / 2, H * 0.79); }
    else if (strip) {
      const y = H * 0.71, few = next.length < 4, x0 = W * (few ? 0.24 : 0.09), x1 = W - x0, dx = (x1 - x0) / Math.max(1, next.length - 1), end = next.at(-1)[1], last = end === 0 || end === N.length - 1 || (o.stops && end === N.indexOf(o.stops.at(-1))); /* 남은 역이 적으면 가운데로 모아 그려요 */ x.strokeStyle = "#b9c6cf"; x.lineWidth = 12; x.lineCap = "round"; x.beginPath(); x.moveTo(x0, y); x.lineTo(x1, y); x.stroke();
      for (const [k, t] of skip) { if (k >= next.length) continue; const same = skip.filter((q) => q[0] === k), j = same.findIndex((q) => q[1] === t), px = x0 + dx * (k - 1 + (j + 1) / (same.length + 1)); x.beginPath(); x.arc(px, y, 7, 0, 7); x.fillStyle = "#ffffff"; x.fill(); x.lineWidth = 3; x.strokeStyle = "#a9b5bd"; x.stroke(); if (few) { x.fillStyle = "#a3afb7"; fitT(x, t, dx * 0.4, H * 0.075, 600); x.fillText(t, px, H * 0.625); } }
      next.forEach(([t, i], k) => { const px = next.length === 1 ? W / 2 : x0 + dx * k, g = i === o.goal; x.beginPath(); x.arc(px, y, k ? 13 : 19, 0, 7); x.fillStyle = g ? "#ff7a2f" : k ? "#ffffff" : infoCol; x.fill(); x.lineWidth = 6; x.strokeStyle = g ? "#ff7a2f" : infoCol; x.stroke(); x.fillStyle = g ? "#d9551a" : k ? "#4a5863" : "#17212b"; fitT(x, t, dx * 0.96, H * 0.115, k && !g ? 600 : 900); x.fillText(t, px, H * 0.87); });
      if (few && last) { x.fillStyle = "#6b7882"; x.textAlign = "left"; const to2 = up && o.toward ? `${o.toward.replace(/ 방면$/, "")} 쪽 →` : "종점", px = next.length === 1 ? W / 2 + 40 : x1 + 34; fitT(x, to2, W - px - 20, H * 0.085, 700); x.fillText(to2, px, y); }
    }
    lcdTex.needsUpdate = true;
  }
  if (ledTex) { const c = ledTex.image, x = c.getContext("2d"), W = c.width, H = c.height; x.fillStyle = "#070808"; x.fillRect(0, 0, W, H); x.textBaseline = "middle"; x.textAlign = "center"; x.fillStyle = "#ffae2b"; fitT(x, infoText[0], W * 0.94, H * 0.62, 800); x.fillText(infoText[0], W / 2, H * 0.52); x.fillStyle = "rgba(0,0,0,.38)"; for (let k = 0; k < W; k += 5) x.fillRect(k, 0, 1.4, H); for (let k = 0; k < H; k += 5) x.fillRect(0, k, W, 1.4); ledTex.needsUpdate = true; }
}
const blankTex = (w, h) => canvasTex(w, h, () => {});

// ── 움직이는 사람: 문이 열리면 타러 걸어오거나(in), 내려서 걸어가요(out) ──
function mover(parent, seed, from, to, kind) { const w = P.walker(parent, seed); w.o.userData.dyn = true; w.o.visible = false; w.o.rotation.y = Math.atan2(to[0] - from[0], to[2] - from[2]); return { ...w, from, to, kind, t: 0, ph: seed }; }
function moveWalkers(list, open, dt) {   // in: 정류장에서 기다리다가 문이 열리면 타러 걸어와요 · out: 내려서 걸어가요(문이 닫힌 뒤에도 가던 길을 마저 가요)
  for (const w of list || []) {
    const len = Math.hypot(w.to[0] - w.from[0], w.to[2] - w.from[2]), inn = w.kind === "in", go = w.stay ? false : inn ? (open > 0.4 && (w.late = (w.late || 0) + dt) > 0.5) || w.t > 0.45 : open > 0.4 || w.t > 0; if (go) w.t = Math.min(1, w.t + (dt * 1.25) / len);
    const u = w.t, on = inn ? u < 0.98 : u > 0 && u < 1; w.o.visible = on; if (!on) continue; if (go) { w.ph += (dt * 1.25 * 6.2832) / w.stride; w.step(w.ph, 1); w.moved = true; } else if (w.moved !== false) { w.moved = false; w.step(w.ph, 0); }
    w.o.position.set(w.from[0] + (w.to[0] - w.from[0]) * u, w.from[1] + (w.to[1] - w.from[1]) * u, w.from[2] + (w.to[2] - w.from[2]) * u); if (w.turn) w.o.rotation.y = w.turn;
  }
}

// ── 지하: 터널. 10 m 마다 되풀이되는 콘크리트 굴 — 이음매, 전선 받침, 대피 통로와 난간, 벽등 ──
let tunnel = null, platform = null, view = null, env = { under: 0, want: 0, dz: null, key: "", run: 0, side: 1 };
const TW = 4.6, RT = -2.30;   // 터널 반 너비, 레일 윗면
const concM = () => (concM.m ||= (() => { const t = canvasTex(512, 512, (x, W, H) => { x.fillStyle = "#8d9091"; x.fillRect(0, 0, W, H); let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 9000; i++) { x.fillStyle = r() < 0.5 ? `rgba(40,44,48,${r() * 0.16})` : `rgba(225,228,230,${r() * 0.14})`; const q = 0.8 + r() * 2.4; x.fillRect(r() * W, r() * H, q, q); } for (let i = 0; i < 16; i++) { const cx = r() * W, g = x.createLinearGradient(0, r() * H * 0.4, 0, H); g.addColorStop(0, "rgba(30,32,34,0)"); g.addColorStop(0.3, `rgba(38,38,36,${0.10 + r() * 0.16})`); g.addColorStop(1, "rgba(30,32,34,0)"); x.fillStyle = g; x.fillRect(cx, 0, 5 + r() * 26, H); } x.strokeStyle = "rgba(30,33,36,.55)"; x.lineWidth = 3; x.strokeRect(0, 0, W, H); x.lineWidth = 1.5; x.beginPath(); x.moveTo(W / 2, 0); x.lineTo(W / 2, H); x.moveTo(0, H * 0.5); x.lineTo(W, H * 0.5); x.stroke(); x.fillStyle = "rgba(30,33,36,.5)"; for (const a of [0.12, 0.38, 0.62, 0.88]) for (const b of [0.25, 0.75]) { x.beginPath(); x.arc(W * a, H * b, 4, 0, 7); x.fill(); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; const m = new THREE.MeshLambertMaterial({ map: t }); m.userData = { gloss: 0.10, keep: true }; return m; })());
function buildTunnel() {
  const G = new THREE.Group(), g = new THREE.Group(); g.name = "rep"; G.add(g); const B = new V.Soup(), cx = -1.9, TOP = 2.05, FLR = -2.52, xs = [cx - TW, cx + TW]; const kmM = {};
  for (let k = 0; k < 32; k++) {
    const z1 = 80 - k * 10, z0 = z1 - 10; B.use("c");
    for (const s of [0, 1]) { const x = xs[s]; if (s) B.quad([x, FLR, z0], [x, FLR, z1], [x, TOP, z1], [x, TOP, z0], [0, 0, 2, 1]); else B.quad([x, FLR, z1], [x, FLR, z0], [x, TOP, z0], [x, TOP, z1], [0, 0, 2, 1]); }
    B.quad([xs[0], TOP, z0], [xs[1], TOP, z0], [xs[1], TOP, z1], [xs[0], TOP, z1], [0, 0, 2, 2]); B.quad([xs[0], FLR, z1], [xs[1], FLR, z1], [xs[1], FLR, z0], [xs[0], FLR, z0], [0, 0, 2, 2]);
    B.use("m"); B.paint(0x7f8385, 0.08); for (const s of [0, 1]) { const x = xs[s], q = s ? -1 : 1; B.box(Math.min(x, x + q * 0.16), Math.max(x, x + q * 0.16), FLR, TOP, z0 + 4.8, z0 + 5.2); } B.box(xs[0], xs[1], TOP - 0.22, TOP, z0 + 4.8, z0 + 5.2);
    B.paint(0x8a8e90, 0.08); for (const z of [z0 + 2.5, z0 + 7.5]) { B.rbox(cx - 0.19, cx + 0.19, FLR, TOP - 0.24, z - 0.26, z + 0.26, 0.05); } B.box(cx - 0.24, cx + 0.24, TOP - 0.30, TOP, z0, z1, "FB");
    // 대피 통로와 난간(오른쪽) · 전선 받침(양쪽)
    B.paint(0x9a9d9e, 0.1).box(xs[1] - 0.86, xs[1], FLR, -1.58, z0, z1, "FB"); B.paint(0xe0b22a, 0.2).box(xs[1] - 0.88, xs[1] - 0.80, -1.585, -1.572, z0, z1, "FB"); B.paint(0xb9bfc3, 0.6); B.tube([[xs[1] - 0.10, -0.62, z0], [xs[1] - 0.10, -0.62, z1]], 0.018, 5); for (const z of [z0 + 0.4, z0 + 3.4, z0 + 6.6, z0 + 9.6]) B.tube([[xs[1], -0.70, z], [xs[1] - 0.10, -0.62, z]], 0.010, 4);
    for (const s of [0, 1]) { const x = xs[s], q = s ? -1 : 1; for (const y of [-0.10, 0.12, 0.34]) { B.paint(0x33383c, 0.25); for (const d of [0.09, 0.145, 0.20]) B.tube([[x + q * d, y + 0.03, z0], [x + q * d, y - 0.004 + 0.02 * ((d * 100) % 3), (z0 + z1) / 2], [x + q * d, y + 0.03, z1]], 0.021, 5); B.paint(0x9aa1a5, 0.5); for (const z of [z0 + 1.2, z0 + 3.7, z0 + 6.2, z0 + 8.7]) B.box(Math.min(x, x + q * 0.25), Math.max(x, x + q * 0.25), y - 0.025, y - 0.005, z - 0.02, z + 0.02); } B.use("l"); B.rbox(Math.min(x + q * 0.02, x + q * 0.14), Math.max(x + q * 0.02, x + q * 0.14), 0.93, 1.05, z1 - 0.34, z1 + 0.34 - 0.0, 0.03); B.use("m").paint(0x3c4246, 0.4).box(Math.min(x, x + q * 0.03), Math.max(x, x + q * 0.03), 0.88, 1.10, z1 - 0.40, z1 + 0.40); }
    // 선로: 콘크리트 도상 + 침목 + 레일 + 전차선
    for (const tx of [0, -3.8]) { B.paint(0x74787a, 0.08).box(tx - 1.32, tx + 1.32, FLR, FLR + 0.07, z0, z1, "FB"); B.paint(0x9b9fa0, 0.1); for (let j = 0; j < 16; j++) { const z = z0 + 0.3125 + j * 0.625; B.box(tx - 1.15, tx + 1.15, FLR + 0.07, FLR + 0.11, z - 0.12, z + 0.12, "D"); } B.paint(0x6a5a4c, 0.2); for (const r of [-0.72, 0.72]) { B.box(tx + r - 0.055, tx + r + 0.055, FLR + 0.11, FLR + 0.13, z0, z1, "FBD"); B.box(tx + r - 0.018, tx + r + 0.018, FLR + 0.13, RT - 0.03, z0, z1, "FBTD"); B.paint(0xc6cbce, 0.95).box(tx + r - 0.036, tx + r + 0.036, RT - 0.04, RT, z0, z1, "FBD").paint(0x6a5a4c, 0.2); } B.paint(0x5a6064, 0.4).box(tx - 0.045, tx + 0.045, TOP - 0.34, TOP - 0.24, z0, z1, "FB"); B.paint(0xa6603a, 0.7).box(tx - 0.010, tx + 0.010, TOP - 0.37, TOP - 0.34, z0, z1, "FB"); B.paint(0x8d9498, 0.4); for (const z of [z0 + 2, z0 + 7]) { B.cyl("y", [tx, TOP - 0.12, z], 0.05, 0.24, 8); } }
    if (k % 4 === 1) { B.paint(0x15181b, 0.3).rbox(xs[1] - 0.34, xs[1] - 0.16, -0.05, 0.62, z0 + 2.6, z0 + 2.9, 0.03); B.use("gr"); B.cyl("z", [xs[1] - 0.25, 0.12, z0 + 2.915], 0.055, 0.02, 12); B.use("m"); const n = (k >> 2) % 9, id = "km" + n; kmM[id] ||= new THREE.MeshBasicMaterial({ map: canvasTex(128, 64, (x, W, H) => { x.fillStyle = "#e9ebe8"; x.fillRect(0, 0, W, H); x.fillStyle = "#1b1f23"; x.font = `900 44px ${FN}`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(`${n + 1}00`, W / 2, H / 2 + 2); }) }); B.use(id); B.quad([xs[1] - 0.02, -1.20, z0 + 7.4], [xs[1] - 0.02, -1.20, z0 + 8.0], [xs[1] - 0.02, -0.90, z0 + 8.0], [xs[1] - 0.02, -0.90, z0 + 7.4]); B.use("m"); }
  }
  const lampT = new THREE.MeshBasicMaterial({ color: new THREE.Color(3.0, 2.5, 1.7) }); lampT.toneMapped = false; const gr = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.3, 2.4, 0.8) }); gr.toneMapped = false; g.add(B.mesh({ m: V.opaque, c: concM(), l: lampT, gr, ...kmM })); return G;
}

// ── 찻길(버스 탈 때): 버스가 갈 진짜 길 모양(노선 선)을 따라 휘는 아스팔트·차선·연석·보도·풀밭 ─────────
// transit.js 가 5 m 간격의 앞길 점들(버스 기준 좌표)과 차로 수(지도 도로 등급으로 어림)를 프레임마다 알려 줘요.
let road = null;
const RN = 57, LANE = 3.2, EDGE = 1.25, WALK = 3.6, RY = -1.61;   // 점 수(뒤 20 m ~ 앞 260 m), 차로 너비, 버스 기준 오른쪽 길 끝, 보도 너비, 길바닥 높이(눈에서 — 저상버스라 바닥이 낮아요)
function noise(x, W, H, n, a = 0.5, big = 2, seed = 7) { let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n; i++) { x.fillStyle = r() < 0.5 ? `rgba(0,0,0,${r() * 0.26 * a})` : `rgba(255,255,255,${r() * 0.22 * a})`; const q = 0.6 + r() * big; x.fillRect(r() * W, r() * H, q, q); } return r; }
function laneTex(n) {   // 차로 수에 맞는 길바닥 그림(24 m 마다 되풀이): 아스팔트 알갱이, 바퀴 자국, 때운 자리, 맨홀, 흰 점선, 노란 중앙선
  const t = canvasTex(1024, 1024, (x, W, H) => {
    x.fillStyle = "#54585c"; x.fillRect(0, 0, W, H); const px = W / (2 * n * LANE), my = H / 24, r = noise(x, W, H, 26000, 0.62, 2.2);
    for (let j = 0; j < 2 * n; j++) for (const o of [0.85, 2.35]) { const cx = (j * LANE + o) * px, g = x.createLinearGradient(cx - 0.42 * px, 0, cx + 0.42 * px, 0); g.addColorStop(0, "rgba(24,26,28,0)"); g.addColorStop(0.5, "rgba(24,26,28,.20)"); g.addColorStop(1, "rgba(24,26,28,0)"); x.fillStyle = g; x.fillRect(cx - 0.42 * px, 0, 0.84 * px, H); }
    for (let k = 0; k < 5; k++) { x.fillStyle = `rgba(28,30,33,${0.12 + r() * 0.16})`; x.fillRect(r() * W, r() * H, (0.8 + r() * 1.8) * px, (1 + r() * 4) * my); } x.strokeStyle = "rgba(24,26,28,.42)"; x.lineWidth = 2; for (let k = 0; k < 6; k++) { x.beginPath(); let a = r() * W, b = r() * H; x.moveTo(a, b); for (let q = 0; q < 6; q++) { a += (r() - 0.5) * 60; b += r() * 46; x.lineTo(a, b); } x.stroke(); }
    for (const [u, v] of [[(n + 0.5) * LANE, 7], [(2 * n - 0.75) * LANE, 19]]) { x.save(); x.translate(u * px, v * my); x.scale(px, my); x.fillStyle = "#3a3e41"; x.beginPath(); x.arc(0, 0, 0.36, 0, 7); x.fill(); x.strokeStyle = "#6d7276"; x.lineWidth = 0.035; x.beginPath(); x.arc(0, 0, 0.31, 0, 7); x.stroke(); x.beginPath(); for (let q = -2; q <= 2; q++) { x.moveTo(q * 0.11, -0.26); x.lineTo(q * 0.11, 0.26); } x.stroke(); x.restore(); }
    const white = "#eceeed"; x.fillStyle = white; x.fillRect(0.30 * px, 0, 0.13 * px, H); x.fillRect(W - 0.43 * px, 0, 0.13 * px, H); x.fillStyle = "#e9b323"; x.fillRect(W / 2 - 0.20 * px, 0, 0.12 * px, H); x.fillRect(W / 2 + 0.08 * px, 0, 0.12 * px, H);
    x.fillStyle = white; for (let j = 1; j < 2 * n; j++) if (j !== n) for (let q = 0; q < 3; q++) x.fillRect((j / (2 * n)) * W - 0.06 * px, q * 8 * my, 0.12 * px, 3 * my); x.globalAlpha = 0.35; noise(x, W, H, 5000, 0.8, 2.4, 31); x.globalAlpha = 1;
  });
  t.wrapT = THREE.RepeatWrapping; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
}
const repTex = (w, h, draw) => { const t = canvasTex(w, h, draw); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
function ribbon(material) {   // 길을 따라가는 띠(점마다 왼쪽·오른쪽 꼭짓점)
  const g = new THREE.BufferGeometry(), idx = [];
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(RN * 6), 3)); g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(RN * 4), 2)); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(RN * 6).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
  for (let k = 0; k < RN - 1; k++) idx.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 1, k * 2 + 3, k * 2 + 2);
  g.setIndex(idx); const m = new THREE.Mesh(g, material); m.frustumCulled = false; return m;
}
function buildRoad() {
  const g = new THREE.Group(), L = (o) => new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, ...o }), R = { g, lanes: 0, tex: {}, lamps: [], trees: [], fences: [] };
  // 보도블록(가운데 노란 점자 유도 띠) · 연석(칸마다 이음매) · 보도 바깥 풀밭과 낮은 산울타리
  const walkT = repTex(512, 512, (x, W, H) => { const cs = ["#b7b2a8", "#c1bcb2", "#ada89e", "#bab3a6"]; let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; x.fillStyle = "#8f8b83"; x.fillRect(0, 0, W, H); const nx = 18, ny = 20; for (let j = 0; j < ny; j++) for (let i = -1; i < nx; i++) { x.fillStyle = cs[Math.floor(r() * 4)]; x.fillRect(((i + (j % 2) / 2) * W) / nx + 1, (j * H) / ny + 1, W / nx - 2, H / ny - 2); } noise(x, W, H, 5200, 0.45, 2); x.fillStyle = "#dca92c"; x.fillRect(W * 0.30, 0, W * 0.083, H); x.fillStyle = "rgba(120,84,10,.45)"; for (let j = 0; j < 40; j++) x.fillRect(W * 0.30, (j * H) / 40, W * 0.083, j % 5 ? 0.8 : 2); x.fillStyle = "rgba(255,226,130,.7)"; for (let i = 0; i < 4; i++) x.fillRect(W * (0.309 + i * 0.019), 0, 4.2, H); });
  const curbT = repTex(64, 256, (x, W, H) => { x.fillStyle = "#b9bbb9"; x.fillRect(0, 0, W, H); noise(x, W, H, 700, 0.7, 2); x.fillStyle = "#7e8180"; for (let k = 0; k < 4; k++) x.fillRect(0, (k * H) / 4, W, 2.4); }), grassT = repTex(256, 256, (x, W, H) => { x.fillStyle = "#7f9a5c"; x.fillRect(0, 0, W, H); let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 5200; i++) { x.fillStyle = ["#6f8b4d", "#8eaa69", "#637f45", "#9ab574"][i % 4]; x.globalAlpha = 0.6; x.fillRect(r() * W, r() * H, 1.3, 2 + r() * 4); } x.globalAlpha = 1; });
  const hedgeT = repTex(128, 512, (x, W, H) => { x.fillStyle = "#47703a"; x.fillRect(0, 0, W, H); let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 5200; i++) { const v = r(), k = i / 5200, px = r() * W, py = r() * H, l = 3 + r() * 4.5; x.fillStyle = v < 0.35 ? "#3f6634" : v < 0.75 ? "#5c8848" : k > 0.5 ? "#8bb06c" : "#6c9a55"; x.save(); x.translate(px, py); x.rotate(r() * 6.28); x.beginPath(); x.ellipse(0, 0, l, l * 0.45, 0, 0, 7); x.fill(); x.restore(); } const g2 = x.createLinearGradient(0, 0, W, 0); g2.addColorStop(0, "rgba(10,22,10,.55)"); g2.addColorStop(0.5, "rgba(20,35,15,.12)"); g2.addColorStop(1, "rgba(255,255,220,.16)"); x.fillStyle = g2; x.fillRect(0, 0, W, H); });   // 가로(u)가 높이, 세로(v)가 길 방향
  const apT = repTex(512, 512, (x, W, H) => { x.fillStyle = "#a5a49f"; x.fillRect(0, 0, W, H); let s = 13; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let j = 0; j < 8; j++) for (let i = 0; i < 24; i++) { const v = 150 + Math.floor(r() * 26); x.fillStyle = `rgb(${v + 3},${v + 1},${v - 5})`; x.fillRect((i * W) / 24 + 0.8, (j * H) / 8 + 1.2, W / 24 - 1.6, H / 8 - 2.4); } noise(x, W, H, 5200, 0.42, 2.4, 17); }), am = L({ map: apT }), wm = L({ map: walkT }), cm = L({ map: curbT }), gm = L({ map: grassT }), hm = L({ map: hedgeT });
  Object.assign(R, { surf: ribbon(L({})), walkR: ribbon(wm), walkL: ribbon(wm), curbR: ribbon(cm), curbL: ribbon(cm), topR: ribbon(cm), topL: ribbon(cm), grR: ribbon(gm), grL: ribbon(gm), hR: ribbon(hm), hL: ribbon(hm), hRt: ribbon(hm), hLt: ribbon(hm), apR: ribbon(am), apL: ribbon(am) });
  // 다리 난간, 터널 벽·천장·주황 등: 길을 따라 굽어요. 다리·터널이 아닌 곳에서는 접혀서 안 보여요.
  const tile = repTex(128, 128, (x, W, H) => { x.fillStyle = "#e6e9e7"; x.fillRect(0, 0, W, H); x.strokeStyle = "#b9c0bf"; x.lineWidth = 2; for (let k = 0; k < 4; k++) { x.strokeRect(0, k * 32, W, 32); x.strokeRect(k * 32, 0, 32, H); } }), glow = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 1.7, 0.7), side: THREE.DoubleSide }); glow.toneMapped = false;
  const railT = repTex(256, 128, (x, W, H) => { x.clearRect(0, 0, W, H); x.fillStyle = "#c3c9cd"; x.fillRect(0, 0, W, 14); x.fillRect(0, 40, W, 8); x.fillRect(0, 74, W, 8); x.fillStyle = "#8f979c"; for (let k = 0; k < 4; k++) x.fillRect(k * 64 + 26, 0, 12, H); x.fillStyle = "#b9bbb9"; x.fillRect(0, 100, W, 28); }), rm = new THREE.MeshLambertMaterial({ map: railT, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide }), tw = concM().clone(), tt = L({ map: tile }); tw.side = THREE.DoubleSide; tw.color.set(0xb9b9b4);
  Object.assign(R, { railR: ribbon(rm), railL: ribbon(rm), wallR: ribbon(tw), wallL: ribbon(tw), tileR: ribbon(tt), tileL: ribbon(tt), roof: ribbon(tw), glowR: ribbon(glow), glowL: ribbon(glow) });
  for (const k in R) if (R[k]?.isMesh) g.add(R[k]);
  const lampM = St.lamp(), trees = [St.tree(3, 5.6, 0x5a8f42), St.tree(8, 6.2, 0x4f8a3a), St.tree(5, 5.2, 0x719a45), St.tree(12, 5.8, 0x47803a)];
  for (let k = 0; k < 20; k++) { const o = lampM.clone(); g.add(o); R.lamps.push(o); } for (let k = 0; k < 40; k++) { const o = trees[(k * 7) % 4].clone(); o.scale.setScalar(0.9 + ((k * 13) % 7) * 0.035); g.add(o); R.trees.push(o); } return R;
}
// pts: [x, z] 가 RN 개 (버스 기준, 오른쪽 +x · 앞 -z), s0: 첫 점이 노선 처음부터 몇 m 인지(차선·가로수가 땅에 붙어 있게), lanes: 한쪽 차로 수
function updateRoad(pts, s0, lanes, tunnels, bridges) {   // tunnels·bridges: [[시작 m, 끝 m]…] 노선 거리 기준. 그 구간에서만 터널 벽·다리 난간이 서요.
  const R = road; if (!R) return; const y = RY, up = 0.16;
  const inAny = (list, s) => Boolean(list) && list.some(([a, b]) => s >= a && s <= b), kindAt = (s) => (inAny(tunnels, s) ? 2 : inAny(bridges, s) ? 1 : 0);
  const kind = new Uint8Array(RN); let anyT = false, anyB = false; for (let k = 0; k < RN; k++) { kind[k] = kindAt(s0 + k * 5); anyT ||= kind[k] === 2; anyB ||= kind[k] === 1; }
  if (lanes !== R.lanes) { R.lanes = lanes; R.surf.material.map = R.tex[lanes] ||= laneTex(lanes); R.surf.material.needsUpdate = true; }
  const left = EDGE - 2 * lanes * LANE, nx = new Float32Array(RN), nz = new Float32Array(RN);
  for (let k = 0; k < RN; k++) { const a = Math.max(0, k - 1), b = Math.min(RN - 1, k + 1), tx = pts[b * 2] - pts[a * 2], tz = pts[b * 2 + 1] - pts[a * 2 + 1], l = Math.hypot(tx, tz) || 1; nx[k] = -tz / l; nz[k] = tx / l; }   // 가는 방향의 오른쪽
  // 지도 자료로 본 길가: 건물이 붙은 쪽은 산울타리 대신 가게 앞 바닥, 만나는 길 어귀에는 보도와 나무를 비워요
  const bR = R.bR ||= new Uint8Array(RN), bL = R.bL ||= new Uint8Array(RN), jR = R.jR ||= new Uint8Array(RN), jL = R.jL ||= new Uint8Array(RN); let anyC = false; for (let k = 0; k < RN; k++) { const q = city?.at(s0 + k * 5), ok = q && !kind[k]; bR[k] = ok && q.R ? 1 : 0; bL[k] = ok && q.L ? 1 : 0; jR[k] = ok && q.J & 1 ? 1 : 0; jL[k] = ok && q.J & 2 ? 1 : 0; anyC ||= Boolean(q); }
  const wkR = (k) => !kind[k] && !jR[k], wkL = (k) => !kind[k] && !jL[k], gnR = (k) => wkR(k) && !bR[k], gnL = (k) => wkL(k) && !bL[k], apR = (k) => wkR(k) && bR[k] === 1, apL = (k) => wkL(k) && bL[k] === 1, cbR = (k) => !jR[k], cbL = (k) => !jL[k];
  const put = (mesh, o0, y0, o1, y1, rep, only, tilt = 0) => {   // rep: 무늬가 되풀이되는 길이(m), only: 이 종류(1 다리·2 터널·0 보통 길)인 점에서만 펴고, 나머지는 접어요. tilt: 옆을 보는 면(±1)
    const p = mesh.geometry.attributes.position.array, u = mesh.geometry.attributes.uv.array, N = mesh.geometry.attributes.normal.array;
    for (let k = 0; k < RN; k++) { const x = pts[k * 2], z = pts[k * 2 + 1], on = only == null || (typeof only === "function" ? only(k) : kind[k] === only); p[k * 6] = x + nx[k] * o0; p[k * 6 + 1] = y0; p[k * 6 + 2] = z + nz[k] * o0; p[k * 6 + 3] = x + nx[k] * (on ? o1 : o0); p[k * 6 + 4] = on ? y1 : y0; p[k * 6 + 5] = z + nz[k] * (on ? o1 : o0); if (rep) { const v = ((s0 + k * 5) % 480) / rep; u[k * 4] = 0; u[k * 4 + 1] = v; u[k * 4 + 2] = 1; u[k * 4 + 3] = v; } if (tilt) for (const j of [0, 3]) { N[k * 6 + j] = nx[k] * tilt; N[k * 6 + j + 1] = 0.25; N[k * 6 + j + 2] = nz[k] * tilt; } }
    mesh.geometry.attributes.position.needsUpdate = true; if (rep) mesh.geometry.attributes.uv.needsUpdate = true; if (tilt) mesh.geometry.attributes.normal.needsUpdate = true;
  };
  const eR = EDGE, w1 = eR + WALK, w2 = left - WALK; put(R.surf, left, y, eR, y, 24); put(R.curbR, eR, y, eR + 0.015, y + up, 4, cbR, -1); put(R.curbL, left, y, left - 0.015, y + up, 4, cbL, 1); put(R.topR, eR, y + up, eR + 0.17, y + up, 4, cbR); put(R.topL, left, y + up, left - 0.17, y + up, 4, cbL); put(R.walkR, eR + 0.17, y + up, w1, y + up - 0.03, 3.4, wkR); put(R.walkL, left - 0.17, y + up, w2, y + up - 0.03, 3.4, wkL);
  put(R.grR, w1, y + up - 0.03, w1 + 7, y + (anyC ? -0.05 : 0.02), 4, gnR); put(R.grL, w2, y + up - 0.03, w2 - 7, y + (anyC ? -0.05 : 0.02), 4, gnL); put(R.hR, w1 + 0.12, y + 0.1, w1 + 0.16, y + 0.86, 5, gnR, -1); put(R.hL, w2 - 0.12, y + 0.1, w2 - 0.16, y + 0.86, 5, gnL, 1); put(R.hRt, w1 + 0.16, y + 0.86, w1 + 0.80, y + 0.82, 5, gnR); put(R.hLt, w2 - 0.16, y + 0.86, w2 - 0.80, y + 0.82, 5, gnL);
  R.apR.visible = R.apL.visible = anyC; if (anyC) { put(R.apR, w1, y + up - 0.03, w1 + 15, y + 0.07, 5, apR); put(R.apL, w2, y + up - 0.03, w2 - 15, y + 0.07, 5, apL); }
  for (const m of [R.railR, R.railL]) m.visible = anyB; for (const m of [R.wallR, R.wallL, R.tileR, R.tileL, R.roof, R.glowR, R.glowL]) m.visible = anyT;
  if (anyB) { const flipUV = (mesh) => { const u = mesh.geometry.attributes.uv.array; for (let k = 0; k < RN; k++) { const v = u[k * 4 + 1]; u[k * 4] = v; u[k * 4 + 1] = 0; u[k * 4 + 2] = v; u[k * 4 + 3] = 1; } }; put(R.railR, eR + 0.12, y, eR + 0.12, y + 1.2, 4, 1, -1); put(R.railL, left - 0.12, y, left - 0.12, y + 1.2, 4, 1, 1); flipUV(R.railR); flipUV(R.railL); }
  if (anyT) {   // 터널은 가는 쪽 차로만 지나는 굴 하나(맞은편은 옆 굴)
    const tr = eR + 0.9, tl = eR - lanes * LANE - 0.15, top = y + 5.6; put(R.wallR, tr, y, tr, top, 8, 2, -1); put(R.wallL, tl, y, tl, top, 8, 2, 1); put(R.tileR, tr - 0.03, y, tr - 0.03, y + 2.4, 2.4, 2, -1); put(R.tileL, tl + 0.03, y, tl + 0.03, y + 2.4, 2.4, 2, 1); put(R.roof, tl, top, tr, top, 8, 2); put(R.glowR, tr - 0.05, y + 4.3, tr - 0.05, y + 4.5, 0, 2); put(R.glowL, tl + 0.05, y + 4.3, tl + 0.05, y + 4.5, 0, 2);
  }
  // 가로등(30 m 마다)·가로수(그 사이 10 m·20 m): 땅에 박힌 자리(노선 거리 기준)에 세워요
  const place = (o, s, off, flip, hide) => { const f = (s - s0) / 5, k = Math.floor(f); if (hide || k < 0 || k >= RN - 1) { o.visible = false; return; } const u = f - k, x = pts[k * 2] + (pts[k * 2 + 2] - pts[k * 2]) * u, z = pts[k * 2 + 1] + (pts[k * 2 + 3] - pts[k * 2 + 1]) * u; o.visible = true; o.position.set(x + nx[k] * off, y + up - 0.02, z + nz[k] * off); o.rotation.y = Math.atan2(nx[k], nz[k]) - Math.PI / 2 + (flip ? Math.PI : 0); };
  const jAt = (s, r) => { const k = Math.max(0, Math.min(RN - 1, Math.round((s - s0) / 5))); return (r ? jR : jL)[k] === 1; }, base = Math.ceil(s0 / 30) * 30, st = env.dz != null && env.key.endsWith("|bus") ? s0 + 20 + env.dz : -1e6, atStop = (s, off) => off > 0 && Math.abs(s - st + 1) < 7.5;
  for (let j = 0; j < 10; j++) { const kl = kindAt(base + j * 30); place(R.lamps[j * 2], base + j * 30, eR + 0.55, false, kl === 2 || jAt(base + j * 30, 1) || atStop(base + j * 30, 1)); place(R.lamps[j * 2 + 1], base + j * 30, left - 0.55, true, kl === 2 || jAt(base + j * 30, 0)); for (let q = 0; q < 2; q++) { const s = base + j * 30 + 10 + q * 10, kt = kindAt(s) > 0; place(R.trees[j * 4 + q * 2], s, eR + 2.75, false, kt || jAt(s, 1) || atStop(s, 1)); place(R.trees[j * 4 + q * 2 + 1], s, left - 2.75, false, kt || jAt(s, 0)); } }
  if (traffic) { traffic.userData.x = left + (lanes - 0.5) * LANE; traffic.userData.x2 = lanes > 1 ? left + 0.5 * LANE : traffic.userData.x; traffic.userData.mine = lanes > 1 ? eR - 1.5 * LANE : null; }   // 맞은편 차로 · 내 옆 차로
}
let roadPts = null;   // 가장 최근 앞길 점(맞은편 차·신호등을 길 위에 올려놓을 때 써요)
function roadAt(z) { const p = roadPts; if (!p) return null; let k = 0; for (let i = 0; i < RN - 1; i++) { if (p[i * 2 + 1] >= z && p[i * 2 + 3] <= z) { k = i; break; } k = i; } const dz = p[k * 2 + 3] - p[k * 2 + 1], u = Math.abs(dz) < 1e-3 ? 0 : (z - p[k * 2 + 1]) / dz, tx = p[k * 2 + 2] - p[k * 2], l = Math.hypot(tx, dz) || 1; return { x: p[k * 2] + tx * u, nx: -dz / l, nz: tx / l }; }
const roadX = (off, z) => { const r = roadAt(z); return r ? r.x + r.nx * off : off; };
const roadYaw = (z) => { const r = roadAt(z); return r ? Math.atan2(r.nx, r.nz) - Math.PI / 2 : 0; };
// 신호등과 횡단보도 · 다른 차들 · 정류장
let lightObj = null, traffic = null;
function buildLight() {
  const g = St.signal(5.2); g.children[0].parent.userData.dyn = true; const o = new THREE.Group(); g.position.set(EDGE + 0.55, RY + 0.14, 0); o.add(g); o.userData.lamps = g.userData.lamps; o.userData.cross = [];
  if (P.walker) { const seen = []; for (let k = 0; k < (COARSE ? 4 : 6); k++) { const w = P.walker(o, P.fresh(311 + k * 23, "walk", null, seen)); blobs(w.o, [[0, 0.012, 0, 0.34, 0.34]]); w.o.userData.dyn = true; o.userData.cross.push({ w, dir: k % 2 ? 1 : -1, z: -5.75 + ((k * 7) % 6) * 0.56, late: k * 0.55 + (k % 3) * 0.3, sp: 1.22 + (k % 4) * 0.09, u: 0, k: 0, ph: k * 1.7, on: false, done: false }); } }
  return o;
}
function paintCross(o) {   // 횡단보도와 정지선: 길 너비에 맞춰 다시 그려요
  const n = road?.lanes || 2; if (o.userData.lanes === n) return; o.userData.lanes = n; if (o.userData.paint) { o.userData.paint.removeFromParent(); o.userData.paint.traverse((m) => m.geometry?.dispose()); }
  const wide = 2 * n * LANE, B = new V.Soup(); B.use("m").paint(0xe6e8e6, 0.1); for (let x = 0.35; x < wide - 0.5; x += 1.0) B.box(EDGE - x - 0.5, EDGE - x, RY + 0.006, RY + 0.012, -6.2, -2.4); B.box(EDGE - n * LANE + 0.15, EDGE - 0.2, RY + 0.006, RY + 0.012, 0.6, 1.0); B.box(EDGE - wide + 0.2, EDGE - n * LANE - 0.15, RY + 0.006, RY + 0.012, -9.6, -9.2); const m = B.mesh({ m: V.opaque }); litAll(m, 1); o.add(m); o.userData.paint = m;
}
let crossT = 0;
function walkCross(l, dt) {   // 빨간불이면 사람들이 건너요. 나머지 시간에는 보도 끝에 서서 기다려요
  const U = lightObj.userData, right = EDGE + 0.75, left = EDGE - 2 * (road?.lanes || 2) * LANE - 0.75, go = l.red && l.dz < 92; if (U.id !== l.id) { U.id = l.id; crossT = 0; for (const c of U.cross) { c.u = 0; c.on = c.done = false; c.k = 0; } } crossT = go ? crossT + dt : 0; U.busy = false;
  for (const c of U.cross) {
    if (go && !c.on && !c.done && crossT > c.late) c.on = true; const sp = c.sp * (l.red ? 1 : 1.35); if (c.on) { c.u += (sp * dt) / (right - left); if (c.u >= 1) { c.u = 1; c.on = false; c.done = true; } }
    c.k += ((c.on ? 1 : 0) - c.k) * Math.min(1, dt * 7); if (c.k > 0.02) { c.ph += (6.2832 * sp * dt) / c.w.stride; c.w.step(c.ph, c.k); } else if (c.k !== 0) { c.k = 0; c.w.rest(); }
    const x = c.dir < 0 ? right + (left - right) * c.u : left + (right - left) * c.u, off = Math.min(EDGE - x, x - (left + 0.75)), y = RY + 0.15 - 0.14 * Math.max(0, Math.min(1, off / 0.35 + 0.5)); c.w.o.position.set(x, y, c.z); c.w.o.rotation.y = (c.dir * Math.PI) / 2; if (c.on && x > EDGE - (road?.lanes || 2) * LANE - 0.6 && x < EDGE + 0.3) U.busy = true;
  }
}
function buildTraffic() {
  const g = new THREE.Group(); g.userData.cars = []; const kinds = [0, 1, 2, 3, 5, 7, 6, 4, 8, 9, 10, 11], n = COARSE ? 8 : 12, sh = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvasTex(64, 64, (x) => { const r = x.createRadialGradient(32, 32, 8, 32, 32, 32); r.addColorStop(0, "rgba(0,0,0,.55)"); r.addColorStop(0.6, "rgba(0,0,0,.28)"); r.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = r; x.fillRect(0, 0, 64, 64); }) });
  for (let k = 0; k < n; k++) { const mine = k % 3 === 2, [kd, c] = St.FLEET[kinds[k % kinds.length]], o = St.car(kd, c), s = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 5.4), sh); s.rotation.x = -Math.PI / 2; s.position.y = 0.02; o.add(s); o.userData = { dyn: true, mine, cv: 11, v: mine ? 11 + (k % 4) * 1.4 : 12.5 + (k % 5) * 0.9, lane: k % 2 }; o.position.set(0, RY, mine ? 30 - k * 24 : -46 - k * 27); g.add(o); g.userData.cars.push(o); }
  return g;
}
function moveTraffic(dt) {   // 차들: 앞차와 거리를 두고, 빨간불이면 정지선 앞에 줄지어 서요
  const U = traffic.userData, L = lightObj?.visible && lightObj.userData.red ? lightObj.position.z : null, HALF = 2.5;
  for (const c of U.cars) {
    const D = c.userData, s = D.mine ? -1 : 1; if (D.mine && U.mine == null) { c.visible = false; continue; } c.visible = true; let gap = 1e3;   // s: 가는 쪽(-1 앞으로, 1 맞은편에서 이쪽으로)
    if (L != null) { const stop = D.mine ? L + 1.4 : L - 9.8, g = (stop - c.position.z) * s - HALF; if (g > -1.2) gap = Math.min(gap, g); }
    for (const q of U.cars) { if (q === c || q.userData.mine !== D.mine || (!D.mine && q.userData.lane !== D.lane) || !q.visible) continue; const g = (q.position.z - c.position.z) * s; if (g > 0) gap = Math.min(gap, g - 6.4); }
    const want = Math.min(D.v, Math.sqrt(Math.max(0, 2 * 2.6 * gap))); D.cv += Math.max(-8 * dt, Math.min(2.4 * dt, want - D.cv)); if (gap <= 0.05) D.cv = Math.min(D.cv, 0.2); D.cv = Math.max(0, D.cv);
    c.position.z += (env.moved || 0) + s * D.cv * dt;
    if (D.mine) { if (c.position.z < -210) c.position.z = 40 + D.v * 2; if (c.position.z > 70) { c.position.z = -190; D.cv = D.v; } c.position.x = roadX(U.mine, c.position.z); c.rotation.y = roadYaw(c.position.z); }
    else { if (c.position.z > 28) { c.position.z = Math.min(-200, ...U.cars.filter((q) => !q.userData.mine && q !== c).map((q) => q.position.z - 14)) - Math.random() * 40; D.cv = D.v; } c.position.x = roadX(D.lane ? U.x2 ?? U.x : U.x ?? -4.35, c.position.z); c.rotation.y = roadYaw(c.position.z) + Math.PI; }
  }
}
function buildBusStop(o) {   // 버스 오른쪽(문 쪽) 보도에 서는 쉘터와 사람들
  const say = (x, W, H, at) => { x.fillStyle = "#07090a"; x.fillRect(0, 0, W, H); x.textBaseline = "middle"; x.font = `800 40px ${FN}`; x.fillStyle = "#ffae2b"; x.textAlign = "left"; x.fillText(String(o.ref || "버스"), 18, H / 2 + 2, 130); x.fillStyle = at === 2 ? "#ffae2b" : "#7dffa0"; x.fillText(["곧 도착", "도착", "출발"][at], 160, H / 2 + 2); x.fillStyle = "#ffae2b"; x.textAlign = "right"; x.font = `700 30px ${FN}`; x.fillText(["한 걸음 뒤로", "앞문으로 타요", "다음 차를 타요"][at], W - 16, H / 2 + 2); }, led = canvasTex(512, 96, (x, W, H) => say(x, W, H, 0)); let was = 0;
  const g = new THREE.Group(), y0 = RY + 0.13, s = St.shelter({ name: o.name, next: o.next || "", buses: o.buses || [], ledMap: led }); s.rotation.y = Math.PI / 2; s.position.set(EDGE + 1.55, y0, 2.2); g.add(s);
  P.human(g, EDGE + 2.72, y0 + 0.44, 2.7, -Math.PI / 2, 31, "sit"); P.human(g, EDGE + 2.72, y0 + 0.44, 1.75, -Math.PI / 2, 46, "sit"); P.human(g, EDGE + 1.2, y0, 4.2, -Math.PI / 2 + 0.5, 12, "stand"); P.human(g, EDGE + 1.7, y0, -2.6, -Math.PI / 2 - 0.3, 57, "stand"); bake(g);
  g.userData.walkers = [mover(g, 44, [EDGE + 1.25, y0, -2.6], [EDGE - 0.35, y0 + 0.02, -1.42], "in"), mover(g, 74, [EDGE + 1.4, y0, -3.5], [EDGE - 0.35, y0 + 0.02, -1.42], "in"), mover(g, 71, [EDGE - 0.35, y0 + 0.02, 3.35], [EDGE + 2.2, y0, 8.8], "out"), mover(g, 93, [EDGE - 0.35, y0 + 0.02, 3.35], [EDGE + 1.1, y0, 10.5], "out")];
  g.userData.led = (at) => { if (at === was) return; was = at; say(led.image.getContext("2d"), 512, 96, at); led.needsUpdate = true; };   // 0 오는 중 · 1 서 있어요 · 2 떠났어요
  return g;
}
function fade(obj, a) { obj.visible = a > 0.01; obj.traverse((o) => { const m = o.material; if (!m) return; if (m.userData.o0 === undefined) { m.userData.o0 = m.opacity; m.userData.t0 = m.transparent; } m.opacity = m.userData.o0 * a; m.transparent = a < 0.999 || m.userData.t0; }); }
function killGroup(g) { if (!g) return; scene.remove(g); g.traverse((o) => { o.geometry?.dispose(); o.skeleton?.dispose(); for (const m of [o.material].flat()) if (m && !m.userData.keep) { m.map?.dispose(); m.dispose(); } }); }
const leafM = mat(0xffffff, { vertexColors: true, side: THREE.FrontSide });
function leafy(r, seed = 1, base = 0x4f8a3a) {
  const g = new THREE.SphereGeometry(r, 16, 12), p = g.attributes.position, col = [], top = new THREE.Color(base).offsetHSL(0.01, 0.02, 0.08), low = new THREE.Color(base).offsetHSL(-0.01, 0, -0.12), c = new THREE.Color();
  const h = (x, y, z) => { const v = Math.sin(x * 12.9898 + y * 78.233 + z * 37.719 + seed * 4.13) * 43758.5453; return v - Math.floor(v); };
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + (h(Math.round(x * 50), Math.round(y * 50), Math.round(z * 50)) - 0.5) * 0.18 + Math.sin(x * 3.1 / r + seed) * Math.cos(z * 2.7 / r) * 0.07;
    p.setXYZ(i, x * k, y * k * 0.86, z * k); c.copy(low).lerp(top, Math.min(1, Math.max(0, (y / r + 0.7) / 1.5))); col.push(c.r, c.g, c.b);
  }
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
function tree3(g, x, y, z, seed = 1, h = 3.0) {   // 가로수 한 그루: 줄기 + 가지 두 개 + 잎 뭉치 네다섯 개
  const bark = tree3.bark || (tree3.bark = mat(0x5e4630)), add = (geo, m, px, py, pz) => { const o = new THREE.Mesh(geo, m); o.position.set(x + px, y + py, z + pz); g.add(o); return o; };
  add(new THREE.CylinderGeometry(0.1, 0.15, h, 8), bark, 0, h / 2, 0);
  for (const [a, l] of [[0.6, 1.1], [-0.7, 0.9]]) { const b = add(new THREE.CylinderGeometry(0.05, 0.08, l, 6), bark, Math.sin(a + seed) * 0.25, h - 0.1 + l * 0.35, Math.cos(a + seed) * 0.25); b.rotation.set(Math.cos(a + seed) * 0.6, 0, -Math.sin(a + seed) * 0.6); }
  const lobes = [[1.35, 0, h + 1.15, 0], [1.0, 0.75, h + 0.75, 0.25], [0.95, -0.7, h + 0.85, -0.3], [0.9, 0.1, h + 1.85, 0.2], [0.85, -0.2, h + 0.7, 0.8]];
  lobes.forEach(([r, px, py, pz], k) => add(leafy(r, seed * 7 + k, k % 2 ? 0x3f7a33 : 0x4f8a3a), leafM, px, py, pz));
}
function bake(root) {
  root.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), by = new Map(), gone = [], subs = [];
  const walk = (o) => {
    for (const c of o.children) {
      if (c.userData.tier || c.name === "rep") subs.push(c);
      if (c.userData.dyn || c.userData.tier || c.name === "rep" || c.name === "side") continue;   // 따로 다루는 것
      if (c.isMesh && !c.isSkinnedMesh && !c.isInstancedMesh && !Array.isArray(c.material)) { if (!by.has(c.material)) by.set(c.material, []); by.get(c.material).push(c); gone.push(c); }
      walk(c);
    }
  };
  walk(root);
  for (const [m, list] of by) {
    if (list.length < 2) { gone.splice(gone.indexOf(list[0]), 1); continue; }
    const geos = list.map((c) => { const g = c.geometry.clone(); g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, c.matrixWorld)); for (const k of Object.keys(g.attributes)) if (k !== "position" && k !== "normal" && k !== "uv" && !((k === "color" || k === "aGl") && m.vertexColors)) g.deleteAttribute(k); return g; });   // 꼭짓점 색을 쓰는 재질(나뭇잎)은 색을 남겨요
    const merged = mergeGeometries(geos, false); geos.forEach((g) => g.dispose());
    if (merged) root.add(new THREE.Mesh(merged, m)); else list.forEach((c) => gone.splice(gone.indexOf(c), 1));
  }
  gone.forEach((c) => c.removeFromParent());
  subs.forEach((c) => bake(c));   // 묶음 안에서도 합쳐요
  return root;
}
const far = (parent) => { let g = parent.children.find((c) => c.userData.tier === "far"); if (!g) { g = new THREE.Group(); g.userData.tier = "far"; parent.add(g); } return g; };
// ── 지상 선로: 자갈·콘크리트 침목·레일, 전차선 기둥과 선, 울타리와 덤불, 선로 옆 동네 ──
let track = null, isRail = false;
/** 자기부상열차·월미바다열차: 자갈길이 아니라 높은 콘크리트 다리 위를 달려요(다리 밖은 진짜 지도가 보여요) */
function buildGuide(id) {
  const G = new THREE.Group(), g = new THREE.Group(), B = new V.Soup(), two = id === "maglev", cx = two ? -1.9 : 0, hw = two ? 4.3 : 2.3; g.name = "rep"; G.add(g); B.use("m");
  for (let k = 0; k < 32; k++) { const z1 = 80 - k * 10, z0 = z1 - 10; if (two) { for (const tx of [0, -3.8]) { B.paint(0xb9b8b2, 0.06).box(tx - 0.72, tx + 0.72, -3.1, -2.36, z0, z1, "FBD"); B.paint(0x6d747a, 0.75).box(tx - 0.98, tx + 0.98, -2.36, -2.27, z0, z1, "FB"); B.paint(0x3c4247, 0.4); for (let j = 0; j < 8; j++) B.box(tx - 0.98, tx + 0.98, -2.44, -2.36, z0 + j * 1.25 + 0.5, z0 + j * 1.25 + 0.62, "T"); B.paint(0xc5cacd, 0.95); for (const r of [-0.92, 0.92]) B.box(tx + r - 0.07, tx + r + 0.07, -2.27, -2.245, z0, z1, "FBD"); } B.paint(0xa9a8a2, 0.06); for (let j = 0; j < 2; j++) B.box(cx - hw, cx + hw, -3.5, -3.1, z0 + j * 5 + 2, z0 + j * 5 + 2.7); B.paint(0x82898e, 0.4); for (let j = 0; j < 20; j++) B.box(cx - 0.45, cx + 0.45, -2.42, -2.39, z0 + j * 0.5, z0 + j * 0.5 + 0.38, "D"); }
    else { B.paint(0xb9b8b2, 0.06).box(-0.42, 0.42, -3.3, -2.34, z0, z1, "FBD"); B.paint(0xc5cacd, 0.95).box(-0.075, 0.075, -2.34, -2.25, z0, z1, "FBD"); B.paint(0x7d858b, 0.7); for (const r of [-1.02, 1.02]) { B.box(r - 0.09, r + 0.09, -2.62, -2.44, z0, z1, "FB"); for (let j = 0; j < 4; j++) B.box(Math.min(r, r * 0.4), Math.max(r, r * 0.4), -2.74, -2.62, z0 + j * 2.5 + 1, z0 + j * 2.5 + 1.16); } }
    for (const s of [-1, 1]) { const x = cx + s * hw; if (two) { B.paint(0xc3c2bc, 0.06).box(Math.min(x, x - s * 0.22), Math.max(x, x - s * 0.22), -3.5, -2.0, z0, z1, "FBD"); } else { B.paint(0x9aa2a7, 0.4).box(Math.min(x, x - s * 0.7), Math.max(x, x - s * 0.7), -2.86, -2.80, z0, z1, "FB"); } B.paint(two ? 0x9aa2a7 : 0x3f86c2, 0.7); for (const h of two ? [-1.68, -1.40] : [-2.35, -1.98]) B.box(x - s * 0.11 - 0.022, x - s * 0.11 + 0.022, h, h + 0.045, z0, z1, "FB"); for (let j = 0; j < 5; j++) B.box(x - s * 0.11 - 0.025, x - s * 0.11 + 0.025, two ? -2.0 : -2.8, two ? -1.36 : -1.94, z0 + j * 2 + 1, z0 + j * 2 + 1.05); } }
  g.add(B.mesh({ m: V.opaque })); const e = new THREE.Group(); e.name = "rep"; const f = new THREE.Group(); f.name = "rep"; G.add(e, f); G.userData = { rep: g, deco: e, town: f }; return G;
}
function buildTrack(four = false, bare = false) {   // four: 네 줄 선로(경인선 동인천부터), bare: 창밖 풍경이 따로 있어 들판·동네는 안 그려요
  const G = new THREE.Group(), g = new THREE.Group(), deco = new THREE.Group(), town = new THREE.Group(), w4 = four ? 3.8 : 0, cx = -1.9 - w4, TX = four ? [0, -3.8, -7.6, -11.4] : [0, -3.8]; g.name = "rep"; deco.name = "rep"; town.name = "rep"; G.add(g, deco, town);
  const grav = new THREE.MeshLambertMaterial({ map: repTex(512, 512, (x, W, H) => { x.fillStyle = "#7d776e"; x.fillRect(0, 0, W, H); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 5200; i++) { const v = r(); x.fillStyle = v < 0.3 ? "#5d5850" : v < 0.65 ? "#948d82" : v < 0.9 ? "#aaa397" : "#6c5a48"; x.beginPath(); const a = r() * W, b = r() * H, q = 2.4 + r() * 4; x.moveTo(a + q, b); for (let k = 1; k < 5; k++) x.lineTo(a + Math.cos(k * 1.25) * q * (0.7 + r() * 0.4), b + Math.sin(k * 1.25) * q * (0.7 + r() * 0.4)); x.fill(); } }) }), grass = new THREE.MeshLambertMaterial({ color: 0x86a062 });
  { const B = new V.Soup(), L0 = -240, L1 = 80; for (let k = 0; k < 32; k++) { const z1 = L1 - k * 10, z0 = z1 - 10; B.use("gv"); B.quad([cx - 4.1 - w4, -2.50, z1], [cx + 4.1 + w4, -2.50, z1], [cx + 4.1 + w4, -2.50, z0], [cx - 4.1 - w4, -2.50, z0], [0, 0, 3.4, 4]); for (const s of [-1, 1]) B.quad(...(s > 0 ? [[cx + 4.1 + w4, -2.50, z1], [cx + 5.2 + w4, -2.86, z1], [cx + 5.2 + w4, -2.86, z0], [cx + 4.1 + w4, -2.50, z0]] : [[cx - 5.2 - w4, -2.86, z1], [cx - 4.1 - w4, -2.50, z1], [cx - 4.1 - w4, -2.50, z0], [cx - 5.2 - w4, -2.86, z0]]), [0, 0, 0.5, 4]); B.use("m"); for (const tx of TX) { B.paint(0xb3b2ac, 0.05); for (let j = 0; j < 16; j++) { const z = z0 + 0.3125 + j * 0.625; B.box(tx - 1.2, tx + 1.2, -2.52, -2.43, z - 0.13, z + 0.13, "D"); } B.paint(0x7a5640, 0.15); for (const r of [-0.72, 0.72]) { B.box(tx + r - 0.06, tx + r + 0.06, -2.43, -2.405, z0, z1, "FBD"); B.box(tx + r - 0.018, tx + r + 0.018, -2.405, RT - 0.03, z0, z1, "FBTD"); B.paint(0xc6cbce, 0.95).box(tx + r - 0.036, tx + r + 0.036, RT - 0.04, RT, z0, z1, "FBD").paint(0x7a5640, 0.15); } } } void L0; g.add(B.mesh({ m: V.opaque, gv: grav })); }
  if (!bare) for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.PlaneGeometry(8, 400), grass); o.rotation.x = -Math.PI / 2; o.position.set(cx + s * 9.1, -2.87, -80); o.name = "side"; G.add(o); }
  { const B = new V.Soup(); B.use("m"); for (let z = 80; z > -240; z -= 40) { const zp = z - 20; B.paint(0x8b949a, 0.4); for (const s of [-1, 1]) { const x = cx + s * (4.65 + w4); B.cyl("y", [x, 0.55, zp], 0.12, 6.9, 12, 0.09); B.paint(0xb9bab6, 0.05).cyl("y", [x, -2.75, zp], 0.26, 0.4, 12).paint(0x8b949a, 0.4); } B.box(cx - 4.65 - w4, cx + 4.65 + w4, 3.62, 3.72, zp - 0.05, zp + 0.05); for (let q = four ? -8 : -4; q <= (four ? 8 : 4); q++) B.tube([[cx + q * 1.03, 3.67, zp], [cx + q * 1.03 + 0.5, 3.98, zp]], 0.018, 4).tube([[cx + q * 1.03 + 0.5, 3.98, zp], [cx + q * 1.03 + 1.03, 3.67, zp]], 0.018, 4); B.box(cx - 4.5 - w4, cx + 4.9 + w4, 3.96, 4.02, zp - 0.03, zp + 0.03); for (const tx of TX) { B.paint(0x7a3f2c, 0.6); for (let q = 0; q < 4; q++) B.cyl("y", [tx, 3.50 - q * 0.055, zp], 0.055, 0.03, 10); B.paint(0x8b949a, 0.4).cyl("y", [tx, 3.36, zp], 0.02, 0.2, 6); }
      for (let q = 0; q < 10; q++) for (const s of [-1, 1]) { const x = cx + s * (6.0 + w4), zz = z - q * 4; B.paint(0x4e6a58, 0.2).box(x - 0.03, x + 0.03, -2.86, -1.42, zz - 0.03, zz + 0.03, "D"); if (q % 2 === 0) for (const h of [-1.50, -2.05, -2.60]) B.box(x - 0.012, x + 0.012, h, h + 0.03, zz - 8, zz, "FB"); } }
    B.paint(0x23272a, 0.3); for (const tx of TX) for (let z = 80; z > -240; z -= 40) { const P2 = [], N = 8; for (let k = 0; k <= N; k++) P2.push([tx, 3.24 - 0.0 + 0.10 * (Math.abs(k - N / 2) / (N / 2)) ** 2 - 0.05, z + 20 - (k * 40) / N]); B.tube(P2.map(([a, b, c]) => [a, b, c]), 0.010, 4); B.tube([[tx, 3.0, z + 20], [tx, 3.0, z - 20]], 0.010, 4); for (let k = 1; k < N; k++) B.tube([[tx, 3.0, z + 20 - (k * 40) / N], [tx, P2[k][1], z + 20 - (k * 40) / N]], 0.005, 3); }
    deco.add(B.mesh({ m: V.opaque })); const bs = [St.tree(21, 1.9, 0x4f8a3a), St.tree(22, 2.4, 0x5c9a45), St.tree(23, 1.6, 0x437a33)]; if (!bare) for (let z = 80; z > -240; z -= 40) for (const s of [-1, 1]) [[4, 0], [13, 1], [19, 2], [27, 0], [34, 1]].forEach(([dz, m], k) => { const b = bs[m].clone(); b.position.set(cx + s * (7.2 + (k % 2) * 1.5), -3.2, z - dz - (s > 0 ? 2 : 0)); b.rotation.y = k * 1.7; deco.add(b); }); bake(deco); }
  if (bare) { G.userData = { rep: g, deco, town, four }; return G; }
  // 선로 옆 동네: 창문 있는 낮은 건물들이 160 m 마다 되풀이돼요(울타리 바깥, 선로에서 14 m 넘게 떨어져서)
  const face = (wall, win, bal) => new THREE.MeshLambertMaterial({ map: repTex(256, 256, (x, W, H) => { x.fillStyle = wall; x.fillRect(0, 0, W, H); noise(x, W, H, 1400, 0.35, 2); for (let b = 0; b < 2; b++) for (let a = 0; a < 3; a++) { const X = 16 + a * 80, Y = 18 + b * 128; x.fillStyle = "rgba(30,36,42,.35)"; x.fillRect(X - 4, Y - 4, 58, 82); const q = x.createLinearGradient(0, Y, 0, Y + 74); q.addColorStop(0, win[0]); q.addColorStop(1, win[1]); x.fillStyle = q; x.fillRect(X, Y, 50, 74); x.fillStyle = "rgba(240,244,246,.85)"; x.fillRect(X + 24, Y, 3, 74); x.fillRect(X, Y + 40, 50, 3); if (bal) { x.fillStyle = bal; x.fillRect(X - 6, Y + 60, 62, 20); } } x.fillStyle = "rgba(0,0,0,.14)"; x.fillRect(0, 122, W, 5); x.fillRect(0, 250, W, 6); }) });
  const faces = [face("#d9d2c4", ["#9fc0d4", "#4f7088"]), face("#c9b7a2", ["#8fb0c4", "#46657a"], "#b39f88"), face("#b9c1c8", ["#8fb8d0", "#3f6078"]), face("#e3ddd0", ["#a5c4d6", "#5c7f95"], "#cfc6b4"), face("#b06a4f", ["#8aa8b8", "#44606f"])], roofM = new THREE.MeshLambertMaterial({ color: 0x6b7178 }), Bt = new V.Soup();
  const plan = [[4, 14, 8, 15], [24, 12, 12, 19], [44, 16, 7, 16], [66, 10, 14, 21], [84, 15, 9, 15], [106, 12, 11, 18], [124, 14, 7, 17], [144, 11, 13, 20]];   // [z, 길이, 높이, 선로에서 떨어진 거리]
  for (let rp = 0; rp < 3; rp++) plan.forEach(([dz, len, , off], k) => { for (const s of [-1, 1]) { const kk = (k + (s > 0 ? 3 : 0)) % plan.length, h = plan[kk][2], z1 = 80 - rp * 160 - dz, z0 = z1 - len, x0 = cx + s * (off + 0.5), x1 = cx + s * (off + 9.5), y0 = -2.9, a = Math.min(x0, x1), b = Math.max(x0, x1), u = len / 7.2, v = h / 6.4; Bt.use("f" + ((k + rp + (s > 0 ? 2 : 0)) % 5)); Bt.quad([a, y0, z0], [a, y0, z1], [a, y0 + h, z1], [a, y0 + h, z0], [0, 0, u, v]); Bt.quad([b, y0, z1], [b, y0, z0], [b, y0 + h, z0], [b, y0 + h, z1], [0, 0, u, v]); Bt.quad([a, y0, z1], [b, y0, z1], [b, y0 + h, z1], [a, y0 + h, z1], [0, 0, 1.25, v]); Bt.quad([b, y0, z0], [a, y0, z0], [a, y0 + h, z0], [b, y0 + h, z0], [0, 0, 1.25, v]); Bt.use("m").paint(0x767c82, 0.1).box(a - 0.15, b + 0.15, y0 + h, y0 + h + 0.35, z0 - 0.15, z1 + 0.15, "D"); if (k % 2) Bt.paint(0x9aa1a6, 0.2).rbox(a + 1.5, a + 3.4, y0 + h + 0.35, y0 + h + 1.9, z0 + 2, z0 + 4.4, 0.1); else Bt.paint(0x3f74b5, 0.4).cyl("y", [b - 2.2, y0 + h + 1.1, z1 - 3], 0.8, 1.5, 14); } });
  town.add(Bt.mesh({ m: V.opaque, f0: faces[0], f1: faces[1], f2: faces[2], f3: faces[3], f4: faces[4] })); void roofM; G.userData = { rep: g, deco, town }; return G;
}

// ── 품질: 느린 기기에서는 해상도와 멀리 있는 사람을 줄여요 ──
const DPR = [1, 1.5, 2], Q = { level: 2, t: 0, n: 0, last: 0 };
function startQuality() { const weak = (navigator.hardwareConcurrency || 8) <= 4 || (navigator.deviceMemory || 8) <= 4, phone = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent); Q.level = weak && phone ? 0 : weak || phone ? 1 : 2; Q.t = Q.n = 0; Q.last = performance.now(); applyQuality(); }
function applyQuality() { renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, DPR[Q.level])); for (const root of [cabin, platform]) root?.traverse((o) => { if (o.userData.tier === "far") o.visible = Q.level > 0; }); }
function watchQuality() {   // 1.5초쯤마다: 한 장 그리는 데 평균 34 ms(초당 30장 밑)를 넘으면 한 단계 낮춰요. 창이 가려져 멈춘 때(200 ms↑)는 세지 않아요.
  const now = performance.now(), d = now - Q.last; Q.last = now; if (d > 200) { Q.t = Q.n = 0; return; }
  Q.t += d; Q.n++; if (Q.n >= 90) { if (Q.t / Q.n > 34 && Q.level > 0) { Q.level--; applyQuality(); } Q.t = Q.n = 0; }
}
let sunL = null, hemiL = null, skyS = null, heading = 0;
/** 오늘의 하늘(sky.js)을 창밖의 빛과 차 안에 드는 햇빛에 옮겨요 */
let warmOut = false;   // 창밖을 우리가 그릴 때: 햇빛은 따뜻하고 세게, 그늘은 푸르게(하늘빛)
function followSky(s = pinSky || window.IncheonSky?.now()) { if (!sunL) return; skyS = s || null; St.applySky(s, { hemi: hemiL, sun: sunL, base: warmOut ? [1.8, 2.1] : [1.7, 1.5], keepDir: true }); hemiL.groundColor.setHex(warmOut ? 0x85807f : 0x8c8479); if (warmOut) { hemiL.color.lerp(new THREE.Color(0xc9d6ff), .45 * (1 - (s?.night || 0))); sunL.color.lerp(new THREE.Color(0xffe2b4), .5 * (1 - (s?.night || 0))); } dome?.set(s); setSun(heading); }
window.IncheonSky?.on((s) => { if (cabin && !pinSky) followSky(s); });
let pinSky = null, film = null;   // 첫 인트로(arrival.js): 정해 둔 하늘, 영화처럼 움직이는 카메라
function ensure(host) {
  if (renderer) { if (canvas.parentNode !== host) host.prepend(canvas); return; }
  canvas = document.createElement("canvas"); canvas.className = "ride-cabin"; host.prepend(canvas);
  renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true }); renderer.setClearColor(0x000000, 0); renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2)); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;
  scene = new THREE.Scene(); scene.add(hemiL = new THREE.HemisphereLight(0xffffff, 0x8c8479, 1.7)); sunL = new THREE.DirectionalLight(0xfff4de, 1.5); sunL.position.set(0.5, 0.75, -0.4); scene.add(sunL);
  camera = new THREE.PerspectiveCamera(60, 1, 0.05, 340); camera.rotation.order = "YXZ";
}
function size() { const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1; if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) renderer.setSize(w, h, false); camera.aspect = w / h; }
function setSun(deg) { if (!sunL) return; heading = deg; const s = skyS, a = (((s ? s.az : 208) - deg) * Math.PI) / 180, el = s ? (Math.max(9, Math.min(62, s.night > 0.6 ? 40 : s.alt)) * Math.PI) / 180 : 0.72; const x = Math.sin(a) * Math.cos(el), z = -Math.cos(a) * Math.cos(el), y = Math.sin(el); LUX.uSun.value.set(x, y, z, s ? s.sunK * (1 - s.night) : 1); sunL.position.set(x, y, z); }   // 해는 남서쪽 하늘에 — 차가 돌면 햇빛도 따라 돌아요

// ── 차 안 차리기: 모형 + 손님 ──
const FLOOR = -1.3, ZF = -2.6;   // 열차: 바닥 높이, 맨 앞
const hash = (s) => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };   // 노선·역·열차 번호마다 다른 손님
// 발밑·의자 밑 그늘: 바닥에 살짝 뜬 둥근 그림자 판. 사람과 의자가 바닥에 붙어 보여요
let blobM = null; const blobMat = () => (blobM ||= new THREE.MeshBasicMaterial({ userData: { keep: true }, map: canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 2, 32, 32, 32); g.addColorStop(0, "rgba(0,0,0,.62)"); g.addColorStop(0.45, "rgba(0,0,0,.34)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); }), transparent: true, depthWrite: false, fog: false }));
function blobs(root, list) {   // list: [x, y, z, 가로, 세로]
  if (!list.length) return; const P = [], U = [], I = []; for (const [x, y, z, w, d] of list) { const k = P.length / 3; P.push(x - w, y, z + d, x + w, y, z + d, x + w, y, z - d, x - w, y, z - d); U.push(0, 0, 1, 0, 1, 1, 0, 1); I.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); const m = new THREE.Mesh(g, blobMat()); m.renderOrder = 1; m.userData.dyn = true; root.add(m);
}
function crowd(root, model, dx, dy, dz, o) {   // 자리마다 손님을 앉혀요. 가까운 사람은 자세히, 먼 사람은 가볍게. 칸마다 한 덩어리로 합쳐요
  const by = new Map(), at = (k, tier) => { const id = k + tier; if (!by.has(id)) { const g = new THREE.Group(); if (tier) g.userData.tier = "far"; root.add(g); by.set(id, g); } return by.get(id); }, seats = [], seen = (seats.seen = []), shade = []; let n = o.seed || 0;
  const sat = P.sitters(model.seats, o.fill ?? 6, n, (s) => !(o.hold?.near(s) || o.empty?.(s.x + dx, s.z + dz) || (o.bus && !o.out && s.x > 0 && s.z < 3) || ((s.car || 0) > 2 && Math.round(s.z * 3) % 2)));   // 버스 앞문 바로 뒷자리는 비워 둬요(문 앞에 선 내 눈을 가리지 않게)
  for (const s of model.seats) {
    const z = s.z, car = s.car || 0, busy = sat.has(s), near = z < (o.hi ?? 9); seats.push({ x: s.x + dx, z: s.z + dz, free: !busy }); n = (n * 5 + 7) % 23; const fy = BUS_LIFT(o, s.z) + 0.007; if (!o.out && car < 3) shade.push([s.x, fy, s.z, 0.34, 0.36]); if (!busy) continue; if (!o.out && car < 3) shade.push([s.x + Math.sin(s.yaw) * 0.41, fy + 0.001, s.z + Math.cos(s.yaw) * 0.41, 0.25, 0.25]); let body = null; if (s.prio === 2) body = ["si_knees", "si_shirt", "si_lap"][n % 3];
    P.human(at(car, car > 1 ? "far" : ""), s.x, s.y, s.z, s.yaw, P.fresh(Math.abs(Math.round(z * 7 + s.x * 13)) + n * 3 + (o.seed || 0), "sit", body, seen), "sit", { low: near ? 0 : z < (o.hi ?? 9) + 12 ? 1 : 2, body });
  }
  seats.near = []; seats.up = []; for (const [k, s] of model.stands.entries()) { const car = s.car || 0; if (car > 2 || (k * 7 + (o.seed || 0)) % 5 > (o.stand ?? 0) || s.z < 3 || o.empty) continue; const hi = s.z <= (o.hi ?? 9), g = hi ? new THREE.Group() : at(car, car > 1 ? "far" : ""); if (hi) { g.userData.dyn = true; root.add(g); }   // 가까이 선 사람은 따로 두어, 내가 그 자리로 걸어가면 잠깐 비켜 줘요
    const q = P.human(g, s.x, BUS_LIFT(o, s.z), s.z, s.yaw, P.fresh(k * 11 + 3 + (o.seed || 0), s.hold ? "hold" : "stand", s.body, seen), s.hold ? "hold" : "stand", { low: hi ? 0 : s.z < (o.hi ?? 9) + 12 ? 1 : 2, body: s.body, grab: s.hold }); seats.up.push({ x: q.position.x, z: q.position.z }); if (hi) seats.near.push({ o: g, x: q.position.x + dx, z: q.position.z + dz }); if (!o.out) shade.push([q.position.x, BUS_LIFT(o, s.z) + 0.009, q.position.z, 0.36, 0.36]); }
  blobs(root, shade);
  for (const g of by.values()) { bake(g); } void dy; return seats;
}
// ── 타고 내리는 손님(transit-riders.js): 차 안의 사람과 승강장의 사람이 같은 사람이에요 ──
const makeRiders = (g, m, hold, seats, bus, seed) => { try { return Rd.makeRiders({ P, root: g, model: m, R: hold, seats, ups: seats.up, bus, low: COARSE, DX: bus ? V.BUS.W : 1.44, SY: 0.13, FL: bus ? (z) => V.BUS.FL + V.BUS.lift(z) : () => 0, seed, lit: (W) => litAll(W, 0), shade: () => { const q = new THREE.Group(); blobs(q, [[0, 0.012, 0, 0.26, 0.26]]); return q; } }); } catch (e) { console.warn("타고 내리는 손님", e); return null; } };
function portOf(leaving) {   // 창밖에 선 역·정류장을 손님들에게 알려 줘요: 어느 문으로 내리고, 승강장의 누가 타는지
  const u = platform.userData, D = ride.riders; u.port = true; u.come = [];
  if (!isRail) {
    const L = u.walkers || [], y0 = RY + 0.13, DF = (V.BUS.DF[0] + V.BUS.DF[1]) / 2, DM = (V.BUS.DM[0] + V.BUS.DM[1]) / 2, outs = L.filter((w) => w.kind === "out"); for (const w of outs) L.splice(L.indexOf(w), 1);   // 안에서 아무도 안 나왔는데 문에서 사람이 생기지 않게
    const old = outs.slice(); D.arrive({ sd: 1, outs: [DM], max: leaving ? 0 : 2, give(W) { const e = old.shift(); if (!e) { W.o.removeFromParent(); return; } const p = W.o.position, from = [p.x - 0.5, y0, p.z - 2.3]; e.o.removeFromParent(); e.o.traverse((q) => q.skeleton?.dispose()); platform.add(W.o); litAll(P.plainWalk(W), 1); L.push({ ...W, from, to: e.to, kind: "out", t: 0.001, ph: W.a, turn: Math.atan2(e.to[0] - from[0], e.to[2] - from[2]) }); } });
    for (const w of L.filter((q) => q.kind === "in")) { w.turn = Math.atan2(w.to[0] - w.from[0], w.to[2] - w.from[2]); u.come.push({ w, D: DF, stay: () => { w.stay = true; }, up: () => w.t >= 0.97, take: () => { L.splice(L.indexOf(w), 1); return w; } }); }
    return;
  }
  const v = u.view; if (!v || u.far) return; const nav = v.nav, s = u.s, E = nav.edge[s], xOf = (z) => u.xd - u.trav * (z - 2.5), n = window.IncheonCabin.doorsN(), doors = []; for (let k = 1; k < Math.min(n, 5); k++) { const z = 2.5 + 5 * k, x = xOf(z); if (nav.doors.some((q) => Math.abs(q - x) < 0.15)) doors.push(z); }
  const A = v.alight[s] || [], spare = []; for (const w of A) { w.mine = true; spare.push(w); } const far = spare.filter((w) => Math.abs(w.pts[0][0] - u.xd) > 24); for (const w of far) { w.mine = false; }   // 가까운 문에서는 차 안에서 걸어 나온 사람만 내려요
  const give = spare.filter((w) => w.mine), one = [...give, ...far, ...(v.boarders[s] || [])][0]; if (!doors.length) return;
  D.arrive({ sd: u.side, outs: doors, max: leaving || !one ? 0 : 2, give(W, z) {
    const x = xOf(z), w = give.sort((a, b) => Math.abs(b.pts[0][0] - x) - Math.abs(a.pts[0][0] - x)).pop() || far.pop(); if (!w) { W.o.removeFromParent(); return; }
    const old = w.m, home = old.o.parent, M = old.ms?.map((m) => m?.material) || [], p = new THREE.Vector3(); W.o.getWorldPosition(p); home.worldToLocal(p); old.o.removeFromParent(); old.o.traverse((q) => q.skeleton?.dispose()); P.plainWalk(W); W.ms.forEach((m, i) => { if (m) m.material = M[i] || M.find(Boolean) || m.material; }); home.add(W.o);
    w.m = W; w.given = true; w.pts = [[p.x, nav.Yp, p.z], [x + (w.pts[1][0] - w.pts[0][0]) * 0.2, nav.Yp, w.pts[1][2]], ...w.pts.slice(2)]; W.o.rotation.set(0, E.n > 0 ? Math.PI : 0, 0); v.go(w); w.ph = W.a; w.k = 0.8; w.ry = E.n > 0 ? Math.PI : 0; } });
  const B = (v.boarders[s] || []).slice().sort((a, b) => Math.abs(a.pts.at(-1)[0] - u.xd) - Math.abs(b.pts.at(-1)[0] - u.xd)); const stay = (w) => { const L = v.boarders[s], k = L.indexOf(w); if (k >= 0) L.splice(k, 1); v.go(w, true); };   // 차 안에 길이 막혔으면 다음 열차를 기다려요(문 앞에서 사라지지 않게)
  const gates = D.gates(doors); for (const w of B) { const near = Math.abs(w.pts.at(-1)[0] - u.xd) < 24, z = u.come.length < 2 ? gates[u.come.length] ?? null : null; if (z == null) { if (near) stay(w); continue; } const dx = xOf(z) - w.pts.at(-1)[0]; w.pts = w.pts.map((p) => [p[0] + dx, p[1], p[2]]); v.go(w, true); u.come.push({ w, D: z, stay: () => stay(w), up: () => !w.on && w.i >= w.pts.length - 1, take: () => v.drop(w).m }); }
}
function ridersTick(dt, op) {   // op: 문이 열린 만큼
  const D = ride?.riders; if (!D) return; const u = platform?.userData, here = u && env.dz != null && (isRail ? u.view : u.walkers);
  if (here && !u.port && !(outside && introT < introLen)) portOf(Boolean(env.leaving)); if (!here && D.plan()) D.depart();
  const gone = (c) => u.come.splice(u.come.indexOf(c), 1);
  if (here && u.come) for (const c of u.come.slice()) {   // 문이 열리면 앉을 자리를 정하고 타요. 자리가 없거나 내가 길을 막고 있으면, 그리고 못 탄 사람은 다음 차를 기다려요
    if (!c.seat) { if (op > 0.45 && !(c.seat = D.want(isRail ? u.side : 1, c.D))) { gone(c); c.stay(); } }
    else if (c.up()) { gone(c); D.board(c.take(), c.seat, c.D, isRail ? u.side : 1); }
    else if (env.dz < -1.5 && !(isRail && c.w.on && !c.w.hold)) { gone(c); D.back(c.seat); c.stay(); }
  }
  if (here && env.dz < -1 && D.plan()) D.depart();
  const left = !here || env.dz < -0.5 ? 99 : env.dz < 0.3 ? 0 : (2 * env.dz) / Math.max(0.5, SW.v); D.tick(dt, { left, open: op, want: Boolean(env.openWant), eye: isRail ? [eye.x, eye.z - ZF] : [eye.x + 0.5, eye.z + 2.3] });
}
const BUS_LIFT = (o, z) => (o.bus ? V.BUS.FL + V.BUS.lift(z) : 0);
function killCity() { cityN++; city?.dispose(); city = null; geo = null; if (rail) { if (pass?.parent === rail.root) { killGroup(pass); pass = null; } rail.dispose(); rail = null; } dome?.dispose(); dome = null; LUX.uHz.value.y = 0; warmOut = false; if (camera) { camera.far = 340; camera.near = 0.05; } LUX.uFade.value.set(270, 335, 420); }
function dispose() { if (!cabin) return; killGroup(cabin); cabin = null; ride = null; }

// ── 창밖의 역: transit-station.js 가 지은 진짜 그 역(승강장·기둥·벽·안내판·스크린도어)을 열차 옆에 돌려 세워요 ──
function placeView(st) {   // st: transit.js 가 준 역 { cfg, dir, express }
  const Sx = window.IncheonStation; if (!st.cfg || !Sx?.view) return null; let v, C; try { v = Sx.view(C = st.cfg()); } catch (e) { console.warn("창밖 역:", e); return null; }
  const nav = v.nav, s = (st.dir > 0) === Boolean(C.flip) ? 1 : -1, E = (st.express && nav.edgeX[s]) || nav.edge[s], head = nav.p.a === "head", trav = head && st.leaving ? -E.dir : E.dir, D = nav.doors, xd = trav > 0 ? D.at(-1) : D[0], th = (trav * Math.PI) / 2, side = trav > 0 ? -E.n : E.n;
  // 역의 x(달리는 쪽)가 화면의 -z 가 되게 돌리고, 승강장 가장자리와 열차 문을 맞춰요
  const g = new THREE.Group(), R = new THREE.Group(); g.add(R); R.add(v.root); R.rotation.y = th; const c = Math.cos(th), sn = Math.sin(th), px = xd * c + E.tz * sn, pz = -xd * sn + E.tz * c; R.position.set(-px, FLOOR - nav.Yp, ZF + 2.5 - pz);
  const zOf = (x) => ZF + 2.5 + (trav > 0 ? xd - x : x - xd), za = zOf(nav.PX0), zb = zOf(nav.PX1); g.userData = { view: v, s, far: E === nav.edgeX[s], side, R, xd, trav: trav > 0 ? 1 : -1, clip: [Math.min(za, zb) - 0.2, Math.max(za, zb) + 0.2], inv: new THREE.Matrix4() }; v.start?.(s); return g;
}
const viewTick = (dt, open) => { const u = platform?.userData; if (!u?.view) return; u.R.updateWorldMatrix(true, false); u.view.uS.copy(u.R.matrixWorld).invert(); u.view.door(u.s, u.far, open); u.view.tick(dt, u.s, open); };

// 미리 지은 역을 조금씩 그래픽 장치에 올려요: 그림은 한 번에 세 장, 모형은 여덟 개씩 화면 구석 한 점에 그려 봐요(처음 보일 때 멈칫하지 않게)
let warmCam = null; function warm() {
  if (!prep || (!prep.maps.length && !prep.meshes.length)) return; for (let k = 0; k < 3 && prep.maps.length; k++) renderer.initTexture(prep.maps.pop()); if (prep.maps.length || !prep.meshes.length) return;
  if (!warmCam) { warmCam = new THREE.PerspectiveCamera(60, 1, 0.1, 500); warmCam.layers.set(6); scene.traverse((o) => { if (o.isLight) o.layers.enable(6); }); }
  const some = prep.meshes.splice(0, 8), w = canvas.width / renderer.getPixelRatio(), h = canvas.height / renderer.getPixelRatio(), wasVis = prep.g.visible; prep.g.visible = true; for (const [o] of some) { o.layers.set(6); o.frustumCulled = false; }
  renderer.setScissorTest(true); renderer.setScissor(0, 0, 1, 1); renderer.setViewport(0, 0, 1, 1); renderer.render(scene, warmCam); renderer.setScissorTest(false); renderer.setViewport(0, 0, w, h); for (const [o] of some) o.layers.set(31); prep.g.visible = wasVis;
}
// 역 모형이 양옆으로 어디까지인지(바닥 높이의 꼭짓점으로) 재요: 그 너머의 건너편 선로와 동네는 잘라 내지 않고 그대로 이어서 보여요
function stationSpan() {
  let L = 1e4, R = -1e4; if (isRail && platform?.userData.clip) { platform.updateMatrixWorld(true); L = -1.9; R = 1.9; platform.traverse((o) => { if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh) return; const p = o.geometry.attributes.position, a = p?.array, n = p?.itemSize, e = o.matrixWorld.elements; if (!a || p.isInterleavedBufferAttribute) return; for (let i = 0; i < a.length; i += n) { const y = e[1] * a[i] + e[5] * a[i + 1] + e[9] * a[i + 2] + e[13]; if (y < -3.3 || y > -1.3) continue; const x = e[0] * a[i] + e[4] * a[i + 1] + e[8] * a[i + 2] + e[12]; if (x < L) L = x; else if (x > R) R = x; } }); L = Math.max(-20, L); R = Math.min(20, R); }
  LUX.uScn.value.set(L, R);
}
// ── 창밖 풍경(transit-scenery.js)과 마주 오는 열차 ──
const clampN = (v, a, b) => Math.max(a, Math.min(b, v));
let scn = null, pass = null, passAt = 14, passZ = 0, rail = null, dome = null, cab = false;   // rail: 진짜 자리의 철길(transit-rail.js) · dome: 구름 하늘(transit-sky.js) · cab: 맨 앞 전망으로 보는 중
const wantFour = () => ride?.id === "line1" && (env.sl ?? 0) > 1960;
function scenery(ua, speed, dt) {
  const four = track?.userData.four, on = isRail && !rail && ua < 0.6 && env.sl != null && Sc?.hasScenery(ride?.id); if (!on) { if (scn) scn.group.visible = false; if (pass) pass.visible = false; return; }
  if (!scn) { scn = Sc.makeScenery(ride.id, (g) => litAll(g, 5)); scene.add(scn.group); } scn.group.visible = true; const w4 = four ? 7.6 : 0; scn.update(env.sl, env.dir || 1, -9.1 - w4, 5.3, Q.level ? 330 : 240, dt, LUX.uClip.value, LUX.uScn.value);
  // 마주 오는 열차: 한동안 달리면 옆 선로로 휙 지나가요
  passAt -= dt * (speed > 0.3 ? 1 : 0); if (passAt < 0 && Math.abs(env.dz ?? 999) > 60) { if (!pass) { try { const o = ride.o || {}, m = V.makeTrain({ id: ride.id, color: ride.color, cars: 4, view: "out", names: o.names, now: 0, dest: o.names?.[0] || "", num: 100, near: 0 }); pass = new THREE.Group(); m.group.rotation.y = Math.PI; m.group.position.y = FLOOR; pass.add(m.group); litAll(pass, 3); scene.add(pass); } catch (e) { console.warn("마주 오는 열차", e); passAt = 1e9; } } if (pass) { passZ = -420; passAt = 38 + Math.random() * 30; pass.userData.rung = false; } }
  if (pass) { const rv = 21 + (env.moved || 0) / Math.max(0.004, dt); if (!pass.userData.rung && -passZ / rv < 0.95) { pass.userData.rung = true; env.passHit = { side: -1, sec: clampN(80 / rv, 0.9, 5), cars: 4 }; } if (passZ < 160) passZ += rv * dt; pass.position.set(-3.8, 0, passZ); pass.visible = passZ > -330 && passZ < 150; }
}
// 진짜 철길 위를 달려요: 자리를 선로에 맞추고, 마주 오는 열차는 옆 줄을 따라 지나가요(굽은 데와 역에서는 나타나지 않아요)
function railTick(speed, dt) {
  const q = rail.snap(geo.P, env.dir || 1); rail.update(q, env.dir || 1); city.update(q.ll, geo.s, q.h, dt); dome.mesh.rotation.y = q.h;
  passAt -= dt * (speed > 0.3 ? 1 : 0); if (passAt < 0 && Math.abs(env.dz ?? 999) > 90 && rail.bend(q.s + 200 * env.dir) < .3) { if (!pass) { try { const o = ride.o || {}, m = V.makeTrain({ id: ride.id, color: ride.color, cars: 1, view: "out", names: o.names, now: 0, dest: o.names?.[env.dir > 0 ? 0 : o.names.length - 1] || "", num: 100, near: 0 }), L = V.CARS_L(ride.id); pass = new THREE.Group(); for (let k = 0; k < 8; k++) { const g = new THREE.Group(), c = k ? m.group.clone() : m.group; c.rotation.y = Math.PI; c.position.set(0, FLOOR, 0); g.userData.d = k * L; g.add(c); pass.add(g); } litAll(pass, 5); rail.root.add(pass); } catch (e) { console.warn("마주 오는 열차", e); passAt = 1e9; } } if (pass) { passZ = 700; passAt = 34 + Math.random() * 30; pass.userData.rung = false; } }
  if (pass) { const rv = 19 + (env.moved || 0) / Math.max(0.004, dt); if (!pass.userData.rung && passZ / rv < 0.95) { pass.userData.rung = true; if (pass.visible) env.passHit = { side: Math.sign(pass.children[0].position.x) || 1, sec: clampN(160 / rv, 0.9, 7), cars: 8 }; } if (passZ > -260) passZ -= rv * dt; pass.visible = passZ > -240 && passZ < 690; if (pass.visible) for (const g of pass.children) { const w = rail.lane(q, passZ + g.userData.d, env.dir || 1); g.visible = w.ok; g.position.set(w.x, 0, w.z); g.rotation.y = Math.PI - w.h; } }
}
let prep = null; const stKey = (s) => s.name + "|" + (s.leaving ? "L" : "") + (s.bus ? "|bus" : ""), dropPlatform = () => { platform?.userData.view?.free?.(); killGroup(platform); platform = null; }, dropPrep = (keep) => { if (prep && prep.g !== keep) { prep.g.userData.view?.free?.(); killGroup(prep.g); } prep = null; };
// 쏠림: 빨라지고 느려지는 만큼 손잡이가 진자처럼 기울었다가 돌아와요(출렁임이 남아요)
const SW = { v: 0, a: 0, x: 0, z: 0, vx: 0, vz: 0, t: 0, n: 0 };
function swing(dt, shake) {
  const d = Math.min(0.05, Math.max(0.001, dt)), v = (env.moved || 0) / Math.max(0.004, dt), v0 = SW.v; SW.v += (v - SW.v) * Math.min(1, dt * 5); SW.a += ((SW.v - v0) / Math.max(0.004, dt) - SW.a) * Math.min(1, dt * 6); const want = Math.max(-0.22, Math.min(0.22, SW.a * 0.075)), W = 30, C = 2.6;   // 차는 -z 로 달리니, 빨라지면 손잡이는 +z 로 뒤처져요
  SW.n = (SW.n + dt * 0.37) % 1000; const jolt = Math.sin(SW.n * 7.3) * Math.sin(SW.n * 3.1) * 0.05 * shake; SW.vz += ((want - SW.z) * W - SW.vz * C) * d; SW.z += SW.vz * d; SW.vx += ((jolt - SW.x) * W - SW.vx * C) * d; SW.x += SW.vx * d; SW.t = (SW.t + dt) % 1000; LUX.uSwy.value.set(SW.x, SW.z, SW.t, 0.006 + 0.026 * Math.min(1, shake));
}
let outside = null, introT = 0, introLen = 0, introAt = 0;
window.IncheonCabin = {
  kit: { THREE, mat, box, canvasTex, sign, human: P.human, mover: (parent, seed, from) => { const w = P.walker(parent, P.fresh(seed, "walk", null, (parent.userData.seen ||= []))); w.o.position.set(...from); return w; }, bake, tree3, P, V, St },   // 역 안 걷기(transit-station.js)가 빌려 쓰는 도구
  /** style: "bus" 또는 열차. o: { id 노선, dest 행선지, names 역 이름들, now, goal, ref·stops 버스 번호와 정류장 } */
  show(host, style, color, name = "", cars = 1, intro = true, o = {}) {   // intro: 차가 들어오는 겉모습부터 보여 줄지(역·정류장에서 걸어서 탔으면 건너뛰어요)
    eye.x = eye.y = eye.z = 0; env.cars = cars; infoCol = "#" + new THREE.Color(color).getHexString(); ensure(host); dispose(); killGroup(outside); outside = null; dropPlatform(); dropPrep(); env.key = ""; env.dz = null;
    isRail = style !== "bus"; killGroup(track); track = null; if (scn) { scene.remove(scn.group); scn.dispose(); scn = null; } killGroup(pass); pass = null; passAt = 14; env.sl = null; cabin = new THREE.Group(); const B = V.BUS; lcdTex = blankTex(1080, 321); ledTex = isRail ? null : blankTex(768, 128); drawInfo();
    if (isRail) {
      const m = V.makeTrain({ id: o.id, color, cars, view: "in", lcd: lcdTex, names: o.names, now: o.now, goal: o.goal, stops: o.stops, riders: hash(`${o.id}|${o.now}|${o.num}`), open: (k) => k < (o.id === "incheon2" ? 6 : V.LINES[o.id]?.mini ? 4 : 11) }), g = m.group; g.position.set(0, FLOOR, ZF); cabin.add(g); const hold = o.empty || !P.plainWalk ? null : Rd.reserve(m.seats, { n: COARSE ? 2 : 4, m: COARSE ? 2 : 3, seed: hash(`${o.id}|${o.now}|${o.num}`) % 97, z0: 4, z1: 20 }), seats = crowd(g, m, 0, FLOOR, ZF, { hold, seed: hash(`${o.id}|${o.now}|${o.num}`) % 389, hi: COARSE ? 6 : 10, fill: o.fill ?? (V.LINES[o.id]?.mini ? 4 : 6), empty: o.empty }); for (const f of o.empty ? [] : m.front || []) { const d = new THREE.Group(); d.userData.dyn = true; P.human(d, f.x, 0, f.z, f.yaw, P.fresh(f.seed, "stand", f.body, seats.seen), "stand", { body: f.body }); blobs(d, [[f.x, 0.009, f.z, 0.32, 0.32]]); g.add(d); seats.near.push({ o: d, x: f.x, z: f.z + ZF }); seats.up.push({ x: f.x, z: f.z }); } if (m.pilot) { const d = new THREE.Group(); P.human(d, m.pilot.x, m.pilot.y, m.pilot.z, m.pilot.yaw, hash(o.num) % 50, "sit", { body: "pilot" }); g.add(d); } ride = { kind: "rail", id: o.id, o, color, model: m, seats, CL: m.CL }; if (hold) ride.riders = makeRiders(g, m, hold, seats, false, hash(`${o.id}|${o.num}`) % 211); const nd = V.needleOf(); if (nd) { nd.root.userData.dyn = true; g.add(nd.root); ride.needle = nd.hand; }
      LUX.uStrap.value = FLOOR + V.STRAP; LUX.uCab.value.set(0, V.XW, FLOOR, FLOOR + V.HC); LUX.uTube.value.set(0.665, 0.066); LUX.uCabZ.value.set(ZF, 400); LUX.uWin.value.set(FLOOR + 0.86, FLOOR + 1.66, 5, 0);
    } else {
      const m = V.makeBus({ color, ref: o.ref || name, dest: o.dest || "", stops: o.stops, view: "in", lcd: lcdTex, led: ledTex }), g = m.group; g.position.set(-0.5, RY, -2.3); cabin.add(g); const hold = o.empty || !P.plainWalk ? null : Rd.reserve(m.seats, { n: COARSE ? 1 : 3, m: 2, seed: hash(`${name}|${o.dest}|${o.now ?? ""}`) % 97, z0: 3.2, z1: 8.2, bus: true }), seats = crowd(g, m, -0.5, RY, -2.3, { hold, seed: hash(`${name}|${o.dest}|${o.now ?? ""}`) % 389, hi: COARSE ? 5 : 8, bus: true, stand: 2 }); { const d = new THREE.Group(); P.human(d, m.driver.x, m.driver.y, m.driver.z, m.driver.yaw, 7, "sit", { drive: true }); g.add(d); } ride = { kind: "bus", model: m, seats }; if (hold) ride.riders = makeRiders(g, m, hold, seats, true, hash(name) % 211);
      LUX.uStrap.value = RY + 2.265; LUX.uCab.value.set(-0.5, B.W - 0.055, RY + B.FL, RY + B.HC); LUX.uTube.value.set(0, 0.075); LUX.uCabZ.value.set(-2.3, -2.3 + B.L); LUX.uWin.value.set(RY + 1.12, RY + 2.36, 1.45, 1);
    }
    litAll(cabin, 0); scene.add(cabin); startQuality(); followSky();
    introLen = intro ? 3.2 : 0; introT = 0; introAt = performance.now(); canvas.hidden = false; env.snap = true; env.open = intro ? 0 : 1;   // 걸어서 탔으면 문은 아직 열려 있어요
   
    if (intro) { const m = isRail ? V.makeTrain({ id: o.id, color, cars: Math.min(cars, 4), view: "out", names: o.names, now: o.now, dest: o.dest || name, num: o.num, near: 0 }) : V.makeBus({ color, ref: o.ref || name, dest: o.dest || "", stops: o.stops, view: "out" }); outside = new THREE.Group(); outside.add(m.group); crowd(m.group, m, 0, 0, 0, { seed: 5, hi: isRail ? 0 : 6, bus: !isRail, out: true }); if (!isRail) P.human(m.group, m.driver.x, m.driver.y, m.driver.z, m.driver.yaw, 7, "sit", { drive: true }); outside.visible = false; litAll(outside, 3); scene.add(outside); }
    killGroup(traffic); traffic = null; killGroup(road?.g); road = null; if (!isRail) { traffic = litAll(buildTraffic(), 1); scene.add(traffic); road = buildRoad(); litAll(road.g, 1); scene.add(road.g); }
  },
  /** 지금 노선의 몇 m 자리인지, 어느 쪽으로 가는지 — 창밖 풍경을 고르는 데 써요 */
  setLine(sl, dir) { env.sl = sl; env.dir = dir; },
  /** 지도 자료로 창밖 동네를 세워요. o: transit-city.js 의 makeCity 참고(높이와 길 너비는 여기서 채워요) */
  setCity(o) { killCity(); if (!cabin) return; const my = ++cityN;
    if (o.mode === "rail") {   // 1호선: 진짜 선로 자리와 담, 국토교통부 건물 자료(원도심), 구름 하늘
      Promise.all([import(`./transit-rail.js${VQ}`), import(`./transit-city.js${VQ}`), import(`./transit-sky.js${VQ}`)]).then(async ([Rl, C, Sk]) => { const r = await Rl.makeRail({ lit: litAll }); if (my !== cityN || !cabin) return r.dispose(); rail = r; const dir = o.dir, J = r.data, memo = new Map(), snapAt = (s) => { const k = Math.round(s); if (!memo.has(k)) memo.set(k, r.snap(o.trackAt(k), dir)); return memo.get(k); }, B = []; for (let i = 0; i < J.b.length; i += 8) B.push({ at: r.toLL(J.b[i], J.b[i + 1]), w: J.b[i + 2], d: J.b[i + 3], h: J.b[i + 4], yaw: J.b[i + 5], ty: J.b[i + 6], col: J.b[i + 7] });
        city = C.makeCity({ ...o, kit: r.kit(), h: 2.92, holes: [], trackAt: (s) => snapAt(s).ll, gAt: (s) => r.g(snapAt(s).s), wide: (s) => { const w = r.wide(snapAt(s).s); return dir > 0 ? w : [w[1], w[0]]; }, over: { hull: J.hull.map(([x, z]) => r.toLL(x, z)), b: B }, loadMark: o.loadMark && ((id) => o.loadMark(id, renderer)), lit: litAll, EDGE, LANE, WALK, y: RY }); scene.add(city.root, r.root); cabin.traverse((q) => { if (q.isMesh && !q.renderOrder && ![q.material].flat().some((m) => m.transparent)) q.renderOrder = -200; });   // 차 안(가까이 가리는 것)을 먼저 그리면 뒤의 풍경은 보이는 만큼만 셈해요
        dome = Sk.makeSky(St.SKYU); scene.add(dome.mesh); camera.near = 0.07; camera.far = 4200; LUX.uFade.value.set(3000, 4100, 2600); LUX.uHz.value.set(620, .93); warmOut = true; followSky(); if (track) { killGroup(track); track = null; } if (scn) { scene.remove(scn.group); scn.dispose(); scn = null; } }).catch((e) => console.warn("창밖 철길", e)); return; } import(`./transit-city.js${VQ}`).then((C) => { if (my !== cityN || !cabin) return; city = C.makeCity({ ...o, loadMark: o.loadMark && ((id) => o.loadMark(id, renderer)), lit: litAll, EDGE, LANE, WALK, y: RY }); scene.add(city.root); camera.near = 0.07; if (o.mode === "guide") { camera.far = 4200; LUX.uFade.value.set(3000, 4100, 2600); } else { camera.far = 2400; LUX.uFade.value.set(1500, 2300, 900); } }).catch((e) => console.warn("창밖 동네", e)); },
  setGeo(P, s, h) { geo = { P, s, h }; }, city: () => city, ownWorld: () => Boolean(city?.ready() && city.root.visible), rail: () => rail, setCab(v) { cab = Boolean(v); }, cab: () => cab,   // 창밖을 통째로 우리가 그리는 중인가요(그동안 지도는 쉬어도 돼요)
 
  /** 첫 인트로가 빌려 쓰는 무대: 장면에 인물을 세우고(stage), 카메라를 직접 움직이고(film), 하늘을 정해요(sky) */
  stage: () => ({ scene, camera, renderer, canvas, FLOOR, ZF, THREE, LUX, V, litAll, cabin, sun: sunL, hemi: hemiL, sunDir: () => LUX.uSun.value, rail: () => rail, dome: () => dome, ride }), film(f) { film = f; }, sky(s) { pinSky = s; if (cabin) followSky(); },
  hide() { film = null; pinSky = null; killCity(); if (scn) { scene.remove(scn.group); scn.dispose(); scn = null; } killGroup(pass); pass = null; killGroup(road?.g); road = null; killGroup(lightObj); lightObj = null; killGroup(traffic); traffic = null; killGroup(tunnel); dropPlatform(); dropPrep(); killGroup(track); tunnel = track = null; env = { under: 0, want: 0, dz: null, key: "", run: 0 }; if (renderer) renderer.setClearColor(0x000000, 0); if (canvas) canvas.hidden = true; killGroup(outside); outside = null; dispose(); },
  introLeft: () => Math.max(0, introLen - introT),
  covered: () => env.under > 0.995,   // 지도가 완전히 가려졌나요(지하) — 그동안은 지도를 덜 움직여도 돼요
  quality: () => Q.level, draws: () => renderer?.info.render.calls, tris: () => renderer?.info.render.triangles,
  doorsN: () => (V.LINES[ride?.id]?.mini && ride.id !== "incheon2" ? 4 : ride?.id === "incheon2" ? 6 : 11),   // 열리는 문의 수(앞에서부터): 승강장 길이만큼
  carLen: () => ride?.CL || 20, side: () => (isRail ? platform?.userData.side ?? env.side ?? 1 : 1),   // 한 칸 길이 · 문이 열리는 쪽(+1 오른쪽, -1 왼쪽)
  setSun,
  passHit() { const h = env.passHit; env.passHit = null; return h; },   // 옆 선로의 열차가 막 내 옆에 닿으려 할 때 한 번: { side, sec, cars } — 지나가는 소리를 맞춰 내요
  /** 다음에 설 역에서 문이 열리는 쪽(+1 오른쪽, -1 왼쪽, 0 아직 모름): 안내 방송이 눈앞의 승강장과 어긋나지 않게 */
  sideFor: (n) => (env.key === `${n}|` && platform ? platform.userData.side : prep?.key === `${n}|` ? prep.g.userData.side : 0) || 0,
  setRoad(pts, s0, lanes, tunnels, bridges) { if (!cabin) return; roadPts = pts; updateRoad(pts, s0, lanes, tunnels, bridges); },
  setEye(x, y, z) { eye.x = x; eye.y = y + (ride?.kind === "bus" ? V.BUS.lift(z + 2.3) : 0); eye.z = z; },   // 버스 뒤쪽은 바닥이 두 단 높아요
  seats: () => ride?.seats || [],   // 앉을 자리 [{ x, z, free }] — 눈(eye)과 같은 좌표
  setLight(l) { if (!cabin) return;   // 앞의 신호등: { dz: 남은 거리, red, yellow } 또는 null
    if (!l || l.dz > 150 || l.dz < -9) { if (lightObj) lightObj.visible = false; return; }
    if (!lightObj) { lightObj = litAll(buildLight(), 1); scene.add(lightObj); }
    paintCross(lightObj); lightObj.userData.red = l.red; lightObj.userData.l = l;
    lightObj.visible = true; lightObj.position.set(roadX(0, -l.dz), 0, -l.dz); lightObj.rotation.y = roadYaw(-l.dz); lightObj.userData.lamps.forEach((m, k) => m.material.color.setHex((l.yellow ? k === 1 : l.red ? k === 0 : k === 3) ? m.userData.c : 0x23282c));
  },
  crossing: () => Boolean(lightObj?.visible && lightObj.userData.busy),   // 내 차로를 아직 건너는 사람이 있나요
  setInfo(big, small, mid) { infoText = [big || "", small || "", mid || ""]; infoPage = 0; infoAt = performance.now(); drawInfo(); },
  setBell(on) { V.live.bell?.color.setRGB(on ? 3 : 0.42, on ? 0.5 : 0.03, on ? 0.2 : 0.02); },
  /** 다음에 설 역을 미리 지어 둬요(달리는 동안 멈칫하지 않게) */
  // 지하 여부와 가까운 역: under(0|1), moved(이번에 달린 거리 m), station({ dz: 앞으로 남은 거리 m, name, prev, next, color, cfg(), dir } 또는 null)
  setEnv(under, moved, station, open = false) { if (!cabin) return;   // 아직 차를 안 그렸으면(먼저 불려 온 경우) 아무것도 안 해요
    env.openWant = open ? 1 : 0; env.want = under ? 1 : 0; env.run = (env.run + moved) % 40; if (env.snap) { env.under = env.want; env.snap = false; }   // 타는 곳이 지하면 처음부터 지하로
    env.moved = moved; env.leaving = station?.leaving; env.stOpen = Boolean(station && (station.open || station.bus));
    if (station) { const key = stKey(station); if (key !== env.key && (station.bus || window.IncheonStation?.view)) { dropPlatform(); if (prep?.key === key) { platform = prep.g; for (const [o, c] of prep.all) { o.layers.set(0); o.frustumCulled = c; } } else platform = station.bus ? litAll(buildBusStop(station), 1) : placeView(station) || new THREE.Group(); dropPrep(platform); scene.add(platform); applyQuality(); env.key = key; env.side = platform.userData.side ?? 1; stationSpan(); } env.dz = station.dz; }
    else { env.dz = null; if (platform && isRail) { dropPlatform(); env.key = ""; } }   // 멀어진 역은 치워서 기억 공간을 비워요
  },
  /** 다음에 설 역을 미리 지어 둬요(열차가 서 있을 때 불러요 — 달리는 동안 멈칫하지 않게). 그림은 몇 장씩 나눠 그래픽 장치에 올려요 */
  prepare(station) { if (!cabin || !isRail || !window.IncheonStation?.view) return; const key = stKey(station); if (key === env.key || prep?.key === key) return; dropPrep(); const g = placeView(station); if (!g) return; const maps = new Set(); g.traverse((o) => { for (const m of [o.material].flat()) for (const k of ["map", "emissiveMap"]) if (m?.[k]) maps.add(m[k]); }); const meshes = []; g.traverse((o) => { if (o.isMesh) { meshes.push([o, o.frustumCulled]); o.layers.set(31); } }); scene.add(g); prep = { key, g, maps: [...maps], all: meshes, meshes: meshes.slice() }; },
  placed: () => Boolean(platform && env.key),   // 창밖 역이 섰는지(문이 열리는 쪽을 알 수 있는지)
  /** 문 위 노선도에서 '지금 역'을 옮겨요 */
  setNow(i) { const o = ride?.o; if (!o?.names || i < 0 || o.now === i) return; o.now = i; drawInfo(); const m0 = ride.model.maps?.sm, m = CL[0].get(m0) || m0; if (!m) return; const old = m.map; m.map = V.stripMap(ride.color, o.names, i, o.goal, o.stops); old?.dispose(); },
  // lookYaw·lookDown: 고개를 돌린 각도(도). fov: 지도와 같은 세로 시야각(도). speed: 덜컹거림 세기(0~1)
  frame(dt, lookYaw, lookDown, fov, speed) { if (!cabin || !ride) return;
    size(); if (introT >= introLen) watchQuality(); else Q.last = performance.now(); const intro = outside && introT < introLen;
    if (Math.abs(camera.fov - fov) > 0.01) camera.fov = fov; camera.updateProjectionMatrix();
    // 지하로 들어가고 나올 때: 바탕(지도 가림)과 터널이 천천히 나타나고 사라져요
    env.under += (env.want - env.under) * Math.min(1, dt * 2.5); const ua = env.under < 0.01 ? 0 : env.under > 0.99 ? 1 : env.under;
    if (ua > 0 && !tunnel) { tunnel = litAll(buildTunnel(), 2); scene.add(tunnel); }
    renderer.setClearColor(0x07080a, ua); scene.fog = ua > 0.5 ? (scene.userData.fog ||= new THREE.Fog(0x07080a, 40, 210)) : null;
    env.open = (env.open || 0) + ((env.openWant || 0) - (env.open || 0)) * Math.min(1, dt * 3.4); if (Math.abs((env.openWant || 0) - env.open) < 0.004) env.open = env.openWant || 0; warm();   // 문이 스르르 열리고 닫혀요
    const sd = isRail ? env.side || 1 : 1, od = isRail ? Math.max(0, env.open * 1.25 - 0.25) : env.open; for (const l of ride.model.leaves) { const k = l.side === sd ? od : 0; l.o.position.z = l.dir * (isRail ? 0.62 : 0.50) * k; if (!isRail) l.o.position.x = 0.07 * Math.min(1, k * 5); }
    if (tunnel) { fade(tunnel, ua); tunnel.children[0].position.z = env.run; }
    if (isRail && ua < 0.99 && !track && !rail) { const guide = V.LINES[ride?.id]?.mini && ride.id !== "incheon2"; track = litAll(guide ? buildGuide(ride.id) : buildTrack(wantFour(), Boolean(Sc?.hasScenery(ride?.id))), 4); scene.add(track); }   // 지상 구간: 선로와 전차선·울타리가 지나가요
    if (track && isRail && track.userData.four !== undefined && track.userData.four !== wantFour() && (speed < 0.02 || ua > 0.9)) { killGroup(track); track = null; }   // 동인천에서 선로가 두 줄 ↔ 네 줄로 바뀌어요(서 있을 때)
    scenery(ua, speed, dt); if (city) { city.root.visible = ua < 0.6 && !(intro && isRail); if (geo && city.root.visible) { if (rail) railTick(speed, dt); else city.update(geo.P, geo.s, geo.h, dt); } if (rail) { rail.root.visible = city.root.visible; dome.mesh.visible = ua < 0.98; } }
    const showSt = platform && env.dz != null && Math.abs(env.dz) < (rail ? 245 : 175) && (isRail ? ua > 0.5 || env.stOpen : true);
    if (track) { fade(track, 1 - ua); if (track.visible) { track.userData.rep.position.z = track.userData.deco.position.z = env.run; track.userData.town.position.z = track.userData.off = ((track.userData.off || 0) + (env.moved || 0)) % 160; track.userData.deco.visible = !(showSt && Math.abs(env.dz) < 150); } }
    if (platform) { platform.visible = Boolean(showSt); if (showSt) { platform.position.z = -env.dz; if (!isRail && roadPts) { platform.position.x = roadX(0, -env.dz); platform.rotation.y = roadYaw(-env.dz); } const c = platform.userData.clip; if (c) LUX.uClip.value.set(c[0] - env.dz, c[1] - env.dz); } if (!showSt || !platform.userData.clip) LUX.uClip.value.set(1e4, -1e4); } else LUX.uClip.value.set(1e4, -1e4);
    if (showSt) { const op = intro ? 0 : env.open; if (isRail) viewTick(dt, op); else { moveWalkers(platform.userData.walkers, op, dt); platform.userData.led?.(Math.abs(env.dz) < 1.5 && (intro || (env.moved || 0) < 0.02) ? 1 : env.dz < 0 ? 2 : 0); } }   // 차가 들어와 선 다음에 문이 열려요
    if (road) road.g.visible = !intro || true; if (lightObj?.visible && lightObj.userData.l) walkCross(lightObj.userData.l, dt); if (traffic) { moveTraffic(dt); traffic.visible = ua < 0.5 && !intro; }
    if (intro && isRail && platform?.userData.clip) {   // 역에서 탈 때: 승강장에 서서 스크린도어 너머로 들어오는 열차를 봐요
      introT = (performance.now() - introAt) / 1000; const u = Math.min(1, introT / introLen), e = 1 - (1 - u) * (1 - u); cabin.visible = false; outside.visible = true; platform.visible = true; platform.position.z = 0; LUX.uClip.value.set(...platform.userData.clip);
      outside.rotation.y = 0; outside.position.set(0, FLOOR, ZF + 95 * (1 - e)); camera.position.set(sd * 4.2, 0.15, -1.5); camera.rotation.set(-0.03, sd > 0 ? 2.62 : -2.62, 0); renderer.render(scene, camera); if (introT >= introLen) { outside.visible = false; cabin.visible = true; } return;
    }
    if (intro) {   // 타기 전: 정류장으로 들어오는 차를 앞에서 비스듬히 봐요
      introT = (performance.now() - introAt) / 1000; const u = Math.min(1, introT / introLen), e = 1 - (1 - u) * (1 - u); cabin.visible = false; outside.visible = true;
      if (isRail) { outside.position.set(0.4, -2.0, -34 + e * 20); outside.rotation.y = Math.PI + 0.5 - e * 0.2; camera.position.set(0, 0, 0); camera.rotation.set(-0.06, 0, 0); } else { outside.position.set(-0.5, RY, -34 * (1 - e) - 7.5); outside.rotation.y = Math.PI; camera.position.set(EDGE + 1.0, 0.05, -1.0); camera.rotation.set(-0.05, 0.28 + 0.12 * e, 0); outside.position.x = -LANE - 0.5; } renderer.render(scene, camera); if (introT >= introLen) { outside.visible = false; cabin.visible = true; } return;
    }
    ridersTick(dt, env.open);
    for (const n of ride.seats.near || []) n.o.visible = Math.hypot(n.x - eye.x, n.z - eye.z) > 0.42;
    P.sharpen(cabin, camera.position);
    St.SKYU.uTm.value = (performance.now() / 1000) % 3600; LUX.uCave.value = ua; LUX.uRun.value = env.run; if (ride.needle) { const a = Math.PI * (1.2 - 1.4 * Math.min(1, speed * 0.72)); ride.needle.rotation.z += (a - ride.needle.rotation.z) * Math.min(1, dt * 5); }
    swing(dt, speed); if (isRail && infoText[2] && performance.now() - infoAt > 6000) { infoPage ^= 1; infoAt = performance.now(); drawInfo(); }
    swayT += dt * (4 + speed * 9);
    camera.position.set(eye.x + Math.sin(swayT * 0.7) * 0.006 * speed, eye.y + Math.sin(swayT) * 0.012 * speed, eye.z);   // eye: 열차 안을 걸어 다닐 때 눈의 자리
    camera.rotation.set((-lookDown * Math.PI) / 180, (-lookYaw * Math.PI) / 180, Math.sin(swayT * 0.5) * 0.004 * speed); const fr = cab && isRail && ua < 0.6; cabin.visible = !fr; if (fr) { camera.position.set(Math.sin(swayT * 0.7) * 0.006 * speed, 0.12 + Math.sin(swayT) * 0.01 * speed, ZF - 1.1); camera.rotation.x = (-(lookDown - 4) * Math.PI) / 180; } if (!film?.(camera, dt)) renderer.render(scene, camera);   // film 이 참을 돌려주면 그림까지 직접 그린 거예요
  },
};
