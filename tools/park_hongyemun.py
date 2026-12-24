"""홍예문 가는 길 (2026-12-19) — 차이나타운·자유공원 장면(paeru)의 동쪽 끝에 이어 붙여요.

자유공원 벚꽃길 끝 → 송학로(좁은 찻길, 언덕 집들) → 홍예문 위 다리 → 남쪽 양옆 돌계단 → 홍예문 → 북쪽 절개지.
좌표: 차이나타운 장면(x 동, z 남, 인천역 y = 0). 이 자리는 먼 풍경 땅(harbor.glb, 40 m 칸)이 이미 덮고 있어요.
그래서 땅은 먼 땅을 자르지 않고 그 위에 얹어요: 늘 먼 땅보다 같거나 높고, 바깥 가장자리는 먼 땅 바로 밑으로 접어 넣어요.
(휴대폰에서 이 조각이 멀어 숨겨져도 그 자리에 먼 땅이 그대로 보여요.)

사진 (위키미디어 공용): Hongyemoon2026.jpg · 홍예문3.jpg · 20160909_홍예문.jpg · 인천_자유공원_홍예문.jpg
 - 문 앞면: 네모나게 다듬은 화강석을 줄 맞춰 쌓고, 반원 아치 둘레에 쐐기돌, 홍예 받침 띠, 맨 위에 갓돌과 쇠 난간.
 - 통로 안: 아래는 검은 화강석, 둥근 천장은 붉은 벽돌.
 - 절개지 옆벽: 마름모꼴로 다듬은 화강석을 비스듬히(물매) 쌓은 축대, 위에는 풀과 덩굴. 벽 밑에 바위.
 - 길: 아스팔트, 노란 가장자리 선, 흰 정지선, 볼록 거울 기둥, 흰 조형물.
사실: 1906년 착공·1908년 준공, 높이 13 m · 폭 7 m, 옆면은 마름모꼴 화강석, 위쪽 안은 붉은 벽돌 (한국민족문화대백과),
      아치 통로 폭 4.5 m · 산마루를 약 9 m 깎음 (서울신문 2012). 통로 길이는 자료가 없어 10 m 로 어림했어요.
"""
import os, math
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box as sbox
from shapely.ops import unary_union
from glbkit import Mesh, hexcol, mix
from walkkit import shade, tint, place

HERE = os.path.dirname(os.path.abspath(__file__))
H_ = hexcol
HALF, HALF_B, B = 5.0, 5.15, 0.24          # 문 두께의 반 · 다리 판 반 · 축대 물매(높이 1 m 에 뒤로 0.24 m)
FOOT0 = 3.65                               # 문 앞면 아래 반폭: 길 높이에서 앞면 폭 7.3 m (사진·'폭 7 m')
RA = 2.3                                   # 아치 반지름 (통로 폭 4.6 m)
GU = 9.2                                   # 다리 판(문 위 송학로)의 반 길이

# ── 작은 도우미 ─────────────────────────────────────────────────────────────
def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def bright(c, k): return [float(min(1., max(0., v * k))) for v in c]
def smooth1d(y, w):
    w = max(1, int(w) | 1); return np.convolve(np.pad(np.asarray(y, float), w // 2, mode="edge"), np.ones(w) / w, "valid")
def chaikin(P, n=2):
    P = np.asarray(P, float)
    for _ in range(n):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]): Q += [a * .75 + b * .25, a * .25 + b * .75]
        Q.append(P[-1]); P = np.array(Q)
    return P
def resample(P, step):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.linspace(0, d[-1], max(2, int(np.ceil(d[-1] / step)) + 1))
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
def noise2(x, z, k=1.0):
    x = np.asarray(x, float) * k; z = np.asarray(z, float) * k
    return .5 + .25 * np.sin(x * 1.7 + np.sin(z * .9) * 2.1) * np.cos(z * 1.3 - x * .4) + .25 * np.sin(x * .53 - z * .71 + 1.3)

class Line:
    """굽은 길 가운데 선: s(길이) · d(옆으로, + 는 진행 방향 오른쪽) 좌표."""
    def __init__(self, P, step=.5):
        self.P = resample(P, step); D = np.diff(self.P, axis=0); seg = np.hypot(D[:, 0], D[:, 1]); self.s = np.r_[0, np.cumsum(seg)]; self.L = float(self.s[-1])
        T = np.gradient(self.P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); self.T = T; self.N = np.c_[-T[:, 1], T[:, 0]]
    def at(self, s):
        s = np.asarray(s, float); return np.stack([np.interp(s, self.s, self.P[:, 0]), np.interp(s, self.s, self.P[:, 1])], -1)
    def tn(self, s):
        s = np.asarray(s, float); tx = np.interp(s, self.s, self.T[:, 0]); tz = np.interp(s, self.s, self.T[:, 1]); n = np.hypot(tx, tz); tx, tz = tx / n, tz / n
        return np.stack([tx, tz], -1), np.stack([-tz, tx], -1)
    def off(self, s, d): return self.at(s) + self.tn(s)[1] * np.expand_dims(np.asarray(d, float), -1)
    def project(self, X, Z):
        X = np.asarray(X, float); Z = np.asarray(Z, float); shp = np.broadcast(X, Z).shape
        X = np.broadcast_to(X, shp).ravel(); Z = np.broadcast_to(Z, shp).ravel()
        A = self.P[:-1]; AB = self.P[1:] - A; L2 = np.maximum((AB ** 2).sum(1), 1e-12); SL = np.sqrt(L2)
        s = np.empty(X.size); d = np.empty(X.size)
        for a in range(0, X.size, 1500):
            px = X[a:a + 1500, None]; pz = Z[a:a + 1500, None]
            t = np.clip(((px - A[:, 0]) * AB[:, 0] + (pz - A[:, 1]) * AB[:, 1]) / L2, 0, 1)
            qx = A[:, 0] + t * AB[:, 0] - px; qz = A[:, 1] + t * AB[:, 1] - pz; dd = qx * qx + qz * qz
            j = dd.argmin(1); r = np.arange(j.size); s[a:a + 1500] = self.s[j] + t[r, j] * SL[j]
            cr = AB[j, 0] * (pz[:, 0] - A[j, 1]) - AB[j, 1] * (px[:, 0] - A[j, 0])
            d[a:a + 1500] = np.where(cr >= 0, 1., -1.) * np.sqrt(dd[r, j])
        return s.reshape(shp), d.reshape(shp)

def add_tris(M, P, C):
    """삼각형 여러 개를 한꺼번에: P (n,3,3), C (n,3) 면 색."""
    P = np.asarray(P, float).reshape(-1, 3); C = np.repeat(np.asarray(C, float), 3, 0); n0 = len(M.p)
    M.p += list(P); M.c += [list(c) for c in C]; M.i += list(range(n0, n0 + len(P)))
def tri_poly(poly):
    """오목한 다각형도 삼각형으로 (shapely 제약 들로네)."""
    out = []
    for g in getattr(poly, "geoms", [poly]):
        if g.is_empty or g.area < 1e-5: continue
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            c = np.asarray(t.exterior.coords)[:3]
            if abs((c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[2, 0] - c[0, 0]) * (c[1, 1] - c[0, 1])) > 1e-7: out.append(c)
    return out

# ── 먼 풍경 땅(harbor.glb 의 harbor-ground) ─────────────────────────────────────
FGT = None
def _fg_tris():
    from glbread import read_triangles
    T, _c, _g, N, _n, _x = read_triangles(os.path.join(HERE, "..", "assets", "walk", "harbor.glb"))
    g = np.asarray(T[N == 0], float)
    k = (g[:, :, 0].max(1) > 470) & (g[:, :, 0].min(1) < 920) & (g[:, :, 2].max(1) > -160) & (g[:, :, 2].min(1) < 300)
    return g[k]
def FG(x, z):
    x = np.maximum(np.asarray(x, float), 560.02); z = np.asarray(z, float); shp = np.broadcast(x, z).shape
    X = np.broadcast_to(x, shp).ravel(); Z = np.broadcast_to(z, shp).ravel(); out = np.full(X.size, np.nan)
    for t in FGT:
        k = np.flatnonzero((X >= t[:, 0].min() - 1e-6) & (X <= t[:, 0].max() + 1e-6) & (Z >= t[:, 2].min() - 1e-6) & (Z <= t[:, 2].max() + 1e-6))
        if not k.size: continue
        k = k[np.isnan(out[k])]
        if not k.size: continue
        ax, az = t[0, 0], t[0, 2]; bx, bz = t[1, 0] - ax, t[1, 2] - az; cx, cz = t[2, 0] - ax, t[2, 2] - az; den = bx * cz - cx * bz
        if abs(den) < 1e-9: continue
        px, pz = X[k] - ax, Z[k] - az; u = (px * cz - cx * pz) / den; w = (bx * pz - px * bz) / den
        ok = (u >= -1e-7) & (w >= -1e-7) & (u + w <= 1 + 1e-7)
        out[k[ok]] = t[0, 1] + u[ok] * (t[1, 1] - t[0, 1]) + w[ok] * (t[2, 1] - t[0, 1])
    out = np.where(np.isnan(out), 0., out)
    return out.reshape(shp) if shp else float(out[0])

# ── 설계: 길 · 높이 ──────────────────────────────────────────────────────────
AX = unit((math.sin(math.radians(10)), -math.cos(math.radians(10))))      # 통로 방향(북쪽 절개지로, 북북동 10°)
UX = np.array([-AX[1], AX[0]])                                             # 문 앞면을 따라(동쪽)
G0 = np.array([730.6, 82.6])                                               # 문 가운데 (OSM 홍예문로 × 송학로)
def GP(u, v): return G0 + u * UX + v * AX
def W3(u, v, y): p = G0 + u * UX + v * AX; return np.array([p[0], float(y), p[1]])

def ease(t, a=.14):
    t = np.clip(np.asarray(t, float), 0, 1); vm = 1 / (1 - a)
    return np.where(t < a, vm * t * t / (2 * a), np.where(t > 1 - a, 1 - vm * (1 - t) ** 2 / (2 * a), vm * (t - a / 2)))

def treads_regular(v0, v1, y0, y1, rise=.16, run=.32, flight=12):
    """v0→v1 로 올라가는 반듯한 돌계단: (앞 v, 뒤 v, 디딤판 높이) 목록. 열두 단마다 쉼참."""
    n = max(1, int(round(abs(y1 - y0) / rise))); r = (y1 - y0) / n; nf = int(math.ceil(n / flight)); L = v1 - v0
    land = (L - n * run) / max(1, nf - 1) if nf > 1 else 0.
    if land < 0 or nf == 1: run, land = L / n, 0.
    out, v = [], v0
    for k in range(1, n + 1):
        ln = run + (land if (k % flight == 0 and k < n) else 0.); out.append((v, v + ln, y0 + k * r)); v += ln
    a, b, y = out[-1]; out[-1] = (a, v1, y)
    return out
def treads_follow(v0, v1, yfun, rise=.15):
    """매끈한 높이선(yfun)을 따라가는 계단길: 높이가 rise 만큼 바뀔 때마다 한 단."""
    vs = np.linspace(v0, v1, int((v1 - v0) / .02) + 2); ys = yfun(vs); y0 = float(ys[0]); out = []; a = v0; lvl = y0
    for v, y in zip(vs, ys):
        if abs(y - lvl) >= rise * .5 + 1e-9 and v - a > .26:
            out.append((a, v, lvl)); a = v; lvl = lvl + math.copysign(rise, y - lvl)
    out.append((a, v1, float(yfun(np.array([v1]))[0]) if abs(float(yfun(np.array([v1]))[0]) - lvl) < rise else lvl))
    return out
def tread_line(TR):
    """디딤판 위를 매끈하게 덮는 선(갓돌·옆벽·축대 윗선): 오르는 쪽은 앞 끝, 내리는 쪽은 뒤 끝을 잇는 두 꺾은선 가운데 높은 쪽."""
    A = np.array([a for a, b, y in TR] + [TR[-1][1]]); B_ = np.array([TR[0][0]] + [b for a, b, y in TR]); Y = np.array([y for a, b, y in TR])
    Y1 = np.r_[Y, Y[-1]]; Y2 = np.r_[Y[0], Y]
    def f(v):
        v = np.asarray(v, float); return np.maximum(np.interp(v, A, Y1), np.interp(v, B_, Y2))
    return f

