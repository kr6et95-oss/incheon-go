"""팔미도 등대 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-23)

섬 모양·길·건물 자리는 OpenStreetMap(© OpenStreetMap contributors, ODbL)의 팔미도 지도를 눈으로 읽어 옮겼고,
건물 생김새는 사진(인천투어·굿모닝인천·신문 항공 사진)을 눈으로만 보고 맞춘 어림이에요(사진은 넣지 않았어요).
- 선착장: ㄴ자로 꺾인 콘크리트 부두와 매어 둔 유람선, 매표소, 섬 이름돌, 모래톱으로 이어진 작은 섬(소팔미도)
- 오르는 길: 등대역사관, 벽화, 등대 옛 사무실(등대원 모습 재현), 직원 숙소, 천년의 빛 광장, 소나무 숲 나무 데크길과 옛 해안포
- 꼭대기: 1903년 옛 등대와 양옆 돌담, 2003년 새 등대(거꾸로 선 원뿔 건물 + 하얀 탑)와 지붕 위 하늘정원 전망대
줄인 것: 섬은 실제의 약 0.62 배(가로·높이 모두), 꼭대기 건물들은 실제 크기. 새 등대 계단은 걷기 편하게 넓힌 어림이에요.
좌표: x = 동쪽, z = 남쪽, y = 위(m). 원점 = 옛 등대. 바다 = -0.6, 꼭대기 = 38.
사용: FOLIAGE=1 python make_walk_palmido.py ../assets/walk/palmido.glb
"""
import os, sys, numpy as np
os.environ.setdefault("FOLIAGE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix, save_parts, tree_mark, bush_mark, smooth_path
from figures import ellipsoid, tube, lathe, sphere, life_ring, seated_person, standing_person, SKIN, HAIR
from walkkit import (Rand, shade, tint, soft_t, crowd_person, gull_body, gull_wing, place, scaled, cloth_flag, tuft, wildflower,
                     bench, lamp, add_walkers, fishing_boat, tire, buoy)

rnd = Rand(1903); m = Mesh(); PARTS = []; SIGNS = []; FENCES = []
hx = hexcol; TOP = 38.0; WY = -0.6; PI = np.pi
class SMesh(Mesh):
    """하얀 상자·판의 옆면을 그늘 옅게 칠하는 모형(위아래 색을 눈에 안 띄게 조금 달리 해요)."""
    def box(self, center, size, col, yaw=0.0, top=None):
        if min(col) < .84 or size[1] < .5: return Mesh.box(self, center, size, col, yaw, top)
        cx, y0, cz = center; w, h, d = size; co, si = np.cos(yaw), np.sin(yaw); P = lambda u, v, y: np.array([cx + u * co + v * si, y, cz - u * si + v * co]); k = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; lo = [P(u, v, y0) for u, v in k]; hi = [P(u, v, y0 + h) for u, v in k]; c2 = [v * .972 for v in col]
        for j in range(4): b = len(self.p); self.p += [lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j]]; self.c += [c2, c2, list(col), list(col)]; self.i += [b, b + 1, b + 2, b, b + 2, b + 3]
        self.quad(*hi, top if top is not None else col); self.quad(*lo, col)
def build(fn, *a, **kw): out = SMesh(); fn(out, *a, **kw); return out
def V(x, y, z): return np.array([x, y, z], float)
import glbkit
def nolamp(c):
    """밤에 등불 유리로 잘못 알고 빛나지 않게, 노르스름한 색의 초록기를 조금 낮춰요."""
    r, g, b = (float(v) for v in c[:3]); return [r, min(g, .888 * r), b] if r > .55 and .888 < g / r < .998 and .5 < b / r < .82 else [r, g, b]
def facet(c):
    """바위 면 표시(재질 번호 96): 이웃과 매끈하게 잇지 않고 모나게, 자연 바위 결로 그려요."""
    return glbkit.tagged(nolamp(c), 96)
_mcn = glbkit.mesh_corner_normals
def _corner(P, I, C):
    I = np.asarray(I, np.int64).reshape(-1, 3); Cc = np.asarray(C, float)[I][..., :3]; hit = (glbkit.tags_of(np.asarray(C, float)[I][..., :3]) == 96).all(1); soft = np.ptp(Cc, axis=1).max(1) > 1e-3
    return glbkit.corner_normals(np.asarray(P, float)[I], np.where(hit, 9.0, np.where(soft, glbkit.SOFT_DEG, glbkit.CREASE_DEG)))
glbkit.mesh_corner_normals = _corner
def sstep(a, b, t): t = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ── 지도에서 읽은 자리 → 장면 좌표 ─────────────────────────────────────────────
# 지도 화면(확대 17, 한 점 = 0.949 m)의 점을 옛 등대(370, 525)에서 잰 거리로 바꾸고 0.62 배로 줄여요.
K = 0.9494 * 0.62
def mp(P): return [((a - 370) * K, (b - 525) * K) for a, b in P]
MAIN = mp([(284, 366), (305, 358), (328, 355), (358, 361), (388, 364), (430, 372), (470, 372), (512, 378), (548, 378), (572, 384), (596, 392), (592, 420), (588, 455), (586, 490), (590, 520), (586, 545), (584, 562),
           (588, 578), (599, 582), (604, 612), (592, 637), (575, 655), (548, 663), (525, 668), (508, 690), (490, 706), (460, 716), (430, 722), (426, 702), (400, 692), (370, 694), (340, 694), (290, 682),
           (258, 670), (230, 652), (244, 632), (268, 625), (266, 605), (245, 580), (230, 550), (233, 512), (248, 485), (262, 470), (260, 440), (268, 425), (288, 404), (283, 385)])
SMALL = mp([(622, 296), (640, 264), (660, 246), (685, 249), (712, 239), (748, 241), (752, 251), (770, 255), (755, 269), (732, 284), (708, 300), (686, 312), (660, 322), (636, 316)])
SAND = mp([(550, 380), (580, 352), (603, 330), (622, 298), (660, 306), (700, 296), (688, 312), (660, 342), (642, 374), (628, 398), (600, 400), (572, 398)])
ISLET = mp([(778, 246), (800, 236), (817, 233), (808, 250), (788, 257)])

# ── 땅 높이 ──────────────────────────────────────────────────────────
def sdist(P, X, Z):
    """다각형 안쪽이 + 인 거리."""
    P = np.array(P, float); Q = np.roll(P, -1, 0); d = np.full(X.shape, 1e9); inside = np.zeros(X.shape, bool)
    for (ax, az), (bx, bz) in zip(P, Q):
        ex, ez = bx - ax, bz - az; t = np.clip(((X - ax) * ex + (Z - az) * ez) / (ex * ex + ez * ez), 0, 1); d = np.minimum(d, np.hypot(X - ax - t * ex, Z - az - t * ez))
        c = ((az > Z) != (bz > Z)) & (X < (bx - ax) * (Z - az) / (bz - az + 1e-12) + ax); inside ^= c
    return np.where(inside, d, -d)
def noise(X, Z, s, seed=0.0):
    X, Z = X / s + seed * 7.13, Z / s - seed * 3.77; i, j = np.floor(X), np.floor(Z); f, g = X - i, Z - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: (lambda v: v - np.floor(v))(np.sin(a * 127.1 + b * 311.7 + seed) * 43758.5453)
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g
def poly_near(P, X, Z):
    """꺾은 선 P = [(x, z, y)] 까지의 거리와 그 자리의 y."""
    P = np.array(P, float); D = np.full(X.shape, 1e9); Y = np.zeros(X.shape)
    for a, b in zip(P, P[1:]):
        e = b - a; t = np.clip(((X - a[0]) * e[0] + (Z - a[1]) * e[1]) / max(e[0] ** 2 + e[1] ** 2, 1e-9), 0, 1); d = np.hypot(X - a[0] - t * e[0], Z - a[1] - t * e[1]); s = d < D; D = np.where(s, d, D); Y = np.where(s, a[2] + t * e[2], Y)
    return D, Y

# 꼭대기 마당은 제자리 좌표(u = 새 등대 → 옛 등대 쪽, v = 그 오른쪽)로 짓고 통째로 돌려요: 실제로 옛 등대가 새 등대의 남동쪽에 있어요
PHI = np.radians(38.0); FY = -float(PHI); C_, S_ = np.cos(PHI), np.sin(PHI)
def L(u, v): return (u * C_ - v * S_, u * S_ + v * C_)
def Li(X, Z): return X * C_ + Z * S_, -X * S_ + Z * C_
PLAT = [(-31.5, 17.0, -10.6, 17.4), (-31.5, -3.5, -17.6, 10.0)]                             # 꼭대기 마당: 네모 둘
DU, DV = -18.6, 0.0                                                                    # 새 등대 전망대 원의 가운데
def road_pts(P, step=1.5):
    """(x, z, y) 꺾은 길 → 고른 간격의 부드러운 길."""
    A = np.array(P, float); S = np.r_[0, np.cumsum(np.hypot(*np.diff(A[:, :2], axis=0).T))]; Q = np.array(smooth_path(A[:, :2].tolist(), 160)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    near = [float(s[np.hypot(*(Q - a[:2]).T).argmin()]) for a in A]; n = max(2, int(s[-1] / step)); t = np.linspace(0, s[-1], n)
    for k in range(1, len(near)): near[k] = max(near[k], near[k - 1] + 1e-3)
    y = np.interp(t, near, A[:, 2]); y = np.convolve(np.pad(y, 3, mode="edge"), np.ones(7) / 7, "valid")
    return np.c_[np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1]), y]
QY = 2.0                                                                                # 부두 바닥 높이
SU0, SU1 = L(31.0, -10.2), L(16.6, -7.2)                                               # 꼭대기로 오르는 넓은 돌계단
ROAD = road_pts([(127.5, -78.5, QY + .1), (121.5, -64.5, 3.8), (113.5, -52.5, 6.6), (105, -46.5, 8.6), (97.5, -50.0, 10.6), (90, -49.0, 12.7), (80.3, -40, 15.8), (70, -28.0, 19.6), (62.5, -14, 23.4), (59, 0.5, 26.8), (49, 9.0, 29.6), (37.5, 13.2, 31.8), (SU0[0], SU0[1], 33.2)])
BR = road_pts([(105, -46.5, 8.6), (102.6, -35, 9.5), (103, -26, 10.4), (100, -12, 12.2), (94, -1, 14.0), (81, 12, 16.6), (72.5, 23, 18.6), (67.5, 31.0, 19.6)])
PX, PZ, PY, PR = 61.0, 43.5, 20.4, 11.6                                                # 천년의 빛 광장
TE = L(13.0, 5.2)
TRAIL = road_pts([(PX - 11.0, PZ + 3.0, PY + .12), (43, 50.5, 22.6), (31, 51.5, 25.4), (24, 46, 28.0), (19, 37, 31.4), (15.5, 27.5, 35.0), (12.6, 21.8, 37.5), (10.6, 18.2, TOP + .14), (TE[0], TE[1], TOP + .14)], .5)
MUX, MUZ, MUY = 90.0, -20.0, 10.6                                                      # 등대역사관
OFX, OFZ, OFY = 67.6, -40.6, 17.6; QTX, QTZ, QTY = 79.4, -53.0, 14.6                      # 옛 사무실 · 직원 숙소
VWX, VWZ, VWY = 27.0, 54.5, 26.4                                                       # 숲길 바다 전망 자리
SITES = [(PX, PZ, PR + 1.0, PR + 7, PY - .1), (MUX, MUZ, 10.5, 17, MUY - .1), (OFX, OFZ, 6.0, 11, OFY - .1), (QTX, QTZ, 6.9, 12.0, QTY - .1), (VWX, VWZ, 2.4, 8, VWY - 1.0)]
PIER_A, PIER_B = (174.0, -1.4), (132.8, -23.4); PIER_C = (143.0, -74.0)

GX = np.arange(-104, 276, 1.75); GZ = np.arange(-186, 132, 1.75); XX, ZZ = np.meshgrid(GX, GZ)
def terrain(X, Z):
    sd, ss, sb, si = (sdist(P, X, Z) for P in (MAIN, SMALL, SAND, ISLET)); wob = (noise(X, Z, 5.0, 1) - .5) * 3.4 + (noise(X, Z, 11.0, 2) - .5) * 4.0; sr = sd + wob
    u, v = Li(X, Z); D0 = np.minimum(*(np.hypot(np.maximum(np.maximum(a - u, u - b), 0), np.maximum(np.maximum(c - v, v - d), 0)) for a, b, c, d in PLAT))                 # 꼭대기 마당까지의 거리
    t = D0 / (D0 + np.maximum(sr, 0.01)); gentle = sstep(70, 125, X) * sstep(40, -40, Z); edge = 5.6 - 3.0 * gentle                                                    # 바닷가 절벽: 부두 쪽은 낮게
    land = edge * sstep(0, 5.5, sr) + (TOP - edge) * (1 - t) ** (1.12 + .1 * sstep(20, 90, X)) * sstep(0, 9, sr); land += (noise(X, Z, 17.0, 3) - .5) * 3.0 * sstep(4, 16, D0) * sstep(3, 12, sr)
    crag = (noise(X, Z, 3.6, 4) - .42) * 2.5 * (1 - sstep(5, 15, sr)) * sstep(-5, 1, sr) * (1 - .8 * gentle * sstep(-60, -78, Z))
    shelf = np.where(sr > 0, 0, np.maximum(-3.2, sr * .42)); h1 = np.where(sr > 0, .2 + land, .2 + shelf) + crag
    sr2 = ss + wob * .8; h2 = np.where(sr2 > 0, .2 + 9.8 * sstep(0, 17, sr2) + 2.4 * sstep(0, 3.0, sr2), .2 + np.maximum(-3.2, sr2 * .45)) + (noise(X, Z, 3.2, 5) - .42) * 3.0 * sstep(-4, 1, sr2)
    h3 = -1.5 + 2.75 * sstep(-9, 10.5, sb) + (noise(X, Z, 9.0, 6) - .5) * .18                                                                        # 모래톱
    h4 = np.where(si > 0, 1.6 * sstep(0, 3, si), np.maximum(-3.2, si * .5)) + (noise(X, Z, 2.8, 7) - .4) * 1.8 * sstep(-3, 1, si)
    h = np.maximum(np.maximum(h1, h2), np.maximum(h3, h4)); flat = 1 - sstep(0, 3.0, D0 - .2); h = h * (1 - flat) + (TOP - .06) * flat
    for cx, cz, r0, r1, y in SITES: w = 1 - sstep(r0, r1, np.hypot(X - cx, Z - cz)); h = h * (1 - w) + y * w
    wt, wy, wm = 0, 0, np.zeros(X.shape)                                                      # 길 밑: 여러 길이 만나는 곳은 가까운 길 높이를 따라요
    for P, w0, w1, low in ((ROAD, 3.4, 9.0, .16), (BR, 3.2, 8.5, .16), (TRAIL, 2.0, 5.5, .55)): d, y = poly_near(P, X, Z); q = 1 / (d + .2) ** 6; wt = wt + q; wy = wy + q * (y - low); wm = np.maximum(wm, 1 - sstep(w0, w1, d))
    w = wm * (1 - flat); h = h * (1 - w) + wy / wt * w
    ap = sdist([(118, -92), (138, -92), (156, -84), (156, -66), (133, -62), (124, -66), (116, -80)], X, Z); w = sstep(-7, .5, ap); h = np.where(ap > -7, h * (1 - w) + (QY - .5) * w, h)   # 부두 앞마당 밑
    return h
HG = terrain(XX, ZZ); STEP = 1.75
def H(x, z):
    """땅 모형의 세모 위 높이를 그대로 읽어요(물건이 뜨거나 묻히지 않게)."""
    fx, fz = (x - GX[0]) / STEP, (z - GZ[0]) / STEP; i, j = int(np.clip(np.floor(fx), 0, len(GX) - 2)), int(np.clip(np.floor(fz), 0, len(GZ) - 2)); fx, fz = fx - i, fz - j; a, b, c, d = HG[j, i], HG[j, i + 1], HG[j + 1, i + 1], HG[j + 1, i]
    return float(a + fx * (b - a) + fz * (c - b)) if fx >= fz else float(a + fz * (d - a) + fx * (c - d))
SD, SB, SS_ = sdist(MAIN, XX, ZZ), sdist(SAND, XX, ZZ), sdist(SMALL, XX, ZZ)
dRO, dBR, dTR = poly_near(ROAD, XX, ZZ)[0], poly_near(BR, XX, ZZ)[0], poly_near(TRAIL, XX, ZZ)[0]
R1, R2, R3 = hx("#dbc098"), hx("#c4aa7c"), hx("#a18862"); WET, SAND1, SAND2 = hx("#7a6a50"), hx("#dcc394"), hx("#cbb081"); G1, G2, LF = hx("#42642a"), hx("#365524"), hx("#5a5a2e"); LAWN1, LAWN2 = hx("#8aa050"), hx("#a59a58")
gyz, gxz = np.gradient(HG, STEP); SLOPE = np.hypot(gyz, gxz); N1, N2, N3 = noise(XX, ZZ, 6.0, 11), noise(XX, ZZ, 2.2, 12), noise(XX, ZZ, 15.0, 13)
def ground_col(j, i):
    h, sl, sd, sb, ss = HG[j, i], SLOPE[j, i], SD[j, i], SB[j, i], SS_[j, i]; x, z = GX[i], GZ[j]; a, b, c = N1[j, i], N2[j, i], N3[j, i]
    if sb > -7 and h < 1.75 and ss < 1.5 and sd < 2.5: col = mix(SAND1, SAND2, a * .8 + b * .2); return mix(hx("#a58c63"), col, float(sstep(-.3, .75, h)))
    rock = mix(mix(R1, R2, float(sstep(.3, .75, a))), R3, float(sstep(.62, .9, b)) * .8); wet = float(1 - sstep(.0, 1.1, h + (b - .5) * .5)); rock = mix(rock, WET, wet * .85)
    k = float(max(sstep(.95, 1.45, sl + (b - .5) * .5) if (h > 1.5) else 1.0, 1 - sstep(4.2, 9.5, sd + (a - .5) * 5) if ss < -1 else 0)) if ss < 0 else float(1 - sstep(5.0, 9.0, ss + (a - .5) * 5))
    g = mix(mix(G1, G2, c), LF, float(sstep(.5, .85, a)) * .55); u, v = Li(x, z)
    if h > TOP - .9 and (-34 < u < 19 and -12 < v < 20 or -34 < u < -1 and -20 < v < 0): g = mix(LAWN1, LAWN2, float(sstep(.35, .8, a * .6 + c * .4))); k = min(k, .0)
    if min(dRO[j, i], dBR[j, i]) < 5.5: k = min(k, .35)
    RKW[j, i] = k
    return mix(g, rock, k)
RKW = np.zeros(HG.shape)                                                                 # 바위인 정도(ground_col 이 적어요)
CG = [[ground_col(j, i) if HG[j, i] > -2.4 else WET for i in range(len(GX))] for j in range(len(GZ))]
JX, JZ = XX.copy(), ZZ.copy(); _r = np.random.default_rng(5); jw = (RKW > .6) * .62; JX += _r.uniform(-1, 1, HG.shape) * jw; JZ += _r.uniform(-1, 1, HG.shape) * jw; HV = HG + _r.uniform(-1, 1, HG.shape) * jw * .75          # 바위 비탈은 들쭉날쭉하게
T = Mesh()                                                                              # 땅(멀리서도 보이게 따로)
IDX = {}
def gv(j, i):
    if (j, i) not in IDX: IDX[(j, i)] = len(T.p); T.p.append(V(JX[j, i], HV[j, i], JZ[j, i])); c = CG[j][i]; c = [v * min(1.0, .60 / c[0]) for v in c] if RKW[j, i] > .15 and SB[j, i] < -7 else nolamp(c); T.c.append(glbkit.tagged(c, 96) if RKW[j, i] > .5 else c if SB[j, i] > -7 and HG[j, i] < 1.9 or HG[j, i] < .3 else glbkit.tagged(c, 123))          # 바위와 풀이 섞이는 자리: 밤에 등불 색으로 잘못 빛나지 않게 조금 어둡게
    return IDX[(j, i)]
