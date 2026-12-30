"""구역 J10: 자유공원서로 — 광장 어귀에서 언덕을 끼고 북쪽으로 내려가는 길, 붉은 지붕 공중화장실, '인천자유공원' 세움 간판과 주차장 — 과 그 서쪽 언덕 위의 운동 기구 숲. (2026-12-30)

자리: 카카오 거리사진(2025년 7월) 열 곳, 위성사진(2.5배), OSM 길 줄을 맞대어 쟀어요(서로 1~2 m 안에서 맞음). 화장실·창고·간판·큰 플라타너스는 거리사진의 각도로, 주차장 테두리는 위성사진으로 잡았어요.
높이: 거리사진의 길 굽이와 카카오 자전거 길의 고도(광장 58 · 화장실 앞 57~60 · 북쪽 끝 50)를 맞대어 셈했어요. 언덕 꼭대기는 길보다 7 m 쯤 높아요(거리사진에서 올려다본 각도).
어림한 것: 운동 기구 하나하나의 자리와 수, 언덕으로 오르는 흙길의 굽이, 화장실 뒤쪽, 창고의 깊이, 세워 둔 차, 울타리 너머 비탈과 옹벽의 높이, 나무의 자리.
비운 것: 읽히지 않는 안내판과 현수막, 전광판의 글씨."""
from cnkit import *
from paeru_jayu1 import hedge, bench
from paeru_jayu2 import tw
from paeru_jayu4 import rockw
from jayu_zones import Z10
ZONE = Z10
CP = [(407.2, -17.0), (407.1, -18.5), (405.6, -25), (403.7, -33.5), (400.7, -44), (396.4, -53.5), (391.9, -63), (388.6, -72), (387.2, -81), (388.2, -90), (391.6, -102), (395.6, -116), (399.8, -130.6), (402.8, -140.2), (405.2, -150.2), (407.8, -159.8), (410.2, -170), (412.5, -180), (416.8, -199), (419.4, -211), (421.0, -220.5)]      # 찻길 가운데(남 → 북)
YR = ([-220, -210, -200, -180, -160, -140, -120, -100, -88, -76, -60, -35, -18.5], [42.0, 42.35, 43.1, 44.3, 45.35, 46.45, 47.55, 48.55, 49.15, 49.6, 49.85, 49.75, 49.55])
yr = lambda z: np.interp(z, *YR)
C_ = np.array(curve(CP, 4)); T_ = np.gradient(C_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N_ = np.c_[T_[:, 1], -T_[:, 0]]; N_ = np.where((N_[:, 0] > 0)[:, None], -N_, N_)      # N_: 서쪽(언덕 쪽)
CLN = LineString(C_)
HR = lambda z: float(np.interp(z, [-32, -24, -18.5], [2.1, 2.45, 2.78])); SW = lambda z: float(np.interp(z, [-40, -18.5], [2.6, 3.1])); SE = lambda z: float(np.interp(z, [-30, -18.5], [2.55, 2.4]))
def off(d, z0=-16, z1=-222): return [tuple(p + n * (d(p[1]) if callable(d) else d)) for p, n in zip(C_, N_) if z1 <= p[1] <= z0]      # d>0: 서쪽
def at(z, d=0.):
    i = int(np.argmin(abs(C_[:, 1] - z))); return tuple(map(float, C_[i] + N_[i] * d))
def dirn(z): i = int(np.argmin(abs(C_[:, 1] - z))); return T_[i], N_[i]
wo, eo = (lambda z: HR(z) + SW(z)), (lambda z: -HR(z) - SE(z))
_J = json.load(open(os.path.join(HERE, "join_paeru_jayu10.json"))) if os.path.exists(os.path.join(HERE, "join_paeru_jayu10.json")) else []
CTL = [(*(C_[i] + N_[i] * d), float(yr(C_[i][1]))) for i in range(0, len(C_), 3) for d in (-4.6, -2, 0, 2, 4.8)] + [(402, -186, 43.9), (404, -202, 43.0), (408, -212, 42.4)] + [(v[0], v[1], v[2][0]) for v in _J[::2] if v[1] < -182 and v[0] < 412]
GONE = []
EX = [(360.6, -49.5), (365.5, -55.0), (376.5, -53.0), (383.0, -46.5), (384.2, -37.5), (378.8, -31.8), (370.5, -31.0), (363.6, -36.0)]                       # 운동 기구 마당
TR = [(395.0, -10.0), (391.6, -14.4), (388.6, -19.2), (385.6, -24.8), (381.6, -30.6), (377.6, -35.5)]                                       # 헌수비 계단 위에서 언덕으로 오르는 흙길
YB = 46.2                                                                        # 화장실 바닥
B1, B2 = (np.array([392.6, -139.4]), np.array([395.5, -149.0])), (np.array([399.0, -153.4]), np.array([401.1, -161.2]))              # 두 채의 길 쪽 벽(남 → 북)
LOT = [(409.0, -181.3), (402.6, -183.2), (398.2, -186.4), (398.8, -203.0), (407.6, -215.2), (412.0, -219.6)]                            # 주차장: 남동 → 서 → 북

def toilet(h, a, b, dep, flip):
    """공중화장실 한 채: 흰 벽, ㄱ자 유리벽돌 창, 초록 틀 들창 다섯, 빛깔 타일 몇 장, 붉은 우진각 지붕"""
    G, D, W = h.W.G, h.W.D, h.W; L = float(np.hypot(*(b - a))); t = (b - a) / L; n = np.array([-t[1], t[0]]); n = n if n[0] > 0 else -n; f = Fr(a, t, n); wh, H_ = M("#edeae1", "stucco"), 2.95; f.box(G, 0, L, YB - 2.2, YB + H_, -dep, 0, wh, skip="")
    U = lambda x0, x1: (L * (1 - x1), L * (1 - x0)) if flip else (L * x0, L * x1)
    def gblk(x0, x1, y0, y1):
        u0, u1 = U(x0, x1); f.box(D, u0, u1, YB + y0, YB + y1, .0, .03, PL("#b9b39c"), skip="b"); nx, ny = max(1, round((u1 - u0) / .2)), max(1, round((y1 - y0) / .2)); c = PL("#e2dfd2")
        for i in range(nx + 1): u = u0 + (u1 - u0) * i / nx; f.box(D, u - .012, u + .012, YB + y0, YB + y1, .03, .045, c, skip="b")
        for j in range(ny + 1): y = YB + y0 + (y1 - y0) * j / ny; f.box(D, u0, u1, y - .012, y + .012, .03, .045, c, skip="b")
    gblk(.155, .255, .45, 2.0); gblk(.155, .355, 2.0, 2.78); gblk(.715, .875, 2.0, 2.78); gblk(.80, .875, .75, 2.0)
    u0, u1 = U(.36, .71); f.box(D, u0, u1, YB + 1.92, YB + 2.8, .0, .05, PL("#2f423b"), skip="b")
    for k in range(5): p, q = u0 + (u1 - u0) * (k + .08) / 5, u0 + (u1 - u0) * (k + .92) / 5; G.quad(f.p(p, YB + 1.99, .26), f.p(q, YB + 1.99, .26), f.p(q, YB + 2.72, .06), f.p(p, YB + 2.72, .06), PL("#9fb0ae")); G.quad(f.p(q, YB + 1.99, .25), f.p(p, YB + 1.99, .25), f.p(p, YB + 2.72, .05), f.p(q, YB + 2.72, .05), PL("#33463f"))
    for x, y, w, hh, c in ((.02, .95, .035, .5, "#cf9a9b"), (.335, .32, .055, .42, "#a9b9ae"), (.525, 1.05, .05, .42, "#ead69a"), (.58, 1.05, .05, .42, "#b4c2b6"), (.735, .62, .05, .42, "#d6a32c"), (.92, 1.05, .035, .42, "#a9b9ae")): p, q = U(x, x + w); f.box(D, p, q, YB + y, YB + y + hh, .0, .012, PL(c), skip="b")
    o = .5; rf, tr = M("#a4474c", "tiles"), PL("#bd7c81"); y0, y1 = YB + H_, YB + H_ + 1.45; P = [f.p(u, y0, v) for u, v in ((-o, o), (L + o, o), (L + o, -dep - o), (-o, -dep - o))]; r = dep / 2 + o; R0, R1 = f.p(r - o, y1, -dep / 2), f.p(L + o - r, y1, -dep / 2)
    G.quad(P[0], P[1], R1, R0, rf); G.quad(P[2], P[3], R0, R1, rf); G.tri(P[1], P[2], R1, rf); G.tri(P[3], P[0], R0, rf); f.box(G, -o, L + o, y0 - .14, y0, -dep - o, o, tr, skip="")
    q = [f.uv(0, 0), f.uv(L, 0), f.uv(L, -dep), f.uv(0, -dep)]; W.fences += [[*(round(float(v), 2) for v in (*q[i], *q[(i + 1) % 4])), round(YB - 2, 2), round(YB + 3, 2)] for i in range(4)]
    return f, L

def porch(h, f1, L1, f2):
    """두 채 사이의 마당: 분홍 테를 두른 둥근 아치 셋과 흰 기둥, 하늘빛 유리 지붕, 분홍 경사로와 흰 난간"""
    G, D, W = h.W.G, h.W.D, h.W; wh, pk = M("#efece4", "stucco"), PL("#d58f92"); a, b = np.array(f1.uv(L1, -.35)), np.array(f2.uv(0, -.35)); m = (a + b) / 2; d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]); n = n if n[0] > 0 else -n; s = np.hypot(*(b - a)) / 2
    P = [m + d * s * x + n * 2.3 * math.sqrt(max(0, 1 - (x * .98) ** 2)) ** .8 for x in (-1, -.62, -.2, .2, .62, 1)]; yb, yt = YB + 2.35, YB + 3.25
    for k, (p, q) in enumerate(zip(P, P[1:])):
        L = float(np.hypot(*(q - p))); t = (q - p) / L; nn = np.array([-t[1], t[0]]); nn = nn if nn @ n > 0 else -nn; f = Fr(p, t if cr2(t, nn) > 0 else -t, nn); f = f if cr2(t, nn) > 0 else Fr(q, -t, nn); K = 10; r = L / 2 - .12; y0 = yb - .55
        for i in range(K):                                                       # 아치 위 벽
            u0, u1 = L * i / K, L * (i + 1) / K; h_ = lambda u: y0 + (math.sqrt(max(0, r * r - (u - L / 2) ** 2)) if abs(u - L / 2) < r else 0) * .8; e0, e1 = h_(u0), h_(u1)
            for z_, sg in ((0, 1), (-.22, -1)): q4 = [f.p(u0, e0, z_), f.p(u1, e1, z_), f.p(u1, yt, z_), f.p(u0, yt, z_)]; G.quad(*(q4 if sg > 0 else q4[::-1]), wh)
            G.quad(f.p(u0, e0, -.22), f.p(u1, e1, -.22), f.p(u1, e1, 0), f.p(u0, e0, 0), pk); D.quad(f.p(u0, e0, .012), f.p(u1, e1, .012), f.p(u1, e1 + .1, .012), f.p(u0, e0 + .1, .012), pk)
        f.box(D, 0, L, yt, yt + .09, -.26, .05, pk, skip="")
    for p in P[1:-1]: cone_(G, p[0] - n[0] * .11, p[1] - n[1] * .11, YB - .3, .16, .15, 2.15, PL("#f1eee7"), n=12); W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), .2, round(YB - .4, 2), round(YB + 2.4, 2)])
    c = np.array([394.6, -152.6]); y0 = YB + 3.1; cone_(G, c[0], c[1], y0 - .75, 2.15, 2.15, .75, wh, n=24); gl, rb = PL("#8fc7bd"), PL("#d8efe9")                # 유리 지붕
    for j in range(5):
        a0, a1 = math.pi / 2 * j / 5, math.pi / 2 * (j + 1) / 5
        for i in range(16): t0, t1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16; q = [V(c[0] + 2.05 * math.cos(e) * math.cos(t), y0 + 1.25 * math.sin(e), c[1] + 2.05 * math.cos(e) * math.sin(t)) for e, t in ((a0, t0), (a1, t0), (a1, t1), (a0, t1))]; G.quad(*q, gl); D.beam(q[0] * 1., q[1] * 1., .035, .035, rb); i % 2 == 0 and D.beam(q[0], q[3], .03, .03, rb)
    # 안쪽 뒷벽과 유리문
    w0, w1 = np.array(f1.uv(L1, -3.6)), np.array(f2.uv(0, -3.6)); L = float(np.hypot(*(w1 - w0))); t = (w1 - w0) / L; f = Fr(w0, t, np.array([-t[1], t[0]])) if -t[1] > 0 else Fr(w0, t, np.array([t[1], -t[0]])); f.box(G, 0, L, YB - 1.5, YB + 2.9, -.2, 0, wh, skip=""); f.box(D, L * .3, L * .3 + 1.5, YB, YB + 2.15, .0, .04, PL("#6b3a33"), skip="b"); f.box(D, L * .3 + .1, L * .3 + 1.4, YB + .08, YB + 2.05, .04, .06, PL("#3b4a48"), skip="b"); W.fences.append([*(round(float(v), 2) for v in (*w0, *w1)), round(YB - 1, 2), round(YB + 3, 2)])
    for fr_, u, s_ in ((f1, L1, 1), (f2, 0., -1)):                              # 두 채의 마당 쪽 문
        p, q_, nn = np.array(fr_.uv(u, -1.2)), np.array(fr_.uv(u, -2.15)), fr_.t * s_; t = (q_ - p) / np.hypot(*(q_ - p)); e = Fr(p, t, nn) if cr2(t, nn) > 0 else Fr(q_, -t, nn); e.box(D, 0, .95, YB, YB + 2.1, .0, .05, PL("#2f5b4e"), skip="b"); e.box(D, .08, .87, YB + .1, YB + 2.0, .05, .06, PL("#a7bdb6"), skip="b")

