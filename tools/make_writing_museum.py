"""국립세계문자박물관('페이지스')을 코드로 만들어 GLB 로 저장합니다. (AI 생성 아님)

흰 두루마리처럼 굽이치는 벽, 그 안의 평평한 지붕, 원통 건물, 잔디 지붕과 분홍빛 마당을
위에서 내려다본 배치대로 놓았습니다. 아래 좌표는 항공 사진을 보며 눈으로 옮겨 적은 것이고
(사진 자체는 모델에 들어가지 않습니다), 바닥 그림과 색은 모두 코드로 그립니다.

좌표: 배치도 픽셀(px 오른쪽, py 아래) → 미터. 게임에서는 회전·크기 조절 없이 그대로 놓습니다.

사용: python3 tools/make_writing_museum.py assets/writing-museum/writing-museum.glb
"""
import sys, json, struct, io, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

out_path = sys.argv[1] if len(sys.argv) > 1 else 'writing-museum.glb'

# ---- 배치도 픽셀 → 지도 미터 ----
# 좌표는 위에서 내려다본 항공 사진(가로 1226 px)을 보며 옮겨 적은 것입니다.
S = 0.199                                  # 1 px = 약 0.2 m
# 건물은 북동쪽 큰길(센트럴로)과 나란합니다. 방향과 위치는 OpenStreetMap 건물 외곽선의
# 남서쪽 변·북서쪽 변에 맞췄습니다(랜드마크 중심 기준 미터).
U = np.array([0.760, -0.650])              # 길과 나란한 방향(남동쪽), (동, 북)
V = np.array([0.650, 0.760])               # 길 쪽(북동쪽)
def world(px, py, h=0.0):
    # 항공 사진이 비스듬히 찍혀(아래쪽일수록 왼쪽으로 밀림) 남동쪽 끝이 실제보다 30~50 m 밖(길 건너)으로 나가 있었어요.
    # OpenStreetMap 건물 외곽선(남동쪽 변이 큰길을 따라 비스듬함)에 맞게, 북서쪽 끝(px 1132)은 그대로 두고 아래로 갈수록 오른쪽으로 밀어요.
    px = px + (1132.0 - px) / 870.0 * 0.533 * max(py - 90.0, 0.0)
    a = -96.0 + (1132.0 - px) * S          # 북서쪽 변 = 배치도 오른쪽 끝(px 1132)
    b = -59.5 + (py - 68.0) * S            # 남서쪽 변 = 배치도 위쪽 끝(py 68). 큰길에 닿지 않게 3 m 안쪽
    e, n = a * U + b * V
    return np.array([e, h, -n])            # glTF: x 동, y 위, z 남

X0, Y0, X1, Y1 = 262, 34, 1150, 612        # 바닥판 범위(px)
GROUND = 0.35

# ---- 메시 모으기: 재질별 ----
class Mesh:
    def __init__(self): self.p, self.n, self.t, self.i = [], [], [], []
    def quad4(self, a, b, c, d, na, nb, nc, nd):
        """꼭짓점마다 법선이 다른 사각형: 굽은 벽이 각지지 않고 매끈하게 보여요."""
        g = np.cross(b - a, c - a); avg = na + nb + nc + nd
        if np.dot(g, avg) < 0: a, b, c, d, na, nb, nc, nd = a, d, c, b, na, nd, nc, nb
        k = len(self.p)
        self.p += [a, b, c, d]; self.n += [na / np.linalg.norm(na), nb / np.linalg.norm(nb), nc / np.linalg.norm(nc), nd / np.linalg.norm(nd)]
        self.t += [(0, 0)] * 4
        self.i += [k, k + 1, k + 2, k, k + 2, k + 3]
    def quad(self, a, b, c, d, normal, uvs=None):
        g = np.cross(b - a, c - a)
        if np.dot(g, normal) < 0:
            a, b, c, d = a, d, c, b
            if uvs: uvs = [uvs[0], uvs[3], uvs[2], uvs[1]]
        k = len(self.p)
        self.p += [a, b, c, d]; self.n += [normal] * 4
        self.t += uvs if uvs else [(0, 0)] * 4
        self.i += [k, k + 1, k + 2, k, k + 2, k + 3]
    def tri(self, a, b, c, normal, uvs=None, normals=None):
        g = np.cross(b - a, c - a)
        if np.dot(g, normal) < 0:
            b, c = c, b
            if uvs: uvs = [uvs[0], uvs[2], uvs[1]]
            if normals: normals = [normals[0], normals[2], normals[1]]
        k = len(self.p)
        self.p += [a, b, c]; self.n += normals if normals else [normal] * 3
        self.t += uvs if uvs else [(0, 0)] * 3
        self.i += [k, k + 1, k + 2]

