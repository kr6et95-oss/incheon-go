"""포스코타워-송도 둘레(컨벤시아대로) 걸어 보기 장면: 탑과 1층 로비, 65층 전망대, 양쪽 차 돌림 마당과 광장, 깃발 늘어선 큰길,
쉐라톤 호텔·롯데마트·송도컨벤시아, 길 건너 센트럴파크 동쪽 끝. make_town.py posco 가 불러요. (AI 생성 아님, 2026-12-27)

자리: 공개 위성사진에서 눈으로 읽은 자리(어림 1 m). 탑 바닥 윤곽은 OpenStreetMap, 둘레 먼 건물은 국토교통부 건물 자료.
겉모습·높이: 거리 사진(2026년 8월)과 준공 기사·공개 사진을 눈으로 보고 적은 기록(사진은 들어 있지 않아요).
로비와 65층 안: 공개된 실내 사진을 보고 분위기를 따랐고, 방의 정확한 크기는 층 평면을 보고 어림했어요.
좌표 = 탑 가운데(126.64423, 37.38939)에서 x 동쪽 m, z 남쪽 m.
"""
import json, math, os, runpy, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from glbkit import Mesh, bush_mark, tagged, hexcol
from townkit import V, M, Fr, PL, ring_cw, shade
import bd_landmarks as BD
from bd_landmarks import polys, Kit, decal
HERE = BD.HERE
# ── 위성사진 점 → m (1단계 화면: 한 점 .316 m). A·B·C 는 화면 가운데가 다른 세 장, a1~b3 은 그 확대 조각 ─────────────
def view(U, W):
    ox, oz = (U - 421237) / 2.5 + 5, -(W - 1080718) / 2.5 + .5
    return lambda px, py: ((px - 947) * .316 + ox, (py - 377) * .316 + oz)
vA, vB, vC = view(421237, 1080718), view(421087, 1080718), view(421337, 1081018)
def zm(v, X0, Y0): return lambda P: [v(X0 + a / 1.2233, Y0 + b / 1.2233) for a, b in P]
a1, a2, a3 = zm(vA, 560, 360), zm(vA, 880, 60), zm(vA, 900, 230); b1, b2, b3 = zm(vB, 640, 60), zm(vB, 340, 340), zm(vB, 900, 440); cc = lambda P: [vC(*p) for p in P]
# ── 큰길 자: U 북동쪽, N 남동쪽(탑 쪽). s = N 방향 거리, t = U 방향 거리 ───────────────────────────────────────────
U_, N_ = np.array([.647, -.763]), np.array([.763, .647]); U_ /= np.linalg.norm(U_); N_ = np.array([-U_[1], U_[0]])
st = lambda s, t: (float(N_[0] * s + U_[0] * t), float(N_[1] * s + U_[1] * t)); ST = lambda P: [st(*p) for p in P]
band = lambda s0, s1, t0, t1: Polygon(ST([(s0, t0), (s1, t0), (s1, t1), (s0, t1)]))
tof = lambda p: float(np.dot(p, U_)); sof = lambda p: float(np.dot(p, N_))
KN, K0, K1, KS = -84.5, -65.2, -55.8, -42.5                              # 북서 차도 연석 · 가운데 띠 북서·남동 끝 · 남동 차도 연석
T0, T1 = -258.0, 262.0; XSW, XNE = -238.0, 192.0                         # 길 양 끝, 두 네거리 가운데(테크노파크로 · 센트럴로)
OUT = [st(-176, -262), st(-176, 246), st(-40, 262), st(110, 232), st(150, 150), st(150, -40), st(112, -196), st(40, -262)]
WALK = [st(-98.5, -228), st(-98.5, 178), st(-44, 178), st(34, 150), st(92, 60), st(118, -60), st(86, -176), st(-30, -228)]
_a = list(sys.argv); os.environ["POSCO_WALK"] = "1"; sys.argv = ["x", "/tmp/none.glb"]; PT = runpy.run_path(os.path.join(HERE, "make_posco_tower.py")); sys.argv = _a; os.environ.pop("POSCO_WALK")
FOOT = [tuple(map(float, p)) for p in PT["slice_poly"](0.0)]; TOWER = Polygon(FOOT); D65, D66 = PT["DECK0"], PT["DECK1"]; DECK = Polygon([tuple(map(float, p)) for p in PT["slice_poly"](D65)])
FC = np.array(TOWER.centroid.coords[0]); core = lambda k: Polygon([tuple(FC + (np.array(p) - FC) * k) for p in FOOT])
CORE = core(.47)
# ── 길과 마당 ──────────────────────────────────────────────────────────────────
LOOPW = Polygon(a1([(118, 184), (112, 164), (128, 152), (165, 156), (190, 163), (215, 158), (240, 140), (262, 112), (280, 92), (300, 88), (296, 118), (303, 152), (325, 180), (332, 205), (330, 235), (318, 262), (295, 280), (265, 285), (235, 275), (205, 250), (180, 225), (165, 205), (150, 190)])).buffer(0)
ISLW = Polygon(a1([(222, 165), (246, 147), (260, 150), (270, 170), (295, 195), (305, 215), (302, 240), (285, 253), (262, 250), (240, 235), (215, 215), (203, 205), (205, 185)])).buffer(.8).buffer(-.8)
NWF = LineString([FOOT[0], FOOT[5]]); fa, fb = np.array(FOOT[5]), np.array(FOOT[0]); fd = (fb - fa) / np.linalg.norm(fb - fa); fo = np.array([fd[1], -fd[0]]); fo = fo if fo @ N_ < 0 else -fo      # 공원 쪽 벽면: fd 북동쪽, fo 바깥(북서)
NF = Fr(tuple(fa), fd, fo); LNF = float(np.linalg.norm(fb - fa))
SERV = Polygon([NF.uv(-9.5, 5.4), NF.uv(LNF + 13, 5.4), NF.uv(LNF + 13, 11.6), NF.uv(-9.5, 11.6)])                              # 탑 앞을 지나는 찻길
JX = Polygon(a2([(80, 215), (150, 150), (182, 108), (185, 62), (208, 50), (210, 92), (232, 98), (262, 70), (300, 60), (330, 68), (352, 92), (398, 145), (425, 118), (470, 160), (482, 185), (408, 255), (375, 235), (300, 190), (262, 160), (240, 145), (212, 142), (185, 158), (150, 200), (150, 238), (205, 290), (250, 330), (290, 352), (300, 400), (262, 420), (225, 388), (205, 372), (150, 330), (118, 300), (96, 262)])).buffer(0)
JX = unary_union([JX, Polygon(a3([(45, 0), (75, 45), (112, 45), (150, 75), (215, 108), (275, 150), (195, 246), (168, 222), (150, 205), (118, 140), (92, 92), (60, 40), (30, 0)])).buffer(0)]).buffer(.6).buffer(-.6)
ISLE = Polygon(a3([(130, 97), (150, 95), (205, 130), (207, 145), (185, 178), (165, 170), (128, 110)])).buffer(.7).buffer(-.7)
ISLH = Polygon(a2([(255, 112), (285, 82), (312, 78), (335, 95), (400, 150), (410, 172), (385, 188), (350, 178), (300, 148), (278, 138)])).buffer(.8).buffer(-.8)
CAREXIT = LineString(cc([(912, 548), (905, 515), (922, 480), (960, 440), (1000, 398)])).buffer(2.6, cap_style=2)
ENTR = Polygon(ST([(KS - .3, 36.0), (KS + 3.4, 39.5), (-22.0, 38.5), (-14.0, 33.0), (-14.0, 46.0), (-22.0, 47.0), (KS + 3.4, 48.0), (KS - .3, 52.0)]))      # 큰길에서 호텔 쪽으로 드는 길
ROADS_ = unary_union([ENTR, LOOPW, SERV, JX, CAREXIT]).difference(TOWER.buffer(5.0, join_style=2)).buffer(.3).buffer(-.3)
DARK = Polygon(b3([(556, 0), (420, 118), (352, 200), (330, 238), (268, 352), (250, 352), (238, 340), (300, 232), (342, 178), (405, 104), (528, 0)])).buffer(0)      # 어두운 돌길(탑과 컨벤시아 사이)
DARK = unary_union([DARK, LineString([*b3([(541, 0)]), *a3([(255, 262), (345, 188), (400, 130), (470, 62), (520, 20)]), *cc([(1240, 560), (1340, 470)])]).buffer(3.0, cap_style=2), LineString(b3([(254, 346), (196, 440), (120, 560), (60, 660)])).buffer(3.0, cap_style=2)])
PLAZA = Polygon(a1([(300, 150), (330, 145), (400, 178), (493, 222), (546, 172), (586, 118), (604, 86), (640, 96), (560, 206), (520, 262), (478, 345), (430, 352), (300, 318), (283, 340), (175, 235), (160, 226), (180, 225), (235, 275), (295, 280), (330, 235), (325, 180)])).buffer(0).buffer(1.5, join_style=2)
GREY = unary_union([Polygon([b3([(352, 205)])[0], b3([(420, 118)])[0], b3([(556, 0)])[0], a3([(345, 190)])[0], a3([(470, 120)])[0], cc([(1240, 560)])[0], (163, -71), (122, 0), (77, 63), (48, 98), (33, 111), (-45, 192), (-52, 182), b3([(268, 352)])[0], b3([(350, 214)])[0]]).buffer(0), Polygon(b3([(556, 0), (640, 0), (735, -110), (560, 165), (545, 180), (430, 330), (380, 352), (440, 252), (352, 205), (420, 118)])).buffer(0), Polygon(a3([(118, 4), (175, 8), (405, 118), (475, 150), (430, 250), (330, 353), (200, 353), (260, 262), (345, 190), (325, 150), (232, 95), (120, 40)])).buffer(0)]).buffer(.5)
LAWNS = {"tri": Polygon(a1([(330, 205), (370, 222), (345, 258), (325, 245)])), "art": Polygon(a1([(425, 240), (515, 282), (490, 320), (400, 278)])), "bed": Polygon(a1([(545, 170), (580, 185), (545, 240), (512, 220)])),
         "berm": Polygon(ST([(-32.6, -14), (-32.6, 38), (-22.5, 41), (-20.5, 6), (-21.5, -14)])), "west": Polygon(a1([(150, 200), (170, 210), (110, 268), (75, 290), (90, 262)]))}
