"""우현로39번길 집들을 그리는 도구: 사진 화소로 자리를 적는 앞면 틀과 되풀이되는 물건 (dapdong_w39 가 불러 써요)"""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc
from baedari_s1h import slab, flat
from baedari_s2h import B, up
from dapdong_hill1 import unit
from dapdong_hill2 import spole, cone_o_
import dapdong_w39_geo as G
from dapdong_w39_geo import yc, zc, zN, zS
B.lt = lambda s, x, h, w, hh, *a, **k: s.let(x, h, w * (1.3 if not k.get('vertical') else 1.5), hh * (1.55 if not k.get('vertical') else 1.12), *a, **k)
def _ln(s, a, b, h0, h1, step, col, z=.012, w=.02):
    n = int((h1 - h0) / step); [s.b(a, b, h0 + step * k, h0 + step * k + w, .0, z, col, skip="b") for k in range(1, n + 1)]
def _vn(s, a, b, h0, h1, step, col, z=.02, w=.03):
    n = int((b - a) / step); [s.b(a + step * k, a + step * k + w, h0, h1, .0, z, col, skip="b") for k in range(1, n + 1)]
B.ln, B.vn = _ln, _vn                                                          # 가로 줄·세로 줄 무늬
class Q(B):
    """앞면 틀 + 사진 화소 읽기. u0: 왼쪽 끝의 x, sg: 왼쪽에서 오른쪽으로 갈 때 x 가 느는지(+1 북쪽 집) 주는지(-1 남쪽 집)"""
    def set(s, line, u0, sg): s.line, s.u0, s.sg = line, u0, sg; return s
    def p(s, v, x, y, off=0.): u, y_ = G.on(v, x, y, s.line, off); return (u - s.u0) * s.sg, y_
    def R(s, v, x0, yt, yb, x1, off=0.): a, t = s.p(v, x0, yt, off); b = s.p(v, x0, yb, off)[1]; c = s.p(v, x1, (yt + yb) / 2, off)[0]; return min(a, c), max(a, c), b, t
    def B_(s, r, z0, z1, col, **k): s.b(r[0], r[1], r[2], r[3], z0, z1, col, skip=k.pop("skip", "b"), **k)
    def W_(s, r, **k): s.w(r[0], r[1], r[2], r[3], **k)
    def G_(s, r, **k): s.gl(r[0], r[1], r[2], r[3], **k)
    def fr_(s, r, col, w=.08, z=.0, d=.08): s.fr(r[0], r[1], r[2], r[3], col, w=w, z=z, d=d)
    def T_(s, r, txt, bg, fg, z=.03, k=1., **kw): s.lt((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (r[1] - r[0]) * k, r[3] - r[2], txt, bg, fg, z=z, **kw)
    def tx(s, v, x0, x1, y, txt, bg, fg, z=.05, hh=.5, off=0.):
        """사진에서 글자가 차지한 가로 폭 그대로 쓴 글자판"""
        a, h_ = s.p(v, x0, y, off); b = s.p(v, x1, y, off)[0]; s.let((a + b) / 2, h_, abs(b - a) * 1.04, hh * 1.5, txt, bg, fg, z=z)
    def pl(s, a, b, y, z, col="#8f867c", mat="stone", lip=None):
        """집 앞 디딤단(높이 y, 앞으로 z). 올라설 수 없게 막아요"""
        s.b(a, b, -.25, y, .0, z, M(col, mat), skip="b"); lip and s.b(a - .02, b + .02, y, y + .03, .0, z + .03, lip, skip="b"); s.fe(a, b, z, -.5, 1.2)
def bld(h, side, xa, xb, rear, H, col, sc=None, more=(), y=None, **k):
    """길가 집 하나. 북쪽 집은 서→동(xa<xb), 남쪽 집은 동→서(xa>xb). rear: 뒤 모서리들 → [앞면 Q, 더한 앞면 B …]"""
    ln, sg = (zN, 1) if side == "N" else (zS, -1); a, b = (xa, ln(xa)), (xb, ln(xb)); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); o, _ = up(h, [a, b, *rear], H, col, [m, *more], y=yc((xa + xb) / 2) if y is None else y, side=sc, **k); q = o[0]; q.__class__ = Q; q.set(ln, xa, sg); return o
def ledge(q, a, b, y, z, col, t=.12): q.b(a, b, y, y + t, .0, z, col, skip="b")
def pot_(h, x, z, r=.18, c="#8a4a34", k="shrub", s=.32, hh=.34):
    D = h.W.D; g = h.gy(x, z); cone_(D, x, z, g, r * .8, r, hh, PL(c), n=9); bush_mark(D, x, g + hh + s * .5, z, s, k, 1.1)
def cone(h, x, z, big=False): cone_o_(h, x, z, "#c8402a")
def nopark(h, x, z, yaw, c="#d8432e", face="주차금지"):
    """붉은 주차금지 입간판(허리가 잘록한 꼴)"""
    D = h.W.D; g = h.gy(x, z); cone_(D, x, z, g, .26, .09, .55, PL(c), n=12); cone_(D, x, z, g + .5, .07, .1, .25, PL(c), n=10); t = np.array([math.cos(yaw), -math.sin(yaw)]); n = np.array([math.sin(yaw), math.cos(yaw)])
    for s_ in (1, -1): f = Fr((x, z), t * s_, n * s_); disc(D, f, 0, g + .98, .25, .04, PL(c), 16); disc(D, f, 0, g + .98, .2, .05, PL("#eceae4"), 14); h.W.sign(f, 0, g + 1.0, .055, .34, .13, face, ("#eceae4", "#c8302a"), bare=True)
    h.W.fences.append([round(x, 2), round(z, 2), .22, round(g - .2, 2), round(g + 1.2, 2)])
