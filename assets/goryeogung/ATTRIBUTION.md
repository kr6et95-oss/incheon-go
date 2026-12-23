# 고려궁지 3D 모델

- 파일: `goryeogung.glb` (약 2.9 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Goryeogung Palace Site 01 20170916.jpg", 올린이 Motoko C. K., Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Goryeogung_Palace_Site_01_20170916.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution 4.0 (CC BY 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이며, 원작자 표시(Motoko C. K., CC BY 4.0)를 유지합니다.

## 변경 내역

- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- `goryeogung-map.glb` (지금 지도에 쓰는 모형, 2026-12-23): 걸어보기 장면(`tools/make_walk_ganghwa.py`)에서 이 자리를 `tools/make_map_from_walk.py` 로 오려 온 것이에요. 자료와 어림한 부분은 `assets/walk/ATTRIBUTION.md` 의 강화 항목과 같아요.
