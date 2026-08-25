const INCHEON = [126.7052, 37.4563];
// The Warehouse origin is about 5.35 m west and 6.45 m north of the current
// OpenStreetMap footprint. Use the surveyed OSM alignment so the tower core,
// connector and both wings sit on their real map footprints.
const GTOWER = {
  center: [126.63426666985607, 37.396030353726694],
  height: 145.8,
};
const TRIBOWL = {
  // OpenStreetMap way 313555557 / official address: 인천타워대로 250.
  center: [126.6348253, 37.3942544],
  height: 18.5,
};
// The source model spans roughly 141 x 164 m around that anchor. Generic OSM
// extrusions fully inside this buffered site are suppressed so the reference
// model is not rendered on top of a second, simplified G-Tower complex.
const GTOWER_CLEARING = {
  type: "Polygon",
  coordinates: [[
    [126.633126, 37.395470],
    [126.634806, 37.395470],
    [126.634806, 37.397015],
    [126.633126, 37.397015],
    [126.633126, 37.395470],
  ]],
};
const TRIBOWL_CLEARING = {
  type: "Polygon",
  coordinates: [[
    [126.634400, 37.393790],
    [126.635330, 37.393790],
    [126.635330, 37.394720],
    [126.634400, 37.394720],
    [126.634400, 37.393790],
  ]],
};
const STANDARD_BUILDING_FILTER = ["!=", ["get", "hide_3d"], true];
// OpenFreeMap groups equal-height buildings into MultiPolygon features. The
// two feature IDs below contain G-Tower's low wings together with unrelated
// buildings elsewhere in the tile, so a geographic `within` filter alone
// cannot remove just the landmark geometry.
const GTOWER_GROUPED_BUILDING_IDS = [54888400, 2287818450];
const GTOWER_GROUPED_BUILDING_FILTER = [
  "!",
  ["match", ["id"], GTOWER_GROUPED_BUILDING_IDS, true, false],
];
// OpenFreeMap's vector-tile id for OSM way 313555557 (the simplified
// Tri-Bowl extrusion). It has to be removed explicitly because its footprint
// touches the clearing boundary and can survive a `within` filter.
const TRIBOWL_BUILDING_IDS = [3135555572];
const TRIBOWL_BUILDING_FILTER = [
  "!",
  ["match", ["id"], TRIBOWL_BUILDING_IDS, true, false],
];
const GTOWER_BUILDING_FILTER = [
  "all",
  STANDARD_BUILDING_FILTER,
  ["!", ["within", GTOWER_CLEARING]],
  GTOWER_GROUPED_BUILDING_FILTER,
];
const MISSION_PROGRESS_STORAGE_KEY = "incheon-go-songdo-progress";
const MISSION_PROGRESS_VERSION = 2;
const LANDMARK_REQUIRED_MISSIONS = {
  gtower: ["gtower-ifez", "gtower-floors"],
  tribowl: ["tribowl-symbols", "tribowl-structure"],
};
// Exact OpenFreeMap building polygons that make up the simplified G-Tower
// complex (tower, connector and two wings). They are masked only after the
// source model is unlocked, avoiding the large artificial white site patch.
const GTOWER_OSM_FOOTPRINTS = {
  type: "Feature",
  properties: {},
  geometry: {
    type: "MultiPolygon",
    coordinates: [
      [[
        [126.63372337818146, 37.396482510021585],
        [126.63413107395172, 37.396866068532134],
        [126.63442611694336, 37.39666576599927],
        [126.63401305675507, 37.39628220646367],
        [126.63372337818146, 37.396482510021585],
      ]],
      [[
        [126.63379848003387, 37.39613730568381],
        [126.6338574886322, 37.396388750976016],
        [126.63401305675507, 37.39628220646367],
        [126.63399159908295, 37.396184185378544],
        [126.63379848003387, 37.39613730568381],
      ]],
      [[
        [126.63378775119781, 37.39538296474589],
        [126.633460521698, 37.396026499016074],
        [126.63379848003387, 37.39613730568381],
        [126.63413107395172, 37.395493772365015],
        [126.63378775119781, 37.39538296474589],
      ]],
      [[
        [126.63399159908295, 37.396184185378544],
        [126.63441002368927, 37.396316300724095],
        [126.63457095623016, 37.395992404623826],
        [126.63415253162384, 37.39586455051473],
        [126.63399159908295, 37.396184185378544],
      ]],
    ],
  },
};
const INCHEON_BOUNDARY_URL = "https://raw.githubusercontent.com/southkorea/southkorea-maps/master/kostat/2013/json/skorea_provinces_geo_simple.json";
const INCHEON_BOUNDS = [[124.45, 36.72], [127.18, 38.16]];

const places = [
  { id: "all", name: "인천 전체", center: [126.545, 37.505], zoom: 10.82, pitch: 50, bearing: -18 },
  { id: "songdo", name: "송도 센트럴파크", center: [126.6373, 37.3928], zoom: 16.35, pitch: 70, bearing: -28 },
  { id: "airport", name: "인천국제공항", center: [126.4505, 37.4602], zoom: 14.0, pitch: 61, bearing: 24 },
  { id: "port", name: "개항장 · 차이나타운", center: [126.6201, 37.4740], zoom: 16.5, pitch: 69, bearing: 32 },
  { id: "bupyeong", name: "부평", center: [126.7219, 37.5070], zoom: 15.25, pitch: 64, bearing: -18 },
  { id: "ganghwa", name: "강화도", center: [126.4878, 37.7467], zoom: 11.4, pitch: 56, bearing: -25 },
  { id: "westislands", name: "서해5도", center: [124.785, 37.88], zoom: 10.55, pitch: 48, bearing: -12 },
];

