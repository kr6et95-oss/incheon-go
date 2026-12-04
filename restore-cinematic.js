// INCHEON GO! — 색 복원 장면 (three.js 로 실시간으로 그리는 컷신)
// 한 지역의 기억을 모두 되찾으면, 안개 낀 회색 무대 위로 미추가 등불을 들고 날아가
// 그 지역 랜드마크를 하나씩 비추고, 빛이 닿은 건물부터 색이 돌아옵니다.
// 영상 파일 없이 이미 있는 GLB(랜드마크·미추)로 그리므로 데이터를 거의 쓰지 않습니다.
//
// 쓰는 법: window.IncheonRestoreCinematic.play("songdo") → 장면이 끝나면 resolve 되는 Promise
// WebGL 을 못 쓰거나, 움직임 줄이기 설정이면 바로 끝납니다(기존 이야기만 나옴).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const MAX_LANDMARKS = 6;          // 한 장면에 올리는 랜드마크 수 (휴대폰 성능)
const LOAD_TIMEOUT_MS = 7000;     // 이 시간 안에 못 받은 모델은 빼고 시작
const INTRO_S = 1.4;              // 미추가 나타나는 시간
const STEP_S = 1.25;              // 랜드마크 하나를 비추는 시간
const FLY_S = 0.8;                //  └ 그중 날아가는 시간
const OUTRO_S = 3.4;              // 모두 밝아진 뒤 제목을 보여 주는 시간
const MICHU_URL = "./assets/michu/michu.glb?v=1"; // michu-3d.js 와 같은 주소(캐시 재사용)

let gltfLoader = null;
function getLoader() {
  if (gltfLoader) return gltfLoader;
  const draco = new DRACOLoader();
  draco.setDecoderPath("https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/libs/draco/gltf/");
  gltfLoader = new GLTFLoader();
  gltfLoader.setDRACOLoader(draco);
  gltfLoader.setMeshoptDecoder(MeshoptDecoder);
  return gltfLoader;
}

function loadGLB(url) {
  return new Promise((resolve, reject) => {
    getLoader().load(new URL(url, document.baseURI).href, resolve, undefined, reject);
  });
}

function withTimeout(promise, ms) {
  return Promise.race([promise, new Promise((resolve) => setTimeout(() => resolve(null), ms))]);
}

// 재질마다 '색 되찾기' 손잡이(uColor: 0 = 회색, 1 = 원래 색)를 붙입니다.
function addColorControl(root) {
  const uniform = { value: 0 };
  root.traverse((object) => {
    if (!object.isMesh) return;
    const list = (Array.isArray(object.material) ? object.material : [object.material]).map((source) => {
      const material = source.clone();
      material.onBeforeCompile = (shader) => {
        shader.uniforms.uColor = uniform;
        shader.fragmentShader = shader.fragmentShader
          .replace("void main() {", "uniform float uColor;\nvoid main() {")
          .replace("#include <dithering_fragment>", `#include <dithering_fragment>
  float restoreGrey = dot(gl_FragColor.rgb, vec3(0.299, 0.587, 0.114));
  gl_FragColor.rgb = mix(vec3(restoreGrey) * vec3(0.8, 0.85, 0.83), gl_FragColor.rgb, uColor);`);
      };
      material.customProgramCacheKey = () => "incheon-restore-grey";
      return material;
    });
    object.material = list.length === 1 ? list[0] : list;
  });
  return uniform;
}

// 모델을 바닥 가운데에 세우고, 높이 targetH(가로는 maxW 이하)에 맞춥니다.
function fitModel(root, targetH, maxW) {
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  root.position.sub(center);
  root.position.y += size.y / 2;
  const holder = new THREE.Group();
  holder.add(root);
  const scale = Math.min(targetH / Math.max(size.y, 1e-6), maxW / Math.max(size.x, size.z, 1e-6));
  holder.scale.setScalar(scale);
  return { holder, height: size.y * scale };
}

function softDotTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 64;
  const ctx = canvas.getContext("2d");
  const gradient = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  gradient.addColorStop(0, "rgba(255,255,255,1)");
  gradient.addColorStop(0.35, "rgba(255,255,255,.55)");
  gradient.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 64, 64);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

