// 걸어보기 GLB 를 모습은 그대로 두고 다시 꾸려요(2026-12-25): node tools/pack_glb.mjs [--check] 파일.glb …
//  1. 세모를 가까운 것끼리 이웃하도록 늘어놓아요 → 걸어보기(walk-3d.js splitFar)가 잘게 끊어 화면 밖 조각을 안 그려요
//  2. 똑같은 꼭짓점은 하나로, 꼭짓점 차례도 쓰는 순서대로 → 그래픽 카드가 덜 읽고, 압축도 더 잘 돼요
//  3. 통째로 gzip → 내려받는 크기가 절반 아래로. 이름은 .glb 그대로이고, 읽는 쪽(glb-load.js · tools/glbread.py)이 첫 두 글자를 보고 풀어요
// 세모·색·법선·재질·이름은 하나도 바뀌지 않아요. --check 는 바꾸기 전과 뒤의 세모가 똑같은지 견줘요.
// 필요한 것: npm i meshoptimizer (NODE_PATH 또는 이 폴더의 node_modules)
import fs from "fs"; import zlib from "zlib"; import { createRequire } from "module"; import { pathToFileURL } from "url";
const R = createRequire(process.env.MO || import.meta.url), at = (f) => import(pathToFileURL(R.resolve(f)).href);
const { MeshoptEncoder: ENC } = await at("meshoptimizer/encoder"), { MeshoptDecoder: DEC } = await at("meshoptimizer/decoder"); await ENC.ready; await DEC.ready;
const LEAF = +process.env.LEAF || 2048, X = "EXT_meshopt_compression", SZ = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, TA = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
export function readGlb(file) {
  let b = fs.readFileSync(file); if (b[0] === 0x1f && b[1] === 0x8b) b = zlib.gunzipSync(b);
  const n = b.readUInt32LE(12), js = JSON.parse(b.subarray(20, 20 + n)), o = 20 + n; return { js, bin: b.subarray(o + 8, o + 8 + b.readUInt32LE(o)), size: b.length };
}
function views({ js, bin }) {   // 버퍼뷰마다 압축을 푼 바이트(필터는 풀지 않은 채: 그대로 다시 담으려고)
  const bufs = js.buffers.map((q, i) => (i === 0 ? bin : null));
  return js.bufferViews.map((v) => { const e = v.extensions?.[X]; if (!e) return { data: bufs[v.buffer]?.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength), stride: v.byteStride || 0, filter: null };
    const out = new Uint8Array(e.count * e.byteStride), src = bufs[e.buffer].subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength); DEC.decodeGltfBuffer(out, e.count, e.byteStride, src, e.mode, "NONE"); return { data: out, stride: e.byteStride, filter: e.filter && e.filter !== "NONE" ? e.filter : null }; });
}
function raw(js, V, i) {   // 접근자 하나를 꼭 붙은 바이트로 (줄 너비는 4의 배수)
  const a = js.accessors[i], v = V[a.bufferView], w = SZ[a.componentType] * NC[a.type], st = v.stride || w, o = a.byteOffset || 0;
  if (o === 0 && st % 4 === 0 && v.data.length === st * a.count) return { d: v.data, st, w, n: a.count, filter: v.filter };
  const s2 = a.type === "SCALAR" ? w : Math.ceil(w / 4) * 4; if (v.filter) throw new Error("필터가 있는 섞인 버퍼"); const d = new Uint8Array(s2 * a.count); for (let k = 0; k < a.count; k++) d.set(v.data.subarray(o + k * st, o + k * st + w), k * s2); return { d, st: s2, w, n: a.count, filter: null };
}
const idx32 = (js, V, i) => { const r = raw(js, V, i), T = TA[js.accessors[i].componentType]; return Uint32Array.from(new T(r.d.slice().buffer, 0, r.n)); };
function kd(cen, n) {   // 세모 n 개를 공간에서 반씩 나눠 늘어놓은 차례(LEAF 개씩 한 덩어리)
  const ord = Uint32Array.from({ length: n }, (_, i) => i), st = [[0, n]];
  while (st.length) { const [a, b] = st.pop(), c = b - a; if (c <= LEAF) { ord.set(ord.slice(a, b).sort(), a); continue; }   // 덩어리 안에서는 원래 차례(네모 두 세모가 이웃한 채라 압축이 잘 돼요)
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = a; i < b; i++) for (let k = 0; k < 3; k++) { const q = cen[ord[i] * 3 + k]; if (q < lo[k]) lo[k] = q; if (q > hi[k]) hi[k] = q; }
    let ax = 0; const e = [hi[0] - lo[0], (hi[1] - lo[1]) * .8, hi[2] - lo[2]]; if (e[1] > e[ax]) ax = 1; if (e[2] > e[ax]) ax = 2;
    const sub = ord.slice(a, b).sort((p, q) => cen[p * 3 + ax] - cen[q * 3 + ax] || p - q); ord.set(sub, a); const m = a + Math.ceil(Math.ceil(c / LEAF) / 2) * LEAF; if (m < b) st.push([a, m], [m, b]); }
  return ord;
}
export function pack(file, edit = null) {   // edit(이름들, 자료들, 노드): 꾸리기 전에 꼭짓점을 고치고 싶을 때(tools/sink_ground.mjs)
  const g = readGlb(file), { js } = g, V = views(g), st = { tri: 0, v0: 0, v1: 0 }, data = new Map();   // 접근자 번호 → { d, st, n, filter, mode }
  const nm = js.meshes.map(() => []); for (const q of js.nodes || []) if (q.mesh !== undefined) nm[q.mesh].push(q.name || "");
  const groups = new Map(), used = new Map(); js.meshes.forEach((m, mi) => m.primitives.forEach((p) => { const k = JSON.stringify(Object.entries(p.attributes).sort()); if (!groups.has(k)) groups.set(k, []); groups.get(k).push({ p, mi }); for (const a of Object.values(p.attributes)) { if (!used.has(a)) used.set(a, new Set()); used.get(a).add(k); } }));
  const ixUse = new Map(); for (const L of groups.values()) for (const { p } of L) ixUse.set(p.indices, (ixUse.get(p.indices) || 0) + 1);
  for (const [k, L] of groups) {
    const at = L[0].p.attributes, names = Object.keys(at), free = names.every((q) => used.get(at[q]).size === 1 && !/JOINTS|WEIGHTS/.test(q)) && L.every(({ p }) => (p.mode ?? 4) === 4 && p.indices !== undefined && !p.targets && ixUse.get(p.indices) === 1);
    if (!free) continue;
    const A = names.map((q) => raw(js, V, at[q])); let n = A[0].n; if (A.some((q) => q.n !== n)) continue; st.v0 += n; const more = [];
    if (edit) for (const mi of new Set(L.map((q) => q.mi))) { const f = edit(names, A, js.nodes.find((q) => q.mesh === mi), js, js.accessors[at.POSITION]); if (f) more.push([mi, f]); }
    n = A[0].n;   // edit 가 돌려준 함수는 그 모형의 세모 번호표를 고쳐요(세모를 빼거나 더할 때: tools/mend_glb.mjs)
    const IX = new Map(L.map(({ p, mi }) => [p, more.reduce((I, [m, f]) => (m === mi ? f(I, p) : I), idx32(js, V, p.indices))]));
    // 똑같은 꼭짓점 하나로
    const w = A.reduce((s, q) => s + q.st, 0), row = Buffer.alloc(w), seen = new Map(), same = new Uint32Array(n); for (let i = 0; i < n; i++) { let o = 0; for (const q of A) { row.set(q.d.subarray(i * q.st, i * q.st + q.st), o); o += q.st; } const h = row.toString("latin1"); const f = seen.get(h); if (f === undefined) { seen.set(h, i); same[i] = i; } else same[i] = f; }
    const P = js.accessors[at.POSITION], PT = TA[P.componentType], pr = A[names.indexOf("POSITION")], pos = new PT(pr.d.slice().buffer), ps = pr.st / SZ[P.componentType];
    const to = new Int32Array(n).fill(-1); const from = []; let nv = 0;
    if (!process.env.VSORT) { const u = new Uint8Array(n); for (const { p } of L) for (const i of IX.get(p)) u[same[i]] = 1; for (let i = 0; i < n; i++) if (u[i]) { to[i] = nv++; from.push(i); } }
    for (const { p, mi } of L) {
      let I = IX.get(p).slice(); for (let i = 0; i < I.length; i++) I[i] = same[I[i]]; const nt = I.length / 3; st.tri += nt;
      const mt = js.materials?.[p.material], keep = mt?.alphaMode === "BLEND" || nm[mi].some((q) => /people|pane|-clear/.test(q)) || nt < LEAF * 1.5;
      if (!keep) { const cen = new Float32Array(nt * 3); for (let t = 0; t < nt; t++) for (let c = 0; c < 3; c++) cen[t * 3 + c] = (pos[I[t * 3] * ps + c] + pos[I[t * 3 + 1] * ps + c] + pos[I[t * 3 + 2] * ps + c]) / 3; const o = kd(cen, nt), J = new Uint32Array(I.length); for (let t = 0; t < nt; t++) { J[t * 3] = I[o[t] * 3]; J[t * 3 + 1] = I[o[t] * 3 + 1]; J[t * 3 + 2] = I[o[t] * 3 + 2]; } I = J; }
      for (let i = 0; i < I.length; i++) { if (to[I[i]] < 0) { to[I[i]] = nv++; from.push(I[i]); } I[i] = to[I[i]]; }
      const big = js.accessors[p.indices].componentType === 5125 && nv > 65535 || nv > 65535; const T = big ? Uint32Array : Uint16Array; data.set(p.indices, { d: new Uint8Array(T.from(I).buffer), st: T.BYTES_PER_ELEMENT, n: I.length, mode: process.env.IX || "INDICES", ct: big ? 5125 : 5123 });
    }
    // 뒤 조각에서 꼭짓점이 65535 를 넘었으면 앞 조각은 작은 번호라 그대로 괜찮아요
    names.forEach((q, i) => { const r = A[i], d = new Uint8Array(nv * r.st); for (let k = 0; k < nv; k++) d.set(r.d.subarray(from[k] * r.st, from[k] * r.st + r.st), k * r.st); data.set(at[q], { d, st: r.st, n: nv, mode: "ATTRIBUTES", filter: r.filter }); }); st.v1 += nv;
  }
  // 나머지 접근자·버퍼뷰(그림 등)는 그대로 옮겨요
  const parts = [], bv = []; let off = 0; const push = (u8) => { const o = off; parts.push(u8); off += u8.length; const pad = (4 - off % 4) % 4; if (pad) { parts.push(new Uint8Array(pad)); off += pad; } return o; }; let raw0 = 0; const map = new Map();
  js.accessors.forEach((a, i) => { if (a.bufferView === undefined) return; const q = data.get(i);
    if (q) { const src = q.d, enc = ENC.encodeGltfBuffer(src, q.n, q.st, q.mode, 0), o = push(enc); bv.push({ buffer: 1, byteOffset: raw0, byteLength: src.length, ...(q.mode === "ATTRIBUTES" ? { byteStride: q.st, target: 34962 } : { target: 34963 }), extensions: { [X]: { buffer: 0, byteOffset: o, byteLength: enc.length, byteStride: q.st, count: q.n, mode: q.mode, ...(q.filter ? { filter: q.filter } : {}) } } }); raw0 += Math.ceil(src.length / 4) * 4; a.bufferView = bv.length - 1; delete a.byteOffset; a.count = q.n; if (q.ct) a.componentType = q.ct; return; }
    const k = a.bufferView; if (!map.has(k)) map.set(k, copy(k)); a.bufferView = map.get(k); });
  function copy(k) { const v = js.bufferViews[k], e = v.extensions?.[X]; if (e) { const o = push(g.bin.subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength)); bv.push({ ...v, buffer: 1, byteOffset: raw0, extensions: { [X]: { ...e, buffer: 0, byteOffset: o } } }); raw0 += Math.ceil(v.byteLength / 4) * 4; } else { const o = push(g.bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength)); bv.push({ ...v, buffer: 0, byteOffset: o }); } return bv.length - 1; }
  for (const im of js.images || []) if (im.bufferView !== undefined) { if (!map.has(im.bufferView)) map.set(im.bufferView, copy(im.bufferView)); im.bufferView = map.get(im.bufferView); }
  js.bufferViews = bv; js.buffers = [{ byteLength: off }, ...(raw0 ? [{ byteLength: raw0, extensions: { [X]: { fallback: true } } }] : [])]; js.extensionsUsed = [...new Set([...(js.extensionsUsed || []), X])]; js.extensionsRequired = [...new Set([...(js.extensionsRequired || []), X])];
  let J = Buffer.from(JSON.stringify(js)); J = Buffer.concat([J, Buffer.alloc((4 - J.length % 4) % 4, 32)]); const B = Buffer.concat(parts), H = Buffer.alloc(20), H2 = Buffer.alloc(8); H.write("glTF", 0); H.writeUInt32LE(2, 4); H.writeUInt32LE(28 + J.length + B.length, 8); H.writeUInt32LE(J.length, 12); H.write("JSON", 16); H2.writeUInt32LE(B.length, 0); H2.write("BIN\0", 4);
  return { glb: Buffer.concat([H, J, H2, B]), st };
}
function digest(g) {   // 세모 모음의 지문: 차례·시작 꼭짓점과 상관없이 같으면 같은 값
  const V = views(g), { js } = g, out = new Map(); js.meshes.forEach((m, mi) => m.primitives.forEach((p) => { if ((p.mode ?? 4) !== 4) return; const A = Object.keys(p.attributes).sort().map((q) => raw(js, V, p.attributes[q])), I = p.indices !== undefined ? idx32(js, V, p.indices) : Uint32Array.from({ length: A[0].n }, (_, i) => i); const hv = new Map(), H = (i) => { let h = hv.get(i); if (h === undefined) { let a = 2166136261, b = 5381; for (const q of A) for (let k = 0; k < q.w; k++) { const c = q.d[i * q.st + k]; a = Math.imul(a ^ c, 16777619) >>> 0; b = (Math.imul(b, 33) + c) >>> 0; } h = a * 2097152 + (b & 2097151); hv.set(i, h); } return h; };
    let s0 = 0, s1 = 0; for (let t = 0; t < I.length; t += 3) { let a = H(I[t]), b = H(I[t + 1]), c = H(I[t + 2]); const lt = (p, q) => p[0] - q[0] || p[1] - q[1] || p[2] - q[2]; let m = [a, b, c]; for (const r of [[b, c, a], [c, a, b]]) if (lt(r, m) < 0) m = r; [a, b, c] = m; const h = (a % 4294967291) * 3 + (b % 4294967291) * 5 + (c % 4294967291) * 7; s0 = (s0 + h % 4503599627370449) % 4503599627370449; s1 = (s1 + (h % 1000003) * ((a + b * 2) % 1000003)) % 4503599627370449; } const k = mi + ":" + p.material; const o = out.get(k) || [0, 0, 0]; out.set(k, [o[0] + I.length / 3, (o[1] + s0) % 4503599627370449, (o[2] + s1) % 4503599627370449]); })); return JSON.stringify([...out].sort());
}
if (process.argv[1]?.endsWith("pack_glb.mjs")) { const a = process.argv.slice(2), check = a[0] === "--check"; if (check) a.shift(); let T0 = 0, T1 = 0;
  for (const f of a) { const b0 = fs.statSync(f).size, g0 = check ? digest(readGlb(f)) : 0, { glb, st } = pack(f), z = zlib.gzipSync(glb, { level: 9, memLevel: 9 }); fs.writeFileSync(f + ".tmp", z); if (check && digest(readGlb(f + ".tmp")) !== g0) { fs.unlinkSync(f + ".tmp"); console.log("다름! 그대로 둬요", f); process.exitCode = 1; continue; } fs.renameSync(f + ".tmp", f); T0 += b0; T1 += z.length; console.log(f.split("/").pop().padEnd(28), `${(b0 / 1e6).toFixed(2)} → ${(z.length / 1e6).toFixed(2)} MB (풀면 ${(glb.length / 1e6).toFixed(2)}) 세모 ${Math.round(st.tri / 1e3)}k 꼭짓점 ${Math.round(st.v0 / 1e3)}k → ${Math.round(st.v1 / 1e3)}k`); }
  console.log(`모두 ${(T0 / 1e6).toFixed(1)} → ${(T1 / 1e6).toFixed(1)} MB`); }