def machines(h):
    """운동 기구 숲(사진): 크림빛 틀에 초록 판 기구, 검은 기둥 기구, 바퀴 돌리기, 철봉, 나무 기둥, 윗몸 일으키기, 밤색 걸상"""
    G, D, W = h.W.G, h.W.D, h.W; cr, gn, bk, br, gy = PL("#e6e2d3"), PL("#1f6b58"), PL("#2b2d30"), M("#6b4a3a", "wood"), PL("#8d9194"); q = np.random.default_rng(77)
    def fr(x, z, a): return Fr(np.array([x, z]), np.array([math.cos(a), math.sin(a)]))
    def green(x, z, a):
        f, g = fr(x, z, a), h.gy(x, z); f.box(G, -.42, .42, g - .05, g + .06, -.3, .3, gn, skip="d"); [f.box(G, s * .24 - .05, s * .24 + .05, g, g + 1.75, -.05, .05, cr, skip="d") for s in (-1, 1)]; D.beam(f.p(-.24, g + 1.75, 0), f.p(0, g + 1.92, 0), .1, .1, bk); D.beam(f.p(.24, g + 1.75, 0), f.p(0, g + 1.92, 0), .1, .1, bk); f.box(G, -.19, .19, g + .55, g + 1.55, -.03, .03, gn, skip=""); [f.box(D, -.11, .0, g + 1.38 - .24 * k, g + 1.5 - .24 * k, .03, .035, PL("#e8ecea"), skip="b") for k in range(3)]
        for s in (-1, 1): P = [f.p(s * .24, g + 1.45, 0), f.p(s * .62, g + 1.42, .15), f.p(s * .85, g + 1.5, .5)]; [D.beam(u, v, .05, .05, cr) for u, v in zip(P, P[1:])]; f.box(D, -.16, .16, g + .42, g + .48, s * .5 - .14, s * .5 + .14, bk, skip=""); D.beam(f.p(0, g + .3, 0), f.p(0, g + .42, s * .5), .05, .05, cr)
        W.fences.append([round(x, 2), round(z, 2), .5, round(g - .3, 2), round(g + 1.9, 2)])
    def black(x, z, a):
        f, g = fr(x, z, a), h.gy(x, z); f.box(G, -.09, .09, g - .05, g + 1.8, -.06, .06, bk, skip="d"); f.box(D, -.07, .07, g + .95, g + 1.55, .06, .066, PL("#c9cdcf"), skip="b"); [f.box(D, -.05, .05, g + 1.5 - .1 * k, g + 1.52 - .1 * k, .066, .07, PL("#6d7376"), skip="b") for k in range(5)]
        for s in (-1, 1): P = [f.p(s * .09, g + .75, 0), f.p(s * .55, g + .8, 0), f.p(s * .62, g + .42, .1), f.p(s * 1.0, g + .36, .12)]; [D.beam(u, v, .055, .055, gy) for u, v in zip(P, P[1:])]; f.box(D, s * .95 - .18, s * .95 + .18, g + .36, g + .42, -.05, .3, bk, skip="")
        W.fences.append([round(x, 2), round(z, 2), .45, round(g - .3, 2), round(g + 1.8, 2)])
    def wheel(x, z, a):
        f, g = fr(x, z, a), h.gy(x, z); f.box(G, -.07, .07, g - .05, g + 1.75, -.07, .07, cr, skip="d"); f.box(G, -.3, .3, g - .05, g + .05, -.3, .3, gn, skip="d")
        for s in (-1, 1): c = f.p(s * .42, g + 1.35, 0); R = [c + (f.p(0, 0, 1) - f.p(0, 0, 0)) * .36 * math.cos(e) + V(0, .36 * math.sin(e), 0) for e in np.linspace(0, 2 * math.pi, 15)]; [D.beam(u, v, .035, .035, cr) for u, v in zip(R, R[1:])]; D.beam(R[0], R[7], .025, .025, cr); D.beam(R[3], R[10], .025, .025, cr); D.beam(f.p(0, g + 1.35, 0), c, .04, .04, cr)
        W.fences.append([round(x, 2), round(z, 2), .5, round(g - .3, 2), round(g + 1.8, 2)])
    def bar(x, z, a):
        f, g = fr(x, z, a), h.gy(x, z); Y = (2.2, 1.9, 1.6); [D.beam(f.p(k * 1.6, g - .1, 0), f.p(k * 1.6, g + Y[min(k, 2)] + .1, 0), .075, .075, bk) for k in range(3)]; [D.beam(f.p(k * 1.6, g + Y[k], 0), f.p((k + 1) * 1.6, g + Y[k], 0), .035, .035, gy) for k in range(2)]; [W.fences.append([round(f.uv(k * 1.6, 0)[0], 2), round(f.uv(k * 1.6, 0)[1], 2), .12, round(g - .3, 2), round(g + 2, 2)]) for k in range(3)]
    def posts(x, z, a):
        f, g = fr(x, z, a), h.gy(x, z)
        for s, H in ((-.4, 1.3), (.4, 1.35)): f.box(G, s - .07, s + .07, g - .1, g + H, -.07, .07, br, skip="d")
        f.box(D, -.35, .35, g + .3, g + .36, -.2, .25, gy, skip=""); W.fences.append([round(x, 2), round(z, 2), .45, round(g - .3, 2), round(g + 1.3, 2)])
    def situp(x, z, a):
        f, g = fr(x, z, a), h.gy(x, z); G.quad(f.p(-.2, g + .32, -.75), f.p(-.2, g + .55, .75), f.p(.2, g + .55, .75), f.p(.2, g + .32, -.75), bk); [D.beam(f.p(s * .2, g, v), f.p(s * .2, g + y, v), .05, .05, cr) for s in (-1, 1) for v, y in ((-.7, .32), (.7, .54))]; D.beam(f.p(-.3, g + .78, .8), f.p(.3, g + .78, .8), .05, .05, bk); D.beam(f.p(0, g + .5, .75), f.p(0, g + .78, .8), .05, .05, cr); W.fences.append([round(x, 2), round(z, 2), .6, round(g - .3, 2), round(g + .7, 2)])
    for fn, x, z, a in ((green, 381.0, -41.2, .3), (green, 377.6, -47.8, 2.2), (green, 366.6, -50.4, 1.2), (green, 368.8, -34.8, .2), (green, 380.2, -36.8, 2.8), (wheel, 374.8, -38.4, .5), (wheel, 371.6, -49.0, 1.4), (wheel, 366.0, -40.0, 2.3), (black, 377.6, -42.6, .8), (black, 370.6, -43.4, 2.6), (black, 373.8, -45.2, .2), (black, 366.8, -45.2, 1.8), (black, 374.0, -34.2, 1.1), (bar, 369.0, -51.6, .35), (bar, 364.6, -42.6, 1.9), (posts, 375.4, -41.4, .4), (posts, 379.4, -45.4, 1.6), (posts, 370.2, -39.0, 2.2), (situp, 373.4, -50.6, .5), (situp, 380.6, -48.2, 1.1), (situp, 367.6, -37.6, 2.4), (situp, 377.2, -36.4, .1)): fn(x, z, a)
    for x, z, d in ((374.6, -52.4, (-.1, 1)), (370.6, -53.4, (-.1, 1)), (363.4, -47.0, (1, .3)), (382.6, -43.6, (-1, .1))): bench(h, x, z, d)

