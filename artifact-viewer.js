// INCHEON GO! — 유물 진열장 3D 보기
// 앨범의 '유물 진열장'에서 얻은 유물을 누르면 3D 모델을 손가락으로 돌려 볼 수 있어요.
// app.js 가 incheon-go:artifact-view 이벤트로 { id } 를 보냅니다. 유물 목록: data/artifacts.js
// 박물관 진열장처럼: 주변 반사(환경광), 금테 받침대와 부드러운 그림자, 위에서 내려오는 조명, 떠다니는 먼지.
// 방금 얻은 유물은 받침대 속에서 빛과 함께 솟아올라요.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const list = window.INCHEON_GO_ARTIFACTS || [];
const byId = new Map(list.map((a) => [a.id, a]));
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
let ui = null, renderer, scene, camera, controls, current = null, raf = 0, spin = true, onClose = null;
let cone = null, dust = null, burst = null, reveal = null, lastTime = 0;
const BASE_TOP = -0.5;
// 받침대 위(BASE_TOP)만 그려서, 솟아오를 때 받침대 아래로 삐져나오지 않게 합니다.
const clipPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -BASE_TOP);

function radialTexture(stops) {
  const c = document.createElement("canvas"); c.width = c.height = 128;
  const ctx = c.getContext("2d");
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  stops.forEach(([at, color]) => g.addColorStop(at, color));
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}
const easeOutBack = (t) => { const c = 1.5; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };

function makePoints(count, size, color) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
  geo.setAttribute("color", new THREE.BufferAttribute(new Float32Array(count * 3), 3));
  return new THREE.Points(geo, new THREE.PointsMaterial({
    size, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    map: radialTexture([[0, "rgba(255,255,255,1)"], [0.3, "rgba(255,255,255,.6)"], [1, "rgba(255,255,255,0)"]]),
  }));
}

function build() {
  const wrap = document.createElement("div");
  wrap.className = "artifact-viewer";
  wrap.hidden = true;
  wrap.innerHTML = `<section class="artifact-stage glass" role="dialog" aria-label="유물 3D 보기">
      <button class="close-quiz" type="button" data-av-close aria-label="닫기">×</button>
      <span class="quiz-step" data-av-era></span>
      <h2 data-av-name></h2>
      <div class="artifact-canvas"><canvas></canvas><p class="artifact-loading" data-av-loading>유물을 꺼내는 중…</p></div>
      <p class="artifact-hint">손가락(마우스)으로 돌려 보고, 두 손가락(휠)으로 크게 볼 수 있어요.</p>
      <p class="artifact-desc" data-av-desc></p>
      <button class="answer-button continue" type="button" data-av-close data-av-ok hidden>진열장에 넣기 →</button>
    </section>`;
  document.body.appendChild(wrap);
  const canvas = wrap.querySelector("canvas");
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.1;
  renderer.localClippingEnabled = true;
  scene = new THREE.Scene();
  // 주변 반사: 청동·도자기 표면에 방 안의 빛이 은은하게 비쳐요.
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();
  scene.add(new THREE.HemisphereLight(0xfff6e5, 0x404a44, 1.2));
  const key = new THREE.DirectionalLight(0xffffff, 1.9); key.position.set(2, 3, 2.5); scene.add(key);
  const top = new THREE.SpotLight(0xfff1cf, 4.2, 6, 0.5, 0.6, 1.2); top.position.set(0, 2.6, 0.3); top.target.position.set(0, -0.3, 0); scene.add(top, top.target);
  const rim = new THREE.DirectionalLight(0xc8f560, 1.0); rim.position.set(-2.5, 1.5, -2); scene.add(rim);
  // 받침대: 어두운 돌 + 금테 + 그림자
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.05, 0.12, 64), new THREE.MeshStandardMaterial({ color: 0x1d2f29, roughness: 0.45, metalness: 0.15 }));
  base.position.y = -0.56; scene.add(base);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.955, 0.014, 12, 96), new THREE.MeshStandardMaterial({ color: 0xd9b45a, roughness: 0.28, metalness: 0.9, emissive: 0x3a2a08 }));
  ring.rotation.x = Math.PI / 2; ring.position.y = BASE_TOP; scene.add(ring);
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(0.7, 48), new THREE.MeshBasicMaterial({
    map: radialTexture([[0, "rgba(0,0,0,.6)"], [0.55, "rgba(0,0,0,.25)"], [1, "rgba(0,0,0,0)"]]), transparent: true, depthWrite: false,
  }));
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = BASE_TOP + 0.003; scene.add(shadow);
  // 위에서 내려오는 빛줄기
  cone = new THREE.Mesh(new THREE.ConeGeometry(1.0, 2.8, 48, 1, true), new THREE.MeshBasicMaterial({
    color: 0xfff0c8, transparent: true, opacity: 0.06, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
  }));
  cone.position.y = 0.9; scene.add(cone);
  // 빛 속을 떠다니는 먼지
  dust = makePoints(70, 0.022, 0xffffff);
  dust.userData.seeds = Array.from({ length: 70 }, () => ({ a: Math.random() * Math.PI * 2, r: Math.sqrt(Math.random()) * 0.85, y: Math.random(), s: 0.03 + Math.random() * 0.05, tw: Math.random() * 6 }));
  scene.add(dust);
  // 솟아오를 때 터지는 금빛 알갱이
  burst = makePoints(90, 0.035, 0xffd36b);
  burst.userData.state = Array.from({ length: 90 }, () => ({ p: new THREE.Vector3(), v: new THREE.Vector3(), life: 0 }));
  scene.add(burst);

  camera = new THREE.PerspectiveCamera(35, 1, 0.05, 50);
  camera.position.set(1.9, 1.2, 2.6);
  controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true; controls.enablePan = false; controls.minDistance = 1.4; controls.maxDistance = 6; controls.target.set(0, 0, 0);
  controls.addEventListener("start", () => { spin = false; });
  wrap.addEventListener("click", (e) => { if (e.target === wrap || e.target.closest("[data-av-close]")) close(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !wrap.hidden) close(); });
  ui = { wrap, canvas };
}

