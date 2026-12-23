# 걸어 보기 장면 (assets/walk)

모두 tools/make_walk_*.py 로 코드로 만든 어림 모형입니다(AI 생성 아님). 치수·배치·가게 모양은 실제와 다를 수 있습니다.

## 차이나타운·개항장 (chinatown.glb, chinatown-movers.glb)
- 길·건물 자리·자유공원 경계: OpenStreetMap (© OpenStreetMap contributors, ODbL)
  — tools/prep_chinatown_data.py 가 tools/data/chinatown_osm.json 으로 정리합니다.
- 땅 높이: SRTM 30m 높이 자료(NASA, 공개)를 부드럽게 다듬어 인천역 앞을 0 m 로 맞췄습니다.
- 지도에 건물이 비어 있는 길가는 상가를 지어 채웠고, 랜드마크(패루·공화춘·짜장면박물관·경계계단·공자상·
  근대건축전시관·개항박물관·대불호텔)는 사진을 보고 모양을 맞췄습니다.

- 중화가의 붉은 장식 기둥과 파란 과자점 간판·차양·진열대는 [인천투어의 거리 사진](https://itour.incheon.go.kr/thmtour/thmtour/detail.do?cotId=ITA26012722554873534)을, 홍등과 공갈빵·탕후루·화덕만두는 [한국관광공사 여행기](https://korean.visitkorea.or.kr/detail/rem_detail.do?cotid=0180a807-3798-4f41-8caa-fb10508f67c8)를 참고했습니다. 상점 이름, 메뉴판 디자인과 노점 위치는 게임에 맞춰 구성했습니다.

- [인천투어 초한지 벽화거리](https://itour.incheon.go.kr/ssst/ssst/detail.do?cotId=ITD21122910333562687)와 [삼국지 벽화거리](https://itour.incheon.go.kr/ssst/ssst/detail.do?cotId=ITD22012116484445347) 사진의 기와와 담장 구획을 참고했습니다. 고사별 그림은 게임용으로 새로 그렸으며, 실제 벽화의 수와 순서는 다릅니다.
- 골목 안 저층 건물은 학교, 길, 공원과 기존 건물을 피하고 도로 방향과 땅 높이에 따라 추정 배치했습니다. 실제 개별 건물의 위치나 층수를 나타내지 않습니다.

## 송도 센트럴파크 트라이볼 물마당 (assets/central-park/central-park.glb)
- 물마당 모양과 다리·보행로 자리: OpenStreetMap (© OpenStreetMap contributors, ODbL) — 연못 way 448332288 과 둘레 footway.
- 다리 모양(밝은 콘크리트 판, 가는 원기둥, 유리 난간)과 남서쪽 물가 쇠 난간은 사진을 보고 맞췄습니다.

## 월미바다열차 타 보기 (seatrain.glb, seatrain-movers.glb)
- 만든 방법: `tools/make_walk_seatrain.py` (2026-12-08). 철길·기둥·역·열차 모양과 철길 높이는 지도 모형(`tools/make_wolmi_sea_train.py`)을 그대로 씁니다.
  걸어 보기용으로 승강장을 넓히고(철길 가운데에서 유리 벽까지 6.2 m) 지붕을 높였습니다(미추가 열차 지붕 위에 타요).
  - 실행: `python tools/make_walk_seatrain.py assets/walk/seatrain.glb` (움직이는 조각 `seatrain-movers.glb` 도 같이 만들어요)
- 철길 선·역 자리: OpenStreetMap way 513111177 등 (`tools/ref/wolmi-osm.json`)
- 섬 땅과 바다: OpenStreetMap 해안선(natural=coastline)과 물(natural=water, '인천항(내항)' way 37220382 등) — `tools/ref/wolmi-water-osm.json`
- 월미산: OpenStreetMap '월미산공원' way 231020891 의 경계 안을 숲 덮인 산으로 세웠습니다. 꼭대기는 월미전망대 자리, 높이(약 98 m)는 어림값이에요.
- 길·둘레 건물: OpenStreetMap 길(`tools/ref/wolmi-coast-osm.json`)과 건물 자리(`tools/ref/wolmi-buildings-osm.json`, building=*).
  건물 높이는 층수 표시가 있으면 그것으로, 없으면 쓰임새(공장·창고·저장 탱크·아파트 등)로 어림했습니다.
- 모든 OSM 자료: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
- 기억 조각 글의 사실 확인: 인천교통공사 월미바다열차 시설 안내, 위키백과 '월미바다열차'·'월미도'·'인천상륙작전'·'인천항 갑문'·'한국이민사박물관'
- 내항의 배(컨테이너선·벌크선·자동차 운반선·예인선)와 부두 크레인: `tools/harbor_props.py` 로 만든 어림 모형. OSM 내항 물 경계를 따라
  150 m 넘는 부두 가장자리에 배와 크레인을 놓았습니다(자리·종류는 지어낸 것).

## 월미테마파크 걸어 보기 (themepark.glb, themepark-movers.glb)
- 만든 방법: `tools/make_walk_themepark.py` (2026-12-08). 놀이기구·광장 모양은 지도 모형 `tools/make_wolmi_theme_park.py` 와 같고,
  대관람차·디스코팡팡·바이킹·회전목마·드롭 타워가 움직여요. 둘레는 바다열차 장면과 같은 OSM 자료.

## 월미전망대 걸어 보기 (observatory.glb, observatory-movers.glb)
- 만든 방법: `tools/make_walk_observatory.py` (2026-12-09). 전망대 모양은 지도 모형 `tools/make_wolmi_observatory.py` 의 tower() 와 같아요
  (위가 넓은 유리 원뿔 몸통, 안쪽 나선 계단, 바깥 감아 오르는 계단, 옥상 전망 마당, 초승달 장식 — 사진을 보고 어림한 치수).
- 옥상 망원경 3대(항구·갑문·서해)는 지어낸 자리예요. 둘레는 바다열차 장면과 같은 OSM 자료.

## 인천항 갑문 걸어 보기 (lock.glb, lock-movers.glb)
- 만든 방법: `tools/make_walk_lock.py` (2026-12-09).
- 갑문 문 자리·관제타워 자리: OpenStreetMap way 124095639~124095648 (© OpenStreetMap contributors, ODbL).
- 모양 참고 사진: 위키미디어 공용 'USS Pinckney (DDG 91) … lock gate'(미 해군 사진, 퍼블릭 도메인), '인천항 갑문.jpg'.
  사진을 보고 모양만 따라 그렸고 사진 자체는 넣지 않았어요.
- 기억 조각 글의 사실 확인: 인천시립박물관 누리집, 인천 중구 문화관광 누리집, 신문 기사(문화일보·아주경제), 한국과학기술정보(KoreaScience)
  논문, 위키백과 '인천항 갑문' — 1974년 5월 10일 완공, 5만 t 급·1만 t 급 갑거, 1918년 첫 갑문 4,500 t 급, 큰 조수 간만 차. 문 두께·벽 높이·배 크기·한 바퀴 시간표는 어림값이에요.

## 수도국산달동네박물관 걸어 보기 (daldongne.glb, daldongne-movers.glb)
- 만든 방법: `tools/make_walk_daldongne.py` (2026-12-11). 지하 전시실의 1960~70년대 달동네 골목을 자료를 보고 어림해 꾸민 장면이에요.
  집·가게의 자리와 크기, 사람·물건, 벽 그림(해 질 녘 산동네)과 별 천장은 모두 지어낸 모양이고 실제 전시 배치와 다를 수 있어요.
- 가게 이름(송현상회·대지이발관·연탄가게·은율솜틀집·청산학원 야학당)과 '오늘은 쥐 잡는 날' 표어는 박물관 전시 소개 기사를 따랐어요.
- 기억 조각·수첩 글의 사실 확인: 인천광역시 굿모닝인천(2026, 수도국산 이름 유래·배수지·피란민과 노동자·골목·재개발·연탄장수·솜틀기·야학당·공동수도),
  경향신문(2005, 개관과 전시 가게), 서울신문(2017, 물지게·연탄 체험), SBS(2026, 솜틀집·배수지), 데일리안(2026, 재개관).

## 자유공원 (차이나타운 장면에 이어 붙임, chinatown.glb)
- 만든 방법: `tools/make_walk_chinatown.py` (2026-12-14). 산책길은 OpenStreetMap footway·path(`tools/data/jayu_park_osm.json`, © OpenStreetMap contributors, ODbL),
  한미수교100주년기념탑 광장·경사로·날은 지도 모형 `tools/make_jayu_park.py` 와 같은 코드, 맥아더 장군 동상은 지도 모형(macarthur-statue.glb)을 그대로 세워요.
- [한국관광공사의 인천 도보 여행기](https://korean.visitkorea.or.kr/detail/rem_detail.do?cotid=2ec15022-74d9-4664-943d-0e11b33bf531)와 [인천광역시관광협의회의 황제의 계단 소개](https://www.incheontour.or.kr/place-emperor_stairs)를 참고했어요.
  두 OSM 계단 구간과 자유공원서로, 숲길이 만나는 위치를 기준으로 높이를 보간했어요. 30m 간격의 지형 자료로는 실제 계단 수나 쉼터의 길이를 알 수 없어 걷기에 맞게 정했어요. 계단 문양과 안내판도 게임용으로 그렸어요.
  [아이오아이의 차이나타운 디자인 계단사업 기본 및 실시설계](https://ioidesign0710.tistory.com/entry/차이나타운-디자인-계단사업)와 [인천광역시관광협의회 안내](https://www.incheontour.or.kr/place-emperor_stairs)를 참고했습니다. 붉은 바탕과 금빛 문양, 황좌, 구름과 산수, 장성과 도화원이라는 주제를 게임의 네 구간으로 압축했어요. 그림과 기와 담장의 둥근 정원 창은 직접 디자인했으며 실물의 정확한 도안과 배치는 아닙니다. [선린문 사진](https://www.eslc.go.kr/newsletter/201808/pdf/002.pdf#page=12)을 참고해 계단에서 보이는 정면에 한자 현판을 넣었습니다.
- [인천투어 제물포구락부 외관 사진](https://itour.incheon.go.kr/ssst/ssst/detail.do?cotId=ITD21122909382535100), [서울신문 현장 취재](https://img.seoul.co.kr/news/plan/sentence-travel/2026/09/11/20260911014001), [경인일보의 정면 사진](https://v.daum.net/v/35t6J9nQwf)을 참고해 계단 중간에서 공원 쪽 2층 문으로 이어지게 했습니다.
  지도상 남로와 숲길의 교차점, 게임 건물의 문턱을 높이 기준으로 삼고, 남쪽 사면에서 전망용 높이 보정을 일부 줄였어요. 계단 양 끝의 높이 차 11.6m와 계단참, 난간, 현관 연결로의 세부 위치는 게임용 추정치입니다.
- 자유공원 남쪽 계단은 [인천연구원 공원녹지 정비 연구 77쪽](https://hanzhong.ii.re.kr/storage/report/BB0000032022.pdf#page=77)과 [연합뉴스 자유공원 답사](https://www.yna.co.kr/view/AKR20250312147100542)를 참고했어요.
  OSM의 자유공원남로 계단과 숲길 합류점을 따라 30m 지형 자료를 보간했어요. 계단참과 난간, 이정표는 게임용으로 구성했어요.
- [자유공원 벚꽃길과 돌계단 사진](https://ktourtop10.kr/guide/01_guide.pdf#page=26)과 [공원 답사 사진](https://kimtj57.tistory.com/92)의 녹지 경계와 꽃 색을 참고했습니다. OSM 산책로를 따라 관목과 꽃, 자연석의 위치를 게임용으로 생성했고 길에서 떨어진 비탈의 작은 굴곡은 실측값이 아닙니다.
- [인천연구원 공연시설 조사](https://www.ii.re.kr/storage/report/BB0000025144.pdf#page=104)와 [자유공원 답사 사진](https://kimtj57.tistory.com/92)을 참고했습니다. 광장의 원형 포장, 야외무대와 좌석, 등대 모양 조형물과 꽃수레는 지도에 있는 광장 경계 안에서 위치와 크기를 추정해 만들었습니다. 계단 양쪽 녹지의 윤곽과 화단 식재도 게임용입니다.
- 석정루(팔각정)의 자리와 모양, 제물포구락부의 창·현관 모양, 나무·벤치 자리는 어림이에요.
- 기억 조각 글의 사실 확인: 인천광역시 지명유래(자유공원)·굿모닝인천(2004 자유공원, 2020 제물포구락부, 2026 자유공원), 경기일보(2003, 사바틴 설계·이름 변천·석정루),
  인천 중구 문화관광(제물포구락부 1901년·2층 벽돌), 인천광역시 영문 관광 안내(4월 벚꽃 축제, 1982년 기념탑).
- 모양 참고 사진(모델에 사진을 넣지는 않았어요): 위키미디어 공용 'Former Jemulpo Club 20230430 005.jpg'(Mobius6, CC BY-SA 4.0), '인천 자유공원 석정루.jpg'(잉여빵, CC BY-SA 3.0)

## 차이나타운·자유공원 실제 모습 맞추기 (2026-12-15, w296)
- 모양과 색을 맞출 때 본 사진(모델에 사진을 넣지는 않았어요): 위키미디어 공용의 2023년 4월 30일 사진 묶음 'Chinatown incheon 20230430 …', 'Seonrinmun Gate 20230430 …', 'Jayu Park 20230430 …', 'Border Stairs … 20230430 …' (Mobius6, CC BY-SA 4.0),
  '인천 자유공원 석정루.jpg'·'인천 자유공원 연오정.jpg' 등 위키미디어 공용 사진, 카카오맵 로드뷰(2025년 7월, 거리 구성만 눈으로 확인).
- 다시 만든 것: 제1패루(중화가)·선린문·가로등·관광 안내도·석정루와 연오정 지붕·중앙광장 시계탑과 화강석 기둥·#팔미도 액자 꽃밭은 `tools/chinatown_gates.py`, 나무·철쭉·풀은 `walk-foliage.js`가 그린 잎 무늬예요.
- 하버파크호텔 자리와 층수(15층)는 OpenStreetMap 값을 바탕으로 장면 가장자리에 맞춰 앞으로 조금 당겼어요.
- 현판 네 장(`plaque-*.webp`, 中華街·善鄰門·石汀樓·然吾亭)은 컴퓨터 붓글씨 글꼴로 직접 그린 그림이에요(실제 현판 사진이 아니에요).

## 차이나타운·자유공원 두 번째 손질 (2026-12-16, w297)
- 벽화 그림 네 장(삼국지 세 형제, 초한지 인물 초상 여덟, 팔선, 호수 정원)은 ChatGPT 이미지 생성으로 새로 만들었어요. 실제 벽화를 찍거나 옮겨 그린 것이 아니에요.
  제목 판·용·바닥 용무늬 타일은 코드로 그렸고, 모두 `mural-sam.webp`·`mural-chu.webp`·`mural-big.webp` 세 장에 모아 두었어요.
- 거리 건물과 명소는 `tools/street_front.py`·`tools/chinatown_street.py`·`tools/chinatown_sights.py`, 공원 길과 시설은 `tools/park_sights.py`에서 만들어요.
  모양과 순서는 위키미디어 공용의 2023년 4월 30일 사진 묶음(Mobius6, CC BY-SA 4.0)과 카카오맵 로드뷰를 눈으로 보고 맞췄고, 사진을 모델에 넣지는 않았어요. 치수는 어림이에요.

## 차이나타운·자유공원에서 보이는 바다와 항구 (2026-12-16)
- `harbor.glb`·`harbor-map.webp`는 `tools/make_harbor_view.py`로 만들어요. 사진이나 위성 사진은 쓰지 않았어요.
- 해안선·물·건물 자리·길·숲·인천대교 노선: OpenStreetMap (© OpenStreetMap contributors, ODbL) — `tools/data/harbor_osm.json`
- 땅과 산, 건물 높이: Copernicus GLO-30 DSM — `tools/data/harbor_dsm.npz`
  © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved
- 지도에 건물이 없는 골목의 집, 배, 크레인, 컨테이너, 내항 마당의 차는 자리와 모양이 어림이에요. 5 km 밖의 산과 다리는 보이는 크기를 지키면서 가까이 당겨 놓았어요.

## 답동성당 걸어 보기 (dapdong.glb, dapdong-movers.glb, mural-dapdong.webp) (2026-12-19, w304)
- 만든 방법: `tools/make_walk_dapdong.py` (광장·길·둘레 건물·조형물), `tools/dapdong_cathedral.py` (성당 안팎), `tools/dapdong_glass.py` (색유리 무늬 그림). 모두 코드로 그렸고 AI 그림·사진은 넣지 않았어요.
- 성당 모양: 위키미디어 공용(Wikimedia Commons)의 답동성당 사진들, OpenStreetMap 건물 윤곽, 공개된 실측 도면과 안내 사진을 눈으로 보고 길이·창 수·탑 모양을 쟀어요. 색유리는 실제 창의 그림이 아니라 비슷한 느낌으로 새로 그린 무늬예요.
- 광장·초입(2023년 새 단장)·우현로50번길·우현로 건너편: 카카오맵 하늘 지도와 거리 사진, 인천관광공사·가톨릭평화신문 사진을 눈으로만 보고 자리와 높이를 쟀어요(지도 그림·사진은 넣지 않았고, 설계 도면도 아니에요). 14처 청동 부조, 말씀 돌기둥 글귀, 현수막 글은 어림해 만든 것이고, 가게 이름은 실제 가게가 아니라 지어낸 이름이에요.
- 길·건물 자리: OpenStreetMap (© OpenStreetMap contributors, ODbL), 땅 높이: Copernicus GLO-30 DSM — 차이나타운 장면과 같은 자료(`tools/data/`).
- 먼 풍경은 차이나타운 장면의 `harbor.glb`를 이 장면 좌표로 옮겨 쓰고, 성당 장면 자리의 먼 땅·건물만 빼요(`data/world.js`의 harborAt·harborCut·harborDrop).

## 자유공원에서 홍예문까지 (chinatown.glb 에 이어 붙임) (2026-12-19, w302)
- 만든 방법: `tools/park_hongyemun.py` — 벚꽃길 동쪽 끝에서 송학로를 따라 홍예문 위 다리, 양옆 돌계단, 문 통로, 북쪽 절개지까지. 모두 코드로 그렸고 AI 그림·사진은 넣지 않았어요.
- 문 모양: 위키미디어 공용(Wikimedia Commons)의 사진 `Hongyemoon2026.jpg`, `홍예문3.jpg`, `20160909_홍예문.jpg`, `인천_자유공원_홍예문.jpg`를 보고 어림했어요(줄 맞춰 쌓은 앞면, 쐐기돌, 갓돌과 쇠 난간, 통로 아래 화강석과 붉은 벽돌 천장, 마름모꼴 축대, 볼록 거울, 흰 조형물). 설계 도면은 아니에요.
- 크기와 사실: 높이 13 m · 폭 7 m, 1906년 착공·1908년 준공, 옆벽은 마름모꼴로 다듬은 화강석, 안쪽 윗부분은 붉은 벽돌, 공사 중 큰 바위 때문에 오래 걸림 — [한국민족문화대백과 '홍예문'](https://encykorea.aks.ac.kr/Article/E0076941).
  일본 공병대가 만들고 한국인·중국인 일꾼이 함께 일함, 제물포항과 축현역(동인천역)을 이음, 2002년 인천광역시 문화재 지정 — [디지털 문화유산 위키 '홍예문'](https://dh.aks.ac.kr/~heritage/wiki/index.php/%ED%99%8D%EC%98%88%EB%AC%B8).
  통로 폭 4.5 m(차가 한 대씩), 산마루를 약 9 m 깎음, 문 위가 자유공원과 내동을 잇는 다리, 1960년대 난간에서 인천항·팔미도가 보임 — [서울신문 2012-07-25](https://m.seoul.co.kr/news/plan/road/2012/07/25/20120725021004).
  통로 길이(10 m), 계단 자리, 절개지 벽 높이의 변화, 둘레 집들은 자료가 없어 어림이에요.
- 길 자리(송학로·홍예문로): OpenStreetMap (© OpenStreetMap contributors, ODbL) — `tools/data/jayu_park_osm.json`, 땅 높이는 차이나타운 장면의 먼 풍경 땅(Copernicus GLO-30 DSM)을 따라요. 이 자리의 먼 건물은 `data/world.js`의 harborDrop 으로 빼요.

## 문학산 걸어 보기 (munhaksan.glb, munhaksan-movers.glb, 2026-12-23, w315)
- 만든 방법: `tools/make_walk_munhaksan.py`. 산허리 쉼터 → 콘크리트 산길·나무 계단 → 문학산성 성벽 → 꼭대기 마당(표지석·큰 글자·전망 데크·둥근 나무 쉼터·문학산역사관·봉수대·우물).
- 모양은 문학산 꼭대기와 문학산성 사진을 눈으로만 보고 맞췄어요(사진은 넣지 않았어요). 길이·거리·나무 자리는 어림이고, 산은 실제(자료에 따라 213 m 또는 217 m)보다 낮게 줄였어요.
- 봉수대는 지금 남아 있지 않아 어림으로 되살렸고, 우물(비류정)은 《동사강목》에 적힌 이야기를 떠올리며 만든 상상 모습이에요. 내려다보이는 문학경기장은 보이게 가까이 당겨 놓았어요.

## 월미도 네 장면의 둘레 다시 짓기 (seatrain·observatory·themepark·lock, 2026-12-23, w315)
- 건물: OpenStreetMap 건물 자리 가운데 네모난 것은 상자 자료로 옮기고, 창·셔터·간판·지붕은 `city-facade.js` 가 그려요(`tools/wolmi_env.py`).
- 자료에 건물이 없는 중구 시내·공장 지대·연안부두와 부두 마당은 어림으로 채웠어요(집·상가·아파트·창고·컨테이너). 실제 건물 하나하나와는 달라요.
- 갑문 둘레의 수출 자동차 야적장은 신문에 실린 갑문 항공 사진을 눈으로 보고 느낌만 맞췄어요. 자리와 대수는 어림이에요.
- 국립인천해양박물관 자리: OpenStreetMap way 1185563286. 물결처럼 겹친 흰 지붕과 유리는 사진을 보고 큰 짜임만 어림했어요.
- 갑문 관제탑(위로 넓어지는 흰 몸통, 'PORT OF INCHEON' 파란 띠)과 '1974' 조형물은 사진을 눈으로 보고 맞췄고, 벽 그림·닻·프로펠러·전망 데크·홍보관 자리는 지어낸 것이에요.
- 월미전망대 마당의 안내판·표지석·꽃밭·자판기는 지어낸 것이에요. 가운데 기둥(금속 판과 검은 유리 띠)은 사진을 보고 고쳤어요.

## 캠프마켓 꾸미기 (campmarket.glb, 2026-12-23, w315)
- 정문 광장의 화단·바닥 무늬·쉼터, 먹거리 트럭과 파라솔, 돗자리, 놀이터, 들꽃 길은 공원답게 채워 넣은 상상이에요. 실제 캠프마켓에 있는 시설이 아니에요.

## 송도 센트럴파크 둘레 도시 (centralpark-city.glb, 2026-12-23, w316)
- 만든 방법: `FOLIAGE=1 python tools/make_central_park.py <파일>` 이 함께 만드는 둘레 도시 모형이에요. 건물·길 자리는 지도 모형과 같은 OpenStreetMap 자료(© OpenStreetMap contributors, ODbL)이고, 가로수와 단지 안 나무는 잎이 달린 나무로 바꿔 심었어요(빈 자리의 나무는 어림).

## 먼 풍경(2026-12-23)
- 문학산 꼭대기에서 보이는 송도의 높은 건물들·인천대교·섬, 월미도 네 장면에서 보이는 영종도·물치도·인천대교는 방향만 실제에 맞추고, 화면에서 보이도록 거리를 당겨 놓은 어림 모형이에요. 문학경기장도 같은 까닭으로 당겨 놓았어요.
- 캠프마켓의 먹거리 트럭·놀이터·파라솔, 갑문 마당의 화단·전망 데크는 꾸며 넣은 상상 요소예요.

## 지도 모형을 걸어보기와 같은 설계로 (2026-12-23, w317)
- 답동성당·캠프마켓·인천항 갑문·문학산·홍예문·제물포구락부·소래포구·광성보·차이나타운 패루의 지도 모형(`assets/<id>/<id>-map.glb`)은 `tools/make_map_from_walk.py` 로 만들어요. 답동성당은 본체 코드를 그대로 부르고, 나머지는 걸어보기 장면에서 그 자리만 오려 왔어요(사람은 빼고, 둘레 언덕은 지도 높이로 내려앉혔어요).
- 소래포구는 물가 선과 두 철교의 실제 자리를 지키고, 어시장·역사관·꼬마기차만 걸어보기의 것을 놓았어요. 역사관 자리는 어림이에요.
- 전에 쓰던 AI(Tripo) 모형 파일은 저장소에 남아 있지만 지도에서는 쓰지 않아요.