def lampost(h, x, z, d=(1., 0.), cam=True, sign=None):
    """개항누리길 검은 가로등: 옛 등 둘, 가로대에 흰 조명등 여덟. d: 가로대 방향"""
    D, W = h.W.D, h.W; g = h.gy(x, z); bk = PL("#1f2124"); d = np.array(d) / np.hypot(*d); cone_(h.W.G, x, z, g - .1, .11, .1, 1.5, M("#1f2124", "plain"), n=10); cone_(D, x, z, g + 1.4, .065, .055, 3.75, bk, n=8)
    D.beam(V(x - d[0] * 1.55, g + 4.55, z - d[1] * 1.55), V(x + d[0] * 1.55, g + 4.55, z + d[1] * 1.55), .06, .06, bk); [D.beam(V(x, g + 4.05, z), V(x + d[0] * s_ * .8, g + 4.52, z + d[1] * s_ * .8), .035, .035, bk) for s_ in (-1, 1)]
    for k in range(8): e = -1.45 + .414 * k; cone_(D, x + d[0] * e, z + d[1] * e, g + 4.6, .09, .11, .24, PL("#d9d6cc"), n=8)
    n = np.array([-d[1], d[0]])
    for s_ in (-1, 1):
        a = np.array([x, z]) + d * .3 * s_; D.beam(V(x, g + 4.9, z), V(a[0], g + 5.0, a[1]), .035, .035, bk); cone_(D, *a, g + 5.0, .1, .16, .34, PL("#ece8d8"), n=6); cone_(D, *a, g + 5.34, .2, .03, .18, bk, n=6); cone_(D, *a, g + 4.96, .06, .1, .05, bk, n=6); W.lamps.append([round(float(v), 2) for v in (a[0], g + 5.2, a[1])])
    if cam: [cone_(D, x + n[0] * .22, z + n[1] * .22, g + y_, .1, .1, .22, PL("#2c2e31"), n=8) for y_ in (3.45, 3.0)]; Fr((x, z), d).box(D, -.17, .17, g + 3.5, g + 4.2, -.24, -.06, PL("#cfcabd"), skip="")
    if sign: sign(g)
    W.fences.append([round(float(x), 2), round(float(z), 2), .16, round(g - .3, 2), round(g + 3, 2)])
def bar_(D, a, b, y0, y1, w, c): D.beam(V(a[0], y0, a[1]), V(b[0], y1, b[1]), w, w, c)
def orail(h, L, H=1.12, col="#6a6d6f"):
    """공영주차장 앞 무늬 쇠난간: 굵은 기둥, 세로 살, 부챗살 마름모"""
    D = h.W.D; c = PL(col)
    for a, b in zip(L, L[1:]):
        a, b = np.array(a), np.array(b); Ln = math.dist(a, b); n = max(1, round(Ln / 2.1)); u = (b - a) / Ln; P = [a + (b - a) * k / n for k in range(n + 1)]
        for p in P: cone_(D, *p, h.gy(*p) - .1, .07, .07, H + .14, c, n=8)
        for p, q in zip(P, P[1:]):
            g, g2 = h.gy(*p), h.gy(*q); f = Fr(tuple((p + q) / 2), u); w = math.dist(p, q) / 2; mid = lambda x: g + (g2 - g) * (x + w) / (2 * w); [D.beam(V(p[0], g + v, p[1]), V(q[0], g2 + v, q[1]), .04, .04, c) for v in (.1, H - .12)]
            for k in range(1, 14): x = -w + 2 * w * k / 14; y = mid(x); D.beam(f.p(x, y + .1, 0), f.p(x, y + H - .12, 0), .018, .018, c)
            for r in (.55, .85): A = [(-w * .9 + r * 1.3 * math.cos(v), H * .25 + r * .7 * math.sin(v)) for v in np.linspace(0, 1.4, 6)]; [D.beam(f.p(p0[0], mid(p0[0]) + p0[1], .02), f.p(p1[0], mid(p1[0]) + p1[1], .02), .026, .026, c) for p0, p1 in zip(A, A[1:])]
            y = mid(0) + H * .5; [D.tri(f.p(-.2, y, s_ * .025), f.p(0, y - .16, s_ * .025), f.p(.2, y, s_ * .025), c) for s_ in (1, -1)]; [D.tri(f.p(.2, y, s_ * .025), f.p(0, y + .16, s_ * .025), f.p(-.2, y, s_ * .025), c) for s_ in (1, -1)]
        fence_(h, tuple(a), tuple(b), h.gy(*a) - .5, h.gy(*b) + 1.3)
def park(h, x, z, dx, dz, k="sedan", c="#8f9498"): h.car(x, z, -math.atan2(dz, dx), k, c)
def boxu(h, x, z, w, d, hh, yaw_t, col="#c9cbc8", legs=0., block=True):
    """네모난 설비함·실외기. yaw_t: 길이 방향 (x, z)"""
    t = np.array(yaw_t, float); t /= np.hypot(*t); f = Fr((x, z), t); g = h.gy(x, z) + legs; D = h.W.D; f.box(h.W.G, -w / 2, w / 2, g - (.1 if not legs else 0), g + hh, -d / 2, d / 2, M(col, "plain"), skip=""); f.box(D, -w / 2 - .03, w / 2 + .03, g + hh, g + hh + .05, -d / 2 - .03, d / 2 + .03, PL("#dadbd8"), skip="")
    P = [f.uv(a, b) for a, b in ((-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2))]; block and [fence_(h, P[i], P[(i + 1) % 4], g - .6, g + hh) for i in range(4)]; return f, g
