"""월미도 남쪽의 건물·문·담·무대 (wolmi_park 이 불러 써요)"""
from wolmi_park import *
def fp(v, pts, z, c, D=None):
    """앞면에 붙인 다각형 그림(m, 높이는 바닥에서)"""
    D = D or v.h.W.D; p = Pg(pts).buffer(0)
    for g in getattr(p, "geoms", [p]):
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            q = np.array(shapely.geometry.polygon.orient(t, 1).exterior.coords)[:3]; D.tri(*[v.f.p(v.X(100 * a), v.y0 + b, z) for a, b in q], PL(c))
def fl(v, pts, w, z, c): g = LineString(pts).buffer(w / 2, cap_style=2, join_style=2); [fp(v, list(q.exterior.coords), z, c) for q in getattr(g, "geoms", [g])] if not any(len(q.interiors) for q in getattr(g, "geoms", [g])) else [v.h.W.D.beam(v.f.p(v.X(100 * a[0]), v.y0 + a[1], z), v.f.p(v.X(100 * b[0]), v.y0 + b[1], z), w, .02, PL(c)) for a, b in zip(pts, pts[1:])]
def roofrail(h, P, y, c="#4fb6d3", H=1.05):
    D = h.W.D
    for a, b in zip(P, P[1:]):
        a, b = np.array(a), np.array(b); L = math.dist(a, b); n = max(1, round(L / 1.9)); [D.beam(V(a[0], y + yy, a[1]), V(b[0], y + yy, b[1]), .05, .05, PL(c)) for yy in (.35, .7, H)]; [D.beam(V(*(lambda q: (q[0], y, q[1]))(a + (b - a) * k / n)), V(*(lambda q: (q[0], y + H, q[1]))(a + (b - a) * k / n)), .05, .05, PL(c)) for k in range(n + 1)]
class Tall(Fr):
    """앞면 그림을 세로로 고르게 늘여요(바닥 y0 에서 k 배)"""
    def __init__(s, f, y0, k): super().__init__(f.o, f.t, f.n); s.y0, s.k, s.base = y0, k, f; s.__dict__.update({a: b for a, b in f.__dict__.items() if a not in s.__dict__})
    def p(s, x, y, z): return super().p(x, s.y0 + (y - s.y0) * s.k, z)
def flat_(fn, k):
    """유리는 늘이지 않은 틀에 늘인 높이로 끼워요(유리 판은 높이를 바로 받아서)"""
    def g(q, a, b, lo, hi, *r, **kw):
        f = q.f; q.f = f.base
        try: return fn(q, a, b, lo * k, hi * k, *r, **kw)
        finally: q.f = f
    return g