const missions = [
  {
    id: "songdo-bridge",
    chapter: "songdo",
    required: true,
    requires: [],
    title: "바다 위의 연결",
    subtitle: "인천대교의 두 끝을 찾아라",
    icon: "⌁",
    story: "도시를 잇던 거대한 다리의 기억이 흐려졌습니다. 인천대교가 연결하는 두 지역을 찾아 연결 신호를 복구하세요.",
    question: "인천대교가 직접 연결하는 두 지역은 어디일까요?",
    answers: ["송도국제도시와 영종국제도시", "강화도와 교동도", "부평과 서울 도심"],
    correct: 0,
    hint: "힌트: 인천공항으로 향하는 바다 위의 긴 다리예요.",
    source: "인천광역시 공식 자료: 인천대교 — 송도국제도시 ↔ 영종국제도시",
  },
  {
    id: "songdo-water",
    chapter: "songdo",
    required: true,
    requires: ["songdo-bridge"],
    title: "도시를 흐르는 바다",
    subtitle: "센트럴파크 수로의 비밀",
    icon: "≈",
    story: "센트럴파크의 물길에서 푸른 신호가 감지됩니다. 이 공원의 특별한 수로를 채우는 물이 무엇인지 밝혀주세요.",
    question: "송도 센트럴파크의 인공 수로에는 어떤 물을 이용할까요?",
    answers: ["산에서 내려오는 계곡물", "서해에서 끌어온 바닷물", "정수된 수돗물만 사용"],
    correct: 1,
    hint: "힌트: 센트럴파크는 우리나라 최초의 해수공원이에요.",
    source: "인천시설공단 공식 자료: 국내 최초로 바닷물을 이용한 해수공원",
  },
  {
    id: "songdo-land",
    chapter: "songdo",
    required: true,
    requires: ["songdo-water"],
    title: "갯벌 위의 미래도시",
    subtitle: "송도가 태어난 방법",
    icon: "◇",
    story: "마지막 컬러 코어는 송도의 탄생을 기억하고 있습니다. 바다와 갯벌 위에 도시가 만들어진 과정을 완성하세요.",
    question: "오늘날 송도국제도시의 넓은 땅은 주로 어떻게 만들어졌을까요?",
    answers: ["간척으로 바다와 갯벌을 메워 조성", "산을 깎아 평지로 조성", "자연적으로 생긴 섬을 그대로 확장"],
    correct: 0,
    hint: "힌트: 물을 막고 흙을 채워 새로운 땅을 만드는 방법이에요.",
    source: "인천광역시 공식 자료: 간척지였던 송도의 도시 개발 기록",
  },
  {
    id: "gtower-ifez",
    chapter: "gtower",
    required: true,
    requires: ["songdo-land"],
    title: "도시를 이끄는 곳",
    subtitle: "G타워 기억 조각 1/2",
    icon: "▥",
    landmark: "gtower",
    story: "송도의 색은 돌아왔지만 G타워의 기억 코어는 아직 잠겨 있습니다. 먼저 이 건물이 품고 있는 행정기관의 이름을 찾아 첫 번째 기억 조각을 복구하세요.",
    question: "송도 G타워에 자리한 행정기관은 어디일까요?",
    answers: ["인천경제자유구역청(IFEZ)", "인천국제공항공사", "국립해양박물관"],
    correct: 0,
    hint: "힌트: 송도·영종·청라 국제도시를 이끄는 경제자유구역의 행정기관이에요.",
    source: "인천경제자유구역청 공식 안내: G-Tower 청사 · IFEZ",
  },
  {
    id: "gtower-floors",
    chapter: "gtower",
    required: true,
    requires: ["gtower-ifez"],
    title: "33층의 신호",
    subtitle: "G타워 최종 해방 미션",
    icon: "▤",
    landmark: "gtower",
    story: "첫 번째 조각이 상층부로 향하는 길을 밝혔습니다. 전망대가 있는 꼭대기 층을 확인해 G타워의 마지막 봉인을 해제하세요.",
    question: "G타워는 지상 몇 층 규모로 지어졌을까요?",
    answers: ["23층", "33층", "68층"],
    correct: 1,
    hint: "힌트: 전망대와 홍보관도 가장 높은 이 층에 자리해요.",
    source: "인천경제자유구역청 공식 기록: G타워는 지하 2층·지상 33층 규모",
  },
  {
    id: "gtower-name",
    chapter: "gtower",
    required: false,
    requires: ["gtower-floors"],
    title: "G에 담긴 세 단어",
    subtitle: "보너스 · G타워 이름의 비밀",
    icon: "G",
    landmark: "gtower",
    story: "G타워는 이미 색을 되찾았습니다. 이제 이름 속 G가 품은 세 가지 가치를 찾아 랜드마크 배지를 완성해보세요.",
    question: "G타워의 ‘G’가 담고 있는 의미로 알맞은 것은 무엇일까요?",
    answers: ["Green·Global·Growth", "Gate·Ground·Galaxy", "Great·Gold·Garden"],
    correct: 0,
    hint: "힌트: 녹색 성장과 세계로 향하는 도시를 떠올려보세요.",
    source: "인천경제자유구역청 공식 안내: Green·Global·Growth",
  },
  {
    id: "tribowl-symbols",
    chapter: "tribowl",
    required: true,
    requires: ["gtower-floors"],
    title: "세 개의 그릇",
    subtitle: "트라이볼 기억 조각 1/2",
    icon: "◉",
    landmark: "tribowl",
    story: "G타워에서 되살아난 빛이 센트럴파크의 물 위로 번져갑니다. 세 개의 곡면이 상징하는 국제도시를 찾아 첫 번째 기억 조각을 깨우세요.",
    question: "트라이볼의 세 개의 그릇이 상징하는 인천경제자유구역은 어디일까요?",
    answers: ["송도·영종·청라", "강화·교동·백령", "부평·계양·남동"],
    correct: 0,
    hint: "힌트: 인천경제자유구역을 이루는 세 국제도시를 떠올려보세요.",
    source: "트라이보울 공식 BI 안내: 세 공간은 송도·청라·영종을 상징",
  },
  {
    id: "tribowl-structure",
    chapter: "tribowl",
    required: true,
    requires: ["tribowl-symbols"],
    title: "뒤집힌 곡면",
    subtitle: "트라이볼 최종 해방 미션",
    icon: "⌒",
    landmark: "tribowl",
    story: "세 그릇의 의미가 돌아오자 물 위의 곡면이 반응합니다. 일반 건축의 질서를 뒤집은 구조를 밝혀 트라이볼을 완전히 해방하세요.",
    question: "트라이볼에 세계 최초로 적용된 독특한 건축 구조는 무엇일까요?",
    answers: ["역쉘(易Shell) 구조", "한옥 맞배지붕 구조", "돔 트러스 구조"],
    correct: 0,
    hint: "힌트: 평평한 천장 아래에 자유로운 곡면의 바닥이 만들어지는 구조예요.",
    source: "인천문화재단 공식 시설 안내: 세계 최초의 역쉘 구조",
  },
  {
    id: "tribowl-arts",
    chapter: "tribowl",
    required: false,
    requires: ["tribowl-structure"],
    title: "물 위의 예술공간",
    subtitle: "보너스 · 트라이볼의 역할",
    icon: "✧",
    landmark: "tribowl",
    story: "트라이볼의 빛이 완전히 돌아왔습니다. 이 독특한 공간에서 시민들이 만나는 활동을 찾아 문화 탐험 배지를 완성해보세요.",
    question: "현재 트라이볼에서 주로 만날 수 있는 활동은 무엇일까요?",
    answers: ["공연·전시·축제", "항공기 정비", "선박 화물 하역"],
    correct: 0,
    hint: "힌트: 트라이볼은 누구에게나 열린 복합문화예술공간이에요.",
    source: "인천문화재단 공식 시설 안내: 공연·전시·축제 복합문화예술공간",
  },
];

const missionGroups = [
  { id: "songdo", label: "AREA PROLOGUE", name: "송도 컬러 코어" },
  { id: "gtower", label: "LANDMARK 01", name: "G타워" },
  { id: "tribowl", label: "LANDMARK 02", name: "트라이볼" },
];

const tourRoute = [
  places[0], places[2], places[3], places[1], places[4], places[5], places[0],
];

const placeNav = document.querySelector("#places");
const loading = document.querySelector("#loading");
const errorCard = document.querySelector("#error");
const statusText = document.querySelector("#status-text");
const coordinates = document.querySelector("#coordinates");
const zoomValue = document.querySelector("#zoom-value");
const bearingValue = document.querySelector("#bearing-value");
const walkHud = document.querySelector("#walk-hud");
const walkPlace = document.querySelector("#walk-place");
const tourButton = document.querySelector("#tour-button");
const colorMapElement = document.querySelector("#color-map");
const landmarkRevealFx = document.querySelector("#landmark-reveal-fx");
const landmarkSparkles = document.querySelector("#landmark-sparkles");
const gameIntro = document.querySelector("#game-intro");
const startGameButton = document.querySelector("#start-game");
const exploreOnlyButton = document.querySelector("#explore-only");
const missionList = document.querySelector("#mission-list");
const missionAction = document.querySelector("#mission-action");
const missionCount = document.querySelector("#mission-count");
const restoreMeterFill = document.querySelector("#restore-meter-fill");
const restorePercent = document.querySelector("#restore-percent");
const resetProgressButton = document.querySelector("#reset-progress");
const quizModal = document.querySelector("#quiz-modal");
const quizCard = document.querySelector(".quiz-card");
const closeQuizButton = document.querySelector("#close-quiz");
const quizStep = document.querySelector("#quiz-step");
const quizIcon = document.querySelector("#quiz-icon");
const quizTitle = document.querySelector("#quiz-title");
const quizStory = document.querySelector("#quiz-story");
const answerOptions = document.querySelector("#answer-options");
const quizFeedback = document.querySelector("#quiz-feedback");
const quizSource = document.querySelector("#quiz-source");
const restoreToast = document.querySelector("#restore-toast");
const restoreToastTitle = restoreToast.querySelector("b");
const restoreToastDetail = restoreToast.querySelector("small");

