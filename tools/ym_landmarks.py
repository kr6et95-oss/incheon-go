"""연무당 옛터와 강화산성 서문(강화읍) 걸어 보기 장면: 서문(첨화루)과 산을 타고 오르는 성벽, 큰 느티나무 축대, 연무당 옛터 비석 마당,
석수문과 동락천, 서문삼거리. make_town.py yeonmudang 이 불러요. (AI 생성 아님, 2026-12-27)

자리: 국토교통부 건물 자료 + 공개 지도의 길 모양 + 거리 사진 여러 장에서 같은 점을 바라본 방향을 이어 구한 자리(어림 1~2 m).
겉모습·높이: 거리 사진(2023·2025년)을 눈으로 보고 적은 기록(사진은 들어 있지 않아요). 석수문 크기(길이 18.2 m·너비 4.7 m)는 국가유산 해설문.
강화읍은 위성사진이 흐려 산비탈 높이와 나무 자리는 거리 사진에서 읽은 어림이에요.
좌표 = 강화읍 장면과 같은 자(원점 126.4848, 37.7494; x 동쪽 m, z 남쪽 m).
"""
import json, math, os
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from glbkit import Mesh, bush_mark
from townkit import V, M, Fr, PL, ring_cw, shade
import bd_landmarks as BD
from bd_landmarks import sstep, polys, Kit, decal
HERE = BD.HERE; SX, SZ = 4.3, 3.8                                                     # 거리 사진 자리 → 건물 자료에 맞춘 밀림
S2 = lambda P: [(x + SX, z + SZ) for x, z in P]; s2 = lambda x, z: (x + SX, z + SZ)
OUT = [(-850, 52), (-772, 8), (-700, -4), (-628, 4), (-560, 40), (-548, 170), (-556, 262), (-632, 322), (-764, 336), (-852, 296)]
WALK = [(-822, 92), (-758, 48), (-690, 30), (-632, 36), (-580, 72), (-568, 168), (-576, 246), (-640, 302), (-756, 312), (-822, 276)]
# ── 서문 자리 ────────────────────────────────────────────────────────────────────
C = np.array(s2(-693.1, 144.45)); T_ = np.array([-.31, .951]); T_ /= np.linalg.norm(T_); NE = np.array([T_[1], -T_[0]])      # T_ 남쪽(성벽 방향), NE 성 안쪽(동)
GF = Fr(tuple(C), -T_, NE); g_ = lambda s, e: tuple(C + T_ * s + NE * e)               # GF: x = 북쪽, z = 성 안쪽
W2, DP, HG, AW, AH = 7.2, 3.1, 4.4, 1.55, 1.55                                        # 문대: 반너비, 반두께, 높이, 무지개문 반너비·곧은 벽
# 성벽 바깥 면의 선(남 → 북)과 걷는 길 높이·바깥 땅 높이
WN = [g_(-W2, -DP)] + S2([(-688.5, 131.0), (-676.4, 124.0), (-668.5, 115.5), (-662.5, 106.5), (-660.2, 92.0), (-657.0, 72.0), (-653.0, 48.0), (-650.5, 22.0), (-650.0, -14.0)])
HWN, HON = [4.4, 4.9, 6.4, 7.9, 9.9, 13.3, 17.0, 21.6, 26.4, 30.0], [.5, 1.0, 2.4, 3.4, 4.8, 8.4, 12.2, 17.0, 22.0, 25.6]
WS = [g_(W2, -DP)] + S2([(-700.6, 158.0), (-702.0, 166.8)]); HWS = [4.4, 3.8, 3.3]
MOUND = Polygon(S2([(-699.8, 157.6), (-694.4, 158.8), (-695.0, 166.8), (-702.0, 167.0), (-700.6, 158.0)])).buffer(0); HM = 2.55      # 느티나무 축대
WG = np.array(s2(-727.1, 221.1)); TG = np.array([-.276, .961]); NG = np.array([TG[1], -TG[0]]); wg = lambda s, e: tuple(WG + TG * s + NG * e)      # 석수문 가운데, 성벽 방향(남), 성 안쪽(동)
WA = S2([(-717.5, 193.4), (-720.6, 205.0)]) + [wg(-9.1, -2.35)]; HWA = [2.7, 2.5, 2.3]      # 길 건너 남쪽 성벽 → 석수문
WB = [wg(9.1, -2.35)] + S2([(-740.0, 253.0), (-751.2, 276.1), (-766.0, 306.0), (-782.0, 338.0)]); HWB = [2.3, 2.3, 2.5, 2.8, 3.2]
L_N, L_S, L_A, L_B = (LineString(p) for p in (WN, WS, WA, WB)); HWG = 2.2
EASTP = Polygon([*WN, (-640, -400), (400, -400), (400, 600), (WS[-1][0], 600), WS[-1], WS[1]]); shapely.prepare(EASTP)      # 성벽 안쪽(동)
EASTS = Polygon([*WA, *WB, (400, 400), (400, 190)]); shapely.prepare(EASTS)
def along(P, H): u = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(P), axis=0).T))]; return lambda v: np.interp(v, u, H)
hN, oN, hS, hA, hB = along(WN, HWN), along(WN, HON), along(WS, HWS), along(WA, HWA), along(WB, HWB)
# ── 길·물길·마당 ─────────────────────────────────────────────────────────────────
MAIN = S2([(-868, 24), (-836, 53), (-812, 75), (-792, 93), (-778, 106), (-758, 124), (-746, 137), (-733, 152.5), (-722.5, 165), (-712, 174.2), (-699.4, 178.8), (-684, 182), (-669, 184), (-650, 186.2), (-622, 185), (-590, 180.6), (-559, 172), (-527, 163), (-483, 150)])
GOBI = S2([(-734, 165), (-746, 171.5), (-761, 177), (-790, 186), (-815, 196), (-843, 206), (-872, 212)]); B498 = S2([(-735.5, 149.5), (-727.6, 139.4), (-711, 118), (-702, 105), (-692, 88), (-682, 66), (-672, 40), (-666, 10), (-664, -24)]); B470 = S2([(-664, 184.4), (-664, 172), (-664, 152), (-644, 151), (-616, 147), (-584, 139), (-562, 133), (-537, 133)])
STR = LineString(S2([(-868, 252), (-821, 241), (-789, 229), (-757, 221.5), (-741, 217.5), (-727.1, 221.1), (-712, 225.2), (-701, 226.6), (-675, 231.6), (-631, 233.6), (-602, 230), (-573, 218.5), (-545, 200), (-524, 176)]))      # 동락천
RED = LineString(S2([(-731.5, 234.6), (-722, 235.4), (-701, 239.0), (-675, 244.6), (-631, 246.6), (-606, 243.6), (-580, 232.4), (-552, 214), (-527, 191), (-508, 168)]))      # 물길 남쪽 붉은 길
STONE = np.array(s2(-683.0, 208.4)); SF = Fr(tuple(STONE), (-.985, -.174), (.174, -.985)); STAGE = Polygon([SF.uv(-5, -3), SF.uv(5, -3), SF.uv(5, 3), SF.uv(-5, 3)])      # 비석 마당. SF.n = 찻길 쪽(북)
LOT = Polygon(S2([(-795, 190.5), (-765, 183), (-748, 178.6), (-731, 183.4), (-725.5, 189), (-729, 204), (-733, 210), (-752, 210.5), (-795, 211)]))      # 공영주차장
GYM = sbox(-702.4, 279.4, -661.0, 307.0); GFRONT = sbox(-694.0, 270.4, -664.0, 279.6); EXP = Polygon([(-656.7, 264.6), (-611.7, 264.0), (-611.7, 289.8), (-629.7, 289.8)])
class Site:
    def __init__(s, D, R=None):
        s.OUT, s.WALK = OUT, WALK; s.buildings = D["buildings"]; P2 = lambda q: [tuple(p) for p in q]
        s.roads = [("secondary", P2(MAIN), {}), ("tertiary", P2(GOBI), {}), ("residential", P2(B498), {}), ("residential", P2(B470), {})]
        out = Polygon(OUT); main = LineString(MAIN); hw = 7.0
        gate = Polygon([g_(-W2, -DP), g_(W2 + 6.8, -DP), g_(W2 + 6.8, DP), g_(-W2 - 3.6, DP), g_(-W2, DP)]).buffer(.05)
        body = unary_union([L_N.buffer(2.3, cap_style=2, single_sided=True), L_S.buffer(2.3, cap_style=2), L_A.buffer(1.2, cap_style=2), L_B.buffer(1.2, cap_style=2)])
        s.gate, s.body = gate, body; s.nobuild = unary_union([gate.buffer(2), L_N.buffer(6), GYM, GFRONT, EXP, STAGE]); s.solid = unary_union([GYM, GFRONT, EXP])
        path = unary_union([LineString([g_(0, -DP - .3), s2(-703.5, 139.6), s2(-711.0, 135.0), s2(-716.4, 131.4)]).buffer(1.7, cap_style=2), LineString([g_(0, DP + .3), s2(-686.5, 150.0), s2(-686.8, 160.0), s2(-689.0, 170.6)]).buffer(1.6, cap_style=2)])
        side_n = main.buffer(hw + 3.6, cap_style=2, single_sided=True)
        red = RED.buffer(2.7, cap_style=2); yard = Polygon(S2([(-642.5, 206.0), (-634.0, 201.4), (-618.0, 200.8), (-606.0, 204.6), (-603.0, 212.0), (-612.0, 218.6), (-630.0, 220.0), (-641.0, 215.0)]))
        fy = Polygon(S2([(-722, 239), (-701, 242.2), (-664, 247.6), (-631, 249.8), (-610, 247), (-608, 262), (-612, 262), (-660, 263), (-664, 267), (-700, 268), (-726, 262), (-740, 262)])); isl = Polygon(S2([(-766, 175), (-754, 144), (-728, 158), (-733, 170)]))
        lawn = unary_union([Polygon(S2([(-701, 166), (-712, 160), (-722, 149), (-726.5, 143.5), (-710, 120.5), (-698, 103), (-686, 80), (-676, 56), (-664, 28), (-650, 10), (-653, 50), (-660, 92), (-668, 115), (-690, 131)])), Polygon(S2([(-696, 171), (-668.6, 175), (-667.4, 150), (-667.4, 136), (-656, 136), (-640, 122), (-600, 104), (-580, 92), (-570, 40), (-648, 0), (-656, 90), (-676, 124), (-692, 136), (-693, 158)])),
            Polygon(S2([(-716, 192), (-700, 187.6), (-676, 191.4), (-650, 193.4), (-622, 192.4), (-590, 189.4), (-566, 183), (-560, 192), (-580, 212), (-604, 223), (-631, 226), (-675, 224), (-712, 217.5), (-722, 213)]))])
        lawn = unary_union([lawn, gate.buffer(5), MOUND.buffer(4.5), L_N.buffer(9), L_A.buffer(6), L_B.buffer(5)]).buffer(.6).buffer(-.6)
        s.cz = dict(side=("#b9735c", "bpave"), slawn=("#7f9f4a", "turf"), spath=("#b99e78", "stucco"), sredw=("#a95f4e", "asph2"), syard=("#565a5e", "asph2"), sbrick=("#b6735c", "bpave"), sbank=("#8a9a54", "turf"), slotp=("#77797a", "asph2"), sgrass=("#8ca457", "turf"), sbed=("#8b8468", "stucco"), sstrip=("#7f9f4a", "turf"))
        SL = ((LineString([g_(-5.4, -DP), *WN]), 1), (L_A, -1), (L_B, -1)); sb = lambda L, sg, d: L.buffer(sg * d, cap_style=2, single_sided=True); cutw = STR.buffer(9)      # 성벽 몸속의 띠: 안팎 땅 높이가 여기서만 바뀌게
        strip_ = unary_union([sb(L, sg, 1.45).difference(sb(L, sg, .4)) for L, sg in SL]).difference(cutw); strip2 = unary_union([sb(L, sg, 3.1).difference(sb(L, sg, 1.45)) for L, sg in SL]).difference(cutw)
        z = [("sstrip", strip_), ("sstrip", strip2), ("spath", path), ("sbrick", isl), ("syard", yard), ("sredw", red), ("slotp", LOT), ("sbrick", fy), ("sbed", STR.buffer(3.0, cap_style=2)), ("sbank", STR.buffer(8.4, cap_style=2)), ("slawn", lawn), ("sgrass", Polygon(S2([(-800, 212), (-752, 212), (-736, 211), (-745, 236), (-762, 270), (-800, 330), (-860, 300), (-860, 262)])))]
        rd = unary_union([main.buffer(hw + 3.1, cap_style=2), LineString(GOBI).buffer(5.9, cap_style=2), LineString(B498).buffer(3.0, cap_style=2), LineString(B470).buffer(3.0, cap_style=2)]); done = unary_union([gate.buffer(-.4), MOUND, STAGE.buffer(-.2)]); Z = []
        for k, g in z:
            g = g.buffer(0).difference(done).difference(rd if k not in ("spath",) else main.buffer(hw, cap_style=2)).intersection(out.buffer(20)); Z.append((k, g)); done = unary_union([done, g.buffer(.01)])
        s.areas = [(k, list(q.exterior.coords)) for k, g in Z for q in polys(g) if q.area > 1]; s.kindmap = {k: k for k in s.cz}; s.lawn, s.lot, s.yard, s.path, s.fy, s.red, s.isl = Z[10][1], LOT, yard, path, fy, red, isl
        s.clear = unary_union([gate.buffer(1), body.buffer(1), STAGE.buffer(1), MOUND.buffer(1), STR.buffer(8.6, cap_style=2), red, yard, fy, LOT, s.lawn]); s.nopole = unary_union([s.clear, gate.buffer(12), main.buffer(12)]); s.forest = unary_union([Polygon(S2([(-640, 118), (-596, 100), (-560, 92), (-540, 40), (-560, -10), (-648, -20), (-652, 60), (-655, 96)]))]).difference(body.buffer(3))
    def base(s, x, z):
        """평평한 길과 들판, 북쪽은 산비탈. 성벽 안쪽은 흙을 돋워 성벽 위 길 높이까지 올라가고, 바깥쪽은 낮아요. 물길은 둑 사이로 패어 있어요"""
        x, z = np.asarray(x, float), np.asarray(z, float); sh = np.shape(x); x, z = np.atleast_1d(x).ravel(), np.atleast_1d(z).ravel(); r = s._base(x, z); return r.reshape(sh) if sh else r[0]
    def _base(s, x, z):
        P = shapely.points(x, z); X, Z = x - SX, z - SZ
        lane = np.interp(Z, [-40, 20, 60, 90, 111, 127, 135, 150], [16, 11.0, 7.0, 4.2, 2.2, .75, .3, .0]); west = lane * sstep(-764, -728, X) + np.interp(Z, [-40, 40, 106, 150], [6., 3.2, .8, 0.]) * (1 - sstep(-764, -728, X))
        hill = .30 * 3.0 * np.logaddexp(0, (131 - Z) / 3.0) * np.interp(X, [-660, -640, -590, -540], [1.0, 1.0, .62, .5]); hill = np.minimum(hill, 30)
        dN = shapely.distance(P, L_N); uN = shapely.line_locate_point(L_N, P); east = shapely.contains(EASTP, P) & np.where(uN < .01, (x - C[0]) * NE[0] + (z - C[1]) * NE[1] > -DP + .9, dN > .9)
        ein = np.maximum(np.minimum(hill, hN(uN) + np.maximum(0, dN - 2.6) * .8), hN(uN) - np.maximum(0, dN - 2.8) * .50 - .16 * (1 - sstep(1.8, 3.0, dN))); fadeS = sstep(141.5, 136.0, Z)                     # 문대 옆에서는 비탈이 끝나요
        ein = np.where(Z > 128, np.maximum(hill, (ein - hill) * fadeS + hill), ein); wout = np.maximum(west * 0 + np.where(X < -700, west, np.minimum(west, oN(uN))), oN(uN) - np.maximum(0, dN - .5) * .16); wout = np.where(Z > 140, west, wout)
        h = np.where(east, ein, wout); h = np.where(Z > 150, np.where(Z > 158, 0, h * sstep(158, 150, Z)), h)
        for L, hw, m in ((L_A, hA, 1), (L_B, hB, 1)):                          # 남쪽 성벽: 안쪽(동)만 흙 비탈
            d = shapely.distance(P, L); u = shapely.line_locate_point(L, P); inn = shapely.contains(EASTS, P) & (d > .9); sl = np.maximum(0, hw(u) - np.maximum(0, d - 2.6) * .36 - .14 * (1 - sstep(1.8, 3.0, d))) * np.where(inn, 1, 0); cut = sstep(194.0, 194.7, Z) if L is L_A else 1.; h = np.maximum(h, sl * cut)
        ds = np.maximum(0, shapely.distance(P, STR) - 3.7 * sstep(15, 6, np.hypot(x - WG[0], z - WG[1]))); bank = sstep(7.6, 2.5, ds); h = np.where(ds < 9.5, h * sstep(6.4, 9.5, ds), h) - 2.3 * bank; df = Z > 238
        return h
    def h(s, x, z): return float(s.base(np.array([x]), np.array([z]))[0])
