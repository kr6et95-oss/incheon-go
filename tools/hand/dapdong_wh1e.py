"""우현로 남쪽 구역의 동쪽: 다비치안경, 산부인과 자리 벽돌 5층, 다비치 전용주차장, 미술학원·짬뽕의신화 3층, 벽화 건물, 다이소, 지하상가 엘리베이터와 어귀 (dapdong_wh1 이 불러 써요)"""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc
from baedari_s1h import slab, flat
from baedari_s2h import B, up
from dapdong_hill1 import unit
from dapdong_hill2 import spole
from dapdong_hill2h import absy
import dapdong_market1 as M1, dapdong_wh_geo as G1
from dapdong_wh_geo import X, XX, yc, med, ec, wc
from dap_frame import I
D_, E_ = G1.D_, G1.E_
from market_kit import crate, heap, LIT
B.lt = lambda s, x, h, w, hh, *a, **k: s.let(x, h, w * (1.3 if not k.get('vertical') else 1.5), hh * (1.55 if not k.get('vertical') else 1.12), *a, **k)      # 판을 뺀 글자는 둘레 여백만큼 키워요
WF, EF = (lambda s, t: Fr(X(s, t), np.array(D_), -np.array(E_))), (lambda s, t: Fr(X(s, t), -np.array(D_), np.array(E_)))      # 길을 보는 앞면: 동쪽 집(왼쪽=북) / 서쪽 집(왼쪽=남)
def bod(h, P, H, col, face, y, **k):
    """P: (s, t) 모서리들. face: 앞면 가운데 (s, t) 들 → B 틀(길이 방향 0 은 바라보는 왼쪽)"""
    F, _ = up(h, XX(P), H, col, [X(*q) for q in face], y=y, **k); return F
def glassbox(h, P, y0, y1, bars=2, rail=()):
    """강철 틀 유리 상자"""
    D = h.W.D; st, gl = PL("#8f979b"), M("#9fb8bd", "plain"); Q = XX(P); n = len(Q)
    for i in range(n):
        a, b = np.array(Q[i]), np.array(Q[(i + 1) % n]); L = math.dist(a, b); f = Fr(tuple((a + b) / 2), (b - a) / L); f = f if (np.array(f.uv(0, 1)) - np.mean(Q, 0)) @ (np.array(f.uv(0, 0)) - np.mean(Q, 0)) > 0 else Fr(tuple((a + b) / 2), -(b - a) / L); f.quad(h.W.G, [(-L / 2, y0, 0), (L / 2, y0, 0), (L / 2, y1, 0), (-L / 2, y1, 0)], gl); [D.beam(f.p(-L / 2 + L * k / 2, y0, .0), f.p(-L / 2 + L * k / 2, y1, .0), .05, .05, st) for k in (1,)]; f.box(D, -L / 2 + .1, L / 2 - .1, y0 + .1, y0 + (y1 - y0) * .62, -.02, .012, PL("#7f999f"), skip="b"); [D.beam(V(a[0], v, a[1]), V(b[0], v, b[1]), .09, .09, st) for v in np.linspace(y0, y1, bars + 2)]; D.beam(V(a[0], y0 - .1, a[1]), V(a[0], y1, a[1]), .13, .13, st)
def meshf(h, a, b, H=1.7, col="#3f8f58"):
    """풀빛 철망 울타리"""
    D = h.W.D; a, b = np.array(X(*a)), np.array(X(*b)); L = math.dist(a, b); c = PL(col); n = max(1, round(L / 2.4)); g = lambda q: h.gy(*q); P = [a + (b - a) * k / n for k in range(n + 1)]
    for p in P: cone_(D, *p, g(p) - .1, .04, .04, H + .12, c, n=7)
    for p, q in zip(P, P[1:]):
        ya, yb = g(p), g(q); [D.beam(V(p[0], ya + v, p[1]), V(q[0], yb + v, q[1]), .035, .035, c) for v in (.12, H)]; m = round(math.dist(p, q) / .17)
        for k in range(1, m): r = p + (q - p) * k / m; y = ya + (yb - ya) * k / m; D.beam(V(r[0], y + .12, r[1]), V(r[0], y + H, r[1]), .012, .012, c)
        [D.beam(V(p[0], ya + v, p[1]), V(q[0], yb + v, q[1]), .012, .012, c) for v in np.arange(.4, H - .1, .3)]
    fence_(h, tuple(a), tuple(b), g(a) - .5, g(b) + 2)
def bikerail(h, L, H=1.02):
    """자전거 무늬 쇠난간(중구 우현로)"""
    D = h.W.D; c = PL("#a9a396")
    for (s0, t0), (s1, t1) in zip(L, L[1:]):
        a, b = np.array(X(s0, t0)), np.array(X(s1, t1)); n = max(1, round(math.dist(a, b) / 2.05)); u = unit(b - a)
        for k in range(n + 1): p = a + (b - a) * k / n; g = h.gy(*p); D.beam(V(p[0], g - .1, p[1]), V(p[0], g + H + .06, p[1]), .075, .075, c)
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; g = h.gy(*p); f = Fr(tuple((p + q) / 2), u); w = math.dist(p, q) / 2; [D.beam(V(p[0], g + v, p[1]), V(q[0], g + v, q[1]), .05, .05, c) for v in (.14, H)]
            for sg in (-1, 1): P = [(sg * w * .62 + .3 * math.cos(v), g + .56 + .3 * math.sin(v)) for v in np.linspace(0, 6.2832, 13)]; [D.beam(f.p(*r0, 0), f.p(*r1, 0), .024, .024, c) for r0, r1 in zip(P, P[1:])]; D.beam(f.p(sg * w * .3, g + .16, 0), f.p(sg * w * .3, g + H, 0), .024, .024, c)
            cone_(D, *f.uv(0, 0), g + .5, .02, .02, .02, c, n=5); [disc(D, Fr(f.o, f.t * s_, f.n * s_), 0, g + .56, .15, .03, PL("#c9b896"), 12) for s_ in (1, -1)]; D.beam(f.p(-w * .3, g + .56, 0), f.p(w * .3, g + .56, 0), .024, .024, c)
        fence_(h, tuple(a), tuple(b), h.gy(*a) - .5, h.gy(*b) + 1.3)
def cab(h, s, t, w, d, hh, col="#b9bcbb", front=-1):
    """설비함. w: 길 방향 길이"""
    f = WF(s, t) if front < 0 else EF(s, t); g = h.gy(*X(s, t)); G, D = h.W.G, h.W.D; f.box(G, -w / 2, w / 2, g - .1, g + hh, -d / 2, d / 2, M(col, "plain"), skip="d"); f.box(D, -w / 2 - .04, w / 2 + .04, g + hh, g + hh + .06, -d / 2 - .04, d / 2 + .04, PL("#cfd1cf"), skip=""); [f.box(D, u - .008, u + .008, g + .1, g + hh - .08, d / 2, d / 2 + .012, PL("#8b9091"), skip="b") for u in np.linspace(-w / 2 + .12, w / 2 - .12, max(3, round(w / .55)))]
    P = [f.uv(a, b) for a, b in ((-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2))]; [fence_(h, P[i], P[(i + 1) % 4], g - .5, g + hh) for i in range(4)]
