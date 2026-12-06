# 초지진 3D 모델

- 파일: `chojijin.glb` (약 2.8 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Chojijin IMG 2148.jpg", 올린이 G41rn8, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Chojijin_IMG_2148.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 4.0 (CC BY-SA 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 4.0)으로 공개합니다.

## 변경 내역

- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 사진 속 깃발이 있던 자리에 보라색 덩어리가 남아 있습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- 2026-12-08 정리: 성벽 위 공중에 떠 있던 보라색 깃발 조각을 지우고, 안쪽 여장에 번진 보라빛을 그림에서 돌빛으로 바꿨어요(`tools/clean_tripo.py`).
