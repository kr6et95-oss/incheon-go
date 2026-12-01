// INCHEON GO! — 범용 3D 랜드마크 레이어
// data/world.js 의 landmarks 설정만 읽어 GLB 를 지도 위에 올립니다.
// 랜드마크마다 따로 코드를 쓸 필요가 없습니다.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const api = window.incheonGo;
if (!api?.colorMap || !window.maplibregl) {
  throw new Error("인천 GO 지도에 3D 랜드마크 레이어를 연결할 수 없습니다.");
}

const map = api.colorMap;
const LAYER_ID = "incheon-go-landmarks-3d";
// 지도 중심에서 이 거리 안에 들어온 랜드마크만 그리고(그리기), 미리 내려받습니다(받기).
const RENDER_RANGE_KM = 30;
const PRELOAD_RANGE_KM = 7;
const PRELOAD_MIN_ZOOM = 12;

const dracoLoader = new DRACOLoader();
dracoLoader.setDecoderPath("https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/libs/draco/gltf/");
const gltfLoader = new GLTFLoader();
gltfLoader.setDRACOLoader(dracoLoader);
gltfLoader.setMeshoptDecoder(MeshoptDecoder);

// 랜드마크 기준점(경위도)을 원점으로, x = 동쪽, y = 위, z = 남쪽, 단위 m 인 좌표계
function getLocalToMercatorMatrix([lng, lat], altitude = 0) {
  const mercator = maplibregl.MercatorCoordinate.fromLngLat([lng, lat], altitude);
  const scale = mercator.meterInMercatorCoordinateUnits();
  return new THREE.Matrix4()
    .makeTranslation(mercator.x, mercator.y, mercator.z)
    .scale(new THREE.Vector3(scale, -scale, scale))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
}

function distanceKm([lng1, lat1], [lng2, lat2]) {
  const rad = Math.PI / 180;
  const x = (lng2 - lng1) * rad * Math.cos(((lat1 + lat2) / 2) * rad);
  const y = (lat2 - lat1) * rad;
  return Math.hypot(x, y) * 6371;
}

function disposeObject(root) {
  root.traverse((object) => {
    if (!object.isMesh) return;
    object.geometry?.dispose();
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    materials.forEach((material) => {
      if (!material) return;
      Object.values(material).forEach((value) => {
        if (value?.isTexture) value.dispose();
      });
      material.dispose();
    });
  });
}

function measure(object) {
  object.updateMatrixWorld(true);
  const bounds = new THREE.Box3().setFromObject(object);
  return { bounds, size: bounds.getSize(new THREE.Vector3()), center: bounds.getCenter(new THREE.Vector3()) };
}

// GLB 를 설정(def.model)에 따라 크기·방향·위치를 맞춰 Group 으로 돌려줍니다.
function prepareModel(gltf, def, renderer) {
  const options = def.model;
  const source = gltf.scene;
  source.name = `${def.englishName || def.id} · source GLB`;

  (options.removeNodes || []).forEach((name) => {
    const node = source.getObjectByName(name);
    if (!node) return;
    node.removeFromParent();
    disposeObject(node);
  });

  const maxAnisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  source.traverse((object) => {
    if (!object.isMesh) return;
    object.castShadow = false;
    object.receiveShadow = false;
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    materials.forEach((material) => {
      if (!material) return;
      if (options.doubleSided !== false) material.side = THREE.DoubleSide;
      if (options.forceOpaque) {
        material.transparent = false;
        material.opacity = 1;
        material.depthWrite = true;
      }
      for (const key of ["map", "normalMap", "roughnessMap", "metalnessMap", "emissiveMap"]) {
        if (material[key]) material[key].anisotropy = maxAnisotropy;
      }
      material.needsUpdate = true;
    });
  });

  let { size } = measure(source);
  if (
    (options.alignLongAxis === "z" && size.x > size.z) ||
    (options.alignLongAxis === "x" && size.z > size.x)
  ) {
    source.rotation.y += Math.PI / 2;
    ({ size } = measure(source));
  }

  const fit = options.fit || "height";
  const heightScale = size.y > 0 ? def.height / size.y : 1;
  if (fit === "height") {
    source.scale.multiplyScalar(heightScale);
  } else if (fit === "height-only") {
    source.scale.y *= heightScale;
  } else if (fit === "footprint") {
    const [width, depth] = options.footprint || [size.x * heightScale, size.z * heightScale];
    const planScale = Math.min(width / size.x, depth / size.z);
    source.scale.set(source.scale.x * planScale, source.scale.y * heightScale, source.scale.z * planScale);
  }

  const fitted = measure(source);
  if (options.recenter !== false) {
    source.position.x -= fitted.center.x;
    source.position.z -= fitted.center.z;
  }
  source.position.y += -fitted.bounds.min.y + (options.groundOffset || 0);

  const root = new THREE.Group();
  root.name = `${def.englishName || def.id} · fitted landmark`;
  root.add(source);
  root.rotation.y = -THREE.MathUtils.degToRad(options.headingDeg || 0);
  const [east, north] = options.offsetMeters || [0, 0];
  root.position.set(east, 0, -north);
  root.userData.groundY = 0;
  root.userData.fittedSize = fitted.size.toArray();
  return root;
}

