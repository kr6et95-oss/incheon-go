// INCHEON GO! — 지도 위를 떠도는 '망각의 안개' (three.js)
// 무채색 지도(map) 위에 천천히 흐르는 안개 두 겹을 깝니다.
// 색 지도(color-map)가 되찾은 지역을 덮으므로, 안개는 아직 회색인 곳에서만 보여요.
// 기억을 되찾을수록 안개가 걷히는 모습이 저절로 만들어집니다.
// 움직임 줄이기 설정이면 멈춘 안개로, WebGL 이 약하면 그리지 않아요.
import * as THREE from "three";
// 지도가 화면 가득 다른 것에 가려져 있으면(걷기·아트홀·연출·카드 3D·도감) 지도를 일부러 다시 그리지 않아요 — 폰 배터리·발열
const mapCovered = () => {
  const b = document.body.classList;
  if (b.contains("walk-open") || b.contains("hall-open") || b.contains("transit-live") || b.contains("transit-riding")) return true;
  if (document.querySelector(".restore-cine, .card3d-overlay.show")) return true;
  const album = document.getElementById("album-modal");
  return Boolean(album && !album.hidden);
};


const api = window.incheonGo;
const map = api?.map;
const LAYER_ID = "incheon-go-fog-3d";
// 인천 앞바다와 서해5도까지 덮는 넓은 판 (경위도)
const FIELD = { west: 124.45, east: 126.95, south: 37.25, north: 38.05 };
const CENTER = [(FIELD.west + FIELD.east) / 2, (FIELD.south + FIELD.north) / 2];
// 안개는 흐릿해서 한 번에 두 화소쯤 옮겨도 티가 나지 않아요: 확대한 만큼만 자주(1초에 2~8번) 다시 그려요. 지도를 움직이는 동안은 어차피 매 화면 그려져요
const fps = (zoom) => Math.max(2, Math.min(8, 47 / (78271 * Math.cos(.654) / 2 ** zoom) / 2.2));

const reducedMotion = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

function localToMercator([lng, lat]) {
  const m = maplibregl.MercatorCoordinate.fromLngLat([lng, lat], 0);
  const s = m.meterInMercatorCoordinateUnits();
  return new THREE.Matrix4().makeTranslation(m.x, m.y, m.z)
    .scale(new THREE.Vector3(s, -s, s))
    .multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
}

function fieldSizeMeters() {
  const r = Math.PI / 180, R = 6371000;
  const w = (FIELD.east - FIELD.west) * r * R * Math.cos(CENTER[1] * r);
  const h = (FIELD.north - FIELD.south) * r * R;
  return [w, h];
}

const vertexShader = /* glsl */ `
  varying vec2 vWorld;
  varying vec2 vUv;
  void main() {
    vUv = uv;
    vWorld = position.xy;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;
// 값 노이즈를 여러 겹 쌓아(fbm) 뭉게뭉게한 안개 무늬를 만들고, 시간에 따라 흘려 보냅니다.
const fragmentShader = /* glsl */ `
  uniform float uTime;
  uniform float uOpacity;
  uniform float uScale;
  uniform vec2 uWind;
  uniform vec3 uColor;
  varying vec2 vWorld;
  varying vec2 vUv;
  // 무늬의 씨앗은 256×256 그림에 미리 뿌려 두고 그래픽카드가 사이를 이어요(화소마다 서른 번씩 하던 셈이 그림 한 번 읽기로 줄어요. 모양은 같아요)
  uniform sampler2D uSeed;
  float noise(vec2 p) { vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f); return texture2D(uSeed, (i + u + 0.5) / 256.0).r; }
  float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 5; i++) { v += a * noise(p); p = p * 2.03 + vec2(17.3, 9.1); a *= 0.5; }
    return v;
  }
  void main() {
    vec2 p = vWorld / uScale + uWind * uTime;
    // 안쪽 무늬를 한 번 더 비틀어(도메인 왜곡) 연기처럼 감기게 합니다.
    vec2 q = vec2(fbm(p + vec2(0.0, uTime * 0.02)), fbm(p + vec2(5.2, 1.3) - uTime * 0.015));
    float n = fbm(p + 1.6 * q);
    float fog = smoothstep(0.42, 0.78, n);
    // 판 가장자리는 부드럽게 사라지게
    vec2 e = smoothstep(vec2(0.0), vec2(0.06), vUv) * smoothstep(vec2(0.0), vec2(0.06), 1.0 - vUv);
    float a = fog * uOpacity * e.x * e.y;
    if (a < 0.004) discard;
    // 뭉친 곳은 밝게, 가장자리는 어둑하게 칠해 덩어리진 입체감을 줍니다(회색 지도 위에서도 보이도록).
    vec3 col = mix(uColor * 0.62, uColor, smoothstep(0.5, 0.86, n));
    gl_FragColor = vec4(col, a);
  }
