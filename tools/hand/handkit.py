"""손으로 다시 그리는 동네 구역 도구. (2026-12-27)

자동 규칙으로 만들던 둘레 동네(make_town.py) 대신, 위성사진 위에 눈금을 씌워 잰 길·보도·축대·잔디 자리를 하나하나 적어 바닥을 그려요.
구역마다 파일 하나(예: paeru_jeondong.py)가 '무엇이 어디에 있는지'만 적고, 여기서는 그것을 높이에 맞춰 세모로 나누고 경계석·측구·차선·담·난간을 세워요.
사진·지도 그림은 저장하지 않아요. 좌표는 장면 미터(x 동쪽, z 남쪽, y 위)예요."""
import json, math, os, sys
os.environ.setdefault("FOLIAGE", "1")
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); sys.path.insert(0, TOOLS)
import shapely, triangle as TRI
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box as sbox
import shapely.ops, shapely.affinity
from shapely.ops import unary_union, linemerge
from shapely.strtree import STRtree
import townkit as K
NUDGE = json.load(open(os.path.join(TOOLS, 'data', 'car_nudge.json')))
from townkit import Town, Sky, V, M, H, Fr, ST, out_n, ring_cw, obb, PL, pack_facades, pack_mesh, shade, tint, cap, cone_
from glbkit import _TAGQ, Mesh, _write_packed, take_foliage, FOLIAGE, tree_mark, bush_mark
polys = lambda g: [g] if g.geom_type == "Polygon" and not g.is_empty else [q for h in getattr(g, "geoms", []) for q in polys(h)]
EARTH_ = {114: 90, 111: 91, 104: 92, 121: 93, 94: 94}                                # 흙을 받치는 담(축대) 번호: 무늬는 같고, 게임이 카메라 앞을 걷어 낼 때 지우지 않아요(지우면 땅속 허공이 보여요)
def earth(c):
    f = c[0] * _TAGQ; t = round(((f - math.floor(f)) - .2) / .6 * 256); return [(math.floor(f) + .2 + EARTH_.get(t, t) / 256 * .6) / _TAGQ, *c[1:]]
lines = lambda g: [g] if g.geom_type in ("LineString", "LinearRing") and not g.is_empty else [q for h in getattr(g, "geoms", []) for q in lines(h)]
Mesh.cbox = lambda m, c, size, col, yaw=0., top=None: m.box((c[0], c[1] - size[1] / 2, c[2]), size, col, yaw, top)      # 가운데 점으로 적는 상자(glbkit 의 box 는 바닥 점)
def safe_(f, a, b):
    """도형 셈: 거의 겹친 변 때문에 막히면 0.01 mm 눈금에 맞춰 다시 셈해요"""
    try: return f(a, b)
    except shapely.errors.GEOSException: return f(shapely.make_valid(a), shapely.make_valid(b), grid_size=1e-5)
cr2 = lambda a, b: float(a[0] * b[1] - a[1] * b[0])
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def nse(x, z, s_): return .5 + .5 * np.sin(x * s_ + 1.3 * np.sin(z * s_ * .7)) * np.sin(z * s_ * 1.1 + 2.0 * np.sin(x * s_ * .45 + 1))

# 바닥 갈래: (빛깔, 재질, 올라앉는 높이, 세모 넓이)
KIND = dict(road=("#84817a", "asph", 0, 7), alley=("#8b8880", "asph2", 0, 7), patch=("#6f6d68", "asph", .004, 7), sett=("#7b7a76", "bpave", 0, 5), red=("#a0564a", "asph", .003, 6),
            gutter=("#b3a894", "stucco", .003, 5), kerb=("#c4c1b8", "stone", 0, 4), walk=("#c3beb3", "slab", .12, 5), wblock=("#b9b8b2", "bpave", .12, 5), bluish=("#b4bcc2", "bpave", .12, 5), brickred=("#a5543f", "bpave", .124, 4),
            conc=("#b0aca2", "stucco", .03, 8), lot=("#87847c", "asph2", .02, 8), deck=("#c9c7c0", "stucco", .02, 14), lawn=("#7f9a4a", "turf", .06, 5), scrub=("#77803f", "turf", .02, 5), soil=("#a08a6c", "stucco", .02, 6), turfmat=("#4f9a3c", "turf", .03, 6), stone=("#c6c2b8", "slab", .04, 5))

