# 인천개항박물관(옛 일본 제1은행 인천지점) 3D 모델

- 파일: `open-port-museum-map.glb` (2026-12-23부터 지도에 쓰는 모형. 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_port_map.py` (AI 생성 아님). 걸어보기 장면의 개항장 거리와 같은 코드 `tools/chinatown_port.py` 의 museum() 을 불러 써요.
- 바닥 모양·방향: OpenStreetMap way 469382592 (앞 16.0 m × 깊이 12 m) © OpenStreetMap contributors, ODbL
- 생김새는 인천투어(인천광역시)와 한국박물관협회 누리집의 정면·모서리 사진을 보고 어림했어요. 사진은 모양을 보는 데만 썼고 모델에 넣지 않았습니다.
  창 여섯 개, 가운데 현관채의 무지개문과 주황빛 나무 문짝, 구멍 뚫린 난간벽, 가운데 큰 돔과 양옆 작은 돔. 뒷면·옆면 창과 높이는 어림값이에요.

## 예전 모형 (`open-port-museum.glb`, 지금은 쓰지 않아요)

- 파일: `open-port-museum.glb` (약 2.8 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Incheon 1Bank.jpg", 올린이 Boubloub, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Incheon_1Bank.jpg
  - 라이선스(위키미디어 표기): CC0 1.0 (퍼블릭 도메인 기증)

## 변경 내역

- 하늘과 나무가 모델에 붙어 나오지 않도록, 사진에서 대상만 남기고 배경을 흰색으로 지운 뒤 넣었습니다.
- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- 2026-12-08 정리: 건물 둘레 바닥에 남아 검고 흰 얼룩으로 보이던 바닥 조각을 지웠어요. 건물 모양은 그대로예요(`tools/clean_tripo.py`).
