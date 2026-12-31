"""구역 C5: 청일조계지 경계계단 — 삼국지 벽화거리에서 공자상 마당을 지나 화교점포 앞 네거리까지. (2026-12-28)

자리는 위성사진(1 m 눈금)과 거리사진(2025년 7월)의 각도로 셈했고, 계단의 생김새(낡은 화강석 두세 단 + 돌 깐 참 + 양옆 석등)는 사람들이 찍은 사진을 보고 옮겼어요.
옮기지 않은 것: 전화번호, 세워 둔 차, 현수막 그림. 어림한 것: 층의 수(열한 층)와 한 단 높이, 뒷벽과 지붕, 집 안쪽 마당."""
import sys
from cnkit import *
import paeru_china2 as C2
from chinatown_sights import sage
from figures import sphere, lathe
from walkkit import place
O5, U5, W5 = np.array([209.4, 101.9]), np.array([-.4723, .8814]), np.array([.8814, .4723])      # 계단 축: 위 틈 가운데에서 아래로, 오른손(동·일본) 쪽
T = lambda t, w: tuple((O5 + U5 * t + W5 * w).tolist())
def tw(x, z): v = np.array([x, z]) - O5; return float(v @ U5), float(v @ W5)
ZONE = [(204.1, 101.8), (208.9, 102.2), (211.3, 102.8), (213.2, 105.5), (218.0, 107.6), (215.4, 112.9), (217.4, 114.9), (220.4, 116.8), (225.7, 120.7), (219.8, 130.6), (216.2, 137.7), (220.7, 143.4), (210.8, 160.5), (206.3, 157.9), (206.2, 158.8), (200.8, 168.6), (191.6, 174.4), (186.2, 181.1), (177.0, 174.9), (174.2, 179.6), (161.0, 175.6), (157.0, 184.2), (146.4, 185.6), (140.1, 182.0), (131.2, 177.5), (138.9, 162.8), (143.3, 162.0), (149.9, 150.6), (152.6, 141.3), (161.3, 146.2), (167.6, 132.0), (171.0, 126.4), (174.3, 119.9), (178.6, 121.4), (182.0, 113.6), (184.0, 114.0), (187.9, 115.2), (194.2, 117.6), (198.3, 110.3), (200.4, 107.4), (202.3, 105.7)]
GONE = [([(153.6, 165.9), (140.9, 185.4), (152.3, 193.0), (165.2, 173.4)], [(164, 176, 9.6), (158, 187, 7.9), (146, 178, 8.7), (154, 167, 10.9), (150, 190, 7.0)]), ([(147.6, 166.6), (137.6, 184.2), (145.0, 188.2), (154.4, 170.4)], [(164, 176, 9.6), (158, 187, 7.9), (146, 178, 8.7), (154, 167, 10.9), (150, 190, 7.0)])]                                   # 네거리 남서쪽: 실제로는 나무와 주차장인 자리에 서 있던 옛 어림 건물 둘
YB, YC = 13.38, 20.35                                                            # 맨 아래 길, 동쪽 길과 만나는 넓은 자리
gt = lambda t: float(np.interp(t, [0, 7.5, 12.3, 15, 27.6, 61.7, 66], [26.2, 21.9, 21.75, 21.2, 20.35, 13.5, 13.2]))
CTL = [(*T(t, w), gt(t) + d) for t in (29, 33, 37, 41, 45, 49, 53, 57, 61.5) for w, d in ((-6.4, .05), (6.6, -.25))] + [(*T(t, w), gt(t)) for t, w in ((17, -7.5), (20, -6.5), (24, -5), (17, 4), (21, 5.5), (25, 6), (25, 0), (64, -4), (64, 0), (64, 4), (31, 0), (45, 0), (55, 0))] + [
    (*T(3, -6.4), 24.4), (*T(7, -6.6), 22.7), (*T(11, -6.6), 22.0), (*T(13.6, -3.7), 21.3), (*T(13.6, -5.6), 21.6), (*T(13.6, 3.7), 21.3), (*T(2, 7), 23.4), (*T(8, 7), 22.0), (*T(13, 8), 21.2), (216, 109, 23.6), (213, 118, 21.2), (218, 122, 20.8),
    (207.2, 128.8, 19.75), (211.7, 131.4, 19.25), (217.4, 134.4, 18.75), (209, 135.4, 17.6), (203, 138, 17.0), (214, 146, 16.6), (205, 148, 15.4), (209, 157, 14.6), (199, 153, 14.4), (196, 158, 13.6), (203, 163, 12.9),
    (192, 168.3, 12.45), (200, 172.0, 12.1), (186, 164.6, 12.85), (180, 160.4, 13.2), (175.2, 158, 13.36), (171.4, 156.4, 13.55), (168, 155.0, 13.85), (160, 151, 14.5), (151, 146.8, 15.15), (163, 147.8, 14.25), (170, 151.3, 13.8), (155.5, 144.2, 14.9),
    (173, 162.8, 12.8), (170.6, 168, 11.95), (168, 173, 11.15), (166, 177, 10.5), (178, 167, 12.3), (174, 172.5, 11.35), (176, 176.4, 10.6), (170, 178.6, 10.3), (184, 172, 12.0), (188, 178, 11.4), (165.5, 163, 12.9), (161, 170, 11.75), (155, 158, 13.9), (150, 166, 12.4), (154, 175, 10.5), (157, 181, 9.95), (160.4, 176.6, 10.45), (150, 184, 9.35), (147, 181, 9.4), (147, 158, 13.4), (140, 170, 10.4), (140, 181, 9.0), (135, 177, 8.9),
    (172, 143, 16.4), (166, 140, 16.8), (175, 134, 18.2), (181, 126, 19.6), (184, 120, 20.6), (190, 121, 20.9), (176, 146, 15.9)]
KS = [3, 2, 3, 2, 3, 2, 3, 2, 3, 2, 3]; T0, PITCH, RI = 61.7, 3.1, .17                # 층마다 단 수, 맨 아래 앞줄, 층 간격, 단 높이
def tiers():
    """[(앞줄 t, 뒷줄 t, 앞 높이, 뒤 높이, 단 수)] 아래에서 위로"""
    n = len(KS); up = (YC - YB - RI * sum(KS)) / n; y = YB; out = []
    for i, k in enumerate(KS): t = T0 - PITCH * i; a = y + RI * k; b = a + up; out.append((t, t - PITCH, a, b, k)); y = b
    return out
