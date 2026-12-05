// INCHEON GO! — 유물 진열장 3D 보기
// 앨범의 '유물 진열장'에서 얻은 유물을 누르면 3D 모델을 손가락으로 돌려 볼 수 있어요.
// app.js 가 incheon-go:artifact-view 이벤트로 { id } 를 보냅니다. 유물 목록: data/artifacts.js
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const list = window.INCHEON_GO_ARTIFACTS || [];
const byId = new Map(list.map((a) => [a.id, a]));
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
let ui = null, renderer, scene, camera, controls, current = null, raf = 0, spin = true, onClose = null;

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
  renderer.toneMappingExposure = 1.15;
  scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xfff6e5, 0x404a44, 2.2));
  const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(2, 3, 2.5); scene.add(key);
  const rim = new THREE.DirectionalLight(0xc8f560, 1.2); rim.position.set(-2.5, 1.5, -2); scene.add(rim);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.05, 0.12, 48), new THREE.MeshStandardMaterial({ color: 0x1d2f29, roughness: 0.6, metalness: 0.1 }));
  base.position.y = -0.56; scene.add(base);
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
function loop() {
  raf = requestAnimationFrame(loop);
  if (current && spin) current.rotation.y += 0.008;
  controls.update(); renderer.render(scene, camera);
}
function close() {
  ui.wrap.hidden = true; cancelAnimationFrame(raf);
  ui.wrap.classList.remove("earned");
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
  resize(); cancelAnimationFrame(raf); loop();
  camera.position.set(1.9, 1.2, 2.6); controls.target.set(0, 0, 0);
  loader.load(new URL(a.model, document.baseURI).href, (gltf) => {
    if (ui.wrap.hidden) return;
    const root = gltf.scene;
    const box = new THREE.Box3().setFromObject(root); const size = box.getSize(new THREE.Vector3()); const center = box.getCenter(new THREE.Vector3());
    const s = 1.1 / Math.max(size.x, size.y, size.z);
    root.position.sub(center.multiplyScalar(s)); root.scale.setScalar(s);
    root.position.y += -0.5 + (size.y * s) / 2;
    const holder = new THREE.Group(); holder.add(root);
    current = holder; scene.add(holder); loading.hidden = true;
  }, undefined, () => { loading.textContent = "유물을 불러오지 못했어요. 인터넷 연결을 확인해 주세요."; });
}

window.addEventListener("resize", () => { if (ui && !ui.wrap.hidden) resize(); });
window.addEventListener("incheon-go:artifact-view", (e) => open(e.detail?.id, e.detail || {}));
window.INCHEON_GO_ARTIFACT_VIEWER = true;