wall, roof, ground, slate, glass, grass, rail = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
UP = np.array([0, 1.0, 0])

def spline(points, closed=False, step=3.0):
    """Catmull-Rom 곡선을 약 step px 간격으로 고르게 찍습니다."""
    pts = [np.array(p, float) for p in points]
    n = len(pts); out = []
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1 = pts[i % n]; p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[-1]
        m = max(2, int(np.linalg.norm(p2 - p1) / step))
        for k in range(m):
            t = k / m
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed: out.append(pts[-1])
    return np.array(out)

def arc(cx, cy, rx, ry, a0=0, a1=360, rot=0, step=4.0):
    n = max(8, int(abs(a1 - a0) / 360 * 2 * math.pi * max(rx, ry) / step))
    ang = np.radians(np.linspace(a0, a1, n + 1)); r = math.radians(rot)
    x = rx * np.cos(ang); y = ry * np.sin(ang)
    return np.stack([cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)], 1)

RIBBONS = []                                   # 바닥 그림에 벽 밑 자갈 띠를 그리려고 모아 둬요
def ribbon(curve, height, closed=False, thick=0.95, taper_start=0, taper_end=0, low=0.0, base=None):
    """굽은 벽. height: 숫자 또는 곡선 길이에 맞춘 높이 배열. taper_*: 끝에서 땅으로 낮아지는 길이(m).
    base: 흰 띠의 아래 끝 높이(숫자·배열). 주면 띠가 그 높이에 떠 있고(밑은 유리 건물), 밑면(처마)을 덮어요."""
    c = np.array(curve, float)
    if closed and np.allclose(c[0], c[-1]): c = c[:-1]
    n = len(c); RIBBONS.append((c.copy(), closed))
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1) * S
    dist = np.concatenate([[0], np.cumsum(seg)]); total = dist[-1]
    h = np.full(n, float(height)) if np.isscalar(height) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(height)), height)
    def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
    if taper_start: h = low + (h - low) * ease(dist / taper_start)
    if taper_end: h = low + (h - low) * ease((total - dist) / taper_end)
    h = np.maximum(h, 0.05)
    if base is None: bs = np.full(n, GROUND)
    else: bs = np.full(n, float(base)) if np.isscalar(base) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(base)), base)
    bs = np.minimum(bs, h - 0.6)
    # 곡선의 왼쪽·오른쪽으로 벽 두께만큼 벌립니다.
    nxt = np.roll(c, -1, 0) if closed else np.vstack([c[1:], c[-1] + (c[-1] - c[-2])])
    prv = np.roll(c, 1, 0) if closed else np.vstack([c[0] - (c[1] - c[0]), c[:-1]])
    tan = nxt - prv; tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    half = thick / 2 / S
    L = c + nor * half; R = c - nor * half
    count = n if closed else n - 1
    for i in range(count):
        j = (i + 1) % n
        for side, sgn in ((L, 1.0), (R, -1.0)):
            a, b = world(*side[i], bs[i]), world(*side[j], bs[j])
            a2, b2 = world(*side[i], h[i]), world(*side[j], h[j])
            oi = world(*(c[i] + nor[i] * sgn * 10), 0) - world(*c[i], 0); oj = world(*(c[j] + nor[j] * sgn * 10), 0) - world(*c[j], 0)
            wall.quad4(a, b, b2, a2, oi, oj, oj, oi)
        wall.quad(world(*L[i], h[i]), world(*L[j], h[j]), world(*R[j], h[j]), world(*R[i], h[i]), UP)
        if bs[i] > GROUND + 0.05 or bs[j] > GROUND + 0.05:                                  # 떠 있는 띠의 밑면
            wall.quad(world(*L[i], bs[i]), world(*L[j], bs[j]), world(*R[j], bs[j]), world(*R[i], bs[i]), -UP)
    if not closed:
        for i, d in ((0, -1.0), (n - 1, 1.0)):
            out = world(*(c[i] + tan[i] * d * 10), 0) - world(*c[i], 0)
            wall.quad(world(*L[i], bs[i]), world(*R[i], bs[i]), world(*R[i], h[i]), world(*L[i], h[i]), out / np.linalg.norm(out))
    return c, h

def cap(curve, height, mesh=None, peak=None):
    """닫힌 곡선 안쪽을 덮는 지붕. peak 를 주면 가운데가 솟은 원뿔 지붕."""
    mesh = mesh or roof
    c = np.array(curve, float)
    if np.allclose(c[0], c[-1]): c = c[:-1]
    center = c.mean(0); top = world(*center, peak if peak else height)
    for i in range(len(c)):
        a, b = world(*c[i], height), world(*c[(i + 1) % len(c)], height)
        nrm = np.cross(b - top, a - top); nrm = nrm / np.linalg.norm(nrm)
        if nrm[1] < 0: nrm = -nrm
        mesh.tri(top, a, b, nrm)