def setup():
    global FGT, HY, S_G, YR, Y_G, Y_TOP, Y_DECK, SH, SHY, SB0, SB1, S_RED, ST_TR, ST_LINE, NP_TR, NP_LINE, VN, HN
    if FGT is None: FGT = _fg_tris()
    d1 = unit((37., -49.)); I = GP(0, -15.); A_, B2 = I - d1 * 6.5, GP(0, -8.5); tt = np.linspace(0, 1, 15)[:, None]
    south = np.r_[[I - d1 * k for k in (46., 34., 22., 12.)], (1 - tt) ** 2 * A_ + 2 * (1 - tt) * tt * I + tt ** 2 * B2, [GP(0, -6.)]]
    north = chaikin([tuple(GP(0, 10)), tuple(GP(0, 13)), tuple(GP(.35, 16.5)), (733.7, 62.0), (735.2, 53.5), (738.4, 43.6), (744.1, 33.0), (750.6, 22.6), (755.6, 14.0), (759.2, 7.0)], 3)
    HY = Line(np.r_[south, [GP(0, 0)], north], .5); S_G = float(HY.project(*G0)[0])
    P, N = HY.P, HY.N
    base = np.max(np.stack([FG(P[:, 0] + N[:, 0] * k, P[:, 1] + N[:, 1] * k) for k in (-7.5, -4, 0, 4, 7.5)]), 0)
    y = smooth1d(base, 41) + .24; v = HY.s - S_G; k = np.abs(v) <= 10.0; ia, ib = np.flatnonzero(k)[[0, -1]]
    y[k] = np.interp(HY.s[k], [HY.s[ia], HY.s[ib]], [y[ia], y[ib]])
    YR = np.maximum(smooth1d(np.maximum(y, base + .14), 9), base + .12)
    Y_G = float(np.interp(S_G, HY.s, YR)); Y_TOP = Y_G + 13.0; Y_DECK = Y_TOP - .25
    # 북쪽 절개지 벽 높이(길 위로): 문 앞에서 다리 높이, 북쪽 끝으로 갈수록 낮아져요
    VN = np.array([5.0, 9, 14, 20, 26, 32, 38, 44, 50, 56, 61, 64.5]); HN = np.array([0, 12.6, 12.1, 11.0, 9.6, 7.9, 6.1, 4.4, 2.8, 1.5, .6, .12]); HN[0] = Y_DECK - float(np.interp(S_G + 5, HY.s, YR))
    HN[1] = min(HN[1], HN[0] - .1)
    # 남쪽 양옆 돌계단: 홍예문로 어깨(v -34.5)에서 다리 보도(v -5.15)까지
    ST_TR = treads_regular(-34.5, -HALF_B, float(np.interp(S_G - 34.5, HY.s, YR)) + .12, Y_DECK + .12); ST_LINE = tread_line(ST_TR)
    # 송학로: 벚꽃길 끝(장면 끝) → 홍예문 위 다리 → 동쪽 내리막
    Wp = chaikin([(553.1, 53.35), (566, 53.9), (581, 55.0), (600, 58.7), (620, 62.4), (640, 66.2), (660, 70.0), (677, 73.6), (693, 77.0), (705.5, 79.4), tuple(GP(-17, 0)), tuple(GP(-14, 0)), tuple(GP(-12, 0))], 3)
    Ep = chaikin([tuple(GP(12, 0)), tuple(GP(14, 0)), tuple(GP(17, 0)), (750.8, 83.6), (757.5, 80.4), (765, 78.7), (773.5, 78.7), (780, 80.3), (786.5, 84.4), (792, 91.5), (796.5, 99.5), (801, 109), (806.5, 121), (811.5, 133), (814, 143)], 3)
    SH = Line(np.r_[Wp, Ep], .5); SB0 = float(SH.project(*GP(-12, 0))[0]); SB1 = float(SH.project(*GP(12, 0))[0]); S_RED = float(SH.project(581., 55.)[0])
    s = SH.s; y_end = float(FG(*SH.P[-1])) + .26; w0 = 20.0
    y = np.where(s <= w0, 47.25, 47.25 + (Y_DECK - 47.25) * ease((s - w0) / (SB0 - w0)))
    e0 = SB1 + 6.0; y = np.where(s >= SB0, np.where(s <= e0, Y_DECK, Y_DECK + (y_end - Y_DECK) * ease((s - e0) / (s[-1] - e0))), y)
    lat = np.max(np.stack([FG(SH.P[:, 0] + SH.N[:, 0] * k, SH.P[:, 1] + SH.N[:, 1] * k) for k in (-5, -2.5, 0, 2.5, 5)]), 0)
    low = (s > 30) & (y < lat + .2)
    if low.any(): print("송학로가 먼 땅에 묻히는 곳을 올려요", int(low.sum())); y = np.where(low, lat + .2, y)
    SHY = y
    # 북동쪽 테두리 계단길: 다리 보도 → 절개지 북쪽 끝 어깨
    NP_TR = treads_follow(HALF_B, 64.5, lambda vv: rimY(vv) + .12); NP_LINE = tread_line(NP_TR)
    print(f"홍예문: 문 밑 길 {Y_G:.2f} m, 다리 {Y_DECK:.2f} m, 남쪽 계단 {len(ST_TR)}단, 북동 계단길 {len(NP_TR)}단, 송학로 {SH.L:.0f} m")

def roadY(s): return np.interp(s, HY.s, YR)
def ry(v): return float(np.interp(S_G + v, HY.s, YR))
def shY(s): return np.interp(s, SH.s, SHY)
def sh_hw(s): s = np.asarray(s, float); return 3.45 - .55 * sstep(S_RED, S_RED + 5, s)
SH_G = .45                                                                  # 송학로 배수로 폭
def foot(v):
    v = np.asarray(v, float); return np.where(v >= 0, FOOT0 + .95 * sstep(HALF, 18., v), FOOT0 + .95 * sstep(HALF, 15., -v))   # 문 쪽으로 좁아지는 절개지
def lead_w(v):
    v = np.asarray(v, float); return np.where((v > -38.6) & (v < -34.0), np.maximum(hw_road(v) + .8, float(foot(-34.5)) + 2.65), hw_road(v) + .8)   # 계단 앞 마당
def hw_road(v): return 2.15 + .85 * sstep(6., 17., np.abs(np.asarray(v, float)))
def rimY(v):
    v = np.asarray(v, float); r = roadY(S_G + v); north = r + np.interp(v, VN, HN)
    south = np.where(v < ST_TR[0][0], r + .12, ST_LINE(v) - .12) if "ST_LINE" in globals() else r
    return np.where(v > HALF_B, np.where(v > 64.5, r + .12, north), np.where(v < -HALF_B, south, Y_DECK))
def dtop(v):
    v = np.asarray(v, float); return foot(np.where(np.abs(v) < HALF, np.sign(v + 1e-9) * HALF, v)) + B * np.maximum(0, rimY(v) - roadY(S_G + v) - .12)

# ── 땅 높이 ────────────────────────────────────────────────────────────────
def T_design(X, Z):
    X = np.asarray(X, float); Z = np.asarray(Z, float)
    s, d = SH.project(X, Z); Ts = shY(s) - np.maximum(0, np.abs(d) - 6.6) * .55
    sh, dh = HY.project(X, Z); v = sh - S_G; Tr = rimY(v) - np.maximum(0, np.abs(dh) - dtop(v) - 2.4) * .32
    return np.maximum(Ts, Tr)
def HE(X, Z):
    X = np.asarray(X, float); Z = np.asarray(Z, float); f = FG(X, Z)
    h = np.maximum(f + .1, T_design(X, Z)); w = sstep(560., 573., X)
    return (f + .12) * (1 - w) + h * w

# ── 겹치면 안 되는 자리(길·문·계단) ──────────────────────────────────────────
def band(line, s0, s1, dl, dr, step=.5):
    ss = np.r_[np.arange(s0, s1, step), s1]; L = line.off(ss, dl(ss)); R = line.off(ss, dr(ss))
    return Polygon(np.r_[L, R[::-1]]).buffer(0)
def zones():
    global EXCL, Z_LANE, Z_GATE, Z_CUTN, Z_CUTS, Z_LEADN, Z_LEADS
    Z_LANE = band(SH, 0, SH.L, lambda s: -(sh_hw(s) + SH_G), lambda s: sh_hw(s) + SH_G)
    Z_GATE = Polygon([GP(-GU, -HALF_B), GP(GU, -HALF_B), GP(GU, HALF_B), GP(-GU, HALF_B)])
    vN = lambda s: s - S_G
    Z_CUTN = band(HY, S_G + HALF, S_G + 64.5, lambda s: -dtop(vN(s)), lambda s: dtop(vN(s)) + 2.6)
    Z_CUTS = band(HY, S_G - 34.5, S_G - HALF, lambda s: -(dtop(vN(s)) + 2.3), lambda s: dtop(vN(s)) + 2.3)
    Z_LEADN = band(HY, S_G + 64.0, HY.L, lambda s: -(hw_road(vN(s)) + .8), lambda s: hw_road(vN(s)) + .8)
    Z_LEADS = band(HY, 0, S_G - 34.0, lambda s: -lead_w(vN(s)), lambda s: lead_w(vN(s)))
    EXCL = unary_union([Z_LANE, Z_GATE, Z_CUTN, Z_CUTS, Z_LEADN, Z_LEADS])

def region():
    global REG, TER
    xs = np.arange(561, 834, 2.); zs = np.arange(-34, 172, 2.); XX, ZZ = np.meshgrid(xs, zs)
    mask = T_design(XX, ZZ) > FG(XX, ZZ) + .14
    cells = shapely.box(XX[mask] - 1.05, ZZ[mask] - 1.05, XX[mask] + 1.05, ZZ[mask] + 1.05)
    reg = unary_union(list(cells)).buffer(2.5).union(EXCL.buffer(2.0)).intersection(sbox(560, -40, 840, 180))
    reg = max(getattr(reg, "geoms", [reg]), key=lambda g: g.area); REG = Polygon(reg.exterior).simplify(.5).buffer(0)
    TER = REG.difference(EXCL).buffer(0)

def terrain(m):
    """땅: 길·문·계단 자리를 뺀 나머지를 들로네 삼각형으로. 길 가장자리는 길과 같은 점을 써서 틈이 없어요."""
    rng = np.random.default_rng(7)
    gx, gz = np.meshgrid(np.arange(560.8, 840, 1.6), np.arange(-40, 182, 1.6)); gx = gx + rng.uniform(-.35, .35, gx.shape); gz = gz + rng.uniform(-.35, .35, gz.shape)
    inner = TER.buffer(-.45); shapely.prepare(inner); cand = shapely.points(gx.ravel(), gz.ravel()); keep = shapely.contains(inner, cand)
    pts = [np.c_[gx.ravel()[keep], gz.ravel()[keep]]]
    for g in getattr(TER, "geoms", [TER]):
        for ring in [g.exterior] + list(g.interiors):
            L = ring.length; n = max(4, int(L / .55)); pts.append(np.array([ring.interpolate(t).coords[0] for t in np.linspace(0, L, n, endpoint=False)]))
    P = np.unique(np.round(np.concatenate(pts), 3), axis=0)
    tris = shapely.get_parts(shapely.delaunay_triangles(shapely.multipoints(P)))
    TERp = TER.buffer(.02); shapely.prepare(TERp); EX = EXCL.buffer(-.02); shapely.prepare(EX)
    cen = shapely.centroid(tris); ok = shapely.contains(TERp, cen) & ~shapely.contains(EX, cen)
    C3 = shapely.get_coordinates(tris[ok]).reshape(-1, 4, 2)[:, :3]
    Y = HE(C3[..., 0], C3[..., 1])
    edge = REG.exterior; on_edge = shapely.distance(edge, shapely.points(C3.reshape(-1, 2))).reshape(C3.shape[:2]) < .05
    Y = np.where(on_edge & (C3[..., 0] > 561.), FG(C3[..., 0], C3[..., 1]) - .05, Y)
    T3 = np.stack([C3[..., 0], Y, C3[..., 1]], -1)
    n = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); ny = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-9)
    cx, cz = C3[..., 0].mean(1), C3[..., 1].mean(1); nz = noise2(cx, cz, .21); nz2 = noise2(cz, cx, .63)
    s_, d_ = SH.project(cx, cz); woods = (d_ < -9) & (cx < 712) | (cx < 600)
    cols = []
    G1, G2, G3, WD, SO = H_("#6f8a3e"), H_("#7b9548"), H_("#62803a"), H_("#5a6c35"), H_("#857759")
    for i in range(len(T3)):
        c = mix(G1, G2, nz[i]) if nz2[i] > .45 else mix(G1, G3, nz[i])
        if woods[i]: c = mix(c, WD, .55 + .3 * nz2[i])
        if ny[i] < .74: c = mix(c, mix(SO, WD, .45), min(.55, (.74 - ny[i]) * 2.2))   # 가파른 비탈은 흙빛이 조금
        cols.append(bright(c, .93 + .14 * nz2[i]))
    add_tris(m, T3, cols); print("홍예문 땅 삼각형", len(T3))
    return T3