function resize() {
  const box = ui.canvas.parentElement.getBoundingClientRect();
  renderer.setSize(box.width, box.height, false);
  camera.aspect = box.width / Math.max(1, box.height); camera.updateProjectionMatrix();
}

function stepDust(t) {
  const pos = dust.geometry.attributes.position.array, col = dust.geometry.attributes.color.array;
  dust.userData.seeds.forEach((s, i) => {
    const y = ((s.y + t * s.s) % 1) * 1.9 - 0.45;
    pos[i * 3] = Math.cos(s.a + t * 0.1) * s.r; pos[i * 3 + 1] = y; pos[i * 3 + 2] = Math.sin(s.a + t * 0.1) * s.r;
    const k = 0.18 + 0.22 * Math.max(0, Math.sin(t * 1.5 + s.tw)) * Math.sin(((y + 0.45) / 1.9) * Math.PI);
    col[i * 3] = k; col[i * 3 + 1] = k * 0.95; col[i * 3 + 2] = k * 0.8;
  });
  dust.geometry.attributes.position.needsUpdate = true; dust.geometry.attributes.color.needsUpdate = true;
}
function fireBurst() {
  burst.userData.state.forEach((s) => {
    const a = Math.random() * Math.PI * 2, sp = 0.6 + Math.random() * 1.4;
    s.p.set(Math.cos(a) * 0.3, BASE_TOP + 0.05, Math.sin(a) * 0.3);
    s.v.set(Math.cos(a) * sp * 0.6, 1.2 + Math.random() * 1.6, Math.sin(a) * sp * 0.6);
    s.life = 0.8 + Math.random() * 0.8;
  });
}
function stepBurst(dt) {
  const pos = burst.geometry.attributes.position.array, col = burst.geometry.attributes.color.array;
  burst.userData.state.forEach((s, i) => {
    if (s.life > 0) { s.life -= dt; s.v.multiplyScalar(0.96); s.v.y -= 1.2 * dt; s.p.addScaledVector(s.v, dt); }
    const k = Math.max(0, Math.min(1, s.life));
    pos[i * 3] = s.p.x; pos[i * 3 + 1] = s.p.y; pos[i * 3 + 2] = s.p.z;
    col[i * 3] = k; col[i * 3 + 1] = 0.8 * k; col[i * 3 + 2] = 0.38 * k;
  });
  burst.geometry.attributes.position.needsUpdate = true; burst.geometry.attributes.color.needsUpdate = true;
}

