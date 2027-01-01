"""구역 누들거리: 둥근 무늬 마당에서 신포로 앞 작은 마당까지(제물량로166번길 북서 갈래) — 답동성당 장면. (2027-01-02)
자리: 국토교통부 건물 자료. 앞면·간판·바닥·걸상·가로등: 거리사진 2025년 7월 일곱 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지·술집 이름은 빼고, 음식 사진과 그림은 비슷한 빛깔 무늬로만).
어림한 것: 건물 뒷면과 지붕, 가게 안, 길 높이(거의 평평해요), 3층 위 창 몇 칸, 마당 물건 자리(±50 cm), 화분의 나무."""
from dapdong_w39ws import *
import shapely, shapely.geometry
import dapdong_noodle_geo as G8
from dapdong_noodle_geo import X, dc, RW, D_, N_, STAGE, PLAZA
ZONE = [tuple(q) for q in G8.ZONE]; YE = "#e6b81a"; GONE = []
Y = lambda s: float(np.interp(s, (-6, -2, 10, 30, 60, 80), (-22.16, -22.17, -22.14, -22.08, -22.0, -21.95)))
CTL = [(*X(s, o), Y(s)) for s in np.arange(-6, 84, 6.) for o in (-14, -7, 0, 7, 14, 24)]
def strip(f, g, a, b, n=2.): S = np.r_[np.arange(a, b, n), b]; return Pg([X(s, f(s)) for s in S] + [X(s, g(s)) for s in S[::-1]]).buffer(0)
def build():
    import dapdong_noodle_e as HE, dapdong_noodle_w as HW
    h = Hand("noodle", ZONE, CTL, seed=1423, join="dapdong_noodle"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    A("scrub", [(-373.45, 127.3), (-377.6, 121.7), (-381.9, 125.6), (-383, 127.1), (-382.5, 131.2), (-374.2, 131.2)], col="#7a7a48", lift=.06)
    A("stone", [X(-1.55, 3.75), X(7.6, 3.75), X(7.6, 6.4), X(-.6, 5.1), X(-1.55, 4.9)], col="#45413e", mat="wood", lift=.1)                              # 잭슨빌 앞 까만 널마루
    A("sett", strip(lambda s: dc(s) - RW - .08, lambda s: dc(s) + RW + .08, -6, 76), col="#a3abaf", mat="stucco", lift=.0)
    A("stone", PLAZA, col="#d9d8d3", mat="stucco", lift=.0)
    A("stone", strip(lambda s: dc(s) - RW - .08, lambda s: -9., -6, 84), col="#cbbfae", mat="stucco", lift=.0); A("stone", strip(lambda s: dc(s) + RW + .08, lambda s: 9., -6, 57.5), col="#cdc0ae", mat="stucco", lift=.0)
    A("stone", Z.difference(h.used), col="#d6cbb9", mat="stucco", lift=.0); marks(h); h.bake(); seams(h); HE.houses(h, Y, X); HW.houses(h, Y, X); street(h); square(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.12, c="#e6e5df", **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, trim=False, **k); rg = np.random.default_rng(4)
    for k, b in ((-1, 71.5), (1, 59.2)): LN([X(s, dc(s) + k * RW) for s in np.arange(-5, b, 1.5)] + [X(b, dc(b) + k * RW)], .15, YE, lift=.008)
    LN([X(s, dc(s) + RW) for s in np.arange(69.0, 75.1, 1.5)], .15, YE, lift=.008); [LN([X(s, dc(s) + RW + a) for s in np.arange(59.4, 69.0, 1.2)] + [X(69, dc(69) + RW + a)], w_, c, lift=l_) for a, w_, c, l_ in ((.14, .22, "#8d8f8c", .012), (.3, .05, "#5f6260", .014))]      # 마당과 찻길 사이 돌 줄
    # 파낸 자리를 메운 까만 땜질, 네모 뚜껑, 흰 화살표
    for a, b, c0, c1 in ((56.9, 59.3, -1.35, .95), (62.3, 64.0, -1.5, 1.45)): P_(Pg([X(a, dc(a) + c0), X(b, dc(b) + c0), X(b, dc(b) + c1), X(a, dc(a) + c1)]), "#4a4d50", lift=.012, trim=False)
    for s, o, a, b in ((8.0, 1.25, .34, .3), (30.5, .9, .34, .3), (-1.3, 1.9, .36, .36), (52.5, -.5, .33, .3)): P_(Pg([X(s - a, o - b), X(s + a, o - b), X(s + a, o + b), X(s - a, o + b)]), "#5f666a", lift=.01, trim=False); P_(Pg([X(s - a + .05, o - b + .05), X(s + a - .05, o - b + .05), X(s + a - .05, o + b - .05), X(s - a + .05, o + b - .05)]), "#8f979b", lift=.014, trim=False)
    s = 32.0; LN([X(s - .9, dc(s)), X(s + .5, dc(s))], .13); P_(Pg([X(s + 1.0, dc(s)), X(s + .35, dc(s) - .3), X(s + .35, dc(s) + .3)]), "#e6e5df", trim=False)
    LN([X(-2.95, dc(-2.9) - .1), X(.9, dc(.9) - .1)], .13); s = 67.4; LN([X(s - 2.0, dc(s)), X(s + 1.3, dc(s))], .13); [LN([X(s - .45, dc(s) - .42 * k), X(s + .45, dc(s) + .42 * k)], .12, lift=.02) for k in (-1, 1)]
    # 마당 바닥: 잿빛 글자 무늬 띠로 두른 네모, 안쪽 잿빛 판돌과 까만 점
    a, b, c, d = (np.array(p) for p in PLAZA); q = lambda u, v: tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v); R = lambda u0, u1, v0, v1: Pg([q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)])
    [P_(R(*r), "#9aa0a4", lift=.006, trim=False) for r in ((0, 1, 0, .055), (0, 1, .945, 1), (0, .05, .055, .945), (.95, 1, .055, .945))]
    for k in range(64):
        t = (k + .5) / 64
        for r in ((t - .004, t + .004, .012, .043), (t - .004, t + .004, .957, .988), (.011, .039, t - .0045, t + .0045), (.961, .989, t - .0045, t + .0045)): P_(R(*r) if rg.random() < .7 else R(r[0], (r[0] + r[1]) / 2 + .004, r[2], (r[2] + r[3]) / 2 + .01), "#dfe2e2", lift=.01, trim=False)
    P_(R(.18, .86, .2, .36), "#9a9fa2", lift=.006, trim=False); P_(R(.1, .9, .62, .78), "#a9adaf", lift=.006, trim=False); [P_(Point(*q(.24 + .11 * k, .28)).buffer(.055), "#2f3336", lift=.012, trim=False) for k in range(6)]