def glazing(curve, frac=0.55, seed=0.0, h0=0.5, h1=3.3, thick=0.95):
    """닫힌 방의 바깥 벽 아래쪽에 띠처럼 두른 통유리(사진: 흰 두루마리 아래로 어두운 유리면이 보여요) + 가는 흰 창틀."""
    c = np.array(curve, float)
    if np.allclose(c[0], c[-1]): c = c[:-1]
    n = len(c); cen = c.mean(0)
    tan = np.roll(c, -1, 0) - np.roll(c, 1, 0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    flip = np.sum(nor * (c - cen), 1) < 0; nor[flip] *= -1                      # 바깥쪽
    off = c + nor * ((thick / 2 + 0.06) / S)
    seg = np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1) * S; dist = np.cumsum(seg)
    on = np.sin(dist / 9.0 + seed) > 1 - 2 * frac
    last = -99.0
    for i in range(n):
        j = (i + 1) % n
        if not (on[i] and on[j]): continue
        a, b = world(*off[i], GROUND + h0), world(*off[j], GROUND + h0)
        a2, b2 = world(*off[i], GROUND + h1), world(*off[j], GROUND + h1)
        o = world(*(c[i] + nor[i] * 10), 0) - world(*c[i], 0)
        glass.quad(a, b, b2, a2, o / np.linalg.norm(o))
        if dist[i] - last > 2.6:                                                 # 창틀
            last = dist[i]; t = np.array([tan[i][0], 0, 0]); w = world(*(off[i] + nor[i] * 0.04 / S), 0) - world(*off[i], 0)
            p0 = world(*(off[i] + nor[i] * 0.05 / S), GROUND + h0); p1 = world(*(off[i] + nor[i] * 0.05 / S), GROUND + h1)
            e = (world(*(off[i] + tan[i] * 0.09 / S), 0) - world(*off[i], 0))
            wall.quad(p0 - e, p0 + e, p1 + e, p1 - e, o / np.linalg.norm(o))

def _frame(c, closed=True):
    tan = (np.roll(c, -1, 0) - np.roll(c, 1, 0)) if closed else np.gradient(c, axis=0)
    tan = tan / np.linalg.norm(tan, axis=1, keepdims=True)
    return tan, np.stack([-tan[:, 1], tan[:, 0]], 1)

def drum(curve, top, base=3.6, solid=0.3, seed=0.0, roofmesh=None, roof_drop=0.7, thick=0.95, inset=1.1):
    """사진 속 둥근 건물: 땅에서 3~4 m 까지는 안으로 들어간 통유리(로비·카페), 그 위로 흰 두루마리 띠가 떠서 감싸요.
    solid: 유리 없이 흰 벽이 땅까지 내려오는 비율. top: 띠 윗변 높이(숫자 또는 둘레를 따라 바뀌는 배열)."""
    c = np.array(curve, float)
    if np.allclose(c[0], c[-1]): c = c[:-1]
    n = len(c); cen = c.mean(0)
    seg = np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1) * S; dist = np.cumsum(seg)
    wave = np.sin(dist / 11.0 + seed) + 0.5 * np.sin(dist / 4.3 + seed * 2.1)
    glass_on = wave < (1.5 - 3.0 * solid)
    bs = np.where(glass_on, GROUND + base, GROUND)
    bs = np.minimum(bs, np.convolve(np.concatenate([bs[-2:], bs, bs[:2]]), np.ones(5) / 5, 'valid') + 0.0)   # 유리·벽 바뀌는 곳은 비스듬히
    ribbon(np.vstack([c, c[:1]]), top, closed=True, thick=thick, base=bs)
    tan, nor = _frame(c)
    flip = np.sum(nor * (c - cen), 1) > 0; nor[flip] *= -1                         # 안쪽
    off = c + nor * ((thick / 2 + inset) / S)
    o_last = -99
    for i in range(n):
        j = (i + 1) % n
        if not (glass_on[i] or glass_on[j]): continue
        a, b = world(*off[i], GROUND), world(*off[j], GROUND)
        a2, b2 = world(*off[i], GROUND + base), world(*off[j], GROUND + base)
        o = world(*c[i], 0) - world(*(c[i] + nor[i] * 10), 0); o /= np.linalg.norm(o)
        glass.quad(a, b, b2, a2, o)
        # 유리 위 처마 밑(띠 안쪽 ~ 유리) 천장
        p = c + nor * ((thick / 2) / S)
        wall.quad(world(*p[i], GROUND + base), world(*p[j], GROUND + base), b2, a2, -UP)
        if dist[i] - o_last > 1.8:                                                  # 창틀
            o_last = dist[i]; e = world(*(off[i] + tan[i] * 0.06 / S), 0) - world(*off[i], 0); q = world(*(off[i] - nor[i] * 0.05 / S), 0) - world(*off[i], 0)
            p0 = world(*off[i], GROUND) + q; p1 = world(*off[i], GROUND + base) + q
            rail.quad(p0 - e, p0 + e, p1 + e, p1 - e, o)
    t0 = top if np.isscalar(top) else float(np.min(top))
    cap(np.vstack([c, c[:1]]), t0 - roof_drop, mesh=roofmesh)
    return c

