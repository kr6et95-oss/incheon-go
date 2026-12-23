# 짜장면박물관(옛 공화춘) 3D 모델

- 파일: `jajang-museum.glb` (약 2.8 MB, 삼각형 약 7만 8천 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Jajangmyeon Museum 20230430 003.jpg", 올린이 Mobius6, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Jajangmyeon_Museum_20230430_003.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 4.0 (CC BY-SA 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 4.0)으로 공개합니다.

## 변경 내역

- Tripo 원본(약 158 MB)을 `tools/shrink_glb.py`로 줄였습니다.

사진은 정면 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다. 사진 속 출입문에 서 있던 사람이 아주 작게 모델에 남아 있습니다.

- 2026-12-08 정리: 건물 둘레 바닥에 남아 검고 흰 얼룩으로 보이던 바닥 조각을 지웠어요. 건물 모양은 그대로예요(`tools/clean_tripo.py`).

- `jajang-museum-map.glb` (지금 지도에 쓰는 모형, 2026-12-23): 차이나타운 걸어보기 장면(`tools/make_walk_chinatown.py`)의 건물을 `tools/make_map_from_walk.py` 로 오려 온 것이에요(AI 모형 아님). 자리는 OpenStreetMap 건물 윤곽을 따랐어요.