def ubar(h, s0, s1, t, hh=.8): h.hoop(X(s0, t), X(s1, t), hh, "#e2b32c", .09)
def sinpo(h, s, t, out=1, lamp=True, H=8.4):
    """청회색 가로등 기둥과 원통 'SINPO' 등. out: 찻길 쪽(동쪽 +1 / 서쪽 -1)"""
    D, G = h.W.D, h.W.G; q = np.array(X(s, t)); g = h.gy(*q); n = np.array(E_) * out; c = PL("#6f93a8"); cone_(G, *q, g - .1, .19, .15, 1.5, M("#2c5a9a", "plain"), n=12); cone_(G, *q, g + 1.4, .11, .07, H - 1.4, c, n=9)
    lamp and [D.beam(V(q[0], g + H - .15, q[1]), V(q[0] + n[0] * 1.9, g + H + .2, q[1] + n[1] * 1.9), .06, .06, c), cone_(D, q[0] + n[0] * 2.0, q[1] + n[1] * 2.0, g + H + .06, .2, .1, .13, PL("#c9cccc"), n=8), h.W.lamps.append([round(float(v), 2) for v in (q[0] + n[0] * 2, g + H, q[1] + n[1] * 2)])]
    r = np.array(D_) * .55; D.beam(V(q[0], g + 6.75, q[1]), V(q[0] + r[0], g + 6.75, q[1] + r[1]), .05, .05, c); p = q + r
    for k in range(5): cone_(D, *p, g + 5.1 + .3 * k, .16, .16, .24, PL("#eceae3"), n=12); cone_(D, *p, g + 5.34 + .3 * k, .19, .19, .05, PL("#9fb0b8"), n=12)
    for f in (WF(s, t), EF(s, t)): o = (np.array(p) - np.array(X(s, t))) @ f.t; [h.W.sign(Fr(tuple(p), f.t, f.n), 0, g + 5.22 + .3 * (4 - k), .165, .16, .2, ch, ("#eceae3", "#3a3c40"), bare=True) for k, ch in enumerate("SINPO")]
    h.W.fences.append([round(float(q[0]), 2), round(float(q[1]), 2), .2, round(g - .4, 2), round(g + 4, 2)])
def davich(h):
    """다비치안경: 파란 골판 1층, 흰 타일 네모기둥과 큰 창, 남쪽 모서리의 둥근 유리 계단탑"""
    y = yc(-20) + .08; P = G1.DV; (f, *tw, bk), _ = up(h, XX(P), 14.6, ("#dfe2e3", "panel"), [X(-20, 17.4), X(-7.9, 17.12), X(-7.2, 16.85), X(-6.3, 16.82), X(-5.4, 17.2), X(-19, 25.55)], y=y, par=.35, roof="#4f8f78", capcol="#cfd3d5", side=("#e6e4de", "stucco")); L = f.L; s = lambda v: v + 33.1; q = f; D = h.W.D
    for a, b in ((-32.4, -29.3), (-28.9, -26.1), (-25.6, -22.8), (-22.3, -19.2), (-18.8, -15.9), (-15.3, -12.3), (-11.9, -8.8)):
        for y0, y1 in ((4.15, 6.05), (7.75, 9.65), (10.9, 12.8)): q.w(s(a), s(b), y0, y1, n=2, fc="#cfd4d6", gl="#6f8c97" if y0 > 5 else "#4a5a60", mid=None)
    [bk.w(1.4 + 3.35 * k, 3.3 + 3.35 * k, a, a + 1.3, n=2, fc="#cfd4d6", gl="#6f8c97") for k in range(8) for a in (8.2, 11.4)]; bk.b(.0, bk.L, 13.9, 14.2, .0, .08, "#cfd3d5", skip="b")
    q.b(.0, L, 6.35, 7.35, .0, .16, M("#eceeed", "plain"), skip="b"); q.b(.0, L, 2.75, 3.75, .0, .22, M("#2450a8", "rib"), skip="b"); q.b(.0, L, .0, 2.75, .0, .1, M("#2450a8", "rib"), skip="b")
    q.lt(s(-20.6), 3.25, 3.4, .62, "DAVICH", "#2450a8", "#f2f4f6", z=.235); q.lt(s(-10.6), 3.2, 1.9, .34, "다비치안경", "#2450a8", "#f2f4f6", z=.235)
    for a, b in ((-31.1, -29.4), (-28.9, -26.1), (-25.6, -22.8), (-18.7, -15.8), (-15.5, -12.4), (-11.9, -9.6)): q.gl(s(a), s(b), .45, 2.2, back="#dfe6ea", sash="white", z=.12, n=2); q.b(s(a) + .15, s(b) - .15, .5, .78, .16, .17, "#eef1f2", skip="b")
    q.b(s(-21.7), s(-19.7), .0, 2.85, .1, .2, "#3a6fc8", skip="b"); q.gl(s(-21.5), s(-19.9), .1, 2.45, back="#c9d2d6", sash="white", z=.21, n=2); [q.aw(s(a), s(b), 2.05, 2.62, 1.15, "#4aa3d8") for a, b in ((-30.6, -23.2), (-18.7, -11.4))]
    h.paint(Pg(XX([(-31.8, 16.05), (-8.4, 15.85), (-8.3, 17.35), (-32.4, 17.5)])), ("#4f8a3a", "turf"), lift=.128, trim=False); [q.b(s(a), s(b), .12, .42, .35, .95, "#6a5a4a", skip="") for a, b in ((-15.2, -13.4), (-12.9, -11.2))]
    # 둥근 유리 계단탑
    for v in tw:
        for k in range(9): v.b(.0, v.L, 4.4 + 1.12 * k, 4.4 + 1.12 * k + 1.06, .0, .03, M("#5f9cc4" if (k + int(v.L * 10)) % 3 else "#4f88b4", "plain"), skip="b")
        [v.b(a, a + .05, 3.8, 14.4, .03, .07, "#4a5a66", skip="b") for a in (.0, v.L - .05)]; v.b(.0, v.L, 2.6, 3.9, .0, .1, M("#e6e6e2", "panel"), skip="b"); v.b(.0, v.L, .0, 2.6, .0, .02, M("#c8c9c6", "panel"), skip="b")
    v = tw[2]; v.b(.02, v.L - .02, .1, 2.45, .03, .06, "#2e2624", skip="b"); v.b(.1, v.L - .1, 2.1, 2.42, .06, .08, "#a02a2a", skip="b")
def clinic(h):
    """밤색 벽돌 5층(산부인과 자리, 지금은 닫혀 있어요): 흰 콘크리트 창틀, 1층 셔터와 무늬 쇠살, 남쪽 벽은 흰 칠, 맨 뒤에 벽돌 굴뚝"""
    y = yc(0) + .08; (q, sd, bk), _ = up(h, XX(G1.CL), 16.9, ("#7a4238", "pbrick"), [X(.4, 16.82), X(5.6, 21), X(.4, 25.65)], y=y, par=.5, roof="#4f8f78", capcol="#d9d8d2", side=("#e8e6e0", "stucco")); L = q.L; wt, D = M("#d8d6d0", "stucco"), h.W.D
    [bk.w(1.0 + 3.1 * k, 2.6 + 3.1 * k, 5.6 + 3.15 * i, 6.9 + 3.15 * i, n=2, fc="#4a4640", gl="#8fa4aa") for k in range(3) for i in range(4)]
    q.b(-.02, .22, .0, 16.4, .0, .12, wt, skip="b"); q.b(L - .22, L + .02, .0, 4.0, .0, .12, wt, skip="b"); q.b(.0, L, 3.55, 3.85, .0, .16, wt, skip="b"); sd.b(.0, sd.L, .0, 16.8, .0, .03, M("#e9e7e2", "stucco"), skip="b")
    for k in range(4):
        a = 5.25 + 3.15 * k; q.b(.2, L - .1, a - .18, a, .0, .14, wt, skip="b"); q.b(.2, L - .1, a + 1.62, a + 1.8, .0, .14, wt, skip="b")
        for i in range(3): x0 = .45 + 3.22 * i; q.w(x0, x0 + 2.75, a, a + 1.6, n=3, fc="#4a4640", gl="#8fa4aa"); q.b(x0 + 2.8, x0 + 3.12, a, a + 1.62, .0, .12, wt, skip="b")
    q.lt(4.6, 7.65, 3.6, .75, "산부인과의원", "#7a4238", "#d9d6cf", z=.03)
    q.b(.25, L - .22, .0, 3.55, .0, .05, M("#b9b2a8", "stone"), skip="b"); q.b(.5, 3.3, .0, 2.35, .05, .1, M("#4a2a22", "rib"), skip="b"); q.b(.5, 3.3, 2.75, 3.4, .05, .1, "#2c2e30", skip="b")
    [q.b(.55 + .16 * k, .58 + .16 * k, 2.75, 3.4, .1, .13, "#8f9295", skip="b") for k in range(18)]; q.b(.4, 3.4, 2.35, 2.75, .05, .14, M("#a9a59c", "stone"), skip="b"); q.b(3.8, 5.95, .0, 3.35, .05, .1, M("#a9a69e", "rib"), skip="b"); q.b(2.9, 6.9, 3.9, 4.6, .05, .5, M("#d9d8d3", "stucco"), skip="b")
    q.b(6.05, 6.35, .5, 3.1, .1, .16, "#eceae4", skip="b"); q.lt(6.2, 1.8, .26, 2.4, "산부인과의원", "#eceae4", "#2a2c30", z=.165, vertical=True); q.b(6.7, 9.9, .85, 3.3, .05, .1, "#3a3d40", skip="b"); [q.b(6.72 + .2 * k, 6.75 + .2 * k, .85, 3.3, .1, .13, "#9a9da0", skip="b") for k in range(16)]; [q.b(6.7, 9.9, v, v + .03, .1, .135, "#9a9da0", skip="b") for v in (.9, 1.7, 2.5, 3.2)]; [q.b(6.9 + .62 * k, 7.15 + .62 * k, 1.95, 2.2, .11, .14, "#9a9da0", skip="b") for k in range(5)]; q.b(6.6, 10.0, .3, .85, .05, .12, M("#8f8478", "ashlar"), skip="b")
    f = WF(5.35, 25.2); f.box(h.W.G, -.55, .1, y - .2, y + 18.6, -.1, .75, M("#8a4636", "pbrick"), skip="d")
