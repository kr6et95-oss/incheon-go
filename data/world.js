// INCHEON GO! — 지도·챕터·랜드마크 설정
// ---------------------------------------------------------------------------
// 새 랜드마크(예: Tripo로 만든 GLB)를 추가하는 방법
//   1. GLB 파일을 assets/<랜드마크 id>/ 폴더에 넣습니다.
//   2. 아래 landmarks 배열에 항목을 하나 추가합니다. (center, height, model.url)
//   3. data/missions.js 에 landmark: "<랜드마크 id>" 인 미션을 추가합니다.
// 코드(app.js, landmarks-3d.js)는 고칠 필요가 없습니다.
//
// model 옵션
//   url           GLB 경로. model 을 null 로 두면 "기억 결정" 모양의 임시 표시가 나옵니다.
//   fit           "height"      (기본) 비율을 유지한 채 height(m)에 맞춤 — Tripo 모델 권장
//                 "footprint"   footprint: [가로 m, 세로 m] 와 height 에 각각 맞춤
//                 "height-only" 가로 크기는 원본 그대로, 높이만 맞춤
//                 "none"        원본 크기 그대로 (1 단위 = 1 m 인 모델)
//   headingDeg    건물이 바라보는 방향. 위에서 볼 때 시계 방향으로 돌릴 각도
//   offsetMeters  [동쪽 m, 북쪽 m] 위치 미세 조정
//   groundOffset  지면에서 띄울 높이(m)
//   alignLongAxis "x" | "z" — 모델의 긴 변을 동서(x)/남북(z)으로 자동 정렬
//   recenter      false 로 두면 모델 원점을 그대로 사용 (기본은 바닥 중심을 center 에 맞춤)
//   removeNodes   모델에서 지울 노드 이름 목록 (예: 바닥판)
//   forceOpaque   true 면 반투명 재질을 불투명으로 고정
//
// map 옵션 (랜드마크가 해방되면 지도의 단순 건물을 지워 3D 모델과 겹치지 않게 함)
//   clearing         [서, 남, 동, 북] 범위 안의 지도 건물을 숨김
//   hideFeatureIds   OpenFreeMap 건물 feature id 를 직접 지정해 숨김
//   groupedFeatureIds 다른 건물과 한 덩어리로 묶인 feature id (범위 밖 건물은 다시 그림)
//   footprintMask    건물 바닥면을 덮을 GeoJSON geometry
//
// 현장 탐험 모드 (학생이 실제로 그 장소에 가야 미션이 열림)
//   챕터   fieldRadiusKm  지역 미션이 열리는 범위 (챕터 center 에서 km)
//   랜드마크 checkin      { radiusM, center, name }
//            radiusM  도착으로 인정하는 반경(m). 생략하면 150 m
//            center   건물에 직접 갈 수 없을 때 대신 찾아갈 지점 (생략하면 랜드마크 center)
//            name     그 지점의 이름
// ---------------------------------------------------------------------------

