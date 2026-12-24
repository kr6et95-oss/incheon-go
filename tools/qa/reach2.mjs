// 갈 수 있는 칸 수 + 조각·자리마다 길이 닿는지(집 칸 셈이 끝난 뒤): node reach2.mjs 장소 …
import { launch } from "./serve.mjs";
for(const id of process.argv.slice(2)){ const X=await launch({port:Number(process.env.PORT||8790),w:300,h:200}),{pg}=X; pg.setDefaultTimeout(300000); const er=[]; pg.on("pageerror",e=>er.push(e.message.slice(0,120)));
 try{ await pg.evaluate((id)=>window.dispatchEvent(new CustomEvent("incheon-go:walk",{detail:{id}})),id); await pg.waitForFunction((id)=>{const d=window.IncheonWalk.debug();return d.world&&d.world.landId===id&&document.querySelector("[data-w-loading]")?.hidden},id,{timeout:240000});
 await pg.evaluate(()=>{IncheonWalk.debug().renderer.render=()=>{}}); await pg.waitForFunction(()=>IncheonWalk.debug().world.grid.dump().home,null,{timeout:240000,polling:1500});
 console.log(id,await pg.evaluate(()=>{const {world,me}=IncheonWalk.debug(),G=world.grid,D=G.dump();let n=0;for(let i=0;i<D.home.length;i++)n+=D.home[i];const bad=[];let ok=0;const all=[...world.frags.map(f=>[f.spot||f.id,f.pos.x,f.pos.z,f.pos.y]),...Object.entries(world.data.spots||{}).map(([k,v])=>["s:"+k,v[0],v[2],v[1]])];
  for(const [nm,x,z,y] of all){const p=G.findPath(me.pos.x,me.pos.z,me.h,x,z,y);const e=p&&p.length?p[p.length-1]:null;const d=e?Math.hypot((e.x??e[0])-x,(e.z??e[1])-z):99;if(d<3.2)ok++;else bad.push(nm+":"+d.toFixed(1))}return `home ${n} ok ${ok}/${all.length} bad ${bad.join(" ")}`}),er.join("|")); }catch(e){console.log(id,"ERR",String(e).slice(0,150))} await X.close(); }
console.log("RDONE");
