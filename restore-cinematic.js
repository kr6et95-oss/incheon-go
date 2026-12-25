// INCHEON GO! — three.js 로 실시간으로 그리는 컷신 두 가지
//   · 여는 장면(playOpening): 바다와 섬, 공항, 다리, 항구, 도시가 어우러진 인천 전체를 작은 입체 지도로
//     보여 준 뒤, 서해에서 '망각의 안개'가 밀려와 도시의 색을 서쪽부터 지워 갑니다. 어둠 속에서
//     개항장 위로 미추의 등불이 켜지면, 등불 둘레만 동그랗게 색이 돌아와요(게임의 색 복원 원과 같은 모습).
//   · 색 복원 장면(play): 한 지역의 기억을 모두 되찾으면, 미추가 등불을 들고 날아가
//     그 지역 랜드마크를 하나씩 비추고, 빛이 닿은 건물부터 색이 돌아옵니다.
// 영상 파일 없이 그때그때 그리므로 데이터를 거의 쓰지 않습니다(여는 장면은 미추 모델 하나만 받음).
//
// 쓰는 법: window.IncheonRestoreCinematic.play("songdo") / .playOpening()
//          → 장면이 끝나면 resolve 되는 Promise
// WebGL 을 못 쓰거나, 움직임 줄이기 설정이면 바로 끝납니다(기존 이야기만 나옴).
import { facadeTexture, makeBridge, treeGeometry, makeVessel, addWake, rippleWater } from "./harbor-3d.js?v=20261215-w284";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const MAX_LANDMARKS = 6;          // 색 복원 장면에 올리는 랜드마크 수 (휴대폰 성능)
const LOAD_TIMEOUT_MS = 7000;     // 이 시간 안에 못 받은 모델은 빼고 시작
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
// 빛 번짐(블룸): 성능이 넉넉한 기기에서만, 게임이 뜬 뒤 조용히 미리 받아 둡니다.
let bloomModules = null;
const strongDevice = () => (navigator.hardwareConcurrency || 4) >= 6 && !(navigator.deviceMemory && navigator.deviceMemory < 4);
function preloadBloom() {
  if (bloomModules || !strongDevice()) return;
  Promise.all([
    import("three/addons/postprocessing/EffectComposer.js"),
    import("three/addons/postprocessing/RenderPass.js"),
    import("three/addons/postprocessing/UnrealBloomPass.js"),
    import("three/addons/postprocessing/OutputPass.js"),
  ]).then(([a, b, c, d]) => {
    bloomModules = { EffectComposer: a.EffectComposer, RenderPass: b.RenderPass, UnrealBloomPass: c.UnrealBloomPass, OutputPass: d.OutputPass };
  }).catch(() => {});
}
setTimeout(preloadBloom, 3000);

function withTimeout(promise, ms) {
  return Promise.race([promise, new Promise((resolve) => setTimeout(() => resolve(null), ms))]);
}

// ---------------------------------------------------------------------------
// 색 손잡이: 재질의 마지막 색을 회색 ↔ 원래 색으로 섞습니다.
//   uColor  0 = 회색, 1 = 원래 색
//   uSweep  이 x 좌표보다 서쪽은 회색 (안개가 서쪽 바다에서 밀려오는 모습). 아주 작은 값이면 꺼짐
//   uLampPos/uLampR  등불 둘레 반지름 안은 원래 색 (색 복원 원)
//   uRise   이 높이(y)보다 아래는 원래 색 (아래에서 위로 색이 차오르는 모습). 아주 작은 값이면 꺼짐
// ---------------------------------------------------------------------------
function makeColorUniforms(initial = 0) {
  return { uColor: { value: initial }, uSweep: { value: -1e4 }, uLampPos: { value: new THREE.Vector3() }, uLampR: { value: 0 }, uRise: { value: -1e4 } };
}
function addColorControl(root, uniforms = makeColorUniforms()) {
  root.traverse((object) => {
    if (!object.isMesh) return;
    const list = (Array.isArray(object.material) ? object.material : [object.material]).map((source) => {
      const material = source.clone(), prev = Object.hasOwn(source, "onBeforeCompile") ? source.onBeforeCompile : null, key = prev ? source.customProgramCacheKey() : "";
      material.onBeforeCompile = (shader, renderer) => {
        prev?.call(material, shader, renderer);   // 나뭇잎 재질처럼 제 셰이더가 있는 것은 그 위에 얹어요
        Object.assign(shader.uniforms, uniforms);
        shader.vertexShader = shader.vertexShader
          .replace("void main() {", "varying vec3 vRestoreWorld;\nvoid main() {")
          .replace("#include <project_vertex>", `#include <project_vertex>
  vec4 restoreW = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
  restoreW = instanceMatrix * restoreW;
  #endif
  vRestoreWorld = (modelMatrix * restoreW).xyz;`);
        shader.fragmentShader = shader.fragmentShader
          .replace("void main() {", "uniform float uColor;\nuniform float uSweep;\nuniform vec3 uLampPos;\nuniform float uLampR;\nuniform float uRise;\nvarying vec3 vRestoreWorld;\nvoid main() {")
          .replace("#include <dithering_fragment>", `#include <dithering_fragment>
  #ifdef USE_COLOR_ALPHA
  if (vColor.a < .992 && vColor.a > .86) { vec3 rq = floor(vRestoreWorld * 260.); if ((vColor.a - .866) / .12 < .05 + .9 * fract(sin(dot(rq, vec3(12.9898, 78.233, 37.719))) * 43758.5453)) discard; }   // 터 가장자리는 흩어져요
  gl_FragColor.a = opacity;
  #endif
  float restoreAmt = min(uColor, smoothstep(uSweep - 4.0, uSweep + 4.0, vRestoreWorld.x));
  if (uLampR > 0.0) restoreAmt = max(restoreAmt, 1.0 - smoothstep(uLampR * 0.55, uLampR, distance(vRestoreWorld.xz, uLampPos.xz)));
  restoreAmt = max(restoreAmt, 1.0 - smoothstep(uRise - 0.12, uRise + 0.12, vRestoreWorld.y));
  float restoreGrey = dot(gl_FragColor.rgb, vec3(0.299, 0.587, 0.114));
  gl_FragColor.rgb = mix(vec3(restoreGrey) * vec3(0.8, 0.85, 0.83), gl_FragColor.rgb, restoreAmt);`);
      };
      material.customProgramCacheKey = () => `incheon-restore-grey-v5|${key}`;
      return material;
    });
    object.material = list.length === 1 ? list[0] : list;
  });
  return uniforms.uColor;
}

// 나무 자리(extras.foliage)만 적힌 모형에는 지도와 같은 잎나무를 심어요
const LEAF_LOW = matchMedia("(pointer: coarse)").matches, leafModule = () => withTimeout(import("./walk-foliage.js?v=20261225-w365").catch((e) => { console.warn("복원 장면 나무", e); return null; }), 6000);
function plantLeaves(scene, Leaf) {
  const f = scene.userData.foliage; if (!Leaf || !f) return;
  const g = Leaf.makeMapFoliage(f, window.IncheonLeafU || { uNight: { value: 0 }, uSnow: { value: 0 }, uSea: { value: new THREE.Vector4(0, 0, 0, 0) } }, LEAF_LOW); g.userData.leaf?.((f.trees?.length || 0) < 160); scene.add(g);
}

// 모델을 바닥 가운데에 세우고, 높이 targetH(가로는 maxW 이하)에 맞춥니다.
// 터가 높이에 견주어 아주 넓은 모형(공원·포구·산성)은 가운데 core 만큼을 maxW 에 맞춰 크게 보여 주고, 가장자리는 화면 밖으로 흘려요(keep = 가운데로 삼을 최소 비율).
function fitModel(root, targetH, maxW, keep = 1) {
  const box = new THREE.Box3().setFromObject(root);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3()), wide = Math.max(size.x, size.z), core = Math.min(wide, Math.max(size.y * 4.5, wide * keep));
  if (core < wide * .98 && Math.abs(center.x) < size.x * .3 && Math.abs(center.z) < size.z * .3) center.x = center.z = 0;   // 넓은 터는 랜드마크 자리(원점)를 가운데로
  root.position.sub(center);
  root.position.y += size.y / 2;
  const holder = new THREE.Group();
  holder.add(root);
  const scale = Math.min(targetH / Math.max(size.y, 1e-6), maxW / Math.max(core, 1e-6));
  holder.scale.setScalar(scale);
  return { holder, height: size.y * scale, core: (core * scale) / 2 };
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
function radialFadeTexture(inner = 20) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d");
  const gradient = ctx.createRadialGradient(64, 64, inner, 64, 64, 64);
  gradient.addColorStop(0, "#fff");
  gradient.addColorStop(1, "#000");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(canvas);
}

