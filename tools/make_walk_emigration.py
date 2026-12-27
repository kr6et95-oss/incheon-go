"""한국이민사박물관 걸어 보기 장면의 안쪽(로비 → 연표 복도 → 제1·제2전시실 → 제3·제4전시실)을 코드로 만듭니다. (AI 생성 아님, 2026-12-27)

방의 자리와 순서는 로비의 층별 안내도, 벽 빛깔·전시물·글자는 박물관 누리집의 온라인 관람(3D VR)을 눈으로 보고 옮겼어요. 사진과 설명글은 들어 있지 않아요
(그림은 make_mural_emigration.py 가 새로 그려요). 겉모습과 터는 em_museum.py, 둘레 동네는 make_town.py wolmi.
좌표: 안에서는 박물관 좌표(em_museum), 저장할 때 월미도 장면 좌표로 옮겨요.
사용: python3 -B tools/make_walk_emigration.py → assets/walk/emigration.glb, emigration-movers.glb
"""
import json, math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
import shapely, glbkit
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import em_museum as E
from em_museum import pol, ring, polys, rad, CX, CZ, R, F1, F2, FOOT, NARM, CORR, SWR, SOUTH, STAIR, CIRC
from glbkit import Mesh, hexcol, save_parts, save_tile_groups
from townkit import V, M, Fr, PL, cap, shade, tint
from figures import standing_person, SKIN, HAIR
from walkkit import Rand
OUTD = os.path.join(HERE, "..", "assets", "walk"); ART = json.load(open(os.path.join(HERE, "data", "emigration_art.json"), encoding="utf-8")); rnd = Rand(1902); RG = np.random.default_rng(1902)
O = np.array([-518.79162716, 684.386302]); Y0 = 1.8                                       # make_town.py cfg_wolmi 의 박물관 자리와 같은 값
W, S, D, CE, GL = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(); SIGNS = []; RN = R - .3
H1, H2 = F1 + 3.9, F2 + 4.1                                                                # 천장
def mk(o, n): n = np.array(n, float) / np.hypot(*n); return Fr(o, (n[1], -n[0]), n)         # n 쪽에서 바라보는 벽 틀(x 는 보는 사람의 오른쪽)
def fa(a, r=RN): p = pol(a, r); return Fr(p, (-math.sin(rad(a)), math.cos(rad(a))), (-math.cos(rad(a)), -math.sin(rad(a))))      # 둥근 바깥벽을 안에서 본 틀
def seg(a, b, inward): t = np.array(b, float) - np.array(a, float); L = float(np.hypot(*t)); t /= L; n = np.array([-t[1], t[0]]); f = mk(a, n) if n @ (np.array(inward) - np.array(a)) > 0 else mk(b, -n); return f, L      # 두 점을 잇는 벽, inward 쪽에서 봐요
def sheet(m, f, L, y0, y1, col, holes=(), x0=0.):
    xs = sorted({x0, L, *[v for h in holes for v in h[:2]]}); ys = sorted({y0, y1, *[v for h in holes for v in h[2:4]]})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if b - a > 1e-3 and d - c > 1e-3 and not any(h[0] - .01 <= a and b <= h[1] + .01 and h[2] - .01 <= c and d <= h[3] + .01 for h in holes): f.quad(m, [(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], col)
def arcw(m, r, a0, a1, y0, y1, col, n=None, step=3.0):
    A = np.linspace(a0, a1, n or max(1, int(round(abs(a1 - a0) / step))) + 1)
    for i, (a, b) in enumerate(zip(A, A[1:])): p, q = pol(a, r), pol(b, r); m.quad(V(p[0], y0, p[1]), V(q[0], y0, q[1]), V(q[0], y1, q[1]), V(p[0], y1, p[1]), col(i) if callable(col) else col)
def art(k, f, x, y, w, z=.03, h=None, glow=False, frame=None):
    """그림판: 틀 f 의 (x, y) 가 판 가운데"""
    sh, u0, v0, u1, v1, ar = ART[k]; h = h or w / ar; p = f.p(x, y, z); it = {"art": sh, "uv": [u0, v0, u1, v1], "at": [round(float(p[0] + O[0]), 3), round(float(p[1] + Y0), 3), round(float(p[2] + O[1]), 3)], "yaw": round(f.face(), 4), "w": round(w, 3), "h": round(h, 3)}; SIGNS.append(it)
    if frame: f.box(D, x - w / 2 - .05, x + w / 2 + .05, y - h / 2 - .05, y + h / 2 + .05, max(0, z - .06), z - .012, frame, skip="b")
    else: f.box(D, x - w / 2, x + w / 2, y - h / 2, y + h / 2, 0, z - .012, WH, skip="b")
def curved(k, a, y, w, z=.04, r=RN, n=None, h=None):
    """둥근 벽을 따라 그림을 여러 조각으로 나눠 붙여요"""
    sh, u0, v0, u1, v1, ar = ART[k]; h = h or w / ar; n = n or max(1, int(round(w / .9))); da = math.degrees(w / (r - z)) / n
    for i in range(n):
        f = fa(a - da * n / 2 + da * (i + .5), r); p = f.p(0, y, z + .012); uu = [u0 + (u1 - u0) * i / n, v0, u0 + (u1 - u0) * (i + 1) / n, v1]; ww = 2 * (r - z) * math.tan(math.radians(da / 2)) + .004
        SIGNS.append({"art": sh, "uv": [round(q, 5) for q in uu], "at": [round(float(p[0] + O[0]), 3), round(float(p[1] + Y0), 3), round(float(p[2] + O[1]), 3)], "yaw": round(f.face(), 4), "w": round(ww, 3), "h": round(h, 3)}); f.box(D, -ww / 2, ww / 2, y - h / 2, y + h / 2, 0, z, WH, skip="b")
def txt(f, x, y, w, h, t, fg="#3a3631", bg=None, z=.03, s=None, vertical=False):
    p = f.p(x, y, z); it = {"at": [round(float(p[0] + O[0]), 3), round(float(p[1] + Y0), 3), round(float(p[2] + O[1]), 3)], "yaw": round(f.face(), 4), "w": w, "h": h, "t": t, "fg": fg}; it.update({"bg": bg} if bg else {"bare": True, "bg": "rgba(0,0,0,0)"}); s and it.update(s=s); vertical and it.update(vertical=1); SIGNS.append(it)
WH = PL("#eceae4"); BEI = M("#cfc9bd", "stucco"); BEI2 = M("#c6c0b4", "stucco"); GRY = PL("#8d8f90"); DK = PL("#2f3336"); STL = PL("#b9bfc3"); WOOD = M("#7a3b26", "hwood"); WOODL = M("#a9774c", "hwood"); CARP = PL("#a49788"); CARP2 = PL("#8d8174"); BRN = M("#8a5638", "stucco"); BRK = M("#a35a48", "brick"); ORG = PL("#d9682f"); RED = PL("#b3261c"); YEL = PL("#e2a21e"); TEAL = PL("#1f5a58"); SAL = PL("#e58f73"); DRED = PL("#8d2330"); LBL = PL("#8cc3de"); LBL2 = PL("#6fb0d2"); NAVY = PL("#1d3350"); PLK = M("#8f4a2a", "wood"); PLK2 = M("#7d3f24", "wood"); BLK = PL("#23211f"); RST = PL("#5b4a40"); LAMP = PL("#fff6de"); CEI = PL("#f1efe9"); CDK = PL("#1f2326"); CRED = PL("#6d2a22"); GRAN = M("#8f8f8c", "terrazzo"); MARB = PL("#cfcac1"); TILE = PL("#d3d8d6"); TILEG = PL("#737578"); BGR = PL("#3c3e40"); CASE = PL("#4a4f52")
def lamps(poly, y, step=2.2, sz=.32, m=None):
    b = poly.bounds
    for x in np.arange(b[0] + step / 2, b[2], step):
        for z in np.arange(b[1] + step / 2, b[3], step):
            if poly.buffer(-.4).contains(Point(x, z)): (m or CE).box((x, y - .035, z), (sz, .03, sz), LAMP)
def glass(f, x0, x1, y0, y1, z=0., col=None): f.quad(GL, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col or hexcol("#cfe6ea"))
def case(f, x0, x1, z0, z1, yb, h=.36, legs=True, base=None, items=6, m=None):
    """유리 진열장: 짙은 받침 + 안쪽 흰 바닥과 옛 책·종이 + 유리"""
    m = m or S; yb0 = f._y
    if legs: f.box(m, x0 + .12, x1 - .12, yb0, yb, z0 + .1, z1 - .1, base or CASE, skip="d")
    f.box(m, x0, x1, yb, yb + .10, z0, z1, base or CASE, skip=""); f.box(D, x0 + .04, x1 - .04, yb + .10, yb + .125, z0 + .04, z1 - .04, PL("#f4f1e8"), skip="d"); w = (x1 - x0 - .2) / max(1, items)
    for i in range(items):
        c = PL(("#c9ae83", "#e9dfc8", "#8d6b4a", "#d8c7a2", "#5f6f78", "#efe8d8")[int(RG.integers(0, 6))]); u = x0 + .1 + w * (i + .5); a, b = w * RG.uniform(.25, .4), (z1 - z0) * RG.uniform(.2, .34); f.box(D, u - a, u + a, yb + .125, yb + .125 + RG.uniform(.012, .05), (z0 + z1) / 2 - b, (z0 + z1) / 2 + b, c, skip="d")
    for a, b, c, d in ((x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)): GL.quad(f.p(a, yb + .1, b), f.p(c, yb + .1, d), f.p(c, yb + .1 + h, d), f.p(a, yb + .1 + h, b), hexcol("#cfe6ea"))
    GL.quad(f.p(x0, yb + .1 + h, z0), f.p(x1, yb + .1 + h, z0), f.p(x1, yb + .1 + h, z1), f.p(x0, yb + .1 + h, z1), hexcol("#cfe6ea"))
def fy(f, y): f._y = y; return f
def statue(x, y, z, face, scale=1.0, col="#efeeea", seated=False):
    c = PL(col); a = Mesh(); standing_person(a, 0, 0, 0, 0.0, c, c, skin=c, hair=c, scale=scale); keep_people(a, x, y, z, face, None)
def keep_people(a, x, y, z, face, col):
    """사람 모형을 한 덩어리 도형으로(움직이지 않는 전시 인형)"""
    co, si = math.cos(face), math.sin(face); b = len(D.p); D.p += [V(x + p[0] * co + p[2] * si, y + p[1], z - p[0] * si + p[2] * co) for p in (np.asarray(q, float) for q in a.p)]; D.c += [col or c for c in a.c]; D.i += [b + i for i in a.i]
def figure(x, y, z, face, shirt, pants, scale=1.0, **k): a = Mesh(); standing_person(a, 0, 0, 0, 0.0, PL(shirt), PL(pants), scale=scale, **k); keep_people(a, x, y, z, face, None)
def screen(f, x, y, w, h, z=.0, post=None, col="#33415c"):
    f.box(D, x - w / 2 - .04, x + w / 2 + .04, y - h / 2 - .04, y + h / 2 + .04, z, z + .07, BLK); f.quad(D, [(x - w / 2, y - h / 2, z + .075), (x + w / 2, y - h / 2, z + .075), (x + w / 2, y + h / 2, z + .075), (x - w / 2, y + h / 2, z + .075)], PL(col))
    if post is not None: f.box(S, x - .04, x + .04, post, y - h / 2, z - .02, z + .05, STL, skip="d")
def rope(P, y, h=.92, col="#2d5fa8", post=STL):
    """띠를 두른 안내 기둥"""
    for x, z in P: S.cyl((x, z), .035, .035, y, y + h, post, seg=8); S.cyl((x, z), .16, .16, y, y + .03, post, seg=12)
    for a, b in zip(P, P[1:]): D.beam(V(a[0], y + h - .08, a[1]), V(b[0], y + h - .08, b[1]), .02, .06, PL(col))
def rail(P, y, h=.95, glassy=True):
    for (a, b) in zip(P, P[1:]):
        n = max(1, int(math.dist(a, b) / 1.3)); [S.cyl((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), .022, .022, y, y + h, STL, seg=6) for i in range(n + 1)]; S.beam(V(a[0], y + h, a[1]), V(b[0], y + h, b[1]), .06, .05, PL("#8a5a34")); S.beam(V(a[0], y + .5, a[1]), V(b[0], y + .5, b[1]), .02, .02, STL)
        if glassy: GL.quad(V(a[0], y + .08, a[1]), V(b[0], y + .08, b[1]), V(b[0], y + h - .08, b[1]), V(a[0], y + h - .08, a[1]), hexcol("#cfe6ea"))
def cane(x, y, z, h=None, k=3):
    """사탕수수: 마디진 자줏빛 줄기와 휘어진 긴 잎"""
    h = h or rnd.u(1.7, 2.5); a0 = rnd.u(0, 6.28); lean = rnd.u(.02, .12); tx, tz = lean * math.cos(a0), lean * math.sin(a0); st = PL(("#4b3a3f", "#6a5a3a", "#5a4438")[rnd.i(3)]); D.beam(V(x, y, z), V(x + tx, y + h * .62, z + tz), .035, .035, st)
    for i in range(k + 3):
        a = a0 + i * 2.4 + rnd.u(-.3, .3); L = rnd.u(.55, .95); b = y + h * rnd.u(.45, .68); c, s = math.cos(a), math.sin(a); p0 = V(x + tx * .8, b, z + tz * .8); p1 = p0 + V(c * L * .45, L * .55, s * L * .45); p2 = p0 + V(c * L, L * rnd.u(.0, .5), s * L); w = V(-s, 0, c) * .036; g = PL(("#5f8f3a", "#7aa648", "#4d7a33", "#8fae52")[rnd.i(4)]); D.quad(p0 - w * .6, p0 + w * .6, p1 + w, p1 - w, g); D.tri(p1 - w, p1 + w, p2, g)
def grid_ceiling(poly, y, y2):
    """가운데가 뚫린 천장: 흰 둘레 + 그 위 검은 격자"""
    b = poly.bounds; cap(CE, poly.buffer(.05), y2, CDK); [bandz(q, y, y2) for q in polys(poly)]
    for x in np.arange(b[0], b[2], .8):
        g = LineString([(x, b[1]), (x, b[3])]).intersection(poly); [CE.beam(V(*(p := l.coords)[0][:1], y2 - .12, p[0][1]), V(p[-1][0], y2 - .12, p[-1][1]), .03, .05, PL("#3b4246")) for l in getattr(g, "geoms", [g]) if l.length > .3]
    for z in np.arange(b[1], b[3], .8):
        g = LineString([(b[0], z), (b[2], z)]).intersection(poly); [CE.beam(V(l.coords[0][0], y2 - .12, l.coords[0][1]), V(l.coords[-1][0], y2 - .12, l.coords[-1][1]), .03, .05, PL("#3b4246")) for l in getattr(g, "geoms", [g]) if l.length > .3]
def bandz(p, y0, y1):
    P = list(p.exterior.coords)
    for a, b in zip(P, P[1:]): CE.quad(V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1]), CEI)