`;

const seed = (() => { const d = new Uint8Array(256 * 256); let s = 20261228; for (let i = 0; i < d.length; i++) { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; d[i] = s >>> 24; } const t = new THREE.DataTexture(d, 256, 256, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t; })();
function makeSheet(width, height, altitude, { scale, wind, opacity, color }) {
  const material = new THREE.ShaderMaterial({
    vertexShader, fragmentShader,
    uniforms: {
      uSeed: { value: seed }, uTime: { value: 0 }, uOpacity: { value: opacity }, uScale: { value: scale },
      uWind: { value: new THREE.Vector2(...wind) }, uColor: { value: new THREE.Color(color) },
    },
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
  // 판은 xz 평면(땅과 나란히). 셰이더는 position.xy 를 쓰므로 xy 평면으로 만든 뒤 눕힙니다.
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width, height, 1, 1), material);
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = altitude;
  mesh.userData.baseOpacity = opacity;
  return mesh;
}

if (map && window.maplibregl) {
  const matrix = localToMercator(CENTER);
  const [w, h] = fieldSizeMeters();
  let sheets = [];
  let lastFrame = 0;
  const colorMapEl = document.getElementById("color-map");

  const layer = {
    id: LAYER_ID, type: "custom", renderingMode: "3d",
    onAdd(m, gl) {
      this.map = m;
      this.camera = new THREE.Camera();
      this.scene = new THREE.Scene();
      sheets = [
        makeSheet(w, h, 35, { scale: 2600, wind: [0.018, 0.006], opacity: 0.62, color: 0xe7ebea }),
        makeSheet(w, h, 160, { scale: 5200, wind: [0.011, -0.004], opacity: 0.42, color: 0xf4f6f5 }),
      ];
      sheets.forEach((s) => this.scene.add(s));
      this.renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: false });
      this.renderer.autoClear = false;
    },
    render(gl, args) {
      const matrixArray = args.defaultProjectionData?.mainMatrix || args.projectionMatrix;
      if (!matrixArray || !sheets.length) return;
      // 색 지도가 화면을 다 덮었으면(지역 전체 복원) 안개를 그릴 필요가 없어요.
      if (colorMapEl?.dataset.cover === "full") return;
      const zoom = this.map.getZoom();
      // 멀리서 볼 때는 짙게, 골목까지 내려오면 길이 보이도록 옅게
      const zoomFade = THREE.MathUtils.clamp(1.15 - (zoom - 11) * 0.14, 0.28, 1);
      const t = reducedMotion() ? 0 : performance.now() / 1000;
      sheets.forEach((s) => {
        s.material.uniforms.uTime.value = t;
        s.material.uniforms.uOpacity.value = s.userData.baseOpacity * zoomFade;
      });
      this.camera.projectionMatrix = new THREE.Matrix4().fromArray(matrixArray).multiply(matrix);
      this.renderer.resetState();
      this.renderer.render(this.scene, this.camera);
    },
    onRemove() {
      sheets.forEach((s) => { s.geometry.dispose(); s.material.dispose(); });
      this.renderer?.dispose();
    },
  };

  // 안개가 흐르도록 가끔 다시 그립니다. 탭이 가려졌거나 움직임 줄이기면 멈춰요.
  const tick = (now) => {
    requestAnimationFrame(tick);
    if (now - lastFrame < 1000 / fps(map.getZoom()) || document.hidden || reducedMotion() || map.isMoving()) return;
    if (colorMapEl?.dataset.cover === "full" || mapCovered() || document.querySelector(".quiz-modal:not([hidden]), #story-box:not([hidden])")) return; // 문제·이야기 창 뒤는 흐리게 비쳐서 안개가 멈춰도 티가 나지 않아요 · // 색 지도가 다 덮었거나 걷기·아트홀·연출·도감이 지도를 덮고 있으면 다시 그리지 않아요
    lastFrame = now;
    map.triggerRepaint();
  };
  // 라벨보다 아래(건물·땅 위)에 깔리도록 첫 글자 레이어 앞에 넣습니다.
  const install = () => {
    if (map.getLayer(LAYER_ID)) return;
    const firstSymbol = map.getStyle()?.layers?.find((l) => l.type === "symbol")?.id;
    map.addLayer(layer, firstSymbol);
    requestAnimationFrame(tick);
  };
  if (map.loaded()) install(); else map.once("load", install);
}
