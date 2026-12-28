// INCHEON GO! — 지도 위의 3D 미추
// 시간 등불지기 미추가 다음에 갈 곳(풀 수 있는 미션의 랜드마크) 위에 둥실 떠서 길을 안내합니다.
// 모델: assets/michu/michu.glb (Tripo 로 만든 모델). 화면에서 늘 비슷한 크기로 보이도록 줌에 맞춰 크기를 바꿉니다.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
// 지도가 화면 가득 다른 것에 가려져 있으면(걷기·아트홀·연출·카드 3D·도감) 지도를 일부러 다시 그리지 않아요 — 폰 배터리·발열
const mapCovered = () => {
  const b = document.body.classList;
  if (b.contains("walk-open") || b.contains("hall-open") || b.contains("transit-live") || b.contains("transit-riding")) return true;
  if (document.querySelector(".restore-cine, .card3d-overlay.show")) return true;
  const album = document.getElementById("album-modal");
  return Boolean(album && !album.hidden);
};


const api = window.incheonGo;
const map = api?.colorMap;
const LAYER_ID = "incheon-go-michu-3d";
const PIXELS_TALL = 96; // 화면에서 미추 키(픽셀)
const COARSE = matchMedia("(pointer: coarse)").matches;

// 둥근 빛 그림(반짝이·바닥 빛무리에 같이 씀)
function radialTexture(stops) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d");
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  stops.forEach(([at, color]) => g.addColorStop(at, color));
  ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(canvas);
}
const SPARKLES = 26;