WR = [(-5.3, 5.2)] * 5 + [(-4.3, 3.6)] * 3 + [(-2.7, 2.7)] * 3                     # 층마다 좌우 끝
def build():
    h = Hand("c5", ZONE, CTL, seed=1884, join="paeru_china5", smooth=.4); W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; TT = tiers(); LV = []
    q4 = lambda t0, t1, w0, w1: Polygon([T(t0, w0), T(t0, w1), T(t1, w1), T(t1, w0)]); pl = lambda t0, y0, t1, y1: [[*T(t0, 0), y0], [*T(t1, 0), y1], [*T(t0, 3), y0]]; CW = 1.8; TR_ = .34
    def terrace(t0, t1, w0, w1, y0, y1, k, step=True):
        """한 층: 앞줄 t0(아래) → 뒷줄 t1, 가운데는 낡은 돌계단이 파고들어요"""
        g = q4(t0, t1, w0, w1).difference(q4(t0 + .1, t0 - TR_ * k + .02, -CW, CW)) if step else q4(t0, t1, w0, w1); h.level(g, pl(t0, y0, t1, y1), fit=False); LV.append((g, t0, t1, w0, w1, y0, y1, k)); return g
    for (t0, t1, a, b, k), (w0, w1) in zip(TT, WR): terrace(t0, t1, w0, w1, a, b, k)
    te = TT[-1][1]; terrace(15.0, 12.3, -2.9, 2.9, 21.24, 21.36, 2); terrace(12.3, 7.4, -4.45, 4.5, 21.87, 21.93, 3)
    # ── 바닥 ──
    LANE, SQ = "#96948d", "#bdb2a3"
    for g, t0, t1, w0, w1, *_ in LV:
        lane = g.intersection(q4(t0, t1, -CW, CW)) if t1 > 14 or t0 < 14 else g; h.add("sett", lane, on=g, lift=.0, col=LANE, mat="bpave"); h.add("wblock", g.difference(lane), on=g, lift=.0, col=SQ, mat="bpave")
    mid = Polygon([T(te + .02, -2.7), T(te + .02, 2.7), T(te, 5.0), (206.4, 131.0), (208.9, 127.2), T(20.4, 6.2), T(15.0, 5.2), T(15.0, -5.0), T(17.4, -7.2), T(24.0, -6.4), T(26.6, -4.6)]); h.add("sett", mid.intersection(q4(te + .1, 14.9, -CW, CW)), col=LANE, mat="bpave"); h.add("wblock", mid, col=SQ, mat="bpave", lift=.0)
    ST_ = Polygon([T(7.5, -4.5), T(7.5, 4.6), T(-.4, 4.6), T(-.4, -4.5)]).intersection(h.Z); h.used = h.used.union(ST_)                      # 큰 돌계단 자리에는 바닥을 깔지 않아요(계단이 바닥이에요)
    h.add("scrub", q4(15.0, 1.0, -9.5, -4.45), lift=.02, col="#8b8a5a"); h.add("scrub", q4(15.0, 12.35, -5.0, -2.9), lift=.02, col="#8b8a5a"); h.add("scrub", q4(15.0, 12.4, 2.9, 5.2), lift=.03, col="#8b8a5a"); h.add("scrub", q4(46.2, 28.0, -5.3, -2.6), lift=.03, col="#87884f"); h.add("scrub", q4(46.2, 28.2, 2.7, 6.3), lift=.03, col="#87884f"); h.add("soil", q4(61.0, 46.2, 5.2, 7.2), lift=.02, col="#a59a86")
    est = Polygon([(206.4, 131.0), (208.9, 127.2), (213.4, 129.6), (219.6, 133.0), (217.0, 137.2), (211.6, 134.0)]); h.add("road", est, col="#8b8984")
    gv = q4(62.0, 33.5, -7.15, -5.3); h.add("sett", gv, col="#a8977c", mat="rubble", lift=.0)
    # 네거리: 북서 붉은 길, 남동 아스팔트, 남서 넓은 돌길, 둘레 보도
    red = Polygon([(171.9, 154.6), (170.9, 157.6), (160.4, 152.6), (149.7, 147.9), (151.2, 144.8), (161.8, 149.5)]); h.add("road", red, col="#a4574a")
    asp = Polygon([(183.4, 163.4), (182.0, 165.9), (192.0, 171.2), (197.4, 174.2), (201.4, 172.6), (193.4, 168.7)]); h.add("road", asp, col="#5f6062")
    nw = Polygon([(152.6, 141.2), (161.3, 146.2), (173.2, 152.0), (174.4, 152.4), T(61.75, -5.3), (171.9, 154.6), (161.8, 149.5), (151.2, 144.8)]); h.add("brickred", nw, lift=.06, col="#a08a80"); ap = Polygon([T(61.75, -5.3), T(61.75, 6.6), (185.6, 160.0), (184.4, 162.6), (171.9, 155.2), (172.2, 153.9)]); h.add("brickred", ap, lift=.05, col="#a08a80")
    h.add("bluish", Polygon([(185.6, 159.9), (191.4, 163.5), (196.2, 166.3), (200.8, 168.7), (201.6, 172.5), (193.4, 168.6), (183.6, 163.3), (184.4, 162.6)]), lift=.07, col="#a9aaa8", mat="slab"); h.add("bluish", Polygon([(181.6, 167.6), (190.9, 173.9), (197.3, 174.3), (192.0, 171.3), (182.0, 166.0)]), lift=.07, col="#a9aaa8", mat="slab")
    e8, d8, o8 = np.array([.847, .532]), np.array([-.532, .847]), np.array([163.5, 181.5]); R8 = lambda a, b, u0, u1: Polygon([tuple(o8 + e8 * p_ + d8 * q_) for p_, q_ in ((a, u0), (b, u0), (b, u1), (a, u1))])      # 비탈길(C6 와 같은 자리): 가운데에서 옆으로 a…b, 오르막 쪽 u0 … 내리막 u1
    h.add("gutter", unary_union([R8(3.35, 3.85, -17.5, 4), R8(-3.95, -3.45, -16.5, 4)]), col="#8a8f92", mat="stucco"); h.add("wblock", unary_union([R8(3.85, 7.6, -15.5, 4), R8(-5.4, -3.95, -15.5, 4)]).difference(Polygon([(181.6, 167.6), (177.1, 174.8), (186, 181), (191, 174)])), col="#bdb6a7", mat="slab", lift=.0); h.add("brickred", R8(5.6, 5.8, -15, 4), lift=.012, col="#8f5a4a")
    sw = Polygon([(172.0, 155.1), (184.4, 162.6), (183.5, 163.4), (182.0, 166.0), (181.5, 167.7), (177.0, 174.9), (174, 180), (160.8, 175.8), (164.3, 168.0), (168.4, 158.8), (170.8, 157.6), (171.8, 154.8)]); h.add("sett", sw, col="#a5a49e", mat="slab"); h.add("scrub", Polygon([(168.2, 158.8), (162.3, 172.1), (161.4, 176.2), (157.4, 184.2), (146.4, 185.6), (140.4, 181.7), (147.7, 167.4), (143.3, 162.0), (149.9, 150.6), (152.0, 151.2), (160.6, 155.3)]), lift=.03, col="#7d7f48"); h.add("conc", h.Z.difference(h.used), lift=.02, col="#a39f94")
    h.kerbed(("brickred", "bluish"), ("road", "sett"), w=.14, gutter=.0, up=.01, col="#b0aea6"); [h.crossing(*q, 1.6) for q in ((174, 156.4), (184, 163), (182, 166), (178, 160))]
    Y, WH = "#d3a92e", "#dddbd3"; h.paint([(183.7, 163.75), (193.4, 169.0), (201.3, 172.9)], Y, .12); h.paint([(182.3, 165.6), (192.1, 170.8), (197.5, 173.8)], Y, .12); h.paint([(170.6, 157.3), (160.4, 152.35), (149.9, 147.6)], WH, .1); h.paint(curve([(182.0, 165.7), (177, 163.2), (173.0, 161.6), (170.6, 164.0), (169.2, 166.4), (165.4, 172.4)], 2), "#d9ad2c", .13); h.paint([(165.4, 172.4), (160.8, 179.8)], "#d9ad2c", .13); h.paint([(177.0, 165.7), (166.1, 183.1)], "#d9ad2c", .13)
    nw_ = np.array([-.905, -.425]); K_ = lambda d, o=0.: tuple(np.array([171.2, 156.1]) + nw_ * d + np.array([.425, -.905]) * o)      # 붉은 길 들머리에서 북서쪽으로 잰 거리
    ftext(h, K_(1.7), nw_, "일방통행", 2.7, 2.1); ftext(h, K_(6.9), nw_, "↑", 1.0, 2.8); ftext(h, K_(10.6), nw_, "30", 2.0, 1.7); ftext(h, K_(13.0), nw_, "천천히", 2.5, 1.7); ftext(h, K_(15.5), nw_, "학교앞", 2.5, 1.9)
    [h.paint(Polygon([K_(18.6 + .02, a), K_(18.6 + .02, a + .3), K_(21.2, a + .3 + .75), K_(21.2, a + .75)]), c_, lift=.016) for a, c_ in ((-1.75, "#e4e2da"), (-1.0, "#d9b233"), (-.25, "#e4e2da"), (.5, "#d9b233"))]
    se_ = np.array([.883, .469]); J_ = lambda d, o=0.: tuple(np.array([182.75, 164.75]) + se_ * d + np.array([-.469, .883]) * o)                                             # 아스팔트 길 들머리에서 남동쪽으로: 진입금지와 가위표 화살
    ftext(h, J_(1.5), se_, "금지", 1.7, 2.1); ftext(h, J_(3.9), se_, "진입", 1.7, 2.1); h.paint(Polygon([J_(5.4, -.08), J_(8.4, -.08), J_(8.4, .08), J_(5.4, .08)]), WH, lift=.016); h.paint(Polygon([J_(8.3, -.4), J_(8.3, .4), J_(9.7, 0)]), WH, lift=.016); [h.paint(LineString([J_(6.2, -.5 * k), J_(7.2, .5 * k)]).buffer(.07, cap_style=2), WH, lift=.018) for k in (1, -1)]
    h.paint(LineString([(161, 147.7), (172.6, 153.4), T(62.6, -4.8), T(62.6, 2.0)]).buffer(.1, cap_style=2), "#a2493c", trim=False, lift=.01)
    for x, z, r in ((179.2, 163.2, .38), (174.9, 160.3, .34), (189.8, 166.3, .36), (205.9, 128.9, .3)): h.paint(Point(x, z).buffer(r), "#5f6163", lift=.012, trim=False); h.paint(Point(x, z).buffer(r * .84).difference(Point(x, z).buffer(r * .70)), "#83857f", lift=.016, trim=False)
    h.paint(Polygon([T(62.0, .4), T(62.0, 3.6), T(62.35, 3.6), T(62.35, .4)]), "#46484a", lift=.012, trim=False)
    h.bake(); stairs(h, LV); top(h); lower(h); hwagyo(h); eastrow(h); bigjp(h); eaststreet(h); garden(h); street(h)
    auto(h, skip=[(170, 141.5), (173, 137), (189.5, 157), (196.5, 159.5), (202, 162.5), (184, 174), (212, 121), (220, 124), (204, 151), (206, 140), (214, 145), (217, 105.5), (223, 112)]); return h

GR, OLD, KC = "#b9b6ae", "#b3a68f", "#c6c3bb"
def lan_cn(h, x, z, y, yaw):
    """중국식 석등: 네모 받침, 무늬 새긴 네모 몸통, 처마가 들린 육각 지붕"""
    m = h.W.G; c, c2 = M("#d2d0c9", "stone"), M("#c2c0b8", "stone"); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); f.box(m, -.34, .34, y - .1, y + .16, -.34, .34, c); f.box(m, -.23, .23, y + .16, y + .3, -.23, .23, c2)
    for a, b, r0, r1 in ((.3, .45, .23, .17), (.45, .7, .17, .22), (.7, .8, .22, .26)): cone_(m, x, z, y + a, r0 * 1.15, r1 * 1.15, b - a, c, n=8)
    f.box(m, -.22, .22, y + .8, y + 1.22, -.22, .22, c); [f.box(h.W.D, -.13, .13, y + .9, y + 1.12, *sorted((s * .22, s * .232)), PL("#aeaca4"), skip="") for s in (-1, 1)]; [h.W.disc(h.W.D, Fr(f.o, f.t * s, f.n * s), 0, y + 1.01, .236, .075, PL("#d9d7d0"), 7) for s in (-1, 1)]
    cone_(m, x, z, y + 1.22, .19, .22, .26, c2, n=6); [h.W.disc(h.W.D, Fr(f.o, f.t * s, f.n * s), 0, y + 1.35, .2, .075, PL("#3c3a37"), 9) for s in (-1, 1)]
    n = 6; P = [(x + .46 * math.cos(2 * math.pi * (k + .5) / n), z + .46 * math.sin(2 * math.pi * (k + .5) / n)) for k in range(n)]; Q = [(x + .13 * math.cos(2 * math.pi * (k + .5) / n), z + .13 * math.sin(2 * math.pi * (k + .5) / n)) for k in range(n)]
    for k in range(n): a, b, p, q = P[k], P[(k + 1) % n], Q[k], Q[(k + 1) % n]; ab = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); A, B, C_ = V(a[0], y + 1.6, a[1]), V(b[0], y + 1.6, b[1]), V(ab[0], y + 1.5, ab[1]); m.tri(A, V(p[0], y + 1.78, p[1]), C_, c); m.tri(C_, V(q[0], y + 1.78, q[1]), B, c); m.tri(C_, V(p[0], y + 1.78, p[1]), V(q[0], y + 1.78, q[1]), c); m.tri(C_, B, V(x, y + 1.44, z), c2); m.tri(A, C_, V(x, y + 1.44, z), c2); m.tri(A, C_, V(p[0], y + 1.78, p[1]), c)
    cone_(m, x, z, y + 1.76, .12, .1, .08, c2, n=8); sphere(m, x, y + 1.92, z, .1, c, seg=8, rings=5); cone_(m, x, z, y + 1.98, .05, .015, .1, c, n=6); h.W.fences.append([round(x, 2), round(z, 2), .34, round(y - .5, 2), round(y + 2, 2)])
