// INCHEON GO! — 역마다 다른 도면 (transit-station.js 가 이 도면대로 역을 지어요)
// 승강장 형식·층·개찰구 배치는 한국어 위키백과 각 역 문서의 '역 구조'(2026년 12월 확인)에 적힌 사실이고,
// 기둥·벽·천장·지붕의 색과 모양은 같은 문서에 실린 실제 역 사진을 보고 골랐어요. 사진을 찾지 못한 역은 그 노선의 기본 모습이에요.
// a(층): under 지하 · deep 깊은 지하 · over 땅 위 승강장 + 선로 위 대합실 · elev 고가 승강장 + 아래 대합실 · high 더 높은 고가 · head 땅 위 두단식(선로가 끝나는 역)
// p(승강장): side 상대식 · island 섬식 · dual 쌍섬식 | split: 방면마다 개찰구가 따로
// lay 대합실 틀(std 보통 · shops 가게가 있는 긴 대합실(지금은 안 써요) · low 낮은 천장 · tall 높은 천장 · story 이야기 벽이 큰 곳) · lm 등 배치(rect·line·cross·sq·spot) · env 바깥 풍경 · mini 작은 관광 열차 역
// real: 실제 사진·로드뷰와 견주어 대합실과 승강장을 똑같이 맞춘 역(이 표시가 있는 역만 3D 로 열려요)
// solid 유리창 없이 벽으로 둘린 대합실(철길 밑) · colH 대합실 기둥
// col 기둥 · wall 벽 · fl 바닥 · inl 바닥 띠 · ceil 천장 · roof 지붕(땅 위) · hall 대합실의 특징 · mural 승강장 벽 그림
const LINES = {
  line1: { a: "over", p: "dual", sign: "korail", left: true, fl: "#a9a59c", wall: { k: "tile", c: "#ece9df", j: "#b9b4a6" }, col: { k: "steel", c: "#2f7a68", b: "#d9772f" }, ceil: { k: "panel", c: "#e9e7df" }, roof: { k: "canopy", c: "#3f8272" }, psd: { c: "#a7b3bf" } },
  incheon1: { a: "under", p: "side", sign: "icn", fl: "#d3cec4", wall: { k: "tile", c: "#f0efea", j: "#c3c0b6" }, col: { k: "tile", c: "#f1f0ea" }, ceil: { k: "panel", c: "#efeee8" }, roof: { k: "vault", c: "#e9edef" }, psd: { c: "#aeb6bd" } },
  incheon2: { a: "under", p: "side", sign: "icn2", fl: "#d5d6d4", inl: { k: "diag", c: "#3b3d3f" }, wall: { k: "louver", c: "#f4f5f5", j: "#c9cdd0" }, col: { k: "panel", c: "#f3f4f3" }, ceil: { k: "panel", c: "#f1f2f2" }, roof: { k: "vault", c: "#eef1f2" }, psd: { c: "#9aa1a6", post: "#e98a1c" } },
  suin: { a: "under", p: "side", sign: "korail", left: true, fl: "#d9d8d3", inl: { k: "band", c: "#3a3a3b" }, wall: { k: "panel", c: "#eef0ef", j: "#bfc4c6" }, col: { k: "panel", c: "#eceeed" }, ceil: { k: "panel", c: "#eff0ef" }, roof: { k: "gable", c: "#8d9499" }, psd: { c: "#b6bbbf" } },
  line7: { a: "under", p: "side", sign: "l7", fl: "#cfcbc2", inl: { k: "patch", c: "#5b5853" }, wall: { k: "stone", c: "#dedcd4", j: "#b5b2a8" }, col: { k: "panel", c: "#e9e8e2" }, ceil: { k: "panel", c: "#e9e8e3" }, roof: { k: "vault", c: "#e9edef" }, psd: { c: "#8f969b" } },
  arex: { a: "elev", p: "side", sign: "arex", fl: "#d8d5cc", inl: { k: "band", c: "#77797a" }, wall: { k: "panel", c: "#edf0f1", j: "#bcc5ca" }, col: { k: "panel", c: "#f1f3f3" }, ceil: { k: "panel", c: "#edf0f1" }, roof: { k: "vault", c: "#eef2f3" }, psd: { c: "#8e979d" } },
  maglev: { a: "elev", p: "side", sign: "arex", fl: "#dcdcd8", wall: { k: "panel", c: "#f0f3f4", j: "#c3ccd1" }, col: { k: "panel", c: "#f3f5f5" }, ceil: { k: "panel", c: "#f0f3f4" }, roof: { k: "vault", c: "#f1f4f5" }, psd: { c: "#a3adb3" } },
  wolmi: { a: "elev", p: "side", sign: "korail", fl: "#cfc8b8", wall: { k: "panel", c: "#e9f0f2", j: "#b5c4c9" }, col: { k: "steel", c: "#e4e9eb", b: "#2b8cc4" }, ceil: { k: "slat", c: "#e6ddcb" }, roof: { k: "gable", c: "#d9e4e8" }, psd: { c: "#b7c1c6" } },
};
// 송도 구간(2009·2012·2020년에 이어 지은 역들): 희고 넓은 승강장, 짙은 바닥 띠
const SONGDO = { fl: "#dcdad3", inl: { k: "band", c: "#4a4a4b" }, wall: { k: "panel", c: "#eeefec", j: "#c2c5c4" }, ceil: { k: "panel", c: "#f2f2ef" }, col: { k: "panel", c: "#f0f0ec" } };
const NEW25 = { fl: "#dbd9d2", inl: { k: "patch", c: "#4c4c4d" }, wall: { k: "panel", c: "#f0f1ef", j: "#c0c4c4" }, ceil: { k: "coffer", c: "#f3f3f0" }, col: { k: "panel", c: "#f0f1ef" } };
const S = {
  line1: {
    인천: { a: "head", p: "island", flip: true, own: "incheon", hall: "house", col: { k: "panel", c: "#efece2" }, wall: { k: "stone", c: "#e7e0cd", j: "#c4bba3" }, roof: { k: "canopy", c: "#6f7a80" }, note: "땅 위의 두단식 승강장이에요. 선로가 이 역에서 끝나요. 지금 건물은 1960년에 지었고 2015년에 고쳤어요." },
    동인천: { a: "elev", lay: "std", flip: true, own: "dongincheon", real: true, roof: { k: "canopy", c: "#2f6ea3" }, col: { k: "steel", c: "#2f77b4", b: "#8a5a3a" }, colH: { k: "stonecol", c: "#cfc5b4", r: 0.55, bands: "#a98a7a" }, wall: { k: "stone", c: "#d9d2c4", j: "#b3a899", b: "#a98a7a" }, fl: "#c9bba6", inl: { k: "band", c: "#b08a78" }, ceil: { k: "panel", c: "#eef0ee", c2: "#a9d2dc", rare: 10 }, solid: true, note: "개찰구가 있는 맞이방이 철길 밑에 있고, 승강장은 그 위예요. 안쪽 승강장은 급행이 떠나고 멈추는 곳, 바깥쪽은 일반 열차가 서는 곳이에요." },   // flip: 계단을 오르면 서울 쪽을 보고 서요(왼쪽이 서울 방면 1·2번, 오른쪽이 인천 방면 3·4번) · 2025~2026년 맞이방 사진과 역 평면도
    도원: { roof: { k: "canopy", c: "#5f7d86" } },
    제물포: { roof: { k: "canopy", c: "#4a7f73" } }, 도화: { roof: { k: "canopy", c: "#54796e" }, ceil: { k: "panel", c: "#c9d0bd" } },
    주안: { roof: { k: "arch", c: "#4f8a72" }, col: { k: "steel", c: "#3f7f69", b: "#d9772f" }, note: "인천 2호선 승강장은 땅속에, 1호선 승강장은 땅 위에 있어요." },
    간석: { roof: { k: "canopy", c: "#4c7c86" } }, 동암: { roof: { k: "canopy", c: "#5b7f69" } }, 백운: { roof: { k: "canopy", c: "#3f7d8a" } },
    부평: { roof: { k: "canopy", c: "#1f8f7c" }, col: { k: "steel", c: "#2a9aa0", b: "#d9b04a" }, hall: "mall", note: "역 건물에 쇼핑몰이 들어서 있고, 땅속은 부평지하상가로 이어져요." },
    부개: { roof: { k: "canopy", c: "#7b8a8f" } }, 송내: { roof: { k: "canopy", c: "#2f7d5c" }, col: { k: "steel", c: "#3f8a7a", b: "#c8493c" }, hall: "skylight" },
  },
  incheon1: {
    송도달빛축제공원: { ...SONGDO }, 국제업무지구: { ...SONGDO, p: "dual", tracks: 3, wall: { k: "panel", c: "#ebe7e1", j: "#bdb5ad" }, col: { k: "panel", c: "#8a6f6a" }, note: "승강장 두 개에 선로가 세 줄인 쌍섬식이에요. 1번 출구는 땅을 파 내려간 선큰 광장과 이어져요." },
    센트럴파크: { ...SONGDO, col: { k: "panel", c: "#e6efef" } }, 인천대입구: { ...SONGDO, ceil: { k: "cove", c: "#f3f3ef" }, col: { k: "panel", c: "#f1f0ea", b: "#e8b923" } },
    지식정보단지: { ...SONGDO, col: { k: "panel", c: "#2f74b8", b: "#c8942f" }, note: "파란 기둥에 금빛 돌 띠를 두른 역이에요." },
    테크노파크: { ...SONGDO, col: { k: "panel", c: "#d5839a", b: "#5f8a62" }, hall: "led", note: "분홍 기둥 위에 초록 돌을 둘렀어요. '편리한, 복잡한, 새로운'을 주제로 꾸민 역이에요." },
    캠퍼스타운: { ...SONGDO, col: { k: "mosaic", c: "#6d8a66" }, wall: { k: "panel", c: "#e9efea", j: "#b9c8c0", t: "#7fcbbb" }, note: "초록 돌 조각을 붙인 기둥이 있어요. '혁신, 강인한, 기운찬'을 주제로 꾸민 역이에요." },
    동막: { p: "island", dsc: "지금 쓰는 승강장은 섬식 하나 — 양옆이 선로예요 · 땅속", col: { k: "zigzag", c: "#ead58a", c2: "#6aa9d6" }, colH: { k: "sqtile", c: "#e2cf86" }, fl: "#b9aea2", inl: { k: "band", c: "#7d5a4c" }, note: "승강장이 둘인데 지금은 서쪽 하나만 써요. 노란 타일 기둥에 하늘색 지그재그 무늬가 있어요." },
    동춘: { ceil: { k: "panel", c: "#e6d35c" }, wall: { k: "stripe", c: "#eef0ea", c2: "#7fbfb6" }, inl: { k: "check", c: "#c0a184" } },
    원인재: { col: { k: "panel", c: "#7cc3d8" }, inl: { k: "band", c: "#5c6a78" }, note: "하늘색 기둥이 늘어선 역이에요. 수인·분당선은 위쪽 고가에 있어요." },
    신연수: { p: "island", col: { k: "tile", c: "#dfe9ea" } }, 선학: { wall: { k: "tile", c: "#e9efe6", j: "#b9c4b2" } },
    문학경기장: { wall: { k: "panel", c: "#cfe0d2", j: "#9fb8a6" }, fl: "#c4a48c", inl: { k: "band", c: "#dcd3c8" }, col: { k: "none" } },
    인천터미널: { col: { k: "panel", c: "#93d3c1" }, hall: "atrium", hc: "#6fae9c", fl: "#c9c4b9", inl: { k: "band", c: "#6d6a64" }, note: "역은 땅속에 있지만 서쪽 출구는 땅 위로 드러나 있어요. 둥근 초록 지붕틀 아래로 햇빛이 들어와요." },
    예술회관: { split: true, col: { k: "none" }, wall: { k: "tile", c: "#e6e6e2", j: "#bcbcb6" }, note: "안에서는 반대쪽 승강장으로 건너갈 수 없어요. 들어가기 전에 방면을 골라요." },
    인천시청: { col: { k: "tile", c: "#e7e4da" }, note: "인천 1호선은 지하 2층, 2호선은 지하 4층에서 타요." },
    간석오거리: { col: { k: "sqtile", c: "#ecebe4" } }, 부평삼거리: { wall: { k: "tile", c: "#ece6d6", j: "#c1b79c" } }, 동수: { wall: { k: "tile", c: "#e6ecef", j: "#b4c0c6" } },
    부평: { fl: "#cdb9a4", inl: { k: "check", c: "#b58f78" }, wall: { k: "stone", c: "#cfccc3", j: "#a7a398" }, col: { k: "dark", c: "#22252b", b: "#23419a" }, hall: "mall" },
    부평시장: { split: true, wall: { k: "tile", c: "#efe9da", j: "#c3b999" }, note: "개찰구가 방면마다 나뉘어 있어요. 들어가기 전에 방면을 골라요." },
    부평구청: { col: { k: "stonecol", c: "#8f8a80" }, wall: { k: "motif", c: "#f3f3ef", c2: "#4f7fc4" }, colH: { k: "panel", c: "#7d1f24" }, note: "승강장 벽에 파란 타일 무늬가 있어요. 7호선과 갈아타요." },
    갈산: { ceil: { k: "slat", c: "#ddd6c4" }, col: { k: "sqtile", c: "#efede6" }, inl: { k: "patch", c: "#4d4b49" } },
    작전: { p: "island", col: { k: "tile", c: "#f3f3ef" }, note: "가운데에 승강장이 하나 있는 섬식이에요. 흰 타일 기둥이 늘어서 있어요." },
    경인교대입구: { split: true, wall: { k: "tile", c: "#e8ede0", j: "#b8c2a8" }, note: "개찰구가 승강장마다 나뉘어 있어요." }, 계산: { split: true, wall: { k: "tile", c: "#e4ecdf", j: "#adbba4" }, note: "개찰구가 승강장마다 나뉘어 있어요." },
    임학: { mural: "crane", wall: { k: "tile", c: "#eef0ee", j: "#bdc3c2" }, note: "승강장 벽에 학을 나타낸 그림이 있어요. '임학'의 '학'이 바로 새 학이에요." },
    박촌: { p: "dual", tracks: 3, col: { k: "mosaic", c: "#c9ccc9" }, fl: "#a9a6a1", note: "승강장 두 개에 선로가 세 줄이에요. 인천 1호선에서는 드문 쌍섬식 역이에요." },
    귤현: { a: "over", roof: { k: "vault", c: "#cfd6d9" }, fl: "#a8a49b", col: { k: "steel", c: "#aab3b8", b: "#8f999f" }, note: "승강장은 1층, 대합실은 2층에 있어요." },
    계양: { a: "elev", mural: "fort", col: { k: "sqpanel", c: "#eef1ef" }, wall: { k: "glass", c: "#4f9a83" }, inl: { k: "band", c: "#8a8c8b" }, note: "대합실은 1층, 승강장은 2층에 있어요. 벽에 계양산성 그림이 있어요." },
    아라: { ...NEW25, ceil: { k: "coffer", c: "#f3f3f0", c2: "#4a78a8" } }, 신검단중앙: { ...NEW25 }, 검단호수공원: { ...NEW25, inl: { k: "patch", c: "#5a5a5b" } },
  },
  incheon2: {
    운연: { a: "over", dsc: "상대식 — 선로를 사이에 두고 승강장이 마주 봐요", hall: "glass", note: "진짜 운연역은 땅을 반쯤 파고 지은 반지하 역이에요. 게임에서는 승강장을 땅 위에 그렸어요." }, 인천대공원: { a: "high", note: "승강장이 지상 3층에 있는 고가역이에요." },
    인천시청: { a: "deep", lay: "tall", col: { k: "gloss", c: "#c01722" }, note: "개찰구는 지하 3층, 승강장은 지하 4층이에요. 대합실에 새빨간 기둥이 있어요." },
    주안: { col: { k: "sqpanel", c: "#eef0ef" } }, 석남: { a: "deep", hall: "atrium", hc: "#c9c3ac", note: "큰길 아래 깊은 곳에 지은 역이에요." },
    서부여성회관: { a: "deep", hall: "atrium", hc: "#cfc9ae", panel: "#d9b62f", note: "출구 계단이 약 130칸이나 되는 깊은 역이에요." }, 인천가좌: { a: "deep", col: { k: "gloss", c: "#e0541a" }, note: "출구 계단이 약 120칸이나 되는 깊은 역이에요. 주황 기둥이 눈에 띄어요." },
    가재울: { a: "deep", note: "개찰구는 지하 1층, 승강장은 지하 3층이에요." }, 가정: { split: true, note: "방면마다 대합실이 달라요. 들어가기 전에 방면을 골라요." },
    검바위: { a: "high", note: "지상 고가역이에요. 여기서 땅속으로 내려가는 비탈은 우리나라 도시철도에서 가장 가파른 선로로 꼽혀요." },
    검암: { a: "high", note: "승강장이 지상 4층에 있어서, 인천 도시철도에서 가장 높은 역이에요." }, 왕길: { a: "high", note: "개찰구는 2층, 승강장은 3층에 있는 고가역이에요." }, 검단오류: { a: "high" },
  },
  suin: {
    인천: { p: "island", wall: { k: "brick", c: "#8c4a35", c2: "#e9ebea" }, col: { k: "panel", c: "#f0f1f0", r: 0.75 }, inl: { k: "band", c: "#5a3d31" }, note: "땅속 섬식 승강장이에요. 벽에 붉은 벽돌 아치 장식이 있어요." },
    신포: { split: true, col: { k: "none" }, note: "양쪽 승강장 사이를 건너갈 수 없어요. 2번 출구는 옛 세관 창고의 모습을 본떠 지었어요." }, 숭의: { col: { k: "none" } }, 인하대: { col: { k: "panel", c: "#eef0ef" } },
    송도: { a: "over", p: "dual", col: { k: "duo", c: "#e6e4e6", c2: "#9c6f97" }, roof: { k: "canopy", c: "#7a5b48" }, fl: "#8e8a83" }, 연수: { a: "over", p: "side", roof: { k: "canopy", c: "#8b9195" }, fl: "#6f6a63", hall: "glass" },
    원인재: { a: "elev", p: "side", roof: { k: "vault", c: "#9aa1a5" }, col: { k: "sqstone", c: "#a5a6a8" }, fl: "#a8a5a3" }, 남동인더스파크: { a: "elev", p: "dual", col: { k: "panel", c: "#eef0ef" } },
    호구포: { a: "elev" }, 인천논현: { a: "elev", p: "dual" }, 소래포구: { a: "elev", roof: { k: "vault", c: "#8a5b44" }, col: { k: "tile", c: "#ece3cd", r: 0.7 }, wall: { k: "tile", c: "#efe7d5", j: "#c9bda1" }, note: "고가 위 승강장이에요. 지붕 아래가 붉은 갈색이에요." },
    월곶: { a: "elev", p: "dual", hall: "glass", col: { k: "panel", c: "#cfe3e4" } },
  },
  line7: {
    석남: { a: "deep", note: "인천 2호선과 갈아타요. 갈아타는 통로에 비스듬히 움직이는 엘리베이터가 있어요." }, 산곡: { inl: { k: "band", c: "#3f3f40" }, wall: { k: "panel", c: "#eceeed", j: "#bfc4c5" }, fl: "#dbd9d3" },
    부평구청: { col: { k: "gloss", c: "#7d1a22" }, note: "검붉은 기둥이 늘어선 역이에요. 인천 1호선과 갈아타요." }, 굴포천: { wall: { k: "panel", c: "#d6d5cf", j: "#a9a7a0" }, col: { k: "none" } },
    삼산체육관: { colH: { k: "sqpanel", c: "#1f8a3f" }, col: { k: "panel", c: "#eae9e4" }, note: "대합실에 초록 기둥이 있어요." }, 상동: { col: { k: "none" } },
  },
  arex: {
    인천공항2터미널: { a: "under", p: "dual", col: { k: "panel", c: "#eef1f1" } },
    인천공항1터미널: { a: "under", p: "dual", col: { k: "louvercol", c: "#b9c0c4", r: 0.85 }, ceil: { k: "dark", c: "#55595c" }, hall: "dome", note: "승강장은 교통센터 지하에 있어요. Y자 모양 큰 기둥이 유리 지붕을 받쳐요." },
    공항화물청사: { a: "under", p: "side", col: { k: "none" }, wall: { k: "curve", c: "#eef0ef", j: "#c4c9ca" }, hall: "bench" }, 운서: { a: "elev", p: "side" },
    영종: { a: "over", p: "dual", roof: { k: "gable", c: "#8c9296" }, note: "승강장 두 개에 선로가 네 줄이에요. 대합실은 승강장보다 높은 곳에 있어요." },
    청라국제도시: { a: "over", p: "island", roof: { k: "gable", c: "#a7adb0" }, hall: "bridge", note: "대합실과 승강장이 약 140 m 떨어져 있어서 다리처럼 긴 통로로 이어져요." },
    검암: { a: "elev", p: "dual", col: { k: "steel", c: "#e9eded", b: "#c9d0d2" } }, 계양: { a: "elev", p: "side", col: { k: "sqpanel", c: "#f0f2f1" }, wall: { k: "glass", c: "#3f9a86" } },
  },
  maglev: { 인천공항1터미널: { p: "island", hall: "dome" } },
  wolmi: {},
};
// 바깥 풍경: 역이 있는 동네의 모습(건물을 그대로 옮긴 것은 아니에요)
const ENV = {
  airport: "인천공항1터미널,인천공항2터미널,공항화물청사,장기주차장,합동청사,파라다이스시티", sea: "월미바다,월미공원,월미문화의거리,박물관,워터파크,용유,소래포구,월곶",
  old: "인천,동인천,도원,제물포,신포,숭의,도화", tower: "송도달빛축제공원,국제업무지구,센트럴파크,인천대입구,지식정보단지,테크노파크,캠퍼스타운,청라국제도시,영종",
  green: "운연,인천대공원,계양,귤현,아라,왕길,검단오류,독정,검바위,송도", plant: "남동인더스파크,주안국가산단,가재울,인천가좌",
  town: "부평,부평시장,부평구청,주안,인천터미널,예술회관,인천시청,간석오거리,석바위시장,모래내시장,가정중앙시장,송내,상동,계산,작전,동암,간석,백운,문학경기장,석천사거리,부평삼거리,시민공원,남동구청",
};
// 가게가 줄지은 대합실(shops)은 쓰지 않아요: 어떤 가게가 있는지 확인하지 못한 채 서점·빵집 같은 간판을 지어내지 않으려고요(2026-12-28). 확인한 역만 노선:역 으로 적어요
const SHOPS = "";
const LAY = ["std", "low", "tall", "story", "low", "story", "tall"], LM = ["rect", "line", "cross", "sq", "rect", "line", "spot"];
const DESC = { side: "상대식 — 선로를 사이에 두고 승강장이 마주 봐요", island: "섬식 — 가운데 승강장 하나, 양옆이 선로예요", dual: "쌍섬식 — 섬처럼 생긴 승강장이 두 개예요" };
const FLOOR = { under: "땅속", deep: "땅속 깊은 곳", over: "승강장은 땅 위, 대합실은 그 위", elev: "대합실은 1층, 승강장은 고가 위", high: "승강장이 아주 높은 고가 위", head: "땅 위 (선로가 끝나는 역)" };
/** 노선 id 와 역 이름으로 도면을 찾아요 */
export function planOf(lineId, name) {
  const L = LINES[lineId] || LINES.incheon1, o = S[lineId]?.[name] || {}; let h = 7; for (const ch of `${lineId}${name}`) h = (h * 31 + ch.charCodeAt(0)) % 9973;
  const p = { ...L, ...o, line: lineId, name, h, surface: false }; p.surface = !["under", "deep"].includes(p.a);
  p.mini = lineId === "maglev" || lineId === "wolmi"; p.free = lineId === "maglev";   // 관광 열차: 두 칸짜리 작은 차 · 자기부상열차는 요금을 받지 않아요
  p.env = Object.keys(ENV).find((k) => ENV[k].split(",").includes(name)) || "apt"; if (lineId === "suin" && name === "송도") p.env = "apt";
  p.lay ||= p.hall || p.a === "head" ? (SHOPS.includes(`${lineId}:${name}`) ? "shops" : "std") : SHOPS.includes(`${lineId}:${name}`) ? "shops" : p.mini ? "std" : LAY[(h >> 1) % 7];
  p.Hc = p.hall === "house" ? 6.4 : ["atrium", "dome", "skylight", "bridge"].includes(p.hall) ? 3.7 : p.lay === "low" ? 3.3 : p.lay === "tall" ? (p.a === "elev" ? 4.1 : 4.5) : p.lay === "shops" ? 3.9 : 3.65;
  p.lm ||= p.ceil.k === "slat" ? "line" : p.ceil.k === "dark" ? "spot" : p.ceil.k === "coffer" ? "sq" : lineId === "incheon2" ? ["rect", "line", "cross"][h % 3] : LM[(h >> 3) % 7]; if (lineId === "incheon2" && name === "인천시청") p.lm = "rect";
  p.tint = !o.wall && ["incheon1", "suin", "line7"].includes(lineId) ? ["#b9d3c4", "#bcd0e2", "#e3cfa8", "#d9c0b4", "#c9c6e0", "#b7d6d8", "#d8d3a6"][h % 7] : null;   // 사진을 찾지 못한 역의 벽: 허리 높이까지 은은한 색 타일
  p.acc = { incheon2: "#efa556", arex: "#5aa6d2", line1: "#5f86b8", maglev: "#e6c65a", wolmi: "#62b3cf" }[lineId] || p.tint || null;   // 안내센터 벽에 쓰는 포인트 색
  p.desc = p.dsc || `${DESC[p.p]} · ${FLOOR[p.a]}${p.split ? " · 개찰구가 방면마다 따로" : ""}`; return p;
}
/** 실제 모습을 맞추지 못한 역이 열차 창밖에 보일 때: 형식(섬식·상대식)과 스크린도어만 남긴 민무늬 승강장 */
export const plainOf = (p) => ({ ...p, col: { k: "none" }, wall: { k: "panel", c: "#dfe3e5", j: "#c9ced1" }, fl: "#c3c6c7", inl: null, mural: null, tint: null, acc: null, ceil: { k: "panel", c: "#e6e9ea" }, roof: { k: "canopy", c: "#98a1a6" }, psd: { c: "#b4bbc0" }, hall: undefined, note: "" });
export const PLAN_NAMES = S;
