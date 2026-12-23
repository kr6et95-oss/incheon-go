"""걸어 보기 장면을 만드는 코드(make_walk_*.py)의 땅 구역(ZONES)에서 '그대로 둘 자리'만 골라 tools/data/town_edge_<이름>.json 에 남겨요(길·빈터는 빼고 — 둘레 동네가 새로 그려요).
사용: python tools/town_zones.py <코드 파일> <줄 수> <이름> <머리(cover.mjs)> <뺄 구역,…> [위에 덮여 깎을 구역,…]"""
import sys, json, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
fn, n, name, pre, drop = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], set(sys.argv[5].split(",")); cut = set(sys.argv[6].split(",")) if len(sys.argv) > 6 else drop
sys.argv = [fn]; G = {"__name__": "x", "__file__": os.path.join(HERE, fn)}; exec(compile("".join(open(os.path.join(HERE, fn), encoding="utf-8").readlines()[:n]), fn, "exec"), G)
polys = lambda g: [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
U = Polygon(); seen = Polygon()                                              # 앞에 넣은 구역이 위: 길이 위에 있는 곳은 깎아요
for z in G["ZONES"]:
    if z[0] in drop: seen = seen.union(z[1]) if z[0] in cut else seen; continue
    U = U.union(z[1].difference(seen))
U = U.buffer(.12, join_style=2).buffer(-.24, join_style=2).buffer(.12, join_style=2); K = [Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 150]).simplify(.08) for p in polys(U) if p.area > 24]
m = json.load(open(pre + "-cover.json")); H = np.fromfile(pre + "-cover.bin", np.int16).reshape(m["h"], m["w"]); mp = m["mpp"]; N = G["N"]; pts = []
for p in K:
    q = p.buffer(-.8)
    for L in [r for g in polys(q) for r in [g.exterior] + list(g.interiors)]:
        for a in np.arange(0, L.length, 3.0):
            o = L.interpolate(a); i, j = int((o.x - m["x0"]) / mp), int((o.y - m["z0"]) / mp)
            if not (0 <= i < m["w"] and 0 <= j < m["h"]) or H[j, i] <= -32768: continue
            y = H[j, i] / 100; b = float(N(o.x, o.y))
            if abs(y - b) < .9: pts.append([round(o.x, 2), round(o.y, 2), round(y, 3)])      # 담·축대 위처럼 둘레 땅과 높이가 다른 곳은 기준에서 빼요
rd = lambda r: [[round(a, 2), round(b, 2)] for a, b in list(r.coords)[:-1]]
json.dump({"pts": pts, "keep": [[rd(p.exterior)] + [rd(i) for i in p.interiors] for p in K]}, open(os.path.join(HERE, "data", f"town_edge_{name}.json"), "w"), separators=(",", ":"))
print(name, [(round(p.area), [round(v) for v in p.bounds]) for p in K], "pts", len(pts), "edge-N", np.round(np.percentile([p[2] - N(p[0], p[1]) for p in pts], [0, 10, 50, 90, 100]), 2))