function easeInOut(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
const clamp01 = (t) => Math.min(1, Math.max(0, t));
const phase = (t, start, length) => clamp01((t - start) / length);
const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

// ---------------------------------------------------------------------------
// 껍데기: 화면 덮개, 렌더러, 카메라, 불꽃, 안개 구름, 지명 표, 돌리기·닫기. 두 장면이 함께 씁니다.
// ---------------------------------------------------------------------------
// tapToSkip: 화면 어디를 눌러도 넘어갑니다(짧은 장면용).
function createShell({ ariaLabel, className = "", options = {}, tapToSkip = false }) {
  const overlay = document.createElement("div");
  overlay.className = `restore-cine ${className}`.trim();
  overlay.setAttribute("role", "dialog");
  overlay.setAttribute("aria-label", ariaLabel);
  overlay.innerHTML = `
    <div class="restore-cine-sky" aria-hidden="true"></div>
    <canvas></canvas>
    <div class="restore-cine-tags" aria-hidden="true"></div>
    <p class="restore-cine-label" aria-live="polite"></p>
    <div class="restore-cine-title" hidden><small></small><b></b><span></span></div>
    <button class="restore-cine-skip" type="button">건너뛰기 ▶▶</button>`;
  document.body.append(overlay);

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas: overlay.querySelector("canvas"), antialias: true, alpha: true, powerPreference: "high-performance" });
  } catch {
    overlay.remove();
    return null;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.setClearColor(0x000000, 0);
  const sound = window.IncheonSound;
  sound?.duck(true);

  const shell = {
    overlay, renderer, sound,
    label: overlay.querySelector(".restore-cine-label"),
    title: overlay.querySelector(".restore-cine-title"),
    sky: overlay.querySelector(".restore-cine-sky"),
    scene: new THREE.Scene(),
    camera: new THREE.PerspectiveCamera(40, 1, 0.05, 600),
    dot: softDotTexture(),
    finished: false,
    lookAt: new THREE.Vector3(),
    camDistance: 10,
    camDir: () => new THREE.Vector3(0, 0.6, 1).normalize(),
    focus: null,       // { point, amount 0~1, zoom } 이면 그곳으로 다가갑니다
    tagOpacity: 1,
  };
  let raf = 0;
  let finish;
  shell.done = new Promise((resolve) => { finish = resolve; });

  // ── 카메라: corners 가 모두 화면 안에 들어오는 가장 가까운 거리 ──
  let corners = [];
  const resize = () => {
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    const { camera } = shell;
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    let lo = 0.5, hi = 300;
    for (let k = 0; k < 26; k += 1) {
      const d = (lo + hi) / 2;
      camera.position.copy(shell.lookAt).addScaledVector(shell.camDir(), d);
      camera.lookAt(shell.lookAt);
      camera.updateMatrixWorld();
      const fits = corners.every((c) => { const p = c.clone().project(camera); return Math.abs(p.x) < 0.92 && Math.abs(p.y) < 0.8 && p.z < 1; });
      if (fits) hi = d; else lo = d;
    }
    shell.camDistance = hi;
    if (shell.composer) {
      shell.composer.setPixelRatio(renderer.getPixelRatio());
      shell.composer.setSize(window.innerWidth, window.innerHeight);
    }
  };
  // 빛 번짐 켜기. 미리 받아 둔 모듈이 없으면(약한 기기 등) false 를 돌려주고 그냥 그립니다.
  shell.enableBloom = ({ strength = 1, radius = 0.5, threshold = 0.5, background = 0x000000 } = {}) => {
    if (!bloomModules) return false;
    try {
      const { EffectComposer, RenderPass, UnrealBloomPass, OutputPass } = bloomModules;
      renderer.setClearColor(background, 1);
      const composer = new EffectComposer(renderer);
      composer.addPass(new RenderPass(shell.scene, shell.camera));
      composer.addPass(new UnrealBloomPass(new THREE.Vector2(window.innerWidth / 2, window.innerHeight / 2), strength, radius, threshold));
      composer.addPass(new OutputPass());
      shell.composer = composer;
      resize();
      return true;
    } catch {
      shell.composer = null;
      renderer.setClearColor(0x000000, 0);
      return false;
    }
  };
  shell.frame = (box, margin = 0) => {
    corners = [];
    for (const x of [box.min.x - margin, box.max.x + margin]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z - margin, box.max.z + margin]) corners.push(new THREE.Vector3(x, y, z));
    resize();
  };
  window.addEventListener("resize", resize);

  shell.close = () => {
    if (shell.finished) return;
    shell.finished = true;
    cancelAnimationFrame(raf);
    window.removeEventListener("resize", resize);
    sound?.duck(false);
    overlay.classList.add("leaving");
    setTimeout(() => {
      shell.scene.traverse((object) => {
        object.geometry?.dispose?.();
        const materials = Array.isArray(object.material) ? object.material : object.material ? [object.material] : [];
        materials.forEach((material) => {
          Object.values(material).forEach((value) => value?.isTexture && value.dispose());
          material.dispose();
        });
      });
      shell.composer?.dispose?.();
      shell.scene.environment?.dispose?.();
      renderer.dispose();
      renderer.forceContextLoss();
      overlay.remove();
      finish();
    }, 350);
  };
  overlay.querySelector(".restore-cine-skip").addEventListener("click", (event) => { event.stopPropagation(); shell.close(); });
  overlay.addEventListener("click", () => { if (tapToSkip || !shell.title.hidden) shell.close(); });

  // ── 불꽃(빛 고리 + 반짝이). scale 로 장면 크기에 맞춥니다 ──
  const bursts = [];
  const sparkColors = [new THREE.Color(0xc7ff58), new THREE.Color(0xffd36b), new THREE.Color(0xff8fb1), new THREE.Color(0x7fd6ff)];
  shell.spawnBurst = (center, height, { ring: withRing = true, scale = 1 } = {}) => {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.85, 1, 64),
      new THREE.MeshBasicMaterial({ color: 0xc7ff58, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.copy(center).setY(center.y + 0.03);
    ring.visible = withRing;
    const count = 90;
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);
    const velocities = [];
    for (let k = 0; k < count; k += 1) {
      positions.set([center.x, center.y + height * (0.3 + Math.random() * 0.7), center.z], k * 3);
      const c = sparkColors[k % sparkColors.length];
      colors.set([c.r, c.g, c.b], k * 3);
      const a = Math.random() * Math.PI * 2;
      const s = (0.6 + Math.random() * 1.4) * scale;
      velocities.push(new THREE.Vector3(Math.cos(a) * s, (1 + Math.random() * 2.2) * scale, Math.sin(a) * s));
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));
    const points = new THREE.Points(geometry, new THREE.PointsMaterial({ map: shell.dot, size: 0.13 * scale, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
    shell.scene.add(ring, points);
    bursts.push({ ring, points, velocities, age: 0, scale, floor: center.y + 0.02 });
  };
  function updateBursts(dt) {
    for (let b = bursts.length - 1; b >= 0; b -= 1) {
      const burst = bursts[b];
      burst.age += dt;
      const k = burst.age / 1.4;
      burst.ring.scale.setScalar((0.3 + k * 3.2) * burst.scale);
      burst.ring.material.opacity = Math.max(0, 1 - k);
      const attr = burst.points.geometry.attributes.position;
      burst.velocities.forEach((v, idx) => {
        v.y -= 2.4 * burst.scale * dt;
        attr.array[idx * 3] += v.x * dt;
        attr.array[idx * 3 + 1] = Math.max(burst.floor, attr.array[idx * 3 + 1] + v.y * dt);
        attr.array[idx * 3 + 2] += v.z * dt;
      });
      attr.needsUpdate = true;
      burst.points.material.opacity = Math.max(0, 1 - k * 0.8);
      if (k >= 1.25) {
        shell.scene.remove(burst.ring, burst.points);
        burst.ring.geometry.dispose(); burst.ring.material.dispose();
        burst.points.geometry.dispose(); burst.points.material.dispose();
        bursts.splice(b, 1);
      }
    }
  }

  // ── 지명 표: 3D 위치를 따라다니는 글자 ──
  const tags = [];
  const tagLayer = overlay.querySelector(".restore-cine-tags");
  shell.addTag = (text, position) => {
    const el = document.createElement("span");
    el.className = "restore-cine-tag";
    el.textContent = text;
    tagLayer.append(el);
    tags.push({ el, position });
  };
  function updateTags() {
    tags.forEach(({ el, position }) => {
      const p = position.clone().project(shell.camera);
      const visible = p.z < 1 && Math.abs(p.x) < 1.1 && Math.abs(p.y) < 1.1;
      el.style.opacity = visible ? String(shell.tagOpacity) : "0";
      el.style.transform = `translate(${((p.x + 1) / 2) * window.innerWidth}px, ${((1 - p.y) / 2) * window.innerHeight}px) translate(-50%, -100%)`;
    });
  }

  // ── 장면마다 update(t, dt) 만 정해 주면 됩니다. total 초가 지나면 저절로 닫혀요 ──
  // moveCamera: false 면 카메라는 update 안에서 직접 움직입니다.
  shell.run = (total, update, { moveCamera = true } = {}) => {
    const clock = new THREE.Clock();
    const { camera, scene } = shell;
    const frame = () => {
      if (shell.finished) return;
      raf = requestAnimationFrame(frame);
      let dt = Math.min(clock.getDelta(), 0.05);
      let t = clock.elapsedTime;
      if (options.freezeAt !== undefined) { t = options.freezeAt; dt = 0.05; }
      update(t, dt);
      updateBursts(dt);
      // 카메라: 천천히 돌며 조금씩 다가갑니다.
      if (moveCamera) {
        const orbit = -0.35 + (t / total) * 0.7;
        const amount = shell.focus?.amount || 0;
        const target = amount ? shell.lookAt.clone().lerp(shell.focus.point, amount) : shell.lookAt;
        const dist = shell.camDistance * (1.12 - 0.12 * clamp01(t / total)) * (1 - (shell.focus?.zoom ?? 0.62) * amount);
        camera.position.copy(target).addScaledVector(shell.camDir().applyAxisAngle(new THREE.Vector3(0, 1, 0), orbit), dist);
        camera.lookAt(target);
      }
      if (shell.composer) shell.composer.render(dt); else renderer.render(scene, camera);
      updateTags();
      if (t >= total && options.freezeAt === undefined) shell.close();
    };
    raf = requestAnimationFrame(frame);
  };
  shell.popLabel = (text) => {
    shell.label.textContent = text;
    shell.label.classList.remove("pop");
    void shell.label.offsetWidth;
    shell.label.classList.add("pop");
  };
  shell.showTitle = (small, big, sub) => {
    shell.title.querySelector("small").textContent = small;
    shell.title.querySelector("b").textContent = big;
    shell.title.querySelector("span").textContent = sub;
    shell.title.hidden = false;
    shell.label.textContent = "";
  };
  return shell;
}

// 미추 + 등불 빛. 모델을 못 받으면 빛 구슬로 대신합니다.
function buildMichu(shell, gltf, { height, glowScale, lampDistance, lampIntensity }) {
  const michu = new THREE.Group();
  if (gltf) michu.add(fitModel(gltf.scene, height, height * 1.1).holder);
  else michu.add(new THREE.Mesh(new THREE.SphereGeometry(height * 0.3, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffe08a })));
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xffd36b, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.9, fog: false }));
  glow.scale.setScalar(glowScale);
  glow.position.set(0, height * 0.55, height * 0.22);
  const lamp = new THREE.PointLight(0xffc96b, lampIntensity, lampDistance, 1.3);
  lamp.position.copy(glow.position);
  michu.add(glow, lamp);
  shell.scene.add(michu);
  return { michu, glow, lamp };
}

// ===========================================================================
// 색 복원 장면
// ===========================================================================
const INTRO_S = 1.4;   // 미추가 나타나는 시간
const STEP_S = 1.25;   // 랜드마크 하나를 비추는 시간
const FLY_S = 0.8;     //  └ 그중 날아가는 시간
const OUTRO_S = 3.4;   // 모두 밝아진 뒤 제목을 보여 주는 시간

// 지역 랜드마크 가운데 모델이 있는 것을 최대 MAX_LANDMARKS 개, 고르게 고릅니다.
function pickLandmarks(chapterId) {
  const all = (window.incheonGo?.landmarks || []).filter((l) => l.chapter === chapterId && l.model?.url);
  if (all.length <= MAX_LANDMARKS) return all;
  return Array.from({ length: MAX_LANDMARKS }, (_, i) => all[Math.round((i * (all.length - 1)) / (MAX_LANDMARKS - 1))]);
}

// options.freezeAt(초): 그 순간에서 멈춰 보여 줍니다 (화면 점검용).
async function play(chapterId, options = {}) {
  if (reducedMotion()) return;
  const chapter = (window.INCHEON_GO_WORLD?.chapters || []).find((c) => c.id === chapterId);
  const defs = pickLandmarks(chapterId);
  if (!chapter || defs.length === 0) return;
  const shell = createShell({ ariaLabel: `${chapter.name} 색 복원 장면`, options });
  if (!shell) return;
  const { scene, sky, title, sound } = shell;
  sound?.play("whoosh");
  shell.label.textContent = "기억을 모으는 중…";

  const [michuGltf, ...landmarkGltfs] = await Promise.all([
    withTimeout(loadGLB(MICHU_URL).catch(() => null), LOAD_TIMEOUT_MS),
    // 여럿을 작게 늘어놓는 장면이라 아주 큰 모형은 지도용 가벼운 모형(model.map)으로 받아요 (센트럴파크 원래 모형은 꼭짓점 100만 개가 넘어요)
    ...defs.map((def) => withTimeout((def.model.map ? loadGLB(def.model.map).catch(() => loadGLB(def.model.url)) : loadGLB(def.model.url)).catch(() => null), LOAD_TIMEOUT_MS)),
  ]);
  shell.label.textContent = "";
  if (shell.finished) return shell.done;
  const loaded = defs.map((def, i) => ({ def, gltf: landmarkGltfs[i] })).filter((x) => x.gltf);
  if (loaded.length === 0) { shell.close(); return shell.done; }
  const Leaf = loaded.some((x) => x.gltf.scene.userData.foliage) ? await leafModule() : null; if (shell.finished) return shell.done;

  scene.fog = new THREE.FogExp2(0x8d9894, 0.1);
  const hemi = new THREE.HemisphereLight(0xfff6e0, 0x3a4a44, 0.4);
  const sun = new THREE.DirectionalLight(0xffe2b8, 0.3);
  sun.position.set(-3, 6, 4);
  scene.add(hemi, sun);

  // 휴대폰처럼 세로로 긴 화면은 앞뒤로 지그재그, 가로 화면은 둥글게 늘어놓습니다.
  const n = loaded.length;
  const portrait = window.innerWidth / window.innerHeight < 1;
  const spots = loaded.map((_, i) => {
    if (portrait) return new THREE.Vector3(n === 1 ? 0 : (i % 2 ? 0.7 : -0.7), 0, (n - 1) * 0.6 - i * 1.2);
    const a = n === 1 ? 0 : -0.95 + (1.9 * i) / (n - 1);
    const r = 2.2 + n * 0.3;
    return new THREE.Vector3(r * Math.sin(a), 0, -r * Math.cos(a) + r * 0.7);
  });
  const items = loaded.map(({ def, gltf }, i) => {
    (def.model.removeNodes || []).forEach((name) => gltf.scene.getObjectByName(name)?.removeFromParent());
    plantLeaves(gltf.scene, Leaf); const color = addColorControl(gltf.scene);
    const { holder, height } = fitModel(gltf.scene, 1.55, portrait ? 1.3 : 1.7, .8);
    holder.position.copy(spots[i]);
    holder.rotation.y = portrait ? (i % 2 ? -0.5 : 0.5) : -spots[i].x * 0.18;
    scene.add(holder);
    return { def, holder, height, color, restoredAt: null };
  });

  // 바닥: 회색에서 초록빛으로, 가장자리는 하늘로 부드럽게 사라지게
  const bounds = new THREE.Box3();
  items.forEach((item) => bounds.expandByObject(item.holder));
  const sphere = bounds.getBoundingSphere(new THREE.Sphere());
  const ground = new THREE.Mesh(
    new THREE.CircleGeometry(sphere.radius * 2.6, 64),
    new THREE.MeshStandardMaterial({ color: 0x2f6a55, roughness: 0.95, transparent: true, alphaMap: radialFadeTexture(), depthWrite: false })
  );
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(sphere.center.x, -0.01, sphere.center.z);
  const groundColor = addColorControl(ground);
  scene.add(ground);

  const { michu } = buildMichu(shell, michuGltf, { height: 0.55, glowScale: 0.9, lampDistance: 4.5, lampIntensity: 7 });

  // 안개 구름: 색이 돌아올수록 걷힙니다.
  const mist = Array.from({ length: 14 }, (_, i) => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xb9c2be, transparent: true, depthWrite: false, opacity: 0.22 }));
    const angle = (i / 14) * Math.PI * 2;
    const r = sphere.radius * (0.5 + (i % 3) * 0.35);
    sprite.position.set(sphere.center.x + Math.cos(angle) * r, 0.5 + (i % 4) * 0.35, sphere.center.z + Math.sin(angle) * r);
    sprite.scale.setScalar(2.6 + (i % 3));
    sprite.userData.drift = 0.15 + (i % 5) * 0.04;
    scene.add(sprite);
    return sprite;
  });

  shell.lookAt.copy(sphere.center).setY(0.7);
  shell.camDir = () => new THREE.Vector3(0, portrait ? 0.95 : 0.6, 1).normalize();
  shell.frame(new THREE.Box3(new THREE.Vector3(bounds.min.x, 0, bounds.min.z), new THREE.Vector3(bounds.max.x, bounds.max.y + 0.9, bounds.max.z)), 0.3);

  const fogGrey = new THREE.Color(0x8d9894);
  const fogClear = new THREE.Color(0x35506a);
  const above = (item) => item.holder.position.clone().setY(item.height + 0.45);
  const startPoint = shell.lookAt.clone().add(new THREE.Vector3(0, -0.4, sphere.radius * 0.6));
  const endPoint = shell.lookAt.clone().add(new THREE.Vector3(0, 1.5, sphere.radius * 0.25));
  const outroAt = INTRO_S + n * STEP_S + 0.3;
  const total = outroAt + OUTRO_S;
  let restoredCount = 0;
  let progress = 0;
  let lastItem = null;

  shell.run(total, (t, dt) => {
    // 미추 위치: 위 → 각 랜드마크 머리 위 → 하늘 가운데
    const step = Math.floor((t - INTRO_S) / STEP_S);
    let pos;
    if (t < INTRO_S) {
      const k = easeInOut(clamp01(t / INTRO_S));
      pos = startPoint.clone().lerp(shell.lookAt.clone().setY(1.6), k);
      michu.scale.setScalar(0.2 + 0.8 * k);
    } else if (step < n) {
      const local = t - INTRO_S - step * STEP_S;
      const from = step === 0 ? shell.lookAt.clone().setY(1.6) : above(items[step - 1]);
      const k = easeInOut(clamp01(local / FLY_S));
      pos = from.clone().lerp(above(items[step]), k);
      pos.y += Math.sin(k * Math.PI) * 0.6;
      michu.scale.setScalar(1);
    } else {
      const k = easeInOut(clamp01((t - outroAt) / 1.2));
      pos = (lastItem ? above(lastItem) : shell.lookAt).clone().lerp(endPoint, k);
      if (title.hidden && t >= outroAt) {
        shell.showTitle("COLOR RESTORED", `${chapter.name}의 색이 돌아왔어요!`, items.map((item) => item.def.name).join(" · "));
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
      shell.spawnBurst(item.holder.position, item.height);
      if (title.hidden) shell.popLabel(`✦ ${item.def.name}`);
      sound?.play("blip");
    });
    items.forEach((item) => {
      if (item.restoredAt !== null) item.color.value = easeInOut(clamp01((t - item.restoredAt) / 0.9));
    });
    progress += (restoredCount / n - progress) * Math.min(1, dt * 2.5);
    groundColor.value = progress;
    hemi.intensity = 0.4 + progress * 1.4;
    sun.intensity = 0.3 + progress * 1.9;
    scene.fog.density = (0.75 - progress * 0.65) / shell.camDistance;
    scene.fog.color.copy(fogGrey).lerp(fogClear, progress);
    sky.style.opacity = String(progress);
    mist.forEach((sprite, i) => {
      sprite.material.opacity = 0.22 * (1 - progress);
      sprite.position.x += Math.sin(t * 0.3 + i) * sprite.userData.drift * dt;
    });
  });
  return shell.done;
}

