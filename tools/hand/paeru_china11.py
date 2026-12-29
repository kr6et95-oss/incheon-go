"""구역 C11: 황제의 계단 — 해바라기 바닥 옆 첫 계단에서 용무늬 참, 그림 계단 넷, 십이지신 마당, 선린문까지. (2026-12-29)

자리는 위성사진(카카오), 겉모습은 거리사진(2025년 7월)과 구글 지도의 둥근 사진(2018·2020년), 신문의 드론 사진을 보고 옮겼어요.
**비탈길이 아니라 다섯 단 터**예요: 참마다 폭 전체가 평평하고, 다음 참을 받치는 붉은 옹벽이 가운데 계단 양옆 오목한 터의 끝에 서요. 단 수는 사진에서 셌고(첫 계단 18, 그림 계단 19·15·11·10, 문 앞 14) 한 단 높이는 15.8 cm 로 셈했어요.
어림한 것: 골목 계단의 높이, 집들의 뒤쪽과 지붕 위, 흰 건물의 아래층. 새로 그린 것: 계단·벽·둥근 창의 그림(실제 그림을 옮기지 않고 같은 자리에 하늘과 의자·숲·바다를 새로 그림). 옮기지 않은 것: 영화 포스터, 펼침막, 전화번호, 점집 이름, 십이지신 조각의 자세한 생김."""
from cnkit import *
import chinatown_gates as GATE
from figures import sphere
from paeru_china6 import wtext
from paeru_china9 import LR, wallp, gable, slope, pane
from paeru_jayu1 import hedge, fence_
from paeru_jayu2 import tw, seg
import paeru_china11b as ST
ZONE = [(145.4, -36.6), (145.4, -22.2), (147.5, -21.6), (147.9, -20.3), (174.9, -20.5), (175.1, -8.9), (202.9, -9.2), (212.2, -17.2), (214.0, -18.6), (216.0, -19.4), (216.6, -19.5), (221.4, -16.9), (223.3, -17.4), (227.2, -20.5), (229.9, -23.3), (230.2, -26.4), (229.35, -26.4), (229.35, -32.4), (230.1, -33.2), (226.9, -35.9), (213.6, -68.8), (212.35, -68.5), ST.P(33.0), ST.P(END_ := 21.0), ST.P(21.0, 8.9), (201.4, -54.2), (198.2, -48.4), (190.6, -45.4), (187.6, -42.6), (182.4, -44.4), (178.6, -45.4), (171.6, -45.6), (165.8, -45.0), (161.0, -48.0), (159.2, -55.8), (157.0, -56.2), (147.4, -53.2), (146.4, -44.4)]
RD, L1, L2, L3, L4, L5, LG = 21.75, 24.6, 27.6, 29.97, 31.71, 33.29, 35.5
NW_, ZN, ZS = -31.4, -32.2, -20.3
# 그림 계단: (아래 x, 위 x, 가운데 z, 아래 높이, 위 높이, 단 수)
FL = [(159.75, 167.1, -26.55, L1, L2, 19), (170.0, 175.8, -26.75, L2, L3, 15), (180.5, 184.8, -27.0, L3, L4, 11), (190.0, 193.6, -27.25, L4, L5, 10)]
HW = 1.95
CTL = [(145.4, -36, 21.75), (145.4, -30, 21.75), (145.4, -23, 21.75), (148, -34, 21.8), (152, -34.5, 21.85), (147, -44, 21.7), (147.6, -52, 21.6)]
RED_, STN, WHT = "#a8362c", "#c6c1b5", "#e6e8e6"
def old_fix(js, e, I):
    """옛 비탈 계단에 화면이 얹던 그림(stairArt)을 걷어요"""
    if e.get("stairArt"): e["stairArt"] = [q for q in ([v for v in L if not I(v[0], v[2])] for L in e["stairArt"]) if q]

def build():
    h = Hand("c11", ZONE, CTL, seed=1912, join="paeru_china11", smooth=.2); W = h.W; Pg = lambda q: Polygon(q).buffer(0); bx = lambda a, b, c, d: sbox(a, min(b, d), c, max(b, d))
    st1 = bx(145.5, ZN, 152.4, -22.5); sts = [bx(a, zc - HW, b, zc + HW) for a, b, zc, *_ in FL]; gst = bx(213.6, -33.7, 219.4, -23.8); h.used = h.used.union(unary_union([st1, *sts, gst]))
    # 북쪽 골목 계단(벽 위): 참1 옆 세 단 → 찻집 앞 → 열여섯 단 → 만두집 앞 → 열다섯 단 → 참3
    A0, A1, A2 = L1 + .48, L2, L3; al1, al2, al0 = bx(162.3, -33.6, 168.2, NW_), bx(172.0, -33.6, 177.6, NW_), bx(154.2, -34.0, 155.4, ZN + .2); h.used = h.used.union(unary_union([al0, al1, al2]))
    pl1 = h.level(bx(155.4, -34.3, 162.3, NW_), A0, fit=False); pl2 = h.level(bx(168.2, -34.6, 172.0, NW_), A1, fit=False); pl3 = h.level(bx(177.6, -34.2, 178.6, NW_), A2, fit=False)
    t1 = h.level(Pg([(152.4, ZN), (155.4, ZN), (155.4, NW_), (167.1, NW_), (167.1, ZS), (152.4, ZS)]), L1, fit=False); t2 = h.level(bx(167.1, NW_, 175.8, ZS), L2, fit=False); t3 = h.level(bx(175.8, NW_ - .6, 184.8, -21.3), L3, fit=False)
    al = h.level(Pg([(178.6, -34.4), (178.6, -32.0), (184.8, -32.0), (190.0, -32.0), (190.0, -35.6), (187.9, -35.6), (187.0, -39.2), (184.8, -39.8), (182.6, -44.4), (178.6, -45.4), (178.8, -36.0)]), [[178.6, -33, L3], [184.6, -33, L4 - .1], [190, -33, L4], [188, -35, L4 - .1], [182, -36, 30.4], [184, -39, 30.2], [181, -43, 29.6], [179, -45, 29.4]], fit=False)
    t4 = h.level(bx(184.8, -32.0, 193.6, -21.4), L4, fit=False); t5 = h.level(Pg([(193.6, -35.6), (213.6, -35.6), (213.6, -22.0), (193.6, -21.5)]), L5, fit=False)
    bk = h.level(Pg([(213.6, -35.5), (213.6, -33.7), (219.4, -33.7), (219.4, -34.7), (218.55, -34.95), (217.3, -34.3), (215.6, -34.6), (214.8, -35.1)]), [[213.7, -34.6, L5 + .1], [216.5, -34.2, L5 + 1.3], [219.3, -34.2, LG], [214.4, -35.0, 33.9]], fit=False); bs = h.level(Pg([(213.6, -23.8), (219.4, -23.8), (219.4, -22.5), (218.2, -20.2), (216.6, -19.5), (216.0, -19.4), (214.6, -20.6), (213.6, -21.9)]), [[213.7, -22.6, L5 + .1], [216.5, -22.6, L5 + 1.2], [219.3, -22.6, LG], [217, -20.4, 35.1], [214.6, -20.8, 34.4]], fit=False)
    # 바닥
    SL, SL2 = "#b8b6af", "#c3beb3"
    drag = bx(153.1, -31.0, 159.6, -22.6); h.add("wblock", drag.difference(unary_union(sts)), col="#d9cdb0", mat="slab", lift=.0, on=t1); h.add("walk", t1, col="#b3ada4", mat="slab", lift=.0, on=t1); [h.add("walk", p, col="#a9a7a1", mat="slab", lift=.0, on=p) for p in (pl1, pl2, pl3)]; h.add("walk", t2, col=SL, mat="slab", lift=.0, on=t2); h.add("walk", t3, col=SL2, mat="slab", lift=.0, on=t3); h.add("conc", al, col="#a8a59c", lift=.0, on=al); h.add("walk", t4, col=SL2, mat="slab", lift=.0, on=t4)
    h.add("wblock", t5, col="#cbc6bb", mat="slab", lift=.0, on=t5); [h.add("lawn", p, col="#77793f", lift=.0, on=p) for p in (bk, bs)]
    ST.ground(h)
    h.add("walk", h.Z.intersection(bx(144, -36.6, 152.4, ZN)), col="#b5aea2", mat="slab", lift=.05); h.add("wblock", h.Z.intersection(bx(144, -58, 149.4, -36.6)), col="#b7afa1", mat="slab", lift=.05); h.add("walk", h.Z.intersection(bx(144, ZN, 145.5, -20)), col="#a7abad", mat="slab", lift=.02); h.add("conc", h.Z.difference(h.used), col="#a29e95", lift=.0)
    marks(h, t1, t5); h.bake(); stair1(h); painted(h); alley(h, A0, A1, A2); gatestair(h); walls(h); gate(h); north(h); south(h); props(h); ST.murals(h); ST.eastside(h); ST.cafe(h); return h