def signarch(h):
    """'인천자유공원' 세움 간판(거리사진): 결을 새긴 잿빛 아치 기둥, 검은 바탕에 흰 세로 글씨, 아래 날씨 화면(글씨는 비움), 옆으로 이어진 앉음돌과 등받이"""
    G, D, W = h.W.G, h.W.D, h.W; T, N = dirn(-176.4); p = np.array(at(-176.4, 5.55)); n = -N; f = Fr(p, T if cr2(T, n) > 0 else -T, n); g = h.gy(*p); c, c2 = M("#a9b2ba", "stucco"), PL("#c3cad0"); R, y1 = .62, g + 4.78
    [f.box(G, s * .5 - .12, s * .5 + .12, g - .4, y1, -.24, .24, c, skip="d") for s in (-1, 1)]; f.box(G, -.62, .62, g + .72, y1, -.2, .2, c, skip=""); E = [(R * math.cos(e), y1 + R * math.sin(e)) for e in np.linspace(0, math.pi, 13)]
    for (a0, b0), (a1, b1) in zip(E, E[1:]): G.tri(f.p(0, y1, .24), f.p(a0, b0, .24), f.p(a1, b1, .24), c); G.tri(f.p(0, y1, -.24), f.p(a1, b1, -.24), f.p(a0, b0, -.24), c); G.quad(f.p(a0, b0, .24), f.p(a0, b0, -.24), f.p(a1, b1, -.24), f.p(a1, b1, .24), c)
    for r in (.56, .48, .40, .33): Q = [f.p(r, g + 2.7, .25)] + [f.p(r * math.cos(e), y1 + r * math.sin(e), .25) for e in np.linspace(0, math.pi, 13)] + [f.p(-r, g + 2.7, .25)]; [D.beam(u, v, .03, .03, c2) for u, v in zip(Q, Q[1:])]
    f.box(D, -.27, .27, g + 2.62, y1 + .12, .2, .27, PL("#24282c"), skip="b"); W.sign(f, 0, g + 3.76, .29, .42, 2.05, "인천자유공원", ("#24282c", "#f1f3f4"), vertical=True, bare=True); f.box(D, -.4, .4, g + .78, g + 2.6, .2, .3, PL("#1b1e20"), skip="b"); f.box(D, -.35, .35, g + .86, g + 2.52, .3, .31, PL("#3f8a55"), skip="b"); f.box(D, -.35, .35, g + 1.75, g + 2.52, .31, .314, PL("#5fae6d"), skip="b"); W.disc(D, f, .2, g + 2.1, .32, .1, PL("#eef4d2"), 12); [f.box(D, -.28, .05, g + 1.3 - .12 * k, g + 1.35 - .12 * k, .31, .316, PL("#dfeee2"), skip="b") for k in range(3)]
    W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.62, 0), *f.uv(.62, 0))), round(g - .5, 2), round(g + 5.3, 2)])
    L = off(lambda z: 4.78 + .25 * math.sin((z + 175.5) / 9 * math.pi), -167.0, -175.7); l_ = LineString(L); y = lambda v: h.gy(*l_.interpolate(v).coords[0]); h.wall(L, lambda v: y(v) + .46, M("#a7adb2", "stucco"), th=.75, side=tw(l_, (400, -171)), y0=lambda v: y(v) - .5, step=.8); lo = LineString([tuple(np.array(q) + dirn(q[1])[1] * .42) for q in L]); m = int(l_.length / .8)
    for k in range(m): a, b = (np.array(lo.interpolate(l_.length * (k + e) / m).coords[0]) for e in (.01, .99)); D.beam(V(a[0], y(l_.length * k / m) + .49, a[1]), V(b[0], y(l_.length * (k + 1) / m) + .49, b[1]), .62, .05, M("#8a5a48", "hwood"))
    lb = LineString([tuple(np.array(q) + dirn(q[1])[1] * .8) for q in L]); h.rail(list(lb.coords), .62, "#b9bfc3", 1.9, 1, .05, y=lambda v: y(min(v, l_.length)) + .42, block=False)

