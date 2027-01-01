"""동인천역 안: 3번 출구(남광장) → 지하 통로 → 개찰구가 있는 맞이방 → 4번 출구(북광장). 실제로 사람들이 철길을 건너다니는 길이에요. (AI 생성 아님, 2026-12-28)

자리와 크기: 4번 출구 건물(건물 자료)·두 승강장과 계단집(위성사진)·역 건물 앞면을 붙박이로 두고, 그 사이는 걸으며 찍은 영상에서 계단 단 수와 문 크기로 쟀어요.
  3번 출구 계단 44단(16 + 14 + 14, 두 번 꺾임) · 맞이방에서 내려가는 계단 36단 안팎 → 지하 통로는 들머리보다 7.3 m 아래예요.
겉모습: 2021~2026년에 찍힌 맞이방·개찰구·지하 통로·출구 사진과 영상을 눈으로 보고 적은 기록대로 지었고, 사진·광고·회사 표시는 넣지 않았어요.
어림한 것: 지하 통로의 길이와 폭(±2 m), 들머리 홀의 깊이(±2 m), 천장 높이(±0.3 m).
틀 f: x = 역 건물 앞면을 따라 북서 → 남동, z = 바깥(남서) 쪽이 +, 안쪽이 −"""
import math
import numpy as np
from shapely.geometry import Polygon
from glbkit import Mesh, tagged
from townkit import V, M, Fr, PL, shade, cone_
from bd_rooms import Room, quad4
A_, E_ = np.array([1191.9, -25.5]), np.array([1206.6, -9.8]); T_ = (E_ - A_) / np.linalg.norm(E_ - A_); FS = Fr(A_, T_, np.array([-T_[1], T_[0]]))
YD, YP, YH = 1.35, 1.35 - 44 * .165, .15                                             # 바닥 높이: 들머리 홀 · 지하 통로(−5.91) · 맞이방(북광장과 같은 높이)
HX0, HX1, HZ0, HZ1, HT = 3.2, 21.4, -73.5, -39.5, 3.45                                # 맞이방
SX0, SX1, ST0 = 2.9, 6.3, -13.0                                                      # 3번 출구 계단 첫째·셋째 줄(같은 자리 위아래), 들머리 홀 쪽 끝
S2A, S2B, SD1, SD2, SLW = 6.8, 10.2, -17.2, -19.4, -11.1                             # 둘째 줄, 위 참(SD2~SD1), 아래 참의 끝(SLW)
WX1, WT0 = 9.9, -46.9                                                                # 맞이방에서 내려가는 계단
PX0, PX1, PZ0, PZ1, CX0, CZ1 = 2.45, 13.1, -32.9, -19.5, 8.0, -12.2                   # 지하 통로(유리문 ~ 앞벽), 2번 출구·화장실로 이어지는 길(CX0~PX1, CZ1 까지)
LX0, LX1, LZ0 = 7.7, 15.2, -81.4                                                     # 4번 출구 건물 안
ESC, GX = (-49.69, -62.72), 15.6                                                    # 승강장으로 오르는 에스컬레이터 굴의 가운데(인천 방면 · 서울 방면, 위성사진의 계단집과 같은 줄), 개찰구 줄
EH, EA, EE = 1.98, 24.8, 29.6                                                         # 굴의 반폭, 비탈이 시작하는 x, 굴이 끝나 보이는 x
HALLP = quad4(FS, HX0, HX1, HZ0, HZ1)
ESCQ = [quad4(FS, HX1 - .05, EE + .1, c - EH - .05, c + EH + .05) for c in ESC]
ROOMS = [quad4(FS, 2.45, 13.8, -17.4, .3), quad4(FS, SX0, S2B, PZ1, SLW), quad4(FS, PX0, PX1, -35.4, PZ1), quad4(FS, CX0, PX1, PZ1, CZ1), HALLP, *ESCQ, quad4(FS, LX0, LX1, LZ0 - .4, HZ0)]
HOLES = [quad4(FS, 2.4, 13.85, PZ1, -7.2), quad4(FS, HX0 - .1, HX1 + .1, HZ0 - .1, -36.9), *ESCQ, quad4(FS, LX0 - .1, LX1 + .1, LZ0 + .12, HZ0)]      # 땅 그물에서 도려낼 자리
LIT = lambda c: tagged(PL(c), 89)                                                     # 늘 켜진 불(형광등·화면): walk-3d.js 의 89번
def station():
    r = Room(None); f = FS; S, D, C = r.S, r.D, r.C; r.P = Mesh(); r.y = YH; r.spots = {}
    wall, band, plinth = M("#c9c6be", "panel"), PL("#a08675"), PL("#77716a"); gran, gran2, tile, tile2 = M("#bcb7aa", "stone"), M("#a48c7b", "stone"), M("#c08a76", "stone"), M("#d3b8a0", "stone"); white = M("#eceeee", "vpanel"); cl, sil, sil2, navy, blk, yel = M("#eef0ee", "panel"), PL("#c3c8cb"), PL("#96928c"), PL("#27367a"), PL("#201f1d"), PL("#e6b422")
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
    def vrail(P, h=1.1, st=.13):                                                       # 은색 세로살 난간(평평한 곳)
        for a, b in zip(P, P[1:]):
            a, b = np.array(f.p(*a), float), np.array(f.p(*b), float); L = np.linalg.norm(b - a); up = np.array([0, 1., 0]); [bar(a + up * v, b + up * v, w) for v, w in ((h, .055), (h - .16, .035), (.1, .035))]; n = max(1, round(L / 1.6)); [bar(a + (b - a) * i / n, a + (b - a) * i / n + up * h, .055) for i in range(n + 1)]; m = max(1, round(L / st)); [bar(a + (b - a) * i / m + up * .1, a + (b - a) * i / m + up * (h - .16), .02) for i in range(1, m)]
    def flight(x0, x1, zt, yt, s, runs, mat=gran, nose=PL("#6f675c")):
        """계단. zt·yt: 윗바닥 끝, s: 내려가는 쪽(z 의 부호), runs: [(단 수, 디딤 폭, 단 높이, 뒤따르는 참 길이)]"""
        z, y = zt, yt; path = [(z, y)]
        for n, d, h, land in runs:
            for i in range(n):
                r.rect(S, f, x0, x1, y - h, y, z, mat, s); y -= h; e = z + s * d; f.box(D, x0, x1, y + h - .03, y + h + .012, *sorted((z + s * .008, z - s * .05)), nose, skip=""); r.floor(S, f, x0, x1, *sorted((z, e)), y, mat); z = e
            path.append((z, y))
            if land: r.floor(S, f, x0, x1, *sorted((z, z + s * land)), y, mat); z += s * land; path.append((z, y))
        return path
    def slope_ceil(x0, x1, za, ya, zb, yb, col=cl): q = [f.p(x0, ya, za), f.p(x1, ya, za), f.p(x1, yb, zb), f.p(x0, yb, zb)]; q = q if za < zb else q[::-1]; C.quad(*q[::-1], col)
    # ── ① 들머리 홀(깊은 안쪽)과 3번 출구 계단: 16 + 14 + 14 = 44단, 두 번 꺾여요 ─────────────────────
    hs = (YD - YP) / 44; U, Lw = YD - 14 * hs, YD - 28 * hs; yc = 6.54; br, pl, blk2, gdark, glite = M("#8c6e5d", "stone"), M("#dbdbd6", "stucco"), PL("#2c2b2c"), M("#6f7170", "stone"), M("#b7b4ac", "panel")
    def skirt(x, P, face, h=.24):                                                     # 벽 밑 검은 띠: 계단을 따라 비스듬히
        for (za, ya), (zb_, yb) in zip(P, P[1:]):
            q = [(x + .012 * face, ya - .02, za), (x + .012 * face, yb - .02, zb_), (x + .012 * face, yb + h, zb_), (x + .012 * face, ya + h, za)]; f.quad(D, q if (face > 0) == (zb_ < za) else q[::-1], blk2)
    def hand(x, P, face, h=.88):                                                      # 벽에 붙은 은색 손잡이 한 줄
        for (za, ya), (zb_, yb) in zip(P, P[1:]): bar(f.p(x + .08 * face, ya + h, za), f.p(x + .08 * face, yb + h, zb_), .045); n = max(1, round(abs(zb_ - za) / 1.3)); [bar(f.p(x, ya + (yb - ya) * i / n + h - .05, za + (zb_ - za) * i / n), f.p(x + .08 * face, ya + (yb - ya) * i / n + h - .02, za + (zb_ - za) * i / n), .03) for i in range(n + 1)]
    def slant(x, za, ya, zb_, yb, w=.3): q = [f.p(x - w / 2, ya, za), f.p(x + w / 2, ya, za), f.p(x + w / 2, yb, zb_), f.p(x - w / 2, yb, zb_)]; C.quad(*q, LIT("#fbfcf6"))      # 비스듬한 천장의 등
    nz_ = PL("#c2b6a6"); p3 = flight(SX0, SX1, ST0, YD, -1, [(14, (ST0 - SD1) / 14, hs, 0)], br, nz_); p2 = flight(S2A, S2B, SD1, U, 1, [(14, .29, hs, 0)], br, nz_); zl = p2[-1][0]; p1 = flight(SX0, SX1, zl, Lw, -1, [(16, .29, hs, 0)], br, nz_); zf = p1[-1][0]
    r.floor(S, f, SX0, S2B, SD2, SD1, U, br); r.floor(S, f, SX0, S2B, zl, SLW, Lw, br)
    # 벽: 바깥(2.9) · 가운데(6.3~6.8) · 안쪽(10.2)
    W_ = lambda x, a, b, y0, y1, fc: r.side(S, f, x, y0, y1, a, b, pl, fc); R_ = lambda x0, x1, y0, y1, z, fc: r.rect(S, f, x0, x1, y0, y1, z, pl, fc); us = 1.05; yl = 1.72
    W_(SX0, PZ1, SD1, YP, yl, 1); W_(SX0, SD1, ST0, YP, YD + .96, 1); W_(SX0, ST0, SLW, YP, us, 1); W_(SX1, PZ1, SD1, YP, U - .25, -1); W_(SX1, SD1, zl, YP, YD + .96, -1); W_(SX1, zl, ST0, Lw - .2, YD + .96, -1) if zl < ST0 else None
    W_(S2A, SD1, zl, Lw - .2, us, 1); W_(S2A, SD1, -15.5, us, yl, 1); W_(S2B, SD2, SD1, U - .2, yl, -1); W_(S2B, SD1, -15.5, Lw - .2, yl, -1); W_(S2B, -15.5, SLW, Lw - .2, us, -1)
    R_(SX0, S2B, Lw, us, SLW, -1); R_(SX0, S2B, U, yl, SD2, 1); R_(SX0, SX1, YP + 2.3, U - .25, PZ1 + .06, 1); R_(SX1, S2A, Lw, us, zl, 1); R_(SX1, S2A, U, yl, SD1, -1); R_(S2A, S2B, us, yl, -15.5, -1)
    for x0, x1, z0, z1, y in ((SX0, S2A, SD2, SD1, yl), (S2A, S2B, SD2, -15.5, yl), (S2A, S2B, -15.5, SLW, us), (SX0, S2A, ST0, SLW, us), (SX0, SX1, PZ1, SD1, U - .25)): r.floor(C, f, x0, x1, z0, z1, y, pl, up=False)
    r.rect(S, f, SX0, SX1, us, YD - hs, ST0 + .01, pl, -1); C.quad(f.p(SX0, U - .25, SD1), f.p(SX1, U - .25, SD1), f.p(SX1, YD - .3, ST0), f.p(SX0, YD - .3, ST0), pl)
    for x in ((SX0 + SX1) / 2 - .8, (SX0 + SX1) / 2 + .8): lamp(x, U - .25, -18.3); slant(x, -16.6, U - .25 + .6 * .573 - .03, -15.5, U - .25 + 1.7 * .573 - .03)
    lamp(4.6, yl, -18.4); lamp(8.5, yl, -18.4); lamp(8.5, us, -14.2); lamp(4.6, us, -12.0); lamp(8.5, us, -12.0)
    lv = lambda P, za, zb_: [(za, P[0][1]), *P, (zb_, P[-1][1])]                        # 양 끝의 평평한 바닥까지
    for x, P, fc in ((SX0, [(SLW, Lw), *p1, (PZ1 + .06, YP)], 1), (SX1, [*p1, (PZ1 + .06, YP)], -1), (S2A, p2, 1), (S2B, [(SD2, U), *p2, (SLW, Lw)], -1), (SX0, [*p3, (SD2, U)], 1), (SX1, p3, -1)): skirt(x, P, fc)
    for x0, x1, z, y, fc in ((SX0, S2B, SLW, Lw, -1), (SX0, S2B, SD2, U, 1), (SX1, S2A, zl, Lw, 1), (SX1, S2A, SD1, U, -1)): f.box(D, x0, x1, y, y + .24, *sorted((z, z + .012 * fc)), blk2, skip="blr")
    for x, P, fc in ((SX0, p1, 1), (SX1, p1, -1), (S2A, p2, 1), (S2B, p2, -1), (SX0, p3, 1), (SX1, p3, -1)): hand(x, P, fc)
    # 아래 참: 은색 틀 유리 칸막이 한 짝과 파란 '타는 곳' 판, 위 참: 빈 흰 판
    xg = (SX1 + S2A) / 2; q = [f.p(xg, Lw + .06, SLW), f.p(xg, Lw + .06, SLW - .62), f.p(xg, us - .5, SLW - .62), f.p(xg, us - .5, SLW)]; r.P.quad(*q, tagged(PL("#cfe0e2"), 60)); [f.box(D, xg - .03, xg + .03, Lw, us - .45, z - .03, z + .03, sil, skip="b") for z in (SLW - .03, SLW - .62)]; f.box(D, xg - .03, xg + .03, us - .5, us - .43, SLW - .65, SLW, sil, skip="")
    f.box(D, 7.3, 8.7, Lw + 1.5, Lw + 1.98, SLW - .05, SLW - .005, PL(blueS[0]), skip="f"); r.sign(f, 8.0, Lw + 1.74, SLW - .056, 1.34, .44, "타는 곳  →", *blueS, back=True, sub="Tracks")
    f.box(D, 3.5, 6.5, U + .85, U + 2.15, SD2 + .005, SD2 + .05, PL("#eef0ee"), skip="b"); f.box(D, 3.45, 6.55, U + .8, U + .85, SD2 + .005, SD2 + .06, sil, skip="b"); f.box(D, 3.45, 6.55, U + 2.15, U + 2.2, SD2 + .005, SD2 + .06, sil, skip="b"); f.box(D, 8.2, 8.5, U + .3, U + .48, SD2 + .01, SD2 + .05, LIT("#dff2e4"), skip="b")
    # 들머리 홀: 짙은 화강석 바닥, 밝은 돌벽, 계단 둘레 난간벽
    for x0, x1, z0, z1 in ((PX0, 13.8, ST0, .3), (S2A, 13.8, -15.5, ST0)): r.floor(S, f, x0, x1, z0, z1, YD + .015, gdark)
    f.box(S, PX0, SX0, YD - .2, YD + .96, SD1, ST0, glite, top=gdark, skip="dlr"); f.box(D, PX0, SX0 + .02, YD + .96, YD + 1.0, SD1, ST0 + .02, PL("#8f8d88"), skip="d"); f.box(D, SX1 - .02, S2A + .02, YD + .96, YD + 1.0, -15.5, ST0 + .02, PL("#8f8d88"), skip="d"); r.side(S, f, S2A, YD, YD + .96, -15.5, ST0, glite, 1); R_(SX1, S2A, YD, YD + .96, ST0 + .005, 1); r.floor(S, f, SX1, S2A, -15.5, ST0, YD + .955, gdark)
    f.box(S, SX1, S2A, U, yc, SD1, -15.5, glite, skip=""); r.side(S, f, PX0, YD, yc, SD1, -7.25, glite, 1); r.rect(S, f, PX0, SX1, yl, yc, SD1 - .01, glite, 1); r.rect(S, f, S2A, 13.8, YD, yc, -15.5, glite, 1); r.side(S, f, 13.8, YD, yc, -15.5, -7.1, M("#e6e7e3", "vpanel"), -1)
    r.floor(C, f, PX0, 13.8, SD1, -7.4, yc, PL("#b9bdbd"), up=False); [lamp(x, yc, z, 1.25, .26) for x in (4.6, 9.4, 12.2) for z in (-8.6, -11.6, -14.4)]
    for y_ in (YD + .95, YD + 2.05, YD + 3.15): r.side(D, f, PX0 + .008, y_, y_ + .05, SD1, -7.25, PL("#8d8a83"), 1); r.rect(D, f, S2A, 13.8, y_, y_ + .05, -15.49, PL("#8d8a83"), 1)
    for x, z in ((8.7, -11.0), (8.7, -6.2)): q = f.uv(x, z); cone_(S, *q, YD - .1, .5, .5, yc - YD + .1, M("#a9a9a4", "stone"), n=18); cone_(D, *q, YD, .515, .515, .14, blk2, n=18); [cone_(D, *q, YD + v, .506, .506, .025, PL("#7f7f7b"), n=18) for v in (1.5, 3.0, 4.5)]
    f.box(S, PX0, PX0 + .5, YD, YD + .42, -12.6, -7.9, M("#8f8d86", "stone"), skip="b"); [f.box(D, x0, x1, YD + .018, YD + .034, z0, z1, yel, skip="bdlr") for x0, x1, z0, z1 in ((3.0, 7.6, ST0 + .3, ST0 + .6), (5.1, 5.4, ST0 + .6, .2))]
    grid2 = [r.floor(D, f, x - .008, x + .008, ST0, .3, YD + .028, PL("#565856")) for x in np.arange(PX0 + .9, 13.7, .9)] + [r.floor(D, f, PX0, 13.8, z - .008, z + .008, YD + .028, PL("#565856")) for z in np.arange(ST0 + .6, .2, .6)]
    # ── ② 지하 통로: 흰 금속 판벽, 붉은 갈색 네모 바닥에 밝은 칸, 가운데 둥근 기둥 둘, 드러난 형광등 ──────────────
    YC = YP + 2.65; tb, tl = M("#86604f", "stone"), M("#aba99c", "stone"); nx, nz = 17, 22; dx, dz = (PX1 - PX0) / nx, (PZ1 - PZ0) / nz
    def tiles(x0, x1, z0, z1, k=0):
        mx, mz = max(1, round((x1 - x0) / dx)), max(1, round((z1 - z0) / dz)); r.floor(S, f, x0, x1, z0, z1, YP, tb); ax, az = (x1 - x0) / mx, (z1 - z0) / mz
        for i in range(mz):
            for j in range(mx - 1):
                if (i * 2 + j + k) % 7 == 0 and i % 2 == 0: r.floor(D, f, x0 + j * ax, x0 + (j + 2) * ax, z0 + i * az, z0 + (i + 1) * az, YP + .005, tl)
        jc = PL("#6b4b3e"); [r.floor(D, f, x0 + j * ax - .006, x0 + j * ax + .006, z0, z1, YP + .007, jc) for j in range(1, mx)]; [r.floor(D, f, x0, x1, z0 + i * az - .006, z0 + i * az + .006, YP + .007, jc) for i in range(1, mz)]
    tiles(PX0, PX1, PZ0, PZ1); tiles(CX0, PX1, PZ1, CZ1, 3); tiles(SX0, SX1, PZ1, zf, 1)
    pw = M("#e6e8df", "vpanel"); base = lambda x, a, b, s_: f.box(D, *sorted((x, x + .02 * s_)), YP, YP + .11, a, b, PL("#4a4643"), skip="")
    for x, a, b, s_ in ((PX0, PZ0, PZ1, 1), (PX1, PZ0, CZ1, -1), (CX0, PZ1, CZ1, 1)): r.side(S, f, x, YP, YC, a, b, pw, s_); base(x, a, b, s_)
    r.rect(S, f, SX1 + .1, CX0, YP, YC, PZ1, pw, -1); f.box(D, SX1 + .1, CX0, YP, YP + .11, PZ1 - .02, PZ1, PL("#4a4643"), skip=""); r.rect(S, f, PX0, SX1 + .1, YP + 2.3, YC, PZ1, pw, -1); r.rect(S, f, PX0, SX0 - .05, YP, YP + 2.3, PZ1, pw, -1)
    for x0, x1, z0, z1 in ((PX0, PX1, PZ0, PZ1), (CX0, PX1, PZ1, CZ1)): r.floor(C, f, x0, x1, z0, z1, YC, M("#cfd1cb", "rib"), up=False)
    f.box(S, 10.0, 11.1, YP, YC, PZ1 - .55, PZ1 + .55, pw, skip="dt")
    for x in (7.8, 11.8):
        q = f.uv(x, -23.4); cone_(S, *q, YP, .17, .17, 2.65, PL("#d9dcd4"), n=14); y = YP + .02
        for k, h in enumerate((.55, .22, .5, .16, .4, .62, .18)): cone_(D, *q, y, .178, .178, h, PL(("#cf4f63", "#4fae63", "#cf4f63", "#e4e6df", "#4fae63", "#4fae63", "#cf4f63")[k]), n=14); y += h
    for x in (4.4, 8.3, 11.9):
        for k in range(5):
            z = PZ0 + 1.5 + k * 2.75 + (.6 if x == 8.3 else 0)
            if z < PZ1 - .5: f.box(D, x - .13, x + .13, YC - .10, YC - .01, z - .64, z + .64, PL("#e9ebe6"), skip=""); [f.box(C, x + o - .022, x + o + .022, YC - .16, YC - .11, z - .6, z + .6, LIT("#fdfdf8"), skip="") for o in (-.07, .07)]
    for z in (-18.0, -15.2, -12.9): [f.box(C, 12.0 + o - .022, 12.0 + o + .022, YC - .16, YC - .11, z - .6, z + .6, LIT("#fdfdf8"), skip="") for o in (-.07, .07)]; f.box(D, 11.87, 12.13, YC - .10, YC - .01, z - .64, z + .64, PL("#e9ebe6"), skip="")
    yb_ = PL("#c9982c"); [r.floor(D, f, x0, x1, z0, z1, YP + .012, yb_) for x0, x1, z0, z1 in ((8.05, 8.35, -35.2, -21.0), (3.4, 12.2, -21.0, -20.7), (4.45, 4.75, -20.7, PZ1 + .4), (11.9, 12.2, -20.7, CZ1 + .8), (3.4, 6.1, zf - .35, zf - .05))]
    f.box(S, CX0, PX1, YP, YC, CZ1 - .04, CZ1 + .04, M("#d9dbd6", "vpanel"), skip=""); r.sign(f, (CX0 + PX1) / 2, YP + 1.55, CZ1 - .05, 2.6, .8, "2번 출구 · 지하상가 쪽", "#f7f4ea", "#33424a", back=True, sub="여기서부터는 준비 중이에요")
    zs_ = PZ1 - .03; bd = lambda x0, x1, y0, y1, c: f.box(D, x0, x1, y0, y1, zs_ + .002, zs_ + .028, PL(c), skip="")
    bd(7.24, 7.94, YP + 1.62, YP + 2.06, blueS[0]); r.sign(f, 7.59, YP + 1.84, zs_, .68, .42, "← 화장실", *blueS, back=True, sub="Toilet"); bd(7.24, 7.94, YP + .88, YP + 1.6, yelS[0]); r.sign(f, 7.59, YP + 1.24, zs_, .68, .7, "← 2 출구", *yelS, back=True, sub="연안부두 · 신포동"); bd(6.48, 7.16, YP + .88, YP + 1.6, yelS[0]); r.sign(f, 6.82, YP + 1.24, zs_, .66, .7, "출구 3 →", *yelS, back=True, sub="택시 타는 곳 · 월미도")
    def leaf(x, z, d, y0=YP, h=2.22, along="z"):                                       # 유리문 한 짝(은색 틀, 파란 띠)
        x1, z1 = (x, z + d) if along == "z" else (x + d, z); q = [f.p(x, y0 + .06, z), f.p(x1, y0 + .06, z1), f.p(x1, y0 + h, z1), f.p(x, y0 + h, z)]; r.P.quad(*q, tagged(PL("#cfe0e2"), 60)); e = .018
        for a, b in ((0, .06), (h - .05, h), (1.12, 1.22)): f.box(D, min(x, x1) - e, max(x, x1) + e, y0 + a, y0 + b, min(z, z1) - e, max(z, z1) + e, PL("#2a5ca8") if a > 1 and b < 2 else sil, skip="")
        for u_, v_ in ((x, z), (x1, z1)): f.box(D, u_ - .022, u_ + .022, y0, y0 + h, v_ - .022, v_ + .022, sil, skip="")
    for x in (SX0 - .02, 4.02, 4.62, SX1 + .06): f.box(S, x - .05, x + .05, YP, YP + 2.3, PZ1 - .06, PZ1 + .06, sil, skip="")
    f.box(S, SX0 - .05, SX1 + .1, YP + 2.24, YP + 2.32, PZ1 - .06, PZ1 + .06, sil, skip=""); leaf(4.07, PZ1, .5, along="x"); leaf(SX0 + .06, PZ1, 1.0); leaf(3.97, PZ1, -.95); leaf(4.68, PZ1, .98); leaf(SX1, PZ1, .98); f.box(D, 4.2, 4.5, YP + 2.34, YP + 2.5, PZ1 - .05, PZ1 - .005, LIT("#37b36b"), skip="b")
    # ── ③ 계단 밑 유리문 줄: 왼쪽 회색 철문, 은색 틀 유리문, 위에 노란 표지 ─────────────────────────────
    z = PZ0; zb = -35.3; f.box(S, HX0, WX1, YP + 2.35, YC, z - .08, z + .08, PL("#5b5d5c"), skip=""); f.box(S, 8.86, WX1, YP, YP + 2.35, z - .05, z + .05, PL("#aeb2b1"), skip=""); f.box(D, 8.9, WX1 - .04, YP + 2.04, YP + 2.07, z - .06, z + .06, sil2, skip=""); [f.box(D, 9.05, 9.14, YP + 1.0, YP + 1.1, z + s_ * .06 - .02, z + s_ * .06 + .02, sil, skip="") for s_ in (-1, 1)]; f.box(D, 9.3, 9.62, YP + 1.42, YP + 1.62, z - .056, z - .05, PL("#eef2f4"), skip="")
    for x in (HX0 + .03, 4.55, 5.95, 7.35, 8.8): f.box(S, x - .05, x + .05, YP, YP + 2.35, z - .06, z + .06, sil if x != 5.95 else PL("#3f4142"), skip="")
    leaf(4.5, z, -1.15); leaf(3.3, z, 1.2, along="x"); leaf(4.62, z, 1.2); leaf(7.28, z, 1.2); leaf(7.42, z, 1.2); leaf(8.72, z, 1.2); leaf(6.02, z, 1.25)
    for a, b in ((PX0, HX0), (WX1, PX1)): r.rect(S, f, a, b, YP, YC, z, pw, 1)
    f.box(D, 4.2, 8.9, YP + 2.3, YP + 2.72, z - .30, z - .16, PL(yelS[0]), skip=""); r.sign(f, 6.55, YP + 2.51, z - .31, 4.5, .4, "↑ 2    나가는 곳  Exit    3 ↗", *yelS, back=True, sub="신포동 · 지하상가 · 인천학생교육문화회관         택시 · 버스 타는 곳"); f.box(D, 4.6, 7.9, YP + 2.34, YP + 2.62, z + .09, z + .13, PL(blueS[0]), skip="b"); r.sign(f, 6.25, YP + 2.48, z + .135, 3.1, .26, "↑ 타는 곳 · 4번 출구", *blueS)
    yv = YP + 2.78; r.floor(S, f, HX0, WX1, zb, PZ0, YP, tb); wx(HX0, zb, PZ0, YP, yv, 1); wx(WX1, zb, PZ0, YP, yv, -1); r.floor(C, f, HX0, WX1, zb, PZ0 + .05, yv, M("#c6c8c2", "rib"), up=False); [f.box(C, x - .2, x + .2, yv - .03, yv + .01, -34.3, -34.0, LIT("#fbfbf2"), skip="t") for x in (4.9, 8.2)]
    f.box(D, WX1 - .09, WX1 - .005, YP + .75, YP + 1.75, -33.75, -33.4, PL("#a9adab"), skip=""); [f.box(D, WX1 - .12, WX1 - .09, YP + v, YP + v + .1, -33.63, -33.53, LIT("#d8322a"), skip="") for v in (1.25, 1.48)]
    # ── ④ 맞이방으로 오르는 계단: 가운데 난간, 비스듬한 골판 천장 ─────────────────────────────────────
    hb = (YH - YP) / 36; pb = flight(HX0, WX1, WT0, YH, 1, [(18, .29, hb, 1.2), (18, .29, hb, 0)], M("#a9a297", "stone")); r.floor(S, f, HX0, WX1, pb[-1][0], zb, YP, tb) if pb[-1][0] < zb else None
    wx(HX0, WT0, zb, YP, YH, 1, bands=False); wx(WX1, WT0, zb, YP, YH, -1, bands=False); wx(HX0, HZ1, zb, YH, .2, 1, bands=False); ko = (zb, yv); kh = (HZ1, yv + (abs(HZ1 - zb)) * hb / .29)
    C.quad(f.p(HX0, ko[1], ko[0]), f.p(WX1, ko[1], ko[0]), f.p(WX1, kh[1], kh[0]), f.p(HX0, kh[1], kh[0]), M("#c6c8c2", "rib")); [slant(x, zz, ko[1] + (zb - zz) * hb / .29 - .02, zz - .3, ko[1] + (zb - zz + .3) * hb / .29 - .02, .36) for x in (4.9, 8.2) for zz in (-36.6, -38.4)]
    for x, fc in ((HX0, 1), (WX1, -1)):                                               # 돌벽의 갈색 띠도 계단을 따라 비스듬히
        for v in (.95, 1.95):
            for (za, ya), (zc_, yd) in zip(pb, pb[1:]): q = [(x + .012 * fc, ya + v, za), (x + .012 * fc, yd + v, zc_), (x + .012 * fc, yd + v + .16, zc_), (x + .012 * fc, ya + v + .16, za)]; max(ya, yd) + v + .16 < YH - .02 and f.quad(D, q, band)
    for x in (HX0 + .1, WX1 - .1, 6.62): rail([(x, y, z) for z, y in pb], .9)
    vrail([(WX1 + .06, YH, WT0 - .05), (WX1 + .06, YH, HZ1 + .05)], 1.1); f.box(S, WX1, WX1 + .12, YH, YH + .12, WT0, HZ1, sil2, skip="")
    # ── ⑤ 맞이방: 바닥·벽·천장·기둥 ────────────────────────────────────────────────
    r.floor(S, f, WX1, HX1, WT0, HZ1, YH, gran); r.floor(S, f, HX0, HX1, HZ0, WT0, YH, gran)
    for x in (7.2, 12.85, 18.3): r.floor(D, f, x - .6, x + .6, HZ0, WT0 if x < WX1 else HZ1, YH + .006, gran2)
    for z in (-46.8, -53.7, -60.6, -67.5): r.floor(D, f, HX0 if z < WT0 else WX1, HX1, z - .6, z + .6, YH + .007, gran2)
    wx(HX0, HZ0, HZ1, YH, HT, 1); wz(WX1, HX1, YH, HT, HZ1, -1); r.rect(S, f, HX0, WX1, kh[1], HT, HZ1, wall, -1); [f.box(D, HX0, WX1, YH + v, YH + v + .15, HZ1 - .015, HZ1, band, skip="lr") for v in (1.05, 2.2)]
    for a, b in ((HZ0, ESC[1] - EH), (ESC[1] + EH, ESC[0] - EH), (ESC[0] + EH, HZ1)): wx(HX1, a, b, YH, HT, -1)
    for c in ESC: r.side(S, f, HX1, YH + 2.75, HT, c - EH, c + EH, wall, -1)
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
            if x < WX1 and z > WT0 - .7: z = WT0 - .68                                       # 계단 들머리 바로 앞에 선 기둥
            q = f.uv(x, z); cone_(S, *q, YH, .55, .55, HT - YH, M("#c0bdb5", "stone"), n=20); cone_(D, *q, YH, .575, .575, .32, PL("#2b2b2c"), n=20); [cone_(D, *q, YH + v, .562, .562, .17, band, n=20) for v in (1.35, 2.45)]
    jn = PL("#9d968a"); grid = lambda x0, x1, z0, z1, y, st: ([r.floor(D, f, x - .008, x + .008, z0, z1, y, jn) for x in np.arange(x0 + st, x1 - .05, st)], [r.floor(D, f, x0, x1, z - .008, z + .008, y, jn) for z in np.arange(z0 + st, z1 - .05, st)])      # 돌판 줄눈
    grid(HX0, HX1, HZ0, WT0, YH + .010, .6); grid(WX1, HX1, WT0, HZ1, YH + .010, .6); grid(LX0, LX1, LZ0, HZ0, YH + .010, .6);
    # 점자블록: 계단 → 개찰구 앞 → 4번 출구
    dots = lambda x0, x1, z0, z1: r.floor(D, f, x0, x1, z0, z1, YH + .014, yel); dots(5.0, 5.3, -49.3, WT0 - .5); dots(5.0, 14.0, -49.6, -49.3); dots(10.1, 10.4, HZ0 - 7.6, -49.6); dots(10.4, 14.0, -58.0, -57.7); dots(4.0, WX1 - .4, WT0 - .5, WT0 - .2)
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
    vrail([(GX, YH, HZ1 + .05), (GX, YH, -46.35)], 1.1); vrail([(GX, YH, zs[-1] - .2), (GX, YH, HZ0 - .05 + .1)], 1.1)
    bx0, bx1, bz0, bz1 = GX - 1.15, GX + 1.45, zs[0] + .22, -46.4; bst, bgl = PL("#b4b9ba"), tagged(PL("#cfe0e2"), 60); f.box(S, bx0, bx1, YH, YH + .95, bz0, bz1, M("#aeb3b3", "panel"), skip="d"); f.box(S, bx0, bx1, YH + 2.3, YH + 2.72, bz0, bz1, bst, top=PL("#8f9496"), skip="")      # 안내 칸(은색 아랫판과 윗판, 둘레 유리)
    for x in (bx0, (bx0 + bx1) / 2, bx1): [f.box(D, x - .035, x + .035, YH + .95, YH + 2.3, z - .035, z + .035, sil, skip="") for z in (bz0, bz1)]
    for z in (bz0 + .01, bz1 - .01): r.P.quad(f.p(bx0, YH + .95, z), f.p(bx1, YH + .95, z), f.p(bx1, YH + 2.3, z), f.p(bx0, YH + 2.3, z), bgl)
    for x in (bx0 + .01, bx1 - .01): r.P.quad(f.p(x, YH + .95, bz0), f.p(x, YH + .95, bz1), f.p(x, YH + 2.3, bz1), f.p(x, YH + 2.3, bz0), bgl)
    f.box(D, bx0 + .3, bx1 - .3, YH + .95, YH + 1.0, bz0 + .1, bz0 + .6, PL("#6a5040"), skip="d"); f.box(D, bx0 + 1.0, bx0 + 1.45, YH + 1.0, YH + 1.32, bz0 + .28, bz0 + .33, blk, skip=""); f.box(S, 18.6, 19.5, YH, YH + 2.0, -45.55, -44.95, PL("#1f3a86"), skip="d"); f.box(D, 18.68, 19.42, YH + 1.72, YH + 1.9, -45.57, -45.55, PL("#3f63b8"), skip="b"); vrail([(bx1, YH, -46.5), (20.6, YH, -46.5)], 1.1); [f.box(S, GX - .03, GX + .03, YH, YH + .1, *sorted(q), sil2, skip="") for q in ((HZ1, zs[0]), (zs[-1], HZ0))]
    # 매다는 표지: 개찰구로 갈 때는 파란 '타는 곳', 나올 때는 노란 '나가는 곳'
    gO = Fr(f.uv(0, 0), f.n, -f.t); gI = Fr(f.uv(0, 0), -f.n, f.t)                        # gO: 북서쪽을 보는 판(개찰구로 가는 사람이 봐요) x = z,  gI: 남동쪽을 보는 판 x = −z
    def hang(z0, z1, x, y, h, col): f.box(D, x - .07, x + .07, y - h / 2, y + h / 2, z0, z1, PL(col), skip=""); [bar(f.p(x, y + h / 2, z), f.p(x, HT, z), .03, blk) for z in (z0 + .3, z1 - .3)]
    hang_ = lambda x0, x1, z, y, h, col: (f.box(D, x0, x1, y - h / 2, y + h / 2, z - .07, z + .07, PL(col), skip=""), [bar(f.p(x, y + h / 2, z), f.p(x, HT, z), .03, blk) for x in (x0 + .3, x1 - .3)])
    hang(-60.4, -54.6, GX - 1.4, 2.72, .5, blueS[0]); r.sign(gO, -57.5, 2.72, -(GX - 1.4) + .08, 5.7, .46, "↖ 1·2     타는 곳  Tracks     3·4 ↗", *blueS, sub="구로 · 서울 · 용산(급행)                    인천")
    hang(-60.2, -54.8, GX + 1.4, 2.72, .52, yelS[0]); r.sign(gI, 57.5, 2.72, GX + 1.4 + .08, 5.3, .48, "← 2 · 3     나가는 곳  Way out     4 →", *yelS, sub="신포동 · 자유공원                    중앙시장 · 송현시장")
    for z, t, s_ in ((-64.25, "구로 · 서울 방면", "1 완행   2 급행"), (-49.6, "인천 방면", "4 완행")):
        hang(z - 1.1, z + 1.1, GX - .2, 2.62, .72, "#191817"); f.box(D, GX - .29, GX - .27, 2.32, 2.92, z - 1.02, z + 1.02, LIT("#101c4a"), skip=""); r.sign(gO, z, 2.63, -(GX - .2) + .1, 1.9, .5, t, "#12205a", "#ffffff", sub=s_)
    hang(-73.2 + .0, -73.1, 10.5, 9, .1, "#ffffff") if False else None; f.box(D, 8.3, 14.6, 2.95, 3.4, HZ0 + .02, HZ0 + .14, PL(yelS[0]), skip=""); r.sign(f, 11.45, 3.17, HZ0 + .15, 6.1, .42, "↑ 4  나가는 곳  Exit · 중앙시장 · 북광장", *yelS)
    hang_(8.0, 11.8, WT0 - 1.3, HT - .62, .46, yelS[0]); r.sign(f, 9.9, HT - .62, WT0 - 1.38, 3.6, .42, "↓ 2 · 3  나가는 곳 · 지하상가", *yelS, back=True)
    f.box(D, 4.4, 8.7, .55, 2.75, HZ1 - .12, HZ1 - .02, blk, skip="b"); f.box(D, 4.5, 8.6, .65, 2.65, HZ1 - .135, HZ1 - .12, LIT("#8fa6d8"), skip=""); r.sign(f, 6.55, 1.65, HZ1 - .15, 3.6, .8, "인천 GO!", "#8fa6d8", "#ffffff", back=True, sub="동인천역 옛 이름은 축현역이에요")
    # ── ⑦ 표 사는 곳(북서쪽 벽)과 놓인 것 ───────────────────────────────────────────
    gN = Fr(f.uv(HX0, 0), -f.n, f.t)                                                    # x = −z, z = 벽에서 나온 거리
    wb = lambda z0, z1, y0, y1, c, d=.05: f.box(D, HX0 + .01, HX0 + d, y0, y1, *sorted((z0, z1)), c, skip="")
    wb(-46.95, -48.55, YH + .95, YH + 2.05, PL("#8a8f8c")); wb(-47.03, -48.47, YH + 1.02, YH + 1.98, PL("#cfdcc9"), .056); r.sign(gN, 47.75, YH + 1.5, .06, 1.3, .8, "인천 안내도", "#cfdcc9", "#3a4a40"); wb(-47.3, -48.5, YH + 2.25, YH + 2.62, PL(blueS[0])); r.sign(gN, 47.9, YH + 2.435, .055, 1.1, .33, "← 화장실", *blueS, sub="Toilet")
    wb(-49.25, -51.55, YH + .95, YH + 2.75, PL("#8a8f8c")); wb(-49.32, -51.48, YH + 1.02, YH + 2.68, PL("#dfe3d8"), .056)      # 동네 지도: 길 몇 줄
    for z0, y0, z1, y1, w in ((-49.4, 1.5, -51.4, 2.3, .035), (-49.4, 2.2, -50.9, 1.05, .05), (-50.2, 1.05, -50.6, 2.65, .03), (-49.4, 1.15, -51.4, 1.35, .03), (-49.9, 2.65, -51.4, 1.75, .04), (-49.4, 1.85, -50.5, 2.62, .025)): D.beam(f.p(HX0 + .06, YH + y0, z0), f.p(HX0 + .06, YH + y1, z1), .01, w, PL("#9fb3c4"))
    wb(-51.9, -52.8, YH, YH + 2.1, PL("#a7abaa")); wb(-51.84, -52.86, YH, YH + 2.16, PL("#8b908f"), .03)
    wb(-53.5, -56.5, 2.5, 3.1, PL(yelS[0]), .1); r.sign(gN, 55.0, 2.8, .11, 2.9, .52, "← 나가는 곳  Exit", *yelS, sub="2 신포동 · 지하상가      3 월미도 · 버스 정류장"); wb(-53.6, -56.4, YH + .02, 2.42, PL("#5d676b"), .03); [wb(z_ + .03, z_ - .03, YH, 2.45, sil, .06) for z_ in (-53.6, -54.5, -55.5, -56.4)]; wb(-53.6, -56.4, YH + .95, YH + 1.02, sil, .05); wb(-55.6, -56.3, YH + 1.1, YH + 1.6, LIT("#dfe9ee"), .04)
    wb(-58.9, -63.6, YH + 1.75, YH + 2.85, PL("#a9aeae")); wb(-58.98, -63.52, YH + 1.82, YH + 2.78, PL("#eef1ef"), .056); r.sign(gN, 61.25, YH + 2.62, .06, 3.4, .24, "수도권 전철 노선도 · 요금표", "#eef1ef", "#2b3f6a")
    for k, (c, y0, y1) in enumerate((("#2f5fae", 2.25, 2.25), ("#3f9c57", 2.05, 2.4), ("#d98a2b", 2.45, 2.0), ("#6a8fd0", 1.95, 2.1))): D.beam(f.p(HX0 + .06, YH + y0, -59.3), f.p(HX0 + .06, YH + y1, -63.2), .01, .03, PL(c))
    r.sign(gN, 61.25, 3.2, .08, 3.6, .34, "표 사는 곳 · 고객센터", *blueS, sub="Tickets · Information"); wb(-59.4, -63.1, 3.02, 3.38, PL(blueS[0]), .07)
    for z in (-58.1, -59.6, -60.9, -62.2): f.box(S, HX0, HX0 + .62, YH, YH + 1.72, z - .46, z + .46, PL("#27407c"), skip="b"); f.box(D, HX0 + .62, HX0 + .63, YH + .92, YH + 1.5, z - .34, z + .34, PL("#c9cdcc"), skip="b"); f.box(D, HX0 + .63, HX0 + .64, YH + 1.1, YH + 1.44, z - .28, z + .06, LIT("#5f9fd0"), skip="b"); f.box(D, HX0 + .62, HX0 + .635, YH + .3, YH + .52, z - .22, z + .22, blk, skip="b"); f.box(D, HX0 + .62, HX0 + .632, YH + 1.55, YH + 1.68, z - .42, z + .42, PL("#dfe6f2"), skip="b")
    for z, c in ((-64.2, "#2f6fb8"), (-65.3, "#c23a34"), (-66.4, "#e8eaea")): f.box(S, HX0, HX0 + .72, YH, YH + 1.83, z - .48, z + .48, PL(c), skip="b"); f.box(D, HX0 + .72, HX0 + .735, YH + .75, YH + 1.7, z - .4, z + .2, LIT("#d9e6ea"), skip="")
    for z in (-69.0, -70.2, -71.4): f.box(D, HX0 + .01, HX0 + .06, YH + 1.0, YH + 2.0, z - .5, z + .5, LIT("#cfd9dc"), skip="")
    f.box(S, 19.9, 20.6, YH, YH + 2.0, HZ1 - .75, HZ1 - .02, PL("#282624"), skip="b"); f.box(D, 19.98, 20.52, YH + .5, YH + 1.8, HZ1 - .765, HZ1 - .75, LIT("#7fb8d8"), skip="")
    for x, z in ((8.7, -57.2), (8.7, -64.0)):                                            # 등받이 없는 은색 의자
        f.box(S, x - .22, x + .22, YH + .40, YH + .45, z - 1.2, z + 1.2, sil, skip=""); [f.box(S, x - .2, x + .2, YH, YH + .4, z + s_ - .03, z + s_ + .03, sil2, skip="") for s_ in (-.9, .9)]
    # ── ⑧ 승강장으로 오르는 에스컬레이터 굴: 승강장마다 두 대(오른쪽이 오르는 것, 왼쪽이 내려오는 것). 계단은 없어요. 움직이는 발판은 field-transit.js 가 그려요 ─────
    tn = math.tan(math.pi / 6); tread = lambda x: YH + max(0, x - EA) * tn; ceil_ = lambda x: max(YH + 2.75, tread(x) + 2.34); stl, hr, rock = PL("#a3a9ab"), PL("#17181a"), M("#b3b2ad", "panel")
    def side_q(m, z, P, col): [f.quad(m, [(x0, a0, z), (x1, a1, z), (x1, b1, z), (x0, b0, z)], col) for (x0, a0, b0), (x1, a1, b1) in zip(P, P[1:])]
    xk = EA + (2.75 - 2.34) / tn; XS = [HX1, EA, xk, EE]
    for k, zc in enumerate(ESC):
        r.floor(S, f, HX1, EA - .8, zc - EH, zc + EH, YH, gran); r.floor(D, f, HX1 + .35, HX1 + .65, zc - EH, zc + EH, YH + .012, yel)
        for s_ in (-1, 1):
            z = zc + s_ * EH; side_q(S, z, [(x, tread(x) - .5, ceil_(x)) for x in XS], rock)
            for v in (.95, 1.85): side_q(D, z - s_ * .012, [(x, tread(x) + v, tread(x) + v + .16) for x in (HX1, EA, EE)], band)
            f.box(D, HX1, EA, YH, YH + .1, *sorted((z, z - s_ * .02)), plinth, skip="b"); f.box(D, HX1 - .05, HX1 + .05, YH, YH + 2.75, *sorted((z, z - s_ * .05)), sil, skip="b")
        r.floor(C, f, HX1, xk, zc - EH, zc + EH, YH + 2.75, M("#c9c8bd", "panel"), up=False); C.quad(f.p(xk, YH + 2.75, zc - EH), f.p(xk, YH + 2.75, zc + EH), f.p(EE, ceil_(EE), zc + EH), f.p(EE, ceil_(EE), zc - EH), M("#c9c8bd", "panel"))
        [C.quad(f.p(x0, ceil_(x0) - .015, zc - .15), f.p(x0, ceil_(x0) - .015, zc + .15), f.p(x1, ceil_(x1) - .015, zc + .15), f.p(x1, ceil_(x1) - .015, zc - .15), LIT("#fbfcf6")) for x0, x1 in ((HX1 + .5, HX1 + 1.9), (HX1 + 2.0, HX1 + 3.4), (xk + .1, xk + 1.45), (xk + 1.55, xk + 2.9), (xk + 3.0, EE - .05))]
        r.side(D, f, EE, tread(EE) - .5, ceil_(EE), zc - EH, zc + EH, LIT("#c5cfd2"), -1)
        D.quad(f.p(EA - .8, YH - .32, zc - EH), f.p(EA - .8, YH - .32, zc + EH), f.p(EA, YH - .32, zc + EH), f.p(EA, YH - .32, zc - EH), blk); D.quad(f.p(EA, YH - .32, zc - EH), f.p(EA, YH - .32, zc + EH), f.p(EE, tread(EE) - .32, zc + EH), f.p(EE, tread(EE) - .32, zc - EH), blk)
        for c in (zc - 1.0, zc + 1.0):
            f.box(S, EA - 1.5, EA - .8, YH, YH + .022, c - .55, c + .55, stl, skip="d"); f.box(D, EA - .83, EA - .77, YH + .01, YH + .03, c - .5, c + .5, yel, skip="d")      # 타고 내리는 빗살판
            for e in (-1, 1):
                l = c + e * .6; z0, z1 = l - .085, l + .085
                for z, fc in ((z0, -1), (z1, 1)): side_q(D, z, [(x, tread(x) - .45, tread(x) + .9) for x in (EA - .62, EA, EE)], stl); f.quad(D, [(EA - .62 - .44 * math.sin(a), YH + .46 - .44 * math.cos(a), z) for a in (0, math.pi * .25, math.pi * .5)] + [(EA - .62, YH + .9, z)], stl); f.quad(D, [(EA - .62, YH + .02, z), (EA - .62 - .44, YH + .46, z), (EA - .62 - .31, YH + .77, z), (EA - .62, YH + .9, z)], stl)
                P = [(EA - .62 - .44 * math.sin(a), YH + .46 - .44 * math.cos(a)) for a in np.linspace(0, math.pi, 9)] + [(EA, YH + .9), (EE, tread(EE) + .9)]
                for (xa, ya), (xb, yb) in zip(P, P[1:]): f.quad(D, [(xa, ya, l - .05), (xa, ya, l + .05), (xb, yb, l + .05), (xb, yb, l - .05)], hr); dx_, dy_ = xb - xa, yb - ya; n_ = math.hypot(dx_, dy_); ox, oy = -dy_ / n_ * .05, dx_ / n_ * .05; f.quad(D, [(xa + ox, ya + oy, l - .05), (xa + ox, ya + oy, l + .05), (xb + ox, yb + oy, l + .05), (xb + ox, yb + oy, l - .05)], hr); [f.quad(D, [(xa, ya, z), (xb, yb, z), (xb + ox, yb + oy, z), (xa + ox, ya + oy, z)], hr) for z in (l - .05, l + .05)]
                f.quad(D, [(EA - .8, YH + .25, c + e * .51), (EA, YH + .25, c + e * .51), (EE, tread(EE) + .25, c + e * .51), (EE, tread(EE) - .1, c + e * .51)][:4], PL("#2b2c2e"))
        D.quad(f.p(EA - .8, YH + .9, zc - .315), f.p(EA - .8, YH + .9, zc + .315), f.p(EA, YH + .9, zc + .315), f.p(EA, YH + .9, zc - .315), stl) if False else None
        for a, b in ((zc - EH, zc - 1.685), (zc - .315, zc + .315), (zc + 1.685, zc + EH)): D.quad(f.p(EA - .5, YH + .86, a), f.p(EA - .5, YH + .86, b), f.p(EA, YH + .86, b), f.p(EA, YH + .86, a), stl); D.quad(f.p(EA, YH + .86, a), f.p(EA, YH + .86, b), f.p(EE, tread(EE) + .86, b), f.p(EE, tread(EE) + .86, a), stl); r.side(D, f, EA - .5, YH, YH + .86, a, b, stl, -1)      # 두 대 사이와 벽 쪽의 덮개
        for dz_ in (-1.7, -.3, .3, 1.7): q = f.uv(HX1 + 1.45, zc + dz_); cone_(S, *q, YH, .07, .07, 1.0, sil, n=12); cone_(D, *q, YH + .84, .073, .073, .1, blk, n=12); rail([(HX1 + 1.55, YH, zc + dz_), (EA - 1.1, YH, zc + dz_)], .86)
        # 무늬 유리 네 장과 노랑·검정 띠
        y0, y1 = YH + 2.1, YH + 2.75; w = 2 * EH / 4
        for i in range(4): a = zc - EH + i * w; q = [f.p(HX1, y0 + .06, a + .03), f.p(HX1, y0 + .06, a + w - .03), f.p(HX1, y1, a + w - .03), f.p(HX1, y1, a + .03)]; D.quad(*q, PL("#c3c9c8")); [f.quad(D, [(HX1 + e_ * .004, y0 + v_, a + .05), (HX1 + e_ * .004, y0 + v_, a + w - .05), (HX1 + e_ * .004, y0 + v_ + .1, a + w - .05), (HX1 + e_ * .004, y0 + v_ + .1, a + .05)], PL("#dfe4e2")) for e_ in (-1, 1) for v_ in (.46,)]; f.box(D, HX1 - .03, HX1 + .03, y0, y1, a - .025, a + .025, sil, skip="")
        f.box(D, HX1 - .03, HX1 + .03, y0 + .02, y0 + .07, zc - EH, zc + EH, sil, skip=""); [f.box(D, HX1 - .04, HX1 + .04, y0 - .05, y0 + .03, zc - EH + i * EH / 9, zc - EH + (i + 1) * EH / 9, yel if i % 2 else blk, skip="lr") for i in range(18)]
        f.box(D, HX1 - .1, HX1 - .02, YH + 2.8, YH + 3.2, zc - EH + .2, zc + EH - .2, PL(blueS[0]), skip=""); r.sign(gO, zc, YH + 3.0, -HX1 + .11, 2 * EH - .7, .38, "↑ 1 구로·서울   2 용산 급행" if k else "↑ 3 · 4  인천 방면", *blueS)
        f.box(D, HX1 + .3, HX1 + .85, YH + 1.15, YH + 1.95, zc - EH + .005, zc - EH + .05, PL("#70777b"), skip="b"); [f.box(D, HX1 + .42 + .2 * (i % 2), HX1 + .55 + .2 * (i % 2), YH + 1.3 + .2 * (i // 2), YH + 1.43 + .2 * (i // 2), zc - EH + .05, zc - EH + .058, yel if i % 3 else PL("#e9ecec"), skip="b") for i in range(6)]
    # ── ⑨ 4번 출구 안 ───────────────────────────────────────────────────────────
    r.floor(S, f, LX0, LX1, LZ0 - .35, HZ0, YH, gran); wx(LX0, LZ0, HZ0, YH, 3.2, 1); wx(LX1, LZ0, HZ0, YH, 3.2, -1); r.floor(C, f, LX0, LX1, LZ0, HZ0, 3.2, cl, up=False); [lamp(x, 3.2, z) for x in (9.2, 11.5, 13.8) for z in (-75.6, -79.0)]; wz(13.9, LX1, YH, 3.2, LZ0, 1)
    r.sign(Fr(f.uv(LX1 - .02, 0), f.n, -f.t), -77.6, 1.75, .02, 2.4, .9, "북광장 둘레 길 찾기", "#e9efe6", "#26433a", sub="중앙시장 · 순대골목 · 화평동 냉면거리")
    for n, x, y, z in (("st-door3", 5.1, YD, -6.6), ("st-pass", 9.6, YP, -26), ("st-hall", 9.6, YH, -57.5), ("st-gate", 13.6, YH, -57.5), ("st-door4", 10.6, YH, -80.2)): r.spots[n] = [round(float(v), 2) for v in f.p(x, y + .05, z)]
    r.glow += [[round(float(v), 2) for v in f.p(x, 5.0, z)] for x, z in ((5.0, -3.4), (9.6, -3.4))]      # 들머리 천장등(안쪽은 실내 상자가 밝혀요)
    return r
B_ = lambda u0, u1, v0, v1, y0, y1, **k: dict(at=[round(float(v), 2) for v in FS.uv((u0 + u1) / 2, (v0 + v1) / 2)], dir=[round(float(v), 5) for v in T_], half=[round((u1 - u0) / 2, 2), round((v1 - v0) / 2, 2)], y=[round(y0, 2), y1], o=[round(float(v), 3) for v in A_], cam=[u0, u1, v0, v1], **k)
BOX = [B_(2.4, EE + .1, LZ0, PZ1 - .02, YP - .2, 3.52, rooms=[[PX0, PX1, PZ0 - .2, PZ1 + .1, -9], [HX0, WX1, -35.4, PZ0, -9], [HX0, WX1, WT0 - .2, -35.2, -9], [HX0, HX1, HZ0, HZ1, YH], *[[HX1 - .2, EE, c - EH, c + EH, YH] for c in ESC], [LX0, LX1, LZ0 - 3, HZ0 + .2, YH - .5]]),
       B_(2.4, PX1 + .05, PZ1 - .02, -7.6, YP - .2, YD - .06, rooms=[[SX0, SX1, PZ1 - .2, SLW, -9], [S2A, S2B, SD2, SLW, YD - 28 * (YD - YP) / 44 - .2], [SX0, S2B, SD2, SD1, YD - 14 * (YD - YP) / 44 - .2], [SX0, S2B, -13.2, SLW, YD - 28 * (YD - YP) / 44 - .2], [CX0, PX1, PZ1 - .2, CZ1, -9]]),
       B_(2.4, 13.85, SD2, -7.3, YD - .05, 6.7, day=.12, rooms=[[SX0, SX1, SD2, ST0 + .2, YD - 3], [PX0, 13.8, ST0 - .1, 3, YD - 1.2], [S2A, 13.8, -15.5, ST0, YD - .5], [PX0, 13.8, SD1, 3, YD + .95]])]      # 형광등이 늘 켜진 실내(walk-3d.js 의 uHall): 맞이방·통로 / 3번 출구 계단 / 들머리 홀(낮빛이 드는 곳)
