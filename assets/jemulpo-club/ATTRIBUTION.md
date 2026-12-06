# 제물포구락부 3D 모델

- 파일: `jemulpo-club.glb` (약 2.7 MB, 삼각형 약 7만 6천 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Former Jemulpo Club 01.JPG", 올린이 Lawinc82, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Former_Jemulpo_Club_01.JPG
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 3.0 (CC BY-SA 3.0)
  - https://creativecommons.org/licenses/by-sa/3.0/
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 3.0)으로 공개합니다.

## 변경 내역

- Tripo 원본(약 147 MB)을 `tools/shrink_glb.py`로 줄였습니다.

사진은 모서리에서 본 한 장뿐이라 보이지 않는 두 면은 AI가 추정한 모양입니다.

- `jemulpo-club-base.glb`: 건물 둘레 받침(잔디 섬·마당·길·나무)은 `tools/make_tripo_bases.py` 로 코드로 만들었어요(AI 생성 아님, 2026-12-05).

- 2026-12-08 정리: 건물 둘레 바닥에 남아 검고 흰 얼룩으로 보이던 바닥 조각을 지웠어요. 건물 모양은 그대로예요(`tools/clean_tripo.py`).
