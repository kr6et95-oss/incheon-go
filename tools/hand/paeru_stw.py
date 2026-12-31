"""인천역 앞 구역의 서쪽: 1960년 역 건물, 유리 역사, 앞마당의 기관차·화단·사진판, 버스 쉼터. (2026-12-31)"""
from cnkit import *
import paeru_st_geo as G8
from paeru_china9 import LR, wallp, pane
from paeru_jayu1 import fence_
bx = lambda a, b, c, d: sbox(min(a, c), min(b, d), max(a, c), max(b, d))
from market_kit import LIT
from glbkit import tagged
def frame(A, B):
    """바깥(동쪽)에서 볼 때 왼쪽 끝 A(남쪽) → 오른쪽 끝 B(북쪽)"""
    A, B = np.array(A, float), np.array(B, float); L = float(np.hypot(*(B - A))); t = (B - A) / L; return Fr(A, t, np.array([-t[1], t[0]])), L
def station(h):
    """흰 2층 역 건물: 위층은 세로 살 사이 긴 창 띠, 얕은 쇠지붕과 파란 큰 글자. 아래층은 편의점·역 들머리"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; y0 = .14; wh, wh2, rf = M("#e9e7e1", "stucco"), M("#dedcd5", "stucco"), M("#b9bfc2", "rib"); f, L = frame(G8.MAIN_A, G8.MAIN_B); dp = 8.6; q = lambda x, z: f.uv(x, z); H = 8.0
    wallp(h, [q(0, 0), q(L, 0), q(L, -dp), q(0, -dp)], y0 - .4, H, wh)
    for (a, b), (ya, yb) in (((.55, -4.3), (H - .02, H + 1.15)), ((-4.3, -dp - .4), (H + 1.15, H - .02))): f.quad(G, [(-.4, ya, a), (L + .4, ya, a), (L + .4, yb, b), (-.4, yb, b)], rf)
    f.box(G, -.4, L + .4, H - .26, H - .02, -.05, .55, M("#cfd1cf", "stucco"), skip=""); [G.tri(f.p(x, H - .02, .1), f.p(x, H - .02, -dp), f.p(x, H + 1.13, -4.3), wh) if s_ < 0 else G.tri(f.p(x, H - .02, -dp), f.p(x, H - .02, .1), f.p(x, H + 1.13, -4.3), wh) for x, s_ in ((0, -1), (L, 1))]
    # 위층 창 띠: 튀어나온 틀 안에 창 스물두 칸과 세로 살
    x0, x1, ya, yb = .35, 21.7, 4.35, 6.85; f.box(G, x0 - .2, x1 + .2, yb, yb + .24, .0, .45, wh2, skip="b"); f.box(G, x0 - .2, x1 + .2, ya - .28, ya, .0, .5, wh2, skip="b"); [f.box(G, *e, ya, yb, .0, .45, wh2, skip="b") for e in ((x0 - .2, x0), (x1, x1 + .2))]
    F.quad(q(x0, .04), q(x1, .04), ya, yb, M("#56656c", "plain"), "glass", n=30, ch=yb - ya, seed=5, sash="white"); n = 30; w = (x1 - x0) / n
    for i in range(n + 1): u = x0 + w * i; wd = .15 if i % 2 else .07; f.box(D, u - wd, u + wd, ya, yb, .04, .34 if i % 2 else .12, wh2 if i % 2 else PL("#e6e8e6"), skip="b")
    f.box(D, x0, x1, ya + .82, ya + .88, .04, .1, PL("#e6e8e6"), skip="b")
    # 아래층: 남쪽 문 · 편의점(보랏빛 띠) · 역 들머리(남색 띠) · 빈 벽
    f.box(G, .4, 13.6, 3.30, 3.44, .0, 1.15, M("#c9ccca", "stucco"), skip="")                                    # 긴 처마
    F.quad(q(.7, .03), q(2.5, .03), y0, 2.75, M("#8a9296", "plain"), "door", n=1, ch=2.5, seed=3, sash="silver"); pane(h, f, 2.9, 7.6, .5, 2.55, 4, "#6b7a82", "silver", k=7)
    f.box(D, 2.75, 7.75, 2.62, 3.22, .0, .22, PL("#7b7396"), skip="b"); W.sign(f, 5.5, 2.92, .24, 2.1, .34, "storyway", ("#7b7396", "#ffffff"), bare=True); [f.box(D, a, b, y0, 2.6, .0, .1, PL("#d9d5e6"), skip="b") for a, b in ((2.75, 2.92), (7.58, 7.75))]; f.box(D, 6.3, 7.5, .2, 1.2, .06, .1, PL("#6f6a9c"), skip="b")
    f.box(D, 7.95, 13.4, 2.62, 3.24, .0, .26, PL("#1f2a5c"), skip="b"); W.sign(f, 9.8, 2.94, .28, 1.5, .42, "인천", ("#1f2a5c", "#ffffff"), bare=True); W.sign(f, 11.15, 2.90, .28, 1.05, .22, "Incheon", ("#1f2a5c", "#ffffff"), bare=True); D_ = PL("#e8b81f"); W.sign(f, 12.75, 2.94, .28, .5, .46, "1", ("#f0c21f", "#1a1a1a"))
    F.quad(q(8.1, .03), q(13.3, .03), y0, 2.6, M("#23282c", "plain"), "shop", n=4, ch=2.46, seed=9, sash=2 + 8 * 5, opt=4); [f.box(D, u - .05, u + .05, y0, 2.6, .03, .13, PL("#9aa0a3"), skip="b") for u in (8.1, 9.5, 11.9, 13.3)]; W.shopglow += [[round(float(v), 2) for v in f.p(u, 2.3, .8)] for u in (5.2, 10.6)]
    for a, b, yb_, c in ((15.4, 16.4, 2.3, "#8f9598"), (18.2, 19.1, 2.2, "#b9bcba")): F.quad(q(a, .02), q(b, .02), y0, yb_, M(c, "plain"), "door", n=1, ch=2.1, seed=4, sash="silver")
    f.box(D, 20.6, 21.2, 1.3, 2.4, .0, .05, PL("#4f86c0"), skip="b"); f.box(D, 17.0, 17.6, 1.2, 1.9, .0, .05, PL("#e9e5da"), skip="b"); f.box(G, 13.6, L, y0 - .3, .55, .0, .06, M("#c3c1ba", "stucco"), skip="b"); [f.box(D, u - .05, u + .05, y0, H - .3, .02, .12, PL("#d5d6d2"), skip="b") for u in (14.3, 22.1)]
    # 지붕 위 글자
    fr = Fr(f.uv(9.6, -.7), f.t, f.n); st = PL("#8d9396"); [D.beam(fr.p(u, H + .1, 0), fr.p(u, H + 4.15, 0), .07, .07, st) for u in np.arange(-3.9, 4.0, 1.56)]; [D.beam(fr.p(u, H + .3, -1.8), fr.p(u, H + 2.4, 0), .05, .05, st) for u in (-3.9, -.78, 2.34)]; [D.beam(fr.p(-4.0, H + y, 0), fr.p(4.0, H + y, 0), .05, .05, st) for y in (1.05, 1.75, 3.9)]
    for u, t_ in ((-2.8, "인"), (0, "천"), (2.8, "역")): W.sign(fr, u, H + 2.95, .1, 3.0, 3.0, t_, ("#e9e7e1", "#1c4f9e"), bare=True)
    W.sign(fr, -1.15, H + 1.4, .1, 5.9, 1.05, "Incheon Station", ("#e9e7e1", "#1c4f9e"), bare=True); W.sign(fr, 2.85, H + 1.4, .1, 2.2, 1.0, "仁川驛", ("#e9e7e1", "#1c4f9e"), bare=True)
    # 북쪽 별채(낮은 흰 집, 창 둘)와 앞의 큰 느티나무, 남쪽 별채(관광안내소)
    fn, Ln = frame((-85.2, -54.6), (-83.8, -65.7)); qn = fn.uv; wallp(h, [qn(0, 0), qn(Ln, 0), qn(Ln, -7.6), qn(0, -7.6)], -.3, 4.3, wh, "#c3c4bf"); fn.box(G, -.1, Ln + .1, 4.3, 4.46, -7.7, .25, M("#cfd1cf", "stucco"), skip=""); [pane(h, fn, a, b, 1.35, 2.75, 2, "#5f6d72", "silver", k=3) for a, b in ((1.0, 2.9), (4.9, 6.4))]; fence_(h, qn(0, 0), qn(Ln, 0), -.5, 5)
    fs, Ls = frame((-90.7, -10.9), (-88.2, -29.4)); qs = fs.uv; wallp(h, [qs(0, 0), qs(Ls, 0), qs(Ls, -7.8), qs(0, -7.8)], -.3, 4.1, wh); fs.quad(G, [(-.35, 3.9, .75), (Ls, 3.9, .75), (Ls, 5.1, -4), (-.35, 5.1, -4)], rf); fs.quad(G, [(Ls, 4.1, -8), (-.35, 4.1, -8), (-.35, 5.1, -4), (Ls, 5.1, -4)], rf); fs.box(D, -.35, Ls, 3.74, 3.92, .6, .78, PL("#c5cac9"), skip=""); G.tri(fs.p(0, 4.0, -7.8), fs.p(0, 4.0, .1), fs.p(0, 5.05, -4), wh)
    pane(h, fs, 12.0, 13.4, 1.2, 2.6, 2, "#6b7a80", "silver"); F.quad(qs(14.4, .02), qs(15.3, .02), y0, 2.35, M("#9aa0a2", "plain"), "door", n=1, ch=2.2, seed=2, sash="silver"); fs.box(D, 5.0, 10.6, .2, 3.1, .0, .08, PL("#2f3538"), skip="b"); F.quad(qs(6.9, .1), qs(8.7, .1), y0, 2.6, M("#454d52", "plain"), "door", n=2, ch=2.45, seed=6, sash="black"); W.sign(fs, 6.0, 1.9, .1, .62, .62, "i", ("#2f3538", "#ffffff"), bare=True); W.sign(fs, 7.8, 2.88, .1, 3.2, .3, "인천역 관광안내소", ("#2f3538", "#f1f1ee"), bare=True)
    for u, c in ((-.0 + .5, "#2a4f96"), (1.6, "#d9dde0"), (2.6, "#cfe0ea"), (3.6, "#d9dde0"), (4.5, "#2a4f96")): fs.box(D, u - .44, u + .44, y0, 1.95, .05, .75, PL(c), skip=""); fs.box(D, u - .34, u + .34, .95, 1.75, .75, .77, LIT("#cfd8dc"), skip="b")                                  # 자판기와 무인 사물함
    for a, b, g in ((q(0, .1), q(L, .1), 0), (qs(0, .1), qs(Ls, .1), 0)): fence_(h, a, b, -.6, 6)
    fence_(h, q(L, .1), q(L, -3), -.6, 6); fence_(h, qs(0, .1), qs(0, -8), -.6, 6); fence_(h, q(0, .1), qs(Ls, .1), -.6, 6)
def glasswall(h, a, b, y0, yg, yl, yt, n, inside="#8fa3a8"):
    """유리 벽 한 칸: 돌 굽 · 유리(은빛 살) · 가로 살창 띠 · 알루미늄 판"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; f, L = frame(a, b); al = M("#c3c8ca", "panel"); F.quad(a, b, y0 - .5, y0 + .45, M("#b3afa6", "stone"), 0); F.quad(a, b, y0 + .45, yg, M(inside, "plain"), "glass", n=n, ch=yg - y0 - .45, seed=11, sash="silver"); f.box(D, 0, L, yg, yl, -.02, .02, PL("#83898c"), skip="lr"); [f.box(D, 0, L, y, y + .035, .02, .07, PL("#a9aeb1"), skip="") for y in np.arange(yg + .04, yl - .03, .09)]
    F.quad(a, b, yl, yt, al, 0); f.box(G, -.03, L + .03, yt, yt + .07, -.25, .06, M("#aeb4b6", "panel"), skip=""); [f.box(D, u - .012, u + .012, yl, yt, .0, .012, PL("#8f9597"), skip="") for u in np.arange(1.4, L - .3, 1.4)]
    for i in range(n + 1): u = L * i / n; f.box(D, u - .06, u + .06, y0, yl, -.05, .1, PL("#9aa0a3"), skip="b")
    f.box(D, 0, L, y0 + 2.3, y0 + 2.36, .0, .06, PL("#b4b9bb"), skip="b"); fence_(h, a, b, y0 - .5, y0 + 4); return f, L