def main_(h):
    """월미테마파크 본 건물(2층): 문화로 쪽 66 m — 북쪽은 분홍 띠를 두른 2층 유리, 가운데부터 남쪽은 물결 모양 큰 그림 간판, 1층은 가게 줄"""
    M0 = GW.MAIN; y = Y0; H = GW.HM; p = [M0[0], M0[6], M0[5], M0[4], M0[3], M0[2], M0[1]]; md = lambda i, j: tuple((np.array(M0[i]) + M0[j]) / 2); o, _ = up(h, p, H, ("#dfe3e0", "stucco"), [md(0, 6), md(6, 5), md(5, 4), md(4, 3), md(2, 1), md(0, 1)], y=y, side=("#cfd6d4", "stucco"), par=.3, roof="#dde8e3", capcol="#5fc0da"); (w, s, e1, s2, e2, n) = o; D = h.W.D; [(face(v), v.fe(.0, v.L, .12)) for v in o]; L = w.L; roofrail(h, [M0[1], M0[0], M0[6], M0[5], M0[4]], y + H + .3)
    KY = H / 6.6; win, pane = flat_(globals()['win'], KY), flat_(globals()['pane'], KY)
    for v in o: v.f = Tall(v.f, y, KY); v.gl = (lambda a, b, lo, hi, *r, v=v, **k: flat_(type(v).gl, KY)(v, a, b, lo, hi, *r, **k))                                                                  # 앞면은 6.6 m 로 그린 것을 잰 높이로 늘여요
    dk = "#1f2226"; pk = "#e79ac0"; rg = np.random.default_rng(3)
    # 북쪽 22 m: 분홍 띠와 유리
    w.b(.0, 22., 5.75, 6.95, .0, .3, pk, skip=""); w.b(.0, 22., 3.45, 5.7, .0, .06, "#3a4146", skip="b"); [pane(w, .1 + 1.82 * k, 1.84 + 1.82 * k, 3.55, 5.62, 1, ("#4f6a72", "#5f7a80", "#46606a")[k % 3], .065, "#26292c") for k in range(12)]; w.b(.0, 15.2, 2.75, 3.45, .0, .28, dk, skip=""); w.b(.0, 22., .0, 2.75, .0, .02, "#2a2c2e", skip="b")
    for k in range(7): a = .15 + 2.15 * k; w.b(a, a + .95, .05, 2.65, .05, .09, ("#8fc9bd", "#a9d6cb")[k % 2], skip="b"); [w.b(a + .05 + .15 * j, a + .11 + .15 * j, .1, 2.6, .09, .1, "#dfeae6", skip="b") for j in range(6)]; w.gl(a + 1.0, a + 2.1, .1, 2.6, back="#3a3c3a", n=1, z=.05, sash="silver")
    w.b(15.3, 21.9, 2.55, 3.7, .0, .5, "#e5661f", skip=""); T = np.linspace(0, math.pi, 13); fp(w, [(18.6 + 3.2 * math.cos(t), 3.0 + 1.15 * math.sin(t)) for t in T], .52, "#e5661f"); h.W.sign(w.f, w.X(1860), y + 3.2, .54, 4.6, .9, "WELCOME", ("#e5661f", "#f4d83a"), bare=True); w.b(15.3, 15.75, .0, 2.6, .0, .5, "#e5661f", skip=""); w.b(21.45, 21.9, .0, 2.6, .0, .5, "#e5661f", skip=""); w.gl(15.85, 21.35, .08, 2.45, back="#4a4440", n=4, z=.05)
    # 물결 그림 간판 22.4~63
    a0, a1 = 22.4, 63.2; top_ = lambda a: 7.9 + 1.35 * math.exp(-((a - 24.8) / 1.7) ** 2) + .55 * math.sin((a - 22) * .52) + .9 * math.exp(-((a - 42) / 6.5) ** 2) + .5 * math.sin(a * .19); S = np.linspace(a0, a1, 64); bot = lambda a: 3.55 + .22 * math.sin(a * 1.15)
    w.b(a0, a1, 3.7, 6.9, .0, .22, "#4fa9d9", skip="b"); fp(w, [(a, bot(a)) for a in S] + [(a, top_(a)) for a in S[::-1]], .3, "#57b4e2"); [D.quad(w.f.p(w.X(100 * p0), y + top_(p0), .3), w.f.p(w.X(100 * p1), y + top_(p1), .3), w.f.p(w.X(100 * p1), y + top_(p1), .05), w.f.p(w.X(100 * p0), y + top_(p0), .05), PL("#dfeef4")) for p0, p1 in zip(S, S[1:])]
    for i, (c, m_, am, ph, k_) in enumerate((("#2f7fc4", 1.9, .42, .0, .62), ("#8fd3ee", 1.15, .36, 1.3, .8), ("#1f5fae", .62, .3, 2.2, .95))): fp(w, [(a, bot(a) + .02) for a in S] + [(a, bot(a) + m_ + am * math.sin(a * k_ + ph)) for a in S[::-1]], .31 + .008 * i, c)
    for i in range(9): c_ = (25.5 + 4.6 * i + 1.2 * math.sin(i * 3.), 6.7 + .5 * math.sin(i * 2.1)); q = [(c_[0] + (.28 + .05 * k) * math.cos(.55 * k), c_[1] + (.28 + .05 * k) * .8 * math.sin(.55 * k)) for k in range(14)]; fl(w, q, .1, .336, ("#eef4f6", "#c83a3a", "#f0e3a0")[i % 3])
    for c0, c1, yy, r in ((27.5, 34.2, 6.2, 1.1), (49.2, 57.5, 6.3, 1.2)):                                          # 노란 놀이 철길
        q = [(c0 + (c1 - c0) * u, yy - .9 * math.cos(6.2832 * u) * r * .8) for u in np.linspace(0, 1, 22)]; [fl(w, [(a, b + d_) for a, b in q], .11, .342, "#f0c62a") for d_ in (-.16, .16)]; [fl(w, [(a, b - .2), (a, b + .2)], .07, .346, "#e0a81c") for a, b in q[::2]]
    [(disc(D, w.f, w.X(100 * a), y + b, r, .35, PL(c), 18), disc(D, w.f, w.X(100 * (a - r * .3)), y + b + r * .3, r * .28, .355, PL("#eef6f4"), 10)) for a, b, r, c in ((36.1, 7.6, .32, "#8fd6a8"), (47.4, 7.1, .42, "#e59ac4"), (58.9, 5.2, .36, "#8fd0d6"), (30.9, 7.3, .26, "#f0d86a"))]
    fp(w, [(34.6 + 11.6 * u, 6.35 + 1.0 * math.sin(math.pi * u) + .0) for u in np.linspace(0, 1, 16)] + [(46.2 - 11.6 * u, 7.95 + 1.0 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 16)], .36, "#8a1f2a"); tt = "WOLMI THEME PARK"; n_ = len(tt)
    for k, ch in enumerate(tt):                                                                                  # 활처럼 휜 글자
        if ch == " ": continue
        u = .045 + .91 * (k + .5) / n_; a = 34.6 + 11.6 * u; b = 7.15 + 1.0 * math.sin(math.pi * u); h.W.sign(w.f, w.X(100 * a), y + b, .385, 1.06, 1.42, ch, ("#8a1f2a", "#f4dfae"), bare=True)
    h.W.sign(w.f, w.X(4040), y + 6.35, .375, 6.6, 1.15, "월미 테마파크", ("#57b4e2", "#f2e6c2"), bare=True)
    # 1층 가게 줄
    w.b(22., L, .0, 3.5, .0, .02, "#2a2c2e", skip="b"); [w.b(a - .16, a + .16, .0, 3.5, .0, .32, "#c9ccca", skip="b") for a in (22.2, 27., 34.7, 42.3, 49.8, 57.6, L - .2)]
    def shop(a, b, sign, bg, fg, aw=None, back="#3a3836", n=4, tw=3.2, th=.5): w.b(a + .15, b - .15, 2.72, 3.45, .05, .34, bg, skip=""); sign and h.W.sign(w.f, w.X(50 * (a + b)), y + 3.08, .355, tw * 1.2, th * 1.5, sign, (bg, fg), bare=True); aw and w.aw(a + .1, b - .1, 2.3, 2.7, 1.5, aw, fall=.14); w.gl(a + .2, b - .2, .1, 2.6, back=back, n=n, z=.05, sash="silver")
    shop(22.2, 27., None, "#3a6a9a", "#eceef0", "#26406a"); shop(27., 34.7, "LOTTERIA", "#26282c", "#e6e8ea", "#1f3f7a", n=5); w.b(27.3, 28.9, .3, 2.2, .12, .2, "#c82430", skip="b"); shop(34.7, 42.3, "STEFF HOTDOG", "#2a2c30", "#d8402f", "#26303f", n=5, tw=4.2); shop(49.8, 57.6, "이마트24", "#3a3a3c", "#f0c02a", None, "#8f8d80", 5); shop(57.6, L, None, "#4f9a92", "#eceef0", "#3a7a8a")
    for k in range(17): w.b(42.6 + .41 * k, 42.6 + .41 * (k + 1), .1, 3.45, .05, .12, ("#2f8fc8", "#e0c42a", "#c83a8a", "#5fb04a", "#e0682a", "#7a4aa8", "#2fb0a8")[k % 7], skip="b"); k % 2 == 0 and disc(D, w.f, w.X(100 * (42.8 + .41 * k)), y + 1.1 + .28 * (k % 5), .13, .125, PL("#eceef0"), 10)
    for a, c in ((29.6, "#a8283a"), (32.9, "#a8283a"), (37.4, "#3a3f46"), (40.4, "#a8283a"), (60.4, "#2f6fa8")): x, z = w.uv(a, 2.6); g = float(h.gy(x, z)); cone_(D, x, z, g, .035, .035, 2.1, PL("#c9ccce"), n=8); cone_(D, x, z, g + 2.1, 1.25, .05, .5, PL(c), n=8); cone_(D, x, z, g + .7, .42, .42, .04, PL("#e6e7e4"), n=14); h.W.fences.append([round(float(x), 2), round(float(z), 2), .45, round(g - .3, 2), round(g + 1, 2)])
    # 마당 쪽 면들: 하늘빛·노랑 판과 넓은 문
    for v, k0 in ((s, 0), (e1, 1), (s2, 2), (e2, 3), (n, 4)):
        L_ = v.L; v.b(.0, L_, 3.1, 3.5, .0, .3, "#5fb9cf", skip=""); v.b(.0, L_, 6.2, 6.65, .0, .12, "#5fc0da", skip=""); m = max(1, int(L_ / 4.2)); W_ = L_ / m
        for k in range(m): a = W_ * k; c = ("#e9d9a0", "#a9d9dc", "#e6b8c8", "#c9dfb0", "#dfe3e0")[(k + k0) % 5]; v.b(a + .1, a + W_ - .1, 3.6, 6.1, .0, .06, c, skip="b"); win(v, a + W_ * .28, a + W_ * .72, 4.2, 5.5, 2, "#e9ecea", "#4f8f98", sash="white"); v.b(a + .1, a + W_ - .1, .0, 3.05, .0, .02, "#3a3d40", skip="b"); v.gl(a + .2, a + W_ - .2, .12, 2.5, back=("#5a5048", "#4a5a5a", "#6a5f50")[k % 3], n=3, z=.05); v.b(a + .1, a + W_ - .1, 2.55, 3.05, .05, .2, ("#c8383a", "#2f7ab8", "#e0a82a", "#3f9a5a")[(k + k0) % 4], skip="")
    # 지붕: 대관람차 타는 데크(청록)와 파란 천막, 비치는 승강기 탑
    yr = y + H + .03; G_ = h.W.G; dq = [GB(*q) for q in ((697, 172), (770, 165), (828, 180), (842, 210), (815, 250), (812, 380), (800, 402), (770, 398), (762, 260), (752, 220), (700, 218))]; [G_.tri(*[V(v[0], yr, v[1]) for v in np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]], M("#4fb6b8", "stucco")) for t in shapely.constrained_delaunay_triangles(Pg(dq).buffer(0)).geoms]
    bx = lambda px0, py0, px1, py1, y0, y1, c, m="plain": (lambda a, b: Fr(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), np.array((1., 0.)), np.array((0., 1.))).box(G_, -(b[0] - a[0]) / 2, (b[0] - a[0]) / 2, y0, y1, -(b[1] - a[1]) / 2, (b[1] - a[1]) / 2, M(c, m), skip=""))(GB(px0, py0), GB(px1, py1)); bx(752, 256, 776, 306, yr, yr + 2.5, "#2a4fa0"); bx(780, 292, 795, 312, yr, yr + 2.2, "#dfe6e6")
    lift_(h)