RUB, ASH, ASHL, CAP, BRD, RUBD = M("#b5ad9d", "rubble"), M("#c3baa6", "ashlar"), M("#cbc2ae", "ashlar"), M("#cdc6b6", "stone"), M("#77716a", "brick"), M("#a39b8b", "rubble")
def fen(W, a, b, lo, hi): W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(lo, 2), round(hi, 2)])
def parapet(k, f, L, y0, y1, z0, z1, col, step=3.4, h=1.05, drop=.6, holes=True):
    """여장: 한 타씩 끊어 쌓은 낮은 담. 비탈에서는 한 타마다 층이 져요. y0 → y1 = 밑바닥 높이"""
    n = max(1, int(round(L / step)))
    for i in range(n):
        a, b = L * i / n + (.12 if i else 0), L * (i + 1) / n - .12; y = y0 + (y1 - y0) * (i + .5) / n; lo = min(y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n) - drop; top = y + h
        f.box(k.G, a, b, lo, top, z0, z1, col, skip="d"); f.box(k.G, a - .05, b + .05, top, top + .13, z0 - .09, z1 + .09, CAP)
        if holes:
            for u in (.28, .72) if b - a > 2.2 else (.5,):
                x = a + (b - a) * u; [f.box(k.D, x - .13, x + .13, y + .32, y + .66, zz - .012, zz + .012, PL("#2b2a28"), skip="") for zz in (z0 - .004, z1 + .004)]