// ===========================================================================
// 여는 장면: 인천 전체를 담은 작은 입체 지도
// 단위: 1 = 1 km. x = 동쪽, z = 남쪽, y = 위. 산·건물 높이는 보기 좋게 과장했습니다.
// 해안선은 실제 지도를 단순하게 따라 그린 것이라 정확한 경계는 아니에요.
// ===========================================================================
const LNG0 = 126.55, LAT0 = 37.55;
const KM_PER_LNG = 88.2, KM_PER_LAT = 111.0;
const toXY = ([lng, lat]) => [(lng - LNG0) * KM_PER_LNG, (lat - LAT0) * KM_PER_LAT];       // 지도 평면(북쪽 = +y)
const toWorld = (lng, lat, y = 0) => new THREE.Vector3((lng - LNG0) * KM_PER_LNG, y, -(lat - LAT0) * KM_PER_LAT);
const LAND_TOP = 0.3;

const LANDS = {
  // 인천 내륙(서구·계양·부평·중구·미추홀·남동·연수)과 그 너머
  mainland: [[126.585, 37.84], [126.575, 37.75], [126.59, 37.68], [126.60, 37.61], [126.615, 37.57], [126.61, 37.53], [126.62, 37.495], [126.61, 37.475], [126.618, 37.455], [126.635, 37.44], [126.65, 37.415], [126.70, 37.40], [126.74, 37.36], [126.80, 37.33], [126.90, 37.25], [127.20, 37.25], [127.20, 37.84]],
  // 한강 하구 건너 북쪽 땅
  north: [[126.05, 37.86], [126.30, 37.84], [126.45, 37.85], [126.60, 37.86], [127.20, 37.86], [127.20, 38.30], [126.05, 38.30]],
  ganghwa: [[126.38, 37.78], [126.45, 37.80], [126.52, 37.775], [126.545, 37.72], [126.535, 37.66], [126.52, 37.61], [126.47, 37.595], [126.41, 37.60], [126.37, 37.64], [126.36, 37.70]],
  seokmo: [[126.29, 37.69], [126.33, 37.72], [126.355, 37.68], [126.33, 37.64], [126.30, 37.65]],
  gyodong: [[126.24, 37.785], [126.30, 37.80], [126.32, 37.77], [126.27, 37.75]],
  yeongjong: [[126.37, 37.47], [126.40, 37.50], [126.45, 37.52], [126.52, 37.53], [126.57, 37.52], [126.60, 37.49], [126.59, 37.46], [126.56, 37.43], [126.50, 37.42], [126.44, 37.42], [126.40, 37.43], [126.36, 37.445]],
  muui: [[126.40, 37.405], [126.43, 37.41], [126.44, 37.38], [126.41, 37.37]],
  songdo: [[126.612, 37.41], [126.64, 37.42], [126.68, 37.40], [126.67, 37.355], [126.63, 37.35], [126.60, 37.38]],
  wolmi: [[126.592, 37.469], [126.603, 37.473], [126.606, 37.462], [126.595, 37.459]],
  palmi: [[126.508, 37.363], [126.517, 37.364], [126.518, 37.356], [126.509, 37.355]],
};
const MOUNTAINS = [
  [126.435, 37.615, 1.8, 1.8], // 마니산
  [126.445, 37.75, 1.2, 1.5],  // 고려산
  [126.38, 37.70, 0.9, 1.3],   // 강화 서쪽 산줄기
  [126.705, 37.548, 1.5, 1.6], // 계양산
  [126.67, 37.438, 0.8, 1.0],  // 문학산
  [126.53, 37.48, 0.9, 1.2],   // 영종 백운산
  [126.40, 37.39, 0.7, 0.9],   // 무의도 호룡곡산
  [126.32, 37.68, 0.8, 1.0],   // 석모도 해명산
];
// 도시 구역: [경도, 위도, 반지름 km, 건물 수, 최저 높이, 최고 높이, 고층(가는 탑)?]
const CITY_ZONES = [
  [126.625, 37.472, 1.7, 130, 0.12, 0.4, false],  // 중구 · 개항장
  [126.675, 37.462, 2.6, 190, 0.18, 0.6, false],  // 미추홀
  [126.722, 37.492, 3.0, 240, 0.2, 0.8, false],   // 부평
  [126.735, 37.443, 2.6, 170, 0.18, 0.6, false],  // 남동 · 연수
  [126.69, 37.545, 2.8, 170, 0.18, 0.7, false],   // 서구 · 계양
  [126.66, 37.595, 2.0, 70, 0.15, 0.5, false],    // 검단
  [126.64, 37.535, 1.4, 80, 0.6, 1.4, true],      // 청라
  [126.645, 37.385, 2.2, 150, 0.7, 2.4, true],    // 송도
  [126.495, 37.495, 1.2, 60, 0.1, 0.3, false],    // 영종 운서
  [126.53, 37.445, 1.0, 40, 0.15, 0.45, true],    // 영종 하늘도시
  [126.49, 37.745, 1.1, 60, 0.08, 0.22, false],   // 강화읍
  [126.46, 37.68, 5.0, 60, 0.06, 0.16, false],    // 강화 마을
];
const PALETTE = [0xf6ead8, 0xffd6a5, 0xffadad, 0xa0c4ff, 0xbdb2ff, 0xcaffbf, 0xfdffb6, 0x9bf6ff, 0xffffff, 0xffc8dd];
const TAGS = [["강화", 126.45, 37.705], ["영종 · 공항", 126.47, 37.47], ["송도", 126.645, 37.385], ["개항장", 126.622, 37.472], ["부평", 126.722, 37.493]];
const LAMP_SPOT = [126.622, 37.472]; // 미추의 등불이 켜지는 곳: 개항장
const OPEN = { fogIn: 3.0, fogLen: 3.6, dark: 6.8, lampOn: 7.8, title: 9.8, end: 13 };

function seeded(seed) {
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function insidePolygon([x, y], polygon) {
  let inside = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const [xi, yi] = polygon[i]; const [xj, yj] = polygon[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

function buildIncheon(scene, uniforms, opening) {
  const root = new THREE.Group();
  const flat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.9, flatShading: true, ...extra });
  const landXY = Object.values(LANDS).map((poly) => poly.map(toXY));

  // 바다: 가장자리는 하늘로 부드럽게
  const sea = new THREE.Mesh(new THREE.CircleGeometry(110, 72), new THREE.MeshStandardMaterial({ color: 0x3f9fd0, roughness: 0.35, metalness: 0.1, transparent: true, alphaMap: radialFadeTexture(40), depthWrite: false }));
  sea.rotation.x = -Math.PI / 2;
  sea.position.set(0, 0, 0);
  root.add(sea);

  // 갯벌: 해안선 바깥으로 넓게 깔린 갈색 띠 (인천 바다의 큰 특징)
  landXY.forEach((poly) => {
    const shape = new THREE.Shape(poly.map(([x, y]) => new THREE.Vector2(x, y)));
    const geometry = new THREE.ExtrudeGeometry(shape, { depth: 0.02, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.9, bevelSegments: 1 });
    geometry.rotateX(-Math.PI / 2);
    const flat = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({ color: 0xc9b083, roughness: 1 }));
    flat.position.y = -0.03;
    root.add(flat);
  });

  // 땅: 해안선을 따라 그린 판을 살짝 두껍게
  landXY.forEach((poly) => {
    const shape = new THREE.Shape(poly.map(([x, y]) => new THREE.Vector2(x, y)));
    const geometry = new THREE.ExtrudeGeometry(shape, { depth: 0.22, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.18, bevelSegments: 1 });
    geometry.rotateX(-Math.PI / 2);
    const land = new THREE.Mesh(geometry, flat(0x9fd58a));
    land.position.y = -0.02;
    root.add(land);
  });

  // 산
  MOUNTAINS.forEach(([lng, lat, h, r]) => {
    [[0, 0, 1], [r * 0.6, r * 0.3, 0.7], [-r * 0.5, -r * 0.4, 0.6]].forEach(([dx, dz, k]) => {
      const cone = new THREE.Mesh(new THREE.SphereGeometry(r*k, 12, 6, 0, Math.PI*2, 0, Math.PI/2).scale(1,h/r,1), flat(0x5f9f58));
      cone.position.copy(toWorld(lng, lat, LAND_TOP - .01)).add(new THREE.Vector3(dx, 0, dz));
      root.add(cone);
    });
  });

  // 도시: 구역마다 땅 위에만 건물을 세웁니다 (한 번에 그리는 InstancedMesh)
  const random = seeded(20261204);
  const boxes = [];
  CITY_ZONES.forEach(([lng, lat, radius, count, hMin, hMax, tower]) => {
    const [cx, cy] = toXY([lng, lat]);
    let placed = 0;
    for (let tries = 0; placed < count && tries < count * 6; tries += 1) {
      const a = random() * Math.PI * 2;
      const d = Math.sqrt(random()) * radius;
      const x = cx + Math.cos(a) * d;
      const y = cy + Math.sin(a) * d;
      if (!landXY.some((poly) => insidePolygon([x, y], poly))) continue;
      const near = 1 - d / radius;
      const h = hMin + (hMax - hMin) * (tower ? 0.4 + 0.6 * random() * (0.5 + near) : random() * (0.6 + near * 0.6));
      const w = tower ? 0.12 + random() * 0.08 : 0.14 + random() * 0.16;
      boxes.push({ x, z: -y, h, w, d: tower ? w : 0.14 + random() * 0.16, rot: random() * 0.5, color: PALETTE[Math.floor(random() * PALETTE.length)] });
      placed += 1;
    }
  });
  const boxGeometry = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
  const city = new THREE.InstancedMesh(boxGeometry, flat(0xffffff, { roughness: 0.7, map:facadeTexture(boxGeometry) }), boxes.length);
  const m = new THREE.Matrix4(); const q = new THREE.Quaternion(); const color = new THREE.Color();
  boxes.forEach((b, i) => {
    q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), b.rot);
    m.compose(new THREE.Vector3(b.x, LAND_TOP, b.z), q, new THREE.Vector3(b.w, b.h, b.d));
    city.setMatrixAt(i, m);
    city.setColorAt(i, color.setHex(b.color));
  });
  root.add(city);

  // 나무숲: 도시가 아닌 땅에 작은 나무를 흩뿌립니다.
  const trees = [];
  for (let tries = 0; trees.length < 520 && tries < 6000; tries += 1) {
    const x = -24 + random() * 48;
    const y = -24 + random() * 52;
    if (!landXY.some((poly) => insidePolygon([x, y], poly))) continue;
    if (boxes.some((b) => Math.abs(b.x - x) < 0.5 && Math.abs(-b.z - y) < 0.5)) continue;
    trees.push({ x, z: -y, s: 0.12 + random() * 0.16, c: [0x4f9a4c, 0x5fae55, 0x3f8a48, 0x76b85a][Math.floor(random() * 4)] });
  }
  const forest = new THREE.InstancedMesh(treeGeometry(), flat(0xffffff, {vertexColors:true}), trees.length);
  const shadows = new THREE.InstancedMesh(new THREE.PlaneGeometry(2.7,2).rotateX(-Math.PI/2),
    new THREE.MeshBasicMaterial({color:0x314526,transparent:true,opacity:.42,alphaMap:radialFadeTexture(14),depthWrite:false}),trees.length);
  trees.forEach((tr, i) => {
    m.compose(new THREE.Vector3(tr.x, LAND_TOP, tr.z), new THREE.Quaternion(), new THREE.Vector3(tr.s, tr.s, tr.s));
    forest.setMatrixAt(i, m);
    m.setPosition(tr.x+.37*tr.s, .283, tr.z-.23*tr.s);
    shadows.setMatrixAt(i,m);
    forest.setColorAt(i, color.setHex(tr.c));
  });
  root.add(forest,shadows);

  // 공항 활주로와 여객터미널
  [[126.425, 37.465], [126.437, 37.463], [126.449, 37.461]].forEach(([lng, lat]) => {
    const runway = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.02, 3.6), flat(0x5b6168));
    runway.position.copy(toWorld(lng, lat, LAND_TOP + 0.01));
    runway.rotation.y = 0.45;
    root.add(runway);
  });
  const terminal = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.12, 0.35), flat(0xf2f4f7));
  terminal.position.copy(toWorld(126.462, 37.452, LAND_TOP + 0.06));
  terminal.rotation.y = 0.45;
  root.add(terminal);

  // 다리: 인천대교(송도 ↔ 영종), 영종대교(영종 ↔ 서구)
  function bridge(a, b, pylonAt, pylonH) {
    const p1 = toWorld(a[0], a[1], 0.28); const p2 = toWorld(b[0], b[1], 0.28);
    const length = p1.distanceTo(p2);
    const deck = new THREE.Mesh(new THREE.BoxGeometry(length, 0.05, 0.09), flat(0xeeeeee));
    deck.position.copy(p1).add(p2).multiplyScalar(0.5);
    deck.rotation.y = -Math.atan2(p2.z - p1.z, p2.x - p1.x);
    root.add(deck);
    pylonAt.forEach((k) => {
      const pylon = new THREE.Mesh(new THREE.BoxGeometry(0.06, pylonH, 0.06), flat(0xfafafa));
      pylon.position.copy(p1.clone().lerp(p2, k)).setY(0.28 + pylonH / 2);
      root.add(pylon);
    });
  }
  if (!opening) bridge([126.612, 37.398], [126.54, 37.426], [0.42, 0.5], 0.75);
  bridge([126.588, 37.508], [126.622, 37.548], [0.5], 0.4);

  // 팔미도 등대와 돌아가는 불빛
  const lighthouse = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.4, 10), flat(0xffffff));
  lighthouse.position.copy(toWorld(126.513, 37.36, LAND_TOP + 0.2));
  root.add(lighthouse);
  const beamPivot = new THREE.Group();
  beamPivot.position.copy(toWorld(126.513, 37.36, LAND_TOP + 0.38));
  const beam = new THREE.Mesh(new THREE.ConeGeometry(0.5, 5, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff1a8, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
  beam.rotation.z = Math.PI / 2;
  beam.position.x = 2.5;
  beamPivot.add(beam);
  root.add(beamPivot);

  // 배: 바닷길을 따라 오가요
  const lanes = [
    [[126.595, 37.452], [126.50, 37.395]], [[126.60, 37.442], [126.555, 37.405]], [[126.55, 37.385], [126.40, 37.32]],
    [[126.33, 37.56], [126.29, 37.44]], [[126.42, 37.585], [126.33, 37.555]], [[126.585, 37.43], [126.47, 37.34]],
  ];
  const tide = {value:0}, strength = {value:1};
  const west = toWorld(126.54,37.426,0), east = toWorld(126.612,37.398,0);
  const span = east.clone().sub(west).normalize();
  const outward = new THREE.Vector3(-span.z,0,span.x);
  const route = (x,z) => west.clone().lerp(east,.54).addScaledVector(span,x).addScaledVector(outward,z);
  const nearby = opening ? [
    [route(-.35,1.15), route(2.1,1.15), 1.08, .14],
    [route(1.26,-1.12), route(-1.6,-1.12), 1.12, .083],
    [route(-1.18,.45), route(-2.65,.45), .48, .11],
  ] : [];
  const ships = lanes.map(([start,end], i) => {
    const ship = new THREE.Group();
    const vessel = makeVessel(["ferry","cargo","tug"][i%3]);
    const [a,b,size,speed] = nearby[i] || [toWorld(...start,0),toWorld(...end,0),.49,.05+(i%3)*.015];
    ship.scale.setScalar(size);
    ship.add(vessel);
    root.add(ship);
    return { ship, vessel, a, b, offset: nearby[i] ? 0 : i*.37, speed };
  });

  // 비행기: 공항에서 떠올라 바다 위를 크게 돌아요
  const plane = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.08, 0.08), flat(0xffffff));
  const wing = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.02, 0.7), flat(0xdfe7ef));
  const tail = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.16, 0.02), flat(0x3a86ff));
  tail.position.set(-0.26, 0.09, 0);
  plane.add(body, wing, tail);
  root.add(plane);
  const planeCenter = toWorld(126.40, 37.46, 0);

  addColorControl(root, uniforms);
  if (opening) {
    rippleWater(sea.material, tide, west, span);
    for (let i=0;i<nearby.length;i++) addWake(ships[i].ship,tide,strength);
  }
  scene.add(root);

  // speed: 1 = 평소, 0 = 멈춤 (안개가 덮으면 도시가 멈춥니다)
  let shipClock = 0;
  let planeAngle = -0.6;
  return {
    beam,
    update(t, dt, speed) {
      shipClock += dt * speed;
      tide.value = opening ? Math.min(t,3) + (1-Math.exp(-Math.max(0,t-3)*.66))/.66 : shipClock;
      strength.value = speed;
      ships.forEach((s,i) => {
        s.vessel.rotation.x = .029*Math.sin(tide.value*2.7+i);
        s.vessel.rotation.z = .009*Math.sin(tide.value*3+i);
        const k = (tide.value * s.speed + s.offset) % 2;
        const forward = k < 1;
        const p = forward ? k : 2 - k;
        s.ship.position.copy(s.a).lerp(s.b, p);
        s.ship.rotation.y = -Math.atan2(s.b.z - s.a.z, s.b.x - s.a.x) + (forward ? 0 : Math.PI);
      });
      planeAngle += dt * 0.22 * speed;
      const r = 7;
      plane.position.set(planeCenter.x + Math.cos(planeAngle) * r, 1.6 + Math.sin(planeAngle * 2) * 0.3, planeCenter.z + Math.sin(planeAngle) * r);
      plane.rotation.set(0, -planeAngle - Math.PI / 2, -0.35);
      beamPivot.rotation.y += dt * 1.6 * speed;
    },
  };
}

