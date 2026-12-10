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

function buildBus(color) {
  const g = new THREE.Group(), half = 1.22, floor = -1.25, ceil = 0.95, front = -2.3, back = 7.5;
  const M = { wall: mat(0xe9edf0), frame: mat(0x2b3138), line: mat(color), glass: mat(0x9fd6ff, { transparent: true, opacity: 0.07 }), floor: mat(0x4a5057), seat: mat(color), seat2: mat(0x2e3a46), dark: mat(0x1c2126), yellow: mat(0xf2c21b), skin: mat(0xf0c8a0), hair: mat(0x2a2420) };
  box(g, half * 2, 0.06, back - front, 0, floor - 0.03, (front + back) / 2, M.floor);
  box(g, half * 2, 0.06, back - front, 0, ceil + 0.03, (front + back) / 2, mat(0xf6f7f8));
  sideWall(g, -half, front, back, floor, ceil, -0.42, 0.62, 1.45, M, true); sideWall(g, half, front, back, floor, ceil, -0.42, 0.62, 1.45, M, true);
  frontWall(g, front, half, floor, ceil, -0.5, 0.72, M);
  box(g, half * 2, 0.1, back - front, 0, floor + 2.2 - 0.02, (front + back) / 2 + 0.0, mat(0xf6f7f8)).visible = false;
  // 계기판·운전대·운전석(왼쪽 앞) + 운전기사
  box(g, half * 2 - 0.2, 0.34, 0.5, 0, -0.66, front + 0.32, M.dark);
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.21, 0.025, 8, 24), M.dark); wheel.position.set(-0.62, -0.38, front + 0.62); wheel.rotation.x = -1.0; g.add(wheel);
  box(g, 0.5, 0.7, 0.1, -0.62, -0.5, front + 1.28, M.seat2); person(g, -0.62, -0.72, front + 1.12, 0x2f4f7a, M);
  box(g, 0.06, 1.3, 0.9, -0.16, -0.6, front + 1.1, mat(0xcfd6db, { transparent: true, opacity: 0.35 }));   // 운전석 가림판
  // 요금함·카드 찍는 곳(오른쪽 앞)
  box(g, 0.24, 0.8, 0.24, 0.45, floor + 0.4, front + 0.9, M.dark); box(g, 0.16, 0.22, 0.05, 0.45, floor + 0.95, front + 0.9, M.yellow);
  // 내 자리 앞 손잡이 봉
  const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.8, 8), M.yellow); rail.rotation.z = Math.PI / 2; rail.position.set(0.62, -0.55, -0.75); g.add(rail);
  // 천장 손잡이 봉과 고리
  for (const x of [-0.45, 0.45]) { bar(g, x, ceil - 0.18, front + 1.6, back - 0.4, M.yellow); for (let z = 0.6; z < back - 0.6; z += 0.55) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 14), M.wall); r.position.set(x, ceil - 0.36, z); g.add(r); box(g, 0.02, 0.12, 0.02, x, ceil - 0.25, z, M.dark); } }
  // 뒤쪽 좌석들과 손님
  const shirts = [0xd9534f, 0x4f8fd9, 0xf0ad4e, 0x5cb85c, 0x9b6fd0, 0xe07fb0];
  let k = 0;
  for (let z = 0.9; z < back - 0.5; z += 0.95) for (const x of [-0.85, 0.85]) {
    box(g, 0.5, 0.1, 0.46, x, -0.78, z, M.seat); box(g, 0.5, 0.62, 0.08, x, -0.45, z + 0.24, M.seat); box(g, 0.5, 0.45, 0.4, x, -1.02, z, M.seat2);
    if ((k++ * 7) % 3 !== 0) person(g, x, -0.74, z + 0.02, shirts[k % shirts.length], M);
  }
  box(g, half * 2, ceil - floor, 0.1, 0, (floor + ceil) / 2, back, M.wall);
  // 노선 색 띠 + 하차 벨
  for (let z = 0.5; z < back; z += 1.45) box(g, 0.05, 0.08, 0.08, half - 0.08, 0.2, z, mat(0xd8382e));
  g.position.x = -0.5;   // 내 자리는 오른쪽 맨 앞 — 운전기사 어깨 너머가 아니라 앞창이 훤히 보여요
  return g;
}

