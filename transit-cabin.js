// INCHEON GO! — 타 보기의 차 안(버스·전철 실내)
// 3D 지도 위에 투명한 그림판을 한 장 더 얹고, 그 위에 실내(창틀·좌석·손잡이·운전석)를 그려요.
// 창문은 뚫려 있어서 그 너머로 지도(바깥 풍경)가 보여요. transit.js 가 타 보기를 시작할 때 불러와요.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
CanvasRenderingContext2D.prototype.roundRect ||= function (x, y, w, h) { this.rect(x, y, w, h); };   // 옛 아이폰·아이패드에는 둥근 네모 그리기가 없어요

let renderer = null, scene = null, camera = null, cabin = null, canvas = null, swayT = 0;
const eye = { x: 0, y: 0, z: 0 };
const mat = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide, ...o });
// ── 실내 조명: 천장의 긴 등 두 줄이 바닥·기둥·의자에 비치고, 의자 밑과 구석은 어두워져요. 터널 벽에는 등마다 빛 웅덩이가 생겨요.
// 진짜 조명을 여러 개 두는 대신 재질마다 계산 몇 줄만 더해서 휴대폰에서도 가벼워요. (상자 밖 — 승강장·거리 — 은 그대로)
const LUX = { uCab: { value: new THREE.Vector4(0, 1.48, -1.3, 1) }, uCabZ: { value: new THREE.Vector2(-2.7, 200) }, uTube: { value: 0.5 }, uCave: { value: 0 }, uRun: { value: 0 } };
const LUX_HEAD = "uniform vec4 uCab; uniform vec2 uCabZ; uniform float uTube, uCave, uRun, uGloss, uKind; varying vec3 vLux;\n";
const LUX_BODY = `
  { vec3 nw = inverseTransformDirection(normal, viewMatrix), vw = normalize(cameraPosition - vLux);
    float inX = step(abs(vLux.x - uCab.x), uCab.y + .12), inside = inX * step(uCab.z - .08, vLux.y) * step(vLux.y, uCab.w + .1) * step(uCabZ.x, vLux.z) * step(vLux.z, uCabZ.y);
    if (uKind < .5 && inside > .5) {
      vec3 r = reflect(-vw, nw); float e = 0., g = 0.; vec2 rn = r.xy / max(.001, length(r.xy));
      for (int i = 0; i < 2; i++) { vec2 d = vec2(uCab.x + (i == 0 ? -uTube : uTube) - vLux.x, uCab.w - .02 - vLux.y); float l = length(d); vec2 dn = d / max(.02, l); e += max(dot(nw.xy, dn), 0.) / (.42 + l); g += pow(max(dot(rn, dn), 0.), mix(12., 90., uGloss)) * length(r.xy); }
      float h = (vLux.y - uCab.z) / (uCab.w - uCab.z), ao = mix(.46, 1., smoothstep(0., .38, h)) * mix(.80, 1., smoothstep(0., .34, uCab.y - abs(vLux.x - uCab.x))), f = pow(clamp(1. - dot(nw, vw), 0., 1.), 4.);
      outgoingLight = outgoingLight * mix(.76, .50, uCave) * ao + diffuseColor.rgb * e * mix(.34, .50, uCave) * mix(1., ao, .5) + vec3(1., .985, .95) * g * uGloss * (.16 + f * .5);
      if (diffuseColor.a < .5) { float s = g * .22 + f * mix(.10, .20, uCave); outgoingLight += vec3(.9, .95, 1.) * s; diffuseColor.a = min(.85, diffuseColor.a + s * .8); }
    } else if (uKind > .5) {   // 터널: 10 m 마다 있는 벽등
      float dz = mod(vLux.z - uRun + 5., 10.) - 5., sd = vLux.x > -1.9 ? 1. : -1.; vec3 lp = vec3(-1.9 + sd * uKind, .9, vLux.z - dz), d = lp - vLux; float l2 = dot(d, d), nd = max(dot(nw, normalize(d)), 0.);
      outgoingLight = outgoingLight * .42 + diffuseColor.rgb * vec3(1., .80, .52) * (nd * 3.4 + .6) / (.45 + l2 * .42) * 2.3;
    } }
`;
function luxOn(m, kind = 0) {
  if (!m?.isMeshLambertMaterial || m.userData.lux) return m; m.userData.lux = true; const gl = { value: m.userData.gloss ?? 0.12 };
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, LUX, { uGloss: gl, uKind: { value: kind } }); s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vLux;").replace("#include <project_vertex>", "#include <project_vertex>\nvLux = (modelMatrix * vec4(transformed, 1.)).xyz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\n" + LUX_HEAD).replace("#include <opaque_fragment>", LUX_BODY + "#include <opaque_fragment>"); };
  m.customProgramCacheKey = () => "lux"; m.needsUpdate = true; return m;
}
const luxAll = (root, kind) => { root.traverse((o) => { if (o.isMesh) (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => luxOn(m, kind)); }); return root; };
const shiny = (M, list) => { for (const k in list) if (M[k]) M[k].userData.gloss = list[k]; return M; };
function box(g, w, h, d, x, y, z, m) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); g.add(b); return b; }
function pole(g, x, y0, y1, z, m, r = 0.022) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, y1 - y0, 8), m); c.position.set(x, (y0 + y1) / 2, z); g.add(c); return c; }
function bar(g, x, y, z0, z1, m, r = 0.02) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, z1 - z0, 8), m); c.rotation.x = Math.PI / 2; c.position.set(x, y, (z0 + z1) / 2); g.add(c); return c; }

// 옆벽: 아래 띠 + 위 띠 + 창 사이 기둥 (창은 비워 둬요)
function sideWall(g, x, z0, z1, floor, ceil, winLo, winHi, pitch, M, stripe, gaps = []) {   // gaps: 문 자리 [z시작, z끝] — 벽을 비워 둬요
  const cuts = [z0, ...gaps.flat(), z1];
  for (let k = 0; k < cuts.length; k += 2) {
    const a = cuts[k], b = cuts[k + 1], len = b - a, mid = (a + b) / 2; if (len < 0.05) continue;
    box(g, 0.08, winLo - floor, len, x, (floor + winLo) / 2, mid, M.wall); box(g, 0.08, ceil - winHi, len, x, (winHi + ceil) / 2, mid, M.wall);
    if (stripe) box(g, 0.09, 0.07, len, x, winLo - 0.06, mid, M.line);
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(len, winHi - winLo), M.glass); glass.rotation.y = Math.PI / 2; glass.position.set(x, (winLo + winHi) / 2, mid); g.add(glass);
    if (gaps.length) { box(g, 0.1, winHi - winLo, 0.12, x, (winLo + winHi) / 2, a + 0.06, M.frame); box(g, 0.1, winHi - winLo, 0.12, x, (winLo + winHi) / 2, b - 0.06, M.frame); box(g, 0.1, winHi - winLo, 0.1, x, (winLo + winHi) / 2, mid, M.frame); }
  }
  if (!gaps.length) for (let z = z0; z <= z1 + 0.01; z += pitch) box(g, 0.1, winHi - winLo, 0.14, x, (winLo + winHi) / 2, z, M.frame);
  for (const [a, b] of gaps) box(g, 0.1, ceil - (floor + 1.97), b - a, x, (floor + 1.97 + ceil) / 2, (a + b) / 2, M.wall);   // 문 위 벽
}
// 그림판에 그린 무늬·글자 (타일, 안내판, 광고판)
function canvasTex(w, h, draw, rx = 1, ry = 1) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rx !== 1 || ry !== 1) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); } return t; }
// 바닥의 잔 알갱이 무늬·의자 천 무늬(밋밋한 한 가지 색 대신)
function grain(hex, rx, ry, kind) {
  const css = "#" + new THREE.Color(hex).getHexString();
  const t = canvasTex(64, 64, (x) => { x.fillStyle = css; x.fillRect(0, 0, 64, 64); let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 256; i++) { x.fillStyle = i % 2 ? "rgba(255,255,255,.17)" : "rgba(0,0,0,.17)"; if (kind === "fabric") x.fillRect((i % 16) * 4 + (Math.floor(i / 16) % 2) * 2, Math.floor(i / 16) * 4, 1.6, 1.6); else x.fillRect(r() * 64, r() * 64, 1 + r() * 2, 1 + r() * 2); } }, rx, ry);
  return mat(0xffffff, { map: t });
}
const tileTex = (base, line, rx, ry) => canvasTex(64, 64, (x) => { x.fillStyle = base; x.fillRect(0, 0, 64, 64); x.strokeStyle = line; x.lineWidth = 2; x.strokeRect(0, 0, 64, 64); }, rx, ry);
function board(text, w, h, bg, fg, sub = "") {
  const t = canvasTex(512, Math.round((512 * h) / w), (x, W, H) => { x.fillStyle = bg; x.fillRect(0, 0, W, H); x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle"; let px = H * (sub ? 0.44 : 0.6); x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > W * 0.92 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillText(text, W / 2, sub ? H * 0.38 : H / 2); if (sub) { x.font = `600 ${H * 0.2}px sans-serif`; x.fillText(sub, W / 2, H * 0.78); } });
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }));
}
// 객실 안 안내 화면(다음 역): 글자가 바뀌면 다시 그려요
let infoTex = null, infoText = ["", ""];
function drawInfo() {
  if (!infoTex) return; const c = infoTex.image, x = c.getContext("2d"), W = c.width, H = c.height;
  x.fillStyle = "#0a0d10"; x.fillRect(0, 0, W, H); x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = "#ffd94a"; let px = H * 0.46; x.font = `800 ${px}px sans-serif`;
  while (x.measureText(infoText[0]).width > W * 0.94 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; } x.fillText(infoText[0], W / 2, H * 0.36);
  x.fillStyle = "#cfd8de"; x.font = `600 ${H * 0.2}px sans-serif`; x.fillText(infoText[1], W / 2, H * 0.78); infoTex.needsUpdate = true;
}
// 앞벽: 큰 앞창 + 아래 계기판
function frontWall(g, z, half, floor, ceil, winLo, winHi, M) {
  box(g, half * 2, winLo - floor, 0.1, 0, (floor + winLo) / 2, z, M.wall);
  box(g, half * 2, ceil - winHi, 0.1, 0, (winHi + ceil) / 2, z, M.wall);
  for (const sx of [-1, 1]) box(g, 0.16, winHi - winLo, 0.12, sx * (half - 0.08), (winLo + winHi) / 2, z, M.frame);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(half * 2, winHi - winLo), M.glass); glass.position.set(0, (winLo + winHi) / 2, z + 0.01); g.add(glass);
}
// ── 사람(손님·운전기사·기다리는 사람): 머리·머리카락·눈·목·어깨·몸통·팔·손·다리·신발을 갖춘 낮은 다각형 인형 ──────────
// 씨앗(seed)마다 피부색·머리 모양(짧은 머리·단발·긴 머리·모자)·옷 색·키(어린이)·손에 든 것(휴대폰·가방)이 달라져요.
const HG = {};   // 함께 쓰는 모양
const HMAKE = { ball: () => new THREE.SphereGeometry(1, 12, 10), box: () => new THREE.BoxGeometry(1, 1, 1), cap: () => new THREE.SphereGeometry(1, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.56) };
const hgeo = (k, f) => (HG[k] ||= (f || HMAKE[k])());
const HM = new Map(), hmat = (c) => { if (!HM.has(c)) HM.set(c, new THREE.MeshLambertMaterial({ color: c })); return HM.get(c); };
const SKIN = [0xf1c9a5, 0xe8b88f, 0xdba57e, 0xf6d7bd], HAIR = [0x1e1a17, 0x2b211b, 0x4a3524, 0x15130f, 0x7a7a78], TOPS = [0xe9e4d8, 0x3b6fb6, 0x2f3b47, 0xc94f4a, 0x4f9a6a, 0x8a6fc0, 0xf0b44c, 0x59b7b0, 0xd97fa8, 0x6b7785], PANTS = [0x2b3442, 0x3d4a5c, 0x1f2329, 0x6a5a48, 0x4a5568], BAGS = [0xd8382e, 0x2f6dd0, 0xf2c21b, 0x333a44];
const _ya = new THREE.Vector3(0, 1, 0), _va = new THREE.Vector3(), _vb = new THREE.Vector3();
function limb(g, a, b, r, m) {   // 두 점을 잇는 둥근 막대(팔·다리)
  _va.set(...a); _vb.set(...b); const len = _va.distanceTo(_vb), c = new THREE.Mesh(hgeo("limb", () => new THREE.CapsuleGeometry(1, 1, 3, 8)), m);
  c.scale.set(r, len / 3 + r * 0.33, r); c.position.copy(_va).add(_vb).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(_ya, _vb.sub(_va).normalize()); g.add(c); return c;
}
function part(g, key, make, m, x, y, z, sx = 1, sy = 1, sz = 1) { const o = new THREE.Mesh(hgeo(key, make), m); o.position.set(x, y, z); o.scale.set(sx, sy, sz); g.add(o); return o; }
// pose: "sit"(원점 = 앉은 자리 윗면 가운데) | "stand"(원점 = 발밑). 앞은 +z. opts.drive: 운전대를 잡은 팔
function human(parent, x, y, z, yaw, seed, pose = "sit", opts = {}) {
  const g = new THREE.Group(), r = (n) => { const v = Math.sin(seed * 12.9898 + n * 78.233) * 43758.5453; return v - Math.floor(v); };
  const child = !opts.drive && r(1) < 0.22, style = Math.floor(r(2) * 4), skin = hmat(SKIN[Math.floor(r(3) * SKIN.length)]), hair = hmat(opts.drive ? 0x1e1a17 : HAIR[Math.floor(r(4) * HAIR.length)]);
  const top = hmat(opts.drive ? 0x2c4a78 : TOPS[Math.floor(r(5) * TOPS.length)]), pants = hmat(PANTS[Math.floor(r(6) * PANTS.length)]), shoe = hmat(r(7) < 0.25 ? 0xe9e9e6 : r(7) < 0.6 ? 0x2a2d31 : 0x5a4636), hip = pose === "sit" ? 0 : 0.84;
  // 몸통·어깨·목·머리
  part(g, "torso", () => new THREE.CylinderGeometry(0.165, 0.15, 0.46, 10), top, 0, hip + 0.25, 0, 0.9, 1, 0.72);
  part(g, "ball", () => new THREE.SphereGeometry(1, 12, 10), top, 0, hip + 0.47, 0, 0.175, 0.08, 0.125);
  part(g, "neck", () => new THREE.CylinderGeometry(0.048, 0.052, 0.09, 8), skin, 0, hip + 0.55, 0);
  const hy = hip + 0.69; part(g, "ball", () => new THREE.SphereGeometry(1, 12, 10), skin, 0, hy, 0, 0.108, 0.122, 0.112);
  for (const sx of [-1, 1]) { part(g, "ball", null, hmat(0x1b1b1b), sx * 0.04, hy + 0.012, 0.102, 0.012, 0.015, 0.008); part(g, "ball", null, skin, sx * 0.108, hy, 0, 0.018, 0.03, 0.022); }   // 눈·귀
  part(g, "ball", null, hmat(0xc9806f), 0, hy - 0.05, 0.103, 0.022, 0.007, 0.006);   // 입
  part(g, "ball", null, skin, 0, hy - 0.018, 0.112, 0.016, 0.02, 0.014);   // 코
  // 머리카락: 윗머리(모두) + 모양별
  const cap = part(g, "cap", () => new THREE.SphereGeometry(1, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.56), style === 3 ? hmat(BAGS[Math.floor(r(8) * 4)]) : hair, 0, hy + 0.012, -0.008, 0.117, 0.128, 0.122); cap.rotation.x = -0.22;
  if (style === 3) part(g, "box", () => new THREE.BoxGeometry(1, 1, 1), cap.material, 0, hy + 0.06, 0.13, 0.15, 0.018, 0.11);   // 모자 챙
  if (style === 1 || style === 2) { const b = part(g, "cap", null, hair, 0, hy - 0.005, -0.02, 0.121, 0.15, 0.118); b.rotation.x = -1.15; }   // 옆·뒷머리(단발)
  if (style === 2) part(g, "box", null, hair, 0, hy - 0.16, -0.085, 0.2, 0.26, 0.06);   // 긴 머리
  if (style === 0 || style === 3) part(g, "ball", null, hair, 0, hy - 0.02, -0.06, 0.105, 0.09, 0.07);   // 짧은 뒷머리
  if (style !== 3) { const f = part(g, "ball", null, hair, (r(13) - 0.5) * 0.03, hy + 0.062, 0.075, 0.1, 0.035, 0.05); f.rotation.x = 0.5; }   // 앞머리(이마를 살짝 덮어 헬멧처럼 보이지 않게)
  // 팔·손
  const sh = hip + 0.44, phone = !opts.drive && r(9) < 0.4;
  for (const sx of [-1, 1]) {
    const S = [sx * 0.17, sh, 0];
    let E, H;
    if (opts.drive) { E = [sx * 0.22, sh - 0.2, 0.18]; H = [sx * 0.15, sh - 0.12, 0.42]; }
    else if (pose === "sit") { E = [sx * 0.19, sh - 0.24, 0.07]; H = phone ? [sx * 0.05, sh - 0.2, 0.3] : [sx * 0.1, sh - 0.38, 0.27]; }
    else { E = [sx * 0.2, sh - 0.26, phone && sx > 0 ? 0.06 : 0]; H = phone && sx > 0 ? [0.12, sh - 0.18, 0.26] : [sx * 0.205, sh - 0.52, 0.03]; }
    limb(g, S, E, 0.046, top); limb(g, E, H, 0.04, r(10) < 0.35 ? skin : top); part(g, "ball", null, skin, H[0], H[1], H[2], 0.045, 0.045, 0.05);
  }
  if (phone) {   // 휴대폰: 켜진 화면은 얼굴 쪽을 봐요
    const px = pose === "sit" ? 0 : 0.12, py = sh - (pose === "sit" ? 0.165 : 0.135), pz = pose === "sit" ? 0.33 : 0.3;
    part(g, "box", null, hmat(0x15171a), px, py, pz, 0.062, 0.115, 0.012).rotation.x = -0.75; part(g, "box", null, hmat(0xbfe6ff), px, py + 0.0045, pz - 0.0045, 0.052, 0.098, 0.006).rotation.x = -0.75; part(g, "ball", null, skin, px, py - 0.052, pz + 0.018, 0.04, 0.032, 0.034);
  }
  // 다리·신발
  g.userData.mats = { pants, shoe };
  if (!opts.noLegs) for (const sx of [-1, 1]) {
    if (pose === "sit") { const kx = sx * (0.115 + (seed % 3) * 0.012); limb(g, [sx * 0.085, 0.06, 0.02], [kx, 0.07, 0.4], 0.066, pants); limb(g, [kx, 0.05, 0.42], [kx - sx * 0.01, -0.44, 0.44], 0.052, pants); part(g, "ball", null, shoe, kx - sx * 0.01, -0.47, 0.48, 0.05, 0.04, 0.11); }   // 무릎을 살짝 벌려 앉아요(두 다리가 한 덩어리로 안 보이게)
    else { limb(g, [sx * 0.1, hip, 0], [sx * 0.1, 0.07, 0.01], 0.06, pants); part(g, "ball", null, shoe, sx * 0.1, 0.04, 0.045, 0.05, 0.042, 0.115); }   // 다리 사이를 띄우고, 신발은 둥글게
  }
  // 가방: 어린이는 책가방, 서 있는 어른은 가끔 어깨 가방
  if (child || (pose === "stand" && r(11) < 0.35)) part(g, "box", null, hmat(BAGS[Math.floor(r(12) * 4)]), 0, hip + 0.26, pose === "sit" && !child ? 0 : -0.16, 0.27, 0.32, 0.12);
  g.position.set(x, y, z); g.rotation.y = yaw; if (child) g.scale.setScalar(pose === "sit" ? 0.84 : 0.76);
  parent.add(g); return g;
}