IN = FOOT.buffer(-.3, join_style=2); A_ = lambda *p: Polygon(p).buffer(0)
# ── 1층 ─────────────────────────────────────────────────────────────────────────
RC, RR = np.array([-7.7, 9.3]), 4.6                                                       # 둥근 방(제4전시실)
def rp(a, r=RR): return (RC[0] + r * math.cos(rad(a)), RC[1] + r * math.sin(rad(a)))
TA, TB = (11.6, 18.35), (20.6, 10.55)                                                     # 로비 남동쪽(승강기·화장실) 벽
def floor1():
    y = F1 + .02; lob = unary_union([IN.intersection(sbox(.9, 10.3, 40, 40)).intersection(A_((.9, 10), (30, 10), TB, TA, (11.6, 30), (.9, 30))), sbox(-.9, 10.2, .95, 12.4), sbox(2.0, 7.6, 4.6, 10.4), sbox(13.9, 7.6, 15.7, 10.4)]); cap(W, lob, y, MARB)
    for i, x in enumerate(np.arange(1.6, 20, 1.15)):
        for j, z in enumerate(np.arange(10.9, 20, 1.15)):
            if lob.buffer(-.25).contains(Point(x, z)): cap(D, Polygon([(x - .15, z), (x, z - .15), (x + .15, z), (x, z + .15)]), y + .012, PL("#33332f"))
    rd = Polygon([rp(a, RR) for a in range(0, 360, 10)]); cap(W, rd, y, PL("#cdcfca")); cap(D, Polygon([rp(a, 3.55) for a in range(0, 360, 10)]), y + .02, WOODL)
    for r0, r1 in ((3.55, 3.68), (4.42, 4.52)): cap(D, Polygon([rp(a, r1) for a in range(0, 360, 8)], [[rp(a, r0) for a in range(0, 360, 8)]]), y + .024, LBL2)
    hall = IN.intersection(sbox(-11.2, 10.3, .9, 40)).difference(rd.buffer(.01)).difference(sbox(-.9, 10, .95, 12.4)); cap(W, hall, y, PL("#bdb1a0")); co = sbox(-6.1, -8.7, -2.6, 5.6).difference(rd); cap(W, co, y, TILE)
    g3 = NARM.buffer(-.3, join_style=2); cap(W, g3, y, CARP); wd = ring(17.8, RN, 203, 256).intersection(g3); cap(D, wd, y + .015, WOOD); cap(W, sbox(-6.2, -9.0, -2.5, -8.3), y - .004, CARP); return lob, hall, co, g3
def ceil1(lob, hall, co, g3):
    y = H1; cap(CE, lob.union(hall), y, CEI); lamps(lob, y, 2.4); lamps(hall, y, 2.2); rd = Polygon([rp(a, RR) for a in range(0, 360, 10)]); cap(CE, rd, y, CEI); [CE.cyl(rp(a, 2.9), .16, .16, y - .04, y, LAMP, seg=10) for a in range(0, 360, 40)]; cap(CE, co, y, LBL); [CE.box((x, y - .08, -1.8), (.5, .06, 13.4), WH) for x in (-5.2, -3.4)]
    ov = ring(15.0, 18.6, 206, 268).intersection(g3.buffer(-1.0)); ov = ov.difference(ring(11, 14.9, 252, 290)); cap(CE, g3.difference(ov).difference(ring(11, 14.65, 252.9, 290)), y - .1, CEI); grid_ceiling(ov, y - .1, y + .25); lamps(ring(18.8, RN, 200, 286).intersection(g3), y - .1, 1.7, .2)
def stairs_main():
    """로비에서 2층으로: 검은 화강석 계단 + 놋쇠 손잡이"""
    n, x0, x1 = 29, 14.2, 3.4; rs = (F2 - F1) / n; tr = (x0 - x1 - 1.2) / (n - 1); x = x0; y = F1; z0, z1 = 7.75, 10.1; ST, ST2 = M("#3a3d40", "slab"), PL("#2a2c2e"); mid = 14; P = [(x0 + .3, F1)]
    for k in range(n):
        S.quad(V(x, y, z0), V(x, y, z1), V(x, y + rs, z1), V(x, y + rs, z0), ST2); y += rs; w = 1.2 + tr if k == mid else tr if k < n - 1 else .02; W.quad(V(x, y, z0), V(x, y, z1), V(x - w, y, z1), V(x - w, y, z0), ST); D.quad(V(x - .05, y + .004, z0), V(x - .05, y + .004, z1), V(x - .09, y + .004, z1), V(x - .09, y + .004, z0), PL("#c8b27a")); x -= w; (k == mid or k == mid - 1 or k == n - 1) and P.append((x, y))
    for z in (z0 + .06, z1 - .06):
        for (a, b), (c, d) in zip(P, P[1:]): D.beam(V(a, b + .92, z), V(c, d + .92, z), .06, .05, PL("#9a6a3c")); D.beam(V(a, b + .5, z), V(c, d + .5, z), .02, .02, STL); [S.cyl((a + (c - a) * q, z), .022, .022, b + (d - b) * q, b + (d - b) * q + .92, STL, seg=6) for q in (.0, .5)]; GL.quad(V(a, b + .12, z), V(c, d + .12, z), V(c, d + .85, z), V(a, b + .85, z), hexcol("#cfe6ea"))
    f, L = seg((-.9, 7.6), (-.9, 10.3), (3, 9)); 
    for y0, y1 in ((F1, H1), (F2, H2)): sheet(S, f, L, y0, y1, GRAN); f.box(D, .75, 1.95, y0, y0 + 2.25, .0, .04, STL, skip="b"); f.box(D, 1.33, 1.37, y0, y0 + 2.2, .04, .05, DK, skip="b"); f.box(D, .65, 2.05, y0, y0 + 2.35, .0, .02, DK, skip="b")       # 승강기
    for a, b, y0, y1, c in (((-.9, 7.62), (2.0, 7.62), F1, H1, GRAN), ((-.9, 7.62), (4.9, 7.62), F2, H2, GRAN), ((15.7, 7.6), (15.7, 10.3), F1, H1, GRAN), ((15.7, 7.6), (15.7, 10.3), F2, H2, GRAN), ((3.4, 7.6), (3.4, 10.2), F1, F2 - .06, GRAN)): f, L = seg(a, b, (8, 9.0)); sheet(S, f, L, y0, y1, c)
    cap(W, sbox(-.9, 7.6, 3.42, 10.3), F2 + .02, BGR); cap(W, sbox(14.2, 7.6, 15.7, 10.3), F2 + .02, BGR); f, L = seg((14.2, 7.7), (14.2, 10.2), (10, 9)); f.box(S, 0, L, F2 - .5, F2 + .02, -.05, .02, WH); rail([(14.25, 7.8), (14.25, 10.2)], F2 + .02); cap(CE, sbox(-.9, 7.4, 15.8, 10.3), H2, CEI); lamps(sbox(-.9, 7.4, 15.8, 10.3), H2, 2.6)
    cap(CE, sbox(-.9, 7.5, 3.4, 10.3), H1, CEI); cap(CE, sbox(14.2, 7.5, 15.8, 10.3), F2 - .5, CEI); f, L = seg((3.4, 10.25), (14.2, 10.25), (8, 9)); sheet(S, f, L, F1, F2 + .02, GRAN)