for j in range(len(GZ) - 1):
    for i in range(len(GX) - 1):
        q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
        if max(HG[a] for a in q) < -1.5: continue
        for t in ((0, 1, 2), (0, 2, 3)):
            w = [q[k] for k in t]
            if min(RKW[a] for a in w) > .55:                                                  # 바위 면: 면마다 한 색
                c = np.mean([CG[a][b_] for a, b_ in w], 0) * (1 + _r.uniform(-.09, .07)); n = len(T.p); T.p += [V(JX[a], HV[a], JZ[a]) for a in w]; T.c += [facet(np.clip(c, 0, 1))] * 3; T.i += [n, n + 1, n + 2]
            else: T.i += [gv(*a) for a in w]
print("terrain tris", len(T.i) // 3, "top", round(float(HG.max()), 1))

# ── 길 ─────────────────────────────────────────────────────────────
CON, CON2, WOOD, WOOD2, ROPE = hx("#b7b3a9"), hx("#a19d94"), hx("#96694a"), hx("#6d4a31"), hx("#cdb48a"); WHT, WH2, STEEL = hx("#fbfbf8"), hx("#e8e9e5"), hx("#9aa3a8")
def normals(P): T_ = np.gradient(np.array(P)[:, :2], axis=0); T_ /= np.maximum(np.linalg.norm(T_, axis=1, keepdims=True), 1e-9); return np.c_[-T_[:, 1], T_[:, 0]]
def strip_road(P, w, lift=.06):
    N = normals(P)
    for k in range(len(P) - 1):
        a0, a1 = P[k], P[k + 1]; q = [V(a[0] + n[0] * s * w / 2, a[2] + lift, a[1] + n[1] * s * w / 2) for a, n, s in ((a0, N[k], -1), (a1, N[k + 1], -1), (a1, N[k + 1], 1), (a0, N[k], 1))]
        b = len(m.p); m.p += q; m.c += [mix(CON, CON2, soft_t(v[0], v[2], 1.1)) for v in q]; m.i += [b, b + 1, b + 2, b, b + 2, b + 3]
        for e, f in ((q[0], q[1]), (q[3], q[2])): m.beam(e - V(0, .10, 0), f - V(0, .10, 0), .24, .30, shade(CON2, .08))
        if k % 3 == 1: m.beam(q[0] + V(0, .006, 0), q[3] + V(0, .006, 0), .05, .02, shade(CON2, .35))
strip_road(ROAD, 3.6); strip_road(BR[2:], 3.2)
for nm, P, w in (("ROAD", ROAD, 3.6), ("BR", BR[2:], 3.2), ("TRAIL", TRAIL, 1.9)):                                                 # 땅이 길 위로 솟은 곳이 없는지 살펴요
    N = normals(P); bad = [(round(float(P[k][0]), 1), round(float(P[k][1]), 1), round(H(*(P[k][:2] + N[k] * o)) - P[k][2], 2)) for k in range(len(P)) for o in np.linspace(-w / 2, w / 2, 5) if H(*(P[k][:2] + N[k] * o)) > P[k][2] + .03]; print("check", nm, "over", len(bad), bad[:6])
def pipe_rail(P, h=1.0, col=WHT, y=None, step=1.6, bars=(1.0, .62, .28), w=.055, fence=True):
    """쇠 파이프 난간. P = [(x, y, z)]."""
    P = [np.array(p, float) for p in P]
    for a, b in zip(P, P[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        for k in range(n + 1): q = a + (b - a) * k / n; m.beam(q - V(0, .15, 0), q + V(0, h, 0), w * 1.15, w * 1.15, col)
        for f in bars: m.beam(a + V(0, h * f, 0), b + V(0, h * f, 0), w if f < 1 else w * 1.5, w if f < 1 else w * 1.5, col)
        if fence: FENCES.append([round(float(v), 2) for v in (a[0], a[2], b[0], b[2], min(a[1], b[1]) - .4, max(a[1], b[1]) + h)])
def road_side(P, i0, i1, side, w, skip=()):
    N = normals(P); return [V(P[k][0] + N[k][0] * side * w, P[k][2] + .06, P[k][1] + N[k][1] * side * w) for k in range(i0, i1, 2) if not any(a <= k <= b for a, b in skip)]
nR = len(ROAD); near_i = lambda P, x, z: int(np.hypot(P[:, 0] - x, P[:, 1] - z).argmin())
i_of, i_top, i_J = near_i(ROAD, 74, -33), near_i(ROAD, 59, 0), near_i(ROAD, 105, -46)
pipe_rail(road_side(ROAD, i_J + 5, nR - 1, -1, 2.1), col=STEEL)                                          # 비탈 아래쪽
pipe_rail(road_side(BR, near_i(BR, 98, -8), len(BR) - 2, -1, 1.95), col=STEEL)

# ── 부두 ────────────────────────────────────────────────────────────
Qc, Qd = hx("#bcb7ab"), hx("#a59f92")
def slab_poly(P, y0, y1, col, col2):
    """볼록한 콘크리트 판: 윗면은 얼룩, 옆면은 물때."""
    c = np.mean(np.array(P, float), 0)
    for a, b in zip(P, P[1:] + P[:1]):
        n = max(1, int(np.hypot(b[0] - a[0], b[1] - a[1]) / 4))
        for k in range(n):
            p, q = (np.array(a) + (np.array(b) - np.array(a)) * t / n for t in (k, k + 1)); m.quad(V(p[0], y1, p[1]), V(q[0], y1, q[1]), V(q[0], y1 - 1.3, q[1]), V(p[0], y1 - 1.3, p[1]), shade(col2, .06)); m.quad(V(p[0], y1 - 1.3, p[1]), V(q[0], y1 - 1.3, q[1]), V(q[0], y0, q[1]), V(p[0], y0, p[1]), hx("#6f6a58"))
            for r in range(3):
                f0, f1 = r / 3, (r + 1) / 3; w = [c * (1 - f) + g * f for f, g in ((f0, p), (f1, p), (f1, q), (f0, q))]; i = len(m.p); m.p += [V(v[0], y1, v[1]) for v in w]; m.c += [mix(col, col2, soft_t(v[0], v[1], .8)) for v in w]; m.i += [i, i + 1, i + 2, i, i + 2, i + 3]
def quay(a, b, w, y=QY, ext0=0.0, ext1=0.0, cut=0.0, cutn=0.0):
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]]); a, b = a - u * ext0, b + u * ext1; P = [tuple(a - n * w / 2), tuple(b - n * w / 2), tuple(b + n * w / 2), tuple(a + n * w / 2)]; slab_poly(P, -3.4, y, Qc, Qd)
    for s in (-1, 1): p, q = a + n * s * (w / 2 - .14), b - u * (cut if s < 0 else max(cut, cutn)) + n * s * (w / 2 - .14); m.beam(V(p[0], y + .07, p[1]), V(q[0], y + .07, q[1]), .28, .16, hx("#d8c24a") if s > 0 else shade(Qd, .05))
    return u, n
uA, nA = quay(PIER_A, PIER_B, 7.4, ext1=3.0, cutn=5.3); uB, nB = quay(PIER_B, PIER_C, 5.6, y=QY - .035, ext0=-3.8, ext1=2.0, cut=8.0)                  # u: A 는 뭍 쪽, B 는 북쪽
APR = [(119, -88), (137, -91), (154, -83), (152.5, -68.5), (134, -64.5), (123.5, -68.5), (117.5, -77)]; slab_poly(APR, -2.0, QY - .07, Qc, Qd)
side_A = lambda t, s: np.array(PIER_A) + uA * t + nA * s
pipe_rail([V(q[0], QY, q[1]) for q in (side_A(1.0, -3.4), side_A(47.5, -3.4))], col=STEEL)                                      # 남쪽(바깥 바다) 난간
pipe_rail([V(q[0], QY, q[1]) for q in (side_A(.4, 3.4), side_A(.4, -3.4))], col=STEEL); pipe_rail([V(q[0], QY, q[1]) for q in (side_A(40.5, 3.4), side_A(44.5, 3.4))], col=STEEL)
b0, b1 = np.array(PIER_B) + uB * -2.0, np.array(PIER_C) - uB * 4.0; pipe_rail([V(*(lambda q: (q[0], QY, q[1]))(b0 + uB * 4.5 + nB * 2.65 * 1)), V(*(lambda q: (q[0], QY, q[1]))(b1 + nB * 2.65))], col=STEEL); pipe_rail([V(*(lambda q: (q[0], QY, q[1]))(side_A(47.5, -3.4))), V(*(lambda q: (q[0], QY, q[1]))(b0 + uB * 6 - nB * 2.65)), V(*(lambda q: (q[0], QY, q[1]))(b1 - nB * 2.65))], col=STEEL)
for t in np.arange(4, 40, 5.0):                                                                    # 배 매는 말뚝과 타이어
    q = side_A(t, 2.9); m.cyl(q, .17, .15, QY, QY + .42, hx("#2f3438"), seg=10); m.cyl(q, .25, .25, QY + .42, QY + .55, hx("#2f3438"), seg=10); p = side_A(t + 2.2, 3.86); tire(m, (p[0], .75, p[1]), (uA[0], 0, uA[1]), (0, 1, 0), r=.48, tube_r=.15)
def board(x, z, yaw, t1, s1, w=2.2, h=1.3, y=None, roof=False, bg="#efe6cd", fg="#3b2a1c", edge="#8a5f3e", leg=WOOD2, up=.75, both=False):
    """두 기둥 안내판."""
    y = H(x, z) + .02 if y is None else y; c, s = np.cos(yaw), np.sin(yaw)
    for q in (-w / 2, w / 2): m.box((x + q * c, y - .2, z - q * s), (.12, h + up + .35, .12), leg, yaw=yaw)
    m.box((x, y + up, z), (w + .1, h, .09), shade(leg, .05), yaw=yaw)
    if roof: m.box((x, y + up + h + .14, z), (w + .7, .09, .62), shade(leg, .2), yaw=yaw)
    for k in ((1, -1) if both else (1,)): SIGNS.append({"t": t1, "s": s1, "at": [round(x + s * .055 * k, 3), round(y + up + h / 2, 3), round(z + c * .055 * k, 3)], "yaw": round(float(yaw + (0 if k > 0 else PI)), 3), "w": round(w - .1, 2), "h": round(h - .1, 2), "bg": bg, "fg": fg, "edge": edge})
def ticket_house(x, z, yaw, y):
    t = SMesh(); t.box((0, -.1, 0), (6.6, .25, 5.6), hx("#a7a197")); t.box((0, .15, 0), (6.0, 2.9, 5.0), WHT); t.box((0, .15, 0), (6.05, .5, 5.05), hx("#3f7fae")); t.box((0, 3.05, 0), (6.8, .28, 5.8), hx("#4a87b3")); t.box((-1.4, 1.2, 2.5), (1.9, 1.15, .1), hx("#6f93a8")); t.box((-1.4, 1.05, 2.62), (2.1, .08, .4), hx("#d7d4c8"))
    t.box((1.6, .18, 2.5), (1.1, 2.15, .1), hx("#5d7f92")); t.box((1.6, .18, 2.52), (1.3, 2.3, .04), WH2); [t.box((s * 3.0, 1.3, q), (.1, 1.0, 1.1), hx("#6f93a8")) for s in (-1, 1) for q in (-1.1, 1.1)]
    t.box((0, 2.5, 3.2), (6.2, .10, 1.6), hx("#e8ecee")); [t.cyl((q, 3.85), .05, .05, .1, 2.5, STEEL, seg=6) for q in (-2.8, 2.8)]; place(m, t, x, y, z, yaw=yaw); c, s = np.cos(yaw), np.sin(yaw)
    SIGNS.append({"t": "팔미도 선착장", "at": [round(x + s * 4.02, 3), round(y + 2.72, 3), round(z + c * 4.02, 3)], "yaw": round(yaw, 3), "w": 3.6, "h": .46, "bg": "#3f7fae", "fg": "#ffffff", "edge": "#3f7fae"}); m.box((x + s * 3.97, y + 2.49, z + c * 3.97), (3.7, .48, .06), hx("#3f7fae"), yaw=yaw)
ticket_house(125.5, -83.0, np.radians(62), QY - .07)
def name_stone(x, z, yaw, y):
    """섬 이름돌: 바위 위에 새긴 '팔미도'."""
    c, s = np.cos(yaw), np.sin(yaw); m.box((x, y - .1, z), (4.2, .42, 2.0), hx("#a8a294"), yaw=yaw); nn = 15; F_ = [V(1.9 * np.sign(np.cos(q)) * abs(np.cos(q)) ** .72 * rnd.u(.92, 1.06), 1.28 + 1.22 * np.sign(np.sin(q)) * abs(np.sin(q)) ** .8 * rnd.u(.90, 1.08), 0) for q in np.linspace(0, 2 * PI, nn + 1)[:-1]]; W3 = lambda p, dz, k: V(x + p[0] * k * c + dz * s, y + 1.28 + (p[1] - 1.28) * k, z - p[0] * k * s + dz * c); BC_ = hx("#b0a48c")
    for j in range(nn):
        a, b = F_[j], F_[(j + 1) % nn]; cc = shade(BC_, rnd.u(0, .14)); m.quad(W3(a, -.42, .94), W3(b, -.42, .94), W3(b, .12, 1.0), W3(a, .12, 1.0), facet(cc)); m.quad(W3(a, .12, 1.0), W3(b, .12, 1.0), W3(b, .46, .84), W3(a, .46, .84), facet(tint(cc, .06))); m.tri(W3(V(0, 1.28, 0), .50, 1), W3(a, .46, .84), W3(b, .46, .84), facet(tint(BC_, .08))); m.tri(W3(V(0, 1.28, 0), -.50, 1), W3(a, -.42, .94), W3(b, -.42, .94), facet(shade(BC_, .1)))
    m.box((x + s * .42, y + .80, z + c * .42), (2.5, 1.05, .28), hx("#c5bca8"), yaw=yaw)
    SIGNS.append({"t": "팔미도", "s": "우리나라 첫 등대가 있는 섬", "at": [round(x + s * .575, 3), round(y + 1.325, 3), round(z + c * .575, 3)], "yaw": round(yaw, 3), "w": 2.4, "h": .96, "bg": "#c5bca8", "fg": "#2b2620", "edge": "#a99f8a"})
    for k in range(8): a = k * .8; ellipsoid(m, (x + 2.3 * np.cos(a), y + .05, z + 1.25 * np.sin(a)), (.34, .24, .3), a, hx("#9d907a"), n=7, k=4)
name_stone(131.6, -69.6, np.radians(58), QY - .07)
board(141.5, -87.2, np.radians(205), "팔미도 안내", "선착장 → 광장 → 옛 사무실 → 등대", 2.5, 1.4, QY - .07, True, bg="#f3ead2")
for x, z, a in ((146.5, -84.5, 2.6), (149.5, -80.5, 2.1), (120.8, -73.6, 1.05)): bench(m, x, z, a, QY - .07)
for q in (side_A(16.0, -2.75), side_A(31, -2.75), side_A(44, -2.75), np.array(PIER_B) + uB * 16 - nB * 2.1, np.array(PIER_B) + uB * 34 - nB * 2.1, np.array((151, -72)), np.array((121.5, -80.5))): lamp(m, float(q[0]), float(q[1]), QY - .04)
for k in range(5): q = side_A(35 + (k % 3) * 1.0, -2.4 + (k // 3) * .7); m.box((q[0], QY + (0 if k < 3 else .0), q[1]), (.8, .55, .6), hx(("#2f6db5", "#d8703a", "#3d8a4a", "#e0c24a", "#2f6db5")[k]), yaw=.3 * k)
q = side_A(21.5, -3.1); m.box((q[0], QY, q[1]), (.12, 1.35, .7), WHT, yaw=-np.arctan2(uA[1], uA[0])); life_ring(m, (q[0] + nA[0] * .12, QY + 1.0, q[1] + nA[1] * .12), (uA[0], 0, uA[1]), (0, 1, 0), r=.3, tube=.08)

# 유람선 (앞 = +x). 남색 배 밑과 하얀 2층 객실, 조타실, 위층 난간 갑판. 회사 이름은 넣지 않았어요
def cruise_ship(t, L_=33.0, B=8.0):
    N_, W_, D_ = hx("#1f3a63"), WHT, hx("#b9bfc2"); us = np.linspace(-L_ / 2, L_ / 2, 24); rings = []
    half = lambda u: B / 2 * (max(0.0, 1 - max(0.0, (u - L_ * .16) / (L_ * .34)) ** 2.1) ** .62 * (1 - .10 * max(0, -u / (L_ / 2)) ** 3)) + .03; sheer = lambda u: 2.15 + 1.15 * max(0, (u - 2) / (L_ / 2 - 2)) ** 2
    for u in us: w, s = half(u), sheer(u); rake = .9 * max(0, u / (L_ / 2)) ** 4; rings.append(np.array([(u - rake, -1.3, 0), (u - rake * .8, -.9, w * .72), (u - rake * .5, 0, w * .95), (u - rake * .4, .25, w * .97), (u, s - .5, w), (u, s, w * 1.01), (u, s, -w * 1.01), (u, s - .5, -w), (u - rake * .4, .25, -w * .97), (u - rake * .5, 0, -w * .95), (u - rake * .8, -.9, -w * .72)]))
    from figures import loft, flat
    cols = [hx("#a23b33"), hx("#a23b33"), W_, N_, W_, D_, W_, N_, W_, hx("#a23b33"), hx("#a23b33")]; loft(t, rings, lambda a, j: cols[j]); flat(t, list(rings[0]), N_)
    for v in (-1, 1):                                                                              # 뱃전 난간과 방현재
        P = [V(u, sheer(u), v * half(u) * .97) for u in us]
        for a, b in zip(P, P[1:]): [t.beam(a + V(0, h, 0), b + V(0, h, 0), .05, .05, W_) for h in (.95, .5)]
        for p in P[::2]: t.beam(p, p + V(0, .95, 0), .05, .05, W_)
        for u in np.arange(-12, 9, 4.2): tire(t, (u, 1.15, v * (half(u) + .16)), (1, 0, 0), (0, 1, 0), r=.42, tube_r=.13)
    y1 = 2.2; t.box((-2.6, y1, 0), (21.5, 2.55, 6.5), W_); t.box((-2.6, y1 + 2.55, 0), (23.0, .16, 7.3), W_, top=hx("#c4cacc"))        # 1층 객실
    for v in (-1, 1):
        for k in range(9): t.box((-11.6 + k * 2.25, y1 + .95, v * 3.26), (1.75, 1.0, .06), hx("#5d8aa3"))
        t.box((-2.6, y1 + .28, v * 3.27), (21.4, .28, .05), hx("#2f6fa8"))
    for v in (-1, 1):                                                                              # 창틀과 문, 흰 물받이 줄
        for k in range(9): [t.box((-11.6 + k * 2.25 + e, y1 + .9, v * 3.28), (.07, 1.1, .06), WHT) for e in (-.93, .93)]; t.box((-11.6 + k * 2.25, y1 + 1.98, v * 3.28), (1.95, .07, .06), hx("#c9d0d3")); t.box((-11.6 + k * 2.25, y1 + .87, v * 3.29), (1.95, .06, .10), hx("#c9d0d3"))
        t.box((7.55, y1 + .05, v * 3.27), (.9, 2.0, .06), hx("#dfe4e6")); t.box((7.55, y1 + 1.2, v * 3.30), (.5, .6, .05), hx("#5d8aa3")); t.box((7.2, y1 + 1.0, v * 3.33), (.05, .25, .05), hx("#7b848a"))
    t.box((8.17, y1 + .95, 0), (.06, 1.0, 5.2), hx("#5d8aa3")); [t.box((8.20, y1 + .9, q), (.06, 1.1, .08), WHT) for q in (-1.3, 0, 1.3)]; t.box((-13.38, y1 + .05, 0), (.06, 2.05, 1.2), hx("#5d8aa3")); [t.box((q, 2.17, 0), (1.3, .5, 1.0), hx("#dfe4e6"), top=hx("#aeb7bb")) for q in (10.4,)]; t.cyl((12.6, 0), .28, .28, 2.5, 3.3, hx("#7b848a"), seg=10); t.beam(V(12.6, 3.15, -.7), V(12.6, 3.15, .7), .22, .22, hx("#4a5358"))
    y2 = y1 + 2.71; t.box((2.8, y2, 0), (8.6, 2.35, 5.6), W_); [t.box((2.8, y2 + .3, v * 2.81), (8.5, .22, .05), hx("#2f6fa8")) for v in (-1, 1)]; t.box((2.8, y2 + 2.35, 0), (9.8, .14, 6.6), W_, top=hx("#c4cacc"))           # 2층 객실
    for v in (-1, 1): [t.box((-.2 + k * 2.0, y2 + .8, v * 2.81), (1.55, 1.0, .06), hx("#5d8aa3")) for k in range(4)]
    for u in (8.42, 7.12): t.box((u if u < 8 else 7.13, y2 + .85, 0), (.08, 1.0, 5.0), hx("#5d8aa3"))
    y3 = y2 + 2.49; t.box((3.6, y3, 0), (4.0, 2.1, 4.4), W_); t.box((3.9, y3 + 2.1, 0), (5.2, .14, 5.2), hx("#2f6fa8")); t.box((5.62, y3 + .75, 0), (.08, .95, 4.0), hx("#4f7d96")); [t.box((3.9, y3 + .75, v * 2.21), (2.9, .95, .06), hx("#4f7d96")) for v in (-1, 1)]   # 조타실
    for u0, u1, w, y in ((-13.9, -1.6, 3.5, y2), (-1.6, 1.4, 3.1, y3)):                                              # 위층 갑판 난간
        for v in (-1, 1): [t.beam(V(u0, y + h, v * w), V(u1, y + h, v * w), .05, .05, W_) for h in (1.0, .66, .33)]; [t.beam(V(u, y, v * w), V(u, y + 1.0, v * w), .05, .05, W_) for u in np.arange(u0, u1 + .1, 1.4)]
        [t.beam(V(u0, y + h, -w), V(u0, y + h, w), .05, .05, W_) for h in (1.0, .66, .33)]
    [t.box((u, y2 + .02, v * 1.7), (1.5, .42, .5), hx("#d8703a")) for u in (-11.5, -9, -6.5, -4) for v in (-1, 1)]; [t.beam(V(u, y2, v * 3.2), V(u, y2 + 2.3, v * 3.2), .07, .07, W_) for u in (-13, -8, -3) for v in (-1, 1)]; t.box((-7.9, y2 + 2.3, 0), (11.4, .08, 7.0), hx("#e9eef0"))   # 갑판 의자와 차양
    t.cyl((2.4, 0), .10, .05, y3 + 2.2, y3 + 6.4, W_, seg=8); t.beam(V(2.4, y3 + 4.6, -1.3), V(2.4, y3 + 4.6, 1.3), .07, .07, W_); t.box((2.9, y3 + 3.2, 0), (.25, .16, 1.7), hx("#2a2d31")); sphere(t, 2.4, y3 + 6.45, 0, .12, hx("#f2d48a"), seg=8, rings=4); t.cyl((-.2, 1.2), .36, .30, y3, y3 + 1.6, hx("#2f6fa8"), seg=12)
    for v in (-1, 1): [life_ring(t, (u, y2 + 1.5, v * 2.9), (1, 0, 0), (0, 1, 0), r=.33, tube=.08) for u in (.8, 4.8)]
    t.cyl((L_ / 2 - 1.6, 0), .05, .04, 3.2, 5.0, W_, seg=6); t.box((L_ / 2 - 3.2, 2.7, 0), (1.0, .6, .8), hx("#7b848a"))
SHIP = build(cruise_ship)
SHIP2 = build(cruise_ship)
for u, v, y, a in ((-10, 1.0, 4.93, 1.2), (-5.4, .4, 4.93, .2)): crowd_person(SHIP, u, v, a, rnd, y=y)
sc = side_A(23.0, 3.7 + .75 + 4.0); PARTS.append(("cruise-ship", "ship", SHIP, (float(sc[0]), WY, float(sc[1])), float(-np.arctan2(-uA[1], -uA[0])), {"kind": "bob", "phase": .7}))
for t_ in (27.0,):                                                                                 # 배다리(발판)
    a, b = side_A(t_, 3.2), side_A(t_, 5.0); m.beam(V(a[0], QY + .06, a[1]), V(b[0], QY + .06, b[1]), 1.5, .08, hx("#8f979b"))
for t0, t1 in ((9.0, 6.4), (39.0, 40.4)): a, b = side_A(t0, 2.9), side_A(t1, 5.4); mid = (a + b) / 2; m.beam(V(a[0], QY + .4, a[1]), V(mid[0], QY + .35, mid[1]), .06, .06, hx("#d8d2c0")); m.beam(V(mid[0], QY + .35, mid[1]), V(b[0], QY + .95, b[1]), .06, .06, hx("#d8d2c0"))

# ── 바위 ────────────────────────────────────────────────────────────
def rock(t, x, y, z, r, col=None, flatk=.7):
    """모난 바위: 울퉁불퉁한 다면체."""
    a0, n = rnd.u(0, 6.28), 6 + rnd.i(3); col = col or mix(R1, R3, rnd.u(0, 1)); lv = [(-.5, .82), (.12, 1.0), (.62, .66)]; G = []
    for f, k in lv: G.append([V(x + r * k * rnd.u(.78, 1.16) * np.cos(a0 + 2 * PI * q / n), y + r * flatk * f + rnd.u(-.08, .08) * r, z + r * k * rnd.u(.78, 1.16) * np.sin(a0 + 2 * PI * q / n)) for q in range(n)])
    tp = V(x + rnd.u(-.15, .15) * r, y + r * flatk * .86, z + rnd.u(-.15, .15) * r)
    for q in range(n):
        p = (q + 1) % n; c = shade(col, rnd.u(0, .16)); t.quad(G[0][q], G[0][p], G[1][p], G[1][q], facet(shade(c, .18))); t.quad(G[1][q], G[1][p], G[2][p], G[2][q], facet(c)); t.tri(G[2][q], G[2][p], tp, facet(tint(c, .10)))
def near_road(x, z, pad):
    for P, w in ((ROAD, 2.4), (BR, 2.3), (TRAIL, 1.5)):
        if np.hypot(P[:, 0] - x, P[:, 1] - z).min() < w + pad: return True
    return False
def on_pier(x, z, pad=1.0):
    for a, b, w in ((PIER_A, np.array(PIER_B) + uA * 3, 3.7), (PIER_B, PIER_C, 2.8)):
        a, b = np.array(a), np.array(b); e = b - a; t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e), 0, 1)
        if np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1]) < w + pad: return True
    return sdist(APR, np.array([x]), np.array([z]))[0] > -pad