def berm(curve, hprof, side=1.0, width=4.0, railing=True):
    """벽 한쪽으로 잔디 비탈이 벽 윗변까지 올라붙어요(사진: 잔디 언덕 위로 검은 난간). hprof: 길이를 따라 비탈 높이."""
    c = np.array(curve, float); n = len(c)
    tan, nor = _frame(c, closed=False); nor = nor * side
    hh = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(hprof)), hprof)
    inner = c + nor * (0.55 / S); outer = c + nor * ((0.55 + width) / S)
    for i in range(n - 1):
        j = i + 1
        a, b = world(*inner[i], GROUND + hh[i]), world(*inner[j], GROUND + hh[j])
        a2, b2 = world(*outer[i], GROUND), world(*outer[j], GROUND)
        grass.quad(a, b, b2, a2, UP)
    if railing:                                                                      # 벽 윗변 바로 안쪽에 세로살 난간
        rp = c + nor * (0.65 / S); last = -99; dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1) * S)])
        for i in range(n - 1):
            y0, y1 = GROUND + hh[i], GROUND + hh[i] + 1.1
            if hh[i] < 0.4: continue
            ta = world(*rp[i], y1); tb = world(*rp[i + 1], GROUND + hh[i + 1] + 1.1)
            e = np.array([0, 0.035, 0]); rail.quad(ta - e, tb - e, tb + e, ta + e, UP)
            if dist[i] - last > 0.25:
                last = dist[i]; q = world(*(rp[i] + tan[i] * 0.02 / S), 0) - world(*rp[i], 0); p0 = world(*rp[i], y0); p1 = world(*rp[i], y1)
                o = world(*(c[i] - nor[i] * 10), 0) - world(*c[i], 0); o /= np.linalg.norm(o)
                rail.quad(p0 - q, p0 + q, p1 + q, p1 - q, o)

# ================= 건물 =================
H = 8.2   # 사진 속 큰 두루마리 띠 윗변 (낮은 곳 6 m ~ 높은 곳 9.5 m)
# 1) 지붕을 얹은 큰 방들: 아래는 안으로 들어간 통유리 건물, 위로 흰 띠가 떠서 감싸요 (자갈 지붕 둘, 흰 지붕 하나)
blob_a = spline([(548, 202), (580, 186), (650, 180), (720, 185), (749, 206), (737, 246), (700, 268), (640, 278), (590, 270), (553, 240)], closed=True)
drum(blob_a, [8.6, 9.4, 8.8, 7.6, 7.0, 7.4, 8.2, 8.6], base=3.8, solid=0.25, seed=0.4)
blob_b = spline([(746, 214), (786, 185), (838, 183), (863, 212), (858, 256), (828, 285), (790, 300), (751, 286), (736, 250)], closed=True)
drum(blob_b, [9.6, 9.0, 8.2, 7.4, 7.8, 8.8, 9.6], base=3.8, solid=0.35, seed=2.1, roofmesh=wall, roof_drop=0.9)
circle_c = arc(832, 333, 56, 56)
drum(circle_c, [7.6, 8.4, 9.0, 8.4, 7.6, 7.2, 7.6], base=3.6, solid=0.2, seed=4.0)
# 2) 왼쪽 위에서 흘러 들어오는 벽 (땅에서 솟아 큰 방으로 이어집니다) + 그 옆 잔디 비탈과 난간
_w2 = spline([(330, 108), (360, 128), (410, 146), (465, 160), (510, 185), (546, 212)])
ribbon(_w2, [0.3, 1.4, 2.8, 4.6, 6.8, 8.6], taper_start=6)
# (잔디 비탈은 뺐어요 — 무늬 없는 판처럼 툭 튀어 보였어요)
ribbon(spline([(366, 250), (366, 182), (380, 163), (430, 157)]), 2.6, thick=0.7, taper_start=5, taper_end=5)
ribbon(arc(405, 104, 34, 30, -60, 80), 1.6, thick=0.7, taper_start=3, taper_end=3)
# 3) 세 마당을 차례로 감싸는 긴 S 자 벽 (두루마리가 풀리는 모양)
s_wall = spline([(433, 236), (450, 211), (480, 202), (512, 215), (524, 245), (515, 278), (488, 296), (455, 300), (438, 318), (434, 350), (450, 378),
                 (490, 388), (530, 382), (552, 360), (550, 325), (545, 295), (558, 277), (578, 286), (584, 320), (590, 355), (612, 376), (660, 382),
                 (700, 370), (718, 345), (712, 318), (698, 308)])
