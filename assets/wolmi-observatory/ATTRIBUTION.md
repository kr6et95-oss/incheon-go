# 월미전망대 3D 모델

- 파일: `wolmi-observatory.glb` (약 370 KB)
- 만든 방법: `tools/make_wolmi_observatory.py` 로 직접 만든 모델입니다. (AI 생성 아님, 외부 모델 사용 안 함. 사진은 모양 참고로만 보고 넣지 않음)
- 사진을 보고 큰 특징을 따랐습니다: 위로 갈수록 넓어지는 유리 원뿔 몸통(20면), 바깥을 감아 오르는 계단, 안쪽 나선 계단,
  카페 층·옥상 전망 마당, 꼭대기 초승달 장식과 기둥(높이 약 23 m). 세부 치수는 어림값입니다.
- 같은 모양(tower())을 걸어 보기 장면 `assets/walk/observatory.glb` 도 씁니다.
- 다시 만들기: `python3 tools/make_wolmi_observatory.py assets/wolmi-observatory/wolmi-observatory.glb` (같은 폴더의 `glbkit.py` 필요)
