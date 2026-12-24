"""자유공원 바닥을 겹치지 않는 '한 장'으로 깔아요.

예전에는 산책길·광장·마당·디딤판을 따로따로 얹어서, 만나는 자리마다 틈·세모 조각·튀어나온 턱이 생겼어요.
여기서는 (1) 모든 포장 구역을 평면 도형으로 모아 모서리를 둥글리고, (2) 경계선과 격자선을 한꺼번에 잘라 면을 만들고,
(3) 어디서나 하나뿐인 높이 함수로 올려요. 이웃한 면은 점을 나눠 써서 틈도 겹침도 생길 수 없어요.
턱(경계석)과 흙 둔덕은 그 '바깥 테두리'를 따라 한 번에 둘러요.
"""
import math
import numpy as np
import shapely
from shapely.geometry import box, LineString, Point, Polygon, MultiPolygon
from shapely.ops import polygonize, unary_union
from glbkit import mix
from walkkit import shade, tint
from street_front import hexcol

LIFT = .15                                                                                            # 포장 윗면: 땅 높이 + 15 cm
KERB_W, KERB_H = .17, .075                                                                            # 화강석 경계석
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1))

# ── 자유공원로: 동쪽 비탈을 올라와 카페 앞을 지나고, 서쪽에서 북쪽으로 굽어 완만하게 내려가는 일방통행 찻길 ─────────
# 가운데 줄은 OSM 231020904, 광장 앞 굽은 자리는 2025년 4월 항공사진(화분 → 비스듬히 선 차 → 차로 → 카페 순서)을 따랐어요. 높이는 어림이에요.
ROAD_K = [((575.6, 27.7), 44.2), ((564.5, 29.8), 44.45), ((554.7, 31.6), 44.75), ((531.1, 36.1), 45.1), ((507.3, 38.9), 45.6), ((489., 36.2), 46.2), ((472.9, 29.4), 47.0), ((456., 21.4), 48.0), ((441., 14.1), 49.0), ((430., 8.5), 49.6), ((419.3, 3.1), 49.62),
          ((413.6, -.7), 49.58), ((410.4, -5.6), 49.4), ((408.6, -12.), 49.1), ((406.7, -19.6), 48.75), ((404.2, -29.4), 48.35), ((400.4, -44.), 47.75), ((393.6, -58.6), 47.1), ((388.4, -69.), 46.6), ((386.3, -80.1), 46.2), ((387.4, -90.), 45.8),
          ((391.6, -105.4), 45.2), ((395.9, -120.9), 44.75), ((400.2, -136.), 44.45), ((404.6, -153.5), 44.2), ((407.0, -163.6), 43.95), ((409.6, -174.8), 43.7)]     # 두 끝은 둘레 동네 길(실제 지도의 같은 길)과 그대로 이어져요
LANE = 2.75                                                                                            # 차도 반너비(말뚝 줄 사이 약 5.5 m)