function buildTrain(color) {
  const g = new THREE.Group(), half = 1.48, floor = -1.3, ceil = 1.0, front = -2.6, back = 17;
  const M = { wall: mat(0xf1f3f4), frame: mat(0xaab2b9), line: mat(color), glass: mat(0x9fd6ff, { transparent: true, opacity: 0.07 }), floor: mat(0x8d949a), seat: mat(color), seat2: mat(0xc9d0d5), dark: mat(0x232a30), steel: mat(0xd6dce1), skin: mat(0xf0c8a0), hair: mat(0x2a2420) };
  box(g, half * 2, 0.06, back - front, 0, floor - 0.03, (front + back) / 2, M.floor);
  box(g, half * 2, 0.06, back - front, 0, ceil + 0.03, (front + back) / 2, mat(0xfafbfc));
  box(g, 0.5, 0.04, back - front - 1, 0, ceil - 0.01, (front + back) / 2, mat(0xffffff, { emissive: 0xffffff, emissiveIntensity: 0.6 }));   // 천장 등
  sideWall(g, -half, front, back, floor, ceil, -0.3, 0.6, 2.1, M, true); sideWall(g, half, front, back, floor, ceil, -0.3, 0.6, 2.1, M, true);
  frontWall(g, front, half, floor, ceil, -0.45, 0.7, M);
  box(g, half * 2 - 0.3, 0.3, 0.45, 0, -0.62, front + 0.3, M.dark);   // 앞창 밑 선반(운전대 없는 앞자리)
  box(g, 0.5, 0.05, 0.02, 0, -0.44, front + 0.52, M.line);
  // 내 자리 앞 손잡이
  const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, half * 2 - 0.4, 8), M.steel); rail.rotation.z = Math.PI / 2; rail.position.set(0, -0.6, -1.0); g.add(rail);
  for (const x of [-half + 0.2, half - 0.2]) pole(g, x, floor, -0.6, -1.0, M.steel);
  // 긴 의자(벽을 따라) + 문 + 봉 + 손잡이 고리
  const shirts = [0xd9534f, 0x4f8fd9, 0xf0ad4e, 0x5cb85c, 0x9b6fd0, 0xe07fb0, 0x46b8a8];
  let k = 0;
  for (let z0 = 0.6; z0 < back - 3; z0 += 4.2) {
    for (const sx of [-1, 1]) {
      const x = sx * (half - 0.3);
      box(g, 0.5, 0.1, 2.7, x, -0.82, z0 + 1.35, M.seat); box(g, 0.08, 0.5, 2.7, sx * (half - 0.08), -0.55, z0 + 1.35, M.seat); box(g, 0.46, 0.4, 2.7, x, -1.07, z0 + 1.35, M.seat2);
      for (const zz of [z0 - 0.05, z0 + 2.75]) { pole(g, sx * (half - 0.55), floor, ceil, zz, M.steel); box(g, 0.5, 0.6, 0.04, x, -0.55, zz, mat(0xdfe5e9, { transparent: true, opacity: 0.5 })); }
      for (let z = z0 + 0.35; z < z0 + 2.6; z += 0.55) if ((k++ * 5) % 3 !== 0) { box(g, 0.24, 0.5, 0.42, sx * (half - 0.26), -0.52, z, mat(shirts[k % shirts.length])); const h = new THREE.Mesh(new THREE.SphereGeometry(0.115, 12, 10), M.skin); h.position.set(sx * (half - 0.3), -0.1, z); g.add(h); const hr = new THREE.Mesh(new THREE.SphereGeometry(0.122, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), M.hair); hr.position.set(sx * (half - 0.3), -0.085, z); g.add(hr); }
      box(g, 0.1, 1.95, 1.3, sx * (half - 0.01), floor + 0.975, z0 + 3.45, M.steel);   // 문
      box(g, 0.11, 0.8, 0.02, sx * (half - 0.01), 0.1, z0 + 3.45, M.dark);
      box(g, 0.12, 0.16, 1.3, sx * (half - 0.02), ceil - 0.16, z0 + 3.45, M.line);
    }
    for (const x of [-0.62, 0.62]) { bar(g, x, ceil - 0.2, z0, z0 + 2.7, M.steel); for (let z = z0 + 0.2; z < z0 + 2.7; z += 0.42) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.013, 6, 14), M.wall); r.position.set(x, ceil - 0.45, z); g.add(r); box(g, 0.025, 0.2, 0.025, x, ceil - 0.3, z, M.frame); } }
    pole(g, 0, floor, ceil, z0 + 3.45, M.steel, 0.026);
  }
  box(g, half * 2, ceil - floor, 0.1, 0, (floor + ceil) / 2, back, M.wall);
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

window.IncheonCabin = {
  show(host, kind, color) { ensure(host); dispose(); cabin = kind === "bus" ? buildBus(color) : buildTrain(color); scene.add(cabin); canvas.hidden = false; },
  hide() { if (canvas) canvas.hidden = true; dispose(); },
  // lookYaw·lookDown: 고개를 돌린 각도(도). fov: 지도와 같은 세로 시야각(도). speed: 덜컹거림 세기(0~1)
  frame(dt, lookYaw, lookDown, fov, speed) {
    if (!cabin) return; size();
    if (Math.abs(camera.fov - fov) > 0.01) camera.fov = fov; camera.updateProjectionMatrix();
    swayT += dt * (4 + speed * 9);
    camera.position.set(Math.sin(swayT * 0.7) * 0.006 * speed, Math.sin(swayT) * 0.012 * speed, 0);
    camera.rotation.set((-lookDown * Math.PI) / 180, (-lookYaw * Math.PI) / 180, Math.sin(swayT * 0.5) * 0.004 * speed);
    renderer.render(scene, camera);
  },
};