def skirt(M, P2, ytop, out, col, deep=.35):
    """구조물 가장자리(P2, 높이 ytop)와 바깥 땅 사이를 세로 벽으로 메워요. out = 바깥쪽 방향(가장자리마다)."""
    P2 = np.asarray(P2, float); he = HE(P2[:, 0], P2[:, 1]); probe = shapely.points(P2 + np.asarray(out, float) * .45); tp = TER.buffer(.05); shapely.prepare(tp)
    ok = shapely.contains(tp, probe)
    for i in range(len(P2) - 1):
        if not (ok[i] and ok[i + 1]): continue
        a, b = P2[i], P2[i + 1]; ya, yb = float(ytop[i]), float(ytop[i + 1])
        lo_a, hi_a = min(ya, he[i]) - deep, max(ya, he[i]); lo_b, hi_b = min(yb, he[i + 1]) - deep, max(yb, he[i + 1])
        M.quad((a[0], lo_a, a[1]), (b[0], lo_b, b[1]), (b[0], hi_b, b[1]), (a[0], hi_a, a[1]), col)

def V(p, y): return (float(p[0]), float(y), float(p[1]))
def gbox(M, u0, u1, y0, y1, v0, v1, col, top=None, bottom=True):
    """문 좌표(u 앞면 따라, v 통로 따라)로 세운 네모 덩이."""
    c = [W3(u, v, y) for y in (y0, y1) for v in (v0, v1) for u in (u0, u1)]          # 0..3 아래, 4..7 위
    q = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    for k, f in enumerate(q):
        if k == 0 and not bottom: continue
        M.quad(*[c[i] for i in f], (top if (k == 1 and top is not None) else (col if k != 0 else shade(col, .2))))

# ── 홍예문: 앞면 · 쐐기돌 · 갓돌 · 난간 ──────────────────────────────────────────
GRAN = ["#a49c8e", "#ada595", "#9b9384", "#b2aa9b", "#a19a8c", "#978f81", "#a8a092"]
RAIL = H_("#4b5350")
def face_top_w():
    yf = ry(HALF) + .12; return FOOT0 + B * (Y_TOP - .35 - yf)
def face(M, MD, sv):
    rng = np.random.default_rng(1908 + (sv > 0))
    yr = ry(sv * HALF); yf = yr + .12; ys = yr + 4.4; yc = Y_TOP - .35
    we = lambda y: FOOT0 + B * (y - yf)
    face_ = Polygon([(-FOOT0, yr - .05), (FOOT0, yr - .05), (we(yc), yc), (-we(yc), yc)])
    disc = Point(0, ys).buffer(RA, 72); ring_out = Point(0, ys).buffer(RA + .76, 72); up = sbox(-12, ys - .001, 12, ys + 12)
    opening = unary_union([sbox(-RA, yr - 1, RA, ys), disc.intersection(up)])
    impost = sbox(-(RA + .95), ys - .24, RA + .95, ys)
    ring_out = Point(0, ys).buffer(RA + .62, 72); zone = unary_union([opening, ring_out.intersection(up), impost]); usable = face_.difference(zone)
    P = lambda u, y, o: W3(u, sv * (HALF + o), y)
    MORT = H_("#77736b")
    for c in tri_poly(face_.difference(opening)): M.tri(P(c[0][0], c[0][1], 0), P(c[1][0], c[1][1], 0), P(c[2][0], c[2][1], 0), MORT)
    y = yr - .05; row = 0
    while y < yc - .05:                                                              # 줄 맞춰 쌓은 네모 돌(줄 높이를 번갈아)
        h = (.37 if row % 2 else .32) + rng.uniform(-.025, .025)
        if yc - (y + h) < .22: h = yc - y
        u = -we(y + h) - .8 - rng.uniform(0, .9)
        while u < we(y + h) + .8:
            L = rng.uniform(.62, 1.18); g = sbox(u, y, u + L, y + h).intersection(usable).buffer(-.017, join_style=2); u += L
            if g.is_empty: continue
            col = bright(H_(GRAN[rng.integers(len(GRAN))]), rng.uniform(.88, 1.08)); o = .03 + rng.uniform(0, .015)
            for part in getattr(g, "geoms", [g]):
                if part.area < .02: continue
                cc = np.asarray(part.exterior.coords)[:-1]
                if part.convex_hull.area - part.area < 1e-4:
                    ct = np.asarray(part.centroid.coords[0]); pc = P(ct[0], ct[1], o + .03)
                    for a, b in zip(cc, np.roll(cc, -1, 0)): MD.tri(pc, P(a[0], a[1], o), P(b[0], b[1], o), col)
                else:
                    for t in tri_poly(part): MD.tri(P(t[0][0], t[0][1], o), P(t[1][0], t[1][1], o), P(t[2][0], t[2][1], o), col)
        y += h; row += 1
    VC = H_("#b6ae9f"); nv = 23                                                       # 쐐기돌(가운데 이맛돌은 더 크고 도드라져요)
    for k in range(nv):
        a0 = math.pi * k / nv + .009; a1 = math.pi * (k + 1) / nv - .009; key = k == nv // 2
        ro = RA + .6 + (.12 if key else 0); o = .07 if key else .04; col = bright(VC, rng.uniform(.93, 1.06))
        Q = lambda a, r, oo: P(r * math.cos(a), ys + r * math.sin(a), oo)
        MD.quad(Q(a0, RA, o), Q(a1, RA, o), Q(a1, ro, o), Q(a0, ro, o), col)
        MD.quad(Q(a0, ro, o), Q(a1, ro, o), Q(a1, ro, -.1), Q(a0, ro, -.1), shade(col, .1))
        for a in (a0, a1): MD.quad(Q(a, RA, o), Q(a, ro, o), Q(a, ro, -.1), Q(a, RA, -.1), shade(col, .18))
        MD.quad(Q(a0, RA, o), Q(a1, RA, o), Q(a1, RA, -.78), Q(a0, RA, -.78), shade(col, .22))
    for su in (-1, 1):                                                                # 홍예 받침 띠(아치가 시작하는 높이)
        u0, u1 = sorted((su * (RA - .02), su * (RA + .95)))
        gbox(MD, u0, u1, ys - .24, ys, sv * (HALF - .2), sv * (HALF + .08), H_("#b3ab9b"), bottom=True)
    wt = we(yc)                                                                       # 갓돌
    for u0 in np.arange(-wt - .3, wt + .3, 1.25):
        u1 = min(u0 + 1.23, wt + .3); gbox(M, u0, u1, yc, Y_TOP, sv * (HALF - .45), sv * (HALF + .14), bright(H_("#b9b1a2"), rng.uniform(.95, 1.04)), top=H_("#bdb6a8"))
    # 쇠 난간: 기둥 + 위·가운데·아래 가로대 + 촘촘한 살 (사진 004)
    vp = sv * (HALF - .08); posts = np.linspace(-wt - .25, wt + .25, int(2 * wt / 1.9) + 1)
    for u in posts: gbox(M, u - .04, u + .04, Y_TOP, Y_TOP + 1.18, vp - .04, vp + .04, RAIL)
    for hy in (.12, .62, 1.12): M.beam(W3(posts[0], vp, Y_TOP + hy), W3(posts[-1], vp, Y_TOP + hy), .05, .05, RAIL)
    for u in np.arange(posts[0] + .13, posts[-1], .13):                                 # 살: 얇은 띠(앞뒤 같은 면)
        a, b = W3(u - .011, vp, Y_TOP + .12), W3(u + .011, vp, Y_TOP + .12); MD.quad(a, b, b + (0, 1., 0), a + (0, 1., 0), RAIL)
    return ys

def passage(M, MD):
    """통로 안: 아래는 검은 화강석, 둥근 천장은 붉은 벽돌 (사진 홍예문3)."""
    rng = np.random.default_rng(1906); DG = ["#6d6a64", "#66635d", "#75726b", "#5f5c57", "#6a6761"]
    for su in (-1, 1):
        for v0 in np.arange(-HALF, HALF - 1e-6, 1.0):                                  # 뒤판(줄눈)
            v1 = v0 + 1.0; M.quad(W3(su * RA, v0, ry(v0) - .05), W3(su * RA, v1, ry(v1) - .05), W3(su * RA, v1, ry(v1) + 4.4), W3(su * RA, v0, ry(v0) + 4.4), H_("#3f3d3a"))
        yy, row = 0., 0
        while yy < 4.4 - .05:
            h = min(4.4 - yy, .42 + rng.uniform(-.04, .04)); h = 4.4 - yy if 4.4 - yy - h < .2 else h
            v = -HALF + (rng.uniform(.1, .5) if row % 2 else 0.)
            if row % 2: v = -HALF
            while v < HALF - .02:
                L = min(rng.uniform(.55, 1.0), HALF - v); a, b = v + .012, v + L - .012; c0, c1 = yy + .012, yy + h - .012
                col = bright(H_(DG[rng.integers(len(DG))]), rng.uniform(.85, 1.12)); o = .03
                quoin = abs(a + HALF) < .05 or abs(b - HALF) < .05
                if quoin: col = bright(H_(GRAN[rng.integers(len(GRAN))]), .86)
                cs = [(a, c0), (b, c0), (b, c1), (a, c1)]; ct = ((a + b) / 2, (c0 + c1) / 2)
                Pp = lambda vv, y_, oo: W3(su * (RA - oo), vv, ry(vv) + y_)
                for (p, q) in zip(cs, cs[1:] + cs[:1]):
                    MD.tri(Pp(ct[0], ct[1], o + .025), Pp(p[0], p[1], o), Pp(q[0], q[1], o), col)
                    MD.quad(Pp(p[0], p[1], 0), Pp(q[0], q[1], 0), Pp(q[0], q[1], o), Pp(p[0], p[1], o), shade(col, .15))
                v += L
            yy += h; row += 1
    # 벽돌 천장: 길이 방향으로 줄을 맞춘 벽돌(길이 24 cm), 줄마다 반장 엇갈림
    vv0, vv1 = -(HALF - .78), HALF - .78; dth = .085 / RA; nc = int(math.pi / dth); dth = math.pi / nc
    for k in range(18):
        a0, a1 = math.pi * k / 18, math.pi * (k + 1) / 18
        for v0 in np.arange(vv0, vv1 - 1e-6, 1.0):
            v1 = min(v0 + 1.0, vv1); Q = lambda a, v: W3(RA * math.cos(a), v, ry(v) + 4.4 + RA * math.sin(a))
            M.quad(Q(a0, v0), Q(a1, v0), Q(a1, v1), Q(a0, v1), H_("#4a3a33"))
    BR = H_("#96463a")
    for c in range(nc):
        a0, a1 = c * dth + .0028, (c + 1) * dth - .0028; v = vv0 - (.12 if c % 2 else 0.)
        while v < vv1:
            a, b = max(v, vv0) + .008, min(v + .24, vv1) - .008; v += .24
            if b - a < .05: continue
            k = rng.uniform(.74, 1.1) * (.92 if rng.random() < .15 else 1.); col = bright(BR, k)
            Q = lambda ang, vq: W3((RA - .012) * math.cos(ang), vq, ry(vq) + 4.4 + (RA - .012) * math.sin(ang))
            MD.quad(Q(a0, a), Q(a1, a), Q(a1, b), Q(a0, b), col)
    lamps = []
    for v in (-2.6, 0., 2.6):                                                        # 천장 등
        y = ry(v) + 4.4 + RA - .02; gbox(MD, -.18, .18, y - .09, y, v - .32, v + .32, H_("#f2ead2")); lamps.append([float(c) for c in W3(0, v, y - .25)])
    return lamps