RK = Mesh(); nr = 0; RKL = []
def bilin(A, x, z): i, j = int(np.clip((x - GX[0]) / STEP, 0, len(GX) - 1)), int(np.clip((z - GZ[0]) / STEP, 0, len(GZ) - 1)); return A[j, i]
for _ in range(12000):
    x, z = rnd.u(-95, 268), rnd.u(-182, 126); s1, s2, sb = bilin(SD, x, z), bilin(SS_, x, z), bilin(SB, x, z); y = H(x, z)
    if not (-6 < s1 < 9 or -6 < s2 < 8) or y < -1.4 or (sb > -3 and s1 < 4 and s2 < 2) or on_pier(x, z, 1.4) or near_road(x, z, 1.2) or nr >= 760: continue
    r = rnd.u(.45, 1.5) if rnd.chance(.75) else rnd.u(1.5, 3.0); c = mix(R1, R2, rnd.u(0, 1.0)) if rnd.chance(.8) else mix(R2, R3, rnd.u(.2, 1)); fk = rnd.u(.55, .95); ym = min(H(x + r * .78 * np.cos(q * PI / 4), z + r * .78 * np.sin(q * PI / 4)) for q in range(8))      # 비탈에서는 낮은 쪽 땅에 앉혀요(아래가 허공으로 뜨지 않게)
    if y - ym > r * 1.15: continue
    ye = ym + r * .16; rock(RK, x, ye, z, r, mix(WET, c, float(sstep(-.4, 1.0, ye + r * .3))), fk); nr += 1; RKL.append((x, z, r))
ii = ISLET[1]
for _ in range(16): x, z = np.array(ISLET[rnd.i(5)]) + np.array([rnd.u(-5, 5), rnd.u(-4, 4)]); rock(RK, x, max(-.5, H(x, z)), z, rnd.u(.8, 2.4))
for _ in range(90):                                                                                  # 모래톱의 자갈과 조가비
    x, z = rnd.u(110, 200), rnd.u(-135, -78)
    if bilin(SB, x, z) > -2 and -.2 < H(x, z) < 1.6 and not on_pier(x, z, .5): rock(RK, x, H(x, z) + .02, z, rnd.u(.10, .32))
print("rocks", nr)

# ── 등대역사관(3층) ──────────────────────────────────────────────────────
def history_hall(x, z, yaw, y):
    t = SMesh(); W, D, fh = 15.0, 9.0, 3.15; t.box((0, -.4, 0), (W + 1.6, .5, D + 1.6), hx("#b5b0a5")); GL = hx("#6f93a8")
    for f in range(3):
        w = W if f < 2 else W * .62; ox = 0 if f < 2 else -W * .19; y0 = .1 + f * fh; t.box((ox, y0, 0), (w, fh, D if f < 2 else D * .82), WHT); t.box((ox, y0 + fh - .28, 0), (w + .24, .3, (D if f < 2 else D * .82) + .24), hx("#dfe2e0")); d = (D if f < 2 else D * .82) / 2
        for s in (-1, 1):
            for k in range(6 if f < 2 else 4):
                q = ox - w / 2 + (k + .5) * w / (6 if f < 2 else 4)
                if f == 0 and s > 0 and 2 <= k <= 3: continue
                t.box((q, y0 + .95, s * (d + .01)), (1.65, 1.35, .08), hx("#c9cdca")); t.box((q, y0 + 1.03, s * (d + .04)), (1.45, 1.19, .06), GL); t.box((q, y0 + 1.03, s * (d + .075)), (.05, 1.19, .03), WHT); t.box((q, y0 + .86, s * (d + .1)), (1.8, .08, .22), hx("#c9cdca"))
        for s in (-1, 1): [t.box((ox + s * (w / 2 + .01), y0 + .95, q), (.08, 1.3, 1.4), GL) for q in (-2.2, 2.2)]
    t.box((0, .1, D / 2 + .02), (4.6, 2.7, .1), hx("#4a5358")); [t.box((q, .16, D / 2 + .07), (1.0, 2.5, .05), hx("#7fa3b5")) for q in (-1.65, -.55, .55, 1.65)]; t.box((0, 2.86, D / 2 + 1.2), (6.2, .2, 2.5), WHT, top=hx("#cfd3d2")); [t.cyl((q, D / 2 + 2.1), .1, .1, .1, 2.86, WHT, seg=10) for q in (-2.7, 2.7)]
    yr = .1 + 2 * fh; [t.beam(V(2.4, yr + h, s * 4.3), V(7.3, yr + h, s * 4.3), .05, .05, STEEL) for h in (.95, .5) for s in (-1, 1)]; [t.beam(V(7.3, yr + h, -4.3), V(7.3, yr + h, 4.3), .05, .05, STEEL) for h in (.95, .5)]; [t.beam(V(q, yr, s * 4.3), V(q, yr + .95, s * 4.3), .05, .05, STEEL) for q in (2.4, 4.0, 5.6, 7.3) for s in (-1, 1)]
    t.box((-4.5, .1 + 3 * fh, .5), (2.2, 1.1, 1.8), hx("#c5c9c8")); [t.box((s * 4.4, .1, D / 2 + .55), (1.1, .5, .8), hx("#9a6b4a")) for s in (-1, 1)]; [bush_mark(t, s * 4.4, .55, D / 2 + .55, .5, "shrub") for s in (-1, 1)]
    [t.box((0, -.02 - k * .15, D / 2 + 2.5 + k * .34), (6.4, .15, .36), hx("#b5b0a5")) for k in range(1)]; place(m, t, x, y, z, yaw=yaw); c, s = np.cos(yaw), np.sin(yaw)
    def at(u, v, h): return [round(x + u * c + v * s, 3), round(y + h, 3), round(z - u * s + v * c, 3)]
    SIGNS.append({"t": "팔미도 등대역사관", "at": at(0, D / 2 + .16, 3.0 + .72), "yaw": round(yaw, 3), "w": 6.2, "h": .8, "bg": "#f4f4f0", "fg": "#234b6e", "edge": "#f4f4f0"}); m.box(tuple(at(0, D / 2 + .08, 3.30)), (6.3, .86, .1), WHT, yaw=yaw)
    for q, a, b, bg in ((-6.05, "불빛의 역사", "1903 → 2003", "#2f5f7f"), (6.05, "바다의 길잡이", "항로표지 이야기", "#8a5a34")): SIGNS.append({"t": a, "s": b, "at": at(q, D / 2 + .19, 4.95), "yaw": round(yaw, 3), "w": 1.9, "h": 1.0, "bg": bg, "fg": "#ffffff", "edge": bg})
