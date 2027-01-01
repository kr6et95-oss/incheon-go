// INCHEON GO! — 이야기 데이터
// ---------------------------------------------------------------------------
// 줄거리: 인천의 색은 사람들의 기억으로 칠해져 있었습니다. '망각의 안개'가 기억을 덮자
// 도시의 색이 사라졌고, 시간 등불지기 "미추"가 탐험대원(학생)을 그 장소의 과거로 데려가
// 기억을 되찾게 합니다. 지역마다 독립된 이야기라 어느 지역부터 해도 됩니다.
//
// 큰 줄기 (2026-12-02 보강):
//   - 미추의 등불은 옛날부터 보통 사람들의 손에서 손으로 건네져 왔습니다. 지역마다 그 사람이 한 명씩
//     과거 장면에 잠깐 나오고(갯벌의 할머니, 부두의 소년, 뱃길을 비추던 아이, 등대지기, 딸을 기다리던 어머니),
//     지역을 끝내면 그 사람이 남긴 '불씨'를 하나 돌려받습니다. 이 다섯 사람은 지어낸 인물입니다.
//   - 안개는 누가 보낸 것이 아니라, 아무도 묻지 않고 이야기해 주지 않을 때 저절로 피어난 것입니다.
//     지역마다 미추가 단서를 하나씩 말하고, 마지막에 학생이 다음 등불지기가 되면서 끝납니다.
//   - 어느 지역부터 해도 말이 되도록, 지역 대사는 순서에 기대지 않게 썼습니다.
//
// 대사 한 줄 = [표정, 내용]   표정: "normal" | "happy" | "surprised" | "worried"
//   intro                처음 시작할 때
//   chapters[id].prologue  그 지역에 처음 들어갈 때
//   chapters[id].areaDone  지역 미션 3개를 모두 풀었을 때
//   chapters[id].epilogue  그 지역의 필수 미션을 모두 풀었을 때
//   landmarks[id]          랜드마크가 해방됐을 때
//   finale               모든 지역을 복원했을 때
//   scenes[미션 id]        퀴즈 위에 나오는 장면. when = 시간 여행으로 도착한 때와 곳, say = [누가, 한마디]
//   encounters[미션 id]    퀴즈를 열기 전에 한 번 나오는 만남 장면
//   대사 세 번째 칸에 cast 의 id 를 쓰면 미추 대신 그 사람이 말합니다. {name} = 학생 이름, {embers} = 모은 불씨 수
// 대사를 지우면 그 장면은 건너뜁니다. scenes 가 없는 미션은 missions.js 의 story 가 나옵니다.
// ---------------------------------------------------------------------------

window.INCHEON_GO_STORY = {
  guide: { name: "미추", title: "시간 등불지기" },

  intro: [
    // 새 친구가 첫 퀴즈까지 누르는 대사를 16줄에서 8줄로 줄였어요(여는 말 3 + 송도 첫 이야기 2 + 인천대교 만남 3). 2026-12-13
    ["happy", "안녕, {name}! 안개 속에서 내 작은 불빛을 알아봐 줬구나. 나는 시간 등불지기 미추야. 인천의 옛 이름 '미추홀'에서 딴 이름이야."],
    ["worried", "'망각의 안개'가 기억을 덮어서 인천이 온통 잿빛이 됐어. 내 등불도 곧 꺼질 것 같고, 등불을 들던 옛사람들도 생각이 안 나."],
    ["happy", "내 등불로 시간의 문을 열고 옛날을 보고 오면 색이 돌아와. 숨은 불씨 다섯 개를 모으면 안개의 비밀도 풀릴 거야!"],
  ],

  // 첫 인트로 '인천행 전철'(arrival.js)로 들어온 대원에게: 자기소개와 안개 이야기는 전철에서 나눴으니 짧은 인사만
  arrived: [
    ["happy", "여기가 안개에 덮인 인천이야, {name}! 지도에서 반짝이는 곳에 기억이 잠들어 있어. 하나씩 깨워 보자!"],
  ],

  // 대화 상자 위에 뜨는 그림. 키 = 장면 이름(intro, finale, meet:미션 id, epilogue:지역 id).
  // 그림은 ChatGPT 이미지 생성으로 만들었습니다 (assets/story/ATTRIBUTION.md).
  art: {
    intro: "./assets/story/scene-opening.jpg",
    finale: "./assets/story/scene-ending.jpg",
    "meet:songdo-land": "./assets/story/scene-songdo.jpg",
    "epilogue:songdo": "./assets/story/epilogue-songdo.jpg",
    "chapter:songdo": "./assets/story/scene-songdo.jpg",
    "area:songdo": "./assets/story/scene-songdo.jpg",
    "meet:port-open": "./assets/story/scene-port.jpg",
    "epilogue:port": "./assets/story/epilogue-port.jpg",
    "chapter:port": "./assets/story/scene-port.jpg",
    "area:port": "./assets/story/scene-port.jpg",
    "meet:ganghwa-capital": "./assets/story/scene-ganghwa.jpg",
    "epilogue:ganghwa": "./assets/story/epilogue-ganghwa.jpg",
    "chapter:ganghwa": "./assets/story/scene-ganghwa.jpg",
    "area:ganghwa": "./assets/story/scene-ganghwa.jpg",
    "meet:yj-lighthouse": "./assets/story/scene-yeongjong.jpg",
    "epilogue:yeongjong": "./assets/story/epilogue-yeongjong.jpg",
    "chapter:yeongjong": "./assets/story/scene-yeongjong.jpg",
    "area:yeongjong": "./assets/story/scene-yeongjong.jpg",
    "meet:bp-arsenal": "./assets/story/scene-bupyeong.jpg",
    "epilogue:bupyeong": "./assets/story/epilogue-bupyeong.jpg",
    "chapter:bupyeong": "./assets/story/scene-bupyeong.jpg",
    "area:bupyeong": "./assets/story/scene-bupyeong.jpg",
    "episode:songdo:2": "./assets/story/ep-songdo-2.jpg",
    "landmark:city-museum": "./assets/story/ep-lantern.jpg",
    "after:citymuseum-songdo": "./assets/story/ep-album.jpg",
    "after:ev-1866": "./assets/story/ev-books.jpg",
    "after:ganghwa-word": "./assets/story/ev-books.jpg",
    "after:ev-1950": "./assets/story/ev-wolmi-today.jpg",
    "bridge:b1": "./assets/story/q-neung-envoy.jpg",
    "bridge:b2": "./assets/story/q-gapgot-crossing.jpg",
    "bridge:b3": "./assets/story/scene-port.jpg",
    "bridge:b4": "./assets/story/ev-1902.jpg",
    "bridge:b5": "./assets/story/bridge-b5.jpg",
    "bridge:b6": "./assets/story/bridge-b6.jpg",
    // 지역 에피소드와 안개의 막간 이야기 그림 (ChatGPT 이미지 생성, 2026-12-05)
    "episode:songdo:1": "./assets/story/q-ep-songdo-1.jpg",
    "episode:songdo:3": "./assets/story/q-ep-songdo-3.jpg",
    "episode:songdo:4": "./assets/story/q-ep-songdo-4.jpg?v=20261205n",
    "episode:songdo:5": "./assets/story/q-ep-songdo-5.jpg",
    "episode:songdo:6": "./assets/story/q-ep-songdo-6.jpg",
    "episode:port:1": "./assets/story/q-ep-port-1.jpg",
    "episode:port:2": "./assets/story/q-ep-port-2.jpg",
    "episode:port:3": "./assets/story/q-ep-port-3.jpg",
    "episode:port:4": "./assets/story/q-ep-port-4.jpg",
    "episode:port:5": "./assets/story/q-ep-port-5.jpg",
    "episode:ganghwa:1": "./assets/story/q-ep-ganghwa-1.jpg",
    "episode:ganghwa:2": "./assets/story/q-ep-ganghwa-2.jpg",
    "episode:ganghwa:3": "./assets/story/q-ep-ganghwa-3.jpg",
    "episode:ganghwa:4": "./assets/story/q-ep-ganghwa-4.jpg",
    "episode:ganghwa:5": "./assets/story/q-ep-ganghwa-5.jpg",
    "episode:yeongjong:1": "./assets/story/q-ep-yeongjong-1.jpg",
    "episode:yeongjong:2": "./assets/story/q-ep-yeongjong-2.jpg",
    "episode:yeongjong:3": "./assets/story/q-ep-yeongjong-3.jpg",
    "episode:yeongjong:4": "./assets/story/q-ep-yeongjong-4.jpg",
    "episode:bupyeong:1": "./assets/story/q-ep-bupyeong-1.jpg",
    "episode:bupyeong:2": "./assets/story/q-ep-bupyeong-2.jpg",
    "episode:bupyeong:3": "./assets/story/q-ep-bupyeong-3.jpg",
    "episode:bupyeong:4": "./assets/story/q-ep-bupyeong-4.jpg",
    "episode:bupyeong:5": "./assets/story/q-ep-bupyeong-5.jpg",
    "episode:bupyeong:6": "./assets/story/q-ep-bupyeong-6.jpg",
    "interlude:1": "./assets/story/q-fog-1.jpg",
    "interlude:2": "./assets/story/q-fog-2.jpg",
    "interlude:3": "./assets/story/q-fog-3.jpg",
    "interlude:4": "./assets/story/q-fog-4.jpg",
  },

  // 한 번씩 나오는 인물("@이름|때와 곳|아이콘")의 얼굴 그림. 키는 @ 뒤의 글자 그대로입니다. (ChatGPT 이미지 생성, 2026-12-03)
  faces: {
    "군사|1866년 · 정족산성|🛡️": "./assets/story/faces/f01.jpg",
    "군사|1871년 · 광성보|⚔️": "./assets/story/faces/f02.jpg",
    "군사|1871년 · 초지진|💣": "./assets/story/faces/f03.jpg",
    "군사|1879년 · 화도진|🛡️": "./assets/story/faces/f04.jpg",
    "나루 소년|372년 무렵 · 한나루|⛵": "./assets/story/faces/f05.jpg",
    "젊은 지도자|아주 먼 옛날 · 문학산|⛰️": "./assets/story/faces/f06.jpg",
    "제관|아주 먼 옛날 · 마니산|🔥": "./assets/story/faces/f07.jpg",
    "마을 사람|청동기 시대 · 강화|🪨": "./assets/story/faces/f08.jpg",
    "책지기|1866년 · 외규장각|📜": "./assets/story/faces/f10.jpg",
    "할아버지|1899년 · 제물포|👴": "./assets/story/faces/f11.jpg",
    "상인|1899년 · 개항장|💰": "./assets/story/faces/f12.jpg",
    "농부 아이|1899년 · 부평|🌾": "./assets/story/faces/f13.jpg",
    "일꾼|1897년 · 답동|🧱": "./assets/story/faces/f14.jpg",
    "정원사|1888년 · 응봉산|🌳": "./assets/story/faces/f15.jpg",
    "선교사|1890년 · 인천 언덕|⛪": "./assets/story/faces/f16.jpg",
    "신자|1900년 · 강화성당|🔔": "./assets/story/faces/f17.jpg",
    "부두 아이|1900년대 · 제물포|👦": "./assets/story/faces/f-dock-kid.jpg",        // 돌이에게 등을 받은 아이 (인물 이야기 '등불을 건네다' 그림 속 얼굴)
    "어른이 된 돌이|1900년대 · 제물포|⚓": "./assets/story/faces/f-dori-adult.jpg",     // 어른이 된 돌이 (같은 그림에서)
    "음식점 주인|1900년대 초 · 청국 조계|🍜": "./assets/story/faces/f19.jpg",
    "아이|1907년 · 창영학교|📖": "./assets/story/faces/f20.jpg",
    "석공|1908년 · 응봉산|⛏️": "./assets/story/faces/f21.jpg",
    "아저씨의 딸|1900년대 · 팔미도|🍱": "./assets/story/faces/f22-girl.jpg",
    "어른이 된 딸|1910년대 · 팔미도|🌸": "./assets/story/faces/f22-bride.jpg",
    "선생님이 된 순이|1950년대 · 부평초등학교|👩": "./assets/story/faces/f23-teacher.jpg",
    "어린 복례|1950년대 · 부평초등학교|📖": "./assets/story/faces/f-bokrye-child2.jpg",
    "스무 살 복례|1960년 · 부평|🏮": "./assets/story/faces/f-bokrye-bride.jpg",
    "순이|1945년 · 부평|👧": "./assets/story/faces/f23.jpg",
    "어부|1950년 · 인천 앞바다|🎣": "./assets/story/faces/f24.jpg",
    "물지게 아이|1960년대 · 수도국산|🪣": "./assets/story/faces/f25.jpg",
    "책방 주인|1960년대 · 배다리|📚": "./assets/story/faces/f26.jpg",
    "공사 감독|1990년대 · 영종도|🚧": "./assets/story/faces/f27.jpg",
    "섬 주민|2000년 · 영종도|⛴️": "./assets/story/faces/f28.jpg",
    "공항 직원|2001년 · 인천국제공항|🛬": "./assets/story/faces/f29.jpg",
    "공무원|2003년 · 송도|🗺️": "./assets/story/faces/f30.jpg",
    "다리 기술자|2009년 · 인천대교|🌉": "./assets/story/faces/f31.jpg",
    "현장 기술자|2009년 · 인천대교|👷": "./assets/story/faces/f32.jpg",
    "공원 관리인|2009년 · 센트럴파크|🌿": "./assets/story/faces/f33.jpg",
    "해설사|2010년 무렵 · 트라이볼|🎨": "./assets/story/faces/f34.jpg",
    "구경꾼|2014년 · 송도|🏙️": "./assets/story/faces/f35.jpg",
    "설계자|2010년대 · 설계 사무실|📐": "./assets/story/faces/f36.jpg",
    "손주|2010년대 · 송도 갯벌|🧒": "./assets/story/faces/f-grandson.jpg",
    "안내원|2018년 · 아트센터인천|🎻": "./assets/story/faces/f38.jpg",
    "할머니가 된 순이|2019년 · 캠프마켓 앞|👵": "./assets/story/faces/f-suni-old.jpg",
    "어른이 된 순이|1960년대 · 부평|👩": "./assets/story/faces/f23-teacher.jpg",
    "늙은 뱃사공|1880년 · 제물포 부두|🛶": "./assets/story/faces/f11.jpg",
    "늙은 뱃사공|1883년 · 제물포 부두|🛶": "./assets/story/faces/f11.jpg",
    "팔미도 아저씨|1910년대 · 팔미도|🕯️": "./assets/story/faces/f-keeper-1910.jpg",
    "팔미도 아저씨|1950년 · 팔미도|🕯️": "./assets/story/faces/f-keeper-old.jpg",
    "할머니가 된 아란|고려 후기 · 강화 나루|⛵": "./assets/story/faces/f-aran-old.jpg",
    "손녀|고려 후기 · 강화 나루|👧": "./assets/story/faces/f09.jpg",
    "옆집 아이|1944년 · 줄사택 골목|👦": "./assets/story/faces/f-neighbor-boy.jpg",
    "손녀|2020년대 · 계양산성박물관|👧": "./assets/story/faces/f-granddaughter.jpg",
    "할머니가 된 순이|2020년대 · 계양산성박물관|👵": "./assets/story/faces/f-suni-old.jpg",
    "군사|1882년 · 화도진|🛡️": "./assets/story/faces/f04.jpg",
    "여행자|오늘 · 인천역 앞|✈️": "./assets/story/faces/f46.jpg",
    "해설사|오늘 · 인천도시역사관|🗺️": "./assets/story/faces/f40.jpg",
    "수상택시 선장|오늘 · 센트럴파크|🚤": "./assets/story/faces/f41.jpg",
    "탐조 선생님|오늘 · 송도 갯벌|🔭": "./assets/story/faces/f42.jpg",
    "학예사|오늘 · 부평역사박물관|🏛️": "./assets/story/faces/f43.jpg",
    "전망대 안내원|오늘 · 월미전망대|🔭": "./assets/story/faces/f44.jpg",
    "산지기|오늘 · 마니산|⛰️": "./assets/story/faces/f45.jpg",
    "여행자|오늘 · 인천국제공항|✈️": "./assets/story/faces/f46.jpg",
    "가게 아이|오늘 · 차이나타운|🏮": "./assets/story/faces/f47.jpg",
    "아이|오늘 · 캠프마켓|⚽": "./assets/story/faces/f48.jpg",
    "글 읽는 소년|삼국 시대 · 계양산성|📜": "./assets/story/faces/f49.jpg",
    "아전|조선 시대 · 부평도호부|🖌️": "./assets/story/faces/f50.jpg",
    "옆집 아이|1944년 · 부평 줄사택|🏠": "./assets/story/faces/f51.jpg",
    "해설사|오늘 · 부평 지하호|🔦": "./assets/story/faces/f52.jpg",
    // 새 랜드마크 11곳의 인물 (2026-12-05)
    "관아 사령|조선 시대 · 인천도호부|🥁": "./assets/story/faces/f53.jpg",
    "젊은 유생|1880년대 · 인천향교|📜": "./assets/story/faces/f54.jpg",
    "유생이던 아버지|1907년 · 인천|📜": "./assets/story/faces/f55.jpg",
    "인주 고을 사람|고려 시대 · 인주|🏮": "./assets/story/faces/f56.jpg",
    "일꾼|조선 시대 · 원통이고개|⛏️": "./assets/story/faces/f57.jpg",
    "동네 아이|오늘 · 굴포천|🐟": "./assets/story/faces/f58.jpg",
    "들판 아이|조선 시대 · 부평|🌾": "./assets/story/faces/f59.jpg",
    "교생이 된 아이|조선 시대 · 부평향교|📖": "./assets/story/faces/f60.jpg",
    "영종진 군사|1653년 · 자연도|⚓": "./assets/story/faces/f61.jpg",
    "영종진 군사|1875년 · 영종진|⚓": "./assets/story/faces/f62.jpg",
    "할아버지 느티나무|천 년 넘게 · 용궁사|🌳": "./assets/story/faces/f63.jpg",
    "흥선군 이하응|1850년대 · 영종도|🖌️": "./assets/story/faces/f64.jpg",
    "어부|1866년 · 물치도 앞바다|🎣": "./assets/story/faces/f65.jpg",
    "인천 할아버지|옛날 · 작약도 소풍|🧺": "./assets/story/faces/f66.jpg",
    "훈련병|1870년 · 강화 연무당|🥁": "./assets/story/faces/f67.jpg",
    "조약문 필사관|1876년 · 강화|🖋️": "./assets/story/faces/f68.jpg",
    "조선 군사|1866년 · 덕진진|🛶": "./assets/story/faces/f69.jpg",
    "석공|1867년 · 덕진진|🔨": "./assets/story/faces/f70.jpg",
    "원범|1849년 · 강화|🌾": "./assets/story/faces/f71.jpg",
    "철종|1849년 · 강화|👑": "./assets/story/faces/f72.jpg",
    "안개 속 목소리|어딘가 · 잿빛 안개|🌫️": "./assets/story/faces/f-fog.jpg",
    // 이야기 호흡 늘리기에서 새로 나온 사람들 (2026-12-05)
    "공무원|2010년대 · G타워|🗺️": "./assets/story/faces/f-official2.jpg",
    "젊은 엄마 복례|1960년대 · 송도 바닷가|👒": "./assets/story/faces/f-bokrye-young.jpg",
    "일꾼의 아들|1937년 · 답동|🧱": "./assets/story/faces/f-worker-son.jpg",
    "군사|1875년 · 초지진|💣": "./assets/story/faces/f-soldier-chojijin.jpg",
    "군사|1866년 · 갑곶돈대|🏯": "./assets/story/faces/f-soldier-gapgot.jpg",
    "목수|조선 시대 · 전등사|🪚": "./assets/story/faces/f-carpenter.jpg",
    "학생 어머니|입학하던 날 · 인천|👩": "./assets/story/faces/f-student-mother.jpg",
    "보통학교 학생|1919년 · 인천|🎒": "./assets/story/faces/f-student1919.jpg",
    "역무원|새 역이 선 날 · 인천역|🚉": "./assets/story/faces/f-stationman.jpg",
    "성 쌓는 아저씨|아주 먼 옛날 · 계양산|🧺": "./assets/story/faces/f-wallbuilder.jpg",
    "강화 주민|2000년 · 부근리|📰": "./assets/story/faces/f-ganghwa-villager.jpg",
    "절 스님|오늘 · 용궁사|📿": "./assets/story/faces/f-monk.jpg",
    "학예사|2023년 · 국립세계문자박물관|🔤": "./assets/story/faces/f-curator.jpg",
    "동네 할아버지|정상이 열리던 날 · 문학산|🥾": "./assets/story/faces/f-munhak-grandpa.jpg",
    "관람객 할아버지|오늘 · 달동네박물관|👴": "./assets/story/faces/f-museum-grandpa.jpg",
    "산을 오른 할아버지|문이 열린 날 · 월미산|🧓": "./assets/story/faces/f-wolmi-grandpa.jpg",
    "다리 관리원|오늘 · 영종대교|🦺": "./assets/story/faces/f-bridge-keeper.jpg",
    "동네 할아버지|오늘 · 부평|🧓": "./assets/story/faces/f-bupyeong-grandpa.jpg",
    // 오늘의 인천 6곳 (2026-12-05)
    "고등학생|2002년 6월 14일 · 문학경기장|📣": "./assets/story/faces/f-munhak-fan.jpg",
    "초등학생|오늘 · 문학경기장역|🚇": "./assets/story/faces/f-munhak-kid.jpg",
    "열차 차장|1960년대 · 소래역|🚂": "./assets/story/faces/f-sorae-conductor.jpg",
    "늙은 염부|1990년대 말 · 소래 염전|🧂": "./assets/story/faces/f-sorae-salter.jpg",
    // 월미바다열차·월미테마파크 (2026-12-08)
    "열차 안내원|오늘 · 월미바다열차|🚝": "./assets/story/faces/f-seatrain-guide.jpg",
    "철길 점검원|2010년 · 월미은하레일|🔧": "./assets/story/faces/f-galaxy-inspector.jpg",
    "대관람차 안내원|오늘 · 월미테마파크|🎡": "./assets/story/faces/f-wheel-guide.jpg",
    "놀이기구 안전 요원|오늘 · 월미테마파크|🦺": "./assets/story/faces/f-ride-safety.jpg",
    "갑문 일꾼|1910년대 · 제물포|⚓": "./assets/story/faces/f-lock-worker.jpg",
    "갑문 운영원|1974년 · 인천항 갑문|📻": "./assets/story/faces/f-lock-operator.jpg",
    "우체부|1985년 · 구월동|🚲": "./assets/story/faces/f-cityhall-postman.jpg",
    "회사원|2019년 가을 · 인천애뜰|🧺": "./assets/story/faces/f-cityhall-worker.jpg",
    "할머니|1990년대 봄 · 인천대공원|🍱": "./assets/story/faces/f-park-grandma.jpg",
    "꽃길 아이|오늘 · 인천대공원|🌸": "./assets/story/faces/f-park-kid.jpg",
    "첫 유람선 선장|2012년 · 정서진|🚢": "./assets/story/faces/f-ara-captain.jpg",
    "자전거 탄 학생|오늘 · 정서진|🚲": "./assets/story/faces/f-ara-cyclist.jpg",
    // 2026-12-13 추가 랜드마크 10곳의 인물
    "이민 가는 청년|1902년 · 제물포|🧳": "./assets/story/faces/f-emig-youth.jpg",
    "농장 일꾼 아저씨|1900년대 · 하와이|🌾": "./assets/story/faces/f-hawaii-worker.jpg",
    "젊은 선원|1950년 · 인천 앞바다|⚓": "./assets/story/faces/f-young-sailor.jpg",
    "참전용사 할아버지|오늘 · 인천상륙작전기념관|🎖️": "./assets/story/faces/f-veteran.jpg",
    "공원지기|1890년대 · 언덕 위 공원|🌳": "./assets/story/faces/f-parkkeeper-1890.jpg",
    "산책하는 할머니|오늘 · 자유공원|👵": "./assets/story/faces/f-walk-grandma.jpg",
    "호텔 일꾼|1890년대 · 대불호텔|🧳": "./assets/story/faces/f-hotel-porter.jpg",
    "전시관 해설사|오늘 · 대불호텔전시관|🔍": "./assets/story/faces/f-daebul-docent.jpg",
    "바다 건너온 농부|1900년대 · 신포 장터|🥕": "./assets/story/faces/f-sinpo-farmer.jpg",
    "가게 할머니|오늘 · 신포국제시장|👵": "./assets/story/faces/f-sinpo-grandma.jpg",
    "창고지기|1948년 · 개항장 창고|📦": "./assets/story/faces/f-warehouse-keeper.jpg",
    "화가|오늘 · 인천아트플랫폼|🖌️": "./assets/story/faces/f-artp-painter.jpg",
    "할머니|오늘 · 강화평화전망대|👵": "./assets/story/faces/f-peace-grandma.jpg",
    "할아버지|아침 · 망배단|🙇": "./assets/story/faces/f-mangbae-grandpa.jpg",
    "자원봉사자 누나|2014년 · 아시아드주경기장|🙋": "./assets/story/faces/f-asiad-volunteer.jpg",
    "엄마|오늘 · 아시아드주경기장|👩": "./assets/story/faces/f-asiad-mom.jpg",
    "아주머니|1950년대 · 교동도|🧺": "./assets/story/faces/f-gyodong-refugee.jpg",
    "이발소 할아버지|오늘 · 대룡시장|💈": "./assets/story/faces/f-daeryong-barber.jpg",
    "아빠|오늘 · 무의도|👨": "./assets/story/faces/f-muui-dad.jpg",
    "해양경찰관|오늘 · 무의도|⛑️": "./assets/story/faces/f-coast-guard.jpg",
  },
  // 컷신 영상(장면 키 → mp4): 그 장면이 시작될 때 그림 대신 짧은 영상이 한 번 재생됩니다.
  // Grok Imagine 으로 이 게임의 장면 그림을 움직이게 만든 영상입니다 (assets/video/ATTRIBUTION.md).
  videos: {
    intro: "./assets/video/intro.mp4",
    finale: "./assets/video/finale.mp4",
    "epilogue:songdo": "./assets/video/songdo.mp4",
    "epilogue:port": "./assets/video/port.mp4",
    "epilogue:ganghwa": "./assets/video/ganghwa.mp4",
    "epilogue:yeongjong": "./assets/video/yeongjong.mp4",
    "epilogue:bupyeong": "./assets/video/bupyeong.mp4",
    "chapter:songdo": "./assets/video/chapter-songdo.mp4",
    "chapter:port": "./assets/video/chapter-port.mp4",
    "chapter:ganghwa": "./assets/video/chapter-ganghwa.mp4",
    "chapter:yeongjong": "./assets/video/chapter-yeongjong.mp4",
    "chapter:bupyeong": "./assets/video/chapter-bupyeong.mp4",
    "bridge:b1": "./assets/video/bridge-b1.mp4",
    "bridge:b2": "./assets/video/bridge-b2.mp4",
    "bridge:b3": "./assets/video/chapter-port.mp4",
    "bridge:b4": "./assets/video/ev-1902.mp4",
    "bridge:b5": "./assets/video/bridge-b5-farewell.mp4",
    "bridge:b6": "./assets/video/bridge-b6.mp4",
    // 안개 막간과 지역 마지막 에피소드 (2026-12-05, Grok)
    "interlude:1": "./assets/video/fog-1.mp4",
    "interlude:2": "./assets/video/fog-2.mp4",
    "interlude:3": "./assets/video/fog-3.mp4",
    "interlude:4": "./assets/video/fog-4.mp4",
    "episode:songdo:6": "./assets/video/ep-songdo-6.mp4",
    "episode:port:5": "./assets/video/ep-port-5.mp4",
    "episode:ganghwa:5": "./assets/video/ep-ganghwa-5.mp4",
    "episode:yeongjong:4": "./assets/video/ep-yeongjong-4.mp4",
    "episode:bupyeong:5": "./assets/video/ep-bupyeong-5.mp4",
  },
  // 얼굴 그림의 표정 바꾸기: 대사 첫 칸(표정)이 happy·worried·surprised 이면 이 그림을 씁니다.
  faceMoods: {
    "순이|1945년 · 부평|👧": {"happy": "./assets/story/faces/f23-happy.jpg", "worried": "./assets/story/faces/f23-worried.jpg", "surprised": "./assets/story/faces/f23-surprised.jpg"},
  },
  // 등불의 계보: 두 지역의 기억을 모두 되찾으면 열리는 연결 이야기. 등불이 누구 손에서 누구 손으로 건너갔는지 알려 줍니다.
  // needs = 먼저 본 이야기 열쇠(지금 탐험 방법 기준). from/to = 기억 일지의 계보도에 쓰는 이름.
  bridges: [
    {
      "id": "b1",
      "title": "미추홀의 첫 불씨",
      "from": "문학산 사람들",
      "to": "능허대 나루 소년",
      "needs": [
        "epilogue:songdo"
      ],
      "lines": [
        [
          "normal",
          "등불 속 가장 깊은 곳에서 아주 오래된 기억이 깨어났어. 문학산 꼭대기야."
        ],
        [
          "normal",
          "산 위에서 피운 불씨 하나를 질그릇에 담아 바닷가 나루까지 들고 내려가자. 멀리 떠나는 배가 길을 잃지 않게.",
          "@젊은 지도자|아주 먼 옛날 · 문학산|⛰️"
        ],
        [
          "happy",
          "제가 들고 갈게요! 바람이 불어도 손으로 감싸면 안 꺼져요.",
          "@나루 소년|372년 무렵 · 한나루|⛵"
        ],
        [
          "surprised",
          "그 소년이 들고 간 불씨가… 바로 나였어. 나는 처음부터 '길을 비추라'고 건네진 불이었구나."
        ]
      ]
    },
    {
      "id": "b2",
      "title": "바다를 건넌 불씨",
      "from": "능허대 나루 소년",
      "to": "강화의 아란",
      "needs": [
        "epilogue:songdo",
        "epilogue:ganghwa"
      ],
      "lines": [
        [
          "normal",
          "능허대 나루의 불씨는 그 뒤로 어떻게 됐을까? 등불이 바닷길을 따라 북쪽으로 흘러가."
        ],
        [
          "normal",
          "서해의 뱃사람들은 나루마다 불씨를 나눠 썼대. 한 배가 불을 잃으면 옆 배가 붙여 주는 식으로."
        ],
        [
          "happy",
          "우리 아버지 등불도 할아버지의 할아버지 때부터 이어 온 불이래! 남쪽 바다 어느 나루에서 처음 붙여 왔다던데?",
          "aran"
        ],
        [
          "surprised",
          "팔백 년도 더 지나서, 그 불씨가 강화의 아란이 손에 닿은 거야. 송도와 강화가 이렇게 이어져 있었다니!"
        ]
      ]
    },
    {
      "id": "b3",
      "title": "강화에서 온 늙은 뱃사공",
      "from": "아란의 집안",
      "to": "제물포의 돌이",
      "needs": [
        "epilogue:ganghwa",
        "epilogue:port"
      ],
      "lines": [
        [
          "normal",
          "1883년, 막 문을 연 제물포 부두야. 강화에서 온 늙은 뱃사공이 쉬어 가고 있어."
        ],
        [
          "normal",
          "이 등은 우리 집안에서 대대로 내려온 거란다. 아주 먼 옛날 고려 때, 강화 나루를 지키던 할머니한테서 내려왔다더구나. 아란이라고 했던가.",
          "@늙은 뱃사공|1883년 · 제물포 부두|🛶"
        ],
        [
          "surprised",
          "저한테요? 저는 집도 없는 심부름꾼인데요…",
          "dori"
        ],
        [
          "normal",
          "그러니까 더 필요하지. 밤 부두에서 길을 잃는 사람을 비춰 주거라. 모르는 건 물어보고.",
          "@늙은 뱃사공|1883년 · 제물포 부두|🛶"
        ],
        [
          "happy",
          "아란이 손녀에게 했던 말이랑 똑같아! 돌이가 들고 있던 등은 아란이의 등이었어."
        ]
      ]
    },
    {
      "id": "b4",
      "title": "하와이로 떠나는 날",
      "from": "돌이의 부두 아이",
      "to": "팔미도 아저씨",
      "needs": [
        "epilogue:port",
        "epilogue:yeongjong"
      ],
      "lines": [
        [
          "worried",
          "1902년 12월, 제물포 부두. 하와이로 가는 배가 뱃고동을 울려."
        ],
        [
          "worried",
          "아저씨, 저 이제 하와이로 가요. 돌이 아저씨가 주신 이 등… 바다 건너까지 가져가면 꺼질 것 같아요.",
          "@부두 아이|1900년대 · 제물포|👦"
        ],
        [
          "normal",
          "그럼 내가 맡아 두마. 나는 내년 봄부터 팔미도 등대를 지키게 됐거든. 이 작은 불을 큰 불의 씨앗으로 쓰겠네.",
          "keeper"
        ],
        [
          "surprised",
          "그래서 1903년 팔미도의 첫 불빛 속에 돌이의 등불이 들어 있었던 거야!"
        ],
        [
          "normal",
          "떠나는 사람은 불을 남기고, 남는 사람은 그 불을 지켰어. 사건 카드 '하와이 첫 이민'과도 이어지는 이야기야."
        ]
      ]
    },
    {
      "id": "b5",
      "title": "등대지기의 딸",
      "from": "팔미도 아저씨",
      "to": "순이 어머니",
      "needs": [
        "epilogue:yeongjong",
        "epilogue:bupyeong"
      ],
      "lines": [
        [
          "normal",
          "팔미도 등대 꼭대기에 도시락을 들고 올라왔던 아저씨의 딸, 기억나? 그 아이가 어른이 됐어."
        ],
        [
          "happy",
          "아버지, 저 부평으로 시집가요. 넓은 들판이 있는 곳이래요.",
          "@어른이 된 딸|1910년대 · 팔미도|🌸"
        ],
        [
          "normal",
          "이 등을 가져가거라. 바다에서는 배를 비췄지만, 들판에서는 집으로 돌아오는 식구들을 비춰 줄 게다.",
          "@팔미도 아저씨|1910년대 · 팔미도|🕯️"
        ],
        [
          "surprised",
          "그 딸이 바로 순이 어머니였어! 대문 앞에 걸어 두고 순이를 기다리던 등은 팔미도 등대에서 온 거였어."
        ]
      ]
    },
    {
      "id": "b6",
      "title": "부평에서 온 등",
      "from": "순이 선생님",
      "to": "제자 복례",
      "needs": [
        "epilogue:bupyeong",
        "epilogue:songdo"
      ],
      "lines": [
        ["normal", "1960년 봄, 부평. 선생님이 된 순이가 다 자란 제자를 배웅하고 있어. 맨 앞줄에서 질문이 제일 많던 그 아이야."],
        ["happy", "복례야, 송도 바닷가 마을로 시집간다며? 이 등 가져가. 우리 엄마가 나를 기다리며 대문 앞에 걸어 두던 등이야.", "@어른이 된 순이|1960년대 · 부평|👩"],
        ["normal", "엄마가 그러셨어. '기다리던 사람은 다 돌아왔으니, 이제 길이 필요한 사람한테 주거라.'", "@어른이 된 순이|1960년대 · 부평|👩"],
        ["happy", "선생님, 새벽 뻘에 나갈 때 꼭 들고 다닐게요. 불빛을 보면 선생님 생각이 날 거예요.", "@스무 살 복례|1960년 · 부평|🏮"],
        ["surprised", "복례 할머니가 갯벌에서 들던 등이 순이 선생님의 등이었다니! 바다에서 들판으로 갔던 불이 다시 바다로 돌아갔어."]
      ]
    }
  ],

  // 유물을 얻을 때 듣는 주인의 한마디 (유물 id → 대사). 유물 목록: data/artifacts.js
  artifacts: {
    "oil-lamp": [
      [
        "happy",
        "이 흙 등잔, 낯익어! 문학산 사람들이 처음 나를 담았던 그릇이랑 꼭 닮았어."
      ]
    ],
    "clam-basket": [
      [
        "happy",
        "바구니가 묵직하지? 그날 뻘이 아주 후했단다. 이걸로 우리 막내 운동화를 샀지.",
        "halmae"
      ]
    ],
    "ship-lantern": [
      [
        "happy",
        "내 등이다! 강화 뱃사공 할아버지가 준 거야. 반짝반짝 잘 닦아 놨지?",
        "dori"
      ]
    ],
    "locomotive": [
      [
        "surprised",
        "이 기관차 타고 처음 한양 가던 날, 심장이 터지는 줄 알았어!",
        "dori"
      ]
    ],
    "jajang-bowl": [
      [
        "happy",
        "청국 조계 골목에서 이 냄새가 나면 부두 일꾼들이 다 모여들었대. 배고픈 사람들의 든든한 한 그릇이었어."
      ]
    ],
    "sail-boat": [
      [
        "happy",
        "아버지 배랑 똑같이 생겼어! 돛을 이렇게 틀면 거센 물살도 비껴갈 수 있어.",
        "aran"
      ]
    ],
    "royal-book": [
      [
        "normal",
        "강화의 책지기들이 목숨처럼 지키던 의궤야. 바다 건너 갔다가 백사십오 년 만에 돌아왔어."
      ]
    ],
    "dolmen": [
      [
        "normal",
        "삼천 년 전 사람들도 소중한 사람을 기억하려고 이렇게 큰 돌을 올렸어. 기억하는 마음은 아주 오래됐구나."
      ]
    ],
    "lighthouse-lamp": [
      [
        "happy",
        "이 렌즈 속에 부두 아이가 맡기고 간 작은 불씨가 들어 있었지. 첫날 밤 불을 켜던 손이 아직도 떨린다네.",
        "keeper"
      ]
    ],
    "gate-lantern": [
      [
        "happy",
        "아버지가 팔미도에서 주신 등이란다. 이 불 덕분에 순이가 집을 찾아왔지.",
        "mother"
      ]
    ],
    "mokgan": [
      [
        "happy",
        "할머니가 손녀랑 보던 그 목간이야! 글은 천 년이 지나도 말을 걸어 와."
      ]
    ],
    "gramophone": [
      [
        "surprised",
        "구락부 창문 너머로 이 축음기 소리를 몰래 듣던 날이 있었어. 처음 듣는 음악이었지!",
        "dori"
      ]
    ],
    "cotton-armor": [
      ["worried", "무명을 여러 겹 겹쳐 꿰맨 갑옷이다. 한여름 광성보에서 이걸 입고 끝까지 자리를 지켰지.", "@군사|1871년 · 광성보|⚔️"]
    ],
    "hongipo": [
      ["normal", "좁은 바닷길로 큰 배가 들어오면 이 대포로 맞섰다. 성벽 옆 소나무가 그날을 다 봤지.", "@군사|1871년 · 초지진|💣"]
    ],
    "slate-satchel": [
      ["happy", "공책이 귀해서 석판에 글씨를 쓰고 지우고 또 썼어! 책은 보자기에 싸서 허리에 둘렀지.", "@아이|1907년 · 창영학교|📖"]
    ],
    "water-yoke": [
      ["normal", "공동 수도에서 물을 받아 이 지게로 언덕을 올라요. 한 방울도 흘리면 안 돼요!", "@물지게 아이|1960년대 · 수도국산|🪣"]
    ],
    "altar-model": [
      ["normal", "아래는 둥글게, 위는 네모나게. 하늘과 땅을 함께 모시는 모양이니라.", "@제관|아주 먼 옛날 · 마니산|🔥"]
    ],
    "mason-tools": [
      ["happy", "이 정으로 바위를 한 땀 한 땀 쪼았지. 홍예문 돌마다 우리 손자국이 남아 있을 거다.", "@석공|1908년 · 응봉산|⛏️"]
    ],
    "church-bell": [
      ["happy", "벽돌을 다 쌓고 처음 종이 울리던 날, 온 동네가 고개를 들었단다.", "@일꾼|1897년 · 답동|🧱"]
    ]
  },

  // 등장인물 (모두 지어낸 인물입니다). icon 은 얼굴 대신 그 사람을 떠올리게 하는 물건입니다. 대사 세 번째 칸에 id 를 쓰면 그 사람이 말합니다.
  cast: {
    halmae: {"name": "복례 할머니", "role": "1990년대 · 송도 갯벌", "icon": "🐚", "image": "./assets/story/cast-halmae.jpg", "moods": {"happy": "./assets/story/cast-halmae-happy.jpg", "worried": "./assets/story/cast-halmae-worried.jpg", "surprised": "./assets/story/cast-halmae-surprised.jpg"}},
    dori: {"name": "돌이", "role": "1883년 · 제물포 부두", "icon": "⚓", "image": "./assets/story/cast-dori.jpg", "moods": {"happy": "./assets/story/cast-dori-happy.jpg", "worried": "./assets/story/cast-dori-worried.jpg", "surprised": "./assets/story/cast-dori-surprised.jpg"}},
    aran: {"name": "아란", "role": "1232년 · 강화 뱃길", "icon": "⛵", "image": "./assets/story/cast-aran.jpg", "moods": {"happy": "./assets/story/cast-aran-happy.jpg", "worried": "./assets/story/cast-aran-worried.jpg", "surprised": "./assets/story/cast-aran-surprised.jpg"}},
    keeper: {"name": "팔미도 아저씨", "role": "1903년 · 팔미도", "icon": "🕯️", "image": "./assets/story/cast-keeper.jpg", "moods": {"happy": "./assets/story/cast-keeper-happy.jpg", "worried": "./assets/story/cast-keeper-worried.jpg", "surprised": "./assets/story/cast-keeper-surprised.jpg"}},
    mother: {"name": "순이 어머니", "role": "1941년 · 부평", "icon": "🏮", "image": "./assets/story/cast-mother.jpg", "moods": {"happy": "./assets/story/cast-mother-happy.jpg", "worried": "./assets/story/cast-mother-worried.jpg", "surprised": "./assets/story/cast-mother-surprised.jpg"}},
  },

  chapters: {
    bupyeong: {
      prologue: [
        ["normal", "여기는 부평이야. 지금은 집과 가게가 빽빽하지만, 옛날에는 끝없이 넓은 들판이었어."],
        ["worried", "이 들판에는 빼앗기고, 막히고, 오래 기다린 기억이 묻혀 있어."],
        ["worried", "어디선가 누군가를 기다리는 불빛이 느껴져. 대문 앞에 걸어 둔 작은 등 같아."],
        ["normal", "기차가 처음 들판을 가로지르던 날부터 차례로 가 보자."],
      ],
      areaDone: [
        ["happy", "부평의 들과 거리에 색이 돌아왔어! 닫혀 있던 담장도 열렸네."],
        ["normal", "순이 어머니가 기다리던 날이 정말로 온 거야. 팔십 년이 걸렸지만."],
        ["normal", "이 기억들을 모아 둔 집이 남았어. 박물관으로 가 보자."],
      ],
      epilogue: [
        ["happy", "부평의 기억을 모두 되찾았어. 들판이 일터가 되고, 막혔던 땅이 다시 열린 이야기였네."],
        ["surprised", "앗, 등불이 따뜻해졌어! 생각났어. 대문 앞에 걸려 딸을 기다리던 등, 그게 바로 나였어."],
        ["happy", "(어머니의 목소리) 우리 딸은 무사히 돌아왔단다. 담장이 열리는 것도 봤으니 됐다. 이 불, 이제 네가 지켜 주렴.", "mother"],
        ["happy", "불씨를 돌려받았어! 지금까지 모은 불씨는 {embers}개야."],
        ["worried", "담장 안의 일은 오랫동안 아무도 말하지 못했지. 말하지 못한 기억 위에 안개가 쌓이는 걸까?"],
        ["normal", "아픈 기억도 잊지 않고 지키는 것. 그게 색을 잃지 않는 방법이야."],
      ],
    },
    songdo: {
      prologue: [
        ["normal", "여기는 송도야. 높은 건물이 가득하지만, 내가 어릴 적엔 온통 바다와 갯벌이었어."],
        ["happy", "어디선가 바다 냄새 나는 불씨가 느껴져! 먼저 바다 위에 다리가 놓이던 날로 가 보자."],
      ],
      areaDone: [
        ["happy", "봐, 송도에 색이 돌아왔어! 바다 위에 도시를 세운 사람들의 기억이야."],
        ["normal", "복례 할머니가 조개를 캐던 그 뻘 위에 지금 우리가 서 있는 거야. 신기하지?"],
        ["normal", "그런데 저기 키 큰 건물과 그릇 모양 건물은 아직 잿빛이네. 랜드마크에는 더 깊은 기억이 잠겨 있어."],
      ],
      epilogue: [
        ["happy", "송도의 기억을 모두 되찾았어. 갯벌이 도시가 되기까지, 정말 긴 시간 여행이었지?"],
        ["surprised", "앗, 등불이 따뜻해졌어! 생각났어. 갯벌에서 할머니가 들고 있던 등, 그게 바로 나였어. 새벽 물때마다 할머니 손에 들려 뻘을 비췄지."],
        ["happy", "(할머니의 목소리) 얘야, 이 뻘에 사람이 살았다는 걸 누가 기억해 주면 그걸로 됐다. 등불 잘 부탁한다.", "halmae"],
        ["happy", "불씨를 돌려받았어! 지금까지 모은 불씨는 {embers}개야."],
        ["worried", "그런데 이상해. 갯벌이 사라지자 할머니 이야기를 묻는 사람도 없어졌거든. 안개는 그럴 때 짙어지는 걸까?"],
        ["normal", "새 땅을 얻으면서 갯벌을 잃었다는 것도 잊지 말자. 기억한다는 건 좋은 일과 아쉬운 일을 함께 간직하는 거야."],
      ],
    },
    port: {
      prologue: [
        ["normal", "개항장에 왔어. 지금은 조용한 언덕길이지만, 140여 년 전에는 온 나라에서 가장 떠들썩한 곳이었어."],
        ["surprised", "낯선 배, 낯선 말, 처음 보는 물건들! 닫혀 있던 나라의 문이 바로 여기서 열렸거든."],
        ["worried", "귀 기울여 봐. 안개 속에서 뱃고동 소리가 희미하게 들려. 누군가 부두에서 우리를 기다리는 것 같아."],
        ["normal", "등불을 1883년에 맞출게. 제물포 부두로 가 보자."],
      ],
      areaDone: [
        ["happy", "개항장 거리에 색이 번지고 있어! 기차 소리도 다시 들리는 것 같아."],
        ["normal", "돌이도 저 기차를 봤을까? 부두 소년에게는 세상이 날마다 새로웠을 거야."],
        ["normal", "이제 언덕의 건물들과 붉은 등이 걸린 거리 차례야. 그곳에 살던 사람들의 기억을 찾으러 가자."],
      ],
      epilogue: [
        ["happy", "개항장의 시계가 다시 움직여! 인천에 '우리나라 최초'가 왜 그렇게 많은지 이제 알겠지?"],
        ["surprised", "앗, 등불이 따뜻해졌어! 생각났어. 부두에서 사람들 발밑을 비춰 주던 돌이, 그 아이가 든 등이 바로 나였어."],
        ["happy", "(돌이의 목소리) 나 같은 심부름꾼 이야기도 누가 물어봐 주네! 그 등, 다음 사람한테 꼭 전해 줘.", "dori"],
        ["happy", "불씨를 돌려받았어! 지금까지 모은 불씨는 {embers}개야."],
        ["worried", "돌이 같은 보통 사람들 이야기는 책에 잘 남지 않아. 아무도 묻지 않으면 그 자리에 안개가 내려앉는 걸까?"],
        ["worried", "새로운 문물이 들어온 건 신나는 일이었지만, 나라의 힘이 약해 억울한 일도 많았어. 그것도 함께 기억해 줘."],
      ],
    },
    ganghwa: {
      prologue: [
        ["normal", "강화도야. 이 섬은 '지붕 없는 박물관'이라고 불려. 아주 먼 옛날부터 가까운 옛날까지, 시간이 층층이 쌓여 있거든."],
        ["surprised", "등불 눈금이 마구 흔들려! 청동기 시대, 고려, 조선… 가야 할 시간이 정말 많아."],
        ["worried", "불씨의 기척도 느껴져. 아주 오래된… 바닷바람에 흔들리는 작은 불빛이야."],
        ["normal", "먼저 800년 전으로 가자. 나라의 수도가 이 섬으로 옮겨 오던 날이야."],
      ],
      areaDone: [
        ["happy", "강화의 들판과 산에 색이 돌아왔어! 섬이 지켜 온 기억이 정말 많지?"],
        ["normal", "아란이가 비추던 그 사나운 물길이 섬을 지켜 준 거야. 바다가 성벽이었던 셈이지."],
        ["normal", "들판의 커다란 돌과 바닷가 성벽은 아직 안개 속이야. 가장 오래된 기억과 가장 아픈 기억이 거기 있어."],
      ],
      epilogue: [
        ["happy", "강화도의 긴 시간을 모두 다녀왔어. 고인돌을 세운 사람들부터 성벽을 지킨 사람들까지!"],
        ["surprised", "앗, 등불이 따뜻해졌어! 생각났어. 뱃머리에서 물길을 비추던 아란이, 그 손의 등이 바로 나였어. 팔백 년 전에도 나는 여기 있었구나."],
        ["happy", "(아란이의 목소리) 다들 무사히 건넜어. 누가 길을 비춰 주면 사람은 건널 수 있어. 등불을 부탁해.", "aran"],
        ["happy", "불씨를 돌려받았어! 지금까지 모은 불씨는 {embers}개야."],
        ["worried", "아무리 큰 돌과 성벽도 사연을 묻는 사람이 없으면 그냥 돌이 돼. 안개는 거기서 피어나는 걸까?"],
        ["normal", "이 작은 섬이 나라가 어려울 때마다 버팀목이 되어 주었구나. {name} 덕분에 그 기억이 다시 빛나."],
      ],
    },
    yeongjong: {
      prologue: [
        ["normal", "영종도야. 지금은 하루에도 수많은 비행기가 뜨고 내리지만, 얼마 전까지는 배를 타야 올 수 있는 조용한 섬이었어."],
        ["surprised", "섬이 어떻게 세계로 가는 문이 됐을까? 바다 밑에 그 기억이 가라앉아 있어."],
        ["worried", "저 멀리 깜빡이는 불빛 보여? 안개 속에서도 꺼지지 않는 불이 하나 있어."],
        ["normal", "공항이 생기기 전, 두 섬 사이에 바다가 있던 때로 가 보자."],
      ],
      areaDone: [
        ["happy", "영종도의 하늘과 바다에 색이 돌아왔어! 뱃길과 하늘길의 기억이야."],
        ["normal", "아저씨가 지킨 불빛을 따라 배가 드나들었고, 이제는 활주로 불빛을 따라 비행기가 내려와."],
        ["normal", "바다 위의 높은 탑과 커다란 터미널이 남았어. 섬을 세계와 이어 준 기억을 찾으러 가자."],
      ],
      epilogue: [
        ["happy", "영종도의 기억을 모두 되찾았어. 등대 불빛에서 활주로 불빛까지, 길을 밝혀 온 이야기였네."],
        ["surprised", "앗, 등불이 따뜻해졌어! 생각났어. 팔미도 계단을 오르던 등대지기 아저씨, 그 손의 작은 등이 바로 나였어."],
        ["happy", "(아저씨의 목소리) 배가 바뀌고 길이 바뀌어도 불을 지키는 사람은 있어야 하네. 이제 자네 차례야.", "keeper"],
        ["happy", "불씨를 돌려받았어! 지금까지 모은 불씨는 {embers}개야."],
        ["worried", "다리가 놓이자 나루터 이야기는 금세 잊혔어. 아무도 다니지 않는 길에 안개가 끼는 걸까?"],
        ["normal", "바닷길, 다리, 하늘길. 인천은 언제나 어딘가로 이어 주는 곳이었어."],
      ],
    },
  },

  // 퀴즈 앞에 한 번 나오는 만남 장면. 미션 id 별로 적습니다.
  encounters: {
    // 새 미니게임 보너스 미션 (2026-12-03)
    "songdo-word": [
      ["worried", "{name}, 문학산에서 들은 그 이름 기억나? 안개가 그 이름을 글자 조각으로 흩어 놓았어!"],
      ["normal", "나라 이름은 백성이 불러 줘야 살아 있는 법이다. 조각을 모아 다시 불러 다오.", "@젊은 지도자|아주 먼 옛날 · 문학산|⛰️"],
      ["happy", "글자를 순서대로 골라 줘. 첫 글자부터 차근차근!"],
    ],
    "port-word": [
      ["surprised", "개항장 안내판 글자가 바람에 우수수 떨어졌어!"],
      ["normal", "허허, 내가 어릴 적엔 이 항구를 모두 그 이름으로 불렀지. 외국 배가 처음 들어오던 해에도 말이야.", "@할아버지|1899년 · 제물포|👴"],
      ["happy", "할아버지가 부르던 항구 이름, 우리가 다시 붙여 주자!"],
    ],
    "ganghwa-word": [
      ["worried", "강화도 왕실 도서관 현판이 부서져 있어… 1866년, 이곳에 무슨 일이 있었던 걸까?"],
      ["worried", "임금님께서 아끼시던 책들을 지켜야 하는데… 현판마저 산산조각이 났구나.", "@책지기|1866년 · 외규장각|📜"],
      ["normal", "현판 이름을 되살리면 책들이 돌아올 길도 기억해 낼 수 있을 거야."],
    ],
    "yeongjong-word": [
      ["normal", "팔미도 아저씨의 등대 일지야. 그런데 섬 이름만 쏙 지워졌어."],
      ["normal", "이 일지에는 우리나라 첫 등대에 불을 밝힌 날이 적혀 있단다. 섬 이름을 다시 적어 주겠니?", "keeper"],
      ["happy", "여덟 팔 자로 시작하는 그 섬! 글자를 찾아보자."],
    ],
    "bupyeong-word": [
      ["worried", "캠프마켓 담장 안에서 낡은 출입증이 나왔어. 공장 이름 부분이 찢어져 있어…"],
      ["worried", "우리 동네 사람들이 매일 아침 그 공장으로 끌려가듯 일하러 갔단다. 그 이름을 잊으면 안 돼.", "mother"],
      ["normal", "아픈 기억이지만, 이름을 기억해야 다시는 그런 일이 없도록 지킬 수 있어."],
    ],
    "songdo-puzzle": [
      ["surprised", "센트럴파크 사진이 물에 젖어서 조각조각 떨어졌어!"],
      ["happy", "어이쿠, 손님들 기념사진이 다 흩어졌네! 조각을 맞추면 내 배에 한 번 더 태워 주지요.", "@수상택시 선장|오늘 · 센트럴파크|🚤"],
      ["normal", "두 조각을 차례로 누르면 자리가 바뀌어. 수로가 이어지게 맞춰 보자!"],
    ],
    "port-puzzle": [
      ["surprised", "홍예문 돌 하나하나가 그림 조각처럼 흩어졌어!"],
      ["normal", "이 문은 우리가 바위를 정으로 한 땀 한 땀 쪼아 만든 거다. 돌 하나도 제자리가 있지.", "@석공|1908년 · 응봉산|⛏️"],
      ["happy", "무지개 모양이 되도록 조각을 맞춰 보자, {name}!"],
    ],
    "ganghwa-puzzle": [
      ["normal", "마니산 꼭대기 바람이 제단 그림을 흩날려 버렸어."],
      ["normal", "하늘에 올리는 제단은 아래는 둥글고 위는 네모나다. 그 모양을 기억하면 맞출 수 있을 게다.", "@제관|아주 먼 옛날 · 마니산|🔥"],
      ["happy", "둥근 아래, 네모난 위! 조각을 맞추자."],
    ],
    "yeongjong-puzzle": [
      ["worried", "파도가 등대 그림을 덮쳐서 조각이 흩어졌어!"],
      ["happy", "우리 아버지 등대예요! 도시락 들고 갈 때마다 보던 그 모습 그대로 맞춰 주세요.", "@아저씨의 딸|1900년대 · 팔미도|🍱"],
      ["normal", "하얀 탑 꼭대기에 불빛이 오도록, 조각을 맞춰 보자."],
    ],
    "bupyeong-puzzle": [
      ["normal", "담장이 열린 캠프마켓에 오래된 벽돌 건물 그림이 흩어져 있어."],
      ["happy", "여기 원래 들어올 수 없던 곳이래요! 이제 우리가 공 차는 운동장이에요.", "@아이|오늘 · 캠프마켓|⚽"],
      ["normal", "닫혀 있던 시간과 열린 오늘을 이어 주는 그림이야. 조각을 맞춰 줘."],
    ],
    "songdo-year": [
      ["surprised", "공원 관리실에 오래된 금고가 있어! 비밀번호는 네 자리 숫자래."],
      ["happy", "그 금고엔 공원 개장식 날 사진이 들어 있지요. 비밀번호는 이 공원이 문을 연 해랍니다.", "@공원 관리인|2009년 · 센트럴파크|🌿"],
      ["normal", "▲▼로 숫자를 돌려 보자. 틀리면 더 옛날인지, 더 최근인지 알려 줄 거야."],
    ],
    "port-year": [
      ["surprised", "세관 창고에서 철컹거리는 금고를 찾았어!"],
      ["happy", "그 금고는 항구가 열리던 해를 기념해서 잠가 둔 거래! 나도 그해 처음 부두에서 일했어.", "dori"],
      ["normal", "돌이가 처음 부두에 나간 해, 인천 항구가 세계로 열린 해. 숫자를 맞춰 보자!"],
    ],
    "ganghwa-year": [
      ["worried", "진지 한쪽에 무거운 금고가 있어. 녹슨 자물쇠에 숫자 네 개…"],
      ["normal", "프랑스 배들이 몰려왔던 그해를 잊지 말자고 동료들과 잠가 둔 거다.", "@군사|1866년 · 정족산성|🛡️"],
      ["normal", "그해를 맞추면 강화도를 지킨 사람들의 이야기가 열릴 거야."],
    ],
    "yeongjong-year": [
      ["happy", "공항 관제실에 반짝이는 금고가 있어!"],
      ["happy", "첫 비행기가 뜨던 날의 기념품이 들어 있어요. 비밀번호는 공항이 문을 연 해예요!", "@공항 직원|2001년 · 인천국제공항|🛬"],
      ["normal", "바다를 메워 하늘길을 연 그해, 숫자를 돌려 보자."],
    ],
    "bupyeong-year": [
      ["normal", "캠프마켓 정문 옆에 작은 금고가 놓여 있어."],
      ["normal", "이 담장이 처음 열리던 해에 손주들과 묻어 둔 거란다. 그해를 기억하니?", "@할머니가 된 순이|2019년 · 캠프마켓 앞|👵"],
      ["worried", "순이 할머니가 80년 가까이 기다린 날이야. 꼭 열어 드리자."],
    ],
    // 송도 새 랜드마크 (2026-12-03)
    "neung-envoy": [
      ["surprised", "등불이 아주 먼 옛날을 가리켜! 문학산에 갔을 때처럼 가슴이 두근거려."],
      ["normal", "해가 뜨기 전 나루터야. 큰 돛을 단 배 앞에서 비단옷 입은 사람들이 하늘을 살펴."],
      ["normal", "쉿, 곧 배가 떠나요. 사신 어른들이 바람이 바뀌기만 기다리고 계세요. 바다 건너 아주 먼 나라까지 간대요!", "@나루 소년|372년 무렵 · 한나루|⛵"],
      ["surprised", "저렇게 넓은 바다를 건너간다고? 무섭지 않을까?"],
      ["normal", "어른들 사정은 잘 몰라요. 그래도 아버지는 이 바닷길이 꼭 필요하대요.", "@나루 소년|372년 무렵 · 한나루|⛵"],
      ["happy", "우리 아버지는 이 나루에서 배를 고쳐요. 나도 크면 저 배를 타고 바다 건너 세상을 보고 싶어요.", "@나루 소년|372년 무렵 · 한나루|⛵"],
      ["surprised", "미추홀 사람들이 바다 건너 세상과 만나던 나루라니… {name}, 이 나루의 이야기를 찾아보자."],
    ],
    "park-sea": [
      ["normal", "오늘의 송도 센트럴파크야. 빌딩 숲 사이로 짭조름한 물길이 길게 흘러."],
      ["happy", "어서 타세요! 이 배로 공원 한 바퀴 돌면 송도가 다 보여요.", "@수상택시 선장|오늘 · 센트럴파크|🚤"],
      ["normal", "물이 짭짤하죠? 진짜 바닷물이거든요. 바다를 메운 땅에 바다를 다시 들여놓은 셈이죠.", "@수상택시 선장|오늘 · 센트럴파크|🚤"],
      ["surprised", "그런데 이름이 센트럴파크? 어디서 들어 본 것 같은데… 다른 나라에도 있지 않아?"],
      ["normal", "허허, 눈치가 빠르네. 이 공원이 언제 문을 열었는지, 물길은 얼마나 긴지도 맞혀 봐요.", "@수상택시 선장|오늘 · 센트럴파크|🚤"],
      ["happy", "할머니가 조개를 캐던 바다가 공원 안으로 들어왔구나! {name}, 이 공원의 처음을 알아보자."],
    ],
    "citymuseum-floors": [
      ["normal", "인천도시역사관이야. 커다란 인천 모형이 바닥에 쫙 펼쳐져 있어!"],
      ["surprised", "조명이 하나씩 켜질 때마다 동네들이 반짝반짝 깨어나. 꼭 내 등불이 켜지는 것 같아."],
      ["normal", "어서 와요. 1층, 2층, 3층을 오르면서 인천의 어제와 오늘을 차례로 만날 수 있어요.", "@해설사|오늘 · 인천도시역사관|🗺️"],
      ["normal", "3층에는 바다 위에 새로 생긴 도시들 모형이 있어요. 세 도시를 묶어 부르는 이름, 알아요?", "@해설사|오늘 · 인천도시역사관|🗺️"],
      ["happy", "저 아이 좀 봐. '여기가 우리 학교야!' 하고 모형을 콕 짚었어."],
      ["happy", "개항장, 강화, 영종, 부평… 인천 곳곳의 시간이 다 모여 있어! {name}, 천천히 둘러보자."],
    ],
    // 지역 미션 만남 장면 (2026-12-03 추가)
    "songdo-bridge": [
      ["surprised", "2009년, 바다 한가운데야! 높은 기둥에서 하얀 줄들이 하프 줄처럼 쭉쭉 뻗어 내려와."],
      ["normal", "난간 꼭 잡아요! 이 다리가 열리면 배를 기다리지 않고 차로 바다를 건너게 된답니다.", "@현장 기술자|2009년 · 인천대교|👷"],
      ["happy", "{name}, 이 긴 다리의 비밀부터 알아보자! 송도 이야기는 여기서 시작이야."],
    ],
    "songdo-water": [
      ["normal", "2009년, 막 문을 연 공원이야. 빌딩 사이로 긴 물길이 반짝반짝 흘러."],
      ["happy", "물이 너무 맑아서 손가락으로 살짝 찍어 맛봤어. 어디 보자… 쪽!"],
      ["surprised", "퉤퉤! 짭조름해! 이 물, 맛이 좀 이상한데?"],
      ["happy", "허허, 물맛을 본 손님은 처음이네. 이 물은 아주 먼 길을 따라 여기까지 왔단다.", "@공원 관리인|2009년 · 센트럴파크|🌿"],
      ["normal", "공원 문 여는 날이라 밤새 물길을 살폈지. 이 물이 어디서 왔는지 맞혀 보겠니?", "@공원 관리인|2009년 · 센트럴파크|🌿"],
      ["normal", "짠맛 나는 물이라… {name}, 이 물의 고향을 찾아보자."],
    ],
    "port-rail": [
      ["surprised", "1899년이야! 땅이 부르르 떨려. 저기 검은 연기 좀 봐!"],
      ["worried", "아이고, 저 쇳덩이가 소리를 지르네! 가까이 가지 마라, 잡아먹힐라.", "@할아버지|1899년 · 제물포|👴"],
      ["happy", "할아버지, 저건 사람을 태우고 달리는 거래요! 말도 소도 없이 혼자서요!", "dori"],
      ["worried", "혼자 달린다고? 허허, 세상이 어찌 되려는지. 저 쇳길이 어디까지 이어진다더냐?", "@할아버지|1899년 · 제물포|👴"],
      ["happy", "엄청 먼 데까지래요! 나도 언젠가 꼭 타 볼 거예요.", "dori"],
      ["happy", "돌이 눈이 반짝반짝해. {name}, 저게 무엇이고 어디로 가는지 같이 알아보자."],
    ],
    "port-park": [
      ["normal", "1888년, 항구가 내려다보이는 언덕이야. 이 말 저 말이 한꺼번에 들려."],
      ["normal", "어서 오너라. 나무를 심고 길을 내는 중이란다. 이런 정원은 이 나라에 처음이지.", "@정원사|1888년 · 응봉산|🌳"],
      ["surprised", "꽃밭 사이로 산책길이 빙글빙글 돌아요. 누구 집 마당이에요?"],
      ["normal", "누구 한 사람의 마당이 아니란다. 다 지으면 누구나 거닐 수 있지. 이름은 머지않아 붙을 게다.", "@정원사|1888년 · 응봉산|🌳"],
      ["happy", "아저씨, 여기 올라오면 우리 부두가 손바닥만 하게 보여요! 배도 다 보여!", "dori"],
      ["happy", "돌이도 따라왔네. {name}, 이 공원의 이름과 이야기를 알아보자."],
    ],
    "ganghwa-altar": [
      ["surprised", "구름 위야! 산꼭대기에 돌로 쌓은 단이 있어."],
      ["normal", "숨이 차지? 여기가 강화에서 가장 높은 산 꼭대기란다. 바다가 다 내려다보이지.", "@산지기|오늘 · 마니산|⛰️"],
      ["normal", "하늘과 가장 가까운 곳에서 나라가 평안하길 빌었다고 전해 온단다.", "@산지기|오늘 · 마니산|⛰️"],
      ["normal", "그리고 해마다 이 제단에서 불을 붙이는 날도 있지.", "@산지기|오늘 · 마니산|⛰️"],
      ["surprised", "불을? 내 등불이 귀를 쫑긋 세웠어!"],
      ["normal", "아주 오래된 이야기가 숨 쉬는 곳이야. {name}, 조심조심 다가가 보자."],
    ],
    "ganghwa-books": [
      ["worried", "1866년, 강화의 한 서고야. 밖이 소란스러워…"],
      ["normal", "선반마다 비단으로 싼 책이 가득해. 먹 냄새, 종이 냄새가 은은하게 나."],
      ["worried", "손님들, 여기 있으면 위험하다! 바다 건너 낯선 배들이 몰려왔어.", "@책지기|1866년 · 외규장각|📜"],
      ["worried", "여기 있는 책은 한 권 한 권이 다시는 만들 수 없는 것들이란다. 절대 잃어버리면 안 돼!", "@책지기|1866년 · 외규장각|📜"],
      ["worried", "책지기 아저씨가 책 상자를 끌어안았어. 팔이 떨리는데도 놓지 않아."],
      ["worried", "등불이 떨려. 무슨 일이 일어나려나 봐. {name}, 이 책들이 어떻게 되었는지 알아보자."],
    ],
    "yj-island": [
      ["normal", "1990년대, 두 섬 사이 바다야. 바다 한가운데로 커다란 둑이 길게 놓이고 있어."],
      ["surprised", "저기 안전모 쓴 아저씨가 손짓해. 무슨 공사인지 물어보자!"],
      ["normal", "바닷물을 막고 흙을 채우면 두 섬 사이에 넓은 땅이 생기지. 거기에 아주 큰 걸 지을 거야.", "@공사 감독|1990년대 · 영종도|🚧"],
      ["normal", "섬 사람들도 뭐가 생기는지 궁금해서 날마다 구경을 나온단다.", "@공사 감독|1990년대 · 영종도|🚧"],
      ["worried", "바다가 땅이 된다니… 여기 살던 조개랑 게들은 어디로 이사 갈까?"],
      ["happy", "아주 큰 거라니, 뭘까? {name}, 이 새 땅의 정체를 알아보자."],
    ],
    "yj-open": [
      ["normal", "새 공항이 문을 여는 날 새벽이야. 줄지어 켜진 불빛이 바닥에 길을 그리고 있어."],
      ["happy", "첫 손님이 곧 하늘에서 내려온대요! 이 순간을 보려고 밤새 한숨도 못 잤어요.", "@공항 직원|2001년 · 인천국제공항|🛬"],
      ["surprised", "하늘에서 내려온다고요? 아, 저 멀리 구름 사이로 반짝이는 점이 보여!"],
      ["normal", "바다를 메운 땅이 진짜 공항이 되는 날이에요. 몇 년 동안 일한 사람들이 다 나와 있어요.", "@공항 직원|2001년 · 인천국제공항|🛬"],
      ["normal", "둑을 쌓던 감독 아저씨도 어디선가 이 하늘을 보고 계실까?"],
      ["happy", "하늘 문이 열리는 날이야! {name}, 숨죽이고 지켜보자."],
    ],
    "bp-plain": [
      ["normal", "1899년 가을의 부평이야. 누렇게 익은 벼가 바람에 출렁출렁 물결쳐."],
      ["surprised", "저기 봐! 논 한가운데로 쇠로 된 길이 반듯하게 놓였어."],
      ["happy", "오늘 쇠 수레가 처음 지나간대요! 우리 아버지는 소가 놀라 날뛸까 봐 걱정이에요.", "@농부 아이|1899년 · 부평|🌾"],
      ["normal", "쇠 수레? 아, 기차를 말하는구나. 너는 무섭지 않아?"],
      ["happy", "무섭긴요, 가슴이 두근두근해요! 저 길 끝이 바다 쪽 인천까지 이어진대요.", "@농부 아이|1899년 · 부평|🌾"],
      ["worried", "멀리서 검은 연기가 피어올라. 이 쇠길이 부평을 어떻게 바꿔 놓을까?"],
      ["normal", "{name}, 부평의 맨 처음 모습부터 차근차근 알아보자."],
    ],
    "bp-return": [
      ["happy", "오늘의 부평이야. 그 높던 담장에 커다란 문이 활짝 열려 있어!"],
      ["surprised", "잔디밭에서 아이들이 공을 차네. 대문 앞에 걸려 있던 순이 어머니의 등이 생각나."],
      ["normal", "허허, 꼬마 손님들이구먼. 나는 평생 이 담장을 끼고 살았단다.", "@동네 할아버지|오늘 · 부평|🧓"],
      ["normal", "어릴 땐 까치발로 담장 너머를 넘겨다보곤 했지. 안은 통 보이지 않았어.", "@동네 할아버지|오늘 · 부평|🧓"],
      ["worried", "광복이 되면 담장이 금방 사라질 줄 알았는데… 그렇지 않았나 봐요?"],
      ["normal", "그렇단다. 안에 있는 사람만 바뀌었을 뿐, 문은 오래오래 닫혀 있었지.", "@동네 할아버지|오늘 · 부평|🧓"],
      ["normal", "{name}, 광복 뒤 이 땅에 무엇이 들어섰는지 알아보자."],
    ],
    // 랜드마크마다 첫 미션 앞에 나오는 만남 장면 (2026-12-03 추가). "@이름|때와 곳|아이콘" = 그 시대 사람
    "gtower-ifez": [
      ["normal", "2003년이야. 여기는 아직 바다를 메우는 중인 빈 땅이지. 덤프트럭이 쉬지 않고 흙을 붓고 있어."],
      ["surprised", "저기 천막 아래에 사람들이 큰 지도를 펼쳐 놓았어. 가 보자!"],
      ["normal", "어이쿠, 꼬마 손님들이네. 송도, 영종, 청라. 이 세 곳을 묶어서 세계와 일하는 도시로 만들 거란다.", "@공무원|2003년 · 송도|🗺️"],
      ["normal", "우리나라에서 처음 해 보는 일이라 다들 반신반의해. 바다 위에 도시라니, 꿈같은 소리라고들 하지.", "@공무원|2003년 · 송도|🗺️"],
      ["worried", "꿈같은 소리… 아까 갯벌 할머니 말이 떠올라. 이 땅은 원래 뻘이었잖아."],
      ["happy", "{name}, 그 꿈이 정말 이루어졌는지 알아보자."],
    ],
    "tribowl-symbols": [
      ["normal", "2010년 무렵, 잔잔한 물 위야. 둥글둥글한 건물이 나란히 떠 있어."],
      ["surprised", "물에 비친 모습까지 세면 두 배로 보여! 저게 정말 건물이라고?"],
      ["happy", "그렇단다. 이름이 좀 어렵지? 트라이볼. 영어 낱말 두 개를 붙여 만든 이름이야.", "@해설사|2010년 무렵 · 트라이볼|🎨"],
      ["normal", "모양에도, 개수에도 다 뜻이 담겨 있지. 하나하나 무엇을 품고 있는지 맞혀 보겠니?", "@해설사|2010년 무렵 · 트라이볼|🎨"],
      ["normal", "물 위에 나란히 앉은 모습이 꼭 사이좋은 이웃 같아."],
      ["happy", "좋아, 이 건물 속 비밀을 하나씩 열어 보자, {name}!"],
    ],
    "posco-height": [
      ["surprised", "2014년이야. 와… 고개를 끝까지 젖혀도 꼭대기가 안 보여."],
      ["normal", "유리로 뒤덮인 탑이 햇빛을 받아 번쩍번쩍해. 눈이 부셔서 실눈을 떴어."],
      ["normal", "얼마나 높을 것 같니? 맞히면 엘리베이터 대신 미추가 태워다 준대.", "@구경꾼|2014년 · 송도|🏙️"],
      ["worried", "그런 약속 한 적 없는데…! 나도 꼭대기까지 날아가 보다가 지쳐서 내려왔다고."],
      ["happy", "하하, 농담이야. 내가 어릴 땐 이 근처가 다 물이었는데, 이런 탑을 보게 될 줄이야.", "@구경꾼|2014년 · 송도|🏙️"],
      ["normal", "G타워보다 훨씬 높아 보여. {name}, 이 탑의 높이부터 알아보자."],
    ],
    "museum-pages": [
      ["normal", "2010년대, 어느 설계 사무실이야. 책상마다 그림과 모형이 잔뜩 쌓여 있어."],
      ["surprised", "어? 이 모형은 건물이 아니라 꼭 무언가를 펼쳐 놓은 것 같아. 뭘까?"],
      ["normal", "세상의 글자를 모으는 박물관을 짓는 중이에요. 글자를 담는 집이니까 모양도 남달라야죠.", "@설계자|2010년대 · 설계 사무실|📐"],
      ["normal", "글자는 늘 어딘가에 쓰여야 살아남아요. 그 '어딘가'를 닮은 건물을 짓고 싶어요.", "@설계자|2010년대 · 설계 사무실|📐"],
      ["normal", "건물 이름도 벌써 정했답니다. '페이지스'. 영어 낱말이에요.", "@설계자|2010년대 · 설계 사무실|📐"],
      ["happy", "세상의 글자를 모은 집이라니! {name}, 이 건물이 무엇을 닮았는지 찾아보자."],
    ],
    "art-hands": [
      ["normal", "2018년 11월, 바닷가 새 공연장의 첫 공연 날이야. 객석이 꽉 찼어."],
      ["normal", "쉿, 곧 시작해요. 이 홀은 소리를 위해 지은 곳이라 작은 숨소리도 들린답니다.", "@안내원|2018년 · 아트센터인천|🎻"],
      ["surprised", "무대 위 한 사람이 두 손을 천천히 들어 올렸어. 객석 전체가 숨을 꾹 참아."],
      ["normal", "공연 끝나고 나가실 때 건물 바깥 모양도 잘 봐 두세요. 무언가를 닮았거든요.", "@안내원|2018년 · 아트센터인천|🎻"],
      ["worried", "저 손 모양… 어디서 봤더라? 분명 아까 들어올 때 본 것 같은데."],
      ["happy", "{name}, 이 공연장에 숨은 비밀을 알아보자!"],
    ],
    "flat-ramsar": [
      ["normal", "오늘의 송도 갯벌이야. 빌딩 숲 끝에 아직 갯벌이 넓게 남아 있어."],
      ["surprised", "썰물이 빠지니까 땅이 반짝반짝해! 게들이 구멍 사이로 바쁘게 들락날락해."],
      ["normal", "쉿, 조금만 조용히요. 여기는 세계가 함께 지키기로 약속한 습지예요.", "@탐조 선생님|오늘 · 송도 갯벌|🔭"],
      ["normal", "이 쌍안경으로 저 끝을 보세요. 여기를 쉼터 삼는 손님들이 아주 많답니다.", "@탐조 선생님|오늘 · 송도 갯벌|🔭"],
      ["worried", "복례 할머니가 걷던 뻘이 이만큼은 남았구나. 할머니도 이걸 보시면 좋을 텐데."],
      ["happy", "{name}, 이곳이 왜 소중한지, 어떤 약속을 받았는지 알아보자."],
    ],
    "munhak-michu": [
      ["surprised", "등불이 아주 아주 먼 옛날을 가리켜. 이렇게 멀리 온 건 처음이야!"],
      ["normal", "바다를 건너온 사람들이 산 위로 올라가고 있어. 다들 지쳤지만 눈빛이 반짝여."],
      ["normal", "바다와 들이 한눈에 보이는구나. 여기라면 사람들이 배불리 살 수 있겠다.", "@젊은 지도자|아주 먼 옛날 · 문학산|⛰️"],
      ["happy", "이 산 아래에 우리 나라를 세우자. 바닷길로 누구든 찾아올 수 있는 나라를!", "@젊은 지도자|아주 먼 옛날 · 문학산|⛰️"],
      ["surprised", "나라 이름을 뭐라고 하려나? 등불이 이상하게 떨려… 왠지 아주 익숙한 이름일 것 같아."],
      ["happy", "{name}, 인천에서 가장 오래된 이야기를 찾아보자!"],
    ],
    "club-social": [
      ["normal", "1901년, 언덕 위 하얀 건물이야. 안에서 피아노 소리와 웃음소리가 새어 나와."],
      ["happy", "어, 또 만났네! 나 오늘 저 건물에 편지 심부름 왔어.", "dori"],
      ["normal", "돌이야, 저 문패에 쓰인 한자 세 글자는 뭐라고 읽어?"],
      ["worried", "나도 한자는 몰라. 다들 '구락부'라고 부르던데, 무슨 뜻인지는 아무도 안 알려 줘.", "dori"],
      ["normal", "안에 들어가 본 적은 없어. 문 앞에서 편지를 건네면 '땡큐!' 하고 받아 가.", "dori"],
      ["normal", "돌이가 문을 살짝 열어 줬어. {name}, 이곳이 어떤 곳이었는지 들여다보자."],
    ],
    "jajang-origin": [
      ["normal", "1900년대 초, 부두 너머 골목이야. 어디선가 고소한 냄새가 솔솔 풍겨."],
      ["normal", "어서 와, 어서 와! 부두 일 끝나면 다들 배가 고파서 우리 가게로 와.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["normal", "갓 뽑은 국수에 볶은 장을 듬뿍 얹어 주면, 쓱쓱 비벼서 금방 한 그릇 뚝딱이지.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["surprised", "장이 까맣게 반짝여요! 아저씨, 이 음식 이름이 뭐예요?"],
      ["happy", "하하, 맛보면 알게 될 거야. 백 년 뒤 아이들도 이 맛을 알까 모르겠네.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["happy", "{name}, 이 한 그릇에 담긴 역사를 따라가 보자."],
    ],
    "dapdong-brick": [
      ["normal", "1897년, 답동 언덕이야. 막 다 지은 성당 앞이 시끌벅적해."],
      ["normal", "이거 한 장 한 장을 우리가 다 날랐지. 어깨가 빠지는 줄 알았다니까.", "@일꾼|1897년 · 답동|🧱"],
      ["surprised", "벽을 톡톡 두드려 보니 엄청 단단해! 햇빛을 받아 따뜻한 색으로 빛나."],
      ["normal", "저 위 탑들 좀 보렴. 배를 타고 들어와도 저 탑부터 보인단다.", "@일꾼|1897년 · 답동|🧱"],
      ["happy", "아저씨, 저 위에 종도 달아요?", "dori"],
      ["normal", "그럼! 종소리가 항구까지 퍼질 거다.", "@일꾼|1897년 · 답동|🧱"],
      ["happy", "{name}, 이 성당을 무엇으로 어떻게 지었는지 알아보자."],
    ],
    "museum-bank": [
      ["normal", "1899년, 돌로 지은 새 건물이야. 지붕 가운데에 둥근 돔이 얹혀 있어."],
      ["normal", "사람들이 묵직한 자루를 들고 줄을 섰어. 안에서 주판알 튕기는 소리가 따다닥 들려."],
      ["worried", "세상 참 빨리 바뀌어. 요즘은 장사를 하려면 여기를 꼭 거쳐야 한다니까.", "@상인|1899년 · 개항장|💰"],
      ["normal", "아저씨, 자루에 든 게 뭐예요? 쌀이에요?"],
      ["normal", "그건 비밀이란다. 그래도 여기 들렀다 가야 마음이 놓이지.", "@상인|1899년 · 개항장|💰"],
      ["happy", "{name}, 이 돌집이 무엇을 하던 곳인지 알아보자."],
    ],
    "hongye-rainbow": [
      ["normal", "백여 년 전, 응봉산 고갯길이야. 정 소리가 쩌렁쩌렁 울려."],
      ["normal", "이 고개를 빙 돌아가려면 한참 걸리거든. 이제 곧 이리로 곧장 지나다닐 수 있을 거다.", "@석공|1908년 · 응봉산|⛏️"],
      ["surprised", "깎아 낸 언덕 사이로 둥근 문이 막 모습을 드러냈어!"],
      ["normal", "가운데가 둥글게 솟았지? 저 모양을 따서 이름을 지었단다. 무슨 모양 같으냐?", "@석공|1908년 · 응봉산|⛏️"],
      ["happy", "음… 반달? 아니면 활?"],
      ["happy", "허허, 답은 너희가 찾아보거라. 이 문을 지나면 언덕 반대편이 금방이란다.", "@석공|1908년 · 응봉산|⛏️"],
      ["happy", "{name}, 이 문의 이름과 생김새를 알아보자."],
    ],
    "statue-landing": [
      ["worried", "깜깜한 새벽 바다야. 수많은 배가 숨을 죽이고 모여들어."],
      ["worried", "이 바다는 물이 빠지면 갯벌이 드러나. 큰 배가 들어오기 아주 어려운 곳이야."],
      ["surprised", "저 멀리 팔미도 등대가 깜빡여. 꺼져 있던 불이 다시 켜졌어!"],
      ["normal", "(바람에 실려 온 목소리) 오늘 밤 누군가 불을 밝히러 온다더니… 길을 잃지 말게, 다들.", "keeper"],
      ["surprised", "팔미도 아저씨 목소리야! 저 불빛을 따라 배들이 한 줄로 움직이기 시작했어."],
      ["normal", "{name}, 이날 이 바다에서 무슨 일이 있었는지 차분히 알아보자."],
    ],
    "dstation-name": [
      ["normal", "작은 기차역이야. 기차가 멈추자 보따리를 든 사람들이 우르르 내려."],
      ["happy", "{name}! 또 만났네! 나 오늘 이 역에서 짐 나르는 심부름 왔어.", "dori"],
      ["normal", "다들 여기서 내리는 거 봐. 고개 하나만 넘으면 바로 장터거든!", "dori"],
      ["surprised", "돌이야, 여기는 우리가 기차 구경하던 그 역이랑 다른 역이야?"],
      ["happy", "응! 그 역에서 한 정거장만 오면 여기야. 이름은… 저 고개 이름을 따서 붙였대.", "dori"],
      ["normal", "지금은 이 역을 다른 이름으로 부른대. {name}, 이 역의 옛 이름과 지금 이름을 찾아보자."],
    ],
    "naedong-first": [
      ["normal", "1890년, 항구가 한눈에 내려다보이는 언덕이야."],
      ["normal", "낯선 옷을 입은 사람들이 언덕에 자리를 고르고 있어."],
      ["normal", "여기에 작은 성당을 세우려 합니다. 옆에는 아픈 사람을 보살필 곳도 열 거고요.", "@선교사|1890년 · 인천 언덕|⛪"],
      ["happy", "선교사님, 저도 도와 드릴까요? 짐 나르는 건 제가 부두에서 제일 잘해요!", "dori"],
      ["normal", "고맙구나. 종을 달면 그 소리가 네가 일하는 부두까지 들릴 거란다.", "@선교사|1890년 · 인천 언덕|⛪"],
      ["happy", "{name}, 이 언덕 성당의 이야기를 알아보자."],
    ],
    "hwadojin-fort": [
      ["worried", "등불을 개항장보다 조금 더 옛날로 돌렸어. 갓 지은 진지 마당에서 군사들이 대포를 닦고 있어."],
      ["normal", "어이, 거기 아이들! 진지 앞은 함부로 서성이면 안 된다. 노 저어 가던 나도 혼났거든.", "@늙은 뱃사공|1880년 · 제물포 부두|🛶"],
      ["surprised", "할아버지, 군사 아저씨들이 왜 저렇게 바다만 노려봐요?"],
      ["worried", "요즘 검은 연기를 뿜는 낯선 배가 자꾸 나타나거든. 저 배들이 어디로 가려는지 다들 걱정이지.", "@늙은 뱃사공|1880년 · 제물포 부두|🛶"],
      ["normal", "할아버지 배 뱃머리에 작은 등이 흔들려. …왠지 자꾸 눈이 가."],
      ["normal", "{name}, 이 진지가 왜 여기 생겼는지 알아보자."],
    ],
    "baedari-books": [
      ["normal", "1960년대, 좁은 골목이야. 가게마다 책이 천장까지 쌓여 있어."],
      ["normal", "종이 냄새가 골목에 가득해. 표지가 닳은 책들이 빼곡히 꽂혀 있어."],
      ["normal", "학생, 그 책 찾았니? 아까부터 한참 들여다보더니.", "@책방 주인|1960년대 · 배다리|📚"],
      ["worried", "저 아니에요, 저기 교복 입은 형이요. 지갑을 몇 번이나 열었다 닫았다 해요."],
      ["happy", "허허, 공부하려는 학생은 그냥 못 보내지. 저 형이 무슨 책을 사 가는지 보렴.", "@책방 주인|1960년대 · 배다리|📚"],
      ["happy", "{name}, 이 골목이 어떤 곳인지 알아보자."],
    ],
    "school-first": [
      ["normal", "새로 문을 연 학교 앞이야. 댕기 머리 아이들이 책보를 메고 줄지어 들어가."],
      ["normal", "우리 애가 오늘 처음 학교에 가요. 밤새 잠도 못 자고 책보를 쌌다 풀었다 했지 뭐예요.", "@학생 어머니|입학하던 날 · 인천|👩"],
      ["surprised", "교실 안에 까만 판이 걸려 있어! 하얀 글씨가 써져."],
      ["normal", "저걸 칠판이라고 한대요. 우리 어릴 적엔 상상도 못 했지요.", "@학생 어머니|입학하던 날 · 인천|👩"],
      ["worried", "어머니, 걱정되세요?"],
      ["happy", "걱정보다 기대가 커요. 글을 배우면 우리 애는 나보다 넓은 세상을 볼 테니까요.", "@학생 어머니|입학하던 날 · 인천|👩"],
      ["happy", "{name}, 이 학교의 처음 모습을 알아보자."],
    ],
    "moon-village": [
      ["normal", "1960년대, 끝도 없이 이어진 골목 계단이야. 작은 집들이 어깨를 맞대고 있어."],
      ["normal", "헉헉… 비켜 주세요! 물 흘리면 안 돼요.", "@물지게 아이|1960년대 · 수도국산|🪣"],
      ["surprised", "양쪽 어깨에 물통을 매달았어! 무겁지 않아?"],
      ["normal", "물 한 지게면 우리 식구가 하루를 써요. 물 길으러 저 아래까지 내려갔다 와요.", "@물지게 아이|1960년대 · 수도국산|🪣"],
      ["happy", "그래도 이웃끼리 다 아는 사이라 외롭진 않아요. 옆집 아주머니가 가끔 고구마도 줘요.", "@물지게 아이|1960년대 · 수도국산|🪣"],
      ["worried", "힘들었지만 서로 기대어 살던 동네구나. {name}, 이 동네의 기억을 모아 보자."],
    ],
    "paeru-gate": [
      ["surprised", "오늘의 인천역 앞이야. 길 건너에 붉은 기둥과 금빛 지붕의 문이 있어!"],
      ["normal", "문 너머 골목에서 고소한 냄새가 흘러나와. 빨간 등도 줄줄이 걸려 있어."],
      ["normal", "저기요, 공항에서 바로 왔는데 저 문 너머가 그렇게 유명하다면서요? 문 위 글자는 뭐라고 쓴 거예요?", "@여행자|오늘 · 인천역 앞|✈️"],
      ["worried", "음… 한자라서 저도 바로는 못 읽겠어요."],
      ["happy", "그럼 같이 알아봐요! 사진부터 한 장 찍고요. 문이 정말 멋지네.", "@여행자|오늘 · 인천역 앞|✈️"],
      ["happy", "{name}, 이 문의 이름과 뜻, 그리고 문 너머 동네를 알아보자."],
    ],
    "station-first": [
      ["surprised", "1899년 9월 18일! 저기 검은 기관차가 흰 김을 뿜으며 들어와!"],
      ["normal", "사람들이 귀를 막으면서도 눈을 못 떼. 오늘은 큰 잔치가 열리는 날이래."],
      ["surprised", "우와아! 쇠로 만든 말이 진짜 달려! 저거 타면 한양까지 금방이래!", "dori"],
      ["normal", "돌이야, 넌 저거 타 봤어?"],
      ["happy", "아직! 그래서 심부름값을 꼬박꼬박 모으고 있어. 언젠가 꼭 표를 살 거야!", "dori"],
      ["happy", "돌이 눈이 반짝반짝해. {name}, 이날이 왜 특별한지 알아보자."],
    ],
    "wolmi-view": [
      ["normal", "오늘의 바닷가 산꼭대기야. 유리 벽 너머로 바다가 반짝여."],
      ["surprised", "노을 좀 봐, {name}. 항구가 온통 주황빛이야!"],
      ["normal", "저기 크레인이 배에서 짐을 내리고, 저 멀리 다리가 섬과 육지를 이어요. 인천이 다 보이죠?", "@전망대 안내원|오늘 · 월미전망대|🔭"],
      ["happy", "저기 언덕 위 동네가 개항장이에요? 우리가 다녀온 곳도 보여요!"],
      ["normal", "그럼요. 여기 서면 이 도시가 걸어온 길이 보인답니다. 그런데 이 산, 얼마나 높은지 아세요?", "@전망대 안내원|오늘 · 월미전망대|🔭"],
      ["happy", "{name}, 여기가 어떤 곳인지, 얼마나 높은지 알아보자."],
    ],
    "dolmen-tomb": [
      ["surprised", "약 3천 년 전이야! 온 마을 사람들이 통나무 위로 커다란 돌을 끌고 있어."],
      ["normal", "영차! 영차! 거기 꼬마들, 구경만 하지 말고 줄 좀 같이 잡아 주렴.", "@마을 사람|청동기 시대 · 강화|🪨"],
      ["surprised", "다 같이 당기니까 돌이 아주 조금씩 움직여. 땀이 비 오듯 쏟아져!"],
      ["normal", "통나무를 앞으로 옮겨 깔고, 또 당기고. 해 지기 전에 저 받침돌 위에 올려야 한단다.", "@마을 사람|청동기 시대 · 강화|🪨"],
      ["worried", "혼자서는 꿈쩍도 안 할 돌이야. 왜 이렇게까지 해서 옮기는 걸까?"],
      ["happy", "이렇게 큰 돌을 사람 힘으로! {name}, 이 돌이 무엇인지 알아보자."],
    ],
    "fort-battle": [
      ["worried", "1871년, 광성보야. 해협에 커다란 군함이 나타났어."],
      ["surprised", "성벽 위에 커다란 깃발이 펄럭여. 군사들이 그 아래로 모여들고 있어."],
      ["worried", "꼬마들이 여긴 어쩐 일이냐. 어서 마을 쪽으로 내려가거라.", "@군사|1871년 · 광성보|⚔️"],
      ["worried", "우리 뒤에는 마을과 가족이 있다. 물러설 수 없어.", "@군사|1871년 · 광성보|⚔️"],
      ["normal", "아저씨 손이 떨리는데, 목소리는 하나도 안 떨려."],
      ["worried", "아란이가 비추던 그 물길 위에서 또 싸움이 벌어지네… {name}, 이날을 기억해 두자."],
    ],
    "temple-fortress": [
      ["worried", "1866년 가을, 산성 안이야. 산 아래로 낯선 군복의 군대가 올라와."],
      ["worried", "아까 서고에서 책지기 아저씨가 떨던 바로 그해야. 섬 곳곳이 들썩이고 있어."],
      ["normal", "쉿, 몸을 낮춰라. 가까이 올 때까지 기다리라는 명이 있었다.", "@군사|1866년 · 정족산성|🛡️"],
      ["worried", "우리 무기는 보잘것없지만, 이 산길은 우리가 더 잘 알지.", "@군사|1866년 · 정족산성|🛡️"],
      ["normal", "성 안에는 오래된 건물이 있고, 나라의 귀한 기록도 지키고 있다. 여기를 내줄 순 없어.", "@군사|1866년 · 정족산성|🛡️"],
      ["surprised", "단풍잎 사이로 처마 끝이 살짝 보여. 바람에 풍경 소리가 딸랑거려."],
      ["normal", "{name}, 이 산성과 그 안에 숨은 곳의 이야기를 찾아보자."],
    ],
    "choji-fort": [
      ["worried", "1871년, 강화 해협이야. 검은 연기를 뿜는 큰 배들이 좁은 바닷길로 들어와."],
      ["worried", "저렇게 큰 배는 처음 본다… 그래도 바닷길 입구는 우리가 지켜야 한다!", "@군사|1871년 · 초지진|💣"],
      ["normal", "이 좁은 물길을 내주면 저 배들이 어디까지 올라갈지 모른다.", "@군사|1871년 · 초지진|💣"],
      ["surprised", "군사들이 대포 곁으로 달려가. 돌성은 생각보다 작은데, 다들 눈빛이 단단해."],
      ["normal", "아란이 때는 물살이 성벽이었는데, 이번엔 이 작은 돌성이 맨 앞에 섰구나."],
      ["normal", "이 돌성은 몇 번이나 바다 건너 배를 맞섰대. {name}, 그 이야기를 따라가 보자."],
    ],
    "palace-capital": [
      ["normal", "1232년, 섬에 새 궁궐을 짓고 있어. 망치 소리가 산자락까지 울려."],
      ["surprised", "저기, 배에서 만난 아란이다! 나무를 나르는 어른들 사이를 뛰어다녀."],
      ["happy", "또 만났네! 임금님이 이 섬에서 나라를 지키신대. 우리 아버지 배가 사람들을 다 실어 날랐어!", "aran"],
      ["normal", "원래 살던 도읍은 바다 건너 멀리 있어. 다들 집이 그립지만, 여기서 버티기로 했대.", "aran"],
      ["worried", "얼마나 오래 있어야 할지는 아무도 몰라. 그래도 궁궐이 서니까 마음이 좀 놓여.", "aran"],
      ["normal", "나라의 도읍이 섬으로 옮겨 온 거야. {name}, 이 궁궐 터의 이야기를 알아보자."],
    ],
    "altar-shape": [
      ["surprised", "아주 먼 옛날의 산꼭대기야. 구름이 발아래 깔려 있어."],
      ["normal", "사람들이 무거운 짐을 등에 지고 줄지어 올라와. 숨이 턱에 닿았는데도 쉬지 않아."],
      ["normal", "하늘에 제사를 지내려면 하늘과 가장 가까운 곳이어야지. 그래서 여기까지 지고 오는 게다.", "@제관|아주 먼 옛날 · 마니산|🔥"],
      ["normal", "아래와 위를 같은 모양으로 쌓지 않는단다. 모양 하나하나에 뜻을 담았지.", "@제관|아주 먼 옛날 · 마니산|🔥"],
      ["normal", "아까 산지기 아저씨 말이 떠올라. 하늘과 가장 가까운 곳에서 빌었다고 했지."],
      ["happy", "모양에 뜻이 있대! {name}, 이 제단이 어떻게 생겼는지 알아보자."],
    ],
    "church-hanok": [
      ["normal", "강화읍 언덕 위야. 처음 듣는 종소리가 울려 퍼져."],
      ["surprised", "어? 지붕은 익숙한데 종소리가 낯설어! 갓 쓴 할아버지랑 서양 옷 입은 사람이 나란히 들어가."],
      ["normal", "어서 오너라. 여기는 함께 기도하는 성당이란다.", "@신자|1900년 · 강화성당|🔔"],
      ["normal", "서양에서 온 종교지만, 이 땅 사람들이 낯설지 않게 들어오도록 우리 식으로 지었지.", "@신자|1900년 · 강화성당|🔔"],
      ["surprised", "밖은 우리 동네 집 같은데, 안쪽엔 기둥이 길게 늘어서 있어. 둘이 섞여 있잖아!"],
      ["happy", "{name}, 이 특별한 건물을 살펴보자."],
    ],
    "gapgot-crossing": [
      ["normal", "1232년, 섬 쪽 나루야. 바다 건너편 뭍이 손에 잡힐 듯 가까워."],
      ["surprised", "또 아란이를 만났어! 오늘은 등을 허리에 차고 뱃줄을 감고 있어."],
      ["happy", "여기가 바로 내가 등불로 물길을 비추던 나루야. 바다가 좁지? 그래도 함부로는 못 건너.", "aran"],
      ["normal", "물때가 바뀌면 물살이 휘몰아쳐. 아버지는 그걸 다 외우고 계셔.", "aran"],
      ["worried", "저것 봐. 건너편에 말 탄 군대가 멈춰 섰어. 한참을 서성이기만 해.", "aran"],
      ["happy", "걱정 마. 저쪽에선 이 물살을 못 건너와. 물살이 우리 편이야!", "aran"],
      ["normal", "{name}, 이 바닷가가 어떤 곳이었는지 알아보자."],
    ],
    "bridge-length": [
      ["surprised", "2009년, 문을 열기 앞둔 큰 다리 위야. 앞을 봐도 뒤를 봐도 끝이 안 보여!"],
      ["normal", "어서 와요. 송도에서 공항이 있는 섬까지 단숨에 건너가는 다리예요.", "@다리 기술자|2009년 · 인천대교|🌉"],
      ["surprised", "난간 아래로 파도가 철썩여. 짭조름한 바람이 머리카락을 마구 흩날려."],
      ["normal", "이 길이 열리면 섬과 뭍 사이가 아주 가까워져요. 여기서 보는 노을도 정말 멋지답니다.", "@다리 기술자|2009년 · 인천대교|🌉"],
      ["worried", "끝에서 끝까지 날아 보려다가 그만 지쳤어… 헉헉, 도대체 얼마나 긴 거야?"],
      ["happy", "{name}, 이 다리가 얼마나 긴지 같이 알아보자."],
    ],
    "icn-hub": [
      ["normal", "오늘의 공항이야. 커다란 전광판에 세계 도시 이름이 쉴 새 없이 바뀌어."],
      ["surprised", "가방 끄는 소리, 여러 나라 말소리… 사람들이 사방으로 바쁘게 오가!"],
      ["happy", "저는 다른 나라로 가다가 여기서 갈아타요. 이 공항은 세계로 가는 길이 모이는 곳이에요!", "@여행자|오늘 · 인천국제공항|✈️"],
      ["normal", "갈아타기 전까지 시간이 남아서 구경하는 중이에요. 여기 처음 와 보는 거죠?", "@여행자|오늘 · 인천국제공항|✈️"],
      ["normal", "네! 팔미도 아저씨가 바닷길을 밝혔다면, 여기는 하늘길을 잇는 곳이네요."],
      ["happy", "{name}, 이 공항이 어떻게 세계로 가는 문이 됐는지 같이 알아보자."],
    ],
    "yjbridge-first": [
      ["normal", "섬 선착장이야. 오늘은 사람들이 시간표 대신 저 멀리 바다 쪽을 보고 있어."],
      ["happy", "얘들아, 오늘 드디어 다리가 열린단다! 이제 시간 놓쳐서 발 동동 구를 일이 없겠어.", "@섬 주민|2000년 · 영종도|⛴️"],
      ["surprised", "다리가 열리면 뭐가 제일 하고 싶으세요?"],
      ["happy", "뭍에 사는 손주들 얼굴 보러 마음 편히 다녀와야지. 이제 시간표 안 봐도 되잖니.", "@섬 주민|2000년 · 영종도|⛴️"],
      ["normal", "섬과 뭍이 처음으로 이어지는 날이야. 저 멀리 첫 차들이 줄지어 오고 있어!"],
      ["happy", "{name}, 이 다리의 이름과 사연을 알아보자."],
    ],
    "palmido-first": [
      ["normal", "몇 달이 지나 초여름이 된 그 섬이야. 아저씨가 등을 들고 탑 계단을 오르고 있어."],
      ["happy", "자네들 또 왔는가! 오늘이 바로 그날이야. 이 탑에 처음 불을 켜는 날이지.", "keeper"],
      ["happy", "아버지, 불 켜지면 제가 아래에서 손 흔들게요! 어머니가 도시락도 싸 주셨어요.", "@아저씨의 딸|1900년대 · 팔미도|🍱"],
      ["normal", "허허, 그래. 오늘 밤부터는 지나가는 뱃사람들도 마음을 놓을 게야.", "keeper"],
      ["surprised", "{name}, 봐! 아저씨가 그 작은 등의 불을 큰 불에 옮겨 붙이려나 봐."],
      ["worried", "그런데 손이 조금 떨려 보여. 아저씨도 많이 떨리시나 봐."],
      ["happy", "이 불이 왜 그렇게 특별한지, 첫 불이 켜지는 걸 지켜보며 알아보자."],
    ],
    "bpmuseum-role": [
      ["normal", "오늘, 조용한 박물관이야. 유리장 안에 낡은 물건들이 나란히 누워 있어."],
      ["surprised", "녹슨 농기구, 그리고… 이건 이름표야?"],
      ["normal", "공장에서 일하던 사람이 달던 명찰이에요. 물건 하나하나에 누군가의 하루가 담겨 있죠.", "@학예사|오늘 · 부평역사박물관|🏛️"],
      ["worried", "순이도 이런 명찰을 달고 그 담장 안으로 들어갔을까…"],
      ["normal", "이런 물건은 버려지기 쉬워요. 그래서 저희가 하나하나 찾아다닌답니다.", "@학예사|오늘 · 부평역사박물관|🏛️"],
      ["normal", "왜 이렇게 오래된 걸 소중히 둘까? {name}, 박물관이 하는 일을 알아보자."],
    ],
    "camp-return": [
      ["worried", "높은 담장 앞이야. 오랫동안 닫혀 있던 문이 오늘 드디어 열린대."],
      ["normal", "사람들이 숨을 죽이고 모여 있어. 아까 그 할아버지도 맨 앞줄에 서 계셔!"],
      ["happy", "살아서 이 문 안을 보게 될 줄이야. 다리가 다 후들거리는구먼.", "@동네 할아버지|오늘 · 부평|🧓"],
      ["worried", "(순이 어머니의 목소리) 이 문이 열리는 걸 보려고 그렇게 오래 등을 걸어 두었단다.", "mother"],
      ["surprised", "순이 어머니 목소리야! 내 등불이 갑자기 따뜻해졌어."],
      ["normal", "삐걱, 문이 천천히 열려. {name}, 이 담장 안에 무엇이 있었는지 알아보자."],
    ],
    "gyeyang-wall": [
      ["normal", "아주 먼 옛날, 계양산이야. 숨이 차도록 산길을 올라왔어."],
      ["surprised", "산등성이를 따라 사람들이 커다랗고 무거운 걸 끙끙 나르고 있어!"],
      ["normal", "어이쿠, 비켜라 비켜! 이걸 하나 올릴 때마다 마을이 조금 더 든든해지지.", "@성 쌓는 아저씨|아주 먼 옛날 · 계양산|🧺"],
      ["surprised", "아저씨, 왜 하필 이 산 위에 성을 쌓아요? 나르기도 힘든데."],
      ["happy", "허허, 그건 일 다 끝나고 알려 주마. 지금은 손이 열 개라도 모자라거든!", "@성 쌓는 아저씨|아주 먼 옛날 · 계양산|🧺"],
      ["normal", "{name}, 이 성을 무엇으로, 왜, 언제 쌓았는지 알아보자."],
    ],
    "gyeyang-mokgan": [
      ["normal", "오늘의 계양산성박물관이야. 유리장 안에 길쭉한 나무 조각이 누워 있어."],
      ["surprised", "거무스름한 나무에 아직 글씨가 보여! 이게 어떻게 여태 남았지?"],
      ["happy", "앗, 그거 제가 아끼던 거예요! 우물가에서 떨어뜨렸는데 여기 와 있네요.", "@글 읽는 소년|삼국 시대 · 계양산성|📜"],
      ["normal", "성 안 우물 속에서 천 년도 넘게 기다리고 있었대. 정말 오래 참았구나."],
      ["normal", "거기 적힌 건 아주 유명한 책의 한 구절이에요. 맞혀 보실래요?", "@글 읽는 소년|삼국 시대 · 계양산성|📜"],
      ["happy", "좋아, 도전! {name}, 그 우물과 나무 조각의 비밀을 풀어 보자."],
    ],
    "dohobu-office": [
      ["normal", "조선 시대의 부평이야. 기와지붕이 줄지어 선 큰 마당으로 사람들이 곡식 자루를 지고 와."],
      ["normal", "어서들 오시오. 여기가 부평도호부요. 오늘도 장부를 맞추느라 붓이 쉴 틈이 없구먼.", "@아전|조선 시대 · 부평도호부|🖌️"],
      ["surprised", "아저씨, 이 많은 곡식이 다 어디서 와요?"],
      ["normal", "멀고 가까운 마을들에서 다 모여든다오. 하나하나 세어 적으려면 해가 짧지.", "@아전|조선 시대 · 부평도호부|🖌️"],
      ["normal", "기와집이 몇 채나 되는지 세다가 그만뒀어. 정말 큰 곳이야."],
      ["surprised", "그런데 {name}, 놀라지 마. 이 큰 곳이 지금은 아주 뜻밖의 장소 안에 있대!"],
      ["normal", "도호부가 무엇을 하던 곳인지, 지금은 어디에 있는지 알아보자."],
    ],
    "dohobu-ginkgo": [
      ["normal", "오늘의 부평초등학교 운동장이야. 종이 울리자 아이들이 우르르 뛰어나와."],
      ["surprised", "한쪽에 기와집 한 채, 그 곁에 하늘을 덮을 만큼 큰 나무가 서 있어!"],
      ["happy", "허허, 저 나무는 내가 일하던 때에도 벌써 이 마당을 지키고 있었다네.", "@아전|조선 시대 · 부평도호부|🖌️"],
      ["normal", "아전 아저씨 목소리가 바람결에 들려. 시간이 한 마당에 겹쳐 있는 것 같아."],
      ["normal", "옛날엔 저 연못가에서 땀을 식혔지. 아이들 웃음소리를 들으며 사니 저 나무가 부럽구먼.", "@아전|조선 시대 · 부평도호부|🖌️"],
      ["happy", "{name}, 관아 마당에 남은 흔적을 하나씩 찾아보자. 나무, 연못, 지붕까지!"],
    ],
    "julsa-row": [
      ["worried", "1944년 저녁, 부평의 한 골목이야. 작은 문 앞마다 저녁 짓는 냄새가 나."],
      ["normal", "아이 하나가 문 앞에 쪼그리고 앉아 있어. 누굴 기다리나 봐."],
      ["worried", "아버지 기다려요. 해가 다 져야 오시거든요. 오늘은 더 늦으시나 봐요.", "@옆집 아이|1944년 · 부평 줄사택|🏠"],
      ["normal", "얘야, 찬 데 앉지 말고 우리 집 등불 옆으로 오렴. 여기선 아버지 오시는 게 잘 보인단다.", "mother"],
      ["happy", "아주머니네 등불이 켜져 있으면 하나도 안 무서워요. 순이 언니도 그 불 보고 오잖아요.", "@옆집 아이|1944년 · 부평 줄사택|🏠"],
      ["normal", "순이 어머니의 등이 골목 끝까지 비추고 있어. 이 집들엔 누가 살았을까?"],
      ["normal", "{name}, 이 집들이 왜 '줄사택'이라 불렸는지 알아보자."],
    ],
    "julsa-keep": [
      ["normal", "오늘의 그 골목이야. 많은 집이 헐렸지만 몇 채는 그대로 남았어."],
      ["surprised", "저 작은 문, 아까 그 아이가 쪼그려 앉아 있던 문이야!"],
      ["normal", "(옆집 아이의 목소리) 아주머니, 우리 집이 아직 있어요? 신기하다…", "@옆집 아이|1944년 · 부평 줄사택|🏠"],
      ["worried", "지붕은 낡고 벽은 갈라졌어. 그냥 허물고 새 집을 지으면 안 되는 걸까?"],
      ["normal", "(순이 어머니의 목소리) 얘야, 낡은 집에도 할 말이 많단다. 누가 들어 주기만 하면.", "mother"],
      ["happy", "집 앞에 새 안내판이 섰어. {name}, 이 집들을 왜 남겼는지 같이 생각해 보자."],
    ],
    "tunnel-dig": [
      ["worried", "1945년 봄밤이야. 어디선가 쿵, 쿵, 땅을 울리는 소리가 들려."],
      ["worried", "저 소리가 밤마다 들리는구나. 굴을 판다더라. 학생들까지 불려 간다는데…", "mother"],
      ["worried", "엄마, 걱정 마세요. 해 지면 꼭 엄마 등 보고 올게요.", "@순이|1945년 · 부평|👧"],
      ["surprised", "순이다! 어머니가 그렇게 기다리던 딸이야. 옷자락에 흙먼지가 잔뜩 묻었어."],
      ["worried", "전쟁이 끝나 가는데, 왜 그렇게 깊은 굴이 필요했을까?"],
      ["normal", "무섭지만 눈을 돌리지 말자. {name}, 그 굴이 어디에, 왜 생겼는지 알아보자."],
    ],
    "tunnel-light": [
      ["normal", "오늘이야. 새소리가 들리고, 굴 앞에는 튼튼한 철문과 안내판이 생겼어."],
      ["normal", "어서 와요. 오늘은 제가 굴 안을 안내할게요. 손전등 하나씩 들었죠?", "@해설사|오늘 · 부평 지하호|🔦"],
      ["surprised", "와, 굴 안은 서늘하고 조용해. 벽에 긁힌 자국이 잔뜩 있어."],
      ["normal", "이 자국 하나하나가 그때 사람들이 직접 판 흔적이에요.", "@해설사|오늘 · 부평 지하호|🔦"],
      ["worried", "순이 어머니가 밤마다 듣던 그 쿵쿵 소리가 여기서 났구나."],
      ["normal", "이런 굴이 몇 개나 있을지 궁금하죠? 들어가기 전에 약속부터 하나 정해 둬요.", "@해설사|오늘 · 부평 지하호|🔦"],
      ["normal", "깜깜한 굴 속을 기억의 불빛으로 비춰 보자, {name}."],
    ],
    "songdo-land": [
      ["normal", "등불이 더 옛날 쪽으로 나를 끌어당겨… 여기는 1990년대의 송도야. 건물이 하나도 없지?"],
      ["surprised", "어, 저기 끝에 누가 있어. 새벽 어스름 속에 작은 등불이 흔들려…"],
      ["normal", "아이고, 이 새벽에 웬 꼬마 손님이래? 발 빠진다, 내 발자국만 밟고 오너라.", "halmae"],
      ["normal", "나는 평생 여기서 조개를 캐서 자식들을 키웠단다. 저기 트럭들 보이지? 날마다 늘어나.", "halmae"],
      ["worried", "저 트럭들이 다 다녀가면 여기가 어찌 될지… 서운해도 어쩌겠니, 새 도시가 선다는데.", "halmae"],
      ["worried", "할머니가 든 저 등… 어쩐지 낯이 익어. 가슴 한쪽이 따뜻해지는 느낌이야."],
      ["normal", "{name}, 할머니 발밑이 어떤 곳인지 잘 봐 두자. 송도는 여기서부터 시작됐어."],
    ],
    "port-open": [
      ["normal", "드디어 제물포 부두야. 사람이 정말 많지? {name}, 내 곁에 꼭 붙어 있어."],
      ["surprised", "저기 봐! 돛도 없는 배가 검은 연기를 뿜으면서 혼자 들어와!"],
      ["happy", "비켜요, 비켜! 짐 내려갑니다! …어, 너는 처음 보는 옷을 입었네? 저 큰 배 타고 왔어?", "dori"],
      ["normal", "나는 돌이. 밤배가 들어오면 이 등으로 손님들 발밑을 비춰 주고 심부름값을 받아.", "dori"],
      ["normal", "요즘은 날마다 처음 보는 배가 들어와서 눈이 핑핑 돌아. 옷도 말도 다 낯선 사람들이 내려.", "dori"],
      ["worried", "어른들은 세상이 바뀐다고 수군대. 좋은 건지 나쁜 건지는 나도 잘 모르겠어.", "dori"],
      ["surprised", "저 아이가 든 등… {name}, 봤어? 우선 이 부두에서 무슨 일이 벌어지는지 알아보자."],
    ],
    "ganghwa-capital": [
      ["normal", "1232년, 바다를 건너는 배 위야. 흔들리니까 꼭 잡아, {name}."],
      ["surprised", "배 안이 사람들로 꽉 찼어. 보따리를 끌어안은 아주머니, 잠든 아기, 말없이 노 젓는 사공 아저씨…"],
      ["worried", "쉿, 조용히 해. 뭍에서 말발굽 소리가 들리잖아. …너희도 피란 가는 길이야?", "aran"],
      ["normal", "나는 아란. 아버지가 뱃사공이셔. 밤에는 내가 뱃머리에서 이 등으로 물길을 비춰.", "aran"],
      ["normal", "여기는 물살이 사나워서 길을 모르면 못 건너. 아버지는 눈 감고도 아신대.", "aran"],
      ["worried", "임금님도 이 바다를 건너셨대. 저 섬에 가면 다들 무사할 수 있을까?", "aran"],
      ["worried", "저 아이의 등불… 이상하게 따뜻한 느낌이 나. {name}, 사람들이 왜 바다를 건너는지 알아보자."],
    ],
    "yj-lighthouse": [
      ["normal", "1903년 봄, 인천 앞바다의 작은 섬이야. 해가 지고 갈매기들이 둥지로 돌아가."],
      ["surprised", "섬 꼭대기에 새하얀 탑이 서 있어. 그 아래 계단에 누가 앉아 있네?"],
      ["normal", "어이쿠, 이 외딴섬에 손님이 다 오셨네. 계단이 가파르니 조심해서 따라오게.", "keeper"],
      ["normal", "나는 올봄부터 이 탑을 지키게 됐다네. 이 바다는 물이 얕고 섬이 많아서 밤배가 길을 잃기 일쑤였지.", "keeper"],
      ["happy", "불 하나가 배 수십 척을 살리는 거야. 그래서 나는 하룻밤도 이 불을 꺼뜨릴 수가 없다네.", "keeper"],
      ["surprised", "{name}, 아저씨 손에 작은 등이 하나 들려 있어. 왠지 낯익은 불빛이야…"],
      ["happy", "하룻밤도 꺼뜨리지 않는 불이라니, 멋지다. 저 하얀 탑이 무엇인지 알아보자."],
    ],
    "bp-arsenal": [
      ["worried", "몇십 년 뒤, 같은 부평이야. 일본이 우리나라를 빼앗아 다스리던 때지."],
      ["worried", "논이 있던 자리에 높은 담장이 끝도 없이 둘러쳐졌어. 굴뚝에서 연기가 솟아."],
      ["normal", "얘들아, 그쪽으로는 가지 마라. 저 담장 안은 묻지도 말라는 곳이란다.", "mother"],
      ["worried", "우리 딸 순이도 학교 대신 저 안에 나간단다. 날마다 캄캄해져야 돌아와.", "mother"],
      ["normal", "그래서 이렇게 대문 앞에 등을 걸어 두지. 우리 순이 길 잃지 말라고.", "mother"],
      ["normal", "언젠가 저 담장이 없어지는 날이 오겠지. 그때까지 이 불은 내가 지킬 거란다.", "mother"],
      ["worried", "…저 등불, 따뜻한데 어쩐지 슬퍼. {name}, 저 담장 안에서 무슨 일이 있었는지 알아보자."],
    ],
    // 새 랜드마크 11곳 (2026-12-05)
    // 송도
    "dohobu-gaeksa": [
      ["normal", "조선 시대, 문학산 아래 인천 고을이야. 기와지붕 관아 앞으로 사람들이 바쁘게 오가."],
      ["normal", "오늘은 초하루라 사또께서 객사에 예를 올리러 가신다. 길을 비켜라!", "@관아 사령|조선 시대 · 인천도호부|🥁"],
      ["surprised", "예를 올린다고요? 객사에 누가 계시는데요?"],
      ["normal", "에헴, 그건 직접 알아보려무나. 귀하게 모시는 것이 있으니 조심조심 다녀라.", "@관아 사령|조선 시대 · 인천도호부|🥁"],
      ["normal", "사또께서는 저쪽 건물에서 고을 일도 보시고 다툼도 가려 주시지. 늘 북적인단다.", "@관아 사령|조선 시대 · 인천도호부|🥁"],
      ["surprised", "부평에도 도호부가 있었다던데, 인천에도 있었구나! {name}, 관아를 둘러보자."],
    ],
    "dohobu-school": [
      ["normal", "오늘의 문학산 아래야. 담장 너머로 아이들 웃음소리가 왁자지껄 들려."],
      ["surprised", "어? 아이들 뛰노는 마당 너머에 오래된 기와집 두 채가 조용히 서 있어."],
      ["happy", "허허, 내가 지키던 관아가 이리 시끌벅적한 곳 곁에 있다니. 심심하진 않겠구먼.", "@관아 사령|조선 시대 · 인천도호부|🥁"],
      ["worried", "그런데 옛날엔 건물이 훨씬 많았는데… 다 어디 가고 두 채만 남았을꼬.", "@관아 사령|조선 시대 · 인천도호부|🥁"],
      ["normal", "지붕 기와에 옛 글씨가 새겨져 있대. 그 글씨가 이 건물에 대해 뭔가 알려 준다나?"],
      ["normal", "{name}, 그 큰 관아가 어떻게 여기까지 왔는지 알아보자."],
    ],
    "hyanggyo-gate": [
      ["normal", "1880년대의 인천향교야. 입구에 붉게 칠한 나무 문이 우뚝 서 있어."],
      ["surprised", "문 옆에는 글씨를 새긴 작은 비석도 있어. 무슨 뜻일까?"],
      ["normal", "명륜당 마루에서 한 유생이 책을 덮고 바다 쪽을 바라보고 있어."],
      ["worried", "제물포에 서양 배가 드나들고 새 학문을 가르친다는 소문이 들리오. 우리가 익힌 글은 이제 쓸모없어지는 걸까?", "@젊은 유생|1880년대 · 인천향교|📜"],
      ["normal", "그래도 이 마루에서 읽은 글이 내 마음을 바르게 세워 주었소.", "@젊은 유생|1880년대 · 인천향교|📜"],
      ["normal", "옛 배움과 새 배움 사이에서 고민하는구나. {name}, 먼저 향교부터 둘러보자."],
    ],
    "hyanggyo-newschool": [
      ["normal", "1907년, 새로 문을 연 학교 앞이야. 짧은 머리 아이들이 줄지어 들어가고 있어."],
      ["normal", "갓 쓴 아버지가 아들의 손을 꼭 잡고 서 있어. 아들은 신이 나서 발을 동동 굴러."],
      ["happy", "내 아들이 오늘 새 학교에 들어가오. 나는 향교에서, 아이는 새 학교에서 배우는구려.", "@유생이던 아버지|1907년 · 인천|📜"],
      ["normal", "내가 배우던 글과는 많이 다르겠지. 그래도 배우려는 마음만은 같을 거요. 가서 열심히 배우거라.", "@유생이던 아버지|1907년 · 인천|📜"],
      ["surprised", "향교 마루에서 바다를 보며 고민하던 유생이 생각나. 그 고민의 답이 여기 있는 걸까?"],
      ["normal", "{name}, 옛 배움에서 새 배움으로, 무엇이 바뀌었는지 알아보자."],
    ],
    "wonin-clan": [
      ["normal", "고려 시대, 인주 고을의 한 기와집이야. 마당에 등을 달고 잔치 준비가 한창이야."],
      ["happy", "이 집안 아가씨가 또 왕비가 되신다오! 우리 고을 이름이 개경까지 알려지겠구려.", "@인주 고을 사람|고려 시대 · 인주|🏮"],
      ["surprised", "또요? 그럼 전에도 이 집에서 왕비가 나왔단 말이에요?"],
      ["happy", "그렇다마다! 한 집안 자매가 모두 같은 임금님의 왕비가 되셨지. 경사가 끊이질 않소.", "@인주 고을 사람|고려 시대 · 인주|🏮"],
      ["normal", "개경에서 좋은 소식이 올 때마다 고을 사람들이 다 같이 등을 밝힌다오. 오늘 밤도 환하겠지.", "@인주 고을 사람|고려 시대 · 인주|🏮"],
      ["surprised", "등불이 이렇게 많다니! {name}, 이 집안 이야기가 고을을 어떻게 바꿨는지 알아보자."],
    ],
    "wonin-name": [
      ["normal", "오늘의 원인재야. 아파트 사이, 소나무 언덕 아래 기와집들이 조용히 모여 있어."],
      ["surprised", "바로 옆으로 지하철이 덜컹덜컹 지나가. 옛 재실과 지하철이 이웃이라니!"],
      ["normal", "(인주 고을 사람의 목소리) 내 고향 이름은 여러 번 바뀌었지. 소성, 경원, 인주… 그다음은 뭐였을까?", "@인주 고을 사람|고려 시대 · 인주|🏮"],
      ["surprised", "이름이 그렇게 자주 바뀌었다고? 그럼 '원인재'라는 이름에도 뜻이 있겠네."],
      ["normal", "'칠대어향'이라는 말도 있었다오. 우리 고을을 그렇게 부르며 다들 자랑스러워했지.", "@인주 고을 사람|고려 시대 · 인주|🏮"],
      ["happy", "{name}, 우리가 날마다 부르는 이 도시 이름은 언제 생겼을까? 찾아보자!"],
    ],
    // 부평
    "gulpo-canal": [
      ["worried", "조선 시대, 부평의 한 고개야. 쩡, 쩡! 곡괭이 소리가 메아리쳐."],
      ["worried", "에구, 손바닥에 물집이 또 터졌네. 파도 파도 끝이 안 보이는구먼.", "@일꾼|조선 시대 · 원통이고개|⛏️"],
      ["surprised", "아저씨, 왜 이렇게 긴 도랑을 파요? 여긴 물도 없는데요?"],
      ["normal", "이 고개만 넘으면 물길이 이어진다는구먼. 왜 이 고생을 하는지는 높은 분들만 알겠지.", "@일꾼|조선 시대 · 원통이고개|⛏️"],
      ["normal", "옛날에도 누가 여길 파다 말았다지. 이번엔 될지 모르겠구먼.", "@일꾼|조선 시대 · 원통이고개|⛏️"],
      ["normal", "왜 땅을 파서 물길을 내려 했을까? 왜 끝내 멈췄을까? {name}, 알아보자."],
    ],
    "gulpo-return": [
      ["normal", "오늘의 부평, 건물 사이 길가야. 사람들이 무언가를 기다리며 북적북적 모여 있어."],
      ["happy", "오늘 엄청 신기한 날이래요! 우리 할아버지도 이 날만 기다리셨대요.", "@동네 아이|오늘 · 굴포천|🐟"],
      ["surprised", "무슨 날인데? 다들 발밑만 내려다보고 있네."],
      ["normal", "원통이고개 일꾼 아저씨가 생각나. 파다 만 물길 이야기, 기억하지?"],
      ["normal", "할아버지가 그러는데, 옛날 그 물길 꿈이 다른 곳에서 진짜로 이루어졌대요!", "@동네 아이|오늘 · 굴포천|🐟"],
      ["happy", "정말? {name}, 굴포천에 무슨 일이 있었는지, 그 꿈이 어떻게 됐는지 알아보자!"],
    ],
    "bphyang-who": [
      ["normal", "조선 시대, 계양산 아래 부평 들판이야. 기와 담장 너머로 낭랑한 소리가 들려."],
      ["worried", "밭일하던 아이가 발돋움해서 담 너머를 기웃거리고 있어."],
      ["worried", "저 안에서 글 읽는 소리가 나요. 하늘 천, 따 지… 저도 몰래 따라 외웠어요.", "@들판 아이|조선 시대 · 부평|🌾"],
      ["happy", "대단한걸! 그럼 들어가서 같이 읽으면 되잖아?"],
      ["worried", "우리 같은 농사꾼 집 아이도 들어갈 수 있을까요? 아버지는 꿈도 꾸지 말래요.", "@들판 아이|조선 시대 · 부평|🌾"],
      ["normal", "좋은 질문이야! {name}, 이 문이 누구에게 열려 있었는지 알아보자."],
    ],
    "bphyang-hall": [
      ["normal", "봄날의 부평향교야. 그 들판 아이가 교생이 되어 넓은 마루에 앉았어!"],
      ["happy", "아침엔 논에 물 대고, 낮엔 여기서 글을 배워요. 하늘 천, 따 지… 이제 다 외웠어요!", "@교생이 된 아이|조선 시대 · 부평향교|📖"],
      ["surprised", "정말 해냈구나! 아버지도 기뻐하셨겠다."],
      ["normal", "이 마루가 있는 집에도 이름이 있고, 저 위쪽 집에도 이름이 있어요. 맞혀 보실래요?", "@교생이 된 아이|조선 시대 · 부평향교|📖"],
      ["normal", "한 울타리 안에 집이 여러 채야. 어느 집에서 무엇을 했을까?"],
      ["happy", "{name}, 향교 안을 한 바퀴 둘러보자!"],
    ],
    // 영종
    "yjjin-name": [
      ["normal", "1653년, 자연도라는 섬의 나루야. 커다란 배들이 짐과 군사를 가득 싣고 들어오고 있어."],
      ["surprised", "깃발이 펄럭이고 북소리가 둥둥 울려! 무슨 큰일이 난 걸까?"],
      ["happy", "남양에서 먼 길을 건너왔소. 오늘부터 이 섬이 우리 새 일터요.", "@영종진 군사|1653년 · 자연도|⚓"],
      ["normal", "짐 내리는 거 좀 거들어 주겠소? 이 섬에서 할 일이 산더미라오.", "@영종진 군사|1653년 · 자연도|⚓"],
      ["surprised", "섬 이름이 자연도구나. 그런데 이 이름에는 무슨 뜻이 숨어 있을까?"],
      ["happy", "{name}, 이 섬의 옛 이름과 새 이름 이야기를 알아보자."],
    ],
    "yjjin-unyo": [
      ["worried", "1875년 가을 아침, 영종진이야. 바다 쪽에서 쿵, 쿵, 포 소리가 울려."],
      ["worried", "낯선 군함이 포를 쏜다! 전패를 모시고 물러나라, 백성들부터 피하게 하라!", "@영종진 군사|1875년 · 영종진|⚓"],
      ["worried", "아이를 업은 엄마, 할아버지 손을 잡은 아이들이 산 쪽으로 서둘러 가고 있어."],
      ["normal", "너희도 어서 피하거라! 우리는 끝까지 이 진을 지킬 테니.", "@영종진 군사|1875년 · 영종진|⚓"],
      ["worried", "강화 초지진도 먼저 공격을 받았대. 같은 군함일까?"],
      ["normal", "{name}, 이날 무슨 일이 있었는지 차분히 알아보고, 잊지 말자."],
    ],
    "yonggung-tree": [
      ["normal", "오늘의 용궁사로 가는 숲길이야. 돌계단을 오를수록 새소리가 가까워져."],
      ["surprised", "우아, 절 앞에 엄청나게 큰 나무 두 그루가 문지기처럼 서 있어!"],
      ["happy", "어서 오너라. 이 두 나무는 이 절을 아주 오래 지켜 왔단다. 천 년이 넘었다고들 하지.", "@절 스님|오늘 · 용궁사|📿"],
      ["normal", "재미있는 건, 오른쪽 나무가 왼쪽 나무 쪽으로만 가지를 뻗는다는 거야. 왜 그럴까?", "@절 스님|오늘 · 용궁사|📿"],
      ["surprised", "가지가 서로 손을 내미는 것 같아! 나무들한테도 이름이 있을까?"],
      ["happy", "{name}, 이 나무와 이 절의 옛이야기를 알아보자."],
    ],
    "yonggung-daewongun": [
      ["normal", "1850년대, 백운산 기슭의 작은 절이야. 아까 그 두 나무가 지금보다 조금 작아 보여."],
      ["surprised", "절 마루에 갓 쓴 선비가 앉아 있어. 눈빛이 아주 깊어."],
      ["normal", "허허, 어린 손님들이로군. 이 절은 낡았지만 마음이 편해지는 곳이라네.", "@흥선군 이하응|1850년대 · 영종도|🖌️"],
      ["normal", "언젠가 내가 이 절을 다시 일으키고 새 이름을 지어 주리다.", "@흥선군 이하응|1850년대 · 영종도|🖌️"],
      ["surprised", "붓을 쥔 손에 힘이 넘쳐. 이 선비, 예사 사람이 아닌 것 같아!"],
      ["happy", "{name}, 이 선비가 누구인지, 이 절에 무엇을 남겼는지 알아보자."],
    ],
    "mulchi-fleet": [
      ["worried", "1866년 가을, 인천 앞바다의 작은 숲 섬이야. 낯선 군함들이 섬 앞에 닻을 내렸어."],
      ["worried", "고깃배 한 척이 멀찍이 떠 있어. 어부 아저씨가 숨을 죽이고 군함을 보고 있네."],
      ["worried", "쉿, 가까이 가지 마라. 저 배들이 아까부터 물길을 살피고 있어. 어디로 가려는 걸까.", "@어부|1866년 · 물치도 앞바다|🎣"],
      ["normal", "돛대에 걸린 깃발이 처음 보는 모양이야. 말소리도 하나도 못 알아듣겠어."],
      ["normal", "이 섬 곁으로 큰 배들이 지나다니는 길이 나 있지. 그래서 다들 여기서 멈추는 게야.", "@어부|1866년 · 물치도 앞바다|🎣"],
      ["normal", "이 작은 섬이 왜 함대가 머무는 곳이 되었을까? {name}, 알아보자."],
    ],
    "mulchi-name": [
      ["normal", "오늘의 바닷가야. 바다 건너 숲에 덮인 작은 섬이 보여. 지금은 들어갈 수 없어서 멀리서만 볼 수 있어."],
      ["happy", "저 섬 말이냐? 내 어릴 적엔 다들 작약도라 불렀지. 학교에서 소풍도 갔단다.", "@인천 할아버지|옛날 · 작약도 소풍|🧺"],
      ["surprised", "소풍이요? 그런데 지도에는 다른 이름이 적혀 있어요!"],
      ["normal", "허허, 그렇지. 요즘은 다른 이름으로 부른다더구나. 이름이 둘이라니 섬도 헷갈리겠어.", "@인천 할아버지|옛날 · 작약도 소풍|🧺"],
      ["normal", "작약도, 물치도… 이름마다 뜻과 사연이 있을 거야."],
      ["happy", "{name}, 이 섬의 진짜 이름을 찾아보자."],
    ],
    // 강화
    "yeonmu-hall": [
      ["normal", "강화읍의 새 건물 앞이야. 넓은 마당에 북소리가 둥둥 울려."],
      ["surprised", "깃발 아래 군사들이 줄지어 발을 맞추고 있어. 하나, 둘! 하나, 둘!"],
      ["happy", "새로 지은 연무당이오! 옛 마당은 낡고 좁았는데, 이제 마음껏 몸을 단련할 수 있소.", "@훈련병|1870년 · 강화 연무당|🥁"],
      ["worried", "몇 해 사이 바다 건너 배들이 자꾸 찾아오니, 우리도 단단히 준비해야지요.", "@훈련병|1870년 · 강화 연무당|🥁"],
      ["normal", "땀방울이 마당에 뚝뚝 떨어져. 다들 이 섬을 지키겠다는 얼굴이야."],
      ["worried", "그런데 몇 년 뒤, 이 마당에서 전혀 다른 일이 벌어진대. {name}, 무슨 일인지 알아보자."],
    ],
    "yeonmu-clauses": [
      ["normal", "오늘의 연무당 옛터야. 건물은 사라지고 길가에 비석 하나만 서 있어."],
      ["normal", "강화산성 서문 맞은편이래. 차들이 쌩쌩 지나가는데, 비석은 조용히 그 자리를 지켜."],
      ["surprised", "비석 곁에 붓을 든 사람이 서 있어. 1876년에서 온 기억인가 봐."],
      ["worried", "그날 조약문을 옮겨 적던 손이 떨렸소. 글자는 점잖은데, 뜻은 하나도 점잖지 않았거든.", "@조약문 필사관|1876년 · 강화|🖋️"],
      ["worried", "좋은 말로 쓴 약속이라도, 한쪽만 마음대로 할 수 있으면 공평한 약속이 아니지요.", "@조약문 필사관|1876년 · 강화|🖋️"],
      ["normal", "좋은 말처럼 보이는 글 속에 숨은 뜻을 찾아보자, {name}."],
    ],
    "deokjin-fort": [
      ["worried", "1866년 가을, 덕진진이야. 군사들이 해협 앞 작은 배에 조용히 오르고 있어."],
      ["normal", "소리를 내지 마라. 이 물길을 건너 산성까지 가야 한다.", "@조선 군사|1866년 · 덕진진|🛶"],
      ["normal", "물살이 거세다. 노를 꽉 잡아라. 저쪽에서 눈치채면 안 된다.", "@조선 군사|1866년 · 덕진진|🛶"],
      ["worried", "나도 숨을 참았어. 노 젓는 소리마저 물결에 묻혀."],
      ["normal", "아란이가 등불로 사람들을 건네주던 바다를, 이번엔 군사들이 몰래 건너는구나."],
      ["normal", "바다를 몰래 건너는 작전이야. {name}, 이 진이 어떤 곳이었는지 알아보자."],
    ],
    "deokjin-stone": [
      ["normal", "1867년, 덕진진 돈대 아래 바닷가야. 석공이 커다란 비석에 글자를 새기고 있어."],
      ["normal", "탁, 탁. 정 끝에서 돌가루가 바닷바람에 흩날려."],
      ["normal", "한 글자 한 글자 깊게 새겨야 하오. 바다 쪽에서 오는 배들도 똑똑히 보도록.", "@석공|1867년 · 덕진진|🔨"],
      ["worried", "지난해 낯선 배들이 몰려온 뒤로, 높으신 분께서 이 글을 꼭 세우라 하셨다오.", "@석공|1867년 · 덕진진|🔨"],
      ["surprised", "한자가 열 글자나 돼. 무슨 뜻일까?"],
      ["worried", "글자로 바다를 막을 수 있을까? {name}, 같이 생각해 보자."],
    ],
    "yongheung-farmer": [
      ["normal", "1849년, 강화의 작은 초가집 앞이야. 한 청년이 호미를 들고 밭에서 돌아오고 있어."],
      ["happy", "목마르지? 우리 집 우물물 한 바가지 마시고 가렴.", "@원범|1849년 · 강화|🌾"],
      ["normal", "우리 식구는 몇 해 전 이 섬에 왔어. 그 뒤로 쭉 밭 매며 살았지. 이젠 흙냄새가 좋아.", "@원범|1849년 · 강화|🌾"],
      ["surprised", "어? 골목 끝에서 가마랑 차려입은 사람들이 줄지어 오고 있어!"],
      ["surprised", "대궐에서 사람들이 왔다고요? 저는 그저 밭 매는 사람인데요…", "@원범|1849년 · 강화|🌾"],
      ["surprised", "이 청년이 곧 임금이 된대! {name}, 어떻게 된 일인지 알아보자."],
    ],
    "yongheung-palace": [
      ["normal", "오늘의 강화읍이야. 좁은 골목 안쪽, 낮은 담장 안에 집 한 채가 앉아 있어."],
      ["surprised", "여기가 아까 그 청년이 살던 집 자리래. 그런데 모습이 달라졌어!"],
      ["happy", "내 옛집 자리에 이런 집이 섰다고? 마당 우물물은 그때처럼 시원하려나.", "@철종|1849년 · 강화|👑"],
      ["normal", "궁이라니, 이름이 참 거창하구나. 그래도 골목 바람은 예전 그대로네.", "@철종|1849년 · 강화|👑"],
      ["normal", "마당 한쪽에는 작은 비각도 있어. 그 안에 비석이 들어 있대."],
      ["normal", "{name}, 이 집이 어떻게 '궁'이 되었는지 알아보자."],
    ],
    // 이야기 호흡 늘리기 (2026-12-05)
    "gtower-floors": [
      ["normal", "2010년대, 막 지어진 G타워 앞이야. 유리창마다 하늘이 한 조각씩 비쳐."],
      ["surprised", "어? 저 아저씨, 천막 아래서 지도를 펼쳤던 그 공무원 아저씨잖아! 머리가 조금 희끗해졌어."],
      ["happy", "허허, 그때 그 꼬마 손님들이구나! 지도 위 동그라미들을 이제 이 건물에서 돌본단다.", "@공무원|2010년대 · G타워|🗺️"],
      ["normal", "그나저나 너희는 하나도 안 컸네? 하하, 엘리베이터 타 보련? 꼭대기까지 금방이야.", "@공무원|2010년대 · G타워|🗺️"],
      ["worried", "하나, 둘, 셋… 층 숫자가 너무 빨리 바뀌어서 세다가 숨이 차!"],
      ["normal", "꼭대기 층에 서면 송도가 한눈에 보인단다. 그 자리를 뭐라고 부르는지도 맞혀 보렴.", "@공무원|2010년대 · G타워|🗺️"],
      ["happy", "{name}, 내가 놓친 층수를 같이 세어 보자!"],
    ],
    "tribowl-structure": [
      ["normal", "해설사님이 우리를 건물 그림자 아래로 데려가셨어. 물결 소리가 찰랑찰랑 울려."],
      ["normal", "이 건물을 짓던 날 이야기를 해 줄까? 설계하던 분들이 도면을 자꾸 빙글빙글 돌려 봤단다.", "@해설사|2010년 무렵 · 트라이볼|🎨"],
      ["surprised", "도면을 왜 돌려 봐요? 그림이 헷갈렸나?"],
      ["happy", "하하, 헷갈린 게 아니라 일부러 그랬지. 보통 건물처럼 생각하면 이 건물은 지을 수가 없거든.", "@해설사|2010년 무렵 · 트라이볼|🎨"],
      ["normal", "보통 건물을 옆에서 보면 어떤 모양이지? 이 건물이랑 한번 견주어 보렴.", "@해설사|2010년 무렵 · 트라이볼|🎨"],
      ["happy", "{name}, 그릇 아래에 숨은 비밀을 풀어 보자!"],
    ],
    "posco-record": [
      ["normal", "띵! 엘리베이터 문이 열렸어. 2014년, 65층 전망대야."],
      ["surprised", "송도가 발아래 장난감처럼 펼쳐져! 저 멀리 공항이 있는 섬까지 보여."],
      ["happy", "아까 그 꼬마들이네! 나도 결국 올라왔지. 귀가 먹먹한 걸 보니 진짜 높긴 높다.", "@구경꾼|2014년 · 송도|🏙️"],
      ["normal", "이 건물, 처음엔 이름이 달랐대. '동북아무역타워'. 이름이 꽤 거창하지?", "@구경꾼|2014년 · 송도|🏙️"],
      ["normal", "오늘 다 지어졌다고 사람들이 다들 신이 났어. 무슨 기록을 세웠다던데…", "@구경꾼|2014년 · 송도|🏙️"],
      ["happy", "갯벌 위에 세운 탑이 어떤 기록을 세웠을까? {name}, 알아보자!"],
    ],
    "museum-scripts": [
      ["happy", "2023년 6월, 박물관이 문을 여는 날이야! 펼쳐진 하얀 건물 앞에 사람들이 줄을 섰어."],
      ["surprised", "전시실에 들어서니 처음 보는 글자들이 가득해. 쐐기처럼 뾰족한 글자, 그림 같은 글자!"],
      ["normal", "어서 와요. 여기엔 세계 여러 곳에서 쓰던 글자들이 모여 있어요. 모양이 다 다르지요?", "@학예사|2023년 · 국립세계문자박물관|🔤"],
      ["normal", "이런 문자 전문 박물관은 세계에 몇 곳 없어요. 우리 박물관은 그중 몇 번째일까요?", "@학예사|2023년 · 국립세계문자박물관|🔤"],
      ["happy", "나도 한 글자씩 따라 써 봐야지. 끙… 쐐기 글자는 손가락이 꼬일 것 같아!"],
      ["normal", "그런데 {name}, 우리가 날마다 쓰는 글자도 여기 있을까? 같이 찾아보자."],
    ],
    "art-hall": [
      ["normal", "2018년, 공연을 앞둔 빈 콘서트홀이야. 의자들이 줄지어 무대를 바라보고 있어."],
      ["happy", "무대에 한번 서 볼래요? 여기서 손뼉을 한 번 쳐 보세요.", "@안내원|2018년 · 아트센터인천|🎻"],
      ["surprised", "짝! …우와, 소리가 홀 전체에 퍼졌다가 부드럽게 사라졌어!"],
      ["normal", "오늘 밤엔 바이올린, 첼로, 플루트, 트럼펫이 다 같이 이 무대에 올라요. 수십 명이 함께요.", "@안내원|2018년 · 아트센터인천|🎻"],
      ["normal", "벽이랑 천장 모양이 다 제각각이네. 그냥 멋을 부린 걸까, 아니면 이유가 있을까?"],
      ["happy", "{name}, 소리를 담는 이 집의 비밀을 풀어 보자!"],
    ],
    "flat-spoonbill": [
      ["normal", "봄의 송도 갯벌이야. 얕은 물가에 하얀 새들이 줄지어 서 있어."],
      ["surprised", "저 부리 좀 봐! 끝이 납작하고 둥글어서 꼭 밥 푸는 주걱 같아."],
      ["normal", "쉿, 조용히요. 지금 부리를 물속에 넣고 먹이를 찾는 중이에요.", "@탐조 선생님|오늘 · 송도 갯벌|🔭"],
      ["normal", "이 친구들은 봄마다 이 갯벌에 와서 알을 낳아요. 그래서 봄이 오면 마음이 설레죠.", "@탐조 선생님|오늘 · 송도 갯벌|🔭"],
      ["worried", "해마다 찾아오는구나. 그런데 이 갯벌이 없어지면 이 새들은 어디로 가야 하지?"],
      ["happy", "{name}, 주걱 부리 손님의 이름부터 알아보자. 살금살금!"],
    ],
    "munhak-open": [
      ["normal", "산꼭대기로 가는 길이야. 오랫동안 굳게 닫혀 있던 꼭대기가 오늘 열린대!"],
      ["happy", "사람들이 줄지어 산을 올라. 다들 숨이 차면서도 싱글벙글해."],
      ["normal", "내가 너만 할 때는 이 산을 뛰어다니며 놀았단다. 그러다 꼭대기 길이 막혀 버렸지.", "@동네 할아버지|정상이 열리던 날 · 문학산|🥾"],
      ["worried", "꼭대기를 다시 못 가 본 채로 이렇게 머리가 하얘졌지 뭐냐. 오늘에서야 오르는구나.", "@동네 할아버지|정상이 열리던 날 · 문학산|🥾"],
      ["surprised", "꼭대기에 돌로 쌓은 무언가가 있어. 옛날엔 저기서 불을 피웠대!"],
      ["normal", "불로 소식을 전하던 자리라니… 등불인 내 마음이 뜨끈해져. {name}, 꼭대기 이야기를 들어 보자."],
    ],
    "neung-name": [
      ["normal", "오늘의 능허대야. 그런데… 바다가 안 보여. 아파트 사이에 작은 언덕만 있어."],
      ["worried", "(나루 소년의 목소리) 여기가 정말 우리 나루예요? 배는요? 파도 소리는 어디 갔어요?", "@나루 소년|372년 무렵 · 한나루|⛵"],
      ["worried", "소년의 목소리가 등불 속에서 흔들려. 천육백 년도 더 지났으니 많이 달라졌겠지."],
      ["normal", "언덕 위에 아이들이 모여 돌에 새긴 글을 읽고 있어. 옛 나루 이야기가 적혀 있대."],
      ["normal", "그 배가 처음 바다로 나가던 무렵, 나라를 다스리던 임금님은 누구였을까?"],
      ["happy", "{name}, 바닷가 나루가 어떻게 도시 한가운데로 들어왔는지 알아보자."],
    ],
    "park-taxi": [
      ["normal", "작은 선착장이야. 물 위로 빌딩 그림자가 일렁일렁 흔들려."],
      ["happy", "출발합니다! 꽉 잡으세요!", "@수상택시 선장|오늘 · 센트럴파크|🚤"],
      ["surprised", "우와, 배가 미끄러지듯 나아가! 빌딩 사이를 물길로 달리다니."],
      ["normal", "손님 내려 드리고, 또 태우고. 하루에도 몇 번씩 이 물길을 오가지요. 내 배를 뭐라고 부르는지 알아요?", "@수상택시 선장|오늘 · 센트럴파크|🚤"],
      ["normal", "물가 잔디에서 사람들이 도시락을 먹고, 아이들이 뛰어놀아. 빌딩 숲 한가운데 이런 데가 있다니."],
      ["worried", "그런데 이 공원 땅은 원래 뭐였더라? 할머니 얼굴이 자꾸 떠올라."],
      ["happy", "{name}, 물 위의 배와 이 공원 이야기를 마저 풀어 보자!"],
    ],
    "citymuseum-songdo": [
      ["surprised", "사진엽서 속으로 쏙! 1960년대 여름, 모래사장에 알록달록 파라솔이 줄지어 있어."],
      ["happy", "물 위엔 보트가 둥실둥실, 모래밭엔 도시락을 펼친 가족들이 웃음꽃을 피웠어."],
      ["normal", "얘들아, 너무 멀리 가지 마라! 물 들어온다!", "@젊은 엄마 복례|1960년대 · 송도 바닷가|👒"],
      ["surprised", "어? 저 목소리… 갯벌에서 만난 복례 할머니랑 똑 닮았어! 젊은 시절인가 봐."],
      ["happy", "큰맘 먹고 온 식구가 놀러 왔단다. 사진도 한 장 찍었지. 오래오래 간직하려고.", "@젊은 엄마 복례|1960년대 · 송도 바닷가|👒"],
      ["normal", "엽서에 적힌 '송도'라는 이름, 지금 새 도시랑 똑같잖아? {name}, 이 이름의 비밀을 찾아보자."],
    ],
    "club-concession": [
      ["normal", "1890년대, 돌계단 앞이야. 왼쪽 집과 오른쪽 집의 모양이 전혀 달라."],
      ["happy", "여기가 경계야! 이 계단을 사이에 두고 사는 사람들 나라가 달라.", "dori"],
      ["surprised", "정말이네! 지붕도, 창문도, 간판 글씨도 서로 달라."],
      ["worried", "심부름 갈 때는 계단 어느 쪽인지 잘 봐야 해. 쪽마다 말이 달라서 인사도 바꿔야 하거든.", "dori"],
      ["normal", "돌이야, 계단 너머 동네에는 누가 사는데?"],
      ["happy", "그건 직접 알아봐! 문제 맞히면 내가 지름길 알려 줄게.", "dori"],
      ["normal", "같은 인천 땅에 나라마다 구역이 따로 있었다니. {name}, 그 구역들이 어떻게 나뉘었는지 알아보자."],
    ],
    "jajang-hwagyo": [
      ["normal", "음식점 아저씨가 국수 반죽을 치다 말고 먼 바다 쪽을 바라봐."],
      ["normal", "나도 처음엔 빈손으로 배에서 내렸지. 서쪽 바다만 건너면 금방이거든. 고향이 그렇게 가까워.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["worried", "아저씨, 고향 생각 안 나세요?"],
      ["normal", "왜 안 나겠니. 그래도 여기서 가게를 열고 이웃을 사귀었으니, 이제 여기도 내 집이야.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["normal", "나 같은 사람이 이 골목에 많단다. 남의 나라에 건너와 사는 우리를 부르는 이름도 따로 있지.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["happy", "{name}, 바다를 건너온 사람들을 뭐라고 불렀는지, 어디서 왔는지 알아보자."],
    ],
    "dapdong-time": [
      ["normal", "등불을 몇십 년 뒤로 돌렸어. 성당 둘레에 다시 나무 발판이 세워졌네."],
      ["surprised", "옛 벽 바깥으로 새 벽돌을 한 겹 더 쌓고 있어!"],
      ["normal", "우리 아버지가 이 성당 벽돌을 날랐대요. 이번엔 제가 그 위에 새 벽을 쌓아요.", "@일꾼의 아들|1937년 · 답동|🧱"],
      ["happy", "그 일꾼 아저씨의 아들이구나! 손놀림이 아버지를 꼭 닮았어."],
      ["normal", "아버지가 그러셨어요. 벽돌은 사람보다 오래 산다고. 제 손주의 손주도 이 종소리를 듣겠죠?", "@일꾼의 아들|1937년 · 답동|🧱"],
      ["normal", "{name}, 이 성당이 얼마나 오래 이 자리를 지켰는지 세어 보자."],
    ],
    "museum-open": [
      ["normal", "같은 해, 돌집 앞 큰길이야. 부두에는 처음 보는 물건이 산더미처럼 쌓였어."],
      ["surprised", "상자마다 낯선 글씨가 찍혀 있어. 다 바다 건너온 거래!"],
      ["happy", "요즘은 하루가 다르게 새것이 들어와. 이 돌집도, 저 길도 다 새것이지.", "@상인|1899년 · 개항장|💰"],
      ["normal", "아저씨, 이 건물은 백 년 뒤에도 지금 하는 일을 하고 있을까요?"],
      ["normal", "글쎄다. 돌로 지었으니 건물은 남겠지. 그 안에 무엇이 들어설지는 너희가 보겠구나.", "@상인|1899년 · 개항장|💰"],
      ["happy", "{name}, 이 돌집이 어떤 곳이 되었는지 찾아가 보자."],
    ],
    "hongye-history": [
      ["worried", "문이 다 만들어지기 전으로 돌아왔어. 커다란 바위 깨는 소리가 귀를 울려."],
      ["normal", "군복 입은 사람들이 지도를 펴 놓고 언덕 너머를 가리켜."],
      ["worried", "허허, 저 사람들이 저 고개에 길을 낸다는구먼. 우리한테 묻는 사람은 하나도 없었지.", "@할아버지|1899년 · 제물포|👴"],
      ["surprised", "할아버지! 기차 보고 깜짝 놀라셨던 그 할아버지시죠?"],
      ["normal", "그래, 그 늙은이다. 그 쇳덩이 뒤로 세상이 또 이렇게 바뀌는구나. 이 길은 누구 좋으라고 내는 걸까.", "@할아버지|1899년 · 제물포|👴"],
      ["normal", "{name}, 이 돌문이 어떻게, 왜 생겼는지 차분히 알아보자."],
    ],
    "statue-park": [
      ["normal", "등불을 몇 해 앞으로 돌렸어. 항구가 내려다보이는 언덕 공원에 사람들이 빽빽이 모였어."],
      ["normal", "커다란 천으로 덮인 무언가가 바다 쪽을 향해 서 있어."],
      ["normal", "그날 새벽 바다를 나도 봤지. 배들이 줄지어 들어오던 모습이 아직도 눈에 선해.", "@어부|1950년 · 인천 앞바다|🎣"],
      ["worried", "아저씨도 그날 바다에 계셨군요."],
      ["normal", "그래서 오늘 꼭 와 보고 싶었단다. 천이 걷히면 공원 이름표도 새로 단다는구나.", "@어부|1950년 · 인천 앞바다|🎣"],
      ["surprised", "공원 이름이 바뀐다고? {name}, 이 공원의 옛 이름과 새 이름을 알아보자."],
    ],
    "dstation-center": [
      ["surprised", "등불을 칠십 년쯤 앞으로 돌렸어. 역 앞에 교복 입은 학생들이 바글바글해!"],
      ["normal", "극장 간판 아래엔 줄이 길게 늘어섰고, 장바구니 든 아주머니들도 바쁘게 지나가."],
      ["normal", "얘들아, 길 잃었니? 나는 배다리에서 책방을 하는데, 책 받으러 역에 나왔단다.", "@책방 주인|1960년대 · 배다리|📚"],
      ["surprised", "아저씨, 여기는 왜 이렇게 가게가 많아요?"],
      ["normal", "글쎄다, 왜일까? 역 앞 풍경을 잘 살펴보면 답이 보일 거다.", "@책방 주인|1960년대 · 배다리|📚"],
      ["happy", "{name}, 이 역 앞이 어떤 곳이었는지 알아보자."],
    ],
    "naedong-hospital": [
      ["worried", "이듬해, 같은 언덕이야. 한옥 모양 집 앞에 사람들이 길게 줄을 섰어."],
      ["worried", "{name}… 나 부두에서 짐 내리다가 손을 다쳤어. 여기 오면 낫게 해 준대서 왔어.", "dori"],
      ["surprised", "돌이야, 괜찮아? 손이 퉁퉁 부었네!"],
      ["normal", "젊은 서양 의사 선생님이 서툰 우리말로 어디가 아픈지 물어보셔."],
      ["happy", "말은 서툰데 손길은 엄청 따뜻해. 가난한 사람도 다 봐 주신대.", "dori"],
      ["happy", "{name}, 이 집과 의사 선생님에 대해 알아보자."],
    ],
    "hwadojin-treaty": [
      ["surprised", "몇 해 뒤 봄날의 화도진이야. 오늘은 분위기가 완전히 달라!"],
      ["normal", "대포 닦던 손으로 오늘은 마당을 쓸고 있다. 바다 건너 먼 나라에서 손님이 온다는구나.", "@군사|1882년 · 화도진|🛡️"],
      ["surprised", "손님이요? 아저씨들, 전엔 바다만 노려보고 계셨잖아요."],
      ["worried", "그러게 말이다. 막으려던 바다로 이제는 손을 맞잡으러 온다니, 나도 어리둥절해.", "@군사|1882년 · 화도진|🛡️"],
      ["normal", "며칠 뒤, 제물포 바닷가 언덕. 갓 쓴 관리와 제복 입은 사람이 마주 앉았어. 붓과 펜이 나란히 종이 위를 지나가."],
      ["normal", "{name}, 두 나라가 종이에 무엇을 약속했는지 알아보자."],
    ],
    "baedari-name": [
      ["normal", "책방 아저씨가 골목 끝을 가리키며 빙그레 웃으셔."],
      ["normal", "이 동네 이름이 좀 이상하지? 바다는 코빼기도 안 보이는데 말이야.", "@책방 주인|1960년대 · 배다리|📚"],
      ["normal", "우리 할아버지가 어릴 적 들은 이야기가 있단다. 옛날엔 이 골목 풍경이 지금과 전혀 달랐다더구나.", "@책방 주인|1960년대 · 배다리|📚"],
      ["surprised", "전혀 달랐다고요? 어떻게요?"],
      ["happy", "그건 너희가 직접 가서 보렴. 이름 속에 답이 숨어 있으니까.", "@책방 주인|1960년대 · 배다리|📚"],
      ["normal", "좋아, 등불을 아주 오래전으로 돌려 볼게. {name}, 이름의 비밀을 찾아보자."],
    ],
    "school-march": [
      ["normal", "1919년 3월, 같은 학교야. 교실 안 공기가 팽팽해."],
      ["worried", "쉿… 오늘 우리 모두 같이 나가기로 했어. 품 안에 이걸 넣어 왔어.", "@보통학교 학생|1919년 · 인천|🎒"],
      ["surprised", "품 안에서 작은 깃발이 살짝 보여!"],
      ["worried", "무섭지 않아?"],
      ["normal", "무서워. 그래도 우리나라를 되찾고 싶은 마음이 더 커. 어른들만 기다릴 수는 없잖아.", "@보통학교 학생|1919년 · 인천|🎒"],
      ["normal", "{name}, 이 아이들이 무엇을 했는지 차분히 들어 보자."],
    ],
    "sinheung-birthday": [
      ["normal", "오늘의 신흥동 학교 앞이야. 돌기둥 교문 두 개가 나란히 서 있는데, 이름표만 잿빛이야."],
      ["surprised", "교문이 두 개면 어느 쪽으로 들어가야 하지?"],
      ["normal", "하나는 신흥중학교, 하나는 신흥여자중학교로 가는 문이래. 두 학교는 생일도 같다던데?"],
      ["happy", "{name}, 두 학교가 언제 함께 문을 열었는지 알아보자!"],
    ],
    "sinheung-baseball": [
      ["happy", "운동장이 정말 넓다! 저 끝에 실내야구연습장도 있어."],
      ["worried", "그런데 야구공이 공중에 멈춰 버렸어. 방망이 소리도 안 들려."],
      ["normal", "이 학교 야구부 이야기를 떠올리면 공이 다시 날아갈 거야."],
      ["happy", "{name}, 운동장부터 물길 다리까지 살펴보며 답을 찾아 줘!"],
    ],
    "moon-museum": [
      ["normal", "오늘의 수도국산 꼭대기야. 커다란 건물 안으로 들어가 볼까?"],
      ["surprised", "건물 안인데 바깥 같아! 좁은 골목이 구불구불 이어져."],
      ["normal", "허허, 이 솜틀집 앞에 서니 발이 안 떨어지는구먼.", "@관람객 할아버지|오늘 · 달동네박물관|👴"],
      ["worried", "할아버지, 왜 그러세요?"],
      ["normal", "이 동네가 다 없어진 줄 알았거든. 그런데 누가 이렇게 고이 담아 놨네.", "@관람객 할아버지|오늘 · 달동네박물관|👴"],
      ["happy", "{name}, 이 박물관에 무엇이 담겨 있는지 찾아보자."],
    ],
    "paeru-settlement": [
      ["normal", "등불을 아주 옛날로 돌렸어. 언덕 아래 새 골목에 짐 보따리가 가득해."],
      ["happy", "{name}! 여기서 또 보네. 나 지금 이 아저씨들 짐 나르는 거 돕고 있어!", "dori"],
      ["surprised", "돌이야! 이 보따리엔 뭐가 들었어?"],
      ["normal", "약재래. 장사하러 온 아저씨들인데, 말이 하나도 안 통해서 손짓 발짓 중이야!", "dori"],
      ["happy", "그래도 인사 하나는 배웠어! 이 아저씨들이 가르쳐 줬거든.", "dori"],
      ["normal", "이 골목은 이 아저씨들이 살며 장사하라고 따로 정해 준 곳이래. {name}, 이 마을의 처음을 알아보자."],
    ],
    "station-building": [
      ["worried", "등불을 몇십 년 앞으로 돌렸어. 옛 역 건물이 있던 자리가 한동안 텅 비어 있었대."],
      ["normal", "전쟁 때 불타 버렸거든. 그 자리에 오늘, 반듯한 새 역이 섰단다.", "@역무원|새 역이 선 날 · 인천역|🚉"],
      ["surprised", "아저씨, 새 간판을 자꾸 올려다보세요!"],
      ["happy", "하하, 들켰구나. 여기서 우리나라 첫 기차가 떠났다는 걸 생각하면 어깨가 으쓱하거든.", "@역무원|새 역이 선 날 · 인천역|🚉"],
      ["normal", "역이 다시 서니 사람들도 다시 모여들겠지. 이 철길은 앞으로도 쭉 이어질 거다.", "@역무원|새 역이 선 날 · 인천역|🚉"],
      ["happy", "{name}, 다시 지은 인천역 이야기를 알아보자."],
    ],
    "wolmi-landing": [
      ["normal", "등불을 얼마 전 어느 날로 돌렸어. 오래 잠겨 있던 산길 문이 오늘 활짝 열렸대."],
      ["surprised", "사람들이 하나둘 산길을 올라. 나무 사이로 바다가 보이자 다들 걸음을 멈춰."],
      ["normal", "얼마 만인지 모르겠구먼. 어릴 적엔 이 산이 바로 코앞인데도 올라올 수가 없었지.", "@산을 오른 할아버지|문이 열린 날 · 월미산|🧓"],
      ["worried", "왜 못 올라오셨어요?"],
      ["normal", "그 얘기를 하자면 길단다. 저 바다에서 큰일이 있던 해부터 시작되지.", "@산을 오른 할아버지|문이 열린 날 · 월미산|🧓"],
      ["normal", "할아버지가 바다를 오래 바라보셔. {name}, 이 산이 왜 닫혀 있었는지 차분히 알아보자."],
    ],
    "seatrain-loop": [
      ["normal", "오늘의 월미공원역이야. 파란 철길이 산 둘레를 따라 섬을 한 바퀴 감고 있어."],
      ["surprised", "{name}, 저기 봐! 흰 바탕에 주황 테두리를 두른 두 칸짜리 열차가 우리 머리 위로 지나가."],
      ["normal", "어서 오세요! 이 열차는 바다 위 하늘길을 천천히 돌아요. 창밖으로 항구랑 서해가 다 보인답니다.", "@열차 안내원|오늘 · 월미바다열차|🚝"],
      ["happy", "그런데 열차 위에 전깃줄이 하나도 없네? 무엇으로 달리는 걸까?"],
      ["normal", "이 열차가 어떻게, 얼마나 먼 길을 달리는지 알아보자."],
    ],
    "seatrain-galaxy": [
      ["normal", "등불을 2010년의 어느 날로 돌렸어. 철길은 다 지어졌는데, 역 문은 굳게 닫혀 있어."],
      ["worried", "기둥마다 별 장식이 반짝이는데 열차는 시험 운행만 하다 멈춰 섰대."],
      ["normal", "다 지었다고 바로 태울 수는 없지. 손님을 태우기 전에 안전부터 하나하나 확인해야 하거든.", "@철길 점검원|2010년 · 월미은하레일|🔧"],
      ["normal", "{name}, 이 철길이 왜 오래 멈춰 있었고 어떻게 다시 달리게 됐는지 찾아보자."],
    ],
    "tpark-wheel": [
      ["normal", "오늘의 월미도 문화의거리야. 갈매기 소리, 바닷바람, 그리고 신나는 음악 소리!"],
      ["surprised", "{name}, 저 커다란 바퀴 좀 봐! 작은 집처럼 생긴 곤돌라가 알록달록 매달려 있어."],
      ["normal", "꼭대기에 오르면 인천항도, 바다 건너 송도도 보여요. 천천히 도니까 무섭지 않아요.", "@대관람차 안내원|오늘 · 월미테마파크|🎡"],
      ["happy", "이 놀이공원은 언제부터 여기 있었을까? 대관람차의 기억을 찾아보자."],
    ],
    "tpark-science": [
      ["surprised", "바이킹이 하늘 높이 올라갔다가 슝 내려와! 사람들이 꺅 소리를 질러."],
      ["normal", "드롭 타워는 꼭대기까지 천천히 올라갔다가 한순간에 툭 떨어져."],
      ["normal", "놀이기구마다 숨은 과학이 있단다. 그래서 안전 약속도 꼭 지켜야 하지.", "@놀이기구 안전 요원|오늘 · 월미테마파크|🦺"],
      ["happy", "{name}, 놀이기구를 움직이는 힘의 비밀을 풀어 보자!"],
    ],
    "dolmen-unesco": [
      ["normal", "2000년의 부근리야. 아까 그 커다란 돌이 3천 년 동안 이 자리를 지키고 있어."],
      ["surprised", "돌 앞에 동네 사람들이 모여 있어. 다들 무언가를 기다리는 얼굴이야."],
      ["normal", "오늘 먼 나라에서 큰 회의가 열렸대. 우리 동네 돌 이야기가 거기서 나온다지 뭐야.", "@강화 주민|2000년 · 부근리|📰"],
      ["normal", "어릴 때부터 날마다 보던 돌인데, 온 세상이 이 돌을 궁금해한다니 신기하지.", "@강화 주민|2000년 · 부근리|📰"],
      ["surprised", "저기 누가 손을 흔들며 뛰어와! 소식이 왔나 봐!"],
      ["happy", "{name}, 이 돌이 세계에서 어떤 대접을 받게 됐는지 알아보자."],
    ],
    "fort-door": [
      ["normal", "싸움이 끝난 광성보야. 연기가 걷히고, 바닷바람만 조용히 불어."],
      ["worried", "장군님은 마지막까지 깃발 곁을 떠나지 않으셨다. 우리도 끝까지 그 곁을 지켰지.", "@군사|1871년 · 광성보|⚔️"],
      ["normal", "성벽 앞에서 사람들이 두 편으로 갈라져 목소리를 높이고 있어."],
      ["worried", "문을 더 굳게 닫아야 한다! 다시는 저 배들이 들어오지 못하게!", "@군사|1871년 · 광성보|⚔️"],
      ["surprised", "저쪽에선 '아니다, 열어야 산다!' 하고 외쳐. 다들 나라 걱정은 똑같은데…"],
      ["normal", "{name}, 닫을까, 열까. 이 섬이 걸어간 길을 따라가 보자."],
    ],
    "temple-hall": [
      ["normal", "조선 시대의 전등사야. 대웅전 지붕 위에서 뚝딱뚝딱 망치 소리가 나."],
      ["surprised", "목수 아저씨가 처마 귀퉁이에 뭔가를 끼워 넣고 있어. 뭘까?"],
      ["happy", "궁금하냐? 다 끼우고 나서 올려다보면 알게 될 게다. 아마 깜짝 놀랄걸.", "@목수|조선 시대 · 전등사|🪚"],
      ["normal", "지붕은 무거우니 네 귀퉁이를 단단히 받쳐야 해. 한 군데라도 약하면 안 되지.", "@목수|조선 시대 · 전등사|🪚"],
      ["normal", "산성 안쪽에는 나라의 아주 중요한 책을 지키는 창고도 있다더구나.", "@목수|조선 시대 · 전등사|🪚"],
      ["surprised", "고개를 한껏 젖혀야 보여. {name}, 처마 밑에 무엇이 숨어 있는지 알아보자."],
    ],
    "choji-unyo": [
      ["worried", "1875년, 다시 초지진이야. 낯선 깃발을 단 군함 한 척이 다가와."],
      ["worried", "4년 전 그 배들과는 깃발이 다르다. 이번엔 또 어느 나라 배란 말이냐.", "@군사|1875년 · 초지진|💣"],
      ["worried", "저 배가 물길 안쪽까지 들어오려 한다. 모두 제자리로!", "@군사|1875년 · 초지진|💣"],
      ["surprised", "큰 소리가 울리고 성벽 옆 소나무가 크게 흔들렸어!"],
      ["worried", "등불이 바르르 떨려. 이 일은 한 번으로 끝나지 않을 것 같아."],
      ["normal", "{name}, 이 소나무가 무엇을 기억하고 있는지 알아보자."],
    ],
    "palace-library": [
      ["worried", "1866년, 다시 외규장각이야. 아까 그 서고, 기억나지?"],
      ["worried", "상자들이 하나둘 마당으로 나가고 있어. 그 뒤를 책지기 아저씨가 비틀비틀 따라가."],
      ["worried", "정조 임금 때 이 섬에 두신 곳이다. 대대로 지켜 왔는데… 끝내 못 지키는구나.", "@책지기|1866년 · 외규장각|📜"],
      ["normal", "얘들아, 이 상자에 무엇이 들었는지 꼭 기억해 다오. 언젠가 누군가는 찾으러 가야 하니까.", "@책지기|1866년 · 외규장각|📜"],
      ["worried", "등불을 꼭 쥐었어. 상자들이 바다 쪽으로 멀어져 가."],
      ["normal", "{name}, 이 상자 속 책이 어떤 책이었는지 알아보자. 기억해 주기로 약속했잖아."],
    ],
    "altar-day": [
      ["normal", "오늘의 산꼭대기야. 10월 3일 아침, 흰 옷 입은 사람들이 제단에 올라 향을 피워."],
      ["happy", "또 왔구나, 꼬마들! 오늘은 이 제단에 아주 특별한 날이란다.", "@산지기|오늘 · 마니산|⛰️"],
      ["normal", "저 돌 틈 좀 보렴. 작은 나무가 뿌리를 내렸지? 나라에서 아끼는 귀한 나무란다.", "@산지기|오늘 · 마니산|⛰️"],
      ["surprised", "바위 틈에서 나무가 자라다니! 바람이 이렇게 센데도 가지가 꿋꿋해."],
      ["normal", "먼 옛날 짐을 지고 오르던 사람들, 오늘 향을 피우는 사람들. 같은 자리에서 같은 하늘을 보네."],
      ["happy", "{name}, 이 산과 이날의 이름을 알아보자."],
    ],
    "church-ship": [
      ["normal", "성당을 짓던 때로 왔어. 언덕 위에 굵은 소나무 기둥이 하나씩 서고 있어."],
      ["surprised", "탁! 먹줄 튕기는 소리야. 저 어른이 손짓할 때마다 일꾼들이 척척 움직여."],
      ["normal", "저분이 이 공사를 이끄신단다. 예전에 아주 큰 집들을 짓던 솜씨라지.", "@신자|1900년 · 강화성당|🔔"],
      ["normal", "이 언덕에 터를 잡을 때도 뜻을 담았단다. 위에서 내려다보면 무언가를 닮았거든.", "@신자|1900년 · 강화성당|🔔"],
      ["surprised", "언덕 아래로 바다가 보여. 바닷바람이 기둥 사이를 지나가."],
      ["happy", "{name}, 이 성당을 누가, 어떤 모양으로 지었는지 알아보자."],
    ],
    "gapgot-french": [
      ["worried", "1866년, 다시 그 나루야. 이번엔 돌로 쌓은 돈대가 바다를 내려다보고 있어."],
      ["normal", "이 돈대에서 바다를 지킨 지 오래지만, 저런 배들은 처음이다.", "@군사|1866년 · 갑곶돈대|🏯"],
      ["worried", "낯선 깃발을 단 배들이 해협으로 들어와. 군사들이 대포 곁으로 모여들어."],
      ["worried", "저 배들이 나루로 다가온다! 모두 제자리를 지켜라!", "@군사|1866년 · 갑곶돈대|🏯"],
      ["normal", "아란이가 '저쪽에선 못 건너와' 하던 바로 그 물길이야. 그런데 이번 배들은 크고 빨라."],
      ["worried", "{name}, 이 나루에 무슨 일이 있었는지 알아보자."],
    ],
    "bridge-tower": [
      ["normal", "2009년, 다리 한가운데야. 고개를 한껏 젖혀야 보일 만큼 높은 기둥 두 개가 서 있어."],
      ["surprised", "기둥 꼭대기에서 굵은 줄이 부챗살처럼 뻗어 내려와 다리를 붙잡고 있어!"],
      ["normal", "마지막 점검 중이에요. 저 꼭대기에 서면 구름이 발아래 있는 것 같고, 바람이 어찌나 센지 몰라요.", "@현장 기술자|2009년 · 인천대교|👷"],
      ["normal", "두 기둥 사이를 아주 넓게 띄워 놓은 것도 보이죠? 다 까닭이 있답니다.", "@현장 기술자|2009년 · 인천대교|👷"],
      ["surprised", "까닭이 뭘까? 저 기둥은 얼마나 높을까? 궁금한 게 자꾸 생겨!"],
      ["happy", "{name}, 다리를 붙잡은 이 기둥의 비밀을 알아보자."],
    ],
    "icn-ferry": [
      ["normal", "다리가 놓이기 전, 섬과 뭍 사이 나루터야. 장 보따리를 든 사람들이 줄을 서 있어."],
      ["worried", "아이고, 숨차라! 이번 걸 놓치면 다음 차례까지 한참을 기다려야 해.", "@섬 주민|2000년 · 영종도|⛴️"],
      ["surprised", "뭍에서 장을 보고 섬으로 돌아가시는 길이에요? 날마다 이렇게 오가셨어요?"],
      ["normal", "그럼. 아픈 사람이 생겨도, 학교에 가도 이 길밖에 없었지. 날이 궂으면 마음을 졸였단다.", "@섬 주민|2000년 · 영종도|⛴️"],
      ["normal", "그래도 곧 저 물 위에 다리가 놓인다는구나. 그러면 우리 섬도 많이 달라지겠지?", "@섬 주민|2000년 · 영종도|⛴️"],
      ["happy", "{name}, 다리가 놓이기 전 섬 사람들이 어떻게 오갔는지 알아보자."],
    ],
    "yjbridge-deck": [
      ["normal", "오늘, 다리 어귀야. 형광 조끼를 입은 아저씨가 망원경으로 다리를 살피고 있어."],
      ["happy", "안녕! 나는 날마다 이 다리가 튼튼한지 살피는 사람이란다.", "@다리 관리원|오늘 · 영종대교|🦺"],
      ["surprised", "날마다요? 이 다리에 그렇게 살필 게 많아요?"],
      ["normal", "그럼. 바닷바람도 세고, 하루에도 수많은 사람이 지나가거든. 섬과 뭍을 잇는 길이니 한시도 쉬면 안 되지.", "@다리 관리원|오늘 · 영종대교|🦺"],
      ["normal", "팔미도 아저씨가 등대 불을 지켰듯, 이 아저씨는 다리를 지키는구나."],
      ["happy", "{name}, 이 다리가 어떻게 생겼는지 구석구석 알아보자."],
    ],
    "palmido-landing": [
      ["worried", "1950년 9월, 같은 섬의 깊은 밤이야. 탑 꼭대기가 캄캄해."],
      ["worried", "계단 아래에 머리가 하얗게 센 사람이 등을 들고 서 있어. 혹시…?"],
      ["normal", "자네들, 참 오랜만이구먼. 나도 이제 많이 늙었다네. 그래도 오늘 밤만은 여기 있어야 했지.", "@팔미도 아저씨|1950년 · 팔미도|🕯️"],
      ["worried", "전쟁 통에 이 불이 한동안 꺼져 있었다네. 오늘 밤 누군가 이 탑을 찾아온다는구먼.", "@팔미도 아저씨|1950년 · 팔미도|🕯️"],
      ["normal", "아저씨, 오늘은 고깃배도 다 들어가 있수. 바다가 이렇게 조용한 밤은 처음이오.", "@어부|1950년 · 인천 앞바다|🎣"],
      ["normal", "그 사람들이 계단 길을 헤매지 않게, 내가 등을 들고 기다려야지.", "@팔미도 아저씨|1950년 · 팔미도|🕯️"],
      ["worried", "{name}, 이 밤에 무슨 일이 있었는지 차분히 알아보자."],
    ],
    "bpmuseum-change": [
      ["normal", "박물관 마지막 전시실이야. 벽 가득 사람들 얼굴 사진이 걸려 있어."],
      ["surprised", "빛바랜 흑백 사진부터 알록달록한 오늘 사진까지, 끝이 없네!"],
      ["normal", "이 사진들은 시간 순서로 걸려 있어요. 한 땅에서 이렇게 다른 얼굴들이 살았답니다.", "@학예사|오늘 · 부평역사박물관|🏛️"],
      ["normal", "얼마 전엔 한 할머니가 공책을 맡기셨어요. 어머니가 대문 앞에 등을 걸던 이야기가 적혀 있었죠.", "@학예사|오늘 · 부평역사박물관|🏛️"],
      ["surprised", "등을 걸던 어머니… 순이 어머니 이야기야! 그 이야기가 여기까지 왔구나."],
      ["worried", "그런데 아픈 시절 사진까지 왜 걸어 둘까? 보기만 해도 마음이 무거운데."],
      ["normal", "{name}, 사진을 맨 처음부터 끝까지 따라가 보자."],
    ],
    "camp-park": [
      ["happy", "오늘의 캠프마켓이야. 오래된 붉은 벽돌 건물 앞 잔디밭이 환해."],
      ["happy", "할아버지, 여기 예전엔 못 들어왔대요! 저 공 차도 돼요?", "@아이|오늘 · 캠프마켓|⚽"],
      ["happy", "그럼, 마음껏 차거라. 이 땅에서 아이들이 뛰는 걸 보는 게 내 소원이었단다.", "@동네 할아버지|오늘 · 부평|🧓"],
      ["normal", "저쪽에서는 어른들이 옛 사진을 들여다보고 계셔. 담장이 닫혀 있던 시절 사진이래."],
      ["worried", "그런데 할아버지, 슬픈 사진은 그냥 치워 버리면 안 돼요?", "@아이|오늘 · 캠프마켓|⚽"],
      ["normal", "허허, 좋은 질문이구나. 그건 이 꼬마 탐험대원한테 물어보렴.", "@동네 할아버지|오늘 · 부평|🧓"],
      ["happy", "{name}, 이 땅이 지금 어떻게 쓰이고 앞으로 어떻게 될지, 같이 알아보자!"],
    ],
    // 오늘의 인천 6곳 (2026-12-05)
    "munhak-16": [
      ["surprised", "2002년 여름밤, 커다란 경기장이야. 온 관중석이 붉은 옷으로 꽉 찼어!"],
      ["happy", "대~한민국! 짝짝짝 짝짝! 오늘 경기 결과에 따라 역사가 바뀐대!", "@고등학생|2002년 6월 14일 · 문학경기장|📣"],
      ["worried", "공이 골대 앞으로 갈 때마다 사람들이 숨을 꾹 참아."],
      ["surprised", "방금 누가 공을 받아 내더니…! 와아아! 경기장이 흔들려!", "@고등학생|2002년 6월 14일 · 문학경기장|📣"],
      ["happy", "{name}, 이 함성은 무엇을 축하하는 걸까? 누가 골을 넣었지? 알아보자!"],
    ],
    "munhak-sail": [
      ["normal", "오늘의 문학경기장이야. 지하철역을 나서자마자 하얀 지붕이 보여."],
      ["surprised", "엄마, 저 지붕 좀 봐요! 배에 다는 돛 같아요!", "@초등학생|오늘 · 문학경기장역|🚇"],
      ["normal", "기둥들이 줄을 당겨서 하얀 천 지붕을 들어 올리고 있어. 바람을 가득 품은 것 같지?"],
      ["normal", "2002년에 여기서 우리나라 경기만 열린 게 아니래요. 다른 나라 팀들도 왔대요!", "@초등학생|오늘 · 문학경기장역|🚇"],
      ["happy", "{name}, 이 경기장으로 오는 길과 월드컵 이야기를 함께 되찾자!"],
    ],
    "sorae-train": [
      ["normal", "1960년대 새벽, 갯벌 위 좁은 철교야. 작은 기차가 덜컹덜컹 다가와."],
      ["surprised", "와, 기차가 장난감처럼 작아! 철길 폭도 엄청 좁아."],
      ["normal", "새우젓 동이 꼭 붙드세요! 철교 건널 땐 좀 흔들려요.", "@열차 차장|1960년대 · 소래역|🚂"],
      ["normal", "이 기차는 처음엔 새우젓이 아니라 다른 걸 실어 나르려고 놓았지. 저 갯벌 옆 하얀 밭에서 나는 거 말이오.", "@열차 차장|1960년대 · 소래역|🚂"],
      ["happy", "{name}, 이 꼬마기차가 언제 생겨서 무엇을 싣고 달렸는지 알아보자!"],
    ],
    "sorae-market": [
      ["normal", "1990년대 말, 해 질 녘 소래 염전이야. 바닥에 하얀 소금꽃이 피었어."],
      ["worried", "올해가 마지막 소금이야. 내년엔 여기가 다른 곳이 된대.", "@늙은 염부|1990년대 말 · 소래 염전|🧂"],
      ["surprised", "마지막이라고요? 그럼 염전은 어떻게 돼요?"],
      ["normal", "소금 대신 다른 게 자라겠지. 갈대랑 새들이 먼저 알고 찾아오더구먼.", "@늙은 염부|1990년대 말 · 소래 염전|🧂"],
      ["happy", "{name}, 염전과 포구가 오늘 어떻게 바뀌었는지 찾아보자!"],
    ],
    "lock-tide": [
      ["worried", "1910년대 제물포 항구야. 물이 쭉 빠져서 배들이 갯벌에 털썩 주저앉았어."],
      ["surprised", "아까는 바다였는데! 바닷물이 어디로 간 거야?"],
      ["normal", "하루 두 번 이렇다네. 물이 들어올 때까지 짐도 못 내리고 기다려야 해.", "@갑문 일꾼|1910년대 · 제물포|⚓"],
      ["normal", "그래서 이렇게 큰 돌로 문을 짓는 거라오. 썰물이 돼도 배가 주저앉지 않게.", "@갑문 일꾼|1910년대 · 제물포|⚓"],
      ["happy", "{name}, 바다에 문을 짓는 까닭과 그 뒤 이야기를 알아보자!"],
    ],
    "lock-elevator": [
      ["surprised", "커다란 콘크리트 통로 안에 화물선 한 척이 들어와 있어. 앞뒤 문이 모두 닫혔네!"],
      ["normal", "바깥 물높이 맞췄습니다. 다음 순서로 갑니다!", "@갑문 운영원|1974년 · 인천항 갑문|📻"],
      ["surprised", "어? 배가 조금씩 위로 올라가고 있어! 아무도 배를 들어 올리지 않는데?"],
      ["normal", "크레인이 아니라오. 잘 보면 배 아래에서 무언가가 달라지고 있지.", "@갑문 운영원|1974년 · 인천항 갑문|📻"],
      ["happy", "{name}, 배가 갑문을 지나는 비밀을 찾아보자!"],
    ],
    "cityhall-move": [
      ["normal", "1985년, 구월동이야. 둘레는 흙먼지 날리는 빈 땅인데 하얀 건물 하나가 새로 섰어."],
      ["surprised", "이 허허벌판에 시청이라니! 이제 동네가 확 바뀌겠네!", "@우체부|1985년 · 구월동|🚲"],
      ["normal", "아저씨, 그럼 그전엔 시청이 어디 있었어요?"],
      ["normal", "항구 가까운 옛 동네, 오래된 건물에 있었지. 편지 배달하러 몇 번 가 봤다네.", "@우체부|1985년 · 구월동|🚲"],
      ["happy", "{name}, 시청이 언제, 어디서 이곳으로 왔는지 알아보자!"],
    ],
    "cityhall-aetteul": [
      ["normal", "2019년 가을, 시청 앞이야. 어? 높은 담장이 있던 자리에 잔디밭이 펼쳐졌어."],
      ["happy", "시청 앞에서 소풍을 다 하네요! 점심시간마다 나오고 싶어요.", "@회사원|2019년 가을 · 인천애뜰|🧺"],
      ["surprised", "예전엔 여기가 담장이랑 주차장이었다고요?"],
      ["normal", "맞아요. 이 마당 이름도 시민들이 직접 정했다던데, 무슨 이름이었더라….", "@회사원|2019년 가을 · 인천애뜰|🧺"],
      ["happy", "{name}, 담장을 허문 마당의 이름과 이야기를 찾아보자!"],
    ],
    "grandpark-mountain": [
      ["normal", "1990년대 봄, 숲이 우거진 산 아래 넓은 호숫가야. 오리배가 둥둥 떠 있어."],
      ["happy", "산 밑에 이렇게 큰 공원이 생기다니, 손주 데리고 또 와야겠네.", "@할머니|1990년대 봄 · 인천대공원|🍱"],
      ["surprised", "할머니, 저 뒤에 보이는 산 이름이 뭐예요?"],
      ["normal", "저 산 말이냐? 할미도 깜빡했구나. 도시락부터 먹고 같이 찾아보자꾸나.", "@할머니|1990년대 봄 · 인천대공원|🍱"],
      ["happy", "{name}, 이 공원이 품은 산과 공원이 생긴 이야기를 알아보자!"],
    ],
    "grandpark-blossom": [
      ["surprised", "4월의 공원이야! 길 양쪽 나무가 분홍빛 터널을 만들었어."],
      ["happy", "꽃잎이 눈처럼 내려요! 솜사탕에도 꽃잎이 붙었어요!", "@꽃길 아이|오늘 · 인천대공원|🌸"],
      ["normal", "사람들이 정말 많다. 오늘 무슨 날이야?"],
      ["happy", "봄마다 여기서 큰 잔치가 열려요! 저쪽에선 공짜로 동물도 볼 수 있어요!", "@꽃길 아이|오늘 · 인천대공원|🌸"],
      ["happy", "{name}, 오늘의 인천대공원을 다시 피워 보자!"],
    ],
    "ara-dream": [
      ["normal", "2012년 5월, 바다와 맞닿은 넓은 물길이야. 오색 풍선이 하늘로 날아올라!"],
      ["happy", "자, 바다에서 한강까지 배로 갑니다! 출발!", "@첫 유람선 선장|2012년 · 정서진|🚢"],
      ["surprised", "잠깐, 원통이고개 일꾼 아저씨 기억나? 바위에 막혀 파다 만 그 물길!"],
      ["normal", "옛사람들이 그토록 바라던 뱃길이라오. 첫 배를 모는 내가 다 떨리는구먼.", "@첫 유람선 선장|2012년 · 정서진|🚢"],
      ["happy", "{name}, 이 뱃길이 어떤 꿈이었는지, 바다 쪽 끝엔 무엇이 있는지 알아보자!"],
    ],
    "ara-sunset": [
      ["normal", "오늘, 해 질 녘 바닷가 광장이야. 가운데가 뻥 뚫린 커다란 조약돌 조형물이 서 있어."],
      ["happy", "구멍 사이로 해가 쏙 들어가요! 여기 노을이 제일 예뻐요.", "@자전거 탄 학생|오늘 · 정서진|🚲"],
      ["surprised", "뱃길 따라 자전거를 타고 왔다고? 얼마나 달린 거야?"],
      ["normal", "한강 쪽에서 출발했어요. 이 광장 이름에도 뜻이 있대요. 동해에 있는 어떤 곳이랑 짝이라던데….", "@자전거 탄 학생|오늘 · 정서진|🚲"],
      ["happy", "{name}, 서쪽 끝 나루의 이름과 뱃길 이야기를 되찾자!"],
    ],
    // 새 랜드마크 (2026-12-13)
    "emig-voyage": [
      ["worried", "1902년 겨울, 제물포 부두야. 사람들이 보따리를 꼭 끌어안고 배를 기다려."],
      ["normal", "어머니, 꼭 돌아올게요! 저 바다 건너 먼 섬에 가면 살길이 열린대요.", "@이민 가는 청년|1902년 · 제물포|🧳"],
      ["surprised", "먼 섬이요? 거기가 어디예요? 배로 얼마나 가요?"],
      ["normal", "바다 건너 아주 멀리래. 가는 길에 더 큰 배로 갈아타고 3주 넘게 간다더라.", "@이민 가는 청년|1902년 · 제물포|🧳"],
      ["happy", "{name}, 이 사람들이 어디로, 어떤 배를 타고 갔는지 알아보자."],
    ],
    "emig-sugarcane": [
      ["surprised", "여기가 하와이야! 키보다 훨씬 큰 풀이 끝도 없이 자라 있어."],
      ["normal", "해가 뜨면 밭에 나가 해가 질 때까지 이 풀을 베지. 손바닥이 다 갈라졌다오.", "@농장 일꾼 아저씨|1900년대 · 하와이|🌾"],
      ["worried", "힘드시겠어요. 집에 가고 싶지 않으세요?"],
      ["happy", "가고 싶고말고. 그래도 번 돈을 모아 고향에 보내고, 여기서 아이들 학교도 세웠단다.", "@농장 일꾼 아저씨|1900년대 · 하와이|🌾"],
      ["happy", "{name}, 먼 섬에서 살아간 사람들의 이야기를 찾아보자."],
    ],
    "landing-tide": [
      ["worried", "1950년 9월, 아직 어두운 인천 앞바다야. 회색 배들이 숨을 죽이고 떠 있어."],
      ["normal", "때가 될 때까지 기다려야 해. 이 바다는 아무 때나 들어갈 수 있는 곳이 아니거든.", "@젊은 선원|1950년 · 인천 앞바다|⚓"],
      ["surprised", "왜요? 바다가 무슨 심술이라도 부려요?"],
      ["normal", "그렇단다. 그래서 날짜도 시간도 바다에 맞춰 정했지. 무사히 끝나서 다들 집에 갔으면 좋겠구나.", "@젊은 선원|1950년 · 인천 앞바다|⚓"],
      ["happy", "{name}, 이 작전이 언제, 왜 이렇게 어려웠는지 알아보자."],
    ],
    "landing-hall": [
      ["normal", "오늘, 청량산 기슭의 기념관이야. 돌 건물 두 채가 계단처럼 층층이 물러나 있어."],
      ["normal", "할아버지는 열아홉 살 때 저 바다에 계셨단다. 이 계단을 오를 때마다 그때가 떠올라.", "@참전용사 할아버지|오늘 · 인천상륙작전기념관|🎖️"],
      ["surprised", "할아버지, 저 장갑차는 바다에서도 달려요?"],
      ["happy", "그렇지! 저런 차를 타고 갯벌을 건넜단다. 어떻게 그럴 수 있는지는 너희가 알아보렴.", "@참전용사 할아버지|오늘 · 인천상륙작전기념관|🎖️"],
      ["happy", "{name}, 이 기념관이 언제 생겼고 무엇을 지키는지 알아보자."],
    ],
    "jayu-first": [
      ["surprised", "1890년대 개항장 언덕 꼭대기야! 서양 사람, 청나라 사람, 조선 사람이 같은 길을 산책해."],
      ["happy", "여기선 어느 나라 사람이든 같이 쉬어 간다오. 이름에도 그 뜻을 담았지.", "@공원지기|1890년대 · 언덕 위 공원|🌳"],
      ["normal", "공원이 뭐예요? 그냥 산이랑 뭐가 달라요?"],
      ["happy", "길을 내고 나무를 심고 의자를 놓아 누구나 쉬도록 꾸민 곳이지. 이 나라에선 여기가 처음이라네.", "@공원지기|1890년대 · 언덕 위 공원|🌳"],
      ["happy", "{name}, 이 공원이 언제, 어떤 이름으로 시작됐는지 알아보자."],
    ],
    "jayu-tower": [
      ["normal", "오늘, 자유공원 꼭대기야. 커다란 뾰족한 날들이 양쪽에서 기울어 있어."],
      ["surprised", "우와, 고개를 젖혀야 끝이 보여! 끝이 서로 닿을 것 같은데 안 닿아."],
      ["happy", "꼭 두 사람이 손을 내밀어 악수하려는 것 같지 않아?", "@산책하는 할머니|오늘 · 자유공원|👵"],
      ["normal", "이 탑은 오래전 두 나라가 맺은 약속을 기념한대."],
      ["happy", "{name}, 어떤 약속인지, 탑이 어떤 모양인지 알아보자."],
    ],
    "daebul-guest": [
      ["surprised", "1890년대 제물포야! 3층짜리 서양식 건물에 흰 발코니가 달렸어."],
      ["happy", "어서 오십시오! 먼 바다를 건너오셨으니 오늘 밤은 푹 쉬셔야지요.", "@호텔 일꾼|1890년대 · 대불호텔|🧳"],
      ["normal", "손님들이 왜 바로 서울로 안 가고 여기서 자요?"],
      ["normal", "허허, 그건 너희가 알아맞혀 보렴. 배에서 내리면 다들 여기 먼저 들른단다.", "@호텔 일꾼|1890년대 · 대불호텔|🧳"],
      ["happy", "{name}, 이 호텔이 어떤 곳이었는지 알아보자!"],
    ],
    "daebul-glass": [
      ["normal", "오늘의 전시관이야. 어? 1층 바닥 한가운데가 유리로 돼 있어!"],
      ["happy", "여러분 발밑을 보세요. 오래전 호텔이 서 있던 자리예요.", "@전시관 해설사|오늘 · 대불호텔전시관|🔍"],
      ["surprised", "진짜 옛날 벽돌이 보여요! 근데 호텔은 왜 없어졌어요?"],
      ["normal", "호텔은 오래전에 사라졌어요. 왜 사라졌는지, 그리고 발밑에 무엇이 있는지 찾아볼래요?", "@전시관 해설사|오늘 · 대불호텔전시관|🔍"],
      ["happy", "{name}, 호텔이 어떻게 바뀌어 왔는지 알아보자!"],
    ],
    "sinpo-veg": [
      ["surprised", "1900년대 장터야. 광주리에 처음 보는 채소가 가득해! 빨갛고 동그란 건 뭐지?"],
      ["happy", "이건 바다 건너 고향에서 씨앗을 가져와 키운 거라오. 이름이 뭔지 맞혀 보시오!", "@바다 건너온 농부|1900년대 · 신포 장터|🥕"],
      ["normal", "처음 보는 것뿐이에요! 이걸 어떻게 먹어요?"],
      ["happy", "날로도, 볶아서도 먹지. 한번 드셔 보시오!", "@바다 건너온 농부|1900년대 · 신포 장터|🥕"],
      ["happy", "{name}, 이 장터에 어떤 사람들이 어떤 채소를 팔았는지 알아보자!"],
    ],
    "sinpo-name": [
      ["happy", "오늘의 신포국제시장이야! 둥근 아치 지붕 아래로 맛있는 냄새가 가득해."],
      ["happy", "어서 오너라! 여기는 옛날부터 여러 나라 손님이 오던 시장이야. 그래서 이름에 '국제'가 붙었지.", "@가게 할머니|오늘 · 신포국제시장|👵"],
      ["surprised", "저기 줄이 엄청 길어요! 다들 뭘 사려고 기다려요?"],
      ["normal", "달콤 짭짤한 이 시장 명물이지. 뭔지는 줄 끝에 가 보면 알 거야.", "@가게 할머니|오늘 · 신포국제시장|👵"],
      ["happy", "{name}, 시장 이름이 언제 바뀌었는지, 지금 어떤 곳이 됐는지 알아보자!"],
    ],
    "artp-warehouse": [
      ["normal", "1948년, 바닷가 창고 거리야. 벽돌 창고마다 짐 꾸러미가 천장까지 쌓였어."],
      ["happy", "어이, 비켜라! 짐 들어간다! 이 창고가 꽉 차야 배가 떠나지.", "@창고지기|1948년 · 개항장 창고|📦"],
      ["surprised", "아저씨, 이 창고는 언제까지 짐을 쌓아요?"],
      ["normal", "글쎄다, 배가 드나드는 한 쭉 그렇겠지. 설마 여기서 그림을 그리고 노래를 하겠니? 허허.", "@창고지기|1948년 · 개항장 창고|📦"],
      ["happy", "{name}, 이 창고가 나중에 어떻게 바뀌는지 알아보자!"],
    ],
    "artp-residency": [
      ["normal", "오늘로 왔어. 창고 지붕 아래 넓은 작업실이야. 물감 냄새가 나!"],
      ["happy", "어서 와요. 나는 이 작업실에서 그림을 그리는 화가예요.", "@화가|오늘 · 인천아트플랫폼|🖌️"],
      ["surprised", "창고였던 곳에서 그림을 그려요?"],
      ["happy", "그럼요. 지붕이 높아서 큰 그림도 그릴 수 있어요. 저 오래된 벽돌 건물은 우리보다 훨씬 나이가 많답니다.", "@화가|오늘 · 인천아트플랫폼|🖌️"],
      ["happy", "{name}, 예술가들이 여기 머무는 까닭과 가장 오래된 건물 이야기를 찾아보자!"],
    ],
    "peace-view": [
      ["normal", "오늘, 강화도 가장 북쪽 전망대야. 창밖으로 넓은 바다… 아니, 강물과 바닷물이 만나는 곳이래."],
      ["happy", "얘들아, 망원경으로 저 건너를 봐. 들판이랑 마을이 보이지?", "@할머니|오늘 · 강화평화전망대|👵"],
      ["surprised", "우와, 이렇게 가까운데 저기가 다른 나라처럼 갈 수 없는 곳이에요?"],
      ["normal", "그렇단다. 저 들판이 이 할미의 어머니가 나고 자란 곳이야. 어머니는 평생 저쪽을 그리워하셨지.", "@할머니|오늘 · 강화평화전망대|👵"],
      ["happy", "{name}, 바다 건너 보이는 땅이 어디인지, 얼마나 가까운지 알아보자."],
    ],
    "peace-bow": [
      ["worried", "이른 아침이야. 전망대 망배단에 할아버지 한 분이 상을 차리고 계셔."],
      ["normal", "어머니, 올해도 이 아들이 왔습니다. 저 바다만 건너면 되는데….", "@할아버지|아침 · 망배단|🙇"],
      ["worried", "할아버지는 해마다 이맘때 이곳에 오신대."],
      ["normal", "얘야, 고향은 눈 감으면 더 잘 보인단다. 그래서 해마다 여기 와서 인사를 하지.", "@할아버지|아침 · 망배단|🙇"],
      ["happy", "{name}, 이 제단이 무엇인지, 누가 언제 찾아오는지 알아보자."],
    ],
    "asiad-games": [
      ["surprised", "2014년 9월, 경기장 하늘에 불꽃이 펑펑 터져! 큰 잔치가 열렸어."],
      ["happy", "어서 와요! 아시아 45개 나라 선수들이 인천에 모였어요.", "@자원봉사자 누나|2014년 · 아시아드주경기장|🙋"],
      ["surprised", "깃발이 정말 많아요! 저 하얀 지붕은 모양이 참 신기해요."],
      ["happy", "잘 봤네! 그 지붕에도 이야기가 숨어 있어요.", "@자원봉사자 누나|2014년 · 아시아드주경기장|🙋"],
      ["happy", "{name}, 이 경기장에서 열린 잔치와 지붕의 비밀을 알아보자!"],
    ],
    "asiad-seats": [
      ["normal", "오늘의 경기장이야. 어? 한쪽은 관중석이 있고, 다른 쪽은 텅 비어 있어."],
      ["happy", "저 텅 빈 쪽 좀 봐. 큰 대회 때는 저기에도 사람들이 가득했대.", "@엄마|오늘 · 아시아드주경기장|👩"],
      ["surprised", "그럼 그 많던 자리는 다 어디 갔어요?"],
      ["normal", "글쎄, 그렇게 많은 사람이 오는 날은 몇 번 없잖아. 무슨 일이 있었는지 알아볼까?", "@엄마|오늘 · 아시아드주경기장|👩"],
      ["happy", "{name}, 관중석이 왜, 얼마나 줄었는지 알아보자!"],
    ],
    // 새 랜드마크 (2026-12-13)
    "daeryong-refuge": [
      ["worried", "1950년대 교동도야. 바다 건너에서 배를 타고 온 사람들이 길가에 짐을 풀고 있어."],
      ["normal", "고향이 바로 저 바다 건너야. 금방 돌아갈 줄 알고 몸만 나왔지.", "@아주머니|1950년대 · 교동도|🧺"],
      ["surprised", "그럼 여기에 왜 가게를 지으세요?"],
      ["happy", "먹고살아야 하니까. 기왕이면 눈에 익은 모양으로 꾸며야지. 이발소는 저기, 떡 방앗간은 여기!", "@아주머니|1950년대 · 교동도|🧺"],
      ["happy", "{name}, 이 시장이 어떻게 생겨났는지 알아보자."],
    ],
    "daeryong-bridge": [
      ["normal", "오늘의 대룡시장이야. 낮은 가게들이 다닥다닥 붙어 있고, 전깃줄이 골목 위로 얽혀 있어."],
      ["happy", "어서 오너라, 꼬마 손님들. 옛날 이발소는 처음 보지?", "@이발소 할아버지|오늘 · 대룡시장|💈"],
      ["surprised", "네! 의자도 거울도 진짜 옛날 거예요. 여기까지 차를 타고 왔어요."],
      ["normal", "허허, 예전엔 오가기가 참 힘들었어. 다리가 놓이고 나서야 이렇게 손님이 많아졌지.", "@이발소 할아버지|오늘 · 대룡시장|💈"],
      ["happy", "{name}, 섬과 육지를 이은 다리 이야기를 찾아보자!"],
    ],
    "muui-deck": [
      ["normal", "오늘, 무의도 바닷가야. 붉은 바위 절벽 아래 바다 위로 나무 길이 이어져."],
      ["surprised", "발밑이 바다야! 파도 소리가 바로 아래에서 들려."],
      ["happy", "저 바위 좀 봐! 커다란 굴이 뚫려 있네. 누가 저렇게 만들었을까?", "@아빠|오늘 · 무의도|👨"],
      ["normal", "망치로 판 건 아닐 텐데…."],
      ["happy", "{name}, 이 바다 위 길과 바위 이야기를 알아보자!"],
    ],
    "muui-tide": [
      ["surprised", "바다 한가운데 모래 길이 생겼어! 아까는 분명 물이 찰랑였는데…."],
      ["normal", "잠깐! 건너기 전에 확인할 게 있어요. 오늘은 오후 세 시부터 물이 차요.", "@해양경찰관|오늘 · 무의도|⛑️"],
      ["worried", "물이 차면… 어떻게 돼요?"],
      ["normal", "길이 바다에 잠겨서 섬에 갇혀요. 그래서 해양경찰이 구조하러 간 일도 있었답니다.", "@해양경찰관|오늘 · 무의도|⛑️"],
      ["happy", "{name}, 바다가 열어 주는 이 길을 안전하게 건너는 법을 알아보자."],
    ],
  },

  // 미션을 풀고 난 뒤 이어지는 짧은 이야기 (2026-12-03 추가). 키 = 미션 id
  after: {
    // 사건 속으로 (2026-12-03)
    "ev-1866": [
      ["happy", "사건 카드 '병인양요 · 정족산성 전투'를 얻었어!"],
      ["normal", "약한 무기로도 지혜를 모아 지켜 낸 산성이야. 그래도 빼앗긴 책들이 돌아오기까지는 145년이 걸렸어."],
      ["normal", "외규장각 책들을 지키던 사람들도 강화 나루의 불빛을 보며 밤을 새웠겠지. 아란이의 섬이 또 한 번 버텨 냈어."],
    ],
    "ev-1871": [
      ["worried", "광성보의 깃발은 내려갔지만, 끝까지 싸운 사람들의 이름은 남았어."],
      ["happy", "사건 카드 '신미양요 · 광성보 전투'를 얻었어. 광성보에 가면 신미순의총에 꼭 인사하자."],
    ],
    "ev-1876": [
      ["worried", "강화도에서 맺은 조약이 결국 인천의 문을 열게 했어. 좋은 일과 아픈 일이 함께 시작된 거야."],
      ["happy", "사건 카드 '강화도 조약'을 얻었어! 이제 개항장 이야기와 이어 볼 수 있어."],
    ],
    "ev-1883": [
      ["happy", "사건 카드 '제물포 개항'을 얻었어! 돌이가 부두에서 손을 흔들어."],
      ["normal", "작은 어촌이 세계로 열린 해. 지금 개항장 거리의 이야기는 모두 여기서 시작됐어."],
      ["happy", "그때 돌이가 들고 있던 등, 어디서 왔는지 궁금하지? 강화와 개항장의 기억을 모두 찾으면 알 수 있어."],
    ],
    "ev-1899": [
      ["happy", "칙칙폭폭! 사건 카드 '경인선 개통'을 얻었어!"],
      ["normal", "걸어서 아침부터 밤까지 꼬박 걸리던 길이 기차로 1시간 40분쯤이 됐어. 지금 우리가 타는 지하철 1호선도 이 길 위를 달려."],
      ["normal", "돌이가 모은 돈으로 첫 기차표를 산 것도 이 무렵이야. 돌이의 인물 이야기 '첫 기차표'에서 다시 만나 봐."],
    ],
    "ev-1902": [
      ["worried", "떠나는 사람도, 보내는 사람도 눈물이 났을 거야."],
      ["happy", "사건 카드 '하와이 첫 이민'을 얻었어. 월미도 한국이민사박물관에서 그 사람들의 이야기를 더 만날 수 있어."],
      ["worried", "그 배에 돌이가 등을 건네준 부두 아이도 타고 있었대. 그 아이는 떠나기 전에 등을 누구에게 맡겼을까?"],
    ],
    "ev-1903": [
      ["happy", "첫 불빛이 바다를 비췄어! 사건 카드 '팔미도 등대 첫 점등'을 얻었어."],
      ["normal", "이 불빛은 47년 뒤 다시 한번 아주 중요한 신호가 돼. 그 이야기도 찾아볼래?"],
      ["surprised", "첫 불을 켜는 아저씨 손에 작은 등이 하나 더 들려 있었어. 등불의 계보 '하와이로 떠나는 날'을 찾아봐."],
    ],
    "ev-1950": [
      ["normal", "사건 카드 '인천상륙작전'을 얻었어."],
      ["worried", "등대 불빛 하나가 큰 흐름을 바꿨지만, 그 뒤에는 다치고 집을 잃은 사람들도 많았어. 평화를 지키는 마음, 꼭 기억하자."],
      ["normal", "팔미도 아저씨가 '마지막 당번' 날 기다리던 사람들이 바로 이 사람들이었어."],
    ],
    // 새 미니게임 보너스 미션 (2026-12-03)
    "songdo-word": [
      ["happy", "미, 추, 홀! 이름을 부르자 문학산 쪽에서 작은 불빛이 반짝였어."],
      ["normal", "지금도 '미추홀구'라는 이름으로 남아 있대. 아주 오래된 이름이 오늘까지 이어져 있는 거야."],
    ],
    "port-word": [
      ["happy", "'제물포' 글자가 안내판에 딱 붙었어! 할아버지가 그 이름을 소리 내어 읽으며 웃으셔."],
      ["normal", "제물포구락부, 제물포역… 동네 곳곳에 옛 이름이 숨어 있으니 찾아봐!"],
    ],
    "ganghwa-word": [
      ["normal", "외규장각 현판이 다시 걸렸어. 책지기 아저씨가 텅 빈 서가를 오래 바라보셔."],
      ["happy", "그 책들은 145년 만인 2011년에 우리나라로 돌아왔대. 기다림이 끝난 거야!"],
    ],
    "yeongjong-word": [
      ["happy", "일지에 '팔미도'라는 이름이 또렷하게 돌아왔어!"],
      ["normal", "등대 일지를 덮으며 아저씨가 말씀하셨어. '이름이 있어야 불빛도 길을 잃지 않는단다.'"],
    ],
    "bupyeong-word": [
      ["worried", "'조병창'. 이름을 되찾자 순이 어머니가 조용히 고개를 끄덕이셨어."],
      ["normal", "아픈 이름도 기억해야 해. 그래야 이곳이 다시 시민의 땅으로 돌아온 게 얼마나 소중한지 알 수 있으니까."],
    ],
    "songdo-puzzle": [
      ["happy", "수로가 쭉 이어진 사진이 완성됐어! 선장님이 뱃고동을 뿌우 울려 주셨어."],
      ["normal", "바다를 도시 한가운데로 끌어온 공원, 이제 그림으로도 기억할 수 있어."],
    ],
    "port-puzzle": [
      ["happy", "무지개 돌문이 다시 섰어! 석공 아저씨가 돌을 쓰다듬으며 웃으셔."],
      ["normal", "바위를 손으로 쪼아 만든 길이 100년 넘게 사람들을 이어 주고 있어."],
    ],
    "ganghwa-puzzle": [
      ["happy", "둥근 단 위에 네모난 단! 참성단 그림이 다시 맞춰졌어."],
      ["normal", "지금도 전국체전 성화를 이 제단에서 피운대. 아주 오래된 불씨가 오늘까지 이어지는 거야."],
    ],
    "yeongjong-puzzle": [
      ["happy", "등대 그림이 맞춰지자 꼭대기 불빛이 깜박였어!"],
      ["normal", "아이가 그림을 꼭 안고 말했어. '아버지 불빛이 오늘도 배들을 지켜 줘요.'"],
    ],
    "bupyeong-puzzle": [
      ["happy", "붉은 벽돌 건물 그림이 다 맞춰졌어. 운동장에서 아이들 웃음소리가 들려."],
      ["normal", "닫힌 담장 안의 시간도, 열린 오늘의 시간도 모두 부평의 기억이야."],
    ],
    "songdo-year": [
      ["happy", "철컥! 금고 안에서 2009년 개장식 사진이 나왔어."],
      ["normal", "같은 해 송도에서 인천세계도시축전도 열렸대. 바다를 메운 땅에 처음 사람들이 모인 해야."],
    ],
    "port-year": [
      ["happy", "1883! 금고가 열리자 돌이가 환호했어."],
      ["normal", "그해부터 낯선 배와 사람, 물건이 이 항구로 들어왔대. 인천이 세계와 처음 악수한 해야."],
    ],
    "ganghwa-year": [
      ["normal", "1866. 금고 안에는 정족산성에서 싸운 사람들의 이름이 적힌 쪽지가 있었어."],
      ["normal", "군사 아저씨가 쪽지를 품에 넣으며 말했어. '잊지 않아 줘서 고맙다.'"],
    ],
    "yeongjong-year": [
      ["happy", "2001! 금고에서 첫 비행기 탑승권 모형이 나왔어."],
      ["normal", "섬과 섬 사이 바다를 메워 만든 공항에서, 하루에도 수많은 비행기가 세계로 날아간대."],
    ],
    "bupyeong-year": [
      ["happy", "2019! 금고 안에는 손주들이 그린 '열린 담장' 그림이 들어 있었어."],
      ["worried", "순이 할머니가 그림을 보며 눈물을 훔치셨어. 2023년에는 남은 땅까지 모두 돌아왔대."],
    ],
    "neung-envoy": [
      ["happy", "바람이 바뀌자 배가 미끄러지듯 바다로 나갔어! 나루 소년이 손을 힘껏 흔들어."],
      ["normal", "백제 사신들은 고구려에 막힌 육지 길 대신, 이 한나루에서 배를 타고 바다를 건넜대."],
      ["surprised", "미추홀 사람들은 산 위에서 바다를 내려다보기만 한 게 아니라, 이 나루에서 세상과 이어졌던 거야."],
      ["worried", "그런데 지금 이곳은 어떻게 됐을까? 저 넓은 바다가 아직 그대로일까?"],
    ],
    "park-sea": [
      ["happy", "미국 뉴욕의 센트럴파크에서 생각을 따와 2009년에 문을 열었대."],
      ["normal", "바닷물을 끌어온 수로가 약 1.8km야. 걸어서 20~30분쯤 걸리는 우리나라 첫 해수공원이지."],
      ["normal", "선장님이 뱃머리를 돌리며 웃으셨어. '내 배 이름도 한번 맞혀 볼래요?'"],
      ["happy", "물에 젖어 흩어진 사진과 관리실 금고가 있대! 보너스 미션 '조각난 바다 공원', '바다 공원의 생일'이 열렸어."],
    ],
    "citymuseum-floors": [
      ["happy", "인천이 작은 항구에서 큰 도시로 자라 온 역사가 층마다 쌓여 있었어."],
      ["normal", "1층 근대도시관, 2층 인천모형관, 3층은 송도·영종·청라, 인천경제자유구역 모형관이야."],
      ["normal", "이 건물은 2009 인천세계도시축전 때 지은 건물이래. 버리지 않고 새 쓰임을 준 거야."],
      ["surprised", "그런데 전시실 구석에 오래된 사진엽서가 있어. '송도'라고 적힌 바닷가 사진이야. 어디일까?"],
    ],
    "songdo-bridge": [
      ["happy", "인천대교였구나! 송도국제도시와 영종국제도시가 긴 다리 하나로 이웃이 됐어."],
      ["normal", "주탑에서 비스듬히 내린 줄이 다리를 붙잡는 사장교래. 하프 줄마다 다 할 일이 있었네."],
      ["normal", "기술자 아저씨가 난간을 툭툭 치며 웃었어. '이제 사람들이 건너오기만 하면 돼요.'"],
      ["surprised", "다리를 건너온 사람들이 송도에 모여들어. 그런데 저 빌딩 사이로 뭔가 반짝여. 뭘까?"],
    ],
    "songdo-water": [
      ["surprised", "서해에서 끌어온 바닷물이었어! 바닷물이 도시 한가운데를 흐르다니."],
      ["normal", "관리인 아저씨가 그러셨어. '이 땅이 원래 어떤 곳이었는지 생각해 보렴.' 무슨 뜻일까?"],
      ["worried", "등불이 자꾸 더 옛날 쪽으로 기울어. 짠 내를 따라가면 누군가 기다리고 있을 것 같아."],
    ],
    "gtower-ifez": [
      ["happy", "지도 위 동그라미 세 개가 진짜 도시가 됐어! G타워는 그 도시들을 이끄는 곳이야."],
      ["normal", "아까 그 아저씨도 지금쯤 저 창문 어딘가에서 일하고 있을까?"],
      ["normal", "그런데 이 탑, 올려다보면 목이 아플 만큼 높아. 몇 층이나 될까?"],
    ],
    "tribowl-symbols": [
      ["happy", "셋(Tri)과 그릇(Bowl)! 커다란 그릇 세 개가 송도, 영종, 청라였구나."],
      ["normal", "세 곳 모두 경제자유구역이야. 도시 셋이 물 위에 나란히 앉아 있는 셈이지."],
      ["normal", "해설사님이 싱긋 웃으셨어. '이 그릇을 어떻게 세웠는지 알면 깜짝 놀랄걸.'"],
      ["surprised", "그릇이 물 위에 둥실 떠 있는 비밀, 다음에 꼭 풀어 보자."],
    ],
    "posco-height": [
      ["surprised", "68층, 305m라니! 꼭대기에서 보면 갯벌도 다리도 다 보이겠다."],
      ["normal", "사무실용 건물이라 한 층이 높대. 그래서 층수가 더 많은 집 건물보다도 키가 커."],
      ["happy", "구경꾼이 '내 그럴 줄 알았지!' 하며 손뼉을 쳤어. 사실 아무것도 안 맞혔으면서."],
      ["normal", "하늘에 닿은 이 탑에는 또 하나의 기록이 숨어 있대. 마저 찾아보자."],
    ],
    "museum-pages": [
      ["happy", "하얀 두루마리 종이를 펼친 모양이었어! 글자가 쓰이는 바탕, 종이를 닮은 거야."],
      ["normal", "공원 위로 우뚝 솟지 않고 낮게 펼친 것도, 공원의 자연과 잘 어울리게 하려는 마음이래."],
      ["normal", "설계자님이 모형을 쓰다듬으며 말했어. '이 안에 세상 글자들이 다 모일 거예요.'"],
      ["surprised", "세상 글자들이라니, 어떤 글자들이 모였을까? 박물관이 문을 여는 날로 가 보자!"],
    ],
    "art-hands": [
      ["happy", "지휘자의 손을 닮은 공연장이었어! 그래서 손 모양이 낯익었구나."],
      ["normal", "지휘자는 여러 악기의 빠르기와 셈여림을 하나로 맞춰. 손짓 하나로 수십 명이 한 숨을 쉬는 거야."],
      ["normal", "앞에서 길을 비추는 사람이 있으면 뒤따르는 사람이 안 넘어지는 것처럼 말이야."],
      ["surprised", "앗, 공연이 끝났는데 텅 빈 홀에 소리가 아직 맴돌아. 이 홀은 어떻게 지은 걸까?"],
    ],
    "flat-ramsar": [
      ["happy", "2014년, 송도 갯벌은 람사르 습지가 됐어. 세계가 함께 지키는 습지라는 뜻이야."],
      ["normal", "도시를 만들려고 바다를 메우고, 남은 갯벌만큼은 보호지역으로 지키기로 한 거래."],
      ["normal", "할머니가 그러셨지. '여기가 어찌 될지…' 이제 대답해 드릴 수 있어. 조금은 남았다고요."],
      ["surprised", "쉿, 저기 하얀 새들이 날아와! 부리가 좀 이상하게 생겼어. 누구인지 알아보자."],
    ],
    "munhak-michu": [
      ["happy", "미추홀! 비류가 문학산 아래 세웠다고 전해지는 나라 이름이야."],
      ["surprised", "그리고 내 이름 '미추'가 바로 여기서 왔어. 가슴이 두근두근해."],
      ["worried", "그런데 이 산꼭대기에는 오랫동안 아무도 오를 수 없었대. 왜 그랬을까?"],
      ["happy", "안개 속에 반짝이는 글자 조각이 떠다녀! 보너스 미션 '잃어버린 옛 이름'이 열렸어."],
    ],
    "port-open": [
      ["happy", "개항은 다른 나라 배가 드나들게 항구를 여는 일이야. 1883년, 그 문이 바로 이 부두에서 열렸어."],
      ["normal", "돌이가 날마다 새 배를 보고 놀란 까닭을 알겠지? 온 세상이 배를 타고 찾아온 셈이니까."],
      ["worried", "그런데 돌이가 든 그 등이 자꾸 눈에 밟혀. 왠지 낯설지가 않아."],
      ["normal", "새 물건과 함께 걱정도 들어왔대. 이 항구에 다음으로 무엇이 달려왔는지 보자."],
      ["happy", "부두 쪽에서 떨어진 글자 조각과 잠긴 금고를 봤어! 보너스 미션 '항구의 옛 이름', '항구가 열린 해'가 열렸어."],
    ],
    "port-rail": [
      ["surprised", "경인선! 인천과 서울을 잇는 우리나라 첫 철도였어. 걸어서 아침부터 밤까지 꼬박 걸리던 길을 1시간 40분쯤이면 간대!"],
      ["happy", "돌이가 기차 꽁무니를 따라 뛰어가. 할아버지는 아직도 귀를 막고 계시네."],
      ["worried", "하지만 철도를 놓을 권리는 다른 나라가 가져갔대. 편리함 뒤에 아쉬움도 있었어."],
      ["normal", "저기 항구 위 언덕에서 사람들이 뭔가를 꾸미고 있어. 올라가 보자."],
    ],
    "club-social": [
      ["happy", "인천에 살던 외국인들이 모여 차를 마시고 이야기하던 곳이었구나. '구락부'가 클럽이라니 재밌지?"],
      ["normal", "돌이가 들은 '땡큐'도 저 안에서 날마다 오갔겠다."],
      ["normal", "이 언덕은 조계 안에 있었대. 외국인이 모여 살며 자기 나라 법의 보호를 받던 구역 말이야."],
      ["worried", "그런데 조계가 하나가 아니었다는데… 돌이야, 그 경계가 어디야?"],
    ],
    "jajang-origin": [
      ["happy", "짜장면이었어! 바다 건너온 음식이 우리 입맛에 맞게 바뀐 거래. 냄새만 맡아도 배고파."],
      ["normal", "옛 중국 음식점 '공화춘' 건물은 지금 짜장면박물관이 됐어."],
      ["normal", "부대찌개처럼, 서로 다른 문화가 만나면 새 음식이 태어나기도 해."],
      ["normal", "그런데 음식점 아저씨는 어디에서 왔을까? 아저씨 고향 이야기를 들어 보자."],
    ],
    "dapdong-brick": [
      ["happy", "붉은 벽돌로 쌓은 성당이었어! 앞쪽에 종탑 세 개가 나란히 서 있네."],
      ["normal", "둥근 아치와 두꺼운 벽, 이런 모양을 로마네스크 양식이라고 해."],
      ["normal", "일꾼 아저씨 어깨가 빠질 만했지. 저 벽돌이 다 사람 손으로 올라간 거니까."],
      ["worried", "그런데 이 성당, 세월이 흐르며 모습이 바뀌었대. 시간을 앞으로 돌려 볼까?"],
    ],
    "museum-bank": [
      ["normal", "옛 일본 제1은행 인천지점이었어! 항구를 드나드는 돈이 이 돌집을 거쳐 갔구나."],
      ["normal", "개항 초기엔 항구로 들어오는 물건에 붙는 세금, 관세도 여기서 다뤘대."],
      ["worried", "상인 아저씨가 '꼭 거쳐야 한다'던 말, 이제 알겠어. 남의 나라 은행을 거쳐야 장사가 됐던 거야."],
      ["normal", "이 은행 건물, 지금은 전혀 다른 일을 하고 있대. 무슨 일일까?"],
    ],
    "hongye-rainbow": [
      ["happy", "'홍예'는 무지개라는 뜻! 화강암을 쌓아 만든 무지개 돌문이야."],
      ["normal", "항구 쪽과 경인철도 역 쪽을 이어 줘서 언덕 너머가 금방이 됐대. 지금의 동인천역 쪽이야."],
      ["worried", "그런데 이 문을 만들던 때의 이야기에는 아픈 사연도 있대. 함께 알아보자."],
      ["happy", "홍예문 돌이 그림 조각처럼 흩어졌어! 보너스 미션 '조각난 무지개 문'이 열렸어."],
    ],
    "statue-landing": [
      ["worried", "1950년 9월 15일, 국군과 유엔군이 이 바다로 들어왔어. 인천상륙작전이야."],
      ["normal", "갯벌 때문에 어려운 바다였지만, 팔미도 등대가 그 길을 비췄지."],
      ["normal", "적의 뒤쪽을 끊어서 서울을 되찾는 발판이 됐대. 전쟁의 흐름이 바뀐 거야."],
      ["worried", "그래도 그 뒤에는 다치고 집을 잃은 사람들도 많았어. 그 마음도 함께 기억하자."],
      ["normal", "몇 해 뒤, 이 일을 기억하려고 언덕 위 공원에 동상을 세웠대. 그 공원으로 가 보자."],
    ],
    "paeru-gate": [
      ["happy", "이 문은 패루, 마을이나 거리 입구를 알리는 중국식 문이야."],
      ["normal", "현판의 '중화가'는 중국 사람들의 거리라는 뜻이래. 문을 지나면 차이나타운이야!"],
      ["normal", "안녕! 우리 가게 저 안쪽에 있어. 우리 할아버지의 할아버지가 바다 건너 여기 와서 가게를 열었대.", "@가게 아이|오늘 · 차이나타운|🏮"],
      ["normal", "할아버지의 할아버지는 언제, 어떻게 이 골목에 왔을까? 처음으로 가 보자."],
    ],
    "station-first": [
      ["happy", "기적 소리가 울렸어! 우리나라 첫 철도 경인선의 개통식이 바로 이 인천역에서 열렸어."],
      ["normal", "처음엔 인천에서 노량진까지 달렸대. 걸어서 아침부터 밤까지 꼬박 걸리던 길이 1시간 40분쯤으로 줄었지."],
      ["happy", "돌이가 모자를 벗어 흔들고 있어. 저 아이 꿈이 기차 꽁무니를 따라 달려가."],
      ["normal", "우리나라 첫 기차가 출발한 이 역, 그 뒤로 어떻게 됐을까?"],
    ],
    "wolmi-view": [
      ["happy", "월미산 꼭대기였어! 108m 산 위에 23m 전망대니까, 더하면 바다에서 약 131m 높이야."],
      ["normal", "전망대는 높은 곳에서 멀리 내려다보는 곳이지. 인천항, 인천대교, 서해의 섬과 노을까지 다 보여."],
      ["worried", "그런데 이 아름다운 산에도 오래 닫혀 있던 시간이 있었대."],
      ["normal", "안내원 아저씨가 산길 쪽을 가리켰어. 그 길이 다시 열리던 날로 가 보자."],
    ],
    "dstation-name": [
      ["normal", "옛 이름은 축현역, 지금은 동인천역! 1899년 경인선이 개통할 때 함께 문을 열었대."],
      ["normal", "'축현'은 싸리재라는 고개 이름을 한자로 옮긴 거야. 돌이가 말한 그 고개구나."],
      ["happy", "이름은 바뀌어도 장터로 향하는 사람들 발걸음은 그대로야."],
      ["normal", "이 역 앞이 그 뒤로 어떻게 바뀌었는지 보러 가자."],
    ],
    "naedong-first": [
      ["normal", "1890년 코르프 주교가 세운, 우리나라 첫 성공회 성당이었어."],
      ["worried", "그런데 처음 성당은 6·25 전쟁 때 부서졌대. 지금 성당은 1956년에 돌로 다시 지은 거야."],
      ["normal", "돌이가 짐을 날라 주던 그 자리에, 더 단단한 돌 성당이 선 거지."],
      ["normal", "선교사가 말한 '아픈 사람을 보살필 곳'은 어떻게 됐을까? 이듬해로 가 보자."],
    ],
    "hwadojin-fort": [
      ["worried", "화도진은 1879년에 쌓은 진지야. 외국 배가 인천 앞바다를 거쳐 한양으로 오는 걸 막으려고."],
      ["normal", "저 배가 어디로 가는지 똑똑히 봐 둬라! 눈을 떼지 마라!", "@군사|1879년 · 화도진|🛡️"],
      ["normal", "뱃사공 할아버지도 노를 저어 서둘러 지나갔어. 바다가 조용하지 않던 때야."],
      ["surprised", "그런데 몇 해 뒤, 이곳에서 낯선 나라와 약속을 맺는 일이 벌어졌대! 무슨 일인지 보자."],
    ],
    "baedari-books": [
      ["happy", "배다리는 헌책방 골목이었어! 누군가 읽던 책을 싸게 다시 파는 곳이야."],
      ["normal", "새 책 사기 어렵던 시절, 학생들은 여기서 교과서와 참고서를 싼값에 구했대. 그 형도 참고서를 안고 뛰어갔어."],
      ["normal", "다 읽으면 다시 팔고, 또 다른 책을 사 가고. 책이 사람에서 사람으로 건너가."],
      ["surprised", "그런데 바다도 안 보이는데 왜 '배다리'일까? 이름의 비밀을 찾아보자."],
    ],
    "school-first": [
      ["happy", "1907년, 인천공립보통학교로 문을 열었어. 지금의 창영초등학교야!"],
      ["normal", "붉은 벽돌로 지은 옛 교실 건물은 지금도 남아 있대."],
      ["happy", "저 까만 판에 하얀 글씨가 써져! 신기하다!", "@아이|1907년 · 창영학교|📖"],
      ["worried", "몇 해 뒤, 이 학교 학생들이 아주 큰 용기를 냈대. 그날로 가 보자."],
    ],
    "moon-village": [
      ["normal", "달동네는 달이 가깝게 보일 만큼 높은 산비탈에 집이 빽빽이 들어선 동네야."],
      ["worried", "6·25 전쟁 피란민과 일자리를 찾아 도시로 온 사람들이 모여 살았대. 살림은 넉넉하지 않았지."],
      ["normal", "물지게 아이 어깨는 무거웠지만, 이웃이 건넨 고구마는 따뜻했을 거야."],
      ["normal", "이 동네의 기억은 박물관이 되어 남았대. 함께 가 보자."],
    ],
    "ganghwa-capital": [
      ["worried", "고려는 몽골군을 피해 수도를 이 섬, 강화도로 옮겼어. 말 타고 싸우는 군대도 바다는 어쩌지 못했거든."],
      ["normal", "아란이 아버지의 배가 쉴 새 없이 오갔지. 그렇게 1232년부터 1270년까지 이 섬에서 버텼대."],
      ["normal", "아란이가 손을 흔들어. 등불이 물 위에 길게 비쳐. 저 불빛, 어디서 본 것 같은데…"],
      ["happy", "부서진 현판과 녹슨 금고가 강화도 어딘가에서 우리를 기다려. 보너스 미션 '왕실 도서관의 이름', '프랑스 배가 온 해'가 열렸어."],
    ],
    "ganghwa-altar": [
      ["normal", "참성단. 단군이 하늘에 제사를 지내려고 쌓았다고 전해지는 제단이래."],
      ["happy", "지금도 개천절이면 제사를 지내고, 전국체육대회 성화도 여기서 붙인대. 내 등불이랑 비슷하네!"],
      ["normal", "하늘에 가장 가까운 곳에서 사람들은 무엇을 빌었을까? 아란이도 배 위에서 이 산을 올려다봤을까?"],
      ["worried", "그런데 등불이 바다 쪽으로 기울어. 섬 어딘가에서 귀한 것이 위험에 처한 것 같아."],
    ],
    "dolmen-tomb": [
      ["surprised", "이 큰 돌은 무덤이었어! 청동기 시대 사람들이 마을을 이끈 사람을 위해 세운 거래."],
      ["normal", "수십 톤짜리 돌을 옮기려면 많은 사람이 필요해. 그 사람들을 움직일 수 있는 지배자가 있었다는 뜻이야."],
      ["normal", "아까 줄을 당기던 아저씨들 얼굴이 떠올라. 땀범벅인데도 다 같이 웃고 있었지."],
      ["normal", "이 고인돌은 세계가 함께 지키는 유산이 됐대. 그 이야기를 들어 보자."],
    ],
    "fort-battle": [
      ["worried", "1871년 신미양요. 미국 군대가 쳐들어와 이곳 광성보에서 가장 치열한 싸움이 벌어졌어."],
      ["normal", "미국은 1866년 평양 대동강에서 일어난 제너럴셔먼호 사건을 구실로 삼았대."],
      ["worried", "군사들은 끝까지 자리를 지켰어. 아까 그 아저씨의 떨리던 손이 자꾸 떠올라."],
      ["normal", "광성보는 바다로 쳐들어오는 적을 막으려고 쌓은 요새야. 이 싸움 뒤 조선은 어떤 길을 걸었을까?"],
    ],
    "temple-fortress": [
      ["happy", "산성에 숨은 군사들이 끝내 이 산을 지켜 냈어! 양헌수 장군이 이끈 싸움이야."],
      ["normal", "이 산성은 삼랑성, 또는 정족산성이라고 해. 단군의 세 아들이 쌓았다는 이야기가 전해져."],
      ["surprised", "마니산에서 들은 단군 이야기가 여기서 또 나오네! 그리고 산성 안에는 불교의 절, 전등사가 있어."],
      ["normal", "산성 안의 오래된 절은 어떤 곳일까? 대웅전으로 가 보자."],
    ],
    "choji-fort": [
      ["worried", "1871년 신미양요 때 미군이 바로 이곳 초지진으로 상륙했어. 작은 돌성이 큰 배들에 맞선 거야."],
      ["normal", "이 바닷길은 한강을 거쳐 한양(서울)으로 가는 길목이었어. 그래서 바다로 오는 적을 막는 진이 필요했지."],
      ["normal", "성벽에는 그날의 흔적이 남았대. 대포 곁으로 달려가던 발소리가 아직 들리는 것 같아."],
      ["normal", "이 바닷길에는 또 다른 배가 찾아온 날이 있었대. 그 이야기를 마저 보자."],
    ],
    "palace-capital": [
      ["normal", "이곳은 고려의 궁궐 터야. 몽골의 침입에 맞서 싸우려고 1232년 도읍을 옮겨 왔지."],
      ["normal", "1270년 개경으로 돌아갈 때까지 약 39년. 아란이도 이 섬에서 훌쩍 자랐겠지?"],
      ["happy", "섬에 세운 궁궐에서 나라를 이끌었구나. 아란이가 궁궐 지붕을 자랑스럽게 가리켜."],
      ["worried", "오랜 뒤 이 궁궐 터에 귀한 책을 모은 곳이 생겼대. 그 책들은 어떻게 됐을까?"],
    ],
    "altar-shape": [
      ["normal", "참성단은 돌을 쌓아 만들었어. 아래는 둥글고, 위는 네모나."],
      ["normal", "둥근 하늘, 네모난 땅. 옛사람들은 세상을 그렇게 생각했대. 이걸 천원지방이라고 해."],
      ["happy", "지금도 특별한 날이면 이 제단에 사람들이 모인대. 어떤 날인지 알아보자."],
      ["happy", "마니산 바람에 제단 그림이 흩날렸어. 보너스 미션 '조각난 하늘 제단'이 열렸어."],
    ],
    "church-hanok": [
      ["happy", "성공회 강화성당은 1900년에 지은 한옥 성당이야. 기와지붕 아래 성당이라니!"],
      ["normal", "겉은 우리 전통 건축, 안은 서양의 바실리카 양식이래. 긴 네모 공간에 기둥이 두 줄로 서 있지."],
      ["happy", "바다 건너온 것과 이 섬의 것이 사이좋게 만난 집이야."],
      ["normal", "이 성당 터의 모양에도 특별한 사연이 있대. 그 이야기를 들어 보자."],
    ],
    "gapgot-crossing": [
      ["happy", "여기가 갑곶이야! 강화도와 육지 사이의 좁은 바닷길을 지키던 곳이지."],
      ["normal", "몽골군은 '갑옷만 벗어 쌓아도 건널 텐데' 하고 아쉬워했다는 이야기가 전해져. 끝내 못 건넜대."],
      ["normal", "나중엔 이 나루에 돈대가 섰어. 작은 보루를 쌓고 대포를 두어 지키는 곳이야."],
      ["happy", "아란이가 비추던 물살이 이 섬을 지켰어! 바다가 성벽이었던 셈이야."],
      ["worried", "그런데 수백 년 뒤, 이 나루에 다시 낯선 배들이 나타났대."],
    ],
    "yj-island": [
      ["surprised", "두 섬 사이 바다가 넓은 땅이 됐어! 영종도와 용유도가 한 몸이 된 거야."],
      ["normal", "둘레에 집이 적어서 밤에도 비행기가 마음 놓고 뜨고 내릴 수 있대."],
      ["normal", "감독 아저씨가 말한 '아주 큰 것', 이제 알겠지? 바로 하늘로 가는 문이야."],
      ["happy", "이 땅에 하늘 문이 처음 열리던 날로 가 보자!"],
    ],
    "yj-open": [
      ["happy", "2001년 3월 29일, 첫 비행기가 내렸어! 공항 직원들이 서로 손뼉을 마주쳐."],
      ["normal", "그전까지는 김포공항이 우리나라의 대표 국제공항이었대. 이제 바다 위 새 공항이 그 일을 이어받았어."],
      ["normal", "활주로 불빛이 하늘길을 밝히는 것처럼, 이 바다에도 길을 밝힌 첫 불빛이 있었대."],
      ["surprised", "등불이 아주 오래된 불빛 쪽으로 기울어. 1903년, 작은 섬으로 가 보자!"],
    ],
    "yj-lighthouse": [
      ["happy", "바다를 밝히는 탑, 등대였어! 이 섬은 팔미도, 우리나라 첫 근대식 등대가 선 곳이래."],
      ["normal", "아저씨 같은 사람이 있어서 밤배들이 집으로 돌아올 수 있었구나."],
      ["worried", "1950년 인천상륙작전 때도 이 불빛이 길잡이가 됐대. 아저씨는 그날까지 이 섬을 지켰을까?"],
      ["normal", "이제 섬 곳곳에 남은 기억을 찾아보자. 저 탑에 처음 불이 켜지는 날도 볼 수 있을 거야."],
      ["happy", "아저씨의 등대 일지에서 섬 이름이 지워졌대. 보너스 미션 '첫 등대의 섬'이 열렸어."],
    ],
    "bridge-length": [
      ["surprised", "전체 길이 약 21.4km! 마라톤 코스의 절반쯤 되는 길이 바다 위에 놓였어."],
      ["normal", "시속 100km로 달려도 약 13분이 걸린대. 내가 지친 게 당연했네."],
      ["normal", "옛날엔 배를 타야 닿던 섬에, 이제는 차를 타고 바다 위로 달려가."],
      ["surprised", "그런데 이렇게 긴 다리를 무엇이 붙잡고 있을까? 하늘 높이 솟은 기둥을 보러 가자!"],
    ],
    "icn-hub": [
      ["happy", "여러 나라 비행기와 사람이 모였다가 갈아타는 중심 공항, 그걸 허브 공항이라고 해!"],
      ["normal", "인천은 중국, 일본 같은 이웃 나라 큰 도시들과 비행 거리가 가까워서 그 일을 하기 딱 좋대."],
      ["normal", "아까 그 여행자도 지금쯤 활주로를 힘껏 달려 하늘로 올라갔겠지?"],
      ["worried", "그런데 다리가 생기기 전, 이 섬에는 어떻게 왔을까? 그 이야기를 찾아보자."],
      ["happy", "관제실에 반짝이는 금고가 있대! 보너스 미션 '하늘길이 열린 해'가 열렸어."],
    ],
    "yjbridge-first": [
      ["happy", "2000년 11월, 영종대교가 열렸어! 섬과 육지가 처음으로 이어졌어."],
      ["normal", "이 다리는 인천 청라 쪽을 거쳐 서울 방향으로 이어져. 이듬해 문을 연 공항으로 가는 길이 된 거야."],
      ["normal", "시간표만 들여다보던 섬 주민도 이제 마음 편히 손주들을 보러 가겠지?"],
      ["surprised", "그런데 이 다리, 겉보기와 달리 숨은 비밀이 있대. 가까이 가 보자!"],
    ],
    "palmido-first": [
      ["happy", "1903년 6월 1일, 불이 켜졌어! 깜깜하던 바다에 길이 생겼어."],
      ["normal", "팔미도 등대는 우리나라 첫 번째 근대식 등대야. 인천항이 열린 뒤 드나드는 배가 많아져서 세웠대."],
      ["happy", "아래에서 딸아이가 두 손을 흔들어. 아저씨도 꼭대기에서 등을 흔들어 답해 줘."],
      ["normal", "아저씨는 이 불을 수십 년 동안 지켰대. 이 불빛이 가장 빛났던 날로 가 보자."],
      ["happy", "파도에 등대 그림이 흩어졌대. 보너스 미션 '조각난 등대'가 열렸어."],
    ],
    "bp-plain": [
      ["happy", "맞아, 부평은 끝없이 넓은 들이었어. 1899년 경인선이 놓이면서 부평역도 생겼지."],
      ["normal", "평평한 땅과 철길 덕분에 1930년대 말부터 큰 공장들이 하나둘 들어섰대."],
      ["worried", "그 농부 아이는 알았을까? 저 논에 높은 담장이 둘러쳐질 날이 온다는 걸."],
      ["surprised", "어, 지도에 불빛이 여럿 떴어! 계양산 돌성, 옛 관청, 향교, 오래된 물길까지."],
      ["worried", "그런데 담장 쪽에서 작은 등불 하나가 깜빡여. 그쪽도 조심스럽게 가 보자."],
    ],
    "bp-arsenal": [
      ["worried", "조병창. 전쟁에 쓸 무기를 만드는 공장이었어. 1941년에 문을 열었대."],
      ["worried", "많은 한국인이 이곳에 동원되어 힘든 일을 해야 했어. 순이도 그중 하나였지."],
      ["normal", "그래서 순이 어머니는 날마다 등을 걸었구나. 캄캄한 들판에서 집을 찾으라고."],
      ["worried", "지도에 새 불빛이 떴어. 노동자들이 살던 줄사택, 산속에 판 굴, 그리고 오늘의 담장 앞까지."],
      ["happy", "담장 근처에서 찢어진 출입증도 나왔대. 보너스 미션 '담장 안 공장의 이름'이 열렸어."],
    ],
    "bpmuseum-role": [
      ["happy", "박물관은 옛 물건과 이야기를 모아, 지난 일을 기억하고 다음 세대에 전하는 곳이었어."],
      ["normal", "낡은 명찰 하나에도 누군가의 하루가 있어. 순이 어머니의 등처럼 말이야."],
      ["normal", "나도 등불 속에 기억을 담아 다니잖아. 박물관이랑 하는 일이 비슷한걸?"],
      ["surprised", "안쪽 전시실에 사진이 잔뜩 걸려 있어. 부평이 어떻게 바뀌어 왔는지 보러 가자!"],
    ],
    "camp-return": [
      ["worried", "조병창에서 군부대로. 이 땅은 약 80년 동안 담장 안에 막혀 있었어."],
      ["happy", "그리고 2019년 12월, 드디어 땅을 돌려받기 시작했지."],
      ["normal", "할아버지는 문 안을 한참 바라보셨어. 순이 어머니가 기다리던 날이 바로 이날이었구나."],
      ["normal", "이제 이 땅은 모두의 것이 될 거래. 어떤 곳으로 바뀌어 갈까?"],
      ["happy", "열린 담장 안에서 그림 조각과 작은 금고를 찾았어! 보너스 미션 '조각난 붉은 벽돌', '담장이 열린 해'가 열렸어."],
    ],
    "gyeyang-wall": [
      ["happy", "돌로 쌓은 성이었어! 삼국 시대에 처음 쌓았다고 알려져 있대."],
      ["normal", "산 위에 서 보니 알겠어. 한강 하류와 바다 쪽까지 내려다보며 마을을 지킨 거야."],
      ["normal", "성벽 길이가 1,184m래. 그 아저씨 같은 사람들이 돌을 하나하나 올려 쌓았겠지?"],
      ["surprised", "저기, 성 안 우물가에서 한 소년이 나무 조각을 들고 뭔가를 소리 내 읽고 있어."],
      ["normal", "무엇을 읽는 걸까? 박물관에 그 답이 있대. 가 보자!"],
    ],
    "gyeyang-mokgan": [
      ["happy", "성 안에 물을 모으던 우물, 집수정에서 『논어』가 적힌 목간이 나왔어!"],
      ["normal", "소년이 우물가에서 외우던 글이 바로 그거였구나. '배우고 때때로 익히면…'"],
      ["normal", "아주 먼 옛날에도 이 산 위에 글을 읽고 공부한 사람들이 있었던 거야."],
      ["happy", "글로 남긴 기억은 이렇게 오래가. 나도 그래서 기록을 좋아해."],
    ],
    "dohobu-office": [
      ["normal", "도호부는 고을을 다스리던 관청이었어. 지금의 계양구·부평구와 서해구 일대를 맡았대."],
      ["surprised", "건물이 23동이나 됐는데, 지금은 내아 한 채만 부평초등학교 안에 남아 있어."],
      ["normal", "그 아전 아저씨가 알면 깜짝 놀라겠다. 장부 쓰던 마당에서 아이들이 뛰어노니까."],
      ["normal", "마당 한쪽에 아주 오래된 나무 한 그루와 연못도 남아 있대. 가 보자!"],
    ],
    "dohobu-ginkgo": [
      ["happy", "약 600년 된 은행나무였어! 가을이면 잎이 노랗게 물든대."],
      ["normal", "긴 돌로 단을 쌓은 네모난 연못, 앞면 6칸·옆면 2칸의 팔작지붕 집도 그대로야."],
      ["normal", "옆에서 보면 지붕이 여덟 팔(八) 자 모양이야. 처마 끝이 살짝 들려 있어."],
      ["happy", "옛 관청 옆에서 아이들이 공부하다니. 아전 아저씨도 이제 덜 심심하겠다."],
    ],
    "julsa-row": [
      ["worried", "여러 집이 한 지붕 아래 줄지어 붙어 있어서 '줄사택'. 미쓰비시제강 인천제작소 노동자들의 숙소였어."],
      ["worried", "강제로 동원된 조선인 노동자들도 이 좁은 방에서 지냈대. 그 아이 아버지도 고된 하루를 보냈겠지."],
      ["normal", "그래도 골목 끝 등불 하나가 모두의 길잡이가 되어 줬어."],
      ["normal", "그런데 이 집들은 어떻게 오늘까지 남았을까? 마저 알아보자."],
    ],
    "julsa-keep": [
      ["happy", "잊지 않고 기억하려고 남긴 거야. 2024년에는 국가등록문화유산이 됐대."],
      ["normal", "광복 뒤에도 여러 사람이 이 집에서 살림을 꾸리며 오래오래 살았어."],
      ["normal", "옆집 아이가 기다리던 문, 순이 어머니가 등을 걸던 골목이 아직 여기 있어."],
      ["happy", "기억할 곳이 있어야 기억도 이어진대. 순이 어머니도 고개를 끄덕이실 것 같아."],
    ],
    "tunnel-dig": [
      ["worried", "함봉산 산비탈 속에 판 굴이었어. 조병창의 무기 공장을 땅속으로 옮기려 했대."],
      ["worried", "땅 위가 위험해지자 공장을 숨기려 한 거야. 굴 파는 일에는 조선인들이 동원됐어."],
      ["normal", "순이 옷자락의 흙먼지… 그 굴을 판 손들이 얼마나 아팠을까."],
      ["normal", "이제 그 굴은 무엇을 알려 주는 곳이 되었을까? 오늘로 가 보자."],
    ],
    "tunnel-light": [
      ["happy", "해설사와 함께 정해진 곳만 들어가기. 그게 굴을 둘러보는 약속이었어."],
      ["normal", "함봉산 일대에서 20곳이 넘는 굴이 확인됐대. 이렇게 많이 한곳에 모인 곳은 여기뿐이래."],
      ["normal", "순이와 친구들이 지나간 어둠 속으로, 오늘은 손전등 불빛이 줄지어 들어가."],
      ["normal", "아픈 곳일수록 함께 와서 이야기를 들어야 해. 그래야 다시는 그런 일이 없지."],
    ],
    // 새 랜드마크 11곳 (2026-12-05)
    // 송도
    "dohobu-gaeksa": [
      ["normal", "부사가 고을 일과 재판을 보던 곳은 동헌, 임금을 상징하는 전패를 모신 곳은 객사였어."],
      ["normal", "인천은 1459년(세조 5)에 도호부로 올라갔대. 문학산 아래가 고을의 중심이었던 거야."],
      ["happy", "사령 아저씨가 북을 둥둥 치며 사또 행차를 알렸어. 시끌벅적하던 마당이 금세 조용해졌지."],
      ["worried", "그런데 그 큰 관아는 지금 어떻게 되었을까? 문학산 아래에 아직 남아 있을까?"],
    ],
    "dohobu-school": [
      ["normal", "관아의 두 채는 문학초등학교 안에 남아 있었어. 객사 일부와 동헌이야."],
      ["normal", "기와의 '강희 16년' 글씨로 1677년에 고쳐 지은 걸 알았대. 기와 한 장도 기억을 품고 있었네."],
      ["worried", "1914년엔 부천군 청사로 쓰이다가, 학교가 들어서며 15~16동이던 건물 대부분이 사라졌어."],
      ["happy", "그래도 문학경기장 옆에 옛 관아를 다시 지어 놓아서 누구나 둘러볼 수 있대. 사령 아저씨도 안심하시겠지?"],
    ],
    "hyanggyo-gate": [
      ["normal", "붉은 홍살문을 지나고, 하마비 앞에선 말에서 내려 걸어 들어가던 곳. 그만큼 귀한 배움터였어."],
      ["normal", "교생 가운데 뽑힌 사람은 공도회를 거쳐 생원·진사 시험의 복시에 바로 나갈 수 있었대."],
      ["worried", "유생이 다시 바다 쪽을 보며 중얼거렸어. '바다 너머의 학문은 어떤 것일까…'"],
      ["normal", "바다 건너 새 학문이 들어오면서 많은 것이 달라졌대. 이 고민은 어떻게 이어졌을까?"],
    ],
    "hyanggyo-newschool": [
      ["normal", "1892년 내리교회 안에 영화학당이, 1907년엔 지금의 창영초등학교가 문을 열었어."],
      ["normal", "1894년 갑오개혁 뒤 향교는 학생을 가르치던 곳에서 성현을 기리는 곳으로 남았대."],
      ["happy", "아버지는 향교에서, 아들은 새 학교에서. 배움의 모습은 바뀌어도 배우려는 마음은 이어졌구나."],
      ["normal", "부평에도 향교가 있대. 언젠가 두 향교 이야기를 견주어 보면 재미있을 거야."],
    ],
    "wonin-clan": [
      ["happy", "이자연의 세 딸이 모두 고려 문종의 왕비가 되었대! 고을 잔치가 이해가 돼."],
      ["normal", "그리고 숙종의 어머니 인예태후의 고향이라, 고을이 경원군으로 올라갔어."],
      ["normal", "이 집안 이허겸의 묘를 돌보는 재실이 원인재야. 원인재역 이름도 여기서 왔대."],
      ["surprised", "고을 등급이 올라가면 이름도 바뀌겠지? 지금 우리가 부르는 이 도시 이름은 언제 생겼을까?"],
    ],
    "wonin-name": [
      ["happy", "1413년 10월 15일, '인천'이라는 이름이 생겼어. 그래서 이날이 인천시민의 날이야!"],
      ["normal", "고을 이름의 '주(州)'를 '산(山)'이나 '천(川)'으로 바꾸게 하면서 생긴 이름이래."],
      ["normal", "'원인'은 인주 이씨의 뿌리라는 뜻, '칠대어향'은 일곱 임금에 걸쳐 왕비를 낸 고향이라는 뜻이야."],
      ["happy", "우리가 날마다 부르는 이름에도 600년 넘는 이야기가 숨어 있었네."],
    ],
    // 부평
    "gulpo-canal": [
      ["worried", "남쪽 곡식을 서울로 나르던 배들은 물살 거센 손돌목을 지나야 했어. 배가 자주 뒤집혔대."],
      ["normal", "그래서 고려 때 최이, 조선 중종 때 김안로가 한강과 서해를 잇는 운하를 파려 했지."],
      ["worried", "하지만 원통이고개의 단단한 바위를 넘지 못해 멈췄다고 전해져. 그 아저씨 물집이 떠올라."],
      ["normal", "'굴포'는 사람이 흙을 파낸 개울이라는 뜻이래. 그 꿈은 정말 여기서 끝났을까? 오늘로 가 보자."],
    ],
    "gulpo-return": [
      ["happy", "1990년대에 덮여 주차장이 됐던 굴포천이 2025년 12월, 덮개를 걷어 내고 다시 흘러!"],
      ["normal", "1987년 굴포천이 크게 넘친 뒤 세운 방수로 계획이 커져, 2012년 5월 경인아라뱃길이 열렸대."],
      ["happy", "원통이고개 일꾼 아저씨가 들으면 얼마나 기뻐할까. 서해에서 한강까지 배가 다녀!"],
      ["normal", "800년 넘게 이어진 꿈이야. 멈춘 줄 알았던 일도 오랜 시간이 지나 이어질 수 있구나."],
    ],
    "bphyang-who": [
      ["happy", "향교는 나라에서 고을마다 세운 학교였어. 양반뿐 아니라 평민 아이도 교생이 될 수 있었대!"],
      ["normal", "게다가 교생은 군역을 면제받았어. 공부하는 동안 나라에 지는 의무 하나를 덜어 준 거야."],
      ["normal", "부평 같은 도호부 향교는 정원이 70명이었대. 그 아이 자리도 하나쯤 있겠지?"],
      ["happy", "저기 봐, 그 아이가 아버지 손을 잡고 향교 문 앞에 섰어! 따라가 보자."],
    ],
    "bphyang-hall": [
      ["happy", "교생들이 공부하던 곳은 명륜당! 사람의 도리를 밝힌다는 뜻이래."],
      ["normal", "앞에는 배우는 명륜당과 재실, 뒤에는 성현의 위패를 모신 대성전. 이걸 '전학후묘'라고 해."],
      ["normal", "병자호란 때 불탄 뒤 1688년 지금 자리에 다시 지었고, 지금도 봄·가을에 석전을 지낸대."],
      ["happy", "들판 아이가 몰래 외우던 글 소리가 수백 년 지나도 이 마당에 이어지고 있어."],
    ],
    // 영종
    "yjjin-name": [
      ["happy", "자연도는 '보랏빛 제비 섬'이라는 뜻이었어. 바위 위로 제비 떼가 나는 것 좀 봐!"],
      ["normal", "1653년, 강화로 가는 바닷길을 지키려고 남양에 있던 영종진을 이 섬으로 옮겨 왔대."],
      ["normal", "그 뒤로 섬도 점점 영종도라 불리게 됐어. 군사들이 지킨 진의 이름이 섬 이름이 된 거야."],
      ["worried", "그런데 이 진에 큰 시련이 닥친 날이 있었대. 이백 년쯤 뒤의 일이야."],
    ],
    "yjjin-unyo": [
      ["worried", "그 군함은 일본의 운요호였어. 성과 마을이 불타고, 조선 군사 35명이 목숨을 잃었어."],
      ["worried", "진을 지키던 대포 36문과 화승총 130여 자루도 빼앗겼대."],
      ["normal", "고종은 죽은 이의 장례를 돕고, 다친 이를 치료하고, 불탄 집을 지어 주라고 명했대."],
      ["normal", "지금 영종진공원의 추모비가 그분들을 기억하고 있어. 우리도 함께 기억하자."],
      ["normal", "초지진, 영종진, 그리고 이듬해 연무당. 바닷길을 따라 일이 이어졌구나."],
    ],
    "yonggung-tree": [
      ["happy", "두 나무는 높이 약 20m의 느티나무래. 오른쪽은 할아버지 나무, 왼쪽은 할머니 나무!"],
      ["happy", "허허, 할멈 쪽으로 가지를 뻗는 게 내 오랜 버릇이라네. 천 년 넘게 이 절을 지켜 왔지.", "@할아버지 느티나무|천 년 넘게 · 용궁사|🌳"],
      ["surprised", "나무가 말을 하다니! 이 절은 670년 원효대사가 백운사라는 이름으로 세웠다고 전해."],
      ["normal", "그런데 이름이 왜 용궁사로 바뀌었을까? 아주 유명한 사람이 얽혀 있대."],
    ],
    "yonggung-daewongun": [
      ["surprised", "그 선비가 바로 고종의 아버지, 흥선 대원군이었어! 이 절에서 오랫동안 기도했대."],
      ["normal", "절을 다시 지으면서 이름을 용궁사로 바꾸고, 직접 쓴 편액을 남겼어. 편액은 이름을 써서 거는 판이야."],
      ["normal", "관음전에는 어부가 바다에서 건져 올렸다는 옥 관음상을 모셨대. 일제강점기에 도난당해 지금은 청동 관음상이 있어."],
      ["surprised", "그 관음상을 건졌다는 곳이 물치도 근처 바다래! 그 섬에도 가 보자."],
    ],
    "mulchi-fleet": [
      ["worried", "1866년 병인양요 때, 로즈 제독의 프랑스 함대가 이 섬 앞에 머물렀대."],
      ["worried", "1871년 신미양요 때는 미국 함대의 대장 배 콜로라도호가 이 근처에 머물며 강화도 전투를 총지휘했어."],
      ["normal", "이 섬은 인천 앞바다에서 한강으로 올라가는 길목이었거든. 서양 사람들은 '보아제'라고 불렀대."],
      ["normal", "그런데 이 섬의 진짜 이름에도 오래된 사연이 숨어 있어."],
    ],
    "mulchi-name": [
      ["happy", "물치도는 '거센 물살을 받아치는 섬'이라는 뜻이야. 『대동여지도』에도 물치도라고 적혀 있대."],
      ["normal", "일제강점기에 섬을 사들인 일본인이, 섬 모양이 작약꽃 봉오리를 닮았다며 작약도라 불렀대."],
      ["happy", "2020년, 국가지명위원회가 옛 이름 물치도로 확정했어. 오랫동안 잃었던 이름을 되찾은 거야."],
      ["normal", "할아버지의 소풍 추억도, 옛 지도의 이름도 모두 이 섬의 기억이야. 이름을 되찾는 것도 기억을 되찾는 일이야."],
    ],
    // 강화
    "yeonmu-hall": [
      ["normal", "연무당은 1870년 강화의 군사들을 훈련시키려고 지은 건물이야."],
      ["worried", "그런데 1876년, 바로 이곳에서 조선 대표 신헌과 일본 대표 구로다 기요타카가 조약을 맺었어."],
      ["worried", "군사를 기르던 훈련장에서 나라의 문을 여는 조약을 맺게 되었구나."],
      ["normal", "땀 흘리던 훈련병 아저씨는 그날을 어떤 마음으로 봤을까? 그 조약문에는 무엇이 적혀 있었을까?"],
    ],
    "yeonmu-clauses": [
      ["worried", "일본은 군함과 군대를 앞세워 조약을 밀어붙였어. 운요호 사건 바로 다음 해였지."],
      ["worried", "제7관은 일본 배가 조선 바닷가를 마음대로 재어 지도를 만들게 했어."],
      ["worried", "제10관은 개항장에서 죄를 지은 일본인을 일본 관리가 재판하게 했어. 이걸 영사 재판권이라고 해."],
      ["normal", "그래서 불평등 조약이라고 불러. 건물은 사라졌지만, 비석 하나가 그날을 잊지 않게 해 줘."],
    ],
    "deokjin-fort": [
      ["normal", "덕진진은 강화도로 들어오는 바닷길을 지키던 진이야. 돈대 2곳과 포대 2곳을 거느렸대."],
      ["happy", "1866년 양헌수 부대는 이곳을 거쳐 정족산성으로 들어가 프랑스군을 물리쳤어."],
      ["worried", "1871년엔 초지진에 상륙한 미군이 다음 날 덕진진을 점거하고 광성보로 나아갔어."],
      ["normal", "그런데 돈대 아래에 아주 특별한 비석이 있대. 가 보자."],
    ],
    "deokjin-stone": [
      ["normal", "비석에는 '바다의 문을 막고 지키니 다른 나라 배는 삼가 지나가지 말라'라고 새겨져 있어."],
      ["normal", "병인양요 다음 해인 1867년, 흥선 대원군의 뜻에 따라 세웠다고 전해. 통상 수교 거부 정책이지."],
      ["worried", "'지나가지 말라'는 비석을 세우고 몇 년 뒤, 조선은 결국 문을 열게 돼."],
      ["normal", "닫을지 열지, 정답이 하나뿐인 질문은 아니었을 거야. 석공 아저씨의 정 소리가 아직 귀에 남아."],
    ],
    "yongheung-farmer": [
      ["surprised", "그 청년 이원범이 바로 철종이야! 밭일하던 청년이 하루아침에 임금이 된 거지."],
      ["normal", "1844년 집안에 일어난 사건으로 가족과 함께 강화도로 유배를 와서 농사를 지으며 살았대."],
      ["normal", "1849년 헌종이 아들 없이 세상을 떠나자, 순원왕후의 명으로 열아홉 살에 왕이 되었어."],
      ["normal", "'강화도령'이라는 별명도 여기서 나왔어. 나무꾼이었다는 이야기는 전해 오는 설화래."],
    ],
    "yongheung-palace": [
      ["happy", "원래는 초가집이었어. 철종이 왕이 되자 1853년 강화유수 정기세가 그 자리에 지금의 집을 지었대."],
      ["normal", "'용흥궁'은 용, 곧 임금이 일어난 곳이라는 뜻이야. 옛날엔 임금을 용에 빗대어 말했거든."],
      ["normal", "그래도 단청 없이 살림집처럼 소박하게 지었어. 밭 매던 청년의 집다운 모습이지?"],
      ["normal", "비각 안 비석에는 '철종이 왕이 되기 전 살던 옛터'라는 뜻의 글이 새겨져 있대."],
    ],
    // 이야기 호흡 늘리기 (2026-12-05)
    "songdo-land": [
      ["normal", "바다와 갯벌을 흙으로 메워 새 땅을 만드는 걸 간척이라고 해. 송도는 그렇게 태어났어."],
      ["worried", "새 땅을 얻은 대신 갯벌 생물과 철새가 살 곳은 줄어들었어. 할머니의 일터도."],
      ["normal", "할머니는 트럭 쪽을 한참 보시더니 등을 살짝 들어 보이셨어. '잘 봐 둬라. 내일이면 달라져 있을 게다.'"],
      ["happy", "이 뻘 위에 어떤 도시가 섰을까? {name}, 이제 송도 곳곳을 돌며 기억을 찾아보자!"],
    ],
    "gtower-floors": [
      ["happy", "지상 33층, 높이 약 146m! 꼭대기에는 송도가 한눈에 보이는 전망대가 있었어."],
      ["normal", "146을 33으로 나누면 한 층이 약 4.4m야. 천장이 높은 건물이구나!"],
      ["normal", "아저씨가 창밖을 보며 말했어. '이 땅이 다 뻘이었다는 걸 잊지 말아야지.'"],
      ["surprised", "아, 그리고 G라는 이름에도 비밀이 있대. 궁금하면 나중에 꼭 물어보자!"],
    ],
    "tribowl-structure": [
      ["surprised", "지붕은 평평하고 바닥이 곡면인 '역쉘' 구조! 보통 쉘 구조를 뒤집은 거래."],
      ["normal", "그래서 아래는 좁고 위로 갈수록 넓어. 물 위에 그릇이 둥실 뜬 것처럼 보였던 거야."],
      ["happy", "도면을 빙글빙글 돌려 본 까닭을 이제 알겠어. 생각을 뒤집으니 새 모양이 나왔네."],
      ["normal", "그런데 그릇 안에서 무슨 소리가 들려오는 것 같아. 저 안에선 뭘 할까?"],
    ],
    "posco-record": [
      ["happy", "다 지어졌을 때 우리나라에서 가장 높은 건물이었어! 갯벌이던 곳에서 말이야."],
      ["normal", "그 기록은 몇 년 뒤 서울의 롯데월드타워로 넘어갔대. 기록은 언젠가 바뀌기도 하지."],
      ["normal", "옛 이름의 '동북아'는 우리나라와 중국, 일본이 있는 아시아의 동북쪽이야."],
      ["worried", "구경꾼이 창밖을 보며 중얼거렸어. '어릴 때 놀던 물가는 어디쯤일까…' 나도 왠지 찡해."],
    ],
    "museum-scripts": [
      ["happy", "프랑스, 중국에 이어 세계에서 세 번째 문자 박물관이래! 그리고 우리 한글도 당당히 있었어."],
      ["normal", "글자 덕분에 지식과 경험이 먼 곳까지, 다음 세대까지 전해졌어. 글자는 시간을 건너는 배야."],
      ["normal", "학예사님이 웃으셨어. '기억은 써 두는 사람이 있어야 남아요.' 그 말이 등불 속에 콕 박혔어."],
      ["worried", "아무도 써 두지 않은 기억은 어떻게 될까? 안개 속으로 사라져 버리는 걸까…"],
    ],
    "art-hall": [
      ["happy", "여러 악기가 함께 연주하는 큰 악단, 오케스트라! 오늘 밤 이 무대가 꽉 차겠다."],
      ["normal", "벽과 천장 모양까지 꼼꼼히 설계한 건, 객석 어디서나 소리가 고르게 들리게 하려는 거래."],
      ["normal", "갯벌이던 땅에 집과 회사만 있으면 쓸쓸하잖아. 시민이 함께 모여 예술을 즐길 곳도 필요해."],
      ["happy", "안내원님이 문을 열자 바닷바람이 불어 들어왔어. 바다 곁의 공연장, 정말 송도답다!"],
    ],
    "flat-spoonbill": [
      ["happy", "저어새였어! 부리를 물속에서 좌우로 저으며 먹이를 찾는 새야."],
      ["worried", "전 세계에 얼마 남지 않은 멸종위기 새래. 갯벌이 사라지면 가장 먼저 밥상을 잃어."],
      ["normal", "할머니가 조개를 캐던 뻘은, 새들한테도 소중한 밥상이었던 거야."],
      ["happy", "탐조 선생님이 쌍안경을 건네주셨어. '내년 봄에도 와서 세어 줘요.' 약속할게요!"],
    ],
    "munhak-open": [
      ["happy", "봉수대였어! 낮에는 연기, 밤에는 불을 피워 소식을 전했대."],
      ["normal", "1950년대 말부터 군사 지역이라 막혀 있다가, 2015년 10월에 다시 시민에게 열렸어."],
      ["happy", "할아버지가 봉수대 앞에 한참 서 계셨어. '이제 손주들 데리고 와야겠다.'"],
      ["normal", "닫혀 있던 꼭대기가 열리니 안개도 한 겹 걷힌 것 같아. 다시 찾아 주는 사람이 있으면 기억도 돌아오나 봐."],
    ],
    "neung-name": [
      ["normal", "바다를 메워 아파트와 유원지를 지으면서, 바닷가 나루가 도시 한가운데가 됐어."],
      ["normal", "그래도 1988년에 연못과 정자가 있는 작은 공원으로 꾸며서, 나루 자리를 기억하고 있어."],
      ["happy", "근초고왕 때 열린 바닷길. 소년아, 네 나루는 사라지지 않았어. 이렇게 이름으로 남았어."],
      ["happy", "(나루 소년의 목소리) 다행이다… 그럼 언젠가 누가 또 여기서 바다 건너를 꿈꾸겠네요.", "@나루 소년|372년 무렵 · 한나루|⛵"],
    ],
    "park-taxi": [
      ["happy", "물 위의 택시, 수상택시! 이름 그대로야. 카누와 보트도 탈 수 있대."],
      ["normal", "빌딩만 가득하면 숨이 막히잖아. 사람들이 쉬고 자연을 만날 곳이 꼭 필요해."],
      ["worried", "이 공원 땅도 바다와 갯벌을 메워 만든 곳이야. 그래서 바닷물로 옛 바다를 기억하게 한 거래."],
      ["normal", "선장님이 뱃고동을 뿌우 울려 주셨어. 그 소리가 꼭 복례 할머니께 보내는 인사 같아."],
    ],
    "citymuseum-songdo": [
      ["happy", "여기는 1937년에 문을 연 송도유원지였어! 수도권 사람들이 놀러 오던 추억의 바닷가야."],
      ["normal", "'송도'는 원래 옥련동 바닷가 일대를 부르던 이름이래. 송도유원지는 2011년에 문을 닫았어."],
      ["normal", "그리고 바다를 메운 새 도시가 그 이름을 이어받은 거야. 옛 송도와 새 송도, 이름은 하나지."],
      ["worried", "젊은 복례 할머니의 흑백 사진 속 여름도, 누가 물어봐 주지 않으면 잊혀 가겠지…"],
    ],
    "port-park": [
      ["happy", "각국공원, 또는 만국공원! 여러 나라 사람이 함께 살던 각국 조계 안에 만든 우리나라 첫 서양식 공원이야."],
      ["normal", "지금은 자유공원이라고 불러. 이름은 바뀌었어도 이 언덕에서 항구를 내려다보는 건 그대로야."],
      ["surprised", "{name}, 저기 봐! 언덕 아래 동네 곳곳에서 안개가 조금씩 걷히고 있어."],
      ["normal", "성당, 은행, 기차역, 책방 골목… 기억이 숨은 곳이 열다섯 군데나 돼. 어디부터 가 볼까?"],
    ],
    "club-concession": [
      ["normal", "계단 한쪽은 청국 조계, 다른 쪽은 일본 조계였어. 여러 나라가 함께 쓰는 각국 조계도 있었지."],
      ["happy", "청국 조계가 있던 곳이 지금의 차이나타운이야. 돌이가 '니하오'를 배운 곳도 거기겠지?"],
      ["worried", "하지만 조계 안에서는 조선의 법과 행정이 제대로 닿지 않았대. 우리 땅인데도 말이야."],
      ["normal", "돌이는 그 계단을 날마다 오르내렸어. 아이 눈에도 참 이상한 경계였을 거야."],
    ],
    "jajang-hwagyo": [
      ["happy", "다른 나라에 건너가 사는 중국 사람을 '화교'라고 해. 인천의 화교는 주로 산둥 지방에서 왔대."],
      ["normal", "서해 건너 인천과 가장 가까운 곳이라, 많은 사람이 배를 타고 와서 이 골목에 자리 잡았어."],
      ["normal", "1882년 조선과 청나라가 맺은 조청상민수륙무역장정으로 청나라 상인들이 장사할 길이 열렸지."],
      ["happy", "고향을 떠난 사람들이 남긴 한 그릇이, 지금은 온 나라 사람이 좋아하는 음식이 됐어."],
    ],
    "dapdong-time": [
      ["happy", "1897년에 처음 완성됐으니 벌써 100년이 훌쩍 넘었어! 1937년엔 지금 모습으로 고쳐 지었고."],
      ["normal", "1981년에는 사적으로 지정됐대. 아버지와 아들이 쌓은 벽돌이 나라가 아끼는 문화유산이 된 거야."],
      ["normal", "일꾼의 아들 말이 맞았어. 벽돌은 정말 사람보다 오래 살았네."],
    ],
    "museum-open": [
      ["happy", "2010년, 이 돌집은 인천개항박물관이 됐어! 개항 뒤 들어온 새 문물을 보여 주는 곳이야."],
      ["normal", "건물이 지어진 1899년엔 우리나라 첫 철도 경인선도 달리기 시작했지."],
      ["normal", "상인 아저씨 말대로 건물은 남았고, 그 안에는 아저씨네 시대의 기억이 들어섰어."],
    ],
    "hongye-history": [
      ["worried", "1908년, 일본군 공병대가 언덕을 뚫어 홍예문을 만들었어."],
      ["normal", "사람이 넘쳐 좁아진 일본인 거주 지역을 넓히고, 물자를 쉽게 나르려는 목적이었대."],
      ["normal", "할아버지 말처럼, 그 길을 내면서 이 동네 사람들에게 묻는 사람은 없었던 거야."],
      ["normal", "그래도 그 문은 이제 누구나 지나다니는 길이 됐어. 길의 주인이 바뀐 거지."],
    ],
    "statue-park": [
      ["happy", "천이 걷히자 바다를 바라보는 동상이 나타났어. 1957년, 만국공원은 그날부터 자유공원이 됐어."],
      ["normal", "여러 나라 사람들이 함께 거닐던 정원이, 이제 그날의 바다를 기억하는 곳이 된 거야."],
      ["normal", "어부 아저씨는 한참 동안 바다를 내려다보셨어. 그날의 배들을 떠올리시는 것 같았어."],
    ],
    "dstation-center": [
      ["happy", "오가는 사람이 많으니 시장과 극장, 학교가 모여들었어. 그래서 오랫동안 인천 시내의 중심이었지."],
      ["normal", "1899년에 놓인 철길 위로 지금은 수도권 전철 1호선이 달려. 돌이가 꿈꾸던 그 길이야."],
      ["normal", "책방 아저씨는 책 꾸러미를 들고 배다리 쪽으로 걸어가셨어."],
    ],
    "naedong-hospital": [
      ["happy", "1891년에 문을 연 성누가병원이었어! 지금 성당이 선 바로 그 자리야."],
      ["normal", "미국인 의사 랜디스가 이곳에서 인천 사람들을 치료했대. 돌이 손도 금방 나았겠지?"],
      ["happy", "다 나았어! 붕대 감아 주면서 '괜찮아요' 하셨는데, 그게 제일 잘하시는 우리말 같았어.", "dori"],
      ["normal", "종소리 들리는 성당 옆에서 아픈 사람을 돌보던 집. 이 언덕은 따뜻한 손의 언덕이었구나."],
    ],
    "hwadojin-treaty": [
      ["happy", "1882년, 조선은 미국과 조미수호통상조약을 맺었어. 오랫동안 화도진에서 맺었다고 알려졌는데, 요즘은 자유공원 아래쪽이었다고 밝혀졌어."],
      ["normal", "조선이 서양 나라와 맺은 첫 조약이야. 바다를 막으려고 화도진을 쌓은 지 3년 만에, 바다 건너 나라와 손을 잡은 거지."],
      ["normal", "군사 아저씨는 깃발을 올리며 한참 바다를 바라봤어. 이 약속이 좋은 길이 되길 바라면서."],
      ["normal", "지금 화도진 건물은 옛 그림을 바탕으로 1980년대에 다시 지은 거래."],
    ],
    "baedari-name": [
      ["surprised", "밀물을 타고 작은 배가 다리 아래까지 들어와! 배가 닿던 다리라서 '배다리'라고 전해진대."],
      ["normal", "옛날엔 바닷물이 드나드는 물길이 여기까지 이어졌대. 뒤에 그 둘레가 메워지면서 바다가 멀어졌고."],
      ["normal", "배가 짐을 실어 나르던 곳이, 이제는 책이 사람에게 건너가는 골목이 됐네."],
    ],
    "school-march": [
      ["normal", "교실 문이 열리고 학생들이 쏟아져 나왔어. 작은 깃발을 흔들며 한목소리로 외쳤지."],
      ["normal", "1919년 인천의 3·1 운동은 지금의 창영초등학교 학생들에게서 시작됐다고 알려져 있어."],
      ["normal", "일본의 지배에 맞서, 학교에 가지 않고 만세 시위에 나선 거야."],
      ["happy", "칠판 앞에서 눈이 동그래지던 아이들의 후배들이야. 학교 안에는 그날을 기리는 기념비가 있대."],
    ],
    "sinheung-birthday": [
      ["happy", "1983년 3월 1일! 두 학교는 같은 날 태어난 쌍둥이 이웃이었어."],
      ["normal", "은행나무와 장미, 그리고 '성실'이라는 교훈. 학교마다 소중히 여기는 것이 있구나."],
    ],
    "sinheung-baseball": [
      ["happy", "깡! 멈춰 있던 야구공이 파란 하늘로 날아갔어!"],
      ["normal", "야구부는 학교와 나이가 같아. 처음부터 이 운동장에서 함께 자란 거야."],
      ["happy", "'갯골'이라는 이름처럼, 평범한 물길에도 바다의 기억이 남아 있었네."],
    ],
    "moon-museum": [
      ["happy", "1960~70년대 달동네의 집과 가게, 골목을 그대로 꾸며 놓은 박물관이었어."],
      ["normal", "실제 달동네가 있던 산꼭대기에 2005년 문을 열었대. 사라진 동네와 사람들의 삶을 기억하려고."],
      ["surprised", "할아버지도 어릴 적에 이런 골목에서 물지게를 지셨대! 물통 모형을 한참 쓰다듬으셔."],
      ["happy", "이거 하나 흘리면 혼났지. 그래도 그때 이웃들이 참 보고 싶구먼.", "@관람객 할아버지|오늘 · 달동네박물관|👴"],
    ],
    "paeru-settlement": [
      ["happy", "1884년, 이곳에 청나라 조계지가 생겼어. 청나라 사람들이 살며 장사하도록 정해 준 구역이야."],
      ["normal", "돌이가 배운 인사는 '니하오'였을 거야. 짐을 다 나르자 아저씨들이 돌이 어깨를 툭툭 두드려 줬어."],
      ["normal", "그 상인들이 자리 잡은 마을이 지금의 차이나타운이 됐어. 가게 아이네 할아버지들 이야기야."],
    ],
    "station-building": [
      ["happy", "1960년, 전쟁으로 사라진 자리에 지금의 인천역 건물이 다시 섰어."],
      ["normal", "지금도 이 역에서 수도권 전철 1호선이 출발해. 1899년에 놓인 그 철길을 따라서."],
      ["normal", "역무원 아저씨 말대로 철길은 쭉 이어졌어. 돌이의 꿈도, 우리의 발걸음도 그 위를 달려."],
    ],
    "wolmi-landing": [
      ["worried", "1950년 인천상륙작전 때 가장 먼저 상륙한 곳이 바로 월미도였어."],
      ["normal", "그 뒤 약 50년 동안 군사 기지로 쓰여서 시민은 들어갈 수 없었대."],
      ["happy", "그러다 2001년에 문이 열려 월미공원이 됐어. 할아버지가 그날 꼭대기에 서신 거야."],
      ["normal", "닫혔던 산이 누구나 오르는 공원이 됐어. 기다린 시간만큼 더 귀한 길이야."],
    ],
    "seatrain-loop": [
      ["happy", "높은 철길 위로 6.1km, 월미도를 한 바퀴! 역 네 곳을 거쳐 천천히 달려."],
      ["normal", "전깃줄 없이 배터리로 달리니까 철길 위가 깔끔하지. 바다 풍경을 가리는 것도 없어."],
      ["happy", "월미공원역 다음은 월미문화의거리역, 그다음은 박물관역이야. 창밖으로 노을이 보일지도 몰라."],
    ],
    "seatrain-galaxy": [
      ["normal", "처음 이름은 월미은하레일. 2010년에 다 지었지만 시험 운행에서 사고와 결함이 드러났어."],
      ["worried", "손님을 태우지 못한 채 9년 동안 멈춰 있었대. 아까운 시간이었지만, 다치는 사람이 없어야 하니까."],
      ["happy", "레일과 열차를 새로 바꾸고 대피 통로까지 더한 뒤, 2019년 10월 드디어 월미바다열차로 달리기 시작했어."],
      ["normal", "빨리 여는 것보다 안전하게 여는 게 먼저야. 이 철길이 그걸 알려 줘."],
    ],
    "tpark-wheel": [
      ["happy", "1992년 '마이랜드'로 문을 열고, 2009년에 월미테마파크로 새로 태어났어."],
      ["normal", "대관람차가 한 바퀴 도는 데 10분이면 30분 동안 3바퀴! 천천히 돌아서 바다를 오래 볼 수 있어."],
      ["happy", "꼭대기에서 보면 우리가 지나온 월미바다열차 철길도 내려다보이겠다."],
    ],
    "tpark-science": [
      ["normal", "바이킹이 빨라지는 것도, 드롭 타워에서 몸이 붕 뜨는 것도 모두 지구가 끌어당기는 힘, 중력 때문이야."],
      ["happy", "놀이기구는 그 힘을 이용해서 짜릿함을 만들지."],
      ["normal", "그러니까 키 제한, 안전바, 안전띠 약속은 꼭 지키기! 즐거움은 안전할 때 더 커져."],
    ],
    "ganghwa-books": [
      ["worried", "1866년 병인양요 때 프랑스군이 외규장각의 의궤를 가져가 버렸어. 책지기 아저씨는 빈 선반만 바라보셨지."],
      ["normal", "그 책들은 145년 만인 2011년에 돌아왔어. 그런데 5년마다 다시 빌리는 대여 방식이래. 아직 숙제가 남은 거야."],
      ["normal", "800년 전엔 아란이가 사람들을 건네주던 바다였는데, 이번엔 그 바다로 낯선 배들이 들어왔구나."],
      ["normal", "그날 이후로도 이 섬의 바다엔 낯선 배들이 자꾸 찾아왔대. 섬 곳곳에 남은 그 기억을 찾아가 보자."],
    ],
    "dolmen-unesco": [
      ["happy", "강화 고인돌이 유네스코 세계유산이 됐어! 고창과 화순의 고인돌도 함께래."],
      ["normal", "받침돌을 높이 세우고 넓은 덮개돌을 얹은 모양, 이걸 탁자식(북방식) 고인돌이라고 해."],
      ["normal", "3천 년 전 줄을 당기던 마을 사람들이 이 소식을 들으면 얼마나 기뻐할까?"],
      ["normal", "돌은 말을 못 하지만, 우리가 이렇게 기억해 주면 이야기가 이어지는 거야."],
    ],
    "fort-door": [
      ["normal", "끝까지 싸운 장군은 어재연 장군이야. 그 이름을 기억해 두자."],
      ["worried", "흥선 대원군은 서양과 교류하지 않겠다며 전국에 척화비를 세웠어. 문을 더 굳게 닫은 거지."],
      ["worried", "그런데 1875년 운요호 사건이 일어나고, 이듬해 1876년 강화도 조약으로 결국 문이 열렸어."],
      ["normal", "닫자던 사람도, 열자던 사람도 모두 나라를 지키고 싶었을 거야."],
    ],
    "temple-hall": [
      ["surprised", "처마 밑 네 귀퉁이에서 쪼그려 앉은 사람 모양 나무 조각이 지붕을 받치고 있었어!"],
      ["normal", "정족산성 안 사고에는 조선왕조실록을 보관했대. 임금들의 역사를 날마다 적은 책이야."],
      ["normal", "실록을 여러 사고에 나눠 둔 건, 전쟁이나 불로 한 곳이 사라져도 기록을 지키려고였어."],
      ["worried", "외규장각 책을 끌어안던 책지기 아저씨 마음이랑 같네. 기록을 지키는 건 기억을 지키는 일이야."],
    ],
    "choji-unyo": [
      ["worried", "소나무와 성벽에 남은 자국은 포탄 자국이야. 옛 전투가 남긴 상처지."],
      ["normal", "그 군함은 일본의 운요호였어. 일본은 이 일을 구실로 1876년 강화도 조약을 맺게 했어."],
      ["worried", "그 조약으로 조선의 항구가 열리게 돼. 바다를 지키던 돌성 앞에서 문이 열리는 이야기가 시작된 거야."],
      ["normal", "상처 난 소나무는 지금도 그 자리에 서 있어. 아파도 잊지 말라고 말하는 것 같아."],
    ],
    "palace-library": [
      ["normal", "상자 속에는 의궤가 있었어. 왕실의 큰 행사를 글과 그림으로 자세히 기록한 책이야."],
      ["worried", "1866년 프랑스군이 외규장각의 책들을 빼앗아 갔어. 파리의 국립도서관에 오래 보관되어 있었대."],
      ["happy", "그리고 2011년, 그 책들이 우리나라로 돌아왔어! 책지기 아저씨와 한 약속, 누군가 지켜 준 거야."],
      ["normal", "궁궐을 짓던 아란이의 섬이, 수백 년 뒤엔 책을 지키는 섬이 되었구나."],
    ],
    "altar-day": [
      ["happy", "오늘은 개천절, 하늘이 열린 날이야! 마니산 참성단에서는 해마다 단군에게 제사를 지내."],
      ["normal", "마니산은 높이가 약 472m야. 강화도에서 가장 높은 산이지."],
      ["normal", "돌 틈의 작은 나무는 소사나무래. 천연기념물이야. 바닷바람을 견디며 자란 나무지."],
      ["normal", "아주 먼 옛날 제관 어른이 쌓던 제단 앞에서, 오늘도 사람들이 두 손을 모아."],
    ],
    "church-ship": [
      ["surprised", "성당 터는 배 모양을 본떴대! 세상 사람들을 태워 구하는 배, 방주를 떠올린 거야."],
      ["normal", "공사를 이끈 사람은 궁궐을 짓던 도편수였다고 전해져. 나무로 집을 짓는 목수들의 우두머리야."],
      ["normal", "언덕 위의 배라니. 아란이 아버지의 배가 사람들을 섬으로 건네주던 일이 생각나."],
      ["happy", "이 섬에는 사람들을 실어 나르고 지켜 주는 이야기가 참 많구나."],
    ],
    "gapgot-french": [
      ["worried", "1866년 병인양요 때 프랑스군이 이 갑곶으로 들어왔어. 외규장각 책을 가져간 바로 그 군대야."],
      ["normal", "갑곶돈대는 1679년 조선 숙종 때 쌓았어. 강화도 바닷가에 돈대 수십 개를 한꺼번에 쌓던 때래."],
      ["happy", "지금은 바로 옆에 강화대교가 놓였어. 아란이가 등불로 건네주던 바다를 이제 자동차가 건너."],
      ["normal", "배로 건너든 다리로 건너든, 누군가 길을 열어 준 덕분이야."],
    ],
    "bridge-tower": [
      ["happy", "이 기둥 이름은 주탑! 높이가 약 238m로, 63빌딩이랑 거의 맞먹어."],
      ["normal", "두 주탑 사이를 800m나 띄운 건, 인천항을 드나드는 큰 배가 다리 아래로 지나가게 하려는 거였어."],
      ["normal", "팔미도 아저씨가 밝힌 인천항 뱃길 위로, 이제는 다리와 배가 함께 오가는구나."],
      ["surprised", "그런데 이 다리보다 먼저 섬과 뭍을 이은 다리가 있었대. 어떤 다리였을까?"],
    ],
    "icn-ferry": [
      ["normal", "다리가 없던 시절, 섬 사람들은 배를 타야만 뭍에 갈 수 있었어."],
      ["happy", "2000년에 영종대교가 놓이면서 섬이 처음으로 육지와 이어졌대. 나루터의 그 주민도 한시름 놓았겠다."],
      ["normal", "길이 열리자 오가는 시간이 줄고, 공항 일자리가 늘고, 사람이 모여 새 도시도 생겼대."],
      ["surprised", "섬과 뭍을 처음 이은 그 다리, 직접 보러 가 볼까?"],
    ],
    "yjbridge-deck": [
      ["surprised", "영종대교는 2층 다리였어! 위층은 자동차, 아래층은 자동차와 공항철도가 함께 달려."],
      ["normal", "전체 4,420m 가운데 550m는 높이 107m 주탑에 건 케이블로 다리를 매단 현수교래."],
      ["happy", "관리원 아저씨가 날마다 살피는 까닭을 알겠어. 다리 하나에 길이 두 겹으로 포개져 있잖아."],
      ["normal", "나루터에서 발을 동동 구르던 섬이, 이제는 바다 위를 달리는 기차 소리로 하루를 시작해."],
    ],
    "palmido-landing": [
      ["happy", "탑 꼭대기에 불이 다시 켜졌어! 그 불빛을 따라 수많은 배가 인천 앞바다로 들어와."],
      ["normal", "1950년 인천상륙작전 때, 팔미도 등대는 불을 밝혀 함대가 들어올 길을 알려 주었대."],
      ["worried", "전쟁은 많은 사람에게 아픔을 남겼어. 이 불빛은 평화를 바라는 마음으로 기억하자."],
      ["normal", "옛 등대는 100년을 일하고, 2003년부터는 옆의 새 등대가 바다를 비춰. 옛 등대는 2020년 국가 사적이 됐어."],
      ["happy", "계단 아래에서 아저씨가 등을 높이 흔들었어. 그 작은 불빛, 오래오래 잊지 않을게."],
    ],
    "bp-return": [
      ["normal", "광복 뒤 조병창 터에는 미군 기지가 들어섰어. 그 전체를 애스컴시티라 불렀대."],
      ["normal", "나중에는 캠프마켓만 남았고, 오랫동안 아무나 들어갈 수 없었지."],
      ["worried", "할아버지가 평생 넘겨다본 담장이 그거였구나. 순이 어머니도 같은 담장을 바라봤을 거야."],
      ["happy", "그 땅이 이제 시민에게 돌아오고 있어. 문이 처음 열리던 날로 가 볼까?"],
      ["normal", "부평의 기억을 모아 둔 박물관에도 불빛이 떴어. 둘 다 가 보자!"],
    ],
    "bpmuseum-change": [
      ["happy", "옛날 부평 사람들은 들에서 농사를 지었어. 그 들이 무기 공장과 군 기지를 거쳐 오늘 시민의 도시가 됐지."],
      ["normal", "아픈 흔적도 남겨 두는 건, 같은 일이 되풀이되지 않도록 기억하려는 거래."],
      ["normal", "순이 할머니의 공책도 그래서 여기 있는 거겠지. 어머니의 등불이 글자로 남은 거야."],
      ["happy", "사진 속 오늘의 아이들, 꼭 {name} 같아. 다음 사진은 네가 채울 차례야."],
    ],
    "camp-park": [
      ["happy", "지금은 시민들이 산책하고 체험 행사에 참여하는 곳이야. 앞으로 시민공원으로 꾸민대!"],
      ["normal", "아픈 흔적을 지우지 않는 건 같은 아픔을 되풀이하지 않으려는 거야. 아이도 고개를 끄덕였어."],
      ["normal", "순이 어머니가 걸던 등, 할아버지가 넘겨다본 담장, 공 차는 아이. 모두 한 땅의 이야기야."],
      ["surprised", "앗, 붉은 벽돌 건물 쪽에서 무언가 반짝여. 이 땅에 색이 돌아오려나 봐!"],
    ],
    // 오늘의 인천 6곳 (2026-12-05)
    "munhak-16": [
      ["happy", "2002년 6월 14일, 우리나라가 포르투갈을 1대 0으로 이겼어!"],
      ["normal", "박지성 선수의 골 덕분에 월드컵에서 처음으로 16강에 올랐대. 그래서 이곳은 '16강의 기적'이 일어난 경기장으로 기억돼."],
      ["happy", "그날 밤 관중석의 고등학생 형은 목이 쉬도록 응원했겠지?"],
      ["normal", "오늘의 문학경기장은 어떤 모습일까? 가 보자."],
    ],
    "munhak-sail": [
      ["happy", "문학경기장역에서 내리면 바로 경기장이야. 인천 1호선이 데려다줘."],
      ["normal", "2002 월드컵 때 여기서 세 경기가 열렸어. 코스타리카와 튀르키예, 덴마크와 프랑스, 그리고 우리나라와 포르투갈!"],
      ["normal", "돛대 24개가 하얀 지붕을 받치고 있어. 지붕을 설계한 회사는 배의 돛을 떠올리며 만들었다고 소개해."],
      ["happy", "바로 뒤에는 문학산과 인천도호부 관아가 있어. 옛 고을의 중심 옆에 오늘의 큰 경기장이 선 거야."],
    ],
    "sorae-train": [
      ["happy", "수인선은 철길 폭이 762mm밖에 안 되는 협궤열차였어. 그래서 '꼬마기차'라고 불렸대."],
      ["worried", "1937년 일제는 소래 염전의 소금을 실어 가려고 소래역을 세웠어."],
      ["normal", "해방 뒤에는 새우젓 동이를 든 사람들이 이 기차를 타고 인천·수원·서울로 팔러 다녔어."],
      ["normal", "꼬마기차는 1995년에 멈췄다가 2020년 수인분당선 전철로 다시 달리게 됐대. 옛 철교는 지금 사람이 걷는 다리야."],
    ],
    "sorae-market": [
      ["happy", "1930년대 생긴 소래 염전은 1990년대 말 문을 닫고, 1999년 생태공원이 됐어. 옛 소금창고도 남아 있대."],
      ["normal", "소래포구는 새우젓과 꽃게로 이름난 포구야. 김장철이면 젓갈을 사러 사람들이 몰려와."],
      ["worried", "2017년 3월엔 큰불이 나서 어시장 대부분이 탔어."],
      ["happy", "그래도 상인들이 힘을 모아 2020년 12월 새 어시장을 열었어. 포구는 다시 북적북적해!"],
    ],
    "lock-tide": [
      ["happy", "인천 바다는 밀물과 썰물의 높이 차이가 아주 커. 그래서 문을 닫아 물을 가둬 두는 갑문을 만들었어."],
      ["normal", "일제강점기에 만든 첫 갑문식 선거에는 4,500톤급 배가 댈 수 있었대."],
      ["normal", "1974년에는 5만톤급과 1만톤급 배가 드나드는 큰 갑문 두 개가 완공됐어."],
      ["happy", "이제 물때와 상관없이 배를 댈 수 있어! 그런데 배는 갑문을 어떻게 지나갈까?"],
    ],
    "lock-elevator": [
      ["happy", "배가 갑실에 들어오면 문을 닫고, 물을 채우거나 빼서 안쪽 항구와 물높이를 똑같이 맞춰."],
      ["normal", "그다음 반대쪽 문을 열면 배가 빠져나가. 물이 배를 태워 주는 엘리베이터인 셈이야."],
      ["normal", "갑문은 월미도와 소월미도 사이에 있어. 큰 갑거로는 5만톤급 배도 지나갈 수 있대."],
      ["normal", "1950년 그 바다에서도 밀물과 썰물이 큰 몫을 했던 거 기억나? 인천 바다를 이해하는 열쇠는 물때야."],
    ],
    "cityhall-move": [
      ["happy", "인천은 1981년 직할시가 됐고, 1980년대 중반 구월동에 지상 5층 새 시청을 지어 옮겨 왔어."],
      ["normal", "그전엔 개항장 가까운 관동의 옛 인천부청사 건물을 시청으로 썼대. 1933년에 지은 건물이야."],
      ["normal", "1995년에는 이름이 인천광역시로 바뀌었어."],
      ["happy", "빈 땅이던 구월동이 이제는 길과 건물로 북적이는 동네가 됐지. 그런데 시청 앞은 지금 어떤 모습일까?"],
    ],
    "cityhall-aetteul": [
      ["happy", "담장과 주차장을 걷어 낸 자리에 잔디마당과 분수가 생겼어. 이름은 '인천애뜰'!"],
      ["normal", "2019년 시민 500명이 모인 토론회에서 투표로 이름을 정했대. '사랑 애(愛)'가 들어 있지."],
      ["normal", "그리고 2026년 7월, 제물포구·영종구·서해구·검단구가 생겨서 인천은 2군 9구가 됐어."],
      ["happy", "도시의 일을 의논하는 곳 앞마당이 모두의 쉼터가 됐다니, 멋지지 않아?"],
    ],
    "grandpark-mountain": [
      ["happy", "인천대공원은 남동구 장수동, 관모산과 상아산 사이에 자리 잡았어."],
      ["normal", "한 번에 뚝딱 만든 게 아니라, 오랜 시간에 걸쳐 수목원·습지원·숲학교 같은 시설을 조금씩 더했대."],
      ["normal", "숲과 호수가 함께 있어서 도시 한가운데의 큰 쉼터가 됐어."],
      ["happy", "할머니와 손주가 도시락을 먹던 그 호숫가, 봄이 되면 어떤 모습일까?"],
    ],
    "grandpark-blossom": [
      ["happy", "봄마다 인천대공원에서는 벚꽃축제가 열려. 2026년에는 4월 4일부터 11일까지였대."],
      ["normal", "남문 쪽 어린이동물원은 무료로 들어갈 수 있어. 월요일은 쉰대."],
      ["normal", "넓이가 약 266만㎡나 되고, 해마다 약 400만 명이 찾는대. 인천에 사는 사람보다 많은 숫자야!"],
      ["happy", "할머니가 손주와 다시 오겠다던 약속, 꼭 지켰을 거야."],
    ],
    "ara-dream": [
      ["happy", "경인아라뱃길은 배가 다니는 큰 물길, 운하야. 2012년 5월 25일에 열렸어."],
      ["normal", "고려·조선 사람들이 원통이고개 바위에 막혀 멈췄던 꿈이 800여 년 만에 이루어진 거야."],
      ["normal", "바다 쪽 끝에는 서해갑문이 있어. 인천항 갑문처럼 물높이를 맞춰 배를 드나들게 해."],
      ["happy", "원통이고개 일꾼 아저씨, 들리세요? 이제 배가 다녀요!"],
    ],
    "ara-sunset": [
      ["happy", "경인아라뱃길은 한강과 서해를 잇는 약 18km의 물길이야."],
      ["normal", "'정서진'은 서울 광화문에서 정확히 서쪽이라는 뜻이야. 강릉 정동진과 짝꿍이지."],
      ["normal", "조약돌 모양 노을종 너머로 해가 지고, 아라타워 전망대에 오르면 뱃길과 서해갑문이 한눈에 보여."],
      ["happy", "해가 뜨는 동쪽 끝과 해가 지는 서쪽 끝. 우리나라가 그 사이에 다 들어 있네!"],
    ],
    // 새 랜드마크 (2026-12-13)
    "emig-voyage": [
      ["normal", "1902년 12월, 120명 남짓이 제물포를 떠났어. 우리나라 첫 공식 이민이야."],
      ["normal", "일본 나가사키에서 큰 증기선 갤릭호로 갈아타고, 1903년 1월 하와이에 닿았지."],
      ["happy", "하와이에 닿은 1월 13일을 미국에서는 '미주 한인의 날'로 기념한대. 그 첫걸음을 뗀 곳이 바로 인천이야!"],
    ],
    "emig-sugarcane": [
      ["normal", "1902년부터 1905년까지 7천 명이 넘는 사람이 하와이로 건너가 사탕수수 농장에서 일했어."],
      ["normal", "힘들게 번 돈을 모아 고향을 돕고, 낯선 땅에 학교와 교회를 세우며 살아갔지."],
      ["happy", "그 이야기를 잊지 않으려고 2008년 인천에 우리나라 첫 이민사 박물관이 문을 열었어."],
    ],
    "landing-tide": [
      ["normal", "인천상륙작전은 1950년 9월 15일에 시작됐어. 6·25 전쟁의 흐름을 바꾼 작전이야."],
      ["normal", "인천 바다는 밀물과 썰물 차이가 10m 가까이 나서, 물이 가장 높을 때를 골라야 했어."],
      ["normal", "8개 나라의 배 261척이 함께했대. 선원 아저씨도 무사히 집에 돌아가셨기를."],
    ],
    "landing-hall": [
      ["normal", "인천상륙작전기념관은 1984년 9월 15일, 작전이 시작된 날과 같은 날짜에 문을 열었어."],
      ["normal", "물과 땅을 모두 달리는 차를 '수륙양용' 장갑차라고 해. 광장에서 실제 장갑차를 볼 수 있어."],
      ["happy", "할아버지가 손주 손을 꼭 잡고 계단을 내려가셔. 기억한다는 건, 다시 그런 일이 없게 하자는 약속이야."],
    ],
    "jayu-first": [
      ["happy", "자유공원은 1888년 응봉산 위에 만든 우리나라 첫 서양식 공원이야."],
      ["normal", "여러 나라 사람이 함께 산책하던 곳이라 '만국공원'이라고 불리기도 했어."],
      ["normal", "공원지기 아저씨 말처럼, 꼭대기에 서면 지금도 인천항이 한눈에 보여."],
    ],
    "jayu-tower": [
      ["normal", "1882년, 조선은 제물포에서 미국과 조약을 맺었어. 조선이 서양 나라와 맺은 첫 조약이야."],
      ["normal", "그로부터 100년 뒤인 1982년, 이 탑을 세웠지. 날 8개가 하늘의 한 점을 향해 모여."],
      ["happy", "화도진에도 이 조약 이야기가 남아 있어. 100년 전 약속이 이 탑으로 이어진 거야."],
    ],
    "daebul-guest": [
      ["happy", "대불호텔은 우리나라 최초의 서양식 호텔로 알려져 있어. 서양식 방에서 손님을 맞았대."],
      ["normal", "붉은 벽돌 3층 건물이었고, 배에서 내린 외국 손님들이 서울로 가기 전에 묵었어."],
      ["normal", "그런데 손님이 끊이지 않던 이 호텔에 큰 변화가 찾아와. 무슨 일일까?"],
    ],
    "daebul-glass": [
      ["normal", "1899년 경인선이 생기자 손님들은 기차로 바로 서울에 갔어. 그래서 호텔 손님이 줄었지."],
      ["normal", "호텔은 문을 닫고 중국 음식점 '중화루'가 되었다가 1978년에 헐렸어."],
      ["happy", "2011년 땅속에서 옛 흔적이 나왔고, 2018년 옛 모습을 본떠 전시관을 다시 지었어. 유리 바닥으로 그 흔적을 볼 수 있지!"],
    ],
    "sinpo-veg": [
      ["happy", "개항 뒤 이곳에는 생선 가게와 중국 사람들의 채소 가게, '푸성귀전'이 생겼어."],
      ["normal", "산둥에서 온 농부들이 양파, 당근, 토마토 같은 새 채소를 길러 팔았지."],
      ["happy", "지금 우리가 흔히 먹는 채소 가운데 몇몇은 이렇게 인천을 거쳐 퍼졌을지도 몰라!"],
    ],
    "sinpo-name": [
      ["normal", "개항 때부터 여러 나라 사람이 함께 장사한 역사를 살려, 2010년에 '신포국제시장'이 됐어."],
      ["normal", "2025년에는 인천시가 소중히 지켜야 할 '인천지역유산'으로 뽑았지."],
      ["happy", "산둥 농부의 양파부터 오늘의 닭강정까지, 이 시장은 늘 새로운 맛을 만났구나!"],
    ],
    "artp-warehouse": [
      ["happy", "창고지기 아저씨가 들으면 깜짝 놀라겠다! 그 창고에서 지금은 공연을 해."],
      ["normal", "인천아트플랫폼은 옛 창고와 사무실을 부수지 않고 고쳐서 2009년에 문을 열었어."],
      ["normal", "벽돌 벽과 노란 철문은 그대로 두고, 안쪽만 전시장과 공연장으로 바꾼 거야."],
      ["happy", "오래된 건물도 새 쓸모를 찾으면 다시 반짝일 수 있구나."],
    ],
    "artp-residency": [
      ["happy", "예술가가 한동안 머물며 작품을 만드는 걸 '레지던시'라고 해. 여기 오면 바다와 옛 건물이 다 그림 재료야."],
      ["normal", "가장 오래된 D동은 1888년에 지은 배 회사 사무소였어. 지금은 소중한 문화유산이야."],
      ["normal", "100년 넘은 건물 안에서 오늘의 그림이 태어나. 옛날과 지금이 한 지붕 아래 있는 셈이지."],
    ],
    "peace-view": [
      ["normal", "전망대에서 바다 건너 북한 땅까지는 2km 남짓이야. 땅으로 이어져 있다면 걸어서 30분쯤 걸릴 거리야."],
      ["normal", "할머니가 가리킨 넓은 들판은 연백평야야. 맑은 날엔 송악산도 보여."],
      ["happy", "이렇게 가까운데 갈 수 없다니… 그래서 이곳 이름이 '평화'전망대인가 봐."],
    ],
    "peace-bow": [
      ["normal", "망배단은 고향이 북한인 사람들이 고향 쪽을 보며 절하는 곳이야. 명절마다 많은 사람이 찾아와."],
      ["normal", "고향을 떠나 돌아가지 못하는 사람을 '실향민'이라고 해. 할아버지도 어린 시절 전쟁 때 고향을 떠나오셨대."],
      ["happy", "언젠가 할아버지가 저 바다를 건너 고향에 가실 수 있으면 좋겠다."],
    ],
    "asiad-games": [
      ["happy", "2014년 인천아시아경기대회의 개회식과 폐회식이 바로 이 경기장에서 열렸어."],
      ["normal", "안에는 한 바퀴 400m인 트랙과 천연 잔디 축구장이 있어."],
      ["normal", "쉼표 두 개가 서로 감싸는 듯한 지붕은 승무 춤의 소맷자락과 인천 바다의 물결을 닮았대."],
    ],
    "asiad-seats": [
      ["normal", "대회 때 약 6만 석이던 관중석을 끝난 뒤 약 3만 석으로 줄였어."],
      ["normal", "한쪽 관중석은 처음부터 대회 때만 쓰는 임시 좌석이었어."],
      ["happy", "큰 대회 뒤에도 경기장을 어떻게 쓸지 미리 생각한 거야. 너라면 이 빈자리를 어떻게 쓰고 싶어?"],
    ],
    // 새 랜드마크 (2026-12-13)
    "daeryong-refuge": [
      ["normal", "대룡시장은 6·25 전쟁 때 황해도 연백에서 피란 온 사람들이 만든 골목 시장이야."],
      ["normal", "곧 돌아갈 줄 알았던 사람들이 고향 시장을 그대로 본떠 가게를 열었대."],
      ["normal", "그 '곧'이 70년이 넘었어. 그래도 아주머니가 차린 골목은 지금도 고향 이야기를 들려줘."],
    ],
    "daeryong-bridge": [
      ["happy", "2014년에 교동대교가 놓였어. 그 전엔 배를 타야만 교동도에 갈 수 있었지."],
      ["normal", "북한과 아주 가까운 섬이라 군인 아저씨들이 다리 입구를 지켜보고 있어."],
      ["happy", "다리 덕분에 사람들이 찾아오고, 피란민들이 만든 옛 골목도 다시 북적여."],
    ],
    "muui-deck": [
      ["happy", "해상관광탐방로는 바다 위에 놓은 나무 데크 길이야. 절벽을 따라 바다 위를 걸어."],
      ["normal", "파도가 오랫동안 바위를 깎아 만든 굴을 '해식동굴'이라고 해."],
      ["normal", "길이 시작되는 하나개해변은 이름처럼 썰물 때 아주 넓은 갯벌이 드러나."],
    ],
    "muui-tide": [
      ["normal", "실미도는 사람이 살지 않는 무인도야. 썰물 때만 걸어서 건널 수 있어."],
      ["normal", "밀물과 썰물 시간은 날마다 조금씩 바뀌어. 그래서 '물때표'를 꼭 봐야 해."],
      ["happy", "바다는 멋지지만 무서울 때도 있어. 미리 알아보는 게 가장 좋은 안전 장비야!"],
    ],
  },

  // 결말 뒤에 나오는 미추의 편지. {name} = 학생 이름
  letter: {"greeting": "{name}에게", "body": ["안녕, 나의 등불지기. 나 미추야.", "처음 만난 날 기억나? 온통 잿빛이던 인천에서 너는 내 작은 불빛을 알아봐 줬어. 그때 나는 꺼지기 직전이었는데, 네가 \"여기서 무슨 일이 있었어?\" 하고 물어봐 준 순간 다시 따뜻해졌어.", "우리는 함께 갯벌 끝에 서 보고, 부두의 기적 소리를 듣고, 거센 바닷길을 건너고, 등대 계단을 올랐어. 오래 닫혀 있던 담장이 열리는 것도 봤지.", "그 모든 곳에 누군가의 하루가 있었어. 조개를 캐던 손, 등을 든 작은 손, 노를 잡은 손, 기름통을 진 손, 대문 앞에 등을 걸던 손. 그 손들이 나를 너에게까지 건네준 거야.", "이제 등불은 너에게 있어. 무겁게 느낄 필요는 없어. 할 일은 딱 두 가지야. 궁금하면 물어보기, 그리고 들은 이야기를 다른 사람에게 들려주기.", "오늘 집에 가면 가족에게 한번 물어봐. \"어렸을 때 인천은 어땠어요?\" 하고. 그 대답이 바로 여섯 번째 불씨가 될 거야.", "네가 이야기를 들려줄 때마다 나는 거기서 반짝일게. 정말 고마워."], "sign": "너의 첫 번째 친구, 시간 등불지기 미추가"},

  // 인물 이야기: 그 지역에서 랜드마크를 n개째 되살릴 때 n화가 나옵니다 (2026-12-03 추가)
  episodes: {
    songdo: [
      { title: "새벽 물때", lines: [
        ["normal", "등불 속에서 복례 할머니의 기억이 하나 떠올랐어. 같이 볼래?"],
        ["normal", "새벽 물이 빠지면 뻘로 나간단다. 바지락 캐서 시장에 팔면 우리 막내 학교 갈 차비가 되지.", "halmae"],
        ["normal", "이 등? 부평에서 시집올 때 내 선생님이 주신 거란다. 그래서 뻘에 나갈 땐 꼭 들고 나가지.", "halmae"],
        ["happy", "할머니는 물때를 시계처럼 외우고 계셨대. 달이 언제 뜨는지만 봐도 물이 언제 빠질지 아셨대."],
        ["normal", "뻘은 거짓말을 안 해. 부지런히 나오는 사람한테는 꼭 뭘 내어 주지.", "halmae"],
      ] },
      { title: "송도유원지의 여름", lines: [
        ["happy", "할머니의 기억 중에 반짝반짝 빛나는 여름날이 있어!"],
        ["happy", "그해 여름에는 큰맘 먹고 온 식구가 송도유원지에 갔단다. 모래사장에 앉아 도시락을 먹고, 아이들은 하루 종일 물장구를 쳤지.", "halmae"],
        ["normal", "그때는 바닷물이 동네 앞까지 찰랑찰랑 들어왔어. 그 바다가 이렇게 멀어질 줄은 몰랐지.", "halmae"],
        ["normal", "할머니는 그날 찍은 흑백 사진을 오래오래 간직하셨대. 사진 한 장에도 기억이 살아 있는 거야."],
      ] },
      { title: "트럭이 온 날", lines: [
        ["worried", "할머니의 두 번째 기억이야. 이번엔 조금 시끄러운 날이네."],
        ["worried", "오늘 아침엔 바다 끝에서 덤프트럭이 줄지어 들어오더라. 여기 흙을 붓고 새 도시를 짓는다지.", "halmae"],
        ["normal", "서운하냐고? 서운하지. 그래도 우리 손주들은 거기서 좋은 학교 다니고 좋은 일 하겠지.", "halmae"],
        ["worried", "좋은 것과 아쉬운 것이 한꺼번에 오는 날도 있구나, {name}."],
      ] },
      { title: "물길 읽는 법", lines: [
        ["happy", "할머니가 나를 높이 들고 물길 읽는 법을 가르쳐 주시던 기억이야!"],
        ["normal", "봐라, 물이 들어올 땐 저 골부터 차오른다. 골을 등지고 서 있으면 큰일 나. 늘 바다 쪽을 보고 서야 해.", "halmae"],
        ["surprised", "그래서 할머니 발자국만 밟고 오라고 하셨구나. 뻘에도 길이 있는 거야."],
        ["normal", "길을 아는 사람이 앞에 서서 불을 비추면, 뒤에 오는 사람은 안 넘어진단다.", "halmae"],
      ] },
      { title: "아파트로 이사하던 날", lines: [
        ["worried", "할머니가 갯벌을 떠나 새 아파트로 이사하던 날의 기억이야."],
        ["normal", "베란다에서 바다 쪽이 보이는 집으로 골랐다. 뻘은 이제 저만치 멀어졌지만, 눈 감으면 짠 냄새가 나.", "halmae"],
        ["normal", "이 등은 버리지 마라. 뻘에서 쓰던 건데, 이게 있으면 그 시절이 다 생각나.", "halmae"],
        ["happy", "할머니가 등을 창가에 걸어 두셨대. 그 등이 바로 나였어."],
      ] },
      { title: "손주와 저어새", lines: [
        ["happy", "할머니의 마지막 기억이야. 손주랑 남은 갯벌에 나온 날!"],
        ["happy", "할머니, 저 새 부리가 주걱 같아요! 할머니 어릴 때도 있었어요?", "@손주|2010년대 · 송도 갯벌|🧒"],
        ["normal", "있었지. 그때는 훨씬 많았단다. 너희가 이 뻘을 지켜 주면 저 새들도 계속 오겠지.", "halmae"],
        ["normal", "할머니는 그날 손주에게 갯벌 이야기를 아주 오래 해 주셨대. 그런데 손주가 자라 바빠지면서, 그 이야기를 다시 묻는 사람은 없었대."],
        ["worried", "창가의 등은 그렇게 조용히 식어 갔어. 내가 잿빛 도시를 혼자 떠돌게 된 건 아마 그때부터였을 거야."],
      ] },
    ],
    port: [
      { title: "부두의 심부름꾼", lines: [
        ["normal", "돌이의 기억이 하나 떠올랐어. 개항 무렵의 부두야."],
        ["normal", "나는 부모님이 안 계셔. 부두에서 짐을 나르고 심부름을 해서 먹고살아. 그래도 배 구경은 실컷 하지!", "dori"],
        ["happy", "밤배가 들어오면 이 등을 들고 손님들 발밑을 비춰 줘. 그럼 동전 한 닢씩 받거든.", "dori"],
        ["normal", "돌이는 작았지만, 누구보다 부두 길을 잘 알았대."],
      ] },
      { title: "낯선 말 배우기", lines: [
        ["surprised", "돌이가 외국 선원들에게 말을 배우던 기억이야!"],
        ["happy", "'헬로'는 안녕, '땡큐'는 고맙다는 뜻이래! 청국 아저씨한테는 '니하오'를 배웠어.", "dori"],
        ["normal", "말을 알면 심부름을 더 많이 할 수 있어. 그리고… 그 사람들 고향 이야기도 들을 수 있잖아.", "dori"],
        ["happy", "돌이에게 부두는 세상으로 열린 교실이었구나."],
      ] },
      { title: "기차를 꿈꾸다", lines: [
        ["normal", "철길이 놓이던 해, 돌이의 기억이야."],
        ["happy", "저 쇳길 끝에 한양이 있대! 언젠가 나도 저 기차를 타 볼 거야. 돈을 모으고 있어.", "dori"],
        ["worried", "그런데 어른들 말로는, 철길을 놓는 권리는 다른 나라가 가져갔대. 우리 땅인데 왜 그런 거지?", "dori"],
        ["normal", "돌이는 신나면서도 고개를 갸웃했어. {name}, 너라면 뭐라고 대답해 줄래?"],
      ] },
      { title: "첫 기차표", lines: [
        ["happy", "돌이가 드디어 기차를 탄 날의 기억이야!"],
        ["happy", "모은 돈으로 표를 샀어! 창밖으로 들판이 휙휙 지나가. 걸어서 아침부터 밤까지 꼬박 걸리던 길이 금방이야!", "dori"],
        ["normal", "그런데 말이야, 기차에서 내려서 돌아보니까 부두 등불이 그리웠어. 내 자리는 역시 거기인가 봐.", "dori"],
        ["happy", "멀리 가 본 사람만 아는 마음이 있대. 돌아올 곳이 있다는 것."],
      ] },
      { title: "등불을 건네다", lines: [
        ["normal", "돌이의 마지막 기억이야. 돌이는 어느새 어른이 됐어."],
        ["normal", "얘, 너 부두에서 심부름하지? 이 등 가져가. 밤배 들어오면 손님들 발밑 비춰 드려.", "@어른이 된 돌이|1900년대 · 제물포|⚓"],
        ["surprised", "고마워요, 아저씨! 그런데 이거 왜 저한테 주세요?", "@부두 아이|1900년대 · 제물포|👦"],
        ["happy", "나도 누가 이렇게 길을 비춰 줘서 컸거든. 이제 네 차례야.", "@어른이 된 돌이|1900년대 · 제물포|⚓"],
      ] },
    ],
    ganghwa: [
      { title: "뱃사공의 딸", lines: [
        ["normal", "아란이의 기억이 떠올랐어. 팔백 년 전 강화 바닷가야."],
        ["normal", "우리 아버지는 이 바다에서 제일가는 뱃사공이야. 물살이 어디서 꺾이는지 눈 감고도 안대.", "aran"],
        ["happy", "나도 언젠가 아버지처럼 될 거야. 그래서 밤마다 뱃머리에서 등을 들고 물길을 외워.", "aran"],
        ["normal", "아란이는 작은 손으로 큰 바다를 배우고 있었어."],
      ] },
      { title: "피란민의 밤", lines: [
        ["worried", "아란이의 두 번째 기억이야. 아주 바쁜 밤이었대."],
        ["worried", "오늘 밤에만 배가 열 번도 넘게 오갔어. 아기를 업은 아주머니, 지팡이 짚은 할아버지… 다들 겁먹은 얼굴이었어.", "aran"],
        ["normal", "그래서 등을 더 높이 들었어. 불빛이 보이면 사람들이 조금은 덜 무서워하거든.", "aran"],
        ["normal", "등불은 길만 비추는 게 아니라 마음도 비췄구나."],
      ] },
      { title: "폭풍 속 물길", lines: [
        ["surprised", "이 기억은 바람 소리부터 들려! 폭풍이 오던 밤이야."],
        ["worried", "아버지가 다치셔서 오늘은 내가 노를 잡았어. 파도가 배보다 높아!", "aran"],
        ["normal", "…괜찮아. 아버지가 가르쳐 주신 대로, 물살이 꺾이는 곳을 등불로 비추면 돼. 하나, 둘, 지금!", "aran"],
        ["happy", "아란이는 그날 밤 배에 탄 사람들을 모두 건너편에 내려 주었대!"],
      ] },
      { title: "섬에 뿌리내리기", lines: [
        ["normal", "섬에 궁궐이 서고 사람들이 자리를 잡던 때의 기억이야."],
        ["happy", "처음엔 잠깐 피해 온 줄 알았는데, 다들 여기서 밭을 갈고 집을 지어. 이제 이 섬이 우리 고향이야.", "aran"],
        ["normal", "나는 나루를 지키는 사람이 되기로 했어. 누가 건너오든, 건너가든 길을 비춰 주는 사람.", "aran"],
        ["normal", "그렇게 강화의 나루에는 늘 작은 불빛이 있었대."],
      ] },
      { title: "손녀에게", lines: [
        ["normal", "아란이의 마지막 기억이야. 아란이는 할머니가 되었어."],
        ["normal", "이 등은 내가 너만 할 때부터 들던 거란다. 이제 네가 들어라.", "@할머니가 된 아란|고려 후기 · 강화 나루|⛵"],
        ["surprised", "할머니, 저는 아직 물길을 다 몰라요.", "@손녀|고려 후기 · 강화 나루|👧"],
        ["happy", "괜찮다. 모르는 건 물어보면 되지. 묻고 듣고 하다 보면, 어느새 네가 길을 비추고 있을 거야.", "@할머니가 된 아란|고려 후기 · 강화 나루|⛵"],
      ] },
    ],
    yeongjong: [
      { title: "백 개의 계단", lines: [
        ["normal", "팔미도 아저씨의 기억이 떠올랐어."],
        ["normal", "등대까지 계단이 백 개가 넘는다네. 하루에도 몇 번씩 기름통을 지고 오르내리지.", "keeper"],
        ["happy", "힘들지 않냐고? 저 아래 바다에 배 불빛이 하나 지나가는 걸 보면 다리 아픈 것도 잊어버려.", "keeper"],
        ["normal", "아저씨는 계단 하나하나를 친구처럼 세며 올랐대."],
      ] },
      { title: "안개 낀 밤", lines: [
        ["worried", "아저씨의 두 번째 기억이야. 앞이 하나도 안 보이는 밤이야."],
        ["worried", "오늘처럼 안개가 짙으면 불빛도 멀리 못 가. 그래서 나팔도 불고 종도 친다네. 소리로라도 길을 알려 줘야지.", "keeper"],
        ["surprised", "안개… 우리가 싸우는 그 안개랑 닮았어."],
        ["normal", "안개가 아무리 짙어도, 불을 끄지 않고 소리를 멈추지 않으면 배는 돌아온다네.", "keeper"],
      ] },
      { title: "도시락을 든 아이", lines: [
        ["happy", "아저씨의 기억 중에 제일 따뜻한 날이야."],
        ["happy", "아버지! 어머니가 도시락 싸 주셨어요. 저도 등대 꼭대기 올라가 봐도 돼요?", "@아저씨의 딸|1900년대 · 팔미도|🍱"],
        ["normal", "그래, 올라오너라. 이 불이 왜 꺼지면 안 되는지 직접 보려무나.", "keeper"],
        ["normal", "아이는 그날 등대 꼭대기에서 바다를 오래오래 내려다봤대."],
        ["normal", "이 아이가 자라서 어디로 가게 될지, 그때는 아저씨도 몰랐대. 바다에서 아주 먼 들판이었지."],
      ] },
      { title: "마지막 당번", lines: [
        ["worried", "아저씨의 마지막 기억이야. 1950년 9월, 아주 긴장된 밤이었대."],
        ["worried", "전쟁 통에 이 등대 불이 한동안 꺼져 있었다네. 그런데 오늘 밤 누군가 다시 불을 밝히러 온다는구먼.", "@팔미도 아저씨|1950년 · 팔미도|🕯️"],
        ["normal", "나는 이제 나이가 많아. 그 사람들이 계단 길을 헤매지 않게 등을 들고 기다려야지. 자네도 이 불을 기억해 주겠나?", "@팔미도 아저씨|1950년 · 팔미도|🕯️"],
        ["happy", "그날 밤 다시 켜진 불빛을 따라 수많은 배가 인천 앞바다로 들어왔대. 그 기억이 지금 우리 등불 속에 있어."],
      ] },
    ],
    bupyeong: [
      { title: "줄사택 골목의 저녁", lines: [
        ["normal", "순이 어머니의 기억이 떠올랐어. 1944년, 줄사택 골목 끝 집이야."],
        ["worried", "옆집 아이가 또 문 앞에 쪼그리고 앉아 있구나. 아버지가 공장에서 늦게 오시는 날이면 늘 저래.", "mother"],
        ["normal", "아주머니네 등불이 켜져 있으면 덜 무서워요. 우리 아버지도 그 불 보고 골목을 찾아오신대요.", "@옆집 아이|1944년 · 줄사택 골목|👦"],
        ["normal", "이 등은 내가 시집올 때 팔미도 등대지기였던 우리 아버지가 주신 거란다. 바다에서 배를 비추던 불이지.", "mother"],
        ["normal", "어머니는 그날부터 등을 조금 더 높이 걸었대. 골목 사람들 모두가 볼 수 있게."],
      ] },
      { title: "산속에서 들려온 소리", lines: [
        ["worried", "1945년 봄, 순이 어머니의 기억이야. 밤마다 산 쪽에서 쿵쿵 소리가 들려."],
        ["worried", "함봉산에 굴을 판다더구나. 학생들까지 불려 간다는데… 우리 순이는 괜찮겠지.", "mother"],
        ["worried", "엄마, 걱정 마세요. 해 지면 꼭 엄마 등 보고 올게요.", "@순이|1945년 · 부평|👧"],
        ["normal", "그 굴은 지금도 산속에 남아 있어. 무서운 기억이지만, 잊지 않아야 다시는 그런 일이 없겠지."],
      ] },
      { title: "돌아온 딸", lines: [
        ["normal", "순이 어머니의 기억이야. 1945년 8월, 드디어 그날이 왔어."],
        ["happy", "광복이다! 공장 문이 열렸대! …저기, 저기 우리 순이가 걸어온다!", "mother"],
        ["happy", "엄마! 엄마가 걸어 둔 등 보고 집 찾아왔어요!", "@순이|1945년 · 부평|👧"],
        ["normal", "어머니는 그날 밤 등불을 끄지 않았대. 아직 돌아오지 못한 다른 집 아이들도 길을 찾으라고."],
      ] },
      { title: "학교 안 기와집", lines: [
        ["normal", "이번엔 순이의 기억이야. 어른이 된 순이는 동네 초등학교 선생님이 됐대!"],
        ["happy", "얘들아, 운동장 저 기와집 보이지? 옛날 부평 고을을 다스리던 관청이란다. 우리 학교가 그 마당 위에 있는 거야.", "@선생님이 된 순이|1950년대 · 부평초등학교|👩"],
        ["surprised", "선생님, 그럼 저 은행나무가 우리보다 훨씬 형이에요? 옛날 사람들은 저 나무 아래서 뭘 했어요?", "@어린 복례|1950년대 · 부평초등학교|📖"],
        ["normal", "맨 앞줄에서 질문이 제일 많던 그 아이 이름은 복례였대. 어디서 들어 본 이름 같지 않아?"],
        ["normal", "순이 선생님은 아이들에게 늘 말했대. 오래된 것 옆에서 자라는 건 행운이라고."],
      ] },
      { title: "담장이 열린 날", lines: [
        ["normal", "2019년, 할머니가 된 순이의 기억이야. 손녀 손을 잡고 담장 앞에 섰어."],
        ["worried", "엄마는 그 담장이 없어지는 걸 꼭 보고 싶어 하셨어요. 광복이 되고도 담장은 오래오래 그대로였거든요.", "@할머니가 된 순이|2019년 · 캠프마켓 앞|👵"],
        ["happy", "오늘 드디어 문이 열렸어요. 엄마, 보고 계시죠? 손녀 손 잡고 들어가 볼게요.", "@할머니가 된 순이|2019년 · 캠프마켓 앞|👵"],
        ["normal", "팔십 년을 기다린 마음이 손녀에게 건네졌어."],
      ] },
      { title: "산성에서 읽은 글", lines: [
        ["normal", "할머니가 된 순이의 마지막 기억이야. 손녀와 계양산성박물관에 왔어."],
        ["surprised", "할머니, 이 나무 조각은 천오백 년도 더 된 거래요! 산성 우물 속에서 나왔대요. 글씨가 아직 보여요!", "@손녀|2020년대 · 계양산성박물관|👧"],
        ["normal", "글로 남기면 이렇게 오래가는구나. 할머니도 엄마 이야기를 공책에 적어 둬야겠다.", "@할머니가 된 순이|2020년대 · 계양산성박물관|👵"],
        ["happy", "순이 할머니가 쓴 공책이 부평역사박물관에 기증됐대. 기억이 등불처럼 또 한 번 건네진 거야."],
      ] },
    ],
  },

  // 불씨를 n개 모았을 때 나오는 막간 이야기 (안개의 목소리). 다섯 개째는 finale 가 이어집니다.
  interludes: {
    "1": [
      ["surprised", "{name}, 잠깐! 불씨를 하나 모으고 나니 안개 속에서 무슨 소리가 들려."],
      ["worried", "…아무도… 물어보지 않았어… 우리 이야기를…", "@안개 속 목소리|어딘가 · 잿빛 안개|🌫️"],
      ["worried", "안개가 말을 하다니! 누군가를 해치려는 목소리는 아니었어. 오히려… 쓸쓸한 목소리였어."],
      ["normal", "어쩌면 안개는 잊힌 이야기들이 모인 걸까? 불씨를 더 모아 보면 알 수 있을 거야."],
    ],
    "2": [
      ["surprised", "불씨가 두 개가 되니까 등불이 한결 밝아졌어. 그런데 신기한 걸 발견했어."],
      ["normal", "우리가 옛사람들에게 질문하고 귀 기울인 곳마다 안개가 조금씩 옅어지고 있어."],
      ["normal", "…들어 줘서… 고마워…", "@안개 속 목소리|어딘가 · 잿빛 안개|🌫️"],
      ["happy", "{name}, 네가 묻는 것만으로도 안개가 걷힌다는 거야! 계속 물어보자."],
    ],
    "3": [
      ["worried", "불씨가 세 개야. 그런데 등불 속에서 이상한 기억이 떠올라."],
      ["worried", "다섯 사람 모두 등불을 다음 사람에게 건넸어. 그런데… 그다음 사람이 누구였는지가 기억나지 않아."],
      ["worried", "…건네받을 손이… 없었어…", "@안개 속 목소리|어딘가 · 잿빛 안개|🌫️"],
      ["normal", "등불이 이어지다가 어딘가에서 끊긴 걸까? {name}, 남은 불씨에 그 답이 있을 거야."],
    ],
    "4": [
      ["surprised", "불씨가 네 개! 이제 하나만 남았어. 안개가 마지막 지역으로 몰려가고 있어."],
      ["worried", "안개가 짙어질수록 등불이 떨려. 하지만 무섭지는 않아. {name}, 네가 곁에 있으니까."],
      ["normal", "…마지막까지… 들어 줄래…?", "@안개 속 목소리|어딘가 · 잿빛 안개|🌫️"],
      ["happy", "응, 끝까지 들을게! {name}, 마지막 불씨를 찾으러 가자. 안개의 비밀이 거기 있어."],
    ],
  },

  landmarks: {
    "neungheodae": [
      ["happy", "능허대의 정자에 색이 돌아왔어! 연못에 하늘이 비쳐."],
      ["normal", "372년 무렵, 백제 사신들이 바람을 기다리던 나루가 바로 여기였어."],
      ["surprised", "이제 알겠어. 문학산의 미추홀, 그리고 이 나루… 인천은 아주 옛날부터 바다 건너 세상과 이어지던 곳이었어."],
      ["normal", "나루 소년의 꿈은 그 뒤로도 이어졌을 거야. 부두에서, 하늘길에서… 인천 곳곳에서 또 만나게 될 것 같아."],
      ["happy", "(나루 소년의 목소리) 바다 건너 세상, 꼭 보러 가세요! 제 몫까지요!", "@나루 소년|372년 무렵 · 한나루|⛵"],
    ],
    "central-park": [
      ["happy", "센트럴파크의 물길이 다시 반짝여! 수상택시가 물살을 가르며 지나가."],
      ["normal", "2009년에 문을 연 우리나라 첫 해수공원. 약 1.8km 수로에 바닷물이 흘러."],
      ["normal", "(복례 할머니의 목소리) 허허, 바다가 공원 안까지 들어왔구나. 저 물에 바지락이라도 살면 좋으련만.", "halmae"],
      ["happy", "빌딩 사이로 바닷바람이 불어. 바다를 기억하는 공원이야."],
      ["normal", "{name}, 다음에 여기 오면 물을 한번 만져 봐. 그 짠맛이 옛 송도의 맛이야."],
    ],
    "city-museum": [
      ["happy", "인천도시역사관에 불이 켜졌어! 모형 도시 곳곳이 반짝여."],
      ["normal", "사진엽서 속 바닷가는 옛 송도유원지였어. 젊은 복례 할머니가 가족과 놀러 갔던 바로 그곳이야."],
      ["happy", "(복례 할머니의 목소리) 그 사진 아직 있단다. 애들이 물장구치던 그 여름이 다 들어 있지.", "halmae"],
      ["normal", "이름은 같아도, 옛 송도와 새 송도에는 서로 다른 기억이 담겨 있어. 둘 다 잊지 말자, {name}."],
      ["happy", "인천의 기억을 모은 이 집처럼, 내 등불도 기억을 하나씩 모으고 있어."],
    ],
    "dongincheon-station": [
      ["happy", "동인천역에 다시 사람들이 북적여! 축현역이라 불리던 때부터 이어진 발걸음이야."],
      ["normal", "보따리 든 장꾼, 교복 입은 학생, 그리고 오늘의 우리까지. 모두 이 역을 지나갔어."],
      ["normal", "지금 역 건물은 1989년에 백화점과 함께 지은 큰 건물이래."],
      ["happy", "돌이가 보면 깜짝 놀라겠지? '고개 넘어 장터가 건물 안으로 들어왔네!' 하고."],
      ["normal", "{name}, 사람이 모이는 곳엔 이야기도 모여. 이 역은 인천의 이야기 정거장이야."],
    ],
    "naedong-anglican": [
      ["happy", "언덕 위 돌 성당에 종소리가 돌아왔어!"],
      ["normal", "이 자리에서 아픈 사람들을 돌보던 병원의 기억도 함께 깨어났어."],
      ["normal", "전쟁으로 무너졌다가 돌로 다시 섰지. 다시는 쉽게 부서지지 말라는 마음이었을까?"],
      ["happy", "돌이가 다 나은 손을 흔들며 부두로 뛰어 내려가. 이제 하나도 안 아프대."],
      ["normal", "{name}, 처음 온 낯선 사람에게도 손을 내밀던 언덕이야. 그 온기를 기억해 줘."],
    ],
    hwadojin: [
      ["happy", "화도진에 깃발이 다시 올랐어!"],
      ["normal", "바다를 지키던 곳에서, 낯선 나라와 처음 손을 잡았다니 신기하지?"],
    ],
    baedari: [
      ["happy", "노란 책방에 불이 켜졌어! 헌책 냄새가 골목에 가득해."],
      ["normal", "낡은 책 한 권이 누군가에게는 꿈으로 가는 다리였어."],
    ],
    "changyeong-school": [
      ["happy", "붉은 벽돌 학교가 제 모습을 찾았어!"],
      ["normal", "이 교실에서 나온 아이들의 목소리가 인천을 깨웠어."],
      ["normal", "글을 배우면 넓은 세상을 본다던 어머니 말씀, 기억나? 그 아이들이 정말 넓은 세상을 꿈꿨어."],
      ["worried", "작은 깃발을 품에 넣던 손은 많이 떨렸을 거야. 그래도 놓지 않았지."],
      ["normal", "{name}, 지금 네가 다니는 교실에도 그런 용기가 숨어 있을지 몰라."],
    ],
    "sinheung-school": [
      ["happy", "신흥중학교에 색이 돌아왔어! 운동장에 발소리가 가득해."],
      ["normal", "역사는 박물관에만 있는 게 아니야. 매일 드나드는 교문에도 사십 년 넘는 이야기가 쌓여 있었어."],
      ["normal", "만 명이 넘는 학생들이 이 문을 지나 세상으로 나갔대."],
      ["happy", "{name}, 네가 오늘 학교에서 보낸 하루도 언젠가 누군가에게 소중한 역사가 될 거야."],
    ],
    "sudoguksan-museum": [
      ["happy", "달동네의 골목 불빛이 다시 켜졌어!"],
      ["normal", "가난했지만 서로 기대어 살던 사람들의 온기가 여기 남아 있어."],
      ["normal", "2026년에는 더 크게 고쳐 지어 다시 문을 열었대. 기억을 지키는 집이 더 넓어진 거야."],
      ["happy", "물지게 아이도, 관람객 할아버지도, 오늘의 우리도 이 골목에서 만났네."],
      ["normal", "{name}, 동네는 사라져도 누군가 기억해 주면 안개는 내려앉지 못해."],
    ],
    paeru: [
      ["happy", "패루가 다시 붉고 금빛으로 빛나! 문 너머로 차이나타운이 보여."],
      ["normal", "백사십 년 전, 바다를 건너온 사람들이 이 골목에서 새 삶을 시작했어."],
    ],
    "incheon-station": [
      ["happy", "들려? 인천역에 다시 기적 소리가 울려!"],
      ["normal", "우리나라 철길의 역사가 바로 여기에서 시작됐어."],
      ["happy", "돌이는 결국 모은 돈으로 표를 샀대. 창밖으로 들판이 휙휙 지나갔다나!"],
      ["normal", "불타 버린 역도 다시 섰고, 기차는 오늘도 떠나. 끊어져도 다시 잇는 것, 그게 철길이야."],
      ["normal", "{name}, 다음에 1호선을 타면 첫 기적 소리를 한번 떠올려 봐."],
    ],
    "wolmi-observatory": [
      ["surprised", "월미산 꼭대기에 유리 전망대가 나타났어! 항구가 한눈에 보여."],
      ["normal", "오래 닫혀 있던 산이 이제는 누구나 오르는 곳이 됐어."],
      ["normal", "저 아래 어딘가가 돌이가 뛰어다니던 부두 쪽이야. 배들이 여전히 드나들어."],
      ["happy", "할아버지는 노을을 보며 한참 서 계셨어. 그리고 '고맙다' 한마디 하셨지."],
      ["normal", "{name}, 높은 곳에 오르면 지나온 길이 보여. 오늘 우리가 걸어온 개항장 길처럼."],
    ],
    "wolmi-sea-train": [
      ["surprised", "월미바다열차에 색이 돌아왔어! 파란 철길 위로 하얀 열차가 다시 달려."],
      ["normal", "9년 동안 멈춰 있던 철길이 안전하게 고쳐져서 이제는 누구나 바다 위 하늘길을 달려."],
      ["happy", "{name}, 창밖을 봐. 인천항, 월미산, 서해 노을이 차례로 지나가."],
    ],
    "wolmi-theme-park": [
      ["surprised", "월미테마파크에 색이 돌아왔어! 대관람차 곤돌라가 빨강, 노랑, 파랑으로 반짝여."],
      ["happy", "바이킹도, 드롭 타워도, 디스코팡팡도 다시 신나게 움직여."],
      ["normal", "전쟁의 기억을 품은 섬이 이제는 아이들 웃음소리로 가득해. 월미도가 걸어온 길이 참 길다."],
    ],
    "yeongjong-bridge": [
      ["surprised", "영종대교가 바다 위에 다시 걸렸어! 위로는 자동차, 아래로는 기차가 달려."],
      ["happy", "이 다리가 놓인 날부터 영종도는 더는 외딴섬이 아니었어."],
      ["normal", "2000년에 이 다리가 먼저 놓이고, 이듬해 공항이 문을 열었어. 하늘 문으로 가는 길이 미리 깔린 거야."],
      ["normal", "나루터에서 차례를 기다리던 사람들의 마음이 이 다리 위에 고스란히 실려 있는 것 같아."],
      ["happy", "{name}, 다리 불빛이 물에 비쳐 반짝여. 섬과 뭍이 손을 꼭 잡은 것 같지?"],
    ],
    chamseongdan: [
      ["happy", "마니산 꼭대기에 참성단이 돌아왔어! 둥근 단 위에 네모난 단이 보이지?"],
      ["normal", "아주 오래전부터 사람들은 여기에서 하늘을 올려다봤어."],
    ],
    "ganghwa-anglican": [
      ["surprised", "기와지붕 위에 십자가라니! 강화성당이 제 모습을 찾았어."],
      ["normal", "겉은 한옥, 안은 바실리카. 궁궐을 짓던 도편수의 솜씨로 1900년에 세운 집이야."],
      ["normal", "언덕 위에 앉은 모습이 정말 커다란 배 같아. 종소리가 바다 쪽으로 퍼져 나가."],
      ["happy", "서로 다른 두 문화가 한 지붕 아래에서 만난 집이야."],
      ["normal", "낯선 것을 밀어내지 않고 우리 식으로 품어 안은 마음, 그것도 강화가 남긴 기억이야."],
    ],
    "bupyeong-museum": [
      ["happy", "부평역사박물관에 불이 켜졌어! 부평의 기억이 여기 다 모여 있어."],
      ["normal", "들판의 농기구, 공장의 명찰, 열린 담장의 사진이 한 줄로 이어져 있어."],
      ["normal", "그리고 순이 할머니의 공책. 어머니의 등불 이야기가 이제 모두의 이야기가 됐어."],
      ["happy", "누구든 와서 들여다봐 주면, 낡은 물건들도 다시 말을 걸어올 거야."],
      ["normal", "기억하는 사람이 있는 한, 이 도시의 색은 사라지지 않아."],
    ],
    gtower: [
      ["surprised", "우와, G타워가 제 모습을 찾았어! 유리창에 송도 하늘이 그대로 비치네."],
      ["happy", "저 안에서 송도·영종·청라 세 도시의 내일을 준비하고 있대."],
    ],
    tribowl: [
      ["happy", "트라이볼이 물 위에 떠올랐어! 세 개의 그릇이 다시 반짝여."],
      ["normal", "거꾸로 뒤집힌 듯한 저 모양, 이제는 왜 그런지 설명할 수 있지?"],
    ],
    "posco-tower": [
      ["surprised", "고개가 뒤로 넘어가겠어! 포스코타워가 구름을 뚫고 나타났어."],
      ["happy", "한때 우리나라에서 가장 높았던 건물이야. 갯벌이던 곳에 이런 탑이 서다니!"],
      ["normal", "높이 305m, 지상 68층. 처음 이름은 '동북아무역타워'였지."],
      ["normal", "복례 할머니가 조개를 캐던 뻘 위에, 이제 구름을 찌르는 탑이 서 있어."],
      ["happy", "높은 곳에서 내려다보니 알겠어. 송도는 바다와 도시가 손을 잡고 있는 곳이야."],
    ],
    "writing-museum": [
      ["happy", "하얀 두루마리가 스르르 펼쳐졌어! 세계의 글자들이 돌아왔네."],
      ["normal", "2023년 6월에 문을 연, 프랑스·중국에 이어 세계 세 번째 문자 박물관이야."],
      ["normal", "글자가 없었다면 나도 옛 기억을 전해 줄 수 없었을 거야. 기록은 시간 여행의 열쇠거든."],
      ["happy", "{name}, 오늘 본 것을 한 줄이라도 적어 두자. 그게 안개를 걷는 가장 쉬운 방법이야."],
    ],
    "art-center": [
      ["happy", "들려? 아트센터에 음악이 다시 흐르고 있어!"],
      ["normal", "지휘자의 손짓처럼 생긴 지붕 아래로 수많은 소리가 하나로 모이는 곳이야."],
      ["normal", "2018년 11월에 문을 연, 바다와 맞닿은 송도의 대표 공연장이래."],
      ["normal", "할머니가 듣던 파도 소리 위에, 이제는 바이올린 소리가 겹쳐 흘러."],
      ["happy", "언젠가 {name}도 이 객석에 앉아 첫 박수를 쳐 줘."],
    ],
    dapdong: [
      ["happy", "댕, 댕! 답동성당의 종소리가 돌아왔어."],
      ["normal", "붉은 벽돌 하나하나에 백 년이 넘는 시간이 쌓여 있구나."],
    ],
    "open-port-museum": [
      ["happy", "돌로 지은 옛 은행에 다시 불이 켜졌어!"],
      ["normal", "돈을 다루던 곳이 이제는 개항의 기억을 지키는 박물관이 되었네."],
      ["normal", "둥근 돔 아래에서 주판 소리 대신 아이들 발소리가 울려."],
      ["happy", "상인 아저씨가 봤다면 '허허, 내 자루보다 귀한 게 들었구먼!' 하셨을 거야."],
      ["normal", "{name}, 건물도 사람처럼 새 일을 맡으며 오래오래 살아가는구나."],
    ],
    hongyemun: [
      ["happy", "무지개 돌문이 열렸어! 언덕 너머 바람이 불어와."],
      ["normal", "이 문을 누가 왜 뚫었는지 알고 지나가면, 길이 다르게 보일 거야."],
    ],
    "macarthur-statue": [
      ["happy", "안개가 걷히고 동상이 다시 바다를 바라보고 있어."],
      ["normal", "1950년 가을, 저 바다에서 전쟁의 흐름이 바뀌었지."],
      ["normal", "그날 밤 배들의 길을 비춘 건 팔미도 등대의 작은 불빛이었어."],
      ["worried", "이긴 이야기만 기억하면 반쪽이야. 집을 잃고 다친 사람들도 이 바다를 보며 울었을 거야."],
      ["normal", "{name}, 이 언덕에 서면 평화가 얼마나 귀한지 바닷바람이 알려 주는 것 같아."],
    ],
    jeondeungsa: [
      ["happy", "풍경 소리가 다시 울려! 전등사의 기억이 돌아왔어."],
      ["normal", "산성이 절을 품고, 절은 나라의 기록을 품었던 곳이야."],
    ],
    chojijin: [
      ["happy", "초지진의 깃발이 다시 펄럭여!"],
      ["normal", "소나무의 상처는 이 바닷길을 지키려던 사람들의 기억이야."],
    ],
    goryeogung: [
      ["happy", "외규장각의 책장이 다시 채워졌어!"],
      ["normal", "섬으로 옮겨 온 궁궐, 바다를 건너갔다 돌아온 책들. 강화도는 기억을 지키는 섬이구나."],
    ],
    "jemulpo-club": [
      ["happy", "제물포구락부에 불이 켜졌어! 120여 년 전 피아노 소리가 들리는 것 같아."],
      ["normal", "여러 나라 사람이 한 언덕에 모여 살던 때의 기억이야."],
      ["happy", "편지 심부름 끝! 오늘은 문 앞에서 '땡큐'를 두 번이나 들었어.", "dori"],
      ["worried", "즐거운 음악 뒤에는 나라마다 나뉜 계단과, 우리 법이 닿지 않던 구역이 있었지."],
      ["normal", "{name}, 반짝이는 것과 아픈 것을 함께 기억하는 것. 그게 개항장을 제대로 보는 방법이야."],
    ],
    "jajang-museum": [
      ["happy", "킁킁, 짜장면 냄새! 옛 공화춘의 기억이 돌아왔어."],
      ["normal", "바다를 건너온 사람들이 이 거리에서 새 삶을 시작했지. 음식에도 역사가 담겨 있구나."],
      ["happy", "(아저씨의 목소리) 내 국수 그릇이 박물관에 간다고? 허허, 오래 살고 볼 일이구먼.", "@음식점 주인|1900년대 초 · 청국 조계|🍜"],
      ["normal", "고향을 그리워하면서도 이웃이 된 사람들. 그 마음도 이 그릇에 담겨 있어."],
      ["normal", "{name}, 다음에 짜장면을 먹을 땐 바다 건너온 아저씨를 한 번 떠올려 줘."],
    ],
    dolmen: [
      ["surprised", "고인돌이 깨어났어! 수천 년을 한자리에서 버틴 돌이야."],
      ["happy", "이 돌을 세우려고 온 마을이 힘을 모았겠지? 지금은 온 세계가 함께 지키는 유산이 됐어."],
    ],
    gwangseongbo: [
      ["normal", "광성보의 성벽에 색이 돌아왔어. 이곳에서 끝까지 싸운 사람들이 있었지."],
      ["worried", "문을 닫을지 열지, 그때 사람들도 정말 많이 고민했을 거야. 우리가 기억해 주자."],
    ],
    "incheon-bridge": [
      ["surprised", "인천대교의 두 주탑이 안개를 뚫고 솟았어! 정말 높다!"],
      ["happy", "큰 배는 다리 아래로, 자동차는 다리 위로. 바다 위에 놓인 21km짜리 길이야."],
      ["normal", "주탑에서 내려온 케이블이 다리 바닥을 꽉 붙잡고 있어. 이런 다리를 사장교라고 해."],
      ["normal", "2009년에 이 길이 열리면서 송도와 영종도가 이웃이 되었어."],
      ["happy", "다리 불빛이 바다 위에 길게 이어져. 꼭 등대 불빛이 줄지어 선 것 같아!"],
    ],
    "icn-terminal": [
      ["happy", "터미널에 불이 들어왔어! 세계 곳곳으로 가는 문이 다시 열렸네."],
      ["normal", "영종도와 용유도 사이 바다를 메운 땅 위에, 2001년부터 하늘 문이 열려 있어."],
      ["normal", "둑을 쌓던 감독 아저씨, 첫 손님을 기다린 직원, 나루터의 섬 주민. 모두의 기억이 여기 모였어."],
      ["normal", "배로만 오던 섬이 이제는 세계와 이어진 곳이 됐어."],
      ["happy", "언젠가 {name}도 여기서 먼 여행을 떠나겠지? 그때 이 이야기를 떠올려 줘."],
    ],
    "songdo-tidalflat": [
      ["happy", "갯벌이 다시 반짝여! 물길 사이로 저어새가 걸어 다녀."],
      ["happy", "(복례 할머니의 목소리) 아이고, 아직 이만큼 남아 있었구나. 저어새들이 올해도 왔네.", "halmae"],
      ["normal", "바다를 메운 뒤 남은 갯벌을 습지보호지역으로 지키고, 2014년엔 람사르 습지가 됐어."],
      ["normal", "빌딩 숲 바로 곁의 이 갯벌이, 옛 송도의 얼굴을 아직 간직하고 있어."],
      ["normal", "도시와 갯벌이 함께 사는 방법을 찾는 것, 그게 이제 우리 숙제야."],
    ],
    "munhaksan": [
      ["surprised", "여기가 문학산이야! 아주 먼 옛날 비류가 '미추홀'이라는 나라를 세웠다고 전해지는 곳이지."],
      ["normal", "내 이름 '미추'가 바로 여기서 왔어. 인천에서 가장 오래된 이야기가 시작된 산이야."],
      ["happy", "꼭대기 봉수대에서 불을 피워 소식을 전했대. 어쩌면 내 첫 불빛도 여기서 붙었을지 몰라."],
      ["normal", "오랫동안 닫혀 있다가 2015년에 다시 열린 꼭대기. 이제 누구나 올라와 인천을 내려다봐."],
      ["happy", "아주 먼 옛날의 나라와 오늘의 도시가 한 산 위에서 만나는 거야, {name}."],
    ],
    "gapgotdon": [
      ["happy", "갑곶돈대의 성벽에 색이 돌아왔어!"],
      ["happy", "(아란이의 목소리) 여기야! 내가 등불로 물길을 비추던 나루가 바로 이 앞이야.", "aran"],
      ["normal", "1232년엔 거센 물살이 성벽이었고, 1679년엔 돌로 쌓은 돈대가 섰어."],
      ["worried", "1866년에는 낯선 배들이 이 나루로 들어왔지. 이 작은 나루가 겪은 일이 참 많아."],
      ["normal", "몽골군이 건너지 못한 그 바다 위에, 지금은 다리가 놓였네."],
      ["happy", "아란이가 이 다리를 보면 뭐라고 할까? '이제 아무도 안 무섭겠다!' 하고 웃겠지?"],
    ],
    "palmido-lighthouse": [
      ["surprised", "팔미도 꼭대기에 하얀 등대 두 개가 나란히 섰어!"],
      ["happy", "(아저씨의 목소리) 내가 지키던 그 불은 백 년을 일했다네. 이제는 옆의 새 등대가 일하고, 옛 등대는 쉬면서 이야기를 들려주지.", "@팔미도 아저씨|1950년 · 팔미도|🕯️"],
      ["normal", "1903년의 첫 불, 1950년 그 밤의 불. 이 작은 불빛이 바다의 큰 순간마다 길을 밝혔어."],
      ["normal", "아래에서 손을 흔들던 딸아이도, 계단 아래서 등을 들고 기다리던 아저씨도 다 이 불빛 속에 있어."],
      ["happy", "{name}, 아저씨 손에 있던 그 작은 등… 이제 조금씩 생각이 날 것 같아."],
    ],
    "camp-market": [
      ["happy", "캠프마켓의 담장이 열렸어! 잔디밭에서 아이들 웃음소리가 들려."],
      ["normal", "붉은 벽돌 건물들이 햇빛을 받아 반짝여. 낡은 굴뚝도 이제는 조용히 서 있기만 해."],
      ["happy", "(순이 어머니의 목소리) 팔십 년이 걸렸구나. 아이들이 마음껏 뛰노는 걸 보니, 이제 기다림을 내려놓아도 되겠다.", "mother"],
      ["normal", "할아버지가 아이 손을 잡고 천천히 걸어가셔. 담장 밖에서만 보던 길을 이제 안에서 걷는 거야."],
      ["normal", "기다림 끝에 돌아온 땅이야. 이곳을 어떻게 가꿀지는 이제 우리가 정할 차례야."],
    ],
    "gyeyang-fortress": [
      ["happy", "계양산성박물관에 불이 켜졌어! 뒤쪽 산비탈로 돌성벽이 굽이굽이 이어져."],
      ["normal", "돌을 나르던 아저씨의 땀방울, 우물가 소년의 글 읽는 소리가 아직 들리는 것 같아."],
      ["surprised", "여기가 우리나라 첫 산성 전문 박물관이래. 성 하나에 이야기가 이렇게 많다니!"],
      ["normal", "천 년 넘은 성벽과 우물 속 글이 이 산을 지켜 왔어."],
      ["happy", "{name}, 너도 오늘 본 걸 어딘가에 적어 둬. 천 년 뒤 누군가 읽어 줄지도 몰라."],
    ],
    "bupyeong-dohobu": [
      ["happy", "부평도호부청사가 제 모습을 찾았어! 처마 끝이 살짝 들려 있네."],
      ["normal", "은행나무 잎이 바람에 흔들려. 600년 동안 이 마당의 모든 일을 지켜봤겠지."],
      ["normal", "곡식 자루를 지던 사람들, 장부를 쓰던 아전 아저씨, 그리고 지금 뛰노는 아이들까지."],
      ["surprised", "어른이 된 순이도 이 학교 선생님이 됐대. 이 나무 아래서 아이들을 가르쳤을까?"],
      ["normal", "옛날 부평 고을의 중심이 바로 여기였어. 지금은 아이들이 그 옆에서 자라고 있지."],
    ],
    "mitsubishi-houses": [
      ["normal", "줄사택에 색이 돌아왔어. 작은 문마다 누군가의 저녁이 있었겠지."],
      ["normal", "저녁 짓는 냄새, 아버지를 기다리던 아이, 골목 끝 등불 하나."],
      ["happy", "(순이 어머니의 목소리) 저 골목 아이들도 모두 무사히 자랐으면 했단다. 기억해 줘서 고맙구나.", "mother"],
      ["normal", "강제동원의 아픈 이야기를 품은 집이지만, 서로를 비춰 주던 이웃의 온기도 남아 있어."],
      ["happy", "이제 이 골목은 그때 이야기를 들려주는 곳이 됐어. 오늘 우리가 들은 것처럼."],
    ],
    "bupyeong-tunnel": [
      ["normal", "함봉산의 굴 앞이 환해졌어. 숲은 다시 초록빛이야."],
      ["normal", "밤마다 울리던 쿵쿵 소리 대신, 이제는 새소리와 아이들 발소리가 들려."],
      ["worried", "(순이 어머니의 목소리) 그 봄밤엔 산 쪽만 봐도 가슴이 철렁했지. 이젠 숲이 참 푸르구나.", "mother"],
      ["normal", "해설사 선생님의 손전등이 오늘도 굴 안을 비춰. 어두운 기억을 밝히는 작은 등불처럼."],
      ["normal", "이 굴은 이제 전쟁이 아니라 평화를 배우는 곳이야."],
    ],
    // 새 랜드마크 11곳 (2026-12-05)
    "incheon-dohobu": [
      ["happy", "인천도호부 관아에 색이 돌아왔어! 문학산 아래가 다시 고을의 중심이 된 것 같아."],
      ["normal", "1459년 도호부로 올라간 인천. 사또가 고을을 돌보던 곳이 바로 여기였어."],
      ["normal", "지금은 아이들 곁에서 동헌과 객사가 조용히 나이를 먹고 있어."],
      ["happy", "(관아 사령의 목소리) 길을 비켜라! …허허, 이젠 아이들이 먼저 지나가야지.", "@관아 사령|조선 시대 · 인천도호부|🥁"],
      ["normal", "부평과 인천, 두 도호부가 나란히 이 땅을 돌봤다는 걸 기억하자."],
    ],
    "incheon-hyanggyo": [
      ["happy", "인천향교에 색이 돌아왔어! 홍살문도 다시 붉게 빛나."],
      ["normal", "앞에는 배우는 명륜당, 뒤에는 성현을 모신 대성전. '전학후묘'라고 부르는 배치래."],
      ["normal", "인천도호부 관아 바로 옆이라, 고을을 다스리는 곳과 배우는 곳이 나란히 있었던 거야."],
      ["normal", "옛 배움터 바로 곁에서 오늘의 아이들도 자라고 있어."],
      ["happy", "바다를 보며 고민하던 유생도, 새 학교에 들어간 아이도… 다 배우고 싶은 마음이었어, {name}."],
    ],
    woninjae: [
      ["happy", "원인재에 색이 돌아왔어! 소나무도 다시 초록빛이야."],
      ["normal", "이름 하나에도 기억이 담겨 있어. 우리 동네 이름의 뜻도 찾아볼까?"],
    ],
    gulpocheon: [
      ["happy", "굴포천에 색이 돌아왔어! 물소리가 들려."],
      ["normal", "흙을 파던 손도, 덮개를 걷어 낸 손도 모두 이 물길을 지켜 왔어."],
    ],
    "bupyeong-hyanggyo": [
      ["happy", "부평향교에 색이 돌아왔어! 명륜당 마루가 반짝여."],
      ["normal", "담 너머를 기웃거리던 아이가 그 마루에 앉아 글을 읽던 모습이 떠올라."],
      ["normal", "뒤쪽 대성전 지붕 너머로 계양산이 든든하게 서 있어."],
      ["happy", "계양산성 우물가의 소년도, 향교의 교생도 글을 읽으며 자랐어. 이 땅엔 배우는 아이들이 끊이지 않았네."],
      ["normal", "들판 아이도 글을 배우던 곳. 배움의 문은 생각보다 넓었어."],
    ],
    yeongjongjin: [
      ["happy", "영종진에 색이 돌아왔어! 태평루 위로 바닷바람이 불어."],
      ["normal", "'태평'이라는 이름처럼, 이 바다가 늘 평화롭기를."],
    ],
    yonggungsa: [
      ["happy", "용궁사에 색이 돌아왔어! 느티나무 잎이 바람에 반짝여."],
      ["normal", "공항 가까운 섬에도 천 년 이야기가 숨어 있었구나."],
    ],
    mulchido: [
      ["happy", "물치도에 색이 돌아왔어! 숲이 다시 짙은 초록이야."],
      ["normal", "작은 섬 하나가 바닷길의 역사를 모두 지켜보고 있었어."],
    ],
    yeonmudang: [
      ["normal", "연무당 옛터에 색이 돌아왔어. 작은 비석이지만 큰 이야기를 품고 있지."],
      ["worried", "힘이 약할 때는 불리한 약속을 하게 될 수도 있어. 그래서 우리가 역사를 배우는 거야."],
    ],
    deokjinjin: [
      ["happy", "덕진진의 공조루에 색이 돌아왔어! 무지개 모양 문도 다시 환해."],
      ["normal", "대포는 이제 바다를 겨누지 않아. 오늘은 사람들이 이 길을 걸으며 그날을 배워."],
    ],
    yongheunggung: [
      ["happy", "용흥궁에 색이 돌아왔어! 마당의 비각도 환해졌네."],
      ["normal", "궁궐보다 작은 이 집에서, 한 사람의 삶이 완전히 바뀌었어."],
    ],
    // 이야기 호흡 늘리기 (2026-12-05)
    "gtower": [
      ["surprised", "우와, G타워가 제 모습을 찾았어! 유리창에 송도 하늘이 그대로 비치네."],
      ["happy", "저 안에서 송도·영종·청라 세 도시의 내일을 준비하고 있대."],
      ["normal", "녹색기후기금(GCF) 사무국도 여기 있어. G에 담긴 Green·Global·Growth, 그 뜻 그대로야."],
      ["normal", "2003년 빈 땅 위의 지도, 그리고 지금 이 탑. 그 사이에 얼마나 많은 사람이 애썼을까?"],
      ["happy", "(공무원 아저씨의 목소리) 꼬마 손님들, 다음엔 너희가 이 도시를 이끌어 줘야 한다!", "@공무원|2010년대 · G타워|🗺️"],
    ],
    "tribowl": [
      ["happy", "트라이볼이 물 위에 떠올랐어! 세 개의 그릇이 다시 반짝여."],
      ["normal", "거꾸로 뒤집힌 듯한 저 모양, 이제는 왜 그런지 설명할 수 있지?"],
      ["happy", "그릇 안에서는 공연과 전시, 축제가 열린대. 누구나 들어와 즐기는 복합문화예술공간이야."],
      ["normal", "송도, 영종, 청라. 세 도시가 한 물가에 모여 노래하는 것 같아."],
      ["happy", "해설사님이 손을 흔드셨어. '다음엔 공연 보러 오렴!' 꼭 그럴게요!"],
    ],
    "woninjae": [
      ["happy", "원인재에 색이 돌아왔어! 소나무도 다시 초록빛이야."],
      ["normal", "인주 이씨 집안에서 왕비가 여럿 나와, 고을 이름과 등급이 차례로 높아졌대."],
      ["happy", "(인주 고을 사람의 목소리) 허허, 우리 고을 이름을 아직도 부르고 있구려. 그럼 됐소.", "@인주 고을 사람|고려 시대 · 인주|🏮"],
      ["normal", "역 이름, 도시 이름… 이름 하나에도 기억이 담겨 있어."],
      ["happy", "{name}, 우리 동네 이름의 뜻도 찾아볼까? 가족에게 물어보는 것도 좋아."],
    ],
    "dapdong": [
      ["happy", "댕, 댕! 답동성당의 종소리가 돌아왔어."],
      ["normal", "붉은 벽돌 하나하나에 백 년이 넘는 시간이 쌓여 있구나."],
      ["normal", "벽돌을 나르던 일꾼 아저씨와, 그 위에 새 벽을 쌓은 아들도 어디선가 이 종소리를 듣고 있을 것 같아."],
      ["normal", "세 종탑은 오늘도 바다를 보고 서 있어. 배를 타고 돌아오는 사람들이 가장 먼저 찾던 얼굴이었겠지."],
      ["happy", "{name}, 손으로 쌓은 것에는 마음도 함께 쌓이나 봐."],
    ],
    "hongyemun": [
      ["happy", "무지개 돌문이 열렸어! 언덕 너머 바람이 불어와."],
      ["normal", "이 문을 누가 왜 뚫었는지 알고 지나가면, 길이 다르게 보일 거야."],
      ["normal", "석공 아저씨의 정 소리, 할아버지의 한숨, 군복 입은 사람들의 지도. 다 이 돌에 스며 있어."],
      ["worried", "편리한 길 뒤에 억울한 마음이 있었다는 것, 잊지 말자."],
      ["happy", "{name}, 지금은 누구나 이 문을 자유롭게 오가. 그게 이 문의 새 이야기야."],
    ],
    "hwadojin": [
      ["happy", "화도진에 깃발이 다시 올랐어!"],
      ["normal", "바다를 지키던 곳에서, 낯선 나라와 처음 손을 잡았다니 신기하지?"],
      ["normal", "뱃사공 할아버지가 노를 저어 지나가던 바다, 군사 아저씨가 지키던 바다가 바로 저기야."],
      ["worried", "문을 닫아야 할지 열어야 할지, 그때 어른들도 몹시 고민했을 거야."],
      ["normal", "{name}, 그리고 이듬해 제물포 부두가 세계로 열렸어. 돌이가 뛰어다니던 그 부두!"],
    ],
    "baedari": [
      ["happy", "노란 책방에 불이 켜졌어! 헌책 냄새가 골목에 가득해."],
      ["normal", "낡은 책 한 권이 누군가에게는 꿈으로 가는 다리였어."],
      ["normal", "노란 책방 '한미서점'은 드라마에도 나왔대."],
      ["happy", "책방 아저씨가 흐뭇하게 웃으셔. '배든 책이든, 결국 사람을 건네주는 거란다.'"],
      ["normal", "{name}, 다 읽은 책이 있으면 누군가에게 건네줘 봐. 그것도 다리를 놓는 일이야."],
    ],
    "paeru": [
      ["happy", "패루가 다시 붉고 금빛으로 빛나! 문 너머로 차이나타운이 보여."],
      ["normal", "백사십 년 전, 바다를 건너온 사람들이 이 골목에서 새 삶을 시작했어."],
      ["happy", "우리 할아버지의 할아버지도 저 골목에서 짐을 풀었겠지? 오늘 이야기, 아빠한테도 해 줄래!", "@가게 아이|오늘 · 차이나타운|🏮"],
      ["normal", "처음엔 손짓 발짓으로 인사하던 사람들이, 백 년 넘게 이웃으로 살아왔어."],
      ["normal", "{name}, 문은 막으려고도 세우지만, 반갑게 맞으려고도 세우는 거야."],
    ],
    "dolmen": [
      ["surprised", "고인돌이 깨어났어! 수천 년을 한자리에서 버틴 돌이야."],
      ["normal", "넓은 덮개돌 아래 받침돌이 꼿꼿해. 꼭 커다란 탁자 같지?"],
      ["happy", "이 돌을 세우려고 온 마을이 힘을 모았지. 지금은 온 세계가 함께 지키는 유산이 됐어."],
      ["normal", "3천 년 전의 '영차' 소리와 2000년의 박수 소리가 이 돌 하나에 다 담겨 있어."],
      ["normal", "{name}, 다음에 고인돌을 보면 꼭 물어봐 줘. '너는 누구를 지켰니?' 하고."],
    ],
    "gwangseongbo": [
      ["normal", "광성보의 성벽에 색이 돌아왔어. 이곳에서 끝까지 싸운 사람들이 있었지."],
      ["normal", "1871년, 어재연 장군과 조선군이 이 해협을 지켰어. '우리 뒤엔 마을이 있다'던 목소리가 아직 들려."],
      ["normal", "성벽 곁 신미순의총에 고개 숙여 인사하고 가자."],
      ["worried", "문을 닫을지 열지, 그때 사람들도 정말 많이 고민했을 거야. 우리가 기억해 주자."],
      ["normal", "오늘의 바다는 잔잔해. 아란이가 비추던 물길, 군사들이 지킨 물길이 조용히 반짝여."],
    ],
    "jeondeungsa": [
      ["happy", "풍경 소리가 다시 울려! 전등사의 기억이 돌아왔어."],
      ["normal", "단풍 든 산성에서 군사들이 숨죽이던 날, 처마 밑 나무 조각들도 그 소리를 들었겠지?"],
      ["normal", "산성이 절을 품고, 절은 나라의 기록을 품었던 곳이야."],
      ["happy", "목수 아저씨 말이 맞았어. 올려다보니 정말 깜짝 놀랐잖아!"],
      ["normal", "지붕을 받치는 조각처럼, 이름 모를 많은 사람이 이 섬의 기억을 떠받쳐 왔어."],
    ],
    "chojijin": [
      ["happy", "초지진의 깃발이 다시 펄럭여!"],
      ["normal", "1871년엔 큰 배들이, 1875년엔 낯선 군함 한 척이 이 작은 돌성 앞에 나타났어."],
      ["normal", "소나무의 상처는 이 바닷길을 지키려던 사람들의 기억이야."],
      ["normal", "한강을 거쳐 한양으로 가는 길목. 그래서 이 작은 돌성이 늘 맨 앞에 서야 했구나."],
      ["happy", "오늘은 바닷바람만 소나무를 흔들어. 이 평화가 얼마나 귀한지, 소나무가 제일 잘 알 거야."],
    ],
    "goryeogung": [
      ["happy", "외규장각의 책장이 다시 채워졌어!"],
      ["normal", "1232년, 아란이 아버지의 배를 타고 온 사람들이 여기에 궁궐을 세웠지. 약 39년을 이 섬에서 버텼어."],
      ["normal", "정조 때는 왕실 도서관 외규장각이 이 자리에 섰어. 비단에 싼 책들이 선반 가득했지."],
      ["worried", "1866년 바다 건너로 떠났던 책들이 2011년에 돌아왔어. 책지기 아저씨가 보셨다면 얼마나 기뻐하셨을까."],
      ["normal", "섬으로 옮겨 온 궁궐, 바다를 건너갔다 돌아온 책들. 강화도는 기억을 지키는 섬이구나."],
    ],
    "chamseongdan": [
      ["happy", "마니산 꼭대기에 참성단이 돌아왔어! 둥근 단 위에 네모난 단이 보이지?"],
      ["normal", "둥근 하늘과 네모난 땅을 한자리에 쌓아 올린 거야. 하늘에 닿고 싶은 마음이었겠지."],
      ["normal", "아주 오래전부터 사람들은 여기에서 하늘을 올려다봤어."],
      ["normal", "돌 틈의 소사나무는 그 모든 날을 지켜봤을 거야. 바람 부는 날도, 향 피우는 날도."],
      ["happy", "여기서 붙인 불은 전국체육대회 성화가 된대. 작은 불씨가 온 나라를 밝히는 거야!"],
    ],
    "yeonmudang": [
      ["normal", "연무당 옛터에 색이 돌아왔어. 작은 비석이지만 큰 이야기를 품고 있지."],
      ["normal", "1870년엔 북소리와 발소리, 1876년엔 붓 끝이 떨리는 소리. 같은 마당이 전혀 다른 날을 겪었어."],
      ["worried", "힘이 약할 때는 불리한 약속을 하게 될 수도 있어. 그래서 우리가 역사를 배우는 거야."],
      ["normal", "강화도에서 맺은 이 조약이 결국 인천의 문도 열게 했어. 강화의 이야기가 인천 바닷가로 이어져."],
      ["normal", "{name}, 이 길을 지날 때 비석에 눈인사 한 번만 해 줘. 그것만으로도 안개가 옅어지거든."],
    ],
    "deokjinjin": [
      ["happy", "덕진진의 공조루에 색이 돌아왔어! 무지개 모양 문도 다시 환해."],
      ["normal", "신미양요 때 부서진 문루를 1976년에 다시 세웠대. 부서져도 다시 세우면 기억은 이어져."],
      ["normal", "해협을 몰래 건너던 군사들, 한 글자씩 새기던 석공. 이 바닷가엔 조용한 용기가 많았어."],
      ["normal", "대포는 이제 바다를 겨누지 않아. 오늘은 사람들이 이 길을 걸으며 그날을 배워."],
      ["happy", "{name}, 비석의 열 글자를 다시 읽어 볼래? 이번엔 그 뜻을 알 수 있지?"],
    ],
    "yongheunggung": [
      ["happy", "용흥궁에 색이 돌아왔어! 마당의 비각도 환해졌네."],
      ["normal", "1844년 이 섬에 온 가족, 밭 매던 청년, 1849년 골목에 들어선 가마 행렬."],
      ["normal", "궁궐보다 작은 이 집에서, 한 사람의 삶이 완전히 바뀌었어."],
      ["normal", "그래도 집은 화려해지지 않았어. 강화에서 보낸 날들을 닮은 소박한 모습 그대로야."],
      ["happy", "우물물 한 바가지 건네던 그 청년 얼굴이 떠올라. {name}, 너도 기억해 줄 거지?"],
    ],
    "yeongjongjin": [
      ["happy", "영종진에 색이 돌아왔어! 태평루 위로 바닷바람이 불어."],
      ["normal", "다시 쌓은 성곽과 영종역사관이 섬을 지킨 사람들의 이야기를 들려줘."],
      ["normal", "1653년 짐을 나르던 군사들, 1875년 백성들을 먼저 피하게 한 군사들. 모두 이 바다를 지켰어."],
      ["normal", "진의 이름이 섬의 이름이 되었으니, '영종도'라고 부를 때마다 그분들을 떠올릴 수 있겠다."],
      ["happy", "'태평'이라는 이름처럼, 이 바다가 늘 평화롭기를."],
    ],
    "yonggungsa": [
      ["happy", "용궁사에 색이 돌아왔어! 느티나무 잎이 바람에 반짝여."],
      ["happy", "할아버지 나무가 할머니 나무 쪽으로 또 가지를 살짝 뻗었어. 오늘도 사이가 좋네."],
      ["normal", "원효대사의 백운사에서 대원군의 용궁사까지. 천 년이 넘는 이야기를 두 나무가 다 지켜봤어."],
      ["normal", "바다에서 건져 올린 관음상 이야기는 이 절과 바다가 이어져 있다는 걸 알려 줘."],
      ["normal", "공항 가까운 섬에도 천 년 이야기가 숨어 있었구나."],
    ],
    "mulchido": [
      ["happy", "물치도에 색이 돌아왔어! 숲이 다시 짙은 초록이야."],
      ["normal", "프랑스 함대, 미국 함대, 그리고 관음상을 건졌다는 어부까지. 이 섬 앞바다로 많은 이야기가 지나갔어."],
      ["normal", "섬 끝의 하얀 무인 등대가 오늘도 바닷길을 비추고 있어."],
      ["happy", "팔미도 아저씨가 봤으면 반가워하셨겠다. 작은 섬마다 불빛을 지키는 친구가 있으니까."],
      ["normal", "작은 섬 하나가 바닷길의 역사를 모두 지켜보고 있었어."],
    ],
    "gulpocheon": [
      ["happy", "굴포천에 색이 돌아왔어! 물소리가 들려."],
      ["normal", "징검다리 위로 아이들이 깡충깡충 건너고, 작은 폭포가 하얗게 부서져."],
      ["normal", "파다 만 도랑에서 시작된 꿈이, 넘친 물을 빼는 길이 되고, 바다로 가는 뱃길이 됐어."],
      ["happy", "물고기다! 동네 아이가 신이 나서 물속을 가리켜."],
      ["normal", "흙을 파던 손도, 덮개를 걷어 낸 손도 모두 이 물길을 지켜 왔어."],
    ],
    // 오늘의 인천 6곳 (2026-12-05)
    "munhak-stadium": [
      ["happy", "문학경기장에 색이 돌아왔어! 하얀 돛 지붕이 햇빛에 반짝여."],
      ["normal", "그날 밤의 함성이 아직도 관중석 어딘가에 남아 있는 것 같아."],
      ["normal", "(고등학생의 목소리) 대~한민국! 그날 목이 쉰 건 하나도 안 아까워!", "@고등학생|2002년 6월 14일 · 문학경기장|📣"],
      ["happy", "문학산 아래 미추홀에서 시작된 이야기가 월드컵 경기장까지 이어졌네. {name}, 고마워!"],
    ],
    "sorae-port": [
      ["happy", "소래포구에 색이 돌아왔어! 갯골에 기댄 고깃배 깃발이 펄럭여."],
      ["normal", "좁은 철교 위로 이제는 기차 대신 사람들이 걸어서 건너."],
      ["normal", "(열차 차장의 목소리) 꼬마기차는 멈췄어도 새우젓 냄새는 그대로구먼!", "@열차 차장|1960년대 · 소래역|🚂"],
      ["happy", "소금을 나르던 길이 사람을 잇는 길이 됐어. {name}, 기억해 줘서 고마워."],
    ],
    "incheon-lock": [
      ["happy", "인천항 갑문에 색이 돌아왔어! 빨강·하양 줄무늬 문이 다시 선명해."],
      ["normal", "오늘도 큰 배들이 물 엘리베이터를 타고 바다와 항구 사이를 오가."],
      ["normal", "(갑문 일꾼의 목소리) 이제 썰물이 와도 배가 주저앉지 않는다네!", "@갑문 일꾼|1910년대 · 제물포|⚓"],
      ["happy", "바다를 막지 않고 길들인 지혜야. {name}, 기억해 줘서 고마워."],
    ],
    "incheon-city-hall": [
      ["happy", "인천시청에 색이 돌아왔어! 인천애뜰 잔디가 다시 초록빛이야."],
      ["normal", "바닥분수에서 아이들이 깔깔거리며 뛰어놀아."],
      ["normal", "(우체부의 목소리) 허허벌판이던 데가 이렇게 바뀌었구먼!", "@우체부|1985년 · 구월동|🚲"],
      ["happy", "시민이 함께 쓰는 마당이야. {name}, 다음엔 우리 이야기도 이곳에 들려주자."],
    ],
    "incheon-grand-park": [
      ["happy", "인천대공원에 색이 돌아왔어! 호수 분수가 하늘 높이 솟아."],
      ["normal", "관모산 숲이 짙은 초록이고, 벚꽃길에는 꽃잎이 흩날려."],
      ["normal", "(할머니의 목소리) 손주가 이제 제 아이 손을 잡고 오는구먼.", "@할머니|1990년대 봄 · 인천대공원|🍱"],
      ["happy", "{name}, 이 공원은 오늘도 누군가의 소풍 기억을 만들고 있어."],
    ],
    "ara-waterway": [
      ["happy", "경인아라뱃길에 색이 돌아왔어! 노을이 물길을 붉게 물들여."],
      ["normal", "유람선이 하얀 물결을 남기며 서해로 나가."],
      ["normal", "(원통이고개 일꾼의 목소리) 허허, 바위 넘어 배가 다니는 걸 보게 될 줄이야!", "@일꾼|조선 시대 · 원통이고개|⛏️"],
      ["happy", "파다 만 도랑에서 시작된 꿈이 바다까지 닿았어. {name}, 고마워!"],
    ],
    // 새 랜드마크 (2026-12-13)
    "emigration-museum": [
      ["happy", "한국이민사박물관에 색이 돌아왔어! 갤릭호 모형의 돛대가 반짝여."],
      ["normal", "바다 건너 떠난 사람들의 발자국이 지금은 세계 곳곳의 한인 마을로 이어졌어."],
      ["happy", "{name}, 혹시 우리 가족 중에도 먼 나라에 사는 친척이 있는지 물어봐!"],
    ],
    "landing-memorial": [
      ["happy", "인천상륙작전기념관에 색이 돌아왔어! 계단 위 탑이 햇빛에 환하게 빛나."],
      ["normal", "여기는 나라를 지키려 애쓴 사람들과 전쟁의 아픔을 함께 기억하는 곳이야."],
      ["happy", "{name}, 기억하는 마음이 모이면 평화가 단단해져."],
    ],
    "jayu-park": [
      ["happy", "자유공원에 색이 돌아왔어! 여덟 날 끝에 햇빛이 반짝 모여."],
      ["normal", "여러 나라 사람이 함께 산책하던 첫 서양식 공원이 지금도 인천항을 내려다보고 있어."],
      ["happy", "{name}, 서로 다른 나라도 손을 내밀면 친구가 될 수 있어."],
    ],
    "daebul-hotel": [
      ["happy", "대불호텔에 색이 돌아왔어! 흰 발코니 난간이 햇빛에 반짝여."],
      ["normal", "배에서 내린 손님들이 처음 묵던 호텔, 기차가 바꾼 거리의 이야기가 여기 다 남아 있어."],
      ["happy", "{name}, 발밑의 땅에도 오래된 이야기가 숨어 있을지 몰라."],
    ],
    "sinpo-market": [
      ["happy", "신포국제시장에 색이 돌아왔어! 아치 지붕 아래 과일 좌판이 알록달록해."],
      ["normal", "여러 나라 사람들이 채소와 생선을 사고팔던 장터가 지금도 사람들로 북적여."],
      ["happy", "{name}, 시장은 물건만 사는 곳이 아니라 이야기가 만나는 곳이야."],
    ],
    "art-platform": [
      ["happy", "인천아트플랫폼에 색이 돌아왔어! 노란 철문이 활짝 열리고 음악 소리가 흘러나와."],
      ["normal", "짐 꾸러미를 쌓던 창고가 이제는 그림과 노래를 담는 그릇이 됐어."],
      ["happy", "{name}, 부수지 않고 고쳐 쓰면 옛이야기도 함께 남아. 그게 이 거리의 멋이야."],
    ],
    "peace-observatory": [
      ["happy", "강화평화전망대에 색이 돌아왔어! 망원경 너머로 들판이 초록빛으로 반짝여."],
      ["normal", "강물과 바닷물이 만나 흘러가듯, 언젠가 사람들도 자유롭게 오갈 수 있으면 좋겠어."],
      ["happy", "{name}, 평화는 멀리 있는 게 아니야. 서로의 그리움을 알아주는 데서 시작해."],
    ],
    "asiad-stadium": [
      ["happy", "인천아시아드주경기장에 색이 돌아왔어! 하얀 지붕이 소맷자락처럼 휘날려."],
      ["normal", "아시아 선수들이 달리던 트랙이 지금도 하얀 지붕 아래 남아 있어."],
      ["happy", "{name}, 잔치는 끝나도 함께 쓰는 마음은 남아. 그게 진짜 큰 경기장이야."],
    ],
    // 새 랜드마크 (2026-12-13)
    "daeryong-market": [
      ["happy", "대룡시장에 색이 돌아왔어! 무지개 파라솔이 활짝 피고 떡 방앗간에서 김이 올라."],
      ["normal", "고향을 그리워하며 만든 골목이 이제는 많은 사람이 찾는 추억의 시장이 됐어."],
      ["happy", "{name}, 언젠가 이 시장 사람들이 바다 건너 진짜 고향 장터에도 가 볼 수 있기를."],
    ],
    "muuido-walkway": [
      ["happy", "무의도 탐방로에 색이 돌아왔어! 붉은 절벽과 푸른 바다 사이로 나무 길이 반짝여."],
      ["normal", "썰물이 되면 바다가 길을 내주고, 밀물이 되면 다시 거둬 가. 바다도 날마다 숨을 쉬는 거야."],
      ["happy", "{name}, 다음에 바닷길을 건널 땐 물때표부터 확인하기, 약속!"],
    ],
  },

  finale: [
    ["happy", "해냈어, {name}! 인천의 모든 색이 돌아왔어. 불씨 다섯 개도 모두 모였어!"],
    ["surprised", "어…? 등불이 눈부시게 밝아져. 다섯 사람의 목소리가 한꺼번에 들려!"],
    ["happy", "{name}아, 뻘 이야기 끝까지 들어 줘서 고맙다. 누가 기억해 주니, 이제 할미는 마음 놓고 쉰다.", "halmae"],
    ["happy", "{name}! 내 이야기 기억해 줄 거지? 그럼 나는 언제까지나 그 부두에서 등을 들고 있을게!", "dori"],
    ["normal", "모르는 건 물어보면 된다고 했지? 네가 물어봐 줘서, 우리 이야기가 다시 길을 찾았어.", "aran"],
    ["normal", "안개가 아무리 짙어도 불을 끄지 않으면 배는 돌아온다네. 이번엔 자네가 그 불이었어.", "keeper"],
    ["happy", "기다리는 사람에게 제일 큰 선물은 잊지 않고 찾아와 주는 거란다. 고맙다, 얘야.", "mother"],
    ["worried", "이제 알겠어. 안개는 누가 보낸 게 아니었어. 아무도 묻지 않고, 아무도 이야기해 주지 않을 때 저절로 피어난 거야."],
    ["surprised", "그리고… 나도 기억났어. 나는 아주 먼 옛날, 미추홀 사람들이 문학산 꼭대기에 처음 피운 작은 불씨였어."],
    ["normal", "그 뒤로 천 년이 넘도록 사람들 손에서 손으로 건네졌지. 나루 소년, 아란이, 돌이, 팔미도 아저씨, 순이 어머니와 순이, 그리고 복례 할머니… 모두 나를 품어 준 사람들이야."],
    ["worried", "그런데 할머니 창가에서 식어 간 뒤로, 나를 건네받을 손이 없었어. 그래서 나 혼자 잿빛 도시를 떠돌고 있었던 거야."],
    ["surprised", "그때 네가 와 줬어. 옛날에 여기서 무슨 일이 있었는지, 하나하나 물어봐 줬어."],
    ["happy", "그러니까 오늘부터는 {name}, 네가 인천의 새 등불지기야."],
    ["worried", "…그런데 있잖아. 등불이 너에게 건너가면, 나는 이제 지금처럼 너와 이야기할 수 없을지도 몰라."],
    ["normal", "슬퍼하지 마. 불은 꺼지는 게 아니라 옮겨 붙는 거니까. 네가 누군가에게 오늘 이야기를 들려줄 때마다, 나는 거기서 다시 반짝일 거야."],
    ["normal", "색을 지키는 방법은 하나야. 잊지 않고, 다른 사람에게 이야기해 주는 것. 그리고 너도 누군가의 이야기를 물어봐 주는 것."],
    ["happy", "고마워, 나의 등불지기. 안녕… 아니, 또 만나! 마지막으로 너한테 편지를 남겨 둘게."],
  ],


  scenes: {
    // 사건 속으로 (2026-12-03)
    "ev-1866": { when: "1866년 가을 · 강화 정족산성", text: "단풍 든 산성 위, 군사들이 바다 쪽을 살핍니다. 멀리 낯선 군함들이 보여요.", image: "./assets/story/ev-1866.jpg", video: "./assets/video/ev-1866.mp4" },
    "ev-1871": { when: "1871년 6월 · 강화 광성보", text: "돌로 쌓은 보루 위로 커다란 깃발이 펄럭입니다. 해협에는 연기를 뿜는 군함들이 들어와요.", image: "./assets/story/ev-1871.jpg", video: "./assets/video/ev-1871.mp4" },
    "ev-1876": { when: "1876년 2월 · 강화 연무당", text: "넓은 마루에 두 나라 대표가 마주 앉았습니다. 창밖 바다에는 군함이 떠 있어요.", image: "./assets/story/ev-1876.jpg", video: "./assets/video/ev-1876.mp4?v=2" },
    "ev-1883": { when: "1883년 · 제물포 부두", text: "작은 나무 부두에 돛배와 증기선이 들어옵니다. 짐꾼과 아이들이 신기한 듯 바라봐요.", image: "./assets/story/ev-1883.jpg", video: "./assets/video/ev-1883.mp4?v=2" },
    "ev-1899": { when: "1899년 9월 18일 · 인천역", text: "하얀 김을 내뿜는 기관차 앞에 흰 옷 입은 사람들이 몰려 있습니다.", image: "./assets/story/ev-1899.jpg", video: "./assets/video/ev-1899.mp4" },
    "ev-1902": { when: "1902년 12월 22일 · 제물포", text: "찬 겨울 부두. 뱃사공이 노를 젓는 거룻배가 이민자 가족을 태우고 먼바다의 증기선으로 떠나요. 배 위의 가족도, 부두에 남은 가족도 손을 흔듭니다.", image: "./assets/story/ev-1902.jpg", video: "./assets/video/ev-1902.mp4" },
    "ev-1903": { when: "1903년 6월 1일 · 팔미도", text: "해 질 녘, 섬 꼭대기 등대에 첫 불이 켜졌습니다. 등대지기가 등을 살핍니다.", image: "./assets/story/ev-1903.jpg", video: "./assets/video/ev-1903.mp4" },
    "ev-1950": { when: "1950년 9월 15일 · 인천 앞바다", text: "깜깜한 밤바다 위로 등대 불빛이 한 줄기 뻗어 나갑니다.", image: "./assets/story/ev-1950.jpg", video: "./assets/video/ev-1950.mp4" },
    // 새 미니게임 보너스 미션 (2026-12-03)
    "songdo-word": { when: "아주 먼 옛날 · 문학산", text: "산 위에서 바라본 바닷가에 안개가 깔립니다. 흩어진 글자 조각들이 반딧불처럼 떠다녀요.", image: "./assets/story/q-munhak-michu.jpg" },
    "port-word": { when: "1899년 · 제물포 부두", text: "부두 안내판의 나무 글자가 떨어져 나뒹굽니다. 증기선 굴뚝에서 연기가 피어올라요.", image: "./assets/story/q-museum-open.jpg" },
    "ganghwa-word": { when: "1866년 · 강화 외규장각", text: "불탄 냄새가 남은 마당에 부서진 현판 조각이 흩어져 있습니다.", image: "./assets/story/q-ganghwa-word.jpg" },
    "yeongjong-word": { when: "1903년 · 팔미도 등대", text: "등대지기의 책상 위, 펼쳐진 일지에서 한 줄이 지워져 있습니다.", image: "./assets/story/q-palmido-first.jpg" },
    "bupyeong-word": { when: "1941년 · 부평", text: "높은 담장 너머 굴뚝에서 검은 연기가 오릅니다. 찢어진 출입증 한 장이 바람에 날려요.", image: "./assets/story/q-bupyeong-word.jpg" },
    "songdo-puzzle": { when: "오늘 · 송도 센트럴파크", text: "수로 위 기념사진이 물에 젖어 조각조각 흩어졌습니다.", image: "./assets/story/q-park-taxi.jpg" },
    "port-puzzle": { when: "1908년 · 응봉산 홍예문", text: "정 소리가 울리는 바위 고개. 다듬은 돌들이 아직 제자리를 찾지 못했어요.", image: "./assets/story/q-hongye-history.jpg" },
    "ganghwa-puzzle": { when: "아주 먼 옛날 · 마니산 꼭대기", text: "구름 위로 솟은 봉우리, 거센 바람에 제단 그림이 흩날립니다.", image: "./assets/story/q-ganghwa-altar.jpg" },
    "yeongjong-puzzle": { when: "1900년대 · 팔미도", text: "파도가 바위에 부서지고, 하얀 등대 그림이 물보라에 흩어졌어요.", image: "./assets/story/q-yeongjong-puzzle.jpg" },
    "bupyeong-puzzle": { when: "오늘 · 캠프마켓", text: "열린 담장 안 운동장, 오래된 붉은 벽돌 건물 앞에 그림 조각이 흩어져 있어요.", image: "./assets/story/q-camp-park.jpg" },
    "songdo-year": { when: "2009년 · 센트럴파크 관리실", text: "책상 아래 작은 금고에 네 자리 숫자 자물쇠가 달려 있습니다.", image: "./assets/story/ev-safe-new.jpg" },
    "port-year": { when: "1883년 · 제물포 세관", text: "새로 지은 세관 창고 구석에 묵직한 쇠 금고가 놓여 있어요.", image: "./assets/story/ev-safe-old.jpg" },
    "ganghwa-year": { when: "1866년 · 정족산성", text: "성벽 아래 막사, 녹슨 자물쇠가 달린 금고가 조용히 기다리고 있어요.", image: "./assets/story/ev-safe-old.jpg" },
    "yeongjong-year": { when: "2001년 · 인천국제공항 관제실", text: "활주로가 내려다보이는 창가에 반짝이는 금고가 있습니다.", image: "./assets/story/ev-safe-new.jpg" },
    "bupyeong-year": { when: "2019년 · 캠프마켓 정문", text: "오랫동안 닫혀 있던 정문이 열리던 날, 그 옆에 작은 금고가 묻혀 있었어요.", image: "./assets/story/ev-safe-new.jpg" },
    "neung-envoy": { when: "372년 무렵 · 한나루", text: "해가 뜨기 전 나루터에 큰 돛을 단 배가 서 있습니다. 비단옷을 입은 사신들이 바람의 방향을 살피고 있어요.", say: ["나루 소년", "바람이 바뀌었어요! 이제 떠날 수 있어요!"], image: "./assets/story/q-neung-envoy.jpg", video: "./assets/video/meet-neung-envoy.mp4?v=2" },
    "neung-name": { when: "오늘 · 능허대 공원", text: "아파트 사이 작은 언덕에 정자와 연못이 있습니다. 표석 앞에서 아이들이 옛 나루 이야기를 읽어요.", say: ["미추", "여기가 옛날엔 바닷가였다니, 믿어져?"], image: "./assets/story/q-neung-name.jpg" },
    "park-sea": { when: "2009년 8월 · 송도 센트럴파크", text: "막 문을 연 공원에 사람들이 모여듭니다. 빌딩 사이 수로에 바닷물이 찰랑거려요.", say: ["미추", "공원 한가운데 바다가 있어!"], image: "./assets/story/q-park-sea.jpg" },
    "park-taxi": { when: "오늘 · 웨스트보트하우스", text: "작은 배가 손님을 태우고 수로를 따라 미끄러져 갑니다. 물 위로 빌딩 그림자가 일렁여요.", say: ["수상택시 선장", "출발합니다! 꽉 잡으세요!"], image: "./assets/story/q-park-taxi.jpg" },
    "citymuseum-floors": { when: "오늘 · 인천도시역사관", text: "커다란 인천 모형 위로 조명이 하나씩 켜집니다. 아이들이 자기 동네를 찾아 손가락으로 가리켜요.", say: ["아이", "여기가 우리 학교야!"], image: "./assets/story/q-citymuseum-floors.jpg" },
    "citymuseum-songdo": { when: "1960년대 여름 · 송도유원지", text: "모래사장에 파라솔이 줄지어 있고, 바다 위로 보트가 떠다닙니다. 가족들이 도시락을 펼쳐 놓고 웃어요.", say: ["복례 할머니(젊은 시절)", "얘들아, 너무 멀리 가지 마라!"], image: "./assets/story/q-citymuseum-songdo.jpg" },
    // 인물과 이어지는 새 랜드마크 (2026-12-03 추가)
    "flat-ramsar": { when: "오늘 · 송도 갯벌", text: "썰물이 빠지자 넓은 갯벌이 반짝입니다. 멀리 높은 빌딩들이 갯벌 끝에 줄지어 서 있어요.", say: ["미추", "할머니가 조개를 캐던 갯벌이 아직 여기 남아 있어!"], image: "./assets/story/q-flat-ramsar.jpg" },
    "flat-spoonbill": { when: "봄 · 송도 갯벌", text: "주걱 같은 부리를 가진 하얀 새들이 얕은 물을 휘휘 저으며 먹이를 찾습니다.", say: ["미추", "쉿, 조용히. 저어새가 놀라면 안 돼."], image: "./assets/story/q-flat-spoonbill.jpg" },
    "munhak-michu": { when: "아주 먼 옛날 · 문학산", text: "바다를 건너온 사람들이 산 위에 올라 넓은 바다와 들을 내려다봅니다. 한 젊은이가 이곳에 나라를 세우자고 말해요.", say: ["미추", "미추홀… 내 이름이랑 똑같아!"], image: "./assets/story/q-munhak-michu.jpg" },
    "munhak-open": { when: "2015년 10월 · 문학산 정상", text: "오랫동안 닫혀 있던 정상에 사람들이 줄지어 올라옵니다. 봉수대 자리에서 다시 불꽃이 피어올라요.", say: ["등산객", "드디어 꼭대기에서 인천을 내려다보는구나!"], image: "./assets/story/q-munhak-open.jpg" },
    "gapgot-crossing": { when: "1232년 · 갑곶 나루", text: "좁은 바다 건너편에 말을 탄 군대가 멈춰 섰습니다. 거센 물살 때문에 아무도 건너오지 못해요.", say: ["아란", "물살이 우리 편이야. 저쪽에선 못 건너와!"], image: "./assets/story/q-gapgot-crossing.jpg", video: "./assets/video/meet-gapgot-crossing.mp4" },
    "gapgot-french": { when: "1866년 · 갑곶돈대", text: "낯선 깃발을 단 배들이 해협에 나타납니다. 돈대 위의 군사들이 대포 곁으로 모여들어요.", say: ["군사", "저 배들이 나루로 다가온다!"], image: "./assets/story/q-gapgot-french.jpg" },
    "palmido-first": { when: "1903년 6월 1일 · 팔미도", text: "작은 섬 꼭대기의 하얀 탑에 처음으로 불이 켜집니다. 지나가던 배의 선원들이 손을 흔들어요.", say: ["팔미도 아저씨", "오늘부터 이 바다는 어둡지 않을 걸세."], image: "./assets/story/q-palmido-first.jpg" },
    "palmido-landing": { when: "1950년 9월 · 팔미도", text: "깜깜한 새벽 바다 위로 등대 불빛이 길게 뻗어 나갑니다. 멀리서 수많은 배가 그 빛을 따라 움직여요.", say: ["미추", "저 작은 불빛 하나가 길을 열어 주고 있어."], image: "./assets/story/q-palmido-landing.jpg" },
    "camp-return": { when: "2019년 · 부평 캠프마켓", text: "80년 가까이 닫혀 있던 담장의 문이 천천히 열립니다. 사람들이 조심스럽게 안을 들여다봐요.", say: ["순이 어머니(목소리)", "드디어… 이 문이 열리는구나."], image: "./assets/story/q-camp-return.jpg" },
    "camp-park": { when: "오늘 · 캠프마켓", text: "오래된 벽돌 건물 앞 잔디밭에서 아이들이 공을 차고, 어른들은 옛 사진 전시를 둘러봅니다.", say: ["아이", "여기 예전엔 못 들어왔대!"], image: "./assets/story/q-camp-park.jpg" },
    // 동인천 일대 (2026-12-02 추가)
    "dstation-name": { when: "1899년 · 축현역", text: "작은 역에 기차가 멈추자 보따리를 든 사람들이 내립니다. 역 앞 고갯길로 장꾼들이 줄지어 올라가요.", say: ["장꾼", "기차에서 내리면 고개 넘어 장터가 코앞이지!"], image: "./assets/story/q-dstation-name.jpg" },
    "dstation-center": { when: "1960년대 · 동인천역 앞", text: "교복 입은 학생들과 장 보러 나온 사람들로 역 앞이 가득합니다. 극장 간판 아래 줄이 길게 늘어섰어요.", image: "./assets/story/q-dstation-center.jpg" },
    "naedong-first": { when: "1890년 · 인천 언덕", text: "낯선 옷을 입은 선교사들이 언덕에 작은 성당을 세웁니다. 항구가 한눈에 내려다보여요.", say: ["미추", "언덕 꼭대기라 종소리가 항구까지 퍼지겠어."], image: "./assets/story/q-naedong-first.jpg" },
    "naedong-hospital": { when: "1891년 · 성누가병원", text: "한옥 모양의 병원 앞에 사람들이 줄을 섰습니다. 젊은 의사가 서툰 우리말로 아픈 곳을 물어요.", image: "./assets/story/q-naedong-hospital.jpg" },
    "hwadojin-fort": { when: "1879년 · 화도진", text: "갓 지은 진지 마당에서 군사들이 대포를 닦습니다. 멀리 바다 위로 검은 연기를 뿜는 배가 지나가요.", say: ["군사", "저 검은 배가 또 왔구나. 눈을 떼지 마라!"], image: "./assets/story/q-hwadojin-fort.jpg" },
    "hwadojin-treaty": { when: "1882년 5월 · 조약을 맺는 날", text: "갓 쓴 관리와 제복 입은 미국 사람이 마주 앉았습니다. 붓과 펜이 나란히 종이 위를 지나가요.", image: "./assets/story/q-hwadojin-treaty.jpg" },
    "baedari-books": { when: "1960년대 · 배다리 책방 골목", text: "책이 천장까지 쌓인 가게 앞에서 학생이 낡은 참고서를 한참 들춰 봅니다. 주인이 값을 조금 깎아 줘요.", say: ["가게 주인", "공부하려는 학생한테는 깎아 줘야지. 다 보면 또 오너라."], image: "./assets/story/q-baedari-books.jpg" },
    "baedari-name": { when: "아주 오래전 · 배다리", text: "밀물을 타고 작은 배가 다리 아래까지 들어옵니다. 사람들이 배에서 짐을 받아 장터로 날라요.", image: "./assets/story/q-baedari-name.jpg" },
    "school-first": { when: "1907년 · 새로 문을 연 학교", text: "댕기 머리 아이들이 책보를 메고 교문으로 들어섭니다. 처음 보는 칠판 앞에서 눈이 동그래져요.", say: ["아이", "저 까만 판에 하얀 글씨가 써져! 신기하다!"], image: "./assets/story/q-school-first.jpg" },
    "school-march": { when: "1919년 3월 · 인천공립보통학교", text: "교실 문이 열리고 학생들이 쏟아져 나옵니다. 품에서 꺼낸 작은 깃발을 흔들며 한목소리로 외쳐요.", image: "./assets/story/q-school-march.jpg" },
    "moon-village": { when: "1960년대 · 수도국산 달동네", text: "가파른 골목에 작은 집들이 어깨를 맞대고 있습니다. 물지게를 진 아이가 숨을 고르며 올라와요.", say: ["아이", "물 한 지게면 우리 식구가 하루를 써요. 흘리면 안 돼요!"], image: "./assets/story/q-moon-village.jpg" },
    "moon-museum": { when: "오늘 · 달동네박물관", text: "연탄 가게와 이발소, 구멍가게가 늘어선 골목이 실내에 펼쳐집니다. 미추가 솜틀집 앞에서 고개를 갸웃해요.", image: "./assets/story/q-moon-museum.jpg" },
    // 새 랜드마크 · 부평 (2026-12-02 추가)
    "paeru-gate": { when: "오늘 · 인천역 앞", text: "역을 나서자 길 건너에 붉은 기둥과 금빛 지붕의 문이 서 있습니다. 문 너머 골목에서 고소한 냄새가 흘러나와요.", say: ["미추", "킁킁, 맛있는 냄새! 저 문 너머는 다른 나라 같아."], image: "./assets/story/q-paeru-gate.jpg" },
    "paeru-settlement": { when: "1884년 · 청나라 조계지", text: "언덕 아래 새 골목에 중국에서 건너온 상인들이 짐을 풉니다. 비단과 약재, 낯선 말소리가 골목을 채워요.", image: "./assets/story/q-paeru-settlement.jpg" },
    "station-first": { when: "1899년 9월 18일 · 인천역", text: "검은 증기 기관차가 흰 김을 뿜으며 들어옵니다. 사람들이 귀를 막으면서도 눈을 떼지 못해요.", say: ["구경꾼", "쇠로 만든 말이 불을 먹고 달린다더니, 참말이구먼!"], image: "./assets/story/q-station-first.jpg" },
    "station-building": { when: "1960년 · 새로 지은 인천역", text: "전쟁의 상처가 남은 자리에 반듯한 새 역이 섰습니다. 역무원이 새 간판을 올려다보며 모자를 고쳐 써요.", image: "./assets/story/q-station-building.jpg" },
    "wolmi-view": { when: "오늘 · 월미산 꼭대기", text: "유리 벽 너머로 항구의 크레인과 먼 다리가 보입니다. 해가 바다로 내려앉으며 하늘을 물들여요.", say: ["미추", "노을 좀 봐, {name}. 항구가 온통 주황빛이야."], image: "./assets/story/q-wolmi-view.jpg" },
    "wolmi-landing": { when: "2001년 · 다시 열린 월미산", text: "오래 닫혀 있던 문이 열립니다. 처음 산길을 오르는 사람들이 나무 사이로 보이는 바다에 걸음을 멈춰요.", image: "./assets/story/q-wolmi-landing.jpg" },
    "seatrain-loop": { when: "오늘 · 월미바다열차", text: "산 둘레를 감은 파란 철길 위로 하얀 두 칸 열차가 미끄러지듯 지나갑니다. 창밖으로 항구의 크레인과 바다가 보여요.", say: ["열차 안내원", "다음 역은 월미문화의거리역입니다!"] , image: "./assets/story/q-seatrain-loop.jpg" },
    "seatrain-galaxy": { when: "2010년 · 월미은하레일", text: "별 장식이 달린 철길이 섬을 감싸고 있지만, 역 문에는 '운행 중지' 안내판이 붙어 있습니다.", say: ["철길 점검원", "안전을 다 확인하기 전엔 손님을 태울 수 없어요."] , image: "./assets/story/q-seatrain-galaxy.jpg" },
    "tpark-wheel": { when: "오늘 · 월미테마파크", text: "바닷가에 선 하늘색 대관람차가 천천히 돕니다. 집 모양 곤돌라마다 사람들이 바다를 내려다봐요.", say: ["대관람차 안내원", "꼭대기에서 송도까지 보여요!"] , image: "./assets/story/q-tpark-wheel.jpg" },
    "tpark-science": { when: "오늘 · 월미테마파크", text: "드롭 타워 의자가 꼭대기에서 잠깐 멈추고, 옆에서는 바이킹이 하늘 높이 흔들립니다.", say: ["놀이기구 안전 요원", "안전바를 꼭 잡으세요!"] , image: "./assets/story/q-tpark-science.jpg" },
    "yjbridge-first": { when: "2000년 · 개통하는 날의 영종대교", text: "배를 기다리던 선착장 너머로 긴 다리가 놓였습니다. 첫 차들이 바다 위를 달려 섬으로 들어와요.", say: ["섬 주민", "이제 배 시간 걱정 없이 뭍에 나가겠네!"], image: "./assets/story/q-yjbridge-first.jpg" },
    "yjbridge-deck": { when: "오늘 · 영종대교 아래층", text: "공항철도가 바다 위를 미끄러지듯 달립니다. 창밖으로 갯벌과 먼 섬이 지나가요.", image: "./assets/story/q-yjbridge-deck.jpg" },
    "altar-shape": { when: "아주 먼 옛날 · 마니산 꼭대기", text: "구름 위로 솟은 봉우리에 사람들이 돌을 하나씩 져 올립니다. 둥글게, 그리고 그 위에 네모나게 쌓아요.", say: ["미추", "이 높은 데까지 돌을 지고 오다니, 얼마나 간절했으면…"], image: "./assets/story/q-altar-shape.jpg" },
    "altar-day": { when: "오늘 · 개천절의 참성단", text: "흰 옷을 입은 사람들이 제단에 올라 향을 피웁니다. 소사나무 가지가 바람에 가만히 흔들려요.", image: "./assets/story/q-altar-day.jpg" },
    "church-hanok": { when: "1900년 · 강화읍 언덕", text: "기와지붕 아래로 낯선 종소리가 울립니다. 갓을 쓴 사람과 서양 옷을 입은 사람이 나란히 문으로 들어가요.", say: ["미추", "어? 지붕은 익숙한데 종소리가 낯설어!"], image: "./assets/story/q-church-hanok.jpg" },
    "church-ship": { when: "1900년 · 공사 중인 성당", text: "도편수가 먹줄을 튕기자 굵은 소나무 기둥이 차례로 섭니다. 언덕이 꼭 바다 위의 배 같아요.", image: "./assets/story/q-church-ship.jpg" },
    "bp-plain": { when: "1899년 · 부평 들판", text: "누렇게 익은 벼 사이로 철길이 놓였습니다. 멀리서 기차가 검은 연기를 끌고 달려와요.", say: ["농부", "저 쇠 수레가 지나가면 소가 놀라 날뛴다니까."], image: "./assets/story/q-bp-plain.jpg" },
    "bp-arsenal": { when: "1941년 · 부평 조병창", text: "높은 굴뚝에서 연기가 솟습니다. 어린 학생들까지 줄지어 공장 문으로 들어가요. 해가 지자 한 어머니가 대문 앞에 등을 걸고 딸을 기다립니다.", say: ["순이 어머니", "오늘도 늦는구나… 불을 조금 더 밝혀야겠다."], image: "./assets/story/scene-bupyeong.jpg" },
    "bp-return": { when: "오늘 · 열린 캠프마켓", text: "오래된 담장의 문이 열렸습니다. 낡은 굴뚝 아래 잔디밭에서 아이들이 뛰어놀아요.", say: ["미추", "순이 어머니가 기다리던 날이 바로 오늘이구나."], image: "./assets/story/q-bp-return.jpg" },
    "bpmuseum-role": { when: "오늘 · 부평역사박물관", text: "유리 진열장 안에 낡은 농기구와 공장의 명찰이 나란히 놓여 있습니다. 미추가 하나하나 들여다봐요.", say: ["미추", "이 낡은 명찰의 주인은 어떤 사람이었을까?"], image: "./assets/story/q-bpmuseum-role.jpg" },
    "bpmuseum-change": { when: "오늘 · 박물관 마지막 전시실", text: "벽 가득 부평 사람들의 얼굴 사진이 걸려 있습니다. 농부, 공장 노동자, 그리고 오늘의 아이들이에요.", image: "./assets/story/q-bpmuseum-change.jpg" },
    "gyeyang-wall": { when: "삼국 시대 · 계양산", text: "사람들이 커다란 돌을 날라 산등성이를 따라 성벽을 쌓습니다. 아래로 넓은 들과 강, 멀리 바다가 보여요.", image: "./assets/story/q-gyeyang-wall.jpg" },
    "gyeyang-mokgan": { when: "삼국 시대 · 계양산성 우물가", text: "둥근 돌 우물 옆에서 한 소년이 길쭉한 나무 조각을 들고 글을 소리 내어 읽습니다.", say: ["글 읽는 소년", "배우고 때때로 익히면…"], image: "./assets/story/q-gyeyang-mokgan.jpg" },
    "dohobu-office": { when: "조선 시대 · 부평도호부", text: "기와지붕이 줄지어 선 관아 앞으로 사람들이 곡식 자루를 지고 들어옵니다. 뒤로 누런 들판이 끝없이 펼쳐져요.", image: "./assets/story/q-dohobu-office.jpg" },
    "dohobu-ginkgo": { when: "오늘 · 부평초등학교", text: "운동장 한쪽, 오래된 기와집 옆에 커다란 은행나무가 노랗게 물들었습니다. 네모난 돌 연못 곁을 아이들이 지나가요.", say: ["미추", "학교 안에 조선 시대 관청이 있다니!"], image: "./assets/story/q-dohobu-ginkgo.jpg" },
    "julsa-row": { when: "1944년 · 부평 줄사택", text: "해 질 녘, 한 지붕 아래 작은 문들이 길게 늘어선 골목으로 지친 일꾼들이 돌아옵니다. 한 아이가 문 앞에서 등을 들고 기다려요.", image: "./assets/story/q-julsa-row.jpg", video: "./assets/video/meet-julsa-row.mp4" },
    "julsa-keep": { when: "오늘 · 미쓰비시 줄사택", text: "남은 줄사택 앞에 안내판이 섰습니다. 선생님과 학생들이 귀 기울여 이야기를 듣고 있어요.", image: "./assets/story/q-julsa-keep.jpg" },
    "tunnel-dig": { when: "1945년 · 함봉산", text: "산비탈에 나무 기둥으로 받친 굴 입구가 뚫려 있습니다. 돌을 실은 수레가 천천히 굴 밖으로 나와요.", image: "./assets/story/q-tunnel-dig.jpg" },
    "tunnel-light": { when: "오늘 · 부평 지하호", text: "철문이 달린 굴 앞에서 해설사가 손전등을 켭니다. 학생들이 조심스럽게 안을 들여다봐요.", say: ["해설사", "여기서부터는 함께 천천히 들어가요."], image: "./assets/story/q-tunnel-light.jpg" },
    // 송도
    "songdo-bridge": { when: "2009년 · 개통을 앞둔 인천대교", text: "시간의 문이 바다 한가운데로 열립니다. 끝이 보이지 않는 다리 위에서 사람들이 개통을 준비하고 있어요.", say: ["미추", "우와, 끝이 안 보여! 이 다리는 바다 건너 어디까지 이어질까?"], image: "./assets/story/q-songdo-bridge.jpg" },
    "songdo-water": { when: "2009년 · 문을 연 센트럴파크", text: "새로 문을 연 공원에 물길이 반짝입니다. 미추가 물을 살짝 찍어 맛보더니 깜짝 놀라요. \"어? 이 물은…\"", image: "./assets/story/q-songdo-water.jpg" },
    "songdo-land": { when: "1990년대 · 도시가 되기 전 송도", text: "눈앞에 건물은 하나도 없고 바닷물과 갯벌만 펼쳐져 있습니다. 멀리서 흙을 실은 트럭들이 줄지어 들어와요. 갯벌 끝에서 작은 등을 든 할머니가 그 모습을 오래 바라봅니다.", say: ["복례 할머니", "잘 봐 둬라. 내일이면 이 풍경도 달라져 있을 게다."], image: "./assets/story/scene-songdo.jpg" },
    "gtower-ifez": { when: "2003년 · 새로운 구역이 정해지던 해", text: "사람들이 커다란 지도를 펼쳐 놓고 송도·영종·청라에 동그라미를 그리고 있습니다. 새 도시를 이끌 기관이 생겨나요.", say: ["미추", "지도 위의 동그라미 세 개가 진짜 도시가 된다니, 믿어져?"], image: "./assets/story/q-gtower-ifez.jpg" },
    "gtower-floors": { when: "2010년대 · 막 지어진 G타워", text: "새 건물의 엘리베이터가 쉬지 않고 올라갑니다. 미추가 층수를 세다가 숨이 찼어요.", image: "./assets/story/q-gtower-floors.jpg" },
    "gtower-name": { when: "오늘 · 색을 되찾은 G타워", text: "건물 앞에 선 미추가 고개를 갸웃합니다. \"그런데 왜 이름이 'G'타워일까?\"", image: "./assets/story/q-gtower-name.jpg" },
    "tribowl-symbols": { when: "2010년 무렵 · 물 위에 놓인 새 건물", text: "잔잔한 물 위에 그릇 세 개가 나란히 놓여 있습니다. 사람들이 손가락으로 하나씩 가리키며 이름을 붙여요.", say: ["미추", "물에 비친 모습까지 세면 여섯 개로 보여!"], image: "./assets/story/q-tribowl-symbols.jpg" },
    "tribowl-structure": { when: "트라이볼을 짓던 날", text: "공사장 한쪽에서 설계자들이 도면을 거꾸로 돌려 봅니다. \"보통 건물과는 정반대로 지어야 해요.\"", image: "./assets/story/q-tribowl-structure.jpg" },
    "tribowl-arts": { when: "오늘 · 트라이볼", text: "그릇 안에서 음악 소리가 흘러나옵니다. 사람들이 줄을 서서 안으로 들어가고 있어요.", image: "./assets/story/q-tribowl-arts.jpg" },
    "posco-height": { when: "2014년 · 완공된 날의 포스코타워", text: "유리로 뒤덮인 탑 앞에 사람들이 모여 고개를 한껏 젖힙니다. 미추가 꼭대기까지 날아오르다 지쳐 내려왔어요.", say: ["구경꾼", "목이 아파서 꼭대기를 못 보겠네!"], image: "./assets/story/q-posco-height.jpg" },
    "posco-record": { when: "2014년 · 65층 전망대", text: "엘리베이터 문이 열리자 송도가 발아래 펼쳐집니다. 멀리 영종도의 공항까지 보여요.", image: "./assets/story/q-posco-record.jpg" },
    "museum-pages": { when: "2010년대 · 설계자들의 책상 앞", text: "설계자들이 하얀 종이를 말았다 펼쳤다 합니다. \"문자가 쓰이는 바탕, 종이를 닮은 건물이면 어떨까요?\"", image: "./assets/story/q-museum-pages.jpg" },
    "museum-scripts": { when: "2023년 6월 · 박물관이 문을 연 날", text: "전시실에 쐐기 문자, 이집트 문자, 한자, 한글이 나란히 놓여 있습니다. 미추가 한 글자씩 따라 써 봐요.", image: "./assets/story/q-museum-scripts.jpg" },
    "art-hands": { when: "2018년 11월 · 첫 공연 날", text: "지휘자가 두 손을 들어 올리자 객석이 숨을 죽입니다. 미추는 그 손 모양을 어디서 본 것 같아요.", say: ["미추", "쉿! 곧 시작해. 숨소리도 들리겠어."], image: "./assets/story/q-art-hands.jpg" },
    "art-hall": { when: "2018년 · 공연을 앞둔 콘서트홀", text: "빈 무대에서 손뼉을 한 번 치자 소리가 홀 전체에 퍼졌다가 부드럽게 사라집니다.", image: "./assets/story/q-art-hall.jpg" },

    // 개항장
    "port-open": { when: "1883년 · 제물포 부두", text: "작은 포구에 커다란 증기선이 들어옵니다. 처음 보는 옷을 입은 사람들이 내리고, 구경 나온 사람들이 웅성거려요. 등을 든 소년이 배에서 내리는 사람들의 발밑을 비춰 줍니다.", say: ["돌이", "저 배 좀 봐! 돛도 없는데 연기를 뿜으면서 혼자 가!"], image: "./assets/story/scene-port.jpg" },
    "port-rail": { when: "1899년 · 제물포의 새 기차역", text: "검은 연기를 뿜는 쇳덩이가 요란한 소리를 내며 들어옵니다. 사람들이 귀를 막고 뒷걸음질 쳐요.", say: ["구경꾼", "저, 저게 말도 없이 달린단 말이오?"], image: "./assets/story/q-port-rail.jpg" },
    "port-park": { when: "1888년 · 응봉산 언덕", text: "항구가 내려다보이는 언덕에 낯선 모습의 정원이 만들어지고 있습니다. 여러 나라 말이 한꺼번에 들려요.", say: ["미추", "언덕 위라 항구가 다 보여. 여러 나라 사람이 같이 걷는 정원이라니!"], image: "./assets/story/q-port-park.jpg" },
    "port-landing": { when: "1950년 9월 15일 · 인천 앞바다", text: "새벽 바다에 수많은 배가 모여 있습니다. 미추가 등불을 낮추고 숨을 죽여요.", image: "./assets/story/q-port-landing.jpg" },
    "dapdong-brick": { when: "1897년 · 답동 언덕", text: "막 완성된 성당 앞에 사람들이 모여 탑을 올려다봅니다. 미추가 벽을 톡톡 두드려 봅니다. \"이 붉은 건 뭐로 쌓은 걸까?\"", image: "./assets/story/q-dapdong-brick.jpg" },
    "dapdong-time": { when: "1937년 · 고쳐 짓는 성당", text: "일꾼들이 옛 벽 바깥으로 새 벽돌을 쌓아 올립니다. 종탑 아래에서 미추가 손가락으로 세월을 헤아립니다.", image: "./assets/story/q-dapdong-time.jpg" },
    "museum-bank": { when: "1899년 · 새로 지은 돌집", text: "둥근 지붕의 돌집으로 상인들이 묵직한 돈 자루를 들고 들어갑니다. 창구 너머에서 주판 소리가 들립니다.", say: ["상인", "오늘 번 것은 여기 맡겨야 마음이 놓이지."], image: "./assets/story/q-museum-bank.jpg" },
    "museum-open": { when: "1899년 · 부두와 기찻길", text: "부두에는 낯선 물건이 쌓이고, 멀리서 처음 듣는 기적 소리가 울립니다. 미추가 귀를 쫑긋 세웁니다.", image: "./assets/story/q-museum-open.jpg" },
    "hongye-rainbow": { when: "1908년 · 응봉산 고갯길", text: "깎아 낸 언덕 사이로 둥근 돌문이 막 모습을 드러냈습니다. 미추가 문 모양을 손으로 따라 그려 봅니다.", say: ["미추", "문을 지나면 언덕 반대편이 바로 나와. 지름길이네!"], image: "./assets/story/q-hongye-rainbow.jpg" },
    "hongye-history": { when: "1906년 · 공사가 한창인 언덕", text: "커다란 바위를 깨는 소리가 요란합니다. 군복을 입은 사람들이 지도를 펴 놓고 언덕 너머를 가리킵니다.", image: "./assets/story/q-hongye-history.jpg" },
    "statue-landing": { when: "1950년 9월 · 인천 앞바다", text: "새벽 바다에 수많은 배가 모여듭니다. 팔미도 등대가 길을 밝히고, 미추는 숨을 죽이고 지켜봅니다.", say: ["미추", "배가 저렇게 많다니… 큰일이 벌어지려나 봐."], image: "./assets/story/q-statue-landing.jpg" },
    "statue-park": { when: "1957년 · 응봉산 공원", text: "많은 사람이 지켜보는 가운데 동상을 덮은 천이 걷힙니다. 공원 입구에는 새 이름표가 걸립니다.", image: "./assets/story/q-statue-park.jpg" },
    "temple-fortress": { when: "1866년 · 정족산성", text: "성벽 뒤에 숨은 조선군이 숨을 죽이고 산 아래를 내려다봅니다. 낯선 군복의 군대가 올라오고 있습니다.", say: ["군사", "숨을 죽여라. 가까이 올 때까지 기다린다."], image: "./assets/story/q-temple-fortress.jpg" },
    "temple-hall": { when: "조선 시대 · 전등사 대웅전", text: "목수가 지붕 귀퉁이에 무언가를 끼워 넣고 있습니다. 미추가 고개를 한껏 젖혀 처마 밑을 올려다봅니다.", image: "./assets/story/q-temple-hall.jpg" },
    "choji-fort": { when: "1871년 · 강화 해협", text: "좁은 바닷길로 검은 연기를 뿜는 큰 배들이 들어옵니다. 돌성 위의 군사들이 대포 곁으로 달려갑니다.", say: ["군사", "저렇게 큰 배는 처음 본다… 그래도 지켜야 한다!"], image: "./assets/story/q-choji-fort.jpg" },
    "choji-unyo": { when: "1875년 · 초지진 앞바다", text: "낯선 깃발을 단 군함 한 척이 다가옵니다. 포성이 울리고, 성벽 옆 소나무가 크게 흔들립니다.", image: "./assets/story/q-choji-unyo.jpg" },
    "palace-capital": { when: "1232년 · 강화 새 궁궐 터", text: "바다를 건너온 임금과 사람들이 섬에 새 궁궐을 짓습니다. 망치 소리가 산자락까지 울려요.", say: ["미추", "섬에 새 궁궐을 짓는대. 얼마나 오래 머물게 될까?"], image: "./assets/story/q-palace-capital.jpg" },
    "palace-library": { when: "1866년 · 외규장각", text: "비단으로 싼 책들이 상자에 담겨 배로 옮겨집니다. 미추가 안타까운 얼굴로 그 뒤를 따라갑니다.", image: "./assets/story/q-palace-library.jpg" },
    "club-social": { when: "1901년 · 언덕 위의 새 건물", text: "하얀 건물 안에서 피아노 소리와 웃음소리가 새어 나옵니다. 문패에는 낯선 한자 세 글자가 적혀 있어요.", say: ["미추", "문틈으로 들여다보자. 다들 무슨 말로 이야기하는 걸까?"], image: "./assets/story/q-club-social.jpg" },
    "club-concession": { when: "1890년대 · 조계지 경계 계단", text: "돌계단을 가운데 두고 왼쪽과 오른쪽의 집 모양이 전혀 다릅니다. 나라마다 사는 구역이 나뉘어 있어요.", image: "./assets/story/q-club-concession.jpg" },
    "club-firsts": { when: "개항기 · 부두 앞 큰길", text: "부두에서 내린 여행자들이 3층짜리 서양식 건물로 들어갑니다. 미추가 수첩에 '최초'라고 적고 또 적어요.", image: "./assets/story/q-club-firsts.jpg" },
    "jajang-origin": { when: "1900년대 초 · 청국 조계 거리", text: "부두 일을 마친 사람들이 국수 한 그릇을 받아 들고 볶은 장에 쓱쓱 비빕니다. 고소한 냄새가 골목에 가득해요.", say: ["일꾼", "고된 하루 끝에 이 한 그릇이면 힘이 나지!"], image: "./assets/story/q-jajang-origin.jpg", video: "./assets/video/meet-jajang-origin.mp4" },
    "jajang-hwagyo": { when: "1880년대 · 인천항 부두", text: "서해를 건너온 배에서 짐을 진 사람들이 내립니다. 가까운 고향을 떠나 새 일터를 찾아온 사람들이에요.", image: "./assets/story/q-jajang-hwagyo.jpg" },

    // 강화도
    "ganghwa-capital": { when: "1232년 · 강화로 향하는 배 위", text: "임금과 신하들을 태운 배가 좁은 바다를 건넙니다. 육지 쪽에서는 말발굽 소리가 점점 가까워져요. 뱃머리에서 한 아이가 등을 들고 어두운 물길을 비춥니다.", say: ["아란", "물살이 세질 거야. 꽉 잡아!"], image: "./assets/story/scene-ganghwa.jpg" },
    "ganghwa-altar": { when: "아주 먼 옛날 · 마니산 꼭대기", text: "구름 위로 솟은 산꼭대기에 돌로 쌓은 단이 있습니다. 누군가 하늘을 향해 두 손을 모으고 있어요.", say: ["미추", "구름이 발아래 있어. 여기서는 하늘이 정말 가깝다…"], image: "./assets/story/q-ganghwa-altar.jpg" },
    "ganghwa-books": { when: "1866년 · 강화도 외규장각", text: "왕실의 귀한 책을 모아 둔 서고에 낯선 군인들이 들이닥칩니다. 미추의 등불이 파르르 떨려요.", say: ["미추", "안 돼, 그건 가져가면 안 되는 건데…!"], image: "./assets/story/q-ganghwa-books.jpg" },
    "ganghwa-tripitaka": { when: "1236년 무렵 · 경판을 새기는 공방", text: "수많은 사람이 나무판에 글자를 한 자 한 자 새기고 있습니다. 한 글자를 새길 때마다 절을 올려요.", image: "./assets/story/q-ganghwa-tripitaka.jpg" },
    "dolmen-tomb": { when: "약 3천 년 전 · 청동기 시대 마을", text: "온 마을 사람이 통나무를 깔고 집채만 한 돌을 끌고 있습니다. 맨 앞에서 한 사람이 청동 칼을 들고 지휘해요.", say: ["마을 사람", "영차! 영차! 조금만 더!"], image: "./assets/story/q-dolmen-tomb.jpg" },
    "dolmen-unesco": { when: "2000년 · 반가운 소식이 온 날", text: "고인돌 앞에 사람들이 모여 손뼉을 칩니다. 먼 나라에서 열린 회의에서 기쁜 소식이 도착했어요.", image: "./assets/story/q-dolmen-unesco.jpg" },
    "fort-battle": { when: "1871년 · 광성보", text: "거센 물살이 흐르는 해협에 커다란 군함이 나타납니다. 성벽 위의 군사들이 깃발 아래 모여들어요.", say: ["군사", "물러서지 마라! 우리 뒤에는 마을이 있다!"], image: "./assets/story/q-fort-battle.jpg" },
    "fort-door": { when: "1871~1876년 · 전투가 끝난 강화도", text: "포연이 걷힌 성벽 앞에서 사람들이 두 편으로 나뉘어 이야기합니다. \"문을 더 굳게 닫아야 한다!\" \"아니다, 열어야 산다!\"", image: "./assets/story/q-fort-door.jpg" },

    // 영종도
    "yj-island": { when: "1990년대 · 두 섬 사이의 바다", text: "섬과 섬 사이에 둑이 놓이고 바닷물이 빠지기 시작합니다. 넓디넓은 새 땅이 모습을 드러내요.", say: ["미추", "바다였던 자리에 땅이 생기고 있어. 여기에 뭘 지으려는 걸까?"], image: "./assets/story/q-yj-island.jpg" },
    "yj-open": { when: "2001년 3월 29일 · 첫 비행기가 내리는 날", text: "새벽 활주로에 불이 켜지고, 첫 비행기가 구름을 뚫고 내려옵니다. 사람들이 숨죽여 지켜봐요.", say: ["미추", "두근두근해. 이 섬의 첫 손님이야!"], image: "./assets/story/q-yj-open.jpg", video: "./assets/video/meet-yj-open.mp4" },
    "yj-lighthouse": { when: "1903년 봄 · 팔미도", text: "작은 섬 꼭대기 하얀 등대에 방금 첫 불이 들어왔습니다. 해 질 녘, 등대지기 아저씨가 작은 등을 들고 돌계단을 올라갑니다.", say: ["팔미도 아저씨", "불이 들어왔네! 오늘 밤부터 이 바다는 어둡지 않을 걸세."], image: "./assets/story/scene-yeongjong.jpg" },
    "bridge-length": { when: "2009년 · 개통을 앞둔 인천대교", text: "미추가 다리 끝에서 끝까지 날아 보기로 합니다. 한참을 날았는데도 아직 반도 못 왔어요.", say: ["미추", "헉헉… 이 다리, 도대체 끝이 어디야?"], image: "./assets/story/q-bridge-length.jpg" },
    "bridge-tower": { when: "2000년대 · 주탑 공사 현장", text: "바다 한가운데에서 탑이 하루하루 높아집니다. 아래로는 커다란 화물선이 지나가요.", image: "./assets/story/q-bridge-tower.jpg" },
    "icn-hub": { when: "오늘 · 제1여객터미널", text: "전광판에 세계 곳곳의 도시 이름이 가득합니다. 내리는 사람, 갈아타는 사람, 떠나는 사람이 쉴 새 없이 오가요.", say: ["미추", "저 많은 사람이 다 어디로 가는 걸까? 나도 따라가 보고 싶다!"], image: "./assets/story/q-icn-hub.jpg" },
    "icn-ferry": { when: "다리가 놓이기 전 · 영종도로 가는 배 위", text: "섬 사람들이 장에 다녀오는 길입니다. 배를 놓치면 다음 배까지 한참을 기다려야 해요.", image: "./assets/story/q-icn-ferry.jpg" },
    // 새 랜드마크 11곳 (2026-12-05)
    "dohobu-gaeksa": { when: "조선 시대 · 인천도호부", text: "문학산 아래 기와지붕 관아 앞으로 아전과 고을 사람들이 오갑니다. 붉은 대문이 활짝 열려 있어요.", say: ["관아 사령", "사또 납시오!"], image: "./assets/story/q-dohobu-gaeksa.jpg" },
    "dohobu-school": { when: "오늘 · 문학초등학교", text: "운동장 너머 낮은 기와집 두 채 앞을 아이들이 뛰어갑니다. 뒤로 문학산이 보여요.", say: ["미추", "부평도호부처럼 여기도 학교 안이네!"], image: "./assets/story/q-dohobu-school.jpg" },
    "hyanggyo-gate": { when: "1880년대 · 인천향교", text: "홍살문 너머 명륜당 마루에 앉은 유생이 책을 덮고 먼 바다 쪽을 바라봅니다.", say: ["젊은 유생", "바다 너머의 학문은 어떤 것일까…"], image: "./assets/story/q-hyanggyo-gate.jpg?v=20261205b", focus: "center 8%" },
    "hyanggyo-newschool": { when: "1907년 · 인천", text: "새로 지은 학교 앞에서 갓 쓴 아버지가 짧은 머리 아들의 손을 잡고 섰습니다.", say: ["유생이던 아버지", "가서 열심히 배우거라."], image: "./assets/story/q-hyanggyo-newschool.jpg" },
    "wonin-clan": { when: "고려 시대 · 인주", text: "기와집 마당에 등을 달고 잔치 준비가 한창입니다. 사람들이 개경에서 온 소식에 귀를 기울여요.", say: ["인주 고을 사람", "왕비 마마의 고향이 우리 고을이라오!"], image: "./assets/story/q-wonin-clan.jpg" },
    "wonin-name": { when: "오늘 · 연수동 원인재", text: "높은 아파트 사이, 소나무가 둘러싼 언덕 아래 기와집 몇 채가 조용히 모여 있습니다.", say: ["미추", "역 이름이 여기서 왔대!"], image: "./assets/story/q-wonin-name.jpg" },
    "gulpo-canal": { when: "조선 중종 때 · 부평 원통이고개", text: "바위투성이 고개에서 일꾼들이 곡괭이를 내리칩니다. 뒤로는 파다 만 도랑이 길게 이어져요.", say: ["일꾼", "또 바위다! 원통하구나!"], image: "./assets/story/q-gulpo-canal.jpg" },
    "gulpo-return": { when: "오늘 · 부평 굴포천", text: "건물 사이로 맑은 개울이 흐르고 징검다리와 작은 폭포가 생겼습니다. 아이들이 물가를 걸어요.", say: ["동네 아이", "물고기다!"], image: "./assets/story/q-gulpo-return.jpg" },
    "bphyang-who": { when: "조선 시대 · 부평향교", text: "계양산 아래 기와 담장 너머로 글 읽는 소리가 들립니다. 밭에서 돌아온 아이가 발돋움해 안을 들여다봐요.", say: ["들판 아이", "나도 저기서 배우고 싶다…"], image: "./assets/story/q-bphyang-who.jpg" },
    "bphyang-hall": { when: "조선 시대 봄 · 부평향교", text: "명륜당 넓은 마루에서 교생들이 책을 펼쳤습니다. 뒤쪽 높은 곳에 대성전 지붕이 보여요.", say: ["교생이 된 아이", "하늘 천, 따 지…"], image: "./assets/story/q-bphyang-hall.jpg" },
    "yjjin-name": { when: "1653년 · 자연도", text: "작은 섬 나루에 배들이 닿고 군사들이 깃발과 짐을 내립니다. 바위 위로 제비 떼가 날아요.", say: ["영종진 군사", "여기가 새 진터다!"], image: "./assets/story/q-yjjin-name.jpg" },
    "yjjin-unyo": { when: "1875년 가을 · 영종진", text: "바닷가 성 너머로 검은 연기가 오릅니다. 앞바다에는 돛과 굴뚝을 단 군함 한 척이 떠 있어요.", say: ["영종진 군사", "백성들부터 피하게 하라!"], image: "./assets/story/q-yjjin-unyo.jpg" },
    "yonggung-tree": { when: "오늘 · 영종도 용궁사", text: "숲속 돌계단 위, 굵은 느티나무 두 그루가 가지를 맞대고 절 마당을 감싸고 있습니다.", say: ["할아버지 느티나무", "어서 오게."], image: "./assets/story/q-yonggung-tree.jpg" },
    "yonggung-daewongun": { when: "1850년대 · 영종도", text: "숲속 작은 절 마루에서 갓 쓴 선비가 붓을 들고 커다란 종이에 글씨를 씁니다.", say: ["흥선군 이하응", "용… 궁… 사."], image: "./assets/story/q-yonggung-daewongun.jpg" },
    "mulchi-fleet": { when: "1866년 가을 · 물치도 앞바다", text: "숲이 우거진 작은 섬 앞에 돛과 굴뚝을 단 군함들이 줄지어 닻을 내렸습니다. 고깃배 한 척이 멀리서 지켜봐요.", say: ["어부", "배가 또 늘었네…"], image: "./assets/story/q-mulchi-fleet.jpg" },
    "mulchi-name": { when: "오늘 · 물치도", text: "바다 건너 숲에 덮인 작은 섬이 보입니다. 섬 끝에 하얀 무인 등대가 서 있어요.", say: ["미추", "작은 섬에 큰 이야기가 있네!"], image: "./assets/story/q-mulchi-name.jpg" },
    "yeonmu-hall": { when: "1870년 · 강화 연무당", text: "기와를 올린 넓은 건물 앞마당에서 군사들이 깃발 아래 줄지어 훈련합니다.", say: ["훈련병", "하나, 둘! 발을 맞춰라!"], image: "./assets/story/q-yeonmu-hall.jpg" },
    "yeonmu-clauses": { when: "오늘 · 강화 연무당 옛터", text: "강화산성 서문 맞은편 길가에 작은 비석 하나가 조용히 서 있습니다.", say: ["미추", "건물은 없어도 기억은 여기 남아 있어."], image: "./assets/story/q-yeonmu-clauses.jpg" },
    "deokjin-fort": { when: "1866년 가을 · 강화 덕진진", text: "해협을 내려다보는 돌 성벽 아래, 군사들이 작은 배에 조용히 오릅니다.", say: ["조선 군사", "물살이 거세다. 노를 꽉 잡아라."], image: "./assets/story/q-deokjin-fort.jpg" },
    "deokjin-stone": { when: "1867년 · 강화 덕진진", text: "돈대 아래 바닷길 옆에서 석공이 커다란 돌비석에 한 글자씩 새기고 있습니다.", say: ["석공", "다른 나라 배는… 지나가지… 말라."], image: "./assets/story/q-deokjin-stone.jpg" },
    "yongheung-farmer": { when: "1849년 · 강화", text: "초가집 마당 앞에 가마와 차려입은 사람들이 줄지어 섰습니다. 나뭇짐을 지고 돌아온 청년이 놀라 멈춰 서요.", say: ["원범", "저를… 데리러 오셨다고요?"], image: "./assets/story/q-yongheung-farmer.jpg" },
    "yongheung-palace": { when: "오늘 · 강화 용흥궁", text: "좁은 골목 안쪽, 단청 없는 기와집과 작은 비각이 낮은 담장 안에 앉아 있습니다.", say: ["미추", "궁이라는데 생각보다 소박하네!"], image: "./assets/story/q-yongheung-palace.jpg" },
    // 오늘의 인천 6곳 (2026-12-05)
    "munhak-16": { when: "2002년 6월 14일 · 문학경기장", text: "붉은 옷을 입은 관중이 관중석을 가득 메웠습니다. 태극기가 물결치고, 앞줄의 고등학생이 두 팔을 번쩍 들어요.", say: ["고등학생", "골이다! 와아아!"], image: "./assets/story/q-munhak-16.jpg" },
    "munhak-sail": { when: "오늘 · 문학경기장역 앞", text: "역을 나서자 길 건너로 하얀 돛 같은 지붕이 보입니다. 엄마 손을 잡은 아이가 눈을 동그랗게 떠요.", say: ["초등학생", "지붕이 진짜 배 돛 같아!"], image: "./assets/story/q-munhak-sail.jpg" },
    "sorae-train": { when: "1960년대 새벽 · 소래 철교", text: "작은 꼬마기차가 갯벌 위 좁은 철교를 덜컹덜컹 건넙니다. 새우젓 동이를 든 아주머니들이 손을 흔들어요.", say: ["열차 차장", "철교 건널 땐 좀 흔들려요!"], image: "./assets/story/q-sorae-train.jpg" },
    "sorae-market": { when: "1990년대 말 · 소래 염전", text: "해 질 녘 염전에서 늙은 염부가 하얀 소금을 긁어모읍니다. 뒤로 낡은 소금창고가 줄지어 서 있어요.", say: ["늙은 염부", "올해가 마지막 소금이야."], image: "./assets/story/q-sorae-market.jpg" },
    "lock-tide": { when: "1910년대 · 제물포 항구", text: "썰물로 드러난 갯벌에 나무 배들이 기울어 주저앉았습니다. 옆에서는 일꾼들이 커다란 돌로 문을 쌓아요.", say: ["갑문 일꾼", "영차! 이 문만 생기면 되네!"], image: "./assets/story/q-lock-tide.jpg" },
    "lock-elevator": { when: "1974년 · 인천항 갑문", text: "거대한 콘크리트 통로 안에 물이 차오르고, 커다란 화물선이 천천히 떠오릅니다.", say: ["갑문 운영원", "물높이 맞추는 중입니다!"], image: "./assets/story/q-lock-elevator.jpg" },
    "cityhall-move": { when: "1985년 · 구월동", text: "흙먼지 날리는 빈 땅 위에 하얀 새 청사가 섰습니다. 자전거 탄 우체부가 그 앞을 지나가요.", say: ["우체부", "허허벌판에 시청이라니!"], image: "./assets/story/q-cityhall-move.jpg" },
    "cityhall-aetteul": { when: "2019년 가을 · 시청 앞", text: "담장이 있던 자리에 넓은 잔디마당이 생겼습니다. 사람들이 돗자리를 펴고, 아이들은 바닥분수에서 뛰놀아요.", say: ["회사원", "시청 앞에서 소풍을 다 하네요!"], image: "./assets/story/q-cityhall-aetteul.jpg" },
    "grandpark-mountain": { when: "1990년대 봄 · 인천대공원 호숫가", text: "숲이 우거진 산 아래 넓은 호수에 오리배가 떠 있습니다. 할머니와 손주가 벤치에서 도시락을 펼쳐요.", say: ["할머니", "또 오자꾸나."], image: "./assets/story/q-grandpark-mountain.jpg" },
    "grandpark-blossom": { when: "오늘 · 인천대공원 벚꽃길", text: "벚꽃 터널 아래로 꽃잎이 눈처럼 흩날립니다. 솜사탕을 든 아이가 하늘을 올려다봐요.", say: ["꽃길 아이", "꽃잎이 눈처럼 내려요!"], image: "./assets/story/q-grandpark-blossom.jpg" },
    "ara-dream": { when: "2012년 5월 · 경인아라뱃길", text: "오색 풍선이 날아오르고, 첫 유람선이 넓은 뱃길로 미끄러져 나갑니다. 선장이 손을 흔들어요.", say: ["첫 유람선 선장", "바다에서 한강까지 갑니다!"], image: "./assets/story/q-ara-dream.jpg" },
    "ara-sunset": { when: "오늘 · 정서진", text: "조약돌 모양 노을종 구멍 너머로 해가 집니다. 자전거를 세운 학생이 노을을 바라봐요.", say: ["자전거 탄 학생", "여기 노을이 제일 예뻐요."], image: "./assets/story/q-ara-sunset.jpg" },
    // 새 랜드마크 (2026-12-13)
    "emig-voyage": { when: "1902년 12월 · 제물포 부두", text: "찬 바닷바람이 부는 부두. 흰 두루마기와 치마저고리 차림의 사람들이 보따리를 메고 큰 배에 오를 차례를 기다려요.", say: ["이민 가는 청년", "어머니, 돈 많이 벌어서 꼭 돌아올게요!"], image: "./assets/story/q-emig-voyage.jpg" },
    "emig-sugarcane": { when: "1900년대 · 하와이 농장", text: "키보다 큰 풀이 빽빽한 밭. 밀짚모자를 쓴 한국 사람들이 땀을 닦으며 일하다, 쉬는 시간에 고향 노래를 불러요.", say: ["농장 일꾼 아저씨", "고향 생각이 나면 아리랑을 부른다오."], image: "./assets/story/q-emig-sugarcane.jpg" },
    "landing-tide": { when: "1950년 9월 · 인천 앞바다", text: "새벽 바다 위에 회색 배들이 줄지어 기다려요. 갑판 위 선원이 종이와 시계를 자꾸 번갈아 봐요.", say: ["젊은 선원", "때가 될 때까지 기다려야 해. 바다가 길을 열어 줄 때까지."], image: "./assets/story/q-landing-tide.jpg" },
    "landing-hall": { when: "오늘 · 인천상륙작전기념관", text: "층층이 물러나는 돌 건물 사이 넓은 계단 위로 높은 탑이 서 있어요. 참전용사 할아버지가 손주에게 광장의 장갑차를 가리켜요.", say: ["참전용사 할아버지", "이 계단을 오를 때마다 그때 바다가 떠오른단다."], image: "./assets/story/q-landing-hall.jpg" },
    "jayu-first": { when: "개항기 · 언덕 위 공원", text: "언덕 꼭대기 공원길. 양복 입은 서양 사람, 긴 옷의 청나라 상인, 갓 쓴 조선 선비가 나란히 걸으며 아래 항구의 배들을 내려다봐요.", say: ["공원지기", "여기선 어느 나라 사람이든 같이 산책을 한다오."], image: "./assets/story/q-jayu-first.jpg" },
    "jayu-tower": { when: "오늘 · 자유공원 꼭대기", text: "하늘을 찌를 듯한 뾰족한 날들이 양쪽에서 기울어 한 점으로 모여요. 아이들이 그 아래에서 고개를 젖히고 날 끝을 올려다봐요.", say: ["산책하는 할머니", "끝이 꼭 서로 손을 내민 것 같지 않니?"], image: "./assets/story/q-jayu-tower.jpg" },
    "daebul-guest": { when: "1890년대 · 제물포 대불호텔", text: "높다란 서양식 호텔 앞에 배에서 막 내린 서양 손님들이 커다란 가방을 들고 서 있어요. 호텔 일꾼이 짐을 받아 들어요.", say: ["호텔 일꾼", "어서 오십시오! 먼 바다를 건너오셨으니 푹 쉬셔야지요."], image: "./assets/story/q-daebul-guest.jpg" },
    "daebul-glass": { when: "오늘 · 대불호텔전시관", text: "전시관 1층 유리 바닥 아래로 오래된 벽돌과 돌 기초가 보여요. 아이들이 무릎을 꿇고 바닥에 얼굴을 바짝 대고 들여다봐요.", say: ["전시관 해설사", "여러분 발밑을 잘 보세요. 무엇이 보이나요?"], image: "./assets/story/q-daebul-glass.jpg" },
    "sinpo-veg": { when: "1900년대 · 신포 푸성귀전", text: "흙길 장터에서 푸른 옷을 입은 중국 농부가 광주리 가득 처음 보는 채소를 내놓아요. 조선 아낙이 빨갛고 동그란 열매를 신기한 듯 들어 봐요.", say: ["바다 건너온 농부", "처음 보시오? 볶아 먹으면 아주 달다오!"], image: "./assets/story/q-sinpo-veg.jpg" },
    "sinpo-name": { when: "오늘 · 신포국제시장", text: "반원 아치 지붕 아래 밝은 시장 골목. 가족이 종이 상자를 들고 웃고, 여러 나라에서 온 관광객이 과일 좌판을 구경해요.", say: ["가게 할머니", "여기는 옛날부터 여러 나라 손님이 오던 시장이야."], image: "./assets/story/q-sinpo-name.jpg" },
    "artp-warehouse": { when: "1948년 · 개항장 창고", text: "일꾼들이 짐 꾸러미를 높이 쌓아 올린 붉은 벽돌 창고. 노란 철문 사이로 바닷바람이 들어와요.", say: ["창고지기", "이 창고에 쌓인 짐이 배에 실려 먼 데까지 간다네!"], image: "./assets/story/q-artp-warehouse.jpg" },
    "artp-residency": { when: "오늘 · 인천아트플랫폼 작업실", text: "높은 나무 지붕 아래 작업실. 앞치마를 두른 화가가 커다란 바다 그림에 마지막 붓질을 해요.", say: ["화가", "이 창고 창문으로 보이는 바다를 그리고 있어요."], image: "./assets/story/q-artp-residency.jpg" },
    "peace-view": { when: "오늘 · 강화평화전망대", text: "맑은 가을날 전망실. 할머니와 손녀가 망원경으로 바다 건너 들판과 마을을 바라봐요.", say: ["할머니", "저기 보이는 들판이 이 할미의 어머니 고향이란다."], image: "./assets/story/q-peace-view.jpg" },
    "peace-bow": { when: "어느 아침 · 망배단", text: "하얀 두루마기를 입은 할아버지가 바다 건너 북쪽을 향해 천천히 절을 올려요. 상 위에 과일과 술잔이 놓였어요.", say: ["할아버지", "어머니, 올해도 이 아들이 왔습니다."], image: "./assets/story/q-peace-bow.jpg" },
    "asiad-games": { when: "2014년 9월 · 밤의 경기장", text: "밤하늘에 불꽃이 터지고, 아시아 여러 나라 선수들이 깃발을 흔들며 트랙을 걸어요. 자원봉사자 누나가 관중석 아이에게 손을 흔들어요.", say: ["자원봉사자 누나", "45개 나라 선수들이 인천에 모였어요!"], image: "./assets/story/q-asiad-games.jpg" },
    "asiad-seats": { when: "오늘 · 아시아드주경기장 옆 공원", text: "경기장 옆 공원에서 가족이 돗자리를 펴고 연을 날려요. 뒤로 하얀 지붕 아래 관중석이 한쪽에만 남은 경기장이 보여요.", say: ["엄마", "저 경기장, 한쪽이 텅 비어 있지? 무슨 일이 있었을까?"], image: "./assets/story/q-asiad-seats.jpg" },
    // 새 랜드마크 (2026-12-13)
    "daeryong-refuge": { when: "1950년대 · 교동도", text: "배를 타고 건너온 사람들이 나무판과 천막으로 작은 가게를 세워요. 아주머니가 바다 건너 북쪽을 자꾸 돌아보며 좌판을 펼쳐요.", say: ["아주머니", "금방 돌아갈 줄 알았는데…. 그래도 장사는 해야지."], image: "./assets/story/q-daeryong-refuge.jpg" },
    "daeryong-bridge": { when: "오늘 · 대룡시장 골목", text: "옛날 이발소 간판 아래, 할아버지 이발사가 하얀 가운을 입고 손님을 기다려요. 아이들이 신기한 듯 안을 들여다봐요.", say: ["이발소 할아버지", "다리가 생기니 손님이 많이 와. 예전엔 오가기가 참 힘들었지."], image: "./assets/story/q-daeryong-bridge.jpg" },
    "muui-deck": { when: "오늘 · 해상관광탐방로", text: "붉은 바위 절벽을 따라 길이 굽이굽이 이어져요. 가족이 난간에 기대 바위에 뚫린 굴을 가리켜요.", say: ["아빠", "저 바위 좀 봐! 커다란 굴이 뚫려 있네. 누가 저렇게 만들었을까?"], image: "./assets/story/q-muui-deck.jpg" },
    "muui-tide": { when: "오늘 · 실미도 바닷길", text: "물이 빠진 모래톱 위로 사람들이 줄지어 섬으로 건너가요. 해양경찰관이 시계를 가리키며 돌아올 시간을 알려 줘요.", say: ["해양경찰관", "물이 차기 시작하는 시간 전에 꼭 돌아오세요!"], image: "./assets/story/q-muui-tide.jpg" },
  },

  // -------------------------------------------------------------------------
  // 미추의 그림
  // assets/michu/ 폴더에 normal.png, happy.png, surprised.png, worried.png 를 넣으면
  // 아래 벡터 그림 대신 그 이미지를 씁니다(배경이 투명한 정사각형 PNG 권장).
  // 일부 표정만 넣으면 없는 표정은 normal.png 로 대신합니다.
  // -------------------------------------------------------------------------
  customImages: {},
  loadCustomImages() {
    ["normal", "happy", "surprised", "worried"].forEach((mood) => {
      const image = new Image();
      image.onload = () => {
        this.customImages[mood] = image.src;
        window.dispatchEvent(new CustomEvent("incheon-go:guide-image"));
      };
      image.src = `./assets/michu/${mood}.png`;
    });
  },

  portrait(mood = "normal") {
    const custom = this.customImages[mood] || this.customImages.normal;
    if (custom) return `<img src="${custom}" alt="${this.guide.name}" />`;

    const ink = "#16302a";
    const eyes = {
      normal: `<g fill="${ink}"><ellipse cx="82" cy="118" rx="8" ry="10"/><ellipse cx="118" cy="118" rx="8" ry="10"/></g>
        <g fill="#fff"><circle cx="85" cy="114" r="3.2"/><circle cx="121" cy="114" r="3.2"/></g>`,
      happy: `<g fill="none" stroke="${ink}" stroke-width="5.5" stroke-linecap="round"><path d="M72 121q10-15 20 0"/><path d="M108 121q10-15 20 0"/></g>`,
      surprised: `<g fill="${ink}"><circle cx="82" cy="116" r="11.5"/><circle cx="118" cy="116" r="11.5"/></g>
        <g fill="#fff"><circle cx="86" cy="111" r="4.4"/><circle cx="122" cy="111" r="4.4"/><circle cx="78" cy="121" r="2"/><circle cx="114" cy="121" r="2"/></g>`,
      worried: `<g fill="${ink}"><ellipse cx="82" cy="121" rx="7.5" ry="9"/><ellipse cx="118" cy="121" rx="7.5" ry="9"/></g>
        <g fill="#fff"><circle cx="84" cy="118" r="2.8"/><circle cx="120" cy="118" r="2.8"/></g>
        <g fill="none" stroke="${ink}" stroke-width="4.5" stroke-linecap="round"><path d="M68 111l20-7"/><path d="M132 111l-20-7"/></g>`,
    };
    const mouths = {
      normal: `<path d="M90 138q10 9 20 0" fill="none" stroke="${ink}" stroke-width="4.5" stroke-linecap="round"/>`,
      happy: `<path d="M84 134q16 22 32 0z" fill="${ink}"/><path d="M92 143q8 6 16 0q-8-5-16 0z" fill="#ff8f7a"/>`,
      surprised: `<ellipse cx="100" cy="142" rx="7.5" ry="10" fill="${ink}"/>`,
      worried: `<path d="M89 144q11-9 22 0" fill="none" stroke="${ink}" stroke-width="4.5" stroke-linecap="round"/>`,
    };
    // 팔 모양: 왼팔, 오른팔 (몸통 옆에서 뻗어 나옴)
    const arms = {
      normal: `<path d="M52 132q-16 6-18 22"/><path d="M148 128q20-6 22-26"/>`,
      happy: `<path d="M52 124q-20-8-24-28"/><path d="M148 124q20-8 24-28"/>`,
      surprised: `<path d="M52 128q-22 0-30-12"/><path d="M148 128q22 0 30-12"/>`,
      worried: `<path d="M52 138q-14 10-10 28"/><path d="M148 138q14 10 10 28"/>`,
    };
    const hands = {
      normal: `<circle cx="34" cy="156" r="8"/><circle cx="170" cy="100" r="8"/>`,
      happy: `<circle cx="28" cy="94" r="8"/><circle cx="172" cy="94" r="8"/>`,
      surprised: `<circle cx="21" cy="114" r="8"/><circle cx="179" cy="114" r="8"/>`,
      worried: `<circle cx="42" cy="168" r="8"/><circle cx="158" cy="168" r="8"/>`,
    };
    const sparkles = mood === "happy"
      ? `<g fill="#fff6c2"><path d="M30 52l4 10 10 4-10 4-4 10-4-10-10-4 10-4z"/><path d="M172 44l3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/><path d="M182 150l2.5 6 6 2.5-6 2.5-2.5 6-2.5-6-6-2.5 6-2.5z"/></g>`
      : mood === "surprised"
        ? `<g fill="none" stroke="#fff6c2" stroke-width="4" stroke-linecap="round"><path d="M100 14v-10"/><path d="M70 20l-6-8"/><path d="M130 20l6-8"/></g>`
        : mood === "worried"
          ? `<path d="M150 84q8 12 0 18q-8-6 0-18z" fill="#9fd8ef"/>`
          : "";
    const m = eyes[mood] ? mood : "normal";
    return `
      <svg viewBox="0 0 200 220" role="img" aria-label="${this.guide.title} ${this.guide.name}">
        <defs>
          <radialGradient id="michu-aura" cx="50%" cy="56%" r="50%">
            <stop offset="0" stop-color="#f6ffc4" stop-opacity=".9"/>
            <stop offset=".6" stop-color="#c7ff58" stop-opacity=".28"/>
            <stop offset="1" stop-color="#c7ff58" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="michu-glass" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#fffde6"/>
            <stop offset=".55" stop-color="#eaffa8"/>
            <stop offset="1" stop-color="#b9f04a"/>
          </linearGradient>
          <linearGradient id="michu-metal" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#3f6a5a"/>
            <stop offset="1" stop-color="#1d3b33"/>
          </linearGradient>
          <radialGradient id="michu-flame" cx="50%" cy="70%" r="60%">
            <stop offset="0" stop-color="#fff7c9"/>
            <stop offset=".6" stop-color="#ffd166"/>
            <stop offset="1" stop-color="#ff9d4d"/>
          </radialGradient>
        </defs>
        <circle cx="100" cy="122" r="98" fill="url(#michu-aura)"/>
        ${sparkles}
        <!-- 손잡이 고리 -->
        <path d="M78 40a22 20 0 0 1 44 0" fill="none" stroke="url(#michu-metal)" stroke-width="8" stroke-linecap="round"/>
        <!-- 팔 -->
        <g fill="none" stroke="url(#michu-metal)" stroke-width="9" stroke-linecap="round">${arms[m]}</g>
        <g fill="#eaffa8" stroke="${ink}" stroke-width="3">${hands[m]}</g>
        <!-- 발 -->
        <g fill="url(#michu-metal)"><ellipse cx="80" cy="207" rx="15" ry="8"/><ellipse cx="120" cy="207" rx="15" ry="8"/></g>
        <!-- 지붕 -->
        <path d="M58 62q42-36 84 0l6 12H52z" fill="url(#michu-metal)"/>
        <rect x="50" y="70" width="100" height="10" rx="5" fill="#ffd166"/>
        <!-- 유리 몸통 -->
        <rect x="46" y="78" width="108" height="106" rx="46" fill="url(#michu-glass)" stroke="${ink}" stroke-width="5"/>
        <path d="M62 104q6-16 22-18" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".75"/>
        <!-- 머리 위의 불꽃 -->
        <path d="M100 80c6 7 9 10 9 15a9 9 0 0 1-18 0c0-5 3-8 9-15z" fill="url(#michu-flame)">
          <animateTransform attributeName="transform" type="scale" values="1 1;1.06 .94;.96 1.05;1 1" dur="1.8s" repeatCount="indefinite" additive="sum" />
        </path>
        <!-- 얼굴 -->
        <circle cx="66" cy="134" r="9" fill="#ff9d7a" opacity=".5"/>
        <circle cx="134" cy="134" r="9" fill="#ff9d7a" opacity=".5"/>
        ${eyes[m]}
        ${mouths[m]}
        <!-- 받침과 시간 눈금 -->
        <rect x="56" y="178" width="88" height="20" rx="10" fill="url(#michu-metal)"/>
        <circle cx="100" cy="188" r="7.5" fill="#ffd166" stroke="${ink}" stroke-width="2"/>
        <path d="M100 188v-4.5M100 188l3.5 2" fill="none" stroke="${ink}" stroke-width="1.8" stroke-linecap="round"/>
      </svg>`;
  },
};

window.INCHEON_GO_STORY.loadCustomImages();