def shed(h):
    """하늘빛 골판 창고(거리사진): 흰 벽 아래는 하늘빛, 쇠살 창 셋과 문 둘, 흰 천막 지붕"""
    G, D, W = h.W.G, h.W.D, h.W; a, b = np.array([401.4, -166.6]), np.array([404.0, -177.2]); L = float(np.hypot(*(b - a))); t = (b - a) / L; n = np.array([-t[1], t[0]]); n = n if n[0] > 0 else -n; f = Fr(a, t, n); g = h.gy(*(a + b) / 2) if 0 else float(h.gy(402.7, -172.0)); f.box(G, 0, L, g - 1.0, g + .95, -3.0, 0, M("#7fb2d6", "rib"), skip=""); f.box(G, 0, L, g + .95, g + 2.35, -3.0, 0, M("#dfe2df", "rib"), skip=""); f.box(G, -.12, L + .12, g + 2.35, g + 2.52, -3.15, .16, M("#d9d7d0", "stucco"), skip="")
    for u, w in ((1.7, 1.1), (4.3, 1.1), (6.9, 1.0)): f.box(D, u, u + w, g + 1.05, g + 1.85, .0, .03, PL("#5d6769"), skip="b"); grille(h, f, u + w / 2, g + 1.05, w, .8, "#c9ccca", .07, .12)
    for u in (3.1, 8.7): f.box(D, u, u + .85, g + .05, g + 2.0, .0, .04, PL("#e6e7e3"), skip="b"); f.box(D, u + .08, u + .14, g + .95, g + 1.05, .04, .07, PL("#6b7073"), skip="b")
    q = [f.uv(0, 0), f.uv(L, 0), f.uv(L, -3), f.uv(0, -3)]; W.fences += [[*(round(float(v), 2) for v in (*q[i], *q[(i + 1) % 4])), round(g - .8, 2), round(g + 2.5, 2)] for i in range(4)]
    c = np.array([398.9, -181.6]); y = h.gy(*c); G.cbox((c[0], y + 1.2, c[1]), (6.0, 2.5, 2.4), M("#3d4f4a", "rib"), .1); W.fences.append([396.0, -181.6, 401.9, -181.6, round(y - .5, 2), round(y + 2.5, 2)]); W.fences.append([401.9, -182.8, 401.9, -180.4, round(y - .5, 2), round(y + 2.5, 2)])