def seams(h):
    """돌 사이 줄눈과 빛깔이 조금씩 다른 돌: 가는 네모로 바닥 위에 얹어요(멀리서는 안 그려요)"""
    D = h.W.D; rg = np.random.default_rng(4); J = PL("#7c858a"); K = PL("#a3988a"); YT = PL("#8a7a2c"); hh = lambda p, l: V(p[0], float(h.gy(*p)) + l, p[1])
    def ln(a, b, w, c, l=.006, n=1):
        a, b = np.array(a), np.array(b); t = (b - a) / math.dist(a, b); m = np.array([-t[1], t[0]]) * w / 2
        for k in range(n): p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; D.quad(hh(p + m, l), hh(q + m, l), hh(q - m, l), hh(p - m, l), c)
    def sl(s0, s1, o0, o1, c, l=.004): D.quad(hh(X(s0, o1), l), hh(X(s1, o1), l), hh(X(s1, o0), l), hh(X(s0, o0), l), PL(c))
    # 찻길의 작은 판돌(가로줄 36 cm, 세로줄은 줄마다 어긋나요)
    S = np.arange(-4.6, 75.6, .36)
    for k, s in enumerate(S[:-1]):
        if not h.Z.contains(Point(*X(s, dc(s) - RW))) or not h.Z.contains(Point(*X(s + .36, dc(s) + RW))): continue
        c_ = dc(s) - RW + .1; dark = 56.9 - .36 < s < 59.3 or 62.3 - .36 < s < 64.0; ln(X(s, c_), X(s, c_ + 2 * RW - .2), .018, J, n=2)
        for b in np.arange(.33 * (k % 2) + .12, 3.05, .66):
            dark or ln(X(s, c_ + b), X(s + .36, c_ + b), .016, J); (not dark and rg.random() < .17 and b < 2.45) and sl(s + .012, s + .348, c_ + b + .012, c_ + b + .648, ("#929b9f", "#b1b8bb", "#9aa2a4")[int(rg.random() * 3)])
    for k, b in ((-1, 71.5), (1, 59.2)): [ln(X(s, dc(s) + k * (RW + .08)), X(s, dc(s) + k * (RW + .15)), .03, YT, .012) for s in np.arange(-1.2, b, .3)]
    # 보도의 네모돌
    for i, s in enumerate(np.arange(-1.2, 74, .62)):
        for sg, e in ((-1, 4.0), (1, 3.95)):
            if sg > 0 and s > 57: continue
            a = dc(s) + sg * (RW + .28); w = e - sg * a; n = int(w / .6)
            if n < 1: continue
            ln(X(s, a), X(s, a + sg * w), .016, K, n=2)
            for m in range(n + 1):
                o = a + sg * (.6 * m + .3 * (i % 2)); ln(X(s, o), X(s + .62, o), .014, K)
                if rg.random() < .25 and m < n: sl(s + .012, s + .608, *sorted((o + sg * .012, o + sg * .588)), ("#bdb2a3", "#d9ccb9", "#b9b2a9", "#c6b6a2")[int(rg.random() * 4)])
    a, b, c, d = (np.array(p) for p in PLAZA); q = lambda u, v: tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v)
    [ln(q(.05 + .1 * k, .055), q(.05 + .1 * k, .945), .018, PL("#a9a9a4"), .012, 4) for k in range(1, 9)]; [ln(q(.05, .055 + .111 * k), q(.95, .055 + .111 * k), .018, PL("#a9a9a4"), .012, 4) for k in range(1, 8)]
    for k in np.arange(-3, 26, .9):                                                                        # 마당의 큰 판돌
        for (o, t, n_, L) in (((-405.0, 66.0), (-.82, -.57), (-.57, .82), 22.),):
            o, t, n_ = np.array(o), np.array(t), np.array(n_); g = LineString([tuple(o + n_ * k - t * 4), tuple(o + n_ * k + t * L)]).intersection(SQ).difference(Pg(PLAZA).buffer(.02)).difference(Pg(STAGE)); g2 = LineString([tuple(o + t * k - n_ * 6), tuple(o + t * k + n_ * 14)]).intersection(SQ).difference(Pg(PLAZA).buffer(.02)).difference(Pg(STAGE))
            for g_ in (g, g2): [ln(v.coords[0], v.coords[-1], .018, PL("#b3a896"), .006, max(1, int(v.length / 2))) for v in getattr(g_, "geoms", [g_]) if v.length > .3]