let currentMode = "overview";
let currentPlace = places[0];
let tourRunning = false;
let tourTimer = null;
let mapReady = false;
let colorMapReady = false;
let activeMissionIndex = 0;
const completedMissionIds = new Set(loadMissionProgress());
let pendingLandmarkCelebration = null;
let landmarkRevealActive = false;
let landmarkRevealTimer = null;
let landmarkRevealCenter = GTOWER.center;
let activeLandmarkId = "gtower";
const pressedKeys = new Set();

landmarkSparkles.innerHTML = Array.from({ length: 32 }, (_, index) => {
  const angle = ((index * 137.5) % 360) * Math.PI / 180;
  const distance = 92 + (index % 7) * 25;
  const tx = Math.cos(angle) * distance;
  const ty = Math.sin(angle) * distance - 28 - (index % 4) * 10;
  const delay = (index % 8) * .055;
  const size = 4 + (index % 4) * 2;
  return `<span style="--tx:${tx.toFixed(1)}px;--ty:${ty.toFixed(1)}px;--delay:${delay.toFixed(3)}s;--size:${size}px"></span>`;
}).join("");

placeNav.innerHTML = places.map((place, index) => `
  <button class="place-button ${index === 0 ? "active" : ""}" data-place="${place.id}" type="button">
    <span class="place-index">${String(index + 1).padStart(2, "0")}</span>
    <span class="place-name">${place.name}</span>
    <span class="place-arrow">›</span>
  </button>
`).join("");

if (!window.maplibregl) {
  loading.classList.add("hidden");
  errorCard.hidden = false;
  throw new Error("이 브라우저는 WebGL 지도를 지원하지 않습니다.");
}

const map = new maplibregl.Map({
  container: "map",
  style: "https://tiles.openfreemap.org/styles/bright",
  center: places[0].center,
  zoom: places[0].zoom,
  pitch: places[0].pitch,
  bearing: places[0].bearing,
  minZoom: 8.5,
  maxZoom: 20,
  maxPitch: 85,
  maxBounds: INCHEON_BOUNDS,
  antialias: true,
  canvasContextAttributes: { antialias: true },
  hash: false,
});

const colorMap = new maplibregl.Map({
  container: "color-map",
  style: "https://tiles.openfreemap.org/styles/bright",
  center: places[0].center,
  zoom: places[0].zoom,
  pitch: places[0].pitch,
  bearing: places[0].bearing,
  minZoom: 8.5,
  maxZoom: 20,
  maxPitch: 85,
  maxBounds: INCHEON_BOUNDS,
  interactive: false,
  attributionControl: false,
  antialias: true,
  canvasContextAttributes: { antialias: true },
});

window.incheonGoMaps = {
  map,
  colorMap,
  getProgress: () => getRequiredMissionProgress().complete,
  isGTowerRestored,
  isTribowlRestored,
  gtower: GTOWER,
  tribowl: TRIBOWL,
};

map.addControl(new maplibregl.NavigationControl({ visualizePitch: true, showCompass: true }), "top-right");
map.addControl(new maplibregl.ScaleControl({ unit: "metric", maxWidth: 110 }), "bottom-right");

map.on("load", async () => {
  addIncheonLayers();
  addGTowerGroupedBuildingReplacements(map, "openfreemap-3d", false);
  await addIncheonFocus();
  addLandmarks();
  addGTowerBuildingMask(map);
  mapReady = true;
  syncGTowerRestorationState();
  syncTribowlRestorationState();
  loading.classList.add("hidden");
  statusText.textContent = "COLOR SIGNAL · 0%";
  updateReadout();
  syncColorMap();
  updateRestorationMask();
});

colorMap.on("load", () => {
  addColorBuildingLayer();
  addGTowerGroupedBuildingReplacements(colorMap, "color-buildings-source", true);
  addGTowerBuildingMask(colorMap);
  colorMapReady = true;
  syncGTowerRestorationState();
  syncTribowlRestorationState();
  syncColorMap();
  updateRestorationMask();
});

map.on("error", (event) => {
  console.warn("Map warning:", event.error || event);
  if (!map.loaded() && !loading.classList.contains("hidden")) {
    setTimeout(() => {
      if (!map.loaded()) {
        loading.classList.add("hidden");
        errorCard.hidden = false;
      }
    }, 7000);
  }
});

function addIncheonLayers() {
  const firstLabel = map.getStyle().layers.find(
    (layer) => layer.type === "symbol" && layer.layout && layer.layout["text-field"]
  )?.id;

  if (!map.getSource("openfreemap-3d")) {
    map.addSource("openfreemap-3d", {
      type: "vector",
      url: "https://tiles.openfreemap.org/planet",
    });
  }

  map.addLayer({
    id: "incheon-buildings-3d",
    type: "fill-extrusion",
    source: "openfreemap-3d",
    "source-layer": "building",
    minzoom: 12.7,
    filter: getLandmarkBuildingFilter(),
    paint: {
      "fill-extrusion-color": [
        "interpolate", ["linear"], ["coalesce", ["get", "render_height"], 12],
        0, "#d9e0dc",
        25, "#c6d5ce",
        70, "#91b2a3",
        150, "#5e927c",
        320, "#c7ff58"
      ],
      "fill-extrusion-height": [
        "interpolate", ["linear"], ["zoom"],
        12.7, 0,
        13.65, ["coalesce", ["get", "render_height"], 10]
      ],
      "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
      "fill-extrusion-opacity": 0.96,
      "fill-extrusion-vertical-gradient": true,
    },
  }, firstLabel);
}

function addColorBuildingLayer() {
  const firstLabel = colorMap.getStyle().layers.find(
    (layer) => layer.type === "symbol" && layer.layout && layer.layout["text-field"]
  )?.id;

  colorMap.addSource("color-buildings-source", {
    type: "vector",
    url: "https://tiles.openfreemap.org/planet",
  });
  colorMap.addLayer({
    id: "restored-buildings-3d",
    type: "fill-extrusion",
    source: "color-buildings-source",
    "source-layer": "building",
    minzoom: 12.7,
    filter: getLandmarkBuildingFilter(),
    paint: {
      "fill-extrusion-color": [
        "interpolate", ["linear"], ["coalesce", ["get", "render_height"], 12],
        0, "#e8eee9",
        30, "#bdd7ca",
        80, "#7fb9a0",
        170, "#45a879",
        320, "#c7ff58"
      ],
      "fill-extrusion-height": [
        "interpolate", ["linear"], ["zoom"],
        12.7, 0,
        13.65, ["coalesce", ["get", "render_height"], 10]
      ],
      "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
      "fill-extrusion-opacity": 0.98,
      "fill-extrusion-vertical-gradient": true,
    },
  }, firstLabel);
}

