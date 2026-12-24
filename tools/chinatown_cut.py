"""차이나타운 장면에서 자세히 지은 곳만 남기는 울타리(다각형)와 도려내기. (AI 생성 아님, 2026-12-24)

처음 장면은 720 × 540 m 네모 안을 어림으로 채웠어요. 이제 둘레는 실제 지도의 길·건물로 짓는 동네(make_town.py paeru)가 이어받으니,
차이나타운 큰길·개항장 거리·자유공원·아트플랫폼·인천역처럼 자세히 만든 자리만 남기고, 어림 집과 빈 땅은 걷어 내요.
- keep(D, park, spots, signs, lod): 남길 자리. 간판이 걸린 가게와 조각 자리 둘레, 자세한 거리 다섯, 공원을 품고, 건물은 반으로 자르지 않아요.
- cut(M, K, lim): 메시에서 남길 자리 밖의 삼각형을 빼요. 바닥은 울타리 선을 따라 잘라 새 동네와 틈 없이 만나고, 차·화분 같은 작은 물건은 통째로 남기거나 빼요.
"""
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles as _tri

STREETS = ("차이나타운로44번길", "차이나타운로", "차이나타운로55번길", "신포로23번길", "신포로27번길")
# 어림으로 채운 뒷골목(문도 담도 없는 상자 집들): 둘레 동네가 실제 길을 따라 지어요. 차이나타운로 양옆 한 줄은 남겨요
DROP = [((-19, -176), (128, -176), (150, -40), (128, -20), (73, -20), (75, -78), (-19, -78))]
LIM = (-162., -162., 561., 382.)                       # 처음 장면의 네모
polys = lambda g: [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


def keep(D, park, spots, signs, lod, main, ring, east, sta=None, ways=(), own=(), street=17, sign=10, drop=DROP):
    """D 길 자료 · park 공원 · spots {이름: (x, y, z)} · signs [(x, z)] · lod [[바닥 네모, …]] · main 역 앞 큰길 선 · ring (x, z, r) 로터리 · east 홍예문 쪽 이음 · sta 인천역 승강장(둘째 선로와 서쪽 승강장까지 통째로) · ways [(길 가운데 선, 반너비)] 자른 선이 길을 세로로 가르지 않게 · own [다각형] 본떠 지은 이름난 건물과 마당은 통째로"""
    st = unary_union([LineString(r["pts"]).buffer(street) for r in D["roads"] if r["name"] in STREETS])
    sp = unary_union([Point(v[0], v[2]).buffer(24) for v in spots.values() if v[0] < 556])
    sn = unary_union([Point(p).buffer(sign) for p in signs]).buffer(9).buffer(-9)
    big = unary_union([LineString(main).buffer(15.5), Point(*ring[:2]).buffer(ring[2])])
    k = unary_union([st, sp, sn, big, park.buffer(7), box(-104, -78, -30, 14)]).intersection(box(*LIM)).buffer(10).buffer(-16).buffer(6)
    solid = lambda g: Polygon(g.exterior, [i for i in g.interiors if Polygon(i).buffer(-9).area > 500])      # 안쪽의 넓은 빈터도 새 동네가 채워요
    k = solid(max(polys(k), key=lambda g: g.area))
    k = unary_union([k] + [Polygon(o).buffer(0) for o in own])
    main_ = unary_union([LineString(r["pts"]).buffer(18.5) for r in D["roads"] if r["name"] == "차이나타운로" and any(abs(p[0] - 143) < 2 and abs(p[1] + 28) < 2 for p in r["pts"])])
    for q in drop: k = k.difference(Polygon(q).difference(main_).buffer(-3).buffer(3))
    # 로터리에서 남동쪽으로 가는 큰길은 새 동네가 통째로 그려요
    rd = [LineString(r["pts"]) for r in D["roads"] if r["name"] == "제물량로"]
    rd = unary_union([g.difference(Point(*ring[:2]).buffer(ring[2] + 3)).intersection(box(20, 236, 700, 700)) for g in rd]).buffer(9.5, cap_style=2)
    k = k.difference(rd)
    k = k.difference(box(-90, -170, -24, -140))           # 북쪽 끝에서 비스듬히 잘리던 큰길도 새 동네가 이어 그려요
    add, sub = [], []                                  # 울타리 선이 길을 따라 나란히 지나면: 가운데 선이 안쪽이면 길을 통째로 품고, 바깥쪽이면 통째로 내줘요(보도와 울타리가 도중에 끊기지 않게)
    for P, hw in ways:
        L = LineString(P); n = int(L.length / 1.5)
        if n < 4: continue
        pt = [L.interpolate(L.length * i / n) for i in range(n + 1)]; ins = [k.contains(p) for p in pt]; nr = [k.boundary.distance(p) < hw for p in pt]
        for want, acc in ((True, add), (False, sub)):
            i = 0
            while i <= n:
                if nr[i] and ins[i] == want:
                    j = i
                    while j < n and nr[j + 1] and ins[j + 1] == want: j += 1
                    if (j - i) * L.length / n > hw * 2 + 5: a_, b_ = max(0, i - 2), min(n, j + 2); acc.append(LineString([(p.x, p.y) for p in pt[a_:b_ + 1]]).buffer(hw + .3, cap_style=2, join_style=1))
                    i = j + 1
                else: i += 1
    print("ways kept whole", len(add), [tuple(round(v) for v in g.centroid.coords[0]) for g in add], "given away", len(sub), [tuple(round(v) for v in g.centroid.coords[0]) for g in sub])
    k = unary_union([k.difference(unary_union(sub).difference(unary_union([sp.buffer(-12), park.buffer(2)])))] + add) if sub or add else k; k = solid(max(polys(k), key=lambda g: g.area))
    for q in lod:                                      # 건물은 통째로 남기거나 통째로 빼요
        b = Polygon(q[0]).buffer(0)
        if not b.is_valid or b.area < 4 or not k.boundary.intersects(b.buffer(1.6)): continue
        k = k.union(b.buffer(1.7, join_style=2)) if k.intersection(b).area > b.area * .5 else k.difference(b.buffer(1.2, join_style=2))
    k = solid(max(polys(k.buffer(-1.6).buffer(2.4).buffer(-.8)), key=lambda g: g.area)).simplify(.35)
    k = max(polys(unary_union([k] + ([east] if not east.is_empty else []) + ([sta] if sta is not None else []))), key=lambda g: g.area)
    return k.difference(box(560.0, -400, 700, 900))


def whole(k, more):
    """본 울타리와 홍예문 쪽 조각들을 합친 남길 자리(다각형 여럿일 수 있어요). 맞닿은 실틈은 메워요"""
    g = unary_union([k] + [Polygon(q).buffer(0) for q in more]).buffer(.4, join_style=2).buffer(-.4, join_style=2)
    return shapely.set_precision(unary_union([Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 60]) for p in polys(g) if p.area > 100]), .01)