MATES = []                                                                    # 같은 장면에서 먼저 지은 구역들(build.py 가 채워요)
class Hand:
    def __init__(s, name, zone, ctl, seed=11, smooth=.05, join=None, free=()):
        s.name, s.Z, s.W = name, Polygon(zone), Town(seed); s.W.real_only = True; s.R = s.W.R; q = np.array(ctl, float); _, k = np.unique(np.round(q[:, :2], 1), axis=0, return_index=True); q = q[np.sort(k)]
        from scipy.interpolate import RBFInterpolator
        f = RBFInterpolator(q[:, :2], q[:, 2], kernel="thin_plate_spline", smoothing=smooth); b = s.Z.bounds; s.g = .5; s.x0, s.z0 = b[0] - 4, b[1] - 4; nx, nz = int((b[2] - b[0] + 8) / s.g) + 2, int((b[3] - b[1] + 8) / s.g) + 2
        X, Zz = np.meshgrid(s.x0 + np.arange(nx) * s.g, s.z0 + np.arange(nz) * s.g); s.H = f(np.c_[X.ravel(), Zz.ravel()]).reshape(X.shape)
        f_ = os.path.join(HERE, f"join_{join}.json"); s.J = json.load(open(f_)) if join and os.path.exists(f_) else []; s.J = [v for v in s.J if all(Polygon(q).distance(Point(v[0], v[1])) > .8 for q in free)]      # free: 뒤에 지을 옆 구역 — 그쪽이 이쪽 높이에 맞춰요
        for q in MATES:                                                       # 먼저 지은 옆 구역과 맞닿은 줄: 옛 땅이 아니라 그 구역의 높이에 맞춰요
            L_ = s.Z.boundary.intersection(q.Z.buffer(.05))
            if L_.length < .5: continue
            s.J = [v for v in s.J if L_.distance(Point(v[0], v[1])) > .8]; inn = q.Z.buffer(-.08)
            for g in lines(linemerge(L_) if L_.geom_type == "MultiLineString" else L_):
                for u in np.arange(0, g.length + .01, .45): a = g.interpolate(min(u, g.length)); b_ = shapely.ops.nearest_points(inn, a)[0]; s.J.append([a.x, a.y, sorted({round(q.hf(b_.x, b_.y), 3), round(float(q.HF(b_.x, b_.y)), 3)}, reverse=True)])
        s.H = s.H + s.fit(s.HF)(X, Zz)
        s.W.hf = s.hf; s.P = []; s.used = Polygon(); s.drops = []; s.paints = []; s.kerbs = []; s.GF, s.GO = Mesh(), Mesh(); s.PN = Mesh(); s.holes = []; s.levels = []; s.flights, s.walls, s.rails = [], [], []
    # ── 높이 ──
    def fit(s, f, near=1.4, reach=5.):
        """울타리에서 옛 바닥과 꼭 맞게: 설계 높이와 near m 안으로 비슷한 자리의 차이를 reach m 에 걸쳐 풀어요 → 고침값 함수(x, z)"""
        q = [(x, z, min(h, key=lambda v: abs(v - float(f(x, z)))) - float(f(x, z))) for x, z, h in s.J]; q = np.array([v for v in q if abs(v[2]) < near])
        if not len(q): return lambda x, z: np.zeros(np.shape(x))
        from scipy.spatial import cKDTree
        T = cKDTree(q[:, :2]); n = min(8, len(q))
        def r(x, z):
            d, i = T.query(np.c_[np.ravel(x), np.ravel(z)], k=n, distance_upper_bound=reach * 1.5); d, i = d.reshape(-1, n), i.reshape(-1, n); ok = np.isfinite(d); w = np.where(ok, 1 / np.maximum(d, .05) ** 2, 0); v = (w * q[np.where(ok, i, 0), 2]).sum(1) / np.maximum(w.sum(1), 1e-9) * (1 - sstep(.3, reach, np.where(ok[:, 0], d[:, 0], 99))); return np.where(ok[:, 0], v, 0).reshape(np.shape(x))
        return r
    def HF(s, x, z):
        """길 바닥 높이(고른 면)"""
        u = np.clip((np.asarray(x, float) - s.x0) / s.g, 0, s.H.shape[1] - 1.001); v = np.clip((np.asarray(z, float) - s.z0) / s.g, 0, s.H.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; A = s.H
        return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
    def hf(s, x, z):
        """그 자리에 실제로 깔린 바닥 높이: 단(축대 위 마당)이면 그 단의 높이"""
        if np.ndim(x) == 0:
            p = Point(float(x), float(z))
            for g, h in s.levels:
                if g.contains(p): return float(h(float(x), float(z)))
            return float(s.HF(x, z))
        r = np.array(s.HF(x, z), float)
        for g, h in s.levels[::-1]: k = shapely.contains_xy(g, x, z); r[k] = h(np.asarray(x)[k], np.asarray(z)[k])
        return r
    def level(s, poly, h, fit=True):
        """축대 위의 단: 이 안에서는 높이가 h(x, z) 예요 (h: 수·함수·[[x, z, y], …] 로 이은 고른 면)"""
        g = Polygon(poly) if not hasattr(poly, "geom_type") else poly
        if isinstance(h, (list, tuple)):
            q = np.array(h, float)
            if len(q) >= 3: A = np.c_[q[:, :2], np.ones(len(q))]; c = np.linalg.lstsq(A, q[:, 2], rcond=None)[0]; f = (lambda x, z, c=c: c[0] * np.asarray(x, float) + c[1] * np.asarray(z, float) + c[2]) if len(q) < 5 else None
            if len(q) >= 5: from scipy.interpolate import RBFInterpolator; F_ = RBFInterpolator(q[:, :2], q[:, 2], kernel="thin_plate_spline", smoothing=.2); f = lambda x, z: F_(np.c_[np.ravel(np.asarray(x, float)), np.ravel(np.asarray(z, float))]).reshape(np.shape(x)) if np.ndim(x) else float(F_(np.array([[x, z]], float))[0])
        elif callable(h): f = h
        else: f = lambda x, z, h=h: np.zeros(np.shape(x)) + h
        if s.J and fit: f0 = f; r_ = s.fit(lambda a, b: float(f0(np.array([a], float), np.array([b], float))[0]), 2.2); f = lambda x, z: np.asarray(f0(x, z), float) + r_(x, z) if np.ndim(x) else float(f0(np.array([x], float), np.array([z], float))[0]) + float(r_(np.array([x]), np.array([z]))[0])
        s.levels.append((g, f)); return g
    def lv(s, g): f = next(f for q, f in s.levels if q is g); return lambda x, z: float(f(np.float64(x), np.float64(z)))
    # ── 바닥 조각 ──
    def add(s, kind, poly, lift=None, col=None, mat=None, over=False, walk=True, tri=None, on=None):
        """바닥 한 갈래. 먼저 적은 것이 이겨요(over=True 면 나중 것이 이겨요). on: 어느 단 위인지(level 이 돌려준 도형), 없으면 길 높이"""
        g = poly if hasattr(poly, "geom_type") else unary_union([Polygon(q).buffer(0) for q in (poly if isinstance(poly[0][0], (list, tuple)) else [poly])]); g = safe_(shapely.intersection, g if g.is_valid else shapely.make_valid(g), s.Z)
        if over: s.P = [(q[0], q[1].difference(g), *q[2:]) for q in s.P]
        else: g = safe_(shapely.difference, g, s.used)
        s.used = safe_(shapely.union, s.used, g); k = KIND[kind]; s.P.append((kind, g, k[2] if lift is None else lift, col or k[0], mat or k[1], walk, tri or k[3], next((f for q, f in s.levels if q is on), None))); return g
    def strip(s, L, w, w2=None): L = LineString(L); return L.buffer(w / 2, cap_style=2, join_style=2) if w2 is None else unary_union([L.buffer(w, single_sided=True, join_style=2), L.buffer(-w2, single_sided=True, join_style=2)])
    def kerbed(s, hi, lo, w=.17, gutter=.45, up=.008, col="#c4c1b8", drop=()):
        """hi 갈래와 lo 갈래가 만나는 줄마다 경계석(hi 쪽)과 콘크리트 측구(lo 쪽)"""
        s.kerbs.append((hi, lo, w, gutter, up, col))
    def crossing(s, x, z, r=2.6): s.drops.append((x, z, r))
    def lift_at(s, l, x, z):
        if l < .05 or not s.drops: return np.zeros(np.shape(x)) + l
        k = np.ones(np.shape(x))
        for a, b, r in s.drops: k = np.minimum(k, sstep(r * .6, r * 1.5, np.hypot(np.asarray(x) - a, np.asarray(z) - b)))
        return .02 + (l - .02) * k
    def paint(s, g, col="#e9e7df", w=.12, dash=None, lift=.014, trim=True):
        """차선·글씨·횡단보도: g 는 줄(점들) 또는 도형"""
        if not hasattr(g, "geom_type"): g = LineString(g)
        if g.geom_type == "LineString":
            if dash: a, b = dash; n = np.arange(0, g.length, a + b); g = unary_union([shapely.ops.substring(g, float(t), float(min(g.length, t + a))).buffer(w / 2, cap_style=2, join_style=2) for t in n])
            else: g = g.buffer(w / 2, cap_style=2, join_style=2)
        s.paints.append((g.intersection(s.Z), col, lift, trim))
    def bars(s, c, yaw, L, W, n, col="#e9e7df", fill=.5, col2=None):
        """줄무늬(횡단보도·과속방지턱): 가운데 c, 줄이 늘어서는 쪽 각도 yaw, 늘어선 길이 L, 줄 길이 W, 줄 수 n"""
        t = np.array([math.cos(yaw), math.sin(yaw)]); m = np.array([-t[1], t[0]]); c = np.array(c, float); p = L / n
        for k in range(n):
            for j, cc in ((0, col), (1, col2)):
                if cc is None: continue
                a = -L / 2 + p * (k + j * fill); b = a + p * (fill if j == 0 else 1 - fill); s.paint(Polygon([c + t * u + m * v for u, v in ((a, -W / 2), (b, -W / 2), (b, W / 2), (a, W / 2))]), cc, lift=.022)
    def _tri(s, p, A):
        """다각형 하나를 세모로(가장자리 1.6 m 마다 점)"""
        if getattr(s, "snap", 0) and shapely.minimum_clearance(p) < (1e-9 if s.snap == 1 else s.snap): q = polys(shapely.set_precision(p, .008)); p = max(q, key=lambda g: g.area) if q else p      # 점이 줄 위에 겹쳐 앉으면 세모 나누는 프로그램이 멈춰요
        if 0 < getattr(s, "snap", 0) < 1: p = Polygon(p.exterior, [R for R in p.interiors if Polygon(R).area > .02])                      # 티끌만 한 구멍이 바깥 줄에 닿으면 멈춰요
        pts, seg, hole = [], [], []
        for R in [p.exterior, *p.interiors]:
            c = np.array(R.coords)[:-1]; c = c[np.hypot(*(c - np.roll(c, 1, 0)).T) > 1e-4]; out = []                  # 겹친 점은 하나로(세모 나누는 프로그램이 멈춰요)
            for a, b in zip(c, np.roll(c, -1, 0)):
                n = max(1, int(math.ceil(math.dist(a, b) / 1.6))); out += [a + (b - a) * k / n for k in range(n)]
            o = len(pts); pts += out; seg += [(o + k, o + (k + 1) % len(out)) for k in range(len(out))]
        hole = [Polygon(R).representative_point().coords[0] for R in p.interiors]; d = dict(vertices=np.array(pts), segments=np.array(seg)); hole and d.update(holes=np.array(hole)); r = TRI.triangulate(d, f"pq15a{A}"); return r["vertices"], r["triangles"], r.get("segments")
    def bake(s):
        """바닥을 모두 세모로. 경계석·측구는 두 갈래가 맞닿은 줄에서 뽑아요"""
        for hi, lo, w, gu, up, col in s.kerbs:
            B = unary_union([q[1] for q in s.P if q[0] in lo]); GL = []
            for idx in [i for i, q in enumerate(s.P) if q[0] in hi]:
                q0 = s.P[idx]; A = q0[1] if q0[1].boundary is not None else unary_union(polys(q0[1]))
                if A.is_empty or B.is_empty or q0[2] < 0: continue
                L = A.boundary.intersection(B.buffer(.03)); L = linemerge(L) if L.geom_type == "MultiLineString" else L; L = [q for q in lines(L) if q.length > .35]
                if not L: continue
                K_ = unary_union([q.buffer(w, cap_style=2, join_style=2, mitre_limit=2) for q in L]).intersection(A); s.P[idx] = (q0[0], A.difference(K_), *q0[2:]); s.P.append(("kerb", K_, max(q0[2], .03) + up, col, "stone", True, 4, q0[7])); GL += L
                for q in L:                                                   # 경계석 이음매
                    n = int(q.length)
                    for k in range(1, n): a, b = np.array(q.interpolate(k * q.length / n).coords[0]), np.array(q.interpolate(k * q.length / n + .05).coords[0]); t = (b - a) / (np.linalg.norm(b - a) + 1e-9); m = np.array([-t[1], t[0]]); s.paints.append((LineString([a - m * w, a + m * w]).buffer(.009, cap_style=2).intersection(K_), "#77736a", .004, False))
            if gu and GL: G_ = unary_union([q.buffer(gu, cap_style=2, join_style=1) for q in GL]).intersection(B); s.P = [(q[0], q[1].difference(G_), *q[2:]) if q[0] in lo else q for q in s.P]; s.P.append(("gutter", G_, .003, KIND["gutter"][0], "stucco", True, 5, None))
        s.P = [(q[0], MultiPolygon([g for g in polys(q[1].buffer(-.012, join_style=2).buffer(.012, join_style=2)) if g.area > .02]), *q[2:]) for q in s.P]
        s.T = []                                                              # 깔린 세모(칠을 얹을 때 높이를 재요)
        for kind, G, lift, col, mat, walk, A, on in s.P:
            Me = s.GF if walk else s.GO
            for p in polys(G):
                try: vt, it, sg = s._tri(p, A)
                except Exception as e: print("세모 나누기 실패", kind, round(p.area, 2), e); continue
                y = np.asarray(on(vt[:, 0], vt[:, 1]) if on else s.HF(vt[:, 0], vt[:, 1]), float) + s.lift_at(lift, vt[:, 0], vt[:, 1]); o = len(Me.p); c0 = H(col); f = .97 + .05 * nse(vt[:, 0], vt[:, 1], .11) if kind in ("road", "alley", "walk", "wblock", "bluish", "kerb", "gutter", "lot") else (.90 + .14 * nse(vt[:, 0], vt[:, 1], .11)) * (.95 + .1 * nse(vt[:, 0] + 40, vt[:, 1], .037))
                for (x, z), yy, ff in zip(vt, y, f): Me.p.append(V(x, yy, z)); Me.c.append(M([min(1, q * ff) for q in c0], mat))
                for a, b, c in it: up_ = (vt[b][1] - vt[a][1]) * (vt[c][0] - vt[a][0]) - (vt[b][0] - vt[a][0]) * (vt[c][1] - vt[a][1]); Me.i += [o + a, o + b, o + c] if up_ > 0 else [o + a, o + c, o + b]; s.T.append(np.c_[vt[[a, b, c]], y[[a, b, c]]])
                sk = M(shade(H(col), .02 if kind == "kerb" else .16), "stone" if kind == "kerb" else "stucco") if mat != "turf" else M(shade(H(col), .3), "turf"); dn = .4 if lift > .05 or kind == "kerb" else .25
                for a, b in sg if sg is not None else ():
                    m_ = (vt[a] + vt[b]) / 2; Me.quad(V(vt[a][0], y[a], vt[a][1]), V(vt[b][0], y[b], vt[b][1]), V(vt[b][0], y[b] - dn, vt[b][1]), V(vt[a][0], y[a] - dn, vt[a][1]), sk)
        s.T = np.array(s.T); s.stree = STRtree(shapely.polygons(np.concatenate([s.T[:, :, :2], s.T[:, :1, :2]], 1)))
        RD = unary_union([q[1] for q in s.P if q[0] in ('road', 'alley', 'sett', 'red', 'gutter', 'patch', 'lot')]).buffer(.01)
        for g, col, lift, trim in s.paints:
            g = g.intersection(RD) if trim else g
            for p in polys(g):
                if p.area < .002: continue
                try: vt, it, _ = s._tri(p, 1.2)
                except Exception: continue
                y = s.top(vt[:, 0], vt[:, 1]) + lift; c = M(H(col[0]), col[1]) if isinstance(col, tuple) else M(H(col), "plain")
                q = np.concatenate([vt[it].mean(1), (vt[it] + vt[it[:, [1, 2, 0]]]).reshape(-1, 2) / 2]); yq = np.concatenate([y[it].mean(1), (y[it] + y[it[:, [1, 2, 0]]]).reshape(-1) / 2]); gq = s.top(q[:, 0], q[:, 1])
                if (gq - yq).max() > -.4 * lift: s.drape(p, lift, c); continue          # 땅이 칠보다 솟는 자리가 있으면(찢겨 보여요) 땅 세모대로 잘라 얹어요
                o = len(s.W.G.p); s.W.G.p += [V(a[0], b, a[1]) for a, b in zip(vt, y)]; s.W.G.c += [c] * len(vt)
                for a, b, d in it: up_ = (vt[b][1] - vt[a][1]) * (vt[d][0] - vt[a][0]) - (vt[b][0] - vt[a][0]) * (vt[d][1] - vt[a][1]); s.W.G.i += [o + a, o + b, o + d] if up_ > 0 else [o + a, o + d, o + b]
    def drape(s, p, lift, c):
        """칠 한 조각을 깔린 땅 세모에 꼭 맞춰 얹어요"""
        G = s.W.G; idx = s.stree.query(p, predicate="intersects")
        for k in idx:
            T = s.T[k]; w = p.intersection(Polygon(T[:, :2]))
            if w.is_empty or w.area < 1e-5: continue
            A = np.c_[T[:, :2], np.ones(3)]
            try: co = np.linalg.solve(A, T[:, 2])
            except np.linalg.LinAlgError: continue
            for g in polys(w):
                if g.area < 1e-5: continue
                r = g.representative_point()
                if float(s.top(r.x, r.y)[0]) > r.x * co[0] + r.y * co[1] + co[2] + .012: continue      # 다른 바닥에 덮인 세모
                for t in shapely.constrained_delaunay_triangles(g).geoms:
                    v = np.array(t.exterior.coords)[:3]; y = v @ co[:2] + co[2] + lift; o = len(G.p); G.p += [V(a[0], b, a[1]) for a, b in zip(v, y)]; G.c += [c] * 3; up_ = (v[1][1] - v[0][1]) * (v[2][0] - v[0][0]) - (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]); G.i += [o, o + 1, o + 2] if up_ > 0 else [o, o + 2, o + 1]
    def top(s, x, z):
        """깔린 바닥의 가장 높은 면(없으면 설계 높이)"""
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); r = np.array(s.hf(x, z), float); b = np.full(len(x), -1e9); i, t = s.stree.query(shapely.points(x, z), predicate="intersects"); T = s.T[t]; ax, az, ay = T[:, 0].T; bx, bz, by = T[:, 1].T; cx, cz, cy = T[:, 2].T; d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz); u = ((bz - cz) * (x[i] - cx) + (cx - bx) * (z[i] - cz)) / d; v = ((cz - az) * (x[i] - cx) + (ax - cx) * (z[i] - cz)) / d; np.maximum.at(b, i, u * ay + v * by + (1 - u - v) * cy); return np.where(b > -1e8, b, r)
    def gy(s, x, z): return float(s.top(x, z)[0]) if hasattr(s, "stree") else s.hf(x, z)
    # ── 담·축대 ──
    def wall(s, L, y1, col, y0=None, mat="rubble", th=.35, side=1, capc=None, capw=.06, caph=.12, step=1.2, m=None, behind=None):
        """줄 L 을 따라 선 담. y1: 윗면 높이(수·목록·함수(거리)), y0: 아랫면(없으면 바닥 40 cm 밑). 두께는 진행 방향 왼쪽(side=1)·오른쪽(-1)으로(줄이 보이는 앞면). behind(x, z): 뒤에 메운 땅 높이 — 담이 땅보다 낮아지지 않게"""
        m = m or s.W.G; L = LineString(L); s.walls.append(L); n = max(1, int(math.ceil(L.length / step))); u = sorted({*np.linspace(0, L.length, n + 1).round(4).tolist(), *[round(L.project(Point(c)), 4) for c in L.coords]}); P = np.array([L.interpolate(q).coords[0] for q in u]); O = np.array(L.parallel_offset(th, "left" if side > 0 else "right", join_style=2).coords) if th else P
        # 두께 쪽 점: 꺾인 모서리에서는 두 변의 가운데 방향으로
        T = np.gradient(P, axis=0) if len(P) > 2 else np.repeat([P[-1] - P[0]], 2, 0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.c_[T[:, 1], -T[:, 0]] * side; Q = P + N * th
        f = lambda h, d: [float(h(q)) for q in u] if callable(h) else np.interp(u, np.linspace(0, L.length, len(h)), h).tolist() if isinstance(h, (list, tuple)) else [float(h)] * len(u) if h is not None else d
        hi = f(y1, None); hi = [max(q, float(max(behind(*(P[k] + N[k] * e)) for e in (.15, .6)))+ .1) for k, q in enumerate(hi)] if behind else hi; lo = f(y0, [min(s.gy(*P[k]), s.gy(*Q[k]), s.gy(*(P[k] - N[k] * .3)), s.gy(*(Q[k] + N[k] * .3))) - .4 for k in range(len(P))]); c = M(col, mat) if isinstance(col, str) else col
        dg = [abs(s.gy(*(P[k] + N[k] * (th + .45))) - s.gy(*(P[k] - N[k] * .45))) for k in range(len(P))]; c = earth(c) if behind or np.median(dg) > .45 else c
        for k in range(len(P) - 1):
            a, b, a2, b2 = P[k], P[k + 1], Q[k], Q[k + 1]; m.quad(V(a[0], lo[k], a[1]), V(b[0], lo[k + 1], b[1]), V(b[0], hi[k + 1], b[1]), V(a[0], hi[k], a[1]), c); m.quad(V(b2[0], lo[k + 1], b2[1]), V(a2[0], lo[k], a2[1]), V(a2[0], hi[k], a2[1]), V(b2[0], hi[k + 1], b2[1]), c); m.quad(V(a[0], hi[k], a[1]), V(b[0], hi[k + 1], b[1]), V(b2[0], hi[k + 1], b2[1]), V(a2[0], hi[k], a2[1]), c)
        for k, sg in ((0, 1), (-1, -1)): a, a2 = P[k], Q[k]; m.quad(V(a2[0], lo[k], a2[1]), V(a[0], lo[k], a[1]), V(a[0], hi[k], a[1]), V(a2[0], hi[k], a2[1]), c)
        if capc is not None:
            cc = M(capc, "stone") if isinstance(capc, str) else capc
            for k in range(len(P) - 1):
                a, b, a2, b2 = P[k] - N[k] * capw, P[k + 1] - N[k + 1] * capw, Q[k] + N[k] * capw, Q[k + 1] + N[k + 1] * capw; y, z = hi[k], hi[k + 1]; m.quad(V(a[0], y, a[1]), V(b[0], z, b[1]), V(b[0], z + caph, b[1]), V(a[0], y + caph, a[1]), cc); m.quad(V(b2[0], z, b2[1]), V(a2[0], y, a2[1]), V(a2[0], y + caph, a2[1]), V(b2[0], z + caph, b2[1]), cc); m.quad(V(a[0], y + caph, a[1]), V(b[0], z + caph, b[1]), V(b2[0], z + caph, b2[1]), V(a2[0], y + caph, a2[1]), cc)
        return P, hi
    def ivy(s, L, y0, y1, dens=1.0, out=.10, col="#5c6b34", ragged=.7, tufts=1.1, r=(.3, .5), kind="shrub", cell=.38):
        """담쟁이: 담 앞면(L 의 오른쪽)을 울퉁불퉁한 잎 자락으로 덮고(풀 재질이라 철 따라 빛깔이 바뀌어요), 윗머리에만 잎 뭉치를 얹어요. y0·y1: 아래·위 높이(함수(거리) 또는 수)"""
        L = LineString(L); f0 = y0 if callable(y0) else (lambda q: y0); f1 = y1 if callable(y1) else (lambda q: y1); n = max(2, int(L.length / cell)); U = np.linspace(0, L.length, n + 1); P = np.array([L.interpolate(q).coords[0] for q in U]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.c_[-T[:, 1], T[:, 0]]; ns = lambda a, b: .5 + .25 * math.sin(a * 2.3 + 1.7 * math.sin(b * 1.9)) + .25 * math.sin(a * 5.1 - b * 3.7 + 2.1 * math.sin(a * .7)); G = s.W.G; c0 = H(col); rows = []
        for i, q in enumerate(U):
            hi = f1(q) + .10 * ns(q * 1.7, 3); lo = min(hi - .15, f0(q) + ragged * ns(q * .9, 7) ** 1.5 * 1.3); m = max(2, int((f1(q) - f0(q)) / cell)); rows.append([V(P[i][0] + N[i][0] * d, y, P[i][1] + N[i][1] * d) for j in range(m + 1) for y in [lo + (hi - lo) * j / m] for d in [(out + .20 * ns(q * 1.3, y * 1.6) + .06 * s.R.u()) * (1 if 0 < j < m else .35 if j == m else .5)]] + [V(P[i][0] - N[i][0] * .25, hi + .02, P[i][1] - N[i][1] * .25)])
        for i in range(n):
            A, B = rows[i], rows[i + 1]; m = max(len(A), len(B)) - 1; ia, ib = [round(j * (len(A) - 1) / m) for j in range(m + 1)], [round(j * (len(B) - 1) / m) for j in range(m + 1)]
            for j in range(m):
                k = .74 + .5 * ns(U[i] * 2.1, j * 1.3); c = M([min(1, v * k) for v in c0], "turf"); a, b, d, e = A[ia[j]], B[ib[j]], B[ib[j + 1]], A[ia[j + 1]]
                if np.linalg.norm(a - e) > 1e-4: G.tri(a, d, e, c)
                if np.linalg.norm(b - d) > 1e-4: G.tri(a, b, d, c)
        u = .3
        while tufts and u < L.length: a = np.array(L.interpolate(u).coords[0]); k = min(n, int(u / L.length * n)); bush_mark(s.W.D, a[0] + N[k][0] * .08, f1(u) + .02, a[1] + N[k][1] * .08, s.R.u(*r), kind, .8); u += s.R.u(.8, 1.5) * tufts
    def rail(s, L, h=1.0, col="#26282a", post=1.6, bars=2, w=.045, y=None, pick=None, block=True, m=None):
        """난간: 기둥과 가로대(pick: 세로 살 간격). y: 바닥 높이 함수(거리)"""
        m = m or s.W.D; L = LineString(L); block and s.rails.append(L); n = max(1, round(L.length / post)); u = np.linspace(0, L.length, n + 1); P = [np.array(L.interpolate(q).coords[0]) for q in u]; Y = [y(q) if y else s.gy(*p) for q, p in zip(u, P)]; c = PL(col) if isinstance(col, str) else col
        for p, q in zip(P, Y): m.beam(V(p[0], q - .05, p[1]), V(p[0], q + h, p[1]), w * 1.25, w * 1.25, c)
        for k in range(n):
            a, b = P[k], P[k + 1]
            for j in range(bars): e = h * (1 - j / max(1, bars)) - (.02 if j == 0 else 0); m.beam(V(a[0], Y[k] + e, a[1]), V(b[0], Y[k + 1] + e, b[1]), w, w, c)
            if pick:
                g = max(1, int(math.dist(a, b) / pick))
                for j in range(1, g): t = j / g; p = a + (b - a) * t; yy = Y[k] + (Y[k + 1] - Y[k]) * t; m.beam(V(p[0], yy + h * .1, p[1]), V(p[0], yy + h - .03, p[1]), .018, .018, c)
            if block: s.W.fences.append([round(float(a[0]), 2), round(float(a[1]), 2), round(float(b[0]), 2), round(float(b[1]), 2), round(min(Y[k], Y[k + 1]) - .3, 2), round(max(Y[k], Y[k + 1]) + h, 2)])
        return P, Y
    def car(s, x, z, yaw, kind="sedan", col="#e8e8e4"):
        """세워 둔 차(비탈이면 앞뒤로 기울여요). 다른 차나 벽에 닿는 차는 tools/check_cars.py 가 찾은 빈 자리로 조금 옮겨요"""
        for _ in range(3):
            q = NUDGE.get(f"{round(float(x), 2):.1f},{round(float(z), 2):.1f}")
            if q == 0: return
            if q: x, z, yaw = q
        c, n = math.cos(yaw), -math.sin(yaw); a, b = s.gy(x + c * 1.4, z + n * 1.4), s.gy(x - c * 1.4, z - n * 1.4); y = (a + b) / 2 + .02; s.W.parked.append([round(float(x), 2), round(float(y), 3), round(float(z), 2), round(float(yaw), 3), round((a - b) / 2.8, 3), dict(sedan=0, suv=1, hatch=1, truck=2, van=3)[kind], col]); r = [(x + p * c - q * n, z + p * n + q * c) for p, q in ((-2.3, -.9), (2.3, -.9), (2.3, .9), (-2.3, .9))]
        s.W.fences += [[*(round(float(v), 2) for v in (*r[i], *r[(i + 1) % 4])), round(float(y) - .6, 2), round(float(y) + 1.6, 2)] for i in range(4)]
    def bollard(s, x, z, col="#6d7276", h=.8, r=.075, band="#e8c23a"):
        y = s.gy(x, z); cone_(s.W.D, x, z, y - .05, r, r, h, PL(col), n=9); cone_(s.W.D, x, z, y + h - .05, r, r * .45, .05, PL(col), n=9); [cone_(s.W.D, x, z, y + h - e, r + .004, r + .004, .045, PL(band), n=9) for e in (.14, .24)] if band else 0; s.W.fences.append([round(x, 2), round(z, 2), .12, round(y - .3, 2), round(y + h, 2)])
    def hoop(s, a, b, h=.75, col="#b9bdc0", w=.055, block=True):
        """둥글게 굽은 스텐 볼라드(ㄷ자)"""
        a, b = np.array(a, float), np.array(b, float); ya, yb = s.gy(*a), s.gy(*b); c = PL(col); t = (b - a); L = np.linalg.norm(t); t /= L; r = min(.18, L * .3); P = [V(a[0], ya - .05, a[1]), V(a[0], ya + h - r, a[1])] + [V(*(lambda q, y: (q[0], y, q[1]))(a + t * (r - r * math.cos(k)), ya + h - r + r * math.sin(k))) for k in (.52, 1.05, 1.57)] + [V(*(lambda q, y: (q[0], y, q[1]))(b - t * (r - r * math.cos(k)), yb + h - r + r * math.sin(k))) for k in (1.57, 1.05, .52)] + [V(b[0], yb + h - r, b[1]), V(b[0], yb - .05, b[1])]
        for p, q in zip(P, P[1:]): s.W.D.beam(p, q, w, w, c)
        block and s.W.fences.append([round(float(a[0]), 2), round(float(a[1]), 2), round(float(b[0]), 2), round(float(b[1]), 2), round(min(ya, yb) - .3, 2), round(max(ya, yb) + h, 2)])
    def flight(s, a, b, w, y0, y1, n=None, col="#cfccc4", mat="slab", th=.5, m=None):
        """계단: a(아래)에서 b(위)로, 폭 w"""
        m = m or s.W.G; a, b = np.array(a, float), np.array(b, float); s.flights.append(LineString([a, b]).buffer(w / 2, cap_style=2)); n = n or max(1, round(abs(y1 - y0) / .16)); t = (b - a); L = np.linalg.norm(t); t /= L; fr = Fr(a, np.array([-t[1], t[0]]), t); c = M(col, mat); r = (y1 - y0) / n
        for k in range(n): fr.box(m, -w / 2, w / 2, min(y0, y0 + r * k) - th, y0 + r * (k + 1), L * k / n, L, c) if k == n - 1 else fr.box(m, -w / 2, w / 2, y0 + r * k - th, y0 + r * (k + 1), L * k / n, L * (k + 1) / n + .02, c)
        return fr
    def hem(s, col="#a39d91", gap=.24):
        """단의 가장자리에서 높이가 뚝 떨어지는데 축대를 적지 않은 자리: 콘크리트 옹벽과 갓돌로 막아요(땅에 뚫린 구멍처럼 보이지 않게). 한 길 넘게 낮으면 난간도 세워요"""
        W = s.W; near = [q for q in s.walls]; T_ = STRtree(near) if near else None; inn = s.Z.buffer(-.25); BU = unary_union([Polygon(W.raster[i][0]).buffer(-.1) for i in W.inside]) if W.inside else Polygon(); FL = unary_union([q.buffer(.25) for q in s.flights]) if s.flights else Polygon(); c, k = earth(M(col, "stucco")), M("#c2bdb2", "stone"); tot = 0
        for g, f in s.levels:
            for p in polys(g):
                R = p.exterior; n = int(R.length / .5); seg = []
                for i in range(n):
                    a, b = (np.array(R.interpolate(R.length * (i + e) / n).coords[0]) for e in (0, 1)); m = (a + b) / 2; t = b - a; l = np.linalg.norm(t); nn = np.array([t[1], -t[0]]) / (l + 1e-9); nn = nn if not p.contains(Point(m + nn * .05)) else -nn; Pm = Point(m)
                    ok = inn.contains(Pm) and not BU.contains(Pm) and not FL.contains(Pm) and (T_ is None or min(near[int(j)].distance(Pm) for j in [T_.nearest(Pm)]) > .75); hi = [float(max(s.top(*(q - nn * .1))[0], s.top(*(q + nn * .1))[0])) for q in (a, b)]; lo = [float(min(s.top(*(q - nn * .1))[0], s.top(*(q + nn * .1))[0])) for q in (a, b)]
                    seg.append((ok and max(hi[0] - lo[0], hi[1] - lo[1]) > gap, a, b, hi, lo, nn if s.top(*(m + nn * .1))[0] < s.top(*(m - nn * .1))[0] else -nn))
                run = []
                for q in seg + [(False,) * 6]:
                    if q[0]: run.append(q); continue
                    if len(run) > 1:
                        L = [run[0][1]] + [r[2] for r in run]; tot += len(run)
                        for _, a, b, hi, lo, o in run:
                            u = np.array([-o[1], o[0]]); a_, b_ = (a, b) if (b - a) @ u > 0 else (b, a); h_, l_ = (hi, lo) if (b - a) @ u > 0 else (hi[::-1], lo[::-1]); A, B = a_ + o * .03, b_ + o * .03; W.G.quad(V(B[0], l_[1] - .3, B[1]), V(A[0], l_[0] - .3, A[1]), V(A[0], h_[0] + .02, A[1]), V(B[0], h_[1] + .02, B[1]), c)
                            I0, I1 = a_ - o * .17, b_ - o * .17; O0, O1 = a_ + o * .07, b_ + o * .07; y0, y1 = h_[0] + .1, h_[1] + .1; W.G.quad(V(O1[0], y1, O1[1]), V(O0[0], y0, O0[1]), V(I0[0], y0, I0[1]), V(I1[0], y1, I1[1]), k) if cr2(O0 - O1, I1 - O1) < 0 else W.G.quad(V(O0[0], y0, O0[1]), V(O1[0], y1, O1[1]), V(I1[0], y1, I1[1]), V(I0[0], y0, I0[1]), k)
                            for (P0, P1) in ((O0, O1), (I1, I0)): W.G.quad(V(P1[0], (y1 if P1 is O1 or P1 is I1 else y0) - .12, P1[1]), V(P0[0], (y0 if P0 is O0 or P0 is I0 else y1) - .12, P0[1]), V(P0[0], y0 if P0 is O0 or P0 is I0 else y1, P0[1]), V(P1[0], y1 if P1 is O1 or P1 is I1 else y0, P1[1]), k)
                        s.walls.append(LineString(L)); d = max(max(r[3][0] - r[4][0], r[3][1] - r[4][1]) for r in run)
                        if d > .7: lv = LineString([r[1] - r[5] * .1 for r in run] + [run[-1][2] - run[-1][5] * .1]); s.rail(list(lv.simplify(.05).coords), .95, "#5f656a", 1.7, 2, .045) if lv.length > 1 else None
                    run = []
        return tot
    def seam(s, o=None, col="#a8a297", gap=.1):
        """옆 구역(o) 또는 옛 땅과 높이가 어긋난 이음매: 두 높이 사이를 세로 벽으로 막아요(땅에 틈이 벌어져 아래가 들여다보이지 않게)"""
        G = s.W.G; c = earth(M(col, "stucco")); n = 0; BU = [Polygon(q.W.raster[i][0]).buffer(-.05) for q in ([s, o] if o else [s]) for i in q.W.inside]; BU = unary_union([q.buffer(0) for q in BU]) if BU else Polygon(); inn = s.Z.buffer(-.06); seg = []
        if o:
            L = s.Z.boundary.intersection(o.Z.buffer(.05)); L = linemerge(L) if L.geom_type == "MultiLineString" else L; oi = o.Z.buffer(-.06)
            for g in lines(L):
                P = [g.interpolate(u) for u in np.linspace(0, g.length, max(2, int(g.length / .45) + 1))]; H_ = []
                for p in P: a, b = shapely.ops.nearest_points(inn, p)[0], shapely.ops.nearest_points(oi, p)[0]; H_.append((float(s.top(a.x, a.y)[0]), float(o.top(b.x, b.y)[0])))
                seg += [((p.x, p.y), (q.x, q.y), h, k) for p, q, h, k in zip(P, P[1:], H_, H_[1:])]
        else:
            Q = []
            for x, z, hh in s.J: a = shapely.ops.nearest_points(inn, Point(x, z))[0]; t = float(s.top(a.x, a.y)[0]); Q.append((x, z, t, min(hh, key=lambda v: abs(v - t))))
            seg = [((a[0], a[1]), (b[0], b[1]), a[2:], b[2:]) for a, b in zip(Q, Q[1:]) if math.dist(a[:2], b[:2]) < 1.3 and all(q.Z.distance(Point(a[0], a[1])) > .5 for q in MATES if q is not s)]
        for a, b, (h0, k0), (h1, k1) in seg:
            if max(abs(h0 - k0), abs(h1 - k1)) < gap or BU.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): continue
            y = [min(h0, k0) - .3, min(h1, k1) - .3, max(h1, k1) + .02, max(h0, k0) + .02]; q = [V(a[0], y[0], a[1]), V(b[0], y[1], b[1]), V(b[0], y[2], b[1]), V(a[0], y[3], a[1])]; e = np.array([-(b[1] - a[1]), b[0] - a[0]]) / (math.dist(a[:2], b[:2]) + 1e-9) * .02; G.quad(*[V(v[0] + e[0], v[1], v[2] + e[1]) for v in q], c); G.quad(*[V(v[0] - e[0], v[1], v[2] - e[1]) for v in q[::-1]], c); n += 1      # 앞뒤 면을 4 cm 벌려요(같은 자리에 겹치면 자글거려요)
        return n
    # ── 길가의 작은 물건 ──
    def chain(s, L, col="#dfe5ea", h=.5):
        """찻길 가의 낮은 고리 울(흰 기둥 사이에 고리를 줄줄이 엮은 것): 고리는 지그재그 띠 두 줄로"""
        L = LineString(L); n = int(L.length / .19); c = PL(col); P = [np.array(L.interpolate(k * L.length / n).coords[0]) for k in range(n + 1)]; Y = s.top([p[0] for p in P], [p[1] for p in P]); D = s.W.D
        for k in range(n):
            a, b = P[k], P[k + 1]; lo, hi = .16, .38
            for u, v in ((lo, hi), (hi, lo)): u, v = (u, v) if k % 2 == 0 else (v, u); D.quad(V(a[0], Y[k] + u - .022, a[1]), V(b[0], Y[k + 1] + v - .022, b[1]), V(b[0], Y[k + 1] + v + .022, b[1]), V(a[0], Y[k] + u + .022, a[1]), c)
        m = max(1, round(L.length / 1.75))
        for k in range(m + 1): p = L.interpolate(k * L.length / m); y = s.gy(p.x, p.y); cone_(D, p.x, p.y, y - .05, .05, .045, h + .05, c, n=6); cone_(D, p.x, p.y, y + h, .055, .01, .07, c, n=6)
        for k in range(m): a, b = L.interpolate(k * L.length / m), L.interpolate((k + 1) * L.length / m); y = s.gy(a.x, a.y); s.W.fences.append([round(a.x, 2), round(a.y, 2), round(b.x, 2), round(b.y, 2), round(y - .4, 2), round(y + .55, 2)])
    def planks(s, L, h=1.05, col=("#8a4f36", "#7a4530", "#96583c"), post="#e6e3da", every=4):
        """나무 널 울타리: 흰 기둥, 밤색 가로널 다섯 줄, 가끔 흰 살 무늬 칸"""
        L = LineString(L); n = max(1, round(L.length / 2.0)); D, G = s.W.D, s.W.G
        for k in range(n + 1): p = L.interpolate(k * L.length / n); y = s.gy(p.x, p.y); G.cbox((p.x, y + h / 2, p.y), (.15, h + .12, .15), PL(post)); cone_(D, p.x, p.y, y + h + .06, .11, .02, .08, PL(post), n=4)
        for k in range(n):
            a, b = (np.array(L.interpolate((k + e) * L.length / n).coords[0]) for e in (0, 1)); ya, yb = s.gy(*a), s.gy(*b)
            if every and k % every == every - 1: [D.beam(V(a[0], ya + q, a[1]), V(b[0], yb + q, b[1]), .03, .03, PL(post)) for q in (.12, .5, .95)]; [D.beam(V(*(lambda t: (a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + .12, a[1] + (b[1] - a[1]) * t))(j / 9)), V(*(lambda t: (a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + .95, a[1] + (b[1] - a[1]) * t))(j / 9)), .022, .022, PL(post)) for j in range(1, 9)]
            else: [G.beam(V(a[0], ya + .14 + .185 * q, a[1]), V(b[0], yb + .14 + .185 * q, b[1]), .035, .145, M(col[(k + q) % len(col)], "hwood")) for q in range(5)]
            s.W.fences.append([round(float(a[0]), 2), round(float(a[1]), 2), round(float(b[0]), 2), round(float(b[1]), 2), round(min(ya, yb) - .4, 2), round(max(ya, yb) + h, 2)])
    def pfence(s, L, h=1.02, step=2.0, post="#eceae4", k0=0):
        """자유공원로 북쪽 울타리: 흰 쇠 기둥, 위아래 흰 가로대, 짙은 밤빛 가로널 두 칸마다 세로널 사이에 흰 무늬 쇠살을 끼운 한 칸"""
        L = LineString(L); n = max(1, round(L.length / step)); D, G = s.W.D, s.W.G; w_ = PL(post); br = [M(c, "hwood") for c in ("#4a2f25", "#54362a", "#432a21")]
        for k in range(n + 1): p = L.interpolate(k * L.length / n); y = s.gy(p.x, p.y); G.cbox((p.x, y + h / 2 + .02, p.y), (.13, h + .16, .13), w_); cone_(D, p.x, p.y, y + h + .1, .1, .03, .05, w_, n=4)
        for k in range(n):
            a, b = (np.array(L.interpolate((k + e) * L.length / n).coords[0]) for e in (0, 1)); ya, yb = s.gy(*a), s.gy(*b); e = lambda t, v, a=a, b=b, ya=ya, yb=yb: V(a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + v, a[1] + (b[1] - a[1]) * t)
            for v in (.09, h - .03): D.beam(e(0, v), e(1, v), .05, .06, w_)
            if (k + k0) % 3 == 0:
                for j, t in enumerate((.085, .175, .265, .735, .825, .915)): G.beam(e(t, .13), e(t, h - .08), .13, .03, br[j % 3])
                for t in (.33, .67): D.beam(e(t, .1), e(t, h - .05), .045, .045, w_)
                for t in (.4, .465, .535, .6): D.beam(e(t, .13), e(t, h - .24), .022, .022, w_)
                for v in (.22, h - .24): D.beam(e(.33, v), e(.67, v), .022, .022, w_)
                for t0, t1 in ((.36, .49), (.51, .64)): D.beam(e(t0, h - .2), e(t1, h - .1), .02, .02, w_); D.beam(e(t0, h - .1), e(t1, h - .2), .02, .02, w_)
            else:
                for t in (.06, .94): D.beam(e(t, .1), e(t, h - .05), .06, .045, w_)
                for q in range(5): G.beam(e(.08, .2 + .158 * q), e(.92, .2 + .158 * q), .03, .118, br[(k + q) % 3])
            s.W.fences.append([round(float(a[0]), 2), round(float(a[1]), 2), round(float(b[0]), 2), round(float(b[1]), 2), round(min(ya, yb) - .4, 2), round(max(ya, yb) + h, 2)])
    def wood(s, poly, d, kinds=("zelkova",), hh=(7, 10), seed=5, inset=.6): [s.tree(x, z, s.R.u(*hh), s.R.pick(kinds)) for x, z in s.scatter(poly, d, seed, inset)]
    def shrubs(s, pts, r=(.4, .7), kind="shrub"): [bush_mark(s.W.D, x, s.gy(x, z) + .1, z, s.R.u(*r), kind, .9) for x, z in pts]
    def tree(s, x, z, h, kind="zelkova"): tree_mark(s.W.G, x, s.gy(x, z) - .05, z, h, kind, post=False)
    def scatter(s, poly, d, seed=3, inset=.5):
        """도형 안에 d m 쯤 간격으로 흩뿌린 자리"""
        g = (Polygon(poly) if not hasattr(poly, "geom_type") else poly).buffer(-inset); r = np.random.default_rng(seed); out = []
        if g.is_empty: return out
        b = g.bounds
        for _ in range(int(g.area / d / d * 6) + 8):
            p = (r.uniform(b[0], b[2]), r.uniform(b[1], b[3]))
            if g.contains(Point(p)) and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > d * d for q in out): out.append(p)
        return out
    def clear_cars(s):
        """세운 차가 문·가게 유리 앞을 막거나 파라솔·기둥·매대와 겹치면 빼요(세워 둔 차는 늘 바뀌는 것이라 없어도 실제와 어긋나지 않아요)"""
        W = s.W
        if not W.parked: return
        front = [(LineString([(p[0][0], p[0][2]), (p[1][0], p[1][2])]), min(p[0][1], p[1][1])) for p, q in zip(W.F.P, W.F.S) if q[0] in (9, 11, 15, 18) and math.hypot(p[1][0] - p[0][0], p[1][2] - p[0][2]) > .5]; keep, gone = [], []
        for c in W.parked:
            x, y, z, yaw = c[0], c[1], c[2], c[3]; a, n = math.cos(yaw), -math.sin(yaw); R = lambda l, w: Polygon([(x + p * a - q * n, z + p * n + q * a) for p, q in ((-l, -w), (l, -w), (l, w), (-l, w))]); own = {tuple(round(float(v), 2) for v in (*r0, *r1)) for r in (list(R(2.3, .9).exterior.coords),) for r0, r1 in zip(r, r[1:])}; body, near = R(2.2, .84), R(2.45, 1.3); why = None
            for f in W.fences:
                lo, hi = f[-2], f[-1]
                if hi < y + .25 or lo > y + 1.5: continue
                if len(f) == 5: g = Point(f[0], f[1]).buffer(max(.05, f[2]))
                else:
                    if len(f) == 6 and any(abs(f[0] - o[0]) + abs(f[1] - o[1]) + abs(f[2] - o[2]) + abs(f[3] - o[3]) < .06 or abs(f[0] - o[2]) + abs(f[1] - o[3]) + abs(f[2] - o[0]) + abs(f[3] - o[1]) < .06 for o in own): continue
                    g = LineString([(f[0], f[1]), (f[2], f[3])])
                if body.intersects(g): why = "물건"; break
            if not why and any(abs(h0 - y) < 1.6 and near.intersects(l) for l, h0 in front): why = "문·가게 앞"
            (gone if why else keep).append((c, own, why))
        if not gone: return
        W.parked[:] = [c for c, *_ in keep]; out = set().union(*[o for _, o, _ in gone]); W.fences[:] = [f for f in W.fences if not (len(f) == 6 and any(max(abs(f[i] - o[i]) for i in range(4)) < .03 for o in out))]; print(s.name, "뺀 차", len(gone), [(round(c[0], 1), round(c[2], 1), w) for c, _, w in gone][:12])
    # ── 저장 ──
    def parts(s, packs, nodes, tile=90.0):
        """이 구역의 모형 조각들과 자료(extras)"""
        W = s.W; s.clear_cars(); b = s.Z.bounds; sky = Sky(b[0] - 5, b[1] - 5, b[2] + 5, b[3] + 5, .6); sky.ground(s.hf); [sky.add(r, t) for r, t in W.raster]; G2 = take_foliage(W.G); D2 = take_foliage(W.D); GN2 = take_foliage(W.GN); K.fit_walls(W.F, s.hf); z = s.name; apart(W.F, W.G, W.D)
        n = [pack_mesh(s.GF, sky, tile, f"town-land-{z}", packs, nodes), pack_mesh(s.GO, sky, 180, f"town-nowalk-land-{z}", packs, nodes), pack_mesh(G2, sky, tile, f"town-solid-{z}", packs, nodes), pack_mesh(GN2, sky, 180, f"town-nowalk-far-{z}", packs, nodes), pack_mesh(D2, sky, 60, f"town-nowalk-fine-{z}", packs, nodes), pack_mesh(s.PN, sky, tile, f"town-nowalk-pane-{z}", packs, nodes), pack_facades(W.F, sky, tile, f"town-wall-{z}", packs, nodes), pack_facades(W.FN, sky, 180, f"town-nowalk-farwall-{z}", packs, nodes)]
        fol = {k: [[round(float(q), 2) if isinstance(q, (int, float, np.floating)) else q for q in p] for p in v] for k, v in FOLIAGE.items() if v}; [FOLIAGE[k].clear() for k in FOLIAGE]; print(z, "세모(바닥·먼바닥·물건·먼물건·잔손질·유리·벽·먼벽)", n, "간판", len(W.signs), "나무", len(fol.get("trees", [])), "덤불", len(fol.get("bushes", [])))
        gi = Mesh()
        for i, y in W.inside.items():                                         # 벽으로 닫힌 건물 속은 걷지 않아요
            for q in polys(Polygon(W.raster[i][0]).buffer(0)):
                for t in shapely.constrained_delaunay_triangles(q.simplify(.05)).geoms: o = len(gi.p); c = list(t.exterior.coords)[:3]; gi.p += [V(x, y, zz) for x, zz in c]; gi.c += [PL("#808080")] * 3; gi.i += [o, o + 1, o + 2]
        pack_mesh(gi, sky, 180, f"town-nowalk-inside-{z}", packs, nodes)
        return {"signs": W.signs, "fences": W.fences, "foliage": fol, "lines": [l if len(l) > 4 else [*l, round(float(s.gy(l[0], l[1])), 2)] for l in W.lines], "night": {"glow": {"lamp": W.lamps, "shop": W.shopglow, "ball": getattr(W, "balls", []), "red": getattr(W, "lamps_red", [])}}, **({"parked": W.parked} if W.parked else {}), **({"vendors": s.vendors} if getattr(s, "vendors", None) else {}), **({"hall": s.hall} if getattr(s, "hall", None) else {})}
