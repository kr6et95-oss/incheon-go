# 무의도 해상관광탐방로 3D 모델

- 파일: `muuido-walkway.glb` (약 0.65 MB, 삼각형 약 4.2만 개, 200 m 칸 9 조각, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_muuido_walkway.py` 로 코드로 만들었습니다 (AI 생성 아님, 2026-12-13).
  - 실행: `python tools/make_muuido_walkway.py assets/muuido-walkway/muuido-walkway.glb`
- 좌표는 실제 미터(x = 동쪽, z = 남쪽)이고 원점은 `data/world.js` 의 `center` [126.40813, 37.37939] (데크 전체 길이의 한가운데) 입니다.
- 들어 있는 것: OSM 선을 그대로 따른 약 976 m 나무 데크(회갈색 널, 둥근 회색 단주, 갈색 나무 기둥·손잡이와 은회색 철망 난간,
  주황 구명환, 바다 쪽 쉼터 네 곳), 데크와 절벽 사이 너럭바위 턱과 갯바위, 주황·적갈색 바위 절벽과 그 위 소나무 숲,
  사자바위·자매바위·망부석·두꺼비바위·총석정(육각 기둥 바위)·해식동굴·부처바위(자리는 안내 순서로 어림),
  북쪽 하나개해변 끝 모래와 파란 철골 망루, 기둥 위 원두막 세 채, 데크 옆 갯바위 무더기.
  바다 물은 지도에 맡기고 넣지 않았습니다.

## 참고한 자료

- 길·해안선·해변: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
  (way 1298669946, 1298669945, 1298669942, 1298669941, 1298669947, 22785996(해안선), 568437403(하나개해변), 1055955317) — `tools/ref/muuido-walkway-osm.json`
- 생김새는 아래 자료를 눈으로만 참고했습니다. 사진 자체는 모델에도 저장소에도 넣지 않았습니다.
  - 위키미디어 공용 "Muuido Banner.jpg" — flickr traveloriented, CC BY-SA 2.0 (파란 철골 탑, 데크 난간, 주황 바위)
  - 위키미디어 공용 "Cabana at Hanagae Beach, Muuido.jpg" — Ken Eckert, CC BY-SA 4.0 (원두막)
  - 한국관광공사 대한민국 구석구석 무의도 해상관광탐방로 소개(바위 이름과 순서, 데크 모습)
  - 위성 사진(Esri World Imagery) — 데크 선·쉼터·절벽과 너럭바위 색만 눈으로 확인

데크 폭(2.4 m)·높이(물 위 약 3.2 m)·기둥 간격(약 7 m)·절벽 높이와 이름난 바위 자리는 공식 수치가 없어 어림값입니다.