YM = np.radians(83.0); history_hall(MUX, MUZ, YM, MUY)
def fore(x0, z0, w, d, yaw, y, col, col2, nx=8, nz=4):
    c, s = np.cos(yaw), np.sin(yaw)
    for i in range(nx):
        for j in range(nz):
            q = [(-w / 2 + w * (i + a) / nx, -d / 2 + d * (j + b) / nz) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; P = [V(x0 + u * c + v * s, y, z0 - u * s + v * c) for u, v in q]; b = len(m.p); m.p += P; m.c += [mix(col, col2, soft_t(p[0], p[2], .7)) for p in P]; m.i += [b, b + 1, b + 2, b, b + 2, b + 3]
fx, fz = MUX + np.sin(YM) * 7.6, MUZ + np.cos(YM) * 7.6; fore(fx, fz, 15.0, 6.0, YM, MUY + .035, CON, CON2)

# ── 등대 옛 사무실(하얀 박공집)과 직원 숙소 ─────────────────────────────────────────
TIL, TIL2 = hx("#57534f"), hx("#6a5d52")
def gable_house(t, w, d, h, rise, wall=WHT, roof=TIL, front_open=True):
    """박공 앞면이 +z. 문이 열려 안이 보여요."""
    t.box((0, -.5, 0), (w + .5, .62, d + .5), hx("#9fb0bd")); FL = .14; t.box((0, .12, 0), (w - .1, .03, d - .1), hx("#a78058")); zf = d / 2; dw = 1.7
    if front_open:
        for s in (-1, 1): t.box((s * (w / 4 + dw / 4), .12, zf - .08), (w / 2 - dw / 2, h, .16), wall)
        t.box((0, 2.35, zf - .08), (dw + .02, h - 2.23, .16), wall)
        for s in (-1, 1): t.box((s * (w / 2 - .08), .12, 0), (.16, h, d), wall)
        t.box((0, .12, -zf + .08), (w, h, .16), wall); t.box((0, .14 + h - .1, 0), (w - .1, .05, d - .1), hx("#d9cdb4"))
        for s in (-1, 1):                                                                             # 활짝 연 하얀 문짝(유리 여덟 칸)
            g = SMesh(); g.box((s * .42, .0, 0), (.84, 2.2, .06), WHT); [g.box((s * .42 + (k - .5) * .34, 1.12 + r * .32, 0), (.27, .26, .075), hx("#6f93a8")) for k in (0, 1) for r in range(3)]; g.box((s * .42, .2, 0), (.6, .6, .075), hx("#dfe2e0")); place(t, g, s * dw / 2, .14, zf + .02, yaw=-s * 1.15)
    else: t.box((0, .12, 0), (w, h, d), wall)
    yt = .12 + h
    for s in (-1, 1): t.tri(V(-w / 2, yt, s * (zf - .02)), V(w / 2, yt, s * (zf - .02)), V(0, yt + rise, s * (zf - .02)), wall)
    e = .55; o = .55; sl = rise / (w / 2)
    for s in (-1, 1):
        a, b = V(s * (w / 2 + e), yt - e * sl + .06, zf + o), V(s * (w / 2 + e), yt - e * sl + .06, -zf - o); c, dd = V(0, yt + rise + .06, -zf - o), V(0, yt + rise + .06, zf + o); n = 14
        for k in range(n): f0, f1 = k / n, (k + 1) / n; q = [a + (b - a) * f0, a + (b - a) * f1, dd + (c - dd) * f1, dd + (c - dd) * f0]; t.quad(*q, roof if k % 2 else shade(roof, .1)); t.beam(q[0] + V(0, .04, 0), q[3] + V(0, .04, 0), .09, .08, shade(roof, .2))
        for zz in (zf + o, -zf - o): t.beam(V(s * (w / 2 + e), yt - e * sl - .02, zz), V(0, yt + rise - .02, zz), .09, .24, WHT); t.beam(V(s * (w / 2 + e) * .92, yt - e * sl * .92 - .19, zz - .05 * np.sign(zz)), V(0, yt + rise - .22, zz - .05 * np.sign(zz)), .06, .13, hx("#3a4652"))
    t.beam(V(0, yt + rise + .1, zf + o), V(0, yt + rise + .1, -zf - o), .26, .18, shade(roof, .3)); return zf
def old_office(x, z, yaw, y):
    t = SMesh(); w, d = 6.4, 8.0; zf = gable_house(t, w, d, 2.75, 1.45)
    for k in range(9): t.beam(V(-1.45 + k * .36, 2.72, zf + .02), V(-1.45 + k * .36, 2.44, zf + 1.05), .32, .07, hx("#8a6a52") if k % 2 else hx("#6f5c50"))                                  # 문 위 기와 눈썹지붕
    [t.beam(V(s * 1.5, 2.40, zf + .95), V(s * 1.5, 1.85, zf + .05), .08, .08, WHT) for s in (-1, 1)]; [t.box((s * 2.45, 1.05, zf + .0), (.85, 1.05, .1), WH2) for s in (-1, 1)]; [t.box((s * 2.45, 1.12, zf + .03), (.7, .9, .08), hx("#6f93a8")) for s in (-1, 1)]; [t.box((s * 2.45, 1.12, zf + .08), (.04, .9, .03), WHT) for s in (-1, 1)]
    for s in (-1, 1): [t.box((s * (w / 2 + .01), 1.0, q), (.1, 1.15, 1.25), WH2) for q in (-2, 1.2)]; [t.box((s * (w / 2 + .04), 1.08, q), (.09, 1.0, 1.1), hx("#6f93a8")) for q in (-2, 1.2)]
    # 안: 책상에서 일지를 쓰는 등대원, 등을 든 등대원(인형 재현), 선반의 등불들, 등명기, 벽시계
    Y0 = .15; WD = hx("#6b4a2f"); t.box((-.9, Y0 + .72, .9), (1.9, .07, .85), WD); [t.box((-.9 + a * .85, Y0, .9 + b * .34), (.09, .72, .09), WD) for a in (-1, 1) for b in (-1, 1)]; t.box((-1.0, Y0 + .79, 1.0), (.55, .03, .38), hx("#f2ead2")); t.box((-1.0, Y0 + .82, 1.0), (.02, .012, .38), hx("#8a7a5a")); t.cyl((-.35, .8), .07, .05, Y0 + .79, Y0 + .95, hx("#b88a3a"), seg=8); sphere(t, -.35, Y0 + 1.03, .8, .09, hx("#f2d48a"), seg=8, rings=5)
    t.box((-1.0, Y0 + .42, .15), (.5, .06, .5), WD); [t.box((-1.0 + a * .2, Y0, .15 + b * .2), (.06, .42, .06), WD) for a in (-1, 1) for b in (-1, 1)]
    for r in range(3): t.box((1.9, Y0 + .6 + r * .62, -.6), (.45, .05, 2.6), WD); [t.cyl((1.9, -1.6 + k * .55), .10, .08, Y0 + .65 + r * .62, Y0 + .95 + r * .62, hx(("#b88a3a", "#7f8a90", "#a23b33", "#3f6f8f")[(k + r) % 4]), seg=8) for k in range(4)]
    t.cyl((.9, -1.5), .42, .36, Y0, Y0 + .8, hx("#4a5358"), seg=12); [t.cyl((.9, -1.5), .30 + .10 * np.sin((k + .5) / 6 * PI), .30 + .10 * np.sin((k + 1.5) / 6 * PI), Y0 + .8 + k * .13, Y0 + .93 + k * .13, hx("#8fc0c9") if k % 2 else hx("#b9d8da"), seg=14, cap=False) for k in range(5)]; t.cyl((.9, -1.5), .34, .1, Y0 + 1.45, Y0 + 1.68, hx("#b88a3a"), seg=12)
    t.box((-1.6, 1.75, -3.78), (.62, .62, .06), WD); t.box((-1.6, 1.81, -3.74), (.5, .5, .04), hx("#f4efe0")); t.beam(V(-1.6, 2.06, -3.71), V(-1.6, 2.24, -3.71), .02, .02, hx("#1d1f22")); t.beam(V(-1.6, 2.06, -3.71), V(-1.48, 2.0, -3.71), .02, .02, hx("#1d1f22"))
    t.box((.6, 1.35, -3.79), (1.5, 1.0, .05), hx("#cfe0e6")); t.quad(V(.2, 1.6, -3.755), V(.9, 1.7, -3.755), V(.8, 2.1, -3.755), V(.3, 2.15, -3.755), hx("#c9b98a"))                                               # 벽의 바닷길 그림
    [t.box((q * 1.0, .0 - .14, zf + .62), (2.4, .16, .9), hx("#a9a294")) for q in (0,)]; place(m, t, x, y, z, yaw=yaw); c, s = np.cos(yaw), np.sin(yaw); g = lambda u, v: (x + u * c + v * s, z - u * s + v * c)
    a = g(-1.0, .2); seated_person(m, a[0], y + Y0 + .48, a[1], yaw - PI / 2, hx("#2f4058"), hx("#26303c"), skin=SKIN[1], hair=HAIR[3], cap=hx("#26344a"), sleeve="long"); a = g(.75, 1.9 - .6); standing_person(m, a[0], y + Y0, a[1], yaw - PI / 2 + .35, hx("#2f4058"), hx("#26303c"), skin=SKIN[0], hair=HAIR[0], cap=hx("#26344a"), sleeve="long", pose=0)
    a = g(1.02, 1.62); m.cyl(a, .09, .09, y + Y0 + .62, y + Y0 + .84, hx("#f2d48a"), seg=8); m.cyl(a, .11, .05, y + Y0 + .84, y + Y0 + .95, hx("#4a4038"), seg=8); m.cyl(a, .11, .11, y + Y0 + .56, y + Y0 + .62, hx("#4a4038"), seg=8)
    p, q = g(-1.1, zf + .05), g(1.1, zf + .05); FENCES.append([round(float(v), 2) for v in (*p, *q, y - .5, y + 2)])                                                                 # 방 안은 문밖에서 들여다봐요
    a = g(-2.9, zf + 2.0); yb = yaw + .15; m.box((a[0], y - .1, a[1]), (1.15, 2.0, .22), hx("#30303c"), yaw=yb); m.box((a[0], y - .1, a[1]), (1.2, .3, .3), hx("#b9b4a8"), yaw=yb); SIGNS.append({"t": "등대 옛 사무실", "s": "1903 ~ 1962", "at": [round(a[0] + np.sin(yb) * .12, 3), round(y + 1.52, 3), round(a[1] + np.cos(yb) * .12, 3)], "yaw": round(yb, 3), "w": 1.05, "h": .56, "bg": "#eef0f0", "fg": "#30303c", "edge": "#30303c"})
    return g, zf
YO = np.radians(46.0); og, ozf = old_office(OFX, OFZ, YO, OFY)
def quarters(x, z, yaw, y):
    t = SMesh(); t.box((0, -.4, 0), (10.6, .55, 7.0), hx("#b5b0a5")); t.box((0, .15, 0), (10.0, 3.0, 6.4), hx("#efece2")); t.box((0, 3.15, 0), (10.9, .30, 7.3), hx("#c9cdca")); t.box((0, 3.45, 0), (10.3, .35, 6.7), WHT, top=hx("#4f8a63"))
    for q in (-3.6, -1.6, 3.4): t.box((q, 1.0, 3.21), (1.5, 1.3, .08), hx("#c9cdca")); t.box((q, 1.07, 3.24), (1.34, 1.16, .07), hx("#6f93a8")); t.box((q, 1.07, 3.28), (.05, 1.16, .03), WHT)
    t.box((1.1, .17, 3.22), (1.1, 2.2, .08), hx("#5b7f6b")); t.box((1.1, 2.6, 3.9), (2.2, .12, 1.5), hx("#c9cdca")); [t.box((s * 5.01, 1.1, 0), (.08, 1.2, 1.6), hx("#6f93a8")) for s in (-1, 1)]; [t.box((q, 3.8, -1.5), (1.7, .08, 1.0), hx("#2f4358")) for q in (-3.4, -1.4, .6)]; [t.cyl((4.3, q), .38, .36, .15, .95, hx("#5a4634"), seg=12) for q in (3.9,)]
    for k in range(5): t.cyl((-4.4 + k * .62, 4.1), .22, .28, .0, .42, hx("#7a4a32"), seg=10); t.cyl((-4.4 + k * .62, 4.1), .24, .20, .42, .52, hx("#6a3f2b"), seg=10)
    place(m, t, x, y, z, yaw=yaw)
quarters(QTX, QTZ, np.radians(42), QTY)
c_, s_ = np.cos(YO), np.sin(YO)
fore(OFX + s_ * 6.6, OFZ + c_ * 6.6, 7.0, 4.6, YO, OFY + .05, hx("#b9b1a0"), hx("#a9a08d"), 4, 3)

# ── 벽화 담: 등대로 오르는 길 ───────────────────────────────────────────────────
def mural(k0, k1):
    N = normals(ROAD); P = [(ROAD[k][0] + N[k][0] * 2.45, ROAD[k][2], ROAD[k][1] + N[k][1] * 2.45) for k in range(k0, k1 + 1)]; S = np.r_[0, np.cumsum([np.hypot(b[0] - a[0], b[2] - a[2]) for a, b in zip(P, P[1:])])]; Ln = S[-1]; hh = 2.3
    ym = lambda s: float(np.interp(s, S, [p[1] for p in P])); pos = lambda s: np.array([np.interp(s, S, [p[0] for p in P]), np.interp(s, S, [p[2] for p in P])])
    k_ = (k0 + k1) // 2; out = -np.array([N[k_][0], N[k_][1]])
    for k, (a, b) in enumerate(zip(P, P[1:])):
        for o, y0, y1, c in ((.0, -.5, hh, hx("#c9c4b6")),): A, B = V(a[0], a[1], a[2]), V(b[0], b[1], b[2]); m.quad(A + V(0, y0, 0), B + V(0, y0, 0), B + V(0, y1, 0), A + V(0, y1, 0), c); bk = V(-out[0], 0, -out[1]) * .3; m.quad(A + bk + V(0, y0, 0), B + bk + V(0, y0, 0), B + bk + V(0, y1, 0), A + bk + V(0, y1, 0), c); m.beam(A + bk / 2 + V(0, y1 + .06, 0), B + bk / 2 + V(0, y1 + .06, 0), .42, .14, hx("#a59f92"))
    e = lambda s, h, o=.035: (lambda p: V(p[0] + out[0] * o, ym(s) + h, p[1] + out[1] * o))(pos(s)); X = lambda f: f * Ln
    def cell(f0, f1, h0, h1, c0, c1, o=.035, n=14):
        for i in range(n):
            a, b = X(f0 + (f1 - f0) * i / n), X(f0 + (f1 - f0) * (i + 1) / n); i0 = len(m.p); m.p += [e(a, h0, o), e(b, h0, o), e(b, h1, o), e(a, h1, o)]; m.c += [c0, c0, c1, c1]; m.i += [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3]
    cell(.02, .98, .85, 2.15, hx("#3f5f9a"), hx("#16244f")); cell(.02, .98, .15, .85, hx("#17355c"), hx("#2c5a86"), .036)                              # 새벽하늘과 바다
    def poly(pts, col, o): Q = [e(X(f), h, o) for f, h in pts]; c = sum(Q) / len(Q); [m.tri(c, a, b, col) for a, b in zip(Q, Q[1:] + Q[:1])]
    poly([(.02, .15), (.02, .95), (.08, 1.15), (.14, 1.18), (.21, .95), (.27, .55), (.33, .15)], hx("#1d3326"), .055); poly([(.115, 1.15), (.12, 1.62), (.16, 1.62), (.165, 1.15)], WHT, .075); poly([(.11, 1.62), (.11, 1.68), (.17, 1.68), (.17, 1.62)], hx("#b9b4a8"), .085); poly([(.124, 1.68), (.124, 1.84), (.156, 1.84), (.156, 1.68)], hx("#f2d48a"), .085); poly([(.12, 1.84), (.14, 1.95), (.16, 1.84)], WH2, .085)      # 섬과 등대
    poly([(.158, 1.73), (.158, 1.79), (.95, 2.08), (.95, 1.28)], hx("#c9b56e"), .05); poly([(.158, 1.745), (.158, 1.775), (.95, 1.90), (.95, 1.50)], hx("#efd991"), .06)                                          # 등대 불빛
    for f, w, h in ((.42, .11, .62), (.58, .15, .70), (.76, .12, .60), (.89, .10, .52)):                                                                          # 불빛을 따라오는 배들
        poly([(f, h), (f + .012, h - .14), (f + w - .012, h - .14), (f + w, h)], hx("#0f1a2c"), .075); poly([(f + w * .28, h), (f + w * .28, h + .16), (f + w * .62, h + .16), (f + w * .62, h)], hx("#16253c"), .075); poly([(f + w * .45, h + .16), (f + w * .455, h + .42), (f + w * .475, h + .42), (f + w * .48, h + .16)], hx("#16253c"), .075); poly([(f + w * .33, h + .06), (f + w * .33, h + .10), (f + w * .38, h + .10), (f + w * .38, h + .06)], hx("#f2d48a"), .09)
    for k in range(26): f, h = rnd.u(.2, .96), rnd.u(1.5, 2.1); poly([(f, h), (f + .0022, h + .02), (f + .0044, h), (f + .0022, h - .02)], hx("#e9ecf4"), .045)
    for k in range(22): f, h = rnd.u(.3, .95), rnd.u(.2, .8); poly([(f, h), (f + .02, h + .012), (f + .04, h), (f + .02, h - .012)], hx("#5f8fb8"), .045)
    p, yaw = e(X(.5), 0, 1.2), float(np.arctan2(out[0], out[1])); a = e(X(1.0) - .2, 0, 0) ; return p, yaw, e(X(.5), .0, 2.3), Ln
i_m0 = near_i(ROAD, 64.5, -18.5); MU_AT, MU_YAW, MU_SP, MU_L = mural(i_m0, i_m0 + 9); print("mural length", round(MU_L, 1))
board(float(MU_AT[0] - np.cos(MU_YAW) * (MU_L / 2 + 1.6) - np.sin(MU_YAW) * 1.0), float(MU_AT[2] + np.sin(MU_YAW) * (MU_L / 2 + 1.6) - np.cos(MU_YAW) * 1.0), MU_YAW, "1950년 9월", "바다를 비춘 등대 불빛", 1.7, 1.0, bg="#26344f", fg="#f6e9bf", edge="#c9b56e")

# ── 천년의 빛 광장 ─────────────────────────────────────────────────────────
BRK, BRK2, DKS = hx("#b4573f"), hx("#a24a36"), hx("#6f6a66")
def plaza(x, z, y):
    n, R = 72, PR
    for k in range(n):
        a, b = 2 * PI * k / n, 2 * PI * (k + 1) / n
        for j, (r0, r1) in enumerate(((2.9, 5.2), (5.2, 7.6), (7.6, 10.0), (10.0, R))):
            dark = k % 6 == 0; col = DKS if dark else mix(BRK, BRK2, ((k * 7 + j * 3) % 5) / 4); m.quad(V(x + r0 * np.cos(a), y, z + r0 * np.sin(a)), V(x + r1 * np.cos(a), y, z + r1 * np.sin(a)), V(x + r1 * np.cos(b), y, z + r1 * np.sin(b)), V(x + r0 * np.cos(b), y, z + r0 * np.sin(b)), col)
        m.quad(V(x + R * np.cos(a), y + .04, z + R * np.sin(a)), V(x + (R + .5) * np.cos(a), y + .04, z + (R + .5) * np.sin(a)), V(x + (R + .5) * np.cos(b), y + .04, z + (R + .5) * np.sin(b)), V(x + R * np.cos(b), y + .04, z + R * np.sin(b)), hx("#b9b4a8")); m.quad(V(x + (R + .5) * np.cos(a), y + .04, z + (R + .5) * np.sin(a)), V(x + (R + .5) * np.cos(a), y - 1.2, z + (R + .5) * np.sin(a)), V(x + (R + .5) * np.cos(b), y - 1.2, z + (R + .5) * np.sin(b)), V(x + (R + .5) * np.cos(b), y + .04, z + (R + .5) * np.sin(b)), hx("#9f998c"))
        for r in (5.2, 7.6, 10.0): m.beam(V(x + r * np.cos(a), y + .005, z + r * np.sin(a)), V(x + r * np.cos(b), y + .005, z + r * np.sin(b)), .07, .02, shade(BRK2, .35))
    m.cyl((x, z), 3.0, 3.0, y - .1, y + .16, hx("#b8b4aa"), seg=48, top=hx("#c9c5bb")); m.cyl((x, z), 2.55, 2.55, y + .16, y + .34, hx("#a9a59b"), seg=48, top=hx("#bdb9af")); SV, SV2 = hx("#c3c8cb"), hx("#9da4a8")
    for k in range(100):                                                                            # 빛기둥 100 개: 한 바퀴 돌며 점점 높아지고 바깥으로 기울어요
        f = k / 99; a = -.4 + f * 2 * PI * .985; h = .75 + 2.35 * f ** 1.35; lean = .16 + .34 * f; p = V(x + 2.18 * np.cos(a), y + .34, z + 2.18 * np.sin(a)); q = V(x + (2.18 + lean) * np.cos(a), y + .34 + h, z + (2.18 + lean) * np.sin(a)); u = V(np.cos(a), 0, np.sin(a)); tn = V(-np.sin(a), 0, np.cos(a)) * .016
        A = [p - u * .13, p + u * .13, q + u * .05, q - u * .17]
        for s in (-1, 1): m.quad(*[v + tn * s for v in A], SV if k % 2 else tint(SV, .15))
        m.quad(A[1] - tn, A[1] + tn, A[2] + tn, A[2] - tn, SV2); m.quad(A[3] - tn, A[3] + tn, A[2] + tn, A[2] - tn, SV2)
    for h in (.42, .8): P = [V(x + (2.24 + .1 * h) * np.cos(a), y + .34 + h, z + (2.24 + .1 * h) * np.sin(a)) for a in np.linspace(0, 2 * PI, 41)]; [m.beam(a, b, .035, .05, SV2) for a, b in zip(P, P[1:])]
    lathe(m, x, z, [(.62, y + .34), (.55, y + .46), (.20, y + .5), (.17, y + 1.95), (.30, y + 1.97), (.30, y + 2.07), (.16, y + 2.09), (.16, y + 2.36), (.21, y + 2.38), (.03, y + 2.62)], WHT, seg=16, cols=[hx("#8d8a84"), hx("#8d8a84"), hx("#23262a"), hx("#3a3e42"), hx("#3a3e42"), hx("#3a3e42"), hx("#f2d48a"), hx("#23262a"), hx("#23262a")])                        # 가운데 작은 등대
    a = 2.6; m.box((x + 3.9 * np.cos(a), y, z + 3.9 * np.sin(a)), (1.5, .22, .9), hx("#4a4d50"), yaw=-a + PI / 2, top=hx("#33363a"))
    def rail(a0, a1):                                                                              # 둘레 난간(길과 이어지는 두 곳은 열려요)
        A = np.linspace(a0, a1, max(2, int(abs(a1 - a0) * R / 1.7))); P = [V(x + (R + .22) * np.cos(a), y + .04, z + (R + .22) * np.sin(a)) for a in A]
        for p in P: m.box((p[0], p[1], p[2]), (.14, 1.15, .14), hx("#4a4036")); m.box((p[0], p[1] + 1.15, p[2]), (.2, .06, .2), hx("#5c5040"))
        for p, q in zip(P, P[1:]): [m.beam(p + V(0, h, 0), q + V(0, h, 0), .06, .09, hx("#5c5040")) for h in (1.05, .72, .38)]; FENCES.append([round(float(v), 2) for v in (p[0], p[2], q[0], q[2], y - .4, y + 1.1)])
    rail(-.78, 2.62); rail(3.25, 4.55)
    for a in (.1, .75, 1.4, 2.05): bench(m, x + 10.0 * np.cos(a), z + 10.0 * np.sin(a), -a - PI / 2, y)
    for a in (-.75, .42, 1.72, 3.32, 4.5): lamp(m, x + 10.7 * np.cos(a), z + 10.7 * np.sin(a), y)
plaza(PX, PZ, PY + .02)
board(PX - 9.0, PZ - 9.2, np.radians(28), "천년의 빛 광장", "등대 100년을 기념해 2003년에 세웠어요", 2.5, 1.2, PY - .05, bg="#f3ead2")
# 광장으로 오르는 넓은 계단
a, b = np.array(BR[-1][:2]), np.array([PX + 3.0, PZ - 11.0]); dv = np.array([PX, PZ]) - a; dv /= np.linalg.norm(dv); yaw = float(np.arctan2(-dv[1], dv[0])); q0 = a - dv * .4; ys, ye = BR[-1][2] + .06, PY + .06
for k in range(6): p = q0 + dv * (k * .42 + .2); m.box((p[0], ys - .6, p[1]), (.46, .6 + (ye - ys) * (k + 1) / 6, 3.8), mix(CON, hx("#c9c4b8"), k % 2), yaw=yaw)
p = q0 + dv * 3.6; m.box((p[0], ye - .7, p[1]), (2.4, .68, 3.8), CON, yaw=yaw)

# ── 숲 나무 데크길: 광장 → 바다 전망 자리 → 꼭대기 남쪽 ─────────────────────────────────────
def board_trail(P, w=1.9):
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u_ = np.linspace(0, s_[-1], int(s_[-1] / .19) + 1); P = np.c_[[np.interp(u_, s_, P[:, k_]) for k_ in range(3)]].T   # 가파른 곳도 한 단이 0.3 m 를 넘지 않게 잘게
    N = normals(P); y = P[0][2]; k = 0; last = None; n = len(P)
    ys = np.maximum.accumulate(P[:, 2]); i = 0; segs = []
    while i < n - 1:                                                                                  # 발판: 높이가 0.2 m 오를 때마다 한 칸
        j = i + 1
        while j < n - 1 and ys[min(j + 1, n - 1)] - ys[i] < .235 and j - i < 7: j += 1
        segs.append((i, j)); i = j
    for s, (i, j) in enumerate(segs):
        a, b = P[i], P[j]; yy = ys[j] + .0; na, nb = N[i], N[j]; q = [V(a[0] - na[0] * w / 2, yy, a[1] - na[1] * w / 2), V(b[0] - nb[0] * w / 2, yy, b[1] - nb[1] * w / 2), V(b[0] + nb[0] * w / 2, yy, b[1] + nb[1] * w / 2), V(a[0] + na[0] * w / 2, yy, a[1] + na[1] * w / 2)]; c = mix(WOOD, tint(WOOD, .16), (s * 3 % 5) / 4); lo = [v - V(0, .12, 0) for v in q]; L2 = np.hypot(b[0] - a[0], b[1] - a[1]); np_ = max(1, int(round(L2 / .34)))
        for e in range(np_): f0, f1 = e / np_, (e + 1) / np_ - .035 / max(L2, .1); m.quad(q[0] + (q[1] - q[0]) * f0, q[0] + (q[1] - q[0]) * f1, q[3] + (q[2] - q[3]) * f1, q[3] + (q[2] - q[3]) * f0, shade(c, .07 * (e % 2)))
        m.quad(lo[0], lo[1], lo[2], lo[3], shade(WOOD2, .3)); m.quad(q[0] - V(0, .30, 0), q[3] - V(0, .30, 0), q[3], q[0], shade(WOOD2, .1)); m.quad(lo[0], lo[1], q[1], q[0], WOOD2); m.quad(lo[3], lo[2], q[2], q[3], WOOD2)
        if s % 5 == 0 or s == len(segs) - 1:
            cur = []
            for e, sd in ((q[0], -1), (q[3], 1)):
                g = H(e[0], e[2]); m.cyl((e[0], e[2]), .075, .07, min(g, yy) - .3, yy + 1.0, WOOD2, seg=7, top=tint(WOOD, .2)); cur.append(V(e[0], yy, e[2]))
            if last is not None:
                for p0, p1, sd in ((last[0], cur[0], -1), (last[1], cur[1], 1)):
                    mid = (p0 + p1) / 2
                    if np.hypot(mid[0] - VWX, mid[2] - VWZ) < 4.6 and sd == VIEW_SIDE: continue
                    for h in (.88, .5): md = mid + V(0, h - .07, 0); m.beam(p0 + V(0, h, 0), md, .05, .05, ROPE); m.beam(md, p1 + V(0, h, 0), .05, .05, ROPE)
                    FENCES.append([round(float(v), 2) for v in (p0[0], p0[2], p1[0], p1[2], min(p0[1], p1[1]) - .5, max(p0[1], p1[1]) + 1.0)])
            last = cur
iv = near_i(TRAIL, VWX, VWZ); nv = normals(TRAIL)[iv]; VIEW_SIDE = 1 if (VWX - TRAIL[iv][0]) * nv[0] + (VWZ - TRAIL[iv][1]) * nv[1] > 0 else -1; VWY = float(TRAIL[iv][2]) + .02
board_trail(TRAIL)
def viewpoint():
    """길에서 바다 쪽으로 내민 작은 마루."""
    c = np.array([VWX, VWZ]); t = normals(TRAIL)[iv] * VIEW_SIDE; yaw = float(np.arctan2(t[0], t[1])); s = Mesh(); W, D = 6.4, 4.4
    for k in range(13): s.box((0, -.10, -D / 2 + .17 + k * .34), (W, .10, .30), mix(WOOD, tint(WOOD, .16), (k * 3 % 5) / 4))
    s.box((0, -.34, D / 2 - .1), (W, .24, .14), WOOD2); [s.box((q, -4.5, r), (.2, 4.4, .2), WOOD2) for q in (-2.8, 0, 2.8) for r in (D / 2 - .25, 0)]
    R_ = [(-W / 2, -D / 2 + .5), (-W / 2, D / 2 - .05), (W / 2, D / 2 - .05), (W / 2, -D / 2 + .5)]
    for a, b in zip(R_, R_[1:]):
        a, b = np.array(a), np.array(b); n = max(1, int(round(np.linalg.norm(b - a) / 1.5))); [s.box((*(lambda q: (q[0], -.1, q[1]))(a + (b - a) * i / n),), (.12, 1.2, .12), WOOD2) for i in range(n + 1)]; [s.beam(V(a[0], h, a[1]), V(b[0], h, b[1]), .06 if h < 1 else .13, .07, WOOD if h > 1 else WOOD2) for h in (1.06, .72, .4)]
    c2 = np.array([TRAIL[iv][0], TRAIL[iv][1]]) + t * (.95 + D / 2); place(m, s, float(c2[0]), VWY, float(c2[1]), yaw=yaw); g = lambda u, v: (float(c2[0] + u * np.cos(yaw) + v * np.sin(yaw)), float(c2[1] - u * np.sin(yaw) + v * np.cos(yaw)))
    for a, b in zip(R_, R_[1:]): p, q = g(*a), g(*b); FENCES.append([round(v, 2) for v in (*p, *q, VWY - .5, VWY + 1.05)])
    a = g(0, D / 2 - .5); [m.box((*(lambda q: (q[0], VWY, q[1]))(g(k, D / 2 - .5)),), (.08, .82, .08), hx("#4a4f52"), yaw=yaw) for k in (-1.0, 1.0)]; p0, p1 = g(0, D / 2 - .78), g(0, D / 2 - .2); m.beam(V(p0[0], VWY + .84, p0[1]), V(p1[0], VWY + 1.08, p1[1]), 2.4, .06, hx("#4a4f52"))
    p2 = g(0, D / 2 - .14); m.box((p2[0], VWY + 1.08, p2[1]), (2.4, .5, .06), hx("#2f5f7f"), yaw=yaw); q = g(0, D / 2 - .18); SIGNS.append({"t": "인천으로 가는 바닷길", "s": "영흥도 · 자월도 · 대부도", "at": [round(q[0], 3), round(VWY + 1.33, 3), round(q[1], 3)], "yaw": round(yaw + PI, 3), "w": 2.3, "h": .44, "bg": "#2f5f7f", "fg": "#ffffff", "edge": "#9fc4d8"}); return g, yaw
vg, VYAW = viewpoint()
def coast_gun(x, z, yaw):
    """지난날 섬을 지키던 해안포 자리(어림): 둥근 콘크리트 턱과 낡은 포."""
    y = H(x, z); C = hx("#8f8c80")
    for k in range(18):
        a = 2 * PI * k / 18
        if abs(((a + yaw + PI) % (2 * PI)) - PI) < .5: continue
        m.box((x + 2.5 * np.cos(a), y - .4, z + 2.5 * np.sin(a)), (.5, 1.2, .92), shade(C, .05 * (k % 3)), yaw=-a)
    m.cyl((x, z), 2.3, 2.3, y - .3, y + .06, C, seg=20, top=hx("#9d998c")); t = Mesh(); GN = hx("#5d6650"); t.cyl((0, 0), .55, .42, 0, .55, GN, seg=12); t.box((0, .55, 0), (.9, .5, .7), GN); t.quad(V(.45, .5, -.75), V(.45, .5, .75), V(.25, 1.55, .6), V(.25, 1.55, -.6), shade(GN, .1)); t.beam(V(.1, 1.0, 0), V(2.7, 1.32, 0), .16, .16, shade(GN, .15)); t.beam(V(.1, 1.0, 0), V(1.1, 1.12, 0), .26, .26, GN); place(m, t, x, y + .06, z, yaw=yaw)
GUN = (37.5, 57.5); coast_gun(*GUN, np.radians(-75))
board(41.6, 53.6, np.radians(12), "옛 해안포 자리", "섬을 지키던 지난날의 흔적", 1.6, .9, bg="#e9e4d2")

# ── 꼭대기: 돌계단, 앞마당 길 ──────────────────────────────────────────────────
GR, GR2, GR3 = hx("#a8a59c"), hx("#97948b"), hx("#6f7276")
TY = TOP
NW = SMesh()                                                                           # 보이기만 하는 것(새 등대 몸통·탑·유리 건물 뼈대): 걸을 곳 지도에 넣지 않고, 막을 곳은 FENCES 로 적어요
SM = SMesh()                                                                           # 꼭대기 건물들(제자리 좌표 u, v → 나중에 돌려 놓기)
def Ls(u, v): p = L(u, v); return float(p[0]), float(p[1])
def lsign(u, v, y, yaw, **kw): p = Ls(u, v); SIGNS.append(dict(at=[round(p[0], 3), round(y, 3), round(p[1], 3)], yaw=round(float(yaw + FY), 3), **kw))
def lfence(u0, v0, u1, v1, y0, y1): p, q = Ls(u0, v0), Ls(u1, v1); FENCES.append([round(v, 2) for v in (*p, *q, y0, y1)])
yb0, U0, U1, V0, V1 = float(ROAD[-1][2]) + .06, 31.0, 16.6, -10.2, -7.2; NS_ = int(np.ceil((TY + .06 - yb0) / .175)); sd = np.array([U1 - U0, V1 - V0]); SLn = np.linalg.norm(sd); sd /= SLn; syaw = float(np.arctan2(-sd[1], sd[0])); sn = np.array([-sd[1], sd[0]])
land_at = NS_ // 2; tread = (SLn - 1.8) / NS_; pos = 0.0; y = yb0
for k in range(NS_):                                                                               # 두 단으로 나눈 넓은 계단
    y = yb0 + (TY + .06 - yb0) * (k + 1) / NS_; ln = tread + (1.8 if k == land_at else 0); c = np.array([U0, V0]) + sd * (pos + ln / 2); SM.box((c[0], y - 1.5, c[1]), (ln + .02, 1.5, 4.4), hx("#8a8378"), yaw=syaw, top=mix(hx("#a59c8e"), hx("#948b7d"), (k * 3 % 4) / 3)); f = c - sd * (ln / 2 - .03); SM.box((f[0], y - .045, f[1]), (.07, .05, 4.4), hx("#c2baac"), yaw=syaw); pos += ln
def srail(o):
    A = np.array([U0, V0]) + sn * o; n1 = tread * land_at; P = [(A, yb0 + .1), (A + sd * n1, yb0 + (TY + .06 - yb0) * land_at / NS_ + .08), (A + sd * (n1 + 1.8 + tread), yb0 + (TY + .06 - yb0) * (land_at + 1) / NS_ + .08), (A + sd * SLn, TY + .06)]
    for (a, ya), (b, yb) in zip(P, P[1:]):
        L_ = np.linalg.norm(b - a); n = max(1, int(round(L_ / 1.5)))
        for i in range(n + 1): q = a + (b - a) * i / n; yy = ya + (yb - ya) * i / n; SM.beam(V(q[0], yy - .4, q[1]), V(q[0], yy + 1.0, q[1]), .07, .07, WHT)
        for h in (1.0, .6): SM.beam(V(a[0], ya + h, a[1]), V(b[0], yb + h, b[1]), .07, .07, WHT)
        lfence(a[0], a[1], b[0], b[1], min(ya, yb) - .5, max(ya, yb) + 1.0)
srail(2.25); srail(-2.25)
def lpave(u0, v0, u1, v1, y, col, col2, st=1.6):
    for u in np.arange(u0, u1 - .01, st):
        for v in np.arange(v0, v1 - .01, st): q = [V(u, y, v), V(min(u + st, u1), y, v), V(min(u + st, u1), y, min(v + st, v1)), V(u, y, min(v + st, v1))]; b = len(SM.p); SM.p += q; SM.c += [mix(col, col2, soft_t(a[0], a[2], .6)) for a in q]; SM.i += [b, b + 1, b + 2, b, b + 2, b + 3]
lpave(12.0, -10.2, 16.9, -4.2, TY + .05, CON, CON2)
for k in range(16): SM.box((12.6 + k * .27, TY + .05, -5.2), (.24, .06, 2.7), hx("#5a463b") if k % 2 else hx("#64503f"))                                    # 앞마당의 짙은 나무 깔판
SM.box((14.7, TY + .05, -3.75), (4.6, .09, .18), hx("#cfcabe")); SM.box((14.7, TY + .05, -6.65), (4.6, .09, .18), hx("#cfcabe"))
def steps_path(P, w=1.7, gap=.72):
    """잔디 위 디딤돌: 길쭉한 화강석을 나란히."""
    P = np.array(P, float); S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for s in np.arange(.3, S[-1], gap):
        q = np.array([np.interp(s, S, P[:, 0]), np.interp(s, S, P[:, 1])]); r = np.array([np.interp(s + .1, S, P[:, 0]), np.interp(s + .1, S, P[:, 1])]) - q; SM.box((q[0], TY - .05, q[1]), (.40, .12, w * rnd.u(.92, 1.04)), mix(hx("#b9b6ac"), hx("#a8a499"), rnd.u(0, 1)), yaw=float(np.arctan2(-r[1], r[0])))
steps_path([(12.0, -5.2), (6.0, -4.6), (0.0, -4.7), (-3.4, -6.6), (-5.4, -9.4), (-6.0, -10.6)]); steps_path([(13.0, 1.2), (10.6, 3.8), (4.0, 3.6), (-2.4, 3.4), (-7.6, 3.6)], 1.5)
for k in range(11): a = -PI / 2 + PI * k / 10; q = (12.6 + 2.6 * np.cos(a), 0 + 4.4 * np.sin(a)); SM.box((q[0], TY - .04, q[1]), (.36, .11, 1.3), hx("#b4b0a5"), yaw=-a + PI / 2 + PI / 2)
NR = [(16.4, -4.5 - 6.2), (11.8, -8.2), (6, -7.3), (0.4, -7.5), (-3.0, -9.6)]                                                # 북쪽 하얀 난간
def lrail(P, y=TY, h=1.0, bars=(1.0, .66, .33), step=1.55, col=WHT):
    P = [np.array(p, float) for p in P]
    for a, b in zip(P, P[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / step))); [SM.beam(V(*(lambda q: (q[0], y - .2, q[1]))(a + (b - a) * i / n)), V(*(lambda q: (q[0], y + h, q[1]))(a + (b - a) * i / n)), .075, .075, col) for i in range(n + 1)]
        for f in bars: SM.beam(V(a[0], y + h * f, a[1]), V(b[0], y + h * f, b[1]), .06, .06 if f < 1 else .09, col)
        lfence(a[0], a[1], b[0], b[1], y - .4, y + h)
