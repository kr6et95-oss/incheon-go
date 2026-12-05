# 답동성당 3D 모델

- 파일: `dapdong.glb` (약 3.9 MB, 삼각형 약 11.6만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Dapdong cathedral 3.JPG", 올린이 Dalgial, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Dapdong_cathedral_3.JPG
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 3.0 (CC BY-SA 3.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 3.0)으로 공개합니다.

## 변경 내역

- 하늘과 나무가 모델에 붙어 나오지 않도록, 사진에서 대상만 남기고 배경을 흰색으로 지운 뒤 넣었습니다.
- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 본당이 실제(약 49m)보다 짧게 나와서, `tools/extend_dapdong.py`로 모델 자신의 창 한 칸을 5번 복사해 끼워 넣어 길이를 맞췄습니다. 늘리기 전 모델은 `dapdong-tripo-short.glb`로 남겨 두었습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- `dapdong-base.glb`: 건물 둘레 받침(잔디 섬·마당·길·나무)은 `tools/make_tripo_bases.py` 로 코드로 만들었어요(AI 생성 아님, 2026-12-05).
