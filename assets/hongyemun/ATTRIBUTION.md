# 홍예문 3D 모델

- 파일: `hongyemun.glb` (약 2.6 MB, 삼각형 약 8만 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Hongyemoon2026.jpg", 올린이 皓月旗, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Hongyemoon2026.jpg
  - 라이선스(위키미디어 표기): Creative Commons Attribution 4.0 (CC BY 4.0)
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이며, 원작자 표시(皓月旗, CC BY 4.0)를 유지합니다.

## 변경 내역

- Tripo 원본(약 150 MB)을 `tools/shrink_glb.py`로 줄였습니다.

사진은 한 방향에서 찍은 한 장뿐이라 뒷면과 옆면은 AI가 추정한 모양입니다.

- 2026-12-08 정리: 맨 아래 바닥판(검고 흰 얼룩)만 지우고 문 아래 비탈길은 남겼어요(`tools/clean_tripo.py`).
