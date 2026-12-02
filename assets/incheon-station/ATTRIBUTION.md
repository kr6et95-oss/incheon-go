# 인천역 3D 모델

- 파일: `incheon-station.glb` (약 2.6 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-02)
- 원본 사진: "Incheon Station 20230430 013.jpg", 올린이 Mobius6, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Incheon_Station_20230430_013.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution-Share Alike 4.0 (CC BY-SA 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 4.0)으로 공개합니다.

## 변경 내역

- 하늘과 주변 건물이 모델에 붙어 나오지 않도록, 사진에서 대상만 남기고 배경을 흰색으로 지운 뒤 넣었습니다.
- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.
- 지붕 위의 큰 '인천역' 간판은 하늘과 함께 잘라내서 모델에 없습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.
