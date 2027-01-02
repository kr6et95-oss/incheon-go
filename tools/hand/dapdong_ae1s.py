"""개항로 남쪽 집들과 샛길(우현로50번길)의 집: CHOA JEWEL(62) · 벽돌 화단과 주차장 · GOOGE COFFEE(64) · 붉은 벽돌 5층(64-1) · 녹슨 쇠집(66) · 신라라사(66-1) · 대진코스탈(66-2) · 병원(68) · 귀빈(68-1) · 벽돌 낮은집과 흰 낮은집 · 타우커피(70) · 스완빌리지 경동1차.
u 는 길에서 보아 왼쪽(동쪽) 끝에서 잰 m. 간판의 전화번호와 동물 그림은 빼고 빛깔 무늬로만 두었어요. 화물차에 가린 64-1 번지 1층은 어림이에요."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, body
import dapdong_ae1_geo as G1
from dapdong_ae1_geo import X, D_, N_
from dapdong_ae1 import Fa, disc, awning
def houses(h): jewel(h); lot(h); googe(h); redbrick(h); rust(h); shilla(h); daejin(h); byeongwon(h); guibin(h); lows(h); tau(h); swan1(h); yard(h)
def bar(a, p, q, z, w, c, t=.03): a.D.beam(a.f.p(a.x(p[0]), a.g + p[1], z), a.f.p(a.x(q[0]), a.g + q[1], z), w, t, PL(c) if isinstance(c, str) else c)
def side(h, a, b, out): a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); n = np.array((-t[1], t[0])); return Fr((a + b) / 2, t, n if n @ np.array(out) > 0 else -n), float(np.linalg.norm(b - a))

def jewel(h):
    """CHOA JEWEL: 대리석 기둥, 흰 간판, 셔터, 밤빛 비늘 지붕"""
    w = ("#d9cdb8", "stucco"); a = Fa(h, G1.CH, 6.5, w, X(-34, 7.0), 5.3, side=("#d6bd92", "stucco"), roof="#8f8b80"); mb = ("#c3c1b9", "slab"); D = h.W.D
    a.bx(-.02, 5.3, 6.1, 6.55, .0, .1, "#23282c"); a.f.quad(a.G, [(a.x(-.02), a.g + 6.5, .12), (a.x(5.32), a.g + 6.5, .12), (a.x(5.1), a.g + 8.9, -.9), (a.x(.2), a.g + 8.9, -.9)], M("#a2694a", "tiles")); a.f.quad(a.G, [(a.x(.2), a.g + 8.9, -.9), (a.x(5.1), a.g + 8.9, -.9), (a.x(5.1), a.g + 8.9, -4.5), (a.x(.2), a.g + 8.9, -4.5)], M("#8f8b80", "stucco")); [a.f.quad(a.G, [(a.x(u), a.g + 6.4, .12), (a.x(u), a.g + 6.4, -4.5), (a.x(u2), a.g + 8.9, -4.5), (a.x(u2), a.g + 8.9, -.9)][::k], M(w[0], w[1])) for u, u2 in ((-.02, .2), (5.32, 5.1)) for k in (1, -1)]; a.f.quad(a.G, [(a.x(5.1), a.g + 6.4, -4.5), (a.x(.2), a.g + 6.4, -4.5), (a.x(.2), a.g + 8.9, -4.5), (a.x(5.1), a.g + 8.9, -4.5)], M(*w))
    a.bx(-.05, .5, -.1, 6.1, .0, .1, ("#5a2f22", "vpanel")); a.bx(4.1, 5.3, -.1, 6.1, .0, .08, mb); a.win(.55, 4.05, 4.1, 6.0, 4, "#2b2d30", gl="#6b6a66", curt="#a9a39a"); a.bx(.5, 4.1, 4.02, 4.1, .0, .06, "#2b2d30")
    a.bx(.45, 5.3, 2.45, 4.0, .05, .22, ("#f0f0ec", "stucco"), skip=""); a.bx(.45, 5.3, 2.66, 2.69, .22, .23, "#b9b9b4", big=False); a.txt(2.8, 3.3, 3.2, .8, "CHOA JEWEL", "#f0f0ec", "#16181b", .225)
    a.bx(.55, 1.0, -.1, 2.45, .0, .06, mb); a.bx(1.0, 3.75, .0, 2.45, .0, .03, "#c6c3bb"); [a.bx(1.0, 3.75, y, y + .02, .03, .04, "#9d9a92", big=False, skip="b") for y in np.arange(.1, 2.45, .11)]; [a.txt(2.35, y, 1.1, .24, t_, "#c6c3bb", "#6a655c", .045) for y, t_ in ((1.95, "YOU ARE"), (1.25, "CHOA"))]; bar(a, (2.35, .9), (2.05, 1.6), .05, .05, "#4a4540", .01); bar(a, (2.35, .9), (2.65, 1.6), .05, .05, "#4a4540", .01)
    a.bx(3.8, 4.1, -.1, 2.45, .0, .06, mb); a.bx(4.15, 5.0, .0, 2.4, .08, .1, "#2a2c2a"); a.bx(4.3, 4.95, .0, 2.35, .1, .11, "#b9b94e"); a.bx(.1, .42, 1.55, 1.95, .1, .12, "#c8322c"); a.bx(.1, .42, 2.05, 2.25, .1, .12, "#2a4f9a"); a.txt(.26, 2.15, .28, .18, "62", "#2a4f9a", "#ffffff", .125)
    fence_(h, G1.CH[0], G1.CH[1], a.g - 1, a.g + 2.5)

def planter(h, s0, s1, o0, o1, n, kinds):
    """검은 벽돌 화단과 측백"""
    G, D = h.W.G, h.W.D; g = max(h.gy(*X(s, o0)) for s in (s0, s1)); c = M("#3b3d3f", "brick"); cs = [X(s0, o0), X(s1, o0), X(s1, o1), X(s0, o1)]
    for p, q in zip(cs, cs[1:] + cs[:1]):
        p, q = np.array(p), np.array(q); t = (q - p) / np.linalg.norm(q - p); f = Fr((p + q) / 2, t); L = float(np.linalg.norm(q - p)) / 2; f.box(G, -L - .08, L + .08, g - .7, g + .82, -.09, .09, c, skip=""); f.box(D, -L - .1, L + .1, g + .82, g + .88, -.11, .11, PL("#55585a"), skip=""); fence_(h, tuple(p), tuple(q), g - .5, g + 1.1)
    for i in range(n): s = s0 + (s1 - s0) * (i + .5) / n; x, z = X(s, (o0 + o1) / 2); [bush_mark(D, x, g + .55 + .38 * k, z, r, kinds, 1.25) for k, r in ((0, .42), (1, .36), (2, .24))]

def lot(h):
    """주차장: 화단 둘, 차단기, 갈색 전봇대, 뒤의 잿빛 울타리"""
    G, D, W = h.W.G, h.W.D, h.W; planter(h, -31.2, -28.4, 7.68, 8.7, 3, "shrub"); planter(h, -23.55, -18.95, 8.12, 9.0, 6, "juniper")
    x, z = X(-23.75, 9.3); g = h.gy(x, z); f = Fr((x, z), D_, N_); f.box(G, -.2, .2, g, g + 1.05, -.16, .16, M("#2a2f38", "stucco"), skip=""); f.box(D, -.22, .22, g + 1.05, g + 1.1, -.18, .18, PL("#d9dcdc"), skip=""); D.beam(f.p(-.1, g + .95, -.22), f.p(-4.4, g + 1.1, -.22), .09, .05, PL("#eef0ee")); [D.beam(f.p(-.6 - .9 * k, g + .968 + .0314 * k, -.222), f.p(-1.0 - .9 * k, g + .982 + .0314 * k, -.222), .094, .054, PL("#c8322c")) for k in range(5)]; fence_(h, X(-28.4, 9.1), X(-23.75, 9.1), g - .5, g + 1.3)
    f = Fr(X(-22.9, 8.1), D_, -N_); f.box(D, -.55, .55, g + .3, g + .78, .1, .13, PL("#1f3a8a"), skip=""); [f.box(D, -.42, .42 - .1 * k, g + .6 - .16 * k, g + .68 - .16 * k, .13, .135, PL("#dfe4f0"), skip="b") for k in range(2)]
    x, z = X(-30.1, 5.62); g = h.gy(x, z); cone_(G, x, z, g - .2, .11, .08, 8.2, M("#7a6a58", "stucco"), n=10); f = Fr((x, z), D_, -N_); [f.box(D, -.17 + d, .17 + d, g + y, g + y + hh, -.3, -.1, PL("#c3c7c8"), skip="") for y, hh, d in ((3.5, .7, 0), (4.4, .35, .1), (1.9, .5, -.1))]; cone_(D, x, z, g + 7.9, .16, .2, .3, PL("#e9ebea"), n=10); W.fences.append([round(x, 2), round(z, 2), .16, round(g - .3, 2), round(g + 2.4, 2)])
    for p, q in ((X(-37.2, 18.8), X(-37.3, 19.1)), (X(-37.3, 19.0), X(-19.6, 18.6))):      # 잿빛 널 울타리
        g = min(h.gy(*p), h.gy(*q)); p, q = np.array(p), np.array(q); L = float(np.linalg.norm(q - p)); f = Fr((p + q) / 2, (q - p) / L); f.box(G, -L / 2, L / 2, g - .6, g + 1.75, -.04, .04, M("#4a4f54", "vpanel"), skip=""); [f.box(D, a_ - .04, a_ + .04, g - .3, g + 1.85, -.07, .07, PL("#33383c"), skip="") for a_ in np.arange(-L / 2, L / 2 + .1, 2.2)]; fence_(h, tuple(p), tuple(q), g - 1, g + 2)

def googe(h):
    """GOOGE COFFEE · 정원진성형외과(64): 검게 칠한 벽돌, 동쪽만 3층, 서쪽은 박공벽"""
    bk = ("#4a4e53", "brick"); a = Fa(h, G1.BB, 7.35, bk, X(-13.6, 6.8), 10.25, side=("#67696b", "stucco"), roof="#6f7376"); D, G, W = h.W.D, h.W.G, h.W; dk = "#26292c"
    # 동쪽 3층 덩이와 지붕, 박공
    p3 = [X(-8.5, 7.65), X(-13.05, 7.47), X(-13.3, 13.6), X(-9.0, 13.8)]; body(h, p3, a.g + 7.3, a.g + 10.35, bk, [X(-10.8, 7.5)], side=("#5d6165", "stucco"), par=.1, roof="#6f7376", skirt=False, st=0); a.bx(-.03, 4.62, 10.25, 10.42, -.2, .1, "#33373b"); a.win(1.35, 3.45, 7.4, 8.62, 3, "#1f2225", gl="#59646a", curt="#8a8f8f")
    w0, w1, w2 = np.array(X(-18.7, 7.27)), np.array(X(-18.87, 16.3)), np.array(X(-18.78, 11.2)); e = np.array(X(-13.4, 11.2)); g = a.g; c = M("#67696b", "stucco"); V3 = lambda p, y: V(float(p[0]), g + y, float(p[1])); q = (V3(w1, 7.3), V3(w0, 7.3), V3(w0, 7.95), V3(w2, 10.05), V3(w1, 7.5))
    for k in (1, -1):
        for i in range(1, 4): t = (q[0], q[i], q[i + 1]); G.tri(*t[::k], c)
    rf = M("#55595c", "tiles"); e0, e1 = np.array(X(-13.1, 7.5)), np.array(X(-13.5, 16.3)); [G.quad(*[V3(p, y) for p, y in v][::k], rf) for v in (((w0, 7.95), (e0, 7.95), (e, 10.05), (w2, 10.05)), ((w2, 10.05), (e, 10.05), (e1, 7.5), (w1, 7.5))) for k in (1, -1)]; [D.beam(V3(p, y + .04), V3(q_, y2 + .04), .12, .1, PL("#3a3d40")) for p, y, q_, y2 in ((w0, 7.95, w2, 10.05), (w2, 10.05, w1, 7.5))]
    gw, L = side(h, w0, w1, -D_); [gw.box(D, u - .09, u + .09, g + 3.9, g + 4.2, .0, .12, PL("#26282a"), skip="") for u in (-L / 2 + 3.0, L / 2 - 1.2)]
    # 2층: 돌판 띠와 은빛 글씨, 창 둘
    a.bx(.0, 9.7, 6.1, 7.3, .0, .07, ("#54585c", "slab")); [a.txt(1.95 + .62 * i, 6.72, .96, .96, c_, "#54585c", "#e3e6e8", .09) for i, c_ in enumerate("정원진성형외과")]; a.bx(1.05, 1.75, 6.62, 6.82, .07, .11, "#2a4f9a"); disc(D, a.f, a.x(1.6), g + 6.75, .24, .12, "#e6c9cf", 14)
    a.win(1.5, 3.42, 4.28, 5.72, 3, "#1f2225", gl="#59646a", curt="#9a9c98"); a.win(5.35, 8.0, 4.4, 5.85, 3, "#1f2225", gl="#39424a"); a.ac(7.3, 4.35, w=1.0, hh=1.3, z=.05); a.ac(.95, 4.05, w=.9, hh=.62, z=.1)
    # 1층: 검은 띠와 흰 글씨, 창, 문 둘과 사이 기둥, 굵은 관
    a.bx(-.02, 10.4, 3.1, 4.05, .0, .18, ("#33373a", "stucco"), skip=""); a.txt(4.8, 3.56, 6.0, .78, "GOOGE COFFEE", "#33373a", "#e9ebea", .19); a.bx(.0, 10.3, -.2, 3.1, .0, .04, ("#43474b", "stucco")); a.bx(1.6, 5.6, 1.1, 2.92, .04, .1, dk); a.shop(1.7, 5.5, 1.2, 2.84, 2, "black", "#3a3330", 5, seed=121, z=.11)
    a.bx(6.05, 10.1, -.1, 3.05, .04, .06, "#15181a"); a.door(6.3, 7.5, .1, 2.6, "black", "#23282b", z=.08); a.door(8.35, 9.55, .1, 2.6, "black", "#3a2a22", z=.08); [a.bx(u0, u1, -.2, 3.05, .04, .5, ("#3a3e42", "stucco"), skip="") for u0, u1 in ((5.85, 6.1), (7.75, 8.1), (9.85, 10.2))]; a.bx(5.85, 10.2, 2.85, 3.05, .04, .8, ("#33373a", "stucco"), skip=""); a.bx(6.1, 7.75, -.1, .12, .0, .5, ("#8f9294", "stone")); a.bx(8.1, 9.85, -.1, .12, .0, .5, ("#8f9294", "stone"))
    ps = [a.f.p(a.x(5.6), g + 2.98, .32), a.f.p(a.x(6.1), g + 3.3, .62), a.f.p(a.x(10.5), g + 3.35, .62), a.f.p(a.x(10.5), g + 3.35, -.1), a.f.p(a.x(10.5), g + 9.3, -.1), a.f.p(a.x(8.6), g + 9.6, -.9)]; [D.beam(p, q_, .24, .24, PL("#2f3336")) for p, q_ in zip(ps, ps[1:])]; a.bx(7.2, 9.6, 7.35, 8.5, -2.4, -.5, ("#8f9598", "panel"), big=True, skip="")
    [a.bx(u0, u1, y0, y1, .04, .16, c_, big=False) for u0, u1, y0, y1, c_ in ((.35, .7, 2.2, 2.6, "#d3d6d6"), (.8, 1.15, 1.9, 2.25, "#c3c6c6"), (.3, .55, 1.5, 1.7, "#2a4f9a"))]; a.txt(.42, 1.6, .24, .16, "64", "#2a4f9a", "#ffffff", .165)
    for sd in (1, -1): q_ = Fr(np.array(a.at(10.0, .7)), a.f.n * sd); q_.box(D, -.42, .42, g + 4.3, g + 7.3, .05, .11, PL("#2456a8"), skip=""); W.sign(q_, 0, g + 5.7, .115, .74, 2.6, "정원진성형외과", ("#2456a8", "#eef2f6"), vertical=True, bare=True)
    a.glow(3.6); a.glow(7.2); fence_(h, a.at(5.8, .52), a.at(10.25, .52), g - 1, g + 2.5)
    fence_(h, w0, w1, g - 1, g + 3)

def redbrick(h):
    """붉은 벽돌 5층(64-1): 층마다 긴 창 줄, 1층은 흰 차양 상자(화물차에 가려 어림)"""
    bk = ("#8f4634", "brick"); a = Fa(h, G1.RB, 14.8, bk, X(-6.2, 7.0), 4.6, side=("#cfccc2", "stucco"), roof="#a39f95"); W = h.W
    for k, (y0, y1) in enumerate(((4.35, 5.45), (6.95, 8.2), (10.1, 11.4), (12.9, 14.1))): a.win(.25, 4.2, y0, y1, 6, "#c9cccc", gl="#59666c", bar=.05); a.bx(.15, 4.3, y0 - .12, y0 - .02, .0, .06, "#a9a69c")
    a.ac(3.2, 7.0, w=.8, hh=.55, z=.08); a.ac(3.9, 9.6, w=1.1, hh=.8, z=.08); a.bx(-.02, 4.65, 2.45, 4.1, .0, .75, ("#eceeee", "stucco"), skip=""); a.ac(.55, 4.12, w=1.15, hh=.85, z=.1)
    a.bx(-.02, 4.62, -.2, 2.45, .0, .03, ("#d9dad6", "stucco")); a.bx(.2, 4.4, 1.95, 2.4, .03, .05, "#3a5a50"); a.shop(.3, 3.0, .35, 1.9, 2, "silver", "#8fa39a", 13, seed=131, z=.05); a.door(3.15, 4.15, .1, 1.95, "silver", "#3a4446", z=.05); a.bx(3.7, 4.65, 2.2, 2.75, .75, .78, "#e6e0cc", big=False); a.glow(2)

def part(h, s0, s1, back=14.6):
    """한 줄로 이어진 옛 집(1955)을 앞면 셋으로 나눈 도막"""
    yy = lambda s: float(np.interp(s, (-3.95, 13.3), (7.5, 7.6))); return [X(s1, yy(s1)), X(s0, yy(s0)), X(s0 - .15, yy(s0) + back), X(s1 - .15, yy(s1) + back)]
def rust(h):
    """녹슨 쇠집(66): 녹슨 쇠판, 대나무 발을 친 2층 앞턱, 밑은 화분"""
    ru = ("#5a3a30", "rust"); a = Fa(h, part(h, -3.95, -.05), 7.5, ru, X(-2, 6.8), 4.2, side=("#b9b4a8", "stucco"), roof="#8f8579"); D = h.W.D; fr = "#4a2a20"; rg = np.random.default_rng(66)
    a.bx(-.03, 4.23, 7.42, 7.58, -.2, .1, fr); a.bx(2.07, 2.1, 5.55, 7.42, .0, .02, "#3a241d", skip="b"); a.bx(-.02, 4.22, 5.4, 5.56, .0, .12, fr); a.bx(.1, 4.1, 2.86, 5.4, -.0, .02, "#2f2a22")
    [a.bx(.14, 4.06, y, y + .03, .03, .05, ("#8a7748", "#7a6a42", "#94824f")[int(rg.integers(3))], big=False, skip="b") for y in np.arange(3.0, 5.36, .062)]; [a.bx(u - .05, u + .05, 2.8, 5.45, .0, .3, fr, big=False) for u in (.0, 2.0, 4.15)]; [a.bx(-.02, 4.2, y, y + .05, .28, .33, fr, big=False) for y in (3.1, 4.15)]; [a.bx(u, u + .02, 3.1, 4.15, .29, .32, fr, big=False, skip="b") for u in np.arange(.3, 4.1, .46)]; a.bx(3.2, 3.9, 3.05, 3.85, .1, .14, "#8fa3a0", big=False)
    a.awn(-.02, 4.22, 2.42, 2.84, .6, "#5f2f26", lip=.06); a.bx(.0, 4.2, -.2, 2.45, .0, .03, "#1d2422"); a.shop(.2, 1.5, .2, 2.35, 1, "black", "#2f3a33", 13, seed=141, z=.05); a.door(1.7, 2.7, .1, 2.3, "black", "#26302c", z=.05); a.shop(2.9, 4.0, .2, 2.35, 1, "black", "#2f3a33", 13, seed=143, z=.05)
    for u, z, r, y in [(rg.uniform(.05, 1.5), rg.uniform(.3, .75), rg.uniform(.2, .36), rg.uniform(.35, 1.1)) for _ in range(9)] + [(rg.uniform(2.9, 4.0), rg.uniform(.3, .6), rg.uniform(.16, .28), rg.uniform(.3, .7)) for _ in range(5)]: q = a.at(u, z); g = h.gy(*q); cone_(D, q[0], q[1], g, .1, .14, .26, PL(("#8a4a34", "#5a4a3f", "#d9d4c6")[int(rg.integers(3))]), n=8); bush_mark(D, q[0], g + y, q[1], r, "shrub", 1.2)
    [fence_(h, a.at(u0, .85), a.at(u1, .85), a.g - 1, a.g + 1.6) for u0, u1 in ((.0, 1.55), (2.85, 4.1))]; a.pipe(4.18, .1, 7.2, "#e9ebea", r=.05, z=.16); a.glow(2.2)

def shilla(h):
    """신라라사(66-1): 은빛 쇠판에 입체 글자, 밤빛 1층, 파란 세로 간판"""
    mt = ("#aeb3b6", "panel"); a = Fa(h, part(h, -.05, 3.95), 6.35, mt, X(2, 6.8), 3.98, side=("#b9b4a8", "stucco"), roof="#8f8579"); W, D = h.W, h.W.D; br = ("#5a2f24", "stucco")
    a.bx(-.02, 4.0, 2.6, 6.35, .0, .1, mt); [a.bx(u - .008, u + .008, 4.9, 6.3, .1, .105, "#868c90", big=False, skip="b") for u in (1.0, 2.0, 3.0)]; a.bx(-.02, 4.0, 6.28, 6.42, -.2, .14, "#8d9396"); a.txt(.98, 4.42, 1.95, .42, "CUSTOM TAILOR", mt[0], "#1a1c1f", .115); a.txt(2.7, 4.46, 1.6, .78, "SHILLA", mt[0], "#131518", .115)
    for i, c in enumerate("신라라사"): u = .52 + .96 * i; [a.txt(u + .03 * k, 3.66 - .025 * k, 1.5, 1.48, c, mt[0], cc, .115 + .012 * (1 - k)) for k, cc in ((1, "#4a4f53"), (0, "#eceeee"))]
    a.bx(-.02, 4.0, 2.24, 2.62, .0, .22, br, skip=""); a.bx(.0, 4.0, -.2, 2.25, .0, .05, br); a.bx(.78, 1.84, .0, 2.22, .05, .07, "#1a1210"); a.door(.9, 1.75, .08, 2.14, "black", "#4a2f22", z=.09); a.bx(1.0, 1.04, .6, 1.5, .12, .16, "#c9a24a", big=False); a.shop(1.94, 3.72, .45, 2.12, 1, "black", "#6a5038", 3, seed=151, z=.07); [a.bx(1.86 - .0, 3.8, y, y + .07, .05, .1, "#3f2018", big=False) for y in (.38, 2.12)]; a.txt(2.83, 2.0, 1.5, .14, "CUSTOM TAILOR", "#6a5038", "#e6c98a", .12)
    a.bx(.2, .46, 1.25, 1.5, .05, .08, "#eef0ec", big=False); a.bx(.22, .44, 1.62, 1.78, .05, .08, "#2a4f9a", big=False)
    for sd in (1, -1): q = Fr(np.array(a.at(3.78, .58)), a.f.n * sd); q.box(D, -.42, .42, a.g + 4.2, a.g + 6.6, .05, .12, PL("#f0f1ef"), skip=""); q.box(D, -.37, .37, a.g + 4.26, a.g + 6.54, .12, .125, PL("#1f3f9e"), skip="b"); W.sign(q, -.02, a.g + 5.4, .13, .66, 2.1, "신라양복점", ("#1f3f9e", "#f2f4f8"), vertical=True, bare=True)
    a.bx(3.75, 3.98, 4.1, 6.3, .1, .3, "#8f979c", big=False, skip=""); a.glow(1.4); a.glow(2.9)

def scroll(a, cu, cy, r, turns, d, z=.13, c="#1c1d1f", w=.05):
    """소용돌이 쇠장식"""
    n = int(turns * 14); P_ = [(cu + d * r * (1 - .82 * i / n) * math.cos(i / n * turns * 6.2832), cy + r * (1 - .82 * i / n) * math.sin(i / n * turns * 6.2832)) for i in range(n + 1)]; [bar(a, p, q, z, w, c) for p, q in zip(P_, P_[1:])]; return P_[0]
def daejin(h):
    """대진코스탈(66-2): 올록볼록한 검은 판과 소용돌이 쇠장식, 흰 간판, 비스듬한 흰 벽돌 기둥"""
    bl = ("#2c2d30", "plain"); a = Fa(h, part(h, 3.95, 13.3), 6.45, ("#2c2d30", "stucco"), X(8.6, 6.9), 9.35, side=("#b9b4a8", "stucco"), roof="#77736b"); D, G, W = h.W.D, h.W.G, h.W; wb = ("#e6e5df", "brick")
    a.bx(-.03, 9.38, 2.55, 6.3, .0, .06, bl); a.bx(-.05, 9.4, 6.25, 6.57, -.3, .2, ("#3a342f", "hwood"), skip="")
    for j, y in enumerate(np.arange(2.72, 6.2, .3)): [a.bx(u, u + .15, y, y + .15, .06, .1, "#3b3d41" if (i + j) % 3 else "#34363a", big=False, skip="b") for i, u in enumerate(np.arange(.1 + .13 * (j % 2), 9.25, .27))]
    for cu, cy, r, tn, d in ((6.95, 5.15, .42, 2.2, 1), (7.75, 4.85, .46, 2.2, -1), (8.35, 4.2, .42, 2.0, 1), (7.95, 3.4, .4, 2.0, -1), (8.55, 3.0, .3, 1.8, 1), (.75, 4.75, .36, 2.0, 1), (1.3, 5.15, .34, 2.0, -1), (.55, 3.6, .38, 2.0, -1), (1.0, 3.0, .3, 1.8, 1)): scroll(a, cu, cy, r, tn, d)
    for L in (((6.6, 4.9), (6.75, 4.0), (7.5, 3.5), (8.5, 3.3)), ((.4, 4.9), (.35, 4.1), (.8, 3.4), (1.5, 3.1))): [bar(a, p, q, .13, .045, "#1c1d1f") for p, q in zip(L, L[1:])]
    a.bx(1.69, 7.43, 2.55, 4.38, .1, .3, ("#eceef0", "stucco"), skip=""); a.bx(1.69, 7.43, 2.55, 2.6, .3, .31, "#1f5fa8", big=False); a.txt(3.23, 3.72, 3.2, 1.15, "DAEJIN", "#eceef0", "#3a3f48", .305); a.txt(5.86, 3.74, 3.2, 1.22, "KOSTAL", "#eceef0", "#1f5fa8", .305); a.txt(6.1, 3.22, 2.6, .3, "Shredder Company for Tomorrow", "#eceef0", "#1f5fa8", .305); a.txt(3.3, 2.84, 2.4, .4, "주식회사 대진코스탈", "#eceef0", "#2a3350", .305); a.txt(5.5, 2.84, 1.3, .4, "픽스오피스", "#eceef0", "#1f5fa8", .305)
    a.bx(-.02, 9.37, 2.36, 2.55, .0, .2, ("#dcdcd6", "stucco"), skip=""); a.bx(.0, 9.35, -.2, 2.4, -.0, .03, "#dad9d3")
    for u in (.55, 3.85, 6.35, 9.02):                                                # 위가 넓고 밑이 나온 비스듬한 기둥
        for (ya, za, wa), (yb, zb, wb) in (((-.2, .62, .36), (2.36, .16, .44)),): v = [(a.x(u) - wa / 2, a.g + ya, za), (a.x(u) + wa / 2, a.g + ya, za), (a.x(u) + wb / 2, a.g + yb, zb), (a.x(u) - wb / 2, a.g + yb, zb)]; c = M("#eceae4", "stucco"); a.f.quad(G, v, c); [a.f.quad(G, [(a.x(u) + s * wa / 2, a.g + ya, .0), (a.x(u) + s * wa / 2, a.g + ya, za), (a.x(u) + s * wb / 2, a.g + yb, zb), (a.x(u) + s * wb / 2, a.g + yb, .0)][::(1 if s > 0 else -1)], c) for s in (-1, 1)]
        [bar(a, (u - .2, y), (u + .2, y), .62 - .46 * (y + .2) / 2.56 + .006, .012, '#c9c7bf', .01) for y in np.arange(-.1, 2.3, .09)]; q = a.at(u, .3); fence_(h, a.at(u - .2, .6), a.at(u + .2, .6), a.g - 1, a.g + 2)
    a.bx(1.0, 3.5, .55, 2.3, .03, .05, "#e9ebee"); a.bx(1.0, 3.5, .55, .85, .05, .055, "#2a6ab8", skip="b"); a.bx(1.0, 2.2, .95, 1.5, .05, .055, "#b9c3dc", big=False, skip="b"); a.txt(1.5, 2.1, .8, .2, "KOSTAL", "#e9ebee", "#3a3f48", .06); [a.bx(1.9 + .32 * (k % 4), 2.1 + .32 * (k % 4), 1.72 - .3 * (k // 4), 1.9 - .3 * (k // 4), .05, .055, "#8a93a8", big=False, skip="b") for k in range(8)]; a.ac(1.5, .02, w=.9, hh=.72, z=.45); a.ac(2.45, .02, w=.9, hh=.72, z=.45)
    a.bx(4.15, 6.05, -.1, 2.34, .03, .05, "#e3e1da"); a.door(5.2, 5.98, .08, 2.1, "silver", "#7f9a9a", z=.07); a.bx(4.35, 4.75, 1.45, 1.62, .05, .08, "#b8322c", big=False); a.bx(4.4, 4.7, 1.72, 1.88, .05, .08, "#3a2622", big=False)
    a.bx(6.6, 8.78, -.1, 2.34, .03, .04, "#8d9a98"); a.shop(6.65, 8.75, .25, 2.3, 2, "silver", "#c9d3d0", 7, seed=161, z=.05); [a.bx(u, u + .34, .12, .62, .5, .8, "#eceeee", big=False, skip="") for u in (7.0, 7.75, 8.2)] if False else None
    for u, c in ((3.85, "#2f5f4a"), (6.35, "#2f5f4a"), (9.02, "#e9e9e4")): a.bx(u - .07, u + .07, 2.02, 2.28, .22, .36, c, big=False, skip="")
    a.glow(5.6); a.glow(7.7)

def byeongwon(h):
    """병원(68): 흰 간판(강아지 그림은 얼룩무늬로만), 미닫이 유리, 세로 간판"""
    a = Fa(h, G1.HO, 6.35, ("#d9d4c6", "stucco"), X(16.5, 7.4), 6.2, side=("#b9b4a8", "stucco"), roof="#8f8b80"); W, D = h.W, h.W.D; wh = "#eef0ee"
    a.bx(.55, 6.1, 2.6, 6.2, .0, .22, ("#eef0ee", "stucco"), skip=""); a.bx(.5, 6.15, 6.2, 6.35, -.2, .3, "#b9ad94"); [a.bx(.5 if k == 0 else 6.08, .58 if k == 0 else 6.16, 2.55, 6.25, .0, .25, "#c9b48a", big=False) for k in (0, 1)]; a.txt(4.55, 3.95, 3.3, 2.3, "병원", wh, "#8f8fb0", .23); a.txt(1.05, 3.8, .8, 2.0, "경동", wh, "#b3a9c9", .23, vertical=True)
    for cu, cy, r, c in ((3.9, 5.2, .42, "#e9dcd6"), (5.1, 5.35, .5, "#e6dcd9"), (1.6, 3.35, .46, "#e3dfe6"), (4.5, 5.55, .25, "#d9cfcf"), (1.25, 3.0, .28, "#dcd6de")): disc(D, a.f, a.x(cu), a.g + cy, r, .228, c, 16)
    a.bx(.0, 6.2, 2.38, 2.62, .0, .3, ("#8d8a80", "stucco"), skip=""); a.bx(.0, 6.2, -.2, 2.4, .0, .03, "#e3e1d9"); a.bx(.55, .9, -.2, 2.4, .03, .2, ("#dcd9cf", "stucco")); a.bx(.05, .3, 1.6, 2.5, .03, .12, "#4a3a34", big=False)
    a.bx(1.05, 2.35, .0, 2.36, .03, .05, "#e3e1d9"); a.door(2.4, 3.35, .05, 2.12, "silver", "#a58a6a", z=.07); a.shop(3.5, 6.02, .28, 2.34, 2, "silver", "#6a7a74", 7, seed=171, z=.05); a.bx(.9, 6.2, -.25, .06, .0, .28, ("#a9a59a", "stone")); a.ac(5.35, .02, w=.95, hh=.72, z=.35); a.bx(4.2, 4.65, .05, .45, .4, .7, "#d87a2a", big=False, skip=""); fence_(h, a.at(4.1, .72), a.at(5.9, .72), a.g - .5, a.g + 1.2); a.bx(5.5, 6.05, 2.4, 3.05, .22, .5, "#2b2d2f", big=False, skip="")
    for sd in (1, -1): q = Fr(np.array(a.at(.25, .62)), a.f.n * sd); q.box(D, -.4, .4, a.g + 2.5, a.g + 6.3, .05, .13, PL("#f0f1f0"), skip=""); W.sign(q, 0, a.g + 3.9, .135, .7, 1.7, "병원", ("#f0f1f0", "#4a4a80"), vertical=True, bare=True); disc(D, q, 0, a.g + 5.7, .2, .137, "#d9b9cf", 12)
    a.glow(3); a.glow(4.8)

def guibin(h):
    """귀빈(68-1): 잿빛 돌판 3층, 모퉁이를 깎은 여성 맞춤복 가게. 1층 그림유리의 옷 그림은 연보라 무늬로만"""
    st = ("#a3a4a4", "stucco"); G, D, W = h.W.G, h.W.D, h.W; fr = "#3a3c3e"; gl = "#3f5a5c"; bl = "#22262a"; jn = "#7f8081"; top = 9.3; m = lambda p, q, o=.5: tuple((np.array(p) + q) / 2 + np.array(o)); E, Nn = D_, -N_
    Wl = G1.GB; n_ = Fa(h, Wl, top, st, m(Wl[0], Wl[1], Nn * .5), 3.62, g=max(float(h.hf(*X(23.6, 19.4))), float(h.hf(*X(21.3, 7.6)))) + .36, side=("#b3b0a6", "stucco"), roof="#8f9192"); g = n_.g
    class A2(Fa):                                                                       # 같은 몸통의 다른 면
        def __init__(s, p, q, lm, out):
            s.h, s.W, s.G, s.D = h, W, G, D; s.f, s.L = side(h, p, q, out); s.g = g; s.k = s.L / lm; s.top = top; s.base = g; from baedari_book import P; s.p = P(h, s.f, s.L, 0, lm * 100, gy=g, sc=.01); s.p.s = s.k / 100; s.f.box(G, -s.L / 2, s.L / 2, g - .8, g + top, .0, .03, M(*st), skip="b")
    P5 = Wl[4]; P0, P3 = Wl[0], Wl[3]; t = lambda p, q: (q, p)
    c_ = A2(P5, P0, 1.75, E * .6 + Nn); w_ = A2(P3, P5, 8.81, E)                                                     # 모깎기(왼쪽 = 샛길 쪽), 샛길 쪽(왼쪽 = 남쪽 끝)
    for q, L in ((n_, 3.62), (c_, 1.75), (w_, 8.81)): q.joints(.0, top, 1.2, .62, jn); q.bx(-.02, L + .02, top - .02, top + .1, -.25, .08, "#a9aaaa"); q.bx(-.02, L + .02, 5.6, 5.68, .03, .07, "#8a8b8b"); q.bx(-.02, L + .02, 2.28, 2.34, .03, .07, "#8a8b8b")
    def W2(q, u0, u1, y0=3.3, y1=4.88, n=2, cu=None):
        for y in (y0, y0 + 2.72): q.bx(u0 - .12, u1 + .12, y - .14, y1 + y - y0 + .1, .03, .09, fr); q.win(u0, u1, y, y + y1 - y0, n, "#2a2c2e", gl=gl, z=.09, mid=.24, low=1, curt=cu); q.bx(u0 - .16, u1 + .16, y - .2, y - .12, .03, .16, "#8a8b8b", big=False)
    W2(n_, .3, 1.25); W2(n_, 1.7, 2.65); W2(c_, .12, 1.52)
    U = lambda u: 8.81 - u; [W2(w_, U(b), U(a), n=2, cu=c) for a, b, c in ((.2, .95, None), (1.35, 2.35, None), (2.95, 4.1, "#2f8f88"), (4.65, 5.85, "#4a8f88"))]
    for y in (3.3, 6.02): w_.bx(U(8.3), U(6.35), y - .14, y + 2.0, .03, .09, fr); w_.win(U(8.2), U(6.45), y, y + 1.9, 2, "#2a2c2e", gl="#3f8f86", z=.09, mid=.22, low=2, curt="#9fd6c2")
    c_.bx(-.1, 1.85, -.9, -.02, .0, .45, ("#b9b8b4", "slab"), skip=""); c_.bx(-.1, 1.85, -.9, -.2, .45, .8, ("#b9b8b4", "slab"), skip=""); n_.bx(-.02, 3.64, -.9, .0, .0, .09, ("#8f9091", "slab")); w_.bx(-.02, 8.83, -.9, .0, .0, .09, ("#8f9091", "slab"))
    # 1층: 그림유리와 검은 문
    def pic(q, u0, u1, txt=True):
        q.bx(u0 - .08, u1 + .08, .02, 2.28, .03, .07, "#2b2d30"); q.bx(u0, u1, .3, 1.95, .07, .075, "#dfe9ea", skip="b"); q.bx(u0, u1, .3, 1.38, .075, .08, "#d6bfe3", skip="b"); q.bx(u0, u1, 1.99, 2.24, .07, .08, "#1a1c1e", skip="b"); rg = np.random.default_rng(int(u0 * 100) % 97 + 3)
        for _ in range(int((u1 - u0) * 5)): u = rg.uniform(u0 + .12, u1 - .12); y = rg.uniform(.45, 1.15); r = rg.uniform(.05, .13); disc(D, q.f, q.x(u), g + y, r, .083, ("#b694cc", "#c9a9da", "#a58ac4")[int(rg.integers(3))], 9); bar(q, (u, y), (u, y - r * 2.2), .083, .014, "#9a80b8", .004)
    pic(w_, U(5.9), U(3.15)); w_.txt(U(5.05), 1.78, 1.5, .15, "Whatever she wears,", "#dfe9ea", "#8a8ab0", .085); w_.txt(U(4.8), 1.58, 2.0, .15, "she brings them into fashion", "#dfe9ea", "#8a8ab0", .085)
    pic(w_, U(2.65), U(1.35)); w_.bx(U(1.3), U(.42), .02, 2.28, .03, .07, "#1d1f21"); w_.door(U(1.24), U(.48), .06, 2.2, "black", "#1f2224", z=.09)
    pic(w_, U(8.2), U(7.42)); w_.txt(U(7.81), 1.78, .7, .16, "FASHION", "#dfe9ea", "#8a8ac0", .085); w_.txt(U(7.81), 1.6, .62, .14, "DESIGN", "#dfe9ea", "#b9c3dc", .085); w_.bx(U(7.4), U(6.42), .02, 2.28, .03, .07, "#2b2d30"); w_.door(U(7.34), U(6.48), .06, 2.18, "black", "#1f2826", z=.09); w_.bx(U(7.28), U(7.22), .85, 1.45, .13, .17, "#2a9ad0", big=False)
    n_.bx(.1, 2.9, .0, 2.24, .03, .06, bl); n_.shop(.18, 2.8, .25, 2.15, 2, "black", "#4a4038", 3, seed=181, z=.07); c_.bx(.05, 1.62, .0, 2.24, .03, .06, bl); c_.shop(.12, 1.55, .25, 2.15, 1, "black", "#8a7a52", 3, seed=183, z=.07)
    n_.bx(2.95, 3.6, -.2, 2.3, .03, .1, st); w_.bx(-.02, U(8.35), -.3, 2.8, .03, .14, st)
    # 간판: 검은 띠와 붓글씨, 보라 꽃 무늬
    w_.bx(U(5.67), U(2.9), 2.66, 3.0, .03, .36, "#1f2123", skip=""); w_.txt(U(4.6), 2.84, 2.0, .4, "여성 맞춤복 전문점", "#1f2123", "#eceeec", .37); w_.bx(U(1.6), U(.0), 2.66, 2.94, .03, .36, "#1f2123", skip=""); w_.txt(U(.85), 2.8, 1.55, .26, "WOMAN TOTAL BOUTIQUE", "#1f2123", "#d9dcda", .37)
    for q, u, s_ in ((w_, U(2.35), 1.0), (c_, .62, .92), (n_, 1.25, .78)):
        q.bx(u - .05, u + .05, 2.5, 3.0, .03, .395, "#1f2123", big=False, skip=""); q.bx(u + .55 * s_, u + .66 * s_, 2.84, 3.1, .03, .408, "#1f2123", big=False, skip="")
        [q.txt(u - .28 * s_ + .5 * s_ * i, 2.84 - .03 * i, 1.0 * s_, 1.1 * s_, c, "#22251f", "#e3e9cf", .4) for i, c in enumerate("귀빈")]; [disc(D, q.f, q.x(u + .62 * s_ + dx * s_), g + 2.98 + dy * s_, r * s_, .41 + .006 * k, c, 12) for k, (dx, dy, r, c) in enumerate(((0, .05, .2, "#c9bfe6"), (.13, -.08, .17, "#dcd3ee"), (-.08, -.1, .14, "#b3a6dc"), (.04, .0, .08, "#8a7cc4")))]
    n_.bx(.0, 3.0, 2.5, 2.56, .03, .2, "#1f2123"); w_.awn(U(1.35), U(.0), 2.3, 2.72, 1.0, "#e6e4dc", lip=.1); w_.bx(U(6.95), U(6.75), 2.75, 3.1, .03, .22, "#9a9c9a", big=False, skip="")
    for s, o in ((22.5, 8.05), (22.6, 7.35)): x, z = X(s, o - .25); y = h.gy(x, z); cone_(D, x, z, y, .15, .2, .42, PL("#e6e5e0"), n=10); bush_mark(D, x, y + .78, z, .34, "shrub", 1.05); W.fences.append([round(x, 2), round(z, 2), .22, round(y - .3, 2), round(y + 1.2, 2)])
    w_.glow(U(4.5)); w_.glow(U(1.9)); n_.glow(1.5)

def lows(h):
    """샛길 서쪽의 낮은 집 둘: 누런 벽돌집(흰 윗벽, 창살 창 둘, 둥근 차양, 노란 가스 메타함)과 흰 집(옥빛 문)"""
    yb = ("#d09a52", "brick"); G, D, W = h.W.G, h.W.D, h.W; a = Fa(h, G1.BRK, 5.0, ("#e9e8e3", "stucco"), X(23.6, 24), 5.3, side=("#e3e2dc", "stucco"), roof="#8f8b7f"); g = a.g; L = 5.3
    a.f.quad(G, [(a.x(0), g + 4.95, .0), (a.x(L), g + 4.95, .0), (a.x(L), g + 5.9, .0), (a.x(0), g + 5.05, .0)], M("#e9e8e3", "stucco")); a.f.quad(G, [(a.x(L), g + 4.95, -.2), (a.x(0), g + 4.95, -.2), (a.x(0), g + 5.05, -.2), (a.x(L), g + 5.9, -.2)], M("#dcdbd5", "stucco")); D.beam(a.f.p(a.x(0), g + 5.06, -.1), a.f.p(a.x(L), g + 5.91, -.1), .22, .05, PL("#d3d2cc"))
    a.bx(.0, 4.62, -.3, 3.3, .0, .03, yb); a.bx(.0, L, -.5, .22, .0, .07, ("#7f8c98", "stucco")); nside, NL = side(h, X(22.95, 21.3), X(13.6, 20.9), -N_); nside.box(G, -NL / 2, NL / 2 - .1, g - .3, g + 2.9, .0, .03, M(*yb), skip="b")
    for u0, u1 in ((.55, 2.1), (2.95, 4.3)):
        a.win(u0, u1, 1.5, 2.66, 2, "#8a8378", gl="#8fa39a", z=.03); [a.bx(u - .012, u + .012, 1.42, 2.74, .12, .145, "#8f8a80", big=False, skip="") for u in np.arange(u0, u1 + .01, .13)]; [a.bx(u0, u1, y, y + .03, .1, .13, "#8f8a80", big=False, skip="") for y in (1.5, 2.0, 2.62)]
    n = 6; A = [(.03 + .6 * math.sin(t), 2.72 + .38 * math.cos(t)) for t in np.linspace(0, math.pi / 2, n + 1)]
    for (za, ya), (zb, yb_) in zip(A, A[1:]): v = [(a.x(.05), g + yb_, zb), (a.x(4.35), g + yb_, zb), (a.x(4.35), g + ya, za), (a.x(.05), g + ya, za)]; a.f.quad(G, v, M("#d9d2bd", "stucco")); a.f.quad(G, v[::-1], M("#bfb8a2", "stucco"))
    [D.beam(a.f.p(a.x(u), g + 2.72, .03), a.f.p(a.x(u), g + 2.72, .62), .03, .03, PL("#8d8a80")) for u in (.1, 1.5, 2.9, 4.3)]
    a.bx(4.25, 4.95, 1.25, 2.3, .03, .36, ("#d9b81e", "plain"), big=False, skip=""); a.bx(4.3, 4.9, 1.3, 2.25, .36, .37, "#e2c41e", big=False, skip="b"); a.txt(4.6, 2.08, .5, .12, "도시가스 메타함", "#e2c41e", "#3a3214", .375); a.bx(3.9, 4.08, .0, 1.05, .1, .26, "#9a7cae", big=False, skip=""); a.pipe(5.02, .3, 4.0, "#e9ebea", r=.03, z=.08); cone_(D, *a.at(4.5, .12), g + 3.15, .07, .07, .16, PL("#26282a"), n=8)
    rg = np.random.default_rng(29); [bush_mark(D, *(lambda q: (q[0], g + 5.35 + rg.uniform(0, .4), q[1]))(a.at(rg.uniform(.3, 4.3), -rg.uniform(.5, 1.6))), rg.uniform(.35, .6), "shrub", 1.1) for _ in range(12)]; tree_mark(G, *(lambda q: (q[0], g + 4.6, q[1]))(a.at(3.6, -2.4)), 4.2, "cherry", post=False)
    # 흰 집
    b = Fa(h, G1.LOW, 2.5, ("#eceeec", "stucco"), X(23.2, 28.7), 4.15, side=("#e3e2dc", "stucco"), roof="#a39f95"); b.bx(-.03, 4.18, 2.46, 2.56, -.15, .05, "#d9d8d2"); b.win(2.3, 3.05, 1.28, 1.88, 2, "#f0f0ec", gl="#5f8a72"); b.bx(.62, 1.3, .02, 1.95, .0, .05, "#3f8f8a"); b.bx(.55, 1.37, 1.95, 2.03, .0, .07, "#d9d8d2"); b.bx(.0, 4.15, -.5, .3, .0, .05, ("#9fb9c4", "stucco")); b.bx(3.45, 3.95, 1.72, 1.9, .0, .03, "#2a4f9a", big=False)
    # 좁은 틈 안쪽 막음, 귀빈 쪽 벽
    q0, q1 = X(21.9, 20.3), X(21.9, 21.25); fence_(h, q0, q1, g - 1, g + 3); [fence_(h, *v, g - 1, g + 3) for v in ((X(22.95, 21.3), X(22.75, 26.6)), (X(22.75, 26.6), X(22.5, 30.8)), (X(22.5, 30.8), X(16, 30.6)))]
    # 은빛 둥근 안전대 둘과 고무 화분
    for o in (22.3, 24.4):
        s0 = float(np.interp(o, (20, 30), (25.75, 25.0))) - .28; p, q = X(s0, o), X(s0 - .1, o + 1.5); h.hoop(p, q, h=.62, col="#c3c8cb", w=.11)
        for x, z in (p, q): y = h.gy(x, z); cone_(D, x, z, y, .075, .075, .2, PL("#1f2124"), n=10); cone_(D, x, z, y + .2, .076, .076, .12, PL("#e2b81e"), n=10)
    for s, o, r in ((24.0, 21.0, .5), (24.3, 27.2, .42), (24.15, 27.9, .46)): x, z = X(s, o); y = h.gy(x, z); cone_(D, x, z, y, .22, .27, .34, PL("#2b2f31"), n=10); bush_mark(D, x, y + .34 + r * .7, z, r, "shrub", 1.0); W.fences.append([round(x, 2), round(z, 2), .3, round(y - .3, 2), round(y + 1, 2)])

def tau(h):
    """타우커피(70): 남색 차양과 검은 창틀, 흰 틀 유리, 지붕 위 반달 창 장식과 흰 난간"""
    G, D, W = h.W.G, h.W.D, h.W; nv, bk = "#1b2a78", "#17191c"; P_ = G1.TAU; top = 6.3; n_ = Fa(h, P_, top, (bk, "stucco"), X(31.6, 8.6), 3.4, g=float(h.hf(*X(31.8, 7.6))) + .48, side=("#c9c6ba", "stucco"), roof="#8f9192"); g = n_.g
    class A2(Fa):
        def __init__(s, p, q, lm, out): from baedari_book import P; s.h, s.W, s.G, s.D = h, W, G, D; s.f, s.L = side(h, p, q, out); s.g = g; s.k = s.L / lm; s.top = top; s.base = g; s.p = P(h, s.f, s.L, 0, lm * 100, gy=g, sc=.01); s.p.s = s.k / 100
    w_ = A2(P_[1], P_[2], 12.46, -D_); w_.f.box(G, -w_.L / 2, w_.L / 2, g - .8, g + top, .0, .03, M("#e3e2dc", "stucco"), skip="b")
    # 길 쪽: 차양 둘, 음료 창과 문, 2층 창
    n_.bx(.0, 3.4, -.2, 2.1, .0, .03, "#1a1d20"); n_.win(.3, 1.55, .92, 2.0, 3, "#f0f0ec", gl="#3a3f40", z=.03); disc(D, n_.f, n_.x(.95), g + .5, .2, .04, "#e9ebf2", 14); n_.txt(.95, .22, .6, .14, "TAU COFFEE", "#1a1d20", "#e9ebf2", .04); n_.door(1.85, 2.75, .08, 2.02, "silver", "#33383a", z=.05); n_.bx(2.95, 3.4, -.2, 3.0, .03, .3, nv, skip=""); n_.txt(3.17, 1.5, .34, 2.3, "TAU COFFEE", nv, "#eef0f8", .31, vertical=True)
    n_.awn(.0, 3.4, 2.1, 2.62, .9, nv, lip=.2); n_.txt(2.5, 2.2, 1.0, .16, "TAU COFFEE", nv, "#eef0f8", .915); n_.awn(.0, 3.4, 3.02, 3.58, .9, nv, lip=.24); [n_.txt(u, 3.14, 1.0, .17, "TAU COFFEE", nv, "#eef0f8", .915) for u in (.8, 2.6)]
    n_.bx(.1, 3.3, 3.55, 5.0, .0, .04, "#101214"); n_.win(.3, 1.6, 3.62, 4.78, 2, bk, gl="#59666c", z=.04); n_.win(1.8, 3.1, 3.62, 4.78, 2, bk, gl="#59666c", z=.04); n_.bx(.0, 3.4, 5.15, 5.25, .0, .12, "#e6e5df"); [n_.bx(u - .006, u + .006, 5.3, 6.25, .0, .006, "#4a4d50", big=False, skip="b") for u in np.arange(.6, 3.3, .6)]
    # 샛길 쪽
    fw = "#eceeec"; w_.bx(.0, .55, -.2, 3.25, .03, .12, nv); w_.txt(.28, 1.7, .36, 2.3, "TAU COFFEE", nv, "#eef0f8", .13, vertical=True); w_.bx(.0, 12.46, 2.95, 3.35, .03, .14, ("#eceeec", "stucco"), skip=""); w_.bx(.6, 11.05, 2.3, 2.95, .03, .06, fw)
    w_.shop(.7, 5.6, .35, 2.28, 4, "silver", "#4a4038", 5, seed=191, z=.06); [w_.bx(a, b, 2.38, 2.86, .06, .075, "#b9c9c6", skip="b") for a, b in ((.75, 3.1), (3.2, 5.55), (5.9, 6.7), (7.5, 8.2), (8.55, 9.75), (9.85, 11.0))]; [w_.bx(u - .05, u + .05, .1, 2.95, .05, .12, fw, big=False) for u in (.65, 1.9, 3.15, 4.4, 5.62, 8.42, 9.28, 10.18, 11.08)]; w_.bx(.6, 5.65, -.2, .35, .03, .12, fw)
    for u0, u1 in ((5.84, 6.73), (7.46, 8.22)): w_.bx(u0 - .08, u1 + .08, .0, 2.3, .03, .08, "#a5714a"); w_.door(u0, u1, .1, 2.22, "black", "#4a5456", z=.1); [w_.bx(a, b, .08, 2.26, .08, .15, "#b07a50", big=False) for a, b in ((u0 - .04, u0 + .07), (u1 - .07, u1 + .04))]; w_.bx(u0 - .2, u1 + .2, -.35, .06, .03, .5, ("#5f5b57", "stone"), skip=""); fence_(h, w_.at(u0 - .2, .5), w_.at(u1 + .2, .5), g - 1, g + 1)
    w_.bx(6.85, 7.35, -.2, 6.2, .03, .16, ("#26282b", "gran")); w_.shop(8.5, 11.05, .12, 2.28, 3, "silver", "#4a4038", 5, seed=193, z=.06)
    w_.bx(.55, 11.1, 3.35, 5.05, .03, .06, "#101214"); [w_.win(a, b, 3.42, 4.98, n, bk, gl="#6a777c", z=.06, mid=.42, low=n, bar=.06) for a, b, n in ((.65, 3.4, 4), (3.5, 5.7, 3), (5.8, 6.8, 2), (7.4, 9.4, 2), (9.5, 11.05, 2))]; [(w_.bx(a, b, 3.5, 3.95, .1, .108, "#c3cccc", big=False, skip="b"), w_.txt((a + b) / 2, 3.72, b - a - .1, .24, "TAU COFFEE", "#c3cccc", "#6d7a7e", .112)) for a, b in ((.9, 2.2), (3.7, 5.3), (5.9, 6.7), (7.6, 9.2))]
    w_.awn(.0, 8.3, 5.0, 5.55, .7, nv, lip=.24); [w_.txt(u, 5.12, 1.2, .17, "TAU COFFEE", nv, "#eef0f8", .715) for u in (1.0, 3.2, 5.6, 7.6)]
    w_.bx(11.1, 12.46, -.4, 6.3, .03, .1, ("#202326", "gtile"), skip=""); w_.bx(11.45, 11.95, 2.38, 2.62, .1, .13, "#2a4f9a", big=False); w_.txt(11.7, 2.5, .36, .18, "178", "#2a4f9a", "#ffffff", .135)
    for sd in (1, -1): q = Fr(np.array(w_.at(12.2, .45)), w_.f.n * sd); q.box(D, -.3, .3, g + 3.1, g + 3.7, .05, .16, PL("#1f2338"), skip=""); W.sign(q, 0, g + 3.4, .165, .5, .36, "TAU COFFEE", ("#1f2338", "#e9ebf2"), bare=True)
    # 지붕 위: 반달 흰 창 둘, 흰 난간, 세운 글씨
    for u in (3.2, 6.0): A = [(u + .95 * math.cos(t), 6.3 + .95 * math.sin(t)) for t in np.linspace(0, math.pi, 13)]; [bar(w_, p, q, .0, .12, "#eceeec", .14) for p, q in zip(A, A[1:])]; [w_.D.tri(w_.f.p(w_.x(u), g + 6.3, -.02), w_.f.p(w_.x(p[0]), g + p[1], -.02), w_.f.p(w_.x(q[0]), g + q[1], -.02), PL("#a9c9d6")) for p, q in zip(A, A[1:])]; bar(w_, (u, 6.3), (u, 7.2), .0, .06, "#eceeec", .1)
    c = np.array(P_, float); cc = c.mean(0); R_ = [tuple(p + (cc - p) * .06) for p in c]
    for p, q in zip(R_, R_[1:] + R_[:1]): L = math.dist(p, q); [D.beam(V(p[0], g + y, p[1]), V(q[0], g + y, q[1]), .035, .035, PL("#eceeec")) for y in (6.75, 7.3)]; [D.beam(V(p[0] + (q[0] - p[0]) * k, g + 6.3, p[1] + (q[1] - p[1]) * k), V(p[0] + (q[0] - p[0]) * k, g + 7.3, p[1] + (q[1] - p[1]) * k), .025, .025, PL("#eceeec")) for k in np.arange(0, 1, .5 / L)]
    # 길가의 검은 판자 발판과 기둥 간판, 흰 걸상
    dk = Pg([X(29.9, 8.9), X(30.5, 7.75), X(31.9, 6.75), X(33.2, 6.75), X(33.3, 9.05), X(30.0, 9.85)]); y = g - .12; cap(G, dk, y + .1, M("#3a3432", "hwood")); ex = list(dk.exterior.coords); [G.quad(*v[::k], M("#2b2725", "hwood")) for p, q in zip(ex, ex[1:]) for v in ([V(p[0], y - .8, p[1]), V(q[0], y - .8, q[1]), V(q[0], y + .1, q[1]), V(p[0], y + .1, p[1])],) for k in (1, -1)]; W.raster.append(([tuple(p) for p in ex[:-1]], y + .1)); d2 = Pg([X(30.2, 7.75), X(31.8, 6.42), X(33.35, 6.42), X(33.3, 6.8), X(31.95, 6.8), X(30.55, 7.95)]); y2 = (y + .1 + float(h.gy(*X(32.4, 6.3)))) / 2; cap(G, d2, y2, M("#3a3432", "hwood")); ex2 = list(d2.exterior.coords); [G.quad(V(p[0], y2 - .5, p[1]), V(q[0], y2 - .5, q[1]), V(q[0], y2, q[1]), V(p[0], y2, p[1]), M("#2b2725", "hwood")) for p, q in zip(ex2, ex2[1:])]; W.raster.append(([tuple(p) for p in ex2[:-1]], y2))
    f, L = side(h, X(33.55, 7.0), X(33.2, 8.95), -D_); f = Fr(f.o, f.t, f.n); f.box(G, -L / 2, L / 2, y - .3, y + 6.2, -.3, .0, M("#6d7174", "hwood"), skip=""); [f.box(D, u, u + .02, y, y + 6.2, .0, .008, PL("#565a5c"), skip="b") for u in np.arange(-L / 2, L / 2, .22)]; disc(D, f, .1, y + 4.5, .42, .02, "#e9ecf2", 20); disc(D, f, .1, y + 4.5, .34, .026, "#3a5fa8", 20); f.box(D, .06, .14, y + 4.25, y + 4.7, .026, .032, PL("#e9ecf2"), skip="b"); f.box(D, -.08, .28, y + 4.64, y + 4.72, .026, .032, PL("#e9ecf2"), skip="b"); W.sign(f, .1, y + 3.75, .02, .95, .26, "TAU COFFEE", ("#6d7174", "#eef0f4"), bare=True); f.box(D, -.7, .75, y + 1.35, y + 3.2, .0, .03, PL("#c9d3e3"), skip=""); [f.box(D, -.55 + .33 * (k % 4), -.33 + .33 * (k % 4), y + 1.55 + .5 * (k // 4), y + 1.85 + .5 * (k // 4), .03, .035, PL(("#5f6f9a", "#8a93b0", "#3f4a78")[k % 3]), skip="b") for k in range(12)]; fence_(h, X(33.55, 7.0), X(33.2, 8.95), y - 1, y + 3)
    b = Fr(X(32.9, 7.9), -N_, -D_); b.box(D, -.7, .7, y + .1, y + .55, -.16, .16, PL("#eceeee"), skip=""); fence_(h, X(32.9, 7.2), X(32.9, 8.6), y - .5, y + 1); n_.glow(1.8); w_.glow(3); w_.glow(9.5)

def swan1(h):
    """스완빌리지 경동1차와 그 옆 헐린 터의 벽"""
    wl = ("#aaa59b", "stucco"); a = Fa(h, G1.SW1, 13.3, wl, X(44, 10.3), 12.86, side=("#a39e94", "stucco"), roof="#8f8b82"); D, G, W = h.W.D, h.W.G, h.W; rb = "#7a4a44"; wt = "#eceeee"
    a.bx(-.02, 12.88, 3.3, 3.95, .0, .12, ("#a29d93", "stucco"), skip=""); [a.txt(5.9 + .42 * i + (.2 if i > 4 else 0) + (.2 if i > 6 else 0), 3.62, .5, .5, c, "#a29d93", "#6a645a", .13) for i, c in enumerate("스완빌리지경동1차")]; [a.bx(-.02, 12.88, y, y + .1, .0, .04, rb, big=False) for y in (4.3, 7.0, 9.75)]; a.bx(-.05, 12.9, 13.15, 13.43, -.2, .18, ("#b9b4a9", "stucco"), skip="")
    a.bx(-.0, 12.86, -.2, 3.3, .0, .02, "#17191b"); [a.bx(u0, u1, -.3, 3.3, .02, .14, wl, skip="") for u0, u1 in ((-.02, .5), (5.3, 5.8), (12.3, 12.88))]; a.bx(.6, 5.2, .1, 2.6, .02, .05, "#5f7a72"); [a.bx(.6, 5.2, y, y + .03, .05, .06, "#4a625b", big=False, skip="b") for y in np.arange(.3, 2.6, .2)]
    [a.bx(u - .22, u + .22, 3.95, 13.15, .0, .16, ("#b3aea3", "stucco"), skip="") for u in (3.4, 9.1)]; a.f.quad(G, [(a.x(3.1), a.g + 13.3, .1), (a.x(9.4), a.g + 13.3, .1), (a.x(6.3), a.g + 14.2, .1), (a.x(6.3), a.g + 14.2, .1)], M(*wl)); a.f.quad(G, [(a.x(9.4), a.g + 13.3, .05), (a.x(3.1), a.g + 13.3, .05), (a.x(6.3), a.g + 14.2, .05), (a.x(6.3), a.g + 14.2, .05)], M(*wl)); [bar(a, p, q, .12, .2, "#b9b4a9", .2) for p, q in (((3.0, 13.3), (6.3, 14.25)), ((6.3, 14.25), (9.5, 13.3)))]
    for k in range(3):
        y = 4.55 + 2.72 * k; a.win(6.2, 7.0, y + .1, y + 1.75, 1, wt, gl="#5f8f96"); [a.win(u, u + .6, y + .5, y + 1.2, 1, wt, gl="#4a5a60") for u in (4.3, 7.8)]
        for u0, u1 in ((.6, 2.7), (9.6, 12.1)):                                          # 흰 줄 난간의 앞턱
            a.bx(u0, u1, y, y + 1.9, .0, .03, "#3a4448"); a.win(u0 + .1, u1 - .1, y + .1, y + 1.8, 2, wt, gl="#6a8a90", z=.03); a.bx(u0 - .06, u1 + .06, y - .1, y, .0, .5, ("#b9b4a9", "stucco"), skip=""); [a.bx(u0 - .05, u1 + .05, y + .1 + .2 * j, y + .2 + .2 * j, .44, .5, wt, big=False, skip="") for j in range(5)]; [a.bx(u, u + .05, y, y + 1.0, .03, .5, wt, big=False, skip="") for u in (u0 - .05, u1)]; a.ac((u0 + u1) / 2, y + .02, w=.8, hh=.6, z=.08)
    for u0, u1 in ((.5, 2.8), (9.5, 12.2)): A = [((u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(t), 12.1 + .75 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]; [bar(a, p, q, .05, .12, "#c9c4b9", .1) for p, q in zip(A, A[1:])]
    w2, L2 = side(h, G1.SW1[1], G1.SW1[2], -D_)
    for k in range(3):
        for u in (-L2 / 2 + 2.2, L2 / 2 - 2.4): y = a.g + 4.6 + 2.72 * k; w2.box(D, u - 1.0, u + 1.0, y, y + 1.7, .0, .03, PL("#4a5a60"), skip="b"); w2.box(G, u - 1.1, u + 1.1, y - .1, y, .0, .5, M("#b9b4a9", "stucco"), skip=""); [w2.box(D, u - 1.1, u + 1.1, y + .1 + .2 * j, y + .2 + .2 * j, .44, .5, PL(wt), skip="") for j in range(5)]
    [w2.box(D, -L2 / 2, L2 / 2, a.g + y, a.g + y + .1, .0, .04, PL(rb), skip="b") for y in (4.3, 7.0, 9.75)]
    # 헐린 터: 허문 집의 벽이 남은 옆벽과 뒤벽
    for (p, q, hh, c) in ((X(37.55, 7.9), X(37.65, 20.5), 2.5, "#dcd3ba"), (X(33.1, 20.6), X(37.6, 20.6), 2.2, "#c9bfa8")): f, L = side(h, p, q, -D_ if q[1] - p[1] > 5 else -N_); y = float(h.gy(*((np.array(p) + q) / 2 - D_ * .3))); f.box(G, -L / 2, L / 2, y - .8, y + hh, -.22, .0, M(c, "stucco"), skip=""); f.box(D, -L / 2, L / 2, y + hh, y + hh + .06, -.26, .04, PL("#8d8a80"), skip=""); [f.box(D, u, u + .6, y + .2, y + 1.1, .0, .01, PL(c2), skip="b") for u, c2 in ((-L / 2 + .8, "#c07a4a"), (L / 2 - 1.6, "#a9a594"))]; fence_(h, p, q, y - 1, y + 2.5)
    x, z = X(37.55, 7.85); y = h.gy(x, z); cone_(D, x, z, y, .06, .06, 2.7, PL("#6a655c"), n=8); [fence_(h, X(33.4, 9.3), X(33.0, 20.6), y - 2, y + 3)]

def yard(h):
    """타우커피 뒤 시멘트 마당과 자모원 주차장 사이의 붉은 벽돌 담, 길가 기둥"""
    G, D = h.W.G, h.W.D; bk = M("#a8492f", "brick"); p, q = np.array(X(30.3, 28.65)), np.array(X(39.2, 28.75)); L = float(np.linalg.norm(q - p)); f = Fr((p + q) / 2, (q - p) / L, -N_); y = [float(h.gy(*(p + (q - p) * k - N_ * .5))) for k in (0, 1)]; n = 5
    for i in range(n): a, b_ = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; g = y[0] + (y[1] - y[0]) * (i + .5) / n; f.box(G, a, b_, g - .6, g + 1.5, -.11, .11, bk, skip=""); f.box(D, a, b_, g + 1.5, g + 1.57, -.14, .14, PL("#8a3d2a"), skip=""); f.box(D, a, b_, g - .3, g + .22, .11, .125, PL("#5f7a5a"), skip="b")
    f2 = Fr(p, (q - p) / L, -N_); f2.box(G, -.5, .02, y[0] - .6, y[0] + 1.95, -.26, .26, bk, skip=""); f2.box(D, -.54, .06, y[0] + 1.95, y[0] + 2.05, -.3, .3, PL("#8a3d2a"), skip=""); [f2.box(D, -.42 + .24 * k, -.24 + .24 * k, y[0] + .75, y[0] + 1.55, .26, .275, PL(c), skip="b") for k, c in enumerate(("#eceae2", "#d9c9c6"))]
    fence_(h, tuple(p - (q - p) / L * .5), tuple(q), min(y) - 1, max(y) + 1.8)
    for s, o in ((34.2, 30.0),): x, z = X(s, o); h.car(x, z, math.atan2(-D_[1], D_[0]) + math.pi, "suv", "#eef0f0")