def lot(h):
    """다비치안경 전용주차장: 풀빛 철망, 파란 가로 간판과 흰 안경, 뒤는 막돌 옹벽"""
    W, G, D = h.W, h.W.G, h.W.D; b = yc(12); L = XX([(5.62, 25.72), (24.6, 25.72)]); top = lambda u: float(np.interp(u, [0, 19], [yc(5.6) + 4.12, yc(24.6) + 4.12])); bot = lambda u: float(np.interp(u, [0, 19], [yc(5.6) + 1.0, yc(24.6) + 1.0])); h.wall(L, top, "#8d8878", y0=bot, mat="rubble", th=.4, side=1, capc="#a39d8e"); fence_(h, *L, b + .5, b + 6); h.rail(L, 1.0, "#6f7470", 1.9, 2, .045, y=lambda u: top(u) + .06, block=False)
    for a, c in (((5.7, 15.62), (11.3, 15.68)), ((15.8, 15.68), (24.3, 15.75))): meshf(h, a, c); h.wall(XX([a, c]), lambda u, a=a: yc(a[0]) + .42, "#a7a39a", mat="stucco", th=.16, side=1)
    for s0, s1, g in ((6.0, 11.1, "#2458ae"), (16.9, 22.4, "#2458ae")):
        f = WF((s0 + s1) / 2, 15.55); y = h.gy(*X((s0 + s1) / 2, 15.3)); w = (s1 - s0) / 2; f.box(D, -w, w, y + .42, y + 1.74, .0, .02, PL(g), skip="b"); s0 > 12 and W.sign(f, -.1, y + 1.5, .03, 4.4, .3, "신포점 무료 주차지원 안내", (g, "#f4f0c8"), bare=True)
        for u, t1, t2 in (((-.95, "매장 옆 다비치", "전용주차장"), (1.55, "답동성당", "공용주차장")) if s0 > 12 else ((-1.4, "", ""), (1.1, "", ""))): f.box(D, u - 1.05, u + 1.05, y + .55, y + 1.28, .02, .028, PL("#eef0f0"), skip="b"); t1 and [W.sign(f, u, y + v, .035, 1.7, .22, t, ("#eef0f0", "#26407a"), bare=True) for v, t in ((1.05, t1), (.8, t2))]
    f = WF(16.2, 15.5); y = h.gy(*X(16.2, 15.3)); f.box(D, -.35, .35, y + .3, y + 1.85, .0, .02, PL("#d9d12c"), skip="b"); W.sign(f, .0, y + 1.1, .03, .34, 1.35, "차 진입 금지", ("#d9d12c", "#26282a"), vertical=True, bare=True)
    f = WF(14.0, 15.1); y = h.gy(*X(14, 14.9)); [cone_(D, *f.uv(u, -.1), y - .1, .06, .06, 3.9, PL("#3a3f48"), n=8) for u in (-2.4, 2.5)]; f.box(G, -3.1, 3.1, y + 2.85, y + 3.72, .0, .2, PL("#1f3f98"), skip=""); [W.sign(g_, .0, y + 3.28, .21 if g_ is f else .01, 5.4, .58, "다비치안경 전용주차장", ("#1f3f98", "#f0f2f4"), bare=True) for g_ in (f, Fr(f.o, -f.t, -f.n))]
    wt = PL("#eceae4")                                                         # 흰 안경 조형물
    for c, r in ((4.35, .78), (6.35, .78)): P = [(c + r * 1.12 * math.cos(v), y + 3.0 + r * math.sin(v)) for v in np.linspace(0, 6.2832, 19)]; [D.beam(f.p(*p, .1), f.p(*q_, .1), .13, .13, wt) for p, q_ in zip(P, P[1:])]
    D.beam(f.p(5.2, y + 3.25, .1), f.p(5.5, y + 3.25, .1), .12, .12, wt); D.beam(f.p(3.0, y + 3.5, .1), f.p(3.55, y + 3.3, .1), .12, .12, wt); D.beam(f.p(7.1, y + 3.3, .1), f.p(7.5, y + 2.4, .1), .1, .1, wt); cone_(D, *f.uv(5.35, .1), y - .1, .05, .05, 3.3, PL("#3a3f48"), n=8)
    for s, t, a, k, c in ((13.4, 22.6, .15, "sedan", "#5a5f66"), (20.6, 19.0, 1.5, "sedan", "#c6d2dc")): u = np.array(D_) * math.cos(a) + np.array(E_) * math.sin(a); h.car(*X(s, t), -math.atan2(u[1], u[0]), k, c)
    for s, t, H, k in ((7.4, 28.6, 6.4, "zelkova"), (10.6, 30.6, 7.2, "zelkova"), (14.2, 28.4, 6.6, "cherry"), (17.6, 31.4, 7.6, "zelkova"), (20.6, 28.2, 6.8, "zelkova"), (23.2, 31.6, 7.0, "pine"), (12.4, 33.0, 6.2, "pine"), (23.4, 27.4, 5.6, "cherry")): h.tree(*X(s, t), H, k)
    h.shrubs([X(s, t) for s, t in ((6.6, 26.8), (9.0, 27.0), (12.0, 26.8), (15.8, 26.9), (18.9, 26.8), (21.9, 26.9), (8.6, 29.6), (16.0, 29.9), (19.4, 29.8), (22.0, 29.6))], (.55, .9)); h.ivy(L, lambda u: top(u) - 1.6, lambda u: top(u) + .1, dens=.5, out=.12)
