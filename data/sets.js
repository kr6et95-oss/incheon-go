// INCHEON GO! — 카드 세트
// ---------------------------------------------------------------------------
// 랜드마크 카드를 주제별로 묶었어요. 한 세트를 모두 모으면
//   1) "세트 완성!" 팝업  2) 그 세트의 칭호(도감 > 칭호에서 달 수 있어요)  3) 미추의 짧은 이야기
// 를 받아요. 세트는 일부러 여러 지역에 걸치게 묶어서, 다음 장소로 가 볼 이유가 되게 했어요.
//   id        = 저장에 쓰는 이름 (한 번 정하면 바꾸지 마세요. 칭호 id 는 "set-" + id)
//   landmarks = data/world.js 의 랜드마크 id (한 랜드마크는 한 세트에만)
//   story     = [표정, 미추의 대사] 목록
// ---------------------------------------------------------------------------
window.INCHEON_GO_SETS = [
  {
    id: "ancient", icon: "🗿", name: "아주 먼 옛날", title: "시간 여행자",
    landmarks: ["dolmen", "chamseongdan", "munhaksan", "neungheodae", "gyeyang-fortress", "goryeogung"],
    story: [
      ["surprised", "고인돌을 세운 청동기 사람들부터 미추홀, 백제의 나루, 고려의 궁궐까지 다 모았어!"],
      ["happy", "인천의 시간은 생각보다 훨씬 길어. 우리가 걷는 땅 밑에 몇천 년이 겹겹이 쌓여 있는 거야."],
    ],
  },
  {
    id: "joseon", icon: "📜", name: "조선의 고을과 배움터", title: "고을 선비",
    landmarks: ["incheon-dohobu", "incheon-hyanggyo", "bupyeong-dohobu", "bupyeong-hyanggyo", "woninjae", "yongheunggung"],
    story: [
      ["happy", "관아에서는 원님이 고을 일을 보고, 향교에서는 유생들이 글을 읽었지."],
      ["normal", "인천과 부평에 두 고을이 따로 있었다는 것도 이제 알겠지? 조선 사람들의 하루가 여기 다 모였어."],
    ],
  },
  {
    id: "forts", icon: "⚓", name: "바다를 지킨 요새", title: "바다의 파수꾼",
    landmarks: ["gapgotdon", "chojijin", "deokjinjin", "gwangseongbo", "yeongjongjin", "hwadojin"],
    story: [
      ["surprised", "갑곶돈대, 초지진, 덕진진, 광성보, 영종진, 화도진… 바닷길을 따라 줄지어 선 지킴이들을 다 찾았어!"],
      ["normal", "다른 나라 배들이 몰려오던 때, 이곳 군사들은 작은 대포로 큰 군함과 맞섰어. 그 용기를 잊지 말자."],
    ],
  },
  {
    id: "port", icon: "🚂", name: "개항장 거리", title: "개항장 안내원",
    landmarks: ["open-port-museum", "jemulpo-club", "paeru", "jajang-museum", "incheon-station", "hongyemun"],
    story: [
      ["happy", "1883년 항구가 열리자 여러 나라 사람과 물건이 이 거리로 쏟아져 들어왔어."],
      ["normal", "기차역도, 서양식 클럽도, 짜장면도 여기서 시작됐지. 낯선 것이 처음 들어오던 문이 바로 인천이었어."],
    ],
  },
  {
    id: "prayer", icon: "🔔", name: "마음을 모으던 집", title: "고요한 순례자",
    landmarks: ["jeondeungsa", "yonggungsa", "dapdong", "naedong-anglican", "ganghwa-anglican"],
    story: [
      ["normal", "절과 성당은 생김새는 달라도, 사람들이 조용히 마음을 모으던 곳이야."],
      ["happy", "강화성당은 한옥으로 지은 성당이라 두 모습이 한 집에 섞여 있지. 인천은 다른 것을 품어 주는 도시였나 봐."],
    ],
  },
  {
    id: "memory", icon: "🕯️", name: "아픔을 기억하는 곳", title: "기억 지킴이",
    landmarks: ["yeonmudang", "camp-market", "mitsubishi-houses", "bupyeong-tunnel", "macarthur-statue"],
    story: [
      ["normal", "강화도 조약을 맺던 자리, 일제강점기의 공장과 지하호, 그리고 전쟁의 기억까지 모두 모았어."],
      ["normal", "슬픈 이야기도 잊지 않고 기억해야 같은 일이 되풀이되지 않아. 이 카드들은 그 약속이야."],
    ],
  },
  {
    id: "alley", icon: "🏘️", name: "골목의 옛이야기", title: "골목 이야기꾼",
    landmarks: ["dongincheon-station", "baedari", "changyeong-school", "sudoguksan-museum", "city-museum", "bupyeong-museum"],
    story: [
      ["happy", "헌책방 골목, 오래된 학교, 산비탈 달동네… 보통 사람들이 살아온 이야기를 다 찾았어!"],
      ["normal", "왕이나 장군 이야기만 역사가 아니야. 우리 할머니, 할아버지가 살던 골목도 소중한 역사지."],
    ],
  },
  {
    id: "water", icon: "🦀", name: "물길과 섬", title: "물길 탐험가",
    landmarks: ["songdo-tidalflat", "central-park", "gulpocheon", "mulchido", "incheon-lock", "ara-waterway"],
    story: [
      ["happy", "넓은 갯벌, 바닷물을 끌어온 공원, 다시 흐르는 굴포천, 숲의 섬 물치도, 배를 들어 올리는 갑문, 800년 만에 열린 아라뱃길까지!"],
      ["normal", "인천은 바다와 물길과 함께 살아온 도시야. 물이 살아야 도시도 살아."],
    ],
  },
  {
    id: "skyway", icon: "🌉", name: "하늘길 바닷길", title: "길 잇는 사람",
    landmarks: ["palmido-lighthouse", "wolmi-observatory", "incheon-bridge", "yeongjong-bridge", "icn-terminal"],
    story: [
      ["surprised", "팔미도 등대가 밤바다에 배의 길을 비추던 곳 위로, 이제는 긴 다리와 하늘길이 이어졌어."],
      ["happy", "옛날에도 지금도 인천은 세상으로 나가는 문이야. 너도 언젠가 이 길로 멀리 떠나 보겠지?"],
    ],
  },
  {
    id: "songdo", icon: "🏙️", name: "미래 도시 송도", title: "미래 설계자",
    landmarks: ["gtower", "tribowl", "posco-tower", "art-center", "writing-museum"],
    story: [
      ["surprised", "바다를 메워 만든 땅 위에 높은 건물과 공연장, 박물관이 들어섰어."],
      ["happy", "옛 인천을 다 둘러보고 나니 알겠어. 이 미래 도시도 언젠가는 누군가의 '옛이야기'가 되겠지?"],
    ],
  },
  {
    id: "citizens", icon: "🎈", name: "오늘의 인천", title: "함께 사는 이웃",
    landmarks: ["munhak-stadium", "asiad-stadium", "incheon-city-hall", "incheon-grand-park", "sorae-port"],
    story: [
      ["happy", "온 시민이 함께 응원한 두 경기장, 담장을 허문 시청 마당, 봄마다 붐비는 공원, 그리고 북적이는 포구!"],
      ["normal", "옛이야기만 기억이 되는 건 아니야. 오늘 우리가 함께 보내는 하루도 언젠가 인천의 소중한 기억이 될 거야."],
    ],
  },
  // 2026-12-13 새 랜드마크와 함께 추가
  {
    id: "bonds", icon: "🤝", name: "바다 건너 맺은 인연", title: "세계의 친구",
    landmarks: ["jayu-park", "emigration-museum", "daebul-hotel", "art-platform", "sinpo-market"],
    story: [
      ["happy", "여러 나라 사람이 함께 걷던 공원, 바다 건너 하와이로 떠난 사람들, 외국 손님이 묵던 호텔, 외국 배 회사가 쓰던 건물, 여러 나라 사람이 함께 장사한 시장까지!"],
      ["normal", "인천의 바다는 사람을 떠나보내기도 하고 맞이하기도 했어. 그 오고 감 속에 반가운 만남도, 아픈 일도 함께 있었지."],
    ],
  },
  {
    id: "hometown", icon: "🏡", name: "고향을 그리는 마음", title: "마음 잇는 사람",
    landmarks: ["landing-memorial", "peace-observatory", "daeryong-market"],
    story: [
      ["normal", "전쟁으로 고향을 떠나야 했던 사람들을 기억하는 곳, 고향 쪽으로 절하는 제단, 고향 시장을 본떠 만든 골목까지 모았어."],
      ["happy", "그리운 마음을 알아주는 것, 그게 평화의 첫걸음이야. 언젠가 모두 고향에 갈 수 있기를."],
    ],
  },
  {
    id: "outing", icon: "🎡", name: "섬과 바다 나들이", title: "나들이 대장",
    landmarks: ["wolmi-sea-train", "wolmi-theme-park", "muuido-walkway"],
    story: [
      ["happy", "하늘을 달리는 바다열차, 바닷가 대관람차, 그리고 절벽 아래 바다 위 나무 길까지!"],
      ["normal", "역사를 배우는 것만큼 신나게 노는 것도 중요해. 오늘 하루도 인천의 좋은 기억이 됐지?"],
    ],
  },
];