def lobby():
    f, L = seg((4.6, 10.42), (13.9, 10.42), (8, 14)); fy(f, F1)                             # 살을 댄 벽 · 세계 지도 · 이름 벽
    sheet(S, f, L, F1, H1, PL("#8f8a80")); [f.box(D, 0, L, y, y + .075, .0, .07, PL("#cbc6ba"), skip="b") for y in np.arange(F1 + .06, H1, .15)]
    f.box(D, .35, 4.35, F1 + .85, F1 + 3.15, .0, .16, NAVY, skip="b"); art("world", f, 2.35, F1 + 2.0, 3.9, .18, 2.16); f.box(S, 4.75, 8.55, F1, H1 - .05, .0, .20, M("#7b3b26", "wood"), skip="b"); [f.box(D, 4.75, 8.55, y, y + .02, .2, .212, PL("#4d2417"), skip="b") for y in np.arange(F1 + .5, H1, .48)]
    txt(f, 6.65, F1 + 2.95, 3.3, .62, "한국이민사박물관", "#e8c87a", z=.23); txt(f, 6.65, F1 + 2.45, 3.3, .2, "THE MUSEUM OF KOREA EMIGRATION HISTORY", "#e8c87a", z=.23); txt(f, 6.65, F1 + 1.75, 2.9, .24, "미주 이민 100주년을 기념하여 세웠습니다", "#f3e6d4", z=.23); txt(f, 6.65, F1 + 1.4, 2.4, .2, "2008. 6. 13. 개관", "#f3e6d4", z=.23)
    f = fy(mk((13.0, 11.2), (0, 1)), F1); f.box(S, -.62, .62, F1, F1 + 1.92, -.09, .0, M("#2f6b58", "plain")); art("info", f, .05, F1 + 1.02, 1.12, .02, 1.6); f.box(D, -.62, -.52, F1 + .1, F1 + 1.85, .0, .03, LBL); f = mk((14.6, 11.4), (-.35, 1)); [f.box(S, -.4, .4, F1 + .25 * k, F1 + .25 * k + .3, -.1 - .14 * k, .3 - .14 * k, M("#7a3223", "plain"), skip="") for k in range(5)]; [f.box(D, -.3 + .2 * i, -.16 + .2 * i, F1 + .3 + .25 * k, F1 + .52 + .25 * k, .3 - .14 * k, .31 - .14 * k, PL(("#7fae62", "#e9e4d8", "#c9b27a", "#8fb8cf")[(i + k) % 4])) for k in range(5) for i in range(4)]
    f, L = seg(TA, TB, (8, 14)); fy(f, F1); sheet(S, f, L, F1, H1, GRAN); f.box(D, 0, L, F1 + 1.0, F1 + 1.06, 0, .012, PL("#c9c4b8"), skip="b"); f.box(D, 0, L, F1, F1 + .16, 0, .015, BLK, skip="b")
    for x, w, c in ((3.1, 1.15, STL), (6.3, 1.0, PL("#8fb3b0"))): f.box(D, x - w / 2 - .12, x + w / 2 + .12, F1, F1 + 2.3, .0, .03, DK, skip="b"); f.box(D, x - w / 2, x + w / 2, F1, F1 + 2.16, .03, .05, c, skip="b")
    f.box(D, 3.09, 3.11, F1, F1 + 2.16, .05, .06, DK, skip="b"); txt(f, 6.3, F1 + 2.5, .9, .22, "화장실", "#ffffff", "#2d5fa8"); f.box(D, .5, 2.2, F1 + 1.1, F1 + 2.4, .0, .05, PL("#8a8f92"), skip="b"); f.box(D, .58, 2.12, F1 + 1.18, F1 + 2.32, .05, .055, PL("#eef0ee"), skip="b")
    f, L = seg((15.72, 10.4), (20.4, 10.4), (13, 14)); fy(f, F1); sheet(S, f, L, F1, H1, GRAN); [f.box(D, .2, 3.8, F1 + .95 + .14 * j, F1 + 1.05 + .14 * j, .01, .035, PL("#c9b48a") if (j * 5 + 2) % 3 else PL("#b39a6a"), skip="b") for j in range(12)]; [f.box(D, .2 + .45 * i, .23 + .45 * i, F1 + .93, F1 + 2.62, .036, .04, GRY, skip="b") for i in range(9)]; txt(f, 2.0, F1 + 2.85, 1.6, .26, "기증자 명단", "#4a4a46")
    f, L = seg((.9, 12.4), (.9, 19.2), (5, 15)); fy(f, F1); sheet(S, f, L, F1, H1, GRAN); f.box(D, 0, L, F1, F1 + .16, 0, .015, BLK, skip="b"); art("blossom", f, L - 3.2, F1 + 2.35, 3.0, .06, 1.9, frame=PL("#5a3a24"))
    # 안내대(ㄱ 자)
    TB1, TB2 = PL("#e8dcb8"), PL("#d6c79c"); S.box((2.5, F1, 14.6), (.62, 1.04, 4.2), TB2, top=TB1); S.box((2.5, F1 + 1.0, 14.6), (.86, .06, 4.4), TB1); S.box((1.75, F1, 12.75), (1.5, 1.04, .6), TB2); S.box((1.75, F1 + 1.0, 12.75), (1.7, .06, .8), TB1); D.box((2.4, F1 + 1.06, 13.8), (.5, .34, .06), DK, yaw=1.2); D.box((2.5, F1 + 1.06, 15.4), (.3, .26, .22), WH); figure(1.7, F1, 14.4, 0.0, "#4a6f8f", "#2b2f3a", scale=1.0)
    # 정문: 안쪽 유리문 줄(가운데 열림)과 바깥 유리문
    f = fy(mk((4.4, 17.55), (0, -1)), F1); f = Fr((4.4, 17.55), (1, 0), (0, -1)); f._y = F1
    for a, b in ((0, 1.9), (4.1, 6.0)): glass(f, a, b, F1 + .1, F1 + 2.3); f.box(S, a, b, F1, F1 + .1, -.05, .05, STL); f.box(S, a, b, F1 + 1.02, F1 + 1.08, -.03, .03, STL)
    glass(f, 0, 6.0, F1 + 2.4, H1); f.box(S, 0, 6.0, F1 + 2.3, F1 + 2.4, -.05, .05, STL); [f.box(S, x - .04, x + .04, F1, H1, -.05, .05, STL) for x in (0, 1.9, 4.1, 6.0)]; f2 = Fr((6.3, 17.55), (0, 1), (1, 0)); glass(f2, .05, 1.0, F1 + .05, F1 + 2.25); f2 = Fr((8.5, 17.55), (0, 1), (-1, 0)); glass(f2, .05, 1.0, F1 + .05, F1 + 2.25)
    for x, z in ((4.4, 17.55), (10.4, 17.55)): f3, L = seg((x, z), (x, 19.45 if x < 6 else 18.78), (7.4, 18.5)); sheet(S, f3, L, F1, H1, GRAN)
    f3, L = seg((.9, 17.55), (4.4, 17.55), (3, 15)); sheet(S, f3, L, F1, H1, GRAN); f3, L = seg((10.4, 17.55), (12.4, 17.55), (11, 15)); sheet(S, f3, L, F1, H1, GRAN)
    A = np.linspace(75.5, 91.0, 7); ring_ = lambda a, b, y0, y1: GL.quad(*[V(p[0], y, p[1]) for p, y in ((pol(a, R - .25), y0), (pol(b, R - .25), y0), (pol(b, R - .25), y1), (pol(a, R - .25), y1))], hexcol("#cfe6ea"))
    for i in range(6): (ring_(A[i], A[i + 1], F1 + .05, F1 + 2.35) if i not in (2, 3) else None); ring_(A[i], A[i + 1], F1 + 2.4, F1 + 3.0)
    for i in range(6):
        if i in (2, 3): continue
        p, q = pol(A[i], R - .25), pol(A[i + 1], R - .25); [S.beam(V(p[0], F1 + y, p[1]), V(q[0], F1 + y, q[1]), .05, .06, STL) for y in (.05, 1.05)]
    arcw(CE, R - .28, 75.5, 91, F1 + 3.0, H1, GRAN, 6); cap(W, IN.intersection(sbox(4.4, 17.5, 10.4, 30)), F1 + .03, M("#4a4b4c", "slab"))
def hall14():
    arcw(S, RN - .02, 101.5, 128, F1, H1, NAVY); [curved(k, a, F1 + 1.5, 1.35, .10, RN - .02, 2, 2.4) for k, a in (("now3", 106.0), ("now2", 110.3), ("now1", 114.6), ("now2", 118.9))]
    f, L = seg((.88, 12.4), (.88, 19.4), (-3, 16)); fy(f, F1); sheet(S, f, L, F1, H1, BEI2); f.box(D, L - 6.0 if False else 1.0, 4.6, F1 + 1.05, F1 + 2.35, .0, .04, M("#c89a62", "plain"), skip="b"); f.box(S, .8, 4.8, F1, F1 + .85, .0, .55, WH, skip="b"); txt(f, 2.8, F1 + 2.62, 2.9, .3, "이민 역사 여행을 마치며", "#3a3631"); [f.box(D, 2.2 + .26 * i, 2.38 + .26 * i, F1 + 1.12 + .24 * j, F1 + 1.31 + .24 * j, .04, .05, WH, skip="b") for i in range(5) for j in range(4)]
    f, L = seg((-3.4, 12.4), (.88, 12.4), (-2, 15)); sheet(S, f, L, F1, H1, NAVY, holes=[(1.5, 3.4, F1 - .01, F1 + 2.5)] if f.o[0] < 0 else [(L - 3.4, L - 1.5, F1 - .01, F1 + 2.5)]); f, L = seg((-.9, 10.3), (-.9, 12.4), (0, 11)); sheet(S, f, L, F1, H1, GRAN); f, L = seg((-3.4, 12.4), (-3.4, 10.2), (-1, 11.5)); sheet(S, f, L, F1, H1, NAVY)
def round_room():
    gaps = ((286, 320), (28, 57)); inn = lambda a: any(g0 <= (a % 360) <= g1 for g0, g1 in gaps); A = np.arange(0, 361, 4.0)
    for a, b in zip(A, A[1:]):
        p, q = rp(a), rp(b); top = F1 + 2.55 if inn((a + b) / 2) else F1; S.quad(V(p[0], top, p[1]), V(q[0], top, q[1]), V(q[0], H1, q[1]), V(p[0], H1, p[1]), WH); p, q = rp(a, RR + .3), rp(b, RR + .3); S.quad(V(p[0], top, p[1]), V(q[0], top, q[1]), V(q[0], H1, q[1]), V(p[0], H1, p[1]), NAVY if 20 < b < 130 else LBL)
    for g in gaps:
        for a in g: p, q = rp(a), rp(a, RR + .3); S.quad(V(p[0], F1, p[1]), V(q[0], F1, q[1]), V(q[0], F1 + 2.55, q[1]), V(p[0], F1 + 2.55, p[1]), LBL2)
    def rf(a): p = rp(a); return fy(Fr(p, (-math.sin(rad(a)), math.cos(rad(a))), (-math.cos(rad(a)), -math.sin(rad(a)))), F1)
    for k, a in (("inha", 175), ("inha2", 100), ("memo", 250), ("wphoto", 72), ("inha", 340)): f = rf(a); art(k, f, 0, F1 + 1.65, 2.1, .06)
    for a in (135, 212, 5): f = rf(a); f.box(D, -.95, .95, F1 + 1.0, F1 + 1.62, .02, .05, PL("#f3e39a"), skip="b"); f.box(S, -1.0, 1.0, F1 + .9, F1 + 1.0, .0, .34, WH, skip="b"); [f.box(D, -.7 + .5 * i, -.45 + .5 * i, F1 + 1.0, F1 + 1.06, .1, .28, PL(("#8d6b4a", "#c9ae83", "#5a4636")[i % 3]), skip="d") for i in range(4)]; glass(f, -1.0, 1.0, F1 + 1.0, F1 + 1.62, .34)
    f = rf(232); screen(f, 0, F1 + 1.75, .9, .52, .02)
    for i, n in enumerate(("하와이", "시애틀", "상하이", "도쿄", "베를린", "멕시코시티", "아바나", "상파울루", "타슈켄트", "사할린", "부에노스아이레스", "시드니")): a = 8 + i * 30; 
def corr10():
    f, L = seg((-2.62, -8.6), (-2.62, 5.4), (-4, 0)); fy(f, F1); sheet(S, f, L, F1, H1, LBL); f.box(D, 0, L, F1, F1 + .14, 0, .015, LBL2, skip="b"); x = 5.4 + 2.4 if f.o[1] > 0 else 8.6 - 2.4; [art("names", f, x + s * 2.15, F1 + 1.45, 4.3, .05, .86) for s in (-1, 1)]; txt(f, x, F1 + 2.15, 4.2, .3, "코리아 디아스포라의 귀향", "#1e3a4c")
    for a, b in ((-8.7, -8.1), (2.8, 5.6)): f, L = seg((-6.28, a), (-6.28, b), (-4, 0)); sheet(S, f, L, F1, H1, LBL)
    f = fy(Fr((-6.24, -8.1), (0, 1), (1, 0)), F1); glass(f, 0, 10.9, F1 + .05, F1 + 3.9, -.05); f.box(S, 0, 10.9, F1, F1 + .12, -.1, .05, WH, skip="d"); f.box(S, 0, 10.9, F1 + .95, F1 + 1.02, -.06, .04, WH, skip="d")
    for z in (-6.6, -4.2, -1.8, .6): S.box((-5.65, F1, z), (.62, .38, 1.9), PL("#5a3a26")); D.box((-5.65, F1 + .38, z), (.68, .12, 2.0), PL("#6f7e8c"))
