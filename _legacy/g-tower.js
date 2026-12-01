import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { KTX2Loader } from "three/addons/loaders/KTX2Loader.js";

const maps = window.incheonGoMaps;
if (!maps?.colorMap || !window.maplibregl) {
  throw new Error("인천 GO 지도에 G타워 레이어를 연결할 수 없습니다.");
}

const map = maps.colorMap;
const originLngLat = maps.gtower.center;
const targetHeight = maps.gtower.height;
const tribowlLngLat = maps.tribowl.center;
const tribowlHeight = maps.tribowl.height;
const modelUrl = new URL("./assets/g-tower/g-tower.glb", import.meta.url).href;
const tribowlModelUrl = new URL(
  "./assets/tribowl-tripo/tribowl-rodin-v2.glb",
  import.meta.url
).href;
// Incheon iMap's 2025 drone photogrammetry patch containing Tri-Bowl.
// Keep the data remote: this app streams the public 3D Tiles service and
// displays the city's attribution instead of redistributing the source mesh.
const tribowlTilesetUrl =
  "https://imap.incheon.go.kr/MapPrime3DManager/root/incheon/base/tileset/" +
  "in_mesh3d/Yeonsu-gu/Songdo-dong1/6/628/tileset.json?cesiumContainer=";
// The iMap survey patch contains torn triangles and baked-in surroundings at
// the Tri-Bowl boundary. Keep it available for diagnostics, but make the
// reference-driven clean reconstruction the learner-facing default.
const tribowlPhotorealEnabled =
  new URLSearchParams(window.location.search).get("tribowlMesh") === "imap";
const origin = maplibregl.MercatorCoordinate.fromLngLat(originLngLat, 0);
const modelTransform = {
  translateX: origin.x,
  translateY: origin.y,
  translateZ: origin.z,
  scale: origin.meterInMercatorCoordinateUnits(),
  rotateX: Math.PI / 2,
  rotateY: 0,
  // The source is georeferenced and already contains the building's true yaw.
  rotateZ: 0,
};

let gtowerMarkerElement;
let tribowlMarkerElement;
let gtowerRestored = Boolean(maps.isGTowerRestored?.());
let tribowlRestored = Boolean(maps.isTribowlRestored?.());

function getMercatorTransform([lng, lat, altitude]) {
  const mercator = maplibregl.MercatorCoordinate.fromLngLat([lng, lat], altitude);
  const scale = mercator.meterInMercatorCoordinateUnits();
  return new THREE.Matrix4()
    .makeTranslation(mercator.x, mercator.y, mercator.z)
    .scale(new THREE.Vector3(scale, -scale, scale))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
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

function prepareGTower(gltf, renderer) {
  const model = gltf.scene;
  model.name = "G-Tower Songdo · 3D Warehouse source model";

  // Node 5666 is the model's geolocation ground plane. The live map supplies
  // the real ground and surroundings, so keeping it would cover nearby roads.
  const sourceGround = model.getObjectByName("5666");
  if (sourceGround) {
    sourceGround.removeFromParent();
    disposeObject(sourceGround);
  }

  const maxAnisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  model.traverse((object) => {
    if (!object.isMesh) return;
    object.castShadow = false;
    object.receiveShadow = false;
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    materials.forEach((material) => {
      if (!material) return;
      material.side = THREE.DoubleSide;
      for (const key of ["map", "normalMap", "roughnessMap", "metalnessMap", "emissiveMap"]) {
        if (material[key]) material[key].anisotropy = maxAnisotropy;
      }
      material.needsUpdate = true;
    });
  });

  // The Warehouse file is 152.4 m tall. Correct only the vertical axis to the
  // architect-published 145.8 m: shrinking X/Z as well leaves thin strips of
  // the generic map building visible around the real source footprint.
  // Keep the source plan size and its georeferenced asymmetric X/Z offset.
  const initialBounds = new THREE.Box3().setFromObject(model);
  const initialSize = initialBounds.getSize(new THREE.Vector3());
  const heightScale = targetHeight / initialSize.y;
  model.scale.y *= heightScale;

  const fittedBounds = new THREE.Box3().setFromObject(model);
  model.position.y = -fittedBounds.min.y;
  model.userData.groundY = model.position.y;

  const fittedSize = fittedBounds.getSize(new THREE.Vector3());
  model.userData.sourceHeight = initialSize.y;
  model.userData.displayHeight = targetHeight;
  model.userData.footprint = [fittedSize.x, fittedSize.z];
  return model;
}

function prepareTribowlSource(gltf, renderer) {
  const source = gltf.scene;
  source.name = "Tri-Bowl · Rodin replacement PBR model";
  const maxAnisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());

  source.traverse((object) => {
    if (!object.isMesh) return;
    object.castShadow = false;
    object.receiveShadow = false;
    const sourceMaterials = Array.isArray(object.material)
      ? object.material
      : [object.material];
    const preparedMaterials = sourceMaterials.map((sourceMaterial) => {
      const material = sourceMaterial.clone();
      material.side = THREE.DoubleSide;
      material.transparent = false;
      material.opacity = 1;
      material.depthWrite = true;
      for (const key of ["map", "normalMap", "roughnessMap", "metalnessMap"]) {
        if (material[key]) material[key].anisotropy = maxAnisotropy;
      }
      material.needsUpdate = true;
      return material;
    });
    object.material = Array.isArray(object.material)
      ? preparedMaterials
      : preparedMaterials[0];
  });

  // Rodin exported this replacement with its long footprint axis on X, while
  // the mapped Tri-Bowl site runs along local Z. Correct that orientation
  // before fitting the surveyed 72 × 90 m footprint and 18.5 m height.
  let sourceBounds = new THREE.Box3().setFromObject(source);
  let sourceSize = sourceBounds.getSize(new THREE.Vector3());
  if (sourceSize.x > sourceSize.z) {
    source.rotation.y += Math.PI / 2;
    source.updateMatrixWorld(true);
    sourceBounds = new THREE.Box3().setFromObject(source);
    sourceSize = sourceBounds.getSize(new THREE.Vector3());
  }
  const planScale = Math.min(72 / sourceSize.x, 90 / sourceSize.z);
  const heightScale = tribowlHeight / sourceSize.y;
  source.scale.set(planScale, heightScale, planScale);
  source.updateMatrixWorld(true);

  const fittedBounds = new THREE.Box3().setFromObject(source);
  const fittedCenter = fittedBounds.getCenter(new THREE.Vector3());
  source.position.set(-fittedCenter.x, -fittedBounds.min.y + 0.08, -fittedCenter.z);
  source.updateMatrixWorld(true);

  const root = new THREE.Group();
  root.name = "Tri-Bowl · fitted Rodin replacement GLB";
  root.add(source);
  root.position.copy(lngLatToLocal(tribowlLngLat));
  root.userData.groundY = root.position.y;
  root.userData.displayHeight = tribowlHeight;
  root.userData.sourceSize = sourceSize.toArray();
  root.userData.planScale = planScale;
  root.userData.heightScale = heightScale;
  return root;
}

const metersPerDegreeLat = 111320;
const metersPerDegreeLng = metersPerDegreeLat * Math.cos(originLngLat[1] * Math.PI / 180);

function lngLatToLocal(lngLat, reference = originLngLat) {
  return new THREE.Vector3(
    (lngLat[0] - reference[0]) * metersPerDegreeLng,
    0,
    (reference[1] - lngLat[1]) * metersPerDegreeLat
  );
}

// Simplified directly from OpenStreetMap way 313555557. The exact outline
// keeps the roof silhouette aligned with the real three-lobed footprint.
const tribowlOutline = [
  [126.6344570, 37.3943130], [126.6344735, 37.3942762],
  [126.6345453, 37.3942351], [126.6346511, 37.3942335],
  [126.6347086, 37.3942265], [126.6347145, 37.3941686],
  [126.6346989, 37.3940676], [126.6347177, 37.3939967],
  [126.6347644, 37.3939380], [126.6348391, 37.3938866],
  [126.6349230, 37.3938580], [126.6350063, 37.3938497],
  [126.6350849, 37.3938574], [126.6351528, 37.3938838],
  [126.6352115, 37.3939253], [126.6352451, 37.3939704],
  [126.6352694, 37.3940506], [126.6352603, 37.3941305],
  [126.6352329, 37.3941816], [126.6351699, 37.3942424],
  [126.6350725, 37.3942917], [126.6349688, 37.3943361],
  [126.6349256, 37.3943637], [126.6349094, 37.3943963],
  [126.6349539, 37.3944215], [126.6349779, 37.3944553],
  [126.6349810, 37.3945455], [126.6349599, 37.3946005],
  [126.6349218, 37.3946375], [126.6348671, 37.3946554],
  [126.6348045, 37.3946566], [126.6347476, 37.3946407],
  [126.6346967, 37.3945945], [126.6346757, 37.3945322],
  [126.6346667, 37.3944632], [126.6346167, 37.3944338],
  [126.6345408, 37.3944300], [126.6344790, 37.3943940],
];

const tribowlSpecs = [
  // The shells sit slightly inside the shared OSM roof outline. That small
  // overhang is important: without it the three volumes read as cylinders.
  { center: [-20.4, -8.8], radius: [17.7, 12.7], rotation: -0.12 },
  { center: [16.3, 20.5], radius: [25.9, 22.1], rotation: 0.08 },
  { center: [0.0, -28.4], radius: [15.8, 17.9], rotation: 0.04 },
];