def art(h):
    """미술학원·짬뽕의신화가 있는 3층: 옅은 돌 띠와 짙은 판, 붉은 창 그림, 1층 가운데는 주차장 들머리"""
    y = yc(33) + .05; P = G1.F3; dk, st = M("#565a5d", "panel"), M("#c3c2bb", "panel"); (q, nq, bk), _ = up(h, XX(P), 11.35, ("#5c6063", "panel"), [X(33.3, 15.8), X(24.5, 21), X(33.4, 26.25)], y=y, base=2.85, par=.35, roof="#55a07c", capcol="#cfcec8", side=("#c9c7c1", "stucco"), skirt=False); L, G, D = q.L, h.W.G, h.W.D; s = lambda v: v - 24.4; flat(G, Pg(XX(P)), y + 2.85, M("#8f8f8a", "stucco"), False)
    for pp, fr in (([(24.4, 15.9), (29.3, 15.85), (29.3, 26.35), (24.6, 26.5)], [X(26.8, 15.88), X(29.3, 21)]), ([(33.3, 15.8), (42.3, 15.7), (42.3, 26), (33.3, 26.2)], [X(37.8, 15.75), X(33.3, 21)])): f_, _ = up(h, XX(pp), 2.86, ("#8d8f8e", "panel"), fr, y=y, par=.0, roof="#8f8f8a", skirt=True); (pn := f_) if pp[0][0] < 30 else (ps := f_)
    h.wall(XX([(29.3, 26.2), (33.3, 26.1)]), y + 2.9, "#4a4c4e", mat="stucco", th=.2, side=-1); pn[1].b(.0, pn[1].L, .0, 2.85, .0, .02, M("#6a6c6c", "stucco"), skip="b"); ps[1].b(.0, ps[1].L, .0, 2.85, .0, .02, M("#6a6c6c", "stucco"), skip="b"); [ps[1].w(a, a + 1.4, 1.0, 2.0, n=2, fc="#8d9092", gl="#9fb0b4", z=.03) for a in (2, 4.4, 6.8)]
    [bk.w(1.0 + 3.4 * k, 3.2 + 3.4 * k, a, a + 1.4, n=2, fc="#8d9193", gl="#6f8088") for k in range(5) for a in (4.6, 8.2)]
    # 띠: 기둥과 층
    for a, b in ((24.4, 25.05), (28.1, 28.75), (32.9, 33.6), (38.2, 38.6), (41.9, 42.3)): q.b(s(a) if a > 24.4 else -.02, s(b), 2.85, 11.3, .0, .2, st, skip="b")
    for a, b in ((2.85, 3.5), (6.72, 7.16), (10.9, 11.3)): q.b(-.02, L, a, b, .0, .24, st, skip="b"); nq.b(.0, nq.L + .02, a, b, .0, .16, st, skip="b")
    for k in range(4): a = nq.L * k / 3; nq.b(max(0, a - .3), min(nq.L, a + .3), 2.85, 11.3, .0, .13, st, skip="b"); k < 3 and [nq.b(a + .3, a + nq.L / 3 - .3, v, v + .02, .0, .03, "#33373a", skip="b") for v in (5.0, 9.0)]
    [nq.w(nq.L - 2.6 if v else nq.L - 2.6, nq.L - 1.5, a, a + 1.55, n=1, fc="#8d9193", gl="#56707c") for v, a in ((0, 4.6), (1, 8.4))]
    rd, wt, pk = M("#c4213f", "plain"), M("#e8ecef", "plain"), "#c4213f"; bays = ((25.05, 28.1), (28.75, 32.9), (33.6, 38.2), (38.6, 41.9))
    for i, (a, b) in enumerate(bays):
        for lo, hi in ((4.3, 6.72), (7.2, 10.25)):
            q.b(s(a), s(b), lo, hi, .0, .05, wt, skip="b"); n = 3; [q.b(s(a) + (b - a) * k / n - .025, s(a) + (b - a) * k / n + .025, lo, hi, .055, .08, "#aeb4b8", skip="b") for k in range(1, n)]; q.b(s(a), s(b), lo, lo + .5, .05, .055, rd, skip="b"); q.b(s(a), s(b), (lo + hi) / 2, (lo + hi) / 2 + .03, .055, .08, "#aeb4b8", skip="b")
            q.b(s(a), s(b), hi, hi + .02, .0, .09, "#6d7174", skip="b")
        q.b(s(a), s(b), 3.5, 4.3, .0, .03, dk, skip="b"); q.b(s(a), s(b), 10.25, 10.9, .0, .03, dk, skip="b")
    def sweep(x0, x1, lo, hi, c, inv=0):                                       # 붉은 곡선 띠
        P = [(u, lo + (hi - lo) * u) for u in np.linspace(0, 1, 9)]; m = lambda u: (.25 + .5 * u * u if not inv else .75 - .5 * u * u)
        for (u, a), (v, b) in zip(P, P[1:]): xa, xb = x0 + (x1 - x0) * m(u), x0 + (x1 - x0) * m(v); w = (x1 - x0) * .34; q.f.quad(D, [(q.X(xa * 100), y + a, .06), (q.X((xa + w) * 100 if xa + w < x1 else x1 * 100), y + a, .06), (q.X((xb + w) * 100 if xb + w < x1 else x1 * 100), y + b, .06), (q.X(xb * 100), y + b, .06)], PL(c))
    sweep(s(25.05), s(28.1), 7.2, 10.25, pk); sweep(s(25.05), s(28.1), 4.3, 6.72, pk, 1); q.b(s(28.75), s(32.9), 9.95, 10.25, .05, .056, rd, skip="b"); [q.b(s(b) - .25, s(b), 7.2, 10.25, .05, .056, rd, skip="b") for b in (38.2, 41.9)]
    q.lt(s(30.85), 5.75, 3.5, 1.15, "미술 학원", "#e8ecef", "#17181a", z=.085); q.lt(s(30.85), 7.95, 3.3, .3, "하이파이브 미술학원", "#e8ecef", "#a8365a", z=.085)
    for k, (l, r) in enumerate((("디 자 인", "입시미술"), ("만화애니", "미술교육"), ("예고입시", "전문학원"))): q.lt(s(39.55), 9.55 - .55 * k, 1.35, .32, l, "#e8ecef", "#b8264a", z=.085); q.lt(s(40.95), 9.55 - .55 * k, 1.35, .32, r, "#e8ecef", "#26304a", z=.085)
    f = WF(24.55, 15.35); f.box(G, -.0, .22, y + 5.9, y + 12.2, -.45, .45, M("#eef0f2", "plain"), skip=""); g = Fr(f.uv(-.005, 0), np.array(E_), np.array(D_) * -1); g = g if (g.uv(0, 1)[0] - g.o[0]) * D_[0] + (g.uv(0, 1)[1] - g.o[1]) * D_[1] < 0 else Fr(g.o, -g.t, -g.n); h.W.sign(g, 0, y + 9.0, .02, .72, 5.8, "하이파이브미술학원", ("#eef0f2", "#c2305a"), vertical=True, bare=True); g2 = Fr(f.uv(.225, 0), -g.t, -g.n); h.W.sign(g2, 0, y + 9.0, .02, .72, 5.8, "하이파이브미술학원", ("#eef0f2", "#c2305a"), vertical=True, bare=True); [D.beam(f.p(.1, y + v, -.4), f.p(.1, y + v, -.75), .05, .05, PL("#8d9296")) for v in (6.4, 11.6)]
    # 1층
    a, b = pn; a.gl(.45, 2.35, .1, 2.45, back="#7f8b8c", n=2, z=.04); a.gl(2.5, 3.5, .1, 2.45, back="#5f6b6c", n=1, z=.04); a.b(.0, .42, .0, 2.86, .0, .14, st, skip="b"); a.b(3.6, 4.3, .0, 2.86, .0, .1, st, skip="b"); a.b(4.3, a.L, .0, 2.86, .0, .16, M("#4a2a20", "hwood"), skip="b"); disc(D, a.f, a.X(395), y + 1.6, .22, .12, PL("#9fc4d8"), 12); a.b(.42, 3.6, 2.45, 2.6, .0, .1, "#c9cccc", skip="b")
    c, _ = ps; e = c.L; c.gl(.75, 3.4, .05, 1.95, back="#4a3a30", n=3, z=.04); c.gl(3.4, 5.6, .05, 1.95, back="#54483c", n=2, z=.04, sash="white"); c.gl(5.6, 7.7, .05, 1.95, back="#4a4038", n=2, z=.04); c.b(.2, e - .35, 2.05, 2.95, .0, .34, M("#7a1f1c", "hwood"), skip="b"); c.lt(4.35, 2.52, 4.2, .74, "짬뽕의신화", "#7a1f1c", "#f0e6d4", z=.35); [c.b(*v, 2.3, 2.75, .34, .36, "#a8322a", skip="b") for v in ((.35, 1.4), (7.4, 8.5))]; cone_(D, *c.f.uv(c.X(200), .5), y + 2.4, .12, .3, .28, PL("#8d9496"), n=12)
    for x0, x1, t_ in ((.0, .62, "주차장"), (7.85, 8.6, "")): c.b(x0, x1, .1, 2.0, .05, .2, M("#a81f34", "plain"), skip="b"); t_ and c.lt((x0 + x1) / 2, 1.42, .5, 1.05, t_, "#a81f34", "#f4e9d8", z=.21, vertical=True)
    disc(D, c.f, c.X(31), y + .5, .2, .22, PL("#e8c22c"), 14); [c.lt(8.22, v, .5, .26, "ㅡ", "#a81f34", "#f0dcc4", z=.21) for v in ()]; [ball_(D, c.f, c.X(x * 100), y + 1.92, .5) for x in (.9, 3.3, 5.6, 7.8)]
    [c.b(x, x + .8, .05 + .62 * k, .63 + .62 * k, .5, .85, "#e3e4e1", skip="") for x in (3.9, 4.75) for k in ((0, 1, 2) if x < 4 else (0, 1))]; c.b(8.75, e, .0, 2.86, .0, .14, st, skip="b")
    f = WF(42.5, 15.3); f.box(D, -.35, .35, y + 3.7, y + 4.5, .3, .42, PL("#8a1f24"), skip=""); f.box(D, -.35, .35, y + 4.6, y + 5.4, .3, .42, PL("#8a1f24"), skip=""); [h.W.sign(f, 0, y + v, .43, .62, .72, "串", ("#8a1f24", "#e8d8c0"), bare=True) for v in (4.55,)]; D.beam(f.p(0, y + 4.5, .3), f.p(0, y + 4.5, -.4), .06, .06, PL("#4a4c4e"))
