"""상가정보(real_town.py 가 옮긴 data/real_*.json)에서 그 자리의 실제 가게 이름을 찾아 줘요. 없으면 None — 지어내지 않아요."""
import json, math, os
_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
class RealNames:
    def __init__(s, key="harbor"):
        f = os.path.join(_D, f"real_{key}.json"); s.L = []; s.ok = os.path.exists(f)
        if s.ok: s.L = [[q[0], q[1], q[2], q[3], q[4], q[5], False] for q in json.load(open(f, encoding="utf-8"))["s"] if q[0]]
    def near(s, x, z, r=11.0, floors=("", "1"), take=True):
        """(x, z) 둘레 r m 안에서 아직 쓰지 않은 가장 가까운 가게: (이름, 업종 중분류, 소분류)"""
        b = min((q for q in s.L if not q[6] and q[3] in floors and math.hypot(q[4] - x, q[5] - z) < r), key=lambda q: math.hypot(q[4] - x, q[5] - z), default=None)
        if b is None: return None
        if take: b[6] = True
        return b[0], b[1], b[2]
def merge_osm(D, key="harbor"):
    """차이나타운 장면의 지도 건물(D["buildings"])을 실제 건물 자료로 바꿔요: 이름난 건물은 그대로 두고, 나머지는 실제 모양·층수로. 자료가 없으면 False"""
    f = os.path.join(_D, f"real_{key}.json")
    if not os.path.exists(f): return False
    from shapely.geometry import Polygon
    from shapely.strtree import STRtree
    J = json.load(open(f, encoding="utf-8")); xs = [p[0] for b in D["buildings"] for p in b["pts"]]; zs = [p[1] for b in D["buildings"] for p in b["pts"]]; bx = (min(xs) - 5, min(zs) - 5, max(xs) + 5, max(zs) + 5)
    poly = lambda q: Polygon(q).buffer(0); keep = [b for b in D["buildings"] if b["name"]]; other = [b for b in D["buildings"] if not b["name"]]; KP = [poly(b["pts"]) for b in keep]; T = STRtree(KP); new, NP = [], []
    for b in J["b"]:
        x, z = b[7][0]
        if not (bx[0] < x < bx[2] and bx[1] < z < bx[3]): continue
        p = poly(b[7])
        if p.is_empty or p.geom_type != "Polygon" or p.area < 12 or any(KP[int(i)].intersection(p).area > p.area * .2 for i in T.query(p)): continue
        q = p.simplify(.3); q = q if q.geom_type == "Polygon" and len(q.exterior.coords) > 3 else p; q = q if q.exterior.is_ccw else Polygon(list(q.exterior.coords)[::-1])
        new.append({"name": "", "levels": str(b[3]) if b[3] else "", "kind": b[0], "pts": [list(v) for v in q.exterior.coords[:-1]], "use": b[0], "struct": b[1], "year": b[2]}); NP.append(p)
    TN = STRtree(NP); left = [b for b in other if sum(NP[int(i)].intersection(poly(b["pts"])).area for i in TN.query(poly(b["pts"]))) < poly(b["pts"]).area * .15]
    print("real buildings", len(new), "named osm kept", len(keep), "other osm kept", len(left)); D["buildings"] = keep + left + new; return True