def gal3(g3):
    arcw(S, RN, 197.4, 286.6, F1, H1, BEI)
    f, L = seg(pol(286.6, RI_), pol(286.6, RN), (4, -18)); sheet(S, f, L, F1, H1, BEI); f, L = seg(pol(197.6, RN), (-6.2, -8.72), (-9, -12)); sheet(S, f, L, F1, H1, BEI); fy(f, F1); art("ger", f, L - 2.2 if f.o[0] < -10 else 2.2, F1 + 1.75, 1.5, .06); art("wphoto", f, L / 2, F1 + 1.7, 2.8, .06); case(f, L / 2 - 1.4, L / 2 + 1.4, .25, .85, F1 + .75); f.box(S, L / 2 - 1.3, L / 2 + 1.3, F1, F1 + .75, .3, .8, BLK, skip="d")
    # 안쪽 벽: 승강기 모서리와 계단 벽
    for a, b, c in (((-2.5, -8.7), (-2.5, -11.4), BEI), ((-2.5, -11.4), (-.05, -11.4), BEI), ((-.05, -11.4), (-.05, -13.2), BEI)): f, L = seg(a, b, (-5, -15)); sheet(S, f, L, F1, H1, c)
    f = fy(mk((-1.3, -11.42), (0, -1)), F1); f.box(D, -.5, .5, F1, F1 + 2.1, .0, .03, PL("#8b5a3c"), skip="b"); f = fy(mk((-3.4, -12.6), (-1, -.35)), F1); f.box(S, -.45, .45, F1, F1 + 1.9, -.12, .12, M("#2f6b58", "plain")); txt(f, 0, F1 + 1.5, .7, .24, "제3전시실", "#ffffff", z=.13)
    # 멕시코: 에네켄 밭 디오라마(동쪽 끝)와 수레
    curved("heneq", 276.5, F1 + 1.75, 6.6, .06, RN, 8, 3.3); f, L = seg(pol(286.3, 16.4), pol(286.3, RN), (4, -18)); art("heneq", f, L / 2, F1 + 1.75, L - .1, .05, 3.3); st = ring(18.3, RN, 268.5, 286.4); cap(W, st, F1 + .22, M("#b08d5c", "stucco")); arcw(S, 18.3, 268.5, 286.4, F1, F1 + .22, PL("#7a6242"))
    for a in np.arange(269.5, 286, 2.1):
        for r in (19.2, 20.4):
            x, z = pol(a + rnd.u(-.5, .5), r + rnd.u(-.3, .3)); g = PL(("#6d9480", "#83a992", "#587f6c")[rnd.i(3)])
            for i in range(11): b = i * .571 + rnd.u(-.1, .1); L_ = rnd.u(.7, 1.05); c, s = math.cos(b), math.sin(b); w = V(-s, 0, c) * .05; p0 = V(x, F1 + .22, z); p1 = p0 + V(c * L_ * .3, L_ * .5, s * L_ * .3); D.quad(p0 - w * .7, p0 + w * .7, p1 + w, p1 - w, g); D.tri(p1 - w, p1 + w, p0 + V(c * L_ * .62, L_ * .95, s * L_ * .62), g)
    p = pol(275.6, 19.0); figure(p[0], F1 + .22, p[1], 1.2, "#e9e2cf", "#cfc4a8", pose=1); p = pol(282, 20.2); figure(p[0], F1 + .22, p[1], 2.2, "#d9c8a4", "#8d7a5c", scale=.98)
    P = [pol(a, 18.25) for a in np.linspace(268.8, 286.2, 5)]; [GL.quad(V(a[0], F1 + .1, a[1]), V(b[0], F1 + .1, b[1]), V(b[0], F1 + 2.7, b[1]), V(a[0], F1 + 2.7, a[1]), hexcol("#cfe6ea")) for a, b in zip(P, P[1:])]
    def cart(x, z, a, y):
        f = Fr((x, z), (math.cos(a), math.sin(a))); w = M("#6d4a30", "wood"); f.box(S, -1.3, 1.3, y + .62, y + .72, -.6, .6, w); [f.box(D, -1.3, 1.3, y + .72, y + 1.15, s * .6 - .03, s * .6 + .03, w) for s in (-1, 1)]; [f.box(D, -2.5, -1.3, y + .6, y + .7, s * .5 - .04, s * .5 + .04, w) for s in (-1, 1)]
        for u in (-.8, .8):
            for s in (-1, 1): c = f.p(u, y + .5, s * .72); [D.beam(c + V(f.t[0] * .5 * math.cos(q), .5 * math.sin(q), f.t[1] * .5 * math.cos(q)), c + V(f.t[0] * .5 * math.cos(q + .63), .5 * math.sin(q + .63), f.t[1] * .5 * math.cos(q + .63)), .07, .06, PL("#4a3322")) for q in np.arange(0, 6.2, .628)]; [D.beam(c, c + V(f.t[0] * .48 * math.cos(q), .48 * math.sin(q), f.t[1] * .48 * math.cos(q)), .035, .035, w) for q in np.arange(0, 6.2, .785)]
    p = pol(262, 16.4); cart(p[0], p[1], rad(262 + 90), F1); rope([pol(a, 17.5) for a in (256, 261, 266)], F1, .55, "#3a3a3a", BLK)
    # 부채꼴 칸막이와 칸마다의 판·사진 액자·긴 진열장
    secs = [("cuba", 262), ("rus", 250.5), ("chn", 239), ("jpn", 228.5), ("lat", 0)]; fins = (268.0, 256.4, 245.0, 233.6, 223.6)
    for i, a in enumerate(fins):
        p, q = np.array(pol(a, 18.2)), np.array(pol(a, RN)); f = fy(Fr(p, (q - p) / np.linalg.norm(q - p)), F1); L = float(np.linalg.norm(q - p)); f.box(S, 0, L, F1, F1 + 3.15, -.08, .08, WH); f.box(D, -.03, .0, F1 + .2, F1 + 3.05, -.085, .085, PL(("#46a6c9", "#c94a8a", "#46a6c9", "#5a8f5f", "#c98a2e")[i]))
        for s in (-1, 1):
            k = (("cuba", "mex"), ("rus", "cuba"), ("chn", "rus"), ("jpn", "chn"), ("lat", "jpn"))[i][0 if s < 0 else 1]; ff = mk(tuple((p + q) / 2 + f.n * s * .08), f.n * s); art(k, ff, 0, F1 + 1.72, 1.75, .05, frame=RST)
    for a in (262.2, 250.7, 239.3, 228.6):
        curved("frames", a, F1 + 2.05, 3.4, .05, RN, 4); f = fy(fa(a), F1); case(f, -1.75, 1.75, .15, .75, F1 + .82, .3, True, WH, 9)
    for a, r in ((250.7, 18.6), (239.3, 18.6), (228.6, 18.6)): f = fy(fa(a, r), F1); case(f, -.55, .55, -.35, .35, F1 + .8, .34, True, BLK, 3)
    # 중남미·독일 쪽 무대(나무 단)와 흰 옷
    st = ring(18.6, RN, 203.0, 219); cap(W, st, F1 + .3, WOODL); cap(W, ring(18.1, 18.6, 203.0, 219), F1 + .15, WOODL); arcw(S, 18.6, 203, 219, F1 + .15, F1 + .3, WOODL); arcw(S, 18.1, 203, 219, F1, F1 + .15, WOODL); curved("wphoto", 211, F1 + 1.75, 5.6, .05, RN, 6, 2.6)
    p = pol(208.6, 19.8); S.box((p[0], F1 + .3, p[1]), (.95, .5, .95), PL("#4a2b1e")); a = Mesh(); standing_person(a, 0, 0, 0, 0, WH, WH, skin=WH, hair=WH, skirt=True, scale=.9); keep_people(a, p[0], F1 + .8, p[1], .5, WH); [GL.quad(V(p[0] + u0, F1 + .8, p[1] + v0), V(p[0] + u1, F1 + .8, p[1] + v1), V(p[0] + u1, F1 + 2.6, p[1] + v1), V(p[0] + u0, F1 + 2.6, p[1] + v0), hexcol("#cfe6ea")) for u0, v0, u1, v1 in ((-.47, -.47, .47, -.47), (.47, -.47, .47, .47), (.47, .47, -.47, .47), (-.47, .47, -.47, -.47))]
    # 가운데 쇠틀 진열: 사할린 · 해외 입양과 인천
    for (x, z), t, k, k2 in (((-6.6, -15.2), .75, "sak", "wphoto"), ((-9.4, -12.4), .95, "adopt", "wphoto"), ((-4.6, -17.2), .5, "sak", "frames")):
        f = fy(Fr((x, z), (math.cos(t), math.sin(t))), F1); [f.box(S, u - .04, u + .04, F1, F1 + 2.75, -.04, .04, RST, skip="d") for u in (-1.35, -.1, 1.35)]; [f.box(D, -1.35, 1.35, F1 + y, F1 + y + .06, -.03, .03, RST) for y in (.55, 1.5, 2.7)]; f.box(S, -1.45, 1.45, F1, F1 + .3, -.3, .3, RST, skip="d")
        for s in (1, -1): ff = mk((x + f.n[0] * s * .04, z + f.n[1] * s * .04), f.n * s); art(k, ff, .62 * s, F1 + 1.68, 1.2, .03, 1.44); art(k2, ff, -.72 * s, F1 + 1.95, 1.15, .03)
def stair2():
    """제2전시실에서 제3전시실로 내려가는 ㄷ자 계단(북쪽 팔 안쪽 둥근 벽을 따라)"""
    ra, rb, rc = 12.15, 13.4, 14.65; a0, a1 = 253.0, 277.0; ST, ST2 = M("#3a3d40", "slab"), PL("#2a2c2e"); mid = (F1 + F2) / 2; n = 15; rs = (F2 - F1) / 2 / n
    A = np.linspace(a0, a1, n)                                                              # 바깥 줄: 2층 → 가운데 참(동쪽)
    for i in range(n - 1): y = F2 - rs * (i + 1); q = ring(rb, rc, A[i], A[i + 1], 1); cap(W, q, y, ST); p, r = pol(A[i], rb), pol(A[i], rc); S.quad(V(p[0], y, p[1]), V(r[0], y, r[1]), V(r[0], y + rs, r[1]), V(p[0], y + rs, p[1]), ST2); p, r = pol(A[i] + .25, rb), pol(A[i] + .25, rc); D.beam(V(p[0], y + .012, p[1]), V(r[0], y + .012, r[1]), .04, .012, PL("#c8b27a")) if False else None
    p, r = pol(a1, rb), pol(a1, rc); S.quad(V(p[0], mid, p[1]), V(r[0], mid, r[1]), V(r[0], mid + rs, r[1]), V(p[0], mid + rs, p[1]), ST2); cap(W, ring(ra, rc, a1, 283.6), mid, ST)
    for i in range(n - 1): y = mid - rs * (i + 1); q = ring(ra, rb, A[n - 2 - i], A[n - 1 - i], 1); cap(W, q, y, ST); p, r = pol(A[n - 1 - i], ra), pol(A[n - 1 - i], rb); S.quad(V(p[0], y, p[1]), V(r[0], y, r[1]), V(r[0], y + rs, r[1]), V(p[0], y + rs, p[1]), ST2)
    G_ = PL("#8e8b86"); arcw(S, rc, a0, 283.6, F1, F2 + .02, BEI); arcw(S, rc - .02, a0, 283.6, F1, H2, G_); arcw(S, ra - .02, 246.6, 283.6, F1, H2, G_); f, L = seg(pol(283.6, ra), pol(283.6, rc), pol(270, rb)); sheet(S, f, L, F1, H2, G_); art("crowd", f, L / 2, mid + 1.7, 1.7, .04)
    for r, y0, y1 in ((rb, F2, mid), ): 
        for i in range(n - 1): p, q = pol(A[i], r), pol(A[i + 1], r); u, v = F2 - rs * i, F2 - rs * (i + 1); S.quad(V(p[0], mid - rs * (n - 2 - i) - rs, p[1]), V(q[0], mid - rs * (n - 2 - i) - rs, q[1]), V(q[0], v + .02, q[1]), V(p[0], u + .02, p[1]), G_); D.beam(V(p[0], u + .9, p[1]), V(q[0], v + .9, q[1]), .055, .05, PL("#9a6a3c")); (i % 3 == 0) and S.cyl(p, .02, .02, u - rs, u + .9, STL, seg=6)
    cap(CE, ring(ra - .1, rc + .02, 246, 284), H2, CEI); lamps(ring(ra, rc, 250, 284), H2, 1.6, .22)
    # 1층 쪽: 계단 바깥벽은 흰 판에 검은 틀
    for a in np.arange(256, 284, 5.4): p, q = pol(a, rc + .01), pol(a, rc + .04); f = fa(a, rc + .02); f = Fr(f.o, -f.t, -f.n); f.box(D, -.03, .03, F1 + .2, F1 + 3.2, 0, .03, BLK, skip="b"); 
    for y in (.25, 1.3, 2.35, 3.15): [D.beam(V(*(lambda w: (w[0], F1 + y, w[1]))(pol(a, rc + .03))), V(*(lambda w: (w[0], F1 + y, w[1]))(pol(a + 3.4, rc + .03))), .05, .05, BLK) for a in np.arange(254, 280.4, 3.4)]
    f, L = seg(pol(253, rc), pol(253, rb), pol(248, rb)); sheet(S, f, L, F1, F2 - .1, BEI)
RI_ = E.RI + .3
# ── 2층 ─────────────────────────────────────────────────────────────────────────
PA, PB = (-.9, 12.15), (12.1, 13.45); HA, HB_ = pol(131.6, RN), (-3.7, 10.25)               # 연표 벽 · 갤릭호 뱃전
def floor2():
    y = F2 + .02; cor = A_((-.9, 10.25), (12.1, 10.25), PB, PA); wd = IN.intersection(A_((12.1, 10.25), (17.5, 10.25), (17.5, 13.3), (16.6, 15.4), (12.1, 15.4))); tip = IN.intersection(sbox(17.5, 10.25, 40, 14.4)); ship = IN.intersection(sbox(-40, 3.4, -2.5, 40)).intersection(A_((-40, 0), (0, 0), HB_, HA, (-14, 30), (-40, 30))); c5 = sbox(-6.1, -8.8, -2.6, 3.5); g2 = NARM.buffer(-.3, join_style=2).difference(ring(11, 14.65, 252.9, 290))
    g1 = IN.intersection(sbox(-40, 10.3, 40, 40)).difference(unary_union([cor, wd, tip, ship])); cap(W, cor, y, TILEG); cap(W, wd, y, WOOD); cap(W, tip, y + .15, TILEG); f, L = seg((17.5, 10.3), (17.5, 13.7), (14, 12)); sheet(S, f, L, y, y + .15, GRY); cap(W, g1, y, CARP); cap(D, ring(19.4, RN, 74, 119).intersection(g1), y + .015, WOOD); cap(W, ship, y, WOOD); cap(W, c5, y, TILEG); cap(W, g2, y, CARP)
    cap(D, ring(14.7, RN, 268, 286.6).intersection(g2), y + .02, M("#8d6648", "wood")); return cor, wd, tip, ship, c5, g2, g1