ribbon(s_wall, [0.6, 2.6, 4.8, 6.2, 5.2, 3.4, 2.4, 2.8, 4.4, 6.4, 7.2, 6.0, 4.2, 2.6, 1.2], taper_start=6, taper_end=6)   # 책장이 넘어가듯 오르내리는 윗변
# 4) 오른쪽의 작은 두루마리들
ribbon(spline([(874, 226), (880, 201), (905, 187), (940, 195), (960, 220), (985, 240), (1015, 235), (1027, 215), (1015, 195), (990, 188), (963, 200)]), [1.0, 3.6, 5.8, 6.6, 5.2, 3.8, 4.6, 5.4, 4.0, 2.2], taper_start=5, taper_end=6)
ribbon(spline([(905, 340), (903, 302), (925, 275), (960, 262), (1000, 270), (1025, 295), (1027, 325), (1010, 352), (975, 375), (940, 381), (915, 367)]), [7.2, 7.8, 7.0, 6.2, 5.6, 5.0, 4.2, 3.2, 2.0], taper_end=8)
ribbon(spline([(798, 168), (802, 141), (825, 126), (870, 135), (930, 148), (990, 152), (1028, 150)]), 2.2, thick=0.7, taper_start=5, taper_end=8)
ribbon(spline([(1108, 118), (1105, 155), (1080, 178), (1040, 184), (1000, 178)]), 3.2, thick=0.7, taper_start=6, taper_end=8)
# 5) 왼쪽 아래: 회색 지붕의 물방울 모양 방 둘과 그 사이를 잇는 벽
room_1 = spline([(275, 372), (290, 352), (320, 348), (348, 368), (360, 410), (358, 450), (340, 478), (310, 482), (285, 460), (275, 420)], closed=True)
drum(room_1, [6.8, 7.4, 6.6, 6.0, 6.4], base=3.4, solid=0.3, seed=1.3, roofmesh=slate)
room_2 = spline([(362, 492), (432, 490), (468, 493), (497, 508), (510, 538), (503, 572), (478, 593), (440, 597), (396, 577), (372, 542)], closed=True)
drum(room_2, [6.2, 6.8, 7.4, 6.8, 6.2], base=3.4, solid=0.3, seed=5.2, roofmesh=slate)
ribbon(spline([(356, 452), (360, 472), (364, 494)]), 7.0)
# 6) 도로 쪽 입구로 내려가는 굽은 벽
_w6 = spline([(1005, 387), (950, 392), (905, 412), (876, 445), (864, 490), (868, 535), (888, 565), (925, 592)])
ribbon(_w6, [0.4, 1.6, 2.6, 3.4, 4.6, 6.0, 7.0, 7.4], taper_start=5)
# (잔디 비탈은 뺐어요 — 무늬 없는 판처럼 툭 튀어 보였어요)
ribbon(spline([(797, 452), (815, 460), (822, 520), (815, 592)]), 2.6, thick=0.7)
# 7) (바깥 낮은 담은 뺐어요 — 실제로는 없고, 공원 길 옆에 툭 튀어나와 보였어요)
# 8) 'MW' 이름판: 낮은 검은 판 위에 하얀 지그재그 글자 (사진: 잔디 앞 박물관 표지)
def sign(px, py, yaw_deg=0.0):
    w, h, t = 3.6, 1.0, 0.35
    cx, cz = px, py; ang = math.radians(yaw_deg)
    def at(u, v, y): return world(cx + (u * math.cos(ang) - v * math.sin(ang)) / S, cz + (u * math.sin(ang) + v * math.cos(ang)) / S, GROUND + y)
    for (u0, u1, v0, v1) in ((-w / 2, w / 2, -t / 2, t / 2),):
        corners = [at(u0, v0, 0), at(u1, v0, 0), at(u1, v1, 0), at(u0, v1, 0)]; top = [at(u0, v0, h), at(u1, v0, h), at(u1, v1, h), at(u0, v1, h)]
        for k in range(4):
            a, b = corners[k], corners[(k + 1) % 4]; a2, b2 = top[k], top[(k + 1) % 4]
            o = (a + b) / 2 - (corners[0] + corners[2]) / 2; o[1] = 0; o /= np.linalg.norm(o)
            rail.quad(a, b, b2, a2, o)
        rail.quad(*top, UP)
    zz = [(-1.5, 0.75), (-1.2, 0.25), (-0.9, 0.75), (-0.6, 0.25), (-0.3, 0.75), (0.0, 0.75), (0.3, 0.25), (0.6, 0.75), (0.9, 0.25), (1.2, 0.75), (1.5, 0.25)]
    for (u0, y0), (u1, y1) in zip(zz[:5], zz[1:6]): _stroke(at, u0, y0, u1, y1, -t / 2 - 0.02)
    for (u0, y0), (u1, y1) in zip(zz[5:-1], zz[6:]): _stroke(at, u0, y0, u1, y1, -t / 2 - 0.02)
