"""개항로 애관극장 앞: 스완빌리지 2차에서 1차까지 백 미터, 우현로50번길로 내려가는 샛길 — 답동성당 장면. (2027-01-02)
자리: 국토교통부 건물 자료와 카카오 거리사진(2025년 7월) 아홉 자리 스물두 방향을 한꺼번에 푼 값(dapdong_ae1_geo.py). 앞면·간판·바닥·길 너비도 같은 사진에서 쟀어요.
간판은 실제 상호예요(전화번호·임대 펼침막·회사 표지는 빼고, 영화 포스터와 그림은 비슷한 빛깔 무늬로만).
어림한 것: 집 뒤와 옥상, 가게 안, 길 높이(±30 cm), 화물차에 가린 64-1 번지 1층, 애관극장 문 안쪽."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, P, body
import dapdong_ae1_geo as G1
from dapdong_ae1_geo import X, D_, N_, O_, cl, yn, ys, kn, ks, Y, WS, ES, LW, LE
ZONE = [tuple(q) for q in G1.ZONE]; GONE = []; WH_, YE = "#e6e5df", "#e2b41c"
ALY = [(-79.6, -11.86), (-84, -12.15), (-88, -12.42), (-91.4, -12.6), (-96.3, -12.55), (-101.2, -12.42), (-106, -12.33)]      # 샛길: z → 높이
CTL = [(*X(s, o), Y(s)) for s in np.arange(-44, 60, 6.) for o in (-14, -8, -4, 0, 4, 7.5)] + [(*X(s, 14.), Y(s) + .05) for s in (-40, -34, -28, -22, -16, -8, 0, 8, 16)] + [(x, z, float(np.interp(-z, [-q[0] for q in ALY], [q[1] for q in ALY])) + d) for z in (-80, -83, -86, -89, -91.4, -94, -96.5, -99, -101.5) for x, d in ((16, .0), (19.5, .0), (22.5, .0), (25.5, .0), (28.5, .05), (33, .2)) if z > -97 or 18 < x < 29] + [(40, -84, -11.0), (45, -84, -10.4), (36, -96, -11.95), (44, -96, -11.45), (40, -90, -11.4), (48, -97, -11.1)]
def LN_(f, a, b, n=2.): return [X(s, f(s)) for s in np.r_[np.arange(a, b, n), b]]
def strip(f, g, a, b, n=2.): return Pg(LN_(f, a, b, n) + LN_(g, a, b, n)[::-1]).buffer(0)
C_ = lambda v: lambda s: v

class Fa:
    """집 한 채의 앞면: u 는 길에서 보아 왼쪽 끝에서 잰 m(거리사진에서 잰 폭 lm 을 실제 폭에 맞춰요), 높이는 앞 보도에서"""
    def __init__(s, h, poly, top, wall, front, lm, side=None, g=None, **k):
        s.h, s.W, s.G, s.D = h, h.W, h.W.G, h.W.D; r = Pg(poly); s.g = float(h.hf(*front)) + .13 if g is None else g; (s.f, s.L), = body(h, poly, s.g - .03, s.g + top, wall, [front], side=side or wall, par=k.pop("par", 0), st=k.pop("st", 0), **k); s.k = s.L / lm; s.top = top; s.base = s.g
        s.p = P(h, s.f, s.L, 0, lm * 100, gy=s.g, sc=.01); s.p.s = s.k / 100
    def x(s, u): return u * s.k - s.L / 2
    def c(s, c): return M(*c) if isinstance(c, tuple) else PL(c) if isinstance(c, str) else c
    def bx(s, a, b, y0, y1, z0, z1, c, big=None, **k): s.f.box((s.G if (b - a) * (y1 - y0) > 1.2 else s.D) if big is None else (s.G if big else s.D), s.x(a), s.x(b), s.g + y0, s.g + y1, z0, z1, s.c(c), **k)
    def q(s, a, b, y0, y1): return a * 100, b * 100, 391.5 - (y1 - 2.5) * 100, 391.5 - (y0 - 2.5) * 100
    def win(s, a, b, y0, y1, n, fc, **k): s.p.win(*s.q(a, b, y0, y1), n, fc, k.pop("gl", fc), **k)
    def shop(s, a, b, y0, y1, n=1, sash="silver", back="#3a4143", kd=5, seed=7, z=.03): s.p.shop(*s.q(a, b, y0, y1), n, sash, back, kd, seed, z)
    def door(s, a, b, y0, y1, sash="black", col="#3a3f42", z=.05): s.p.door(*s.q(a, b, y0, y1), sash, col, z)
    def txt(s, u, y, w, hh, t, bg, fg, z, **k): s.W.sign(s.f, s.x(u), s.g + y, z, w, hh, t, (bg, fg), bare=True, **k)
    def awn(s, a, b, y0, y1, out, col, lip=.14, stripe=None, z0=.03): awning(s.h, s.f, s.x(a), s.x(b), s.g + y0, s.g + y1, out, col, lip, stripe, z0)
    def glow(s, u, y=2.2, z=.9): glow(s.h, s.f, s.x(u), s.g + y, z)
    def at(s, u, z): return s.f.uv(s.x(u), z)
    def pipe(s, u, y0, y1, c="#d6d4cd", r=.05, z=.12): q = s.at(u, z); cone_(s.D, q[0], q[1], s.g + y0, r, r, y1 - y0, PL(c), n=8)
    def ac(s, u, y, w=.85, hh=.62, z=.05): s.p.ac(u * 100, None, y=s.g + y, w=w, hh=hh, z=z)
    def joints(s, y0, y1, du, dy, c="#8f8e8a", u0=0., u1=None, w=.007):
        u1 = s.L / s.k if u1 is None else u1; [s.bx(u0, u1, y - w, y + w, .0, .007, c, big=False, skip="b") for y in np.arange(y0 + dy, y1 - .05, dy)]; [s.bx(u - w, u + w, y0, y1, .0, .007, c, big=False, skip="b") for u in np.arange(u0 + du, u1 - .05, du)]
def awning(h, f, x0, x1, y0, y1, out, col, lip=.14, stripe=None, z0=.03):
    G_ = h.W.G; n = max(1, round((x1 - x0) / stripe[1])) if stripe else 1
    for i in range(n):
        p, q = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; c = M(stripe[0] if stripe and i % 2 else col, "stucco"); v = [(p, y0 + lip, out), (q, y0 + lip, out), (q, y1, z0), (p, y1, z0)]; f.quad(G_, v, c); f.quad(G_, [(a, b - .03, d) for a, b, d in v[::-1]], shade(c, .28)); v = [(p, y0, out), (q, y0, out), (q, y0 + lip, out), (p, y0 + lip, out)]; f.quad(G_, v, c); f.quad(G_, v[::-1], shade(c, .2))
    for xx in (x0, x1): v = [f.p(xx, y0 + lip, out), f.p(xx, y1, z0), f.p(xx, y0 + lip, z0)]; G_.tri(*v, M(col, "stucco")); G_.tri(*v[::-1], M(col, "stucco"))

def build():
    import dapdong_ae1k as K, dapdong_ae1n as N, dapdong_ae1s as S
    h = Hand("ae1", ZONE, CTL, seed=1663, join="dapdong_ae1", free=[[X(-45, 15), X(-5, 14), X(20, 17), (19, -79), (-45, -79)]]); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    HB = unary_union([Pg(getattr(G1, k)) for k in "SW2 S3 KB IU WH AV BB RB JP HO GB TAU SW1 CH".split()] + [K.FOOT]); A("conc", HB.buffer(-.1), lift=-.06, walk=False)
    # 찻길과 샛길
    road = strip(kn, ks, WS - 2, ES + 2); al = Pg(LW + [X(20.5, 4.0), X(34.7, 4.0)] + LE); rd = unary_union([road, al]).buffer(.02).buffer(-.02)
    HN = HB.buffer(-.02); side_ = lambda g: g.difference(rd).difference(HN)
    # 남쪽: 주차장과 벽돌 화단, 헐린 터, 스완1차 앞마당, 타우커피 뒤 시멘트 마당
    A("lot", side_(Pg([X(-28.3, 7.45), X(-23.7, 7.45), X(-23.7, 9.1), X(-18.7, 9.1), X(-18.9, 17), X(-19.5, 24), X(-37.4, 24), X(-37.4, 19.0), X(-33.9, 19.0), X(-31.3, 8.7), X(-28.3, 8.7)])), col="#a7a396", mat="stucco", lift=.1)
    for q in ([X(-31.25, 7.57), X(-28.35, 7.57), X(-28.35, 8.75), X(-31.25, 8.75)], [X(-23.6, 8.05), X(-18.75, 7.95), X(-18.8, 9.05), X(-23.6, 9.1)]): A("soil", side_(Pg(q)), col="#5f5a44", mat="turf", lift=.5, walk=False)
    A("conc", side_(Pg([X(37.6, 7.9), X(51.8, 7.9), X(51.8, 11.6), X(37.6, 11.6)])), col="#b4b7a0", mat="stucco", lift=.1); A("conc", side_(Pg([X(33.4, 7.8), X(37.7, 7.7), X(37.9, 21), X(33.0, 21)])), col="#b9b6ac", mat="stucco", lift=.12)
    A("conc", side_(Pg([X(29.0, 22.55), (23.2, -79.0), (39, -79.0), (44.6, -82), (33.6, -88.2), (30.5, -99), (27.5, -88.0)])), col="#b7b3a6", mat="stucco", lift=.08)
    A("conc", side_(Pg([X(33.0, 20.5), X(38, 20.5), X(38, 9), X(52, 9), X(52, 30), X(33, 30)])), col="#9d9a8f", mat="stucco", lift=.05, walk=False)
    # 북쪽: 은행나무 꽃밭, 스완2차 주차장 바닥(보도까지), 판자 마당, 애관극장 옆 차고 길
    bed = Pg([X(-37.6, -8.3), X(-36.15, -8.3), X(-36.15, -5.9), X(-31.95, -5.8), X(-31.95, -3.75), X(-37.6, -3.6)]); A("soil", bed, col="#6f6a48", mat="turf", lift=.24, walk=False)
    A("deck", side_(Pg([X(-26.9, -5.9), X(-22.1, -5.9), X(-22.1, -4.2), X(-26.9, -4.15)])), col="#4a3a34", mat="hwood", lift=.28); A("lot", side_(Pg([X(-31.95, -6.0), X(-26.9, -6.0), X(-26.9, -4.15), X(-31.95, -4.2)])), col="#56615a", mat="stucco", lift=.1)
    A("lot", Pg([X(4.5, -4.4), X(9.0, -4.6), X(8.3, -7), X(8.3, -40), X(4.5, -40)]).difference(HB), col="#4f4f52", mat="asph2", lift=.1)
    # 보도: 잿빛·흰 블록, 귀빈 앞은 벽 옆 흰 판과 붉은 벽돌
    north = strip(C_(-14.), kn, WS - 2, ES + 2).difference(rd); A("wblock", north, col="#c4c7c6", mat="bpave", lift=.13)
    gr = Pg([X(19.9, 5.0), X(19.9, 9.0), X(22.4, 9.5), X(22.4, 20.9), *LW[2:]]).buffer(0).difference(rd); GP = Pg(G1.GB); wy = GP.buffer(1.5, join_style=2); A("wblock", gr.intersection(wy), col="#d6d1c8", mat="bpave", lift=.13); A("wblock", gr.difference(wy), col="#9c6a5c", mat="bpave", lift=.13)
    al2 = Pg([X(22.0, 20.9), *LW[2:0:-1], LW[0], (17.0, -79.0), X(22.3, 31)]).buffer(0).difference(rd); ks2 = al2.intersection(Pg([*LW[:3], *[(x - .95, z) for x, z in LW[:3]][::-1]])); A("wblock", ks2, col="#9d9a84", mat="bpave", lift=.13); A("wblock", al2.difference(ks2), col="#a3685a", mat="bpave", lift=.13)
    A("soil", Pg([X(22.6, 20.2), X(22.6, 21.3), X(13.6, 20.9), X(13.6, 20.2)]), col="#8a7a66", mat="stucco", lift=.08, walk=False)          # 귀빈과 벽돌집 사이 좁은 틈
    south = strip(ks, C_(24.), WS - 2, ES + 2).difference(rd); A("wblock", south.intersection(strip(ks, C_(8.9), WS - 2, 21)), col="#c4c7c6", mat="bpave", lift=.13); A("wblock", south.intersection(strip(ks, C_(8.0), 29, ES + 2)), col="#c4c7c6", mat="bpave", lift=.13); A("conc", Z.difference(h.used).difference(rd), col="#9c998e", mat="stucco", lift=.05, walk=False)
    A("road", Z.difference(h.used), col="#7a7977", mat="asph", lift=.0)
    h.kerbed(("wblock", "conc", "lot"), ("road",), w=.17, gutter=.45, col="#c6c3ba"); [h.crossing(*X(s, o), r) for s, o, r in ((-29.4, kn(-29.4), 2.6), (6.6, kn(6.6), 1.9), (-26, ks(-26), 2.6), (44, ks(44), 4.5), (22.9, 6.45, 1.5), (31.1, 6.75, 1.5))]; marks(h); h.bake()
    N.houses(h); K.theater(h); S.houses(h); street(h); return h

def marks(h):
    P_ = h.paint; LN = lambda q, wd=.13, c=YE, **k: P_(LineString(q).buffer(wd / 2, cap_style=2, join_style=2), c, trim=False, **k); yk = dict(lift=.009)
    LN(LN_(cl, WS, ES), .17, **yk); LN(LN_(yn, WS, ES), .15, **yk); LN(LN_(ys, WS, -32.6), .15, **yk); LN(LN_(ys, -19.6, 17.2), .15, **yk); [LN(LN_(ys, s, s + 1.5, .5), .15, **yk) for s in np.arange(-31.9, -21, 3.0)]
    LN([X(17.2, ys(17.2)), X(19.0, 5.2), X(20.6, 5.08), X(22.3, 5.15), X(24.2, 5.75), X(25.05, 6.67), X(25.6, 7.6), X(26.05, 8.6), X(26.35, 10.5), X(26.38, 13.5), X(26.15, 20), (20.35, -86.9), (19.4, -79.6)], .15, **yk)                     # 귀빈 모퉁이를 돌아 샛길 서쪽
    LN([(23.45, -86.6), X(28.95, 20), X(29.3, 14), X(29.3, 10.2), X(29.45, 8.6), X(30.0, 7.2), X(30.75, 6.45), X(31.7, 5.98), X(32.7, 5.75), X(34.7, 5.55), X(37.2, ys(37.2))], .15, **yk); [LN([(23.25 - .11 * k, -85.2 + k), (23.25 - .11 * (k + 1.3), -83.9 + k)], .15, **yk) for k in (0, 2.5)]; [LN(LN_(ys, s, s + 1.5, .5), .15, **yk) for s in np.arange(38.6, 50, 3.0)]
    # 북쪽 차로의 붉은 바닥과 붉은 가로줄, 과속방지턱(노랑·흰 빗금), 30 표시
    P_(strip(yn, lambda s: cl(s) - .1, WS, -31.6), "#a8433c", lift=.005, trim=False); [P_(strip(yn, lambda s: cl(s) - .1, s, s + w), "#b4615b", lift=.005, trim=False) for s, w in ((-27.9, 1.1), (-24.7, .95), (-21.5, 1.0), (-18.3, 1.1), (-15.1, 1.1), (-12.0, 1.1))]
    hp = strip(yn, ys, WS, -38.5); P_(hp, "#e9e7df", lift=.017, trim=False)
    for k in np.arange(-3.0, 5.6, .95): P_(Pg([X(WS - 1, k), X(WS - 1, k + .45), X(-38.5, k + 1.1), X(-38.5, k + .65)]).intersection(hp), "#dfa926", lift=.022, trim=False)
    c = X(-27.2, 3.1); ring = Point(*c).buffer(1.2, 24); P_(ring, "#a5483f", lift=.006, trim=False); P_(ring.buffer(-.22), "#e6e5df", lift=.01, trim=False); ftext(h, c, tuple(D_), "30", 1.5, 1.5, "#3b3c3e", lift=.014)
    [ftext(h, X(s, 2.9), tuple(D_), t_, 3.0, 1.75, "#e9e7df", lift=.012) for s, t_ in ((-31.4, "노인"), (-33.45, "보호"), (-35.5, "구역"))]
    # 남쪽 차로: 가위표와 왼쪽으로 굽는 화살표, 샛길 어귀의 화살표와 가위표
    def no_turn(L_):
        P_(Pg([L_(0, -.08), L_(1.1, -.08), L_(1.1, .08), L_(0, .08)]), WH_, lift=.01, trim=False); [P_(LineString([L_(1.2, -.6 * k), L_(2.6, .6 * k)]).buffer(.09, cap_style=2), WH_, lift=.01, trim=False) for k in (1, -1)]; P_(Pg([L_(2.9, -.08), L_(4.2, -.08), L_(4.9, .3), L_(5.0, .05), L_(5.9, .75), L_(4.6, .95), L_(4.7, .62), L_(4.1, .1), L_(2.9, .08)]), WH_, lift=.01, trim=False)
    no_turn(lambda a, b: X(15.9 + a, 3.5 + b)); O2 = (27.9, 8.9); [P_(LineString([X(O2[0] - .55 * k, O2[1] - .5), X(O2[0] + .55 * k, O2[1] + .5)]).buffer(.08, cap_style=2), WH_, lift=.01, trim=False) for k in (1, -1)]; P_(Pg([X(27.82, 9.7), X(27.98, 9.7), X(27.98, 11.2), X(28.35, 11.2), X(27.9, 12.3), X(27.45, 11.2), X(27.82, 11.2)]), WH_, lift=.01, trim=False)
    for s, o, r, c in ((26.44, 3.39, .36, "#6a5a48"), (24.05, 4.7, .36, "#6a5a48"), (24.35, 6.1, .34, "#7f6f5a"), (24.95, 6.75, .3, "#7f6f5a"), (14.66, 5.4, .36, "#6a5a48"), (-37.2, .42, .34, "#6a5a48")): P_(Point(*X(s, o)).buffer(r, 14), c, lift=.011, trim=False); P_(Point(*X(s, o)).buffer(r - .08, 14), "#8d7d66", lift=.015, trim=False)
    for s, o, a, b, c in ((-9.6, 6.55, .4, .26, "#8a6f4a"), (-9.95, 5.1, .42, .22, "#8f7f5c"), (.05, 6.75, .42, .3, "#8a6f4a"), (-28.0, 6.5, .5, .36, "#8a6f4a"), (4.38, -3.34, .42, .3, "#8a6f4a"), (3.35, -1.7, .4, .22, "#5f5a50"), (11.98, 5.45, .9, .2, "#5f5a50"), (24.5, -1.25, .34, .2, "#8f7f5c"), (5.9, 5.5, .55, .2, "#5f5a50")): P_(Pg([X(s - a, o - b), X(s + a, o - b), X(s + a, o + b), X(s - a, o + b)]), c, lift=.011, trim=False)
    # 보도의 흰 블록·짙은 블록 얼룩
    rg = np.random.default_rng(63)
    for s in np.arange(WS + .6, ES - .5, .62):
        for o0, o1 in ((-5.0, kn(s) - .25), (ks(s) + .25, 7.6)):
            for o in np.arange(o0, o1, .33):
                if rg.random() < .2: q = Pg([X(s, o), X(s + .6, o), X(s + .6, o + .31), X(s, o + .31)]); any(k_ == "wblock" and c_ == "#c4c7c6" and g_.contains(q) for k_, g_, _, c_, *_r in h.P) and P_(q, "#eceded" if rg.random() < .72 else "#9fa3a4", lift=.006, trim=False)

def lamp2(h, s, o):
    """흰 쇠기둥에 유리등 둘, 밑동에 누런 띠"""
    x, z = X(s, o); D, W = h.W.D, h.W; g = h.gy(x, z); w = PL("#eceeee"); cone_(h.W.G, x, z, g, .095, .085, 1.45, M("#eceeee", "stucco"), n=10); cone_(D, x, z, g + 1.42, .13, .13, .16, PL("#b08a2c"), n=10); cone_(h.W.G, x, z, g + 1.55, .075, .06, 2.75, M("#eceeee", "stucco"), n=10); D.beam(V(x - .55 * D_[0], g + 4.05, z - .55 * D_[1]), V(x + .55 * D_[0], g + 4.05, z + .55 * D_[1]), .055, .055, w); cone_(D, x, z, g + 3.0, .1, .1, .1, PL("#b08a2c"), n=8)
    for k in (-1, 1): a, b = x + .55 * k * D_[0], z + .55 * k * D_[1]; cone_(D, a, b, g + 4.0, .04, .09, .16, w, n=8); cone_(D, a, b, g + 4.16, .1, .17, .32, PL("#f4e3b8"), n=6); cone_(D, a, b, g + 4.48, .2, .05, .16, w, n=6); cone_(D, a, b, g + 4.64, .03, .01, .1, w, n=6); h.W.shopglow.append([round(a, 2), round(g + 4.3, 2), round(b, 2)])
    W.fences.append([round(x, 2), round(z, 2), .12, round(g - .3, 2), round(g + 2.4, 2)])
def pole(h, s, o, hh, r=.035, c="#d9dbda"): x, z = X(s, o); g = h.gy(x, z); cone_(h.W.D, x, z, g - .05, r, r, hh, PL(c), n=8); h.W.fences.append([round(x, 2), round(z, 2), .1, round(g - .3, 2), round(g + 2.2, 2)]); return x, z, g
def plate(h, x, z, n, draw):                                                          # 기둥에 단 표지판의 틀: n = 보는 쪽
    n = np.array(n, float); return draw(Fr((x, z), np.array((n[1], -n[0])), n))
def disc(D, f, u, y, r, z, c, n=18): [D.tri(f.p(u, y, z), f.p(u + r * math.cos(a), y + r * math.sin(a), z), f.p(u + r * math.cos(b), y + r * math.sin(b), z), PL(c)) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]; [D.tri(f.p(u, y, -z), f.p(u + r * math.cos(b), y + r * math.sin(b), -z), f.p(u + r * math.cos(a), y + r * math.sin(a), -z), PL("#9a9da0")) for a, b in zip(np.linspace(0, 6.2832, 13), np.linspace(0, 6.2832, 13)[1:])]
def hump_sign(h, s, o, hh, n, off=0.):
    """과속방지턱 표지(빨간 테 노란 세모)"""
    (x, z), D = X(s, o), h.W.D; g = h.gy(x, z); f = Fr((x + n[0] * off, z + n[1] * off), np.array((n[1], -n[0])), np.array(n)); y = g + hh
    if not off: pole(h, s, o, hh + .5)
    for r, zz, c in ((.5, .045, "#c8322c"), (.37, .055, "#e8b82a")): D.tri(f.p(-r, y - r * .55, zz), f.p(r, y - r * .55, zz), f.p(0, y + r * 1.16, zz), PL(c))
    D.tri(f.p(.5, y - .28, .035), f.p(-.5, y - .28, .035), f.p(0, y + .58, .035), PL("#9a9da0")); f.box(D, -.2, .2, y - .15, y - .1, .055, .062, PL("#26282a"), skip="b"); f.box(D, -.13, .13, y - .1, y - .05, .055, .062, PL("#26282a"), skip="b")

def busstop(h):
    """애관극장 정류소 표지: 노란 머리의 세모난 네모 기둥(인천 마을버스 표지), 흰 판에 이름"""
    x, z = G1.DF.T(1047.27, 370.33); f = Fr((x, z), D_, N_); D, W = h.W.D, h.W; g = h.gy(x, z); cone_(D, x, z, g, .05, .05, .62, PL("#4a4c4e"), n=8); f.box(h.W.G, -.27, .27, g + .6, g + 2.18, -.06, .06, M("#3a3c40", "plain"), skip=""); f.box(D, .265, .3, g + .62, g + 2.16, -.062, .062, PL("#e6b81e"), skip="")
    for k in (1, -1):
        q = Fr((x, z), D_ * k, N_ * k); q.box(D, -.13, .13, g + 1.86, g + 2.06, .06, .075, PL("#e6b81e"), skip="b"); q.box(D, -.1, .1, g + 1.92, g + 2.02, .075, .08, PL("#3a3c40"), skip="b"); W.sign(q, 0, g + 1.72, .07, .46, .17, "애관극장", ("#3a3c40", "#f2f2ee"), bare=True); W.sign(q, 0, g + 1.58, .07, .46, .09, "Ae Kwan Theater", ("#3a3c40", "#d9dbd8"), bare=True); q.box(D, -.2, .2, g + .78, g + 1.5, .06, .072, PL("#eef0ec"), skip="b"); q.box(D, -.15, .15, g + 1.14, g + 1.34, .072, .078, PL("#e6c62e"), skip="b"); [q.box(D, -.16, .16, g + y, g + y + .02, .072, .076, PL("#9aa0a2"), skip="b") for y in (.84, .9, .96, 1.02)]
    W.fences.append([round(float(x), 2), round(float(z), 2), .28, round(g - .3, 2), round(g + 2.2, 2)])

def street(h):
    W, G, D = h.W, h.W.G, h.W.D
    for s, o in ((-34.3, -3.08), (-11.6, -2.95), (20.7, -2.42), (45.3, -1.74), (-36.8, 5.35), (-9.9, 5.75), (18.5, 6.15), (38.5, 6.5)): lamp2(h, s, o)
    # 가운데 줄의 주황 봉
    for s in np.arange(14.6, 46, 1.8): x, z = X(s, cl(s)); g = h.gy(x, z); cone_(D, x, z, g, .11, .1, .06, PL("#b8442a"), n=10); cone_(D, x, z, g + .05, .05, .045, .7, PL("#d8512c"), n=8); [cone_(D, x, z, g + y, .051, .05, .09, PL("#f0efea"), n=8) for y in (.34, .52)]
    a, b = X(14.4, cl(14)), X(45.9, cl(46)); fence_(h, a, b, Y(14) - .6, Y(46) + 1.1)
    W_, E_ = -D_, D_; w2 = lambda s, o: X(s, o)
    hump_sign(h, -11.6, -2.95, 2.55, W_, off=.13); hump_sign(h, 38.5, 6.5, 2.55, E_, off=.13)
    for (s, o), n, kd in (((20.7, -2.42), W_, 0), ((18.5, 6.15), W_, 1)):
        x, z = X(s, o); g = h.gy(x, z); f = Fr((x, z), np.array((n[1], -n[0])), n)
        if kd == 0: disc(D, f, 0, g + 2.75, .34, .14, "#c8322c"); disc(D, f, 0, g + 2.75, .27, .145, "#2a5fb0"); D.beam(f.p(-.19, g + 2.94, .15), f.p(.19, g + 2.56, .15), .06, .01, PL("#c8322c")); f.box(D, -.33, .33, g + 1.95, g + 2.38, .12, .14, PL("#eef0ec"), skip=""); h.W.sign(f, 0, g + 2.26, .145, .58, .16, "견인지역", ("#eef0ec", "#2a5fb0"), bare=True); f.box(D, -.22, .22, g + 2.03, g + 2.13, .14, .145, PL("#26282a"), skip="b")      # 주정차 금지·견인지역
        else: disc(D, f, 0, g + 2.45, .33, .14, "#c8322c"); disc(D, f, 0, g + 2.45, .25, .145, "#f2f2ee"); D.beam(f.p(-.17, g + 2.62, .15), f.p(.17, g + 2.28, .15), .055, .01, PL("#c8322c")); D.beam(f.p(.1, g + 2.33, .148), f.p(.1, g + 2.5, .148), .05, .008, PL("#1f2124")); D.beam(f.p(.1, g + 2.5, .148), f.p(-.12, g + 2.5, .148), .05, .008, PL("#1f2124"))      # 좌회전 금지
    # 노인보호구역 표지(꽃집 앞 가로등에 겹쳐 단 노란 판)와 그 밑 턱 표지
    x, z = X(-36.8, 5.35); g = h.gy(x, z); hump_sign(h, -36.8, 5.35, 2.0, W_, off=.13)
    for n, k in ((W_, 1), (E_, 0)):
        f = Fr((x, z), np.array((n[1], -n[0])), n); f.box(D, -.33, .33, g + 2.5, g + 3.75, .1, .12, PL("#eda822"), skip="b"); f.box(D, -.35, .35, g + 2.48, g + 3.77, .09, .1, PL("#2a2c2e"), skip="b"); D.tri(f.p(-.24, g + 3.3, .125), f.p(.24, g + 3.3, .125), f.p(0, g + 3.7, .125), PL("#2456a8")); [f.box(D, u - .03, u + .03, g + 3.34, g + 3.52, .125, .13, PL("#f2f4f6"), skip="b") for u in (-.06, .06)]
        disc(D, f, 0, g + 3.02, .2, .125, "#c8322c"); disc(D, f, 0, g + 3.02, .15, .13, "#f4f4f0"); h.W.sign(f, 0, g + 3.02, .135, .3, .3, "30", ("#f4f4f0", "#1f2124"), bare=True); f.box(D, -.28, .28, g + 2.58, g + 2.74, .12, .125, PL("#f4f4f0"), skip="b"); k and (h.W.sign(f, 0, g + 3.25, .13, .5, .13, "노인보호", ("#eda822", "#1f2124"), bare=True), h.W.sign(f, 0, g + 2.66, .13, .62, .17, "여기서부터 200m", ("#f4f4f0", "#2456a8"), bare=True))
    busstop(h)
    # 은행나무 셋, 꽃밭의 잎과 돌 테
    for x, z, hh in ((*X(-36.35, -5.05), 10.5), (*X(-34.6, -5.4), 11.5), (*X(-24.1, -5.15), 11.0)): g = h.gy(x, z); W.G and tree_mark(G, x, g - .05, z, hh, "ginkgot", post=False); W.fences.append([round(x, 2), round(z, 2), .22, round(g - .3, 2), round(g + 2.2, 2)])
    rg = np.random.default_rng(9)
    for _ in range(38): s = rg.uniform(-37.3, -32.4); o = rg.uniform(-5.6, -4.0); x, z = X(s, o); bush_mark(D, x, h.gy(x, z) + .16, z, rg.uniform(.2, .36), "shrub", .9)
    for s in np.arange(-37.4, -32.0, .36): x, z = X(s, -3.68 - .027 * (s + 37.4)); cone_(D, x, z, h.gy(x, z) - .05, .17, .13, .2, PL("#c9c6ba"), n=6)
    fence_(h, X(-37.6, -3.6), X(-31.9, -3.75), Y(-38) - .5, Y(-38) + 1.2); fence_(h, X(-31.9, -3.75), X(-31.9, -5.8), Y(-38) - .5, Y(-38) + 1.2)
    # 세워 둔 차와 짐차
    for s, o, yaw, kd, c in ((6.6, -7.9, .5, "suv", "#eceeee"), (41.6, 9.2, .5, "suv", "#1f2124"), (-31.5, 20.6, .5, "sedan", "#2b2f36")):
        x, z = X(s, o)
        if h.Z.contains(Point(x, z)): h.car(x, z, math.atan2(-D_[1], D_[0]) + yaw * math.pi, kd, c)
    for s, o in ((-23.6, 5.35), (-20.1, 5.3), (-13.1, 5.35), (19.2, -3.5), (25.72, 9.1), (25.9, 11.8), (35.2, 9.6), (36.3, 8.9)): x, z = X(s, o); g = h.gy(x, z); cone_(D, x, z, g, .2, .17, .05, PL("#26282a"), n=8); cone_(D, x, z, g + .05, .13, .035, .55, PL("#26282a"), n=10); cone_(D, x, z, g + .25, .1, .075, .14, PL("#d9d7ce"), n=10); W.fences.append([round(x, 2), round(z, 2), .17, round(g - .3, 2), round(g + .9, 2)])
