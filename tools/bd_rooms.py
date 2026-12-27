"""배다리 장면에서 들어가 볼 수 있는 두 곳의 안쪽: 배다리성냥마을박물관(금곡로) · 헌책방 거리의 헌책방. (AI 생성 아님, 2026-12-27)

바닥 모양·크기는 건물 자료, 안의 생김새는 인천시 관광 누리집·신문 사진을 눈으로 보고 적은 기록을 따랐어요(사진은 들어 있지 않아요).
성냥갑 그림은 실제 상표를 베끼지 않고 빛깔만 닮은 새 무늬예요. 겉벽은 bd_landmarks.py 가, 안쪽은 여기서(make_walk_baedari.py 가 불러요).
"""
import math
import numpy as np
from shapely.geometry import Polygon
from glbkit import Mesh
from townkit import V, M, Fr, PL, shade, out_n
MUS = ((1739.7, 293.7), (1750.7, 290.1)); MW, MD = 11.57, 10.3                       # 박물관 앞변(서→동), 너비, 안쪽 깊이
ABL = ((1628.2, 318.4), (1642.6, 319.6)); AX0, AX1, AD = 9.02, 14.18, 11.6            # 헌책방: 앞변 틀, 안쪽 x 범위, 깊이
DOORM, DOORA = (5.35, 7.35, 2.35), (10.55, 11.75, 2.3)                                # 문 자리(x0, x1, 높이)
def frame(ab): a, b = np.array(ab[0], float), np.array(ab[1], float); n, t = out_n(a, b); return Fr(a, t, n)
FM, FA = frame(MUS), frame(ABL)
quad4 = lambda f, x0, x1, z0, z1: Polygon([f.uv(x0, z0), f.uv(x1, z0), f.uv(x1, z1), f.uv(x0, z1)])
ROOMS = [quad4(FM, .28, MW - .28, -MD, -.24), quad4(FM, DOORM[0], DOORM[1], -.5, 1.4), quad4(FA, AX0, AX1, -AD, -.24), quad4(FA, DOORA[0], DOORA[1], -.5, .8)]      # 안이 빈 자리(벽으로 막지 않아요)
BC = ("#b8402f", "#d8a23c", "#2f6f9a", "#3f7d5a", "#d9cdb0", "#7a4a34", "#c8602f", "#4a5a7a", "#e2dccb", "#8a3a4a")
BK = ("#8a4a36", "#c9b48a", "#3f5a6e", "#6a7a4c", "#d8d0bc", "#a8923c", "#4a3c34", "#b0563c", "#7f8f98", "#e4ddcb", "#5a4660", "#96a66a", "#c0785a", "#2f4a46")
class Room:
    def __init__(r, H): r.H, r.S, r.D, r.C, r.signs, r.glow, r.lights = H, Mesh(), Mesh(), Mesh(), [], [], []; r.rng = np.random.default_rng(1917)
    def sign(r, f, x, y, z, w, h, t, bg, fg, vertical=0, back=False, sub=None):
        q = f.p(x, y, z); it = {"at": [round(float(v), 2) for v in q], "yaw": round(f.face() + (math.pi if back else 0), 3), "w": round(w, 2), "h": round(h, 2), "t": t, "bg": bg, "fg": fg}; vertical and it.update(vertical=1); sub and it.update(s=sub); r.signs.append(it)
    def rect(r, m, f, x0, x1, y0, y1, z, col, face=1):
        q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; f.quad(m, q if face > 0 else [q[1], q[0], q[3], q[2]], col)
    def side(r, m, f, x, y0, y1, z0, z1, col, face=1):
        """x 가 같은 옆벽. face = +1 이면 오른쪽(+x)을 봐요"""
        q = [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]; f.quad(m, q if face > 0 else [q[1], q[0], q[3], q[2]], col)
    def floor(r, m, f, x0, x1, z0, z1, y, col, up=True): q = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]; f.quad(m, q if up else q[::-1], col)
    def match(r, f, x0, x1, y, z0, z1, n=None, s=1.0):
        """선반 위 성냥갑 한 줄"""
        x = x0
        while x < x1 - .05:
            w, h, d = [v * s * r.rng.uniform(.8, 1.25) for v in (.085, .05, .055)]; c = PL(BC[r.rng.integers(len(BC))]); zc = (z0 + z1) / 2; f.box(r.D, x, x + w, y, y + h, zc - d / 2, zc + d / 2, c, skip="b"); f.box(r.D, x + w * .18, x + w * .82, y + h, y + h + .002, zc - d * .3, zc + d * .3, PL("#efe6cc"), skip="b"); x += w + r.rng.uniform(.03, .09)
    def label(r, f, x, y, z, w, h, k=0):
        """새로 그린 성냥갑 무늬(햇살·별·물결 가운데 하나)"""
        c = ("#a8322c", "#2f5f86", "#c98a2c")[k % 3]; f.box(r.D, x - w / 2, x + w / 2, y - h / 2, y + h / 2, z, z + .05, PL("#e8d9a8"), skip=""); f.box(r.D, x - w * .46, x + w * .46, y - h * .44, y + h * .44, z + .05, z + .056, PL(c), skip=""); n = 12; cx, cy, R = x, y - h * .12, min(w, h) * .40
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + .5) / n; f.quad(r.D, [(cx, cy, z + .06), (cx + R * math.cos(a0), cy + R * math.sin(a0), z + .06), (cx + R * math.cos(a1), cy + R * math.sin(a1), z + .06), (cx, cy, z + .06)], PL("#f0d890"))
        f.box(r.D, x - w * .36, x + w * .36, y - h * .36, y - h * .2, z + .056, z + .062, PL("#f0e4c0"), skip="")
    def spot(r, f, x, y, z): f.box(r.D, x - .05, x + .05, y - .16, y, z - .05, z + .05, PL("#1a1b1c"), skip=""); r.glow.append([round(float(v), 2) for v in f.p(x, y - .2, z)])
