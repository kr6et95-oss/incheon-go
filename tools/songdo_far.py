"""포스코타워 65층에서 내려다보는 먼 건물 자료 만들기: data/far_posco.json
국토교통부 GIS건물통합정보(5.6 km 안) + 그 자료에 아직 없는 송도 새 건물은 OpenStreetMap(ref/central-park-osm.json)의 자리와 높이로 채워요.
높이가 적혀 있지 않은 건물만 5층쯤으로 어림해요.   쓰는 법: python3 songdo_far.py <건물 shp>"""
import json, sys
import numpy as np
from shapely import STRtree
from shapely.geometry import Polygon, Point
import realfar as R
LO, LA, KX, KZ = 126.64423, 37.38939, 88402., 110950.
B = R.from_shp(sys.argv[1], LO, LA, KX, KZ, 5600, near=0, n=5000); E = json.load(open(R.os.path.join(R.HERE, "ref", "central-park-osm.json"), encoding="utf-8"))["elements"]; n0 = len(B)
T = STRtree([Point(q[0], q[1]).buffer(max(q[2], q[3]) / 2) for q in B]); USE = {"apartments": "공동주택", "residential": "공동주택", "office": "업무시설", "commercial": "업무시설", "hotel": "업무시설", "school": "교육연구시설", "university": "교육연구시설", "retail": "판매시설", "industrial": "공장"}
num = lambda v: float(v.split()[0]) if v and v.split()[0].replace(".", "", 1).isdigit() else 0.0
for e in E:
    t = e.get("tags", {})
    if e["type"] != "way" or "building" not in t or "geometry" not in e: continue
    P = Polygon([((p["lon"] - LO) * KX, (LA - p["lat"]) * KZ) for p in e["geometry"]]).buffer(0)
    if P.is_empty or P.geom_type != "Polygon" or P.area < 60 or any(T.geometries[i].intersection(P).area > P.area * .3 for i in T.query(P)): continue
    lv, h = int(num(t.get("building:levels"))), num(t.get("height")); q = R.block(USE.get(t["building"], "업무시설"), lv or 5, h or (lv or 5) * 3.6, P)
    if q: B.append(q)
print("더한 건물", len(B) - n0); json.dump({"source": "국토교통부 GIS건물통합정보(CC BY) · 새 건물은 OpenStreetMap(ODbL)", "blocks": B}, open(R.D("far_posco.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
