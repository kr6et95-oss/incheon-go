# 인천아트플랫폼 3D 모델

- 파일: `art-platform.glb` (약 650 KB, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_art_platform.py` 로 코드로 만들었습니다 (AI 생성 아님, 2026-12-13).
  - 실행: `python tools/make_art_platform.py assets/art-platform/art-platform.glb`
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 `data/world.js` 의 `center` [126.619999, 37.472922] 입니다.
- 들어 있는 것: 큰길을 사이에 둔 붉은 벽돌 창고·건물 15채 —
  C동 공연장(연회색 금속 박공지붕, 노란 2짝 철문, 회색 철골 2층 데크와 계단, 목재 데크 마당),
  B동 전시장(쌍박공), A동(일식 기와 우진각 지붕)과 회색 신관, 유리 홀,
  D동(1888 옛 일본우선 사무소: 노르스름한 타일 벽, 붉은 시멘트 기와, 돌 기단·돌계단, 박공 현관, 2중 오르내리창),
  4층·3층 레지던시 신관, E·F·G동 창고, 유리 라운지, H동(2층 점포 주택, 흰 난간 발코니),
  큰길 위 철골 구름다리, 인조잔디 띠와 은행나무 줄, 주황 배너 기둥, 가로등, 화분, 벤치, 볼라드, 북서 입구 시계탑.
  간판·배너·시계판에 글자는 넣지 않았습니다. 옆의 15층 하버파크호텔은 넣지 않았습니다.

## 참고한 자료

- 단지 경계와 건물 바닥 모양: © OpenStreetMap contributors, ODbL
  (단지 경계 way 469324512, 건물 way 472877367 ~ 472877379, 큰길 way 936373157) — https://www.openstreetmap.org/copyright
  받은 자료는 `tools/ref/art-platform-osm.json` 에 있습니다.
- 생김새(벽돌 색, 지붕, 철문, 데크, 구름다리, 나무와 배너): 아래 사진을 보고 어림했습니다.
  사진은 모양을 보는 데만 썼고 모델에 넣지 않았습니다.
  - 위키미디어 공용 "인천아트플랫폼 중앙길 Incheon Art Platform, Central way.jpg" (이강철, CC BY-SA 3.0)
  - 위키미디어 공용 "인천아트플랫폼 남동입구 Incheon Art Platform, SE Entrance 20191124.jpg" (이강철, CC BY-SA 4.0)
  - 위키미디어 공용 "Incheon Art Flatform 191124001.jpg", "Incheon Art Flatform 191124002.jpg" (Jjw, CC BY-SA 4.0)
  - 위키미디어 공용 "인천아트플랫폼 북서입구 Incheon Art Platform, NW Entrance.jpg" (이강철, CC BY-SA 3.0)
  - 인천아트플랫폼 공식 누리집 공간 소개의 동별 사진과 배치 그림 — https://inartplatform.kr/intro/space

동 이름(A~H)과 OSM 건물의 짝, 높이(사진 속 문·사람으로 어림), 창 수, 나무 자리는 어림값이라 실제와 조금 다를 수 있습니다.