def lan_jp(h, x, z, y, yaw):
    """일본식 석등: 연꽃 받침과 둥근 기둥, 육각 불집, 넓게 퍼진 갓과 보주"""
    m = h.W.G; c, c2 = M("#d2d0c9", "stone"), M("#c2c0b8", "stone")
    f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); f.box(m, -.34, .34, y - .1, y + .12, -.34, .34, c); prof = [(.3, .12), (.31, .2), (.2, .3), (.13, .36), (.125, .62), (.15, .66), (.15, .72), (.125, .76), (.13, 1.0), (.24, 1.1), (.31, 1.17), (.31, 1.23)]; lathe(m, x, z, [(r, y + v) for r, v in prof], c, seg=10)
    cone_(m, x, z, y + 1.23, .19, .19, .27, c2, n=6); [h.W.disc(h.W.D, Fr(f.o, f.t * s, f.n * s), 0, y + 1.36, .175, .085, PL("#3c3a37"), 4) for s in (-1, 1)]; lathe(m, x, z, [(.44, y + 1.5), (.46, y + 1.55), (.36, y + 1.64), (.2, y + 1.74), (.1, y + 1.79), (.11, y + 1.83), (.08, y + 1.88)], c, seg=12); sphere(m, x, y + 1.95, z, .09, c, seg=8, rings=5); cone_(m, x, z, y + 2.0, .05, .01, .09, c, n=6); h.W.fences.append([round(x, 2), round(z, 2), .34, round(y - .5, 2), round(y + 2, 2)])
def stairs(h, LV):
    """층층 참의 낡은 돌계단과 턱벽, 양옆 석등"""
    G = h.W.G; yaw = math.atan2(W5[1], W5[0]); CW = 1.8
    for i, (g, t0, t1, w0, w1, y0, y1, k) in enumerate(LV):
        lo = y0 - RI * k; a, b = T(t0, 0), T(t0 - .34 * k, 0); h.flight(a, b, CW * 2, lo, y0 + (y1 - y0) * .34 * k / (t0 - t1) - .0, k, col=OLD, mat="stone", th=.6)
        for ws in ((w0, -CW), (CW, w1)):                                        # 턱벽: 앞면 화강석, 위에 넓은 갓돌
            q = [T(t0 + .02, ws[0]), T(t0 + .02, ws[1])]; h.wall(q, y0 + .03, M(GR, "stone"), y0=lo - .6, th=.36, side=1, capc=KC, capw=.0, caph=.05, step=1.6)
        for w in (-CW, CW): h.wall([T(t0, w), T(t0 - .34 * k, w)][::(1 if w > 0 else -1)], lambda q, y=y0: y + .02, M(GR, "stone"), y0=lo - .5, th=.12, side=1)
        for w in (w0, w1): h.wall([T(t0 - .1, w), T(t1, w)][::(1 if w > 0 else -1)], lambda q, w=w, a=y0, b=y1, L=t0 - t1: (a + (b - a) * q / L if w > 0 else b + (a - b) * q / L) + .1, M(GR, "stone"), y0=min(lo, h.gy(*T(t1, w * 1.1))) - .7, th=.22, side=1, capc=KC, capw=.0, caph=.04)
        if 0 < i < 11 or i == 12: yl = y0 + .07; d = 2.25 if i < 11 else 2.5; lan_cn(h, *T(t0 - .5, -d), yl, yaw); lan_jp(h, *T(t0 - .5, d), yl, yaw)