def lift_(h):
    """대관람차로 오르는 승강기 탑: 남쪽은 연두·노랑 판, 나머지는 청록 틀과 어두운 유리, 꼭대기는 빨간 띠 (월미로 거리사진)"""
    G_, D = h.W.G, h.W.D; y = Y0; x, z = GW.top(932, 372, 8.6); f = Fr((x, z), np.array((1., 0.)), np.array((0., 1.))); w = 1.8; H = 14.2; tq, gl_, rd = M("#2f9fb4", "plain"), M("#2c3a44", "plain"), "#d8352c"
    f.box(G_, -w, w, y, y + H, -w, w, gl_, skip=""); [f.box(G_, a - .16, a + .16, y, y + H, b - .16, b + .16, tq, skip="") for a in (-w, w) for b in (-w, w)]
    for yy in (0., 4.2, 8.4, 11.2): [f.box(D, *q, PL("#2f9fb4"), skip="") for q in ((-w, w, y + yy, y + yy + .4, w - .02, w + .1), (-w, w, y + yy, y + yy + .4, -w - .1, -w + .02), (w - .02, w + .1, y + yy, y + yy + .4, -w, w), (-w - .1, -w + .02, y + yy, y + yy + .4, -w, w))]
    [f.box(D, -w + .16, w - .16, y + .4 + 1.35 * k, y + .4 + 1.35 * k + 1.3, w, w + .05, PL(("#8fd63a", "#a8dc3e")[k % 2] if k > 0 else "#f0d23a"), skip="b") for k in range(9)]; [f.box(D, a - .03, a + .03, y + 8.8, y + 13., b0, b1, PL("#9fb4bc"), skip="") for a in (-.6, .6) for b0, b1 in ((-w - .05, -w),)]; [f.box(D, b0, b1, y + 8.8, y + 13., a - .03, a + .03, PL("#9fb4bc"), skip="") for a in (-.6, .6) for b0, b1 in ((w, w + .05), (-w - .05, -w))]
    f.box(D, -w - .2, w + .2, y + H - 1.15, y + H + .1, -w - .2, w + .2, PL(rd), skip=""); f.box(D, -w - .3, w + .3, y + H + .1, y + H + .25, -w - .3, w + .3, PL("#b82a24"), skip=""); P4 = [f.uv(*v) for v in ((-w, w), (w, w), (w, -w), (-w, -w))]; [fence_(h, P4[i], P4[(i + 1) % 4], y - .5, y + 3) for i in range(4)]
