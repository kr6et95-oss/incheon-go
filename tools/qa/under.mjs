// 땅 밑으로 걷는 자리 찾기: node under.mjs 장소 → /home/claude/qa/<장소>.under.json (갈 수 있는 칸 가운데 바로 위에 다른 층이 있는 칸)
import {launch} from "./serve.mjs"; import fs from "fs";
for(const id of process.argv.slice(2)){ const X=await launch({port:+(process.env.PORT||8673),w:300,h:200}),{pg}=X; pg.setDefaultTimeout(300000); try{
await pg.evaluate((id)=>window.dispatchEvent(new CustomEvent("incheon-go:walk",{detail:{id}})),id); await pg.waitForFunction(()=>window.IncheonWalk.debug().world&&document.querySelector("[data-w-loading]")?.hidden,null,{timeout:300000});
await pg.evaluate(()=>{IncheonWalk.debug().renderer.render=()=>{}}); await pg.waitForFunction(()=>IncheonWalk.debug().world.grid.dump().home,null,{timeout:200000,polling:1500});
const r=await pg.evaluate(()=>{const W=IncheonWalk.debug().world,G=W.grid.dump(),P=[]; let n=0; for(let q=0;q<G.W*G.H;q++){for(let k=0;k<G.n;k++){const o=q*G.n+k;if(!G.home[o])continue;n++;const y=G.layers[o];let up=0;for(let e=0;e<G.n;e++)if(G.layers[q*G.n+e]>y+60)up=1;if(up)P.push([+(G.x0+(q%G.W+.5)*G.cell).toFixed(2),+(G.z0+(Math.floor(q/G.W)+.5)*G.cell).toFixed(2),y/100])}}
 return {home:n,cell:G.cell,P,urls:performance.getEntriesByType("resource").map(e=>e.name).filter(u=>/walk\/.*\.glb/.test(u)).map(u=>u.split("/walk/")[1].split("?")[0])}});
fs.writeFileSync(`/home/claude/qa/${id}.under.json`,JSON.stringify(r)); console.log(id,"home",r.home,"under",r.P.length,r.urls.join(" ")); }catch(e){console.log(id,"ERR",String(e).slice(0,120))} await X.close(); }
