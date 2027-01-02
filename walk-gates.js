// '준비 중' 울타리: 아직 거리사진과 견주어 보지 못한 길로 들어가지 못하게 막아요(2026-12-27).
// 자리와 높이는 tools/gates.py 가 셈해 assets/walk/gates/<장면>.json 에 적어 둬요. 고증이 끝난 구역은 그 도구에서 열린 땅에 더하면 울타리가 물러나요.
import * as THREE from "three";
export async function loadGates(url) { const r = await fetch(url); if (!r.ok) throw new Error(`울타리 자료를 받지 못했어요 (${r.status})`); return (await r.json()).g; }
/** 걷는 곳 지도에 넣을 막는 선 [x0, z0, x1, z1, 아래, 위]. h: 생울타리·난간이 이미 서 있는 자리라 울타리를 그리지 않고 막기만 해요 */
export const gateFences = (G) => G.flatMap(({ p }) => p.slice(1).map((b, i) => { const a = p[i]; return [a[0], a[1], b[0], b[1], Math.min(a[2], b[2]) - 2.5, Math.max(a[2], b[2]) + 3]; }));
let board = null;
function boardTexture() {
  if (board) return board; const c = document.createElement("canvas"); c.width = 512; c.height = 256; const g = c.getContext("2d");
  g.fillStyle = "#f7f1e2"; g.fillRect(0, 0, 512, 256); g.strokeStyle = "#2f7d6b"; g.lineWidth = 14; g.strokeRect(12, 12, 488, 232); g.textAlign = "center"; g.textBaseline = "middle";
  g.fillStyle = "#2f7d6b"; g.font = "800 92px Pretendard, 'Noto Sans KR', sans-serif"; g.fillText("준비 중", 256, 100); g.fillStyle = "#4a4338"; g.font = "600 31px Pretendard, 'Noto Sans KR', sans-serif"; g.fillText("실제 거리와 똑같이 만들고 있어요", 256, 188);
  board = new THREE.CanvasTexture(c); board.colorSpace = THREE.SRGBColorSpace; board.anisotropy = 4; return board;
}
const WOOD = new THREE.Color("#b98a58"), RAIL = new THREE.Color("#e9dfc8"), ROPE = new THREE.Color("#8f7a58");
/** 눈에 보이는 울타리: 짧은 길목은 가로널 울타리, 긴 가장자리는 말뚝과 밧줄. 팻말은 14 m 마다 하나씩 */
export function makeGates(G) {
  G = G.filter((q) => !q.h);
  const SP = [], SU = [], SI = [], B = new Map(), put = []; const v = new THREE.Vector3();   // B: 90 m 칸마다 한 덩어리(화면 밖은 안 그리게)
  const beam = (a, b, w, h, col) => {                                          // a → b 로 놓인 각목
    const d = new THREE.Vector3().subVectors(b, a), up = Math.abs(d.y) > .9 * d.length() ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0), s = new THREE.Vector3().crossVectors(d, up).normalize().multiplyScalar(w / 2), u = new THREE.Vector3().crossVectors(s, d).normalize().multiplyScalar(h / 2), o = [];
    const key = Math.floor(a.x / 90) + "," + Math.floor(a.z / 90); let Q_ = B.get(key); if (!Q_) B.set(key, Q_ = [[], [], []]); const [P, C, I] = Q_;
    for (const e of [a, b]) for (const [k, l] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) o.push(v.copy(e).addScaledVector(s, k).addScaledVector(u, l).toArray());
    for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [3, 2, 1, 0], [4, 5, 6, 7]]) { const n = P.length / 3; for (const k of f) { P.push(...o[k]); C.push(col.r, col.g, col.b); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  };
  for (const { p } of G) {
    const at = p.map((q) => new THREE.Vector3(q[0], q[2], q[1])), len = [0]; for (let i = 1; i < at.length; i++) len.push(len[i - 1] + Math.hypot(at[i].x - at[i - 1].x, at[i].z - at[i - 1].z)); const L = len[len.length - 1]; if (L < .3) continue;
    const point = (s) => { let i = 1; while (i < len.length - 1 && len[i] < s) i++; const k = Math.min(1, Math.max(0, (s - len[i - 1]) / Math.max(1e-6, len[i] - len[i - 1]))); return new THREE.Vector3().lerpVectors(at[i - 1], at[i], k); };
    const rope = L > 26, n = Math.max(1, Math.round(L / (L > 70 ? 3.6 : rope ? 2.8 : 1.7))), Q = Array.from({ length: n + 1 }, (_, i) => point(L * i / n)), H = rope ? .95 : 1.05, lift = (q, y) => q.clone().setY(q.y + y);
    for (const q of Q) beam(lift(q, -.4), lift(q, H + .06), .1, .1, WOOD);
    for (let i = 0; i < n; i++) if (rope) { for (const y of [.45, .85]) { const m = Q[i].clone().lerp(Q[i + 1], .5); m.y += y - .09; beam(lift(Q[i], y), m, .035, .035, ROPE); beam(m, lift(Q[i + 1], y), .035, .035, ROPE); } } else for (const y of [.30, .62, .94]) beam(lift(Q[i], y), lift(Q[i + 1], y), .04, .15, RAIL);
    const m = L < 1.5 ? 0 : Math.max(1, Math.round(L / (L > 70 ? 24 : 14)));
    for (let k = 0; k < m; k++) {
      const s = L * (k + .5) / m, a = point(Math.max(0, s - .8)), b = point(Math.min(L, s + .8)), c = point(s), t = new THREE.Vector3(b.x - a.x, 0, b.z - a.z).normalize(), w = Math.min(.8, L * .45), y = c.y + (rope ? .55 : .42); if (put.some((q) => Math.hypot(q.x - c.x, q.z - c.z) < 7)) continue; put.push(c); beam(lift(c, 0), lift(c, rope ? .6 : .4), .07, .07, WOOD);
      for (const f of [1, -1]) { const o = new THREE.Vector3(t.z, 0, -t.x).multiplyScalar(f * .07), i0 = SP.length / 3; for (const [u, h, tu, tv] of [[-1, 0, 0, 0], [1, 0, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]]) { SP.push(c.x + t.x * u * w * f * -1 + o.x, y + h * w, c.z + t.z * u * w * f * -1 + o.z); SU.push(tu, tv); } SI.push(i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3); }
    }
  }
  const g = new THREE.Group(); g.name = "walk-gates"; if (!B.size) return g; const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 });
  for (const [P, C, I] of B.values()) { const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute("color", new THREE.Float32BufferAttribute(C, 3)); geo.setIndex(I); geo.computeVertexNormals(); const f = new THREE.Mesh(geo, mat); f.name = "walk-gate-rail"; f.castShadow = false; f.receiveShadow = true; g.add(f); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(SP, 3)); sg.setAttribute("uv", new THREE.Float32BufferAttribute(SU, 2)); sg.setIndex(SI); sg.computeVertexNormals();
  const sign = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ map: boardTexture(), roughness: .8, emissive: 0xffffff, emissiveMap: boardTexture(), emissiveIntensity: .10, side: THREE.DoubleSide })); sign.name = "walk-gate-sign"; g.add(sign);
  const S = G.flatMap(({ p }) => p.slice(1).map((b, i) => [p[i][0], p[i][1], b[0], b[1]]));
  g.userData.near = (x, z, r = 2.2) => S.some(([a, b, c, d]) => { const ux = c - a, uz = d - b, k = Math.min(1, Math.max(0, ((x - a) * ux + (z - b) * uz) / Math.max(1e-6, ux * ux + uz * uz))); return Math.hypot(a + ux * k - x, b + uz * k - z) < r; });
  return g;
}