function bowlScaleAt(t) {
  // Matched against 01-front / 02-right-front: the concrete feet are broad,
  // then the shells flare continuously instead of pinching into sharp cones.
  const eased = 0.58 * t + 0.42 * Math.pow(t, 1.7);
  return 0.255 + 0.745 * eased;
}

function bowlPoint(spec, t, angle, extra = 0) {
  const scale = bowlScaleAt(t);
  const x = Math.cos(angle) * (spec.radius[0] * scale + extra);
  const z = Math.sin(angle) * (spec.radius[1] * scale + extra);
  const cos = Math.cos(spec.rotation);
  const sin = Math.sin(spec.rotation);
  // The real shells lean outward as they rise instead of behaving like three
  // perfectly centred cones. Pull the feet toward the shared middle and let
  // each bowl arrive at its own roof lobe.
  const centerBlend = 0.96 + 0.04 * (t * t * (3 - 2 * t));
  return new THREE.Vector3(
    spec.center[0] * centerBlend + x * cos - z * sin,
    1.18 + t * (tribowlHeight - 1.56),
    spec.center[1] * centerBlend + x * sin + z * cos
  );
}

function createSeededRandom(seed) {
  let value = seed >>> 0;
  return () => {
    value = (value * 1664525 + 1013904223) >>> 0;
    return value / 4294967296;
  };
}

function configureTexture(texture, renderer, { color = false, repeat = [1, 1] } = {}) {
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(...repeat);
  texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  if (color) texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  return texture;
}

function createTribowlSurfaceTextures(renderer) {
  const metalSize = 1024;
  const metalCanvas = document.createElement("canvas");
  const metalBumpCanvas = document.createElement("canvas");
  const metalRoughnessCanvas = document.createElement("canvas");
  [metalCanvas, metalBumpCanvas, metalRoughnessCanvas].forEach((canvas) => {
    canvas.width = metalSize;
    canvas.height = metalSize;
  });
  const metal = metalCanvas.getContext("2d");
  const metalBump = metalBumpCanvas.getContext("2d");
  const metalRoughness = metalRoughnessCanvas.getContext("2d");
  const random = createSeededRandom(313555557);
  const columns = 24;
  const rows = 14;
  const panelWidth = metalSize / columns;
  const panelHeight = metalSize / rows;

  metal.fillStyle = "#879593";
  metal.fillRect(0, 0, metalSize, metalSize);
  metalBump.fillStyle = "#8f8f8f";
  metalBump.fillRect(0, 0, metalSize, metalSize);
  metalRoughness.fillStyle = "#777777";
  metalRoughness.fillRect(0, 0, metalSize, metalSize);

  for (let row = -1; row <= rows; row += 1) {
    const stagger = row % 2 ? panelWidth * 0.5 : 0;
    for (let column = -1; column <= columns; column += 1) {
      const x = column * panelWidth + stagger;
      const y = row * panelHeight;
      const lightness = 55 + random() * 5;
      const hue = 178 + random() * 3;
      const gradient = metal.createLinearGradient(x, y, x + panelWidth, y + panelHeight);
      gradient.addColorStop(0, `hsl(${hue} 8% ${lightness + 3}%)`);
      gradient.addColorStop(0.48, `hsl(${hue} 7% ${lightness}%)`);
      gradient.addColorStop(1, `hsl(${hue} 9% ${lightness - 3}%)`);
      metal.fillStyle = gradient;
      metal.fillRect(x + 2, y + 2, panelWidth - 4, panelHeight - 4);
      metal.strokeStyle = "rgba(20,31,31,.4)";
      metal.lineWidth = 1.25;
      metal.strokeRect(x + 1, y + 1, panelWidth - 2, panelHeight - 2);
      metal.strokeStyle = "rgba(224,234,232,.26)";
      metal.lineWidth = 1;
      metal.beginPath();
      metal.moveTo(x + 3, y + 3);
      metal.lineTo(x + panelWidth - 3, y + 3);
      metal.stroke();

      metalBump.fillStyle = "#9c9c9c";
      metalBump.fillRect(x + 3, y + 3, panelWidth - 6, panelHeight - 6);
      metalBump.strokeStyle = "#5b5b5b";
      metalBump.lineWidth = 1.5;
      metalBump.strokeRect(x + 1, y + 1, panelWidth - 2, panelHeight - 2);

      const roughness = Math.round(106 + random() * 18);
      metalRoughness.fillStyle = `rgb(${roughness},${roughness},${roughness})`;
      metalRoughness.fillRect(x + 3, y + 3, panelWidth - 6, panelHeight - 6);
      metalRoughness.strokeStyle = "#b8b8b8";
      metalRoughness.lineWidth = 1.5;
      metalRoughness.strokeRect(x + 1, y + 1, panelWidth - 2, panelHeight - 2);

      metal.strokeStyle = "rgba(226,235,232,.07)";
      metal.lineWidth = 0.7;
      for (let scratch = 0; scratch < 5; scratch += 1) {
        const scratchY = y + 5 + random() * (panelHeight - 10);
        metal.beginPath();
        metal.moveTo(x + 5, scratchY);
        metal.lineTo(x + panelWidth - 5, scratchY + (random() - 0.5) * 1.5);
        metal.stroke();
      }
    }
  }

  const concreteSize = 512;
  const concreteCanvas = document.createElement("canvas");
  const concreteBumpCanvas = document.createElement("canvas");
  concreteCanvas.width = concreteBumpCanvas.width = concreteSize;
  concreteCanvas.height = concreteBumpCanvas.height = concreteSize;
  const concrete = concreteCanvas.getContext("2d");
  const concreteBump = concreteBumpCanvas.getContext("2d");
  const concretePixels = concrete.createImageData(concreteSize, concreteSize);
  const bumpPixels = concreteBump.createImageData(concreteSize, concreteSize);
  const concreteRandom = createSeededRandom(187500);
  for (let index = 0; index < concretePixels.data.length; index += 4) {
    const grain = Math.round((concreteRandom() - 0.5) * 22);
    concretePixels.data[index] = 171 + grain;
    concretePixels.data[index + 1] = 176 + grain;
    concretePixels.data[index + 2] = 171 + grain;
    concretePixels.data[index + 3] = 255;
    const bump = 128 + grain * 2;
    bumpPixels.data[index] = bump;
    bumpPixels.data[index + 1] = bump;
    bumpPixels.data[index + 2] = bump;
    bumpPixels.data[index + 3] = 255;
  }
  concrete.putImageData(concretePixels, 0, 0);
  concreteBump.putImageData(bumpPixels, 0, 0);

  return {
    metalMap: configureTexture(new THREE.CanvasTexture(metalCanvas), renderer, {
      color: true,
      repeat: [1.5, 1.25],
    }),
    metalBump: configureTexture(new THREE.CanvasTexture(metalBumpCanvas), renderer, {
      repeat: [1.5, 1.25],
    }),
    metalRoughness: configureTexture(new THREE.CanvasTexture(metalRoughnessCanvas), renderer, {
      repeat: [1.5, 1.25],
    }),
    concreteMap: configureTexture(new THREE.CanvasTexture(concreteCanvas), renderer, {
      color: true,
      repeat: [2.2, 1.15],
    }),
    concreteBump: configureTexture(new THREE.CanvasTexture(concreteBumpCanvas), renderer, {
      repeat: [2.2, 1.15],
    }),
  };
}

function createTribowlWaterTextures(renderer) {
  const size = 512;
  const colorCanvas = document.createElement("canvas");
  const bumpCanvas = document.createElement("canvas");
  const alphaCanvas = document.createElement("canvas");
  colorCanvas.width = bumpCanvas.width = size;
  colorCanvas.height = bumpCanvas.height = size;
  alphaCanvas.width = alphaCanvas.height = size;
  const colorContext = colorCanvas.getContext("2d");
  const bumpContext = bumpCanvas.getContext("2d");
  const alphaContext = alphaCanvas.getContext("2d");
  const colorPixels = colorContext.createImageData(size, size);
  const bumpPixels = bumpContext.createImageData(size, size);
  const alphaPixels = alphaContext.createImageData(size, size);

  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      const index = (y * size + x) * 4;
      const longWave = Math.sin(x * 0.105 + Math.sin(y * 0.031) * 2.2);
      const crossWave = Math.sin(y * 0.19 + x * 0.025) * 0.46;
      const fineWave = Math.sin((x + y) * 0.39) * 0.16;
      const wave = longWave * 0.58 + crossWave + fineWave;
      const highlight = Math.max(0, wave - 0.62) * 22;
      colorPixels.data[index] = 42 + highlight;
      colorPixels.data[index + 1] = 104 + highlight;
      colorPixels.data[index + 2] = 120 + highlight;
      colorPixels.data[index + 3] = 255;
      const bump = Math.round(128 + wave * 34);
      bumpPixels.data[index] = bump;
      bumpPixels.data[index + 1] = bump;
      bumpPixels.data[index + 2] = bump;
      bumpPixels.data[index + 3] = 255;
      const edgeDistance = Math.min(x, y, size - 1 - x, size - 1 - y);
      const feather = Math.max(0, Math.min(1, edgeDistance / 52));
      const alpha = Math.round(feather * feather * (3 - 2 * feather) * 255);
      alphaPixels.data[index] = alpha;
      alphaPixels.data[index + 1] = alpha;
      alphaPixels.data[index + 2] = alpha;
      alphaPixels.data[index + 3] = 255;
    }
  }
  colorContext.putImageData(colorPixels, 0, 0);
  bumpContext.putImageData(bumpPixels, 0, 0);
  alphaContext.putImageData(alphaPixels, 0, 0);
  const alphaTexture = new THREE.CanvasTexture(alphaCanvas);
  alphaTexture.wrapS = THREE.ClampToEdgeWrapping;
  alphaTexture.wrapT = THREE.ClampToEdgeWrapping;
  alphaTexture.needsUpdate = true;

  return {
    color: configureTexture(new THREE.CanvasTexture(colorCanvas), renderer, {
      color: true,
      repeat: [5.5, 7.5],
    }),
    bump: configureTexture(new THREE.CanvasTexture(bumpCanvas), renderer, {
      repeat: [5.5, 7.5],
    }),
    alpha: alphaTexture,
  };
}