def build():
    h = Hand("j10", ZONE, CTL, seed=1010, join="paeru_jayu10"); h.snap = 1; W, R, G, D = h.W, h.R, h.W.G, h.W.D; Pg = lambda q: Polygon(q).buffer(0); J = [(v[0], v[1], v[2][0]) for v in h.J]
    KW, KE, WW_, EE_ = off(HR), off(lambda z: -HR(z)), off(wo), off(eo); road = Pg([*KW, *KE[::-1]]).intersection(h.Z); wks = Pg([*WW_, *KW[::-1]]).intersection(h.Z); wke = Pg([*KE, *EE_[::-1]]).intersection(h.Z); lot = Pg([*LOT, *[p for p in WW_ if p[1] < -181][::-1]]).intersection(h.Z)
    yw = lambda z: float(np.interp(z, [-128, -122, -100, -60, -30, -18.5], [.22, .35, .72, .74, .72, .45]))                                # 서쪽 담 높이(보도에서)
    LWA = [p for p in WW_ if -127.5 < p[1] <= -18.6]; LEA = [p for p in EE_ if p[1] <= -18.6 and p[1] > -219.5]
    apr = Pg([*[p for p in WW_ if -139.0 > p[1] > -166.4], (398.0, -166.4), (396.0, -165.0), (401.1, -161.4), tuple(B2[0]), tuple(B1[1]), tuple(B1[0]), (391.6, -136.6), (380, -132.4), (380.5, -136.2), (391.0, -139.0)]).buffer(.01)
    ap_ = Pg([*[p for p in WW_ if -137.6 > p[1] > -166.4], (400.6, -166.4), tuple(B2[1] + (-.2, -.2)), tuple(B2[0]), tuple(B1[1]), tuple(B1[0] + (0, .1)), (391.8, -138.9)]).buffer(0).intersection(h.Z)
    # ── 단 ──
    flo = h.level(Pg([tuple(B1[1] + (-3.2, 1.0)), tuple(B1[1]), (396.9, -147.6), (399.75, -146.9), at(-152.4, 4.85), (399.4, -153.0), tuple(B2[0]), tuple(B2[0] + (-3.6, -1.0))]).intersection(h.Z), YB, fit=False)
    exg = Pg(EX).buffer(.6); tl = LineString(TR); ty = lambda v: float(np.interp(v / tl.length, [0, .85, 1], [51.0, 57.0, 57.0])); trz = tl.buffer(.85, cap_style=2).difference(exg).intersection(h.Z)
    y_ = lambda z: float(yr(z)) + .06; pw = Pg([(393.2, -137.9), (386.5, -136.7), (379.5, -134.9), (379.0, -136.9), (386.0, -138.8), (392.6, -139.9)]).intersection(h.Z); jx = min(J, key=lambda v: math.dist(v[:2], (381.0, -136.0)))[2]; pl_ = LineString([(393.0, -139.0), (386.4, -137.7), (380.6, -136.0)])
    WS = [(*(np.array(p) + dirn(p[1])[1] * .45), y_(p[1]) + yw(p[1]) + .02) for p in LWA[::3]] + [(*(np.array(p) + dirn(p[1])[1] * 1.9), y_(p[1]) + yw(p[1]) + .5) for p in LWA[1::3]] + [(*(np.array(p) + dirn(p[1])[1] * 6.0), y_(p[1]) + yw(p[1]) + (2.4 if p[1] > -90 else 1.3)) for p in LWA[2::4] if -115 < p[1] < -30] + [(*at(z, 5.2), y_(z) + .25) for z in (-129, -132, -135)]
    WS += [(v[0], v[1], v[2]) for v in J[::2] if v[0] < CLN.interpolate(CLN.project(Point(v[0], v[1]))).x - 5.5 and v[1] > -166]; WS += [(*(np.array(p) + (np.array(p) - (372, -43)) / math.dist(p, (372, -43)) * 1.0), 56.95) for p in EX] + [(*(np.array(tl.interpolate(v).coords[0]) + (s, s * .5)), ty(v) + .05) for v in np.linspace(1, tl.length - 5, 7) for s in (-1.5, 1.5)]
    WS += [(389.6, -141.0, 46.6), (388.6, -146, 46.7), (390.6, -151, 46.6), (393.6, -157, 46.3), (395.2, -163, 45.6), (386, -141, 46.9), (388, -155, 46.4), (398.6, -164.6, 45.0), (393.6, -134.0, 46.9), (388, -128, 47.6)]
    from scipy.interpolate import RBFInterpolator
    WS += [(*at(z, d), float(yr(z)) + .06) for z in (-168, -171.5, -175, -178.5, -181) for d in (4.9, 8.0)] + [(v[0], v[1], v[2]) for v in J[::2] if v[0] < 398 and -184 < v[1] <= -166]; w_ = np.array(WS); w_ = w_[np.unique(np.round(w_[:, :2], 1), axis=0, return_index=True)[1]]; rb = RBFInterpolator(w_[:, :2], w_[:, 2], kernel="thin_plate_spline", smoothing=.2)
    tq, pq = np.linspace(0, tl.length, 40), np.linspace(0, pl_.length, 24); tp, pp = np.array([tl.interpolate(v).coords[0] for v in tq]), np.array([pl_.interpolate(v).coords[0] for v in pq]); tyv, pyv = np.array([ty(v) for v in tq]), np.array([np.interp(v / pl_.length, [0, .08, 1], [y_(-139), y_(-139), jx]) for v in pq])
    def upf(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; q_ = np.c_[x.ravel(), z.ravel()]; y = rb(q_); P_ = shapely.points(q_)
        for L_, pt, yv, r0, r1 in ((tl, tp, tyv, 1.0, 2.8), (pl_, pp, pyv, 1.2, 3.0)): d = shapely.distance(P_, L_); k = ((q_[:, None] - pt[None]) ** 2).sum(-1).argmin(1); w = 1 - sstep(r0, r1, d); y = y * (1 - w) + yv[k] * w
        w = 1 - sstep(.2, 3.0, shapely.distance(P_, exg)); return (y * (1 - w) + 57.0 * w).reshape(sh)
    up = h.level(Pg([*[p for p in WW_ if p[1] > -181.4], (398.4, -182.4), (394, -182.4), (340, -170), (340, -10), (391.0, -5.0), (398.4, -13.5), (401, -18.5)]).difference(unary_union([ap_, flo, wks, road, lot])).intersection(h.Z), upf); ex, trl, pw_ = exg.intersection(up), trz.intersection(up), pw.intersection(up)
    ES = [(*(np.array(p) - dirn(p[1])[1] * .8), y_(p[1]) - 1.9) for p in LEA[::3]] + [v for v in J[::2] if v[0] > CLN.interpolate(CLN.project(Point(v[0], v[1]))).x + 5.5]; dn = h.level(h.Z.difference(unary_union([road, wks, wke, up, ap_, pw, flo, ex, trl, lot])).intersection(Pg([*EE_, (440, -222), (440, -10)])), ES)
    # ── 바닥 ──
    q = np.random.default_rng(1010); red = "#b0675c"; h.add("road", road, col="#77777a"); h.add("walk", wks.union(wke).intersection(Pg([(330, 0), (450, 0), (450, -181.2), (330, -181.2)])), col="#bdbcb6", mat="slab", lift=.06); h.add("walk", wke, col="#bdbcb6", mat="slab", lift=.06); h.add("walk", wks, col="#8f959b", mat="bpave", lift=.06)
    h.add("walk", flo, on=flo, col="#c6bfae", mat="slab"); con = Pg([*[p for p in WW_ if -152.6 > p[1] > -166.4], *off(lambda z: wo(z) + 1.0, -152.6, -166.4)[::-1]]); bh = unary_union([LineString([tuple(B1[0] + (.55, 0)), tuple(B1[1] + (.55, .9))]).buffer(.5, cap_style=2), LineString([tuple(B2[0] + (.6, -.4)), tuple(B2[1] + (.6, 0))]).buffer(.5, cap_style=2)]).intersection(ap_).difference(flo)
    h.add("soil", bh, col="#5f5238", lift=.08); h.add("conc", con.intersection(ap_), col="#b4aa97", lift=.05); h.add("walk", ap_, col=red, mat="bpave", lift=.06); h.add("walk", pw_, on=up, col=red, mat="bpave", lift=.0)
    h.add("lot", lot, col="#66686b", mat="asph2", lift=.05); h.add("soil", trl, on=up, col="#8d7a5c"); h.add("soil", ex, on=up, col="#8b7a63"); lay = unary_union([LineString(LWA).buffer(.2, cap_style=2), LineString(LEA).buffer(.2, cap_style=2)]); h.add("soil", up.difference(lay), on=up, col="#655d3f"); h.used = h.used.union(lay.intersection(up.union(dn))); h.add("soil", dn, on=dn, col="#5f5a3e"); h.add("soil", h.Z.difference(h.used), col="#7d6f52")
    h.kerbed(("walk", "stone"), ("road",), gutter=.38)
    # ── 칠 ──
    YL, WH = "#dfb233", "#e9e7df"
    for d in (lambda z: HR(z) - .5, lambda z: -HR(z) + .5): L = off(d, -18.5, -219.6); h.paint([p for p in L if not (-133.4 < p[1] < -127.6)][:0] or [p for p in L if p[1] > -127.8], YL, .13); h.paint([p for p in L if -133.2 > p[1]], YL, .13)
    ang = lambda z: math.atan2(dirn(z)[1][1], dirn(z)[1][0]); h.bars(at(-130.5), ang(-130.5), 3.8, 3.2, 4, WH, .55)
    for z in (-59.5, -118.5): h.paint(Pg([at(z + 1.7, 1.5), at(z + 1.7, -1.5), at(z - 1.7, -1.5), at(z - 1.7, 1.5)]), YL, lift=.012); h.bars(at(z), ang(z), 3.0, 1.1, 5, "#77777a", .45)
    h.bars(at(-200.2), ang(-200.2), 3.4, 5.6, 5, YL, .5, "#e3e1da"); T = lambda z: dirn(z)[0]
    ftext(h, at(-99.0), T(-99), "30", 1.5, 2.6, WH); ftext(h, at(-148.4), T(-148), "통행", 2.3, 1.7, WH); ftext(h, at(-151.0), T(-151), "일방", 2.3, 1.7, WH)
    def arrow(z, s, L=1.6): t, m = T(z) * s, dirn(z)[1]; c = np.array(at(z)); h.paint(Pg([c + t * a + m * b for a, b in ((-L, -.08), (L * .3, -.08), (L * .3, -.34), (L, 0), (L * .3, .34), (L * .3, .08), (-L, .08))]), WH)
    arrow(-155.2, 1, 2.2); arrow(-209.0, -1); c = np.array(at(-212.2)); t, m = T(-212), dirn(-212)[1]; [h.paint([tuple(c - v * .8), tuple(c + v * .8)], WH, .13) for v in ((t + m) * .7071, (t - m) * .7071)]; ftext(h, at(-214.8), -t, "진입", 1.8, 1.3, WH); ftext(h, at(-216.8), -t, "금지", 1.8, 1.3, WH)
    for z in np.arange(-22, -181, -4.6): [h.paint(Pg([at(z, a), at(z, b), at(z - .32, b), at(z - .32, a)]), "#93928d", lift=.004, trim=False) for a, b in ((HR(z) + .25, wo(z) - .1), (-HR(z) - .25, eo(z) + .1))]
    for s in (1, -1): h.paint(Pg([at(-129.0, s * 2.45), at(-129.0, s * 3.05), at(-132.0, s * 3.05), at(-132.0, s * 2.45)]), YL if 0 else "#cf9a3a", lift=.013, trim=False)
    # 주차 칸
    T1, N1 = dirn(-196); P0 = np.array(at(-187.5, 4.85))
    for k in range(9): a = np.array(at(-190.5 - 2.75 * k, 4.95)); b = a + N1 * 4.9; Pg(LOT).buffer(.5).contains(Point(*b)) and h.paint([tuple(a), tuple(b)], WH, .11)
    h.paint([p for p in off(4.95, -182.5, -214.5)], WH, .11); h.bake()
    # ── 담과 울타리 ──
    gy_ = lambda l_: (lambda v: y_(l_.interpolate(v).y))
    for z0, z1, mat, col in ((-18.6, -39, "dia", "#8f877a"), (-39, -56, "rubble", "#a39a88"), (-56, -95, "stucco", "#a9a08d"), (-95, -127.5, "rubble", "#9a9182")):
        L = [p for p in LWA if z1 - .8 <= p[1] <= z0]; l_ = LineString(L); h.wall(L, lambda v, l_=l_: y_(l_.interpolate(v).y) + yw(l_.interpolate(v).y) - .08, col, mat=mat, th=.38, side=tw(l_, at((z0 + z1) / 2, 14)), capc="#b5b0a4", capw=.05, caph=.1, y0=lambda v, l_=l_: y_(l_.interpolate(v).y) - .5, step=1.6)
    bd = [p for p in WW_ if -127.0 > p[1] > -138.0]; l_ = LineString(bd); h.wall(bd, lambda v, l_=l_: y_(l_.interpolate(v).y) + .24, "#8d8375", mat="rubble", th=.22, side=tw(l_, at(-132, 12)), y0=lambda v, l_=l_: y_(l_.interpolate(v).y) - .4, step=1.4)
    lE = LineString(LEA); h.wall(LEA, lambda v: y_(lE.interpolate(v).y) + .36, "#aba48f", mat="ashlar", th=.36, side=tw(lE, at(-110, -14)), y0=lambda v: y_(lE.interpolate(v).y) - 3.2, capc="#b9b3a2", capw=.04, caph=.07, step=1.8)
    EF = off(lambda z: eo(z) - .2, -19.0, -219.5)
    for z0, z1, col, bars, pick in ((-19, -56, "#26282b", 2, .17), (-56, -80, "#c3c0b6", 4, None), (-80, -124, "#2a2c2f", 2, .17), (-124, -219.5, "#4b4a48", 2, .17)): L = [p for p in EF if z1 - .6 <= p[1] <= z0]; l_ = LineString(L); h.rail(L, 1.15, col, 2.35, bars, .045 if pick else .022, y=lambda v, l_=l_: y_(l_.interpolate(v).y) + .42, pick=pick)
    FL = [(402.6, -183.4), (398.4, -186.6), (399.0, -203.0), (407.8, -215.2)]; lf = LineString(FL); h.rail(FL, 1.05, "#8b7a63", 2.6, 3, .05); hedge(h, [tuple(p) for p in lf.parallel_offset(.9, "left" if tw(lf, (390, -195)) > 0 else "right", join_style=2).coords], .8, .9, .55, "shrub")
    # ── 화장실 ──
    for (a_, b_), dp in ((B1, 5.0), (B2, 5.4)): t_ = (b_ - a_) / np.hypot(*(b_ - a_)); m_ = np.array([t_[1], -t_[0]]); m_ = m_ if m_[0] < 0 else -m_; h.walls += [LineString([tuple(a_), tuple(b_)]), LineString([tuple(a_ + m_ * dp / 2), tuple(b_ + m_ * dp / 2)]), LineString([tuple(a_), tuple(a_ + m_ * dp)]), LineString([tuple(b_), tuple(b_ + m_ * dp)])]
    f1, L1 = toilet(h, *B1, 5.0, False); f2, L2 = toilet(h, *B2, 5.4, True); porch(h, f1, L1, f2); RL = [at(z, wo(z) - .03) for z in (-147.7, -149.3, -150.9, -152.6)]; l_ = LineString(RL); h.wall(RL, YB + .16, "#d38a86", mat="stucco", th=.18, side=tw(l_, (396, -150)), y0=YB - 1.4, step=.8); h.rail([tuple(np.array(p) + dirn(p[1])[1] * .1) for p in RL], .75, "#eeeeea", 1.3, 2, .045, y=lambda v: YB + .16, pick=.2); ne = [RL[-1], (float(B2[0][0]) + .3, float(B2[0][1]) + .25)]; h.wall(ne, YB + .16, "#d38a86", mat="stucco", th=.16, side=tw(LineString(ne), (400, -150)), y0=YB - 1.4, step=.8); I = [tuple(np.array(p) + dirn(p[1])[1] * 1.25) for p in RL[1:]]; h.rail(I, .8, "#eeeeea", 1.3, 2, .045, y=lambda v: YB)
    for L in ([tuple(B1[0] + (1.05, -.1)), tuple(B1[1] + (1.05, 1.0))], [tuple(B2[0] + (1.1, -.5)), tuple(B2[1] + (1.1, 0))]): l_ = LineString(L); h.wall(L, lambda v, l_=l_: h.gy(*l_.interpolate(v).coords[0]) + .12, "#c98f88", mat="stucco", th=.14, side=tw(l_, (390, -150)), y0=lambda v, l_=l_: h.gy(*l_.interpolate(v).coords[0]) - .3, step=1.2); hedge(h, [tuple(np.array(p) - (.52, 0)) for p in (l_.interpolate(.5).coords[0], l_.interpolate(l_.length - .4).coords[0])], .72, .55, .42, "shrub")
    e = Fr(np.array(f2.uv(L2, 0)), -f2.n if cr2(-f2.n, f2.t) > 0 else f2.n, f2.t); a, b = np.array(f2.uv(L2 + .75, .55)), np.array(f2.uv(L2 + .75, -1.35)); y0 = h.gy(*a); h.flight(a, b, 1.25, y0, YB, 6, col="#a9a59b", mat="stone"); tp_ = Fr(np.array(f2.uv(L2 + .75, -2.1)), f2.t, f2.n); tp_.box(G, -.63, .63, YB - 1.6, YB, -.78, .78, M("#b5b0a5", "stucco"), skip="")      # 북쪽 옆문으로 오르는 계단과 흰 난간벽
    pw_l = [f2.uv(L2 + 1.42, .55), f2.uv(L2 + 1.42, -2.9)]; h.wall(pw_l, lambda v: y0 + .8 + (YB - y0) * min(1, max(0, v / 1.9)), "#e9e6dc", mat="stucco", th=.14, side=tw(LineString(pw_l), f2.uv(L2 + 3, -1)), y0=y0 - 1.2, step=.6); W.fences.append([*(round(float(v), 2) for v in (*pw_l[0], *pw_l[1])), round(y0 - .3, 2), round(y0 + 2, 2)])
    p = at(-138.6, 5.1); y = h.gy(*p); cone_(G, p[0], p[1], y - .1, .34, .16, .55, PL("#3d4650"), n=10); cone_(G, p[0], p[1], y + .45, .13, .11, .9, PL("#4d5b68"), n=10); cone_(D, p[0], p[1], y + 1.3, .14, .14, .3, PL("#2f62a0"), n=10); cone_(G, p[0], p[1], y + 1.6, .075, .06, 4.6, PL("#aab0b3"), n=9); T0, N0 = dirn(-138.6); D.beam(V(p[0], y + 5.6, p[1]), V(p[0] + T0[0] * 1.5, y + 5.35, p[1] + T0[1] * 1.5), .06, .06, PL("#aab0b3")); cone_(D, p[0] + T0[0] * 1.5, p[1] + T0[1] * 1.5, y + 5.0, .12, .2, .34, PL("#e6e8e8"), n=10); f = Fr(np.array(p), T0 if cr2(T0, -N0) > 0 else -T0, -N0); [f.box(D, -w, w, y + a_, y + b_, .07, .16, PL(c), skip="b") for w, a_, b_, c in ((.26, 3.6, 4.05, "#5f9fce"), (.3, 3.0, 3.25, "#dfe1df"), (.55, 2.55, 2.85, "#d9cf9a"), (.2, 1.9, 2.3, "#d7d9d8"))]; W.fences.append([round(p[0], 2), round(p[1], 2), .35, round(y - .3, 2), round(y + 4, 2)])
    shed(h); signarch(h)
    # ── 길가 물건 ──
    for k, z in enumerate(np.arange(-24.5, -181, -4.05)):
        if -133.4 < z < -127.4: continue
        old = z > -124
        for s in (1, -1): x_, z_ = at(z, s * (HR(z) + .32)); h.bollard(x_, z_, "#2f3134" if old else "#85898c", .88, .062, "#e9e9e4" if old else "#e2b93a")
    for z in np.arange(-22, -118, -.92): p = at(z, wo(z) + 1.0 + .35 * q.uniform()); q.uniform() < .85 and rockw(G, p, q.uniform(.4, .75), q.uniform(.35, .5), h, q)
    hedge(h, [at(z, wo(z) + 2.2) for z in np.arange(-21, -126, -3.)], .95, .85, .62, "azalea"); hedge(h, [at(z, wo(z) + 1.1) for z in np.arange(-128, -137, -2.)], 1.0, .9, .6, "shrub")
    def disc30(p, z, H=2.5): g = h.gy(*p); t, m = dirn(z); cone_(D, p[0], p[1], g - .1, .045, .04, H + .5, PL("#b9bec0"), n=8); f = Fr(np.array(p), (m if cr2(m, -t) > 0 else -m), -t); W.disc(D, f, 0, g + H, .05, .33, PL("#c9282e"), 22); W.disc(D, f, 0, g + H, .058, .255, PL("#f4f4f0"), 22); W.sign(f, 0, g + H, .066, .34, .26, "30", ("#f4f4f0", "#1f2022"), bare=True); return f, g
    p = at(-36.5, 7.6); f, g = disc30(p, -36.5, 2.3); G.cbox((p[0] - .6, g + .7, p[1] - .2), (.5, 1.5, .5), PL("#8d938f")); D.beam(V(p[0] - .1, g, p[1] - .5), V(p[0] - .1, g + 4.6, p[1] - .5), .08, .08, PL("#7f8688")); D.cbox((p[0] + .2, g + 4.3, p[1] - .5), (.35, .2, .2), PL("#3a3d40")); p = at(-168.3, 7.0); f, g = disc30(p, -168.3, 2.7)
    for s in (-1, 1): D.beam(V(p[0], g + 4.6, p[1]), V(p[0] - s * dirn(-168)[0][0] * 1.3, g + 4.75, p[1] - s * dirn(-168)[0][1] * 1.3), .05, .05, PL("#b9bec0"))
    D.beam(V(p[0], g + 2.9, p[1]), V(p[0], g + 4.7, p[1]), .06, .06, PL("#b9bec0")); p = at(-187.6, -3.7); g = h.gy(*p); D.beam(V(p[0], g, p[1]), V(p[0], g + 4.1, p[1]), .1, .1, PL("#2c2f31")); D.cbox((p[0], g + 2.3, p[1]), (.75, .5, .35), PL("#26292b")); D.cbox((p[0], g + 4.0, p[1]), (.6, .4, .5), PL("#3a3d40")); W.fences.append([round(p[0], 2), round(p[1], 2), .15, round(g - .3, 2), round(g + 3, 2)])
    ya = math.atan2(-dirn(-196)[0][1], dirn(-196)[0][0]); yn = math.atan2(-N1[1], N1[0])
    for x, z, yw_, k, c in ((*at(-191.0, -2.95), ya, "suv", "#3c4045"), (*at(-197.4, -2.95), ya, "suv", "#e6e7e5"), (*at(-191.9, 7.5), yn, "hatch", "#e8e9e7"), (*at(-200.1, 7.4), yn, "suv", "#d9dcdc"), (*at(-202.9, 7.4), yn, "sedan", "#2b2e33"), (*at(-208.4, 7.4), yn, "sedan", "#eceded"), (*at(-211.1, 7.4), yn, "suv", "#b8bcbf"), (402.2, -199.4, 1.45, "sedan", "#23262b"), (404.8, -200.2, 1.45, "sedan", "#dcdfe0")): h.car(x, z, yw_, k, c)
    machines(h)
    # ── 나무 ──
    for z in np.arange(-24, -124, -6.6): p = at(z + q.uniform(-1, 1), wo(z) + 3.6 + q.uniform(0, 1.2)); h.tree(p[0], p[1], q.uniform(9.5, 12.5), "cherry")
    for z in np.arange(-26, -216, -6.8): p = at(z + q.uniform(-1.2, 1.2), eo(z) - 1.9 - q.uniform(0, .9)); h.Z.buffer(-.4).contains(Point(p)) and h.tree(p[0], p[1], q.uniform(9.5, 13.5), ("zelkova", "zelkova", "plane", "pine", "zelkova")[int(q.integers(5))])
    h.tree(405.0, -179.4, 14.0, "plane"); h.tree(396.6, -132.4, 12.0, "pine"); h.tree(403.4, -165.4, 9.0, "zelkova"); h.tree(407.6, -200.0, 9.5, "ginkgo"); h.W.fences.append([405.0, -179.4, .6, 43, 47])
    kp = unary_union([Pg([(396, -164), (412, -164), (412, -184), (394, -184)]), exg.buffer(.5), trz.buffer(1.0), pw.buffer(1.0), ap_.buffer(.6), flo.buffer(1), LineString(LWA).buffer(5.2), Pg([f1.uv(-1, 1), f1.uv(L1 + 1, 1), f1.uv(L1 + 1, -6), f1.uv(-1, -6)]), Pg([f2.uv(-1, 1), f2.uv(L2 + 1, 1), f2.uv(L2 + 1, -6.4), f2.uv(-1, -6.4)])]); m0 = up.difference(kp).buffer(-.6)
    for x, z in h.scatter(m0, 5.4, 41, .2): h.tree(x, z, q.uniform(9.5, 13.5), ("zelkova", "cherry", "plane", "zelkova", "pine")[int(q.integers(5))])
    for x, z in h.scatter(m0, 2.5, 42, .1): q.uniform() < .5 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.35, .75), "shrub", .75)
    for x, z, H in ((379.0, -39.4, 12.5), (375.8, -46.8, 13.0), (369.4, -46.6, 13.5), (366.4, -53.0, 12), (372.2, -36.0, 13), (364.0, -39.2, 12), (382.4, -40.2, 12)): h.tree(x, z, H, "zelkova" if x < 376 else "plane")
    hedge(h, [(361.0, -51.2), (365.4, -56.4), (377.2, -54.4), (384.2, -47.4), (385.4, -38.6)], .8, .8, .6, "shrub")
    h.W.lines += [[round(a_[0], 2), round(a_[1], 2), round(math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0]), 3), round(math.dist(a_, b_), 1)] for a_, b_ in ((at(-24, 3.6), at(-50, 3.6)), (at(-62, 3.5), at(-88, 3.5)), (at(-96, -3.4), at(-126, -3.4)), (at(-140, 3.4), at(-174, 3.4)))]
    s_ = lambda x, z: [round(x, 2), round(h.gy(x, z) + .08, 2), round(z, 2)]; h.spots = {"p-names": s_(*at(-57.6, 3.6))}
    return h
