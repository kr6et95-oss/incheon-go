// 인천항 미니어처. +X가 선수이고 수면은 y=0. 한 배의 갑판 설비까지 한 메시로 묶어요.
import * as THREE from "three";

function model() {
  const vertices = [], colors = [], color = new THREE.Color();
  function tri(a, b, c, paint) {
    vertices.push(...a, ...b, ...c);
    color.setHex(paint);
    for (let i = 0; i < 3; i++) colors.push(color.r, color.g, color.b);
  }
  function quad(a, b, c, d, paint) {
    tri(a, b, c, paint); tri(a, c, d, paint);
  }
  function loft(low, high, paint, cap) {
    for (let i = 0; i < low.length; i++) {
      const j = (i + 1) % low.length;
      quad(low[i], high[i], high[j], low[j], paint);
      if (cap && i > 0 && j !== 0) tri(high[0], high[i], high[j], cap);
    }
  }
  function box(x, y, z, l, h, w, paint, roof = paint, inset = 0) {
    const ring = (height, d) => [[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b]) => [x+a*(l/2-d), height, z+b*(w/2-d)]);
    loft(ring(y, 0), ring(y+h, inset), paint, roof);
  }
  function post(x, y, z, radius, height, paint, top = radius) {
    const ring = (h,r) => Array.from({length:12}, (_,i) => [x+r*Math.cos(i*Math.PI/6),h,z+r*Math.sin(i*Math.PI/6)]);
    loft(ring(y,radius), ring(y+height,top), paint, paint);
  }
  function finish() {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.Float32BufferAttribute(vertices, 3));
    geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
    geometry.computeVertexNormals();
    return new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({vertexColors:true, side:THREE.DoubleSide, roughness:0.75}));
  }
  return {box,post,loft,quad,finish};
}

export function makeVessel(kind) {
  const {box,post,loft,quad,finish} = model();
  const navy = 0x123253, glass = 0x10354a, white = 0xfff8df, orange = 0xed5428, gold = 0xffb135;
  const ferry = kind === "ferry", tug = kind === "tug";
  const deck = tug ? 0.128 : 0.108;
  const stations = [[-.5,.065],[-.48,.096],[-.41,.112],[.22,.112],[.314,.101],[.39,.079],[.46,.04],[.515,0]];
  function ring(y, scale, width) {
    const side = stations.map(([x,z]) => [x*scale, y+Math.max(x-.28,0)*.098, z*width]);
    return [...side,...side.slice(0,-1).reverse().map(([x,h,z])=>[x,h,-z])];
  }
  const hull = [ring(0,.93,.73),ring(.021,.96,.83),ring(.047,.98,.93),ring(deck-.013,1,1),ring(deck,1,1)];
  loft(hull[0],hull[1],0xb53221);
  loft(hull[1],hull[2],navy);
  loft(hull[2],hull[3],ferry ? 0x08729b : tug ? 0x17625f : navy);
  loft(hull[3],hull[4],tug ? gold : white, ferry ? 0xcc9c66 : 0x475963);
  // 선체 곡선을 따라 난간과 창을 배치해요.
  for (const side of [-1,1]) {
    const rim = hull[4].slice(0,8).map(([x,y,z])=>[x,y,z*side]);
    for (let i=0;i<rim.length-1;i++) {
      const [x,y,z] = rim[i], [u,v,w] = rim[i+1];
      const h = ferry ? .029 : .017;
      quad([x,y+h,z],[u,v+h,w],[u,v+h+.005,w],[x,y+h+.005,z],white);
      const count = Math.ceil((u-x)/.07);
      for (let j=0;j<count;j++) {
        const k=j/count;
        box(x+(u-x)*k,y+(v-y)*k,z+(w-z)*k,.004,h,.004,white);
      }
    }
    for(let i=0;i<9;i++) box(-.34+i*.069,deck-.044,side*.111,.025,.014,.006,glass);
  }
  function wheelhouse(x,y,l,w) {
    box(x,y,0,l,.045,w,white);
    box(x,y+.045,0,l,.041,w,glass,glass,-.006);
    box(x,y+.086,0,l+.033,.012,w+.026,white);
    for(const side of [-1,1]) {
      for(let i=-2;i<=2;i++) box(x+i*l*.205,y+.044,side*(w/2+.005),.007,.044,.008,white);
      box(x+l/2+.005,y+.044,side*w*.205,.009,.044,.006,white);
    }
    post(x-.035,y+.098,0,.006,.1,white,.003);
    box(x-.035,y+.15,0,.009,.007,.098,white);
    box(x-.035,y+.185,0,.036,.008,.012,orange);
  }
  if (ferry) {
    for(let level=0;level<2;level++){
      const y=deck+level*.082, l=.73-level*.095;
      box(-.055,y,0,l,.075,.178,white,white,.006);
      box(-.055,y+.073,0,l+.038,.009,.204,white,0xd7e6dc);
      for(const side of [-1,1]) {
        for(let i=0;i<14-level*2;i++) box(-.055-l/2+.039+i*.05,y+.022,side*.087,.04,.033,.008,glass);
        box(-.055,y+.004,side*.09,l-.02,.009,.004,level?orange:navy);
        for(let i=0;i<2;i++) box(-.29+i*.14,y+.061,side*.099,.115,.025,.032,orange,gold,.007);
      }
    }
    wheelhouse(.116,deck+.164,.218,.155);
    for (const side of [-1,1]) {
      post(-.204,.271,side*.045,.038,.063,orange,.033);
      post(-.204,.334,side*.045,.033,.015,navy);
    }
    post(-.055,.27,0,.022,.043,white);
    post(.398,.124,0,.003,.072,white);
    quad([.397,.194,0],[.342,.185,.01],[.342,.155,.01],[.397,.163,0],orange);
  } else if (tug) {
    wheelhouse(.08,deck,.31,.183);
    box(-.16,deck,0,.12,.11,.12,orange,navy,.018);
    post(-.16,deck+.11,0,.039,.075,navy);
    for(const side of [-1,1]) for(let i=0;i<6;i++) post(-.39+i*.13,.063,side*.11,.032,.064,0x182534);
  } else {
    box(-.348,deck,0,.155,.09,.165,white);
    wheelhouse(-.348,deck+.09,.16,.156);
    post(-.449,deck,0,.027,.161,orange);
    const cargo=[0xc04426,0x139298,0xeea33a,0x42608c,0xe4ddd2,0xad3225];
    for(let i=0;i<5;i++) for(let j=0;j<3;j++) for(let k=0;k<2+(i+j)%2;k++){
      box(-.183+i*.118,deck+k*.043,(j-1)*.059,.113,.041,.054,cargo[(i*5+j+k*2)%6]);
    }
  }
  const mesh = finish();
  mesh.name = "harbor-"+kind;
  return mesh;
}