def citywall(k, P, hw, ho, inside, brick=None, thick=2.2):
    """돌 성벽 한 줄: 바깥은 막돌로 쌓은 높은 면, 위에는 여장, 안쪽은 흙 비탈로 이어지는 걷는 길. 꺾이는 자리에서도 틈이 없게 이어진 점으로 짜요"""
    W, G = k.W, k.G; l = LineString(P); vs = [0.] + [l.project(Point(p)) for p in P[1:-1]] + [l.length]; us = []
    for a, b in zip(vs, vs[1:]): n = max(1, int(round((b - a) / 3.4))); us += [a + (b - a) * i / n for i in range(n)]
    us.append(l.length); pt = [np.array(l.interpolate(u).coords[0]) for u in us]; nv = []
    for i in range(len(pt)):
        t0 = pt[i] - pt[i - 1] if i else pt[1] - pt[0]; t1 = pt[i + 1] - pt[i] if i < len(pt) - 1 else t0; t0, t1 = t0 / np.linalg.norm(t0), t1 / np.linalg.norm(t1); t = (t0 + t1) / np.linalg.norm(t0 + t1); n = np.array([-t[1], t[0]]); n = n if n @ (np.array(inside(*pt[i])) - pt[i]) > 0 else -n; nv.append(n / max(.6, float(t @ t0)))
    q = lambda i, e, y: V(pt[i][0] + nv[i][0] * e, y, pt[i][1] + nv[i][1] * e); xy = lambda i, e: (pt[i][0] + nv[i][0] * e, pt[i][1] + nv[i][1] * e)
    def quad(Q, c, up=None, out=None):
        n_ = np.cross(Q[1] - Q[0], Q[3] - Q[0]); ok = n_[1] > 0 if up else n_ @ V(out[0], 0, out[1]) > 0; G.quad(*(Q if ok else Q[::-1]), c)
    for i in range(len(pt) - 1):
        y0, y1, b0, b1 = float(hw(us[i])), float(hw(us[i + 1])), float(ho(us[i])), float(ho(us[i + 1])); o = -nv[i]
        quad([q(i, 0, b0 - 1.2), q(i + 1, 0, b1 - 1.2), q(i + 1, .16, y1), q(i, .16, y0)], RUB, out=o); quad([q(i, .1, y0 + .03), q(i + 1, .1, y1 + .03), q(i + 1, thick, y1 + .03), q(i, thick, y0 + .03)], M("#a99f85", "stucco"), up=True); quad([q(i, thick, y0 - 1.6), q(i + 1, thick, y1 - 1.6), q(i + 1, thick, y1 + .03), q(i, thick, y0 + .03)], RUBD, out=nv[i])
        quad([q(i, -.05, y0), q(i + 1, -.05, y1), q(i + 1, -.05, y1 + .16), q(i, -.05, y0 + .16)], CAP, out=o); fen(W, xy(i, .15), xy(i + 1, .15), min(y0, y1) - 9, max(y0, y1) + 2.2); L = float(np.linalg.norm(pt[i + 1] - pt[i])); parapet(k, Fr(tuple(pt[i]), (pt[i + 1] - pt[i]) / L, nv[i] / np.linalg.norm(nv[i])), L, y0, y1, .05, .55, brick or M("#b9b1a1", "ashlar"))
        if abs(y1 - y0) < .22: W.raster.append(([xy(i, .6), xy(i + 1, .6), xy(i + 1, thick), xy(i, thick)], (y0 + y1) / 2))
def gate(k, S):
    """서문: 무지개문이 난 돌 문대, 남쪽 돌계단, 전돌 여장, 세 칸 누각 첨화루"""
    import hanok_kit as HK
    W, G, D, hf = k.W, k.G, k.D, k.hf; f = GF; y = .05; yt = y + HG; lo = -1.0
    for sg in (-1, 1): f.box(G, *sorted((sg * AW, sg * W2)), lo, yt, -DP, DP, ASHL if True else ASH, top=M("#b3aa95", "stone"), skip="d")
    A = [(AW * math.cos(v), AH + AW * math.sin(v)) for v in np.linspace(0, math.pi, 15)]
    for (x0, h0), (x1, h1) in zip(A[:-1], A[1:]):
        for zz, sg in ((DP, 1), (-DP, -1)):
            q = [f.p(x0, y + h0, zz), f.p(x1, y + h1, zz), f.p(x1, yt, zz), f.p(x0, yt, zz)]; G.quad(*(q[::-1] if sg > 0 else q), ASHL)
            r0, r1, z2 = 1.0, 1.28, zz + sg * .06; g = lambda x, h_, r: f.p(x * r, y + AH + (h_ - AH) * r, z2); q = [g(x0, h0, r0), g(x1, h1, r0), g(x1, h1, r1), g(x0, h0, r1)]; G.quad(*(q[::-1] if sg > 0 else q), CAP); e = [f.p(x0 * r1, y + AH + (h0 - AH) * r1, zz), f.p(x1 * r1, y + AH + (h1 - AH) * r1, zz), q[2], q[3]]; G.quad(*e, CAP); G.quad(*e[::-1], CAP)
        q = [f.p(x0, y + h0, -DP), f.p(x0, y + h0, DP), f.p(x1, y + h1, DP), f.p(x1, y + h1, -DP)]; G.quad(*q, RUBD)
    for sg in (-1, 1): q = [f.p(sg * (AW - .002), lo, -DP), f.p(sg * (AW - .002), lo, DP), f.p(sg * (AW - .002), y + AH, DP), f.p(sg * (AW - .002), y + AH, -DP)]; G.quad(*q, ASH); G.quad(*q[::-1], ASH)
    f.box(G, -AW, AW, yt - .03, yt, -DP, DP, M("#b3aa95", "stone"), skip="d"); q = [f.p(-AW, y + .0, DP + .35), f.p(AW, y + .0, DP + .35), f.p(AW, y + .06, -DP - .5), f.p(-AW, y + .06, -DP - .5)]; G.quad(*(q if np.cross(q[1] - q[0], q[3] - q[0])[1] > 0 else q[::-1]), M("#b7ad98", "slab"))
    [f.box(G, -W2 - .03, W2 + .03, yt - .16, yt + .02, *zz, CAP, skip="d") for zz in ((DP - .05, DP + .1), (-DP - .1, -DP + .05))]
    for sg in (-1, 1): fd = Fr(f.uv(sg * (AW - .12), -.2), NE * -1, -(-T_) * sg); fd.box(D, 0.05, 1.5, y + .06, y + 2.5, -.05, .05, M("#5e3a2a", "wood"), skip=""); [fd.box(D, .05, 1.5, y + v, y + v + .1, -.07, .07, PL("#34373a"), skip="") for v in (.4, 1.2, 2.0)]
    # 여장(전돌): 서쪽은 문대 끝까지, 동쪽은 계단 머리만 비워요
    parapet(k, Fr(f.uv(-W2, -DP), f.t, f.n), 2 * W2, yt, yt, .05, .5, BRD, step=2.9, drop=.02); parapet(k, Fr(f.uv(-W2 + .0, DP), f.t, f.n), 2 * W2, yt, yt, -.5, -.05, BRD, step=2.9, drop=.02)
    fen(W, f.uv(-W2, -DP + .3), f.uv(W2, -DP + .3), -2, yt + 3); fen(W, f.uv(-W2, DP - .3), f.uv(W2, DP - .3), yt - 1.4, yt + 3)
    for sg in (-1, 1): fen(W, f.uv(sg * AW, -DP), f.uv(sg * AW, DP), -2, yt - 1.2); fen(W, f.uv(sg * AW, DP), f.uv(sg * W2, DP), -2, yt - 1.2); fen(W, f.uv(sg * AW, -DP), f.uv(sg * W2, -DP), -2, yt - 1.2)
    # 남쪽 계단: 문대 남쪽 끝에서 안쪽 면을 따라 내려와요(문대보다 1.5 m 튀어나온 옆막이)
    n = 26; run = .27; za, zb = DP - 2.3, DP - .28; s0 = W2
    for i in range(n): h1 = yt - HG * i / n; a = s0 + run * i; q = [g_(a, za), g_(a + run, za), g_(a + run, zb), g_(a, zb)]; f.box(G, -a - run, -a, lo, h1 - HG / n * (1 if i else 0) if False else h1 - HG / n, za, zb, M("#bdb5a3", "stone"), skip="d"); W.raster.append((q, h1 - HG / n))
    e = s0 + run * n
    for zz, w in ((zb, .28), (za - .3, .3)):
        q = [(-s0, yt + .35), (-e - .3, y + .45), (-e - .3, lo), (-s0, lo)]; Q0, Q1 = [f.p(a, h, zz) for a, h in q], [f.p(a, h, zz + w) for a, h in q]; G.quad(*Q0, ASHL); G.quad(*Q0[::-1], ASHL); G.quad(*Q1, ASHL); G.quad(*Q1[::-1], ASHL); G.quad(Q0[0], Q1[0], Q1[1], Q0[1], CAP); G.quad(*[Q0[0], Q1[0], Q1[1], Q0[1]][::-1], CAP); G.quad(Q0[1], Q1[1], Q1[2], Q0[2], ASHL); G.quad(*[Q0[1], Q1[1], Q1[2], Q0[2]][::-1], ASHL); fen(W, f.uv(-s0, zz + w / 2), f.uv(-e - .3, zz + w / 2), -2, yt + 2)
    # 북쪽: 문대에서 비탈로 내려가는 옆막이와 비탈 밑 축대
    q = [f.p(W2, yt - .1, DP - .02), f.p(W2 + 3.8, y + 2.1, DP - .02), f.p(W2 + 3.8, lo, DP - .02), f.p(W2, lo, DP - .02)]; G.quad(*q, ASHL); G.quad(*q[::-1], ASHL)
    r = [f.uv(W2 + 3.8, DP - .02), s2(-684.0, 133.4), s2(-680.6, 131.6)]
    for a, b in zip(r, r[1:]): a, b = np.array(a), np.array(b); L = float(np.linalg.norm(b - a)); g = Fr(tuple(a), (b - a) / L); g.box(G, 0, L, lo, y + 2.1, -.25, .25, ASH, top=CAP, skip="d"); fen(W, a, b, -2, y + 2.6)
    # 누각: 세 칸 × 두 칸, 겹처마 팔작지붕. 기둥 사이에 붉은 널벽과 노란 가운데 널
    h = Mesh(); xs, zs = (-4.8, -1.6, 1.6, 4.8), (-1.75, 0, 1.75); HK.hall(h, xs, zs, .12, 2.75, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", E=1.55, base=.1, baseout=.28, steps=(), steps_back=())
    rd, yl, fr_ = M("#96382c", "hwood"), M("#d2a03c", "hwood"), M("#6e2a22", "wood"); b_ = lambda x0, x1, y0, y1, z0, z1, c: h.box(((x0 + x1) / 2, y0, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), c)
    for zz in (-1.75, 1.75):
        for i in range(3):
            a, b = xs[i] + .17, xs[i + 1] - .17; w = (b - a) / 3
            for j in range(3): c = yl if (i == 1 and j == 1) or (i != 1 and j == 0 and zz > 0) else rd; b_(a + w * j + .03, a + w * (j + 1) - .03, .3, 1.42, zz - .04, zz + .04, c)
            b_(a, b, 1.42, 1.54, zz - .07, zz + .07, fr_); b_(a, b, .2, .32, zz - .07, zz + .07, fr_)
    for xx in (4.8,): b_(xx - .04, xx + .04, .3, 1.42, .17, 1.58, rd); b_(xx - .07, xx + .07, 1.42, 1.54, .17, 1.58, fr_)
    yaw = math.atan2(f.t[1], f.t[0]); yaw = yaw if NE @ np.array([-math.sin(yaw), math.cos(yaw)]) > 0 else yaw + math.pi; HK.put(G, h, C[0], yt, C[1], yaw)
    W.sign(f, 0, yt + 2.72, 2.02, 1.7, .55, "첨화루", ("#1e2226", "#f3efe4")); W.sign(f, 0, yt + 2.72, -2.02, 1.7, .55, "첨화루", ("#1e2226", "#f3efe4"), back=True)
    for zz in (-1.75, 1.75): fen(W, f.uv(-4.8, zz), f.uv(4.8, zz), yt - .6, yt + 3)
    for xx in (4.8,): fen(W, f.uv(xx, .1), f.uv(xx, 1.75), yt - .6, yt + 3)
    W.raster.append(([f.uv(-5.1, -2.0), f.uv(5.1, -2.0), f.uv(5.1, 2.0), f.uv(-5.1, 2.0)], yt + .12)); W.raster.append(([f.uv(-W2, -DP + .5), f.uv(W2, -DP + .5), f.uv(W2, DP - .5), f.uv(-W2, DP - .5)], yt))
def flags(k, P, cols=("#7a4b8a", "#2f7a5a", "#b8453a", "#3f6fb0", "#caa23c")):
    """성벽 위에 줄지어 꽂은 군기"""
    for i, (x, z, y) in enumerate(P):
        k.cyl(x, z, .035, .025, y, y + 4.4, PL("#5b4a3a"), n=6, m=k.D); c = PL(cols[i % len(cols)]); a = np.array([.6, .25]); Q = [V(x, y + 4.2, z), V(x + a[0] * .5, y + 3.5, z + a[1] * .5), V(x + a[0] * .15, y + 2.3, z + a[1] * .15), V(x, y + 2.7, z)]; k.D.quad(*Q, c); k.D.quad(*Q[::-1], c)
def mound(k, S):
    """길가 축대: 반듯한 돌로 쌓은 흙단 위의 큰 느티나무"""
    G, W = k.G, k.W; r = ring_cw(MOUND); n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]; f, L = k.fr(a, b)
        if L < .3 or L_S.distance(Point((np.array(a) + np.array(b)) / 2)) < .35: continue      # 성벽과 붙은 쪽은 성벽이 가려요
        q = [f.p(0, -.8, .22), f.p(L, -.8, .22), f.p(L, HM, 0), f.p(0, HM, 0)]; G.quad(*q, ASH); G.quad(*q[::-1], ASH); f.box(G, -.05, L + .05, HM, HM + .16, -.3, .06, CAP); fen(W, a, b, -2, HM + 2)
    k.flat(MOUND.buffer(-.1), HM + .1, M("#7f9f4a", "turf"))
