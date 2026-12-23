"""도려낸 장면(chinatown_cut.py)의 울타리와 그 가장자리 바닥 높이를 tools/data/town_edge_<이름>.json 에 남겨요 — 둘레 동네를 틈 없이 잇는 자리.
사용: python tools/town_edge_mesh.py paeru <자른 메시 npz(p, i)> [이어 쓸 옛 edge json: x > 556 (홍예문 쪽)]"""
import json, os, sys
import numpy as np
from shapely import STRtree, polygons, points
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); name, fn = sys.argv[1:3]; old = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {"pts": [], "keep": []}
K0 = json.load(open(os.path.join(HERE, "data", "chinatown_keep.json"))); K0 = K0 if isinstance(K0, dict) else {"out": K0, "in": []}
K = Polygon(K0["out"], K0["in"]).buffer(0).intersection(box(-160, -160, 560, 380)); OK = unary_union([Polygon(k[0], k[1:]).buffer(0) for k in old["keep"]]).intersection(box(559.6, -1e4, 1e4, 1e4)).buffer(-.7, join_style=2).buffer(1.2, join_style=2) if old["keep"] else Polygon()
U = unary_union([K, OK]).buffer(.4, join_style=2).buffer(-.4, join_style=2); U = max(U.geoms, key=lambda g: g.area) if U.geom_type != "Polygon" else U; U = Polygon(U.exterior, [i for i in U.interiors if Polygon(i).area > 60])
T = np.fromfile(fn, np.float32).reshape(-1, 3, 3).astype(float) if fn.endswith(".f32") else (lambda Z: Z["p"][Z["i"].reshape(-1, 3)])(np.load(fn)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > .72
T = T[up]; ar = np.abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 2] - T[:, 0, 2]) - (T[:, 2, 0] - T[:, 0, 0]) * (T[:, 1, 2] - T[:, 0, 2])) > .02; T = T[ar]; tr = STRtree(polygons(T[:, :, [0, 2]])); out = []; miss = 0
def H(x, z):
    r = []
    for k in tr.query(Point(x, z), predicate="intersects"):
        a, b, c = T[k]; d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2]); u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d; r.append(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    return r
for L in [U.exterior] + list(U.interiors):
    m = int(L.length / 3)
    for a in range(m):
        q, q2 = L.interpolate(L.length * a / m), L.interpolate(min(L.length, L.length * a / m + .3)); d = np.array([q2.x - q.x, q2.y - q.y]); d /= np.linalg.norm(d) + 1e-9; best = None
        for o in (.25, .7, 1.3):
            for sg in (1, -1):
                x, z = q.x - d[1] * o * sg, q.y + d[0] * o * sg
                if U.contains(Point(x, z)):
                    r = H(x, z)
                    if r: lo = min(r); best = max(v for v in r if v < lo + .6); break
            if best is not None: break
        if best is None: miss += 1; continue
        out.append([round(q.x, 2), round(q.y, 2), round(float(best), 3)])
if old["keep"]: out = [p for p in out if p[0] < 556] + [p for p in old["pts"] if p[0] >= 556 and U.boundary.distance(Point(p[0], p[1])) < 2.5]
# 튀는 값(담·계단 위)은 이웃 가운데 값으로
A = np.array(out); h = A[:, 2].copy()
for i in range(len(A)): w = [j for j in range(i - 3, i + 4) if 0 <= j < len(A) and np.hypot(*(A[j, :2] - A[i, :2])) < 12]; md = np.median(A[w, 2]); h[i] = md if abs(A[i, 2] - md) > 1.4 else A[i, 2]
out = [[p[0], p[1], round(float(v), 3)] for p, v in zip(out, h)]; rd = lambda L: [[round(a, 2), round(b, 2)] for a, b in list(L.coords)[:-1]]
json.dump({"pts": out, "keep": [[rd(U.exterior)] + [rd(i) for i in U.interiors]]}, open(os.path.join(HERE, "data", f"town_edge_{name}.json"), "w"), separators=(",", ":")); print(name, "area", round(U.area), "holes", [round(Polygon(i).area) for i in U.interiors], "pts", len(out), "missed", miss, np.round(np.percentile(h, [0, 5, 50, 95, 100]), 2))