// 여는 장면과 마지막 장면이 함께 쓰는 인천 무대: 지도·빛·미추·안개·지명·카메라
async function setupIncheon(shell, { startColor }) {
  const michuGltf = await withTimeout(loadGLB(MICHU_URL).catch(() => null), LOAD_TIMEOUT_MS);
  shell.label.textContent = "";
  if (shell.finished) return null;
  const { scene } = shell;
  const portrait = window.innerWidth / window.innerHeight < 1;
  const uniforms = makeColorUniforms(startColor);
  const world = buildIncheon(scene, uniforms, shell.overlay.classList.contains("first-light"));
  scene.fog = new THREE.FogExp2(0xcfe6f2, 0.01);
  const hemi = new THREE.HemisphereLight(0xfff6e0, 0x5a7a66, 1.8);
  const sun = new THREE.DirectionalLight(0xffe7c4, 2.2);
  sun.position.set(-20, 40, 15);
  scene.add(hemi, sun);

  const lampSpot = toWorld(LAMP_SPOT[0], LAMP_SPOT[1], LAND_TOP + 1.3);
  uniforms.uLampPos.value.copy(lampSpot);
  const { michu, glow, lamp } = buildMichu(shell, michuGltf, { height: 1.5, glowScale: 3, lampDistance: 8, lampIntensity: 0 });
  michu.position.copy(lampSpot);

  // 안개 구름
  const random = seeded(7);
  const mist = Array.from({ length: 22 }, () => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xc4ccc9, transparent: true, depthWrite: false, opacity: 0 }));
    sprite.position.set(-24 + random() * 46, 1 + random() * 2.5, -26 + random() * 50);
    sprite.scale.setScalar(9 + random() * 8);
    scene.add(sprite);
    return sprite;
  });

  TAGS.forEach(([name, lng, lat]) => shell.addTag(name, toWorld(lng, lat, LAND_TOP + 0.9)));

  // 카메라: 강화도부터 송도까지 인천 전체가 화면에 들어오게. 세로 화면은 양옆을 조금 잘라 내고 더 가까이.
  shell.lookAt.copy(toWorld(portrait ? 126.57 : 126.55, portrait ? 37.54 : 37.555, 0));
  shell.camDir = () => new THREE.Vector3(0, portrait ? 0.72 : 0.62, 1).normalize();
  shell.frame(portrait
    ? new THREE.Box3(toWorld(126.42, 37.76, 0), toWorld(126.73, 37.37, 1.5))
    : new THREE.Box3(toWorld(126.32, 37.78, 0), toWorld(126.76, 37.36, 1.5)));
  // 미추가 화면 가운데보다 조금 아래에 오도록, 미추 머리 위를 바라봅니다(제목과 겹치지 않게).
  shell.focus = { point: lampSpot.clone().setY(lampSpot.y + 0.9), amount: 0, zoom: 0.8 };

  return {
    uniforms, world, hemi, sun, michu, glow, lamp, lampSpot, mist,
    fogDay: new THREE.Color(0xcfe6f2), fogNight: new THREE.Color(0x2b3434),
    mistDay: new THREE.Color(0xc4ccc9), mistNight: new THREE.Color(0x3c4646),
  };
}

function makeSay(shell) {
  let last = "";
  return (text) => { if (text !== last) { last = text; shell.popLabel(text); } };
}

// ---------------------------------------------------------------------------
// 여는 장면: 맑은 인천 → 서해에서 밀려오는 안개 → 어둠 속 개항장 위 미추의 등불 → 제목
// ---------------------------------------------------------------------------
// 첫 장면의 다리 케이블, 햇살에 반짝이는 수면, 등불에서 피어오르는 불씨.
function openingDetails(shell, lampSpot) {
  const { scene, dot } = shell;
  const west = toWorld(126.54, 37.426, 0.31), east = toWorld(126.612, 37.398, 0.31);
  const bridge = west.clone().lerp(east, 0.54);
  const wires = [];
  for (const pivot of [0.5, 0.58]) {
    for (let i = 1; i <= 7; i++) for (const side of [-1, 1]) {
      const top = west.clone().lerp(east, pivot);
      top.y += 0.42 + i * 0.04;
      const inner = (pivot === 0.5) === (side === 1);
      wires.push(top, west.clone().lerp(east, pivot + side * i * (inner ? 0.0055 : 0.022)));
    }
  }
  const cables = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(wires),
    new THREE.LineBasicMaterial({ color: 0xfff8eb, transparent: true, opacity: 0.85 }));
  // 교각은 한 번에 그리고, 다리 양쪽에 작은 주행등을 서로 반대 방향으로 흘려요.
  const supports = makeBridge(west,east);
  const pos = new THREE.Vector3();
  scene.add(cables, supports);
  const rand = seeded(735);
  const specks = (count, size, color) => {
    const geo = new THREE.BufferGeometry();
    const attr = new THREE.BufferAttribute(new Float32Array(count * 3), 3);
    geo.setAttribute("position", attr);
    const points = new THREE.Points(geo, new THREE.PointsMaterial({
      size, color, map: dot, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending,
    }));
    points.frustumCulled = false;
    scene.add(points);
    return { points, attr };
  };
  const traffic = specks(20, 0.051, 0xffdf93);
  const fire = specks(94, 0.066, 0xffc55c);
  fire.points.position.copy(lampSpot);
  const dust = Array.from({length:fire.attr.count}, () => [rand() * 6.28, rand(), 0.14 + rand() * 0.16, 0.55 + rand() * 2.4]);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.978, 1, 96), new THREE.MeshBasicMaterial({
    color: 0xffcb60, transparent: true, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite:false,
  }));
  ring.rotation.x = -Math.PI / 2;
  ring.position.copy(lampSpot).setY(LAND_TOP + 0.06);
  scene.add(ring);
  return { bridge, update(t, fog, lit) {
    cables.material.opacity = 0.85 * (1 - fog);
    supports.material.color.setHex(0xffffff).multiplyScalar(1 - 0.88 * fog);
    traffic.points.visible = fog < 0.85;
    traffic.points.material.opacity = 1 - fog;
    if (traffic.points.visible) {
      for (let i = 0; i < 20; i++) {
        const k = (i * 0.618 + t * 0.06) % 1;
        pos.lerpVectors(west, east, i % 2 ? k : 1 - k);
        traffic.attr.setXYZ(i, pos.x, 0.322, pos.z + (i % 2 ? 0.021 : -0.021));
      }
      traffic.attr.needsUpdate = true;
    }
    fire.points.visible = ring.visible = lit > 0;
    if (!lit) return;
    const pulse = phase(t, OPEN.lampOn, 2.9);
    ring.scale.setScalar(0.1 + pulse * 4.5);
    ring.material.opacity = Math.sin(pulse * Math.PI) * 0.75;
    fire.points.material.opacity = lit * 0.95;
    dust.forEach(([angle, start, speed, r], i) => {
      const life = (start + t * speed) % 1;
      const a = angle + life * 1.8;
      const radius = r * (0.24 + life) * lit;
      fire.attr.setXYZ(i, Math.cos(a) * radius, -0.7 + life * 4.7, Math.sin(a) * radius);
    });
    fire.attr.needsUpdate = true;
  }};
}

