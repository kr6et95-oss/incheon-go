"""한국이민사박물관(월미도)의 겉모습과 둘레 터를 코드로 짓습니다. (AI 생성 아님, 2026-12-27)

본 것: 카카오맵 위성·거리 사진(2025-07), 박물관 누리집의 온라인 관람(3D VR)과 로비의 층별 안내도, 보도 사진. 사진은 들어 있지 않아요.
좌표(이 파일 안): 미터, x 동쪽, z 남쪽, 원점 = 지도의 박물관 점(37.470162, 126.600236). y = 0 은 정문 앞마당(계단 아래) 높이, 1층 바닥은 E0.
치수: 바깥 원통 반지름은 OSM 바닥 모양과 위성 사진(지름 약 44 m), 층 높이는 거리 사진에서 잰 어림값(원통 높이 약 10 m).
쓰는 곳: make_town.py(wolmi) 가 겉과 터를, make_walk_emigration.py 가 안쪽을 지어요.
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union
from shapely import affinity
import shapely
from glbkit import Mesh, hexcol
from townkit import V, M, Fr, PL, cap, shade, tint
LON0, LAT0 = 126.600236, 37.470162
CX, CZ, R = 4.9, -2.1, 21.9; C_ = np.array([CX, CZ]); E0 = 1.6; F1, F2 = E0, E0 + 5.0; ROOF = E0 + 10.2; T0, T1 = math.radians(34.4), math.radians(287.0); RI = 12.0
rad, deg = math.radians, math.degrees
def pol(a, r): return (CX + r * math.cos(rad(a)), CZ + r * math.sin(rad(a)))          # 각도: 0 동 · 90 남 · 180 서 · 270 북
def polys(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon" and q.area > 1e-4]
def ring(r0, r1, a0, a1, n=None):
    n = n or max(3, int(abs(a1 - a0) / 3)); A = np.linspace(a0, a1, n + 1); return Polygon([pol(a, r1) for a in A] + [pol(a, r0) for a in A[::-1]])
CIRC = Polygon([pol(a, R) for a in range(0, 360, 3)])
NARM = unary_union([CIRC.intersection(sbox(-40, -40, 0, -8.6)), ring(RI, R, 240, 287).buffer(0)]).buffer(0)      # 북쪽 팔(제2·제3전시실)
CORR = sbox(-6.3, -8.7, -2.4, 7.5)                                                                               # 두 팔을 잇는 복도
SWR = CIRC.intersection(sbox(-40, 3.3, -2.4, 40)); STAIR = sbox(-3.8, 7.4, 16.0, 10.3); SOUTH = CIRC.intersection(sbox(-3.9, 10.2, 40, 40))
FOOT = unary_union([NARM, CORR, SWR, STAIR, SOUTH]).buffer(.01).buffer(-.01); COURT = CIRC.intersection(sbox(-40, -8.6, -6.3, 3.3))      # COURT = 서쪽 빛우물(중정)
OFF = sbox(16.1, -15.0, 49.0, -3.0); PAV = Polygon([(20.2, 29.1), (29.1, 24.7), (32.0, 30.4), (23.1, 34.8)])
C = {k: M(v, m) for k, (v, m) in dict(
    drum=("#6c7278", "plain"), drum2=("#747a80", "plain"), joint=("#4d5257", "plain"), cap_=("#8b9196", "plain"), white=("#eceff0", "plain"), roof=("#e4e7e7", "stucco"), beige=("#d8d3c7", "panel"), beige2=("#cdc7ba", "stucco"),
    glass=("#5d8b93", "plain"), glassd=("#2e5560", "plain"), teal=("#2f8088", "plain"), teal2=("#27717a", "plain"), mull=("#cfd6d8", "plain"), fin=("#d9d7cf", "stucco"), rust=("#b4532f", "plain"), rust2=("#9a4527", "plain"), office=("#c6c8c6", "panel"), office2=("#d6d8d6", "stucco"),
    green=("#5f9b74", "stucco"), dark=("#3c4146", "plain"), louv=("#b9bfc0", "rib"), stone=("#8d8a84", "slab"), stone2=("#a5a29b", "stone"), wallg=("#54585a", "plain"), wallg2=("#474b4d", "plain"), step=("#b7b2a8", "plain"), step2=("#a39e94", "plain"), rail=("#c3c9cc", "plain"),
    plaza=("#bdb8ae", "slab"), fore=("#aba69b", "bpave"), asph=("#55585b", "asph"), side=("#b5b3a8", "bpave"), curb=("#c9c7bf", "stone"), lawn=("#6f8f45", "turf"), brickp=("#b0664a", "bpave"), brickq=("#a9583c", "bpave"), soil=("#7a6448", "plain"), deck=("#6a564a", "wood"), deckw=("#c4bba9", "stucco"),
    cream=("#e6dfcd", "stucco"), cream2=("#d3c6a6", "stone"), yellow=("#f0b32c", "plain"), lineW=("#eef0ee", "plain"), blue=("#3a7fc4", "plain"), red=("#b5452f", "plain"), gold=("#c99a3a", "plain"), trunk=("#6b4f37", "plain")).items()}
# ── 터(땅바닥) ──────────────────────────────────────────────────────────────────
ZP, ZR = 36.1, 96.4                                                                        # 계단 아래 끝, 월미로 보도 끝
fore = lambda z: -1.85 * float(np.clip((z - ZP) / (ZR - ZP), 0, 1)); drv = lambda z: E0 - 3.45 * float(np.clip((z - 24.0) / (ZR - 24.0), 0, 1)); lev = lambda y: (lambda x, z: y)
PLZ = Polygon([(-19.3, 22.8), (-13.5, 28.0), (-1.6, 27.7), (9.2, 27.7), (9.2, 29.5), (19, 31.0), (23.1, 34.8), (32, 30.4), (33.4, 25.4), (31.6, 18.8), (31.6, -2.5), (30, -15), (30, -23.6), (9, -23.6), (-10, 0), (-20, 10)]).buffer(0)
STEPS = sbox(-.3, 27.7, 9.2, ZP)
FORE = Polygon([(-.3, ZP), (-6, 47.1), (4.1, 54), (4.8, 60), (4.8, ZR), (26.0, ZR), (26.0, 89.2), (15.5, 88.8), (15.5, 50.2), (11.7, 47.1), (11.7, 42), (9.2, ZP)])
ASP = Polygon([(33.5, ZR), (34.7, 62.9), (36, 43.9), (37.2, 28), (35.8, 23.8), (32.6, 21.3), (31.6, 18.8), (31.6, -3), (38.3, -10), (38.3, -19.8), (49, -19.4), (54.1, -12.9), (59.8, -4.6), (63, 2.3), (64.6, 21.3), (64.6, 49), (62.3, 54), (57.3, 59.1), (50.3, 61), (44.6, 62.9), (41.4, 67.3), (40.6, 75.6), (40.6, ZR)]).buffer(0).difference(OFF.buffer(.02))
ISL = Point(42.7, 15).buffer(5.0, 12); MED = unary_union([Polygon([(51.2, 2), (54, -1.2), (57, -2.6), (60.5, -1), (61.3, 3), (54.1, 3), (54.1, 49.6), (57.5, 50), (55.5, 55.5), (52.5, 57.2), (51, 55), (51.2, 49.6)])]).buffer(-.4).buffer(.4)
SIDE = Polygon([(31.6, 18.8), (32.6, 21.3), (35.8, 23.8), (37.2, 28), (36, 43.9), (34.7, 62.9), (33.5, ZR), (31.0, ZR), (32.0, 61.6), (33.2, 43.9), (33.9, 29), (33.4, 25.4)]).buffer(0).difference(PLZ)
PATHO = Polygon([(-31.9, 30), (-5.6, 43.6), (-6.0, 47.1), (-33.5, 33.4)]); SQO = Polygon([(-44, 22.4), (-31.9, 30), (-36.3, 42), (-39, 42.7), (-44, 36.5)]); STW, STE = sbox(-6.4, 60.4, 4.8, 62.7), sbox(15.5, 60.4, 32.1, 62.7)
LAT = ring(24.6, 27.4, 205, 304, 40); CRES = Polygon([(-30.0, -14.4), (-31.6, -8), (-32.3, -.2), (-31, 8), (-26.7, 16.4), (-19.3, 22.8)] + [pol(a, R + .15) for a in np.arange(131, 208, 4)] + [(-17.0, -10.2)]).buffer(0)
SITE = Polygon([(-36, -16), (-30, -24), (-16, -32), (0, -34), (14, -33), (30, -28), (50, -23), (58, -15), (64, -6), (67, 3), (68, 22), (67.5, 50), (60, 60), (51, 64), (44.5, 70), (43.5, ZR), (-6.5, ZR), (-6.5, 49), (-34, 35.5), (-36.6, 44), (-40, 45), (-46, 38), (-46, 21.5), (-37, 20), (-37, 2)])
HARD = [("plaza", PLZ.union(CIRC), lev(E0)), ("plaza", OFF, lev(E0)), ("fore", FORE.difference(STEPS), lambda x, z: fore(z)), ("asph", ASP.difference(ISL).difference(MED), lambda x, z: drv(z) - .06), ("side", SIDE, lambda x, z: drv(z) + .06), ("brickp", PATHO, lambda x, z: -.33 - .012 * (-6 - x)), ("brickq", SQO, lev(-.75)),
        ("brickp", STW, lambda x, z: fore(z) - .0), ("brickp", STE, lambda x, z: fore(z) + (drv(z) - fore(z)) * float(np.clip((x - 15.5) / 16.6, 0, 1)))]
_c = []                                                                                    # 잔디 높이를 정하는 점: 포장 가장자리 + 뒷산 자락
for _, g, f in HARD:
    for p in polys(g):
        L = p.exterior.simplify(.2); n = max(4, int(L.length / 1.6)); _c += [(q.x, q.y, f(q.x, q.y)) for q in (L.interpolate(i / n, normalized=True) for i in range(n))]
_c += [(x, z, E0 + h) for x, z, h in ((0, -34, 2.6), (14, -33, 2.6), (30, -28, 2.2), (50, -23, 1.2), (58, -15, 1.0), (64, -6, .9), (-16, -32, 2.0), (-30, -24, 1.0), (-36, -16, .2), (-37, 2, -.7), (-37, 20, -1.6), (67, 3, .8), (68, 22, .9))] + [(x, z, fore(z) - .1) for x, z in ((-6.5, ZR), (-6.5, 80), (-6.5, 66))] + [(-6.5, 50, -.9), (-34, 35.5, -1.0), (-46, 38, -1.0), (-46, 21.5, -.9), (43.5, ZR, -1.7), (44.5, 70, -.3), (51, 64, .3), (60, 60, .5), (67.5, 50, .6)]
_c = np.array(_c); from scipy.spatial import cKDTree; _t = cKDTree(_c[:, :2])
_ph = [(shapely.prepared.prep(g), f) for _, g, f in HARD]
MOUND = [(24, 44, 8, .55), (24, 74, 9, .5), (-1.5, 70, 6, .3), (-12, 34, 7, .7), (14, 36, 5, .5), (57, -1, 3, .2)]
def lawn(x, z):
    d, i = _t.query((x, z), k=14); w = 1 / np.maximum(d, .15) ** 2.6; h = float((w * _c[i, 2]).sum() / w.sum()); e = float(np.clip(d[0] / 2.5, 0, 1))
    for a, b, r, k in MOUND: q = math.hypot(x - a, z - b) / r; h += e * k * (1 - q * q) ** 2 if q < 1 else 0
    return h + .03 * e
def gh(x, z):
    """이 터의 땅 높이"""
    if STEPS.contains(Point(x, z)): return E0 * float(np.clip((ZP - z) / (ZP - 27.7), 0, 1))
    for g, f in _ph:
        if g.contains(Point(x, z)): return f(x, z)
    if ISL.contains(Point(x, z)): return drv(z) + .35
    if MED.contains(Point(x, z)): return drv(z) + .12
    return lawn(x, z)
def tris(m, poly, hf, col, cell=3.0):
    """다각형을 칸으로 나눠 높이를 따라 깔아요"""
    b = poly.bounds
    for x in np.arange(math.floor(b[0] / cell) * cell, b[2], cell):
        for z in np.arange(math.floor(b[1] / cell) * cell, b[3], cell):
            g = poly.intersection(sbox(x, z, x + cell, z + cell))
            for p in polys(g):
                if p.area > .002: cap(m, p, 0, col if not callable(col) else col(x + cell / 2, z + cell / 2), hf=hf)
def bandwall(m, P, y0f, y1f, col, close=False):
    P = list(P) + ([P[0]] if close else [])
    for a, b in zip(P, P[1:]): m.quad(V(a[0], y0f(*a), a[1]), V(b[0], y0f(*b), b[1]), V(b[0], y1f(*b), b[1]), V(a[0], y1f(*a), a[1]), col)
def curb(m, g, hf, h=.16, w=.16, col=None, inset=False):
    """둘레에 돌 갓을 둘러요"""
    for p in polys(g):
        a = p.exterior; out = p.buffer(w, join_style=2).difference(p) if not inset else p.difference(p.buffer(-w, join_style=2))
        for q in polys(out): tris(m, q, lambda x, z: hf(x, z) + h, col or C["curb"], 4.0)
        for L in ([list((p.buffer(w, join_style=2) if not inset else p).exterior.coords)], [list((p if not inset else p.buffer(-w, join_style=2)).exterior.coords)]):
            for P in L: bandwall(m, P, lambda x, z: hf(x, z) - .1, lambda x, z: hf(x, z) + h, col or C["curb"])
def site(m, D):
    """터: 앞마당·찻길·주차장·길·잔디. 계단은 따로"""
    hard = unary_union([g for _, g, _ in HARD] + [STEPS, ISL, MED]); done = Polygon()
    order = {"asph": 0, "side": 1, "plaza": 2, "fore": 3, "brickp": 4, "brickq": 5}
    for k, g, f in sorted(HARD, key=lambda h: order[h[0]]):
        g = g.difference(STEPS)
        if k == "plaza" and g.contains(Point(CX, CZ)): g = g.difference(FOOT.buffer(-.3)).difference(COURT)
        elif k == "plaza": continue
        g = g.difference(PAV.buffer(-.2)).difference(done); tris(m, g, f, C[k], 4.0); done = done.union(g)
    tris(m, ISL, lambda x, z: drv(z) + .3 + .35 * max(0, 1 - math.hypot(x - 42.7, z - 15) / 5) , C["soil"], 2.5); curb(m, ISL, lambda x, z: drv(z), .22, .22); tris(m, MED, lambda x, z: drv(z) + .1, C["lawn"], 3.0); curb(m, MED, lambda x, z: drv(z), .12, .16)
    g = SITE.difference(hard.buffer(.01)).difference(CRES).difference(FOOT); lat = LAT.intersection(g); g = g.difference(lat); tris(m, g, lawn, C["lawn"], 3.0); tris(m, lat, lambda x, z: lawn(x, z) + .03, M("#a9a79c", "bpave"), 3.0)
    # 갓돌: 잔디와 만나는 앞마당·보도
    for g, f in ((FORE, lambda x, z: fore(z)),):
        L = LineString([(-6, 47.1), (4.1, 54), (4.8, 60), (4.8, 95.5)]); R_ = LineString([(26, 95.5), (26.0, 89.2), (15.5, 88.8), (15.5, 50.2), (11.7, 47.1), (11.7, 42)])
        for ln in (L, R_): q = ln.buffer(.11, cap_style=2, join_style=2); tris(m, q, lambda x, z: f(x, z) + .13, C["curb"], 5.0); [bandwall(m, list(p.exterior.coords), lambda x, z: f(x, z) - .15, lambda x, z: f(x, z) + .13, C["curb"]) for p in polys(q)]
    for ln in ([(33.9, 29), (33.2, 43.9), (32.0, 61.6), (31.0, 95.5)],):
        q = LineString(ln).buffer(.09, cap_style=2, join_style=2); tris(m, q, lambda x, z: drv(z) + .14, C["curb"], 5.0); [bandwall(m, list(p.exterior.coords), lambda x, z: drv(z) - .15, lambda x, z: drv(z) + .14, C["curb"]) for p in polys(q)]
    q = LineString([(33.6, 95.5), (34.8, 62.9), (36.1, 43.9), (37.3, 28), (35.9, 23.7), (32.7, 21.2), (31.7, 18.8), (31.65, 7)]).buffer(.12, cap_style=2); tris(m, q, lambda x, z: drv(z) + .08, C["curb"], 5.0); [bandwall(m, list(p.exterior.coords), lambda x, z: drv(z) - .2, lambda x, z: drv(z) + .08, C["curb"]) for p in polys(q)]
    q = LineString([(40.7, 95.5), (40.7, 75.6), (41.5, 67.4), (44.7, 63.1), (50.4, 61.2), (57.4, 59.3), (62.5, 54.2), (64.8, 49), (64.8, 21.3), (63.2, 2.2), (60, -4.8), (54.3, -13.1), (49.1, -19.6), (38.3, -20.0)]).buffer(.12, cap_style=2); tris(m, q, lambda x, z: drv(z) + .08, C["curb"], 5.0); [bandwall(m, list(p.exterior.coords), lambda x, z: drv(z) - .3, lambda x, z: drv(z) + .08, C["curb"]) for p in polys(q)]
    # 찻길 그림: 주차 칸·건널목·붉은 띠·노란 유도선
    ay = lambda x, z: drv(z) - .06 + .02
    def ln(a, b, w, col, f=ay): tris(D, LineString([a, b]).buffer(w / 2, cap_style=2), f, col, 6.0)
    for i in range(13): z = 24.0 + i * 2.55; ln((46.6, z), (51.0, z), .12, C["lineW"])
    tris(D, sbox(46.6, 24.0, 51.0, 24.0 + 5 * 2.55), lambda x, z: ay(x, z) - .006, C["blue"], 4.0)
    for i in range(5): z = 24.0 + (i + .5) * 2.55; tris(D, Point(49.0, z).buffer(.62, 6).difference(Point(49.0, z).buffer(.45, 6)), ay, C["lineW"], 6.0); tris(D, Point(48.2, z).buffer(.16, 4), ay, C["lineW"], 6.0)
    for i in range(20): z = 3.2 + i * 2.45; ln((54.3, z), (60.2, z), .12, C["lineW"])
    for i in range(7): x = 38.6 + i * 1.12; tris(D, sbox(x, 26.8, x + .6, 28.9), ay, C["lineW"], 6.0)
    ln((31.7, 5.9), (43.3, 5.9), 1.3, C["red"]); ln((42.6, 5.9), (42.6, 3.2), 1.4, C["red"]); ln((42.0, 2.9), (47.2, 2.9), .9, C["red"])
    for i in range(2):
        x0 = 39.9 + i * 3.6; tris(D, sbox(x0, -2.7, x0 + 3.4, 2.4), ay, C["blue"], 4.0); tris(D, Point(x0 + 1.9, -.2).buffer(.8, 6).difference(Point(x0 + 1.9, -.2).buffer(.58, 6)), lambda x, z: ay(x, z) + .008, C["lineW"], 6.0)
    ye = lambda x, z: E0 + .02
    for a, b in (((29.3, 17.6), (22.6, 17.8)), ((22.6, 17.8), (17.0, 21.8)), ((17.0, 21.8), (8.3, 23.2)), ((8.3, 23.2), (7.6, 20.6)), ((29.3, 17.6), (32.6, 24.2)), ((6.5, 23.2), (6.5, 27.4)), ((6.5, 23.2), (8.3, 23.2))): ln(a, b, .32, C["yellow"], ye)
    ln((34.9, 27.5), (34.4, 44), .3, C["yellow"], lambda x, z: drv(z) + .08); ln((34.4, 44), (33.2, 62), .3, C["yellow"], lambda x, z: drv(z) + .08); ln((33.2, 62), (32.2, 95.5), .3, C["yellow"], lambda x, z: drv(z) + .08)
def steps(m, D):
    """정문 앞 넓은 돌계단(화강석 11단)과 양옆 벽, 난간 두 줄, 이름이 새겨진 짙은 담"""
    n = 11; tr = (ZP - 27.7) / n; rs = E0 / n
    for k in range(n):
        z1 = ZP - k * tr; z0 = z1 - tr; y = rs * (k + 1); m.quad(V(-.3, y, z1), V(9.2, y, z1), V(9.2, y, z0), V(-.3, y, z0), C["step"]); m.quad(V(-.3, y - rs, z1), V(9.2, y - rs, z1), V(9.2, y, z1), V(-.3, y, z1), C["step2"])
    # 왼쪽 옆벽: 위에서 아래로 비스듬히
    f = Fr((-.3, 27.0), (0, 1), (-1, 0)); L = ZP - 27.0 + 1.2
    for z_ in (0, .55): m.quad(f.p(0, -.3, z_), f.p(L, -.3, z_), f.p(L, .55, z_), f.p(0, E0 + .95, z_), C["wallg"])
    m.quad(f.p(0, E0 + .95, 0), f.p(L, .55, 0), f.p(L, .55, .55), f.p(0, E0 + .95, .55), C["stone2"]); m.quad(f.p(L, -.3, 0), f.p(L, -.3, .55), f.p(L, .55, .55), f.p(L, .55, 0), C["wallg"]); m.quad(f.p(0, 0, 0), f.p(0, 0, .55), f.p(0, E0 + .95, .55), f.p(0, E0 + .95, 0), C["wallg"])
    # 오른쪽 짙은 담(가로 홈): 계단 옆을 따라 앞으로 나와 이름을 단 면까지
    f = Fr((9.2, 27.9), (0, 1), (-1, 0)); L = 12.8; top = E0 + .95
    for j in range(8): f.box(m, 0, L, -.35 + j * .38, -.35 + (j + 1) * .38 - .035, -.75, 0, C["wallg"] if j % 2 else C["wallg2"], skip="d")
    f.box(m, 0, L, -.35, top - .3, -.7, -.03, C["joint"]); f.box(m, -.03, L + .03, top - .32, top - .18, -.8, .05, C["stone2"])
    f = Fr((9.2, 40.7), (1, 0), (0, 1)); f.box(m, -.02, 12.4, -.8, top - .32, -.75, 0, C["wallg"], skip="d"); f.box(m, -.05, 12.45, top - .32, top - .18, -.8, .05, C["stone2"])
    for i in range(1, 7): f.box(m, i * 1.75, i * 1.75 + .025, -.6, top - .32, 0, .012, C["joint"], skip="b")
    [f.box(m, 0, 12.38, y, y + .025, 0, .012, C["joint"], skip="b") for y in (.35, 1.25)]
    # 가운데 난간 두 줄
    for x in (3.1, 4.2):
        P = [(ZP - .1, .16), (27.8, E0 + .02), (26.4, E0 + .02)]
        for h, w in ((.92, .055), (.55, .035)):
            for (z0, y0), (z1, y1) in zip(P, P[1:]): D.beam(V(x, y0 + h, z0), V(x, y1 + h, z1), w, w, C["rail"])
        for z in np.linspace(ZP - .1, 26.4, 7): y = E0 * float(np.clip((ZP - z) / (ZP - 27.7), 0, 1)) + .02; D.cyl((x, z), .026, .026, y, y + .92, C["rail"], seg=6)
def drumwall(m, a0, a1, y0, y1, holes=(), step=.6, seg=2.5):
    """짙은 회색 가로 판을 두른 원통 벽. holes = [(각0, 각1, y0, y1)]"""
    A = sorted({a0, a1, *np.arange(a0, a1, seg), *[v for h in holes for v in h[:2]]}); ys = sorted({y0, y1, *np.arange(y0, y1, step), *[v for h in holes for v in h[2:]]})
    A = [a for i, a in enumerate(A) if i == 0 or a - A[i - 1] > .02]
    for i, (a, b) in enumerate(zip(A, A[1:])):
        p, q = pol(a, R), pol(b, R); p2, q2 = pol(a, R + .012), pol(b, R + .012)
        for j, (c, d) in enumerate(zip(ys, ys[1:])):
            if d - c < .01 or any(h[0] - .01 <= a and b <= h[1] + .01 and h[2] - .01 <= c and d <= h[3] + .01 for h in holes): continue
            m.quad(V(p[0], c, p[1]), V(q[0], c, q[1]), V(q[0], d, q[1]), V(p[0], d, p[1]), C["drum"] if (i * 3 + j) % 5 else C["drum2"])
            if abs((c - y0) / step - round((c - y0) / step)) < .02 and c > y0 + .1: m.quad(V(p2[0], c - .02, p2[1]), V(q2[0], c - .02, q2[1]), V(q2[0], c + .02, q2[1]), V(p2[0], c + .02, p2[1]), C["joint"])
def shell(m, D, SH):
    """원통(ㄷ자로 열린) 전시동의 벽·지붕. SH = 다른 장면에서만 보이는 닫힌 유리(걸어보기에서는 비치는 유리로 바꿔 끼워요)"""
    y0, y1 = E0 - .5, ROOF; DOOR = (75.5, 91.0, E0, E0 + 3.0)
    drumwall(m, 34.4, 165.4, y0, y1, [DOOR]); drumwall(m, 197.2, 287.0, y0, y1)
    drumwall(m, 165.4, 197.2, y0, E0 + 1.15); m_ = ring(R - .35, R, 165.4, 197.2); cap(m, m_, E0 + 1.15, C["stone2"])
    for r in (R, R - 1.35):                                                             # 빛우물 위를 지나는 고리 보
        A = np.linspace(165.4, 197.2, 13)
        for a, b in zip(A, A[1:]): p, q = pol(a, r), pol(b, r); m.quad(V(p[0], y1 - 1.2, p[1]), V(q[0], y1 - 1.2, q[1]), V(q[0], y1, q[1]), V(p[0], y1, p[1]), C["drum"] if r == R else C["beige2"])
    for y in (y1 - 1.2, y1 + .02): cap(m, ring(R - 1.35, R, 165.4, 197.2), y, C["roof"] if y > y1 else C["beige2"])
    # 안마당·빛우물 쪽 벽(베이지 판)과 유리
    def wall(P, col, y0_=E0 - .3, y1_=ROOF, holes=()):
        for a, b in zip(P, P[1:]):
            L = math.dist(a, b); f = Fr(a, ((b[0] - a[0]) / L, (b[1] - a[1]) / L)); hs = [h for h in holes if h[0] == P.index(a)]; xs = sorted({0, L, *[v for h in hs for v in h[1:3]]}); ys = sorted({y0_, y1_, *[v for h in hs for v in h[3:5]]})
            for u, v in zip(xs, xs[1:]):
                for c, d in zip(ys, ys[1:]):
                    if not any(h[1] - .01 <= u and v <= h[2] + .01 and h[3] - .01 <= c and d <= h[4] + .01 for h in hs): f.quad(m, [(u, c, 0), (v, c, 0), (v, d, 0), (u, d, 0)], col)
    wall([pol(a, RI) for a in np.linspace(287, 246.5, 12)], C["beige"]); e0, e1 = pol(287, RI), pol(287, R); wall([e1, e0], C["beige"]); k0 = pol(246.5, RI)
    wall([k0, (0, k0[1]), (0, -8.6), (-2.4, -8.6)], C["beige"]); wall([(-2.4, -8.6), (-2.4, 7.4)], C["beige"], holes=[(0, .3, 1.2, F2 + 1.0, F2 + 4.0)] )
    wall([(-6.3, -8.6), (-6.3, 3.3)], C["beige"], holes=[(0, .5, 11.4, F1 + .05, F1 + 3.9)]); wall([(-6.3, -8.6), (pol(197.2, R)[0], -8.6)], C["beige2"], y0_=-4.2); wall([(-6.3, 3.3), (pol(165.4, R)[0], 3.3)], C["beige2"], y0_=-4.2); wall([(-6.3, -8.6), (-6.3, 3.3)], C["beige2"], y0_=-4.2, y1_=E0); cap(m, COURT.buffer(-.02), -4.2, M("#8f8d86", "slab"))
    A = np.linspace(165.4, 197.2, 9); [m.quad(V(p[0], -4.2, p[1]), V(q[0], -4.2, q[1]), V(q[0], E0 + 1.15, q[1]), V(p[0], E0 + 1.15, p[1]), C["beige2"]) for p, q in ((pol(a, R - .35), pol(b, R - .35)) for a, b in zip(A, A[1:]))]
    # 계단실(북쪽 유리 띠)
    wall([(-2.4, 7.4), (2.0, 7.4)], C["beige"]); wall([(4.6, 7.4), (4.9, 7.4)], C["beige"]); wall([(2.0, 7.4), (4.6, 7.4)], C["beige"], y0_=E0 + 2.7); wall([(15.6, 7.4), (16.0, 7.4), (16.0, 10.3), pol(34.4, R)], C["beige"]); wall([(4.9, 7.4), (15.6, 7.4)], C["beige"], y0_=ROOF - .9); wall([(4.9, 7.4), (15.6, 7.4)], C["beige"], y1_=E0 + .1)
    # 닫힌 유리(다른 장면용): 계단실·복도·정문·뒷문
    def pane(f, L, y0_, y1_, nx, ny, z=-.06):
        f.quad(SH, [(0, y0_, z), (L, y0_, z), (L, y1_, z), (0, y1_, z)], C["glass"])
    pane(Fr((4.9, 7.4), (1, 0)), 10.7, E0 + .1, ROOF - .9, 0, 0); pane(Fr((-6.3, -8.1), (0, 1)), 10.9, F1 + .05, F1 + 3.9, 0, 0); pane(Fr((-2.4, -8.3), (0, 1)), .9, F2 + 1, F2 + 4, 0, 0); pane(Fr((2.0, 7.4), (1, 0)), 2.6, E0, E0 + 2.7, 0, 0)
    A = np.linspace(*DOOR[:2], 7); [SH.quad(V(p[0], E0, p[1]), V(q[0], E0, q[1]), V(q[0], E0 + 3.0, q[1]), V(p[0], E0 + 3.0, p[1]), C["glassd"]) for p, q in ((pol(a, R - .25), pol(b, R - .25)) for a, b in zip(A, A[1:]))]
    f = Fr((4.9, 7.4), (1, 0), (0, -1))                                                    # 계단실 유리의 흰 틀
    for i in range(9): x = 10.7 * i / 8; f.box(m, x - .045, x + .045, E0 + .1, ROOF - .9, -.08, .10, C["mull"], skip="btd")
    for j in range(6): y = E0 + .1 + (ROOF - .9 - E0 - .1) * j / 5; f.box(m, 0, 10.7, y - .04, y + .04, -.08, .08, C["mull"], skip="bd")
    f = Fr((-6.3, -8.1), (0, 1), (-1, 0))                                                  # 1층 푸른 복도의 유리(빛우물 쪽)
    for i in range(8): x = 10.9 * i / 7; f.box(m, x - .05, x + .05, F1 + .05, F1 + 3.9, -.10, .08, C["mull"], skip="btd")
    for j in range(6): y = F1 + .05 + 3.85 * j / 5; f.box(m, 0, 10.9, y - .035, y + .035, -.10, .07, C["mull"], skip="bd")
    # 지붕: 흰 방수, 난간벽, 초록 승강기탑, 가로살 설비 가림
    top = FOOT.difference(sbox(4.4, 7.9, 7.0, 9.9)); cap(m, top, ROOF - .35, C["roof"])
    for p in polys(FOOT):
        P = list(p.exterior.simplify(.02).coords); Q = list(p.buffer(-.35, join_style=2).exterior.simplify(.02).coords); cap(m, p.difference(p.buffer(-.35, join_style=2)), ROOF, C["cap_"]); bandwall(m, Q, lambda x, z: ROOF - .36, lambda x, z: ROOF, C["roof"])
    m.box((-1.0, ROOF - .4, -10.4), (2.2, 2.3, 3.6), C["beige2"], top=C["green"]); m.box((.2, ROOF - .4, 8.9), (4.6, 1.3, 2.4), C["beige2"], top=C["green"]); m.box((5.7, ROOF - .5, 8.9), (3.4, .7, 2.2), C["mull"], top=C["green"])
    f = Fr((8.0, 10.25), (1, 0), (0, 1)); f.box(m, .1, 7.3, ROOF - .3, ROOF + 2.2, -2.6, -.1, C["louv"], skip="d"); [f.box(m, 0, 7.4, ROOF - .25 + j * .24, ROOF - .15 + j * .24, -2.7, 0, M("#d3d8d8", "plain"), skip="d") for j in range(11)]
    for x, z in ((-6.5, -13.4), (-8.4, -12.6)): m.box((x, ROOF - .35, z), (1.7, 1.2, 1.3), M("#a9b0b2", "plain"), top=M("#8b9294", "plain"))
    for a in (62, 71, 80, 89): p = pol(a, R - 4.4); m.box((p[0], ROOF - .35, p[1]), (.5, .3, .5), C["cap_"])
    # 흰 돌 날개, 벽등, 주황 철판 기둥
    for a in (42, 55, 67, 79, 91, 103, 118, 131, 144, 157, 206, 221, 236, 251, 266, 280):
        p, q = np.array(pol(a, R)), np.array(pol(a, R + 1)); n = q - p; t = np.array([-n[1], n[0]]); y_, Y_ = E0 + 4.6, E0 + 8.0
        P = [(-.14, .02), (.14, .02), (.14, .34), (-.14, .34)]; T = [(-.17, .02), (.17, .02), (.17, .86), (-.17, .86)]; lo = [V(*(lambda w: (w[0], y_, w[1]))(p + t * u + n * v)) for u, v in P]; hi = [V(*(lambda w: (w[0], Y_, w[1]))(p + t * u + n * v)) for u, v in T]
        for i in range(4): m.quad(lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i], C["fin"])
        m.quad(*hi, C["fin"]); m.quad(*lo, C["fin"])
    for a in (48, 61, 124, 138, 151): p = pol(a, R + .12); D.box((p[0], E0 + 4.0, p[1]), (.26, .24, .26), C["white"])
    a = 111.0; f = Fr(pol(a, R - .03), (-math.sin(rad(a)), math.cos(rad(a))), (math.cos(rad(a)), math.sin(rad(a)))); h0, h1 = E0 - .1, ROOF + 1.5
    for j in range(9):
        c, d = h0 + (h1 - h0) * j / 9, h0 + (h1 - h0) * (j + 1) / 9; f.box(m, -.95, .95, c, d - .03, 0, 1.2, C["rust"] if j % 2 else C["rust2"], skip="d")
    f.box(m, -.9, .9, h0, h1 - .1, .05, 1.15, M("#7a3620", "plain"))
    # 정문: 안쪽 두 겹 문의 바깥 틀, 문 위 간판 띠, 굽은 흰 차양과 원기둥
    A = np.linspace(DOOR[0], DOOR[1], 7)
    for i, a in enumerate(A): p = pol(a, R - .22); m.box((p[0], E0, p[1]), (.12 if i in (0, 6) else .07, 3.0, .14), C["mull"], yaw=-rad(a) + math.pi / 2)
    for y in (2.35, 2.95): [m.beam(V(*(lambda w: (w[0], E0 + y, w[1]))(pol(a, R - .22))), V(*(lambda w: (w[0], E0 + y, w[1]))(pol(b, R - .22))), .09, .08, C["mull"]) for a, b in zip(A, A[1:])]
    for a in DOOR[:2]: p, q = pol(a, R), pol(a, R - .4); m.quad(V(p[0], E0, p[1]), V(q[0], E0, q[1]), V(q[0], E0 + 3.0, q[1]), V(p[0], E0 + 3.0, p[1]), C["drum"])
    B = np.linspace(DOOR[0] - 1, DOOR[1] + 1, 8)
    for a, b in zip(B, B[1:]):
        p, q, p2, q2 = pol(a, R + .9), pol(b, R + .9), pol(a, R - .05), pol(b, R - .05); ya, yb = E0 + 3.0, E0 + 3.42
        m.quad(V(p[0], ya, p[1]), V(q[0], ya, q[1]), V(q[0], yb, q[1]), V(p[0], yb, p[1]), C["white"]); m.quad(V(p[0], yb, p[1]), V(q[0], yb, q[1]), V(q2[0], yb, q2[1]), V(p2[0], yb, p2[1]), C["white"]); m.quad(V(p[0], ya, p[1]), V(q[0], ya, q[1]), V(q2[0], ya, q2[1]), V(p2[0], ya, p2[1]), C["louv"])
    for a in (B[0], B[-1]): p, q = pol(a, R + .9), pol(a, R - .05); m.quad(V(p[0], E0 + 3.0, p[1]), V(q[0], E0 + 3.0, q[1]), V(q[0], E0 + 3.42, q[1]), V(p[0], E0 + 3.42, p[1]), C["white"])
    B = np.linspace(49, 109.5, 25); yc = E0 + 4.15                                         # 차양: 앞 끝이 위로 살짝 들린 활 모양
    def cr(a): return R + 1.4 + 2.5 * math.sin(math.pi * (a - 49) / 60.5) ** .6 if 49 < a < 109.5 else R + 1.4
    for a, b in zip(B, B[1:]):
        p, q, p2, q2 = pol(a, cr(a)), pol(b, cr(b)), pol(a, R), pol(b, R)
        for y, k in ((yc, "louv"), (yc + .42, "white")): m.quad(V(p2[0], y - .15, p2[1]), V(q2[0], y - .15, q2[1]), V(q[0], y, q[1]), V(p[0], y, p[1]), C[k])
        m.quad(V(p[0], yc, p[1]), V(q[0], yc, q[1]), V(q[0], yc + .42, q[1]), V(p[0], yc + .42, p[1]), C["white"])
    for a in (B[0], B[-1]): p, q = pol(a, cr(a)), pol(a, R); m.quad(V(p[0], yc, p[1]), V(q[0], yc - .15, q[1]), V(q[0], yc + .27, q[1]), V(p[0], yc + .42, p[1]), C["white"])
    for a in (53, 68, 97): p = pol(a, cr(a) - .55); m.cyl(p, .2, .2, E0 - .05, yc, C["white"], seg=14)
    for a in np.arange(54, 108, 6): p = pol(a, R + 1.6); D.cyl(p, .13, .13, yc - .12, yc - .06, M("#fff6d8", "plain"), seg=8)
def office(m, D):
    """교육·사무동: 청록 유리 두 층(아래층은 흰 기둥 뒤로 물러남) + 동쪽 회색 판 덩어리"""
    x0, x1, xm, z0, z1 = 16.1, 49.0, 33.6, -15.0, -3.0; H1, H2 = E0 + 7.9, E0 + 10.4; yb = E0 + 4.45
    def bx(a, b, c, d, y0, y1, col, top=None): m.box(((a + b) / 2, y0, (c + d) / 2), (b - a, y1 - y0, d - c), col, top=top)
    bx(x0, xm, z0, z1 - 1.5, E0 - .4, yb, C["office2"]); bx(x0, xm, z0, z1, yb - .1, H1, C["office2"], C["roof"]); bx(xm, x1, z0, z1, E0 - .4, H2, C["office"], C["roof"])
    def glazed(a, b, y0, y1, z, nx, ny, col, out=1, X=None):
        f = Fr((a, z), (1, 0), (0, out)) if X is None else Fr((X, a), (0, 1), (out, 0)); L = b - a; f.quad(m, [(0, y0, .02), (L, y0, .02), (L, y1, .02), (0, y1, .02)], col)
        for i in range(nx + 1): x = L * i / nx; f.box(m, max(0, x - .035), min(L, x + .035), y0, y1, .02, .09, C["mull"], skip="btd")
        for j in range(ny + 1): y = y0 + (y1 - y0) * j / ny; f.box(m, 0, L, max(y0, y - .03), min(y1, y + .03), .02, .08, C["mull"], skip="bd")
        rs = np.random.default_rng(int(abs(a * 7 + y0 * 3)))
        for _ in range(int(nx * ny * .22)): i, j = rs.integers(0, nx), rs.integers(0, ny); f.quad(m, [(L * i / nx, y0 + (y1 - y0) * j / ny, .03), (L * (i + 1) / nx, y0 + (y1 - y0) * j / ny, .03), (L * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny, .03), (L * i / nx, y0 + (y1 - y0) * (j + 1) / ny, .03)], C["teal2"])
    glazed(x0 + .15, xm - .15, yb + .5, H1 - .75, z1, 14, 4, C["teal"]); glazed(x0 + .3, xm - .3, E0 + .1, yb - .15, z1 - 1.5, 12, 4, C["teal2"])
    f = Fr((x0, z1), (1, 0), (0, 1)); f.box(m, -.1, xm - x0, yb - .15, yb + .5, -.4, .2, C["white"]); f.box(m, -.1, xm - x0, H1 - .75, H1 + .15, -.4, .25, C["white"]); f.box(m, -.12, .25, yb, H1, -.4, .22, C["white"])
    for x in (x0 + .4, x0 + 4.5, x0 + 8.8, x0 + 13.0, xm - .35): m.box((x, E0 - .1, z1 - .35), (.42, yb - E0, .42), C["white"])
    f.box(m, 0, xm - x0, H1 + .15, H1 + 1.0, -.1, -.04, C["mull"], skip="d") if False else None
    for i in range(12): x = x0 + .5 + i * 1.5; D.cyl((x, z1 - .1), .022, .022, H1 + .1, H1 + .85, C["rail"], seg=5)
    D.beam(V(x0 + .4, H1 + .85, z1 - .1), V(xm - .4, H1 + .85, z1 - .1), .04, .04, C["rail"])
    # 동쪽 덩어리: 판 이음매, 걸개 자리, 창
    f = Fr((xm, z1), (1, 0), (0, 1)); [f.box(m, 0, x1 - xm, y, y + .03, 0, .012, C["louv"], skip="b") for y in np.arange(E0 + 1.2, H2, 1.2)]; f.box(m, -.02, x1 - xm + .02, H2 - .28, H2 + .06, -.3, .06, C["office2"])
    glazed(xm + 9.6, xm + 14.6, E0 + 4.6, E0 + 6.4, z1, 4, 1, C["teal"]); glazed(xm + 9.6, xm + 14.6, E0 + 7.4, E0 + 9.4, z1, 4, 1, C["teal"]); glazed(xm + 9.6, xm + 14.6, E0 + 1.0, E0 + 3.0, z1, 4, 1, C["teal"])
    f = Fr((xm + 1.2, z1), (1, 0), (0, 1)); f.box(m, 0, 6.2, E0 + 4.7, E0 + 9.8, .02, .07, M("#e4c26a", "plain"), skip="b")
    for y0 in (E0 + 1.0, E0 + 4.6, E0 + 7.8): glazed(z0 + 1.5, z1 - 1.5, y0, y0 + 1.7, 0, 6, 1, C["teal"], X=x1)
    f = Fr((x1, z0), (-1, 0), (0, -1)); [f.box(m, 1.5, x1 - x0 - 1.5, y, y + 1.4, .0, .03, C["teal2"], skip="b") for y in (E0 + 1.2, E0 + 5.4)]; f.box(m, 1.5, x1 - xm - 1, E0 + 8.0, E0 + 9.4, .0, .03, C["teal2"], skip="b")
    m.box((44.4, H2, -10.8), (8.0, .12, 6.6), C["green"]); m.box((39.5, H2, -12.2), (2.6, 1.5, 2.6), C["office2"], top=C["dark"]); m.box((31.0, H1, -12.6), (3.0, 1.3, 1.8), M("#a9b0b2", "plain")); m.box((26.5, H1, -12.8), (1.7, 1.2, 1.5), M("#a9b0b2", "plain"))
    # 현관 차양(네 기둥)과 유리문
    f = Fr((33.6, -3.0), (1, 0), (0, 1)); f.box(m, .1, 5.4, E0 + 3.15, E0 + 3.55, .02, 7.6, C["white"]); [m.box((33.6 + x, E0 - .15, -3 + z), (.36, 3.4, .36), C["white"]) for x in (.5, 5.0) for z in (3.4, 7.2)]
    f.box(m, 1.0, 4.6, E0, E0 + 2.7, .0, .05, C["teal2"], skip="b"); [f.box(m, x - .05, x + .05, E0, E0 + 2.7, .05, .11, C["mull"], skip="b") for x in (1.0, 2.2, 2.8, 3.4, 4.6)]; f.box(m, 1.0, 4.6, E0 + 2.2, E0 + 2.3, .05, .11, C["mull"], skip="b"); cap(m, sbox(33.6, -3, 39.0, 4.6), E0 + .005, M("#c9b7a0", "slab"))
    # 옥상 깃대 셋
    for x in (25.4, 27.4, 29.4):
        m.cyl((x, -4.2), .05, .04, H1, H1 + 5.6, C["white"], seg=6)
    # 2층 이음다리(흰 난간·흰 기둥)
    cap(m, sbox(13.4, -8.4, 16.1, 7.4), yb + .02, C["stone2"]); bx(13.4, 16.1, -8.4, 7.4, yb - .35, yb, C["white"])
    for z in (-7.8, -3.2, 1.4, 6.6): [m.box((x, E0 - .1, z), (.34, yb - E0 - .2, .34), C["white"]) for x in (13.75, 15.75)]
    for x in (13.5, 16.0):
        P = [(x, z) for z in np.arange(-8.2, 7.4, 1.3)]; [D.cyl(p, .022, .022, yb, yb + 1.05, C["rail"], seg=5) for p in P]; [D.beam(V(x, yb + h, -8.2), V(x, yb + h, 7.2), .045, .045, C["rail"]) for h in (.35, .7, 1.05)]
def pavilion(m, D):
    """매표소처럼 생긴 작은 집: 크림색 벽, 아치창, 굵은 처마 돌림띠 + 옆 난간 비탈길"""
    P = list(PAV.exterior.coords)[:-1]; y0, y1 = -.2, E0 + 3.1; cen = np.array(PAV.centroid.coords[0])
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b); t = np.array(b) - np.array(a); t /= L; n = np.array([-t[1], t[0]]); n = n if n @ (np.array(a) + t * L / 2 - cen) > 0 else -n; f = Fr(a, t, n); f.quad(m, [(0, y0, 0), (L, y0, 0), (L, y1, 0), (0, y1, 0)], C["cream"])
        f.box(m, -.3, L + .3, y1, y1 + .3, -.2, .3, C["cream2"]); f.box(m, -.42, L + .42, y1 + .3, y1 + .62, -.3, .42, C["cream"]); f.box(m, 0, L, E0 - .1, E0 + .35, 0, .05, C["cream2"], skip="b"); k = 3 if L > 8 else 1
        for i in range(k):
            x = L * (i + .5) / k; w = .95; hs = E0 + 1.5
            f.quad(m, [(x - w, E0 + .55, .02), (x + w, E0 + .55, .02), (x + w, hs, .02), (x - w, hs, .02)], C["dark"]); A = np.linspace(0, math.pi, 9)
            for u, v in zip(A, A[1:]): m.tri(f.p(x, hs, .02), f.p(x + w * math.cos(u), hs + w * math.sin(u), .02), f.p(x + w * math.cos(v), hs + w * math.sin(v), .02), C["dark"]); D.beam(f.p(x + (w + .09) * math.cos(u), hs + (w + .09) * math.sin(u), .05), f.p(x + (w + .09) * math.cos(v), hs + (w + .09) * math.sin(v), .05), .18, .1, C["cream2"])
            for s in (-.6, 0, .6): D.beam(f.p(x + s * w, E0 + .55, .05), f.p(x + s * w, hs + w * math.sqrt(max(0, 1 - s * s)), .05), .05, .05, C["white"])
            f.box(m, x - w - .1, x + w + .1, E0 + .45, E0 + .55, 0, .12, C["cream2"], skip="b")
    cap(m, PAV.buffer(.1), y1 + .55, C["roof"])
def crescent(m, D):
    """서쪽 초승달 아래층의 옥상 마당: 짙은 나무 바닥, 낮은 벽, 아래로 열린 계단 우물"""
    y = E0 + .1; well = Polygon([(-29.6, 6.0), (-23.0, 4.0), (-21.4, 9.0), (-27.4, 12.4)]); terr = Polygon([(-27.4, 13.2), (-20.6, 9.8), (-14.6, 18.6), (-19.6, 21.6), (-24.8, 17.4)]).intersection(CRES); d = CRES.difference(well).difference(terr); tris(m, d, lev(y), C["deck"], 4.0)
    cap(m, terr, y + .05, C["deckw"])
    for i in range(6): a = np.array((-26.2, 14.2)) * (1 - i / 6) + np.array((-20.0, 20.6)) * i / 6; b = np.array((-20.8, 10.8)) * (1 - i / 6) + np.array((-15.6, 18.0)) * i / 6; f = Fr(a, (b - a) / np.linalg.norm(b - a)); f.box(m, 0, float(np.linalg.norm(b - a)), y + .02, y + .38, -.18, .18, C["stone2"], skip="d")
    cap(m, well, -2.8, C["deckw"]); bandwall(m, list(well.exterior.coords), lambda x, z: -2.8, lambda x, z: y + .02, C["deckw"]); curb(m, well, lev(y), .85, .2, C["stone2"])
    P = list(CRES.exterior.coords); outer = [p for p in P if math.hypot(p[0] - CX, p[1] - CZ) > R + .6]; w = CRES.difference(CRES.buffer(-.35)).difference(CIRC.buffer(1.0))
    for q in polys(w): cap(m, q, y + .95, C["stone2"]); bandwall(m, list(q.exterior.coords), lambda x, z: min(gh(x, z), y) - .6, lambda x, z: y + .95, C["deckw"])
    for x, z in ((-27.4, -9.0), (-28.2, -3.4), (-28.0, 1.6), (-19.6, 13.6)): m.cyl((x, z), .6, .6, y, y + .42, C["stone2"], seg=12, top=C["soil"])
def furnish(m, D, trees, bushes):
    """마당의 물건: 노란 파라솔 찻상, 등, 자전거 거치대, 황금빛 조형물 받침, 이름판, 나무"""
    for i, (x, z) in enumerate(((3.6, -6.0), (7.4, -5.4), (11.0, -6.2), (3.8, -1.4), (7.6, -1.0), (11.2, -1.8), (5.6, 3.0), (9.6, 3.0))):
        m.cyl((x, z), .5, .5, E0 + .70, E0 + .74, M("#6a4a33", "plain"), seg=12); m.cyl((x, z), .04, .04, E0, E0 + 2.3, C["rail"], seg=6)
        for a in range(4): p = (x + .85 * math.cos(a * math.pi / 2 + .4), z + .85 * math.sin(a * math.pi / 2 + .4)); D.box((p[0], E0 + .42, p[1]), (.4, .05, .4), M("#4a3a30", "plain"), yaw=a * 1.57); D.box((p[0], E0, p[1]), (.34, .42, .34), M("#2d2a28", "plain"), yaw=a * 1.57)
        if i % 3 != 2:
            for a in range(8): u, v = a * math.pi / 4, (a + 1) * math.pi / 4; m.tri(V(x, E0 + 2.62, z), V(x + 1.25 * math.cos(u), E0 + 2.15, z + 1.25 * math.sin(u)), V(x + 1.25 * math.cos(v), E0 + 2.15, z + 1.25 * math.sin(v)), C["yellow"] if a % 2 else M("#e2c21c", "plain"))
    for i in range(6): z = 38.6 + i * .32 if False else 42.0; x = 10.2 + i * .42; y = fore(42) - .02; D.beam(V(x, y, z - .25), V(x, y + .8, z - .25), .04, .04, C["rail"]); D.beam(V(x, y, z + .35), V(x, y + .8, z + .35), .04, .04, C["rail"]); D.beam(V(x, y + .8, z - .25), V(x, y + .8, z + .35), .04, .04, C["rail"])
    y = fore(92.6)                                                                         # 길가의 둥근 단과 금빛 돛 모양(새로 만든 모양)
    for k, r in enumerate((2.5, 2.05, 1.6)): m.cyl((20.8, 92.6), r, r, y + k * .16 - .05, y + (k + 1) * .16, C["stone2"], seg=28)
    m.cyl((20.8, 92.6), 1.05, .75, y + .48, y + 1.15, C["fin"], seg=18)
    for s, h, w in ((-.45, 2.6, .95), (.1, 3.3, 1.15), (.6, 2.2, .8)):
        n = 8; L_ = [(s - w * .5 * math.sin(math.pi * min(1, t * 1.15)) * (1 - t * .5), t * h) for t in np.linspace(0, 1, n + 1)]; Rr = [(s + w * .5 * math.sin(math.pi * min(1, t * 1.15)) * (1 - t * .5) + .25 * t, t * h) for t in np.linspace(0, 1, n + 1)]
        for i in range(n):
            q = [L_[i], Rr[i], Rr[i + 1], L_[i + 1]]
            for z_ in (-.12, .12): m.quad(*[V(20.8 + a, y + 1.12 + b, 92.6 + z_ + s * .25 + .12 * math.sin(b)) for a, b in q], C["gold"])
            for S_ in (L_, Rr): m.quad(*[V(20.8 + a, y + 1.12 + b, 92.6 + z_ + s * .25 + .12 * math.sin(b)) for (a, b), z_ in ((S_[i], -.12), (S_[i], .12), (S_[i + 1], .12), (S_[i + 1], -.12))], C["gold"])
    y = gh(29.0, 93.6); f = Fr((29.0, 96.0), (0, -1), (1, 0)); m.box((29.0, y - .1, 93.6), (.5, .35, 5.4), C["stone2"]); m.box((29.0, y + .25, 93.6), (.3, 1.0, 5.2), M("#2f7f9e", "plain"))
    T = trees.append; g = lambda x, z: round(gh(x, z) - .05, 2)
    for x, z, h, k in ((41.4, 14.0, 5.4, "oldpine"), (44.3, 16.3, 5.0, "oldpine"), (42.4, 17.6, 4.6, "oldpine"), (11.6, 31.4, 5.2, "oldpine"), (15.2, 33.4, 5.6, "oldpine"), (14.6, 37.6, 5.0, "oldpine"), (18.8, 36.2, 5.4, "oldpine"), (-6.4, 31.8, 5.6, "oldpine"), (-9.6, 34.2, 6.0, "pine"), (-4.4, 35.8, 5.0, "oldpine"), (-14.6, 31.6, 6.2, "cherry"), (-19.2, 27.4, 5.6, "cherry"), (26.6, 52.4, 5.2, "cherry"),
                       (1.8, 58.6, 7.5, "zelkova"), (1.4, 67.5, 8.0, "zelkova"), (1.8, 76, 8.4, "zelkova"), (1.6, 85, 8.2, "zelkova"), (-3.4, 72, 8.6, "zelkova"), (-3.2, 90, 9.0, "zelkova"), (18.4, 66, 7.0, "zelkova"), (22.6, 74.4, 7.2, "maple"), (18.6, 80.4, 6.4, "maple"), (28.8, 58.0, 6.0, "maple"), (29.6, 70, 7.0, "zelkova"), (29.4, 82, 7.4, "zelkova"), (30.2, 46.0, 5.4, "maple"), (27.0, 38.0, 4.6, "maple"),
                       (52.6, 12, 4.2, "maple"), (52.6, 24, 4.4, "maple"), (52.6, 36, 4.2, "maple"), (56.4, .4, 4.6, "maple"), (47.4, 68, 9.0, "zelkova"), (54, 64.8, 10, "zelkova"), (62.4, 60.0, 10, "pine"), (66.6, 40, 10.5, "zelkova"), (67.0, 26, 10.8, "pine"), (66.4, 12, 10, "zelkova"), (61.4, -9.6, 9.0, "zelkova"), (52, -20.8, 9.6, "pine"), (42, -23.4, 10, "zelkova"), (33, -26.0, 10, "pine"), (20, -28.4, 10, "zelkova"), (8, -30.6, 10.4, "pine"), (-6, -31, 10, "zelkova"),
                       (-18, -26.5, 9.2, "pine"), (-26, -21, 8.6, "zelkova"), (-34, -10, 8.4, "pine"), (-35, 6, 7.6, "zelkova"), (-33, 14.4, 7.0, "pine"), (-28.2, 22.6, 6.6, "maple"), (-24, 27.6, 6.4, "pine"), (-22.4, 40.2, 5.2, "ginkgo"), (-16, 43.4, 5.4, "ginkgo"), (-28.4, 37.2, 5.0, "ginkgo"), (-10.4, 46.4, 5.0, "ginkgo"), (34.6, -21.4, 6.4, "maple")): T((x, g(x, z), z, h, k))
    B = bushes.append
    for a in np.arange(0, 360, 26): x, z = 42.7 + 4.1 * math.cos(rad(a)), 15 + 4.1 * math.sin(rad(a)); B((x, drv(z) + .35, z, .75, .8, 0))
    for x, z, r in [(12.8 + i * 1.15, 43.4 + .12 * i, .85) for i in range(9)] + [(13.0 + i * 1.2, 46.0 + .3 * i, .85) for i in range(6)] + [(-8.2 - i * 1.3, 39.8 - .66 * i, .9) for i in range(8)] + [(-2.4, 37.4, 1.0), (-3.8, 38.8, 1.1), (-3.0, 40.6, 1.0), (-4.6, 41.6, 1.1)] + [(31.0, 32.6 + i * 1.6, .7) for i in range(6)] + [(52.6, 5 + i * 3.1, .7) for i in range(14)] + [(25.6 + i * 1.3, 35.4 - i * .1, .7) for i in range(4)]: B((x, g(x, z) + .3 * r, z, r, .8, 0))
SIGN = []
def sgn(f, x, y, z, w, h, t, fg, bg=None, s=None, vertical=False, face=None):
    p = f.p(x, y, z); it = {"at": [round(float(v), 3) for v in p], "yaw": round(f.face(), 3), "w": w, "h": h, "t": t, "fg": fg}; it.update({"bg": bg} if bg else {"bare": True, "bg": "rgba(0,0,0,0)"}); s and it.update(s=s); vertical and it.update(vertical=1); SIGN.append(it)
def signs():
    SIGN.clear(); a = 83.0; f = Fr(pol(a, R), (math.sin(rad(a)), -math.cos(rad(a))), (math.cos(rad(a)), math.sin(rad(a)))); sgn(f, .4, E0 + 5.25, .28, 8.2, 1.15, "한국이민사박물관", "#f6f8f8"); sgn(f, 0, E0 + 3.21, .96, 3.6, .30, "한국이민사박물관", "#7d8488")
    f = Fr((9.2, 40.7), (1, 0), (0, 1)); sgn(f, 6.4, 1.72, .03, 7.4, .95, "한국이민사박물관", "#eef1f1"); f = Fr((29.16, 96.2), (0, -1), (1, 0)); y = gh(29, 93.6); sgn(f, 2.6, y + .78, 0, 4.9, .7, "한국이민사박물관", "#ffffff"); f = Fr((28.84, 91.0), (0, 1), (-1, 0)); sgn(f, 2.6, y + .78, 0, 4.9, .7, "한국이민사박물관", "#ffffff")
    f = Fr((34.8, -3.0), (1, 0), (0, 1)); sgn(f, 3.1, E0 + 7.25, .09, 5.6, 1.5, "기획전시실", "#4a2a18", s="지하 1층")
    return list(SIGN)
def build():
    """(본체, 잔손질, 닫힌 유리, 터) 네 묶음과 나무·덤불"""
    m, D, SH, G = Mesh(), Mesh(), Mesh(), Mesh(); trees, bushes = [], []; site(G, D); steps(m, D); shell(m, D, SH); office(m, D); pavilion(m, D); crescent(m, D); furnish(m, D, trees, bushes); return m, D, SH, G, trees, bushes
if __name__ == "__main__":
    import sys, time; t = time.time(); m, D, SH, G, T, B = build(); print({k: len(q.i) // 3 for k, q in dict(m=m, D=D, SH=SH, G=G).items()}, len(T), len(B), round(time.time() - t, 1), "s")
    from make_map_from_town import plain; a = Mesh()
    for q in (m, D, SH, G): b = len(a.p); a.p += q.p; a.c += q.c; a.i += [b + i for i in q.i]
    plain(a).save_raw(sys.argv[1] if len(sys.argv) > 1 else "/tmp/em.glb", "em")