// ── 실내·겉모습의 색: 사진(인천시 보도자료·인천교통공사 홍보 사진·시내버스 주행 영상)을 보고 맞췄어요 ─────────
//   버스: 짙은 회색 미끄럼 방지 바닥, 밝은 회색 벽, 자주색 의자(머리 덮개 파랑), 노란 봉·노란 손잡이 고리, 검은 계기판
//   인천 1호선: 파란 바닥, 회색 무늬 긴 의자 + 양 끝 분홍 배려석, 스테인리스 봉·선반, 은빛 차체에 하늘색 띠
//   인천 2호선(무인): 밝은 회색 바닥, 하늘빛 파랑 의자 + 연두 배려석, 청록 손잡이 고리, 세 칸 앞창, 흰 차체에 주황 띠
const THEMES = {
  icn1: { floor: 0x2f6fb5, floorEdge: 0x9aa3ab, seat: 0x8f98a3, prio: 0xd61f8c, strap: 0xe4e8eb, body: 0xcfd5da, band: 0x759cce, mask: 0x1f3f7a, panes: 1 },
  icn2: { floor: 0xc9ced2, floorEdge: 0xaab2b8, seat: 0x1fa3d6, prio: 0xb7dd3a, strap: 0x2aa7c9, body: 0xf4f5f6, band: 0xf5a251, mask: 0x20262c, panes: 3 },
  metro: { floor: 0x9a9fa5, floorEdge: 0x7e858b, seat: null, prio: 0xf2c21b, strap: 0xe4e8eb, body: 0xd9dee2, band: null, mask: 0x20262c, panes: 1 },
};
function label(text, w, h, fg = "#ffb000", bg = "#0b0b0b") {   // 전광판 글씨(행선판)
  const c = document.createElement("canvas"); c.width = 256; c.height = Math.round((256 * h) / w); const x = c.getContext("2d");
  x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height); x.fillStyle = fg; x.textAlign = "center"; x.textBaseline = "middle";
  let px = c.height * 0.78; x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > c.width * 0.92 && px > 8) { px -= 2; x.font = `800 ${px}px sans-serif`; }
  x.fillText(text, c.width / 2, c.height / 2 + 1); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }));
}
function wheel(g, x, y, z, r = 0.5) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.32, 16), mat(0x15181b)); c.rotation.z = Math.PI / 2; c.position.set(x, y, z); g.add(c); const h = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.5, r * 0.5, 0.34, 12), mat(0xb9c0c6)); h.rotation.z = Math.PI / 2; h.position.set(x, y, z); g.add(h); }

