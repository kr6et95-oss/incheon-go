"""우각로 서쪽 굽이: 책방거리 끝에서 인천문화양조장·마쉬·동성한의원·DAL:Chef 앞을 지나 공사터의 붉은 임시길, 간판집 앞까지 140 m. (2026-12-30)

자리: 카카오 거리사진 열세 곳(모두 2026년 8월)과 위성사진. 건물 자료와 0.5 m 안에서 맞아요(마쉬와 동성한의원은 사진 두 곳을 이어 잰 자리).
높이: 길은 거의 판판해요(1.7 → 2.1 → 1.9).
어림한 것: 집들의 뒤와 옥상, 굴다리와 계단의 높이, 가림막 뒤 공사터, 카페 정원의 나무, 세워 둔 차와 고깔.
비운 것: 전화번호, 현수막 글, 또렷이 읽히지 않는 간판, 회사·기관 무늬. 양조장 앞 깡통 로봇과 철문 그림은 닮지 않게 간단히."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc, arrow
import baedari_s3_geo as G3
from baedari_s3_geo import WK, EK, YN, YS, HN, HS, BF, BE, BS, ST
ZONE = G3.Z6(); OVER = []; GONE = []
RX = [1652, 1660, 1665.4, 1669.8, 1673.5, 1675.9, 1679.9, 1684.4, 1690.4, 1697.2, 1704.8, 1712.4, 1721.6, 1738.4, 1748]; RYV = [1.73, 1.73, 1.77, 1.83, 1.91, 1.98, 2.04, 2.11, 2.14, 2.13, 2.08, 2.02, 1.95, 1.93, 1.9]
RY = lambda x: float(np.interp(x, RX, RYV)); _w, _e = LineString([*WK, *YS[3:]]), LineString([*EK, *YN[1:]])
def cen(z=None, t=None):
    """길 가운데 점(t: 0~1)"""
    a, b = _w.interpolate(t, normalized=True), _e.interpolate(_e.project(_w.interpolate(t, normalized=True))); return np.array([(a.x + b.x) / 2, (a.y + b.y) / 2])
CTL = [(*cen(t=t), RY(cen(t=t)[0])) for t in np.linspace(.03, .97, 26)] + [(*_w.interpolate(t, normalized=True).coords[0], RY(_w.interpolate(t, normalized=True).x) + .0) for t in np.linspace(.04, .96, 18)] + [(*_e.interpolate(t, normalized=True).coords[0], RY(_e.interpolate(t, normalized=True).x) + .0) for t in np.linspace(.04, .96, 18)] + \
      [(1652, 350, 1.79), (1656, 365, 1.85), (1664, 384, 2.0), (1662, 398, 2.12), (1672, 408, 2.2), (1680, 419, 2.22), (1688, 427, 2.22), (1694, 433, 2.2), (1699, 438, 2.2), (1702, 442, 2.2), (1706, 445, 2.16), (1712, 446, 2.1), (1716, 452, 2.15), (1726, 460, 2.2), (1736, 468, 2.25), (1745, 466, 2.15), (1712, 420, 2.1), (1716, 410, 2.1), (1719, 402, 2.1), (1724, 402, 2.08), (1716, 424, 2.03), (1722, 420, 2.02), (1720, 428, 2.0), (1728, 434, 1.95), (1736, 440, 1.95), (1742, 442, 1.95), (1746, 440, 1.95), (1748, 438, 1.95), (1674, 364, 1.86), (1684, 366, 1.94), (1680, 364, 1.9), (1690, 360, 1.96), (1690, 375, 2.0), (1697, 382, 2.04), (1688, 384, 2.02), (1694, 396, 2.1), (1702, 408, 2.14)]
YL, WH, YS_ = "#dba92c", "#e8e6de", "#e3b43a"; RED = "#ad5648"
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
def build():
    import baedari_zones as BZ, baedari_s3h as HW, baedari_s3e as HE; P_ = lambda *q: Pg(q)
    h = Hand("bb6", ZONE, CTL, seed=733, join="baedari_s3", free=[Pg(G3.Q2.Z5()).buffer(.9), Pg(G3.BK.ZONE).buffer(.9)]); h.snap = 1; W, Z = h.W, h.Z; H0 = unary_union([Pg(p) for p in G3.ALL] + [Pg(G3.CAF)])
    h.add("conc", H0.buffer(-.08), lift=-.04, walk=False)
    road = Pg([(1655.0, 339), *WK, (1701.4, 428.4), (1702.2, 429.2), *YS[2:], (1752, 455), (1752, 446.6), *YN[::-1][1:-1], (1703.4, 420.7), (1702.4, 420.0), *EK[::-1], (1661.8, 339)]).buffer(.0).union(unary_union([LineString(YN[1:]).buffer(.62, cap_style=2), LineString(YS[2:]).buffer(.55, cap_style=2)])).intersection(Z).difference(H0)
    # 붉은 임시길: 가운데 차로(회색 띠 둘을 남기고)와 양옆 보행 자리
    dA, dB = unit((.79, .61)), unit((-.61, .79)); c0 = np.array([1707.9, 430.2]); cut = lambda a, b: Pg([tuple(c0 + dA * u + dB * v) for u, v in ((a, -9), (b, -9), (b, 9), (a, 9))]); lane = Pg([*YN[4:13], *YS[3:13][::-1]])
    nw = Pg([(1709.8, 426.9), *BF[3:], *HN[1:], (1737.8, 444.6), (1739.6, 446.5), *YN[4:13][::-1]]); sw = Pg([(1705.4, 432.3), (1706.6, 433.5), (1707.9, 434.5), (1711.0, 436.5), (1712.6, 437.9), *HS[3:7], (1739.0, 452.4), (1739.6, 450.8), *YS[3:12][::-1]])
    red = unary_union([lane.difference(unary_union([cut(-20, -.35), cut(.55, 1.0), cut(2.3, 3.2)])), nw, sw]).buffer(.0).intersection(Z).difference(Pg([(1741, 440), (1760, 440), (1760, 460), (1740, 460)])); green = P_((1714.6, 430.3), (1716.1, 431.3), (1715.2, 432.7), (1713.8, 431.6))
    h.add("lot", green, col="#5f8f3a", mat="turf", lift=.012); h.add("lot", red, col=RED, mat="asph", lift=.008); h.add("road", road, col="#66676a")
    yard = Pg([(1702.2, 429.2), *YS[2:7], *HS[2::-1], (1710.6, 440.4), (1707.0, 445.2), (1704.4, 443.6), (1702.4, 437.2), (1703.4, 434.0), (1704.0, 432.6)]).intersection(Z).difference(H0); pav = P_((1703.4, 432.6), (1705.0, 433.2), (1704.6, 436.2), (1702.8, 436.6), (1702.4, 435.2)); h.add("wblock", pav, col="#b0725a", mat="bpave", lift=.02); h.add("lot", yard, col="#77787a", lift=.0)
    # 보도: 서쪽(잿빛 네모)·동쪽(밝은 네모)
    ws = Pg([(1655.0, 339), *WK, (1701.8, 429.7), (1702.5, 430.7), (1702.9, 431.5), (1699, 436), (1690, 430), (1682, 421), (1677, 412), (1672, 402), (1668, 391), (1662, 377), (1654, 357), (1652, 348)]).intersection(Z).difference(unary_union([H0, road])); es = Pg([*EK, (1702.4, 419.9), (1703.0, 420.5), (1704.6, 420.2), (1705.9, 418.6), (1700, 408), (1696, 402), (1690, 396), (1688.4, 393), (1684.4, 386.4), (1682.9, 383.8), (1684, 378), (1679, 371.5), (1677.0, 372.2), (1672.0, 360.5), (1675, 356), (1669, 343)]).intersection(Z).difference(unary_union([H0, road]))
    path = P_((1674.55, 366.15), (1675.45, 368.4), (1683.9, 365.4), (1683.0, 363.0)); lawn = P_((1672.3, 361.2), (1676.9, 371.9), (1688.6, 371.0), (1686.6, 364.2), (1684.0, 357.2)).difference(H0); al = P_((1681.9, 384.75), (1683.3, 387.1), (1689.0, 384.6), (1690.6, 390.6), (1700.6, 391.6), (1700.4, 380.4), (1698.8, 378.5)).difference(H0).intersection(Z)
    h.add("conc", Pg([(1700.6, 427.8), (1702.2, 429.0), (1704.0, 430.6), (1704.4, 432.2), (1703.4, 432.7), (1702.3, 431.0)]).intersection(Z).difference(unary_union([H0, road, ws])), col="#a3a29c", lift=.02)
    h.add("wblock", path, col="#9d9a90", mat="slab", lift=.05); h.add("soil", lawn, col="#7f9a45", mat="turf", lift=.05); h.add("walk", ws, col="#a7aaac", mat="sq30"); h.add("walk", es, col="#c9c4b6", mat="sq30"); h.add("conc", al, col="#a59c8b", lift=.03)
    lane2 = Pg([(1702.6, 420.0), (1703.3, 420.7), (1705.1, 422.4), (1707.8, 425.4), (1709.7, 427.4), (1711.6, 427.7), *BF[2::-1], *ST[1:], (1716.6, 396.6), (1709.9, 407.7), (1705.7, 418.7)]).intersection(Z).difference(H0); h.add("conc", lane2, col="#9b978d", lift=.02)
    grass = Pg([(1738.6, 444.0), *BE[2:], (1751.4, 436.8), (1751.6, 438.2), (1748.8, 445.2), (1745.4, 444.9), (1741.6, 444.6)]).intersection(Z); h.add("conc", grass, col="#8f9a5a", mat="turf", lift=.02); h.add("wblock", Pg([(1737.0, 445.0), (1737.6, 443.9), (1741.6, 444.6), (1745.4, 444.9), (1749.0, 445.3), (1748.6, 446.4), (1746.4, 446.9), (1741.4, 446.5)]).intersection(Z), col="#b98f82", mat="bpave", lift=.03)
    h.add("conc", Pg([(1738.6, 450.8), *HS[6:], *BS[1:], (1748.6, 457.8), (1748.6, 453.6), (1744.6, 452.4)]).intersection(Z), col="#a09b90", lift=.02); h.add("soil", Pg([(1702.4, 430.6), (1703.7, 432.2), (1703.2, 433.0), (1702.3, 437.0), (1700.4, 437.6), (1698.0, 439.4), (1696.6, 438.4), (1698.4, 437.4)]).intersection(Z).difference(H0), col="#6f8446", mat="turf", lift=.03, walk=False)
    site = Z.difference(h.used); h.add("soil", site, col="#a08a62", lift=.0, walk=False); h.kerbed(("walk",), ("road",), gutter=.5, col="#c3c2bd")
    for c in ((1700.9, 428.2, 1.5), (1702.0, 419.8, 1.5), (1681.4, 388.6, 1.7), (1674.6, 370.6, .1)): h.crossing(*c)
    marks(h); h.bake(); site_(h); gul(h); street(h); HW.houses(h); HE.houses(h); h.spots = {}; return h

def marks(h):
    P_ = h.paint; ins = lambda L, d: list(LineString(L).parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1).coords); cutl = lambda L, a, b: list(shapely.ops.substring(LineString(L), a, b, normalized=True).coords)
    LN = lambda q, w=.13, c=WH, **k: P_(LineString(q).buffer(w / 2, cap_style=2), c, **k)
    lw = LineString(ins(WK, -.55)); lw = LineString(list(lw.coords) if lw.coords[0][1] < lw.coords[-1][1] else list(lw.coords)[::-1]); LN(shapely.ops.substring(lw, 5.2, lw.length - 1.0).coords)
    le = LineString(ins(EK, .9)); le = LineString(list(le.coords) if le.coords[0][1] < le.coords[-1][1] else list(le.coords)[::-1]); z0 = le.project(Point(1669.6, 361.6)); z1 = le.project(Point(1674.2, 372.4)); LN(shapely.ops.substring(le, 5.4, z0).coords); LN(shapely.ops.substring(le, z1, le.length - .3).coords); [LN(shapely.ops.substring(le, z0 + 1.0 + 2.35 * k, z0 + 1.0 + 2.35 * k + 1.05).coords, .15) for k in range(5) if z0 + 2.1 + 2.35 * k < z1]
    LN(YN); LN(YS[0:]); [LN(q, .13, YL, lift=.018) for q in (YN, YS)]; LN([(1659.7, 343.2), (1661.0, 346.4), (1662.3, 349.8)], .13); LN([(1663.4, 352.6), (1664.2, 354.6)], .12, "#a9a8a4")
    ang = lambda a, b: unit(np.array(b, float) - a); u1 = ang((1677.0, 390.0), (1681.4, 399.4)); ftext(h, (1678.2, 392.3), u1, "일방통행", 2.9, 2.5, WH); arrow(h, (1680.35, 397.0), u1, 2.9)
    u2 = ang((1689.6, 413.2), (1694.6, 418.4)); ftext(h, (1690.75, 414.35), u2, "보호구역", 2.7, 2.0, WH); ftext(h, (1692.95, 416.6), u2, "어린이", 2.2, 2.0, WH)
    c = np.array((1695.6, 419.2)); arrow(h, tuple(c), -u2, 2.6); n2 = np.array([-u2[1], u2[0]]); [LN([tuple(c + u2 * .35 + u2 * a * s * .55 + n2 * a * .62) for a in (-1, 1)], .16) for s in (1, -1)]; ftext(h, (1700.0, 423.3), -ang((1697.0, 420.6), (1703.4, 426.2)), "진입금지", 3.3, 2.5, WH)
    # 노랑·검정 안전 턱
    a, b = np.array((1696.35, 424.3)), np.array((1699.7, 419.75)); m = 9; t = (b - a) / m; s_ = unit(t); q_ = np.array([-s_[1], s_[0]])
    for k in range(m): p, r = a + t * k, a + t * (k + 1); y0, y1 = h.hf(*p), h.hf(*r); k_ = lambda v, o, y: V(v[0] + q_[0] * o, y, v[1] + q_[1] * o); c = PL("#d9962c" if k % 2 == 0 else "#2a2a2a"); [h.W.D.quad(*w_, c) for w_ in ((k_(p, -.2, y0 + .02), k_(p, 0, y0 + .075), k_(r, 0, y1 + .075), k_(r, -.2, y1 + .02))[::-1], (k_(p, 0, y0 + .075), k_(p, .2, y0 + .02), k_(r, .2, y1 + .02), k_(r, 0, y1 + .075))[::-1])]
    for x, z, r in ((1690.6, 410.8, .36), (1679.2, 390.2, .36), (1706.2, 427.4, .4), (1666.6, 357.4, .33), (1745.4, 449.6, .36), (1742.0, 449.0, .34)): P_(Point(x, z).buffer(r, 12), "#54453a", lift=.012); P_(Point(x, z).buffer(r * .8, 10), "#7d6a56", lift=.016)
    for (x, z), (a, b) in (((1658.35, 351.3), (.5, .36)), ((1672.1, 387.6), (.5, .4)), ((1694.0, 424.2), (.45, .38)), ((1689.0, 419.0), (.4, .34))): u = ang((1660, 352), (1664, 362)) if z < 390 else ang((1689.2, 417.0), (1693.4, 421.6)); n = np.array([-u[1], u[0]]); P_(Pg([tuple(np.array([x, z]) + u * i * a + n * j * b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), "#7d4a44", lift=.03, trim=False)
    kw = LineString(ins(WK, -.26)); kw = LineString(list(kw.coords) if kw.coords[0][1] < kw.coords[-1][1] else list(kw.coords)[::-1]); k0, k1, k2 = (kw.project(Point(*v)) for v in ((1680.2, 402.0), (1685.6, 412.2), (1692.6, 420.4)))      # 턱 밑에 놓은 나무·고무 발판
    for i in range(22): a_ = k0 + (k1 - k0) * i / 22; LN(shapely.ops.substring(kw, a_, a_ + (k1 - k0) / 22 - .03).coords, .3, "#a8935e" if i % 5 else "#8d7a4e", trim=False, lift=.03)
    for i in range(46): a_ = k1 + (k2 - k1) * i / 46; LN(shapely.ops.substring(kw, a_, a_ + (k2 - k1) / 46 - .025).coords, .28, ("#8a5f54", "#6f8069", "#aea384", "#7f5a50", "#978a6e")[i * 7 % 5], trim=False, lift=.03)

def netting(D, a, b, y0, y1, w=.052, col="#3fae92"):
    """초록 그물: 세로 띠로 비쳐 보이게"""
    a, b = np.array(a), np.array(b); L = math.dist(a, b); n = max(2, int(L / .072)); w = min(w, .042); c = PL(col)
    for k in range(n): p = a + (b - a) * (k + .5) / n; t = (b - a) / L * w / 2; ya = y0[0] + (y0[1] - y0[0]) * k / n; yb = y1[0] + (y1[1] - y1[0]) * k / n; q = [V(*(p - t)[[0]], ya, (p - t)[1]), V((p + t)[0], ya, (p + t)[1]), V((p + t)[0], yb, (p + t)[1]), V((p - t)[0], yb, (p - t)[1])]; D.quad(*q, c); D.quad(*q[::-1], c)
def site_(h):
    """공사터: 흰 가림막과 초록 그물 난간, 물결무늬 그물담, 붉은 봉, 방벽, 파란 덮개"""
    W, G, D = h.W, h.W.G, h.W.D; pipe = PL("#5a8f7a"); st = PL("#a9aeb0")
    def hoard(L, side, H=2.85, net=True, steps=0):
        """side: 길 쪽(+1 이면 진행 방향의 왼쪽이 길)"""
        Q = LineString(L); n = max(1, round(Q.length / 1.9)); u = np.linspace(0, Q.length, n + 1); P = [np.array(Q.interpolate(v).coords[0]) for v in u]; c = M("#eceeef", "vpanel"); base = h.gy(*(P[0]))
        for i in range(n):
            a, b = P[i], P[i + 1]; m = (a + b) / 2; t = unit(b - a); nn = np.array([t[1], -t[0]]) * side; f = Fr(m, t if side < 0 else -t, nn); L_ = math.dist(a, b); y = min(h.gy(*a), h.gy(*b)); yt = base + H - steps * i * .07
            f.box(G, -L_ / 2, L_ / 2, y - .4, yt, -.05, .0, M("#eceeef", "plain"), skip=""); f.box(D, L_ / 2 - .012, L_ / 2 + .012, y, yt, .0, .012, PL("#cfd3d5"), skip="b"); fence_(h, a, b, y - .5, yt + 1.2)
            if net and not (steps and i == n - 1):
                p, q = a - nn * .25, b - nn * .25; D.beam(V(p[0], yt - .2, p[1]), V(p[0], yt + 1.45, p[1]), .06, .06, pipe if i % 3 else PL("#7a4a38")); D.beam(V(p[0], yt + 1.3, p[1]), V(q[0], yt + 1.3, q[1]), .05, .05, pipe); netting(D, p, q, (yt - .1, yt - .1), (yt + 1.25, yt + 1.25), .045, "#6fc0a6")
    hoard(HN, -1); hoard(HS[2:], 1, steps=1); hoard(HS[:3][::-1], -1, H=2.75, net=False)
    # 물결무늬 그물담
    def wave(L, eye, seed=1, big=None):
        Q = LineString(L); n = max(1, round(Q.length / 1.85)); P = [np.array(Q.interpolate(v).coords[0]) for v in np.linspace(0, Q.length, n + 1)]; rg = np.random.default_rng(seed)
        for i in range(n):
            a, b = P[i], P[i + 1]; t = unit(b - a); nn = np.array([-t[1], t[0]]); flip = nn @ (np.array(eye) - (a + b) / 2) < 0; a, b = (b, a) if flip else (a, b); t = unit(b - a); nn = np.array([-t[1], t[0]]); L_ = math.dist(a, b); f = Fr((a + b) / 2, t, nn); y = h.gy(*((a + b) / 2)); fence_(h, a, b, y - .4, y + 1.9)
            for x in (-L_ / 2, L_ / 2): f.box(D, x - .03, x + .03, y - .05, y + 1.75, -.03, .03, st, skip="")
            [f.box(D, -L_ / 2, L_ / 2, y + v, y + v + .04, -.02, .02, st, skip="") for v in (.1, .8, 1.66)]; [f.box(D, x - .006, x + .006, y + .1, y + 1.7, -.006, .006, PL("#c3c7c8"), skip="tb") for x in np.arange(-L_ / 2 + .12, L_ / 2, .12)]
            if big == i: f.box(D, -L_ / 2 - .05, L_ / 2 + .1, y + .08, y + 2.05, .05, .09, PL("#3f4558"), skip=""); W.sign(f, .0, y + 1.0, .1, L_ * .95, .5, "제물포구 출범", ("#3f4558", "#f0f0ee"), bare=True); [D.tri(f.p(u - .06, y + v, .1), f.p(u + .06, y + v, .1), f.p(u, y + v + .13, .1), PL("#e6e8ee")) for u, v in ((-.5, 1.6), (-.2, 1.72), (.1, 1.62), (.4, 1.75))]; continue
            x0, x1 = -L_ / 2 + .06, L_ / 2 - .06; [f.quad(D, [(x0, y + .12, .03), (x1, y + .12, .03), (x1, y + .74, .06), (x0, y + .74, .06)][::o], PL("#3a5a9a")) for o in (1, -1)]; [f.quad(D, [(x0, y + .84, .05), (x1, y + .84, .05), (x1, y + 1.6 - .12, .04), (x0, y + 1.6 - .1, .04)][::o], PL("#eceef2")) for o in (1, -1)]; N = 8
            for amp, y_, w_, c, ph in ((.13, 1.0, .1, "#3a5a9a", 0), (.12, .92, .06, "#d8607a", .5), (.1, .42, .07, "#e6e9f0", .2), (.1, .3, .04, "#e08a9a", .6)):
                for k in range(N): u0, u1 = x0 + (x1 - x0) * k / N, x0 + (x1 - x0) * (k + 1) / N; s = lambda u: y + y_ + amp * math.sin(3.4 * (u - x0) / (x1 - x0) * 1.6 + ph * 3); f.quad(D, [(u0, s(u0), .075), (u1, s(u1), .075), (u1, s(u1) + w_, .075), (u0, s(u0) + w_, .075)], PL(c))
            f.box(D, x0 - .1, x0 + .25, y - .02, y + .08, -.2, .2, PL("#6a6e70"), skip="")
    wave(BF, (1706, 430), 1, big=5); wave(BE, (1741, 449), 2); wave(BS, (1743, 450), 3)
    # 골목 동쪽 쇠널담과 덩굴
    Q = LineString(ST); n = round(Q.length / 1.0); P = [np.array(Q.interpolate(v).coords[0]) for v in np.linspace(0, Q.length, n + 1)]
    for a, b in zip(P, P[1:]): t = unit(b - a); f = Fr((a + b) / 2, -t if np.array([t[1], -t[0]]) @ np.array([-1, -.4]) < 0 else -t, np.array([-t[1], t[0]]) * (1 if np.array([-t[1], t[0]])[0] < 0 else -1)); L_ = math.dist(a, b); y = h.gy(*((a + b) / 2)); f.box(G, -L_ / 2, L_ / 2, y - .4, y + 2.35, -.05, .03, M("#d6dadb", "vpanel"), skip=""); fence_(h, a, b, y - .4, y + 2.4)
    rg = np.random.default_rng(3); [bush_mark(D, 1709.6 + rg.uniform(-.3, .9), h.gy(1710, 420) + rg.uniform(.6, 3.0), 419.6 - rg.uniform(0, 3.4), rg.uniform(.35, .6), "shrub", 1.1) for k in range(16)]; [bush_mark(D, *(lambda c: (c[0] - .55, h.gy(*c) + .12, c[1] - .2))(P[int(rg.integers(2, n))]), rg.uniform(.22, .36), "grass", 1.0) for k in range(26)]
    # 임시길 난간: 노랑·검정 턱, 쇠관, 초록 그물
    for L, o in ((YN[7:12], -.3), (YS[6:11], .3)):
        Q = LineString(L).parallel_offset(abs(o), "left" if o < 0 else "right", join_style=1); Q = LineString([q for q in Q.coords]); n = round(Q.length / 1.75); P = [np.array(Q.interpolate(v).coords[0]) for v in np.linspace(0, Q.length, n + 1)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            ya, yb = h.gy(*a), h.gy(*b); L_ = math.dist(a, b); t = (b - a) / L_; nn = np.array([-t[1], t[0]]); m = 5
            for k in range(m):
                p, q = a + (b - a) * k / m, a + (b - a) * (k + 1) / m; y = min(ya, yb); c = PL("#d9a62c" if (i * m + k) % 2 else "#26272a"); f = Fr((p + q) / 2, t, nn); f.box(D, -L_ / m / 2 - .001, L_ / m / 2, y - .05, y + .3, -.09, .09, c, skip="d")
            for p, y in ((a, ya), (b, yb)): D.beam(V(p[0], y, p[1]), V(p[0], y + 1.16, p[1]), .055, .055, PL("#6f9a88"))
            [D.beam(V(a[0], ya + v, a[1]), V(b[0], yb + v, b[1]), .05, .05, PL("#6f9a88")) for v in (.62, 1.1)]; netting(D, a, b, (ya + .3, yb + .3), (ya + 1.14, yb + 1.14)); fence_(h, a, b, min(ya, yb) - .3, max(ya, yb) + 1.2)
    # 붉은 봉과 주황 봉
    def rod(x, z, c="#cc2f2a", H=.78): y = h.gy(x, z); cone_(D, x, z, y, .1, .1, .03, PL("#3a3a3c"), n=9); cone_(D, x, z, y + .03, .045, .04, H, PL(c), n=8); [cone_(D, x, z, y + v, .049, .048, .07, PL("#eceeee"), n=8) for v in (H * .62, H * .82)]; W.fences.append([round(x, 2), round(z, 2), .07, round(y - .3, 2), round(y + .8, 2)])
    for x, z in ((1709.9, 428.5), (1710.5, 429.2), (1711.1, 430.0), (1711.9, 430.9), (1712.7, 431.6), (1713.6, 432.2), (1714.5, 432.75), (1708.2, 433.0), (1709.2, 433.75), (1710.1, 434.55), (1711.1, 435.4), (1712.1, 436.2), (1735.0, 444.75), (1736.2, 445.2), (1737.4, 445.6), (1733.9, 448.75), (1735.0, 449.2), (1736.2, 449.6), (1738.0, 450.3)): rod(x, z)
    rod(1707.3, 432.3, "#d9702a", .85); rod(1740.9, 451.5, "#cc2f2a", 1.0)
    # 물 채우는 방벽
    def jersey(x, z, d, c):
        y = h.gy(x, z); t = unit(d); f = Fr((x, z), t, np.array([-t[1], t[0]])); cc = PL(c); L_ = .62
        for a, b, y0, y1, w0, w1 in ((-L_, L_, 0, .28, .24, .22), (-L_, L_, .28, .95, .15, .1)): k = [f.p(u, y + v, w) for u, v, w in ((a, y0, w0), (b, y0, w0), (b, y1, w1), (a, y1, w1))]; r = [f.p(u, y + v, -w) for u, v, w in ((b, y0, w0), (a, y0, w0), (a, y1, w1), (b, y1, w1))]; D.quad(*k, cc); D.quad(*r, cc); D.quad(k[1], r[0], r[3], k[2], cc); D.quad(r[1], k[0], k[3], r[2], cc); D.quad(k[3], k[2], r[3], r[2], cc)
        [f.box(D, a - .1, a + .1, y + .42, y + .6, -.16, .16, shade(cc, .55), skip="") for a in (-.3, .3)]; fence_(h, np.array(f.uv(-L_, 0)), np.array(f.uv(L_, 0)), y - .3, y + 1.0)
    for x, z, d, c in ((1711.0, 437.35, (1, .5), "#e6e8e8"), (1709.75, 436.95, (1, .3), "#cf3a28"), (1708.45, 436.65, (1, .12), "#e6e8e8"), (1707.15, 436.45, (1, .05), "#e6e8e8"), (1709.35, 425.9, (.5, .86), "#e0702a")): jersey(x, z, d, c)
    # 가림막 뒤: 파란 덮개를 씌운 흙더미, 크레인
    def mound(c, rx, rz, H, col, a=0., n=14, m=4):
        ca, sa = math.cos(a), math.sin(a); y = h.gy(*c) if h.Z.contains(Point(*c)) else 2.0; R = [[V(c[0] + (rx * r * math.cos(t)) * ca - (rz * r * math.sin(t)) * sa, y - .1 + H * math.cos(r * math.pi / 2) ** .8 * (1 + .1 * math.sin(3 * t + r * 5)), c[1] + (rx * r * math.cos(t)) * sa + (rz * r * math.sin(t)) * ca) for t in np.linspace(0, 6.2832, n + 1)] for r in np.linspace(1, 0, m + 1)]
        for i in range(m):
            for j in range(n): G.quad(R[i][j], R[i + 1][j], R[i + 1][j + 1], R[i][j + 1], M(col, "stucco"))
    mound((1720.0, 416.0), 7.2, 5.0, 1.7, "#6fa3cc", .5); mound((1723.4, 425.6), 4.2, 3.2, 1.3, "#7fb0d4", .7); mound((1720.4, 404.5), 5.0, 4.6, 1.5, "#6a9ec8", 1.2); [bush_mark(D, x, h.gy(x, z) + .5, z, r, "grass", 1.2) for x, z, r in [(1714.5 + rg.uniform(0, 10), 410 + rg.uniform(0, 18), rg.uniform(.4, .8)) for k in range(30)] if h.Z.contains(Point(x, z)) and not Polygon([*BF, (1716, 431), (1716, 424)]).contains(Point(x, z)) and Point(x, z).distance(LineString(ST)) > .8]
    x, z = 1729.5, 453.6; y = h.gy(x, z); o = PL("#c8382c"); D.cbox((x, y + 1.2, z), (3.2, 1.5, 2.6), PL("#b9382e")); D.cbox((x + .3, y + .3, z), (4.6, .7, 3.0), PL("#2a2c2e")); D.beam(V(x, y + 2.0, z), V(x + 1.6, y + 21, z - 1.0), .36, .36, o); D.beam(V(x + 1.6, y + 21, z - 1.0), V(x + 2.3, y + 30, z - 1.5), .2, .2, PL("#3a3c40")); D.beam(V(x + 2.3, y + 30, z - 1.5), V(x + 2.35, y + 13, z - 1.5), .04, .04, PL("#3a3c40")); D.cbox((x + 2.35, y + 12.6, z - 1.5), (.35, .8, .35), PL("#b03028"))

def gul(h):
    """철길 아래 굴다리 어귀(노란 타일)와 그 위로 오르는 계단: 막혀 있어요"""
    W, G, D = h.W, h.W.G, h.W.D; yl = M("#c9c58a", "tiles"); t = unit((2.2, 1.7)); n = np.array([t[1], -t[0]]); a = np.array((1703.9, 443.45)); f = Fr(a, t, n); y = h.gy(1705.6, 442.6); X0, X1, TOPY = 0., 5.6, 3.35; o0, o1 = .95, 3.7
    for u, v, y0, y1 in ((X0, o0, -.6, TOPY), (o1, X1, -.6, TOPY), (o0, o1, 1.95, TOPY)): f.box(G, u, v, y + y0, y + y1, -2.6, .0, yl, skip="")
    f.quad(G, [(o0, y - .3, -2.3), (o1, y - .3, -2.3), (o1, y + 2.0, -2.3), (o0, y + 2.0, -2.3)], M("#0d0d0e", "plain")); f.box(D, o0 - .1, o1 + .1, y + 1.9, y + 2.02, .0, .06, PL("#8f8a5a"), skip=""); cone_(D, *f.uv(2.3, .14), y + 2.5, .13, .16, .12, PL("#5a5348"), n=12); f.box(G, X0 - .2, X1 + 14, y + TOPY, y + TOPY + .14, -2.8, .12, M("#bdb9ac", "stone"), skip="")
    f.box(G, X1, X1 + 14, y - .6, y + TOPY, -2.6, -.3, yl, skip="") if 0 else None
    # 흰 담과 그 위 초록 그물
    p, q = np.array((1711.0, 441.0)), f.uv(X1 - .4, .02); q = np.array(q); m = (p + q) / 2; u = unit(p - q); nn = np.array([-u[1], u[0]]); nn = nn if nn @ (np.array((1706, 438)) - m) > 0 else -nn; uu = np.array([nn[1], -nn[0]]); g = Fr(m, uu, nn); L = math.dist(p, q); g.box(G, -L / 2, L / 2, y - .4, y + 1.9, -.12, .0, M("#eef0f0", "stucco"), skip=""); fence_(h, p, q, y - .4, y + 3); netting(D, p, q, (y + 1.9, y + 1.9), (y + 2.9, y + 2.9), .045, "#6fb08f"); D.beam(V(p[0], y + 2.9, p[1]), V(q[0], y + 2.9, q[1]), .05, .05, PL("#5a8f7a"))
    # 첫 계단(안쪽으로) → 참 → 둘째 계단(벽을 따라 왼쪽 위로)
    s0 = np.array((1701.5, 438.2)); d = unit((-1.45, 2.6)); r = np.array([-d[1], d[0]]); st = M("#a9a79f", "stone"); k = 8; H1 = 1.3
    for i in range(k): c = s0 + d * (.4 * i); F_ = Fr(c, np.array([r[0], r[1]]) * -1, -d); F_.box(G, -.8, .8, y - .4, y + H1 * (i + 1) / k, -.42 - (k - 1 - i) * .4, .0, st, skip="d") if i == k - 1 else F_.box(G, -.8, .8, y - .4, y + H1 * (i + 1) / k, -.42, .0, st, skip="d")
    e = s0 + d * 3.2; F_ = Fr(e, -r, -d); netting(D, F_.uv(-.8, 0), F_.uv(.8, 0), (y + H1, y + H1), (y + H1 + 1.1, y + H1 + 1.1), .07, "#2f9a72"); F_.box(G, -.9, 1.2, y - .4, y + H1, -1.7, -.02, st, skip=""); m_ = 10; b0 = np.array(f.uv(-3.1, -1.7)); 
    for i in range(m_): f.box(G, -3.1 + 3.1 * i / m_, -3.1 + 3.1 * (i + 1) / m_ + .001, y - .4, y + H1 + (TOPY - H1) * (i + 1) / m_, -2.5, -.9, st, skip="d")
    [G.tri(*[f.p(u_, y + v_, -.88) for u_, v_ in w_], yl) for w_ in (((-3.1, -.3), (0, -.3), (0, TOPY)), ((-3.1, -.3), (0, TOPY), (-3.1, H1)))]; rl = PL("#c9cccb")
    def rail_(P, hh=1.0):
        for (a_, y_), (b_, z_) in zip(P, P[1:]):
            L_ = math.dist(a_, b_); D.beam(V(a_[0], y_ + hh, a_[1]), V(b_[0], z_ + hh, b_[1]), .07, .07, rl); D.beam(V(a_[0], y_ + .12, a_[1]), V(b_[0], z_ + .12, b_[1]), .05, .05, rl); n_ = max(1, int(L_ / .22))
            for j in range(n_ + 1): c = np.array(a_) + (np.array(b_) - a_) * j / n_; yy = y_ + (z_ - y_) * j / n_; D.beam(V(c[0], yy, c[1]), V(c[0], yy + hh, c[1]), .035, .035, rl)
    rail_([(f.uv(-3.1, -.95), y + H1), (f.uv(0, -.95), y + TOPY + .1), (f.uv(0, .05), y + TOPY + .1), (f.uv(X1 + 13.8, .05), y + TOPY + .1)]); rail_([(np.array(s0 + r * -.85), y + .1), (np.array(e + r * -.85), y + H1)]); f.box(G, X1, X1 + 14, y - .5, y + TOPY, -2.6, -.35, M("#a5a394", "rubble"), skip="")
    fence_(h, s0 - r * 1.2, s0 + r * 1.4, y - .5, y + 2.5); fence_(h, s0 + r * 1.4, np.array(f.uv(0, .1)), y - .5, y + 2.5) if 0 else None; fence_(h, np.array(f.uv(-1.2, .1)), np.array(f.uv(X1 + .2, .1)), y - .5, y + 3); fence_(h, np.array(f.uv(-1.2, .1)), s0 + r * -1.2, y - .5, y + 2.5) if r[0] < 0 else fence_(h, np.array(f.uv(-1.2, .1)), s0 + r * 1.4, y - .5, y + 2.5)
    rg = np.random.default_rng(8); [bush_mark(D, x + rg.uniform(-.3, .3), h.gy(x, z) + rg.uniform(.1, .5), z + rg.uniform(-.3, .3), rg.uniform(.25, .55), ("shrub", "grass")[k % 2], 1.2) for k, (x, z) in enumerate([(1702.9, 438.6), (1703.4, 439.4), (1703.0, 440.2), (1703.8, 440.8), (1704.4, 441.6), (1709.6, 441.2), (1709.0, 442.0), (1708.4, 442.8), (1708.0, 443.4), (1700.2, 436.8), (1699.8, 437.6), (1701.0, 435.4), (1701.4, 434.6)] * 2)]
    x, z = 1703.55, 437.95; g_ = Fr((x, z), unit((1, .3)), unit((.3, -1))); y_ = h.gy(x, z); g_.box(G, -.5, .5, y_ - .1, y_ + .8, -.3, .3, M("#b9b7ae", "stucco"), skip="d"); W.fences.append([x, z, .55, round(y_ - .2, 2), round(y_ + .9, 2)])

def street(h):
    """가로등(밤색 밑동), 표지, 고깔, 공사 안내판, 세워 둔 차, 쪽문과 배전함"""
    W, G, D = h.W, h.W.G, h.W.D; gy_ = PL("#8f959a"); br = PL("#7a3f30")
    def pole(x, z, d, H=7.2, arm=1.5):
        y = h.gy(x, z); cone_(G, x, z, y - .1, .15, .13, 2.05, br, n=12); cone_(D, x, z, y + 1.95, .16, .16, .1, gy_, n=12); cone_(G, x, z, y + 2.05, .1, .07, H - 2.05, gy_, n=10); d = unit(d); e = np.array([x, z]) + d * arm; D.beam(V(x, y + H - .25, z), V(e[0], y + H, e[1]), .06, .06, gy_); D.cbox((e[0] + d[0] * .25, y + H, e[1] + d[1] * .25), (.5 + .3 * abs(d[0]), .09, .28 + .3 * abs(d[1])), PL("#c9cdd0")); W.fences.append([round(x, 2), round(z, 2), .16, round(y - .3, 2), round(y + 2.5, 2)]); return y
    def plate(x, z, face): n = unit(face); return Fr((x, z), np.array([n[1], -n[0]]), n)
    u1 = unit((-.36, -.93)); e_ = unit((.93, -.36)); x, z = 1659.35, 352.5; y = pole(x, z, e_)                                             # 유한상사 북쪽: 30 표지
    q = plate(x, z, u1 * -1 if 0 else e_ * .55 + u1 * .83); [disc(D, q, .0 + .36, y + 3.05, r, z_, PL(c), 24) for r, z_, c in ((.36, .12, "#c8252c"), (.28, .125, "#f4f4f2"))]; W.sign(q, .36, y + 3.05, .13, .42, .34, "30", ("#f4f4f2", "#1c1d1f"), bare=True); disc(D, Fr((x, z), -q.t, -q.n), -.36, y + 3.05, .36, -.1, PL("#b9bdbe"), 24)
    pole(1668.35, 375.2, e_); pole(1677.55, 397.75, e_); y = pole(1702.85, 431.55, unit((.6, -.8)), 6.6)
    d = unit((.68, -.73)); f0 = unit((-.75, -.66)); o = np.array((1702.85, 431.55)); a = o + d * 1.7; D.beam(V(*o[[0]], y + 4.75, o[1]), V(a[0], y + 4.75, a[1]), .05, .05, gy_); q = Fr(tuple(o + d * 1.0), np.array([f0[1], -f0[0]]), f0); q.box(D, -.68, .68, y + 3.85, y + 4.68, .0, .05, PL("#e8b22a"), skip=""); W.sign(q, .0, y + 4.5, .065, 1.2, .2, "어린이보호구역", ("#e8b22a", "#2a2618"), bare=True); W.sign(q, .0, y + 4.3, .065, .95, .13, "SCHOOL ZONE", ("#e8b22a", "#2a2618"), bare=True); disc(D, q, .3, y + 4.05, .17, .06, PL("#c8252c"), 18); disc(D, q, .3, y + 4.05, .13, .065, PL("#f4f4f2"), 18); W.sign(q, .3, y + 4.05, .07, .2, .17, "30", ("#f4f4f2", "#1c1d1f"), bare=True)
    # 일방통행 진입금지 표지(창고 남쪽 끝)
    x, z = 1704.0, 420.0; y = h.gy(x, z); cone_(D, x, z, y - .05, .035, .035, 2.75, PL("#b9bdbf"), n=8); q = plate(x, z, (.75, .66)); disc(D, q, 0, y + 2.45, .3, .045, PL("#c8252c"), 22); q.box(D, -.2, .2, y + 2.4, y + 2.5, .045, .055, PL("#f4f4f2"), skip="b"); disc(D, Fr((x, z), -q.t, -q.n), 0, y + 2.45, .3, -.036, PL("#c3c7c8"), 22); q.box(D, -.34, .34, y + 1.92, y + 2.1, .036, .05, PL("#f2f4f4"), skip=""); W.sign(q, 0, y + 2.01, .056, .62, .15, "일방통행", ("#f2f4f4", "#2a3f8a"), bare=True); W.fences.append([x, z, .08, round(y - .3, 2), round(y + 2.5, 2)])
    # 공사 교통안내판(양조장 남쪽 끝)
    a, b = np.array((1668.95, 375.15)), np.array((1667.85, 374.95)); n = unit((.2, -.98)); q = Fr(tuple((a + b) / 2), np.array([-n[1], n[0]]) if 0 else np.array([n[1], -n[0]]), n); y = h.gy(*((a + b) / 2)); q = Fr(tuple((a + b) / 2), np.array([-n[1], n[0]]), n); q.box(G, -.66, .66, y + .12, y + 2.35, -.03, .03, M("#f0f1f0", "plain"), skip=""); [q.box(D, *v, -.05, .05, PL("#d9dcdd"), skip="") for v in ((-.7, -.64, y, y + 2.4), (.64, .7, y, y + 2.4), (-.7, .7, y + 2.34, y + 2.4))]; W.sign(q, 0, y + 2.1, .045, 1.05, .3, "교통안내", ("#f0f1f0", "#8a2a4a"), bare=True); [W.sign(q, 0, y + 1.66 - .4 * k, .045, w_, .34, t, ("#f0f1f0", "#1c1d1f"), bare=True) for k, (t, w_) in enumerate((("전방 100m", 1.15), ("공사중", .95), ("차로감소", 1.1), ("천천히", .95)))]; fence_(h, a, b, y - .3, y + 2.4)
    # 우각로 이름표가 달린 가로등(가림막 동쪽 끝)
    x, z = 1739.75, 453.75; pole(x, z, unit((-.4, -.9)), 6.2, 1.3); y = h.gy(x, z); q = plate(x, z, (-.82, -.57)); q.box(D, -1.12, -.12, y + 3.2, y + 3.62, -.02, .02, PL("#2450a0"), skip=""); W.sign(q, -.62, y + 3.41, .03, .9, .3, "우각로", ("#2450a0", "#ffffff"), bare=True); q.box(D, .12, 1.45, y + 3.2, y + 3.62, -.02, .02, PL("#2450a0"), skip=""); W.sign(q, .79, y + 3.41, .03, 1.25, .26, "서해대로513번길", ("#2450a0", "#ffffff"), bare=True)
    # 노란집 옆 쇠 쪽문
    h.rail([(1702.35, 431.85), (1703.3, 432.45)], 1.15, "#1f2123", .95, 2, .05, pick=.11); [bush_mark(D, x_, h.gy(x_, z_) + .4, z_, r_, "shrub", 1.2) for x_, z_, r_ in ((1701.5, 434.0, .5), (1700.9, 435.2, .55), (1702.0, 433.0, .4), (1700.0, 436.6, .5), (1702.2, 435.6, .45))]
    # 고깔과 '주차금지' 세움판
    def cone1(x, z, c="#e0562a", s=1.): y = h.gy(x, z); D.cbox((x, y + .025, z), (.42 * s, .05, .42 * s), PL("#3a3a3c")); cone_(D, x, z, y + .05, .15 * s, .04 * s, .68 * s, PL(c), n=11); [cone_(D, x, z, y + v * s, r * s, (r - .017) * s, .11 * s, PL("#eceeee"), n=11) for v, r in ((.27, .112), (.48, .08))]
    for x, z, c in ((1663.0, 346.3, "#e0762c"), (1663.6, 348.3, "#d9606a"), (1664.6, 351.2, "#d9606a"), (1664.1, 361.9, "#d8506a"), (1682.0, 394.4, "#e0562a"), (1687.1, 404.0, "#e0702a"), (1694.2, 422.3, "#d8402c"), (1690.6, 409.4, "#d9707a"), (1688.0, 416.7, "#e0562a")): cone1(x, z, c)
    def wob(x, z, d, c="#d9482c"): y = h.gy(x, z); f = Fr((x, z), unit(d), np.array([-unit(d)[1], unit(d)[0]])); cone_(D, x, z, y, .24, .13, .3, PL(c), n=10); cone_(D, x, z, y + .3, .09, .08, .3, PL(c), n=8); f.box(D, -.05, .05, y + .55, y + .7, -.05, .05, PL(c), skip=""); [disc(D, F_, 0, y + .92, .27, .05, PL(c), 16) for F_ in (f, Fr((x, z), -f.t, -f.n))]
    for x, z, d in ((1662.6, 358.6, (.4, .9)), (1661.4, 355.6, (.4, .9)), (1680.75, 382.7, (.4, .9)), (1672.75, 361.0, (.4, .9)), (1671.8, 387.9, (.4, .9))): wob(x, z, d)
    for x, z in ((1658.0, 352.3), (1656.4, 348.3)): y = h.gy(x, z); cone_(D, x, z, y, .26, .1, .32, PL("#d8332c"), n=10); D.cbox((x, y + .62, z), (.12, .62, .26), PL("#d8332c"))
    D.beam(V(1658.0, h.gy(1658, 352.3) + .8, 352.3), V(1656.4, h.gy(1656.4, 348.3) + .8, 348.3), .02, .02, PL("#d9cfa8"))
    # 노란집 옆 쪽문과 배전함
    a, b = np.array((1702.95, 431.65)), np.array((1702.1, 431.05)); h.rail([tuple(np.array((1703.2, 431.9))), tuple(np.array((1702.95, 431.45)))], 1.2, "#1f2123", .5, 2, .05) if 0 else None; x, z = 1703.85, 432.25; f = plate(x, z, (.5, -.86)); y = h.gy(x, z); f.box(G, -.36, .36, y - .05, y + 1.15, -.26, .26, M("#8d918c", "stucco"), skip="d"); f.box(D, -.4, .4, y + 1.15, y + 1.22, -.3, .3, PL("#a5a9a4"), skip=""); [f.box(D, -.3, .3, y + .2 + .1 * k, y + .24 + .1 * k, .26, .27, PL("#6d716c"), skip="b") for k in range(8)]; W.fences.append([x, z, .4, round(y - .2, 2), round(y + 1.3, 2)])
    # 세워 둔 차(2026년 8월 사진의 자리와 빛깔)
    yaw = lambda p, q, r=0: math.atan2(-(q[1] - p[1]), q[0] - p[0]) + r; E1, E2, E3, E4 = yaw((1665, 348), (1668.6, 357)), yaw((1673.5, 369.4), (1679.6, 385.6)), yaw((1682, 391), (1687.7, 403.3)), yaw((1690.9, 408.5), (1698.8, 417.2))
    for x, z, a, k, c in ((1666.3, 354.5, E1, "sedan", "#e6e7e8"), (1668.6, 360.4, E1, "truck", "#e9ebec"), (1674.4, 375.0, E2, "sedan", "#e9eaea"), (1676.5, 380.6, E2, "suv", "#eceeee"), (1680.2, 390.2, E3, "suv", "#4a4d52"), (1684.6, 399.6, E3, "hatch", "#ddd9c6"), (1691.6, 410.9, E4, "sedan", "#eceded"), (1695.2, 415.0, E4, "van", "#e9ebec"), (1671.1, 377.6, E2 + math.pi, "sedan", "#1f2226"), (1673.1, 383.2, E2 + math.pi, "sedan", "#aab4be"), (1677.0, 392.9, E3 + math.pi, "suv", "#eef0f0"), (1704.7, 434.9, yaw((1704.7, 433.4), (1704.5, 437)), "suv", "#eceeee")): h.car(x, z, a, k, c)
