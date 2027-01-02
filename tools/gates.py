"""'준비 중' 울타리 자리 셈하기 (2026-12-27)

거리사진과 견주어 고증한 구역·각 장면이 손으로 만든 터·미션 조각까지 가는 길만 열어 두고, 자동으로 채운 동네로 새는 길목은 모두 울타리로 막아요.
  python3 -B tools/gates.py 장면 …            → assets/walk/gates/<장면>.json  + /tmp/gmap/<장면>.jpg (미리 보기)
준비물: 갈 수 있는 칸 /tmp/cells/<첫 랜드마크>.{json,bin}(celldump.mjs), 출발점·조각 자리 /tmp/gates/all.json(fr.mjs)
구역 하나의 고증이 끝나면 그 구역 범위를 OPEN 에 더하고 다시 돌리면 돼요(울타리가 물러나요).
"""
import sys, os, json, heapq, importlib, numpy as np, cv2, shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "hand")]
from glbread import read_glb
polys = lambda g: [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
def zone(m): return Polygon(importlib.import_module(m).ZONE).buffer(0)
# 장면: first = 칸을 꺼낸 랜드마크, town = 동네 파일, keep = 손으로 만든 터를 열지, r = 조각까지 가는 길 반폭, open = 더 열 곳, via = 이어 줄 길(지나는 점), shut = 빼고 막을 곳, seeds = 문으로 나가는 바깥 자리, more = 걸을 땅은 이미 끝났지만 '준비 중'을 알리려고 더 세울 울타리 [[x, z, 땅 높이], …]
S = {
    "paeru": dict(first="paeru", town="paeru", keep=False),
    "central-park": dict(first="gtower", town="songdo"), "munhaksan": dict(first="munhaksan", town="munhak"), "dapdong": dict(first="dapdong", town="dapdong"),
    "baedari": dict(first="dongincheon-station", town="baedari"), "naedong-anglican": dict(first="naedong-anglican", town="naedong"), "sinheung-school": dict(first="sinheung-school", town="sinheung"),
    "gwangseongbo": dict(first="gwangseongbo", town="gwangseong"), "jeondeungsa": dict(first="jeondeungsa", town="jeondeung"), "goryeogung": dict(first="goryeogung", town="ganghwa"),
    "wolmi-observatory": dict(first="wolmi-observatory", town="wolmi"), "wolmi-sea-train": dict(first="wolmi-sea-train", town="wolmi", keep=False), "wolmi-theme-park": dict(first="wolmi-theme-park", town="wolmi", keep=False), "incheon-lock": dict(first="incheon-lock", town="wolmi"), "emigration-museum": dict(first="emigration-museum", town="wolmi"),
    "camp-market": dict(first="camp-market", town="camp"), "incheon-dohobu": dict(first="incheon-dohobu", town="dohobu"), "yeonmudang": dict(first="yeonmudang", town="yeonmudang"), "sorae-port": dict(first="sorae-port", town="sorae"), "ara-waterway": dict(first="ara-waterway", town="ara"),
}
CFG = os.path.join(HERE, "data", "gates_open.json")   # 장면마다 손으로 정한 열 곳·이을 길·막을 곳


class Cells:
    def __init__(s, first):
        J = json.load(open(f"/tmp/cells/{first}.json")); A = np.fromfile(f"/tmp/cells/{first}.bin", np.int16).reshape(-1, 3).astype(np.int32); s.W, s.H, s.c, s.x0, s.z0 = J["W"], J["H"], J["cell"], J["x0"], J["z0"]
        o = np.lexsort((A[:, 2], A[:, 0], A[:, 1])); A = A[o]; s.k = A[:, 1].astype(np.int64) * s.W + A[:, 0]; s.y = A[:, 2] / 100.; s.first = np.searchsorted(s.k, np.arange(s.W * s.H)); s.last = np.searchsorted(s.k, np.arange(s.W * s.H), "right"); s.m = (s.last > s.first).reshape(s.H, s.W)
        s.clear = cv2.distanceTransform(s.m.astype(np.uint8), cv2.DIST_L2, 5) * s.c
    def at(s, x, z, inn=False):
        i, j = int((x - s.x0) / s.c), int((z - s.z0) / s.c)
        if inn: a, b = (s.first[j * s.W + i], s.last[j * s.W + i]) if 0 <= i < s.W and 0 <= j < s.H else (0, 0); return s.y[a:b][s.inn[a:b]]
        return s.y[s.first[j * s.W + i]:s.last[j * s.W + i]] if 0 <= i < s.W and 0 <= j < s.H else s.y[:0]
    def near(s, x, z, y, r=6):
        i0, j0 = int((x - s.x0) / s.c), int((z - s.z0) / s.c); n = int(r / s.c); best = (1e9, -1)
        for j in range(max(0, j0 - n), min(s.H, j0 + n + 1)):
            for i in range(max(0, i0 - n), min(s.W, i0 + n + 1)):
                for q in range(s.first[j * s.W + i], s.last[j * s.W + i]):
                    d = np.hypot(i - i0, j - j0) * s.c + abs(s.y[q] - y) * 1.5
                    if d < best[0]: best = (d, q)
        return best[1]
    def linked(s, ok, seeds):
        """ok 인 칸만 밟아 seeds 에서 닿는 칸"""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        q = np.where(ok)[0]; I_, J_ = [], []; W = s.W
        for d in (1, W - 1, W, W + 1):
            K = s.k[q] + d; g = K < s.W * s.H; a = q[g]; K = K[g]; n = s.last[K] - s.first[K]; A = np.repeat(a, n); B = np.repeat(s.first[K], n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)); g = ok[B] & (np.abs(s.y[A] - s.y[B]) < 1.62); I_.append(A[g]); J_.append(B[g])
        I_, J_ = np.concatenate(I_), np.concatenate(J_); _, lab = connected_components(coo_matrix((np.ones(len(I_), np.int8), (I_, J_)), shape=(len(s.k),) * 2), directed=False); L = {int(lab[t]) for t in seeds if t >= 0 and ok[t]}; return ok & np.isin(lab, list(L))
    def forward(s, seeds, ok=None):
        """seeds 에서 앞으로 걸어(오르기 .6, 내리기 1.6) 닿는 칸"""
        from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components, breadth_first_order
        I_, J_ = [], []; W = s.W; n0 = len(s.k)
        for d in (1, -1, W, -W):
            K = s.k + d; g = (K >= 0) & (K < W * s.H); a = np.where(g)[0]; K = K[g]; n = s.last[K] - s.first[K]; A = np.repeat(a, n); B = np.repeat(s.first[K], n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)); g = (ok[A] & ok[B] if ok is not None else True) & (s.y[B] - s.y[A] <= .6) & (s.y[A] - s.y[B] <= 1.6); I_.append(A[g]); J_.append(B[g])
        r = n0; I_.append(np.full(len(seeds), r)); J_.append(np.array(seeds)); I_, J_ = np.concatenate(I_), np.concatenate(J_); o = breadth_first_order(csr_matrix((np.ones(len(I_), np.int8), (I_, J_)), shape=(n0 + 1,) * 2), r, return_predecessors=False); m = np.zeros(n0 + 1, bool); m[o] = True; return m[:n0]
    def path(s, a, b):
        """a → b 걷는 길(벽에서 떨어져 가는 쪽을 좋아해요). 칸 번호로"""
        if a < 0 or b < 0: return None
        W, c = s.W, s.c; tx, tz = s.k[b] % W, s.k[b] // W; G = {a: 0.}; F = {}; Q = [(0., a)]; done = set()
        while Q:
            _, q = heapq.heappop(Q)
            if q in done: continue
            done.add(q)
            if q == b: break
            k = s.k[q]; i, j = k % W, k // W; y = s.y[q]; g = G[q]
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if not (di or dj): continue
                    I, J = i + di, j + dj
                    if not (0 <= I < W and 0 <= J < s.H): continue
                    if di and dj and not all(len(v) and np.abs(v - y).min() < .55 for v in (s.y[s.first[j * W + I]:s.last[j * W + I]], s.y[s.first[J * W + i]:s.last[J * W + i]])): continue      # 모서리를 비스듬히 스쳐 가지 않게
                    K = J * W + I
                    for p in range(s.first[K], s.last[K]):
                        if p in done or abs(s.y[p] - y) > .58: continue
                        n = g + np.hypot(di, dj) * c * (1 + 3.0 / (1 + s.clear[J, I]) ** 1.2) + abs(s.y[p] - y) * .5
                        if n < G.get(p, 1e18): G[p] = n; F[p] = q; heapq.heappush(Q, (n + np.hypot(I - tx, J - tz) * c, p))
        if b not in done: return None
        o = [b]
        while o[-1] != a: o.append(F[o[-1]])
        return [((s.k[q] % W + .5) * c + s.x0, (s.k[q] // W + .5) * c + s.z0) for q in o[::-1]]


def make(sc):
    q = {**S[sc], **json.load(open(CFG)).get(sc, {})} if os.path.exists(CFG) else dict(S[sc]); C = Cells(q["first"]); G = json.load(open("/tmp/gates/all.json"))[sc]; js, _ = read_glb(os.path.join(HERE, "..", "assets", "walk", f"{q['town']}-town.glb")); K = js["scenes"][0]["extras"].get("keep") or []
    keep = unary_union([Polygon(k).buffer(0) for k in K]) if K and q.get("keep", True) else Polygon(); r = q.get("r", 11.0); paths = []; bad = []; seeds = []
    O = [keep.buffer(q.get("grow", 0))] + [zone(m) for m in q.get("zones", [])] + [Polygon(p).buffer(0) for p in q.get("open", [])]; O = unary_union(O)
    def go(a, b, nm):
        if O.buffer(-1).contains(LineString([a[::2], b[::2]])) : return
        p = C.path(C.near(a[0], a[2], a[1]), C.near(b[0], b[2], b[1]))
        if p is None: bad.append(nm); return
        paths.append(LineString(p).simplify(.8))
    for l in G:
        for i, p in l["frags"]: go(l["start"], p, f"{l['id']}→{i}")
        O = O.union(Point(l["start"][0], l["start"][2]).buffer(r)) if q.get("startopen", True) else O
    for v in q.get("via", []):
        for a, b in zip(v[:-1], v[1:]): go([a[0], a[2] if len(a) > 2 else top(C, a), a[1]], [b[0], b[2] if len(b) > 2 else top(C, b), b[1]], f"길 {a}→{b}")
    PATHS[:] = paths; P = unary_union([p.buffer(r) for p in paths]) if paths else Polygon(); O = O.union(P); O = O.buffer(1.2, join_style=2).buffer(-1.2, join_style=2)
    if q.get("shut"): O = O.difference(unary_union([Polygon(p) for p in q["shut"]]))
    fr = [Point(p[0], p[2]).buffer(3) for l in G for _, p in l["frags"]]; O = unary_union([p for p in polys(unary_union([O] + fr)) if p.area > 60]); O = unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > q.get("hole", 160)]) for p in polys(O)]).simplify(.35)
    X = (C.k % C.W + .5) * C.c + C.x0; Z = (C.k // C.W + .5) * C.c + C.z0; ok = shapely.contains_xy(O, X, Z); C.inn = C.linked(ok, [C.near(l["start"][0], l["start"][2], l["start"][1]) for l in G] + [C.near(p[0], p[2], p[1]) for l in G for _, p in l["frags"]] + [C.near(s[0], s[1], s[2]) for s in q.get("seeds", [])]); SEEDS[:] = q.get("seeds", []); print(sc, '열린 칸', int(C.inn.sum()), '/', len(C.k))
    runs = fences(C, O); verify(C, O, G, runs, sc); json.dump([[list(p.exterior.coords)] + [list(h.coords) for h in p.interiors] for p in polys(O)], open(f'/tmp/gates/open_{sc}.json', 'w')); os.makedirs(os.path.join(HERE, "..", "assets", "walk", "gates"), exist_ok=True)
    hide = []
    if q.get("rails"):                                                       # 진짜 보행 울타리가 이미 막고 선 자리에는 '준비 중' 울타리를 겹쳐 세우지 않아요
        B = unary_union([LineString(v).buffer(1.1, cap_style=2) for v in q["rails"]]); cut_ = []
        for R in runs:
            run = []; was = None
            for p in R:                                                       # 가려 둔 자리도 막기는 그대로 막아요(보이지 않는 울타리 h). 생울타리처럼 몸이 지나가 버리는 것이 있어서요
                h = B.contains(Point(p[:2])) or p[2] > q.get("railtop", 1e9)
                if was is not None and h != was: run.append(p) if was else None; len(run) > 1 and (hide if was else cut_).append(run); run = [run[-1]] if h and run else []
                run.append(p); was = h
            len(run) > 1 and (hide if was else cut_).append(run)
        runs = cut_
    json.dump({"v": 1, "g": [{"p": [[round(float(v), 2) for v in p] for p in R]} for R in runs + q.get("more", [])] + [{"p": [[round(float(v), 2) for v in p] for p in R], "h": 1} for R in hide]}, open(os.path.join(HERE, "..", "assets", "walk", "gates", f"{sc}.json"), "w"), separators=(",", ":"))
    pic(sc, C, O, K, G, paths, runs); L = [LineString([p[:2] for p in R]).length for R in runs]; print(sc, "울타리", len(runs), "곳", round(sum(L)), "m, 긴 것", sorted(map(round, L))[-6:], "못 간 길", bad); return O


SEEDS = []                                                                       # 문으로만 나갈 수 있는 바깥 자리(역 밖 등): [x, z, 높이]
def verify(C, O, G, runs, sc):
    """울타리를 세운 뒤 새는 곳과 못 닿는 조각을 미리 셈하고, 새는 자리에는 가장자리를 따라 울타리를 더 세워요(게임 안에서 다시 확인: celldump.mjs)"""
    X = (C.k % C.W + .5) * C.c + C.x0; Z = (C.k // C.W + .5) * C.c + C.z0; blk = np.zeros(len(C.k), bool); rings = [R for p in polys(O) for R in [p.exterior] + list(p.interiors)]; inO = shapely.contains_xy(O, X, Z); st = [C.near(l["start"][0], l["start"][2], l["start"][1], 4) for l in G] + [C.near(s[0], s[1], s[2], 4) for s in SEEDS]
    def wall(R):
        for a, b in zip(R[:-1], R[1:]):
            x0, x1, z0, z1 = min(a[0], b[0]) - 1.2, max(a[0], b[0]) + 1.2, min(a[1], b[1]) - 1.2, max(a[1], b[1]) + 1.2; i0, i1, j0, j1 = [int(v) for v in ((x0 - C.x0) / C.c, (x1 - C.x0) / C.c, (z0 - C.z0) / C.c, (z1 - C.z0) / C.c)]
            for j in range(max(0, j0), min(C.H, j1 + 1)):
                p, q = C.first[j * C.W + max(0, min(C.W - 1, i0))], C.last[j * C.W + max(0, min(C.W - 1, i1))]
                if q > p: k = np.arange(p, q); dx, dz = b[0] - a[0], b[1] - a[1]; u = np.clip(((X[k] - a[0]) * dx + (Z[k] - a[1]) * dz) / max(1e-9, dx * dx + dz * dz), 0, 1); d = np.hypot(X[k] - a[0] - u * dx, Z[k] - a[1] - u * dz); blk[k[(d < C.c * .72) & (C.y[k] > min(a[2], b[2]) - 2.5) & (C.y[k] < max(a[2], b[2]) + 3)]] = True
    for R in runs: wall(R)
    for it in range(6):
        al = C.forward(st, ~blk); leak = al & ~inO; n = int((leak & ~shapely.contains_xy(O.buffer(1.5), X, Z)).sum())
        if not n: break
        near = np.where(leak & shapely.contains_xy(O.buffer(C.c * 1.6), X, Z))[0]; g = {}
        for t in near: p = Point(X[t], Z[t]); i = int(np.argmin([R.distance(p) for R in rings])); g.setdefault(i, []).append((rings[i].project(p), float(C.y[t])))
        add = 0
        for i, q in g.items():
            q.sort(); L = rings[i].length; left = q
            while left:
                run = [left[0]]; rest = []
                for v in left[1:]: (run if v[0] - run[-1][0] < 2.2 and abs(v[1] - run[-1][1]) < 1.6 else rest).append(v)
                left = rest; a, b = run[0][0] - 1., run[-1][0] + 1.; m = max(2, int((b - a) / .8)); s_, y_ = np.array(run).T; o, k = np.unique(s_, return_index=True); T = np.linspace(a, b, m + 1); R = [[*rings[i].interpolate(t % L).coords[0], float(np.interp(t, o, y_[k]))] for t in T]; runs.append(R); wall(R); add += 1
        print("   새는 칸", n, "→ 울타리", add, "곳 더")
    bad = []
    for l, s in zip(G, st):
        R, R0 = C.forward([s], ~blk), C.forward([s])
        for i, p in l["frags"]:
            d = np.hypot(X - p[0], Z - p[2]) + np.abs(C.y - p[1]) * .6; m, m0 = [float(np.where(r, d, 99).min()) for r in (R, R0)]
            if m > max(2.5, m0 + .8): bad.append((l["id"], i, round(m, 1), round(m0, 1)))
    print("   미리 셈: 열린 칸", int(al.sum()), "/", len(C.k), "샌 칸", n, "못 닿는 조각", bad)


def top(C, a): h = C.at(a[0], a[1]); return float(h[-1]) if len(h) else 0.


def fences(C, O, st=.5):
    """열린 땅 가장자리 가운데 사람이 넘어갈 수 있는 곳(안팎이 모두 갈 수 있는 칸)만 골라 선으로 이어요. 층이 여럿이면(다리·굴) 층마다"""
    out = []; e = max(.6, C.c * .8)
    for p in polys(O):
        for R in [p.exterior] + list(p.interiors):
            n = max(8, int(R.length / st)); T = [np.array(R.interpolate(R.length * i / n).coords[0]) for i in range(n)]; lev = []
            for i in range(n):
                a, b = T[i - 1], T[(i + 1) % n]; t = (b - a) / (np.linalg.norm(b - a) + 1e-9); N = np.array([t[1], -t[0]]); hs = []
                A, B = [np.concatenate([C.at(*(T[i] + N * s * d)) for d in (e * .5, e, e * 1.6)]) for s in (1, -1)]; A_, B_ = [np.concatenate([C.at(*(T[i] + N * s * d), True) for d in (e * .5, e, e * 1.6)]) for s in (1, -1)]; IN = np.r_[A_, B_]
                if not len(IN): lev.append(hs); continue
                for h in np.unique(IN.round(1)):                                # 안쪽에서 바깥으로 오르거나(.6) 뛰어내릴(1.6) 수 있는 높이
                    o_ = B if len(A_) and np.abs(A_ - h).min() < .3 else A
                    if len(o_) and ((o_ - h > -1.8) & (o_ - h < .8)).any() and all(abs(h - g) > 1.6 for g in hs): hs.append(float(h))
                lev.append(hs)
            used = [[False] * len(h) for h in lev]
            for i0 in range(n):
                for k0 in range(len(lev[i0])):
                    if used[i0][k0]: continue
                    run = []
                    for d in (1, -1):                                          # 앞뒤로 이어 가요(차·기둥 때문에 1.5 m 까지 빈 곳은 건너뛰어요)
                        i, y, gap, seg = i0, lev[i0][k0], 0, []
                        for _ in range(n - 1):
                            i = (i + d) % n; c = [(abs(h - y), k) for k, h in enumerate(lev[i]) if not used[i][k] and abs(h - y) < 1.1]
                            if not c:
                                gap += 1
                                if gap > 3: break
                                continue
                            k = min(c)[1]; used[i][k] = True; y = lev[i][k]; gap = 0; seg.append((i, y))
                        run = seg[::-1] + [(i0, lev[i0][k0])] + run if d == -1 else seg
                        if d == 1: used[i0][k0] = True; head = seg
                    P = [(*T[i], y) for i, y in run]
                    if len(P) < 2: P = [(*(T[run[0][0]] - (T[(run[0][0] + 1) % n] - T[run[0][0] - 1]) / 2), run[0][1]), (*(T[run[0][0]] + (T[(run[0][0] + 1) % n] - T[run[0][0] - 1]) / 2), run[0][1])]
                    out.append(tidy(P, C))
    return [r for r in out if r]


PATHS = []                                                                   # 조각까지 가는 길: 울타리를 곧게 펼 때 이 길을 가로막지 않게
def tidy(P, C):
    P = [np.array(p, float) for p in P]
    ext = lambda a, b: a + (a - b) / (np.linalg.norm((a - b)[:2]) + 1e-9) * .7 * np.array([1, 1, 0]); L = LineString([p[:2] for p in P]).length
    A, B = P[0], P[-1]; ch = float(np.linalg.norm((A - B)[:2]))
    CH = LineString([A[:2], B[:2]]) if ch > .1 else None
    if 1.5 < L < 24 and ch > L * .62 and not any(q.distance(CH) < 1.4 for q in PATHS):                                          # 짧은 길목은 곧게
        n = max(1, int(np.ceil(ch / 2))); Q = [A + (B - A) * i / n for i in range(n + 1)]
        for v in Q[1:-1]: h = C.at(v[0], v[1]); v[2] = h[np.abs(h - v[2]).argmin()] if len(h) and np.abs(h - v[2]).min() < 1.5 else v[2]
        P = Q
    else:
        k = [0]; ln = LineString([p[:2] for p in P]).simplify(.18); keep = {tuple(np.round(c, 4)) for c in ln.coords}; last = 0
        for i in range(1, len(P)):
            if i == len(P) - 1 or tuple(np.round(P[i][:2], 4)) in keep or np.linalg.norm((P[i] - P[last])[:2]) >= 2.4: k.append(i); last = i
        P = [P[i] for i in k]
    if len(P) > 1: P = [ext(P[0], P[1])] + P + [ext(P[-1], P[-2])]
    return [p.tolist() for p in P]


def pic(sc, C, O, K, G, paths, runs):
    top_ = np.full(C.W * C.H, -999.); np.maximum.at(top_, C.k, C.y); top_ = top_.reshape(C.H, C.W); m = C.m; lo, hi = np.percentile(top_[m], [1, 99]); h = np.clip((top_ - lo) / max(1, hi - lo) * 120 + 80, 0, 255); img = np.full((C.H, C.W, 3), 30, np.uint8); img[m] = np.stack([h] * 3, -1)[m]; f = max(1, int(round(1.0 / C.c * .5))); px = lambda x, z: (int((x - C.x0) / C.c), int((z - C.z0) / C.c))
    ov = img.copy()
    for p in polys(O): cv2.fillPoly(ov, [np.array([px(*c) for c in R.coords], np.int32) for R in [p.exterior] + list(p.interiors)], (120, 200, 120))
    ov[~m] = img[~m]; img = cv2.addWeighted(img, .55, ov, .45, 0)
    for k in K: cv2.polylines(img, [np.array([px(*p) for p in k], np.int32)], True, (0, 200, 255), 1)
    for p in paths: cv2.polylines(img, [np.array([px(*c) for c in p.coords], np.int32)], False, (255, 200, 0), 1)
    for R in runs: cv2.polylines(img, [np.array([px(*p[:2]) for p in R], np.int32)], False, (0, 0, 255), 3)
    for l in G:
        cv2.circle(img, px(l["start"][0], l["start"][2]), 6, (255, 0, 255), -1); cv2.putText(img, l["id"], px(l["start"][0], l["start"][2]), 0, .5, (255, 120, 255), 1)
        for _, p in l["frags"]: cv2.circle(img, px(p[0], p[2]), 4, (255, 90, 0), -1)
    b = O.bounds; a, c = px(b[0] - 40, b[1] - 40), px(b[2] + 40, b[3] + 40); img = img[max(0, a[1]):c[1], max(0, a[0]):c[0]]; s = min(1.0, 1900 / img.shape[1], 1500 / img.shape[0]); os.makedirs("/tmp/gmap", exist_ok=True); cv2.imwrite(f"/tmp/gmap/{sc}.jpg", cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [1, 88])


if __name__ == "__main__":
    for sc in sys.argv[1:]: make(sc); sys.stdout.flush()
