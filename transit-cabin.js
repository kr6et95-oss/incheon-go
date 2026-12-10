// INCHEON GO! — 타 보기의 차 안(버스·전철 실내)
// 3D 지도 위에 투명한 그림판을 한 장 더 얹고, 그 위에 실내(창틀·좌석·손잡이·운전석)를 그려요.
// 창문은 뚫려 있어서 그 너머로 지도(바깥 풍경)가 보여요. transit.js 가 타 보기를 시작할 때 불러와요.
import * as THREE from "three";

let renderer = null, scene = null, camera = null, cabin = null, canvas = null, swayT = 0;
const mat = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, side: THREE.DoubleSide, ...o });
function box(g, w, h, d, x, y, z, m) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); g.add(b); return b; }
function pole(g, x, y0, y1, z, m, r = 0.022) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, y1 - y0, 8), m); c.position.set(x, (y0 + y1) / 2, z); g.add(c); return c; }
function bar(g, x, y, z0, z1, m, r = 0.02) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, z1 - z0, 8), m); c.rotation.x = Math.PI / 2; c.position.set(x, y, (z0 + z1) / 2); g.add(c); return c; }

// 옆벽: 아래 띠 + 위 띠 + 창 사이 기둥 (창은 비워 둬요)
function sideWall(g, x, z0, z1, floor, ceil, winLo, winHi, pitch, M, stripe) {
  const len = z1 - z0, mid = (z0 + z1) / 2;
  box(g, 0.08, winLo - floor, len, x, (floor + winLo) / 2, mid, M.wall);
  box(g, 0.08, ceil - winHi, len, x, (winHi + ceil) / 2, mid, M.wall);
  if (stripe) box(g, 0.09, 0.07, len, x, winLo - 0.06, mid, M.line);
  for (let z = z0; z <= z1 + 0.01; z += pitch) box(g, 0.1, winHi - winLo, 0.14, x, (winLo + winHi) / 2, z, M.frame);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(len, winHi - winLo), M.glass); glass.rotation.y = Math.PI / 2; glass.position.set(x, (winLo + winHi) / 2, mid); g.add(glass);
}
// 앞벽: 큰 앞창 + 아래 계기판
function frontWall(g, z, half, floor, ceil, winLo, winHi, M) {
  box(g, half * 2, winLo - floor, 0.1, 0, (floor + winLo) / 2, z, M.wall);
  box(g, half * 2, ceil - winHi, 0.1, 0, (winHi + ceil) / 2, z, M.wall);
  for (const sx of [-1, 1]) box(g, 0.16, winHi - winLo, 0.12, sx * (half - 0.08), (winLo + winHi) / 2, z, M.frame);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(half * 2, winHi - winLo), M.glass); glass.position.set(0, (winLo + winHi) / 2, z + 0.01); g.add(glass);
}
function person(g, x, y, z, shirt, M) {   // 앉아 있는 사람(뒷모습): 어깨 + 머리
  box(g, 0.42, 0.5, 0.24, x, y + 0.25, z, mat(shirt)); const h = new THREE.Mesh(new THREE.SphereGeometry(0.115, 12, 10), M.skin); h.position.set(x, y + 0.66, z); g.add(h);
  const hair = new THREE.Mesh(new THREE.SphereGeometry(0.122, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), M.hair); hair.position.set(x, y + 0.675, z); g.add(hair);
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
  const M = { wall: mat(0xe3e6e8), frame: mat(0x23282d), line: mat(color), glass: mat(0x9fd6ff, { transparent: true, opacity: 0.07 }), floor: mat(0x3d4247), seat: mat(0x9b2335), head: mat(0x2f6dd0), seat2: mat(0x2a2f35), dark: mat(0x15181b), yellow: mat(0xf2c21b), skin: mat(0xf0c8a0), hair: mat(0x2a2420) };
  box(g, half * 2, 0.06, back - front, 0, floor - 0.03, (front + back) / 2, M.floor);
  box(g, half * 2, 0.06, back - front, 0, ceil + 0.03, (front + back) / 2, mat(0xf4f5f6));
  for (const x of [-0.75, 0.75]) box(g, 0.22, 0.03, back - front - 1.5, x, ceil - 0.01, (front + back) / 2 + 0.5, mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.55 }));   // 천장 등 두 줄
  box(g, 0.9, 0.12, back - front - 2, 0, ceil - 0.05, (front + back) / 2 + 0.6, mat(0xd7dbde));   // 천장 가운데 바람길
  sideWall(g, -half, front, back, floor, ceil, -0.42, 0.62, 1.45, M, true); sideWall(g, half, front, back, floor, ceil, -0.42, 0.62, 1.45, M, true);
  frontWall(g, front, half, floor, ceil, -0.5, 0.72, M);
  box(g, half * 2 - 0.3, 0.2, 0.3, 0, ceil - 0.12, front + 0.2, M.dark);   // 앞창 위 행선판 상자
  // 계기판·운전대·운전석(왼쪽 앞) + 운전기사
  box(g, half * 2 - 0.2, 0.34, 0.55, 0, -0.66, front + 0.34, M.dark); box(g, 0.7, 0.2, 0.3, -0.62, -0.42, front + 0.42, M.dark);
  const wheelS = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.025, 8, 24), M.dark); wheelS.position.set(-0.62, -0.36, front + 0.7); wheelS.rotation.x = -1.0; g.add(wheelS);
  box(g, 0.5, 0.75, 0.1, -0.62, -0.48, front + 1.32, M.seat2); person(g, -0.62, -0.72, front + 1.16, 0x2f4f7a, M);
  box(g, 0.05, 1.25, 0.95, -0.16, -0.6, front + 1.12, mat(0xcfd6db, { transparent: true, opacity: 0.3 }));   // 운전석 가림판
  pole(g, -0.16, floor, ceil, front + 1.62, M.yellow);
  // 요금함·카드 단말기(앞문 쪽)
  box(g, 0.24, 0.85, 0.24, 0.3, floor + 0.42, front + 0.95, mat(0x8d949a)); box(g, 0.18, 0.24, 0.06, 0.3, floor + 1.0, front + 0.95, M.yellow);
  // 천장 손잡이 봉과 노란 고리
  for (const x of [-0.45, 0.45]) { bar(g, x, ceil - 0.18, front + 1.7, back - 0.4, mat(0xc9ced2)); for (let z = 0.6; z < back - 0.6; z += 0.55) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.014, 6, 14), M.yellow); r.position.set(x, ceil - 0.38, z); g.add(r); box(g, 0.02, 0.14, 0.02, x, ceil - 0.26, z, mat(0x8d949a)); } }
  // 좌석(자주색, 머리 덮개 파랑)과 손님, 좌석 옆 노란 봉
  const shirts = [0xd9d2c5, 0x4f8fd9, 0x3f4a56, 0x5cb85c, 0x9b6fd0, 0xe6e6e6]; let k = 0;
  for (let z = 0.9; z < back - 0.5; z += 0.95) for (const x of [-0.85, 0.85]) {
    const prio = z < 2.0;
    box(g, 0.5, 0.1, 0.46, x, -0.78, z, prio ? M.yellow : M.seat); box(g, 0.5, 0.62, 0.08, x, -0.45, z + 0.24, prio ? M.yellow : M.seat); box(g, 0.5, 0.14, 0.09, x, -0.2, z + 0.24, M.head); box(g, 0.5, 0.45, 0.4, x, -1.02, z, M.seat2);
    if (Math.round(z * 10) % 19 < 10) pole(g, x - Math.sign(x) * 0.28, -0.8, ceil, z + 0.24, M.yellow);
    if ((k++ * 7) % 3 !== 0) person(g, x, -0.74, z + 0.02, shirts[k % shirts.length], M);
  }
  box(g, half * 2, ceil - floor, 0.1, 0, (floor + ceil) / 2, back, M.wall);
  for (let z = 0.5; z < back; z += 1.45) for (const sx of [-1, 1]) box(g, 0.05, 0.08, 0.08, sx * (half - 0.08), 0.2, z, mat(0xd8382e));   // 하차 벨
  g.position.x = -0.5;   // 내 자리는 오른쪽 맨 앞 — 앞창이 훤히 보여요
  return g;
}
function busOutside(color, name) {   // 겉모습: 노선 유형 색 차체 + 검은 창 띠 + 주황 전광판
  const g = new THREE.Group(), L = 10.8, W = 2.5, B = mat(color), D = mat(0x14181c), Wt = mat(0xf2f3f4);
  box(g, W, 2.55, L, 0, 1.75, 0, B); box(g, W + 0.02, 0.95, L - 0.5, 0, 2.05, 0.1, D); box(g, W + 0.03, 0.12, L, 0, 0.62, 0, Wt); box(g, W - 0.5, 0.3, 4.2, 0, 3.15, 0.8, Wt);
  box(g, W - 0.16, 1.45, 0.06, 0, 1.95, -L / 2 - 0.02, D); box(g, W - 0.16, 0.34, 0.06, 0, 2.82, -L / 2 - 0.02, D);
  const sign = label(name, 1.9, 0.3); sign.position.set(0, 2.82, -L / 2 - 0.06); sign.rotation.y = Math.PI; g.add(sign);
  const side = label(name, 1.3, 0.3); side.position.set(W / 2 + 0.03, 2.72, -2.2); side.rotation.y = Math.PI / 2; g.add(side);
  for (const z of [-4.1, 0.2]) box(g, 0.04, 2.0, 1.15, W / 2 + 0.01, 1.55, z, mat(0x2a3138));   // 앞문·뒷문
  for (const sx of [-1, 1]) { for (const z of [-3.3, 3.0]) wheel(g, sx * (W / 2 - 0.12), 0.5, z); box(g, 0.1, 0.28, 0.18, sx * (W / 2 + 0.25), 2.5, -L / 2 + 0.25, D); }
  for (const sx of [-1, 1]) box(g, 0.34, 0.16, 0.05, sx * 0.85, 0.9, -L / 2 - 0.03, mat(0xfff6d8, { emissive: 0xfff0b0, emissiveIntensity: 0.8 }));
  return g;
}