function buildBus(color) {
  const g = new THREE.Group(), half = 1.22, floor = -1.25, ceil = 0.95, front = -2.3, back = 7.5;
  const M = { wall: mat(0xe3e6e8), frame: mat(0x23282d), line: mat(color), glass: mat(0x9fd6ff, { transparent: true, opacity: 0.07 }), floor: grain(0x3d4247, 3, 12), seat: grain(0x9b2335, 2, 2, "fabric"), head: mat(0x2f6dd0), seat2: mat(0x2a2f35), dark: mat(0x15181b), yellow: mat(0xf2c21b), skin: mat(0xf0c8a0), hair: mat(0x2a2420) };
  shiny(M, { wall: 0.2, frame: 0.4, line: 0.35, glass: 0.9, floor: 0.35, seat: 0.04, head: 0.05, seat2: 0.25, dark: 0.45, yellow: 0.7 });
  box(g, half * 2, 0.06, back - front, 0, floor - 0.03, (front + back) / 2, M.floor);
  box(g, half * 2, 0.06, back - front, 0, ceil + 0.03, (front + back) / 2, mat(0xf4f5f6));
  for (const x of [-0.75, 0.75]) box(g, 0.22, 0.03, back - front - 1.5, x, ceil - 0.01, (front + back) / 2 + 0.5, mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.55 }));   // 천장 등 두 줄
  box(g, 0.9, 0.12, back - front - 2, 0, ceil - 0.05, (front + back) / 2 + 0.6, mat(0xd7dbde));   // 천장 가운데 바람길
  const DOORS = [[front + 0.08, front + 1.12], [2.75, 3.95]];   // 오른쪽 앞문·가운데 문 자리
  sideWall(g, -half, front, back, floor, ceil, -0.42, 0.62, 1.45, M, true); sideWall(g, half, front, back, floor, ceil, -0.42, 0.62, 1.45, M, true, DOORS);
  for (const [a, b] of DOORS) for (const e of [0, 1]) {   // 닫힌 유리문 두 짝: 은회색 틀 + 짙은 유리 + 가운데 고무 + 노란 손잡이 봉
    const z0 = a + e * (b - a) / 2, z1 = z0 + (b - a) / 2, zm = (z0 + z1) / 2, w = z1 - z0;
    box(g, 0.05, 0.12, w, half - 0.01, floor + 0.06, zm, M.frame); box(g, 0.05, 0.1, w, half - 0.01, floor + 1.92, zm, M.frame); for (const zz of [z0 + 0.03, z1 - 0.03]) box(g, 0.05, 1.97, 0.06, half - 0.01, floor + 0.985, zz, M.frame);
    const gl = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.06, 1.74), mat(0x9fc4d8, { transparent: true, opacity: 0.18 })); gl.rotation.y = -Math.PI / 2; gl.position.set(half - 0.01, floor + 0.99, zm); g.add(gl);
    pole(g, half - 0.1, floor + 0.5, floor + 1.6, e ? z1 - 0.12 : z0 + 0.12, M.yellow, 0.018);
  }
  for (const [a, b] of DOORS) { box(g, 0.6, 0.012, b - a, half - 0.32, floor + 0.007, (a + b) / 2, M.yellow); }   // 문 앞 노란 바닥 띠
  frontWall(g, front, half, floor, ceil, -0.5, 0.72, M);
  box(g, half * 2 - 0.3, 0.2, 0.3, 0, ceil - 0.12, front + 0.2, M.dark);   // 앞창 위 행선판 상자
  infoTex = canvasTex(512, 96, () => {}); drawInfo(); const led = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.178), new THREE.MeshBasicMaterial({ map: infoTex })); led.position.set(0.5, ceil - 0.12, front + 0.37); g.add(led);   // 다음 정류장 전광판
  // 계기판·운전대·운전석(왼쪽 앞) + 운전기사
  box(g, half * 2 - 0.2, 0.34, 0.55, 0, -0.66, front + 0.34, M.dark); box(g, 0.7, 0.2, 0.3, -0.62, -0.42, front + 0.42, M.dark);
  const wheelS = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.025, 8, 24), M.dark); wheelS.position.set(-0.62, -0.36, front + 0.7); wheelS.rotation.x = -1.0; g.add(wheelS);
  box(g, 0.5, 0.75, 0.1, -0.62, -0.48, front + 1.32, M.seat2); human(g, -0.62, -0.7, front + 1.2, Math.PI, 7, "sit", { drive: true });
  box(g, 0.05, 1.25, 0.95, -0.16, -0.6, front + 1.12, mat(0xcfd6db, { transparent: true, opacity: 0.3 }));   // 운전석 가림판
  pole(g, -0.16, floor, ceil, front + 1.62, M.yellow);
  // 요금함·카드 단말기(앞문 쪽)
  box(g, 0.26, 0.9, 0.3, 0.3, floor + 0.45, front + 1.3, mat(0x5b636a)); box(g, 0.2, 0.06, 0.24, 0.3, floor + 0.93, front + 1.3, M.dark);   // 요금함(앞문 옆)
  const reader = (x, y, z, ry) => { const r = new THREE.Group(); box(r, 0.13, 0.2, 0.06, 0, 0, 0, M.dark); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.06), new THREE.MeshBasicMaterial({ color: 0x3ddc84 })); sc.position.set(0, 0.04, 0.031); r.add(sc); const pad = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.07), mat(0x2f6fb5)); pad.position.set(0, -0.05, 0.031); r.add(pad); r.position.set(x, y, z); r.rotation.y = ry; g.add(r); };
  reader(0.12, floor + 1.15, front + 1.15, -Math.PI / 2 + 0.4); reader(half - 0.2, floor + 1.2, 2.62, Math.PI);   // 카드 단말기: 타는 앞문 · 내리는 가운데 문
  // 천장 손잡이 봉과 노란 고리
  for (const x of [-0.45, 0.45]) { bar(g, x, ceil - 0.18, front + 1.7, back - 0.4, mat(0xc9ced2)); for (let z = 0.6; z < back - 0.6; z += 0.55) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.014, 6, 14), M.yellow); r.position.set(x, ceil - 0.38, z); g.add(r); box(g, 0.02, 0.14, 0.02, x, ceil - 0.26, z, mat(0x8d949a)); } }
  // 좌석(자주색, 머리 덮개 파랑)과 손님, 좌석 옆 노란 봉
  const shirts = [0xd9d2c5, 0x4f8fd9, 0x3f4a56, 0x5cb85c, 0x9b6fd0, 0xe6e6e6]; let k = 0;
  for (let z = 0.9; z < back - 0.5; z += 0.95) for (const x of [-0.85, 0.85]) {
    if (x > 0 && z > DOORS[1][0] - 0.6 && z < DOORS[1][1] + 0.3) continue;   // 가운데 문 앞은 비워 둬요
    const prio = z < 2.0;
    box(g, 0.5, 0.1, 0.46, x, -0.78, z, prio ? M.yellow : M.seat); box(g, 0.5, 0.62, 0.08, x, -0.45, z + 0.24, prio ? M.yellow : M.seat); box(g, 0.5, 0.14, 0.09, x, -0.2, z + 0.24, M.head); box(g, 0.5, 0.45, 0.4, x, -1.02, z, M.seat2);
    if (Math.round(z * 10) % 19 < 10) pole(g, x - Math.sign(x) * 0.28, -0.8, ceil, z + 0.24, M.yellow);
    const busy = (k++ * 7) % 3 !== 0; (g.userData.seats ||= []).push({ x: x - 0.5, z: z + 0.02, free: !busy }); if (busy) human(g, x, -0.73, z + 0.06, Math.PI, k * 3 + (x > 0 ? 1 : 0));   // 자리(앉기 버튼이 찾아요 — 실내를 x -0.5 로 옮기니 그만큼 빼요)
  }
  box(g, half * 2, ceil - floor, 0.1, 0, (floor + ceil) / 2, back, M.wall);
  for (let z = 0.5; z < back; z += 1.45) for (const sx of [-1, 1]) box(g, 0.05, 0.08, 0.08, sx * (half - 0.08), 0.2, z, mat(0xd8382e));   // 하차 벨
  g.position.x = -0.5;   // 내 자리는 오른쪽 맨 앞 — 앞창이 훤히 보여요
  return g;
}
// 겉모습: 우리나라 저상 시내버스(현대 일렉시티·뉴슈퍼에어로시티 사진을 보고 맞췄어요)
//   둥근 모서리 차체(노선 유형 색) · 바퀴 자리가 파인 옆면 · 큰 앞 유리 + 위 주황 행선판 · 검은 앞 얼굴에 전조등 · 흰 지붕 띠와 지붕 위 배터리/냉방 상자
//   오른쪽 앞문·가운데 문(유리 두 짝) · 토끼 귀처럼 앞으로 뻗은 거울 · 은빛 휠. 앞은 -z, 문 쪽(오른쪽)은 +x.
function glassTex(len, h, pitch, kind = "side") {   // 짙은 유리(위는 하늘빛 반사) + 창 기둥
  return canvasTex(512, 128, (x, W, H) => {
    const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#5d7386"); g.addColorStop(0.35, "#26333f"); g.addColorStop(1, "#0d1217"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    x.fillStyle = "rgba(255,255,255,0.10)"; x.beginPath(); x.moveTo(W * 0.1, 0); x.lineTo(W * 0.32, 0); x.lineTo(W * 0.2, H); x.lineTo(0, H); x.fill();   // 비스듬한 빛 반사
    if (kind === "side") { x.fillStyle = "#07090b"; x.fillRect(0, 0, 10, H); x.fillRect(0, 0, W, 6); x.fillRect(0, H - 8, W, 8); }   // 창 기둥·고무 틀
  }, kind === "side" ? Math.max(1, Math.round(len / pitch)) : 1, 1);
}
function doorTex() {   // 유리 두 짝 문: 은회색 틀 + 가운데 고무 + 아래 손잡이 봉이 비쳐 보여요
  return canvasTex(128, 256, (x, W, H) => {
    x.fillStyle = "#9aa3aa"; x.fillRect(0, 0, W, H);
    for (const ox of [7, W / 2 + 3]) { const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#557083"); g.addColorStop(0.3, "#1f2a33"); g.addColorStop(1, "#11171c"); x.fillStyle = g; x.fillRect(ox, 8, W / 2 - 10, H - 16); x.fillStyle = "rgba(255,255,255,0.12)"; x.fillRect(ox + 6, 14, 6, H * 0.5); }
    x.fillStyle = "#15191d"; x.fillRect(W / 2 - 3, 0, 6, H); x.fillStyle = "#f2c21b"; x.fillRect(W * 0.2, H * 0.45, 4, H * 0.3); x.fillRect(W * 0.78, H * 0.45, 4, H * 0.3);
  });
}
function faceTex(color) {   // 앞 얼굴 아랫부분: 검은 띠 + 전조등 두 쌍 + 가운데 엠블럼
  return canvasTex(512, 128, (x, W, H) => {
    x.fillStyle = color; x.fillRect(0, 0, W, H); x.fillStyle = "#121619"; x.beginPath(); x.roundRect?.(14, 14, W - 28, H - 40, 22); if (!x.roundRect) x.rect(14, 14, W - 28, H - 40); x.fill();
    for (const sx of [0, 1]) { const cx = sx ? W - 70 : 70; x.fillStyle = "#e9f2f7"; x.beginPath(); x.ellipse(cx - 22, 44, 22, 14, 0, 0, Math.PI * 2); x.fill(); x.beginPath(); x.ellipse(cx + 22, 44, 16, 12, 0, 0, Math.PI * 2); x.fill(); x.fillStyle = "#ffb000"; x.fillRect(sx ? W - 120 : 46, 68, 74, 8); }
    x.fillStyle = "#c9d0d5"; x.beginPath(); x.ellipse(W / 2, 46, 26, 14, 0, 0, Math.PI * 2); x.fill(); x.fillStyle = "#121619"; x.font = "900 16px sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("BUS", W / 2, 47);
  });
}
function busOutside(color, name) {
  const g = new THREE.Group(), L = 10.9, W = 2.49, h = L / 2, Y0 = 0.32, TOP = 3.08, bs = 0.07;
  const B = mat(color), white = mat(0xf3f4f5), dark = mat(0x0f1316), grey = mat(0x5b636a), steel = mat(0xc3c9ce);
  const ZF = -h + 2.55, ZR = h - 2.8, AR = 0.6, AY = 0.44, a0 = Math.asin((AY - Y0) / AR);   // 앞바퀴·뒷바퀴 자리(z), 바퀴집 반지름
  // 옆에서 본 몸통 모양(앞 = u 큰 쪽) → 차 너비만큼 밀어 내고(모서리는 둥글게) 옆으로 눕혀요
  const s = new THREE.Shape(), uF = -ZF, uR = -ZR, hb = h - bs, top = TOP - bs, y0 = Y0 + bs;
  s.moveTo(-hb + 0.2, y0);
  s.absarc(uR, AY, AR + bs, Math.PI + a0, -a0, true); s.absarc(uF, AY, AR + bs, Math.PI + a0, -a0, true);
  s.lineTo(hb - 0.22, y0); s.quadraticCurveTo(hb, y0, hb, y0 + 0.24); s.lineTo(hb, top - 0.34); s.quadraticCurveTo(hb, top, hb - 0.4, top);
  s.lineTo(-hb + 0.28, top); s.quadraticCurveTo(-hb, top, -hb, top - 0.3); s.lineTo(-hb, y0 + 0.2); s.quadraticCurveTo(-hb, y0, -hb + 0.2, y0);
  const body = new THREE.ExtrudeGeometry(s, { depth: W - 2 * bs, bevelEnabled: true, bevelThickness: bs, bevelSize: bs, bevelSegments: 3, curveSegments: 14 });
  body.rotateY(Math.PI / 2); body.translate(-(W - 2 * bs) / 2, 0, 0); body.computeVertexNormals(); g.add(new THREE.Mesh(body, B));
  // 바퀴집 속(어둡게) · 바퀴(검은 타이어 + 은빛 휠 + 볼트 자리)
  for (const z of [ZF, ZR]) { box(g, W - 0.16, 0.66, AR * 2 - 0.1, 0, AY + 0.12, z, dark); for (const sx of [-1, 1]) { const x = sx * (W / 2 - 0.24); const t = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.3, 22), mat(0x16191c)); t.rotation.z = Math.PI / 2; t.position.set(x, 0.5, z); g.add(t); const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.32, 0.32, 18), steel); rim.rotation.z = Math.PI / 2; rim.position.set(x + sx * 0.005, 0.5, z); g.add(rim); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.34, 10), grey); hub.rotation.z = Math.PI / 2; hub.position.set(x + sx * 0.012, 0.5, z); g.add(hub); } }
  const plane = (w, hh, m, x, y, z, ry) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), m); p.position.set(x, y, z); p.rotation.y = ry; g.add(p); return p; };
  const xs = W / 2 + 0.006, GL = 1.2, GH = 2.6, frontZ = -h - 0.004;
  // 옆: 흰 지붕 띠 · 창 아래 흰 줄 · 짙은 유리창 띠(기둥 무늬) · 문
  const dF = [-h + 0.3, -h + 1.5], dM = [ZF + 2.55, ZF + 3.75];   // 앞문·가운데 문(오른쪽)
  for (const sx of [-1, 1]) {
    const ry = sx * Math.PI / 2, X = sx * xs;
    plane(L - 0.7, 0.4, white, X, 2.83, 0.05, ry); plane(L - 0.5, 0.06, white, X, GL - 0.1, 0, ry);
    const segs = sx > 0 ? [[-h + 1.6, dM[0] - 0.05], [dM[1] + 0.05, h - 0.4]] : [[-h + 0.35, h - 0.4]];
    for (const [a, b] of segs) { const m = new THREE.MeshLambertMaterial({ map: glassTex(b - a, GH - GL, 1.35) }); plane(b - a, GH - GL, m, X, (GL + GH) / 2, (a + b) / 2, ry); }
    if (sx > 0) for (const [a, b] of [dF, dM]) { plane(b - a, GH - Y0 - 0.06, new THREE.MeshLambertMaterial({ map: doorTex() }), X + 0.002, (GH + Y0 + 0.06) / 2, (a + b) / 2, ry); plane(b - a + 0.08, 0.05, dark, X + 0.003, GH + 0.02, (a + b) / 2, ry); }
    // 거울: 앞 모서리 위에서 앞으로 휘어 나온 팔 + 세로로 긴 거울
    box(g, 0.045, 0.045, 0.5, sx * (W / 2 - 0.02), 2.98, -h - 0.2, dark); box(g, 0.045, 0.045, 0.2, sx * (W / 2 + 0.05), 2.98, -h - 0.48, dark).rotation.y = sx * 0.6; box(g, 0.04, 0.2, 0.04, sx * (W / 2 + 0.12), 2.86, -h - 0.52, dark);
    box(g, 0.1, 0.46, 0.17, sx * (W / 2 + 0.14), 2.56, -h - 0.5, dark); box(g, 0.02, 0.4, 0.13, sx * (W / 2 + 0.085), 2.56, -h - 0.5, mat(0x7c8d99));
    box(g, 0.05, 0.08, 0.2, sx * (W / 2 + 0.005), 0.75, ZF - 1.0, mat(0xffa21a, { emissive: 0xff8a00, emissiveIntensity: 0.4 }));   // 옆 깜빡이
  }
  const side = label(name, 1.2, 0.26); side.position.set(xs + 0.012, 2.35, -h + 2.3); side.rotation.y = Math.PI / 2; g.add(side);   // 앞문 뒤 창 안의 옆 행선판
  // 앞: 큰 유리(가운데 기둥 없이 한 장) · 위 주황 행선판 · 아래 검은 얼굴과 전조등 · 범퍼 · 번호판 · 와이퍼
  plane(W - 0.16, 1.62, new THREE.MeshLambertMaterial({ map: glassTex(1, 1, 1, "front") }), 0, 1.86, frontZ, Math.PI);
  plane(W - 0.1, 0.36, dark, 0, 2.86, frontZ + 0.001, Math.PI); const sign = label(name, 1.7, 0.26); sign.position.set(0, 2.86, frontZ - 0.002); sign.rotation.y = Math.PI; g.add(sign);
  plane(W - 0.08, 0.5, new THREE.MeshBasicMaterial({ map: faceTex(new THREE.Color(color).getStyle()) }), 0, 0.79, frontZ, Math.PI);
  box(g, W - 0.04, 0.22, 0.1, 0, Y0 + 0.13, -h - 0.02, grey); box(g, 0.52, 0.12, 0.02, 0, Y0 + 0.13, -h - 0.075, white);
  for (const sx of [-1, 1]) { const wp = box(g, 0.02, 0.02, 0.8, sx * 0.35, 1.12, -h - 0.02, dark); wp.rotation.set(0, Math.PI / 2, sx * 0.35); }
  // 뒤: 뒷유리 · 빨간 등 · 뒤 번호
  plane(W - 0.5, 0.75, new THREE.MeshLambertMaterial({ map: glassTex(1, 1, 1, "front") }), 0, 2.3, h + 0.004, 0); plane(W - 0.1, 0.24, grey, 0, Y0 + 0.13, h + 0.004, 0);
  for (const sx of [-1, 1]) plane(0.16, 0.7, mat(0xd8261f, { emissive: 0x9a1010, emissiveIntensity: 0.5 }), sx * (W / 2 - 0.16), 1.05, h + 0.006, 0);
  const rear = label(name, 0.8, 0.22); rear.position.set(0, 2.83, h + 0.006); g.add(rear);
  // 지붕: 흰 덮개 + 배터리(뒤쪽 긴 상자) · 냉방기(앞쪽)
  box(g, W - 0.3, 0.02, L - 1.0, 0, TOP + 0.005, 0, white); box(g, W - 0.5, 0.3, 4.6, 0, TOP + 0.16, 1.6, mat(0xe4e8eb)); box(g, W - 0.7, 0.24, 1.7, 0, TOP + 0.13, -2.6, mat(0xd5dade));
  return g;
}

