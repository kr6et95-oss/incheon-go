# 강화 부근리 고인돌 3D 모델

- 파일: `dolmen.glb` (약 2.7 MB, 삼각형 약 8만 7천 개, 텍스처 1024px)
- 만든 방법: 아래 사진 한 장을 Tripo(studio.tripo3d.ai)의 이미지→3D 기능에 넣어 생성 (2026-12-01)
- 원본 사진: "Ganghwa Bugeun-ri dolmen.jpg", 촬영 ChongDae, Wikimedia Commons
  - https://commons.wikimedia.org/wiki/File:Ganghwa_Bugeun-ri_dolmen.jpg
  - 라이선스: Creative Commons Attribution-Share Alike 3.0 (CC BY-SA 3.0)
  - https://creativecommons.org/licenses/by-sa/3.0/
- 이 모델은 위 사진을 바탕으로 만든 2차 저작물이므로 같은 조건(CC BY-SA 3.0)으로 공개합니다.

## 변경 내역

- Tripo 원본(약 152 MB, 삼각형 약 500만 개, 4K 텍스처)을 `tools/shrink_glb.py`로 줄였습니다.
  꼭짓점 묶기로 삼각형 수를 줄이고, 텍스처를 1024px JPEG로 바꿨으며, 금속/거칠기·노멀 텍스처는 뺐습니다.
- 게임에서는 지도에서 잘 보이도록 실제(높이 약 2.6 m)보다 크게 표시합니다.

사진 한 장에서 AI가 추정해 만든 모양이라 보이지 않는 뒷면 등은 실제와 다를 수 있습니다.
