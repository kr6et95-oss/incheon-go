"""겹친 바닥 걷기(2027-01-01): 거의 같은 높이에 두 겹으로 깔린 바닥(길과 색 포장, 포장과 줄)은 엎치락뒤치락해서 톱니처럼 뚫고 나와요.
아래에 있어야 할 겹을 위 겹의 모양대로 도려내서 한 겹만 남겨요. 들어 올리지 않으니 줄·글씨가 묻히지 않아요.
  OB=/tmp/ob2 python3 -B tools/hand/undouble.py paeru        go → tools/data/undouble_<장면>.json 에 한 차례 덧붙이고 바로 적용(자료는 tools/check/dump_all.mjs 로 먼저 꺼내요)
  python3 -B tools/hand/undouble.py paeru apply              → assets/walk 의 모형들에 적용(모형을 다시 지은 뒤에도 이것만 하면 돼요: 없는 세모는 건너뛰어요)"""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); sys.path.insert(0, os.path.join(HERE, "..", "check")); sys.path.insert(0, os.path.join(HERE, ".."))
FILES = dict(paeru=["chinatown", "chinatown-detail", "chinatown-detail-lite", "paeru-town", "paeru-hand"])
out = lambda s: os.path.join(HERE, "..", "data", f"undouble_{s}.json")
# 손으로 고른 자리: (x, z, 반지름, 이 높이까지) 그 안에서 단단한 것(계단·단·경사로)을 뚫고 올라온 흙·풀·포장을 걷어요
# (x, z, 반지름, 단단한 것의 이름 조각, 그 빛깔 또는 None, 걷을 것의 이름 조각, 위로 이만큼까지)
POKES = dict(paeru=[(255.5, 239.5, 9, "town-solid-c6", (7, 42, 20), "town-land", .25),          # 차고의 초록 바닥
    (127, 216.2, 8, "town-solid-c7", (177, 181, 179), "town-land", .35),                          # 경사로
    (308.5, -2.4, 4, "chinatown-walk-3", (149, 158, 138), (30, 45, 12), .5),                     # 공원 계단참 가장자리를 덮은 풀
    (411.3, -150, 11, "town-land-rim", (150, 140, 124), (58, 84, 17), .3),                      # 일방통행길 옹벽 뒤의 돌띠를 덮은 풀
    (581, 152.7, 14, "town-solid-6", None, "town-land", .3), (603, 198.5, 12, "town-solid-6", None, "town-land", .3)])      # 학교 응원석의 계단을 뚫고 나온 풀
# 통째로 뗄 세모(가운데 점): 경사로 위로 삐져나온 이음매 벽, 보도에 남은 풀 조각
CUTS = dict(paeru=[[126.514, 4.45, 216.786], [126.787, 4.531, 216.351], [126.774, 4.606, 216.372], [127.334, 4.834, 215.48], [127.288, 4.812, 215.553], [97.615, .105, 273.596], [97.783, .186, 273.848]])
# 경계석·덮개 조각(assets/walk/edges)을 걷을 도형과, 새로 이을 경계석 줄([종류…], [[x, z, 왼쪽 높이, 오른쪽 높이], …])
EDGES = dict(paeru=dict(wipe=[[(405.0, 304.95), (405.5, 305.3), (407.2, 306.4), (407.48, 306.56), (407.58, 306.44), (411.1, 300.95), (410.75, 300.4), (409.3, 299.4), (405.5, 301.5)],
    [(121.1, 283.0), (122.5, 283.0), (122.5, 284.7), (121.1, 284.7)], [(308.2, -4.1), (310.35, -4.1), (310.35, -.8), (308.2, -.8)], [(34, -3.4), (47.6, -3.4), (47.6, .8), (34, .8)]], q=[[(96.6, 272.8), (98.1, 272.8), (98.1, 274.6), (96.6, 274.6)]],      # 마당에 삐져나온 풀 조각, 계단참 옆의 깨진 조각
    line=[([0, 1, 2, 0], [[407.51, 306.5, 6.52, 6.52], [407.2, 306.31, 6.512, 6.512], [405.5, 305.24, 6.47, 6.47], [405.08, 305.01, 6.46, 6.46]])]))
