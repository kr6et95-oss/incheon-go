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
    ["surprised", "앗, 내 불빛이 보이는구나! 드디어 찾았다… 네가 {name} 맞지?"],
    ["normal", "나는 미추. 인천의 옛 이름 '미추홀'에서 이름을 딴 시간 등불지기야. 내 등불은 아주 오래전부터 사람들 손에서 손으로 건네져 왔어."],
    ["worried", "그런데 둘러봐. 도시가 온통 잿빛이지? '망각의 안개'가 사람들의 기억을 덮어 버려서, 기억으로 칠해져 있던 인천의 색이 모두 사라졌어."],
    ["worried", "등불을 들어 주던 사람들 얼굴도 가물가물해. 이대로 두면 내 불빛도 꺼지고 말 거야."],
    ["normal", "하지만 방법이 있어! 내 등불은 시간의 문을 열 수 있거든. 그 장소의 옛날로 가서 무슨 일이 있었는지 직접 보고 오면, 기억과 함께 색이 돌아와."],
    ["normal", "그리고 지역마다 옛사람이 남긴 '불씨'가 하나씩 숨어 있어. 다섯 개를 다 모으면 안개가 왜 생겼는지도 알 수 있을 거야."],
    ["happy", "어느 지역부터 가도 괜찮아. {name}, 준비됐지? 내 손잡이를 꼭 잡아. 시간의 문을 열게!"],
  ],

  // 대화 상자 위에 뜨는 그림. 키 = 장면 이름(intro, finale, meet:미션 id, epilogue:지역 id).
  // 그림은 ChatGPT 이미지 생성으로 만들었습니다 (assets/story/ATTRIBUTION.md).
  art: {
    intro: "./assets/story/scene-opening.jpg",
    finale: "./assets/story/scene-ending.jpg",
    "meet:songdo-land": "./assets/story/scene-songdo.jpg",
    "epilogue:songdo": "./assets/story/scene-songdo.jpg",
    "meet:port-open": "./assets/story/scene-port.jpg",
    "epilogue:port": "./assets/story/scene-port.jpg",
    "meet:ganghwa-capital": "./assets/story/scene-ganghwa.jpg",
    "epilogue:ganghwa": "./assets/story/scene-ganghwa.jpg",
    "meet:yj-lighthouse": "./assets/story/scene-yeongjong.jpg",
    "epilogue:yeongjong": "./assets/story/scene-yeongjong.jpg",
    "meet:bp-arsenal": "./assets/story/scene-bupyeong.jpg",
    "epilogue:bupyeong": "./assets/story/scene-bupyeong.jpg",
  },

  // 등장인물 (모두 지어낸 인물입니다). icon 은 얼굴 대신 그 사람을 떠올리게 하는 물건입니다. 대사 세 번째 칸에 id 를 쓰면 그 사람이 말합니다.
  cast: {
    halmae: {"name": "복례 할머니", "role": "1990년대 · 송도 갯벌", "icon": "🐚", "image": "./assets/story/cast-halmae.jpg"},
    dori: {"name": "돌이", "role": "1883년 · 제물포 부두", "icon": "⚓", "image": "./assets/story/cast-dori.jpg"},
    aran: {"name": "아란", "role": "1232년 · 강화 뱃길", "icon": "⛵", "image": "./assets/story/cast-aran.jpg"},
    keeper: {"name": "팔미도 아저씨", "role": "1903년 · 팔미도", "icon": "🕯️", "image": "./assets/story/cast-keeper.jpg"},
    mother: {"name": "순이 어머니", "role": "1941년 · 부평", "icon": "🏮", "image": "./assets/story/cast-mother.jpg"},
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
        ["normal", "여기는 송도야. 높은 건물이 가득하지만, 내가 어릴 적 이곳은 온통 바다와 갯벌이었어."],
        ["surprised", "바다였던 곳이 어떻게 도시가 됐을까? 그 기억이 안개에 덮여서 건물들도 제 색을 잃었어."],
        ["worried", "이 근처에서 불씨의 기척이 느껴져. 짭조름한 바다 냄새랑 섞여서… 누가 남긴 걸까?"],
        ["happy", "가까운 과거부터 거슬러 올라가 보자. 다리가 놓이던 날로 출발!"],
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
    "songdo-land": [
      ["normal", "도착했어, {name}. 1990년대의 송도야. 건물이 하나도 없지?"],
      ["surprised", "어, 저기 갯벌 끝에 누가 있어. 작은 등을 들고…"],
      ["normal", "아이고, 이 새벽에 웬 꼬마 손님이래? 발 빠진다, 내 발자국만 밟고 오너라.", "halmae"],
      ["normal", "나는 평생 이 뻘에서 조개를 캐서 자식들을 키웠단다. 저 트럭들이 흙을 다 부으면 이 뻘도 없어진다지. 서운해도 어쩌겠니, 새 도시가 선다는데.", "halmae"],
      ["worried", "할머니가 든 저 등… 어쩐지 낯이 익어. {name}, 여기가 어떤 곳이었는지 잘 봐 두자."],
    ],
    "port-open": [
      ["normal", "1883년 제물포야. 사람이 정말 많지? {name}, 내 곁에 꼭 붙어 있어."],
      ["happy", "비켜요, 비켜! 짐 내려갑니다! …어, 너는 처음 보는 옷을 입었네? 저 큰 배 타고 왔어?", "dori"],
      ["normal", "나는 돌이. 밤배가 들어오면 이 등으로 손님들 발밑을 비춰 주고 심부름값을 받아. 요즘은 날마다 처음 보는 배가 들어와서 눈이 핑핑 돌아.", "dori"],
      ["worried", "어른들은 세상이 바뀐다고 수군대. 좋은 건지 나쁜 건지는 나도 잘 모르겠어.", "dori"],
      ["surprised", "저 아이가 든 등… {name}, 봤어? 우선 이 부두에서 무슨 일이 벌어지고 있는지 알아보자."],
    ],
    "ganghwa-capital": [
      ["normal", "1232년, 바다를 건너는 배 위야. 흔들리니까 꼭 잡아, {name}."],
      ["worried", "쉿, 조용히 해. 뭍에서 말발굽 소리가 들리잖아. …너희도 피란 가는 길이야?", "aran"],
      ["normal", "나는 아란. 아버지가 뱃사공이셔. 밤에는 내가 뱃머리에서 이 등으로 물길을 비춰. 여기는 물살이 사나워서 길을 모르면 못 건너.", "aran"],
      ["worried", "임금님도 이 바다를 건너셨대. 저 섬에 가면 다들 무사할 수 있을까?", "aran"],
      ["worried", "저 아이의 등불… 따뜻한 느낌이 나. {name}, 사람들이 왜 바다를 건너는지 알아보자."],
    ],
    "yj-lighthouse": [
      ["normal", "1903년, 팔미도라는 작은 섬이야. 해가 지고 있어."],
      ["normal", "어이쿠, 이 외딴섬에 손님이 다 오셨네. 계단이 가파르니 조심해서 따라오게.", "keeper"],
      ["normal", "오늘 밤 처음으로 저 하얀 탑에 불을 켠다네. 이 바다는 물이 얕고 섬이 많아서 밤배가 길을 잃기 일쑤였지.", "keeper"],
      ["happy", "불 하나가 배 수십 척을 살리는 거야. 그래서 나는 하룻밤도 이 불을 꺼뜨릴 수가 없다네.", "keeper"],
      ["happy", "하룻밤도 꺼뜨리지 않는 불이라니… 멋지다. {name}, 저 하얀 탑이 무엇인지 알아보자."],
    ],
    "bp-arsenal": [
      ["worried", "1941년의 부평이야. 일본이 우리나라를 빼앗아 다스리던 때지. {name}, 여기서는 조용히 지켜보자."],
      ["normal", "얘들아, 그쪽으로는 가지 마라. 저 담장 안은 아무나 못 들어가는 곳이란다.", "mother"],
      ["worried", "우리 딸도 학교 대신 저 공장에 나간단다. 날마다 캄캄해져야 돌아와. 그래서 이렇게 대문 앞에 등을 걸어 두지. 길 잃지 말라고.", "mother"],
      ["normal", "언젠가 저 담장이 없어지는 날이 오겠지. 그때까지 이 불은 내가 지킬 거란다.", "mother"],
      ["worried", "…저 등불, 따뜻하고 슬퍼. {name}, 저 담장 안에서 무슨 일이 있었는지 알아보자."],
    ],
  },

  landmarks: {
    "dongincheon-station": [
      ["happy", "동인천역에 다시 사람들이 북적여! 축현역이라 불리던 때부터 이어진 발걸음이야."],
    ],
    "naedong-anglican": [
      ["happy", "언덕 위 돌 성당에 종소리가 돌아왔어!"],
      ["normal", "이 자리에서 아픈 사람들을 돌보던 병원의 기억도 함께 깨어났어."],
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
    ],
    "sudoguksan-museum": [
      ["happy", "달동네의 골목 불빛이 다시 켜졌어!"],
      ["normal", "가난했지만 서로 기대어 살던 사람들의 온기가 여기 남아 있어."],
    ],
    paeru: [
      ["happy", "패루가 다시 붉고 금빛으로 빛나! 문 너머로 차이나타운이 보여."],
      ["normal", "백사십 년 전, 바다를 건너온 사람들이 이 골목에서 새 삶을 시작했어."],
    ],
    "incheon-station": [
      ["happy", "들려? 인천역에 다시 기적 소리가 울려!"],
      ["normal", "우리나라의 모든 철길은 바로 여기에서 시작됐어."],
    ],
    "wolmi-observatory": [
      ["surprised", "월미산 꼭대기에 유리 전망대가 나타났어! 항구가 한눈에 보여."],
      ["normal", "오래 닫혀 있던 산이 이제는 누구나 오르는 곳이 됐어."],
    ],
    "yeongjong-bridge": [
      ["surprised", "영종대교가 바다 위에 다시 걸렸어! 위로는 자동차, 아래로는 기차가 달려."],
      ["happy", "이 다리가 놓인 날부터 영종도는 더는 외딴섬이 아니었어."],
    ],
    chamseongdan: [
      ["happy", "마니산 꼭대기에 참성단이 돌아왔어! 둥근 단 위에 네모난 단이 보이지?"],
      ["normal", "아주 오래전부터 사람들은 여기에서 하늘을 올려다봤어."],
    ],
    "ganghwa-anglican": [
      ["surprised", "기와지붕 위에 십자가라니! 강화성당이 제 모습을 찾았어."],
      ["happy", "서로 다른 두 문화가 한 지붕 아래에서 만난 집이야."],
    ],
    "bupyeong-museum": [
      ["happy", "부평역사박물관에 불이 켜졌어! 부평의 기억이 여기 다 모여 있어."],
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
    ],
    "writing-museum": [
      ["happy", "하얀 두루마리가 스르르 펼쳐졌어! 세계의 글자들이 돌아왔네."],
      ["normal", "글자가 없었다면 나도 옛 기억을 전해 줄 수 없었을 거야. 기록은 시간 여행의 열쇠거든."],
    ],
    "art-center": [
      ["happy", "들려? 아트센터에 음악이 다시 흐르고 있어!"],
      ["normal", "지휘자의 손짓처럼 생긴 지붕 아래로 수많은 소리가 하나로 모이는 곳이야."],
    ],
    dapdong: [
      ["happy", "댕, 댕! 답동성당의 종소리가 돌아왔어."],
      ["normal", "붉은 벽돌 하나하나에 백 년이 넘는 시간이 쌓여 있구나."],
    ],
    "open-port-museum": [
      ["happy", "돌로 지은 옛 은행에 다시 불이 켜졌어!"],
      ["normal", "돈을 다루던 곳이 이제는 개항의 기억을 지키는 박물관이 되었네."],
    ],
    hongyemun: [
      ["happy", "무지개 돌문이 열렸어! 언덕 너머 바람이 불어와."],
      ["normal", "이 문을 누가 왜 뚫었는지 알고 지나가면, 길이 다르게 보일 거야."],
    ],
    "macarthur-statue": [
      ["happy", "안개가 걷히고 동상이 다시 바다를 바라보고 있어."],
      ["normal", "1950년 가을, 저 바다에서 전쟁의 흐름이 바뀌었지."],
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
      ["happy", "제물포구락부에 불이 켜졌어! 120여 년 전 음악 소리가 들리는 것 같아."],
      ["normal", "여러 나라 사람이 한 언덕에 모여 살던 때의 기억이야."],
    ],
    "jajang-museum": [
      ["happy", "킁킁, 짜장면 냄새! 옛 공화춘의 기억이 돌아왔어."],
      ["normal", "바다를 건너온 사람들이 이 거리에서 새 삶을 시작했지. 음식에도 역사가 담겨 있구나."],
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
    ],
    "icn-terminal": [
      ["happy", "터미널에 불이 들어왔어! 세계 곳곳으로 가는 문이 다시 열렸네."],
      ["normal", "배로만 오던 섬이 이제는 세계와 이어진 곳이 됐어. 언젠가 탐험대원도 여기서 먼 여행을 떠나겠지?"],
    ],
    "songdo-tidalflat": [
      ["happy", "갯벌이 다시 반짝여! 물길 사이로 저어새가 걸어 다녀."],
      ["happy", "(복례 할머니의 목소리) 아이고, 아직 이만큼 남아 있었구나. 저어새들이 올해도 왔네.", "halmae"],
      ["normal", "도시와 갯벌이 함께 사는 방법을 찾는 것, 그게 이제 우리 숙제야."],
    ],
    "munhaksan": [
      ["surprised", "여기가 문학산이야! 아주 먼 옛날 비류가 '미추홀'이라는 나라를 세웠다고 전해지는 곳이지."],
      ["normal", "내 이름 '미추'가 바로 여기서 왔어. 인천에서 가장 오래된 이야기가 시작된 산이야."],
      ["happy", "꼭대기 봉수대에서 불을 피워 소식을 전했대. 어쩌면 내 첫 불빛도 여기서 붙었을지 몰라."],
    ],
    "gapgotdon": [
      ["happy", "갑곶돈대의 성벽에 색이 돌아왔어!"],
      ["happy", "(아란이의 목소리) 여기야! 내가 등불로 물길을 비추던 나루가 바로 이 앞이야.", "aran"],
      ["normal", "몽골군이 건너지 못한 그 바다 위에, 지금은 다리가 놓였네."],
    ],
    "palmido-lighthouse": [
      ["surprised", "팔미도 꼭대기에 하얀 등대 두 개가 나란히 섰어!"],
      ["happy", "(아저씨의 목소리) 백 년 동안 이 불을 지켰지. 이제는 옆의 새 등대가 일하고, 나는 쉬면서 이야기를 들려준다네.", "keeper"],
      ["normal", "전쟁 때도 이 작은 불빛이 수많은 배의 길을 밝혔대."],
    ],
    "camp-market": [
      ["happy", "캠프마켓의 담장이 열렸어! 잔디밭에서 아이들 웃음소리가 들려."],
      ["happy", "(순이 어머니의 목소리) 팔십 년이 걸렸구나. 아이들이 마음껏 뛰노는 걸 보니, 이제 등을 내려놓아도 되겠다.", "mother"],
      ["normal", "기다림 끝에 돌아온 땅이야. 이곳을 어떻게 가꿀지는 이제 우리가 정할 차례야."],
    ],
  },

  finale: [
    ["happy", "해냈어, {name}! 인천의 모든 색이 돌아왔어. 불씨 다섯 개도 모두 모였어!"],
    ["surprised", "어…? 등불이 눈부시게 밝아져. 다섯 사람의 목소리가 한꺼번에 들려!"],
    ["normal", "갯벌의 복례 할머니, 부두의 돌이, 뱃길을 비추던 아란이, 팔미도의 등대지기 아저씨, 딸을 기다리던 순이 어머니… 모두 내 등불을 들고 다음 사람에게 건네준 사람들이야."],
    ["worried", "이제 알겠어. 안개는 누가 보낸 게 아니었어. 아무도 묻지 않고, 아무도 이야기해 주지 않을 때 저절로 피어난 거야."],
    ["worried", "등불을 건네받을 사람이 끊겼던 거지. 그래서 나 혼자 잿빛 도시를 떠돌고 있었던 거고."],
    ["surprised", "그런데 네가 물어봐 줬잖아. 옛날에 여기서 무슨 일이 있었는지, 하나하나 다!"],
    ["happy", "그러니까 오늘부터는 {name}, 네가 인천의 새 등불지기야."],
    ["normal", "색을 지키는 방법은 하나야. 잊지 않고, 다른 사람에게 이야기해 주는 것. 집에 가서 오늘 본 것을 한 가지만 들려줘."],
    ["happy", "고마워, 새 등불지기. 내 불빛은 언제나 네 곁에 있을게. 또 만나!"],
  ],


  scenes: {
    // 인물과 이어지는 새 랜드마크 (2026-12-03 추가)
    "flat-ramsar": { when: "오늘 · 송도 갯벌", text: "썰물이 빠지자 넓은 갯벌이 반짝입니다. 멀리 높은 빌딩들이 갯벌 끝에 줄지어 서 있어요.", say: ["미추", "할머니가 조개를 캐던 갯벌이 아직 여기 남아 있어!"], image: "./assets/story/q-flat-ramsar.jpg" },
    "flat-spoonbill": { when: "봄 · 송도 갯벌", text: "주걱 같은 부리를 가진 하얀 새들이 얕은 물을 휘휘 저으며 먹이를 찾습니다.", say: ["미추", "쉿, 조용히. 저어새가 놀라면 안 돼."], image: "./assets/story/q-flat-spoonbill.jpg" },
    "munhak-michu": { when: "아주 먼 옛날 · 문학산", text: "바다를 건너온 사람들이 산 위에 올라 넓은 바다와 들을 내려다봅니다. 한 젊은이가 이곳에 나라를 세우자고 말해요.", say: ["미추", "미추홀… 내 이름이랑 똑같아!"], image: "./assets/story/q-munhak-michu.jpg" },
    "munhak-open": { when: "2015년 10월 · 문학산 정상", text: "오랫동안 닫혀 있던 정상에 사람들이 줄지어 올라옵니다. 봉수대 자리에서 다시 불꽃이 피어올라요.", say: ["등산객", "드디어 꼭대기에서 인천을 내려다보는구나!"], image: "./assets/story/q-munhak-open.jpg" },
    "gapgot-crossing": { when: "1232년 · 갑곶 나루", text: "좁은 바다 건너편에 말을 탄 군대가 멈춰 섰습니다. 거센 물살 때문에 아무도 건너오지 못해요.", say: ["아란", "물살이 우리 편이야. 저쪽에선 못 건너와!"], image: "./assets/story/q-gapgot-crossing.jpg" },
    "gapgot-french": { when: "1866년 · 갑곶돈대", text: "낯선 깃발을 단 배들이 해협에 나타납니다. 돈대 위의 군사들이 대포 곁으로 모여들어요.", say: ["군사", "저 배들이 나루로 다가온다!"], image: "./assets/story/q-gapgot-french.jpg" },
    "palmido-first": { when: "1903년 6월 1일 · 팔미도", text: "작은 섬 꼭대기의 하얀 탑에 처음으로 불이 켜집니다. 지나가던 배의 선원들이 손을 흔들어요.", say: ["팔미도 아저씨", "오늘부터 이 바다는 어둡지 않을 걸세."], image: "./assets/story/q-palmido-first.jpg" },
    "palmido-landing": { when: "1950년 9월 · 팔미도", text: "깜깜한 새벽 바다 위로 등대 불빛이 길게 뻗어 나갑니다. 멀리서 수많은 배가 그 빛을 따라 움직여요.", say: ["미추", "저 작은 불빛 하나가 길을 열어 주고 있어."], image: "./assets/story/q-palmido-landing.jpg" },
    "camp-return": { when: "2019년 · 부평 캠프마켓", text: "80년 가까이 닫혀 있던 담장의 문이 천천히 열립니다. 사람들이 조심스럽게 안을 들여다봐요.", say: ["순이 어머니(목소리)", "드디어… 이 문이 열리는구나."], image: "./assets/story/q-camp-return.jpg" },
    "camp-park": { when: "오늘 · 캠프마켓", text: "오래된 벽돌 건물 앞 잔디밭에서 아이들이 공을 차고, 어른들은 옛 사진 전시를 둘러봅니다.", say: ["아이", "여기 예전엔 못 들어왔대!"], image: "./assets/story/q-camp-park.jpg" },
    // 동인천 일대 (2026-12-02 추가)
    "dstation-name": { when: "1899년 · 축현역", text: "작은 역에 기차가 멈추자 보따리를 든 사람들이 내립니다. 역 앞 고갯길로 장꾼들이 줄지어 올라가요.", say: ["장꾼", "기차에서 내리면 고개 넘어 장터가 코앞이지!"], image: "./assets/story/q-dstation-name.jpg" },
    "dstation-center": { when: "1970년대 · 동인천역 앞", text: "교복 입은 학생들과 장 보러 나온 사람들로 역 앞이 가득합니다. 극장 간판 아래 줄이 길게 늘어섰어요.", image: "./assets/story/q-dstation-center.jpg" },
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
    "palace-capital": { when: "1232년 · 강화도로 가는 배", text: "임금과 신하들을 태운 배가 바다를 건넙니다. 뭍에서는 말을 탄 군대가 바닷가에서 멈춰 섭니다.", say: ["미추", "섬에 새 궁궐을 짓는대. 얼마나 오래 머물게 될까?"], image: "./assets/story/q-palace-capital.jpg" },
    "palace-library": { when: "1866년 · 외규장각", text: "비단으로 싼 책들이 상자에 담겨 배로 옮겨집니다. 미추가 안타까운 얼굴로 그 뒤를 따라갑니다.", image: "./assets/story/q-palace-library.jpg" },
    "club-social": { when: "1901년 · 언덕 위의 새 건물", text: "하얀 건물 안에서 피아노 소리와 웃음소리가 새어 나옵니다. 문패에는 낯선 한자 세 글자가 적혀 있어요.", say: ["미추", "문틈으로 들여다보자. 다들 무슨 말로 이야기하는 걸까?"], image: "./assets/story/q-club-social.jpg" },
    "club-concession": { when: "1890년대 · 조계지 경계 계단", text: "돌계단을 가운데 두고 왼쪽과 오른쪽의 집 모양이 전혀 다릅니다. 나라마다 사는 구역이 나뉘어 있어요.", image: "./assets/story/q-club-concession.jpg" },
    "club-firsts": { when: "개항기 · 부두 앞 큰길", text: "부두에서 내린 여행자들이 3층짜리 서양식 건물로 들어갑니다. 미추가 수첩에 '최초'라고 적고 또 적어요.", image: "./assets/story/q-club-firsts.jpg" },
    "jajang-origin": { when: "1900년대 초 · 청국 조계 거리", text: "부두 일을 마친 사람들이 국수 한 그릇을 받아 들고 볶은 장에 쓱쓱 비빕니다. 고소한 냄새가 골목에 가득해요.", say: ["일꾼", "고된 하루 끝에 이 한 그릇이면 힘이 나지!"], image: "./assets/story/q-jajang-origin.jpg" },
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
    "yj-open": { when: "2001년 3월 29일 · 첫 비행기가 내리는 날", text: "새벽 활주로에 불이 켜지고, 첫 비행기가 구름을 뚫고 내려옵니다. 사람들이 숨죽여 지켜봐요.", say: ["미추", "두근두근해. 이 섬의 첫 손님이야!"], image: "./assets/story/q-yj-open.jpg" },
    "yj-lighthouse": { when: "1903년 · 팔미도", text: "작은 섬 꼭대기에 하얀 탑이 섰습니다. 해가 지자 처음으로 불빛이 바다를 비춰요. 섬지기 아저씨가 작은 등을 들고 계단을 올라갑니다.", say: ["팔미도 아저씨", "자, 불을 올리네. 오늘 밤부터 이 바다는 어둡지 않을 걸세."], image: "./assets/story/scene-yeongjong.jpg" },
    "bridge-length": { when: "2009년 · 개통을 앞둔 인천대교", text: "미추가 다리 끝에서 끝까지 날아 보기로 합니다. 한참을 날았는데도 아직 반도 못 왔어요.", say: ["미추", "헉헉… 이 다리, 도대체 끝이 어디야?"], image: "./assets/story/q-bridge-length.jpg" },
    "bridge-tower": { when: "2000년대 · 주탑 공사 현장", text: "바다 한가운데에서 탑이 하루하루 높아집니다. 아래로는 커다란 화물선이 지나가요.", image: "./assets/story/q-bridge-tower.jpg" },
    "icn-hub": { when: "오늘 · 제1여객터미널", text: "전광판에 세계 곳곳의 도시 이름이 가득합니다. 내리는 사람, 갈아타는 사람, 떠나는 사람이 쉴 새 없이 오가요.", say: ["미추", "저 많은 사람이 다 어디로 가는 걸까? 나도 따라가 보고 싶다!"], image: "./assets/story/q-icn-hub.jpg" },
    "icn-ferry": { when: "다리가 놓이기 전 · 영종도로 가는 배 위", text: "섬 사람들이 장에 다녀오는 길입니다. 배를 놓치면 다음 배까지 한참을 기다려야 해요.", image: "./assets/story/q-icn-ferry.jpg" },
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
