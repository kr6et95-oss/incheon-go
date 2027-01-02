"""국립인천해양박물관 건물 (wolmi_mus 가 불러 써요). 자리·높이는 wolmi_mus_geo.py.
생김새: 2024년 12월 보도 사진들(하늘에서 본 남서쪽·북동쪽·북쪽, 등대길 다리에서 본 정면, 안마당, 밑을 지나는 길에서 본 모습, 남동쪽 모습).
어림한 것: 높이(±1 m), 창살 간격, 지붕 기계의 생김새. 회사·기관 표지 그림과 걸개는 옮기지 않았어요."""
from wolmi_park import *
import wolmi_mus_geo as GM
Y = Y0; WHT, WHT2, GRY = ("#eef0f0", "wpanel"), ("#e6e9e9", "plain"), ("#c9cdce", "stucco"); GL, GLD = "#2f6f8c", "#274a58"
ss = lambda a, b, x: float(sstep(a, b, x))
class Path:
    """벽 줄 하나: s(m) 로 자리를 찾고, 바깥쪽으로 o 만큼 내밀어요. out: 바깥쪽의 점(방향을 정할 때)"""
    def __init__(s, P, out):
        s.P = np.array(P, float); d = np.hypot(*np.diff(s.P, axis=0).T); s.P = s.P[np.r_[True, d > 1e-3]]; s.S = np.r_[0, np.cumsum(np.hypot(*np.diff(s.P, axis=0).T))]; s.L = float(s.S[-1]); T = np.gradient(s.P, s.S, axis=0) if len(s.P) > 2 else np.repeat([s.P[1] - s.P[0]], 2, 0); T /= np.hypot(*T.T)[:, None]; s.N = np.c_[-T[:, 1], T[:, 0]]; i = int(np.argmin(np.hypot(*(s.P - out).T))); s.sg = 1. if (np.array(out) - s.P[i]) @ s.N[i] > 0 else -1.; s.N = s.N * s.sg
    def xz(s, u, o=0.): return np.array([np.interp(u, s.S, s.P[:, k]) + o * np.interp(u, s.S, s.N[:, k]) for k in (0, 1)])
    def v(s, u, o, y): q = s.xz(u, o); return V(q[0], Y + y, q[1])
    def q4(s, m, u0, u1, a0, a1, b0, b1, c):
        """u0~u1 사이 면: 아래 (o, y) = a0·a1, 위 b0·b1"""
        p = [s.v(u0, *a0), s.v(u1, *a1), s.v(u1, *b1), s.v(u0, *b0)]; p = p if s.sg > 0 else p[::-1]; P_ = [p[0]]; [P_.append(k) for k in p[1:] if np.linalg.norm(k - P_[-1]) > 2e-3]
        if len(P_) > 1 and np.linalg.norm(P_[0] - P_[-1]) < 2e-3: P_.pop()
        if len(P_) == 4: m.quad(*P_, c)
        elif len(P_) == 3: m.tri(*P_, c)
    def glass(s, h, u0, u1, o, y0, y1, n, col=GL, sash="silver", ch=None, near=False):
        """세로 유리 한 장(y0·y1 은 수 또는 두 끝의 높이)"""
        a, b = tuple(s.xz(u0, o)), tuple(s.xz(u1, o)); y0, y1 = [q if isinstance(q, tuple) else (q, q) for q in (y0, y1)]
        if max(y1[0] - y0[0], y1[1] - y0[1]) < .05: return
        if s.sg < 0: a, b, y0, y1 = b, a, y0[::-1], y1[::-1]
        if min(y0) < 2.6 or near: h.W.F.quad(a, b, tuple(Y + q for q in y0), tuple(Y + q for q in y1), M("#55666c", "plain"), "wide", n=max(1, n), ch=ch or max(y1[0] - y0[0], y1[1] - y0[1]), seed=int(u0 * 7) % 97, sash=sash); return
        L = math.dist(a, b); m = max(1, n) if L > 1.6 else 1; A, B_ = np.array(a), np.array(b); lp = lambda q, k: q[0] + (q[1] - q[0]) * k / m; D = h.W.D
        for k in range(m): p, q = A + (B_ - A) * k / m, A + (B_ - A) * (k + 1) / m; c = H(col); j = ((int(u0 * 3.1) + k * 5 + int(y0[0] * 1.7)) * 37 % 11) / 10.; c = [min(1., v * (.86 + .34 * j)) for v in c]; h.W.G.quad(V(p[0], Y + lp(y0, k), p[1]), V(q[0], Y + lp(y0, k + 1), q[1]), V(q[0], Y + lp(y1, k + 1), q[1]), V(p[0], Y + lp(y1, k), p[1]), M(c, "plain"))
        if m > 1: n_ = np.array([-(B_ - A)[1], (B_ - A)[0]]) / L * -.03; [D.beam(V(*(lambda e: (e[0], Y + lp(y0, k), e[1]))(A + (B_ - A) * k / m + n_)), V(*(lambda e: (e[0], Y + lp(y1, k), e[1]))(A + (B_ - A) * k / m + n_)), .05, .05, PL("#b9c2c5")) for k in range(m + 1)]
    def frame(s, u):
        """그 자리의 판판한 틀(간판·창을 달 때): x 는 바깥에서 볼 때 오른쪽"""
        t = (s.xz(min(s.L, u + .3)) - s.xz(max(0, u - .3))); t /= np.hypot(*t); n = np.array([-t[1], t[0]]) * s.sg; f = Fr(tuple(s.xz(u)), t if s.sg > 0 else -t, n); return f
    def us(s, a, b, st=1.3, more=()): a, b = max(0, a), min(s.L, b); return sorted({round(float(q), 3) for q in np.linspace(a, b, max(2, int(math.ceil((b - a) / st)) + 1))} | {round(float(q), 3) for q in more if a < q < b})
def flat3(m, poly, y, c, up=True):
    for g in polys(Pg(poly).buffer(0) if not hasattr(poly, "geom_type") else poly):
        for t in shapely.constrained_delaunay_triangles(g).geoms: v = np.array(shapely.geometry.polygon.orient(t, -1 if up else 1).exterior.coords)[:3]; m.tri(*[V(a[0], Y + y, a[1]) for a in v], c)
