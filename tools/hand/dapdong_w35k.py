"""우현로35번길 집들을 그리는 도구: 39번길 도구에 이 길의 사진 자리만 바꿔 끼워요 (dapdong_w35 가 불러 써요)"""
from dapdong_w39k import *
from baedari_s2h import sd
import dapdong_w35_geo as G5
from dapdong_w35_geo import yc, zc, zN, zS, on2
class R5(Q):
    def p(s, v, x, y, off=0.): u, y_ = G5.on(v, x, y, s.line, off); return (u - s.u0) * s.sg, y_
    def tx(s, v, x0, x1, y, txt, bg, fg, z=.05, hh=.5, off=None): super().tx(v, x0, x1, y, txt, bg, fg, z=z, hh=hh, off=z if off is None else off)      # 글자가 붙은 판이 나온 만큼 앞에서 재요
def ball3(D, x, y, z, r, c, sq=1., n=12, k=6):
    """둥근 공"""
    T = np.linspace(0, math.pi, k + 1); [cone_(D, x, z, y - r * sq * math.cos(a), r * max(.02, math.sin(a)), r * max(.02, math.sin(b)), r * sq * (math.cos(a) - math.cos(b)), PL(c), n=n) for a, b in zip(T, T[1:])]
def bld(h, side, xa, xb, rear, H, col, sc=None, more=(), y=None, **k):
    """길가 집 하나. 북쪽 집은 서→동(xa<xb), 남쪽 집은 동→서(xa>xb). → [앞면, 더한 앞면 …]"""
    ln, sg = (zN, 1) if side == "N" else (zS, -1); a, b = (xa, ln(xa)), (xb, ln(xb)); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); o, _ = up(h, [a, b, *rear], H, col, [m, *more], y=yc((xa + xb) / 2) if y is None else y, side=sc, **k); q = o[0]; q.__class__ = R5; q.set(ln, xa, sg); return o
def front(h, side, xa, xb, y=None):
    """몸통 없이 앞면 틀만"""
    ln, sg = (zN, 1) if side == "N" else (zS, -1); q = sd(h, [(xa, ln(xa)), (xb, ln(xb))], 0, 1, yc((xa + xb) / 2) if y is None else y); q.__class__ = R5; return q.set(ln, xa, sg)
