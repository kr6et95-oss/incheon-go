// 잔손질 층의 가벼운 판: 작은 조각(화분 잎·문고리·장식)은 빼고, 창·문·차양·간판 받침처럼 멀리서도 보이는 조각만 남겨요.
// 휴대폰이 메모리가 모자라 "가볍게" 열 때 써요(빈 벽에 간판만 남지 않게).   node glb_lite.mjs in.glb out.glb [작은 조각 기준 m] [넓이 기준 m²]
import fs from "fs"; import zlib from "zlib"; import { createRequire } from "module"; import { pathToFileURL } from "url";
const req = createRequire(process.env.GT || "/home/claude/gt/"), imp = (n) => import(pathToFileURL(req.resolve(n)).href);
const { NodeIO, VertexLayout } = await imp("@gltf-transform/core"), { ALL_EXTENSIONS } = await imp("@gltf-transform/extensions"), { MeshoptDecoder } = await imp("meshoptimizer");
await MeshoptDecoder.ready; const io = new NodeIO().setVertexLayout(VertexLayout.SEPARATE).registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const unz = (f) => { const b = fs.readFileSync(f); return b[0] === 0x1f ? zlib.gunzipSync(b) : b; };
const [, , src, out, ext = "1.0", area = ".10"] = process.argv, doc = await io.readBinary(new Uint8Array(unz(src))), root = doc.getRoot(); let tot = 0, kept = 0; const H = {};
for (const node of root.listNodes()) {
  const mesh = node.getMesh(); if (!mesh) continue; const s = node.getScale()[0], K = [];
  for (const pr of mesh.listPrimitives()) {
    const P = pr.getAttribute("POSITION").getArray(), I = pr.getIndices().getArray(), nt = I.length / 3, key = new Map(), id = new Int32Array(P.length / 3); tot += nt;
    for (let v = 0; v < id.length; v++) { const k = P[v * 3] + "," + P[v * 3 + 1] + "," + P[v * 3 + 2]; let q = key.get(k); if (q === undefined) { q = key.size; key.set(k, q); } id[v] = q; }
    const up = Int32Array.from({ length: key.size }, (_, i) => i), find = (a) => { while (up[a] !== a) a = up[a] = up[up[a]]; return a; };
    for (let t = 0; t < nt; t++) { const a = find(id[I[t * 3]]), b = find(id[I[t * 3 + 1]]), c = find(id[I[t * 3 + 2]]); up[b] = a; up[find(c)] = a; }
    const S = new Map();
    for (let t = 0; t < nt; t++) {
      const r = find(id[I[t * 3]]), g = [0, 1, 2].map((k) => { const v = I[t * 3 + k] * 3; return [P[v] * s, P[v + 1] * s, P[v + 2] * s]; }); let q = S.get(r); if (!q) S.set(r, q = { lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9], a: 0, n: 0 });
      for (const p of g) for (let k = 0; k < 3; k++) { q.lo[k] = Math.min(q.lo[k], p[k]); q.hi[k] = Math.max(q.hi[k], p[k]); }
      const u = g[1].map((v, k) => v - g[0][k]), w = g[2].map((v, k) => v - g[0][k]); q.a += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2; q.n++;
    }
    const big = (q) => { const e = [0, 1, 2].map((k) => q.hi[k] - q.lo[k]).sort((a, b) => b - a); return e[0] >= +ext && q.a / q.n > .012 * Math.min(1, q.n / 40) && q.a >= +area; };
    if (process.env.STAT) for (const q of S.values()) for (const [E, A] of [[.5, .05], [1, .1], [1, .2], [1.5, .3], [2, .5]]) if (Math.max(...[0, 1, 2].map((k) => q.hi[k] - q.lo[k])) >= E && q.a >= A) H[E + "/" + A] = (H[E + "/" + A] || 0) + q.n;
    const keep = []; for (let t = 0; t < nt; t++) if (big(S.get(find(id[I[t * 3]])))) keep.push(I[t * 3], I[t * 3 + 1], I[t * 3 + 2]); kept += keep.length / 3;
    if (keep.length) K.push([pr, keep]); else pr.dispose();
  }
  if (K.length) {                                                                  // 한 모형의 두 재질(벽·유리)은 꼭짓점을 함께 써요
    const A0 = K[0][0], nv = A0.getAttribute("POSITION").getCount(), map = new Int32Array(nv).fill(-1), buf = root.listBuffers()[0]; let n = 0; for (const [, keep] of K) for (const v of keep) if (map[v] < 0) map[v] = n++;
    const att = A0.listSemantics().map((sem) => { const A = A0.getAttribute(sem), m = A.getElementSize(), a = A.getArray(), d = new a.constructor(n * m); for (let v = 0; v < nv; v++) if (map[v] >= 0) for (let k = 0; k < m; k++) d[map[v] * m + k] = a[v * m + k]; return [sem, doc.createAccessor().setType(A.getType()).setNormalized(A.getNormalized()).setBuffer(buf).setArray(d)]; });
    for (const [pr, keep] of K) { pr.setIndices(doc.createAccessor().setType("SCALAR").setBuffer(buf).setArray((n > 65535 ? Uint32Array : Uint16Array).from(keep, (v) => map[v]))); for (const [sem, a] of att) pr.setAttribute(sem, a); }
  }
  if (!mesh.listPrimitives().length) { node.dispose(); mesh.dispose(); }
}
for (const a of root.listAccessors()) if (a.listParents().length < 2) a.dispose();
for (const e of root.listExtensionsUsed()) if (/meshopt/i.test(e.extensionName)) e.dispose();
console.log("tris", tot, "->", kept, H); await io.write(out, doc);
