"""손으로 다시 그린 구역만큼 옛 모형을 걷어 내요: python3 -B tools/hand/cut.py paeru <옛 모형 폴더>
옛 모형(원본 폴더)에서 읽어 assets/walk 에 써요: 되풀이해 돌려도 결과가 같아요. 울타리에 걸친 땅 세모는 바깥쪽만 남겨 tools/hand/rim_<장면>.npz 에 적고, build.py 가 새 모형에 넣어요."""
import sys, os, json, gzip, struct, subprocess, shutil, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from glbread import read_triangles, raw
from build import ZONES
import still, drops, handkit
from check_cars import nudged
S = dict(baedari=dict(solid=["baedari", "baedari-town"], extra=["baedari-movers", "baedari-town"]), paeru=dict(solid=["chinatown", "chinatown-detail", "chinatown-detail-lite", "paeru-town"], extra=["chinatown-movers", "paeru-town"]), dapdong=dict(solid=["dapdong", "dapdong-town"], extra=["dapdong-movers", "dapdong-town"]), wolmi=dict(solid=["themepark", "wolmi-town"], extra=["themepark", "wolmi-town"]))      # 월미도: 동네 파일을 다섯 장면이 함께 써요(바닥 경계 줄도 장면마다)
EDGES = dict(wolmi=["wolmi-theme-park", "wolmi-observatory", "wolmi-sea-train", "incheon-lock"])
W = os.path.join(HERE, "..", "..", "assets", "walk")
_n = os.path.join(HERE, "..", "data", "car_nudge.json"); NUDGE = json.load(open(_n)) if os.path.exists(_n) else {}      # 벽·차에 닿아 옮긴 차 (tools/check_cars.py)
def zone(s): return unary_union([Polygon(importlib.import_module(m).ZONE) for m in ZONES[s]])
def extras(src, dst, Z, fix=None, ZG=None):
    b = raw(src); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); rest = b[20 + n:]; e = js["scenes"][0].get("extras") or {}; I = lambda x, z: Z.contains(Point(x, z)); IG = lambda x, z: (ZG or Z).contains(Point(x, z)); cnt = {}
    def drop(L, f, k): r = [q for q in L if not f(q)]; cnt[k] = cnt.get(k, 0) + len(L) - len(r); return r
    if e.get("signs"): e["signs"] = drop(e["signs"], lambda q: IG(q["at"][0], q["at"][2]), "간판")
    if e.get("fences"): e["fences"] = drop(e["fences"], lambda q: IG((q[0] + q[2]) / 2, (q[1] + q[3]) / 2) if len(q) in (4, 6) else IG(q[0], q[1]), "울타리")
    if e.get("parked"): e["parked"] = drop(e["parked"], lambda q: I(q[0], q[2]), "차")
    if e.get("parked"): nudged(e, NUDGE)
    if e.get("woodland"): e["woodland"] = drop(e["woodland"], lambda q: I(q[0], q[2]), "숲")
    if e.get("people") and isinstance(e["people"], list): e["people"] = drop(e["people"], lambda q: I(q[1], q[3]), "사람")
    for k, v in (e.get("foliage") or {}).items():
        if isinstance(v, list): e["foliage"][k] = drop(v, lambda q: I(q[0], q[2]), "나무")
    for k, v in ((e.get("night") or {}).get("glow") or {}).items(): e["night"]["glow"][k] = drop(v, lambda q: IG(q[0], q[2]), "불빛")
    if e.get("lines"): e["lines"] = drop(e["lines"], lambda q: I(q[0], q[1]), "산책객 줄")
    for k_, m_, r_ in (("cut", 16, .3), ("drop", 60, .2)):                      # 손으로 지은 구역이 동네 끝 너머로 나간 자리: 먼 땅을 비우고 먼 건물을 빼요(겹쳐 서지 않게)
        if len(e.get(k_) or ()) > 2:
            q_ = Polygon(e[k_]).buffer(0); o_ = [g for g in getattr(Z.difference(q_), "geoms", [Z.difference(q_)]) if g.area > 40]
            if o_: u_ = unary_union([q_] + [g.buffer(6).intersection(Z).buffer(-r_) for g in o_]); u_ = max(getattr(u_, "geoms", [u_]), key=lambda g: g.area); t_ = .2
            if o_:
                u_ = Polygon(u_.exterior)
                while len(u_.simplify(t_).exterior.coords) - 1 > m_: t_ *= 1.25
                e[k_] = [[round(v, 2) for v in p] for p in u_.simplify(t_).exterior.coords[:-1]]; print(k_, "넓힘", len(e[k_]), round(t_, 2), flush=True)
    fix and fix(js, e, I); j = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * ((4 - len(j) % 4) % 4); out = struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(rest)) + struct.pack("<I4s", len(j), b"JSON") + j + rest; open(dst, "wb").write(gzip.compress(out, 9)); print(os.path.basename(dst), "자료에서 뺀 것", cnt)
