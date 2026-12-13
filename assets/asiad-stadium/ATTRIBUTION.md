# 인천아시아드주경기장 3D 모델

- 파일: `asiad-stadium.glb` (약 0.43 MB, 삼각형 약 3만 3천 개, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_asiad_stadium.py` 로 코드로 만들었습니다 (**AI 생성 아님**, 2026-12-13).
  - 실행: `python tools/make_asiad_stadium.py assets/asiad-stadium/asiad-stadium.glb`
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 경기장 바닥 가운데 [126.666604, 37.547668] 입니다.
  실제 지도 방향 그대로라 게임에서 돌리거나 크기를 바꾸지 않습니다(`fit: "none"`).
- 들어 있는 것: 쉼표 모양 흰 지붕 두 장(서쪽: 남쪽으로 뻗는 꼬리, 동쪽: 북쪽으로 뻗는 꼬리)과 지붕 안쪽 흰 철골 격자,
  동쪽 지붕 위 마스트, 흰 원형 강관 기둥 다발, 서측 2단 영구 관중석(차콜 좌석, 분홍·보라 띠, 흰 막 바깥벽),
  파란 400 m 8레인 트랙과 천연잔디 축구장, 동쪽 잔디 언덕(대회 뒤 임시 관중석을 철거한 지금 모습),
  경기장 둘레 판(관중석 바깥 40 m·지붕 둘레 24 m: 광장·잔디밭·서비스 도로·보행 데크·가로수·가로등).
  먼 주차장·도로는 게임 지도에 맡기고, 판 가장자리 7 m 는 지도 바탕색으로 스며들게 했습니다.

## 참고한 자료

- 지붕·관중석·경기장 바닥·주변 모양과 자리: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
  - 경기장 relation 8810136 (building=stadium), 지붕 way 543212485(서)·543212487(동), 안쪽 개구부 way 633535370,
    경기장 바닥 way 543015055, 바깥 윤곽 way 543212482
  - 주차장 way 543014473·543013603·543014474, 잔디 way 543015061·543018681·543014472·543018689·543018690,
    보행 데크 way 543015053, 보행 광장(highway=pedestrian)·서비스 도로·보도 여러 개
  - 받은 자료: `tools/ref/asiad-stadium-osm.json` (Overpass API, 2026-12-13)
- 생김새(지붕 모양·기둥·좌석 색·트랙 색): 아래 위키미디어 공용 사진을 보고 어림했습니다.
  **사진은 모양을 보는 데만 썼고 모델이나 이 저장소에 넣지 않았습니다.**
  - "Incheon Asiad Main Stadium.jpg" (Republic of Korea, CC BY 2.0) — https://commons.wikimedia.org/wiki/File:Incheon_Asiad_Main_Stadium.jpg
  - "Incheon Asiad Main Stadium 2014.jpg" (Korea.net, CC BY-SA 2.0) — https://commons.wikimedia.org/wiki/File:Incheon_Asiad_Main_Stadium_2014.jpg
  - "Incheon Asiad Stadium.jpg" (Jeon Han, CC BY-SA 2.0) — https://commons.wikimedia.org/wiki/File:Incheon_Asiad_Stadium.jpg
  - "Incheon AsianGames Closing Ceremony 42 (15437523435).jpg" (Jeon Han / Korea.net, CC BY-SA 2.0)
    — https://commons.wikimedia.org/wiki/File:Incheon_AsianGames_Closing_Ceremony_42_(15437523435).jpg
  - "Incheon AsianGames Closing Ceremony 01.jpg" (Korea.net) — 트랙이 파란색인 것을 확인
    — https://commons.wikimedia.org/wiki/File:Incheon_AsianGames_Closing_Ceremony_01.jpg
- 높이: OSM 태그 height=35 m 는 공식 확인이 안 된 값이라, 사진 비율로 위층 맨 뒤 약 30 m, 지붕 마루 약 37 m,
  꼬리 끝 약 7 m 로 잡았습니다.

치수·줄 수·기둥 개수는 사진과 지도를 보고 잡은 어림값이라 실제와 조금 다를 수 있습니다.
지금(대회 뒤) 동쪽 모습을 보여 주는 공개 사진은 찾지 못해, 잔디 언덕은 설명 자료(임시 관중석 철거 후 공원)를 보고 꾸몄습니다.