function loop(now = performance.now()) {
  raf = requestAnimationFrame(loop);
  const dt = Math.min(0.05, (now - (lastTime || now)) / 1000); lastTime = now;
  const t = now / 1000;
  if (current && spin) current.rotation.y += 0.008;
  let coneBoost = 0;
  if (current && reveal) {
    // 받침대 속에서 빙글 돌며 솟아오르기
    const p = Math.min(1, (now - reveal.start) / 1500);
    current.position.y = -1.15 * (1 - easeOutBack(p));
    current.rotation.y += (1 - p) * 0.16;
    coneBoost = Math.sin(p * Math.PI) * 0.22;
    if (!reveal.fired && p > 0.45) { reveal.fired = true; fireBurst(); }
    if (p >= 1) reveal = null;
  }
  cone.material.opacity = 0.06 + coneBoost + Math.sin(t * 1.7) * 0.01;
  stepDust(t);
  stepBurst(dt);
  controls.update(); renderer.render(scene, camera);
}
function close() {
  ui.wrap.hidden = true; cancelAnimationFrame(raf);
  ui.wrap.classList.remove("earned");
  reveal = null;
  if (current) { scene.remove(current); current.traverse((o) => { o.geometry?.dispose(); [].concat(o.material || []).forEach((m) => { m.map?.dispose(); m.dispose?.(); }); }); current = null; }
  const done = onClose; onClose = null; done?.();
}
// earned = 방금 얻은 유물이면 "새 유물 획득!" 팝업으로 보여 주고, 닫으면 then() 을 부릅니다.
function open(id, { earned = false, then = null } = {}) {
  const a = byId.get(id); if (!a) { then?.(); return; }
  if (!ui) build();
  onClose = then;
  ui.wrap.hidden = false; spin = true;
  ui.wrap.classList.toggle("earned", earned);
  ui.wrap.querySelector("[data-av-ok]").hidden = !earned;
  ui.wrap.querySelector("[data-av-era]").textContent = earned ? `🏺 새 유물 획득! · ${a.era || ""}` : a.era || "";
  ui.wrap.querySelector("[data-av-name]").textContent = a.name;
  ui.wrap.querySelector("[data-av-desc]").textContent = a.desc || "";
  const loading = ui.wrap.querySelector("[data-av-loading]"); loading.hidden = false; loading.textContent = "유물을 꺼내는 중…";
  burst.userData.state.forEach((s) => { s.life = 0; });
  resize(); cancelAnimationFrame(raf); lastTime = 0; loop();
  camera.position.set(1.9, 1.2, 2.6); controls.target.set(0, 0, 0);
  loader.load(new URL(a.model, document.baseURI).href, (gltf) => {
    if (ui.wrap.hidden) return;
    const root = gltf.scene;
    const box = new THREE.Box3().setFromObject(root); const size = box.getSize(new THREE.Vector3()); const center = box.getCenter(new THREE.Vector3());
    const s = 1.1 / Math.max(size.x, size.y, size.z);
    root.position.sub(center.multiplyScalar(s)); root.scale.setScalar(s);
    root.position.y += -0.5 + (size.y * s) / 2;
    root.traverse((o) => {
      if (!o.isMesh) return;
      [].concat(o.material || []).forEach((m) => { m.clippingPlanes = [clipPlane]; m.envMapIntensity = 0.9; m.needsUpdate = true; });
    });
    const holder = new THREE.Group(); holder.add(root);
    current = holder; scene.add(holder); loading.hidden = true;
    if (earned && !reducedMotion()) { holder.position.y = -1.15; reveal = { start: performance.now(), fired: false }; }
  }, undefined, () => { loading.textContent = "유물을 불러오지 못했어요. 인터넷 연결을 확인해 주세요."; });
}

window.addEventListener("resize", () => { if (ui && !ui.wrap.hidden) resize(); });
window.addEventListener("incheon-go:artifact-view", (e) => open(e.detail?.id, e.detail || {}));
window.INCHEON_GO_ARTIFACT_VIEWER = true;