def ball_(D, f, u, y, z): cone_(D, *f.uv(u, z), y, .06, .15, .1, PL("#c9a03c"), n=10); cone_(D, *f.uv(u, z), y + .1, .15, .06, .1, PL("#c9a03c"), n=10); cone_(D, *f.uv(u, z), y - .1, .02, .03, .1, PL("#b8322a"), n=6)
def mural(h):
    """짙은 골판의 좁은 4층(벽화 건물). 벽화는 작가의 작품이라 옮기지 않고 비슷한 빛깔의 무늬만 그렸어요"""
    y = yc(45) + .05; (q, sd), _ = up(h, XX(G1.MU), 14.9, ("#43474b", "rib"), [X(45.2, 15.5), X(48.05, 21)], y=y, par=.4, roof="#6f7a5c", capcol="#3a3d40", side=("#4a4e52", "rib")); L, D = q.L, h.W.D; rg = np.random.default_rng(45)
    for x, v, r, c in ((2.9, 12.9, .95, "#b8323a"), (2.5, 11.2, 1.15, "#e8dcc0"), (3.9, 9.9, 1.2, "#e08a2c"), (1.7, 9.2, 1.05, "#d9862c"), (2.9, 8.6, 1.25, "#3fb0a4"), (4.3, 7.7, .85, "#e8e2d4"), (2.1, 6.9, 1.0, "#46b8ac"), (3.5, 6.0, .95, "#eee8da"), (1.6, 5.4, .75, "#e6dfd0"), (4.5, 5.6, .7, "#46b8ac")): disc(D, q.f, q.X(x * 100), y + v, r, .05 + .004 * (v % 3), PL(c), 22); disc(D, q.f, q.X(x * 100), y + v, r * .62, .065 + .004 * (v % 3), PL(("#26282a", "#c8343c", "#e9c23a", "#f2eee2")[int(v * 3) % 4]), 18); disc(D, q.f, q.X(x * 100), y + v, r * .3, .08 + .004 * (v % 3), PL(c), 12)
    for k in range(7): x, v = rg.uniform(.7, 4.6), rg.uniform(4.8, 13.4); q.b(x, x + rg.uniform(.5, 1.1), v, v + .16, .092, .1, ("#c8343c", "#f2eee2", "#46b8ac", "#e08a2c")[k % 4], skip="b")
    q.b(-.02, 3.5, 2.7, 4.05, .0, .3, M("#eceeee", "plain"), skip="b"); q.lt(1.9, 3.35, 2.5, .72, "전자담배", "#eceeee", "#26282c", z=.31); q.b(.75, 4.1, 1.98, 2.62, .0, .18, "#a8272c", skip="b"); q.lt(2.4, 2.3, 3.0, .42, "中國商店 중국슈퍼", "#a8272c", "#e9d24a", z=.19); q.b(3.5, L, 2.0, 4.05, .0, .06, M("#8f9294", "stucco"), skip="b")
    q.gl(.3, 4.1, .05, 1.95, back="#4a4540", n=4, z=.04); [q.b(x, x + .42, .1, 1.95, .06, .16, "#a8202c", skip="b") for x in (.75, 3.35)]; q.lt(3.56, 1.05, .34, 1.7, "전자담배", "#a8202c", "#f2e8dc", z=.165, vertical=True); q.b(4.15, L, .0, 2.0, .0, .08, M("#8a8d8f", "stucco"), skip="b"); q.b(4.5, 5.0, 2.3, 3.3, .08, .3, "#c9ccca", skip="b"); [D.beam(q.f.p(q.X(470 + 9 * k), y + 3.3, .2), q.f.p(q.X(470 + 14 * k), y + 13.5, .12), .02, .02, PL("#26282a")) for k in range(4)]
    h.wall(XX([(48.05, 17.6), (49.7, 17.5)]), y + 2.6, "#7d8082", mat="stucco", th=.2, side=1); fence_(h, X(48, 17.5), X(49.8, 17.4), y - .5, y + 3)