window.INCHEON_GO_WORLD = {
  places: [
    { id: "all", name: "인천 전체", center: [126.545, 37.505], zoom: 10.82, pitch: 50, bearing: -18, walkable: false },
    { id: "songdo", name: "송도 센트럴파크", center: [126.6373, 37.3928], zoom: 16.35, pitch: 70, bearing: -28 },
    { id: "airport", name: "영종도 · 인천국제공항", center: [126.4505, 37.4602], zoom: 14.0, pitch: 61, bearing: 24, walkable: false },
    { id: "port", name: "개항장 · 차이나타운", center: [126.6201, 37.4740], zoom: 16.5, pitch: 69, bearing: 32 },
    { id: "bupyeong", name: "부평", center: [126.7219, 37.5070], zoom: 15.25, pitch: 64, bearing: -18 },
    { id: "ganghwa", name: "강화도", center: [126.4878, 37.7467], zoom: 11.4, pitch: 56, bearing: -25, walkable: false },
    { id: "westislands", name: "서해5도", center: [124.785, 37.88], zoom: 10.55, pitch: 48, bearing: -12, walkable: false },
  ],

  // 시네마 투어 순서 (places 의 id)
  tourRoute: ["all", "airport", "port", "songdo", "bupyeong", "ganghwa", "all"],

  // radii: 지역 미션을 0·1·2·3개 풀었을 때 색이 돌아오는 반경(경도 °)
  // markerMinZoom: 이 줌보다 가까울 때 랜드마크 표지를, 멀 때 챕터 표지를 보여 줌
  chapters: [
    {
      id: "songdo",
      fieldRadiusKm: 2.5,
      place: "songdo",
      name: "송도",
      title: "송도 컬러 코어",
      english: "SONGDO",
      theme: "바다 위에 세운 미래 도시",
      center: [126.6373, 37.3928],
      radii: [0, 0.012, 0.032, 0.078],
      markerMinZoom: 13.4,
    },
    {
      id: "port",
      fieldRadiusKm: 1.2,
      place: "port",
      name: "개항장",
      title: "개항장 타임 코어",
      english: "OPEN PORT",
      theme: "1883년, 세계로 열린 항구",
      center: [126.6201, 37.4740],
      radii: [0, 0.006, 0.014, 0.03],
      markerMinZoom: 13.4,
    },
    {
      id: "ganghwa",
      fieldRadiusKm: 16,
      place: "ganghwa",
      name: "강화도",
      title: "강화 역사 코어",
      english: "GANGHWA",
      theme: "고인돌부터 개항까지, 지붕 없는 박물관",
      center: [126.4878, 37.7467],
      radii: [0, 0.04, 0.09, 0.17],
      markerMinZoom: 10.9,
    },
    {
      id: "yeongjong",
      fieldRadiusKm: 9,
      place: "airport",
      name: "영종도",
      title: "하늘·바다 길 코어",
      english: "YEONGJONG",
      theme: "섬에서 세계의 관문으로",
      center: [126.4505, 37.4602],
      radii: [0, 0.02, 0.05, 0.11],
      markerMinZoom: 11.6,
    },
  ],

  landmarks: [
    {
      id: "gtower",
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "G타워",
      englishName: "G-TOWER",
      caption: "145.8 m · 33층",
      // 3D Warehouse 원점은 OSM 건물 외곽보다 서쪽 5.35 m, 북쪽 6.45 m 에 있어
      // 실제 지도 외곽에 맞춘 좌표를 사용합니다.
      center: [126.63426666985607, 37.396030353726694],
      height: 145.8,
      camera: { zoom: 16.88, pitch: 58, bearing: 115 },
      lockedCamera: { zoom: 16.45, pitch: 65, bearing: -32 },
      model: {
        url: "./assets/g-tower/g-tower.glb",
        // 원본은 152.4 m. 가로를 함께 줄이면 지도 건물 테두리가 드러나므로 높이만 맞춥니다.
        fit: "height-only",
        recenter: false,
        // 5666 = 원본 모델의 위치 표시용 바닥판
        removeNodes: ["5666"],
      },
      map: {
        clearing: [126.633126, 37.395470, 126.634806, 37.397015],
        // OpenFreeMap 은 높이가 같은 건물을 한 feature 로 묶습니다. 아래 두 feature 에는
        // G타워 저층부와 다른 곳의 건물이 함께 들어 있습니다.
        groupedFeatureIds: [54888400, 2287818450],
        footprintMask: {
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
      },
    },
    {
      id: "tribowl",
      checkin: { radiusM: 150 },
      chapter: "songdo",
      name: "트라이볼",
      englishName: "TRI-BOWL",
      caption: "세 개의 그릇 · 복합문화공간",
      // OpenStreetMap way 313555557 / 인천타워대로 250
      center: [126.6348253, 37.3942544],
      height: 18.5,
      camera: { zoom: 18.18, pitch: 68, bearing: 62 },
      lockedCamera: { zoom: 17.2, pitch: 70, bearing: -26 },
      model: {
        url: "./assets/tribowl-tripo/tribowl-rodin-v2.glb",
        fit: "footprint",
        footprint: [72, 90],
        alignLongAxis: "z",
        groundOffset: 0.08,
        forceOpaque: true,
      },
      map: {
        clearing: [126.634400, 37.393790, 126.635330, 37.394720],
        hideFeatureIds: [3135555572],
      },
    },

    // ---- 아래 랜드마크는 3D 모델을 기다리는 자리입니다. -----------------------
    // GLB 가 준비되면 model: null 을 { url: "./assets/<id>/<파일>.glb" } 로 바꾸세요.
    // center 는 OpenStreetMap 검색으로 얻은 대표 지점입니다. 모델을 심을 때 건물 중심에 맞게
    // 미세 조정하고(offsetMeters, headingDeg), 필요하면 map.clearing 으로 지도 건물을 가리세요.
    {
      id: "jemulpo-club",
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "제물포구락부",
      englishName: "JEMULPO CLUB",
      caption: "1901 · 개항기 외국인 사교장",
      center: [126.62255, 37.47464],
      height: 12,
      camera: { zoom: 18.2, pitch: 64, bearing: 20 },
      model: null,
    },
    {
      id: "jajang-museum",
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "짜장면박물관",
      englishName: "GONGHWACHUN",
      caption: "옛 공화춘 · 차이나타운",
      center: [126.61818, 37.47484],
      height: 11,
      camera: { zoom: 18.2, pitch: 64, bearing: -30 },
      model: null,
    },
    {
      id: "dolmen",
      checkin: { radiusM: 250 },
      chapter: "ganghwa",
      name: "강화 부근리 고인돌",
      englishName: "GANGHWA DOLMEN",
      caption: "청동기 시대 · 유네스코 세계유산",
      center: [126.43716, 37.77395],
      height: 2.6,
      camera: { zoom: 18.6, pitch: 62, bearing: 30 },
      model: null,
    },
    {
      id: "gwangseongbo",
      checkin: { radiusM: 300 },
      chapter: "ganghwa",
      name: "광성보",
      englishName: "GWANGSEONGBO",
      caption: "1871 신미양요 격전지",
      center: [126.52994, 37.66479],
      height: 9,
      camera: { zoom: 17.6, pitch: 64, bearing: 80 },
      model: null,
    },
    {
      id: "incheon-bridge",
      // 주탑은 바다 위 고속도로에 있어 걸어갈 수 없습니다. 다리가 보이는 기념관을 도착 지점으로 씁니다.
      checkin: { radiusM: 400, center: [126.51506, 37.46929], name: "인천대교 기념관" },
      chapter: "yeongjong",
      name: "인천대교 주탑",
      englishName: "INCHEON BRIDGE",
      caption: "주탑 238.5 m · 사장교",
      center: [126.56681, 37.41373],
      height: 238.5,
      camera: { zoom: 14.6, pitch: 66, bearing: 40 },
      model: null,
    },
    {
      id: "icn-terminal",
      checkin: { radiusM: 600 },
      chapter: "yeongjong",
      name: "인천국제공항 제1여객터미널",
      englishName: "ICN TERMINAL 1",
      caption: "2001 개항 · 허브 공항",
      center: [126.45212, 37.44957],
      height: 33,
      camera: { zoom: 15.2, pitch: 60, bearing: 10 },
      model: null,
    },
  ],
};