function createBowlShell(spec, materials, copingMaterial, panelLineMaterial) {
  const bowl = new THREE.Group();
  // The construction model divided every shell into 48 radial sections. The
  // denser web mesh keeps those free-form surfaces smooth at walking distance.
  const levels = 42;
  const segments = 96;
  const positions = [];
  const uvs = [];
  const indices = [];

  for (let level = 0; level <= levels; level += 1) {
    const t = level / levels;
    for (let segment = 0; segment < segments; segment += 1) {
      const angle = segment / segments * Math.PI * 2;
      const point = bowlPoint(spec, t, angle);
      positions.push(point.x, point.y, point.z);
      uvs.push(segment / segments, t);
    }
  }

  for (let level = 0; level < levels; level += 1) {
    const groupStart = indices.length;
    for (let segment = 0; segment < segments; segment += 1) {
      const next = (segment + 1) % segments;
      const a = level * segments + segment;
      const b = level * segments + next;
      const c = (level + 1) * segments + next;
      const d = (level + 1) * segments + segment;
      indices.push(a, d, b, b, d, c);
    }
    // Construction references place the double-curved exposed concrete below
    // roughly 6 m; the much larger upper surface is anodized aluminium.
    const materialIndex = level / levels < 0.32 ? 0 : 1;
    bowl.userData.groups ||= [];
    bowl.userData.groups.push([groupStart, indices.length - groupStart, materialIndex]);
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  bowl.userData.groups.forEach(([start, count, materialIndex]) => {
    geometry.addGroup(start, count, materialIndex);
  });
  const shell = new THREE.Mesh(geometry, materials);
  shell.castShadow = false;
  shell.receiveShadow = false;
  bowl.add(shell);

  // The supplied close views are defined by the horizontal aluminium panel
  // courses. Geometry lines remain legible at map distance, unlike a bump map
  // alone, and follow the double-curved shell without image projection warp.
  for (let course = 0; course < 9; course += 1) {
    const t = 0.34 + course * 0.071;
    const coursePoints = Array.from({ length: 145 }, (_, index) =>
      bowlPoint(spec, t, index / 144 * Math.PI * 2, 0.035)
    );
    const courseLine = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(coursePoints),
      panelLineMaterial
    );
    courseLine.userData.restorePart = true;
    bowl.add(courseLine);
  }

  for (let seam = 0; seam < 16; seam += 1) {
    const angle = seam / 16 * Math.PI * 2;
    const seamPoints = Array.from({ length: 25 }, (_, index) =>
      bowlPoint(spec, 0.33 + index / 24 * 0.66, angle, 0.04)
    );
    const seamLine = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(seamPoints),
      panelLineMaterial
    );
    seamLine.userData.restorePart = true;
    bowl.add(seamLine);
  }

  // Close the lower ring with the rounded concrete toe visible in the CATIA
  // fabrication model. This replaces the detached cylindrical supports used
  // by the earlier placeholder.
  const toeScale = bowlScaleAt(0);
  const toe = new THREE.Mesh(
    new THREE.SphereGeometry(1, 64, 18, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2),
    materials[0]
  );
  toe.scale.set(spec.radius[0] * toeScale, 1.16, spec.radius[1] * toeScale);
  toe.rotation.y = -spec.rotation;
  toe.position.set(spec.center[0] * 0.96, 1.18, spec.center[1] * 0.96);
  toe.castShadow = false;
  toe.receiveShadow = false;
  bowl.add(toe);

  const copingPoints = Array.from({ length: 144 }, (_, index) =>
    bowlPoint(spec, 0.992, index / 144 * Math.PI * 2, 0.05)
  );
  bowl.add(new THREE.LineLoop(
    new THREE.BufferGeometry().setFromPoints(copingPoints),
    copingMaterial
  ));

  bowl.userData.restorePart = true;
  return bowl;
}

function createArchRibbon(start, end, peakHeight, width, thickness, material) {
  const segments = 48;
  const positions = [];
  const indices = [];
  const direction = new THREE.Vector2(end.x - start.x, end.z - start.z).normalize();
  const side = new THREE.Vector2(-direction.y, direction.x).multiplyScalar(width * 0.5);

  for (let index = 0; index <= segments; index += 1) {
    const t = index / segments;
    const arch = Math.sin(Math.PI * t);
    const centerX = THREE.MathUtils.lerp(start.x, end.x, t);
    const centerZ = THREE.MathUtils.lerp(start.z, end.z, t);
    const centerY = THREE.MathUtils.lerp(start.y, end.y, t) + arch * peakHeight;
    for (const yOffset of [-thickness * 0.5, thickness * 0.5]) {
      positions.push(centerX - side.x, centerY + yOffset, centerZ - side.y);
      positions.push(centerX + side.x, centerY + yOffset, centerZ + side.y);
    }
  }

  for (let index = 0; index < segments; index += 1) {
    const a = index * 4;
    const b = (index + 1) * 4;
    indices.push(
      a, b, a + 1, a + 1, b, b + 1,
      a + 2, a + 3, b + 2, a + 3, b + 3, b + 2,
      a, a + 2, b, a + 2, b + 2, b,
      a + 1, b + 1, a + 3, a + 3, b + 1, b + 3
    );
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  const ribbon = new THREE.Mesh(geometry, material);
  ribbon.castShadow = false;
  ribbon.receiveShadow = false;
  ribbon.userData.restorePart = true;
  ribbon.userData.photorealReplacement = true;
  return ribbon;
}

function createTribowlTree(materials, scale = 1) {
  const tree = new THREE.Group();
  const trunk = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12 * scale, 0.2 * scale, 3.5 * scale, 8),
    materials.trunk
  );
  trunk.position.y = 1.75 * scale;
  tree.add(trunk);
  [
    [-0.55, 3.45, 0.05, 0.95],
    [0.55, 3.65, 0.18, 0.86],
    [0.05, 4.25, -0.12, 1.0],
    [-0.08, 3.8, 0.62, 0.78],
  ].forEach(([x, y, z, crownScale]) => {
    const crown = new THREE.Mesh(
      new THREE.IcosahedronGeometry(0.92 * scale * crownScale, 1),
      materials.crown
    );
    crown.scale.set(1, 1.08, 0.84);
    crown.position.set(x * scale, y * scale, z * scale);
    tree.add(crown);
  });
  tree.userData.tribowlContext = true;
  return tree;
}

function createRectRingMesh(outerWidth, outerDepth, innerWidth, innerDepth, material, y) {
  const shape = new THREE.Shape();
  shape.moveTo(-outerWidth * 0.5, -outerDepth * 0.5);
  shape.lineTo(outerWidth * 0.5, -outerDepth * 0.5);
  shape.lineTo(outerWidth * 0.5, outerDepth * 0.5);
  shape.lineTo(-outerWidth * 0.5, outerDepth * 0.5);
  shape.closePath();
  const hole = new THREE.Path();
  hole.moveTo(-innerWidth * 0.5, -innerDepth * 0.5);
  hole.lineTo(-innerWidth * 0.5, innerDepth * 0.5);
  hole.lineTo(innerWidth * 0.5, innerDepth * 0.5);
  hole.lineTo(innerWidth * 0.5, -innerDepth * 0.5);
  hole.closePath();
  shape.holes.push(hole);
  const mesh = new THREE.Mesh(new THREE.ShapeGeometry(shape), material);
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = y;
  mesh.userData.tribowlContext = true;
  return mesh;
}

function createBeamBetween(start, end, radius, material, radialSegments = 7) {
  const direction = end.clone().sub(start);
  const beam = new THREE.Mesh(
    new THREE.CylinderGeometry(radius, radius, direction.length(), radialSegments),
    material
  );
  beam.position.copy(start).add(end).multiplyScalar(0.5);
  beam.quaternion.setFromUnitVectors(
    new THREE.Vector3(0, 1, 0),
    direction.clone().normalize()
  );
  return beam;
}

function createRailingSegment(start, end, material, postSpacing = 3.2) {
  const railing = new THREE.Group();
  const direction = end.clone().sub(start);
  const length = direction.length();
  const angle = Math.atan2(direction.z, direction.x);
  [0.52, 0.92].forEach((height) => {
    const rail = new THREE.Mesh(
      new THREE.BoxGeometry(length, 0.045, 0.055),
      material
    );
    rail.position.copy(start).add(end).multiplyScalar(0.5);
    rail.position.y = height;
    rail.rotation.y = -angle;
    railing.add(rail);
  });
  const posts = Math.max(2, Math.ceil(length / postSpacing));
  for (let index = 0; index <= posts; index += 1) {
    const t = index / posts;
    const post = new THREE.Mesh(
      new THREE.CylinderGeometry(0.035, 0.045, 0.92, 7),
      material
    );
    post.position.lerpVectors(start, end, t);
    post.position.y = 0.46;
    railing.add(post);
  }
  railing.userData.tribowlContext = true;
  return railing;
}