ART = np.array(a1([(470, 282)])[0])
HEDGES = [Polygon(a2([(186, 160), (208, 146), (404, 268), (396, 306), (372, 304), (178, 190)])), Polygon(a2([(150, 232), (330, 340), (322, 356), (140, 252)])), Polygon(b3([(556, 80), (645, 0), (662, 6), (590, 100)])), Polygon(b3([(466, 198), (546, 100), (562, 112), (500, 218), (474, 218)])), Polygon(a3([(236, 290), (330, 186), (342, 196), (250, 306)]))]
CANOPY = Polygon(a3([(228, 222), (243, 238), (313, 168), (300, 155)])); STEEL = Polygon(b3([(350, 214), (440, 252), (352, 392), (228, 470), (236, 420)]))          # 전기차 충전소 지붕 · 지하로 드는 길 위의 철골 지붕
CONVF = [(-45, 192), (33, 111), (77, 63), (122, 0), (163, -71)]                                                                   # 컨벤시아의 탑 쪽 벽 (남서 → 북동)
CONV = Polygon([*CONVF, (206, -44), (288, 22), (190, 176), (112, 262), (22, 236)]); CHALL = Polygon([*CONVF, (187, -56), (150, 20), (107, 82), (70, 128), (22, 236)])      # 앞쪽 평평한 지붕
LOTTE = Polygon([(-76, 56), (-44, 83), (-33, 73), (-3, 85), (-43, 147), (-67, 203), (-113, 172), (-127, 143), (-146, 111), (-99, 83)]); LYARD = Polygon([(-44, 83), (-33, 73), (-3, 85), (-20, 111)])      # LYARD: 낮은 지붕 위 잔디 마당
SHT = Polygon([(110, -139), (128, -122), (97, -64), (76, -76)]); SHP = Polygon([(122, -118), (160, -99), (116, -47), (97, -64)])      # 쉐라톤 높은 동 · 유리 아래채
BOAT = Polygon([(-80, -106), (-44, -133), (-33, -123), (-63, -91)])
MOUNDP = Polygon(ST([(-101, 3), (-101, -238), (-180, -262), (-180, -40), (-150, 3)])); MH = 3.8                                      # 공원의 돋운 언덕(아래는 주차장)
PENT = Polygon(ST([(-86, 6), (-86, 20), (-126, 17), (-126, 4)])); PGATE = Polygon(ST([(-88, 20.5), (-88, 32), (-150, 40), (-150, 22)]))      # 주차장 들머리 · 공원 들머리 돌길
LAKE = Polygon(ST([(-150, 24), (-128, 34), (-121, 74), (-140, 110), (-178, 120), (-178, 18)]))
def off_road(s0, s1, t0=T0, t1=T1): return band(s0, s1, t0, t1)
class Site:
    def __init__(s, D, R=None):
        s.OUT, s.WALK = OUT, WALK; s.buildings = [b for b in D["buildings"]]; out = Polygon(OUT); s.trees = []
        s.roads = [("trunk", ST([((KN + KS) / 2, T0 - 20), ((KN + KS) / 2, T1 + 20)]), {})]
        cr = [("secondary", ST([(-190, XSW), (140, XSW)]), {}), ("secondary", ST([(-190, XNE), (150, XNE)]), {})]; s.roads += cr
        main = band(KN, KS, T0 - 30, T1 + 30); cross = unary_union([band(-200, 160, t - 15, t + 15) for t in (XSW, XNE)]); s.cross, s.main = cross, main
        blds = unary_union([TOWER, CONV, LOTTE, SHT, SHP, BOAT, STEEL.buffer(-1), CANOPY]); s.nobuild = unary_union([blds.buffer(3), MOUNDP, PENT, ROADS_, PLAZA]); s.solid = unary_union([CONV, LOTTE.difference(LYARD), SHT, SHP, BOAT])
        fr1 = lambda a, b: off_road(a, b)                                          # 남동쪽 보도 띠: 나무·붉은 벽돌 · 자전거길 · 밝은 보도
        side = {"ptree": fr1(KS, KS + 3.4), "pbike": fr1(KS + 3.4, KS + 5.4), "ppave": fr1(KS + 5.4, KS + 11.0)}
        north = {"ptree": fr1(KN - 3.6, KN), "pbike": fr1(KN - 6.4, KN - 3.6), "ppave": fr1(KN - 12.4, KN - 6.4)}
        redin = Polygon(ST([(KS - 3.2, -108), (KS + .5, -70), (KS + .5, -57), (KS - 3.2, -92)]))
        walk1 = Polygon(ST([(KS + 10.8, -20.5), (KS + 10.8, -16.8), (-20.0, -15.4), (-20.0, -18.6)]))                                   # 풀 언덕 옆 오솔길
        lawn = unary_union([*LAWNS.values()]); hed = unary_union(HEDGES)
        s.cz = dict(road=("#5b5f63", "asph2"), ptree=("#a5644e", "bpave"), pbike=("#6d6c69", "asph2"), ppave=("#cdcac1", "slab"), pcream=("#d3c8b4", "slab"), pgrey=("#b3b3ae", "slab"), pdark=("#6f7072", "slab"), plawn=("#86a552", "turf"), pbed=("#7d8a4a", "turf"), pwood=("#b99a72", "wood"), pmound=("#7f9a4c", "turf"), pgate=("#c2bdb2", "slab"), proad=("#5f6366", "asph2"), pwater=("#5f8a8c", "plain"), pcity=("#a9a89f", "slab"))
        z = [("proad", ROADS_.difference(unary_union([ISLW, ISLE, ISLH]))), ("plawn", unary_union([ISLW, ISLE, ISLH])), ("proad", PENT), ("ptree", side["ptree"]), ("pbike", side["pbike"]), ("ptree", north["ptree"]), ("pbike", north["pbike"]), ("pgate", walk1), ("plawn", lawn), ("pgate", PGATE), ("ppave", side["ppave"]), ("ppave", north["ppave"]), ("pmound", MOUNDP), ("pdark", DARK), ("pcream", PLAZA), ("pcream", TOWER.buffer(2.5)), ("pbed", hed), ("pgrey", GREY), ("pwater", LAKE), ("pcity", out)]
        rd = unary_union([main, cross]); done = unary_union([CONV, LOTTE.difference(LYARD), SHT, SHP, BOAT]).buffer(-.4); Z = []
        inlet = unary_union([ROADS_, PENT])
        for k, g in z:
            g = g.buffer(0).difference(done).difference(rd).intersection(out.buffer(20))
            if k in ("ptree", "pbike", "ppave"): g = g.difference(inlet)
            Z.append((k, g)); done = unary_union([done, g.buffer(.01)])
        s.areas = [(k, list(q.exterior.coords)) for k, g in Z for q in polys(g) if q.area > 1]; s.kindmap = {k: k for k in s.cz}; s.Z = Z
        s.clear = unary_union([out]); s.nopole = out.buffer(40); s.forest = None
    def base(s, x, z):
        """송도는 바다를 메운 평평한 땅. 공원의 돋운 언덕만 높아요"""
        x, z = np.asarray(x, float), np.asarray(z, float); d = shapely.distance(MOUNDP.exterior, shapely.points(np.ravel(x), np.ravel(z))).reshape(np.shape(x)); i = shapely.contains_xy(MOUNDP, np.ravel(x), np.ravel(z)).reshape(np.shape(x)); w = shapely.contains_xy(LAKE, np.ravel(x), np.ravel(z)).reshape(np.shape(x))
        return np.where(i & (d > 1.3), MH, np.where(w, -1.1, 0.0))

# ── 그리기 ─────────────────────────────────────────────────────────────────────
INOX, WHITE, DGREY, NAVY, GOLD = PL("#c9ced2"), PL("#f1f2f0"), PL("#4b4f54"), PL("#1f3560"), PL("#c9a35c")
LIME, LIME2, WOOD, WOODD, MARB, MARB2 = M("#e3d8c4", "panel"), M("#d5c8b1", "stone"), M("#a9713f", "wood"), M("#7c4f2b", "wood"), M("#e6d9c2", "slab"), M("#d8c7ab", "slab")
GRAN, KERB, STEELC, FIN = M("#bdb8ad", "stone"), M("#b4b1a8", "stone"), PL("#9aa3a9"), PL("#d6dde1")
def fen(W, a, b, lo, hi): W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(lo, 2), round(hi, 2)])
def pane(k, a, b, y0, y1, al=70, col="#dceaf0", n_=1):
    """비치는 유리 한 장(al: 얼마나 비치는지 0~255)"""
    PN = k.W.PN; c = tagged(hexcol(col), al); PN.quad(V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1]), c)
def kerb(k, g, h=.13, w=.17, col=None, skip=None):
    """마당 가장자리의 경계석"""
    for q in polys(g):
        for rr in [q.exterior, *q.interiors]:
            P = list(rr.simplify(.12).coords)
            for a, b in zip(P, P[1:]):
                if skip is not None and skip.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)): continue
                f, L = k.fr(a, b); f.box(k.D, 0, L, -.02, h, -w / 2, w / 2, col or KERB, skip="d")
def paint(k, P, col="#f0efe9", lift=.035):
    """길바닥 표시"""
    k.flat(P if hasattr(P, "geom_type") else Polygon(P), lift, PL(col), k.D)
def slope_quad(k, A, B, y0, y1, c0, c1, col):
    """아래 변(A→B, y0) 위 변(c0→c1, y1) 사이의 기운 면"""
    k.G.quad(V(A[0], y0, A[1]), V(B[0], y0, B[1]), V(c1[0], y1, c1[1]), V(c0[0], y1, c0[1]), col)
def side(a, b):
    """탑 바닥의 한 변: x 는 바깥에서 볼 때 왼쪽→오른쪽, z 는 바깥"""
    a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
    if TOWER.contains(Point((a + b) / 2 + n)): a, b, t = b, a, -t; n = -n
    return Fr(tuple(a), t, n), float(np.linalg.norm(b - a))
SD = {"nw": side(FOOT[0], FOOT[5]), "w": side(FOOT[5], FOOT[4]), "sw": side(FOOT[4], FOOT[3]), "se": side(FOOT[3], FOOT[2]), "ne": side(FOOT[2], FOOT[1]), "n": side(FOOT[1], FOOT[0])}
LH = PT["LOBBY_H"]; CE, CC = 8.7, 6.5                                         # 로비 천장: 유리벽 쪽 · 가운데 벽 쪽 높이
ENTRY = {"nw": (20.0, 27.0), "sw": (19.5, 26.5), "ne": (26.0, 33.0)}
def hall(nm, w, dep):
    """가운데 벽 속 승강기 복도: 벽면 가운데에서 안으로"""
    f, L = SD[nm]; c = LineString([f.uv(L / 2, 5), f.uv(L / 2, -40)]).intersection(CORE.exterior); c = c if c.geom_type == "Point" else min(c.geoms, key=lambda g: g.distance(Point(f.uv(L / 2, 5)))); g = Fr((c.x, c.y), f.t, f.n); return g, Polygon([g.uv(-w / 2, .5), g.uv(w / 2, .5), g.uv(w / 2, -dep), g.uv(-w / 2, -dep)])
HSW, HSWP = hall("sw", 3.6, 9.0); HNE, HNEP = hall("ne", 3.6, 8.0); CORE2 = CORE.difference(unary_union([HSWP, HNEP]))
DC = np.array(DECK.centroid.coords[0]); DIN = DECK.buffer(-.5, join_style=2); DCORE = Polygon([(DC[0] + dx, DC[1] + dz) for dx, dz in ((-7.5, -4.2), (1.0, -1.6), (6.0, 1.6), (4.4, 5.6), (-.6, 7.2), (-5.2, 2.8))])      # 65층 가운데(승강기·주방)
DLIFT = np.array([DC[0] + .4, DC[1] - 1.8]); LIFT_A = HNE.uv(0, -4.6)
_e = LineString([(DC[0] + 1.0, DC[1] - 1.6), (DC[0] + 6.0, DC[1] + 1.6)]); HD = Fr(_e.interpolate(.5, normalized=True).coords[0], (np.array(_e.coords[1]) - _e.coords[0]) / _e.length); HD = HD if not DCORE.contains(Point(HD.uv(0, 1))) else Fr(tuple(HD.o), -HD.t); HDP = Polygon([HD.uv(-1.7, .3), HD.uv(1.7, .3), HD.uv(1.7, -3.6), HD.uv(-1.7, -3.6)]); LIFT_B = HD.uv(0, -1.4)
def lean(f, L):
    """탑의 기운 유리면 위의 점: (가로 x, 높이 y) → (x, z)"""
    top = [np.array(p) for p in PT["slice_poly"](LH)]; a, b = np.array(f.uv(0, 0)), np.array(f.uv(L, 0)); ta, tb = (min(top, key=lambda q: np.hypot(*(q - p))) for p in (a, b)); return lambda x, y: (a + (b - a) * x / L) * (1 - y / LH) + (ta + (tb - ta) * x / L) * (y / LH)