def top(h):
    """맨 위: 난간 사이 틈으로 내려오는 넓은 돌계단, 공자상 마당"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; y0, y1 = 21.93, 26.02; n = 24; TR = 6.9 / n; st = M("#b5ab98", "stone"); fr = Fr(np.array(T(7.4, .025)), W5 * -1 * -1, U5 * -1); ye = 26.36; edge = LineString([(204.1, 101.9), (208.6, 102.05), (211.4, 102.6), (213.4, 104.6)])
    def wmin(t):                                                               # 길 옹벽에 닿는 자리(비스듬한 길 때문에 서쪽은 일찍 끝나요)
        w = 4.475
        for u in np.arange(-4.475, 4.5, .1):
            x, z = T(t, u + .025)
            if z > np.interp(x, [204.1, 208.6, 211.4, 213.4], [102.05, 102.2, 102.75, 104.6]): return u
        return w
    h.flights.append(Polygon([T(7.4, -4.45), T(7.4, 4.5), T(-.3, 4.5), T(-.3, -4.45)]))
    for k in range(n):
        ta = 7.4 - TR * k; tb = 7.4 - TR * (k + 1) - .02; w0 = -4.475 if ta > 2.8 else max(-4.475, wmin(tb)); yy = y0 + (y1 - y0) * (k + 1) / n; fr.box(G, w0, 4.475, y0 - .5 + (y1 - y0) * k / n - .3, yy, TR * k, TR * (k + 1) + .02 if k < n - 1 else 8.2, st)
    for w, s in ((-4.55, 1), (4.6, -1)): L = [T(7.5, w), T(.6 if w > 0 else 2.3, w)]; h.wall(L[::s], lambda q, s=s: (lambda t: float(np.interp(t, [0, 7.5], [26.35, 22.25])))(7.5 - q if s > 0 else (.6 if w > 0 else 2.3) + q) + .12, M(GR, "stone"), y0=21.0, th=.3, side=-1 if s > 0 else -1, capc=KC, capw=.02, caph=.06)
    # 난간 아래 옹벽과 틈의 두 단
    for a, b in (((204.1, 101.98), (208.55, 102.12)), ((210.35, 102.4), (213.3, 104.5))): h.wall([a, b][::-1], ye + .02, M(GR, "stone"), y0=22.6, th=.3, side=-1, capc=KC, capw=.03, caph=.06)
    f2 = Fr((209.45, 102.25), np.array([.97, .24]), np.array([-.24, .97])); f2.box(G, -.95, .95, 25.4, 26.19, .1, .95, M(OLD, "stone")); f2.box(G, -.95, .95, 25.4, 26.33, -.35, .42, M(OLD, "stone"))
    # 공자상: 검은 돌 좌대(1.9 m 네모), 구름 발판, 두 손을 모은 상 — 아래쪽을 봐요
    c = np.array(T(9.3, 0)); y = h.gy(*c); K_, L = Mesh(), Mesh(); yaw = math.atan2(U5[0], U5[1]); blk = PL("#25282b"); K_.box((0, -.2, 0), (2.7, .34, 2.7), M("#b9b6ae", "stone")); s0, s1 = .98, .9; A = [V(-s0, .14, s0), V(s0, .14, s0), V(s0, .14, -s0), V(-s0, .14, -s0)]; B = [V(-s1, 1.62, s1), V(s1, 1.62, s1), V(s1, 1.62, -s1), V(-s1, 1.62, -s1)]; [K_.quad(A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i], blk) for i in range(4)]; K_.quad(*B, PL("#33373a"))
    for i in range(4):
        p, q, r_, s = A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]; o = np.cross(q - p, s - p); o = o / np.linalg.norm(o) * .008
        for k in (1, 2): L.beam(p + (q - p) * k / 3 + o, s + (r_ - s) * k / 3 + o, .012, .012, PL("#5d6265"))
        L.beam(p + (s - p) * .5 + o, q + (r_ - q) * .5 + o, .012, .012, PL("#5d6265"))
    ston = PL("#cfcabd"); [sphere(K_, .68 * math.cos(t) * .95, 1.72, .56 * math.sin(t), .17, ston, seg=8, rings=5, sy=.75) for t in np.arange(12) * math.pi / 6]; K_.cyl((0, 0), .62, .55, 1.6, 1.82, ston, seg=14); st_ = Mesh(); sage(st_); st_.c = [M([min(1, v * 1.0) for v in q[:3]], "plain") for q in st_.c]; place(L, st_, 0, 1.78, 0, 0, scale=.95); K_.cyl((0, 0), .48, .4, 1.78, 3.9, ston, seg=10); place(G, K_, c[0], y, c[1], yaw); place(D, L, c[0], y, c[1], yaw)
    f = Fr(c, W5 * -1 * -1, U5); f = Fr(c, np.array([-U5[1], U5[0]]) * -1, U5); W.sign(f, 0, y + 1.1, .955, 1.0, .5, "孔子", ("#25282b", "#eceae4"), bare=True); W.sign(f, 0, y + .62, .97, .8, .1, "중국 칭다오시 스난구 기증", ("#25282b", "#a9a9a4"), bare=True); p = [T(9.3 + a, b) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; W.fences += [[*(round(float(v), 2) for v in (*p[i], *p[(i + 1) % 4])), round(y - .5, 2), round(y + 3, 2)] for i in range(4)]
    # 동쪽: 기와 얹은 벽돌담과 붉은 문 / 서쪽: 돌 화단과 단풍
    br = M("#9a5a40", "brick"); E = [(213.3, 104.9), T(3.5, 5.0), T(7.6, 5.0), T(12.6, 5.6), T(16.5, 6.4)]; LE = LineString(E); base = lambda q: h.gy(*LE.interpolate(min(q, LE.length)).coords[0]); stp = [float(v) for v in np.linspace(0, LE.length, 9)]
    for a, b in zip(stp, stp[1:]):
        P, Q = (np.array(LE.interpolate(v).coords[0]) for v in (a, b)); yt = max(base(a), base(b), float(np.interp((a + b) / 2, [0, 3, 8, LE.length], [26.4, 24.6, 22.4, 21.4]))) + 1.75; h.wall([tuple(P), tuple(Q)], yt, br, y0=yt - 4.2, th=.24, side=1); t = (Q - P) / np.linalg.norm(Q - P); n = np.array([-t[1], t[0]]); fw = Fr((P + Q) / 2 + np.array([t[1], -t[0]]) * .12, t, n); L_ = np.linalg.norm(Q - P); [fw.quad(G, [(-L_ / 2, yt - .02, s * .42), (L_ / 2, yt - .02, s * .42), (L_ / 2, yt + .28, 0), (-L_ / 2, yt + .28, 0)][::s], TILE_("#6b665e")) for s in (1, -1)]; [fw.box(D, u - .055, u + .055, yt - .06, yt + .06, .38, .46, PL("#7d786e"), skip="") for u in np.arange(-L_ / 2 + .1, L_ / 2, .26)]; fw.box(D, -L_ / 2, L_ / 2, yt + .24, yt + .36, -.07, .07, PL("#57534c"), skip="")
    f = Fr(T(9.4, 5.08), U5 * -1, W5 * -1); y = h.gy(*T(9.4, 4.4)); f.box(G, -.95, .95, y - .3, y + 2.2, -.1, .1, PL("#7a1f22")); [f.box(D, *q, .1, .13, PL("#a52a2e")) for q in ((-.9, -.03, y + .1, y + 2.05), (.03, .9, y + .1, y + 2.05))]; [W.disc(D, f, u, y + 1.1, .14, .07, PL("#c9a23a"), 9) for u in (-.14, .14)]; pent(h, f, -1.3, 1.3, y + 2.3, .6, .4, "#5f5b54", under="#5a2a22", lift=.12, ends="#7d786e", z=.0); f.box(G, -1.35, 1.35, y + 2.2, y + 2.72, -.35, .0, M("#5f5b54", "tiles"))
    rg = np.random.default_rng(8)
    for t in np.arange(8.2, 14.6, .62): q = np.array(T(t, -4.75 + rg.uniform(-.1, .12))); a_ = rg.uniform(0, 3); rock_(G, q, rg.uniform(.26, .42), rg.uniform(.22, .32), h.gy(*q) - .3, h.gy(*T(t, -4.2)) + rg.uniform(.2, .5), a_, rg)
    [h.tree(*T(t, w), hh, k) for t, w, hh, k in ((8.8, -6.2, 5.2, "redmaple"), (12.6, -5.8, 5.6, "maple"), (5.2, -6.5, 5.0, "maple"), (14.6, 4.0, 5.4, "redmaple"), (18.4, 4.6, 4.6, "redmaple"), (13.6, -4.6, 4.8, "redmaple"))]; h.shrubs([T(t, w) for t, w in ((9.6, -5.4), (10.8, -5.6), (11.8, -5.2), (13.2, -5.4), (14.2, -5.4), (13.4, 3.7), (14.6, 3.6), (7.4, -5.7), (6.4, -5.8))], (.4, .65))
    x, z = T(14.7, -3.6); C2_ = PL("#26282a"); lampj(h, x, z)
def rock_(m, c, w, d, y0, y1, a, rg):
    f = Fr(c, np.array([math.cos(a), math.sin(a)])); B = [(-w, -d * rg.uniform(.7, 1)), (w, -d), (w * rg.uniform(.7, 1), d), (-w, d)]; ym = y0 + (y1 - y0) * .7; c_ = M(shade(H(("#a09a90", "#8d8880", "#b0a89a")[rg.integers(3)]), rg.uniform(0, .12)), "stone"); P0, P1, P2 = [f.p(a_, y0, b_) for a_, b_ in B], [f.p(a_, ym, b_) for a_, b_ in B], [f.p(a_ * .68, y1 - rg.uniform(0, .06), b_ * .68) for a_, b_ in B]
    for i in range(4): j = (i + 1) % 4; m.quad(P0[j], P0[i], P1[i], P1[j], c_); m.quad(P1[j], P1[i], P2[i], P2[j], c_)
    m.quad(P2[3], P2[2], P2[1], P2[0], c_)
def lampj(h, x, z, hh=3.3):
    """검은 네모 갓 등주"""
    D = h.W.D; y = h.gy(x, z); k = PL("#2a2c2d"); f = Fr((x, z), W5); f.box(D, -.07, .07, y - .2, y + hh, -.07, .07, k, skip=""); f.box(D, -.13, .13, y - .1, y + .5, -.13, .13, k, skip=""); f.box(D, -.05, .75, y + hh - .1, y + hh - .02, -.03, .03, k, skip=""); q = f.uv(.58, 0); g = Fr(q, W5); g.box(D, -.14, .14, y + hh - .55, y + hh - .2, -.14, .14, PL("#efe8d2"), skip=""); [g.box(D, a * .15 - .015, a * .15 + .015, y + hh - .58, y + hh - .16, b * .15 - .015, b * .15 + .015, k, skip="") for a in (-1, 1) for b in (-1, 1)]; g.box(D, -.24, .24, y + hh - .18, y + hh - .12, -.24, .24, k, skip=""); h.W.lamps.append([round(q[0], 2), round(y + hh - .38, 2), round(q[1], 2)]); h.W.fences.append([round(x, 2), round(z, 2), .2, round(y - .5, 2), round(y + 3, 2)])
def slabinfo(h, x, z, w, dirn, hh=.75, dep=.5):
    """비스듬한 검은 돌 안내판"""
    G = h.W.G; y = h.gy(x, z); n = np.array(dirn, float); f = Fr((x, z), np.array([-n[1], n[0]]) * -1, n); a = w / 2; bl = PL("#26282b"); f.box(G, -a, a, y - .1, y + hh * .45, -dep / 2, dep / 2, M("#8f8e8a", "stone")); f.quad(G, [(-a, y + hh * .45, dep / 2), (a, y + hh * .45, dep / 2), (a, y + hh, -dep / 2), (-a, y + hh, -dep / 2)], bl); [f.quad(G, [(s * a, y + hh * .45, dep / 2), (s * a, y + hh * .45, -dep / 2), (s * a, y + hh, -dep / 2), (s * a, y + hh, -dep / 2)][::s], bl) for s in (1, -1)]; f.quad(G, [(a, y + hh * .45, -dep / 2), (-a, y + hh * .45, -dep / 2), (-a, y + hh, -dep / 2), (a, y + hh, -dep / 2)], bl)
    e = lambda u, v: f.p(u * a, y + hh * (.45 + .55 * v) + .012, dep / 2 - dep * v); [h.W.D.quad(e(-.85, v), e(.85 - .3 * (k == 5), v), e(.85 - .3 * (k == 5), v + .035), e(-.85, v + .035), PL("#a9adb0")) for k, v in enumerate(np.linspace(.12, .7, 6))]; h.W.D.quad(e(-.85, .82), e(-.1, .82), e(-.1, .9), e(-.85, .9), PL("#dcdedf")); h.W.fences.append([round(x, 2), round(z, 2), .55, round(y - .5, 2), round(y + 1.2, 2)])

def lower(h):
    """아래쪽 층의 화단·안내석·나무, 자갈 박은 옛 계단길과 담"""
    W, G, D, R = h.W, h.W.G, h.W.D, h.R; bed = lambda t0, t1, w0, w1: [T(t0, w0), T(t0, w1), T(t1, w1), T(t1, w0)]
    for t0, t1, w0, w1, col in ((60.9, 58.7, -5.0, -2.75, "#a8937a"), (57.7, 55.7, -5.0, -2.75, "#8d9a58"), (60.6, 58.8, 3.0, 5.0, "#6f8240"), (54.7, 52.6, 2.9, 5.0, "#7d8a4c"), (51.5, 49.6, -5.0, -2.9, "#7d8a4c")):
        P = bed(t0, t1, w0, w1); y = max(h.gy(*q) for q in P) + .12; cap(G, Polygon(P), y + .03, M(col, "turf" if col != "#a8937a" else "stucco")); [h.wall([P[(i + 1) % 4], P[i]], y + .06, M(GR, "stone"), y0=y - .7, th=.14, side=-1, capc=KC, capw=.0, caph=.05) for i in range(4)]
        if col != "#a8937a": [bush_mark(D, *(lambda q: (q[0], y + .3, q[1]))(T(R.u(t1 + .4, t0 - .4), R.u(w0 + .4, w1 - .4))), R.u(.32, .5), "shrub", .9) for _ in range(5)]
    slabinfo(h, *T(60.2, -4.0), 1.1, U5); slabinfo(h, *T(60.9, 5.9), 1.9, U5, .85, .7); lampj(h, *T(60.0, -2.5)); lampj(h, *T(57.4, 3.3)); lampj(h, *T(48.2, -2.9)); lampj(h, *T(34.4, 2.5)); lampj(h, *T(27.0, -3.4))
    # 옛 자갈 계단길의 가로 턱
    for t in np.arange(61.0, 34.0, -1.55): a, b = T(t, -7.1), T(t, -5.38); g0 = h.gy(*T(t + .3, -6.2)); f = Fr((np.array(a) + b) / 2, W5, U5); f.box(G, -.86, .86, g0 - .3, g0 + .13, -.12, .14, M("#9b8a70", "rubble"))
    # 담(화교점포 옆 마당): 시멘트 담 위에 구멍벽돌
    L = [T(33.2, -7.45), T(44.0, -7.5), T(58.6, -7.55)]; LL = LineString(L); n = 12; cm = M("#b1aca2", "stucco")
    for i in range(n): a, b = (np.array(LL.interpolate(LL.length * (i + e) / n).coords[0]) for e in (0, 1)); y = max(h.gy(*(a + W5 * .4)), h.gy(*(b + W5 * .4))); h.wall([tuple(a), tuple(b)], y + 1.75, cm, y0=y - 1.4, th=.2, side=1, capc="#8f8a82", capw=.02, caph=.05); f = Fr((a + b) / 2, (b - a) / np.linalg.norm(b - a) * -1, W5); l = np.linalg.norm(b - a) / 2; i % 2 and [f.box(D, u - .09, u + .09, y + 1.78, y + 1.94, -.18, -.02, M("#7a4e40", "brick"), skip="") for u in np.arange(-l + .1, l, .22)]
    vines(h, [tuple(np.array(LL.interpolate(s).coords[0]) + W5 * .14) for s in np.linspace(3, 13, 8)], lambda q: h.gy(*(np.array(LL.interpolate(3 + q).coords[0]) + W5 * .4)) + 1.9, lambda q: 1.0 + .5 * math.sin(q) ** 2, .7, (.34, .5), seed=12)
    # 가운데 층 양옆 화단의 나무(은행나무·느티나무·단풍)와 덤불
    [h.tree(*T(t, w), hh, k) for t, w, hh, k in ((38.4, 5.6, 11.5, "ginkgo"), (44.6, 6.6, 10.5, "ginkgo"), (30.6, 6.2, 9.5, "ginkgo"), (30.4, -5.2, 5.6, "redmaple"), (27.8, -6.4, 5.8, "redmaple"), (41.6, -5.2, 5.6, "zelkova"), (34.2, -5.2, 5.0, "maple"), (45.2, -5.0, 4.6, "zelkova"))]
    for t in np.arange(29, 45.5, 1.15): h.shrubs([T(t, (3.3 if t < 36.5 else 4.2) + .5 * R.u()), T(t + .4, -(3.4 if t < 36.5 else 4.9) - .4 * R.u())], (.4, .7))
    h.wall([T(47.0, 5.45), T(37.0, 5.0), T(28.2, 6.6)], lambda q: h.gy(*T(47.0 - q, 6.2)) + .35, M(GR, "stone"), th=.2, side=-1, capc=KC, capw=.0, caph=.05)
    for t, w in ((58.6, 5.7), (57.7, 5.8), (56.8, 5.7), (55.9, 5.85)): q = T(t, w); g = h.gy(*q); cone_(D, *q, g, .2, .27, .34, PL(R.pick(("#4a4f6a", "#6a3a30", "#7a4a36"))), n=9); bush_mark(D, q[0], g + .62, q[1], .36, "shrub", 1.3)

def arched(h, fr, x, y, w, hh, col="#1d2024", door=False, tr="#5f1722"):
    """활꼴 위를 가진 검은 창·문"""
    D = h.W.D; c = PL(col); r = .22 * w; n = 8; X = np.linspace(-w / 2, w / 2, n + 1); Yt = [y + hh - r + r * math.sqrt(max(0, 1 - (2 * u / w) ** 2)) for u in X]; [fr.quad(D, [(x + X[i], y, .03), (x + X[i + 1], y, .03), (x + X[i + 1], Yt[i + 1], .03), (x + X[i], Yt[i], .03)], c) for i in range(n)]; [D.beam(fr.p(x + X[i], Yt[i] + .03, .04), fr.p(x + X[i + 1], Yt[i + 1] + .03, .04), .08, .06, PL(tr)) for i in range(n)]
    for u in (-w / 4, 0, w / 4) if not door else (0,): fr.box(D, x + u - .02, x + u + .02, y, y + hh - r * .2, .03, .06, PL("#3a3f45"))
    [fr.box(D, x - w / 2, x + w / 2, y + v - .02, y + v + .02, .03, .06, PL("#3a3f45")) for v in ((hh * .33, hh * .62) if not door else (hh * .4,))]
def hwagyo(h):
    """화교 점포 건물(1930년대 2층): 붉은 벽과 흰 밑단, 활꼴 검은 창과 문 다섯, 초록 나무 발코니와 격자 아치, 잿빛 기와 박공"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; p = Polygon([(178.2, 141.1), (166.8, 135.5), (161.6, 146.1), (173.1, 151.9)]); y0, yb, ye = 14.0, 17.45, 20.6; rd, wh, gn, gd = M("#9e2436", "stucco"), M("#d9d7d0", "stucco"), PL("#37603f"), PL("#2a4a32"); r = ring_cw(p)
    for i in range(4):
        fr, L, a, b = face(r, i); S = fr.n[1] > .8; F.quad(a, b, y0 - 1.6, y0 + .95, wh, 0, seed=2); F.quad(a, b, y0 + .95, ye + .1, rd if S else wh, 0, seed=3)
        if S:
            for x, k in ((-5.3, 0), (-2.7, 1), (-.7, 0), (1.7, 1), (4.6, 0)): arched(h, fr, x, y0 + (.95 if not k else .12), 1.15 if not k else 1.25, 1.55 if not k else 2.45, door=bool(k)); k and fr.box(G, x - .85, x + .85, y0 - .5, y0 + .08, .0, .55, M("#b9b2a4", "stone"))
            [fr.box(D, u - .02, u + .02, y0 + 3.0, y0 + 3.06, .0, .05, PL("#c9a24a")) for u in np.arange(-1.6, 1.7, .22)]; e = 1.25; fr.box(G, -L / 2, L / 2, yb - .1, yb + .05, .0, e, gd, top=M("#4a6a4a", "hwood"), skip=""); fr.box(D, -L / 2, L / 2, yb - .34, yb - .1, e - .12, e, gn, skip=""); xs = np.linspace(-L / 2 + .08, L / 2 - .08, 5)
            for x in xs: fr.box(D, x - .08, x + .08, yb, ye - .1, e - .16, e, gn, skip=""); D.beam(fr.p(x, yb - 1.0, .06), fr.p(x, yb - .15, e - .2), .1, .1, gd)
            for x in (xs[0], xs[-1]): fr.box(G, x - .1, x + .1, h.gy(*fr.uv(x, e)) - .2, yb - .1, e - .2, e, gn, skip="")
            fr.box(D, -L / 2, L / 2, yb + .92, yb + 1.0, e - .12, e - .02, gn, skip=""); fr.box(D, -L / 2, L / 2, yb + .16, yb + .22, e - .1, e - .04, gn, skip=""); [fr.box(D, u - .035, u + .035, yb + .2, yb + .94, e - .09, e - .05, gn, skip="bdt") for u in np.arange(-L / 2 + .2, L / 2 - .1, .19)]
            for x0, x1 in zip(xs, xs[1:]):                                         # 격자 아치
                n = 10; X = np.linspace(x0 + .08, x1 - .08, n + 1); C_ = [ye - .22 - .62 * (abs(2 * j / n - 1) ** 1.8) for j in range(n + 1)]; [D.beam(fr.p(X[j], C_[j], e - .08), fr.p(X[j + 1], C_[j + 1], e - .08), .06, .07, gn) for j in range(n)]; [D.beam(fr.p(u, ye - .12, e - .08), fr.p(u + s * .42, max(ye - .54, float(np.interp(u + s * .42, X, C_))), e - .08), .02, .025, gn) for s in (1, -1) for u in np.arange(X[0] + (.42 if s < 0 else 0), X[-1] - (.42 if s > 0 else 0), .2) if float(np.interp(u + s * .42, X, C_)) < ye - .3]
            fr.box(D, -L / 2, L / 2, ye - .16, ye - .04, e - .16, e, gn, skip=""); [(F.quad(fr.uv(x - .5, .03), fr.uv(x + .5, .03), yb + (.1 if k else .75), yb + 2.3, M("#5a6670", "plain"), "glass" if not k else "door", n=2, ch=1.6, seed=4 + int(x), sash="black"), fr.box(D, x - .58, x + .58, yb + 2.3, yb + 2.4, .0, .07, PL("#24272a"))) for x, k in ((-5.2, 0), (-2.7, 1), (-.4, 0), (2.0, 1), (4.7, 0))]; [fr.quad(D, [(s * L / 2, yb + v0, 0), (s * L / 2, yb + v0, e), (s * L / 2, yb + v1, e), (s * L / 2, yb + v1, 0)][::s], gn) for s in (1, -1) for v0, v1 in ((.16, .24), (.9, 1.0))]; [fr.box(D, s * L / 2 - .02, s * L / 2 + .02, yb + .2, yb + .94, v - .03, v + .03, gn, skip="dt") for s in (1, -1) for v in np.arange(.15, e - .1, .2)]
        elif fr.n[0] > .7:                                                       # 계단 쪽 흰 박공벽: 검은 나무 덧창
            for x, y, w, hh in ((-2.6, 4.1, .8, 1.2), (1.2, 4.2, .7, 1.0), (-2.2, 1.3, .9, 1.2), (.2, .9, .8, 1.1)): fr.box(D, x - w / 2 - .06, x + w / 2 + .06, y0 + y - .06, y0 + y + hh + .06, .0, .06, PL("#23272a")); F.quad(fr.uv(x - w / 2, .07), fr.uv(x + w / 2, .07), y0 + y, y0 + y + hh, M("#3c4650", "plain"), "glass", n=2, ch=hh, seed=5, sash="black"); fr.quad(D, [(x - w / 2 - .15, y0 + y + hh + .1, .4), (x + w / 2 + .15, y0 + y + hh + .1, .4), (x + w / 2 + .15, y0 + y + hh + .35, .02), (x - w / 2 - .15, y0 + y + hh + .35, .02)], PL("#2a2e31"))
            cone_(D, *fr.uv(-L / 2 + .3, .1), y0 - .2, .05, .05, ye - y0, PL("#24272a"), n=7); fr.box(D, -L / 2 + .9, -L / 2 + 1.4, y0 + 1.3, y0 + 1.9, .02, .2, PL("#8d9496"))
    # 박공지붕(용마루는 길과 나란히), 앞 처마는 발코니까지
    f0 = next(face(r, i) for i in range(4) if face(r, i)[0].n[1] > .8); fr, L = f0[0], f0[1]; dp = 11.9; t = TILE_("#4d5258"); a, b = -L / 2 - .3, L / 2 + .3; zr = -dp / 2 + .3; yr = ye + 3.0; zf = 1.65; yf = ye - .1; fr.quad(G, [(a, yf, zf), (b, yf, zf), (b, yr, zr), (a, yr, zr)], t); fr.quad(G, [(b, ye - .15, -dp - .4), (a, ye - .15, -dp - .4), (a, yr, zr), (b, yr, zr)], shade(t, .1)); fr.box(G, a, b, yr - .05, yr + .2, zr - .15, zr + .15, shade(t, .2)); fr.quad(G, [(b, yf - .08, zf - .02), (a, yf - .08, zf - .02), (a, yf + .9, .0), (b, yf + .9, .0)], M("#3a4a3c", "wood")); fr.box(D, a, b, yf - .2, yf, zf - .06, zf + .04, PL("#2f3338"), skip="")
    for s in (1, -1): x = s * L / 2; G.quad(*[fr.p(*q) for q in [(x, ye, 0), (x, ye, -dp), (x, yr - .1, zr), (x, yr - .1, zr)][::(1 if s > 0 else -1)]], wh); [D.beam(fr.p(s * (L / 2 + .28), y_, z_), fr.p(s * (L / 2 + .28), yr + .08, zr), .14, .2, PL("#33383d")) for y_, z_ in ((yf + .06, zf), (ye - .06, -dp - .4))]; fr.box(D, s * (L / 2 + .2) - .12, s * (L / 2 + .2) + .12, yr + .15, yr + .5, zr - .14, zr + .14, PL("#33383d"), skip="")
    W.raster.append((np.array(p.exterior.coords), ye)); W.inside[len(W.raster) - 1] = y0
    # 앞: 분홍 안내 화분, 난간과 덤불, 30 표지
    f = Fr((173.9, 152.75), np.array([.89, .46]), np.array([-.46, .89])); y = h.gy(173.9, 153.2); f.box(G, -.75, .75, y - .1, y + .72, -.35, .2, PL("#b8465e")); [f.box(D, -.55, .55 - .3 * (k == 2), y + .55 - .1 * k, y + .57 - .1 * k, .2, .21, PL("#e3c9cf"), skip="b") for k in range(3)]; h.rail([(173.6, 152.0), (175.6, 151.2), T(58.7, -7.5)], .95, "#a9afb1", 1.2, 3, .03, block=False); [bush_mark(D, x, h.gy(x, z) + v, z, q, "shrub", 1.1) for x, z, v, q in ((174.4, 151.7, .5, .5), (175.2, 151.2, .6, .55), (175.0, 152.0, .4, .45), (175.9, 150.4, .6, .5), (176.2, 149.4, .5, .5))]
    g = h.gy(169.3, 152.3); cone_(D, 169.3, 152.3, g - .1, .035, .035, 2.5, PL("#b9bec1"), n=8); f = Fr((169.3, 152.3), np.array([.89, .46]), np.array([-.46, .89])); [W.disc(D, Fr(f.o, f.t * s, f.n * s), 0, g + 2.45, .04 + .004 * k, rr, PL(c), 22) for s in (1, -1) for k, (rr, c) in enumerate(((.34, "#d8262e"), (.26, "#f2f2ee")))]; W.sign(f, 0, g + 2.45, .055, .34, .28, "30", ("#f2f2ee", "#1a1a1a"), bare=True); W.fences.append([169.3, 152.3, .1, round(g - .5, 2), round(g + 2, 2)])

