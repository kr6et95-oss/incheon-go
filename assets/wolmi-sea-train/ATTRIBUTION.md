# 월미바다열차 3D 모델

- 파일: `wolmi-sea-train.glb` (약 1.7 MB, 삼각형 약 18만 개, 텍스처 없음: 꼭짓점 색 + 구운 그늘, 200 m 칸으로 나눠 저장)
- 만든 방법: `tools/make_wolmi_sea_train.py` 로 코드로 만들었습니다 (**AI 생성 아님**, 2026-12-07).
  - 실행: `python tools/make_wolmi_sea_train.py assets/wolmi-sea-train/wolmi-sea-train.glb` (약 2분)
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 `data/world.js` 의 `center` [126.6061084, 37.4763533] (월미공원역)입니다.
  섬 전체를 도는 넓은 모델이라 `model.extentM`(1100 m)을 줘서 가운데가 화면 밖이어도 그려요.
- 들어 있는 것: 6.1 km 고가 철길(파란 상자 보, 회색 바닥판·대피 통로, 레일 세 줄, 양쪽 난간), 크림색 둥근 기둥(약 30 m 마다,
  가는 길·오는 길이 나란한 곳은 넓은 가로보 한 기둥), 역 네 곳(월미바다역: 베이지 판 건물 + 유리 탑, 월미공원역: 두 줄 승강장 + 옥상 정원,
  월미문화의거리역: 바다 쪽 전망 데크, 박물관역: 갈색 역사 + 소월미도 등대 모형), 두 칸 열차 다섯 편성.
- 치수: 열차 15.3 m × 2.39 m × 3.54 m (인천교통공사 시설 안내). 철길 높이 7~18 m 는 보도 내용이고, 구간별 높이와 역 건물 모양은 어림입니다.

## 참고한 자료

- 철길 선과 역 자리: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
  - 철길 way 513111177 (railway=monorail), 월미바다역 way 555922673, 역 node 7868287706·7868287707·9528946050
  - 내려받은 자료: `tools/ref/wolmi-osm.json`
- 생김새: 아래 위키미디어 공용 사진을 보고 어림했습니다. **사진은 모양을 보는 데만 썼고 모델이나 이 저장소에 넣지 않았습니다.**
  - "Wolmi Sea Train Car.jpg" (CC BY-SA 4.0) — 열차 색·창·문, 파란 보와 난간
  - "Wolmi Sea Train.jpg" (공공누리 제1유형) — 굽은 철길과 박물관역
  - "월미바다역 Wolmibada Station.jpg" (CC BY-SA 4.0) — 월미바다역 건물
  - "Walmido promenade.jpg" (CC BY-SA 4.0), "Wolmi Eunha Rail 1.jpg" (CC BY-SA 3.0) — 기둥과 보
- 사실 확인: 인천교통공사 월미바다열차 시설 안내(https://www.ictr.or.kr/main/wst/facility.jsp), 위키백과 '월미바다열차'