const DOOR_Z = [4.05, 8.25, 12.45];   // 한 칸 안의 문 자리(칸 앞에서부터 m) — 실내·겉모습·스크린도어가 같이 써요
const CAR_LEN = 18;   // 한 칸 길이(m) — 인천 1호선 전동차가 18 m 예요
// 여러 칸 열차: 맨 앞 칸(내가 탄 칸)은 자세히, 뒤 칸들은 통로로 이어져 멀리까지 들여다보여요(우리나라 전동차는 칸 사이가 트여 있어요)
function buildTrain(color, style, cars = 1) {
  const root = new THREE.Group(); root.userData.leaves = [];
  root.userData.seats = []; for (let c = 0; c < cars; c++) { const car = buildCar(color, style, c, cars); car.position.z = c * CAR_LEN; root.add(car); root.userData.leaves.push(...car.userData.leaves); root.userData.seats.push(...car.userData.seats); }
  return root;
}
// 운전대: 비스듬한 계기판에 속도계(바늘이 움직여요)·화면 두 개·단추·운전 손잡이, 앞창에는 와이퍼와 햇빛 가리개
let needle = null;
function desk(g, front, half, color, M, cars = 8) {
  const d = new THREE.Group(); d.position.set(0, -0.47, front + 0.36); d.rotation.x = -0.95; g.add(d);   // 화면이 뒤(내 쪽)를 보게 눕힌 판
  box(d, half * 2 - 0.34, 0.46, 0.05, 0, 0, -0.03, M.dark); box(g, half * 2 - 0.3, 0.035, 0.07, 0, -0.33, front + 0.17, M.line);
  const css = "#" + new THREE.Color(color).getHexString(), scr = (w, h, x, y, draw) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: canvasTex(256, Math.round((256 * h) / w), draw) })); p.position.set(x, y, 0.004); d.add(p); return p; };
  scr(0.36, 0.36, 0, 0, (x, W, H) => { x.fillStyle = "#0c1014"; x.fillRect(0, 0, W, H); const c = W / 2; x.translate(c, c); x.strokeStyle = "#39424b"; x.lineWidth = 8; x.beginPath(); x.arc(0, 0, 112, 0, 7); x.stroke(); x.fillStyle = "#eef3f7"; x.strokeStyle = "#eef3f7"; x.textAlign = "center"; x.textBaseline = "middle"; x.font = "700 24px sans-serif"; for (let v = 0; v <= 100; v += 10) { const a = ((v / 100) * 270 - 225) * 0.0174533; x.lineWidth = v % 20 ? 3 : 6; x.beginPath(); x.moveTo(Math.cos(a) * 104, Math.sin(a) * 104); x.lineTo(Math.cos(a) * (v % 20 ? 92 : 86), Math.sin(a) * (v % 20 ? 92 : 86)); x.stroke(); if (v % 20 === 0) x.fillText(v, Math.cos(a) * 66, Math.sin(a) * 66); } x.font = "600 20px sans-serif"; x.fillStyle = "#9fb0bf"; x.fillText("km/h", 0, 74); });
  needle = new THREE.Group(); needle.userData.dyn = true; needle.position.set(0, 0, 0.012); const nd = new THREE.Mesh(new THREE.PlaneGeometry(0.135, 0.011), new THREE.MeshBasicMaterial({ color: 0xff5a3c })); nd.position.x = 0.055; needle.add(nd); const hub = new THREE.Mesh(new THREE.CircleGeometry(0.016, 16), new THREE.MeshBasicMaterial({ color: 0xd7dee4 })); hub.position.z = 0.001; needle.add(hub); d.add(needle);
  const bars = (x, W, H, title, rows) => { x.fillStyle = "#07131f"; x.fillRect(0, 0, W, H); x.fillStyle = css; x.fillRect(0, 0, W, 34); x.fillStyle = "#fff"; x.font = "700 22px sans-serif"; x.textBaseline = "middle"; x.fillText(title, 12, 18); rows.forEach(([t, k, c], i) => { const y = 58 + i * 34; x.fillStyle = "#9fc2dd"; x.font = "600 19px sans-serif"; x.fillText(t, 12, y); x.fillStyle = "#17324a"; x.fillRect(104, y - 10, 138, 20); x.fillStyle = c; x.fillRect(104, y - 10, 138 * k, 20); }); };
  scr(0.46, 0.32, -0.52, 0.01, (x, W, H) => bars(x, W, H, "열차 상태", [["전압", 0.82, "#46d17e"], ["제동", 0.35, "#ffd34a"], ["냉난방", 0.6, "#5bb8ff"]]));
  scr(0.46, 0.32, 0.52, 0.01, (x, W, H) => { x.fillStyle = "#07131f"; x.fillRect(0, 0, W, H); x.fillStyle = css; x.fillRect(0, 0, W, 34); x.fillStyle = "#fff"; x.font = "700 22px sans-serif"; x.textBaseline = "middle"; x.fillText("문 닫힘 확인", 12, 18); const cols = Math.ceil(cars / 2), wd = 226 / cols; for (let i = 0; i < cars; i++) { const bx = 15 + (i % cols) * wd, by = 56 + Math.floor(i / cols) * 54; x.fillStyle = "#46d17e"; x.fillRect(bx, by, wd - 8, 40); x.fillStyle = "#06301a"; x.textAlign = "center"; x.fillText(i + 1, bx + (wd - 8) / 2, by + 21); } });
  const col = [0x46d17e, 0xffd34a, 0xff5a3c, 0xe8edf1, 0x5bb8ff]; for (let i = 0; i < 10; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.018, 0.02, 12), new THREE.MeshBasicMaterial({ color: col[i % 5] })); b.rotation.x = Math.PI / 2; b.position.set((i < 5 ? -1.14 : 0.88) + (i % 5) * 0.065, i % 2 ? 0.1 : 0.02, 0.012); d.add(b); }
  box(g, 0.06, 0.16, 0.06, -0.86, -0.34, front + 0.62, M.steel); box(g, 0.2, 0.045, 0.06, -0.86, -0.25, front + 0.62, M.dark); box(g, half * 2 - 0.3, 0.42, 0.06, 0, -0.86, front + 0.6, M.seat2);   // 운전 손잡이(T자)와 앞판
  const wp = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.72, 0.02), M.dark); wp.position.set(0.42, -0.08, front + 0.09); wp.rotation.z = 0.62; g.add(wp);   // 와이퍼
  box(g, half * 2 - 0.4, 0.16, 0.03, 0, 0.62, front + 0.16, mat(0x1d262d, { transparent: true, opacity: 0.62 }));   // 햇빛 가리개
}
let infoMat = null;
function buildCar(color, style, c, cars) {
  const T = THEMES[style] || THEMES.metro, seatC = T.seat ?? color;
  const g = new THREE.Group(), half = 1.48, floor = -1.3, ceil = 1.0, front = -2.6, back = front + CAR_LEN;
  const M = { wall: mat(0xf1f3f4), frame: mat(0xaab2b9), line: mat(color), glass: mat(0x9fd6ff, { transparent: true, opacity: 0.07 }), floor: grain(T.floor, 2, 22), seat: grain(seatC, 2, 2, "fabric"), prio: mat(T.prio), seat2: mat(0xd3d9dd), dark: mat(0x232a30), steel: mat(0xd6dce1), strap: mat(T.strap), skin: mat(0xf0c8a0), hair: mat(0x2a2420), dglass: mat(0x9fc4d8, { transparent: true, opacity: 0.16 }), rubber: mat(0x1b2025) };
  shiny(M, { wall: 0.22, frame: 0.4, line: 0.3, glass: 0.9, floor: 0.42, seat: 0.04, prio: 0.05, seat2: 0.3, dark: 0.45, steel: 0.95, strap: 0.35, dglass: 0.9, rubber: 0.2 });
  box(g, half * 2, 0.06, back - front, 0, floor - 0.03, (front + back) / 2, mat(T.floorEdge)); box(g, 1.5, 0.062, back - front, 0, floor - 0.029, (front + back) / 2, M.floor);
  box(g, half * 2, 0.06, back - front, 0, ceil + 0.03, (front + back) / 2, mat(0xfafbfc));
  for (const x of [-0.5, 0.5]) box(g, 0.16, 0.04, back - front - 1, x, ceil - 0.01, (front + back) / 2, mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.7 }));   // 긴 천장 등 두 줄
  box(g, 0.55, 0.06, back - front - 1, 0, ceil - 0.02, (front + back) / 2, mat(0xc4cacf));   // 가운데 바람 구멍 판
  const gaps = []; for (let z0 = 0.6; z0 < back - 3; z0 += 4.2) gaps.push([z0 + 2.8, z0 + 4.1]);
  sideWall(g, -half, front, back, floor, ceil, -0.3, 0.6, 2.1, M, false, gaps); sideWall(g, half, front, back, floor, ceil, -0.3, 0.6, 2.1, M, false, gaps);
  g.userData.leaves = [];
  if (c === 0) { infoTex = canvasTex(512, 160, () => {}); drawInfo(); infoMat = new THREE.MeshBasicMaterial({ map: infoTex }); } const infoM = infoMat;
  const ads = [["#ffe9b0", "#7a4b00", "자리를 양보해요"], ["#d6f1ff", "#0b4f7a", "인천 GO! 탐험대"], ["#e3f6d5", "#2c6b1f", "뛰지 말고 천천히"], ["#ffe0ea", "#8a1846", "문에 기대지 마세요"], ["#ece6ff", "#3f2a8a", "미추와 함께 인천 여행"]];
  const gangway = (z) => { for (const sx of [-1, 1]) box(g, half - 0.62, ceil - floor, 0.12, sx * (0.62 + (half - 0.62) / 2), (floor + ceil) / 2, z, M.wall); box(g, 1.24, ceil - (floor + 1.95), 0.12, 0, (floor + 1.95 + ceil) / 2, z, M.wall); for (const sx of [-1, 1]) box(g, 0.05, 1.95, 0.5, sx * 0.64, floor + 0.975, z, mat(0x8d949a)); box(g, 1.24, 0.03, 0.6, 0, floor + 0.01, z, mat(0x6f767c)); };   // 칸 사이 통로(트여 있어요)
  if (c > 0) gangway(front + 0.06);
  if (c === 0) {
  frontWall(g, front, half, floor, ceil, -0.45, 0.7, M);
  if (T.panes === 3) for (const x of [-0.52, 0.52]) box(g, 0.14, 1.15, 0.12, x, 0.125, front, mat(0xe9ecee));   // 2호선: 세 칸 앞창
  box(g, half * 2 - 0.3, T.panes === 3 ? 0.3 : 0.12, 0.5, 0, T.panes === 3 ? -0.62 : -0.71, front + 0.32, T.panes === 3 ? mat(0xe9ecee) : M.dark);   // 앞창 밑 선반(2호선은 덮개를 씌운 비상 운전대)
  if (T.panes === 3) { box(g, 0.34, 0.1, 0.24, 0, -0.44, front + 0.4, mat(0xd8382e)); const n = board("비상 운전대", 0.62, 0.13, "#e9ecee", "#8a1a14"); n.position.set(0, -0.62, front + 0.575); g.add(n); } else desk(g, front, half, color, M, cars);
  const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, half * 2 - 0.4, 8), M.steel); rail.rotation.z = Math.PI / 2; rail.position.set(0, -0.6, -1.0); g.add(rail);
  for (const x of [-half + 0.2, half - 0.2]) pole(g, x, floor, -0.6, -1.0, M.steel);
  }
  const shirts = [0xd9d2c5, 0x4f8fd9, 0x3f4a56, 0x5cb85c, 0x9b6fd0, 0xe6e6e6, 0x46b8a8]; let k = 0;
  for (let z0 = 0.6; z0 < back - 3; z0 += 4.2) {
    for (const sx of [-1, 1]) {
      const x = sx * (half - 0.3);
      for (let n = 0; n < 6; n++) {   // 긴 의자: 여섯 칸, 양 끝 칸은 배려석 색
        const z = z0 + 0.225 + n * 0.45, m = n === 0 || n === 5 ? M.prio : M.seat;
        box(g, 0.5, 0.1, 0.43, x, -0.82, z, m); box(g, 0.08, 0.5, 0.43, sx * (half - 0.08), -0.55, z, m);
        const busy = (k++ * 5) % 3 !== 0; (g.userData.seats ||= []).push({ x: sx * (half - 0.3), z: z + c * CAR_LEN, free: !busy }); if (busy) human(c > 0 || z > 8.5 ? far(g) : g, sx * (half - 0.27), -0.77, z, sx > 0 ? -Math.PI / 2 : Math.PI / 2, k * 5 + n);
      }
      box(g, 0.46, 0.4, 2.7, x, -1.07, z0 + 1.35, M.seat2);
      bar(g, sx * (half - 0.2), 0.78, z0, z0 + 2.7, M.steel, 0.016); bar(g, sx * (half - 0.36), 0.78, z0, z0 + 2.7, M.steel, 0.016);   // 창 위 선반
      for (const zz of [z0 - 0.05, z0 + 2.75]) { pole(g, sx * (half - 0.55), floor, ceil, zz, M.steel); box(g, 0.5, 0.6, 0.04, x, -0.55, zz, mat(0xdfe5e9, { transparent: true, opacity: 0.5 })); }
      for (const dir of [-1, 1]) {   // 문: 두 짝 미닫이(창 달린 스테인리스) — 역에 서면 승강장 쪽(오른쪽)이 열려요
        const leaf = new THREE.Group(); box(leaf, 0.05, 0.995, 0.65, 0, -0.4775, 0, M.steel); box(leaf, 0.05, 0.155, 0.65, 0, 0.8975, 0, M.steel); for (const e of [-1, 1]) box(leaf, 0.05, 0.8, 0.115, 0, 0.42, e * 0.2675, M.steel);   // 문짝: 창 둘레만 스테인리스(창은 뚫려 있어요)
        box(leaf, 0.012, 0.8, 0.42, 0, 0.42, 0, M.dglass); for (const e of [-1, 1]) { box(leaf, 0.06, 0.035, 0.44, 0, 0.42 + e * 0.4, 0, M.rubber); box(leaf, 0.06, 0.8, 0.035, 0, 0.42, e * 0.21, M.rubber); }   // 옅은 유리 + 검은 고무 틀
        box(leaf, 0.07, 1.95, 0.03, 0, 0, -dir * 0.31, mat(0x20262b));
        leaf.userData.dyn = true; leaf.position.set(sx * (half + 0.0), floor + 0.985, z0 + 3.45 + dir * 0.325); g.add(leaf); g.userData.leaves.push({ o: leaf, z: leaf.position.z, dir, side: sx });
      }
      box(g, 0.12, 0.16, 1.3, sx * (half - 0.02), ceil - 0.16, z0 + 3.45, M.line);
      if (c < 2) { const strip = board("●━━●━━●━━●━━●━━●━━●", 1.2, 0.1, "#ffffff", "#" + new THREE.Color(color).getHexString()); strip.rotation.y = -sx * Math.PI / 2; strip.position.set(sx * (half - 0.09), ceil - 0.34, z0 + 3.45); g.add(strip); }   // 문 위 노선 띠
      box(g, 0.02, 0.012, 1.3, sx * (half - 0.25), floor + 0.008, z0 + 3.45, mat(0xf2c21b));   // 문 앞 노란 선
      if (c < 2) for (let n = 0; n < 2; n++) { const ad = ads[(Math.round(z0) + n + (sx > 0 ? 2 : 0)) % ads.length], p = board(ad[2], 1.1, 0.24, ad[0], ad[1]); p.rotation.y = -sx * Math.PI / 2; p.position.set(sx * (half - 0.07), 0.8, z0 + 0.7 + n * 1.3); g.add(p); }   // 창 위 알림판
    }
    for (const x of [-0.62, 0.62]) { bar(g, x, ceil - 0.2, z0, z0 + 2.7, M.steel); for (let z = z0 + 0.2; z < z0 + 2.7; z += 0.42) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.014, 6, 14), M.strap); r.position.set(x, ceil - 0.45, z); g.add(r); box(g, 0.025, 0.2, 0.025, x, ceil - 0.3, z, M.strap); } }
    pole(g, 0, floor, ceil, z0 + 3.45, M.steel, 0.026);
    const lcd = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.28), infoM); lcd.rotation.y = Math.PI; lcd.position.set(0, ceil - 0.2, z0 + 2.75); g.add(lcd); box(g, 0.96, 0.34, 0.05, 0, ceil - 0.2, z0 + 2.78, M.dark);   // 천장 안내 화면(다음 역)
  }
  if (c === 0) { human(g, -1.1, floor, 3.6, Math.PI / 2, 83, "stand"); human(g, 1.1, floor, 8.75, -Math.PI / 2, 19, "stand"); human(far(g), -1.1, floor, 12.05, Math.PI / 2, 47, "stand"); }   // 서 있는 손님: 문 옆 기둥 쪽(통로를 막지 않게)
  if (c === cars - 1) { box(g, half * 2, ceil - floor, 0.1, 0, (floor + ceil) / 2, back, M.wall); box(g, half * 2 - 0.5, 1.0, 0.05, 0, 0.15, back - 0.07, mat(0x232a30)); }   // 맨 뒤 칸: 뒤쪽 운전실 창
  else gangway(back - 0.06);
  return g;
}
function trainDoorTex() {   // 스테인리스 두 짝 미닫이: 위에 세로로 긴 창, 가운데 고무, 문 둘레 틀
  return canvasTex(128, 256, (x, W, H) => {
    const g = x.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "#b9c0c6"); g.addColorStop(0.5, "#dfe4e8"); g.addColorStop(1, "#b4bbc1"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    for (const ox of [12, W / 2 + 8]) { const w = x.createLinearGradient(0, 30, 0, 130); w.addColorStop(0, "#5d7386"); w.addColorStop(0.4, "#202b34"); w.addColorStop(1, "#11171c"); x.fillStyle = "#2a3036"; x.fillRect(ox - 3, 27, W / 2 - 14, 106); x.fillStyle = w; x.fillRect(ox, 30, W / 2 - 20, 100); }
    x.fillStyle = "#1a1e22"; x.fillRect(W / 2 - 2, 0, 4, H); x.fillStyle = "#6f777e"; x.fillRect(0, 0, 4, H); x.fillRect(W - 4, 0, 4, H); x.fillRect(0, 0, W, 4);
  });
}
function trainFaceTex(T, color, name) {   // 앞 얼굴: 노선 색 가면 + 큰 앞 유리(가운데 문 있는 칸은 세 칸) + 행선 표시 + 전조등
  return canvasTex(256, 256, (x, W, H) => {
    x.fillStyle = new THREE.Color(T.mask).getStyle(); x.fillRect(0, 0, W, H);
    const wg = x.createLinearGradient(0, 30, 0, 140); wg.addColorStop(0, "#6c8396"); wg.addColorStop(0.45, "#1d2730"); wg.addColorStop(1, "#0c1115"); x.fillStyle = wg;
    x.beginPath(); x.moveTo(18, 140); x.lineTo(26, 38); x.quadraticCurveTo(W / 2, 22, W - 26, 38); x.lineTo(W - 18, 140); x.closePath(); x.fill();
    if (T.panes === 3) { x.fillStyle = new THREE.Color(T.mask).getStyle(); x.fillRect(84, 30, 7, 112); x.fillRect(W - 91, 30, 7, 112); } else { x.fillStyle = "#0a0d10"; x.fillRect(W / 2 - 3, 32, 6, 108); }
    x.fillStyle = "#0b0b0b"; x.fillRect(W / 2 - 62, 42, 124, 26); x.fillStyle = "#ffb000"; x.font = "800 18px sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; let px = 18; while (x.measureText(name).width > 116 && px > 9) { px--; x.font = `800 ${px}px sans-serif`; } x.fillText(name, W / 2, 56);
    x.fillStyle = new THREE.Color(T.band ?? color).getStyle(); x.fillRect(0, 160, W, 16);
    for (const cx of [44, W - 44]) { x.fillStyle = "#f4f8fb"; x.beginPath(); x.ellipse(cx, 200, 22, 10, 0, 0, Math.PI * 2); x.fill(); x.fillStyle = "#c62a20"; x.fillRect(cx - 18, 220, 36, 6); }
    x.fillStyle = "#1a1f24"; x.fillRect(W / 2 - 30, 232, 60, 24);
  });
}
function trainOutside(color, style, name, cars = 1) {   // 겉모습: 은빛·흰 차체(둥근 지붕) + 노선 색 띠 + 기둥 있는 창 + 창 달린 스테인리스 문 + 앞 얼굴, 칸 수만큼 이어 붙여요
  const T = THEMES[style] || THEMES.metro, root = new THREE.Group(), L = CAR_LEN - 0.5, W = 2.9, Y0 = 0.86, TOPY = 3.62, R = 0.5, bs = 0.05;
  const B = mat(T.body), D = mat(0x161b20), band = mat(T.band ?? color), grey = mat(0x3a4046), roofM = mat(0xaeb5bb);
  // 단면(둥근 지붕 모서리)을 칸 길이만큼 밀어 낸 몸통
  const sh = new THREE.Shape(), hw = W / 2 - bs; sh.moveTo(-hw, Y0); sh.lineTo(hw, Y0); sh.lineTo(hw, TOPY - R); sh.quadraticCurveTo(hw, TOPY - bs, hw - R, TOPY - bs); sh.lineTo(-hw + R, TOPY - bs); sh.quadraticCurveTo(-hw, TOPY - bs, -hw, TOPY - R); sh.closePath();
  const bodyGeo = new THREE.ExtrudeGeometry(sh, { depth: L - 2 * bs, bevelEnabled: true, bevelThickness: bs, bevelSize: bs, bevelSegments: 2, curveSegments: 8 }); bodyGeo.translate(0, 0, -(L - 2 * bs) / 2);
  const doorZ = [-4.2, 0, 4.2], DW = 1.3, WL = 1.98, WH = 3.02;   // 실내 문(DOOR_Z)과 같은 간격 — 칸 가운데가 가운데 문
  const glassM = new Map(), segs = []; let a = -L / 2 + 0.7; for (const z of doorZ) { segs.push([a, z - DW / 2 - 0.25]); a = z + DW / 2 + 0.25; } segs.push([a, L / 2 - 0.7]);
  const doorM = new THREE.MeshLambertMaterial({ map: trainDoorTex() });
  // 앞·뒤 얼굴: 몸통 단면과 같은 둥근 모양의 판(지붕 모서리까지 둥글게) — 무늬 좌표는 판 크기에 맞춰 0~1 로
  const faceGeo = new THREE.ShapeGeometry(sh, 8), fu = faceGeo.attributes.uv, fp = faceGeo.attributes.position; for (let i = 0; i < fu.count; i++) fu.setXY(i, (fp.getX(i) + hw) / (2 * hw), (fp.getY(i) - Y0) / (TOPY - bs - Y0));
  const faceM = new THREE.MeshBasicMaterial({ map: trainFaceTex(T, color, name), side: THREE.DoubleSide });
  const plane = (g, w, h, m, x, y, z, ry) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.position.set(x, y, z); p.rotation.y = ry; g.add(p); return p; };
  for (let c = 0; c < cars; c++) {
    const g = new THREE.Group(); g.position.z = c * CAR_LEN; root.add(g);
    g.add(new THREE.Mesh(bodyGeo, B));
    for (const sx of [-1, 1]) {
      const X = sx * (W / 2 + 0.006), ry = sx * Math.PI / 2;
      plane(g, L - 0.3, 0.2, band, X, 1.72, 0, ry); plane(g, L - 0.3, 0.08, band, X, 3.22, 0, ry);   // 노선 색 띠(창 아래 굵게, 창 위 가늘게)
      for (const [z0, z1] of segs) { const key = Math.round((z1 - z0) * 100); const m = glassM.get(key) || glassM.set(key, new THREE.MeshLambertMaterial({ map: glassTex(z1 - z0, WH - WL, 1.15) })).get(key); plane(g, z1 - z0, WH - WL, m, X, (WL + WH) / 2, (z0 + z1) / 2, ry); }   // 같은 길이의 창은 그림 한 장을 같이 써요
      for (const z of doorZ) { plane(g, DW, 1.96, doorM, X + sx * 0.002, Y0 + 0.08 + 0.98, z, ry); plane(g, DW + 0.1, 0.05, grey, X + sx * 0.003, Y0 + 2.1, z, ry); }
      for (const z of [-5.6, 5.6]) { box(g, 0.14, 0.4, 2.7, sx * 1.0, 0.55, z, grey); for (const dz of [-0.85, 0.85]) { wheel(g, sx * 0.76, 0.42, z + dz, 0.42); box(g, 0.2, 0.24, 0.34, sx * 1.0, 0.5, z + dz, D); } box(g, 0.22, 0.26, 0.5, sx * 1.02, 0.78, z, mat(0x4a5258)); }   // 대차: 바퀴는 선로 위(궤간 1.435 m) · 바깥 옆틀 · 축 상자 · 공기 스프링
    }
    for (const z of [-3.4, 0, 3.4]) box(g, W - 0.9, 0.42, 2.4, 0, Y0 - 0.22, z, D);   // 바닥 밑 기기 상자
    box(g, 1.9, 0.26, 3.4, 0, TOPY + 0.1, -L / 4, roofM); box(g, 1.9, 0.26, 3.4, 0, TOPY + 0.1, L / 4, roofM);   // 지붕 냉방기
    if (c < cars - 1) box(g, W - 0.6, 2.3, 0.56, 0, 2.2, L / 2 + 0.25, D);   // 칸 사이 주름막
    if (c === 0) { const f = new THREE.Mesh(faceGeo, faceM); f.position.z = -L / 2 - bs - 0.004; f.rotation.y = Math.PI; g.add(f); box(g, W - 0.2, 0.16, 0.2, 0, Y0 - 0.05, -L / 2 - 0.05, grey); box(g, 0.5, 0.36, 0.26, 0, 0.6, -L / 2 - 0.12, D); }   // 앞 얼굴 · 스커트 · 연결기
    if (c === cars - 1) { const f = new THREE.Mesh(faceGeo, faceM); f.position.z = L / 2 + bs + 0.004; g.add(f); }
  }
  return root;
}

