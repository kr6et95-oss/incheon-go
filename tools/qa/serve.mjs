import { chromium } from "/home/claude/tr3/node_modules/playwright/index.mjs"; import http from "http"; import fs from "fs"; import path from "path"; import { createRequire } from "module";
const rq=createRequire("/tmp/npmt/"),gv=rq("geojson-vt"),geojsonvt=gv.default||gv,vtpbf=rq("vt-pbf");
const R=process.env.ROOT||"/home/claude/incheon-go";
export const ll=(x,z)=>[126.618+x/88330,37.4755-z/110980];
let IDX=null; function index(){ if(IDX)return IDX; const D=JSON.parse(fs.readFileSync(R+"/tools/data/harbor_osm.json"));const F=(t,c,p)=>({type:"Feature",properties:p,geometry:{type:t,coordinates:c}}),P=(a)=>a.map(([x,z])=>ll(x,z));
 const L={};let s=7,nid=1;const rnd=()=>((s=s*16807%2147483647)/2147483647);
 const rect=(a,b,c,d)=>[[a,b],[c,b],[c,d],[a,d],[a,b]].map(([x,z])=>ll(x,z));
 L.water=JSON.parse(fs.readFileSync("/home/claude/tr4/sea.json")).map(g=>F("Polygon",g.coordinates.map(P),{class:"ocean"}));
 const land=D.coast.filter(c=>c.length>3);
 L.landcover=[...D.areas.filter(a=>/wood|forest|park|grass/.test(a[0])&&a[1].length>3).map(a=>F("Polygon",[P(a[1])],{class:/wood|forest/.test(a[0])?"wood":"grass"}))];
 L.building=D.buildings.filter(b=>b[4].length>3).map(b=>{const h=Number(b[1])||(Number(b[2])||0)*3.2||5;return Object.assign(F("Polygon",[P(b[4])],{render_height:h,render_min_height:0}),{id:nid++})});
 L.transportation=[...D.roads.map(r=>F("LineString",P(r[1]),{class:/^(motorway|trunk|primary|secondary|tertiary)/.test(r[0])?r[0].replace("_link",""):/residential|unclassified|living/.test(r[0])?"minor":/service/.test(r[0])?"service":"path"})),...D.rail.map(r=>F("LineString",P(r),{class:"rail"}))];
 0&&L.water.push(...D.water.filter(w=>w.length>3).map(w=>F("Polygon",[P(w)],{class:"dock"})));
 IDX=Object.fromEntries(Object.entries(L).map(([k,f])=>[k,new geojsonvt({type:"FeatureCollection",features:f},{maxZoom:14,indexMaxZoom:10,tolerance:2,buffer:64})])); return IDX;}
export async function launch({port=8500,w=1280,h=720,mobile=false,touch=false}={}){
 const srv=http.createServer((q,r)=>{let p=path.join(R,decodeURIComponent(q.url.split("?")[0]));if(p.endsWith("/"))p+="index.html";fs.readFile(p,(e,d)=>{if(e){r.writeHead(404);return r.end()}if(process.env.ALL&&/\/app\.js$/.test(p))d=Buffer.from(d.toString().replace("function isLandmarkRestored(landmarkId) {","function isLandmarkRestored(landmarkId) { return true;"));r.writeHead(200,{"content-type":p.endsWith(".html")?"text/html":/\.m?js$/.test(p)?"text/javascript":p.endsWith(".css")?"text/css":p.endsWith(".json")?"application/json":p.endsWith(".webp")?"image/webp":p.endsWith(".png")?"image/png":p.endsWith(".svg")?"image/svg+xml":"application/octet-stream"});r.end(d)})}).listen(port);
 const b=await chromium.launch({executablePath:"/usr/bin/google-chrome",args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]});const cx=await b.newContext({viewport:{width:w,height:h},hasTouch:touch,isMobile:mobile,deviceScaleFactor:Number(process.env.DPR||1)}),pg=await cx.newPage();
 pg.on("console",m=>process.env.VERB&&console.log("V",m.text().slice(0,1500))||/error|warn/i.test(m.type())&&!/GL Driver|TUNNEL|AJAX|GPU stall|INVALID_OPERATION|404|KHR_parallel|ERR_FAILED|status of/.test(m.text())&&console.log("C",m.text().slice(0,260)));pg.on("pageerror",e=>!/AJAX/.test(e.message)&&console.log("E",e.message.slice(0,300),(e.stack||"").split("\n").slice(1,3).join("|").slice(0,300)));
 await pg.route(/cdn\.jsdelivr\.net\/npm\/three@0\.169\.0\//,r=>{const p="/home/claude/tr3/node_modules/three/"+r.request().url().split("three@0.169.0/")[1].split("?")[0];fs.readFile(p,(e,d)=>e?r.abort():r.fulfill({body:d,contentType:p.endsWith(".wasm")?"application/wasm":"text/javascript",headers:{"access-control-allow-origin":"*"}}))});
 await pg.route(/unpkg\.com\/maplibre-gl@/,r=>{const u=r.request().url().split("maplibre-gl@5.24.0/")[1].split("?")[0],p="/tmp/npmt/node_modules/maplibre-gl/"+u;r.fulfill({body:fs.readFileSync(p),contentType:p.endsWith(".css")?"text/css":"text/javascript"})});
 await pg.route(/tiles\.openfreemap\.org/,r=>{const u=r.request().url(),H={"access-control-allow-origin":"*"};
  if(/styles\/bright/.test(u)){let t=fs.readFileSync("/home/claude/ofm/openfreemap-styles/styles/bright/style.json","utf8").replaceAll("__TILEJSON_DOMAIN__","tiles.openfreemap.org");const S=JSON.parse(t);delete S.sprite;S.layers=S.layers.filter(l=>l.type!=="symbol"||/label|name/.test(l.id));return r.fulfill({json:S,headers:H})}
  if(/\/planet$/.test(u))return r.fulfill({json:{tilejson:"3.0.0",tiles:["https://tiles.openfreemap.org/planet/x/{z}/{x}/{y}.pbf"],minzoom:0,maxzoom:14,bounds:[-180,-85,180,85],vector_layers:["water","waterway","landcover","landuse","park","building","transportation","transportation_name","place","poi","boundary","water_name","aeroway","housenumber","mountain_peak","aerodrome_label"].map(id=>({id,fields:{}}))},headers:H});
  const m=u.match(/\/(\d+)\/(\d+)\/(\d+)\.pbf/);if(m){const I=index(),o={};for(const k in I){const t=I[k].getTile(+m[1],+m[2],+m[3]);if(t)o[k]=t}return Object.keys(o).length?r.fulfill({body:Buffer.from(vtpbf.fromGeojsonVt(o,{version:2})),contentType:"application/x-protobuf",headers:H}):r.fulfill({status:204,headers:H})}
  return r.abort()});
 await pg.goto(`http://127.0.0.1:${port}/index.html${process.env.Q||""}`,{waitUntil:"domcontentloaded"});await pg.waitForFunction("window.incheonGo&&window.IncheonWalk",null,{timeout:60000});
 return {pg,b,srv,close:async()=>{await b.close();srv.close()}};
}