SQ = Pg([X(59.6, 1.1), X(72, .9), (-426.0, 62.0), (-421.4, 58.0), (-412.3, 62.0), (-404.6, 65.6), (-405.5, 68.6), (-409.4, 75.2)]).buffer(0)
def lampN(h, s, o):
    """누들거리 가로등: 흰 세 겹 기둥이 길 위로 굽고(4.6 m), 청록 기둥이 반대쪽으로 굽어요(3.5 m)"""
    D = h.W.D; x, z = X(s, o); g = float(h.gy(x, z)); f = Fr((x, z), N_, -D_ if N_[0] * -D_[1] - N_[1] * -D_[0] > 0 else D_); wt, gr, tq, dk = PL("#e3e6e6"), PL("#b5babb"), PL("#1fa39a"), PL("#2c3032")
    for dz, c in ((-.07, wt), (.0, gr), (.07, wt)):
        P = [(-.05, 0), (-.05, 3.35), (-.12, 3.72), (-.3, 3.98), (-1.25, 4.52)]; [D.beam(f.p(a, g + b, dz), f.p(c_, g + d, dz), .068, .15, c) for (a, b), (c_, d) in zip(P, P[1:])]
    D.beam(f.p(-.95, g + 4.3, 0), f.p(-1.25, g + 4.47, 0), .17, .05, PL("#efe9d2")); D.beam(f.p(-1.17, g + 4.44, 0), f.p(-1.3, g + 4.52, 0), .22, .12, dk)
    P = [(.1, 0), (.1, 2.5), (.15, 2.78), (.3, 2.95)]; [D.beam(f.p(a, g + b, 0), f.p(c_, g + d, 0), .17, .11, tq) for (a, b), (c_, d) in zip(P, P[1:])]; D.beam(f.p(.3, g + 2.95, 0), f.p(.92, g + 3.3, 0), .17, .1, wt); D.beam(f.p(.9, g + 3.2, 0), f.p(1.0, g + 3.34, 0), .2, .14, dk)
    h.W.lamps.append([round(float(v), 2) for v in f.p(-1.1, g + 4.3, 0)]); h.W.fences.append([round(float(x), 2), round(float(z), 2), .2, round(g - .3, 2), round(g + 3, 2)])