def museum(H):
    r = Room(H); f, S, D, C = FM, None, None, None; S, D, C = r.S, r.D, r.C; y = max(H(*f.uv(x, z)) for x in np.linspace(.3, MW - .3, 6) for z in np.linspace(-MD, .4, 6)) + .07; T = y + 3.15; W_ = MW - .28; x0 = .28; B = -MD
    nav, nav2, wht, crm, wd, red, blk = M("#2f3b5c", "plain"), PL("#1f283c"), M("#eceae4", "plain"), PL("#f3ecd4"), M("#9a5a2c", "hwood"), M("#b3202c", "plain"), PL("#26282c")
    fl, fl2 = M("#94785f", "plain"), M("#c2c2be", "plain"); zp = -6.15                                                       # 앞 전시실과 뒷방을 가르는 벽
    r.floor(S, f, x0, W_, zp, -.0, y, fl); r.floor(S, f, x0, W_, B, zp, y, fl2); r.floor(S, f, DOORM[0], DOORM[1], -.02, .55, y, M("#b9b5aa", "slab")); f.box(S, DOORM[0] - .3, DOORM[1] + .3, y - .6, y - .16, .5, .95, M("#b9b5aa", "slab"), skip="b"); f.box(S, DOORM[0] - .3, DOORM[1] + .3, y - .6, y, -.02, .5, M("#b9b5aa", "slab"), skip="b")
    for i in range(26):                                                                                                     # 물결진 갈색 콘크리트 바닥 얼룩
        x, z, a = r.rng.uniform(.8, W_ - .8), r.rng.uniform(zp + .4, -.5), r.rng.uniform(.25, .8); r.floor(D, f, max(x0, x - a), min(W_, x + a), max(zp + .05, z - a * .3), min(-.1, z + a * .3), y + .012, PL(("#a5886c", "#84694f", "#ad9378")[i % 3]))
    r.floor(C, f, x0, W_, zp, -.0, T, blk, up=False); r.floor(C, f, x0, W_, B, zp, T - .35, PL("#e9e8e4"), up=False)
    for x in np.arange(x0 + .3, W_, .62): f.box(C, x - .015, x + .015, T - .32, T - .26, zp, -.02, PL("#2b2d30"), skip="")
    for z in np.arange(zp + .3, -.1, .62): f.box(C, x0, W_, T - .32, T - .26, z - .015, z + .015, PL("#2b2d30"), skip="")
    r.side(S, f, x0, y, T, zp, .0, nav, 1); r.side(S, f, x0, y, T, B, zp, wht, 1); r.side(S, f, W_, y, T, zp, .0, nav, -1); r.side(S, f, W_, y, T, B, zp, wht, -1); r.rect(S, f, x0, W_, y, T, B, wht, 1)
    for a, b, lo in ((x0, DOORM[0], y), (DOORM[1], W_, y), (DOORM[0], DOORM[1], y + DOORM[2])): r.rect(S, f, a, b, lo, T, -.24, nav, -1)
    for x in (DOORM[0], DOORM[1]): r.side(S, f, x, y, y + DOORM[2], -.24, .05, PL("#d9d2bf"), 1 if x == DOORM[0] else -1)
    for x in (DOORM[0] + .04, DOORM[1] - .04): f.box(S, x - .035, x + .035, y, y + DOORM[2], -.08, .0, PL("#3a3d40"), skip=""); 
    for x, s_ in ((DOORM[0] - .62, 1), (DOORM[1] + .02, 1)): f.box(D, x, x + .6, y + .06, y + DOORM[2] - .06, -.12, -.09, PL("#5f7f88"), skip="")                 # 옆으로 밀려 열린 유리문
    # ── 앞 전시실: 왼쪽 따뜻한 빛의 유리 진열장
    def case(a, b, c, d, back, base, items, face):
        """유리 진열장: x a~b, z c~d(벽 쪽이 back)"""
        f.box(S, a, b, y, y + .78, c, d, base, top=crm, skip="b"); fr_ = PL("#23262b")
        for x in (a + .02, b - .02):
            for z in (c + .02, d - .02): f.box(D, x - .02, x + .02, y + .78, y + 2.62, z - .02, z + .02, fr_, skip="")
        f.box(S, a, b, y + 2.62, T, c, d, base, skip="t"); f.box(D, a, b, y + 2.58, y + 2.62, c, d, PL("#fff2cf"), skip="t")
    case(x0 + .02, 1.35, -5.6, -1.2, "w", nav, 0, 1); g_ = Fr(f.uv(x0 + .03, -1.2), -f.n, f.t)                               # 서쪽 벽 진열장: 틀 g_ 는 벽을 등지고 방을 봐요
    L_ = 4.4; r.rect(D, g_, .02, L_ - .02, y + .79, y + 2.58, .02, PL("#f4edd2"))
    for yy, dz in ((1.02, .5), (1.4, .34), (1.78, .3), (2.14, .26)): g_.box(D, .25, L_ - .25, y + yy, y + yy + .025, .03, dz, PL("#fbf7ea"), skip=""); r.match(g_, .35, L_ - .35, y + yy + .026, .05, dz, s=1.15)
    g_.box(D, .6, 1.5, y + .79, y + .86, .55, .95, PL("#fbf7ea"), skip="b"); r.match(g_, .65, 1.45, y + .87, .6, .9)
    for i in range(28): a = r.rng.uniform(0, 6.28); u, v = 3.0 + r.rng.normal(0, .16), .72 + r.rng.normal(0, .08); g_.box(D, u - .022, u + .022, y + .79 + .003 * (i % 6), y + .795 + .003 * (i % 6), v - .002, v + .002, PL("#d9b878"), skip="b"); g_.box(D, u + .02, u + .028, y + .79 + .003 * (i % 6), y + .797 + .003 * (i % 6), v - .003, v + .003, PL("#b0302a"), skip="b")
    r.sign(g_, L_ / 2, y + 2.86, .0 + 1.06, 2.2, .3, "성냥, 불을 담은 작은 상자", "#34446c", "#f3ecd4")
    # 가운데 세운 남색 설명 벽
    f.box(S, 4.3, 7.3, y, y + 2.75, -3.72, -3.5, nav, skip="b"); r.sign(f, 5.8, y + 2.2, -3.48, 2.3, .46, "배다리와 성냥", "#34446c", "#f4f1e8")
    for i, t in enumerate(("1917년, 이 동네에 성냥 공장", "조선인촌주식회사가 섰어요.", "집집마다 성냥갑을 붙여", "살림에 보탰다고 해요.")): r.sign(f, 5.8, y + 1.72 - i * .25, -3.48, 2.5, .19, t, "#34446c", "#dfe3ea")
    # 동쪽 벽: 빨간 칸 — 하얀 지도와 비스듬한 책상
    h_ = Fr(f.uv(W_ - .02, -5.35), f.n, -f.t); r.rect(D, h_, .15, 4.2, y + .1, y + 2.7, .02, red); r.sign(h_, 1.2, y + 2.35, .04, 1.7, .3, "큰 성냥 공장이 섰던 인천", "#b3202c", "#ffffff")
    LL = [(124.4, 40.1), (126.0, 40.9), (126.9, 41.75), (128.1, 41.4), (128.3, 42.0), (129.9, 43.0), (130.6, 42.3), (129.7, 41.4), (129.7, 40.8), (128.4, 40.1), (127.5, 39.6), (127.4, 39.2), (128.4, 38.6), (129.0, 37.8), (129.4, 37.0), (129.5, 36.0), (129.2, 35.2), (128.4, 35.0), (127.6, 34.7), (126.6, 34.35), (126.3, 34.9), (126.5, 35.7), (126.5, 36.5), (126.15, 36.8), (126.8, 37.1), (126.6, 37.7), (125.2, 37.7), (124.8, 38.1), (125.3, 38.7), (125.1, 39.5)]      # 한반도 어림 모양(경위도)
    KP = lambda lo, la: (2.45 + (lo - 124.4) * .79 / 8.7 * 1.72, y + 1.0 + (la - 34.3) / 8.7 * 1.6)
    from shapely import constrained_delaunay_triangles as cdt
    for t in cdt(Polygon([KP(*q) for q in LL])).geoms: q = [(a, b, .035) for a, b in list(t.exterior.coords)[:3]]; up = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]); q = q if up > 0 else q[::-1]; D.tri(*[h_.p(*v) for v in q], PL("#f6f2ea"))
    a, b = KP(126.75, 37.45); h_.box(D, a - .045, a + .045, b - .045, b + .045, .036, .05, PL("#e0a020"), skip=""); r.sign(h_, a - .5, b, .04, .5, .2, "인천", "#b3202c", "#ffffff")
    h_.box(S, .2, 4.15, y, y + .74, .03, .55, red, skip="b"); h_.quad(D, [(.2, y + .76, .56), (4.15, y + .76, .56), (4.15, y + .96, .06), (.2, y + .96, .06)], PL("#f6f4ee")); [h_.quad(D, [(a, y + .775, .53), (a + .62, y + .775, .53), (a + .62, y + .95, .1), (a, y + .95, .1)], PL(c)) for a, c in ((.35, "#e6dfca"), (1.15, "#d8cdb0"), (1.95, "#e9e4d4"), (2.75, "#cfc4a6"), (3.5, "#e6dfca"))]
    # 뒤 칸막이: 붉은 갈색 나무벽(옛 우체국 나무 문틀 느낌)과 들어가는 문
    dx0, dx1 = 7.55, 8.85
    for a, b, lo in ((x0, dx0, y), (dx1, W_, y), (dx0, dx1, y + 2.25)): f.box(S, a, b, lo, T, zp - .1, zp + .1, wd if a > 4 else nav, skip="b" if lo == y else "")
    for x in np.arange(6.0, W_, .52):
        if not dx0 - .05 < x < dx1 + .05: f.box(D, x - .012, x + .012, y, T, zp + .1, zp + .108, PL("#6e3c1c"), skip="")
    for x in (dx0, dx1): f.box(D, x - .07, x + .07, y, y + 2.32, zp - .13, zp + .14, PL("#5b3218"), skip="b")
    f.box(D, dx0 - .07, dx1 + .07, y + 2.25, y + 2.38, zp - .13, zp + .14, PL("#5b3218"), skip=""); r.sign(f, 6.5, y + 1.55, zp + .12, .34, 1.7, "금곡리 성냥 공장", "#5b3218", "#efd9a8", vertical=1); r.sign(f, (dx0 + dx1) / 2, y + 2.62, zp + .12, 1.5, .28, "성냥갑 모으는 방", "#9a5a2c", "#fff3da")
    # 어두운 진열장: 성냥 만드는 연장과 나무 상자
    case(2.2, 5.6, zp + .11, zp + 1.0, "n", M("#3c3f47", "stucco"), 0, 1); r.rect(D, f, 2.22, 5.58, y + .79, y + 2.58, zp + .13, PL("#5c534a"))
    f.box(D, 2.5, 3.35, y + .79, y + 1.12, zp + .3, zp + .8, M("#8a5a30", "hwood"), skip="b"); [f.box(D, 2.54 + (i % 13) * .062, 2.548 + (i % 13) * .062 + .003, y + 1.12 + .012 * (i // 13), y + 1.13 + .012 * (i // 13), zp + .34 + (i % 5) * .03, zp + .72, PL("#e0c48c"), skip="") for i in range(39)]
    f.box(D, 3.6, 3.95, y + .79, y + 1.35, zp + .3, zp + .6, PL("#3a332c"), skip="b"); D.cyl(tuple(f.uv(3.78, zp + .45)), .11, .11, y + 1.35, y + 1.6, PL("#4a4238"), seg=12); D.cyl(tuple(f.uv(4.35, zp + .5)), .16, .13, y + .79, y + 1.02, PL("#6d6458"), seg=14); r.match(f, 4.65, 5.45, y + .8, zp + .35, zp + .7, s=1.7)
    r.sign(f, 3.9, y + 2.2, zp + .16, 2.0, .26, "나무를 켜고, 약을 묻히고, 상자에", "#5c534a", "#f0e2c0")
    # ── 뒷방(하얀 방): 성냥갑 선반, 쇠창살 창, 큰 빨간 성냥갑
    b_ = Fr(f.uv(4.6, B + .01), f.t, f.n)
    for yy, dz in ((.75, .42), (1.12, .34), (1.75, .28), (2.1, .24)): b_.box(S if yy < .8 else D, .2, 5.9, y + yy, y + yy + .03, .0, dz, PL("#f6f5f1"), skip="d"); r.match(b_, .3, 5.8, y + yy + .031, .03, dz, s=1.5)
    b_.box(S, .2, 5.9, y, y + .75, .0, .42, PL("#f0eeea"), skip="bd"); r.label(b_, 1.0, y + 1.44, .02, .5, .42, 1); r.label(b_, 5.1, y + 1.44, .02, .5, .42, 2)
    e_ = Fr(f.uv(W_ - .01, B + .45), f.n, -f.t); r.label(e_, 1.6, y + 1.7, .02, 1.75, 1.15, 0); r.sign(e_, 1.6, y + 2.5, .03, 2.4, .2, "집집마다 부엌과 아랫목에 성냥갑이 있었어요", "#eceae4", "#a8322c"); e_.box(S, .4, 2.8, y, y + .8, .0, .34, PL("#f0eeea"), skip="bd"); r.match(e_, .5, 2.7, y + .81, .04, .3, s=1.6)
    f.box(S, 4.35, 4.5, y, T, B, zp, wht, skip="b")                                                                         # 하얀 방의 서쪽 벽
    # 하얀 방 서쪽 벽의 쇠창살 창
    w_ = Fr(f.uv(4.51, B + 3.4), -f.n, f.t); r.rect(D, w_, 1.0, 2.0, y + 1.1, y + 1.85, .01, PL("#5a6470")); [w_.box(D, 1.0 + .125 * i, 1.03 + .125 * i, y + 1.1, y + 1.85, .02, .045, PL("#8b939c"), skip="") for i in range(9)]
    r.spots = {"mus-in": f.uv(5.8, -1.3), "mus-case": f.uv(2.4, -3.3), "mus-wall": f.uv(5.8, -2.4), "mus-map": f.uv(9.9, -3.0), "mus-tools": f.uv(4.0, zp + 1.9), "mus-room": f.uv(8.2, zp - 1.4)}; r.y = y
    for x, z in ((1.9, -2.0), (1.9, -4.4), (5.8, -2.6), (9.2, -2.2), (9.2, -4.0), (4.0, zp + 1.8), (8.2, zp - 1.6)): r.spot(f, x, T - (.3 if z > zp else .36), z)
    return r
def books(r, f, x0, x1, y, z0, z1, h, m=None):
    x = x0; m = m or r.D
    while x < x1 - .03: w = min(r.rng.uniform(.10, .30), x1 - x); hh = h * r.rng.uniform(.74, 1.0); f.box(m, x, x + w * .97, y, y + hh, z0, z1, PL(BK[r.rng.integers(len(BK))]), skip="bd"); x += w
def bookshop(H):
    """천장까지 책이 꽉 찬 좁고 긴 헌책방: 가운데 책꽂이 한 줄을 끼고 양쪽으로 도는 두 줄 길, 하늘색·살구색 바닥 타일, 나무 천장, 사다리"""
    r = Room(H); f, S, D, C = FA, r.S, r.D, r.C; y = max(H(*f.uv(x, z)) for x in np.linspace(AX0, AX1, 5) for z in np.linspace(-AD, .4, 8)) + .07; T = y + 2.75; B = -AD; wd, wd2, pan = PL("#8a5a34"), PL("#6b4326"), M("#c79a62", "hwood")
    n = int(round(AD / .45)); m_ = int(round((AX1 - AX0) / .45)); r.floor(S, f, AX0, AX1, B, .0, y, PL("#a9b6b4"))
    for i in range(m_):
        for j in range(n): c = ("#8fb0b4", "#d8cfbe", "#b98a78", "#c9c8bd", "#9dbcc0")[int(r.rng.integers(5))]; r.floor(D, f, AX0 + (AX1 - AX0) * i / m_, AX0 + (AX1 - AX0) * (i + 1) / m_ - .012, -AD * (j + 1) / n + .012, -AD * j / n, y + .014, PL(c))
    f.box(S, DOORA[0] - .15, DOORA[1] + .15, y - .6, y, -.02, .35, M("#a7a398", "slab"), skip="b"); r.floor(C, f, AX0, AX1, B, .0, T, pan, up=False)
    for z in np.arange(-.8, B, -1.9):
        for x in (AX0 + 1.28, AX1 - 1.28): f.box(C, x - .05, x + .05, T - .06, T - .01, z - 1.15, z, PL("#fdfbf0"), skip="t"); r.glow.append([round(float(v), 2) for v in f.p(x, T - .12, z - .55)])
    r.side(S, f, AX0, y, T, B, .0, wd2, 1); r.side(S, f, AX1, y, T, B, .0, wd2, -1); r.rect(S, f, AX0, AX1, y, T, B, wd2, 1)
    for a, b, lo in ((AX0, DOORA[0], y), (DOORA[1], AX1, y), (DOORA[0], DOORA[1], y + DOORA[2])): r.rect(S, f, a, b, lo, T, -.22, M("#a3683a", "wood"), -1)
    for x in (DOORA[0], DOORA[1]): r.side(S, f, x, y, y + DOORA[2], -.22, .05, wd2, 1 if x == DOORA[0] else -1)
    def rack(fr, L, dep, rows=7, h=2.5):
        fr.box(S, 0, L, y, y + .1, .0, dep, wd, skip="bd"); hh = (h - .1) / rows
        for i in range(rows + 1): yy = y + .1 + hh * i; fr.box(D, 0, L, yy - .015, yy + .015, .0, dep, wd); i < rows and books(r, fr, .04, L - .04, yy + .016, .05, dep - .03, hh * .86)
        for x in np.linspace(0, L, max(2, int(L / .95) + 1)): fr.box(D, x - .015, x + .015, y, y + h, .0, dep, wd, skip="d")
        fr.box(D, 0, L, y + h, y + h + .02, .0, dep, wd); r.S.quad(fr.p(0, y, dep * .8), fr.p(L, y, dep * .8), fr.p(L, y + h, dep * .8), fr.p(0, y + h, dep * .8), PL("#3a2a1e")); r.S.quad(fr.p(0, y, 0), fr.p(0, y, dep * .8), fr.p(0, y + h, dep * .8), fr.p(0, y + h, 0), wd); r.S.quad(fr.p(L, y, dep * .8), fr.p(L, y, 0), fr.p(L, y + h, 0), fr.p(L, y + h, dep * .8), wd); books(r, fr, .1, L - .1, y + h + .021, .06, dep - .05, .2)
    rack(Fr(f.uv(AX0 + .01, -.5), -f.n, f.t), AD - .52, .42); rack(Fr(f.uv(AX1 - .01, B + .02), f.n, -f.t), AD - .52, .42); rack(Fr(f.uv(AX0 + .46, B + .01), f.t, f.n), AX1 - AX0 - .92, .36)
    mid = (AX0 + AX1) / 2; z1, z0 = -2.35, B + 1.55; rack(Fr(f.uv(mid - .02, z0), f.n, -f.t), z1 - z0, .34, 6, 2.2); rack(Fr(f.uv(mid + .02, z1), -f.n, f.t), z1 - z0, .34, 6, 2.2)      # 가운데 두 겹 책꽂이
    # 바닥에 쌓인 책더미, 나무 사다리, 앞의 작은 탁자와 의자
    for x, z in ((AX0 + .72, -1.3), (AX0 + .74, -3.4), (AX1 - .72, -4.6), (AX1 - .7, -7.2), (AX0 + .75, -8.2)):
        yy = y
        for i in range(int(r.rng.integers(4, 11))): w, d, h = r.rng.uniform(.18, .26), r.rng.uniform(.13, .19), r.rng.uniform(.02, .05); f.box(D, x - w / 2, x + w / 2, yy, yy + h, z - d / 2, z + d / 2, PL(BK[r.rng.integers(len(BK))]), skip="b"); yy += h
    lx, lz = AX1 - .80, -5.9
    for z in (lz - .22, lz + .22): D.beam(f.p(lx - .12, y, z), f.p(lx + .30, y + 2.3, z), .05, .035, PL("#a67a48"))
    for i in range(7): t = (i + .7) / 7.4; D.beam(f.p(lx - .12 + .42 * t, y + 2.3 * t, lz - .22), f.p(lx - .12 + .42 * t, y + 2.3 * t, lz + .22), .035, .035, PL("#a67a48"))
    f.box(S, AX1 - 1.45, AX1 - .5, y + .66, y + .71, -1.35, -.6, PL("#5b3218"), skip=""); [f.box(D, x - .025, x + .025, y, y + .66, z - .025, z + .025, PL("#4a2814"), skip="b") for x in (AX1 - 1.4, AX1 - .55) for z in (-1.3, -.65)]; f.box(D, AX1 - 1.25, AX1 - .95, y + .71, y + .73, -1.1, -.88, PL("#efe6d0"), skip="b"); f.box(D, AX1 - .85, AX1 - .65, y + .71, y + .8, -1.15, -.95, PL(BK[0]), skip="b")
    r.sign(Fr(f.uv(mid, z1), f.t, f.n), 0, y + 2.0, .03, .6, .2, "국어·문학", "#6b4326", "#f2e6cc"); r.sign(Fr(f.uv(AX0 + .46, B + .4), f.t, f.n), (AX1 - AX0 - .92) / 2, y + 2.66, .02, 1.6, .16, "인천 이야기 · 역사", "#6b4326", "#f2e6cc")
    r.spots = {"book-in": f.uv(DOORA[0] + .6, -1.0), "book-left": f.uv(AX0 + 1.15, -5.0), "book-end": f.uv(mid, B + .95), "book-right": f.uv(AX1 - 1.2, -8.0)}; r.y = y; return r