def gate(h):
    """남쪽 어귀의 문: 흰 둥근 기둥 둘과 하늘빛 세모 머리 (인형 장식은 그리지 않아요)"""
    a, b = np.array(GB(717, 501)), np.array(GB(744, 572)); L = math.dist(a, b); t = (b - a) / L; n = np.array((-t[1], t[0])); n = n if n[0] < 0 else -n; c = (a + b) / 2; f = Fr(tuple(c), t, n) if t[0] * n[1] - t[1] * n[0] > 0 else Fr(tuple(c), -t, n); W, G_, D = h.W, h.W.G, h.W.D; g = Y0; wh, sk = M("#eceff0", "plain"), "#6fc4e4"; X0 = L / 2 - .6
    for s_ in (-1, 1): x, z = f.uv(s_ * X0, 0); cone_(G_, x, z, g, .62, .62, .3, wh, n=20); cone_(G_, x, z, g + .3, .46, .42, 3.7, wh, n=20); cone_(D, x, z, g + 3.95, .48, .66, .35, PL("#4fb0d6"), n=20); W.fences.append([round(float(x), 2), round(float(z), 2), .62, round(g - .3, 2), round(g + 3, 2)])
    f.box(G_, -L / 2, L / 2, g + 4.3, g + 5.0, -.5, .5, wh, skip=""); f.box(D, -L / 2 - .1, L / 2 + .1, g + 4.22, g + 4.34, -.58, .58, PL("#dfe3e4"), skip="")
    for z_ in (f, Fr(f.o, -f.t, -f.n)):
        v3 = [z_.p(-L / 2, g + 5.0, .38), z_.p(L / 2, g + 5.0, .38), z_.p(0, g + 7.3, .38)]; D.tri(*v3, PL(sk)); [D.beam(z_.p(s_ * L / 2, g + 5.02, .4), z_.p(0, g + 7.32, .4), .28, .12, PL("#f0f2f2")) for s_ in (-1, 1)]; W.sign(z_, 0, g + 4.66, .52, 5.4, .72, "THEME PARK", ("#eceff0", "#b9a878"), bare=True); W.sign(z_, 0, g + 5.55, .42, 3.6, .9, "WOLMI", (sk, "#f0f2f0"), bare=True)
    [G_.quad(f.p(s_ * L / 2, g + 5.0, -.42), f.p(s_ * L / 2, g + 5.0, .42), f.p(0, g + 7.35, .42), f.p(0, g + 7.35, -.42), wh) if k else G_.quad(f.p(s_ * L / 2, g + 5.0, .42), f.p(s_ * L / 2, g + 5.0, -.42), f.p(0, g + 7.35, -.42), f.p(0, g + 7.35, .42), wh) for s_ in (-1, 1) for k in (0, 1)]; cone_(D, *f.uv(0, 0), g + 7.2, .42, .02, 1.5, PL("#d9b85a"), n=4)
def rows(h, p, H, col, fr, y, roof, names, wide=5.2, **k):
    """이름과 자리는 지도에 있지만 앞모습 사진이 없는 가게 줄: 유리문과 이름판만(빛깔은 어림)"""
    o, _ = up(h, p, H, col, fr, y=y, side=col, par=.25, roof=roof, **k); [(face(v), v.fe(.0, v.L, .12)) for v in o]; it = iter(names)
    for v in o:
        m = max(1, int(v.L / wide)); W_ = v.L / m; v.b(.0, v.L, 3.25, 3.4, .0, .25, "#9a9c9a", skip="")
        for i in range(m):
            a = W_ * i; nm = next(it, ("", "#8f9294", "#eceef0")); v.b(a + .12, a + W_ - .12, 2.55, 3.22, .0, .2, nm[1], skip=""); nm[0] and h.W.sign(v.f, v.X(100 * (a + W_ / 2)), y + 2.89, .215, min(W_ * .92, .52 * len(nm[0]) + .4) * 1.1, .8, nm[0], (nm[1], nm[2]), bare=True); v.b(a + .12, a + W_ - .12, .0, 2.5, .0, .02, "#33363a", skip="b"); v.gl(a + .2, a + W_ - .2, .15, 2.42, back=("#5a5048", "#6a6456", "#4f4a44")[i % 3], n=3, z=.05, sash="silver")
            if H > 6: win(v, a + W_ * .2, a + W_ * .8, 4.3, 5.7, 3, "#dfe2e0", "#4f7f88", sash="white")
    return o
def ledge(v, H, rg):
    """얇은 쌓은돌의 도드라진 돌들"""
    n = int(v.L * H * .9); [v.b(a_, a_ + .25 + .4 * float(rg.random()), b_, b_ + .09 + .07 * float(rg.random()), .0, .025, ("#dcc49c", "#b3946a", "#d2b88e", "#a88a62", "#c2a57a")[int(rg.random() * 5)], skip="b") for a_, b_ in zip(rg.random(n) * (v.L - .7), rg.random(n) * (H - .3))]