// 3D 모델이 아직 없는 랜드마크에 세우는 "기억 결정". 모델을 심을 자리를 알려 줍니다.
function createPlaceholder(def) {
  const height = Math.max(def.height || 0, 28);
  const radius = Math.max(4, height * 0.09);
  const root = new THREE.Group();
  root.name = `${def.englishName || def.id} · placeholder`;

  const crystalMaterial = new THREE.MeshStandardMaterial({
    color: 0xc7ff58,
    emissive: 0x6f9a1e,
    emissiveIntensity: 0.9,
    roughness: 0.25,
    metalness: 0.1,
    transparent: true,
    opacity: 0.78,
  });
  const crystal = new THREE.Mesh(new THREE.CylinderGeometry(radius * 0.35, radius, height, 6), crystalMaterial);
  crystal.position.y = height / 2;
  root.add(crystal);

  const cap = new THREE.Mesh(new THREE.ConeGeometry(radius * 0.35, radius * 0.9, 6), crystalMaterial);
  cap.position.y = height + radius * 0.45;
  root.add(cap);

  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(radius * 1.9, Math.max(0.5, radius * 0.1), 8, 48),
    new THREE.MeshBasicMaterial({ color: 0xc7ff58, transparent: true, opacity: 0.85 })
  );
  ring.rotation.x = Math.PI / 2;
  ring.position.y = 0.6;
  root.add(ring);

  root.userData.groundY = 0;
  root.userData.placeholder = true;
  return root;
}

const entries = api.landmarks.map((def) => ({
  def,
  matrix: getLocalToMercatorMatrix(def.center),
  root: null,
  status: "idle", // idle → loading → ready | placeholder
  restored: Boolean(api.isLandmarkRestored(def.id)),
  revealStartedAt: null,
}));
const entryById = new Map(entries.map((entry) => [entry.def.id, entry]));

const landmarkLayer = {
  id: LAYER_ID,
  type: "custom",
  renderingMode: "3d",
  onAdd(layerMap, gl) {
    this.map = layerMap;
    this.camera = new THREE.Camera();
    this.scene = new THREE.Scene();

    this.scene.add(new THREE.AmbientLight(0xe2ece8, 1.8));
    this.scene.add(new THREE.HemisphereLight(0xecf9ff, 0x59615a, 2));
    const keyLight = new THREE.DirectionalLight(0xfff5df, 2.25);
    keyLight.position.set(-90, 130, 95);
    this.scene.add(keyLight);
    const fillLight = new THREE.DirectionalLight(0x9fd8ef, 1.05);
    fillLight.position.set(75, 45, -80);
    this.scene.add(fillLight);

    this.renderer = new THREE.WebGLRenderer({
      canvas: layerMap.getCanvas(),
      context: gl,
      antialias: true,
    });
    this.renderer.autoClear = false;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.25;

    entries.forEach((entry) => {
      if (entry.root) this.scene.add(entry.root);
    });
    preloadNearbyModels();
  },
  render(gl, args) {
    const matrixArray = args.defaultProjectionData?.mainMatrix || args.projectionMatrix;
    if (!matrixArray) return;
    const mapCenter = this.map.getCenter().toArray();
    const visible = entries.filter(
      (entry) => entry.root && entry.restored && distanceKm(mapCenter, entry.def.center) <= RENDER_RANGE_KM
    );
    entries.forEach((entry) => {
      if (entry.root) entry.root.visible = false;
    });
    if (visible.length === 0) return;

    const mapMatrix = new THREE.Matrix4().fromArray(matrixArray);
    const now = performance.now();
    this.renderer.resetState();
    // 랜드마크 자리에 남은 지도 깊이값을 지워 모델이 가려지지 않게 합니다.
    this.renderer.clearDepth();

    visible.forEach((entry) => {
      const { root, def } = entry;
      let exposure = 1.25;
      if (entry.revealStartedAt !== null) {
        const progress = Math.min(1, (now - entry.revealStartedAt) / 2300);
        const eased = 1 - Math.pow(1 - progress, 3);
        const rise = Math.min(10, Math.max(3, def.height * 0.4));
        root.position.y = root.userData.groundY - (1 - eased) * rise;
        exposure = 0.48 + eased * 0.77;
        if (progress < 1) this.map.triggerRepaint();
        else entry.revealStartedAt = null;
      } else {
        root.position.y = root.userData.groundY;
      }

      root.visible = true;
      this.camera.projectionMatrix.copy(mapMatrix).multiply(entry.matrix);
      this.renderer.toneMappingExposure = exposure;
      this.renderer.render(this.scene, this.camera);
      root.visible = false;
    });
  },
  onRemove() {
    entries.forEach((entry) => {
      if (entry.root) disposeObject(entry.root);
    });
    dracoLoader.dispose();
    this.renderer?.dispose();
  },
};

