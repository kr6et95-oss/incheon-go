"""인천역 승강장의 북쪽: 역 모형(make_incheon_station.py)이 끝나는 선에서부터 승강장 둘·선로·전차선·전동차 뒤 여섯 칸을 같은 높이·같은 생김새로 이어 그려요.
make_town.py paeru 가 불러요(paeru_port.make). 승강장 길이는 여덟 칸 전동차(약 160 m)에 맞춘 어림이에요. (AI 생성 아님, 2026-12-24)"""
import math
import numpy as np
from shapely.geometry import LineString, Point
import make_incheon_station as A
import chinatown_port as CP
from glbkit import Mesh

END = -146.0                                                                # 승강장이 끝나는 자리(역 좌표 w)
EAST0, EAST1, WEST0, WEST1 = -3.2, -7.6, A.PB_W, -26.2                       # 역 쪽·섬 쪽 승강장의 바깥 끝: 모형과 만나는 너비 → 이어지는 너비
S = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, t)))
east = lambda w: EAST0 + (EAST1 - EAST0) * S((A.WN - w) / 9.0)
west = lambda w: WEST0 + (WEST1 - WEST0) * S((A.WN - w) / 9.0)


def lines(osm1, osm2):
    """1·2번 선로의 가운데 선: 승강장 옆은 곧게, 그 북쪽은 지도의 철길로 부드럽게 옮겨 가요."""
    out = []
    for uc, L in ((A.TRK[0], osm1), (A.TRK[1], osm2)):
        c = sorted(L.coords, key=lambda p: -p[1]); zs, xs = [-p[1] for p in c], [p[0] for p in c]; P = []; w = A.WN
        while True:
            p = CP.sta_xz(uc, w); k = S((-150.0 - w) / 60.0); x = p[0] * (1 - k) + float(np.interp(-p[1], zs, xs)) * k
            if p[1] < c[-1][1] + .5: break
            P.append((float(x), float(p[1]))); w -= 4.0
        out.append(LineString(P))
    return out