def south(h):
    """마당 남쪽: 붉은 지붕 노점 줄, 초록 지붕 횟집, 밤빛 쌓은돌 3층 집"""
    y = Y0; rows(h, [GB(752, 578), GB(893, 567), GB(896, 589), GB(764, 600)], 3.9, ("#e3ddd0", "stucco"), [GB(822, 572.5)], y, "#a8483a", (("", "#c8403a", "#fff"), ("", "#2f7ab8", "#fff"), ("", "#e0a82a", "#fff"), ("", "#3f9a5a", "#fff")), capcol="#8a3a2e")
    S = GW.SRES; mid2 = lambda a, b: tuple((np.array(a) + b) / 2); rows(h, [S[0], S[5], S[4], S[3], S[2], S[1]], 7.2, ("#d9d2c2", "stucco"), [mid2(S[0], S[5]), mid2(S[5], S[4])], y, "#7fb893", (("", "#3a5a7a", "#fff"), ("", "#a8483a", "#fff"), ("어쭈구리 대박났네", "#e6e2d6", "#2a4a8a")), capcol="#6aa583")
    T = [GW.top(1003, 196, 9.8, GC), GW.top(1003, 321, 9.8, GC), GW.top(1221, 301, 9.8, GC), GW.top(1186, 205, 9.8, GC)]; ST = ("#c9ad84", "brick"); H_ = 9.8; o, _ = up(h, T, H_, ST, [mid2(T[1], T[2]), mid2(T[2], T[3]), mid2(T[3], T[0])], y=y, side=ST, par=.5, roof="#b5b0a4", capcol="#9a7c56"); [(face(v), v.fe(.0, v.L, .12)) for v in o]; (sf, ef, nf) = o; D, G_ = h.W.D, h.W.G; rg = np.random.default_rng(8)
    for v in o: ledge(v, H_, rg)
    a, b = np.array(T[2]), np.array(T[3]); t_ = (b - a) / math.dist(a, b); n_ = np.array((-t_[1], t_[0])); n_ = n_ if n_[0] < 0 else -n_; s_ = np.array(T[1]) - a; s_ /= np.hypot(*s_); BK_ = [a + t_ * .03 + s_ * .03, a + t_ * 9.6 + s_ * .03, a + t_ * 9.6 + s_ * 7.8, a + t_ * .03 + s_ * 7.8]; bc = np.mean(BK_, 0)
    for p_, q_ in zip(BK_, BK_[1:] + BK_[:1]): L = math.dist(p_, q_); t2 = (q_ - p_) / L; f = Fr(tuple((p_ + q_) / 2), t2); f = f if np.dot(f.n, (p_ + q_) / 2 - bc) > 0 else Fr(f.o, -t2, -f.n); f.box(G_, -L / 2, L / 2, y + H_ + .1, y + 11.3, -.2, .0, M(*ST), skip="d"); f.box(D, -L / 2 - .3, L / 2 + .3, y + 11.3, y + 11.52, -.6, .28, PL("#8f7350"), skip="")
    [G_.tri(*[V(v[0], y + 11.32, v[1]) for v in np.array(shapely.geometry.polygon.orient(tt_, -1).exterior.coords)[:3]], M("#b5b0a4", "stucco")) for tt_ in shapely.constrained_delaunay_triangles(Pg(BK_)).geoms]      # 남동쪽 모서리의 높은 덩이
    sf.b(sf.L - 1.9, sf.L - .6, 3.5, 9.3, .0, .14, "#25272b", skip="") if np.hypot(*(np.array(sf.f.p(sf.L - .5, 0, 0))[[0, 2]] - a)) < np.hypot(*(np.array(sf.f.p(.5, 0, 0))[[0, 2]] - a)) else sf.b(.6, 1.9, 3.5, 9.3, .0, .14, "#25272b", skip="")
    L = ef.L; flip = np.hypot(*(np.array(ef.f.p(.5, 0, 0))[[0, 2]] - a)) < 3; E_ = lambda u0, u1: (u0, u1) if flip else (L - u1, L - u0)                                            # u: 남쪽 모서리에서
    [win(ef, *E_(u0, u0 + 2.), 7.6, 8.2, 2, "#dfe0dc", "#3a4a50", sash="white") for u0 in (10.4,)]; [win(ef, *E_(u0, u0 + 1.4), 4.4, 5.4, 2, "#dfe0dc", "#3a4a50", sash="white") for u0 in (2.2, 6.2)]; ef.b(*E_(9.7, 9.95), .2, 9.6, .0, .22, "#eceae4", skip="b"); ef.b(*E_(13.2, 13.35), .2, 7.4, .0, .16, "#eceae4", skip="b"); ef.b(*E_(12.5, 12.65), .1, 6.8, .0, .16, "#a8402f", skip="b"); ef.b(*E_(10.5, 11.6), .05, 2.3, .0, .06, "#4a3a30", skip="b"); ef.b(*E_(7.6, 8.6), .9, 1.9, .05, .5, "#d8d8d2", skip="b"); ef.b(*E_(3.4, 4.3), 2.6, 3.2, .05, .45, "#dcdcd6", skip="b")
    m = max(1, int(sf.L / 8)); nm = ("삐삐부인 진동왔네", "", "퓨전한식부페", "보길도횟집")
    for i in range(m): W_ = sf.L / m; a = W_ * i; sf.b(a + .2, a + W_ - .2, 2.6, 3.4, .0, .2, ("#e6e2d6", "#3a5a7a", "#a8483a", "#2f7a5a")[i % 4], skip=""); nm[i % 4] and h.W.sign(sf.f, sf.X(100 * (a + W_ / 2)), y + 3.0, .215, .55 * len(nm[i % 4]) + .8, .85, nm[i % 4], (("#e6e2d6", "#a8303a"), ("#3a5a7a", "#eceef0"), ("#a8483a", "#f0e6c9"), ("#2f7a5a", "#eceef0"))[i % 4], bare=True); sf.b(a + .2, a + W_ - .2, .0, 2.55, .0, .02, "#33363a", skip="b"); sf.gl(a + .3, a + W_ - .3, .15, 2.45, back="#5a5048", n=4, z=.05, sash="silver"); win(sf, a + 1.2, a + W_ - 1.2, 4.4, 5.8, 3, "#dfe0dc", "#3a4a50", sash="white"); win(sf, a + 1.2, a + W_ - 1.2, 7.5, 8.8, 3, "#dfe0dc", "#3a4a50", sash="white")
    f = Fr(GC(1025, 272), np.array((1., 0.)), np.array((0., 1.))); f.box(h.W.G, -4.6, 4.6, y + H_, y + H_ + 2.4, -3.6, 3.6, M("#3f7fc0", "vpanel"), skip="")
