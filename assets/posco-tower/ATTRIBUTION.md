# 포스코타워-송도 3D 모델

- 파일: `posco-tower.glb` (약 180 KB, meshopt 압축)
- 만든 방법: `tools/make_posco_tower.py` 로 코드에서 직접 만든 모델입니다. (AI 생성 아님, 사진을 모델에 붙이지 않음)
  - 바닥 윤곽: OpenStreetMap 건물 외곽선 (© OpenStreetMap contributors, ODbL)
  - 모양은 공개된 사진·자료를 보고 따랐습니다: 사다리꼴 바닥이 위로 갈수록 삼각형으로 바뀌며 겉면이 여러 장의
    삼각형 유리면으로 접히는 형태(Arup·Dezeen 설명, KPF 축측 다이어그램), 층마다 튀어나온 은색 가로 차양,
    접힌 모서리의 밝은 금속 띠, 공원 쪽이 가장 높은 경사진 꼭대기(낮은 가림벽 안 계단식 밝은 옥상),
    꼭짓점 양쪽 면의 흰 글자 "posco INTERNATIONAL", 접힌 쐐기 모양 입구 차양.
  - 높이 305 m, 68층.
- 다시 만들기: `python tools/make_posco_tower.py assets/posco-tower/posco-tower.glb`

꼭대기 삼각형의 정확한 위치·높이, 옥상 설비, 입구 차양과 앞마당은 실제 도면이 아니라 사진을 보고 어림한 것입니다.