def apart(F, *solid):
    """같은 자리에 겹친 두 벽(큰 건물 벽과 그 안에 든 작은 채의 벽)은 서로 자글거려요: 큰 벽에 다 덮이는 작은 벽은 빼고, 일부만 겹치면 작은 쪽을 1.4 cm 안으로 넣어요. 물건 면과 겹친 유리는 1.2 cm 앞으로"""
    n = len(F.P)
    if not n: return
    P = np.array([[[float(v) for v in p[:3]] for p in q] for q in F.P]); nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(nn, axis=1); nn /= A[:, None] + 1e-12; ok = (np.abs(nn[:, 1]) < .02) & (A > .01); d = (P.mean(1) * nn).sum(1); t = np.c_[-nn[:, 2], nn[:, 0]]
    ang = np.degrees(np.arctan2(nn[:, 2], nn[:, 0])); box = lambda i, tt: ((P[i][:, [0, 2]] @ tt).min(), (P[i][:, [0, 2]] @ tt).max(), P[i][:, 1].min(), P[i][:, 1].max()); H = {}
    for i in np.flatnonzero(ok): H.setdefault((int(round(ang[i] / 2)) % 180, int(math.floor(d[i] / .05))), []).append(i)
    ar = lambda b: (b[1] - b[0]) * (b[3] - b[2]); drop, sh = set(), {}
    for i in np.flatnonzero(ok):
        k0, k1 = int(round(ang[i] / 2)) % 180, int(math.floor(d[i] / .05))
        for j in (v for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for v in H.get(((k0 + a_) % 180, k1 + b_), ())):
            if j <= i or i in drop or j in drop or nn[i] @ nn[j] < .9998 or abs((P[j].mean(0) - P[i].mean(0)) @ nn[i]) > .008: continue
            a, b = box(i, t[i]), box(j, t[i]); w, h = min(a[1], b[1]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[2], b[2])
            if w < .05 or h < .05: continue
            s_, big = (i, j) if ar(a) < ar(b) else (j, i)
            if w * h > .97 * min(ar(a), ar(b)): drop.add(s_)
            else: sh[s_] = min(sh.get(s_, 0), sh.get(big, 0) - .014)
    m = 0
    for S in solid:
        if not len(S.i): continue
        Q = np.asarray(S.p, float)[np.asarray(S.i, int).reshape(-1, 3)]; q = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); L = np.linalg.norm(q, axis=1); q = q / (L[:, None] + 1e-12); e = np.flatnonzero((np.abs(q[:, 1]) < .02) & (L > .3)); g = {}
        for k in e: g.setdefault((int(round(math.degrees(math.atan2(q[k, 2], q[k, 0])) / 2)) % 180, int(math.floor((Q[k, 0] @ q[k]) / .05))), []).append(k)
        for i in np.flatnonzero(ok):
            if i in drop or A[i] > 12: continue
            k0, k1 = int(round(ang[i] / 2)) % 180, int(math.floor(d[i] / .05)); c = P[i].mean(0)
            for k in (v for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for v in g.get(((k0 + a_) % 180, k1 + b_), ())):
                if q[k] @ nn[i] > .9998 and abs((c - Q[k, 0]) @ q[k]) < .006 and (np.abs(Q[k].min(0) - .01 <= c) & (c <= Q[k].max(0) + .01)).all(): sh[i] = .012; m += 1; break
    for i, v in sh.items(): F.P[i] = [type(p)((p[0] + nn[i, 0] * v, p[1], p[2] + nn[i, 2] * v)) if isinstance(p, (list, tuple)) else p + nn[i] * v for p in F.P[i]]
    if drop:
        for a in ("P", "UV", "S", "C"): l = getattr(F, a); l[:] = [v for i, v in enumerate(l) if i not in drop]
    print("겹친 벽: 뺀 것", len(drop), "비킨 것", len(sh), "유리", m)
