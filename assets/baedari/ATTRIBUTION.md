# 배다리 헌책방 골목 3D 모델

- 파일: `baedari.glb` (텍스처 없음, 꼭짓점 색 + 구운 그늘)
- 만든 방법: 걸어 보기 장면과 같은 설계(`tools/bd_landmarks.py` 의 `bookstreet`)를 `tools/make_map_from_town.py baedari` 가 지도 모형으로 구워요. 코드로 직접 만들었고 AI 생성이 아니에요 (2026-12-27).
- 좌표는 실제 미터(x = 동쪽, z = 남쪽)이고 원점은 `data/world.js` 의 `center`(한미서점, 금곡로 9) 입니다.
- 금곡로 북쪽 책방 줄은 거리 사진(2025~2026)을 눈으로 보고 가게마다 지었고, 길 건너 남쪽 줄은 건물 자료의 자리·층수와 거리 기록의 벽 색을 따랐어요.

## 참고한 자료

- 건물 바닥 모양·주소: © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright
  (way 1366760072~1366760076, 1524876425~1524876427, 1524876435~1524876438, 1371019274, 금곡로 way 37399500)
- 생김새는 아래 사진을 눈으로만 참고했습니다. 사진 자체는 모델에 넣지 않았고 저장소에도 넣지 않았습니다.
  - 한국관광공사 여행지 소개 사진(한미서점·아벨서점 앞면, 번지판) — https://xn--ok0b236bp0a.com/place/23973
  - 서울시 '내 손안에 서울' 2016 기사 사진(집현전, 길가 책장) — https://mediahub.seoul.go.kr/archives/1053323
  - 굿모닝인천 2022 기사 사진(집현전 빨간 차양) — https://www.incheon.go.kr/goodmorning/GOOD010301/view?nttNo=2041668
  - 위키미디어 공용 "드라마 도깨비 한미서점1.jpg", "드라마 도깨비 한미서점2.jpg" (저작자 메이, CC BY-SA 1.0)
  - 브런치 글 사진(한미서점 옆 회색 돌판 건물) — https://brunch.co.kr/@seogak/49

## 예전 모델

2026-12-27 까지는 `tools/make_baedari.py` 로 만든 모델을 썼습니다.
