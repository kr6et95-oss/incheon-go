// INCHEON GO! — 유물 진열장
// 랜드마크 카드를 얻으면(필수 미션을 모두 풀면) 그곳과 이어진 유물 하나를 받습니다.
// 앨범의 '🏺 유물 진열장'에서 3D 로 돌려 볼 수 있어요 (artifact-viewer.js).
// 모델: 유물 그림(ChatGPT 이미지 생성)을 Tripo 로 3D 로 만든 뒤 tools/shrink_glb.py 로 줄였습니다. assets/artifacts/ATTRIBUTION.md 참고.
// 모두 이야기 속 장면을 떠올리게 하는 '상상 모형'이며 실제 박물관 유물을 본뜬 것이 아닙니다.
window.INCHEON_GO_ARTIFACTS = [
  { id: "oil-lamp", landmark: "munhaksan", name: "미추홀의 흙 등잔", era: "아주 먼 옛날 · 문학산", desc: "흙으로 빚은 그릇에 기름을 붓고 심지를 담가 불을 밝혔어요. 미추가 처음 깨어난 작은 불씨를 떠올리게 하는 등잔이에요." },
  { id: "clam-basket", landmark: "songdo-tidalflat", name: "복례 할머니의 조개 바구니", era: "1990년대 · 송도 갯벌", desc: "갯벌에서 호미로 조개를 캐 바구니 가득 담았어요. 바다를 메워 도시가 서기 전, 송도 사람들의 하루가 담긴 바구니예요." },
  { id: "ship-lantern", landmark: "open-port-museum", name: "돌이의 부두 등불", era: "1883년 · 제물포 부두", desc: "개항 뒤 밤늦게 들어오는 배를 맞던 놋쇠 등불이에요. 돌이는 이 불빛으로 낯선 배들에게 길을 알려 주었대요." },
  { id: "locomotive", landmark: "incheon-station", name: "경인선 증기기관차 모형", era: "1899년 · 제물포역", desc: "1899년 우리나라 첫 철도인 경인선이 제물포와 노량진 사이를 달렸어요. 그때의 증기기관차를 떠올리며 만든 모형이에요." },
  { id: "jajang-bowl", landmark: "jajang-museum", name: "짜장면 한 그릇", era: "1900년대 · 청국 조계", desc: "개항 뒤 인천에 자리 잡은 화교들의 음식에서 짜장면이 시작되었어요. 지금은 온 나라 사람이 즐겨 먹는 음식이 되었죠." },
  { id: "sail-boat", landmark: "gapgotdon", name: "강화 뱃길의 돛단배", era: "1232년 · 강화 나루", desc: "고려가 몽골을 피해 강화로 도읍을 옮길 때, 거센 물살을 건너던 배를 떠올리게 하는 돛단배 모형이에요. 아란이 노를 잡던 그 뱃길이에요." },
  { id: "royal-book", landmark: "goryeogung", name: "외규장각 의궤", era: "조선 · 강화 외규장각", desc: "나라의 큰 행사를 글과 그림으로 꼼꼼히 남긴 책을 의궤라고 해요. 강화 외규장각에 보관되던 의궤는 1866년 병인양요 때 프랑스군이 가져갔다가 2011년에 돌아왔어요." },
  { id: "dolmen", landmark: "dolmen", name: "작은 고인돌", era: "청동기 시대 · 강화", desc: "큰 덮개돌을 굄돌 위에 얹은 청동기 시대의 무덤이에요. 강화 고인돌은 세계유산이에요." },
  { id: "lighthouse-lamp", landmark: "palmido-lighthouse", name: "팔미도 등대의 불", era: "1903년 · 팔미도", desc: "1903년 팔미도에 우리나라 첫 등대의 불이 켜졌어요. 둥근 렌즈가 작은 불빛을 모아 먼바다까지 보내 주었어요." },
  { id: "gate-lantern", landmark: "camp-market", name: "순이 어머니의 등", era: "1941년 · 부평", desc: "공장에 간 딸이 길을 잃지 않도록 어머니가 대문 앞에 걸어 두던 등이에요. 기다림과 기억을 지켜 온 불빛이에요." },
  { id: "mokgan", landmark: "gyeyang-fortress", name: "『논어』 목간", era: "삼국 시대 · 계양산성", desc: "종이가 귀하던 때 나무 조각에 글을 썼어요. 계양산성의 우물에서 『논어』 구절이 적힌 목간이 나왔어요." },
  { id: "gramophone", landmark: "jemulpo-club", name: "제물포구락부의 축음기", era: "1900년대 · 제물포구락부", desc: "개항장의 외국인들이 모이던 사교 클럽에서는 축음기로 음악을 들었을 거예요. 새 문물이 처음 들어오던 인천의 분위기를 떠올리게 해요." },
  { id: "cotton-armor", landmark: "gwangseongbo", name: "무명 갑옷(면제배갑)", era: "1871년 · 광성보", desc: "무명천을 여러 겹 겹쳐 만든 조선군의 갑옷이에요. 총알을 막으려고 만들었지만 무겁고 더웠대요. 신미양요 때 광성보를 지킨 군사들을 떠올리게 해요." },
  { id: "hongipo", landmark: "chojijin", name: "초지진의 대포", era: "1870년대 · 초지진", desc: "강화 바닷길을 지키던 조선의 대포를 떠올리며 만든 모형이에요. 초지진 성벽 옆 소나무에는 그때의 포탄 자국이 남아 있어요." },
  { id: "slate-satchel", landmark: "changyeong-school", name: "석판과 책보", era: "1907년 · 창영학교", desc: "공책이 귀하던 때에는 석판에 석필로 쓰고 지우며 공부했어요. 책은 보자기(책보)에 싸서 들고 다녔대요." },
  { id: "water-yoke", landmark: "sudoguksan-museum", name: "달동네 물지게", era: "1960년대 · 수도국산", desc: "집에 수도가 없던 언덕 동네에서는 공동 수도에서 받은 물을 물지게로 날랐어요. 서로 기대어 살던 달동네의 하루가 담겨 있어요." },
  { id: "altar-model", landmark: "chamseongdan", name: "참성단 돌 제단 모형", era: "아주 먼 옛날 · 마니산", desc: "아래는 둥글고 위는 네모난 참성단을 작게 만든 모형이에요. 지금도 개천절 행사가 열리고 전국체전 성화를 피우는 곳이에요." },
  { id: "mason-tools", landmark: "hongyemun", name: "석공의 정과 메", era: "1908년 · 홍예문", desc: "단단한 화강암을 정과 메로 쪼아 다듬었어요. 무지개 모양 홍예문의 돌 하나하나에 일꾼들의 손길이 남아 있어요." },
  { id: "church-bell", landmark: "dapdong", name: "답동성당의 종", era: "1897년 · 답동", desc: "종소리로 사람들을 불러 모으던 성당의 종을 떠올리며 만든 모형이에요. 언덕 위 종탑에서 울린 소리가 항구까지 퍼졌을 거예요." },
].map((a) => ({ ...a, model: `./assets/artifacts/${a.id}.glb?v=2`, image: `./assets/artifacts/${a.id}.jpg?v=2` }));
