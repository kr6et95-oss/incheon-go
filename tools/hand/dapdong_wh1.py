"""구역 우현로 남쪽: 다비치안경에서 다이소까지(동쪽), 신포프라자에서 우현로35번길 어귀까지(서쪽) — 답동성당 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진. 앞면·간판·바닥 글씨: 거리사진(2025년 7월) 열여섯 곳.
간판은 실제 상호예요(전화번호·사람 이름·회사 표지·광고 현수막은 빼고, 벽화는 옮기지 않고 비슷한 빛깔 무늬만 그렸어요).
어림한 것: 건물 뒷면과 지붕 위 물건, 가게 안, 주차장 안쪽 높이, 나무 크기, 세워 둔 차."""
from cnkit import *
from baedari_book import Pg
from baedari_x1 import disc, arrow
from paeru_jayu1 import fence_
from dapdong_hill1 import fr2, unit
from dapdong_hill2 import spole, cone_o_
import dapdong_wh_geo as G1
from dapdong_wh_geo import X, XX, yc, med, ec, wc, surf, ZONE, CTL
WH, YE = "#e6e5df", "#e0ae2e"; SV = np.arange(-36, 88.1, 2.)
GONE = []
def line(f, a, b, d=0., n=2.): return XX([(s, f(s) + d) for s in np.r_[np.arange(a, b, n), b]])
def build():
    import dapdong_wh1e as HE, dapdong_wh1w as HW
    h = Hand("wh1", ZONE, CTL, seed=1301, join="dapdong_wh1", free=[XX([(-35.6, 18.0), (-33, 18.0), (-33, 26.4), (-35.6, 26.4)])]); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(XX(p)), **kw)
    HB = unary_union([Pg(XX(p)) for p in (G1.DV, G1.CL, G1.F3, G1.MU, G1.DS, G1.TW, G1.YT, G1.B1, G1.B2, G1.B3, G1.B4, G1.B5, G1.B6, G1.B7, G1.B8)])
    # 주차장: 길보다 조금씩 높아져요. 뒤는 옹벽 위 숲 비탈
    LOT = Pg(XX([(5.6, 15.65), (24.4, 15.75), (24.6, 25.75), (5.6, 25.75)])); HIL = Pg(XX([(5.8, 25.75), (24.6, 25.75), (24.6, 30.3), (24.3, 34.2), (5.8, 34.2)]))
    def lot(x, z): s, t = G1.ST(x, z); return np.interp(s, [0, 30], [yc(0), yc(30)]) + .03 + .105 * np.clip(np.asarray(t) - 15.65, 0, 10.2)
    lt = h.level(LOT, lot, fit=False); hl = h.level(HIL, [(*X(a, b), y) for a, b, y in G1.HILL])
    A("conc", HB.buffer(-.08), lift=-.05, walk=False); A("lot", LOT, col="#b5a88f", mat="stucco", lift=.0, on=lt); A("scrub", HIL, col="#6f7a3c", mat="turf", lift=.0, walk=False, on=hl)
    for p in G1.PITS: h.used = h.used.union(Pg(XX(p[0])))                       # 지하상가로 내려가는 계단 자리
    # 보도
    ew = Pg(line(ec, -36, 88) + XX([(88, 16.4), (88, 36), (76.7, 36), (76.6, 17.0), (49.6, 17.3), (48.0, 15.5), (24.4, 15.9), (24.4, 15.7), (5.6, 15.65), (5.6, 16.8), (-4.8, 17), (-8.2, 17.35), (-33.1, 17.55), (-33.6, 18.6), (-36, 18.6)]))
    w1 = Pg(line(wc, -14, 14) + XX([(16.2, -9.7), (17.5, -10.6), (18.4, -12.0), (20.2, -13.6), (22.6, -16.8), (24.4, -20.2), (26.2, -24), (27.2, -26.6), (23.4, -26.6), (21.4, -21.8), (18.5, -15.1), (9.6, -14.8), (1.4, -14.8), (-11.2, -14.5), (-14, -14.5)]))
    w2 = Pg(XX([(28.4, -9.35)]) + line(wc, 29.2, 55.6) + XX([(56.8, -9.95), (57.6, -10.7), (58.0, -12.0), (58.6, -15.8), (53.7, -15.5), (46.2, -15.4), (46.2, -16), (38.6, -15.9), (29.6, -15.5), (28.9, -13.6), (28.2, -11.6), (27.9, -10.1)]))
    w3 = Pg(XX([(67.0, -10.7), (67.9, -10.0)]) + line(wc, 69, 88) + XX([(88, -16.2), (79.7, -16.1), (68.5, -16.6), (67.0, -13.4), (66.6, -11.8)]))
    for g in (w1, w2, w3): A("stone", g, col="#cdc7bb", mat="slab", lift=.12)
    nl = h.level(Pg(XX([(-36, 18.25), (-32.9, 18.1), (-32.9, 26.2), (-36, 26.2)])), [(*X(a, b), y) for b, y in G1.NORTH for a in (-34.6, -33.2)]); A("lawn", nl, col="#8a8a5c", mat="turf", lift=.0, walk=False, on=nl)
    A("wblock", ew, col="#c3c4c1", mat="bpave", lift=.12)
    A("sett", [(18.4, -9.35), (28.0, -9.3), (30.5, -15.2), (20.6, -15.2), (15.0, -9.4)], col="#a9adb0", mat="slab", lift=.015); A("sett", [(56.0, -9.75), (68.6, -9.95), (68.8, -16.4), (58.0, -16.4)], col="#aeb1b2", mat="slab", lift=.015)
    A("road", Z.difference(h.used), col="#7d7b77", mat="asph", lift=.0)
    h.kerbed(("wblock", "stone"), ("road",), w=.17, gutter=.0, col="#b4b3ac")
    for s, r in ((13.5, 3.0), (31.5, 2.2), (72.8, 3.0)): h.crossing(*X(s, ec(s)), r)                    # 차가 드나드는 낮은 턱
    for s, t in ((17.4, -10.4), (28.3, -10.6), (57.4, -10.8), (66.9, -11.4)): h.crossing(*X(s, t), 1.5)
    [h.crossing(*X(-34.7, t), 1.7) for t in (10.9, 12.6, 14.4, 16.2, 17.6)]                                 # 옛 보도와 같은 높이로 만나요
    marks(h); h.bake(); HE.street(h); HW.street(h); HE.houses(h); HW.houses(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.13, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, **k); up, dn = np.array(G1.D_) * -1, np.array(G1.D_); ln = lambda f, d, a, b, w=.12, c=WH, **k: LN(line(f, a, b, d), w, c, **k)
    [ln(med, d, -34.5, 86.4, .11, YE) for d in (-.62, -.44, .44, .62)]                                      # 가운데 노란 두 줄씩
    for a, b in ((-34.5, 9.6), (17.6, 69.6), (75.6, 86.4)): [ln(ec, d, a, b, .11, YE) for d in (-.42, -.24)]   # 길가 노란 두 줄
    for a, b in ((-10.5, 13.6), (30.2, 55.4), (69.4, 86.4)): [ln(wc, d, a, b, .11, YE) for d in (.42, .24)]
    for q in ([(13.6, -9.0), (15.6, -9.15), (17.0, -9.55), (18.0, -10.3)], [(28.0, -9.85), (28.9, -9.1), (30.2, -8.95)], [(55.4, -9.4), (56.9, -9.55), (57.9, -10.3), (58.4, -11.4)]): LN(XX(q), .2, YE)
    # 차로 나눔 줄
    for s in np.arange(-33.4, 84, 7.95): ln(med, 3.05, s, min(s + 3.1, 86), .13)
    for s in np.arange(-31.2, 84, 7.95): ln(med, -2.75, s, min(s + 3.1, 86), .13)
    BL = "#5fb8d8"; [ln(med, 6.2, s, s + 3.0, .16, BL) for s in np.arange(10.4, 84, 6.3)]; ln(med, 6.2, -34.5, 8.2, .16, BL); [ln(med, -6.05, s, s + 3.0, .15, BL) for s in np.arange(31.5, 84, 6.3)]
    ln(med, -6.4, -10.5, 10.3, .14); [LN(XX([(s, med(s) - 6.4), (s, wc(s) + .55)]), .14) for s in (-4.9, 10.3)]; [LN(XX([(s, med(s) + 6.2), (s, ec(s) - .55)]), .14) for s in (-20.3, -4.6, 8.2)]
    T = lambda s, t, u, txt, w, hh, c=WH, l=.016: ftext(h, X(s, t), u, txt, w, hh, c, lift=l)
    T(6.5, -7.9, dn, "버스", 1.9, 2.0); T(-.9, 8.9, up, "버스", 1.8, 2.2)
    # 어린이보호구역 시점(남쪽으로 가는 차)·종점(북쪽으로 가는 차)
    for d, u, txt in ((1.75, up, "종점"), (4.7, up, "종점"), (7.9, up, "종점"), (-1.75, dn, "시점"), (-4.6, dn, "시점"), (-7.5, dn, "시점")):
        c = np.array(X(29.1, med(29.1) + d)); q = lambda a, b: Pg([tuple(c + G1.D_ * i * a + G1.E_ * j * b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); P_(q(.85, 1.28), YE, lift=.012); P_(q(.7, 1.13), "#4a4a48", lift=.016); ftext(h, tuple(c), u, txt, 1.9, 1.1, WH, lift=.02)
    for d in (1.7, 4.65): T(32.8, med(33) + d, up, "어린이", 2.5, 2.5); T(36.3, med(36) + d, up, "보호구역", 2.6, 2.6)
    for d in (-1.75,): T(50.9, med(50) + d, dn, "어린이", 2.4, 2.4); T(47.4, med(47) + d, dn, "보호구역", 2.5, 2.4)
    for d in (-4.6,): T(47.7, med(47) + d, dn, "어린이", 2.4, 2.4); T(44.2, med(44) + d, dn, "보호구역", 2.5, 2.4)
    for s, d, u in ((40.3, 1.55, up), (40.3, 4.6, up), (38.4, -1.75, dn), (42.3, -5.0, dn)):                 # 붉은 테 30
        c = np.array(X(s, med(s) + d)); el = lambda a, b: Pg([tuple(c + G1.D_ * a * math.cos(q) + G1.E_ * b * math.sin(q)) for q in np.linspace(0, 6.2, 30)]); P_(el(1.35, 1.2), "#b8434a", lift=.013); P_(el(1.12, .98), "#e4e2dc", lift=.017); ftext(h, tuple(c), u, "30", 1.35, 1.25, "#3a3c40", lift=.021)
    for s, txt, hh in ((40.7, "07:00", 2.3), (44.0, "09:00", 2.3), (47.4, "17:00", 2.3), (50.3, "20:00", 2.3), (54.6, "버스전용", 3.4)): T(s, med(s) + 8.0, up, txt, 2.3, hh)
    for s in (42.4, 48.9): P_(Pg([tuple(np.array(X(s, med(s) + 8.0)) + G1.D_ * a + G1.E_ * b) for a, b in ((-.16, -.45), (.16, -.45), (.16, .45), (-.16, .45))]), WH, lift=.016)
    for s, c in ((58.0, "주"), (60.9, "정"), (63.8, "차"), (66.6, "금"), (69.2, "지")): T(s, med(s) + 8.6, up, c, 1.15, 1.9, YE)
    # 중구청으로 이끄는 분홍 줄(흰 갈매기 무늬), 화살표
    for a, b in ((41.6, 47.6), (49.0, 57.6), (59.0, 66.6), (68.0, 76.0), (77.4, 86.4)):
        ln(med, -7.75, a, b, .55, "#d9a0ab"); [LN([tuple(np.array(X(s, med(s) - 7.75)) + G1.D_ * u + G1.E_ * v) for u, v in ((-.35, -.26), (.2, 0), (-.35, .26))], .16, "#ebe6e2", lift=.018) for s in np.arange(a + 1, b - .5, 2.2)]
    for s in (45.0, 60.5): arrow(h, X(s, med(s) - 4.6 if s < 50 else med(s) - 1.75), dn, 3.4, WH)
    # 배수로 덮개, 무늬 맨홀
    for a, b in ((17.6, 28.2), (57.9, 67.4)): LN(line(wc, a, b, .28, 1.), .34, "#5d5f60", lift=.012)
    for s, t in ((24.5, -8.1), (23.1, -8.2), (22.2, -7.9), (21.1, -7.9), (64.7, -8.9), (63.1, -8.8), (61.6, -8.9)):
        P_(Point(*X(s, t)).buffer(.42), "#5b6a70", lift=.013); P_(Point(*X(s, t)).buffer(.36), "#4b8ab4", lift=.016); P_(Point(*X(s, t)).buffer(.22), "#c9a25a", lift=.019); P_(Point(*X(s, t)).buffer(.13), "#39566a", lift=.022)
    for s, t in ((-23.7, 9.2), (19.7, -8.4), (69.0, 5.6), (35.6, 6.9), (76.0, 6.2)): P_(Point(*X(s, t)).buffer(.42), "#55575a", lift=.012); P_(Point(*X(s, t)).buffer(.33), "#6b6e70", lift=.016)
    # 동쪽 보도: 노란 유도 블록 줄, 짙은 두 줄 띠
    for a, b in ((-33.5, 10.9), (16.2, 70.8), (76.8, 86.4)): LN(line(lambda s: 14.35 - .012 * max(0, s - 20), a, b), .3, "#d2a13c", lift=.128, trim=False)
    for s in np.arange(-32.2, 86, 4.0):
        for d in (0, .62): P_(Pg([X(s + d, ec(s) + .25), X(s + d + .3, ec(s) + .25), X(s + d + 1.2, 15.4), X(s + d + .9, 15.4)]), ("#7d8084", "bpave"), lift=.124, trim=False)