def tower(k, S):
    G, D, W = k.G, k.D, k.W; X = W.GN; m = PT["m"]; b0 = len(X.p); X.p += list(m.p); X.c += list(m.c); X.i += [b0 + j for j in m.i]      # 12 m 위 탑 몸통: 걸을 일이 없는 먼 조각
    for nm, (f, L) in SD.items():
        lx = lean(f, L); g = ENTRY.get(nm); N = max(1, int(round(L / 2.9))); xs = np.linspace(0, L, N + 1); B = lambda x0, y0, x1, y1, w, h, c, o=0.: D.beam(*[V(q[0] + f.n[0] * o, y, q[1] + f.n[1] * o) for q, y in ((lx(x0, y0), y0), (lx(x1, y1), y1))], w, h, c)
        for x in xs:
            if g and g[0] - .2 < x < g[1] + .2: B(x, 3.5, x, LH - 1.3, .12, .22, FIN)
            else: B(x, 0, x, LH - 1.3, .12, .22, FIN)
        for y in (3.45, 6.6, 9.4): B(0, y, L, y, .1, .13, FIN)
        for x0, x1 in zip(xs, xs[1:]):
            lo = 3.4 if g and g[0] - .5 < (x0 + x1) / 2 < g[1] + .5 else 0
            for ya, yb, al in ((lo, CE, 64), (CE, LH - 1.2, 236)): q = [lx(x0, ya), lx(x1, ya), lx(x1, yb), lx(x0, yb)]; W.PN.quad(*[V(p[0], y, p[1]) for p, y in zip(q, (ya, ya, yb, yb))], tagged(hexcol("#a6cbe0" if al < 200 else "#5f86a3"), al))
        cuts = [0.0, *(g or ()), L]
        for x0, x1 in zip(cuts[::2], cuts[1::2]):
            if x1 - x0 > .3: fen(W, f.uv(x0, 0), f.uv(x1, 0), -.5, 5.0); f.box(D, x0, x1, 0, .24, -.14, .06, GRAN, skip="d")
        if g: door(k, f, *g, "rev")
    lobby(k, S); canopies(k, S); deck(k, S)
def door(k, f, x0, x1, kind):
    """드나드는 곳: 가운데 회전문, 양옆 여닫이. 앞뒤가 트여 있어 걸어서 지나가요"""
    D = k.D; w = (x1 - x0); xm = (x0 + x1) / 2
    for x in (x0, x1): f.box(D, x - .08, x + .08, 0, 3.4, -.3, .3, INOX, skip="d")
    f.box(D, x0, x1, 3.05, 3.4, -.35, .35, INOX, skip=""); q = f.uv(xm, -.2)
    if kind == "rev":                                                          # 한쪽에 세운 회전문(지나다니는 길은 옆 문)
        q = f.uv(x0 + 1.5, -.1); k.cyl(q[0], q[1], 1.35, 1.35, 2.72, 3.05, INOX, n=20, m=D); k.cyl(q[0], q[1], 1.34, 1.34, 0, .06, M("#8b8d8e", "plain"), n=20, m=D)
        A = np.linspace(0, 2 * math.pi, 17); R_ = 1.3; ax = math.atan2(f.n[1], f.n[0])
        for a, b in zip(A, A[1:]):
            if min(abs(math.remainder((a + b) / 2 - ax, 2 * math.pi)), abs(math.remainder((a + b) / 2 - ax - math.pi, 2 * math.pi))) < .55: continue
            pane(k, (q[0] + R_ * math.cos(a), q[1] + R_ * math.sin(a)), (q[0] + R_ * math.cos(b), q[1] + R_ * math.sin(b)), .06, 2.72, 90)
        for j in range(4): a = ax + .5 + j * math.pi / 2; e = (q[0] + 1.22 * math.cos(a), q[1] + 1.22 * math.sin(a)); pane(k, q, e, .1, 2.7, 80); D.beam(V(e[0], .1, e[1]), V(e[0], 2.7, e[1]), .06, .06, INOX)
        k.cyl(q[0], q[1], .05, .05, .06, 2.72, INOX, n=8, m=D); c0, c1 = f.uv(x0 + .1, 0), f.uv(x0 + 2.9, 0); fen(k.W, c0, c1, -.5, 3.0)
def slats(k, P, yf, col, step=.55, w=.12, h=.22, ang=None):
    """나무 살 천장: 다각형 안을 한 방향 살로 채워요"""
    D = k.D; c = np.array(P.centroid.coords[0]); a = ang if ang is not None else 0; t = np.array([math.cos(a), math.sin(a)]); n = np.array([-t[1], t[0]]); R_ = 60
    for s_ in np.arange(-R_, R_, step):
        L = LineString([tuple(c + n * s_ - t * R_), tuple(c + n * s_ + t * R_)]).intersection(P)
        for q in (getattr(L, "geoms", [L])):
            if q.is_empty or q.geom_type != "LineString" or q.length < .5: continue
            (x0, z0), (x1, z1) = q.coords[0], q.coords[-1]; D.beam(V(x0, yf(x0, z0), z0), V(x1, yf(x1, z1), z1), w, h, col)
def lobby(k, S):
    """1층 로비: 연한 돌벽의 가운데 몸통, 유리벽 쪽으로 높아지는 나무 살 천장, 윤나는 대리석 바닥, 승강기 복도"""
    G, D, W = k.G, k.D, k.W; IN = TOWER.buffer(-.15, join_style=2); k.flat(IN.difference(CORE2.buffer(-.2)), .10, MARB, G); ring = IN.difference(CORE)
    for d_ in (1.6, 5.4): decal(k, TOWER.buffer(-d_, join_style=2).difference(TOWER.buffer(-d_ - .28, join_style=2)), MARB2, .118, 4.0)
    dist = lambda x, z: min(1.0, CORE.exterior.distance(Point(x, z)) / 11.0); yc = lambda x, z: CC + (CE - CC) * dist(x, z)
    k.flat(ring, CE + .05, M("#5b3a22", "wood"), D, down=True, hf=None); ang = math.atan2(U_[1], U_[0])
    for nm, (f, L) in SD.items():                                                # 살은 벽면마다 그 벽과 나란히
        pass
    slats(k, ring.buffer(-.1), yc, WOOD, .62, .13, .26, ang)
    for q in polys(CORE2):                                                       # 가운데 돌벽과 판 줄눈
        P = list(q.exterior.coords)
        for a, b in zip(P, P[1:]):
            f, L = k.fr(a, b); f = f if not CORE2.contains(Point(f.uv(L / 2, .2))) else k.fr(b, a)[0]; inn = unary_union([HSWP, HNEP]).buffer(.05).contains(Point(f.uv(L / 2, .1))); h = 3.3 if inn else CE
            f.box(G, 0, L, .0, h, -.3, 0, LIME2 if inn else LIME, skip="dt"); k.joints(f, 0, L, .05, h, 1.35, .9, "#c3b59b", w=.03, z=-.01)
    for H, dep, nms in ((HSW, 9.0, (("12-21", "업무 층"), ("22-33", "업무 층"))), (HNE, 8.0, (("36-64", "호텔"), ("65", "전망대")))):
        P = Polygon([H.uv(-1.8, .0), H.uv(1.8, .0), H.uv(1.8, -dep), H.uv(-1.8, -dep)]); k.flat(P, 3.3, M("#d8cfbf", "stucco"), D, down=True); k.flat(P, .118, MARB2, D); H.box(G, -1.8, 1.8, 3.3, CE, -.3, 0, LIME, skip="t")
        for sx in (-1, 1):
            for j in range(3):
                z = -1.7 - j * 2.3; q0, q1 = H.uv(sx * 1.78, z), H.uv(sx * 1.78, z - 1.3); g = Fr(q0 if sx < 0 else q1, (np.array(q1) - q0) / 1.3 * (1 if sx < 0 else -1), H.t * (-sx)); g.box(D, -.14, 1.44, .05, 2.5, 0, .05, M("#5a4636", "plain"), skip="bd"); g.box(D, 0, .64, .06, 2.32, .04, .075, M("#8b7560", "plain"), skip="bd"); g.box(D, .66, 1.3, .06, 2.32, .04, .075, M("#8b7560", "plain"), skip="bd"); g.box(D, 1.5, 1.6, 1.05, 1.3, 0, .04, INOX, skip="b")
        for sx, (a, b) in zip((-1, 1), nms):                                       # 층 안내판
            x = sx * 3.1; H.box(D, x - .95, x + .95, .3, 3.6, 0, .09, M("#3c3a3b", "plain"), skip="b"); k.letters(H, x, 3.05, .10, 1.7, .62, a, "#3c3a3b", "#f3efe6"); k.letters(H, x, 2.45, .10, 1.5, .34, b, "#3c3a3b", "#d9cfbd"); [H.box(D, x - .7, x + .1 + .22 * ((j * 7) % 3), 1.95 - j * .2, 2.0 - j * .2, .09, .1, PL("#a9a49b"), skip="b") for j in range(7)]
    for x in np.arange(-1.62, 1.63, .81): HSW.box(G, x - .13, x + .13, .05, 1.02, 1.3, 2.9, M("#26282b", "plain"), top=PL("#4a4e52")); HSW.box(D, x - .02, x + .02, .35, .95, 2.0, 2.2, PL("#8fd0e8"), skip="d")      # 개찰구
    f, L = SD["nw"]; q = LineString([f.uv(L / 2, 5), f.uv(L / 2, -40)]).intersection(CORE.exterior); q = min(getattr(q, "geoms", [q]), key=lambda g: g.distance(Point(f.uv(L / 2, 5)))); K_ = Fr((q.x, q.y), f.t, f.n)      # 공원 쪽 벽 앞 안내대
    K_.box(G, -3.4, 3.4, .05, 1.1, 1.7, 2.5, M("#ece6da", "stone"), top=M("#2f3134", "stone")); K_.box(D, -3.3, 3.3, .12, .3, 2.5, 2.53, PL("#2f3134"), skip="b"); [K_.box(D, x - .3, x + .3, 1.1, 1.5, 1.95, 2.0, PL("#23262a"), skip="d") for x in (-2, .4, 2.4)]
    rng = np.random.default_rng(5)
    for cx, cy, rx, ry in ((-2.9, 4.7, .75, .5), (-2.3, 3.7, .3, .55), (-.1, 4.8, .7, .35), (-.1, 3.9, .45, .55), (2.0, 4.8, 1.2, .5), (2.9, 3.6, .4, .28)):      # 벽의 세계 지도: 작은 금속 알로 어림한 대륙
        for _ in range(int(46 * rx * ry * 4)):
            u, v = rng.uniform(-1, 1, 2)
            if u * u + v * v < 1: x, y = cx + round(u * rx / .16) * .16, cy + round(v * ry / .16) * .16; K_.box(D, x - .05, x + .05, y - .05, y + .05, 0, .06, M("#f4efe5", "plain"), skip="b")
    f, L = SD["sw"]; f.box(G, 30.0, 33.2, .05, 2.35, -3.4, -3.1, PL("#1d2024"), top=PL("#1d2024")); f.box(D, 30.15, 33.05, .5, 2.2, -3.1, -3.085, PL("#2f86b8"), skip="b"); k.letters(f, 31.6, 1.35, -3.07, 2.7, 1.2, "송도에 오신 것을 환영합니다", "#2f86b8", "#ffffff")      # 큰 화면
    for nm, xs in (("nw", (6.0, 12.0, 33.0, 41.0)), ("sw", (6.0, 12.0, 38.0)), ("ne", (9.0, 16.0, 40.0)), ("se", (7.0, 27.0))):      # 화분과 긴 의자
        f, L = SD[nm]
        for j, x in enumerate(xs):
            if j % 2 == 0: q = f.uv(x, -1.7); k.cyl(q[0], q[1], .42, .52, .05, .72, M("#e9e4da", "stone"), n=12); [k.beam(V(q[0], .7, q[1]), V(q[0] + .75 * math.cos(a), 1.9 + .35 * (i_ % 3), q[1] + .75 * math.sin(a)), .24, .03, PL("#4f7d3f" if i_ % 2 else "#63934c")) for i_, a in enumerate(np.linspace(0, 2 * math.pi, 10)[:-1])]
            else: f.box(G, x - 1.4, x + 1.4, .05, .46, -2.4, -1.6, M("#4a4d52", "stucco"), top=M("#5d6168", "stucco"))
    for nm, (f, L) in SD.items():                                                # 유리벽 안쪽의 하얀 기운 기둥
        if L < 20: continue
        lx = lean(f, L)
        for x in np.arange(4.3, L - 3, 8.7):
            if nm in ENTRY and ENTRY[nm][0] - 1.0 < x < ENTRY[nm][1] + 1.0: continue
            a, b = lx(x, 0), lx(x + 1.1, CE); G.beam(V(a[0] - f.n[0] * 1.0, .05, a[1] - f.n[1] * 1.0), V(b[0] - f.n[0] * .9, CE, b[1] - f.n[1] * .9), .62, .5, M("#eceae4", "plain"))