def marks(h, t1, t5):
    """용무늬 돌바닥(새로 그린 구름과 용), 윗마당의 네모·동그라미 별무늬와 붉은 마름 줄"""
    k = "#6f6048"; c = np.array([156.4, -26.8]); u = np.linspace(0, 1, 60); P = np.c_[c[0] + 1.9 * np.sin(u * 8.2) * (1 - .25 * u), c[1] - 3.6 + 7.2 * u]; w = .42 * np.sin(np.pi * np.clip(u * .94 + .06, 0, 1)) ** .6 + .05; body = unary_union([LineString([a, b]).buffer(r) for a, b, r in zip(P, P[1:], w)]); inner = unary_union([Point(*P[i]).buffer(w[i] * .42) for i in range(4, 58, 3)]); h.paint(body.difference(inner), k, lift=.012, trim=False)
    hd = Point(*P[-1]).buffer(.62).union(Polygon([P[-1] + v for v in ((-.3, .4), (.3, .4), (.12, 1.05), (-.12, 1.05))])).difference(Point(P[-1][0] - .22, P[-1][1] + .1).buffer(.1)).difference(Point(P[-1][0] + .22, P[-1][1] + .1).buffer(.1)); h.paint(hd, k, lift=.013, trim=False)
    for i in (12, 26, 40, 52):                                                  # 발과 갈기
        a = P[i]; t = P[i + 1] - P[i - 1]; t /= np.hypot(*t); n = np.array([-t[1], t[0]]); [h.paint(LineString([a + n * s * w[i], a + n * s * (w[i] + .55) + t * .2]).buffer(.07).union(unary_union([LineString([a + n * s * (w[i] + .5) + t * .2, a + n * s * (w[i] + .78) + t * e]).buffer(.035) for e in (-.1, .2, .5)])), k, lift=.012, trim=False) for s in (-1, 1)]
    rg = np.random.default_rng(3)
    for x, z in ((153.9, -30.2), (158.6, -30.0), (153.8, -26.4), (159.0, -23.6), (153.9, -23.4), (158.9, -27.2)): [h.paint(Point(x + dx, z + dz).buffer(r).difference(Point(x + dx, z + dz).buffer(r * .6)), k, lift=.012, trim=False) for dx, dz, r in ((0, 0, .34), (.42, .1, .26), (-.36, .14, .24), (.1, .34, .2))]
    q = np.array([204.6, -27.55]); rd = "#8f4a42"; sq = sbox(q[0] - 2.8, q[1] - 2.75, q[0] + 2.8, q[1] + 2.75); h.paint(sq.difference(sq.buffer(-.28, join_style=2)), rd, lift=.012, trim=False); ring = Point(*q).buffer(2.3, quad_segs=14); h.paint(ring.difference(ring.buffer(-.16)), "#7b7a76", lift=.012, trim=False)
    [h.paint(Polygon([q + 1.9 * np.array([math.cos(a), math.sin(a)]), q + .42 * np.array([math.cos(a + .5), math.sin(a + .5)]), q, q + .42 * np.array([math.cos(a - .5), math.sin(a - .5)])]), "#6f6d69" if j % 2 else rd, lift=.013, trim=False) for j, a in enumerate(np.arange(8) * math.pi / 4)]
    for x in np.arange(195.0, 213.0, .95):
        if abs(x - q[0]) > 3.0: [h.paint(Polygon([(x - .24, z), (x, z - .24), (x + .24, z), (x, z + .24)]), "#b98a80", lift=.011, trim=False) for z in (q[1] - .5, q[1] + .1, q[1] + .7)]
    ST.marks(h)

def art(k, r, n, m):
    """계단 챌면 그림(새로 그림): k 번째 계단, 아래에서 r/n 째 단, 가로 0~1 의 m → 빛깔"""
    y = (r + .5) / n; x = m * 2 - 1
    if k == 0:                                                                 # 풀밭과 붉은 길 → 파란 하늘의 금빛 의자
        if y < .22: return "#a8403a" if abs(x) < .3 else ("#b9c46a" if r % 2 else "#a3b65a")
        ax = abs(x)
        if .3 < y < .78 and ax < .42 - (.16 if y > .62 else 0): return ("#d9a83a" if ax > .3 or y > .7 else "#b03a30" if y > .5 else "#e6c66a" if ax < .2 else "#c98f2c")
        if .22 <= y <= .3 and ax < .46: return "#8f6a2a"
        if .3 < y < .72 and .6 < ax < .84: return "#8f988a" if (r + int(m * 40)) % 3 else "#a9b0a0"
        c = .5 + .5 * math.sin(x * 5 + y * 9) * math.sin(y * 13 + 1); return "#dfeef2" if c > .8 else "#7fbfe0" if y > .55 else "#93cbe2"
    if k == 1:                                                                 # 안개 낀 초록 숲
        c = .5 + .5 * math.sin(x * 7 + 3 * math.sin(y * 5)) * math.sin(y * 11 + x * 2); return "#dfe8e2" if c > .88 else "#2f5a44" if y < .35 + .15 * math.sin(x * 6) else "#5d8a6a" if c > .5 else "#3f7054"
    if k == 2: c = .5 + .5 * math.sin(x * 6 + y * 3) * math.sin(y * 9 + 2); return "#e6f1f2" if c > .78 else "#5fa8c8" if y < .5 else "#8fc9dc"       # 바다와 구름
    c = .5 + .5 * math.sin(x * 5 - y * 4) * math.sin(y * 7 + 1); return "#f0f4f2" if c > .8 else "#9fd3e4" if y < .7 else "#bfe0ea"
def post_(h, x, z, y0, y1):
    """화강석 네모 기둥과 공 머리"""
    G = h.W.G; c = M(STN, "stone"); G.cbox((x, (y0 + y1) / 2, z), (.28, y1 - y0, .28), c); sphere(h.W.D, x, y1 + .15, z, .17, c, seg=10, rings=6)