def stone(k, S):
    """연무당 옛터 비석: 낮은 돌단 두 겹 위의 가로로 긴 화강석. 북쪽(찻길)을 봐요"""
    G, D, W, hf = k.G, k.D, k.W, k.hf; f = SF; y = max(hf(*p) for p in [f.uv(a, b) for a in (-5, 0, 5) for b in (-3, 0, 3)]); lt, gr = M("#d6d2c6", "slab"), M("#dedad0", "stone")
    f.box(G, -5, 5, y - .6, y + .3, -3, 3, M("#cbc6b8", "stone"), top=lt, skip="d"); f.box(G, -2.3, 2.3, y + .3, y + .5, -1.25, 1.25, M("#c4beb0", "stone"), top=lt); f.box(G, -1.75, 1.75, y + .5, y + .82, -.62, .62, gr); f.box(G, -1.4, 1.4, y + .82, y + 2.15, -.3, .3, gr); f.box(G, -1.5, 1.5, y + 2.15, y + 2.3, -.36, .36, M("#d2cdc0", "stone"))
    W.sign(f, 0, y + 1.5, .315, 2.5, .72, "연무당 옛터", ("#dedad0", "#3a3a38"), bare=True); [f.box(G, *sorted((sg * 1.62, sg * 2.0)), y + .5, y + 1.0, -.25, .25, gr) for sg in (-1, 1)]
    for a, b, c, d in ((-1.75, .62, 1.75, .62), (1.75, .62, 1.75, -.62), (1.75, -.62, -1.75, -.62), (-1.75, -.62, -1.75, .62)): fen(W, f.uv(a, b), f.uv(c, d), y - 1, y + 3)
    W.raster.append(([f.uv(-5, -3), f.uv(5, -3), f.uv(5, 3), f.uv(-5, 3)], y + .3))
def board(k, x, z, yaw, txt, sub, w=1.3, h=.8, col="#3a2f26"):
    """나무 기둥 안내판"""
    f = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); f = f; y = k.hf(x, z); wd = M("#6a4a34", "wood")
    for e in (-w / 2 - .06, w / 2 + .06): f.box(k.D, e - .07, e + .07, y - .3, y + 1.75, -.07, .07, wd)
    f.box(k.D, -w / 2, w / 2, y + .75, y + .75 + h, -.04, .04, PL(col), skip=""); f.box(k.D, -w / 2 - .2, w / 2 + .2, y + 1.68, y + 1.78, -.14, .14, wd); [k.W.sign(f, 0, y + .75 + h / 2, .05 if not b else -.05, w - .1, h - .1, txt, (col, "#f2ecdc"), sub=sub, back=b) for b in (False, True)]; fen(k.W, f.uv(-w / 2, 0), f.uv(w / 2, 0), y - 1, y + 2)
def lattice(k, P, step=2.05, h=.55):
    """흰 콘크리트 살 울타리: 짧은 기둥 사이에 벌집 모양 살"""
    G, D, W, hf = k.G, k.D, k.W, k.hf; wh, wh2 = M("#ecebe4", "stucco"), PL("#e4e3dc"); l = LineString(P); n = max(1, int(round(l.length / step))); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]
    for i, p in enumerate(pt): y = hf(*p); t = pt[min(i + 1, n)] - pt[max(i - 1, 0)]; t /= np.linalg.norm(t); f = Fr(tuple(p), t); f.box(G, -.075, .075, y - .3, y + h + .22, -.075, .075, wh, skip="d")
    for a, b in zip(pt, pt[1:]):
        ya, yb = hf(*a), hf(*b); L = float(np.linalg.norm(b - a)); q = lambda u, v: V(a[0] + (b[0] - a[0]) * u, ya + (yb - ya) * u + v, a[1] + (b[1] - a[1]) * u)
        for v in (.08, h): k.beam(q(0, v), q(1, v), .06, .07, wh2, G)
        for r_ in range(2):
            m = 5; v0, v1 = .08 + (h - .08) * r_ / 2, .08 + (h - .08) * (r_ + 1) / 2
            for j in range(m): u = (j + (.5 if r_ else .0)) / m; k.beam(q(u, v0), q(min(1, u + .5 / m), v1), .045, .035, wh2); k.beam(q(min(1, u + .5 / m), v1), q(min(1, u + 1 / m), v0), .045, .035, wh2)
        fen(W, a, b, min(ya, yb) - 1, max(ya, yb) + 1.4)