def ceil2(cor, wd, tip, ship, c5, g2, g1):
    y = H2 - .3; cap(CE, unary_union([cor, wd, tip]), y, CEI); [CE.box((x, y - .04, 11.4 + x * .03), (1.25, .03, .5), LAMP) for x in np.arange(1.2, 12, 2.6)]
    ov = A_((-2.6, 13.8), (12.6, 15.3), (9.4, 17.0), (4, 17.9), (-1.4, 17.2), (-4.6, 15.4)); cap(CE, g1.difference(ov), y, CEI); grid_ceiling(ov.intersection(g1), y, H2 + .15); lamps(ring(18.6, RN, 60, 126).intersection(g1), y, 1.6, .2)
    cap(CE, ship, y, CRED); f = None
    for i in range(7): x = -15.6 + i * 2.1; g = LineString([(x, 3.4), (x + 1.2, 20)]).intersection(ship); g.length > .5 and CE.beam(V(g.coords[0][0], y - .16, g.coords[0][1]), V(g.coords[-1][0], y - .16, g.coords[-1][1]), .22, .3, PL("#5a211b"))
    for z in (6.4, 10.4, 14.2): g = LineString([(-17, z), (-2, z - 1.0)]).intersection(ship); g.length > .5 and CE.beam(V(g.coords[0][0], y - .13, g.coords[0][1]), V(g.coords[-1][0], y - .13, g.coords[-1][1]), .22, .24, PL("#5a211b"))
    lamps(ship, y - .02, 2.3, .22); cap(CE, c5, y, PL("#e39a80")); [CE.box((-4.35, y - .32, z), (3.5, .3, .22), PL("#c9604a")) for z in np.arange(-8.0, 3, 1.9)]; [CE.box((-4.35, y - .05, z), (.3, .04, .3), LAMP) for z in np.arange(-7, 3, 1.9)]
    ov = ring(15.4, 18.8, 212, 266).intersection(g2.buffer(-.8)); cap(CE, g2.difference(ov), y, CEI); grid_ceiling(ov, y, H2 + .15); lamps(ring(18.9, RN, 200, 286).intersection(g2), y, 1.7, .2)
def corridor(cor):
    """이민사 연표 복도: 왼쪽(북) 흰 가로살과 밤색 판, 오른쪽(남) 유리 연표"""
    f, L = seg((-.9, 10.28), (12.6, 10.28), (6, 11.5)); fy(f, F2)
    def louver(x0, x1): f.box(S, x0, x1, F2, F2 + .1, -.1, .02, PL("#dcd6c9")); [f.box(D, x0, x1, y, y + .07, -.12, .02, PL("#d9d3c6")) for y in np.arange(F2 + .12, H2 - .3, .145)]; [f.box(S, x - .06, x + .06, F2, H2 - .3, -.09, -.02, PL("#bfb8aa")) for x in np.arange(x0 + .1, x1, 1.05)]
    flip = f.o[0] > 5; X = (lambda a, b: (L - (b + .9), L - (a + .9))) if flip else (lambda a, b: (a + .9, b + .9)); louver(*X(3.4, 5.6)); a, b = X(5.6, 9.8); f.box(S, a, b, F2, H2 - .3, -.12, .03, M("#8d4630", "plain")); [f.box(D, a, b, y, y + .022, .03, .036, PL("#4d2417"), skip="b") for y in np.arange(F2 + .3, H2 - .3, .3)]; louver(*X(9.8, 12.5))
    f, L = seg(PA, PB, (6, 11)); fy(f, F2); f.box(S, 0, L, F2, H2 - .3, -.3, 0, BEI, skip="d"); [f.box(D, 0, L, F2 + y, F2 + y + .02, 0, .006, PL("#a9a396"), skip="b") for y in (1.0, 2.0, 3.0)]; X = (lambda x: L - x) if f.o[0] > 5 else (lambda x: x)
    for i in range(4): c = X(3.0 + 2.55 * i); art(f"tl{i}", f, c, F2 + 1.62, 2.5, .16, 1.24); glass(f, c - 1.27, c + 1.27, F2 + .78, F2 + 2.5, .24); [f.box(D, c + u - .03, c + u + .03, F2 + y - .03, F2 + y + .03, .0, .27, STL) for u in (-1.15, 1.15) for y in (.86, 2.42)]
    txt(f, X(.95), F2 + 2.35, 1.3, .36, "이민사 연표", "#3f3c38"); txt(f, X(.95), F2 + 2.02, 1.3, .13, "Chronology of Emigration History", "#3f3c38")
    f, L = seg((-.9, 10.25), (-.9, 12.15), (3, 11)); sheet(S, f, L, F2, H2 - .3, BEI, holes=[(L / 2 - .2, L / 2 + .2, F2 + .15, F2 + 3.2)]); f.box(D, L / 2 - .26, L / 2 + .26, F2 + .1, F2 + 3.25, -.05, .0, STL); f.box(D, L / 2 - .2, L / 2 + .2, F2 + .15, F2 + 3.2, -.02, .01, PL("#5a2a1c")); [f.box(D, L / 2 - .2, L / 2 + .2, y, y + .03, .01, .03, STL) for y in np.arange(F2 + .4, F2 + 3.2, .28)]
    f = fy(mk((.1, 11.85), (.5, -1)), F2); S.box((-.45, F2, 11.72), (.12, 1.9, .5), LBL2); 
def tip():
    """이민자의 발자취: 뱃머리처럼 좁아지는 끝, 화면 넷과 유리판 글"""
    arcw(S, RN - .02, 35, 51.5, F2, H2 - .3, BEI, 6); f, L = seg((16.0, 10.3), pol(34.6, RN), (17, 13)); sheet(S, f, L, F2, H2 - .3, BEI)
    f, L = seg(pol(51.5, RN), (16.35, 13.2), (15, 11.5)); f.box(S, 0, L, F2, H2 - .3, -.25, 0, BEI); f = fy(mk((18.2, 11.9), (-1, .1)), F2 + .17)
    for x, y, w, z in ((-1.1, 1.25, .78, .2), (.1, 1.42, .92, .5), (.15, 2.15, .62, .1), (1.2, 1.62, .66, -.1)): screen(f, x, F2 + .17 + y, w, w * .6, z, F2 + .17, "#8d6f8f")
    for a, b in (((18.9, 10.9), (19.0, 12.3)), ((19.5, 11.6), (18.7, 13.2))): GL.quad(V(a[0], F2 + .2, a[1]), V(b[0], F2 + .2, b[1]), V(b[0], F2 + 2.5, b[1]), V(a[0], F2 + 2.5, a[1]), hexcol("#cfe6ea"))
    for x in (12.7, 14.0, 15.2): S.beam(V(x - .55, F2 + .9, 10.4), V(x + .55, F2 + .9, 10.4), .04, .04, STL); S.beam(V(x - .55, F2 + .2, 10.4), V(x + .55, F2 + .2, 10.4), .04, .04, STL); [D.cyl((x + u, 10.4), .014, .014, F2 + .1, F2 + .9, STL, seg=5) for u in np.linspace(-.5, .5, 7)]
def gal1():
    arcw(S, RN, 51.5, 74, F2, H2 - .3, BRN); arcw(S, RN, 74, 131.6, F2, F2 + 2.75, BRK); arcw(S, RN, 74, 131.6, F2 + 2.75, H2 - .3, lambda i: BRN)
    A = np.arange(74, 90, 2.0)                                                              # 벽돌이 드러나며 벗겨진 회벽 가장자리
    for i, a in enumerate(A): h = 2.75 - max(0, 2.2 - i * .34) + .25 * math.sin(i * 2.1); arcw(D, RN - .015, a, a + 2.0, F2 + max(.0, h), F2 + 2.78, BRN, 1)
    arcw(D, RN - .03, 51.5, 131.6, F2, F2 + .16, PL("#7a2a20")); 
    for k, a, w, h in (("sea", 56.2, 3.3, 2.2), ("walk", 64.6, 2.6, 2.2), ("gate", 71.6, 2.5, 2.2)): curved(k, a, F2 + 1.68, w, .07, RN, 4, h); 
    for a in (64.6, 71.6): f = fy(fa(a), F2); case(f, -1.0, 1.0, .1, .62, F2 + .74, .34, True, WH, 6)
    for i, a in enumerate((93.5, 97, 100.2, 104.6, 108, 111.4)): f = fa(a); art("news", f, 0, F2 + 1.62 + (.06 if i % 2 else -.05), .5, .05)
    curved("notice", 117.6, F2 + 1.72, 1.6, .06, RN, 2); f = fa(121.6); art("frames", f, 0, F2 + 1.7, 1.0, .05)
    # 이민 모집: 흰 덧문이 달린 데쉴러 집 앞
    f = fy(fa(126.6), F2); f.box(S, -1.3, 1.3, F2, F2 + 2.9, .0, .5, M("#d9dcd6", "wood"), skip="b"); f.box(S, -1.5, 1.5, F2, F2 + .16, .5, .95, M("#8d8a80", "slab"), skip="b"); art("agency", f, 0, F2 + 1.62, 1.3, .53, 2.1); [f.box(D, s * 1.18 - .22, s * 1.18 + .22, F2 + .16, F2 + 2.55, .5, .56, WH) for s in (-1, 1)]; [f.box(D, s * 1.18 - .15, s * 1.18 + .15, F2 + y, F2 + y + .95, .56, .575, PL("#d3d6d2")) for s in (-1, 1) for y in (.35, 1.45)]; f.box(S, -1.55, 1.55, F2 + 2.9, F2 + 3.1, .0, .85, M("#7a4a30", "wood"))
    # 북쪽 벽(연표 벽 뒤): 주황 + 인천항 큰 그림
    f, L = seg((PA[0], PA[1] + .3), (PB[0], PB[1] + .3), (5, 18)); fy(f, F2); f.box(D, 0, L, F2, F2 + 2.75, .0, .025, ORG, skip="b"); f.box(D, 0, L, F2 + 2.75, H2 - .3, .0, .10, WH, skip="b"); f.box(D, 0, L, F2, F2 + .14, .025, .04, BLK, skip="b"); X = (lambda x: L - x) if f.o[0] > 5 else (lambda x: x); art("open", f, X(L - 1.9), F2 + 1.55, 2.5, .06, 1.7); art("pano", f, X(L - 7.2), F2 + 1.5, 7.2, .05, 1.77)
    for x in (4.0, 5.9, 8.2): f.box(D, X(x) - .42, X(x) + .42, F2 + 1.1, F2 + 1.75, .05, .16, PL("#5a5a52"), skip="b"); 
    for x, k in ((4.0, "gate"), (5.9, "open"), (8.2, "sea")): sh, u0, v0, u1, v1, _ = ART[k]; p = f.p(X(x), F2 + 1.425, .17); SIGNS.append({"art": sh, "uv": [round(u0 + (u1 - u0) * .52, 4), round(v0 + (v1 - v0) * .08, 4), round(u0 + (u1 - u0) * .95, 4), round(v0 + (v1 - v0) * .62, 4)], "at": [round(float(p[0] + O[0]), 3), round(float(p[1] + Y0), 3), round(float(p[2] + O[1]), 3)], "yaw": round(f.face(), 4), "w": .76, "h": .57})
    f, L = seg((PB[0], PB[1] + .3), PB, (15, 14)); f.box(S, 0, L, F2, H2 - .3, -.02, .0, BEI)
    f, L = seg((-.9, 12.45), (-.9, 10.3), (-3, 12)); sheet(S, f, L, F2, H2 - .3, PL("#5f7f96")); f, L = seg((-.9, 10.32), (-3.7, 10.32), (-2, 13)); sheet(S, f, L, F2, H2 - .3, PL("#5f7f96")); txt(f, L / 2, F2 + 1.9, 1.7, .3, "제물포항 1902년", "#e9f0f4")
    # 붉은 옆면의 칸막이 셋
    for i, (x, z) in enumerate(((3.6, 16.3), (1.3, 16.5), (-1.0, 16.2))):
        t = np.array([.34 - .05 * i, .94]); t /= np.linalg.norm(t); f = fy(Fr((x, z), t), F2); L = 2.5; f.box(S, 0, L, F2, F2 + 3.0, -.12, .12, WH); f.box(D, -.03, .0, F2, F2 + 3.0, -.13, .13, RED); f.box(D, 0, L, F2 + 3.0, F2 + 3.03, -.13, .13, RED)
        for s, k in ((1, ("emperor", "pass", "agency")[i]), (-1, ("agency", "emperor", "pass")[i])): ff = mk(tuple(np.array((x, z)) + t * L / 2 + f.n * s * .12), f.n * s); fy(ff, F2); art(k, ff, 0, F2 + 1.72, 2.1, .03, 2.25); ff.box(S, -.5, .5, F2 + .72, F2 + .8, 0, .38, CASE, skip="b"); glass(ff, -.5, .5, F2 + .8, F2 + 1.12, .38); ff.box(D, -.3, .3, F2 + .8, F2 + .83, .06, .3, PL("#d8c7a2"))
    # 개항장 땅모형 탁자
    f = fy(Fr((8.2, 16.0), (.97, .24)), F2); f.box(S, -1.45, 1.45, F2, F2 + .78, -.95, .95, CASE); f.box(D, -1.38, 1.38, F2 + .78, F2 + .80, -.88, .88, PL("#4f86a4"))
    P = [f.uv(a, b) for a, b in ((-1.3, -.85), (1.3, -.85), (1.3, .2), (.7, .45), (.2, .2), (-.3, .5), (-.8, .25), (-1.3, .55))]; cap(D, Polygon(P), F2 + .83, M("#7f8a55", "stucco"))
    for _ in range(60): u, v = rnd.u(-1.2, 1.2), rnd.u(-.75, .1); q = f.uv(u, v); h = .03 + .10 * math.exp(-((u + .3) ** 2 + (v + .4) ** 2) * 5); D.box((q[0], F2 + .83, q[1]), (.07, .035 + h * .5, .06), PL(("#e9e2d0", "#b4553f", "#8d8a84", "#d9c9a8")[rnd.i(4)]), yaw=rnd.u(0, 3))
    for a, b, c, d in ((-1.45, .95, 1.45, .95), (-1.45, -.95, 1.45, -.95), (-1.45, -.95, -1.45, .95), (1.45, -.95, 1.45, .95)): GL.quad(f.p(a, F2 + .78, b), f.p(c, F2 + .78, d), f.p(c, F2 + 1.08, d), f.p(a, F2 + 1.08, b), hexcol("#cfe6ea"))
    f2 = Fr(f.uv(-.3, .95), f.t, f.n); f2.box(S, -.26, .26, F2, F2 + .95, .0, .22, CASE); f2.box(D, -.3, .3, F2 + .95, F2 + 1.0, .0, .34, DK)