lrail(NR)

# ── 옛 등대(1903): 높이 7.9 m ─────────────────────────────────────────────────
WL_, WLs = hx("#fbfaf6"), hx("#e9e6dc")
def soft_quad4(t, P, c):
    """그늘을 옅게 받는 하얀 면: 위아래 색을 눈에 안 띄게 조금 다르게 칠해요."""
    b = len(t.p); t.p += [np.asarray(q, float) for q in P]; c2 = [v * .975 for v in c]; t.c += [c2, c2, list(c), list(c)]; t.i += [b, b + 1, b + 2, b, b + 2, b + 3]
def cyl_smooth(t, prof, seg=36, cols=None, u=0.0, v=0.0):
    A = np.linspace(0, 2 * PI, seg + 1)
    for k, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        for a, b in zip(A, A[1:]): soft_quad4(t, (V(u + r0 * np.cos(a), y0, v + r0 * np.sin(a)), V(u + r0 * np.cos(b), y0, v + r0 * np.sin(b)), V(u + r1 * np.cos(b), y1, v + r1 * np.sin(b)), V(u + r1 * np.cos(a), y1, v + r1 * np.sin(a))), cols[k])
def stone_ring(t, r0, r1, y0, y1, n, col, u=0.0, v=0.0):
    """돌림띠: 화강석을 둥글게 이어 붙인 고리."""
    for k in range(n):
        a, b = 2 * PI * k / n + .012, 2 * PI * (k + 1) / n - .012; c = mix(col, shade(col, .2), rnd.u(0, 1)); m2 = 3
        for j in range(m2):
            p, q = a + (b - a) * j / m2, a + (b - a) * (j + 1) / m2; P = [V(u + r * np.cos(g), y, v + r * np.sin(g)) for r, y, g in ((r0, y0, p), (r0, y0, q), (r1, y1, q), (r1, y1, p))]; t.quad(*P, c); t.quad(P[3], P[2], V(u + .7 * np.cos(q), y1, v + .7 * np.sin(q)), V(u + .7 * np.cos(p), y1, v + .7 * np.sin(p)), c); t.quad(P[0], P[1], V(u + .7 * np.cos(q), y0, v + .7 * np.sin(q)), V(u + .7 * np.cos(p), y0, v + .7 * np.sin(p)), shade(c, .25))
def old_light(t):
    Y = TY; cyl_smooth(t, [(1.52, Y - .3), (1.50, Y + .22), (1.42, Y + .26), (1.34, Y + 2.4), (1.28, Y + 4.55)], cols=[WLs, WLs, WL_, WL_]); [cyl_smooth(t, [(1.425 - .035 * (h - .26) / 1.0, Y + h - .012), (1.425 - .035 * (h - .26) / 1.0, Y + h + .012)], cols=[shade(WL_, .13)]) for h in (.95, 1.65, 2.35, 3.05, 3.75)]
    GRN = hx("#c2bcae"); stone_ring(t, 1.36, 1.46, Y + 4.55, Y + 4.80, 14, GRN); stone_ring(t, 1.50, 1.66, Y + 4.82, Y + 5.10, 16, GRN); stone_ring(t, 1.80, 1.98, Y + 5.12, Y + 5.44, 18, hx("#cfc9bb")); t.cyl((0, 0), 1.96, 1.96, Y + 5.44, Y + 5.47, hx("#b5b1a5"), seg=36)
    for k in range(20): a = 2 * PI * k / 20; t.beam(V(1.86 * np.cos(a), Y + 5.45, 1.86 * np.sin(a)), V(1.92 * np.cos(a), Y + 6.40, 1.92 * np.sin(a)), .035, .035, WHT)
    A = np.linspace(0, 2 * PI, 37)
    for h, w in ((6.42, .06), (5.95, .03)): [t.beam(V(1.92 * np.cos(a), Y + h, 1.92 * np.sin(a)), V(1.92 * np.cos(b), Y + h, 1.92 * np.sin(b)), w, w, WHT) for a, b in zip(A, A[1:])]
    cyl_smooth(t, [(1.00, Y + 5.46), (1.00, Y + 6.18), (1.05, Y + 6.20), (1.05, Y + 6.28)], cols=[WL_, WLs, WLs]); GLS = hx("#5d8296")
    for k in range(12):                                                                              # 등롱 유리와 창살
        a, b = 2 * PI * k / 12, 2 * PI * (k + 1) / 12; t.quad(V(.96 * np.cos(a), Y + 6.28, .96 * np.sin(a)), V(.96 * np.cos(b), Y + 6.28, .96 * np.sin(b)), V(.96 * np.cos(b), Y + 6.92, .96 * np.sin(b)), V(.96 * np.cos(a), Y + 6.92, .96 * np.sin(a)), GLS); t.beam(V(.98 * np.cos(a), Y + 6.26, .98 * np.sin(a)), V(.98 * np.cos(a), Y + 6.94, .98 * np.sin(a)), .06, .06, WL_)
    t.cyl((0, 0), .34, .30, Y + 6.3, Y + 6.86, hx("#f2d48a"), seg=14)
    cyl_smooth(t, [(1.05, Y + 6.92), (1.12, Y + 6.97), (1.10, Y + 7.10), (1.00, Y + 7.28), (.82, Y + 7.46), (.58, Y + 7.60), (.30, Y + 7.68), (.14, Y + 7.70), (.14, Y + 7.84), (.20, Y + 7.88), (.03, Y + 7.98)], cols=[WL_] * 10)
    t.beam(V(0, Y + 7.95, 0), V(0, Y + 8.85, 0), .035, .035, WH2); t.beam(V(-.42, Y + 8.42, 0), V(.42, Y + 8.42, 0), .025, .025, WH2); t.beam(V(0, Y + 8.42, -.42), V(0, Y + 8.42, .42), .025, .025, WH2); t.beam(V(-.36, Y + 8.72, .1), V(.44, Y + 8.72, -.1), .03, .05, WHT); t.tri(V(.40, Y + 8.62, -.08), V(.40, Y + 8.82, -.08), V(.62, Y + 8.72, -.14), WHT); t.quad(V(-.5, Y + 8.60, .14), V(-.3, Y + 8.66, .08), V(-.3, Y + 8.78, .08), V(-.5, Y + 8.84, .14), WHT)   # 풍향계
    # 북쪽 문: 거칠게 다듬은 화강석 문틀과 나무 두 짝 문, 돌계단
    for s in (-1, 1):
        for r in range(7): w = .52 if r % 2 else .36; t.box((s * (.52 + w / 2), Y + 1.02 + r * .30, -1.32), (w, .28, .34 + .05 * (r % 2)), mix(GR3, hx("#8b8e92"), rnd.u(0, .8)))
    t.box((0, Y + 3.12, -1.34), (1.72, .36, .42), hx("#7d8084")); t.box((0, Y + .86, -1.40), (1.5, .16, .44), hx("#8b8e92"))
    for s in (-1, 1):
        t.box((s * .26, Y + 1.02, -1.34), (.51, 2.10, .10), hx("#7a5a3c")); [t.box((s * .26, Y + 1.10 + r * .50, -1.405), (.37, .40, .04), hx("#694a30")) for r in range(4)]
    t.box((0, Y + 2.0, -1.44), (.34, .07, .05), hx("#5a3a28"))
    for k in range(5): t.box((0, Y - .2, -1.62 - k * .29 - .145), (1.25, .2 + .86 * (5 - k) / 5.0, .30), mix(GR2, GR, k % 2))
    for s in (-1, 1): t.beam(V(s * .72, Y + .82, -1.55), V(s * .72, Y + .0, -3.12), .20, .26, hx("#85888a"))
    t.box((-1.36, Y + 2.75, 0), (.20, .92, .72), hx("#9a9689")); t.box((-1.42, Y + 2.84, 0), (.12, .74, .54), hx("#a8743f")); t.box((-1.46, Y + 2.92, 0), (.08, .58, .40), hx("#33434d"))                                              # 서쪽 작은 창
