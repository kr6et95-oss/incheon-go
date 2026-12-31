// 길지도 그림 찍기: 걸어 보기 장면을 바로 위에서 내려다본 그림을 조각조각 찍어 한 장으로 붙여요. 게임 화면을 그대로 쓰니 실제 장면과 늘 같아요.
// (serve.mjs 는 시험용 작은 서버: launch({ port, w, h, query }) → { pg, close })
// node topmap.mjs <랜드마크 id> x0,z0,x1,z1 <너비 px> 나갈.png [칸 m=140]   (자리에 auto:여백 을 쓰면 걸어 닿는 곳을 다 담는 네모로, 너비에 2.2x 처럼 쓰면 1 m 에 2.2 점(가장 넓어도 2400))
import fs from "fs"; const { launch, walk } = await import(process.env.SERVE || "/home/claude/lm/serve.mjs"); import { execFileSync } from "child_process"; import { reachFn } from "./reach.mjs";
const [id, bx, W_, out, T_ = 140] = process.argv.slice(2), SS = 2, T = +T_, dir = `/tmp/tm${process.pid}`; let x0, z0, x1, z1, W, k, H, px; fs.mkdirSync(dir);
const X = await launch({ port: +process.env.PORT || 8790, w: 900, h: 600, query: "sky=clear&day=2026-05-12" }), { pg } = X; pg.setDefaultTimeout(300000);
await pg.waitForFunction(() => window.IncheonWalk && window.incheonGo); await pg.evaluate(() => { window.incheonGo.isLandmarkRestored = () => true; }); await walk(pg, id); await pg.waitForTimeout(3000);
await pg.evaluate(() => { const R = IncheonWalk.debug().renderer; window.__r0 = R.render; R.render = () => {}; }); await pg.waitForFunction(() => IncheonWalk.debug().world.grid.dump().home, null, { polling: 1500 }); await pg.evaluate(() => { IncheonWalk.debug().renderer.render = window.__r0; });
await reachFn(pg); const D = await pg.evaluate(async () => { const { D, m } = await window.__reach(); let s = ""; for (let i = 0; i < m.length; i += 32768) s += String.fromCharCode.apply(null, m.subarray(i, i + 32768)); return { x0: D.x0, z0: D.z0, cell: D.cell, W: D.W, H: D.H, b: btoa(s) }; });
fs.writeFileSync(`${dir}/reach.json`, JSON.stringify(D));
if (bx.startsWith("auto")) { const b = Buffer.from(D.b, "base64"), g = +(bx.split(":")[1] || 45); x0 = z0 = 1e9; x1 = z1 = -1e9; for (let i = 0; i < b.length; i++) if (b[i]) { const x = D.x0 + (i % D.W) * D.cell, z = D.z0 + Math.floor(i / D.W) * D.cell; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } [x0, z0, x1, z1] = [Math.floor(x0 - g), Math.floor(z0 - g), Math.ceil(x1 + g), Math.ceil(z1 + g)]; } else [x0, z0, x1, z1] = bx.split(",").map(Number);
W = W_.endsWith("x") ? Math.min(2400, Math.round((x1 - x0) * parseFloat(W_)), Math.round(2400 * (x1 - x0) / (z1 - z0))) : +W_; k = W / (x1 - x0); H = Math.round((z1 - z0) * k); px = Math.round(T * k * SS); k = px / T / SS; W = Math.round((x1 - x0) * k); H = Math.round((z1 - z0) * k); console.log("네모", [x0, z0, x1, z1].join(), W, H);
await pg.evaluate(async () => { const d = IncheonWalk.debug(), c = d.camera, o = c.lookAt, R = d.renderer; window.__render = R.render.bind(R); R.render = () => {}; c.lookAt = function (...a) { const k = window.__cam; if (!k) return o.apply(c, a); c.position.set(k[0], k[1], k[2] + .01); return o.call(c, d.view.target.clone().set(k[0], 0, k[2])); };
  const three = await import("three").catch(() => null); window.__three = three; d.world.showAll = true; R.setPixelRatio(1); });