def rest(s, Z, b, T, c, up, ground):
    """울타리 안 건물(땅 넓이의 6할 넘게)의 둘레 90 cm 에서, 땅보다 50 cm 넘게 높은 옛 세모를 골라요. 이웃 건물 쪽은 빼고"""
    import cv2; B = [p for p, *_ in handkit.gov_all() if p.bounds[0] < b[2] and p.bounds[2] > b[0] and p.bounds[1] < b[3] and p.bounds[3] > b[1] and p.is_valid]; inn = [p.intersection(Z).area > .6 * p.area for p in B]
    if not any(inn): return np.zeros(len(T), bool), lambda x, z, y: False, None
    A = unary_union([p.buffer(.9, join_style=2) for p, i in zip(B, inn) if i]).difference(unary_union([p.buffer(.3, join_style=2) for p, i in zip(B, inn) if not i])).difference(Z.buffer(-.5)); shapely.prepare(A); q = .5; W_, H_ = int((b[2] - b[0] + 20) / q), int((b[3] - b[1] + 20) / q); g = np.full((H_, W_), 1e3, np.float32); k = np.flatnonzero(up & ground); y = T[k, :, 1].mean(1)
    for i in k[np.argsort(-y)]: cv2.fillPoly(g, [np.round((T[i][:, [0, 2]] - [b[0] - 10, b[1] - 10]) / q - .5).astype(np.int32)], float(T[i][:, 1].mean()))
    g = cv2.erode(g, np.ones((5, 5), np.uint8)); ix, iz = np.clip(((c[:, 0] - b[0] + 10) / q).astype(int), 0, W_ - 1), np.clip(((c[:, 2] - b[1] + 10) / q).astype(int), 0, H_ - 1); r = shapely.contains_xy(A, c[:, 0], c[:, 2]) & ground & (T[:, :, 1].max(1) > g[iz, ix] + .5) & (~up | (c[:, 1] > g[iz, ix] + .5)); hi = lambda x, z, y: A.contains(Point(x, z)) and y > g[int(np.clip((z - b[1] + 10) / q, 0, H_ - 1)), int(np.clip((x - b[0] + 10) / q, 0, W_ - 1))] + .5; print("삐져나온 옛 조각", int((r & ~shapely.contains_xy(Z, c[:, 0], c[:, 2])).sum())); return r, hi, (g, b, q)