// ── 지하: 터널과 승강장 ──────────────────────────────────────────────────────
// 지하 구간에서는 지도를 가리고(검은 바탕) 터널을 그려요. 터널 벽의 등·기둥은 10 m 마다 되풀이되고, 달리는 만큼 뒤로 흘러가요.
// 승강장은 인천 지하철 역 사진(스크린도어·역 이름판·기둥·천장 등)을 보고 한 가지 꼴로 만들고, 역 이름판만 역마다 바꿔요.
let tunnel = null, platform = null, env = { under: 0, want: 0, dz: null, key: "", run: 0 };
const TW = 4.6, TH = 4.3;   // 터널 반 너비(복선), 천장 높이(눈에서)
function buildTunnel(roadMode = false) {   // roadMode: 찻길 터널(선로 대신 길바닥이 보이고, 등은 주황빛)
  const g = new THREE.Group(), wall = new THREE.MeshLambertMaterial({ color: 0x4a4f54 }), dark = new THREE.MeshLambertMaterial({ color: 0x2a2d31 }), railM = new THREE.MeshLambertMaterial({ color: 0x8b9298 });
  const L = 320, zc = -L / 2 + 80, cx = -1.9;   // 우리 열차는 오른쪽 선로, 터널 가운데는 왼쪽으로 1.9 m
  if (!roadMode) box(g, TW * 2, 0.2, L, cx, -2.45, zc, dark); box(g, TW * 2, 0.2, L, cx, TH - 2.3 + 0.1 + (roadMode ? 1.2 : 0), zc, wall);
  for (const sx of [-1, 1]) box(g, 0.2, TH + 0.4, L, cx + sx * TW, (TH - 2.3 - 2.35) / 2, zc, wall).name = "side";
  if (!roadMode) for (const tx of [0, -3.8]) { for (const r of [-0.72, 0.72]) box(g, 0.08, 0.14, L, tx + r, -2.28, zc, railM); box(g, 2.5, 0.12, L, tx, -2.38, zc, new THREE.MeshLambertMaterial({ color: 0x55595d })); }
  const rep = new THREE.Group(); rep.name = "rep"; g.add(rep);
  const lamp = new THREE.MeshBasicMaterial({ color: roadMode ? 0xffb347 : 0xfff3c4 }), cable = new THREE.MeshLambertMaterial({ color: 0x1c1e21 });
  box(g, 0.7, 0.12, L, cx + TW - 0.45, -1.55, zc, wall).name = "side";   // 대피 통로
  for (let z = 80; z > -L + 80; z -= 10) {
    if (Math.round(z / 10) % 4 === 0) { box(rep, 0.14, 0.5, 0.2, cx + TW - 0.3, 0.3, z - 7, cable); box(rep, 0.05, 0.1, 0.1, cx + TW - 0.36, 0.42, z - 7.11, new THREE.MeshBasicMaterial({ color: 0x35e06a })); const km = board(`${Math.abs(Math.round(z / 10)) % 9 + 1}00`, 0.5, 0.22, "#f2f2ee", "#15181b"); km.rotation.y = -Math.PI / 2; km.position.set(cx + TW - 0.12, -0.6, z - 3); rep.add(km); }   // 신호등(초록) · 거리 표지
    for (const sx of [-1, 1]) { box(rep, 0.12, 0.1, 0.5, cx + sx * (TW - 0.12), 0.9, z, lamp); box(rep, 0.26, TH + 0.3, 0.3, cx + sx * (TW - 0.1), (TH - 2.3 - 2.35) / 2, z - 5, wall); }
    if (!roadMode) box(rep, 0.25, TH + 0.2, 0.25, cx, (TH - 2.3 - 2.35) / 2, z - 2.5, wall);   // 두 선로 사이 기둥
    else for (const sx of [-1, 1]) box(rep, 0.1, 0.08, 4, cx + sx * (TW - 0.14), 2.2, z, lamp);   // 찻길 터널: 벽 위쪽 긴 주황 등
    box(rep, TW * 2, 0.25, 0.3, cx, TH - 2.45, z - 5, wall);
  }
  for (const y of [0.2, 0.0, -0.2]) box(g, 0.06, 0.06, L, cx + TW - 0.16, y, zc, cable).name = "side";
  if (!roadMode) for (const tx of [0, -3.8]) box(g, 0.05, 0.05, L, tx, TH - 2.75, zc, cable);   // 전차선
  return g;
}
function sign(text, sub, color, w, h) {   // 역 이름판: 흰 바탕 + 노선 색 띠 + 큰 역 이름 + 앞뒤 역
  const c = document.createElement("canvas"); c.width = 512; c.height = Math.round((512 * h) / w); const x = c.getContext("2d"), H = c.height;
  x.fillStyle = "#ffffff"; x.fillRect(0, 0, 512, H); x.fillStyle = color; x.fillRect(0, H * 0.72, 512, H * 0.28);
  x.fillStyle = "#111"; x.textAlign = "center"; x.textBaseline = "middle"; let px = H * 0.5; x.font = `800 ${px}px sans-serif`; while (x.measureText(text).width > 470 && px > 10) { px -= 2; x.font = `800 ${px}px sans-serif`; }
  x.fillText(text, 256, H * 0.38); if (sub) { x.fillStyle = "#fff"; x.font = `700 ${H * 0.17}px sans-serif`; x.fillText(sub, 256, H * 0.86); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t }));
}
function buildPlatform(name, prev, next, color, cars = 8, open = false) {   // open: 지상 역 — 벽 대신 울타리, 지붕만 있어요   // 오른쪽 승강장(z: 앞 -10 ~ 뒤 110) + 건너편 승강장
  const g = new THREE.Group(), tile = new THREE.MeshLambertMaterial({ map: tileTex("#ece9e1", "#cfcbc0", 240, 9) }), floorM = mat(0xcfd2d4), floorTop = new THREE.MeshLambertMaterial({ map: tileTex("#dfe1e2", "#c3c7ca", 9, 200) }), steel = mat(0xc9d0d5), glass = mat(0xbfe6ff, { transparent: true, opacity: 0.16 }), band = mat(color), lampM = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const z0 = -10, z1 = Math.max(cars * CAR_LEN, 70) + 8, L = z1 - z0;   // 승강장은 열차보다 조금 길어요
  const zc = (z0 + z1) / 2, sub = `${prev || ""}  ◀   ▶  ${next || ""}`.trim();
  for (const side of [1, -1]) {
    const px = side > 0 ? 1.62 : -5.42, dir = side;   // 승강장 끝(스크린도어) x, 바깥쪽 방향
    box(g, 5.2, 1.1, L, px + dir * 2.6, -1.85, zc, floorM); box(g, 5.2, 0.04, L, px + dir * 2.6, -1.29, zc, floorTop);
    box(g, 0.5, 0.045, L, px + dir * 0.55, -1.285, zc, mat(0xf2c21b));   // 노란 점자 안전선
    if (open) { box(g, 0.06, 1.25, L, px + dir * 5.2, -0.66, zc, steel); box(g, 0.08, 0.12, L, px + dir * 5.2, 0.0, zc, band); for (let z = z0 + 6; z < z1; z += 12) box(g, 0.14, TH - 1.05, 0.14, px + dir * 5.1, (TH - 2.3 - 1.27) / 2 - 0.02, z + 4, steel); }
    else { box(g, 0.2, TH + 0.4, L, px + dir * 5.2, (TH - 2.3 - 2.35) / 2, zc, tile); box(g, 0.21, 0.5, L, px + dir * 5.19, -0.2, zc, band); }   // 벽 타일 + 노선 색 띠
    box(g, 5.4, 0.2, L, px + dir * 2.6, TH - 2.3 - 0.2, zc, mat(0xf4f5f6));
    for (const lx of [1.3, 3.6]) box(g, 0.18, 0.05, L - 2, px + dir * lx, TH - 2.62, zc, lampM);   // 천장 등 두 줄
    box(g, 0.12, 0.5, L, px, TH - 2.9, zc, band); box(g, 0.1, 0.12, L, px, 0.72, zc, steel);   // 스크린도어 윗틀
    const doorsZ = []; for (let c = 0; c < cars; c++) for (const d of DOOR_Z) doorsZ.push(c * CAR_LEN + d);   // 스크린도어: 열차 문과 똑같은 자리에(칸마다 문 셋)
    { const w0 = doorsZ[0] - 0.78 - z0, g0 = new THREE.Mesh(new THREE.PlaneGeometry(w0, 2.0), glass); g0.rotation.y = Math.PI / 2; g0.position.set(px, -0.28, z0 + w0 / 2); g.add(g0); }
    for (let di = 0; di < doorsZ.length; di++) { const zd = doorsZ[di], gw = (doorsZ[di + 1] ?? z1 + 0.78) - zd - 1.56, gz = zd + 0.78 + gw / 2;
      box(g, 0.1, 2.05, 0.12, px, -0.28, zd - 0.78, steel); box(g, 0.1, 2.05, 0.12, px, -0.28, zd + 0.78, steel);
      const gl = new THREE.Mesh(new THREE.PlaneGeometry(gw, 2.0), glass); gl.rotation.y = Math.PI / 2; gl.position.set(px, -0.28, gz); g.add(gl); box(g, 0.06, 0.05, gw, px, -0.5, gz, steel);
      for (const d of [-1, 1]) { const leaf = new THREE.Group(), pl = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 2.0), glass); pl.rotation.y = Math.PI / 2; leaf.add(pl); box(leaf, 0.05, 2.0, 0.04, 0, 0, -d * 0.35, steel); box(leaf, 0.05, 0.06, 0.72, 0, -0.3, 0, band); leaf.userData.dyn = true; leaf.position.set(px, -0.28, zd + d * 0.37); g.add(leaf); if (side > 0) (g.userData.leaves ||= []).push({ o: leaf, z: leaf.position.z, dir: d }); }
      box(g, 0.11, 0.1, 1.5, px, 0.78, zd, band);
    }
    for (let z = z0 + 6; z < z1; z += 12) {
      box(g, 0.5, TH + 0.2, 0.5, px + dir * 2.6, (TH - 2.3 - 2.35) / 2, z, tile); box(g, 0.52, 0.3, 0.52, px + dir * 2.6, 0.2, z, band);   // 기둥
      const s1 = sign(name, sub, color, 2.6, 0.75); s1.rotation.y = -dir * Math.PI / 2; s1.position.set(px + dir * 5.08, 0.55, z + 4); g.add(s1);   // 벽 역 이름판
      const s2 = sign(name, "", color, 1.5, 0.42); s2.rotation.y = -dir * Math.PI / 2; s2.position.set(px - dir * 0.07, 0.98, z + 3.25); g.add(s2);       // 스크린도어 위 이름판(선로 쪽)
      const ex = board("나가는 곳  Exit ↗", 1.7, 0.36, "#f6c915", "#15181b"); ex.position.set(px + dir * 2.6, 1.2, z + 2); ex.rotation.y = Math.PI; g.add(ex); const ex2 = ex.clone(); ex2.rotation.y = 0; ex2.position.z += 0.02; g.add(ex2);   // 천장에 달린 나가는 곳 안내판(앞뒤)
      if (z % 24 < 12) { const led = board(next ? `${next} 방면` : "종착역", 1.9, 0.34, "#0a0d10", "#ffb000", "이번 열차  곧 도착"); led.position.set(px + dir * 1.2, 1.25, z + 5); led.rotation.y = Math.PI; g.add(led); const l2 = led.clone(); l2.rotation.y = 0; l2.position.z += 0.02; g.add(l2); box(g, 0.9, 1.8, 0.6, px + dir * 4.75, -0.37, z + 10.5, mat(0xd8382e)); box(g, 0.02, 1.0, 0.5, px + dir * 4.29, -0.1, z + 10.5, new THREE.MeshBasicMaterial({ color: 0xeaf6ff })); }   // 도착 안내 전광판 · 자판기
      box(g, 1.6, 0.08, 0.45, px + dir * 4.5, -0.85, z + 8, mat(0x8a6a48)); box(g, 1.6, 0.4, 0.06, px + dir * 4.5, -1.07, z + 8, steel);   // 의자
      if (z + 2.2 < -9 || z + 2.2 > 8) { human(z > 40 || side < 0 ? far(g) : g, px + dir * 1.5, -1.27, z + 2.2, dir > 0 ? -Math.PI / 2 : Math.PI / 2, z * 1.7 + side, "stand"); if (z % 24 < 12) human(g, px + dir * 1.9, -1.27, z + 6.4, dir > 0 ? -Math.PI / 2 + 0.5 : Math.PI / 2 - 0.5, z * 2.3 + side + 5, "stand"); }   // 기다리는 사람
    }
  }
  g.userData.walkers = [mover(g, 91, [3.4, -1.27, 3.2], [1.7, -1.27, 4.0], "in"), mover(g, 23, [3.0, -1.27, 9.4], [1.7, -1.27, 8.3], "in"), mover(g, 65, [1.9, -1.27, 4.3], [4.6, -1.27, 12], "out"), mover(g, 38, [1.9, -1.27, 8.0], [4.4, -1.27, -6], "out")];
  return g;
}
// 버스 정류장: 보도·쉘터(지붕·유리벽·의자)·정류장 표지판·기다리는 사람. 버스 오른쪽(문 쪽)에 서요.
function buildBusStop(name) {
  const g = new THREE.Group(), steel = mat(0x6f7780), glass = mat(0xbfe6ff, { transparent: true, opacity: 0.2 }), y0 = -2.18;
  box(g, 3.4, 0.16, 26, 2.9, y0, 0, mat(0xc9ccce)); box(g, 0.2, 0.18, 26, 1.25, y0, 0, mat(0x9aa0a5));   // 보도 + 연석
  for (let z = -12; z < 13; z += 1) box(g, 0.4, 0.165, 0.4, 1.7, y0 + 0.003, z, mat(0xf2c21b));   // 노란 점자 블록
  for (const z of [-1.9, 1.9]) for (const x of [2.5, 4.0]) box(g, 0.08, 2.4, 0.08, x, y0 + 1.28, z, steel);
  box(g, 1.9, 0.08, 4.4, 3.25, y0 + 2.5, 0, mat(0x2f6dd0)); box(g, 1.8, 0.03, 4.3, 3.25, y0 + 2.45, 0, mat(0xf4f5f6));   // 지붕
  const back = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 1.9), glass); back.rotation.y = -Math.PI / 2; back.position.set(4.02, y0 + 1.15, 0); g.add(back);
  box(g, 0.45, 0.07, 2.6, 3.7, y0 + 0.55, 0.3, mat(0x8a6a48)); for (const z of [-0.8, 1.4]) box(g, 0.4, 0.45, 0.06, 3.7, y0 + 0.3, z, steel);   // 의자
  const info = board(name, 1.5, 0.42, "#ffffff", "#15181b", "버스 정류장"); info.rotation.y = -Math.PI / 2; info.position.set(3.98, y0 + 1.75, 0); g.add(info);
  box(g, 0.07, 2.7, 0.07, 1.85, y0 + 1.4, -3.2, steel); const pole = board("BUS", 0.5, 0.5, "#2456c8", "#ffffff"); pole.position.set(1.85, y0 + 2.55, -3.16); pole.rotation.y = Math.PI; g.add(pole); const p2 = pole.clone(); p2.rotation.y = 0; p2.position.z -= 0.08; g.add(p2);
  human(g, 3.7, y0 + 0.59, 0.9, -Math.PI / 2, 31, "sit"); human(g, 3.0, y0 + 0.08, -1.2, -Math.PI / 2 - 0.4, 12, "stand"); human(far(g), 3.3, y0 + 0.08, 2.6, -Math.PI / 2 + 0.3, 57, "stand");
  g.userData.walkers = [mover(g, 44, [2.4, y0 + 0.08, -4.6], [0.95, y0 + 0.08, -3.4], "in"), mover(g, 71, [1.1, y0 + 0.08, 2.9], [3.2, y0 + 0.08, 7.5], "out")];   // 앞문으로 타는 사람 · 뒷문으로 내린 사람
  return g;
}
// 움직이는 사람: 문이 열리면 타러 걸어오거나(in), 내려서 걸어가요(out)
function mover(parent, seed, from, to, kind) {
  const o = human(parent, from[0], from[1], from[2], Math.atan2(to[0] - from[0], to[2] - from[2]), seed, "stand", { noLegs: true }), legs = [];
  for (const sx of [-1, 1]) { const p = new THREE.Group(); p.position.set(sx * 0.085, 0.84, 0); limb(p, [0, 0, 0], [0.005, -0.77, 0.01], 0.068, o.userData.mats.pants); part(p, "box", null, o.userData.mats.shoe, 0.005, -0.805, 0.05, 0.09, 0.07, 0.23); p.userData.dyn = true; o.add(p); legs.push(p); }   // 엉덩이를 축으로 흔드는 다리
  bake(o); legs.forEach((p) => bake(p)); o.userData.dyn = true; o.visible = false;
  return { o, legs, from, to, kind, t: 0 };
}
function moveWalkers(list, open, dt) {
  for (const w of list || []) {
    if (open > 0.4) w.t = Math.min(1, w.t + dt / (w.kind === "in" ? 1.6 : 3.2)); else if (open < 0.05) w.t = 0;
    const u = w.t, on = open > 0.4 && (w.kind === "in" ? u < 0.98 : u > 0.02 && u < 1); w.o.visible = on; if (!on) continue;
    const step = u * (w.kind === "in" ? 16 : 34); w.o.position.set(w.from[0] + (w.to[0] - w.from[0]) * u, w.from[1] + Math.abs(Math.sin(step)) * 0.03, w.from[2] + (w.to[2] - w.from[2]) * u);
    w.legs[0].rotation.x = Math.sin(step) * 0.55; w.legs[1].rotation.x = -Math.sin(step) * 0.55;   // 걸음
  }
}
// 찻길(버스 탈 때): 버스가 갈 진짜 길 모양(노선 선)을 따라 휘는 아스팔트·차선·연석·보도. 가로등과 가로수는 길을 따라 서요.
// transit.js 가 5 m 간격의 앞길 점들(버스 기준 좌표)과 차로 수(지도 도로 등급으로 어림)를 프레임마다 알려 줘요.
let road = null;
const RN = 57, LANE = 3.2, EDGE = 1.25, WALK = 3.3;   // 점 수(뒤 20 m ~ 앞 260 m), 차로 너비, 버스 기준 오른쪽 길 끝, 보도 너비
function laneTex(n) {   // 차로 수에 맞는 길바닥 그림: 흰 가장자리 줄, 노란 중앙선 두 줄, 차로 사이 흰 점선(12 m 마다 되풀이)
  const t = canvasTex(512, 256, (x, W, H) => {
    x.fillStyle = "#474c52"; x.fillRect(0, 0, W, H); const px = W / (2 * n * LANE);   // 1 m 가 몇 픽셀
    x.fillStyle = "#f1f2f2"; x.fillRect(0.25 * px, 0, 0.14 * px, H); x.fillRect(W - 0.39 * px, 0, 0.14 * px, H);
    x.fillStyle = "#f2c21b"; x.fillRect(W / 2 - 0.2 * px, 0, 0.12 * px, H); x.fillRect(W / 2 + 0.08 * px, 0, 0.12 * px, H);
    x.fillStyle = "#f1f2f2"; for (let j = 1; j < 2 * n; j++) if (j !== n) x.fillRect((j / (2 * n)) * W - 0.06 * px, 0, 0.12 * px, H / 2);
  });
  t.wrapT = THREE.RepeatWrapping; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t;
}
function ribbon(material) {   // 길을 따라가는 띠(점마다 왼쪽·오른쪽 꼭짓점)
  const g = new THREE.BufferGeometry(), idx = [];
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(RN * 6), 3)); g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(RN * 4), 2)); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(RN * 6).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
  for (let k = 0; k < RN - 1; k++) idx.push(k * 2, k * 2 + 1, k * 2 + 2, k * 2 + 1, k * 2 + 3, k * 2 + 2);
  g.setIndex(idx); const m = new THREE.Mesh(g, material); m.frustumCulled = false; return m;
}
function buildRoad() {
  const g = new THREE.Group(), walk = new THREE.MeshLambertMaterial({ color: 0xc9ccce, side: THREE.DoubleSide }), curb = new THREE.MeshLambertMaterial({ color: 0x9aa0a5, side: THREE.DoubleSide });
  const R = { g, lanes: 0, tex: {}, surf: ribbon(new THREE.MeshLambertMaterial({ side: THREE.DoubleSide })), walkR: ribbon(walk), walkL: ribbon(walk), curbR: ribbon(curb), curbL: ribbon(curb), lamps: [], trees: [] };
  g.add(R.surf, R.walkR, R.walkL, R.curbR, R.curbL);
  // 다리 난간, 터널 벽·천장·주황 등: 길을 따라 굽어요. 다리·터널이 아닌 곳에서는 접혀서 안 보여요.
  const railM = new THREE.MeshLambertMaterial({ color: 0xd9dde0, side: THREE.DoubleSide }), tw = new THREE.MeshLambertMaterial({ color: 0x70767c, side: THREE.DoubleSide }), tc = new THREE.MeshLambertMaterial({ color: 0x3c4146, side: THREE.DoubleSide }), tl = new THREE.MeshBasicMaterial({ color: 0xffb347, side: THREE.DoubleSide }), tt = new THREE.MeshLambertMaterial({ color: 0xe9ecec, side: THREE.DoubleSide });
  Object.assign(R, { railR: ribbon(railM), railL: ribbon(railM), wallR: ribbon(tw), wallL: ribbon(tw), tileR: ribbon(tt), tileL: ribbon(tt), roof: ribbon(tc), glowR: ribbon(tl), glowL: ribbon(tl) });
  g.add(R.railR, R.railL, R.wallR, R.wallL, R.tileR, R.tileL, R.roof, R.glowR, R.glowL);
  const lamp = new THREE.Group(), pm = mat(0x5b6167); box(lamp, 0.12, 5.2, 0.12, 0, 2.6, 0, pm); box(lamp, 1.3, 0.08, 0.1, -0.6, 5.15, 0, pm); box(lamp, 0.5, 0.1, 0.22, -1.15, 5.1, 0, mat(0xfff3c4, { emissive: 0xfff0b0, emissiveIntensity: 0.5 })); bake(lamp);
  // 가로수: 줄기가 3 m 쯤 곧게 올라가고 잎은 그 위에 둥글게(버스 창 높이를 가리지 않아요)
  const tree = new THREE.Group(); box(tree, 1.2, 0.04, 1.2, 0, 0.02, 0, mat(0x34383c)); tree3(tree, 0, 0, 0, 3, 3.0);   // 쇠 덮개(가로수 보호판) + 나무
  bake(tree);
  for (let k = 0; k < 20; k++) { const o = lamp.clone(); g.add(o); R.lamps.push(o); }
  for (let k = 0; k < 40; k++) { const o = tree.clone(); g.add(o); R.trees.push(o); }
  return R;
}
// pts: [x, z] 가 RN 개 (버스 기준, 오른쪽 +x · 앞 -z), s0: 첫 점이 노선 처음부터 몇 m 인지(차선·가로수가 땅에 붙어 있게), lanes: 한쪽 차로 수
function updateRoad(pts, s0, lanes, tunnels, bridges) {   // tunnels·bridges: [[시작 m, 끝 m]…] 노선 거리 기준. 그 구간에서만 터널 벽·다리 난간이 서요.
  const R = road; if (!R) return; const y = -2.27, rail = 0.15;
  const inAny = (list, s) => Boolean(list) && list.some(([a, b]) => s >= a && s <= b), kindAt = (s) => (inAny(tunnels, s) ? 2 : inAny(bridges, s) ? 1 : 0);
  const kind = new Uint8Array(RN); let anyT = false, anyB = false; for (let k = 0; k < RN; k++) { kind[k] = kindAt(s0 + k * 5); anyT ||= kind[k] === 2; anyB ||= kind[k] === 1; }
  if (lanes !== R.lanes) { R.lanes = lanes; R.surf.material.map = R.tex[lanes] ||= laneTex(lanes); R.surf.material.needsUpdate = true; }
  const left = EDGE - 2 * lanes * LANE, nx = new Float32Array(RN), nz = new Float32Array(RN);
  for (let k = 0; k < RN; k++) { const a = Math.max(0, k - 1), b = Math.min(RN - 1, k + 1), tx = pts[b * 2] - pts[a * 2], tz = pts[b * 2 + 1] - pts[a * 2 + 1], l = Math.hypot(tx, tz) || 1; nx[k] = -tz / l; nz[k] = tx / l; }   // 가는 방향의 오른쪽
  const put = (mesh, o0, y0, o1, y1, uv, only) => {   // only: 이 종류(1 다리·2 터널·0 보통 길)인 점에서만 펴고, 나머지는 접어요
    const p = mesh.geometry.attributes.position.array, u = mesh.geometry.attributes.uv.array;
    for (let k = 0; k < RN; k++) { const x = pts[k * 2], z = pts[k * 2 + 1]; p[k * 6] = x + nx[k] * o0; p[k * 6 + 1] = y0; p[k * 6 + 2] = z + nz[k] * o0; const on = only == null || kind[k] === only; p[k * 6 + 3] = x + nx[k] * (on ? o1 : o0); p[k * 6 + 4] = on ? y1 : y0; p[k * 6 + 5] = z + nz[k] * (on ? o1 : o0); if (uv) { const v = (s0 + k * 5) / 12; u[k * 4] = 0; u[k * 4 + 1] = v; u[k * 4 + 2] = 1; u[k * 4 + 3] = v; } }
    mesh.geometry.attributes.position.needsUpdate = true; if (uv) mesh.geometry.attributes.uv.needsUpdate = true;
  };
  put(R.surf, left, y, EDGE, y, true); put(R.walkR, EDGE, y + 0.15, EDGE + WALK, y + 0.15, false, 0); put(R.walkL, left, y + 0.15, left - WALK, y + 0.15, false, 0); put(R.curbR, EDGE, y, EDGE, y + rail); put(R.curbL, left, y, left, y + rail);
  for (const m of [R.railR, R.railL]) m.visible = anyB; for (const m of [R.wallR, R.wallL, R.tileR, R.tileL, R.roof, R.glowR, R.glowL]) m.visible = anyT;
  if (anyB) { put(R.railR, EDGE + 0.1, y, EDGE + 0.1, y + 1.15, false, 1); put(R.railL, left - 0.1, y, left - 0.1, y + 1.15, false, 1); }
  if (anyT) {   // 터널은 가는 쪽 차로만 지나는 굴 하나(맞은편은 옆 굴)
    const tr = EDGE + 0.9, tl = EDGE - lanes * LANE - 0.15, top = y + 5.6;
    put(R.wallR, tr, y, tr, top, false, 2); put(R.wallL, tl, y, tl, top, false, 2); put(R.tileR, tr - 0.03, y, tr - 0.03, y + 2.2, false, 2); put(R.tileL, tl + 0.03, y, tl + 0.03, y + 2.2, false, 2);
    put(R.roof, tl, top, tr, top, false, 2); put(R.glowR, tr - 0.05, y + 4.3, tr - 0.05, y + 4.5, false, 2); put(R.glowL, tl + 0.05, y + 4.3, tl + 0.05, y + 4.5, false, 2);
  }
  // 가로등(30 m 마다)·가로수(그 사이 10 m·20 m): 땅에 박힌 자리(노선 거리 기준)에 세워요
  const place = (o, s, off, flip, hide) => { const f = (s - s0) / 5, k = Math.floor(f); if (hide || k < 0 || k >= RN - 1) { o.visible = false; return; } const u = f - k, x = pts[k * 2] + (pts[k * 2 + 2] - pts[k * 2]) * u, z = pts[k * 2 + 1] + (pts[k * 2 + 3] - pts[k * 2 + 1]) * u; o.visible = true; o.position.set(x + nx[k] * off, y + 0.15, z + nz[k] * off); o.rotation.y = Math.atan2(nx[k], nz[k]) - Math.PI / 2 + (flip ? Math.PI : 0); };
  const base = Math.ceil(s0 / 30) * 30;
  for (let j = 0; j < 10; j++) { const kl = kindAt(base + j * 30); place(R.lamps[j * 2], base + j * 30, EDGE + 0.55, false, kl === 2); place(R.lamps[j * 2 + 1], base + j * 30, left - 0.55, true, kl === 2); for (let q = 0; q < 2; q++) { const kt = kindAt(base + j * 30 + 10 + q * 10) > 0; place(R.trees[j * 4 + q * 2], base + j * 30 + 10 + q * 10, EDGE + 1.7, false, kt); place(R.trees[j * 4 + q * 2 + 1], base + j * 30 + 10 + q * 10, left - 1.7, false, kt); } }
  if (traffic) traffic.userData.x = left + (lanes - 0.5) * LANE;   // 맞은편 안쪽 차로
}
let roadPts = null;   // 가장 최근 앞길 점(맞은편 차·신호등을 길 위에 올려놓을 때 써요)
function roadAt(z) { const p = roadPts; if (!p) return null; let k = 0; for (let i = 0; i < RN - 1; i++) { if (p[i * 2 + 1] >= z && p[i * 2 + 3] <= z) { k = i; break; } k = i; } const dz = p[k * 2 + 3] - p[k * 2 + 1], u = Math.abs(dz) < 1e-3 ? 0 : (z - p[k * 2 + 1]) / dz, tx = p[k * 2 + 2] - p[k * 2], l = Math.hypot(tx, dz) || 1; return { x: p[k * 2] + tx * u, nx: -dz / l, nz: tx / l }; }
const roadX = (off, z) => { const r = roadAt(z); return r ? r.x + r.nx * off : off; };
const roadYaw = (z) => { const r = roadAt(z); return r ? Math.atan2(r.nx, r.nz) - Math.PI / 2 : 0; };
// 신호등(버스 탈 때): 길 오른쪽 기둥에서 찻길 위로 팔을 뻗은 세 칸 등
let lightObj = null;
function buildLight() {
  const g = new THREE.Group(), pm = mat(0x4a5057); box(g, 0.16, 6.2, 0.16, 2.4, 0.8, 0, pm); box(g, 4.2, 0.12, 0.12, 0.4, 3.8, 0, pm); box(g, 1.5, 0.5, 0.2, -1.0, 3.8, 0.02, mat(0x15181b));
  g.userData.lamps = [0xff3b30, 0xffc400, 0x34d158].map((c, k) => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.17, 16), new THREE.MeshBasicMaterial({ color: c })); m.position.set(-1.45 + k * 0.45, 3.8, 0.13); g.add(m); m.userData.c = c; return m; });
  for (let k = 0; k < 6; k++) box(g, 0.5, 0.02, 3.2, -4.6 + k * 1.1, -2.24, -4, mat(0xf4f5f6));   // 횡단보도
  box(g, 6.6, 0.02, 0.4, -1.9, -2.24, 1.5, mat(0xf4f5f6));   // 정지선
  return g;
}
// 길 위의 다른 차(버스 탈 때): 맞은편 찻길을 달려와 지나가요
let traffic = null;
function buildTraffic() {
  const g = new THREE.Group(), cols = [0xe9e9e9, 0x2b2f33, 0x9aa3ab, 0x7a1f1f, 0x1f4f8f, 0xf2c21b]; g.userData.cars = [];
  for (let k = 0; k < 5; k++) {
    const c = new THREE.Group(), m = mat(cols[k % cols.length]);
    box(c, 1.8, 0.7, 4.3, 0, 0.6, 0, m); box(c, 1.6, 0.6, 2.3, 0, 1.2, 0.2, mat(0x26303a)); for (const sx of [-1, 1]) for (const z of [-1.4, 1.4]) wheel(c, sx * 0.85, 0.32, z, 0.32);
    for (const sx of [-1, 1]) box(c, 0.3, 0.14, 0.05, sx * 0.6, 0.7, 2.16, mat(0xfff6d8, { emissive: 0xfff0b0, emissiveIntensity: 0.9 }));
    bake(c); c.userData.dyn = true; c.position.set(-4.35, -2.25, -60 - k * 55); g.add(c); g.userData.cars.push(c);
  }
  return g;
}
function fade(obj, a) { obj.visible = a > 0.01; obj.traverse((o) => { const m = o.material; if (!m) return; if (m.userData.o0 === undefined) { m.userData.o0 = m.opacity; m.userData.t0 = m.transparent; } m.opacity = m.userData.o0 * a; m.transparent = a < 0.999 || m.userData.t0; }); }
function killGroup(g) { if (!g) return; scene.remove(g); g.traverse((o) => { o.geometry?.dispose(); o.material?.map?.dispose(); o.material?.dispose(); }); }