function isInsideGTowerClearing(polygonCoordinates) {
  const ring = polygonCoordinates?.[0] || [];
  if (ring.length === 0) return false;
  // The south wing extends about 10 m beyond the buffered clearing, so an
  // every-vertex containment test mistakenly restored that original map
  // extrusion. Its centroid is still unambiguously inside the landmark site.
  const pointCount = ring.length > 1 ? ring.length - 1 : ring.length;
  const [lngTotal, latTotal] = ring.slice(0, pointCount).reduce(
    ([lngSum, latSum], [lng, lat]) => [lngSum + lng, latSum + lat],
    [0, 0]
  );
  const centerLng = lngTotal / pointCount;
  const centerLat = latTotal / pointCount;
  return centerLng >= 126.633126 && centerLng <= 126.634806 &&
    centerLat >= 37.395470 && centerLat <= 37.397015;
}

function addGTowerGroupedBuildingReplacements(targetMap, vectorSourceId, useRestoredPalette) {
  const sourceId = "g-tower-grouped-building-replacements";
  const fillLayerId = "g-tower-grouped-building-replacements-fill";
  const layerId = "g-tower-grouped-building-replacements-3d";
  const firstLabel = targetMap.getStyle().layers.find(
    (layer) => layer.type === "symbol" && layer.layout && layer.layout["text-field"]
  )?.id;

  targetMap.addSource(sourceId, {
    type: "geojson",
    data: { type: "FeatureCollection", features: [] },
  });
  targetMap.addLayer({
    id: fillLayerId,
    type: "fill",
    source: sourceId,
    maxzoom: 13.65,
    layout: { visibility: isGTowerRestored() ? "visible" : "none" },
    paint: {
      "fill-color": useRestoredPalette ? "#d3e6dc" : "#d9e0dc",
      "fill-opacity": 1,
      "fill-antialias": false,
    },
  }, firstLabel);
  targetMap.addLayer({
    id: layerId,
    type: "fill-extrusion",
    source: sourceId,
    minzoom: 12.7,
    layout: { visibility: isGTowerRestored() ? "visible" : "none" },
    paint: {
      "fill-extrusion-color": useRestoredPalette
        ? [
            "interpolate", ["linear"], ["coalesce", ["get", "render_height"], 12],
            0, "#e8eee9", 30, "#bdd7ca", 80, "#7fb9a0", 170, "#45a879", 320, "#c7ff58",
          ]
        : [
            "interpolate", ["linear"], ["coalesce", ["get", "render_height"], 12],
            0, "#d9e0dc", 25, "#c6d5ce", 70, "#91b2a3", 150, "#5e927c", 320, "#c7ff58",
          ],
      "fill-extrusion-height": [
        "interpolate", ["linear"], ["zoom"],
        12.7, 0,
        13.65, ["coalesce", ["get", "render_height"], 10],
      ],
      "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
      "fill-extrusion-opacity": useRestoredPalette ? 0.98 : 0.96,
      "fill-extrusion-vertical-gradient": true,
    },
  }, firstLabel);

  let lastSignature = null;
  const rebuildReplacements = () => {
    let sourceFeatures;
    try {
      sourceFeatures = targetMap.querySourceFeatures(vectorSourceId, { sourceLayer: "building" });
    } catch {
      return;
    }

    const replacements = [];
    const seen = new Set();
    sourceFeatures.forEach((feature) => {
      if (!GTOWER_GROUPED_BUILDING_IDS.includes(Number(feature.id))) return;
      const polygons = feature.geometry.type === "MultiPolygon"
        ? feature.geometry.coordinates
        : [feature.geometry.coordinates];
      polygons.forEach((coordinates) => {
        // These are the G-Tower wing/connector polygons. Their original
        // extrusion is omitted; every unrelated polygon in the grouped tile
        // feature is restored below as an independent GeoJSON building.
        if (isInsideGTowerClearing(coordinates)) return;
        const key = `${feature.id}:${JSON.stringify(coordinates)}`;
        if (seen.has(key)) return;
        seen.add(key);
        replacements.push({
          type: "Feature",
          properties: { ...feature.properties },
          geometry: { type: "Polygon", coordinates },
        });
      });
    });

    const signature = [...seen].sort().join("|");
    if (signature === lastSignature) return;
    lastSignature = signature;
    targetMap.getSource(sourceId)?.setData({
      type: "FeatureCollection",
      features: replacements,
    });
    targetMap.getContainer().dataset.gtowerReplacementBuildings = String(replacements.length);
  };

  targetMap.on("idle", rebuildReplacements);
  rebuildReplacements();
}

function isMissionComplete(id) {
  return completedMissionIds.has(id);
}

function isMissionUnlocked(mission) {
  return (mission.requires || []).every(isMissionComplete);
}

function areMissionsComplete(ids) {
  return ids.every(isMissionComplete);
}

function getRequiredMissions() {
  return missions.filter((mission) => mission.required);
}

function getRequiredMissionProgress() {
  const requiredMissions = getRequiredMissions();
  return {
    complete: requiredMissions.filter((mission) => isMissionComplete(mission.id)).length,
    total: requiredMissions.length,
  };
}

function getBonusMissionProgress() {
  const bonusMissions = missions.filter((mission) => !mission.required);
  return {
    complete: bonusMissions.filter((mission) => isMissionComplete(mission.id)).length,
    total: bonusMissions.length,
  };
}

function getNextRequiredMissionIndex() {
  return missions.findIndex((mission) => mission.required && !isMissionComplete(mission.id) && isMissionUnlocked(mission));
}

function getNextLandmarkMissionIndex(id) {
  return missions.findIndex((mission) => mission.landmark === id && mission.required && !isMissionComplete(mission.id) && isMissionUnlocked(mission));
}

function getPrologueCompletedCount() {
  return missions.filter((mission) => mission.chapter === "songdo" && isMissionComplete(mission.id)).length;
}

function isGTowerRestored() {
  return areMissionsComplete(LANDMARK_REQUIRED_MISSIONS.gtower);
}

function isTribowlRestored() {
  return areMissionsComplete(LANDMARK_REQUIRED_MISSIONS.tribowl);
}

function getLandmarkBuildingFilter() {
  const filters = ["all", STANDARD_BUILDING_FILTER];
  if (isGTowerRestored()) {
    filters.push(["!", ["within", GTOWER_CLEARING]]);
    filters.push(GTOWER_GROUPED_BUILDING_FILTER);
  }
  if (isTribowlRestored()) {
    filters.push(["!", ["within", TRIBOWL_CLEARING]]);
    filters.push(TRIBOWL_BUILDING_FILTER);
  }
  return filters;
}

function getLandmarkDefinition(id) {
  if (id === "tribowl") {
    return {
      id,
      name: "트라이볼",
      englishName: "TRI-BOWL",
      center: TRIBOWL.center,
      missionIndex: getNextLandmarkMissionIndex(id),
      restored: isTribowlRestored(),
      // A moderately elevated oblique view shows the real three-lobed roof
      // while avoiding the dark underside artifacts of a near-horizon camera.
      camera: {
        zoom: 18.18,
        pitch: 68,
        bearing: 62,
      },
    };
  }
  return {
    id: "gtower",
    name: "G타워",
    englishName: "G-TOWER",
    center: GTOWER.center,
    missionIndex: getNextLandmarkMissionIndex("gtower"),
    restored: isGTowerRestored(),
    camera: { zoom: 16.88, pitch: 58, bearing: 115 },
  };
}

function addGTowerBuildingMask(targetMap) {
  const sourceId = "g-tower-osm-footprints";
  const layerId = "g-tower-osm-footprint-mask";
  if (!targetMap.getSource(sourceId)) {
    targetMap.addSource(sourceId, {
      type: "geojson",
      data: GTOWER_OSM_FOOTPRINTS,
    });
  }
  if (!targetMap.getLayer(layerId)) {
    targetMap.addLayer({
      id: layerId,
      type: "fill",
      source: sourceId,
      layout: { visibility: isGTowerRestored() ? "visible" : "none" },
      paint: {
        "fill-color": "#f7eae6",
        "fill-opacity": 1,
        "fill-antialias": false,
      },
    });
  }
}

