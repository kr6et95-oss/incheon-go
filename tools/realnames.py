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
class Looks:
    """거리 사진을 눈으로 보고 적어 둔 겉모습(looks.py 가 만든 data/looks_*.json): 그 건물의 벽 색·재료·간판 빛깔"""
    MAT = dict(brick=1, tile=2, stone=2, panel=2, glass=2, wood=3, metal=0, stucco=0, pebble=0)
    def __init__(s, key="harbor"):
        f, g = os.path.join(_D, f"looks_{key}.json"), os.path.join(_D, f"real_{key}.json"); s.L = []
        if os.path.exists(f) and os.path.exists(g):
            from shapely.geometry import Polygon, Point
            from shapely.strtree import STRtree
            P = [Polygon(b[7]).buffer(0) for b in json.load(open(g, encoding="utf-8"))["b"]]; T = STRtree(P)
            for x, z, k in json.load(open(f, encoding="utf-8"))["b"]:
                h = [int(i) for i in T.query(Point(x, z)) if P[int(i)].contains(Point(x, z))]
                if h: s.L.append((min((P[i] for i in h), key=lambda q: q.area), k))
    def at(s, poly):
        """바닥 모양이 가장 많이 겹치는 건물의 기록(절반 넘게 겹칠 때만)"""
        from shapely.geometry import Polygon
        q = Polygon(poly).buffer(0); b = max(((p.intersection(q).area / max(1e-6, min(p.area, q.area)), i) for i, (p, _) in enumerate(s.L) if p.intersects(q)), default=(0, -1)); k = s.L[b[1]][1] if b[0] > .5 else None; return k if k and k.get("w") else None
    @staticmethod
    def sign(look, name):
        n = (name or "").replace(" ", "")
        for k, v in ((look or {}).get("signs") or {}).items():
            q = k.replace(" ", "")
            if len(q) > 1 and len(n) > 1 and (q == n or q in n or n in q): return tuple(v)
def merge_osm(D, key="harbor"):
    """차이나타운 장면의 지도 건물(D["buildings"])을 실제 건물 자료로 바꿔요: 이름난 건물은 그대로 두고, 나머지는 실제 모양·층수로. 자료가 없으면 False"""
    f = os.path.join(_D, f"real_{key}.json")
    if not os.path.exists(f): return False
    from shapely.geometry import Polygon
    from shapely.strtree import STRtree
    J = json.load(open(f, encoding="utf-8")); xs = [p[0] for b in D["buildings"] for p in b["pts"]]; zs = [p[1] for b in D["buildings"] for p in b["pts"]]; bx = (min(xs) - 5, min(zs) - 5, max(xs) + 5, max(zs) + 5)
    from shapely.geometry import Point
    lf = os.path.join(_D, f"looks_{key}.json"); LK = {}
    if os.path.exists(lf):                                                     # 거리 사진에서 센 층수, 헐린 건물
        PA = [Polygon(b[7]).buffer(0) for b in J["b"]]; TA = STRtree(PA)
        for x, z, k in json.load(open(lf, encoding="utf-8"))["b"]:
            h = [int(i) for i in TA.query(Point(x, z)) if PA[int(i)].contains(Point(x, z))]
            if h: LK[min(h, key=lambda i: PA[i].area)] = k
    poly = lambda q: Polygon(q).buffer(0); keep = [b for b in D["buildings"] if b["name"]]; other = [b for b in D["buildings"] if not b["name"]]; KP = [poly(b["pts"]) for b in keep]; T = STRtree(KP); new, NP = [], []
    for i_, b in enumerate(J["b"]):
        x, z = b[7][0]; k_ = LK.get(i_) or {}
        if k_.get("gone"): continue
        if k_.get("fl") and not (k_.get("lo") and b[3]) and abs(k_["fl"] - (b[3] or k_["fl"])) <= 3: b = [*b[:3], int(k_["fl"]), *b[4:]]
        if not (bx[0] < x < bx[2] and bx[1] < z < bx[3]): continue
        p = poly(b[7])
        if p.is_empty or p.geom_type != "Polygon" or p.area < 12 or any(KP[int(i)].intersection(p).area > p.area * .2 for i in T.query(p)): continue
        q = p.simplify(.3); q = q if q.geom_type == "Polygon" and len(q.exterior.coords) > 3 else p; q = q if q.exterior.is_ccw else Polygon(list(q.exterior.coords)[::-1])
        new.append({"name": "", "levels": str(b[3]) if b[3] else "", "kind": b[0], "pts": [list(v) for v in q.exterior.coords[:-1]], "use": b[0], "struct": b[1], "year": b[2]}); NP.append(p)
    TN = STRtree(NP); left = [b for b in other if sum(NP[int(i)].intersection(poly(b["pts"])).area for i in TN.query(poly(b["pts"]))) < poly(b["pts"]).area * .15]
    print("real buildings", len(new), "named osm kept", len(keep), "other osm kept", len(left)); D["buildings"] = keep + left + new; return True