def spline(P, step=.6):
    """점들을 지나는 매끈한 곡선."""
    P = np.asarray(P, float); E = np.vstack((2 * P[0] - P[1], P, 2 * P[-1] - P[-2])); q = []
    for i in range(1, len(E) - 2):
        a, b, c, d = E[i - 1:i + 3]; ta = np.hypot(*(b - a)[:2]) ** .5; tb = np.hypot(*(c - b)[:2]) ** .5; tc = np.hypot(*(d - c)[:2]) ** .5                # 고르지 않은 간격에서도 고리가 생기지 않는 방식
        m1 = (c - b + tb * ((b - a) / ta - (c - a) / (ta + tb))); m2 = (c - b + tb * ((d - c) / tc - (d - b) / (tb + tc)))
        for t in np.linspace(0, 1, 14, endpoint=False): q.append((2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * c + (t ** 3 - t * t) * m2)
    q = np.array(q + [P[-1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; u = np.linspace(0, s[-1], int(s[-1] / step) + 2)
    return np.stack([np.interp(u, s, q[:, k]) for k in range(q.shape[1])], 1)


_R = spline([(*p, y) for p, y in ROAD_K]); ROAD, ROAD_YS = _R[:, :2], _R[:, 2]


def road_pull(h, x, z):
    """찻길 둘레 땅: 길 폭은 평평하게, 서쪽은 기념탑 언덕으로 오르는 비탈, 동쪽은 제물포고 쪽으로 떨어지는 비탈."""
    k = np.flatnonzero((x > 355) & (z < 70) & (z > -192)); T = np.gradient(ROAD, axis=0); S = np.r_[0, np.cumsum(np.hypot(*np.diff(ROAD, axis=0).T))]
    for a in range(0, len(k), 4000):
        i = k[a:a + 4000]; d2 = (x[i, None] - ROAD[None, :, 0]) ** 2 + (z[i, None] - ROAD[None, :, 1]) ** 2; j = d2.argmin(1); d = np.sqrt(d2[np.arange(len(i)), j]); u = T[j] / np.maximum(np.hypot(*T[j].T), 1e-9)[:, None]
        ys = np.interp(S[j] + (x[i] - ROAD[j, 0]) * u[:, 0] + (z[i] - ROAD[j, 1]) * u[:, 1], S, ROAD_YS)            # 점 사이를 이어 읽어 내리막이 톱니처럼 울퉁불퉁하지 않게
        side = T[j, 0] * (z[i] - ROAD[j, 1]) - T[j, 1] * (x[i] - ROAD[j, 0])                           # + 북·동쪽, - 남·서쪽
        north = ss(2, -14, z[i]); out = side > 0; hi = h[i]
        wide = 11.5 + 14.5 * north                                                                     # 북쪽 길 서편은 넓게 깎아 산비탈로 잇고, 광장 동쪽은 짧게 이어요
        end = ss(-172, -190, ROAD[j, 1] * 0 + z[i]); t = 1 - ss(5.9, wide, d)
        west = hi + (ys - hi) * t
        bench = np.maximum(ys - .30 * np.maximum(d - 5.6, 0), 41.4); low = ys - .62 * np.maximum(d - 5.6, 0)
        east = np.where(d < 5.6, ys, np.maximum(np.minimum(hi, bench + 60 * ss(60, 120, d)), low)); east = west + (east - west) * north
        h[i] = hi + (np.where(out, east, west) - hi) * (1 - end)
    return h


def soft(x, z, s=1.0):
    x, z = np.asarray(x, float) / s, np.asarray(z, float) / s
    return np.clip(.5 + .22 * np.sin(x * .13 + z * .09) + .14 * np.sin(x * .29 - z * .23 + 1.3) + .09 * np.sin(x * .61 + z * .53 + 2.1) + .06 * np.sin(x * 1.37 - z * 1.19 + .4), 0, 1)


def strip(P, hw, hw2=None):
    """선을 따라 편 띠(양 끝은 잘린 모양)."""
    return LineString(np.asarray(P, float)).buffer(hw, cap_style="flat", join_style="round", quad_segs=6)


def side_strip(P, a, b):
    """선에서 오른쪽(+)·왼쪽(-)으로 a~b 떨어진 띠. (x, z) 를 그대로 (x, y) 로 본 좌표예요."""
    L = LineString(np.asarray(P, float)); s = -1 if a + b > 0 else 1; a, b = sorted((abs(a), abs(b)))
    big = L.buffer(s * b, single_sided=True, join_style="round", quad_segs=8)
    return big.difference(L.buffer(a, cap_style="flat", quad_segs=8)) if a > 0 else big


def polys(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-4]


def cut_stone(v):
    """다듬은 화강석 색. 아주 옅은 풀빛(초록/빨강 1.06)이 walk-3d.js 의 바닥 그리개에게 '경계석·디딤돌·축대' 라고 알려 주는 표시예요."""
    return np.array([v, v * 1.0265, v * .965])


class Ground:
    def __init__(self, G):
        self.G = G; self.mats, self.near, self.stairs, self.thin, self.zones, self.pins = [], [], [], [], [], []

    # ── 구역 모으기 ─────────────────────────────────────────
    def mat(self, name, poly, c1, c2=None, scale=.5, level=None, tiles=None, wide=True, lines=(), grow=.04, fill=True, lay=None):
        """포장 구역. 먼저 넣은 것이 위예요. level = 높이 차(찻길은 낮게), tiles(x, z) = 칸마다 한 색, lines = 더 자를 선."""
        poly = (shapely.make_valid(poly) if not poly.is_valid else poly).simplify(.012)
        self.mats.append(dict(name=name, poly=poly, c1=hexcol(c1) if isinstance(c1, str) else c1, c2=None if c2 is None else hexcol(c2) if isinstance(c2, str) else c2, scale=scale, level=level, tiles=tiles, wide=wide, lay=lay, lines=list(lines), grow=grow, fill=(0. if grow > 0 else 1e9) if fill is True else 1e9 if fill is False else float(fill)))                # fill=False: 좁은 띠·선은 귀퉁이를 메우는 데 쓰지 않아요

    def flush(self, poly, lift, name="", y=None, r=1.4):
        """이미 있는 바닥(광장·찻길·코트·다른 계단): 여기는 비워 두고 높이를 맞춰요. y = 평평한 바닥의 윗면 높이(비탈에 놓인 쉼터는 땅 높이와 달라요)."""
        if not poly.is_empty: self.near.append((poly.simplify(.01), lift, name))
        if y is not None and not poly.is_empty: self.pins.append((poly, (lambda x, z, f=y: np.asarray(f(x, z), float) - lift) if callable(y) else y - lift, r))

    def H(self, x, z, n=None):
        """땅 높이. 높이가 정해진 쉼터 둘레 r 미터는 그 높이로 모여요. (n = 앞의 몇 개만)"""
        h = np.array(self.G["H"](x, z), float)
        for p, y, r in self.pins[:n]: w = 1 - ss(.05, r, shapely.distance(shapely.points(x, z), p)); h += ((y(x, z) if callable(y) and np.any(w > 0) else h if callable(y) else y) - h) * w
        return h

    def rest(self, p, line, solid, hw, out):
        """계단 끝과 넓은 길 사이의 짧은 토막: 비탈로 남기지 않고, 넓은 길 높이에 맞춘 평평한 참으로 만들어요."""
        L = line.length; s0 = line.project(Point(p))
        for sg in (-1, 1):
            q = np.array([line.interpolate(min(max(s0 + sg * v, 0), L)).coords[0] for v in np.arange(0, 2.9, .1)]); hit = np.flatnonzero(shapely.contains_xy(solid, q[:, 0], q[:, 1]))
            if not len(hit) or hit[0] < 3 or (q[hit[0]] - p) @ out <= 0: continue                     # 계단 바깥쪽으로만
            e = q[hit[0]]; d = e - p; D = float(np.hypot(*d))
            if D < .25: continue
            d = d / D; n = len(self.pins); y = float(np.ravel(self.H(*e))[0]); y_ = float(np.ravel(self.H(*p))[0])
            if abs(y - y_) < .08: return
            def f(x, z, p=p, d=d, D=D, y=y, n=n):
                x, z = np.asarray(x, float), np.asarray(z, float); u = (x - p[0]) * d[0] + (z - p[1]) * d[1]; t = np.clip(u / D, 0, 1); side = self.H(x + d[0] * (D - u), z + d[1] * (D - u), n); return y * (1 - t) + side * t
            self.pins.append((strip([p - d * .02, e], hw + .12), f, .7)); print("flat rest", np.round(p, 1).tolist(), "rise", round(y - y_, 2), "over", round(D, 2)); return

    def square(self, p, out, hw):
        out = out / max(np.hypot(*out), 1e-9); n = np.array([-out[1], out[0]]); e = np.array([p + n * u + out * r for u in np.linspace(-hw, hw, 5) for r in (.06, .8)]); h = self.H(*e.T); dv = float(np.ptp(h[::2]))
        if dv < .07: return
        R = strip([p - out * .02, p + out * 1.05], hw + .3); near = unary_union([q for q, _, _ in self.near])
        if R.intersection(near).area > .12 * R.area: return
        self.pins.append((R, float(self.H(*np.array([p + out * .05]).T)[0]), float(np.clip(R.distance(near), .35, 1.3)))); print("square foot", np.round(p, 1).tolist(), "tilt was", round(dv, 2))

    def zone(self, poly, P, step, hw):
        """긴 띠 구역: 네모 격자 대신 길을 가로지르는 선으로 나눠요 (세모도 아끼고, 무늬가 길 방향으로 곧아요)."""
        P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(1, int(round(L[-1] / step))); s = np.linspace(0, L[-1], n + 1); at = lambda v: np.c_[np.interp(v, L, P[:, 0]), np.interp(v, L, P[:, 1])]; t = at(np.minimum(s + .7, L[-1])) - at(np.maximum(s - .7, 0)); t /= np.hypot(*t.T)[:, None]; q = at(s); m_ = np.c_[-t[:, 1], t[:, 0]]; self.zones.append((poly, [LineString([a - b * hw, a + b * hw]) for a, b in zip(q, m_)]))

    def stair(self, Q, hw, name="", trim=True):
        self.stairs.append(dict(Q=np.asarray(Q, float), hw=hw, name=name, trim=trim))

    def path(self, Q, hw, c1, c2, name, run=None):
        """좁은 산책길: 가로 단면이 평평하고, 가파른 토막은 계단이 돼요. run = (시작, 끝) 미터: 넓은 길을 조금 파고들어서라도 여기부터 여기까지 계단."""
        Q = np.asarray(Q, float); self.thin.append(dict(Q=Q, hw=hw, name=name, run=run)); self.mat(name, strip(Q, hw), c1, c2, wide=False); self.zone(strip(Q, hw + .06), Q, 1.3, hw + .3)

    def wall_of(self, P, N, hw):
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, L[-1], max(6, int(L[-1] / .3))); at = lambda A: np.c_[np.interp(t, L, A[:, 0]), np.interp(t, L, A[:, 1])]; p, n = at(P), at(N); n /= np.hypot(*n.T)[:, None]; w = (hw + self.cheek(t, L[-1]) - .01)[:, None]; a, b = p + n * w, p - n * w
        return unary_union([Polygon([a[k], a[k + 1], b[k + 1], b[k]]).buffer(.001) for k in range(len(t) - 1)]).buffer(.004).intersection(strip(P, hw + .31))

    # ── 도형 다듬기 ─────────────────────────────────────────
    def solve(self):
        G, H = self.G, self.H; wide = unary_union([m["poly"] for m in self.mats if m["wide"]]); near = unary_union([p for p, _, _ in self.near]) if self.near else Polygon(); solid = unary_union([wide, near]); self.wide = wide
        runs = []
        for k, t in enumerate(self.thin):
            if t["run"]:                                                                             # 자리가 모자라 너무 가팔라지는 곳: 정해 둔 길이만큼
                q = LineString(t["Q"]); runs.append((np.array([q.interpolate(v).coords[0] for v in np.linspace(*t["run"], 24)]), t["hw"], t["name"], k)); continue
            for a, b, steep in G["steep_runs"](t["Q"]):
                if steep: runs.append((t["Q"][a:b + 1], t["hw"], t["name"], k))
        runs += [(s["Q"], s["hw"], s["name"], -1) for s in self.stairs]; self.stairs = []
        for Q, hw, name, k in runs:
            L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s = np.linspace(0, L[-1], max(4, int(L[-1] / .12))); C = np.c_[np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])]; T = np.gradient(C, axis=0); w = 7; T = np.stack([np.convolve(np.pad(T[:, a], w, mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), "valid") for a in (0, 1)], 1); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]
            stop = solid.buffer(.72); others = [strip(o["Q"], o["hw"] + .1) for j, o in enumerate(self.thin) if j != k and LineString(o["Q"]).distance(LineString(Q)) < .6]
            for o in others:                                                                          # 다른 산책길과 만나는 자리는 평평한 쉼터로 남겨요
                if o.intersection(LineString(Q)).length < 6.5: stop = stop.union(o)
            ok = np.ones(len(s), bool)
            for u in () if k >= 0 and self.thin[k]["run"] else np.linspace(-1, 1, 5): p = C + N * hw * u; ok &= ~shapely.contains_xy(stop, p[:, 0], p[:, 1])
            e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
            for a, b in zip(e[::2], e[1::2]):
                b = min(b, len(s) - 1)
                if s[b] - s[a] < .9: continue
                y0, y1 = H(*C[[a, b]].T)
                if abs(y1 - y0) < .34: continue
                j = np.unique(np.linspace(a, b, max(3, int((s[b] - s[a]) / .5) + 1)).round().astype(int)); P, M = C[j], N[j]; foot = Polygon(np.r_[P + M * hw, (P - M * hw)[::-1]]); foot = foot if foot.is_valid else foot.buffer(0)
                self.stairs.append(dict(P=P, N=M, hw=hw, name=name, foot=foot, wall=self.wall_of(P, M, hw)))
                for e_, i_ in ((P[0], P[1]), (P[-1], P[-2])): self.rest(e_, LineString(self.thin[k]["Q"] if k >= 0 else Q), solid, hw, e_ - i_); self.square(e_, e_ - i_, hw)
        fill = lambda g: unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > .8]) for p in polys(g)])
        feet = unary_union([s["foot"] for s in self.stairs]) if self.stairs else Polygon(); regs = unary_union([m["poly"] for m in self.mats])
        U = unary_union([regs, near, feet]).buffer(.95, quad_segs=6).buffer(-.95, quad_segs=6); U = U.buffer(-.3, quad_segs=4).buffer(.3, quad_segs=4)     # 오목한 모서리는 둥글게 메우고, 뾰족한 끝은 다듬어요
        S = U.intersection(regs.buffer(1.3)).difference(near.buffer(.001)).difference(feet)
        if self.stairs: S = S.difference(unary_union([strip(s["P"], s["hw"] + 1.2) for s in self.stairs]).difference(regs.buffer(.02)))       # 모서리를 메운 조각이 계단 옆구리를 타고 오르지 않게
        S = unary_union([p for p in polys(S.buffer(-.1).buffer(.1, join_style="mitre")) if p.area > .5]).simplify(.02); self.S = fill(unary_union([p for p in polys(S.difference(near).difference(feet)) if p.area > .05])); self.feet, self.nearU = feet, near
        left, self.vis = self.S, []
        for m in self.mats:
            g = m["poly"].buffer(m["grow"], join_style="mitre") if m["grow"] else m["poly"]; v = unary_union(polys(g.intersection(left))); left = unary_union(polys(left.difference(g))); self.vis.append(v)      # 4 cm 넉넉히 잡아 테두리와 구역 선 사이에 실낱 조각이 남지 않게
        n_s, a_s = 0, 0.                                                                               # 다른 바닥 사이에 실처럼 낀 조각(폭 9 cm 안쪽)은 가장 길게 맞닿은 이웃 바닥에 넘겨요
        for k, v in enumerate(self.vis):
            if v.is_empty or v.buffer(-.045).is_empty: continue
            thin = [q for q in polys(v.difference(v.buffer(-.045, join_style="mitre").buffer(.05, join_style="mitre"))) if .002 < q.area < .4]      # 넓은 조각은 일부러 그린 가는 띠예요
            for q in thin:
                near_ = q.buffer(.006); j = max((j for j in range(len(self.vis)) if j != k), key=lambda j: 0. if self.vis[j].is_empty else self.vis[j].intersection(near_).area)
                if self.vis[j].is_empty or self.vis[j].intersection(near_).area < .25 * (near_.area - q.area): continue
                self.vis[k] = self.vis[k].difference(q); self.vis[j] = unary_union(polys(unary_union([self.vis[j], q.buffer(.001, join_style="mitre").intersection(self.S)]))); n_s += 1; a_s += q.area
            self.vis[k] = unary_union(polys(self.vis[k]))
        print("thin floor slivers moved", n_s, round(a_s, 2))
        self.left = left                                                                              # 둥글리며 새로 생긴 조각: 가장 가까운 구역 것
        self._prep()

    def _prep(self):
        H = self.H; self.C = []
        for t in self.thin:
            Q = t["Q"]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; s = np.linspace(0, L[-1], max(3, int(L[-1] / .3))); P = np.c_[np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])]; self.C.append((P, H(*P.T), t["hw"]))
        self.nearP = [(p, l, shapely.prepare(p)) for p, l, _ in self.near]

    def Y(self, x, z):
        """포장 윗면 높이: 어디서나 하나뿐이에요."""
        x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); pt = shapely.points(x, z); h = self.H(x, z); w = 1 - ss(.05, 1.3, shapely.distance(pt, self.wide)); num, den = h * w, w.copy()
        for P, hp, hw in self.C:
            S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] + np.arange(len(P)) * 1e-9; T = np.gradient(P, axis=0); T = T / np.maximum(np.hypot(*T.T), 1e-9)[:, None]
            lo, hi = P.min(0) - hw - 1.6, P.max(0) + hw + 1.6; ix = np.flatnonzero((x > lo[0]) & (x < hi[0]) & (z > lo[1]) & (z < hi[1]))
            for a in range(0, len(ix), 3000):
                k = ix[a:a + 3000]; d2 = (x[k, None] - P[None, :, 0]) ** 2 + (z[k, None] - P[None, :, 1]) ** 2; j = d2.argmin(1); v = (1 - ss(hw + .25, hw + 1.5, np.sqrt(d2[np.arange(len(k)), j]))) * (1 - w[k]); num[k] += v * np.interp(S[j] + (x[k] - P[j, 0]) * T[j, 0] + (z[k] - P[j, 1]) * T[j, 1], S, hp); den[k] += v      # 점과 점 사이를 이어 읽어, 비탈길 바닥이 톱니처럼 울퉁불퉁하지 않게
        y = np.where(den > 1e-5, num / np.maximum(den, 1e-9), h); lift = np.full(len(x), LIFT)
        for p, l, _ in self.nearP:
            lo = p.bounds; ix = np.flatnonzero((x > lo[0] - 1.6) & (x < lo[2] + 1.6) & (z > lo[1] - 1.6) & (z < lo[3] + 1.6))
            if len(ix): lift[ix] += (l - lift[ix]) * (1 - ss(.02, 1.4, shapely.distance(pt[ix], p)))
        return y + lift

    def mat_at(self, x, z):
        pt = shapely.points(x, z); out = np.full(len(x), -1)
        for k, v in enumerate(self.vis):
            if v.is_empty: continue
            f = (out < 0); out[np.flatnonzero(f)[shapely.contains_xy(v, x[f], z[f])]] = k
        miss = np.flatnonzero(out < 0)
        if len(miss):
            D = np.array([shapely.distance(pt[miss], v) + m["fill"] if m["fill"] < 1e8 and not v.is_empty else np.full(len(miss), 1e9) for v, m in zip(self.vis, self.mats)]); out[miss] = D.argmin(0)
        return out

    # ── 면 만들기 ───────────────────────────────────────────
    def mesh(self, cell=1.7, seg=.8):
        S = self.S; x0, z0, x1, z1 = S.bounds; grid = [LineString([(x, z0 - 1), (x, z1 + 1)]) for x in np.arange(x0 - .37, x1 + cell, cell)] + [LineString([(x0 - 1, z), (x1 + 1, z)]) for z in np.arange(z0 - .41, z1 + cell, cell)]
        used, lines = Polygon(), []
        for poly, cr in self.zones:
            own = poly.intersection(S).difference(used); used = used.union(own.buffer(.002)); lines += [shapely.intersection(l, own) for l in cr]
        rest = S.difference(used); lines += [shapely.intersection(l, rest) for l in grid]; zoneU = used.buffer(.01); rings = [S.boundary]
        for m, v in zip(self.mats, self.vis):
            if v.is_empty: continue
            rings.append(v.boundary); lines += [shapely.intersection(l, v) for l in m["lines"]]
        near = unary_union([p for p, _, _ in self.near] + [self.feet]).buffer(.05); cutr = []
        for g in rings:                                                                                # 격자 구역의 선만 잘게 나눠요. 띠 구역은 가로선이 이미 나눠 줘요
            cutr += [shapely.segmentize(g.difference(zoneU), seg), g.intersection(zoneU)]
        net = shapely.union_all([g for g in cutr + lines if not g.is_empty], grid_size=.002)
        faces = [f for f in polygonize(getattr(net, "geoms", [net])) if f.area > 1e-7]; rp = np.array([f.representative_point().coords[0] for f in faces]); keep = shapely.contains_xy(S.buffer(.0015), rp[:, 0], rp[:, 1]); faces = [f for f, k in zip(faces, keep) if k]; rp = rp[keep]; mid = self.mat_at(rp[:, 0], rp[:, 1])
        V, ids = {}, lambda c: V.setdefault((round(c[0], 4), round(c[1], 4)), len(V)); F, bad = [], 0
        def cross(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        for f, mi, r in zip(faces, mid, rp):
            f = shapely.geometry.polygon.orient(f, 1.0); c = [(round(p[0], 4), round(p[1], 4)) for p in f.exterior.coords[:-1]]; n = len(c); tr = []
            if f.interiors: tr = [[(round(a, 4), round(b, 4)) for a, b in shapely.geometry.polygon.orient(t, 1.0).exterior.coords[:3]] for t in shapely.constrained_delaunay_triangles(f).geoms]; bad += 1
            elif n == 3: tr = [c]
            elif all(cross(c[k - 1], c[k], c[(k + 1) % n]) > 2e-4 for k in range(n)): tr = [[c[0], c[k], c[k + 1]] for k in range(1, n - 1)]
            else:
                cand = [f.centroid.coords[0], tuple(r)] + [tuple(np.average([c[k] for k in range(n)], 0, weights=w)) for w in np.random.default_rng(n).dirichlet(np.ones(n), 24)]
                best = max(cand, key=lambda q: min(cross(q, c[k], c[(k + 1) % n]) / (math.dist(c[k], c[(k + 1) % n]) + 1e-9) for k in range(n))); q = (round(best[0], 4), round(best[1], 4))
                if min(cross(q, c[k], c[(k + 1) % n]) for k in range(n)) > 1e-7: tr = [[q, c[k], c[(k + 1) % n]] for k in range(n)]
                else: tr = [[(round(a, 4), round(b, 4)) for a, b in shapely.geometry.polygon.orient(t, 1.0).exterior.coords[:3]] for t in shapely.constrained_delaunay_triangles(f).geoms]; bad += 1
            F.append(([[ids(p) for p in t] for t in tr], int(mi), [ids(p) for p in c], r))
        self.V = np.array(sorted(V, key=V.get)); self.F = F; self.VY = self.Y(*self.V.T); print("park sheet: faces", len(F), "tris", sum(len(f[0]) for f in F), "verts", len(self.V), "fallback", bad)

    def level(self, mi, v):
        l = self.mats[mi]["level"]
        return 0. if l is None else (np.asarray(l(*self.V[v].T), float) if callable(l) else float(l))

    def emit(self, m, MD):
        """면·턱 앞면을 그리고, 바깥 테두리 고리를 돌려줘요."""
        V, VY = self.V, self.VY; pool, edge = {}, {}
        for k, (tr, mi, ring, r) in enumerate(self.F):
            M = self.mats[mi]; flat = M["tiles"](*r) if M["tiles"] else None
            for t in tr:
                for v in t:
                    key = (v, mi) if flat is None else (v, "f", k)
                    if key not in pool:
                        c = flat if flat is not None else M["c1"] if M["c2"] is None else mix(M["c1"], M["c2"], float(soft(*V[v], M["scale"]))); lv = float(np.ravel(self.level(mi, [v]))[0]) if M["level"] is not None else 0.
                        pool[key] = len(m.p); m.p.append(np.array([V[v][0], VY[v] + lv, V[v][1]])); m.c.append(c)
                a, b, c_ = (pool[(v, mi) if flat is None else (v, "f", k)] for v in t); m.i += [a, c_, b]                                                    # (x, z) 반시계 → 위를 보는 면
            for a, b in zip(ring, ring[1:] + ring[:1]): edge[(a, b)] = mi
        kerb = hexcol("#bdb8ad"); nr = 0; rim = {}
        for (a, b), mi in edge.items():
            o = edge.get((b, a))
            if o is None: rim[a] = (b, mi) if a not in rim else rim[a]; self.rim2 = getattr(self, "rim2", []); self.rim2.append((a, b, mi)); continue
            if a < b and (self.mats[mi]["level"] is not None or self.mats[o]["level"] is not None):      # 높이가 다른 두 구역 사이의 턱
                A, B = (np.broadcast_to(self.level(q, [a, b]), 2) + VY[[a, b]] for q in (mi, o))
                if abs(A - B).max() < .004: continue
                lo, hi = np.minimum(A, B), np.maximum(A, B); q = [(V[a][0], lo[0], V[a][1]), (V[b][0], lo[1], V[b][1]), (V[b][0], hi[1], V[b][1]), (V[a][0], hi[0], V[a][1])]; m.quad(*(q if A[0] + A[1] > B[0] + B[1] else q[::-1]), kerb); nr += 1
        print("level risers", nr, "rim edges", len(self.rim2)); return self.loops()

    def loops(self):
        """테두리 변들을 이어 고리로 (고리마다 점 번호, 바깥은 오른쪽)."""
        nxt = {}
        for a, b, mi in self.rim2: nxt.setdefault(a, []).append(b)
        out = []
        while nxt:
            a = next(iter(nxt)); R = [a]
            while True:
                c = R[-1]; opt = nxt.get(c)
                if not opt: break
                if len(opt) > 1 and len(R) > 1:                                                        # 한 점에서 두 고리가 만나면 오른쪽으로 가장 꺾이는 변
                    d = self.V[c] - self.V[R[-2]]; opt.sort(key=lambda q: math.atan2(d[0] * (self.V[q] - self.V[c])[1] - d[1] * (self.V[q] - self.V[c])[0], d @ (self.V[q] - self.V[c])))
                b = opt.pop(0)
                if not opt: nxt.pop(c)
                if b == a: break
                R.append(b)
            if len(R) > 2: out.append(R)
        return out

    def rim_normals(self, P):
        e = np.roll(P, -1, 0) - P; l = np.hypot(*e.T)[:, None]; t = e / np.maximum(l, 1e-9); n1 = np.c_[t[:, 1], -t[:, 0]]; n0 = np.roll(n1, 1, 0); b = n0 + n1; q = np.hypot(*b.T)[:, None]; b = np.where(q > .05, b / np.maximum(q, 1e-9), n1)
        return b, np.clip(1 / np.maximum((b * n1).sum(1), .55), 1, 1.8)

    def kerbs(self, m, MD, loops, skip):
        """바깥 테두리를 따라 이어지는 화강석 경계석. skip(점들) = 경계석을 두지 않는 곳(계단 어귀·담·광장과 맞닿은 변)."""
        top, face = cut_stone(.775), hexcol("#aca79c"); n_ = 0; self.kerbed = []; lane = unary_union([p for p, _, nm in self.near if nm.startswith("찻길")] or [Polygon()]); emp = unary_union([p for p, _, nm in self.near if nm == "황제의 계단"] or [Polygon()])      # 마을 찻길과 만나는 어귀: 돌띠를 길보다 살짝 높여 얼룩덜룩 겹쳐 보이지 않게
        for R in loops:
            P = self.V[R]; y = self.VY[R] + self.rim_level(R); N, k = self.rim_normals(P); O = P + N * (KERB_W * k)[:, None]; mid = (P + np.roll(P, -1, 0)) / 2; on = ~skip(mid, N); n = len(R)
            for i in np.flatnonzero((~on) & np.roll(on, 1) & np.roll(on, -1)):                         # 한 변짜리 짧은 구멍은 메워요
                if np.hypot(*(P[(i + 1) % n] - P[i])) < .25 and self.feet.distance(Point(mid[i])) > .5 and self.nearU.distance(Point(mid[i])) > .3: on[i] = True
            el = np.hypot(*(np.roll(P, -1, 0) - P).T); st = np.flatnonzero(on & ~np.roll(on, 1))
            for a in st:                                                                              # 어디에도 이어지지 않는 짧은 경계석 토막은 두지 않아요
                k, l = a, 0.
                while on[k % n] and k < a + n: l += el[k % n]; k += 1
                if l < .75: on[np.arange(a, k) % n] = False
            e1 = (np.roll(P, -1, 0) - P) / np.maximum(el, 1e-9)[:, None]; e1 = np.c_[e1[:, 1], -e1[:, 0]]          # 변마다의 바깥쪽
            V3 = lambda q, h: (float(q[0]), float(h), float(q[1])); self.kerbed.append((R, on))
            from park_layout import wc, WC_HOLE; _w = wc(-5., 1.); pit = shapely.distance(shapely.points(mid + N * .06), WC_HOLE) < .06; dp = np.where(np.hypot(P[:, 0] - _w[0], P[:, 1] - _w[1]) < 13, .55, 1.35)       # 옆면은 흙 속 깊이 박아, 비탈에서도 밑이 들뜨지 않게 해요 (화장실 지붕 위만 얕게)
            for i in range(n):
                j = (i + 1) % n; a, b, oa, ob, ya, yb = P[i], P[j], O[i], O[j], y[i], y[j]
                if on[i] and not on[i - 1]: oa = a + e1[i] * KERB_W                                     # 끝나는 자리는 길과 직각으로 잘라, 뾰족한 날이 서지 않게 해요
                if on[i] and not on[j]: ob = b + e1[i] * KERB_W
                if not on[i]: w_ = .0 if pit[i] else .28 if self.nearU.distance(Point(mid[i])) < .3 else .07; ea, eb = a + (e1[i] if on[i - 1] else N[i]) * w_, b + (e1[i] if on[j] else N[j]) * w_; m.quad(V3(b, yb), V3(a, ya), V3(a, ya - dp[i]), V3(b, yb - dp[j]), face); z_ = -.014 if w_ < .2 else .006 if emp.distance(Point(mid[i])) < .3 else .018 if lane.distance(Point(mid[i])) < .3 else -.014; z_ > 0 and m.quad(V3(a, ya), V3(b, yb), V3(b, yb + z_), V3(a, ya + z_), top); w_ > 0 and m.quad(V3(a, ya + z_), V3(b, yb + z_), V3(eb, yb + z_), V3(ea, ya + z_), top); continue      # 맞닿은 바닥 밑으로 7 cm 혀를 넣어 실금을 막아요
                h = KERB_H; n_ += 1
                m.quad(V3(a, ya), V3(b, yb), V3(b, yb + h), V3(a, ya + h), face); m.quad(V3(a, ya + h), V3(b, yb + h), V3(ob, yb + h), V3(oa, ya + h), top); m.quad(V3(ob, yb + h), V3(oa, ya + h), V3(oa, ya - dp[i]), V3(ob, yb - dp[j]), face)
                if not on[i - 1]: m.quad(V3(oa, ya + h), V3(a, ya + h), V3(a, ya - dp[i]), V3(oa, ya - dp[i]), face)
                if not on[j]: m.quad(V3(b, yb + h), V3(ob, yb + h), V3(ob, yb - dp[j]), V3(b, yb - dp[j]), face)
        self.i1 = len(m.i); print("kerb pieces", n_)

    def plug(self, m, solids=()):
        """경계석·옆막이·다른 바닥이 만나는 귀퉁이에 남은 손바닥만 한 빈틈을 돌로 메워요."""
        P = np.asarray(m.p, float); T = shapely.polygons(P[np.asarray(m.i[self.i0:self.i1]).reshape(-1, 3)][:, [0, 1, 2, 0]][..., [0, 2]]); T = T[shapely.area(T) > 1e-7]; tr = shapely.STRtree(T); rest = unary_union([self.nearU, *[p for p, _ in solids]]); x0, z0, x1, z1 = self.own.bounds; c = hexcol("#b7b2a7"); n_, a_ = 0, 0.
        for x in np.arange(x0, x1, 12):
            for z in np.arange(z0, z1, 12):
                b = box(x, z, x + 12, z + 12)
                if not b.intersects(self.own): continue
                g = b.intersection(self.own).difference(shapely.union_all(T[tr.query(b)], grid_size=1e-4)).difference(shapely.clip_by_rect(rest, x - 1, z - 1, x + 13, z + 13))
                for p in polys(g.buffer(-.004).buffer(.03, join_style="mitre")):
                    if p.area < .004: continue
                    n_ += 1; a_ += p.area
                    for t in shapely.constrained_delaunay_triangles(p.simplify(.005)).geoms:
                        q = np.array(shapely.geometry.polygon.orient(t, -1.0).exterior.coords[:3]); m.tri(*[(float(u), float(h) + .07, float(v)) for (u, v), h in zip(q, self.edge_y(q))], c)
        print("plugged corners", n_, round(a_, 2))

    def tags(self, paving, edge):
        """바닥 세모마다 무늬 방향 꼬리표를 정하는 함수: 1~100 = 그 길을 따라, 128~254 = 정해진 각도, 255 = 손대지 않음 (walk-3d.js portSurface).
        paving = [(이름, 선), ...] 는 extras.paving 과 같은 순서, edge = 광장 북쪽 변의 각도."""
        turn = lambda a: 128 + int(round((a % math.pi) / math.pi * 126)) % 126; rule = []
        for m in self.mats:
            nm = m["name"]; own = [k for k, (n, _) in enumerate(paving) if n == nm or n == "벚꽃길" and nm in ("벚꽃길 테", "유도 블록") or n == "석정루 오르막" and nm == "갈림길 벽돌" or n == "찻길" and nm in ("보도", "물받이", "길턱", "산책로 어귀")]
            if own: rule.append(own); continue
            r = (next(q["poly"] for q in self.mats if q["name"] == "색칠한 길") if nm in ("물결", "색칠한 길 테") else m["poly"]).minimum_rotated_rectangle; c = np.array(r.exterior.coords)[:4] if r.geom_type == "Polygon" else np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float); e = max((c[1] - c[0], c[2] - c[1]), key=lambda v: float(np.hypot(*v)))
            rule.append(turn(m["lay"] if m["lay"] is not None else edge if nm in ("어귀", "광장 둘레 띠", "카페 앞") else math.atan2(e[1], e[0])))
        def f(T, W=None):
            out = np.full(len(T), 255, np.uint8); c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); x0, z0, x1, z1 = self.S.union(self.nearU).bounds; k = np.flatnonzero((np.abs(n[:, 1]) > .82 * np.linalg.norm(n, axis=1)) & (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 2] > z0) & (c[:, 2] < z1)); got = 0
            sq = next(p for p, _, nm in self.near if nm == "광장"); q = k[shapely.contains_xy(sq, c[k, 0], c[k, 2])]; out[q] = turn(edge)
            k = k[shapely.contains_xy(self.S, c[k, 0], c[k, 2])]; k = k[np.abs(c[k, 1] - self.Y(c[k, 0], c[k, 2])) < .3]; mi = self.mat_at(c[k, 0], c[k, 2])
            for j, r in enumerate(rule):
                s = k[mi == j]
                if not len(s): continue
                got += len(s)
                if isinstance(r, int): out[s] = r; continue
                D = np.array([shapely.distance(shapely.points(c[s][:, [0, 2]]), paving[i][1]) for i in r]); out[s] = 1 + np.array(r)[D.argmin(0)]
            print("paving tags", got, "of", len(T), "rules", len(rule)); return out
        return f

    def rim_level(self, R):
        own = getattr(self, "_own", None)
        if own is None:
            own = {}
            for a, b, mi in self.rim2:
                if self.mats[mi]["level"] is not None:
                    for v in (a, b): own[v] = float(np.ravel(self.level(mi, [v]))[0])
            self._own = own
        return np.array([own.get(v, 0.) for v in R])

    def ground_y(self, x, z):
        G = self.G; g, cs = G["ground_heights"], G["GROUND_CELL"]; u, v = (np.asarray(x) - G["IX0"]) / cs, (np.asarray(z) - G["GROUND_Z0"]) / cs; i, j = np.clip(u.astype(int), 0, g.shape[1] - 2), np.clip(v.astype(int), 0, g.shape[0] - 2); u, v = u - i, v - j
        return g[j, i] * (1 - np.maximum(u, v)) + g[j, i + 1] * np.maximum(u - v, 0) + g[j + 1, i] * np.maximum(v - u, 0) + g[j + 1, i + 1] * np.minimum(u, v)

    def soil_prep(self, solids=(), w=3.2):
        """포장·계단 옆막이·담(own) 테두리의 높이를 모아, 둘레 흙의 높이 함수를 만들어요. 0.5 m 격자에도 적어 두어 나무와 소품이 바로 물어볼 수 있게 해요."""
        own = unary_union([self.S.buffer(KERB_W, quad_segs=4), *[s["wall"] for s in self.stairs], *[p for p, _ in solids]]).buffer(.04, quad_segs=2).buffer(-.04, quad_segs=2).simplify(.012)
        rim = np.array([v for p in polys(own) for ring in [p.exterior, *p.interiors] for v in shapely.segmentize(ring, .35).coords[:-1]]); rim = rim[shapely.distance(shapely.points(rim), self.nearU) > .25]; ye = self.edge_y(rim) + .035
        for p, f in solids:
            k = np.flatnonzero(shapely.distance(shapely.points(rim), p) < .03)
            if len(k): ye[k] = [f(*q) for q in rim[k]]
        self.own, self.rim, self.rim_y, self.soil_w = own, rim, ye, w; shapely.prepare(own); shapely.prepare(self.nearU); shapely.prepare(self.S)
        x0, z0, x1, z1 = own.buffer(w + 1).bounds; self.gx0, self.gz0 = math.floor(x0), math.floor(z0); nx, nz = int((x1 - x0) * 2) + 4, int((z1 - z0) * 2) + 4; X, Z = np.meshgrid(self.gx0 + np.arange(nx) * .5, self.gz0 + np.arange(nz) * .5); q = np.c_[X.ravel(), Z.ravel()]
        k = np.flatnonzero(shapely.dwithin(shapely.points(q), own, w + .8)); off = np.zeros(len(q)); off[k] = self.soil(q[k]) - self.ground_y(*q[k].T); self.off = off.reshape(X.shape); self.zone_ = shapely.dwithin(shapely.points(q), own, w).reshape(X.shape)

    def soil(self, P):
        """흙 윗면: 테두리 높이에서 3 m 에 걸쳐 원래 땅으로. 다른 바닥(광장·찻길·돌계단)과 맞닿는 쪽은 그 밑의 땅 높이로 맞춰요."""
        pt = shapely.points(P); d = shapely.distance(pt, self.own); g = self.ground_y(*P.T); y = np.empty(len(P)); w = self.soil_w
        for a in range(0, len(P), 1500):
            k = slice(a, a + 1500); D = (P[k, None, 0] - self.rim[None, :, 0]) ** 2 + (P[k, None, 1] - self.rim[None, :, 1]) ** 2; W = 1 / (D + .04) ** 2; y[k] = (W @ self.rim_y) / W.sum(1)
        t = ss(0, w, d); t = np.where(d > w - .02, 1., t); sq = next((p for p, _, nm in self.near if nm == "광장"), None); s_ = ss(0, 1.5, shapely.distance(pt, self.nearU)); out = g + (y - g) * (1 - t) * s_
        if sq is not None: e = 1 - ss(.1, 2.4, shapely.distance(pt, sq)); out = out + np.clip(49.80 - out, 0, .5) * e * (1 - t)      # 중앙광장 모서리: 둘레 흙이 광장 바닥보다 푹 꺼진 웅덩이가 되지 않게 채워요
        return out

    def ground_fn(self, H1):
        """땅 높이 함수 H1 을 감싸요: 포장 둘레에서는 새 흙 윗면을 돌려줘서 나무·덤불·등이 뜨거나 묻히지 않게."""
        def f(x, z):
            u, v = (float(x) - self.gx0) * 2, (float(z) - self.gz0) * 2; i, j = math.floor(u), math.floor(v)
            if not (0 <= i < self.off.shape[1] - 1 and 0 <= j < self.off.shape[0] - 1) or not self.zone_[j:j + 2, i:i + 2].any(): return H1(x, z)
            q = Point(float(x), float(z))
            if self.S.contains(q) or self.nearU.contains(q) or self.feet.contains(q): return H1(x, z)
            u -= i; v -= j; o = self.off; return float(self.ground_y(x, z)) + o[j, i] * (1 - u) * (1 - v) + o[j, i + 1] * u * (1 - v) + o[j + 1, i] * (1 - u) * v + o[j + 1, i + 1] * u * v
        return f

    def apron(self, m, color, w=3.2, cuts=()):
        """포장 둘레의 흙: 경계석·계단 옆막이 윗선에서 3 m 에 걸쳐 원래 땅으로 매끈하게 이어지는 띠. 원래 땅은 이 띠 자리만큼 도려내요(돌려주는 도형)."""
        cs, x0, z0 = self.G["GROUND_CELL"], self.G["IX0"], self.G["GROUND_Z0"]; own = self.own
        def seg(g, cross=False):
            """고리마다 점을 촘촘히(0.9 m). cross: 땅 세모의 변과 만나는 점도 넣어 땅과 빈틈없이 맞물려요."""
            out = []
            for p in polys(g):
                R = []
                for ring in [p.exterior, *p.interiors]:
                    c = np.array(shapely.segmentize(ring, .9).coords)
                    if cross:
                        q = []
                        for a, b in zip(c[:-1], c[1:]):
                            ts = [0.]
                            for f in (lambda v: (v[0] - x0) / cs, lambda v: (v[1] - z0) / cs, lambda v: ((v[0] - x0) - (v[1] - z0)) / cs):
                                u, v = f(a), f(b); lo, hi = sorted((u, v)); ts += [(k - u) / (v - u) for k in range(math.ceil(lo), math.floor(hi) + 1) if abs(v - u) > 1e-9]
                            ts = np.unique(np.round([t for t in ts if 0 <= t < 1], 6)); q += [a + (b - a) * t for t in ts if t == 0 or t * np.hypot(*(b - a)) > .02 and (1 - t) * np.hypot(*(b - a)) > .02]
                        c = np.array(q + [q[0]])
                    if len(c) > 3: R.append(np.round(c, 4))
                if R: out.append(Polygon(R[0], [h for h in R[1:] if Polygon(h).area > .02]).buffer(0))
            return unary_union(out)
        B = [own.buffer(-.13, join_style="mitre").simplify(.02), seg(own)] + [seg(own.buffer(d, quad_segs=4).simplify(.03), d == w) for d in (.45, 1.35, w)] + [seg(own.buffer(w + .14, quad_segs=4).simplify(.03))]      # 맨 안쪽 13 cm 는 경계석 밑으로 들어가 실금 같은 틈을 막아요
        V, T = {}, []; ids = lambda c: V.setdefault((round(c[0], 4), round(c[1], 4)), len(V)); inner = unary_union([self.nearU.buffer(-.14), *cuts])      # cuts: 화장실 마당처럼 뚫린 자리.   다른 바닥 밑으로 14 cm 겹쳐, 땅과 맞닿는 선에 실금이 없게 해요
        for a, b in zip(B, B[1:]):
            for p in polys(b.difference(a).difference(inner)):
                if p.area < .003: continue
                p = shapely.segmentize(p, 1.0)
                for t in shapely.constrained_delaunay_triangles(p).geoms: T.append([ids(c) for c in shapely.geometry.polygon.orient(t, 1.0).exterior.coords[:3]])
        P = np.array(sorted(V, key=V.get)); d = shapely.distance(shapely.points(P), own); g = self.ground_y(*P.T); y = self.soil(P); dy = y - g; y = y - np.where(shapely.distance(shapely.points(P), own.boundary) > .03, np.where(shapely.contains_xy(own, P[:, 0], P[:, 1]), .05, 0), 0) - np.where(d > w + .05, .07, 0); n0 = len(m.p); m.p += [np.array([a, h, b]) for (a, b), h in zip(P, y)]; m.c += [color(a, b) for a, b in P]
        for a, b, c in T: m.i += [n0 + a, n0 + c, n0 + b]
        col_, n_s = hexcol("#aaa7a0"), 0                                                               # 계단 옆막이 높이의 흙이 낮은 경계석과 만나는 귀퉁이: 돌 옆면을 내려 틈을 막아요
        for p in polys(B[1]):
            for ring in (p.exterior, *p.interiors):
                R = np.array(ring.coords); mid = shapely.points((R[:-1] + R[1:]) / 2); ds = shapely.distance(mid, self.S); ok = (ds < KERB_W + .07) & (shapely.distance(mid, self.nearU) > .02)
                if not ok.any(): continue
                q_ = shapely.get_coordinates(shapely.shortest_line(shapely.points(R), self.S))[1::2]; yk = self.Y(*q_.T) + KERB_H; ys_ = self.soil(R)
                for i in np.flatnonzero(ok):
                    if max(ys_[i] - yk[i], ys_[i + 1] - yk[i + 1]) < .05: continue
                    V_ = lambda c, h: (float(c[0]), float(h), float(c[1])); a, b = R[i], R[i + 1]; m.quad(V_(a, min(yk[i], ys_[i]) - .12), V_(b, min(yk[i + 1], ys_[i + 1]) - .12), V_(b, ys_[i + 1]), V_(a, ys_[i]), col_); n_s += 1
        print("corner cheeks", n_s)
        near = d < .3; print("park apron tris", len(T), "verts", len(P), "max rise", round(float(dy[near].max()), 2), P[near][dy[near].argmax()].round(1).tolist(), "max cut", round(float(dy[near].min()), 2), P[near][dy[near].argmin()].round(1).tolist()); return B[-2].difference(self.nearU.difference(self.feet.buffer(.01)))       # 맨 바깥 14 cm 는 땅 밑으로 들어가 이음선을 막아요

    def edge_y(self, P):
        """테두리 점의 높이: 계단 옆이면 계단 돌턱, 아니면 포장 윗면."""
        pt = shapely.points(P); Q = np.array(P, float); d = shapely.distance(pt, self.S); k = np.flatnonzero((d > 1e-4) & (d < KERB_W + .12))
        if len(k): Q[k] = shapely.get_coordinates(shapely.shortest_line(pt[k], self.S.boundary))[1::2]      # 경계석은 안쪽 포장과 같은 높이로 평평해요. 바깥 비탈의 높이를 재면 흙이 턱보다 떠 버려요
        y = self.Y(*Q.T)
        for s in self.stairs:
            if "top" not in s: continue
            df_ = shapely.distance(pt, s["foot"]); k = np.flatnonzero((df_ < .42) & ~((df_ > .06) & (np.abs(d - KERB_W) < .05)))       # 비스듬히 지나는 길의 경계석 위 점은 길 높이 그대로
            if not len(k): continue
            d2 = ((P[k, None] - s["P"][None]) ** 2).sum(2); j = d2.argmin(1); t = s["T"][j]; a = ((P[k] - s["P"][j]) * t).sum(1); inside = (s["L"][j] + a > -.05) & (s["L"][j] + a < s["L"][-1] + .05); y[k] = np.where(inside, np.interp(s["L"][j] + a, s["L"], s["top"]) - .12, y[k])
        return y

    # ── 계단 ────────────────────────────────────────────────
    @staticmethod
    def cheek(t, L):
        """옆막이 폭: 가운데는 31 cm, 양 끝에서는 길 경계석 폭으로 좁아져 턱 없이 이어져요."""
        return KERB_W + (.31 - KERB_W) * ss(.1, 1., t) * ss(.1, 1., L - t)

    def draw_stairs(self, m, MD, rail=lambda s: False):
        """챌판과 디딤판, 양옆으로 매끈하게 이어지는 화강석 옆막이. 첫 단과 마지막 단이 포장 높이에 딱 맞아요."""
        tr1, tr2, cap = cut_stone(.80), cut_stone(.765), cut_stone(.77); ris, side, nose_c = hexcol("#918d85"), hexcol("#aaa7a0"), cut_stone(.86); V3 = lambda q, h: (float(q[0]), float(h), float(q[1])); post, wood = hexcol("#33363a"), hexcol("#c99a55"); tread = []
        self.i0 = len(m.i); self.lanes = unary_union([p for a, p in zip(self.mats, self.vis) if a["name"] != "계단 어귀"] + [p for p, _, nm in self.near if nm.startswith("찻길")]).buffer(-.03); shapely.prepare(self.lanes)
        for s in self.stairs:
            P, N, hw = s["P"], s["N"], s["hw"]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s["L"] = L; s["T"] = np.c_[N[:, 1], -N[:, 0]]; y0, y1 = self.Y(*P[[0, -1]].T); n = max(2, int(round(abs(y1 - y0) / .16))); rise = (y1 - y0) / n; sg = np.sign(rise)
            sd = np.linspace(0, L[-1], max(12, int(L[-1] / .2))); hd = self.H(np.interp(sd, L, P[:, 0]), np.interp(sd, L, P[:, 1])) + LIFT; lin = y0 + (y1 - y0) * sd / L[-1]; hd = np.clip((hd - y0) * sg, 0, None) * .6 + (lin - y0) * sg * .4; hd *= abs(y1 - y0) / max(hd[-1], 1e-6); hd = np.maximum.accumulate(np.clip(hd, 0, abs(y1 - y0))) + sd * 1e-6
            K = np.r_[0, np.interp((np.arange(1, n - 1) + .5) * abs(rise) if n > 2 else [], hd, sd), L[-1]] if n > 2 else np.array([0, L[-1]]); lo = min(.315, .97 * L[-1] / max(1, n - 1)); K = np.sort(K)
            for _ in range(60):                                                                       # 디딤판이 너무 짧지 않게 고르게 밀어요
                d = np.diff(K); short = np.flatnonzero(d < lo - 1e-4)
                if not len(short): break
                for i in short:
                    e = (lo - d[i]) / 2
                    if 0 < i: K[i] -= e
                    if i + 1 < len(K) - 1: K[i + 1] += e
                K = np.maximum.accumulate(np.clip(K, 0, L[-1]))
            at = lambda t, o: np.array([np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])]) + (lambda v: v / np.hypot(*v))(np.array([np.interp(t, L, N[:, 0]), np.interp(t, L, N[:, 1])])) * o
            ys = [y0 + rise * k for k in range(1, n)]; s["K"], s["ys"], s["y0"], s["y1"] = K, ys, y0, y1; nose = 0.; lean = .075 * sg         # 통돌 계단(사진 036): 코를 내밀지 않아, 올려다볼 때 밑면이 줄로 비치지 않아요
            hx = hw + .05                                                                             # 디딤판과 챌판은 옆막이 속으로 5 cm 들어가, 굽은 계단에서도 옆이 벌어지지 않아요
            for k in range(n - 1):
                a, b = K[k], K[k + 1]; y = ys[k]; cut = np.unique(np.r_[a, L[(L > a + .02) & (L < b - .02)], b]); c0, c1 = (tr1, tr2) if k % 2 else (tr2, tr1)
                for u, v in zip(cut, cut[1:]): q = [at(u, hx), at(v, hx), at(v, -hx), at(u, -hx)]; m.quad(*[V3(p, y) for p in q], c0); q = [at(u, hw), at(v, hw), at(v, -hw), at(u, -hw)]; tread += [(p[0], p[1], y - .02) for p in (*q, (q[0] + q[3]) / 2)]
            for k in range(n):                                                                        # 챌판: 윗단 코 밑으로 살짝 눕혀요
                t = K[k] if k < n - 1 else L[-1]; ya, yb = y0 + rise * k, y0 + rise * (k + 1); a, b = (t, min(t + nose, L[-1])) if rise > 0 else (t, max(t - nose, 0)); ylo, yhi = min(ya, yb), max(ya, yb)
                if k == n - 1 and rise > 0: a, b = L[-1], L[-1]
                if k == 0 and rise < 0: a, b = 0, 0
                a -= lean                                                                             # 챌판 발치를 살짝 앞으로: 걷기 칸 계산이 촘촘한 단을 벽으로 잘못 보지 않아요
                if (k == 0 and rise > 0) or (k == n - 1 and rise < 0): a -= lean * .35 / abs(rise); ylo -= .35                       # 맨 아랫단은 비스듬한 길바닥 밑까지 내려 틈을 없애요
                over = min(a, 0) + max(a - L[-1], 0); e_ = at(0, 0) - at(.1, 0) if over < 0 else at(L[-1], 0) - at(L[-1] - .1, 0); e_ = e_ / max(np.hypot(*e_), 1e-9) * abs(over)
                q = [V3(at(a, hx) + e_, ylo), V3(at(a, -hx) + e_, ylo), V3(at(b, -hx), yhi), V3(at(b, hx), yhi)]; f_ = 1 - .042 / (yhi - ylo); r_, l_ = (tuple(np.array(q[0]) * (1 - f_) + np.array(q[3]) * f_), tuple(np.array(q[1]) * (1 - f_) + np.array(q[2]) * f_))
                for w_, c_ in (([q[0], q[1], l_, r_], ris), ([r_, l_, q[2], q[3]], nose_c)): m.quad(*(w_ if rise > 0 else w_[::-1]), c_)      # 단마다 코 끝에 밝은 띠: 올려다봐도 단이 하나하나 보여요
            g = np.unique(np.r_[0, np.arange(.45, L[-1] - .3, .6), L[-1]]); base = np.interp(g, np.r_[0, K[1:-1], L[-1]] if n > 2 else [0, L[-1]], np.r_[y0, [y0 + rise * (k + (rise > 0)) for k in range(1, n - 1)], y1] if n > 2 else [y0, y1]); tp = base + .2; s["top"] = np.interp(L, g, tp)
            ends = ss(0, .5, g) * ss(0, .5, L[-1] - g); tp = base + .078 + .122 * ends                    # 양 끝은 경계석 높이로 낮아져요
            for k in range(1, n - 1):                                                                 # 디딤판 코가 옆막이 위로 이 빠진 것처럼 나오지 않게, 낮은 곳은 올려요
                e = y0 + rise * (k + (rise > 0)) + .035 - float(np.interp(K[k], g, tp)); j = int(np.clip(np.searchsorted(g, K[k]), 1, len(g) - 1))
                if e > 0: tp[j - 1] += e * (j > 1); tp[j] += e * (j < len(g) - 1)
            s["top"] = np.interp(L, g, tp)
            for sd_ in (-1, 1):
                I, O = [at(t, sd_ * hw) for t in g], [at(t, sd_ * (hw + self.cheek(t, L[-1]))) for t in g]; ks = [0]
                for k in range(1, len(g)):                                                             # 굽이 안쪽에서 옆막이가 되접히지 않게, 뒤로 가는 점은 건너뛰어요
                    f_ = at(g[k], 0) - at(g[ks[-1]], 0); f_ = f_ / max(np.hypot(*f_), 1e-9)
                    if min((O[k] - O[ks[-1]]) @ f_, (I[k] - I[ks[-1]]) @ f_) > .12: ks.append(k)
                    elif k == len(g) - 1: ks[-1] = k if len(ks) > 1 else 0; ks = ks if ks[-1] == k else ks + [k]
                for k, k_n in zip(ks, ks[1:]):
                    a, b, c, d = I[k], I[k_n], O[k_n], O[k]; y_, yy = tp[k], tp[k_n]; w = lambda *q: m.quad(*(q if sd_ < 0 else q[::-1]), side)
                    top_ = [V3(a, y_), V3(b, yy), V3(c, yy), V3(d, y_)]; m.quad(*(top_ if sd_ > 0 else top_[::-1]), cap); w(V3(a, y_), V3(b, yy), V3(b, yy - .75), V3(a, y_ - .75)); w(V3(c, yy), V3(d, y_), V3(d, y_ - .9), V3(c, yy - .9))
                for k in (0, len(g) - 1): m.quad(V3(I[k], tp[k]), V3(O[k], tp[k]), V3(O[k], tp[k] - .8), V3(I[k], tp[k] - .8), side)
                tread += [(p[0], p[1], h - .05) for p, h in zip(O, base)]
                for k, k2, h_ in ((0, 1, y0), (len(g) - 1, -2, y1)):                                   # 옆막이 끝을 받아 주는 네모난 엄지돌: 경계석·옆막이·흙이 만나는 귀퉁이를 깔끔하게 맺어요
                    d = at(g[k2], 0) - at(g[k], 0); d = d / max(np.hypot(*d), 1e-9); yw = math.atan2(d[0], d[1]); q0_ = at(g[k], sd_ * (hw + KERB_W / 2)); e_ = np.array([d[1], -d[0]]); lane_ = self.lanes
                    for bk in (0, .12, .24, .36, .5, .65):                                              # 비스듬히 만나는 길 위로 엄지돌이 튀어나오지 않게, 계단 쪽으로 물려요
                        q = q0_ + d * (bk + .13); sq_ = Polygon([q + e_ * u_ + d * v_ for u_, v_ in ((-.095, -.18), (.095, -.18), (.095, .18), (-.095, .18))])
                        if sq_.intersection(lane_).area < .012: break
                    m.box((q[0], h_ - .75, q[1]), (KERB_W + .016, .75 + KERB_H + .006, .36), side, yaw=yw, top=cap)      # 옆막이와 같은 폭·높이로, 길 위로 5 cm 만 나와요
                if rail(s):                                                                           # 검은 쇠기둥에 노란 나무 손잡이
                    gg = np.linspace(.15, L[-1] - .15, max(2, int(L[-1] / 1.7) + 1)); pr = None
                    for t in gg:
                        q = at(t, sd_ * (hw + .10)); y = float(np.interp(t, g, tp))
                        if pr is not None and np.hypot(q[0] - pr[0], q[1] - pr[2]) < .95 and t < gg[-1] - .01: continue
                        MD.box((q[0], y - .1, q[1]), (.07, 1.08, .07), post); p = np.array([q[0], y, q[1]])
                        if pr is not None: [MD.beam(pr + [0, h, 0], p + [0, h, 0], w_, .05, c) for h, w_, c in ((.93, .09, wood), (.5, .05, post))]
                        pr = p
        print("park stairs", [(s["name"], s["P"][0].round(1).tolist(), s["P"][-1].round(1).tolist(), len(s["ys"]) + 1) for s in self.stairs]); return tread