function applyGTowerMapState(targetMap, customBuildingLayerId) {
  const restored = isGTowerRestored();
  const anyDetailedLandmark = restored || isTribowlRestored();
  const landmarkFilter = getLandmarkBuildingFilter();
  if (targetMap.getLayer(customBuildingLayerId)) {
    targetMap.setFilter(
      customBuildingLayerId,
      landmarkFilter
    );
  }

  // OpenFreeMap's base 2D building fills are hidden only after the detailed
  // landmark is unlocked. Until then, the ordinary colorless city remains.
  ["building", "building-top"].forEach((layerId) => {
    if (!targetMap.getLayer(layerId)) return;
    targetMap.setFilter(
      layerId,
      anyDetailedLandmark ? landmarkFilter : null
    );
  });
  if (targetMap.getLayer("g-tower-osm-footprint-mask")) {
    targetMap.setLayoutProperty(
      "g-tower-osm-footprint-mask",
      "visibility",
      restored ? "visible" : "none"
    );
  }
  [
    "g-tower-grouped-building-replacements-fill",
    "g-tower-grouped-building-replacements-3d",
  ].forEach((layerId) => {
    if (!targetMap.getLayer(layerId)) return;
    targetMap.setLayoutProperty(layerId, "visibility", restored ? "visible" : "none");
  });
}

function syncGTowerRestorationState({ reveal = false } = {}) {
  const restored = isGTowerRestored();
  if (mapReady) applyGTowerMapState(map, "incheon-buildings-3d");
  if (colorMapReady) applyGTowerMapState(colorMap, "restored-buildings-3d");
  document.body.classList.toggle("g-tower-restored", restored);
  window.dispatchEvent(new CustomEvent("incheon-go:gtower-restoration", {
    detail: { restored, reveal: restored && reveal },
  }));
}

function syncTribowlRestorationState({ reveal = false } = {}) {
  const restored = isTribowlRestored();
  if (mapReady) applyGTowerMapState(map, "incheon-buildings-3d");
  if (colorMapReady) applyGTowerMapState(colorMap, "restored-buildings-3d");
  document.body.classList.toggle("tribowl-restored", restored);
  window.dispatchEvent(new CustomEvent("incheon-go:tribowl-restoration", {
    detail: { restored, reveal: restored && reveal },
  }));
}

async function addIncheonFocus() {
  try {
    const response = await fetch(INCHEON_BOUNDARY_URL);
    if (!response.ok) throw new Error(`경계 응답 오류: ${response.status}`);
    const provinces = await response.json();
    const incheon = provinces.features.find((feature) =>
      feature.properties?.name === "인천광역시" || feature.properties?.name_eng === "Incheon"
    );
    if (!incheon) throw new Error("인천 경계를 찾지 못했습니다.");
    const outsideIncheon = {
      type: "FeatureCollection",
      features: provinces.features.filter((feature) => feature !== incheon),
    };

    map.addSource("incheon-boundary", { type: "geojson", data: incheon });
    map.addSource("incheon-mask", { type: "geojson", data: outsideIncheon });

    // 바다는 건드리지 않고 인천이 아닌 육지만 차폐해 섬 사이가 끊겨 보이지 않게 한다.
    map.addLayer({
      id: "outside-incheon-mask",
      type: "fill",
      source: "incheon-mask",
      paint: {
        "fill-color": "#07110f",
        "fill-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.36, 13, 0.54],
      },
    });
    map.addLayer({
      id: "incheon-focus-tint",
      type: "fill",
      source: "incheon-boundary",
      paint: {
        "fill-color": "#c7ff58",
        "fill-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.08, 13, 0.018],
      },
    });
    map.addLayer({
      id: "incheon-boundary-glow",
      type: "line",
      source: "incheon-boundary",
      paint: {
        "line-color": "rgba(199,255,88,.22)",
        "line-width": ["interpolate", ["linear"], ["zoom"], 9, 7, 15, 11],
        "line-blur": 5,
      },
    });
    map.addLayer({
      id: "incheon-boundary-line",
      type: "line",
      source: "incheon-boundary",
      paint: {
        "line-color": "#c7ff58",
        "line-width": ["interpolate", ["linear"], ["zoom"], 9, 1.1, 15, 2.4],
        "line-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.92, 15, 0.42],
      },
    });
  } catch (error) {
    console.warn("인천 경계 레이어를 불러오지 못했습니다.", error);
    statusText.textContent = "인천 3D 지도";
  }
}

function addLandmarks() {
  const points = places.slice(1).map((place) => ({
    type: "Feature",
    geometry: { type: "Point", coordinates: place.center },
    properties: { name: place.name, id: place.id },
  }));

  map.addSource("incheon-landmarks", {
    type: "geojson",
    data: { type: "FeatureCollection", features: points },
  });

  map.addLayer({
    id: "landmark-halo",
    type: "circle",
    source: "incheon-landmarks",
    maxzoom: 16.5,
    paint: {
      "circle-radius": ["interpolate", ["linear"], ["zoom"], 8, 3, 13, 7],
      "circle-color": "#c7ff58",
      "circle-stroke-width": 5,
      "circle-stroke-color": "rgba(199,255,88,.18)",
    },
  });

  map.on("click", "landmark-halo", (event) => {
    const id = event.features[0].properties.id;
    goToPlace(places.find((place) => place.id === id));
  });
  map.on("mouseenter", "landmark-halo", () => { map.getCanvas().style.cursor = "pointer"; });
  map.on("mouseleave", "landmark-halo", () => { map.getCanvas().style.cursor = ""; });
}

function goToPlace(place, duration = 2600) {
  if (!place) return;
  stopTour();
  currentPlace = place;
  currentMode = "overview";
  setActiveMode("overview");
  setActivePlace(place.id);
  walkHud.classList.remove("visible");
  document.body.classList.toggle("detail-view", place.id !== "all");
  statusText.textContent = `${place.name} 이동 중`;
  map.flyTo({
    center: place.center,
    zoom: place.zoom,
    pitch: place.pitch,
    bearing: place.bearing,
    duration,
    essential: true,
    curve: 1.42,
  });
  map.once("moveend", () => {
    if (document.body.classList.contains("game-active")) updateGameStatus();
    else statusText.textContent = place.name;
  });
}

function enterWalkMode() {
  stopTour();
  currentMode = "walk";
  if (["all", "ganghwa", "airport", "westislands"].includes(currentPlace.id)) {
    currentPlace = places[1];
  }
  setActiveMode("walk");
  setActivePlace(currentPlace.id);
  walkPlace.textContent = currentPlace.name;
  walkHud.classList.add("visible");
  document.body.classList.add("detail-view");
  statusText.textContent = "걷기 모드 · W A S D";
  map.easeTo({
    center: currentPlace.center,
    zoom: Math.max(currentPlace.zoom, 17.2),
    pitch: 78,
    bearing: currentPlace.bearing,
    duration: 1900,
    essential: true,
  });
}

function setActivePlace(id) {
  document.querySelectorAll(".place-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.place === id);
  });
}

function setActiveMode(mode) {
  document.querySelectorAll(".mode").forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === mode);
  });
}