def bars_(h, A, B, dy=(.86, .44), r=.15):
    """두 기둥 사이 굵은 둥근 막대 둘. A·B: (x, 바닥 높이, z)"""
    [h.W.G.beam(V(A[0], A[1] + e, A[2]), V(B[0], B[1] + e, B[2]), r, r, M("#cfcac0", "stone")) for e in dy]
def balus(h, P, H=1.05, block=True, skip=()):
    """돌난간: P = [(x, 바닥, z)…]"""
    [post_(h, x, z, y - .3, y + H) for j, (x, y, z) in enumerate(P) if j not in skip]; [bars_(h, a, b) for a, b in zip(P, P[1:])]
    if block: [fence_(h, (a[0], a[2]), (b[0], b[2]), min(a[1], b[1]) - .6, max(a[1], b[1]) + H) for a, b in zip(P, P[1:])]
KEY = ["1111111", "1000001", "1011101", "1010101", "1000101", "1111101"]
def stair1(h):
    """첫 계단: 폭 9.7 m 화강석 열여덟 단, 챌면에 분홍·노랑 회문 띠 두 묶음, 북쪽 돌 턱과 쇠난간"""
    G, D = h.W.G, h.W.D; x0, x1, za, zb = 145.5, 152.4, ZN, -22.5; n = 18; r = (L1 - RD) / n; c = M("#cdc6b8", "stucco"); cr = M("#beb7a9", "stucco"); h.flights.append(sbox(x0, za, x1, zb)); t = (x1 - x0) / n
    PK, YL = PL("#d8447a"), PL("#e6d23a")
    for k in range(n):
        xa, y = x0 + t * k, RD + r * (k + 1); G.quad(V(xa, y - r - .06, za), V(xa, y - r - .06, zb), V(xa, y, zb), V(xa, y, za), cr); G.quad(V(xa, y, za), V(xa, y, zb), V(xa + t, y, zb), V(xa + t, y, za), c)
        for z0, seq in ((-26.5, (PK, YL, PK)), (-32.0, (PK, YL, PK))):
            for j, cc in enumerate(seq):
                w = (1.05, 1.35, 1.05)[j]; z_ = z0 + (0, 1.12, 2.54)[j]; m = 7; s = w / m; row = KEY[(k + j * 2) % 6]; q = 0
                while q < m:
                    if row[q] == "1":
                        e = q
                        while e < m and row[e] == "1": e += 1
                        D.quad(V(xa - .008, y - r + .02, z_ + s * q), V(xa - .008, y - r + .02, z_ + s * e), V(xa - .008, y - .015, z_ + s * e), V(xa - .008, y - .015, z_ + s * q), cc); q = e
                    else: q += 1
    ys = lambda q: RD + (L1 - RD) * min(1, max(0, (q - .1) / (x1 - x0))); L = [(x0 - .3, za - .02), (x1 + 1.6, za - .02)]; h.wall(L, lambda q: min(L1, ys(q)) + .34, M("#b5afa3", "stucco"), y0=20.6, th=.36, side=tw(L, (150, -40)), step=.8); h.rail([(x0, za - .2), (x1 + 1.5, za - .2)], .95, "#a9aeb0", 1.6, 2, .05, y=lambda q: min(L1, ys(q)) + .34, pick=.42)
    L = [(x0 - .3, zb + .02), (x1, zb + .02)]; h.wall(L, lambda q: ys(q) + .3, M("#b5afa3", "stucco"), y0=20.6, th=.3, side=tw(L, (150, -10)), step=.8); h.rail([(x0, zb + .18), (x1, zb + .18)], .95, "#a9aeb0", 1.7, 2, .045, y=lambda q: ys(q) + .3, pick=.42)
def painted(h):
    """그림 계단 넷: 잿빛 화강석 디딤, 챌면 그림, 노란 벽돌 옆단, 굵은 돌난간"""
    G, D = h.W.G, h.W.D; tr, yb = M("#c9c5bb", "stone"), M("#d0a53a", "brick")
    for k, (x0, x1, zc, y0, y1, n) in enumerate(FL):
        t, r = (x1 - x0) / n, (y1 - y0) / n; h.flights.append(sbox(x0, zc - HW, x1, zc + HW)); za, zb = zc - HW, zc + HW; ia, ib = za + .62, zb - .62
        for i in range(n):
            xa, y = x0 + t * i, y0 + r * (i + 1); G.quad(V(xa, y - r - .05, ia), V(xa, y - r - .05, ib), V(xa, y, ib), V(xa, y, ia), tr); G.quad(V(xa, y, za), V(xa, y, zb), V(xa + t, y, zb), V(xa + t, y, za), tr)
            for a, b in ((za, ia), (ib, zb)): G.quad(V(xa, y - r - .05, a), V(xa, y - r - .05, b), V(xa, y, b), V(xa, y, a), yb); D.quad(V(xa, y + .006, a), V(xa, y + .006, b), V(xa + t * .5, y + .006, b), V(xa + t * .5, y + .006, a), yb)
            m = 36; w = (ib - ia) / m; q = 0; C = [art(k, i, n, (j + .5) / m) for j in range(m)]
            while q < m:
                e = q
                while e < m and C[e] == C[q]: e += 1
                D.quad(V(xa - .008, y - r + .012, ia + w * q), V(xa - .008, y - r + .012, ia + w * e), V(xa - .008, y - .02, ia + w * e), V(xa - .008, y - .02, ia + w * q), PL(C[q])); q = e
            for z, s in ((za, 1), (zb, -1)): q = [V(xa, y0 - .5, z), V(xa + t, y0 - .5, z), V(xa + t, y, z), V(xa, y, z)]; G.quad(*(q[::-1] if s > 0 else q), M("#b3aea3", "stone"))
        m = max(2, round((x1 - x0) / 1.75)); Y = lambda u: y0 + (y1 - y0) * u
        for z in (za + .2, zb - .2): balus(h, [(x0 + .12 + (x1 - x0 - .12) * j / m, Y(j / m) + .02, z) for j in range(m + 1)], 1.0)
def alley(h, A0, A1, A2):
    """북쪽 집들 앞을 따라 오르는 골목 계단과 쇠난간"""
    G = h.W.G; c = M("#a29e95", "stucco"); zm = (-33.6 + NW_) / 2; w = 2.2
    for a, b, y0, y1, n, zc, ww in ((154.2, 155.4, L1, A0, 3, -33.0, 2.0), (162.3, 168.2, A0, A1, 16, zm, w), (172.0, 177.6, A1, A2, 14, zm, w)): h.flight((a, zc), (b, zc), ww, y0, y1, n, col="#aaa69c", mat="stucco")
    prof = lambda x: float(np.interp(x, [155.4, 162.3, 168.2, 172.0, 177.6, 178.6], [A0, A0, A1, A1, A2, A2]))
    for a, b in ((155.5, 168.2), (171.9, 178.4)): h.rail([(a, NW_ - .1), (b, NW_ - .1)], 1.0, "#9aa0a3", 1.5, 2, .05, y=lambda q, a=a: prof(a + q) + .02, pick=.3)
    fence_(h, (154.0, -34.1), (190, -34.4), 24, 36) if False else None; h.rail([(155.45, NW_ - .1), (155.45, -32.0)], 1.0, "#9aa0a3", 1.0, 2, .05, y=lambda q: A0, block=False) if False else None
