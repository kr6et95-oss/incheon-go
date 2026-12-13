# 한국이민사박물관 3D 모델

- 파일: `emigration-museum.glb` (약 580 KB, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_emigration_museum.py` 로 코드로 만들었습니다 (AI 생성 아님, 2026-12-13).
  - 실행: `python tools/make_emigration_museum.py assets/emigration-museum/emigration-museum.glb`
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 OSM 건물 윤곽 가운데 [126.600236, 37.470162] 입니다.
- 들어 있는 것: 지름 약 34 m 원통 전시동(짙은 회색 금속 판, 가로 줄눈, 흰 세로 날개, 평지붕의 천창·안테나·높은 초록 지붕 덩어리),
  지붕선보다 높은 녹슨 주황 판 기둥, 곡면 흰 차양과 흰 원기둥, 유리문과 문 위 회색 간판(글자 없이),
  화강석 계단 10단과 스테인리스 난간, 낮은 돌 이름 담(글자 없이), 연회색 블록 광장, 손질한 소나무·잔디 둔덕·바위,
  뒤 오른쪽 3층 유리 커튼월 사무동과 깃대 넷, 서쪽 초승달 모양 낮은 동, 남동쪽 낮은 전시관과 둥근 화단,
  월미산 기슭 비탈과 숲.

## 참고한 자료

- 건물 바닥 모양, 주차장, 길: © OpenStreetMap contributors, ODbL
  (way 733386323, 1312257382 등) — https://www.openstreetmap.org/copyright
- 드럼 크기, 지붕 덩어리·천창, 초승달 동, 전시관·둥근 화단 자리: Esri World Imagery 위성 사진을 보고 어림했습니다 (모델에 넣지 않음).
- 생김새(곡면 벽과 줄눈, 흰 날개, 주황 판 기둥, 차양, 계단, 이름 담, 소나무): 아래 사진을 보고 어림했습니다.
  사진은 모양을 보는 데만 썼고 모델에 넣지 않았습니다.
  - 위키미디어 공용 "Museum of Korea Emigration History in 2016.JPG" — Garam, 저작자 표시
    — https://commons.wikimedia.org/wiki/File:Museum_of_Korea_Emigration_History_in_2016.JPG
  - 위키미디어 공용 "한국이민사박물관.jpg", "한국이민사박물관 사진.jpg" — 인천 중구청, 공공누리 제1유형
    — https://commons.wikimedia.org/wiki/File:%ED%95%9C%EA%B5%AD%EC%9D%B4%EB%AF%BC%EC%82%AC%EB%B0%95%EB%AC%BC%EA%B4%80.jpg

치수와 높이, 나무 자리는 사진과 위성 사진을 보고 잡은 어림값이라 실제와 조금 다를 수 있습니다.
