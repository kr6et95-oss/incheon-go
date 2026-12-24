// EVAL 을 집 칸 셈이 끝난 뒤에: node evh.mjs 장소 식파일
import { launch } from "/home/claude/lm/serve.mjs"; import fs from "fs"; const [id,f]=process.argv.slice(2);
const X=await launch({port:Number(process.env.PORT||8792),w:300,h:200}),{pg}=X; pg.setDefaultTimeout(300000);
await pg.evaluate((id)=>window.dispatchEvent(new CustomEvent("incheon-go:walk",{detail:{id}})),id); await pg.waitForFunction((id)=>{const d=window.IncheonWalk.debug();return d.world&&d.world.landId===id&&document.querySelector("[data-w-loading]")?.hidden},id,{timeout:240000});
await pg.evaluate(()=>{IncheonWalk.debug().renderer.render=()=>{}}); await pg.waitForFunction(()=>IncheonWalk.debug().world.grid.dump().home,null,{timeout:240000,polling:1500});
const r=await pg.evaluate((s)=>{const d=IncheonWalk.debug(),W=d.world;return eval(s)},fs.readFileSync(f,"utf8")); console.log(Array.isArray(r)?r.map(v=>typeof v==="string"?v:JSON.stringify(v)).join("\n"):JSON.stringify(r)); console.log("EVHDONE"); await X.close();