def walls(h):
    """주차장 쪽 청록 골판 벽(윗선이 들쭉날쭉)과 월미로 쪽 벽화 담, 북쪽 끝 분홍 살 울타리"""
    W, G_, D = h.W, h.W.G, h.W.D; y = Y0; a, b = np.array(GB(897, 556)), np.array(GB(1131, 541)); L = math.dist(a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t, np.array((-t[1], t[0]))); rg = np.random.default_rng(2); u = -L / 2
    while u < L / 2 - .2:
        w_ = min(1.5 + 1.2 * float(rg.random()), L / 2 - u); H = 5.3 + 1.1 * float(rg.random()); f.box(G_, u, u + w_, y - .3, y + H, -.08, .08, M(("#4f9fb4", "#58a9bd", "#4895aa")[int(rg.random() * 3)], "vpanel"), skip=""); q = [f.p(u, y + H, 0), f.p(u + w_, y + H, 0), f.p(u + w_ * .5, y + H + .45, 0)]; [D.tri(*(q if k else q[::-1]), PL("#4f9fb4")) for k in (0, 1)]; u += w_
    fence_(h, tuple(a), tuple(b), y - .5, y + 4)
    P = [np.array(q) for q in GW.WALLE]; s0 = 0.
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = math.dist(a, b); t = (b - a) / L; n = np.array((-t[1], t[0])); n = n if n[0] > 0 else -n; f = Fr(tuple((a + b) / 2), t, n) if t[0] * n[1] - t[1] * n[0] > 0 else Fr(tuple((a + b) / 2), -t, n); fence_(h, tuple(a), tuple(b), y - .5, y + 4)
        H = 4.7; f.box(G_, -L / 2, L / 2, y - .3, y + H, -.14, .1, M("#f0b93a", "plain"), skip=""); z_ = f; mural(h, z_, L, y, H, rg)
        bk = Fr(f.o, -f.t, -f.n); bk.box(D, -L / 2, L / 2, y, y + H - .02, .14, .15, PL("#3fa6d8"), skip="b"); bk.box(D, -L / 2, L / 2, y, y + 1.1, .15, .156, PL("#2f86c4"), skip="b"); u = -L / 2 + .8                # 마당 쪽: 바닷속 빛깔의 파란 벽
        while u < L / 2 - 1.2:
            r = float(rg.random()); c = ("#f0c83a", "#ef7f3a", "#f2f4f0", "#8fd6a8")[int(r * 4)]; cy = y + 1.6 + 2.2 * float(rg.random()); s_ = .28 + .3 * r; T = np.linspace(0, 6.2832, 15); [D.tri(bk.p(u, cy, .162), bk.p(u + s_ * 1.5 * math.cos(a), cy + s_ * .75 * math.sin(a), .162), bk.p(u + s_ * 1.5 * math.cos(b), cy + s_ * .75 * math.sin(b), .162), PL(c)) for a, b in zip(T, T[1:])]; D.tri(bk.p(u - s_ * 1.3, cy, .164), bk.p(u - s_ * 2.1, cy - s_ * .6, .164), bk.p(u - s_ * 2.1, cy + s_ * .6, .164), PL(c)); u += 2.6 + 2.4 * float(rg.random())
    # 월미로 보도 남쪽의 잿빛 난간
    P = [np.array(q) for q in GW.RAILK]
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t); gg = lambda u: float(h.gy(*f.uv(u, 0))); g0 = gg(0); [f.box(D, -L / 2, L / 2, g0 + yy, g0 + yy + .06, -.03, .03, PL("#4a4d50"), skip="") for yy in (.16, .98)]; [f.box(D, u - .012, u + .012, g0 + .2, g0 + 1., -.012, .012, PL("#4a4d50"), skip="d") for u in np.arange(-L / 2 + .1, L / 2, .14)]; [f.box(D, u - .06, u + .06, g0 - .1, g0 + 1.12, -.06, .06, PL("#3a3d40"), skip="d") for u in np.arange(-L / 2, L / 2 + .01, L / max(1, round(L / 2.4)))]; fence_(h, tuple(a), tuple(b), g0 - .5, g0 + 1.3)
def arc_(D, z_, u, y, r, z, c, n=10, ry=None): T = np.linspace(0, math.pi, n + 1); [D.tri(z_.p(u, y, z), z_.p(u + r * math.cos(a), y + (ry or r) * math.sin(a), z), z_.p(u + r * math.cos(b), y + (ry or r) * math.sin(b), z), PL(c)) for a, b in zip(T, T[1:])]
def mural(h, z_, L, y, H, rg):
    """노을 진 물가 도시 벽화(실제 그림의 빛깔과 늘어선 꼴만 따르고, 집과 탑은 새로 지어 그렸어요)"""
    D = h.W.D; R = lambda: float(rg.random()); [z_.box(D, -L / 2, L / 2, y + lo, y + hi, .1, .104, PL(c), skip="b") for lo, hi, c in ((1.0, 2.3, "#fbeec0"), (2.3, 3.0, "#f8dc84"), (3.0, 3.8, "#f4c646"), (3.8, H, "#eeb02c"))]
    for _ in range(int(L * .9)): u = (R() - .5) * (L - 3); w_ = .9 + 2.2 * R(); yy = y + 2.5 + 2. * R(); z_.box(D, u - w_ / 2, u + w_ / 2, yy, yy + .07 + .09 * R(), .105, .108, PL(("#f8e3a0", "#e09a2a", "#fbf0c8")[int(R() * 3)]), skip="b")      # 구름 줄
    u = -L / 2 + .05
    while u < L / 2 - 1.:
        k = R(); w_ = min((3.2 + 3.2 * R()) if k < .45 else (1.9 + 1.2 * R()) if k < .75 else .8, L / 2 - .05 - u); wall, roof = (("#f6eede", "#c98a5a"), ("#f2c9bb", "#b8604a"), ("#eef0ea", "#c0705a"), ("#f4d79a", "#b87a3a"), ("#dfe8ee", "#a8584a"))[int(R() * 5)]; y0 = y + .62
        if k < .45:                                                                                          # 긴 집: 아래층 둥근 문 줄, 위층 창 줄, 기와지붕
            hh = 1.45 + .45 * R(); z_.box(D, u, u + w_, y0, y0 + hh, .11, .114, PL(wall), skip="b"); z_.quad(D, [(u - .06, y0 + hh, .116), (u + w_ + .06, y0 + hh, .116), (u + w_ - .22, y0 + hh + .32, .116), (u + .22, y0 + hh + .32, .116)], PL(roof)); n = max(2, int(w_ / .34)); W_ = w_ / n
            for i in range(n): c = u + W_ * (i + .5); z_.box(D, c - .1, c + .1, y0 + .06, y0 + .42, .116, .119, PL("#8a6a58"), skip="b"); arc_(D, z_, c, y0 + .42, .1, .119, "#8a6a58", 6); i % 2 == 0 and (z_.box(D, c - .075, c + .075, y0 + .86, y0 + 1.14, .116, .119, PL("#6f6a78"), skip="b"), arc_(D, z_, c, y0 + 1.14, .075, .119, "#6f6a78", 5))
            z_.box(D, u, u + w_, y0 + .62, y0 + .68, .116, .12, PL("#fffaf0"), skip="b")
        elif k < .75:                                                                                        # 둥근 지붕 집
            hh = 1.35 + .4 * R(); z_.box(D, u, u + w_, y0, y0 + hh, .11, .114, PL(wall), skip="b"); c = u + w_ / 2; r = min(w_ * .36, .85); z_.box(D, c - r * .95, c + r * .95, y0 + hh, y0 + hh + .34, .112, .116, PL("#f0dcb0"), skip="b"); [z_.box(D, c + r * a - .05, c + r * a + .05, y0 + hh + .06, y0 + hh + .28, .117, .12, PL("#9a7a5a"), skip="b") for a in (-.7, -.35, 0, .35, .7)]; arc_(D, z_, c, y0 + hh + .34, r, .117, "#d9a04a", 14, r * .95); arc_(D, z_, c - r * .2, y0 + hh + .36, r * .5, .1185, "#eec27a", 12, r * .8); z_.box(D, c - .05, c + .05, y0 + hh + .3 + r * .95, y0 + hh + .62 + r * .95, .117, .12, PL("#c98a3a"), skip="b"); [z_.box(D, u + .16 + .4 * j, u + .34 + .4 * j, y0 + .25 + .55 * m, y0 + .56 + .55 * m, .116, .119, PL("#8a6f60"), skip="b") for j in range(int((w_ - .2) / .4)) for m in range(2)]
        else:                                                                                                # 뾰족탑
            hh = 2.35 + .6 * R(); c = u + w_ / 2; z_.box(D, c - .24, c + .24, y0, y0 + hh, .112, .117, PL(wall), skip="b"); D.tri(z_.p(c - .3, y0 + hh, .118), z_.p(c + .3, y0 + hh, .118), z_.p(c, y0 + hh + .75, .118), PL(roof)); [z_.box(D, c - .07, c + .07, y0 + .3 + .5 * m, y0 + .55 + .5 * m, .118, .121, PL("#7a5f58"), skip="b") for m in range(int(hh / .55))]
        u += w_ + .04 + .25 * R()
    z_.box(D, -L / 2, L / 2, y, y + .62, .1, .125, PL("#5f9a3c"), skip="b"); [arc_(D, z_, (R() - .5) * (L - .8), y + .55, .22 + .25 * R(), .128, ("#4f8f34", "#7ab84a", "#6aa83e")[int(R() * 3)], 7, .2) for _ in range(int(L * 3))]; z_.box(D, -L / 2, L / 2, y + H - .07, y + H + .03, -.16, .14, PL("#c9a24a"), skip="")