// ── 가볍게 그리기 ──────────────────────────────────────────────────────────
// ① 묶어 그리기: 움직이지 않는 조각 수백~수천 개를 재질(색)별로 한 덩어리로 합쳐요 → 그리는 횟수가 수십 번으로 줄어요.
//    움직이는 것(문짝 = userData.dyn, 터널의 흘러가는 조각·옆벽)과 따로 켜고 끄는 묶음(userData.tier)은 그 안에서만 합쳐요.
// ② 먼 사람 묶음(tier "far"): 느린 기기에서는 숨겨요.   ③ 자동 품질: 화면이 버벅이면 해상도 → 먼 사람 순으로 낮춰요.
// 나뭇잎 덩어리: 매끈한 공을 자리마다 조금씩 울퉁불퉁하게 밀고 당겨요(같은 자리는 같은 만큼이라 이음매가 안 갈라져요).
// 꼭짓점 색으로 위는 밝은 초록, 아래는 그늘진 짙은 초록 — 각진 다면체보다 진짜 가로수(느티나무·은행나무) 잎 뭉치처럼 보여요.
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
      if (c.isMesh && !Array.isArray(c.material)) { if (!by.has(c.material)) by.set(c.material, []); by.get(c.material).push(c); gone.push(c); }
      walk(c);
    }
  };
  walk(root);
  for (const [m, list] of by) {
    if (list.length < 2) { gone.splice(gone.indexOf(list[0]), 1); continue; }
    const geos = list.map((c) => { const g = c.geometry.clone(); g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, c.matrixWorld)); for (const k of Object.keys(g.attributes)) if (k !== "position" && k !== "normal" && k !== "uv" && !(k === "color" && m.vertexColors)) g.deleteAttribute(k); return g; });   // 꼭짓점 색을 쓰는 재질(나뭇잎)은 색을 남겨요
    const merged = mergeGeometries(geos, false); geos.forEach((g) => g.dispose());
    if (merged) root.add(new THREE.Mesh(merged, m)); else list.forEach((c) => gone.splice(gone.indexOf(c), 1));
  }
  gone.forEach((c) => c.removeFromParent());
  subs.forEach((c) => bake(c));   // 묶음 안에서도 합쳐요
  return root;
}
const far = (parent) => { let g = parent.children.find((c) => c.userData.tier === "far"); if (!g) { g = new THREE.Group(); g.userData.tier = "far"; parent.add(g); } return g; };
const DPR = [1, 1.5, 2], Q = { level: 2, t: 0, n: 0, last: 0 };
function startQuality() {   // 처음 품질: 코어·메모리가 적거나 휴대폰이면 한 단계 낮게 시작
  const weak = (navigator.hardwareConcurrency || 8) <= 4 || (navigator.deviceMemory || 8) <= 4, phone = /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);
  Q.level = weak && phone ? 0 : weak || phone ? 1 : 2; Q.t = Q.n = 0; Q.last = performance.now(); applyQuality();
}
function applyQuality() {
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, DPR[Q.level]));
  for (const root of [cabin, platform]) root?.traverse((o) => { if (o.userData.tier === "far") o.visible = Q.level > 0; });
}
function watchQuality() {   // 1.5초쯤마다: 한 장 그리는 데 평균 34 ms(초당 30장 밑)를 넘으면 한 단계 낮춰요. 창이 가려져 멈춘 때(200 ms↑)는 세지 않아요.
  const now = performance.now(), d = now - Q.last; Q.last = now; if (d > 200) { Q.t = Q.n = 0; return; }
  Q.t += d; Q.n++;
  if (Q.n >= 90) { if (Q.t / Q.n > 34 && Q.level > 0) { Q.level--; applyQuality(); } Q.t = Q.n = 0; }
}

