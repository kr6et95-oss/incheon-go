// (시험 도구) serve.mjs 는 playwright 로 게임을 띄우는 작은 서버예요: launch({ port, w, h }) → { pg, close }. 창이 700 보다 작으면 폰 격자, 크면 PC 격자로 꺼내요(VW·VH)
// 걸어보기 장면의 정적 세모를 모두(걷는 칸 둘레 R m) 꺼내요: node dump_all.mjs scene outdir [R=45]
import {launch} from "./serve.mjs"; import fs from "fs"; const X=await launch({port:Number(process.env.PORT||8760),w:Number(process.env.VW||300),h:Number(process.env.VH||200)}),{pg}=X; pg.setDefaultTimeout(400000); pg.on("pageerror",e=>console.log("PERR",e.message.slice(0,300)));
const [id,out,R=45]=process.argv.slice(2); fs.mkdirSync(out,{recursive:true}); for(const n of ["pos","col","mid"])fs.writeFileSync(`${out}/${id}.${n}`,""); await pg.exposeFunction("__w",(n,b)=>{fs.appendFileSync(`${out}/${id}.${n}`,Buffer.from(b,"base64"))});
await pg.evaluate((id)=>window.dispatchEvent(new CustomEvent("incheon-go:walk",{detail:{id}})),id); await pg.waitForFunction(()=>window.IncheonWalk.debug().world&&document.querySelector("[data-w-loading]")?.hidden,null,{timeout:300000});
await pg.evaluate(()=>{IncheonWalk.debug().renderer.render=()=>{}}); await pg.waitForFunction(()=>IncheonWalk.debug().world.grid.dump().home,null,{timeout:300000,polling:1500}); await pg.waitForTimeout(2500);
const r=await pg.evaluate(async(R)=>{const d=IncheonWalk.debug(),W=d.world,D=W.grid.dump(),N=D.n,Q=8,cw=Math.ceil(D.W*D.cell/Q)+1,ch=Math.ceil(D.H*D.cell/Q)+1,near=new Uint8Array(cw*ch),RC=[],k=Math.ceil(R/Q);
 const b64=(u)=>{let s="";for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
 for(let c=0;c<D.W*D.H;c++)for(let q=0;q<N;q++)if(D.home[c*N+q])RC.push(c%D.W,(c/D.W)|0,D.layers[c*N+q]);
 const on=new Uint8Array(cw*ch);for(let i=0;i<RC.length;i+=3)on[Math.floor(RC[i+1]*D.cell/Q)*cw+Math.floor(RC[i]*D.cell/Q)]=1;
 for(let j=0;j<ch;j++)for(let i=0;i<cw;i++)if(on[j*cw+i])for(let b=-k;b<=k;b++)for(let a=-k;a<=k;a++){const u=i+a,v=j+b;if(u>=0&&v>=0&&u<cw&&v<ch&&a*a+b*b<=k*k)near[v*cw+u]=1}
 const isN=(x,z)=>{const u=Math.floor((x-D.x0)/Q),v=Math.floor((z-D.z0)/Q);return u>=0&&v>=0&&u<cw&&v<ch&&near[v*cw+u]};
 const names=[];let n=0;W.root.updateMatrixWorld(true);const roots=W.root.children.filter(o=>o===W.statics||o.name==="walk-detail");
 let P=[],C=[],M=[];const flush=async(f)=>{if(!f&&P.length<900000)return;await __w("pos",b64(new Uint8Array(new Float32Array(P).buffer)));await __w("col",b64(new Uint8Array(C)));await __w("mid",b64(new Uint8Array(new Uint16Array(M).buffer)));P=[];C=[];M=[]};
 const L=[];for(const q of roots)q.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&!/walk-edges|people|frag/.test(o.name+(o.parent?.name||"")))L.push(o)});
 for(const o of L){const g=o.geometry,p=g.attributes.position,c=g.attributes.color,nn=g.attributes.normal;if(!p)continue;const mt=[].concat(o.material)[0];names.push([(o.name||"")+"/"+(o.parent?.name||"")+"/"+(o.parent?.parent?.name||""),mt?.name||"",mt?.transparent?1:0,mt?.userData?.town?1:0]);const id=names.length-1;const e=o.matrixWorld.elements,ix=g.index?.array,t=ix?ix.length/3:p.count/3,A=p.array,st=p.isInterleavedBufferAttribute?null:p.itemSize;
  const V=(i)=>{const x=p.getX(i),y=p.getY(i),z=p.getZ(i);return[e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]]};
  for(let q=0;q<t;q++){const i=ix?ix[q*3]:q*3,j=ix?ix[q*3+1]:q*3+1,l=ix?ix[q*3+2]:q*3+2;const a=V(i),b=V(j),f=V(l);if(!isN((a[0]+b[0]+f[0])/3,(a[2]+b[2]+f[2])/3)&&!isN(a[0],a[2])&&!isN(b[0],b[2]))continue;P.push(...a,...b,...f);C.push(c?Math.round(c.getX(i)*255):255,c?Math.round(c.getY(i)*255):255,c?Math.round(c.getZ(i)*255):255,c&&c.itemSize>3?Math.round(c.getW(i)*255):255);M.push(id);n++}
  await flush(false)}
 await flush(true);const T=W.data||{};return{n,names,x0:D.x0,z0:D.z0,cell:D.cell,W:D.W,H:D.H,reach:b64(new Uint8Array(new Int16Array(RC).buffer)),frags:W.frags.map(f=>[f.spot||f.id,f.pos.x,f.pos.y,f.pos.z]),spots:W.data.spots||{},start:[d.me.pos.x,d.me.h,d.me.pos.z]}},Number(R));
fs.writeFileSync(`${out}/${id}.json`,JSON.stringify(r)); console.log(id,"세모",r.n,"칸",r.W,r.H,r.cell); await X.close();
