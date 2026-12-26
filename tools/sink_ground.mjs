// 새 동네 바닥 밑에 거의 같은 높이로 겹쳐 있던 옛 장면 바닥을 살짝 내려앉혀요(2026-12-26): node tools/sink_ground.mjs 장면.glb 자리.json
// 두 바닥의 높이가 1 cm 안으로 비슷하면 그림이 얼룩덜룩 섞이거나(아스팔트 사이로 옛 길이 비침) 깜박여요. 자리.json 은 tools/make_edges.py 가 재서 적은 [x, y, z, 새 y] 목록이에요.
// 뒤에 [옛 r, g, b, 새 r, g, b, 재질 번호]가 더 붙어 있으면 그 색의 꼭짓점만 새 색으로 칠해요(옛 장면의 푸른 표시색 아스팔트를 둘레 동네와 같은 아스팔트로).
import fs from "fs"; import zlib from "zlib"; import { pack } from "./pack_glb.mjs";
const [file, list] = process.argv.slice(2), H = new Map(), key = (x, y, z) => x + "," + y + "," + z; let hit = 0; const used = new Set();
JSON.parse(fs.readFileSync(list)).forEach((q, i) => { const k = key(Math.round(q[0] * 50), Math.round(q[1] * 50), Math.round(q[2] * 50)); (H.get(k) || H.set(k, []).get(k)).push([...q, i]); });
const { glb } = pack(file, (names, A, node) => {
  const r = A[names.indexOf("POSITION")], c_ = A[names.indexOf("COLOR_0")], P = new Int16Array(r.d.buffer, r.d.byteOffset, r.d.byteLength >> 1), w = r.st >> 1, s = node.scale || [1, 1, 1], t = node.translation || [0, 0, 0]; if (node.rotation || node.matrix) return;
  for (let i = 0; i < r.n; i++) { const x = P[i * w] * s[0] + t[0], y = P[i * w + 1] * s[1] + t[1], z = P[i * w + 2] * s[2] + t[2], a = Math.round(x * 50), b = Math.round(y * 50), c = Math.round(z * 50); let best = null, bd = .02;
    for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) for (let e = -1; e <= 1; e++) for (const q of H.get(key(a + u, b + v, c + e)) || []) { const d = Math.max(Math.abs(q[0] - x), Math.abs(q[1] - y), Math.abs(q[2] - z)); if (d < bd && (q.length < 6 || (Math.abs(c_.d[i * c_.st] - q[4]) < 4 && Math.abs(c_.d[i * c_.st + 1] - q[5]) < 4 && Math.abs(c_.d[i * c_.st + 2] - q[6]) < 4))) { bd = d; best = q; } }
    if (best && best.length > 6) { for (let k = 0; k < 4; k++) c_.d[i * c_.st + k] = best[7 + k]; hit++; used.add(best[11]); }
    else if (best) { P[i * w + 1] = Math.max(-32767, Math.min(32767, Math.round((best[3] - t[1]) / s[1]))); hit++; used.add(best[4]); } }
});
fs.writeFileSync(file, zlib.gzipSync(glb, { level: 9, memLevel: 9 })); console.log(file, "내린 꼭짓점", hit, "찾은 자리", used.size, "/", JSON.parse(fs.readFileSync(list)).length);