def vbuf(P):
    """마디마다 폭이 다른 길: [(x, z, 왼쪽 폭, 오른쪽 폭), …] (한 폭이면 반씩). 왼쪽 = 진행 방향 왼손 쪽"""
    q = [(p[0], p[1], p[2] / 2, p[2] / 2) if len(p) == 3 else p for p in P]; c = np.array([v[:2] for v in q], float); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; return Polygon(np.r_[c + N * np.array([v[2] for v in q])[:, None], (c - N * np.array([v[3] for v in q])[:, None])[::-1]]).buffer(0)
def curve(P, n=3):
    """꺾인 선을 매끈하게(모서리 깎기 n 번). 폭 같은 뒷자리 값도 함께 이어요"""
    P = np.array(P, float)
    for _ in range(n): Q = [P[0]]; [Q.extend((a * .75 + b * .25, a * .25 + b * .75)) for a, b in zip(P, P[1:])]; P = np.array(Q + [P[-1]])
    return P.tolist()
class Real:
    def __init__(s, fl, look, name="", shops=(), year=1990, struct="철근콘크리트구조", hh=0): s.fl, s.look, s.name, s.shops, s.year, s.struct, s.hh, s.use, s.dong, s.i, s.k = fl, look, name, list(shops), year, struct, hh, "", "", -1, ""