function attachRoot(entry, root, status) {
  entry.root = root;
  entry.status = status;
  root.visible = false;
  landmarkLayer.scene?.add(root);
  map.getContainer().dataset[`landmark_${entry.def.id.replace(/-/g, "_")}`] = status;
  map.triggerRepaint();
}

function loadLandmark(entry) {
  if (entry.status !== "idle" || !landmarkLayer.renderer) return;
  const { def } = entry;
  if (!def.model?.url) {
    attachRoot(entry, createPlaceholder(def), "placeholder");
    return;
  }
  entry.status = "loading";
  gltfLoader.load(
    new URL(def.model.url, document.baseURI).href,
    (gltf) => {
      try {
        attachRoot(entry, prepareModel(gltf, def, landmarkLayer.renderer), "ready");
      } catch (error) {
        console.error(`${def.name} 모델을 배치하지 못했습니다.`, error);
        attachRoot(entry, createPlaceholder(def), "placeholder");
      }
    },
    undefined,
    (error) => {
      console.error(`${def.name} GLB 를 불러오지 못했습니다. 임시 표시로 대신합니다.`, error);
      attachRoot(entry, createPlaceholder(def), "placeholder");
    }
  );
}

// 해방된 랜드마크는 바로, 잠긴 랜드마크는 카메라가 가까이 왔을 때 미리 받아 둡니다.
// (휴대폰·태블릿에서 처음부터 수십 MB 를 받지 않도록)
function preloadNearbyModels() {
  if (!landmarkLayer.renderer) return;
  const mapCenter = map.getCenter().toArray();
  const zoom = map.getZoom();
  entries.forEach((entry) => {
    if (entry.status !== "idle") return;
    const near = zoom >= PRELOAD_MIN_ZOOM && distanceKm(mapCenter, entry.def.center) <= PRELOAD_RANGE_KM;
    const nearAndVisible = distanceKm(mapCenter, entry.def.center) <= RENDER_RANGE_KM;
    if ((entry.restored && nearAndVisible) || near) loadLandmark(entry);
  });
}

function setLandmarkState(id, restored, reveal) {
  const entry = entryById.get(id);
  if (!entry) return;
  entry.restored = Boolean(restored);
  entry.revealStartedAt = entry.restored && reveal ? performance.now() : null;
  if (entry.restored) loadLandmark(entry);
  map.triggerRepaint();
}

function install() {
  if (map.getLayer(LAYER_ID)) return;
  // 도로·POI 글자가 건물 위에 그려지지 않도록 가장 위에 올립니다.
  map.addLayer(landmarkLayer);
  map.on("moveend", preloadNearbyModels);
}

window.addEventListener("incheon-go:landmark-state", (event) => {
  setLandmarkState(event.detail?.id, event.detail?.restored, event.detail?.reveal);
});

window.incheonGo3D = {
  layerId: LAYER_ID,
  entries,
  getEntry: (id) => entryById.get(id),
};

if (map.loaded()) install();
else map.once("load", install);