def hull():
    """S.S. Gaelic 의 뱃전: 흰·잿빛 철판, 둥근 창, 열린 철문, 나무 발판"""
    f, L = seg(HA, HB_, (0, 16)); fy(f, F2); flip = f.o[0] > -6; X = (lambda x: L - x) if flip else (lambda x: x); a, b = sorted((X(3.5), X(5.7))); sheet(S, f, L, F2, H2 - .3, PL("#c9c6bd"), holes=[(a, b, F2 - .01, F2 + 2.5)]); 
    for u0, u1 in ((0, a), (b, L)): f.box(D, u0, u1, F2, F2 + 1.0, .0, .03, PL("#5a6a78"), skip="b")
    [f.box(D, u - .012, u + .012, F2 + y - .012, F2 + y + .012, .0, .03, PL("#9a978e")) for u in np.arange(.2, L, .32) for y in (1.06, 2.75, 3.5) if not (a < u < b and y < 2.5)]
    for x, y in ((1.0, 2.7), (2.5, 2.85), (1.1, 1.55), (2.6, 1.55)): 
        for r, c, z in ((.24, PL("#8d9296"), .035), (.17, PL("#5fa6c4"), .05)): q = [f.p(X(x) + r * math.cos(t), F2 + y + r * math.sin(t), z) for t in np.linspace(0, 6.283, 15)]; [D.tri(f.p(X(x), F2 + y, z), q[i], q[i + 1], c) for i in range(14)]
    txt(f, X(1.75), F2 + 2.15, 2.4, .52, "S.S. Gaelic", "#26313b", z=.04); txt(f, X(1.75), F2 + 1.82, 2.4, .16, "하와이로 떠난 첫 이민선 갤릭호", "#26313b", z=.04)
    for u in (a, b): f.box(S, u - .09, u + .09, F2, F2 + 2.55, -.2, .12, PL("#8b8f90"))
    f.box(S, a, b, F2 + 2.5, F2 + 2.68, -.2, .12, PL("#8b8f90")); f3 = Fr(f.uv(a if not flip else b, .1), np.array(f.n) * .75 + np.array(f.t) * (-.66 if not flip else .66)); f3.box(S, .0, 1.75, F2 + .1, F2 + 2.4, -.05, .05, PL("#d3d0c6")); 
    for y in np.arange(F2 + .3, F2 + 2.4, .24): f3.box(D, .0, 1.7, y, y + .014, .05, .056, PL("#a5643c"), skip="b") if int(y * 10) % 3 == 0 else None
    dk = [f.uv(a, 0), f.uv(b, 0), f.uv(b, 1.9), f.uv(a, 1.9)]; cap(D, Polygon(dk).buffer(0), F2 + .06, M("#8d7048", "wood")); q0 = [f.uv(X(.1), .05), f.uv(X(3.4), .05), f.uv(X(3.4), 1.5), f.uv(X(.1), .9)]; cap(D, Polygon(q0).buffer(0), F2 + .035, PL("#3f86b8")); rail([f.uv(a, .25), f.uv(a, 1.9)], F2, .95, False); rail([f.uv(b, .25), f.uv(b, 1.9)], F2, .95, False)
    g, Lg = seg(HA, HB_, (-10, 6)); a2, b2 = L - b, L - a; [g.box(D, u0, u1, y, y + .24, .0, .04, PLK if j % 2 else PLK2, skip="b") for j, y in enumerate(np.arange(F2, H2 - .4, .25)) for u0, u1 in (((0, a2 - .1), (b2 + .1, L)) if y < F2 + 2.6 else ((0, L),))]
def ship():
    f0, L0 = seg(pol(164.6, RN), (-6.05, 3.42), (-9, 8)); A = np.linspace(131.6, 164.6, 11)
    def planks(f, L, holes=()):
        sheet(S, f, L, F2, H2 - .3, PLK, holes)
        for j, y in enumerate(np.arange(F2 + .25, H2 - .4, .25)):
            for u0, u1 in ([(0, L)] if not holes or y > holes[0][3] else [(0, holes[0][0]), (holes[0][1], L)]): u1 - u0 > .05 and f.box(D, u0, u1, y, y + .018, 0, .01, PL("#4a2214"), skip="b")
    for a, b in zip(A, A[1:]): f, L = seg(pol(a, RN), pol(b, RN), (-9, 8)); planks(f, L)
    planks(f0, L0); f, L = seg((-6.05, 3.42), (-2.62, 3.42), (-5, 8)); planks(f, L, [(L - 3.0 if f.o[0] < -5 else .5, L - .5 if f.o[0] < -5 else 3.0, F2 - .01, F2 + 2.6)] if False else [(.35, L - .35, F2 - .01, F2 + 2.6)]); [f.box(S, u - .1, u + .1, F2, F2 + 2.6, -.35, .06, PL("#8fc4d4")) for u in (.35, L - .35)]; f.box(S, .25, L - .25, F2 + 2.5, F2 + 2.72, -.35, .06, PL("#8fc4d4"))
    f, L = seg((-2.6, 3.4), (-2.6, 10.25), (-8, 7)); planks(f, L); fy(f, F2); [art(k, f, x, F2 + y, w, .05) for k, x, y, w in (("crowd", 1.4, 1.95, 1.5), ("frames", 3.6, 2.2, 1.8), ("wphoto", 4.0, 1.4, 1.5), ("dep", 2.4, 1.05, 1.7))]
    # 현해환: 벽 진열장 속 배 모형
    f, L = f0, L0; fy(f, F2); w0 = PL("#d9b98a"); c = L / 2 + .3; f.box(D, c - 4.4, c + 4.2, F2 + .62, F2 + 2.35, .0, .10, w0, skip="b"); art("genkai", f, c - 3.0, F2 + 1.5, 2.6, .12, 1.45); art("crowd", f, c + 3.2, F2 + 1.5, 1.9, .12, 1.45); f.box(D, c - 1.5, c + 2.0, F2 + .85, F2 + 2.1, .10, .12, PL("#e9dcb8"), skip="b"); f.box(S, c - 1.55, c + 2.05, F2 + .74, F2 + .86, .0, .85, PL("#3a332c"), skip="b"); f.box(D, c - 1.55, c + 2.05, F2 + 2.08, F2 + 2.2, .1, .85, PL("#3a332c"), skip="b"); f.box(S, c - 1.4, c + 1.9, F2, F2 + .74, .0, .55, PLK2, skip="b")
    for a, b, p, q in ((c - 1.55, .85, c + 2.05, .85), (c - 1.55, .1, c - 1.55, .85), (c + 2.05, .1, c + 2.05, .85)): GL.quad(f.p(a, F2 + .86, b), f.p(p, F2 + .86, q), f.p(p, F2 + 2.08, q), f.p(a, F2 + 2.08, b), hexcol("#cfe6ea"))
    cx, y, z = c + .25, F2 + .98, .45                                                       # 증기선 모형
    H_ = [(-1.35, 0), (-1.25, .11), (-.6, .15), (.6, .15), (1.15, .10), (1.42, 0)]
    for (u0, w1), (u1, w2) in zip(H_, H_[1:]):
        for s in (-1, 1): D.quad(f.p(cx + u0, y, z + s * w1 * .55), f.p(cx + u1, y, z + s * w2 * .55), f.p(cx + u1 * 1.02, y + .2, z + s * w2), f.p(cx + u0 * 1.02, y + .2, z + s * w1), PL("#2a2624")); D.quad(f.p(cx + u0 * .99, y - .06, z + s * w1 * .4), f.p(cx + u1 * .99, y - .06, z + s * w2 * .4), f.p(cx + u1, y, z + s * w2 * .56), f.p(cx + u0, y, z + s * w1 * .56), PL("#8d2f24"))
        D.quad(f.p(cx + u0 * 1.02, y + .19, z - w1), f.p(cx + u1 * 1.02, y + .19, z - w2), f.p(cx + u1 * 1.02, y + .19, z + w2), f.p(cx + u0 * 1.02, y + .19, z + w1), PL("#b89a6a"))
    f.box(D, cx - .5, cx + .45, y + .19, y + .29, z - .09, z + .09, WH); q = f.p(cx - .02, 0, z); D.cyl((q[0], q[2]), .05, .05, y + .29, y + .56, PL("#23211f"), seg=10); [D.beam(f.p(cx + u, y + .19, z), f.p(cx + u - .02, y + .86, z), .015, .015, PL("#6a4a30")) for u in (-.85, .5, 1.0)]; [D.beam(f.p(cx + u, y + .84, z), f.p(cx + v, y + .22, z), .006, .006, PL("#4a4038")) for u, v in ((-.87, -1.3), (-.87, -.2), (.48, -.05), (.98, 1.4), (.48, 1.0))]
    # 유리 바닥 바다와 길 그림
    t = rad(18); f = fy(Fr((-9.6, 8.6), (math.cos(t), math.sin(t))), F2 + .02); [f.box(D, -1.25 + u, -.05 + u if False else u - .05, F2 + .025, F2 + .035, -1.25 + v, v - .05, PL(("#2f86b8", "#4fa6cf", "#3a93c2", "#61b4d6")[i])) for i, (u, v) in enumerate(((0, 0), (1.3, 0), (0, 1.3), (1.3, 1.3)))]; [f.box(D, a, b, F2 + .02, F2 + .05, c_, d, STL) for a, b, c_, d in ((-1.3, 1.3, -1.3, -1.25), (-1.3, 1.3, 1.25, 1.3), (-1.3, -1.25, -1.3, 1.3), (1.25, 1.3, -1.3, 1.3), (-.05, .05, -1.3, 1.3), (-1.3, 1.3, -.05, .05))]
    p = np.array(f.uv(1.5, 0)); g = fy(mk(tuple(p), (f.t[0], f.t[1])), F2); g.box(S, -.12, .12, F2, F2 + .8, -.16, -.02, PL("#59636a")); g.box(D, -.72, .72, F2 + .8, F2 + 1.72, -.2, -.02, PL("#59636a")); art("route", g, 0, F2 + 1.26, 1.3, .01, .86)
    # 떠나는 사람들: 짐과 인형, 유리 난간
    arcg = [pol(a, 18.7) for a in np.linspace(133.5, 158, 6)]; rail(arcg, F2)
    for a, r, sh_, pa, k in ((137, 20.4, "#2b2a2c", "#2b2a2c", {}), (140.5, 20.9, "#e9e4d6", "#dcd6c6", dict(skirt=True)), (143.4, 20.3, "#8d7a62", "#3a342e", {}), (146.6, 20.8, "#f0ece0", "#c9bfa8", dict(skirt=True)), (149.6, 20.4, "#3f4650", "#2b2f36", dict(scale=.72)), (152.6, 20.8, "#5a4a3c", "#33302c", {})): p = pol(a, r); figure(p[0], F2, p[1], math.atan2(-(CZ - p[1]), CX - p[0]) + rnd.u(-.3, .3), sh_, pa, **k)
    for i, (a, r, w, h, d) in enumerate(((135, 19.5, .8, .5, .5), (138.4, 19.4, .7, .42, .45), (142, 19.5, .95, .55, .55), (145, 19.3, .6, .4, .45), (148, 19.6, .85, .6, .5), (151.4, 19.4, .7, .4, .5), (155.6, 19.7, 1.0, .7, .6))): p = pol(a, r); c_ = M(("#7a5636", "#8d6a42", "#5f4630")[i % 3], "wood"); D.box((p[0], F2, p[1]), (w, h, d), c_, yaw=rad(-a) + .4 * i); [D.box((p[0], F2 + h * q, p[1]), (w + .02, .03, d + .02), PL("#3a2c20"), yaw=rad(-a) + .4 * i) for q in (.2, .75)]
    from figures import ellipsoid
    for a, r, s in ((134, 20.7, .42), (147.2, 19.9, .36), (154.6, 20.6, .5), (157.2, 20.2, .44), (157.8, 21.0, .4)): p = pol(a, r); ellipsoid(D, (p[0], F2 + s * .62, p[1]), (s, s * .72, 0), rad(a * 7), PL("#b79a6c"), n=10, k=7, under=PL("#a08558"))
    # 흰 부부상(서쪽 끝)
    p = pol(161.6, 20.2); S.box((p[0], F2, p[1]), (1.2, .7, 1.0), M("#b9b4aa", "slab"), yaw=.3); statue(p[0] - .1, F2 + .7, p[1] + .2, .4, .95); a = Mesh(); standing_person(a, 0, 0, 0, 0, WH, WH, skin=WH, hair=WH, skirt=True, scale=.9); keep_people(a, p[0] + .1, F2 + .7, p[1] - .28, .4, WH)