class HardTops:
    """돌·나무로 만든 윗면만 모아 두고, 흙에 심은 덤불이 그 돌을 뚫고 나오는지 알려 줘요 (기념탑 받침, 화단 턱, 표석).

    흙·잔디(초록)와 자연석(누런 잿빛)은 빼요. 자연석 사이에 핀 꽃은 그대로 두려고요."""
    def __init__(self, meshes, box=(226, 552, -157, 138)):
        Q = []
        for P, I, C in meshes:
            P = np.asarray(P, float); I = np.asarray(I).reshape(-1, 3); q = P[I]; c = np.asarray(C, float)[I].mean(1)[:, :3]; m_ = q.mean(1)
            n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-12; r, g, b = c.T; r = np.maximum(r, 1e-6)
            k = (np.abs(n[:, 1]) / l > .8) & (l > 2e-3) & (m_[:, 0] > box[0]) & (m_[:, 0] < box[1]) & (m_[:, 2] > box[2]) & (m_[:, 2] < box[3])
            k &= ~((g > r * .98) & (b < r * .8)) & ~((b < r * .8) & (g > r * .9)) & ~((r < .4) & (b < r * .7))       # 흙·잔디, 자연석, 화단 흙
            Q.append(q[k])
        q = np.concatenate(Q); self.lo, self.hi = q[:, :, 1].min(1), q[:, :, 1].max(1); self.tree = shapely.STRtree(shapely.polygons(q[:, [0, 1, 2, 0]][..., [0, 2]]))

    def gap(self, x, z, y, far=3., low=.05, high=1.4):
        """(x, z) 흙 높이 y 에서, 흙보다 높은 돌 윗면까지의 가장 가까운 거리 (없으면 far)."""
        p = shapely.Point(x, z); t = self.tree.query(p, predicate="dwithin", distance=far); t = t[(self.hi[t] > y + low) & (self.lo[t] < y + high)]
        return float(shapely.distance(self.tree.geometries[t], p).min()) if len(t) else far