def gatestair(h):
    """선린문 앞 넓은 잿빛 계단 열네 단과 양옆 턱·쇠난간"""
    x0, x1, za, zb = 213.6, 219.4, -33.7, -23.8; h.flight((x0, (za + zb) / 2), (x1, (za + zb) / 2), zb - za, L5, LG, 14, col="#a6a6a2", mat="slab"); ys = lambda q: L5 + (LG - L5) * min(1, q / (x1 - x0))
    for z, o in ((za, -1), (zb, 1)): L = [(x0 - .2, z), (x1, z)]; h.wall(L, lambda q: ys(q) + .3, M("#b0aca2", "stone"), y0=32.0, th=.34, side=tw(L, (216, z + o * 5)), step=.8); h.rail([(x0, z + o * .18), (x1, z + o * .18)], .95, "#8f9599", 1.5, 2, .05, y=lambda q: ys(q) + .3, pick=.36)
def roundpic(h, f, x, y, r, k):
    """붉은 벽의 둥근 창 그림: 잿빛 테와 새로 그린 산수"""
    W, D = h.W, h.W.D; W.disc(D, f, x, y, .02, r + .13, PL("#8f8d86"), 26); W.disc(D, f, x, y, .035, r, PL(("#8fc3d8", "#e0b27a", "#a9cbd6", "#c9b6cf")[k % 4]), 26); z = .045
    for i, (c, a, b) in enumerate((("#6f8f8a", .1, .32), ("#4f7060", -.18, .26), ("#35513f", -.42, .2))):
        Q = [(x + r * .97 * math.sin(t), y + r * .97 * -math.cos(t)) for t in np.linspace(-1.25 + i * .18, 1.25 - i * .18, 11)]; top = [(u, min(y + math.sqrt(max(0, r * r * .94 - (u - x) ** 2)), y + r * (a + b * math.sin(u * 3.1 + k * 2 + i) * .6))) for u in np.linspace(Q[-1][0], Q[0][0], 11)]
        for (p, q), (s, t) in zip(zip(Q, Q[1:]), zip(top[::-1], top[::-1][1:])): D.quad(f.p(p[0], p[1], z + i * .006), f.p(q[0], q[1], z + i * .006), f.p(t[0], max(q[1], t[1]), z + i * .006), f.p(s[0], max(p[1], s[1]), z + i * .006), PL(c))
    W.disc(D, f, x + r * .35, y + r * .5, .05, r * .14, PL("#f2e2b0"), 12)
def walls(h):
    """참을 받치는 붉은 옹벽 넷(가운데 계단 양옆), 검은 기와 갓, 둥근 창 그림과 그림판, 윗돌난간 / 골목 쪽 붉은 벽 / 남쪽 쪽벽"""
    G, D, W = h.W.G, h.W.D, h.W; rm = M(RED_, "stucco"); k = 0; ew = np.array([-1., 0.])
    for i, (x0, x1, zc, y0, y1, n) in enumerate(FL):
        N0 = (NW_, NW_, ZN + .2, -35.5)[i]; S1 = (-20.6, -21.5, -21.7, -21.9)[i]
        for za, zb, sd in ((N0, zc - HW, "n"), (zc + HW, S1, "s")):
            L = [(x1, za), (x1, zb)]; h.wall(L, y1 - .02, rm, y0=y0 - .5, th=.4, side=tw(L, (x1 + 5, zc))); f = LR((x1, za), ew); ln = zb - za; f = f if np.hypot(*(np.array(f.uv(ln, 0)) - (x1, zb))) < .3 else LR((x1, zb), ew)
            f.box(D, .05, ln - .05, y1 - .42, y1 - .3, .0, .3, PL("#2c2f33"), skip="b"); [f.box(D, u, u + .2, y1 - .3, y1 - .16, .0, .26, PL("#3a3e43"), skip="b") for u in np.arange(.08, ln - .22, .27)]
            m = ln / 2
            if sd == "n" and i == 0: f.box(D, m - 1.15, m + 1.15, y0 + .35, y1 - .6, .0, .06, PL("#2f8f84")); f.box(D, m - 1.0, m + 1.0, y0 + .95, y0 + 1.7, .06, .07, PL("#e0a85a"), skip="b"); f.box(D, m - 1.0, m + 1.0, y0 + 1.2, y0 + 1.35, .07, .075, PL("#b8642c"), skip="b"); wtext(D, f, m, y1 - .95, .07, 1.3, .32, "선린문", "#f4f4ee")
            elif sd == "s" and i == 0:                                         # 골판 창고 벽과 검은 그림판(포스터 그림은 옮기지 않아요)
                f.box(G, .05, ln - .05, y0, y1 - .5, .0, .12, M("#c9cdcd", "rib"), skip="b"); f.box(D, .25, ln - .5, y0 + .15, y0 + 1.75, .12, .17, PL("#24262b"), skip="b"); [f.box(D, .5 + .55 * j, .78 + .55 * j, y0 + .75, y0 + 1.3 + .1 * (j % 2), .17, .175, PL("#6f757c"), skip="b") for j in range(int((ln - 1.2) / .55))]
            else: roundpic(h, f, m, (y0 + y1) / 2 - .05, min(.82, (y1 - y0) / 2 - .42, ln / 2 - .3), k); k += 1
            zz = [za + .2, (za + zb) / 2, zb - .1] if sd == "n" else [za + .1, (za + zb) / 2, zb - .25]; balus(h, [(x1 + .06 + .16 * (abs(z - zc) > HW + .3), y1, z) for z in zz], 1.0, skip=(2,) if sd == "n" else (0,))
    # 북쪽 오목터의 벽: 위로 골목 계단이 지나요
    prof = lambda x: float(np.interp(x, [155.4, 162.3, 168.2, 172.0, 177.6, 178.6], [L1 + .48, L1 + .48, L2, L2, L3, L3]))
    for a, b, y0 in ((155.4, 167.5, L1), (172.0, 176.2, L2)): L = [(a, NW_), (b, NW_)]; h.wall(L, lambda q, a=a: prof(a + q) + .02, rm, y0=y0 - .5, th=.3, side=tw(L, (165, -40)), capc="#4a4642", capw=.04, caph=.1, step=.6)
    f = LR((159.2, NW_), np.array([0., 1.])); f = f if f.uv(1, 0)[0] > 159.2 else Fr(np.array([159.2, NW_]), np.array([1., 0.]), np.array([0., 1.])); wd = M("#6a4a38", "hwood")                                   # 벽 밑 등받이 나무 걸상
    f2 = Fr(np.array([161.6, NW_ + .35]), np.array([1., 0.]), np.array([0., 1.])); [f2.box(D, -1.6, 1.6, L1 + .42, L1 + .46, v, v + .1, wd, skip="") for v in (-.1, .03, .16, .29)]; [f2.box(D, -1.6, 1.6, L1 + .6 + .14 * j, L1 + .7 + .14 * j, -.2, -.16, wd, skip="") for j in range(3)]; [f2.box(D, u - .03, u + .03, L1, L1 + 1.0, -.22, .36, PL("#2a2c2e"), skip="") if False else f2.box(D, u - .03, u + .03, L1, L1 + .44, -.12, .36, PL("#2a2c2e"), skip="") for u in (-1.5, 0, 1.5)]; fence_(h, (160.0, NW_ + .4), (163.2, NW_ + .4), L1 - .3, L1 + .9)
    # 윗마당 북쪽 턱, 참4 북쪽 골목 어귀
    L = [(193.4, -35.5), (213.4, -35.5)]; h.wall(L, L5 + .5, M("#b9b4a8", "stucco"), y0=31.0, th=.3, side=tw(L, (200, -45)), capc="#c9c4b8", capw=.03, caph=.08); h.rail([(203, -35.6), (213.4, -35.6)], 1.0, "#6f8f86", 1.6, 2, .05, y=lambda q: L5 + .55, pick=.3)