def rail(k, P, kind, step=2.2, lift=0.):
    """찻길·물길 울타리: black = 검은 물결 난간, grey = 회색 살 난간, wood = 밤색 나무 난간"""
    D, G, W, hf = k.D, k.G, k.W, k.hf; l = LineString(P); n = max(1, int(round(l.length / step))); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]; c = {"black": PL("#1f2123"), "grey": PL("#6f7a82"), "wood": M("#6e3b2a", "wood")}[kind]
    for i, p in enumerate(pt):
        y = hf(*p) + lift; t = pt[min(i + 1, n)] - pt[max(i - 1, 0)]; t /= np.linalg.norm(t); f = Fr(tuple(p), t); w, h = {"black": (.06, 1.02), "grey": (.07, .98), "wood": (.08, 1.12)}[kind]; f.box(G, -w, w, y - .4, y + h, -w, w, c, skip="d"); kind == "wood" and f.box(D, -.1, .1, y + h, y + h + .05, -.1, .1, PL("#4a2a20"))
    for a, b in zip(pt, pt[1:]):
        ya, yb = hf(*a) + lift, hf(*b) + lift; q = lambda u, v: (a[0] + (b[0] - a[0]) * u, ya + (yb - ya) * u + v, a[1] + (b[1] - a[1]) * u); fen(W, a, b, min(ya, yb) - 1.6, max(ya, yb) + 1.6)
        if kind == "black":
            for v, am in ((.92, .0), (.62, .05), (.34, .05)): R = [q(u, v + am * math.sin(u * 2 * math.pi)) for u in np.linspace(0, 1, 5 if am else 2)]; [k.beam(r0, r1, .05, .05, c) for r0, r1 in zip(R, R[1:])]
        elif kind == "grey": [k.beam(q(0, v), q(1, v), .045, .045, c) for v in (.9, .2)]; [k.beam(q(u, .2), q(u, .9), .022, .022, c) for u in np.linspace(.08, .92, 9)]
        else: [k.beam(q(0, v), q(1, v), .05, .09, c) for v in (.95, .66, .38)]
def watergate(k, S):
    """석수문: 물길 위에 무지개 셋이 나란한 돌 수문. 길이 18.2 m, 너비 4.7 m, 위에는 흙길과 여장"""
    G, W, hf = k.G, k.W, k.hf; f = Fr(tuple(WG), TG, NG); y0, yt = -2.6, HWG + .1; R, cs = 1.72, (-5.2, 0, 5.2); sp = -.55; HW, zz = 9.15, 2.35; FL = M("#c8bfa9", "ashlar")
    xs = [-HW] + [v for c in cs for v in (c - R, c + R)] + [HW]
    for a, b in zip(xs[::2], xs[1::2]): f.box(G, a, b, y0, yt, -zz, zz, FL, skip="d"); fen(W, f.uv(a, -zz), f.uv(b, -zz), -4, .8); fen(W, f.uv(a, zz), f.uv(b, zz), -4, .8); fen(W, f.uv(a, -zz), f.uv(a, zz), -4, .8); fen(W, f.uv(b, -zz), f.uv(b, zz), -4, .8)
    for c in cs:
        A = [(c + R * math.cos(v), sp + R * math.sin(v)) for v in np.linspace(0, math.pi, 13)]
        for (x0, h0), (x1, h1) in zip(A[:-1], A[1:]):
            for z_, sg in ((zz, 1), (-zz, -1)):
                q = [f.p(x0, h0, z_), f.p(x1, h1, z_), f.p(x1, yt, z_), f.p(x0, yt, z_)]; G.quad(*q, FL); G.quad(*q[::-1], FL); g = lambda x, h_, r: f.p(c + (x - c) * r, sp + (h_ - sp) * r, z_ + sg * .05); q = [g(x0, h0, 1), g(x1, h1, 1), g(x1, h1, 1.26), g(x0, h0, 1.26)]; G.quad(*q, CAP); G.quad(*q[::-1], CAP)
            q = [f.p(x0, h0, -zz), f.p(x0, h0, zz), f.p(x1, h1, zz), f.p(x1, h1, -zz)]; G.quad(*q, RUBD); G.quad(*q[::-1], RUBD)
    f.box(G, -HW, HW, yt - .02, yt, -zz, zz, M("#8a9a54", "turf")); f.box(G, -HW, HW, yt - .2, yt + .06, zz - .04, zz + .12, CAP); f.box(G, -HW, HW, yt - .2, yt + .06, -zz - .12, -zz + .04, CAP); parapet(k, Fr(f.uv(-HW, -zz), f.t, f.n), 2 * HW, yt, yt, .05, .55, M("#b9b1a1", "ashlar"))
    W.raster.append(([f.uv(-HW, -zz + .6), f.uv(HW, -zz + .6), f.uv(HW, zz), f.uv(-HW, zz)], yt)); fen(W, f.uv(-HW, -zz + .3), f.uv(HW, -zz + .3), yt - 1.6, yt + 2); fen(W, f.uv(-HW, zz - .05), f.uv(HW, zz - .05), yt - 1.6, yt + 2)
    # 성 안쪽(동)으로 이어지는 옆 돌담
    for sg, x in ((-1, -HW), (1, HW)):
        for a, b, h0, h1 in ((0, 4.6, yt, .5),): p, q = np.array(f.uv(x, zz)), np.array(f.uv(x + sg * 1.4, zz + 5.0)); L = float(np.linalg.norm(q - p)); g = Fr(tuple(p), (q - p) / L); Q = [g.p(0, y0, 0), g.p(L, y0, 0), g.p(L, .3, 0), g.p(0, yt, 0)]; [G.quad(*(V(v[0] + o[0], v[1], v[2] + o[1]) for v in R_), ASH) for o in ((0, 0),) for R_ in (Q, Q[::-1])]; fen(W, p, q, -4, 1.4)
def stream(k, S):
    """동락천: 돌을 쌓은 둑 사이의 얕은 물, 징검다리와 나무 데크 계단"""
    G, D, W, hf = k.G, k.D, k.W, k.hf; clip = Polygon(OUT).buffer(-1); l = STR; wd_ = lambda q: 2.75 + 3.7 * float(sstep(15, 6, math.dist((q.x, q.y), WG))); k.flat(unary_union([l.buffer(2.75, cap_style=2)] + [q.buffer(wd_(q)) for q in (l.interpolate(u) for u in np.arange(max(0, l.project(Point(*WG)) - 17), l.project(Point(*WG)) + 17, .8))]).simplify(.08).intersection(clip), 0, M("#5f7f7c", "plain"), hf=lambda a, b: -1.72); rng = np.random.default_rng(1876); st = [M(c, "stone") for c in ("#b9b1a0", "#a59d8c", "#c8c0ae", "#9a9484")]
    for i in range(int(l.length / 1.05)):
        q = l.interpolate(i * 1.05); r = l.interpolate(i * 1.05 + .5); t = np.array([r.x - q.x, r.y - q.y]); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]])
        if not clip.contains(q): continue
        for sg in (-1, 1):
            o = np.array([q.x, q.y]) + n * sg * (wd_(q) + .35 + rng.uniform(-.2, .2))
            if math.dist(o, WG) < 4 or abs((o - WG) @ NG) < 2.7: continue
            s_ = rng.uniform(.38, .6); y = max(hf(*o), -1.78); a_ = rng.uniform(0, 3); m = 6; P = [o + s_ * np.array([math.cos(a_ + 2 * math.pi * j / m) * rng.uniform(.8, 1.1), math.sin(a_ + 2 * math.pi * j / m) * rng.uniform(.8, 1.1)]) for j in range(m)]; h_ = rng.uniform(.14, .26); c = st[int(rng.integers(4))]; k_ = rng.uniform(.62, .78); U = [o + (p - o) * k_ for p in P]; up_ = [V(p[0], y + h_ * rng.uniform(.85, 1.1), p[1]) for p in U]; T = V(o[0], y + h_ * 1.12, o[1])
            for j in range(m): j2 = (j + 1) % m; a, b = V(P[j][0], y - .2, P[j][1]), V(P[j2][0], y - .2, P[j2][1]); G.quad(a, up_[j], up_[j2], b, shade(c, .1)); G.tri(up_[j], T, up_[j2], c)
    f = Fr(s2(-709.5, 225.4), (.18, .984)); [f.box(G, -.62, .62, -2.4, -1.42, -.34 + .0, .34, M("#cfc6b2", "stone")) if False else Fr(f.uv(e, 0), (.984, -.18)).box(G, -.5, .5, -2.4, -1.45, -.32, .32, M("#cfc6b2", "stone")) for e in np.arange(-3.6, 2.7, .78)]
    # 붉은 길에서 물가로 내려가는 나무 데크
    a = np.array(s2(-706.0, 236.0)); d = np.array([-.18, -.984]); g = Fr(tuple(a), np.array([d[1], -d[0]]) * -1); g = g if g.n @ d > 0 else Fr(tuple(a), np.array([d[1], -d[0]])); y = .06; wd = M("#7a4a34", "wood"); g.box(G, -1.9, 1.9, y - .5, y + .02, 0, 2.6, PL("#5b3425"), top=wd); W.raster.append(([g.uv(-1.9, 0), g.uv(1.9, 0), g.uv(1.9, 2.6), g.uv(-1.9, 2.6)], y + .02)); m = 9
    for i in range(m): h = y + .02 - (i + 1) * 1.62 / m; g.box(G, -1.9, -.1, h - .16, h, 2.6 + i * .34, 2.6 + (i + 1) * .34 + .03, PL("#5b3425"), top=wd); W.raster.append(([g.uv(-1.9, 2.6 + i * .34), g.uv(-.1, 2.6 + i * .34), g.uv(-.1, 2.94 + i * .34), g.uv(-1.9, 2.94 + i * .34)], h))
    S.deckp = Polygon([g.uv(-2.2, -.4), g.uv(2.2, -.4), g.uv(2.2, 5.8), g.uv(-2.2, 5.8)]); rail(k, [g.uv(2.0, .1), g.uv(2.0, 2.6), g.uv(0.05, 2.6)], "wood", step=1.3, lift=.02)
    # 둥근 나무다리
    c = np.array(s2(-628.0, 233.2)); tv = np.array([.03, 1.0]); tv /= np.linalg.norm(tv); b = Fr(tuple(c), tv); N = 14; Lb = 10.2; Y = lambda u: .12 + .95 * (1 - (u / Lb) ** 2)
    for i in range(2 * N):
        u0, u1 = -Lb + Lb * i / N, -Lb + Lb * (i + 1) / N; q = [b.p(u0, Y(u0), -1.4), b.p(u1, Y(u1), -1.4), b.p(u1, Y(u1), 1.4), b.p(u0, Y(u0), 1.4)]; G.quad(*q[::-1], wd); G.quad(*q, PL("#5b3425")); [G.quad(*R_, PL("#5b3425")) for z_ in (-1.4, 1.4) for R_ in ((lambda Q: (Q, Q[::-1]))([b.p(u0, Y(u0) - .45, z_), b.p(u1, Y(u1) - .45, z_), b.p(u1, Y(u1), z_), b.p(u0, Y(u0), z_)]))]; W.raster.append(([b.uv(u0, -1.3), b.uv(u1, -1.3), b.uv(u1, 1.3), b.uv(u0, 1.3)], (Y(u0) + Y(u1)) / 2))
        for z_ in (-1.35, 1.35): [k.beam(b.p(u0, Y(u0) + v, z_), b.p(u1, Y(u1) + v, z_), .05, .08, M("#6e3b2a", "wood")) for v in (.4, .7, 1.0)]; i % 2 == 0 and k.beam(b.p(u0, Y(u0) - .1, z_), b.p(u0, Y(u0) + 1.1, z_), .1, .1, M("#6e3b2a", "wood")); fen(W, b.uv(u0, z_), b.uv(u1, z_), -1, 3.4)
    S.bridge = Polygon([b.uv(-11.4, -1.9), b.uv(11.4, -1.9), b.uv(11.4, 1.9), b.uv(-11.4, 1.9)])
