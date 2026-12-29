"""구역 J6: 자유공원로 서쪽 토막 — 광장 어귀 돌계단에서 횡단보도 앞 돌계단까지, 그 위 비탈과 벚꽃길. (2026-12-30)

자리: 찻길과 벚꽃길의 줄은 카카오 지도, 폭과 옹벽·울타리·계단은 카카오 거리사진(2025년 7월) 일곱 곳에서 쟀어요(카메라 높이 2.6 m 로 셈).
높이: 계단 단수(스물일곱 단), 옹벽 높이, 카카오 자전거 길의 고도를 맞대어 셈했어요.
어림한 것: 길 기울기, 벚꽃길 바닥재(동쪽 토막에서 위성사진으로 본 흰 블록을 그대로 이음), 쉼터 자리, 관리사무소 마당 북쪽 축대의 정확한 줄, 숲속 땅과 나무 하나하나의 자리.
비운 것: 울타리에 걸린 펼침막과 그림판의 글."""
from cnkit import *
from paeru_china9 import LR
from paeru_jayu1 import stringer, fence_, bench
from paeru_jayu2 import tw, sign30, lamp2s
from jayu_zones import Z6, NL6, BL6
ZONE = Z6
C = [(421.5, 8.0), (430, 10.2), (438, 13.0), (448.6, 17.4), (459.0, 22.0), (470, 26.9), (484, 33.1), (490, 35.6), (495.5, 37.4), (501.6, 38.6), (508, 38.9), (513.6, 38.4), (521, 37.3), (531, 35.5), (542, 33.6), (550, 32.3), (558.9, 30.9)]
YR = ([421.5, 426, 430, 434, 437.3, 448, 462, 480, 495, 510, 525, 541, 550, 558.9], [49.85, 49.75, 49.5, 49.1, 48.72, 47.95, 46.98, 45.8, 44.95, 44.1, 43.28, 42.4, 41.92, 41.45])      # 자유공원로 가운데 높이
L0 = curve(C, 2); T_ = np.gradient(np.array(L0), axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N_ = np.c_[T_[:, 1], -T_[:, 0]]      # N_: 북쪽
off = lambda d: [tuple(np.array(p) + n * d) for p, n in zip(L0, N_)]
yr = lambda x: float(np.interp(x, *YR)); bl = lambda x: float(np.interp(x, *BL6))
RW, WN, WS = 2.6, 2.25, 1.35
XW, XE0, XE1 = 437.3, 541.05, 545.1                                                                     # 남쪽 옹벽: 서쪽 돌계단에서 동쪽 돌계단 어귀까지, 그리고 그 동쪽
SA, SB = np.array([543.15, 37.45]), np.array([545.0, 45.85]); SW_ = 3.35; SD = (SB - SA) / np.hypot(*(SB - SA)); SN = np.array([-SD[1], SD[0]]); SN = SN if SN[0] > 0 else -SN      # 횡단보도 앞 돌계단(아래 → 위), SN: 동쪽
_w = lambda x, d: (x, float(np.interp(x, [p[0] for p in off(d)], [p[1] for p in off(d)]))); WA, WB = np.array(_w(437.4, -3.38)), np.array(_w(434.0, -3.38)); WW = 1.5                                            # 광장으로 오르는 돌계단
hw = lambda x: float(np.interp(x, [437.3, 448, 462, 480, 505, 518, 531, 538, 541, 545, 559], [.5, .65, .85, 1.05, 1.05, 1.35, 2.05, 2.7, 3.05, 3.2, 3.05]))      # 남쪽 옹벽 높이(보도에서)
BW = [(436.6, 20.6), (438.6, 22.6), (448.6, 27.9), (459.0, 32.4), (470, 37.2), (484, 43.3), (498.8, 49.7), (508.3, 50.2), (516, 49.6), (524, 48.35), (530.5, 47.25), (540.75, 46.2)]      # 벚꽃길 북쪽 블록 담
UW = [tuple(SB + SN * 1.8), tuple(SA + SD * 2.6 + SN * 1.8), (552.0, 39.3), (560.4, 38.3), (572.05, 37.4)]      # 관리사무소 마당 축대
CTL = [(x, z, yr(x)) for x, z in L0[::2]] + [(p[0], p[1], yr(c[0]) + .0) for p, c in list(zip(off(4.9), L0))[::2]] + [(p[0], p[1], yr(c[0])) for p, c in list(zip(off(-3.6), L0))[::2]] + [(p[0], p[1], yr(c[0]) - .5) for p, c in list(zip(off(6.4), L0))[2::2]] + [
    (446, 1.8, 46.9), (460, 7.2, 45.2), (475, 13.2, 44.0), (490, 19.2, 43.3), (502, 21.2, 42.9), (514, 20.7, 42.2), (530, 17.7, 41.2), (545, 14.2, 40.2), (559, 11.2, 38.6), (575, 8.2, 37.2), (588, 3.7, 35.4), (589, 11, 37.6), (582, 16.8, 39.4), (572, 19.8, 40.0), (563, 22.0, 40.7), (433, -1.0, 48.6), (427.6, 3.6, 49.6), (423.4, 15.0, 49.8), (424.6, 9.6, 49.8)]
GONE = []

def build():
    h = Hand("j6", ZONE, CTL, seed=1888, join="paeru_jayu6"); W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; Pg = lambda q: Polygon(q).buffer(0)
    cut = lambda L, a, b: [p for p in L if a <= p[0] <= b]; at = lambda L, x: (x, float(np.interp(x, [p[0] for p in L], [p[1] for p in L])))
    SO = off(-(RW + WS)); SWL = [at(SO, XW), *cut(SO, XW + .3, XE0 - .3), at(SO, XE0)]; SEL = [at(SO, XE1), *cut(SO, XE1 + .3, 558.6), (558.9, at(SO, 558.9)[1])]
    ec, wc = np.array(SEL[0]), np.array(SWL[-1])                                                            # 돌계단 양옆 옹벽 모서리
    WR = [tuple(wc), tuple(SA + SD * 3.2 - SN * 2.08), tuple(SB - SN * 2.08)]; ER = [tuple(ec), tuple(SA + SD * 2.6 + SN * 1.74)]
    # ── 단 ──
    ys = lambda x: yr(x) + .12
    WC = at(off(-4.17), 434.0); path = h.level(unary_union([Pg([*BW[:-1], (530.6, 47.4), (530.6, 57.1), *NL6[::-1], (438.52, 33.3), (434.4, 31.1), (428.3, 24.1), (422.8, 15.1), at(off(-RW), 422.0), *cut(off(-RW), 423, 433.8), at(off(-RW), 434.0), WC]), Pg([(530.3, 47.27), (540.75, 46.2), (541.6, 46.15), (541.7, 46.6), (530.3, 47.9)])]).buffer(.01).intersection(h.Z), [(x, z, float(np.interp(x, *BL6))) for x, z in [*BW[1:-1], *NL6]] + [(434.0, 15.4, 49.72), (431.5, 13.6, 49.66), (430, 12.9, 49.62), (428, 12.4, 49.74), (424, 11.8, 49.85), (430, 24, 49.82), (435, 30, 49.86), (434.0, 19.4, 49.8), (478, 45.4, 50.4), (500, 53, 49.95), (518, 53, 49.05)])
    ditch = Pg([tuple(wc), tuple(SB - SN * 2.08), tuple(SB - SN * SW_ / 2), tuple(SA - SN * SW_ / 2)]); h.level(ditch, lambda x, z: 41.95 + (47.27 - 42.45) * np.clip(((np.asarray(x, float) - SA[0]) * SD[0] + (np.asarray(z, float) - SA[1]) * SD[1]) / math.dist(SA, SB), 0, 1), fit=False)
    land = h.level(Pg([tuple(SB - SN * 4.0 - SD * .35), tuple(SB - SN * 1.75 - SD * .06), tuple(SB + SN * 1.75 - SD * .06), tuple(SB + SN * 2.3 - SD * .35), (547.4, 45.9), (545.4, 46.6), (540.4, 47.1)]).intersection(h.Z).difference(path), 47.27)
    top_ = [(p[0], p[1] + .3, ys(p[0]) + hw(p[0]) - .06) for p in SWL[::2] + [SWL[-1]]]; base = lambda x: bl(x) - float(np.interp(x, [437, 446, 456, 480, 531, 540], [.2, .3, .5, .85, .85, .9]))
    bank = h.level(Pg([*SWL, *WR[1:], *BW[::-1], WC, at(off(-4.17), 437.35)]).buffer(.01).difference(path).difference(land), [[*map(float, q)] for q in top_ + [(p[0], p[1] - .2, base(p[0])) for p in BW[1:]] + [(436.8, 20.2, 49.6), (434.6, 17.6, 49.75), (436.6, 18.4, 49.5), (542.2, 41.5, 45.9), (543.0, 45.6, 46.3)] + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .42 * (ys(a[0]) + hw(a[0])) + .58 * base(a[0])) for a, b in ((at(SO, x), at(BW, x - 2)) for x in range(450, 536, 9))]], fit=False)
    yard = h.level(Pg([*UW, (572, 39.6), (560.4, 39.6), (545.4, 46.0)]), [(546, 45.6, 47.15), (546.5, 40.4, 47.1), (560.4, 39.2, 47.0), (571.6, 38.6, 46.95), (553, 41.5, 47.1)])
    ebank = h.level(Pg([*SEL, (558.9, 35.6), (572.0, 36.0), *UW[::-1][:4], tuple(SA + SD * .4 + SN * 1.74)]).buffer(.01).difference(yard), [(p[0], p[1] + .3, ys(p[0]) + hw(p[0]) - .06) for p in SEL[::2] + [SEL[-1]]] + [(546.2, 39.0, 46.15), (552, 38.9, 45.85), (560.4, 38.0, 45.5), (558.9, 35.6, 44.75), (565, 35.9, 44.65), (572, 36.0, 44.6), (571.6, 37.2, 45.2)])
    # ── 바닥 ──
    stE = Pg([tuple(SA - SN * SW_ / 2), tuple(SA + SN * SW_ / 2), tuple(SB + SN * SW_ / 2), tuple(SB - SN * SW_ / 2)]); stW = LineString([WA, WB]).buffer(WW / 2, cap_style=2)
    road = vbuf([(x, z, RW, RW) for x, z in L0]).union(vbuf([(x, z, RW, RW) for x, z in L0[-2:]] + [(561, 30.55, RW, RW)])); north = vbuf([(x, z, RW + WN, 0) for x, z in L0]); south = vbuf([(x, z, 0, RW + WS) for x, z in L0 if x > XW - .8])
    face_ = unary_union([LineString(q).buffer(.2, cap_style=2, join_style=2) for q in (SWL, SEL)])
    h.add("road", road, col="#6f6e6c"); h.add("walk", north, col="#b2b1a8"); h.add("conc", stE.union(Pg([tuple(ec), tuple(SA + SN * SW_ / 2), tuple(SA + SD * 2.6 + SN * SW_ / 2), ER[1]])).difference(south), lift=-.05, walk=False); h.add("walk", south.difference(stW), col="#b7b3a8"); h.add("conc", stW, lift=-.35, walk=False)
    plz = path.intersection(Pg([(420, 5), (436, 14), (437.6, 21), (437.2, 34), (420, 34)])); h.add("stone", plz, on=path, col="#cdc6b8", lift=.02); wl = LineString(BW).buffer(.12, cap_style=2)
    h.add("wblock", path.difference(plz), on=path, col="#c5c6c2", mat="bpave", lift=.03)
    h.add("conc", ditch.difference(south), on=ditch, lift=0, walk=False, col="#77736a"); h.add("stone", land, on=land, col="#bdb9ae", lift=.02); h.add("soil", bank.difference(face_), on=bank, col="#5d5038"); h.add("soil", ebank.difference(face_), on=ebank, col="#5d5038"); h.add("lawn", yard, on=yard, col="#7c7a52", lift=.03)
    h.add("scrub", h.Z.difference(h.used).difference(unary_union([bank, ebank, yard, path])), col="#5f5a35")
    h.kerbed(("walk", "stone"), ("road",), gutter=.7); h.crossing(542.2, 33.6, 2.6)
    for x in np.arange(440, 558, 6.2): p, q = at(off(RW + .2), x), at(off(RW + WN - .2), x); h.paint([p, q], "#8f9089", .035, lift=.005, trim=False)
    for d in (3.2, 3.75, 4.3): h.paint([p for p in off(d) if p[0] > 436], "#8f9089", .03, lift=.005, trim=False)
    # ── 칠 ──
    YL, WH = "#dfb233", "#e9e7df"; [h.paint([p for p in off(s * 1.74) if p[0] > 424], YL, .14) for s in (1, -1)]
    dr = lambda x: (lambda k: T_[k])(min(range(len(L0)), key=lambda i: abs(L0[i][0] - x))); ang = lambda v: math.atan2(v[1], v[0])
    for x, w in ((542.3, 4.0), (435.3, 3.4)): n_ = np.array([dr(x)[1], -dr(x)[0]]); h.bars(at(L0, x), ang(n_), 5.0, w, 6, WH, .52)
    for x in (548.6, 452.2): h.bars(at(L0, x), ang(dr(x)), 2.4, 3.3, 5, "#e2b43c", .55, WH)
    n_ = lambda v: np.array([v[1], -v[0]]); h.paint([tuple(np.array(at(L0, 545.4)) + n_(dr(545)) * u) for u in (-1.7, 1.7)], WH, .3)
    c, t = np.array(at(L0, 456.0)), -dr(456); m = n_(t); h.paint(Pg([c + t * a + m * b for a, b in ((-1.9, -.09), (.6, -.09), (.6, -.42), (1.9, 0), (.6, .42), (.6, .09), (-1.9, .09))]), WH)      # 서쪽 화살표(일방통행)
    ftext(h, at(L0, 482.5), -dr(482), "30", 1.5, 2.4)
    h.bake()
    # ── 남쪽 옹벽: 동쪽은 엇결 견치석, 서쪽은 낮은 막돌. 콘크리트 갓 ──
    X = lambda L: (lambda q: LineString(L).interpolate(q).x); up = tuple(np.array(at(SO, 500)) + (0, 5)); i_ = min(range(len(SWL)), key=lambda i: abs(SWL[i][0] - 468))
    for L, mt, cl in ((SWL[:i_ + 1], "rubble", "#8d877a"), (SWL[i_:], "dia", "#9a968b"), (SEL, "dia", "#9a968b")): h.wall(L, lambda q, L=L: ys(X(L)(q)) + hw(X(L)(q)), cl, mat=mt, th=.42, side=tw(L, tuple(np.array(LineString(L).interpolate(.5, normalized=True).coords[0]) + (.0, 5))), capc="#a39d8e", caph=.13, step=.9)
    yw = lambda L, y0, y1: (lambda q: y0 + (y1 - y0) * min(1, q / LineString(L).length)); st_y0, st_y1 = h.gy(*(SA - SD * .5)), 47.27
    h.wall(WR, lambda q: max(ys(541) + hw(541) + .0, h.lv(bank)(*(np.array(LineString(WR).interpolate(q).coords[0]) - SN * .5)) + .16), "#9a968b", mat="dia", th=.4, side=tw(WR, (538, 42)), capc="#a39d8e", caph=.12, y0=lambda q: st_y0 - .5 + q * .42)
    # ── 돌계단 스물일곱 단과 나무 난간 ──
    n = 27; h.flight(SA, SB, SW_, st_y0, st_y1, n, "#8f8b81", "slab", .7); L = float(np.hypot(*(SB - SA))); yy = lambda q: st_y0 + (st_y1 - st_y0) * min(1, max(0, q) / L)
    for k in range(n): p = SA + SD * (L * k / n + .03); y = st_y0 + (st_y1 - st_y0) * (k + 1) / n + .012; D.beam(V(*(lambda v: (v[0], y, v[1]))(p - SN * SW_ / 2)), V(*(lambda v: (v[0], y, v[1]))(p + SN * SW_ / 2)), .07, .02, PL("#c9c5ba"))      # 흰 단코
    WD = M("#4a3a30", "hwood")
    for s in (-1, 1):
        a = SA + SN * s * (SW_ / 2 - .08); m = max(2, round(L / 1.75)); P = [a + SD * (L * k / m) for k in range(m + 1)]
        for k, p in enumerate(P): y = yy(L * k / m) + (st_y1 - st_y0) / n; G.beam(V(p[0], y - .3, p[1]), V(p[0], y + 1.02, p[1]), .15, .15, WD)
        for k in range(m):
            u, v = P[k], P[k + 1]; ya, yb = (yy(L * (k + e) / m) + (st_y1 - st_y0) / n for e in (0, 1)); [G.beam(V(u[0], ya + e, u[1]), V(v[0], yb + e, v[1]), .05, .15, WD) for e in (.42, .68, .93)]; D.beam(V(u[0], ya + .06, u[1]), V(v[0], yb + .06, v[1]), .06, .07, PL("#d8d6cf")); fence_(h, u, v, min(ya, yb) - .5, max(ya, yb) + 1.0)
    # ── 돌계단 동쪽 담과 관리사무소 마당 축대, 그 위 철망 울타리 ──
    e_ = [ER[0], ER[1], tuple(SB + SN * 1.74)]; q1 = math.dist(e_[0], e_[1]); h.wall(e_, lambda q: float(np.interp(q, [0, q1 - .05, q1 + .05, 20], [ys(545) + hw(545), ys(545) + hw(545) + .1, 47.3, 47.36])), "#8a8478", mat="rubble", th=.4, side=tw(e_, (552, 41)), capc="#a39d8e", caph=.1, y0=lambda q: st_y0 - .5 + q * .42)
    U2 = UW[1:]; h.wall(U2, lambda q: 47.3, "#8a8478", mat="rubble", th=.4, side=tw(U2, (556, 45)), capc="#a39d8e", caph=.1, y0=lambda q: h.lv(ebank)(*(np.array(LineString(U2).interpolate(q).coords[0]) - (0, .4))) - .5)
    for Q_ in (e_[1:], U2): h.rail([tuple(p) for p in Q_], 1.25, "#7f8a86", 2.0, 2, .035, y=lambda q: 47.4, pick=.22)
    # ── 광장으로 오르는 돌계단 ──
    wd = (WB - WA) / np.hypot(*(WB - WA)); wy0, wy1 = h.gy(*(WA - wd * .4)), h.gy(*(WB + wd * .4)); h.flight(WA, WB, WW, wy0, wy1, 7, "#cbc6ba", "slab", .5)
    WS2 = [at(off(-4.14), 437.4), at(off(-4.14), 434.0)]; h.wall(WS2, lambda q: float(np.interp(q, [0, 3.6], [ys(437.4) + .5, 49.9])), "#8d877a", mat="rubble", th=.3, side=tw(WS2, (437, 21)), capc="#a39d8e", caph=.1, y0=48.2)
    KE = off(-(RW + .02)); h.wall([at(KE, x) for x in (430.4, 431.6, 432.8, 434.15)], lambda q: h.gy(*(np.array(at(KE, 430.4 + q * .92)) + (-.1, .5))) + .02, "#bdb7aa", mat="stone", th=.2, side=tw([at(KE, 430.4), at(KE, 434.15)], (431, 18)), y0=lambda q: yr(430.4 + q * .92) - .5)
    G.cbox((436.5, 50.25, 21.5), (.12, .9, .5), M("#7a4a30", "hwood")); concpole_(h, 435.9, 19.0)
    # ── 벚꽃길 북쪽 블록 담: 살구빛 돌결 블록 위에 붉은 밤색 판 ──
    LB = LineString(BW[1:]); sd = tw(LB, (480, 47)); yb = lambda q: bl(LB.interpolate(q).x); h.wall(list(LB.coords), lambda q: yb(q) + .56, "#b7ab8a", mat="ashlar", th=.3, side=sd, y0=lambda q: base(LB.interpolate(q).x) - .5, step=1.6)
    h.wall([tuple(np.array(LB.interpolate(q).coords[0])) for q in np.arange(.05, LB.length, 1.6)], lambda q: yb(q + .05) + 1.26, M("#4c2a21", "hwood"), mat="hwood", th=.09, side=sd, y0=lambda q: yb(q + .05) + .55, step=1.6)
    for q in np.arange(1.0, LB.length, 4.6): p, p2 = (np.array(LB.interpolate(q + e).coords[0]) for e in (0, .2)); t = (p2 - p) / .2; nn = np.array([t[1], -t[0]]); nn = nn if nn[1] < 0 else -nn; p = p + nn * .07; y = yb(q); G.beam(V(p[0], y - .1, p[1]), V(p[0], y + 1.29, p[1]), .11, .06, PL("#b4b6b2"))
    # 쉼터: 짙은 쇠기둥 여섯과 나무 살 지붕, 아래 긴 의자
    q0 = LB.project(Point(479.4, 41.3)); t = np.array(LB.interpolate(q0 + 1).coords[0]) - np.array(LB.interpolate(q0 - 1).coords[0]); t /= np.hypot(*t); s_ = np.array([-t[1], t[0]]); s_ = s_ if s_[1] > 0 else -s_; o = np.array(LB.interpolate(q0).coords[0]); y = bl(479.4) + .03; K_ = PL("#2c2e2f"); A = lambda u, v, e: V(*(lambda p: (p[0], y + e, p[1]))(o + t * u + s_ * v))
    for u in (-2.8, 0, 2.8):
        for v in (-.16, 2.25): G.beam(A(u, v, -1.5 if v < 0 else -.1), A(u, v, 2.42), .11, .11, K_); v > 0 and W.fences.append([round(float((o + t * u + s_ * v)[0]), 2), round(float((o + t * u + s_ * v)[1]), 2), .12, round(y - 1, 2), round(y + 2, 2)])
    for v in (-.3, 2.4): G.beam(A(-3.0, v, 2.46), A(3.0, v, 2.46), .09, .13, K_)
    for u in np.arange(-2.95, 3.0, .295): G.beam(A(u, -.45, 2.56), A(u, 2.55, 2.56), .1, .07, M("#b0643a", "hwood"))
    for u in (-1.5, 1.5): [G.beam(A(u - 1.1, v, .44), A(u + 1.1, v, .44), .1, .045, M("#8a5a3c", "hwood")) for v in (.45, .57, .69)]; [G.beam(A(u + e, .57, -.02), A(u + e, .57, .42), .3, .06, K_) for e in (-.85, .85)]; fence_(h, *(tuple(map(float, o + t * (u + e) + s_ * .57)) for e in (-1.1, 1.1)), y - .3, y + .5)
    # ── 북쪽 울타리, 양쪽 고리 울 ──
    h.pfence([at(off(RW + WN + .02), 431.0), *cut(off(RW + WN + .02), 431.4, 558.7), at(off(RW + WN + .02), 558.9)])
    for d in (RW + .13, -(RW + .08)):
        O = off(d); n0 = len(W.fences); [h.chain([at(O, a), *cut(O, a + .3, b - .3), at(O, b)]) for a, b in ((441.5 if d > 0 else 439.4, 539.6), (545.4, 558.7))]
        if d < 0:                                                                 # 남쪽 보도는 1.3 m 안팎으로 좁아요: 부딪히는 줄을 측구 쪽으로 한 뼘 물려 사람이 지나게
            for f in W.fences[n0:]: f[0], f[1], f[2], f[3] = (round(float(v), 2) for v in (*(np.array(f[:2]) + n_(dr(f[0])) * .32), *(np.array(f[2:4]) + n_(dr(f[2])) * .32)))
    # ── 비탈의 나무와 떨기나무 ──
    q = np.random.default_rng(61); ok = lambda g: g.buffer(-.45)
    for g, sd_, dn in ((bank, 5, .8), (ebank, 6, .85)):
        for x, z in h.scatter(ok(g), dn, sd_, .3):
            if x < 562 and not (505 < x < 520 and q.uniform() < .55) and q.uniform() < .82: bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.38, .74), "shrub", .72)
    LBk = LineString([at(SO, x) for x in np.arange(442, 541, 1.0)])
    for k, x in enumerate(np.arange(443, 539.5, 4.3)):
        a, b = np.array(at(SO, x)), np.array(at(BW, x - 1.5)); f = q.uniform(.38, .72); p = a + (b - a) * f; abs(p[0] - 479.5) > 2.2 and h.tree(float(p[0]), float(p[1]), q.uniform(7.0, 9.4), "cherry")
    for x, z, H, k in ((547.6, 38.0, 9.5, "zelkova"), (553.2, 37.4, 8.4, "zelkova"), (557.6, 37.0, 8.0, "cherry"), (563.6, 36.9, 8.2, "zelkova"), (538.4, 42.6, 10.2, "zelkova"), (536.4, 43.6, 9.4, "zelkova")): h.tree(x, z, H, k)
    # ── 숲: 울타리 뒤 줄나무와 비탈 숲 ──
    fo = Pg([*[p for p in off(RW + WN + 1.3) if p[0] > 434], (560, 25.0), (589.0, 10.2), *ZONE[5:17]]).intersection(h.Z).buffer(-.6)
    for x, z in h.scatter(fo, 4.3, 62, .5): k = q.uniform(); h.tree(x, z, q.uniform(8.0, 12.0), "zelkova" if k < .58 else "cherry" if k < .82 else "pine")
    for x, z in h.scatter(fo, 2.6, 63, .3): q.uniform() < .55 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.35, .75), "shrub", .75)
    # ── 등과 표지 ──
    for x, z in ((486.2, 39.8), (521.0, 43.0), (456.4, 27.2)): lampw(h, x, z)
    lampk(h, 547.0, at(off(RW + WN + .5), 547.0)[1]); lampk(h, 507.0, at(off(RW + WN + .5), 507.0)[1])
    p = at(SO, 526.6); g = h.gy(p[0], p[1] + .9); cone_(D, p[0], p[1] + .9, g - .1, .045, .045, 2.7, PL("#3c4043"), n=8); sign30(h, p[0], p[1] + .9, (.9, -.42), g + 2.35)
    for x in (470.5, 494.0, 512.5, 534.0): p = np.array(at(SO, x)) + (0, 2.4); g = h.gy(*p); cone_(D, p[0], p[1], g - .05, .07, .07, .55, PL("#202325"), n=8); cone_(D, p[0], p[1], g + .5, .12, .1, .16, PL("#d9d6c8"), n=8); cone_(D, p[0], p[1], g + .66, .16, .05, .07, PL("#202325"), n=8)      # 낮은 잔디등
    h.W.lines += [[round(a[0], 2), round(a[1], 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)] for a, b in ((at(off(3.7), 443), at(off(3.7), 482)), (at(off(3.7), 514), at(off(3.7), 556)), ((446, 30.6), (492, 50.6)))]
    return h