def lp(q, v, x0, yt, yb, x1, c1, c2=None, txt=None, fg=None, z0=.0, z=.12, off=0., k=.9, edge=None, vertical=False):
    """사진 네모 그대로의 간판: 판 + (글자)"""
    r = q.R(v, x0, yt, yb, x1, off or z); q.b(*r, z0, z, c1, skip="b" if z0 < .05 else ""); edge and q.fr_(r, edge, w=.05, z=z, d=.02); txt and q.lt((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (r[1] - r[0]) * k / (1.5 if vertical else 1.3), (r[3] - r[2]) * .62, txt, c1 if isinstance(c1, str) else c2, fg, z=z + .008, vertical=vertical); return r
def side_sign(h, q, a, y0, y1, w, txt, bg, fg, off=.25, d=.14, vertical=True, frame=None):
    """벽에서 길 쪽으로 내민 간판(앞뒤 두 면)"""
    v = Fr(q.uv(a, off + w / 2), np.array(q.f.n), np.array(q.f.t)); D = h.W.D; v = v if v.t[0] * v.n[1] - v.t[1] * v.n[0] > 0 else Fr(v.o, -v.t, v.n); v.box(D, -w / 2, w / 2, q.y0 + y0, q.y0 + y1, -d / 2, d / 2, PL(frame or bg), skip="")
    for z_ in (v, Fr(v.o, -v.t, -v.n)): z_.box(D, -w / 2 + .03, w / 2 - .03, q.y0 + y0 + .03, q.y0 + y1 - .03, d / 2, d / 2 + .006, PL(bg), skip="b"); txt and h.W.sign(z_, 0, q.y0 + (y0 + y1) / 2, d / 2 + .012, w * .86, (y1 - y0) * .86, txt, (bg, fg), vertical=vertical, bare=True)
def banner(h, x, z, t, txt, bg="#5b2f8c", fg="#f0d84a", w=.62, hh=1.75, dots=("#c8743a", "#8a9a4a", "#d9c04a")):
    """세워 둔 천 알림판(길 쪽 두 면). 음식 사진은 옮기지 않고 빛깔 점으로만"""
    D = h.W.D; g = h.gy(x, z); t = np.array(t, float) / np.hypot(*t); f = Fr((x, z), t, np.array([-t[1], t[0]]))
    for v in (f, Fr(f.o, -f.t, -f.n)): v.box(D, -w / 2, w / 2, g + .08, g + hh, .0, .012, PL(bg), skip=""); h.W.sign(v, 0, g + hh - .3, .018, w * .88, .22, txt, (bg, fg), bare=True); [disc(D, v, -w * .22 + w * .44 * (k % 2), g + hh * .62 - .34 * (k // 2), w * .17, .02, PL(dots[k % len(dots)]), 12) for k in range(4)]
    D.beam(V(*f.p(-w / 2, g + .04, 0)), V(*f.p(w / 2, g + .04, 0)), .3, .06, PL("#3a3c40")); fence_(h, f.uv(-w / 2, 0), f.uv(w / 2, 0), g - .3, g + 1.8)
def globe_(h, q, a, y, z=.5, r=.17, c="#efe9d6"):
    D = h.W.D; f = q.f; x, zz = q.uv(a, z); ball3(D, x, q.y0 + y, zz, r, c); bar_(D, (x, zz), q.uv(a, .02), q.y0 + y + r, q.y0 + y + r + .1, .02, PL("#3a3c3e"))
def stool(h, x, z, c="#c8283a", stack=1, yaw=0.):
    """플라스틱 의자(겹쳐 쌓은 것도)"""
    D = h.W.D; g = h.gy(x, z); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); p = PL(c)
    for k in range(stack): o = .09 * k; f.box(D, -.21, .21, g + .42 + o, g + .45 + o, -.2, .2, p, skip=""); f.box(D, -.2, .2, g + .45 + o, g + .84 + o, -.21, -.18, p, skip=""); [f.box(D, s_ * .21 - .02, s_ * .21 + .02, g + .6 + o, g + .64 + o, -.2, .16, p, skip="") for s_ in (-1, 1)]
    [D.beam(V(*f.p(a, g + .43, b)), V(*f.p(a * 1.15, g, b * 1.15)), .035, .035, p) for a in (-.18, .18) for b in (-.17, .17)]; h.W.fences.append([round(float(x), 2), round(float(z), 2), .26, round(float(g) - .2, 2), round(float(g) + .9, 2)])
def quoin(q, a, b, y0, y1, left=True, col="#eceae8", z=.0):
    """모서리에 어긋나게 쌓은 흰 돌 모양 테"""
    n = max(1, round((y1 - y0) / .3)); s_ = (y1 - y0) / n; [q.b(*((a, b - (.12 if k % 2 else 0)) if left else (a + (.12 if k % 2 else 0), b)), y0 + s_ * k + .015, y0 + s_ * (k + 1) - .015, z, z + .07, col, skip="b") for k in range(n)]
def rsign(h, q, a, y, r, txt, bg, fg, off=.12, w=1.5, hh=.5, rim=None):
    """벽에서 길 쪽으로 내민 둥근 간판(앞뒤 두 면)"""
    D = h.W.D; v = Fr(q.uv(a, off + r), np.array(q.f.n), np.array(q.f.t)); v = v if v.t[0] * v.n[1] - v.t[1] * v.n[0] > 0 else Fr(v.o, -v.t, v.n); bar_(D, q.uv(a, .02), q.uv(a, off + r), q.y0 + y + r + .03, q.y0 + y + r + .03, .03, PL("#3a3c3e"))
    for z_ in (v, Fr(v.o, -v.t, -v.n)): disc(D, z_, 0, q.y0 + y, r, .06, PL(rim or "#8f9294"), 22); disc(D, z_, 0, q.y0 + y, r * .93, .066, PL(bg), 22); [h.W.sign(z_, 0, q.y0 + y + r * (.34 * (len(txt) - 1) / 2 * 1.5 - .5 * k), .072, r * w, r * hh * (1. if len(txt) < 2 else .8), t, (bg, fg), bare=True) for k, t in enumerate(txt)]
