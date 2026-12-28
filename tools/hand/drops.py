"""이미 따로 지은 랜드마크(정자·안내소) 자리에 건물 자료(국토부)로 또 세워진 집을 통째로 빼요. cut.py 가 써요.
대장에는 정자도 '건물'로 적혀 있어서, 연오정(자유공원 일동) 위에 창문 달린 집이 겹쳐 서 있었어요(2026-12-28)."""
import numpy as np, shapely
from shapely.geometry import Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
DROPS = dict(paeru=[
    [(267.8, -15.6), (263.4, -15.2), (261.5, -11.3), (264.1, -7.4), (268.3, -7.9), (269.7, -11.7)],      # 연오정
    "관광휴게시설 (390.8, -146.6)",                                                                         # 자유공원 관광안내소
])
def outline(q, gov):
    if not isinstance(q, str): return Polygon(q)
    x, z = map(float, q[q.index("(") + 1:q.index(")")].split(",")); return min((p for p, b, _ in gov() if b[0] == q.split(" ")[0]), key=lambda p: p.centroid.distance(shapely.Point(x, z)))
def picked(s, P, C, gov):
    """뺄 세모(True): 외곽선 위에 선 벽·창·지붕판 덩어리와 그 지붕 위 물탱크"""
    out = np.zeros(len(P), bool)
    for q in DROPS.get(s, ()):
        g = outline(q, gov); c = P.mean(1); m = np.flatnonzero(shapely.contains_xy(g.buffer(1.0), c[:, 0], c[:, 2])); T = P[m]
        if not len(m): continue
        k = np.round(T.reshape(-1, 3) / .004).astype(np.int64); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); n = len(u)
        _, l = connected_components(coo_matrix((np.ones(len(inv) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(n, n)), directed=False); lab = l[inv[:, 0]]
        d = shapely.distance(shapely.points(T.reshape(-1, 3)[:, [0, 2]]), g.exterior).reshape(-1, 3); hit = np.zeros(len(m), bool); top = None; rest = []
        for a in np.unique(lab):
            i = lab == a; y0, y1 = T[i][:, :, 1].min(), T[i][:, :, 1].max(); ext = np.ptp(T[i].reshape(-1, 3)[:, [0, 2]], axis=0)
            if d[i].max() < .03 and y1 - y0 > 2.5 and ext.max() > 5: hit |= i; top = y1                  # 외벽 고리
            else: rest.append((a, i, y0, y1, ext))
        if top is None:                                                                                      # 잔손질 모형: 외곽선을 따라 두른 굽 띠와 창살
            band = [y0 for a, i, y0, y1, ext in rest if d[i].max() < .1 and ext.max() > 2]; base = min(band) if band else -99
            for a, i, y0, y1, ext in rest:
                if d[i].max() < (.45 if isinstance(q, str) and i.sum() <= 40 else .3) and base - .1 < y0 and y1 < base + 3.6 and (ext.max() > .15 or y1 - y0 > .8): hit |= i
            out[m[hit]] = True; continue
        for a, i, y0, y1, ext in rest:
            co = C[m[i]].astype(float).reshape(i.sum(), -1)[:, :3].mean(0)
            on = d[i].max() < .16 and y0 > top - 12 and y1 < top + .1 and ext.max() < 3 and i.sum() <= 12          # 창·창틀·턱
            on |= d[i].max() < .16 and ext.max() > 3                                                        # 지붕판·굽 띠
            if on: hit |= i
        for a, i, y0, y1, ext in rest:                                                                      # 지붕 위 물탱크: 통과 그 밑의 다리
            if not (1.0 < ext.max() < 2.6 and abs(ext[0] - ext[1]) < .2 and y1 - y0 > 1.1 and top + .3 < y0 < top + .9 and 24 <= i.sum() <= 60): continue
            v = T[i].reshape(-1, 3); lo, hi = v.min(0) - .1, v.max(0) + .1; hit |= i
            for _, j, y2, y3, e2 in rest:
                w = T[j].reshape(-1, 3)
                if e2.max() < .4 and y2 > top - .1 and abs(y3 - y0) < .06 and (w.min(0)[[0, 2]] > lo[[0, 2]]).all() and (w.max(0)[[0, 2]] < hi[[0, 2]]).all(): hit |= j
        out[m[hit]] = True
    return out
if __name__ == "__main__":
    import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]; from glbread import read_triangles; import handkit
    for f in ("chinatown", "chinatown-detail", "chinatown-detail-lite", "paeru-town"):
        P, C, G, N, nm, _ = read_triangles(os.path.join(sys.argv[1], f + ".glb")); o = picked("paeru", P, C, handkit.gov_all); T = P[o]; print(f, int(o.sum()))
        if o.any():
            for lo, hi in ((250, 280), (380, 400)): i = (T[:, 0, 0] > lo) & (T[:, 0, 0] < hi); print("  ", i.sum(), T[i].reshape(-1, 3).min(0).round(2) if i.any() else "", T[i].reshape(-1, 3).max(0).round(2) if i.any() else "", np.unique((T[i][:, :, 1].mean(1)).round(1), return_counts=True) if i.any() else "")