old_light(SM)
for p in ((0, 0, 1.45, TY - .5, TY + 6),): q = Ls(p[0], p[1]); FENCES.append([round(q[0], 2), round(q[1], 2), p[2], p[3], p[4]])
MS = [hx(c) for c in ("#dcd0b9", "#e6dcc8", "#cfc2ab", "#c0b5a2", "#e2d5bd", "#b9ae9d", "#d5c9b5", "#dccbb4")]
def rubble(t, u0, u1, h0, h1, v=0.0, th=.72, end=False):
    """막돌 담: 크기가 다른 돌을 어긋나게 쌓고 뒷면까지 채워요."""
    Lw = u1 - u0; hh = lambda u: h0 + (h1 - h0) * (u - u0) / Lw; t.box(((u0 + u1) / 2, TY - .3, v), (Lw - .06, min(h0, h1) + .18, th - .16), hx("#8f8064"))
    for s in (-1, 1):
        y = .0; r = 0
        while y < max(h0, h1) - .05:
            rh = rnd.u(.24, .46); u = u0 - rnd.u(0, .3)
            while u < u1 - .04:
                w = rnd.u(.22, .86); a, b = max(u, u0), min(u + w, u1); u += w; yy = y + rnd.u(-.05, .05) * (y > .01)
                top = min(yy + rh * rnd.u(.9, 1.12), hh((a + b) / 2))
                if b - a < .07 or top - yy < .06: continue
                sh = rnd.pick(MS) if s > 0 else shade(rnd.pick(MS), .20); d = rnd.u(-.03, .05); zf = v + s * (th / 2 + d); zb = v + s * (th / 2 - .2); e = min(.05, (b - a) * .2, (top - yy) * .2); y0_, y1_ = TY + yy - (.14 if y < .01 else 0), TY + top - .02; k0, k1, k2, k3 = (rnd.u(0, e) for _ in range(4))
                O = [V(a + .015 + k0, y0_ + k1, zf), V(b - .015 - k1, y0_ + k2, zf), V(b - .015 - k2, y1_ - k3, zf), V(a + .015 + k3, y1_ - k0, zf)]; I_ = [V(a + .015, y0_, zb), V(b - .015, y0_, zb), V(b - .015, y1_, zb), V(a + .015, y1_, zb)]; soft_quad4(t, O, sh)
                for q in range(4): t.quad(I_[q], I_[(q + 1) % 4], O[(q + 1) % 4], O[q], shade(sh, .16))
            y += rh; r += 1
    n = max(1, int(Lw / .62))
    for k in range(n): a = u0 + Lw * (k + .5) / n; t.box((a, TY + hh(a) - .14, v), (Lw / n - .03, .14, th + .06), shade(rnd.pick(MS), rnd.u(0, .1)))
rubble(SM, 1.35, 10.2, 2.05, 1.75); rubble(SM, -1.78, -1.32, 2.0, 2.0); rubble(SM, -8.6, -2.72, 1.6, 1.95); SM.box((-2.25, TY + 1.86, 0), (1.15, .26, .80), hx("#8b8e92"))
lpave(-2.7, -.45, -1.8, .55, TY + .03, hx("#b9b1a0"), hx("#a9a08d"), .45)
# 등대 이름 비석(앞으로 기운 화강석)과 상륙작전 비석, 사적 안내판
def slab_stone(u, v, yaw, t1, s1, w=1.55, h=1.35):
    t = Mesh(); t.box((0, -.1, 0), (w + .9, .42, 1.15), hx("#a9a8a4")); P = lambda x, y, z: V(x, y + .32, z); a, b = .42, .16
    F = [P(-w / 2 - .12, 0, a), P(w / 2 + .12, 0, a), P(w / 2, h, b), P(-w / 2, h, b)]; Bk = [P(-w / 2 - .12, 0, -.32), P(w / 2 + .12, 0, -.32), P(w / 2, h, -.16), P(-w / 2, h, -.16)]; c = hx("#8f9094"); t.quad(*F, tint(c, .1)); t.quad(*Bk, c); t.quad(F[3], F[2], Bk[2], Bk[3], tint(c, .15)); t.quad(F[0], F[3], Bk[3], Bk[0], shade(c, .08)); t.quad(F[1], F[2], Bk[2], Bk[1], shade(c, .08)); place(SM, t, u, TY, v, yaw=yaw)
    m_ = (a + b) / 2 + .035; lsign(u + np.sin(yaw) * m_, v + np.cos(yaw) * m_, TY + .32 + h / 2, yaw, t=t1, s=s1, w=w - .22, h=h - .42, bg="#1e2226", fg="#e9e4d2", edge="#4a4438")
slab_stone(4.3, -1.75, PI, "팔미도 등대", "1903년 6월 1일 첫 불"); slab_stone(7.6, -1.75, PI, "인천상륙작전과 등대", "1950년 9월, 이 불빛을 따라")
p = Ls(11.6, -1.6); board(p[0], p[1], FY + PI * .82, "인천 팔미도 등대", "국가 사적 · 우리나라 첫 근대식 등대", 1.9, 1.05, TY - .02, bg="#f2f1ea", fg="#3a2f28", edge="#7a4a2e", leg=hx("#5a4a40"))
def wire_tree(u, v):
    """철사로 엮은 나무 조형물: 그물 줄기와 얇은 쇠 잎."""
    B, y = hx("#6f665c"), TY
    for h0, h1, r0, r1 in ((0, .5, .62, .50), (.5, 1.2, .50, .42), (1.2, 2.0, .42, .40), (2.0, 2.7, .40, .66)):
        for k in range(12): a, b = 2 * PI * k / 12, 2 * PI * (k + 1) / 12; p = [V(u + r * np.cos(g), y + h, v + r * np.sin(g)) for r, h, g in ((r0, h0, a), (r1, h1, b), (r0, h0, b), (r1, h1, a))]; SM.beam(p[0], p[1], .02, .02, B); SM.beam(p[2], p[3], .02, .02, B); SM.beam(p[3], p[1], .025, .025, B)
    for k in range(9):
        a = k * .698; q0 = V(u + .5 * np.cos(a), y + 2.6, v + .5 * np.sin(a)); q1 = q0 + V(1.0 * np.cos(a), .7 + .35 * (k % 3), 1.0 * np.sin(a)); SM.beam(q0, q1, .05, .05, B)
        for j in range(13): c = q0 + (q1 - q0) * rnd.u(.25, 1.1) + V(rnd.u(-.38, .38), rnd.u(-.3, .38), rnd.u(-.38, .38)); g = rnd.u(0, 6.28); w = rnd.u(.09, .16); d1, d2 = V(np.cos(g), rnd.u(-.6, .6), np.sin(g)) * w, V(-np.sin(g), rnd.u(-.4, .4), np.cos(g)) * w * .5; SM.quad(c - d1, c + d2, c + d1, c - d2, mix(hx("#7a5a4c"), hx("#a88a6a"), rnd.u(0, 1)))
wire_tree(13.6, 2.6)
# 남쪽 물결무늬 울타리와 통신 시설 마당, 통신탑
def wave_fence(P):
    P = [np.array(p, float) for p in P]
    for a, b in zip(P, P[1:]):
        Lw = np.linalg.norm(b - a); n = int(Lw / .22); d = (b - a) / Lw
        for i in range(n + 1): q = a + d * i * Lw / n; h = 1.55 + .32 * abs(np.sin(i * .22 * 1.25)); SM.beam(V(q[0], TY + .1, q[1]), V(q[0], TY + h, q[1]), .05, .05, WHT if i % 2 else hx("#dfe9ee"))
        for h, c in ((.25, hx("#5b9cc4")), (.75, hx("#5b9cc4")), (1.35, WHT)): SM.beam(V(a[0], TY + h, a[1]), V(b[0], TY + h, b[1]), .06, .09, c)
        lfence(a[0], a[1], b[0], b[1], TY - .4, TY + 1.8)
wave_fence([(-9.2, 7.0), (6.0, 7.0), (6.0, 16.6), (-9.2, 16.6), (-9.2, 7.0)]); lpave(-8.8, 7.4, 5.6, 16.2, TY + .035, hx("#6fae8a"), hx("#5f9e7c"), 2.4)
def lattice(t, u, v, h, w0=.95, w1=.35, c1="#c9ced1", c2="#c9ced1", dish=True, st=2.0):
    n = int(h / st)
    for i in range(n):
        a, b = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n; c = hx(c1 if i % 2 else c2); y0, y1 = TY + i * st, TY + (i + 1) * st; q0 = [V(u + s * a, y0, v + r * a) for s, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q1 = [V(u + s * b, y1, v + r * b) for s, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4): t.beam(q0[k], q1[k], .09, .09, c); t.beam(q0[k], q1[(k + 1) % 4], .045, .045, c); t.beam(q1[k], q1[(k + 1) % 4], .05, .05, c)
    if dish: [t.box((u + .62 * np.cos(k * 1.26), TY + h - 2.0 - (k % 2) * 1.6, v + .62 * np.sin(k * 1.26)), (.24, 1.3, .16), hx("#eef0f0"), yaw=-k * 1.26) for k in range(5)]
    t.cyl((u, v), .04, .02, TY + h, TY + h + 2.2, hx("#c8412f"), seg=6)
lattice(SM, 2.6, 13.4, 24.0); lattice(SM, -.2, -12.2, 21.0, .30, .30, "#f1efe8", "#c8412f", dish=False, st=1.5)
for a in (.6, 2.7, 4.8): SM.beam(V(-.2, TY + 18, -12.2), V(-.2 + 6 * np.cos(a), TY - .6, -12.2 + 6 * np.sin(a) * .5), .025, .025, hx("#8d949a"))
SM.box((-5.2, TY, 12.6), (4.4, 2.6, 3.2), WHT, top=hx("#cdd2d0")); SM.box((-5.2, TY + .1, 10.98), (.9, 2.0, .08), hx("#5b7f8f")); SM.box((-3.9, TY + 1.0, 10.98), (.9, .9, .08), hx("#6f93a8")); [SM.cyl((q, 9.4), .28, .28, TY + 1.0, TY + 1.36, WHT, seg=16) or SM.cyl((q, 9.4), .05, .05, TY, TY + 1.0, STEEL, seg=6) for q in (-1.6, .2)]

# ── 새 등대(2003): 거꾸로 선 원뿔 건물, 지붕 위 하늘정원, 하얀 탑(26 m) ──────────────────────────────
DK = TY + 10.9                                                                          # 하늘정원 바닥
TU, TV = DU - 3.6, DV - 6.0                                                              # 등탑 가운데
def new_light(w_, t):
    Y = TY; WIN, WIN2 = hx("#4f7488"), hx("#6c93a6"); seg = 60; A = np.linspace(0, 2 * PI, seg + 1); P = lambda r, h, a: V(DU + r * np.cos(a), Y + h, DV + r * np.sin(a))
    prof = [(4.5, -.4), (4.7, .7), (5.75, 3.0), (6.35, 4.5), (7.45, 6.9), (8.55, 9.2), (9.05, 10.55), (9.15, 10.95)]; cols = [WLs, WIN, WL_, WIN, WL_, WL_, WL_]
    for k, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        for j, (a, b) in enumerate(zip(A, A[1:])):
            c = cols[k]
            if c is WIN: c = mix(WIN, WIN2, ((j * 7) % 5) / 4)
            w_.quad(P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), P(r1, y1, a), c) if cols[k] is WIN else soft_quad4(w_, (P(r0, y0, a), P(r0, y0, b), P(r1, y1, b), P(r1, y1, a)), hx("#ffffff"))
            if cols[k] is WIN and j % 2 == 0: w_.beam(P(r0 + .03, y0, a), P(r1 + .03, y1, a), .09, .09, WH2)
        if cols[k] is WIN: [w_.beam(P(r + .04, y, a), P(r + .04, y, b), .12, .13, WH2) for a, b in zip(A, A[1:]) for r, y in ((r0, y0), (r1, y1), (r0 + (r1 - r0) * .30, y0 + (y1 - y0) * .30))]
    nf = 12
    for k in range(nf):                                                                              # 지느러미처럼 뻗은 하얀 살
        a = 2 * PI * (k + .5) / nf + .06; tn = V(-np.sin(a), 0, np.cos(a)) * .24; Q = [P(4.3, -.4, a), P(5.45, -.4, a), P(10.15, 12.0, a), P(9.35, 12.35, a), P(8.95, 10.9, a)]; c = hx("#ffffff")
        for s in (-1, 1): R = [q + tn * s for q in Q]; soft_quad4(w_, (R[0], R[1], R[2], R[4]), c); soft_quad4(w_, (R[4], R[4], R[2], R[3]), c)
        for i in range(5): p, q = Q[i], Q[(i + 1) % 5]; soft_quad4(w_, (p - tn, q - tn, q + tn, p + tn), c)
    DKC, DKC2 = hx("#5b4438"), hx("#4c382e")
    for j, (a, b) in enumerate(zip(A, A[1:])):                                                               # 나무 마루 바닥
        for i in range(6): r0, r1 = 9.0 * i / 6, 9.0 * (i + 1) / 6; q = [V(DU + r * np.cos(g), DK, DV + r * np.sin(g)) for r, g in ((r0, a), (r1, a), (r1, b), (r0, b))]; n = len(t.p); t.p += q; t.c += [mix(DKC, DKC2, soft_t(p[0] * 2, p[2] * 2, .5)) for p in q]; t.i += [n, n + 1, n + 2, n, n + 2, n + 3]
    for v in np.arange(-8.6, 8.7, .62): w = np.sqrt(max(0, 9.0 ** 2 - v * v)) - .1; t.beam(V(DU - w, DK + .012, DV + v), V(DU + w, DK + .012, DV + v), .035, .03, shade(DKC2, .35))                          # 마루 널 이음
    w_.cyl((DU, DV), 9.17, 9.17, DK - .3, DK + .16, WL_, seg=60, cap=False); w_.cyl((DU, DV), 9.0, 9.0, DK - .1, DK + .16, WL_, seg=60, cap=False); [w_.quad(V(DU + 9.0 * np.cos(a), DK + .16, DV + 9.0 * np.sin(a)), V(DU + 9.17 * np.cos(a), DK + .16, DV + 9.17 * np.sin(a)), V(DU + 9.17 * np.cos(b), DK + .16, DV + 9.17 * np.sin(b)), V(DU + 9.0 * np.cos(b), DK + .16, DV + 9.0 * np.sin(b)), WL_) for a, b in zip(A, A[1:])]
    # 등탑과 접시 모양 위층, 등롱(붉은 지붕)
    u, v = TU, TV; B = np.linspace(0, 2 * PI, 41); cyl_smooth(w_, [(2.05, Y - .3), (2.0, Y + 11), (1.92, Y + 18.6), (2.05, Y + 19.0), (4.35, Y + 20.45), (4.72, Y + 20.75), (4.72, Y + 21.05), (4.5, Y + 21.12)], seg=40, cols=[WL_, WL_, WL_, WL_, WL_, WL_, WL_], u=u, v=v); w_.cyl((u, v), 4.5, 4.5, Y + 21.10, Y + 21.12, hx("#d9dcd9"), seg=40)
    for k in range(24): a = 2 * PI * k / 24; w_.beam(V(u + 4.45 * np.cos(a), Y + 21.1, v + 4.45 * np.sin(a)), V(u + 4.45 * np.cos(a), Y + 21.95, v + 4.45 * np.sin(a)), .045, .045, WHT)
    [w_.beam(V(u + 4.45 * np.cos(a), Y + h, v + 4.45 * np.sin(a)), V(u + 4.45 * np.cos(b), Y + h, v + 4.45 * np.sin(b)), .05, .05, WHT) for a, b in zip(B, B[1:]) for h in (21.95, 21.5)]
    cyl_smooth(w_, [(1.75, Y + 21.1), (1.75, Y + 21.75)], cols=[WL_], u=u, v=v); RD = hx("#c0392b")
    for k in range(14): a, b = 2 * PI * k / 14, 2 * PI * (k + 1) / 14; w_.quad(V(u + 1.66 * np.cos(a), Y + 21.75, v + 1.66 * np.sin(a)), V(u + 1.66 * np.cos(b), Y + 21.75, v + 1.66 * np.sin(b)), V(u + 1.66 * np.cos(b), Y + 23.35, v + 1.66 * np.sin(b)), V(u + 1.66 * np.cos(a), Y + 23.35, v + 1.66 * np.sin(a)), hx("#6f9bab")); w_.beam(V(u + 1.7 * np.cos(a), Y + 21.72, v + 1.7 * np.sin(a)), V(u + 1.7 * np.cos(a), Y + 23.38, v + 1.7 * np.sin(a)), .07, .07, WHT)
    w_.cyl((u, v), .55, .45, Y + 21.9, Y + 23.1, hx("#f2d48a"), seg=16); cyl_smooth(w_, [(1.8, Y + 23.35), (1.86, Y + 23.5), (1.76, Y + 23.8), (1.46, Y + 24.25), (1.0, Y + 24.6), (.45, Y + 24.8), (.2, Y + 24.85), (.2, Y + 25.05), (.03, Y + 25.2)], cols=[WL_, RD, RD, RD, RD, RD, WH2, WH2], u=u, v=v)
    w_.beam(V(u, Y + 25.1, v), V(u, Y + 26.0, v), .05, .05, WH2); w_.beam(V(u - .5, Y + 25.7, v), V(u + .5, Y + 25.7, v), .03, .05, WH2); w_.beam(V(u, Y + 25.55, v - .4), V(u, Y + 25.55, v + .4), .03, .03, WH2)
    for h in (13.2, 16.2): w_.box((u + 1.99 - .03 * (h - 13) / 3, Y + h, v), (.12, 1.1, .5), hx("#6f93a8"))
    # 하늘정원: 둥글게 굽은 주황 나무 의자, 망원경, 방향 안내
    for (cu, cv, a0) in ((-3.6, 1.6, 2.4), (-1.0, 5.2, 1.2), (3.6, 4.6, .4), (5.2, -.2, -.7)):
        for k in range(7): a = a0 - .75 + k * .25; q = (DU + cu + 1.5 * np.cos(a), DV + cv + 1.5 * np.sin(a)); t.box((q[0], DK + .36, q[1]), (.52, .09, .40), hx("#c8743c") if k % 2 else hx("#b8652f"), yaw=-a); (k % 3 == 0) and t.box((q[0], DK, q[1]), (.30, .36, .22), hx("#8a4a28"), yaw=-a)
new_light(NW, SM)
for u, v, r, y0, y1 in ((DU, DV, 5.3, TY - .5, TY + 3.0), (TU, TV, 2.25, TY - .5, TY + 4), (TU, TV, 2.25, DK - .5, DK + 3)): q = Ls(u, v); FENCES.append([round(q[0], 2), round(q[1], 2), r, round(y0, 2), round(y1, 2)])
# 하늘정원 난간(살과 살 사이)과 막음
A = np.linspace(0, 2 * PI, 49); BRG = (DU + 1.05, DU + 2.75)                                         # 다리가 닿는 자리(열어 둠)
def gap(a): u, v = 9.05 * np.cos(a), 9.05 * np.sin(a); return v < 0 and .2 < u < 3.6
for a, b in zip(A, A[1:]):
    pa, pb = V(DU + 9.05 * np.cos(a), DK + .1, DV + 9.05 * np.sin(a)), V(DU + 9.05 * np.cos(b), DK + .1, DV + 9.05 * np.sin(b))
    if gap((a + b) / 2): continue
    NW.beam(pa, pa + V(0, 1.05, 0), .06, .06, WHT); NW.beam(pb, pb + V(0, 1.05, 0), .06, .06, WHT); [NW.beam(pa + V(0, h, 0), pb + V(0, h, 0), .055, .055, WHT) for h in (1.05, .74, .43)]; lfence(pa[0], pa[2], pb[0], pb[2], DK - .6, DK + 1.1)
SCOPES = [("songdo", "🔭 송도 보기", -14.0), ("muui", "🔭 무의도 보기", 150.0), ("isles", "🔭 남쪽 섬 보기", 82.0)]                      # 제자리 각도(도): u 축에서 v 쪽으로
SC_AT = {}
for sid, lab, deg in SCOPES:
    a = np.radians(deg); u, v = DU + 7.9 * np.cos(a), DV + 7.9 * np.sin(a); SM.cyl((u, v), .22, .10, DK, DK + 1.02, hx("#5f6a72"), seg=10); d = V(np.cos(a), .02, np.sin(a)); c = V(u, DK + 1.32, v); SM.beam(c - d * .34, c + d * .34, .2, .2, hx("#3f6f8f")); SM.beam(c - d * .44, c - d * .3, .26, .12, hx("#2a2f33")); SC_AT[sid] = (DU + 6.9 * np.cos(a), DV + 6.9 * np.sin(a), a)