KILLED = []                                                                                  # 통째로 걷은 옛 건물의 자리(간판·불빛도 함께 걷어요)
def parts(T, zb, Z, c, ci, ar, up, ground, g, b, q):
    """울타리에 걸린 옛 건물을 덩어리로 나눠 정해요 → (통째로 걷을 세모, 손대지 않을 세모, 덩어리 번호)
    · 절반 넘게(5.5할) 울타리 안이면 남은 반쪽도 걷고, 그 벽에 붙어 있던 창·간판·지붕 장식도 함께 걷어요(반쪽 난 건물, 허공에 뜬 창이 남지 않게)
    · 창틀·실외기처럼 작은 덩어리는 세모 하나하나가 아니라 통째로 걷거나 통째로 남겨요"""
    from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
    n = len(T); V, inv = np.unique(np.round(T.reshape(-1, 3), 2), axis=0, return_inverse=True); inv = inv.reshape(-1, 3); l = connected_components(coo_matrix((np.ones(n * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(len(V),) * 2))[1][inv[:, 0]]; k = l.max() + 1
    lo, hi = np.full((k, 3), 1e9), np.full((k, 3), -1e9); np.minimum.at(lo, l, T.min(1)); np.maximum.at(hi, l, T.max(1)); sz = hi - lo; h = np.maximum(sz[:, 0], sz[:, 2]); m = (lo + hi) / 2; tot = np.bincount(l, ar, k); f = np.bincount(l, ar * ci, k) / np.maximum(tot, 1e-9); gx, gz = np.clip(((m[:, 0] - b[0] + 10) / q).astype(int), 0, g.shape[1] - 1), np.clip(((m[:, 2] - b[1] + 10) / q).astype(int), 0, g.shape[0] - 1); base = g[gz, gx]; ok = np.bincount(l, ~ground, k) == 0
    big = ok & (sz[:, 1] > 2.3) & (h > 2.5) & (h <= 27) & (tot > 12) & (f >= .55) & (f < .9999); kill = big.copy(); foot = [unary_union([Polygon(t[:, [0, 2]]).buffer(.01) for t in T[(l == i) & up]]).buffer(.55, join_style=2) if ((l == i) & up).any() else shapely.box(lo[i, 0], lo[i, 2], hi[i, 0], hi[i, 2]).buffer(.4) for i in np.flatnonzero(big)]
    small = ok & (h <= 3.6) & (sz[:, 1] <= 4.6) & ((sz[:, 1] > .25) | (lo[:, 1] > base + .5)); part = small & (f > 1e-3) & (f < .999); kill |= part & (f >= .5); hold = part & (f < .5)
    if foot:
        F = unary_union(foot); shapely.prepare(F); near = ok & (h <= 6) & ~big & (f < .999) & shapely.contains_xy(F, m[:, 0], m[:, 2]) & (lo[:, 1] > base + .35); kill |= near; hold &= ~near; KILLED.extend(foot)
    print("통째로 걷은 반쪽 건물", int(big.sum()), "작은 덩어리 걷음", int((kill & ~big).sum()), "남김", int(hold.sum()), [(m[i].round().astype(int).tolist(), h[i].round(1).item(), round(float(f[i]), 2)) for i in np.flatnonzero(big)]); return kill[l], hold[l], l
def clipped(t, Z):
    """선 벽 세모에서 울타리 바깥쪽만: 땅에 비친 긴 쪽(u)을 울타리로 자르고, 그 구간만 남긴 다각형 → 세모들"""
    q = t[:, [0, 2]]; e = [(np.hypot(*(q[i] - q[j])), i, j) for i, j in ((0, 1), (1, 2), (2, 0))]; L, i, j = max(e)
    if L < .02: return [] if Z.contains(Point(*q.mean(0))) else [t]
    o, d = q[i], (q[j] - q[i]) / L; w = LineString([q[i], q[j]]).difference(Z); u = (q - o) @ d; out = []
    for g in getattr(w, "geoms", [w]):
        if g.is_empty or g.length < .02: continue
        a, b_ = sorted(((np.array(g.coords[0]) - o) @ d, (np.array(g.coords[-1]) - o) @ d)); poly = [(t[k], u[k]) for k in range(3)]
        for lim, sg in ((a, 1), (b_, -1)):
            new = []
            for (p0, u0), (p1, u1) in zip(poly, poly[1:] + poly[:1]):
                k0, k1 = sg * (u0 - lim) >= -1e-9, sg * (u1 - lim) >= -1e-9
                if k0: new.append((p0, u0))
                if k0 != k1: v = (lim - u0) / (u1 - u0); new.append((p0 + (p1 - p0) * v, lim))
            poly = new
            if len(poly) < 3: break
        if len(poly) >= 3: out += [np.array([poly[0][0], poly[k][0], poly[k + 1][0]]) for k in range(1, len(poly) - 1)]
    return out
# 다른 바닥이 덮어 온 자리: (도형, 이 높이 위, 이 높이 아래, 옆벽 아랫높이)
TRIMS = dict(paeru=[([(387.2, 13.2), (381.7, 27.2), (373.32, 23.91), (378.82, 9.91)], 50.155, 51.2, 50.1)])          # 자유공원 무대(윗면 50.16): '화장실 앞' 판돌이 북쪽 모서리를 덮고 있었어요
TONE = dict(dapdong=[[-2, -11.5, 49, 11.5, 9., 40, 103, 1.85, 2.05, 2.3], [-2, -11.5, 49, 11.5, 2., 9., 103, 1.55, 1.75, 2.0], [-58.5, -53.6, -44, -34.5, -17, 3, 126, 1.62, .86, .8]])      # 옛 모형의 빛깔만 고쳐요: 성당 지붕(위성·항공 사진에서는 밝은 잿빛 슬레이트)
def voids(s):
    """지은 방 안으로 뚫고 들어온 옛 건물 벽·축대를 걷을 자리: (볼록한 네모, 이 높이 위, 이 높이 아래). 이름이 town 으로 시작하는 덩어리만 잘라요"""
    if s != "baedari": return []
    import dongin_station as D; q = D.quad4; r = lambda *a: [tuple(p) for p in Polygon(q(D.FS, *a)).exterior.coords[:-1]]; e = .02
    return [(r(D.HX0 + e, D.HX1 - e, D.HZ0 + e, D.HZ1 - e), D.YH - 1.5, D.HT + .12), (r(D.LX0 + e, D.LX1 - e, D.LZ0 + .7, D.HZ0 + .1), D.YH - 1.5, 3.32)]      # 승강장으로 오르는 계단통은 자르지 않아요(위가 철길 자갈이에요)
def carve(P, C, nm, N, V):
    """V 의 각기둥 안에 든 세모를 걷고 밖에 남는 조각을 돌려줘요: (걷을 세모 번호, 조각들)"""
    dead, out = np.zeros(len(P), bool), []; tw = np.array([k.startswith("town") for k in nm])[N]; todo = {}
    for q, y0, y1 in V:
        q = np.array(q, float); q = q if Polygon(q).exterior.is_ccw else q[::-1]; pl = [(np.array([d[1], 0., -d[0]]), float(a[0] * d[1] - a[1] * d[0])) for a, b in zip(q, np.roll(q, -1, 0)) for d in [(b - a) / np.hypot(*(b - a))]] + [(np.array([0, 1., 0]), y1), (np.array([0, -1., 0]), -y0)]      # n·p > k 이면 밖
        lo, hi = P.min(1), P.max(1); c = np.flatnonzero(tw & (hi[:, 0] > q[:, 0].min()) & (lo[:, 0] < q[:, 0].max()) & (hi[:, 2] > q[:, 1].min()) & (lo[:, 2] < q[:, 1].max()) & (lo[:, 1] < y1) & (hi[:, 1] > y0)); c = [i for i in c if not any((P[i] @ n > k - 1e-6).all() for n, k in pl)]
        for i in c:
            new = []
            for poly in todo.get(i, [P[i]]):
                keep = []
                for n, k in pl:
                    if len(poly) < 3: break
                    e = poly @ n - k; ins, ous = [], []
                    for j in range(len(poly)):
                        a, b, ea, eb = poly[j], poly[(j + 1) % len(poly)], e[j], e[(j + 1) % len(poly)]; (ous if ea > 0 else ins).append(a)
                        if (ea > 0) != (eb > 0): x = a + (b - a) * ea / (ea - eb); ins.append(x); ous.append(x)
                    if len(ous) >= 3: keep.append(np.array(ous))
                    poly = np.array(ins) if len(ins) >= 3 else np.zeros((0, 3))
                new += keep if len(poly) >= 3 else [todo.get(i, [P[i]])[0]] if len(todo.get(i, [1])) == 1 else keep
                if len(poly) >= 3: dead[i] = True
            todo[i] = new
    for i in np.flatnonzero(dead):
        for g in todo[i]:
            for j in range(1, len(g) - 1):
                t = np.array([g[0], g[j], g[j + 1]]); n = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(n)
                if L > 1e-4: out.append(np.r_[t.ravel(), C[i].astype(float).mean(0), float(abs(n[1]) < .5 * L)])
    return dead, out
def main(s, base):
    if s == "wolmi": handkit.GOV_ = []                                          # 월미도 좌표로 옮긴 건물 자료는 없어요
    Z = zone(s); shapely.prepare(Z); zb = Z.boundary; shapely.prepare(zb); rim = []; stood = []; low_, off_ = [], []; mo = next(p for p in ("/home/claude/mo/package.json", "/home/claude/gt/package.json") if os.path.exists(p))
    for f in S[s]["solid"]:
        src, dst = os.path.join(base, f + ".glb"), os.path.join(W, f + ".glb"); shutil.copy(src, dst); P, C, G, N, nm, _ = read_triangles(src); folk = [(v, still.body(P, v)[0]) for v in still.find(P, C)]; b = unary_union([Z] + [Polygon(q_) for m_ in ZONES[s] for q_, _ in getattr(importlib.import_module(m_), "GONE", ())]).bounds; lo, hi = P.min(1), P.max(1); m = (lo[:, 0] < b[2]) & (hi[:, 0] > b[0]) & (lo[:, 2] < b[3]) & (hi[:, 2] > b[1])
        dup = drops.picked(s, P, C, handkit.gov_all); m |= dup                                       # 정자·안내소 자리에 겹쳐 선 집(drops.py)
        for _v, i in folk: m[i] = True
        lf = os.path.join(HERE, "..", "data", f"loose_{s}.json"); air = np.zeros(len(P), bool)     # 벽 없이 허공에 떠 있던 옛 창·상자(민벽에 창을 붙인 뒤 벽이 바뀐 자리) — 구역 밖이어도 걷어요
        if os.path.exists(lf):
            for q_ in json.load(open(lf)): air |= ((lo >= np.array(q_[:3]) - (.2, .35, .2)) & (hi <= np.array(q_[3:]) + (.2, .12, .2))).all(1)      # 창턱·물받이까지
        m |= air
        for m_ in ZONES[s]:                                                   # OVER = [(도형, 높이)]: 이 도형 안에서 그 높이보다 위에 있는 것(다리 위 자갈·레일·전차선)은 구역 안이어도 남겨요
            for q_, y_ in getattr(importlib.import_module(m_), "OVER", ()): q_ = Polygon(q_); shapely.prepare(q_); m &= ~((lo[:, 1] > y_) & shapely.contains_xy(q_, P[:, :, 0].mean(1), P[:, :, 2].mean(1)))
        m = np.flatnonzero(m); T = P[m]; ins = shapely.contains_xy(Z, T[:, :, 0].ravel(), T[:, :, 2].ravel()).reshape(-1, 3); c = T.mean(1); ci = shapely.contains_xy(Z, c[:, 0], c[:, 2]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); up = np.abs(n[:, 1]) > .5 * L
        pl = shapely.polygons(np.concatenate([T[:, :, [0, 2]], T[:, :1, [0, 2]]], 1)); cross = up & (L > 1e-5); cross[cross] = shapely.intersects(zb, pl[cross]); ground = np.array(["people" not in nm[i] for i in N[m]]); gone = np.zeros(len(T), bool)
        for m_ in ZONES[s]:                                                   # 구역 밖으로 걸친, 실제로는 없는 옛 건물: 벽과 지붕을 통째로 걷어요(땅은 남겨요). GONE = [(도형, 땅 높이 점들 [(x, z, y), …]), …]
            for q_, h_ in getattr(importlib.import_module(m_), "GONE", ()): h_ = np.array(h_, float); A_ = np.linalg.lstsq(np.c_[h_[:, :2], np.ones(len(h_))], h_[:, 2], rcond=None)[0]; gone |= shapely.contains_xy(Polygon(q_), c[:, 0], c[:, 2]) & (~up | (c[:, 1] > c[:, [0, 2]] @ A_[:2] + A_[2] + .35)) & ground
        gone |= dup[m] | air[m]
        r_, high, gr = rest(s, Z, b, T, c, up, ground); gone |= r_                                # 구역 안에서 새로 지은 건물의 옛 지붕·벽 가운데 울타리 밖으로 한 뼘쯤 삐져나온 조각(공중에 뜬 파편)
        crossv = np.zeros(len(T), bool); keep_ = crossv
        if gr is not None:
            kl, keep_, comp = parts(T, zb, Z, c, ci, L / 2, up, ground, *gr); gone |= kl; crossv = ~up & (L > 1e-5) & ground & ~gone & ~keep_; ii = np.flatnonzero(crossv); lines_ = shapely.linestrings([[T[i][a][[0, 2]], T[i][b2][[0, 2]]] for i in ii for a, b2 in [max(((0, 1), (1, 2), (2, 0)), key=lambda ab: np.hypot(*(T[i][ab[0]] - T[i][ab[1]])[[0, 2]]))]]) if len(ii) else []; crossv[ii] = shapely.intersects(zb, lines_) if len(ii) else False; cross &= ~keep_
        cross &= ~gone; cut = (ins.all(1) & ~cross) | (ci & ~cross) | gone; cut = (cut & ~keep_) | crossv | air[m]; k = 0                                     # 세 꼭짓점이 모두 구역 안이어도 그 사이로 바깥 골목이 지나는 큰 땅 세모는 통째로 걷지 않고 바깥쪽을 남겨요(안 그러면 골목 바닥에 구멍이 나요)
        for q_, lo_y, hi_y, wy in TRIMS.get(s, ()):                                # 도형 안으로 덮어 온 바닥 판(예: 공원 무대 모서리를 덮은 판돌): 도형 안쪽만 도려내고, 잘린 자리에 옆벽을 세워요
            Q_ = Polygon(q_).buffer(0); shapely.prepare(Q_); flat = up & ground & ~cut & (T[:, :, 1].min(1) > lo_y - 1.2) & (T[:, :, 1].max(1) > lo_y) & (T[:, :, 1].max(1) < hi_y) & (L > 1e-5) & ((lambda q: (q[:, :3].sum(1) > 100) | (q[:, 1] > q[:, 0]) & (q[:, :3].sum(1) > 40))(C[m].astype(float).mean(1)));          # 밝은 포장 판과 흙만(나무 살 가림판 같은 물건은 그대로)
            flat[flat] = shapely.intersects(Q_, pl[flat])
            for i in np.flatnonzero(flat):
                o = pl[i].difference(Q_)
                if pl[i].intersection(Q_).area < 2e-3: continue
                cut[i] = True; A = T[i]; col_ = C[m[i]].astype(float).mean(0); co = np.linalg.solve(np.c_[A[:, [0, 2]], np.ones(3)], A[:, 1])
                for g in getattr(o, "geoms", [o]):
                    if g.geom_type != "Polygon" or g.area < 1e-3: continue
                    for t in shapely.constrained_delaunay_triangles(g).geoms: v = np.array(t.exterior.coords)[:3]; V_ = np.c_[v[:, 0], v @ co[:2] + co[2], v[:, 1]]; nn = np.cross(V_[1] - V_[0], V_[2] - V_[0]); rim.append(np.r_[(V_ if nn[1] > 0 else V_[::-1]).ravel(), col_, 0.]); k += 1
                if A[:, 1].min() < wy + .2: continue
                w = pl[i].intersection(Q_.exterior)
                for g in getattr(w, "geoms", [w]):
                    if g.geom_type != "LineString" or g.length < .02: continue
                    for a, b2 in zip(g.coords, g.coords[1:]):
                        a, b2 = np.array(a), np.array(b2); ya, yb = a @ co[:2] + co[2], b2 @ co[:2] + co[2]; P4 = [np.array([a[0], wy, a[1]]), np.array([b2[0], wy, b2[1]]), np.array([b2[0], yb, b2[1]]), np.array([a[0], ya, a[1]])]; mm = (a + b2) / 2; n_ = np.array([b2[1] - a[1], -(b2[0] - a[0])]) / (np.hypot(*(b2 - a)) + 1e-9); inq = Q_.contains(Point(*(mm + n_ * .05))); P4 = P4 if inq == (np.cross(P4[1] - P4[0], P4[2] - P4[0])[[0, 2]] @ n_ > 0) else P4[::-1]
                        for t3 in ((0, 1, 2), (0, 2, 3)): rim.append(np.r_[np.array([P4[v] for v in t3]).ravel(), np.array([col_[0] * .8, col_[1] * .8, col_[2] * .78, col_[3]]), 1.]); k += 1
            vt_ = ~up & ground & ~cut & (T[:, :, 1].max(1) > lo_y) & (T[:, :, 1].max(1) < hi_y) & (T[:, :, 1].min(1) > lo_y - 1.) & ((lambda q: (q[:, :3].sum(1) > 100) | (q[:, 1] > q[:, 0]) & (q[:, :3].sum(1) > 40))(C[m].astype(float).mean(1))) & shapely.contains_xy(Q_.buffer(.02), c[:, 0], c[:, 2]); cut |= vt_          # 걷어 낸 판의 옆면
            print("도려낸 판", int(flat.sum()))
        for v, i in folk:                                             # 옛 모형에 굳어 있던 사람: 통째로 걷고, 구역 밖이면 그 자리(머리 높이 → 땅 높이)를 적어 걷는 사람을 세워요
            cut |= np.isin(m, i); stood += [] if Z.contains(Point(v[0], v[2])) else [[round(float(v[0]), 2), round(float(P[i][:, :, 1].min()), 2), round(float(v[2]), 2), 1 if v[1] - P[i][:, :, 1].min() > 1.4 else .8]]

        wall_ = np.flatnonzero(~up & ground & (L > 1.) & ~gone); wt = cKDTree(c[wall_]) if len(wall_) else None
        for i in np.flatnonzero(crossv):                                          # 벽: 울타리에서 반듯하게 잘라요(세모째 걷으면 톱니처럼 찢겨 보여요)
            for v in clipped(T[i], Z): rim.append(np.r_[v.ravel(), C[m[i]].astype(float).mean(0), 1.]); k += 1
        if gr is not None and wt is not None:                                     # 잘린 건물의 마구리: 울타리를 따라 지붕에서 땅까지 벽을 세워 속이 들여다보이지 않게
            G_, bb, q_ = gr; roof_ = np.flatnonzero(cross & ground); gx, gz = np.clip(((c[roof_, 0] - bb[0] + 10) / q_).astype(int), 0, G_.shape[1] - 1), np.clip(((c[roof_, 2] - bb[1] + 10) / q_).astype(int), 0, G_.shape[0] - 1); roof_ = roof_[c[roof_, 1] > G_[gz, gx] + 2.2]; nc = 0
            for i in roof_:
                A = T[i]; q = np.c_[A[:, [0, 2]], np.ones(3)]
                try: co = np.linalg.solve(q, A[:, 1])
                except np.linalg.LinAlgError: continue
                w = pl[i].intersection(Z.boundary)
                for g in getattr(w, "geoms", [w]):
                    if g.geom_type != "LineString" or g.length < .05: continue
                    for a, b2 in zip(g.coords, g.coords[1:]):
                        a, b2 = np.array(a), np.array(b2); mm = (a + b2) / 2; d_, j = wt.query([mm[0], c[i, 1] - 1.2, mm[1]], distance_upper_bound=9)
                        if not np.isfinite(d_) or np.hypot(*(b2 - a)) < .05: continue
                        y0 = float(G_[int(np.clip((mm[1] - bb[1] + 10) / q_, 0, G_.shape[0] - 1)), int(np.clip((mm[0] - bb[0] + 10) / q_, 0, G_.shape[1] - 1))]) - .3; ya, yb = a @ co[:2] + co[2], b2 @ co[:2] + co[2]; P4 = [np.array([a[0], y0, a[1]]), np.array([b2[0], y0, b2[1]]), np.array([b2[0], yb, b2[1]]), np.array([a[0], ya, a[1]])]; n_ = np.array([b2[1] - a[1], -(b2[0] - a[0])]); n_ = n_ / np.linalg.norm(n_); inz = Z.contains(Point(*(mm + n_ * .05))); P4 = P4 if inz == (np.cross(P4[1] - P4[0], P4[2] - P4[0])[[0, 2]] @ n_ > 0) else P4[::-1]
                        for t3 in ((0, 1, 2), (0, 2, 3)): rim.append(np.r_[np.array([P4[v] for v in t3]).ravel(), C[m[wall_[j]]].astype(float).mean(0), 1.]); nc += 1
            print("마구리 벽 세모", nc)
        for i in np.flatnonzero(cross & ground):
            try: o = pl[i].difference(Z)
            except Exception: continue
            if o.area > pl[i].area * .985: continue
            if o.area < 1e-3: cut[i] = True; continue
            cut[i] = True; A = T[i]; q = np.c_[A[:, [0, 2]], np.ones(3)]
            try: co = np.linalg.solve(q, A[:, 1])
            except np.linalg.LinAlgError: continue
            for g in getattr(o, "geoms", [o]):
                if g.geom_type != "Polygon" or g.area < .004: continue
                e_ = g.representative_point()
                if high(e_.x, e_.y, np.array([e_.x, e_.y]) @ co[:2] + co[2]): off_.append(g); continue                    # 걷어 낸 건물의 지붕 끝
                for t in shapely.constrained_delaunay_triangles(g).geoms: v = np.array(t.exterior.coords)[:3]; V_ = np.c_[v[:, 0], v @ co[:2] + co[2], v[:, 1]]; nn = np.cross(V_[1] - V_[0], V_[2] - V_[0]); rim.append(np.r_[(V_ if nn[1] > 0 else V_[::-1]).ravel(), C[m[i]].astype(float).mean(0), 0.]); k += 1
        if gr is not None:                                                       # 걷어 낸 지붕 밑에 땅이 없던 자리를 메우려고 적어 둬요
            G_, bb, q_ = gr; off_ += [v.difference(Z) for v in pl[(r_ | gone) & up & (L > 1e-5) & ~shapely.contains_xy(Z.buffer(-1), c[:, 0], c[:, 2])]]; gx, gz = np.clip(((c[:, 0] - bb[0] + 10) / q_).astype(int), 0, G_.shape[1] - 1), np.clip(((c[:, 2] - bb[1] + 10) / q_).astype(int), 0, G_.shape[0] - 1); low_ += list(pl[up & ~cut & (L > 1e-5) & (c[:, 1] < G_[gz, gx] + .9)]); fill_ = (G_ if not isinstance(locals().get("fill_"), tuple) else np.minimum(G_, fill_[0]), bb, q_)
        for m_ in ZONES[s]:                                                   # 걷어 낸 옛 건물(GONE)의 자투리(울타리 밖에 남은 지붕 끝과 마구리 벽)도 남기지 않아요
            for q_, h_ in getattr(importlib.import_module(m_), "GONE", ()):
                h_ = np.array(h_, float); A_ = np.linalg.lstsq(np.c_[h_[:, :2], np.ones(len(h_))], h_[:, 2], rcond=None)[0]; g_ = Polygon(q_).buffer(.4); rim = [v for v in rim if not (g_.contains(Point(v[[0, 3, 6]].mean(), v[[2, 5, 8]].mean())) and max(v[[1, 4, 7]]) > np.array([v[[0, 3, 6]].mean(), v[[2, 5, 8]].mean()]) @ A_[:2] + A_[2] + 1.)]
        vd = voids(s); dead, new_ = carve(P, C, nm, N, vd) if vd else (np.zeros(len(P), bool), []); rim += new_; k += len(new_); vd and print("방 안에서 걷은 옛 벽", int(dead.sum()), "남긴 조각", len(new_))
        json.dump({"cut": np.concatenate([c[cut], P[dead].mean(1)]).round(4).tolist(), **({"tone": TONE[s]} if s in TONE else {})}, open("/tmp/hand-cut.json", "w")); r = subprocess.run(["node", os.path.join(HERE, "..", "mend_glb.mjs"), dst, "/tmp/hand-cut.json"], capture_output=True, text=True, env={**os.environ, "MO": mo}); print(f, "걷을 세모", int(cut.sum()), "가장자리 조각", k, "|", (r.stdout or r.stderr).strip()[-160:])
    if off_:
        A_ = unary_union([v.buffer(.02) for v in off_ if not v.is_empty and v.area > 1e-3]); shapely.prepare(A_); lo_ = [v for v in low_ if v.intersects(A_)]; rl = [Polygon(np.array(v[:9]).reshape(3, 3)[:, [0, 2]]).buffer(.01) for v in rim if not v[13]]; A_ = A_.difference(unary_union([v.buffer(.02) for v in lo_ + rl] + [Z])).buffer(-.06).buffer(.1); G_, bb, q_ = fill_; col = np.r_[np.median([v[9:13] for v in rim if not v[13]], 0), 0.]; a_ = 0
        for g in getattr(A_, "geoms", [A_]):
            if g.geom_type != "Polygon" or g.area < .05: continue
            g = g.simplify(.05); a_ += g.area
            for t in shapely.constrained_delaunay_triangles(g).geoms: v = np.array(t.exterior.coords)[:3]; y = [float(G_[int(np.clip((z - bb[1] + 10) / q_, 0, G_.shape[0] - 1)), int(np.clip((x - bb[0] + 10) / q_, 0, G_.shape[1] - 1))]) - .03 for x, z in v]; V_ = np.c_[v[:, 0], y, v[:, 1]]; nn = np.cross(V_[1] - V_[0], V_[2] - V_[0]); max(y) < 900 and rim.append(np.r_[(V_ if nn[1] > 0 else V_[::-1]).ravel(), col])
        print("지붕 밑 빈 땅 메움 %.1f m2" % a_)
    Zc = Z.buffer(.3, join_style=2).buffer(-.3, join_style=2).buffer(-.03); shapely.prepare(Zc); n0 = len(rim); rim = [v for v in rim if not (v[13] and Zc.contains(Point(v[[0, 3, 6]].mean(), v[[2, 5, 8]].mean())))]; n0 - len(rim) and print("맞붙은 두 구역 사이 실틈에 선 마구리 벽을 걷음", n0 - len(rim))      # 구역끼리 맞닿은 줄에 벽이 서서 길을 가리는 일을 막아요
    np.savez_compressed(os.path.join(HERE, f"rim_{s}.npz"), r=np.array(rim, np.float32)); fxs = [f for f in (getattr(importlib.import_module(m), "old_fix", None) for m in ZONES[s]) if f]; fx = lambda js, e, I: ([f(js, e, I) for f in fxs], e.update(still=stood))
    ZK = unary_union(KILLED + [Polygon()])
    for f in S[s]["extra"]: extras(os.path.join(W if f in S[s]["solid"] else base, f + ".glb"), os.path.join(W, f + ".glb"), Z, fx if "movers" in f else None, unary_union([Z, ZK] + [Polygon(q_) for m_ in ZONES[s] for q_, _ in getattr(importlib.import_module(m_), "GONE", ())]))
    # 옛 바닥 경계 줄과 덮개(도려낸 자리의 것도 걷어요)
    ZE = unary_union([Z] + [Polygon(q_).buffer(.06) for q_, *_ in TRIMS.get(s, ())]); shapely.prepare(ZE)
    if s in EDGES: [edges_(os.path.join(base, f"edges_{q}.json"), os.path.join(W, "edges", f"{q}.json"), Z, ZE) for q in EDGES[s]]; return
    if not os.path.exists(os.path.join(base, "edges.json")): print("바닥 경계 줄 없음"); return               # 배다리 장면에는 옛 바닥 경계 줄이 없어요
    edges_(os.path.join(base, "edges.json"), os.path.join(W, "edges", f"{s}.json"), Z, ZE)
def edges_(src, dst, Z, ZE):
    J = json.load(open(src)); k2, n2, p2, b2 = [], [], [], []; o = h = 0; gone = 0
    for k, n in zip(J["k"], J["n"]):
        a = np.array(J["p"][o * 4:(o + n) * 4]).reshape(-1, 4); o += n; bl = k[0] in (4, 5); H = J["b"][h * 4:(h + n) * 4] if bl else None; h += n if bl else 0; X = a.cumsum(0) * [.01, .01, .002, .002]; i = shapely.contains_xy(ZE, X[:, 0], X[:, 1])
        if not i.any(): k2.append(k); n2.append(n); p2 += a.ravel().tolist(); bl and b2.extend(H); continue
        gone += 1; R = a.cumsum(0); st = None                                  # 울타리 밖 토막만 남겨요
        for q in range(n + 1):
            out = q < n and not i[q]
            if out and st is None: st = q
            if not out and st is not None:
                if q - st >= 2: v = R[st:q]; kk = list(k); kk[3] = 0; k2.append(kk); n2.append(q - st); p2 += np.r_[v[:1], np.diff(v, axis=0)].ravel().astype(int).tolist(); bl and b2.extend(H[st * 4:q * 4])
                st = None
    q2 = []; g2 = 0
    for q in J["q"]:
        t = np.array(q[4:]).reshape(-1, 3).cumsum(0).reshape(-1, 3, 3); m = (t * [.01, .002, .01]).mean(1); i = shapely.contains_xy(ZE, m[:, 0], m[:, 2]); g2 += int(i.sum()); t = t[~i]
        if len(t): v = t.reshape(-1, 3); q2.append([*map(int, q[:4]), *v[0].tolist(), *np.diff(v, axis=0).ravel().tolist()])
    w2 = [q for q in J["w"] if not Z.contains(Point((q[0] + q[2]) / 200, (q[1] + q[3]) / 200))]; J.update(k=k2, n=n2, p=p2, b=b2, q=q2, w=w2); json.dump(J, open(dst, "w"), separators=(",", ":")); print("경계 줄", gone, "덮개 세모", g2, "막은 자리", len(J["w"]))
def inside_(s):
    """다시 걷어 낸 동네 모형의 가게 속을 간판·업종에 맞게(모르는 칸은 비워 둬요: tools/shop_inside.py)"""
    import shop_inside; [shop_inside.main(os.path.join(W, f + ".glb"), False) for f in S[s]["solid"] if f.endswith("-town")]
if __name__ == "__main__": main(*sys.argv[1:3]); inside_(sys.argv[1])