def write(K, fn):
    import json
    rr = lambda L: [[round(float(a), 2), round(float(b), 2)] for a, b in L.coords[:-1]]; P = sorted(polys(K), key=lambda g: -g.area)
    json.dump({"out": rr(P[0].exterior), "in": [rr(i) for i in P[0].interiors], "more": [[rr(p.exterior)] + [rr(i) for i in p.interiors] for p in P[1:]]}, open(fn, "w"), separators=(",", ":"))


def read(fn):
    import json
    d = json.load(open(fn)); return unary_union([Polygon(d["out"], d["in"]).buffer(0)] + [Polygon(q[0], q[1:]).buffer(0) for q in d.get("more", [])])


def _clip(P, C, T, K):
    """울타리 선에 걸친 삼각형을 잘라, 안쪽 조각만 새 삼각형으로"""
    np_, nc_, ni_ = [], [], []; n0 = 0
    for t in T:
        a, b, d = P[t]; ca, cb, cd = C[t]; g = Polygon([(a[0], a[2]), (b[0], b[2]), (d[0], d[2])])
        det = (b[0] - a[0]) * (d[2] - a[2]) - (d[0] - a[0]) * (b[2] - a[2])
        if g.area < 1e-6: continue
        for q in polys(g.intersection(K)):
            if q.area < 1e-4: continue
            for s in _tri(q).geoms:
                v = np.array(s.exterior.coords[:3]); u = ((v[:, 0] - a[0]) * (d[2] - a[2]) - (d[0] - a[0]) * (v[:, 1] - a[2])) / det; w = ((b[0] - a[0]) * (v[:, 1] - a[2]) - (v[:, 0] - a[0]) * (b[2] - a[2])) / det
                pp = a + u[:, None] * (b - a) + w[:, None] * (d - a); cc = ca + u[:, None] * (cb - ca) + w[:, None] * (cd - ca)
                if ((v[1, 0] - v[0, 0]) * (v[2, 1] - v[0, 1]) - (v[2, 0] - v[0, 0]) * (v[1, 1] - v[0, 1])) * det < 0: pp, cc = pp[::-1], cc[::-1]
                np_.append(pp); nc_.append(cc); ni_.append([n0, n0 + 1, n0 + 2]); n0 += 3
    return (np.concatenate(np_), np.concatenate(nc_), np.array(ni_)) if np_ else (np.zeros((0, 3)), np.zeros((0, C.shape[1])), np.zeros((0, 3), int))


