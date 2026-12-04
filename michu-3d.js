// INCHEON GO! — 지도 위의 3D 미추
// 시간 등불지기 미추가 다음에 갈 곳(풀 수 있는 미션의 랜드마크) 위에 둥실 떠서 길을 안내합니다.
// 모델: assets/michu/michu.glb (Tripo 로 만든 모델). 화면에서 늘 비슷한 크기로 보이도록 줌에 맞춰 크기를 바꿉니다.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const api = window.incheonGo;
const map = api?.colorMap;
const LAYER_ID = "incheon-go-michu-3d";
const PIXELS_TALL = 96; // 화면에서 미추 키(픽셀)

if (map) {
  let target = null, model = null, glow = null;
  const layer = {
    id: LAYER_ID, type: "custom", renderingMode: "3d",
    onAdd(m, gl) {
      this.map = m; this.camera = new THREE.Camera(); this.scene = new THREE.Scene();
      this.scene.add(new THREE.HemisphereLight(0xfffbe8, 0x5a6656, 2.4));
      const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-1, 2, 1.5); this.scene.add(key);
      this.renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: true });
      this.renderer.autoClear = false; this.renderer.outputColorSpace = THREE.SRGBColorSpace;
      glow = new THREE.PointLight(0xffd36b, 3, 3); glow.position.set(0, 0.45, 0.2); this.scene.add(glow);
      new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(new URL("./assets/michu/michu.glb?v=1", document.baseURI).href, (gltf) => {
        const root = gltf.scene; const box = new THREE.Box3().setFromObject(root); const size = box.getSize(new THREE.Vector3()); const c = box.getCenter(new THREE.Vector3());
        root.position.sub(c); root.position.y += size.y / 2;
        const holder = new THREE.Group(); holder.scale.setScalar(1 / size.y); holder.add(root);
        model = new THREE.Group(); model.add(holder); this.scene.add(model); m.triggerRepaint();
      });
    },
    render(gl, args) {
      const matrixArray = args.defaultProjectionData?.mainMatrix || args.projectionMatrix;
      if (!model || !target || !matrixArray || !document.body.classList.contains("game-active")) return;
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
      this.camera.projectionMatrix = new THREE.Matrix4().fromArray(matrixArray).multiply(local);
      this.renderer.resetState(); this.renderer.clearDepth(); this.renderer.render(this.scene, this.camera);
      this.map.triggerRepaint();
    },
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
    map.triggerRepaint();
  };
  const install = () => { if (!map.getLayer(LAYER_ID)) map.addLayer(layer); update(); };
  if (map.loaded()) install(); else map.once("load", install);
  window.addEventListener("incheon-go:progress", update);
  window.addEventListener("incheon-go:guide", update);
  setInterval(update, 4000);
}