function createTribowlModel(renderer) {
  const group = new THREE.Group();
  group.name = "Tri-Bowl Songdo · reference-driven clean reconstruction";

  const surfaceTextures = createTribowlSurfaceTextures(renderer);
  const waterTextures = createTribowlWaterTextures(renderer);

  const concrete = new THREE.MeshStandardMaterial({
    color: 0xb4b8b5,
    map: surfaceTextures.concreteMap,
    bumpMap: surfaceTextures.concreteBump,
    bumpScale: 0.075,
    roughness: 0.88,
    metalness: 0.03,
    emissive: 0x202522,
    emissiveIntensity: 0.06,
    side: THREE.DoubleSide,
  });
  const anodizedAluminum = new THREE.MeshStandardMaterial({
    color: 0xb9c0be,
    map: surfaceTextures.metalMap,
    bumpMap: surfaceTextures.metalBump,
    bumpScale: 0.018,
    roughnessMap: surfaceTextures.metalRoughness,
    roughness: 0.53,
    metalness: 0.42,
    emissive: 0x26312f,
    emissiveIntensity: 0.055,
    side: THREE.DoubleSide,
  });
  const copingMaterial = new THREE.LineBasicMaterial({
    color: 0xe7ecea,
    transparent: true,
    opacity: 0.74,
  });
  const panelLineMaterial = new THREE.LineBasicMaterial({
    color: 0x4c5957,
    transparent: true,
    opacity: 0.36,
  });
  const roofCanvas = document.createElement("canvas");
  roofCanvas.width = 128;
  roofCanvas.height = 128;
  const roofContext = roofCanvas.getContext("2d");
  roofContext.fillStyle = "#a6b3b0";
  roofContext.fillRect(0, 0, 128, 128);
  roofContext.strokeStyle = "rgba(48,67,66,.25)";
  roofContext.lineWidth = 1;
  for (let offset = 0; offset <= 128; offset += 24) {
    roofContext.beginPath();
    roofContext.moveTo(offset, 0);
    roofContext.lineTo(offset, 128);
    roofContext.stroke();
    roofContext.beginPath();
    roofContext.moveTo(0, offset);
    roofContext.lineTo(128, offset);
    roofContext.stroke();
  }
  roofContext.strokeStyle = "rgba(228,239,236,.28)";
  roofContext.beginPath();
  roofContext.moveTo(0, 128);
  roofContext.lineTo(128, 0);
  roofContext.stroke();
  const roofTexture = new THREE.CanvasTexture(roofCanvas);
  roofTexture.colorSpace = THREE.SRGBColorSpace;
  roofTexture.wrapS = THREE.RepeatWrapping;
  roofTexture.wrapT = THREE.RepeatWrapping;
  roofTexture.repeat.set(0.055, 0.055);
  const roofMaterial = new THREE.MeshStandardMaterial({
    color: 0xaeb6b3,
    map: roofTexture,
    roughness: 0.54,
    metalness: 0.32,
    emissive: 0x26302e,
    emissiveIntensity: 0.04,
    side: THREE.DoubleSide,
  });
  const roofSideMaterial = new THREE.MeshStandardMaterial({
    color: 0x6d7674,
    roughness: 0.56,
    metalness: 0.32,
    side: THREE.DoubleSide,
  });
  const waterMaterial = new THREE.MeshStandardMaterial({
    color: 0x18383d,
    map: waterTextures.color,
    bumpMap: waterTextures.bump,
    alphaMap: waterTextures.alpha,
    bumpScale: 0.13,
    roughness: 0.18,
    metalness: 0.18,
    emissive: 0x07181c,
    emissiveIntensity: 0.12,
    transparent: true,
    opacity: 0.9,
    depthWrite: true,
    side: THREE.DoubleSide,
  });
  const bridgeMaterial = new THREE.MeshStandardMaterial({
    color: 0xd2d1c9,
    map: surfaceTextures.concreteMap,
    bumpMap: surfaceTextures.concreteBump,
    bumpScale: 0.035,
    roughness: 0.7,
    metalness: 0.08,
    emissive: 0x323a38,
    emissiveIntensity: 0.18,
  });
  const bridgeMetalMaterial = new THREE.MeshStandardMaterial({
    color: 0xdfe5e2,
    roughness: 0.28,
    metalness: 0.66,
  });
  const pool = new THREE.Mesh(new THREE.PlaneGeometry(82, 102, 72, 84), waterMaterial);
  pool.rotation.x = -Math.PI / 2;
  pool.position.set(0, 0.075, 0);
  pool.name = "reflecting-pool";
  pool.userData.tribowlContext = true;
  group.add(pool);
  const rippleGroup = new THREE.Group();
  rippleGroup.name = "reflecting-pool-ripples";
  rippleGroup.userData.tribowlContext = true;
  const rippleMaterial = new THREE.LineBasicMaterial({
    color: 0xb8e4e8,
    transparent: true,
    opacity: 0.2,
    depthWrite: false,
  });
  for (let row = 0; row < 23; row += 1) {
    const z = -47 + row * 4.25;
    const points = [];
    for (let segment = 0; segment <= 56; segment += 1) {
      const x = -38.5 + segment * (77 / 56);
      points.push(new THREE.Vector3(
        x,
        0.13 + Math.sin(segment * 0.72 + row * 0.9) * 0.012,
        z + Math.sin(segment * 0.44 + row * 0.62) * 0.24
      ));
    }
    rippleGroup.add(new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(points),
      rippleMaterial
    ));
  }
  group.add(rippleGroup);
  tribowlSpecs.forEach((spec, index) => {
    const lowerShell = concrete.clone();
    const upperShell = anodizedAluminum.clone();
    const lightnessOffset = [0.025, -0.012, 0.008][index];
    lowerShell.color.offsetHSL(0, 0, lightnessOffset);
    upperShell.color.offsetHSL(0, 0, lightnessOffset);
    const bowl = createBowlShell(
      spec,
      [lowerShell, upperShell],
      copingMaterial,
      panelLineMaterial
    );
    bowl.userData.photorealReplacement = true;
    group.add(bowl);
  });

  // Reference 01/03 shows two large, open concrete portals tying the three
  // independent shells together. They are structural ribbons, not another
  // opaque ground slab, so the reflecting pool remains visible beneath them.
  group.add(createArchRibbon(
    new THREE.Vector3(-14.8, 2.2, -7.4),
    new THREE.Vector3(7.2, 2.6, 11.2),
    8.8,
    4.6,
    1.35,
    concrete
  ));
  group.add(createArchRibbon(
    new THREE.Vector3(1.4, 2.1, -21.7),
    new THREE.Vector3(12.4, 2.8, 8.2),
    9.6,
    5.2,
    1.45,
    concrete
  ));

  const shapePoints = tribowlOutline.map((lngLat) => lngLatToLocal(lngLat, tribowlLngLat));
  const roofShape = new THREE.Shape();
  shapePoints.forEach((point, index) => {
    if (index === 0) roofShape.moveTo(point.x, -point.z);
    else roofShape.lineTo(point.x, -point.z);
  });
  roofShape.closePath();
  const roofGeometry = new THREE.ExtrudeGeometry(roofShape, {
    depth: 0.3,
    bevelEnabled: true,
    bevelSegments: 2,
    bevelSize: 0.07,
    bevelThickness: 0.06,
  });
  roofGeometry.rotateX(-Math.PI / 2);
  const roof = new THREE.Mesh(roofGeometry, [roofMaterial, roofSideMaterial]);
  roof.position.y = tribowlHeight - 0.18;
  roof.name = "continuous-flat-roof";
  roof.userData.photorealReplacement = true;
  group.add(roof);

  const roofOutlinePoints = shapePoints.map((point) =>
    new THREE.Vector3(point.x, tribowlHeight + 0.16, point.z)
  );
  const roofOutline = new THREE.LineLoop(
    new THREE.BufferGeometry().setFromPoints(roofOutlinePoints),
    new THREE.LineBasicMaterial({ color: 0xd9ece7, transparent: true, opacity: 0.52 })
  );
  roofOutline.userData.photorealReplacement = true;
  group.add(roofOutline);

  const skylightMaterial = new THREE.MeshStandardMaterial({
    color: 0x7d9696,
    roughness: 0.22,
    metalness: 0.58,
    emissive: 0x1e3030,
    emissiveIntensity: 0.08,
  });
  [
    [-25, -7, 0.2], [-18, -3, -0.35],
    [7, 18, 0.15], [17, 22, -0.3], [27, 18, 0.28],
    [-3, -27, 0.12], [5, -24, -0.2],
  ].forEach(([x, z, rotation]) => {
    const skylight = new THREE.Mesh(
      new THREE.ConeGeometry(1.55, 1.35, 3),
      skylightMaterial
    );
    skylight.position.set(x, tribowlHeight + 0.72, z);
    skylight.rotation.y = rotation;
    skylight.scale.z = 1.8;
    skylight.userData.photorealReplacement = true;
    group.add(skylight);
  });

  const pavingMaterial = new THREE.MeshStandardMaterial({
    color: 0xc7c4ba,
    map: surfaceTextures.concreteMap,
    bumpMap: surfaceTextures.concreteBump,
    bumpScale: 0.024,
    roughness: 0.92,
  });
  const plantingMaterial = new THREE.MeshStandardMaterial({
    color: 0x536344,
    roughness: 0.95,
  });
  const curbMaterial = new THREE.MeshStandardMaterial({
    color: 0x9d9c94,
    roughness: 0.88,
  });
  const shrubMaterials = [
    new THREE.MeshStandardMaterial({ color: 0x52663f, roughness: 0.96 }),
    new THREE.MeshStandardMaterial({ color: 0x7a7748, roughness: 0.98 }),
    new THREE.MeshStandardMaterial({ color: 0x765a42, roughness: 0.97 }),
    new THREE.MeshStandardMaterial({ color: 0x6f8252, roughness: 0.96 }),
  ];
  const trunkMaterial = new THREE.MeshStandardMaterial({ color: 0x5b4533, roughness: 1 });
  const crownMaterial = new THREE.MeshStandardMaterial({ color: 0x61714d, roughness: 0.94 });

  // A complete pale-stone promenade wraps the black reflecting pool.
  const poolPromenade = createRectRingMesh(88, 108, 82, 102, pavingMaterial, 0.14);
  poolPromenade.name = "four-sided-pool-promenade";
  group.add(poolPromenade);
  const planterBed = createRectRingMesh(96, 116, 90, 110, plantingMaterial, 0.11);
  planterBed.name = "landscaped-perimeter-bed";
  group.add(planterBed);
  const outerWalk = createRectRingMesh(102, 122, 96, 116, pavingMaterial, 0.135);
  outerWalk.name = "outer-canal-promenade";
  group.add(outerWalk);
  const poolCurb = createRectRingMesh(84, 104, 82, 102, curbMaterial, 0.24);
  poolCurb.name = "reflecting-pool-curb";
  group.add(poolCurb);
  [
    [0, -56, 5, 12], [0, 56, 5, 12],
    [-46.5, -18, 12, 4.5], [-46.5, 24, 12, 4.5],
    [46.5, -16, 12, 4.5], [46.5, 28, 12, 4.5],
  ].forEach(([x, z, width, depth]) => {
    const gardenPath = new THREE.Mesh(
      new THREE.BoxGeometry(width, 0.12, depth),
      pavingMaterial
    );
    gardenPath.position.set(x, 0.24, z);
    gardenPath.userData.tribowlContext = true;
    group.add(gardenPath);
  });

  // Fine metal rails follow all four inner pool edges, as in the reference.
  const railingInsetX = 40.75;
  const railingInsetZ = 50.75;
  [
    [new THREE.Vector3(-railingInsetX, 0, -railingInsetZ), new THREE.Vector3(railingInsetX, 0, -railingInsetZ)],
    [new THREE.Vector3(railingInsetX, 0, railingInsetZ), new THREE.Vector3(-railingInsetX, 0, railingInsetZ)],
    [new THREE.Vector3(-railingInsetX, 0, railingInsetZ), new THREE.Vector3(-railingInsetX, 0, -railingInsetZ)],
    [new THREE.Vector3(railingInsetX, 0, -railingInsetZ), new THREE.Vector3(railingInsetX, 0, railingInsetZ)],
  ].forEach(([start, end]) => group.add(createRailingSegment(start, end, bridgeMetalMaterial)));

  // The bridge uses the live map's existing eastern waterway. No synthetic
  // water plane is drawn over roads or labels.
  const walkway = new THREE.Group();
  walkway.userData.tribowlContext = true;
  const bridgeLength = 26;
  const bridgeWidth = 3.2;
  const deck = new THREE.Mesh(
    new THREE.BoxGeometry(bridgeLength, 0.36, bridgeWidth),
    bridgeMaterial
  );
  deck.position.y = 0.3;
  walkway.add(deck);
  const archCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-12.5, 0.42, 0),
    new THREE.Vector3(-6.5, 4.6, 0),
    new THREE.Vector3(0, 7.2, 0),
    new THREE.Vector3(6.5, 4.6, 0),
    new THREE.Vector3(12.5, 0.42, 0),
  ]);
  [-bridgeWidth * 0.5, bridgeWidth * 0.5].forEach((sideZ) => {
    const sideCurve = new THREE.CatmullRomCurve3(
      archCurve.points.map((point) => new THREE.Vector3(point.x, point.y, sideZ))
    );
    walkway.add(new THREE.Mesh(
      new THREE.TubeGeometry(sideCurve, 64, 0.3, 10, false),
      bridgeMetalMaterial
    ));
    const handrail = new THREE.Mesh(
      new THREE.BoxGeometry(bridgeLength, 0.07, 0.07),
      bridgeMetalMaterial
    );
    handrail.position.set(0, 1.18, sideZ);
    walkway.add(handrail);
    for (let x = -10; x <= 10; x += 2.5) {
      const t = (x + 12.5) / 25;
      const top = sideCurve.getPoint(t);
      walkway.add(createBeamBetween(
        new THREE.Vector3(x, 0.48, sideZ),
        top,
        0.045,
        bridgeMetalMaterial,
        6
      ));
    }
  });
  for (let x = -10; x < 10; x += 2.5) {
    const leftTop = new THREE.Vector3(
      x + 2.5,
      archCurve.getPoint((x + 15) / 25).y,
      -bridgeWidth * 0.5
    );
    const rightDeck = new THREE.Vector3(x, 0.5, bridgeWidth * 0.5);
    walkway.add(createBeamBetween(rightDeck, leftTop, 0.032, bridgeMetalMaterial, 6));
    walkway.add(createBeamBetween(
      new THREE.Vector3(x, 0.5, -bridgeWidth * 0.5),
      new THREE.Vector3(x + 2.5, leftTop.y, bridgeWidth * 0.5),
      0.032,
      bridgeMetalMaterial,
      6
    ));
  }
  walkway.position.set(57, 0.48, 18);
  walkway.rotation.y = 0.05;
  walkway.name = "map-aligned-east-arch-pedestrian-bridge";
  group.add(walkway);

  // Dense low planting replaces the previous flat green strip.
  const landscape = new THREE.Group();
  landscape.name = "mixed-shrub-perimeter";
  landscape.userData.tribowlContext = true;
  const landscapeRandom = createSeededRandom(250313);
  const plantingZones = [
    { x: [-42, 42], z: [-56, -52], count: 32 },
    { x: [-42, 42], z: [52, 56], count: 32 },
    { x: [-48, -44], z: [-48, 48], count: 28 },
    { x: [44, 48], z: [-48, 48], count: 24 },
  ];
  plantingZones.forEach((zone) => {
    for (let index = 0; index < zone.count; index += 1) {
      const x = THREE.MathUtils.lerp(zone.x[0], zone.x[1], landscapeRandom());
      const z = THREE.MathUtils.lerp(zone.z[0], zone.z[1], landscapeRandom());
      const radius = 0.5 + landscapeRandom() * 0.72;
      const shrub = new THREE.Mesh(
        new THREE.DodecahedronGeometry(radius, 0),
        shrubMaterials[Math.floor(landscapeRandom() * shrubMaterials.length)]
      );
      shrub.scale.set(1.2 + landscapeRandom() * 0.7, 0.55 + landscapeRandom() * 0.45, 0.9);
      shrub.position.set(x, 0.35 + radius * 0.35, z);
      shrub.rotation.y = landscapeRandom() * Math.PI;
      landscape.add(shrub);
    }
  });
  group.add(landscape);

  [
    [-46, -42, 0.74], [-46, -14, 0.82], [-46, 17, 0.78], [-46, 43, 0.84],
    [-31, -54, 0.76], [-5, -54, 0.82], [24, -54, 0.74],
    [-31, 54, 0.78], [-4, 54, 0.84], [28, 54, 0.76], [46, 39, 0.8],
  ].forEach(([x, z, scale]) => {
    const tree = createTribowlTree({ trunk: trunkMaterial, crown: crownMaterial }, scale);
    tree.position.set(x, 0.28, z);
    group.add(tree);
  });

  const offset = lngLatToLocal(tribowlLngLat);
  group.position.copy(offset);
  group.userData.groundY = offset.y;
  group.userData.displayHeight = tribowlHeight;
  return group;
}