# ── 절개지 축대(마름모꼴 화강석, 물매) ─────────────────────────────────────────
STONES = ["#8f8e88", "#9a978f", "#7f7e79", "#a3a098", "#87857e", "#949189", "#8a8983", "#9d9a92"]
MOSS = [H_("#7b8463"), H_("#6a7552"), H_("#848c69")]
def wall_point(s, side, yp, o):
    """축대 면 위의 점: s(길 따라), 발치에서 높이 yp, 면에서 바깥으로 o."""
    s = np.asarray(s, float); v = s - S_G; T_, N_ = HY.tn(s); d = side * (foot(v) + B * yp)
    p = HY.at(s) + N_ * np.expand_dims(d, -1); n_h = -side * N_; k = 1 / math.sqrt(1 + B * B)
    p = p + n_h * np.expand_dims(o * k, -1); y = roadY(s) + .12 + yp + o * B * k
    return np.stack([p[..., 0], y, p[..., 1]], -1)
def rubble_wall(M, MD, s0, s1, side, topfun, seed):
    rng = np.random.default_rng(seed)
    ss = np.r_[np.arange(s0, s1, .5), s1]; hh = np.maximum(topfun(ss) - (roadY(ss) + .12), .02)
    for i in range(len(ss) - 1):                                                     # 뒤판(줄눈 색) — 걷기 칸이 벽으로 읽어요
        a, b = ss[i], ss[i + 1]
        M.quad(wall_point(a, side, 0, -.02), wall_point(b, side, 0, -.02), wall_point(b, side, hh[i + 1], -.02), wall_point(a, side, hh[i], -.02), H_("#5f5d58"))
    reg = Polygon([(s0, -.05)] + [(s1, -.05)] + [(s, h) for s, h in zip(ss[::-1], hh[::-1])]).buffer(0)
    seeds = []
    a_, b_ = .68, .34                                                                 # 마름모 줄: 한 줄 건너 반 칸씩 엇갈리면 칸이 마름모가 돼요(谷積み)
    for r in range(int(hh.max() / b_) + 3):
        yy = .1 + r * b_
        for s in np.arange(s0 - .7 + (a_ / 2 if r % 2 else 0), s1 + .7, a_ * rng.uniform(.9, 1.1)): seeds.append((s + rng.uniform(-.1, .1), yy + rng.uniform(-.06, .06)))
    cells = shapely.get_parts(shapely.voronoi_polygons(MultiPoint(seeds), extend_to=reg.envelope.buffer(2)))
    n = 0
    for cell in cells:
        g = cell.intersection(reg).buffer(-.022, join_style=2)
        for part in getattr(g, "geoms", [g]):
            if part.is_empty or part.area < .025: continue
            cc = np.asarray(part.exterior.coords)[:-1]; ct = np.asarray(part.centroid.coords[0]); hloc = float(np.interp(ct[0], ss, hh))
            col = bright(H_(STONES[rng.integers(len(STONES))]), rng.uniform(.84, 1.1))
            mz = noise2(ct[0], ct[1] * 2.3, .37) + .45 * ct[1] / max(hloc, 1) + rng.uniform(-.15, .15)
            if mz > .95: col = mix(col, MOSS[rng.integers(3)], min(.75, (mz - .95) * 2.2))
            o = rng.uniform(.06, .11); rim = wall_point(cc[:, 0], side, cc[:, 1], .015); pc = wall_point(ct[0], side, ct[1], o)
            for j in range(len(cc)): MD.tri(pc, rim[j], rim[(j + 1) % len(cc)], col)
            n += 1
    return n

def rock(M, c, size, seed, flat=.7):
    """벽 밑 바위(자연석 색 → 셰이더가 얼룩과 이끼를 얹어요)."""
    rng = np.random.default_rng(abs(int(seed))); seg, rings = 9, 6
    th = np.linspace(0, 2 * math.pi, seg, endpoint=False); ph = np.linspace(-.35, math.pi / 2, rings)
    R = size * (1 + rng.uniform(-.22, .22, (rings, seg))); R[-1] = R[-1].mean()
    P = np.array([[[c[0] + R[i, j] * math.cos(ph[i]) * math.cos(th[j]) * (1.2 if j % 3 == 0 else 1), c[1] + R[i, j] * math.sin(ph[i]) * flat * size / size, c[2] + R[i, j] * math.cos(ph[i]) * math.sin(th[j])] for j in range(seg)] for i in range(rings)])
    base = [H_("#8b8367"), H_("#857e64"), H_("#938a6e")]
    for i in range(rings - 1):
        for j in range(seg):
            col = bright(base[rng.integers(3)], rng.uniform(.85, 1.1)); a, b2, c2, d = P[i, j], P[i, (j + 1) % seg], P[i + 1, (j + 1) % seg], P[i + 1, j]
            M.tri(a, b2, c2, col); M.tri(a, c2, d, col)

# ── 홍예문로(절개지·통로·앞뒤 길) 바닥 ───────────────────────────────────────
def road_floor(M, MD):
    ASP, KERB, SHO, YL, WH = H_("#4b4f56"), H_("#b7b2a6"), H_("#8e8a82"), H_("#e2b23a"), H_("#eeeeea")
    ss = np.r_[np.arange(0, HY.L, .5), HY.L]; vs = ss - S_G; y = roadY(ss); hw = hw_road(vs)
    def outer(v):
        av = abs(v)
        if av < HALF: return RA
        if HALF <= v <= 64.5 or -34.5 <= v <= -HALF: return float(foot(v))
        return float(lead_w(v))
    OU = np.array([outer(v) for v in vs])
    for side in (-1, 1):
        A0 = HY.off(ss, np.zeros_like(ss)); A1 = HY.off(ss, side * hw); K1 = HY.off(ss, side * np.minimum(hw + .2, OU)); S1 = HY.off(ss, side * OU)
        L0 = HY.off(ss, side * (hw - .32)); L1 = HY.off(ss, side * (hw - .2))
        for i in range(len(ss) - 1):
            j = i + 1; ya, yb = y[i], y[j]; kh_a = .04 if abs(vs[i]) < HALF else .12; kh_b = .04 if abs(vs[j]) < HALF else .12
            M.quad(V(A0[i], ya), V(A0[j], yb), V(A1[j], yb), V(A1[i], ya), ASP)
            MD.quad(V(L0[i], ya + .02), V(L0[j], yb + .02), V(L1[j], yb + .02), V(L1[i], ya + .02), YL)
            M.quad(V(A1[i], ya), V(A1[j], yb), V(A1[j], yb + kh_b), V(A1[i], ya + kh_a), shade(KERB, .12))
            M.quad(V(A1[i], ya + kh_a), V(A1[j], yb + kh_b), V(K1[j], yb + kh_b), V(K1[i], ya + kh_a), KERB)
            if OU[i] > hw[i] + .21: M.quad(V(K1[i], ya + kh_a), V(K1[j], yb + kh_b), V(S1[j], yb + kh_b), V(S1[i], ya + kh_a), SHO)
        out = np.repeat(np.atleast_2d(side), len(ss), 0) * HY.tn(ss)[1]
        lead = (vs > 64.0) | (vs < -34.0)
        skirt(M, S1[lead], y[lead] + .12, out[lead], H_("#96988f"))
    for i in range(len(ss) - 1):
        if min(abs(vs[i]), abs(vs[i + 1])) < 13.5: continue
        for d0, d1 in ((-.2, -.08), (.08, .2)):
            a0, a1 = HY.off(ss[i], d0), HY.off(ss[i], d1); b0, b1 = HY.off(ss[i + 1], d0), HY.off(ss[i + 1], d1)
            MD.quad(V(a0, y[i] + .02), V(b0, y[i + 1] + .02), V(b1, y[i + 1] + .02), V(a1, y[i] + .02), YL)
    for v0, sgn in ((15.0, -1), (-12.0, 1)):                                         # 흰 정지선(오른쪽 통행: 문으로 들어오는 차선)
        s0 = S_G + v0; P0 = HY.off(np.array([s0 - .2, s0 + .2]), np.zeros(2)); P1 = HY.off(np.array([s0 - .2, s0 + .2]), np.full(2, sgn * (hw_road(v0) - .15)))
        yy = ry(v0) + .02; MD.quad(V(P0[0], yy), V(P0[1], yy), V(P1[1], yy), V(P1[0], yy), WH)

# ── 계단 · 계단길 ──────────────────────────────────────────────────────────
def steps_on_rim(M, MD, side, TR, LINE, width, cheek=.28, gap=.22, lamps=None, lamp_at=()):
    """절개지 위 테두리를 따라 놓은 돌계단(디딤판·챌판·안쪽 갓돌과 난간·바깥 옆벽)."""
    TRD, TRD2, RIS, COP, CHK = H_("#b7b2a7"), H_("#aca79c"), H_("#8d8a83"), H_("#b9b3a5"), H_("#a29d92")
    di = lambda s: side * (dtop(s - S_G) + gap); do = lambda s: side * (dtop(s - S_G) + gap + width)
    prev = None
    for k, (a, b, y) in enumerate(TR):
        ss = np.linspace(S_G + a, S_G + b, max(2, int((b - a) / .5) + 2)); Pi = HY.off(ss, di(ss)); Po = HY.off(ss, do(ss))
        col = TRD if k % 2 else TRD2
        for i in range(len(ss) - 1): M.quad(V(Pi[i], y), V(Pi[i + 1], y), V(Po[i + 1], y), V(Po[i], y), col)
        MD.quad(V(Pi[0], y + .015), V(Po[0], y + .015), V(Po[0] + HY.tn(ss[0])[0] * .05, y + .015), V(Pi[0] + HY.tn(ss[0])[0] * .05, y + .015), shade(col, .25))
        if prev is not None:
            lo, hi = min(prev, y) - .02, max(prev, y); M.quad(V(Pi[0], lo), V(Po[0], lo), V(Po[0], hi), V(Pi[0], hi), RIS)
        else: M.quad(V(Pi[0], y - .55), V(Po[0], y - .55), V(Po[0], y), V(Pi[0], y), RIS)                     # 첫 단 앞면(땅·길까지)
        if k == len(TR) - 1: M.quad(V(Pi[-1], y - .55), V(Po[-1], y - .55), V(Po[-1], y), V(Pi[-1], y), RIS)
        prev = y
    v0, v1 = TR[0][0], TR[-1][1]; ss = np.r_[np.arange(S_G + v0, S_G + v1, .5), S_G + v1]; vs = ss - S_G
    ytop = LINE(vs); yr = rimY(vs)
    C0 = HY.off(ss, side * (dtop(vs) - .06)); C1 = HY.off(ss, di(ss)); O0 = HY.off(ss, do(ss)); O1 = HY.off(ss, do(ss) + side * cheek)
    for i in range(len(ss) - 1):
        j = i + 1; ca, cb = ytop[i] + .2, ytop[j] + .2; oa, ob = ytop[i] + .28, ytop[j] + .28
        M.quad(V(C0[i], ca), V(C0[j], cb), V(C1[j], cb), V(C1[i], ca), COP)                                   # 안쪽 갓돌 윗면
        M.quad(V(C0[i], yr[i] - .1), V(C0[j], yr[j] - .1), V(C0[j], cb), V(C0[i], ca), shade(COP, .1))          # 절개지 쪽 옆면
        M.quad(V(C1[i], ytop[i] - .45), V(C1[j], ytop[j] - .45), V(C1[j], cb), V(C1[i], ca), shade(COP, .16))   # 계단 쪽 옆면
        M.quad(V(O0[i], oa), V(O0[j], ob), V(O1[j], ob), V(O1[i], oa), CHK)                                   # 바깥 옆벽
        M.quad(V(O0[i], ytop[i] - .6), V(O0[j], ytop[j] - .6), V(O0[j], ob), V(O0[i], oa), shade(CHK, .14))
    for i in (0, -1):                                                                  # 갓돌·옆벽 끝 마구리
        M.quad(V(C0[i], yr[i] - .1), V(C1[i], yr[i] - .1), V(C1[i], ytop[i] + .2), V(C0[i], ytop[i] + .2), shade(COP, .12))
        M.quad(V(O0[i], ytop[i] - .6), V(O1[i], ytop[i] - .6), V(O1[i], ytop[i] + .28), V(O0[i], ytop[i] + .28), shade(CHK, .12))
    out = side * HY.tn(ss)[1]; skirt(M, O1, ytop + .28, out, H_("#96988f"))
    # 난간: 안쪽 갓돌 위 (기둥 1.6 m 마다, 위·가운데 가로대)
    rs = np.r_[np.arange(S_G + v0 + .3, S_G + v1 - .2, 1.6), S_G + v1 - .25]; RP = HY.off(rs, side * (dtop(rs - S_G) + .07)); ry_ = LINE(rs - S_G) + .2
    for p, yy in zip(RP, ry_): M.cyl((p[0], p[1]), .035, .035, yy, yy + 1.05, RAIL, seg=6)
    for h_ in (.5, 1.02):
        for i in range(len(rs) - 1): M.beam(V(RP[i], ry_[i] + h_), V(RP[i + 1], ry_[i + 1] + h_), .045, .045, RAIL)
    for v in lamp_at:                                                                 # 계단 등(바깥 옆벽 위)
        s = S_G + v; p = HY.off(s, do(s) + side * cheek * .5); yy = float(LINE(np.array([v]))[0]) + .28
        MD.cyl((p[0], p[1]), .06, .05, yy, yy + 3.1, H_("#3b4148"), seg=8); MD.box((p[0], yy + 3.1, p[1]), (.32, .38, .32), H_("#f6ecc8")); MD.box((p[0], yy + 3.48, p[1]), (.44, .07, .44), H_("#3b4148"))
        if lamps is not None: lamps.append([round(float(p[0]), 2), round(yy + 3.3, 2), round(float(p[1]), 2)])

