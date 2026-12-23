# 전등사 대웅전 3D 모델

- 파일: `jeondeungsa.glb` (약 2.8 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Jeongdeungsa Daeungjeon (Ganghwa) 13-01202.JPG", 올린이 Steve46814, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Jeongdeungsa_Daeungjeon_(Ganghwa)_13-01202.JPG
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 4.0 (CC BY-SA 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 4.0)으로 공개합니다.

## 변경 내역

- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 사진에 찍힌 사람이 문 앞에 작게 남아 있습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- `jeondeungsa-base.glb`: 건물 둘레 받침(잔디 섬·마당·길·나무)은 `tools/make_tripo_bases.py` 로 코드로 만들었어요(AI 생성 아님, 2026-12-05).

- 2026-12-24: 지도 모형을 `jeondeungsa-map.glb` 로 바꿨어요. 걸어보기 장면(`tools/make_walk_jeondeung.py`)에서 절 가운데를 오려 온 것이라 지도와 걸어보기 모습이 같아요(`tools/make_map_from_walk.py`). 자료와 어림한 것은 `assets/walk/ATTRIBUTION.md` 에 있어요. 예전 파일은 쓰지 않아요.
