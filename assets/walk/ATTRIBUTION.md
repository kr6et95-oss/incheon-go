# 걸어 보기 장면 (assets/walk)

모두 tools/make_walk_*.py 로 코드로 만든 어림 모형입니다(AI 생성 아님). 치수·배치·가게 모양은 실제와 다를 수 있습니다.

## 차이나타운·개항장 (chinatown.glb, chinatown-movers.glb)
- 길·건물 자리·자유공원 경계: OpenStreetMap (© OpenStreetMap contributors, ODbL)
  — tools/prep_chinatown_data.py 가 tools/data/chinatown_osm.json 으로 정리합니다.
- 땅 높이: SRTM 30m 높이 자료(NASA, 공개)를 부드럽게 다듬어 인천역 앞을 0 m 로 맞췄습니다.
- 지도에 건물이 비어 있는 길가는 상가를 지어 채웠고, 랜드마크(패루·공화춘·짜장면박물관·경계계단·공자상·
  근대건축전시관·개항박물관·대불호텔)는 사진을 보고 모양을 맞췄습니다.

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