function buildTrain(color, style) {
  const T = THEMES[style] || THEMES.metro, seatC = T.seat ?? color;
  const g = new THREE.Group(), half = 1.48, floor = -1.3, ceil = 1.0, front = -2.6, back = 17;
  const M = { wall: mat(0xf1f3f4), frame: mat(0xaab2b9), line: mat(color), glass: mat(0x9fd6ff, { transparent: true, opacity: 0.07 }), floor: mat(T.floor), seat: mat(seatC), prio: mat(T.prio), seat2: mat(0xd3d9dd), dark: mat(0x232a30), steel: mat(0xd6dce1), strap: mat(T.strap), skin: mat(0xf0c8a0), hair: mat(0x2a2420) };
  box(g, half * 2, 0.06, back - front, 0, floor - 0.03, (front + back) / 2, mat(T.floorEdge)); box(g, 1.5, 0.062, back - front, 0, floor - 0.029, (front + back) / 2, M.floor);
  box(g, half * 2, 0.06, back - front, 0, ceil + 0.03, (front + back) / 2, mat(0xfafbfc));
  for (const x of [-0.5, 0.5]) box(g, 0.16, 0.04, back - front - 1, x, ceil - 0.01, (front + back) / 2, mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.7 }));   // 긴 천장 등 두 줄
  box(g, 0.55, 0.06, back - front - 1, 0, ceil - 0.02, (front + back) / 2, mat(0xc4cacf));   // 가운데 바람 구멍 판
  sideWall(g, -half, front, back, floor, ceil, -0.3, 0.6, 2.1, M, false); sideWall(g, half, front, back, floor, ceil, -0.3, 0.6, 2.1, M, false);
  frontWall(g, front, half, floor, ceil, -0.45, 0.7, M);
  if (T.panes === 3) for (const x of [-0.52, 0.52]) box(g, 0.14, 1.15, 0.12, x, 0.125, front, mat(0xe9ecee));   // 2호선: 세 칸 앞창
  box(g, half * 2 - 0.3, 0.3, 0.5, 0, -0.62, front + 0.32, T.panes === 3 ? mat(0xe9ecee) : M.dark);   // 앞창 밑 선반(2호선은 덮개를 씌운 비상 운전대)
  if (T.panes === 3) box(g, 0.34, 0.1, 0.24, 0, -0.44, front + 0.4, mat(0xd8382e)); else box(g, 0.5, 0.05, 0.02, 0, -0.44, front + 0.58, M.line);
  const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, half * 2 - 0.4, 8), M.steel); rail.rotation.z = Math.PI / 2; rail.position.set(0, -0.6, -1.0); g.add(rail);
  for (const x of [-half + 0.2, half - 0.2]) pole(g, x, floor, -0.6, -1.0, M.steel);
  const shirts = [0xd9d2c5, 0x4f8fd9, 0x3f4a56, 0x5cb85c, 0x9b6fd0, 0xe6e6e6, 0x46b8a8]; let k = 0;
  for (let z0 = 0.6; z0 < back - 3; z0 += 4.2) {
    for (const sx of [-1, 1]) {
      const x = sx * (half - 0.3);
      for (let n = 0; n < 6; n++) {   // 긴 의자: 여섯 칸, 양 끝 칸은 배려석 색
        const z = z0 + 0.225 + n * 0.45, m = n === 0 || n === 5 ? M.prio : M.seat;
        box(g, 0.5, 0.1, 0.43, x, -0.82, z, m); box(g, 0.08, 0.5, 0.43, sx * (half - 0.08), -0.55, z, m);
        if ((k++ * 5) % 3 !== 0) { box(g, 0.24, 0.5, 0.38, sx * (half - 0.26), -0.52, z, mat(shirts[k % shirts.length])); const h = new THREE.Mesh(new THREE.SphereGeometry(0.115, 12, 10), M.skin); h.position.set(sx * (half - 0.3), -0.1, z); g.add(h); const hr = new THREE.Mesh(new THREE.SphereGeometry(0.122, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), M.hair); hr.position.set(sx * (half - 0.3), -0.085, z); g.add(hr); }
      }
      box(g, 0.46, 0.4, 2.7, x, -1.07, z0 + 1.35, M.seat2);
      bar(g, sx * (half - 0.2), 0.78, z0, z0 + 2.7, M.steel, 0.016); bar(g, sx * (half - 0.36), 0.78, z0, z0 + 2.7, M.steel, 0.016);   // 창 위 선반
      for (const zz of [z0 - 0.05, z0 + 2.75]) { pole(g, sx * (half - 0.55), floor, ceil, zz, M.steel); box(g, 0.5, 0.6, 0.04, x, -0.55, zz, mat(0xdfe5e9, { transparent: true, opacity: 0.5 })); }
      box(g, 0.1, 1.95, 1.3, sx * (half - 0.01), floor + 0.975, z0 + 3.45, M.steel);   // 문
      for (const dz of [-0.33, 0.33]) box(g, 0.11, 0.75, 0.42, sx * (half - 0.012), 0.12, z0 + 3.45 + dz, M.dark);
      box(g, 0.12, 0.16, 1.3, sx * (half - 0.02), ceil - 0.16, z0 + 3.45, M.line);
    }
    for (const x of [-0.62, 0.62]) { bar(g, x, ceil - 0.2, z0, z0 + 2.7, M.steel); for (let z = z0 + 0.2; z < z0 + 2.7; z += 0.42) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.014, 6, 14), M.strap); r.position.set(x, ceil - 0.45, z); g.add(r); box(g, 0.025, 0.2, 0.025, x, ceil - 0.3, z, M.strap); } }
    pole(g, 0, floor, ceil, z0 + 3.45, M.steel, 0.026);
  }
  box(g, half * 2, ceil - floor, 0.1, 0, (floor + ceil) / 2, back, M.wall);
  return g;
}
function trainOutside(color, style, name) {   // 겉모습: 은빛·흰 차체 + 노선 색 띠 + 어두운 앞 얼굴
  const T = THEMES[style] || THEMES.metro, g = new THREE.Group(), L = 17, W = 2.9, B = mat(T.body), D = mat(0x161b20), band = mat(T.band ?? color);
  box(g, W, 2.75, L, 0, 2.2, 0, B); box(g, W + 0.02, 0.9, L - 0.6, 0, 2.55, 0, D); box(g, W + 0.03, 0.22, L, 0, 1.75, 0, band); box(g, W + 0.03, 0.1, L, 0, 3.4, 0, band);
  box(g, W - 0.1, 0.25, L - 1, 0, 3.7, 0, mat(0xb8bfc5));
  box(g, W - 0.1, 2.1, 0.08, 0, 2.35, -L / 2 - 0.03, mat(T.mask)); box(g, W - 0.5, 1.0, 0.06, 0, 2.75, -L / 2 - 0.08, D);
  const sign = label(name, 1.6, 0.26, "#ffffff", "#111111"); sign.position.set(0, 3.4, -L / 2 - 0.09); sign.rotation.y = Math.PI; g.add(sign);
  for (const sx of [-1, 1]) { box(g, 0.3, 0.14, 0.05, sx * 0.95, 1.5, -L / 2 - 0.08, mat(0xfff6d8, { emissive: 0xfff0b0, emissiveIntensity: 0.9 })); for (const z of [-6.2, -2.1, 2.1, 6.2]) box(g, 0.04, 2.0, 1.3, sx * (W / 2 + 0.01), 1.95, z, mat(0xdfe4e8)); for (const z of [-5.6, 5.6]) { box(g, 0.3, 0.5, 2.4, sx * (W / 2 - 0.3), 0.5, z, D); wheel(g, sx * (W / 2 - 0.3), 0.42, z - 0.8, 0.42); wheel(g, sx * (W / 2 - 0.3), 0.42, z + 0.8, 0.42); } }
  return g;
}

