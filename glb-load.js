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
export async function loadGLB(loader, url) { const buf = await fetchModel(url); return loader.parseAsync(buf, url.slice(0, url.lastIndexOf("/") + 1)); }