def daiso(h):
    """다이소 5층: 잿빛 돌판과 파란 띠창, 붉은 차양, 남쪽 끝은 주차장 들머리"""
    y = yc(62) + .05; P = G1.DS; sp = ("#92979c", "panel"); (q, sN, bk), _ = up(h, XX(P), 17.9, sp, [X(63, 17.15), X(51.9, 26), X(65.4, 34.75)], y=y, base=3.9, par=.5, roof="#7fae84", capcol="#a9adb1", side=("#b0b3b4", "panel"), skirt=False); L, G, D = q.L, h.W.G, h.W.D; s = lambda v: v - 49.6; flat(G, Pg(XX(P)), y + 3.9, M("#8a8d8f", "stucco"), False)
    f_, _ = up(h, XX([(49.6, 17.3), (73.6, 17.03), (73.6, 34.65), (54.2, 34.9)]), 3.92, ("#dcdedd", "stucco"), [X(61.6, 17.17), X(73.6, 25)], y=y, par=.0, roof="#8a8d8f", skirt=True); a, sd = f_
    f2, _ = up(h, XX([(76.05, 17.0), (76.6, 17.0), (76.6, 34.6), (76.05, 34.6)]), 3.92, sp, [X(76.3, 17.0)], y=y, par=.0, roof="#8a8d8f", skirt=True); h.wall(XX([(73.6, 33.8), (76.1, 33.8)]), y + 4, "#3a3c3e", mat="stucco", th=.2, side=-1); sd.b(.0, sd.L, .0, 3.9, .0, .02, M("#77797a", "stucco"), skip="b")
    [bk.w(1.2 + 3.2 * k, 3.4 + 3.2 * k, a, a + 1.4, n=2, fc="#8d9296", gl="#6f909c") for k in range(6) for a in (5, 8.5, 12, 15.3)]; [sN.w(1.5 + 3.4 * k, 3.4 + 3.4 * k, a, a + 1.3, n=2, fc="#8d9296", gl="#6f909c") for k in range(4) for a in (8.5, 12, 15.3)]
    # 띠창 네 층: 큰 유리와 아래의 작은 여닫이
    for lo, hi in ((4.75, 6.35), (8.2, 9.9), (11.75, 13.45), (15.1, 16.7)):
        for u0, u1, n in ((50.6, 73.0, 9), (73.35, 75.75, 1)):
            q.b(s(u0), s(u1), lo, hi, .0, .03, M("#5b9cc4", "plain"), skip="b"); [q.b(s(u0) + (u1 - u0) * k / n - .03, s(u0) + (u1 - u0) * k / n + .03, lo, hi, .03, .06, "#5f6a72", skip="b") for k in range(n + 1)]; [q.b(s(u0) + (u1 - u0) * k / n + .15 + i * .75, s(u0) + (u1 - u0) * k / n + .85 + i * .75, lo + .05, lo + .62, .03, .07, "#33404a", skip="b") for k in range(n) if n == 1 or k % 4 == 0 for i in range(3)]
        q.b(.0, L, lo - .1, lo, .0, .06, "#a3a8ac", skip="b"); q.b(.0, L, hi, hi + .08, .0, .06, "#a3a8ac", skip="b")
    def sg(a0, a1, lo, hi, bg, T_): q.b(s(a0), s(a1), lo, hi, .0, .22, M(bg, "plain"), skip="b"); [q.lt(s(x), v, w, hh, t, bg, c, z=.23) for x, v, w, hh, t, c in T_]
    sg(53.6, 66.3, 6.55, 7.95, "#e9ecee", ((60.6, 7.2, 5.0, .95, "성형외과", "#2a3f5c"),)); q.b(s(53.6), s(56.2), 6.55, 7.95, .225, .228, "#2a4a80", skip="b"); sg(50.3, 73.1, 10.05, 11.55, "#1f2f4f", ((53.6, 11.05, 4.4, .36, "어르신의 행복이", "#e6e9ec"), (54.6, 10.5, 4.0, .36, "시작됩니다!", "#e6e9ec"), (59.0, 10.8, 3.0, 1.15, "중부", "#e8d23a"), (64.8, 10.8, 7.6, 1.1, "주야간보호센터", "#eef0f2"))); q.b(s(68.9), s(73.05), 10.1, 11.5, .225, .228, "#e9ecee", skip="b"); q.lt(s(71.2), 10.95, 3.4, .42, "노인장기요양보험", "#e9ecee", "#26324a", z=.235)
    sg(64.6, 73.4, 13.6, 14.98, "#e6e9ea", ((69.4, 14.3, 6.6, .95, "더본플란트치과의원", "#33527a"),)); q.lt(s(57.6), 14.2, 4.0, .62, "제이엠에듀", sp[0], "#b8324a", z=.03)
    # 1층: 간판 띠, 붉은 차양, 가게
    a.b(.0, 24.0, 2.55, 4.05, .0, .4, M("#eef0f0", "plain"), skip="b"); a.lt(9.3, 3.35, 3.7, 1.05, "다이소", "#eef0f0", "#c8203c", z=.41); a.aw(.4, 17.2, 2.0, 2.52, 1.5, "#cf2c4e")
    for u0, u1, k in ((.8, 4.6, 0), (5.0, 8.4, 1), (9.0, 11.6, 2), (12.0, 16.6, 3)): a.gl(u0, u1, .05, 2.05, back="#cfc8bc" if k != 2 else "#8a6a5a", n=3, z=.04, sash="white"); [a.b(u0 + .12, u1 - .12, v, v + .03, .3, .62, "#e4e2dc", skip="") for v in (.45, .85, 1.25) if k != 2]; k != 2 and [a.b(u0 + .16 + .21 * i, u0 + .33 + .21 * i, v + .03, v + .03 + .16 + .1 * ((i * 7 + j * 3 + k) % 3) / 2, .34, .58, ("#e9e6de", "#d8b9bd", "#c9d3d2", "#e2d3b4", "#b9c4a8", "#cfc6d6", "#c98a90")[(i * 3 + 5 * j + k) % 7], skip="d") for j, v in enumerate((.45, .85, 1.25)) for i in range(int((u1 - u0 - .3) / .21))]
    a.b(8.5, 9.0, .0, 2.4, .0, .5, M("#e6e6e2", "stucco"), skip="b"); a.b(17.3, 19.6, .0, 2.55, .0, .3, M("#eceded", "stucco"), skip="b"); a.b(19.6, 24.0, .0, 2.55, .0, .06, M("#e9ebeb", "panel"), skip="b"); a.b(20.6, 22.0, 1.5, 1.95, .06, .07, "#c8203c", skip="b"); a.lt(21.3, .95, 1.7, .45, "다이소", "#e9ebeb", "#c8203c", z=.075); a.b(22.9, 23.9, .1, 2.2, .3, .36, "#f0f1f0", skip=""); a.lt(23.4, 1.55, .7, .24, "다이소", "#f0f1f0", "#c8203c", z=.37); a.lt(23.4, 1.15, .8, .2, "고객주차장", "#f0f1f0", "#3a3c40", z=.37)
    f = WF(76.9, 16.75); [(f.box(G, -.12, .12, y + lo, y + hi, -.45, .45, M("#eceeee", "plain"), skip=""), [h.W.sign(Fr(f.uv(o * .125, 0), np.array(E_) * -o, np.array(D_) * o) if True else f, 0, y + (lo + hi) / 2, .02, .7, (hi - lo) * .9, t, ("#eceeee", c), vertical=True, bare=True) for o in (1, -1)]) for lo, hi, t, c in ((4.0, 8.0, "다이소", "#c8203c"), (8.4, 11.6, "제이엠에듀", "#3a4a6a"))]
    # 옆의 둥근 돌기둥 탑과 노란 타이어 가게(이 구역 밖은 막아 두었어요)
    y2 = yc(80) + .05; (t_,), _ = up(h, XX(G1.TW), 19.0, sp, [X(79.3, 20.35)], y=y2, par=.4, roof="#8a8d8f", capcol="#a9adb1"); [cone_(G, *X(c, 20.4), y2 - .2, 1.15, 1.15, 19.2, M(sp[0], "panel"), n=20) for c in (77.7, 81.0)]; [t_.b(1.9 + .42 * i, 2.26 + .42 * i, 3.6 + 1.4 * k, 4.9 + 1.4 * k, .5, .56, "#4f88ac", skip="b") for i in range(3) for k in range(10)]; t_.b(1.75, 3.35, 3.4, 18, .45, .5, "#33383c", skip="b"); t_.b(1.4, 3.9, .0, 2.6, .3, .5, "#24272a", skip="b"); t_.b(1.2, 4.1, 2.7, 3.35, .4, 1.3, "#2a2c2e", skip="b")
    (u_, v_), _ = up(h, XX(G1.YT), 17.0, ("#d6ae1e", "rib"), [X(85.8, 17.2), X(90, 19)], y=y2, base=2.9, par=.4, roof="#8a8d8f", capcol="#a8283a", side=("#b7b2a6", "panel"), skirt=False); up(h, XX([(84.4, 18.6), (88, 18.4), (90.8, 21.4), (90.8, 27.9), (85.8, 28.0)]), 2.95, ("#4a4c4e", "stucco"), [X(86, 18.5)], y=y2, par=.0, roof="#8a8d8f"); flat(G, Pg(XX(G1.YT)), y2 + 2.9, M("#8a8d8f", "stucco"), False)
    for v in (u_, v_): v.b(.0, .16, 2.9, 16.9, .0, .12, "#a8283a", skip="b"); v.b(v.L - .16, v.L, 2.9, 16.9, .0, .12, "#a8283a", skip="b"); v.b(.0, v.L, 12.9, 13.2, .0, .12, "#a8283a", skip="b"); v.w(.7, v.L - .7, 11.1, 12.7, n=3, fc="#a8283a", gl="#56707c")
    u_.b(.6, 3.9, 6.0, 10.4, .0, .1, M("#dfe6ea", "plain"), skip="b"); u_.lt(2.25, 9.5, 2.9, .7, "타이어", "#dfe6ea", "#d08a2c", z=.11); u_.lt(2.25, 8.6, 2.9, .7, "교체시", "#dfe6ea", "#d08a2c", z=.11); u_.b(.6, 3.9, 6.0, 7.0, .1, .11, "#2a3a5a", skip="b"); u_.lt(2.25, 6.5, 3.0, .66, "무상서비스", "#2a3a5a", "#f2f4f4", z=.12); v_.b(.6, v_.L - .6, 6.0, 9.6, .0, .1, M("#e6e8e6", "plain"), skip="b"); v_.lt(v_.L / 2, 7.3, 4.0, 1.9, "타이어", "#e6e8e6", "#26282c", z=.11)
    w = WF(85.9, 17.3); [(cone_z(D, w, -1.9 + .55 * i, y2 + .45 + .5 * j)) for i in range(8) for j in range(5)]