def lampw(h, x, z, H=5.4):
    """비탈의 흰 공원등: 무늬 받침, 파란 띠, 가는 기둥, 옆으로 단 네모 등"""
    D, G = h.W.D, h.W.G; g = h.gy(x, z); c = PL("#d6d8d6"); G.cbox((x, g + .06, z), (.5, .3, .5), M("#a8a498", "stone")); cone_(D, x, z, g + .18, .16, .1, .34, c, n=10); cone_(D, x, z, g + .5, .1, .1, .5, c, n=10); cone_(D, x, z, g + 1.0, .108, .108, .14, PL("#2d4a86"), n=10); cone_(D, x, z, g + 1.14, .075, .055, H - 1.14, c, n=8)
    D.beam(V(x, g + H - .5, z), V(x, g + H - .5, z - .5), .04, .04, c); G.cbox((x, g + H - .5, z - .62), (.42, .12, .3), PL("#3a3d40")); h.W.fences.append([round(x, 2), round(z, 2), .16, round(g - 1, 2), round(g + 2, 2)])
def lampk(h, x, z, H=4.1):
    """울타리 곁의 검은 공원등: 초롱 모양 등 둘"""
    D, G = h.W.D, h.W.G; g = h.gy(x, z); c = PL("#1f2224"); cone_(D, x, z, g - .1, .12, .1, .5, c, n=8); cone_(D, x, z, g + .4, .07, .06, H - .4, c, n=8)
    for e in (-.24, .24): D.beam(V(x, g + H - .1, z), V(x + e, g + H - .1, z), .04, .04, c); cone_(G, x + e, z, g + H - .5, .1, .16, .34, PL("#d8d3bd"), n=8); cone_(D, x + e, z, g + H - .16, .2, .06, .16, c, n=8)
def concpole_(h, x, z, H=4.6):
    """계단 곁의 가는 쇠기둥"""
    g = h.gy(x, z); cone_(h.W.D, x, z, g - .1, .06, .045, H, PL("#5a5d5c"), n=8)
