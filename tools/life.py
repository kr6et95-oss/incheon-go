"""주민이 다니는 길 셈하기 (2027-01-02): 걸어 닿는 칸 → 길 그물(점과 이음) + 드나들 문 → assets/walk/life/<장면>.json
  walk-life.js 가 이 그물 위에서 주민을 움직여요: 가게·집 문으로 들어가고 나오고, 정류장에서 버스를 타고, 역으로 들어가요.
  python3 -B tools/life.py 장면 …
준비물: 울타리를 친 뒤 걸어 닿는 칸 /tmp/cellsg/<첫 랜드마크>.{json,bin} (celldump.mjs 랜드마크 /tmp/cellsg)
문 자리는 벽 자료(_FAC·_FAS)에서 찾아요: 9 가게 유리(가게마다 첫 칸이 문) · 11 건물 드나드는 문 · 14 살림집 대문. 걸어 닿는 땅이 문 바로 앞에 있어야 해요.
구역을 새로 열거나 울타리를 다시 셈하면 이것도 다시 돌려요."""
import sys, os, json, struct, subprocess, math, numpy as np, cv2
from scipy.sparse import coo_matrix, csr_matrix; from scipy.sparse.csgraph import connected_components, breadth_first_order
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path[:0] = [HERE]
import glbread
CELLS = os.environ.get("CELLS", "/tmp/cellsg"); STEP = 4.4; REACH = 7.6; LANE = 1.9
def world():
    js = """const fs=require('fs');const w={};new Function('window',fs.readFileSync('data/world.js','utf8'))(w);const W=Object.values(w)[0];const L=Object.values(W).find(v=>Array.isArray(v)&&v.some(q=>q.walk));
    import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync('field-gates.js','utf8')).toString('base64')).then(F=>{const o={};for(const l of L)if(l.walk&&!l.walk.scene)o[l.id]={model:l.walk.model,gates:(F.FIELD[l.id]?.gates||[]).map(g=>({id:g.id,kind:g.kind,at:g.at,lane:g.lane,out:g.out}))};console.log(JSON.stringify(o))})"""
    return json.loads(subprocess.run(["node", "-e", js], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
url = lambda u: os.path.join(ROOT, u.split("?")[0].lstrip("./"))


def reach(A, W, H, J, fr, sc):
    """출발점에서 앞으로 걸어(오르기 .6, 내리기 1.6) 닿는 칸만. 울타리 너머는 빼요"""
    k = A[:, 1] * W + A[:, 0]; y = A[:, 2] / 100.; r = np.arange(W * H); a = np.searchsorted(k, r); b = np.searchsorted(k, r, "right"); I, O = [], []
    for d in (1, -1, W, -W):
        K = k + d; g = (K >= 0) & (K < W * H); q = np.flatnonzero(g); K = K[g]; n = b[K] - a[K]; P = np.repeat(q, n); B = np.repeat(a[K], n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)); g = (y[B] - y[P] <= .6) & (y[P] - y[B] <= 1.6); I.append(P[g]); O.append(B[g])
    I, O = np.concatenate(I), np.concatenate(O); m = J["me"]; x = (A[:, 0] + .5) * J["cell"] + J["x0"]; z = (A[:, 1] + .5) * J["cell"] + J["z0"]; R = np.zeros(len(k), bool); M = csr_matrix((np.ones(len(I), np.int8), (I, O)), shape=(len(k),) * 2)
    more = [[q[0], q[2], q[1]] for q in json.load(open(os.path.join(HERE, "data", "gates_open.json"))).get(sc, {}).get("seeds", [])]
    for p in [m] + fr + more:                                                           # 출발점과 미션 조각들(타는 곳이 승강장 위인 장면은 출발점만으로는 거리에 닿지 않아요)
        d = np.hypot(x - p[0], z - p[2]) + np.abs(y - p[1]); s = int(d.argmin())
        if d[s] < 3 and not R[s]: R[breadth_first_order(M, s, return_predecessors=False)] = True
    f = f"/tmp/gates/open_{sc}.json"
    if os.path.exists(f): import shapely; R &= shapely.contains_xy(shapely.union_all([shapely.Polygon(p[0], p[1:]) for p in json.load(open(f))]).buffer(.3), x, z)      # gates.py 가 연 땅 안에서만
    return R


class Cells:
    def __init__(s, sc):
        J = json.load(open(f"{CELLS}/{sc}.json")); A = np.fromfile(f"{CELLS}/{sc}.bin", np.int16).reshape(-1, 3).astype(np.int64); s.W, s.H, s.c, s.x0, s.z0 = J["W"], J["H"], J["cell"], J["x0"], J["z0"]
        A = A[np.lexsort((A[:, 2], A[:, 0], A[:, 1]))]; A = A[reach(A, s.W, s.H, J, json.load(open(f"{CELLS}/{sc}.fr.json")), sc)]; s.k = A[:, 1] * s.W + A[:, 0]; s.y = A[:, 2] / 100.; r = np.arange(s.W * s.H); s.a = np.searchsorted(s.k, r); s.b = np.searchsorted(s.k, r, "right"); m = (s.b > s.a).reshape(s.H, s.W).astype(np.uint8)
        s.clear = cv2.distanceTransform(m, cv2.DIST_L2, 5) * s.c; s.X = (s.k % s.W + .5) * s.c + s.x0; s.Z = (s.k // s.W + .5) * s.c + s.z0; s.nl = int((s.b - s.a).max())
    def at(s, x, z, y, tol=.55):
        """(x, z) 칸에서 높이 y 에 가장 가까운 층의 높이. 없으면 nan (여러 점 한꺼번에)"""
        i = np.floor((x - s.x0) / s.c).astype(int); j = np.floor((z - s.z0) / s.c).astype(int); ok = (i >= 0) & (j >= 0) & (i < s.W) & (j < s.H); K = np.where(ok, j * s.W + i, 0); a, b = s.a[K], s.b[K]; best = np.full(len(x), np.nan); bd = np.full(len(x), tol)
        for q in range(s.nl):
            g = ok & (a + q < b); v = np.where(g, s.y[np.minimum(a + q, len(s.y) - 1)], np.nan); d = np.abs(v - y); t = g & (d < bd); best[t] = v[t]; bd[t] = d[t]
        return best
    def room(s, x, z):
        i = np.clip(((x - s.x0) / s.c).astype(int), 0, s.W - 1); j = np.clip(((z - s.z0) / s.c).astype(int), 0, s.H - 1); return s.clear[j, i]


def walkable(C, A, B, tree, half=.45, head=0.):
    """A → B 곧은 길(점마다 [x, z, y])을 걸을 수 있는지와 찻길·벽에 가까운 정도. head: 처음 이만큼은 벽에 붙어도 돼요(문 앞)"""
    n = len(A); d = B[:, :2] - A[:, :2]; L = np.hypot(d[:, 0], d[:, 1]); m = int(np.ceil(L.max() / .2)) + 1 if n else 1; y = A[:, 2].copy(); ok = np.ones(n, bool); road = np.zeros(n); tight = np.zeros(n); wide = np.zeros(n)
    for s in range(1, m + 1):
        f = s / m; x, z = A[:, 0] + d[:, 0] * f, A[:, 1] + d[:, 1] * f; h = C.at(x, z, y, .42); ok &= ~np.isnan(h); y = np.where(np.isnan(h), y, h); r = C.room(x, z); ok &= (r >= half) | (L * f < head); tight += r < .8; wide += np.clip((r - 3.5) / 6, 0, 1)
        if tree is not None: road += tree.query(np.c_[x, z], distance_upper_bound=LANE)[0] < LANE
    return ok & (np.abs(y - B[:, 2]) < .35), L, road / m, tight / m, wide / m


def lanes(G):
    """차가 다니는 줄 위의 점들(1 m 마다)"""
    P = []
    for f in G:
        js, _ = glbread.read_glb(f); dr = (js["scenes"][0].get("extras") or {}).get("drive") or {}
        for nd in js["nodes"]:
            e = nd.get("extras") or {}
            if e.get("kind") != "drive" or e.get("air"): continue
            p = e.get("path")
            if p: p = [(a[0], a[2]) for a in p]
            else:
                t = nd.get("translation", [0, 0, 0]); q = nd.get("rotation", [0, 0, 0, 1]); yaw = e.get("yaw", 2 * math.atan2(q[1], q[3])); L = e.get("len", 100); w = e.get("wave"); p = []
                for i in range(int(L / 4) + 2): u = min(L, i * 4); x = t[0] + math.cos(yaw) * u; p.append((x, t[2] - math.sin(yaw) * u + (w[0] * (math.sin(x / w[1]) - math.sin(t[0] / w[1])) if w else 0)))
            P.append(p)
        for v in dr.values(): P.append([(a[0], a[2]) for a in v])
    return P
def crossings(G):
    """마주 보는 보행 신호 한 쌍 사이가 건널목(walk-signals.js 와 같은 셈)"""
    D = json.load(open(os.path.join(ROOT, "data", "walk-signals.json"))); p = [q for f in G for q in D.get(os.path.basename(f)[:-4], {}).get("p", [])]; o = []
    for i, a in enumerate(p):
        for b in p[i + 1:]:
            dx, dz = b[0] - a[0], b[3] - a[3]; al = dx * a[4] + dz * a[5]; la = abs(dx * a[5] - dz * a[4])
            if a[4] * b[4] + a[5] * b[5] < -.85 and 5 < al < 42 and la < 7: o.append((a[0], a[3], b[0], b[3]))
    return np.array(o).reshape(-1, 4)
def strolls(G):
    """사람이 산책하는 줄(모형의 lines): 숲·잔디 한가운데보다 산책로로 다니게"""
    o = []
    for f in G:
        js, _ = glbread.read_glb(f)
        for l in (js["scenes"][0].get("extras") or {}).get("lines", []): n = int(l[3] / 1.5) + 1; o += [(l[0] + math.cos(l[2]) * i * 1.5, l[1] - math.sin(l[2]) * i * 1.5) for i in range(n)]
    return cKDTree(np.array(o)) if len(o) > 40 else None
def dense(P, st=1.):
    o = []
    for p in P:
        for (ax, az), (bx, bz) in zip(p[:-1], p[1:]): n = max(1, int(math.hypot(bx - ax, bz - az) / st)); o += [(ax + (bx - ax) * i / n, az + (bz - az) * i / n) for i in range(n)]
    return np.array(o) if o else None


def double_yellow(f, P):
    """차가 세우면 안 되는 자리: 찻길 오른쪽 가장자리에 노란 줄이 두 줄 그어진 곳(정차 금지). 차가 다니는 줄(P) 위의 점들 [x, z]"""
    Y = []
    for q in f:
        T, C, *_ = glbread.read_triangles(q); c = C[:, 0].astype(int); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = (c[:, 0] > 140) & (c[:, 1] > 75) & (c[:, 1] < .85 * c[:, 0]) & (c[:, 2] < .38 * c[:, 1]) & (np.abs(n[:, 1]) > .9 * np.linalg.norm(n, axis=1)); Y.append(T[k])
    Y = np.concatenate(Y) if Y else np.zeros((0, 3, 3))
    if not len(Y): return []
    rng = np.random.default_rng(3); L = np.linalg.norm(Y[:, 1] - Y[:, 0], axis=1) + np.linalg.norm(Y[:, 2] - Y[:, 0], axis=1); I = np.repeat(np.arange(len(Y)), np.clip((L * 16).astype(int), 2, 6000)); u = rng.random((len(I), 2)); s = u.sum(1) > 1; u[s] = 1 - u[s]; S = Y[I, 0] + (Y[I, 1] - Y[I, 0]) * u[:, :1] + (Y[I, 2] - Y[I, 0]) * u[:, 1:]; K = cKDTree(S[:, [0, 2]]); out = []
    for p in P:
        p = np.array(p, float); g = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for d in np.arange(3, g[-1], 3.):
            i = min(len(p) - 2, int(np.searchsorted(g, d, "right")) - 1); e = (p[i + 1] - p[i]) / max(1e-6, g[i + 1] - g[i]); m = p[i] + e * (d - g[i]); r = np.array([-e[1], e[0]]); q = S[K.query_ball_point(m + r * 3.1, 3.1)][:, [0, 2]] - m
            if len(q) < 12: continue
            al, la = q @ e, q @ r; w = np.sort(la[(np.abs(al) < .45) & (la > .9) & (la < 5.8)])
            if len(w) > 5 and ((np.diff(w) > .06) & (np.diff(w) < .45)).any(): out.append(m)              # 두 줄 사이의 빈 틈
    return out


def doors(f):
    """벽 자료에서 문: [x, z, 바닥 높이, 밖을 보는 쪽 x, z, 모양, 가게 속, 창틀 색, 문짝 너비]"""
    js, b = glbread.read_glb(f); cache = {}; out = []
    for nd in js["nodes"]:
        if "mesh" not in nd: continue
        T = glbread._node_matrix(nd)
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            fa = p["attributes"].get("_FAS")
            if fa is None: continue
            S = glbread.accessor(js, b, fa, cache).astype(int); I = glbread.accessor(js, b, p["indices"], cache).reshape(-1, 3).astype(int); I = I[np.isin(S[I[:, 0], 0], (9, 11, 14))]
            if not len(I): continue
            P = glbread.accessor(js, b, p["attributes"]["POSITION"], cache).astype(float); P = P @ T[:3, :3].T + T[:3, 3]; UV = glbread.accessor(js, b, p["attributes"]["_FAC"], cache).astype(float); n = len(P)
            _, lab = connected_components(coo_matrix((np.ones(len(I) * 2), (np.r_[I[:, 0], I[:, 0]], np.r_[I[:, 1], I[:, 2]])), shape=(n, n)), directed=False); o = np.argsort(lab[I[:, 0]], kind="stable"); I = I[o]; L = lab[I[:, 0]]; cut = np.flatnonzero(np.diff(L)) + 1
            for t in np.split(I, cut):
                v = np.unique(t); q = P[v]; u = UV[v] / [200, 200, 100, 100]; st, _, zf, opt = S[v[0]]; N = np.cross(P[t[0][1]] - P[t[0][0]], P[t[0][2]] - P[t[0][0]]); N = N[[0, 2]]; l = np.hypot(*N)
                if l < 1e-6: continue
                N /= l; lo = u[:, 1].min()
                if lo > .35: continue                                            # 위층
                B = u[:, 1] < lo + .12; u0, u1 = u[B, 0].min(), u[B, 0].max()
                if u1 - u0 < .5: continue
                a, c = q[B][u[B, 0].argmin()], q[B][u[B, 0].argmax()]; cw = u[0, 2]; cx = cw / 2; each = max(1, opt) if st == 9 else 1; r = np.array([N[1], -N[0]]); al = (c - a)[[0, 2]] @ r
                two = cw >= 1.5 and st != 14; m_ = 1 if st != 9 or two else max(1, math.ceil(.84 / cw - .01))      # 두 짝 문이면 오른쪽 한 짝, 좁은 칸이면 몇 칸을 합친 한 짝
                w = min(.92 if st == 9 else .95, cx - .1) if two else .96 if st == 14 else m_ * cw - .05 if st == 9 else max(2 * min(.95, cx - .1), cw - .08)
                for i in range(int(math.ceil(u0 - .02)), int(math.floor(u1 - .5 + .02)) + 1):
                    if i % each or i + m_ > u1 + .05 or w < .6: continue
                    k = (i + m_ / 2 - u0) / (u1 - u0); m = a + (c - a) * k; s = r * w / 2 if two else r * 0; P_ = np.array([m[0] + s[0], m[2] + s[1]]); ab = [max(u0, i), min(u1, i + each)]; xs = [float(((a + (c - a) * ((g - u0) / (u1 - u0)))[[0, 2]] - P_) @ r) for g in ab]
                    out.append([*P_, m[1], N[0], N[1], st, zf // 8 - 1, zf % 8, w, xs[0], ab[0], xs[1], ab[1], cw, u[0, 3], S[v[0]][1], each, lo])      # 뒤의 아홉: 가게 앞면이 벽에서 차지하는 자리(walk-inside.js 가 유리 안의 사람을 보여 줘요)
    return out


def front_(q): return [[round(float(v), 3) for v in q[9:18]]] if int(q[5]) == 9 else []


def fronts(sc, W):
    """길 그물은 그대로 두고 가게 앞면 자리만 더해요: python3 tools/life.py --fronts <장면 …>"""
    M = W[sc]["model"]; p = os.path.join(ROOT, "assets", "walk", "life", f"{sc}.json"); o = json.load(open(p)); D = [d for k in ("url", "parts", "town", "hand") if M.get(k) for d in doors(url(M[k]))]; A = np.array([[d[0], d[2], d[1]] for d in D]) if D else np.zeros((0, 3)); n = 0
    for q in o["d"]:
        del q[9:]
        if q[4] != 9 or not len(A): continue
        i = int(np.abs(A - q[:3]).sum(1).argmin())
        if np.abs(A[i] - q[:3]).sum() < .06: q += front_(D[i]); n += 1
    json.dump(o, open(p, "w"), separators=(",", ":")); print(sc, "문", len(o["d"]), "가게 앞면", n)


def pick(C, tree, rng):
    """길 그물의 점: 벽에서 조금 떨어진 자리를 고르게"""
    x, z = C.X, C.Z; r = C.room(x, z); ok = np.flatnonzero(r >= .5); road = tree.query(np.c_[x[ok], z[ok]], distance_upper_bound=LANE)[0] < LANE if tree is not None else np.zeros(len(ok), bool); rr = r[ok]
    pr = rng.random(len(ok)) + np.where((rr > .85) & (rr < 2.3), 0, .8) + road * 2.5 + np.where(rr < .65, 1., 0); o = ok[np.argsort(pr)]; g = {}; keep = []; cs = STEP / math.sqrt(2)
    for q in o:
        X, Z, Y = x[q], z[q], C.y[q]; i, j = int(X // cs), int(Z // cs); d = STEP if r[q] > 1.6 else STEP * .7; bad = False
        for a in range(i - 2, i + 3):
            for c in range(j - 2, j + 3):
                for w in g.get((a, c), ()):
                    if abs(w[2] - Y) < 1.3 and (w[0] - X) ** 2 + (w[1] - Z) ** 2 < d * d: bad = True; break
                if bad: break
            if bad: break
        if not bad: g.setdefault((i, j), []).append((X, Z, Y)); keep.append((X, Z, Y))
    return np.array(keep)


def make(sc, W):
    M = W[sc]["model"]; f = [url(M[k]) for k in ("url", "parts", "town", "hand") if M.get(k)]; C = Cells(sc); lane = dense(lanes(f)); bus = dense([g["lane"] for g in W[sc]["gates"] if g.get("lane")]); lane = lane if bus is None else bus if lane is None else np.r_[lane, bus]; tree = cKDTree(lane) if lane is not None else None; rng = np.random.default_rng(7)
    N = pick(C, tree, rng); D = [d for q in f for d in doors(q)]; nd = len(D)
    # 문: 바로 앞(0.9 m)에 걸어 닿는 땅이 있는 것만
    D = np.array(D) if D else np.zeros((0, 18)); best = np.full(len(D), np.nan); F = D[:, :2] + D[:, 3:5] * .9
    if len(D):
        best = C.at(F[:, 0], F[:, 1], D[:, 2], .6); g = C.at(D[:, 0] + D[:, 3] * 1.5, D[:, 1] + D[:, 4] * 1.5, best, .6); ok = ~np.isnan(best) & ~np.isnan(g); D, F, best = D[ok], F[ok], best[ok]
        keep = []; o = np.argsort([{9: 0, 11: 1, 14: 2}[int(s)] for s in D[:, 5]], kind="stable")
        for i in o:
            if all(np.hypot(*(D[i, :2] - D[j, :2])) > 1.5 or abs(D[i, 2] - D[j, 2]) > 2 for j in keep): keep.append(i)
        D, F, best = D[keep], F[keep], best[keep]
    G = [(g["at"][0], g["at"][2], g["at"][1]) for g in W[sc]["gates"]]; gy = C.at(*[np.array([p[i] for p in G], float) for i in (0, 1, 2)], 1.2) if G else []
    for i, p in enumerate(G):                                                     # 기다리는 자리에 표지나 긴 의자가 걸리면 바로 옆(1.6 m 안)의 트인 칸으로
        q = np.array([(p[0] + r * math.cos(w), p[1] + r * math.sin(w), p[2]) for r in (0, .5, .8, 1.1, 1.6) for w in np.arange(0, 6.28, .52 if r else 9)]); h = C.at(q[:, 0], q[:, 1], q[:, 2], 1.2); k = np.flatnonzero(~np.isnan(h) & (C.room(q[:, 0], q[:, 1]) >= .45))
        if len(k): G[i] = (float(q[k[0], 0]), float(q[k[0], 1]), p[2]); gy[i] = h[k[0]]
    n0 = len(N); A = np.r_[N, np.c_[F, best]] if len(D) else N
    if G: A = np.r_[A, [(p[0], p[1], y if y == y else p[2]) for p, y in zip(G, gy)]]
    # 이음
    T = cKDTree(A[:, :2]); pr = T.query_pairs(REACH, output_type="ndarray"); pr = pr[(np.abs(A[pr[:, 0], 2] - A[pr[:, 1], 2]) < 3.2) & ~((pr[:, 0] >= n0) & (pr[:, 1] >= n0))]; sp = pr[:, 1] >= n0
    ok, L, rd, ti, wi = walkable(C, A[pr[:, 1]], A[pr[:, 0]], tree, .45, 0.); ok2, *_ = walkable(C, A[pr[:, 1]], A[pr[:, 0]], tree, .3, 1.) if sp.any() else (ok,); ok |= sp & ok2
    pr, L, rd, ti, wi = pr[ok], L[ok], rd[ok], ti[ok], wi[ok]; cost = L * (1 + 3 * rd + .5 * ti + .35 * wi); mid = (A[pr[:, 0], :2] + A[pr[:, 1], :2]) / 2; X = crossings(f); S = strolls(f)
    if len(X):                                                                   # 신호 건널목이 가까이 있으면 꼭 그리로 건너요
        d = X[:, 2:] - X[:, :2]; l2 = (d ** 2).sum(1); u = np.clip(((mid[:, None] - X[None, :, :2]) * d[None]).sum(2) / l2, 0, 1); h = np.hypot(*(mid[:, None] - X[None, :, :2] - d[None] * u[..., None]).transpose(2, 0, 1)).min(1); w = rd > .12; cost = np.where(w & (h < 3.4), L * 1.1, np.where(w & (h < 70), cost * 9, cost))
    if S is not None: o = S.query(mid)[0]; r = C.room(mid[:, 0], mid[:, 1]); cost = cost * np.where((o > 6) & (r > 2.6), 1.7, 1.)
    # 겹치는 이음 덜기: 두 걸음으로 거의 같은 값에 갈 수 있으면 빼요
    adj = [dict() for _ in A]
    for (a, b), c in zip(pr, cost): adj[a][b] = adj[b][a] = c
    for a, b in pr[np.argsort(-cost)]:
        c = adj[a].get(b)
        if c is None or b >= n0 or a >= n0: continue
        if any(m != b and m in adj[b] and v + adj[b][m] < c * 1.10 for m, v in adj[a].items()): del adj[a][b]; del adj[b][a]
    E = np.array([(a, b) for a in range(len(A)) for b in adj[a] if b > a]); nc, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(A),) * 2), directed=False); cnt = np.bincount(lab); good = cnt[lab] >= 24; ix = np.cumsum(good) - 1
    nn = int(good[:n0].sum()); dg = good[n0:n0 + len(D)]; gg = good[n0 + len(D):]; A_, lab_ = A[good], lab[good]; x0, z0 = np.floor(A_[:, 0].min()), np.floor(A_[:, 1].min()); big = np.argsort(-cnt); rank = {int(l): i for i, l in enumerate(big)}
    flat = []
    for i, a in enumerate(np.flatnonzero(good)):
        for b in sorted(ix[m] for m in adj[a] if good[m] and m > a): flat += [i, int(b), round(adj[a][int(np.flatnonzero(good)[b])] * 10)]
    # 이음은 (앞 점과의 차, 뒤 점, 값×10) 로 줄여 적어요
    e = []; last = 0
    for i in range(0, len(flat), 3): e += [flat[i] - last, flat[i + 1] - flat[i], flat[i + 2]]; last = flat[i]
    o = {"v": 1, "o": [float(x0), float(z0)], "n": [int(v) for p in np.c_[(A_[:, 0] - x0) * 10, (A_[:, 1] - z0) * 10, A_[:, 2] * 20].round() for v in p], "g": [rank[int(l)] for l in lab_], "e": e,
         "d": [[round(float(q[0]), 2), round(float(q[2]), 2), round(float(q[1]), 2), round(math.atan2(q[3], q[4]), 2), int(q[5]), int(q[6]), int(q[7]), round(float(q[8]), 2), int(ix[n0 + i])] + front_(q) for i, q in enumerate(D) if dg[i]],
         "s": {g["id"]: int(ix[n0 + len(D) + i]) for i, g in enumerate(W[sc]["gates"]) if gg[i]}}
    no = double_yellow(f, lanes(f)); seen = set(); o["y"] = [v for m in no if (k := (round(m[0] / 2), round(m[1] / 2))) not in seen and not seen.add(k) for v in (round(float(m[0]), 1), round(float(m[1]), 1))]
    if max(o["g"]) == 0: del o["g"]
    os.makedirs(os.path.join(ROOT, "assets", "walk", "life"), exist_ok=True); p = os.path.join(ROOT, "assets", "walk", "life", f"{sc}.json"); json.dump(o, open(p, "w"), separators=(",", ":")); st = [q[4] for q in o["d"]]
    print(sc, "칸", len(C.k), "점", nn, "이음", len(e) // 3, "덩이", sorted(cnt[cnt >= 24])[::-1][:6], "| 벽의 문", nd, "→ 닿는 문", len(st), {k: st.count(k) for k in set(st)}, "| 역·정류장", o["s"], "정차 금지", len(o["y"]) // 2, "|", os.path.getsize(p) // 1024, "KB"); np.savez(f"/tmp/life_{sc}.npz", A=A_, nn=nn, E=np.array(flat).reshape(-1, 3), lane=lane if lane is not None else np.zeros((0, 2)))


if __name__ == "__main__":
    W = world()
    fn = fronts if "--fronts" in sys.argv else make
    for sc in [a for a in sys.argv[1:] if a != "--fronts"]: fn(sc, W); sys.stdout.flush()