def patch(h, p, u0, u1, y0, y1, seed, dens=.2, skip=()):
    """흰 판벽에 드문드문 섞인 옅은 잿빛 판(북쪽·동쪽 벽)"""
    rg = np.random.default_rng(seed); D = h.W.D; w, t = 2.4, 1.05
    for i in range(int((u1 - u0) / w)):
        for j in range(int((y1 - y0) / t)):
            if rg.random() > dens: continue
            a, b = u0 + w * (i + .5 * (j % 2)), y0 + t * j; e = a + w * (.5 if rg.random() < .4 else 1.)
            if e > u1 or any(a < q[1] and e > q[0] and b < q[3] and b + t > q[2] for q in skip): continue
            p.q4(D, a, e, (.014, b), (.014, b), (.014, b + t), (.014, b + t), PL(("#cdd2d4", "#d6dadb", "#c3c9cc")[int(rg.random() * 3)]))
def bands(h, p, us_, Yk, K, glass, depth, clip=None, white=WHT2, n_=2):
    """가로 흰 띠를 층층이 쌓은 벽. Yk(k, u): k 번째 줄 높이, glass(k, u): 그 띠 아래쪽 유리의 높이(0 이면 온통 흰 띠), depth(u): 띠가 내민 만큼, clip(u): 이보다 낮은 것은 그리지 않아요"""
    G_, D = h.W.G, h.W.D; W_, UN = M(*white), M("#aab1b4", "plain"); lo_ = clip or (lambda u: -9.)
    for k in range(K):
        for u0, u1 in zip(us_, us_[1:]):
            A = []
            for u in (u0, u1): y0, y1 = Yk(k, u), Yk(k + 1, u); c = lo_(u); g = glass(k, u); A.append((max(y0, c), max(min(y0 + g, y1), c), max(y1, c), depth(u), g))
            (a0, g0, b0, d0, q0), (a1, g1, b1, d1, q1) = A
            if b0 - a0 < .01 and b1 - a1 < .01: continue
            if q0 > .02 or q1 > .02: p.glass(h, u0, u1, -.08, (a0, a1), (g0, g1), 1, GL if (k * 5 + int(u0)) % 7 else "#4a90a8", ch=1.2)
            i0, i1 = (-.08 if q0 > .02 or q1 > .02 else .1 * d0), (-.08 if q0 > .02 or q1 > .02 else .1 * d1)
            max(d0, d1) > .05 and p.q4(D if d0 < .2 else G_, u0, u1, (i0, g0), (i1, g1), (d0, g0), (d1, g1), UN); p.q4(G_, u0, u1, (d0, g0), (d1, g1), (.25 * d0, b0), (.25 * d1, b1), W_)
            j0, j1 = (-.08 if glass(min(K - 1, k + 1), u0) > .02 and k < K - 1 else .1 * d0), (-.08 if glass(min(K - 1, k + 1), u1) > .02 and k < K - 1 else .1 * d1); max(abs(.25 * d0 - j0), abs(.25 * d1 - j1)) > .02 and p.q4(D, u0, u1, (.25 * d0, b0), (.25 * d1, b1), (j0, b0), (j1, b1), W_)
def museum(h):
    W, G_, D = h.W, h.W.G, h.W.D; CEN = (-900., 660.)
    SEA = Path(GM.SEAW, (-985., 720.)); EW = Path(GM.EASTW, (-800., 690.)); UPP = Path(GM.UP, CEN); NW = Path(GM.NORTHW, (-950., 630.)); LOWp = Path(GM.LO, CEN); LE = Path([GM.LJ, GM.LO[0]], (-830., 665.)); AN = Path([GM.LO[-1], GM.ANXN], (-935., 600.)); AW = Path([GM.ANXN, GM.ANXS_], (-960., 640.))
    sea(h, SEA); east_(h, EW, UPP, LE); north(h, UPP, LOWp, LE); west(h, UPP, LOWp, NW, AN, AW, SEA); under(h, SEA, EW, UPP, LOWp, LE); roof(h, SEA, EW, UPP, NW, LOWp); return SEA, EW, UPP, LOWp