# ── 송학로: 벚꽃길 끝 붉은 길 → 좁은 아스팔트 찻길 → 다리 → 동쪽 내리막 ─────────────────────
def songhak(M, MD):
    RED, KERB, ASP, GUT, WL, GRS = H_("#ba7a63"), H_("#bdb7aa"), H_("#565a61"), H_("#a7a49c"), H_("#e9e7e0"), H_("#6f8a3e")
    ss = np.r_[np.arange(0, SH.L, .5), SH.L]; y = shY(ss); hw = sh_hw(ss); N_ = SH.tn(ss)[1]; A_ = SH.at(ss)
    Pd = lambda d: A_ + N_ * np.expand_dims(np.broadcast_to(np.asarray(d, float), ss.shape), -1)
    C = Pd(0.)
    for side in (-1, 1):
        Ein, E, G, L0, L1 = Pd(side * (hw - .22)), Pd(side * hw), Pd(side * (hw + SH_G)), Pd(side * (hw - .42)), Pd(side * (hw - .3))
        for i in range(len(ss) - 1):
            j = i + 1; ya, yb = y[i], y[j]
            if ss[j] <= S_RED + 1e-6:
                M.quad(V(C[i], ya), V(C[j], yb), V(Ein[j], yb), V(Ein[i], ya), RED)
                M.quad(V(Ein[i], ya + .03), V(Ein[j], yb + .03), V(E[j], yb + .03), V(E[i], ya + .03), KERB)
                M.quad(V(Ein[i], ya), V(Ein[j], yb), V(Ein[j], yb + .03), V(Ein[i], ya + .03), shade(KERB, .15))
                M.quad(V(E[i], ya + .03), V(E[j], yb + .03), V(G[j], yb), V(G[i], ya), GRS)
            else:
                M.quad(V(C[i], ya), V(C[j], yb), V(E[j], yb), V(E[i], ya), ASP)
                M.quad(V(E[i], ya), V(E[j], yb), V(G[j], yb + .02), V(G[i], ya + .02), GUT)
                if not (SB0 - 1 < ss[i] < SB1 + 1): MD.quad(V(L0[i], ya + .02), V(L0[j], yb + .02), V(L1[j], yb + .02), V(L1[i], ya + .02), WL)
        skirt(M, G, y + .02, side * N_, H_("#8e8a82"))
        k = G[:, 0] < 561.5
        for i in np.flatnonzero(k[:-1] & k[1:]): M.quad(V(G[i], y[i] - .45), V(G[i + 1], y[i + 1] - .45), V(G[i + 1], y[i + 1] + .02), V(G[i], y[i] + .02), H_("#7c7466"))
    s0 = S_RED; a, b = SH.off(np.array([s0 - .16, s0 + .16]), np.zeros(2)), None                  # 붉은 길이 끝나는 자리: 화강석 띠
    for k in range(-6, 6):
        d0, d1 = k * .6, (k + 1) * .6; q = [SH.off(s0 + ds, dd) for ds, dd in ((-.16, d0), (.16, d0), (.16, d1), (-.16, d1))]
        MD.quad(*[V(p, float(shY(s0)) + .035) for p in q], KERB)

# ── 문 위 다리(송학로가 지나는 판): 양쪽 보도 · 연석 · 가장자리 막음 ─────────────────────────
def deck(M, MD):
    SW, KERB = H_("#b0aca2"), H_("#b7b2a6"); y0, ys = Y_DECK, Y_DECK + .12
    for sv in (-1, 1):
        a, b = sv * 3.35, sv * HALF_B; k = 0
        for u0 in np.arange(-GU, GU - 1e-6, 1.2):
            u1 = min(u0 + 1.2, GU); col = bright(SW, .95 if k % 2 else 1.03); k += 1
            M.quad(W3(u0, a, ys), W3(u1, a, ys), W3(u1, b, ys), W3(u0, b, ys), col)
        M.quad(W3(-GU, a, y0), W3(GU, a, y0), W3(GU, a, ys), W3(-GU, a, ys), shade(KERB, .1))
        for su in (-1, 1):                                                              # 보도 끝(땅 쪽) 마구리
            M.quad(W3(su * GU, a, ys - .6), W3(su * GU, b, ys - .6), W3(su * GU, b, ys), W3(su * GU, a, ys), H_("#96988f"))
        us = np.linspace(-GU, GU, 33); P2 = np.array([GP(u, b) for u in us]); skirt(M, P2, np.full(len(us), ys), np.tile(sv * AX, (len(us), 1)), H_("#96988f"))
    for su in (-1, 1):                                                                  # 길 끝 쪽(다리 판 양 끝) 아래 막음
        vs = np.linspace(-HALF_B, HALF_B, 9); P2 = np.array([GP(su * GU, v) for v in vs]); skirt(M, P2, np.full(len(vs), ys), np.tile(su * UX, (len(vs), 1)), H_("#96988f"))

# ── 절개지 네 벽 · 덩굴 ────────────────────────────────────────────────────────────
def ivy(MD, s_c, side, width, drop, topfun, seed):
    rng = np.random.default_rng(seed); n = int(width * drop * 16); LV = [H_("#3f5a2a"), H_("#4d6b31"), H_("#5b7a38"), H_("#36502a")]
    for _ in range(n):
        s = s_c + rng.uniform(-.5, .5) * width; f = 1 - (2 * abs(s - s_c) / width) ** 2 * .7
        top = float(topfun(np.array([s]))[0]) - float(roadY(s)) - .12; yp = top - rng.uniform(0, 1) ** .8 * drop * f
        if yp < .15: continue
        o = .05 + rng.uniform(0, .1); z = .13 + rng.uniform(0, .07); col = bright(LV[rng.integers(4)], rng.uniform(.85, 1.15))
        MD.quad(wall_point(s - z, side, yp, o), wall_point(s, side, yp - z, o + .02), wall_point(s + z, side, yp, o), wall_point(s, side, yp + z, o + .03), col)
def walls(M, MD):
    def west_top(s):
        v = np.asarray(s, float) - S_G; p = HY.off(s, -dtop(v)); return np.maximum(rimY(v), HE(p[..., 0], p[..., 1]))
    rim = lambda s: rimY(np.asarray(s, float) - S_G)
    n = rubble_wall(M, MD, S_G + HALF, S_G + 64.5, -1, west_top, 11)
    n += rubble_wall(M, MD, S_G + HALF, S_G + 64.5, 1, rim, 12)
    n += rubble_wall(M, MD, S_G - 34.5, S_G - HALF, -1, rim, 13)
    n += rubble_wall(M, MD, S_G - 34.5, S_G - HALF, 1, rim, 14); print("축대 돌", n)
    rng = np.random.default_rng(31)
    for side, s0, s1, tf, step, pr, dmax in ((-1, 6, 52, west_top, 3.2, .9, 6.0), (1, 8, 46, rim, 5.5, .55, 3.5), (-1, -30, -8, rim, 5.5, .6, 3.5), (1, -30, -8, rim, 5.5, .6, 3.5)):
        for s_c in np.arange(S_G + s0, S_G + s1, step):
            if rng.random() < pr: ivy(MD, s_c + rng.uniform(-1.2, 1.2), side, rng.uniform(1.8, 3.8), rng.uniform(1.2, dmax), tf, int(rng.integers(1e6)))
    # 벽 밑 바위(사진: 동쪽 벽 발치의 바위) — 발치 어깨 위
    for v, side, sz in ((6.6, 1, 1.45), (8.6, 1, 1.0), (10.2, 1, .7), (24, -1, .6), (-9, -1, .55)):
        s = S_G + v; p = HY.off(s, side * (float(foot(v)) + sz * .25)); rock(MD, (p[0], ry(v) + .05, p[1]), sz, int(abs(v) * 10 + side + 5))

def rim_fence(M):
    """북쪽 절개지 서쪽 위 가장자리: 쇠 파이프 울타리(사진: 벽 위 난간). 정적 판이라 걷기 칸이 막아요."""
    ss = np.r_[np.arange(S_G + 5.6, S_G + 54., 2.0), S_G + 54.]; vs = ss - S_G; P = HY.off(ss, -(dtop(vs) + .35)); Y = HE(P[:, 0], P[:, 1])
    for p, y in zip(P, Y): M.cyl((p[0], p[1]), .035, .035, y - .1, y + 1.1, RAIL, seg=6)
    for h in (.55, 1.08):
        for i in range(len(ss) - 1): M.beam(V(P[i], Y[i] + h), V(P[i + 1], Y[i + 1] + h), .045, .045, RAIL)

# ── 언덕 집(내동·송학동의 2~3층 벽돌·타일 집) ─────────────────────────────────────
WALLS = [("#9a5a44",), ("#8e5240",), ("#a8684d",), ("#e4ddcf",), ("#d9cdb5",), ("#ece8df",), ("#d7d2c4",), ("#c9b79a",), ("#b7c1c4",)]
DOORS = ["#2f5f4f", "#6a4a35", "#4a5560", "#7a2f2a"]; TANKS = ["#e2b23a", "#c9ccd0", "#3f78a8", "#e2b23a"]
def window(B, x, y, z, w, h, bars, awning, rng, nrm=1):
    """앞면(z 쪽을 봄)에 붙는 창(가벼운 판 몇 장): 알루미늄 틀 · 어두운 유리 · 가운데 창틀 · 창턱 · (방범창) · (차양)."""
    FR, GL, BAR, SL = H_("#c8c6bf"), H_("#3a4f5a"), H_("#4a4f52"), H_("#bab4a8")
    q = lambda x0, x1, y0, y1, zz, c: B.quad((x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x0, y1, zz), c)
    q(x - w / 2 - .08, x + w / 2 + .08, y - .08, y + h + .06, z + .02, FR); q(x - w / 2 + .02, x + w / 2 - .02, y, y + h - .02, z + .045, GL)
    q(x - .025, x + .025, y, y + h - .02, z + .055, FR)
    B.quad((x - w / 2 - .15, y - .1, z + .02), (x + w / 2 + .15, y - .1, z + .02), (x + w / 2 + .15, y - .1, z + .2), (x - w / 2 - .15, y - .1, z + .2), SL)
    q(x - w / 2 - .15, x + w / 2 + .15, y - .17, y - .1, z + .2, shade(SL, .15))
    if bars:
        for k in range(int(w / .14) + 1):
            xx = x - w / 2 + .06 + k * .14
            if xx > x + w / 2 - .03: break
            q(xx - .012, xx + .012, y - .02, y + h + .02, z + .19, BAR)
        for yy in (y + .02, y + h - .03): q(x - w / 2 - .03, x + w / 2 + .03, yy, yy + .03, z + .19, BAR)
    if awning:
        c = H_(["#3d7f6a", "#3f6fa0", "#7aa0b0"][rng.integers(3)])
        B.quad((x - w / 2 - .2, y + h + .3, z + .02), (x + w / 2 + .2, y + h + .3, z + .02), (x + w / 2 + .2, y + h + .02, z + .72), (x - w / 2 - .2, y + h + .02, z + .72), c)