GOV_ = None
def gov_all():
    """국토교통부 GIS건물통합정보(tools/data/real_harbor.json)의 [바닥 모양, 자료]"""
    global GOV_
    if GOV_ is None: J = json.load(open(os.path.join(TOOLS, "data", "real_harbor.json"))); LK = json.load(open(os.path.join(TOOLS, "data", "looks_harbor.json")))["b"]; P = [Polygon(b[7]).buffer(0) for b in J["b"]]; T = STRtree(P); lk = {}; [lk.update({min(h, key=lambda i: P[i].area): k}) for x, z, k in LK for h in [[int(i) for i in T.query(Point(x, z)) if P[int(i)].contains(Point(x, z))]] if h]; GOV_ = [(p, b, lk.get(i)) for i, (p, b) in enumerate(zip(P, J["b"]))]
    return GOV_
def set_frame(T):
    """다른 장면(답동 등)의 좌표로 그리는 구역: 건물자료(차이나타운 좌표)를 T(x, z) 로 옮겨 둬요"""
    global GOV_
    L = gov_all(); GOV_ = [(Polygon([T(*q[:2]) for q in p.exterior.coords]), *r) for p, *r in L]
def gov(x, z): c = [p for p, _, _ in gov_all() if p.contains(Point(x, z))]; return min(c, key=lambda p: p.area)
def put(h, p, kind, fl, look, front=None, y0=None, det=0, **k):
    """건물 하나: front 는 드나드는 쪽 점들(가까운 변이 앞). look["rc"]: 위성사진에서 본 지붕 빛깔"""
    W = h.W; r = ring_cw(p); n = len(r); fs = []; F_ = front or []; g = [h.hf(*q) for q in r]; look = dict(look or {}); rc = look.pop("rc", None); sv = K.URE[:], K.ROOFC[:]
    if rc: K.URE[:] = [M(rc, "stucco")]; K.ROOFC[:] = [M(rc, "stucco")]
    for i in range(n): a, b = r[i], r[(i + 1) % n]; nn, t = out_n(a, b); m = (np.array(a) + b) / 2; fs.append(2 if math.dist(a, b) > 1.6 and any((np.array(q) - m) @ nn / (np.linalg.norm(np.array(q) - m) + 1e-9) > .6 and np.linalg.norm(np.array(q) - m) < 16 for q in F_) else 0)
    lo = min(g); fy = [h.hf(*((np.array(r[i]) + r[(i + 1) % n]) / 2 + out_n(r[i], r[(i + 1) % n])[0] * .6)) for i in range(n) if fs[i]]; y = y0 if y0 is not None else (max(fy) if fy else (lo + max(g)) / 2) + .12; look = {"fl": fl, **look}; W.real = Real(fl, look, **k); top = W.building(p, y, kind, fl, fs, 17 * (W.nb + 3), det, lo); W.real = None; K.URE[:], K.ROOFC[:] = sv; return y, top