export function addWake(ship, tide, strength) {
  const material = new THREE.ShaderMaterial({
    uniforms: { tide, strength }, transparent:true, depthWrite:false,
    vertexShader:`
      varying vec2 sea;
      void main(){
        sea = position.xy;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec2 sea;
      uniform float tide, strength;
      void main(){
        float d = 1. - sea.x, z = abs(sea.y);
        float grain = sin(64.*d-10.*tide+sin(87.*sea.y))+sin(122.*sea.y+21.*d+4.*tide);
        float edge = .085*(1.-exp(-7.*d))+.155*d+.009*grain;
        float crest = 1.-smoothstep(.004,.033,abs(z-edge));
        float foam = crest*(.72+.13*grain)+.3*(1.-smoothstep(.002,.02,abs(z-edge*.78)));
        foam += smoothstep(.84,1.05,d)*(1.-smoothstep(.01,.14+.035*d,z))*(.49+.2*grain);
        foam *= smoothstep(.01,.09,d)*(1.-smoothstep(.36,1.98,d));
        float shadow = .56*(1.-smoothstep(.58,1.16,length(vec2((d-.53)*1.9,(sea.y+.038)*5.3))));
        gl_FragColor = vec4(mix(vec3(.04,.22,.31),vec3(.91,1.,1.),smoothstep(.0,.36,foam)),max(foam,shadow)*strength);
      }`
  });
  const wake = new THREE.Mesh(new THREE.PlaneGeometry(2,.98),material);
  wake.rotation.x = -Math.PI/2;
  wake.position.set(-.52,.005,0);
  wake.renderOrder = 2;
  ship.add(wake);
}

