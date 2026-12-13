// INCHEON GO! — 카드를 얻는 순간의 3D 연출 (three.js)
//   · play(face, { gold, rainbow }) : 뒷면이 보이는 카드가 빙글빙글 날아와 '착' 뒤집히며 앞면이 나타나요.
//                                     골드는 금빛, 레인보우는 무지갯빛이 카드 위를 쓸고 지나가요.
//   · playSet(faces)                 : 세트를 다 모으면 세트 카드들이 차례로 날아와 부채꼴로 펼쳐져요.
// 둘 다 끝나면 resolve 되는 Promise 를 돌려줍니다. 화면을 누르면 바로 넘어가요.
// WebGL 을 못 쓰거나 움직임 줄이기 설정이면 바로 끝나서, 원래 카드 창만 보여요.
//
// face = { number, chapter, name, caption, art(이미지 주소), c1, c2, stars, setIcon }
import * as THREE from "three";

const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
const CARD_W = 1, CARD_H = 1.4, CARD_R = 0.075;
const TEX_W = 640, TEX_H = 896;

let R = null; // { renderer, scene, camera, wrap, canvas }
let running = null;

// ---------------------------------------------------------------------------
// 그림(텍스처) 만들기
function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function loadImage(src) {
  return new Promise((resolve) => {
    if (!src) return resolve(null);
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
    setTimeout(() => resolve(img.complete && img.naturalWidth ? img : null), 2500);
  });
}
// 한글은 글자 단위로 줄을 나눕니다.
function wrapText(ctx, text, maxWidth, maxLines) {
  const lines = [];
  let line = "";
  for (const ch of String(text || "")) {
    if (ctx.measureText(line + ch).width > maxWidth && line) {
      lines.push(line);
      line = ch.trim() ? ch : "";
      if (lines.length === maxLines) break;
    } else line += ch;
  }
  if (lines.length < maxLines && line) lines.push(line);
  if (lines.length === maxLines && lines.join("").length < String(text).length) lines[maxLines - 1] = lines[maxLines - 1].replace(/.$/, "…");
  return lines;
}
const fontFamily = () => getComputedStyle(document.body).fontFamily || "sans-serif";
function toTexture(canvas) {
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

async function drawFace(face, { gold, rainbow }) {
  const canvas = document.createElement("canvas");
  canvas.width = TEX_W; canvas.height = TEX_H;
  const ctx = canvas.getContext("2d");
  const font = fontFamily();
  const img = await loadImage(face.art);
  roundRect(ctx, 0, 0, TEX_W, TEX_H, 46);
  ctx.save(); ctx.clip();
  const bg = ctx.createLinearGradient(0, 0, TEX_W * 0.4, TEX_H);
  bg.addColorStop(0, face.c1 || "#1f8a8a"); bg.addColorStop(1, face.c2 || "#0d3b4a");
  ctx.fillStyle = bg; ctx.fillRect(0, 0, TEX_W, TEX_H);
  // 은은한 무늬
  ctx.globalAlpha = 0.08; ctx.strokeStyle = "#fff"; ctx.lineWidth = 2;
  for (let i = -TEX_H; i < TEX_W; i += 34) { ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i + TEX_H, TEX_H); ctx.stroke(); }
  ctx.globalAlpha = 1;
  // 윗줄: 번호 · 지역, 별
  ctx.fillStyle = "rgba(255,255,255,.86)"; ctx.font = `700 28px ${font}`; ctx.textBaseline = "middle";
  ctx.fillText(`No.${face.number} · ${face.chapter}`, 44, 62);
  ctx.textAlign = "right"; ctx.font = `700 34px ${font}`;
  ctx.fillStyle = "#ffd75e"; const filled = "★".repeat(face.stars || 1);
  ctx.fillText(filled, TEX_W - 44 - ctx.measureText("★".repeat(3 - (face.stars || 1))).width, 62);
  ctx.fillStyle = "rgba(255,255,255,.28)"; ctx.fillText("★".repeat(3 - (face.stars || 1)), TEX_W - 44, 62);
  ctx.textAlign = "left";
  // 그림
  const ax = 40, ay = 104, aw = TEX_W - 80, ah = 420;
  ctx.save(); roundRect(ctx, ax, ay, aw, ah, 26); ctx.clip();
  if (img) {
    const s = Math.max(aw / img.naturalWidth, ah / img.naturalHeight);
    const w = img.naturalWidth * s, h = img.naturalHeight * s;
    ctx.drawImage(img, ax + (aw - w) / 2, ay + (ah - h) / 2, w, h);
  } else {
    ctx.fillStyle = "rgba(255,255,255,.14)"; ctx.fillRect(ax, ay, aw, ah);
    ctx.font = `160px ${font}`; ctx.textAlign = "center"; ctx.fillText(face.setIcon || "✦", TEX_W / 2, ay + ah / 2); ctx.textAlign = "left";
  }
  ctx.restore();
  ctx.lineWidth = 4; ctx.strokeStyle = "rgba(255,255,255,.5)"; roundRect(ctx, ax, ay, aw, ah, 26); ctx.stroke();
  // 이름과 설명
  ctx.fillStyle = "#fff"; ctx.textAlign = "center"; ctx.font = `800 58px ${font}`;
  const nameLines = wrapText(ctx, face.name, TEX_W - 90, 2);
  let y = 590;
  nameLines.forEach((l) => { ctx.fillText(l, TEX_W / 2, y); y += 64; });
  ctx.fillStyle = "rgba(255,255,255,.8)"; ctx.font = `500 28px ${font}`;
  y += 6;
  wrapText(ctx, face.caption, TEX_W - 110, nameLines.length > 1 ? 2 : 3).forEach((l) => { ctx.fillText(l, TEX_W / 2, y); y += 38; });
  // 아랫줄
  ctx.font = `800 22px ${font}`; ctx.fillStyle = "rgba(255,255,255,.55)";
  ctx.fillText(`INCHEON GO!${face.setIcon ? "  ·  " + face.setIcon : ""}`, TEX_W / 2, TEX_H - 44);
  ctx.restore();
  // 테두리: 골드·레인보우는 빛나는 테
  ctx.lineWidth = 14;
  if (rainbow) {
    const g = ctx.createLinearGradient(0, 0, TEX_W, TEX_H);
    ["#ff6b6b", "#ffd93d", "#6bff95", "#5ec8ff", "#b28cff", "#ff6bd5"].forEach((c, i, a) => g.addColorStop(i / (a.length - 1), c));
    ctx.strokeStyle = g;
  } else if (gold) {
    const g = ctx.createLinearGradient(0, 0, TEX_W, TEX_H);
    g.addColorStop(0, "#fff1b0"); g.addColorStop(0.5, "#d6a52a"); g.addColorStop(1, "#fff1b0");
    ctx.strokeStyle = g;
  } else {   // 별 2개 실버, 별 1개 브론즈 테두리 (도감 카드와 같은 빛깔)
    const [a, m] = face.stars >= 2 ? ["#ffffff", "#8d98a5"] : ["#f3c9a0", "#9a5a2c"];
    const g = ctx.createLinearGradient(0, 0, TEX_W, TEX_H);
    g.addColorStop(0, a); g.addColorStop(0.5, m); g.addColorStop(1, a);
    ctx.strokeStyle = g;
  }
  roundRect(ctx, 9, 9, TEX_W - 18, TEX_H - 18, 40); ctx.stroke();
  return toTexture(canvas);
}

