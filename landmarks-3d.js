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
const RESTORED_LOAD_MIN_ZOOM = 11; // 이보다 멀리서 보면 모델이 몇 픽셀이라 받지 않습니다
// 해 그림자: 이 거리·확대 안의 랜드마크만 진짜 그림자를 그립니다(멀리 있는 건 작게 보여 차이가 없음).
const SUN_DIRECTION = new THREE.Vector3(-90, 130, 95).normalize(); // 해 방향(남서쪽 위에서 비춤)
// 휴대폰·태블릿은 그림자 지도를 작게, 그리는 거리를 짧게 해서 느려지지 않게 합니다.
const LOW_POWER = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
const SHADOW_RANGE_KM = LOW_POWER ? 1.2 : 3;
const SHADOW_MIN_ZOOM = LOW_POWER ? 15 : 14;
// 아주 큰 모형(model.map = 가벼운 지도용 모형, tools/map_lod.py)은 멀리서는 가벼운 것을, 이 확대 이상 다가가면 원래 모형을 그려요.
// 원래 모형은 DETAIL_DROP_ZOOM 아래로 멀어지거나 지도 가운데가 3 km 넘게 떠나면 내려놓아(메모리 비우기) 다시 가벼운 것만 둬요.
const DETAIL_ZOOM = 17;
const DETAIL_DROP_ZOOM = 16;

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

