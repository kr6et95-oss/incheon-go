// node warp_glb.mjs 들어온.glb 나갈.glb : /tmp/dapwarp.json 의 격자만큼 높이를 내려요(면·간판·울타리·나무·차·불빛)
import fs from "fs"; import zlib from "zlib"; import { pack } from "/home/claude/incheon-go/tools/pack_glb.mjs";
const [src, dst] = process.argv.slice(2), W = JSON.parse(fs.readFileSync("/tmp/dapwarp.json")), D = (x, z) => { const a = (x - W.x0) / W.g, b = (z - W.z0) / W.g; if (!(a > 0 && b > 0 && a < W.nx - 1 && b < W.nz - 1)) return 0; const i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, q = (m, n) => W.d[n * W.nx + m]; return q(i, j) * (1 - u) * (1 - v) + q(i + 1, j) * u * (1 - v) + q(i, j + 1) * (1 - u) * v + q(i + 1, j + 1) * u * v; };
fs.copyFileSync(src, dst); let mv = 0, done = false, cl = 0; const r2 = (v) => +v.toFixed(3);
const { glb } = pack(dst, (names, A, node, js, acc) => {
  if (!done) { done = true; const e = js.scenes[0].extras || {}; const y1 = (L, i, x, z) => (L || []).forEach((q) => { const d = D(q[x], q[z]); if (d) q[i] = r2(q[i] + d); });
    for (const q of e.signs || []) { const d = D(q.at[0], q.at[2]); if (d) { q.at[1] = r2(q.at[1] + d); for (const p of q.road || []) p[1] = r2(p[1] + d); } }
    for (const q of e.fences || []) if (q.length === 6) { const d = D((q[0] + q[2]) / 2, (q[1] + q[3]) / 2); if (d) { q[4] = r2(q[4] + d); q[5] = r2(q[5] + d); } } else if (q.length === 5) { const d = D(q[0], q[1]); if (d) { q[3] = r2(q[3] + d); q[4] = r2(q[4] + d); } }
    y1(e.parked, 1, 0, 2); for (const v of Object.values(e.foliage || {})) if (Array.isArray(v)) y1(v, 1, 0, 2); for (const v of Object.values(e.night?.glow || {})) y1(v, 1, 0, 2); if (e.woodland) y1(e.woodland, 1, 0, 2);
    console.log(Object.fromEntries(Object.entries(e).map(([k, v]) => [k, Array.isArray(v) ? v.length : typeof v]))); }
  if (!node || node.rotation || node.matrix) return; const r = A[names.indexOf("POSITION")]; if (acc.componentType !== 5122 || acc.normalized) return;
  const s = node.scale || [1, 1, 1], t = node.translation || [0, 0, 0], ps = r.st >> 1, Q = new Int16Array(r.d.buffer, r.d.byteOffset, r.d.byteLength >> 1);
  for (let i = 0; i < r.n; i++) { const d = D(Q[i * ps] * s[0] + t[0], Q[i * ps + 2] * s[2] + t[2]); if (!d) continue; let v = Math.round(Q[i * ps + 1] + d / s[1]); if (Math.abs(v) > 32767) { v = Math.max(-32767, Math.min(32767, v)); cl++; } Q[i * ps + 1] = v; if (v < acc.min[1]) acc.min[1] = v; if (v > acc.max[1]) acc.max[1] = v; mv++; }
});
fs.writeFileSync(dst, zlib.gzipSync(glb, { level: 9 })); console.log(dst, "옮긴 꼭짓점", mv, "넘침", cl);
