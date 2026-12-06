# 인천창영초등학교 (구)교사 3D 모델

- 파일: `changyeong-school.glb` (약 1.0 MB, 텍스처 없음 — 꼭짓점 색 + 구운 그늘)
- 만든 방법: `tools/make_changyeong_school.py` 로 코드로 만들었습니다 (AI 생성 아님, 2026-12-07).
  - 실행: `python tools/make_changyeong_school.py assets/changyeong-school/changyeong-school.glb`
- 좌표는 실제 미터(x = 동쪽, y = 위, z = 남쪽)이고 원점은 `data/world.js` 의 `center` 입니다.
- 들어 있는 것: 붉은 벽돌 2층 교사(88.4 m × 11.3 m, 정면 남남서), 가운데 박공 칸과 뾰족 아치 현관,
  1층 반원 아치 창·2층 네모 창, 회색 돌띠, 우진각 슬레이트 지붕과 지붕창·굴뚝, 뒤쪽 계단실,
  건물 앞 축대(약 1.8 m)와 정원(손질한 소나무, 3·1운동 기념비, 동상, 국기 게양대),
  초록 스탠드와 빨간 지붕, 구령대·계단, 모래 운동장과 둘레 나무.

## 참고한 자료

- 건물 바닥 모양·방향, 학교 담장과 운동장 범위: © OpenStreetMap contributors, ODbL
  (way 1371019288, 430482095, 1536398131, 1536398132) — https://www.openstreetmap.org/copyright
- 운동장·스탠드·정원 자리: Esri World Imagery 위성 사진을 보고 어림했습니다 (모델에 넣지 않음).
- 생김새(벽돌 색, 창 모양과 배치, 박공 칸, 지붕창·굴뚝, 축대와 스탠드, 소나무): 아래 사진을 보고 어림했습니다.
  사진은 모양을 보는 데만 썼고 모델에 넣지 않았습니다.
  - 위키미디어 공용 "Changyeong elementary school.jpg" — https://commons.wikimedia.org/wiki/File:Changyeong_elementary_school.jpg
  - 한국학중앙연구원 디지털 인문학 위키 "인천창영초등학교 (구)교사" — http://dh.aks.ac.kr/~heritage/wiki/
  - 한국민족문화대백과사전 "인천창영초등학교 구교사" — https://encykorea.aks.ac.kr/Article/E0055474
  - 인천광역시 누리집 사진 — https://www.incheon.go.kr/IC040316/1519166
  - 여행 정보 누리집(가볼래터) 장소 6722 에 실린 한국관광공사 사진들 — https://xn--ok0b236bp0a.com/place/6722

치수와 창 수, 나무 자리는 사진과 위성 사진을 보고 잡은 어림값이라 실제와 조금 다를 수 있습니다.

## 예전 모델

2026-12-07 까지는 위키미디어 공용 사진 "Changyeong elementary school.jpg"(공공누리 제1유형)로 Tripo 에서 만든 AI 모델을 썼습니다.
