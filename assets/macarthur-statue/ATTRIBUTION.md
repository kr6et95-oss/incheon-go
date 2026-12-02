# 맥아더 장군 동상 3D 모델

- 파일: `macarthur-statue.glb` (약 1.9 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Statue of Douglas MacArthur.jpg", 올린이 Zhou Guanhuai, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Statue_of_Douglas_MacArthur.jpg
  - 라이선스(위키미디어 표기): CC0 1.0 (퍼블릭 도메인 기증)

## 변경 내역

- 하늘과 나무가 모델에 붙어 나오지 않도록, 사진에서 대상만 남기고 배경을 흰색으로 지운 뒤 넣었습니다.
- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 사진의 하늘빛이 묻은 텍스처를 `tools/retint_glb.py`로 청동색으로 바꿨습니다.
- 알려진 문제: 오른쪽 어깨 부분이 온전하지 않습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.