async function playOpening(options = {}) {
  if (reducedMotion() && !options.preview) return false;
  const shell = createShell({ ariaLabel: "INCHEON GO! 여는 장면", className: "opening first-light", options });
  if (!shell) return false;
  const { scene, sky, title, sound, camera, overlay } = shell;
  const skip = overlay.querySelector(".restore-cine-skip");
  skip.textContent = "건너뛰기  ›";
  skip.focus({ preventScroll: true });
  const onKey = (e) => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); shell.close(); }
    if (e.key === "Tab") { e.preventDefault(); skip.focus(); }
  };
  overlay.addEventListener("keydown", onKey);
  const progress = document.createElement("div");
  progress.className = "opening-progress";
  overlay.append(progress);
  shell.label.textContent = "인천항에 다가가는 중…";
  try {
    const stage = await Promise.race([setupIncheon(shell, { startColor: 1 }), shell.done]);
    if (!stage) return false;
    const { uniforms, world, hemi, sun, michu, glow, lamp, lampSpot, mist, fogDay, fogNight, mistDay, mistNight } = stage;
    const details = openingDetails(shell, lampSpot);
    // 등불의 광원은 얼굴 뒤로. 눈·입에 강한 반사가 맺히지 않게 직접광과 후광을 분리해요.
    glow.position.set(0, 0.66, -0.55);
    lamp.position.set(0, 0.22, -0.88);
    michu.traverse(o => {
      if (!o.isMesh) return;
      for (const m of [].concat(o.material)) {
        if (m.isMeshStandardMaterial) {
          m.metalness = 0;
          m.roughness = 0.94;
          m.fog = false;
        }
      }
    });
    const fogOffsets = mist.map(sprite => sprite.position.clone());
    const target = new THREE.Vector3(), eye = new THREE.Vector3();
    const fill = new THREE.DirectionalLight(0xfff0c9, 0);
    fill.position.set(4, 7, 14);
    scene.add(fill);
    fogDay.setHex(0xffe3bb); fogNight.setHex(0x172537); mistNight.setHex(0x475875);
    const say = makeSay(shell);
    let swept = false, litPlayed = false;
    shell.run(OPEN.end, (t, dt) => {
      const fog = easeInOut(phase(t, OPEN.fogIn, OPEN.fogLen));
      const night = easeInOut(phase(t, OPEN.fogIn + 0.6, OPEN.fogLen));
      const front = -32 + fog * 76;
      const lit = easeInOut(phase(t, OPEN.lampOn, 1.35));
      const wide = easeInOut(phase(t, 1.45, 3.05));
      const close = easeInOut(phase(t, OPEN.lampOn - 1.1, 3.5));
      const narrow = clamp01((1 - camera.aspect) * 1.7);
      // 다리 옆 수면에서 출발해 도시를 내려다보고, 안개를 뚫고 개항장 등불로 내려가요.
      target.copy(details.bridge); target.x += -.47 + .29*t - .32*narrow; target.z += .52;
      target.lerp(shell.lookAt, wide);
      target.lerp(lampSpot, close);
      target.y += close * 1.22;
      const yaw = -.25 + t*.046 + .21*(1-wide);
      const pitch = 0.27 + wide * 0.39 - close * 0.51;
      const distance = THREE.MathUtils.lerp(3.15 + narrow * 2.25, shell.camDistance * 0.94, wide);
      const near = 5.7 + narrow * 1.5 - 0.42 * phase(t, OPEN.title, 3);
      const radius = Math.exp(THREE.MathUtils.lerp(Math.log(distance), Math.log(near), close));
      eye.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
      camera.position.copy(target).addScaledVector(eye, radius);
      camera.lookAt(target);
      progress.style.transform = `scaleX(${clamp01(t / OPEN.end)})`;
      uniforms.uSweep.value = t < OPEN.fogIn ? -1e4 : front;
      world.update(t, dt, 1 - fog);
      details.update(t, fog, lit);
      mist.forEach((sprite, i) => {
        const base = fogOffsets[i];
        sprite.position.x = base.x + 4.2 * Math.sin(t * 0.36 + i);
        sprite.position.y = base.y + 0.55 * Math.sin(t * 0.64 + i);
        sprite.material.opacity = 0.64 * phase(front - base.x, 0, 9) * (1 - 0.86 * lit);
        sprite.material.color.copy(mistDay).lerp(mistNight, night);
      });
      scene.fog.density = THREE.MathUtils.lerp(0.062, 0.006, wide) + 0.012 * fog + 0.145 * close;
      scene.fog.color.copy(fogDay).lerp(fogNight, night);
      sky.style.background = "linear-gradient(#74b7e2, #ffe3bb "+(Math.max(0,14-60*wide))+"%)";
      sky.style.opacity = String(1 - night);
      shell.tagOpacity = wide * (1 - fog);
      world.beam.material.opacity = .09 * wide * (1 - fog);
      if (!swept && t >= OPEN.fogIn) { swept = true; sound?.play("whoosh"); }
      hemi.intensity = 1.72 * (1 - fog) + 0.16 + lit * 0.74;
      sun.intensity = 2.65 * (1 - fog) + 0.06;
      fill.intensity = lit * 1.85;
      michu.visible = lit > 0;
      uniforms.uLampR.value = lit * (3.4 + Math.sin(t * 2.4) * 0.08);
      if (lit > 0) {
        michu.scale.setScalar(0.28 + 0.72 * lit);
        michu.position.y = lampSpot.y - 0.55 * (1 - lit) + Math.sin(t * 2.2) * 0.065;
        michu.rotation.y = yaw + Math.sin(t * 1.3) * 0.16;
        glow.material.opacity = lit * 0.89;
        glow.scale.setScalar(2 + 1.5 * lit + 0.14 * Math.sin(t * 2.4));
        lamp.intensity = 8 * lit;
        if (!litPlayed) { litPlayed = true; sound?.play("blip"); }
      }
      if (t < OPEN.fogIn) say("20XX년 7월 13일, 인천");
      else if (t < 5.65) say("서해에서 망각의 안개가 밀려왔어요.");
      else if (t < OPEN.lampOn) say("도시의 색도, 사람들의 기억도 사라졌죠.");
      else if (t < OPEN.title) say("그때, 작은 등불 하나가 켜졌어요.");
      else if (title.hidden) {
        shell.showTitle("인천 역사 탐험대", "INCHEON ", "미추와 함께 인천의 색과 기억을 되찾아 주세요.");
        const go = document.createElement("em");
        go.textContent = "GO!";
        title.querySelector("b").append(go);
        sound?.play("ember");
      }
    }, { moveCamera:false });
    await shell.done;
    return !title.hidden;
  } catch (error) {
    shell.close();
    await shell.done;
    throw error;
  }
}

// ---------------------------------------------------------------------------
// 마지막 장면: 다섯 지역에서 불씨가 떠올라 미추의 등불로 모이고, 색이 인천 전체로 번지며 안개가 걷힙니다.
// 여는 장면의 끝(어둠 속 등불 하나)에서 시작해 거꾸로 풀리는 짝 장면이에요.
// ---------------------------------------------------------------------------
const FIN = { gather: 1.6, gatherStep: 0.55, fly: 1.4, bloom: 5.6, bloomLen: 3.2, fireworks: 7.2, title: 9.4, end: 13.6 };
const EMBER_COLORS = { songdo: 0xc7ff58, port: 0xffd36b, ganghwa: 0xff8fb1, yeongjong: 0x7fd6ff, bupyeong: 0xffa45c };

async function playFinale(options = {}) {
  if (reducedMotion()) return;
  const shell = createShell({ ariaLabel: "INCHEON GO! 마지막 장면", className: "opening finale", options });
  if (!shell) return;
  shell.label.textContent = "불씨를 모으는 중…";
  const stage = await setupIncheon(shell, { startColor: 0 });
  if (!stage) return shell.done;
  const { scene, sky, title, sound } = shell;
  sound?.play("whoosh");
  const { uniforms, world, hemi, sun, michu, glow, lamp, lampSpot, mist, fogDay, fogNight, mistDay, mistNight } = stage;

  // 지역마다 불씨 하나
  const chapters = (window.INCHEON_GO_WORLD?.chapters || []).filter((c) => c.center);
  const embers = chapters.map((chapter, i) => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: EMBER_COLORS[chapter.id] ?? 0xffd36b, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, fog: false, toneMapped: false }));
    sprite.scale.setScalar(4);
    // 안개 구름보다 위에 그려 어둠 속에서도 또렷하게
    sprite.material.depthTest = false;
    sprite.renderOrder = 10;
    scene.add(sprite);
    // 불씨 한가운데의 하얀 심지
    const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xffffff, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.9, fog: false, toneMapped: false }));
    core.scale.setScalar(0.35);
    core.material.depthTest = false;
    core.renderOrder = 11;
    sprite.add(core);
    const from = toWorld(chapter.center[0], chapter.center[1], LAND_TOP + 0.3);
    return { sprite, from, name: chapter.name, start: FIN.gather + i * FIN.gatherStep, arrived: false };
  });
  const fireworkSpots = CITY_ZONES.slice(0, 9).map(([lng, lat]) => toWorld(lng, lat, LAND_TOP));
  let nextFirework = FIN.fireworks;
  let fireworkIndex = 0;
  let bloomPlayed = false;
  const say = makeSay(shell);

  shell.run(FIN.end, (t, dt) => {
    // 1) 어둠 속 등불 하나에서 시작해 천천히 물러납니다.
    shell.focus.amount = 1 - easeInOut(phase(t, 0, 1.8));
    michu.position.y = lampSpot.y + Math.sin(t * 2.2) * 0.08;
    michu.rotation.y = Math.sin(t * 0.8) * 0.4;

    // 2) 다섯 지역에서 불씨가 떠올라 등불로 날아와요.
    let arrivedCount = 0;
    embers.forEach((ember, i) => {
      const k = phase(t, ember.start, FIN.fly);
      if (t < ember.start) return;
      if (k >= 1) {
        ember.sprite.material.opacity = 0;
        if (!ember.arrived) {
          ember.arrived = true;
          shell.spawnBurst(lampSpot.clone().setY(lampSpot.y - 0.6), 0.6, { ring: false, scale: 1.6 });
          sound?.play("blip");
          say(`✦ ${ember.name}의 불씨`);
        }
        arrivedCount += 1;
        return;
      }
      const e = easeInOut(k);
      const rise = ember.from.clone().setY(ember.from.y + 3);
      // 위로 솟았다가 등불로 휘어 들어가는 길
      const p = ember.from.clone().lerp(rise, Math.min(1, e * 2)).lerp(lampSpot, Math.max(0, e * 2 - 1) ** 1.2);
      p.y += Math.sin(e * Math.PI) * 1.5;
      ember.sprite.position.copy(p);
      ember.sprite.material.opacity = Math.min(1, k * 4);
      ember.sprite.scale.setScalar(4 + Math.sin(t * 9 + i) * 0.5);
    });
    const gathered = arrivedCount / Math.max(1, embers.length);
    glow.material.opacity = 0.95;
    glow.scale.setScalar((4 + gathered * 3) * (1 + Math.sin(t * 2.4) * 0.08));
    lamp.intensity = 28 + gathered * 30;

    // 3) 색이 등불에서 인천 전체로 번지고, 안개가 걷히며, 도시가 다시 움직여요.
    const bloom = easeInOut(phase(t, FIN.bloom, FIN.bloomLen));
    if (!bloomPlayed && t >= FIN.bloom) {
      bloomPlayed = true;
      shell.spawnBurst(lampSpot.clone().setY(LAND_TOP), 2.4, { ring: true, scale: 5 });
      sound?.play("unlock");
    }
    uniforms.uLampR.value = 3.2 + Math.sin(t * 2.4) * 0.08 + bloom * 80;
    const fogLeft = 1 - bloom;
    world.update(t, dt, bloom);
    mist.forEach((sprite) => {
      sprite.material.opacity = 0.42 * fogLeft;
      sprite.material.color.copy(mistDay).lerp(mistNight, fogLeft);
    });
    scene.fog.density = (0.15 + fogLeft * 0.75) / shell.camDistance;
    scene.fog.color.copy(fogDay).lerp(fogNight, fogLeft);
    sky.style.opacity = String(bloom);
    shell.tagOpacity = bloom;
    world.beam.material.opacity = 0.35 * bloom;
    hemi.intensity = 1.8 * bloom + 0.03 + gathered * 0.08;
    sun.intensity = 2.2 * bloom + 0.01;

    // 4) 지역 위로 불꽃놀이
    if (t >= nextFirework && t < FIN.end - 1) {
      const spot = fireworkSpots[fireworkIndex % fireworkSpots.length];
      fireworkIndex += 1;
      shell.spawnBurst(spot, 3.2, { ring: false, scale: 3.6 });
      nextFirework += 0.42;
    }

    // 5) 글자
    if (t < FIN.gather) say("…등불 하나가 아직 빛나고 있었어요");
    else if (t >= FIN.bloom && t < FIN.title) say("인천의 색이 돌아오고 있어요!");
    else if (t >= FIN.title && title.hidden) {
      shell.showTitle("THE FOG HAS LIFTED", "인천의 색이 모두 돌아왔어요!", "다섯 개의 불씨로 망각의 안개가 걷혔어요");
      sound?.play("ember");
    }
  });
  return shell.done;
}

// ---------------------------------------------------------------------------
// 시간의 문: 옛날 사람을 만나러 가기 직전에 나오는 짧은 장면 (약 3~4초)
//   1) 문이 열림  — 어둠 속 등불 둘레로 금빛 시계판이 그려지고, 바늘이 째깍째깍 거꾸로 돌기 시작
//   2) 거슬러 감  — 시계판 한가운데로 뛰어들어 빛줄기와 빛 고리의 터널을 지남. 그동안 모은 기억
//                   사진들이 양옆으로 스쳐 가고, 연도가 오늘에서 그 시대로 내려가며 빛은 금빛으로
//   3) 도착       — 따뜻하게 번쩍인 뒤, 그 장면 그림이 옛날 사진처럼 현상되며 시대와 장소가 적혀요
// when 예: "1883년 · 제물포 부두". image = 도착할 장면 그림, memories = [{ year, image }] (오늘에 가까운 것부터)
// ---------------------------------------------------------------------------
const PORTAL = { dive: 0.7, arrive: 2.3, end: 3.1, endWithPhoto: 3.8 };
const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);
const portalSpeed = (t) => (t < PORTAL.dive ? 0 : 4 + 70 * Math.pow(Math.sin(Math.PI * phase(t, PORTAL.dive, PORTAL.arrive - PORTAL.dive)), 1.4));
// 시간마다 얼마나 왔는지 미리 계산해 둡니다(프레임이 끊겨도, 멈춰 보기에서도 같은 자리).
const portalTravel = (() => {
  const table = [0];
  for (let k = 1; k <= PORTAL.endWithPhoto * 120; k += 1) table.push(table[k - 1] + portalSpeed(k / 120) / 120);
  return (t) => table[Math.min(table.length - 1, Math.max(0, Math.round(t * 120)))];
})();