def gate(h):
    """선린문: 앞서 만든 문 모형을 위성사진 자리(x 220.75, z -28.9)로 옮겨 세워요"""
    from glbkit import Mesh as Ms
    m = Ms(); GATE.seonrinmun(m); o = V(220.75, LG + .03, -28.9); G = h.W.G; n = len(G.p); G.p += [np.asarray(p, float) + o for p in m.p]; G.c += [list(c) if len(c) > 3 else M(list(c), "plain") for c in m.c]; G.i += [n + i for i in m.i]
    for s in (-1, 1): h.W.signs.append(dict(at=[220.75 + s * .2, round(o[1] + 6.16, 3), -28.9], yaw=round(s * math.pi / 2, 4), w=2.34, h=1.72, t="善鄰門", img="plaque-seonrinmun.webp", bg="#ecd46e", fg="#7d2420", edge="#3c7d5a"))
    for z in (-4.75, -1.95, 1.95, 4.75): h.W.fences.append([219.9, round(-28.9 + z, 2), 221.6, round(-28.9 + z, 2), LG - .5, LG + 4])

def north(h):
    """북쪽 집들: 중국제과담(분홍 2층), 그 옆 분홍 가게와 찻집 자리, 흰 낮은 집, 만사성(붉은 기와 차양), 돌집, 초록 차양 집, 흰 난간 집"""
    G, D, W, F = h.W.G, h.W.D, h.W, h.W.F; PK = "#c92f58"; S_ = np.array([0., 1.]); W_ = np.array([-1., 0.])
    A = [(148.3, -42.4), (150.1, -33.5), (155.1, -34.0), (153.3, -42.9)]; y0 = 21.8; yt = y0 + 7.0; pk = M(PK, "stucco"); wallp(h, A, 20.8, yt, pk, "#6f9a80"); r = ring_cw(Polygon(A)); fs = [face(r, i) for i in range(4)]
    w_ = min(fs, key=lambda q: q[0].n[0]); s_ = max(fs, key=lambda q: q[0].n[1]); f = Fr(w_[2], w_[0].t, w_[0].n); L = w_[1]; f.box(D, -.1, L + .1, yt - 1.0, yt - .05, .0, .1, PL("#d94a62"), skip="b"); W.sign(f, L / 2, yt - .52, .11, L * .86, .56, "중국·대만식 전통과자 전문점", ("#d94a62", "#f6ecd0"), bare=True); f.box(D, L * .26, L * .8, y0 + 3.7, y0 + 5.7, .0, .1, PL("#2b2a2e"), skip="b"); f.box(D, L * .24, L * .82, y0 + 3.62, y0 + 3.7, .0, .12, PL("#d8d4c8"), skip="b"); wtext(D, f, L * .53, y0 + 5.0, .105, 2.2, .3, "수제 과자 전문점", "#e9b84a"); [W.disc(D, f, L * (.33 + .1 * j), y0 + 4.2, .105, .2, PL(("#c98a4a", "#d9a86a", "#b8743a")[j % 3]), 12) for j in range(5)]; [pane(h, f, a, a + .8, y0 + 3.9, y0 + 5.4, 1, "#6f8a90", "white", .04, "#d9d5cc") for a in (L * .1, L * .86)]
    f.box(D, .1, L - .1, y0 + 2.55, y0 + 3.5, .0, .16, PL("#d8264e"), skip="b"); W.sign(f, L * .5, y0 + 3.03, .17, L * .8, .66, "中國製菓譚 중국제과담", ("#d8264e", "#f6f2ea"), bare=True); awn(D, f, .1, L - .1, y0 + 2.5, 1.5, .55, ("#e59aa4", "#e08f9a")); shopglass(h, f, .4, L - .4, y0 + .15, 2.1, 5, 6, "brown"); [f.box(D, u, u + .22, y0, y0 + 2.5, .0, .1, PL("#a81e34"), skip="b") for u in (.05, L * .36, L * .68, L - .27)]; glow(h, f, L / 2, y0 + 2)
    f = Fr(s_[2], s_[0].t, s_[0].n); L = s_[1]; f.box(D, .1, L - .1, yt - 2.6, yt - .5, .0, .08, PL("#2b2a2e"), skip="b"); f.box(D, .1, L - .1, yt - .5, yt, .0, .1, PL("#c8223c"), skip="b"); W.sign(f, L / 2, yt - .26, .11, L * .8, .34, "중국·대만식 전통과자 전문점", ("#c8223c", "#f6ecd0"), bare=True); [W.disc(D, f, .7 + .8 * j, yt - 1.7, .085, .24, PL(("#c98a4a", "#d9a86a", "#b8743a")[j % 3]), 12) for j in range(int((L - 1) / .8))]
    B = [(153.9, -44.4), (156.3, -34.2), (161.2, -34.2), (157.9, -45.4)]; a0 = L1 + .48; yt = a0 + 4.6; wallp(h, B, 21.0, yt, M("#e2e2de", "stucco"), "#a8503c"); f = LR((156.3, -34.2), S_); f = f if f.uv(1, 0)[0] > 156 else LR((161.2, -34.2), S_); L = 4.9; f.box(D, .0, L, a0 + 2.75, a0 + 3.75, .0, .14, PL("#d8264e"), skip="b"); W.sign(f, L / 2, a0 + 3.25, .15, L * .84, .62, "中國製菓譚", ("#d8264e", "#f6f2ea"), bare=True); f.box(D, .0, L, a0 + 3.75, yt + .1, .0, .12, PL("#25262b"), skip="b"); shopglass(h, f, 1.0, L - .5, a0 + .1, 2.4, 3, 4, "black"); f.box(D, .15, .75, a0 + .3, a0 + 2.5, .0, .07, PL("#e6d64a"), skip="b"); [f.box(G, .3, 3.4, a0 - .3, a0 + .16 * (2 - j), .3 * j, .3 * (j + 1), M("#7a4a36", "hwood"), skip="b") for j in range(2)]; glow(h, f, 2.4, a0 + 2)
    # 흰 낮은 집
    C = [(161.2, -34.2), (160.6, -42.5), (163.6, -43.5), (164.2, -34.4)]; yt = a0 + 3.9; wallp(h, C, 22, yt, M("#e9eae8", "stucco"), "#b9b6ae"); f = LR((161.2, -34.2), S_); f = f if f.uv(1, 0)[0] > 161 else LR((164.2, -34.4), S_); pane(h, f, .5, 1.1, a0 + 1.7, a0 + 2.6, 1, "#5f6f76", "white", .03, "#d8dad8"); pane(h, f, 1.8, 2.5, a0 + 2.3, a0 + 3.2, 1, "#5f6f76", "white", .03, "#d8dad8"); f.box(D, 1.5, 2.8, a0 + 3.35, a0 + 3.5, .0, .5, PL("#e9eae8"), skip="b"); f.box(D, .2, 1.6, a0 + 2.9, a0 + 3.1, .0, .7, PL("#f0f0ee"), skip="b")
    # 만사성: 붉은 벽돌 1층, 기와 처마, 붉은 차양, 크림빛 간판
    E_ = [(164.2, -34.4), (163.6, -43.5), (167.6, -44.6), (170.2, -38.0), (171.4, -34.6)]; y2 = L2; yt = y2 + 3.4; wallp(h, E_, 23, yt, M("#9a5240", "brick"), None); f = LR((164.2, -34.4), S_); f = f if f.uv(1, 0)[0] > 164 else LR((171.4, -34.6), S_); L = 7.2; pent(h, f, -.3, L + .4, yt - .5, 1.9, .9, "#a8342e", under="#5a2a22", ends="#c0453c"); [slope(h, f, a, ya, b, yb, -9.4, .2, M("#6a5648", "tiles"), .12, "#5a4636") for a, ya, b, yb in ((-.3, yt + .3, L / 2, yt + 1.7), (L + .3, yt + .3, L / 2, yt + 1.7))]; gable(h, f, [(-.1, yt), (L + .1, yt), (L / 2, yt + 1.6)], M("#d9d4c6", "stucco"), .02); f.box(D, .3, L - .3, yt + .35, yt + 1.35, .1, .22, PL("#e8d3a8"), skip=""); W.sign(f, L / 2, yt + .85, .23, L * .72, .66, "정통 중화요리 만사성", ("#e8d3a8", "#23386f"), bare=True)
    F.quad(f.uv(.5, .04), f.uv(3.4, .04), y2 + .8, y2 + 2.5, M("#4f463e", "plain"), "glass", n=4, ch=1.7, seed=4, sash="brown"); F.quad(f.uv(3.9, .04), f.uv(5.2, .04), y2 + .1, y2 + 2.4, M("#3a2c26", "plain"), "glass", n=2, ch=2.3, seed=5, sash="brown"); F.quad(f.uv(5.6, .04), f.uv(6.9, .04), y2 + .8, y2 + 2.5, M("#4f463e", "plain"), "glass", n=2, ch=1.7, seed=6, sash="brown"); f.box(D, .2, L - .2, y2 + .02, y2 + .7, .0, .06, PL("#8f4a7a"), skip="b"); glow(h, f, 4.4, y2 + 2); lanterns(h, f, (1.2, 2.6, 6.2), yt - .75, 1.4)
    # 그 옆 흰 지붕 붉은 벽돌집, 언덕 쪽 초록 집
    K_ = [(172.2, -34.6), (171.6, -41.7), (172.8, -43.2), (176.0, -43.7), (178.2, -36.2), (178.2, -34.8)]; wallp(h, K_, 24, L3 + 3.6, M("#b06a54", "brick"), "#e6e8e8"); f = LR((172.2, -34.6), S_); f = f if f.uv(1, 0)[0] > 172 else LR((178.2, -34.8), S_); [pane(h, f, u, u + 1.0, L3 + 1.2, L3 + 2.3, 2, "#5f7076", "white", .03, "#e6e4dc") for u in (.8, 2.7, 4.5)]
    H_ = [(188.0, -35.6), (187.3, -39.4), (197.1, -43.4), (198.5, -40.2), (205.4, -40.2), (205.5, -38.0), (201.3, -37.9), (201.4, -35.8)]; y5 = L5; yt = y5 + 6.2; wallp(h, H_, 27, yt, M("#dedcd2", "stucco"), "#5fa07f"); f = LR((188.0, -35.6), S_); f = f if f.uv(1, 0)[0] > 188 else LR((201.4, -35.8), S_); L = 13.4; [fr.box(G, -l / 2, l / 2, yt, yt + .55, -.22, .02, M("#e6e6e2", "stucco"), skip="") for fr, l, _, _ in (face(ring_cw(Polygon(H_)), i) for i in range(8))]; [pane(h, f, u, u + 1.5, y5 + 3.7, y5 + 5.0, 2, "#4f6a74", "white", .04, "#e9e9e4") for u in (1.0, 3.6, 6.4, 9.0, 11.4)]
    slope(h, f, 4.7, y5 + 3.0, 13.9, y5 + 3.0, .0, 2.4, M("#3f8f74", "rib"), .08, "#6fae98"); [cone_(D, *f.uv(u, 2.3), y5, .04, .04, 3.0, PL("#7d8a86"), n=7) for u in (4.9, 7.9, 10.9, 13.7)]; F.quad(f.uv(6.0, .04), f.uv(13.0, .04), y5 + .15, y5 + 2.5, M("#4a5a58", "plain"), "shop", n=6, ch=2.3, seed=6, sash="white"); glow(h, f, 9.5, y5 + 2); [pane(h, f, u, u + 1.1, L4 + 1.0, L4 + 2.1, 2, "#4f6a74", "white", .04, "#e9e9e4") for u in (.8, 2.6)]
    Q_ = [(201.6, -36.0), (201.6, -37.8), (211.4, -37.8), (211.4, -36.0)]; wallp(h, Q_, 31, L5 + 3.0, M("#e4e2da", "stucco"), "#b9ae98"); f = LR((201.6, -36.0), S_); f = f if f.uv(1, 0)[0] > 201 else LR((211.4, -36.0), S_); f.box(D, 1.0, 8.8, L5 + 1.05, L5 + 2.6, .0, .05, PL("#a9d0d8"), skip="b"); [f.box(D, a, b, L5 + 1.05, y, .05, .055, PL(c), skip="b") for a, b, y, c in ((1.0, 3.6, L5 + 1.5, "#7fae62"), (3.6, 6.4, L5 + 1.35, "#6fa05a"), (6.4, 8.8, L5 + 1.6, "#88b86c"))]; [W.disc(D, f, u, L5 + 2.0, .056, .26, PL(c), 12) for u, c in ((2.2, "#e58aa0"), (4.8, "#f0d66a"), (7.4, "#e8a06a"))]
    # 뒤편 돌집(4층): 잿빛 전돌, 층마다 기와 처마, 아래 보랏빛 차양
    R_ = [(150.5, -44.2), (148.2, -52.4), (157.3, -55.5), (159.0, -54.5), (160.9, -47.7), (158.3, -46.5)]; y0 = 21.75; yt = y0 + 12.4; wallp(h, R_, 20.6, yt, M("#a39a8c", "brick"), "#8a8f86"); f = LR((148.2, -52.4), np.array([-.963, .27])); L = 8.5; f = f if np.hypot(*(np.array(f.uv(L, 0)) - (148.2, -52.4))) < .8 or np.hypot(*(np.array(f.uv(0, 0)) - (148.2, -52.4))) < .8 else f; o = 0.
    for j in range(3): y = y0 + 3.6 + 2.95 * j; pane(h, f, .5, 5.2, y + .7, y + 2.0, 4, "#6f9aa8", "black", .05, "#b8465a" if j < 2 else "#e6e4dc"); pent(h, f, .1, 5.7, y + 2.3, .75, .4, "#33363a", under="#4a2a26")
    f.box(D, .3, 5.4, y0 + 2.75, y0 + 3.35, .0, .2, PL("#7a56a8"), skip="b"); W.sign(f, 2.4, y0 + 3.05, .21, 1.5, .42, "편의점", ("#7a56a8", "#f4f4f0"), bare=True); awn(D, f, .2, 6.0, y0 + 2.65, 1.5, .45, ("#6a4a98", "#7a56a8")); shopglass(h, f, .5, 5.6, y0 + .15, 2.2, 4, 5, "black"); f.box(D, 6.0, 8.2, y0 + 2.6, y0 + 3.3, .0, .14, PL("#eceeee"), skip="b"); W.sign(f, 7.1, y0 + 2.95, .15, 1.9, .36, "Photo signal", ("#eceeee", "#26282c"), bare=True); f.box(D, 6.3, 6.6, y0 + 6.4, y0 + 10.4, .0, .5, PL("#2f7fae"), skip=""); W.sign(f, 7.2, yt - 1.2, .05, 1.7, .9, "포토시그널", ("#e8e8ee", "#4a4f66"), bare=False); [pane(h, f, 7.0, 7.7, y0 + 4.4 + 2.9 * j, y0 + 5.3 + 2.9 * j, 1, "#7a5a66", "black", .04, "#b8465a") for j in range(2)]
