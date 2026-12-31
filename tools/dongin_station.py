"""동인천역 안: 3번 출구(남광장) → 지하 통로 → 개찰구가 있는 맞이방 → 4번 출구(북광장). 실제로 사람들이 철길을 건너다니는 길이에요. (AI 생성 아님, 2026-12-28)

자리와 크기: 역 이용안내도의 평면도를 건물 자료(4번 출구 건물)와 위성사진(두 승강장 사이 14 m)에 맞춰 1 px = 0.182 m 로 셈했어요.
겉모습: 2025~2026년에 찍힌 맞이방·개찰구·출구 사진을 눈으로 보고 적은 기록대로 지었고, 사진·광고·회사 표시는 넣지 않았어요.
어림한 것: 3번 출구 계단의 자리와 폭, 지하 통로의 길이와 높이(지하 한 층 = 4 m 남짓), 천장 높이.
틀 f: x = 역 건물 앞면을 따라 북서 → 남동, z = 바깥(남서) 쪽이 +, 안쪽이 −"""
import math
import numpy as np
from shapely.geometry import Polygon
from glbkit import Mesh, tagged
from townkit import V, M, Fr, PL, shade, cone_
from bd_rooms import Room, quad4
A_, E_ = np.array([1191.9, -25.5]), np.array([1206.6, -9.8]); T_ = (E_ - A_) / np.linalg.norm(E_ - A_); FS = Fr(A_, T_, np.array([-T_[1], T_[0]]))
YD, YP, YH = 1.35, -4.0, .15                                                         # 바닥 높이: 들머리 단 · 지하 통로 · 맞이방(북광장과 같은 높이)
HX0, HX1, HZ0, HZ1, HT = 3.2, 21.4, -73.5, -39.5, 3.45                                # 맞이방
SX0, SX1, ST0 = 2.9, 7.3, -7.2                                                       # 3번 출구 계단
WX1, WT0 = 9.9, -46.2                                                                # 맞이방에서 내려가는 계단
PX0, PX1, PZ0, PZ1 = 7.9, 12.6, -33.0, -11.0                                         # 지하 통로
LX0, LX1, LZ0 = 7.7, 15.2, -81.4                                                     # 4번 출구 건물 안
ESC = ((-52.1, -47.1), (-66.8, -61.7)); GX = 15.6                                    # 승강장으로 오르는 곳(인천 방면 · 서울 방면), 개찰구 줄
HALLP = quad4(FS, HX0, HX1, HZ0, HZ1)
ROOMS = [quad4(FS, 2.45, 13.6, ST0, .3), quad4(FS, SX0, SX1, -21.8, ST0), quad4(FS, 3.0, PX1, -39.6, PZ1), HALLP, quad4(FS, LX0, LX1, LZ0 - .4, HZ0)]
HOLES = [quad4(FS, SX0 - .1, SX1 + .1, -18.4, ST0 - .02), quad4(FS, HX0 - .1, HX1 + .1, HZ0 - .1, -36.9), quad4(FS, LX0 - .1, LX1 + .1, LZ0 + .12, HZ0)]      # 땅 그물에서 도려낼 자리
LIT = lambda c: tagged(PL(c), 89)                                                     # 늘 켜진 불(형광등·화면): walk-3d.js 의 89번
def station():
    r = Room(None); f = FS; S, D, C = r.S, r.D, r.C; r.P = Mesh(); r.y = YH; r.spots = {}
    wall, band, plinth = M("#d9d2c4", "panel"), PL("#a98a7a"), PL("#8d8478"); gran, gran2, tile, tile2 = M("#c9bba6", "stone"), M("#b08a78", "stone"), M("#c08a76", "stone"), M("#d3b8a0", "stone"); white = M("#eceeee", "vpanel"); cl, sil, sil2, navy, blk, yel = M("#eef0ee", "panel"), PL("#c3c8cb"), PL("#96928c"), PL("#27367a"), PL("#201f1d"), PL("#e6b422")
    blueS, yelS = ("#1f5fb4", "#ffffff"), ("#f4c21c", "#1a1a1a")
    def wz(x0, x1, y0, y1, z, face, col=wall, bands=True):                            # z 가 같은 벽
        r.rect(S, f, x0, x1, y0, y1, z, col, face)
        if bands and y1 - y0 > 2: [f.box(D, x0, x1, y0 + v, y0 + v + .15, *sorted((z, z + .015 * face)), band, skip="lr") for v in (1.05, 2.2)]; f.box(D, x0, x1, y0, y0 + .14, *sorted((z, z + .03 * face)), plinth, skip="blr")
    def wx(x, z0, z1, y0, y1, face, col=wall, bands=True):                            # x 가 같은 벽
        r.side(S, f, x, y0, y1, z0, z1, col, face)
        if bands and y1 - y0 > 2: [f.box(D, *sorted((x, x + .015 * face)), y0 + v, y0 + v + .15, z0, z1, band, skip="") for v in (1.05, 2.2)]; f.box(D, *sorted((x, x + .03 * face)), y0, y0 + .14, z0, z1, plinth, skip="b")
    def lamp(x, y, z, w=1.25, d=.26, along="x"): a, b = (w, d) if along == "x" else (d, w); f.box(C, x - a / 2, x + a / 2, y - .05, y + .02, z - b / 2, z + b / 2, LIT("#fbfcf6"), skip="t")
    def bar(p, q, w=.05, col=sil): D.beam(np.array(p, float), np.array(q, float), w, w, col)
    def rail(P, h=.95):                                                              # 은색 난간(점 이어서)
        for a, b in zip(P, P[1:]):
            a, b = np.array(f.p(*a), float), np.array(f.p(*b), float); L = np.linalg.norm(b - a); up = np.array([0, 1., 0]); [bar(a + up * v, b + up * v, .045) for v in (h, h * .52, .12)]; n = max(1, round(L / 1.2)); [bar(a + (b - a) * i / n, a + (b - a) * i / n + up * h, .05) for i in range(n + 1)]
    def flight(x0, x1, zt, yt, s, runs, mat=gran):
        """계단. zt·yt: 윗바닥 끝, s: 내려가는 쪽(z 의 부호), runs: [(단 수, 디딤 폭, 단 높이, 뒤따르는 참 길이)]"""
        z, y = zt, yt; path = [(z, y)]
        for n, d, h, land in runs:
            for i in range(n):
                r.rect(S, f, x0, x1, y - h, y, z, mat, s); y -= h; e = z + s * d; f.box(D, x0, x1, y + h - .012, y + h + .004, *sorted((z, z - s * .05)), PL("#6f675c"), skip="b"); r.floor(S, f, x0, x1, *sorted((z, e)), y, mat); z = e
            path.append((z, y))
            if land: r.floor(S, f, x0, x1, *sorted((z, z + s * land)), y, mat); z += s * land; path.append((z, y))
        return path
    def slope_ceil(x0, x1, za, ya, zb, yb, col=cl): q = [f.p(x0, ya, za), f.p(x1, ya, za), f.p(x1, yb, zb), f.p(x0, yb, zb)]; q = q if za < zb else q[::-1]; C.quad(*q[::-1], col)
    # ── ① 3번 출구 계단: 들머리 단에서 지하 통로로 ─────────────────────────────────
    h3 = (YD - YP) / 32; p3 = flight(SX0, SX1, ST0, YD, -1, [(16, .29, h3, 1.3), (16, .29, h3, 0)]); ze = p3[-1][0]
    wx(SX0, -21.8, ST0, YP, 4.3, 1, bands=False); wx(SX1, ze - .4, ST0, YP, 4.3, -1, bands=False); wz(SX0, SX1, YP, -1.3, -21.8, 1); r.floor(S, f, SX0, SX1, -21.8, ze, YP, tile)
    wx(SX1, -21.8, -21.4, YP, -1.3, -1, bands=False); slope_ceil(SX0, SX1, -8.6, 4.1, -17.7, -1.32); r.floor(C, f, SX0, SX1, -8.6, ST0, 4.1, cl, up=False); r.floor(C, f, SX0, SX1, -21.8, -17.7, -1.32, cl, up=False); r.rect(S, f, SX0, SX1, 4.05, 4.3, ST0 - .01, wall, -1)
    for x in (SX0 + .12, SX1 - .12): rail([(x, y, z) for z, y in p3], .88)
    for k in range(6): z = -9.2 - k * 1.5; lamp((SX0 + SX1) / 2, 4.1 + (z + 8.6) / 9.1 * 5.42 - .03, z)
    r.sign(f, (SX0 + SX1) / 2, YD + 2.35, ST0 - .05, 3.0, .42, "타는 곳 · 표 사는 곳  Tickets", *blueS); f.box(D, SX0 + .6, SX1 - .6, YD + 2.1, YD + 2.6, ST0 - .2, ST0 - .06, PL(blueS[0]), skip="")
    # ── ② 지하 통로: 흰 판벽, 붉은 네모 돌 바닥 ─────────────────────────────────────
    for i in range(18):
        for j in range(4): z0, x0 = PZ0 + 22 * i / 18, PX0 + (PX1 - PX0) * j / 4; r.floor(S, f, x0, x0 + (PX1 - PX0) / 4, z0, z0 + 22 / 18, YP, tile if (i + j) % 3 else tile2)
    r.floor(S, f, SX1, PX0, -21.4, ze - .4, YP, tile); wz(SX1, PX0, YP, -1.3, -21.4, 1, white, False); wz(SX1, PX0, YP, -1.3, ze - .4, -1, white, False); r.floor(C, f, SX1, PX0, -21.4, ze - .4, -1.6, cl, up=False)
    for a, b in ((PZ0, -21.4), (ze - .4, PZ1)): wx(PX0, a, b, YP, -1.4, 1, white, False)
    wx(PX1, PZ0, PZ1, YP, -1.4, -1, white, False); r.floor(C, f, PX0, PX1, PZ0, PZ1, -1.42, M("#dfe1e0", "rib"), up=False)
    for x in (PX0, PX1): s_ = 1 if x == PX0 else -1; [f.box(D, *sorted((x, x + .03 * s_)), YP, YP + .12, a, b, PL("#72706c"), skip="") for a, b in (((PZ0, -21.4), (ze - .4, PZ1)) if s_ > 0 else ((PZ0, PZ1),))]
    for i in range(8): lamp((PX0 + PX1) / 2, -1.42, PZ0 + 1.6 + i * 2.75, 1.25, .26, "z")
    xm = (PX0 + PX1) / 2; [r.floor(D, f, xm - .15, xm + .15, a, b, YP + .012, yel) for a, b in ((PZ0 - 3.6, PZ1 + 1.0),)]; r.floor(D, f, SX0 + 2.0, xm - .15, -19.95, -19.65, YP + .012, yel)
    f.box(S, PX0, PX1, YP, -1.42, PZ1 - .05, PZ1 + .05, M("#bdbab4", "rib"), skip=""); f.box(D, PX0, PX1, -2.0, -1.42, PZ1 - .4, PZ1 - .05, sil2, skip=""); r.sign(f, xm, YP + 1.55, PZ1 - .06, 2.2, .7, "2번 출구 · 지하상가", "#f7f4ea", "#33424a", back=True, sub="여기서부터는 준비 중이에요")
    def door_(z, t, sub, col):                                                       # 화장실 들머리
        f.box(D, PX1 - .06, PX1 - .005, YP, YP + 2.25, z - .6, z + .6, PL("#66625c"), skip="b"); f.box(D, PX1 - .09, PX1 - .06, YP, YP + 2.3, z - .68, z - .6, sil, skip="b"); f.box(D, PX1 - .09, PX1 - .06, YP, YP + 2.3, z + .6, z + .68, sil, skip="b"); g = Fr(f.uv(PX1 - .1, z), f.n, -f.t); r.sign(g, 0, YP + 1.62, .01, .42, .42, t, col, "#ffffff", sub=sub)
    door_(-14.2, "여", "Women", "#c2486a"); door_(-16.4, "남", "Men", "#2a6fb0")
    gW = Fr(f.uv(PX0 + .04, 0), -f.n, f.t); gE = Fr(f.uv(PX1 - .04, 0), f.n, -f.t)      # 통로 두 벽에 붙이는 틀: gW 는 x = −z, gE 는 x = +z
    r.sign(gW, 25.6, YP + 1.75, .02, 1.5, .55, "← 화장실  Toilet", *blueS); r.sign(gW, 25.6, YP + 1.05, .02, 1.5, .75, "← 2번 출구", *yelS, sub="신포동 · 지하상가"); r.sign(gE, -19.8, YP + 1.75, .02, 2.6, .5, "3번 출구 →  · 동인천파출소", *yelS)
    # ── ③ 유리문과 계단 밑 ───────────────────────────────────────────────────────
    z = PZ0; f.box(S, PX0, PX1, YP + 2.35, -1.3, z - .12, z + .12, PL("#3f3c39"), skip=""); w = (PX1 - PX0) / 4
    for i in range(5): x = PX0 + w * i; f.box(S, x - .04, x + .04, YP, YP + 2.35, z - .06, z + .06, PL("#35322f"), skip="") if i in (0, 1, 3, 4) else None
    for i in (0, 3): x = PX0 + w * i; q = [f.p(x + .04, YP + .05, z), f.p(x + w - .04, YP + .05, z), f.p(x + w - .04, YP + 2.3, z), f.p(x + .04, YP + 2.3, z)]; r.P.quad(*q, tagged(PL("#cfe0e2"), 60)); f.box(D, x + .04, x + w - .04, YP + 1.05, YP + 1.17, z - .01, z + .01, PL("#2f6fc0"), skip=""); f.box(S, x + .04, x + w - .04, YP, YP + .08, z - .03, z + .03, sil, skip="")
    for x, s_ in ((PX0 + w + .05, 1), (PX0 + 3 * w - .05, -1)): q = [f.p(x, YP + .05, z), f.p(x, YP + .05, z + 1.05), f.p(x, YP + 2.3, z + 1.05), f.p(x, YP + 2.3, z)]; r.P.quad(*q, tagged(PL("#cfe0e2"), 60)); f.box(D, x - .01, x + .01, YP + 1.05, YP + 1.17, z, z + 1.05, PL("#2f6fc0"), skip="")
    f.box(D, xm - 2.2, xm + 2.2, -1.62, -1.02 - .0, z - .32, z - .14, PL(yelS[0]), skip=""); r.sign(f, xm, -1.33, z - .33, 4.3, .56, "↑ 2   나가는 곳  Exit   3 ↗", *yelS, back=True, sub="신포동 · 지하상가              동인천파출소 · 버스 타는 곳"); r.sign(f, xm, -1.63, z + .13, 3.0, .36, "↑ 타는 곳 · 4번 출구", *blueS)
    zb = -37.25; r.floor(S, f, HX0, PX1, zb, PZ0, YP, gran); wx(HX0, zb, PZ0, YP, -1.3, 1); wx(PX1, zb, PZ0, YP, -1.3, -1); wz(HX0, PX0, YP, -1.3, PZ0, -1); wz(WX1, PX1, YP, -1.3, zb, 1); r.floor(C, f, HX0, PX1, zb, PZ0, -1.32, cl, up=False); [lamp(x, -1.32, -35.1) for x in (5.0, 8.0, 11.0)]
    # ── ④ 맞이방으로 오르는 계단 ───────────────────────────────────────────────────
    hb = (YH - YP) / 25; pb = flight(HX0, WX1, WT0, YH, 1, [(13, .31, hb, 1.2), (12, .31, hb, 0)]); r.floor(S, f, HX0, WX1, pb[-1][0], zb, YP, gran) if pb[-1][0] < zb else None
    wx(HX0, WT0, zb, YP, YH, 1, bands=False); wx(WX1, WT0, HZ1, YP, YH, -1, bands=False); wx(WX1, HZ1, zb, YP, 0., -1, bands=False); wx(HX0, HZ1, zb, YH, .2, 1, bands=False); slope_ceil(HX0, WX1, zb, -1.32, HZ1, -.1)
    for x in (HX0 + .12, WX1 - .12): rail([(x, y, z) for z, y in pb], .88)
    rail([(WX1 + .06, YH, WT0 - .05), (WX1 + .06, YH, HZ1 + .05)], 1.1); f.box(S, WX1, WX1 + .12, YH, YH + .12, WT0, HZ1, sil2, skip="")
    # ── ⑤ 맞이방: 바닥·벽·천장·기둥 ────────────────────────────────────────────────
    r.floor(S, f, WX1, HX1, WT0, HZ1, YH, gran); r.floor(S, f, HX0, HX1, HZ0, WT0, YH, gran)
    for x in (7.2, 12.85, 18.3): r.floor(D, f, x - .6, x + .6, HZ0, WT0 if x < WX1 else HZ1, YH + .006, gran2)
    for z in (-46.8, -53.7, -60.6, -67.5): r.floor(D, f, HX0 if z < WT0 else WX1, HX1, z - .6, z + .6, YH + .007, gran2)
    wx(HX0, HZ0, HZ1, YH, HT, 1); wz(WX1, HX1, YH, HT, HZ1, -1); r.rect(S, f, HX0, WX1, -.1, HT, HZ1, wall, -1)
    for a, b in ((HZ0, ESC[1][0]), (ESC[1][1], ESC[0][0]), (ESC[0][1], HZ1)): wx(HX1, a, b, YH, HT, -1)
    for a, b in ESC: r.side(S, f, HX1, 2.95, HT, a, b, wall, -1)
    for a, b, lo in ((HX0, LX0, YH), (LX1, HX1, YH), (LX0, LX1, YH + 2.75)): wz(a, b, lo, HT, HZ0, 1)
    r.floor(C, f, HX0, HX1, HZ0, HZ1, HT, cl, up=False)
    for i, x in enumerate((4.9, 8.6, 11.4, 14.4, 17.0, 19.9)):
        for j in range(9): z = HZ1 - 2.0 - j * 3.75 - (1.2 if i % 2 else 0); z > HZ0 + .8 and lamp(x, HT - .01, z)
    for x, z in ((10.0, -50.2), (10.0, -57.2), (10.0, -64.2), (19.6, -57.0)):                    # 하늘색 둥근 무늬가 박힌 천장 칸
        f.box(C, x - 1.2, x + 1.2, HT - .03, HT, z - 1.2, z + 1.2, PL("#9ccbd6"), skip="t")
        for dx in (-.6, .6):
            for dz in (-.6, .6): [f.quad(C, [(x + dx + r1 * math.cos(a), HT - .04, z + dz + r1 * math.sin(a)), (x + dx + r1 * math.cos(b), HT - .04, z + dz + r1 * math.sin(b)), (x + dx + r0 * math.cos(b), HT - .04, z + dz + r0 * math.sin(b)), (x + dx + r0 * math.cos(a), HT - .04, z + dz + r0 * math.sin(a))][::-1], PL("#7fb3c2")) for r0, r1 in ((.18, .24), (.42, .5)) for a, b in ((math.pi * i / 6, math.pi * (i + 1) / 6) for i in range(12))]
    for x in (7.2, 12.85, 18.3):
        for z in (-46.8, -53.7, -60.6, -67.5):
            if x < WX1 and z > WT0 - .7: continue                                          # 계단 자리
            q = f.uv(x, z); cone_(S, *q, YH, .55, .55, HT - YH, M("#cfc5b4", "stone"), n=20); cone_(D, *q, YH, .575, .575, .32, PL("#2b2b2c"), n=20); [cone_(D, *q, YH + v, .562, .562, .17, band, n=20) for v in (1.35, 2.45)]
    jn = PL("#9d968a"); grid = lambda x0, x1, z0, z1, y, st: ([r.floor(D, f, x - .008, x + .008, z0, z1, y, jn) for x in np.arange(x0 + st, x1 - .05, st)], [r.floor(D, f, x0, x1, z - .008, z + .008, y, jn) for z in np.arange(z0 + st, z1 - .05, st)])      # 돌판 줄눈
    grid(HX0, HX1, HZ0, WT0, YH + .010, .6); grid(WX1, HX1, WT0, HZ1, YH + .010, .6); grid(LX0, LX1, LZ0, HZ0, YH + .010, .6); grid(PX0, PX1, PZ0, PZ1, YP + .006, .47); grid(HX0, PX1, zb, PZ0, YP + .006, .6); grid(SX0, SX1, -21.8, ze, YP + .006, .44)
    # 점자블록: 계단 → 개찰구 앞 → 4번 출구
    dots = lambda x0, x1, z0, z1: r.floor(D, f, x0, x1, z0, z1, YH + .014, yel); dots(6.4, 6.7, -49.3, WT0 - .5); dots(6.4, 14.0, -49.6, -49.3); dots(10.1, 10.4, HZ0 - 7.6, -49.6); dots(10.4, 14.0, -58.0, -57.7); dots(4.0, WX1 - .4, WT0 - .5, WT0 - .2)
    # ── ⑥ 개찰구 줄 ────────────────────────────────────────────────────────────
    zs = [-48.9 - .93 * i for i in range(9)] + [-59.2 - .93 * i for i in range(8)]
    def gate(z, first=False):
        f.box(S, GX - .85, GX + .85, YH, YH + .98, z - .13, z + .13, sil, skip="b"); f.box(D, GX - .86, GX + .86, YH + .98, YH + 1.02, z - .14, z + .14, navy, skip=""); f.box(D, GX - .9, GX - .84, YH, YH + 1.0, z - .14, z + .14, navy, skip="b"); f.box(D, GX + .84, GX + .9, YH, YH + 1.0, z - .14, z + .14, navy, skip="b")
        for a, b in (((GX - .8, YH + 1.0), (GX - .62, YH + 1.28)), ((GX - .62, YH + 1.28), (GX + .62, YH + 1.28)), ((GX + .62, YH + 1.28), (GX + .8, YH + 1.0))): bar(f.p(*a, z - .1), f.p(*b, z - .1), .05, navy)
        f.box(D, GX - .55, GX - .3, YH + 1.02, YH + 1.06, z - .1, z + .1, LIT("#2f7fd8"), skip="b"); [f.box(D, GX + s_ * .905 - .004, GX + s_ * .905 + .004, YH + .62, YH + .76, z - .07, z + .07, LIT("#39c46a" if s_ < 0 else "#d8503a"), skip="") for s_ in (-1, 1)]
    [gate(z) for z in zs]
    for a, b in zip(zs, zs[1:]):
        m = (a + b) / 2; wide = abs(a - b) > 1.5; w_ = abs(a - b) / 2 - .16
        for s_ in (-1, 1):
            if wide: f.box(S, GX - .05, GX + .05, YH + .35, YH + .95, *sorted((m + s_ * w_, m + s_ * .05)), PL("#7d7870"), skip="")      # 넓은 칸만 굳혀 둬요. 나머지 열다섯 칸의 여닫는 날개는 field-transit.js 가 세워요(카드를 찍으면 열려요). 옛 원본에 굳어 있던 날개는 tools/data/loose_baedari.json 이 걷어요
    rail([(GX, YH, HZ1 + .05), (GX, YH, zs[0] + .2)], 1.1); rail([(GX, YH, zs[-1] - .2), (GX, YH, HZ0 - .05 + .1)], 1.1); [f.box(S, GX - .03, GX + .03, YH, YH + .1, *sorted(q), sil2, skip="") for q in ((HZ1, zs[0]), (zs[-1], HZ0))]
    # 매다는 표지: 개찰구로 갈 때는 파란 '타는 곳', 나올 때는 노란 '나가는 곳'
    gO = Fr(f.uv(0, 0), f.n, -f.t); gI = Fr(f.uv(0, 0), -f.n, f.t)                        # gO: 북서쪽을 보는 판(개찰구로 가는 사람이 봐요) x = z,  gI: 남동쪽을 보는 판 x = −z
    def hang(z0, z1, x, y, h, col): f.box(D, x - .07, x + .07, y - h / 2, y + h / 2, z0, z1, PL(col), skip=""); [bar(f.p(x, y + h / 2, z), f.p(x, HT, z), .03, blk) for z in (z0 + .3, z1 - .3)]
    hang(-60.4, -54.6, GX - 1.4, 2.72, .5, blueS[0]); r.sign(gO, -57.5, 2.72, -(GX - 1.4) + .08, 5.7, .46, "↖ 1·2     타는 곳  Tracks     3·4 ↗", *blueS, sub="구로 · 서울 · 용산(급행)                    인천")
    hang(-60.2, -54.8, GX + 1.4, 2.72, .52, yelS[0]); r.sign(gI, 57.5, 2.72, GX + 1.4 + .08, 5.3, .48, "← 2 · 3     나가는 곳  Way out     4 →", *yelS, sub="신포동 · 자유공원                    중앙시장 · 송현시장")
    for z, t, s_ in ((-64.25, "구로 · 서울 방면", "1 완행   2 급행"), (-49.6, "인천 방면", "4 완행")):
        hang(z - 1.1, z + 1.1, GX - .2, 2.62, .72, "#191817"); f.box(D, GX - .29, GX - .27, 2.32, 2.92, z - 1.02, z + 1.02, LIT("#101c4a"), skip=""); r.sign(gO, z, 2.63, -(GX - .2) + .1, 1.9, .5, t, "#12205a", "#ffffff", sub=s_)
    hang(-73.2 + .0, -73.1, 10.5, 9, .1, "#ffffff") if False else None; f.box(D, 8.3, 14.6, 2.95, 3.4, HZ0 + .02, HZ0 + .14, PL(yelS[0]), skip=""); r.sign(f, 11.45, 3.17, HZ0 + .15, 6.1, .42, "↑ 4  나가는 곳  Exit · 중앙시장 · 북광장", *yelS)
    f.box(D, 4.2, 9.0, HT - .62, HT - .18, WT0 - .5, WT0 - .38, PL(yelS[0]), skip=""); r.sign(f, 6.6, HT - .4, WT0 - .51, 4.6, .4, "↓ 2 · 3  나가는 곳 · 지하상가", *yelS, back=True)
    f.box(D, 4.4, 8.7, .55, 2.75, HZ1 - .12, HZ1 - .02, blk, skip="b"); f.box(D, 4.5, 8.6, .65, 2.65, HZ1 - .135, HZ1 - .12, LIT("#8fa6d8"), skip=""); r.sign(f, 6.55, 1.65, HZ1 - .15, 3.6, .8, "인천 GO!", "#8fa6d8", "#ffffff", back=True, sub="동인천역 옛 이름은 축현역이에요")
    # ── ⑦ 표 사는 곳(북서쪽 벽)과 놓인 것 ───────────────────────────────────────────
    gN = Fr(f.uv(HX0, 0), -f.n, f.t)                                                    # x = −z, z = 벽에서 나온 거리
    f.box(D, HX0 + .01, HX0 + .10, 2.35, 2.95, -62.6, -50.4, PL("#1f5fb4"), skip=""); r.sign(gN, 56.5, 2.65, .11, 7.0, .5, "표 사는 곳 · 고객센터  Tickets · Information", *blueS)
    for z in (-51.6, -52.9, -54.2, -55.5): f.box(S, HX0, HX0 + .55, YH, YH + 1.85, z - .45, z + .45, PL("#d5d9da"), skip="b"); f.box(D, HX0 + .55, HX0 + .565, YH + 1.0, YH + 1.55, z - .3, z + .3, LIT("#3f8fd0"), skip=""); f.box(D, HX0 + .55, HX0 + .57, YH + .35, YH + .55, z - .2, z + .2, blk, skip=""); f.box(D, HX0 + .54, HX0 + .57, YH + 1.62, YH + 1.82, z - .43, z + .43, navy, skip="")
    f.box(D, HX0 + .01, HX0 + .05, YH + 1.0, YH + 2.1, -62.2, -57.4, PL("#8c8a80"), skip=""); f.box(S, HX0, HX0 + .4, YH, YH + 1.0, -62.4, -57.2, M("#b9a58e", "stone"), skip="b"); [f.box(D, HX0 + .04, HX0 + .08, YH + 1.0, YH + 2.15, z - .03, z + .03, sil, skip="") for z in (-62.2, -59.8, -57.4)]
    for z, c in ((-64.2, "#2f6fb8"), (-65.3, "#c23a34"), (-66.4, "#e8eaea")): f.box(S, HX0, HX0 + .72, YH, YH + 1.83, z - .48, z + .48, PL(c), skip="b"); f.box(D, HX0 + .72, HX0 + .735, YH + .75, YH + 1.7, z - .4, z + .2, LIT("#d9e6ea"), skip="")
    for z in (-69.0, -70.2, -71.4): f.box(D, HX0 + .01, HX0 + .06, YH + 1.0, YH + 2.0, z - .5, z + .5, LIT("#cfd9dc"), skip="")
    f.box(S, 19.9, 20.6, YH, YH + 2.0, HZ1 - .75, HZ1 - .02, PL("#282624"), skip="b"); f.box(D, 19.98, 20.52, YH + .5, YH + 1.8, HZ1 - .765, HZ1 - .75, LIT("#7fb8d8"), skip="")
    for x, z in ((8.7, -57.2), (8.7, -64.0)):                                            # 등받이 없는 은색 의자
        f.box(S, x - .22, x + .22, YH + .40, YH + .45, z - 1.2, z + 1.2, sil, skip=""); [f.box(S, x - .2, x + .2, YH, YH + .4, z + s_ - .03, z + s_ + .03, sil2, skip="") for s_ in (-.9, .9)]
    # ── ⑧ 승강장으로 오르는 계단과 에스컬레이터(개찰구 안쪽, 바라보기만 해요) ───────────────────
    g = Fr(f.uv(HX1, 0), -f.n, f.t)                                                     # x = −z
    for k, (a, b) in enumerate(ESC):
        r.floor(S, f, HX1, HX1 + 1.0, a, b, YH, gran); h_, d_ = .168, .29
        for i in range(21): x = HX1 + 1.0 + i * d_; y = YH + h_ * i; r.side(S, f, x, y, y + h_, a, b - 1.9, gran, -1); r.floor(S, f, x, x + d_, a, b - 1.9, y + h_, gran); r.side(D, f, x, y, y + h_, b - 1.45, b - .45, PL("#74706b"), -1); r.floor(D, f, x, x + d_, b - 1.45, b - .45, y + h_, PL("#4e4b47")); f.box(D, x, x + .03, y + h_, y + h_ + .012, b - 1.45, b - .45, yel, skip="b")
        for z in (a + .1, (a + b - 1.9) / 2, b - 1.98): bar(f.p(HX1 + 1.0, YH + .9, z), f.p(HX1 + 7.1, YH + .9 + 21 * h_, z)); [bar(f.p(HX1 + 1.0 + t * 6.1, YH + t * 21 * h_, z), f.p(HX1 + 1.0 + t * 6.1, YH + .9 + t * 21 * h_, z)) for t in np.linspace(0, 1, 5)]
        for z0, z1 in ((b - 1.72, b - 1.45), (b - .45, b - .18)):                          # 에스컬레이터 옆판과 검은 손잡이
            for zz, fc in ((z0, -1), (z1, 1)): q = [f.p(HX1 + .3, YH, zz), f.p(HX1 + 7.1, YH + 3.35, zz), f.p(HX1 + 7.1, YH + 4.4, zz), f.p(HX1 + .3, YH + .95, zz)]; S.quad(*(q if fc < 0 else q[::-1]), sil)
            q = [f.p(HX1 + .3, YH + .95, z0), f.p(HX1 + 7.1, YH + 4.4, z0), f.p(HX1 + 7.1, YH + 4.4, z1), f.p(HX1 + .3, YH + .95, z1)]; S.quad(*q[::-1], sil); bar(f.p(HX1 + .2, YH + 1.0, (z0 + z1) / 2), f.p(HX1 + 7.1, YH + 4.46, (z0 + z1) / 2), .08, blk)
        x1 = HX1 + 7.1; wz(HX1, x1, YH, 5.3, b, -1, bands=False); wz(HX1, x1, YH, 5.3, a, 1, bands=False)
        q = [f.p(HX1, 2.95, a), f.p(HX1, 2.95, b), f.p(HX1 + 5.2, 5.28, b), f.p(HX1 + 5.2, 5.28, a)]; C.quad(*q, cl); C.quad(*q[::-1], cl); r.floor(C, f, HX1 + 5.2, x1, a, b, 5.28, cl, up=False); r.side(D, f, x1, YH + 3.3, 5.3, a, b, LIT("#dbe8ee"), -1)
        f.box(D, HX1 - .1, HX1 - .02, 2.95, 3.38, a + .2, b - .2, PL("#1f5fb4"), skip=""); r.sign(gO, (a + b) / 2, 3.165, -HX1 + .11, b - a - .5, .4, "↑ 1 구로·서울   2 용산 급행" if k else "↑ 3 · 4  인천 방면", *blueS); n = 12; [f.box(D, HX1 - .11, HX1 - .1, 2.86, 2.95, a + .2 + (b - a - .4) * i / n, a + .2 + (b - a - .4) * (i + .5) / n, yel if i % 2 else blk, skip="") for i in range(n)]
        [lamp(HX1 + 1.4 + j * 1.9, 3.5 + j * .85, (a + b) / 2, .26, 1.25) for j in range(2)]
    # ── ⑨ 4번 출구 안 ───────────────────────────────────────────────────────────
    r.floor(S, f, LX0, LX1, LZ0 - .35, HZ0, YH, gran); wx(LX0, LZ0, HZ0, YH, 3.2, 1); wx(LX1, LZ0, HZ0, YH, 3.2, -1); r.floor(C, f, LX0, LX1, LZ0, HZ0, 3.2, cl, up=False); [lamp(x, 3.2, z) for x in (9.2, 11.5, 13.8) for z in (-75.6, -79.0)]; wz(13.9, LX1, YH, 3.2, LZ0, 1)
    r.sign(Fr(f.uv(LX1 - .02, 0), f.n, -f.t), -77.6, 1.75, .02, 2.4, .9, "북광장 둘레 길 찾기", "#e9efe6", "#26433a", sub="중앙시장 · 순대골목 · 화평동 냉면거리")
    for n, x, y, z in (("st-door3", 5.1, YD, -6.6), ("st-pass", 10.2, YP, -20), ("st-hall", 9.6, YH, -57.5), ("st-gate", 13.6, YH, -57.5), ("st-door4", 10.6, YH, -80.2)): r.spots[n] = [round(float(v), 2) for v in f.p(x, y + .05, z)]
    r.glow += [[round(float(v), 2) for v in f.p(x, 5.0, z)] for x, z in ((5.0, -3.4), (9.6, -3.4))]      # 들머리 천장등(안쪽은 실내 상자가 밝혀요)
    return r
BOX = dict(at=[round(float(v), 2) for v in FS.uv((2.4 + 28.6) / 2, (-7.6 + LZ0) / 2)], dir=[round(float(v), 5) for v in T_], half=[round((28.6 - 2.4) / 2, 2), round((-7.6 - LZ0) / 2, 2)], y=[YP - .2, 3.52], o=[round(float(v), 3) for v in A_],
           cam=[2.4, 28.6, LZ0, -.4], rooms=[[2.5, 13.5, ST0 - .3, 14, YD - 1.2], [SX0, SX1, -21.8, ST0 + 3, -9], [SX1 - .1, PX0 + .1, -21.4, -18.2, -9], [PX0, PX1, PZ0 - .2, PZ1, -9], [HX0, PX1, -37.4, PZ0, -9], [HX0, WX1, WT0 - .2, -37, -9], [HX0, HX1, HZ0, HZ1, YH], [LX0, LX1, LZ0 - 3, HZ0 + .2, YH - .5]])      # 형광등이 늘 켜진 실내(walk-3d.js 의 uHall)
