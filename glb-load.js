// GLB 불러오기: 통째로 gzip 한 파일(tools/pack_glb.mjs)이면 풀어서, 아니면 그대로 GLTFLoader 에 넘겨요.
// 이름과 주소는 그대로예요. 첫 두 글자(1f 8b)를 보고 알아내니, 서버가 스스로 압축해 보내거나 옛 파일이 섞여 있어도 괜찮아요.
import * as THREE from "three";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
export async function inflateIfGz(buf) {
  const h = new Uint8Array(buf, 0, Math.min(2, buf.byteLength)); if (h[0] !== 0x1f || h[1] !== 0x8b) return buf;
  if (typeof DecompressionStream === "function") try { return await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(); } catch { /* 아래 방법으로 */ }
  const { gunzipSync } = await import("https://cdn.jsdelivr.net/npm/fflate@0.8.2/esm/browser.js");   // 옛 사파리(16.3 이전)
  const out = gunzipSync(new Uint8Array(buf)); return out.byteOffset === 0 && out.byteLength === out.buffer.byteLength ? out.buffer : out.slice().buffer;
}
export async function fetchModel(url, opt) {
  const r = await fetch(url, opt); if (!r.ok) throw Object.assign(new Error(`모형을 받지 못했어요 (${r.status})`), { response: r });
  return inflateIfGz(await r.arrayBuffer());
}
// loader.loadAsync 와 똑같이 써요: loadGLB(loader, 주소)
// oneByOne(휴대폰): 받기는 한꺼번에 하되, 풀어서 펼치는 일은 하나씩 해요. 압축을 푼 큰 덩어리 여럿이 한순간에 겹쳐 메모리가 치솟지 않게
export const oneByOne = { on: false }; let line = Promise.resolve();
export async function loadGLB(loader, url) {
  const base = url.slice(0, url.lastIndexOf("/") + 1); if (!oneByOne.on) return loader.parseAsync(await fetchModel(url), base);
  const r = await fetch(url); if (!r.ok) throw Object.assign(new Error(`모형을 받지 못했어요 (${r.status})`), { response: r }); let buf = await r.arrayBuffer();
  const before = line; let done; line = new Promise((q) => (done = q)); await before;
  try { const open = await inflateIfGz(buf); if (open !== buf) scrap(buf); buf = null; const g = loader.parseAsync(open, base); const gltf = await slim(await g); scrap(open); return gltf; } finally { done(); }
}
// 다 쓴 큰 덩어리를 그 자리에서 돌려줘요. 브라우저가 알아서 치우기를 기다리면, 장면을 여는 몇 초 동안 쓰레기가 수백 MB 쌓여 휴대폰이 화면을 꺼 버려요
function scrap(buf) {
  try { if (!buf?.byteLength) return; if (buf.transfer) buf.transfer(0); else { const c = new MessageChannel(); c.port2.close(); c.port1.postMessage(0, [buf]); c.port1.close(); } } catch { /* 못 돌려줘도 나중에 저절로 치워져요 */ }
}

