# central-park.glb

코드로 직접 만든 모델입니다 (AI 생성 아님, 외부 에셋 없음).

- 만든 스크립트: `tools/make_central_park.py` (`tools/glbkit.py` 사용)
- 다시 만들기: `python3 tools/make_central_park.py assets/central-park/central-park.glb`
- 치수와 모양은 사진·지도를 참고한 어림값입니다.

- central-park-movers.glb: 수상택시·카약·달 보트·분수 물줄기를 노드 하나씩 따로 저장한 파일. 걸어 보기(walk-3d.js)에서 움직이고, 지도에서는 공원 모형에 제자리로 붙어요. tools/make_central_park.py 가 함께 만듭니다(코드로 만듦, AI 생성 아님, 2026-12-06).

## 지도 자료 (2026-12-09부터)

공원의 실제 모양(수로·호수·섬·산책로·다리·건물 자리와 높이)은 OpenStreetMap 자료로 만들었어요.
© OpenStreetMap contributors — Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright
받은 자료: `tools/ref/central-park-osm.json` (Overpass API, 위도 37.384~37.401 · 경도 126.624~126.652).
이 자료로 만든 모형: `central-park.glb`(동쪽 호수·정원 부분), `central-park-city.glb`(둘레 건물·길), `central-park-movers.glb`(수상택시 길 등).
- `crowd-lines.json`(2026-12-07): 걸어 보기에서 산책객을 더 세울 산책로 토막. 같은 지도 자료의 산책로로 `tools/make_park_crowd.py` 가 만듭니다. 사람 모양은 `central-park-movers.glb` 의 산책객을 복사해 써요.
