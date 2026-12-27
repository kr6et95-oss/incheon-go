"""손으로 그린 구역의 흠을 찾아요: python3 -B tools/hand/check.py paeru
① 땅이 빈 곳 ② 턱(축대·계단·난간 없이 높이가 뚝 떨어지는 곳) ③ 구역끼리·옛 땅과의 이음매 ④ 건물이 계단·난간·담을 먹은 곳 ⑤ 건물끼리 겹친 곳"""
import sys, os, json, importlib, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from build import ZONES, all_
polys = lambda g: [g] if g.geom_type == "Polygon" and not g.is_empty else [q for h in getattr(g, "geoms", []) for q in polys(h)]
def homes(h): return [Polygon(h.W.raster[i][0]).buffer(0) for i in h.W.inside]
def clump(P, r=.8):
    """가까운 점끼리 묶어 [(가운데, 수, 가장 큰 값)]"""
    if not len(P): return []
    from scipy.cluster.hierarchy import fcluster, linkage
    P = np.array(P); g = fcluster(linkage(P[:, :2], "single"), r, "distance") if len(P) > 1 else np.array([1]); return sorted(((tuple(P[g == k, :2].mean(0).round(1).tolist()), int((g == k).sum()), round(float(P[g == k, 2].max()), 2)) for k in np.unique(g)), key=lambda q: -q[1])
def one(h, step=.25):
    bad = 0; B = homes(h); BU = unary_union(B); GD = unary_union([q[1] for q in h.P]); stand = unary_union([q.buffer(.75) for q in h.walls] + [q.buffer(.35) for q in h.flights]); say = lambda t, L: (print(f"  {t} {len(L)}곳:", L[:14]), len(L))[1] if L else 0
    hole = h.Z.buffer(-.1).difference(unary_union([GD.buffer(.03), BU.buffer(.05), stand])); bad += say("빈 땅", [(round(g.representative_point().x, 1), round(g.representative_point().y, 1), round(g.area, 2)) for g in sorted(polys(hole.buffer(-.09).buffer(.09)), key=lambda g: -g.area) if g.area > .08])
    b = h.Z.bounds; X, Z_ = np.meshgrid(np.arange(b[0], b[2], step), np.arange(b[1], b[3], step)); I = shapely.contains_xy(GD, X, Z_) & ~shapely.contains_xy(BU.buffer(.3), X, Z_); Y = np.full(X.shape, np.nan); Y[I] = h.top(X[I], Z_[I]); near = shapely.contains_xy(stand, X, Z_); soft = shapely.contains_xy(unary_union([q[1] for q in h.P if q[0] in ('scrub', 'soil', 'lawn')]).buffer(.3), X, Z_); J = []
    for d in ((0, 1), (1, 0)):
        A, C = Y[:Y.shape[0] - d[0], :Y.shape[1] - d[1]], Y[d[0]:, d[1]:]; D = np.abs(A - C); k = (D > np.where(soft[:A.shape[0], :A.shape[1]], .62, .26)) & ~near[:A.shape[0], :A.shape[1]] & ~near[d[0]:, d[1]:]; J += np.c_[X[:A.shape[0], :A.shape[1]][k], Z_[:A.shape[0], :A.shape[1]][k], D[k]].tolist()
    bad += say("턱", [q for q in clump(J) if q[1] > 1])
    for n, L in (("계단", h.flights), ("난간", [q.buffer(.05) for q in h.rails]), ("담", [q.buffer(.03) for q in h.walls])): bad += say(f"건물이 먹은 {n}", [(round(g.representative_point().x, 1), round(g.representative_point().y, 1), round(g.area, 2)) for q in L for g in [q.intersection(BU.buffer(-.15))] if g.area > (.15 if n == "계단" else .03)])
    ov = [(round(g.representative_point().x, 1), round(g.representative_point().y, 1), round(g.area, 2)) for i, p in enumerate(B) for q in B[i + 1:] for g in [p.intersection(q)] if g.area > 1.5 and g.area < .9 * min(p.area, q.area)]; bad += say("겹친 건물", ov); return bad
def seams(H, old=None):
    bad = 0
    for i, a in enumerate(H):
        for b in H[i + 1:]:
            L = a.Z.boundary.intersection(b.Z.buffer(.05)); J = []
            for g in getattr(L, "geoms", [L]):
                if g.geom_type != "LineString": continue
                for s in np.arange(.1, g.length, .3):
                    p, q = g.interpolate(s), g.interpolate(min(g.length, s + .05)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]]) * .06; c = np.array([p.x, p.y]); u, v = (c + n, c - n) if a.Z.contains(Point(c + n)) else (c - n, c + n)
                    if a.Z.contains(Point(u)) and b.Z.contains(Point(v)): d = abs(float(a.top(*u)[0]) - float(b.top(*v)[0])); d > .05 and J.append((c[0], c[1], d))
            J = clump(J, 1.); J and print(f"  이음매 {a.name}|{b.name}:", J[:10]); bad += len(J)
    for h in H:                                                               # 옛 땅과의 이음매
        J = []
        for x, z, hh in h.J:
            p = Point(x, z)
            if any(o is not h and o.Z.distance(p) < .5 for o in H): continue
            q = shapely.ops.nearest_points(h.Z.buffer(-.08), p)[0]; d = min(abs(float(h.top(q.x, q.y)[0]) - v) for v in hh); d > .13 and J.append((x, z, d))
        J = [q for q in clump(J, 1.1) if q[1] > 1]; J and print(f"  이음매 {h.name}|옛 땅:", J[:16]); bad += len(J)
    return bad
if __name__ == "__main__":
    H = all_(sys.argv[1]); n = 0
    for h in H: print(h.name); n += one(h)
    print("이음매"); n += seams(H); print("모두", n, "곳")