function setTribowlHybridVisibility(model, restored, replacementMode = "fallback") {
  if (!model) return;
  // Learner-facing view: show only the Rodin GLB. If it fails, show only the
  // generated building fallback; never draw synthetic pools, landscaping,
  // paths, railings, waterways or bridges over the live map.
  model.visible = restored && replacementMode === "fallback";
  model.scale.set(1, 1, 1);
  if (!model.visible) return;
  model.children.forEach((child) => {
    if (child.userData.photorealReplacement) {
      child.visible = restored;
    } else if (child.userData.tribowlContext) {
      child.visible = false;
    }
  });
}

function setTileMaterialReveal(materials, revealAmount) {
  materials.forEach((material) => {
    const source = material.userData.incheonGoSourceMaterial;
    if (!source) return;
    const nextTransparent = source.transparent || revealAmount < 0.999;
    const nextDepthWrite = source.depthWrite && revealAmount >= 0.999;
    const programStateChanged = material.transparent !== nextTransparent;
    material.opacity = source.opacity * revealAmount;
    material.transparent = nextTransparent;
    material.depthWrite = nextDepthWrite;
    // `needsUpdate` recompiles the shader. Doing that for every tile on every
    // map frame stalls the UI; only transparency mode actually changes the
    // generated program and needs a refresh.
    if (programStateChanged) material.needsUpdate = true;
  });
}