ROOFS = ["#3f6f9a", "#3d7f6a", "#8c3b2b", "#3f6f9a"]
def xf(p, x, y, z, yaw):
    c, s = math.cos(yaw), math.sin(yaw); return (x + p[0] * c + p[2] * s, y + p[1], z - p[0] * s + p[2] * c)
def _gnd(x, z):
    inside = shapely.contains_xy(REG, x, z); return np.where(inside, HE(x, z), FG(x, z) + .02)
def house(M, MD, q, yaw, w, d, floors, seed, y0, ylow, glow, yard=1.7):
    """앞(+z) = 골목. y0 = 1층 바닥 높이, ylow = 발치에서 가장 낮은 땅. 비탈 아래쪽은 벽이 반지하 층으로 이어져요."""
    r = np.random.default_rng(seed); A, Bd = Mesh(), Mesh(); wc = WALLS[r.integers(len(WALLS))][0]; wall = H_(wc); fh = 2.7; Ht = floors * fh
    brick = wc in ("#9a5a44", "#8e5240", "#a8684d"); dd = d - yard; zc = -yard / 2; zf = d / 2 - yard; zb = -d / 2
    yb = min(0., ylow - y0 + .55); trim = shade(wall, .12) if brick else H_("#c9c4b8")
    A.box((0, ylow - y0 - .4, zc), (w + .24, yb - (ylow - y0 - .4) + .14, dd + .24), H_("#96988f"))          # 낮은 돌 기단
    A.box((0, yb, zc), (w, Ht - yb, dd), wall)
    for f in range(1, floors): Bd.box((0, f * fh - .1, zc), (w + .12, .16, dd + .12), trim)
    if yb < -1.2: Bd.box((0, -.1, zc), (w + .12, .16, dd + .12), trim)
    pitched = floors == 2 and r.random() < .38
    if pitched:                                                                                             # 1970~80년대 박공지붕 집
        rc = H_(ROOFS[r.integers(len(ROOFS))]); e = .45; rise = dd * .27
        for s in (-1, 1):
            a, b = (-w / 2 - e, Ht - .12, zc + s * (dd / 2 + e)), (w / 2 + e, Ht - .12, zc + s * (dd / 2 + e))
            A.quad(a, b, (w / 2 + e, Ht + rise, zc), (-w / 2 - e, Ht + rise, zc), bright(rc, 1. if s > 0 else .93))
            A.tri((s * w / 2, Ht, zc - dd / 2), (s * w / 2, Ht, zc + dd / 2), (s * w / 2, Ht + rise - .08, zc), wall)
            Bd.beam((-w / 2 - e, Ht - .14, zc + s * (dd / 2 + e)), (w / 2 + e, Ht - .14, zc + s * (dd / 2 + e)), .1, .1, shade(rc, .25))
        Bd.beam((-w / 2 - e, Ht + rise + .04, zc), (w / 2 + e, Ht + rise + .04, zc), .2, .12, shade(rc, .2))
        Bd.cyl((w * .25, zc + dd * .2), .14, .14, Ht + rise * .4, Ht + rise + .6, H_("#8b5a48"), seg=8)
    else:                                                                                                   # 옥상: 난간벽 · 초록 방수 바닥 · 물탱크
        pt = .2
        for (cx, cz, sx, sz) in ((0, zf - pt / 2, w, pt), (0, zb + pt / 2, w, pt), (-w / 2 + pt / 2, zc, pt, dd), (w / 2 - pt / 2, zc, pt, dd)):
            A.box((cx, Ht, cz), (sx, .85, sz), wall, top=H_("#cfcabd"))
        A.box((0, Ht - .02, zc), (w - .3, .08, dd - .3), H_("#4a8f6e"))
        tk = H_(TANKS[r.integers(len(TANKS))]); tx, tz = r.uniform(-w / 2 + 1.2, w / 2 - 1.2), r.uniform(zb + 1.3, zf - 1.3)
        Bd.box((tx, Ht, tz), (1.3, .35, 1.3), H_("#8a8a86")); Bd.cyl((tx, tz), .58, .58, Ht + .35, Ht + 1.45, tk, seg=14)
        if r.random() < .4:                                                                                 # 옥탑방
            ox = -w / 2 + 1.9 if tx > 0 else w / 2 - 1.9; A.box((ox, Ht, zb + 2.0), (3.2, 2.3, 3.4), tint(wall, .15), top=H_("#3f78a8"))
            Bd.box((ox, Ht, zb + 3.71), (.9, 1.95, .06), H_(DOORS[r.integers(4)]))
        if r.random() < .5:                                                                                 # 빨랫줄
            for k in (-.5, .5): Bd.beam((-w / 2 + .6, Ht + 1.5, zc + k), (w / 2 - .6, Ht + 1.5, zc + k), .015, .015, H_("#d8d8d2"))
    dx = r.uniform(-w / 2 + 1.0, -.6) if r.random() < .5 else r.uniform(.6, w / 2 - 1.0); dc = H_(DOORS[r.integers(4)])
    Bd.box((dx, 0, zf + .03), (1.05, 2.1, .08), dc); Bd.box((dx + .32, 1.0, zf + .08), (.06, .12, .04), H_("#d8d4c8"))
    Bd.quad((dx - .9, 2.55, zf), (dx + .9, 2.55, zf), (dx + .9, 2.35, zf + .85), (dx - .9, 2.35, zf + .85), H_("#7aa0b0"))
    for (px, pz, fy, width, front) in ((0, zf, 0., w, True), (0, zb, math.pi, w, False), (w / 2, zc, math.pi / 2, dd, False), (-w / 2, zc, -math.pi / 2, dd, False)):
        S = Mesh(); nx = max(1, int((width - 1.2) / 2.6)) if front or fy == math.pi else 1
        rows = [(f * fh + .95, f == 0) for f in range(floors)] + ([(yb + 1.0, True)] if yb < -2.3 else [])
        for yy, low in rows:
            for k in range(nx):
                x = -width / 2 + (k + .5) * width / nx
                if front and yy == .95 and abs((x if front else -x) - dx) < 1.45: continue
                ww = (1.25 if r.random() < .7 else 1.7) if front or fy == math.pi else 1.0
                wq = xf(xf((x, yy - .1, .45), px, 0, pz, fy), q[0], y0, q[1], yaw)
                if float(_gnd(np.array([wq[0]]), np.array([wq[2]]))[0]) > wq[1] - .15: continue          # 땅에 묻히는 창은 빼요
                window(S, x, yy, 0, ww, .8 if yy < 0 else 1.15, low and (front or yy < 0), (front or fy == math.pi) and r.random() < .3, r)
                if glow is not None and r.random() < .13: glow.append(xf(xf((x, yy + .55, .3), px, 0, pz, fy), q[0], y0, q[1], yaw))
        place(Bd, S, px, 0, pz, fy)
    gy = 2.45; Bd.beam((-w / 2 + .2, gy, zf + .09), (w / 2 - .4, gy, zf + .09), .05, .05, H_("#e2b23a"))   # 노란 가스관 · 계량기
    Bd.beam((w / 2 - .4, gy, zf + .09), (w / 2 - .4, .9, zf + .09), .05, .05, H_("#e2b23a")); Bd.box((w / 2 - .4, .55, zf + .14), (.32, .38, .18), H_("#c9ccd0"))
    if r.random() < .7:                                                                                    # 에어컨 실외기
        ax = r.uniform(-w / 2 + .8, w / 2 - .8); af = int(r.integers(floors)); zz = zb - .32 if r.random() < .5 else zf + .32
        Bd.box((ax, af * fh + .35, zz), (.82, .6, .32), H_("#e8e8e4")); Bd.cyl((ax, zz + (.17 if zz > 0 else -.17)), .2, .2, af * fh + .45, af * fh + .85, H_("#8f9396"), seg=10)
    if floors >= 2 and r.random() < .45:                                                                   # 2층 앞 발코니
        bx = r.uniform(-w / 2 + 1.6, w / 2 - 1.6); Bd.box((bx, fh - .12, zf + .55), (2.6, .14, 1.1), trim)
        for k in np.linspace(-1.25, 1.25, 12): Bd.quad((bx + k - .012, fh, zf + 1.08), (bx + k + .012, fh, zf + 1.08), (bx + k + .012, fh + .95, zf + 1.08), (bx + k - .012, fh + .95, zf + 1.08), H_("#4a4f52"))
        Bd.beam((bx - 1.3, fh + .97, zf + 1.08), (bx + 1.3, fh + .97, zf + 1.08), .05, .05, H_("#4a4f52"))
    # 담장 · 철 대문 · 마당
    gx = dx; wy0 = ylow - y0 - .3; wcol = tint(wall, .08) if not brick else wall
    for (x0, x1) in ((-w / 2 - .15, gx - .65), (gx + .65, w / 2 + .15)):
        if x1 - x0 > .1: A.box(((x0 + x1) / 2, wy0, d / 2 - .12), (x1 - x0, 1.45 - wy0, .24), wcol, top=H_("#c9c4b8"))
    for s_ in (-1, 1): A.box((s_ * (w / 2 + .03), wy0, zf + yard / 2), (.24, 1.45 - wy0, yard), wcol, top=H_("#c9c4b8"))
    Bd.box((gx, .02, d / 2 - .1), (1.25, 1.55, .06), H_(DOORS[r.integers(4)]))
    A.box((0, wy0, zf + yard / 2), (w + .1, -.15 - wy0, yard), H_("#a8a59d"))
    for k in range(int(r.integers(0, 4))):                                                               # 스티로폼 화분 · 고무 대야
        px = r.uniform(-w / 2 + .4, w / 2 - .4)
        if abs(px - gx) < .8: continue
        Bd.box((px, 1.45, d / 2 - .12), (.5, .3, .32), H_("#eeeeea")); Bd.box((px, 1.75, d / 2 - .12), (.42, .14, .26), H_("#4f7a36"))
    place(M, A, q[0], y0, q[1], yaw); place(MD, Bd, q[0], y0, q[1], yaw)