def runs(line, avoid, clip, minl=2.2):
    g = line.intersection(clip).difference(avoid); return [list(q.coords) for q in (getattr(g, "geoms", [g])) if q.geom_type == "LineString" and q.length > minl]
def off(L, d, south): a, b = L.parallel_offset(d, "left"), L.parallel_offset(d, "right"); return a if (a.centroid.y > b.centroid.y) == south else b
def fences(k, S):
    clip = Polygon(OUT).buffer(-2); main = LineString(MAIN); lane = LineString(B470[:3]).buffer(3.6); path = S.path.buffer(.15)
    cross = unary_union([Point(*s2(-727, 153.5)).buffer(8), Point(*s2(-722.5, 180.5)).buffer(9.0), Point(*s2(-739, 160)).buffer(14), lane, LineString(B498).buffer(4)])
    [rail(k, r, "black") for r in runs(off(main, 7.45, True), unary_union([cross, LineString(GOBI).buffer(9)]), clip.intersection(sbox(-724, 100, -500, 400)))]; [rail(k, r, "grey") for r in runs(off(main, 7.45, False), cross, clip.intersection(sbox(-722, 100, -500, 400)))]
    # 물길 둑 울타리(양쪽)
    av = unary_union([S.deckp, S.bridge, unary_union([L_A, L_B]).buffer(3.4), LineString([wg(-9.5, 0), wg(9.5, 0)]).buffer(3.6)]); east = sbox(-722, 150, -500, 320)
    [rail(k, r, "wood") for r in runs(off(STR, 9.0, False), av, clip.intersection(east)) + runs(off(STR, 8.7, True), av, clip.intersection(east))]; [rail(k, r, "black") for r in runs(LineString(S2([(-797, 211.6), (-752, 211.2), (-735.5, 210.6)])), av, clip)]
    # 흰 살 울타리: 서문 앞뒤 잔디밭
    lat = [S2([(-721.6, 143.4), (-718.6, 137.6)]), S2([(-714.0, 127.4), (-706.4, 117.6), (-699.6, 106.8)]), S2([(-716.0, 133.0), (-711.2, 137.2), (-704.6, 141.4), (-703.4, 147.0)]), S2([(-713.4, 128.4), (-709.6, 132.6), (-703.0, 137.0), (-700.4, 138.4)]), S2([(-723.0, 146.0), (-720.8, 144.2)])]
    lat += [S2([(-691.6, 169.6), (-690.0, 160.0), (-690.0, 152.4)]), S2([(-686.4, 171.6), (-684.6, 160.0), (-684.2, 150.4), (-682.0, 140.6)]), S2([(-684.8, 172.4), (-676.0, 174.2), (-668.4, 174.6), (-667.8, 160.0), (-667.8, 146.0)]), S2([(-697.6, 169.6), (-692.8, 170.6)]), S2([(-681.6, 138.0), (-676.0, 135.0), (-668.6, 135.6)])]
    for P in lat: [lattice(k, r) for r in runs(LineString(P), unary_union([path, S.gate.buffer(.3), S.body, LineString(MAIN).buffer(10.2)]), clip, 1.2)]
def roadside(k, S):
    """찻길 위: 붉은 띠, 가운데 빨간 막대, 가로등, 신호등, 그늘막, 이정표, 버스 정류소"""
    W, G, D, hf = k.W, k.G, k.D, k.hf; main = LineString(MAIN); red, rp, wh = PL("#9a4a40"), PL("#d8402c"), PL("#f2f2ee"); u0, u1 = main.project(Point(*s2(-708, 171.5))), main.project(Point(*s2(-560, 172)))
    fr_ = lambda u: (lambda p, q: Fr((p.x, p.y), ((q.x - p.x) / .5, (q.y - p.y) / .5)))(main.interpolate(u), main.interpolate(u + .5))      # t = 동쪽, n = 남쪽
    for u in np.arange(u0 + 6, u0 + 62, 5.6): f = fr_(u); decal(k, Polygon([f.uv(-.1, -6.7), f.uv(1.0, -6.7), f.uv(-1.0, -.5), f.uv(-2.1, -.5)]), red, lift=.028)
    for u in np.arange(u0 + 1, u1, 2.9):
        f = fr_(u); x, z = f.uv(0, 0); y = hf(x, z); k.cyl(x, z, .11, .1, y, y + .06, rp, n=8, m=D); k.cyl(x, z, .045, .04, y + .05, y + .75, rp, n=7, m=D); [k.cyl(x, z, .048, .048, y + v, y + v + .07, wh, n=7, m=D) for v in (.42, .58)]
    for x, z, sd in ((-685.3, 192.9, 1), (-650.0, 195.4, 1), (-615.0, 193.8, 1), (-580.0, 188.0, 1), (-668.6, 172.2, -1), (-632.0, 173.6, -1), (-598.0, 171.6, -1)): p = s2(x, z); f = fr_(main.project(Point(p))); W.street_lamp(p[0], p[1], hf(*p), math.atan2(f.n[1] * sd, f.n[0] * -sd), h=8.6, arm=1.9)
    for x, z in ((-672.7, 166.3), (-700.5, 126.8), (-712.6, 140.6)):                          # 두 갈래 머리 등
        p = s2(x, z); y = hf(*p); k.cyl(*p, .07, .05, y - .2, y + 6.4, PL("#3b3431"), n=8); f = Fr(p, (1, 0)); f.box(D, -.5, .5, y + 6.35, y + 6.43, -.03, .03, PL("#3b3431")); [f.box(D, e - .2, e + .2, y + 6.43, y + 6.6, -.16, .16, PL("#d9dcd8")) for e in (-.45, .45)]; W.lamps.append([round(p[0], 2), round(y + 6.4, 2), round(p[1], 2)]) if isinstance(getattr(W, "lamps", None), list) and W.lamps and len(W.lamps[0]) == 3 else None
    for x, z, a in ((-729.6, 146.4, .7), (-744.6, 160.2, .7)):                                 # 초록 그늘막
        p = s2(x, z); y = hf(*p); k.cyl(*p, .05, .05, y, y + 2.9, PL("#30383a"), n=8); m = 8; R_ = [(p[0] + 2.1 * math.cos(2 * math.pi * i / m + .2), p[1] + 2.1 * math.sin(2 * math.pi * i / m + .2)) for i in range(m)]; g = M("#3f7a68", "plain")
        for i in range(m): a_, b_ = R_[i], R_[(i + 1) % m]; T = [V(p[0], y + 3.2, p[1]), V(a_[0], y + 2.6, a_[1]), V(b_[0], y + 2.6, b_[1])]; G.tri(*T, g); G.tri(*T[::-1], g)
    for x, z, fc, arm in ((-738.4, 165.4, (-.98, .2), (.45, -.893)), (-746.0, 159.7, (.34, -.94), (.94, .34)), (-717.0, 183.6, (.98, .2), (.2, -.98))): p = s2(x, z); W.signal(p[0], p[1], hf(*p), fc, arm)
    p = s2(-661.8, 172.0); y = hf(*p); k.cyl(*p, .16, .13, y, y + 6.6, PL("#aeb4b6"), n=10); f = Fr(p, (0, -1), (1, 0)); f.box(G, -.06, .06, y + 5.6, y + 5.72, -.05, .05, PL("#aeb4b6")); g = Fr(s2(-661.8, 172.0), (0, 1), (1, 0)); g.box(D, .4, 4.2, y + 4.3, y + 6.5, .1, .16, PL("#1f6b4a"), skip=""); g.box(D, 0, 1.2, y + 5.3, y + 5.42, .0, .1, PL("#aeb4b6")); W.sign(g, 2.3, y + 5.4, .17, 3.6, 2.0, "서문삼거리", ("#1f6b4a", "#ffffff"), sub="← 고천리   ↑ 인화 · 하점")
    q = s2(-733.4, 189.6); ts, ns = np.array([-.2, -.98]), np.array([.98, -.2])
    W.bus_stop(q[0], q[1], hf(*q), np.array([.97, .24]), np.array([.24, -.97]), "강화서문")