// 기억 사진 카드: 빛바랜 테두리 + 세피아 그림 + 손글씨 연도
function memoryCardTexture(img, year) {
  const canvas = document.createElement("canvas");
  canvas.width = 256; canvas.height = 300;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#e8dcc2";
  ctx.fillRect(0, 0, 256, 300);
  const w = 232, h = 200;
  const scale = Math.max(w / img.naturalWidth, h / img.naturalHeight);
  const sw = w / scale, sh = h / scale;
  ctx.save();
  ctx.filter = "sepia(0.7) contrast(0.95) brightness(0.92)";
  ctx.drawImage(img, (img.naturalWidth - sw) / 2, (img.naturalHeight - sh) / 2, sw, sh, 12, 12, w, h);
  ctx.restore();
  ctx.fillStyle = "#5a3a1e";
  ctx.font = "700 40px 'Gaegu', 'Nanum Pen Script', 'Comic Sans MS', cursive";
  ctx.textAlign = "center";
  ctx.fillText(String(year), 128, 270);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

function playTimePortal({ when = "", image = "", memories = [] } = {}, options = {}) {
  if (reducedMotion()) return Promise.resolve();
  const shell = createShell({ ariaLabel: "시간의 문", className: "portal", options, tapToSkip: true });
  if (!shell) return Promise.resolve();
  const { scene, camera, sky, title, sound, overlay } = shell;
  const [era, place = ""] = String(when).split("·").map((x) => x.trim());
  const targetYear = Number(era.match(/(\d{3,4})년/)?.[1]) || null;
  const nowYear = new Date().getFullYear();
  const portrait = window.innerWidth / window.innerHeight < 1;
  const glowMat = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
  const present = new THREE.Color(0xc7ff58);
  const presentSky = new THREE.Color(0x8fe3ff);
  const past = new THREE.Color(0xffc46b);
  const tint = new THREE.Color();
  // 진동은 사용자가 화면을 한 번이라도 누른 뒤에만 (브라우저 규칙)
  const vibrate = (pattern) => { try { if (navigator.userActivation?.hasBeenActive !== false) navigator.vibrate?.(pattern); } catch { /* 진동이 없는 기기 */ } };

  // 빛 번짐(성능이 넉넉한 기기만) + 필름 입자
  shell.enableBloom({ strength: 0.55, radius: 0.35, threshold: 0.72, background: 0x020807 });
  overlay.insertAdjacentHTML("beforeend", `<div class="restore-cine-grain" aria-hidden="true"></div>
    <figure class="portal-photo" hidden><img alt=""><figcaption><b></b><span></span></figcaption></figure>`);
  // 도착할 장면 그림은 미리 받아 둡니다(만남 장면에서도 바로 쓰여요).
  const photo = image ? new Image() : null;
  if (photo) photo.src = image;
  const total = photo ? PORTAL.endWithPhoto : PORTAL.end;

  // ── 1) 금빛 시계판: 테두리 두 줄, 눈금 12개, 바늘 두 개 ──
  const dial = new THREE.Group();
  dial.position.z = -5;
  dial.add(new THREE.Mesh(new THREE.RingGeometry(1.56, 1.6, 128), glowMat(0xffd36b)));
  dial.add(new THREE.Mesh(new THREE.RingGeometry(1.18, 1.195, 128), glowMat(0xffd36b, 0.45)));
  for (let i = 0; i < 12; i += 1) {
    const long = i % 3 === 0;
    const tick = new THREE.Mesh(new THREE.PlaneGeometry(long ? 0.035 : 0.02, long ? 0.2 : 0.11), glowMat(0xfff1c4, long ? 1 : 0.7));
    const a = (i / 12) * Math.PI * 2;
    tick.position.set(Math.sin(a) * 1.4, Math.cos(a) * 1.4, 0);
    tick.rotation.z = -a;
    dial.add(tick);
  }
  const hourHand = new THREE.Mesh(new THREE.PlaneGeometry(0.045, 0.62).translate(0, 0.27, 0), glowMat(0xfff1c4));
  const minuteHand = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.98).translate(0, 0.44, 0), glowMat(0xfff1c4));
  dial.add(hourHand, minuteHand);
  dial.children.forEach((child) => { child.userData.base = child.material.opacity; });
  scene.add(dial);

  const lanternGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xffd36b, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false }));
  lanternGlow.scale.setScalar(1.4);
  lanternGlow.position.z = -5.2;
  scene.add(lanternGlow);

  // ── 2) 터널: 얇은 빛 고리와 빛줄기 ──
  const RING_GAP = 2.6;
  const rings = Array.from({ length: 22 }, (_, i) => {
    const ring = new THREE.Mesh(new THREE.RingGeometry(2.4, 2.43, 128), glowMat(0xc7ff58, 0));
    ring.position.z = -9 - i * RING_GAP;
    scene.add(ring);
    return ring;
  });
  const random = seeded(1883);
  const STREAKS = 420;
  const streakData = Array.from({ length: STREAKS }, () => {
    const a = random() * Math.PI * 2;
    const r = 1.1 + random() * 4.6;
    return { x: Math.cos(a) * r, y: Math.sin(a) * r, z: -random() * 90 };
  });
  const streakPositions = new Float32Array(STREAKS * 6);
  const streakGeometry = new THREE.BufferGeometry();
  streakGeometry.setAttribute("position", new THREE.BufferAttribute(streakPositions, 3));
  const streakMaterial = new THREE.LineBasicMaterial({ color: 0x8fe3ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  scene.add(new THREE.LineSegments(streakGeometry, streakMaterial));

  // 기억 사진 카드: 지나갈 시각에 맞춰 터널 양옆에 세워 둡니다.
  const cards = memories.slice(0, 5).map((memory, j, list) => {
    const passAt = PORTAL.dive + 0.3 + ((PORTAL.arrive - PORTAL.dive - 0.6) * (j + 0.5)) / list.length;
    const side = j % 2 ? 1 : -1;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.29), new THREE.MeshBasicMaterial({ color: 0xd8d2c4, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }));
    mesh.position.set(side * (portrait ? 1.05 : 1.6), (j % 3 - 1) * 0.45, -(portalTravel(passAt) + 1.5));
    mesh.rotation.set(0, -side * 0.45, side * 0.08);
    mesh.visible = false;
    scene.add(mesh);
    const img = new Image();
    img.onload = () => {
      if (shell.finished) return;
      mesh.material.map = memoryCardTexture(img, memory.year);
      mesh.material.needsUpdate = true;
      mesh.visible = true;
    };
    img.src = memory.image;
    return mesh;
  });

  camera.fov = 60;
  shell.frame(new THREE.Box3(new THREE.Vector3(-1, -1, -1), new THREE.Vector3(1, 1, 1)));
  title.hidden = false;
  title.querySelector("small").textContent = "TIME GATE · 시간의 문";
  title.querySelector("b").textContent = targetYear ? String(nowYear) : "· · ·";
  title.querySelector("span").textContent = "";
  sound?.play("gateTick");
  let dived = false;
  let arrived = false;

  shell.run(total, (t, dt) => {
    const open = easeOutCubic(phase(t, 0, 0.55));
    const journey = phase(t, PORTAL.dive, PORTAL.arrive - PORTAL.dive);
    const rush = Math.pow(Math.sin(Math.PI * journey), 1.4);
    const speed = portalSpeed(t);
    const travel = portalTravel(t);
    if (!dived && t >= PORTAL.dive) { dived = true; sound?.play("gateWarp"); vibrate(25); }

    // 카메라: 시계판 쪽으로 뛰어들며, 빨라질수록 화면이 넓어지고 살짝 기울어요
    camera.position.set(Math.sin(t * 2.1) * 0.05 * rush, Math.cos(t * 1.7) * 0.05 * rush, -travel);
    camera.lookAt(0, 0, -travel - 10);
    camera.rotation.z = Math.sin(t * 1.3) * 0.12 * rush - journey * 0.6;
    camera.fov = 60 + 20 * rush;
    camera.updateProjectionMatrix();

    // 1) 시계판이 그려지고 바늘이 점점 빠르게 거꾸로
    dial.scale.setScalar(0.7 + 0.3 * open);
    dial.children.forEach((child) => { child.material.opacity = open * child.userData.base; });
    const spin = 1.5 + Math.pow(t * 2.2, 3);
    minuteHand.rotation.z += spin * dt;
    hourHand.rotation.z += (spin * dt) / 12;
    dial.rotation.z = -t * 0.15;
    lanternGlow.position.z = Math.min(-5.2, -travel - 30 * journey - 5.2);
    lanternGlow.scale.setScalar((1.4 + 0.3 * Math.sin(t * 8)) * (1 + journey * 9));

    // 2) 빛 색: 지금(연두·하늘색) → 옛날(금빛)
    const pastness = easeInOut(journey);
    tint.copy(present).lerp(past, pastness);
    rings.forEach((ring, i) => {
      if (ring.position.z > camera.position.z + 1) ring.position.z -= rings.length * RING_GAP;
      const d = camera.position.z - ring.position.z;
      ring.material.color.copy(tint);
      ring.material.opacity = clamp01(1 - d / 55) * clamp01(journey * 6) * 0.85;
      ring.rotation.z = i * 0.3 + t * 0.4;
    });
    streakMaterial.color.copy(presentSky).lerp(past, pastness);
    streakMaterial.opacity = clamp01(journey * 5) * (0.35 + 0.65 * rush);
    const len = 0.15 + speed * 0.05;
    streakData.forEach((p, i) => {
      if (p.z > camera.position.z + 1) p.z -= 90;
      streakPositions.set([p.x, p.y, p.z, p.x, p.y, p.z + len], i * 6);
    });
    streakGeometry.attributes.position.needsUpdate = true;
    // 기억 사진: 앞쪽에서 나타나 옆으로 스쳐 지나가요
    cards.forEach((card) => {
      const d = camera.position.z - card.position.z;
      card.material.opacity = clamp01((28 - d) / 8) * clamp01((d + 0.3) / 1.2) * 0.95;
    });

    // 연도: 오늘 → 그 시대 (끝에서 천천히 멈춰요)
    const k = easeOutCubic(phase(t, PORTAL.dive - 0.15, PORTAL.arrive - PORTAL.dive + 0.1));
    if (!arrived) title.querySelector("b").textContent = targetYear ? String(Math.round(nowYear + (targetYear - nowYear) * k)) : "· · ·";

    // 3) 도착: 따뜻한 빛 → 옛날 사진(그림이 있으면) 또는 빛바랜 종이 위의 시대와 장소
    sky.style.opacity = String(easeInOut(phase(t, PORTAL.arrive - 0.2, 0.3)));
    if (!arrived && t >= PORTAL.arrive + 0.05) {
      arrived = true;
      overlay.classList.add("arrived");
      sound?.play("gateChime");
      vibrate([30, 50, 40]);
      const yearText = targetYear ? `${targetYear}년` : era;
      if (photo?.complete && photo.naturalWidth) {
        const figure = overlay.querySelector(".portal-photo");
        figure.querySelector("img").src = photo.src;
        figure.querySelector("b").textContent = yearText;
        figure.querySelector("span").textContent = place;
        figure.hidden = false;
        title.hidden = true;
      } else {
        title.querySelector("small").textContent = "도착";
        title.querySelector("b").textContent = yearText;
        title.querySelector("span").textContent = place;
      }
    }
  }, { moveCamera: false });
  return shell.done;
}

// ===========================================================================
// 지도 위 짧은 장면 두 가지 (여는 장면과 같은 인천 입체 지도를 다시 씁니다)
//   · 지역으로 날아가기(playRegionFlyover): 새 지역을 처음 시작할 때, 미추가 서해 위에서 그 지역으로
//     날아가고 카메라가 따라 내려앉은 뒤 지역 제목 카드가 떠요. 등불이 지나는 자리만 잠깐 색이 돌아와요.
//   · 등불 잇기(playLanternRelay): '등불의 계보' 이야기가 열릴 때, 등불이 한 지역에서 다른 지역으로
//     빛 꼬리를 남기며 건너가요.
// ===========================================================================
const REGION_SPOTS = { songdo: [126.648, 37.39], port: [126.622, 37.472], ganghwa: [126.47, 37.70], yeongjong: [126.47, 37.47], bupyeong: [126.722, 37.492] };
// 등불의 계보: 어디서 어디로 건너가는지 (이야기 속 장소 기준)
const RELAY_ROUTES = {
  b1: { from: [126.670, 37.438], to: [126.657, 37.418], colors: ["songdo", "songdo"] },   // 문학산 → 능허대
  b2: { from: [126.657, 37.418], to: [126.47, 37.70], colors: ["songdo", "ganghwa"] },    // 능허대 → 강화
  b3: { from: [126.47, 37.70], to: [126.618, 37.474], colors: ["ganghwa", "port"] },      // 강화 → 제물포
  b4: { from: [126.618, 37.474], to: [126.513, 37.36], colors: ["port", "yeongjong"] },   // 제물포 → 팔미도
  b5: { from: [126.513, 37.36], to: [126.722, 37.492], colors: ["yeongjong", "bupyeong"] }, // 팔미도 → 부평
  b6: { from: [126.722, 37.492], to: [126.645, 37.385], colors: ["bupyeong", "songdo"] }, // 부평 → 송도
};

