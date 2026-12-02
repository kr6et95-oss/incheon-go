# 부평역사박물관 3D 모델

- 파일: `bupyeong-museum.glb` (약 2.8 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-02)
- 원본 사진: "부평역사박물관.jpg", 올린이 Narubaru7, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:부평역사박물관.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution 4.0 (CC BY 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이며, 원작자 표시(Narubaru7, CC BY 4.0)를 유지합니다.

## 변경 내역

- 하늘과 주변 건물이 모델에 붙어 나오지 않도록, 사진에서 대상만 남기고 배경을 흰색으로 지운 뒤 넣었습니다.
- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 모델이 실제 건물(약 62×21m)보다 짧고 네모나게 나왔습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.