function maskTribowlPhotorealMaterial(material, patchId, underlay) {
  if (material.userData.incheonGoPhotorealMask) return;
  material.userData.incheonGoPhotorealMask = true;

  const previousCompile = material.onBeforeCompile;
  const previousCacheKey = material.customProgramCacheKey?.bind(material);

  material.onBeforeCompile = function onBeforeCompile(shader, renderer) {
    previousCompile?.call(this, shader, renderer);
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        "#include <common>\nvarying vec3 vIncheonGoLocalPosition;"
      )
      .replace(
        "#include <worldpos_vertex>",
        "#include <worldpos_vertex>\n" +
        "vIncheonGoLocalPosition = (modelMatrix * vec4(transformed, 1.0)).xyz;"
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        "#include <common>\nvarying vec3 vIncheonGoLocalPosition;"
      )
      .replace(
        "#include <clipping_planes_fragment>",
        "#include <clipping_planes_fragment>\n" +
        "float edgeWest = smoothstep(-30.0, -23.0, vIncheonGoLocalPosition.x);\n" +
        "float edgeEast = 1.0 - smoothstep(57.0, 65.0, vIncheonGoLocalPosition.x);\n" +
        "float edgeNorth = smoothstep(-38.0, -30.0, vIncheonGoLocalPosition.z);\n" +
        "float edgeSouth = 1.0 - smoothstep(69.0, 77.0, vIncheonGoLocalPosition.z);\n" +
        "float groundWest = smoothstep(-16.0, -10.0, vIncheonGoLocalPosition.x);\n" +
        "float groundEast = 1.0 - smoothstep(50.0, 56.0, vIncheonGoLocalPosition.x);\n" +
        "float groundNorth = smoothstep(-29.0, -24.0, vIncheonGoLocalPosition.z);\n" +
        // Stop the photographed site before the southern roadside/median strip.
        "float groundSouth = 1.0 - smoothstep(50.0, 56.0, vIncheonGoLocalPosition.z);\n" +
        "float surveyedSite = groundWest * groundEast * groundNorth * groundSouth;\n" +
        // The ground crop must never be allowed to cut through Tri-Bowl itself.\n" +
        // These three soft ellipses follow the surveyed lobes in tile-local ENU\n" +
        // coordinates; the connector closes the small gaps where the bowls meet.\n" +
        "float lobeWest = 1.0 - smoothstep(0.94, 1.08, length(vec2((vIncheonGoLocalPosition.x + 9.6) / 22.0, (vIncheonGoLocalPosition.z - 8.2) / 17.0)));\n" +
        "float lobeNorth = 1.0 - smoothstep(0.94, 1.08, length(vec2((vIncheonGoLocalPosition.x - 27.1) / 30.0, (vIncheonGoLocalPosition.z - 37.5) / 26.0)));\n" +
        "float lobeSouth = 1.0 - smoothstep(0.94, 1.08, length(vec2((vIncheonGoLocalPosition.x - 10.8) / 19.5, (vIncheonGoLocalPosition.z + 11.4) / 21.5)));\n" +
        "float connectorX = smoothstep(-15.0, -10.0, vIncheonGoLocalPosition.x) * (1.0 - smoothstep(31.0, 36.0, vIncheonGoLocalPosition.x));\n" +
        "float connectorZ = smoothstep(-17.0, -12.0, vIncheonGoLocalPosition.z) * (1.0 - smoothstep(39.0, 44.0, vIncheonGoLocalPosition.z));\n" +
        // Protect only elevated architecture. The previous footprint-only
        // guard also preserved flat survey triangles behind the roof (the blue
        // ghost in the reference image).
        "float raisedArchitecture = smoothstep(-8.6, -6.8, vIncheonGoLocalPosition.y);\n" +
        "float architectureFootprint = max(max(lobeWest, lobeNorth), max(lobeSouth, connectorX * connectorZ));\n" +
        "float architectureGuard = architectureFootprint * raisedArchitecture;\n" +
        "float contextFade = edgeWest * edgeEast * edgeNorth * edgeSouth * surveyedSite;\n" +
        "float edgeFade = max(contextFade, architectureGuard);\n" +
        "if (edgeFade < 0.015) discard;\n" +
        "diffuseColor.a *= edgeFade;"
      );
  };
  material.customProgramCacheKey = () =>
    `${previousCacheKey?.() || ""}|incheon-go-tribowl-ground-separated-v19-${patchId}-${underlay ? "underlay" : "detail"}`;
}

function lngLatAltToEcef(longitude, latitude, altitude) {
  const semiMajor = 6378137;
  const eccentricitySquared = 6.69437999014e-3;
  const sinLatitude = Math.sin(latitude);
  const radius = semiMajor /
    Math.sqrt(1 - eccentricitySquared * sinLatitude * sinLatitude);
  return new THREE.Vector3(
    (radius + altitude) * Math.cos(latitude) * Math.cos(longitude),
    (radius + altitude) * Math.cos(latitude) * Math.sin(longitude),
    (radius * (1 - eccentricitySquared) + altitude) * sinLatitude
  );
}

function setupTribowlPhotorealTiles(layer) {
  layer.tribowlTilesScene = new THREE.Scene();
  layer.tribowlTilesRenderCamera = new THREE.Camera();
  layer.tribowlPhotorealGroup = new THREE.Group();
  layer.tribowlPhotorealGroup.name = "Tri-Bowl · Incheon iMap 2025 photoreal mesh";
  layer.tribowlPhotorealGroup.visible = false;
  layer.tribowlTilesScene.add(layer.tribowlPhotorealGroup);
  layer.tribowlPhotorealReady = false;
  layer.tribowlTilesLoadedModels = 0;
  layer.tribowlTileMaterials = new Set();

  // The selected official survey patch is about 115 × 111 m and contains the
  // complete Tri-Bowl, reflecting pool and immediate paths without pulling in
  // the rest of Songdo. The region is copied from the public 628 tileset root.
  const region = [
    2.210181162285654, 0.6526466137483673,
    2.2102038723396165, 0.6526644489539546,
    -18.02951296016419, 36.64027342181065,
  ];
  const longitude = (region[0] + region[2]) * 0.5;
  const latitude = (region[1] + region[3]) * 0.5;
  const altitude = (region[4] + region[5]) * 0.5;
  const ecefCenter = lngLatAltToEcef(longitude, latitude, altitude);
  const geodetic = {
    lng: longitude * 180 / Math.PI,
    lat: latitude * 180 / Math.PI,
    alt: altitude,
  };
  // iMap preserves the surveyed site elevation, while the basemap is flat at
  // zero. Lower the survey to the visual ground plane so it does not hover.
  const surveyGroundOffset = 4.6;
  layer.tribowlTilesLocalTransform = getMercatorTransform([
    geodetic.lng,
    geodetic.lat,
    geodetic.alt - surveyGroundOffset,
  ]);

  // iMap GLBs store absolute ECEF translation as [X, Z, -Y]. Convert it to
  // the app's local [east, up, south] frame before MapLibre projection.
  const sinLongitude = Math.sin(longitude);
  const cosLongitude = Math.cos(longitude);
  const sinLatitude = Math.sin(latitude);
  const cosLatitude = Math.cos(latitude);
  const tileToLocal = new THREE.Matrix4().set(
    -sinLongitude, 0, -cosLongitude, 0,
    cosLatitude * cosLongitude, sinLatitude, -cosLatitude * sinLongitude, 0,
    sinLatitude * cosLongitude, -cosLatitude, -sinLatitude * sinLongitude, 0,
    0, 0, 0, 1
  );
  const tileCenter = new THREE.Vector3(ecefCenter.x, ecefCenter.z, -ecefCenter.y);
  const moveToOrigin = new THREE.Matrix4().makeTranslation(
    -tileCenter.x,
    -tileCenter.y,
    -tileCenter.z
  );
  layer.tribowlPhotorealGroup.matrix.multiplyMatrices(tileToLocal, moveToOrigin);
  layer.tribowlPhotorealGroup.matrixAutoUpdate = false;
  layer.tribowlPhotorealGroup.updateMatrixWorld(true);
  layer.map.getContainer().dataset.tribowlTilesState =
    `medium-stream:${geodetic.lng.toFixed(6)},${geodetic.lat.toFixed(6)},${geodetic.alt.toFixed(1)}`;

  const dracoLoader = new DRACOLoader();
  dracoLoader.setDecoderPath(
    "https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/libs/draco/"
  );
  const ktx2Loader = new KTX2Loader();
  ktx2Loader.setTranscoderPath(
    "https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/libs/basis/"
  );
  ktx2Loader.detectSupport(layer.renderer);
  const tileGltfLoader = new GLTFLoader();
  tileGltfLoader.setDRACOLoader(dracoLoader);
  tileGltfLoader.setKTX2Loader(ktx2Loader);
  layer.tribowlDracoLoader = dracoLoader;
  layer.tribowlKtx2Loader = ktx2Loader;

  const tilesRootUrl = tribowlTilesetUrl.replace(/\/628\/tileset\.json.*$/, "/");
  const allTileRequests = [
    // Use one complete REPLACE level only. Mixing these `u-*` nodes with their
    // `m-*` descendants causes z-fighting, while the finest descendants expose
    // open survey seams at the landmark shell.
    ...["u-00001.glb", "u-00002.glb", "u-00003.glb", "u-00006.glb"].map((assetName) => ({
      patchId: 628,
      assetName,
      underlay: false,
    })),
    // The adjacent southern patch completes the approach and reflecting pool.
    ...["u-00001.glb", "u-00002.glb", "u-00003.glb", "u-00004.glb"].map((assetName) => ({
      patchId: 630,
      assetName,
      underlay: false,
    })),
  ].map(({ patchId, assetName, underlay }) => ({
    patchId,
    assetName,
    underlay,
    url: `${tilesRootUrl}${patchId}/${assetName}?cesiumContainer=`,
  }));
  const tileRequests = allTileRequests;
  layer.map.getContainer().dataset.tribowlTileMode = "628+630-medium";
  layer.map.getContainer().dataset.tribowlLodBranch = "continuous-replace-parents";
  const maxAnisotropy = Math.min(8, layer.renderer.capabilities.getMaxAnisotropy());

  const loadTile = ({ url, patchId, underlay }, attempt = 0) => new Promise((resolve) => {
    tileGltfLoader.load(
      url,
      (gltf) => {
        gltf.scene.traverse((object) => {
          if (!object.isMesh) return;
          object.castShadow = false;
          object.receiveShadow = false;
          const materials = Array.isArray(object.material) ? object.material : [object.material];
          materials.forEach((material) => {
            if (!material) return;
            material.userData.incheonGoSourceMaterial ||= {
              opacity: material.opacity,
              transparent: material.transparent,
              depthWrite: material.depthWrite,
            };
            // Keep the source GLB's original color, opacity and face settings.
            // Only the outer ground crop is applied in the shader above.
            material.transparent = material.userData.incheonGoSourceMaterial.transparent;
            material.depthWrite = true;
            if (material.map) material.map.anisotropy = maxAnisotropy;
            maskTribowlPhotorealMaterial(material, patchId, underlay);
            material.needsUpdate = true;
            layer.tribowlTileMaterials.add(material);
          });
        });
        const tileRoot = new THREE.Group();
        tileRoot.name = `Tri-Bowl survey REPLACE leaf ${patchId}`;
        // The official leaves are already georeferenced in ECEF. Artificial
        // height offsets create open seams between tiles 628 and 630, so every
        // leaf remains at its surveyed position.
        tileRoot.position.y = 0;
        tileRoot.add(gltf.scene);
        layer.tribowlPhotorealGroup.add(tileRoot);
        layer.tribowlTilesLoadedModels += 1;
        layer.map.getContainer().dataset.tribowlTilesModels =
          `${layer.tribowlTilesLoadedModels}/${tileRequests.length}`;
        tribowlMarkerElement?.setAttribute(
          "data-model-status",
          `인천 iMap 드론 실사 3D 로딩 ${layer.tribowlTilesLoadedModels}/${tileRequests.length}`
        );
        layer.map.triggerRepaint();
        resolve(true);
      },
      undefined,
      (error) => {
        if (attempt < 2) {
          window.setTimeout(() => {
            loadTile({ url, patchId, underlay }, attempt + 1).then(resolve);
          }, 850 * (attempt + 1));
          return;
        }
        console.warn("트라이볼 iMap 실사 GLB를 불러오지 못했습니다.", url, error);
        resolve(false);
      }
    );
  });

  let nextTile = 0;
  const worker = async () => {
    while (nextTile < tileRequests.length) {
      const request = tileRequests[nextTile];
      nextTile += 1;
      await loadTile(request);
    }
  };
  Promise.all(Array.from({ length: 4 }, worker)).then(() => {
    layer.map.getContainer().dataset.tribowlMeshMask = "continuous-parents-no-child-overlap";
    layer.map.getContainer().dataset.tribowlGroundOffset = String(surveyGroundOffset);
    delete layer.map.getContainer().dataset.tribowlGroundTriangles;
    const readyThreshold = tileRequests.length;
    if (layer.tribowlTilesLoadedModels >= readyThreshold) {
      layer.tribowlPhotorealReady = true;
      layer.tribowlPhotorealGroup.visible = tribowlRestored;
      tribowlMarkerElement?.classList.add("model-ready");
      tribowlMarkerElement?.setAttribute(
        "data-model-status",
        "인천 iMap 드론 실사 3D 로드 완료"
      );
    } else {
      tribowlMarkerElement?.classList.add("model-error");
      tribowlMarkerElement?.setAttribute(
        "data-model-status",
        "실사 3D 연결 실패 · 정밀 대체 모델 표시"
      );
    }
    layer.map.triggerRepaint();
  });
}