def corr5():
    f, L = seg((-6.12, -8.7), (-6.12, 3.42), (-4, 0)); fy(f, F2); sheet(S, f, L, F2, F2 + 3.05, DRED); glass(f, 0, L, F2 + 3.05, H2 - .3, -.05); [f.box(D, u - .03, u + .03, F2 + 3.05, H2 - .3, -.06, .0, WH) for u in np.arange(0, L, 1.1)]; f.box(D, 0, L, F2 + 3.0, F2 + 3.08, -.1, .05, DRED)
    for u, y, r in ((1.6, 1.55, .3), (3.5, 1.2, .2), (5.2, 1.75, .22), (7.4, 1.4, .3), (9.4, 1.65, .2), (10.9, 1.3, .26)):
        for rr, c, z in ((r + .05, PL("#6d1a24"), .012), (r, PL("#d6ecf2"), .02)): q = [f.p(L - u + rr * math.cos(t), F2 + y + rr * math.sin(t), z) for t in np.linspace(0, 6.283, 17)]; [D.tri(f.p(L - u, F2 + y, z), q[i], q[i + 1], c) for i in range(16)]
    f, L = seg((-2.62, -8.7), (-2.62, 3.42), (-4, 0)); fy(f, F2); sheet(S, f, L, F2, H2 - .3, SAL); f.box(D, 0, L, F2, F2 + .13, 0, .02, PL("#a9543c"), skip="b"); X = (lambda z: L - (z + 8.7)) if f.o[1] > 0 else (lambda z: z + 8.7); art("dep", f, X(-2.4), F2 + 1.95, 4.0, .02, .97)
    for g, u0, u1 in ((f, X(-1.0), X(3.0)), (seg((-6.12, -8.7), (-6.12, 3.42), (-4, 0))[0], 0, 0)):
        if u1 != u0: a, b = sorted((u0, u1)); g.box(D, a, b, F2 + .88, F2 + .93, .08, .13, STL); [g.box(D, u, u + .03, F2 + .84, F2 + .9, 0, .1, STL) for u in np.arange(a, b, 1.1)]
    [cap(D, sbox(-6.05 + 1.14 * i, z, -5.0 + 1.14 * i, z + 1.05), F2 + .035, PL(("#d9cdb2", "#b98a6a", "#cbd6cf", "#e4dcc6")[(i * 3 + j) % 4])) for i in range(3) for j, z in enumerate(np.arange(-8.2, -1.3, 1.14))]; g = Fr((-4.4, -2.0), (1, 0)); 
def g2_outer():
    arcw(S, RN, 197.4, 286.6, F2, H2 - .3, WH); curved("hawaii", 206.2, F2 + 1.7, 7.0, .05, RN, 8, 3.3); arcw(D, RN - .03, 216, 256.5, F2, F2 + 2.75, YEL); arcw(D, RN - .05, 216, 256.5, F2, F2 + .14, PL("#a9741a"))
    f, L = seg(pol(197.6, RN), (-6.12, -8.72), (-9, -12)); sheet(S, f, L, F2, H2 - .3, TEAL); f, L = seg(pol(286.6, RI_), pol(286.6, RN), (4, -18)); sheet(S, f, L, F2, H2 - .3, PL("#eee9dc"))
    for a, b, c in (((-2.62, -8.7), (-2.62, -11.4), YEL), ((-2.62, -11.4), (-.05, -11.4), YEL), ((-.05, -11.4), (-.05, -13.2), YEL)): f, L = seg(a, b, (-5, -15)); sheet(S, f, L, F2, H2 - .3, c)