// 해 질 녘 같은 회색 인천: 색은 빠졌지만 지도는 또렷하게
function duskMood(shell, stage) {
  shell.scene.fog.color.set(0x56605e);
  stage.hemi.intensity = 0.95;
  stage.sun.intensity = 0.7;
  stage.world.beam.material.opacity = 0;
  stage.mist.forEach((sprite) => { sprite.material.opacity = 0.16; sprite.material.color.set(0x8a9491); });
  shell.sky.style.opacity = "0";
}

// 땅 위에서 깜박이는 목적지 고리
function addSpotRing(shell, position, color) {
  const ring = new THREE.Mesh(new THREE.RingGeometry(1.5, 1.68, 64), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false }));
  ring.rotation.x = -Math.PI / 2;
  ring.position.copy(position).setY(LAND_TOP + 0.06);
  shell.scene.add(ring);
  return ring;
}

const FLY = { start: 0.9, arrive: 3.6, title: 4.1, end: 6.8 };

async function playRegionFlyover(chapterId, options = {}) {
  if (reducedMotion()) return;
  const chapter = (window.INCHEON_GO_WORLD?.chapters || []).find((c) => c.id === chapterId);
  if (!chapter) return;
  const shell = createShell({ ariaLabel: `${chapter.name}(으)로 가는 길`, className: "opening flyover", options });
  if (!shell) return;
  shell.label.textContent = "지도를 펼치는 중…";
  const stage = await setupIncheon(shell, { startColor: 0 });
  if (!stage) return shell.done;
  duskMood(shell, stage);
  const { scene, title, sound } = shell;
  sound?.play("whoosh");
  const { uniforms, world, michu, glow, lamp } = stage;
  const color = EMBER_COLORS[chapterId] ?? 0xffd36b;
  const spot = REGION_SPOTS[chapterId] || chapter.center;
  const target = toWorld(spot[0], spot[1], LAND_TOP + 1.3);
  const start = toWorld(126.34, 37.52, LAND_TOP + 2.4); // 서해 먼바다 위 하늘
  const ring = addSpotRing(shell, target, color);
  michu.position.copy(start);
  michu.scale.setScalar(0.01);
  glow.material.color.set(color).lerp(new THREE.Color(0xffd36b), 0.5);
  shell.focus = { point: target.clone().setY(LAND_TOP + 1.6), amount: 0, zoom: 0.72 };
  let arrivedPlayed = false;
  const say = makeSay(shell);

  shell.run(FLY.end, (t, dt) => {
    world.update(t, dt, 0.35);
    scene.fog.density = 0.35 / shell.camDistance;
    // 미추: 서해 위에 나타나 둥글게 날아가요
    michu.scale.setScalar(easeOutCubic(phase(t, 0, 0.6)));
    const k = easeInOut(phase(t, FLY.start, FLY.arrive - FLY.start));
    const pos = start.clone().lerp(target, k);
    pos.y += Math.sin(k * Math.PI) * 3 + Math.sin(t * 2.2) * 0.08;
    michu.position.copy(pos);
    michu.rotation.y = Math.sin(t * 0.9) * 0.4;
    glow.material.opacity = 0.95;
    glow.scale.setScalar(3 * (1 + Math.sin(t * 2.4) * 0.08));
    lamp.intensity = 22;
    // 등불이 지나는 자리만 색이 돌아오고, 도착하면 그 지역에 동그랗게 번져요
    uniforms.uLampPos.value.copy(pos);
    uniforms.uLampR.value = 2.2 + easeOutCubic(phase(t, FLY.arrive, 1.3)) * 3.6;
    ring.material.opacity = (0.45 + 0.35 * Math.sin(t * 5)) * (1 - phase(t, FLY.arrive, 0.6));
    ring.scale.setScalar(1 + 0.08 * Math.sin(t * 5));
    shell.focus.amount = easeInOut(phase(t, FLY.start + 0.4, FLY.arrive - FLY.start));
    shell.tagOpacity = 0.85 * (1 - shell.focus.amount);
    if (!arrivedPlayed && t >= FLY.arrive) {
      arrivedPlayed = true;
      shell.spawnBurst(target.clone().setY(LAND_TOP), 1.6, { ring: true, scale: 3 });
      sound?.play("blip");
    }
    if (t < FLY.title) say(`다음 목적지 · ${chapter.name}`);
    else if (title.hidden) {
      shell.showTitle(chapter.english || "NEXT AREA", chapter.name, [chapter.title, chapter.theme].filter(Boolean).join(" · "));
      sound?.play("open");
    }
  });
  return shell.done;
}

const RELAY = { lift: 0.8, arrive: 3.8, title: 4.4, end: 7.2 };

async function playLanternRelay({ id, title: name = "", from = "", to = "" } = {}, options = {}) {
  if (reducedMotion()) return;
  const route = RELAY_ROUTES[id];
  if (!route) return;
  const shell = createShell({ ariaLabel: `등불의 계보 · ${name}`, className: "opening relay", options });
  if (!shell) return;
  shell.label.textContent = "등불을 건네는 중…";
  const stage = await setupIncheon(shell, { startColor: 0 });
  if (!stage) return shell.done;
  duskMood(shell, stage);
  const { scene, title, sound } = shell;
  sound?.play("whoosh");
  const { uniforms, world, michu, lamp } = stage;
  michu.visible = false; // 이번에는 사람에서 사람으로 건너가는 등불만
  lamp.intensity = 0;
  const colorA = new THREE.Color(EMBER_COLORS[route.colors[0]] ?? 0xffd36b);
  const colorB = new THREE.Color(EMBER_COLORS[route.colors[1]] ?? 0xffd36b);
  const A = toWorld(route.from[0], route.from[1], LAND_TOP + 0.7);
  const B = toWorld(route.to[0], route.to[1], LAND_TOP + 0.7);
  const ringA = addSpotRing(shell, A, colorA);
  const ringB = addSpotRing(shell, B, colorB);
  const distance = A.distanceTo(B);

  // 등불 (빛 + 하얀 심지)
  const lantern = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xffd36b, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true, toneMapped: false, fog: false }));
  lantern.renderOrder = 10;
  lantern.scale.setScalar(2.6);
  const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color: 0xffffff, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true, toneMapped: false, fog: false }));
  core.renderOrder = 11;
  core.scale.setScalar(0.3);
  lantern.add(core);
  lantern.position.copy(A);
  scene.add(lantern);
  const light = new THREE.PointLight(0xffc96b, 0, 6, 1.3);
  scene.add(light);

  // 빛 꼬리: 지나온 자리를 점으로 남기고 점점 흐려져요
  const TRAIL = 90;
  const trailPos = new Float32Array(TRAIL * 3);
  const trailCol = new Float32Array(TRAIL * 3);
  for (let i = 0; i < TRAIL; i += 1) trailPos.set([A.x, A.y, A.z], i * 3);
  const trailGeometry = new THREE.BufferGeometry();
  trailGeometry.setAttribute("position", new THREE.BufferAttribute(trailPos, 3));
  trailGeometry.setAttribute("color", new THREE.BufferAttribute(trailCol, 3));
  const trail = new THREE.Points(trailGeometry, new THREE.PointsMaterial({ map: shell.dot, size: 0.55, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, toneMapped: false, fog: false }));
  trail.renderOrder = 9;
  scene.add(trail);
  let head = 0;
  const tint = new THREE.Color();

  shell.focus = { point: A.clone().lerp(B, 0.5).setY(LAND_TOP + 1), amount: 0, zoom: 0.75 };
  const zoomTo = Math.min(0.85, Math.max(0.3, 1 - distance / 32));
  let arrivedPlayed = false;
  const say = makeSay(shell);

  shell.run(RELAY.end, (t, dt) => {
    world.update(t, dt, 0.35);
    scene.fog.density = 0.35 / shell.camDistance;
    // 등불: 떠올랐다가 둥근 길로 건너가요
    const k = easeInOut(phase(t, RELAY.lift, RELAY.arrive - RELAY.lift));
    const pos = A.clone().lerp(B, k);
    pos.y += easeOutCubic(phase(t, 0.2, 0.6)) * 0.6 + Math.sin(k * Math.PI) * Math.min(5, 1 + distance * 0.18);
    lantern.position.copy(pos);
    tint.copy(colorA).lerp(colorB, k).lerp(new THREE.Color(0xffd36b), 0.45);
    lantern.material.color.copy(tint);
    lantern.scale.setScalar(2.6 * (1 + Math.sin(t * 6) * 0.08));
    light.position.copy(pos);
    light.intensity = 18 * easeOutCubic(phase(t, 0, 0.6));
    // 빛 꼬리 기록
    if (t >= RELAY.lift && t <= RELAY.arrive + 0.2) {
      trailPos.set([pos.x, pos.y, pos.z], head * 3);
      head = (head + 1) % TRAIL;
    }
    for (let i = 0; i < TRAIL; i += 1) {
      const age = ((head - 1 - i + TRAIL) % TRAIL) / TRAIL; // 0 = 방금
      const fade = Math.max(0, 1 - age) * (1 - phase(t, RELAY.arrive + 0.6, 1.4));
      trailCol.set([tint.r * fade, tint.g * fade, tint.b * fade], ((head - 1 - i + TRAIL) % TRAIL) * 3);
    }
    trailGeometry.attributes.position.needsUpdate = true;
    trailGeometry.attributes.color.needsUpdate = true;
    // 등불 둘레만 색이 돌아오고, 도착하면 그 자리에 번져요
    uniforms.uLampPos.value.copy(pos);
    uniforms.uLampR.value = 2 + easeOutCubic(phase(t, RELAY.arrive, 1.2)) * 3;
    ringA.material.opacity = (0.45 + 0.3 * Math.sin(t * 5)) * (1 - phase(t, RELAY.lift + 0.6, 0.8));
    ringB.material.opacity = (0.45 + 0.3 * Math.sin(t * 5)) * phase(t, RELAY.lift, 1) * (1 - phase(t, RELAY.arrive + 0.2, 0.6));
    shell.focus.amount = zoomTo * easeInOut(phase(t, 0.3, RELAY.arrive));
    shell.tagOpacity = 0.85 * (1 - phase(t, 0.3, 2));
    if (!arrivedPlayed && t >= RELAY.arrive) {
      arrivedPlayed = true;
      shell.spawnBurst(B.clone().setY(LAND_TOP), 1.2, { ring: true, scale: 2.4 });
      sound?.play("blip");
    }
    if (t < RELAY.lift) say(from);
    else if (t < RELAY.title) say(`${from} → ${to}`);
    else if (title.hidden) {
      shell.showTitle("등불의 계보", name, `${from} → ${to}`);
      sound?.play("ember");
    }
  });
  return shell.done;
}

// ===========================================================================
// 보상 장면 두 가지
//   · 랜드마크 복원 쇼케이스(playLandmarkShowcase): 카드를 처음 받을 때, 그 랜드마크 3D 모델이 회색으로
//     받침대 위에 서 있고, 미추가 나선을 그리며 날아오르면 아래에서 위로 색이 차올라요.
//   · 카드 업그레이드(playCardUpgrade): 골드·레인보우 카드가 되면 3D 카드가 빙글빙글 내려와 금박/무지개빛이 흘러요.
// ===========================================================================
const SHOW = { rise: 0.9, riseLen: 2.4, done: 3.4, title: 3.7, end: 6.4 };

function addStageLights(scene) {
  scene.add(new THREE.HemisphereLight(0xfff6e0, 0x2a3a34, 0.9));
  const key = new THREE.DirectionalLight(0xfff0d8, 1.7);
  key.position.set(3, 6, 4);
  const rim = new THREE.DirectionalLight(0x9fe8ff, 1.1);
  rim.position.set(-4, 3, -4);
  scene.add(key, rim);
}

// 뒤쪽 후광: 은은한 빛 + 천천히 도는 빛살
function addHalo(shell, center, color, size) {
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: shell.dot, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, toneMapped: false }));
  halo.position.copy(center);
  halo.scale.setScalar(size);
  const rays = new THREE.Group();
  rays.position.copy(center);
  for (let i = 0; i < 12; i += 1) {
    const ray = new THREE.Mesh(new THREE.PlaneGeometry(size * 0.035, size * 1.1), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }));
    ray.rotation.z = (i / 12) * Math.PI;
    rays.add(ray);
  }
  shell.scene.add(halo, rays);
  return {
    set(opacity, t) {
      halo.material.opacity = opacity * 0.55;
      rays.rotation.z = t * 0.15;
      rays.children.forEach((ray, i) => { ray.material.opacity = opacity * (0.06 + 0.05 * Math.sin(t * 2 + i)); });
    },
    setColor(c) { halo.material.color.copy(c); rays.children.forEach((ray) => ray.material.color.copy(c)); },
  };
}