def _walls(P, I):
    """서 있는 삼각형들을 맞닿은 것끼리 묶어요: (삼각형 번호, 덩어리 번호, 덩어리 수, 넓이)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    A, B, D = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(B - A, D - A); ln = np.linalg.norm(n, axis=1) + 1e-12; T = np.flatnonzero((np.abs(n[:, 1]) / ln < .5) & (ln > .05))
    q = np.round(P[I[T]].reshape(-1, 3) / .03).astype(np.int64); _, vid = np.unique(q, axis=0, return_inverse=True); vid = vid.reshape(-1, 3); N = vid.max() + 1
    g = coo_matrix((np.ones(len(T) * 2, np.int8), (np.r_[vid[:, 0], vid[:, 1]], np.r_[vid[:, 1], vid[:, 2]])), shape=(N, N)); nl, lab = connected_components(g, directed=False)
    return T, lab[vid[:, 0]], nl, ln[T] / 2


def seal(M, K, longest=130.):
    """울타리에 걸친 건물·담을 찾아, 많이 들어온 것은 울타리를 넓혀 통째로 품고 조금 걸친 것은 통째로 내줘요. (벽의 세모 하나만 빠져 구멍이 나지 않게)"""
    P, I = np.asarray(M.p, float), np.asarray(M.i, np.int64).reshape(-1, 3); T, lab, nl, ar = _walls(P, I); shapely.prepare(K)
    X = P[I[T]][:, :, [0, 2]]; inn = shapely.contains_xy(K, X[:, :, 0].ravel(), X[:, :, 1].ravel()).reshape(-1, 3).mean(1); lo = np.full((nl, 2), 1e9); hi = np.full((nl, 2), -1e9)
    for k in range(3): np.minimum.at(lo, lab, X[:, k]); np.maximum.at(hi, lab, X[:, k])
    w = np.bincount(lab, ar, nl); wi = np.bincount(lab, ar * inn, nl); f = wi / np.maximum(w, 1e-9); od = np.argsort(lab, kind="stable"); st = np.searchsorted(lab[od], np.arange(nl + 1)); add, sub, log = [], [], []
    for c in np.flatnonzero((f > .003) & (f < .997) & (w > 3) & ((hi - lo).max(1) < longest)):
        t = od[st[c]:st[c + 1]]; S = shapely.linestrings(np.round(X[t][:, [0, 1, 2, 0]], 2)); g = shapely.union_all(shapely.buffer(S, .3, cap_style="square", quad_segs=1)); g = unary_union([Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 1500]) for p in polys(g)])
        (add if f[c] >= .5 else sub).append(g); log.append((round(float(f[c]), 2), round(g.area), tuple(round(v) for v in g.centroid.coords[0])))
    if sub: K = K.difference(unary_union(sub))
    if add: K = unary_union([K] + add)
    K = unary_union([Polygon(p.exterior, [i for i in p.interiors if Polygon(i).area > 6]) for p in polys(K.buffer(.35, join_style=2).buffer(-.35, join_style=2)) if p.area > 100]); print("walls crossing the fence: kept", len(add), "given away", len(sub), sorted(log, key=lambda v: -v[1])[:60])
    return shapely.set_precision(K, .01)


def _clipv(P, C, T, K):
    """울타리 선에 걸친 큰 벽 세모를 벽면 위에서 잘라, 안쪽 조각만 남겨요"""
    np_, nc_, ni_ = [], [], []; n0 = 0
    for t in T:
        V, c = P[t], C[t]; e = V[[1, 2, 0]] - V; h = np.hypot(e[:, 0], e[:, 2]); k = int(h.argmax())
        if h[k] < 1e-4: continue
        d = np.array([e[k, 0], e[k, 2]]) / h[k]; o = V[k, [0, 2]]; u = (V[:, [0, 2]] - o) @ d; a, b = o + d * u.min(), o + d * u.max(); L = LineString([a, b]).intersection(K); g0 = Polygon(np.c_[u, V[:, 1]])
        if g0.area < 1e-6: continue
        M2 = np.linalg.inv(np.c_[np.c_[u, V[:, 1]], np.ones(3)].T)
        for s in ([L] if L.geom_type == "LineString" else list(getattr(L, "geoms", []))):
            if s.geom_type != "LineString" or s.length < .02: continue
            x = sorted((np.array(s.coords)[[0, -1]] - o) @ d)
            for q in polys(g0.intersection(box(x[0], V[:, 1].min() - 1, x[1], V[:, 1].max() + 1))):
                for r in _tri(q).geoms:
                    v = np.array(r.exterior.coords[:3]); W = (M2 @ np.c_[v, np.ones(3)].T).T; pp, cc = W @ V, W @ c
                    if np.cross(pp[1] - pp[0], pp[2] - pp[0]) @ np.cross(V[1] - V[0], V[2] - V[0]) < 0: pp, cc = pp[::-1], cc[::-1]
                    np_.append(pp); nc_.append(cc); ni_.append([n0, n0 + 1, n0 + 2]); n0 += 3
    return (np.concatenate(np_), np.concatenate(nc_), np.array(ni_)) if np_ else (np.zeros((0, 3)), np.zeros((0, C.shape[1])), np.zeros((0, 3), int))

def cut(M, K, name=""):
    P, C, I = np.asarray(M.p, float), np.asarray([v[:3] for v in M.c] if not isinstance(M.c, np.ndarray) else M.c, float), np.asarray(M.i, np.int64).reshape(-1, 3)
    shapely.prepare(K); inv = shapely.contains_xy(K, P[:, 0], P[:, 2]); it = inv[I]; al = it.all(1); an = it.any(1)
    A, B, D = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(B - A, D - A); ln = np.linalg.norm(n, axis=1) + 1e-12; flat = np.abs(n[:, 1]) / ln > .8; size = np.maximum.reduce([np.linalg.norm(B - A, axis=1), np.linalg.norm(D - B, axis=1), np.linalg.norm(A - D, axis=1)])
    cen = (A + B + D) / 3; cin = shapely.contains_xy(K, cen[:, 0], cen[:, 2]); keep_ = al.copy()
    # 안팎에 걸친 긴 바닥은 꼭짓점이 모두 밖이어도 울타리 안을 지날 수 있어요
    far = ~an & (size > 6) & flat
    if far.any(): f = np.flatnonzero(far); g = shapely.polygons(np.stack([A[f][:, [0, 2]], B[f][:, [0, 2]], D[f][:, [0, 2]]], 1)); an[f] = shapely.intersects(K, g)
    st = an & ~al; ground = st & flat & (size > .9); other = st & ~ground
    # 작은 물건(차·화분·표지): 울타리 가까이의 서 있는 것들을 칸으로 묶어 덩어리마다 한꺼번에
    near = np.flatnonzero(shapely.dwithin(shapely.points(cen[:, 0], cen[:, 2]), K.boundary, 9.) & ~(flat & (size > .9)))
    if len(near):
        from scipy.ndimage import label
        s = .45; o = cen[near][:, [0, 2]].min(0) - 1; ij = ((cen[near][:, [0, 2]] - o) / s).astype(int); G = np.zeros(ij.max(0) + 3, bool); G[ij[:, 0] + 1, ij[:, 1] + 1] = True
        L, nl = label(G, np.ones((3, 3))); lb = L[ij[:, 0] + 1, ij[:, 1] + 1]; od = np.argsort(lb, kind="stable"); cuts_ = np.flatnonzero(np.diff(lb[od])) + 1; nb = 0
        for gr in np.split(od, cuts_):
            t = near[gr]; q = cen[t][:, [0, 2]]; mn, mx = q.min(0), q.max(0)
            if (mx - mn).max() > 9 or cin[t].all() or not cin[t].any(): continue
            v = cin[t].mean() > .5; cin[t] = v; keep_[t] = v; other[t] = False; nb += 1
        print("cut", name, "small things kept whole", nb)
    big = other & (size > .9) & (np.abs(n[:, 1]) / ln < .5); other &= ~big                 # 걸친 큰 벽 세모는 선에서 잘라요
    keep_ |= other & cin; keep_ &= ~(other & ~cin)
    if name == "walk":                                                       # 옛 장면 네모 끝에서 땅속으로 내린 옷자락: 이제 둘레 동네가 있어서 길을 막는 턱처럼 솟아 보여요
        for ax, v in ((0, 560.), (0, -160.), (2, -160.), (2, 380.)): e_ = np.abs(np.stack([A[:, ax], B[:, ax], D[:, ax]], 1) - v).max(1) < .03; keep_ &= ~e_; ground &= ~e_
    keep_ &= ~big; np_, nc_, ni_ = _clip(P, C, I[ground], K); nq_, nd_, nj_ = _clipv(P, C, I[big], K); ni_ = np.concatenate([ni_, nj_ + len(np_)]); np_ = np.concatenate([np_, nq_]); nc_ = np.concatenate([nc_, nd_]); T = I[keep_]; use = np.zeros(len(P), bool); use[T.ravel()] = True; re = np.cumsum(use) - 1
    M.p = np.concatenate([P[use], np_]); M.c = np.concatenate([C[use], nc_]); M.i = np.concatenate([re[T], ni_ + use.sum()]).astype(np.int64)
    print("cut", name, len(I), "->", len(M.i), "tris, clipped", int(ground.sum()), "walls", int(big.sum()))