def benchN(h, s, o, L=1.5):
    """화강석 구유 꼴 걸상(위가 조금 넓음)에 헌 나무널"""
    W, D = h.W, h.W.D; x, z = X(s, o); g = float(h.gy(x, z)); f = Fr((x, z), D_, N_ if D_[0] * N_[1] - D_[1] * N_[0] > 0 else -N_); m = M("#bdbbb4", "stone"); a, b, c, d = L / 2, .25, L / 2 - .07, .18; H = .4
    lo = [(-c, g - .05, d), (c, g - .05, d), (c, g - .05, -d), (-c, g - .05, -d)]; hi = [(-a, g + H, b), (a, g + H, b), (a, g + H, -b), (-a, g + H, -b)]
    for i in range(4): j = (i + 1) % 4; W.G.quad(f.p(*lo[i]), f.p(*lo[j]), f.p(*hi[j]), f.p(*hi[i]), m)
    W.G.quad(*[f.p(*v) for v in hi], m); f.box(D, -a + .07, a - .07, g + H - .02, g + H + .012, -b + .05, b - .05, PL("#5a544c"), skip="b"); [f.box(D, -a + .08, a - .08, g + H + .01, g + H + .03, -b + .065 + .075 * k, -b + .125 + .075 * k, PL(("#8d867b", "#7d766c", "#968f84")[k % 3]), skip="b") for k in range(5)]
    P4 = [f.uv(*v) for v in ((-a, b), (a, b), (a, -b), (-a, -b))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + .45) for i in range(4)]
def binN(h, s, o, c="#8f9496", lid="#d8622c", H=.95, w=.46):
    f, g = boxu(h, *X(s, o), w, w * .95, H, tuple(D_), c); f.box(h.W.D, -w / 2 - .03, w / 2 + .03, g + H + .02, g + H + .11, -w / 2, w / 2, PL(lid), skip="")