async function playLandmarkShowcase(landmarkId, options = {}) {
  if (reducedMotion()) return;
  const def = (window.incheonGo?.landmarks || []).find((l) => l.id === landmarkId);
  if (!def?.model?.url) return;
  const shell = createShell({ ariaLabel: `${def.name} 복원`, className: "showcase", options });
  if (!shell) return;
  shell.label.textContent = "기억을 불러오는 중…";
  const [gltf, michuGltf] = await Promise.all([
    withTimeout(loadGLB(def.model.url).catch(() => null), LOAD_TIMEOUT_MS),
    withTimeout(loadGLB(MICHU_URL).catch(() => null), LOAD_TIMEOUT_MS),
  ]);
  shell.label.textContent = "";
  if (shell.finished) return shell.done;
  if (!gltf) { shell.close(); return shell.done; }
  const Leaf = gltf.scene.userData.foliage ? await leafModule() : null; if (shell.finished) return shell.done;
  const { scene, title, sound } = shell;
  sound?.play("whoosh");
  // 쇼케이스는 빛 번짐 없이: 처음 받는 모델과 함께 켜면 첫 몇 초가 까맣게 비는 기기가 있어요. 후광·빛살로 충분히 빛나요.
  addStageLights(scene);

  // 은은한 반사광(실내 환경)으로 재질이 살아 보이게
  const pmrem = new THREE.PMREMGenerator(shell.renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;
  pmrem.dispose();

  // 랜드마크: 회색으로 시작해 아래에서 위로 색이 차올라요
  (def.model.removeNodes || []).forEach((name) => gltf.scene.getObjectByName(name)?.removeFromParent());
  const uniforms = makeColorUniforms(0);
  uniforms.uRise.value = -0.5;
  plantLeaves(gltf.scene, Leaf); addColorControl(gltf.scene, uniforms);
  const { holder, height, core } = fitModel(gltf.scene, 2.2, 2.4, .46);
  scene.add(holder);
  const box = new THREE.Box3().setFromObject(holder);
  const wide = core * 2 < Math.max(box.max.x - box.min.x, box.max.z - box.min.z) * .98, far = Math.max(0.5, Math.hypot(Math.max(box.max.x, -box.min.x), Math.max(box.max.z, -box.min.z)));
  const radius = wide ? Math.max(0.5, core * 1.05) : Math.max(0.5, Math.hypot(box.max.x - box.min.x, box.max.z - box.min.z) / 2);   // 넓은 터는 가운데(core)를 화면에 맞춰요

  // 받침대와 연두빛 테두리 (모델 크기에 맞춰서)
  const pr = Math.max(0.9, radius + 0.3), base = wide ? far + 0.2 : pr;
  const pedestal = new THREE.Mesh(new THREE.CylinderGeometry(base, base * 1.12, 0.3, 64), new THREE.MeshStandardMaterial({ color: 0x2c3a35, roughness: 0.5, metalness: 0.3 }));
  pedestal.position.y = -0.15;
  const rimRing = new THREE.Mesh(new THREE.TorusGeometry(base + 0.02, 0.022, 8, 96), new THREE.MeshBasicMaterial({ color: 0xc7ff58, transparent: true, opacity: 0.4, toneMapped: false }));
  rimRing.rotation.x = Math.PI / 2;
  scene.add(pedestal, rimRing);
  const halo = addHalo(shell, new THREE.Vector3(0, height * 0.55, -1.6), new THREE.Color(0xffd36b), Math.max(5, height * 2.6));

  const { michu } = buildMichu(shell, michuGltf, { height: 0.42, glowScale: 0.8, lampDistance: 3.5, lampIntensity: 6 });

  shell.lookAt.set(0, height * 0.5, 0);
  shell.camDir = () => new THREE.Vector3(0, 0.22, 1).normalize();
  shell.frame(new THREE.Box3(new THREE.Vector3(-pr, -0.3, -radius), new THREE.Vector3(pr, height + 0.45, radius)), 0.15);

  // 셰이더를 미리 준비해 첫 화면이 끊기거나 까맣게 비지 않게
  try { shell.renderer.compile(scene, shell.camera); } catch { /* 준비 못 해도 그리면서 만들어요 */ }
  let nextSpark = SHOW.rise;
  let donePlayed = false;
  const say = makeSay(shell);

  shell.run(SHOW.end, (t) => {
    const rise = easeInOut(phase(t, SHOW.rise, SHOW.riseLen));
    const riseY = -0.2 + rise * (height + 0.5);
    uniforms.uRise.value = riseY;
    holder.rotation.y = t * 0.3;
    // 미추: 나선을 그리며 색이 차오르는 높이를 따라 올라가요
    const a = t * 2.6;
    const r = radius + 0.4;
    const settle = easeInOut(phase(t, SHOW.done, 0.8));
    const spiral = new THREE.Vector3(Math.cos(a) * r, Math.max(0.25, riseY) + 0.08, Math.sin(a) * r);
    const rest = new THREE.Vector3(r * 0.85, height + 0.25, r * 0.5);
    michu.position.copy(spiral.lerp(rest, settle));
    michu.position.y += Math.sin(t * 3) * 0.04;
    michu.rotation.y = settle > 0 ? -0.6 : -a;
    // 색이 차오르는 선을 따라 반짝이
    if (t >= nextSpark && t < SHOW.rise + SHOW.riseLen) {
      const b = Math.random() * Math.PI * 2;
      shell.spawnBurst(new THREE.Vector3(Math.cos(b) * radius * 0.8, riseY, Math.sin(b) * radius * 0.8), 0.05, { ring: false, scale: 0.35 });
      nextSpark += 0.11;
    }
    rimRing.material.opacity = 0.4 + 0.6 * rise;
    halo.set(easeOutCubic(phase(t, SHOW.done - 0.3, 0.9)), t);
    if (!donePlayed && t >= SHOW.done) {
      donePlayed = true;
      shell.spawnBurst(new THREE.Vector3(0, 0, 0), height * 0.8, { ring: true, scale: 1.2 });
      sound?.play("unlock");
    }
    if (t >= SHOW.rise && t < SHOW.title) say("✦ 색을 되찾는 중…");
    else if (t >= SHOW.title && title.hidden) shell.showTitle("LANDMARK RESTORED", def.name, def.caption || def.englishName || "");
  });
  return shell.done;
}

// ── 카드 업그레이드 ─────────────────────────────────────────────────────────
const CARD = { spinEnd: 1.4, title: 1.9, end: 4.8 };

function loadCardImage(id) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = window.INCHEON_GO_CARDS?.imageUrl?.(id) || `./assets/cards/${id}.jpg`;
  });
}

// 둥근 사각형(오래된 브라우저는 그냥 사각형)
function roundedRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  if (ctx.roundRect) ctx.roundRect(x, y, w, h, r); else ctx.rect(x, y, w, h);
}

function rainbowGradient(ctx, x0, y0, x1, y1) {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  ["#ff7b7b", "#ffc46b", "#fff27a", "#9dff8a", "#7fd6ff", "#a98bff", "#ff8fd8"].forEach((c, i, list) => g.addColorStop(i / (list.length - 1), c));
  return g;
}

// 카드 앞면: 금박/무지개 테두리 + 카드 그림 + 이름 + 별
function cardFaceTexture(img, def, tier) {
  const canvas = document.createElement("canvas");
  canvas.width = 512; canvas.height = 716;
  const ctx = canvas.getContext("2d");
  if (tier === "rainbow") ctx.fillStyle = rainbowGradient(ctx, 0, 0, 512, 716);
  else {
    const g = ctx.createLinearGradient(0, 0, 512, 716);
    g.addColorStop(0, "#fff3b8"); g.addColorStop(0.35, "#e0ad2c"); g.addColorStop(0.6, "#fff0a8"); g.addColorStop(1, "#b8860b");
    ctx.fillStyle = g;
  }
  ctx.fillRect(0, 0, 512, 716);
  ctx.fillStyle = "#0f1f1b";
  roundedRect(ctx, 22, 22, 468, 672, 22); ctx.fill();
  ctx.save();
  roundedRect(ctx, 40, 40, 432, 324, 14); ctx.clip();
  if (img) {
    const scale = Math.max(432 / img.naturalWidth, 324 / img.naturalHeight);
    const sw = 432 / scale, sh = 324 / scale;
    ctx.drawImage(img, (img.naturalWidth - sw) / 2, (img.naturalHeight - sh) / 2, sw, sh, 40, 40, 432, 324);
  } else {
    ctx.fillStyle = "#1d3a33"; ctx.fillRect(40, 40, 432, 324);
  }
  ctx.restore();
  ctx.textAlign = "center";
  ctx.fillStyle = "#ffffff";
  ctx.font = "800 46px system-ui, sans-serif";
  ctx.fillText(def.name, 256, 440, 440);
  ctx.fillStyle = "rgba(255,255,255,.6)";
  ctx.font = "600 20px system-ui, sans-serif";
  ctx.fillText(def.englishName || "", 256, 476, 440);
  ctx.fillStyle = tier === "rainbow" ? rainbowGradient(ctx, 150, 0, 362, 0) : "#ffd36b";
  ctx.font = "700 52px system-ui, sans-serif";
  ctx.fillText("★ ★ ★", 256, 560);
  ctx.fillStyle = tier === "rainbow" ? rainbowGradient(ctx, 176, 0, 336, 0) : "#ffd36b";
  roundedRect(ctx, 176, 600, 160, 48, 24); ctx.fill();
  ctx.fillStyle = "#1a1206";
  ctx.font = "900 24px system-ui, sans-serif";
  ctx.fillText(tier === "rainbow" ? "RAINBOW" : "GOLD", 256, 633);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

function cardBackTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 256; canvas.height = 358;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#10231e"; ctx.fillRect(0, 0, 256, 358);
  ctx.strokeStyle = "rgba(199,255,88,.5)"; ctx.lineWidth = 6; ctx.strokeRect(14, 14, 228, 330);
  ctx.fillStyle = "#c7ff58"; ctx.textAlign = "center"; ctx.font = "900 34px system-ui, sans-serif";
  ctx.fillText("INCHEON", 128, 170); ctx.fillText("GO!", 128, 210);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

// 카드 위를 흘러가는 금박/무지개 빛줄기
function sheenTexture(tier) {
  const canvas = document.createElement("canvas");
  canvas.width = 256; canvas.height = 8;
  const ctx = canvas.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 256, 0);
  g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(0.42, "rgba(0,0,0,0)");
  g.addColorStop(0.5, tier === "rainbow" ? "rgba(255,190,255,.9)" : "rgba(255,240,190,.95)");
  g.addColorStop(0.58, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 8);
  const texture = new THREE.CanvasTexture(canvas);
  texture.wrapS = THREE.RepeatWrapping;
  texture.rotation = -0.5;
  texture.center.set(0.5, 0.5);
  return texture;
}

async function playCardUpgrade({ id, tier = "gold" } = {}, options = {}) {
  if (reducedMotion()) return;
  const def = (window.incheonGo?.landmarks || []).find((l) => l.id === id);
  if (!def) return;
  const shell = createShell({ ariaLabel: `${def.name} ${tier === "rainbow" ? "레인보우" : "골드"} 카드`, className: "showcase card-upgrade", options });
  if (!shell) return;
  const img = await withTimeout(loadCardImage(id), 3000);
  if (shell.finished) return shell.done;
  const { scene, title, sound, renderer } = shell;
  sound?.play("riser");
  shell.enableBloom({ strength: 0.4, radius: 0.4, threshold: 0.9, background: 0x050d0b });
  addStageLights(scene);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  pmrem.dispose();

  const rainbow = tier === "rainbow";
  const edge = new THREE.MeshStandardMaterial({ color: rainbow ? 0xf2e9ff : 0xe0ad2c, metalness: 0.9, roughness: 0.25 });
  // 앞면은 그림이 또렷하게: 반사는 조금만
  const front = new THREE.MeshStandardMaterial({ map: cardFaceTexture(img, def, tier), metalness: 0, roughness: 0.55, envMapIntensity: 0.35 });
  const back = new THREE.MeshStandardMaterial({ map: cardBackTexture(), metalness: 0.1, roughness: 0.6 });
  const card = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.24, 0.035), [edge, edge, edge, edge, front, back]);
  const sheenMap = sheenTexture(tier);
  const sheen = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 2.24), new THREE.MeshBasicMaterial({ map: sheenMap, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  sheen.position.z = 0.019;
  card.add(sheen);
  scene.add(card);
  const halo = addHalo(shell, new THREE.Vector3(0, 0, -1.2), new THREE.Color(rainbow ? 0xff9ff0 : 0xffd36b), 6);
  const hue = new THREE.Color();

  shell.lookAt.set(0, 0, 0);
  shell.camDir = () => new THREE.Vector3(0, 0.08, 1).normalize();
  shell.frame(new THREE.Box3(new THREE.Vector3(-0.85, -1.2, -0.1), new THREE.Vector3(0.85, 1.2, 0.1)), 0.15);

  try { renderer.compile(scene, shell.camera); } catch { /* 준비 못 해도 그리면서 만들어요 */ }
  let landed = false;
  let nextSpark = CARD.spinEnd;
  shell.run(CARD.end, (t) => {
    // 위에서 빙글빙글 내려와 앞면을 보여 줘요
    const k = easeOutCubic(phase(t, 0, CARD.spinEnd));
    card.position.y = (1 - k) * 3.2;
    card.rotation.y = (1 - k) * Math.PI * 5 + (t > CARD.spinEnd ? Math.sin((t - CARD.spinEnd) * 1.3) * 0.32 : 0);
    card.rotation.x = Math.sin(t * 0.9) * 0.1;
    sheenMap.offset.x = -((t * 0.55) % 1.6) + 0.8;
    if (rainbow) { hue.setHSL((t * 0.25) % 1, 0.8, 0.7); halo.setColor(hue); }
    halo.set(easeOutCubic(phase(t, CARD.spinEnd - 0.4, 0.8)), t);
    if (!landed && t >= CARD.spinEnd) {
      landed = true;
      shell.spawnBurst(new THREE.Vector3(0, -1.2, 0), 2.4, { ring: true, scale: 1.1 });
      sound?.play("gold");
    }
    if (t >= nextSpark && t < CARD.end - 0.5) {
      shell.spawnBurst(new THREE.Vector3((Math.random() - 0.5) * 2.4, -1.3, (Math.random() - 0.5) * 0.6), 1.6 + Math.random(), { ring: false, scale: 0.45 });
      nextSpark += 0.35;
    }
    if (t >= CARD.title && title.hidden) {
      shell.showTitle(rainbow ? "RAINBOW CARD" : "GOLD CARD", def.name, rainbow ? "모든 빛을 모은 전설의 카드가 되었어요" : "별을 가득 모아 빛나는 카드가 되었어요");
    }
  });
  return shell.done;
}

window.IncheonRestoreCinematic = { play, playOpening, playFinale, playTimePortal, playRegionFlyover, playLanternRelay, playLandmarkShowcase, playCardUpgrade };