if (map) {
  let target = null, model = null, glow = null, sparkles = null, ground = null;
  // 미추는 지도 위에 얹은 작은 그림판에 따로 그려요(2026-12-28). 예전에는 미추가 둥실거릴 때마다(1초에 30번) 지도 전체와 랜드마크를 모두 다시 그려서, 가만히 있어도 지도가 무거웠어요.
  // 지도를 그릴 때 쓴 행렬을 받아 두었다가 그 가운데 미추 둘레만 잘라 그려서, 보이는 모습과 자리는 전과 똑같아요.
  const BOX_W = Math.round(PIXELS_TALL * 4.4), BOX_H = Math.round(PIXELS_TALL * 5), UP = PIXELS_TALL * 2.9, board = document.createElement("canvas"), crop = new THREE.Matrix4(); let seen = null, shown = false;
  board.className = "michu-board"; board.style.cssText = `position:absolute;left:0;top:0;width:${BOX_W}px;height:${BOX_H}px;pointer-events:none;visibility:hidden;will-change:transform`;
  const show = (on) => { if (shown !== on) { shown = on; board.style.visibility = on ? "visible" : "hidden"; } };
  const layer = {
    id: LAYER_ID, type: "custom", renderingMode: "3d",
    onAdd(m, gl) {
      this.map = m; this.camera = new THREE.Camera(); this.scene = new THREE.Scene();
      this.scene.add(new THREE.HemisphereLight(0xfffbe8, 0x5a6656, 2.4));
      const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-1, 2, 1.5); this.scene.add(key);
      m.getContainer().appendChild(board); this.renderer = new THREE.WebGLRenderer({ canvas: board, antialias: true, alpha: true });
      this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, COARSE ? 1.5 : 2)); this.renderer.setSize(BOX_W, BOX_H, false); this.renderer.autoClear = false; this.renderer.outputColorSpace = THREE.SRGBColorSpace;
      glow = new THREE.PointLight(0xffd36b, 3, 3); glow.position.set(0, 0.45, 0.2); this.scene.add(glow);
      new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(new URL("./assets/michu/michu.glb?v=1", document.baseURI).href, (gltf) => {
        const root = gltf.scene; const box = new THREE.Box3().setFromObject(root); const size = box.getSize(new THREE.Vector3()); const c = box.getCenter(new THREE.Vector3());
        root.position.sub(c); root.position.y += size.y / 2;
        const holder = new THREE.Group(); holder.scale.setScalar(1 / size.y); holder.add(root);
        model = new THREE.Group(); model.add(holder); this.scene.add(model);
        // 등불 둘레를 맴도는 반짝이 (미추 키 = 1 인 좌표계)
        const positions = new Float32Array(SPARKLES * 3), colors = new Float32Array(SPARKLES * 4);
        const geo = new THREE.BufferGeometry();
        geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
        geo.setAttribute("color", new THREE.BufferAttribute(colors, 4));
        sparkles = new THREE.Points(geo, new THREE.PointsMaterial({
          size: 9 * Math.min(2, window.devicePixelRatio || 1), sizeAttenuation: false, vertexColors: true,
          map: radialTexture([[0, "rgba(255,255,255,1)"], [0.35, "rgba(255,255,255,.7)"], [1, "rgba(255,255,255,0)"]]),
          transparent: true, depthWrite: false,
        }));
        sparkles.userData.seeds = Array.from({ length: SPARKLES }, (_, i) => ({
          phase: (i / SPARKLES) * Math.PI * 2, speed: 0.6 + Math.random() * 0.9, radius: 0.5 + Math.random() * 0.35,
          y: 0.15 + Math.random() * 0.8, twinkle: 2 + Math.random() * 4, warm: Math.random(),
        }));
        model.add(sparkles);
        this.paint();
      });
      // 바닥 빛무리: 미추가 가리키는 곳 땅 위에 은은하게 퍼지는 빛 + 퍼져 나가는 고리
      this.groundScene = new THREE.Scene();
      const disc = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshBasicMaterial({
        map: radialTexture([[0, "rgba(200,245,96,.75)"], [0.45, "rgba(200,245,96,.32)"], [1, "rgba(200,245,96,0)"]]),
        transparent: true, depthWrite: false,
      }));
      const pulse = new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 64), new THREE.MeshBasicMaterial({ color: 0xb6ee3c, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
      [disc, pulse].forEach((mesh) => { mesh.rotation.x = -Math.PI / 2; mesh.position.y = 0.5; this.groundScene.add(mesh); });
      ground = { disc, pulse };
    },
    render(gl, args) { const M = args.defaultProjectionData?.mainMatrix || args.projectionMatrix; if (M) { seen = Array.from(M); this.paint(); } },
    paint() {
      const matrixArray = seen; if (!this.tick) this.again();
      if (!model || !target || !matrixArray || !document.body.classList.contains("game-active") || document.body.classList.contains("walk-open")) { show(false); return; } // 걸어 보기 화면이 지도를 덮는 동안은 쉬어요
      const box = this.map.getContainer(), W = box.clientWidth, H = box.clientHeight, at = this.map.project(target), left = Math.round(at.x - BOX_W / 2), top = Math.round(at.y - UP);
      if (!(left < W && top < H && left + BOX_W > 0 && top + BOX_H > 0)) { show(false); return; } board.style.transform = `translate(${left}px, ${top}px)`; show(true);
      crop.set(W / BOX_W, 0, 0, (W - 2 * left) / BOX_W - 1, 0, H / BOX_H, 0, 1 - (H - 2 * top) / BOX_H, 0, 0, 1, 0, 0, 0, 0, 1);
      const zoom = this.map.getZoom(); const lat = target[1];
      const metersPerPixel = (40075016.686 * Math.cos((lat * Math.PI) / 180)) / (512 * 2 ** zoom);
      const height = PIXELS_TALL * metersPerPixel; const t = performance.now() / 1000;
      const lift = height * (1.4 + 0.18 * Math.sin(t * 2.2));
      const merc = maplibregl.MercatorCoordinate.fromLngLat(target, lift);
      const scale = merc.meterInMercatorCoordinateUnits();
      const local = new THREE.Matrix4().makeTranslation(merc.x, merc.y, merc.z)
        .scale(new THREE.Vector3(scale, -scale, scale)).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
      model.scale.setScalar(height);
      // 카메라 쪽을 바라보며 살짝 흔들립니다.
      model.rotation.y = (-this.map.getBearing() * Math.PI) / 180 + Math.sin(t * 1.3) * 0.35;
      model.rotation.z = Math.sin(t * 1.7) * 0.06;
      glow.intensity = 2.5 + Math.sin(t * 3) * 0.8; glow.position.y = 0.45 * height; glow.distance = 3 * height;
      if (sparkles) {
        const pos = sparkles.geometry.attributes.position.array, col = sparkles.geometry.attributes.color.array;
        sparkles.userData.seeds.forEach((s, i) => {
          const a = s.phase + t * s.speed;
          pos[i * 3] = Math.cos(a) * s.radius;
          pos[i * 3 + 1] = s.y + Math.sin(t * 1.3 + s.phase) * 0.08;
          pos[i * 3 + 2] = Math.sin(a) * s.radius;
          col[i * 4] = 1; col[i * 4 + 1] = 0.72 + 0.2 * s.warm; col[i * 4 + 2] = 0.12 + 0.3 * s.warm;
          col[i * 4 + 3] = 0.35 + 0.65 * Math.max(0, Math.sin(t * s.twinkle + s.phase * 3));
        });
        sparkles.geometry.attributes.position.needsUpdate = true;
        sparkles.geometry.attributes.color.needsUpdate = true;
      }
      const mapMatrix = new THREE.Matrix4().fromArray(matrixArray).premultiply(crop);
      this.renderer.clear();
      // 바닥 빛무리 (땅 높이)
      if (ground) {
        const base = maplibregl.MercatorCoordinate.fromLngLat(target, 0);
        const bs = base.meterInMercatorCoordinateUnits();
        const groundLocal = new THREE.Matrix4().makeTranslation(base.x, base.y, base.z)
          .scale(new THREE.Vector3(bs, -bs, bs)).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
        const r = height * 0.95;
        ground.disc.scale.setScalar(r * (1 + 0.06 * Math.sin(t * 2.2)));
        const p = (t * 0.5) % 1;
        ground.pulse.scale.setScalar(r * (0.5 + p * 1.6));
        ground.pulse.material.opacity = (1 - p) * 0.7;
        this.camera.projectionMatrix = mapMatrix.clone().multiply(groundLocal);
        this.renderer.render(this.groundScene, this.camera); this.renderer.clearDepth();
      }
      this.camera.projectionMatrix = mapMatrix.multiply(local);
      this.renderer.render(this.scene, this.camera);
    },
    // 미추가 둥실거리도록 제 그림판만 1초에 30번(터치 기기 24번) 다시 그려요. 지도가 가려져 있으면 0.4초마다 살펴보다가, 걷히면 이어서 둥실거려요
    again() { const hid = document.hidden || mapCovered(); this.tick = setTimeout(() => { this.tick = 0; if (document.hidden || mapCovered()) { this.again(); return; } requestAnimationFrame(() => this.paint()); }, hid ? 400 : shown ? (COARSE ? 42 : 33) : 200); },
  };
  // 말풍선: 다음에 풀 기억(미션) 이름을 보여 주고, 누르면 그 미션을 엽니다.
  const bubble = document.createElement("button");
  bubble.type = "button";
  bubble.className = "michu-bubble";
  bubble.hidden = true;
  map.getContainer().appendChild(bubble);
  let info = null;
  bubble.addEventListener("click", (e) => { e.stopPropagation(); if (info) api.openGuideMission?.(info.id); });
  const placeBubble = () => {
    const show = Boolean(target && info && document.body.classList.contains("game-active") && !document.querySelector(".quiz-modal:not([hidden]), #story-box:not([hidden])"));
    bubble.hidden = !show;
    if (!show) return;
    const p = map.project(target);
    const rect = map.getContainer().getBoundingClientRect();
    const inView = p.x > 20 && p.y > 60 && p.x < rect.width - 20 && p.y < rect.height + 40;
    bubble.hidden = !inView;
    bubble.style.transform = `translate(${Math.round(p.x)}px, ${Math.round(p.y - PIXELS_TALL * 2.35)}px) translate(-50%, -100%)`;
  };
  map.on("move", placeBubble);
  const update = () => {
    target = api.getGuideTarget?.() || null;
    info = api.getGuideInfo?.() || null;
    if (info) bubble.innerHTML = `<small>다음 기억 · ${info.place}</small><b>${info.title.replace(/[<>&]/g, "")}</b>`;
    placeBubble();
  };
  const install = () => { if (!map.getLayer(LAYER_ID)) map.addLayer(layer); update(); };
  if (map.loaded()) install(); else map.once("load", install);
  window.addEventListener("incheon-go:progress", update);
  window.addEventListener("incheon-go:guide", update);
  setInterval(update, 4000);
}