def posy(h, s, o, c, r=.2, hh=.35, s_=.45, k="shrub"): pot_(h, *X(s, o), r=r, c=c, s=s_, hh=hh, k=k)
def street(h):
    W, D = h.W, h.W.D; [lampN(h, *v) for v in ((6.3, 2.62), (23.2, 2.6), (38.5, 2.0), (58.8, 1.75))]
    [benchN(h, s, o) for s, o in ((1.0, -1.5), (5.0, -1.55), (7.4, -1.5), (19.2, -1.48), (27.1, -1.34), (34.5, -1.85), (46.6, -2.75), (53.9, -2.55), (60.2, -3.0), (64.0, -2.95), (67.2, -3.15), (48.5, 1.55), (57.4, 1.58 + .3))]
    nopark(h, *X(30.1, -1.75), .9); nopark(h, *X(46.5, 1.75), .9); cone(h, *X(9.0, -4.0)); cone(h, *X(59.4, -4.0)); cone(h, *X(22.3, 3.1))
    binN(h, 17.9, 3.0, "#8d8f8c"); binN(h, 17.6, -3.5, "#77797c", "#b8433a"); binN(h, 59.9, -3.7, "#9aa0a2"); posy(h, 18.1, -3.3, "#5a5d60", .17, .28, .01); posy(h, 10.2, -3.7, "#8a8f92", .2, .4, .28)
    posy(h, 16.9, -3.55, "#8b9095", .3, .5, .62); posy(h, 15.9, -3.7, "#c9c6bd", .2, .3, .34); posy(h, 26.9, -3.0, "#eceae6", .24, .55, .6); posy(h, 27.5, -3.1, "#2a2c2e", .2, .5, .5); [posy(h, s, -3.75, c, .15, .28, .3) for s, c in ((21.8, "#a8583a"), (22.5, "#e6e4de"), (23.1, "#e6e4de"), (24.0, "#e6e4de"))]
    stool(h, *X(18.9, -3.3), c="#5a3f9a", yaw=.9)
    [W.lines.append([*(round(float(v), 2) for v in X(s, dc(s))), round(math.atan2(D_[1], D_[0]), 3), L_]) for s, L_ in ((12.0, 24.0), (42.0, 28.0))]
def parasol(h, x, z, c, r=1.25, H=2.35):
    """주름진 여덟 모 파라솔(두 겹), 파란 물통 받침"""
    D = h.W.D; g = float(h.gy(x, z)); cone_(D, x, z, g, .28, .2, .22, PL("#2450a8"), n=12); cone_(D, x, z, g, .022, .022, H + .1, PL("#e3e3e0"), n=7); n = 8
    for r0, r1, y0, y1 in ((r, .34, H - .42, H - .04), (.42, .0, H - .05, H + .12)):
        for k in range(n):
            a, b = 6.2832 * k / n + .2, 6.2832 * (k + 1) / n + .2; p = [V(x + r0 * math.cos(a), g + y0, z + r0 * math.sin(a)), V(x + r0 * math.cos(b), g + y0, z + r0 * math.sin(b)), V(x + r1 * math.cos(b), g + y1, z + r1 * math.sin(b)), V(x + r1 * math.cos(a), g + y1, z + r1 * math.sin(a))]; cc = PL(c if k % 2 else c)
            for q in (p, p[::-1]): D.quad(*q, cc)
            r0 > 1 and [D.quad(*q, cc) for w_ in ([p[0], p[1], p[1] - V(0, .12, 0), p[0] - V(0, .12, 0)],) for q in (w_, w_[::-1])]
    h.W.fences.append([round(float(x), 2), round(float(z), 2), .3, round(g - .2, 2), round(g + 1.5, 2)])
def chairB(h, x, z, yaw, c="#1f3f96"):
    """팔걸이 달린 파란 플라스틱 의자"""
    D = h.W.D; g = float(h.gy(x, z)); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); p = PL(c); f.box(D, -.23, .23, g + .4, g + .44, -.22, .24, p, skip=""); [f.box(D, a, a + .07, g + .46, g + .84, -.25, -.22, p, skip="") for a in (-.21, -.095, .025, .14)]; f.box(D, -.23, .23, g + .82, g + .88, -.26, -.21, p, skip=""); [f.box(D, s_ * .25 - .025, s_ * .25 + .025, g + .62, g + .655, -.24, .2, p, skip="") for s_ in (-1, 1)]; [D.beam(f.p(a, g + .62 if b > 0 else g + .42, b), f.p(a * 1.12, g, b * 1.12), .04, .04, p) for a in (-.22, .22) for b in (-.2, .2)]
    h.W.fences.append([round(float(x), 2), round(float(z), 2), .27, round(g - .2, 2), round(g + .9, 2)])
def slabseat(h, x, z, yaw, L=1.15):
    """돌다리 둘에 나무널을 얹은 걸상"""
    D = h.W.D; g = float(h.gy(x, z)); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); [f.box(h.W.G, a - .19, a + .19, g - .05, g + .36, -.22, .22, M("#b5b0a6", "stone"), skip="") for a in (-L / 2 + .24, L / 2 - .24)]; [f.box(D, -L / 2, L / 2, g + .37, g + .43, -.27 + .11 * k, -.175 + .11 * k, PL(("#6a5647", "#5d4a3d")[k % 2]), skip="") for k in range(5)]; P4 = [f.uv(*v) for v in ((-L / 2, .28), (L / 2, .28), (L / 2, -.28), (-L / 2, -.28))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + .5) for i in range(4)]
