# 자유공원 한미수교100주년기념탑 3D 모델

- 파일: `jayu-park.glb` — 코드로 만든 모델 (AI 생성 아님, 2026-12-13)
- 만든 도구: `tools/make_jayu_park.py` (`python tools/make_jayu_park.py assets/jayu-park/jayu-park.glb`)
- 담긴 것: 동·서 두 무리로 마주 보며 기울어 끝이 하늘의 한 점(약 21 m)에 모이는 삼각 날 8개(짙은 녹흑색 면 + 밝은 줄눈 격자,
  바랜 청록 녹빛 바깥 면, 청록 모서리 띠), 낮게 꺼진 네모 광장(정사각 타일), 둘레 타일 담과 글자 없는 검은 명판,
  가운데 받침 위 청동 고리 조각, 남동쪽 경사로와 옹벽, 계단, 두 갈래 등, 둘레 숲·진달래·산책길·의자.
  맥아더 장군 동상은 게임에 따로 있어서 넣지 않음.

## 참고한 자료 (모양만 참고, 사진은 파일에 넣지 않음)

- 자리: OpenStreetMap node 928023010 '한미수교백주년기념탑', 광장 way 1541064683, 경사로 way 1541064693,
  길·계단 way 1541064703·1541064690·1541064691·1541064692 (© OpenStreetMap contributors, ODbL) — `tools/ref/jayu-park-osm.json`
- "Jayu Park 20230430 007.jpg" ~ "Jayu Park 20230430 016.jpg", Mobius6, Wikimedia Commons, CC BY-SA 4.0
- "인천 자유공원 한미수교백주년기념탑.jpg", 잉여빵, Wikimedia Commons, CC BY-SA 3.0
- 크기: 동서 약 30 m(항공사진 판단), 높이는 공식 수치가 없어 사진 속 둘레 나무와 견주어 약 21 m로 어림

- `jayu-park-map.glb` (지금 지도에 쓰는 모형, 2026-12-23): 차이나타운·자유공원 걸어보기 장면(`tools/make_walk_chinatown.py`)에서 기념탑·둥근 광장·꽃밭 언저리를 `tools/make_map_from_walk.py` 로 오려 온 것이에요. 언덕 높이는 0.4 배로 낮췄어요.