function ensure(host) {
  if (renderer) return;
  canvas = document.createElement("canvas"); canvas.className = "ride-cabin"; host.prepend(canvas);
  renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true }); renderer.setClearColor(0x000000, 0); renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  scene = new THREE.Scene(); scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8f96, 2.2)); const d = new THREE.DirectionalLight(0xffffff, 1.1); d.position.set(0.4, 1, -0.6); scene.add(d);
  camera = new THREE.PerspectiveCamera(60, 1, 0.05, 320); camera.rotation.order = "YXZ";
}
function size() { const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1; if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) renderer.setSize(w, h, false); camera.aspect = w / h; }
function dispose() { if (!cabin) return; scene.remove(cabin); cabin.traverse((o) => { o.geometry?.dispose(); o.material?.map?.dispose(); o.material?.dispose(); }); cabin = null; }

// ── 지상 선로: 자갈·레일·침목, 전차선 기둥과 선, 울타리와 덤불. 역(승강장)이 보일 때는 기둥·울타리·덤불을 숨겨요 ──
let track = null, isRail = false;
function buildTrack() {
  const g = new THREE.Group(), L = 320, zc = -L / 2 + 80, cx = -1.9;
  const bedM = mat(0x8c877e), railM = mat(0x9aa1a7), tieM = mat(0x5e5a54), grassM = mat(0x7d9a5b), poleM = mat(0x8e969c), wireM = mat(0x24282c), fenceM = mat(0xb9c0c5), bushM = [mat(0x4f8a3a), mat(0x5c9a45), mat(0x437a33)];
  box(g, 9.4, 0.3, L, cx, -2.55, zc, bedM); for (const sx of [-1, 1]) box(g, 7, 0.1, L, cx + sx * 8.2, -2.66, zc, grassM);
  for (const tx of [0, -3.8]) { for (const r of [-0.72, 0.72]) box(g, 0.08, 0.14, L, tx + r, -2.28, zc, railM); box(g, 0.04, 0.04, L, tx, 3.0, zc, wireM); }
  const rep = new THREE.Group(); rep.name = "rep"; g.add(rep);
  for (let z = 80; z > -L + 80; z -= 1.25) for (const tx of [0, -3.8]) box(rep, 2.4, 0.1, 0.24, tx, -2.38, z, tieM);   // 침목
  const deco = new THREE.Group(); deco.name = "rep"; deco.userData.deco = true; g.add(deco);
  for (let z = 80; z > -L + 80; z -= 40) {
    box(deco, 0.22, 6.1, 0.22, cx, 0.6, z - 20, poleM); box(deco, 4.6, 0.1, 0.1, cx, 3.45, z - 20, poleM); for (const tx of [0, -3.8]) box(deco, 0.05, 0.42, 0.05, tx, 3.22, z - 20, poleM);   // 전차선 기둥(두 선로 사이) + 팔
    for (const sx of [-1, 1]) {
      for (let k = 0; k < 10; k++) box(deco, 0.07, 1.3, 0.07, cx + sx * 5.0, -1.85, z - k * 4, fenceM);
      [[4, 1.2, 0], [13, 0.9, 1], [19, 1.4, 2], [27, 1.0, 0], [33, 1.25, 1]].forEach(([dz, r, m], k) => { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 7, 5), bushM[m]); b.scale.y = 0.75; b.position.set(cx + sx * (6.3 + (k % 2) * 1.3), -2.5 + r * 0.6, z - dz - (sx > 0 ? 2 : 0)); deco.add(b); });
    }
  }
  for (const sx of [-1, 1]) for (const y of [-1.3, -1.8]) { const b = box(deco, 0.05, 0.05, L, cx + sx * 5.0, y, zc, fenceM); b.userData.keep = true; }
  // 선로 옆 동네: 창문 있는 낮은 건물들이 160 m 마다 되풀이돼요(울타리 바깥, 선로에서 14 m 넘게 떨어져서)
  const town = new THREE.Group(); town.name = "rep"; g.add(town);
  const face = (wall, win) => new THREE.MeshLambertMaterial({ map: canvasTex(128, 128, (x) => { x.fillStyle = wall; x.fillRect(0, 0, 128, 128); x.fillStyle = win; for (let a = 0; a < 4; a++) for (let b = 0; b < 3; b++) x.fillRect(10 + a * 30, 14 + b * 40, 18, 22); x.fillStyle = "rgba(0,0,0,.12)"; x.fillRect(0, 122, 128, 6); }, 3, 2) });
  const faces = [face("#d9d2c4", "#6f8fa8"), face("#c9b7a2", "#5c7a8f"), face("#b9c1c8", "#4f7391"), face("#e3ddd0", "#7a96aa"), face("#b5694f", "#566d7d")], roofM = mat(0x6b7178);
  const plan = [[4, 14, 8, 15], [24, 12, 12, 19], [44, 16, 7, 16], [66, 10, 14, 21], [84, 15, 9, 15], [106, 12, 11, 18], [124, 14, 7, 17], [144, 11, 13, 20]];   // [z, 길이, 높이, 선로에서 떨어진 거리]
  for (let rp = 0; rp < 3; rp++) plan.forEach(([dz, len, h, off], k) => { for (const sx of [-1, 1]) { const kk = (k + (sx > 0 ? 3 : 0)) % plan.length, hh = plan[kk][2], z = 80 - rp * 160 - dz - len / 2, x = cx + sx * (off + 5); box(town, 9, hh, len, x, -2.6 + hh / 2, z, faces[(k + rp + (sx > 0 ? 2 : 0)) % faces.length]); box(town, 9.4, 0.3, len + 0.4, x, -2.6 + hh + 0.15, z, roofM); } });
  g.userData.rep = rep; g.userData.deco = deco; g.userData.town = town; return g;
}
let outside = null, introT = 0, introLen = 0, introAt = 0;
window.IncheonCabin = {
  kit: { THREE, mat, box, canvasTex, sign, human, mover, bake, trainOutside, busOutside, tree3 },   // 역 안 걷기(transit-station.js)가 빌려 쓰는 도구
  // style: "bus" | "icn1"(인천 1호선) | "icn2"(인천 2호선) | "metro"(그 밖의 전철). name: 행선판에 쓸 글자. 처음 몇 초는 차의 겉모습을 보여 줘요.
  show(host, style, color, name = "", cars = 1, intro = true) {   // intro: 차가 들어오는 겉모습부터 보여 줄지(역·정류장에서 걸어서 탔으면 건너뛰어요)
    eye.x = eye.y = eye.z = 0;
    env.cars = cars;
    ensure(host); dispose();
    isRail = style !== "bus"; killGroup(track); track = null;
    needle = null; cabin = luxAll(bake(style === "bus" ? buildBus(color) : buildTrain(color, style, cars)), 0); scene.add(cabin); LUX.uCab.value.set(...(style === "bus" ? [-0.5, 1.22, -1.25, 0.95] : [0, 1.48, -1.3, 1])); LUX.uTube.value = style === "bus" ? 0.75 : 0.5; LUX.uCabZ.value.set(style === "bus" ? -2.4 : -2.7, 400);
    outside = bake(style === "bus" ? busOutside(color, name) : trainOutside(color, style, name, cars)); outside.visible = false; scene.add(outside); startQuality();
    introLen = intro ? 3.2 : 0; introT = 0; introAt = performance.now(); canvas.hidden = false; env.snap = true;
    killGroup(traffic); traffic = null; killGroup(road?.g); road = null; if (style === "bus") { traffic = buildTraffic(); scene.add(traffic); road = buildRoad(); scene.add(road.g); }
  },
  hide() { killGroup(road?.g); road = null; killGroup(lightObj); lightObj = null; killGroup(traffic); traffic = null; killGroup(tunnel); killGroup(platform); killGroup(track); tunnel = platform = track = null; env = { under: 0, want: 0, dz: null, key: "", run: 0 }; if (renderer) renderer.setClearColor(0x000000, 0); if (canvas) canvas.hidden = true; if (outside) { scene.remove(outside); outside.traverse((o) => { o.geometry?.dispose(); o.material?.map?.dispose(); o.material?.dispose(); }); outside = null; } dispose(); },
  introLeft: () => Math.max(0, introLen - introT),
  covered: () => env.under > 0.995,   // 지도가 완전히 가려졌나요(지하) — 그동안은 지도를 덜 움직여도 돼요
  quality: () => Q.level, draws: () => renderer?.info.render.calls,
  // 지하 여부와 가까운 지하 역: under(0|1), moved(이번에 달린 거리 m), station({ dz: 앞으로 남은 거리 m, name, prev, next, color } 또는 null)
  setRoad(pts, s0, lanes, tunnels, bridges) { if (!cabin) return; roadPts = pts; updateRoad(pts, s0, lanes, tunnels, bridges); },
  setEye(x, y, z) { eye.x = x; eye.y = y; eye.z = z; },
  seats: () => cabin?.userData.seats || [],   // 앉을 자리 [{ x, z, free }] — 눈(eye)과 같은 좌표
  setLight(l) { if (!cabin) return;   // 앞의 신호등: { dz: 남은 거리, red } 또는 null
    if (!l || l.dz > 150 || l.dz < -6) { if (lightObj) lightObj.visible = false; return; }
    if (!lightObj) { lightObj = buildLight(); lightObj.userData.dyn = true; scene.add(lightObj); }
    lightObj.visible = true; lightObj.position.set(roadX(0, -l.dz), 0, -l.dz); lightObj.rotation.y = roadYaw(-l.dz); lightObj.userData.lamps.forEach((m, k) => m.material.color.setHex((l.red ? k === 0 : k === 2) ? m.userData.c : 0x2a2d31));
  },
  setInfo(big, small) { infoText = [big || "", small || ""]; drawInfo(); },
  setEnv(under, moved, station, open = false) { if (!cabin) return;   // 아직 차를 안 그렸으면(먼저 불려 온 경우) 아무것도 안 해요

    env.openWant = open ? 1 : 0;
    env.want = under ? 1 : 0; env.run = (env.run + moved) % 40; if (env.snap) { env.under = env.want; env.snap = false; }   // 타는 곳이 지하면 처음부터 지하로
    env.moved = moved; env.stOpen = Boolean(station && (station.open || station.bus));
    if (station) { const key = station.name + "|" + station.color + (station.bus ? "|bus" : station.open ? "|open" : ""); if (key !== env.key) { killGroup(platform); platform = bake(station.bus ? buildBusStop(station.name) : buildPlatform(station.name, station.prev, station.next, station.color, env.cars || 8, station.open)); scene.add(platform); applyQuality(); env.key = key; } env.dz = station.dz; }
    else env.dz = null;
  },
  // lookYaw·lookDown: 고개를 돌린 각도(도). fov: 지도와 같은 세로 시야각(도). speed: 덜컹거림 세기(0~1)
  frame(dt, lookYaw, lookDown, fov, speed) { if (!cabin) return;
    if (!cabin) return; size(); if (introT >= introLen) watchQuality(); else Q.last = performance.now();
    if (Math.abs(camera.fov - fov) > 0.01) camera.fov = fov; camera.updateProjectionMatrix();
    // 지하로 들어가고 나올 때: 바탕(지도 가림)과 터널이 천천히 나타나고 사라져요
    env.under += (env.want - env.under) * Math.min(1, dt * 2.5); const ua = env.under < 0.01 ? 0 : env.under > 0.99 ? 1 : env.under;
    if (ua > 0 && !tunnel) { tunnel = luxAll(bake(buildTunnel()), TW); scene.add(tunnel); }
    renderer.setClearColor(0x0c0d0f, ua); scene.fog = ua > 0.5 ? (scene.userData.fog ||= new THREE.Fog(0x0c0d0f, 45, 240)) : null;
    env.open = (env.open || 0) + ((env.openWant || 0) - (env.open || 0)) * Math.min(1, dt * 2.2);   // 문이 스르르 열리고 닫혀요
    for (const l of cabin.userData.leaves || []) if (l.side > 0) l.o.position.z = l.z + l.dir * 0.6 * env.open;
    for (const l of platform?.userData.leaves || []) l.o.position.z = l.z + l.dir * 0.68 * env.open;
    if (tunnel) { fade(tunnel, ua); tunnel.getObjectByName("rep").position.z = env.run; }
    if (isRail && ua < 0.99 && !track) { track = bake(buildTrack()); scene.add(track); }   // 지상 구간: 선로와 전차선·울타리가 지나가요
    if (track) { fade(track, outside && introT < introLen ? 0 : 1 - ua); if (track.visible) { track.userData.rep.position.z = track.userData.deco.position.z = env.run; track.userData.town.position.z = track.userData.off = ((track.userData.off || 0) + (env.moved || 0)) % 160; track.userData.deco.visible = !(platform && env.dz != null && Math.abs(env.dz) < 150 && env.stOpen); } }
    if (platform) { const show = env.dz != null && Math.abs(env.dz) < 150 && (ua > 0.5 || env.stOpen); platform.visible = show; if (show) platform.position.z = -env.dz; if (tunnel) for (const c of tunnel.children) if (c.name === "side" || c.name === "rep") c.visible = !show && ua > 0.01; }   // 역에서는 터널 벽·기둥 대신 승강장이 보여요
    moveWalkers(platform?.visible ? platform.userData.walkers : null, env.open, dt);
    if (road) road.g.visible = !(outside && introT < introLen);
    if (traffic) for (const c of traffic.userData.cars) { c.position.z += (env.moved || 0) + 13 * dt; if (c.position.z > 25) c.position.z = -230 - Math.random() * 120; c.position.x = roadX(traffic.userData.x ?? -4.35, c.position.z); c.rotation.y = roadYaw(c.position.z); traffic.visible = ua < 0.5; }
    if (outside && introT < introLen && (ua > 0.5 || (env.stOpen && env.key && !env.key.endsWith("|bus"))) && platform) {   // 지하 역에서 탈 때: 승강장에 서서 스크린도어 너머로 들어오는 열차를 봐요
      introT = (performance.now() - introAt) / 1000; const u = Math.min(1, introT / introLen), e = 1 - (1 - u) * (1 - u);
      cabin.visible = false; outside.visible = true; platform.visible = true; platform.position.z = 0;
      outside.rotation.y = 0; outside.position.set(0, -2.15, 95 - e * (95 - DOOR_Z[1]));   // 뒤쪽 터널에서 들어와 내 앞에 멈춰요
      if (tunnel) for (const c of tunnel.children) if (c.name === "side" || c.name === "rep") c.visible = false;
      camera.position.set(4.3, 0.1, -3); camera.rotation.set(-0.03, 2.62, 0); renderer.render(scene, camera);
      if (introT >= introLen) { outside.visible = false; cabin.visible = true; }
      return;
    }
    if (outside && introT < introLen) {   // 타기 전: 정류장으로 들어오는 차를 앞에서 비스듬히 봐요
      introT = (performance.now() - introAt) / 1000; const u = Math.min(1, introT / introLen), e = 1 - (1 - u) * (1 - u);
      cabin.visible = false; outside.visible = true;
      outside.position.set(1.6 - e * 0.8, -2.3, -32 + e * 19); outside.rotation.y = Math.PI + 0.55 - e * 0.2;   // 앞 얼굴이 보이게 다가와요
      camera.position.set(0, 0, 0); camera.rotation.set(-0.06, 0, 0); renderer.render(scene, camera);
      if (introT >= introLen) { outside.visible = false; cabin.visible = true; }
      return;
    }
    LUX.uCave.value = ua; LUX.uRun.value = env.run; if (needle) { const a = ((225 - Math.min(1, speed * 0.72) * 270) * Math.PI) / 180; needle.rotation.z += (a - needle.rotation.z) * Math.min(1, dt * 5); }
    swayT += dt * (4 + speed * 9);
    camera.position.set(eye.x + Math.sin(swayT * 0.7) * 0.006 * speed, eye.y + Math.sin(swayT) * 0.012 * speed, eye.z);   // eye: 열차 안을 걸어 다닐 때 눈의 자리
    camera.rotation.set((-lookDown * Math.PI) / 180, (-lookYaw * Math.PI) / 180, Math.sin(swayT * 0.5) * 0.004 * speed);
    renderer.render(scene, camera);
  },
};