def make(g):
    W, G, K, SS, hf, Fr = (g[k] for k in ("W", "G", "K", "S", "hf", "Fr")); C, PL, WN = A.C, A.PL, A.WN; T1, T2 = SS["sta_rails"]
    M, SL_ = Mesh(), Mesh(); rng = np.random.default_rng(7); xz = CP.sta_xz; F = lambda a, b, lo=-2, hi=6: W.fences.append([round(float(v), 2) for v in (*xz(*a), *xz(*b))] + [lo, hi])
    gy = lambda u, w: hf(*xz(u, w))
    ws = np.r_[np.arange(WN, WN - 10, -1.25), np.arange(WN - 10, END, -4.0), END]
    for inner, outer, sg in ((A.PA_W, east, 1), (A.PB_E, west, -1)):          # sg: 바깥쪽 방향(+u 역 쪽, -u 섬 쪽)
        for k, (wa, wb) in enumerate(zip(ws[:-1], ws[1:])):                 # 바닥과 앞뒤 옆면
            oa, ob = outer(wa), outer(wb); c = A.mix(C["plat"], C["plat2"], .5 * A._soft(inner * 2, wa * 2, .5)); q = [np.array([inner, PL, wa]), np.array([oa, PL, wa]), np.array([ob, PL, wb]), np.array([inner, PL, wb])]; SL_.quad(*(q if sg > 0 else q[::-1]), c)
            for u0, u1, s_ in ((inner, inner, -sg), (oa, ob, sg)):
                q = [np.array([u0, -.35, wa]), np.array([u1, -.35, wb]), np.array([u1, PL, wb]), np.array([u0, PL, wa])]; M.quad(*(q if s_ > 0 else q[::-1]), C["pface"])
        A.abox(M, *sorted((inner, inner + sg * .12)), PL, PL + .02, END, WN, C["edge"]); uu = inner + sg * .75; A.abox(M, *sorted((uu, uu + sg * .3)), PL, PL + .025, END + .6, WN, C["tactile"])
        for w in np.arange(WN - 1.5, END, -3.0): A.abox(SL_, *sorted((inner + sg * 1.2, outer(w) - sg * .2)), PL, PL + .008, w, w + .04, C["plat2"], skip=("bot",))
        # 안전문: 모형과 같은 유리판·기둥·머리 상자
        u, w = inner + sg * .32, WN + .2
        while w > -142.0:
            w1 = w - 2.1; A.abox(M, u - .06, u + .06, PL, PL + .12, w1, w, C["psdf"])
            for q in ([(u, PL + .12, w - .05), (u, PL + .12, w1 + .05), (u, PL + 2.05, w1 + .05), (u, PL + 2.05, w - .05)],): q = [np.array(v) for v in q]; col = A.tone(C["psdg"], int(w), .05); M.quad(*q, col); M.quad(*q[::-1], col)
            A.abox(M, u - .07, u + .07, PL, PL + 2.15, w1 - .06, w1 + .06, C["psdf"]); w = w1
        A.abox(M, u - .14, u + .14, PL + 2.05, PL + 2.42, w, WN + .2, C["psdh"]); A.abox(M, *sorted((u - sg * .15, u - sg * .16)), PL + 2.18, PL + 2.26, w, WN + .2, C["cstripe"]); F((u, WN), (u, w)); wlast = w
        # 바깥쪽 난간
        for w in np.arange(WN - 1.0, END, -2.0): A.tube(M, (outer(w) - sg * .1, PL, w), (outer(w) - sg * .1, PL + 1.1, w), .03, C["alu"], seg=5, cap=False)
        for a, b in zip(ws[:-1], ws[1:]):
            for h, r in ((1.1, .035), (.55, .025)): A.tube(M, (outer(a) - sg * .1, PL + h, a), (outer(b) - sg * .1, PL + h, b), r, C["alu"], seg=5, cap=False)
            F((outer(a) - sg * .1, a), (outer(b) - sg * .1, b))
        # 끝: 가로 난간과 자갈밭으로 내려가는 비탈(직원용)
        F((inner, END + .5), (outer(END), END + .5)); a, b = sorted((inner + sg * .1, outer(END) - sg * .1))
        for h in (.18, .62, 1.1): A.tube(M, (a, PL + h, END + .5), (b, PL + h, END + .5), .03, C["alu"], seg=5)
        for u_ in np.linspace(a, b, 6): A.tube(M, (u_, PL, END + .5), (u_, PL + 1.1, END + .5), .03, C["alu"], seg=5, cap=False)
        A.abox(M, inner + sg * 2.4 - .8, inner + sg * 2.4 + .8, PL + .5, PL + 1.0, END + .53, END + .56, C["yellow"])
        o = outer(END); q = [np.array([inner, PL, END]), np.array([o, PL, END]), np.array([o, -.2, END - 8.0]), np.array([inner, -.2, END - 8.0])]; SL_.quad(*(q if sg > 0 else q[::-1]), C["plat2"])
        for u_, s_ in ((inner, -sg), (o, sg)): q = [np.array([u_, PL, END]), np.array([u_, -.2, END]), np.array([u_, -.2, END - 8.0])]; M.tri(*(q if s_ > 0 else q[::-1]), C["pface"])
        mid = lambda w: (inner + sg * .9 + outer(w)) / 2
        for i, w in enumerate(np.arange(WN - 9.0, END + 4, -11.0)):          # 등·긴 의자·휴지통
            if i % 2 == 0: p = xz(mid(w) + sg * 1.0, w); W.street_lamp(p[0], p[1], PL + .02, math.atan2(-A.SA * -sg, A.CA * -sg), h=4.3, arm=.7)
            else: A.abox(M, mid(w) - .22, mid(w) + .22, PL + .28, PL + .42, w - 1.0, w + 1.0, C["wood"]); [A.abox(M, mid(w) - .2, mid(w) + .2, PL, PL + .28, w + e - .05, w + e + .05, C["dark"], skip=("bot",)) for e in (-.8, .8)]; A.abox(M, mid(w) - .2, mid(w) + .2, PL, PL + .8, w + 2.0, w + 2.4, C["steel"]) if i % 4 == 1 else None
        for w in (WN - 26.0, WN - 70.0):                                     # 역 이름판
            u_ = mid(w) + sg * .9; [A.tube(M, (u_, PL, w + e), (u_, PL + 2.6, w + e), .05, C["steel"], seg=6) for e in (-1.3, 1.3)]; A.abox(M, u_ - .05, u_ + .05, PL + 1.75, PL + 2.6, w - 1.5, w + 1.5, C["white"])
            n = np.array([-sg * A.CA, -sg * A.SA]); f = Fr(xz(u_, w), np.array([n[1], -n[0]]), n); [W.sign(f, 0, PL + 2.2, .06 if not bk else -.06, 2.9, .8, "인천", ("#f7f8f6", "#1d3f72"), sub="Incheon", back=bk) for bk in (False, True)]
    # 선로: 모형과 같은 침목·레일
    A.C.setdefault("dark", C["dark"]); D = Mesh()
    for uc, L in ((A.TRK[0], T1), (A.TRK[1], T2)):
        n = int(L.length / .62); q = lambda s: np.array(L.interpolate(min(L.length, max(0, s))).coords[0]); yb = lambda s, p: .02 + (hf(*p) - .16 - .02) * S(s / 12.0)
        st = lambda s: 1 if s < 130 else 2
        k = 0
        while k * .62 < L.length:
            s = k * .62 + .3; p = q(s); d = q(s + .4) - q(s - .4); d /= np.linalg.norm(d); y = yb(s, p); f = Fr(p, d); f.box(D, -.12, .12, y + .1, y + .30, -1.2, 1.2, A.tone(C["sleeper"], k, .05)); k += st(s)
        ss = np.r_[np.arange(0, L.length, 4.0), L.length]
        for a, b in zip(ss[:-1], ss[1:]):
            p0, p1 = q(a), q(b); d = (p1 - p0) / np.linalg.norm(p1 - p0); nn = np.array([-d[1], d[0]])
            for e in (-.7175, .7175): D.beam((p0[0] + nn[0] * e, yb(a, p0) + .375, p0[1] + nn[1] * e), (p1[0] + nn[0] * e, yb(b, p1) + .375, p1[1] + nn[1] * e), .07, .15, C["railtop"])
    # 전동차: 앞 두 칸(역 모형) 뒤로 여섯 칸
    for k in range(A.TRAIN_N, 8): wf = A.TRAIN_W - k * (A.CAR_L + A.CAR_GAP); A.car(M, A.TRK[0], wf, wf - A.CAR_L, cab_r=k == 7, panto=k in (4, 6))
    # 전차선
    um = A.PB_E - .55; wm = [-53.0, -75.0, -97.0, -119.0, -141.0]
    for w in wm:
        A.abox(M, um - .14, um + .14, PL, PL + 6.4, w - .14, w + .14, C["steel"]); A.tube(M, (um, PL + 6.0, w), (A.TRK[0] + .4, PL + 6.0, w), .06, C["steel"], seg=6); A.tube(M, (um, PL + 4.9, w), (A.TRK[0] + 1.0, PL + 5.95, w), .045, C["steel"], seg=6)
        for uc in A.TRK: A.tube(M, (uc, PL + 6.0, w), (uc, 5.35, w), .025, C["steel"], seg=4); A.abox(M, uc - .25, uc + .25, 5.3, 5.36, w - .04, w + .04, C["dark"])
    for uc in A.TRK:
        for h, r in ((5.32, .03), (6.3, .025)): A.tube(M, (uc, h, WN), (uc, h, wm[-1]), r, C["dark"], seg=4, cap=False)
    # 역 좌표 → 동네 좌표, 동네의 재질 색으로
    tone = {}; wood = tuple(round(float(v), 3) for v in C["wood"][:3])
    def put(m, mt, turn=True):
        if turn: CP._turn(m, A.CA, A.SA)
        off = np.array([CP.STA_C[0], .02, CP.STA_C[1]]) if turn else np.zeros(3); n0 = len(G.p); G.p += [np.asarray(p, float) + off for p in m.p]; G.i += [n0 + int(i) for i in m.i]
        for c in m.c:
            k = tuple(round(float(v), 3) for v in c[:3])
            if k not in tone: tone[k] = "#" + "".join(f"{int(round(v * 255)):02x}" for v in k)
            G.c.append(K.M(tone[k], "hwood" if k == wood else mt))
    put(SL_, "slab"); put(M, "plain"); put(D, "plain", False); g["log"]("station north: cars", 8 - A.TRAIN_N, "tris", (len(SL_.i) + len(M.i) + len(D.i)) // 3, "psd end", round(wlast, 1), "tracks", round(T1.length), round(T2.length))