const landmarkLayer = {
  id: "g-tower-source-landmark",
  type: "custom",
  renderingMode: "3d",
  onAdd(layerMap, gl) {
    this.camera = new THREE.Camera();
    this.scene = new THREE.Scene();
    this.map = layerMap;
    this.gtowerReady = false;
    this.tribowlSourceReady = false;
    this.gtowerRevealStartedAt = null;
    this.tribowlRevealStartedAt = null;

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

    this.tribowlModel = createTribowlModel(this.renderer);
    this.tribowlModel.visible = tribowlRestored;
    this.scene.add(this.tribowlModel);
    if (tribowlPhotorealEnabled) {
      setupTribowlPhotorealTiles(this);
    } else {
      this.map.getContainer().dataset.tribowlTilesState = "disabled-broken-source";
    }
    tribowlMarkerElement?.setAttribute(
      "data-model-status",
      tribowlPhotorealEnabled
        ? "인천 iMap 드론 실사 3D 연결 대기"
        : "트라이볼 정밀 대체 모델 표시"
    );

    const loader = new GLTFLoader();
    loader.load(
      tribowlModelUrl,
      (gltf) => {
        this.tribowlSourceModel = prepareTribowlSource(gltf, this.renderer);
        this.tribowlSourceModel.visible = tribowlRestored && !tribowlPhotorealEnabled;
        this.scene.add(this.tribowlSourceModel);
        this.tribowlSourceReady = true;
        this.map.getContainer().dataset.tribowlSourceState = "tripo-pbr-ready";
        tribowlMarkerElement?.classList.add("model-ready");
        tribowlMarkerElement?.setAttribute(
          "data-model-status",
          "Rodin PBR GLB 로드 완료"
        );
        layerMap.triggerRepaint();
      },
      undefined,
      (error) => {
        console.error("트라이볼 Rodin GLB를 불러오지 못했습니다.", error);
        this.map.getContainer().dataset.tribowlSourceState = "tripo-pbr-error";
        tribowlMarkerElement?.classList.add("model-error");
        tribowlMarkerElement?.setAttribute(
          "data-model-status",
          "Rodin GLB 로드 실패 · 로컬 대체 모델 표시"
        );
      }
    );
    loader.load(
      modelUrl,
      (gltf) => {
        this.model = prepareGTower(gltf, this.renderer);
        this.model.visible = gtowerRestored;
        this.scene.add(this.model);
        this.gtowerReady = true;
        gtowerMarkerElement?.classList.add("model-ready");
        gtowerMarkerElement?.setAttribute("data-model-status", "원본 모델 로드 완료");
        layerMap.triggerRepaint();
      },
      undefined,
      (error) => {
        console.error("G타워 원본 모델을 불러오지 못했습니다.", error);
        gtowerMarkerElement?.classList.add("model-error");
        gtowerMarkerElement?.setAttribute("data-model-status", "모델 로드 실패");
      }
    );
  },
  render(gl, args) {
    const hasVisibleLandmark = (this.gtowerReady && gtowerRestored) || tribowlRestored;
    if (!hasVisibleLandmark) return;
    const matrixArray = args.defaultProjectionData?.mainMatrix || args.projectionMatrix;
    if (!matrixArray) return;

    const rotationX = new THREE.Matrix4().makeRotationAxis(
      new THREE.Vector3(1, 0, 0),
      modelTransform.rotateX
    );
    const rotationY = new THREE.Matrix4().makeRotationAxis(
      new THREE.Vector3(0, 1, 0),
      modelTransform.rotateY
    );
    const rotationZ = new THREE.Matrix4().makeRotationAxis(
      new THREE.Vector3(0, 0, 1),
      modelTransform.rotateZ
    );
    const mapMatrix = new THREE.Matrix4().fromArray(matrixArray);
    const localMatrix = new THREE.Matrix4()
      .makeTranslation(
        modelTransform.translateX,
        modelTransform.translateY,
        modelTransform.translateZ
      )
      .scale(
        new THREE.Vector3(
          modelTransform.scale,
          -modelTransform.scale,
          modelTransform.scale
        )
      )
      .multiply(rotationX)
      .multiply(rotationY)
      .multiply(rotationZ);

    this.camera.projectionMatrix.copy(mapMatrix).multiply(localMatrix);
    let revealExposure = 1.25;
    if (this.gtowerReady && this.gtowerRevealStartedAt !== null) {
      const elapsed = performance.now() - this.gtowerRevealStartedAt;
      const progress = Math.min(1, elapsed / 2200);
      const eased = 1 - Math.pow(1 - progress, 3);
      this.model.position.y = this.model.userData.groundY - (1 - eased) * 10;
      revealExposure = Math.min(revealExposure, 0.45 + eased * 0.8);
      if (progress < 1) this.map.triggerRepaint();
      else this.gtowerRevealStartedAt = null;
    } else if (this.gtowerReady) {
      this.model.position.y = this.model.userData.groundY;
    }

    const usePhotorealTribowl = tribowlRestored && this.tribowlPhotorealReady;
    const useTribowlSource =
      tribowlRestored && this.tribowlSourceReady && !usePhotorealTribowl;
    setTribowlHybridVisibility(
      this.tribowlModel,
      tribowlRestored,
      usePhotorealTribowl ? "photoreal" : useTribowlSource ? "source" : "fallback"
    );
    if (this.tribowlSourceModel) this.tribowlSourceModel.visible = useTribowlSource;
    let tribowlRevealAmount = 1;
    if (this.tribowlRevealStartedAt !== null) {
      const elapsed = performance.now() - this.tribowlRevealStartedAt;
      const progress = Math.min(1, elapsed / 2450);
      const eased = 1 - Math.pow(1 - progress, 3);
      tribowlRevealAmount = eased;
      if (useTribowlSource) {
        this.tribowlSourceModel.position.y =
          this.tribowlSourceModel.userData.groundY - (1 - eased) * 7;
      } else if (!usePhotorealTribowl) {
        this.tribowlModel.position.y = this.tribowlModel.userData.groundY - (1 - eased) * 7;
        this.tribowlModel.children
          .filter((child) => child.userData.restorePart)
          .forEach((bowl, index) => {
            const partProgress = Math.max(0.08, Math.min(1, progress * 1.32 - index * 0.13));
            const partEased = 1 - Math.pow(1 - partProgress, 3);
            bowl.scale.y = partEased;
          });
      }
      revealExposure = Math.min(revealExposure, 0.52 + eased * 0.73);
      if (progress < 1) this.map.triggerRepaint();
      else this.tribowlRevealStartedAt = null;
    } else {
      if (this.tribowlSourceModel) {
        this.tribowlSourceModel.position.y = this.tribowlSourceModel.userData.groundY;
      }
      this.tribowlModel.position.y = this.tribowlModel.userData.groundY;
      this.tribowlModel.children
        .filter((child) => child.userData.restorePart)
        .forEach((bowl) => { bowl.scale.y = 1; });
    }
    this.renderer.toneMappingExposure = revealExposure;
    this.renderer.resetState();
    // Replace any remaining map depth at the landmark footprint.
    this.renderer.clearDepth();
    this.renderer.render(this.scene, this.camera);

    const photorealGroup = this.tribowlPhotorealGroup;
    if (!tribowlRestored || !photorealGroup) {
      if (photorealGroup) photorealGroup.visible = false;
      return;
    }

    photorealGroup.visible = this.tribowlPhotorealReady;
    if (!this.tribowlPhotorealReady || !this.tribowlTilesLocalTransform) {
      this.map.triggerRepaint();
      return;
    }

    // The official GLBs already contain absolute ECEF translations; the
    // group's ENU matrix above makes them a normal local Three.js model here.
    const tilesMapMatrix = new THREE.Matrix4()
      .fromArray(matrixArray)
      .multiply(this.tribowlTilesLocalTransform);
    this.tribowlTilesRenderCamera.projectionMatrix.copy(tilesMapMatrix);
    this.tribowlTilesRenderCamera.projectionMatrixInverse.copy(tilesMapMatrix).invert();

    setTileMaterialReveal(this.tribowlTileMaterials, tribowlRevealAmount);
    // Render the continuous photographed architecture, reflecting pool and
    // entry bridge. Only the survey patch's outer edge is softly feathered.
    this.renderer.resetState();
    this.renderer.clearDepth();
    this.renderer.render(this.tribowlTilesScene, this.tribowlTilesRenderCamera);
  },
  onRemove() {
    if (this.model) disposeObject(this.model);
    if (this.tribowlSourceModel) disposeObject(this.tribowlSourceModel);
    if (this.tribowlModel) disposeObject(this.tribowlModel);
    if (this.tribowlPhotorealGroup) disposeObject(this.tribowlPhotorealGroup);
    this.tribowlDracoLoader?.dispose();
    this.tribowlKtx2Loader?.dispose();
    this.renderer?.dispose();
  },
};