def eastrow(h):
    """네거리 동쪽 줄: 갈색 비늘판 2층집(나무 발코니·붉은 차양·좌판), 시멘트 2층, 흰 벽돌 단층"""
    W, G, D, F, R = h.W, h.W.G, h.W.D, h.W.F, h.R; wd = M("#5b3a2c", "hwood"); p = Polygon([(197.3, 153.4), (192.2, 150.8), (185.7, 159.8), (191.5, 163.4)]); y0, y2, ye = 12.95, 16.0, 18.5; r = ring_cw(p); bw = PL("#4a2d22")
    for i in range(4):
        fr, L, a, b = face(r, i); S = fr.n[1] > .7; F.quad(a, b, y0 - 1.2, y0 + .1, M("#8f8a80", "stone"), 0); F.quad(a, b, y0 + .1, ye, wd, 0, seed=3); [fr.box(D, -L / 2, L / 2, v, v + .02, .0, .03, PL("#3f271e"), skip="b") for v in np.arange(y0 + .4, ye, .24)]
        if S:
            e = 1.0; fr.box(G, -L / 2, L / 2, y2 - .12, y2, .0, e, wd, skip=""); [fr.box(D, u - .05, u + .05, y2, y2 + .85, e - .06, e - .02, PL("#6a4838"), skip="bd") for u in np.arange(-L / 2 + .1, L / 2, .17)]; fr.box(D, -L / 2, L / 2, y2 + .82, y2 + .92, e - .1, e + .02, bw, skip=""); [fr.box(D, u - .06, u + .06, y2, ye, e - .12, e, bw, skip="") for u in np.linspace(-L / 2 + .06, L / 2 - .06, 4)]; F.quad(fr.uv(-L / 2 + .5, .04), fr.uv(L / 2 - .5, .04), y2 + .5, y2 + 2.0, M("#6f9a94", "plain"), "glass", n=5, ch=1.5, seed=4, sash="brown"); F.quad(fr.uv(-L / 2 + .3, .04), fr.uv(L / 2 - .3, .04), y0 + .1, y0 + 2.3, M("#3a2c26", "plain"), "shop", n=5, ch=2.2, seed=6, sash=1 + 8 * 6, opt=5); glow(h, fr, 0, y0 + 1.9); awn(D, fr, -L / 2 - .1, L / 2 - .2, y0 + 2.75, 2.6, .65, ("#a3304a",)); board(h, fr, 1.4, y2 + .35, 1.3, .62, "", "#efe3c2", "#3a2a20", d=.12, z=1.02, frame="#c9861f"); fr.quad(D, [(L / 2 - .6, y0 + 2.6, 2.4), (L / 2 + .7, y0 + 2.5, 2.2), (L / 2 + .7, y0 + 2.9, .5), (L / 2 - .6, y0 + 2.9, .5)], PL("#ecebe6")); yw = math.atan2(fr.t[1], fr.t[0]); stall(h, *fr.uv(-1.2, 1.9), yw, 3.4, 1.1, .75, "#b85a7a", goods=("#c9a04a", "#6a7ab0", "#b8442e", "#d9d3c6", "#5a8a6a")); stall(h, *fr.uv(2.2, 1.7), yw, 1.6, .9, .7, "#4a8a9a", goods=("#c9a04a", "#b8442e", "#e6ddc8")); q = fr.uv(-3.4, 2.4); g = h.gy(*q); cone_(D, *q, g, .025, .025, 2.3, PL("#c9c9c4"), n=6); [D.tri(V(q[0], g + 2.45, q[1]), V(q[0] + 1.3 * math.cos(a1), g + 2.1, q[1] + 1.3 * math.sin(a1)), V(q[0] + 1.3 * math.cos(a0), g + 2.1, q[1] + 1.3 * math.sin(a0)), PL("#e6b8c0" if k % 2 else "#d8707f")) for k, (a0, a1) in enumerate((k * math.pi / 4, (k + 1) * math.pi / 4) for k in range(8))]; lanterns(h, fr, (-L / 2 + .3,), y0 + 3.0, 1.6, r=.24)
        elif fr.n[0] < -.7:                                                     # 계단 쪽: 낮은 툇마루와 엇살 밑가림, 흰 현수막
            g = [h.gy(*fr.uv(u, .6)) for u in (-L / 2, L / 2)]; yd = y0 + .75; u0, u1 = L / 2 - 4.6, L / 2; fr.box(G, u0, u1, yd - .1, yd, .0, 1.3, M("#6a4a3a", "hwood"), skip=""); [D.beam(fr.p(u, min(g) - .2, 1.28), fr.p(u + s * .5, yd - .1, 1.28), .02, .035, PL("#a5663f")) for s in (1, -1) for u in np.arange(u0 + .5, u1 - .4, .16)]; [fr.box(D, u - .04, u + .04, yd, yd + .9, 1.22, 1.3, PL("#6a4a3a"), skip="") for u in np.linspace(u0, u1, 5)]; [fr.box(D, u0, u1, yd + v - .035, yd + v + .035, 1.23, 1.29, PL("#7a5644"), skip="") for v in (.35, .62, .9)]; fr.box(D, -.6, 1.2, y0 + 1.0, y0 + 2.7, .04, .07, PL("#ecebe5")); win(h, fr, -2.8, y0 + 1.1, 1.2, 1.1, 2, "#5a3a2c"); W.fences.append([*(round(float(v), 2) for v in (*fr.uv(u0, 1.3), *fr.uv(u1, 1.3))), round(y0 - 1.5, 2), round(yd + 1, 2)])
    c, t, L, Wd = obb(p); W.tile_roof(G, p, ye, TILE_("#5f8a80"), rise=2.1, over=.9, hip=False, wall=wd, F=F); W.raster.append((np.array(p.exterior.coords), ye)); W.inside[len(W.raster) - 1] = y0; [fr.box(D, -L / 2 - .9, L / 2 + .9, ye - .42, ye - .3, .8, .92, PL("#8a3a30"), skip="") for fr, L, *_ in [face(r, i) for i in range(4)] if fr.n[1] > .7]
    # 시멘트 2층
    p = Polygon([(202.4, 155.7), (197.5, 153.3), (191.6, 163.6), (196.1, 166.3)]); y0 = 12.6; cm = M("#b8ab96", "stucco"); yt = y0 + 5.6
    for fr, L, a, b in shell(h, p, y0, yt, cm, lambda f, l: f.n[1] > .7, st="home", roof="#8f8a80", par=.25):
        F.quad(a, b, y0 - 1, yt, cm, 0, seed=3); fr.box(G, -L / 2 - .1, L / 2 + .1, y0 + 2.75, y0 + 2.95, .0, .75, cm, skip=""); fr.box(G, -L / 2 - .1, L / 2 + .1, yt - .25, yt + .05, .0, .8, cm, skip=""); [fr.box(G, u - .13, u + .13, y0 + 2.9, yt - .2, .0, .28, cm) for u in (-.05, 1.9)]; win(h, fr, -1.5, y0 + 3.35, 2.4, 1.5, 2); win(h, fr, 2.3, y0 + 3.5, .6, 1.2, 1); win(h, fr, -1.4, y0 + 1.1, 2.4, 1.2, 2); fr.box(D, .42, 1.58, y0 + .05, y0 + 2.3, .0, .05, PL("#77746a")); fr.box(D, .58, 1.42, y0 + .2, y0 + 2.15, .05, .06, PL("#23302e")); [D.beam(fr.p(1.0 + s * a, y0 + b, .07), fr.p(1.0 + s * c, y0 + d, .07), .025, .015, PL("#8fa39a")) for s in (-1, 1) for a, b, c, d in ((0, .5, .3, .9), (.3, .9, .3, 1.5), (.3, 1.5, 0, 1.95), (0, .9, .16, 1.2), (.16, 1.2, 0, 1.5))]; W.ac(D, fr, 2.2, y0 + 1.3, .0)
        for u in np.arange(-2.3, 2.4, .62): q = fr.uv(u, .95 + .15 * R.u()); g = h.gy(*q); cone_(D, *q, g, .16, .23, .32, PL(R.pick(("#a5583c", "#7a3a30", "#3f7a9a", "#5a4a40"))), n=9); bush_mark(D, q[0], g + .55 + .2 * R.u(), q[1], R.u(.26, .42), "shrub", 1.3)
    # 흰 벽돌 단층(찻집)
    p = Polygon([(206.0, 158.6), (202.9, 156.9), (196.4, 166.5), (200.5, 168.4)]); y0 = 12.45; wb = M("#e2e1db", "pbrick"); yt = y0 + 4.0
    for fr, L, a, b in shell(h, p, y0, yt, wb, lambda f, l: f.n[1] > .7, st=0, roof="#7f8a84", par=.2): F.quad(a, b, y0 - 1, yt, wb, 0, seed=3); fr.box(D, -L / 2 - .1, L / 2 + .1, y0 + 2.55, y0 + 2.8, .0, .5, M("#5a4034", "wood")); fr.box(D, -L / 2 + .4, .9, y0 + .85, y0 + 2.45, .0, .08, PL("#6a4430")); F.quad(fr.uv(-L / 2 + .55, .09), fr.uv(.75, .09), y0 + 1.0, y0 + 2.3, M("#9fb0b0", "plain"), "glass", n=1, ch=1.3, seed=4, sash="brown"); doorq(h, fr, 1.6, .9, y0 + .1, 2.1, "brown"); g = h.gy(*fr.uv(0, 1.4)); fr.box(G, -L / 2, L / 2, g - .3, y0 + .05, .0, 1.2, M("#6f4636", "hwood"))
    # 노란 벽 파란 지붕집 / 청록 지붕집(동쪽 길 아래로 내려앉은 집)
    p = Polygon([(215.1, 151.6), (210.9, 149.0), (210.3, 149.9), (197.2, 142.8), (193.1, 150.5), (210.6, 160.1)]); y0 = 15.6; yw_ = M("#d9b45c", "stucco"); q = Polygon([(197.2, 142.8), (193.1, 150.5), (208.0, 158.6), (212.0, 150.8)]); shell(h, q, y0, y0 + 2.9, yw_, None, st="home", roof=None, par=0, cw=2.8); W.tile_roof(G, q, y0 + 2.9, M("#3f6fae", "rib"), rise=1.5, over=.5, hip=False, wall=yw_, F=F)
    q = Polygon([(202.0, 133.3), (197.9, 140.8), (206.9, 146.4), (211.6, 138.4)]); y0 = 16.6; bw_ = M("#cfcabd", "stucco"); shell(h, q, y0, y0 + 2.7, bw_, None, st="home", roof=None, par=0, cw=2.8); W.tile_roof(G, q, y0 + 2.7, TILE_("#6fae9e"), rise=1.9, over=.6, hip=False, wall=bw_, F=F)
    q = Polygon([(220.3, 143.5), (212.1, 138.5), (207.2, 146.6), (216.0, 151.4)]); shell(h, q, 16.2, 19.0, bw_, None, st="home", roof=None, par=0); W.tile_roof(G, q, 19.0, TILE_("#6fae9e"), rise=1.6, over=.5, hip=False, wall=bw_, F=F)