def south(h):
    """연경 뒤로 이어진 흰 이층 건물: 흰·자줏빛 둥근 기둥, 검은 기와 차양, 자줏빛 기와 테, 동쪽 끝 둥근 유리 계단탑"""
    G, D, W, F = h.W.G, h.W.D, h.W, h.W.F; P = [(175.0, -21.4), (175.3, -9.4), (202.6, -9.6), (211.4, -17.6), (212.6, -18.9), (212.8, -22.2)]; yt = L5 + 6.2; wh = M(WHT, "stucco"); wallp(h, P, 23, yt, wh, "#c9d0d4"); f = LR((212.8, -22.2), np.array([-.021, -1.])); L = 37.8; X0 = np.array(f.uv(0, 0)); fl = X0[0] > 190; X = (lambda x: 212.8 - x) if fl else (lambda x: x - 175.0); sp = lambda a, b: tuple(sorted((X(a), X(b))))
    for x in (175.6, 180.6, 185.4, 190.2, 194.4, 199.0, 203.6, 208.2, 212.2):
        base = L2 if x < 175.8 else L3 if x < 184.8 else L4 if x < 193.6 else L5; p = f.uv(X(x), .12); cone_(G, *p, base - .4, .24, .24, 3.3, wh, n=10); cone_(G, *p, base + 2.9, .24, .24, max(.4, yt - base - 3.5), M("#8f5a62", "stucco"), n=10); cone_(D, *p, yt - .6, .3, .34, .3, PL("#e6e0c8"), n=10)
    for x0, x1, b in ((176.2, 180.2, L3), (181.0, 184.4, L3), (185.8, 189.8, L4), (190.6, 193.2, L4), (194.8, 198.6, L5), (199.4, 203.2, L5), (204.0, 207.8, L5), (208.6, 211.8, L5)):
        u, v = sp(x0, x1); m = (u + v) / 2; door = x0 in (194.8, 208.6)
        if door: f.box(D, m - .85, m + .85, b + .02, b + 2.3, .0, .06, PL("#26282b"), skip="b"); [f.box(D, a, a + .05, b + .1, b + 2.2, .06, .1, PL("#8f9599"), skip="b") for a in (m - .06, m + .06)]; [slope(h, f, a, ya, c, yc, .0, 1.2, M("#5f666c", "tiles"), .1, "#e6e6e2") for a, ya, c, yc in ((m - 1.3, b + 2.5, m, b + 3.2), (m + 1.3, b + 2.5, m, b + 3.2))]
        else: pane(h, f, u + .5, v - .5, b + .9, b + 2.1, 3, "#4f6068", "white", .05, "#d9dbd8"); pent(h, f, u + .2, v - .2, b + 2.35, .7, .4, "#33373b", under="#d9dbd8", ends="#5a6066")
        [pane(h, f, m - .55, m + .55, y, y + 1.25, 2, "#5f7078", "white", .05, "#e9e9e4") for y in np.arange(b + 3.5, yt - 1.4, 2.6)]
    f.box(G, -.2, L + .2, yt - .15, yt + .45, -.4, .35, M("#7f3f4a", "tiles"), skip=""); f.box(D, -.1, L + .1, yt - .35, yt - .15, .0, .2, PL("#e6d9a8"), skip="b")
    for a, b in ((190.0, 193.8), (205.2, 212.6)): u, v = sp(a, b); [slope(h, f, u - .2, yt + .4, (u + v) / 2, yt + 1.5, -3.6, .5, M("#a8453c", "tiles"), .12, "#e6d9a8"), slope(h, f, v + .2, yt + .4, (u + v) / 2, yt + 1.5, -3.6, .5, M("#a8453c", "tiles"), .12, "#e6d9a8")]; gable(h, f, [(u, yt + .3), (v, yt + .3), ((u + v) / 2, yt + 1.4)], wh, .3)
    cx, cz = 213.2, -20.4; n = 14; A = np.linspace(-1.9, 1.9, n + 1); Q = [(cx + 1.5 * math.cos(a), cz + 1.5 * math.sin(a)) for a in A]; g = L5
    for a, b in zip(Q, Q[1:]):
        for y0, y1, m in ((g - 1, g + 1.2, wh), (g + 1.2, g + 3.3, PL("#4f7f86")), (g + 3.3, g + 3.45, PL("#c98a90")), (g + 3.45, g + 5.4, PL("#5a8a90")), (g + 5.4, g + 5.55, PL("#c98a90")), (g + 5.55, g + 7.6, PL("#4f7f86")), (g + 7.6, g + 8.3, wh)): q = [V(b[0], y0, b[1]), V(a[0], y0, a[1]), V(a[0], y1, a[1]), V(b[0], y1, b[1])]; G.quad(*(q if np.cross(q[1] - q[0], q[3] - q[0]) @ V(a[0] - cx, 0, a[1] - cz) > 0 else q[::-1]), m)
    cap(G, Point(cx, cz).buffer(1.7), g + 8.3, M("#b8962c", "stucco")); W.fences.append([cx, cz, 1.5, g - 2, g + 6]); wallp(h, [(209.6, -22.1), (209.6, -18.0), (213.2, -18.9), (213.2, -21.9)], L5 - 1, g + 8.3, wh, "#c9a93c")
