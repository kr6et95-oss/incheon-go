// 걷는 장면 속 건물 안(따로 지은 작은 모형)을 끼워 넣어요: 벽에 문 자리를 도려내고, 안쪽 모형을 둘레 동네에 합쳐요. (2027-01-02)
//   모형(extras): carve { o, t, box: [[x0, x1, y0, y1, z0, z1], …], wipe } — 건물 틀에서 비워 낼 자리 · shutFence — 아직 열지 않은 문 앞의 막는 선
//   이름: town-shut-* 닫힌 유리문(열면 빠져요) · town-open-* 열린 유리문(닫혀 있으면 빠져요)
import * as THREE from "three";

/** 삼각형들에서 상자 자리를 도려내요. 걸친 삼각형은 상자 밖 조각만 새 모형(같은 이름·재질)으로 남겨요 */
export function carveBoxes(root, { o, t, box }) {
  root.updateMatrixWorld(true); const n = [-t[1], t[0]], v = new THREE.Vector3(), EPS = 1e-4; let cutN = 0;
  const W = new THREE.Box3();
  for (const b of box) for (const x of [b[0], b[1]]) for (const z of [b[4], b[5]]) for (const y of [b[2], b[3]]) W.expandByPoint(v.set(o[0] + t[0] * x + n[0] * z, y, o[1] + t[1] * x + n[1] * z));
  const clip = (P, ax, at, s) => { const out = []; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length], da = s * (a.p[ax] - at), db = s * (b.p[ax] - at); if (da >= 0) out.push(a); if ((da > 0 && db < 0) || (da < 0 && db > 0)) { const k = da / (da - db); out.push({ p: a.p.map((q, j) => q + (b.p[j] - q) * k), w: a.w.map((q, j) => q + (b.w[j] - q) * k) }); } } return out; };
  const add = [], L = [0, 0, 0], H = [0, 0, 0], B0 = [0, 2, 4].map((k) => Math.min(...box.map((b) => b[k]))), B1 = [1, 3, 5].map((k) => Math.max(...box.map((b) => b[k])));
  root.traverse((m) => {
    if (!m.isMesh || !m.geometry?.index || m.isInstancedMesh) return; const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); if (!g.boundingBox.clone().applyMatrix4(m.matrixWorld).intersectsBox(W)) return;
    const P = g.attributes.position, I = g.index.array, keep = [], names = Object.keys(g.attributes), A = names.map((k) => g.attributes[k]), put = names.map(() => []); let hit = false, nv = 0;
    const X = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); const x = v.x - o[0], z = v.z - o[1]; X[i * 3] = x * t[0] + z * t[1]; X[i * 3 + 1] = v.y; X[i * 3 + 2] = x * n[0] + z * n[1]; }
    for (let i = 0; i < I.length; i += 3) {
      const a = I[i] * 3, b_ = I[i + 1] * 3, c_ = I[i + 2] * 3; let out = false; for (let k = 0; k < 3; k++) { L[k] = Math.min(X[a + k], X[b_ + k], X[c_ + k]); H[k] = Math.max(X[a + k], X[b_ + k], X[c_ + k]); if (L[k] >= B1[k] || H[k] <= B0[k]) { out = true; break; } }
      if (out) { keep.push(I[i], I[i + 1], I[i + 2]); continue; }
      const q = [a, b_, c_].map((e) => [X[e], X[e + 1], X[e + 2]]), lo = L, hi = H; let parts = null; for (const b of box) {
        if (lo[0] >= b[1] - EPS || hi[0] <= b[0] + EPS || lo[1] >= b[3] - EPS || hi[1] <= b[2] + EPS || lo[2] >= b[5] - EPS || hi[2] <= b[4] + EPS) continue;
        parts ||= [q.map((p, k) => ({ p, w: [0, 1, 2].map((j) => +(j === k)) }))]; const next = [];
        for (let R of parts) { for (const [ax, at, s] of [[0, b[0], -1], [0, b[1], 1], [1, b[2], -1], [1, b[3], 1], [2, b[4], -1], [2, b[5], 1]]) { const out = clip(R, ax, at, s); if (out.length > 2) next.push(out); R = clip(R, ax, at, -s); if (R.length < 3) break; } }
        parts = next;
      }
      if (!parts) { keep.push(I[i], I[i + 1], I[i + 2]); continue; }
      hit = true; cutN++; for (const R of parts) { for (let k = 1; k < R.length - 1; k++) for (const c of [R[0], R[k], R[k + 1]]) { A.forEach((a, j) => { for (let e = 0; e < a.itemSize; e++) put[j].push(c.w[0] * a.getComponent(I[i], e) + c.w[1] * a.getComponent(I[i + 1], e) + c.w[2] * a.getComponent(I[i + 2], e)); }); nv++; } }
    }
    if (!hit) return; g.setIndex(keep.length ? keep : [0, 0, 0]); if (!nv) return;
    const h = new THREE.BufferGeometry(); names.forEach((k, j) => h.setAttribute(k, new THREE.BufferAttribute(new Float32Array(put[j]), A[j].itemSize))); h.setIndex([...Array(nv).keys()]);
    const c = new THREE.Mesh(h, m.material); c.name = m.name || m.parent?.name || ""; c.userData = m.userData; c.matrixAutoUpdate = true; c.position.copy(m.position); c.quaternion.copy(m.quaternion); c.scale.copy(m.scale); add.push([m.parent || root, c]);
  });
  for (const [p, c] of add) p.add(c); root.updateMatrixWorld(true); return cutN;
}

