"""국립세계문자박물관('페이지스')을 코드로 만들어 GLB 로 저장합니다. (AI 생성 아님)

흰 두루마리처럼 굽이치는 벽, 소용돌이(달팽이 껍데기) 지붕, 자갈 지붕의 둥근 건물 둘, 글자 그림 광장,
원형 극장, 검은 원형 연못, 분홍빛 길과 잔디를 실제 배치대로 놓았습니다.

배치는 두 사진을 겹쳐 맞춰 옮겨 적었어요(사진 자체는 모델에 들어가지 않습니다).
- heypop 항공 사진(20.jpg): 흰 벽 가운데 선·바닥 무늬를 픽셀로 찍음
- Esri 위성 사진: 같은 곳 11군데를 맞춰 사진 → 지도 미터 변환(사영 변환)을 구하고, 항공 사진 밖(동쪽 S 벽, 남쪽 정원)은 직접 찍음
점 목록은 tools/wm_plan.py 에 있어요.

좌표: 랜드마크 중심 기준 미터(x 동쪽, z 남쪽). 게임에서는 회전·크기 조절 없이 그대로 놓습니다.

사용: python3 tools/make_writing_museum.py assets/writing-museum/writing-museum.glb
"""
import sys, json, struct, io, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cp_osm import earclip
from wm_plan import img2w, WALLS, H as HPLAN
from matplotlib.path import Path as MPath
import matplotlib.tri as mtri

out_path = sys.argv[1] if len(sys.argv) > 1 else 'writing-museum.glb'
GROUND = 0.35                                   # 바닥판 높이(게임에서 sink 로 땅에 맞춰요)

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
        self.p += [a, b, c, d]; self.n += [normal / np.linalg.norm(normal)] * 4
        self.t += uvs if uvs else [(0, 0)] * 4
        self.i += [k, k + 1, k + 2, k, k + 2, k + 3]
    def tri(self, a, b, c, normal, uvs=None):
        g = np.cross(b - a, c - a)
        if np.dot(g, normal) < 0:
            b, c = c, b
            if uvs: uvs = [uvs[0], uvs[2], uvs[1]]
        k = len(self.p)
        self.p += [a, b, c]; self.n += [normal / np.linalg.norm(normal)] * 3
        self.t += uvs if uvs else [(0, 0)] * 3
        self.i += [k, k + 1, k + 2]

wall, roof, ground, slate, glass, grass, rail, water, stone, paver = (Mesh() for _ in range(10))
UP = np.array([0, 1.0, 0])
def P3(x, z, h): return np.array([x, h, z], float)

def spline(points, closed=False, step=0.45):
    """Catmull-Rom 곡선을 약 step m 간격으로 고르게 찍습니다."""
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

def ellipse_img(c, r, n=48):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return [(c[0] + r[0] * math.cos(t), c[1] + r[1] * math.sin(t)) for t in a]

def profile(h, n):
    """높이(땅 위 m) 숫자 또는 점마다의 배열 → 곡선 n 점에 맞춘 높이."""
    if np.isscalar(h): return np.full(n, float(h))
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(h)), h)

def frame(c, closed):
    if closed: tan = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    else: tan = np.gradient(c, axis=0)
    tan = tan / np.linalg.norm(tan, axis=1, keepdims=True)
    return tan, np.stack([-tan[:, 1], tan[:, 0]], 1)

RIBBONS = []                                    # 바닥 그림에 벽 밑 자갈 띠를 그리려고 모아 둬요
def ribbon(curve, height, closed=False, thick=0.7, mesh=None, abs_top=None):
    """굽은 벽(흰 두루마리). height: 그 자리 땅 위 높이(숫자 또는 곡선을 따라 바뀌는 배열).
    땅이 동산처럼 솟은 곳은 벽 밑도 따라 올라가요. 옹벽처럼 양쪽 땅높이가 다르면 낮은 쪽 바닥까지 내려가요.
    abs_top: 벽 윗변 높이를 땅과 상관없이 직접(계단 옆 난간벽)."""
    mesh = mesh or wall
    c = np.array(curve, float)
    if closed and np.allclose(c[0], c[-1]): c = c[:-1]
    n = len(c); RIBBONS.append((c.copy(), closed, thick))
    tan, nor = frame(c, closed)
    L = c + nor * thick / 2; R = c - nor * thick / 2
    mL, mR = M(L + nor * 0.25), M(R - nor * 0.25)
    if abs_top is not None: h = GROUND + profile(abs_top, n)
    else: h = GROUND + np.maximum(mL, mR) + np.maximum(profile(height, n), 0.1)
    bL, bR = GROUND + mL - 0.35, GROUND + mR - 0.35
    count = n if closed else n - 1
    for i in range(count):
        j = (i + 1) % n
        for side, sgn, bb in ((L, 1.0, bL), (R, -1.0, bR)):
            a, b = P3(*side[i], bb[i]), P3(*side[j], bb[j])
            a2, b2 = P3(*side[i], h[i]), P3(*side[j], h[j])
            oi = np.array([nor[i][0] * sgn, 0, nor[i][1] * sgn]); oj = np.array([nor[j][0] * sgn, 0, nor[j][1] * sgn])
            mesh.quad4(a, b, b2, a2, oi, oj, oj, oi)
        mesh.quad(P3(*L[i], h[i]), P3(*L[j], h[j]), P3(*R[j], h[j]), P3(*R[i], h[i]), UP)
    if not closed:
        for i, d in ((0, -1.0), (n - 1, 1.0)):
            out = np.array([tan[i][0] * d, 0, tan[i][1] * d]); lo = min(bL[i], bR[i])
            mesh.quad(P3(*L[i], lo), P3(*R[i], lo), P3(*R[i], h[i]), P3(*L[i], h[i]), out)
    return c, h

def poly_area(pts):
    p = np.array(pts); return 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])

def shrink(pts, d):
    """닫힌 곡선을 안쪽으로 d m 줄입니다(벽 안쪽 면에 지붕을 맞추려고)."""
    c = np.array(pts, float)
    tan, nor = frame(c, True)
    if poly_area(c) < 0: nor = -nor                     # 안쪽을 가리키게
    return c + nor * d

def cap(pts, height, mesh=None):
    """닫힌 곡선 안쪽을 평평하게 덮어요. 바닥 그림 무늬(uv)를 그대로 써서 위에서 보면 자갈·유리 무늬가 보여요."""
    mesh = mesh or ground
    pts = [tuple(p) for p in pts]
    y = GROUND + float(np.mean(M(np.array(pts)))) + height
    for a, b, c in earclip(pts):
        A, B, C = pts[a], pts[b], pts[c]
        mesh.tri(P3(*A, y), P3(*B, y), P3(*C, y), UP, uvs=[uv_of(*A), uv_of(*B), uv_of(*C)])

