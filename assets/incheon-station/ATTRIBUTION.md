# 인천역 3D 모델

- 파일: `incheon-station.glb` (약 0.52 MB, 삼각형 약 6만 6천 개, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_incheon_station.py` 로 코드로 만들었습니다 (**AI 생성 아님**, 2026-12-07).
  - 실행: `python tools/make_incheon_station.py assets/incheon-station/incheon-station.glb`
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 `data/world.js` 의 `center` [126.61698, 37.47586] 입니다.
  실제 지도 방향 그대로라 게임에서 돌리거나 크기를 바꾸지 않습니다(`fit: "none"`).
- 들어 있는 것: 1960년 역 건물(가운데 2층 본관, 북쪽 1층 날개, 남쪽 2층 부속 건물과 1층 날개),
  2층 창틀 띠(창 3개씩 8묶음), 1층 출입구·편의점·차양, 지붕 위 '인천역 / Incheon Station 仁川驛' 간판,
  역 앞 광장('한국철도 탄생역' 돌 기관차 조형물, 파란 안내선, 버스 정류장, 볼라드, 나무, 가로등, 화단),
  역 뒤 승강장 지붕·승강장 안전문·막다른 선로와 차막이·1호선 전동차 두 칸·전차선 기둥(짧게만).

## 참고한 자료

- 건물 바닥 모양과 승강장·선로·주변 도로 자리: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
  - 역 건물 way 231020897 (게임 지도 OpenFreeMap 의 묶음 건물 id 139913230)
  - 승강장 way 231020827·625094674·625094675, 선로 way 317148743·317148745, 차막이 node 2394400539·2394400540,
    옆 수인선 출입구 건물 way 1161626606, 도로 way 1370250980·1215801177
- 생김새(벽 색, 창 배치, 차양, 간판, 기관차 조형물, 승강장 지붕): 아래 위키미디어 공용 사진을 보고 어림했습니다.
  **사진은 모양을 보는 데만 썼고 모델이나 이 저장소에 넣지 않았습니다.**
  - "Incheon Station 20230430 008~014.jpg" (Mobius6, CC BY-SA 4.0)
    예: https://commons.wikimedia.org/wiki/File:Incheon_Station_20230430_013.jpg
  - "인천역 Incheon Station 20191123.jpg" (CC BY-SA 4.0)
    https://commons.wikimedia.org/wiki/File:%EC%9D%B8%EC%B2%9C%EC%97%AD_Incheon_Station_20191123.jpg
  - "인천역 두단식 승강장 Incheon Station bay platform.jpg" (CC BY-SA 4.0)
    https://commons.wikimedia.org/wiki/File:%EC%9D%B8%EC%B2%9C%EC%97%AD_%EB%91%90%EB%8B%A8%EC%8B%9D_%EC%8A%B9%EA%B0%95%EC%9E%A5_Incheon_Station_bay_platform.jpg
  - "Q497898 Incheon B01.jpg" (CC BY-SA 3.0) — https://commons.wikimedia.org/wiki/File:Q497898_Incheon_B01.jpg
  - "Korail Gyeongin Line Incheon Station.jpg" (2009, CC BY 3.0) — https://commons.wikimedia.org/wiki/File:Korail_Gyeongin_Line_Incheon_Station.jpg
  - "IncheonStn.jpeg" (2016, CC BY-SA 3.0) — https://commons.wikimedia.org/wiki/File:IncheonStn.jpeg
  - "20260708 1호선 인천역 승강장.jpg" (CC0)
    https://commons.wikimedia.org/wiki/File:20260708_1%ED%98%B8%EC%84%A0_%EC%9D%B8%EC%B2%9C%EC%97%AD_%EC%8A%B9%EA%B0%95%EC%9E%A5.jpg
- 광장 경계·조형물 자리: Esri World Imagery 위성 사진을 겹쳐 보고 어림했습니다(모델에 넣지 않음).
- 높이: 사진 속 문 높이(약 2.3 m)로 재서 본관 처마 끝 7.8 m, 간판 꼭대기 약 11.8 m 로 잡았습니다.

치수와 창 개수·배치는 사진을 보고 잡은 어림값이라 실제와 조금 다를 수 있습니다.

## 예전 모델

2026-12-02 ~ 12-07 에는 위키미디어 공용 사진 "Incheon Station 20230430 013.jpg"(Mobius6, CC BY-SA 4.0) 한 장으로
Tripo 에서 만든 AI 모델(약 2.6 MB)을 썼습니다. 사진이 한 방향뿐이라 옆·뒷면을 AI 가 추정했고 지붕 위 간판도 빠져 있어서
코드 모델로 바꿨습니다. 지금 모델은 그 AI 모델이나 사진을 바탕으로 만든 것이 아닙니다.