function updateReadout() {
  const center = map.getCenter();
  const bearing = ((map.getBearing() % 360) + 360) % 360;
  coordinates.innerHTML = `${center.lng.toFixed(4)} E&nbsp;&nbsp;${center.lat.toFixed(4)} N`;
  zoomValue.textContent = `Z ${map.getZoom().toFixed(1)}`;
  bearingValue.textContent = `${Math.round(bearing)}° ${bearingToCardinal(bearing)}`;
}

function bearingToCardinal(bearing) {
  return ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(bearing / 45) % 8];
}

function moveWalkCamera() {
  if (currentMode !== "walk" || pressedKeys.size === 0 || map.isEasing()) {
    requestAnimationFrame(moveWalkCamera);
    return;
  }

  let bearing = map.getBearing();
  const rotationSpeed = 1.25;
  if (pressedKeys.has("a")) bearing -= rotationSpeed;
  if (pressedKeys.has("d")) bearing += rotationSpeed;

  let direction = 0;
  if (pressedKeys.has("w")) direction += 1;
  if (pressedKeys.has("s")) direction -= 1;

  const center = map.getCenter();
  if (direction !== 0) {
    const metersPerFrame = 2.2 * direction;
    const rad = bearing * Math.PI / 180;
    const dLat = (Math.cos(rad) * metersPerFrame) / 111320;
    const dLng = (Math.sin(rad) * metersPerFrame) / (111320 * Math.cos(center.lat * Math.PI / 180));
    map.jumpTo({ center: [center.lng + dLng, center.lat + dLat], bearing });
  } else if (bearing !== map.getBearing()) {
    map.jumpTo({ bearing });
  }

  requestAnimationFrame(moveWalkCamera);
}

async function runTour() {
  if (tourRunning) {
    stopTour();
    return;
  }
  tourRunning = true;
  currentMode = "overview";
  setActiveMode("overview");
  walkHud.classList.remove("visible");
  tourButton.classList.add("running");
  tourButton.innerHTML = '<span class="play-icon">■</span> 투어 멈추기';

  let index = 0;
  const next = () => {
    if (!tourRunning) return;
    const place = tourRoute[index % tourRoute.length];
    currentPlace = place;
    setActivePlace(place.id);
    document.body.classList.toggle("detail-view", place.id !== "all");
    statusText.textContent = `시네마 투어 · ${place.name}`;
    map.flyTo({
      center: place.center,
      zoom: place.zoom,
      pitch: place.pitch,
      bearing: place.bearing + (index % 2 ? 10 : -8),
      duration: 4300,
      curve: 1.25,
      essential: true,
    });
    index += 1;
    tourTimer = setTimeout(next, 5300);
  };
  next();
}

function stopTour() {
  if (!tourRunning) return;
  tourRunning = false;
  clearTimeout(tourTimer);
  map.stop();
  tourButton.classList.remove("running");
  tourButton.innerHTML = '<span class="play-icon">▶</span> 인천 시네마 투어';
}

function loadMissionProgress() {
  try {
    const raw = localStorage.getItem(MISSION_PROGRESS_STORAGE_KEY);
    if (!raw) return [];

    try {
      const saved = JSON.parse(raw);
      if (saved && typeof saved === "object" && Array.isArray(saved.completed)) {
        const validMissionIds = new Set(missions.map((mission) => mission.id));
        return saved.completed.filter((id) => validMissionIds.has(id));
      }
    } catch {
      // The original game stored one integer. Migrate it below without
      // removing any landmark the player had already restored.
    }

    const legacyProgress = Math.max(0, Math.min(5, Number(raw) || 0));
    const migrated = [];
    if (legacyProgress >= 1) migrated.push("songdo-bridge");
    if (legacyProgress >= 2) migrated.push("songdo-water");
    if (legacyProgress >= 3) migrated.push("songdo-land");
    if (legacyProgress >= 4) migrated.push(...LANDMARK_REQUIRED_MISSIONS.gtower);
    if (legacyProgress >= 5) migrated.push(...LANDMARK_REQUIRED_MISSIONS.tribowl);
    return migrated;
  } catch {
    return [];
  }
}

function saveMissionProgress() {
  try {
    localStorage.setItem(MISSION_PROGRESS_STORAGE_KEY, JSON.stringify({
      version: MISSION_PROGRESS_VERSION,
      completed: [...completedMissionIds],
    }));
  } catch {
    // Local storage may be disabled; the current session still remains playable.
  }
}

function startGameExperience(moveToSongdo = true) {
  gameIntro.classList.add("closed");
  document.body.classList.add("game-active");
  renderMissionUI();

  if (!moveToSongdo) return;
  const launch = () => {
    goToPlace(places[1], 2800);
    statusText.textContent = `SONGDO COLOR · ${getRestorePercent()}%`;
  };
  if (mapReady) launch();
  else map.once("load", launch);
}

function renderMissionUI() {
  const percent = getRestorePercent();
  const requiredProgress = getRequiredMissionProgress();
  const bonusProgress = getBonusMissionProgress();
  const nextRequiredIndex = getNextRequiredMissionIndex();
  missionCount.textContent = `${requiredProgress.complete}/${requiredProgress.total}`;
  missionCount.title = `필수 미션 ${requiredProgress.complete}/${requiredProgress.total} · 보너스 ${bonusProgress.complete}/${bonusProgress.total}`;
  restorePercent.textContent = `${percent}%`;
  restoreMeterFill.style.width = `${percent}%`;

  missionList.innerHTML = missionGroups.map((group) => {
    const groupMissions = missions.filter((mission) => mission.chapter === group.id);
    const groupRequired = groupMissions.filter((mission) => mission.required);
    const groupComplete = groupRequired.filter((mission) => isMissionComplete(mission.id)).length;
    const items = groupMissions.map((mission, groupIndex) => {
      const index = missions.indexOf(mission);
      const complete = isMissionComplete(mission.id);
      const unlocked = isMissionUnlocked(mission);
      const active = mission.required && index === nextRequiredIndex;
      const missionLabel = mission.required ? String(groupIndex + 1).padStart(2, "0") : "★";
      const stateLabel = complete ? "완료" : !unlocked ? "⌕" : mission.required ? "→" : "BONUS";
      return `
        <button class="mission-item ${mission.landmark ? "landmark" : ""} ${mission.required ? "required" : "bonus"} ${complete ? "complete" : ""} ${active ? "active" : ""}"
          data-mission="${index}" type="button" ${unlocked ? "" : "disabled"}>
          <span class="mission-number">${complete ? "✓" : missionLabel}</span>
          <span class="mission-name"><b>${mission.title}</b><small>${mission.subtitle}</small></span>
          <span class="mission-state">${stateLabel}</span>
        </button>
      `;
    }).join("");
    return `
      <section class="mission-group ${groupComplete === groupRequired.length ? "complete" : ""}">
        <div class="mission-group-head">
          <span>${group.label} · ${group.name}</span>
          <b>${groupComplete}/${groupRequired.length}</b>
        </div>
        ${items}
      </section>
    `;
  }).join("");

  if (nextRequiredIndex === -1) {
    missionAction.disabled = false;
    missionAction.innerHTML = '랜드마크 02 · 트라이볼 보기 <span>↗</span>';
    startGameButton.querySelector("span").textContent = "복원된 송도로 돌아가기";
  } else {
    const nextMission = missions[nextRequiredIndex];
    const landmark = nextMission.landmark ? getLandmarkDefinition(nextMission.landmark) : null;
    const landmarkStep = landmark
      ? LANDMARK_REQUIRED_MISSIONS[landmark.id].indexOf(nextMission.id) + 1
      : 0;
    missionAction.disabled = false;
    missionAction.innerHTML = landmark
      ? `${landmark.name} 미션 ${landmarkStep}/2 시작 <span>${landmarkStep === 2 ? "✦" : "→"}</span>`
      : `송도 미션 ${nextRequiredIndex + 1} 시작 <span>→</span>`;
    if (requiredProgress.complete > 0) {
      startGameButton.querySelector("span").textContent = landmark
        ? `${landmark.name} 해방 미션 이어가기`
        : "송도 탐험 이어가기";
    }
  }
  requestAnimationFrame(() => {
    missionList.querySelector(".mission-item.active")?.scrollIntoView({ block: "nearest" });
  });
  updateGameStatus();
}