BSC = (8.7, -6.7); SM.cyl(BSC, .22, .10, TY, TY + 1.02, hx("#5f6a72"), seg=10); d = V(.012, .02, -1.0); c = V(BSC[0], TY + 1.32, BSC[1]); SM.beam(c - d * .34, c + d * .34, .2, .2, hx("#3f6f8f")); SM.beam(c - d * .44, c - d * .3, .26, .12, hx("#2a2f33"))      # 앞마당 망원경: 인천대교 쪽(북동)
def dir_board(deg, t1, s1, w=2.0):
    a = np.radians(deg); u, v = DU + 8.35 * np.cos(a), DV + 8.35 * np.sin(a); yaw = float(np.arctan2(-np.cos(a), -np.sin(a))); [SM.box((u + s * w * .36 * np.sin(a), DK, v - s * w * .36 * np.cos(a)), (.08, .92, .08), hx("#4a4f52"), yaw=yaw) for s in (-1, 1)]; SM.box((u, DK + .92, v), (w, .52, .07), hx("#2f5f7f"), yaw=yaw); lsign(u + np.sin(yaw) * .045, v + np.cos(yaw) * .045, DK + 1.18, yaw, t=t1, s=s1, w=w - .08, h=.46, bg="#2f5f7f", fg="#ffffff", edge="#9fc4d8")
dir_board(-30, "동쪽", "송도국제도시"); dir_board(172, "서쪽", "무의도 · 소무의도"); dir_board(54, "남쪽", "대부도 · 영흥도 · 자월도"); dir_board(205, "북서쪽", "영종도 · 인천국제공항")

# 계단 건물: 유리 벽과 하얀 물방울 무늬 벽. 두 번 꺾어 올라 붉은 다리로 하늘정원에 닿아요
BU0, BU1, BV0, BV1 = DU - 1.2, DU + 11.0, DV - 14.9, DV - 9.55; VM = (BV0 + BV1) / 2; SY = TY + 12.0; RUN0, RUN1 = DU + 2.0, DU + 9.3
def stair_block(w_, t):
    Y = TY + .06; n = 29; rise = (SY - Y) / (2 * n); tr = (RUN1 - RUN0) / n; ML = Y + rise * n; t.box(((BU0 + BU1) / 2, TY - .5, (BV0 + BV1) / 2), (BU1 - BU0, .56, BV1 - BV0), hx("#b9b5ab"), top=hx("#c6c2b8")); STP, STP2 = hx("#b3b7b9"), hx("#a2a7aa")
    for k in range(n):                                                                              # 첫 층계: 북쪽 줄, 서 → 동
        for u, y, vc, e in ((RUN0 + tr * (k + .5), Y + rise * (k + 1), (BV0 + VM) / 2 + .1, -1), (RUN1 - tr * (k + .5), ML + rise * (k + 1), (BV1 + VM) / 2 - .1, 1)):               # 디딤판만 있는 쇠 계단(걸을 곳 지도에서 옆면이 벽으로 잡히지 않게 얇게)
            w = VM - BV0 - .5; t.box((u, y - .042, vc), (tr + .035, .042, w), STP if k % 2 else STP2); t.box((u + e * (tr / 2 - .02), y + .002, vc), (.05, .010, w), hx("#d8c24a"))
    for v0, v1, u0, y0, u1, y1 in ((BV0 + .35, VM - .15, RUN0, Y, RUN1, ML), (VM + .15, BV1 - .35, RUN1, ML, RUN0, SY)): [w_.beam(V(u0, y0 - .22, v), V(u1, y1 - .22, v), .10, .34, WHT) for v in (v0, v1)]
    t.box(((RUN1 + BU1) / 2, ML - .16, (BV0 + BV1) / 2), (BU1 - RUN1, .16, BV1 - BV0 - .3), STP2, top=STP); t.box(((BU0 + RUN0) / 2, SY - .16, (VM + BV1) / 2 - .05), (RUN0 - BU0, .16, BV1 - VM), STP2, top=STP)          # 층계참 둘
    def rl(P):
        for a, b in zip(P, P[1:]):
            a, b = V(*a), V(*b); k = max(1, int(np.hypot(b[0] - a[0], b[2] - a[2]) / 1.3)); [w_.beam(a + (b - a) * i / k, a + (b - a) * i / k + V(0, 1.0, 0), .05, .05, STEEL) for i in range(k + 1)]; [w_.beam(a + V(0, h, 0), b + V(0, h, 0), .05, .05, STEEL) for h in (1.0, .55)]; lfence(a[0], a[2], b[0], b[2], min(a[1], b[1]) - .2, max(a[1], b[1]) + 1.0) if abs(a[1] - b[1]) < .1 else [lfence(*(lambda p, q: (p[0], p[2], q[0], q[2], min(p[1], q[1]) - .1, max(p[1], q[1]) + 1.0))(a + (b - a) * i / 8, a + (b - a) * (i + 1) / 8)) for i in range(8)]
    rl([(RUN0, Y, VM - .12), (RUN1, ML, VM - .12)]); rl([(RUN1, ML, VM + .12), (RUN0, SY, VM + .12), (BU0 + .2, SY, VM + .12)])
    # 뼈대·지붕·벽
    HT = TY + 14.5; w_.box(((BU0 + BU1) / 2, HT, (BV0 + BV1) / 2), (BU1 - BU0 + .5, .35, BV1 - BV0 + .5), WHT, top=hx("#cfd3d1")); w_.box((BU0 + 2.4, HT + .35, VM), (3.2, 1.3, 3.0), WHT)
    w_.box(((BU0 + BU1) / 2, TY - .3, BV0 + .04), (BU1 - BU0, HT - TY + .3, .22), WL_); [w_.box(((BU0 + BU1) / 2, y, BV0 - .08), (BU1 - BU0, .04, .04), shade(WL_, .16)) for y in np.arange(TY + 1.4, HT, 1.4)]; [w_.box((u, TY, BV0 - .08), (.04, HT - TY, .04), shade(WL_, .16)) for u in np.arange(BU0 + 1.4, BU1, 1.4)]
    w_.box((BU0 + .04, TY - .3, VM), (.22, HT - TY + .3, BV1 - BV0), WL_)                                                                                               # 서쪽 벽
    for y in np.arange(TY + 3.0, HT + .1, 2.1): w_.beam(V(BU1, y, BV0), V(BU1, y, BV1), .10, .12, WHT)                                                                       # 동쪽 유리벽 살
    for v in np.linspace(BV0 + .1, BV1, 5): w_.beam(V(BU1, TY + (3.0 if v > VM else 0), v), V(BU1, HT, v), .12, .10, WHT)
    for y in np.arange(TY + 3.0, HT + .1, 2.1):
        if y < SY - .5 or y > SY + 2.4: w_.beam(V(BU0, y, BV1), V(BU1, y, BV1), .10, .12, WHT)
        else: w_.beam(V(RUN0 + 1.0, y, BV1), V(BU1, y, BV1), .10, .12, WHT)
    for u in np.arange(RUN0 + 1.0, BU1 + .1, 2.1): w_.beam(V(u, TY, BV1), V(u, HT, BV1), .12, .10, WHT)
    w_.box((BU0 + 1.2, TY - .3, BV1), (2.4, 12.4, .18), WL_); [w_.box((u, TY, v), (.26, HT - TY, .26), WHT) for u in (BU0 + .1, BU1) for v in (BV0 + .1, BV1)]
    # 물방울 벽: 동쪽으로 내민 하얀 판, 안쪽 가장자리를 둥글게 파냈어요
    uc, r = BU1 + .25, 1.02; ys = np.arange(TY + .0, HT + .9, .17); Cc = [TY + 2.3 + k * 2.75 for k in range(5)]
    ui = lambda y: max([uc] + [uc + np.sqrt(max(0, r * r - (y - c) ** 2)) * 1.05 for c in Cc if abs(y - c) < r]); uo = lambda y: BU1 + 3.7 - .055 * (y - TY)
    for y0, y1 in zip(ys, ys[1:]):
        for v in (BV0 - .12, BV0 + .14): w_.quad(V(ui(y0), y0, v), V(uo(y0), y0, v), V(uo(y1), y1, v), V(ui(y1), y1, v), WL_)
        w_.quad(V(ui(y0), y0, BV0 - .12), V(ui(y0), y0, BV0 + .14), V(ui(y1), y1, BV0 + .14), V(ui(y1), y1, BV0 - .12), WH2); w_.quad(V(uo(y0), y0, BV0 - .12), V(uo(y0), y0, BV0 + .14), V(uo(y1), y1, BV0 + .14), V(uo(y1), y1, BV0 - .12), WH2)
    [w_.box(((ui(y) + uo(y)) / 2, y, BV0 + .16), (uo(y) - ui(y), .04, .03), shade(WL_, .14)) for y in np.arange(TY + .9, HT, 1.38)]; w_.box(((uc + BU1 + 3) / 2, HT + .75, BV0 + .01), (2.8, .12, .36), WH2)
    # 문간과 전시: 섬 모형(디오라마), 옛 렌즈
    t.box((BU1 + .3, TY + 2.72, (VM + BV1) / 2), (1.9, .16, BV1 - VM + .4), WHT)
    t.box((DU + 5.0, Y, BV1 - .62), (4.4, .82, .95), WHT); t.box((DU + 5.0, Y + .82, BV1 - .62), (4.3, .05, .85), hx("#3f7590")); [ellipsoid(t, (DU + 4.4, Y + .86, BV1 - .62), (1.05, .42, .36), 0, hx("#5b7f3c"), n=12, k=7), ellipsoid(t, (DU + 5.9, Y + .86, BV1 - .62), (.38, .16, .18), 0, hx("#8a7355"), n=8, k=5)]; t.cyl((DU + 4.2, BV1 - .62), .06, .05, Y + 1.24, Y + 1.5, WHT, seg=8); t.cyl((DU + 4.2, BV1 - .62), .05, .01, Y + 1.5, Y + 1.57, hx("#f2d48a"), seg=8)
    [t.box((DU + 6.5 + k * .28, Y + .87, BV1 - .85 + (k % 3) * .2), (.20, .05, .07), hx("#6b7a86")) for k in range(3)]; 
    for F in ((BU0, BV0 + .1, BU1, BV0 + .1, TY - .5, HT), (BU0 + .1, BV0, BU0 + .1, BV1, TY - .5, SY + 1.2), (BU0, BV1, BU1, BV1, TY - .5, TY + 7), (RUN0 + .95, BV1 - .05, BU1, BV1 - .05, TY + 7, SY + 1.2), (BU1, BV0, BU1, VM, TY - .5, HT), (BU1, VM, BU1, BV1, TY + 2.9, HT)): lfence(*F)
stair_block(NW, SM)
lsign(BU1 + 1.27, (VM + BV1) / 2, TY + 2.98, PI / 2, t="새 등대 전망대 가는 길", w=2.7, h=.42, bg="#f4f4f0", fg="#234b6e", edge="#c9d3d8"); NW.box((BU1 + 1.2, TY + 2.76, (VM + BV1) / 2), (.1, .46, 2.8), WHT)
lsign(DU + 5.0, BV1 - .16, TY + 1.95, PI, t="1950년 9월, 등대에 불을 켜라", s="섬을 줄여 만든 모형", w=3.2, h=.7, bg="#26344f", fg="#f6e9bf", edge="#c9b56e"); NW.box((DU + 5.0, TY + 1.6, BV1 - .09), (3.3, .74, .06), hx("#26344f"))
# 붉은 다리: 계단 꼭대기 → 하늘정원 한가운데
RB = hx("#a8322b")
def red_bridge(w_, t):
    u0, u1 = DU - .55, DU + 1.75; va, vb = BV1 - .4, DV - 2.6; ya, yb = SY, DK + .06; n = 16
    for k in range(n): f0, f1 = k / n, (k + 1) / n; y = ya + (yb - ya) * (f0 + f1) / 2; v0, v1 = va + (vb - va) * f0, va + (vb - va) * f1; a, b = ya + (yb - ya) * f0, ya + (yb - ya) * f1; t.quad(V(u0, a, v0), V(u1, a, v0), V(u1, b, v1), V(u0, b, v1), hx("#8d9498") if k % 2 else hx("#9aa1a5"))
    for u in (u0, u1):
        w_.beam(V(u, ya - .16, va), V(u, yb - .10, vb), .16, .34, RB); [w_.beam(V(u, ya + h, va), V(u, yb + h, vb), .08, .08, RB) for h in (1.05, .6)]
        for k in range(8): f0, f1 = k / 7, min(1, (k + 1) / 7); p, q = V(u, ya + (yb - ya) * f0, va + (vb - va) * f0), V(u, ya + (yb - ya) * f1, va + (vb - va) * f1); w_.beam(p, p + V(0, 1.05, 0), .07, .07, RB); (k < 7) and w_.beam(p + V(0, .05, 0), q + V(0, 1.0, 0), .05, .05, RB)
        for k in range(4): f0, f1 = k / 4, (k + 1) / 4; lfence(u, va + (vb - va) * f0, u, va + (vb - va) * f1, ya + (yb - ya) * f1 - .3, ya + (yb - ya) * f0 + 1.0)
red_bridge(NW, SM); lfence(BU0 + .2, BV1 - .02, DU - .7, BV1 - .02, SY - .5, SY + 1.1); lfence(DU + 1.95, BV1 - .02, RUN0 + .2, BV1 - .02, SY - .5, SY + 1.1); [NW.beam(V(a, SY + h, BV1), V(b, SY + h, BV1), .06, .06, STEEL) for a, b in ((BU0 + .2, DU - .6), (DU + 1.8, RUN0 + .9)) for h in (1.0, .55)]
place(m, SM, 0, 0, 0, yaw=FY); NWM = Mesh(); place(NWM, NW, 0, 0, 0, yaw=FY)
GLW = Mesh(); gc = hx("#a9d3df")                                                          # 비치는 유리(따로)
for v0, v1, y0 in ((BV0 + .1, VM, TY), (VM, BV1, TY + 3.0)): GLW.quad(V(BU1 + .02, y0, v0), V(BU1 + .02, y0, v1), V(BU1 + .02, TY + 14.5, v1), V(BU1 + .02, TY + 14.5, v0), gc)
GLW.quad(V(RUN0 + 1.0, TY, BV1 + .02), V(BU1, TY, BV1 + .02), V(BU1, TY + 14.5, BV1 + .02), V(RUN0 + 1.0, TY + 14.5, BV1 + .02), gc)
gp = Mesh(); place(gp, GLW, 0, 0, 0, yaw=FY); PARTS.append(("stair-glass", "stairglass", gp, (0, 0, 0), 0.0, {"kind": "glass"}))
for u, v in ((13.6, -7.9), (3.0, -6.6), (13.2, 5.6)): p = Ls(u, v); lamp(m, p[0], p[1], TY)
for u, v, a in ((9.4, 5.6, PI), (4.8, 5.7, PI)): p = Ls(u, v); bench(m, p[0], p[1], a + FY, TY)
FLAT = lambda u, v: -8.6 < u < 13 and abs(v) < 6
print("spots deck", DK, "bridge", SY)