# ── 바다 쪽(남서쪽 배부른 벽과 남쪽 물결벽)
YB = lambda u: float(np.interp(u, (0, 18, 25, 30, 36, 43, 50, 56, 78, 86, 91, 95, 99, 103, 108, 114, 122, 131, 142, 155, 190), (12.4, 12.3, 12.0, 10.9, 8.8, 6.4, 4.9, 4.4, 4.4, 4.7, 6.4, 9.4, 11.6, 12.2, 11.8, 10.6, 8.6, 6.7, 5.5, HS_, HS_))); HS_ = GM.HS
KS, PB, HB = 10, 1.98, 8.7
SL = lambda k: 51. - 16.5 * k / 8.; SR = lambda k: 81. + 14. * k / 8.
def yk(k, u): b = ss(97., 154., u); return (HB + PB * k + (.1 if k == 10 else 0)) * (1 - b) + (HS_ + (GM.HK - HS_) * k / 10.) * b
def sea(h, p):
    W, G_, D = h.W, h.W.G, h.W.D; T = GM.HT; U = GM.HU; L = p.L; W_ = M(*WHT2); more = [SL(k) for k in range(9)] + [SR(k) for k in range(9)] + [SR(k) - 2.6 for k in range(9)] + [SL(k) + 1. for k in range(9)]; US = p.us(0, L, 1.35, more)
    gl = lambda k, u: 0. if k > 8 else 1.26 * min(1., max(0., (u - SL(k)) / 1.), max(0., (SR(k) - u) / 2.6)); dep = lambda u: .34 * min(1., max(.12, (u - 8.) / 30.)) * (1 - ss(112., 146., u)); bands(h, p, US, yk, KS, gl, dep, clip=YB)
    dy = lambda u: .25 * dep(u)
    for u0, u1 in zip(US, US[1:]):
        a = [max(yk(10, u), YB(u)) for u in (u0, u1)]; s_ = [u > 120 and q < U - .03 for u, q in zip((u0, u1), a)]; b = [U if q and u > 120 else q for q, u in zip([x if not f else U for x, f in zip(a, s_)], (u0, u1))]; b = [max(x, U) if f else x for x, f in zip(a, s_)]
        mid_ = [max(x, 21.) for x in b]; p.q4(G_, u0, u1, (dy(u0), b[0]), (dy(u1), b[1]), (0, mid_[0]), (0, mid_[1]), M(*WHT) if u0 > 128 else W_); p.q4(G_, u0, u1, (0, mid_[0]), (0, mid_[1]), (0, T), (0, T), M(*WHT) if u0 > 128 else W_)
        if any(s_):                                                                                       # 틈창: 아랫덩이와 윗덩이 사이로 벌어지는 긴 유리
            r = min(1.5, .12 * (u0 - 131.)) if u0 > 131 else .05; r1 = min(1.5, .12 * (u1 - 131.)) if u1 > 131 else .05; u1 < L - 5.5 and p.glass(h, u0, u1, -.5 * (r + r1), tuple(a), (b[0], b[1]), 1, "#4f8f98", ch=1.6); p.q4(D, u0, u1, (-1.6, b[0]), (-1.6, b[1]), (0, b[0]), (0, b[1]), M("#b9bfc1", "plain")); p.q4(G_, u0, u1, (dy(u0), a[0]), (dy(u1), a[1]), (-1.6, a[0]), (-1.6, a[1]), W_)
        # 배: 밑으로 갈수록 안으로 말려 들어가요
        c = [YB(u) for u in (u0, u1)]; t = [yk(0, u) for u in (u0, u1)]; B_ = [2.3 * ss(44., 60., u) * (1 - ss(80., 94., u)) for u in (u0, u1)]
        if max(t[0] - c[0], t[1] - c[1]) > .03:
            f = lambda i, k: (-B_[i] * (1 - math.sqrt(max(0., 1 - (1 - k) ** 2))) + .1 * dep((u0, u1)[i]), c[i] + max(0., t[i] - c[i]) * k); ks = (0., .12, .28, .5, .75, 1.) if max(B_) > .2 else (0., 1.); [p.q4(G_, u0, u1, f(0, a_), f(1, a_), f(0, b_), f(1, b_), W_) for a_, b_ in zip(ks, ks[1:])]
        o = [-B_[i] + .1 * dep((u0, u1)[i]) for i in (0, 1)]; p.q4(G_, u0, u1, (-3.6, c[0]), (-3.6, c[1]), (o[0], c[0]), (o[1], c[1]), M("#cfeaff", "wpanel"))
    # 껍데기 밑으로 물러난 벽: 서쪽은 흰 벽과 큰 유리 두 줄, 남쪽은 민 흰 벽
    def inner(a, b, o, c=WHT2, lo=-.5):
        uu = p.us(a, b, 1.5); [p.q4(G_, u0, u1, (o, lo), (o, lo), (o, YB(u0) + .05), (o, YB(u1) + .05), M(*c)) for u0, u1 in zip(uu, uu[1:])]; [fence_(h, tuple(p.xz(u0, o + .05)), tuple(p.xz(u1, o + .05)), Y - .5, Y + 4) for u0, u1 in zip(uu[::2], uu[2::2] + [uu[-1]])]
    inner(0, 44.5, -.9); inner(91., 151., -.9); P_ = lambda a, b, y0, y1, n, o=-.84: [p.glass(h, u0, u1, o, y0, y1, max(1, round(n * (u1 - u0) / (b - a))), GLD, ch=(y1 if not isinstance(y1, tuple) else y1[0]) - y0) for u0, u1 in zip(p.us(a, b, 2.1), p.us(a, b, 2.1)[1:])]
    P_(6.2, 27., 8.7, 10.1, 14); P_(6.2, 27., 10.15, 11.5, 14); [P_(11.3, 27., .5 + 1.55 * k, 2. + 1.55 * k, 11) for k in range(4)]; uu = p.us(6., 27.2, 2.); [p.q4(D, a, b, (-.9, y_), (-.9, y_), (-.55, y_), (-.55, y_), W_) for y_ in (8.6, 6.75) for a, b in zip(uu, uu[1:])]
    uu = p.us(44.5, 53., 2.1); [p.glass(h, a, b, -2.6, .12 + 2.3 * k, 2.35 + 2.3 * k, 2, GLD, ch=2.2) for a, b in zip(uu, uu[1:]) for k in (0, 1)]; fence_(h, tuple(p.xz(44.5, -2.5)), tuple(p.xz(53., -2.5)), Y - .5, Y + 4); uu = p.us(85.5, 91., 1.9); [p.glass(h, a, b, -2.6, .12 + 2.3 * k, 2.35 + 2.3 * k, 2, GLD, ch=2.2) for a, b in zip(uu, uu[1:]) for k in (0, 1)]; fence_(h, tuple(p.xz(85.5, -2.5)), tuple(p.xz(91., -2.5)), Y - .5, Y + 4)
    for u, o0, o1 in ((44.5, -2.6, -.9), (91., -2.6, -.9)): a, b = p.xz(u, o0), p.xz(u, o1); [G_.quad(*(q if k else q[::-1]), W_) for k in (0, 1) for q in ([V(a[0], Y - .4, a[1]), V(b[0], Y - .4, b[1]), V(b[0], Y + YB(u) + .1, b[1]), V(a[0], Y + YB(u) + .1, a[1])],)]
    f = p.frame(137.); f.box(D, -1.1, 1.1, Y, Y + 3.2, -.9, -.84, PL("#3a4246"), skip="b"); [f.box(D, a - .03, a + .03, Y, Y + 3.2, -.84, -.8, PL("#8f979a"), skip="b") for a in (-1.1, 0, 1.1)]
    for u, y in ((99., 26.4), (109.5, 22.8), (112., 16.6), (146., 23.), (152., 10.4), (28., 20.), (88., 9.4), (39.5, 9.2)): f = p.frame(u); f.box(D, -.35, .35, Y + y, Y + y + 1., .03, .11, PL("#3f4a50"), skip="b")      # 드문드문 난 작은 네모 창
    f = p.frame(4.6); [f.box(D, a, a + .75, Y + 22.2, Y + 23., .02, .05, PL("#4a5a62"), skip="b") for a in (-1.9, -1., -.1, .8)]
# ── 동쪽 끝: 윗덩이 · 트인 틈 · 아랫덩이 · 기둥만 선 밑층
def wallp_(h, p, a, b, y0, y1, c=WHT, st=4., o=0.):
    uu = p.us(a, b, st); [p.q4(h.W.G, u0, u1, (o, y0), (o, y0), (o, y1), (o, y1), M(*c)) for u0, u1 in zip(uu, uu[1:])]