// 지역 랜드마크 가운데 모델이 있는 것을 최대 MAX_LANDMARKS 개, 고르게 고릅니다.
function pickLandmarks(chapterId) {
  const all = (window.incheonGo?.landmarks || []).filter((l) => l.chapter === chapterId && l.model?.url);
  if (all.length <= MAX_LANDMARKS) return all;
  return Array.from({ length: MAX_LANDMARKS }, (_, i) => all[Math.round((i * (all.length - 1)) / (MAX_LANDMARKS - 1))]);
}

function buildOverlay(chapterName) {
  const root = document.createElement("div");
  root.className = "restore-cine";
  root.setAttribute("role", "dialog");
  root.setAttribute("aria-label", `${chapterName} 색 복원 장면`);
  root.innerHTML = `
    <div class="restore-cine-sky" aria-hidden="true"></div>
    <canvas></canvas>
    <p class="restore-cine-label" aria-live="polite">기억을 모으는 중…</p>
    <div class="restore-cine-title" hidden>
      <small>COLOR RESTORED</small>
      <b></b>
      <span></span>
    </div>
    <button class="restore-cine-skip" type="button">건너뛰기 ▶▶</button>`;
  document.body.append(root);
  return root;
}

function easeInOut(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
const clamp01 = (t) => Math.min(1, Math.max(0, t));

// options.freezeAt(초): 그 순간에서 멈춰 보여 줍니다 (화면 점검용).
async function play(chapterId, options = {}) {
  if (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) return;
  const chapter = (window.INCHEON_GO_WORLD?.chapters || []).find((c) => c.id === chapterId);
  const defs = pickLandmarks(chapterId);
  if (!chapter || defs.length === 0) return;

  const overlay = buildOverlay(chapter.name);
  const canvas = overlay.querySelector("canvas");
  const label = overlay.querySelector(".restore-cine-label");
  const title = overlay.querySelector(".restore-cine-title");
  const sky = overlay.querySelector(".restore-cine-sky");
  const sound = window.IncheonSound;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  } catch {
    overlay.remove();
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.setClearColor(0x000000, 0);
  sound?.duck(true);

  let finished = false;
  let finish;
  let raf = 0;
  let scene = null;
  const done = new Promise((resolve) => { finish = resolve; });
  overlay.querySelector(".restore-cine-skip").addEventListener("click", (event) => { event.stopPropagation(); close(); });
  overlay.addEventListener("click", () => { if (!title.hidden) close(); });

  // ── 모델 받기 ──
  const [michuGltf, ...landmarkGltfs] = await Promise.all([
    withTimeout(loadGLB(MICHU_URL).catch(() => null), LOAD_TIMEOUT_MS),
    ...defs.map((def) => withTimeout(loadGLB(def.model.url).catch(() => null), LOAD_TIMEOUT_MS)),
  ]);
  if (finished) return done;
  const loaded = defs.map((def, i) => ({ def, gltf: landmarkGltfs[i] })).filter((x) => x.gltf);
  if (loaded.length === 0) { close(); return done; }

  // ── 무대 ──
  scene = new THREE.Scene();
  const fogGrey = new THREE.Color(0x8d9894);
  const fogClear = new THREE.Color(0x35506a);
  scene.fog = new THREE.FogExp2(fogGrey.clone(), 0.1);
  const hemi = new THREE.HemisphereLight(0xfff6e0, 0x3a4a44, 0.4);
  const sun = new THREE.DirectionalLight(0xffe2b8, 0.3);
  sun.position.set(-3, 6, 4);
  scene.add(hemi, sun);

  // 휴대폰처럼 세로로 긴 화면은 앞뒤로 지그재그, 가로 화면은 둥글게 늘어놓습니다.
  const n = loaded.length;
  const portrait = () => window.innerWidth / window.innerHeight < 1;
  const layoutPortrait = portrait();
  const spots = loaded.map((_, i) => {
    if (layoutPortrait) return new THREE.Vector3(n === 1 ? 0 : (i % 2 ? 0.7 : -0.7), 0, (n - 1) * 0.6 - i * 1.2);
    const a = n === 1 ? 0 : -0.95 + (1.9 * i) / (n - 1);
    const r = 2.2 + n * 0.3;
    return new THREE.Vector3(r * Math.sin(a), 0, -r * Math.cos(a) + r * 0.7);
  });

  const items = loaded.map(({ def, gltf }, i) => {
    (def.model.removeNodes || []).forEach((name) => gltf.scene.getObjectByName(name)?.removeFromParent());
    const color = addColorControl(gltf.scene);
    const { holder, height } = fitModel(gltf.scene, 1.55, layoutPortrait ? 1.3 : 1.7);
    holder.position.copy(spots[i]);
    holder.rotation.y = (layoutPortrait ? (i % 2 ? -0.5 : 0.5) : -spots[i].x * 0.18);
    scene.add(holder);
    return { def, holder, height, color, restoredAt: null };
  });

  // 바닥: 회색에서 초록빛으로
  const bounds = new THREE.Box3();
  items.forEach((item) => bounds.expandByObject(item.holder));
  const sphere = bounds.getBoundingSphere(new THREE.Sphere());
  // 가장자리는 하늘로 부드럽게 사라지게(알파 그라데이션)
  const fade = document.createElement("canvas");
  fade.width = fade.height = 128;
  const fadeCtx = fade.getContext("2d");
  const fadeGradient = fadeCtx.createRadialGradient(64, 64, 20, 64, 64, 64);
  fadeGradient.addColorStop(0, "#fff");
  fadeGradient.addColorStop(1, "#000");
  fadeCtx.fillStyle = fadeGradient;
  fadeCtx.fillRect(0, 0, 128, 128);
  const ground = new THREE.Mesh(
    new THREE.CircleGeometry(sphere.radius * 2.6, 64),
    new THREE.MeshStandardMaterial({ color: 0x2f6a55, roughness: 0.95, transparent: true, alphaMap: new THREE.CanvasTexture(fade), depthWrite: false })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(sphere.center.x, -0.01, sphere.center.z);
  const groundColor = addColorControl(ground);
  scene.add(ground);

  // 미추 (모델을 못 받으면 빛 구슬)
  const michu = new THREE.Group();
  if (michuGltf) {
    const { holder } = fitModel(michuGltf.scene, 0.55, 0.6);
    michu.add(holder);
  } else {
    michu.add(new THREE.Mesh(new THREE.SphereGeometry(0.16, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffe08a })));
  }
  const dot = softDotTexture();
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: 0xffd36b, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.9, fog: false }));
  glow.scale.setScalar(0.9);
  glow.position.set(0, 0.3, 0.12);
  const lamp = new THREE.PointLight(0xffc96b, 7, 4.5, 1.4);
  lamp.position.copy(glow.position);
  michu.add(glow, lamp);
  scene.add(michu);

  // 안개 구름: 색이 돌아올수록 걷힙니다.
  const mist = Array.from({ length: 14 }, (_, i) => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: dot, color: 0xb9c2be, transparent: true, depthWrite: false, opacity: 0.22 }));
    const angle = (i / 14) * Math.PI * 2;
    const r = sphere.radius * (0.5 + (i % 3) * 0.35);
    sprite.position.set(sphere.center.x + Math.cos(angle) * r, 0.5 + (i % 4) * 0.35, sphere.center.z + Math.sin(angle) * r);
    sprite.scale.setScalar(2.6 + (i % 3));
    sprite.userData.drift = 0.15 + (i % 5) * 0.04;
    scene.add(sprite);
    return sprite;
  });

  // 색이 돌아올 때의 빛 고리와 불꽃
  const bursts = [];
  const sparkColors = [new THREE.Color(0xc7ff58), new THREE.Color(0xffd36b), new THREE.Color(0xff8fb1), new THREE.Color(0x7fd6ff)];
  function spawnBurst(item) {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.85, 1, 64),
      new THREE.MeshBasicMaterial({ color: 0xc7ff58, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.copy(item.holder.position).setY(0.03);
    const count = 90;
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const velocities = [];
    for (let k = 0; k < count; k += 1) {
      positions.set([item.holder.position.x, item.height * (0.3 + Math.random() * 0.7), item.holder.position.z], k * 3);
      const c = sparkColors[k % sparkColors.length];
      colors.set([c.r, c.g, c.b], k * 3);
      const a = Math.random() * Math.PI * 2;
      const s = 0.6 + Math.random() * 1.4;
      velocities.push(new THREE.Vector3(Math.cos(a) * s, 1 + Math.random() * 2.2, Math.sin(a) * s));
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    const points = new THREE.Points(geometry, new THREE.PointsMaterial({ map: dot, size: 0.13, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    scene.add(ring, points);
    bursts.push({ ring, points, velocities, age: 0 });
  }

  // ── 카메라 ──
  const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 200);
  const lookAt = sphere.center.clone().setY(0.7);
  let camDistance = 10;
  const camDir = () => new THREE.Vector3(0, layoutPortrait ? 0.95 : 0.6, 1).normalize();
  const corners = [];
  for (const x of [bounds.min.x - 0.3, bounds.max.x + 0.3]) for (const y of [0, bounds.max.y + 0.9]) for (const z of [bounds.min.z - 0.3, bounds.max.z + 0.3]) corners.push(new THREE.Vector3(x, y, z));
  function resize() {
    const w = window.innerWidth;
    const h = window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    // 무대 전체(가장자리 여유 포함)가 화면 안에 들어오는 가장 가까운 거리를 찾습니다.
    let lo = 1, hi = 80;
    for (let k = 0; k < 24; k += 1) {
      const d = (lo + hi) / 2;
      camera.position.copy(lookAt).addScaledVector(camDir(), d);
      camera.lookAt(lookAt);
      camera.updateMatrixWorld();
      const fits = corners.every((c) => { const p = c.clone().project(camera); return Math.abs(p.x) < 0.92 && Math.abs(p.y) < 0.8 && p.z < 1; });
      if (fits) hi = d; else lo = d;
    }
    camDistance = hi;
  }
  resize();
  window.addEventListener("resize", resize);

  // 미추가 날아갈 길: 위 → 각 랜드마크 머리 위 → 하늘 가운데
  const above = (item) => item.holder.position.clone().setY(item.height + 0.45);
  const startPoint = lookAt.clone().add(new THREE.Vector3(0, -0.4, sphere.radius * 0.6));
  const endPoint = lookAt.clone().add(new THREE.Vector3(0, 1.5, sphere.radius * 0.25));
  const outroAt = INTRO_S + n * STEP_S + 0.3;
  const total = outroAt + OUTRO_S;

  title.querySelector("b").textContent = `${chapter.name}의 색이 돌아왔어요!`;
  title.querySelector("span").textContent = items.map((item) => item.def.name).join(" · ");
  label.textContent = "";

  const clock = new THREE.Clock();
  const fogTint = new THREE.Color();
  let restoredCount = 0;
  let progress = 0;
  let lastItem = null;

  function frame() {
    if (finished) return;
    raf = requestAnimationFrame(frame);
    let dt = Math.min(clock.getDelta(), 0.05);
    let t = clock.elapsedTime;
    if (options.freezeAt !== undefined) { t = options.freezeAt; dt = 0.05; }

    // 미추 위치
    const step = Math.floor((t - INTRO_S) / STEP_S);
    let pos;
    if (t < INTRO_S) {
      const k = easeInOut(clamp01(t / INTRO_S));
      pos = startPoint.clone().lerp(lookAt.clone().setY(1.6), k);
      michu.scale.setScalar(0.2 + 0.8 * k);
    } else if (step < n) {
      const local = t - INTRO_S - step * STEP_S;
      const from = step === 0 ? lookAt.clone().setY(1.6) : above(items[step - 1]);
      const to = above(items[step]);
      const k = easeInOut(clamp01(local / FLY_S));
      pos = from.clone().lerp(to, k);
      pos.y += Math.sin(k * Math.PI) * 0.6;
      michu.scale.setScalar(1);
    } else {
      const k = easeInOut(clamp01((t - outroAt) / 1.2));
      pos = (lastItem ? above(lastItem) : lookAt).clone().lerp(endPoint, k);
      if (title.hidden && t >= outroAt) {
        title.hidden = false;
        label.textContent = "";
        sound?.play("ember");
      }
    }
    if (step >= 0 && step < n) lastItem = items[step];
    pos.y += Math.sin(t * 3) * 0.05;
    michu.position.copy(pos);
    michu.rotation.y = Math.sin(t * 0.9) * 0.5;

    // 빛이 닿을 차례가 지난 랜드마크는 (프레임이 끊겨도) 빠짐없이 색을 되찾습니다.
    items.forEach((item, i) => {
      const at = INTRO_S + i * STEP_S + FLY_S;
      if (item.restoredAt !== null || t < at) return;
      item.restoredAt = at;
      restoredCount += 1;
      spawnBurst(item);
      if (title.hidden) label.textContent = `✦ ${item.def.name}`;
      label.classList.remove("pop");
      void label.offsetWidth;
      label.classList.add("pop");
      sound?.play("blip");
    });
    // 색이 돌아오는 정도
    items.forEach((item) => {
      if (item.restoredAt !== null) item.color.value = easeInOut(clamp01((t - item.restoredAt) / 0.9));
    });
    const target = restoredCount / n;
    progress += (target - progress) * Math.min(1, dt * 2.5);
    groundColor.value = progress;
    hemi.intensity = 0.4 + progress * 1.4;
    sun.intensity = 0.3 + progress * 1.9;
    scene.fog.density = (0.75 - progress * 0.65) / camDistance;
    fogTint.copy(fogGrey).lerp(fogClear, progress);
    scene.fog.color.copy(fogTint);
    sky.style.opacity = String(progress);
    mist.forEach((sprite, i) => {
      sprite.material.opacity = 0.22 * (1 - progress);
      sprite.position.x += Math.sin(t * 0.3 + i) * sprite.userData.drift * dt;
    });

    // 빛 고리와 불꽃
    for (let b = bursts.length - 1; b >= 0; b -= 1) {
      const burst = bursts[b];
      burst.age += dt;
      const k = burst.age / 1.4;
      burst.ring.scale.setScalar(0.3 + k * 3.2);
      burst.ring.material.opacity = Math.max(0, 1 - k);
      const attr = burst.points.geometry.attributes.position;
      burst.velocities.forEach((v, idx) => {
        v.y -= 2.4 * dt;
        attr.array[idx * 3] += v.x * dt;
        attr.array[idx * 3 + 1] = Math.max(0.02, attr.array[idx * 3 + 1] + v.y * dt);
        attr.array[idx * 3 + 2] += v.z * dt;
      });
      attr.needsUpdate = true;
      burst.points.material.opacity = Math.max(0, 1 - k * 0.8);
      if (k >= 1.25) {
        scene.remove(burst.ring, burst.points);
        burst.ring.geometry.dispose(); burst.ring.material.dispose();
        burst.points.geometry.dispose(); burst.points.material.dispose();
        bursts.splice(b, 1);
      }
    }

    // 카메라: 천천히 돌며 조금씩 다가갑니다.
    const orbit = -0.35 + (t / total) * 0.7;
    const dist = camDistance * (1.12 - 0.12 * clamp01(t / total));
    const dir = camDir().applyAxisAngle(new THREE.Vector3(0, 1, 0), orbit);
    camera.position.copy(lookAt).addScaledVector(dir, dist);
    camera.lookAt(lookAt);

    renderer.render(scene, camera);
    if (t >= total && options.freezeAt === undefined) close();
  }
  raf = requestAnimationFrame(frame);
  return done;

  function close() {
    if (finished) return;
    finished = true;
    cancelAnimationFrame(raf);
    window.removeEventListener("resize", resize);
    sound?.duck(false);
    overlay.classList.add("leaving");
    setTimeout(() => {
      if (scene) {
        scene.traverse((object) => {
          object.geometry?.dispose?.();
          const materials = Array.isArray(object.material) ? object.material : object.material ? [object.material] : [];
          materials.forEach((material) => {
            Object.values(material).forEach((value) => value?.isTexture && value.dispose());
            material.dispose();
          });
        });
      }
      renderer.dispose();
      renderer.forceContextLoss();
      overlay.remove();
      finish();
    }, 350);
  }
}

window.IncheonRestoreCinematic = { play };