def gal2():
    g2_outer(); arcw(S, 14.67, 252.6, 283.6, F2, F2 + 2.75, YEL); arcw(S, 14.67, 252.6, 283.6, F2 + 2.75, H2 - .3, WH); arcw(S, 14.67, 283.6, 286.6, F2, H2 - .3, PL("#eee9dc")); f, L = seg(pol(283.6, 14.66), pol(283.6, 12.3), pol(286, 13)); 
    f, L = seg(pol(252.8, 14.67), pol(252.8, 13.5), pol(247, 14)); f.box(S, 0, .12, F2, H2 - .3, -.1, .0, WH)
    # 농장 집: 청록 판벽, 흰 난간 툇마루, 골판 지붕
    f = fy(mk((-11.4, -8.74), (0, -1)), F2); [f.box(D, -2.6, 2.6, y, y + .27, .0, .03, TEAL if j % 2 else PL("#1b4f4e"), skip="b") for j, y in enumerate(np.arange(F2 + .36, F2 + 3.0, .28))]; f.box(S, -2.7, 2.7, F2, F2 + .36, .0, 1.7, PL("#c9594a"), skip="b"); [f.box(D, -2.7, 2.7, F2 + .1 * j, F2 + .1 * j + .015, 1.7, 1.71, PL("#8d3a30")) for j in range(1, 4)]
    for u in (-2.6, -.2, 2.6): f.box(S, u - .06, u + .06, F2 + .36, F2 + 2.9, 1.52, 1.64, WH)
    for a, b in ((-2.6, -.2), (-.2, 2.6)): f.box(S, a, b, F2 + 1.2, F2 + 1.27, 1.54, 1.62, WH); D.beam(f.p(a, F2 + .5, 1.58), f.p(b, F2 + 1.2, 1.58), .05, .06, WH); D.beam(f.p(a, F2 + 1.2, 1.58), f.p(b, F2 + .5, 1.58), .05, .06, WH)
    f.box(D, .4, 1.5, F2 + 1.1, F2 + 2.2, .03, .08, WH); f.box(D, .48, 1.42, F2 + 1.18, F2 + 2.12, .08, .09, PL("#dfe6e2")); f.box(D, .93, .97, F2 + 1.18, F2 + 2.12, .09, .1, WH); f.box(D, -1.7, -.8, F2 + .36, F2 + 2.35, .03, .07, PL("#e9e4d8")); f.box(D, .2, 1.8, F2 + .74, F2 + .8, .3, .62, PL("#6b3a26")); [f.box(D, u, u + .06, F2 + .36, F2 + .74, .34, .58, PL("#6b3a26")) for u in (.3, 1.6)]
    for i in range(28): u = -2.9 + .207 * i; D.quad(f.p(u, F2 + 3.3, .0), f.p(u + .2, F2 + 3.3, .0), f.p(u + .2, F2 + 2.85, 2.0), f.p(u, F2 + 2.85, 2.0), PL("#8f979a" if i % 2 else "#a9b0b2"))
    p = f.uv(-3.9, 1.2); [D.cyl((p[0] + .42 * i, p[1] - .5 * (i % 2)), .24, .2, F2, F2 + .42, PL(("#4a7f5f", "#6f7472", "#8d8a80")[i]), seg=12) for i in range(3)]
    # 수레와 사탕수수 다발, 진열장
    c = np.array(pol(207, 17.8)); f = fy(Fr(c, (.6, -.8)), F2); [f.box(D, -.9, .9, F2 + .5, F2 + .58, s, s + .1, M("#7a5636", "wood")) for s in np.arange(-.5, .45, .14)]; [D.beam(f.p(-1.1, F2 + .72 + .07 * (i % 3), -.4 + .1 * i), f.p(1.0, F2 + .7 + .07 * (i % 3), -.38 + .1 * i), .05, .05, PL("#4b3a3f")) for i in range(8)]
    for s in (-.62, .62): q = f.p(-.1, F2 + .45, s); [D.beam(q + V(f.t[0] * .45 * math.cos(u), .45 * math.sin(u), f.t[1] * .45 * math.cos(u)), q + V(f.t[0] * .45 * math.cos(u + .52), .45 * math.sin(u + .52), f.t[1] * .45 * math.cos(u + .52)), .06, .06, PL("#4a3322")) for u in np.arange(0, 6.2, .5236)]; [D.beam(q, q + V(f.t[0] * .43 * math.cos(u), .43 * math.sin(u), f.t[1] * .43 * math.cos(u)), .03, .03, PL("#6b4a30")) for u in np.arange(0, 6.2, .785)]
    rope([pol(200.5, 15.6), pol(204.5, 15.9), pol(209, 16.2), pol(212.4, 17.4)], F2); f = fy(fa(214.6), F2); case(f, -1.15, 1.15, .7, 1.5, F2 + .62, .55, True, BLK, 5)
    # 노란 벽: 낯선 생활 · 사진신부 · 교회의 역할
    for k, a, w in (("life", 221.4, 2.4), ("bride", 230.2, 2.7), ("town", 239.4, 2.7)): curved(k, a, F2 + 1.62, w, .08, RN, 3, 1.72)
    for a in (225.6, 235.0, 243.6): f = fy(fa(a), F2); case(f, -.6, .6, .35, .95, F2 + .82, .32, True, BLK, 3)
    f = fa(249.6); f.box(D, -.9, .9, F2 + .1, F2 + 2.6, .0, .12, YEL, skip="b"); [art("wphoto", f, 0, F2 + y, 1.5, .14) for y in (.95, 1.65, 2.3)]
    # 새로운 문화와의 융합: 유리벽 너머 흰 받침과 타자기·책
    arcw(D, RN - .06, 256.5, 268, F2, F2 + 2.9, PL("#7f97a4")); curved("fuse", 262.2, F2 + 1.75, 4.0, .10, RN, 5, 2.1); P = [pol(a, 20.0) for a in np.linspace(256.6, 267.8, 5)]
    for a, b in zip(P, P[1:]): GL.quad(V(a[0], F2 + .1, a[1]), V(b[0], F2 + .1, b[1]), V(b[0], F2 + 2.75, b[1]), V(a[0], F2 + 2.75, a[1]), hexcol("#cfe6ea")); S.beam(V(a[0], F2 + .06, a[1]), V(b[0], F2 + .06, b[1]), .1, .12, STL); D.beam(V(a[0], F2 + 2.76, a[1]), V(b[0], F2 + 2.76, b[1]), .08, .06, STL); S.cyl(a, .02, .02, F2, F2 + 2.75, STL, seg=6)
    for i, a in enumerate(np.linspace(257.6, 267, 7)): p = pol(a, 20.8 - .25 * (i % 2)); h = .55 + .2 * (i % 3); S.box((p[0], F2, p[1]), (.55, h, .5), WH, yaw=rad(-a)); D.box((p[0], F2 + h, p[1]), (.38, .16 if i % 3 == 0 else .05, .3), PL("#23211f" if i % 3 == 0 else ("#8d6b4a", "#d8c7a2")[i % 2]), yaw=rad(-a) + .2)
    # 한인학교 교실
    f, L = seg(pol(286.3, 14.7), pol(286.3, RN), pol(277, 18)); fy(f, F2); f.box(D, 0, L, F2, F2 + 1.0, .0, .05, M("#8a5836", "wood"), skip="b")
    for u in (1.3, 3.1, 5.0): f.box(D, u - .42, u + .42, F2 + 1.2, F2 + 2.35, .0, .06, M("#7a4a2c", "plain"), skip="b"); [f.box(D, u - .35 + .37 * i, u - .02 + .37 * i, F2 + 1.27 + .36 * j, F2 + 1.58 + .36 * j, .06, .065, PL(("#9fc9d6", "#7fa86a")[j == 0]), skip="b") for i in range(2) for j in range(3)]
    screen(f, 6.1, F2 + 1.75, .7, .48, .02); A = np.arange(268.3, 286, 3.0)
    for a in A: g = fa(a + 1.5); g.box(D, -.58, .58, F2, F2 + 1.0, .02, .07, M("#8a5836", "wood"), skip="b")
    g = fy(fa(277.4), F2); g.box(D, -1.5, 1.5, F2 + 1.15, F2 + 2.35, .06, .10, PL("#26352f"), skip="b"); g.box(D, -1.58, 1.58, F2 + 1.08, F2 + 1.15, .05, .16, M("#7a4a2c", "plain")); txt(g, 0, F2 + 1.85, 2.2, .34, "가 나 다 라 마 바 사", "#e9efe6", z=.12); txt(g, .0, F2 + 1.45, 1.6, .22, "하와이 한인학교", "#e9efe6", z=.12)
    p = pol(277.4, 20.1); statue(p[0], F2, p[1], math.atan2(-(CZ - p[1]), CX - p[0]), 1.02); q = pol(274.6, 19.8); S.box((q[0], F2, q[1]), (.9, .86, .6), M("#8a5836", "wood"), yaw=rad(-274.6 + 90)); D.box((q[0], F2 + .86, q[1]), (1.1, .03, .8), WH, yaw=rad(-274.6 + 90))
    for j, r in enumerate((18.6, 17.5, 16.4)):
        for i, a in enumerate((272.4, 277.4, 282.4)): p = pol(a, r); yw = rad(-a - 90); S.box((p[0], F2 + .62, p[1]), (1.3, .06, .42), M("#7a4a2c", "wood"), yaw=yw); [D.box((p[0] + s * .56 * math.cos(yw), F2, p[1] - s * .56 * math.sin(yw)), (.06, .62, .36), M("#6b3f26", "wood"), yaw=yw) for s in (-1, 1)]; q = pol(a, r - .48); [(D.box((q[0] + s * math.cos(yw), F2 + .38, q[1] - s * math.sin(yw)), (.36, .04, .34), M("#7a4a2c", "wood"), yaw=yw), D.box((q[0] + s * math.cos(yw) + (pol(a, r - .64)[0] - q[0]), F2 + .38, q[1] - s * math.sin(yw) + (pol(a, r - .64)[1] - q[1])), (.36, .5, .035), M("#7a4a2c", "wood"), yaw=yw), D.box((q[0] + s * math.cos(yw), F2, q[1] - s * math.sin(yw)), (.3, .38, .28), PL("#4d2e1c"), yaw=yw)) for s in (-.33, .33)]
    rope([pol(269.6, 15.6), pol(269.6, 17.0)], F2); f = fy(fa(269.2, 18.6), F2)
    # 독립에 대한 염원: 계단 바깥벽의 세 판
    for k, a in (("indep", 259.6), ("indep2", 265.4), ("indep3", 271.2)):
        f = fa(a, 14.68); f = Fr(f.o, -f.t, -f.n); fy(f, F2); art(k, f, 0, F2 + 1.5, 1.05, .1, 2.25)
    # 가운데 유리 섬(미국 본토 곳곳에 뿌리 내린 한인 사회)과 유리 기둥
    c = np.array((-5.4, -16.4)); t = np.array([.80, -.60]); f = fy(Fr(c, t), F2); f.box(S, -2.3, 2.3, F2, F2 + .22, -.55, .55, PL("#c9c6be"))
    for s in (-1, 1): ff = mk(tuple(c + f.n * s * .06), f.n * s); [art(k, ff, u, F2 + 1.45, 1.35, .03, 1.62 if k == "usa" else 1.1) for k, u in ((("usa", -1.3), ("wphoto", .35)) if s > 0 else (("wphoto", -.4), ("usa", 1.3)))]; ff2 = mk(tuple(c + f.n * s * .55), f.n * s); glass(ff2, -2.3, 2.3, F2 + .22, F2 + 2.6); [ff2.box(S, u - .02, u + .02, F2 + .22, F2 + 2.6, -.02, .02, STL) for u in (-2.3, -.76, .76, 2.3)]; ff2.box(D, -2.3, 2.3, F2 + 2.58, F2 + 2.64, -.03, .03, STL)
    [f.box(S, u, u + .5, F2 + .22, F2 + .8, .1, .45, WH) for u in (1.3,)]
    x, z = -9.6, -14.2; S.box((x, F2, z), (.72, .24, .72), PL("#9aa0a2")); [GL.quad(V(x + a, F2 + .24, z + b), V(x + c_, F2 + .24, z + d), V(x + c_, F2 + 2.5, z + d), V(x + a, F2 + 2.5, z + b), hexcol("#cfe6ea")) for a, b, c_, d in ((-.35, -.35, .35, -.35), (.35, -.35, .35, .35), (.35, .35, -.35, .35), (-.35, .35, -.35, -.35))]; [S.cyl((x + a, z + b), .018, .018, F2 + .24, F2 + 2.5, STL, seg=6) for a in (-.35, .35) for b in (-.35, .35)]; [D.box((x, F2 + .8 + .55 * k, z), (.68, .015, .68), PL("#dfe9ea")) for k in range(3)]; [D.cyl((x + .15 * (-1) ** k, z), .07, .05, F2 + .82 + .55 * k, F2 + 1.02 + .55 * k, PL(("#8fa9b4", "#c9a45a", "#7a5636")[k]), seg=9) for k in range(3)]
    p = pol(262, 17.4)
    for s in (-1, 1): 
        for i in range(6): a = .16 * i - .1; D.quad(*[V(p[0] + s * (.25 + .5 * math.sin(max(0, u)) * .6), F2 + .22 * k, p[1] + w) for u, k, w in ((a, i, -.22), (a, i, .22), (a + .16, i + 1, .22), (a + .16, i + 1, -.22))], BLK)
    S.box((p[0], F2, p[1]), (.9, .5, .4), BLK)
    # 사탕수수 화단 셋
    for P_ in (A_((-3.9, -3.4), (-2.65, -3.0), (-2.65, -8.7), (-4.1, -8.7), (-4.3, -6.4)), A_((-2.7, -8.8), (-4.0, -8.8), (-4.4, -10.6), (-3.6, -12.4), (-1.6, -13.2), (-.2, -13.6), (-.2, -11.5), (-2.65, -11.5)), A_((-6.1, -9.0), (-7.0, -9.0), (-7.4, -10.6), (-6.5, -11.0), (-5.9, -10.2))):
        cap(W, P_, F2 + .24, M("#6b5842", "stucco")); L_ = list(P_.exterior.coords); [S.quad(V(a[0], F2, a[1]), V(b[0], F2, b[1]), V(b[0], F2 + .3, b[1]), V(a[0], F2 + .3, a[1]), PL("#5f635f")) for a, b in zip(L_, L_[1:])]; b_ = P_.bounds; n = int(P_.area * 6.5)
        for _ in range(n * 3):
            x, z = rnd.u(b_[0], b_[2]), rnd.u(b_[1], b_[3])
            if n > 0 and P_.buffer(-.14).contains(Point(x, z)): cane(x, F2 + .24, z); n -= 1
        for q in np.arange(0, P_.exterior.length, 1.5): w = P_.buffer(-.1).exterior.interpolate(q); S.cyl((w.x, w.y), .07, .065, F2 + .2, F2 + .95, PL("#3a3230"), seg=7)
    figure(-3.3, F2 + .24, -7.6, 2.8, "#d9d3c6", "#6f8dab", pose=1)
def outside_glass():
    f = Fr((4.9, 7.44), (1, 0), (0, 1)); glass(f, 0, 10.7, F1 + .1, E.ROOF - .9); f = Fr((2.0, 7.44), (1, 0), (0, 1)); glass(f, 0, .8, F1 + .05, F1 + 2.3); glass(f, 1.8, 2.6, F1 + .05, F1 + 2.3); [f.box(S, x - .04, x + .04, F1, F1 + 2.4, -.05, .05, STL) for x in (0, .8, 1.8, 2.6)]; f.box(S, 0, 2.6, F1 + 2.3, F1 + 2.7, -.05, .05, STL)
    f = Fr((-2.44, -8.3), (0, 1), (1, 0)); glass(f, 0, .9, F2 + 1, F2 + 4)
def slabs():
    """층 사이 판의 밑·옆(계단실에서 보이는 자리)"""
    f, L = seg((-.9, 10.26), (3.4, 10.26), (1, 9)); sheet(S, f, L, H1, F2 + .02, WH)
def build():
    a = floor1(); ceil1(*a); stairs_main(); lobby(); hall14(); round_room(); corr10(); gal3(a[3]); stair2(); b = floor2(); ceil2(*b); corridor(b[0]); tip(); gal1(); hull(); ship(); corr5(); gal2(); outside_glass(); slabs()
SP = {"start": (12.4, 78.0, None), "look": (6.0, 40.0, None), "gate": (10.4, 47.2, None), "door": (7.4, 24.6, E.E0), "lobby": (7.6, 13.6, F1), "world": (7.2, 12.4, F1), "time": (5.4, 11.3, F2), "open": (5.8, 15.0, F2), "recruit": (-3.4, 16.9, F2), "gaelic": (-7.4, 11.2, F2), "ports": (-4.4, -.6, F2), "farm": (-9.0, -11.6, F2), "bride": (-9.4, -16.6, F2), "school": (*pol(268.4, 16.4), F2), "mexico": (2.6, -18.6, F1), "names": (-4.4, -1.4, F1), "inha": (-7.6, 9.4, F1), "end": (-1.4, 15.6, F1), "n-doc": (2.6, 14.7, F2), "n-ship": (-8.8, 5.5, F2), "n-farm": (-7.2, -12.6, F2), "n-school": (*pol(270.6, 19.4), F2), "n-home": (-9.9, 10.9, F1), "y-1902": (9.6, 11.9, F2), "y-1919": (*pol(259.4, 16.0), F2), "y-1921": (*pol(255.0, 16.9), F1), "y-1937": (*pol(243.6, 16.9), F1), "y-1963": (-10.6, -10.6, F1), "y-2003": (10.6, 13.0, F1),
      "c-bag": (-2.7, 18.3, F2), "c-bag-to": (-11.8, 11.4, F2), "c-letter": (*pol(230.2, 18.6), F2), "c-letter-to": (4.0, 14.4, F1), "p-front": (5.4, 37.6, None), "p-hull": (-3.9, 12.8, F2), "p-port": (-4.4, 2.2, F2), "p-round": (-6.0, 7.4, F1), "court": (7.0, -4.0, E.E0), "sculpt": (17.4, 93.0, None)}
def moved(m):
    o = Mesh(); o.p = [V(p[0] + O[0], p[1] + Y0, p[2] + O[1]) for p in m.p]; o.c = list(m.c); o.i = list(m.i); return o
def finish():
    build(); SPOTS = {k: [round(float(x + O[0]), 2), round(float((E.gh(x, z) if y is None else y) + Y0 + .05), 2), round(float(z + O[1]), 2)] for k, (x, z, y) in SP.items()}
    PARTS = [("em-glass", "em-glass", moved(GL), (0, 0, 0), 0.0, {"kind": "glass"})]; 
    extras = {"water": -60.0, "minWalkY": -3.0, "spots": SPOTS, "backdrop": "none", "ground": False, "signs": SIGNS, "camCollide": True, "camMax": 12.0, "twoDeck": [[round(float(CX + O[0]), 2), round(float(CZ + O[1]), 2), 25.0]]}
    groups = [(moved(W), "emigration-walk", "1"), (moved(S), "emigration-walkin", "1"), (moved(D), "emigration-nowalk-detail", "1"), (moved(CE), "emigration-nowalk-ceil", "0")]; bake = {n: b for _, n, b in groups}; p0 = glbkit._pack
    def tuned(mesh, name): os.environ["GLB_BAKE"] = "0" if os.environ.get("DD_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); return p0(mesh, name)
    glbkit._pack = tuned; os.environ["GLB_AO_FLOOR"] = ".7"
    try: save_tile_groups([(m, n, 60.0) for m, n, _ in groups if len(m.i)], os.path.join(OUTD, "emigration.glb"), "emigration-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"
    save_parts(PARTS, os.path.join(OUTD, "emigration-movers.glb"), "emigration movers", extras); print("tris", {n: len(m.i) // 3 for n, m in dict(W=W, S=S, D=D, CE=CE, GL=GL).items()}, "signs", len(SIGNS)); print("spots", SPOTS)
if __name__ == "__main__": finish()