def east_(h, p, up_, le):
    G_, D = h.W.G, h.W.D; L = p.L; wallp_(h, p, 0, L, HS_, GM.HK + .6); wallp_(h, p, 0, L, GM.HU, GM.HT); patch(h, p, .3, L - .3, HS_ + .3, GM.HK, 5, .05); patch(h, p, .3, L - .3, GM.HU + .4, GM.HT - .5, 6, .05)
    uj = float(np.hypot(*(np.array(GM.NEC) - np.array(GM.LJ)))); uu = up_.us(0, uj + .2, 3.); [(up_.q4(G_, a, b, (0, HS_), (0, HS_), (0, GM.HK + .6), (0, GM.HK + .6), M(*WHT)), up_.q4(G_, a, b, (0, GM.HU), (0, GM.HU), (0, GM.HT), (0, GM.HT), M(*WHT))) for a, b in zip(uu, uu[1:])]
    [(lambda f: (f.box(D, -3., 3., Y + 7., Y + 12.1, .03, .1, PL(c), skip="b"), f.box(D, -2.85, 2.85, Y + 7.15, Y + 11.95, .1, .11, PL(c2), skip="b")))(p.frame(u)) for u, c, c2 in ((10.5, "#b4bcc0", "#f4f6f6"), (18.6, "#2f78b8", "#3a86c8"), (26.8, "#b4bcc0", "#f4f6f6"))]                       # 파란 걸개(글은 행사마다 바뀌어 비워 둬요)
    for q, u, y in ((p, 3.2, 21.), (p, L - 2.2, 6.6), (up_, 8.6, 6.8)): f = q.frame(u); f.box(D, -.4, .4, Y + y, Y + y + 1.05, .02, .09, PL("#3f4a50"), skip="b")
# ── 북쪽: 윗벽, 옥상 마당, 둥근 아랫벽
LT = lambda p, u: float(np.interp(u, p.S, np.interp(np.linspace(0, 1, len(p.S)), np.linspace(0, 1, len(GM.LOH)), GM.LOH)))
def marks_(p):
    """아랫벽 줄에서 자리 찾기: 하늘사진의 점 → s"""
    return lambda q, h_: float(p.S[int(np.argmin(np.hypot(*(p.P - np.array(GM.dn(q, h_, GM.M))).T)))])
def north(h, up_, lo, le):
    W, G_, D = h.W, h.W.G, h.W.D; T, HL = GM.HT, GM.HL; s_ = marks_(lo); uj = float(np.hypot(*(np.array(GM.NEC) - np.array(GM.LJ)))); W_ = M(*WHT2); cj = s_((962, 731), 20.5); ce = s_((866, 706), 20.3)
    # 윗벽(옥상 마당 위): 동쪽은 잿빛 판이 섞인 판벽, 안마당 모퉁이 위쪽은 세 줄 유리
    m0, m1 = 82., 108.; uu = up_.us(uj, up_.L, 2.2, (m0, m1)); hb = lambda u: HL - .2 if u < 100 else float(np.interp(u, (100, 112, 118, 124), (20.3, 19.4, 16.5, 11.2)))
    for a, b in zip(uu, uu[1:]):
        if m0 - .01 <= a and b <= m1 + .01: up_.q4(G_, a, b, (0, hb(a)), (0, hb(b)), (0, 21.2), (0, 21.2), W_); up_.q4(G_, a, b, (0, 26.4), (0, 26.4), (0, T), (0, T), W_); [up_.glass(h, a, b, -.3, 21.2 + 1.74 * k, 21.2 + 1.74 * (k + 1), 2, GLD, ch=1.7) for k in range(3)]; [up_.q4(D, a, b, (-.3, y), (-.3, y), (.05, y), (.05, y), W_) for y in (21.2, 22.94, 24.68)]; up_.q4(D, a, b, (.05, 26.4), (.05, 26.4), (-.3, 26.4), (-.3, 26.4), W_)
        else: up_.q4(G_, a, b, (0, hb(a)), (0, hb(b)), (0, T), (0, T), M(*WHT))
    patch(h, up_, uj + .5, 66., HL + 1.5, T - .6, 7, .24, ((13., 32., 26.5, 30.), (29., 35., 21., 24.5), (40., 43., 21., 24.))); patch(h, up_, .3, uj - .2, 18.4, 21., 8, .2); patch(h, up_, 126., up_.L - .5, 14., T - .6, 9, .05)
    for k, c in enumerate("국립인천해양박물관"): u = 17.6 + 1.42 * k; f = up_.frame(u); W.sign(f, 0, Y + 28.1, .06, 1.9, 2.3, c, (WHT[0], "#2a6fb0"), bare=True)
    f = up_.frame(31.6); f.box(D, -2.2, 2.2, Y + 22.3, Y + 23.7, .02, .06, PL("#aab4b8"), skip="b"); [f.box(D, a, a + .06, Y + 22.3, Y + 23.7, .06, .09, PL("#7f8b90"), skip="b") for a in np.arange(-2.2, 2.15, .36)]; f = up_.frame(41.5); f.box(D, -.55, .55, Y + HL, Y + HL + 2.4, .02, .08, PL("#3f4a50"), skip="b"); f = up_.frame(8.); f.box(D, -.4, .4, Y + 21.6, Y + 22.8, .02, .09, PL("#c9a84a"), skip="b")
    for u, y, w in ((124.6, 26.8, 1.3), (137.2, 26.8, 1.3), (147., 21.8, .45)): f = up_.frame(u); f.box(D, -w, w, Y + y, Y + y + (1. if w < 1 else .7), .02, .08, PL("#3f4a50" if w < 1 else "#9fb0b6"), skip="b")
    # 아랫벽: 가로 띠 일곱 줄. 서쪽으로 갈수록 어두운 유리가 벌어지고, 안마당을 돌아 서쪽 팔로 가며 낮아져요
    K = 8; yl = lambda k, u: HS_ + .3 + (LT(lo, u) - HS_ - .3) * k / K; g0, g1 = 46., lo.S[int(np.argmin(np.hypot(*(lo.P - np.array(GM.TRS[1][1])).T)))] - 2.; uA = s_((877, 617), 9.2)
    gL = lambda k: g0 + .55 * (K - 1 - k); gl = lambda k, u: 0. if k > 6 else 1.06 * min(1., max(0., (u - gL(k)) / 1.2), max(0., (g1 + .5 * k - u) / 4.)); more = [gL(k) for k in range(7)] + [gL(k) + 1.2 for k in range(7)] + [g1 + .5 * k for k in range(7)] + [g1 + .5 * k - 4. for k in range(7)]
    dep = lambda u: .36 * (1 - ss(uA - 12., uA, u)); bands(h, lo, lo.us(0, uA, 1.5, more), yl, K, gl, dep, white=WHT); uu = lo.us(0, uA, 1.5)
    for a, b in zip(uu, uu[1:]): la, lb = LT(lo, a), LT(lo, b); lo.q4(G_, a, b, (0, la), (0, lb), (0, la + .5), (0, lb + .5), W_); lo.q4(D, a, b, (-.25, la + .5), (-.25, lb + .5), (-.25, la), (-.25, lb), W_); lo.q4(D, a, b, (0, la + .5), (0, lb + .5), (-.25, la + .5), (-.25, lb + .5), W_)
    # 옥상 마당 바닥(짙은 나무 마루)과 흙 심은 두 자리
    a_ = s_((868, 645), 17.5); ter = Pg([GM.LJ] + [tuple(lo.xz(u, -.2)) for u in lo.us(0, cj, 2.)] + [tuple(up_.xz(u)) for u in up_.us(uj, 80., 2.)[::-1]]).buffer(0); flat3(G_, ter, HL - .25, M("#5f666a", "stucco"))
    uc = lo.us(cj - .5, uA, 1.4)
    for a, b in zip(uc, uc[1:]):                                                                                  # 안마당 모퉁이의 턱: 아랫벽 위에서 윗벽까지 비스듬히(서쪽 팔로 가며 좁아져요)
        q = [np.array(shapely.ops.nearest_points(LineString(up_.P), Point(*lo.xz(u)))[0].coords[0]) for u in (a, b)]; v_ = [float(LineString(up_.P).project(Point(*x))) for x in q]; y_ = [max(LT(lo, u) + .02, hb(v)) for u, v in zip((a, b), v_)]; A = [lo.v(a, -.25, LT(lo, a) + .45), lo.v(b, -.25, LT(lo, b) + .45), V(q[1][0], Y + y_[1], q[1][1]), V(q[0][0], Y + y_[0], q[0][1])]; A = A if lo.sg > 0 else A[::-1]; G_.quad(*A, M(*WHT))
    for pl in (GM.SKY1, GM.SKY2): flat3(D, pl, HL + .05, PL("#3f4245")); flat3(D, Pg(pl).buffer(-.35), HL + .12, M("#5f4f3a", "stucco")); wallR(D, pl, HL - .3, HL + .06, PL("#3f4245"))
    f0 = [tuple(lo.xz(u, -.12)) for u in lo.us(1., cj, 2.)]; [D.beam(V(a[0], Y + HL + 1.2, a[1]), V(b[0], Y + HL + 1.2, b[1]), .05, .05, PL("#3f474b")) for a, b in zip(f0, f0[1:])]; [D.beam(V(a[0], Y + HL + .4, a[1]), V(a[0], Y + HL + 1.2, a[1]), .05, .05, PL("#3f474b")) for a in f0]
    # 길게 난 띠창과 창살 창 짝
    ub = lo.us(13., 41.5, 2.); [lo.glass(h, a, b, .1, 14.5, 15.8, 2, "#2c3c44", ch=1.3, sash="black") for a, b in zip(ub, ub[1:])]
    for u, y in ((26., 10.), (26., 8.2), (34., 10.), (34., 8.2), (42., 10.6), (42., 8.8), (3.4, 11.), (3.4, 9.)): f = lo.frame(u) if u > 5 else le.frame(5.); f.box(D, -1.5, 1.5, Y + y, Y + y + 1., .06, .1, PL("#93a0a6"), skip="b"); [f.box(D, -1.5, 1.5, Y + y + .12 + .18 * k, Y + y + .17 + .18 * k, .1, .13, PL("#7a878d"), skip="b") for k in range(5)]
    f = lo.frame(37.6); f.box(D, -.35, .35, Y + 8.2, Y + 9.2, .06, .13, PL("#3f4a50"), skip="b")
    # 북쪽 덩이 동쪽 끝(떠 있는 벽)과 밑의 벽
    wallp_(h, le, 0, le.L, HS_, HL + .5, WHT); patch(h, le, .2, le.L - .2, HS_ + .4, HL - .4, 12, .14); uk = [0.] + lo.us(4., g0 - 3., 3.); [lo.q4(G_, a, b, (-.25, -.5), (-.25, -.5), (-.25, HS_ + .35), (-.25, HS_ + .35), M("#dfe2e1", "plain")) for a, b in zip(uk[1:], uk[2:])]; fn = lo.us(4., g0 - 3., 4.); [fence_(h, tuple(lo.xz(a, -.2)), tuple(lo.xz(b, -.2)), Y - .5, Y + 4) for a, b in zip(fn, fn[1:])]