// 그리는 행렬(M: 모형 미터 → 화면)에서 눈 자리를 되찾아 카메라에 둬요. 눈이 모형 원점에 있는 셈으로 두면 잔디·유리의 반짝임이 엉뚱한 곳에서 빛나요.
const eyeInverse = new THREE.Matrix4(), eyeAt = new THREE.Vector4(), eyeShift = new THREE.Matrix4();
function aimCamera(camera, M) {
  eyeAt.set(0, 0, 1, 0).applyMatrix4(eyeInverse.copy(M).invert());   // 눈은 화면 좌표에서 x = y = w = 0 인 점
  const w = eyeAt.w, ok = Math.abs(w) > 1e-12 && Number.isFinite(eyeAt.x / w) && Number.isFinite(eyeAt.y / w) && Number.isFinite(eyeAt.z / w);
  if (ok) camera.position.set(eyeAt.x / w, eyeAt.y / w, eyeAt.z / w); else camera.position.set(0, 0, 0);
  camera.projectionMatrix.copy(M).multiply(eyeShift.makeTranslation(camera.position.x, camera.position.y, camera.position.z));
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert(); camera.updateMatrixWorld();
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
    if (object.userData.leaf) {   // 나뭇잎 모양과 재질은 모든 랜드마크가 나눠 써요: 함께 쓰는 것은 떼어 두고 이 나무들만의 자료(나무껍질 색·종류·자리)를 놓아줘요
      const g = object.geometry; for (const name of Object.keys(g.attributes)) if (name !== "barkTint" && name !== "kindK") g.deleteAttribute(name); g.setIndex(null); g.dispose(); object.dispose(); return;
    }
    object.geometry?.dispose();
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    materials.forEach((material) => {
      if (!material) return;
      Object.values(material).forEach((value) => {
        if (value?.isTexture && value !== shadowTexture) value.dispose();   // 바닥 그림자 그림은 모든 랜드마크가 나눠 써요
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

let shadowTexture = null;
function getShadowTexture() {
  if (shadowTexture) return shadowTexture;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const context = canvas.getContext("2d");
  const gradient = context.createRadialGradient(64, 64, 8, 64, 64, 64);
  gradient.addColorStop(0, "rgba(8,20,16,.85)");
  gradient.addColorStop(0.55, "rgba(8,20,16,.38)");
  gradient.addColorStop(1, "rgba(8,20,16,0)");
  context.fillStyle = gradient;
  context.fillRect(0, 0, 128, 128);
  shadowTexture = new THREE.CanvasTexture(canvas);
  return shadowTexture;
}

// 해방되는 순간 하늘로 솟는 빛기둥
function createBeam(def) {
  const height = Math.max(def.height * 2.4, 160);
  const radius = Math.max(10, Math.min(60, def.height * 0.28));
  const beam = new THREE.Mesh(
    new THREE.CylinderGeometry(radius * 0.55, radius, height, 32, 1, true),
    new THREE.MeshBasicMaterial({
      color: 0xdcff8a,
      transparent: true,
      opacity: 0,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      side: THREE.DoubleSide,
    })
  );
  beam.position.y = height / 2;
  beam.visible = false;
  return beam;
}

// 해방되는 순간: 땅을 따라 퍼지는 빛의 물결 두 겹 + 소용돌이치며 솟는 빛 알갱이
let sparkTexture = null;
function getSparkTexture() {
  if (sparkTexture) return sparkTexture;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 64;
  const context = canvas.getContext("2d");
  const gradient = context.createRadialGradient(32, 32, 0, 32, 32, 32);
  gradient.addColorStop(0, "rgba(255,255,255,1)");
  gradient.addColorStop(0.3, "rgba(255,255,255,.6)");
  gradient.addColorStop(1, "rgba(255,255,255,0)");
  context.fillStyle = gradient;
  context.fillRect(0, 0, 64, 64);
  sparkTexture = new THREE.CanvasTexture(canvas);
  return sparkTexture;
}
const SPARK_COUNT = 140;
function createRevealFx(def) {
  const height = Math.max(def.height || 0, 40);
  const base = Math.max(18, Math.min(90, height * 0.45));
  const group = new THREE.Group();
  const rings = [0, 0.18].map((delay) => {
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.8, 1, 96),
      new THREE.MeshBasicMaterial({ color: 0xa8e82a, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 1;
    ring.userData.delay = delay;
    group.add(ring);
    return ring;
  });
  const positions = new Float32Array(SPARK_COUNT * 3);
  const colors = new Float32Array(SPARK_COUNT * 4);
  const seeds = Array.from({ length: SPARK_COUNT }, () => ({
    angle: Math.random() * Math.PI * 2,
    radius: base * (0.2 + Math.random() * 0.9),
    rise: height * (1.2 + Math.random() * 1.6),
    delay: Math.random() * 0.35,
    spin: (Math.random() < 0.5 ? -1 : 1) * (1.2 + Math.random() * 1.8),
    warm: Math.random(),
  }));
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute("color", new THREE.BufferAttribute(colors, 4)); // 네 번째 값 = 투명도
  const sparks = new THREE.Points(geometry, new THREE.PointsMaterial({
    // 지도 카메라에서는 거리별 크기 계산이 맞지 않아 화면 픽셀 크기로 그립니다.
    size: 11 * Math.min(2, window.devicePixelRatio || 1), sizeAttenuation: false, map: getSparkTexture(), vertexColors: true,
    transparent: true, depthWrite: false, toneMapped: false,
  }));
  group.add(sparks);
  group.userData = { rings, sparks, seeds, base };
  group.visible = false;
  return group;
}
const lime = new THREE.Color(0xb8f03a), amber = new THREE.Color(0xffc83d), mixColor = new THREE.Color();
function updateRevealFx(fx, progress) {
  const { rings, sparks, seeds, base } = fx.userData;
  rings.forEach((ring) => {
    const p = Math.max(0, Math.min(1, (progress - ring.userData.delay) / 0.7));
    ring.scale.setScalar(base * (0.4 + p * 4.2));
    ring.material.opacity = p > 0 ? (1 - p) * 0.9 : 0;
  });
  const positions = sparks.geometry.attributes.position.array;
  const colors = sparks.geometry.attributes.color.array;
  seeds.forEach((s, i) => {
    const p = Math.max(0, Math.min(1, (progress - s.delay) / (1 - s.delay)));
    const eased = 1 - Math.pow(1 - p, 2);
    const angle = s.angle + eased * s.spin;
    const radius = s.radius * (1 + eased * 0.5);
    positions[i * 3] = Math.cos(angle) * radius;
    positions[i * 3 + 1] = eased * s.rise;
    positions[i * 3 + 2] = Math.sin(angle) * radius;
    const k = Math.sin(p * Math.PI);
    // 밝은 지도 위에서도 보이도록 더하기(가산) 대신 보통 섞기 + 알갱이별 투명도
    mixColor.copy(lime).lerp(amber, s.warm);
    colors[i * 4] = mixColor.r; colors[i * 4 + 1] = mixColor.g; colors[i * 4 + 2] = mixColor.b; colors[i * 4 + 3] = k;
  });
  sparks.geometry.attributes.position.needsUpdate = true;
  sparks.geometry.attributes.color.needsUpdate = true;
}

// AI(Tripo)로 만든 모델은 그림 한 장에 색만 있고 모든 면이 똑같이 무광입니다.
// 그림 색과 면 방향을 보고 '반짝임 지도'(거칠기·금속)를 만들어 붙입니다. 파일은 그대로 둡니다.
//  - 늘: 위를 보는 회색·청회색 면(기와·슬레이트 지붕)에 은은한 윤기
//  - "glass": 벽(세로 면)의 하늘빛·검푸른 부분(창문)을 유리처럼
//  - "bronze": 어두운 청동색을 금속처럼(동상)
// 법선 없이 온(코드로 만든) 모델은 면 방향이 제각각이에요(평평한 지붕·마당 윗면이 아래를 보는 등).
// 그러면 그림자 계산이 면 안쪽을 들여다봐서 지붕·바닥에 줄무늬가 생겨요. 모든 삼각형을 해 쪽으로 돌려 두고 법선을 다시 만들어요.
// 양면 재질이라 보이는 모습·밝기는 그대로예요(해를 등진 면은 어차피 그늘이에요).
function faceSun(root, meshes) {
  if (!meshes.length) return;
  root.updateMatrixWorld(true);
  const m3 = new THREE.Matrix3(), sun = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const get = ["getX", "getY", "getZ", "getW"], set = ["setX", "setY", "setZ", "setW"];
  const done = new Set();
  for (const mesh of meshes) {
    const g = mesh.geometry, pos = g?.attributes.position;
    if (!pos || done.has(g)) continue;
    done.add(g);
    sun.copy(SUN_DIRECTION).applyMatrix3(m3.setFromMatrix4(mesh.matrixWorld).invert());
    const index = g.index, count = (index ? index.count : pos.count) / 3;
    let flipped = 0;
    for (let t = 0; t < count; t++) {
      const i0 = index ? index.getX(3 * t) : 3 * t, i1 = index ? index.getX(3 * t + 1) : 3 * t + 1, i2 = index ? index.getX(3 * t + 2) : 3 * t + 2;
      a.fromBufferAttribute(pos, i0); b.fromBufferAttribute(pos, i1).sub(a); c.fromBufferAttribute(pos, i2).sub(a);
      if (b.cross(c).dot(sun) >= 0) continue;
      flipped++;
      if (index) { index.setX(3 * t + 1, i2); index.setX(3 * t + 2, i1); continue; }
      for (const attr of Object.values(g.attributes)) {
        for (let k = 0; k < attr.itemSize; k++) { const v = attr[get[k]](i1); attr[set[k]](i1, attr[get[k]](i2)); attr[set[k]](i2, v); }
      }
    }
    if (!flipped) continue;
    if (index) index.needsUpdate = true; else for (const attr of Object.values(g.attributes)) attr.needsUpdate = true;
    g.deleteAttribute("normal");
    g.computeVertexNormals();
  }
}

// 법선을 담아 온 코드 모형(tools/glbkit.py, 2026-12-12~: 둥근 곳은 매끈한 법선)도 면 방향이 제각각이라 같은 줄무늬가 생겨요.
// 법선을 다시 만들면 매끈함이 사라지니, 해를 등진 삼각형은 감은 방향을 뒤집으면서 그 모서리 법선도 거꾸로 돌려요(양면 재질이라 밝기는 그대로).
// 뒤집는 삼각형과 그대로인 삼각형이 나눠 쓰는 꼭짓점은 하나 더 만들어 따로 줘요.
function faceSunKeepNormals(root, meshes) {
  if (!meshes.length) return;
  root.updateMatrixWorld(true);
  const m3 = new THREE.Matrix3(), sun = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const raw = (attr) => (attr.isInterleavedBufferAttribute
    ? { arr: attr.data.array, stride: attr.data.stride, off: attr.offset }
    : { arr: attr.array, stride: attr.itemSize, off: 0 });
  const done = new Set();
  for (const mesh of meshes) {
    const g = mesh.geometry, pos = g?.attributes.position, index = g?.index;
    if (!pos || !index || !g.attributes.normal || done.has(g)) continue;
    done.add(g);
    sun.copy(SUN_DIRECTION).applyMatrix3(m3.setFromMatrix4(mesh.matrixWorld).invert());
    const ix = index.array, nt = index.count / 3, nv = pos.count;
    const flip = new Uint8Array(nt), useF = new Uint8Array(nv), useK = new Uint8Array(nv);
    let flipped = 0;
    for (let t = 0; t < nt; t++) {
      const i0 = ix[3 * t], i1 = ix[3 * t + 1], i2 = ix[3 * t + 2];
      a.fromBufferAttribute(pos, i0); b.fromBufferAttribute(pos, i1).sub(a); c.fromBufferAttribute(pos, i2).sub(a);
      const f = b.cross(c).dot(sun) < 0 ? 1 : 0; flip[t] = f; flipped += f;
      const u = f ? useF : useK; u[i0] = u[i1] = u[i2] = 1;
    }
    if (!flipped) continue;
    const remap = new Int32Array(nv).fill(-1); let nn = nv;
    for (let v = 0; v < nv; v++) if (useF[v] && useK[v]) remap[v] = nn++;          // 양쪽이 나눠 쓰는 점 → 뒤집는 쪽에 새 점
    for (const [name, attr] of Object.entries(g.attributes)) {
      const { arr, stride, off } = raw(attr), k = attr.itemSize, out = new arr.constructor(nn * k);
      for (let v = 0; v < nv; v++) for (let j = 0; j < k; j++) out[v * k + j] = arr[v * stride + off + j];
      for (let v = 0; v < nv; v++) if (remap[v] >= 0) for (let j = 0; j < k; j++) out[remap[v] * k + j] = arr[v * stride + off + j];
      if (name === "normal") {
        for (let v = 0; v < nv; v++) {
          const tv = remap[v] >= 0 ? remap[v] : useF[v] ? v : -1;                 // 뒤집는 삼각형만 쓰는 점은 그 자리에서, 나눠 쓰는 점은 새 점에서
          if (tv >= 0) for (let j = 0; j < 3; j++) out[tv * k + j] = -out[tv * k + j];
        }
      }
      g.setAttribute(name, new THREE.BufferAttribute(out, k, attr.normalized));
    }
    const nix = nn > 65535 ? new Uint32Array(ix.length) : new Uint16Array(ix.length);
    for (let t = 0; t < nt; t++) {
      const i0 = ix[3 * t], i1 = ix[3 * t + 1], i2 = ix[3 * t + 2];
      if (!flip[t]) { nix[3 * t] = i0; nix[3 * t + 1] = i1; nix[3 * t + 2] = i2; continue; }
      const r = (v) => (remap[v] >= 0 ? remap[v] : v);
      nix[3 * t] = r(i0); nix[3 * t + 1] = r(i2); nix[3 * t + 2] = r(i1);
    }
    g.setIndex(new THREE.BufferAttribute(nix, 1));
  }
}

const SHINE_SIZE = 512;
function addTextureShine(mesh, material, modes) {
  const image = material.map?.image;
  const geometry = mesh.geometry;
  const uv = geometry?.attributes.uv;
  const normal = geometry?.attributes.normal;
  if (!image || !uv || !normal || !image.width) return;
  const S = SHINE_SIZE;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = S;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(image, 0, 0, S, S);
  const color = ctx.getImageData(0, 0, S, S).data;

  // 그림의 어느 곳이 벽·지붕에 붙는지, 면을 그림 좌표 위에 직접 칠해서 알아냅니다.
  // (캔버스 Path2D 로 수만 개를 그리면 몇 초씩 걸려서 직접 칠합니다.)
  const wallMask = new Uint8Array(S * S);
  const roofMask = new Uint8Array(S * S);
  const normalMatrix = new THREE.Matrix3().getNormalMatrix(mesh.matrixWorld);
  const n = new THREE.Vector3();
  const index = geometry.index;
  const count = index ? index.count : uv.count;
  for (let i = 0; i < count; i += 3) {
    const a = index ? index.getX(i) : i, b = index ? index.getX(i + 1) : i + 1, c = index ? index.getX(i + 2) : i + 2;
    n.set(normal.getX(a) + normal.getX(b) + normal.getX(c), normal.getY(a) + normal.getY(b) + normal.getY(c),
      normal.getZ(a) + normal.getZ(b) + normal.getZ(c)).applyMatrix3(normalMatrix).normalize();
    const target = Math.abs(n.y) < 0.45 ? wallMask : n.y > 0.35 ? roofMask : null;
    if (target) fillUvTriangle(target, S, uv.getX(a) * S, uv.getY(a) * S, uv.getX(b) * S, uv.getY(b) * S, uv.getX(c) * S, uv.getY(c) * S);
  }
  dilateMask(wallMask, S);
  dilateMask(roofMask, S);
  const out = ctx.createImageData(S, S);
  const mask = out.data;
  const glass = modes.includes("glass");
  const bronze = modes.includes("bronze");
  const baseRough = material.roughness ?? 0.92;

  for (let p = 0; p < mask.length; p += 4) {
    const r = color[p] / 255, g = color[p + 1] / 255, b = color[p + 2] / 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    const sat = mx > 0 ? (mx - mn) / mx : 0;
    const lum = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    const wall = wallMask[p >> 2], roof = roofMask[p >> 2];
    let rough = baseRough, metal = 0;
    // 기와·슬레이트: 어둡거나 중간 밝기의 회색·청회색 지붕
    if (roof > 0 && sat < 0.28 && lum < 0.55 && b >= r - 0.04) rough -= (baseRough - 0.5) * roof;
    if (glass && wall > 0) {
      const sky = b > r + 0.03 && b >= g - 0.03 && sat > 0.1 && lum < 0.8;
      if (sky) { rough -= (baseRough - 0.16) * wall; metal = 0.12 * wall; }
      else if (lum < 0.16 && sat < 0.45) rough -= (baseRough - 0.32) * wall;
    }
    if (bronze && lum < 0.32 && (r > b || g > b) && sat > 0.08) { rough = 0.42; metal = 0.75; }
    mask[p] = 0;
    mask[p + 1] = Math.round(rough * 255);
    mask[p + 2] = Math.round(metal * 255);
    mask[p + 3] = 255;
  }
  ctx.putImageData(out, 0, 0);
  const shine = new THREE.CanvasTexture(canvas);
  shine.flipY = false;
  shine.colorSpace = THREE.NoColorSpace;
  shine.channel = material.map.channel;
  shine.anisotropy = material.map.anisotropy;
  material.roughnessMap = material.metalnessMap = shine;
  material.roughness = 1;
  material.metalness = 1;
}

// 유리·물·기와에 비칠 하늘: 위는 파란 하늘, 지평선은 밝게, 아래는 땅색, 해 자리는 아주 밝게.
function createSkyEnvironment() {
  const scene = new THREE.Scene();
  const geometry = new THREE.SphereGeometry(50, 48, 24);
  const position = geometry.attributes.position;
  const colors = [];
  const zenith = new THREE.Color(0x3f7fd6), horizon = new THREE.Color(0xe6eef4), ground = new THREE.Color(0x6d7166);
  const c = new THREE.Color();
  for (let i = 0; i < position.count; i++) {
    const y = position.getY(i) / 50;
    if (y >= 0) c.copy(horizon).lerp(zenith, Math.pow(y, 0.6));
    else c.copy(horizon).lerp(ground, Math.min(1, -y * 4));
    colors.push(c.r, c.g, c.b);
  }
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  scene.add(new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const sun = new THREE.Mesh(new THREE.SphereGeometry(3.2, 16, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(14, 12.5, 10) }));
  sun.position.copy(SUN_DIRECTION).multiplyScalar(44);
  scene.add(sun);
  return scene;
}

// 그림 좌표(픽셀) 위 삼각형 하나를 mask 에 1 로 칠합니다. 픽셀보다 작은 삼각형도 꼭짓점 자리는 칠합니다.
function fillUvTriangle(mask, S, x0, y0, x1, y1, x2, y2) {
  const minX = Math.max(0, Math.floor(Math.min(x0, x1, x2))), maxX = Math.min(S - 1, Math.floor(Math.max(x0, x1, x2)));
  const minY = Math.max(0, Math.floor(Math.min(y0, y1, y2))), maxY = Math.min(S - 1, Math.floor(Math.max(y0, y1, y2)));
  const area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
  if (Math.abs(area) > 1e-6 && (maxX - minX) * (maxY - minY) <= 65536) {
    for (let y = minY; y <= maxY; y++) {
      const py = y + 0.5;
      for (let x = minX; x <= maxX; x++) {
        const px = x + 0.5;
        const w0 = (x1 - px) * (y2 - py) - (x2 - px) * (y1 - py);
        const w1 = (x2 - px) * (y0 - py) - (x0 - px) * (y2 - py);
        const w2 = (x0 - px) * (y1 - py) - (x1 - px) * (y0 - py);
        if ((w0 >= 0 && w1 >= 0 && w2 >= 0) || (w0 <= 0 && w1 <= 0 && w2 <= 0)) mask[y * S + x] = 1;
      }
    }
  }
  for (const [x, y] of [[x0, y0], [x1, y1], [x2, y2]]) {
    const ix = Math.min(S - 1, Math.max(0, Math.floor(x))), iy = Math.min(S - 1, Math.max(0, Math.floor(y)));
    mask[iy * S + ix] = 1;
  }
}

// 칠한 곳을 한 칸씩 넓혀 그림 이음매에서 반짝임이 끊기지 않게 합니다.
function dilateMask(mask, S) {
  const copy = mask.slice();
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const i = y * S + x;
      if (copy[i]) continue;
      if ((x > 0 && copy[i - 1]) || (x < S - 1 && copy[i + 1]) || (y > 0 && copy[i - S]) || (y < S - 1 && copy[i + S])) mask[i] = 1;
    }
  }
}

// GLB 를 설정(def.model)에 따라 크기·방향·위치를 맞춰 Group 으로 돌려줍니다.
function prepareModel(gltf, def, renderer, baseGltf = null, Leaf = null) {
  const options = def.model;
  const source = gltf.scene;
  // 나무 자리(extras.foliage)에 잎이 달린 나무를 세워요. 모형과 함께 옮겨지게 장면 안에 넣어요
  if (Leaf) for (const g of [gltf, baseGltf]) if (g?.scene.userData.foliage) g.scene.add(Leaf.makeMapFoliage(g.scene.userData.foliage, skyU, LOW_POWER));
  source.name = `${def.englishName || def.id} · source GLB`;

  (options.removeNodes || []).forEach((name) => {
    const node = source.getObjectByName(name);
    if (!node) return;
    node.removeFromParent();
    disposeObject(node);
  });

  const maxAnisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const shineModes = options.shine === false ? null : [].concat(options.shine || []);
  source.updateMatrixWorld(true);
  const brightened = new Set(); // 여러 조각이 나눠 쓰는 재질은 밝기를 한 번만 바꿔요
  const noNormals = [];          // 법선 없이 온 조각(코드로 만든 모델) — 다 놓은 뒤 면을 해 쪽으로 돌려요
  const kitNormals = [];         // 법선을 담아 온 코드 모형 조각 — 법선은 살리고 면만 해 쪽으로
  source.traverse((object) => {
    if (!object.isMesh || object.userData.leaf) return;
    // 해 그림자를 드리우고 받습니다. 법선이 없는(코드로 만든, 면마다 평평한) 모델은 그림자 계산용 법선만 만들어 둡니다.
    object.castShadow = options.castShadow !== false;
    object.receiveShadow = options.receiveShadow !== false;
    if (object.geometry && !object.geometry.attributes.normal) { object.geometry.computeVertexNormals(); noNormals.push(object); }
    else if (object.userData.kitNormals) kitNormals.push(object);
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    materials.forEach((material) => {
      if (!material) return;
      litGlass(material, Boolean(object.userData.kitNormals));
      if (options.doubleSided !== false) material.side = THREE.DoubleSide;
      if (options.brightness && material.color && !brightened.has(material)) { brightened.add(material); material.color.multiplyScalar(options.brightness); }
      if (options.forceOpaque) {
        material.transparent = false;
        material.opacity = 1;
        material.depthWrite = true;
      }
      for (const key of ["map", "normalMap", "roughnessMap", "metalnessMap", "emissiveMap"]) {
        if (material[key]) material[key].anisotropy = maxAnisotropy;
      }
      if (shineModes && material.isMeshStandardMaterial && material.map && !material.roughnessMap && !material.metalnessMap) {
        try {
          addTextureShine(object, material, shineModes);
        } catch (error) {
          console.warn(`${def.name} 반짝임 지도를 만들지 못했습니다.`, error);
        }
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
  // 지도용 가벼운 모형(tools/map_lod.py)은 원래 모형의 가장 낮은 높이를 적어 둬요: 두 모형이 바뀌어도 같은 높이에 서요.
  const lodMinY = source.userData?.lod?.minY;
  const minY = fit === "none" && typeof lodMinY === "number" ? lodMinY * source.scale.y : fitted.bounds.min.y;
  source.position.y += (options.keepY ? 0 : -minY) + (options.groundOffset || 0);   // keepY: 모형의 높이 0 = 지도 땅(물길·갯골처럼 땅보다 낮은 곳이 있는 터)

  const root = new THREE.Group();
  root.name = `${def.englishName || def.id} · fitted landmark`;
  root.add(source);
  // Tripo 건물 둘레에 코드로 만든 받침(잔디 섬·마당·나무)을 깝니다. 받침은 실제 지도 방향으로 만들어서 건물 회전을 되돌려 둡니다.
  let base = null;
  if (baseGltf) {
    base = baseGltf.scene;
    base.name = `${def.englishName || def.id} · base`;
    base.rotation.y = THREE.MathUtils.degToRad(options.headingDeg || 0);
    base.traverse((object) => {
      if (!object.isMesh || object.userData.leaf) return;
      object.castShadow = object.receiveShadow = true;
      if (!object.geometry.attributes.normal) { object.geometry.computeVertexNormals(); noNormals.push(object); }
      else if (object.userData.kitNormals) kitNormals.push(object);
      const materials = Array.isArray(object.material) ? object.material : [object.material];
      materials.forEach((material) => { if (material) { material.side = THREE.DoubleSide; litGlass(material, Boolean(object.userData.kitNormals)); } });
    });
    root.add(base);
  }
  if (options.groundShadow !== false && !base && !kitNormals.length) {   // 코드 모형은 제 땅이 있어서 둘레 그늘을 깔지 않아요
    // 건물이 지도 위에 떠 보이지 않도록 바닥에 부드러운 그림자를 깝니다.
    const placed = measure(source);
    const shadow = new THREE.Mesh(
      new THREE.CircleGeometry(Math.max(placed.size.x, placed.size.z) * 0.72, 48),
      new THREE.MeshBasicMaterial({ map: getShadowTexture(), transparent: true, depthWrite: false, opacity: 0.55 })
    );
    shadow.rotation.x = -Math.PI / 2;
    shadow.position.set(placed.center.x, 0.25, placed.center.z);
    shadow.renderOrder = -1;
    root.add(shadow);
  }
  // 건물 그림자가 모델 바깥 지도 위로도 떨어지도록, 그림자만 보이는 투명한 바닥을 깝니다.
  // 코드로 만든 모델(glbkit)은 자기 바닥(섬)이 있어 그 위에 그림자가 지므로 깔지 않습니다(섬 자체 그림자가 번져 보임).
  const generator = gltf.parser?.json?.asset?.generator || "";
  const wantCatcher = options.groundCatcher ?? (!/glbkit/.test(generator) && !base);
  {
    const placed = measure(source);
    const reach = Math.max(placed.size.x, placed.size.z) + placed.size.y * 2.4;
    const catcher = new THREE.Mesh(new THREE.PlaneGeometry(reach, reach), new THREE.ShadowMaterial({ opacity: 0.32, depthWrite: false }));
    catcher.rotation.x = -Math.PI / 2;
    catcher.position.set(placed.center.x, 0.04, placed.center.z);
    catcher.receiveShadow = true;
    catcher.renderOrder = -1;
    catcher.userData.shadowCatcher = true;
    if (wantCatcher) root.add(catcher);
    let radius = Math.hypot(placed.size.x, placed.size.z) / 2 + placed.size.y * 0.5;
    if (base) {
      const baseSize = measure(base).size;
      radius = Math.max(radius, Math.max(baseSize.x, baseSize.z) / 2 + 2);
    }
    root.userData.shadowFit = { center: placed.center.clone().setY(placed.size.y * 0.3), radius, reach: Math.max(radius, Math.hypot(placed.size.x, placed.size.z) / 2 + placed.size.y * 0.75) };
  }
  root.rotation.y = -THREE.MathUtils.degToRad(options.headingDeg || 0);
  const [east, north] = options.offsetMeters || [0, 0];
  root.position.set(east, 0, -north);
  faceSun(root, noNormals);
  faceSunKeepNormals(root, kitNormals);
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
  beam: null,
}));
const entryById = new Map(entries.map((entry) => [entry.def.id, entry]));

// 오늘의 하늘(sky.js): 밤이면 해를 끄고 창마다 불을 켜요. 흐린 날은 햇빛이 옅어져요
const skyU = { uNight: { value: 0 }, uSnow: { value: 0 }, uSea: { value: new THREE.Vector4(0, 0, 0, 0) } }; window.IncheonLeafU = skyU;   // 복원 장면(restore-cinematic.js)의 나무도 같은 철·눈·밤 값을 봐요
// 코드 모형(tools/glbkit.py)의 재질 결: 풀밭은 풀 얼룩과 풀잎, 흙·돌바닥은 알갱이, 벽은 옅은 때, 물은 잔물결. 무늬는 m 단위 자리로 셈해요
const KIT_HEAD = `float kN(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(ngH(vec3(i, 3.)), ngH(vec3(i + vec2(1., 0.), 3.)), f.x), mix(ngH(vec3(i + vec2(0., 1.), 3.)), ngH(vec3(i + 1., 3.)), f.x), f.y); } uniform vec4 uSea; float kitWater = 0.; vec2 kitWave = vec2(0.);`;
const KIT_COLOR = `#include <color_fragment>
{ vec3 g_ = normalize(cross(dFdx(vNightAt), dFdy(vNightAt))); float px_ = max(length(dFdx(vNightAt)), length(dFdy(vNightAt))), up_ = smoothstep(.75, .95, abs(g_.y)), upG = smoothstep(.35, .70, abs(g_.y)); vec3 c_ = diffuseColor.rgb; vec2 p_ = vNightAt.xz;
#ifdef USE_COLOR_ALPHA
  if (vColor.a < .992 && vColor.a > .86) { float keep = (vColor.a - .866) / .12; if (keep < .05 + .9 * (kN(p_ * .9) * .45 + kN(p_ * 3.7) * .35 + ngH(vec3(floor(p_ * 9.), 1.)) * .2)) discard; }   // 터 가장자리는 풀숲처럼 흩어져 지도에 스며들어요
  diffuseColor.a = 1.;
#endif
  float s1 = 1. - smoothstep(.10, .55, px_), s2 = 1. - smoothstep(.03, .16, px_), green = smoothstep(1.10, 1.35, c_.g / max(c_.r, .004)) * smoothstep(1.2, 1.7, c_.g / max(c_.b, .004)), blue = smoothstep(1.25, 1.6, c_.b / max(c_.r, .004)) * step(c_.g * .92, c_.b);
  float a_ = kN(p_ * .16 + 3.), b_ = kN(p_ * .9 + 7.), d_ = kN(p_ * 5.3), e_ = kN(p_ * 21.);
  vec3 grass = mix(vec3(.150, .235, .055), vec3(.225, .290, .085), a_) * (.80 + .34 * b_) * (1. + s1 * (d_ - .5) * .42) * (1. + s2 * (e_ - .5) * .55); grass = mix(grass, vec3(.34, .29, .13) * (.8 + .4 * b_), clamp(uSea.y * .85 + uSea.x * .3 + .14 * smoothstep(.6, .8, a_), 0., 1.)); float lum_ = dot(c_, vec3(.3, .59, .11));
  c_ = mix(c_, grass * clamp(lum_ / .24, .45, 1.10) * .80, green * upG);
  c_ *= mix(1., .55, up_ * (1. - green) * smoothstep(.16, .5, lum_));   // 밝은 마당과 돌바닥이 하얗게 뜨지 않게
  c_ *= 1. + (1. - green) * up_ * (s1 * (d_ - .5) * .16 + s2 * (e_ - .5) * .14 + (b_ - .5) * .12);
  if (up_ < .5) { float v_ = kN(vec2(dot(vNightAt.xz, vec2(g_.z, -g_.x)) * 1.7, vNightAt.y * .35)); c_ *= 1. + (v_ - .5) * .13 + s1 * (kN(vec2(dot(vNightAt.xz, vec2(g_.z, -g_.x)), vNightAt.y) * 6.) - .5) * .08; }
  kitWater = blue * up_ * KIT_SHINY * (1. - smoothstep(.9, 1.35, vNightAt.y));   // 파란 지붕은 물이 아니에요: 땅 높이의 파란 면만
   if (kitWater > .01) { vec2 q_ = p_ * vec2(.55, .8); float w0 = kN(q_ + b_), w1 = kN(q_ * 2.7 + 9.); kitWave = vec2(w0 - kN(q_ + b_ + vec2(.35, 0.)), w1 - kN(q_ * 2.7 + 9. + vec2(0., .4))) * (1. - smoothstep(.10, .55, px_)); vec3 sea = mix(vec3(.022, .085, .105), vec3(.045, .140, .165), a_ * .7 + b_ * .3); sea += vec3(.10, .13, .14) * smoothstep(.70, .95, w0 * .5 + w1 * .5) * (1. - smoothstep(.15, .6, px_)); c_ = mix(c_, sea * mix(1., .22, uNight), kitWater * .88); }
  diffuseColor.rgb = c_; }`;
function litGlass(material, kit = false) {   // 유리 재질의 창에 밤 불빛: 창 크기(약 3 m)마다 켜지고 꺼져요. 눈이 쌓인 날에는 지붕과 마당이 하얘져요
  if (!material?.isMeshStandardMaterial || material.userData.night) return; material.userData.night = true; const glass = !material.map && material.roughness <= .5;
  const old = material.onBeforeCompile, key = material.customProgramCacheKey?.() || "";
  material.onBeforeCompile = (shader, r) => { old?.call(material, shader, r); shader.uniforms.uNight = skyU.uNight; shader.uniforms.uSnow = skyU.uSnow; if (kit) shader.uniforms.uSea = skyU.uSea;
    shader.vertexShader = shader.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vNightAt;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvNightAt = (modelMatrix * vec4(position, 1.)).xyz;");
    shader.fragmentShader = shader.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vNightAt; uniform float uNight, uSnow; float ngH(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }" + (kit ? KIT_HEAD : "")).replace("#include <color_fragment>", kit ? KIT_COLOR.replace("KIT_SHINY", glass ? "1." : "0.") : "#include <color_fragment>").replace("#include <roughnessmap_fragment>", kit ? "#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .24, kitWater);" : "#include <roughnessmap_fragment>").replace("#include <normal_fragment_maps>", kit ? "#include <normal_fragment_maps>\nif (kitWater > .01) normal = normalize(normal + vec3(kitWave.x, 0., kitWave.y) * .9 * kitWater);" : "#include <normal_fragment_maps>").replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
if (uSnow > .01) { vec3 s_ = normalize(cross(dFdx(vNightAt), dFdy(vNightAt))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.84, .88, .93), uSnow * .92 * smoothstep(.5, .82, abs(s_.y))); }
${glass ? `if (uNight > .01) { vec3 n_ = normalize(cross(dFdx(vNightAt), dFdy(vNightAt))); if (abs(n_.y) < .6 && diffuseColor.a > .2) { vec3 c_ = floor(vec3(dot(vNightAt.xz, vec2(abs(n_.z), abs(n_.x))) / 3.1, vNightAt.y / 3.3, dot(vNightAt.xz, n_.xz) / 9.)); float h_ = ngH(c_ + 7.), k_ = ngH(c_ + 31.); totalEmissiveRadiance += (k_ < .7 ? vec3(1., .74, .42) : vec3(.82, .92, 1.)) * step(h_, .52) * (.45 + .45 * k_) * uNight; diffuseColor.rgb *= 1. - .4 * uNight; } }` : ""}`); };
  material.customProgramCacheKey = () => `${key}|sky${glass ? 1 : 0}${kit ? "k" : ""}`;
}

// 점이 테두리 안이거나 테두리에서 pad(m) 안쪽으로 가까운지
function nearRing(x, z, P, pad) {
  let inside = false;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const [ax, az] = P[j], [bx, bz] = P[i], dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
    if (Math.hypot(x - ax - dx * t, z - az - dz * t) < pad) return true;
    if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) inside = !inside;
  }
  return inside;
}

// ── 랜드마크 사이의 나무(map-green.js): 가까이 볼 때만, 지도 가운데 둘레의 숲·공원·가로수를 세워요 ──
const GREEN_ZOOM = LOW_POWER ? 15.9 : 15.3, green = { root: null, matrix: null, at: null, zoom: 0, sig: "", busy: false };
function refreshGreen() {
  const m = landmarkLayer.map, zoom = m?.getZoom() ?? 0; if (!landmarkLayer.scene || green.busy || resting) return; if (zoom < GREEN_ZOOM) { if (green.root) { landmarkLayer.scene.remove(green.root); disposeObject(green.root); green.root = null; green.at = null; } return; }
  const source = m.getLayer("restored-buildings-3d")?.source; if (!source) return; const at = m.getCenter().toArray(), R = Math.min(820, 430 * 2 ** (16.6 - Math.min(17.2, zoom))), done = entries.filter((e) => e.restored && e.root).length, sig = `${done}|${Math.round(zoom * 2)}`;
  if (!entries.some((e) => e.restored && distanceKm(e.def.center, at) * 1000 < R + 1500)) { if (green.root) { landmarkLayer.scene.remove(green.root); disposeObject(green.root); green.root = null; } green.at = null; return; }   // 되찾은 곳이 가까이 없으면 색 지도가 보이지 않으니 셈하지 않아요
  if (green.at && green.sig === sig && distanceKm(green.at, at) * 1000 < R * .28 && green.full) return; green.busy = true;
  Promise.all([import("./map-green.js?v=20261223-w316"), import("./walk-foliage.js?v=20261229-w407")]).then(async ([G, Leaf]) => {
    // 이미 터를 지어 놓은 랜드마크 둘레는 비워 둬요
    const kx = 111320 * Math.cos(at[1] * Math.PI / 180), boxes = [], rings = []; for (const e of entries) { if (!e.restored || !e.root || distanceKm(at, e.def.center) > 2.2) continue; const site = e.def.map?.site; if (site) { for (const r of site) { const P = r.map((p) => [(p[0] - at[0]) * kx, (at[1] - p[1]) * 111320]); rings.push([Math.min(...P.map((p) => p[0])) - 5, Math.min(...P.map((p) => p[1])) - 5, Math.max(...P.map((p) => p[0])) + 5, Math.max(...P.map((p) => p[1])) + 5, P]); } continue; }   // 모형이 덮는 터의 테두리를 아는 곳은 그 모양대로만 비워 숲이 바로 곁까지 이어지게 해요
      const x = (e.def.center[0] - at[0]) * kx, z = (at[1] - e.def.center[1]) * 111320; if (!e.box) { const b = new THREE.Box3(), q = new THREE.Box3(); e.root.updateMatrixWorld(true); e.root.traverse((o) => { if (o.isMesh && !o.userData.leaf && !o.userData.shadowCatcher && o.renderOrder >= 0) b.union(q.setFromObject(o)); }); e.box = b; }
      const b = e.box, w = b.max.x - b.min.x, d = b.max.z - b.min.z; if (Math.max(w, d) < 900 || e.def.id === "central-park") boxes.push([x + b.min.x + w * .04, z + b.min.z + d * .04, x + b.max.x - w * .04, z + b.max.z - d * .04]); const c = e.def.map?.clearing; if (c) boxes.push([(c[0] - at[0]) * kx, (at[1] - c[3]) * 111320, (c[2] - at[0]) * kx, (at[1] - c[1]) * 111320]); }
    const trees = await G.collectTrees(m, source, at, R, { cap: LOW_POWER ? 900 : 1900, gap: zoom > 16.6 ? 8.5 : zoom > 16 ? 11 : 14, skip: (x, z) => boxes.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3]) || rings.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3] && nearRing(x, z, b[4], 3.6)) });
    const old = green.root; green.root = trees.length ? Leaf.makeMapFoliage({ trees }, skyU, LOW_POWER, LOW_POWER || trees.length > 320) : null; if (old) { landmarkLayer.scene.remove(old); disposeObject(old); } if (green.root) { green.root.visible = false; landmarkLayer.scene.add(green.root); }
    green.matrix = getLocalToMercatorMatrix(at); green.at = at; green.zoom = zoom; green.sig = sig; green.full = m.areTilesLoaded?.() ?? true; m.triggerRepaint();
  }).catch((e) => console.warn("지도 나무", e)).finally(() => { green.busy = false; });
}

// 걸어보기가 지도를 덮는 동안에는 지도 모형이 쥔 그래픽 메모리를 내려놓아요. 돌아오면 그릴 때 저절로 다시 올라가요(모양은 그대로).
// 휴대폰은 모형 자료와 지도 나무까지 모두 내려놓고, 돌아오면 다시 세워요(이미 받아 둔 파일이라 금방이에요).
let resting = false;
// 랜드마크마다 제 그림자 지도를 하나씩 갖고 있어요(2026-12-28). 해·모형·그림자 카메라가 모두 그 랜드마크 기준이라 지도를 움직여도 그림자는 그대로예요.
// 예전에는 하나를 돌려써서, 화면에 여럿이 보이면 매 화면 그 수만큼(많게는 스무 번) 그림자를 새로 그리느라 지도가 심하게 버벅였어요.
const SHADOW_TEXELS = LOW_POWER ? 3.3e6 : 17e6;   // 모두 더한 크기의 한도(한 점에 8 바이트)
function dropShadow(entry) { const sh = landmarkLayer.keyLight?.shadow; if (!entry.shadow) return; if (sh?.map === entry.shadow.map) sh.map = null; entry.shadow.map?.dispose(); entry.shadow = null; }
function trimShadows(frame, need = 0) {
  const have = entries.filter((e) => e.shadow).sort((a, b) => a.shadow.used - b.shadow.used); let sum = have.reduce((n, e) => n + e.shadow.size ** 2, need);
  for (const e of have) { if (sum <= SHADOW_TEXELS) break; if (e.shadow.used === frame) continue; sum -= e.shadow.size ** 2; dropShadow(e); } return sum <= SHADOW_TEXELS;
}
const frustum = new THREE.Frustum(), ball = new THREE.Sphere();
/** 이 랜드마크가 지금 화면에 걸치는지, 걸치면 화면에서 반지름이 몇 픽셀쯤인지(안 보이면 0). M: 모형 미터 → 화면 */
function pixelsOf(root, M, height) {
  const fit = root.userData.shadowFit; if (!fit) return 1e4; root.updateMatrixWorld(); ball.center.copy(fit.center).applyMatrix4(root.matrixWorld); ball.radius = fit.reach * 1.15;
  if (!frustum.setFromProjectionMatrix(M).intersectsSphere(ball)) return 0;
  const m = M.elements, c = ball.center, w = m[3] * c.x + m[7] * c.y + m[11] * c.z + m[15]; if (w <= 0) return 1e4; return fit.reach * Math.hypot(m[1], m[5], m[9]) / w * height / 2;
}
// 숨은 지도 두 장의 그림판도 우표만 하게 줄여 둬요: 보이지 않아도 화면 크기 × 4겹(계단 없애기)이 두 벌씩 그래픽 메모리를 쥐고 있었어요. 돌아오면 원래 크기로 한 번에 다시 그려요
const napping = new Map();
function napMaps() { for (const m of [window.incheonGo?.map, window.incheonGo?.colorMap]) if (m?.setPixelRatio && !napping.has(m)) try { const r = m.getPixelRatio(); napping.set(m, r); m.setPixelRatio(0.04); } catch (e) { console.warn("지도 재우기", e); } }
function wakeMaps() { const L = [...napping]; napping.clear(); for (const [m, r] of L) try { m.setPixelRatio(r); m.redraw(); } catch (e) { console.warn("지도 깨우기", e); } }
function restMap() {
  if (resting || !(document.body.classList.contains("walk-open") || document.body.classList.contains("ride-own"))) return; resting = true;
  dropModels(); napMaps(); for (const ms of [5000, 15000]) setTimeout(() => { if (resting) dropModels(); }, ms);   // 받던 중이던 모형이 뒤늦게 도착하면 그것도 내려놓아요
}
function dropModels() {
  const free = (root) => root?.traverse((o) => { if (!o.isMesh || o.userData.leaf) return; o.geometry?.dispose(); for (const m of [].concat(o.material || [])) for (const v of Object.values(m || {})) if (v?.isTexture && v !== shadowTexture) v.dispose(); });
  for (const entry of entries) {
    if (LOW_POWER && entry.detail?.root) { const { root } = entry.detail; entry.detail = null; root.removeFromParent(); disposeObject(root); }
    else free(entry.detail?.root);
    if (LOW_POWER && entry.status === "ready" && entry.root) { const { root } = entry; entry.root = null; entry.status = "idle"; root.removeFromParent(); disposeObject(root); }
    else free(entry.root);
    dropShadow(entry); entry.shadowDirty = true;
  }
  if (LOW_POWER && green.root) { landmarkLayer.scene?.remove(green.root); disposeObject(green.root); green.root = null; green.at = null; }
}
window.addEventListener("incheon-go:walk", () => setTimeout(restMap, 700));
window.addEventListener("incheon-go:ride-own", (e) => { if (e.detail) restMap(); else if (resting) { resting = false; wakeMaps(); landmarkLayer.map?.triggerRepaint(); landmarkLayer.map?.fire?.("moveend"); } });   // 타 보기에서 창밖 동네를 따로 그리는 동안에도 지도 모형은 쉬어요
window.addEventListener("incheon-go:walk-closed", () => { if (!resting) return; resting = false; wakeMaps(); landmarkLayer.map?.triggerRepaint(); landmarkLayer.map?.fire?.("moveend"); });

const landmarkLayer = {
  id: LAYER_ID,
  type: "custom",
  renderingMode: "3d",
  onAdd(layerMap, gl) {
    this.map = layerMap;
    this.camera = new THREE.Camera();
    this.scene = new THREE.Scene();

    const amb = new THREE.AmbientLight(0xe2ece8, 0.55), hemi = new THREE.HemisphereLight(0xecf9ff, 0x6b7268, 1.15);
    this.scene.add(amb, hemi);
    const keyLight = new THREE.DirectionalLight(0xfff5df, 3.8);
    keyLight.position.copy(SUN_DIRECTION).multiplyScalar(160);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(LOW_POWER ? 1024 : 2048, LOW_POWER ? 1024 : 2048);
    keyLight.shadow.bias = -0.0004;
    keyLight.shadow.intensity = 0;
    this.scene.add(keyLight);
    this.scene.add(keyLight.target);
    this.keyLight = keyLight;
    const fillLight = new THREE.DirectionalLight(0x9fd8ef, 1.05);
    fillLight.position.set(75, 45, -80);
    this.scene.add(fillLight);
    const DAY = new THREE.Color(0xfff5df), MOON = new THREE.Color(0x9fb6ff), GOLD = new THREE.Color(0xff9d55), HEMI = new THREE.Color(0xecf9ff);
    const follow = (s) => { const n = s.night, o = s.over; skyU.uNight.value = n; const q = s.season; skyU.uSea.value.set(q?.autumn || 0, q?.winter || 0, q?.noBlossom ? 1 : 0, q?.noAzalea ? 1 : 0); skyU.uSnow.value = s.white > .35 ? Math.min(1, s.white * 1.2) : 0; keyLight.intensity = 3.8 * ((1 - n) * (1 - .78 * o) * (1 - .25 * s.gold) + n * .13); keyLight.color.copy(DAY).lerp(GOLD, s.gold * .8).lerp(MOON, n); amb.intensity = .55 * (1 - .72 * n); hemi.intensity = 1.15 * (1 - .74 * n) + o * .75 * (1 - n); hemi.color.copy(HEMI).lerp(MOON, n * .8); fillLight.intensity = 1.05 * (1 - .8 * n) * (1 - .5 * o); this.envK = .45 * (1 - .78 * n); if (this.scene.environment) this.scene.environmentIntensity = this.envK; layerMap.triggerRepaint(); };
    if (window.IncheonSky) { follow(window.IncheonSky.now()); window.IncheonSky.on(follow); }

    this.renderer = new THREE.WebGLRenderer({
      canvas: layerMap.getCanvas(),
      context: gl,
      antialias: true,
    });
    this.renderer.autoClear = false;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.25;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.shadowMap.autoUpdate = false;

    entries.forEach((entry) => {
      if (entry.root) this.scene.add(entry.root);
    });
    preloadNearbyModels();
  },
  render(gl, args) {
    if (resting) return;
    const matrixArray = args.defaultProjectionData?.mainMatrix || args.projectionMatrix;
    if (!matrixArray) return;
    const mapCenter = this.map.getCenter().toArray();
    // 화면 밖(여유를 둔 지도 범위 밖)에 있는 랜드마크는 그리지 않습니다.
    const view = paddedBounds(this.map);
    const visible = entries.filter(
      (entry) => entry.root && entry.restored && distanceKm(mapCenter, entry.def.center) <= RENDER_RANGE_KM &&
        inView(view, entry.def)
    );
    entries.forEach((entry) => {
      if (entry.root) entry.root.visible = false;
      if (entry.detail?.root) entry.detail.root.visible = false;
    });
    const grove = green.root && this.map.getZoom() >= GREEN_ZOOM - .1 ? green : null;
    if (visible.length === 0 && !grove) return;

    const mapMatrix = new THREE.Matrix4().fromArray(matrixArray), drawMatrix = new THREE.Matrix4();
    const now = performance.now();
    const zoom = this.map.getZoom();
    // 가까이 다가갔고 원래 모형이 준비됐으면 원래 모형, 아니면 가벼운 지도용 모형(또는 하나뿐인 모형)
    const drawRoot = (entry) => (entry.detail?.root && zoom >= DETAIL_ZOOM - 0.25 ? entry.detail.root : entry.root);
    this.renderer.resetState();
    if (!this.scene.environment) {
      // 하늘·주변 빛 반사(유리·물·금속이 살아나도록). 처음 그릴 때 한 번만 만듭니다.
      const pmrem = new THREE.PMREMGenerator(this.renderer);
      const sky = createSkyEnvironment();
      this.scene.environment = pmrem.fromScene(sky, 0.02).texture;
      sky.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
      this.scene.environmentIntensity = this.envK ?? 0.45;
      pmrem.dispose();
      this.renderer.resetState();
    }
    // 그림자 그리기가 화면 크기를 바꿔 놓으므로, 지도가 쓰는 화면 크기를 알려 둡니다.
    const viewport = gl.getParameter(gl.VIEWPORT);
    this.renderer.setViewport(viewport[0], viewport[1], viewport[2], viewport[3]);
    if (grove) {   // 랜드마크 사이의 나무: 지도 건물 뒤로 가려지도록 지도의 깊이값을 그대로 두고 먼저 그려요
      grove.root.userData.leaf?.(zoom >= 17); grove.root.visible = true; this.keyLight.shadow.intensity = 0; this.keyLight.shadow.map = null; this.renderer.shadowMap.needsUpdate = false; this.renderer.toneMappingExposure = 1.25;
      aimCamera(this.camera, drawMatrix.multiplyMatrices(mapMatrix, grove.matrix)); this.renderer.render(this.scene, this.camera); grove.root.visible = false; if (visible.length === 0) return;
    }
    // 지도 건물의 깊이값을 그대로 둬요: 앞에 선 건물은 랜드마크를 가리고, 뒤의 건물은 랜드마크에 가려져 한 동네처럼 어울려요.
    // (모형 자리 안의 지도 건물은 app.js 가 터 테두리(map.site)로 골라 미리 가려 두어 모형을 뚫고 나오지 않아요.)
    const frame = (this.frame = (this.frame || 0) + 1);
    visible.forEach((entry) => {
      const { def } = entry;
      const root = drawRoot(entry);
      drawMatrix.multiplyMatrices(mapMatrix, entry.matrix);
      const px = entry.revealStartedAt !== null ? 1e4 : pixelsOf(root, drawMatrix, viewport[3]); if (px < 2.5) return;   // 화면 밖이거나 점만 한 것은 그리지 않아요
      let exposure = 1.25;
      let beamOpacity = 0;
      let fxProgress = null;
      if (entry.revealStartedAt !== null) {
        fxProgress = Math.min(1, (now - entry.revealStartedAt) / 2600);
        // 건물이 땅에서 자라나듯 솟아오르고(살짝 넘쳤다가 제자리로), 빛기둥이 함께 사라집니다.
        const progress = Math.min(1, (now - entry.revealStartedAt) / 2600);
        const t = progress - 1;
        const grow = 1 + 2.2 * t * t * t + 1.2 * t * t; // easeOutBack
        root.scale.y = Math.max(0.02, grow);
        exposure = 1.25 + Math.sin(progress * Math.PI) * 0.9;
        beamOpacity = Math.sin(Math.min(1, progress * 1.15) * Math.PI) * 0.5;
        if (progress < 1) this.map.triggerRepaint();
        else { entry.revealStartedAt = null; entry.shadowDirty = true; }   // 다 자란 모습으로 그림자를 한 번 더 그려요
      } else {
        root.scale.y = 1;
      }
      root.position.y = root.userData.groundY;

      if (beamOpacity > 0.01) {
        if (!entry.beam) {
          entry.beam = createBeam(def);
          this.scene.add(entry.beam);
        }
        entry.beam.material.opacity = beamOpacity;
        entry.beam.visible = true;
      }
      if (fxProgress !== null && fxProgress < 1) {
        if (!entry.fx) {
          entry.fx = createRevealFx(def);
          this.scene.add(entry.fx);
        }
        updateRevealFx(entry.fx, fxProgress);
        entry.fx.visible = true;
      } else if (entry.fx) {
        // 연출이 끝나면 치웁니다.
        this.scene.remove(entry.fx);
        entry.fx.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
        entry.fx = null;
      }

      root.visible = true;
      root.userData.leaves ??= (() => { const l = []; root.traverse((o) => { if (o.userData.leaf instanceof Function) l.push(o); }); return l; })();
      for (const l of root.userData.leaves) if (l.userData.leaf(zoom >= 16.6)) entry.shadowDirty = true;
      const fit = root.userData.shadowFit;
      const shadowed = Boolean(fit) && zoom >= SHADOW_MIN_ZOOM && px > 24 && distanceKm(mapCenter, def.center) <= SHADOW_RANGE_KM;
      const key = this.keyLight, had = entry.shadow?.root === root ? entry.shadow : null;
      // 화면에서 크게 보일수록 촘촘한 그림자. 이미 더 촘촘한 것이 있으면 그대로 써요
      const want = Math.max(px > 300 ? (LOW_POWER ? 1024 : 2048) : px > 110 ? 1024 : 512, had?.want || 0); let size = had?.size || 0;
      const reuse = shadowed && had && had.want === want && entry.revealStartedAt === null && !entry.shadowDirty;
      if (shadowed && !reuse) {
        if (had?.want !== want) { dropShadow(entry); size = want; while (!trimShadows(frame, size * size) && size > 512) size /= 2; }
        key.shadow.mapSize.set(size, size); key.shadow.map = entry.shadow?.map || null;
        root.updateMatrixWorld();
        const center = fit.center.clone().applyMatrix4(root.matrixWorld);
        key.target.position.copy(center);
        key.position.copy(center).addScaledVector(SUN_DIRECTION, fit.radius * 2);
        key.target.updateMatrixWorld();
        key.updateMatrixWorld();
        const cam = key.shadow.camera;
        cam.left = cam.bottom = -fit.radius;
        cam.right = cam.top = fit.radius;
        cam.near = 0.5;
        cam.far = fit.radius * 4;
        cam.updateProjectionMatrix();
        key.shadow.normalBias = (fit.radius * 2) / key.shadow.mapSize.x * 1.2;
      }
      key.shadow.intensity = shadowed ? 0.9 : 0;
      if (reuse) { key.shadow.mapSize.set(size, size); key.shadow.map = had.map; key.shadow.matrix.copy(had.matrix); key.shadow.normalBias = had.bias; } else if (!shadowed) key.shadow.map = null;
      this.renderer.shadowMap.needsUpdate = shadowed && !reuse;
      aimCamera(this.camera, drawMatrix);
      this.renderer.toneMappingExposure = exposure;
      this.renderer.render(this.scene, this.camera);
      if (shadowed && !reuse) { entry.shadow = { map: key.shadow.map, matrix: key.shadow.matrix.clone(), bias: key.shadow.normalBias, size, want, root, used: frame }; entry.shadowDirty = false; } else if (reuse) had.used = frame;
      root.visible = false;
      if (entry.beam) entry.beam.visible = false;
      if (entry.fx) entry.fx.visible = false;
    });
  },
  onRemove() {
    entries.forEach((entry) => {
      if (entry.root) disposeObject(entry.root);
      if (entry.detail?.root) disposeObject(entry.detail.root);
    });
    dracoLoader.dispose();
    this.renderer?.dispose();
  },
};

function attachRoot(entry, root, status) {
  entry.root = root;
  entry.status = status;
  root.visible = false;
  // 해방 장면이 모형을 받는 동안 시작됐다면, 모형이 나타나는 지금부터 다시 솟아오르게 해요
  if (entry.revealStartedAt !== null) entry.revealStartedAt = performance.now();
  landmarkLayer.scene?.add(root);
  map.getContainer().dataset[`landmark_${entry.def.id.replace(/-/g, "_")}`] = status;
  map.triggerRepaint();
  if (status === "ready") updateDetail(entry, map.getCenter().toArray(), map.getZoom(), paddedBounds(map));
}

function loadLandmark(entry) {
  if (entry.status !== "idle" || !landmarkLayer.renderer) return;
  const { def } = entry;
  if (!def.model?.url) {
    // 지도 건물을 금빛으로 칠하는 랜드마크(map.highlight)는 결정을 세우지 않고 빛기둥만 씁니다.
    const root = def.map?.highlight ? new THREE.Group() : createPlaceholder(def);
    root.userData.groundY = 0;
    attachRoot(entry, root, def.map?.highlight ? "highlight" : "placeholder");
    return;
  }
  entry.status = "loading";
  // 가벼운 지도용 모형(model.map)이 있으면 그것부터 세워요. 원래 모형은 가까이 다가가면 updateDetail 이 받아요.
  const lite = Boolean(def.model.map);
  loadModelRoot(def, lite).then(
    (root) => attachRoot(entry, root, "ready"),
    (error) => {
      if (lite) {
        // 가벼운 모형을 못 받으면 원래 모형으로 다시 해 봐요.
        console.warn(`${def.name} 지도용 가벼운 모형을 불러오지 못해 원래 모형을 씁니다.`, error);
        loadModelRoot(def, false).then(
          (root) => { entry.detail = { status: "failed" }; attachRoot(entry, root, "ready"); },
          (fullError) => {
            console.error(`${def.name} GLB 를 불러오지 못했습니다. 임시 표시로 대신합니다.`, fullError);
            attachRoot(entry, createPlaceholder(def), "placeholder");
          }
        );
        return;
      }
      console.error(`${def.name} GLB 를 불러오지 못했습니다. 임시 표시로 대신합니다.`, error);
      attachRoot(entry, createPlaceholder(def), "placeholder");
    }
  );
}

// GLB 를 받아 지도에 놓을 Group 으로. lite = 지도용 가벼운 모형(model.map, 움직이는 조각까지 한 파일에 합쳐져 있어요).
// wanted(): 받는 사이에 필요 없어졌으면(지도를 멀리 당겼으면) 무거운 배치 계산(prepareModel)을 하지 않고 null 을 돌려줘요.
function loadModelRoot(def, lite, wanted = null) {
  // 코드로 만든 모형(glbkit)이면 조각마다 표시해 둬요 → prepareModel 이 면을 해 쪽으로 돌려요(faceSunKeepNormals)
  const load = (url) => gltfLoader.loadAsync(new URL(url, document.baseURI).href).then((gltf) => {
    if (/^glbkit/.test(gltf.asset?.generator || "")) gltf.scene.traverse((o) => { if (o.isMesh) o.userData.kitNormals = true; });
    return gltf;
  });
  const leafKit = (...list) => (list.some((g) => g?.scene.userData.foliage) ? import("./walk-foliage.js?v=20261229-w407").catch((e) => { console.warn("나뭇잎", e); return null; }) : null);
  if (lite) return load(def.model.map).then(async (gltf) => prepareModel(gltf, def, landmarkLayer.renderer, null, await leafKit(gltf)));
  // 받침(model.base)은 없어도 건물은 보여야 하므로, 받침을 못 받으면 건물만 세웁니다.
  const baseLoad = def.model.base
    ? load(def.model.base).catch((error) => {
        console.warn(`${def.name} 받침을 불러오지 못했습니다.`, error);
        return null;
      })
    : Promise.resolve(null);
  // 움직이는 조각(model.parts: 배·분수 물줄기 등)은 지도에서는 제자리에 붙여 한 모형처럼 보입니다. 걸어 보기(walk-3d.js)가 움직여요.
  const partsLoad = def.model.parts
    ? load(def.model.parts).catch((error) => {
        console.warn(`${def.name} 움직이는 조각을 불러오지 못했습니다.`, error);
        return null;
      })
    : Promise.resolve(null);
  return Promise.all([load(def.model.url), baseLoad, partsLoad]).then(async ([gltf, baseGltf, partsGltf]) => {
    const Leaf = await leafKit(gltf, baseGltf);
    if (partsGltf) gltf.scene.add(partsGltf.scene);
    if (wanted && !wanted()) {
      disposeObject(gltf.scene);
      if (baseGltf) disposeObject(baseGltf.scene);
      return null;
    }
    try {
      return prepareModel(gltf, def, landmarkLayer.renderer, baseGltf, Leaf);
    } catch (error) {
      console.error(`${def.name} 모델을 배치하지 못했습니다.`, error);
      throw error;
    }
  });
}

// 가벼운 모형을 쓰는 랜드마크: 가까이(DETAIL_ZOOM 이상) 화면에 들어오면 원래 모형을 받고, 멀어지면 내려놓아요.
function updateDetail(entry, mapCenter, zoom, view) {
  if (resting) return;
  if (!entry.def.model?.map || entry.status !== "ready") return;
  // 받다가 실패했으면 30초 뒤 다시 해 봐요(학교 와이파이가 잠깐 끊겼을 수 있어요). retryAt 이 없는 실패는 가벼운 모형부터 못 받은 경우라 원래 모형이 이미 서 있어요.
  if (entry.detail?.status === "failed") {
    if (!entry.detail.retryAt || performance.now() < entry.detail.retryAt) return;
    entry.detail = null;
  }
  if (!entry.detail && entry.restored && zoom >= DETAIL_ZOOM && inView(view, entry.def)) {
    const detail = { status: "loading", root: null };
    entry.detail = detail;
    loadModelRoot(entry.def, false, () => entry.detail === detail).then(
      (root) => {
        if (entry.detail !== detail) { if (root) disposeObject(root); return; }   // 받는 사이에 멀어져 내려놓았어요
        detail.status = "ready"; detail.root = root; root.visible = false;
        landmarkLayer.scene?.add(root);
        map.triggerRepaint();
      },
      (error) => {
        console.warn(`${entry.def.name} 원래 모형을 불러오지 못해 가벼운 모형을 계속 씁니다.`, error);
        if (entry.detail === detail) entry.detail = { status: "failed", retryAt: performance.now() + 30000 };
      }
    );
  } else if (entry.detail && entry.detail.status !== "failed" && (!entry.restored || zoom < DETAIL_DROP_ZOOM || distanceKm(mapCenter, entry.def.center) > 3)) {
    const { root } = entry.detail;
    entry.detail = null;
    if (root) {
      root.removeFromParent();
      disposeObject(root);
      if (entry.shadow?.root === root) dropShadow(entry);
    }
  }
}

// 지도 범위를 사방으로 조금 넓힌 것. 기울인 화면 가장자리의 건물이 갑자기 사라지지 않게 합니다.
function paddedBounds(targetMap) {
  const b = targetMap.getBounds();
  const padLng = (b.getEast() - b.getWest()) * 0.35 + 0.004;
  const padLat = (b.getNorth() - b.getSouth()) * 0.35 + 0.004;
  return [b.getWest() - padLng, b.getSouth() - padLat, b.getEast() + padLng, b.getNorth() + padLat];
}

function inBounds([w, s, e, n], [lng, lat]) {
  return lng >= w && lng <= e && lat >= s && lat <= n;
}

// 넓은 모델(model.extentM = 가운데에서 가장 먼 곳까지 m, 예: 섬을 도는 철길)은 가운데가 화면 밖이어도 그 거리만큼 넓혀서 봅니다.
function inView(view, def) {
  const reach = def.model?.extentM || 0;
  if (!reach) return inBounds(view, def.center);
  const dLat = reach / 110540, dLng = reach / (111320 * Math.cos((def.center[1] * Math.PI) / 180));
  return inBounds([view[0] - dLng, view[1] - dLat, view[2] + dLng, view[3] + dLat], def.center);
}

// 모델은 카메라가 가까이 왔을 때만 받습니다. 해방된 랜드마크도 화면에 들어온 것부터 받아서,
// 여러 곳을 되찾은 플레이어도 처음부터 수십 MB 를 한꺼번에 받지 않게 합니다.
// 폰·데이터 절약 모드에서는 아직 잠긴 랜드마크 모형을 미리 받지 않아요(처음 시작할 때 수십 MB 를 받던 문제).
// 잠긴 랜드마크는 해방할 때 받아요 — 다 받으면 그때 솟아오르는 장면을 처음부터 보여 줘요(attachRoot).
const LIGHT_DEVICE = (() => {
  try {
    return window.matchMedia("(pointer: coarse)").matches || Boolean(navigator.connection?.saveData) || (navigator.deviceMemory || 8) <= 4;
  } catch { return false; }
})();
function shouldLoad(entry, mapCenter, zoom, view) {
  if ((entry.restored || !LIGHT_DEVICE) && zoom >= PRELOAD_MIN_ZOOM && distanceKm(mapCenter, entry.def.center) <= PRELOAD_RANGE_KM) return true;
  return entry.restored && zoom >= RESTORED_LOAD_MIN_ZOOM && inView(view, entry.def);
}

function preloadNearbyModels() {
  if (!landmarkLayer.renderer || resting) return;   // 걷는 동안에는 지도 모형을 새로 받지 않아요
  const mapCenter = map.getCenter().toArray();
  const zoom = map.getZoom();
  const view = paddedBounds(map);
  entries.forEach((entry) => {
    if (entry.status === "idle" && shouldLoad(entry, mapCenter, zoom, view)) loadLandmark(entry);
    updateDetail(entry, mapCenter, zoom, view);
  });
}

function setLandmarkState(id, restored, reveal) {
  const entry = entryById.get(id);
  if (!entry) return;
  entry.restored = Boolean(restored);
  entry.revealStartedAt = entry.restored && reveal ? performance.now() : null;
  if (entry.restored && (reveal || shouldLoad(entry, map.getCenter().toArray(), map.getZoom(), paddedBounds(map)))) {
    loadLandmark(entry);
  }
  updateDetail(entry, map.getCenter().toArray(), map.getZoom(), paddedBounds(map));
  map.triggerRepaint();
}

function install() {
  if (map.getLayer(LAYER_ID)) return;
  // 도로·POI 글자가 건물 위에 그려지지 않도록 가장 위에 올립니다.
  map.addLayer(landmarkLayer);
  let soon = 0; map.on("moveend", () => { soon ||= setTimeout(() => { soon = 0; preloadNearbyModels(); }, 180); });   // 색 지도는 끄는 동안 화면마다 moveend 가 와요
  map.on("idle", refreshGreen);
}

window.addEventListener("incheon-go:landmark-state", (event) => {
  setLandmarkState(event.detail?.id, event.detail?.restored, event.detail?.reveal);
});

window.incheonGo3D = {
  layerId: LAYER_ID,
  entries,
  getEntry: (id) => entryById.get(id),
  /** 이 랜드마크의 모형을 다른 화면(버스·열차 창밖)에 세울 수 있게 따로 하나 만들어 줘요. 지도용 가벼운 모형이 있으면 그것으로. 원점 = 랜드마크 자리, 1 = 1 m */
  async standalone(id, renderer) {
    const def = entryById.get(id)?.def; if (!def?.model) return null;
    const load = (url) => gltfLoader.loadAsync(new URL(url, document.baseURI).href).then((g) => { if (/^glbkit/.test(g.asset?.generator || "")) g.scene.traverse((o) => { if (o.isMesh) o.userData.kitNormals = true; }); return g; });
    const gltf = await load(def.model.map || def.model.url), base = def.model.base && !def.model.map ? await load(def.model.base).catch(() => null) : null, Leaf = [gltf, base].some((g) => g?.scene.userData.foliage) ? await import("./walk-foliage.js?v=20261229-w407").catch(() => null) : null;
    const root = prepareModel(gltf, def, renderer, base, Leaf), drop = []; root.traverse((o) => { if (o.userData.shadowCatcher || o.material?.map === shadowTexture && shadowTexture) drop.push(o); o.castShadow = o.receiveShadow = false; }); drop.forEach((o) => o.removeFromParent()); return root;
  },
  drop: (root) => disposeObject(root),
  green: () => green.root?.children[1]?.children.reduce((n, m) => n + m.count, 0) || 0,
};

if (map.loaded()) install();
else map.once("load", install);
