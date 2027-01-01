// 걷는 동네 모형(assets/walk/*.glb)에 구워 넣은 신호등 눈을 찾아 data/walk-signals.json 에 적어요.
//   MO=/…/package.json node tools/find_signals.mjs
// 신호등은 모두 tools/townkit.py 의 signal() 이 그려서, 눈 세 개(빨강·노랑·초록)와 보행등 두 개의 빛깔이 정해져 있어요. 빛깔이 같은 둥근 판을 모아 가운데와 보는 쪽을 구해요.
// 적는 것: 파일 이름 → { v: [[x, y, z, 보는 쪽 x, z], …] 차 신호(가운데 눈), p: [[x, 빨강 y, 초록 y, z, 보는 쪽 x, z], …] 보행 신호 }
import { createRequire } from "node:module"; import fs from "node:fs"; import zlib from "node:zlib"; import path from "node:path";
const req = createRequire(process.env.MO || "/home/claude/mo/package.json"), { NodeIO } = req("@gltf-transform/core"), { ALL_EXTENSIONS } = req("@gltf-transform/extensions"), { MeshoptDecoder } = req("meshoptimizer"); await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder }), lin = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4), rgb = (h) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16) / 255));
const COL = { r: "#ff4a3a", y: "#7a5a1c", g: "#1f5a3a", pr: "#431b18", pg: "#35d084", pg2: "#2fae6e" }, DIR = path.resolve(import.meta.dirname, "../assets/walk"), out = {};
for (const f of fs.readdirSync(DIR).filter((n) => /\.glb$/.test(n) && !/movers|parked|lite/.test(n)).sort()) {
  let b = fs.readFileSync(path.join(DIR, f)); if (b[0] === 0x1f) b = zlib.gunzipSync(b); const d = await io.readBinary(new Uint8Array(b)), T = { r: [], y: [], g: [], pr: [], pg: [] };
  for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const M = n.getWorldMatrix(); for (const p of m.listPrimitives()) {
    const a = p.getAttribute("POSITION"), col = p.getAttribute("COLOR_0"), ix = p.getIndices(); if (!col) continue; const N = ix ? ix.getCount() : a.getCount(), e = [], at = (i) => { const v = a.getElement(i, []); return [0, 1, 2].map((j) => M[j] * v[0] + M[4 + j] * v[1] + M[8 + j] * v[2] + M[12 + j]); };
    for (let i = 0; i < N; i += 3) { const q = [0, 1, 2].map((k) => (ix ? ix.getScalar(i + k) : i + k)); col.getElement(q[0], e); for (const [k, h] of Object.entries(COL)) { const t = rgb(h); if (t.some((v, j) => Math.abs(v - e[j]) > 0.010 + v * 0.07)) continue; const P = q.map(at), u = P[1].map((v, j) => v - P[0][j]), w = P[2].map((v, j) => v - P[0][j]), nn = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], L = Math.hypot(...nn); if (L / 2 > 0.03 || L < 1e-5 || Math.abs(nn[1] / L) > 0.25) break; T[k === "pg2" ? "pg" : k].push({ P, n: nn.map((v) => v / L), c: [0, 1, 2].map((j) => (P[0][j] + P[1][j] + P[2][j]) / 3) }); break; } }
  } }
  const discs = (L, R) => { const G = []; for (const t of L) { const g = G.find((q) => Math.hypot(...q[0].c.map((v, j) => v - t.c[j])) < R * 2 && q[0].n[0] * t.n[0] + q[0].n[2] * t.n[2] > 0.9); if (g) g.push(t); else G.push([t]); } return G.filter((g) => g.length >= 7 && g.length <= 11).map((g) => { const V = g.flatMap((t) => t.P), lo = [0, 1, 2].map((j) => Math.min(...V.map((v) => v[j]))), hi = [0, 1, 2].map((j) => Math.max(...V.map((v) => v[j]))), n = [0, 2].map((j) => g.reduce((s, t) => s + t.n[j], 0)), l = Math.hypot(...n); return { c: lo.map((v, j) => (v + hi[j]) / 2), n: n.map((v) => v / l), r: (hi[1] - lo[1]) / 2 }; }).filter((q) => q.r > R * 0.7 && q.r < R * 1.4); };
  const near = (q, L, d0, d1, dy) => L.find((o) => { const h = Math.hypot(o.c[0] - q.c[0], o.c[2] - q.c[2]); return h >= d0 && h <= d1 && Math.abs(o.c[1] - q.c[1] - dy) < 0.08 && o.n[0] * q.n[0] + o.n[1] * q.n[1] > 0.95; });
  const Y = discs(T.y, 0.155), Gr = discs(T.g, 0.155), Pr = discs(T.pr, 0.12), v = [], p = [], F = (x) => +x.toFixed(2), F3 = (x) => +x.toFixed(3);
  for (const q of discs(T.r, 0.155)) { const y = near(q, Y, 0.3, 0.55, 0), g = near(q, Gr, 0.7, 1.0, 0); if (y && g) v.push([F(y.c[0]), F(y.c[1]), F(y.c[2]), F3(q.n[0]), F3(q.n[1])]); }
  for (const q of discs(T.pg, 0.12)) { const r = near(q, Pr, 0, 0.1, 0.37); if (r) p.push([F(q.c[0]), F(r.c[1]), F(q.c[1]), F(q.c[2]), F3(q.n[0]), F3(q.n[1])]); }
  if (f === "paeru-hand.glb" && v.length) p.push([-65, 3, 2.66, -29.84, 0, 1]);   // 인천역 앞 서쪽 건널목의 보행등은 네모난 등이라(tools/hand/paeru_st.py) 자리를 적어 줘요
  if (v.length || p.length) out[f.replace(/\.glb$/, "")] = { v, p }; console.log(f, "빨강 판", discs(T.r, 0.155).length, "차", v.length, "보행", p.length, T.r.length, T.pg.length);
}
fs.writeFileSync(path.resolve(import.meta.dirname, "../data/walk-signals.json"), JSON.stringify(out)); console.log(Object.keys(out).length, "곳", fs.statSync(path.resolve(import.meta.dirname, "../data/walk-signals.json")).size, "bytes");