def wallR(m, P, y0, y1, c):
    """닫힌 고리의 바깥벽"""
    r = np.array(shapely.geometry.polygon.orient(Pg(P), -1).exterior.coords); [m.quad(V(b[0], Y + y0, b[1]), V(a[0], Y + y0, a[1]), V(a[0], Y + y1, a[1]), V(b[0], Y + y1, b[1]), c) for a, b in zip(r, r[1:])]; [m.quad(V(a[0], Y + y0, a[1]), V(b[0], Y + y0, b[1]), V(b[0], Y + y1, b[1]), V(a[0], Y + y1, a[1]), c) for a, b in zip(r, r[1:])]
# ── 서쪽 팔: 밑벽과 누운 유리, 북쪽 끝 벽, 낮은 별채
def west(h, up_, lo, nw, an, aw, sea_):
    W, G_, D = h.W, h.W.G, h.W.D; s_ = marks_(lo); W_ = M(*WHT2); uA = s_((877, 617), 9.2); uE = lo.L; HX = GM.HX; hl = lambda u: LT(lo, u); UL = LineString(up_.P)
    uN = float(s_((877, 400), 7.8)); uu = lo.us(uA, uE, 1.8, (uN,)); g_ = []
    for a, b in zip(uu, uu[1:]):
        lo.q4(G_, a, b, (0, -.5), (0, -.5), (0, hl(a) + .25), (0, hl(b) + .25), M(*WHT))
        if b <= uN + .01:                                                                                         # 누운 유리 띠: 밑벽 위에서 윗벽 밑으로
            q = [np.array(UL.interpolate(UL.project(Point(*lo.xz(u)))).coords[0]) for u in (a, b)]; A = [lo.v(a, -.3, hl(a) + .2), lo.v(b, -.3, hl(b) + .2), V(q[1][0], Y + 11.4, q[1][1]), V(q[0][0], Y + 11.4, q[0][1])]; A = A if lo.sg > 0 else A[::-1]; G_.quad(*A, M("#3b6674", "plain")); g_.append((a, b, q)); lo.q4(D, a, b, (0, hl(a) + .25), (0, hl(b) + .25), (-.35, hl(a) + .25), (-.35, hl(b) + .25), W_)
            for t in np.linspace(0, 1, 3)[:2]: u = a + (b - a) * t; e = q[0] + (q[1] - q[0]) * t; D.beam(lo.v(u, -.3, hl(u) + .24), V(e[0], Y + 11.44, e[1]), .06, .06, PL("#c9d0d2"))
            for t in (.34, .67): c = [lo.v(u, -.3, hl(u) + .24) * (1 - t) + V(e[0], Y + 11.44, e[1]) * t for u, e in zip((a, b), q)]; D.beam(c[0], c[1], .05, .05, PL("#c9d0d2"))
    fn = lo.us(uA - 6., uE, 4.); [fence_(h, tuple(lo.xz(a, .02)), tuple(lo.xz(b, .02)), Y - .5, Y + 4) for a, b in zip(fn, fn[1:])]
    u0, u1 = uA - 5., uA + 17.; uu = lo.us(u0, u1, 1.9)                                                                # 1층 큰 유리: 북쪽 끝이 비스듬해요
    for j in range(3):                                                                                            # 줄마다 끝이 비스듬히 잘려요
        ya, yb_ = .15 + 1.6 * j, 1.72 + 1.6 * j; ut, ub_ = u1 - .55 * yb_, u1 - .55 * ya; uw = lo.us(u0, ut, 1.9); [lo.glass(h, a, b, .05, ya, yb_, 2, GLD, ch=1.55, near=True) for a, b in zip(uw, uw[1:])]; q = [lo.v(ut, .05, ya), lo.v(ub_, .05, ya), lo.v(ut, .05, yb_)]; G_.tri(*(q if lo.sg > 0 else q[::-1]), M("#3c4f56", "plain"))
    D.beam(lo.v(u1, .06, .1), lo.v(u1 - .55 * 5., .06, 5.), .14, .14, PL("#dfe3e4"))
    for u, y in ((uA + 24., 4.6), (uA + 33., 4.8)): f = lo.frame(min(uE - 2, u)); f.box(D, -1.3, 1.3, Y + y, Y + y + .75, .02, .06, PL("#9fb0b6"), skip="b"); [f.box(D, a, a + .05, Y + y, Y + y + .75, .06, .09, PL("#7a878d"), skip="b") for a in np.arange(-1.3, 1.3, .3)]
    f = lo.frame(uE - 1.9); f.box(D, -.6, .6, Y, Y + 2.2, .02, .08, PL("#8f989c"), skip="b")
    # 별채: 옥상 마당(10 m)과 낮은 난간벽
    nA = NORTHJ = np.array(GM.NORTHW); L_ = math.dist(*nA); t = (nA[1] - nA[0]) / L_; nn = nw.N[0]; ja = nA[0] + t * float((np.array(GM.ANXS_) - nA[0]) @ t); wallp_(h, an, 0, an.L, -.5, HX + .5); wallp_(h, aw, 0, aw.L, -.5, HX + .5); [fence_(h, tuple(q.xz(0, .02)), tuple(q.xz(q.L, .02)), Y - .5, Y + 4) for q in (an, aw)]; patch(h, an, .3, an.L - .3, .6, HX, 14, .06)
    roofp = Pg([GM.ANXN, GM.ANXS_, tuple(ja), tuple(nA[1])] + [tuple(lo.xz(u, -.05)) for u in lo.us(uN, uE, 3.)]).buffer(0); flat3(G_, roofp, HX - .2, M("#d3d5d3", "stucco")); flat3(D, GM.ANXP, HX + .25, PL("#3f4245")); flat3(D, Pg(GM.ANXP).buffer(-.5), HX + .32, M("#5f5a3a", "stucco")); wallR(D, GM.ANXP, HX - .3, HX + .26, PL("#3f4245"))
    for q in (an, aw): q.q4(D, 0, q.L, (-.25, HX + .5), (-.25, HX + .5), (-.25, HX - .2), (-.25, HX - .2), W_); q.q4(D, 0, q.L, (0, HX + .5), (0, HX + .5), (-.25, HX + .5), (-.25, HX + .5), W_)
    wallp_(h, nw, 0, nw.L, -.5, GM.HT); patch(h, nw, .4, nw.L - .4, 12., GM.HT - .6, 15, .06); [fence_(h, tuple(nw.xz(0, .02)), tuple(nw.xz(nw.L, .02)), Y - .5, Y + 4)]
    for u, y, w in ((nw.L * .78, 24.4, 1.5), (nw.L * .9, 20.6, 1.2), (nw.L * .35, 18.4, .5)): f = nw.frame(u if nw.sg > 0 else u); f.box(D, -w, w, Y + y, Y + y + (.7 if w > 1 else 1.), .02, .08, PL("#4a5a62"), skip="b")