def bigjp(h):
    """네거리 남쪽 모퉁이: 일본식으로 꾸민 3층(흰 벽·갈색 나무틀·잿빛 기와 처마 두 겹·살창)"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; p = Polygon([(190.8, 173.9), (181.6, 167.6), (177.1, 174.8), (186.1, 180.9)]); y0 = 12.35; ye = y0 + 9.6; wh, bn = M("#e4e1d8", "stucco"), PL("#4a2f26"); r = ring_cw(p)
    for i in range(4):
        fr, L, a, b = face(r, i); ST_ = fr.n[1] < -.5 and L > 9; WS = fr.n[0] < -.7; F.quad(a, b, 9.6, y0 + .1, M("#8a857c", "stone"), 0); F.quad(a, b, y0 + .1, ye, wh, 0, seed=3)
        if not (ST_ or WS): F.quad(a, b, y0, ye, wh, "home", cw=2.8, ch=3.2, seed=5); continue
        nx = 7 if ST_ else 6; xs = np.linspace(-L / 2 + .1, L / 2 - .1, nx + 1); [fr.box(D, u - .09, u + .09, y0, ye, .0, .09, bn) for u in xs]; [fr.box(D, -L / 2, L / 2, y0 + v - .07, y0 + v + .07, .0, .1, bn) for v in (.9, 2.55, 3.0, 4.2, 5.75, 6.2, 7.2, 8.9, 9.5)]
        for v in (2.95, 6.15): pent(h, fr, -L / 2 - .5, L / 2 + .5, y0 + v, 1.0, .85, "#5a676c", under="#3f2a22", lift=.05, ends="#7d898d")
        for k, (u0, u1) in enumerate(zip(xs, xs[1:])):
            for fl, v0, v1 in ((1, 4.3, 5.65), (2, 7.3, 8.8)):
                if (k + fl) % 2: F.quad(fr.uv(u0 + .12, .04), fr.uv(u1 - .12, .04), y0 + v0, y0 + v1, M("#8fa3ac", "plain"), "glass", n=3, ch=v1 - v0, seed=k + fl * 9, sash="brown")
                elif ST_: [fr.box(D, u - .025, u + .025, y0 + v0 - .05, y0 + v1 + .05, .03, .1, bn, skip="b") for u in np.arange(u0 + .16, u1 - .1, .13)]
            if ST_: (F.quad(fr.uv(u0 + .15, .04), fr.uv(u1 - .15, .04), y0 + 1.0, y0 + 2.45, M("#a9b6b8", "plain"), "glass", n=3, ch=1.45, seed=k, sash="brown") if k in (1, 3, 4) else doorq(h, fr, (u0 + u1) / 2, 1.0, y0 + .1, 2.3, "brown", col="#4a3a30") if k in (0, 2) else shopglass(h, fr, u0 + .12, u1 - .12, y0 + .1, 2.4, 5, 2, "brown"))
            else: k in (0, 2, 4) and F.quad(fr.uv(u0 + .15, .04), fr.uv(u1 - .15, .04), y0 + 1.0, y0 + 2.45, M("#a9b6b8", "plain"), "glass", n=3, ch=1.45, seed=k, sash="brown")
        if ST_:
            x = L / 2 - 1.0; board(h, fr, x - .2, y0 + 2.72, 2.2, .42, "화태국제무역", "#e6d9dc", "#8a2a4a", d=.1, z=.1, tw=1.7); lanterns(h, fr, (x - 1.9,), y0 + 2.85, .75, r=.3, col="#b0403a"); fr.box(D, -.9, .2, y0 + .15, y0 + 1.0, .1, .5, PL("#a9bcc4")); [fr.box(D, x + v - .02, x + v + .02, y0 + .1, y0 + 1.7, .6, .64, PL("#dcdcd8"), skip="") for v in (-.7, .1)]; fr.box(D, x - .7, x + .1, y0 + .4, y0 + 1.6, .55, .62, PL("#b8484a"))
        else: board(h, fr, 2.4, y0 + 1.8, .9, .6, "", "#cfc6b0", "#4a3a30", d=.05); yw = math.atan2(fr.t[1], fr.t[0]); g = h.gy(*fr.uv(.5, 1.0)); fr.box(D, -1.4, 2.3, g + .1, g + .95, .55, 1.25, PL("#2f5fae")); fr.box(D, -1.44, 2.34, g + .95, g + .99, .51, 1.29, PL("#d9dcdc")); [fr.box(D, u, u + .012, g + .14, g + .92, 1.25, 1.258, PL("#234a8c"), skip="") for u in (-.48, .45, 1.37)]; q_ = [fr.uv(*v) for v in ((-1.4, .5), (2.3, .5), (2.3, 1.25), (-1.4, 1.25))]; W.fences += [[*(round(float(v), 2) for v in (*q_[i], *q_[(i + 1) % 4])), round(g - .5, 2), round(g + 1.0, 2)] for i in range(4)]; fr.box(G, -L / 2, -2.4, g - .5, g + 1.3, .3, .5, M("#6a4636", "hwood"))
    fr0 = next(face(r, i) for i in range(4) if face(r, i)[0].n[1] < -.5 and face(r, i)[1] > 9); W.tile_roof(G, p, ye, TILE_("#5f7a72"), rise=1.8, over=.8, hip=True); W.raster.append((np.array(p.exterior.coords), ye)); W.inside[len(W.raster) - 1] = y0

def eaststreet(h):
    """동쪽 길: 붉은 벽돌 박공집 두 채와 담, 남쪽 초록 울타리(흰 마름모 살)"""
    W, G, D, F, R = h.W, h.W.G, h.W.D, h.W.F, h.R; b1, b2 = M("#8d4a38", "brick"), M("#6f4a3e", "brick")
    for p, col, y0 in ((Polygon([(217.6, 115.3), (209.4, 117.8), (207.4, 122.3), (214.8, 126.8), (220.2, 117.0)]), b1, 20.3), (Polygon([(225.4, 120.9), (219.9, 118.2), (214.6, 127.6), (219.6, 130.0)]), b2, 20.0)):
        ye = y0 + 5.6
        for fr, L, a, b in shell(h, p, y0, ye, col, lambda f, l: f.n[1] > .6 and l > 4, st="home", side=col, roof=None, par=0):
            F.quad(a, b, y0 - 1.6, ye, col, 0, seed=3); m = max(1, round(L / 3.6))
            for k in range(m): x = -L / 2 + L * (k + .5) / m; [(win(h, fr, x, y0 + v, 1.5, 1.2, 2, "#3a3d40"), grille(h, fr, x, y0 + v, 1.6, 1.2, "#1f2123", z=.14)) for v in (.9, 3.7)]
        W.tile_roof(G, p.minimum_rotated_rectangle, ye, TILE_("#a5453c" if col is b1 else "#8f4a40"), rise=1.7, over=.4, hip=False, wall=col, F=F)
    L = [(219.7, 131.6), (213.6, 128.4), (208.7, 125.6), T(20.8, 7.0)]; LL = LineString(L); h.wall(L, lambda q: h.gy(*(np.array(LL.interpolate(min(q, LL.length)).coords[0]) + np.array([-.4, .75]))) + 1.35, b1, th=.22, side=-1, capc="#b9b2a4", capw=.03, caph=.07)
    y = h.gy(212.6, 128.6); f = Fr((212.2, 127.75), np.array([-.88, -.47]) * -1, np.array([-.47, .88])); f.box(G, -.75, .75, y - .2, y + 2.15, -.3, .06, PL("#e6e5e0")); [f.box(D, u - .015, u + .015, y + .1, y + 2.0, .06, .08, PL("#a9adad"), skip="b") for u in np.arange(-.6, .65, .15)]; fr_ = f; f.box(G, -1.3, 1.3, y + 2.2, y + 2.4, -.5, .9, M("#dcdad4", "stucco"), skip="")
    for s in np.arange(1.5, LL.length - .5, .8): q = np.array(LL.interpolate(s).coords[0]) + np.array([-.47, .88]) * .55; g = h.gy(*q); cone_(D, *q, g, .17, .24, .34, PL(R.pick(("#a5442e", "#8a3a2a", "#4a5a62"))), n=9); bush_mark(D, q[0], g + .6, q[1], R.u(.3, .46), "shrub", 1.3)
    vines(h, [tuple(np.array(LL.interpolate(s).coords[0]) + np.array([-.47, .88]) * .1) for s in np.linspace(9.5, 13.5, 5)], lambda q: h.gy(208, 126.4) + 2.0, lambda q: 1.2, .6, (.35, .5), seed=14)
    P = [(206.6, 131.3), (211.4, 134.2), (216.6, 137.3)]; LS = LineString(P); n = 6; gk = PL("#1f3f30")
    for i in range(n):
        a, b = (np.array(LS.interpolate(LS.length * (i + e) / n).coords[0]) for e in (0, 1)); y = min(h.gy(*(a + np.array([.45, -.8]))), h.gy(*(b + np.array([.45, -.8])))); f = Fr((a + b) / 2, (b - a) / np.linalg.norm(b - a) * -1, np.array([.5, -.87])); l = np.linalg.norm(b - a) / 2; [f.box(D, u - .06, u + .06, y - .3, y + 1.15, -.06, .06, gk, skip="") for u in (-l, l)]; [f.box(D, -l, l, y + v - .05, y + v + .05, -.05, .05, gk, skip="") for v in (.12, 1.05)]; [D.beam(f.p(u, y + .15, 0), f.p(u + s * .88, y + 1.02, 0), .018, .03, PL("#e9ebe8")) for s in (1, -1) for u in np.arange(-l + (.9 if s < 0 else .02), l - (.88 if s > 0 else 0), .17)]; W.fences.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), round(y - 1, 2), round(y + 1.3, 2)])
    W.pole(206.9, 130.6, h.gy(207.2, 130.2), .5, lamp=False)

def garden(h):
    """네거리 서쪽: 담쟁이 늘어진 흰 담과 느티나무, 둥근 나무벤치, 돌 벤치"""
    W, G, D = h.W, h.W.G, h.W.D; L = [(153.8, 184.5), (154.9, 181.6), (157.0, 179.4), (158.3, 175.4), (161.3, 168.2), (165.0, 161.4), (168.3, 158.9), (160.6, 155.2), (152.0, 151.0)]; wh = M("#e4e3de", "stucco"); LL = LineString(L); h.wall(L, lambda q: h.gy(*(np.array(LL.interpolate(min(q, LL.length)).coords[0]) + (np.array([.6, .25]) if q < 30.6 else np.array([.25, -.6])))) + 2.1, wh, th=.2, side=-1, capc="#d6d4cd", capw=.02, caph=.05)
    vines(h, [(168.4, 158.6), (164.5, 156.75), (159.8, 154.5)], lambda q: h.gy(167.5 - .8 * q, 157.6 - .4 * q) + 2.2, lambda q: 1.5, .42, (.44, .62), seed=15); vines(h, [(168.55, 159.2), (167.0, 162.9)], lambda q: h.gy(168.9, 160) + 2.1, lambda q: 1.3, .42, (.42, .58), seed=16)
    [h.tree(x, z, hh, "zelkova") for x, z, hh in ((169.6, 160.9, 9.5), (168.4, 163.4, 9.0), (161.5, 159.4, 8.0), (161.0, 166.0, 8.5), (154.0, 157.4, 7.5), (157.4, 173.4, 8.0), (152.6, 165.0, 7.6), (150.2, 176.4, 7.8), (155.6, 180.4, 7.2), (147.2, 170.6, 6.8))]; [h.tree(x, z, hh, "maple") for x, z, hh in ((163.0, 168.8, 5.8), (160.6, 173.6, 5.4), (158.6, 178.0, 5.6), (156.2, 182.0, 5.0))]; h.shrubs([(166.6, 161.8), (165.2, 164.6), (163.4, 168.6), (161.8, 171.8), (163.6, 158.0), (159.8, 156.6), (156.4, 155.2), (160.2, 174.8), (158.6, 178.6), (157.2, 181.6), (155.8, 183.2)], (.6, 1.0)); [(lambda f, g: (f.box(G, -.26, .26, g - .15, g + .4, -.24, .24, M("#6f757b", "stone")), W.fences.append([round(float(f.o[0]), 2), round(float(f.o[1]), 2), .32, round(g - .4, 2), round(g + .6, 2)])))(Fr((x, z), np.array([-.532, .847])), h.gy(x, z)) for x, z in ((165.0, 169.6), (164.5, 170.9), (163.6, 172.4), (163.0, 173.6), (161.8, 174.6), (161.4, 176.0), (160.2, 177.4), (159.0, 179.0))]
    wd = M("#5a3f30", "hwood")
    for x, z in ((169.6, 160.9), (168.4, 163.4)): y = h.gy(x, z); [(G.beam(V(x + 1.0 * math.cos(a), y + .43, z + 1.0 * math.sin(a)), V(x + 1.0 * math.cos(a + .78), y + .43, z + 1.0 * math.sin(a + .78)), .42, .07, wd), D.beam(V(x + .95 * math.cos(a), y, z + .95 * math.sin(a)), V(x + .95 * math.cos(a), y + .4, z + .95 * math.sin(a)), .08, .08, PL("#3f2c22"))) for a in np.arange(8) * .785]; W.fences.append([x, z, 1.15, round(y - .5, 2), round(y + .6, 2)])
    f = Fr((172.4, 163.2), np.array([-.40, .916]), np.array([.916, .40])); y = h.gy(172.4, 163.2); f.box(G, -1.5, 1.5, y + .32, y + .52, -.38, .38, M("#a9b4b8", "stone"), skip=""); [f.box(G, u - .3, u + .3, y - .2, y + .32, -.3, .3, M("#9a978f", "stone")) for u in (-1.0, 1.0)]; [f.box(D, u, u + .12, y + .3, y + .54, .38, .4, PL("#e0b81c" if k % 2 else "#26282a"), skip="b") for k, u in enumerate(np.arange(-1.45, 1.4, .13))]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-1.5, 0), *f.uv(1.5, 0))), round(y - .5, 2), round(y + .7, 2)])

def dlamp2(h, x, z, yaw):
    """검은 쌍등 가로등(꽃무늬 까치발)"""
    D = h.W.D; g = h.gy(x, z); k = PL("#1f2123"); cone_(D, x, z, g - .1, .17, .12, .5, k, n=9); cone_(D, x, z, g + .4, .075, .055, 3.3, k, n=8); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)]))
    for s in (-1, 1): P = [(0, 2.95), (s * .28, 3.05), (s * .5, 3.3), (s * .56, 3.5)]; [D.beam(f.p(a[0], g + a[1], 0), f.p(b[0], g + b[1], 0), .035, .035, k) for a, b in zip(P, P[1:])]; [D.beam(f.p(s * (.24 + .11 * math.cos(q)), g + 3.22 + .11 * math.sin(q), 0), f.p(s * (.24 + .11 * math.cos(q + .8)), g + 3.22 + .11 * math.sin(q + .8), 0), .022, .022, k) for q in np.arange(8) * .785]; q = f.uv(s * .56, 0); cone_(D, *q, g + 3.5, .1, .19, .42, PL("#e8e6da"), n=6); cone_(D, *q, g + 3.92, .23, .03, .2, k, n=6); h.W.lamps.append([round(q[0], 2), round(g + 3.72, 2), round(q[1], 2)])
    cone_(D, x, z, g + 3.65, .05, .01, .25, k, n=6); h.W.fences.append([round(x, 2), round(z, 2), .22, round(g - .5, 2), round(g + 4, 2)])
def street(h):
    W, G, D = h.W, h.W.G, h.W.D; dlamp2(h, 182.35, 165.95, .5); dlamp2(h, 195.6, 168.2, .5); dlamp2(h, 171.7, 169.3, 1.1)
    for a, b in (((171.2, 153.9), (172.9, 154.75)), ((173.6, 155.1), (175.3, 155.95)), ((167.0, 151.9), (168.7, 152.7)), ((163.6, 150.2), (165.3, 151.05))): h.hoop(a, b, .8, "#6f8088", .075)
    [h.bollard(x, z, "#e0602a", .72, .05, "#f2f0ea") for x, z in ((169.6, 153.35), (166.2, 151.7), (162.6, 149.95), (159.0, 148.3), (155.4, 146.6))]
    # 검은 이정표와 초록 세움 천막
    x, z = 180.4, 166.6; g = h.gy(x, z); k = PL("#1f2123"); cone_(D, x, z, g - .1, .05, .05, 2.75, k, n=8); [(lambda f: (f.box(D, *sorted((s * .08, s * 1.25)), g + v - .09, g + v + .09, -.02, .02, k, skip=""), W.sign(f, s * .68, g + v, .026, 1.0, .13, t, ("#1f2123", "#e9eaea"), bare=True), W.sign(Fr(f.o, -f.t, -f.n), -s * .68, g + v, .026, 1.0, .13, t, ("#1f2123", "#e9eaea"), bare=True)))(Fr((x, z), np.array([.883, .469]), np.array([-.469, .883]))) for s, v, t in ((-1, 2.6, "차이나타운"), (-1, 2.38, "삼국지벽화거리"), (1, 2.6, "개항박물관"), (1, 2.38, "중구청"))]; W.fences.append([x, z, .15, round(g - .5, 2), round(g + 2.6, 2)])
    f = Fr((179.6, 167.9), np.array([.883, .469]) * -1, np.array([-.469, .883]) * -1); g = h.gy(179.6, 167.9); f.box(D, -.3, .3, g + .1, g + 1.75, -.03, .03, PL("#8fc060"), skip=""); [W.sign(Fr(f.o, f.t * s, f.n * s), 0, g + 1.1, .035, .46, 1.2, "개항장 거리", ("#8fc060", "#4a2a6a"), vertical=True, bare=True) for s in (1, -1)]
    for x, z in ((178.6, 170.6),): g = h.gy(x, z); [D.beam(V(x - .5, g + v, z - .25), V(x + .5, g + v, z + .25), .07, .1, PL(c)) for v, c in ((.35, "#d8b01c"), (.6, "#c0302a"), (.85, "#d8b01c"))]; [D.beam(V(x + s * .5, g, z + s * .25), V(x + s * .5, g + .9, z + s * .25), .08, .08, PL("#c0302a")) for s in (-1, 1)]; W.fences.append([x - .5, z - .25, x + .5, z + .25, round(g - .5, 2), round(g + 1, 2)])
    # 전구 줄
    for a, b in (((186.2, 160.4), (181.8, 167.9)), ((191.4, 163.9), (187.4, 171.8)), ((196.2, 166.6), (190.4, 173.8))):
        P = [np.array(a) + (np.array(b) - a) * k / 10 for k in range(11)]; y0, y1 = h.gy(*a) + 5.4, h.gy(*b) + 5.8; Y = [y0 + (y1 - y0) * k / 10 - .55 * math.sin(math.pi * k / 10) for k in range(11)]; [D.beam(V(p[0], y, p[1]), V(q[0], z, q[1]), .018, .018, PL("#2a2a2a")) for p, y, q, z in zip(P, Y, P[1:], Y[1:])]; [(cone_(D, P[k][0], P[k][1], Y[k] - .2, .03, .06, .12, PL("#f6ecc4"), n=6), W.lamps.append([round(P[k][0], 2), round(Y[k] - .15, 2), round(P[k][1], 2)])) for k in (3, 5, 7)]
    ln = lambda a, b: W.lines.append([round(a[0], 2), round(a[1], 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)]); ln((176, 159.5), (184, 163.8)); ln((171, 165), (175.6, 158.6)); ln(T(19, -2), T(25, 1)); ln((198, 170.4), (186, 164.2)); ln((158, 147.6), (170, 153.4))
    s = T(20.5, 0); y = h.gy(*s); h.spots = {"stairs": [round(s[0], 2), round(y + .02, 2), round(s[1], 2)]}
