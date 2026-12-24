// 걸어서 갈 수 있는 칸 지도: node homemap.mjs 장소 x0 z0 x1 z1 out.png
import {launch} from "./serve.mjs"; import fs from "fs"; import {execSync} from "child_process";
const [id,x0,z0,x1,z1,out]=process.argv.slice(2),X=await launch({port:+(process.env.PORT||8673),w:300,h:200}),{pg}=X; pg.setDefaultTimeout(300000);
await pg.evaluate((id)=>window.dispatchEvent(new CustomEvent("incheon-go:walk",{detail:{id}})),id); await pg.waitForFunction(()=>window.IncheonWalk.debug().world&&document.querySelector("[data-w-loading]")?.hidden,null,{timeout:300000});
await pg.evaluate(()=>{IncheonWalk.debug().renderer.render=()=>{}}); await pg.waitForFunction(()=>IncheonWalk.debug().world.grid.dump().home,null,{timeout:200000,polling:1500});
const r=await pg.evaluate((b)=>{const G=IncheonWalk.debug().world.grid.dump(),out=[]; const i0=Math.max(0,Math.floor((b[0]-G.x0)/G.cell)),i1=Math.min(G.W-1,Math.floor((b[2]-G.x0)/G.cell)),j0=Math.max(0,Math.floor((b[1]-G.z0)/G.cell)),j1=Math.min(G.H-1,Math.floor((b[3]-G.z0)/G.cell)); let s=""; for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){const o=(j*G.W+i)*G.n;let h=0,any=0;for(let k=0;k<G.n;k++){if(G.layers[o+k]>-30000)any=1;if(G.home[o+k])h=1}s+=h?2:any} return {w:i1-i0+1,h:j1-j0+1,s}},[+x0,+z0,+x1,+z1]);
fs.writeFileSync("/tmp/hm.json",JSON.stringify(r)); execSync(`python3 -c "
import json;from PIL import Image
r=json.load(open('/tmp/hm.json'));C={'0':(20,20,20),'1':(120,120,120),'2':(70,200,90)}
im=Image.new('RGB',(r['w'],r['h']));im.putdata([C[c] for c in r['s']]);k=max(1,1400//max(im.size));im.resize((im.width*k,im.height*k),0).save('${out}')"`); await X.close();