def houses2(k, S):
    """물길 남쪽 큰 건물: 문화체육센터(둥근 지붕)와 실감형 미래체험관. 겉모습은 강가 길에서 본 것, 뒤쪽은 어림"""
    G, D, W = k.G, k.D, k.W; wp, wg_, gl = M("#dfe2e2", "panel"), M("#c9cdce", "panel"), PL("#6fb0d0"); y = .12
    def blk(P, H, wall, roof, fl, win="strip", base=None, gn=None):
        r = ring_cw(P); n = len(r)
        for i in range(n):
            f, L = k.fr(r[i], r[(i + 1) % n]); k.wall(f, 0, L, y - .8, H, wall); k.joints(f, 0, L, y, H, 2.4, 1.2, "#b9bdbd") if hasattr(k, "joints") and L > 3 else None; fen(W, r[i], r[(i + 1) % n], -2, H)
            if L > 5:
                m = max(1, int(L / 4.6)); fh = (H - y) / fl
                for j in range(fl): [k.win(f, L * (e + .5) / m - .8, L * (e + .5) / m + .8, y + fh * j + 1.1, y + fh * j + 2.3, n=2, glass="#5f8fb0", frame="#e4e6e6") for e in range(m)]
        k.flat(P.buffer(-.05), H - .3, M(roof, "stucco")); [k.fr(r[i], r[(i + 1) % n])[0].box(G, -.05, k.fr(r[i], r[(i + 1) % n])[1] + .05, H - .35, H + .35, -.25, .06, wall, skip="d") for i in range(n)]
    x0, z0, x1, z1 = GYM.bounds; H = 9.6; blk(GYM, H, wp, "#b9bdbe", 2); n = 12; A = [(z0 - .6 + (z1 - z0 + 1.2) * i / n, H + 3.4 * math.sin(math.pi * i / n) ** .8 if 0 < i < n else H) for i in range(n + 1)]; rf = M("#8d9698", "rib")
    for (a, h0), (b, h1) in zip(A, A[1:]): q = [V(x0 + 8, h0, a), V(x1, h0, a), V(x1, h1, b), V(x0 + 8, h1, b)]; G.quad(*q[::-1], rf); [G.tri(V(x, H - .3, (z0 + z1) / 2), V(x, h0, a), V(x, h1, b), wg_) or G.tri(V(x, H - .3, (z0 + z1) / 2), V(x, h1, b), V(x, h0, a), wg_) for x in (x0 + 8, x1)]
    blk(sbox(x0 - .2, z0 - .4, x0 + 7.8, z1), 11.0, M("#8f4f3c", "brick"), "#b9bdbe", 3); blk(GFRONT, 6.8, wp, "#c6c9c8", 2); f, L = k.fr((GFRONT.bounds[2], GFRONT.bounds[1]), (GFRONT.bounds[0], GFRONT.bounds[1])); f = f if f.n[1] < 0 else k.fr((GFRONT.bounds[0], GFRONT.bounds[1]), (GFRONT.bounds[2], GFRONT.bounds[1]))[0]; k.letters(f, L / 2, 6.2, .08, 9.0, .8, "강화문화체육센터", "#dfe2e2", "#2b3a4c"); [f.box(D, 0, L, 6.8 + v, 6.8 + v + .05, -.1, -.05, PL("#c3c9cc"), skip="") for v in (.4, .75, 1.05)]
    blk(EXP, 8.4, wp, "#c6c9c8", 2); f, L = k.fr((-611.7, 264.0), (-656.7, 264.6)); f = f if f.n[1] < 0 else k.fr((-656.7, 264.6), (-611.7, 264.0))[0]; k.wall(f, L * .3, L * .7, y, 7.4, gl, "glass", z=.12, n=9, ch=2.4, sash="white"); k.letters(f, L / 2, 7.9, .1, 11.0, .75, "강화실감형미래체험관", "#dfe2e2", "#2b3a4c")
    p = s2(-690.0, 243.4); yy = k.hf(*p); g = Fr(p, (1, 0), (0, -1)); g.box(G, -.32, .32, yy, yy + 3.1, -.12, .12, PL("#232a34")); W.sign(g, 0, yy + 1.7, .13, .56, 2.6, "실감형미래체험관", ("#232a34", "#ffffff"), vertical=True); W.sign(g, 0, yy + 1.7, -.13, .56, 2.6, "실감형미래체험관", ("#232a34", "#ffffff"), vertical=True, back=True)
    for cx, cz in ((-716.0, 249.0), (-709.4, 250.2), (-702.8, 251.4)):                       # 마당의 나무 쉼터
        c = s2(cx, cz); y_ = k.hf(*c); f = Fr(c, (.98, .18)); wd = M("#6b4632", "wood")
        for a in (-2.4, 2.4):
            for b in (-1.7, 1.7): f.box(G, a - .1, a + .1, y_ - .2, y_ + 2.5, b - .1, b + .1, wd); fen(W, f.uv(a - .1, b), f.uv(a + .1, b), y_ - 1, y_ + 3)
        E = [(-3, -2.3), (3, -2.3), (3, 2.3), (-3, 2.3)]; R0, R1 = f.p(-1.2, y_ + 3.4, 0), f.p(1.2, y_ + 3.4, 0); e = [f.p(a, y_ + 2.5, b) for a, b in E]; rc = M("#8a4a38", "tiles")
        for q in ([e[0], e[1], R1, R0], [e[2], e[3], R0, R1]): G.quad(*q, rc); G.quad(*q[::-1], rc)
        for q in ([e[1], e[2], R1], [e[3], e[0], R0]): G.tri(*q, rc); G.tri(*q[::-1], rc)
        for b in (-1.1, 1.1): f.box(G, -1.8, 1.8, y_ + .38, y_ + .45, b - .2, b + .2, wd); [f.box(D, a - .06, a + .06, y_ - .1, y_ + .4, b - .15, b + .15, PL("#4a4e50")) for a in (-1.5, 1.5)]
        f.box(G, -1.8, 1.8, y_ + .7, y_ + .76, -.45, .45, wd); f.box(D, -.1, .1, y_, y_ + .7, -.1, .1, PL("#4a4e50"))
def park(k, S):
    """잔디 공원의 의자·운동 기구, 공중전화, 서문 옆 카페 골목 볼록거울, 안내판"""
    G, D, W, hf = k.G, k.D, k.W, k.hf
    def bench(x, z, yaw):
        p = s2(x, z); y = hf(*p); f = Fr(p, (math.cos(yaw), math.sin(yaw))); wd = M("#5f4230", "wood"); f.box(G, -.85, .85, y + .4, y + .46, -.24, .2, wd); f.box(G, -.85, .85, y + .58, y + .9, -.3, -.24, wd); [f.box(D, a - .05, a + .05, y - .1, y + .9 if False else y + .42, -.22, .18, PL("#2c2e30")) for a in (-.7, .7)]; fen(W, f.uv(-.85, 0), f.uv(.85, 0), y - 1, y + 1.4)
    for x, z, a in ((-714.6, 141.2, .7), (-717.0, 145.8, .7), (-706.0, 130.4, .9), (-704.4, 131.8, .9), (-644.2, 203.6, .0), (-622.0, 199.4, 0.), (-610.0, 199.6, 0.), (-600.0, 196.4, 0.), (-590.0, 196.0, 0.)): bench(x, z, a)
    for i, (x, z) in enumerate(((-637, 206), (-632, 208), (-627, 206.5), (-622, 209), (-617, 206), (-612, 209.5))):        # 운동 기구
        p = s2(x, z); y = hf(*p); r, bl = PL("#c23a34"), PL("#2f6fa8"); f = Fr(p, (1, 0)); c = r if i % 2 else bl; f.box(G, -.05, .05, y, y + 1.9, -.05, .05, c); f.box(D, -.6, .6, y + 1.75, y + 1.83, -.04, .04, c); [f.box(D, e - .04, e + .04, y + .35, y + 1.78, -.04, .04, PL("#d9dcdc")) for e in (-.45, .45)]; f.box(D, -.6, .6, y + .3, y + .36, -.2, .2, PL("#3a3d40")); fen(W, f.uv(-.6, 0), f.uv(.6, 0), y - 1, y + 2)
    p = s2(-722.0, 147.8); y = hf(*p); f = Fr(p, (.7, .7)); f.box(G, -.45, .45, y, y + 2.25, -.45, .45, PL("#c9302c")); f.box(D, -.36, .36, y + .25, y + 1.95, .45, .47, PL("#9fc0cc"), skip="d"); f.box(D, .45, .47, y + .25, y + 1.95, -.36, .36, PL("#9fc0cc"), skip="d"); f.box(G, -.5, .5, y + 2.25, y + 2.4, -.5, .5, PL("#a82824")); fen(W, f.uv(-.45, 0), f.uv(.45, 0), y - 1, y + 3)
    for x, z, a in ((-713.6, 131.6, 1.9), (-716.8, 136.8, 1.2)): p = s2(x, z); y = hf(*p); k.cyl(*p, .045, .045, y, y + 2.5, PL("#e0762e"), n=8, m=D); f = Fr(p, (math.cos(a), math.sin(a))); m = 14; O = [f.p(.42 * math.cos(2 * math.pi * i / m), y + 2.55 + .42 * math.sin(2 * math.pi * i / m), .08) for i in range(m)]; [D.tri(f.p(0, y + 2.55, .12), O[i], O[(i + 1) % m], PL("#c9d4da")) or D.tri(f.p(0, y + 2.55, .12), O[(i + 1) % m], O[i], PL("#e0762e")) for i in range(m)]
    board(k, *s2(-673.0, 172.6), 0.0, "강화산성 서문", "첨화루 · 1711년 처음 세움", w=1.5, h=.85, col="#4a3226"); board(k, *s2(-679.0, 194.6), math.pi, "연무당 옛터", "군사를 훈련하던 자리 · 1876년 조약을 맺은 곳", w=1.0, h=.75, col="#2f3a36"); board(k, *s2(-722.0, 229.6), 2.6, "강화 석수문", "인천광역시 유형문화유산 · 1711년", w=1.4, h=.85, col="#4a3226")
    p = s2(-712.8, 132.6); y = hf(*p); f = Fr(p, (.8, .6)); f.box(G, -.1, .1, y - .2, y + 1.7, -.1, .1, M("#5b4030", "wood")); f.box(D, .1, 1.1, y + 1.25, y + 1.45, -.03, .03, PL("#2a2622"), skip=""); W.sign(f, .6, y + 1.35, .04, .95, .18, "강화산성 서문", ("#2a2622", "#efe8d4")); W.sign(f, .6, y + 1.35, -.04, .95, .18, "강화산성 서문", ("#2a2622", "#efe8d4"), back=True)
    # 공영주차장 칸 줄
    wl = PL("#e9e9e4"); lot = LOT
    for a, b, st in (((-793, 186.0), (-750, 181.0), 2.5), ((-793, 205.0), (-738, 204.4), 2.5)):
        a, b = np.array(s2(*a)), np.array(s2(*b)); L = float(np.linalg.norm(b - a)); t = (b - a) / L; n = np.array([-t[1], t[0]]); rng = np.random.default_rng(int(L * 10))
        for i in range(int(L / st)):
            q = a + t * st * i; g = LineString([tuple(q), tuple(q + n * 5)]).buffer(.06, cap_style=2)
            if lot.contains(g): decal(k, g, wl, lift=.03, st=8.0); c = q + t * st / 2 + n * 2.5; rng.random() < .62 and lot.buffer(-1.5).contains(Point(*c)) and W.car(float(c[0]), hf(*c), float(c[1]), math.atan2(-n[1], n[0]) + (math.pi if rng.random() < .4 else 0))
