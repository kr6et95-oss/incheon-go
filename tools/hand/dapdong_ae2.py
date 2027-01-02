"""경동사거리와 우현로 북쪽: 경동사진관·크로커다일에서 네거리, 가톨릭성물센터·복음서점·삼화페인트, 씨채널·올리비아 하슬러·항도백화점·참동물병원까지 — 답동성당 장면. (2027-01-02)
자리: 국토교통부 건물 자료와 카카오 거리사진(2025년 7월) 여덟 자리 서른 방향을 한꺼번에 푼 값(dapdong_ae2_geo.py). 앞면·간판·바닥 글씨도 같은 사진에서 쟀어요. 관광버스에 가린 강아지나라·기록관 1층은 2022년 8월 사진을 함께 봤어요.
간판은 실제 상호예요(전화번호·임대 펼침막·할인 광고·회사 표지는 빼고, 큰 사진과 그림은 비슷한 빛깔 무늬로만).
어림한 것: 집 뒤와 옥상, 가게 안, 길 높이(±50 cm), 나무 크기, 네거리 북쪽 건너편 집의 옆면."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
import dapdong_ae2_geo as G2, dapdong_market1 as M1
from dapdong_ae2u import disc1
from dapdong_ae2_geo import X, D_, N_, kE, yE, md, kW, yW, cl, yn, ys, kn, ks, Y, NAMES
ZONE = [tuple(q) for q in G2.ZONE]; GONE = []; WH_, YE, BL = "#e6e5df", "#e2b41c", "#5fb8d8"
CTL = [(*X(s, o), Y(s, o)) for o in np.arange(-32, 78, 6.) for s in np.arange(-112, -56, 6.)] + [(*X(s, o), Y(s, o)) for s in np.arange(-58, -36, 5.) for o in (-20, -14, -8, -4, 0, 4, 8, 14, 20, 28)] + [(*X(s, o), Y(s, o)) for o in np.arange(34, 76, 6.) for s in (-62, -56)] + [(*X(-39.6, o), -13.87) for o in (-3, 0, 3, 6)]
def L_(f, a, b, d=0., n=2.): return [X(f(o) + d, o) for o in np.r_[np.arange(a, b, n), b]]
def E_(f, a, b, d=0., n=2.): return [X(s, f(s) + d) for s in np.r_[np.arange(a, b, n), b]]
def wdir(f, o, e=.5):
    """우현로를 따라 남쪽으로 가는 쪽과 그 왼쪽(동쪽)"""
    a, b = np.array(X(f(o - e), o - e)), np.array(X(f(o + e), o + e)); t = (b - a) / np.linalg.norm(b - a); n = np.array((-t[1], t[0])); return t, (n if n @ np.array(D_) > 0 else -n)
SE = [(-57.6, 5.25), (-61.5, 5.35), (-63.2, 5.75), (-64.6, 6.25), (-65.9, 6.8), (-67.4, 7.5), (-68.7, 8.2), (-69.7, 9.2), (-70.5, 10.6), (-71.1, 12.4), (-71.7, 14.2)]      # 남동 모퉁이 턱
NE = [(-56.6, -2.45), (-58.0, -2.85), (-59.3, -3.5), (-60.6, -4.2), (-62.1, -5.2), (-63.9, -6.35), (-65.4, -7.5), (-66.5, -9.0), (-67.0, -11)]
SW = [(-91.0, 15.5), (-91.1, 13.4), (-91.6, 11.8), (-92.6, 10.5), (-94.2, 9.6), (-96.5, 9.25), (-99, 9.25), (-106, 9.3)]
NW = [(-106, -.3), (-99.5, -.75), (-96.5, -1.35), (-94.2, -2.1), (-92.0, -3.3), (-90.4, -4.8), (-89.2, -6.6), (-88.3, -9.0), (-87.5, -11.5)]
VENT = ((-70.5, 11.9), (-71.9, 20.9), 3.7)      # 25번 출입구(북 끝, 남 끝, 동쪽으로 너비)
ENT = ((-91.95, 13.2), (-93.75, 22.0), 3.4)       # 24번 출입구(서쪽으로 너비)
NEC = ((-65.5, -9.6), (-64.7, -22.6), 3.6)        # 북동쪽 유리 지붕
class FM(Fr):
    """왼손틀(t 오른쪽, n 안쪽)이 되어도 면이 뒤집히지 않는 틀: 자리는 준 t·n 그대로, 상자와 면은 바깥에서 보이게 그려요"""
    def __init__(s, o, t, n): super().__init__(o, t, n); s.flip = -s.t[1] * s.n[0] + s.t[0] * s.n[1] < 0; s.r = Fr(s.o, -s.t, s.n) if s.flip else None
    def box(s, m, x0, x1, *a, **k): (s.r.box(m, -x1, -x0, *a, **k) if s.flip else super().box(m, x0, x1, *a, **k))
    def quad(s, m, pts, col): super().quad(m, pts[::-1] if s.flip else pts, col)
def face_(o, n): n = np.array(n, float); return Fr(tuple(o), np.array((n[1], -n[0])), n)      # n 쪽을 보는 판
def box_of(p, q, w, sg): a, b = np.array(X(*p)), np.array(X(*q)); t = (b - a) / np.linalg.norm(b - a); n = np.array((-t[1], t[0])); n = n if n @ np.array(D_) * sg > 0 else -n; return a, b, t, n, [tuple(a), tuple(b), tuple(b + n * w), tuple(a + n * w)]

def build():
    import dapdong_ae2n as N, dapdong_ae2s as S_, dapdong_ae2w as W_
    h = Hand("ae2", ZONE, CTL, seed=1787, join="dapdong_ae2", free=[[X(-116, 40), X(-104, 74), X(-130, 74), X(-130, 40)]]); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    HB = unary_union([Pg(getattr(G2, k)) for k in NAMES]); A("conc", HB.buffer(-.1), lift=-.06, walk=False); HN = HB.buffer(-.02)
    XP = lambda Q: [X(*q) for q in Q]
    # 찻길: 우현로 + 개항로 동쪽·서쪽 가지와 네 모퉁이
    main = Pg(L_(kE, -36, 78) + L_(kW, -36, 78)[::-1]); east = Pg(E_(kn, -57, -38) + E_(ks, -57.6, -38)[::-1] + XP(SE) + [X(-76, 14), X(-76, -11)] + XP(NE)[::-1]).buffer(0); west = Pg(XP(SW) + XP(NW) + [X(-84, -11), X(-84, 15.5)]).buffer(0); rd = unary_union([main.difference(Pg([X(-60, -11), X(-74, -11), X(-74, 14.2), X(-60, 14.2)])).difference(Pg([X(-84, -11.5), X(-110, -11.5), X(-110, 15.5), X(-84, 15.5)])), east, west, Pg([X(-73, -11.2), X(-85, -11.7), X(-85, 15.7), X(-73, 14.4)])]).buffer(.03).buffer(-.03)
    side_ = lambda g: g.difference(rd).difference(HN); pits = []
    for p, q, w in (VENT, ENT): a, b, t, n, B = box_of(p, q, w, 1 if p is VENT[0] else -1); pits.append(Pg([tuple(a + t * 1.0 + n * .6), tuple(b - t * .9 + n * .6), tuple(b - t * .9 + n * (w - .6)), tuple(a + t * 1.0 + n * (w - .6))]))
    for p in pits: h.used = h.used.union(p)                                     # 지하상가 계단 자리
    # 개항로 남쪽: 벽돌 깐 앞마당(정원진 성형외과), 솔레이빌 앞 시멘트 마당, 병원 옆 좁은 틈
    A("walk", side_(Pg(XP([(-46.7, 7.6), (-37.5, 7.4), (-37.5, 11.3), (-46.7, 11.3)]))), col="#b3a79c", mat="bpave", lift=.12); A("conc", side_(Pg(XP([(-58.7, 7.9), (-46.7, 7.6), (-46.7, 11.4), (-58.7, 11.4)]))), col="#aaa79e", mat="stucco", lift=.12)
    ew = Pg(E_(ks, -57.6, -38) + [X(-38, 8.0), X(-46, 8.1), X(-59.4, 8.1)]).buffer(.01); A("wblock", side_(ew), col="#c4c7c6", mat="bpave", lift=.13)
    en = Pg(E_(kn, -57, -38) + [X(-38, -3.72), X(-41.2, -3.8), X(-46, -4.1), X(-56, -4.0), X(-60, -9), X(-60, -3)]).buffer(.01); A("wblock", side_(unary_union([en, Pg(XP([(-55, -2.2), (-55, -4.5), (-60, -9), (-59.0, -13.2), (-57, -24), (-68, -24), (-68, -4)]))])), col="#c4c7c6", mat="bpave", lift=.13)
    # 남동 모퉁이와 우현로 동쪽 보도(벽 쪽은 밝은 판), 서쪽 보도(밝은 시멘트 판)
    sec = Pg(XP([(-56.0, 4.8), (-56.0, 7.4), (-59.2, 8.0), (-60, 8.2), (-64.5, 11.6), (-65.6, 18.2), (-66.6, 23.2), (-67.5, 23.4), (-68.3, 31.2), (-66.8, 32.1), (-71.6, 50.1), (-73.2, 50.9), (-73.5, 59.3), (-75.3, 65.2), (-76.7, 70.8), (-76.2, 76), (-84, 76), (-80.5, 60), (-77, 46), (-74, 30), (-73.5, 16), (-69, 7)]))
    near = Pg(L_(kE, 12, 76, 1.9) + L_(kE, 12, 76, 9.)[::-1]); A("wblock", side_(sec.difference(near)), col="#bfc2c1", mat="bpave", lift=.13); A("wblock", side_(sec), col="#cfd0cb", mat="bpave", lift=.13)
    wsd = unary_union([Pg(L_(kW, 14, 60) + XP([(-104.3, 58), (-104.2, 56), (-103.1, 49.6), (-101.8, 42), (-100.2, 35.4), (-98.2, 26.4), (-96.9, 22.6), (-99.1, 10.8), (-99.9, 11.2), (-110.5, 11.2), (-110.5, 9), (-99, 9), (-91.5, 9.5)])), Pg(XP([(-100, 56), (-104.4, 56), (-107.6, 68.2), (-109, 72), (-100, 72)]))]).buffer(.01); A("stone", side_(wsd), col="#cfcdc4", mat="slab", lift=.13)
    nw = Pg(XP([(-106, -.2), (-106, -3.6), (-101.5, -1.3), (-98.8, -3.5), (-93.7, -7.4), (-91.8, -14), (-91.2, -16.3), (-88.2, -31), (-82, -31), (-86, -12), (-88, -6), (-92, -2)])); A("stone", side_(nw), col="#c9c8c0", mat="slab", lift=.13)
    A("conc", Z.difference(h.used).difference(rd), col="#9c998e", mat="stucco", lift=.05, walk=False)      # 집 사이와 뒤뜰
    A("road", Z.difference(h.used), col="#7c7a77", mat="asph", lift=.0)
    h.kerbed(("wblock", "stone", "walk", "conc"), ("road",), w=.17, gutter=.45, col="#bdbbb3")
    for s, o, r in ((-64.6, 6.2, 1.5), (-60.2, -3.9, 1.5), (-95.0, 9.5, 1.6), (-95.0, -1.8, 1.6), (-44, ks(-44), 3.4), (-54, ks(-54), 3.2)): h.crossing(*X(s, o), r)
    marks(h); h.bake(); N.houses(h); S_.houses(h); W_.houses(h); street(h); return h

def marks(h):
    P_ = h.paint; LN = lambda q, wd=.13, c=WH_, **k: P_(LineString(q).buffer(wd / 2, cap_style=2, join_style=2), c, trim=False, **k); yk = dict(lift=.009); XP = lambda Q: [X(*q) for q in Q]
    strip = lambda f, g, a, b: Pg(E_(f, a, b) + E_(g, a, b)[::-1]).buffer(0)
    # 개항로: 가운데 노랑, 북쪽 차로 붉은 바닥, 양쪽 노랑, 과속방지턱
    LN(E_(cl, -58.2, -39.6), .17, YE, **yk); LN(E_(yn, -57.2, -39.6) [::-1] + XP([(-58.3, -2.25), (-59.6, -2.95), (-60.9, -3.7)]), .15, YE, **yk); LN(E_(ys, -61.5, -55.2), .15, YE, **yk); [LN(E_(ys, s, s + 1.5, 0., .5), .15, YE, **yk) for s in (-54.0, -51.0, -48.0)]; LN(E_(ys, -46.2, -41.4), .15, YE, **yk)
    P_(strip(yn, lambda s: cl(s) - .1, -56.0, -41.4), "#a8433c", lift=.005, trim=False); P_(strip(yn, lambda s: cl(s) - .1, -58.3, -56.0), "#8a8580", lift=.005, trim=False)
    hp = strip(yn, ys, -41.35, -39.6); P_(hp, "#e9e7df", lift=.017, trim=False)
    for k in np.arange(-4.6, 5.6, .95): P_(Pg([X(-41.5, k - .55), X(-41.5, k - .1), X(-39.3, k + .9), X(-39.3, k + .45)]).intersection(hp), "#dfa926", lift=.022, trim=False)
    # 어귀의 건널목: 두 줄로 나뉜 칸
    for i, o in enumerate((5.45, 4.5, 3.5, 2.5, 1.5, .5, -.5, -1.5, -2.5)): P_(Pg(XP([(-59.8, o), (-62.5, o - .1), (-62.5, o - .55), (-59.8, o - .45)])), "#e9e8e2", lift=.01, trim=False); P_(Pg(XP([(-63.0, o + .3), (-65.35, o + .2), (-65.35, o - .28), (-63.0, o - .18)])), "#e9e8e2", lift=.01, trim=False)
    # 서쪽 건널목
    for o in np.arange(-1.0, 9.2, 1.02): P_(Pg(XP([(-91.6, o), (-94.9, o), (-94.9, o + .5), (-91.6, o + .5)])), "#e9e8e2", lift=.01, trim=False)
    LN(XP([(-97.2, 4.6), (-97.3, 9.0)]), .3); LN(XP([(-98.5, 4.3), (-106, 4.5)]), .14, YE, **yk); [LN(XP(q), .12, YE, **yk) for q in ([(-96.4, 8.55), (-106, 8.6)], [(-96.4, -.85), (-106, .35)])]
    # 모퉁이를 도는 노란 두 줄
    off = lambda Q, d: list(LineString(XP(Q)).parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1).coords)
    def both(Q, d0):
        for d in (d0, d0 * 1.5):
            a, b = off(Q, d), off(Q, -d); R = Pg(ZONE); g = a if h_rd(a) else b; LN(g, .11, YE, **yk)
    mid = np.array(X(-80, 3)); h_rd = lambda L: np.mean([math.dist(p, mid) for p in L]) < ref[0]; ref = [0]
    for Q in (SE[2:], NE[3:-1], SW[:6], NW[3:-1]): ref[0] = float(np.mean([math.dist(X(*p), mid) for p in Q])); both(Q, .5)
    # 우현로: 가운데 노란 두 줄 → 흰 네모 점선 → 검은 울타리 양옆의 노란 줄
    for d in (-.14, .14): LN(L_(md, 14.5, 20.3, d), .11, YE, **yk); LN(L_(md, -34, -11.5, d), .11, YE, **yk)
    for o in np.arange(20.9, 36.3, 1.5): P_(Pg([X(md(o) - .22, o), X(md(o) + .22, o), X(md(o + .85) + .22, o + .85), X(md(o + .85) - .22, o + .85)]), "#e9e8e2", lift=.01, trim=False)
    for d in (-.36, .36): LN(L_(md, 36.6, 61.5, d), .15, YE, **yk)
    for a, b in ((14.6, 76),): [LN(L_(yE, a, b, d), .11, YE, **yk) for d in (.0, .22)]
    for a, b in ((15.8, 61),): [LN(L_(yW, a, b, d), .11, YE, **yk) for d in (.0, -.22)]
    bl = lambda o: kE(o) - float(np.interp(o, (14, 32, 48), (3.1, 4.1, 4.3))); LN(L_(lambda o: md(o) + 3.05, 17.6, 40.5), .14); [LN(L_(lambda o: md(o) + 3.05, o, o + 3.0), .14) for o in np.arange(44, 61, 7.)]
    [LN(L_(bl, o, o + 3.0), .16, BL) for o in (18.0, 23.2, 28.6, 33.8, 39.0, 44.4, 49.8, 55.2)]; bw = lambda o: md(o) - 6.1; [LN(L_(bw, o, o + 3.0), .16, BL) for o in (14.5, 19.8, 25.0, 30.2, 35.4, 40.8, 46.2, 51.6)]
    [LN(L_(lambda o: md(o) - 3.0, o, min(o + 3.2, 57)), .14) for o in (16.6, 23.8, 31.0, 38.2, 45.4, 52.6)]; [LN(L_(lambda o: md(o) + d, o, o + 3.0), .14) for d in (3.05, -3.0, -6.1) for o in (-33, -26, -19)]
    # 멈춤선
    LN(XP([(-81.1, 17.1), (-72.95, 18.0)]), .42); LN(XP([(-99.4, 56.3), (-89.5, 58.1)]), .42); LN(XP([(-87.0, -12.6), (-78.3, -10.9)]), .42)
    T = lambda s, o, u, txt, w, hh, l=.016: ftext(h, X(s, o), u, txt, w, hh, WH_, lift=l); up = lambda o: -wdir(md, o)[0]; dn = lambda o: wdir(md, o)[0]
    # 버스차로 글씨: 달리는 차가 가까운 것부터 읽어요
    for o, t_, hh in ((38.2, "버스전용", 2.0), (35.6, "20:00", 1.8), (33.2, "17:00", 1.8), (30.0, "09:00", 1.9), (27.2, "07:00", 1.9)): T((bl(o) + yE(o)) / 2, o, up(o), t_, 2.35, hh)
    LN(XP([(bl(31.7) + .15, 31.5), (yE(31.7) - .1, 31.9)]), .22)
    wl = lambda o: (bw(o) + yW(o)) / 2
    for o, t_, hh in ((33.0, "버스전용", 2.0), (40.0, "20:00", 1.8), (44.5, "17:00", 1.8), (50.6, "09:00", 2.0), (54.3, "07:00", 1.9)): T(wl(o), o, dn(o), t_, 2.5, hh)
    LN(XP([(bw(48) - .15, 47.7), (yW(48) + .1, 48.3)]), .22)
    # 화살표: 곧장, 왼쪽, 되돌기
    def shape(c, u, Q, r=None): t = np.array(u, float); t /= np.linalg.norm(t); m = np.array((-t[1], t[0])); c = np.array(X(*c)); P_(Pg([tuple(c + t * a + m * b) for a, b in Q]), WH_, lift=.012, trim=False)
    ST = [(-2.3, -.08), (.6, -.08), (.6, -.34), (2.3, 0), (.6, .34), (.6, .08), (-2.3, .08)]; LT = lambda k: [(-2.3, -.08), (.5, -.08), (1.1, .35 * k), (1.0, .05 * k), (2.0, .75 * k), (.9, 1.25 * k), (1.0, .85 * k), (.3, .1 * k), (-2.3, .08)]
    for o in (21.6, 56.5): shape((md(o) + 4.3, o), up(o), ST)
    for o in (23.2,): shape(((bl(o) + yE(o)) / 2, o), up(o), ST)
    for o in (25.4,): shape((md(o) + 1.65, o), up(o), [(a_, -b_) for a_, b_ in ((-3.4, -.55), (2.2, -.55), (2.9, -.3), (3.1, .1), (2.9, .45), (1.0, .5), (1.0, .85), (-1.2, .3), (1.0, -.1), (1.0, .2), (2.5, .2), (2.6, .05), (2.1, -.3), (-3.4, -.4))])
    for o in (26.4, 53.6): shape((md(o) - 1.6, o), dn(o), LT(-1))
    for o in (19.5, 48.5): shape((md(o) - 4.5, o), dn(o), ST)
    # 점자블록 노란 줄, 보도의 흰·짙은 블록 얼룩, 맨홀
    for q in ([(-69.6, 24), (-70.2, 30), (-71.0, 36), (-71.9, 42), (-73.0, 48)], [(-63.9, 7.4), (-65.0, 9.2), (-67.0, 14), (-68.3, 21)], [(-59.2, -4.6), (-61.0, -6.2), (-62.4, -9.0), (-62.0, -14)]): P_(LineString(XP(q)).buffer(.16, cap_style=2), "#d2a63a", lift=.006, trim=False)
    for s, o in ((-63.7, 6.9), (-60.4, -4.9), (-95.0, 10.2), (-95.2, -2.5)): P_(Pg(XP([(s - .6, o - .45), (s + .6, o - .45), (s + .6, o + .45), (s - .6, o + .45)])), "#d9ab32", lift=.007, trim=False)
    rg = np.random.default_rng(71); B = [(g_, c_) for k_, g_, _, c_, *_r in h.P if k_ == "wblock"]
    def spot(s, o, a, b, c):
        q = Pg(XP([(s, o), (s + a, o), (s + a, o + b), (s, o + b)])); any(g_.contains(q) for g_, _ in B) and P_(q, c, lift=.006, trim=False)
    for s in np.arange(-58.5, -39.7, .62):
        for o in list(np.arange(-3.7, -2.5, .33)) + list(np.arange(5.3, 7.9, .33)): rg.random() < .2 and spot(s, o, .6, .31, "#eceded" if rg.random() < .7 else "#9fa3a4")
    for s in np.arange(-69.5, -59, .62):
        for o in np.arange(-12, -3, .33): rg.random() < .16 and spot(s, o, .6, .31, "#9fa3a4" if rg.random() < .7 else "#eceded")
        for o in np.arange(6, 12, .33): rg.random() < .16 and spot(s, o, .6, .31, "#8d9293" if rg.random() < .75 else "#eceded")
    for o in np.arange(20, 70, .62):
        for d in np.arange(.4, 1.8, .33): rg.random() < .22 and spot(kE(o) + d, o, .31, .6, "#8d9293" if rg.random() < .6 else "#e9eaea")
    for s, o, r in ((-43.1, 4.0, .4), (-62.4, 3.2, .34), (-72.2, 12.2, .36), (-75.9, 31.8, .33), (-87.6, 30.6, .36), (-91.3, 26.9, .36), (-80.5, 2.5, .34)): P_(Point(*X(s, o)).buffer(r, 14), "#6a5a48", lift=.011, trim=False); P_(Point(*X(s, o)).buffer(r - .08, 14), "#8d7d66", lift=.015, trim=False)
    for s, o, a, b in ((-55.2, -2.45, .5, .2), (-45.9, 4.95, .5, .22), (-50.0, 6.6, .6, .36), (-66.3, 7.3, .5, .36)): P_(Pg(XP([(s - a, o - b), (s + a, o - b), (s + a, o + b), (s - a, o + b)])), "#8a6f4a", lift=.011, trim=False)

def street(h):
    W, G, D = h.W, h.W.G, h.W.D; XP = lambda Q: [X(*q) for q in Q]
    entrance(h); wedding(h, -58.0, 6.0, 1); wedding(h, -56.75, -2.95, -1)
    F = lambda s, o, H, r: W.fences.append([round(X(s, o)[0], 2), round(X(s, o)[1], 2), r, round(h.gy(*X(s, o)) - .3, 2), round(h.gy(*X(s, o)) + H, 2)])
    # 신호 기둥과 전선, 보행 신호등
    for s, o, H, hd in ((-66.3, 8.05, 8.4, "W"), (-63.4, -8.35, 8.2, "W")):
        x, z = X(s, o); g = h.gy(x, z); cone_(G, x, z, g - .1, .11, .09, H, M("#c3c8ca", "plain"), n=10); F(s, o, 3, .16); ped(h, face_(X(s, o + (-.1 if o > 0 else .1)), np.array(N_) * (-1 if o > 0 else 1)), g + 2.55)
    a, b = np.array(X(-66.3, 8.05)), np.array(X(-63.4, -8.35)); ga, gb = h.gy(*a) + 8.2, h.gy(*b) + 8.0; [D.beam(V(*_v(a + (b - a) * i / 8, ga + (gb - ga) * i / 8 - 1.1 * math.sin(i / 8 * math.pi))), V(*_v(a + (b - a) * (i + 1) / 8, ga + (gb - ga) * (i + 1) / 8 - 1.1 * math.sin((i + 1) / 8 * math.pi))), .03, .03, PL("#2b2d2f")) for i in range(8)]
    # 북동 모퉁이 표지 기둥: 가로로 뻗은 신호등, 길 이름판, 병원·주차장 안내
    x, z = X(-66.4, -8.95); g = h.gy(x, z); cone_(G, x, z, g - .1, .12, .09, 8.2, M("#9aa0a3", "plain"), n=10); F(-66.4, -8.95, 3, .16); ar = lambda k, y: V(*_v(np.array((x, z)) - np.array(D_) * k, g + y)); D.beam(ar(0, 6.2), ar(5.6, 6.9), .1, .1, PL("#9aa0a3"))
    for k in (3.4, 5.0): f = Fr(tuple(np.array((x, z)) - np.array(D_) * k), np.array(D_), np.array(N_)); signal(h, f, g + 6.35 + k * .1)
    for y, t_, c, w, o_ in ((7.55, "개항로", "#2a4aa8", 1.5, 1), (5.9, "경동(京洞)4", "#2a4aa8", 1.9, -1), (4.75, "인천기독병원", "#eef0f0", 1.9, -1), (6.3, "신포로", "#2a4aa8", 1.5, 1)):
        for sg in (1, -1): f = Fr(tuple(np.array((x, z)) + np.array(D_) * (w / 2 + .1) * o_), np.array(D_) * sg, np.array(N_) * sg); f.box(D, -w / 2, w / 2, g + y - .25, g + y + .25, .02, .06, PL(c), skip=""); W.sign(f, 0, g + y, .065, w * .86, .36, t_, (c, "#f2f4f6" if c != "#eef0f0" else "#26282c"), bare=True) if t_ != "신포로" else None
    for sg in (1, -1): f = Fr(tuple(np.array((x, z)) + np.array(D_) * .1), np.array(D_) * sg, np.array(N_) * sg); f.box(D, -.5, .5, g + 1.9, g + 3.35, .1, .15, PL("#2456c0"), skip=""); [W.sign(f, 0, g + y, .155, .8, .5, t_, ("#2456c0", "#f2f4f6"), bare=True) for y, t_ in ((2.95, "공영"), (2.35, "주차장"))]
    x, z = X(-64.7, -7.95); g = h.gy(x, z); cone_(D, x, z, g - .1, .06, .06, 3.7, PL("#26282a"), n=8); [D.beam(V(*_v(np.array((x, z)) - np.array(D_) * .1, g + y)), V(*_v(np.array((x, z)) + np.array(D_) * (1.3 if i % 2 else -1.3), g + y)), .05, .26, PL("#2a2d30" if i < 2 else "#2456a8")) for i, y in enumerate((3.0, 3.25, 3.55))]; cone_(D, x, z, g + 3.6, .1, .09, .22, PL("#d9b41e"), n=8); F(-64.7, -7.95, 2.5, .12)
    cab2(h, -65.2, -8.6, .6, .55, 1.15, "#26282a", "#c9b72e", pole_=.55); cab2(h, -62.9, -9.6, 1.1, .8, 1.2, "#c9ccca"); cab2(h, -61.7, -10.8, 1.3, 1.0, 1.45, "#bfc3c1")
    for s, o in ((-62.45, -5.9), (-61.45, -5.3), (-60.0, -4.5)): x, z = X(s, o); g = h.gy(x, z); cone_(D, x, z, g, .11, .1, .05, PL("#b8442a"), n=10); cone_(D, x, z, g + .05, .045, .04, .75, PL("#d8512c"), n=8); [cone_(D, x, z, g + y, .047, .045, .1, PL("#f0efea"), n=8) for y in (.35, .58)]; F(s, o, 1, .1)
    # 남동 모퉁이: 신호 조작 기둥, 건너지 마시오 표지, 길 이름판
    cab2(h, -65.4, 10.0, .75, .6, 1.25, "#8f9496", "#3a3d40"); x, z = X(-67.7, 9.3); g = h.gy(x, z); cone_(D, x, z, g - .1, .045, .045, 2.9, PL("#9aa0a3"), n=8); F(-67.7, 9.3, 2.4, .1); f = Fr((x, z), np.array(D_), np.array(N_)); q = Fr((x, z), -np.array(D_), -np.array(N_)); [disc1(D, v, 0, g + 2.55, r, z_, c) for v, r, z_, c in ((f, .33, .05, "#c8322c"), (f, .25, .056, "#f2f2ee"), (q, .33, .05, "#9a9da0"))]; f.box(D, -.04, .04, g + 2.42, g + 2.62, .056, .062, PL("#1f2124"), skip="b"); disc1(D, f, 0, g + 2.67, .04, .062, "#1f2124", 8); D.beam(f.p(-.18, g + 2.73, .064), f.p(.18, g + 2.37, .064), .05, .006, PL("#c8322c"))
    x, z = X(-68.6, 10.0); g = h.gy(x, z); cone_(D, x, z, g - .1, .05, .05, 2.7, PL("#8a6a44"), n=8); F(-68.6, 10.0, 2.4, .1); [D.tri(f.p(-.4, g + 2.1, .05), f.p(.4, g + 2.1, .05), f.p(0, g + 2.85, .05), PL("#2456a8")) for f in (Fr((x, z), np.array(D_), np.array(N_)), Fr((x, z), -np.array(D_), -np.array(N_)))]
    f = Fr(X(-66.0, 7.9), np.array(D_), np.array(N_)); g = h.gy(*X(-66.0, 7.9)); [(q.box(D, -.9, .9, g + 3.35, g + 3.72, .04, .08, PL("#2a4aa8"), skip=""), W.sign(q, 0, g + 3.54, .085, 1.3, .26, "개항로", ("#2a4aa8", "#f2f4f6"), bare=True)) for q in (f, Fr(f.o, -f.t, -f.n))]
    # 큰 길찾기판(우현로 동쪽 보도에서 길 위로)
    x, z = X(-71.95, 22.4); g = h.gy(x, z); cone_(G, x, z, g - .1, .17, .13, 7.3, M("#a9aead", "plain"), n=12); F(-71.95, 22.4, 3, .22); t, n = wdir(kE, 22.4); c = np.array((x, z)); e = c - n * 5.6; D.beam(V(*_v(c, g + 7.0)), V(*_v(e, g + 7.0)), .16, .16, PL("#a9aead")); D.beam(V(*_v(c, g + 5.9)), V(*_v(c - n * 1.3, g + 6.9)), .1, .1, PL("#a9aead"))
    for sg in (1, -1):
        m = c - n * 3.7; f = face_(m, t * sg); f.box(D, -1.85, 1.85, g + 4.75, g + 6.85, .1, .16, PL("#eef2f4"), skip=""); f.box(D, -1.8, 1.8, g + 4.8, g + 6.15, .16, .165, PL("#1f4fb0"), skip="b"); f.box(D, -1.8, 1.8, g + 6.2, g + 6.8, .16, .165, PL("#1f7a5a"), skip="b")
        A_, B_ = (("신포문화의거리", "율목도서관") if sg > 0 else ("중구청", "신포문화의거리")); W.sign(f, -.85, g + 6.5, .17, 1.45, .3, A_, ("#1f7a5a", "#f2f4f6"), bare=True); W.sign(f, .85, g + 6.5, .17, 1.45, .3, B_, ("#1f7a5a", "#f2f4f6"), bare=True); W.sign(f, 0, g + 5.65, .17, 1.4, .55, "개항로", ("#1f4fb0", "#f2f4f6"), bare=True); W.sign(f, 0, g + 5.12, .17, 1.3, .28, "Gaehang-ro", ("#1f4fb0", "#f2f4f6"), bare=True)
        for k in (-1, 1): [D.beam(f.p(k * 1.45, g + 5.5, .17), f.p(k * 1.2, g + 5.5 + v, .17), .09, .01, PL("#f2f4f6")) for v in (.35, -.35)]
    # 은행나무 줄: 밑동과 뿌리 덮개 풀
    for s, o, H in [(kE(o) + .75, o, hh) for o, hh in ((31.0, 10.2), (36.9, 11.4), (44.2, 10.4), (51.6, 10.8), (58.2, 10.6), (66.3, 9.4))] + [(-95.35, 29.8, 11.5), (-96.5, 35.9, 11.8), (-98.9, 45.3, 11.0), (-102.3, 59.6, 11.2), (-104.4, 66.9, 10.4)] + [(-61.5, -15.5, 10.5), (-61.0, -20.5, 11.0), (-86.0, -18, 10.5), (-85.2, -25, 10.5)]:
        x, z = X(s, o)
        if h.Z.buffer(-.6).contains(Point(x, z)): h.tree(x, z, H, "ginkgot"); g = h.gy(x, z); h.paint(Pg([X(s - .75, o - .6), X(s + .75, o - .6), X(s + .75, o + .6), X(s - .75, o + .6)]), ("#6f7a48", "turf"), lift=.135, trim=False); W.fences.append([round(x, 2), round(z, 2), .3, round(g - .3, 2), round(g + 3, 2)])
    # 동쪽 보도 울타리(둥근 무늬), 큰 배전함 둘, 자전거
    for a, b in ((24.2, 37.2), (39.9, 47.5), (48.9, 56.4), (57.8, 65.0)): guard(h, L_(lambda o: kE(o) + .32, a, b))
    cab2(h, kE(38.6) + .95, 38.6, 1.0, 2.1, 1.5, "#d3d6d2", along=True); cab2(h, -71.5, 23.6, .9, 1.1, 1.35, "#c9ccc9"); nopark(h, kE(28.2) + .55, 28.2)
    # 서쪽: 배전함 둘, 파란 가로등, 돌화분, 깃발
    cab2(h, -95.15, 26.9, 1.15, 2.3, 1.55, "#d0d3d4", along=True); cab2(h, -96.1, 32.4, .95, 1.5, 1.0, "#c3c7c7", along=True); cab2(h, -97.1, 38.6, .8, 1.4, .7, "#a9a59a", along=True)
    for s, o, sg in ((-94.35, 24.9, 1), (-100.2, 50.0, 1), (-71.6, 29.3, -1), (-77.3, 62.5, -1)): bluelamp(h, s, o, sg)
    # 가운데 검은 울타리와 첫머리 봉
    M1.median(h, [G2.DF.I(*X(md(o), o)) for o in np.arange(61.0, 36.2, -3.05)]); x, z = X(md(35.6), 35.6); g = h.gy(x, z); cone_(D, x, z, g, .05, .045, .75, PL("#d8512c"), n=8); [cone_(D, x, z, g + y, .052, .05, .1, PL("#e8e4da"), n=8) for y in (.3, .5)]; F(md(35.6), 35.6, 1, .1)
    # 항도 앞 좌판(과일·채소)과 연두 파라솔 둘
    t, n = wdir(kW, 53); c = np.array(X(-101.0, 53.4)); f = FM(tuple(c), t, n); g = h.gy(*c)
    for i in range(5): u = -3.2 + 1.45 * i; f.box(G, u, u + 1.35, g, g + .62, -.7, .55, M("#5a3a2a", "hwood"), skip="d"); [f.box(D, u + .05 + .42 * k, u + .45 + .42 * k, g + .62, g + .74, -.6, .45, PL(("#b8322c", "#6f9a3a", "#d98a2c", "#e2d6b0", "#8a3a5a")[(i * 2 + k) % 5]), skip="d") for k in range(3)]
    fence_(h, f.uv(-3.3, -.75), f.uv(4.0, -.75), g - .5, g + 1.2); fence_(h, f.uv(-3.3, .6), f.uv(4.0, .6), g - .5, g + 1.2); fence_(h, f.uv(-3.3, -.75), f.uv(-3.3, .6), g - .5, g + 1.2); fence_(h, f.uv(4.0, -.75), f.uv(4.0, .6), g - .5, g + 1.2)
    for u in (-1.6, 1.9): q = f.uv(u, -.2); cone_(D, q[0], q[1], g, .03, .03, 2.4, PL("#d9dbd8"), n=6); [D.tri(V(q[0], g + 2.95, q[1]), V(q[0] + 1.45 * math.cos(a), g + 2.2, q[1] + 1.45 * math.sin(a)), V(q[0] + 1.45 * math.cos(b), g + 2.2, q[1] + 1.45 * math.sin(b)), PL("#8fbf7a" if i % 2 else "#a3cf8c")) for i, (a, b) in enumerate(zip(np.linspace(0, 6.283, 9), np.linspace(0, 6.283, 9)[1:]))]; [D.tri(V(q[0], g + 2.9, q[1]), V(q[0] + 1.45 * math.cos(b), g + 2.19, q[1] + 1.45 * math.sin(b)), V(q[0] + 1.45 * math.cos(a), g + 2.19, q[1] + 1.45 * math.sin(a)), PL("#7aa968")) for a, b in zip(np.linspace(0, 6.283, 9), np.linspace(0, 6.283, 9)[1:])]
    # 개항로 쪽: 흰 경차와 짐차, 둥근 쇠난간
    for s, o, yaw, kd, c_ in ((-55.3, 9.1, .97, "suv", "#e6e6d6"), (-48.2, 8.9, .02, "suv", "#1d1f22")): x, z = X(s, o); h.car(x, z, math.atan2(-D_[1], D_[0]) + yaw * math.pi, kd, c_)
    st = "#b9bcbd"; x0, x1 = X(-51.0, 7.9), X(-50.4, 9.6); g = h.gy(*x0); [D.beam(V(*_v(p, g)), V(*_v(p, g + .95)), .05, .05, PL(st)) for p in (x0, x1)]; [D.beam(V(*_v(x0, g + y)), V(*_v(x1, g + y)), .05, .05, PL(st)) for y in (.5, .95)]; fence_(h, x0, x1, g - .5, g + 1.1)

def _v(q, y): return (float(q[0]), float(y), float(q[1]))
def wedding(h, s, o, sg):
    """개항로 어귀의 흰 나무꼴 기둥: 위가 여러 갈래로 벌어지고 가운데에 쇠 고리를 여러 겹 감았어요. 개항로를 보는 쪽에 '웨딩·가구의 거리'"""
    W, G, D = h.W, h.W.G, h.W.D; x, z = X(s, o); g = h.gy(x, z); w = M("#eceef0", "stucco"); pw = PL("#eceef0"); cone_(G, x, z, g - .1, .2, .26, 2.0, w, n=8); cone_(G, x, z, g + 1.9, .26, .17, .55, w, n=8); cone_(G, x, z, g + 2.45, .17, .17, 1.3, w, n=8); cone_(G, x, z, g + 3.75, .17, .32, .7, w, n=8)
    for i in range(9): cone_(D, x, z, g + 2.55 + .14 * i, .31, .31, .035, PL("#b6babd"), n=14)
    for i in range(6): a = i * 1.047 + .3; d = np.array((math.cos(a), math.sin(a))); P = [(.25, 4.3), (.38, 4.9), (.42, 5.4), (.62, 5.95)]; [D.beam(V(x + d[0] * r0, g + y0, z + d[1] * r0), V(x + d[0] * r1, g + y1, z + d[1] * r1), .12, .1, pw) for (r0, y0), (r1, y1) in zip(P, P[1:])]
    cone_(D, x, z, g + 4.4, .12, .12, 1.0, PL("#c9a88a"), n=8)
    for i in range(8): cone_(D, x, z, g + 4.5 + .09 * i, .24 - .012 * i, .24 - .012 * i, .025, PL("#c3c7ca"), n=12)
    W.fences.append([round(x, 2), round(z, 2), .28, round(g - .3, 2), round(g + 3, 2)])
    t, n = np.array(D_), np.array(N_)
    if sg < 0:                                                                       # 북쪽 기둥: 찻길 위로 뻗은 팔과 글씨
        c = np.array((x, z)); P = [(.1, 4.05), (.9, 4.6), (1.8, 4.95), (2.7, 5.0)]; [(D.beam(V(*_v(c + n * a, g + y0)), V(*_v(c + n * b, g + y1)), .1, .16, pw), D.beam(V(*_v(c + n * a, g + y0 + .22)), V(*_v(c + n * b, g + y1 + .2)), .1, .1, PL("#c9685a")), D.beam(V(*_v(c + n * a, g + y0 + .36)), V(*_v(c + n * b, g + y1 + .32)), .12, .1, PL("#2f3336"))) for (a, y0), (b, y1) in zip(P, P[1:])]
        for k in (1, -1): f = Fr(tuple(c + n * 1.5), n * k, -t * k); f = f if (np.array(f.uv(0, 1)) - f.o) @ (-t * k) > 0 else Fr(f.o, f.t, -f.n); [W.sign(f, u_ * 1., g + 5.5 + .07 * math.sin(i), .05, .62, .6, c_, ("#8a5a86", "#e79ac0"), bare=True) for i, (c_, u_) in enumerate(zip("웨딩가구의거리", np.linspace(-1.15, 1.2, 7)))]
    else:                                                                            # 남쪽 기둥: 초록 팔에 둥근 등과 흰 초승달
        c = np.array((x, z)); D.beam(V(*_v(c, g + 4.55)), V(*_v(c - t * -.95, g + 4.75)), .05, .05, PL("#2f6a5a")); e = c + t * .95; cone_(D, e[0], e[1], g + 4.8, .1, .2, .2, PL("#f2ead2"), n=12); cone_(D, e[0], e[1], g + 5.0, .2, .08, .22, PL("#f2ead2"), n=12); W.shopglow.append([round(float(e[0]), 2), round(g + 5.0, 2), round(float(e[1]), 2)])
        A_ = [(.62 * math.cos(a), .62 * math.sin(a)) for a in np.linspace(1.2, 5.0, 9)]; f = Fr(tuple(e), t, n); [D.beam(f.p(p[0] + .05, g + 5.05 + p[1], 0), f.p(q[0] + .05, g + 5.05 + q[1], 0), .09, .05, pw) for p, q in zip(A_, A_[1:])]
def signal(h, f, y):
    """가로로 누운 세 눈 신호등"""
    D = h.W.D; f.box(D, -.68, .68, y - .22, y + .22, -.1, .1, PL("#1b1d1f"), skip=""); [disc1(D, f, u, y, .15, .11, c, 12) for u, c in ((-.42, "#6a1f1c"), (0, "#6a5a1c"), (.42, "#2fae6a"))]
def ped(h, f, y): D = h.W.D; f.box(D, -.2, .2, y - .62, y + .62, .0, .24, PL("#1d1f21"), skip=""); [f.box(D, -.14, .14, y + a, y + a + .32, .24, .25, PL(c), skip="b") for a, c in ((.2, "#d8382c"), (-.2, "#26362c"), (-.56, "#26362c"))]
def cab2(h, s, o, a, b, H, c, top=None, pole_=0., along=False):
    """설비함: a 는 개항로 쪽, b 는 우현로 쪽 길이"""
    x, z = X(s, o); G, D = h.W.G, h.W.D; g = h.gy(x, z); t, n = (wdir(kE if s > -80 else kW, o)[0], None) if along else (np.array(N_), None); n = np.array((-t[1], t[0])); f = Fr((x, z), t, n); b2, a2 = b / 2, a / 2; y0 = g + pole_
    if pole_: cone_(D, x, z, g, .09, .09, pole_, PL("#5f6365"), n=8)
    f.box(G, -b2, b2, y0 - (.1 if not pole_ else 0), y0 + H, -a2, a2, M(c, "plain"), skip=""); f.box(D, -b2 - .03, b2 + .03, y0 + H, y0 + H + .06, -a2 - .03, a2 + .03, PL(top or shade(PL(c), .12)) if top else shade(PL(c), .12), skip=""); [v.box(D, -b2 + .1, b2 - .1, y0 + .2, y0 + H - .15, a2, a2 + .012, shade(PL(c), .06), skip="b") for v in (f, Fr(f.o, -f.t, -f.n))]; [[v.box(D, u - .18, u + .18, y0 + .35 + .07 * k, y0 + .375 + .07 * k, a2 + .012, a2 + .02, shade(PL(c), .3), skip="b") for k in range(5)] for v in (f, Fr(f.o, -f.t, -f.n)) for u in ((-b2 * .5, b2 * .5) if b > 1.2 else (0,))]
    q = [f.uv(u, v) for u, v in ((-b2, -a2), (b2, -a2), (b2, a2), (-b2, a2))]; [fence_(h, q[i], q[(i + 1) % 4], g - .4, g + H + .5) for i in range(4)]
def bluelamp(h, s, o, sg):
    """파란 밑동의 가로등: 길 위로 굽은 등, 보도 쪽 낮은 등, 세로판 'SINPO', 보라 깃발"""
    W, G, D = h.W, h.W.G, h.W.D; x, z = X(s, o); g = h.gy(x, z); t, n = wdir(kE if sg < 0 else kW, o); r = n * (1 if sg > 0 else -1); bl = M("#2c4f86", "plain"); cone_(G, x, z, g - .1, .17, .15, 3.1, bl, n=12); cone_(G, x, z, g + 3.0, .1, .08, 5.6, M("#6f8fa8", "plain"), n=10); [cone_(D, x, z, g + y, .13, .13, .18, PL("#2c4f86"), n=10) for y in (4.2, 6.4)]
    c = np.array((x, z)); P = [(0, 8.5), (.5, 9.1), (1.3, 9.35), (2.6, 9.3)]; [D.beam(V(*_v(c + r * a, g + y0)), V(*_v(c + r * b, g + y1)), .07, .07, PL("#6f8fa8")) for (a, y0), (b, y1) in zip(P, P[1:])]; f = Fr(tuple(c + r * 2.9), t, r); f.box(D, -.16, .16, g + 9.2, g + 9.34, -.45, .45, PL("#8d9ca8"), skip=""); P = [(0, 4.4), (.35, 4.75), (.7, 4.6)]; [D.beam(V(*_v(c - r * a, g + y0)), V(*_v(c - r * b, g + y1)), .05, .05, PL("#2c4f86")) for (a, y0), (b, y1) in zip(P, P[1:])]; e = c - r * .75; cone_(D, e[0], e[1], g + 4.3, .34, .12, .26, PL("#b9a98a"), n=12); W.shopglow.append([round(float(e[0]), 2), round(g + 4.2, 2), round(float(e[1]), 2)])
    if s > -96 and sg > 0:
        for k in (1, -1): f = Fr(tuple(c - t * 0 + r * .5), r * k, None); f.n = np.array((-f.t[1], f.t[0])); f.box(D, -.2, .2, g + 5.0, g + 6.35, .0, .05, PL("#eef0f0"), skip=""); [W.sign(f, 0, g + 6.2 - .26 * i, .055, .3, .26, c_, ("#eef0f0", "#26282c"), bare=True) for i, c_ in enumerate("SINPO")]
    f = FM(tuple(c + r * .38), r, t); f.box(D, -.28, .28, g + 2.5, g + 4.0, -.01, .01, PL("#8a5aa0"), skip=""); W.fences.append([round(x, 2), round(z, 2), .22, round(g - .3, 2), round(g + 3, 2)])
def nopark(h, s, o):
    x, z = X(s, o); W, D = h.W, h.W.D; g = h.gy(x, z); cone_(D, x, z, g - .1, .05, .05, 3.0, PL("#c9ccca"), n=8); t, n = wdir(kE, o); W.fences.append([round(x, 2), round(z, 2), .12, round(g - .3, 2), round(g + 2.4, 2)])
    for k in (1, -1): f = Fr((x, z), n * k, None); f.n = np.array((-f.t[1], f.t[0])); disc1(D, f, 0, g + 2.7, .36, .05, "#c8322c"); disc1(D, f, 0, g + 2.7, .29, .056, "#2a5fb0"); D.beam(f.p(-.2, g + 2.9, .064), f.p(.2, g + 2.5, .064), .06, .006, PL("#c8322c")); f.box(D, -.34, .34, g + 1.75, g + 2.25, .03, .05, PL("#eef0ec"), skip="b"); W.sign(f, 0, g + 2.08, .055, .58, .17, "견인지역", ("#eef0ec", "#2a5fb0"), bare=True)
def guard(h, L):
    """우현로 보도 울타리: 쇠 기둥 사이에 타원 고리와 둥근 분홍 판"""
    D = h.W.D; st = PL("#a9a599"); ls = LineString(L); n = max(1, round(ls.length / 2.1)); P = [ls.interpolate(i / n, normalized=True) for i in range(n + 1)]; P = [(p.x, p.y) for p in P]
    for i, p in enumerate(P):
        g = h.gy(*p); cone_(D, p[0], p[1], g - .05, .055, .055, 1.02, st, n=8)
        if i == n: break
        q = P[i + 1]; gq = h.gy(*q); at = lambda u, y: V(p[0] + (q[0] - p[0]) * u, g + (gq - g) * u + y, p[1] + (q[1] - p[1]) * u); D.beam(at(0, .9), at(1, .9), .045, .045, st); D.beam(at(0, .16), at(1, .16), .04, .04, st); [D.beam(at(u, .16), at(u, .9), .03, .03, st) for u in (.3, .7)]
        E_ = [(u0 + .13 * math.cos(a), .53 + .2 * math.sin(a)) for u0 in (.16, .84) for a in np.linspace(0, 6.283, 9)]; [D.beam(at(*E_[k]), at(*E_[k + 1]), .025, .025, st) for k in range(17) if k != 8]
        if i % 2 == 0: f = Fr(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), (np.array(q) - p) / math.dist(p, q), None); f.n = np.array((-f.t[1], f.t[0])); (D.beam(at(.5, .16), at(.5, .9), .025, .025, st), [disc1(D, v, 0, (g + gq) / 2 + .53, .17, .02, "#c98a7a", 12) for v in (f, Fr(f.o, -f.t, -f.n))])
        fence_(h, p, q, min(g, gq) - .4, max(g, gq) + 1.05)
def stairs(h, a, b, n, w, y, up):
    """지하상가 계단: a(들어가는 쪽)에서 b 쪽으로 내려가요"""
    G, D = h.W.G, h.W.D; a, b = np.array(a), np.array(b); L = math.dist(a, b); t = (b - a) / L; f = FM(tuple(a), t, n); wl = M("#cfccc2", "tile"); r = .29; k = int(min(17, (L - .7) / r))
    for i in range(k): yy = y - .168 * (i + 1); f.box(G, r * i, r * (i + 1) + .02, yy - .6, yy, .0, w, M("#a9a69e", "slab"), skip="db"); f.box(D, r * i, r * i + .04, yy - .012, yy + .004, .0, w, PL("#d9b23a"), skip="d")
    yy = y - .168 * k; f.box(G, r * k, L, yy - .2, yy, .0, w, M("#8f8d86", "slab"), skip="d"); [f.box(G, .0, L, yy - .3, y + .3, *z, wl, skip="d") for z in ((-.18, .02), (w - .02, w + .18))]; f.box(G, L - .04, L + .14, yy - .3, y + .3, .0, w, wl, skip="d"); f.box(D, L - .07, L - .04, yy, yy + 2.1, .2, w - .2, PL("#17191b"), skip=""); [D.beam(f.p(.1, y + .8, z), f.p(r * k, yy + .9, z), .05, .05, PL("#b9bcbb")) for z in (.12, w - .12)]
def entrance(h):
    """신포지하도상가 출입구: 남동(25번)은 은빛 띠 지붕 위에 실외기 탑 넷, 서쪽(24번)과 북동은 비스듬한 유리 지붕"""
    W, G, D = h.W, h.W.G, h.W.D; rk = M("#a39d8e", "rubble"); iron = M("#4a4642", "plain"); al = M("#b3b9bc", "panel")
    p, q, w = VENT; a, b, t, n, B = box_of(p, q, w, 1); L = math.dist(a, b); f = FM(tuple(a), t, n); y = float(np.mean([h.gy(*B[0]), h.gy(*B[2])]))
    yb = lambda u: h.gy(*f.uv(u, -.3)); f.box(G, -.1, L, y - .6, y + .62, .0, .42, rk, skip="d"); f.box(G, -.1, L, y - .6, y + .62, w - .42, w, rk, skip="d"); f.box(G, -.1, .55, y - .6, y + .62, .42, w - .42, rk, skip="d"); [f.box(G, -.14, L + .04, y + .62, y + .74, *z, M("#b9b4a8", "stone"), skip="") for z in ((-.05, .47), (w - .47, w + .05))]
    stairs(h, f.uv(L - .9, .6), f.uv(1.0, .6), n, w - 1.2, y + .1, 1)
    for z in (.2, w - .2): [D.beam(f.p(.2, y + v, z), f.p(L - .2, y + v, z), .05, .05, PL("#4a4a48")) for v in (.92, 1.22)]; [D.beam(f.p(u, y + .74, z), f.p(u, y + 1.22, z), .04, .04, PL("#4a4a48")) for u in np.arange(.3, L, .32)]
    for u in (.5, L * .36, L - .45):
        for z in (.22, w - .22): f.box(G, u - .15, u + .15, y + .6, y + 2.8, z - .13, z + .13, iron, skip="")
    for z in (.22, w - .22): [D.beam(f.p(u0, y + 1.7, z), f.p(u1, y + 2.75, z), .1, .1, PL("#4a4642")) for u0, u1 in ((.5, L * .36), (L * .36, .5))]
    f.box(G, -.9, L + .3, y + 2.78, y + 3.72, -.45, w + .45, al, skip=""); [f.box(D, u, u + .02, y + 2.8, y + 3.7, z, z + .012, PL("#8d9396"), skip="b") for u in np.arange(.2, L + .2, 1.15) for z in (w + .45,)]; [f.box(D, u, u + .02, y + 2.8, y + 3.7, -.462, -.45, PL("#8d9396"), skip="") for u in np.arange(.2, L + .2, 1.15)]; f.box(D, -.85, L + .25, y + 2.72, y + 2.78, -.4, w + .4, PL("#3a3c3e"), skip="t")
    for u in (.75, 2.5, 4.45, 6.5): f.box(G, u, u + .75, y + 3.72, y + 5.7, .2, .26, M("#eceeee", "plain"), skip="d"); f.box(G, u - .12, u + .87, y + 3.72, y + 5.72, .26, 3.0, M("#25272a", "rib"), skip="d"); f.box(D, u + .05, u + .7, y + 4.68, y + 4.7, .185, .2, PL("#b9bdbd"), skip=""); f.box(D, u + .3, u + .48, y + 4.35, y + 4.55, .19, .2, PL("#8d9294"), skip="")
    cone_(D, *f.uv(L - .1, -.3), y + .1, .06, .06, 2.7, PL("#d9dbda"), n=8); [fence_(h, B[i], B[(i + 1) % 4], y - .8, y + 3) for i in (0, 2, 3)]; fence_(h, f.uv(L - .05, .0), f.uv(L - .05, w), y - .8, y + 3)
    f.box(G, L + .25, L + 1.35, y - .2, y + 1.15, .1, 1.1, M("#d3d1c9", "stone"), skip=""); qq = [f.uv(u, v) for u, v in ((L + .25, .1), (L + 1.35, .1), (L + 1.35, 1.1), (L + .25, 1.1))]; [fence_(h, qq[i], qq[(i + 1) % 4], y - .5, y + 1.4) for i in range(4)]
    sy = f.uv(L + .55, w - .35); pylon(h, sy, t, "신포지하도상가", "25")
    for (p, q, w), sg, num in ((ENT, -1, "24"), (NEC, 1, None)):
        a, b, t, n, B = box_of(p, q, w, sg); L = math.dist(a, b); f = FM(tuple(a), t, n); y = float(np.mean([h.gy(*B[0]), h.gy(*B[2])])) if Pg(ZONE).contains(Point(*(a + n))) else h.gy(*a)
        f.box(G, .0, L, y - .7, y + .42, .0, .36, rk, skip="d"); f.box(G, .0, L, y - .7, y + .42, w - .36, w, rk, skip="d"); f.box(G, .0, .5, y - .7, y + .42, .36, w - .36, rk, skip="d"); [f.box(G, -.05, L + .05, y + .42, y + .54, *z, M("#8a867c", "stone"), skip="") for z in ((-.05, .41), (w - .41, w + .05))]
        num and stairs(h, f.uv(L - .9, .6), f.uv(1.0, .6), n, w - 1.2, y + .1, 1)
        H = lambda u: float(np.interp(u, (0, L * .45, L * .46, L), (1.25, 1.55, 1.75, 2.45))); st = PL("#8f979b")
        for z in (.2, w - .2): [f.box(D, u - .05, u + .05, y + .5, y + H(u), z - .05, z + .05, st, skip="") for u in np.linspace(.2, L - .2, 5)]; [D.beam(f.p(u0, y + H(u0), z), f.p(u1, y + H(u1), z), .1, .1, st) for u0, u1 in ((.0, L * .45), (L * .46, L))]; [W.F.quad(f.uv(ua, z), f.uv(ub, z), y + .56, y + min(H(u0), H(u1)) - .08, M("#a9c0c2", "plain"), "glass", n=2, ch=.8, seed=int(u0 * 7), sash="silver") for u0, u1 in ((.25, L * .45), (L * .47, L - .25)) for ua, ub in ((u0, u1), (u1, u0))]
        for u0, u1 in ((-.2, L * .45), (L * .46 - .1, L + .5)):
            k = (H(u1 if u1 < L else L) - H(max(0, u0))) / (u1 - u0); ya, yb_ = y + H(max(0, u0)) + .12, y + H(min(L, u1)) + .12; v = [f.p(u0, ya, -.35), f.p(u1, yb_, -.35), f.p(u1, yb_, w + .35), f.p(u0, ya, w + .35)]; G.quad(*v, M("#aebfc2", "plain")); G.quad(*v[::-1], M("#8fa3a7", "plain")); m = int((u1 - u0) / .55); [D.beam(f.p(u0 + (u1 - u0) * i / m, ya + (yb_ - ya) * i / m + .03, -.35), f.p(u0 + (u1 - u0) * i / m, ya + (yb_ - ya) * i / m + .03, w + .35), .03, .04, st) for i in range(m + 1)]; [D.beam(f.p(u0, ya, z), f.p(u1, yb_, z), .1, .12, st) for z in (-.35, w + .35)]
        [fence_(h, B[i], B[(i + 1) % 4], y - .8, y + 3) for i in (0, 2, 3)]; fence_(h, f.uv(L - .05, .0), f.uv(L - .05, w), y - .8, y + 3)
        if num: pylon(h, f.uv(L + .35, .2), t, "신포지하도상가", "24")
def pylon(h, p, t, txt, num):
    W, G, D = h.W, h.W.G, h.W.D; g = h.gy(*p); n = np.array((-t[1], t[0])); f = Fr(tuple(p), t, n); f.box(G, -.2, .2, g - .1, g + 2.55, -.2, .2, M("#232527", "plain"), skip="")
    for v in (Fr(f.o, f.t, f.n), Fr(f.o, -f.t, -f.n), Fr(f.o, f.n, -f.t), Fr(f.o, -f.n, f.t)): W.sign(v, 0, g + 1.62, .205, .3, 1.75, txt, ("#232527", "#e9e7e0"), vertical=True, bare=True); W.sign(v, 0, g + .52, .205, .3, .26, num, ("#232527", "#e9e7e0"), bare=True)
    W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), .28, round(g - .3, 2), round(g + 2.6, 2)])