function ensure(host) {
  if (renderer) return;
  canvas = document.createElement("canvas"); canvas.className = "ride-cabin"; host.prepend(canvas);
  renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true }); renderer.setClearColor(0x000000, 0); renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  scene = new THREE.Scene(); scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8f96, 2.2)); const d = new THREE.DirectionalLight(0xffffff, 1.1); d.position.set(0.4, 1, -0.6); scene.add(d);
  camera = new THREE.PerspectiveCamera(60, 1, 0.05, 60); camera.rotation.order = "YXZ";
}
function size() { const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1; if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) renderer.setSize(w, h, false); camera.aspect = w / h; }
function dispose() { if (!cabin) return; scene.remove(cabin); cabin.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); cabin = null; }

let outside = null, introT = 0, introLen = 0, introAt = 0;
window.IncheonCabin = {
  // style: "bus" | "icn1"(인천 1호선) | "icn2"(인천 2호선) | "metro"(그 밖의 전철). name: 행선판에 쓸 글자. 처음 몇 초는 차의 겉모습을 보여 줘요.
  show(host, style, color, name = "") {
    ensure(host); dispose();
    cabin = style === "bus" ? buildBus(color) : buildTrain(color, style); scene.add(cabin);
    outside = style === "bus" ? busOutside(color, name) : trainOutside(color, style, name); outside.visible = false; scene.add(outside);
    introLen = 3.2; introT = 0; introAt = performance.now(); canvas.hidden = false;
  },
  hide() { if (canvas) canvas.hidden = true; if (outside) { scene.remove(outside); outside.traverse((o) => { o.geometry?.dispose(); o.material?.map?.dispose(); o.material?.dispose(); }); outside = null; } dispose(); },
  introLeft: () => Math.max(0, introLen - introT),
  // lookYaw·lookDown: 고개를 돌린 각도(도). fov: 지도와 같은 세로 시야각(도). speed: 덜컹거림 세기(0~1)
  frame(dt, lookYaw, lookDown, fov, speed) {
    if (!cabin) return; size();
    if (Math.abs(camera.fov - fov) > 0.01) camera.fov = fov; camera.updateProjectionMatrix();
    if (outside && introT < introLen) {   // 타기 전: 정류장으로 들어오는 차를 앞에서 비스듬히 봐요
      introT = (performance.now() - introAt) / 1000; const u = Math.min(1, introT / introLen), e = 1 - (1 - u) * (1 - u);
      cabin.visible = false; outside.visible = true;
      outside.position.set(1.6 - e * 0.8, -2.3, -32 + e * 19); outside.rotation.y = Math.PI + 0.55 - e * 0.2;   // 앞 얼굴이 보이게 다가와요
      camera.position.set(0, 0, 0); camera.rotation.set(-0.06, 0, 0); renderer.render(scene, camera);
      if (introT >= introLen) { outside.visible = false; cabin.visible = true; }
      return;
    }
    swayT += dt * (4 + speed * 9);
    camera.position.set(Math.sin(swayT * 0.7) * 0.006 * speed, Math.sin(swayT) * 0.012 * speed, 0);
    camera.rotation.set((-lookDown * Math.PI) / 180, (-lookYaw * Math.PI) / 180, Math.sin(swayT * 0.5) * 0.004 * speed);
    renderer.render(scene, camera);
  },
};
