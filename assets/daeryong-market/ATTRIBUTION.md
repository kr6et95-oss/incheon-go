# 교동도 대룡시장 3D 모델

- 파일: `daeryong-market.glb` (약 0.65 MB, 삼각형 약 4.7만 개, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_daeryong_market.py` 로 코드로 만들었습니다 (AI 생성 아님, 2026-12-13).
  - 실행: `python tools/make_daeryong_market.py assets/daeryong-market/daeryong-market.glb`
- 좌표는 실제 미터(x = 동쪽, z = 남쪽)이고 원점은 `data/world.js` 의 `center` [126.28021, 37.78200] (시장 가운데 골목 한가운데) 입니다.
- 들어 있는 것: ㄱ자 시장 골목(교동남로 들머리 골목 + 남북 가운데 골목 + 남쪽 길)을 따라 늘어선 1~2층 가게 집들
  (주황·빨강 골함석, 파란 슬레이트 지붕, 크림·연노랑·연두 벽과 붉은 벽돌 벽, 미닫이 유리문, 줄무늬 차양, 글자 없는 간판),
  주황 테두리 박공 가게, 들머리의 회색 3층 모퉁이 건물(초록 간판판)과 초록 철문, 남쪽 모퉁이 식당과 바깥 철계단,
  무지개 파라솔, 소쿠리·밀짚모자 좌판, 꽃 상자, 옛 자전거, 작은 트럭, 콘크리트 전봇대와 늘어진 전깃줄, 회색 블록 포장.
  간판은 글자 없이 색 판으로만 나타냈습니다. 바다·먼 산은 넣지 않았습니다.

## 참고한 자료

- 골목·길 선: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
  (way 746513159, 746513176, 746513160, 749329393(교동남로), node 9719775717) — `tools/ref/daeryong-market-osm.json`
  OSM 에 건물 바닥 모양이 없어 가게 자리·크기는 사진과 위성 사진을 보고 어림했습니다.
- 생김새는 아래 사진을 눈으로만 참고했습니다. 사진 자체는 모델에도 저장소에도 넣지 않았습니다.
  - 위키미디어 공용 "South-Korea, Gyodong Island, Daeryong-ri (10), market.jpg", "(7), street market.jpg",
    "(6), centre.jpg", "(3), centre.jpg" — Vincent van Zeijst, CC BY-SA 4.0
  - 위성 사진(Esri World Imagery) — 지붕 배치·색만 눈으로 확인

치수·층수·색은 사진을 보고 잡은 어림값이라 실제와 조금 다를 수 있습니다.
