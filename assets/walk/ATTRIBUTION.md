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
