// 칸으로 나눈 땅 모형들의 꼭짓점을 온 장면이 함께 쓰는 눈금(1/512 m)에 맞춰요(2026-12-26): node tools/lattice_glb.mjs 동네.glb [이름 정규식=^town-land] [붙일 거리(눈금)=4]
// 칸마다 자리를 반올림하는 눈금이 달라서, 맞닿은 칸의 같은 꼭짓점이 1 mm 쯤 어긋나 있었어요. 그 실금으로 밑이 비쳐 보도와 길에 검은 점이 줄지어 반짝였어요.
// 눈금이 2 의 거듭제곱이라 그래픽 카드의 소수 계산에서도 두 칸의 값이 똑같아요.
import fs from "fs"; import zlib from "zlib"; import { pack, readGlb } from "./pack_glb.mjs";
const [file, re = "^town-land", near = "4"] = process.argv.slice(2), NEAR = +near, R = new RegExp(re); let S = 1 / 512, tiles = 0, skip = 0, far = 0;
{ const { js } = readGlb(file); for (const n of js.nodes) if (n.mesh !== undefined && R.test(n.name || "")) for (const p of js.meshes[n.mesh].primitives) { const a = js.accessors[p.attributes.POSITION], s = n.scale || [1, 1, 1]; for (let k = 0; k < 3; k++) far = Math.max(far, (a.max[k] - a.min[k]) * s[k] / 2); } }
while (far > 32700 * S) S *= 2; const seen = new Set(), canon = new Map(); let welded = 0;
// 이미 다른 눈금으로 한 번 반올림된 값이라 한두 눈금 어긋난 짝이 있어요: 먼저 나온 꼭짓점에 붙여요(3 눈금 = 6 mm 안)
const weld = (a) => { const c = a.map((v) => Math.floor(v / 4)); for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) for (let e = -1; e <= 1; e++) for (const q of canon.get(((c[0] + u) * 73856093) ^ ((c[1] + v) * 19349663) ^ ((c[2] + e) * 83492791)) || []) if (Math.abs(q[0] - a[0]) < NEAR && Math.abs(q[1] - a[1]) < Math.min(NEAR, 3) && Math.abs(q[2] - a[2]) < NEAR) { if (q[0] !== a[0] || q[1] !== a[1] || q[2] !== a[2]) welded++; return q; }
  const k = (c[0] * 73856093) ^ (c[1] * 19349663) ^ (c[2] * 83492791); (canon.get(k) || canon.set(k, []).get(k)).push(a); return a; };
const { glb } = pack(file, (names, A, node, js, acc) => {
  if (!R.test(node?.name || "") || node.rotation || node.matrix) return; const r = A[names.indexOf("POSITION")]; if (acc.componentType !== 5122 || acc.normalized) { skip++; return; }
  if (js.meshes[node.mesh].primitives.some((p) => p.attributes.POSITION !== js.meshes[node.mesh].primitives[0].attributes.POSITION)) { skip++; return; }   // 조각마다 자리표가 따로면 노드 하나로 못 옮겨요
  if (seen.has(node)) return; seen.add(node); const P = new Int16Array(r.d.buffer, r.d.byteOffset, r.d.byteLength >> 1), w = r.st >> 1, s = node.scale || [1, 1, 1], t = node.translation || [0, 0, 0], T = [0, 1, 2].map((k) => Math.round(((acc.min[k] + acc.max[k]) / 2 * s[k] + t[k]) / S));
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < r.n; i++) { const W = weld([0, 1, 2].map((k) => Math.round((P[i * w + k] * s[k] + t[k]) / S))); for (let k = 0; k < 3; k++) { const v = Math.max(-32767, Math.min(32767, W[k] - T[k])); P[i * w + k] = v; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } }
  node.translation = T.map((v) => v * S); node.scale = [S, S, S]; acc.min = lo; acc.max = hi; tiles++;
});
fs.writeFileSync(file, zlib.gzipSync(glb, { level: 9, memLevel: 9 })); console.log(file, "눈금", S, "칸", tiles, "건너뜀", skip, "붙인 꼭짓점", welded, "가장 넓은 반쪽", far.toFixed(1));
