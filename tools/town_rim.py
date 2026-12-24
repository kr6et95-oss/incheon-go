"""원래 장면 울타리(KEEP) 가장자리 바닥의 진짜 높이를 완성된 장면 GLB 에서 읽어, 동네 땅(make_town.py)이 틈·턱 없이 맞닿게 해요. (AI 생성 아님, 2026-12-24)
measure(울타리 다각형들, [glb 이름], 옛 이음 점 [[x, z, 높이]]) → 새 이음 점(2 m 마다), 테두리 rim(1 m 마다 [x, z, 높이|None] 고리들)
직접 부르기: python tools/town_rim.py songdo centralpark.glb  → tools/data/town_edge_songdo.json 의 pts · rim 을 다시 써요
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SKIP = ("people", "nowalk-far", "nowalk-view", "mover", "sign", "nowalk-harbor", "nowalk-city")


def ground(files):
    from glbread import read_triangles
    TT = []
    for g in files:
        R = read_triangles(os.path.join(HERE, "..", "assets", "walk", g)); P, nm, names = R[0], np.asarray(R[3]), R[4]; bad = np.array([any(w in (n or "") for w in SKIP) for n in names]) if len(names) else np.zeros(1, bool)
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); up = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > .34; ar = np.abs(n[:, 1]) > .04; TT.append(P[up & ar & ~bad[np.clip(nm, 0, len(bad) - 1)]])
    return np.concatenate(TT)


def asphalt(KP, files, mark=4, step=1.5):
    """울타리 가장자리에서 원래 장면의 새까만 새 아스팔트(표 mark)가 끊기는 자리 [[x, z]…]: 동네 찻길이 그 빛깔에서 시작해 서서히 제 빛깔이 되게 해요"""
    from glbread import read_triangles
    from shapely import STRtree, polygons, points
    TT, AA = [], []
    for g in files:
        R = read_triangles(os.path.join(HERE, "..", "assets", "walk", g)); C = np.asarray(R[1])[:, 0]; n = np.cross(R[0][:, 1] - R[0][:, 0], R[0][:, 2] - R[0][:, 0]); m_ = (((C[:, 3] == mark) & (C[:, :3].max(1) < 40) | (C[:, 3] == 255) & (C[:, :3].max(1) < 31) & (C[:, :3].min(1) > 11) & (np.ptp(C[:, :3].astype(int), axis=1) < 9)) & (np.abs(n[:, 1]) > .8 * np.linalg.norm(n, axis=1))); TT.append(R[0][m_]); AA.append(C[m_, 3] == mark)
    T = np.concatenate(TT); A4 = np.concatenate(AA); tr = STRtree(polygons(T[:, :, [0, 2]])); P = np.array([k.boundary.interpolate(s).coords[0] for k in KP for s in np.arange(0, k.boundary.length, step)]); qi, ti = tr.query(points(P), predicate="dwithin", distance=2.2); K_ = np.zeros(len(P)); np.maximum.at(K_, qi, 1.0 * (A4[ti])); hit = np.unique(qi); return np.c_[P[hit], K_[hit]]      # 셋째 값: 1 = 공원 새 아스팔트(새까만 것), 0 = 옛 장면 큰길


def measure(KP, files, old, smooth=True):
    from shapely import STRtree, polygons, dwithin, points
    from shapely.geometry import Point
    from shapely.ops import unary_union
    T = ground(files); B = unary_union([k.boundary for k in KP]); g = polygons(T[:, :, [0, 2]]); near = dwithin(g, B, 3.); T, g = T[near], g[near]; tr = STRtree(g); old = np.array([p[:3] for p in old], float)
    def H(x, z):
        r = []
        for k in tr.query(Point(x, z), predicate="intersects"):
            a, b, c = T[k]; d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(d) < 1e-9: continue
            u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d; r.append(float(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])))
        return r
    def at(L, s, K, ref):
        q, q2 = L.interpolate(s), L.interpolate((s + .2) % L.length); d = np.array([q2.x - q.x, q2.y - q.y]); d /= np.linalg.norm(d) + 1e-9
        for o in (.05, .15, .35, .8, 1.3, 1.9):
            for sg in (1, -1):
                x, z = q.x - d[1] * o * sg, q.y + d[0] * o * sg
                if K.contains(Point(x, z)):
                    r = [v for v in H(x, z) if abs(v - ref) < 2.6]              # 다리·지붕처럼 옛 이음 높이와 동떨어진 면은 빼요
                    if r: lo = min(r, key=lambda v: abs(v - ref)); return max(v for v in r if abs(v - lo) < .6)
        return None
    pts, rim, miss = [], [], 0
    for K in KP:
        for L in [K.exterior] + list(K.interiors):
            m = max(3, int(L.length)); row = []
            for a in range(m):
                q = L.interpolate(L.length * a / m); ref = old[int(np.hypot(old[:, 0] - q.x, old[:, 1] - q.y).argmin()), 2]; y = at(L, L.length * a / m, K, ref); row.append([round(q.x, 2), round(q.y, 2), None if y is None else round(y, 3)]); miss += y is None
                if a % 2 == 0: pts.append([round(q.x, 2), round(q.y, 2), round(float(ref if y is None else y), 3)])
            rim.append(row)
    if smooth:                                                               # 다리 옆 축대처럼 한 점만 튀는 높이는 이웃 가운데 값으로(동네 땅이 뾰족하게 솟지 않게)
        A = np.array(pts); h = A[:, 2].copy()
        for i in range(len(A)):
            w = [j for j in range(i - 3, i + 4) if 0 <= j < len(A) and np.hypot(*(A[j, :2] - A[i, :2])) < 12]; md = np.median(A[w, 2]); h[i] = md if abs(A[i, 2] - md) > .45 else A[i, 2]
        pts = [[p[0], p[1], round(float(v), 3)] for p, v in zip(pts, h)]
    D = [abs(p[2] - old[int(np.hypot(old[:, 0] - p[0], old[:, 1] - p[1]).argmin()), 2]) for p in pts]; print("rim", sum(map(len, rim)), "missed", miss, "pts", len(pts), "moved", np.round(np.percentile(D, [50, 90, 99, 100]), 2), flush=True)
    return pts, rim



def gaps(KP, files, cs=.5):
    """울타리 안인데 땅이 없는 자리를 찾아 [x0, z0, x1, z1, 높이…] 네모들로 돌려줘요(make_town.py 가 풀밭으로 메워요).
    기와지붕·처마만 있고 그 밑에 바닥이 없는 자리도 땅이 없는 것으로 봐요: 문살 사이나 축대 틈으로 땅속이 비쳐 보이던 것(2026-12-24)"""
    import shapely
    from glbread import read_triangles
    from shapely.ops import unary_union
    from scipy.ndimage import minimum_filter, distance_transform_edt, uniform_filter, binary_erosion
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    U = unary_union(KP); bx, bz, x1, z1 = U.bounds; bx -= 2; bz -= 2; W, H = int((x1 - bx + 2) / cs), int((z1 - bz + 2) / cs); lo = np.full(W * H, 9e9)
    for g in files:
        R = read_triangles(os.path.join(HERE, "..", "assets", "walk", g)); P = R[0]; nm = np.asarray(R[3]); bad = np.array([any(w in (n or "") for w in SKIP) for n in R[4]]) if len(R[4]) else np.zeros(1, bool); P = P[~bad[np.clip(nm, 0, len(bad) - 1)]]
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[(np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > .25)]; e = np.max([np.hypot(P[:, a, 0] - P[:, b, 0], P[:, a, 2] - P[:, b, 2]) for a, b in ((0, 1), (1, 2), (2, 0))], 0); k = np.clip(np.ceil(e / (cs * .6)), 1, 260).astype(int); k = np.where(k > 12, np.ceil(k / 8) * 8, k).astype(int)
        for q in np.unique(k):
            T = P[k == q]; u, v = np.meshgrid(np.arange(q + 1) / q, np.arange(q + 1) / q); m = u + v < 1 + 1e-9; u, v = u[m], v[m]
            for a in range(0, len(T), max(1, 2000000 // len(u))):
                t = T[a:a + max(1, 2000000 // len(u))]; p = t[:, None, 0] + u[None, :, None] * (t[:, None, 1] - t[:, None, 0]) + v[None, :, None] * (t[:, None, 2] - t[:, None, 0]); p = p.reshape(-1, 3); ii, jj = ((p[:, 0] - bx) / cs).astype(int), ((p[:, 2] - bz) / cs).astype(int); ok = (ii >= 0) & (jj >= 0) & (ii < W) & (jj < H); np.minimum.at(lo, jj[ok] * W + ii[ok], p[ok, 1])
    lo = lo.reshape(H, W); X, Z = np.meshgrid(np.arange(W) * cs + bx + cs / 2, np.arange(H) * cs + bz + cs / 2); shapely.prepare(U); ins = shapely.contains_xy(U, X.ravel(), Z.ravel()).reshape(H, W); none = lo > 8e9; f = np.where(none, 9e9, lo); mn = minimum_filter(f, 27); low = ~none & (f - mn < .7)
    I = np.arange(W * H).reshape(H, W); E = []
    for a, b, fa, fb in ((I[:, :-1], I[:, 1:], f[:, :-1], f[:, 1:]), (I[:-1], I[1:], f[:-1], f[1:])): k = (np.abs(fa - fb) < .8) & (fa < 8e9) & (fb < 8e9); E.append(np.stack([a[k], b[k]], 1))
    E = np.concatenate(E); nc, lb = connected_components(coo_matrix((np.ones(len(E), bool), (E[:, 0], E[:, 1])), shape=(W * H, W * H)), directed=False); sz = np.bincount(lb); sd = np.bincount(lb, weights=low.ravel()); gd = ((sz * cs * cs > 500) | (sd > .2 * sz)) & (sz > 5); grd = gd[lb].reshape(H, W) & ~none
    need = ins & ~grd; d, (jy, ix) = distance_transform_edt(~grd, return_indices=True); y = f[jy, ix]; far = d * cs > 14; need &= ~far; y = np.where(grd, f, y); out = []; ys = uniform_filter(np.where(np.isfinite(y) & (y < 8e9), y, 0), 5); ys = np.minimum(ys, y) - .07
    from scipy.ndimage import binary_dilation, label
    lb2, n2 = label(need); s2 = np.bincount(lb2.ravel()); need &= s2[lb2] > 1; grow = binary_dilation(need, np.ones((3, 3))) & ins
    for j in range(H):                                                        # 옆으로 이어진 칸은 4 m 까지 한 장으로
        r = np.flatnonzero(grow[j])
        if not len(r): continue
        for g in np.split(r, np.flatnonzero(np.diff(r) > 1) + 1):
            for a in range(0, len(g), 8): c = g[a:a + 8]; out.append([round(bx + c[0] * cs, 2), round(bz + j * cs, 2), round(bx + (c[-1] + 1) * cs, 2), round(bz + (j + 1) * cs, 2)] + [round(float(ys[min(H - 1, j + dj), min(W - 1, i)]), 2) for dj, i in ((0, c[0]), (0, c[-1] + 1), (1, c[-1] + 1), (1, c[0]))])
    print("bare ground", int(need.sum() * cs * cs), "m2 of", int(ins.sum() * cs * cs), "quads", len(out), "left (too far)", int((ins & ~grd & far).sum() * cs * cs), flush=True)
    return out


if __name__ == "__main__":
    from shapely.geometry import Polygon, Point
    name = sys.argv[1]; F = os.path.join(HERE, "data", f"town_edge_{name}.json"); E = json.load(open(F)); KP = [Polygon(k[0], k[1:]).buffer(0) for k in E["keep"]]; pts, rim = measure(KP, sys.argv[2:], E["pts"])
    E["pts"], E["rim"] = pts + [p for p in E["pts"] if not any(k.boundary.distance(Point(p[0], p[1])) < 3 for k in KP)], rim; json.dump(E, open(F, "w"), separators=(",", ":"))
