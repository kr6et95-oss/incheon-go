# 인천국제공항 제1여객터미널 3D 모델

- 파일: `icn-terminal.glb` (약 400 KB)
- 만든 방법: `tools/make_icn_terminal.py` 로 코드로 직접 만든 모델입니다. (AI 생성 아님, 외부 3D 모델 안 씀. 사진은 모양을 참고만 했어요)
- 건물 윤곽: OpenStreetMap 자료(© OpenStreetMap contributors, ODbL)에서 본관·탑승동(relation 3917466), 교통센터(way 234428610), 타원형 유리 지붕(way 1471518751·1471518752)의 위치와 모양을 따왔습니다.
- 표현한 것: 휘어진 본관의 아치 지붕과 칸 사이 유리 천창, 도로 쪽 유리벽과 나무 모양 기둥, 초록 유리 차양, 3층 출국 고가도로, 탑승동 지붕의 돛대(마스트)와 케이블, 탑승교와 비행기, 교통센터 지붕과 유리 타원 지붕. 높이는 어림값입니다.
- 다시 만들기: `python tools/make_icn_terminal.py assets/icn-terminal/icn-terminal.glb` (같은 폴더의 `glbkit.py`·`bake.py` 필요)