def edges(s, gone=()):
    import numpy as np, shapely
    from edge_file import lines, save
    if s not in EDGES: return
    J, L = lines(s); out = []; cut = qn = 0; W = [shapely.Polygon(w) for w in EDGES[s]["wipe"]]; new = EDGES[s]["line"]; enc = lambda a: np.vstack([np.round(a[:1] / [.01, .01, .002, .002]), np.diff(np.round(a / [.01, .01, .002, .002]), axis=0)]).astype(int).reshape(-1).tolist()
    for k, a, raw in L:
        m = np.zeros(len(a), bool)
        if k[0] in (0, 1) and not any(len(a) == len(v) and np.abs(a - np.array(v)).max() < .02 for _, v in new):
            for w in W: m |= shapely.contains_xy(w, a[:, 0], a[:, 1])
        if not m.any(): out.append((k, a, raw)); continue
        cut += int(m.sum()); i = 0
        while i < len(a):
            if m[i]: i += 1; continue
            j = i
            while j < len(a) and not m[j]: j += 1
            if j - i > 1: out.append(([k[0], k[1], k[2], 0, *k[4:]], a[i:j], enc(a[i:j])))
            i = j
    have = lambda v: any(len(a) == len(v) and np.abs(a - np.array(v)).max() < .02 for _, a, _ in L); out += [(k, np.array(v), enc(np.array(v, float))) for k, v in new if not have(v)]; Q = []
    from scipy.spatial import cKDTree; K = cKDTree(np.array(gone)) if len(gone) else None
    for f in J["q"]:
        P = np.array(f[4:]).reshape(-1, 3).cumsum(0); T = P.reshape(-1, 3, 3); c = T.mean(1) * [.01, .002, .01]; m = np.zeros(len(T), bool)
        for w in W + [shapely.Polygon(v) for v in EDGES[s].get("q", ())]: m |= shapely.contains_xy(w, c[:, 0], c[:, 2])
        if K is not None: m |= K.query(c, distance_upper_bound=.008)[0] < .008
        if m.any(): qn += int(m.sum()); P = T[~m].reshape(-1, 3); f = f[:4] + (np.vstack([P[:1], np.diff(P, axis=0)]).astype(int).reshape(-1).tolist() if len(P) else [])
        if len(f) > 4: Q.append(f)
    J["q"] = Q; save(s, J, out); print("경계 줄에서 걷은 점", cut, "덮개 조각", qn)
def covers(g, s):
    """경계를 덮으려고 깔았던 아스팔트 조각(edges 의 q) 가운데 붉은 포장·차선 위를 덮은 것 → 그 세모의 가운데 점들"""
    import numpy as np, shapely
    from edge_file import lines
    J, _ = lines(s); up = np.flatnonzero(g.N[:, 1] > .6); tr = shapely.STRtree(shapely.polygons(np.concatenate([g.T[up][:, :, [0, 2]], g.T[up][:, :1, [0, 2]]], 1))); T = [(np.array(f[4:]).reshape(-1, 3).cumsum(0) * [.01, .002, .01]).reshape(-1, 3, 3) for f in J["q"] if f[3] == 255 and max(f[:3]) < 26]
    if not T: return []
    T = np.concatenate(T); B = np.array([[.34, .33, .33], [.8, .1, .1], [.1, .8, .1], [.1, .1, .8]]); P = (B @ T).reshape(-1, 3); a, b = tr.query(shapely.points(P[:, [0, 2]]), predicate="intersects"); t = g.T[up[b]]; p = P[a]; d = (t[:, 1, 2] - t[:, 2, 2]) * (t[:, 0, 0] - t[:, 2, 0]) + (t[:, 2, 0] - t[:, 1, 0]) * (t[:, 0, 2] - t[:, 2, 2]); d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    u = ((t[:, 1, 2] - t[:, 2, 2]) * (p[:, 0] - t[:, 2, 0]) + (t[:, 2, 0] - t[:, 1, 0]) * (p[:, 2] - t[:, 2, 2])) / d; v = ((t[:, 2, 2] - t[:, 0, 2]) * (p[:, 0] - t[:, 2, 0]) + (t[:, 0, 0] - t[:, 2, 0]) * (p[:, 2] - t[:, 2, 2])) / d; y = u * t[:, 0, 1] + v * t[:, 1, 1] + (1 - u - v) * t[:, 2, 1]; k = np.flatnonzero(np.abs(p[:, 1] - y) < .07); k = k[np.argsort(y[k])]; who = np.full(len(P), -1); who[a[k]] = up[b[k]]; w = who.reshape(-1, 4); C = g.C[np.maximum(w, 0)].astype(int)
    m = (w >= 0).all(1) & ((C[:, :, :3].max(2) > 45) & (C[:, :, 3] == 255)).any(1); print("칠을 덮은 아스팔트 조각", int(m.sum())); return T[m].mean(1).round(4).tolist()
