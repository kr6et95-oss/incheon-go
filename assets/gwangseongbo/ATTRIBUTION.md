# 광성보(안해루) 3D 모델

- 파일: `gwangseongbo.glb` (약 3.0 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "광성보.jpg", 올린이 HyeonChangu, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:광성보.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 4.0 (CC BY-SA 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 4.0)으로 공개합니다.

## 변경 내역

- Tripo 원본(약 152 MB)을 `tools/shrink_glb.py`로 줄였습니다.

사진은 정면 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- `gwangseongbo-base.glb`: 건물 둘레 받침(잔디 섬·마당·길·나무)은 `tools/make_tripo_bases.py` 로 코드로 만들었어요(AI 생성 아님, 2026-12-05).