def auto(h, skip=(), roofs={}, looks={}, fronts=None, road=None):
    """구역 안의 나머지 건물을 자료(용도·구조·층수)와 적어 둔 겉모습대로 세워요. skip: 손으로 짓거나 헐린 집의 자리, road: 앞을 정할 길 도형"""
    n = 0; road = road if road is not None else unary_union([q[1] for q in h.P if q[0] in ("road", "alley", "sett", "red", "wblock", "bluish", "walk")])
    for p, b, lk in gov_all():
        if not h.Z.contains(p.centroid) or p.area < 11 or any(p.contains(Point(q)) for q in skip) or (lk or {}).get("gone"): continue
        use, st, yr, fl, hh = b[:5]; key = next((q for q in looks if p.contains(Point(q))), None); lk = {**(lk or {}), **(looks.get(key) or {})}; fl = int(lk.get("fl") or fl or (max(1, round(hh / 3.2)) if hh else 1)); rc = next((c for q, c in roofs.items() if p.contains(Point(q))), None); rc and lk.update(rc=rc)
        kind = lk.pop("k", None) or ("villa" if fl >= 3 or "공동" in use else "house2" if fl == 2 and "단독" in use else "shop" if "근린" in use else ("shack" if "목" in st and p.area < 120 or not use and p.area < 70 else "house") if fl == 1 else "house2"); c = np.array(p.centroid.coords[0]); q = shapely.ops.nearest_points(road, p.centroid)[0] if not road.is_empty else p.centroid; fr = [(q.x, q.y)] if p.distance(q) < 9 else []; put(h, Polygon(p.exterior).simplify(.15), kind, fl, lk, fr, year=yr or 1985, struct=st or "", hh=hh); n += 1
    print(h.name, "자료대로 세운 집", n)