def toilet(h):
    """바닷가 쪽 화장실 집: 북쪽 끝이 둥근 흰 단층"""
    p = GW.WC; n = len(p); o, _ = up(h, p, 3.5, ("#dfe2e2", "stucco"), [tuple((np.array(p[i]) + p[(i + 1) % n]) / 2) for i in range(n)], y=Y0, side=("#d3d6d6", "stucco"), par=.3, roof="#d9dcdc", capcol="#eef0f0"); [(face(v), v.fe(.0, v.L, .12)) for v in o]
    D = h.W.D
    for v in o:
        v.b(-.02, v.L + .02, .0, .5, .0, .05, "#9a9d9e", skip="b"); v.b(-.02, v.L + .02, 2.75, 2.95, .0, .06, "#3f7fb0", skip="b"); u = float((np.array(GW.WCD) - v.uv(0, 0)) @ (np.array(v.uv(1, 0)) - v.uv(0, 0))); dr = 0 < u < v.L and math.dist(GW.WCD, v.uv(u, 0)) < 1.2 and v.L > 6      # 들머리는 차가 서지 않는 이 한 곳
        if v.L > 3.4: m = max(1, int(v.L / 3.2)); W_ = v.L / m; [win(v, c - .65, c + .65, 1.75, 2.45, 2, "#c9cccd", "#5f7f8a", sash="silver") for c in (W_ * (k + .5) for k in range(m)) if not (dr and abs(c - u) < 2.3)]
        if dr: v.b(u - .95, u + .95, .0, 2.3, .02, .07, "#aeb4b6", skip="b"); v.b(u - .85, u - .03, .05, 2.2, .07, .1, "#5f7f8a", skip="b"); v.b(u + .03, u + .85, .05, 2.2, .07, .1, "#5f7f8a", skip="b"); [v.b(a, a + .05, .9, 1.3, .1, .15, "#d9dcdc", skip="") for a in (u - .2, u + .15)]; v.b(u - 1.4, u + 1.4, 2.42, 2.56, .0, 1.35, "#e6e8e6", skip=""); v.b(u - 1.4, u + 1.4, .0, .05, .0, 1.3, "#b9bbb6", skip=""); v.b(u + 1.15, u + 1.75, 1.45, 2.05, .0, .06, "#2456b0", skip="b"); v.lt(u + 1.45, 1.75, .52, .2, "화장실", "#2456b0", "#eceef2", z=.065)