def cone_z(D, f, u, y): disc(D, f, u, y, .24, .0, PL("#1d1f21"), 12); disc(D, f, u, y, .16, .02, PL("#c9cccd"), 9); disc(D, f, u, y, .05, .03, PL("#5a5d60"), 6)
def stairwell(h, P, sg):
    """지하상가로 내려가는 계단: 열여섯 단, 흰 타일 벽, 끝은 어두운 어귀"""
    G, D = h.W.G, h.W.D; ss, ts = [q[0] for q in P], [q[1] for q in P]; s0, s1, t0, t1 = min(ss), max(ss), min(ts), max(ts); a = s0 if sg > 0 else s1; L, w = s1 - s0, (t1 - t0) / 2; u = np.array(D_) * sg; o = X(a, (t0 + t1) / 2); g = h.hf(*X(a - .4 * sg, (t0 + t1) / 2)) + .12; f = Fr(o, u); n = 16; r = .29; wl = M("#cfccc2", "tile")
    for i in range(n): y = g - .168 * (i + 1); f.box(G, r * i, r * (i + 1) + .02, y - .6, y, -w, w, M("#a9a69e", "slab"), skip="db"); f.box(D, r * i, r * i + .04, y - .012, y + .004, -w, w, PL("#d9b23a"), skip="d")
    y = g - .168 * n; f.box(G, r * n, L, y - .2, y, -w, w, M("#8f8d86", "slab"), skip="d")
    for z in (-1, 1): f.box(G, .0, L, y - .3, g + .45, *sorted((z * (w - .02), z * (w + .16))), wl, skip="d"); D.beam(f.p(.1, g + .75, z * (w - .12)), f.p(r * n, y + .9, z * (w - .12)), .05, .05, PL("#b9bcbb"))
    f.box(G, L - .04, L + .14, y - .3, g + .45, -w, w, wl, skip="d"); f.box(D, L - .07, L - .04, y, y + 2.15, -w + .25, w - .25, PL("#17191b"), skip=""); f.box(D, L - .09, L - .07, y + 2.2, y + 2.55, -w + .3, w - .3, LIT("#dfe9ee") if "LIT" in globals() else PL("#dfe9ee"), skip="")
def subway(h):
    """지하상가 엘리베이터(유리 탑)와 어귀(지붕 위에 냉방기)"""
    W, G, D = h.W, h.W.G, h.W.D; y = h.gy(*X(56.6, 10.8)); P = [(55.3, 9.75), (58.1, 9.7), (58.1, 12.3), (55.3, 12.35)]; slab(h, Pg(XX(P)).buffer(.12, join_style=2), y - .2, y + .55, "#b0b2b0", "stone"); glassbox(h, P, y + .55, y + 4.7, 2); slab(h, Pg(XX(P)).buffer(.1, join_style=2), y + 4.7, y + 4.86, "#8f979b", "stone"); q = XX(P); [fence_(h, q[i], q[(i + 1) % 4], y - .5, y + 4.6) for i in range(4)]
    slab(h, Pg(XX([(55.9, 10.4), (57.5, 10.4), (57.5, 11.7), (55.9, 11.7)])), y + .55, y + 3.1, "#7f8b90", "plain"); f = Fr(X(55.28, 11.05), np.array(E_), -np.array(D_)); f = f if (np.array(f.uv(0, 1)) - f.o) @ np.array(D_) < 0 else Fr(f.o, -f.t, -f.n); f.box(D, -.65, .65, y + .05, y + 2.35, .0, .06, PL("#9aa3a7"), skip="b"); f.box(D, -.01, .01, y + .1, y + 2.3, .06, .07, PL("#5f676b"), skip="b"); f.quad(G, [(-1.4, y + 2.62, 1.9), (1.4, y + 2.62, 1.9), (1.4, y + 3.0, .0), (-1.4, y + 3.0, .0)], M("#a9bcc0", "plain")); f.quad(G, [(1.4, y + 2.58, 1.9), (-1.4, y + 2.58, 1.9), (-1.4, y + 2.96, .0), (1.4, y + 2.96, .0)], M("#a9bcc0", "plain"))
    st = "#b9bcbb"; [h.rail(XX(L), .95, st, 1.5, 2, .055) for L in ([(51.6, 9.95), (55.1, 9.75)], [(51.6, 12.5), (55.1, 12.4)], [(55.2, 9.45), (58.3, 9.4)])]
    # 어귀: 막돌 밑단, 냉방기를 얹은 쇠지붕, 남쪽에서 내려가는 계단
    a, b, c, e = 76.7, 84.4, 9.75, 12.9; y = h.gy(*X(79, 11)); rk = M("#8f897c", "rubble")
    for p0, p1, sd in (((a, c), (b, c), 1), ((a, e), (b, e), -1), ((a, c), (a, e), -1)): h.wall(XX([p0, p1]), y + .55, "#8f897c", mat="rubble", th=.34, side=sd, capc="#a9a598"); fence_(h, X(*p0), X(*p1), y - .5, y + 3); h.rail(XX([(p0[0] + (.17 if p0[0] == p1[0] else 0), p0[1] + (.17 * (1 if p0[1] == c else -1) if p0[0] != p1[0] else 0)), (p1[0] + (.17 if p0[0] == p1[0] else 0), p1[1] + (.17 * (1 if p0[1] == c else -1) if p0[0] != p1[0] else 0))]), .75, "#8f8a80", 1.9, 6 if p0[0] != p1[0] else 4, .045, y=lambda u: y + .62, block=False)
    f = WF((a + 81.4) / 2, (c + e) / 2); w = (81.4 - a) / 2 + .15; d = (e - c) / 2 + .15; f.box(G, -w, w, y + 2.35, y + 3.05, -d, d, M("#a3a8aa", "panel"), skip=""); [f.box(G, u - .13, u + .13, y + .5, y + 2.35, v - .13, v + .13, M("#8d8678", "plain"), skip="") for u in (-w + .35, .55, w - .3) for v in (-d + .3, d - .3)]
    R = [(-w + .05, -d + .05), (w - .05, -d + .05), (w - .05, d - .05), (-w + .05, d - .05)]
    for i in range(4):
        p, q = R[i], R[(i + 1) % 4]; [D.beam(f.p(p[0], y + 3.05 + v, p[1]), f.p(q[0], y + 3.05 + v, q[1]), .04, .04, PL("#b9bcbb")) for v in (.35, .7, 1.0)]; [D.beam(f.p(p[0] + (q[0] - p[0]) * k / 4, y + 3.05, p[1] + (q[1] - p[1]) * k / 4), f.p(p[0] + (q[0] - p[0]) * k / 4, y + 4.05, p[1] + (q[1] - p[1]) * k / 4), .04, .04, PL("#b9bcbb")) for k in range(4)]
    for u0, u1, hh in ((-1.9, -.5, 1.75), (.1, 2.1, 2.3)): f.box(G, u0, u1, y + 3.05, y + 3.05 + hh * .45, -.7, .7, M("#e4e6e4", "plain"), skip="d"); f.box(G, u0 + .03, u1 - .03, y + 3.05 + hh * .45, y + 3.05 + hh, -.68, .68, M("#26282a", "rib"), skip="d")
    f = WF(84.95, 10.3); g = h.gy(*X(84.95, 10.3)); f.box(G, -.26, .26, g - .1, g + 2.75, -.2, .2, PL("#1d1f22"), skip=""); [h.W.sign(v, 0, g + 1.6, .21, .32, 1.9, "신포지하도상가", ("#1d1f22", "#e9e7e0"), vertical=True, bare=True) for v in (f, Fr(f.o, -f.t, -f.n))]; h.W.fences.append([*(round(float(v), 2) for v in f.o), .3, round(g - .4, 2), round(g + 2.7, 2)])
