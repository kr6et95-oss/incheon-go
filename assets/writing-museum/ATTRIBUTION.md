# 국립세계문자박물관 3D 모델

- 파일: `writing-museum.glb` (약 1 MB)
- 만든 방법: `tools/make_writing_museum.py` 로 코드에서 직접 만든 모델입니다. (AI 생성 아님)
  - 굽은 벽·지붕·마당의 위치는 항공 사진을 보며 눈으로 옮겨 적은 좌표입니다. 사진 자체는 모델에 들어 있지 않습니다.
  - 바닥의 잔디·마당 그림과 색은 모두 코드로 그렸습니다.
  - 지도상의 위치와 방향은 OpenStreetMap 건물 외곽선(© OpenStreetMap contributors, ODbL)에 맞췄습니다.
- 다시 만들기: `python3 tools/make_writing_museum.py assets/writing-museum/writing-museum.glb`

벽 높이(지도에서 잘 보이도록 8.4 m로 조금 높임)와 세부 치수는 도면이 아니라 사진을 보고 어림한 것입니다.
