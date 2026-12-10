# 인천국제공항 제1여객터미널 3D 모델

- 파일: `icn-terminal.glb` (약 400 KB)
- 만든 방법: `tools/make_icn_terminal.py` 로 코드로 직접 만든 모델입니다. (AI 생성 아님, 외부 3D 모델 안 씀. 사진은 모양을 참고만 했어요)
- 건물 윤곽: OpenStreetMap 자료(© OpenStreetMap contributors, ODbL)에서 본관·탑승동(relation 3917466), 교통센터(way 234428610), 타원형 유리 지붕(way 1471518751·1471518752)의 위치와 모양을 따왔습니다.
- 표현한 것: 휘어진 본관의 아치 지붕과 칸 사이 유리 천창, 도로 쪽 유리벽과 나무 모양 기둥, 초록 유리 차양, 3층 출국 고가도로, 탑승동 지붕의 돛대(마스트)와 케이블, 탑승교와 비행기, 교통센터(꼭대기에서 휘어 내려오는 가오리 모양 지붕 — 터미널 쪽 격자 유리·꼬리 쪽 은빛, 터미널을 향한 아치 유리벽, 꼭대기의 잎 모양 에어포일, 유리 관 통로, 렌즈 모양 격자 유리 지붕, 터미널로 가는 연결 다리; 위성사진과 Farrells 사진 참고). 높이는 어림값입니다.
- 다시 만들기: `python tools/make_icn_terminal.py assets/icn-terminal/icn-terminal.glb` (같은 폴더의 `glbkit.py`·`bake.py` 필요)