def apply(s, only=None):
    mo = next(p for p in ("/home/claude/mo/package.json", "/home/claude/gt/package.json") if os.path.exists(p))
    import re, tempfile
    for n, q in enumerate(json.load(open(out(s)))["passes"] if not only else [only]):                 # 한 번 도려낸 뒤 다시 찾은 것이 다음 차례예요
        t = os.path.join(tempfile.gettempdir(), f"undouble_{os.getpid()}.json"); json.dump(q, open(t, "w"))
        for f in FILES[s]: r = subprocess.run(["node", os.path.join(HERE, "..", "mend_glb.mjs"), os.path.join(ROOT, "assets", "walk", f + ".glb"), t], capture_output=True, text=True, env={**os.environ, "MO": mo}); m = re.search(r"도려낸 세모 (\d+) / (\d+).*?뗀 세모 (\d+)", r.stdout); print(n, f, m.groups() if m else r.stderr[-400:])
        os.remove(t)
    edges(s, [v for q in (json.load(open(out(s)))["passes"] if not only else [only]) for v in q.get("q", ())])
def find(s, dens=16):
    import numpy as np, shapely, re
    from shapely.ops import unary_union
    from flicker import flick
    from objects import Ob
    from scipy.spatial import cKDTree
    g, S, w1, w2, gap, fl, n = flick(s, dens=dens, near=.05); K = cKDTree(g.R[:, [0, 2]]); q = K.query_ball_point(S[:, :2], 2.5); h = np.array([np.abs(g.R[a, 1] - S[k, 2]).min() if a else 9 for k, a in enumerate(q)]); m = h < 1.2; S, w1, w2, gap, fl = S[m], w1[m], w2[m], gap[m], fl[m]
    a, b = g.comp[w1], g.comp[w2]; lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo.astype(np.int64) * g.nc + hi; u, inv, c = np.unique(key, return_inverse=True, return_counts=True); up = np.bincount(inv, (a == lo).astype(float)) / c; mx = np.zeros(len(u)); np.maximum.at(mx, inv, gap)
    # 두 면의 기울기 차이: 나란한 겹만(비탈에 박힌 평평한 단은 겹친 게 아니라 만나는 것이에요)
    dot = np.einsum("ij,ij->i", g.N[w1], g.N[w2]); ang = np.bincount(inv, np.degrees(np.arccos(np.clip(dot, -1, 1)))) / c; first = np.full(g.nc, -1); first[g.comp[::-1]] = np.arange(g.n)[::-1]; old = lambda k: "chinatown-walk" in g.names[g.M[first[k]]][0]; ok = (c >= 3) & ((mx < .017) | (ang < .9) | np.array([old(int(k // g.nc)) and old(int(k % g.nc)) and min(g.area[int(k // g.nc)], g.area[int(k % g.nc)]) < 40 for k in u])); beat = {}      # 옛 모형(chinatown.glb)은 높이 눈금이 1.4 cm 라 얇은 줄이 길에 자주 묻혀요
    for i in np.flatnonzero(ok):
        x, y = int(u[i] // g.nc), int(u[i] % g.nc); f = up[i]; w = x if f >= .62 else y if f <= .38 else (x if g.area[x] < g.area[y] else y); dk = [g.C[first[v], :3].max() < 26 and old(v) for v in (x, y)]; w = y if dk[0] and not dk[1] else x if dk[1] and not dk[0] else w; l = y if w == x else x; beat.setdefault(l, {})[w] = S[inv == i]
    print("겹친 조각 쌍", int(ok.sum()), "깎일 조각", len(beat)); flat = g.N[:, 1] > .8; by = {}; idx = np.flatnonzero(flat & np.isin(g.comp, [k for v in beat.values() for k in v])); order = {}
    for i in idx: by.setdefault(int(g.comp[i]), []).append(i)
    P2 = lambda T: shapely.polygons(np.concatenate([T[:, :, [0, 2]], T[:, :1, [0, 2]]], 1)); plane = lambda T: np.linalg.solve(np.c_[T[:, [0, 2]], np.ones(3)], T[:, 1]); res = []; tot = 0
    for l, W in beat.items():
        L = np.flatnonzero(flat & (g.comp == l)); H = cKDTree(np.concatenate(list(W.values()))[:, :2]); pl = P2(g.T[L]); near = shapely.STRtree(pl); hit = np.unique(near.query(shapely.buffer(shapely.points(H.data), 1.2), predicate="intersects")[1]) if not old(l) else np.arange(len(L)); L, pl = L[hit], pl[hit]
        J = np.array([i for w in W for i in by.get(w, [])]); 
        if not len(J): continue
        jp = P2(g.T[J]); tr = shapely.STRtree(jp); coarse = "chinatown-walk" in g.names[g.M[L[0]]][0]; dn = .014 if coarse else .004
        for i, p in zip(L, pl):
            if p.area < 1e-5: continue
            try: ci = plane(g.T[i])
            except np.linalg.LinAlgError: continue
            pb = p.buffer(.06, join_style=2); k = tr.query(pb, predicate="intersects"); use = []      # 옆 세모와 같은 자리에서 잘리게 둘레 6 cm 까지 함께 봐요(안 그러면 이웃과 맞닿은 줄에 실금이 나요)
            for j in k:
                o = jp[j].intersection(pb)
                if o.area < 1e-5: continue
                try: cj = plane(g.T[J[j]])
                except np.linalg.LinAlgError: continue
                e = o.centroid; d = (ci - cj) @ (e.x, e.y, 1)
                if abs(d) < (.056 if coarse else .034): use.append((jp[j], cj))
            if not use: continue
            U = unary_union([v.buffer(.003, join_style=2) for v, _ in use]); rest = p.difference(U.buffer(-.015, join_style=2)); pcs = []
            if p.intersection(U.buffer(-.022, join_style=2)).area < 3e-4: continue      # 이미 도려낸 가장자리(15 mm 겹침)는 다시 깎지 않아요
            for r in getattr(rest, "geoms", [rest]):
                if r.geom_type != "Polygon" or r.area < 4e-4: continue
                r = r.simplify(.002)
                for t in shapely.constrained_delaunay_triangles(r).geoms:
                    v = np.array(t.exterior.coords)[:3]
                    if t.area < 2e-5: continue
                    y = v @ ci[:2] + ci[2]
                    for e in range(3):
                        pt = shapely.Point(v[e])
                        if U.contains(pt): yw = [cj @ (*v[e], 1) for v_, cj in use if v_.distance(pt) < .004]; y[e] = min(y[e], min(yw) - dn) if yw else y[e]
                    V = np.c_[v[:, 0], y, v[:, 1]]; V = V if np.cross(V[1] - V[0], V[2] - V[0])[1] > 0 else V[::-1]; pcs.append([round(float(x), 4) for x in V.ravel()])
            nm = g.names[g.M[i]][0]; nm = next(x for x in nm.split("/") if re.match("chinatown-|town-", x)); res.append([nm, *[round(float(x), 4) for x in g.T[i].mean(0)], g.C[i].tolist(), pcs]); tot += len(pcs)
    tri = lambda i: g.T[i]; cen = g.T.mean(1); nmv = np.array([q[0] for q in g.names]); done = {(r[0], *r[1:4]) for r in res}
    for x, z, r, hard, col, soft, dy in POKES.get(s, ()):                       # 손으로 고른 자리
        near_ = flat & (np.hypot(cen[:, 0] - x, cen[:, 2] - z) < r + 40); hn = np.char.find(nmv, hard) >= 0; sn = np.char.find(nmv, soft if isinstance(soft, str) else "") >= 0; A = np.flatnonzero(near_ & hn[g.M] & (np.hypot(cen[:, 0] - x, cen[:, 2] - z) < r)); A = A if col is None else A[np.abs(g.C[A, :3].astype(int) - col).max(1) < 14]; B = np.flatnonzero(near_ & sn[g.M]); B = B if isinstance(soft, str) else B[np.abs(g.C[B, :3].astype(int) - soft).max(1) < 8]; ap = P2(g.T[A]); tr = shapely.STRtree(ap); pc = [plane(g.T[j]) for j in A]; cnt = 0
        for i, p in zip(B, P2(g.T[B])):
            if p.area < 1e-5: continue
            ci = plane(g.T[i]); use = []
            pb = p.buffer(.06, join_style=2)
            for j in tr.query(pb, predicate="intersects"):
                o = ap[j].intersection(pb)
                if o.area < 1e-5: continue
                v = shapely.get_coordinates(o); d = np.c_[v, np.ones(len(v))] @ (ci - pc[j])
                if d.max() > -.03 and d.min() < dy: use.append((ap[j], pc[j]))
            if not use: continue
            U = unary_union([v.buffer(.003, join_style=2) for v, _ in use])
            if p.intersection(U.buffer(-.022, join_style=2)).area < 3e-4: continue      # 이미 도려낸 가장자리(15 mm 겹침)는 다시 깎지 않아요
            rest = p.difference(U.buffer(-.015, join_style=2)); pcs = []
            for q_ in getattr(rest, "geoms", [rest]):
                if q_.geom_type != "Polygon" or q_.area < 4e-4: continue
                for t in shapely.constrained_delaunay_triangles(q_.simplify(.002)).geoms:
                    v = np.array(t.exterior.coords)[:3]; y = v @ ci[:2] + ci[2]
                    for e in range(3):
                        pt = shapely.Point(v[e]); yw = [cj @ (*v[e], 1) for v_, cj in use if v_.distance(pt) < .004] if U.contains(pt) else []; y[e] = min(y[e], min(yw) - .004) if yw else y[e]
                    V = np.c_[v[:, 0], y, v[:, 1]]; V = V if np.cross(V[1] - V[0], V[2] - V[0])[1] > 0 else V[::-1]; pcs.append([round(float(k), 4) for k in V.ravel()])
            n_ = next(k for k in g.names[g.M[i]][0].split("/") if re.match("chinatown-|town-", k)); q = [n_, *[round(float(k), 4) for k in g.T[i].mean(0)], g.C[i].tolist(), pcs]
            if (q[0], *q[1:4]) not in done: res.append(q); cnt += 1; tot += len(pcs)
        print("손으로 고른 자리", x, z, "깎은 세모", cnt)
    print("도려낼 세모", len(res), "남는 조각", tot); return {"carve": res, "cut": CUTS.get(s, []), "q": covers(g, s)}
if __name__ == "__main__":
    s = sys.argv[1]
    if "apply" in sys.argv: apply(s)
    else:                                                                       # 새로 찾은 것을 다음 차례로 덧붙여요("new" 면 처음부터)
        D = {"passes": []} if "new" in sys.argv or not os.path.exists(out(s)) else json.load(open(out(s))); q = find(s); D["passes"].append(q); json.dump(D, open(out(s), "w"), separators=(",", ":")); print("차례", len(D["passes"]))
        if "go" in sys.argv: apply(s, q)