// ── 필요할 때만 푸는 모형 자료(휴대폰) ──────────────────────────────────────
// 건물의 꼭짓점 자료는 그래픽 메모리에 올리고 나면 거의 볼 일이 없는데도, 다 풀린 사본(장면 하나에 100 MB 넘게)을 계속 쥐고 있었어요.
// 이제는 파일에 들어 있던 압축본(3분의 1)만 쥐고 있다가, 누가 읽을 때(올리기·누른 곳 찾기·걸을 곳 지도) 그 조각만 풀고 곧 버려요. 푼 값은 처음과 똑같아요.
const WARM_MAX = 20e6, warm = []; let heat = 0, head = 0, sweep = 0;
// 버릴 때 바로 지우지 않고 조금 뒤에 지워요: 방금 읽은 배열을 손에 쥔 채 다른 조각을 읽는 일(번호표를 들고 자리를 읽기)이 있어서요. rest: 지우기를 기다리는 것
const REST_MAX = 16e6, rest = []; let restN = 0;
function cool(e, now = false) {
  if (!e.on) return; e.on = false; heat -= e.n; const b = e.h._a.buffer; e.h._a = null; e.h._e = null; e.h = null;
  if (now) return scrap(b); rest.push(b); restN += b.byteLength; while (restN > REST_MAX && rest.length > 1) { const q = rest.shift(); restN -= q.byteLength; scrap(q); }
}
function warmUp(h, n) {
  const e = { h, n, on: true }; h._e = e; warm.push(e); heat += n;
  while (heat > WARM_MAX && head < warm.length - 1) cool2(warm[head++]);
  if (head > 512) { warm.splice(0, head); head = 0; }
  if (!sweep) sweep = setTimeout(tidy, 1500);   // 한 일이 끝나면 모두 비워요
}
function tidy() {   // 두 번에 나눠 비워요: 이번에 식힌 것은 다음 차례에 지워요
  sweep = 0; const old = rest.splice(0); restN = 0; while (head < warm.length) cool2(warm[head++]); warm.length = head = 0; for (const b of old) scrap(b); if (rest.length) sweep = setTimeout(tidy, 1500);
}
const cool2 = (e) => { if (e.on) cool(e); };
const load = (h) => { const a = h._src(); h._a = a; warmUp(h, a.byteLength); return a; };
// 값을 고친 자료(펄럭이는 깃발처럼)는 압축본으로 되돌아가면 안 되니, 그때부터는 푼 채로 계속 쥐어요
const letGo = (h) => { const e = h._e; if (!e) return; if (e.on) { e.on = false; heat -= e.n; } e.h = null; h._e = null; };   // 비우는 차례에서만 빼요(지우지 않아요)
const pin = (h) => { if (!h._src) return; const a = h._a || h._src(); letGo(h); h._src = null; h._a = a; };
const leanOf = (Base) => class extends Base {
  get array() { return this._a || (this._src ? load(this) : this._a); }
  set array(v) { letGo(this); this._src = null; this._a = v; }
  set needsUpdate(v) { if (v === true) { pin(this); this.version++; } }
  onUploadCallback() { if (this._src && this._e) cool(this._e, true); }   // 그래픽 메모리에 올렸으니 풀어 둔 것은 바로 지워요
};
const LeanAttribute = leanOf(THREE.BufferAttribute), LeanInterleaved = leanOf(THREE.InterleavedBuffer);
/** 읽을 때마다 src() 로 푸는 꼭짓점·번호 자료 */
export function lazyAttribute(T, itemSize, normalized, count, src) { const h = new LeanAttribute(new T(0), itemSize, normalized); h.count = count; h._a = null; h._src = src; h._n = count * itemSize * T.BYTES_PER_ELEMENT; return h; }
/** 풀지 않고 크기만(바이트) */
export const bytesOf = (h) => h._n ?? h.array?.byteLength ?? 0;
export const isLean = (a) => !!(a?._src || a?.data?._src);
export const leanAudit = { list: null };   // 시험용(tools 밖): 배열을 켜 두면 만든 것을 모아요

// 따로 둔 까닭: 안에서 만들면 풀린 원본을 담은 변수까지 함께 붙잡아요
const unpacker = (bytes, count, stride, mode, filter, T, len) => () => { const out = new Uint8Array(count * stride); MeshoptDecoder.decodeGltfBuffer(out, count, stride, bytes, mode, filter); return new T(out.buffer, 0, len); };
async function slim(gltf) {
  const P = gltf.parser, J = P?.json, body = P?.extensions?.KHR_binary_glTF?.body, X = "EXT_meshopt_compression"; if (!body || !J.accessors) return gltf;
  const uses = new Map(); for (const a of J.accessors) uses.set(a.bufferView, (uses.get(a.bufferView) || 0) + 1);
  const junk = [], made = new Map(), want = new Set(); for (const m of J.meshes || []) for (const p of m.primitives) { if (p.targets) return gltf; for (const i of Object.values(p.attributes)) want.add(i); if (p.indices !== undefined) want.add(p.indices); }
  for (const i of want) {
    const A = J.accessors[i], e = J.bufferViews[A.bufferView]?.extensions?.[X]; if (!e || A.byteOffset || A.sparse || uses.get(A.bufferView) !== 1 || J.buffers[e.buffer].uri) continue;
    const old = await P.getDependency("accessor", i), H = old.isInterleavedBufferAttribute ? old.data : old, T = H.array.constructor, len = H.array.length; if (H.array.byteLength < 2048) continue;
    const src = unpacker(new Uint8Array(body, e.byteOffset || 0, e.byteLength).slice(), e.count, e.byteStride, e.mode, e.filter || "NONE", T, len);
    let neu; if (old.isInterleavedBufferAttribute) { const D = new LeanInterleaved(new T(0), old.data.stride); D.count = old.data.count; D._a = null; D._src = src; D._n = H.array.byteLength; neu = new THREE.InterleavedBufferAttribute(D, old.itemSize, old.offset, old.normalized); leanAudit.list?.push(D); }
    else { neu = lazyAttribute(T, old.itemSize, old.normalized, old.count, src); leanAudit.list?.push(neu); } neu.name = old.name; made.set(old, neu); junk.push(H.array.buffer);
  }
  const seen = new Set(); for (const sc of gltf.scenes) sc.traverse((o) => { const g = o.geometry; if (!g || seen.has(g)) return; seen.add(g); for (const k in g.attributes) { const n = made.get(g.attributes[k]); if (n) g.setAttribute(k, n); } const n = g.index && made.get(g.index); if (n) g.setIndex(n); });
  for (const b of junk) scrap(b); scrap(body); made.clear(); P.cache?.removeAll?.(); if (P.extensions.KHR_binary_glTF) P.extensions.KHR_binary_glTF.body = null;   // 풀린 원본과 파일 덩어리를 놓아줘요
  return gltf;
}
