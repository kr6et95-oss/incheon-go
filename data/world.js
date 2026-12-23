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
//   brightness    색 밝기 배율. 모델이 하얗게 뜨면 0.6 처럼 낮춤
//
// map 옵션 (랜드마크가 해방되면 지도의 단순 건물을 지워 3D 모델과 겹치지 않게 함)
//   clearing         [서, 남, 동, 북] 랜드마크가 차지하는 범위 (묶인 건물을 가려낼 때 사용)
//   hideFeatureIds   OpenFreeMap 건물 feature id 를 직접 지정해 숨김
//   groupedFeatureIds 다른 건물과 한 덩어리로 묶인 feature id (범위 밖 건물은 다시 그림)
//   footprintMask    건물 바닥면을 덮을 GeoJSON geometry
//   highlight        [서, 남, 동, 북] — 3D 모델이 아직 없을 때, 이 범위 안의 지도 건물을
//                    금빛으로 칠해 "해방된 랜드마크"로 보여 줌 (없으면 초록 결정이 섬)
//
// facts  해방된 랜드마크 표지를 눌렀을 때 나오는 "랜드마크 카드"의 내용 (2~4줄)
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
      // 송도 지역에는 문학산·능허대(미추홀 옛터)와 소래포구도 들어 있어서, 보이는 제목과 설명에 함께 적어요. (id 는 그대로)
      title: "송도와 문학산·소래포구",
      english: "SONGDO",
      theme: "갯벌 위 새 도시와 미추홀의 옛터",
      center: [126.6373, 37.3928],
      radii: [0, 0.012, 0.032, 0.078],
      markerMinZoom: 14.4,
    },
    {
      id: "port",
      fieldRadiusKm: 1.2,
      place: "port",
      name: "개항장",
      title: "개항장과 월미도",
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
      title: "강화도 역사 여행",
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
      title: "영종도와 바닷길",
      english: "YEONGJONG",
      theme: "섬에서 세계의 관문으로",
      center: [126.4505, 37.4602],
      radii: [0, 0.02, 0.05, 0.11],
      markerMinZoom: 11.6,
    },
    {
      id: "bupyeong",
      fieldRadiusKm: 5.5,
      place: "bupyeong",
      name: "부평",
      // 부평 지역에는 계양산성·아라뱃길 정서진도 들어 있어요.
      title: "부평과 계양·아라뱃길",
      english: "BUPYEONG",
      theme: "넓은 들에서 일터의 도시로",
      center: [126.7300, 37.5085],
      radii: [0, 0.012, 0.03, 0.062],
      markerMinZoom: 12.6,
    },
  ],

  landmarks: [
    {
      id: "gtower",
      facts: ["지하 2층·지상 33층, 높이 약 146m", "인천경제자유구역청(IFEZ)과 녹색기후기금(GCF) 사무국이 있어요", "이름의 G는 Green·Global·Growth를 뜻해요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "G타워",
      englishName: "G-TOWER",
      caption: "145.8 m · 33층",
      // 모형 좌표의 원점. 탑·두 동·유리 로비는 아래 footprintMask(OSM 외곽)와 같은 미터 좌표로 지었어요.
      center: [126.63426666985607, 37.396030353726694],
      height: 145.8,
      camera: { zoom: 16.88, pitch: 58, bearing: 115 },
      lockedCamera: { zoom: 16.45, pitch: 65, bearing: -32 },
      model: {
        // 코드로 만든 모델(tools/make_g_tower.py, 2026-12-10). 해안건축 입면도·사진을 보고 지었고,
        // 바닥 윤곽은 아래 footprintMask 와 같은 미터 좌표라 크기·방향을 건드리지 않습니다.
        url: "./assets/g-tower/g-tower.glb?v=20261212q3",
        fit: "none",
        recenter: false,
        brightness: 0.8,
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
      facts: ["셋(Tri)과 그릇(Bowl)을 합친 이름으로 송도·영종·청라를 상징해요", "지붕은 평평하고 바닥이 곡면인 역쉘 구조예요", "공연·전시·축제가 열리는 복합문화예술공간이에요"],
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
        url: "./assets/tribowl-tripo/tribowl-rodin-v2.glb?v=20261210t",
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

    {
      id: "posco-tower",
      facts: ["높이 305m, 지상 68층으로 2014년에 완공했어요", "완공 당시 우리나라에서 가장 높은 건물이었어요", "처음 이름은 '동북아무역타워'였어요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "포스코타워-송도",
      englishName: "POSCO TOWER",
      caption: "305 m · 68층",
      center: [126.64423, 37.38939],
      height: 305,
      camera: { zoom: 15.9, pitch: 62, bearing: -40 },
      lockedCamera: { zoom: 15.6, pitch: 64, bearing: 20 },
      // AI 생성이 아니라 tools/make_posco_tower.py 로 만든 모델입니다. 실제 미터 좌표라 크기·방향을 건드리지 않습니다.
      model: { url: "./assets/posco-tower/posco-tower.glb?v=20261223a", fit: "none", recenter: false },
      map: { hideFeatureIds: [3128950522] },
    },
    {
      id: "writing-museum",
      facts: ["2023년 6월에 문을 열었어요", "'페이지스'라는 이름의 건물은 흰 두루마리를 펼친 모양이에요", "프랑스·중국에 이어 세계에서 세 번째로 문을 연 문자 전문 박물관이에요"],
      checkin: { radiusM: 150 },
      chapter: "songdo",
      name: "국립세계문자박물관",
      englishName: "WORLD WRITING MUSEUM",
      caption: "2023 개관 · 흰 두루마리 모양",
      center: [126.63828, 37.39443],
      height: 16,
      camera: { zoom: 17.2, pitch: 58, bearing: 220 },
      // AI 생성이 아니라 tools/make_writing_museum.py 로 만든 모델입니다. 실제 미터 좌표라 크기·방향을 건드리지 않습니다.
      // keepFlat: 걸어 보기에서도 바닥판(잔디·분홍 길·마당)과 넓은 지붕을 숨기지 않아요
      model: { url: "./assets/writing-museum/writing-museum.glb?v=25", fit: "none", recenter: false, groundShadow: false, brightness: 0.9, keepFlat: true, walkable: true },
      map: { clearing: [126.6369, 37.3935, 126.6394, 37.3955], groupedFeatureIds: [3128958850] },
    },
    {
      id: "art-center",
      facts: ["2018년 11월에 문을 연 클래식 음악 공연장이에요", "건물은 지휘자의 손 모양에서 아이디어를 얻었어요", "바다와 맞닿은 송도의 대표 공연장이에요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "아트센터인천",
      englishName: "ARTS CENTER INCHEON",
      caption: "2018 개관 · 콘서트홀",
      center: [126.62612, 37.39323],
      height: 43,
      camera: { zoom: 17.5, pitch: 64, bearing: 235 },
      // AI 생성이 아니라 tools/make_art_center.py 로 만든 모델입니다(사진·OSM 바닥 모양 참고). 실제 미터 좌표라 크기·방향을 건드리지 않습니다.
      // 유리 로비와 손바닥처럼 튀어나온 꼭대기는 북동쪽 광장을 향해요. 카메라는 그쪽(북동)에서 바다 쪽을 봐요.
      model: { url: "./assets/art-center/art-center.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: {
        clearing: [126.6255, 37.3927, 126.6268, 37.3938],
        // 지도에서는 1 km 북쪽의 다른 건물과 한 덩어리로 묶여 있습니다.
        groupedFeatureIds: [3767140910],
      },
    },
    {
      id: "songdo-tidalflat",
      facts: ["바닷물이 들고 나는 넓은 진흙 땅이에요", "도시를 만들려고 바다를 메운 뒤 남은 갯벌을 습지보호지역으로 지켜요", "2014년 국제 보호 습지(람사르 습지)가 됐고, 봄마다 저어새가 찾아와요"],
      checkin: { radiusM: 250, center: [126.64122, 37.41223], name: "아암도 해안공원" },
      chapter: "songdo",
      name: "송도 갯벌",
      englishName: "SONGDO TIDAL FLAT",
      caption: "2014 · 람사르 습지",
      center: [126.6409, 37.4120],
      height: 6,
      camera: { zoom: 17.2, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 갯고랑·아암도·칠면초·저어새 무리. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/songdo-tidalflat/songdo-tidalflat.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.639324, 37.411044, 126.642605, 37.413565], site: [[[126.639536,37.41336],[126.63938,37.413137],[126.639324,37.412875],[126.639324,37.41173],[126.63938,37.411468],[126.639576,37.411218],[126.639883,37.411093],[126.640218,37.411044],[126.641739,37.411044],[126.642141,37.41112],[126.642426,37.411276],[126.642605,37.411681],[126.642605,37.412924],[126.642515,37.413218],[126.642314,37.413422],[126.641727,37.413565],[126.640324,37.413565],[126.639788,37.413489]]] },
    },
    {
      id: "munhaksan",
      facts: ["인천의 옛 이름 '미추홀'이 시작됐다고 전해지는 산이에요", "옛날 비류가 이곳에 나라를 세웠다는 이야기가 전해져요", "꼭대기에 봉수대가 있었고, 오랫동안 군사 지역이었다가 2015년에 다시 열렸어요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "문학산",
      englishName: "MUNHAKSAN",
      caption: "미추홀 · 인천의 시작",
      center: [126.6773, 37.43151],
      height: 30,
      camera: { zoom: 17.0, pitch: 55, bearing: 10 },
      // 코드로 직접 만든 모델 (tools/make_map_from_walk.py). 걸어보기 장면의 꼭대기 마당·데크·성벽·역사관을 오려 왔어요.
      model: { url: "./assets/munhaksan/munhaksan-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.676156, 37.430662, 126.67853, 37.432349], site: [[[126.6764,37.432252],[126.676258,37.432061],[126.676156,37.43174],[126.676254,37.43129],[126.676254,37.431025],[126.676392,37.430788],[126.676583,37.430711],[126.67736,37.430662],[126.678165,37.430866],[126.678376,37.431005],[126.67853,37.431789],[126.678437,37.43199],[126.678331,37.432074],[126.678047,37.4322],[126.677648,37.432301],[126.677254,37.432275],[126.676632,37.432349]]], hideFeatureIds: [23491010] },
      // 걸어 보기: 코드로 만든 문학산 꼭대기 장면 (tools/make_walk_munhaksan.py, 사진을 눈으로 보고 맞춘 어림 모형)
      // 산허리 쉼터 → 콘크리트 산길(또는 나무 계단) → 문학산성 성벽 → 꼭대기 마당(표지석·봉수대·우물·역사관) → 남쪽 전망 데크
      walk: {
        model: { url: "./assets/walk/munhaksan.glb?v=20261223d", parts: "./assets/walk/munhaksan-movers.glb?v=20261223d", brightness: 0.95 },
        start: "start",
        ambience: "산꼭대기 바람 새소리",
        neighbors: [{ id: "munhak-stadium", at: [560, -270] }],   // 꼭대기에서 내려다보이는 문학경기장(실제로는 동쪽으로 약 1.2 km — 보이게 당겨 놓았어요)
        fragments: [
          { spot: "f-foot", title: "문학산 아래 옛 고을", text: "문학산 아래는 옛 인천 고을의 중심이었어요. 인천은 1459년에 도호부로 올라갔고, 산 아래 관아에서 부사가 고을을 다스렸어요.", michu: "산길도 있고 나무 계단도 있어. 어느 쪽으로 올라갈까?" },
          { spot: "f-fort", title: "돌로 두른 문학산성", text: "문학산 꼭대기 둘레에는 돌로 쌓은 산성이 있어요. 납작하게 다듬은 돌을 촘촘히 쌓았고, 지금은 동쪽과 남동쪽에 성벽이 많이 남아 있어요. 1986년에 인천시 기념물이 되었어요.", michu: "돌을 하나하나 손으로 쌓았대. 무너진 데도 있네!" },
          { spot: "f-gate", title: "미추홀이 시작된 산", text: "문학산은 인천의 옛 이름 '미추홀'이 시작됐다고 전해지는 산이에요. 그 이름은 지금도 '미추홀구'로 남아 있어요.", michu: "미추홀… 내 이름이랑 닮았지?" },
          { spot: "f-mark", title: "비류 이야기", text: "옛날 비류가 이곳에 나라를 세웠다는 이야기가 전해져요. 비류는 백제를 세운 온조의 형이에요.", michu: "바다와 들이 한눈에 보이는 자리야!" },
          { spot: "f-well", title: "성안의 우물 비류정", text: "조선 시대 역사책 《동사강목》에는 이 성안에 '비류정'이라는 우물이 있다고 적혀 있어요. 산성에서 오래 버티려면 마실 물이 꼭 필요했어요. 여기 우물은 이야기를 떠올리며 만든 어림 모습이에요.", michu: "산꼭대기에서도 물이 나왔다니!" },
          { spot: "f-beacon", title: "연기와 불로 전한 소식", text: "문학산 꼭대기에는 조선 시대 봉수대가 있었어요. 낮에는 연기, 밤에는 불을 피워 소식을 전했어요. 지금은 남아 있지 않아서 어림으로 되살려 보았어요.", michu: "저 연기 보여? 멀리서도 잘 보이겠지!" },
          { spot: "f-wall", title: "다시 열린 꼭대기", text: "문학산 꼭대기는 군부대가 있어서 약 50년 동안 오를 수 없었어요. 2015년 10월에 시민에게 다시 열렸고, 옛 군부대 건물을 고쳐 문학산역사관을 만들었어요.", michu: "드디어 우리도 꼭대기에 올라왔네!" },
          { spot: "f-loop", title: "배꼽산이라는 별명", text: "꼭대기에 봉수대가 있던 모습이 배꼽 같다고 해서 '배꼽산'이라고도 불렀어요. 학이 날개를 펴고 앉은 모습 같아서 '문학산'이라는 이름이 붙었다고도 해요. 높이는 200m가 조금 넘어요.", michu: "배꼽산! 이름이 너무 귀여워!" },
          { spot: "f-deck", title: "전망 데크에서", text: "남서쪽으로는 송도국제도시와 바다가, 북쪽으로는 인천 시내가 내려다보여요. 옛날에는 이 산 아래까지 바닷물이 가까이 들어왔어요.", michu: "옛날 사람들은 여기서 어디까지 보였을까?" },
        ],
      },
    },
    {
      id: "neungheodae",
      facts: ["백제 사신들이 중국으로 떠나던 나루터가 있던 곳으로 전해져요", "고구려에 막힌 육지 길 대신 바닷길로 산둥반도까지 오갔어요", "1988년 연못과 정자를 갖춘 작은 공원이 되었고, 인천시 기념물로 지정되었어요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "능허대",
      englishName: "NEUNGHEODAE",
      caption: "372 · 백제 사신의 나루",
      center: [126.64326, 37.42266],
      height: 8,
      camera: { zoom: 18.0, pitch: 58, bearing: 20 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 연못 윤곽은 OpenStreetMap, 언덕 높이와 정자·숲은 어림값입니다.
      model: { url: "./assets/neungheodae/neungheodae.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.642568, 37.422254, 126.643828, 37.4233], site: [[[126.642701,37.423211],[126.64263,37.423137],[126.642593,37.42302],[126.642607,37.422769],[126.642568,37.422512],[126.642648,37.422349],[126.642784,37.42228],[126.64297,37.422254],[126.643304,37.422287],[126.643566,37.422282],[126.643695,37.42232],[126.643775,37.422426],[126.643828,37.422716],[126.643754,37.423101],[126.643706,37.42319],[126.643561,37.423255],[126.643041,37.4233],[126.642871,37.423278]]] },
    },
    {
      id: "central-park",
      facts: ["2009년에 문을 연 우리나라 첫 해수공원이에요", "길이 약 1.8km의 수로에 바닷물을 끌어와 채웠어요", "수로를 따라 수상택시가 다녀요"],
      checkin: { radiusM: 700, center: [126.63612, 37.39346] },   // 공원이 서쪽 수로부터 동쪽 호수까지 1.4 km 라 한가운데를 기준으로 넓게 (웨스트·이스트보트하우스 어느 끝에서도 열려요)
      chapter: "songdo",
      name: "송도 센트럴파크",
      englishName: "SONGDO CENTRAL PARK",
      caption: "2009 · 우리나라 첫 해수공원",
      center: [126.63046, 37.39391],
      height: 6,
      camera: { center: [126.6362, 37.3936], zoom: 16, pitch: 55, bearing: -12 },
      // 코드로 직접 만든 모델 (tools/make_central_park.py). 위치는 수상택시를 타는 웨스트보트하우스 기준입니다.
      // parts: 배·분수 물줄기처럼 움직이는 조각. 지도에서는 제자리에 붙고, 걸어 보기에서 움직여요.
      model: { url: "./assets/central-park/central-park.glb?v=20261212q3", parts: "./assets/central-park/central-park-movers.glb?v=20261212q3", city: "./assets/walk/centralpark-city.glb?v=20261223c", detail: "./assets/central-park/central-park-detail.glb?v=20261212q3", map: "./assets/central-park/central-park-map.glb?v=20261212q3", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95, extentM: 1280 },
      // map: 지도에서 멀리 볼 때 쓰는 가벼운 모형(원래 모형+움직이는 조각을 합쳐 줄인 것, tools/map_lod.py). 가까이(확대 17 이상) 가면 원래 모형을 그려요.
      // extentM: 공원이 기준점(서쪽 웨스트보트하우스)에서 동쪽으로 1.3 km 까지 이어져요. 확대해서 동쪽 호수만 볼 때도 공원이 사라지지 않게.
      // 걸어 보기(walk-3d.js): 복원한 뒤 랜드마크 카드에서 '걸어 보기'를 누르면 공원 안을 미추와 걸으며 기억 조각을 찾아요.
      // spot 은 tools/make_central_park.py 가 움직이는 조각 파일(extras.spots)에 적어 둔 자리 이름입니다.
      walk: {
        // 지도 모형과 같은 공원에서 나무만 잎이 달린 나무로 바꿔 심은 걷기 전용 모형 (FOLIAGE=1 make_central_park.py)
        model: { url: "./assets/walk/centralpark.glb?v=20261222f", parts: "./assets/central-park/central-park-movers.glb?v=20261212q3", city: "./assets/walk/centralpark-city.glb?v=20261223c", detail: "./assets/central-park/central-park-detail.glb?v=20261212q3", brightness: 0.95 },
        start: "start",
        startShift: [8, -2],   // 첫 화면: 바로 왼쪽 큰 나무가 화면을 덮지 않게 시작 자리를 물가 길 앞쪽으로 조금
        crowd: 2,   // 산책로 하나에 사람을 2명씩 더 세워 북적이게 (휴대폰은 1명) — walk-3d.js addCrowd
        crowdLines: "./assets/central-park/crowd-lines.json?v=20261207c",   // 공원 곳곳 산책로에 더 세울 사람 자리 (tools/make_park_crowd.py)
        // 걸어 보기 때 둘레에 함께 세우는 랜드마크 (실제 자리)
        neighbors: [{ id: "tribowl", sink: 1.8 }, "gtower", { id: "writing-museum", sink: 0.08 }, "art-center", "city-museum", "posco-tower"],   // 문자박물관 바닥판이 공원 땅과 같은 높이(2 cm 위)가 되게
        // 탐험 수첩(walk-note.js): 스탬프 투어·송도 이야기 안내판·사진 명소·공원 체험·그때와 지금.
        // at 은 [x, z] 장면 좌표(m, 웨스트보트하우스 기준)예요. 글의 사실은 이 파일의 facts·fragments 와 data/story.js 에서 가져왔어요.
        notebook: {
          title: "📒 센트럴파크 탐험 수첩", storyLabel: "송도 이야기", activityTitle: "🎈 공원 체험", stampDone: "스탬프 투어 완주! 송도 랜드마크 박사가 됐어!", michu: "도장대·안내판·📷 표시를 찾아다녀 봐!",
          intro: "공원을 걸으며 도장, 이야기, 사진, 체험을 모아 보세요.",
          stamps: [
            { id: "tribowl", name: "트라이볼", at: [349.2, -75.2], info: "트라이볼은 공연·전시·축제가 열리는 복합문화예술공간이에요. 이름은 셋(Tri)과 그릇(Bowl)을 합친 말이에요.", q: "트라이볼의 세 그릇이 상징하는 곳이 아닌 곳은 어디일까요?", options: ["송도", "영종", "청라", "강화"], answer: 3, hint: "인천경제자유구역 세 곳을 떠올려 봐!", michu: "정답이야! 세 그릇은 송도·영종·청라를 뜻해." },
            { id: "gtower", name: "G타워", at: [389.1, -179.5], info: "G타워는 지상 33층, 높이 약 146m예요. 인천경제자유구역청과 녹색기후기금(GCF) 사무국이 있어요.", q: "G타워 이름의 G가 뜻하는 말이 아닌 것은 무엇일까요?", options: ["Green(초록)", "Game(게임)", "Global(세계)", "Growth(성장)"], answer: 1, hint: "G는 Green·Global·Growth를 뜻해!", michu: "맞았어! 초록, 세계, 성장을 뜻하는 G야." },
            { id: "city-museum", name: "인천도시역사관", at: [496.9, 78.8], info: "인천도시역사관은 인천이 작은 항구에서 큰 도시로 자라 온 역사를 보여 주는 곳이에요.", q: "이 건물은 어떤 행사 때 지었을까요?", options: ["2002 월드컵", "1988 서울 올림픽", "2009 인천세계도시축전", "2014 인천 아시안게임"], answer: 2, hint: "센트럴파크가 문을 연 해와 같아!", michu: "딩동댕! 2009 인천세계도시축전 때 지은 건물이야." },
            { id: "writing-museum", name: "국립세계문자박물관", at: [675.4, 2.5], info: "국립세계문자박물관은 2023년 6월에 문을 열었어요. 세계에서 세 번째로 문을 연 문자 전문 박물관이에요.", q: "이 박물관 건물은 무엇을 펼친 모양일까요?", options: ["흰 두루마리", "부채", "돛", "우산"], answer: 0, hint: "글씨를 쓰는 긴 종이를 떠올려 봐!", michu: "정답! 흰 두루마리를 펼친 모양이야." },
            { id: "posco-tower", name: "포스코타워-송도", at: [1143, 425.3], info: "저기 가장 높은 건물이 포스코타워-송도예요. 2014년에 완공했고, 처음 이름은 '동북아무역타워'였어요.", q: "포스코타워-송도는 몇 층일까요?", options: ["33층", "50층", "68층", "100층"], answer: 2, hint: "높이가 305m나 되는 건물이야!", michu: "맞아! 지상 68층, 높이 305m야." },
          ],
          stories: [
            { id: "y1994", year: "1994년", at: [-130.3, 9.5], title: "바다를 메우기 시작했어요", text: "송도국제도시는 원래 바다와 갯벌이었어요. 1994년부터 바다를 메워 땅을 만들기 시작했어요.", michu: "우리가 서 있는 이 땅도 옛날엔 바닷속이었대!" },
            { id: "y2003", year: "2003년", at: [65.7, -24.8], title: "우리나라 첫 경제자유구역", text: "2003년에 송도는 우리나라 첫 경제자유구역이 되었어요. 송도, 영종, 청라 세 곳을 묶어 세계와 일하는 도시로 만들기로 했어요.", michu: "바다 위에 도시라니, 그때는 꿈같은 이야기였대." },
            { id: "y2009", year: "2009년", at: [206.4, -62.6], title: "센트럴파크가 문을 열었어요", text: "2009년에 센트럴파크가 문을 열었어요. 바닷물을 끌어와 수로를 채운 우리나라 첫 해수공원이에요.", michu: "바다를 메운 땅에 바다를 다시 들여놓은 셈이야!" },
            { id: "y2014", year: "2014년", at: [667, 34], title: "남은 갯벌을 지켜요", text: "도시를 만들고 남은 송도 갯벌은 습지보호지역으로 지켜요. 2014년에 국제 보호 습지(람사르 습지)가 되었고, 봄마다 저어새가 찾아와요.", michu: "새 땅을 얻으면서 갯벌을 잃었다는 것도 잊지 말자." },
          ],
          photos: [
            { id: "bridge", name: "다리 위", at: [75.5, -56.3], y: 3.2, text: "다리 위에서 수로와 빌딩 숲을 함께 담았어요." },
            { id: "tribowl", name: "트라이볼 앞", at: [336.6, -87.8], text: "세 그릇 모양의 트라이볼을 담았어요." },
            { id: "gale", name: "게일브릿지", at: [713.9, 127.8], y: 2.6, text: "호수를 가로지르는 게일브릿지에서 찍었어요." },
            { id: "hanok", name: "경원재 앞", at: [631.3, 232.1], text: "기와지붕 한옥 호텔 경원재를 담았어요." },
          ],
          deer: { id: "deer", name: "사슴 농장", at: [774.8, 165.6], title: "🦌 사슴 농장", text: "공원 안에는 사슴을 가까이에서 볼 수 있는 사슴 농장이 있어요. 게임 속 사슴에게 풀잎을 건넸어요.", michu: "진짜 공원에서는 안내판에 적힌 약속을 꼭 지키자!" },
          activities: [
            { id: "taxi", name: "수상택시 타고 건너편 정류장에서 내리기" },
            { id: "kayak", name: "카약 타기" },
            { id: "deer", name: "사슴에게 풀잎 주기" },
            { id: "timeline", name: "그때와 지금 보기" },
          ],
          // show: 그 장면에서 보여 줄 것 ("all" 또는 층 이름 목록: park·ground·city·nb:랜드마크id), past: 대신 깔 옛 땅("1994" 갯벌, "2003" 메운 땅)
          timeline: [
            { year: "1994년", title: "1994년 · 바다와 갯벌", text: "송도는 원래 바다와 갯벌이었어요. 1994년부터 이 바다를 메우기 시작했어요.", michu: "빌딩도 공원도 없어. 온통 갯벌이야!", show: [], past: "1994" },
            { year: "2003년", title: "2003년 · 바다를 메운 땅", text: "바다를 메워 넓은 땅이 생겼어요. 2003년에 송도는 우리나라 첫 경제자유구역이 되었어요.", michu: "이 빈 땅 위에 도시를 짓기 시작했어.", show: [], past: "2003" },
            { year: "2009년", title: "2009년 · 공원이 문을 열었어요", text: "2009년에 센트럴파크가 문을 열었어요. 트라이볼(2010년), G타워(2013년), 포스코타워-송도(2014년), 아트센터인천(2018년), 국립세계문자박물관(2023년)은 아직 없었어요.", michu: "막 문을 연 공원이야. 둘레가 지금보다 훨씬 허전하지?", show: ["park", "ground", "city", "nb:city-museum"] },
            { year: "지금", title: "지금 · 빌딩 숲 속 해수공원", text: "지금은 높은 빌딩 숲 한가운데에 넓은 공원이 있어요. 수로에는 바닷물이 흐르고 수상택시가 다녀요.", michu: "갯벌이 도시가 되기까지, 긴 시간 여행이었지?", show: "all" },
          ],
        },
        fragments: [
          { spot: "intake", title: "바닷물이 흐르는 수로", text: "센트럴파크 수로에는 바닷물이 흘러요. 바닷물을 끌어와 만든 우리나라 첫 해수공원이에요.", michu: "물가에 서 보면 짭조름한 바다 냄새가 날 거야!" },
          { spot: "fish", title: "바닷물고기가 사는 수로", text: "수로의 바닷물은 공원에서 약 4km 떨어진 곳에서 끌어와 세 단계에 걸쳐 깨끗하게 거른 물이에요. 그래서 수로에는 숭어, 우럭, 망둑어 같은 바닷물고기가 살아요. 수로에 담긴 물은 무려 9만 톤쯤 돼요.", michu: "계단에 앉아서 물속을 봐! 숭어가 휙 지나갈지도 몰라." },
          { spot: "boathouse", title: "웨스트보트하우스", text: "이곳에서 수상택시를 타요. 배를 타고 수로를 따라가며 공원을 구경할 수 있어요.", michu: "저기 지나가는 배 보여? 저게 수상택시야!" },
          { spot: "rabbit", title: "토끼섬", text: "호수의 작은 섬에는 토끼들이 살아서 '토끼섬'이라고 불러요. 수로의 작은 섬들은 우리나라 남쪽 바다의 섬들(다도해)을 본떠 만들었어요.", michu: "깡총깡총! 섬에 사는 토끼들이 보이니?" },
          { spot: "bridge", title: "다리 위에서 본 공원", text: "센트럴파크라는 이름은 미국 뉴욕의 센트럴파크에서 따왔어요. 높은 빌딩 숲 한가운데에 넓은 공원이 있는 모습이 닮았어요.", michu: "다리 위에 오르니 빌딩 숲이 한눈에 보여!" },
          { spot: "lawn", title: "축구장 50개보다 넓은 공원", text: "센트럴파크는 넓이가 약 37만㎡로, 축구장이 50개 넘게 들어갈 만큼 넓어요. 수로를 따라 잔디밭, 꽃밭, 소나무 산책길 같은 여러 정원이 이어져 있어요.", michu: "돗자리 펴고 소풍하는 사람들 보여? 나도 잔디에서 뒹굴고 싶다!" },
          { spot: "canoe", title: "투명 카약과 카누", text: "공원 동쪽 이스트보트하우스에서는 카누와 투명 카약 같은 배를 빌려 직접 노를 저어 볼 수 있어요. 투명 카약은 배가 유리처럼 비쳐서 물 위에 떠 있는 기분이 들어요.", michu: "저기 투명한 배 보여? 탄 사람 다리까지 다 비쳐!" },
          { spot: "landfill", title: "바다를 메워 만든 땅", text: "송도국제도시는 원래 바다와 갯벌이었어요. 1994년부터 바다를 메워 땅을 만들었고, 2003년에 우리나라 첫 경제자유구역이 되었어요. 센트럴파크도 바다를 메운 땅 위에 만든 공원이에요.", michu: "우리가 밟고 있는 이 땅도 옛날엔 바닷속이었대! 다리 너머 빌딩들도 다 그래." },
          { spot: "deer", title: "사슴 농장", text: "공원 안에는 사슴을 가까이에서 볼 수 있는 사슴 농장도 있어요.", michu: "쉿, 사슴들이 놀라지 않게 살금살금!" },
          { spot: "hanok", title: "경원재, 우리나라에서 가장 큰 한옥 호텔", text: "빌딩 숲 사이 기와지붕은 2015년 5월에 문을 연 한옥 호텔 '경원재'예요. 우리나라에서 가장 큰 한옥 호텔로, 전통 건축 명장들이 함께 지었어요. 이름은 고려 시대 인천의 옛 이름 '경원부'에서 따왔는데, '경사를 불러오는 고을'이라는 뜻이에요.", michu: "빌딩 사이에 기와지붕이라니, 옛날과 지금이 한자리에 있네!" },
          { spot: "gale", title: "호수를 건너는 게일브릿지", text: "넓은 호수를 가로지르는 이 다리는 '게일브릿지'예요. 송도 개발에 참여한 미국 게일 인터내셔널의 스탠 게일 회장은 뉴욕 센트럴파크 같은 세계적인 공원을 만들자는 뜻으로 이 공원을 만들었어요.", michu: "다리 한가운데서 보면 호수가 양쪽으로 쫙 펼쳐져!" },
          { spot: "pavilion", title: "동북쪽 언덕과 정자", text: "센트럴파크는 우리 땅처럼 동북쪽은 높고 남서쪽은 낮게 만들었어요. 높은 동북쪽에는 숲길과 메타세쿼이아 길이 있고, 언덕 위에는 쉬어 가는 정자가 있어요.", michu: "언덕 위 정자에 앉으면 공원이 한눈에 내려다보여!" },
        ],
      },
    },
    {
      id: "city-museum",
      facts: ["인천이 작은 항구에서 큰 도시로 자라 온 역사를 보여 주는 곳이에요", "층마다 근대 도시, 인천 모형, 인천경제자유구역 모형을 전시해요", "2009 인천세계도시축전 때 지은 건물을 쓰고 있어요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "인천도시역사관",
      englishName: "INCHEON CITY HISTORY MUSEUM",
      caption: "인천의 기억을 모은 집",
      center: [126.63595, 37.39281],
      height: 24,
      camera: { zoom: 18.0, pitch: 58, bearing: -20 },
      // 코드로 직접 만든 모델 (tools/make_city_museum.py). 사진·항공사진을 보고 만들었어요: 얕게 접힌 큰 판 지붕, 얼룩말 무늬 차양벽, 남쪽 유리 상자, 정문 캐노피.
      // 위치는 항공사진의 지붕에 맞췄습니다(치수는 사진으로 잰 어림값).
      model: { url: "./assets/city-museum/city-museum.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      // 지도 건물(OpenFreeMap): 역사관은 높이 5 m 건물 여러 채와 한 feature 로 묶여 있고, 윤곽도 실제보다 북서쪽으로 약 25 m 어긋나 있어요.
      // 그 feature 를 숨기고, 이 범위 밖의 다른 건물(관광안내소 등)은 다시 그립니다.
      map: { clearing: [126.63535, 37.39258, 126.63623, 37.39328], groupedFeatureIds: [3128958850] },
    },

    // ---- 아래 랜드마크는 3D 모델을 기다리는 자리입니다. -----------------------
    // GLB 가 준비되면 model: null 을 { url: "./assets/<id>/<파일>.glb" } 로 바꾸세요.
    // center 는 OpenStreetMap 검색으로 얻은 대표 지점입니다. 모델을 심을 때 건물 중심에 맞게
    // 미세 조정하고(offsetMeters, headingDeg), 필요하면 map.clearing 으로 지도 건물을 가리세요.
    {
      id: "jemulpo-club",
      facts: ["1901년 인천에 살던 외국인들의 사교 모임 장소로 지어졌어요", "'구락부'는 클럽(club)을 한자 소리로 옮긴 말이에요", "여러 나라가 함께 쓰던 각국 조계의 언덕에 있어요"],
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "제물포구락부",
      englishName: "JEMULPO CLUB",
      caption: "1901 · 개항기 외국인 사교장",
      center: [126.62255, 37.47464],
      height: 16,
      camera: { zoom: 18.4, pitch: 62, bearing: 70 },
      model: { url: "./assets/jemulpo-club/jemulpo-club-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.622233, 37.474415, 126.62289, 37.474955], groupedFeatureIds: [4689259600, 10683119630] },
      // 걸어 보기: 차이나타운·자유공원 장면을 같이 써요(자유공원 남쪽 계단 아래). 이 조각은 '제물포구락부'에 저장돼요.
      walk: { scene: "paeru", start: "p-club-start", startLook: "p-club", startPitch: .15, startDistance: 5.8, ambience: "산 공원 새소리 바람", fragments: [
        { spot: "p-club", title: "제물포구락부", text: "1901년에 지은 2층 벽돌 건물이에요. 개항 뒤 인천에 살던 미국·영국·독일·프랑스 같은 여러 나라 사람들이 모여 친목을 나누던 사교 클럽이었어요. 지금은 시민을 위한 문화 공간이에요.", michu: "'구락부'는 '클럽'을 옛날에 부르던 말이래!" },
      ] },
    },
    {
      id: "jajang-museum",
      facts: ["옛 중국 음식점 '공화춘' 건물을 고쳐 만든 박물관이에요", "짜장면은 중국 산둥 지방 음식이 한국식으로 바뀐 것이에요", "옛 청국 조계였던 인천 차이나타운에 있어요"],
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "짜장면박물관",
      englishName: "GONGHWACHUN",
      caption: "옛 공화춘 · 차이나타운",
      center: [126.61818, 37.47484],
      height: 11,
      camera: { zoom: 18.4, pitch: 62, bearing: -71 },
      model: {
        url: "./assets/jajang-museum/jajang-museum.glb?v=20261208cl", shine: "glass",
        fit: "footprint",
        footprint: [29, 17],
        headingDeg: -71,
        offsetMeters: [3, 5],
        brightness: 0.85,
      },
      map: { clearing: [126.61797, 37.47468, 126.61846, 37.47508], groupedFeatureIds: [4689259600, 10683119630] },
    },
    {
      id: "dapdong",
      facts: ["1897년에 처음 완성되고 1937년에 지금 모습으로 고쳐 지었어요", "붉은 벽돌로 지은 로마네스크 양식 성당이에요", "앞쪽에 종탑 세 개가 서 있어요"],
      checkin: { radiusM: 120 },
      chapter: "port",
      name: "답동성당",
      englishName: "DAPDONG CATHEDRAL",
      caption: "1897 · 붉은 벽돌 성당",
      // 성당 건물 윤곽(동서 약 49m × 폭 약 20m)의 한가운데. OpenFreeMap 건물 윤곽으로 위치와 방향을 잡았습니다.
      center: [126.629946, 37.471093],
      height: 36,
      camera: { zoom: 17.8, pitch: 60, bearing: 50 },
      // 지도 모형은 걸어보기와 같은 설계(tools/make_map_from_walk.py → tools/dapdong_cathedral.py). 정면(종탑)이 서쪽을 봅니다.
      model: { url: "./assets/dapdong/dapdong-map.glb?v=20261223f", fit: "none", recenter: false, headingDeg: 6.6, brightness: 0.95 },
      // 지도에 그려지는 회색 성당 상자를 숨깁니다. (여러 건물이 한 id 로 묶여 있어 범위로 지정)
      map: { clearing: [126.628464, 37.470825, 126.630364, 37.471679], site: [[[126.628464,37.471144],[126.628516,37.470903],[126.628655,37.470825],[126.628816,37.470853],[126.628898,37.470943],[126.628948,37.470956],[126.630041,37.470825],[126.630344,37.47088],[126.630364,37.471137],[126.630126,37.471302],[126.630117,37.471354],[126.630166,37.471451],[126.629916,37.471587],[126.629573,37.471661],[126.629369,37.471679],[126.628826,37.47159],[126.62874,37.471603],[126.628529,37.471338]]], groupedFeatureIds: [56445860] },
      // 걸어 보기: 우현로 길가에서 2023년에 새로 꾸민 계단식 광장을 올라 성당 안까지. tools/make_walk_dapdong.py (성당은 tools/dapdong_cathedral.py)
      walk: {
        start: "start", startLook: "towers", startPitch: .1, startDistance: 6,
        ambience: "성당 종소리 공원 새들 사람들",
        // 먼 풍경은 차이나타운 장면의 것을 이 장면 좌표로 옮겨 써요: harborAt = [x, z, 돌림, 높이]. harborCut 안의 먼 땅은 비우고, harborDrop 안에 걸친 먼 건물은 통째로 빼요.
        model: { url: "./assets/walk/dapdong.glb?v=20261219k", parts: "./assets/walk/dapdong-movers.glb?v=20261219k", harbor: "./assets/walk/harbor.glb?v=20261219a", harborMap: "./assets/walk/harbor-map.webp?v=20261216b",
          harborAt: [-1080.9217, -364.3913, 0.1158, -24.73], harborCut: [[-125.25, -82.0], [64.0, -82.0], [64.0, 62.0], [-88.0, 62.0], [-163.07, 21.5]], harborDrop: [[-124.2, -80.5], [-161.22, 20.8], [-87.62, 60.5], [62.5, 60.5], [62.5, -80.5]], port: "dapdong", brightness: 1 },
        fragments: [
          { spot: "stairs", title: "답동 언덕", text: "성당은 '답동'이라는 동네의 언덕 위에 있어요. 옛날 이 근처에 논이 많아 '논골'이라 불렀는데, 그 이름을 한자로 바꾼 것이 '답동'이라고 전해져요.", michu: "계단 끝까지 올라가 보자! 언덕 위라서 탑이 훨씬 높아 보여." },
          { spot: "plaza", title: "광장과 십자가의 길", text: "성당 앞을 가리던 건물을 없애고 2023년에 넓은 광장과 잔디밭을 만들었어요. 광장에는 예수가 십자가를 지고 걸어간 이야기를 14장면으로 새긴 청동 조각이 있어요.", michu: "청동 조각을 하나씩 따라가 볼까? 모두 14개래!" },
          { spot: "harbor", title: "항구 도시의 첫 성당", text: "1883년 제물포 항구가 열리자 인천에는 여러 나라 사람과 배가 드나들었어요. 1889년 빌렘 신부가 인천의 첫 천주교 성당 공동체를 만들고, 이듬해 이 언덕 땅을 마련했어요.", michu: "저 아래 신포시장 너머가 옛 항구 쪽이야! 큰 배들이 들어오던 곳이지." },
          { spot: "memorial", title: "민주주의를 바란 사람들", text: "1970~80년대에 민주주의를 바라는 사람들이 이 성당과 앞쪽 가톨릭회관에 모여 목소리를 냈어요. 광장의 기념비는 그 시간을 기억하려고 세운 거예요.", michu: "기념비에 새겨진 글씨를 천천히 읽어 보자." },
          { spot: "towers", title: "세 개의 탑", text: "성당 정면에는 가운데 큰 탑과 양옆의 작은 탑, 모두 세 개의 탑이 있어요. 탑 꼭대기마다 작은 돌기둥 8개가 팔각형 지붕을 받치고 있어요.", michu: "탑 꼭대기를 올려다봐! 작은 기둥들이 빙 둘러서 있어." },
          { spot: "door", title: "아치 문과 장미창", text: "이 성당은 둥근 아치가 많은 '로마네스크' 양식으로 지었어요. 정문도 위쪽이 반원 모양이고, 그 위에는 꽃처럼 둥근 '장미창'이 있어요.", michu: "문 위의 동그란 창 보여? 꽃잎이 활짝 핀 것 같아!" },
          { spot: "bell", title: "지켜 낸 종", text: "1900년, 프랑스에서 만든 종 3개가 종탑에 걸렸어요. 일제강점기 끝 무렵 무기로 쓰일 뻔했지만, 임종국 신부가 '마을 비상 종으로 쓰자'고 해서 지켜 냈어요.", michu: "탑 위를 올려다봐! 저 높은 곳에 오래된 종이 있대." },
          { spot: "brick", title: "붉은 벽돌 옷", text: "처음 성당은 1897년에 완성됐어요. 신자가 늘자 옛 성당을 허물지 않고 바깥에 붉은 벽돌 벽을 새로 쌓아 넓혔고, 1937년에 지금 모습이 됐어요.", michu: "벽돌 줄을 따라가 봐! 한 장 한 장 쌓아 올린 거야." },
          { spot: "rearwall", title: "전쟁을 견딘 성당", text: "1950년 6·25 전쟁 때 성당도 일부가 부서졌지만, 큰 모습은 그대로 견뎌 냈어요. 옛 모습을 잘 간직한 덕분에 1981년 나라가 지키는 '사적'이 되었어요.", michu: "뒤쪽 담장에 담쟁이덩굴이 가득해! 오래된 이야기가 숨어 있는 것 같지?" },
        ],
      },
    },
    {
      id: "open-port-museum",
      facts: ["옛 일본 제1은행 인천지점 건물이에요", "1899년에 돌로 지었고 지붕 가운데에 둥근 돔이 있어요", "2010년에 인천개항박물관으로 문을 열었어요"],
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "인천개항박물관",
      englishName: "OPEN PORT MUSEUM",
      caption: "1899 · 옛 일본 제1은행",
      // OpenFreeMap 건물 윤곽(약 16×12m)에 위치·방향·크기를 맞췄습니다. 정면은 신포로23번길(북동쪽)을 봅니다.
      center: [126.620603, 37.47327],
      height: 9,
      camera: { zoom: 18.6, pitch: 62, bearing: -145 },
      // 위키미디어 공용 사진으로 Tripo 에서 만든 모델. assets/open-port-museum/ATTRIBUTION.md 참고.
      model: { url: "./assets/open-port-museum/open-port-museum.glb?v=20261208cl", shine: "glass", fit: "footprint", footprint: [16, 12], headingDeg: -145, brightness: 0.85 },
      // 지도에 그려지는 회색 건물 상자를 숨깁니다. (여러 건물이 한 id 로 묶여 있어 범위로 지정)
      map: { clearing: [126.620467, 37.473189, 126.620682, 37.47336], groupedFeatureIds: [187729360] },
    },
    {
      id: "hongyemun",
      facts: ["무지개처럼 둥근 문이라는 뜻이에요", "1908년 화강암을 쌓아 만들었어요", "항구 쪽과 지금의 동인천역 쪽을 이어 주었어요"],
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "홍예문",
      englishName: "HONGYEMUN",
      caption: "1908 · 무지개 돌문",
      // 홍예문로가 송학로 다리 밑을 지나는 지점. 문이 뚫린 방향을 홍예문로 방향(북북동)에 맞췄습니다.
      center: [126.626268, 37.474751],
      height: 18,
      camera: { zoom: 18.4, pitch: 62, bearing: 20 },
      // 지도 모형은 걸어보기 장면에서 오려 온 것 (tools/make_map_from_walk.py)
      model: { url: "./assets/hongyemun/hongyemun-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.625862, 37.47437, 126.62671, 37.4751], site: [[[126.625956,37.475075],[126.625896,37.474992],[126.625862,37.474814],[126.625896,37.474483],[126.625931,37.474416],[126.626018,37.474382],[126.626136,37.47437],[126.626216,37.474426],[126.626487,37.474429],[126.626601,37.474476],[126.626665,37.474555],[126.62671,37.474828],[126.626691,37.474893],[126.626617,37.474977],[126.626428,37.475082],[126.626216,37.475076],[126.62604,37.4751]]] },
      // 걸어 보기: 차이나타운·자유공원 장면을 같이 써요(자유공원 벚꽃길 동쪽 끝 → 송학로 → 홍예문 위 다리 · 양옆 돌계단 · 북쪽 절개지). tools/park_hongyemun.py
      // 조각 글의 사실 확인: 한국민족문화대백과 '홍예문', 디지털 문화유산 위키 '홍예문', 서울신문(2012-07-25). assets/walk/ATTRIBUTION.md
      walk: { scene: "paeru", start: "hy-start", startLook: "hy-gate", startPitch: .12, startDistance: 6, ambience: "산 공원 새소리 바람", fragments: [
        { spot: "hy-north", title: "무지개 모양 돌문, 홍예문", text: "'홍예'는 무지개라는 뜻이에요. 돌을 무지개처럼 둥글게 쌓은 문이라서 홍예문이라고 불러요. 1906년에 공사를 시작해 1908년에 완성했어요.", michu: "와, 정말 무지개처럼 둥글다!" },
        { spot: "hy-vault", title: "문 안의 붉은 벽돌", text: "문 안쪽 아래 벽은 다듬은 화강석으로 쌓고, 둥근 천장은 붉은 벽돌로 마무리했어요. 통로 폭이 4.5 m쯤이라 차가 한 대씩 지나가요.", michu: "천장을 올려다봐! 벽돌이 빼곡해." },
        { spot: "hy-cut", title: "언덕을 깎아 낸 길", text: "항구 쪽 일본인 거주지에서 만석동 쪽으로 가는 길을 내려고 언덕을 9 m쯤 깎고, 양쪽에 마름모꼴로 다듬은 돌을 쌓아 축대를 만들었어요. 공사 중에 큰 바위가 나와 일이 오래 걸렸대요.", michu: "이 돌벽을 다 하나하나 쌓았다니!" },
        { spot: "hy-top", title: "문 위를 지나는 길", text: "홍예문 위로는 송학로가 지나가요. 그래서 홍예문은 자유공원과 내동을 잇는 다리 노릇도 해요. 1960년대에는 이 난간에서 인천항과 팔미도가 보였대요.", michu: "발밑으로 차가 지나가!" },
        { spot: "hy-sign", title: "인천의 문화유산", text: "홍예문은 일본 공병대가 만들었는데, 우리나라 사람과 중국 사람 일꾼들도 공사에 함께했어요. 2002년에 인천광역시 문화유산으로 지정되었어요.", michu: "100년도 더 된 문을 지금도 쓰고 있구나." },
      ] },
    },
    {
      id: "macarthur-statue",
      facts: ["인천상륙작전을 기념해 1957년에 세웠어요", "인천상륙작전은 1950년 9월 15일에 벌어졌어요", "동상을 세우며 만국공원이 자유공원이 되었어요"],
      checkin: { radiusM: 120 },
      chapter: "port",
      name: "맥아더 장군 동상",
      englishName: "MACARTHUR STATUE",
      caption: "1957 · 자유공원",
      // 자리: OpenStreetMap node 928023057 '맥아더장군동상'. 예전 자리(126.62125, 37.47545)는 동상에서 서북서로 약 200 m 떨어진 숲이었어요.
      center: [126.62346, 37.47478],
      height: 10,
      // 동상은 월미도(서남서)를 바라봐요 — 카메라는 그 앞에서 동북동을 보며 얼굴이 보이게.
      camera: { zoom: 18.9, pitch: 62, bearing: 70 },
      // 사진을 보고 코드로 만든 모델 (tools/make_macarthur_statue.py, 2026-12-13). 청동은 금속 재질로 따로 담겨 있어요.
      model: { url: "./assets/macarthur-statue/macarthur-statue.glb?v=20261213m9", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      // 걸어 보기: 차이나타운·자유공원 장면을 같이 써요(동상은 자유공원 동쪽 끝). 이 조각은 '맥아더 장군 동상'에 저장돼요.
      walk: { scene: "paeru", start: "p-mac-start", ambience: "산 공원 새소리 바람", fragments: [
        { spot: "p-mac", title: "맥아더 장군 동상", text: "6·25 전쟁 때 인천상륙작전을 지휘한 맥아더 장군의 동상이에요. 1957년 10월 3일 개천절에 이 동상을 세우면서 공원 이름을 '자유공원'으로 바꾸었어요.", michu: "동상이 바다 쪽을 바라보고 있어. 월미도 쪽일까?" },
      ] },
    },
    {
      id: "dongincheon-station",
      facts: ["1899년 경인선이 개통할 때 '축현역'이라는 이름으로 시작했어요", "인천역 다음 역으로, 오랫동안 인천 시내의 중심이었어요", "지금 역 건물은 1989년에 백화점과 함께 지은 큰 건물이에요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "동인천역",
      englishName: "DONGINCHEON STATION",
      caption: "1899 · 축현역에서 시작",
      center: [126.631975, 37.475598],
      height: 32,
      camera: { zoom: 17.5, pitch: 60, bearing: -137 },
      // 코드로 직접 만든 모델 (tools/make_dongincheon_station.py). 지도의 건물 윤곽(약 82×42m)에 맞췄고 유리 출입구 쪽이 북광장(북동)을 봅니다.
      model: { url: "./assets/dongincheon-station/dongincheon-station.glb?v=20261223a", fit: "none", recenter: false, headingDeg: -137, brightness: 0.95 },
      map: { clearing: [126.63145, 37.47518, 126.6325, 37.47602], groupedFeatureIds: [165347460, 56445860] },
    },
    {
      id: "naedong-anglican",
      facts: ["1890년 코르프 주교가 세운 우리나라 첫 성공회 성당에서 시작됐어요", "지금의 돌 건물은 6·25 전쟁 뒤 1956년에 다시 지었어요", "이 자리에는 1891년에 문을 연 성누가병원이 있었어요"],
      checkin: { radiusM: 120 },
      chapter: "port",
      name: "내동 성공회성당",
      englishName: "NAEDONG ANGLICAN CHURCH",
      caption: "1890 · 첫 성공회 성당",
      center: [126.62747, 37.474],
      height: 19,
      camera: { zoom: 18.8, pitch: 58, bearing: 60 },
      // 코드로 직접 만든 모델 (tools/make_naedong_anglican.py). 위치는 카카오맵 기준이고, 탑이 서쪽 길을 보도록 둔 방향은 어림값입니다.
      model: { url: "./assets/naedong-anglican/naedong-anglican.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 90, brightness: 0.95 },
    },
    {
      id: "hwadojin",
      facts: ["1879년 인천 앞바다를 지키려고 쌓은 진지예요", "1882년 조선과 미국이 조약을 맺은 곳으로 오래 알려졌지만, 요즘은 자유공원 아래쪽이 그 자리로 밝혀졌어요", "지금 건물들은 옛 그림을 바탕으로 1980년대에 복원했어요"],
      checkin: { radiusM: 200 },
      chapter: "port",
      name: "화도진",
      englishName: "HWADOJIN",
      caption: "1879 · 바다를 지키던 진",
      center: [126.628842, 37.482325],
      height: 7,
      camera: { zoom: 18.6, pitch: 62, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites2.py). 되살린 화도진의 동헌·행랑·내사·사랑채. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/hwadojin/hwadojin-site.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.628367, 37.481812, 126.629391, 37.482801], site: [[[126.628477,37.482774],[126.6284,37.482676],[126.628367,37.48246],[126.628391,37.482258],[126.62837,37.482014],[126.628415,37.481896],[126.628564,37.481831],[126.62882,37.481812],[126.629019,37.481833],[126.629256,37.481899],[126.629315,37.481948],[126.629354,37.48203],[126.629391,37.482396],[126.629365,37.482523],[126.629282,37.482695],[126.629223,37.482746],[126.629114,37.482779],[126.628575,37.482801]]] },
    },
    {
      id: "baedari",
      facts: ["헌책방이 모여 있는 오래된 책방 골목이에요", "가난하던 시절, 학생들이 싼값에 책을 구하던 곳이에요", "노란 책방 '한미서점'은 드라마에도 나왔어요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "배다리 헌책방 골목",
      englishName: "BAEDARI BOOK STREET",
      caption: "헌책방 골목",
      center: [126.63665, 37.47266],
      height: 9,
      // 길 건너 남쪽 줄에 가리지 않게, 동쪽 횡단보도 쪽에서 금곡로를 따라 서쪽으로 내려다봐요.
      camera: { center: [126.6366, 37.47263], zoom: 19.3, pitch: 62, bearing: -75 },
      // 코드로 직접 만든 모델 (tools/make_baedari.py, AI 생성 아님). 금곡로 북쪽 책방 줄(집현전·아벨·한미·삼성서림)과
      // 길 건너 남쪽 줄을 OSM 바닥 모양 그대로 실제 미터로 세웠고, 길·인도·전봇대까지 넣었습니다. 한미서점(금곡로 9)이 원점입니다.
      model: { url: "./assets/baedari/baedari.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.63602, 37.47239, 126.63696, 37.47276], groupedFeatureIds: [8595078220, 13667600700, 56445860, 3014365760, 5110764090, 5059631960] },
    },
    {
      id: "changyeong-school",
      facts: ["1907년 인천공립보통학교로 문을 열었어요", "1919년 인천의 3·1 운동이 이 학교 학생들에게서 시작됐어요", "붉은 벽돌로 지은 옛 교실 건물이 남아 있어요"],
      checkin: { radiusM: 200 },
      chapter: "port",
      name: "창영초등학교",
      englishName: "CHANGYEONG SCHOOL",
      caption: "1907 · 인천 3·1 운동의 시작",
      center: [126.639445, 37.47184],
      height: 10,
      camera: { zoom: 18.2, pitch: 62, bearing: 0 },
      // tools/make_changyeong_school.py 가 OSM 윤곽(88.4m × 11.3m)과 사진을 보고 코드로 지은 모델(실제 미터, 정면 남남서). 축대·스탠드·정원·모래 운동장까지 함께 있어요. assets/changyeong-school/ATTRIBUTION.md 참고.
      model: { url: "./assets/changyeong-school/changyeong-school.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.63928, 37.47174, 126.63962, 37.47196], groupedFeatureIds: [8595078220] },
    },
    {
      id: "sudoguksan-museum",
      facts: ["1960~70년대 달동네의 생활을 그대로 꾸며 놓은 박물관이에요", "실제 달동네가 있던 산꼭대기에 2005년에 문을 열었어요", "2026년에 더 크게 고쳐 지어 다시 문을 열었어요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "수도국산 달동네박물관",
      englishName: "SUDOGUKSAN MUSEUM",
      caption: "2005 · 2026 재개관",
      center: [126.63914, 37.47748],
      height: 27,
      camera: { zoom: 18.3, pitch: 55, bearing: 10 },
      // 코드로 직접 만든 모델 (tools/make_sudoguksan_museum.py). 2026년 증축·재개관 뒤의 모습. 평면을 지도 윤곽에 맞췄고, 뾰족한 쐐기 벽이 남쪽을, 둥근 벽이 서쪽을 봅니다.
      model: { url: "./assets/sudoguksan-museum/sudoguksan-museum.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 90, brightness: 0.95 },
      map: { hideFeatureIds: [209909960, 209909970, 4720445550, 13710192950], clearing: [126.63885, 37.47722, 126.6394, 37.47765], groupedFeatureIds: [165347460] },
      // 걸어 보기: 지하 1층 상설전시실의 '1960~70년대 수도국산 달동네' 골목 재현 전시를 걷는 어림 장면 (tools/make_walk_daldongne.py, 코드로 만듦).
      // 가게 이름(송현상회·대지이발관·연탄가게·은율솜틀집), 공동수도, 청산학원(야학당), 표어 '오늘은 쥐 잡는 날', 물지게 체험은 신문·인천시 누리집 자료로 확인했어요.
      // 가게가 골목 어디에 있는지는 자료가 없어 자리를 어림으로 정했어요(들머리 안내판에도 적었어요). 출처: assets/walk/ATTRIBUTION.md
      walk: {
        start: "start",
        indoor: true, lowBeams: true,   // 실내: 밤·불꽃놀이 단추를 두지 않아요(빛은 extras.dusk 로 어스름하게) · 빛기둥은 천장 아래로 짧게
        ambience: "달동네 골목 사람들 아이들 해가 지자",
        model: { url: "./assets/walk/daldongne.glb?v=20261212q3", parts: "./assets/walk/daldongne-movers.glb?v=20261212q3", brightness: 1.0 },
        fragments: [
          { spot: "f-name", title: "수도국산이라는 이름", text: "이 산의 옛 이름은 송림산·만수산이었어요. 1910년에 물을 모아 두는 배수지와 수도국이 들어서면서 '수도국산'이라고 불리게 됐어요. 박물관은 2005년, 옛 달동네가 있던 바로 그 자리에 문을 열었어요.", michu: "수돗물이 지나가던 산이라서 수도국산이구나!" },
          { spot: "f-alley", title: "다닥다닥 붙은 골목", text: "6·25 전쟁 뒤 피란민(전쟁을 피해 온 사람들)과 일자리를 찾아온 사람들이 산비탈에 모여 살면서 한때 3천여 가구가 살았어요. 골목 폭은 1m쯤이라 손수레도 제대로 다니기 어려웠대요. 1990년대 후반 재개발(낡은 집을 헐고 새로 짓는 일)로 달동네는 사라졌어요. (이 게임의 골목은 미추가 다니기 좋게 넓혔어요.)", michu: "3천 가구나? 이 산비탈에 집이 빼곡했겠다!" },
          { spot: "f-shop", title: "구멍가게 송현상회", text: "골목 어귀의 작은 가게는 동네 사람들이 필요한 물건을 사고 소식을 나누던 곳이에요. 전시실의 구멍가게 이름은 '송현상회'예요. 박물관이 있는 동네 이름이 송현동이에요.", michu: "유리병 속 알록달록한 사탕 좀 봐!" },
          { spot: "f-barber", title: "대지이발관", text: "동네 사람들의 머리를 도맡아 깎아 주던 이발소예요. 전시실의 이발소 이름은 '대지이발관'이에요. 빙글빙글 도는 빨강·하양·파랑 줄무늬 기둥은 이발소가 있다는 표시예요.", michu: "줄무늬 기둥이 계속 올라가는 것 같아!" },
          { spot: "f-tap", title: "공동수도와 물지게", text: "골목의 공동수도에서 물을 받아 양동이 두 개를 건 물지게로 비탈길과 계단을 올라 날랐어요. 박물관에는 물지게를 직접 져 보는 체험도 있었어요.", michu: "나도 물지게를 져 볼까? 아래 '물지게 지기' 단추를 눌러 봐!" },
          { spot: "f-coal", title: "마지막 연탄장수", text: "겨울이면 집집마다 연탄으로 방을 데웠어요. 박물관에는 연탄 25장을 지고 가파른 비탈길을 오르던 '마지막 연탄장수' 이야기가 있어요.", michu: "25장이나? 나는 두 장만 들어 볼게. '연탄 들기' 단추를 눌러 봐!" },
          { spot: "f-cotton", title: "은율솜틀집", text: "오래 덮어 납작하게 뭉친 솜이불을 기계로 틀어 새것처럼 폭신하게 만들어 주던 가게예요. 솜틀집을 하던 아저씨는 '솜틀기를 박물관에 기증하라'는 유언을 남겼대요.", michu: "솜이 구름처럼 부풀었어!" },
          { spot: "f-school", title: "청산학원 야학", text: "낮에 일하느라 학교에 다니지 못한 사람들이 밤에 모여 공부하던 곳을 야학이라고 해요. 전시실에는 '청산학원' 야학당이 꾸며져 있어요.", michu: "밤늦게까지 공부하다니, 정말 대단해!" },
          { spot: "f-moon", title: "왜 '달동네'일까?", text: "산비탈 가장 높은 곳에 집들이 모여 있어서 달이 가장 잘 보였대요. 그래서 '산동네'보다 '달동네'라고 불렀어요. 박물관은 2026년에 더 크게 고쳐 지어 다시 문을 열었어요.", michu: "저기 커다란 달이 떴어! 정말 달동네네." },
        ],
        notebook: {
          title: "📒 달동네 체험 수첩", activityTitle: "🧺 달동네 체험", michu: "물지게·연탄 표시와 📷 표시를 찾아다녀 봐!", labelScale: 0.5,
          intro: "공동수도에서 물지게를 지고, 연탄가게에서 연탄을 들고 계단 위 윗동네 집까지 날라 보세요.",
          carry: [
            { id: "water", name: "물지게로 물 나르기", emoji: "🪣", item: "water", from: "c-water", to: "c-water-to", toName: "물독 있는 집", start: "🪣 물지게 지기",
              hint: "물지게를 졌어! 서쪽 계단을 올라 윗동네 물독 있는 집까지 날라 보자.", title: "🪣 물 배달 완료!",
              text: "공동수도에서 받은 물을 물지게로 윗동네 집 물독까지 날랐어요. 계단과 비탈이 많은 달동네에서 물 나르기는 힘든 일이었어요.", michu: "휴, 계단을 오르니까 양동이가 출렁출렁!" },
            { id: "coal", name: "연탄 두 장 나르기", emoji: "🔥", item: "coal", from: "c-coal", to: "c-coal-to", toName: "연탄 광 있는 집", start: "🔥 연탄 들기",
              hint: "새끼줄에 꿴 연탄 두 장을 들었어! 동쪽 계단 위 윗동네 집 연탄 광까지 갖다주자.", title: "🔥 연탄 배달 완료!",
              text: "미추는 연탄 두 장을 날랐어요. 마지막 연탄장수는 한 번에 25장을 지고 비탈길을 올랐대요.", michu: "두 장도 무거운데 25장이라니!" },
          ],
          photos: [
            { id: "stairs", name: "계단 골목", at: "p-stairs", text: "축대 사이 계단 골목. 달동네는 계단과 비탈길이 많았어요." },
            { id: "plaza", name: "공동수도 마당", at: "p-plaza", text: "공동수도와 평상이 있는 골목 마당." },
          ],
        },
      },
    },
    {
      id: "dolmen",
      facts: ["청동기 시대에 만든 무덤이에요", "받침돌 위에 넓은 덮개돌을 올린 탁자식 고인돌이에요", "2000년 고창·화순 고인돌과 함께 유네스코 세계유산이 되었어요"],
      checkin: { radiusM: 250 },
      chapter: "ganghwa",
      name: "강화 부근리 고인돌",
      englishName: "GANGHWA DOLMEN",
      caption: "청동기 시대 · 유네스코 세계유산",
      center: [126.43716, 37.77395],
      // 실제 높이는 약 2.6m이지만 지도에서 잘 보이도록 약 4배로 키워 보여 줍니다.
      height: 10,
      camera: { zoom: 18.9, pitch: 62, bearing: 30 },
      // 위키미디어 공용 사진(CC BY-SA 3.0)으로 Tripo 에서 만든 모델. assets/dolmen/ATTRIBUTION.md 참고
      model: { url: "./assets/dolmen/dolmen.glb", base: "./assets/dolmen/dolmen-base.glb?v=20261223a", brightness: 0.5 },
    },
    {
      id: "gwangseongbo",
      facts: ["강화 해협을 지키던 조선의 요새예요", "1871년 신미양요 때 가장 치열한 전투가 벌어졌어요", "어재연 장군과 조선군이 끝까지 맞서 싸웠어요"],
      checkin: { radiusM: 300 },
      chapter: "ganghwa",
      name: "광성보",
      englishName: "GWANGSEONGBO",
      caption: "1871 신미양요 격전지",
      center: [126.52994, 37.66479],
      height: 11,
      camera: { zoom: 18.4, pitch: 62, bearing: 90 },
      model: { url: "./assets/gwangseongbo/gwangseongbo-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.529429, 37.664383, 126.530348, 37.665178], site: [[[126.529493,37.665125],[126.529441,37.665084],[126.529429,37.665006],[126.529439,37.664706],[126.529505,37.664577],[126.529509,37.664531],[126.529576,37.664426],[126.529678,37.664385],[126.530072,37.664383],[126.530135,37.664402],[126.530233,37.664498],[126.530323,37.664658],[126.530325,37.664897],[126.530348,37.665001],[126.530302,37.665086],[126.530165,37.665141],[126.529929,37.665178],[126.529655,37.665159]]] },
      // 걸어 보기: 코드로 만든 광성보 장면 (tools/make_walk_gwangseongbo.py, 사진을 보고 맞춘 어림 모형)
      walk: {
        start: "start",
        ambience: "해협 바다 바람 숲",
        model: { url: "./assets/walk/gwangseongbo.glb?v=20261222f", parts: "./assets/walk/gwangseongbo-movers.glb?v=20261222f", brightness: 0.95 },
        fragments: [
          { spot: "stone", title: "강화도의 53돈대", text: "강화도 바닷가에는 돈대가 53곳이나 있었어요. 그중 대부분은 1679년(숙종 5년)에 1만 명이 넘는 군사와 스님들이 40일 만에 쌓았대요. 광성보도 이렇게 섬을 빙 둘러 지키던 요새 가운데 하나예요.", michu: "표지석에 '광성보'라고 쓰여 있지? 여기서부터 요새 탐험 시작이야!" },
          { spot: "gate", title: "광성보와 안해루", text: "광성보는 조선 효종 때(1658년) 강화도 바닷길을 지키려고 만든 요새예요. 성문 위 누각 '안해루'에는 바다를 다스려 지킨다는 뜻이 담겨 있어요.", michu: "성문 위 누각 좀 봐! 처마 끝이 버선코처럼 올라갔어." },
          { spot: "ssangchung", title: "어재연·어재순 형제의 쌍충비", text: "'쌍충'은 두 충신이라는 뜻이에요. 신미양요 때 함께 싸우다 숨진 어재연 장군과 동생 어재순을 기리려고 1873년에 비석 두 개를 세웠어요. 동생 어재순은 군인이 아닌 선비였지만 형과 함께 싸움터에 나섰대요.", michu: "비각 안에 비석이 나란히 두 개! 형제가 끝까지 함께였구나." },
          { spot: "cannon", title: "광성돈대와 대포", text: "돈대는 바닷가 언덕에 돌로 쌓은 작은 요새예요. 광성돈대 안에는 옛날 대포인 홍이포와 불랑기가 놓여 있어요.", michu: "대포가 바다 쪽을 보고 있어. 쇠사슬 안으로는 들어가지 말자!" },
          { spot: "graves", title: "신미순의총", text: "1871년 신미양요 때 미국 군함이 강화도를 공격했어요. 광성보에서 끝까지 싸우다 숨진 이름 모를 병사 51명을 무덤 일곱 기에 모셨어요.", michu: "나라를 지킨 분들께 잠깐 고개 숙여 인사하자." },
          { spot: "battle", title: "신미양요, 광성보 전투", text: "1871년 미국은 군함 5척과 군인 1,230명을 이끌고 강화도에 왔어요. 6월 10일 초지진에 내린 미군은 다음 날 덕진진을 차지한 뒤 이곳 광성보로 쳐들어왔어요. 조선군은 무기가 훨씬 약했지만 물러서지 않고 맞섰어요.", michu: "저 위 둥근 돈대가 손돌목돈대야. 1679년에 쌓았대!" },
          { spot: "flag", title: "어재연 장군의 수자기", text: "어재연 장군이 세웠던 '수(帥)' 자 깃발이에요. 전투 뒤 미군이 가져갔다가 2007년에 빌려 오는 방식으로 136년 만에 우리나라에 돌아왔어요.", michu: "바람에 펄럭이는 큰 깃발! 가운데 글자가 '장수 수' 자래." },
          { spot: "sondol", title: "손돌목과 손돌바람 전설", text: "전설에 따르면 고려 때 왕을 태우고 강화도로 건너던 뱃사공 손돌이 배를 위험한 곳으로 몬다는 의심을 받아 억울하게 죽었어요. 손돌이 남긴 말대로 바가지를 띄워 따라가자 배는 무사히 건넜대요. 그래서 이 물목을 '손돌목', 음력 10월 20일 무렵 부는 매서운 바람을 '손돌바람'이라고 불러요.", michu: "저 바다에 바가지를 띄우면 어디로 흘러갈까?" },
          { spot: "yongdu", title: "용두돈대와 손돌목", text: "용머리처럼 바다로 툭 튀어나온 돈대예요. 앞바다 '손돌목'은 물살이 아주 세고 빨라서 옛날부터 배가 지나가기 어려운 곳이었어요.", michu: "바다 한가운데 서 있는 것 같아! 물살이 빙글빙글 도는 게 보여?" },
        ],
      },
    },
    {
      id: "jeondeungsa",
      facts: ["삼랑성(정족산성) 안에 있는 오래된 절이에요", "대웅전 처마 밑의 사람 모양 조각이 유명해요", "1866년 병인양요 때 양헌수 장군이 이 산성에서 프랑스군을 물리쳤어요"],
      checkin: { radiusM: 250 },
      chapter: "ganghwa",
      name: "전등사 대웅전",
      englishName: "JEONDEUNGSA",
      caption: "산성 안의 오래된 절",
      center: [126.48465, 37.63197],
      height: 11,
      camera: { zoom: 18.6, pitch: 62, bearing: -20 },
      // 위키미디어 공용 사진으로 Tripo 에서 만든 모델. assets/jeondeungsa/ATTRIBUTION.md 참고. 방향(headingDeg)은 어림값입니다.
      model: { url: "./assets/jeondeungsa/jeondeungsa.glb", base: "./assets/jeondeungsa/jeondeungsa-base.glb?v=20261223a", headingDeg: -20, brightness: 0.85 },
    },
    {
      id: "chojijin",
      facts: ["강화 해협을 지키던 요새예요", "1871년 신미양요 때 미군이 이곳으로 상륙했어요", "1875년 운요호 사건이 일어난 곳으로, 소나무에 포탄 자국이 남아 있어요"],
      checkin: { radiusM: 200 },
      chapter: "ganghwa",
      name: "초지진",
      englishName: "CHOJIJIN",
      caption: "신미양요 · 운요호 사건",
      // OpenFreeMap 성곽 윤곽(약 31×43m)에 위치와 크기를 맞췄습니다. 문이 서쪽(주차장 쪽)을 본다고 보고 돌렸습니다(어림).
      center: [126.532186, 37.63264],
      height: 8,
      camera: { zoom: 18.4, pitch: 62, bearing: 90 },
      // 위키미디어 공용 사진으로 Tripo 에서 만든 모델. assets/chojijin/ATTRIBUTION.md 참고. 공중에 뜬 깃발 조각은 tools/clean_tripo.py 로 지웠어요.
      model: { url: "./assets/chojijin/chojijin.glb?v=20261208cl", base: "./assets/chojijin/chojijin-base.glb?v=20261223a", fit: "footprint", footprint: [43, 31], headingDeg: 90, brightness: 0.85 },
      // 지도에 그려지는 회색 성곽 덩어리를 숨깁니다.
      map: { hideFeatureIds: [4795395450] },
    },
    {
      id: "goryeogung",
      facts: ["고려가 몽골에 맞서 1232년부터 약 39년 동안 수도로 삼은 곳이에요", "정조 때 왕실 도서관 외규장각을 두었어요", "1866년 프랑스군이 빼앗아 간 의궤가 2011년에 돌아왔어요"],
      checkin: { radiusM: 250 },
      chapter: "ganghwa",
      name: "고려궁지 · 외규장각",
      englishName: "GORYEO PALACE SITE",
      caption: "1232 강화 천도 · 외규장각",
      center: [126.48513, 37.7514],
      height: 10,
      camera: { zoom: 18.6, pitch: 62, bearing: 0 },
      // 위키미디어 공용 사진으로 Tripo 에서 만든 모델. assets/goryeogung/ATTRIBUTION.md 참고. 방향(headingDeg)은 어림값입니다.
      model: { url: "./assets/goryeogung/goryeogung.glb", base: "./assets/goryeogung/goryeogung-base.glb?v=20261223a", headingDeg: 0, brightness: 0.85 },
    },
    {
      id: "incheon-bridge",
      facts: ["전체 길이 약 21.4km, 2009년에 개통했어요", "주탑 높이는 약 238m, 두 주탑 사이는 800m예요", "주탑에서 내린 케이블이 상판을 붙잡는 사장교예요"],
      // 주탑은 바다 위 고속도로에 있어 걸어갈 수 없습니다. 다리가 보이는 기념관을 도착 지점으로 씁니다.
      checkin: { radiusM: 400, center: [126.51506, 37.46929], name: "인천대교 기념관" },
      chapter: "yeongjong",
      name: "인천대교 주탑",
      englishName: "INCHEON BRIDGE",
      caption: "주탑 238.5 m · 사장교",
      center: [126.56681, 37.41373],
      height: 238.5,
      camera: { zoom: 14.3, pitch: 70, bearing: 35 },
      // AI 생성이 아니라 tools/make_incheon_bridge.py 로 만든 모델입니다. 실제 미터 좌표라 크기·방향을 건드리지 않습니다.
      model: { url: "./assets/incheon-bridge/incheon-bridge.glb?v=3", fit: "none", recenter: false, groundShadow: false, brightness: 0.72 },
    },
    {
      id: "icn-terminal",
      facts: ["2001년 3월 29일에 문을 열었어요", "영종도와 용유도 사이의 바다를 메운 땅에 지었어요", "동북아시아를 대표하는 허브 공항이에요"],
      checkin: { radiusM: 600 },
      chapter: "yeongjong",
      name: "인천국제공항 제1여객터미널",
      englishName: "ICN TERMINAL 1",
      caption: "2001 개항 · 허브 공항",
      center: [126.45212, 37.44957],
      height: 33,
      camera: { zoom: 14.9, pitch: 58, bearing: -35 },
      // 코드로 만든 모델(tools/make_icn_terminal.py). 실제 미터 좌표라 회전·크기 조절 없이 놓습니다.
      model: { url: "./assets/icn-terminal/icn-terminal.glb?v=20261212q3", fit: "none", recenter: false, groundShadow: false, brightness: 0.85 },
      // 걸어 보기: 코드로 만든 3층 출발층과 체크인 홀 (tools/make_walk_airport.py, 휘어진 터미널 가운데 한 토막을 곧게 편 어림 모형)
      walk: {
        start: "start",
        indoor: true,   // 실내: 밤·불꽃놀이 단추를 두지 않아요
        ambience: "공항 비행기 사람들",
        model: { url: "./assets/walk/airport.glb?v=20261222f", parts: "./assets/walk/airport-movers.glb?v=20261222f", brightness: 0.85 },
        fragments: [
          { spot: "doors", title: "바다를 메운 땅 위의 공항", text: "인천국제공항은 2001년 3월 29일에 문을 열었어요. 영종도와 용유도 사이의 얕은 바다와 갯벌을 메워 넓은 땅을 만들고 그 위에 지었어요. 자동차는 높은 찻길을 타고 3층 출발층 문 앞까지 올라와 사람을 내려 줘요.", michu: "여기가 원래 바다였다니! 땅을 만든 거야?" },
          { spot: "counter", title: "체크인 카운터", text: "비행기를 타기 전에 먼저 카운터에서 여권을 보여 주고 큰 짐을 맡겨요. 짐은 벨트를 타고 비행기까지 옮겨지고, 우리는 자리 번호가 적힌 탑승권을 받아요. A부터 알파벳이 적힌 높은 기둥으로 카운터를 찾아요.", michu: "내 가방은 벨트 타고 먼저 출발! 비행기에서 다시 만나자." },
          { spot: "board", title: "출발 안내판", text: "안내판에는 가는 도시, 떠나는 시각, 비행기 편명, 타는 곳(탑승구) 번호가 줄줄이 적혀 있어요. 늦어지거나 탑승을 시작하면 글자가 바뀌어요.", michu: "내 비행기는 몇 번 탑승구일까? 같이 찾아보자!" },
          { spot: "parade", title: "왕가의 산책", text: "제1여객터미널 출국장 면세구역에서는 조선 임금과 왕비가 궁궐을 거닐던 모습을 되살린 '왕가의 산책' 행렬이 지나가요. 옛 궁중 옷을 그대로 지어 입고, 깃발과 붉은 일산을 든 사람들이 함께 걸어요.", michu: "임금님이다! 외국 손님들도 다 같이 구경하네." },
          { spot: "security", title: "보안검색과 출국심사", text: "'출국' 간판 아래로 들어가면 먼저 보안검색을 받아요. 가방은 엑스레이 기계가 속을 들여다보고, 사람은 금속 탐지기를 지나가요. 국제선 비행기에는 100mL보다 큰 통에 든 음료나 로션 같은 액체를 들고 탈 수 없고, 검색이 끝나면 출국심사에서 여권을 확인받아요.", michu: "물병은 미리 다 마시고 가자! 저 문 지나갈 때 삐 소리 나면 어떡하지?" },
          { spot: "baggage", title: "짐이 달리는 21km 벨트", text: "카운터에서 맡긴 짐은 벨트를 타고 비행기 쪽으로 달려가요. 제1여객터미널의 짐 벨트를 모두 이으면 약 21km나 돼요. 인천공항은 2025년에 하루 평균 18만 개의 짐을 옮겼는데, 100만 개 가운데 2개 정도만 비행기에 못 실을 만큼 정확해요.", michu: "21km면 마라톤 절반이잖아! 내 가방도 저 벨트 위에서 달리고 있겠지?" },
          { spot: "robot", title: "안내 로봇 에어스타", text: "인천공항에서는 2018년부터 안내 로봇 '에어스타'가 일하고 있어요. 스스로 길을 찾아 돌아다니며 한국어·영어·중국어·일본어를 알아듣고, 가고 싶은 곳을 물으면 앞장서서 데려다주기도 해요.", michu: "로봇이 길 안내를 한다고? 나보다 공항 길을 더 잘 아는 거 아냐?" },
          { spot: "window", title: "탑승교와 비행기", text: "큰 유리창 너머로 비행기가 탑승교에 코를 대고 서 있어요. 사람들은 이 통로를 걸어서 비행기에 바로 올라타요. 인천공항은 2005년부터 2016년까지 12년 동안 세계 공항 서비스 평가에서 1등을 했어요.", michu: "와, 비행기가 이렇게 크구나! 저 멀리 활주로를 달리는 비행기도 보여." },
          { spot: "tower", title: "활주로 4개와 관제탑", text: "인천공항에는 활주로가 4개 있어요. 가장 긴 제3활주로는 4,000m이고, 나머지 셋은 3,750m예요. 높이 100.4m인 관제탑에서는 관제사가 비행기마다 언제 뜨고 내릴지 알려 줘요.", michu: "저기 멀리 우뚝 선 탑 보여? 비행기들의 신호등 같은 곳이야!" },
        ],
      },
      // 지도에 그려지는 터미널 건물 면을 숨깁니다. (여러 건물이 한 id 로 묶여 있어 범위로 지정)
      map: { clearing: [126.446236, 37.445696, 126.456646, 37.453354], groupedFeatureIds: [1792637920, 39174663, 63096960] },
    },
    {
      id: "yeongjong-bridge",
      facts: ["2000년 11월에 개통해 영종도를 처음으로 육지와 이었어요", "위층은 자동차, 아래층은 자동차와 공항철도가 다니는 2층 다리예요", "전체 4,420m 가운데 550m는 케이블로 매단 현수교예요"],
      checkin: { radiusM: 800 },
      chapter: "yeongjong",
      name: "영종대교",
      englishName: "YEONGJONG BRIDGE",
      caption: "2000 개통 · 2층 현수교",
      center: [126.58089, 37.54428],
      height: 107,
      camera: { zoom: 14.3, pitch: 66, bearing: 160 },
      // 코드로 만든 모델(tools/make_yeongjong_bridge.py). 사진을 보고 다이아몬드형 주탑·3차원 케이블·2층 워런 트러스·나팔형 교각을 만들었어요.
      // 방향·길이·가로 위치는 지도의 철길·고속도로 다리 선에 맞췄고, 현수교 구간 위치는 어림입니다. 양 끝은 내리막 + 낮은 교대 + 성토로 땅에 닿아요.
      model: { url: "./assets/yeongjong-bridge/yeongjong-bridge.glb?v=20261212q3", fit: "none", recenter: false, groundShadow: false, brightness: 0.8 },
    },
    {
      id: "palmido-lighthouse",
      facts: ["1903년 6월 1일 처음 불을 켠 우리나라 첫 근대식 등대예요", "1950년 인천상륙작전 때 불을 밝혀 함대의 길을 알려 주었어요", "100년 동안 일한 뒤 2003년부터 옆의 새 등대가 바다를 비춰요"],
      checkin: { radiusM: 200 },
      chapter: "yeongjong",
      name: "팔미도 등대",
      englishName: "PALMIDO LIGHTHOUSE",
      caption: "1903 · 우리나라 첫 등대",
      center: [126.51064, 37.3584],
      height: 26,
      camera: { zoom: 18.4, pitch: 58, bearing: 20 },
      // 코드로 직접 만든 모델 (tools/make_palmido_lighthouse.py). 옛 등대(7.9m)와 새 등대(26m)를 함께 나타냈습니다.
      model: { url: "./assets/palmido-lighthouse/palmido-lighthouse.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
    },
    {
      id: "paeru",
      facts: ["인천역 맞은편, 차이나타운으로 들어가는 문이에요", "현판에는 중화가(中華街)라고 쓰여 있어요", "차이나타운은 1884년 청나라 조계지가 생기며 시작됐어요"],
      checkin: { radiusM: 100 },
      chapter: "port",
      name: "차이나타운 패루",
      englishName: "CHINATOWN GATE",
      caption: "중화가 · 차이나타운의 문",
      center: [126.61752, 37.47584],
      height: 10.5,
      camera: { zoom: 18.6, pitch: 62, bearing: 90 },
      // 지도 모형은 걸어보기 장면에서 오려 온 것 (tools/make_map_from_walk.py). 위치는 카카오맵의 "중화가" 지점(인천역 맞은편 큰길 동쪽, 골목 들머리)에 맞췄고 정면이 서쪽(인천역)을 봅니다.
      model: { url: "./assets/paeru/paeru-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.617452, 37.475741, 126.617588, 37.475939] },
      // 걸어 보기: 코드로 만든 차이나타운·개항장 거리 장면 (tools/make_walk_chinatown.py: OpenStreetMap 길·건물 자리 + SRTM 땅 높이로 만든 언덕 동네, assets/walk/ATTRIBUTION.md)
      walk: {
        start: "start", startLook: "gate", startPitch: .15,
        fwLift: 45,   // 불꽃놀이: 건물 위로 보이게 더 높이 쏘아요
        ambience: "차이나타운 골목 사람들",
        model: { url: "./assets/walk/chinatown.glb?v=20261219c", parts: "./assets/walk/chinatown-movers.glb?v=20261219c", detail: "./assets/walk/chinatown-detail.glb?v=20261219c", harbor: "./assets/walk/harbor.glb?v=20261219a", harborMap: "./assets/walk/harbor-map.webp?v=20261216b", detailFar: 150, harborDrop: [[553.7,75.3],[687.9,115.5],[679.6,137.0],[694.4,155.0],[714.9,151.5],[731.2,131.5],[752.9,131.2],[774.1,120.4],[798.5,153.1],[808.7,160.3],[823.9,160.9],[834.2,149.9],[834.5,99.7],[827.5,64.0],[808.6,40.4],[793.5,33.0],[772.1,30.5],[782.0,14.4],[782.3,-1.2],[766.9,-15.2],[746.7,-11.2],[734.1,9.1],[701.1,32.5],[663.7,28.5],[604.2,34.1],[590.0,30.5],[556.2,33.2],[550.2,40.5],[550.0,68.5]], detailPhone: true, brightness: 0.95 },
        // 자유공원도 같은 장면이에요(아래 jayu-park 의 walk.scene). 맥아더 장군 동상은 지도 모형을 실제 자리·땅 높이에 세워요.
        neighbors: [{ id: "macarthur-statue", baseSpot: "mac-base", solid: true }],
        fragments: [
          { spot: "gate", title: "차이나타운의 문, 패루", text: "패루는 중국식 전통 대문이에요. 1884년 이곳에 청나라 조계가 생기면서 중국 사람들이 모여 살기 시작했고, 지금의 차이나타운이 되었어요.", michu: "현판 글씨 '중화가'는 중국 사람들의 거리라는 뜻이래!" },
          { spot: "hwagyo", title: "화교와 세 자루 칼", text: "다른 나라에 자리 잡고 사는 중국 사람들을 '화교'라고 해요. 1882년 임오군란 때 청나라 군대를 따라 상인 40여 명이 들어온 것이 우리나라 화교의 시작이에요. 화교들은 요리칼, 옷감 자르는 가위, 면도칼, 이렇게 '세 자루 칼'로 음식점·양복점·이발소를 하며 자리를 잡았대요.", michu: "저 요리사 아저씨도 칼 한 자루로 맛있는 요리를 만들겠지?" },
          { spot: "lantern", title: "빨간 등과 금색 글씨", text: "중국에서 빨간색은 복과 행운을 뜻해요. 그래서 가게마다 빨간 등을 달고, 간판에 금색 글씨를 써요.", michu: "길 위에 등이 줄줄이 흔들려. 밤에 불이 켜지면 정말 예쁘겠다!" },
          { spot: "jjajang", title: "짜장면박물관", text: "옛 중국 음식점 '공화춘' 건물이에요. 인천항에서 일하던 중국 사람들이 즐겨 먹던 볶은 춘장 국수가 우리 입맛에 맞게 바뀌어 지금의 짜장면이 되었어요.", michu: "짜장면이 여기서 태어났대! 갑자기 배가 고파져." },
          { spot: "stairs", title: "청일조계지 경계계단", text: "이 계단을 사이에 두고 왼쪽은 청나라, 오른쪽은 일본의 조계지였어요. 그래서 왼쪽에는 중국식, 오른쪽에는 일본식 석등이 서 있어요. 계단 위에는 공자상이 있어요.", michu: "석등 모양이 양쪽이 달라! 어떤 점이 다른지 찾아볼까?" },
          { spot: "museum", title: "인천 개항박물관", text: "1899년에 지은 옛 일본제1은행 인천지점 건물이에요. 돌로 튼튼하게 지은 은행이었고, 지금은 개항 뒤 처음 들어온 물건과 이야기를 보여 주는 박물관이에요.", michu: "돌로 지은 건물이라 백 년이 넘었는데도 튼튼해!" },
          { spot: "hotel", title: "우리나라 첫 호텔, 대불호텔", text: "붉은 벽돌 3층 건물은 1888년 일본인 호리가 세운 대불호텔이에요. 우리나라 최초의 서양식 호텔로, 1899년 경인선 기차가 생기기 전이라 배에서 내린 외국인들이 서울로 가기 전에 여기서 묵었어요. 지금은 그 자리에 대불호텔전시관이 있어요.", michu: "배에서 내려서 하룻밤 자고 가는 곳이었구나! 방은 어떻게 생겼을까?" },
          { spot: "rickshaw", title: "사람이 끄는 수레, 인력거", text: "사람이 끌고 달리는 두 바퀴 수레를 인력거라고 해요. 1894년 일본 사람이 인력거 10대를 들여와 서울 시내와 서울~인천 사이를 오간 것이 우리나라 인력거의 시작이에요. 그 뒤 부산·평양·대구 같은 도시에도 빠르게 퍼졌어요.", michu: "자동차 대신 사람이 끈다고? 끄는 사람은 정말 힘들었겠다!" },
          { spot: "bank18", title: "옛 일본제18은행 인천지점", text: "1890년 일본 나가사키의 '제18은행'이 인천에 낸 지점이에요. 지금 건물은 1903년에 지었는데, 벽돌 벽에 시멘트를 발라 돌집처럼 보이게 했어요. 지금은 개항장의 옛 건물들을 작은 모형으로 볼 수 있는 근대건축전시관이에요.", michu: "돌집인 줄 알았는데 벽돌이었다니! 깜짝 속았네." },
        ],
      },
    },
    {
      id: "incheon-station",
      facts: ["1899년 9월 18일 우리나라 첫 철도 경인선이 이곳에서 개통식을 열었어요", "처음에는 인천에서 노량진까지 달렸어요", "지금 역 건물은 1960년에 다시 지은 것이에요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "인천역",
      englishName: "INCHEON STATION",
      caption: "1899 · 한국 철도가 시작된 곳",
      center: [126.61698, 37.47586],
      height: 11,
      camera: { zoom: 18.2, pitch: 62, bearing: -83 },
      // 코드로 만든 모델(tools/make_incheon_station.py, AI 생성 아님): OSM 건물 윤곽 + 사진 참고. 실제 지도 방향·미터 단위라 돌리거나 크기를 바꾸지 않아요. 정면이 동쪽(광장·패루)을 봅니다. assets/incheon-station/ATTRIBUTION.md 참고.
      model: { url: "./assets/incheon-station/incheon-station.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.616868, 37.475587, 126.617083, 37.476119], groupedFeatureIds: [139913230] },
    },
    {
      id: "wolmi-observatory",
      facts: ["월미산(108m) 꼭대기에 있는 높이 23m의 유리 전망대예요", "월미도는 1950년 인천상륙작전에서 가장 먼저 상륙한 곳이에요", "월미산은 약 50년 동안 군사 기지였다가 2001년에 시민에게 열렸어요"],
      checkin: { radiusM: 200 },
      chapter: "port",
      name: "월미전망대",
      englishName: "WOLMI OBSERVATORY",
      caption: "월미산 꼭대기 · 유리 전망대",
      center: [126.60532, 37.4696],
      height: 26,
      camera: { zoom: 18.2, pitch: 64, bearing: 30 },
      // 코드로 만든 모델(tools/make_wolmi_observatory.py, AI 생성 아님): 사진 보고 어림한 치수 — 거꾸로 선 원뿔 유리 몸통, 감아 오르는 바깥 계단, 옥상 카페와 비스듬한 달 고리.
      model: { url: "./assets/wolmi-observatory/wolmi-observatory.glb?v=20261223a", fit: "none", recenter: false, brightness: 0.9 },
      map: { clearing: [126.605218, 37.469519, 126.605422, 37.469681], groupedFeatureIds: [211879260] },
      // 걸어 보기: tools/make_walk_observatory.py (바다열차 장면과 같은 월미도 섬·같은 좌표, 원점 월미공원역). 옥상 망원경으로 확대해서 봐요(extras.seats 의 at·zoom).
      walk: {
        ride: "망원경", rideIcon: "🔭",
        start: "start",
        ambience: "산꼭대기 바람 새소리 갈매기",
        model: { url: "./assets/walk/observatory.glb?v=20261223d", parts: "./assets/walk/observatory-movers.glb?v=20261223d", brightness: 0.95 },
        neighbors: [{ id: "wolmi-theme-park", at: [-842.9, 540.7] }, { id: "incheon-lock", at: [-352.2, 1184.7], sink: 1.35, dry: true }],
        fragments: [
          { spot: "f-peak", title: "월미산 꼭대기", text: "월미산은 높이 약 108 m의 작은 산이에요. 꼭대기에 서면 사방이 탁 트여서 인천항과 인천 시내, 서해 바다와 섬들이 한 바퀴 빙 둘러 보여요.", michu: "바깥 계단으로 전망대 꼭대기까지 올라가 보자!" },
          { spot: "f-island", title: "월미도는 원래 섬이었어요", text: "월미도는 이름처럼 원래 바다 위 섬이었어요. 일제강점기에 육지와 잇는 둑길이 놓였고, 그 뒤 둘레 바다를 메워 땅을 넓히면서 지금은 육지와 붙어 있어요.", michu: "섬이었는데 걸어서 올 수 있게 됐대!" },
          { spot: "f-moon", title: "'월미'는 무슨 뜻일까?", text: "월미(月尾)는 '달의 꼬리'라는 뜻이에요. 섬의 생김새가 반달의 꼬리처럼 길게 휘어 있어서 이런 이름이 붙었다고 전해져요.", michu: "꼭대기에 달처럼 휜 고리도 있어. 찾아 봐!" },
          { spot: "f-harbor", title: "배가 드나드는 인천항", text: "동쪽에 있는 인천항 내항은 갑문이 물 높이를 지켜 주는 항구예요. 큰 배에서 짐을 내리고 싣는 크레인이 늘어서 있고, 곡식·자동차·철강 같은 많은 짐이 이 항구를 거쳐 가요.", michu: "줄지어 선 자동차들 보여? 배를 타고 다른 나라로 갈 차들이야. 크레인은 옥상 망원경으로 보면 잘 보여!" },
          { spot: "f-tide", title: "하루에 두 번 바뀌는 바다", text: "인천 바다는 하루에 두 번씩 밀물과 썰물이 바뀌어요. 물이 가장 높을 때와 가장 낮을 때의 차이가 9 m가 넘는 날도 있어서, 썰물 때는 넓은 갯벌이 드러나요. 그래서 배를 위한 갑문이 필요해요.", michu: "9 m면 3층 건물 높이야!" },
          { spot: "f-horizon", title: "높이 올라가면 더 멀리 보여요", text: "땅이 둥글기 때문에 높이 올라갈수록 수평선이 멀어져요. 바닷가에 선 어린이에게는 약 4 km 앞이 수평선이지만, 바다 위 약 120 m인 여기서는 약 39 km 떨어진 수평선까지 보여요.", michu: "올라왔을 뿐인데 열 배 가까이 멀리 보인대!" },
        ],
      },
    },
    {
      id: "wolmi-sea-train",
      facts: ["2019년 10월 8일 문을 연, 월미도를 한 바퀴 도는 6.1 km 관광 열차예요", "땅에서 7~18 m 높이의 철길 위로 두 칸짜리 작은 열차가 천천히 달려요", "처음엔 '월미은하레일'로 지었지만 안전 문제로 9년 동안 멈춰 있었어요"],
      checkin: { radiusM: 250 },
      chapter: "port",
      name: "월미바다열차",
      englishName: "WOLMI SEA TRAIN",
      caption: "2019 · 섬을 도는 하늘 열차",
      center: [126.6061084, 37.4763533],
      height: 19,
      camera: { zoom: 17.9, pitch: 68, bearing: -60 },
      // 코드로 만든 모델(tools/make_wolmi_sea_train.py, AI 생성 아님): OSM 철길 선(6.1 km)·역 자리 + 사진 참고. 원점은 월미공원역, 실제 지도 방향·미터 단위예요.
      model: { url: "./assets/wolmi-sea-train/wolmi-sea-train.glb?v=20261212q3", fit: "none", recenter: false, groundShadow: false, brightness: 0.92, extentM: 1100 },
      // 타 보기(walk-3d.js 바다열차): 월미공원역 승강장에서 열차를 불러 지붕 위에 타고, 높은 철길로 월미도를 한 바퀴 돌아요.
      // 장면은 tools/make_walk_seatrain.py 로 만들었어요(철길·역은 지도 모형과 같은 자료, 섬 땅·건물은 OSM, 월미산 높이는 어림값).
      // 둘레 랜드마크는 장면 모형과 같은 방식으로 잰 자리(at)에 세워요. 전망대는 월미산 꼭대기 높이만큼 올려요(lift).
      walk: {
        ride: "바다열차",   // 카드 단추를 '미추와 바다열차 타 보기'로 보여요
        start: "start",
        ambience: "월미도 바닷가 갈매기 바람 파도",
        model: { url: "./assets/walk/seatrain.glb?v=20261223d", parts: "./assets/walk/seatrain-movers.glb?v=20261223d", brightness: 0.95 },
        neighbors: [{ id: "wolmi-theme-park", at: [-842.9, 540.7] }, { id: "wolmi-observatory", at: [-69.7, 746.5], lift: 97.7 }, { id: "incheon-lock", at: [-352.2, 1184.7], sink: 1.35, dry: true }],
        fragments: [
          { spot: "f-park", title: "하늘을 달리는 바다열차", text: "월미바다열차는 2019년 10월 8일 문을 열었어요. 땅에서 7~18 m 높이의 철길 위로 월미도를 한 바퀴 도는 6.1 km 길이에요. 두 칸짜리 작은 열차는 전깃줄 없이 배터리로 달려요.", michu: "승강장에서 '바다열차 타기'를 눌러 봐! 맨 앞자리에 같이 타자." },
          { spot: "f-mountain", title: "50년 만에 열린 월미산", text: "월미산은 1950년 인천상륙작전 뒤 약 50년 동안 군부대가 있어서 시민이 들어갈 수 없었어요. 2001년에 문이 열려 누구나 오르는 월미공원이 되었고, 꼭대기에는 유리 전망대가 있어요.", michu: "창밖 초록 숲 보여? 저 산이 오랫동안 닫혀 있었대." },
          { spot: "f-culture", title: "노을이 예쁜 월미문화의거리", text: "월미문화의거리는 월미도 서쪽 바닷가를 따라 이어진 거리예요. 산책로와 놀이공원, 가게들이 바다를 마주 보고 있어서 해 질 녘이면 노을을 보러 많은 사람이 찾아와요.", michu: "남쪽에 보이는 커다란 바퀴가 월미테마파크 대관람차야!" },
          { spot: "f-landing", title: "인천상륙작전과 월미도", text: "1950년 9월 15일, 6·25 전쟁 중 국제연합(유엔)군이 인천상륙작전을 펼쳤어요. 이때 가장 먼저 상륙한 곳이 바로 월미도예요. 인천 바다는 밀물과 썰물 차이가 커서 물이 가장 높이 차오르는 때를 맞춰야 했어요.", michu: "지금은 조용한 이 바다에 그날 많은 배가 들어왔대." },
          { spot: "f-museum", title: "박물관역과 한국이민사박물관", text: "박물관역 가까이 월미공원 안에는 한국이민사박물관이 있어요. 1902년 겨울, 인천(제물포)에서 배를 타고 하와이로 떠난 사람들이 우리나라 첫 공식 이민자예요. 박물관에서 그들이 낯선 땅에서 살아간 이야기를 볼 수 있어요.", michu: "그 먼 하와이까지 배를 타고 갔대! 얼마나 떨렸을까?" },
          { spot: "f-lock", title: "배를 위한 물 엘리베이터", text: "남쪽으로 보이는 인천항 갑문은 밀물과 썰물 높이 차이가 큰 인천 바다에서도 배가 항구를 드나들 수 있게 만든 '물 엘리베이터'예요. 1974년 큰 갑거와 작은 갑거 두 개가 완공됐어요.", michu: "물을 채우고 빼서 배를 올렸다 내렸다 한대!" },
          { spot: "f-galaxy", title: "멈춰 섰던 은하레일", text: "이 철길의 처음 이름은 '월미은하레일'이었어요. 2010년에 다 지었지만 시험 운행에서 결함이 드러나 손님을 태우지 못하고 오래 멈춰 있었어요. 레일과 열차를 새로 바꾸고 대피 통로를 더한 뒤 2019년 월미바다열차로 다시 달리기 시작했어요.", michu: "빨리 여는 것보다 안전하게 여는 게 먼저야!" },
        ],
      },
    },
    {
      id: "wolmi-theme-park",
      facts: ["바다를 마주한 월미도 문화의거리 산책로 옆에 있는 놀이공원이에요", "1992년 '마이랜드'로 문을 열고 2009년 월미테마파크로 새로 열었어요", "DJ가 입담으로 흥을 돋우는 디스코팡팡과 알록달록한 대관람차가 월미도의 명물이에요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "월미테마파크",
      englishName: "WOLMI THEME PARK",
      caption: "바닷가 놀이공원 · 디스코팡팡 · 산책로",
      center: [126.596567, 37.471462],
      height: 52,
      camera: { zoom: 18.8, pitch: 64, bearing: 70 },
      // 코드로 만든 모델(tools/make_wolmi_theme_park.py, AI 생성 아님): OSM 놀이공원 자리 + 사진 참고. 대관람차 지름 약 30 m(사진으로 어림).
      // 디스코팡팡(타가다)과 놀이공원 서쪽~북쪽 바닷가 산책로(OSM 해안선·월미문화로, 약 430 m)도 같이 들어 있어 extentM 을 넉넉히 줘요.
      model: { url: "./assets/wolmi-theme-park/wolmi-theme-park.glb?v=20261212q3", map: "./assets/wolmi-theme-park/wolmi-theme-park-map.glb?v=20261212q3", fit: "none", recenter: false, groundShadow: false, brightness: 0.95, extentM: 360 },
      // 걸어 보기: tools/make_walk_themepark.py (바다열차 장면과 같은 월미도 섬·같은 좌표, 원점 월미공원역). 대관람차·디스코팡팡을 타요(extras.seats).
      walk: {
        ride: "놀이기구", rideIcon: "🎡",
        start: "start",
        ambience: "월미도 바닷가 갈매기 바람 파도 놀이공원",
        model: { url: "./assets/walk/themepark.glb?v=20261223d", parts: "./assets/walk/themepark-movers.glb?v=20261223d", brightness: 0.95 },
        neighbors: [{ id: "wolmi-observatory", at: [-69.7, 746.5], lift: 97.7 }, { id: "incheon-lock", at: [-352.2, 1184.7], sink: 1.35, dry: true }],
        fragments: [
          { spot: "f-myland", title: "바닷가 놀이공원의 시작", text: "월미테마파크는 1992년 '마이랜드'라는 이름으로 문을 열었고, 2009년에 지금 이름으로 새로 열었어요. 바다 바로 앞에 있는 놀이공원이라 놀이기구를 타면 인천 앞바다와 오가는 배들이 한눈에 보여요." },
          { spot: "f-wheel", title: "대관람차는 언제 처음 생겼을까?", text: "1893년 미국 시카고 박람회에서 기술자 조지 페리스가 처음 만들었어요. 그래서 영어로 '페리스 휠(Ferris wheel)'이라고 해요. 바퀴가 도는 동안에도 곤돌라는 늘 똑바로 매달려 있어서 안에 탄 사람이 기울지 않아요." },
          { spot: "f-wheel-top", title: "꼭대기에서 본 인천 바다", text: "대관람차 꼭대기는 땅에서 30 m가 넘어요. 바다 건너 보이는 큰 섬이 영종도예요. 인천국제공항이 있는 섬으로, 인천대교와 영종대교가 섬을 육지와 이어 줘요." },
          { spot: "f-disco", title: "디스코팡팡의 비밀", text: "디스코팡팡은 '타가다'라는 놀이기구예요. 기울어진 둥근 그릇이 돌다가 갑자기 쿵쿵 튀어 올라서, 앉은 사람들이 떨어지지 않으려고 버티게 돼요. 월미도 디스코팡팡은 DJ가 재치 있는 말로 흥을 돋우는 것으로 유명해요." },
          { spot: "f-viking", title: "그네처럼 흔들리는 바이킹", text: "바이킹은 커다란 그네(진자)예요. 높이 올라갈수록 느려지다가 끝에서 잠깐 멈추고, 가장 낮은 곳을 지날 때 가장 빨라요. 높은 곳에 쌓인 에너지(위치 에너지)가 빠르기(운동 에너지)로 바뀌기 때문이에요." },
          { spot: "f-drop", title: "떨어질 때 몸이 붕 뜨는 까닭", text: "드롭 타워는 좌석을 높이 끌어 올렸다가 한꺼번에 떨어뜨려요. 떨어지는 동안에는 몸과 의자가 함께 떨어져서 몸이 붕 뜬 것처럼 느껴져요. 땅에 가까워지면 브레이크가 천천히 멈춰 줘요." },
          { spot: "f-sea", at: [-855.5, 0.1, 545], title: "파도를 막는 네 갈래 블록", text: "놀이공원 옆 바닷가 산책로 앞 물가에 쌓인 네 갈래 콘크리트 블록을 '테트라포드'라고 해요. 블록 사이 틈으로 파도가 부서지면서 힘이 약해져, 바닷가 땅과 산책로를 지켜 줘요." },
        ],
      },
    },
    {
      id: "chamseongdan",
      facts: ["마니산 꼭대기에 돌을 쌓아 만든 제단이에요", "아래는 둥글고 위는 네모난 모양이에요", "해마다 개천절에 제사를 지내요"],
      checkin: { radiusM: 300 },
      chapter: "ganghwa",
      name: "마니산 참성단",
      englishName: "CHAMSEONGDAN ALTAR",
      caption: "마니산 꼭대기 · 하늘 제단",
      center: [126.4298, 37.61554],
      height: 14,
      camera: { zoom: 19.2, pitch: 60, bearing: 0 },
      // 코드로 만든 모델(tools/make_chamseongdan.py). 제단 크기는 알려진 수치, 바위 둔덕은 덧붙인 것입니다.
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 바위 능선 위 둥근 아랫단과 네모 윗단, 소사나무. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/chamseongdan/chamseongdan.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      // 지도에 그려지는 네모 상자(제단 자리)를 숨깁니다.
      map: { clearing: [126.429460, 37.615360, 126.430140, 37.615720], groupedFeatureIds: [4809932340] },
    },
    {
      id: "ganghwa-anglican",
      facts: ["1900년에 지은 한옥 모양의 성당이에요", "겉은 한옥, 안은 서양 성당(바실리카) 방식이에요", "궁궐을 짓던 도편수가 공사를 이끌었다고 전해져요"],
      checkin: { radiusM: 120 },
      chapter: "ganghwa",
      name: "성공회 강화성당",
      englishName: "GANGHWA ANGLICAN CHURCH",
      caption: "1900 · 한옥으로 지은 성당",
      center: [126.48621, 37.74858],
      height: 12,
      camera: { zoom: 18.8, pitch: 62, bearing: 43 },
      // 위키미디어 공용 사진으로 Tripo 에서 만든 모델. assets/ganghwa-anglican/ATTRIBUTION.md 참고. 지도의 건물 윤곽(약 10×26m)에 맞췄습니다. 정면이 남서쪽을 본다고 보고 돌렸습니다(어림).
      model: { url: "./assets/ganghwa-anglican/ganghwa-anglican.glb?v=20261208cl", base: "./assets/ganghwa-anglican/ganghwa-anglican-base.glb?v=20261223d", fit: "footprint", footprint: [10.5, 26], headingDeg: 43, brightness: 0.9 },
      map: { clearing: [126.48604, 37.748445, 126.48637, 37.748715], groupedFeatureIds: [4709090280] },
    },
    {
      id: "gapgotdon",
      facts: ["강화도와 육지 사이 좁은 바닷길을 지키던 작은 요새예요", "몽골군이 끝내 이 바다를 건너지 못했다는 이야기가 전해져요", "1866년 병인양요 때 프랑스군이 이곳으로 들어왔어요"],
      checkin: { radiusM: 200 },
      chapter: "ganghwa",
      name: "갑곶돈대",
      englishName: "GAPGOT FORT",
      caption: "1679 · 강화로 건너는 나루",
      center: [126.51656, 37.7331],
      height: 6,
      camera: { zoom: 18.0, pitch: 58, bearing: 60 },
      // 코드로 직접 만든 모델 (tools/make_gapgotdon.py). 위치는 카카오맵 '강화 갑곶돈' 기준이고 방향은 어림값입니다.
      model: { url: "./assets/gapgotdon/gapgotdon.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.516025, 37.732659, 126.517184, 37.733587], site: [[[126.516549,37.733587],[126.51647,37.73358],[126.51618,37.733441],[126.516118,37.733368],[126.516153,37.733176],[126.516025,37.732971],[126.516203,37.732708],[126.516282,37.732659],[126.516559,37.732746],[126.516785,37.732741],[126.517184,37.732986],[126.517174,37.733058],[126.516984,37.733334],[126.516758,37.733408]]] },
    },
    {
      id: "bupyeong-museum",
      facts: ["부평의 옛 모습과 사람들의 생활을 모아 보여 주는 박물관이에요", "부평은 넓은 들에서 공장과 일터의 도시로 바뀌었어요", "일제강점기 조병창과 미군 기지의 이야기도 만날 수 있어요"],
      checkin: { radiusM: 150 },
      chapter: "bupyeong",
      name: "부평역사박물관",
      englishName: "BUPYEONG HISTORY MUSEUM",
      caption: "부평의 어제와 오늘",
      center: [126.737809, 37.51217],
      height: 14,
      camera: { zoom: 18.3, pitch: 60, bearing: 30 },
      // 코드로 직접 만든 모델 (tools/make_bupyeong_museum.py). 실제 미터·실제 방향이고 둘레 광장·나무까지 들어 있어요. assets/bupyeong-museum/ATTRIBUTION.md 참고.
      model: { url: "./assets/bupyeong-museum/bupyeong-museum.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.737424, 37.51199, 126.738194, 37.51235], groupedFeatureIds: [69134220] },
    },
    {
      id: "camp-market",
      facts: ["일제강점기 조병창, 광복 뒤 미군 기지로 쓰이며 오랫동안 담장 안에 막혀 있던 땅이에요", "2019년부터 땅을 돌려받기 시작해 시민에게 조금씩 열리고 있어요", "앞으로 시민공원으로 꾸밀 계획이에요"],
      checkin: { radiusM: 200 },
      chapter: "bupyeong",
      name: "캠프마켓",
      englishName: "CAMP MARKET",
      caption: "80년 만에 열린 담장",
      center: [126.71394, 37.49331],
      height: 32,
      camera: { zoom: 17.4, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_map_from_walk.py). 걸어보기 장면의 정문 광장·잔디·주물공장을 오려 왔어요.
      model: { url: "./assets/camp-market/camp-market-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.712906, 37.492383, 126.715209, 37.494291], site: [[[126.713125,37.494184],[126.712951,37.4938],[126.713001,37.493177],[126.712906,37.492772],[126.712996,37.492479],[126.713305,37.492391],[126.713868,37.492383],[126.71496,37.492494],[126.715059,37.493157],[126.715209,37.493228],[126.715209,37.49345],[126.715014,37.493597],[126.714965,37.494045],[126.715044,37.494093],[126.71472,37.494216],[126.713644,37.494291]]] },
      // 걸어 보기: 코드로 만든 캠프마켓 장면 (tools/make_walk_campmarket.py, 보도 사진을 보고 맞춘 어림 모형)
      walk: {
        start: "start",
        fwLift: 35,   // 불꽃놀이: 가로수 위로 보이게 더 높이 쏘아요
        startTurn: 0.25,   // 첫 화면: 정문 간판과 가로수 길이 곧장 보이게
        ambience: "열린 공원 잔디밭 사람들",
        model: { url: "./assets/walk/campmarket.glb?v=20261223d", parts: "./assets/walk/campmarket-movers.glb?v=20261223d", brightness: 0.95 },
        fragments: [
          { spot: "gate", title: "옛 정문과 '정지' 표지판", text: "광복 뒤 이곳은 오랫동안 미군 기지였어요. 정문에는 한글과 영어로 '정지 STOP'이라고 쓴 표지판이 서 있었고, 허락받은 사람만 들어갈 수 있었어요.", michu: "옛날엔 여기서 꼭 멈춰야 했대. 이제는 우리도 들어갈 수 있어!" },
          { spot: "wall", title: "허문 담장과 옛 사진", text: "높은 담장과 철조망 때문에 사람들은 80년 넘게 안을 볼 수 없었어요. 2019년부터 땅을 돌려받기 시작했고, 2020년 10월 처음으로 시민에게 문을 열었어요. 담장을 허문 자리에 옛 사진들을 걸어 두었어요.", michu: "사진 속에 옛날 공장이랑 기지 모습이 보여!" },
          { spot: "ascom", title: "애스컴시티와 음악 클럽", text: "광복 뒤 이곳에 미군 군수지원사령부(ASCOM)가 들어서자, 사람들은 부평 일대를 '애스컴시티'라고 불렀어요. 기지 옆 신촌에는 20곳이 넘는 음악 클럽이 있었고, 많은 가수와 연주자가 그 무대에 섰어요. 그래서 부평은 한국 대중음악이 자라난 곳으로 꼽혀요.", michu: "저 무대처럼 옛날 클럽에서도 밴드가 신나게 연주했대! 둠칫둠칫~" },
          { spot: "field", title: "모두의 운동장", text: "2020년 10월 첫 문을 연 뒤, 2021년 5월에는 넓은 운동장도 시민에게 열렸어요. 아직 흙을 깨끗하게 고치는 곳이 남아 있고, 앞으로 캠프마켓 전체를 시민공원으로 꾸밀 계획이에요.", michu: "공 차기 딱 좋은 잔디밭이야! 나도 한번 차 볼래." },
          { spot: "area", title: "모두 돌아온 44만㎡", text: "캠프마켓 땅은 모두 약 44만㎡로, 축구장 60개가 넘는 넓이예요. 2019년 12월 A·B구역을 먼저 돌려받았고, 2023년 12월 20일 마지막 D구역까지 돌아왔어요. 인천시는 2030년 무렵 공원을 다 만드는 것을 목표로 하고 있어요.", michu: "은행나무 길이 저 끝 D구역 철망까지 쭉 이어져! 진짜 넓다~" },
          { spot: "bakery", title: "미군 빵 공장", text: "기지 안에는 주한미군에게 보낼 빵을 굽던 큰 빵 공장이 있었어요. 빵 공장은 2021년 무렵 평택에 새로 지은 곳으로 옮겨 갔어요.", michu: "갓 구운 빵 냄새가 날 것만 같아! 하루에 얼마나 많이 구웠을까?" },
          { spot: "foundry", title: "조병창 주물공장과 굴뚝", text: "1939년부터 일제는 이곳에 무기를 만드는 공장 '조병창'을 세웠어요. 많은 조선 사람들이 끌려와 힘들게 일했어요. 쇠를 녹이던 주물공장과 높은 굴뚝이 지금도 남아 있어요. 이 구역은 아직 흙을 고치는 중이라 철망 밖에서만 볼 수 있어요.", michu: "굴뚝이 정말 높다… 여기서 일한 사람들을 잊지 말자." },
          { spot: "soil", title: "다이옥신 흙 정화", text: "미군 기지였던 땅의 흙에서 몸에 해로운 다이옥신과 기름, 중금속이 나왔어요. A구역의 다이옥신 흙은 2021년 11월 깨끗하게 고쳐졌는데, 이렇게 많은 다이옥신 흙을 정화한 건 우리나라에서 처음이었어요. 철망 너머 D구역 흙도 차례로 고쳐 나갈 거예요.", michu: "파란 덮개 씌운 흙더미 보여? 저 흙도 깨끗해질 차례를 기다리고 있어!" },
          { spot: "dbuild", title: "남길 건물, 기록할 건물", text: "철망 너머 D구역에는 조병창과 미군 기지 시절의 옛 건물들이 남아 있어요. 2025년 9월, 시민들이 참여한 위원회는 역사 가치가 높은 건물 16개는 남기고 10개는 사진과 기록으로 남기자고 정했어요.", michu: "하얀 천을 두른 건물도 보여! 어떤 건물이 오래오래 남게 될까?" },
        ],
      },
    },
    {
      id: "gyeyang-fortress",
      facts: ["삼국 시대에 처음 쌓았다고 전하는 돌성으로, 성벽 길이는 1,184m예요", "성 안 우물(집수정)에서 『논어』가 적힌 나무 조각(목간)이 나왔어요", "계양산성박물관은 우리나라 첫 산성 전문 박물관이에요"],
      checkin: { radiusM: 150 },
      chapter: "bupyeong",
      name: "계양산성박물관",
      englishName: "GYEYANG FORTRESS MUSEUM",
      caption: "산 위의 돌성과 우물 속 글",
      center: [126.727047, 37.547987],
      height: 12,
      camera: { zoom: 17.6, pitch: 60, bearing: 10 },
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 비스듬히 얹힌 초록 지붕의 박물관과 산성 돌벽. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/gyeyang-fortress/gyeyang-fortress.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.726397, 37.547593, 126.727851, 37.548634], site: [[[126.727777,37.548576],[126.727668,37.548624],[126.727531,37.548634],[126.726691,37.5486],[126.726557,37.548576],[126.72648,37.548539],[126.726415,37.548449],[126.726397,37.548281],[126.726425,37.547831],[126.726493,37.5477],[126.726635,37.547643],[126.727029,37.547593],[126.727579,37.547599],[126.727754,37.547653],[126.727813,37.547754],[126.727851,37.54813],[126.727838,37.548453]]] },
    },
    {
      id: "bupyeong-dohobu",
      facts: ["조선 시대 부평도호부 관아 가운데 지금은 내아 한 채만 남았어요", "부평초등학교 안에 있어요. 앞면 6칸·옆면 2칸의 팔작지붕 집이에요", "곁에 약 600년 된 은행나무와 긴 돌로 쌓은 네모 연못이 있어요"],
      checkin: { radiusM: 150 },
      chapter: "bupyeong",
      name: "부평도호부청사",
      englishName: "BUPYEONG DOHOBU OFFICE",
      caption: "학교 안의 옛 관청",
      center: [126.724922, 37.541637],
      height: 8,
      camera: { zoom: 18.6, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 학교 안에 남은 청사 한 채와 어사대·욕은지·은행나무. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/bupyeong-dohobu/bupyeong-dohobu.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.72454, 37.541222, 126.725375, 37.542011], site: [[[126.724626,37.541996],[126.724558,37.541909],[126.72454,37.541717],[126.724565,37.541549],[126.724552,37.541355],[126.724582,37.541283],[126.724663,37.541242],[126.724944,37.541222],[126.725102,37.541242],[126.725256,37.541298],[126.725314,37.54135],[126.725347,37.541426],[126.725375,37.541711],[126.72536,37.541804],[126.725291,37.541918],[126.725229,37.541967],[126.725143,37.541993],[126.724725,37.542011]]] },
    },
    {
      id: "mitsubishi-houses",
      facts: ["일제강점기 미쓰비시제강 인천제작소 노동자들의 숙소였어요", "여러 집이 한 지붕 아래 줄지어 붙어 있어 '줄사택'이라 불러요", "2024년 국가등록문화유산이 되었어요"],
      checkin: { radiusM: 150 },
      chapter: "bupyeong",
      name: "미쓰비시 줄사택",
      englishName: "MITSUBISHI ROW HOUSES",
      caption: "한 지붕 아래 줄지은 집",
      center: [126.716891, 37.487037],
      height: 6,
      camera: { zoom: 18.4, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 남북으로 긴 네 줄의 줄사택. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/mitsubishi-houses/mitsubishi-houses.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.716423, 37.486618, 126.717557, 37.487406], site: [[[126.716481,37.487352],[126.716435,37.48726],[126.716423,37.487056],[126.716443,37.486748],[126.716489,37.486663],[126.716633,37.486623],[126.717017,37.486618],[126.71739,37.486653],[126.717498,37.4867],[126.717539,37.4868],[126.717557,37.487176],[126.717533,37.487275],[126.717468,37.487344],[126.717274,37.487385],[126.716674,37.487406],[126.716549,37.487388]]] },
    },
    {
      id: "bupyeong-tunnel",
      facts: ["일제가 조병창 공장을 땅속으로 옮기려고 함봉산 자락에 판 굴이에요", "함봉산 일대에서 20곳이 넘는 굴이 확인되었어요", "지금은 해설사와 함께 일부 굴을 둘러볼 수 있어요"],
      checkin: { radiusM: 150 },
      chapter: "bupyeong",
      name: "부평 지하호",
      englishName: "BUPYEONG TUNNELS",
      caption: "산속에 남은 땅굴",
      center: [126.702016, 37.493787],
      height: 10,
      camera: { zoom: 17.8, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_bupyeong_tunnel.py). 위치는 구글 지도 '부평토굴 C1' 기준이고 굴의 수와 방향은 어림값입니다.
      model: { url: "./assets/bupyeong-tunnel/bupyeong-tunnel.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.701533, 37.493417, 126.702564, 37.494227], site: [[[126.701874,37.494227],[126.701786,37.494177],[126.701544,37.493888],[126.701533,37.493807],[126.70156,37.49354],[126.701597,37.49348],[126.701689,37.493437],[126.702166,37.493417],[126.702526,37.493608],[126.702564,37.49367],[126.702559,37.493736],[126.702342,37.494078],[126.702003,37.494218]]] },
    },
    // ── 새 랜드마크 11곳 (2026-12-05) — 3D 모델은 tools/make_new_landmarks.py 로 만든 단순한 모델이에요 ──
    // ── 송도(문학·연수) ──
    {
      id: "incheon-dohobu",
      facts: ["조선 시대 인천 고을을 다스리던 관아예요", "인천은 1459년(세조 5) 도호부로 올라갔어요", "문학초등학교 안에 객사 일부와 동헌이 남았고, 문학경기장 옆에 옛 관아를 재현했어요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "인천도호부 관아",
      englishName: "INCHEON DOHOBU OFFICE",
      caption: "문학산 아래 고을의 중심",
      // 좌표: OpenStreetMap '인천도호부청사' 재현 관아(문학경기장 옆) 영역 중심. 원래 건물(문학초 안)은 약 430m 서쪽
      center: [126.687803, 37.439069],
      height: 8,
      camera: { zoom: 18.4, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 재현 관아의 객사·삼문·동헌·중문·아문·공수. 건물 자리·크기는 OpenStreetMap 윤곽, 나머지 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/incheon-dohobu/incheon-dohobu.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.687043, 37.438447, 126.688531, 37.43976], site: [[[126.687148,37.439687],[126.687086,37.439601],[126.687063,37.439491],[126.687077,37.439068],[126.687043,37.438809],[126.687054,37.438634],[126.687126,37.438513],[126.687268,37.438463],[126.687554,37.438447],[126.6883,37.438474],[126.688425,37.438511],[126.6885,37.438643],[126.688531,37.439098],[126.68848,37.439548],[126.688422,37.439673],[126.688257,37.43973],[126.687548,37.43976],[126.687297,37.439742]]] },
    },
    {
      id: "incheon-hyanggyo",
      facts: ["인천 고을의 향교로, 인천도호부 관아 바로 옆에 있어요", "입구에 홍살문과 하마비가 서 있어요", "앞에는 명륜당, 뒤에는 대성전을 둔 '전학후묘' 배치예요"],
      checkin: { radiusM: 150 },
      chapter: "songdo",
      name: "인천향교",
      englishName: "INCHEON HYANGGYO",
      caption: "옛 배움이 새 배움을 만나다",
      // 좌표: OpenStreetMap '인천향교' 건물 중심
      center: [126.686954, 37.439534],
      height: 7,
      camera: { zoom: 18.6, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 대성전·동재·서재·명륜당·외삼문·홍살문. 건물 자리·크기는 OpenStreetMap 윤곽, 나머지 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/incheon-hyanggyo/incheon-hyanggyo.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.686535, 37.438879, 126.687427, 37.439781], site: [[[126.687315,37.439736],[126.687135,37.439775],[126.68694,37.439781],[126.686672,37.439755],[126.686608,37.43973],[126.686561,37.439685],[126.686535,37.439604],[126.686551,37.439281],[126.686608,37.438984],[126.68667,37.438906],[126.68677,37.43888],[126.687169,37.438879],[126.687255,37.438898],[126.687311,37.438938],[126.687353,37.439023],[126.687403,37.439228],[126.687427,37.43953],[126.687407,37.439652]]] },
    },
    {
      id: "woninjae",
      facts: ["인천 이씨(인주 이씨) 이허겸의 묘를 돌보고 제사를 준비하는 재실이에요", "이 집안에서 왕비가 여럿 나와 고을 이름과 등급이 높아졌어요", "원인재역 이름이 여기서 나왔어요"],
      checkin: { radiusM: 150 },
      chapter: "songdo",
      name: "원인재",
      englishName: "WONINJAE",
      caption: "'인천'이라는 이름의 비밀",
      // 좌표: OpenStreetMap '원인재' 영역 중심 (원인재역 1번 출구 근처)
      center: [126.691208, 37.414417],
      height: 6,
      camera: { zoom: 18.6, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 네모 담장 안 일곱 채. 건물 자리·크기는 OpenStreetMap 윤곽, 나머지 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/woninjae/woninjae.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.690674, 37.414024, 126.691739, 37.414823], site: [[[126.691631,37.414745],[126.691534,37.4148],[126.69139,37.414823],[126.690923,37.414788],[126.690802,37.414742],[126.690728,37.414642],[126.690674,37.414478],[126.690712,37.414179],[126.690754,37.414105],[126.690858,37.414063],[126.691273,37.414024],[126.691534,37.414042],[126.691654,37.414082],[126.691712,37.414176],[126.691687,37.414408],[126.691739,37.414477],[126.691693,37.414654]]] },
    },
    // ── 영종 ──
    {
      id: "yeongjongjin",
      facts: ["1653년 남양에 있던 영종진을 자연도로 옮기며 섬 이름이 영종도가 되었어요", "1875년 운요호의 공격으로 성과 마을이 불탔어요", "지금은 재현한 성곽과 태평루, 영종역사관이 있는 공원이에요"],
      checkin: { radiusM: 250 },
      chapter: "yeongjong",
      name: "영종진",
      englishName: "YEONGJONGJIN FORT",
      caption: "섬 이름이 된 바다의 진",
      // 좌표: 항공사진에서 태평루 자리를 눈으로 짚은 어림값(예전 좌표는 약 370 m 서쪽 빈 들판이었어요)
      center: [126.580384, 37.489873],
      height: 7,
      camera: { zoom: 18.2, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites2.py). 태평루와 돌마당·둥근 광장·산책로·여장. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/yeongjongjin/yeongjongjin.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.579061, 37.489236, 126.581255, 37.490456], site: [[[126.579122,37.490288],[126.579061,37.490011],[126.57908,37.489639],[126.57916,37.489471],[126.579337,37.489356],[126.579632,37.48929],[126.579681,37.489236],[126.579779,37.489284],[126.580466,37.489287],[126.581002,37.489371],[126.581206,37.48951],[126.581251,37.489675],[126.581255,37.490162],[126.581206,37.490297],[126.581066,37.490393],[126.580753,37.490438],[126.579522,37.490456],[126.579273,37.490405]]] },
    },
    {
      id: "yonggungsa",
      facts: ["신라 때 원효대사가 세웠다고 전하는 절이에요", "흥선 대원군이 다시 짓고 '용궁사'라는 이름과 편액을 남겼어요", "입구에 천 년이 넘었다고 전하는 느티나무 두 그루가 서 있어요"],
      checkin: { radiusM: 200 },
      chapter: "yeongjong",
      name: "용궁사",
      englishName: "YONGGUNGSA TEMPLE",
      caption: "천 년 느티나무가 지키는 절",
      // 좌표: 국가유산청 공공데이터 '용궁사'
      center: [126.528004, 37.497184],
      height: 9,
      camera: { zoom: 18.4, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 대웅보전·관음전·칠성각·요사채·범종각·연못과 느티나무 두 그루. 건물 자리·크기는 OpenStreetMap 윤곽, 나머지 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/yonggungsa/yonggungsa.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.527333, 37.496716, 126.528846, 37.49779], site: [[[126.52872,37.497661],[126.528564,37.497724],[126.528141,37.49779],[126.527611,37.497724],[126.527502,37.497685],[126.527428,37.497594],[126.527333,37.497153],[126.527365,37.496951],[126.527463,37.496804],[126.527666,37.496729],[126.528075,37.496756],[126.528366,37.496716],[126.528551,37.496733],[126.528722,37.4968],[126.528817,37.496905],[126.528846,37.497069],[126.528788,37.497304],[126.528783,37.497561]]] },
    },
    {
      id: "mulchido",
      facts: ["거센 물살을 받아친다는 뜻의 옛 이름 '물치도'를 2020년 되찾았어요", "1866년 프랑스 함대, 1871년 미국 함대가 이 섬 앞바다에 머물렀어요", "숲이 우거진 무인도로, 지금은 들어갈 수 없어요"],
      // 들어갈 수 없는 섬이라 바닷가(구읍뱃터 쪽)에서 바라봐도 되도록 반경을 넓게 잡았어요. 현장에서 다시 확인할 것
      checkin: { radiusM: 1500 },
      chapter: "yeongjong",
      name: "물치도(작약도)",
      englishName: "MULCHIDO ISLAND",
      caption: "외국 함대가 머문 숲의 섬",
      // 좌표: OpenStreetMap 섬 해안선 중심 (동서 약 500m, 남북 약 260m)
      center: [126.588766, 37.497555],
      height: 14,
      camera: { zoom: 16.4, pitch: 55, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 숲 섬과 모래톱·방파제·등대. 섬 윤곽은 어림값입니다.
      model: { url: "./assets/mulchido/mulchido.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.586286, 37.496304, 126.591552, 37.498878], site: [[[126.586286,37.497758],[126.586357,37.497049],[126.586909,37.496488],[126.587631,37.496304],[126.588103,37.496424],[126.588201,37.496304],[126.588424,37.496488],[126.590144,37.496552],[126.59116,37.496864],[126.591552,37.497169],[126.591552,37.497885],[126.59124,37.498126],[126.589779,37.498453],[126.588959,37.498878],[126.587382,37.49863],[126.586909,37.498439]]] },
    },
    // ── 강화 ──
    {
      id: "yeonmudang",
      facts: ["1870년 강화의 군사들을 훈련시키려고 지은 건물이었어요", "1876년 이곳에서 조일수호조규(강화도 조약)를 맺었어요", "지금은 건물 없이 '연무당 옛터' 비석만 남았어요"],
      checkin: { radiusM: 150 },
      chapter: "ganghwa",
      name: "연무당 옛터",
      englishName: "YEONMUDANG SITE",
      caption: "훈련장에서 맺은 조약",
      // 좌표: 한국학중앙연구원 DH 교육용 위키 '연무당옛터' (공식 기관 좌표로는 아직 교차 확인 못 함)
      center: [126.476715, 37.747643],
      height: 5,
      camera: { zoom: 18.6, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_new_landmarks.py). 건물 없이 남은 옛터 비석과 작은 박석 마당만 나타냈습니다. 비석 모양은 확인하지 못해 단순한 돌기둥으로 했어요.
      model: { url: "./assets/yeonmudang/yeonmudang.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.476595, 37.747543, 126.476835, 37.747743] },
    },
    {
      id: "deokjinjin",
      facts: ["병자호란 뒤 강화도를 지키려고 만든 12진보 가운데 하나예요", "1867년 '다른 나라 배는 지나가지 말라'는 경고비를 세웠어요", "신미양요 때 부서진 문루(공조루)를 1976년 다시 세웠어요"],
      checkin: { radiusM: 250 },
      chapter: "ganghwa",
      name: "덕진진",
      englishName: "DEOKJINJIN FORT",
      caption: "다른 나라 배는 지나가지 말라",
      // 좌표: 국가유산포털 '강화 덕진진' 위치정보
      center: [126.524394, 37.649317],
      height: 9,
      camera: { zoom: 18.4, pitch: 62, bearing: -90 },
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 공조루·성벽·남장포대·바닷가 자리는 OpenStreetMap, 덕진돈대와 숲은 어림값입니다.
      model: { url: "./assets/deokjinjin/deokjinjin.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.524212, 37.649173, 126.524576, 37.649461] },
    },
    {
      id: "yongheunggung",
      facts: ["조선 제25대 왕 철종이 왕이 되기 전에 살던 집(잠저)이에요", "1853년 강화유수 정기세가 지금의 건물을 짓고 '용흥궁'이라 이름 붙였어요", "단청 없이 소박한 살림집 모양의 기와집이에요"],
      checkin: { radiusM: 150 },
      chapter: "ganghwa",
      name: "용흥궁",
      englishName: "YONGHEUNGGUNG",
      caption: "농부 청년이 왕이 된 집",
      // 좌표: 국가유산포털 '강화 용흥궁' 위치정보
      // 강화읍 동문안길21번길의 실제 자리(카카오맵·구글 지도로 확인, 2026-12-23). 전에는 용흥궁공원 한가운데에 잘못 서 있었어요.
      center: [126.485766, 37.747931],
      height: 7,
      camera: { zoom: 18.8, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_new_landmarks.py). 단청 없는 안채·행랑채·비각과 돌담을 단순하게 나타냈고, 배치는 어림값입니다.
      model: { url: "./assets/yongheunggung/yongheunggung.glb?v=20261223a", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.485401, 37.747626, 126.486201, 37.748249], site: [[[126.485779,37.748249],[126.485674,37.748247],[126.485553,37.748204],[126.48544,37.748134],[126.485401,37.748075],[126.485449,37.747718],[126.485484,37.747666],[126.485548,37.747631],[126.485693,37.747626],[126.485947,37.747671],[126.486036,37.747736],[126.486195,37.747929],[126.486201,37.747989],[126.486158,37.748054]]] },
    },
    // ── 부평 ──
    {
      id: "gulpocheon",
      facts: ["'굴포'는 사람이 흙을 파낸 개울이라는 뜻이에요", "고려와 조선 때 한강과 서해를 잇는 운하를 파려다 바위 고개에 막혀 멈췄다고 전해요", "콘크리트로 덮여 있던 물길이 2025년 12월 다시 열렸어요"],
      checkin: { radiusM: 250 },
      chapter: "bupyeong",
      name: "굴포천",
      englishName: "GULPOCHEON STREAM",
      caption: "800년 이어진 뱃길의 꿈",
      // 좌표: OpenStreetMap 굴포천 복원 구간(부흥로 바로 북쪽). 복원 구간은 부평1동 행정복지센터 ~ 부평구청
      center: [126.720511, 37.499525],
      height: 4,
      camera: { zoom: 17.8, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites3.py). 직선 물길과 돌 축대·다리·징검다리. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/gulpocheon/gulpocheon.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.720268, 37.49919, 126.720934, 37.500405], site: [[[126.720268,37.500403],[126.720268,37.49919],[126.720435,37.49919],[126.720451,37.499255],[126.720511,37.499278],[126.720717,37.499274],[126.720765,37.499232],[126.720765,37.49919],[126.720934,37.49919],[126.720934,37.500403],[126.72077,37.500405],[126.720749,37.500355],[126.720688,37.500331],[126.720482,37.500336],[126.720445,37.500361],[126.720435,37.500403]]] },
    },
    {
      id: "bupyeong-hyanggyo",
      facts: ["고려 때 처음 세웠다고 전하는 부평 고을의 향교예요", "앞에는 공부하는 명륜당, 뒤에는 제사를 지내는 대성전이 있어요", "지금도 봄·가을에 성현께 올리는 제사(석전)를 지내요"],
      checkin: { radiusM: 150 },
      chapter: "bupyeong",
      name: "부평향교",
      englishName: "BUPYEONG HYANGGYO",
      caption: "들판 아이도 글을 배운 학교",
      // 좌표: 항공사진에서 향교 건물들의 가운데를 눈으로 짚은 어림값(예전 좌표는 서쪽 빈터였어요)
      center: [126.720480, 37.539682],
      height: 7,
      camera: { zoom: 18.6, pitch: 60, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites.py). 외삼문·명륜당·동재·서재·내삼문·대성전. 배치는 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/bupyeong-hyanggyo/bupyeong-hyanggyo.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.720015, 37.539278, 126.720917, 37.540076], site: [[[126.720841,37.540056],[126.720739,37.540076],[126.720555,37.54006],[126.720302,37.540065],[126.720149,37.540025],[126.720071,37.539967],[126.720015,37.539845],[126.72004,37.539515],[126.720078,37.539418],[126.720158,37.539346],[126.72027,37.5393],[126.720407,37.539278],[126.720744,37.539289],[126.720857,37.539335],[126.720891,37.539417],[126.720917,37.539757],[126.720905,37.539965],[126.720882,37.540021]]] },
    },
    // ── 오늘의 인천 6곳 (2026-12-05) — 3D 모델은 tools/make_civic_landmarks.py 로 만든 단순한 모델이에요 ──
    // 사실 확인 메모: docs/civic-landmarks-notes.md
    {
      id: "munhak-stadium",
      facts: ["2002 한일 월드컵 경기가 세 번 열린 경기장이에요", "2002년 6월 14일 박지성 선수의 골로 우리나라가 처음 월드컵 16강에 올랐어요", "돛대 24개가 하얀 막 지붕을 받치고 있어요", "바로 옆에 인천 1호선 문학경기장역이 있어요"],
      checkin: { radiusM: 250 },
      chapter: "songdo",
      name: "인천문학경기장",
      englishName: "INCHEON MUNHAK STADIUM",
      caption: "2002 · 16강의 기적",
      // 좌표: OpenStreetMap way 71498193 '인천문학경기장' 윤곽 중심 (약 251 × 259 m)
      center: [126.690709, 37.435154],
      height: 45,
      camera: { zoom: 16.4, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델. 트랙·관중석·돛처럼 부푼 막 지붕과 돛대 24개를 단순하게 나타냈고, 높이는 어림값입니다.
      model: { url: "./assets/munhak-stadium/munhak-stadium.glb?v=20261212q3", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.688875, 37.433603, 126.692538, 37.436705], site: [[[126.690591,37.436705],[126.690189,37.436647],[126.689865,37.436536],[126.689344,37.436195],[126.688968,37.435648],[126.688875,37.435038],[126.68906,37.434476],[126.689515,37.433977],[126.690076,37.433698],[126.690736,37.433603],[126.691383,37.433714],[126.692017,37.434071],[126.692426,37.434623],[126.692538,37.435228],[126.692366,37.435811],[126.691911,37.436326],[126.691297,37.436626]]] },
    },
    {
      id: "sorae-port",
      facts: ["1937년 수인선 협궤열차의 소래역이 생기며 커진 포구예요", "소래철교(126.5m)는 우리나라에 마지막으로 남은 협궤 철교예요", "2017년 큰불 뒤 2020년 12월 새 어시장이 문을 열었어요"],
      checkin: { radiusM: 250 },
      chapter: "songdo",
      name: "소래포구",
      englishName: "SORAE PORT",
      caption: "꼬마기차와 새우젓 포구",
      // 좌표: OpenStreetMap '소래포구종합어시장'(way 729948157)에서 갯골 쪽으로 약 85m. 모델은 실제 방위 그대로예요
      center: [126.737822, 37.398197],
      height: 10,
      camera: { zoom: 17.0, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_map_from_walk.py · make_sites2.py). 어시장·역사관·꼬마기차는 걸어보기와 같은 것. 물가 선과 두 철교·장도포대지 자리는 OpenStreetMap, 시장 지붕과 배는 어림으로 채웠습니다.
      model: { url: "./assets/sorae-port/sorae-port-map.glb?v=20261223e", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.735805, 37.395334, 126.741663, 37.399805], site: [[[126.741119,37.399765],[126.740714,37.399718],[126.739973,37.399805],[126.739973,37.399403],[126.737287,37.397671],[126.737138,37.397679],[126.736882,37.397396],[126.735805,37.396735],[126.735904,37.39605],[126.736052,37.395806],[126.736408,37.39553],[126.737218,37.395334],[126.74023,37.395334],[126.740843,37.395452],[126.741386,37.395806],[126.741643,37.396412],[126.741663,37.398514],[126.741544,37.399088]]] },
      // 걸어 보기: 코드로 만든 소래포구 장면 (tools/make_walk_sorae.py, 사진을 보고 맞춘 어림 모형)
      walk: {
        plant: {   // 포구 길가의 은행나무와 꽃밭
          rows: [
            { from: [-190, -50.5], to: [100, -50.5], step: 13, tree: [6.6, 6], jitter: 0.6 },
            { from: [-188, -34.6], to: [100, -34.6], step: 6.5, bush: [0.8, 0.8, 1], jitter: 0.8 }, { from: [-185, -34.2], to: [100, -34.2], step: 13, bush: [0.75, 0.8, 0, "#e2557a", "#f4eef0", "#ee8fae"], jitter: 0.6 },
          ],
        },
        start: "start",
        ambience: "소래포구 어시장 사람들",
        model: { url: "./assets/walk/sorae.glb?v=20261222f", parts: "./assets/walk/sorae-movers.glb?v=20261222f", brightness: 0.95 },
        fragments: [
          { spot: "train", title: "수인선 꼬마기차", text: "1937년부터 1995년까지 수원과 인천을 오가던 수인선 기차가 소래역에 섰어요. 철길 폭이 76.2cm로 좁아서 '꼬마기차'라고 불렀어요. 소금과 젓갈도 실어 날랐답니다.", michu: "칙칙폭폭! 이렇게 작은 기차에 사람도 짐도 가득 탔대!" },
          { spot: "museum", title: "소래역사관", text: "2012년 6월에 문을 연 남동구의 첫 공립박물관이에요. 소래갯벌, 소래포구, 소래염전, 수인선 협궤열차 네 가지 이야기로 사라져 가는 소래의 옛 모습을 모아 두었어요. 안에는 실제의 70% 크기로 다시 만든 협궤열차도 있어요.", michu: "붉은 벽돌 탑이 있는 건물이 역사관이야! 안에도 꼬마기차가 있대." },
          { spot: "bridge", title: "소래철교", text: "꼬마기차가 바다 위 갯골을 건너던 다리예요. 기차가 다니지 않게 된 뒤로는 사람이 걸어서 건너는 다리가 되었어요. 건너편은 시흥 월곶이에요.", michu: "바닥에 철길 자국이 남아 있어! 옛날엔 여기로 기차가 지나갔대." },
          { spot: "market", title: "소래포구 어시장", text: "갓 잡은 꽃게와 새우, 생선이 가득해요. 새우로 담근 새우젓은 소래포구의 자랑이에요. 봄과 가을 꽃게철이면 사람들이 몰려와요.", michu: "꽃게가 집게를 번쩍 들었어! 손가락 조심!" },
          { spot: "shrimp", title: "새우젓의 이름", text: "광복 뒤 고향을 떠나온 사람들이 이곳에 모여 작은 배로 새우를 잡아 젓갈을 담갔어요. 새우젓은 담그는 때에 따라 이름이 달라요. 5월에 담그면 오젓, 6월은 육젓, 가을은 추젓이라고 하고, 김장에는 육젓을 으뜸으로 쳤어요.", michu: "그물이랑 통발 보여? 새우는 작아도 맛은 최고래!" },
          { spot: "port", title: "밀물과 썰물", text: "소래포구는 바다와 이어진 물길인 '갯골' 안에 있어요. 썰물 때는 물이 빠져 배가 갯벌 위에 내려앉고, 밀물이 들어오면 다시 떠올라 바다로 나가요.", michu: "갯벌에 기우뚱 앉은 배 보여? 물이 들어오길 기다리는 중이야." },
          { spot: "saltpan", title: "소래염전과 풍차", text: "옛날 이곳은 바닷물을 햇볕과 바람에 말려 소금을 만드는 넓은 염전이었어요. 지금은 소래습지생태공원이 되어 풍차와 소금창고, 갈대숲을 볼 수 있어요.", michu: "바닷물이 마르면 하얀 소금이 남는대. 소금 더미가 눈처럼 하얘!" },
          { spot: "muja", title: "바퀴를 밟아 물 푸기", text: "염전에서는 바닷물을 저수지, 증발지, 결정지 순서로 옮기며 햇볕과 바람에 점점 짜게 만들어요. 물을 옮길 때는 발로 바퀴를 밟아 돌리는 '무자위'로 바닷물을 퍼 올렸어요. 마지막 결정지 바닥에 하얀 소금이 맺히면 거둬들여요.", michu: "저 아저씨 바퀴 위에서 제자리 걷기 하는 것 같아! 영차영차~" },
          { spot: "wetland", title: "빨간 풀 칠면초와 저어새", text: "갯벌을 붉게 물들이는 풀은 짠 땅에서도 자라는 '칠면초'예요. 소래습지에는 칠면초 같은 염습지 식물과 멸종 위기종 저어새, 흰발농게가 살아요. 2017~2019년에는 이곳에서 멸종 위기 야생동물 18종이 관찰됐어요.", michu: "데크 아래 빨간 풀 보여? 숟가락 부리 저어새도 찾아보자!" },
        ],
      },
    },
    {
      id: "incheon-lock",
      facts: ["밀물과 썰물의 높이 차이가 커서 만든 '배를 위한 물 엘리베이터'예요", "1974년 5만t급과 1만t급 갑거 두 개가 완공됐어요", "일제강점기에 처음 만든 갑문식 선거에는 4,500t급 배가 댔어요"],
      // 갑문 안은 들어갈 수 없어요. 월미도 쪽 갑문홍보관(평일 운영)이나 둘레에서 바라봐요
      checkin: { radiusM: 400 },
      chapter: "port",
      name: "인천항 갑문",
      englishName: "INCHEON PORT LOCK GATES",
      caption: "배를 위한 물 엘리베이터",
      // 좌표: OpenStreetMap '갑문 관제타워'(way 1305364566). 갑거 배치는 OSM 갑문 선분 8개로 잡았고, 갑거 방향에 맞춰 13° 돌렸어요
      center: [126.602122, 37.465636],
      height: 30,
      camera: { zoom: 16.2, pitch: 56, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_map_from_walk.py). 걸어보기 장면의 관제탑·갑거·문·배를 오려 왔어요.
      model: { url: "./assets/incheon-lock/incheon-lock-map.glb?v=20261223e", fit: "none", recenter: false, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.599828, 37.464259, 126.605339, 37.466684], site: [[[126.600259,37.466684],[126.600146,37.466125],[126.599884,37.465177],[126.599828,37.465117],[126.604599,37.464259],[126.604786,37.464774],[126.604927,37.464796],[126.605292,37.464752],[126.605339,37.464946],[126.604983,37.465035],[126.60487,37.465102],[126.604889,37.465237],[126.605002,37.465304],[126.605039,37.465423],[126.603802,37.465647],[126.603755,37.465759],[126.60383,37.46605]]] },
      // 걸어 보기: tools/make_walk_lock.py (바다열차 장면과 같은 월미도 섬·같은 좌표, 원점 월미공원역). 갑문 배치는 OSM 갑문 선분, 모양은 사진 참고.
      // 문·갑거 물·배는 150초 시간표로 움직이고(kind: keys), 큰 배에 타서 갑문을 같이 지나요(extras.seats 의 window·offAt).
      walk: {
        plant: {   // 갑문 조경지구: 잔디 화단 앞줄의 꽃과 산책길 안쪽 산울타리 (갑거와 나란히, tools/make_walk_lock.py 의 잔디·안내판 자리를 비켜서)
          top: 4,
          rows: [
            { from: [-515.0, 1147.6], to: [-495.5, 1152.0], step: 1.5, bush: [0.8, 0.8, 0, "#d8447f", "#f4eef0", "#e2557a", "#b98ad6"], jitter: 0.25 },
            { from: [-475.0, 1156.7], to: [-451.6, 1161.9], step: 1.5, bush: [0.8, 0.8, 0, "#8fa8e8", "#f1eef8", "#c79be0", "#f0b7cf"], jitter: 0.25 },
            { from: [-446.7, 1163.0], to: [-387.2, 1176.4], step: 1.5, bush: [0.8, 0.8, 0, "#d8447f", "#f4eef0", "#e2557a", "#b98ad6"], jitter: 0.25 },
            { from: [-306.8, 1194.6], to: [-296.0, 1197.0], step: 1.5, bush: [0.8, 0.8, 0, "#8fa8e8", "#f1eef8", "#c79be0", "#f0b7cf"], jitter: 0.25 },
            { from: [-290.7, 1198.2], to: [-251.6, 1207.0], step: 1.5, bush: [0.8, 0.8, 0, "#d8447f", "#f4eef0", "#e2557a", "#b98ad6"], jitter: 0.25 },
            { from: [-245.8, 1208.3], to: [-227.3, 1212.5], step: 1.5, bush: [0.8, 0.8, 0, "#8fa8e8", "#f1eef8", "#c79be0", "#f0b7cf"], jitter: 0.25 },
            { from: [-213.6, 1215.6], to: [-197.0, 1219.3], step: 1.5, bush: [0.8, 0.8, 0, "#d8447f", "#f4eef0", "#e2557a", "#b98ad6"], jitter: 0.25 },
            { from: [-177.5, 1223.7], to: [-136.5, 1232.9], step: 1.5, bush: [0.8, 0.8, 0, "#8fa8e8", "#f1eef8", "#c79be0", "#f0b7cf"], jitter: 0.25 },
            { from: [-520.3, 1134.8], to: [-488.2, 1142.1], step: 1.7, bush: [0.9, 0.72, 2], jitter: 0.1 },
            { from: [-472.5, 1145.6], to: [-412.1, 1159.2], step: 1.7, bush: [0.9, 0.72, 2], jitter: 0.1 },
            { from: [-298.9, 1184.7], to: [-248.2, 1196.2], step: 1.7, bush: [0.9, 0.72, 2], jitter: 0.1 },
            { from: [-232.6, 1199.7], to: [-172.1, 1213.3], step: 1.7, bush: [0.9, 0.72, 2], jitter: 0.1 },
            { from: [-156.5, 1216.8], to: [-119.4, 1225.2], step: 1.7, bush: [0.9, 0.72, 2], jitter: 0.1 },
          ],
        },
        ride: "배", rideIcon: "🚢",
        start: "start",
        ambience: "항구 바다 갈매기 뱃고동 바람",
        model: { url: "./assets/walk/lock.glb?v=20261223d", parts: "./assets/walk/lock-movers.glb?v=20261223d", brightness: 0.95 },
        neighbors: [{ id: "wolmi-theme-park", at: [-842.9, 540.7] }, { id: "wolmi-observatory", at: [-69.7, 746.5], lift: 97.7 }],
        fragments: [
          { spot: "f-elevator", title: "배를 위한 물 엘리베이터", text: "갑문은 문이 두 개 달린 커다란 물 상자(갑거)예요. 배가 들어오면 뒤쪽 문을 닫고, 물을 채우거나 빼서 배를 바깥 물 높이에 맞춰 올리거나 내려요. 높이가 같아지면 앞쪽 문을 열고 배가 나가요.", michu: "물이 빠지는 동안 큰 배가 천천히 내려가는 걸 지켜봐!" },
          { spot: "f-tide", title: "물 높이 눈금판", text: "인천 바다는 밀물과 썰물의 높이 차이가 아주 커서, 큰 날에는 9 m가 넘어요. 갑문이 내항 물을 늘 높게 붙잡아 두기 때문에, 바깥 바다가 썰물이어도 내항의 배들은 언제나 짐을 싣고 내릴 수 있어요.", michu: "물 건너편 벽에 1 m마다 그은 눈금이 보여? 물이 얼마나 오르내리는지 세어 봐!" },
          { spot: "f-gate", at: [-449.9, 1.2, 1165.0], title: "옆으로 미끄러지는 문", text: "인천항 갑문의 문은 양쪽으로 여는 문이 아니라, 벽 속 문집으로 옆으로 미끄러져 들어가는 '롤링 게이트'예요. 갑거마다 바다 쪽과 항구 쪽에 문을 두 겹씩 달아, 한 문을 고칠 때도 갑문을 쓸 수 있게 했어요.", michu: "문이 열릴 때 물 건너편 벽 속으로 쏙 들어가!" },
          { spot: "f-1974", title: "1974년에 완공된 갑문", text: "지금의 인천항 갑문은 1974년 5월 10일 완공됐어요. 최대 5만 t급 배가 드나드는 큰 갑거와 1만 t급 배를 위한 작은 갑거가 있어요. 가운데 흰 관제탑에서 배가 드나드는 순서를 정하고 문과 물을 움직여요.", michu: "관제탑 꼭대기 유리방에서 갑문 전체가 다 보인대." },
          { spot: "f-1918", at: [-509.8, 1.2, 1134.8], title: "100년 전의 첫 갑문", text: "인천항에는 일제강점기인 1918년에 처음 갑문식 선거(독)가 만들어졌어요. 그때 갑문으로는 4,500 t급 배가 드나들 수 있었어요. 배가 커지면서 1974년에 지금의 큰 갑문을 새로 지었어요.", michu: "그때보다 배가 열 배 넘게 커졌네!" },
          { spot: "f-mud", title: "썰물에 드러난 갯벌", text: "갑문 밖 바다는 지금 썰물이라 물이 많이 빠졌어요. 물이 빠지면 바닷가에 넓은 갯벌이 드러나요. 갯벌에는 게·조개·갯지렁이 같은 생물이 많이 살고, 바닷물을 깨끗하게 걸러 주는 일도 해요.", michu: "갑문 안쪽 물이 바깥보다 훨씬 높은 게 보여?" },
        ],
      },
    },
    {
      id: "incheon-city-hall",
      facts: ["1985년에 지은 지상 5층 본관이에요", "그 전에는 1933년에 지은 옛 인천부청사 건물을 시청으로 썼어요", "담장과 주차장을 걷어 내고 만든 시민 광장 '인천애뜰'이 있어요"],
      checkin: { radiusM: 200 },
      chapter: "bupyeong",
      name: "인천시청",
      englishName: "INCHEON CITY HALL",
      caption: "담장을 허문 시민의 마당",
      // 좌표: OpenStreetMap way 238024537 '인천광역시청' 본관 중심 (약 82 × 81 m, 6° 기울어짐)
      center: [126.705138, 37.456058],
      height: 22,
      camera: { zoom: 17.2, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites2.py). 본관·의회·별관 자리는 OpenStreetMap, 타원 잔디광장과 주차장은 항공사진을 눈으로 보고 잰 어림값입니다.
      model: { url: "./assets/incheon-city-hall/incheon-city-hall.glb?v=20261223a", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.703877, 37.454778, 126.706753, 37.456734], site: [[[126.703985,37.456608],[126.703877,37.456368],[126.703896,37.455069],[126.704035,37.454865],[126.704401,37.454786],[126.705359,37.454778],[126.706358,37.454833],[126.70663,37.454943],[126.706728,37.455207],[126.706753,37.456207],[126.706694,37.456474],[126.706585,37.4566],[126.706195,37.456695],[126.704618,37.456734],[126.704223,37.456706]]] },
    },
    {
      id: "incheon-grand-park",
      facts: ["넓이가 약 266만㎡나 되는 인천의 대표 공원이에요", "관모산과 상아산을 품고 있어요", "봄마다 벚꽃축제가 열리고, 남문 쪽에 무료 어린이동물원이 있어요"],
      checkin: { radiusM: 500 },
      chapter: "bupyeong",
      name: "인천대공원",
      englishName: "INCHEON GRAND PARK",
      caption: "관모산 아래 벚꽃 호수",
      // 좌표: OpenStreetMap 중앙 호수(way 237691089) 중심. 공원 전체는 약 2 × 2.4 km
      center: [126.758405, 37.458751],
      height: 15,
      camera: { zoom: 16.8, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites2.py). 호수는 실제 윤곽(OpenStreetMap, 약 340 × 170 m) 그대로, 장미원·광장·숲길은 어림값입니다.
      model: { url: "./assets/incheon-grand-park/incheon-grand-park.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.755489, 37.457199, 126.761085, 37.460721], site: [[[126.755688,37.460238],[126.755489,37.459476],[126.755536,37.458036],[126.755735,37.457637],[126.756085,37.457403],[126.756796,37.457245],[126.75778,37.457199],[126.759826,37.457245],[126.760536,37.457403],[126.760934,37.45772],[126.761085,37.458082],[126.761085,37.459884],[126.760887,37.460283],[126.760593,37.460517],[126.759608,37.460721],[126.75707,37.460721],[126.756256,37.4606]]] },
    },
    {
      id: "ara-waterway",
      facts: ["2012년 5월 25일 열린, 한강과 서해를 잇는 약 18km의 뱃길이에요", "고려·조선 사람들이 파다 멈춘 운하의 꿈이 800여 년 만에 이루어졌어요", "정서진은 서울 광화문의 정서쪽이라는 뜻이고, 조약돌 모양 노을종이 있어요"],
      checkin: { radiusM: 300 },
      chapter: "bupyeong",
      name: "경인아라뱃길 정서진",
      englishName: "GYEONGIN ARA WATERWAY",
      caption: "800년 만에 열린 뱃길",
      // 좌표: OpenStreetMap '아라타워'(way 456919343). 모델은 실제 방위 그대로예요
      center: [126.606878, 37.558381],
      height: 78,
      camera: { zoom: 16.3, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델 (tools/make_sites2.py). 물가 선·여객터미널·아라타워 자리는 OpenStreetMap, 계단 광장·습지·풍력발전기는 어림값입니다.
      model: { url: "./assets/ara-waterway/ara-waterway.glb?v=20261223d", fit: "none", recenter: false, keepY: true, headingDeg: 0, brightness: 0.95 },
      map: { clearing: [126.603174, 37.554454, 126.608992, 37.560074], site: [[[126.6039,37.559847],[126.603448,37.559488],[126.603174,37.558768],[126.603174,37.55575],[126.603341,37.555202],[126.603567,37.554889],[126.604114,37.554587],[126.605137,37.554454],[126.607636,37.554492],[126.608279,37.554672],[126.608707,37.555031],[126.608992,37.55575],[126.608992,37.558768],[126.608814,37.559308],[126.608588,37.559629],[126.608041,37.559932],[126.606982,37.560074],[126.604519,37.560027]]] },
    },
    {
      id: "emigration-museum",
      facts: ["1902년 제물포에서 하와이로 떠난 첫 공식 이민자들의 이야기를 담은 박물관이에요", "2008년 6월 월미공원 안에 문을 연, 우리나라 첫 이민사 박물관이에요", "하와이에 간 사람들은 주로 사탕수수 농장에서 일했어요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "한국이민사박물관",
      englishName: "MUSEUM OF KOREAN EMIGRATION HISTORY",
      caption: "2008 · 바다 건너 떠난 사람들",
      center: [126.600236, 37.470162],
      height: 14,
      camera: { zoom: 18.0, pitch: 58, bearing: 0 },
      // 코드로 직접 만든 모델(tools/make_emigration_museum.py). 원통 전시관 지름(약 34 m)·높이와 옆 동 크기는 사진·위성 사진으로 어림했어요.
      model: { url: "./assets/emigration-museum/emigration-museum.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.599638, 37.469577, 126.601068, 37.470712], site: [[[126.600445,37.4707],[126.600261,37.470712],[126.600057,37.470654],[126.599819,37.470528],[126.59969,37.470392],[126.59965,37.470242],[126.599638,37.469837],[126.599711,37.469697],[126.599834,37.469623],[126.599977,37.469593],[126.600394,37.469577],[126.600598,37.469599],[126.600819,37.469723],[126.601028,37.469959],[126.601068,37.470124],[126.601013,37.47025],[126.600588,37.470626]]] },
    },
    {
      id: "landing-memorial",
      facts: ["1984년 9월 15일, 인천상륙작전이 시작된 날과 같은 날짜에 문을 연 기념관이에요", "청량산 기슭에 화강암으로 지었고, 가운데 계단 위에 높은 '자유수호의 탑'이 있어요", "기념관을 짓는 데 인천 시민들이 모은 성금도 보태졌어요"],
      checkin: { radiusM: 200 },
      chapter: "songdo",
      name: "인천상륙작전기념관",
      englishName: "INCHEON LANDING OPERATION MEMORIAL HALL",
      caption: "1984 · 그날의 바다를 기억해요",
      center: [126.65385, 37.419703],
      height: 29,
      camera: { zoom: 17.3, pitch: 55, bearing: 57 },
      // 코드로 직접 만든 모델(tools/make_landing_memorial.py). 두 건물은 OSM 바닥 모양대로, 돌 켜 수·전시물 배치·깃대 수는 사진으로 어림했어요.
      model: { url: "./assets/landing-memorial/landing-memorial.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.653144, 37.41907, 126.655012, 37.420543], site: [[[126.654306,37.420543],[126.654064,37.420522],[126.653743,37.420378],[126.653283,37.420122],[126.653183,37.420027],[126.653144,37.419944],[126.653183,37.419753],[126.653419,37.419436],[126.653659,37.419171],[126.653853,37.41907],[126.654106,37.419096],[126.654426,37.419243],[126.654892,37.419506],[126.655012,37.419668],[126.654986,37.419833],[126.654844,37.420045],[126.65453,37.420414]]] },
    },
    {
      id: "jayu-park",
      facts: ["자유공원은 1888년에 만든 우리나라 첫 서양식 공원이에요", "기념탑은 1882년 조선과 미국이 맺은 조약의 100주년을 기념해 1982년에 세웠어요", "뾰족한 구조물 8개가 하늘의 한 점을 향해 마주 보는 모양이에요"],
      checkin: { radiusM: 200 },
      chapter: "port",
      name: "자유공원",
      englishName: "JAYU PARK",
      caption: "1888 · 우리나라 첫 서양식 공원",
      center: [126.621684, 37.47602],
      height: 21,
      camera: { zoom: 18, pitch: 50, bearing: 315 },
      // 코드로 직접 만든 모델(tools/make_jayu_park.py). 탑 높이(약 21 m)와 날 너비는 공식 수치가 없어 사진으로 어림했어요.
      model: { url: "./assets/jayu-park/jayu-park.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.621152, 37.475598, 126.622214, 37.476409], site: [[[126.622129,37.476352],[126.621993,37.476398],[126.621705,37.476409],[126.621384,37.4764],[126.621237,37.476352],[126.621178,37.47628],[126.621152,37.47614],[126.621158,37.475804],[126.621222,37.475666],[126.621339,37.475613],[126.621495,37.475598],[126.621954,37.475603],[126.622129,37.475654],[126.622193,37.475741],[126.622214,37.475865],[126.622207,37.476214],[126.622178,37.476298]]] },
      // 걸어 보기: 차이나타운(패루) 장면을 같이 써요. 차이나타운으로 들어와도, 자유공원으로 들어와도 두 곳을 이어서 걸어요.
      // 조각 글의 사실 확인: 인천광역시 지명유래·굿모닝인천, 경기일보(2003), 인천 중구 문화관광(제물포구락부), 인천시 영문 관광 안내. assets/walk/ATTRIBUTION.md
      walk: {
        scene: "paeru",
        start: "p-start", startLook: "p-monument", startPitch: .15,
        ambience: "산 공원 새소리 바람",
        fragments: [
          { spot: "p-first", title: "우리나라 첫 서양식 공원", text: "자유공원은 1888년에 만든 우리나라 최초의 서양식 공원이에요. 서울 탑골공원보다 9년이나 먼저 생겼어요. 인천항이 열린 뒤 이곳에 모여 살던 여러 나라 사람들을 위해 만들었어요.", michu: "백 년이 훨씬 넘은 공원이래! 나무들도 엄청 크다." },
          { spot: "p-hill", title: "응봉산 위의 공원", text: "자유공원은 '응봉산'이라는 작은 산 위에 있어요. 높은 곳이라 인천항과 바다, 인천 시내가 한눈에 내려다보여요.", michu: "헉헉, 오르막이다! 그래도 위에서 보면 바다가 보일 거야." },
          { spot: "p-names", title: "이름이 여러 번 바뀐 공원", text: "처음에는 여러 나라 사람들의 공원이라는 뜻으로 '각국공원' 또는 '만국공원'이라고 불렀어요. 일제강점기에는 '서공원'이 되었다가, 광복 뒤 다시 '만국공원'으로 돌아왔어요. 1957년부터 '자유공원'이라고 불러요.", michu: "이름이 네 개나 있었네! 지금 이름은 자유공원." },
          { spot: "p-sabatin", title: "러시아 기사가 잰 공원", text: "공원을 만들 때 러시아 사람 토목 기사 사바틴이 땅을 재고 설계해 지금 공원의 모습을 갖추었다고 전해져요.", michu: "다른 나라 사람이 설계한 우리나라 공원이구나." },
          { spot: "p-monument", title: "한미수교 100주년 기념탑", text: "1882년 조선과 미국이 조약을 맺은 지 100년이 된 1982년에 세운 탑이에요. 뾰족한 날 8개가 하늘의 한 점을 향해 서로 마주 보고 있어요.", michu: "가운데 서서 위를 올려다봐! 날 끝이 거의 만날 것 같아." },
          { spot: "p-sjr", title: "2층 누각 석정루", text: "'석정루'는 지붕이 여덟 모인 2층 누각이에요. 1966년 이 공원을 30년 넘게 산책하던 한 시민이 지어 기증했어요. 위층에 오르면 월미도와 영종도 쪽 바다가 내려다보여요.", michu: "지붕 모서리가 여덟 개야! 위층에서 서쪽을 보면 월미도랑 바다가 보여." },
          { spot: "p-cherry", title: "벚꽃 피는 산책길", text: "봄이면 공원 산책길에 벚꽃이 가득 피어요. 해마다 4월쯤 벚꽃 축제가 열려 많은 사람이 찾아와요.", michu: "분홍 꽃잎이 눈처럼 날리면 좋겠다!" },
        ],
      },
    },
    {
      id: "daebul-hotel",
      facts: ["대불호텔은 1880년대 후반 제물포에 지은, 우리나라 최초의 서양식 호텔로 알려져 있어요", "붉은 벽돌 3층 건물이었고, 1978년에 헐렸어요", "2018년 옛 모습을 본떠 같은 자리에 전시관으로 다시 지었어요. 유리 바닥 아래로 옛 호텔 터가 보여요"],
      checkin: { radiusM: 120 },
      chapter: "port",
      name: "대불호텔전시관",
      englishName: "DAEBUL HOTEL EXHIBITION HALL",
      caption: "1888 무렵 · 우리나라 첫 서양식 호텔",
      center: [126.620574, 37.473273],
      height: 15,
      camera: { zoom: 19.3, pitch: 60, bearing: 214 },
      // 코드로 직접 만든 모델(tools/make_daebul_hotel.py). 정면 5칸·3층은 사진대로, 옆면·옥상은 일부만 보여 어림했어요.
      model: { url: "./assets/daebul-hotel/daebul-hotel.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.620451, 37.47309, 126.620818, 37.473363] },
    },
    {
      id: "sinpo-market",
      facts: ["인천항이 열린 뒤 생선 가게와 중국 사람들의 채소 가게(푸성귀전)가 모이며 시작된 오래된 시장이에요", "중국 산둥에서 온 농부들이 양파·당근·토마토 같은 새 채소를 길러 팔았어요", "2010년 '신포국제시장'으로 이름을 바꿨고, 2025년 인천지역유산이 되었어요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "신포국제시장",
      englishName: "SINPO INTERNATIONAL MARKET",
      caption: "개항 무렵부터 · 여러 나라가 만난 시장",
      center: [126.627273, 37.471401],
      height: 12,
      camera: { zoom: 17.3, pitch: 55, bearing: -60 },
      // 코드로 직접 만든 모델(tools/make_sinpo_market.py). 아케이드 세 줄은 OSM 위치 그대로이고 지도에서 보이게 지붕을 조금 높였어요. 둘레 가게 건물은 위성 사진 무늬를 보고 만든 것이라 실제와 하나하나 같지 않아요.
      model: { url: "./assets/sinpo-market/sinpo-market.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.626107, 37.470835, 126.628571, 37.471972], site: [[[126.626132,37.471659],[126.626107,37.471276],[126.626145,37.471124],[126.626327,37.47095],[126.626546,37.470879],[126.627049,37.470835],[126.62803,37.470862],[126.628355,37.470953],[126.628495,37.471061],[126.628545,37.471148],[126.628571,37.471518],[126.628541,37.471666],[126.62844,37.471801],[126.628152,37.471922],[126.627468,37.471972],[126.626635,37.471942],[126.626314,37.471848]]] },
    },
    {
      id: "art-platform",
      facts: ["2009년 문을 연, 옛 창고와 사무실을 고쳐 만든 예술 공간이에요", "가장 오래된 D동은 1888년에 지은 배 회사 사무소예요", "예술가들이 이곳에 머물며 작품을 만드는 '입주 작가' 프로그램이 있어요"],
      checkin: { radiusM: 150 },
      chapter: "port",
      name: "인천아트플랫폼",
      englishName: "INCHEON ART PLATFORM",
      caption: "2009 · 옛 창고가 예술 공간으로",
      center: [126.619999, 37.472922],
      height: 17,
      camera: { zoom: 17.6, pitch: 55, bearing: 34 },
      // 코드로 직접 만든 모델(tools/make_art_platform.py). 건물 15동은 OSM 바닥 모양대로, 동 이름 짝과 신관 생김새는 공식 배치도·사진으로 어림했어요.
      model: { url: "./assets/art-platform/art-platform.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.61919, 37.472347, 126.620802, 37.473498], site: [[[126.619637,37.473498],[126.61919,37.472968],[126.620355,37.472347],[126.620802,37.472879]]] },
    },
    {
      id: "peace-observatory",
      facts: ["2008년 9월 문을 연, 강화도 가장 북쪽 제적봉 위의 전망대예요", "바다 건너 북한 땅까지 2km 남짓밖에 안 돼요", "고향이 북한인 사람들이 고향 쪽을 보며 절하는 망배단이 있어요"],
      checkin: { radiusM: 200 },
      chapter: "ganghwa",
      name: "강화평화전망대",
      englishName: "GANGHWA PEACE OBSERVATORY",
      caption: "2008 · 북쪽 끝에서 바라보는 평화",
      center: [126.432923, 37.82637],
      height: 31,
      camera: { zoom: 17.8, pitch: 55, bearing: 0 },
      // 코드로 직접 만든 모델(tools/make_peace_observatory.py). OSM에 건물 윤곽이 없어 크기(약 42×30 m)와 배치는 사진과 사람 키로 어림했어요.
      model: { url: "./assets/peace-observatory/peace-observatory.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.432241, 37.825843, 126.43365, 37.826892], site: [[[126.432631,37.826856],[126.432359,37.826741],[126.432241,37.826628],[126.432246,37.826277],[126.432309,37.826144],[126.432491,37.825962],[126.432764,37.825908],[126.432934,37.825847],[126.433104,37.825843],[126.43333,37.825904],[126.433422,37.825968],[126.43365,37.826277],[126.433645,37.826408],[126.43355,37.82657],[126.43346,37.826662],[126.433187,37.826852],[126.433097,37.826892]]] },
    },
    {
      id: "asiad-stadium",
      facts: ["2014년 인천아시아경기대회의 개회식과 폐회식이 열린 주경기장이에요", "대회 때 약 6만 석이던 관중석을 대회가 끝난 뒤 약 3만 석으로 줄였어요", "지붕은 승무 춤의 소맷자락과 인천 바다의 물결을 닮게 지었어요"],
      checkin: { radiusM: 300 },
      chapter: "bupyeong",
      name: "인천아시아드주경기장",
      englishName: "INCHEON ASIAD MAIN STADIUM",
      caption: "2014 · 아시아가 모인 경기장",
      center: [126.666604, 37.547668],
      height: 37,
      camera: { zoom: 15.7, pitch: 55, bearing: -135 },
      // 코드로 직접 만든 모델(tools/make_asiad_stadium.py). 두 지붕 평면은 OSM 그대로, 높이·기둥 수·관중석 단 수는 사진을 보고 어림했어요.
      model: { url: "./assets/asiad-stadium/asiad-stadium.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92, extentM: 790 },
      map: { clearing: [126.664813, 37.543984, 126.668971, 37.551059], site: [[[126.666363,37.551059],[126.666035,37.550787],[126.666497,37.549246],[126.665096,37.54844],[126.664813,37.547527],[126.665022,37.54697],[126.666259,37.545536],[126.666616,37.544114],[126.66687,37.543984],[126.667183,37.544173],[126.666885,37.54607],[126.667913,37.546401],[126.668971,37.547681],[126.668509,37.547942],[126.668151,37.548713],[126.667019,37.549815]]] },
    },
    {
      id: "daeryong-market",
      facts: ["6·25 전쟁 때 황해도 연백에서 피란 온 사람들이 고향 시장을 본떠 만든 골목 시장이에요", "1960~70년대 가게 모습이 많이 남아 있어 옛날로 돌아간 것 같아요", "2014년 교동대교가 놓이기 전에는 배를 타야만 갈 수 있었어요"],
      checkin: { radiusM: 200 },
      chapter: "ganghwa",
      name: "교동 대룡시장",
      englishName: "DAERYONG MARKET",
      caption: "교동도 · 시간이 멈춘 골목 시장",
      center: [126.280212, 37.782004],
      height: 12,
      camera: { zoom: 18.4, pitch: 55, bearing: -25 },
      // 코드로 직접 만든 모델(tools/make_daeryong_market.py). 골목은 OSM 길 선을 따랐고, OSM에 건물 바닥 모양이 없어 가게 자리·크기는 사진과 위성 사진으로 어림했어요.
      model: { url: "./assets/daeryong-market/daeryong-market.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92 },
      map: { clearing: [126.279225, 37.781559, 126.280495, 37.782408], site: [[[126.279225,37.782321],[126.279446,37.781984],[126.279577,37.782039],[126.2796,37.782134],[126.279973,37.782217],[126.280251,37.781778],[126.280214,37.78171],[126.280142,37.781695],[126.280151,37.781581],[126.280233,37.781559],[126.280495,37.781629],[126.280443,37.78174],[126.280479,37.78181],[126.28016,37.782324],[126.279939,37.782408],[126.279546,37.782297],[126.279412,37.782308],[126.279358,37.782374]]] },
    },
    {
      id: "muuido-walkway",
      facts: ["무의도 바닷가 절벽 아래, 바다 위에 놓은 나무 데크 산책길이에요", "탐방로가 시작되는 '하나개'는 '큰 갯벌'이라는 뜻이라고 해요", "무의도 북쪽 실미해변에서는 썰물 때 바닷길이 드러나 무인도 실미도까지 걸어갈 수 있어요"],
      checkin: { radiusM: 250 },
      chapter: "yeongjong",
      name: "무의도 해상관광탐방로",
      englishName: "MUUIDO SEA WALKWAY",
      caption: "무의도 · 바다 위를 걷는 길",
      center: [126.40813, 37.37939],
      height: 35,
      camera: { zoom: 16.0, pitch: 55, bearing: 80 },
      // 코드로 직접 만든 모델(tools/make_muuido_walkway.py). 데크 길은 OSM 선 그대로, 데크 폭·높이와 절벽 높이·바위 자리는 사진과 안내 순서로 어림했어요.
      model: { url: "./assets/muuido-walkway/muuido-walkway.glb?v=20261223a", fit: "none", recenter: false, groundShadow: false, brightness: 0.92, extentM: 860 },
      map: { clearing: [126.407918, 37.37618, 126.410632, 37.383852], site: [[[126.409388,37.381883],[126.408532,37.38169],[126.407918,37.380891],[126.407999,37.37981],[126.408177,37.379295],[126.408887,37.378561],[126.408839,37.377235],[126.409194,37.376617],[126.409695,37.37618],[126.410567,37.37627],[126.41039,37.376746],[126.409986,37.377016],[126.40955,37.377712],[126.409679,37.378458],[126.408629,37.380505],[126.408984,37.381329],[126.409582,37.381484]],[[126.40963,37.383852],[126.40942,37.383788],[126.409243,37.383608],[126.409114,37.383054],[126.409194,37.382848],[126.409404,37.38272],[126.409711,37.382707],[126.409921,37.382758],[126.410002,37.382732],[126.410034,37.382629],[126.409986,37.382565],[126.410196,37.38281],[126.41039,37.382887],[126.4106,37.383054],[126.410632,37.383247],[126.410519,37.383441],[126.410131,37.383711],[126.409937,37.383814]]] },
    },
  ],
};