def face(r, i): a, b = np.array(r[i], float), np.array(r[(i + 1) % len(r)], float); nn, t = out_n(a, b); return Fr((a + b) / 2, t, nn), math.dist(a, b), a, b
def win(h, fr, x, y, w, hh, mull=2, col="#f1f0ea"):
    """창 하나: 흰 틀과 창살, 뒤판은 밤에 불이 켜지는 창 재질"""
    F, D = h.W.F, h.W.D; c = PL(col); F.quad(fr.uv(x - w / 2, .03), fr.uv(x + w / 2, .03), y, y + hh, M("#5a6670", "plain"), "glass", n=max(1, mull), ch=hh, seed=int(abs(x * 7 + y * 3)) % 97, sash="white" if col != "#3a3d40" else "black"); e = .07
    fr.box(D, x - w / 2 - e, x + w / 2 + e, y - e, y, .0, .10, c); fr.box(D, x - w / 2 - e, x + w / 2 + e, y + hh, y + hh + e, .0, .08, c); fr.box(D, x - w / 2 - e, x - w / 2, y, y + hh, .0, .08, c); fr.box(D, x + w / 2, x + w / 2 + e, y, y + hh, .0, .08, c)
def awn(m, fr, x0, x1, y, d, drop, cols):
    """차양: 비스듬한 천과 앞 드림"""
    n = max(1, round((x1 - x0) / .45)) if len(cols) > 1 else 1; w = (x1 - x0) / n
    for k in range(n): a, b = x0 + w * k, x0 + w * (k + 1); c = PL(cols[k % len(cols)]); fr.quad(m, [(a, y - drop, d), (b, y - drop, d), (b, y, .04), (a, y, .04)], c); fr.quad(m, [(a, y - drop - .18, d), (b, y - drop - .18, d), (b, y - drop, d), (a, y - drop, d)], c)
    for e in (x0, x1): m.tri(fr.p(e, y, .04), fr.p(e, y - drop, d), fr.p(e, y - drop, .04), PL(cols[0]))