function getRestorePercent() {
  const progress = getRequiredMissionProgress();
  return progress.total ? Math.round((progress.complete / progress.total) * 100) : 0;
}

function updateGameStatus() {
  if (!mapReady) return;
  statusText.textContent = isTribowlRestored()
    ? "LANDMARKS RESTORED · G-TOWER + TRI-BOWL"
    : isGTowerRestored()
    ? "LANDMARK 01 RESTORED · NEW SIGNAL"
    : getRequiredMissionProgress().complete > 0
    ? `SONGDO COLOR · ${getRestorePercent()}%`
    : "COLOR SIGNAL · 0%";
}

function openMission(index) {
  const mission = missions[index];
  if (!mission || !isMissionUnlocked(mission)) return;
  activeMissionIndex = index;
  const landmark = mission.landmark ? getLandmarkDefinition(mission.landmark) : null;
  if (landmark) activeLandmarkId = landmark.id;
  quizCard.classList.remove("success");
  closeQuizButton.hidden = false;
  const landmarkMissionNumber = landmark && mission.required
    ? LANDMARK_REQUIRED_MISSIONS[landmark.id].indexOf(mission.id) + 1
    : 0;
  quizStep.textContent = mission.landmark
    ? mission.required
      ? `LANDMARK MISSION ${landmarkMissionNumber}/2 · ${landmark.englishName}`
      : `BONUS MISSION · ${landmark.englishName}`
    : `MISSION ${String(index + 1).padStart(2, "0")} · SONGDO`;
  quizIcon.textContent = mission.icon;
  quizTitle.textContent = mission.question;
  quizStory.textContent = mission.story;
  quizFeedback.textContent = "";
  quizFeedback.classList.remove("ok");
  quizSource.textContent = mission.source;
  answerOptions.innerHTML = mission.answers.map((answer, answerIndex) => `
    <button class="answer-button" data-answer="${answerIndex}" type="button">
      ${String.fromCharCode(65 + answerIndex)}. ${answer}
    </button>
  `).join("");
  quizModal.hidden = false;

  if (mapReady) {
    currentPlace = places[1];
    if (mission.landmark) {
      currentMode = `landmark-${landmark.id}-locked`;
      document.body.classList.add("detail-view");
      map.flyTo({
        center: landmark.camera.center || landmark.center,
        zoom: landmark.id === "tribowl" ? 17.2 : 16.45,
        pitch: landmark.id === "tribowl" ? 70 : 65,
        bearing: landmark.id === "tribowl" ? -26 : -32,
        duration: 1800,
        essential: true,
      });
      statusText.textContent = `LANDMARK SIGNAL LOCKED · ${landmark.englishName}`;
    } else {
      goToPlace(places[1], 1500);
    }
  }
}

function handleMissionAnswer(answerIndex, button) {
  const mission = missions[activeMissionIndex];
  if (answerIndex !== mission.correct) {
    button.classList.remove("wrong");
    void button.offsetWidth;
    button.classList.add("wrong");
    quizFeedback.textContent = mission.hint;
    return;
  }

  answerOptions.querySelectorAll("button").forEach((answerButton) => {
    answerButton.disabled = true;
  });
  button.classList.add("correct");
  const landmarkBefore = mission.landmark ? getLandmarkDefinition(mission.landmark) : null;
  const wasLandmarkRestored = Boolean(landmarkBefore?.restored);
  const isNewCompletion = !isMissionComplete(mission.id);
  if (isNewCompletion) {
    completedMissionIds.add(mission.id);
    saveMissionProgress();
  }

  const landmarkAfter = mission.landmark ? getLandmarkDefinition(mission.landmark) : null;
  const landmarkUnlocked = Boolean(landmarkAfter?.restored && !wasLandmarkRestored);
  quizFeedback.textContent = landmarkUnlocked
    ? `정답입니다! ${landmarkAfter.name}의 두 기억 조각이 모여 봉인이 해제됩니다.`
    : mission.required
      ? "정답입니다! 기억의 조각이 컬러 코어로 이동합니다."
      : "정답입니다! 보너스 탐험 배지를 획득했습니다.";
  quizFeedback.classList.add("ok");

  if (isNewCompletion) {
    renderMissionUI();
    syncGTowerRestorationState({ reveal: landmarkUnlocked && mission.landmark === "gtower" });
    syncTribowlRestorationState({ reveal: landmarkUnlocked && mission.landmark === "tribowl" });
    updateRestorationMask();
    triggerRestorationEffect(mission, { landmarkUnlocked });
  }

  window.setTimeout(() => {
    quizModal.hidden = true;
    if (isNewCompletion && landmarkUnlocked) {
      pendingLandmarkCelebration = mission.landmark;
      focusLandmark(mission.landmark);
      if (getNextRequiredMissionIndex() === -1) {
        window.setTimeout(() => showVictory(mission.landmark), 2750);
      }
    }
  }, 1850);
}

function updateLandmarkRevealPosition() {
  if (!mapReady || !landmarkRevealActive) return;
  const point = map.project(landmarkRevealCenter);
  landmarkRevealFx.style.setProperty("--fx-x", `${point.x}px`);
  landmarkRevealFx.style.setProperty("--fx-y", `${point.y}px`);
}

function playLandmarkRevealEffect(center = GTOWER.center) {
  window.clearTimeout(landmarkRevealTimer);
  landmarkRevealCenter = center;
  landmarkRevealActive = true;
  updateLandmarkRevealPosition();
  landmarkRevealFx.classList.remove("play");
  void landmarkRevealFx.offsetWidth;
  landmarkRevealFx.classList.add("play");
  landmarkRevealTimer = window.setTimeout(() => {
    landmarkRevealFx.classList.remove("play");
    landmarkRevealActive = false;
  }, 3200);
}

function triggerRestorationEffect(mission, { landmarkUnlocked = false } = {}) {
  const landmark = mission?.landmark ? getLandmarkDefinition(mission.landmark) : null;
  const prologueComplete = getPrologueCompletedCount() === 3;
  restoreToast.classList.toggle("landmark", landmarkUnlocked);
  restoreToastTitle.textContent = landmarkUnlocked
    ? `${landmark.englishName} 봉인 해제`
    : !mission.required
      ? "BONUS BADGE 획득"
      : prologueComplete && mission.chapter === "songdo"
      ? "송도 컬러 코어 복원"
      : "기억 조각을 발견했습니다";
  restoreToastDetail.textContent = landmarkUnlocked
    ? landmark.id === "tribowl"
      ? "트라이볼이 실제 모습과 색을 되찾고 있어요"
      : "G타워가 실제 모습과 색을 되찾고 있어요"
    : !mission.required
      ? `${landmark.name} 탐험 기록이 완성됐어요`
      : prologueComplete && mission.chapter === "songdo"
      ? "새로운 신호 · G타워 해방 미션 발견"
      : mission.landmark
        ? `${landmark.name}의 봉인 조각을 ${LANDMARK_REQUIRED_MISSIONS[landmark.id].filter(isMissionComplete).length}/2 복구했어요`
        : "송도의 기억이 복원되고 있어요";
  restoreToast.classList.add("visible");
  colorMapElement.classList.remove("restoration-pulse");
  void colorMapElement.offsetWidth;
  colorMapElement.classList.add("restoration-pulse");
  window.setTimeout(() => restoreToast.classList.remove("visible"), 2400);
}