def frost(h, a, b, y0, y1, c, col="#5b8894"):
    """젖빛 청록 유리판 벽: 판마다 조금씩 다른 빛깔과 가는 이음 줄. c: 건물 가운데"""
    D = h.W.D; a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); N = out_n(tuple(a), tuple(b))[0]; N = N if ((a + b) / 2 - c) @ N > 0 else -N; f = Fr((a + b) / 2, (b - a) / L, N); n = m = 3; R = np.random.default_rng(int(abs(a[0] * 7 + a[1] * 3)))
    if (np.array([N[1], -N[0]]) @ f.t) < 0: f = Fr((a + b) / 2, (a - b) / L, N)
    for i in range(n):
        for j in range(m): u0, u1, v0, v1 = -L / 2 + L * i / n + .025, -L / 2 + L * (i + 1) / n - .025, y0 + (y1 - y0) * j / m + .025, y0 + (y1 - y0) * (j + 1) / m - .025; f.box(D, u0, u1, v0, v1, .0, .03, shade(PL(col), R.uniform(0, .10)), skip="b")
    [f.box(D, u - .04, u + .04, y0, y1, .0, .05, PL("#8d9a9e"), skip="b") for u in (-L / 2 + .04, L / 2 - .04)]
def hall(h):
    """수인분당선 쪽 유리 역사: 비스듬한 어귀 → 길 쪽 앞면 → 푸른 유리 상자(엘리베이터) → 북쪽 낮은 유리 통로와 자전거 보관대"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; P = G8.HALL; y0 = .22; yg, yl, yt = 2.95, 3.55, 4.35
    ground = Polygon(P + [(-75.4, -88.0), (-75.8, -90.2), (-80.6, -90.2), (-80.9, -105.4), (-87.0, -106), (-91.7, -67.8)]).buffer(0); cap(G, ground.buffer(-.1), yt - .22, M("#d3d6d4", "panel")); [cap(D, bx(x, z, x + .05, z + 24), yt - .2, PL("#b9bebd")) for x in () for z in ()]; W.raster.append((np.array(ground.exterior.coords), yt)); W.inside[len(W.raster) - 1] = y0 + .3
    for (a, b), n in zip(zip(P, P[1:]), (2, 8, 3, 7)): glasswall(h, a, b, y0, yg, yl, yt, n)
    f, L = frame(P[1], P[2]); dk = PL("#2b3034"); f.box(D, 4.2, 7.4, y0, 2.6, .02, .1, dk, skip="b"); F.quad(f.uv(4.3, .11), f.uv(7.3, .11), y0, 2.5, M("#6f8086", "plain"), "door", n=2, ch=2.3, seed=8, sash="silver"); f.box(D, 4.0, 7.6, 2.62, 3.05, .0, .2, PL("#1f2a5c"), skip="b"); W.sign(f, 5.6, 2.84, .22, 1.0, .3, "인천", ("#1f2a5c", "#ffffff"), bare=True); W.sign(f, 6.75, 2.82, .22, .95, .2, "Incheon", ("#1f2a5c", "#ffffff"), bare=True)      # 역사 들머리
    f2, _ = frame(P[3], P[4]); W.shopglow += [[round(float(v), 2) for v in fr.p(u, 2.4, -.8)] for fr, us in ((f, (2, 6, 10)), (f2, (3, 8, 11))) for u in us]
    f2.box(D, 1.4, 1.75, y0 + .6, y0 + .8, .06, .1, PL("#2a4f9f"), skip="b")
    # 푸른 유리 상자(엘리베이터)
    bxp = [(-71.8, -88.1), (-71.8, -92.6), (-75.8, -92.6), (-75.8, -88.1)]; r = ring_cw(Polygon(bxp)); F_ = [(r[i], r[(i + 1) % 4]) for i in range(4)]; [(F.quad(p, q, y0 - .4, y0 + .5, M("#7f8284", "stone"), 0), F.quad(p, q, y0 + .5, 5.0, M("#41626d", "plain"), 0), frost(h, p, q, y0 + .5, 4.9, (-73.8, -90.35), "#4d7581"), fence_(h, p, q, y0 - .5, 5)) for p, q in F_]; cap(G, Polygon(bxp), 5.0, M("#8f9698", "panel"))
    fb = LR((-71.8, -88.1), (1, 0)); fb.box(D, -.03, 4.53, 4.9, 5.12, -.1, .06, PL("#aab0b2"), skip=""); fb.box(D, .0, 4.5, 2.35, 2.62, .01, .05, PL("#1f4fae"), skip="b"); W.sign(fb, 1.6, 2.485, .06, 1.9, .2, "수인·분당선 인천역", ("#1f4fae", "#ffffff"), bare=True); fn = LR((-71.8, -92.6), (0, -1)); fn.box(D, .0, 4.0, 2.35, 2.62, .01, .05, PL("#1f4fae"), skip="b"); F.quad(fb.uv(1.2, .05), fb.uv(2.6, .05), y0, 2.3, M("#4f6872", "plain"), "door", n=2, ch=2.1, seed=5, sash="silver")
    # 북쪽 유리 통로와 그 앞의 자전거 보관대(갈빛 지붕)
    Q = [(-75.8, -92.6), (-75.6, -106.0), (-80.4, -106.0)]; glasswall(h, Q[0], Q[1], y0 + .1, 3.0, 3.35, 4.0, 8); glasswall(h, Q[1], Q[2], y0 + .1, 3.0, 3.35, 4.0, 3); cap(G, bx(-80.6, -106, -75.7, -90), 3.9, M("#cfd3d2", "panel"))
    fk = LR((-73.0, -94.2), (1, 0)); g = lambda u: float(h.gy(*fk.uv(u, .8))); br = PL("#5b4f49"); Lk = 14.2; fk.quad(G, [(0, g(0) + 2.0, 1.5), (Lk, g(Lk) + 2.0, 1.5), (Lk, g(Lk) + 2.25, -.5), (0, g(0) + 2.25, -.5)], M("#6b5d55", "rib")); fk.quad(G, [(Lk, g(Lk) + 1.96, 1.5), (0, g(0) + 1.96, 1.5), (0, g(0) + 2.2, -.5), (Lk, g(Lk) + 2.2, -.5)], M("#4c423d", "plain")); fk.box(G, 0, Lk, g(0) - .3, g(Lk) + .95, -.55, -.42, M("#7a716b", "stucco"), skip="")
    for u in np.arange(0, Lk + .1, 2.84): D.beam(fk.p(u, g(u), -.35), fk.p(u, g(u) + 2.2, -.35), .07, .07, br); D.beam(fk.p(u, g(u) + 1.7, -.35), fk.p(u, g(u) + 2.05, 1.3), .05, .05, br)
    R = h.R
    for u in np.arange(.5, Lk - .3, .62):
        if R.ch(.78): x, z = fk.uv(u, .5); W.bicycle(x, z, float(h.gy(x, z)), fk.yaw() + math.pi / 2 + R.u(-.12, .12))
    fence_(h, fk.uv(0, 1.3), fk.uv(Lk, 1.3), .0, 2.5); [fence_(h, fk.uv(u, 1.3), fk.uv(u, -2.6), .0, 2.5) for u in (0, Lk)]; slats(h, (-73.2, -108.6), (-73.7, -111.9)); fence_(h, (-73.0, -108.4), (-73.2, -108.6), -.2, 3)
def slats(h, a, b, H=1.7):
    """어두운 널살 울타리와 안쪽 산울타리(정류장 북쪽)"""
    D = h.W.D; a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; n = int(L / .16); c = PL("#4a4340"); ga, gb = h.gy(*a), h.gy(*b)
    for i in range(n + 1): p = a + t * i * L / n; g = float(h.gy(*p)); D.beam(V(p[0], g, p[1]), V(p[0], g + H, p[1]), .10 if i % 14 else .14, .035 if i % 14 else .12, c)
    [D.beam(V(a[0], ga + y, a[1]), V(b[0], gb + y, b[1]), .05, .05, c) for y in (.25, H - .1)]; [bush_mark(D, a[0] + t[0] * u - .7, float(h.gy(*(a + t * u))) + .1, a[1] + t[1] * u, .75, "hedge", 1.5) for u in np.arange(.4, L, .8)]; fence_(h, a, b, min(ga, gb) - .4, max(ga, gb) + 2.5)
def plaza(h):
    """앞마당: 돌 기관차, 큰 느티나무와 돌 난간, 지하 계단의 유리 난간, 안내 매점, 사진판, 둥근 화단, 긴 의자"""
    W, G, D = h.W, h.W.G, h.W.D; g0 = lambda x, z: float(h.gy(x, z)); st, dk = M("#cfcabd", "stone"), M("#5b5a57", "stone")
    # 한국철도 탄생역 기관차: 낮은 검은 돌 받침 위의 흰 화강암 증기 기관차(앞이 북쪽), 쇠울타리
    f = Fr((-75.8, -48.5), np.array([0., -1.])); y = g0(-75.8, -48.5); f.box(G, -3.9, 3.9, y - .3, y + .42, -1.55, 1.55, dk, skip=""); f.box(G, -3.3, 3.2, y + .42, y + .66, -.95, .95, st, skip=""); b = y + .66
    f.box(G, -3.1, 2.9, b + .28, b + .5, -.62, .62, st, skip=""); ax = lambda x0, x1, yy, r, n=12: [G.quad(f.p(x0, yy + r * math.sin(a), r * math.cos(a)), f.p(x1, yy + r * math.sin(a), r * math.cos(a)), f.p(x1, yy + r * math.sin(c), r * math.cos(c)), f.p(x0, yy + r * math.sin(c), r * math.cos(c)), st) for a, c in ((2 * math.pi * i / n, 2 * math.pi * (i + 1) / n) for i in range(n))]
    ax(-.9, 2.5, b + 1.05, .52); [G.tri(f.p(x, b + 1.05, 0), f.p(x, b + 1.05 + .52 * math.sin(a), .52 * math.cos(a)), f.p(x, b + 1.05 + .52 * math.sin(c), .52 * math.cos(c)), st) if s_ > 0 else G.tri(f.p(x, b + 1.05, 0), f.p(x, b + 1.05 + .52 * math.sin(c), .52 * math.cos(c)), f.p(x, b + 1.05 + .52 * math.sin(a), .52 * math.cos(a)), st) for x, s_ in ((2.5, -1),) for a, c in ((2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12) for i in range(12))]
    f.box(G, -2.15, -.8, b + .5, b + 2.15, -.72, .72, st, skip=""); f.box(G, -2.3, -.65, b + 2.15, b + 2.28, -.84, .84, st, skip=""); [f.box(D, -1.75, -1.15, b + 1.3, b + 1.85, s_ * .73 - .005, s_ * .73 + .005, PL("#7f7c74"), skip="") for s_ in (-1, 1)]; f.box(G, -3.2, -2.2, b + .5, b + 1.25, -.66, .66, st, skip="")
    for x, r, hh in ((2.05, .17, 1.05), (.55, .2, .42), (1.3, .13, .34)): q = f.uv(x, 0); cone_(G, *q, b + 1.5, r, r * (1.25 if hh > 1 else .8), hh, st, n=10)
    for x, r in ((-2.7, .3), (-1.5, .42), (-.35, .42), (.85, .42), (2.1, .3)): [W.disc(G, Fr(f.uv(0, 0), f.t * s_, f.n * s_), x * s_, b + r, .74, r, M("#bfb9ab", "stone"), 14) for s_ in (-1, 1)]
    c4 = [f.uv(*v) for v in ((-3.7, -1.4), (3.7, -1.4), (3.7, 1.4), (-3.7, 1.4))]; [h.rail([c4[i], c4[(i + 1) % 4]], .62, "#2c2e30", 1.2, 2, .035, block=False, y=lambda q: y + .42) for i in range(4)]; c5 = [f.uv(*v) for v in ((-3.9, -1.55), (3.9, -1.55), (3.9, 1.55), (-3.9, 1.55))]; [fence_(h, c5[i], c5[(i + 1) % 4], y - .4, y + 1.6) for i in range(4)]
    W.sign(Fr(f.uv(-2.6, 1.57), f.t, f.n), 0, y + .2, .0, 1.5, .26, "한국철도 탄생역", ("#5b5a57", "#efeade"), bare=True)
    # 별채 앞 큰 느티나무와 나무 난간
    tx, tz = -79.2, -60.6; h.tree(tx, tz, 7.6, "zelkova"); yb = g0(tx, tz); q = [(tx + 3.1 * math.cos(a), tz + 2.3 * math.sin(a)) for a in np.linspace(-1.9, 1.9, 9)]; [(D.beam(V(a[0], yb + v, a[1]), V(b_[0], yb + v, b_[1]), .09, .07, PL("#a79a86")), D.beam(V(a[0], yb, a[1]), V(a[0], yb + .95, a[1]), .1, .1, PL("#9b8e7a")), fence_(h, a, b_, yb - .3, yb + 1.2)) for a, b_ in zip(q, q[1:]) for v in (.5, .88)]
    # 지하로 내려가는 계단: 콘크리트 턱과 유리 난간
    r = bx(-78.0, -69.4, -74.4, -64.2); c = list(r.exterior.coords)[:-1]; yb = g0(-76, -67)
    for a, b_ in zip(c, c[1:] + c[:1]):
        a, b_ = np.array(a), np.array(b_); t = (b_ - a) / np.hypot(*(b_ - a)); n = np.array([t[1], -t[0]]); fr = Fr(a, t, n if (Point(*(a + b_) / 2 + n).distance(r) > .5) else -n); L = float(np.hypot(*(b_ - a))); fr.box(G, -.1, L + .1, yb - .2, yb + .55, -.16, .16, M("#b9b5ab", "stucco"), skip=""); h.W.F.quad(tuple(a + n * .02), tuple(b_ + n * .02), yb + .55, yb + 1.65, M("#a9c0c4", "plain"), "glass", n=max(1, round(L / 1.2)), ch=1.1, seed=3, sash="silver"); h.W.F.quad(tuple(b_ - n * .02), tuple(a - n * .02), yb + .55, yb + 1.65, M("#a9c0c4", "plain"), "glass", n=max(1, round(L / 1.2)), ch=1.1, seed=3, sash="silver"); D.beam(V(a[0], yb + 1.68, a[1]), V(b_[0], yb + 1.68, b_[1]), .06, .06, PL("#c3c8ca")); fence_(h, a, b_, yb - .4, yb + 2)
    cap(G, r.buffer(-.1), yb + .3, M("#3a3c3e", "plain")); [cap(G, bx(-77.7, -69.0 + .42 * k, -74.7, -68.72 + .42 * k), yb + .305, M("#55585a", "plain")) for k in range(11)]
    # 길가 안내 매점(잿빛 상자)
    kx, kz = -67.6, -65.0; f = Fr((kx, kz), np.array([0., -1.])); y = g0(kx, kz); f.box(G, -1.6, 1.6, y - .2, y + 2.55, -1.05, 1.05, M("#9a9fa1", "panel"), skip=""); f.box(D, -1.75, 1.75, y + 2.5, y + 2.68, -1.2, 1.2, PL("#777c7f"), skip=""); f.box(D, -1.3, -.2, y + 1.35, y + 2.15, 1.05, 1.08, LIT("#8fc7c0"), skip="b"); f.box(D, .2, 1.3, y + .1, y + 2.1, 1.05, 1.07, PL("#c9cdcd"), skip="b"); f.box(D, -1.3, 1.3, y + .3, y + .9, 1.05, 1.08, PL("#6f7477"), skip="b"); q = [f.uv(*v) for v in ((-1.6, -1.05), (1.6, -1.05), (1.6, 1.05), (-1.6, 1.05))]; [fence_(h, q[i], q[(i + 1) % 4], y - .4, y + 3) for i in range(4)]
    # 알림 펼침막 틀(글은 옮기지 않아요)
    for z0, z1 in ((-75.4, -69.2),):
        x = -66.5; y = g0(x, z0); [Fr((x, z), (0, 1)).box(G, -.18, .18, y - .1, y + 1.75, -.13, .13, M("#3b4046", "panel"), skip="") for z in (z0, z1)]; f = Fr((x, z1), np.array([0., -1.])); L = z1 - z0; [(f.box(D, .25, L - .25, y + a, y + b, -.012, .012, PL(c), skip=""), [f.box(D, .25 + L * e0, .25 + L * e1, y + a + .12, y + b - .12, -.016, .016, PL(c2), skip="") for e0, e1, c2 in s_]) for a, b, c, s_ in ((.95, 1.55, "#dfe7ee", ((.08, .38, "#7f9cc4"), (.44, .9, "#b9c9da"))), (.3, .88, "#f0eee6", ((.06, .2, "#c98a78"), (.26, .62, "#c9a49a"), (.66, .9, "#a9b7c4"))))]; fence_(h, (x, z0), (x, z1), y - .3, y + 2)
    # 옛 역 사진판 둘(검은 판. 사진은 옮기지 않고 어두운 무늬로만)과 검은 난간
    for x, z, w, hh in ((-66.3, -33.7, 1.0, 1.95), (-66.3, -35.4, 1.6, 2.2)): f = Fr((x, z), np.array([0., -1.])); y = g0(x, z); f.box(G, -w / 2, w / 2, y - .1, y + hh, -.09, .09, M("#1b1d20", "panel"), skip=""); [f.box(D, -w / 2 + .12, w / 2 - .12, y + .55, y + hh - .35, *sorted((s_ * .09, s_ * .1)), PL("#33363a"), skip="") for s_ in (-1, 1)]; [f.box(D, -w / 2 + .2 + .23 * k, -w / 2 + .3 + .23 * k, y + .8 + .1 * (k % 3), y + 1.02 + .13 * (k % 2), *sorted((s_ * .1, s_ * .104)), PL("#7d6f52"), skip="") for s_ in (-1, 1) for k in range(int((w - .4) / .23) + 1)]; fence_(h, f.uv(-w / 2, 0), f.uv(w / 2, 0), y - .3, y + 2.6)
    h.rail([(-64.75, -31.0), (-64.95, -34.9)], 1.0, "#26282a", 1.5, 2, .04, pick=.14); h.rail([(-64.6, -19.0), (-64.4, -14.0), (-63.0, -8.6), (-59.4, -3.4)], 1.0, "#26282a", 1.5, 2, .04, pick=.14)
    for z in (-29.6, -27.5, -25.4, -23.3, -21.2): h.bollard(-64.6, z, "#2c2e30", .85, .06, "#c9a93a")
    # 둥근 화단(남쪽)과 동그란 꽃무지, 긴 의자
    c = np.array([-79.6, -1.0]); y = g0(*(c + (3.6, 0))); [G.beam(V(c[0] + 2.8 * math.cos(a), y + .24, c[1] + 2.8 * math.sin(a)), V(c[0] + 2.8 * math.cos(b_), y + .24, c[1] + 2.8 * math.sin(b_)), .3, .5, M("#a35f48", "brick")) for a, b_ in zip(np.linspace(0, 2 * math.pi, 21), np.linspace(0, 2 * math.pi, 21)[1:])]; h.tree(c[0], c[1], 5.6, "pine"); [bush_mark(D, c[0] + 1.5 * math.cos(a), y + .5, c[1] + 1.5 * math.sin(a), .6, "shrub", .8) for a in np.arange(7) * .9]; [W.fences.append([round(float(c[0]), 2), round(float(c[1]), 2), 3.0, round(y - .3, 2), round(y + 1, 2)])]
    c = np.array([-80.2, -20.6]); y = g0(*(c + (2.2, 0))); [G.beam(V(c[0] + 1.7 * math.cos(a), y + .16, c[1] + 1.7 * math.sin(a)), V(c[0] + 1.7 * math.cos(b_), y + .16, c[1] + 1.7 * math.sin(b_)), .28, .36, M("#8f8a80", "stone")) for a, b_ in zip(np.linspace(0, 2 * math.pi, 17), np.linspace(0, 2 * math.pi, 17)[1:])]; [bush_mark(D, c[0] + r * math.cos(a), y + .42 + .3 * (1.3 - r), c[1] + r * math.sin(a), .55, "hedge", .9) for r, a in [(0, 0)] + [(1.0, a) for a in np.arange(7) * .9]]; bush_mark(D, c[0], y + .9, c[1], .7, "juniper", 2.2); W.fences.append([round(float(c[0]), 2), round(float(c[1]), 2), 1.9, round(y - .3, 2), round(y + 1, 2)])
    for x, z in ((-95.6, -2.0), (-91.4, 1.6), (-96.0, 2.6), (-71.2, -5.4), (-69.4, -1.0), (-72.0, 2.4), (-85.2, 2.8), (-87.8, -6.6)): h.tree(x, z, h.R.u(5.6, 7.4), "zelkova"); y = g0(x, z); W.fences.append([x, z, .25, round(y - .3, 2), round(y + 3, 2)])
    # 접은 주황 차양 우산(건널목 앞)
    x, z = -66.2, -30.9; y = g0(x, z); cone_(D, x, z, y, .05, .05, 2.9, PL("#7f8487"), n=8); cone_(D, x, z, y + 2.35, 2.1, .06, .75, PL("#cf4a40"), n=8); cone_(D, x, z, y, .4, .4, .12, PL("#8f8f8b"), n=10); W.fences.append([x, z, .3, round(y - .3, 2), round(y + 2, 2)])
def shelter(h, f, L, y, two=True, ad=0):
    """인천 버스 쉼터: 검은 쇠틀과 비치는 유리, 납작한 유리 지붕, 긴 의자. f: 뒷벽 틀(바깥 = 찻길). 틀·의자·광고판의 자리는 거리사진"""
    W, G, D = h.W, h.W.G, h.W.D; bk = PL("#1f2325"); gl, gf, W_, H = tagged(PL("#9fbdc0"), 40), tagged(PL("#c9dcdc"), 100), 1.75, 2.55
    def pane(p, q, n, y0=.28, y1=2.3):                                                   # 비치는 유리 한 면: 살, 눈높이의 흐린 띠(부딪힘 막이), 막는 줄
        p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); e = np.array([-t[1], t[0]]) * .006; h.PN.quad(f.p(p[0], y + y0, p[1]), f.p(q[0], y + y0, q[1]), f.p(q[0], y + y1, q[1]), f.p(p[0], y + y1, p[1]), gl)
        for u, v in ((1.0, 1.08), (1.42, 1.47)): a, b = p + e, q + e; h.PN.quad(f.p(a[0], y + u, a[1]), f.p(b[0], y + u, b[1]), f.p(b[0], y + v, b[1]), f.p(a[0], y + v, a[1]), gf)
        for k in range(1, n): r = p + (q - p) * k / n; f.box(D, r[0] - .02, r[0] + .02, y + y0, y + y1, r[1] - .02, r[1] + .02, bk, skip="ud")
        [D.beam(f.p(p[0], y + v, p[1]), f.p(q[0], y + v, q[1]), .07, .06, bk) for v in (y0 - .02, y1 + .03)]; fence_(h, f.uv(*p), f.uv(*q), y - .4, y + 2.6)
    r0, r1 = -.3, W_ + .35                                                               # 지붕: 검은 테두리와 살, 그 사이로 하늘이 비치는 유리
    for z in (r0, r1): f.box(G, -.35, L + .35, y + H, y + H + .12, z - .05, z + .05, M("#2a2f31", "plain"), skip="")
    for u in (-.33, *np.arange(1.15, L - .3, 1.15), L + .33): f.box(D, u - .03, u + .03, y + H + .01, y + H + .11, r0, r1, bk, skip="")
    h.PN.quad(f.p(-.33, y + H + .06, r1), f.p(L + .33, y + H + .06, r1), f.p(L + .33, y + H + .06, r0), f.p(-.33, y + H + .06, r0), tagged(PL("#6f888c"), 150))
    gap = (L * .5 - .55, L * .5 + .35) if two else None; ends = [(0, gap[0]), (gap[1], L)] if two else [(0, L)]
    for a, b in ends:
        for u in (a, b): f.box(G, u - .06, u + .06, y - .3, y + H, -.06, .06, bk, skip=""); f.box(D, u - .04, u + .04, y - .1, y + H, W_ - .5, W_ - .42, bk, skip="")
        pane((a, 0), (b, 0), max(2, round((b - a) / 1.5)))
        s0, s1 = a + .35, min(b - .3, a + .35 + 3.1); f.box(D, s0, s1, y + .43, y + .5, .3, .72, PL("#25292b"), skip=""); [f.box(D, u - .04, u + .04, y, y + .43, .35, .66, bk, skip="") for u in (s0 + .3, (s0 + s1) / 2, s1 - .3)]; f.box(D, a + .1, b - .1, y - .02, y + .02, .1, W_ - .2, PL("#7fae9f"), skip="")
    for u in (0, L): pane((u, .1), (u, W_ - .45), 1)
    f.box(D, .1, L - .1, y + 2.33, y + 2.52, -.02, .06, PL("#17191b"), skip="")
    if ad:                                                                    # 끝의 광고 상자(글·그림은 옮기지 않아요)
        a, b = (L - 1.45, L - .1) if ad > 0 else (.1, 1.45); f.box(G, a, b, y + .05, y + 2.2, W_ - .62, W_ - .36, bk, skip=""); f.box(D, a + .12, b - .12, y + .35, y + 2.05, W_ - .36, W_ - .34, LIT("#d9828f"), skip="b"); q = f.uv((a + b) / 2, 0); f.box(D, a + .35, b - .35, y + .85, y + 1.5, W_ - .34, W_ - .335, LIT("#8fc4bc"), skip="b"); fence_(h, f.uv(a, W_ - .5), f.uv(b, W_ - .5), y - .4, y + 2.4)
    f.box(D, L * .55, L * .55 + 1.9, y + 1.15, y + 2.1, .03, .06, PL("#e9ebe9"), skip=""); [f.box(D, L * .55 + .1 + .46 * i, L * .55 + .46 + .46 * i, y + 1.25, y + 2.0, .06, .065, PL("#c9d3da"), skip="b") for i in range(4)]
def stop(h):
    x, z0, z1 = G8.SHEL_W; f = LR((x, z0), (1, 0)); y = max(float(h.gy(x + 1, z)) for z in (z0, z1)) ; shelter(h, f, z0 - z1, y, True, 1); W = h.W
    W.sign(f, 2.4, y + 2.43, .07, 2.6, .17, "인천역(차이나타운)", ("#17191b", "#e9ecec"), bare=True)
    p = (-65.7, -79.6); g = float(h.gy(*p)); D = W.D; cone_(D, *p, g, .05, .05, 2.9, PL("#c9cdd0"), n=8); a = Fr(p, np.array([1., 0.])); a.box(D, -.02, .52, g + 2.2, g + 2.85, -.02, .02, PL("#1f5fb4"), skip=""); [W.sign(Fr(p, a.t * s_, a.n * s_), .25 * s_, g + 2.56, .026, .46, .26, "버스", ("#1f5fb4", "#ffffff"), bare=True) for s_ in (1, -1)]; W.fences.append([*p, .1, round(g - .3, 2), round(g + 2, 2)])
def walls(h, P, y0, y1, col, st, cw, ch, seed=3, sash="white", pick=None):
    F = h.W.F; r = ring_cw(Polygon(P)); n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]; c = pick(a, b) if pick else None; F.quad(a, b, y0, y1, *(c or (col, st)), cw=cw, ch=ch, seed=seed + i, sash=sash)
def far(h):
    """광장에서 남서쪽으로 보이는 두 건물(다가가지 못해요): 월미바다역의 청록 유리 상자와 흰 몸통, 29층 아파트. 앞면은 거리사진, 바닥은 국토부 자료, 높이는 97 m(OSM)와 사진으로 셈"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; P = Polygon(G8.WB).buffer(0); e = max(polys(P.intersection(sbox(-123, -10, -100, 25))), key=lambda q: q.area); w = max(polys(P.intersection(sbox(-150, -10, -123, 25))), key=lambda q: q.area); tg = M("#4f9a9a", "plain"); al = M("#d9dcdb", "panel")
    E = list(e.exterior.coords)[:-1]; walls(h, E, -.4, 28.6, tg, "glass", 2.2, 3.5, 5, "silver"); cap(G, e, 28.6, M("#b9bfc0", "stucco")); r = [tuple(q) for q in ring_cw(e)]; [G.beam(V(a[0], 28.7, a[1]), V(b[0], 28.7, b[1]), .3, .5, al) for a, b in zip(r, r[1:] + r[:1])]; [G.beam(V(a[0], y, a[1]), V(b[0], y, b[1]), .16, .22, M("#7fb4b2", "plain")) for y in np.arange(3.1, 28, 3.5) for a, b in zip(r, r[1:] + r[:1]) if math.dist(a, b) > 1.5]
    r = [tuple(q) for q in ring_cw(w)]; [(F.quad(a, b, -.4, 5.6, M("#b9c0c1", "panel"), "glass", n=max(1, round(math.dist(a, b) / 2.4)), ch=5.2, seed=2, sash="silver"), F.quad(a, b, 5.6, 21.4, al, 0), math.dist(a, b) > 8 and [(lambda f, L: (F.quad(f.uv(-L / 2 + 1, .05), f.uv(L / 2 - 1, .05), y, y + 1.5, M("#6f8a90", "plain"), "glass", n=max(2, round(L / 2.2)), ch=1.5, seed=4, sash="silver")))(Fr((np.array(a) + b) / 2, (np.array(b) - a) / math.dist(a, b), out_n(a, b)[0]), math.dist(a, b)) for y in (8.2, 12.4, 17.6)]) for a, b in zip(r, r[1:] + r[:1])]; cap(G, w, 21.4, M("#c4c8c7", "stucco"))
    a, b = np.array([-124.5, 2.05]), np.array([-142.0, -2.5]); f = Fr((a + b) / 2, (a - b) / np.hypot(*(a - b)), out_n(tuple(b), tuple(a))[0]); f = f if f.n[1] < 0 else Fr((a + b) / 2, (b - a) / np.hypot(*(b - a)), out_n(tuple(a), tuple(b))[0]); W.sign(f, 1.5, 20.0, .12, 7.0, 1.5, "월미바다역", ("#d9dcdb", "#2f5fa8"), bare=True)
    # 유리 역사 뒤의 승강장과 기둥 지붕(옛 모형에는 창 달린 긴 건물이 서 있었어요)
    C_ = [(-92.4, -140.2), (-84.1, -139.8), (-94.0, -55.2), (-101.6, -55.8)]; pc = Polygon(C_); r = [tuple(q) for q in ring_cw(pc)]; [F.quad(a, b, -.6, 1.2, M("#b9b6ae", "stucco"), 0) for a, b in zip(r, r[1:] + r[:1])]; cap(G, pc, 1.2, M("#b3b1aa", "slab")); rf = M("#c9cdce", "rib"); cap(G, pc, 5.6, rf); [G.beam(V(a[0], 5.45, a[1]), V(b[0], 5.45, b[1]), .16, .34, M("#d9dcdc", "panel")) for a, b in zip(r, r[1:] + r[:1])]; cap(G, pc, 5.28, M("#8f9698", "plain"))
    for k in range(10): t = (k + .5) / 10; a, b = np.array(C_[0]) + (np.array(C_[3]) - C_[0]) * t, np.array(C_[1]) + (np.array(C_[2]) - C_[1]) * t; [cone_(G, *(a + (b - a) * u), 1.1, .14, .14, 4.3, PL("#d5d8d8"), n=8) for u in (.25, .75)]
    # 29층 아파트: 낮은 상가 층, 북쪽 채(앞면이 역 쪽), 동쪽 채(푸른 잿빛 옆면)
    T = Polygon(G8.TOWER); walls(h, G8.TOWER, -.4, 9.0, M("#9aa3a8", "panel"), "glass", 3.2, 4.4, 8, "silver"); cap(G, T, 9.0, M("#a9aaa4", "stucco")); lt, bl, dk = M("#d3d8dc", "stucco"), M("#8294ab", "stucco"), M("#4b5563", "stucco")
    N_ = [(-153.4, 15.8), (-108.0, 25.7), (-110.3, 36.3), (-142.9, 37.1), (-145.2, 47.5), (-159.4, 44.6)]; S_ = [(-95.0, 39.4), (-112.9, 35.8), (-119.6, 42.2), (-128.8, 85.7), (-105.0, 90.7)]
    walls(h, N_, 9.0, 84.0, lt, "villa", 2.7, 2.9, 3, "white", lambda a, b: (bl, 0) if math.dist(a, b) < 12 else None); walls(h, S_, 9.0, 90.0, lt, "villa", 2.7, 2.9, 7, "white", lambda a, b: (bl, 0) if math.dist(a, b) < 20 else None)
    for Q, t, k in ((N_, 84.0, 5.0), (S_, 90.0, 4.5)):                              # 옥상의 세로 살 갓
        r = [tuple(q) for q in ring_cw(Polygon(Q))]; cap(G, Polygon(Q), t, M("#9aa1a5", "stucco")); [(G.beam(V(a[0], t + k, a[1]), V(b[0], t + k, b[1]), .7, 1.0, dk), [G.beam(V(*(a + (b - a) * i / n)[:1], t, (a + (b - a) * i / n)[1]), V((a + (b - a) * i / n)[0], t + k, (a + (b - a) * i / n)[1]), .5, .5, dk) for i in range(n)]) for a, b in ((np.array(p), np.array(q)) for p, q in zip(r, r[1:] + r[:1])) for n in (max(1, round(math.dist(a, b) / 2.6)),)]
    f = Fr((-108.0, 25.7), np.array([-.977, -.213]), np.array([.213, -.977])); L = 46.5; f.box(G, 0, 2.4, 9, 84, .0, .15, dk, skip="b"); f.box(G, L - 3.2, L, 9, 84, .0, .12, bl, skip="b"); [f.box(D, 0, 2.4, y, y + .3, .15, .4, PL("#8d97a3"), skip="b") for y in np.arange(9.3, 84, 2.9)]      # 앞면 동쪽 끝의 어두운 발코니 줄
    cap(G, Polygon(G8.BRICK_).buffer(.7), .14, M("#7f8a45", "turf")); [h.W.G and tree_mark(G, x, .1, z, hh, "zelkova", post=False) for x, z, hh in ((-64, 13.6, 6.4), (-60.2, 17.4, 6.8))]
