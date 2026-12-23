# 성공회 강화성당 3D 모델

- 파일: `ganghwa-anglican.glb` (약 2.8 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-02)
- 원본 사진: "Ganghwa Anglican Church.jpg", 올린이 Jjw, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Ganghwa_Anglican_Church.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 4.0 (CC BY-SA 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 4.0)으로 공개합니다.

## 변경 내역

- 하늘과 주변 건물이 모델에 붙어 나오지 않도록, 사진에서 대상만 남기고 배경을 흰색으로 지운 뒤 넣었습니다.
- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 지붕에 묻어 나온 하늘빛을 `tools/retint_glb.py`로 기와색(회색)으로 바꿨습니다. 이 과정에서 청록색 문도 회색에 가깝게 바뀌었습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- 2026-12-08 정리: 건물 둘레 바닥에 남아 검고 흰 얼룩으로 보이던 바닥 조각을 지웠어요. 건물 모양은 그대로예요(`tools/clean_tripo.py`).

- `ganghwa-anglican-map.glb` (지금 지도에 쓰는 모형, 2026-12-23): 걸어보기 장면(`tools/make_walk_ganghwa.py`)에서 이 자리를 `tools/make_map_from_walk.py` 로 오려 온 것이에요. 자료와 어림한 부분은 `assets/walk/ATTRIBUTION.md` 의 강화 항목과 같아요.
