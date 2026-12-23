"""원래 걸어 보기 장면의 바닥이 덮는 자리(다각형)와 그 가장자리의 높이를 tools/data/town_edge_<이름>.json 에 남겨요 — 둘레 동네(make_town.py)를 이어 붙일 자리.
입력: 게임을 열어 뽑은 바닥 높이 그림(cover.mjs 의 -cover.bin, -cover.json). 사용: python tools/town_cover.py <이름> <머리> [메움 m] [가장 높은 바닥 m] [가장 작은 조각 m²]"""
import json, os, sys
import numpy as np, cv2
from shapely.geometry import Polygon
from shapely.ops import unary_union
name, pre = sys.argv[1:3]; close = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5; ymax = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9; amin = float(sys.argv[5]) if len(sys.argv) > 5 else 60
m = json.load(open(pre + "-cover.json")); G = np.fromfile(pre + "-cover.bin", np.int16).reshape(m["h"], m["w"]); mp = m["mpp"]; ok = (G > -32768) & (G < ymax * 100)
k = max(1, int(round(close / mp))); el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)); M = cv2.morphologyEx(np.pad(ok, k + 2).astype(np.uint8), cv2.MORPH_CLOSE, el); M = cv2.morphologyEx(M, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
cs, hi = cv2.findContours(M, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); P = []
f = lambda c: [(m["x0"] + (q[0][0] - k - 2 + .5) * mp, m["z0"] + (q[0][1] - k - 2 + .5) * mp) for q in c]
for i, c in enumerate(cs):
    if hi[0][i][3] >= 0 or len(c) < 4: continue
    p = Polygon(f(c)).buffer(mp * .5)
    j = hi[0][i][2]
    while j >= 0:
        if len(cs[j]) > 3: h = Polygon(f(cs[j])).buffer(-mp * .5); p = p.difference(h) if h.area > 150 else p
        j = hi[0][j][0]
    if p.area > amin: P += [q for q in ([p] if p.geom_type == "Polygon" else p.geoms) if q.area > amin]
P = [p.simplify(.45) for p in P]; U = unary_union(P); out = []
for p in ([U] if U.geom_type == "Polygon" else U.geoms):
    for L in [p.exterior] + list(p.interiors):
        n = int(L.length / 3)
        for a in range(n):
            q = L.interpolate(L.length * a / n); i, j = int((q.x - m["x0"]) / mp), int((q.y - m["z0"]) / mp); r = 4; S = G[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]; S = S[(S > -32768) & (S < ymax * 100)]
            if len(S) > 4: out.append([round(q.x, 2), round(q.y, 2), round(float(np.percentile(S, 40)) / 100, 3)])
rd = lambda L: [[round(a, 2), round(b, 2)] for a, b in list(L.coords)[:-1]]
json.dump({"pts": out, "keep": [[rd(p.exterior)] + [rd(i) for i in p.interiors] for p in ([U] if U.geom_type == "Polygon" else U.geoms)]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", f"town_edge_{name}.json"), "w"), separators=(",", ":"))
print(name, [(round(p.area), [round(v) for v in p.bounds], len(p.exterior.coords), len(p.interiors)) for p in ([U] if U.geom_type == "Polygon" else U.geoms)][:12], "pts", len(out), np.round(np.percentile([o[2] for o in out], [0, 5, 50, 95, 100]), 2))