def stage(h):
    """학무대: 바다로 내민 둥근 마당, 깃털처럼 선 흰 판 여덟과 지붕, 지붕 위 학, 둥근 나무 무대, 객석을 덮은 흰 막 (하늘사진과 공연장 사진들)"""
    W, G_, D = h.W, h.W.G, h.W.D; x, z, R = GW.STAGE; y = Y0 + .03; sea = Pg([(-1000, 440)] + GW.SEA + [(-1000, 690)]).buffer(0); nose = Pg([(x + R * math.cos(t), z + R * math.sin(t)) for t in np.linspace(0, 6.2832, 49)]).exterior.coords; wt = M("#e9eae6", "plain")
    for a, b in zip(nose, nose[1:]):                                                                              # 바다 쪽 벽과 난간
        a, b = np.array(a), np.array(b); m = (a + b) / 2
        if not sea.contains(Point(*m)): continue
        q = [V(a[0], y, a[1]), V(b[0], y, b[1]), V(b[0], -2.4, b[1]), V(a[0], -2.4, a[1])]; [G_.quad(*(q if k else q[::-1]), M("#b9b6ac", "stucco")) for k in (0, 1)]; [D.beam(V(a[0], y + yy, a[1]), V(b[0], y + yy, b[1]), .05, .05, PL("#dfe3e4")) for yy in (.35, .7, 1.1)]; D.beam(V(a[0], y, a[1]), V(a[0], y + 1.1, a[1]), .06, .06, PL("#dfe3e4")); fence_(h, tuple(a), tuple(b), y - .5, y + 1.3)
    cx, cz = x - .6, z + .3; wd = [cone_(G_, cx, cz, y + .2 * k, r, r, .2, M(c, "wood"), n=40) for k, (r, c) in enumerate(((7.4, "#7a5340"), (6.9, "#6f4a38"), (6.4, "#76503d")))]; T = [(cx + 7.4 * math.cos(t), cz + 7.4 * math.sin(t)) for t in np.linspace(0, 6.2832, 25)]; [fence_(h, a, b, y - .5, y + 1.7) for a, b in zip(T, T[1:])]
    f = Fr((cx, cz), np.array((0., 1.)), np.array((-1., 0.)))                                                       # x: 남쪽 · z: 바다 쪽(-z 가 객석 쪽)
    for s_ in (-1, 1):                                                                                               # 양쪽의 깃털 판 넷: 앞 모서리는 곧고 뒤 모서리는 둥글게 휘어 끝이 뾰족해요
        for k, hh in enumerate((9.6, 8.4, 7.3, 6.3)):
            z0 = -5.2 + 2.35 * k; w_ = 2.9 - .12 * k; n = 9; u = s_ * (8.1 - .12 * k); E_ = [(z0 + w_ * math.cos(1.5708 * v ** 1.5) * (1. if v < 1 else 0), hh * v) for v in np.linspace(0, 1, n + 1)]
            for (a0, b0), (a1, b1) in zip(E_, E_[1:]):
                for uu, fl_ in ((u - .17, 0), (u + .17, 1)): q = [f.p(uu, y + b0, z0), f.p(uu, y + b0, a0), f.p(uu, y + b1, a1), f.p(uu, y + b1, z0)]; G_.quad(*(q[::-1] if fl_ else q), wt); G_.quad(*(q if fl_ else q[::-1]), wt)
                q = [f.p(u - .17, y + b0, a0), f.p(u + .17, y + b0, a0), f.p(u + .17, y + b1, a1), f.p(u - .17, y + b1, a1)]; [G_.quad(*(q if r else q[::-1]), wt) for r in (0, 1)]; D.beam(f.p(u - s_ * .19, y + b0, z0 + .05), f.p(u - s_ * .19, y + b0, a0 - .05), .04, .03, PL("#c3c5c2"))
            q = [f.p(u - .17, y, z0), f.p(u + .17, y, z0), f.p(u + .17, y + hh, z0), f.p(u - .17, y + hh, z0)]; [G_.quad(*(q if r else q[::-1]), wt) for r in (0, 1)]
    f.box(G_, -8., 8., y + 5.6, y + 6.5, -4.6, 3.6, wt, skip=""); f.box(D, -7.9, 7.9, y + 5.55, y + 5.6, -4.5, 3.5, PL("#b9b6ac"), skip="t"); f.box(D, -4.4, 4.4, y + 5.5, y + 6.6, -4.95, -4.6, PL("#2c2e31"), skip=""); f.box(G_, -7.9, 7.9, y + .6, y + 5.6, 3.1, 3.5, M("#dfe0dc", "plain"), skip=""); [f.box(D, -7.5 + 3.05 * k, -4.7 + 3.05 * k, y + 1.0, y + 5.2, 3.06, 3.1, PL(("#d3d5d2", "#cbcdca")[k % 2]), skip="") for k in range(5)]
    yr = y + 6.5; B3 = lambda *P: [D.tri(*(q if r else q[::-1]), PL("#eceeea")) for q in (P,) for r in (0, 1)]                # 지붕 위 학: 목을 세우고 두 날개를 펼친 꼴(큰 덩이만)
    nk = [(4.9, -.1, .6), (6.0, 1.6, .42), (6.1, 2.8, .32), (5.6, 3.7, .26), (6.3, 4.1, .12), (7.1, 3.9, .03)]; [G_.beam(f.p(a, yr + b, -.3), f.p(c, yr + d, -.3), r * 1.3, r * 1.1, wt) for (a, b, r), (c, d, _) in zip(nk, nk[1:])]
    body = [(5.4, .0), (4.2, .9), (1.5, 1.3), (-2., 1.1), (-5.2, .5), (-7., .0)]
    for (a, b), (c, d) in zip(body, body[1:]): w0, w1 = 1.3 * (1 - abs(a + .8) / 8.5), 1.3 * (1 - abs(c + .8) / 8.5); [B3(f.p(a, yr, s_ * w0 * 1.3), f.p(c, yr, s_ * w1 * 1.3), f.p(c, yr + d, 0)) for s_ in (-1, 1)]; [B3(f.p(a, yr, s_ * w0 * 1.3), f.p(c, yr + d, 0), f.p(a, yr + b, 0)) for s_ in (-1, 1)]
    for s_ in (-1, 1): tip = f.p(-5.6, yr + 4.3, s_ * 3.6); r0, r1, r2 = f.p(3.2, yr + 1.0, s_ * .2), f.p(-1.8, yr + 1.1, s_ * .2), f.p(-2.6, yr + 1.5, s_ * 2.6); B3(r0, r1, tip); B3(r0, tip, f.p(-.4, yr + 3.0, s_ * 2.9)); B3(r1, r2, tip)
    # 객석을 덮은 흰 막: 서쪽은 높고 동쪽은 낮으며, 기둥 사이가 처져요
    bl = lambda q, hh: np.array(GA(q[0] - .83 * hh, q[1] + .79 * hh)); W_ = [bl(q, 7) for q in ((678, 362), (681, 402), (681, 444), (681, 486), (694, 515))]; E_ = [bl(q, 5) for q in ((742, 354), (748, 400), (751, 442), (748, 488), (734, 532))]; hw = (6.6, 7.6, 6.6, 7.6, 6.2); he = (4.6, 5.2, 4.6, 5.2, 4.4); N = 8; fb = M("#f0f2f0", "plain"); cub = lambda A_, u: A_[int(u)] + (A_[min(4, int(u) + 1)] - A_[int(u)]) * (u - int(u))
    for i in range(16):
        for j in range(N):
            P_ = lambda a, b: (lambda p0, p1, h0, h1: V(*(lambda q: (q[0], y + h0 + (h1 - h0) * (b / N) - .9 * math.sin(math.pi * b / N), q[1]))(p0 + (p1 - p0) * (b / N))))(cub(W_, a / 4), cub(E_, a / 4), cub(hw, a / 4), cub(he, a / 4)); q = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]; [G_.quad(*(q if k else q[::-1]), fb) for k in (0, 1)]
    for p, q, hp, hq in [(W_[k], E_[k], hw[k], he[k]) for k in range(5)]:
        for a, b, ha in ((p, q, hp), (q, p, hq)): cone_(D, a[0], a[1], y, .17, .15, ha + .05, PL("#e6e8e6"), n=12); d = (b - a) / math.dist(a, b); [D.beam(V(a[0], y + ha * .62, a[1]), V(a[0] + d[0] * 2.4 + s_ * d[1] * 1.2, y + ha * .93 - .35, a[1] + d[1] * 2.4 - s_ * d[0] * 1.2), .1, .1, PL("#dfe2e0")) for s_ in (-1, 1)]; W.fences.append([round(float(a[0]), 2), round(float(a[1]), 2), .2, round(y - .3, 2), round(y + 3, 2)])
def houses(h): main_(h); gate(h); south(h); walls(h); toilet(h); stage(h)
