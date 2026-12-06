// AI(Tripo) 모델처럼 meshopt 로 압축된 GLB 를 압축 없는 JSON + BIN 으로 풉니다. (tools/clean_tripo.py 가 씁니다)
// 게임과 같은 three.js MeshoptDecoder 를 헤드리스 Chrome(임시 프로필)에서 돌려요. 로컬 서버(http://localhost:4173)가 켜져 있어야 해요.
// node tools/glb_decode.mjs <outdir> <http://localhost:4173/assets/id/id.glb> [...]   → <outdir>/<id>.glb.json, <id>.glb.bin
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path";
const out = process.argv[2]; const urls = process.argv.slice(3);
fs.mkdirSync(out, { recursive: true });
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--remote-debugging-port=9425", `--user-data-dir=${path.join(out, "_prof")}`,
  "--no-first-run", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); let ver;
for (let i = 0; i < 80; i++) { try { ver = await (await fetch("http://127.0.0.1:9420/json/list")).json(); if (ver.length) break; } catch {} await sleep(250); }
const ws = new WebSocket(ver.find((t) => t.type === "page").webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener("open", r));
let id = 0; const pend = new Map(); ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expr) => { const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) console.log("ERR", JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value; };
await send("Page.navigate", { url: "http://localhost:4173/tools/model-view.html?m=__none" }); await sleep(2500);
await ev(`(async()=>{ window.MD = (await import('three/addons/libs/meshopt_decoder.module.js')).MeshoptDecoder; await MD.ready; return 1 })()`);
for (const u of urls) {
  const res = await ev(`(async()=>{
    const b = new Uint8Array(await (await fetch(${JSON.stringify(u)} + '?t=' + Date.now())).arrayBuffer());
    const dv = new DataView(b.buffer); const jl = dv.getUint32(12, true); const js = JSON.parse(new TextDecoder().decode(b.subarray(20, 20 + jl)));
    const bl = dv.getUint32(20 + jl, true); const bin = b.subarray(28 + jl, 28 + jl + bl);
    const parts = []; let off = 0; const views = [];
    for (const v of js.bufferViews) {
      let data;
      const ex = v.extensions && v.extensions.EXT_meshopt_compression;
      if (ex) { const src = bin.subarray(ex.byteOffset || 0, (ex.byteOffset || 0) + ex.byteLength); data = new Uint8Array(ex.count * ex.byteStride);
        MD.decodeGltfBuffer(data, ex.count, ex.byteStride, src, ex.mode, ex.filter || 'NONE'); }
      else data = bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
      const nv = { buffer: 0, byteOffset: off, byteLength: data.length }; if (v.byteStride) nv.byteStride = v.byteStride; if (v.target) nv.target = v.target;
      views.push(nv); parts.push(data); off += data.length; const pad = (4 - off % 4) % 4; if (pad) { parts.push(new Uint8Array(pad)); off += pad; }
    }
    js.bufferViews = views; js.buffers = [{ byteLength: off }];
    for (const k of ['extensionsUsed', 'extensionsRequired']) if (js[k]) { js[k] = js[k].filter((e) => e !== 'EXT_meshopt_compression'); if (!js[k].length) delete js[k]; }
    const all = new Uint8Array(off); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
    let s = ''; for (let i = 0; i < all.length; i += 0x8000) s += String.fromCharCode.apply(null, all.subarray(i, i + 0x8000));
    return { json: JSON.stringify(js), bin: btoa(s) };
  })()`);
  if (!res) { console.log("fail", u); continue; }
  const name = path.basename(u).replace(/\?.*$/, "");
  fs.writeFileSync(path.join(out, name + ".json"), res.json); fs.writeFileSync(path.join(out, name + ".bin"), Buffer.from(res.bin, "base64"));
  console.log("ok", name, Buffer.from(res.bin, "base64").length);
}
ws.close(); chrome.kill();