def box(p0, p1, width, h0, h1, mesh):
    """두 점을 잇는 납작한 상자(벤치·물길)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); d /= L; nrm = np.array([-d[1], d[0]]) * width / 2
    q = [p0 + nrm, p1 + nrm, p1 - nrm, p0 - nrm]
    gm = Mi(*((p0 + p1) / 2)); y0, y1 = GROUND + gm + h0, GROUND + gm + h1
    for k in range(4):
        a, b = q[k], q[(k + 1) % 4]
        o = (a + b) / 2 - (p0 + p1) / 2
        mesh.quad(P3(*a, y0), P3(*b, y0), P3(*b, y1), P3(*a, y1), np.array([o[0], 0, o[1]]))
    mesh.quad(*[P3(*v, y1) for v in q], UP)

def slab(p, ang, size, h=0.07, mesh=None, jitter=0.0):
    """디딤돌: 네모난 얇은 판(위가 살짝 둥글게 깎인 듯 테두리를 낮춰요)."""
    mesh = mesh or paver
    c, s_ = math.cos(ang), math.sin(ang); hs = size / 2; gm = Mi(*p)
    def at(u, v, y): return P3(p[0] + u * c - v * s_, p[1] + u * s_ + v * c, GROUND + gm + y)
    q = [(-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs)]; e = 0.05
    qi = [(u - math.copysign(e, u), v - math.copysign(e, v)) for u, v in q]
    for k in range(4):
        (u0, v0), (u1, v1) = q[k], q[(k + 1) % 4]; (i0, j0), (i1, j1) = qi[k], qi[(k + 1) % 4]
        o = at((u0 + u1) / 2, (v0 + v1) / 2, 0) - at(0, 0, 0)
        mesh.quad(at(u0, v0, -0.02), at(u1, v1, -0.02), at(u1, v1, h - 0.025), at(u0, v0, h - 0.025), o)
        mesh.quad(at(u0, v0, h - 0.025), at(u1, v1, h - 0.025), at(i1, j1, h), at(i0, j0, h), o + UP * 1.2)
    mesh.quad(*[at(u, v, h) for u, v in qi], UP)

def pebble(p, rx, rz, h, ang=0.0, mesh=None, nu=18, nv=6):
    """둥근 조약돌 모양 의자(위 반쪽 타원체)."""
    mesh = mesh or stone
    c, s_ = math.cos(ang), math.sin(ang); gm = Mi(*p)
    def at(t, f):
        x, z = rx * math.cos(t) * math.cos(f), rz * math.sin(t) * math.cos(f)
        return P3(p[0] + x * c - z * s_, p[1] + x * s_ + z * c, GROUND + gm + h * math.sin(f)), np.array([math.cos(t) * math.cos(f) / rx * c - math.sin(t) * math.cos(f) / rz * s_, math.sin(f) / h, math.cos(t) * math.cos(f) / rx * s_ + math.sin(t) * math.cos(f) / rz * c])
    for i in range(nu):
        t0, t1 = 2 * math.pi * i / nu, 2 * math.pi * (i + 1) / nu
        for j in range(nv):
            f0, f1 = (math.pi / 2) * j / nv, (math.pi / 2) * (j + 1) / nv
            (a, na), (b, nb), (cc, nc), (dd, nd) = at(t0, f0), at(t1, f0), at(t1, f1), at(t0, f1)
            if j == nv - 1: mesh.tri(a, b, cc, na + nb + nc)
            else: mesh.quad4(a, b, cc, dd, na, nb, nc, nd)

def door(curve, at, toward, width=1.8, height=2.6, closed=False):
    """벽 밑동에 어두운 유리문(사진: 흰 벽 아래 네모난 출입구). at: 문 자리(지도 m), toward: 문이 바라보는 쪽의 한 점."""
    c = np.array(curve, float)
    if closed: c = np.vstack([c, c[:1]])
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1); dist = np.concatenate([[0], np.cumsum(seg)])
    i0 = int(np.argmin(np.linalg.norm(c - np.array(at), axis=1))); s0 = dist[i0]
    tan, nor = frame(c, False)
    side = 1.0 if np.dot(nor[i0], np.array(toward) - c[i0]) > 0 else -1.0
    gm = Mi(*(c[i0] + nor[i0] * side * 1.2))                                              # 문 앞 땅높이
    def at_s(s, off, y):
        i = int(np.clip(np.searchsorted(dist, s) - 1, 0, len(c) - 2)); t = (s - dist[i]) / max(seg[i], 1e-6)
        p = c[i] * (1 - t) + c[i + 1] * t; nn = nor[i] * (1 - t) + nor[i + 1] * t; nn /= np.linalg.norm(nn)
        return P3(*(p + nn * off * side), GROUND + gm + y), np.array([nn[0] * side, 0, nn[1] * side])
    k = 6
    for j in range(k):
        sa, sb = s0 - width / 2 + width * j / k, s0 - width / 2 + width * (j + 1) / k
        a, o = at_s(sa, 0.37, 0); b, _ = at_s(sb, 0.37, 0); a2, _ = at_s(sa, 0.37, height); b2, _ = at_s(sb, 0.37, height)
        glass.quad(a, b, b2, a2, o)
    for s_ in (s0 - width / 2 - 0.08, s0 + width / 2):                                     # 문틀
        a, o = at_s(s_, 0.38, 0); b, _ = at_s(s_ + 0.08, 0.38, 0); a2, _ = at_s(s_, 0.38, height + 0.08); b2, _ = at_s(s_ + 0.08, 0.38, height + 0.08)
        rail.quad(a, b, b2, a2, o)
    rail.quad(*[at_s(s0 - width / 2 - 0.08, 0.38, height)[0], at_s(s0 + width / 2 + 0.08, 0.38, height)[0],
                at_s(s0 + width / 2 + 0.08, 0.38, height + 0.1)[0], at_s(s0 - width / 2 - 0.08, 0.38, height + 0.1)[0]], at_s(s0, 0.38, 0)[1])

def Wimg(pts): return [img2w(u, v) for u, v in pts]
def px_scale(u, v):
    a, b = np.array(img2w(u - 5, v)), np.array(img2w(u + 5, v)); return np.linalg.norm(b - a) / 10

# ================= 바닥 그림 준비(무늬 좌표) =================
_osm = json.load(open(os.path.join(HERE, 'ref', 'central-park-osm.json'), encoding='utf-8'))
_way = next(e for e in _osm.get('elements', _osm) if e.get('id') == 1035289826)
_kx = 111320 * math.cos(math.radians(37.39443))
OUT = [((q['lon'] - 126.63828) * _kx, -(q['lat'] - 37.39443) * 110950) for q in _way['geometry']]
if np.allclose(OUT[0], OUT[-1]): OUT = OUT[:-1]
TX0, TX1 = min(p[0] for p in OUT) - 6, max(p[0] for p in OUT) + 6
TZ0, TZ1 = min(p[1] for p in OUT) - 6, max(p[1] for p in OUT) + 6
PPM = 13                                                        # 바닥 그림: 1 m = 13 px
TW, TH = int((TX1 - TX0) * PPM), int((TZ1 - TZ0) * PPM)
def uv_of(x, z): return ((x - TX0) / (TX1 - TX0), (z - TZ0) / (TZ1 - TZ0))

# ================= 땅 높이: 박물관은 잔디로 덮은 낮은 동산이에요 =================
# 설계자는 건물을 공원 위로 높이 쌓지 않고 잔디로 덮었어요(지하 1층 ~ 지상 2층). 그래서 박물관 터(OpenStreetMap 외곽선)는
# 둘레보다 한 층쯤 솟은 동산이고, 남쪽 정원 쪽은 공원 길로 완만하게 이어져요.
# 북서쪽·남서쪽 곧은 가장자리는 흰 옹벽으로 딱 끊기고, 옹벽에는 동산 아래(1층)로 들어가는 입구 마당이 파여 있어요:
#  - 남서쪽: 네모난 입구 마당(공원 길 높이)
#  - 북동쪽(센트럴로 쪽): 길 높이로 파고든 정문 앞마당, 그리고 동산 위 길에서 큰길로 내려가는 계단
HM, LS = 3.0, 10.0                                       # 동산 높이(m), 완만한 비탈 너비(m)
_Hm = np.array(list(HPLAN) + [1.0]).reshape(3, 3); _Hi = np.linalg.inv(_Hm)
def w2img(P):
    P = np.atleast_2d(np.asarray(P, float)); q = np.c_[P, np.ones(len(P))] @ _Hi.T; return q[:, :2] / q[:, 2:3]
def _dense_ring(P, step):
    P = np.asarray(P, float); out = []
    for a_, b_ in zip(P, np.roll(P, -1, 0)):
        k = max(1, int(np.ceil(np.linalg.norm(b_ - a_) / step))); out += [a_ + (b_ - a_) * t for t in np.arange(k) / k]
    return np.array(out)
_OA = _dense_ring(OUT, 1.0); _OB = np.roll(_OA, -1, 0); _OPATH = MPath(_OA)          # 외곽선을 1 m 마다 쪼개 옹벽·비탈을 나눠요
def _poly_d(P, pts):
    """점들 P 에서 꺾은선 pts 까지 거리."""
    A = np.asarray(pts[:-1], float); B = np.asarray(pts[1:], float)
    AP = P[:, None] - A[None]; AB = (B - A)[None]
    t = np.clip((AP * AB).sum(-1) / np.maximum((AB * AB).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(AP - t[..., None] * AB, axis=-1).min(1)
_ouv = w2img(_OA)
# 북동쪽 계단 (항공 사진 20.jpg 에서 다시 잼): 동산 가장자리(옹벽)에서 북쪽 큰길 쪽 땅으로 내려가요.
# 동산 위 분홍 길 끝(옹벽 3 m 안쪽)에서 시작해 옹벽 틈을 지나 바깥 땅에 닿아요.
NE_EDGE, NE_BOT = np.array(img2w(718, 63)), np.array(img2w(742, -3))
_ned = (NE_EDGE - NE_BOT) / np.linalg.norm(NE_EDGE - NE_BOT)
NE_TOP = NE_EDGE + _ned * 3.0
_TALL = [Wimg(WALLS[k][1]) if WALLS[k][0] == 'img' else WALLS[k][1] for k in ('north_tall', 'north_tall2', 'shell_tail')]
_near_tall = np.min([_poly_d(_OA, w) for w in _TALL], 0) < 2.5
HARD_NW = (np.abs(_ouv[:, 1] - 12) < 20) & (_ouv[:, 0] < 200)
HARD_SW = (np.abs(_ouv[:, 1] - 618) < 16) & (_ouv[:, 0] > 95) & (_ouv[:, 0] < 400)
_OO = np.array(OUT); _ouo = w2img(_OO)
BOX = _OO[[i for i in range(len(_OO)) if 185 < _ouo[i, 0] < 300 and 530 < _ouo[i, 1] < 630]]   # 남서쪽 입구 마당(외곽선의 오목한 네 꼭짓점)
HARD_BOX = _poly_d(_OA, BOX) < 0.3
HARD_NE = np.linalg.norm(_OA - NE_EDGE, axis=1) < 7.0                    # 계단 둘레 동산 가장자리는 옹벽(곧게 서요) — 그래야 계단만큼 높이 차가 생겨요
_hard_v = HARD_NW | HARD_SW | HARD_BOX | _near_tall | HARD_NE
_hard_s = _hard_v & np.roll(_hard_v, -1)                 # 변 i: OUT[i] → OUT[i+1]
def _seg_d(P, mask):
    A = _OA[mask]; B = _OB[mask]
    if not len(A): return np.full(len(P), 1e9)
    AP = P[:, None] - A[None]; AB = (B - A)[None]
    t = np.clip((AP * AB).sum(-1) / np.maximum((AB * AB).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(AP - t[..., None] * AB, axis=-1).min(1)
def _ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
LANE_U0, LANE_U1, LANE_V1 = 287.0, 327.0, 59.0           # 북쪽 정문 길(항공 사진 px): 서쪽 큰 벽 ~ 동쪽 얇은 옹벽, 안쪽 끝(건물 정면) — 사진에서 다시 잼
N_V0, N_V1 = 4.0, 92.0                                    # 북동쪽 비탈: 이 세로 px 사이에서 큰길 높이 → 동산 높이
def in_lane(uv): return (uv[:, 0] > LANE_U0) & (uv[:, 0] < LANE_U1) & (uv[:, 1] < LANE_V1)
def M(P):
    """(x, z) 들의 땅 높이(바닥판 기준 위로 m)."""
    P = np.atleast_2d(np.asarray(P, float))
    ins = _OPATH.contains_points(P)
    m = HM * np.minimum(_ss(0, LS, _seg_d(P, ~_hard_s)), _ss(0.0, 0.3, _seg_d(P, _hard_s)))
    m = np.where(ins, m, 0.0)
    uv = w2img(P)
    # 북동쪽(센트럴로 쪽): 동산 위 분홍 길 바로 바깥부터 큰길 높이까지 잔디 비탈로 내려가요(항공 사진 위쪽 가장자리)
    north = uv[:, 0] > 228
    m = np.where(north, m * _ss(N_V0, N_V1, uv[:, 1]), m)
    m = np.where(in_lane(uv), 0.0, m)
    if _NE_RAW is not None:                                                   # 북동쪽 계단 자리: 동산을 계단 높이까지 깎아요 (디딤판이 흙에 묻히지 않게)
        d_ = np.array(NE_BOT) - np.array(NE_TOP); L_ = float(np.linalg.norm(d_)); d_ = d_ / L_
        rel = P - np.array(NE_TOP); t = rel @ d_; off = np.abs(rel[:, 0] * d_[1] - rel[:, 1] * d_[0])
        hl = _NE_RAW * (1 - np.clip(t / L_, 0, 1))
        m = np.where((t > -0.6) & (t < L_ + 0.6) & (off < 1.5), np.minimum(m, hl), m)
    return m
_NE_RAW = None; _NE_RAW = float(M(np.array([NE_TOP]))[0])
def Mi(x, z): return float(M([[x, z]])[0])

# ================= 건물 =================
# 1) 소용돌이 지붕(달팽이 껍데기): 바깥 테두리에서 가운데 둥근 마당 쪽으로 기울어 내려가는 흰 지붕 두 장
#    (위 장: 꼭대기에서 왼쪽으로 돌며 가장 높아지고, 아래 장: 왼쪽 아래 이음매에서 낮게 시작해 오른쪽으로 돌며 솟아 안으로 말려요)
SH_C = img2w(144, 234); SH_RI = 46 * px_scale(144, 234)
rimA = spline(Wimg([(210, 200), (190, 180), (162, 166), (138, 162), (102, 172), (74, 192), (56, 220), (48, 250)]))
rimB = spline(Wimg([(47, 262), (50, 288), (62, 316), (90, 338), (130, 348), (170, 348), (206, 336), (230, 316), (238, 288), (242, 252), (232, 226), (215, 203), (198, 192)]))
SH_IN = 3.9                                                     # 마당 쪽(안쪽) 지붕 끝 높이
def shell_sheet(rim, hprof):
    n = len(rim); hp = profile(hprof, n); h = GROUND + M(rim) + hp
    c = np.array(SH_C)
    d = rim - c; r = np.linalg.norm(d, axis=1, keepdims=True); inner = c + d / r * SH_RI
    yi = GROUND + M(inner) + SH_IN
    for i in range(n - 1):
        a, b = P3(*rim[i], h[i]), P3(*rim[i + 1], h[i + 1]); a2, b2 = P3(*inner[i], yi[i]), P3(*inner[i + 1], yi[i + 1])
        nrm = np.cross(b - a, a2 - a)
        if nrm[1] < 0: nrm = -nrm
        wall.quad(a, b, b2, a2, nrm)
        wall.quad(a, b, b2, a2, -nrm)                                                    # 밑면(안에서 올려다볼 때)
    ribbon(rim, hp, thick=0.45)                                                          # 바깥 테두리 벽
    for i in (0, n - 1):                                                                 # 끝 단면(이음매의 높은 턱)
        g0 = GROUND + Mi(*rim[i]) - 0.35
        a, b = P3(*rim[i], g0), P3(*inner[i], g0); a2, b2 = P3(*rim[i], h[i]), P3(*inner[i], yi[i])
        o = np.array([inner[i][1] - rim[i][1], 0, -(inner[i][0] - rim[i][0])])
        wall.quad(a, b, b2, a2, o); wall.quad(a, b, b2, a2, -o)
    return inner
shell_sheet(rimA, [7.0, 7.3, 7.6, 7.9, 8.2, 8.5])
shell_sheet(rimB, [4.0, 4.5, 5.0, 5.5, 6.0, 6.4, 6.8, 7.1, 7.3, 7.4])
# 마당을 두른 유리벽(오른쪽은 말려 들어온 벽 사이로 드나드는 입구)
ang = np.linspace(0, 2 * math.pi, 64, endpoint=False)
cin = np.array(SH_C) + np.stack([np.cos(ang), np.sin(ang)], 1) * (SH_RI - 0.15)
# 이미지 오른쪽(입구)의 방향
_ent = np.array(img2w(144 + 50, 234)) - np.array(SH_C); _ent_a = math.atan2(_ent[1], _ent[0])
for i in range(64):
    j = (i + 1) % 64
    da = abs((ang[i] + math.pi / 64 - _ent_a + math.pi) % (2 * math.pi) - math.pi)
    if da < 0.42: continue
    gi, gj = GROUND + Mi(*cin[i]), GROUND + Mi(*cin[j])
    a, b = P3(*cin[i], gi), P3(*cin[j], gj); a2, b2 = P3(*cin[i], gi + SH_IN), P3(*cin[j], gj + SH_IN)
    o = np.array([SH_C[0] - (cin[i][0] + cin[j][0]) / 2, 0, SH_C[1] - (cin[i][1] + cin[j][1]) / 2])
    glass.quad(a, b, b2, a2, o)
    if i % 4 == 0:
        e = np.array([cin[j][0] - cin[i][0], 0, cin[j][1] - cin[i][1]]); e = e / np.linalg.norm(e) * 0.05
        rail.quad(a - e + o * 0.01, a + e + o * 0.01, a2 + e + o * 0.01, a2 - e + o * 0.01, o)

# 2) 벽들(항공 사진·위성 사진에서 찍은 가운데 선)
SPL = {}
for name, (cs, pts, closed, hprof, thick) in WALLS.items():
    if name in ('east_hook', 'ramp_side'): continue                                     # 계단·앞마당 옹벽으로 새로 만들어요(겹쳐 보이던 벽)
    wp = Wimg(pts) if cs == 'img' else [tuple(p) for p in pts]
    if name == 'south_tall':                                                             # 자갈 타원 꼬리에서 이어지게
        wp = [img2w(966, 545)] + [p for p in wp if p[1] > img2w(966, 545)[1] + 1.5]
    SPL[name] = spline(wp, closed)
    ribbon(SPL[name], hprof, closed, thick)

# 3) 큰 원(자갈 지붕)과 자갈 타원: 높은 흰 벽 안을 자갈 지붕이 덮어요
CIRC = spline(Wimg(ellipse_img((335, 237), (86, 86), 40)), closed=True)
ribbon(CIRC, [6.6, 6.8, 6.6, 6.4, 6.6, 6.8, 6.6], closed=True, thick=0.7)
_ov = [WALLS['oval_top'][1][k] for k in range(4, 11)] + [WALLS['oval_bottom'][1][k] for k in range(1, 11)]
OVAL = spline(Wimg(_ov), closed=True)
# 출입구(어두운 유리문)
door(CIRC, img2w(418, 200), img2w(450, 185), closed=True)
door(SPL['oval_bottom'], img2w(614, 476), img2w(614, 500), width=2.4)
door(rimB, img2w(130, 348), img2w(130, 372), width=2.2)
door(SPL['east_s'], (24.3, -3.6), (20.0, -3.6), width=2.2)

# 4) 원형 극장: 붉은 흙빛 바닥 둘레에 낮은 돌 의자
AM_C, AM_R = (600, 233), (77, 45)
for k in range(18):
    t = 2 * math.pi * k / 18
    u, v = AM_C[0] + (AM_R[0] + 7) * math.cos(t), AM_C[1] + (AM_R[1] + 7) * math.sin(t)
    p = np.array(img2w(u, v)); tg = np.array(img2w(u - math.sin(t) * 4, v + math.cos(t) * 4)) - p; tg /= np.linalg.norm(tg)
    box(p - tg * 0.55, p + tg * 0.55, 0.5, 0, 0.45, stone)

# 5) 검은 원형 연못 + 비스듬한 물길 + 낮은 흰 테
POOL_C, POOL_R = (811, 252), 42
pool_ring = spline(Wimg(ellipse_img(POOL_C, (POOL_R, POOL_R), 36)), closed=True)
ribbon(pool_ring, 0.3, closed=True, thick=0.35)
_pin = shrink(pool_ring, 0.18)
_pg = GROUND + float(np.mean(M(_pin))) + 0.08
for a, b, c in earclip([tuple(p) for p in _pin]):
    water.tri(P3(*_pin[a], _pg), P3(*_pin[b], _pg), P3(*_pin[c], _pg), UP)
box(img2w(824, 249), img2w(763, 345), 0.9, 0.0, 0.32, rail)

# 5-1) 글자 광장의 낮은 어두운 상자(빛 틈 위쪽 끝)
box(img2w(404, 318), img2w(410, 309), 1.1, 0.0, 0.75, rail)

# 6) 아래 잔디 고리 안의 흰 돌 의자
for (u, v), r, a in (((812, 396), 0.75, 0.3), ((868, 380), 0.6, 1.2), ((864, 400), 0.9, 2.0), ((836, 414), 0.55, 0.8)):
    pebble(img2w(u, v), r, r * 0.62, 0.42, a)

# 7) 동산 가장자리 옹벽 · 입구 마당 · 계단
def chains(mask):
    """외곽선에서 mask 가 이어진 변들을 꺾은선 묶음으로."""
    n = len(_OA); segs = [i for i in range(n) if mask[i] and mask[(i + 1) % n]]
    out, cur = [], []
    for i in range(n):
        if i in segs:
            if not cur: cur = [_OA[i]]
            cur.append(_OA[(i + 1) % n])
        elif cur: out.append(np.array(cur)); cur = []
    if cur: out.append(np.array(cur))
    return out
def dense(pl, step=0.5):
    pl = np.asarray(pl, float); out = [pl[0]]
    for a_, b_ in zip(pl[:-1], pl[1:]):
        k = max(1, int(np.linalg.norm(b_ - a_) / step)); out += [a_ + (b_ - a_) * t for t in np.linspace(0, 1, k + 1)[1:]]
    return np.array(out)
# 7-1) 북서쪽·남서쪽 곧은 옹벽(위로 난간처럼 0.9 m 올라와요). 입구 마당 자리는 따로.
for ch in chains((HARD_NW | HARD_SW) & ~HARD_BOX & ~_near_tall):
    if len(ch) >= 2: ribbon(dense(ch), 0.9, thick=0.55)
for ch in chains(HARD_NE & ~_near_tall):                                                # 북동쪽 계단 둘레 옹벽 (계단 자리는 비워요)
    pts = dense(ch, 0.4); rel = pts - NE_BOT; tt = rel @ _ned; off = np.abs(rel[:, 0] * _ned[1] - rel[:, 1] * _ned[0])
    keep = ~((off < 1.7) & (tt > -1) & (tt < np.linalg.norm(NE_TOP - NE_BOT) + 1))
    run = []
    for q, k in zip(pts, keep):
        if k: run.append(q)
        elif len(run) >= 2: ribbon(np.array(run), 0.9, thick=0.55); run = []
        else: run = []
    if len(run) >= 2: ribbon(np.array(run), 0.9, thick=0.55)
# 7-2) 남서쪽 입구 마당: 공원 길 높이로 파인 네모 마당(뒤쪽 잔디·앞쪽 돌바닥), 세 벽은 옹벽, 뒷벽에 유리문
_bc = BOX.mean(0)
ribbon(dense(BOX, 0.4), 0.9, thick=0.6)                                                 # 마당 세 벽(옹벽)
_edges = list(zip(BOX[:-1], BOX[1:]))
_back = max(_edges, key=lambda e: np.linalg.norm((e[0] + e[1]) / 2 - np.array(img2w(245, 640))))   # 공원 길에서 가장 먼 변 = 뒷벽
door(dense(np.array(_back), 0.3), (_back[0] + _back[1]) / 2, _bc, width=2.6, height=2.5)
_bq = [tuple(p) for p in BOX]
for a_, b_, c_ in earclip(_bq):                                                        # 마당 바닥(바닥판 밖이라 따로 깔아요)
    A, B, C = _bq[a_], _bq[b_], _bq[c_]
    ground.tri(P3(*A, GROUND + 0.01), P3(*B, GROUND + 0.01), P3(*C, GROUND + 0.01), UP, uvs=[uv_of(*A), uv_of(*B), uv_of(*C)])
# 7-3) 북동쪽 정문 앞마당: 센트럴로 쪽 길 높이로 파고든 돌바닥 마당. 양옆 옹벽, 안쪽 끝은 건물 정면(유리문 둘)
def lane_edge(u, v0, v1, step=3.0):
    vs = np.arange(v1, v0, -step); pts = np.array([img2w(u, v) for v in vs])
    keep = _OPATH.contains_points(pts) | (vs > -10)
    i_end = int(np.argmin(keep)) if not keep.all() else len(pts)
    return pts[:max(i_end + 2, 2)]
ribbon(spline(Wimg([(LANE_U1 + 2, LANE_V1 + 2), (LANE_U1 + 2, 40), (LANE_U1 + 2, N_V0 + 2)]), step=0.4), 0.9, thick=0.55)   # 동쪽 옹벽(비탈을 따라 낮아져요)
_front = spline(Wimg([(LANE_U0 - 4, LANE_V1 + 2), (322, LANE_V1 + 2), (368, LANE_V1 + 2)]), step=0.3)
ribbon(_front, 0.9, thick=0.6)                                                          # 건물 정면(동산 가장자리) + 위 난간
for uu in ((LANE_U0 + LANE_U1) / 2,):                                                  # 좁은 정문 길 끝: 유리문 하나
    door(_front, img2w(uu, LANE_V1 + 2), img2w(uu, LANE_V1 - 20), width=2.0, height=2.6)
# 7-4) 북동쪽 계단: 동산 위 분홍 길 끝에서 큰길 쪽으로 내려가요(한 단 16 cm). 위 끝 높이 = 그 자리 동산 높이(동산 밖으로 솟지 않게)
_sd = np.array(NE_BOT) - np.array(NE_TOP); _sl = np.linalg.norm(_sd); _sd /= _sl; _sn = np.array([-_sd[1], _sd[0]])
NE_H = float(M(np.array([NE_TOP]))[0]); NE_H0 = float(M(np.array([NE_BOT]))[0])
NST = max(3, int(round((NE_H - NE_H0) / 0.16))); _sw = 2.6
def _stair_y(t): return GROUND + NE_H0 + (NE_H - NE_H0) * (1 - np.floor(np.clip(t / _sl, 0, 0.9999) * NST + 1) / NST)
for k in range(NST):
    t0, t1 = k / NST * _sl, (k + 1) / NST * _sl
    y = GROUND + NE_H0 + (NE_H - NE_H0) * (1 - (k + 1) / NST)
    q = [np.array(NE_TOP) + _sd * t + _sn * w for t, w in ((t0, _sw / 2), (t1, _sw / 2), (t1, -_sw / 2), (t0, -_sw / 2))]
    paver.quad(*[P3(*p, y + 0.0) for p in q], UP)
    paver.quad(P3(*q[1], GROUND - 0.3), P3(*q[2], GROUND - 0.3), P3(*q[2], y), P3(*q[1], y), np.array([_sd[0], 0, _sd[1]]))
for side in (1, -1):                                                                    # 계단 양옆 낮은 벽: 계단보다 0.9 m, 옆 동산보다 0.15 m 높게 (비탈 따라 내려가요)
    ts = np.linspace(-0.5, _sl + 0.3, 24)
    pts = np.array([np.array(NE_TOP) + _sd * t + _sn * side * (_sw / 2 + 0.2) for t in ts])
    ms = M(pts + _sn * side * 0.6)
    tops = [max(NE_H0 + (NE_H - NE_H0) * (1 - np.clip(t / _sl, 0, 1)) + 0.9, mm_ + 0.15) for t, mm_ in zip(ts, ms)]
    ribbon(pts, 0, thick=0.3, abs_top=tops)
print("NE stairs: top", round(NE_H, 2), "bottom", round(NE_H0, 2), "steps", NST, "len", round(_sl, 1))
# 남쪽 정원의 낮은 고리 담들(위성 사진)
# (서쪽 끝 8자 고리 둘은 뺐어요 — 공원 터 밖 호수 쪽 길 위로 걸쳐 툭 튀어나와 보여요)
for (cx, cz, rx, rz) in ((1.5, 46.2, 5.3, 6.7),):
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    ribbon(np.stack([cx + rx * np.cos(a), cz + rz * np.sin(a)], 1), 0.8, closed=True, thick=0.4)
PADC = (-6.0, 15.5, 4.6, 4.2)
a = np.linspace(0.55 * math.pi, 1.55 * math.pi, 24)
ribbon(np.stack([PADC[0] + (PADC[2] + 0.3) * np.cos(a), PADC[1] + (PADC[3] + 0.3) * np.sin(a)], 1), 0.45, thick=0.3)

# 8) 'MW' 이름판: 낮은 검은 판 위에 하얀 지그재그 글자 (사진: 잔디 앞 박물관 표지)
def sign(cx, cz, yaw_deg=0.0):
    w, h, t = 3.6, 1.0, 0.35
    ang = math.radians(yaw_deg); gm = Mi(cx, cz)
    def at(u, v, y): return P3(cx + u * math.cos(ang) - v * math.sin(ang), cz + u * math.sin(ang) + v * math.cos(ang), GROUND + gm + y)
    corners = [at(-w / 2, -t / 2, 0), at(w / 2, -t / 2, 0), at(w / 2, t / 2, 0), at(-w / 2, t / 2, 0)]
    top = [at(-w / 2, -t / 2, h), at(w / 2, -t / 2, h), at(w / 2, t / 2, h), at(-w / 2, t / 2, h)]
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]; a2, b2 = top[k], top[(k + 1) % 4]
        o = (a + b) / 2 - (corners[0] + corners[2]) / 2; o[1] = 0
        rail.quad(a, b, b2, a2, o)
    rail.quad(*top, UP)
    zz = [(-1.5, 0.75), (-1.2, 0.25), (-0.9, 0.75), (-0.6, 0.25), (-0.3, 0.75), (0.0, 0.75), (0.3, 0.25), (0.6, 0.75), (0.9, 0.25), (1.2, 0.75), (1.5, 0.25)]
    out = at(0, -1, 0) - at(0, 0, 0)
    for seg in (zz[:5], zz[5:]):
        for (u0, y0), (u1, y1) in zip(seg[:-1], seg[1:]):
            a, b = at(u0, -t / 2 - 0.02, y0), at(u1, -t / 2 - 0.02, y1); d_ = b - a
            e = np.cross(d_, out); e = e / np.linalg.norm(e) * 0.06
            wall.quad(a - e, b - e, b + e, a + e, out)
_sg = np.array(img2w(700, 556))
sign(_sg[0], _sg[1], math.degrees(math.atan2(*(np.array(img2w(760, 556)) - _sg)[::-1])))

# ================= 바닥판(직접 그린 배치 그림) =================
rng = np.random.default_rng(11)
noise = Image.fromarray((rng.random((TH // 8 + 1, TW // 8 + 1)) * 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC)
fine = Image.fromarray((rng.random((TH // 2 + 1, TW // 2 + 1)) * 255).astype(np.uint8)).resize((TW, TH), Image.BILINEAR)
nz = (np.asarray(noise, float) / 255 - 0.5)[..., None]; fz = (np.asarray(fine, float) / 255 - 0.5)[..., None]
lawn = np.array([104, 126, 58.0]) + nz * np.array([34, 30, 18.0]) + fz * np.array([18, 20, 10.0])
img = Image.fromarray(np.clip(lawn, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)
def T(p): return ((p[0] - TX0) * PPM, (p[1] - TZ0) * PPM)
def poly_w(pts, color): d.polygon([T(p) for p in pts], fill=color)
def poly_i(pts, color): poly_w(spline(Wimg(pts), closed=True, step=0.4), color)
def path_i(pts, width_px, color):
    c = spline(Wimg(pts), step=0.3)
    w = width_px * px_scale(*pts[len(pts) // 2]) * PPM
    for x, y in (T(p) for p in c): d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=color)
def blob_i(c, r, color, n=40): poly_w(spline(Wimg(ellipse_img(c, r, n)), closed=True, step=0.4), color)
PINK, PAVE, GRAVEL, LAWN2, DARKG = (206, 140, 118), (176, 176, 170), (176, 162, 140), (96, 122, 52), (112, 101, 86)

# 북서쪽 가라앉은 포장 마당(낮은 담 너머)
_nw = [img2w(-60, 12), img2w(270, 12), img2w(270, -200), img2w(-60, -200)]
poly_w(_nw, (168, 168, 162))
# 분홍빛 마당과 길
poly_i([(226, 262), (226, 215), (236, 180), (255, 155), (290, 145), (338, 148), (385, 162), (420, 178), (450, 182), (480, 178), (505, 189), (534, 179), (601, 170),
        (684, 186), (710, 205), (719, 230), (716, 262), (700, 294), (694, 320), (703, 338), (726, 338), (760, 338), (782, 345), (776, 380), (770, 420), (761, 440),
        (723, 364), (665, 338), (578, 330), (537, 333), (501, 330), (471, 312), (445, 286), (425, 260), (400, 300), (360, 320), (332, 324), (312, 337), (294, 358),
        (280, 330), (255, 300), (240, 280)], PINK)
poly_i([(742, 205), (761, 186), (786, 175), (824, 172), (862, 176), (894, 191), (914, 217), (917, 249), (904, 278), (875, 297), (837, 311), (805, 322), (782, 345),
        (760, 338), (745, 294), (742, 262)], PINK)
poly_i([(170, 345), (206, 336), (230, 316), (240, 290), (262, 312), (270, 340), (262, 362), (230, 350), (200, 348)], PINK)
path_i([(338, 150), (396, 154), (460, 157), (498, 141), (530, 122), (569, 109), (633, 102), (697, 90), (742, 77), (752, 40), (760, 0)], 34, PINK)
path_i([(300, 330), (270, 300), (250, 270), (236, 240)], 40, PINK)
path_i([(292, 430), (270, 460), (240, 480), (200, 488), (150, 493), (100, 488), (50, 474), (8, 460)], 36, PINK)
path_i([(282, 440), (272, 400), (266, 360), (262, 330), (250, 300)], 26, PINK)
path_i([(770, 335), (785, 380), (795, 430), (815, 470), (850, 505), (890, 528), (930, 537), (966, 535), (1010, 530)], 30, PINK)
d.ellipse([T((SH_C[0] - SH_RI, SH_C[1] - SH_RI)), T((SH_C[0] + SH_RI, SH_C[1] + SH_RI))], fill=PINK)   # 소용돌이 가운데 마당
# 북동쪽 정문 앞마당: 길 높이의 넓은 돌바닥(네모 타일)
_lane_poly = Wimg([(LANE_U0 - 1, LANE_V1 + 4), (LANE_U1 + 1, LANE_V1 + 4), (LANE_U1 + 1, -12), (LANE_U0 - 1, -12)])   # 두 벽 사이만
poly_w(_lane_poly, (158, 160, 158))
for vv in np.arange(LANE_V1, -12, -6.5): d.line([T(img2w(LANE_U0, vv)), T(img2w(LANE_U1, vv))], fill=(136, 138, 136), width=1)
for uu in np.arange(LANE_U0, LANE_U1 + 1, 6.5): d.line([T(img2w(uu, LANE_V1)), T(img2w(uu, -12))], fill=(136, 138, 136), width=1)
# 북동쪽 계단 둘레 돌바닥
poly_w([tuple(np.array(NE_TOP) + _sn * 2.2 - _sd * 2), tuple(np.array(NE_BOT) + _sn * 2.2 + _sd * 3), tuple(np.array(NE_BOT) - _sn * 2.2 + _sd * 3), tuple(np.array(NE_TOP) - _sn * 2.2 - _sd * 2)], (176, 172, 166))
# 가운데 광장: 밝은 회색 판석 + 글자처럼 이리저리 그린 선
_arc = [(335 + 86 * math.cos(t), 237 + 86 * math.sin(t)) for t in np.linspace(math.radians(25), math.radians(100), 12)]
_lobe = WALLS['lobe_left'][1] + [(455, 415), (458, 404), (471, 388), (501, 358), (537, 336), (501, 330), (471, 312), (445, 286), (425, 260)] + _arc
_lc = np.array(img2w(360, 395))
_lay = Image.new('RGB', (TW, TH), (196, 191, 182)); _ld = ImageDraw.Draw(_lay)
rs = np.random.default_rng(7)
# 큼직한 막돌 판석 줄눈(사진: 불규칙한 가는 줄)
_g = 2.3; _n = 13
_gv = {(i, j): _lc + np.array([i * _g, j * _g]) + rs.uniform(-0.75, 0.75, 2) for i in range(-_n, _n + 1) for j in range(-_n, _n + 1)}
for (i, j), p in _gv.items():
    for q in (_gv.get((i + 1, j)), _gv.get((i, j + 1))):
        if q is None: continue
        mid = (p + q) / 2 + rs.normal(0, 0.18, 2)
        _ld.line([T(x) for x in spline([p, mid, q], step=0.2)], fill=(166, 161, 152), width=1)
# 세계 여러 글자를 가는 선으로 그려 둔 바닥 그림(문자박물관 앞마당)
from PIL import ImageFont, ImageFilter as _IF
_fonts = {'cjk': '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 'dv': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'}
def _font(kind, px):
    try: return ImageFont.truetype(_fonts[kind], px, index=1 if kind == 'cjk' else 0)   # index 1 = 한국어
    except Exception: return ImageFont.load_default()
_glyphs = [('글', 'cjk'), ('文', 'cjk'), ('A', 'dv'), ('あ', 'cjk'), ('Ω', 'dv'), ('ש', 'dv'), ('ж', 'dv'), ('字', 'cjk'), ('ㅎ', 'cjk'), ('ك', 'dv')]
_spots = [(338, 352), (360, 330), (395, 318), (420, 335), (345, 385), (318, 410), (350, 432), (385, 445), (420, 372), (300, 372)]
for (ch, kind), (u, v) in zip(_glyphs, _spots):
    size_m = rs.uniform(1.6, 2.4); px = int(size_m * PPM * 1.25)
    gl = Image.new('L', (px * 2, px * 2), 0); ImageDraw.Draw(gl).text((px * 0.5, px * 0.3), ch, fill=255, font=_font(kind, px))
    gl = gl.rotate(rs.uniform(-35, 35), resample=Image.BICUBIC)
    edge = Image.eval(gl.point(lambda x: 255 if x > 110 else 0), lambda x: x)
    inner = edge.filter(_IF.MinFilter(3)); ol = Image.fromarray(np.clip(np.asarray(edge, int) - np.asarray(inner, int), 0, 255).astype(np.uint8))
    x, y = T(img2w(u, v)); col = Image.new('RGB', ol.size, (92, 90, 88))
    _lay.paste(col, (int(x - px), int(y - px)), ol)
# 길게 갈라진 빛 틈(사진: 광장을 비스듬히 가르는 좁고 어두운 홈, 아래 끝에 계단)
_s0, _s1 = np.array(img2w(356, 386)), np.array(img2w(404, 318)); _sd = (_s1 - _s0) / np.linalg.norm(_s1 - _s0); _sn = np.array([-_sd[1], _sd[0]])
_ld.polygon([T(_s0 + _sn * 0.45), T(_s1 + _sn * 0.45), T(_s1 - _sn * 0.45), T(_s0 - _sn * 0.45)], fill=(150, 148, 144))
_ld.polygon([T(_s0 + _sn * 0.3), T(_s1 + _sn * 0.3), T(_s1 - _sn * 0.3), T(_s0 - _sn * 0.3)], fill=(46, 50, 54))
for k in range(6):
    p = _s0 - _sd * (0.4 + k * 0.32); _ld.line([T(p + _sn * 0.5), T(p - _sn * 0.5)], fill=(120, 118, 114), width=2)
_mask = Image.new('L', (TW, TH), 0)
ImageDraw.Draw(_mask).polygon([T(p) for p in spline(Wimg(_lobe), closed=True, step=0.4)], fill=255)
img.paste(_lay, (0, 0), _mask); d = ImageDraw.Draw(img)
# 원형 극장: 둘레 잔디, 붉은 흙빛 바닥과 줄무늬
blob_i(AM_C, (AM_R[0] + 14, AM_R[1] + 14), LAWN2)
blob_i(AM_C, AM_R, (120, 66, 56))
for k in range(-6, 7):
    d.line([T(img2w(AM_C[0] + k * 11 - 8, AM_C[1] - 40)), T(img2w(AM_C[0] + k * 11 + 8, AM_C[1] + 40))], fill=(98, 52, 46), width=3)
# 연못 둘레 잔디
blob_i(POOL_C, (POOL_R + 15, POOL_R + 15), LAWN2)
# 디딤돌 분홍 판, 디딤돌 길
blob_i((503, 546), (62, 52), PINK); blob_i((583, 525), (34, 38), PINK)
d.ellipse([T((PADC[0] - PADC[2], PADC[1] - PADC[3])), T((PADC[0] + PADC[2], PADC[1] + PADC[3]))], fill=PINK)
def stones(pts, every_m, size_m, cols=1, stagger=0.0):
    """디딤돌을 길을 따라 놓아요(3D 얇은 판). cols>1 이면 엇갈려 두세 줄."""
    c = spline(Wimg(pts), step=0.05); seg = np.linalg.norm(np.diff(c, axis=0), axis=1); dist = np.concatenate([[0], np.cumsum(seg)])
    tan, nor = frame(c, False); k = 0
    for sd in np.arange(every_m * 0.5, dist[-1], every_m):
        i = int(np.searchsorted(dist, sd)); i = min(i, len(c) - 1)
        ang = math.atan2(tan[i][1], tan[i][0])
        for col in range(cols):
            off = (col - (cols - 1) / 2) * size_m * 1.25 + (stagger if k % 2 else -stagger)
            p = c[i] + nor[i] * off + rs.normal(0, 0.05, 2)
            slab(p, ang + rs.normal(0, 0.07), size_m * rs.uniform(0.92, 1.06))
        k += 1
rs = np.random.default_rng(21)
stones([(556, 540), (580, 560), (601, 575), (640, 592), (678, 604), (720, 606), (774, 601), (810, 590), (838, 575), (865, 560), (889, 543)], 0.9, 0.56, stagger=0.2)
stones([(388, 448), (406, 468), (424, 488), (442, 508), (458, 528)], 0.72, 0.5, cols=2, stagger=0.32)
# 남서쪽 입구 마당: 앞쪽(공원 길 쪽) 돌바닥, 뒤쪽 잔디
poly_w([tuple(p) for p in BOX], (170, 168, 162))
_bf = np.array(img2w(245, 640)); _far = BOX[np.argsort(np.linalg.norm(BOX - _bf, axis=1))[2:]]; _near = BOX[np.argsort(np.linalg.norm(BOX - _bf, axis=1))[:2]]
_mid = [(_near[0] + _far[k]) / 2 for k in range(2)]
_g4 = [_far[0], _far[1], _near[1] * 0.45 + _far[1] * 0.55, _near[0] * 0.45 + _far[0] * 0.55]
_g4c = np.mean(_g4, 0); _g4 = sorted(_g4, key=lambda p: math.atan2(p[1] - _g4c[1], p[0] - _g4c[0]))
poly_w([tuple(p) for p in _g4], (88, 112, 52))
# 동쪽 고리 안: 어두운 유리 천창
_east = [tuple(p) for p in np.array(WALLS['east_s'][1][11:23])]
poly_w(spline(_east, closed=True, step=0.4), (58, 70, 82))
# 벽 밑 자갈 띠 (사진: 흰 벽과 분홍 길 사이에 검회색 자갈)
for cv, cl, th in RIBBONS:
    pts = [T(p) for p in cv] + ([T(cv[0])] if cl else [])
    d.line(pts, fill=DARKG, width=int((th + 1.0) * PPM), joint='curve')
# 큰 원·타원 지붕의 자갈(지붕 판이 이 무늬를 같이 써요)
poly_w(shrink(CIRC, 0.2), (150, 138, 118)); poly_w(shrink(CIRC, 1.0), GRAVEL)
poly_w(shrink(OVAL, 0.2), (150, 138, 118)); poly_w(shrink(OVAL, 1.0), GRAVEL)
spk = rng.random((TH, TW)) < 0.06
arr = np.asarray(img).astype(np.int16)
img = img.filter(ImageFilter.GaussianBlur(0.7))
arr = np.asarray(img).astype(np.int16)
gm = (np.abs(arr - np.array(GRAVEL)).sum(-1) < 18)
arr[gm & spk] -= 26
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
tex = io.BytesIO(); img.save(tex, 'JPEG', quality=84, optimize=True); tex = tex.getvalue()

# 지붕(바닥 그림 무늬를 그대로 써요)
cap(shrink(CIRC, 0.3), 5.5)
cap(shrink(OVAL, 0.3), 4.9)
_eq = [tuple(p) for p in shrink(spline(_east, closed=True, step=0.6), 0.35)]
_eg = GROUND + float(np.mean(M(np.array(_eq)))) + 0.14
for a, b, c in earclip(_eq):
    glass.tri(P3(*_eq[a], _eg), P3(*_eq[b], _eg), P3(*_eq[c], _eg), UP)

# 바닥판(동산): 실제 박물관 터(OpenStreetMap 외곽선) 안을 고른 점들로 채워 삼각형으로 잇고(들로네), 점마다 땅 높이를 줘요.
# 옹벽·앞마당 가장자리를 따라서는 점을 촘촘히 두 줄 찍어, 높이가 벽 두께 안에서 딱 끊기게 해요.
_pts = [dense(np.vstack([_OA, _OA[:1]]), 0.7)[:-1]]
_inside = lambda P: _OPATH.contains_points(P)
_area = poly_area(_OA); _sg = 1.0 if _area > 0 else -1.0
for i in range(len(_OA)):                                                            # 옹벽 안쪽 0.45 m 에 한 줄 더
    if not _hard_s[i]: continue
    a_, b_ = _OA[i], _OB[i]; L_ = np.linalg.norm(b_ - a_)
    if L_ < 1e-6: continue
    t_ = (b_ - a_) / L_; nrm_ = np.array([-t_[1], t_[0]])
    for side in (1, -1):
        test = (a_ + b_) / 2 + nrm_ * side * 0.45
        if _inside(test[None])[0]:
            _pts.append(np.array([a_ + t_ * s_ + nrm_ * side * 0.45 for s_ in np.arange(0.25, L_ - 0.2, 0.6)]).reshape(-1, 2)); break
for uu in (LANE_U0 - 6, LANE_U0 + 2, LANE_U1 - 2, LANE_U1 + 6):                     # 앞마당 양옆
    _pts.append(np.array([img2w(uu, v) for v in np.arange(LANE_V1 + 6, -14, -5.0)]))
for vv in (LANE_V1 - 4, LANE_V1 + 6):                                                # 앞마당 안쪽 끝
    _pts.append(np.array([img2w(u, vv) for u in np.arange(LANE_U0 - 6, LANE_U1 + 7, 5.0)]))
_gx, _gz = np.meshgrid(np.arange(TX0, TX1, 1.5), np.arange(TZ0, TZ1, 1.5))
_g = np.c_[_gx.ravel(), _gz.ravel()] + np.random.default_rng(3).uniform(-0.25, 0.25, (_gx.size, 2))
_pts.append(_g)
_P = np.vstack(_pts)
_bd = _seg_d(_P, np.ones(len(_OA), bool))
_on = np.zeros(len(_P), bool); _on[:len(_pts[0])] = True
_P = _P[_on | (_inside(_P) & (_bd > 0.2))]
_P = np.unique(np.round(_P, 3), axis=0)
_tri = mtri.Triangulation(_P[:, 0], _P[:, 1])
_T = _tri.triangles
_cen = _P[_T].mean(1)
_T = _T[_inside(_cen)]
_Y = GROUND + M(_P)
_V3 = np.c_[_P[:, 0], _Y, _P[:, 1]]
_fn = np.cross(_V3[_T[:, 1]] - _V3[_T[:, 0]], _V3[_T[:, 2]] - _V3[_T[:, 0]])
_flip = _fn[:, 1] < 0; _T[_flip] = _T[_flip][:, [0, 2, 1]]; _fn[_flip] *= -1
_vn = np.zeros_like(_V3)
for k in range(3): np.add.at(_vn, _T[:, k], _fn)
_vn /= np.maximum(np.linalg.norm(_vn, axis=1, keepdims=True), 1e-9)
_base = len(ground.p)
ground.p += [v for v in _V3]; ground.n += [v for v in _vn]; ground.t += [uv_of(x, z) for x, z in _P]
ground.i += (_T + _base).ravel().tolist()
print('plate verts', len(_P), 'tris', len(_T), 'mound max', round(float(_Y.max() - GROUND), 2))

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
MATS = [
    (wall, False, {'name': 'white-wall', 'pbrMetallicRoughness': {'baseColorFactor': [0.95, 0.95, 0.93, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.7}}),
    (roof, False, {'name': 'roof', 'pbrMetallicRoughness': {'baseColorFactor': [0.6, 0.55, 0.47, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.95}}),
    (ground, True, {'name': 'ground', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 1.0}}),
    (slate, False, {'name': 'slate-roof', 'pbrMetallicRoughness': {'baseColorFactor': [0.36, 0.43, 0.5, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.7}}),
    (glass, False, {'name': 'glass', 'pbrMetallicRoughness': {'baseColorFactor': [0.13, 0.18, 0.22, 1], 'metallicFactor': 0.4, 'roughnessFactor': 0.12}}),
    (grass, False, {'name': 'grass-berm', 'pbrMetallicRoughness': {'baseColorFactor': [0.15, 0.3, 0.07, 1], 'metallicFactor': 0.0, 'roughnessFactor': 1.0}}),
    (rail, False, {'name': 'rail', 'pbrMetallicRoughness': {'baseColorFactor': [0.08, 0.09, 0.1, 1], 'metallicFactor': 0.3, 'roughnessFactor': 0.5}}),
    (water, False, {'name': 'water', 'pbrMetallicRoughness': {'baseColorFactor': [0.03, 0.05, 0.07, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.06}}),
    (paver, False, {'name': 'paver', 'pbrMetallicRoughness': {'baseColorFactor': [0.6, 0.59, 0.56, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.9}}),
    (stone, False, {'name': 'stone', 'pbrMetallicRoughness': {'baseColorFactor': [0.8, 0.8, 0.78, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.85}}),
]
prims, mats = [], []
for mesh, with_uv, mat in MATS:
    if not mesh.p: continue                                                       # 빈 재질은 건너뛰어요
    attrs = {'POSITION': accessor(np.array(mesh.p, np.float32), 5126, 'VEC3', 34962, True),
             'NORMAL': accessor(np.array(mesh.n, np.float32), 5126, 'VEC3', 34962)}
    if with_uv: attrs['TEXCOORD_0'] = accessor(np.array(mesh.t, np.float32), 5126, 'VEC2', 34962)
    prims.append({'mode': 4, 'material': len(mats), 'indices': accessor(np.array(mesh.i, np.uint32), 5125, 'SCALAR', 34963), 'attributes': attrs})
    mats.append(mat)
img_view = add(tex)
gltf = {
    'asset': {'version': '2.0', 'generator': 'INCHEON GO make_writing_museum.py'},
    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'writing-museum', 'mesh': 0}],
    'meshes': [{'primitives': prims}], 'materials': mats,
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
print('texture', TW, 'x', TH, round(len(tex) / 1024), 'KB')
print('saved', out_path, round((28 + len(jb) + len(bb)) / 1024), 'KB', 'tris', sum(len(m.i) for m, _, _ in MATS) // 3)