def flowerbox(h, x, z, a, w=1.5):
    """붉은 네모 화분: 금빛 구름무늬, 벌어진 발, 꽃"""
    G, D = h.W.G, h.W.D; g = h.gy(x, z); f = Fr((x, z), np.array([math.cos(a), math.sin(a)])); rd, gd = PL("#b8231f"), PL("#d9a93a"); f.box(G, -w / 2, w / 2, g + .12, g + .58, -.26, .26, rd, skip=""); f.box(D, -w / 2 - .05, w / 2 + .05, g + .58, g + .66, -.31, .31, rd, skip=""); [f.box(D, s * (w / 2 - .1) - .1, s * (w / 2 - .1) + .1, g, g + .14, v - .06, v + .06, rd, skip="") for s in (-1, 1) for v in (-.2, .2)]
    for s in (1, -1): k = Fr(f.o, f.t * s, f.n * s); [h.W.disc(D, k, u, g + .35, .265, r, gd, 10) for u, r in ((-.42, .1), (0, .14), (.42, .1))]; k.box(D, -w / 2 + .06, w / 2 - .06, g + .5, g + .53, .26, .27, gd, skip="b")
    rg = np.random.default_rng(int(x * 7)); fc = ("#e8c23a", "#e6e2ea", "#d8507a", "#c98fd0")[int(x) % 4]; [bush_mark(D, *(lambda p: (p[0], g + .7, p[1]))(f.uv(u, 0)), .24, "bed", .8) for u in np.linspace(-w / 2 + .2, w / 2 - .2, 5)]; [sphere(D, *(lambda p: (p[0], g + rg.uniform(.82, .95), p[1]))(f.uv(rg.uniform(-w / 2 + .1, w / 2 - .1), rg.uniform(-.2, .2))), .045, PL(fc), seg=5, rings=3) for _ in range(12)]
    h.W.fences.append([*(round(float(v), 2) for v in (*f.uv(-w / 2, 0), *f.uv(w / 2, 0))), round(g - .4, 2), round(g + 1.2, 2)])
