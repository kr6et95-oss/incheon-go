# 대불호텔 전시관 · 생활사 전시관 3D 모델

- 파일: `daebul-hotel-map.glb` (2026-12-23부터 지도에 쓰는 모형. 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_port_map.py` (AI 생성 아님). 걸어보기 장면과 같은 코드 `tools/chinatown_port.py` 의 hotel() 을 불러 쓰고, 호텔 몸채는 아래 `make_daebul_hotel.py` 의 것이에요.
- 자리: 구글 지도의 장소 표시 [126.619891, 37.473663] (신포로23번길 101, 제물량로232번길 모퉁이)를 보고, 길에 맞춰 [126.619879, 37.473648] 에 세웠어요.
  예전 자리였던 OSM way 469382592 는 이름이 없는 'museum' 윤곽인데, 표시 위치와 크기를 견주어 보니 옆 건물인 인천개항박물관(신포로23번길 89)이었습니다.
- 생활사 전시관(검은 쇠틀, 벽돌 벽, 옛 사진 판)은 제물포문화재단·인천투어 사진을 보고 어림했어요. 사진 판의 그림은 진짜 사진이 아니라 색 면이에요. 사진은 모델에 넣지 않았습니다.

## 예전 모형 (`daebul-hotel.glb`, 지금은 쓰지 않아요)

- 파일: `daebul-hotel.glb` (약 445 KB, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_daebul_hotel.py` 로 코드로 만들었습니다 (AI 생성 아님, 2026-12-13).
  - 실행: `python tools/make_daebul_hotel.py assets/daebul-hotel/daebul-hotel.glb`
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 건물 가운데 [126.620574, 37.473273] 입니다.
- 들어 있는 것: 붉은 벽돌 3층 몸채(정면 12.0 m × 깊이 16.1 m, 정면 북동), 회색 받침돌·돌띠·처마 돌림띠와 덴틸,
  흰 루버 덧문 창(3층 다섯, 2층 넷), 2층 가운데 반원 채광창 아치 문과 회색 붙임기둥·삼각 박공(글자 없이),
  1층 흰 베란다(기둥 여섯)와 2층 발코니 흰 난간, 오른쪽으로 비킨 아치 유리문, 낮은 모임지붕(짙은 회색 기와)과
  옥상 마당 흰 난간·작은 회색 옥탑·벽돌 굴뚝·작은 장식 끝, 왼쪽에 붙은 검은(짙은 회색) 2층 이웃 건물, 오른쪽 회색 포장 공터(안내판·쉼터),
  앞 보행 거리(둥근 화분, 쌍등 가로등).

## 참고한 자료

- 건물 바닥 모양·방향, 이웃 건물, 길: © OpenStreetMap contributors, ODbL
  (way 469382592, 1555992697, 234905638) — https://www.openstreetmap.org/copyright
  - OSM 윤곽은 북동쪽 변이 16.1 m 이지만, 사진(정면 5칸·옆면 창 여섯, 문을 잣대로 정면 약 12 m)에 맞춰
    윤곽을 가운데 기준으로 90° 돌려 정면 12.0 m, 깊이 16.1 m 로 놓았습니다.
- 생김새(벽돌 색, 창·덧문, 베란다, 지붕, 이웃 건물, 거리): 아래 사진을 보고 어림했습니다.
  사진은 모양을 보는 데만 썼고 모델에 넣지 않았습니다.
  - 위키미디어 공용 "Daebul Hotel Exhibition Hall 20230430 001.jpg", "… 003.jpg" — Mobius6, CC BY-SA 4.0
    — https://commons.wikimedia.org/wiki/File:Daebul_Hotel_Exhibition_Hall_20230430_001.jpg
    — https://commons.wikimedia.org/wiki/File:Daebul_Hotel_Exhibition_Hall_20230430_003.jpg
  - 위키미디어 공용 "KakaoTalk 20190617 012231082.jpg" — 쟝천, CC BY-SA 4.0
    — https://commons.wikimedia.org/wiki/File:KakaoTalk_20190617_012231082.jpg

치수와 창 수, 높이는 사진을 보고 잡은 어림값이라 실제와 조금 다를 수 있습니다.
