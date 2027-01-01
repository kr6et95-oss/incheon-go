"""구역 우현로35번길 서쪽 끝: 166번길 네거리에서 신포로 앞 작은 마당까지 — 답동성당 장면. (2027-01-02)
자리: 국토교통부 건물 자료. 앞면·간판·바닥: 거리사진 2025년 7월 일곱 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지·주점과 성인게임장 이름은 빼고, 음식 사진과 그림은 비슷한 빛깔 무늬로만).
어림한 것: 건물 뒷면과 지붕, 가게 안, 3층 위 창 몇 칸, 길 높이, 걸상·입간판 자리(±50 cm)."""
from dapdong_noodle import *
import dapdong_noodle as NL
import dapdong_w35w_geo as G9
from dapdong_w35w_geo import X, oS, oN, D_, N_
ZONE = [tuple(q) for q in G9.ZONE]; GONE = []; YE = "#e2b81c"
Y = lambda s: float(np.interp(s, (-2, 3, 20, 45, 60, 80), (-21.24, -21.28, -21.48, -21.8, -21.96, -21.97)))
CTL = [(*X(s, o), Y(s)) for s in np.arange(0, 84, 6.) for o in (-10, -3, 1, 4, 7, 12, 20)]
strip = lambda f, g, a, b, n=1.: (lambda S: Pg([X(s, f(s)) for s in S] + [X(s, g(s)) for s in S[::-1]]).buffer(0))(np.r_[np.arange(a, b, n), b])
def build():
    import dapdong_w35wn as HN, dapdong_w35ws as HS
    h = Hand("w35w", ZONE, CTL, seed=1439, join="dapdong_w35w"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    from dapdong_sinporo_k import pink, PINK, X as XS; ps = Pg([XS(*q) for q in ((19.0, -.3), (19.0, 3.), (30.4, 3.), (31.5, 2.35), (32.3, 1.4), (32.6, .4), (33.1, -.3))]); A("stone", ps, col=PINK, mat="stucco", lift=.0)      # 신포로 쪽 분홍 보도
    A("sett", Pg([XS(*q) for q in ((30.4, 3.), (31.5, 2.35), (32.3, 1.4), (32.6, .4), (33.1, -.4), (34.0, -1.6), (36.0, -2.2), (38.6, -1.9), (38.6, 3.))]), col="#a9adae", mat="stucco", lift=.0)      # 네거리 돌바닥의 끝자락
    A("sett", strip(lambda s: oS(s) - .1, lambda s: oN(s) + .1, -3, 79), col="#b2b6b7", mat="stucco", lift=.0)
    A("stone", strip(lambda s: -6., lambda s: oS(s) - .1, -3, 57.3), col="#bdb9b0", mat="stucco", lift=.0); A("stone", strip(lambda s: oN(s) + .1, lambda s: 15., -3, 79), col="#c9bfae", mat="stucco", lift=.0)
    A("stone", Z.difference(h.used), col="#d2c8b8", mat="stucco", lift=.0); marks(h); h.bake(); seams(h); pink(h, 19.6, 32.4, .1, lambda s: 2.75, lift=.016, seed=7, skip=lambda s, o: not ps.contains(Point(*XS(s, o)))); HN.houses(h, Y, X); HS.houses(h, Y, X); street(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.12, c="#e6e5df", **k: P_(LineString(q).buffer(wd / 2, cap_style=2, join_style=2), c, trim=False, **k); S = lambda a, b: np.r_[np.arange(a, b, 1.5), b]
    LN([X(s, oS(s)) for s in S(3.2, 76)], .24, YE, lift=.008); LN([X(s, oN(s)) for s in S(3.4, 54.3)] + [X(56.4, oN(56.4))] + [X(s, oN(s)) for s in S(57.5, 76.0)] + [(-419.68, 53.52), (-420.47, 52.27), (-421.28, 51.47), (-421.67, 50.33), (-421.61, 49.1)], .24, YE, lift=.008)
    for s, o, a, b in ((29.5, 4.3, .5, .3), (44.0, 7.0, .55, .5), (64.6, 5.3, .5, .24), (20.5, 4.6, .32, .3)): P_(Pg([X(s - a, o - b), X(s + a, o - b), X(s + a, o + b), X(s - a, o + b)]), "#8a6f5a", lift=.01, trim=False); P_(Pg([X(s - a + .05, o - b + .05), X(s + a - .05, o - b + .05), X(s + a - .05, o + b - .05), X(s - a + .05, o + b - .05)]), "#a5a9a8", lift=.014, trim=False)
    for s, o, r in ((31.5, 1.5, .33), (41.8, 6.2, .36), (12.0, 3.4, .33)): P_(Point(*X(s, o)).buffer(r, 10), "#4f5356", lift=.012, trim=False); P_(Point(*X(s, o)).buffer(r - .06, 10), "#83888a", lift=.016, trim=False)
def seams(h):
    """돌 사이 줄눈과 섞인 빛깔(멀리서는 안 그려요)"""
    D = h.W.D; rg = np.random.default_rng(14); J, K = PL("#8f9698"), PL("#9a948a"); hh = lambda p, l: V(p[0], float(h.gy(*p)) + l, p[1]); YT = PL("#8f7a24")
    def ln(a, b, w, c, l=.012, n=1):
        a, b = np.array(a), np.array(b); t = (b - a) / math.dist(a, b); m = np.array([-t[1], t[0]]) * w / 2
        for k in range(n): p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; D.quad(hh(p + m, l), hh(q + m, l), hh(q - m, l), hh(p - m, l), c)
    def sl(s0, s1, o0, o1, c, l=.009): D.quad(hh(X(s0, o1), l), hh(X(s1, o1), l), hh(X(s1, o0), l), hh(X(s0, o0), l), PL(c))
    for k, s in enumerate(np.arange(3.4, 77, .72)):
        a, b = oS(s) + .16, oN(s) - .16; ln(X(s, a), X(s, b), .016, J, n=2); n = int((b - a) / 1.05)
        for m in range(1, n + 1): o = a + (b - a) * (m - (.5 if k % 2 else 0)) / (n + .0001); ln(X(s, o), X(s + .72, o), .014, J)
        rg.random() < .25 and (lambda o: sl(s + .01, s + .71, o, o + .9, ("#a8acad", "#babdbd")[int(rg.random() * 2)]))(a + .1 + rg.random() * (b - a - 1.1))
    for f, sg, a_, b_ in ((oS, -1, 3.4, 57), (oN, 1, 3.6, 76)): [ln(X(s, f(s) + sg * .05), X(s, f(s) + sg * .14), .03, YT, .016) for s in np.arange(a_, b_, .3)]
    for i, s in enumerate(np.arange(3.5, 77, .62)):
        for sg, f, e in ((-1, oS, .15), (1, oN, 8.1)):
            if sg < 0 and s > 57: continue
            a = f(s) + sg * .14; w = sg * (e - a); n = int(w / .32)
            if n < 1: continue
            ln(X(s, a), X(s, a + sg * w), .014, K, n=1 if w < 1.6 else 2)
            for m in range(0, n + 1, 1):
                o = a + sg * .32 * m + sg * (.16 if i % 2 else 0); m % 2 == 0 and ln(X(s, o), X(s + .62, o), .012, K)
                if rg.random() < .34 and m < n - 1 and m % 2 == 0: sl(s + .01, s + .61, *sorted((o + sg * .01, o + sg * .63)), (("#8f9292", "#a5a49c", "#c9c2b4", "#b5b0a5") if sg < 0 else ("#a09a90", "#d3c6b2", "#bdb3a4", "#8f9090"))[int(rg.random() * 4)])
def stonestool(h, s, o, H=.46):
    """잘린 원뿔 꼴 돌 걸상(밤빛 윗널)"""
    x, z = X(s, o); g = float(h.gy(x, z)); cone_(h.W.G, x, z, g - .05, .29, .2, H, M("#bdb7ab", "stone"), n=14); cone_(h.W.D, x, z, g + H - .05, .22, .22, .05, PL("#5a4438"), n=14); h.W.fences.append([round(float(x), 2), round(float(z), 2), .3, round(g - .2, 2), round(g + .8, 2)])
def aframe(h, s, o, yaw, bg, fg, rows=(), w=.5, H=1.15, txt=None):
    """A 꼴 입간판(앞뒤 두 면)"""
    D = h.W.D; x, z = X(s, o); g = float(h.gy(x, z)); t = np.array([math.cos(yaw), math.sin(yaw)]); f = Fr((x, z), t)
    for v in (f, Fr(f.o, -f.t, -f.n)):
        q = [v.p(-w / 2, g, .3), v.p(w / 2, g, .3), v.p(w / 2, g + H, .03), v.p(-w / 2, g + H, .03)]; [D.quad(*u, PL(bg)) for u in (q, q[::-1])]
        for k, (y0, y1, c) in enumerate(rows): P_ = lambda a, y_: v.p(a * w, g + y_ * H, .3 - .27 * y_ + .012); D.quad(P_(-.42, y0), P_(.42, y0), P_(.42, y1), P_(-.42, y1), PL(c))
        txt and h.W.sign(Fr(v.uv(0, .12), v.t, v.n), 0, g + H * .84, .0, w * .8, .16, txt, (bg, fg), bare=True)
    P4 = [f.uv(*v) for v in ((-w / 2, .3), (w / 2, .3), (w / 2, -.3), (-w / 2, -.3))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + H) for i in range(4)]
def standee(h, s, o, yaw, bg, txt, fg, dots, H=1.75, w=.62, sub=None):
    """세워 둔 천 알림판(쇠틀, 까만 받침)"""
    D = h.W.D; x, z = X(s, o); g = float(h.gy(x, z)); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); f.box(D, -w / 2 - .05, w / 2 + .05, g, g + .12, -.2, .2, PL("#1f2124"), skip="")
    for v in (f, Fr(f.o, -f.t, -f.n)): v.box(D, -w / 2, w / 2, g + .12, g + H, .0, .014, PL(bg), skip=""); h.W.sign(v, 0, g + H - .28, .02, w * .9, .26, txt, (bg, fg), bare=True); sub and h.W.sign(v, 0, g + .3, .02, w * .8, .14, sub, (bg, fg), bare=True); [v.box(D, (-.26 if k % 2 == 0 else .02) * w / .62, (-.02 if k % 2 == 0 else .26) * w / .62, g + H - .8 - .33 * (k // 2), g + H - .5 - .33 * (k // 2), .016, .02, PL(c), skip="b") for k, c in enumerate(dots)]
    fence_(h, f.uv(-w / 2, 0), f.uv(w / 2, 0), g - .3, g + H)
def bench_(h, s, o, L=1.45): old = (NL.X, NL.D_, NL.N_); NL.X, NL.D_, NL.N_ = X, D_, N_; NL.benchN(h, s, o, L); NL.X, NL.D_, NL.N_ = old
def street(h):
    W, D = h.W, h.W.D; from dapdong_w35 import lamp35; u = tuple(-N_)
    for s, plate in ((13.4, 0), (31.0, 1), (53.6, 0)): x, z = X(s, oS(s) - .5); lamp35(h, x, plate, z=z, u=u, flag=False, box=tuple(D_ * .17))
    x, z = X(53.6, oS(53.6) - .5); g = float(h.gy(x, z)); f = Fr((x - D_[0] * .14, z - D_[1] * .14), N_, -D_); f = f if f.t[0] * f.n[1] - f.t[1] * f.n[0] > 0 else Fr(f.o, -f.t, f.n); disc(D, f, 0, g + 2.35, .31, .0, PL("#c8252c"), 22); disc(D, f, 0, g + 2.35, .24, .008, PL("#eef0f0"), 22); W.sign(f, 0, g + 2.35, .014, .3, .27, "30", ("#eef0f0", "#1f2124"), bare=True)
    x, z = X(31.0, oS(31) - .5); g = float(h.gy(x, z)); f = Fr((x - D_[0] * .14, z - D_[1] * .14), N_, -D_); f = f if f.t[0] * f.n[1] - f.t[1] * f.n[0] > 0 else Fr(f.o, -f.t, f.n); f.box(D, -.24, .24, g + 2.35, g + 2.85, .0, .015, PL("#2456b0"), skip=""); f.box(D, -.035, .035, g + 2.43, g + 2.66, .016, .02, PL("#eef0f2"), skip="b"); D.tri(f.p(-.11, g + 2.64, .02), f.p(.11, g + 2.64, .02), f.p(0, g + 2.79, .02), PL("#eef0f2")); W.sign(f, 0, g + 2.24, .01, .44, .1, "일방통행", ("#2456b0", "#eef0f2"), bare=False) if False else None
    [stonestool(h, s, o) for s, o in ((14.6, 5.85), (21.6, 5.9), (23.2, 1.45), (44.2, 1.5), (47.0, 5.85), (52.2, 1.55), (56.6, 1.95))]; [bench_(h, s, o) for s, o in ((9.0, 5.75), (17.6, 5.8), (25.2, 5.8), (21.4, 1.55), (33.0, 1.5), (40.6, 5.75), (44.6, 5.75), (46.9, 1.45), (52.0, 5.75), (37.6, 1.5))]
    aframe(h, 24.4, 6.4, .9, "#2aa58c", "#eceae6", ((.1, .92, "#2fb097"),)); aframe(h, 28.6, 7.2, .35, "#e6b81c", "#26282a", ((.2, .9, "#eceae4"),)); aframe(h, 13.2, 6.7, .7, "#3f9a6a", "#eceae6", ((.08, .2, "#c8283a"), (.3, .5, "#e6d9a0"), (.55, .72, "#eceae4")), txt=None); aframe(h, 11.2, 6.9, .9, "#d9d3c4", "#4a4036", ((.12, .85, "#c9c1ae"),)); aframe(h, 34.6, 7.2, 1.1, "#dfe0dc", "#26282a", ((.1, .9, "#2f3a34"),))
    standee(h, 38.4, 6.55, 1.95, "#2f2826", "남성헤어", "#eceae4", ("#8a6a58", "#a5816c", "#6a4f42", "#8f705e"), sub="원더 M"); standee(h, 31.4, 6.3, 1.9, "#26211f", "냉면+수육", "#e9d9b0", ("#a8502e", "#c98a4a", "#8a3a2a", "#d9a86a", "#b8683a", "#9a4a30"))
    [stool(h, *X(s, o), c="#d9587e", yaw=a) for s, o, a in ((41.2, 7.45, .5), (41.9, 7.5, .3))]; [chair2(h, *X(s, o), a, c) for s, o, a, c in ((8.3, 6.9, .6, "#2f86d0"), (9.4, 7.3, .2, "#5a4034"), (14.2, 7.0, .9, "#6a5244"))]; nopark(h, *X(3.8, 1.2), .6)
    # 덮개 씌운 오토바이, 세모뿔, 까만 둥근 통
    x, z = X(46.0, 6.9); g = float(h.gy(x, z)); f = Fr((x, z), D_); bk = PL("#1c1d20"); pr = [(-1.0, .0, .25), (-.9, .55, .32), (-.35, .78, .34), (.2, 1.12, .3), (.55, 1.05, .25), (.95, .5, .3), (1.0, .0, .25)]
    for (a, b, w0), (c, d, w1) in zip(pr, pr[1:]):
        for k in (-1, 1): v = [f.p(a, g, k * (w0 + .05)), f.p(c, g, k * (w1 + .05)), f.p(c, g + d, k * w1 * .6), f.p(a, g + b, k * w0 * .6)]; [D.quad(*u_, bk) for u_ in (v, v[::-1])]
        v = [f.p(a, g + b, w0 * .6), f.p(c, g + d, w1 * .6), f.p(c, g + d, -w1 * .6), f.p(a, g + b, -w0 * .6)]; [D.quad(*u_, PL("#26282c")) for u_ in (v, v[::-1])]
    P4 = [f.uv(*v) for v in ((-1, .3), (1, .3), (1, -.3), (-1, -.3))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + 1.1) for i in range(4)]; cone(h, *X(45.2, 6.3))
    x, z = X(59.6, 2.5); g = float(h.gy(x, z)); cone_(D, x, z, g, .48, .5, .34, PL("#1f2124"), n=18); cone_(D, x, z, g + .34, .5, .3, .06, PL("#2a2c2f"), n=18); W.fences.append([round(float(x), 2), round(float(z), 2), .5, round(g - .2, 2), round(g + .7, 2)])
    from dapdong_w35b import bike; bike(h, *X(6.6, 6.7), 2.7)
    [W.lines.append([*(round(float(v), 2) for v in X(s, 3.7 if s < 55 else 5.2)), round(math.atan2(D_[1], D_[0]), 3), L_]) for s, L_ in ((20.0, 30.0), (46.0, 28.0))]
def chair2(h, x, z, yaw, c):
    D = h.W.D; g = float(h.gy(x, z)); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); p = PL(c); f.box(D, -.24, .24, g + .4, g + .45, -.23, .23, p, skip=""); f.box(D, -.24, .24, g + .5, g + .92, -.27, -.22, p, skip=""); [D.beam(f.p(a, g, b), f.p(a, g + (.62 if b > 0 else .5), b * .95), .045, .045, p) for a in (-.24, .24) for b in (-.22, .22)]; [D.beam(f.p(a, g + .62, -.24), f.p(a, g + .62, .24), .05, .04, p) for a in (-.25, .25)]; h.W.fences.append([round(float(x), 2), round(float(z), 2), .28, round(g - .2, 2), round(g + .9, 2)])