# ── 숲 ─────────────────────────────────────────────────────────────
KIND = ["cherry", "zelkova", "cherry", "zelkova", "oldpine", "oldpine", "pine", "oldpine", "zelkova", "plane", "cherry", "oldpine"]; GRID = {}; count = 0          # 소사나무·벚나무 같은 낮은 잎나무와 소나무
def free(x, z, r): i, j = int(x // 5), int(z // 5); return all((x - p) ** 2 + (z - q) ** 2 > r * r for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) for p, q in GRID.get((a, b), []))
HOLES = [(PX, PZ, PR + 2.2), (MUX, MUZ, 11.5), (fx, fz, 9.5), (OFX, OFZ, 7.8), (OFX + s_ * 7, OFZ + c_ * 7, 5.5), (QTX, QTZ, 7.6), (*GUN, 4.6), (129, -78, 17), (MU_SP[0] + 1.5, MU_SP[2] + .5, 7.5), (OFX + s_ * 12, OFZ + c_ * 12, 6.0), (MUX + np.sin(YM) * 14, MUZ + np.cos(YM) * 14, 6.0)]
VIEWC = [(VWX, VWZ, VYAW, 34)]
def low_view(x, z):
    """앞마당 망원경에서 인천대교를 보는 쪽: 나무를 낮게."""
    p = Ls(*BSC); d = (x - p[0]) * .63 + (z - p[1]) * -.777; e = abs((x - p[0]) * .777 + (z - p[1]) * .63); return d if 0 < d < 60 and e < 4 + d * .4 else 0
def blocked(x, z, pad):
    u, v = Li(x, z)
    if any(a - 1 - pad < u < b + 1.5 + pad and c - .6 - pad < v < d + .8 + pad for a, b, c, d in PLAT): return True
    if near_road(x, z, pad) or on_pier(x, z, 2 + pad) or any(np.hypot(x - a, z - b) < r + pad for a, b, r in HOLES): return True
    if any((x - a) ** 2 + (z - b) ** 2 < (r + .35) ** 2 for a, b, r in RKL if r > .6): return True                       # 바위를 뚫고 자라지 않게
    for a, b, yaw, ln in VIEWC:
        d = (x - a) * np.sin(yaw) + (z - b) * np.cos(yaw); e = abs((x - a) * np.cos(yaw) - (z - b) * np.sin(yaw))
        if 0 < d < ln and e < 3.5 + d * .55: return True
    return False
for _ in range(16000):
    x, z = rnd.u(-84, 135), rnd.u(-98, 116); sd = bilin(SD, x, z); y = H(x, z)
    if sd < 8.5 or y < 4.0 or blocked(x, z, 1.7): continue
    u, v = Li(x, z); d0 = min(np.hypot(max(a - u, u - b, 0), max(c - v, v - d, 0)) for a, b, c, d in PLAT)
    if not free(x, z, 4.1 if d0 < 45 else 4.7) or bilin(SLOPE, x, z) > 1.5: continue
    GRID.setdefault((int(x // 5), int(z // 5)), []).append((x, z)); k = rnd.pick(KIND); h = rnd.u(5.4, 8.0) if "pine" in k else rnd.u(5.0, 7.2)
    if sd < 16: h *= .78
    h = min(h, max(2.6, TOP + 3.8 - y)) if d0 < 14 else h
    lv = low_view(x, z); h = min(h, TOP + 1.0 - lv * .06 - y) if lv else h
    if h < 2.6: continue
    tree_mark(m, x, y - .15, z, h, k, post=near_road(x, z, 9) or d0 < 5); count += 1
for _ in range(900):
    x, z = rnd.u(150, 240), rnd.u(-172, -115); ss = bilin(SS_, x, z)
    if ss < 6.0 or not free(x, z, 3.0) or count > 1200: continue
    GRID.setdefault((int(x // 5), int(z // 5)), []).append((x, z)); tree_mark(m, x, H(x, z) - .1, z, rnd.u(3.2, 5.2), rnd.pick(["oldpine", "pine", "oldpine", "cherry"]), post=False); count += 1
print("trees", count)
for u, v, h, k in ((18.4, -12.6, 5.6, "oldpine"), (3.2, -10.2, 4.2, "oldpine"), (-1.2, -9.4, 3.0, "bonsai"), (15.8, 6.6, 4.2, "cherry"), (-9.8, 4.9, 2.6, "bonsai"), (17.6, .4, 3.0, "bonsai")): p = Ls(u, v); tree_mark(m, p[0], H(*p) - .05, p[1], h, k)
for u, v, r, k in ((-3.6, -11.6, 1.2, "shrub"), (-1.6, -9.6, 1.0, "shrub"), (6.8, -9.2, .9, "shrub"), (11.4, -9.6, .8, "shrub"), (16.6, 3.2, .8, "shrub"), (10.8, 6.6, .7, "shrub"), (7.4, 8.4, .8, "shrub"), (-10.6, 6.6, .8, "shrub")): p = Ls(u, v); bush_mark(m, p[0], TY - .05, p[1], r, k)
nb = 0
for _ in range(5200):
    x, z = rnd.u(-84, 200), rnd.u(-150, 116); sd = bilin(SD, x, z); y = H(x, z)
    if (sd < 5.5 and bilin(SS_, x, z) < 6) or y < 2.6 or blocked(x, z, .5) or nb > 420: continue
    bush_mark(m, x, y - .08, z, rnd.u(.5, 1.25), rnd.pick(["shrub", "shrub", "grass", "grass", "grass"])); nb += 1
GRC = [hx(c) for c in ("#8aa552", "#77953f", "#a3a052", "#6f8f3e")]; FLC = [hx(c) for c in ("#e58fb4", "#f0d25a", "#ffffff", "#c86fa8")]                    # 길가 풀과 패랭이꽃
for P, w, n_, far in ((ROAD, 2.2, 560, 2.2), (BR, 2.0, 400, 2.2), (TRAIL, 1.2, 260, 2.2), (ROAD, 2.6, 700, 8.0), (BR, 2.4, 520, 8.0), (TRAIL, 1.4, 560, 7.0)):
    N = normals(P)
    for _ in range(n_):
        k = rnd.i(len(P) - 1); s = rnd.pick([-1, 1]); o = w + rnd.u(.15, far); x, z = P[k][0] + N[k][0] * s * o, P[k][1] + N[k][1] * s * o
        if near_road(x, z, -.35) or on_pier(x, z, .2) or np.hypot(x - PX, z - PZ) < PR + .8 or any(np.hypot(x - a, z - b) < r for a, b, r in ((MUX, MUZ, 9.5), (OFX, OFZ, 5.6), (QTX, QTZ, 6.4), (fx, fz, 7.0), (OFX + s_ * 6.6, OFZ + c_ * 6.6, 4.4))) or bilin(RKW, x, z) > .5: continue
        (wildflower(m, x, H(x, z), z, rnd, rnd.pick(FLC)) if rnd.chance(.24) else tuft(m, x, H(x, z) - .02, z, rnd, rnd.pick(GRC), h=rnd.u(.22, .52), n=6))
for _ in range(420):
    u, v = rnd.u(-9, 16.5), rnd.u(-7, 6.6); p = Ls(u, v)
    if abs(v) < .6 or (abs(u) < 1.0 and -3.4 < v < 0) or np.hypot(u, v) < 1.7 or -6.2 < v < -3.6 or 2.6 < v < 4.6 or (11.8 < u and v < -3.4): continue
    tuft(m, p[0], TY - .03, p[1], rnd, rnd.pick(GRC + [hx("#b9a565")]), h=rnd.u(.10, .22), n=4)

# ── 사람들 ──────────────────────────────────────────────────────────
def cp(x, z, a, y, **kw): crowd_person(m, float(x), float(z), a, rnd, y=y, **kw)
for t_, s, a in ((19, -1.9, 2.4), (20.2, -2.2, .5), (25.5, 1.8, 2.9), (28.6, 1.4, 1.2), (36, .9, 2.7)): q = side_A(t_, s); cp(q[0], q[1], a, QY)
for x, z, a in ((139, -80, 2.2), (141, -78.6, -1.0), (148, -78, 1.2), (131.2, -78, 2.8)): cp(x, z, a, QY - .06)
for x, z, a in ((146, -100, 1.0), (151, -103, 2.2), (158, -112, .6), (143, -96.5, -2.0), (163, -118, 2.6), (138.6, -103.5, 1.7)): cp(x, z, a, H(x, z))
for x, z, a in ((fx + 1.5, fz + 2.4, 2.6), (fx - 1.0, fz - 3.6, 2.2)): cp(x, z, a, MUY + .04)
p = og(1.5, ozf + 2.4); cp(p[0], p[1], YO + PI / 2 - .3, OFY + .05); p = og(2.6, ozf + 3.2); cp(p[0], p[1], YO + PI / 2 + .3, OFY + .05)
for a, r in ((.6, 4.4), (.95, 4.6), (2.2, 8.6), (4.0, 4.7), (5.0, 7.0)): cp(PX + r * np.cos(a), PZ + r * np.sin(a), -a + PI if r < 6 else -a, PY + .02)
p = vg(1.8, 1.0); cp(p[0], p[1], VYAW - PI / 2, VWY)
for u, v, a in ((3.0, -5.6, 1.0), (4.2, -5.9, 1.5), (9.0, 3.6, 2.2), (1.4, 4.6, 1.2), (14.6, -8.6, 2.6)): p = Ls(u, v); cp(p[0], p[1], a + FY, TY + (.05 if u > 12 else 0))
for r, d, a in ((6.6, 40, -.7), (7.2, 62, -1.1), (5.2, 172, -2.6), (5.6, 100, -1.8), (6.4, 300 - 360, 1.0)): p = Ls(DU + r * np.cos(np.radians(d)), DV + r * np.sin(np.radians(d))); cp(p[0], p[1], a + FY, DK)

# ── 저장 ────────────────────────────────────────────────────────────
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "walk", "palmido.glb")
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
n0 = len(m.p)
for src in (T, RK): b = len(m.p); m.p.extend(src.p); m.c.extend(src.c); m.i.extend([b + k for k in src.i])
print("tris", len(m.i) // 3, "+", len(NWM.i) // 3); glbkit.save_tile_groups([(m, "palmido-walk", 120.0), (NWM, "palmido-nowalk-light", 200.0)], out, "palmido-walk")

# ── 움직이는 것: 등대 불빛, 갈매기, 배, 깃발, 산책객 ────────────────────────────────────────
def light_beam(t):
    """새 등대 불빛: 멀수록 옅어지는 긴 빛기둥 둘(속·겉). 밤에만 보여요. 10초에 한 바퀴."""
    for r0, r1, Ln, c, kk in ((.35, 3.6, 330.0, (1.0, .95, .80), .26), (.6, 7.0, 330.0, (1.0, .96, .84), .10), (.9, 10.5, 330.0, (1.0, .97, .88), .050), (1.2, 14.5, 330.0, (1.0, .98, .92), .028), (1.5, 19.0, 330.0, (1.0, 1.0, .95), .016)):
        S = np.linspace(0, 1, 9); G = [[V(1.4 + Ln * s, .012 * Ln * s + (r0 + (r1 - r0) * s) * .55 * np.sin(a), (r0 + (r1 - r0) * s) * np.cos(a)) for a in np.linspace(0, 2 * PI, 15)[:-1]] for s in S]; f = lambda s: tuple(min(1.0, (kk * (1 - s) ** 1.8) ** (1 / 2.2) * v) for v in c)
        for i in range(len(S) - 1):
            for j in range(14): q = [G[i][j], G[i + 1][j], G[i + 1][(j + 1) % 14], G[i][(j + 1) % 14]]; b = len(t.p); t.p += q; t.c += [f(S[i]), f(S[i + 1]), f(S[i + 1]), f(S[i])]; t.i += [b, b + 1, b + 2, b, b + 2, b + 3]
tl = Ls(TU, TV); LY = TY + 22.5
PARTS.append(("beam-nightlit-clear", "beamNight", build(light_beam), (tl[0], LY, tl[1]), 0.6, {"kind": "turn", "speed": round(2 * PI / 10, 4)})); o0 = Ls(0, 0)
GB = scaled(build(gull_body), 1.25); GW = {s: scaled(build(gull_wing, s), 1.25) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(150, -8, 16, 11), (160, 6, 22, 15), (138, -30, 18, 13), (165, -60, 26, 14), (150, -100, 20, 10), (20, 90, 34, 30), (-20, -10, 40, 58), (190, -140, 24, 18), (70, 60, 26, 34)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, 0, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": round(.22 + .03 * (k % 4), 3), "phase": k * .47}))
    for s in (-1, 1): PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, 0, z), 0.0, {"kind": "flap", "boat": f"gull{k}", "pivot": [.04, .07, .12 * s], "phase": k + (PI if s < 0 else 0)}))
from harbor_props import container_ship, bulk_carrier, tug, Local
class RR:                                                                               # harbor_props 가 쓰는 난수 꼴
    def integers(self, a, b): return a + rnd.i(b - a)
import harbor_props as HP; HP.WL = 0.0
CS = Mesh(); container_ship(CS, 0, 0, 0, L=150, B=24, rng=RR()); BC = Mesh(); bulk_carrier(BC, 0, 0, 0, L=140, B=24); TG = Mesh(); tug(TG, 0, 0, 0)
PARTS += [("ship-container", "cship", CS, (330, WY, 420), float(np.radians(62)), {"kind": "cruise", "len": 1000, "speed": 4.2, "phase": .12}), ("ship-bulk", "bship", BC, (-520, WY, 560), float(np.radians(-150) + PI), {"kind": "cruise", "len": 760, "speed": 3.0, "phase": .5}), ("ship-tug", "tug", TG, (252, WY, 40), float(np.radians(74)), {"kind": "cruise", "len": 420, "speed": 3.4, "phase": .7})]
FB = build(fishing_boat, 0.0, rnd=rnd); FB2 = build(fishing_boat, 0.0, hexcol("#eef2f4"), hexcol("#b8453a"), flags=False, rnd=rnd)
PARTS += [("fisher0", "fisher", FB, (205, WY, 30), .6, {"kind": "drift", "phase": .4}), ("fisher1", "fisher2", FB2, (188, WY, -62), 2.2, {"kind": "drift", "phase": 2.1}), ("fisher2", "fisher2", FB2, (-60, WY, 150), .2, {"kind": "cruise", "len": 260, "speed": 2.2, "phase": .3}), ("ferry1", "ship2", SHIP2, (420, WY, -330), float(np.radians(200)), {"kind": "cruise", "len": 420, "speed": 5.0, "phase": .2})]
for k, (dx, c) in enumerate(((-1.4, ["#f4f4f2", "#f4f4f2"]), (1.4, ["#2f6fb3", "#7fb6d8"]))):
    c0, s0 = np.cos(YM), np.sin(YM); u, v = 9.4, 4.6 + dx; x, z = MUX + u * c0 + v * s0, MUZ - u * s0 + v * c0; PARTS.append((f"pole{k}", "pole", build(lambda t: (t.cyl((0, 0), .07, .05, 0, 8.2, hx("#dfe2e2"), seg=8), t.cyl((0, 0), .09, .09, 8.2, 8.33, hx("#e0b23a"), seg=8), t.box((0, -.4, 0), (.8, .5, .8), hx("#b5b0a5")))), (x, MUY, z), 0.0, {"kind": "still"})); PARTS.append((f"flag{k}", f"flag{k}", build(lambda t: cloth_flag(t, 1.9, 1.2, [hx(q) for q in c])), (x + .06, MUY + 8.0, z), .4, {"kind": "flag", "len": 1.9, "phase": k * 1.3}))
W_ = []
def seg_walk(P, i, j, off=.6): a, b = P[i], P[j]; d = np.array([b[0] - a[0], b[1] - a[1]]); ln = np.hypot(*d); n = np.array([-d[1], d[0]]) / ln * off; W_.append((float(a[0] + n[0]), float(a[1] + n[1]), float(np.arctan2(-d[1], d[0])), float(ln)))
a, b = side_A(9, .6), side_A(38, .6); W_.append((float(a[0]), float(a[1]), float(np.arctan2(-uA[1], uA[0])), 29.0)); a = np.array(PIER_B) + uB * 6; W_.append((float(a[0]), float(a[1]), float(np.arctan2(-uB[1], uB[0])), 36.0))
add_walkers(PARTS, W_, rnd, y=QY)
for n, (P, i, j, o) in enumerate(((ROAD, near_i(ROAD, 79, -38.5), near_i(ROAD, 70, -28.5), .7), (BR, near_i(BR, 102.8, -31), near_i(BR, 101, -15), -.6), (ROAD, near_i(ROAD, 61.6, -11), near_i(ROAD, 59.2, 0), -.7))):
    W_ = []; seg_walk(P, i, j, o); add_walkers(PARTS, W_, rnd, y=float(P[i][2]) + .06, prefix=f"hiker{n}x", ground=True)
add_walkers(PARTS, [(PX - 6.4, PZ + 5.4, .06, 12.0)], rnd, y=PY + .02, prefix="plazaw")

# ── 자리 이름과 장면 설명 ────────────────────────────────────────────────────
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
def lsp(u, v, y): p = Ls(u, v); return sp(p[0], y, p[1])
st = side_A(11.0, .0); q = side_A(30.0, .4); mu = MU_SP; of = og(.35, ozf + 2.6); vp = vg(-1.2, .6)
SPOTS = {"start": sp(st[0], QY + .05, st[1]), "look": sp(tl[0], TOP + 14, tl[1]), "f-pier": sp(q[0], QY + .05, q[1]), "f-beach": sp(150.5, H(150.5, -106.5) + .05, -106.5), "f-plaza": sp(PX - 1.0, PY + .06, PZ - 5.6), "f-mural": sp(mu[0], mu[1] + .1, mu[2]), "f-office": sp(of[0], OFY + .08, of[1]), "f-sea": sp(vp[0], VWY + .02, vp[1]),
         "f-old": lsp(2.0, -4.6, TY + .08), "f-wall": lsp(4.6, 3.4, TY + .08), "f-deck": lsp(DU + 3.6, DV + .8, DK + .02), "f-new": lsp(BU1 + 2.6, VM + 1.6, TY + .05)}
for sid, (u, v, a) in SC_AT.items(): SPOTS[f"scope-{sid}"] = lsp(u, v, DK)
SPOTS["scope-bridge"] = lsp(BSC[0], BSC[1] + 1.0, TY + .05)
def wdir(a): d = np.array([np.cos(a), np.sin(a)]); return [round(float(d[0] * C_ - d[1] * S_), 3), 0.0, round(float(d[0] * S_ + d[1] * C_), 3)]
SEATS = [{"id": f"scope-{sid}", "label": lab, "board": f"scope-{sid}", "at": f"scope-{sid}", "near": 2.4, "look": LOOK, "zoom": 2.6, "dur": 22, "tilt": tl_, "hint": hint, "done": "망원경 시간이 다 됐어! 다른 쪽도 보러 가자."}
         for sid, lab, LOOK, tl_, hint in (("songdo", "🔭 송도 보기", [.968, 0.0, -.25], -.02, "망원경으로 송도를 봐! 바다 건너 높은 건물들이 줄지어 서 있어."), ("muui", "🔭 무의도 보기", [-.925, 0.0, -.381], -.01, "망원경으로 무의도를 봐! 저 큰 섬 쪽으로 해가 져."),
                                           ("isles", "🔭 남쪽 섬 보기", [-.30, 0.0, .954], -.01, "망원경으로 남쪽 섬들을 봐! 영흥도에 있는 발전소 굴뚝도 찾아 봐."), ("bridge", "🔭 인천대교 보기", [.63, 0.0, -.777], -.01, "망원경으로 인천대교를 봐! 높은 기둥 두 개가 보여? 우리 배가 저 밑을 지나왔어."))]
# 먼 풍경: 실제 방위대로, 보이는 크기를 지키면서 가까이 당겨 놓아요. (동, 남) km 거리는 팔미도(37.3584, 126.5106)에서 쟀어요
ZOOM = 1.7                                                                                # 잘 보이게 보이는 크기를 1.7 배로 키웠어요(어림)
def pull(e, s, far=5.3):
    d = np.hypot(e, s); k = min(1.0, far * .68 / d); return e * k * 1000, s * k * 1000, k
def isle(e, s, rx, rz, h, yaw=0.0, color="#5e7a55", far=5.3): x, z, k = pull(e, s, far); return {"x": round(x), "z": round(z), "rx": round(rx * 1000 * k * ZOOM * .8), "rz": round(rz * 1000 * k * ZOOM * .8), "h": round(h * k * ZOOM * 1.1), "yaw": yaw, "color": color}
ISL = [isle(-7.9, -2.4, 1.2, 1.5, 244, .1), isle(-8.0, -4.3, .95, 1.3, 230, -.2), isle(-8.1, -3.3, 1.0, 2.6, 120, .0), isle(-6.5, -1.55, .42, .5, 74), isle(-5.6, -.95, .12, .12, 26),                    # 무의도(호룡곡산·국사봉)·소무의도·해녀도
       isle(-10.6, -7.9, 2.2, 1.6, 150, .3, far=5.8), isle(-13.0, -9.5, 2.0, 1.4, 170, .1, far=6.0),                                                                           # 용유도
       isle(1.3, -14.4, 2.6, 1.8, 255, .1, far=6.0), isle(4.4, -13.0, 2.4, 1.4, 145, -.1, far=6.0), isle(-3.0, -9.6, 7.0, .8, 22, .0, "#7b8a63", far=5.4), isle(2.5, -9.0, 4.0, .7, 26, -.1, "#74865f", far=5.4),        # 영종도(백운산)와 낮은 바닷가
       isle(7.6, -12.9, .9, .6, 108, far=6.0), isle(14.1, -8.0, 2.2, 1.3, 217, .4, far=6.1), isle(12.5, -5.0, 5.0, .7, 20, .5, "#8a9284", far=5.6),                                          # 월미산·문학산·송도 땅
       isle(6.4, 11.8, 4.2, 1.5, 168, .15, far=5.6), isle(11.5, 8.5, 4.5, 1.4, 120, -.5, far=6.0), isle(1.6, 12.4, 1.1, 1.0, 105, far=5.6), isle(-3.4, 11.0, 2.8, 1.6, 156, -.1, far=5.5), isle(-5.4, 12.4, 1.8, 1.2, 110, far=5.6),     # 대부도·선재도·영흥도
       isle(-17.8, 12.0, 2.6, 1.2, 166, .2, far=6.0), isle(-21.0, 9.0, 1.6, .9, 140, far=6.1), isle(-26.0, 14.5, 3.6, 1.6, 290, far=6.15), isle(3.0, 6.1, .10, .08, 14, color="#8a7a60"), isle(17.0, 1.5, 6.0, 1.0, 40, 1.2, "#8d988c", far=6.1)]   # 자월도·승봉도 쪽·덕적도
TW = []
for k in range(46):                                                                         # 송도의 높은 건물들
    e, s = 9.8 + rnd.u(0, 3.3), -2.0 - rnd.u(0, 3.6); x, z, q = pull(e, s, 5.0); TW.append([round(x), round(z), round(rnd.u(38, 62) * q * 1.3), round(rnd.u(34, 52) * q * 1.3), round(rnd.u(85, 190) * q * ZOOM)])
x, z, q = pull(11.4, -2.95, 5.0); TW.append([round(x), round(z), 30, 30, round(305 * q * ZOOM)])
for e, s, w, d, h in ((-5.3, -10.1, 900, 150, 34), (-6.7, -12.0, 700, 140, 36), (-4.6, -10.9, 26, 26, 100)): x, z, q = pull(e, s, 5.6); TW.append([round(x), round(z), round(w * q * 1.4), round(d * q), round(h * q * ZOOM)])                 # 인천국제공항 터미널과 관제탑
for e, s in ((-6.95, 13.3), (-6.6, 13.5), (-6.25, 13.6)): x, z, q = pull(e, s, 4.9); TW.append([round(x), round(z), 11, 11, round(250 * q * ZOOM)])                                                                          # 영흥화력 굴뚝
x, z, q = pull(-6.6, 13.2, 5.4); TW.append([round(x), round(z), 170, 60, 34])
KB = .44; br = lambda e, s: [round(e * 1000 * KB), round(s * 1000 * KB)]
FAR = {"from": [0, 0], "seaY": WY, "mist": .10, "far": True, "islands": ISL, "towers": TW, "bridge": {"line": [br(-1.4, -8.75), br(1.6, -7.55), br(4.97, -6.15), br(7.4, -4.9), br(9.4, -3.3)], "y": round(80 * KB * 1.35), "pylons": [[*br(4.60, -6.30), round(238.5 * KB * ZOOM), -.39], [*br(5.34, -5.99), round(238.5 * KB * ZOOM), -.39]]}}
NIGHT = {"glow": {"lamp": []}, "warm": [sp(tl[0], LY, tl[1]), sp(tl[0], LY, tl[1])], "spots": [{"at": lsp(7.0, 6.2, TY + .6), "to": lsp(0, 0, TY + 4.5), "color": "#ffe2b0", "power": .5}, {"at": lsp(-9.0, 11.0, TY + .8), "to": lsp(DU, DV - 2, TY + 11), "color": "#dfe9ff", "power": .5}]}
extras = {"spots": SPOTS, "signs": SIGNS, "seats": SEATS, "water": WY, "minWalkY": .02, "cell": .5, "ground": False, "backdrop": "none", "sea": {"rect": [-7000.0, -7000.0, 7000.0, 7000.0], "y": WY, "color": "#4b8490"}, "camFar": 6600, "fogAt": [600, 4200], "viewFar": 1.0,
          "twoDeck": [[round(Ls((BU0 + BU1) / 2, VM)[0], 2), round(Ls((BU0 + BU1) / 2, VM)[1], 2), 8.6]], "fences": FENCES, "night": NIGHT, "farView": FAR}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "palmido-movers.glb"), "palmido movers", extras); print("spots", SPOTS)