def place_houses(M, MD, glow):
    rng = np.random.default_rng(1883); placed = []; BAN = EXCL.buffer(.45); shapely.prepare(BAN); REGb = REG.buffer(14)
    def ground(x, z):
        inside = shapely.contains_xy(REG, x, z); return np.where(inside, HE(x, z), FG(x, z) + .02)
    def try_at(line, s, side, w, d, hw):
        p = line.at(s); t, n = line.tn(s); f = -side * n; c = p + side * n * (hw + .55 + d / 2)
        P = np.array([c + t * a * w / 2 + f * b * d / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        poly = Polygon(P)
        if shapely.intersects(BAN, poly) or not REGb.contains(poly) or P[:, 0].min() < 572: return None
        if any(poly.distance(o) < .5 for o in placed): return None
        if Polygon(P).intersects(NO_HOUSE): return None
        G = np.array([c + t * a * w / 2 + f * b * d / 2 for a in np.linspace(-1, 1, 4) for b in np.linspace(-1, 1, 4)]); gy = ground(G[:, 0], G[:, 1])
        fr = np.array([c + t * a * w / 2 + f * d / 2 for a in np.linspace(-1, 1, 4)]); y_front = float(ground(fr[:, 0], fr[:, 1]).mean())
        if gy.max() - gy.min() > 5.5: return None
        yaw = math.atan2(f[0], f[1]); return poly, c, yaw, y_front + .12, float(gy.min())
    n = 0
    for line, ranges, hwf in ((SH, ((24, SB0 - 7, (1,)), (SB1 + 6, SH.L - 4, (-1, 1))), lambda s: float(sh_hw(s)) + SH_G),
                              (HY, ((4, S_G - 37, (-1, 1)), (S_G + 67, HY.L - 3, (-1, 1))), lambda s: float(hw_road(s - S_G)) + .8)):
        for s0, s1, sides in ranges:
            for side in sides:
                s = s0
                while s < s1:
                    w, d = rng.uniform(7.2, 10.2), rng.uniform(8.6, 11.0); got = try_at(line, s + w / 2, side, w, d, hwf(s + w / 2))
                    if got is None: s += 1.3; continue
                    poly, c, yaw, y0, ylow = got; placed.append(poly)
                    fl = 2 if rng.random() < .55 else 3
                    if c[0] < 610: fl = 2
                    house(M, MD, c, yaw, w, d, fl, int(rng.integers(1e6)), y0, ylow, glow); n += 1; s += w + rng.uniform(.6, 1.8)
    # 비탈 뒤쪽 두 번째 줄(아래 골목에서 올려다보이는 지붕들): 송학로 남쪽, 홍예문 동·서쪽
    for _ in range(420):
        x, z = rng.uniform(600, 830), rng.uniform(-30, 175); w, d = rng.uniform(7.5, 10.5), rng.uniform(8.5, 11)
        best = None
        for ln in (SH, HY):
            s_, d_ = ln.project(x, z); s_, d_ = float(s_), float(d_)
            if best is None or abs(d_) < abs(best[1]): best = (ln, d_, s_)
        ln, d_, s_ = best; f = -np.sign(d_) * ln.tn(s_)[1]; yaw = math.atan2(f[0], f[1]) + rng.uniform(-.08, .08)
        co, si = math.cos(yaw), math.sin(yaw); P = np.array([(x + a * w / 2 * co + b * d / 2 * si, z - a * w / 2 * si + b * d / 2 * co) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); poly = Polygon(P)
        if shapely.intersects(BAN, poly) or not REGb.contains(poly) or poly.intersects(NO_HOUSE) or any(poly.distance(o) < .7 for o in placed): continue
        G = np.array([(x + a * w / 2 * co + b * d / 2 * si, z - a * w / 2 * si + b * d / 2 * co) for a in np.linspace(-1, 1, 4) for b in np.linspace(-1, 1, 4)]); gy = ground(G[:, 0], G[:, 1])
        if gy.max() - gy.min() > 5.5: continue
        placed.append(poly); house(M, MD, (x, z), yaw, w, d, 2 if rng.random() < .6 else 3, int(rng.integers(1e6)), float(np.percentile(gy, 65)) + .12, float(gy.min()), glow, yard=1.4); n += 1
    print("언덕 집", n); return placed

S_KW, S_KG0, S_KG1, V_K0, V_K1 = 30.0, 157.0, 217.0, -40.0, 66.5
def keep_zone():
    """둘레 동네와 만나는 울타리: 벚꽃길 끝(붉은 길)과, 문·다리·절개지·돌계단만 남겨요. 그 사이의 송학로와 언덕 집은 동네가 맡아요. 돌려주는 값: [다각형 …]"""
    w = band(SH, 0, S_KW, lambda s: np.full_like(s, -9.0), lambda s: np.full_like(s, 6.3)).intersection(sbox(556, 30, 600, 90))
    g = unary_union([Z_GATE, Z_CUTN, Z_CUTS, band(SH, S_KG0, S_KG1, lambda s: -(sh_hw(s) + SH_G), lambda s: sh_hw(s) + SH_G), band(HY, S_G + 63.0, S_G + V_K1, lambda s: -(hw_road(s - S_G) + .8), lambda s: hw_road(s - S_G) + .8),
                     band(HY, S_G + V_K0, S_G - 34.0, lambda s: -lead_w(s - S_G), lambda s: lead_w(s - S_G)), Point(*GP(-14.2, 7.6)).buffer(2.2), Point(*GP(-15.5, 10.5)).buffer(2.0)]).buffer(3.6).buffer(-1.9).intersection(REG.buffer(-.3).union(EXCL)).buffer(-.8).buffer(.8)
    # 길이 울타리를 지나는 끝은 길과 직각으로 잘라요
    for ln, s, d in ((SH, S_KG0, -1), (SH, S_KG1, 1), (HY, S_G + V_K0, -1), (HY, S_G + V_K1, 1)):
        p, (t, n) = ln.at(s), ln.tn(s); g = g.difference(Polygon([p + n * 9, p - n * 9, p - n * 9 + t * d * 9, p + n * 9 + t * d * 9]))
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area); g = Polygon(g.exterior).simplify(.12); w = max(getattr(w, "geoms", [w]), key=lambda q: q.area)
    return [[[round(float(a), 3), round(float(b), 3)] for a, b in q.exterior.coords[:-1]] for q in (w, g)]
def road_profile():
    """울타리 밖에서 동네가 이어 그리는 송학로의 가운데 높이 [x, z, y]: 언덕 등성이 길이 문 위 다리까지 완만하게 이어지게 (make_town.py paeru 의 edge_more)"""
    out = []
    for a, b in ((S_KW + 2, S_KG0 - 2), (S_KG1 + 2, SH.L)):
        for s in np.arange(a, b, 3.0):
            p, (t, n) = SH.at(s), SH.tn(s)
            for d in (-5.5, 0., 5.5): q = p + n * d; out.append([round(float(q[0]), 2), round(float(q[1]), 2), round(float(shY(s)) - .06, 3)])
    return out
# ── 길가 살림: 전봇대와 전선 · 가로등 · 볼록 거울 · 흰 조형물 · 안내판 · 쉼 의자 ─────────────────────
def pole(M, MD, x, z, y, toward, lamp, glow):
    CON, DK = H_("#a6a49e"), H_("#3a3d40")
    M.cyl((x, z), .17, .12, y - .3, y + 10.2, CON, seg=10)
    t = unit(toward); n = np.array([-t[1], t[0]]); c = np.array([x, z])
    a, b = c - n * .85, c + n * .85; MD.beam((a[0], y + 9.3, a[1]), (b[0], y + 9.3, b[1]), .11, .11, H_("#8c8a84"))
    ends = []
    for k in (-.75, 0, .75):
        p = c + n * k; MD.cyl((p[0], p[1]), .05, .04, y + 9.36, y + 9.55, H_("#e8e6de"), seg=6); ends.append((p[0], y + 9.55, p[1]))
    if (int(x * 7 + z * 3) % 3) == 0: MD.cyl((x + n[0] * .32, z + n[1] * .32), .26, .26, y + 7.2, y + 8.25, H_("#8f9396"), seg=10)     # 변압기
    if lamp:
        h = c + t * 1.55; MD.beam((x, y + 6.6, z), (h[0], y + 6.95, h[1]), .06, .06, H_("#9da1a4"))
        MD.box((h[0], y + 6.78, h[1]), (.32, .16, .62), H_("#9da1a4"), yaw=math.atan2(t[0], t[1])); MD.box((h[0], y + 6.74, h[1]), (.24, .04, .5), H_("#fff4d8"), yaw=math.atan2(t[0], t[1]))
        if glow is not None: glow.append([round(float(h[0]), 2), round(y + 6.6, 2), round(float(h[1]), 2)])
    return ends
def wires(MD, A, B_, sag=.45):
    for a, b in zip(A, B_):
        a, b = np.asarray(a, float), np.asarray(b, float); pts = [a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 7)]
        for p, q in zip(pts, pts[1:]): MD.beam(tuple(p), tuple(q), .022, .022, H_("#2a2c2e"))
def poles_along(M, MD, line, s0, s1, side, off, glow, step=30., lamps_every=1):
    prev = None; k = 0
    for s in np.arange(s0, s1, step):
        t, n = line.tn(s); p = line.at(s) + n * side * off(s)
        if shapely.contains_xy(EXCL, p[0], p[1]): prev = None; continue
        y = float(HE(p[0], p[1])) if shapely.contains_xy(REG, p[0], p[1]) else float(FG(p[0], p[1]))
        e = pole(M, MD, p[0], p[1], y, -side * n, k % lamps_every == 0, glow); k += 1
        if prev is not None: wires(MD, prev, e)
        prev = e
def mirror_pole(MD, x, z, y, face_yaws):
    MD.cyl((x, z), .055, .05, y, y + 3.9, H_("#9a9c9a"), seg=8); MD.box((x, y + 3.9, z), (.22, .26, .36), H_("#eeeeea"), yaw=face_yaws[0]); MD.box((x, y + 3.75, z), (.08, .15, .08), H_("#9a9c9a"))
    for k, fy in enumerate(face_yaws):
        h = y + 3.0 - k * .9; d = np.array([math.sin(fy), math.cos(fy)]); c = np.array([x, z]) + d * .32
        MD.beam((x, h, z), (c[0], h, c[1]), .04, .04, H_("#9a9a96"))
        R = Mesh(); R.cyl((0, 0), .44, .44, -.03, .03, H_("#e8742a"), seg=18); R.cyl((0, 0), .39, .39, .03, .05, H_("#b9cfe0"), seg=18)
        place(MD, R, c[0], h, c[1], fy, math.pi / 2, 0.)
def sculpture(MD, x, z, y):
    """하얀 조형물(사진 20160909): 둥근 몸 두 개가 기대선 모양 — 어림."""
    from figures import lathe, ellipsoid
    W = H_("#efece4"); rock(MD, (x, y - .1, z), .85, 77, .55)
    lathe(MD, x - .12, z, [(0.0, y + .35), (.32, y + .5), (.36, y + 1.1), (.22, y + 1.6), (.0, y + 1.8)], W, seg=12)
    ellipsoid(MD, (x + .22, y + 1.15, z + .05), (.2, .45, .2), 0., W)
def sign_board(MD, SIGNS, p, facing, y, lines):
    t = unit(facing); n = np.array([t[1], -t[0]]); yaw = math.atan2(t[0], t[1])
    for k in (-1, 1): q = p + n * k * .85; MD.cyl((q[0], q[1]), .05, .05, y, y + 2.15, H_("#3d3a35"), seg=8)
    MD.box((p[0], y + .95, p[1]), (2.0, 1.3, .1), H_("#5a3f2c"), yaw=yaw); MD.box((p[0] + t[0] * .052, y + 1.0, p[1] + t[1] * .052), (1.84, 1.2, .01), H_("#efe7d2"), yaw=yaw)
    MD.box((p[0], y + 2.2, p[1]), (2.3, .1, .32), H_("#4a3324"), yaw=yaw)
    q = p + t * .07
    for k, (txt, hgt, w, bg, fg) in enumerate(lines):
        SIGNS.append(dict(at=[round(float(q[0]), 2), round(y + 1.9 - .02 - sum(l[1] + .06 for l in lines[:k]) - hgt / 2, 2), round(float(q[1]), 2)], yaw=yaw, w=w, h=hgt, t=txt, bg=bg, fg=fg, edge=bg))
def bench_at(M, p, facing, y):
    from walkkit import bench
    t = unit(facing); bench(M, p[0], p[1], math.atan2(t[0], t[1]), y=y)

# ── 나무 · 풀 (FOLIAGE 목록에 자리만) ─────────────────────────────────────────────
def foliage(M, FOLIAGE, FOL_TREE, FOL_BUSH, POSTS, houses):
    rng = np.random.default_rng(1908); nt = 0; HB = unary_union([h.buffer(1.6) for h in houses]) if houses else Polygon()
    BAN = unary_union([EXCL.buffer(1.4), HB]); shapely.prepare(BAN); inner = TER.buffer(-.8); shapely.prepare(inner)
    def tree(kind, x, z, h):
        nonlocal nt
        y = float(HE(x, z)); FOLIAGE["trees"].append([round(float(x), 2), round(y, 2), round(float(z), 2), round(float(h), 2), FOL_TREE.index(kind)])
        n0 = len(M.p); M.cyl((x, z), .055, .05, y - 1.2, y + .78, H_("#38291f"), seg=5, cap=False); POSTS.append((M, n0, len(M.p))); nt += 1
    def bushr(kind, x, z, r, ratio=.85, hue=0):
        FOLIAGE["bushes"].append([round(float(x), 2), round(float(HE(x, z)), 2), round(float(z), 2), round(float(r), 2), round(float(ratio), 2), FOL_BUSH.index(kind), hue])
    # 공원 쪽(송학로 북쪽 비탈) 숲: 상수리·벚·소나무
    for _ in range(900):
        x, z = rng.uniform(562, 735), rng.uniform(-20, 75)
        s, d = SH.project(x, z)
        if d > -5.5 or float(s) > SB0 + 3 or not shapely.contains_xy(inner, x, z) or shapely.contains_xy(BAN, x, z): continue
        if any((t[0] - x) ** 2 + (t[2] - z) ** 2 < 30 for t in FOLIAGE["trees"][-60:]): continue
        k = rng.random(); kind = "zelkova" if k < .38 else "pine" if k < .55 else "cherry" if k < .75 else "maple" if k < .9 else "ginkgo"
        tree(kind, x, z, rng.uniform(7, 12.5))
        if rng.random() < .35: bushr("shrub", x + rng.uniform(-2, 2), z + rng.uniform(-2, 2), rng.uniform(.7, 1.2))
    # 절개지 위 가장자리: 풀포기 · 작은 나무 (사진: 축대 위 풀과 덩굴)
    for side, v0, v1 in ((-1, 6, 62), (-1, -33, -6), (1, -33, -6)):
        for v in np.arange(v0, v1, 1.6):
            s = S_G + v; extra = 2.6 if side < 0 and v > 0 else 2.6
            p = HY.off(s, side * (float(dtop(v)) + extra + rng.uniform(.2, 1.4)))
            if shapely.contains_xy(BAN, p[0], p[1]) or not shapely.contains_xy(TER, p[0], p[1]): continue
            if rng.random() < .55: bushr("grass", p[0], p[1], rng.uniform(.35, .6), .6)
            elif rng.random() < .5: bushr("shrub", p[0], p[1], rng.uniform(.6, 1.0))
            if rng.random() < .16 and side < 0 and v > 12: q = HY.off(s, side * (float(dtop(v)) + 5.5)); tree("zelkova" if rng.random() < .6 else "cherry", q[0], q[1], rng.uniform(6, 10))
    # 송학로 붉은 길 옆 벚나무(공원 벚꽃길이 이어지는 자리)
    for s in np.arange(6, S_RED - 2, 7.5):
        for side in (-1, 1):
            p = SH.off(s, side * (3.45 + SH_G + 1.3))
            if not shapely.contains_xy(BAN, p[0], p[1]) and shapely.contains_xy(TER, p[0], p[1]): tree("cherry", p[0], p[1], 7.5)
    print("나무", nt, "덤불", len(FOLIAGE["bushes"]))

# ── 움직이는 차·사람 ─────────────────────────────────────────────────────────────
def hy_path(sgn, ext=28.):
    """홍예문로를 지나는 찻길(문이 가운데 오게 양쪽 길이를 맞춰요). sgn +1 = 북쪽으로."""
    Lh = max(S_G, HY.L - S_G) + ext; out = []
    for s in np.arange(S_G - Lh, S_G + Lh + 1e-6, 2.0):
        v = s - S_G; o = 1.45 * float(sstep(6.5, 12., abs(v)))
        if s < 0: t, n = HY.tn(0.); p = HY.at(0.) + t * s; y = float(FG(*p)) + .12
        elif s > HY.L: t, n = HY.tn(HY.L); p = HY.at(HY.L) + t * (s - HY.L); y = float(FG(*p)) + .12
        else: t, n = HY.tn(s); p = HY.at(s); y = float(roadY(s))
        q = p + n * sgn * o; out.append([round(float(q[0]), 2), round(y, 2), round(float(q[1]), 2)])
    return (out if sgn > 0 else out[::-1]), Lh
def movers(PARTS, build_fn, rnd):
    from walkkit import car, add_walkers
    zone = [round(float(G0[0] - 12), 1), round(float(G0[1] - 21), 1), round(float(G0[0] + 12), 1), round(float(G0[1] + 21), 1)]
    for j, (sgn, kind, col, ph) in enumerate(((1, "sedan", "#e9ecee", .05), (-1, "suv", "#3d4248", .38), (1, "taxi", "#e8a33a", .71))):
        path, Lh = hy_path(sgn); stop = Lh - 2.8 if sgn > 0 else Lh - 5.8
        nm = f"hy_{kind}"; mesh = build_fn(car, kind, H_(col))
        PARTS.append((f"hydrv{j}", nm, mesh, tuple(path[0]), 0.0, {"kind": "drive", "path": path, "speed": 6.5, "phase": ph, "half": 12.5, "lane": 77, "stop": stop, "zone": zone}))
    W = []
    for s0, L, side in ((8, 18, 1), (40, 22, -1), (78, 20, 1), (118, 16, -1)):            # 송학로
        a = SH.off(s0, side * (float(sh_hw(s0)) - .7)); b = SH.off(s0 + L, side * (float(sh_hw(s0 + L)) - .7)); dv = b - a
        W.append((float(a[0]), float(a[1]), math.atan2(-dv[1], dv[0]), float(np.hypot(*dv)), float(shY(s0))))
    for v0, sv in ((-8., -1), (8., 1)):                                                     # 다리 보도
        a = GP(v0, sv * 4.25); b = GP(-v0, sv * 4.25); dv = b - a; W.append((float(a[0]), float(a[1]), math.atan2(-dv[1], dv[0]), float(np.hypot(*dv)), Y_DECK + .12))
    for v0, L, side in ((16, 18, -1), (30, 16, 1)):                                          # 북쪽 절개지 길가
        s0 = S_G + v0; a = HY.off(s0, side * (float(hw_road(v0)) + .55)); b = HY.off(s0 + L, side * (float(hw_road(v0 + L)) + .55)); dv = b - a
        W.append((float(a[0]), float(a[1]), math.atan2(-dv[1], dv[0]), float(np.hypot(*dv)), float(roadY(s0)) + .12))
    for k, (x, z, yaw, L, y) in enumerate(W): add_walkers(PARTS, [(x, z, yaw, L)], rnd, y=y + .04, prefix=f"hyw{k}_", ground=True)

# ── 한데 모으기 ────────────────────────────────────────────────────────────────
NO_HOUSE = None
def make(m, MD, G=None):
    """m = 걷는 판(정적), MD = 가까이에서만 보이는 꾸밈. G = 차이나타운 장면의 globals() (없으면 미리 보기)."""
    global NO_HOUSE
    setup(); zones(); region()
    woods = band(SH, 0, SB0 - 4, lambda s: np.full_like(s, -90.), lambda s: -(sh_hw(s) + SH_G))
    ends = [GP(su * 7.8, sv * 6.0) for su in (-1, 1) for sv in (-1, 1)] + [HY.off(S_G - 36.0, sd * 6.0) for sd in (-1, 1)] + [HY.off(S_G + 66.0, 6.5)]
    NO_HOUSE = unary_union([woods, Point(*G0).buffer(10.5)] + [Point(*q).buffer(4.5) for q in ends])
    terrain(m); road_floor(m, MD); songhak(m, MD); deck(m, MD)
    ys = [face(m, MD, sv) for sv in (-1, 1)]; plamps = passage(m, MD); walls(m, MD); rim_fence(m)
    lamps = []
    for side in (-1, 1): steps_on_rim(m, MD, side, ST_TR, ST_LINE, 1.8, lamps=lamps, lamp_at=(-28., -17., -9.))
    steps_on_rim(m, MD, 1, NP_TR, NP_LINE, 2.1, lamps=lamps, lamp_at=(12., 28., 44., 60.))
    glow_win = []; houses = place_houses(m, MD, glow_win) if G is None else []        # 언덕 집은 둘레 동네(make_town.py paeru)가 실제 길을 따라 지어요: 여기서 또 지으면 두 벌로 겹쳐요
    poles_along(m, MD, SH, 14, SB0 - 6, 1, lambda s: float(sh_hw(s)) + SH_G + .45, lamps, step=29.)
    poles_along(m, MD, SH, SB1 + 7, SH.L - 2, -1, lambda s: float(sh_hw(s)) + SH_G + .45, lamps, step=26.)
    poles_along(m, MD, HY, 3, S_G - 37, 1, lambda s: float(hw_road(s - S_G)) + 1.05, lamps, step=24.)
    poles_along(m, MD, HY, S_G + 67, HY.L, -1, lambda s: float(hw_road(s - S_G)) + 1.05, lamps, step=24.)
    p = HY.off(S_G + 13.5, -4.55); mirror_pole(MD, p[0], p[1], ry(13.5) + .12, [math.atan2(AX[0], AX[1]) + .3, math.atan2(UX[0], UX[1]) + .5])
    p = HY.off(S_G + 8.4, -5.35); sculpture(MD, p[0], p[1], ry(8.4) + .12)
    signs = G["SIGNS"] if G else []
    sp = GP(-14.2, 7.6); sign_board(MD, signs, sp, -AX, float(HE(*sp)), [("홍예문 虹霓門", .34, 1.7, "#efe7d2", "#3a2a1c"), ("인천광역시 유형문화유산", .2, 1.7, "#efe7d2", "#4a3a2a"), ("1906년 공사 시작 · 1908년 완성", .2, 1.7, "#efe7d2", "#4a3a2a")])
    bp = GP(-15.5, 10.5); bench_at(m, bp, AX, float(HE(*bp)))
    gate_spots = [{"at": [float(c) for c in W3(0, -24, ry(-24) + .6)], "to": [float(c) for c in W3(0, -5, Y_G + 7.5)], "color": "#ffe2b0", "power": .55, "angle": .5},
                  {"at": [float(c) for c in W3(0, 26, ry(26) + .6)], "to": [float(c) for c in W3(0, 5, Y_G + 7.5)], "color": "#ffe2b0", "power": .55, "angle": .5}]
    spots = {"hy-start": W3(-3.9, 36, ry(36) + .14), "hy-gate": W3(0, 0, Y_G + 4.5), "hy-north": W3(-3.7, 13, ry(13) + .14), "hy-vault": W3(0, 0, Y_G + .02),
             "hy-top": W3(0, -4.25, Y_DECK + .14), "hy-stairs": V(HY.off(S_G - 20, float(dtop(-20.)) + .22 + .9), next(y for a, b, y in ST_TR if a <= -20 < b) + .02), "hy-songhak": V(SH.at(70.), float(shY(70.)) + .02),
             "hy-sign": V(GP(-14.2, 5.5), float(HE(*GP(-14.2, 5.5))) + .02), "hy-cut": W3(-4.2, 24, ry(24) + .14)}
    info = {"lamps": lamps + plamps, "windows": glow_win, "spots": spots, "gate": {"at": [float(G0[0]), float(G0[1])], "spots": gate_spots}, "houses": houses}
    info["drop"] = [[round(float(x), 1), round(float(z), 1)] for x, z in REG.buffer(10).simplify(3).exterior.coords[:-1]]
    info["keep"] = keep_zone()
    if G is not None:
        foliage(m, G["FOLIAGE"], G["FOL_TREE"], G["FOL_BUSH"], G["POSTS"], houses)
        from walkkit import Rand
        movers(G["PARTS"], G["build"], Rand(1908))
        for k, v in spots.items(): G["SPOT"][k] = tuple(float(c) for c in v)
        G["GLOW"]["lamp"] += [[round(float(c), 2) for c in q] for q in lamps + plamps]
        G["GLOW"].setdefault("ball", []).extend([[round(float(c), 2) for c in q] for q in glow_win])
    return info

if __name__ == "__main__":
    import sys, time
    t0 = time.time(); m, MD = Mesh(), Mesh(); info = make(m, MD)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("TEMP", "."), "hongye_preview.glb")
    m.save(out, "hongye"); MD.save(out.replace(".glb", "-detail.glb"), "hongye-detail")
    print("spots", {k: [round(float(c), 2) for c in v] for k, v in info["spots"].items()}); print(f"{time.time() - t0:.1f}s")