def hills():
    """둘레 산줄기 [x, z, 반너비, 높이, 반깊이, 돌린 각]: 남산(남쪽)·고려산 줄기(서쪽)·북산(북쪽). 방향은 거리 사진과 지도, 높이는 사진에서 읽은 어림"""
    H = []; add = lambda az, d, h, w, dp=.75: H.append([round(-700 + d * math.sin(math.radians(az))), round(170 - d * math.cos(math.radians(az))), w, h, round(w * dp), round(-math.radians(az), 2)])
    for az, d, h, w in ((140, 1150, 95, 300), (154, 1180, 150, 330), (168, 1200, 205, 340), (182, 1250, 190, 330), (196, 1300, 150, 330), (210, 1450, 120, 360), (222, 2000, 170, 480), (236, 2300, 235, 560), (250, 2500, 300, 600), (263, 2600, 340, 620), (276, 2500, 300, 580), (289, 2300, 225, 520), (302, 1700, 120, 420), (318, 900, 52, 260), (334, 640, 62, 210), (348, 560, 84, 210), (2, 540, 96, 210), (16, 560, 92, 210), (30, 620, 78, 220), (46, 760, 60, 240), (64, 1100, 46, 300)): add(az, d, h, w)
    return H
def trees(S):
    T = []; add = lambda x, z, h, kd: T.append((*s2(x, z), h, kd)); add(-697.6, 162.4, 16.5, "zelkova")
    for x, z, h, kd in ((-719.8, 139.8, 9, "maple"), (-707.1, 120.4, 11, "pine"), (-709.3, 123.8, 11.5, "pine"), (-701.5, 118.0, 10, "pine"), (-702.0, 114.4, 7, "maple"), (-699.6, 119.6, 6.5, "maple"), (-693.0, 97.0, 8, "pine"), (-684.0, 80.0, 8, "zelkova"), (-676.0, 60.0, 8, "pine"), (-668.0, 44.0, 9, "zelkova"),
                        (-655, 216, 11, "pine"), (-658, 217.4, 12, "pine"), (-661, 216, 11, "pine"), (-664, 217.6, 12, "pine"), (-667.4, 216.4, 11, "pine"), (-671, 218, 12, "pine"), (-658.6, 213.6, 10, "pine"), (-664.8, 213.4, 10.5, "pine"), (-676.4, 217.4, 9, "pine"), (-693, 214.6, 8, "oldpine"), (-699, 213.4, 8, "oldpine"), (-705, 212.8, 7.5, "oldpine"), (-711, 211.4, 7, "oldpine"), (-688, 218, 7.5, "oldpine"),
                        (-645, 203.4, 9, "zelkova"), (-641, 201, 5, "maple"), (-638, 199.6, 5.4, "maple"), (-647.4, 209.0, 5.5, "maple"), (-646.0, 214.0, 7, "zelkova"), (-644, 219, 7, "zelkova"), (-637, 221.4, 7.4, "zelkova"), (-629, 222, 7, "zelkova"), (-620, 221.4, 7.4, "maple"), (-611, 220.4, 7, "zelkova"), (-603, 217.6, 7, "maple"), (-606, 198.4, 8, "zelkova"),
                        (-598.8, 204, 13, "ginkgot"), (-596.6, 206, 13.5, "ginkgot"), (-594.4, 203.6, 12.5, "ginkgot"), (-588, 200, 9, "zelkova"), (-582, 196, 10, "zelkova"), (-576, 194, 9, "maple"), (-590, 210, 7, "oldpine"), (-584, 206, 7, "oldpine"), (-570, 192, 8, "zelkova"), (-617.6, 197.4, 7, "oldpine"), (-624, 197.8, 7.4, "oldpine"),
                        (-668.0, 128.0, 6, "maple"), (-660.0, 128.0, 8, "zelkova"), (-655.0, 118.0, 9, "zelkova"), (-650.0, 126.0, 7, "zelkova"), (-698, 246.4, 9, "pine"), (-694, 247.4, 9.6, "pine"), (-687, 247.6, 9, "pine"), (-682, 249.2, 9.4, "pine"), (-676, 250, 9, "pine"), (-668, 251.8, 8, "ginkgo"), (-658, 252.6, 7, "ginkgo"), (-648, 253, 7, "ginkgo"), (-638, 253.4, 7, "ginkgo"), (-626, 253, 7, "ginkgo"),
                        (-748, 226, 9, "oldpine"), (-752, 229, 9, "oldpine"), (-757, 226.6, 8.6, "oldpine"), (-761, 231, 9, "oldpine"), (-770, 232, 8, "zelkova"), (-778, 236, 8, "zelkova"), (-788, 240, 8, "zelkova"), (-766, 242, 9, "pine"), (-772, 252, 9, "pine"), (-782, 262, 9, "zelkova"), (-796, 252, 8, "zelkova"), (-806, 262, 9, "pine"), (-790, 280, 9, "zelkova"), (-810, 284, 9, "pine")): add(x, z, h, kd)
    return T
def post(W, hf, S, zone):
    k = Kit(W, hf); S.trees = [(x, HM if MOUND.contains(Point(x, z)) else float(hf(x, z)), z, h, t) for x, z, h, t in trees(S)]; ins = lambda x, z: (x + NE[0] * 5, z + NE[1] * 5)
    gate(k, S); mound(k, S); citywall(k, WN, hN, oN, ins); citywall(k, WS, hS, lambda u: 0 * u + .1, ins, thick=2.0); insg = lambda x, z: (x + NG[0] * 5, z + NG[1] * 5); citywall(k, WA, hA, lambda u: 0 * u - .1, insg); citywall(k, WB, hB, lambda u: 0 * u - .1, insg)
    # 길에서 끊긴 남쪽 성벽 머리: 계단처럼 층이 진 돌
    a, t = np.array(WA[0]), (np.array(WA[1]) - np.array(WA[0])); t /= np.linalg.norm(t); n = np.array([t[1], -t[0]]); n = n if n @ NG > 0 else -n; f = Fr(tuple(a), n, -t); m = 7
    for i in range(m): f.box(k.G, i * 1.0, (i + 1) * 1.0 + .02, -.8, 2.75 - i * .39, -.55, .12 + (i % 2) * .02, ASH, top=CAP, skip="d")
    fen(W, f.uv(0, 0), f.uv(7, 0), -2, 2.6); f = Fr(tuple(np.array(WS[-1])), (np.array(s2(-695.0, 166.8)) - np.array(WS[-1])) / 7.0); f.box(k.G, 0, 2.3, HM - .2, 3.35, -.5, .05, ASH, top=CAP, skip="d")
    stone(k, S); watergate(k, S); stream(k, S); fences(k, S); roadside(k, S); houses2(k, S); park(k, S)
    P = [WN[1], WN[2], WN[3]]; flags(k, [(p[0] + NE[0] * .78, p[1] + NE[1] * .78, float(hN(L_N.project(Point(p)))) - .1) for p in [L_N.interpolate(u).coords[0] for u in (3, 9, 15, 21, 27, 33)]] + [(*g_(9.6, -1.4), float(hS(2.4)) - .1), (*g_(13.0, -1.4), float(hS(6)) - .1)])
    for x, z, r in ((-702.5, 112.0, 1.3), (-704.0, 114.6, 1.1), (-676.4, 210.0, 1.0), (-690.0, 219.0, 1.0), (-682.0, 219.6, 1.0), (-698.0, 218.6, 1.0)): p = s2(x, z); bush_mark(k.G, p[0], hf(*p) + .35, p[1], r, "shrub", .95)
    for i in range(46): u = 6 + i * 2.1; q = off(RED, 4.0, True).interpolate(u); bush_mark(k.G, q.x, hf(q.x, q.y) + .3, q.y, .75, "shrub", .8)
    return k