def lion(h, x, z, a):
    """돌사자: 네모 받침 위에 앉은 뭉뚱그린 사자"""
    G, D = h.W.G, h.W.D; g = h.gy(x, z); c = M("#b9b2a3", "stone"); f = Fr((x, z), np.array([math.cos(a), math.sin(a)])); f.box(G, -.36, .36, g - .1, g + .55, -.3, .3, c, skip=""); f.box(G, -.4, .4, g + .55, g + .64, -.34, .34, c, skip=""); q = lambda u, v: f.uv(u, v); c2 = M("#9f9888", "stone"); dk = PL("#2f2d2a"); cone_(G, *q(-.12, 0), g + .64, .29, .17, .7, c, n=9); [cone_(D, *q(.2, s * .15), g + .64, .085, .075, .6, c, n=7) for s in (-1, 1)]; [sphere(D, *(lambda p: (p[0], g + .7, p[1]))(q(.27, s * .15)), .1, c, seg=7, rings=4) for s in (-1, 1)]; [sphere(D, *(lambda p: (p[0], g + .76, p[1]))(q(-.16, s * .24)), .16, c, seg=8, rings=5) for s in (-1, 1)]
    P = lambda u, y, v: (lambda p: (p[0], y, p[1]))(q(u, v)); [sphere(D, *P(.02 - .06 * (r > .2), g + 1.42 + r * math.sin(t), r * math.cos(t)), .085, c2, seg=6, rings=4) for r, m in ((.27, 11), (.16, 7)) for t in np.arange(m) * 2 * math.pi / m]; sphere(G, *P(.1, g + 1.42, 0), .22, c, seg=10, rings=7); f.box(D, .24, .42, g + 1.26, g + 1.42, -.11, .11, c, skip=""); f.box(D, .25, .425, g + 1.3, g + 1.335, -.095, .095, dk, skip=""); sphere(D, *P(.42, g + 1.42, 0), .045, dk, seg=6, rings=4); [sphere(D, *P(.27, g + 1.5, s * .09), .035, dk, seg=6, rings=4) for s in (-1, 1)]; [sphere(D, *P(.05, g + 1.62, s * .15), .06, c, seg=6, rings=4) for s in (-1, 1)]; h.W.fences.append([round(x, 2), round(z, 2), .42, round(g - .4, 2), round(g + 1.7, 2)])
def props(h):
    """돌사자 한 쌍, 붉은 용기둥 등, 검은 안내석, 붉은 화분들, 흰 돌 용기둥 둘, 십이지신 돌조각 열둘, 입간판"""
    G, D, W = h.W.G, h.W.D, h.W; lion(h, 145.0, -22.0, math.pi); lion(h, 145.0, -32.7, math.pi); lamp(h, 145.9, -20.95, 0.) if False else None
    x, z = 145.2, -26.2; g = h.gy(x, z); f = Fr((x, z), np.array([.12, 1.]), np.array([-1., .12])); f.box(D, -.32, .32, g, g + 1.35, -.09, .09, PL("#33322f"), skip=""); wtext(D, f, .0, g + 1.15, .095, .44, .09, "황제의 계단", "#e6e3d8"); [f.box(D, -.24, .2 - .1 * (j % 2), g + .95 - .09 * j, g + .97 - .09 * j, .09, .094, PL("#a9a69c"), skip="b") for j in range(7)]; W.fences.append([x, z, .34, round(g - .4, 2), round(g + 1.5, 2)])
    for x, z, a in ((153.0, -30.9, 1.57), (153.0, -23.2, 1.57), (159.2, -29.2, 1.57), (159.2, -23.9, 1.57), (169.3, -29.6, 1.57), (169.3, -23.8, 1.57), (179.6, -29.9, 1.57), (179.6, -24.2, 1.57), (189.3, -30.0, 1.57), (189.3, -24.5, 1.57), (207.4, -22.9, 0), (211.6, -22.9, 0), (198.0, -22.6, 0)): flowerbox(h, x, z, a)
    for x, z in ((168.3, -30.0), (168.3, -23.2), (177.6, -30.6), (177.6, -23.2)): lamp(h, x, z, 1.5708)
    st = M("#d6d4cc", "stone")
    for z in (-30.7, -24.0):                                                    # 흰 돌 용기둥
        x = 186.9; g = L4; cone_(G, x, z, g - .1, .62, .56, .5, st, n=8); cone_(G, x, z, g + .4, .3, .27, 4.3, st, n=12); cone_(G, x, z, g + 4.7, .28, .5, .3, st, n=12); T = np.linspace(0, 1, 44); Q = [V(x + .36 * math.cos(t * 17), g + .7 + 3.7 * t, z + .36 * math.sin(t * 17)) for t in T]; [G.beam(a, b, .17, .15, st) for a, b in zip(Q, Q[1:])]; sphere(D, x + .42, g + 4.55, z, .2, st, seg=9, rings=6); [D.beam(V(x + .1, g + 5.0, z), V(x + s * .75, g + 5.3, z + s * .12), .16, .12, st) for s in (-1, 1)]; W.fences.append([x, z, .62, g - .4, g + 4])
    ms = M("#a9a69c", "stone")
    for k in range(12):                                                        # 십이지신: 한 줄로 선 돌조각(귀와 뿔만 다르게)
        x, z = 200.4 + 1.03 * k, -32.3; g = L5; G.cbox((x, g + .22, z), (.62, .5, .56), M("#b5b2a8", "stone")); cone_(G, x, z, g + .46, .24, .2, .5, ms, n=9); cone_(D, x, z, g + .96, .2, .15, .14, ms, n=9); sphere(G, x, g + 1.24, z, .17, ms, seg=10, rings=6); sphere(D, x, g + 1.2, z + .15, .09, ms, seg=7, rings=5); [D.beam(V(x + s * .2, g + .92, z + .02), V(x + s * .1, g + .72, z + .24), .09, .09, ms) for s in (-1, 1)]
        e = (.1, .16, .1, .34, .2, .02, .14, .2, .08, .16, .12, .12)[k]; [D.beam(V(x + s * .09, g + 1.36, z), V(x + s * (.12 + (.1 if k in (1, 4, 7) else 0)), g + 1.38 + e, z), .06, .05, ms) for s in (-1, 1)]
    fence_(h, (200.0, -32.3), (212.1, -32.3), L5 - .4, L5 + 1.4); h.hoop((184.6, -34.6), (187.2, -35.0), .8, "#c9cdcf", .07)
    hedge(h, [(214.2, -34.3), (218.4, -34.2)], .6, .7, .4, "shrub"); hedge(h, [(214.8, -22.6), (218.6, -22.4)], .7, .7, .42, "shrub")
    for (x, z), t_, bg, fg in (((147.8, -34.2), "수제 과자", "#e6d64a", "#b8262c"), ((147.4, -35.6), "월병", "#d8264e", "#f6f2ea")): stand(h, x, z, 3.0, t_, bg, fg, w=.7, hh=1.5)
    f = Fr((147.2, -39.6), np.array([.0, 1.]), np.array([-1., 0.])); g = h.gy(147.2, -39.6); f.box(G, -1.3, 1.3, g, g + 1.7, -.35, .35, PL("#7d8184"), skip=""); f.box(D, -.95, .95, g + .55, g + 1.5, .35, .37, PL("#e8a02c"), skip="b"); wtext(D, f, 0, g + 1.05, .375, 1.3, .3, "차이나타운 개항장", "#26282c"); W.fences.append([147.2, -40.9, 147.2, -38.3, round(g - .4, 2), round(g + 2, 2)])