let backTex = null;
function drawBack() {
  if (backTex) return backTex;
  const canvas = document.createElement("canvas");
  canvas.width = TEX_W; canvas.height = TEX_H;
  const ctx = canvas.getContext("2d");
  const font = fontFamily();
  roundRect(ctx, 0, 0, TEX_W, TEX_H, 46); ctx.save(); ctx.clip();
  const bg = ctx.createRadialGradient(TEX_W / 2, TEX_H / 2, 40, TEX_W / 2, TEX_H / 2, TEX_H * 0.7);
  bg.addColorStop(0, "#1f3a2c"); bg.addColorStop(1, "#050c09");
  ctx.fillStyle = bg; ctx.fillRect(0, 0, TEX_W, TEX_H);
  ctx.strokeStyle = "rgba(200,245,96,.22)"; ctx.lineWidth = 3;
  for (let r = 60; r < 520; r += 46) { ctx.beginPath(); ctx.arc(TEX_W / 2, TEX_H / 2, r, 0, Math.PI * 2); ctx.stroke(); }
  // 가운데 등불
  const cx = TEX_W / 2, cy = TEX_H / 2 - 20;
  const halo = ctx.createRadialGradient(cx, cy, 10, cx, cy, 170);
  halo.addColorStop(0, "rgba(255,226,120,.85)"); halo.addColorStop(1, "rgba(255,226,120,0)");
  ctx.fillStyle = halo; ctx.beginPath(); ctx.arc(cx, cy, 170, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#2c4a2a"; roundRect(ctx, cx - 70, cy - 112, 140, 34, 14); ctx.fill();
  ctx.strokeStyle = "#2c4a2a"; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(cx, cy - 122, 26, Math.PI, 0); ctx.stroke();
  ctx.fillStyle = "#f8e58a"; roundRect(ctx, cx - 82, cy - 80, 164, 160, 60); ctx.fill();
  ctx.fillStyle = "#ffb43a";
  for (const dx of [-36, 0, 36]) { ctx.beginPath(); ctx.moveTo(cx + dx, cy - 6); ctx.quadraticCurveTo(cx + dx + 16, cy + 30, cx + dx, cy + 50); ctx.quadraticCurveTo(cx + dx - 16, cy + 30, cx + dx, cy - 6); ctx.fill(); }
  ctx.fillStyle = "#2c4a2a"; roundRect(ctx, cx - 70, cy + 78, 140, 30, 14); ctx.fill();
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillStyle = "#c8f560"; ctx.font = `900 54px ${font}`; ctx.fillText("INCHEON GO!", TEX_W / 2, TEX_H - 170);
  ctx.fillStyle = "rgba(255,255,255,.6)"; ctx.font = `700 24px ${font}`; ctx.fillText("LANDMARK MEMORY CARD", TEX_W / 2, TEX_H - 118);
  ctx.restore();
  ctx.strokeStyle = "rgba(200,245,96,.7)"; ctx.lineWidth = 12; roundRect(ctx, 10, 10, TEX_W - 20, TEX_H - 20, 40); ctx.stroke();
  backTex = toTexture(canvas);
  return backTex;
}

let glowTex = null, raysTex = null;
function getGlowTex() {
  if (glowTex) return glowTex;
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const ctx = c.getContext("2d");
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.25, "rgba(255,255,255,.55)"); g.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
  glowTex = new THREE.CanvasTexture(c);
  return glowTex;
}
function getRaysTex() {
  if (raysTex) return raysTex;
  const S = 512, c = document.createElement("canvas"); c.width = c.height = S;
  const ctx = c.getContext("2d");
  ctx.translate(S / 2, S / 2);
  for (let i = 0; i < 18; i++) {
    ctx.rotate((Math.PI * 2) / 18);
    const g = ctx.createLinearGradient(0, 0, S / 2, 0);
    g.addColorStop(0, "rgba(255,255,255,.9)"); g.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(S / 2, -S * (i % 2 ? 0.035 : 0.06)); ctx.lineTo(S / 2, S * (i % 2 ? 0.035 : 0.06)); ctx.closePath(); ctx.fill();
  }
  raysTex = new THREE.CanvasTexture(c);
  return raysTex;
}