def street(h):
    """동쪽 보도의 물건"""
    h.wall(XX([(-34.65, 18.22), (-33.05, 18.12)]), yc(-34) + 1.08, "#a9a8a2", y0=yc(-34) - .3, mat="stucco", th=.25, side=1)
    [stairwell(h, *p) for p in G1.PITS]
    W, G, D = h.W, h.W.G, h.W.D; P = [I(*X(s, med(s))) for s in np.arange(-17, 81, 7.)]; M1.median(h, P[::-1]); subway(h)
    for s in (-31.7, -22.1, -13.6, -5.8, 1.5, 9.4, 17.8, 26.3, 37.4, 62.0): x, z = X(s, 11.45); h.tree(x, z, 9.2 if s < 50 else 7.6, "ginkgo"); g = h.gy(x, z); h.paint(Point(x, z).buffer(.75), ("#6f7a48", "turf"), lift=.13, trim=False); W.fences.append([round(x, 2), round(z, 2), .3, round(g - .3, 2), round(g + 3, 2)])
    bikerail(h, [(1.9, 10.75), (4.2, 10.75)]); bikerail(h, [(4.6, 10.75), (10.5, 10.75)]); bikerail(h, [(38.1, 10.45), (41.7, 10.4)]); bikerail(h, [(59.7, 9.65), (66.2, 9.55), (70.1, 9.5)])
    [h.rail(XX(L), 1.0, "#26282a", 2.2, 5, .05) for L in ([(-33.8, 11.2), (-27.8, 10.95)], [(-26.0, 10.95), (-24.2, 10.95)])]
    # 길 안내 화면, 견인 표지, 설비함, 노란 ㄷ자, 공공 자전거
    f = WF(-9.5, 11.6); g = h.gy(*f.o); f.box(G, -.5, .5, g - .05, g + 2.35, -.16, .16, PL("#23262a"), skip=""); [(v.box(D, -.42, .42, g + .35, g + 1.65, .16, .175, PL("#3f8fc8"), skip="b"), v.box(D, -.36, .36, g + .95, g + 1.55, .175, .18, PL("#dfeaf0"), skip="b"), W.sign(v, 0, g + 2.05, .175, .7, .3, "우현로", ("#23262a", "#f0d23a"), bare=True)) for v in (f, Fr(f.o, -f.t, -f.n))]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.5, 0), *f.uv(.5, 0))), round(g - .4, 2), round(g + 2.4, 2)])
    for s, t in ((-8.35, 11.3), (-20.6, 11.6)): y = spole(h, *X(s, t), 2.9, "#d9b83c", .045); f = WF(s, t - .06); disc(D, f, 0, y + 2.75, .42, .02, PL("#b8323a"), 22); disc(D, f, 0, y + 2.75, .35, .03, PL("#2c52a8"), 22); D.beam(f.p(-.24, y + 2.99, .036), f.p(.24, y + 2.51, .036), .07, .01, PL("#b8323a")); f.box(D, -.42, .42, y + 1.75, y + 2.25, .0, .03, PL("#eef0ee"), skip="b"); W.sign(f, 0, y + 2.08, .035, .66, .2, "견인지역", ("#eef0ee", "#2a3a6a"), bare=True)
    cab(h, -6.9, 11.35, 2.0, 1.15, 1.25, "#a9acab"); ubar(h, -5.75, -4.7, 10.75); cab(h, 24.0, 11.2, 2.3, 1.0, 1.05, "#b4b0ac"); ubar(h, 25.4, 26.9, 10.7); cab(h, 73.2, 12.4, 1.2, .9, 1.1)
    y = spole(h, *X(-2.4, 11.1), 2.25, "#3a62b0", .07); f = WF(-2.4, 11.1); f.box(D, -.42, .42, y + .5, y + .58, -.12, .12, PL("#b8323a"), skip=""); [cone_(D, *X(-2.4, 11.1), y + .7 + .34 * k, .075, .075, .17, PL("#c8d0dc" if k % 2 else "#b8323a"), n=8) for k in range(4)]
    # 굽은 기둥의 어린이보호 세모 표지, 깃발 기둥, 답동성당 갈색 안내판
    s, t = 12.5, 10.75; q = X(s, t); g = h.gy(*q); cone_(G, *q, g - .1, .07, .055, 4.6, PL("#9aa0a2"), n=8); D.beam(V(q[0], g + 4.5, q[1]), V(*_v(X(s - 1.1, t), g + 5.6)), .07, .07, PL("#9aa0a2")); D.beam(V(*_v(X(s - 1.1, t), g + 5.6)), V(*_v(X(s - 3.4, t - .4), g + 6.3)), .07, .07, PL("#9aa0a2")); W.fences.append([round(q[0], 2), round(q[1], 2), .15, round(g - .3, 2), round(g + 3, 2)])
    for f in (Fr(X(s - 3.4, t - .45), np.array(E_) * -1, np.array(D_)), Fr(X(s - 3.4, t - .45), np.array(E_), np.array(D_) * -1)): D.tri(f.p(-.62, g + 5.75, .03), f.p(.62, g + 5.75, .03), f.p(0, g + 6.85, .03), PL("#c8322c")); D.tri(f.p(-.46, g + 5.86, .036), f.p(.46, g + 5.86, .036), f.p(0, g + 6.66, .036), PL("#e9a92c")); [(f.box(D, u - .05, u + .05, g + 5.92, g + 5.92 + hh, .037, .042, PL("#1d1f21"), skip="b"), disc(D, f, u, g + 5.98 + hh, .055, .043, PL("#1d1f21"), 8)) for u, hh in ((-.1, .3), (.12, .2))]
    q = X(64.2, 10.15); g = h.gy(*q); cone_(G, *q, g - .1, .1, .08, 6.0, PL("#2a2622"), n=9); W.fences.append([round(q[0], 2), round(q[1], 2), .2, round(g - .3, 2), round(g + 3, 2)]); p = X(64.1, 8.5); c = (np.array(q) + p) / 2
    for o in (1, -1): f = Fr(tuple(c + np.array(D_) * .04 * o), np.array(E_) * -o, np.array(D_) * o); f.box(D, -1.0, 1.0, g + 4.55, g + 5.6, -.03, .02, PL("#8a5a32"), skip=""); f.box(D, -.95, .95, g + 4.6, g + 5.55, .02, .025, PL("#e6ddca"), skip="b"); f.box(D, -.92, .92, g + 4.63, g + 5.52, .025, .03, PL("#8a5a32"), skip="b"); W.sign(f, -.1, g + 5.25, .035, 1.4, .36, "답동성당", ("#8a5a32", "#f4efe2"), bare=True); W.sign(f, -.1, g + 4.88, .035, 1.4, .2, "Dapdong Cathedral", ("#8a5a32", "#f4efe2"), bare=True); D.beam(f.p(.76, g + 4.72, .035), f.p(.76, g + 5.35, .035), .05, .01, PL("#f4efe2")); D.tri(f.p(.64, g + 5.28, .037), f.p(.88, g + 5.28, .037), f.p(.76, g + 5.46, .037), PL("#f4efe2"))
    for s, t in ((29.2, 10.6), (41.9, 11.0)): sinpo(h, s, t, -1) if s > 40 else spole(h, *X(s, t), 5.4, "#9aa3a6", .05)
    f = Fr(X(29.2, 10.5), np.array(E_), np.array(D_) * -1); g = h.gy(*X(29.2, 10.6)); [(v.box(D, -.55, .55, g + 4.5, g + 5.5, .0, .05, PL("#1d2024"), skip=""), v.box(D, -.42, .42, g + 4.62, g + 5.38, .05, .055, PL("#2c5ab0"), skip="b"), D.tri(v.p(-.34, g + 4.68, .06), v.p(.34, g + 4.68, .06), v.p(0, g + 5.3, .06), PL("#e9edf2"))) for v in (Fr(X(29.25, 9.9), np.array(E_) * -1, np.array(D_)), Fr(X(29.15, 9.9), np.array(E_), np.array(D_) * -1))]; D.beam(V(*_v(X(29.2, 10.6), g + 5.3)), V(*_v(X(29.2, 9.8), g + 5.3)), .05, .05, PL("#9aa3a6"))
    for s, t in ((68.9, 12.3), (69.6, 11.1), (33.0, 12.4)): h.bollard(*X(s, t), col="#4a4e52", h=.85, r=.07, band="#8d9296")
    for s in (-27.0, 6.8, 31.0, 47.5, 71.5): spole(h, *X(s, 10.9), .02, "#9aa3a6") if False else None
    # 다니는 사람
    for (a, ta), (b, tb) in (((-30, 13.2), (-6, 13.0)), ((-4, 12.9), (20, 13.0)), ((22, 13.1), (47, 12.9)), ((48, 13.8), (72, 13.6))): p, q = np.array(X(a, ta)), np.array(X(b, tb)); W.lines.append([round(p[0], 2), round(p[1], 2), round(math.atan2(-(q[1] - p[1]), q[0] - p[0]), 3), round(math.dist(p, q), 1)])
def _v(q, y): return (q[0], y, q[1])
def houses(h): davich(h); clinic(h); lot(h); art(h); mural(h); daiso(h)
