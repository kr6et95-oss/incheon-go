"""애관극장(개항로 63-2): 노란 차양과 파란 둥근 통 일곱, 유리 격자벽, 둥근 모서리의 밤빛 띠와 글씨, 붉은 벽돌 탑과 필름 조각, 굽은 살의 포스터 진열대 둘, 가운데 계단.
틀: u 는 앞면 서쪽 끝에서 동쪽으로, z 는 벽 줄에서 길 쪽으로, 높이 y 는 동쪽 끝 보도에서 잰 m(거리사진 네 자리에서 쟀어요).
포스터와 영화 그림은 베끼지 않고 빛깔 무늬로만 두었어요. 문 안쪽은 어림이에요."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, body
import dapdong_ae1_geo as G1
a_, b_ = np.array(G1.AKW), np.array(G1.AKE); T = (b_ - a_) / np.linalg.norm(b_ - a_); N = np.array((-T[1], T[0])); N = N if N @ G1.N_ > 0 else -N
F = Fr(a_, T, N); UV = lambda u, z: tuple(float(v) for v in F.uv(u, z))
BACK = [G1.AK[2], G1.AK[3], G1.AK[4], G1.AK[5]]                                       # 뒤쪽은 건물 자료의 모서리
E_ = np.array(G1.AK[2]) - b_; E_ /= np.linalg.norm(E_)                                 # 동쪽 옆벽의 방향
class Hg(float):
    """앞면 높이: 처음 잰 높이(카메라를 2.5 m 로 둔 값)를 다시 푼 값(2.77 m)으로 옮겨요. g + 높이 로 쓸 때만 옮기고, 빼기는 그대로"""
    A, B = (-9, 0, 3.0, 3.2, 4.8, 6.3, 7.3, 14.4, 15.95, 16.6, 30), (-9, 0, 2.5, 2.7, 4.6, 5.8, 6.5, 14.1, 15.65, 16.3, 29.7)
    def __add__(s, y): return float(s) + float(np.interp(y, s.A, s.B))
FOOT = Pg([UV(-.25, 1.25), UV(6.1, 1.25), UV(6.1, .0), UV(9.4, .0), UV(9.4, 1.25), UV(15.75, 1.25), UV(15.75, -1.5), UV(16.3, -3.1), *BACK, UV(-1.5, -3.2), UV(-1.5, -.6)])
BL, BL2, CY, YL, OR, BR, BK = "#1f4aa8", "#16347c", "#2fa6d8", "#dcc23a", "#d98f2c", "#5f2a26", "#191b1f"
GR, GD = ("#9fa3a4", "stucco"), "#7d8284"
def theater(h):
    W, G, D = h.W, h.W.G, h.W.D; g = Hg(float(h.hf(*UV(15.6, 1.6))) + .13); gw = float(h.hf(*UV(.2, 1.6))) + .13; C = lambda c: M(*c) if isinstance(c, tuple) else PL(c) if isinstance(c, str) else c
    def B(m, u0, u1, y0, y1, z0, z1, c, **k): F.box(m, u0, u1, g + y0, g + y1, z0, z1, C(c), **{"skip": "", **k})
    def Q(m, v, c, both=True): q = [(a, g + b, d) for a, b, d in v]; F.quad(m, q, C(c)); both and F.quad(m, q[::-1], C(c))
    fl = 3.15                                                                          # 안쪽 바닥(계단 위) 높이
    # ── 몸통: 아래층은 쑥 들어가고, 위층은 유리벽 ──
    side = ("#c2a43c", "stucco"); low = [UV(.2, -4.5), UV(16.2, -4.5), *BACK, UV(-1.4, -4.5)]; up = [UV(.5, -3.1), UV(16.2, -3.1), *BACK, UV(-1.4, -3.3)]
    body(h, low, g - .6, g + 4.9, (BK, "stucco"), [UV(8, -4.5)], side=side, par=0, roof=None, st=0); body(h, up, g + 4.85, g + 15.3, ("#3a5f80", "plain"), [UV(8, -3.1)], side=side, par=.3, roof="#8f9294", skirt=False, st=0)
    # ── 유리 격자벽: 가로 열여덟, 세로 열셋. 동남 모서리는 맑은 칸 ──
    U0, U1, Y0, Y1, Zg = .55, 15.65, 6.3, 14.4, -3.06
    for i in range(6): a, b = U0 + (U1 - U0) * i / 6, U0 + (U1 - U0) * (i + 1) / 6; W.F.quad(F.uv(a, Zg), F.uv(b, Zg), g + 4.9, g + Y1, M(("#27465e", "#2e516b", "#243f56")[i % 3], "plain"), "glass", n=3, ch=(Y1 - 4.9), seed=31 + i, sash="black")
    mu = PL("#2a3a48"); nx, ny = 18, 13
    for i in range(nx + 1): u = U0 + (U1 - U0) * i / nx; F.box(D, u - .03, u + .03, g + 4.9, g + Y1, Zg, Zg + .07, mu, skip="b")
    for j in range(ny + 1): y = 5.2 + (Y1 - 5.2) * j / ny; F.box(D, U0, U1, g + y - .03, g + y + .03, Zg, Zg + .07, mu, skip="b")
    c0, c1 = np.array(UV(U1, Zg)), np.array(UV(16.2, Zg - .55)); W.F.quad(c0, c1, g + 4.9, g + Y1, M("#a9d4ea", "plain"), "glass", n=1, ch=Y1 - 4.9, seed=5, sash="black"); fc = Fr((c0 + c1) / 2, (c1 - c0) / np.linalg.norm(c1 - c0)); [fc.box(D, -.45, .45, g + y - .03, g + y + .03, .0, .05, mu, skip="b") for y in np.linspace(5.2, Y1, 10)]
    Ew = np.array(G1.AK[2]) - np.array(UV(16.2, -3.1)); Ew /= np.linalg.norm(Ew); En = np.array((-Ew[1], Ew[0])); En = En if En @ T > 0 else -En; e0 = np.array(UV(16.2, -3.1)) + Ew * .55 + En * .05; e1 = e0 + Ew * 8.6; fe = Fr((e0 + e1) / 2, (e1 - e0) / np.linalg.norm(e1 - e0)); [W.F.quad(e0 + (e1 - e0) * i / 3, e0 + (e1 - e0) * (i + 1) / 3, g + 4.9, g + Y1, M("#27384a", "plain"), "glass", n=3, ch=Y1 - 4.9, seed=51 + i, sash="black") for i in range(3)]
    [fe.box(D, -4.3, 4.3, g + y - .03, g + y + .03, .0, .07, mu, skip="b") for y in np.linspace(5.2, Y1, 14)]; [fe.box(D, x - .03, x + .03, g + 4.9, g + Y1, .0, .07, mu, skip="b") for x in np.linspace(-4.3, 4.3, 10)]
    # ── 밤빛 띠(둥근 모서리)와 금속 글씨, 위의 작은 등 ──
    bd = M(BR, "stucco"); R = 1.25; path = [(U0 + .15, -2.72), (15.4, -2.72)] + [(15.4 + R * math.sin(t), -2.72 - R + R * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)[1:]]; P2 = [np.array(UV(*q)) for q in path] + [np.array(UV(16.65, -3.97)) + E_ * 9.0]
    for a, b in zip(P2, P2[1:]): d = (b - a) / np.linalg.norm(b - a); f = Fr((a + b) / 2, d); L = float(np.linalg.norm(b - a)); f = f if f.n @ ((a + b) / 2 - np.array(UV(8, -8))) > 0 else Fr((a + b) / 2, -d); f.box(G, -L / 2 - .02, L / 2 + .02, g + 14.35, g + 15.95, -.5, .0, bd, skip="")
    for i, c in enumerate("애관극장"):
        u = (2.6, 6.3, 10.1, 13.7)[i]; [W.sign(F, u + .035 * k, g + 15.15 - .02 * k, -2.70 + .05 * k, 2.35, 2.3, c, (BR, col), bare=True) for k, col in ((0, "#b9962e"), (1, "#d9dcdc"))]
    for u in np.arange(1.0, 16, 1.25): D.beam(F.p(u, g + 15.95, -2.8), F.p(u, g + 16.25, -2.35), .03, .03, PL("#8d9294")); F.box(D, u - .12, u + .12, g + 16.2, g + 16.3, -2.42, -2.28, PL("#c9cccc"), skip="")
    # ── 붉은 벽돌 탑: 둥근 앞모서리, 세로 막대와 필름 조각 ──
    bk = M("#b04a38", "brick"); tw = [(-1.5, -3.4), (-1.5, -.75), (-.35, -.75)] + [(-.35 + 1.0 * math.sin(t), -1.75 + 1.0 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)[1:]] + [(.65, -3.4)]; y0, y1 = float(gw) - float(g) - .3, 16.6
    for (a, za), (b, zb) in zip(tw, tw[1:] + tw[:1]): v = [F.p(a, g + 4.7, za), F.p(b, g + 4.7, zb), F.p(b, g + y1, zb), F.p(a, g + y1, za)]; G.quad(*v, bk); G.quad(*v[::-1], bk)
    cap(G, Pg([UV(*q) for q in tw]), g + y1, M("#8a3a2e", "stucco")); [(D.beam(F.p(a, g + y1 + .05, za), F.p(b, g + y1 + .05, zb), .16, .2, PL("#8f3c30"))) for (a, za), (b, zb) in zip(tw[1:], tw[2:])]
    wt = PL("#eceeee")
    for u, a, b, z in ((-1.15, 12.6, 15.3, -.68), (-.85, 13.2, 15.9, -.68), (-.5, 11.9, 14.6, -.68), (-.1, 12.9, 15.1, -.7), (-1.2, 7.2, 9.4, -.68), (-.8, 7.8, 10.3, -.68), (-.35, 7.0, 9.8, -.68), (.1, 8.0, 9.6, -.78)): B(D, u - .05, u + .05, a, b, z - .02, z + .1, wt)
    def film(u, y, ang, w=1.1, l=1.9):                                                # 은빛 필름 한 도막: 물결처럼 휜 띠와 가장자리 구멍
        ca, sa = math.cos(ang), math.sin(ang); n = 8; pt = lambda p, q, lift=0.: F.p(u + p * ca - q * sa, g + y + p * sa + q * ca, -.55 + .22 * math.sin(p * 2.6) + lift)
        for i in range(n): p, q = -l / 2 + l * i / n, -l / 2 + l * (i + 1) / n; v = [pt(p, -w / 2), pt(q, -w / 2), pt(q, w / 2), pt(p, w / 2)]; G.quad(*v, PL("#c3c9cd")); G.quad(*v[::-1], PL("#9aa2a8")); [D.quad(*[pt(p + .06 + du, k * w * .42 + dv, .015) for du, dv in ((0, -.045), (.1, -.045), (.1, .045), (0, .045))], PL("#5f676c")) for k in (-1, 1)]
    film(-.5, 13.0, .95); film(-.25, 11.35, -.5, .95, 1.5)
    # 탑 밑: 누런 기둥과 잿빛 돌을 쌓은 벽
    B(G, -.1, .95, y0, 4.75, -1.1, -.15, ("#cdb340", "stucco")); B(G, -1.5, -.1, y0, 4.75, -3.3, -.45, ("#8f9396", "rubble")); B(G, -1.5, 1.0, y0, 2.95, -.45, .02, ("#a3a7a8", "rubble"))
    # ── 노란 차양: 앞에서 동쪽 옆까지 이어지고 남동 모서리는 모깎기 ──
    yl, yd = M(YL, "stucco"), M("#b89f2a", "stucco"); rim = [(.55, .1), (15.6, .1), (16.85, -1.0)]; RP = [np.array(UV(*q)) for q in rim] + [np.array(UV(16.85, -1.0)) + E_ * 9.5]; IN = [np.array(UV(*q)) for q in ((.55, -3.05), (15.0, -3.05), (16.15, -3.3))] + [np.array(UV(16.15, -3.3)) + E_ * 7.2]
    for a, b, c, d in zip(RP, RP[1:], IN, IN[1:]):
        f = Fr((a + b) / 2, (b - a) / np.linalg.norm(b - a)); f = f if f.n @ ((a + b) / 2 - np.array(UV(8, -8))) > 0 else Fr((a + b) / 2, (a - b) / np.linalg.norm(b - a)); L = float(np.linalg.norm(b - a)) / 2 + .03
        for v, c_ in (([(-L, 4.8, -.25), (L, 4.8, -.25), (L, 5.15, .02), (-L, 5.15, .02)], yd), ([(-L, 5.15, .02), (L, 5.15, .02), (L, 5.95, .0), (-L, 5.95, .0)], yl), ([(-L, 5.95, .0), (L, 5.95, .0), (L, 6.3, -.45), (-L, 6.3, -.45)], yl)): q = [f.p(x, g + y, z) for x, y, z in v]; G.quad(*q, c_); G.quad(*q[::-1], c_)
        t4 = lambda p, y: V(float(p[0]), g + y, float(p[1])); G.quad(t4(a, 6.2), t4(b, 6.2), t4(d, 6.2), t4(c, 6.2), M("#c9b23a", "stucco")); G.quad(t4(c, 6.18), t4(d, 6.18), t4(b, 6.18), t4(a, 6.18), M("#c9b23a", "stucco"))
    Q(G, [(.5, 4.8, .1), (.5, 6.3, -.3), (.5, 6.3, -3.1), (.5, 4.8, -3.1)], YL)
    # 차양 밑면: 짙은 초록 널과 등
    sf = Pg([*RP[:3], RP[3], IN[3], UV(16.0, -4.6), UV(.5, -4.6)]); q = np.array(sf.exterior.coords)[:-1]
    for t in shapely.constrained_delaunay_triangles(sf).geoms: v = [V(float(x), g + 4.82, float(z)) for x, z in np.array(t.exterior.coords)[:3]]; G.tri(*v, M("#24393a", "stucco")); G.tri(*v[::-1], M("#24393a", "stucco"))
    for z in np.arange(-4.2, .0, .3): B(D, .7, 15.6, 4.79, 4.82, z - .02, z + .02, "#172728", skip="t")
    for i in range(12): u = 1.2 + i * 1.28; q = UV(u, -.35); cone_(D, q[0], q[1], g + 4.6, .07, .05, .2, PL("#e9e4d2"), n=8); i % 3 == 1 and W.shopglow.append([round(q[0], 2), round(g + 4.55, 2), round(q[1], 2)])
    for u in (2.6, 5.2, 7.9, 10.6, 13.2): q = UV(u, -2.4); cone_(D, q[0], q[1], g + 4.74, .12, .12, .05, PL("#f6efd6"), n=10)
    # ── 파란 둥근 통 일곱: 앞으로 불룩한 반달 꼴, 뒤에 노란 살 ──
    for u0, u1 in ((-.7, 1.5), (1.7, 3.7), (4.2, 6.1), (6.8, 8.45), (9.4, 10.85), (12.0, 13.4), (14.5, 15.95)):
        n = 9; A = [(.1 + 1.08 * math.cos(t) * (1. if t > -.2 else .92), 6.2 + 1.12 * math.sin(t)) for t in np.linspace(1.35, -1.25, n + 1)]
        for (za, ya), (zb, yb) in zip(A, A[1:]): Q(G, [(u0, yb, zb), (u1, yb, zb), (u1, ya, za), (u0, ya, za)], BL, both=False); Q(G, [(u1, yb, zb - .03), (u0, yb, zb - .03), (u0, ya, za - .03), (u1, ya, za - .03)], BL2, both=False)
        for f_ in (.25, .5, .75): u = u0 + (u1 - u0) * f_; [D.beam(F.p(u, g + ya, za + .015), F.p(u, g + yb, zb + .015), .05, .015, PL("#101c40")) for (za, ya), (zb, yb) in zip(A, A[1:])]
        for u in (u0, u1): [D.beam(F.p(u, g + ya, za), F.p(u, g + yb, zb), .05, .06, PL(CY if u == u1 or u0 < 7 else BL)) for (za, ya), (zb, yb) in zip(A, A[1:])]
        for u in (u0 + .2, u1 - .2): yy = PL("#d9b92e"); D.beam(F.p(u, g + 6.3, -.4), F.p(u, g + 7.25, .3), .05, .05, yy); D.beam(F.p(u, g + 6.3, -.1), F.p(u, g + 6.9, .8), .04, .04, yy); D.beam(F.p(u, g + 6.95, -.05), F.p(u, g + 6.35, .5), .04, .04, yy)
    # 차양 위 난간
    sv = PL("#b9bec2"); [D.beam(F.p(8.7, g + y, -.75), F.p(15.9, g + y, -.75), .035, .035, sv) for y in (6.75, 7.2)]; [B(D, u - .025, u + .025, 6.28, 7.25, -.775, -.725, sv) for u in np.arange(8.8, 16, .9)]
    # ── 진열대 둘: 짙은 단, 초록 바닥, 은빛 골판 벽, 굽은 살, 그림틀 ──
    def show(u0, u1, ribs, frames, y_, txt, tu, seed):
        dk = ("#3f3a3a", "hwood"); B(G, u0 - .3, u1 + .3, y_ - 1.1, y_ + .42, .78, 1.25, dk); [B(D, u0 - .3, u1 + .3, y_ + yy, y_ + yy + .012, 1.25, 1.256, "#211e1e", skip="b") for yy in np.arange(-.3, .42, .09)]; B(G, u0 - .3, u1 + .3, y_ - 1.1, y_ + .3, .0, .8, ("#1f6a52", "turf"))
        B(G, u0 - .05, u1 + .05, y_ - .5, 3.0, -.35, .0, ("#9ba0a2", "stucco")); [B(D, u0 - .05, u1 + .05, y, y + .035, .0, .03, "#777d80", skip="b") for y in np.arange(y_ + .36, 2.98, .095)]
        B(G, u0 - .3, u1 + .2, 3.0, 3.2, -.35, .5, ("#dcdfe0", "stucco")); W.sign(F, tu, g + 3.1, .515, 2.6, .34, txt, ("#dcdfe0", "#d9a21e"), bare=True)
        for i, u in enumerate(ribs):                                                 # 위는 벽에 붙고 아래로 휘어 나온 살: 옆은 파랑, 앞은 주황
            n = 10; C_ = [(.16 + .78 * (1 - math.cos(t)) ** 1.15, 3.0 - (3.0 - y_ - .3) * math.sin(t)) for t in np.linspace(0, math.pi / 2, n + 1)]
            for (za, ya), (zb, yb) in zip(C_, C_[1:]): [F.quad(D, v[::s_], PL(c_)) for v, s_, c_ in (([(u - .085, g + yb, zb + .07), (u - .05, g + yb, zb + .07), (u - .05, g + ya, za + .07), (u - .085, g + ya, za + .07)], 1, BL), ([(u + .05, g + yb, zb + .07), (u + .085, g + yb, zb + .07), (u + .085, g + ya, za + .07), (u + .05, g + ya, za + .07)], 1, BL), ([(u - .05, g + yb, zb + .075), (u + .05, g + yb, zb + .075), (u + .05, g + ya, za + .075), (u - .05, g + ya, za + .075)], 1, OR), ([(u + .085, g + yb, zb + .07), (u + .085, g + yb, zb - .09), (u + .085, g + ya, za - .09), (u + .085, g + ya, za + .07)], 1, BL), ([(u - .085, g + yb, zb - .09), (u - .085, g + yb, zb + .07), (u - .085, g + ya, za + .07), (u - .085, g + ya, za - .09)], 1, BL))]
        rg = np.random.default_rng(seed)
        for u in frames:
            B(D, u - .42, u + .42, y_ + 1.22, y_ + 2.6, .03, .12, BL); B(D, u - .35, u + .35, y_ + 1.3, y_ + 2.52, .12, .13, "#e9e6da", skip="b"); B(D, u - .16, u + .16, y_ + 2.57, y_ + 2.67, .12, .15, "#eef0ec", skip="b"); pal = [("#8a6a4a", "#c9a06a", "#3f3a36"), ("#4a6a5a", "#b9c6a0", "#2f3a34"), ("#c98a7a", "#e6c9b0", "#8a3f3a"), ("#5a6a8f", "#aab6cf", "#2f3650"), ("#b09a4a", "#e2d49a", "#5a4a2a")][int(rg.integers(5))]      # 영화 그림은 빛깔 무늬로만
            B(D, u - .31, u + .31, y_ + 1.34, y_ + 2.48, .13, .135, pal[1], skip="b"); B(D, u - .31, u + .31, y_ + 1.34, y_ + 1.64, .135, .138, pal[2], skip="b"); disc_(D, u + rg.uniform(-.08, .08), y_ + 2.02, .18, .139, pal[0]); B(D, u - .24, u + .24, y_ + 1.45, y_ + 1.52, .138, .141, "#efeade", skip="b")
        for a, b in ((UV(u0 - .3, 1.27), UV(u1 + .3, 1.27)), (UV(u0 - .3, .0), UV(u0 - .3, 1.27)), (UV(u1 + .3, .0), UV(u1 + .3, 1.27))): fence_(h, a, b, g - 1.2, g + 2.6)
    def disc_(m, u, y, r, z, c, n=14): [m.tri(F.p(u, g + y, z), F.p(u + r * math.cos(a), g + y + r * math.sin(a), z), F.p(u + r * math.cos(b), g + y + r * math.sin(b), z), PL(c)) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]
    show(.15, 6.0, (.2, 1.2, 2.35, 3.5, 4.8, 5.98), (.68, 1.76, 2.92, 4.14, 5.38), float(gw) - float(g), "NOW SHOWING", 4.6, 3); show(9.6, 15.4, (9.62, 10.7, 11.88, 13.05, 14.2, 15.35), (10.1, 11.25, 12.45, 13.6, 14.77), .0, "COMING SOON", 10.9, 4)
    # 동쪽 옆: 골판 벽이 차고 길을 따라 이어져요
    p0 = np.array(UV(15.5, .0)); p1 = p0 + E_ * 9.5; f = Fr((p0 + p1) / 2, E_); f = f if f.n @ T > 0 else Fr((p0 + p1) / 2, -E_); f.box(G, -4.75, 4.75, g - .8, g + 3.0, -.3, .0, M("#8f9496", "stucco"), skip=""); [f.box(D, -4.75, 4.75, g + y, g + y + .04, .0, .025, PL("#6f7578"), skip="b") for y in np.arange(.05, 2.98, .12)]; f.box(G, -4.75, 4.75, g + 3.0, g + 3.2, -.3, .25, M("#dcdfe0", "stucco"), skip=""); fence_(h, tuple(p0), tuple(p1), g - 1, g + 2.6)
    f.box(D, -4.3, -3.85, g + 1.35, g + 1.85, .025, .05, PL("#eef0ec"), skip="b") if f.t @ E_ > 0 else f.box(D, 3.85, 4.3, g + 1.35, g + 1.85, .025, .05, PL("#eef0ec"), skip="b")
    # ── 계단: 은빛 무늬 쇠판 세 단, 검은 계단 열넷, 위의 참과 유리문 ──
    s0, s1 = 6.12, 9.4; yb = (float(gw) - float(g)) * .5; st, bks = M("#a3a8aa", "panel"), M("#1c1b1d", "stucco"); n1, n2 = 3, 14; zz = 1.05; y = yb
    def step_(z1, z0, yt, c): B(G, s0, s1, yt - .5, yt, z0, z1, c, skip="b"); W.raster.append(([UV(s0, z0), UV(s1, z0), UV(s1, z1), UV(s0, z1)], g + yt))
    for k in range(n1): y += .165; step_(zz, zz - .36, y, st); B(D, s0, s1, y - .03, y + .004, zz - .02, zz + .012, "#c9cdce", skip="b"); zz -= .36
    dy = (fl - y) / n2; dz = (zz + 3.35) / n2
    for k in range(n2): y += dy; step_(zz, zz - dz, y, bks); B(D, s0, s1, y - .03, y + .004, zz - .03, zz + .008, "#3a393c", skip="b"); zz -= dz
    B(G, .6, 16.0, fl - .3, fl, -4.5, -3.35, bks); W.raster.append(([UV(s0, -4.45), UV(s1, -4.45), UV(s1, -3.3), UV(s0, -3.3)], g + fl))
    B(G, .6, s0 - .12, fl - .3, fl, -3.4, -.35, bks); B(G, s1 + .12, 16.0, fl - .3, fl, -3.4, -.35, bks)                                     # 진열대 뒤의 안쪽 바닥
    for u, z in ((s0, 1), (s1, -1)): B(G, u - (.14 if z > 0 else 0), u + (0 if z > 0 else .14), yb - .6, fl + .05, -3.35, .0, ("#8f9496", "stucco")); [B(D, u - (.16 if z > 0 else -.14), u + (.02 if z > 0 else .16), yy, yy + .035, -3.3, .0, "#6f7578") for yy in np.arange(yb + .1, fl, .12)]; fence_(h, UV(u, .9), UV(u, -4.5), g - 1, g + 4.6)
    fence_(h, UV(s0, -4.3), UV(s1, -4.3), g + 2, g + 5)
    # 안쪽: 자주 벽과 매표소, 유리문, 토스트 가게, 파란 거꾸로 기둥 둘
    B(G, .55, 1.95, fl, 4.8, -1.7, -1.2, ("#5a1f28", "stucco")); [W.sign(F, 1.25, g + y, -1.18, 1.4, .38, t, ("#5a1f28", "#e6e4de"), bare=True) for y, t in ((4.45, "AeKwan"), (4.1, "Multiplex"), (3.75, "Cinema"))]
    B(G, 1.95, 5.2, fl, 4.8, -2.1, -1.8, ("#1e3a33", "stucco")); W.sign(F, 3.35, g + 4.45, -1.78, 2.6, .55, "BOX OFFICE", ("#1e3a33", "#e0912c"), bare=True); B(D, 2.5, 4.6, fl + .3, 4.15, -1.8, -1.77, "#0f1315", skip="b"); disc_(D, 2.1, 4.5, .2, -1.15, "#c2262c")
    for u in (6.45, 7.45, 8.45): W.F.quad(F.uv(u, -4.44), F.uv(u + .95, -4.44), g + fl, g + fl + 1.68, M("#2a3438", "plain"), "door", n=1, ch=1.68, seed=7, sash="silver"); B(D, u + .2, u + .75, fl + .45, fl + 1.25, -4.43, -4.41, ("#b9d3de", "#e6dfc9", "#cfe0cc")[int(u) % 3], skip="b")
    B(G, 10.2, 10.6, fl, 4.8, -4.45, -3.6, ("#1a5f52", "stucco")); shopglass(h, F, 11.0, 15.4, g + fl, (g + 4.35) - (g + fl), kd=4, n=3, sash="silver", back="#3a3f40", z=-3.3, seed=12); B(D, 11.0, 15.6, 4.35, 4.78, -3.32, -3.24, "#6f7678"); disc_(D, 12.5, 4.57, .15, -3.22, "#b8242c"); W.sign(F, 13.5, g + 4.56, -3.22, 2.0, .42, "Toast-one", ("#6f7678", "#f0efea"), bare=True)
    for u, z in ((5.85, -2.9), (10.05, -2.3)):
        for (ya, wa), (yb_, wb), c in (((fl - .55, .36), (3.75, .46), BL2), ((3.75, .46), (3.92, .49), YL), ((3.92, .49), (4.8, .6), BL2)):
            P4 = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            for (a, b), (c2, d2) in zip(P4, P4[1:] + P4[:1]): v = [F.p(u + a * wa, g + ya, z + b * wa), F.p(u + c2 * wa, g + ya, z + d2 * wa), F.p(u + c2 * wb, g + yb_, z + d2 * wb), F.p(u + a * wb, g + yb_, z + b * wb)]; G.quad(*v, M(c, "stucco")); G.quad(*v[::-1], M(c, "stucco"))
    h.spots = {**getattr(h, "spots", {}), "aekwan": [round(UV(8, 2.0)[0], 2), round(float(h.gy(*UV(8, 2.0))) + .08, 2), round(UV(8, 2.0)[1], 2)]}