export function rippleWater(material, tide, west, span) {
  const restore = material.onBeforeCompile;
  material.onBeforeCompile = shader => {
    restore(shader);
    shader.uniforms.uTide = tide;
    shader.uniforms.uSpan = {value:new THREE.Vector4(west.x,west.z,span.x,span.z)};
    shader.fragmentShader = 'uniform vec4 uSpan; uniform float uTide;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec2 p = vRestoreWorld.xz;
      float wave = sin(p.x*6.+sin(5.*p.y)+uTide);
      float swell = sin(p.y*38.+2.*wave+uTide*1.7);
      float ripple = sin(p.y*96.+sin(p.x*15.+uTide)+2.*swell-uTide);
      float nearWater = 1.-smoothstep(4.,11.,length(cameraPosition-vRestoreWorld));
      vec2 delta = p - uSpan.xy;
      float along = dot(delta,uSpan.zw);
      float across = dot(delta,vec2(-uSpan.w,uSpan.z))+.017*ripple+.012*swell;
      float shade = (1.-smoothstep(.035,.18,abs(across+.055)))*smoothstep(0.,.26,along)*(1.-smoothstep(6.8,7.1,along));
      diffuseColor.rgb *= 1.-shade*.36*nearWater;
      float glint = smoothstep(1.44,1.93,ripple+swell)*(.12+.88*exp(-2.*abs(p.x-1.3+.16*wave)));
      diffuseColor.rgb *= 1.+nearWater*(.1*swell+.075*ripple+.04*wave);
      diffuseColor.rgb += nearWater*glint*(1.-shade)*vec3(1.,.84,.55);
    `);
  };
  material.customProgramCacheKey = () => "harbor-water-284";
}

export function makeBridge(west,east) {
  const {box,loft,finish} = model();
  const length = west.distanceTo(east), concrete = 0xc3cfd2, ivory = 0xfffbed;
  box(length/2,.251,0,length,.037,.105,0x668195);
  box(length/2,.288,0,length,.017,.145,concrete,0x4c606f);
  for(const side of [-1,1]) box(length/2,.305,side*.069,length,.014,.008,ivory);
  for(const k of [.065,.135,.205,.275,.345,.415,.5,.58,.665,.735,.805,.875,.945]){
    const x = k*length, main = k===.5 || k===.58;
    box(x,0,0,main?.156:.10,.048,main?.32:.165,0x607983,concrete,.008);
    box(x,.048,0,main?.082:.049,.18,main?.254:.086,concrete);
    box(x,.228,0,main?.109:.079,.023,main?.26:.139,ivory);
    if(!main) continue;
    for(const side of [-1,1]){
      const section = (y,z,w)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[x+a*w,y,side*z+b*.016]);
      loft(section(.25,.11,.04),section(.67,.018,.027),ivory);
    }
    box(x,.67,0,.054,.367,.068,ivory,concrete,.008);
    box(x,1.037,0,.024,.012,.027,0xeb4d2d);
  }
  const bridge = finish();
  bridge.position.set(west.x,0,west.z);
  bridge.rotation.y = -Math.atan2(east.z-west.z,east.x-west.x);
  return bridge;
}

export function treeGeometry() {
  const {post,loft,finish} = model();
  post(0,0,0,.14,.87,0x986647,.105);
  for(const [x,y,z,r] of [[0,1.42,0,.83],[-.45,1.06,.18,.52],[.38,1.14,-.29,.58]]){
    const ring = angle => Array.from({length:9},(_,i)=>{
      const a=i*Math.PI*2/9;
      return [x+Math.cos(a)*r*Math.cos(angle),y+r*1.16*Math.sin(angle),z+Math.sin(a)*r*Math.cos(angle)];
    });
    for(let j=-2;j<2;j++) loft(ring(j*.73),ring((j+1)*.73),j<0?0xc7d8c6:0xffffff,j===1?0xffffff:0);
  }
  const mesh = finish();
  mesh.material.dispose();
  return mesh.geometry;
}

// One mipmapped facade for all instances. Keep the roofs unpainted.
export function facadeTexture(geometry) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0,0,128,128);
  for(let floor=0;floor<7;floor++){
    ctx.fillStyle = "#dce2e7";
    ctx.fillRect(3,10+floor*16,122,12);
    for(let col=0;col<5;col++){
      ctx.fillStyle = (floor+col*3)%7 ? "#95b1cb" : "#ffedbd";
      ctx.fillRect(7+col*24,10+floor*16,18,9);
    }
  }
  const {normal,uv} = geometry.attributes;
  for(let i=0;i<uv.count;i++) if(normal.getY(i)) uv.setXY(i,.5,.98);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  return map;
}