def canopies(k, S):
    """들어가는 곳 차양: 공원 쪽은 왼끝이 땅까지 접혀 내려온 하얀 쐐기, 광장 쪽·호텔 쪽은 낮은 유리 상자와 얇은 차양"""
    G, D, W = k.G, k.D, k.W; f, L = SD["nw"]; P = lambda x, y, z: f.p(x, y, z); sf, wt = PL("#8fc3e6"), M("#eef1f2", "plain")
    A, B, C, E_, F_ = P(4.0, 5.2, .1), P(38.0, 3.75, .1), P(1.2, 6.5, 5.0), P(38.6, 3.9, 1.1), P(2.2, 0, 4.6)      # 벽 쪽 왼·오른, 앞 끝 왼(가장 높고 멀리)·오른, 땅에 닿는 발
    up = V(0, .42, 0); G.quad(A + up, B + up, E_ + up, C + up, wt); D.quad(A, C, E_, B, sf); D.quad(C, E_, E_ + up, C + up, wt); D.quad(B, B + up, E_ + up, E_, wt); R = P(4.0, 0, .1); G.tri(A + up, C + up, F_, wt); G.tri(A + up, F_, R, wt); G.tri(C + up, A + up, F_, M("#dfe4e6", "plain")); G.tri(F_, A + up, R, M("#dfe4e6", "plain")); D.beam(F_, C + up, .24, .3, wt)
    fen(W, f.uv(4.0, .1), f.uv(2.2, 4.6), -.5, 3.0)
    for x in np.arange(8, 36, 3.4): y = 5.1 + (3.75 - 5.1) * (x - 4) / 34; z = .8 + 2.6 * (1 - (x - 4) / 34); f.box(D, x - .1, x + .1, y - .03 + .12 * z / 5, y + .02 + .12 * z / 5, z - .1, z + .1, PL("#fff4cf"), skip="t")
    for nm, w, z1 in (("sw", 13.0, 3.6), ("ne", 15.0, 5.0)):
        f, L = SD[nm]; x0, x1 = ENTRY[nm]; xm = (x0 + x1) / 2; a, b = xm - w / 2, xm + w / 2; f.box(G, a, b, 3.75, 4.1, .1, z1, wt, top=M("#dfe4e6", "plain"), skip="b"); f.quad(D, [(a, 3.74, z1), (b, 3.74, z1), (b, 3.74, .1), (a, 3.74, .1)][::-1], sf)
        for x in (a + .5, b - .5): q = f.uv(x, z1 - .5); k.cyl(q[0], q[1], .13, .13, 0, 3.75, INOX, n=10)
        k.letters(f, xm, 3.93, z1 + .02, 5.0 if nm == "sw" else 7.2, .3, "포스코타워-송도" if nm == "sw" else "오크우드 프리미어 인천", "#eef1f2", "#2b3440")
def deck(k, S):
    """65층 전망대: 세 모서리가 뾰족한 방, 기운 기둥, 창가 자리. 준공 때 전망대로 열었고 지금은 식당으로 쓰는 층"""
    G, D, W = k.G, k.D, k.W; y = D65 + .02; H = D65 + 5.3; navy, dark = M("#33465c", "stucco"), M("#3a2c22", "wood"); IN = DECK.buffer(-.1, join_style=2); COR = DCORE.difference(HDP)
    k.flat(IN.difference(COR.buffer(-.2)), y, navy, G); k.flat(IN, H, M("#40342b", "wood"), D, down=True); k.flat(DECK.buffer(.3, join_style=2), D65 - .35, PL("#7a8691"), W.GN, down=True)
    decal(k, unary_union([Point(p).buffer(8.5) for p in list(DECK.simplify(3.2).exterior.coords)[:-1]]).intersection(IN), M("#d9d0c1", "slab"), y + .012, 4.0) if False else k.flat(unary_union([Point(p).buffer(7.5) for p in list(DECK.simplify(3.2).exterior.coords)[:-1]]).intersection(IN.buffer(-.2)), y + .015, M("#d9d0c1", "slab"), D)
    for q in polys(COR):
        P = list(q.exterior.coords)
        for a, b in zip(P, P[1:]):
            f, L = k.fr(a, b); f = f if not COR.contains(Point(f.uv(L / 2, .15))) else k.fr(b, a)[0]; inn = HDP.buffer(.05).contains(Point(f.uv(L / 2, .1))); f.box(G, 0, L, D65, H, -.25, 0, LIME2 if inn else dark, skip="dt")
            if not inn and L > 3: [f.box(D, x, x + .5, D65 + .5, H - .4, 0, .06, PL("#e2b45c"), skip="b") for x in np.arange(.8, L - .8, 1.9)]
    P = Polygon([HD.uv(-1.7, 0), HD.uv(1.7, 0), HD.uv(1.7, -3.6), HD.uv(-1.7, -3.6)]); k.flat(P, D65 + 3.1, M("#d8cfbf", "stucco"), D, down=True); k.flat(P, y + .02, MARB2, D); HD.box(G, -1.7, 1.7, D65 + 3.1, H, -.3, .02, dark, skip="t"); k.letters(HD, 0, D65 + 3.5, .05, 2.6, .5, "65층 전망대", "#3a2c22", "#f2dfae")
    for x0 in (-1.45, .15): HD.box(D, x0, x0 + 1.3, D65 + .04, D65 + 2.4, -3.6, -3.54, M("#8b7560", "plain"), skip="b")
    E = list(DECK.simplify(2.6).exterior.coords)[:-1]; n = len(E); EI = [np.array(p) + (DC - p) * .0 for p in E]
    F = list(DECK.exterior.coords)[:-1]
    for a, b in zip(F, F[1:] + F[:1]):
        f, L = side2(a, b); pane(k, f.uv(0, -.02), f.uv(L, -.02), D65 + .02, D66, 46, "#cfe4ee"); fen(W, f.uv(0, -.45), f.uv(L, -.45), D65 - .5, D65 + 3.0)
        if L < 6: continue
        f.box(D, 0, L, D65 + .02, D65 + .42, -.5, -.05, M("#2f3338", "plain"), skip="d"); f.box(D, 0, L, D66 - .75, H + .02, -.6, -.05, M("#40342b", "wood"), skip="t")
        N = max(1, int(L / 8.6)); st_ = L / N
        for j in range(N):                                                       # 기운 기둥(두 갈래)
            x = st_ * (j + .5)
            for sg in (-1, 1): D.beam(f.p(x, D65, -1.5), f.p(x + sg * 1.9, H, -1.25), .5, .42, dark)
            q = f.uv(x, -1.5); fen(W, f.uv(x - .45, -1.5), f.uv(x + .45, -1.5), D65 - .5, D65 + 2)
        for j in range(N):
            x = st_ * j + (1.9 if j else 3.2)
            if x > L - 3: continue
            q = f.uv(x, -1.75); k.cyl(q[0], q[1], .46, .46, D65 + .72, D65 + .77, M("#e9e2d6", "stone"), n=16, m=D); k.cyl(q[0], q[1], .05, .05, D65, D65 + .72, PL("#3b3e42"), n=8, m=D); k.cyl(q[0], q[1], .26, .24, D65, D65 + .05, PL("#3b3e42"), n=12, m=D)
            for sg in (-1, 1): c = Fr(f.uv(x + sg * .95, -1.75), f.t, f.n); c.box(D, -.27, .27, D65 + .36, D65 + .5, -.27, .27, M("#2c7a86", "stucco"), skip=""); c.box(D, sg * .27 - .05, sg * .27 + .05, D65 + .45, D65 + .92, -.27, .27, M("#2c7a86", "stucco"), skip=""); [c.box(D, u - .02, u + .02, D65, D65 + .36, v - .02, v + .02, PL("#3b3e42"), skip="t") for u in (-.22, .22) for v in (-.22, .22)]
    for nm, p, yw in SCOPES: scope(k, p, yw)
def side2(a, b):
    a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
    if DECK.contains(Point((a + b) / 2 + n * .3)): a, b, t = b, a, -t; n = -n
    return Fr(tuple(a), t, n), float(np.linalg.norm(b - a))
def scope(k, p, yw):
    """동전 없이 보는 망원경"""
    D = k.D; k.cyl(p[0], p[1], .22, .2, D65, D65 + .06, PL("#40464c"), n=12, m=D); k.cyl(p[0], p[1], .06, .05, D65, D65 + 1.15, PL("#5a6168"), n=10, m=D); u = np.array([math.sin(yw), math.cos(yw)]); a, b = np.array(p) - u * .28, np.array(p) + u * .34; D.beam(V(a[0], D65 + 1.3, a[1]), V(b[0], D65 + 1.24, b[1]), .26, .2, PL("#2e6a8a")); D.beam(V(b[0], D65 + 1.24, b[1]), V(*(b + u * .08).tolist()[:1], D65 + 1.23, (b + u * .08)[1]), .3, .24, PL("#22262a"))