def cube_(h, x, z, w=.5, hh=.42, yaw=.45, col="#b9b5aa"): g = float(h.gy(x, z)); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); f.box(h.W.G, -w * .62, w * .62, g - .05, g + hh, -w / 2, w / 2, M(col, "stone"), skip=""); P4 = [f.uv(*v) for v in ((-w * .62, w / 2), (w * .62, w / 2), (w * .62, -w / 2), (-w * .62, -w / 2))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + hh + .05) for i in range(4)]
def square(h):
    """신포로 앞 작은 마당: 둥근 나무 무대, 파라솔과 파란 의자, 걸상, 전광판과 흰 가지 기둥, 화분"""
    W, G_, D = h.W, h.W.G, h.W.D; S = [np.array(p) for p in STAGE]; g = float(h.gy(-410.4, 67.4)); top = g + .5; Pz = Pg(STAGE); ccw = Pz.exterior.is_ccw
    for a, b in zip(S, S[1:] + S[:1]):
        n = max(1, int(math.dist(a, b) / .11)); u = (b - a) / math.dist(a, b); m = np.array([u[1], -u[0]]); m = m if not Pz.contains(Point(*((a + b) / 2 + m * .05))) else -m; f = Fr(tuple((a + b) / 2), u, m) if u[0] * m[1] - u[1] * m[0] > 0 else Fr(tuple((a + b) / 2), -u, m); L = math.dist(a, b) / 2
        f.quad(G_, [(-L, g - .1, 0), (L, g - .1, 0), (L, top, 0), (-L, top, 0)], M("#5f4a38", "plain")); [f.box(D, -L + 2 * L * k / n + .008, -L + 2 * L * (k + 1) / n - .008, g - .02, top - .06, .0, .02, PL(("#a8823f", "#8f6c34", "#b58f48")[k % 3]), skip="b") for k in range(n)]; f.box(D, -L - .01, L + .01, top - .06, top + .012, -.06, .035, PL("#4f3c30"), skip=""); fence_(h, tuple(a), tuple(b), g - .3, g + .62)
    t = np.array((.911, .4115)); n_ = np.array((-t[1], t[0])); o = np.array((-410.4, 67.4)); G_.quad(*[V(p[0], top - .02, p[1]) for p in ()]) if False else None
    for k, v in enumerate(np.arange(-5, 5, .145)):                                                        # 무대 널
        q = LineString([tuple(o + n_ * v - t * 6), tuple(o + n_ * v + t * 6)]).buffer(.0655, cap_style=2).intersection(Pz)
        for p in getattr(q, "geoms", [q]):
            if p.is_empty or p.area < .01: continue
            c = np.array(shapely.geometry.polygon.orient(p, -1).exterior.coords)[:-1]; [D.tri(V(c[0][0], top, c[0][1]), V(c[i][0], top, c[i][1]), V(c[i + 1][0], top, c[i + 1][1]), PL(("#6a574c", "#5f4e44", "#75624f", "#665348")[(k * 7) % 4])) for i in range(1, len(c) - 1)]
    for p in (shapely.constrained_delaunay_triangles(Pz).geoms): c = np.array(shapely.geometry.polygon.orient(p, -1).exterior.coords)[:3]; G_.tri(*[V(v[0], top - .012, v[1]) for v in c], M("#4f4038", "plain"))
    [parasol(h, *X(s, o_), c) for s, o_, c in ((58.3, 3.0, "#e07a86"), (58.9, 4.5, "#4f9a8c"), (60.6, 3.9, "#c83a44"), (61.2, 5.3, "#b9bcd9"), (61.6, 2.6, "#4a62b0"))]
    for s, o_, a in ((58.9, 2.3, .6), (59.0, 3.6, 2.6), (59.7, 3.1, 4.0), (59.5, 4.9, 3.6), (58.5, 5.3, 2.2), (60.0, 4.4, .2), (61.2, 3.2, 5.0), (60.4, 2.6, 1.0), (61.9, 4.1, 3.0), (60.3, 5.4, 4.6)): chairB(h, *X(s, o_), a)
    [slabseat(h, x, z, .62) for x, z in ((-421.5, 65.5), (-422.9, 63.9), (-420.0, 64.5), (-421.3, 62.9), (-418.6, 63.3), (-419.9, 61.5))]
    [cube_(h, *p) for p in ((-415.0, 61.5), (-416.4, 60.9), (-414.0, 62.0), (-410.0, 63.65))]; [cube_(h, *X(s, o_), w=.42, hh=.34, yaw=.9) for s, o_ in ((66.6, 1.25), (67.8, 1.2), (69.2, 1.1), (63.0, 1.35))]
    # 잿빛 긴 화분 둘과 큰 쓰레기 가림 상자
    for s, o_ in ((64.6, 1.55), (65.9, 1.6)):
        f, g1 = boxu(h, *X(s, o_), 1.15, .5, .48, tuple(D_), "#a9abaa"); [bush_mark(D, *(lambda p: (p[0], g1 + .72, p[1]))(f.uv(a, 0)), .36, "shrub", .9) for a in (-.3, .28)]
    f, g1 = boxu(h, *X(63.1, 2.5), 1.3, .8, 1.15, tuple(D_), "#5f6265"); f.box(D, -.5, .5, g1 + .2, g1 + .95, .4, .415, PL("#8f9a94"), skip="b"); v = Fr(f.o, -f.t, -f.n); v.box(D, -.5, .5, g1 + .2, g1 + .95, .4, .415, PL("#8f9a94"), skip="b"); [W.sign(z_, 0, g1 + .6, .42, .85, .3, "쓰레기 배출 금지구역", ("#8f9a94", "#b8302a"), bare=True) for z_ in (f, v)]
    # 전광판(세모로 벌린 두 판)과 흰 가지 기둥
    x, z = -422.6, 61.7; g = float(h.gy(x, z)); wt = PL("#e6e8ea")
    for k in range(9): a = 6.2832 * k / 9; G_.beam(V(x + .55 * math.cos(a), g, z + .55 * math.sin(a)), V(x + .16 * math.cos(a + .5), g + 2.3, z + .16 * math.sin(a + .5)), .09, .09, wt)
    f = Fr((x, z), np.array((.56, -.83))); f = Fr((x, z), np.array((-.83, -.56))) ; f.box(G_, -1.15, 1.15, g + 2.1, g + 4.05, -.45, .45, M("#1c1e20", "plain"), skip="")
    for v, c in ((f, "#0f1113"), (Fr(f.o, -f.t, -f.n), "#b9c6d3")): v.box(D, -1.1, 1.1, g + 2.16, g + 3.99, .45, .46, PL(c), skip="b")
    v = Fr(f.o, -f.t, -f.n); [v.box(D, a, b, g + y0, g + y1, .46, .466, PL(c), skip="b") for a, b, y0, y1, c in ((-1.08, 1.08, 2.18, 2.6, "#5a5648"), (-1.08, 1.08, 2.6, 2.85, "#8fa8ba"), (-.5, .5, 3.45, 3.62, "#3a4a5a"))]
    for k, (dx, dz, t1) in enumerate(((1.5, .4, 6.0), (1.9, -.5, 5.5), (-1.3, .6, 6.2), (-1.8, -.3, 5.4), (.5, 1.2, 6.1), (.2, -1.4, 5.8))):
        P = [(0, 2.2), (.12, 4.3), (.35, 5.2), (1.0, t1)]; [G_.beam(V(x + dx * a, g + b, z + dz * a), V(x + dx * c, g + d, z + dz * c), .075, .075, wt) for (a, b), (c, d) in zip(P, P[1:])]
    W.fences.append([x, z, .7, round(g - .3, 2), round(g + 3, 2)]); slabseat(h, -421.3, 61.3, -.95)
