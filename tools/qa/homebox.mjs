import {launch} from "./serve.mjs"; import fs from "fs";
const [id]=process.argv.slice(2),X=await launch({port:+(process.env.PORT||8673),w:300,h:200}),{pg}=X; pg.setDefaultTimeout(300000);
await pg.evaluate((id)=>window.dispatchEvent(new CustomEvent("incheon-go:walk",{detail:{id}})),id); await pg.waitForFunction(()=>window.IncheonWalk.debug().world&&document.querySelector("[data-w-loading]")?.hidden,null,{timeout:300000});
await pg.evaluate(()=>{IncheonWalk.debug().renderer.render=()=>{}}); await pg.waitForFunction(()=>IncheonWalk.debug().world.grid.dump().home,null,{timeout:200000,polling:1500});
console.log(await pg.evaluate(()=>{const d=IncheonWalk.debug(),W=d.world,G=W.grid.dump();let n=0,b=[1e9,1e9,-1e9,-1e9];for(let q=0;q<G.W*G.H;q++)for(let k=0;k<G.n;k++)if(G.home[q*G.n+k]){n++;const x=G.x0+(q%G.W)*G.cell,z=G.z0+Math.floor(q/G.W)*G.cell;b=[Math.min(b[0],x),Math.min(b[1],z),Math.max(b[2],x),Math.max(b[3],z)]}
 return JSON.stringify({n,b,me:d.me.pos.toArray().map(v=>+v.toFixed(1)),h:d.me.h,G:[G.x0,G.z0,G.W,G.H,G.cell]})})); await X.close();