def old(m, f=lambda x, z: True): return [tuple(q) for q in json.load(open(os.path.join(HERE, f"old_{m}.json"))) if f(q[0], q[1])]
def merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict): merge(a.setdefault(k, {}), v)
        elif isinstance(v, list): a.setdefault(k, []).extend(v)
        else: a[k] = v
    return a
def rim(packs, nodes, f):
    """울타리에 걸쳐 잘린 옛 땅 세모의 바깥쪽 조각(cut.py 가 적어 둔 것): 옛 빛깔·그늘 그대로 넣어요"""
    if not isinstance(f, np.ndarray) and not os.path.exists(f): return
    r = f if isinstance(f, np.ndarray) else np.load(f)["r"].astype(float)
    if not len(r): return
    if r.shape[1] > 13 and r[:, 13].any() and not r[:, 13].all(): [rim(packs, nodes, r[r[:, 13] == v]) for v in (0, 1)]; return
    solid = r.shape[1] > 13 and bool(r[0, 13]); P = r[:, :9].reshape(-1, 3, 3); C = r[:, 9:13]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; Q, c, st, size = K._quant(P.reshape(-1, 3)); Cb = np.repeat(np.round(C).astype(np.uint8), 3, 0); Nb = np.concatenate([np.round(np.repeat(n, 3, 0) * 127).astype(np.int8), np.zeros((len(Q), 1), np.int8)], 1)
    _, fi, inv = np.unique(np.concatenate([Q, Cb, Nb], 1).astype(np.int32), axis=0, return_index=True, return_inverse=True); packs.append((Q[fi], Cb[fi], [inv.reshape(-1, 3)], [0], c, st, size, Nb[fi])); nodes.append({"name": "town-solid-rim" if solid else "town-land-rim", "mesh": len(packs) - 1, "translation": c.tolist(), "scale": [st] * 3}); print("가장자리 조각", len(P))
def save(path, name, zones, rimf=None):
    packs, nodes, ex = [], [], {}
    for h in zones: merge(ex, h.parts(packs, nodes)); [ex.setdefault("alt", {}).update({q.name: q.parts(packs, nodes)}) for q in getattr(h, "extra", ())]      # extra: 장면에 따라 빼는 조각(월미바다열차 장면은 제 역을 써요)
    rimf and rim(packs, nodes, rimf); ex["hand"] = 1; sp = {}; [sp.update(getattr(h, "spots", {})) for h in zones]; ex["spots"] = sp
    _write_packed(path, name, packs, nodes, list(range(len(nodes))), ex); print("저장", path, os.path.getsize(path) // 1024, "KB")
