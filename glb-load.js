// GLB 불러오기: 통째로 gzip 한 파일(tools/pack_glb.mjs)이면 풀어서, 아니면 그대로 GLTFLoader 에 넘겨요.
// 이름과 주소는 그대로예요. 첫 두 글자(1f 8b)를 보고 알아내니, 서버가 스스로 압축해 보내거나 옛 파일이 섞여 있어도 괜찮아요.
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
  try { const raw = buf; buf = null; return await loader.parseAsync(await inflateIfGz(raw), base); } finally { done(); }
}