def _stroke(at, u0, y0, u1, y1, v):
    a, b = at(u0, v, y0), at(u1, v, y1); d_ = b - a; n_ = np.cross(d_, at(0, v - 1, 0) - at(0, v, 0)); n_ /= np.linalg.norm(n_)
    e = n_ * 0.06; o = at(0, v - 1, 0) - at(0, v, 0); o /= np.linalg.norm(o)
    wall.quad(a - e, b - e, b + e, a + e, o)
sign(1040, 452, 0)

# ================= 바닥판(직접 그린 배치 그림) =================
SS = 3  # 텍스처 배율
TW, TH = (X1 - X0) * SS, (Y1 - Y0) * SS
rng = np.random.default_rng(11)
noise = Image.fromarray((rng.random((TH // 8, TW // 8)) * 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC)
fine = Image.fromarray((rng.random((TH // 2, TW // 2)) * 255).astype(np.uint8)).resize((TW, TH), Image.BILINEAR)
nz = (np.asarray(noise, float) / 255 - 0.5)[..., None]; fz = (np.asarray(fine, float) / 255 - 0.5)[..., None]
lawn = np.array([100, 124, 56.0]) + nz * np.array([36, 30, 18.0]) + fz * np.array([16, 18, 10.0])
img = Image.fromarray(np.clip(lawn, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)
def P(pts): return [((x - X0) * SS, (y - Y0) * SS) for x, y in pts]
def poly(pts, color): d.polygon(P(pts), fill=color)
def disc(cx, cy, rx, ry, color): d.ellipse(P([(cx - rx, cy - ry), (cx + rx, cy + ry)]), fill=color)
def path(pts, width, color, smooth=True):
    w = width * SS
    for x, y in P(spline(pts, step=1.0) if smooth else pts):
        d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)
PINK, PAVE, GRAVEL, LAWN2 = (206, 168, 150), (188, 188, 182), (158, 140, 116), (112, 136, 62)
# 포장된 가장자리와 주차장
poly([(X0, 598), (X1, 598), (X1, Y1), (X0, Y1)], PAVE)
poly([(1136, Y0), (X1, Y0), (X1, Y1), (1136, Y1)], PAVE)
poly([(510, Y0), (X1, Y0), (X1, 64), (510, 64)], PAVE)
# 분홍빛 길과 마당
path([(300, 40), (318, 90), (345, 125), (400, 150), (460, 166), (520, 200), (545, 250), (552, 285)], 34, PINK)
path(s_wall, 44, PINK, smooth=False)
# 벽 밑 자갈 띠 (사진: 흰 벽과 분홍 길 사이에 검회색 자갈이 깔려 있어요)
for cv, cl in RIBBONS:
    pts = list(map(tuple, cv)) + ([tuple(cv[0])] if cl else [])
    d.line(P(pts), fill=(92, 92, 96), width=int(2.6 / S * SS), joint='curve')
poly(spline([(540, 280), (600, 292), (700, 296), (745, 292), (780, 330), (775, 372), (748, 398), (700, 380), (720, 345), (700, 305), (600, 300), (590, 360), (560, 380), (548, 330)], closed=True), PINK)
path([(760, 392), (700, 410), (620, 430), (552, 452)], 30, PINK)
path([(862, 280), (885, 252), (880, 215), (870, 190), (850, 165)], 26, PINK)
disc(962, 322, 62, 58, PINK)
path([(905, 345), (880, 372), (850, 392)], 24, PINK)
# 마당 안쪽 잔디와 놀이 공간
disc(478, 255, 36, 36, LAWN2); disc(497, 338, 40, 36, LAWN2); disc(646, 338, 46, 30, LAWN2); disc(962, 322, 40, 38, LAWN2)
disc(505, 320, 7, 5, (60, 110, 200)); disc(488, 330, 4, 4, (235, 235, 235))
for k, col in enumerate(((220, 80, 70), (240, 200, 60), (70, 140, 210), (240, 240, 240))):
    disc(630 + k * 9, 330 + (k % 2) * 8, 4, 4, col)
# 잔디 위 자갈 마당
for cx, cy, rx, ry in ((710, 124, 46, 34), (652, 145, 22, 24), (402, 96, 30, 26)):
    disc(cx, cy, rx, ry, GRAVEL)
path([(1045, 80), (1085, 92), (1090, 125), (1060, 150), (1000, 162), (940, 168), (895, 150)], 14, (150, 134, 104))
# 꽃밭·덤불
poly([(372, 168), (436, 162), (440, 178), (384, 184), (380, 250), (370, 250)], (96, 112, 58))   # 낮은 떨기나무 화단
path([(368, 445), (420, 446), (500, 444), (545, 440)], 7, (70, 100, 44))
path([(555, 440), (640, 420), (720, 402), (790, 398), (860, 380), (900, 390)], 7, (70, 100, 44))
for k in range(4):
    poly([(1022 + k * 0, 452 + k * 6), (1100, 452 + k * 6), (1100, 455 + k * 6), (1022, 455 + k * 6)], (62, 112, 44))
poly([(1078, 372), (1108, 372), (1108, 470), (1078, 470)], (78, 122, 50))
# 계단과 입구 경사로
poly([(520, 455), (548, 452), (548, 592), (498, 592)], (176, 176, 170))
for y in range(460, 592, 6):
    d.line(P([(503 + (592 - y) * 0.13, y), (547, y)]), fill=(138, 138, 134), width=SS)
poly([(800, 455), (860, 455), (866, 592), (818, 592)], (182, 182, 176))
poly([(812, 540), (866, 540), (866, 592), (818, 592)], (160, 160, 156))
# 지원 시설 마당(어두운 유리 벽면 앞)
poly([(880, 498), (1128, 498), (1128, 594), (930, 594), (892, 560)], (64, 68, 70))
poly([(900, 500), (1060, 500), (1060, 512), (900, 512)], (40, 44, 50))
poly([(866, 72), (912, 72), (912, 122), (866, 122)], (84, 92, 84))
# 잔디에 심은 박물관 로고(지그재그로 이어 쓴 'MW')
def zigzag(pts):
    d.line(P(pts), fill=(46, 84, 36), width=int(3.2 * SS), joint='curve')
    for x, y in P(pts): d.ellipse([x - 1.6 * SS, y - 1.6 * SS, x + 1.6 * SS, y + 1.6 * SS], fill=(46, 84, 36))
zigzag([(612, 528), (618, 514), (624, 526), (630, 514), (636, 528)])          # M
zigzag([(641, 514), (647, 528), (653, 516), (659, 528), (665, 514)])          # W
img = img.filter(ImageFilter.GaussianBlur(0.9))
tex = io.BytesIO(); img.save(tex, 'JPEG', quality=86, optimize=True); tex = tex.getvalue()

corners = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
# 바닥판: 실제 박물관 터(OpenStreetMap 건물 외곽선) 모양대로만 깔아요. 네모 판을 통째로 깔면 바깥 공원 길·잔디 위로
# 판 가장자리(포장 띠·옆면)가 툭 튀어나와 보였어요. 외곽선을 삼각형으로 나누고 잘게 쪼개, 꼭짓점마다 배치도 좌표(무늬)를 거꾸로 찾아 붙여요.
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from cp_osm import earclip
_osm = json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'ref', 'central-park-osm.json'), encoding='utf-8'))
_way = next(e for e in _osm.get('elements', _osm) if e.get('id') == 1035289826)
_kx = 111320 * math.cos(math.radians(37.39443))
OUT = [((q['lon'] - 126.63828) * _kx, -(q['lat'] - 37.39443) * 110950) for q in _way['geometry']]
def to_px(x, z):
    e, n = x, -z
    a = e * U[0] + n * U[1]; b = e * V[0] + n * V[1]
    pxs = 1132.0 - (a + 96.0) / S; py = 68.0 + (b + 59.5) / S
    k = 0.533 * max(py - 90.0, 0.0) / 870.0
    return (pxs - 1132.0 * k) / (1 - k), py
def uv_of(x, z):
    px, py = to_px(x, z)
    return (min(max((px - X0) / (X1 - X0), 0.0), 1.0), min(max((py - Y0) / (Y1 - Y0), 0.0), 1.0))
tris = [[OUT[a], OUT[b], OUT[c]] for a, b, c in earclip(OUT)]
def _split(t, depth=0):
    A, B, C = [np.array(q) for q in t]
    e = [np.linalg.norm(B - A), np.linalg.norm(C - B), np.linalg.norm(A - C)]
    if max(e) < 6.0 or depth > 9: return [t]
    k = int(np.argmax(e)); P_ = [A, B, C]; m = (P_[k] + P_[(k + 1) % 3]) / 2
    return _split([P_[k], m, P_[(k + 2) % 3]], depth + 1) + _split([m, P_[(k + 1) % 3], P_[(k + 2) % 3]], depth + 1)
for t in tris:
    for a_, b_, c_ in _split(t):
        pa, pb, pc = (np.array([q[0], GROUND, q[1]]) for q in (a_, b_, c_))
        ground.tri(pa, pb, pc, UP, uvs=[uv_of(*a_), uv_of(*b_), uv_of(*c_)])
print('plate tris', len(ground.i) // 3)

# ================= GLB 쓰기 =================
chunks, views, acc = [], [], []
def add(data, target=None):
    off = sum(len(c) for c in chunks)
    chunks.append(data + b'\x00' * ((-len(data)) % 4))
    v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: v['target'] = target
    views.append(v); return len(views) - 1
def accessor(arr, ctype, typ, target, minmax=False):
    a = {'bufferView': add(arr.tobytes(), target), 'componentType': ctype, 'count': int(len(arr) if arr.ndim > 1 else arr.size), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    acc.append(a); return len(acc) - 1
prims = []
for k, (mesh, with_uv) in enumerate(((wall, False), (roof, False), (ground, True), (slate, False), (glass, False), (grass, False), (rail, False))):
    if not mesh.p: continue                                                       # 빈 재질(예: 잔디 비탈을 뺀 뒤)은 건너뛰어요
    attrs = {'POSITION': accessor(np.array(mesh.p, np.float32), 5126, 'VEC3', 34962, True),
             'NORMAL': accessor(np.array(mesh.n, np.float32), 5126, 'VEC3', 34962)}
    if with_uv: attrs['TEXCOORD_0'] = accessor(np.array(mesh.t, np.float32), 5126, 'VEC2', 34962)
    prims.append({'mode': 4, 'material': k, 'indices': accessor(np.array(mesh.i, np.uint32), 5125, 'SCALAR', 34963), 'attributes': attrs})
img_view = add(tex)
gltf = {
    'asset': {'version': '2.0', 'generator': 'INCHEON GO make_writing_museum.py'},
    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'writing-museum', 'mesh': 0}],
    'meshes': [{'primitives': prims}],
    'materials': [
        {'name': 'white-wall', 'pbrMetallicRoughness': {'baseColorFactor': [0.95, 0.95, 0.93, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.7}},
        {'name': 'roof', 'pbrMetallicRoughness': {'baseColorFactor': [0.6, 0.55, 0.47, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.95}},
        {'name': 'ground', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 1.0}},
        {'name': 'slate-roof', 'pbrMetallicRoughness': {'baseColorFactor': [0.36, 0.43, 0.5, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.7}},
        {'name': 'glass', 'pbrMetallicRoughness': {'baseColorFactor': [0.13, 0.18, 0.22, 1], 'metallicFactor': 0.4, 'roughnessFactor': 0.12}},
        {'name': 'grass-berm', 'pbrMetallicRoughness': {'baseColorFactor': [0.15, 0.3, 0.07, 1], 'metallicFactor': 0.0, 'roughnessFactor': 1.0}},
        {'name': 'rail', 'pbrMetallicRoughness': {'baseColorFactor': [0.08, 0.09, 0.1, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.5}},
    ],
    'textures': [{'source': 0, 'sampler': 0}],
    'images': [{'bufferView': img_view, 'mimeType': 'image/jpeg', 'name': 'site-plan'}],
    'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}],
    'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': sum(len(c) for c in chunks)}],
}
jb = json.dumps(gltf, separators=(',', ':')).encode(); jb += b' ' * ((-len(jb)) % 4)
bb = b''.join(chunks)
with open(out_path, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(jb) + 8 + len(bb)))
    f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
    f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
cs = np.array([world(x, y) for x, y in corners])
print('bbox lon/lat', (126.63828 + cs[:, 0].min() / 88440).round(5), (37.39443 - cs[:, 2].max() / 110950).round(5), (126.63828 + cs[:, 0].max() / 88440).round(5), (37.39443 - cs[:, 2].min() / 110950).round(5))
print('saved', out_path, round((28 + len(jb) + len(bb)) / 1024), 'KB', 'tris', sum(len(m.i) for m in (wall, roof, ground, slate, glass, grass, rail)) // 3)