# ── 밑을 지나는 길과 속이 찬 밑층
def under(h, sea_, ew, up_, lo, le):
    W, G_, D = h.W, h.W.G, h.W.D; s_ = marks_(lo); W_ = M(*WHT2); g1 = s_((958, 730), 20.5); a0 = s_((866, 706), 20.3); SF = M("#cfeaff", "wpanel")
    # 밑 천장: 박물관 바닥 모양에서 속이 찬 밑층을 뺀 만큼
    full = Pg(list(map(tuple, sea_.P)) + list(map(tuple, ew.P)) + list(map(tuple, up_.P))).buffer(0); inn = Pg([tuple(sea_.xz(u, -2.2)) for u in sea_.us(42., 94., 2.)] + [tuple(lo.xz(u)) for u in lo.us(g1 - 10., a0 + 8., 2.)]).buffer(0); flat3(G_, inn, HS_ + .05, SF, False); wallL = lambda a, b, y0, y1, c: (lambda f, L: f.box(G_, -L / 2, L / 2, Y + y0, Y + y1, -.15, .15, c, skip=""))(Fr(tuple((np.array(a) + b) / 2), (np.array(b) - a) / math.dist(a, b)), math.dist(a, b))
    up2 = lo.us(g1 - 10., a0 + 8., 1.5); [lo.q4(G_, a, b, (-.3, HS_ + .05), (-.3, HS_ + .05), (.08, HS_ + .3), (.08, HS_ + .3), W_) for a, b in zip(up2, up2[1:])]
    WA = [tuple(sea_.xz(53., -2.6)), tuple(lo.xz(a0 + 5., -.4)), tuple(lo.xz(a0 + 12.))]; EA = [tuple(sea_.xz(85.5, -2.6)), tuple(lo.xz(g1 + 1.5, -2.2)), tuple(lo.xz(g1 - 6., -2.2)), tuple(lo.xz(43., -.25))]
    for q, c in ((WA, W_), (EA, W_)): [(wallL(a, b, -.4, HS_ + .1, c), fence_(h, a, b, Y - .5, Y + 4)) for a, b in zip(q, q[1:])]
    def panes(a, b, side, n, rows=2, z=.18, col=GLD):
        a, b = np.array(a), np.array(b); L = math.dist(a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t, np.array((-t[1], t[0])) * side); p = Path([tuple(a), tuple(b)], tuple((a + b) / 2 + np.array((-t[1], t[0])) * side * 5)); hh = (HS_ - .35) / rows; [p.glass(h, .2, L - .2, z, .15 + hh * k, .1 + hh * (k + 1), n, col, ch=hh) for k in range(rows)]; return p
    sd = lambda a, b: 1 if (np.array((-900., 700.)) * 0 + np.array(inn.representative_point().coords[0]) - a) @ np.array((-(b[1] - a[1]), b[0] - a[0])) > 0 else -1
    p = panes(EA[0], EA[1], sd(np.array(EA[0]), np.array(EA[1])), 12); f = p.frame(p.L * .62); [f.box(D, a, b, Y + .05, Y + 2.7, .2, .3, PL("#dfe4e5"), skip="b") for a, b in ((-3.1, -2.95), (-.08, .08), (2.95, 3.1))]; f.box(D, -3.1, 3.1, Y + 2.7, Y + 2.95, .2, .5, PL("#dfe4e5"), skip=""); panes(EA[1], EA[2], sd(np.array(EA[2]), np.array(EA[1])) * -1 if False else (1 if (np.array((-900., 655.)) - EA[1]) @ np.array((-(EA[2][1] - EA[1][1]), EA[2][0] - EA[1][0])) > 0 else -1), 5); panes(EA[2], EA[3], 1 if (np.array((-900., 655.)) - EA[2]) @ np.array((-(EA[3][1] - EA[2][1]), EA[3][0] - EA[2][0])) > 0 else -1, 10)
    a, b = np.array(WA[0]), np.array(WA[1]); panes(a, a + (b - a) * .34, sd(a, b), 4)
    for u in (58., 65.5, 73., 80.5): x, z = sea_.xz(u, -3.4); cone_(G_, x, z, Y - .3, .42, .42, HS_ + .4, M("#d9dcda", "plain"), n=16); W.fences.append([round(float(x), 2), round(float(z), 2), .45, Y - .5, Y + 4])
    # 동쪽: 기둥만 서고 차가 드나드는 밑층
    uj = float(np.hypot(*(np.array(GM.NEC) - np.array(GM.LJ)))); wE = [tuple(sea_.xz(151., -.9)), tuple(lo.xz(4., -4.5) if False else np.array(GM.LJ) + (np.array(GM.LO[0]) - GM.LJ) * .0 + np.array((-6., .0))), tuple(np.array(GM.LO[0]) + np.array((-4.4, .9)))]
    [(wallL(a, b, -.4, HS_ + .1, M("#b9bcbb", "stucco")), fence_(h, a, b, Y - .5, Y + 4)) for a, b in zip(wE, wE[1:])]; fence_(h, wE[-1], tuple(lo.xz(4., -.2)), Y - .5, Y + 4)
    so = full.union(Pg([GM.LJ, GM.LO[0]] + [tuple(lo.xz(u, -.2)) for u in lo.us(0, 8., 2.)] + [tuple(up_.xz(uj + 8.))]).buffer(0)).intersection(Pg([wE[0], tuple(np.array(wE[0]) + (0, 20.)), (-800., 740.), (-800., 640.), (-854., 640.), wE[2], wE[1]]).buffer(0)); flat3(G_, so, HS_ + .02, M("#cfeaff", "wpanel"), False); flat3(G_, so, GM.HK - .0, M("#8f8f8a", "stucco"))
    f = (lambda a, b: Fr(tuple((np.array(a) + b) / 2), (np.array(b) - a) / math.dist(a, b)))(wE[1], wE[2]); [(f.box(D, u - 1.7, u + 1.7, Y, Y + 3.1, z0, z1, PL("#8f979a"), skip="")) for u in (.4,) for z0, z1 in ((-.2, .2),)]
    for x, z in ((-826.3, 705.0), (-830.2, 694.), (-834.3, 682.5), (-838.8, 676.6), (-840., 690.), (-838., 702.), (-848.4, 661.6)): cone_(G_, x, z, Y - .3, .36, .36, HS_ + .4, M("#e3e5e3", "plain"), n=14); W.fences.append([round(x, 2), round(z, 2), .4, Y - .5, Y + 4])
    for t in (.06, .36, .68, .965): q = ew.xz(ew.L * t, -.5); cone_(G_, q[0], q[1], Y + GM.HK - .1, .3, .3, GM.HU - GM.HK + .2, M("#e3e5e3", "plain"), n=12)
    q = up_.xz(4.6, -.5); cone_(G_, q[0], q[1], Y + GM.HK - .1, .3, .3, GM.HU - GM.HK + .2, M("#e3e5e3", "plain"), n=12)
    bk = [tuple(sea_.xz(sea_.L - 5.5, -1.5)), tuple(ew.xz(ew.L * .2, -7.)), tuple(ew.xz(ew.L * .8, -7.)), tuple(up_.xz(5.2, -1.2)), tuple(up_.xz(uj + .3, -1.2))]; uf = Pg([tuple(q) for q in sea_.P[sea_.S > 150.]] + [tuple(q) for q in ew.P] + [tuple(up_.xz(u)) for u in (.1, 5., uj)] + [tuple(up_.xz(uj, -12.))]).buffer(0); flat3(G_, uf, GM.HU + .02, M("#cfeaff", "wpanel"), False)
    for a, b in zip(bk, bk[1:]): P_ = Path([a, b], tuple(np.array(GM.EASTW).mean(0) + (20., -8.))); [P_.glass(h, .02, P_.L - .02, 0., GM.HK + .05 + 1.9 * k, GM.HK + 1.9 * (k + 1), max(1, round(P_.L / 1.5)), "#33505c", ch=1.9) for k in (0, 1)]
    # 걷지 못하는 속
    cW = Pg([tuple(sea_.xz(u, -1.)) for u in sea_.us(0, 44., 3.)] + [tuple(sea_.xz(53., -2.8))] + WA[1:] + [tuple(lo.xz(u, -.2)) for u in lo.us(a0 + 13., lo.L, 3.)] + [GM.ANXN, GM.ANXS_]).buffer(0); cE = Pg([tuple(sea_.xz(u, -1.1 if u > 91 else -2.8)) for u in sea_.us(85.5, 150.5, 3.)] + wE[1:] + [tuple(lo.xz(u, -.3)) for u in lo.us(4., 43., 3.)] + EA[::-1]).buffer(0)
    for c_ in (cW, cE):
        for g in polys(c_): W.raster.append((np.array(g.exterior.coords), Y + HS_)); W.inside[len(W.raster) - 1] = Y
    W.raster.append((np.array(full.exterior.coords), Y + 24.)) if False else None