_v = list(DECK.simplify(3.2).exterior.coords)[:-1]; _in = lambda p, d: tuple(np.array(p) + (DC - p) / np.linalg.norm(DC - p) * d); _far = lambda q: max(range(len(_v)), key=lambda i: np.dot(np.array(_v[i]) - DC, q))
SCOPES = [(nm, _in(_v[_far(q)], d), math.atan2(*(np.array(_v[_far(q)]) - DC))) for nm, q, d in (("park", (-1, -1), 6.0), ("sea", (-.2, 1), 5.0), ("city", (1, 0), 5.0))]
# ── 둘레 큰 건물 ────────────────────────────────────────────────────────────────
def faces(P):
    """다각형의 벽마다 바깥을 보는 틀"""
    Q = list(P.exterior.coords)
    for a, b in zip(Q, Q[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; n = np.array([-t[1], t[0]])
        if P.contains(Point((a + b) / 2 + n * .3)): a, b, t = b, a, -t; n = -n
        yield Fr(tuple(a), t, n), float(L)
def roof_(k, P, hs, col, m=None):
    """꼭짓점마다 높이가 다른 지붕"""
    H_ = lambda x, z: min(hs, key=lambda q: math.hypot(q[0] - x, q[1] - z))[2]; k.flat(P, 0, col, m or k.G, hf=H_)
def sheraton(k, S):
    G, D, F, W = k.G, k.D, k.F, k.W; H = 91.0; rng = np.random.default_rng(3); gl, dk, fin = M("#5f8fb8", "panel"), M("#39536b", "plain"), PL("#b9cbd8"); X = W.GN
    for f, L in faces(SHT):
        nx, ny = max(1, int(round(L / 1.5))), 22; BL = [hexcol(c) for c in ("#5b8fbe", "#4f82b1", "#6a9cc8", "#5788b4", "#78a7cf")]; dkc = hexcol("#2c3f52")      # 유리 한 장 한 장: 하늘을 비추는 푸른 유리와 드문드문 짙은 창
        for i in range(nx):
            run = 0
            for j in range(ny): run = run - 1 if run > 0 else int(rng.integers(2, 4)) if rng.random() < .035 else 0; x0, x1, y0, y1 = L * i / nx, L * (i + 1) / nx, H * j / ny, H * (j + 1) / ny; f.quad(X, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], dkc if run else BL[int(rng.integers(0, 5))])
        for x in np.arange(0, L + .1, 3.0): f.box(X, x - .05, x + .05, 5, H + 1.2, 0, .12, fin, skip="db")
        for y in np.arange(9.1, H, 4.1): f.box(X, 0, L, y - .1, y + .1, 0, .08, PL("#86a7bf"), skip="b")
    k.flat(SHT, H, M("#8f979c", "stucco"), X); k.slab(SHT.buffer(-4, join_style=2), H, H + 3.6, M("#c9cfd3", "rib"), m=X)
    hs = [(122, -118, 19.5), (160, -99, 12.5), (116, -47, 10.0), (97, -64, 17.0)]; hh = lambda p: min(hs, key=lambda q: math.hypot(q[0] - p[0], q[1] - p[1]))[2]
    for f, L in faces(SHP):
        a, b = f.uv(0, 0), f.uv(L, 0); W.F.quad(a, b, 0, (hh(a), hh(b)), M("#a9c3d0", "panel"), "glass", cw=2.0, ch=4.2, seed=11, sash="silver", n=max(1, int(L / 2)))
        for x in np.arange(0, L + .1, 4.0): y = hh(a) + (hh(b) - hh(a)) * x / L; f.box(X, x - .09, x + .09, 0, y, 0, .28, fin, skip="db")
    roof_(k, SHP.buffer(.6, join_style=2), [(x, z, y + .5) for x, z, y in hs], M("#eef0f0", "panel"), X); roof_(k, SHP, hs, M("#d9dddd", "plain"), X)
    f, L = max(faces(SHT), key=lambda q: -sof(q[0].uv(q[1] / 2, 0)) + tof(q[0].uv(q[1] / 2, 0)) * 0); k.letters(f, L / 2, H - 2.6, .4, 15, 2.6, "쉐라톤 그랜드 인천", "#7f9fb6", "#f4f6f6")
    for f, L in faces(SHT):                                                      # 1층 띠
        f.box(G, 0, L, 4.6, 5.3, 0, 1.4, M("#c9cfd3", "panel"), skip="b")
def lotte(k, S):
    G, D, W = k.G, k.D, k.W; X = W.GN; P = list(LOTTE.exterior.coords)[:-1]; HL = {0: 11.5, 1: 11.0, 2: 6.0, 3: 6.0, 4: 15.0, 5: 19.0, 6: 21.5, 7: 21.5, 8: 20.5, 9: 15.5}; hs = [(*P[i], HL[i]) for i in range(len(P))]; hh = lambda p: min(hs, key=lambda q: math.hypot(q[0] - p[0], q[1] - p[1]))[2]
    bl, wt = M("#aab4bd", "panel"), M("#dfe2e2", "panel"); main = unary_union([LOTTE.difference(LYARD)]); jn = PL("#8c979f")
    for f, L in faces(LOTTE):
        a, b = f.uv(0, 0), f.uv(L, 0); ya, yb = hh(a), hh(b)
        if LYARD.buffer(.5).contains(Point(f.uv(L / 2, 0))): nq = max(1, int(L / 2)); [f.quad(X, [(L * q / nq, 0, 0), (L * (q + 1) / nq, 0, 0), (L * (q + 1) / nq, 5.4, 0), (L * q / nq, 5.4, 0)], hexcol(("#5d7f92", "#6b8da0", "#547588")[q * 5 % 3])) for q in range(nq)]; [f.box(D, L * q / nq - .04, L * q / nq + .04, 0, 5.4, 0, .08, PL("#c9ced0"), skip="db") for q in range(nq + 1)]; f.box(G, 0, L, 5.4, 6.0, -.3, .3, M("#6d7277", "panel"), skip="d"); continue
        c = bl if sof(f.uv(L / 2, 0)) < 20 else wt; W.F.quad(a, b, 0, (ya, yb), c, "plain", seed=2)
        yy = lambda x: ya + (yb - ya) * x / L                                     # 비스듬한 판 줄눈
        for x in np.arange(-24, L + 24, 2.6):
            for sl, st_ in ((1.9, 1), (-6.5, 2)):
                if st_ == 2 and int(round((x + 24) / 2.6)) % 2: continue
                q = []; [q.append((u, y)) for y in np.linspace(.3, 22, 60) for u in [x + y / sl] if .1 < u < L - .1 and y < yy(u) - .15]
                if len(q) > 2: D.beam(f.p(q[0][0], q[0][1], .02), f.p(q[-1][0], q[-1][1], .02), .06, .03, jn)
        f.box(D, 0, L, 0, .5, 0, .06, M("#7c8389", "stone"), skip="b")
    for a_, b_ in ((0, 9),):                                                       # 큰길 쪽 낮은 벽: 붉은 윗선과 넓은 유리
        f = Fr(P[a_], (np.array(P[b_]) - P[a_]) / math.dist(P[a_], P[b_])); f = f if not LOTTE.contains(Point(f.uv(5, 1))) else Fr(P[b_], (np.array(P[a_]) - P[b_]) / math.dist(P[a_], P[b_])); L = math.dist(P[a_], P[b_]); ya, yb = hh(f.uv(0, 0)), hh(f.uv(L, 0)); D.beam(f.p(0, ya, .1), f.p(L, yb, .1), .4, .35, PL("#b5383a")); x0, x1 = L * .22, L * .82
        k.F.quad(f.uv(x0, .06), f.uv(x1, .06), 1.0, 7.4, M("#4f6472", "plain"), "glass", cw=2.2, ch=3.2, seed=5, sash="black", n=int((x1 - x0) / 2.2)); [f.box(D, u0, u1, v0, v1, 0, .3, M("#3d4247", "panel"), skip="b") for u0, u1, v0, v1 in ((x0 - .4, x1 + .4, 7.4, 7.9), (x0 - .4, x1 + .4, .6, 1.0), (x0 - .4, x0, 1.0, 7.4), (x1, x1 + .4, 1.0, 7.4))]
    f, L = next((f, L) for f, L in faces(LOTTE) if Point(f.uv(L / 2, 0)).distance(Point((P[8][0] + P[9][0]) / 2, (P[8][1] + P[9][1]) / 2)) < 2); k.letters(f, L * .5, 13.4, .12, 14, 3.0, "롯데마트", "#aab4bd", "#c8282e")
    f, L = next((f, L) for f, L in faces(LOTTE) if Point(f.uv(L / 2, 0)).distance(Point((P[7][0] + P[8][0]) / 2, (P[7][1] + P[8][1]) / 2)) < 2); k.letters(f, L * .5, 15.0, .12, 12, 2.6, "롯데마트", "#dfe2e2", "#c8282e"); f.box(G, 4, L - 4, 0, 4.6, 0, .5, M("#30353a", "plain"), skip="b"); k.F.quad(f.uv(5, .56), f.uv(L - 5, .56), .2, 4.2, PL("#5d7078"), "glass", cw=2.0, ch=4.0, seed=8, sash="black", n=int((L - 10) / 2))
    roof_(k, main, hs, M("#e3e5e5", "panel"), X); k.flat(LYARD, 6.0, M("#8aa860", "turf"), G); k.slab(Polygon([(-105, 118), (-84, 98), (-62, 122), (-84, 158)]), 14.0, 19.6, M("#b9c0c4", "rib"), m=X)
def convensia(k, S):
    G, D, W = k.G, k.D, k.W; X = W.GN; gr, mt, wh = M("#b9bcbb", "stucco"), M("#cfd3d4", "rib"), M("#e9ebea", "panel"); P = CONVF; H1 = 15.5
    for i, (a, b) in enumerate(zip(P, P[1:])):
        f, L = next((f, L) for f, L in faces(CONV) if Point(f.uv(L / 2, 0)).distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < 1.0); gy = 5.2
        nq = int(L / 2.4); [f.quad(X, [(L * q / nq, 0, -2.4), (L * (q + 1) / nq, 0, -2.4), (L * (q + 1) / nq, gy, -2.4), (L * q / nq, gy, -2.4)], hexcol((("#5d7f92", "#6b8da0", "#547588")[q * 7 % 3]))) for q in range(nq)]; [f.box(X, L * q / nq - .05, L * q / nq + .05, 0, gy, -2.4, -2.28, PL("#c9ced0"), skip="db") for q in range(nq + 1)]; W.F.quad(f.uv(0, 0), f.uv(L, 0), gy, H1, gr if i > 0 else wh, "plain"); f.quad(D, [(0, gy, 0), (L, gy, 0), (L, gy, -2.4), (0, gy, -2.4)][::-1], M("#8c9091", "panel"))
        for y in np.arange(gy + .9, H1, .9): f.box(X, 0, L, y, y + .12, 0, .16, PL("#9fa5a6"), skip="b")
        for x in np.arange(4.8, L, 9.6): q = f.uv(x, -.4); k.cyl(q[0], q[1], .28, .28, 0, gy, wh, n=12)
        fen(W, f.uv(0, -2.4), f.uv(L, -2.4), -1, 8)
        if i == 2: k.letters(f, L * .5, 11.6, .2, 22, 3.0, "송도컨벤시아", "#b9bcbb", "#2f3a44")
    k.flat(CHALL, H1, mt, X); back = CONV.difference(CHALL.buffer(.01)); [W.F.quad(f.uv(0, 0), f.uv(L, 0), 0, 15, wh, "plain") for f, L in faces(CONV) if not any(Point(f.uv(L / 2, 0)).distance(LineString(P)) < 1.0 for _ in (0,))]
    la, lb = LineString([(196, -52), (150, 20), (107, 82), (66, 134)]), LineString([(222, -40), (288, 22), (190, 176), (112, 262)]); n = 14; T = [(np.array(la.interpolate(i / n, normalized=True).coords[0]), np.array(lb.interpolate(i / n, normalized=True).coords[0])) for i in range(n + 1)]
    for i in range(n):                                                          # 접힌 은빛 큰 지붕: 등과 골이 번갈아
        (a0, b0), (a1, b1) = T[i], T[i + 1]; r0, r1 = i % 2, (i + 1) % 2; ya = lambda r: 20.0 if r else 15.6; ym = lambda r: 33.0 if r else 17.5; yb = lambda r: 24.0 if r else 14.0
        for (u0, y0), (u1, y1) in (((0, ya), (.42, ym)), ((.42, ym), (1, yb))): p = lambda a, b, u, y: V(a[0] + (b[0] - a[0]) * u, y, a[1] + (b[1] - a[1]) * u); X.quad(p(a0, b0, u0, y0(r0)), p(a1, b1, u0, y0(r1)), p(a1, b1, u1, y1(r1)), p(a0, b0, u1, y1(r0)), M("#cfd6da" if r0 else "#a9b3ba", "rib"))
def boathouse(k, S):
    G, D, W = k.G, k.D, k.W; ye, gy, wt = M("#d9a93c", "panel"), M("#8f9699", "panel"), M("#dfe3e3", "panel")
    for f, L in faces(BOAT):
        k.wall(f, 0, L, -1.4, 3.3, gy, "glass", cw=2.0, ch=3.3); k.wall(f, 0, L, 3.3, 7.4, ye, z=.15); k.joints(f, 0, L, 3.4, 7.4, 2.4, 1.3, "#b98a28", z=.16)
        for x in np.linspace(.4, L - .4, max(2, int(L / 6))): f.box(G, x - .16, x + .16, 7.4, 11.4, -.5, -.18, wt, skip="d")
        f.box(G, 0, L, 11.2, 12.0, -.6, .3, wt, skip="d"); f.box(D, 0, L, 7.4, 8.5, -.12, -.06, PL("#9fb9c4"), skip="d"); fen(W, f.uv(0, 0), f.uv(L, 0), -2, 12)
    k.flat(BOAT, 7.45, M("#9c7a52", "wood"), G); c = np.array(BOAT.centroid.coords[0]); k.slab(BOAT.buffer(-3.4, join_style=2), 7.45, 10.6, M("#4a5a66", "panel")); k.slab(BOAT.difference(Polygon([tuple(c + (np.array(p) - c) * .45) for p in BOAT.exterior.coords])), 11.6, 12.0, wt, bottom=True)
    f, L = max(faces(BOAT), key=lambda q: sof(q[0].uv(q[1] / 2, 0))); k.letters(f, L * .5, 5.4, .2, 11, 1.5, "이스트 보트하우스", "#d9a93c", "#ffffff")
def parkside(k, S):
    """공원 언덕의 돌 축대, 주차장 들머리, 들머리 천막"""
    G, D, W, hf = k.G, k.D, k.W, k.hf; stn, cap_ = M("#b7b1a4", "ashlar"), M("#cfcabd", "stone")
    A = [(-101, -238), (-101, 3), (-150, 3)]
    for (s0, t0), (s1, t1) in zip(A, A[1:]):
        a, b = np.array(st(s0, t0)), np.array(st(s1, t1)); f = Fr(tuple(a), (b - a) / np.linalg.norm(b - a)); f = f if not MOUNDP.contains(Point(f.uv(5, .6))) else Fr(tuple(b), (a - b) / np.linalg.norm(b - a)); L = float(np.linalg.norm(b - a)); f.box(G, 0, L, -.3, MH + .25, -.5, .12, stn, top=cap_, skip="d"); [f.box(D, x, x + .05, .1, MH, .12, .14, PL("#948e80"), skip="b") for x in np.arange(3, L, 3.0)]; f.box(D, 0, L, MH + .1, MH + .32, -.6, .2, cap_, skip="d"); fen(W, f.uv(0, .1), f.uv(L, .1), -1, 9)
    q = [st(-104.5, t) for t in np.arange(-232, 0, 1.5)]; [bush_mark(G, p[0], MH + .55, p[1], .95, "shrub", .9) for p in q]
    P = Polygon(ST([(-101, 4.6), (-101, 19.4), (-112, 19.0), (-112, 4.8)])); k.slab(P.buffer(.8, join_style=2), 3.6, 4.35, M("#e6e8e6", "panel"), bottom=True); f = Fr(st(-100.1, 4.4), U_, N_); k.letters(f, 7.6, 3.97, .12, 8.5, .5, "센트럴파크 주차장", "#e6e8e6", "#2d5a8a"); f.box(G, 14.6, 15.4, 0, 3.6, -11, 0, stn, skip="d"); f.box(G, -.4, .3, 0, 3.6, -11, 0, stn, skip="d"); f.box(G, 0, 15, 0, 3.6, -11.4, -11, PL("#23262a"), skip="d"); fen(W, f.uv(0, -.2), f.uv(15, -.2), -1, 5)
    for x in (4.9, 9.8): f.box(G, x - .25, x + .25, 0, 3.6, -.9, -.4, M("#c9c5ba", "stone"), skip="d")
    c = np.array(st(-122, 29)); k.cyl(c[0], c[1], .07, .06, 0, 3.4, PL("#e9ebea"), n=8); R_ = [(c[0] + 2.6 * math.cos(a), c[1] + 2.6 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    for i in range(8): a, b = R_[i], R_[(i + 1) % 8]; T = [V(c[0], 4.0, c[1]), V(a[0], 2.9, a[1]), V(b[0], 2.9, b[1])]; G.tri(*T, PL("#f3f4f1")); G.tri(*T[::-1], PL("#dfe2df"))
    for j in range(5): f = Fr(st(-101.6 - j * .9, 21.0 - 0), U_, N_); f.box(G, 0, 1.6, 0, .4 * (4 - j) if j < 4 else .3, -.45, .45, M("#a9a69c", "stone"), skip="d")
def sheds(k, S):
    """전기차 충전소 지붕, 지하로 드는 길 위의 철골 지붕"""
    G, D, W = k.G, k.D, k.W; k.slab(CANOPY, 3.0, 3.22, M("#eef0ef", "panel"), bottom=True)
    for f, L in faces(CANOPY):
        if L < 10: continue
        for x in np.linspace(.5, L - .5, 5): q = f.uv(x, -.4); k.cyl(q[0], q[1], .08, .08, 0, 3.0, INOX, n=8)
    f, L = max((q for q in faces(CANOPY) if q[1] > 10), key=lambda q: -sof(q[0].uv(q[1] / 2, 0))); k.letters(f, L * .5, 3.11, .02, 5.0, .2, "전기차 충전소", "#eef0ef", "#2d7a4a"); [f.box(G, x - .3, x + .3, 0, 1.7, -2.4, -2.0, M("#3a6ea8", "plain"), top=PL("#eceeec")) for x in np.arange(3, L - 1, 4.5)]
    P = list(STEEL.exterior.coords)[:-1]; k.slab(STEEL, 0, .7, M("#8b8d8a", "stucco")); sc = PL("#9aa3a6"); H = 5.0
    for f, L in faces(STEEL):
        n = max(1, int(L / 4)); [f.box(D, L * i / n - .08, L * i / n + .08, .7, H, -.16, 0, sc, skip="d") for i in range(n + 1)]; f.box(D, 0, L, H - .2, H, -.18, .02, sc, skip=""); f.box(D, 0, L, 2.6, 2.7, -.12, 0, sc, skip=""); pane(k, f.uv(0, -.1), f.uv(L, -.1), .7, H - .2, 90, "#9fb6bd"); fen(W, f.uv(0, 0), f.uv(L, 0), -1, 6)
    u = np.array(P[3]) - np.array(P[0]); u /= np.linalg.norm(u); slats(k, STEEL.buffer(-.1), lambda x, z: H + .1, sc, 1.6, .14, .3, math.atan2(u[1], u[0]) + math.pi / 2); slats(k, STEEL.buffer(-.1), lambda x, z: H + .4, sc, 3.4, .16, .3, math.atan2(u[1], u[0]))
# ── 큰길 ───────────────────────────────────────────────────────────────────────
XW_ = {"se": (-19.5, -12.5), "nw": (5.0, 12.5)}; ISL_ = (-21.0, 14.5)                    # 어긋난 건널목 둘과 그 사이 가운데 섬
NATF = [("v", "#1f4ea0", "#ffffff", "#c8322e"), ("v", "#1f7a45", "#ffffff", "#c8322e"), ("h", "#22252a", "#c8322e", "#e8b830"), ("h", "#c8322e", "#ffffff", "#1f4ea0"), ("v", "#1f7a45", "#ffffff", "#e8842a"), ("v", "#22252a", "#e8c030", "#c8322e"), ("h", "#c8322e", "#ffffff", "#c8322e"), ("h", "#e8c030", "#1f4ea0", "#c8322e"), ("h", "#ffffff", "#ffffff", "#c8322e"), ("v", "#1f4ea0", "#e8c030", "#c8322e"), ("h", "#ffffff", "#1f4ea0", "#c8322e"), ("h", "#c8322e", "#c8322e", "#ffffff")]
def boulevard(k, S):
    """컨벤시아대로: 차선, 노란 빗금 가운데 띠와 깃발, 가운데 섬, 건널목"""
    D, G, W = k.D, k.G, k.W; wh, yl = "#eeeeea", "#d9b23c"; dash = lambda s, a, b, st_=8.0, ln=3.2, w=.13, c=wh: [paint(k, band(s - w / 2, s + w / 2, t, min(t + ln, b)), c) for t in np.arange(a, b, st_)]; line = lambda s, a, b, w=.14, c=wh: paint(k, band(s - w / 2, s + w / 2, a, b), c)
    a, b = XSW + 22, XNE - 22
    for i in range(1, 4): dash(K1 + 3.33 * i, a, b)
    for i in range(1, 6): dash(K0 - 3.25 * i, a, b)
    for s_ in (K0 - .05, K1 + .05): line(s_, a, ISL_[0], c=yl); line(s_, ISL_[1], b, c=yl)
    line(KS - .55, a, b, c=yl); line(KN + .55, a, b, c=yl)
    for t in np.arange(a, b, 3.0):
        if ISL_[0] - 3 < t < ISL_[1] + 1: continue
        P = Polygon(ST([(K0 + .1, t), (K1 - .1, t + 2.6), (K1 - .1, t + 2.75), (K0 + .1, t + .15)])); paint(k, P, yl)
    isl = band(K0 + .2, K1 - .2, *ISL_); k.slab(isl, 0, .13, M("#c6c2b8", "slab"), top=M("#cbc7bd", "slab")); f0 = lambda s, t: Fr(st(s, t), U_, N_)
    for nm, (s0, s1) in (("se", (K1, KS)), ("nw", (KN, K0))):
        t0, t1 = XW_[nm]; [paint(k, band(x, x + .5, t0, t1), wh) for x in np.arange(s0 + .7, s1 - .6, 1.0)]; paint(k, band(s0 + .3, s1 - .3, t1 + .3, t1 + 2.2) if nm == "nw" else band(s0 + .3, s1 - .3, t1 + .3, t1 + 2.0), "#a3483c"); sx = t0 - 3 if nm == "nw" else t0 - 3; paint(k, band(s0 + .3, s1 - .3, t0 - 3.2, t0 - 2.8), wh)
    for s_, t0, t1 in ((K1 - .45, -12.0, 13.5), (K0 + .45, -20.0, 4.0)):              # 섬 울타리
        for t in np.arange(t0, t1 + .1, 2.1): f = f0(s_, t); f.box(G, -.06, .06, .1, 1.1, -.06, .06, PL("#4a4038"), skip="d")
        f = f0(s_, t0); [f.box(D, 0, 2.1 * int((t1 - t0) / 2.1), y, y + .07, -.025, .025, PL("#5a4e44"), skip="") for y in (.38, .68, .98)]; fen(W, f.uv(0, 0), f.uv(t1 - t0, 0), -1, 2)
    for s_, t0, t1 in ((K1 - 1.5, *XW_["se"]), (K0 + 1.5, *XW_["nw"])): paint(k, band(s_ - .3, s_ + .3, t0, t1), "#d9b030", .145)
    sm = (K0 + K1) / 2; rng = np.random.default_rng(8)
    for i, t in enumerate([*np.arange(-206, -28, 17.0), *np.arange(26, 168, 17.0)]):       # 깃대와 여러 나라 국기
        x, z = st(sm, t); k.cyl(x, z, .3, .3, 0, .18, M("#b9b6ac", "stone"), n=10); k.cyl(x, z, .075, .05, .15, 10.2, PL("#e3e6e7"), n=8); k.cyl(x, z, .09, .09, 10.2, 10.36, PL("#d6b45c"), n=8); d, *cs = NATF[i % len(NATF)]; dr = np.array([.86, .51]); dr = dr / np.linalg.norm(dr); q = lambda u, v: V(x + dr[0] * u + dr[1] * .16 * math.sin(u * 2.6), 10.0 - v - .10 * u, z + dr[1] * u - dr[0] * .16 * math.sin(u * 2.6)); Lf, Hf = 2.4, 1.55
        for j, c in enumerate(cs):
            for u in range(4):
                if d == "v": ua, ub = Lf * (j + u / 4) / 3 + .08, Lf * (j + (u + 1) / 4) / 3 + .08; va, vb = 0, Hf
                else: ua, ub = Lf * u / 4 + .08, Lf * (u + 1) / 4 + .08; va, vb = Hf * j / 3, Hf * (j + 1) / 3
                Q = [q(ua, vb), q(ub, vb), q(ub, va), q(ua, va)]; D.quad(*Q, PL(c)); D.quad(*Q[::-1], PL(c))
        f = f0(sm, t + 8.4)                                                         # 깃발 사이 안내판
        for e in (-.62, .62): f.box(D, e - .5, e + .5, .7, 2.5, -.05, .05, PL("#eef2f1"), skip=""); f.box(D, e - .46, e + .46, 1.9, 2.44, -.06, .06, PL("#2d8a92"), skip=""); f.box(G, e - .03, e + .03, 0, .7, -.03, .03, PL("#7d868a"), skip="d")
    # 네거리 건널목 · 정지선
    for tc in (XSW, XNE):
        for sg in (-1, 1): t0 = tc + sg * 17; [paint(k, band(x, x + .5, min(t0, t0 + sg * 5), max(t0, t0 + sg * 5)), wh) for s0, s1 in ((KN, K0), (K1, KS)) for x in np.arange(s0 + .7, s1 - .6, 1.0)]
        for s0, s1 in ((KN - 8, KN - 3), (KS + 3, KS + 8)): [paint(k, band(s0, s1, t, t + .5), wh) for t in np.arange(tc - 13, tc + 13, 1.0)]
    f = f0(0, 0); [k.letters(Fr(st(s_, t), N_ * sg, U_ * -sg), 0, 0, 0, .01, .01, "", wh, wh) for s_, t, sg in ()]
def street(k, S):
    """가로수·낮은 울타리·가로등·신호등·정류소·표지"""
    D, G, W = k.D, k.G, k.W; TR = S.trees; rng = np.random.default_rng(12); free = lambda p, g: not any(q.contains(Point(p)) for q in g); inl = [ENTR.buffer(2.2), LOOPW.buffer(1.6), PENT.buffer(2), PGATE.buffer(1), S.cross.buffer(6), CAREXIT.buffer(1)]
    def row(s_, t0, t1, step, kind, h, dy=0., jit=.5, hold=()):
        for t in np.arange(t0, t1, step):
            p = st(s_ + rng.uniform(-.2, .2), t + rng.uniform(-jit, jit))
            if free(p, inl) and not any(a < t < b for a, b in hold): TR.append((p[0], dy, p[1], h * rng.uniform(.88, 1.12), kind))
    row(KS + 1.6, -212, 168, 7.4, "zelkova", 6.4, hold=((-23, -9), (-110, -58))); row(KS + 2.0, -106, -60, 7.4, "zelkova", 6.0); row(KS + 11.9, -205, -92, 7.8, "zelkova", 6.2); row(KS + 10.6, -12, 34, 8.2, "zelkova", 6.2); row(KS + 11.6, 58, 165, 7.6, "zelkova", 6.4); row(KS + 15.5, 60, 150, 6.8, "pine", 7.5)
    row(KN - 1.7, -212, 168, 7.4, "zelkova", 6.2, hold=((2, 34),)); row(KN - 7.6, -212, 2, 8.0, "zelkova", 5.8); row(KN - 8.4, 42, 165, 8.0, "zelkova", 5.8)
    for t in np.arange(-226, -4, 5.2):                                             # 언덕 위 나무
        for s_ in (-108, -115, -124): p = st(s_ + rng.uniform(-2, 2), t + rng.uniform(-2, 2)); TR.append((p[0], MH, p[1], rng.uniform(5.2, 7.6), ("pine", "zelkova", "pine", "cherry")[int(rng.integers(0, 4))]))
    for t in np.arange(74, 168, 6.5):
        for s_ in (-108, -118, -130): p = st(s_ + rng.uniform(-2, 2), t + rng.uniform(-2, 2)); LAKE.contains(Point(p)) or TR.append((p[0], 0, p[1], rng.uniform(6, 8.5), "pine" if rng.random() < .6 else "zelkova"))
    # 연석 옆 낮은 울타리
    for s_, hold in ((KS + 1.4, ((-23, -9), (-108, -56), (33, 54), (54, 62), (-176, -166))), (KN - 1.4, ((2, 36), (36, 46)))):
        for t in np.arange(-210, 168, 1.0):
            p = st(s_, t)
            if any(a < t < b for a, b in hold) or not free(p, inl) or (int(t + 300) % 31) < 3: continue
            bush_mark(G, p[0], .42, p[1], .68, "shrub", .85)
    for g in HEDGES[2:]: BD.hedge(k, g, 1.25, 1.15)
    for g in HEDGES[:2]:                                                          # 산책길 양옆의 우거진 나무 띠
        r = g.minimum_rotated_rectangle; q = list(r.exterior.coords); e = sorted(((math.dist(q[i], q[i + 1]), i) for i in range(4)))[-1][1]; a, b, c = np.array(q[e]), np.array(q[e + 1]), np.array(q[(e + 2) % 4]); L, w = np.linalg.norm(b - a), np.linalg.norm(c - b)
        for u in np.arange(1.5, L - 1, 3.6):
            for v in ((.5,) if w < 7 else (.28, .74)): p = a + (b - a) * u / L + (c - b) * v; g.contains(Point(p)) and TR.append((p[0], 0, p[1], rng.uniform(4.6, 5.8), "zelkova"))
    for nm, ks in (("tri", 5),): [TR.append((*(lambda p: (p.x, 0, p.y))(LAWNS[nm].centroid), 6.0, "zelkova"))]
    for g, n_, kd in ((ISLW, 9, "zelkova"), (ISLH, 10, "cherry")):
        b = g.bounds; m_ = 0
        while m_ < n_:
            p = (rng.uniform(b[0], b[2]), rng.uniform(b[1], b[3]))
            if g.buffer(-1.6).contains(Point(p)): TR.append((p[0], .15, p[1], rng.uniform(4.6, 6.4), kd if m_ % 3 else "pine")); m_ += 1
    b = LAWNS["bed"]; [bush_mark(G, x, .4, z, .8, ("azalea", "shrub")[(i + j) % 2], .9) for i, x in enumerate(np.arange(b.bounds[0], b.bounds[2], 1.25)) for j, z in enumerate(np.arange(b.bounds[1], b.bounds[3], 1.25)) if b.buffer(-.4).contains(Point(x, z))]
    # 가로등 · 신호등
    for t in np.arange(-200, 170, 33.0):
        for s_, sg in ((KS + .9, -1), (KN - .9, 1)):
            p = st(s_, t)
            if free(p, inl) and not any(a < t < b for a, b in ((-23, -9), (3, 14))): W.street_lamp(p[0], p[1], .05, math.atan2(-N_[1] * sg, N_[0] * sg), h=9.4, arm=2.6, col="#9aa2a6", low="#7a4a38" if s_ > -50 else None)
    for (s_, t), fc, arm in (((KS + 1.0, -11.2), U_, -N_), ((KN - 1.0, 4.0), -U_, N_)): p = st(s_, t); W.signal(p[0], p[1], .05, fc, arm, L=7.5, name="컨벤시아대로")
    for tc, sg in ((XSW, 1), (XNE, -1)):
        for s_, fs, am in ((KS + 2.0, -1, -N_), (KN - 2.0, 1, N_)): p = st(s_, tc + sg * 15.5); W.signal(p[0], p[1], .05, U_ * fs, am, L=8.0, name=None)
    for s_, t, n_, nm in ((KS + 3.4, 58.0, -N_, "포스코타워.쉐라톤호텔"), (KS + 3.4, -171.0, -N_, "송도컨벤시아"), (KN - 3.4, 41.0, N_, "센트럴파크")):
        p = st(s_, t); tt = np.array([n_[1], -n_[0]]); W.bus_stop(p[0], p[1], .05, tt, n_, nm)
def plaza(k, S):
    """탑 둘레 광장: 이름돌, 긴 의자, 조형물 자리, 차 돌림 표시, 정류장 표시"""
    D, G, W = k.D, k.G, k.W; kerb(k, ROADS_, .13, .18, skip=S.main.buffer(.8)); 
    f = Fr(st(-33.2, -29.0), -U_, -N_)
    f.box(G, -2.9, 2.9, 0, .35, -.5, .5, GRAN, skip="d"); f.box(G, -2.7, 2.7, .35, 1.75, -.22, .22, M("#223a66", "plain"), skip="d"); [k.letters(g_, 0, 1.05, .235, 4.9, .62, "포스코인터내셔널", "#223a66", "#f3f5f7") for g_ in (f, Fr(tuple(f.o), -f.t, -f.n))]; fen(W, f.uv(-2.9, 0), f.uv(2.9, 0), -1, 3)
    # 조형물 자리: 실제 작품 대신 둥근 받침과 낮은 돌만
    k.cyl(ART[0], ART[1], 2.7, 2.6, 0, .32, M("#dcd9d1", "stone"), n=28); k.cyl(ART[0], ART[1], 1.1, .9, .32, 1.0, M("#c9c5bb", "stone"), n=20); fen(W, (ART[0] - 1.6, ART[1]), (ART[0] + 1.6, ART[1]), -1, 3); fen(W, (ART[0], ART[1] - 1.6), (ART[0], ART[1] + 1.6), -1, 3)
    wd = M("#9a6f45", "wood"); ch = lambda c, u, L=2.4: [Fr(c, u).box(G, -L / 2, L / 2, .42, .5, a, a + .16, wd, skip="") for a in (-.27, -.08, .11)] + [Fr(c, u).box(G, e - .12, e + .12, 0, .42, -.24, .24, GRAN, skip="d") for e in (-L / 2 + .3, L / 2 - .3)] + [fen(W, Fr(c, u).uv(-L / 2, 0), Fr(c, u).uv(L / 2, 0), -1, 1.2)]
    pr = np.array(a3([(150, 30)])[0]), np.array(a3([(400, 135)])[0]); u = (pr[1] - pr[0]) / np.linalg.norm(pr[1] - pr[0]); v = np.array([-u[1], u[0]]); Lp = float(np.linalg.norm(pr[1] - pr[0]))
    for x in np.arange(6, Lp - 4, 7.2):                                            # 호텔 앞 산책길의 의자
        for e in (-2.1, 2.1): ch(tuple(pr[0] + u * x + v * e), u)
    for p, q_ in (((560, 215), (600, 160)), ((620, 135), (660, 80))): c = np.array(a1([p])[0]); q2 = np.array(a1([q_])[0]); w = (q2 - c) / np.linalg.norm(q2 - c); ch(tuple(c + w * 2 + np.array([-w[1], w[0]]) * 7.5), w); ch(tuple(c + w * 8 + np.array([-w[1], w[0]]) * 7.5), w)
    for g, st_ in ((PLAZA.difference(unary_union([ROADS_, *LAWNS.values(), TOWER.buffer(.3), LOTTE.buffer(.3)])), 5.6), (GREY.difference(unary_union([ROADS_, DARK, *HEDGES, CANOPY, CONV.buffer(.3), STEEL.buffer(.4)])), 7.0)):
        for u_ in (SD["sw"][0].t, SD["sw"][0].n):                                      # 큰 판 줄눈
            u_ = np.array(u_); v_ = np.array([-u_[1], u_[0]]); c0 = np.array(g.centroid.coords[0])
            for s_ in np.arange(-90, 90, st_):
                L = LineString([tuple(c0 + v_ * s_ - u_ * 120), tuple(c0 + v_ * s_ + u_ * 120)]).intersection(g.buffer(-.2))
                for q in getattr(L, "geoms", [L]):
                    if q.geom_type == "LineString" and q.length > 1.2: k.flat(q.buffer(.05, cap_style=2), .022, PL("#a89f8d" if st_ < 6 else "#94948e"), D)
    # 찻길 표시: 차 돌림 길 가운데 점선, 노란 빗금, 장애인 주차칸, 세워 둔 차
    for P, w in ((a1([(150, 176), (190, 186), (228, 168), (262, 128), (292, 100)]), .14), (a1([(290, 160), (315, 196), (316, 235), (300, 265), (262, 268), (228, 255), (198, 226), (168, 196)]), .14)):
        l = LineString(P); [paint(k, LineString([l.interpolate(t), l.interpolate(min(t + 2, l.length))]).buffer(w / 2, cap_style=2)) for t in np.arange(1, l.length - 2, 4.2)]
    for P in (a3([(66, 62), (80, 44), (118, 74), (100, 88)]), a2([(195, 128), (212, 112), (238, 112), (240, 128)])):
        g = Polygon(P); c = np.array(g.centroid.coords[0]); [paint(k, q.buffer(.12, cap_style=2), "#d9b23c") for s_ in np.arange(-8, 8, 1.0) for L in [LineString([tuple(c + np.array([s_ - 9, 9])), tuple(c + np.array([s_ + 9, -9]))]).intersection(g)] for q in getattr(L, "geoms", [L]) if q.geom_type == "LineString" and q.length > .3]
    A0, A1 = np.array(a3([(200, 228)])[0]), np.array(a3([(262, 160)])[0]); u = (A1 - A0) / np.linalg.norm(A1 - A0); v = np.array([-u[1], u[0]]); v = v if v @ (np.array(ISLE.centroid.coords[0]) - A0) > 0 else -v
    for i in range(9): c = A0 + u * i * 2.6; paint(k, LineString([tuple(c), tuple(c + v * 5.0)]).buffer(.07, cap_style=2))
    for i, c_ in ((1, "#e8e8e4"), (3, "#2b2e33"), (4, "#b9bdc0"), (6, "#23406b")): c = A0 + u * (i + .5) * 2.6 + v * 2.5; W.car(c[0], .02, c[1], math.atan2(-v[1], v[0]), "suv" if i % 2 else "sedan", c_)
    for p in a3([(150, 60), (120, 178)]): W.car(p[0], .02, p[1], 1.2, "sedan", "#8f9499") if False else None
def hills():
    """먼 산: 문학산 줄기와 청량산(자리는 지도, 높이는 알려진 값)"""
    H = lambda lon, lat, w, d, h, a: [round((lon - 126.64423) * 88402), round((37.38939 - lat) * 110950), w, h, d, a]
    return [H(126.6774, 37.4310, 1150, 420, 205, .15), H(126.6560, 37.4180, 460, 380, 155, .5), H(126.7010, 37.4260, 760, 400, 150, .2)]
# ── 먼 풍경: 65층에서 내려다보는 송도 ──────────────────────────────────────────────
L6 = lambda P: [((x - 947) * 10.11, (y - 377) * 10.11) for x, y in P]
def far(k, S):
    X = k.W.GN; near = Polygon(OUT).buffer(-1.0); sea, land, grn, wat, rd = M("#7f9aa3", "plain"), M("#a3a397", "plain"), M("#6f8a50", "plain"), M("#5f7f88", "plain"), M("#77797b", "plain")
    sea = M("#6f93a0", "plain"); land = M("#a3a69b", "plain"); tre = M("#5f7a48", "plain"); LAND = Polygon(L6([(480, -120), (520, 60), (600, 72), (635, 70), (635, 272), (619, 282), (619, 326), (635, 366), (635, 396), (680, 462), (692, 482), (780, 555), (905, 655), (1030, 760), (1150, 850), (1290, 760), (1335, 700), (1390, 610), (1424, 520), (1424, 480), (1412, 452), (1290, 420), (1330, 392), (1500, 440), (1800, 520), (1800, -120)])).buffer(0)
    MUD = Polygon(L6([(1424, 480), (1412, 452), (1290, 420), (1330, 392), (1800, 470), (1800, 1000), (1200, 1000), (1290, 760), (1390, 610)])).buffer(0)
    W1 = Polygon(L6([(765, 205), (778, 225), (800, 300), (790, 330), (775, 345), (770, 370), (735, 395), (712, 385), (712, 350), (738, 300), (752, 240)])).buffer(0); W2 = Polygon(L6([(945, 180), (960, 183), (1000, 225), (1050, 268), (1100, 330), (1140, 352), (1200, 382), (1282, 400), (1278, 416), (1190, 396), (1130, 366), (1088, 340), (1040, 280), (990, 235)])).buffer(0); W3 = Polygon(L6([(1195, 300), (1235, 310), (1318, 372), (1300, 392), (1240, 378), (1185, 345)])).buffer(0); W4 = Polygon(L6([(855, 60), (880, 70), (880, 100), (915, 140), (925, 170), (880, 150), (850, 130)])).buffer(0)
    OS = json.load(open(os.path.join(HERE, "ref", "central-park-osm.json"), encoding="utf-8"))["elements"]; q = lambda e: [((p["lon"] - 126.64423) * 88402., (37.38939 - p["lat"]) * 110950.) for p in e["geometry"]]; w_ = dict(secondary=24, primary=26, tertiary=14, residential=8, secondary_link=8); PK, WT, RD = [], [], []
    for e in OS:
        t = e.get("tags", {})
        if e["type"] != "way" or "geometry" not in e or len(e["geometry"]) < 2: continue
        g = q(e)
        if t.get("leisure") in ("park", "garden", "golf_course") or t.get("landuse") in ("meadow", "greenfield") or t.get("natural") == "grassland": len(g) > 3 and PK.append(Polygon(g).buffer(0))
        elif t.get("natural") == "water": len(g) > 3 and WT.append(Polygon(g).buffer(0))
        elif t.get("highway") in w_: RD.append(LineString(g).buffer(w_[t["highway"]] / 2, cap_style=2, join_style=2))
    for e in OS:                                                                 # 여러 조각으로 된 공원·호수
        if e["type"] == "relation" and "members" in e:
            from shapely.ops import polygonize, linemerge
            L = [LineString([((p["lon"] - 126.64423) * 88402., (37.38939 - p["lat"]) * 110950.) for p in m["geometry"]]) for m in e["members"] if m.get("geometry") and m.get("role") != "inner"]; G_ = list(polygonize(unary_union(L))); (WT if e["tags"].get("natural") == "water" else PK).extend(G_)
    PK, WT, RD = unary_union(PK).buffer(0), unary_union([*WT, W1, W2, W3, W4]).buffer(0), unary_union(RD).buffer(0); PK = unary_union([PK, Polygon(L6([(690, 470), (745, 418), (775, 430), (830, 520), (800, 555), (780, 552)]))]).buffer(0)
    SEA = sbox(-9000, -7000, 9000, 9000); y = -.42; cut = lambda g: g.difference(near)
    LD = LAND.difference(WT); k.flat(cut(SEA.difference(LAND).difference(MUD)), -1.3, sea, X); k.flat(cut(MUD.difference(LAND)), -1.0, M("#8d8a80", "plain"), X); R2 = RD.intersection(LD).difference(WT); TB = R2.buffer(7, join_style=2).difference(R2).intersection(LD); G2 = PK.intersection(LD).difference(R2); G3 = TB.difference(G2); k.flat(cut(LD.difference(unary_union([R2, G2, G3]))).simplify(.6), y, land, X); k.flat(cut(G3).simplify(.6), y, tre, X); k.flat(cut(G2).simplify(.8), y, grn, X); k.flat(cut(R2).simplify(.5), y, rd, X); k.flat(cut(WT), -.9, wat, X)
    B = L6([(1010, 180), (945, 158), (860, 147), (750, 150), (640, 181), (520, 200), (420, 186), (330, 150), (240, 95), (150, 40)]); l = LineString(B); U = [np.array(l.interpolate(t).coords[0]) for t in np.arange(0, l.length, 160)]; hB = lambda t: 8 + 66 * math.exp(-((t - 5600) / 1500) ** 2)      # 인천대교: 가운데가 높은 다리와 두 주탑
    for i, (a, b) in enumerate(zip(U, U[1:])):
        ya, yb = hB(i * 160), hB((i + 1) * 160); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * 16; X.quad(V(*a[:1] - n[:1], ya, a[1] - n[1]), V(b[0] - n[0], yb, b[1] - n[1]), V(b[0] + n[0], yb, b[1] + n[1]), V(a[0] + n[0], ya, a[1] + n[1]), PL("#8f969a"))
        for sg in (-1, 1): X.quad(V(a[0] + n[0] * sg, ya - 4, a[1] + n[1] * sg), V(b[0] + n[0] * sg, yb - 4, b[1] + n[1] * sg), V(b[0] + n[0] * sg, yb + 1, b[1] + n[1] * sg), V(a[0] + n[0] * sg, ya + 1, a[1] + n[1] * sg), PL("#a9b0b4"))
        if i % 2 == 0 and ya < 66: Fr(tuple(a), tuple(d)).box(X, -3, 3, -1, ya - 3, -12, 12, PL("#9aa1a4"), skip="dt")
    for t in (5200, 6000):
        c, d = np.array(l.interpolate(t).coords[0]), np.array(l.interpolate(t + 5).coords[0]); d = (d - c) / 5; n = np.array([-d[1], d[0]])
        for sg in (-1, 1): X.beam(V(c[0] + n[0] * 26 * sg, -1, c[1] + n[1] * 26 * sg), V(c[0] + n[0] * 5 * sg, 160, c[1] + n[1] * 5 * sg), 9, 9, PL("#d9dddf"))
        X.beam(V(c[0], 155, c[1]), V(c[0], 238, c[1]), 11, 11, PL("#d9dddf"))
        for sg in (-1, 1):
            for j in range(1, 9): e = np.array(l.interpolate(t + sg * j * 46).coords[0]); X.beam(V(c[0], 235 - j * 6, c[1]), V(e[0], hB(t + sg * j * 46), e[1]), .9, .9, PL("#c9cdd0"))
def post(W, hf, S, zone):
    k = Kit(W, hf); print('높이', [round(float(hf(*p)), 3) for p in (FC, st(-36, 0), st(-60, 40), SD['sw'][0].uv(20, 9))]); tower(k, S); sheraton(k, S); lotte(k, S); convensia(k, S); boathouse(k, S); parkside(k, S); sheds(k, S); boulevard(k, S); street(k, S); plaza(k, S); far(k, S)
    ok = unary_union([TOWER.buffer(1.5), SHT, SHP, LOTTE, CONV, BOAT, CANOPY, STEEL, S.main, S.cross, ROADS_, DARK]); S.trees = [t for t in S.trees if not ok.contains(Point(t[0], t[2])) and Polygon(OUT).contains(Point(t[0], t[2]))]
    return k
