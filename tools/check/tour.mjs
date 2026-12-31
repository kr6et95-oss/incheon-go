// node tour.mjs <랜드마크> out.jpg [N=30] [건너뛸 수 OFF=0] : 걷는 자리를 고루 골라 눈높이에서 앞뒤를 찍어요
import { launch, walk } from "./serve.mjs"; import { reachFn } from "../map/reach.mjs"; import fs from "fs"; import { execFileSync } from "child_process";
const [id, out, N_ = 30, OFF = 0] = process.argv.slice(2), N = +N_, X = await launch({ port: +process.env.PORT || 8733, w: 720, h: 440, query: process.env.Q || "sky=clear&day=2026-05-12" }), { pg } = X; pg.setDefaultTimeout(300000);
await pg.waitForFunction(() => window.IncheonWalk && window.incheonGo); await pg.evaluate(() => { window.incheonGo.isLandmarkRestored = () => true; }); await walk(pg, id); await pg.waitForTimeout(1500); await pg.evaluate(() => { const R = IncheonWalk.debug().renderer; window.__r0 = R.render; R.render = () => {}; }); await pg.waitForFunction(() => IncheonWalk.debug().world.grid.dump().home, null, { polling: 1500 }); await pg.evaluate(() => { IncheonWalk.debug().renderer.render = window.__r0; });
await reachFn(pg); const V = await pg.evaluate(async ([N, OFF]) => { const w = IncheonWalk.debug().world, { D, m: RM, y: RY } = await window.__reach(), C = [], at = new Map(); for (let c = 0; c < D.W * D.H; c++) if (RM[c]) { C.push([c % D.W, (c / D.W) | 0, RY[c]]); at.set(c, RY[c]); }
  const ok = (x, z) => at.has(Math.floor(z) * D.W + Math.floor(x)), S = [C[(OFF * 977) % C.length]], best = new Float32Array(C.length).fill(1e9); const L = [];
  while (S.length <= N) { const s = S[S.length - 1]; let m = 0, mi = 0; for (let i = 0; i < C.length; i++) { const d = Math.hypot(C[i][0] - s[0], C[i][1] - s[1]); if (d < best[i]) best[i] = d; if (best[i] > m) { m = best[i]; mi = i; } } S.push(C[mi]); }
  for (const s of S.slice(1)) { let b = [0, 0]; const cx = s[0] + .5, cz = s[1] + .5; const run = (a) => { let r = 0; while (r < 90 / D.cell && ok(cx + Math.cos(a) * r, cz + Math.sin(a) * r)) r++; return r * D.cell; }; for (let k = 0; k < 48; k++) { const a = k * Math.PI / 24, r = run(a); if (r > b[0]) b = [r, a]; }
    const x = D.x0 + cx * D.cell, z = D.z0 + cz * D.cell, y0 = D.layers ? s[2] : 0, y = s[2]; L.push([x, z, y, b[1], b[0], y0]); } console.log("걷는 칸", C.length);
  return L; }, [N, +OFF]);
await pg.evaluate(() => { const d = IncheonWalk.debug(), c = d.camera, o = c.lookAt; c.lookAt = function (...a) { const k = window.__cam; if (!k) return o.apply(c, a); c.position.set(k[0], k[1], k[2]); if (c.fov !== k[6]) { c.fov = k[6]; c.updateProjectionMatrix(); } return o.call(c, d.view.target.clone().set(k[3], k[4], k[5])); }; });
const dir = `/tmp/to${process.pid}`; fs.mkdirSync(dir); let i = 0; const M = [];
for (const [x, z, y, a] of V) for (const s of [0, 1]) { const b = a + s * (Math.PI * .75), dx = Math.cos(b), dz = Math.sin(b);
  await pg.evaluate((k) => { const d = IncheonWalk.debug(), n = d.world.grid.nearest(k[0], k[2], k[1] - 1.7); if (n) { d.me.pos.set(n[0], n[2], n[1]); d.me.h = n[2]; d.me.goal = null; } d.michu.scale.setScalar(.0001); window.__cam = k; const cv = d.renderer.domElement; for (const e of document.querySelectorAll("body *")) if (e !== cv && !e.contains(cv)) e.style.visibility = "hidden"; }, [x - dx * .3, y + 1.75, z - dz * .3, x + dx * 10, y + .9, z + dz * 10, 68]);
  await pg.waitForTimeout(i ? 1000 : 2500); await pg.screenshot({ path: `${dir}/${i}.jpg`, quality: 85, type: "jpeg" }); M.push(`${Math.round(x)},${Math.round(z)},${y.toFixed(1)} ${Math.round(b * 180 / Math.PI) % 360}°`); i++; }
fs.writeFileSync(`${dir}/n.json`, JSON.stringify(M)); await X.close();
execFileSync("python3", ["-c", `
import sys,json; from PIL import Image,ImageDraw,ImageFont
d,out=sys.argv[1:3]; N=json.load(open(d+'/n.json')); F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',17); P=20
for s in range(0,len(N),P):
    B=N[s:s+P]; o=Image.new('RGB',(4*480,293*((len(B)+3)//4)))
    for i,n in enumerate(B): m=Image.open(f'{d}/{s+i}.jpg').resize((480,293),3); ImageDraw.Draw(m).text((5,1),f'{s+i} {n}',font=F,fill='red',stroke_width=2,stroke_fill='white'); o.paste(m,(480*(i%4),293*(i//4)))
    o.save(out.replace('.jpg',f'_{s//P}.jpg'),quality=86)
print('장',len(N))`, dir, out], { stdio: "inherit" }); fs.rmSync(dir, { recursive: true }); process.exit(0);