function addLandmarkMarkers() {
  gtowerMarkerElement = document.createElement("div");
  gtowerMarkerElement.className = "g-tower-marker source-model";
  gtowerMarkerElement.setAttribute("data-model-status", "원본 모델 로드 중");
  gtowerMarkerElement.hidden = !gtowerRestored;
  gtowerMarkerElement.innerHTML =
    "<span>RESTORED LANDMARK 01 · SOURCE MODEL</span><b>G-TOWER</b><i>145.8 m · 33F</i>";
  new maplibregl.Marker({ element: gtowerMarkerElement, anchor: "bottom", offset: [-76, -6] })
    .setLngLat(originLngLat)
    .addTo(map);

  tribowlMarkerElement = document.createElement("div");
  tribowlMarkerElement.className = tribowlPhotorealEnabled
    ? "g-tower-marker tribowl-marker source-model photoreal-stream"
    : "g-tower-marker tribowl-marker source-model stable-reconstruction";
  tribowlMarkerElement.setAttribute(
    "data-model-status",
    tribowlPhotorealEnabled
      ? "인천 iMap 드론 실사 3D 연결 대기"
      : "트라이볼 정밀 대체 모델 표시"
  );
  tribowlMarkerElement.hidden = !tribowlRestored;
  tribowlMarkerElement.innerHTML = tribowlPhotorealEnabled
    ? "<span>RESTORED LANDMARK 02 · PHOTOREAL MESH</span><b>TRI-BOWL</b><i>INCHEON iMAP · 2025 DRONE</i>"
    : "<span>RESTORED LANDMARK 02 · SOURCE GLB</span><b>TRI-BOWL</b><i>RODIN · PBR MODEL</i>";
  new maplibregl.Marker({ element: tribowlMarkerElement, anchor: "bottom", offset: [-72, -7] })
    .setLngLat(tribowlLngLat)
    .addTo(map);
  const credit = document.getElementById("tribowl-mesh-credit");
  if (credit) credit.hidden = !tribowlRestored || !tribowlPhotorealEnabled;
}

function setGTowerRestorationState(restored, reveal = false) {
  gtowerRestored = Boolean(restored);
  if (gtowerMarkerElement) gtowerMarkerElement.hidden = !gtowerRestored;
  if (landmarkLayer.model) {
    landmarkLayer.model.visible = gtowerRestored;
    landmarkLayer.model.position.y = landmarkLayer.model.userData.groundY;
  }
  landmarkLayer.gtowerRevealStartedAt = gtowerRestored && reveal ? performance.now() : null;
  map.triggerRepaint();
}

function setTribowlRestorationState(restored, reveal = false) {
  tribowlRestored = Boolean(restored);
  if (tribowlMarkerElement) tribowlMarkerElement.hidden = !tribowlRestored;
  const credit = document.getElementById("tribowl-mesh-credit");
  if (credit) credit.hidden = !tribowlRestored || !tribowlPhotorealEnabled;
  if (landmarkLayer.tribowlModel) {
    const useSource =
      tribowlRestored &&
      landmarkLayer.tribowlSourceReady &&
      !landmarkLayer.tribowlPhotorealReady;
    setTribowlHybridVisibility(
      landmarkLayer.tribowlModel,
      tribowlRestored,
      landmarkLayer.tribowlPhotorealReady
        ? "photoreal"
        : useSource
          ? "source"
          : "fallback"
    );
    landmarkLayer.tribowlModel.position.y = landmarkLayer.tribowlModel.userData.groundY;
  }
  if (landmarkLayer.tribowlSourceModel) {
    landmarkLayer.tribowlSourceModel.visible =
      tribowlRestored &&
      landmarkLayer.tribowlSourceReady &&
      !landmarkLayer.tribowlPhotorealReady;
    landmarkLayer.tribowlSourceModel.position.y =
      landmarkLayer.tribowlSourceModel.userData.groundY;
  }
  if (landmarkLayer.tribowlPhotorealGroup) {
    landmarkLayer.tribowlPhotorealGroup.visible =
      tribowlRestored && landmarkLayer.tribowlPhotorealReady;
  }
  landmarkLayer.tribowlRevealStartedAt = tribowlRestored && reveal ? performance.now() : null;
  map.triggerRepaint();
}

function installGTower() {
  if (map.getLayer(landmarkLayer.id)) return;
  // Keep the landmark above road shields, bus stops and POI labels so map
  // annotations cannot be painted across the building facade.
  map.addLayer(landmarkLayer);
  addLandmarkMarkers();
}

window.incheonGoGTower = {
  layerId: landmarkLayer.id,
  sourceUrl: "https://3dwarehouse.sketchup.com/model/f92d9875-e29a-4db6-bf81-ea4a825dc99a/g%ED%83%80%EC%9B%8C",
  modelUrl,
  getModel: () => landmarkLayer.model,
  isRestored: () => gtowerRestored,
};

window.incheonGoTribowl = {
  layerId: landmarkLayer.id,
  sourceUrl: "https://imap.incheon.go.kr/sgp/idt/main.do",
  tilesetUrl: tribowlTilesetUrl,
  getModel: () => landmarkLayer.tribowlModel,
  sourceModelUrl: tribowlModelUrl,
  getSourceModel: () => landmarkLayer.tribowlSourceModel,
  getPhotorealGroup: () => landmarkLayer.tribowlPhotorealGroup,
  isRestored: () => tribowlRestored,
};

window.addEventListener("incheon-go:gtower-restoration", (event) => {
  setGTowerRestorationState(event.detail?.restored, event.detail?.reveal);
});

window.addEventListener("incheon-go:tribowl-restoration", (event) => {
  setTribowlRestorationState(event.detail?.restored, event.detail?.reveal);
});

if (map.loaded()) installGTower();
else map.once("load", installGTower);