function showVictory(landmarkId = "tribowl") {
  const landmark = getLandmarkDefinition(landmarkId);
  const bonusProgress = getBonusMissionProgress();
  quizCard.classList.add("success");
  closeQuizButton.hidden = false;
  quizStep.textContent = "SONGDO LANDMARKS · 2/2 RESTORED";
  quizIcon.textContent = "✦";
  quizTitle.textContent = "트라이볼이 해방되었습니다!";
  quizStory.textContent = "G타워에서 시작된 색의 파동이 트라이볼의 세 곡면까지 도달했습니다. 송도·영종·청라를 상징하는 세 개의 그릇이 물 위에서 다시 빛납니다.";
  quizFeedback.textContent = `송도 랜드마크 2개 복원 완료 · 보너스 배지 ${bonusProgress.complete}/${bonusProgress.total}`;
  quizFeedback.classList.add("ok");
  quizSource.textContent = "인천 GO! · 송도 랜드마크 컬렉션 02";
  answerOptions.innerHTML = `<button class="answer-button correct" data-close-victory="${landmark.id}" type="button">해방된 ${landmark.name} 보러 가기 →</button>`;
  quizModal.hidden = false;
}

function focusLandmark(id = "gtower") {
  if (!mapReady) return;
  const landmark = getLandmarkDefinition(id);
  if (!landmark.restored) {
    if (landmark.missionIndex >= 0) openMission(landmark.missionIndex);
    return;
  }
  const shouldCelebrate = pendingLandmarkCelebration === landmark.id;
  pendingLandmarkCelebration = null;
  activeLandmarkId = landmark.id;
  map.stop();
  currentPlace = places[1];
  currentMode = `landmark-${landmark.id}`;
  setActiveMode("overview");
  setActivePlace("songdo");
  walkHud.classList.remove("visible");
  document.body.classList.add("detail-view");
  map.flyTo({
    center: landmark.camera.center || landmark.center,
    zoom: landmark.camera.zoom,
    pitch: landmark.camera.pitch,
    bearing: landmark.camera.bearing,
    duration: 2800,
    curve: 1.25,
    essential: true,
  });
  if (shouldCelebrate) playLandmarkRevealEffect(landmark.center);
  statusText.textContent = `LANDMARK RESTORED · ${landmark.englishName}`;
}

function focusGTower() {
  focusLandmark("gtower");
}

function focusTribowl() {
  focusLandmark("tribowl");
}

function resetGameProgress() {
  completedMissionIds.clear();
  saveMissionProgress();
  renderMissionUI();
  syncGTowerRestorationState();
  syncTribowlRestorationState();
  updateRestorationMask();
  statusText.textContent = "COLOR SIGNAL · 0%";
  if (mapReady) goToPlace(places[1], 1500);
}

function syncColorMap() {
  if (!mapReady || !colorMapReady) return;
  colorMap.jumpTo({
    center: map.getCenter(),
    zoom: map.getZoom(),
    pitch: map.getPitch(),
    bearing: map.getBearing(),
  });
}

function updateRestorationMask() {
  if (!mapReady) return;

  // Once Songdo's three regional memories are restored, it is no longer a
  // moving spotlight. Keep the whole Songdo exploration view permanently in
  // color; camera drag, pitch, bearing and zoom must not resize the reveal.
  const isSongdoView = currentPlace.id === "songdo" || currentMode.startsWith("landmark");
  const prologueCompleted = getPrologueCompletedCount();
  const isSongdoFullyRestored = prologueCompleted >= 3 && isSongdoView;
  if (isSongdoFullyRestored) {
    if (!colorMapElement.classList.contains("area-fully-restored")) {
      colorMapElement.classList.add("area-fully-restored");
      colorMapElement.style.setProperty("--restore-x", "50%");
      colorMapElement.style.setProperty("--restore-y", "50%");
      colorMapElement.style.clipPath = "inset(0)";
    }
    return;
  }
  colorMapElement.classList.remove("area-fully-restored");

  const restorationCenter = currentMode.startsWith("landmark")
    ? getLandmarkDefinition(activeLandmarkId).center
    : places[1].center;
  const center = map.project(restorationCenter);
  const geographicRadii = [0, 0.012, 0.032, 0.078];
  const degreeRadius = geographicRadii[prologueCompleted] || 0;
  const edge = map.project([restorationCenter[0] + degreeRadius, restorationCenter[1]]);
  const pixelRadius = Math.max(0, Math.abs(edge.x - center.x));
  colorMapElement.style.setProperty("--restore-x", `${center.x}px`);
  colorMapElement.style.setProperty("--restore-y", `${center.y}px`);
  colorMapElement.style.clipPath = `circle(${pixelRadius}px at ${center.x}px ${center.y}px)`;
}

placeNav.addEventListener("click", (event) => {
  const button = event.target.closest(".place-button");
  if (!button) return;
  goToPlace(places.find((place) => place.id === button.dataset.place));
});

document.querySelector(".brand").addEventListener("click", (event) => {
  event.preventDefault();
  goToPlace(places[0]);
});

document.querySelectorAll(".mode").forEach((button) => {
  button.addEventListener("click", () => {
    if (button.dataset.mode === "walk") enterWalkMode();
    else goToPlace(currentPlace.id === "all" ? places[0] : currentPlace, 1400);
  });
});

tourButton.addEventListener("click", runTour);
startGameButton.addEventListener("click", () => startGameExperience(true));
exploreOnlyButton.addEventListener("click", () => startGameExperience(false));
missionAction.addEventListener("click", () => {
  const nextRequiredIndex = getNextRequiredMissionIndex();
  if (nextRequiredIndex === -1) focusTribowl();
  else openMission(nextRequiredIndex);
});
missionList.addEventListener("click", (event) => {
  const button = event.target.closest(".mission-item");
  if (!button || button.disabled) return;
  openMission(Number(button.dataset.mission));
});
answerOptions.addEventListener("click", (event) => {
  const button = event.target.closest(".answer-button");
  if (!button) return;
  if (button.dataset.closeVictory) {
    quizModal.hidden = true;
    focusLandmark(button.dataset.closeVictory);
    return;
  }
  if (button.dataset.answer === undefined) return;
  handleMissionAnswer(Number(button.dataset.answer), button);
});
closeQuizButton.addEventListener("click", () => { quizModal.hidden = true; });
quizModal.addEventListener("click", (event) => {
  if (event.target === quizModal) quizModal.hidden = true;
});
resetProgressButton.addEventListener("click", resetGameProgress);
map.on("move", () => {
  updateReadout();
  syncColorMap();
  updateRestorationMask();
  updateLandmarkRevealPosition();
});
map.on("movestart", () => colorMapElement.classList.add("camera-sync"));
map.on("moveend", () => {
  updateRestorationMask();
  requestAnimationFrame(() => colorMapElement.classList.remove("camera-sync"));
});
map.on("dragstart", stopTour);
map.on("wheel", stopTour);

window.addEventListener("keydown", (event) => {
  if (["w", "a", "s", "d"].includes(event.key.toLowerCase())) {
    pressedKeys.add(event.key.toLowerCase());
    if (currentMode === "walk") event.preventDefault();
  }
});
window.addEventListener("keyup", (event) => pressedKeys.delete(event.key.toLowerCase()));
window.addEventListener("blur", () => pressedKeys.clear());

renderMissionUI();
requestAnimationFrame(moveWalkCamera);