// ---------------------------------------------------------------------------
// 카드 한 장 (앞면 · 뒷면 · 두께 · 반짝이 막)
function cardShape() {
  const s = new THREE.Shape(), w = CARD_W / 2, h = CARD_H / 2, r = CARD_R;
  s.moveTo(-w + r, -h); s.lineTo(w - r, -h); s.quadraticCurveTo(w, -h, w, -h + r);
  s.lineTo(w, h - r); s.quadraticCurveTo(w, h, w - r, h); s.lineTo(-w + r, h);
  s.quadraticCurveTo(-w, h, -w, h - r); s.lineTo(-w, -h + r); s.quadraticCurveTo(-w, -h, -w + r, -h);
  return s;
}
function faceGeometry() {
  const g = new THREE.ShapeGeometry(cardShape(), 6);
  const pos = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / CARD_W + 0.5, pos.getY(i) / CARD_H + 0.5);
  return g;
}

const holoVertex = /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`;
const holoFragment = /* glsl */ `
  uniform float uTime; uniform float uMode; uniform float uAlpha;
  varying vec2 vUv;
  vec3 hsv(float h){ vec3 k = clamp(abs(mod(h*6.0+vec3(0.,4.,2.),6.)-3.)-1.,0.,1.); return mix(vec3(1.), k, 0.55); }
  void main(){
    float x = vUv.x + vUv.y * 0.7 - mod(uTime * 0.55, 2.8) + 0.4;
    float band = exp(-pow(x * 5.0, 2.0));
    vec3 col;
    if (uMode > 1.5) col = hsv(fract(vUv.x * 0.9 + vUv.y * 0.6 + uTime * 0.18)) * (0.14 + band * 0.5);
    else if (uMode > 0.5) col = vec3(1.0, 0.8, 0.38) * (band * 0.5 + 0.06 + 0.05 * sin(vUv.y * 60.0 + uTime * 4.0));
    else col = vec3(1.0) * band * 0.3;
    gl_FragColor = vec4(col * uAlpha, 1.0);
  }`;

function makeCard(faceTex, mode) {
  const group = new THREE.Group();
  const geo = faceGeometry();
  const front = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: faceTex, transparent: true }));
  front.position.z = 0.0062;
  const back = new THREE.Mesh(geo.clone().rotateY(Math.PI), new THREE.MeshBasicMaterial({ map: drawBack(), transparent: true }));
  back.position.z = -0.0062;
  const edgeColor = mode === 2 ? 0xffffff : mode === 1 ? 0xf1c45a : 0xdfe8d8;
  const edge = new THREE.Mesh(
    new THREE.ExtrudeGeometry(cardShape(), { depth: 0.012, bevelEnabled: false, curveSegments: 6 }).translate(0, 0, -0.006),
    [new THREE.MeshBasicMaterial({ visible: false }), new THREE.MeshBasicMaterial({ color: edgeColor })]
  );
  const holo = new THREE.Mesh(geo, new THREE.ShaderMaterial({
    vertexShader: holoVertex, fragmentShader: holoFragment,
    uniforms: { uTime: { value: 0 }, uMode: { value: mode }, uAlpha: { value: 0 } },
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  holo.position.z = 0.0075;
  group.add(edge, front, back, holo);
  group.userData = { front, back, holo };
  return group;
}

// 빛 알갱이: 처음엔 카드 쪽으로 빨려 들고, 뒤집히는 순간 사방으로 터져요.
function makeSparks(count, color) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(count * 3), col = new Float32Array(count * 3);
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const points = new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.07, map: getGlowTex(), vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  }));
  const vel = new Float32Array(count * 3), life = new Float32Array(count), hue = new Float32Array(count);
  const base = new THREE.Color(color);
  points.userData = { vel, life, hue, base, count, pos, col };
  for (let i = 0; i < count; i++) life[i] = 0;
  return points;
}
function burst(points, origin, { speed = 2.4, spread = [CARD_W, CARD_H], rainbow = false } = {}) {
  const { vel, life, hue, pos, count } = points.userData;
  for (let i = 0; i < count; i++) {
    const a = Math.random() * Math.PI * 2, s = speed * (0.4 + Math.random());
    pos[i * 3] = origin.x + (Math.random() - 0.5) * spread[0];
    pos[i * 3 + 1] = origin.y + (Math.random() - 0.5) * spread[1];
    pos[i * 3 + 2] = origin.z + 0.05;
    vel[i * 3] = Math.cos(a) * s; vel[i * 3 + 1] = Math.sin(a) * s + 0.3; vel[i * 3 + 2] = (Math.random() - 0.2) * s * 0.6;
    life[i] = 0.7 + Math.random() * 0.9;
    hue[i] = rainbow ? Math.random() : -1;
  }
}
function stepSparks(points, dt) {
  const { vel, life, hue, base, count, pos, col } = points.userData;
  const c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    if (life[i] <= 0) { col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = 0; continue; }
    life[i] -= dt;
    const k = Math.max(0, Math.min(1, life[i]));
    vel[i * 3] *= 0.965; vel[i * 3 + 1] = vel[i * 3 + 1] * 0.965 - 0.6 * dt; vel[i * 3 + 2] *= 0.965;
    pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt;
    if (hue[i] >= 0) c.setHSL(hue[i], 0.9, 0.62); else c.copy(base);
    col[i * 3] = c.r * k; col[i * 3 + 1] = c.g * k; col[i * 3 + 2] = c.b * k;
  }
  points.geometry.attributes.position.needsUpdate = true;
  points.geometry.attributes.color.needsUpdate = true;
}

// ---------------------------------------------------------------------------
function setup() {
  if (R) return R;
  const wrap = document.createElement("div");
  wrap.className = "card3d-overlay";
  wrap.hidden = true;
  wrap.setAttribute("aria-hidden", "true");
  const canvas = document.createElement("canvas");
  wrap.appendChild(canvas);
  document.body.appendChild(wrap);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  } catch {
    wrap.remove();
    R = { failed: true };
    return R;
  }
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 50);
  R = { renderer, camera, wrap, canvas };
  return R;
}
function fitCamera(camera, needW, needH) {
  const w = window.innerWidth, h = window.innerHeight;
  R.renderer.setSize(w, h, false);
  camera.aspect = w / h;
  const t = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  camera.position.set(0, 0, Math.max(needH / (2 * t), needW / (2 * t * camera.aspect)));
  camera.lookAt(0, 0, 0);
  camera.updateProjectionMatrix();
}
const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);
const easeOutBack = (t) => { const c = 1.6; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const clamp01 = (t) => Math.max(0, Math.min(1, t));

// 장면 공통: 뒤쪽 빛무리 + 빛살 + 빛 알갱이
function stageExtras(scene, color) {
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ map: getGlowTex(), color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  glow.position.z = -0.4;
  const rays = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), new THREE.MeshBasicMaterial({ map: getRaysTex(), color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  rays.position.z = -0.6;
  const sparks = makeSparks(160, color);
  scene.add(rays, glow, sparks);
  return { glow, rays, sparks };
}

function runScene({ scene, camera, duration, update, flipAt }) {
  return new Promise((resolve) => {
    const { renderer, wrap } = R;
    let start = performance.now(), last = start, raf = 0, ended = false, skippedTo = null;
    const finish = () => {
      if (ended) return; ended = true;
      cancelAnimationFrame(raf);
      wrap.classList.remove("show");
      window.removeEventListener("resize", onResize);
      wrap.removeEventListener("pointerdown", onTap);
      setTimeout(() => {
        wrap.hidden = true;
        scene.traverse((o) => {
          o.geometry?.dispose();
          [].concat(o.material || []).forEach((m) => { if (m.map && m.map !== backTex && m.map !== glowTex && m.map !== raysTex) m.map.dispose(); m.dispose?.(); });
        });
        renderer.renderLists.dispose();
        resolve();
      }, 260);
    };
    // 누르면: 뒤집히기 전이면 뒤집힌 순간으로, 이미 뒤집혔으면 끝
    const onTap = () => {
      const t = (performance.now() - start) / 1000;
      if (flipAt && t < flipAt) { skippedTo = flipAt; start = performance.now() - flipAt * 1000; }
      else finish();
    };
    const onResize = () => update.fit?.();
    wrap.addEventListener("pointerdown", onTap);
    window.addEventListener("resize", onResize);
    wrap.hidden = false;
    requestAnimationFrame(() => wrap.classList.add("show"));
    const loop = (now) => {
      raf = requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      const t = (now - start) / 1000;
      update(t, dt, skippedTo);
      renderer.render(scene, camera);
      if (t >= duration) finish();
    };
    raf = requestAnimationFrame(loop);
  });
}

async function play(face, { gold = false, rainbow = false } = {}) {
  if (reducedMotion() || running?.busy) return;
  setup();
  if (R.failed) return;
  const mode = rainbow ? 2 : gold ? 1 : 0;
  const faceTex = await drawFace(face, { gold, rainbow });
  const scene = new THREE.Scene();
  const camera = R.camera;
  const card = makeCard(faceTex, mode);
  scene.add(card);
  const color = rainbow ? 0xffffff : gold ? 0xffd36b : 0xc8f560;
  const fx = stageExtras(scene, color);
  const fit = () => fitCamera(camera, 1.5, 2.25);
  fit();
  const FLIP_START = 0.95, FLIP_END = 1.5, DURATION = rainbow ? 3.6 : gold ? 3.2 : 2.8;
  let burstDone = false;
  const update = (t, dt) => {
    const { holo } = card.userData;
    // 1) 뒷면을 보이며 빙글빙글 날아오기
    const enter = easeOutCubic(clamp01(t / 0.75));
    card.position.set(0, -2.4 * (1 - enter) + Math.sin(t * 1.8) * 0.03, -1.2 * (1 - enter));
    card.scale.setScalar(0.45 + 0.55 * enter);
    let rotY = Math.PI + (1 - enter) * Math.PI * 4;
    // 2) 뒤집기
    if (t >= FLIP_START) rotY = Math.PI * (1 - easeOutBack(clamp01((t - FLIP_START) / (FLIP_END - FLIP_START))));
    card.rotation.y = rotY + (t > FLIP_END ? Math.sin((t - FLIP_END) * 1.4) * 0.12 : 0);
    card.rotation.x = Math.sin(t * 1.1) * 0.06;
    // 옆으로 누울수록 조금 어둡게(입체감)
    const shade = 0.72 + 0.28 * Math.abs(Math.cos(card.rotation.y));
    card.userData.front.material.color.setScalar(shade);
    card.userData.back.material.color.setScalar(shade);
    // 3) 빛
    const flipK = clamp01((t - FLIP_START - 0.15) / 0.3);
    fx.glow.material.opacity = 0.25 * enter + 0.75 * flipK * (1 - clamp01((t - DURATION + 0.6) / 0.6));
    fx.glow.scale.setScalar(0.9 + 0.12 * Math.sin(t * 3));
    fx.rays.material.opacity = 0.26 * flipK * (1 - clamp01((t - DURATION + 0.6) / 0.6));
    fx.rays.rotation.z = t * 0.35;
    fx.rays.scale.setScalar(0.6 + 0.4 * flipK);
    holo.material.uniforms.uTime.value = t;
    holo.material.uniforms.uAlpha.value = flipK;
    if (!burstDone && t >= FLIP_START + 0.2) { burstDone = true; burst(fx.sparks, card.position, { rainbow }); }
    stepSparks(fx.sparks, dt);
  };
  update.fit = fit;
  running = { busy: true };
  await runScene({ scene, camera, duration: DURATION, update, flipAt: FLIP_START });
  running = null;
}

async function playSet(faces) {
  if (reducedMotion() || running?.busy || !faces?.length) return;
  setup();
  if (R.failed) return;
  const textures = await Promise.all(faces.map((f) => drawFace(f, { gold: Boolean(f.gold), rainbow: Boolean(f.rainbow) })));
  const scene = new THREE.Scene();
  const camera = R.camera;
  const n = faces.length;
  const cards = textures.map((tex) => { const c = makeCard(tex, 0); c.scale.setScalar(0.8); scene.add(c); return c; });
  const fx = stageExtras(scene, 0xffd36b);
  const spread = Math.min(0.32, 1.3 / Math.max(1, n - 1));
  const radius = 2.6;
  const targets = cards.map((_, i) => {
    const a = (i - (n - 1) / 2) * spread;
    return { x: Math.sin(a) * radius, y: Math.cos(a) * radius - radius + 0.05, rz: -a, z: i * 0.02 };
  });
  const fanW = Math.abs(targets[0].x - targets[n - 1].x) + 1.2;
  const fit = () => fitCamera(camera, Math.max(1.6, fanW + 0.3), 2.4);
  fit();
  const STAGGER = 0.2, FLY = 0.7;
  const allIn = (n - 1) * STAGGER + FLY;
  const DURATION = allIn + 2.1;
  let burstDone = false;
  const update = (t, dt) => {
    cards.forEach((card, i) => {
      const k = easeOutBack(clamp01((t - i * STAGGER) / FLY));
      const e = easeOutCubic(clamp01((t - i * STAGGER) / FLY));
      const g = targets[i];
      card.visible = t >= i * STAGGER;
      card.position.set(g.x * k, -2.6 + (g.y + 2.6) * k + (t > allIn ? Math.sin(t * 1.6 + i) * 0.02 : 0), -1 + (g.z + 1) * e);
      card.rotation.set(0, Math.PI * 2 * (1 - e) + Math.PI * (1 - Math.min(1, e * 1.4)), g.rz * k);
      const shade = 0.72 + 0.28 * Math.abs(Math.cos(card.rotation.y));
      card.userData.front.material.color.setScalar(shade);
      card.userData.back.material.color.setScalar(shade);
      card.userData.holo.material.uniforms.uTime.value = t - i * 0.15;
      card.userData.holo.material.uniforms.uAlpha.value = clamp01((t - allIn) / 0.4);
    });
    const k = clamp01((t - allIn + 0.1) / 0.4) * (1 - clamp01((t - DURATION + 0.6) / 0.6));
    fx.glow.material.opacity = 0.8 * k; fx.glow.scale.setScalar(1.4 + 0.1 * Math.sin(t * 3));
    fx.rays.material.opacity = 0.24 * k; fx.rays.rotation.z = t * 0.3; fx.rays.scale.setScalar(1.3);
    if (!burstDone && t >= allIn) { burstDone = true; burst(fx.sparks, new THREE.Vector3(0, 0, 0), { speed: 3, spread: [fanW, 1.4] }); }
    stepSparks(fx.sparks, dt);
  };
  update.fit = fit;
  running = { busy: true };
  await runScene({ scene, camera, duration: DURATION, update, flipAt: allIn });
  running = null;
}

window.IncheonCard3D = {
  play: (face, opts) => play(face, opts).catch(() => {}),
  playSet: (faces) => playSet(faces).catch(() => {}),
};
