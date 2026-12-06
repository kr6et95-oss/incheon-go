# 인천개항박물관(옛 일본 제1은행 인천지점) 3D 모델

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
