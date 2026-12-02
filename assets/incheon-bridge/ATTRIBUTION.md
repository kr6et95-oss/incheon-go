# 인천대교 3D 모델

- 파일: `incheon-bridge.glb` (약 300 KB)
- 만든 방법: `tools/make_incheon_bridge.py` 로 코드에서 직접 만든 모델입니다. (AI 생성 아님, 사진 사용 안 함)
  - 쓴 수치: 주탑 높이 238.5 m, 주탑 사이 800 m, 양옆 경간 260 m + 80 m(전체 1,480 m), 상판 너비 33.4 m, 바다에서 상판까지 약 74 m
  - 지도상의 위치와 방향: OpenStreetMap 의 다리 선 (© OpenStreetMap contributors, ODbL)
- 다시 만들기: `python3 tools/make_incheon_bridge.py assets/incheon-bridge/incheon-bridge.glb`

영종도~송도 바다 위 구간 전체(약 13 km)를 지도의 다리 선을 따라 만들었습니다. 사장교 밖 접속교의 높이(약 22 m에서 육지 쪽 12 m)와 교각 간격(약 180 m)은 어림한 값입니다.
케이블은 실제 208가닥을 104가닥으로 줄이고 지도에서 보이도록 굵게 그렸습니다.
주탑 다리의 굵기와 벌어진 정도, 교각 모양은 도면이 아니라 어림한 것입니다.