const nx = Math.ceil((x1 - x0) / T), nz = Math.ceil((z1 - z0) / T);
for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
  const cx = x0 + (i + .5) * T, cz = z0 + (j + .5) * T;
  await pg.evaluate(([x, z]) => { const d = IncheonWalk.debug(), n = d.world.grid.nearest(x, z, 0); if (n) { d.me.pos.set(n[0], 0, n[1]); d.me.h = n[2]; d.me.goal = null; } window.__cam = [x, 170, z]; }, [cx, cz]); await pg.waitForTimeout(+process.env.WAIT || 1500);
  const b = await pg.evaluate(([x, z, T, px]) => { const d = IncheonWalk.debug(), w = d.world, R = d.renderer, S = d.scene, hid = [], hide = (o) => { if (o && o.visible) { o.visible = false; hid.push(o); } };
    if (!window.__or) { let C = null; const P = Object.getPrototypeOf(Object.getPrototypeOf(d.camera)); window.__or = d.camera.clone(); const q = window.__or; q.isPerspectiveCamera = false; q.isOrthographicCamera = true; q.type = "OrthographicCamera"; q.updateProjectionMatrix = function () { }; }
    const q = window.__or; q.position.set(x, 260, z); q.up.set(0, 0, -1); q.quaternion.setFromAxisAngle(d.view.target.clone().set(1, 0, 0), -Math.PI / 2); q.near = 1; q.far = 420; q.projectionMatrix.makeOrthographic(-T / 2, T / 2, T / 2, -T / 2, 1, 420, R.coordinateSystem); q.projectionMatrixInverse.copy(q.projectionMatrix).invert(); q.updateMatrixWorld(true);
    for (const o of S.children) if (o.isGroup || o.isMesh || o.isPoints || o.isLineSegments) { if (o !== w.root) hide(o); }
    const W = w.root; W.traverse((o) => { if (/people|crowd|frag|cloud|person|npc|petals|butterfl|steam/i.test(o.name || "")) hide(o); }); for (const it of w.movers || []) if (/drive|walk|fly|bird/.test(it.kind || "")) hide(it.obj || it);
    const fog = [S.fog?.near, S.fog?.far]; if (S.fog) { S.fog.near = 1e6; S.fog.far = 2e6; } for (const tl of w.tiles || []) if (!tl.o.visible && Math.hypot(tl.c.x - x, tl.c.z - z) < tl.r + T) tl.o.visible = true; for (const p of w.packs || []) if (p.one) p.one.visible = false;
    const sz = R.getSize(d.view.target.clone()); R.setSize(px, px, false); const suns = S.children.filter((o) => o.isDirectionalLight && o.castShadow), was = suns.map((o) => o.shadow.intensity); suns.forEach((o) => { o.shadow.intensity = 0; });   // 미추 둘레만 드리우는 그림자가 얼룩으로 찍히지 않게
    R.setClearColor(0xc6c2b4, 1); window.__render(S, q); suns.forEach((o, i) => { o.shadow.intensity = was[i]; }); const u = R.domElement.toDataURL("image/png"); R.setSize(sz.x, sz.y, false); if (S.fog) [S.fog.near, S.fog.far] = fog; for (const o of hid) o.visible = true; return u.slice(22); }, [cx, cz, T, px]);
  fs.writeFileSync(`${dir}/${j}_${i}.png`, Buffer.from(b, "base64"));
}
X.errs.filter((e) => /PERR|THREE|GL/.test(e)).slice(0, 5).forEach((e) => console.log(e)); await X.close();
execFileSync("python3", ["-c", `
import sys,json,base64,numpy as np; from PIL import Image,ImageFilter
d,out,nx,nz,px,W,H=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); x0,z0,x1,z1=map(float,sys.argv[8:12]); I=Image.new('RGB',(nx*px,nz*px))
for j in range(nz):
    for i in range(nx): I.paste(Image.open(f'{d}/{j}_{i}.png').convert('RGB'),(i*px,j*px))
I=I.crop((0,0,W*2,H*2)).resize((W,H),Image.LANCZOS); I.save(out); D=json.load(open(d+'/reach.json')); b=np.frombuffer(base64.b64decode(D['b']),np.uint8).reshape(D['H'],D['W'])
X=((np.arange(W)+.5)/W*(x1-x0)+x0-D['x0'])/D['cell']; Z=((np.arange(H)+.5)/H*(z1-z0)+z0-D['z0'])/D['cell']; ok=(X>=0)&(X<D['W']); oz=(Z>=0)&(Z<D['H']); m=np.zeros((H,W),np.uint8); m[np.ix_(oz,ok)]=b[np.ix_(Z[oz].astype(int),X[ok].astype(int))]*255; Image.fromarray(m).save(out.replace('.png','.reach.png')); print(out,I.size,f'{x0},{z0},{x1},{z1}',round((m>0).mean(),3))`, dir, out, nx, nz, px, W, H, x0, z0, x1, z1].map(String), { stdio: "inherit" }); fs.rmSync(dir, { recursive: true }); process.exit(0);