/** 안쪽 모형을 동네에 끼워요. open: 걸어 들어갈 수 있는지 */
export function joinRoom(town, statics, room, open) {
  const E = room.scene.userData, T = town.scene.userData; const cuts = [].concat(E.carve); for (const c of cuts) for (const s of [town.scene, statics?.scene]) if (s) carveBoxes(s, c);
  if (open) { const { o, t, wipe: w } = cuts[0], v = new THREE.Vector3(); town.scene.traverse((m) => {   // '벽으로 닫힌 자리' 표시도 걷어 내야 걸어 다닐 수 있어요
    if (!m.isMesh || !/^town-nowalk-inside/.test(m.name || m.parent?.name || "")) return; const P = m.geometry.attributes.position, I = m.geometry.index.array, keep = []; for (let i = 0; i < I.length; i += 3) { let x = 0, z = 0; for (let k = 0; k < 3; k++) { v.fromBufferAttribute(P, I[i + k]).applyMatrix4(m.matrixWorld); x += v.x / 3 - o[0] / 3; z += v.z / 3 - o[1] / 3; } const a = x * t[0] + z * t[1], b = -x * t[1] + z * t[0]; if (!(a > w[0] - 6 && a < w[1] && b > w[2] - 1 && b < w[3] + 1)) keep.push(I[i], I[i + 1], I[i + 2]); } if (keep.length !== I.length) m.geometry.setIndex(keep.length ? keep : [0, 0, 0]); }); }
  if (open && T.fences) { const { o, t, wipe: w } = cuts[0], R = [w[0], w[4], w[2] - 0.6, w[3] + 0.75], uv = (x, z) => [(x - o[0]) * t[0] + (z - o[1]) * t[1], -(x - o[0]) * t[1] + (z - o[1]) * t[0]];   // 건물 앞을 통째로 막던 선은 안쪽 모형의 벽이 대신 막아요: 방 자리에 든 토막만 빼요
    T.fences = T.fences.flatMap((f) => { if (f.length !== 4 && f.length !== 6) return [f]; const a = uv(f[0], f[1]), b = uv(f[2], f[3]), d = [b[0] - a[0], b[1] - a[1]]; let k0 = 0, k1 = 1; for (const k of [0, 1]) { const lo = R[k * 2], hi = R[k * 2 + 1]; if (Math.abs(d[k]) < 1e-6) { if (a[k] < lo || a[k] > hi) return [f]; continue; } const p = (lo - a[k]) / d[k], q = (hi - a[k]) / d[k]; k0 = Math.max(k0, Math.min(p, q)); k1 = Math.min(k1, Math.max(p, q)); } if (k0 >= k1) return [f]; const at = (k) => [f[0] + (f[2] - f[0]) * k, f[1] + (f[3] - f[1]) * k], out = []; if (k0 > 0.001) out.push([f[0], f[1], ...at(k0), ...f.slice(4)]); if (k1 < 0.999) out.push([...at(k1), f[2], f[3], ...f.slice(4)]); return out; }); }
  const gone = open ? /^town-shut-/ : /^town-(nowalk-)?open-/; town.scene.add(...[...room.scene.children].filter((c) => !gone.test(c.name || "")));
  if (E.foliage?.trees?.length) { const f = (T.foliage ||= { trees: [], bushes: [] }); f.trees = [...(f.trees || []), ...E.foliage.trees]; }
  T.vendors = [...(T.vendors || []), ...(E.people || [])];
  T.signs = [...(T.signs || []), ...(E.signs || [])]; T.spots = { ...(T.spots || {}), ...(open ? E.spots : {}) }; T.hall = [...[].concat(T.hall || []), ...[].concat(E.hall || [])]; T.fences = [...(T.fences || []), ...((open ? E.openFence : E.shutFence) || [])];
  return town;
}

/** 새로 지은 자리(all)에 남은 옛 경계석·막는 선을 빼요 */
export function trimEdges(list, room) {
  const S = [].concat(room?.scene.userData.carve || []).filter((c) => c.all); if (!list || !S.length) return list;
  const inn = (x, z) => S.some(({ o, t, box }) => { const a = (x - o[0]) * t[0] + (z - o[1]) * t[1], b = -(x - o[0]) * t[1] + (z - o[1]) * t[0]; return box.some((q) => a > q[0] - 0.3 && a < q[1] + 0.3 && b > q[4] - 0.3 && b < q[5] + 0.3); });
  const out = list.filter((L) => { let k = 0; for (let i = 0; i < L.n; i++) if (inn(L.P[i * 4], L.P[i * 4 + 1])) k++; return k < L.n * 0.5; });
  out.walls = (list.walls || []).filter((w) => !inn((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)); out.fill = (list.fill || []).filter((f) => !inn(f.P[0], f.P[2])); return out;
}