# ── 지붕과 쇠다리
def roof(h, sea_, ew, up_, nw, lo):
    W, G_, D = h.W, h.W.G, h.W.D; T = GM.HT; full = Pg(list(map(tuple, sea_.P)) + list(map(tuple, ew.P)) + list(map(tuple, up_.P))).buffer(0); W_ = M(*WHT2); inn = full.buffer(-.55, join_style=2); flat3(G_, inn, T - .9, M("#c9ccc9", "stucco")); flat3(G_, full.difference(inn), T, W_)
    for g in polys(inn): r = np.array(shapely.geometry.polygon.orient(g, 1).exterior.coords); [G_.quad(V(a[0], Y + T, a[1]), V(b[0], Y + T, b[1]), V(b[0], Y + T - .9, b[1]), V(a[0], Y + T - .9, a[1]), W_) for a, b in zip(r, r[1:])]; [G_.quad(V(b[0], Y + T, b[1]), V(a[0], Y + T, a[1]), V(a[0], Y + T - .9, a[1]), V(b[0], Y + T - .9, b[1]), W_) for a, b in zip(r, r[1:])]
    for P, u_ in ((GM.SOLE, np.array((.995, .04))), (GM.SOLW, np.array((.13, .99)))):                                    # 태양빛판 줄
        P = Pg(P).buffer(0).intersection(full.buffer(-2.2)); n = np.array((-u_[1], u_[0])); c = np.array(P.centroid.coords[0]); k = -40.
        while k < 40.:
            s_ = P.intersection(Pg([c + n * k - u_ * 90, c + n * k + u_ * 90, c + n * (k + 1.72) + u_ * 90, c + n * (k + 1.72) - u_ * 90]).buffer(0))
            for g in polys(s_):
                if g.area < 3: continue
                v = np.array(g.exterior.coords) - c; a, b = (v @ u_).min(), (v @ u_).max(); q = [c + u_ * a + n * (k + .05), c + u_ * b + n * (k + .05), c + u_ * b + n * (k + 1.67), c + u_ * a + n * (k + 1.67)]; z_ = [q[i][1] for i in range(4)]; zz = [T - .25 - .25 * (1 if (q[i] - c) @ n - k > .9 else 0) * (1 if n[1] > 0 else -1) for i in range(4)]; V_ = [V(q[i][0], Y + zz[i] - .05, q[i][1]) for i in range(4)]; G_.quad(*(V_ if np.cross(V_[1] - V_[0], V_[2] - V_[0])[1] > 0 else V_[::-1]), M("#26374a", "plain")); m = int((b - a) / 1.05)
                for j in range(1, m): e = a + (b - a) * j / m; p0, p1 = c + u_ * e + n * (k + .05), c + u_ * e + n * (k + 1.67); D.beam(V(p0[0], Y + zz[0] - .03, p0[1]), V(p1[0], Y + zz[2] - .03, p1[1]), .035, .02, PL("#8fa0ae"))
            k += 1.9
    bx = lambda x, z, w, d, y, hh, c, yaw=0., m="plain": (lambda f: f.box(G_, -w / 2, w / 2, Y + y, Y + y + hh, -d / 2, d / 2, M(c, m), skip=""))(Fr((x, z), np.array((math.cos(yaw), math.sin(yaw)))))
    for i in range(11): u = 66. + 3.1 * i; q = sea_.xz(u, -5.4); t = sea_.xz(u + .5) - sea_.xz(u - .5); a = math.atan2(t[1], t[0]); bx(q[0], q[1], 2.6, 1.9, T - .9, 1.9, "#d3d6d6", a); cone_(D, q[0], q[1], Y + T + 1., .7, .7, .12, PL("#5f666a"), n=14)
    bx(-945.2, 683.6, 7.2, 7.4, T - .9, 4.4, "#eceeee"); bx(-948.6, 679.2, 3.4, 4.2, T - .9, 3.0, "#e3e6e6"); [bx(x, z, 3.0, 2.6, T - .9, 2.9, "#dfe2e2", -.5) for x, z in ((-936.6, 687.4), (-933.0, 690.0))]; bx(-939.2, 679.4, 3.2, 2.2, T - .9, 2.0, "#cfd3d3")
    cone_(D, -902.9, 712.5, Y + T - .95, .1, .07, 3.65, PL("#eceeee"), n=8); ball3(D, -902.9, Y + T + 3.1, 712.5, .42, "#f2f4f4")
    # 안마당을 가로지르는 흰 삼각 뼈대 다리 둘
    for a, b in GM.TRS:
        a, b = np.array(a), np.array(b); t = (b - a) / math.dist(a, b); a, b = a - t * 1.5, b + t * 1.2; L = math.dist(a, b); f = Fr(tuple((a + b) / 2), t); c = M("#eef0f0", "plain"); y0 = 14.9; tb = lambda m, p, q, w: m.beam(p, q, w, w, c); tb(G_, f.p(-L / 2, Y + y0, 0), f.p(L / 2, Y + y0, 0), .3); [tb(G_, f.p(-L / 2, Y + y0 + 1.5, z), f.p(L / 2, Y + y0 + 1.5, z), .26) for z in (-.75, .75)]; n = int(L / 1.5)
        for k in range(n): u0, u1, um = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n, -L / 2 + L * (k + .5) / n; [(tb(D, f.p(u0, Y + y0, 0), f.p(um, Y + y0 + 1.5, z), .11), tb(D, f.p(um, Y + y0 + 1.5, z), f.p(u1, Y + y0, 0), .11)) for z in (-.75, .75)]; tb(D, f.p(um, Y + y0 + 1.5, -.75), f.p(um, Y + y0 + 1.5, .75), .1)
