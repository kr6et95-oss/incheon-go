"""인천역(경인선 종착역, 중구 북성동) 역 건물을 코드로 만듭니다. (AI 생성 아님)

지금 역 건물은 1960년에 다시 지은 것으로, 광장(동쪽, 차이나타운 패루 쪽)을 보고 서 있어요.
가운데 2층 본관 + 북쪽·남쪽의 낮은 날개, 남쪽 날개 옆의 좁은 2층 부속 건물로 되어 있어요.
본관 앞면: 흰 1층 벽(편의점·역 출입구·문 네 개), 얇은 콘크리트 차양, 그 위 2층의 베이지색 창틀 띠
(창 3개씩 8묶음 = 24칸, 창 사이 얇은 지느러미 벽·묶음 사이 넓은 기둥, 창 아래 들어간 판과 창턱),
맨 위의 두꺼운 처마 띠와 금속 덮개, 지붕 위 파란 '인천역' 글자 간판(세 개의 기둥이 차양 위에서부터 올라가요),
선홈통, 지붕 모서리의 등. 광장에는 '한국철도 탄생역' 돌 기관차 조형물(물결무늬 쇠울타리 + 자갈),
역 정문으로 이어지는 파란 안내선, 버스 정류장, 볼라드, 나무와 가로등이 있어요.
역 뒤(서쪽)에는 승강장 지붕(둥근 기둥 + 얕은 박공 지붕), 승강장 안전문, 막다른 선로(차막이)와
서 있는 1호선 전동차 두 칸, 전차선 기둥을 짧게 넣었어요. 나머지 땅은 지도 바탕이 그대로 보이게 비워 둬요.

참고 자료 (치수·배치는 어림값):
  - 건물 바닥 모양: OpenStreetMap way 231020897 (building=train_station, ODbL).
    게임 지도(OpenFreeMap)의 묶음 건물 id 139913230 이 이 건물이에요.
    승강장 way 231020827·625094674·625094675, 선로 way 317148743·317148745, 차막이 node 2394400539·2394400540,
    옆 수인선 출입구 건물 way 1161626606, 도로 way 1370250980·1215801177 도 자리 맞추기에 썼어요.
  - 생김새: 위키미디어 공용 사진 (모양 참고용으로만 보고, 사진은 모델에 넣지 않았어요)
    "Incheon Station 20230430 008~013.jpg"(Mobius6, CC BY-SA 4.0) — 정면·간판·창틀·기관차 조형물
    "인천역 Incheon Station 20191123.jpg", "인천역 두단식 승강장 Incheon Station bay platform.jpg"(CC BY-SA 4.0)
    "Q497898 Incheon B01.jpg"(CC BY-SA 3.0), "Korail Gyeongin Line Incheon Station.jpg"(2009, CC BY 3.0),
    "20260708 1호선 인천역 승강장.jpg"(CC0) — 승강장 지붕·안전문
  - 높이: 사진의 문 높이(약 2.3 m)로 재서 본관 처마 끝 7.8 m, 간판 꼭대기 약 11.8 m.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.61698, 37.47586].
경도·위도 → 미터: x = (경도 - 126.61698) × 111320·cos(37.47586°), z = -(위도 - 37.47586) × 110540.
건물은 정북에서 서쪽으로 약 6.75° 기울어 있어서, 먼저 건물 축에 맞춘 좌표(u = 광장 쪽, w = 남쪽)로 만든 뒤
마지막에 돌려 지도 방향에 맞춰요. 그래서 게임에서는 돌리거나 크기를 바꾸지 않고 그대로 놓습니다.
사용: python tools/make_incheon_station.py assets/incheon-station/incheon-station.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, tree, blob, _soft

ANG = math.radians(6.75)                       # 건물 축 기울기 (OSM 외곽선의 네 긴 변 평균)
CA, SA = math.cos(ANG), math.sin(ANG)
def to_world(u, w): return (CA * u - SA * w, SA * u + CA * w)
def to_local(x, z): return (CA * x + SA * z, -SA * x + CA * z)

# OSM way 231020897 의 꼭짓점(미터, x 동·z 남). 건물 축 좌표로 바꾸면 거의 직사각형 조각들이에요.
OSM_RING = [(-8.4, 28.3), (-1.6, -28.2), (0.5, -28.5), (6.3, -28.1), (5.0, -16.7), (8.1, -16.3),
            (4.9, 10.9), (1.7, 10.5), (-0.5, 29.2)]
WW = -4.95                 # 서쪽(승강장 쪽) 벽 u
EF = 6.14                  # 본관 앞면 u
NWE, SWE = 2.98, 2.93      # 북쪽 날개·남쪽 날개 앞면 u
CN, CS = -17.15, 10.24     # 본관 북쪽 끝·남쪽 끝 w
NN = -28.55                # 북쪽 날개 북쪽 끝 w (수인선 출입구 건물과 맞닿음)
SA_ = 15.2                 # 남쪽 2층 부속 건물 / 1층 날개 경계 w
SS = 29.07                 # 남쪽 끝 w
LC = CS - CN               # 본관 길이 27.39 m
H_C, R_C = 7.8, 7.45       # 본관 처마 덮개 꼭대기, 지붕면
PL = 1.2                   # 승강장 높이
WN = -40.0                 # 승강장·선로를 그리는 북쪽 끝 w
TRK = (-14.8, -19.0)       # 선로 중심 u (유치선·인상선, OSM)
PA_W, PB_E, PB_W = -13.2, -20.65, -29.0   # 승강장 가장자리 u

C = {k: hexcol(v) for k, v in dict(
    wall="#e7e4dd", wall2="#dcd8d0", rev="#d3cfc6", beige="#d2cabc", beige2="#c9c0b0", fin="#dad3c6",
    sillp="#e2ddd3", sill="#e9e5dc", coping="#c3c5c2", glass="#548686", glass2="#477a7e", glass3="#6a9a9a",
    mull="#e8e8e3", alu="#b7bbbc", plinth="#8e8d89", dark="#30363a", dglass="#4a585c", interior="#d6cfc1",
    shelf="#a69c8c", canopy="#ebe9e4", soffit="#cfcdc6", pipe="#c4c7c6", blue="#2a5ec6", sblue="#1a4a8a",
    char="#3a3f44", orange="#ec6f2c", rail="#d3d5d4", roof="#a5a49e", roof2="#b5b3ac", roofw="#9c9b95",
    steel="#6b7176", door="#7e8890", white="#f2f2ef", yellow="#f2c230",
    pave="#a99894", pave2="#988782", curb="#d0cbc3", strip="#bfbab2", patch="#8e8b89", lineb="#2f6fc0",
    granite="#cac7c0", granite2="#b5b2ab", gravel="#a19d97", frame="#46484b",
    plat="#adaba5", plat2="#a19f99", tactile="#e1b13a", edge="#e9e6dc", pface="#9c9a94",
    cwhite="#e6e7e4", cunder="#8f9396", cbeam="#7c8185", column="#d9dcdc",
    ballast="#7d7974", ballast2="#8d8882", sleeper="#9e9a93", railside="#6c5d52", railtop="#b9b5ae",
    psdg="#a9c6c8", psdf="#c9cdcf", psdh="#d7dadb",
    car="#b9bdc1", car2="#a7acb1", cwin="#2f3b45", cstripe="#2b58b5", cred="#cf3b33", croof="#9fa4a8", bogie="#3c3f42",
    lawn="#8fb55c", soil="#7b6a52", wood="#9a7a5c", bstop="#c8342b").items()}
from townkit import M as _mat
C["wood"] = list(_mat("#9a7a5c", "hwood"))                                  # 벽돌로 읽히지 않게 나무 결 번호를 붙여요
SHRUB = [hexcol(c) for c in ("#4f8f4a", "#5ea64c", "#6aa84f")]


def tone(col, k, amt=0.04):
    h = ((int(k) * 2654435761) & 0xffffffff) / 0xffffffff - 0.5
    return [min(1.0, c * (1 + amt * h)) for c in col]


# ── 기본 도우미 ────────────────────────────────────────────────────────────
def abox(m, x0, x1, y0, y1, z0, z1, col, top=None, bot=None, side=None, skip=()):
    """좌표축에 맞춘 상자(건물 축 좌표: x=u, z=w). skip 에 'top','bot','xn','xp','zn','zp' 를 넣으면 그 면은 빼요."""
    P = lambda x, y, z: np.array([x, y, z], float)
    sc = side or col
    F = {"top": (P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1), top or col),
         "bot": (P(x0, y0, z0), P(x0, y0, z1), P(x1, y0, z1), P(x1, y0, z0), bot or col),
         "xn": (P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1), sc),
         "xp": (P(x1, y0, z0), P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0), sc),
         "zn": (P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0), sc),
         "zp": (P(x0, y0, z1), P(x0, y1, z1), P(x1, y1, z1), P(x1, y0, z1), sc)}
    for k, f in F.items():
        if k not in skip: m.quad(*f)


def tube(m, a, b, r0, col, seg=8, r1=None, cap=True, capcol=None):
    """a → b 원기둥(관). r1 을 주면 끝이 좁아지거나 넓어져요."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d)
    up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d)
    r1 = r0 if r1 is None else r1; ang = np.linspace(0, 2 * np.pi, seg + 1)
    A = [a + (s * np.cos(t) + u * np.sin(t)) * r0 for t in ang]; B = [b + (s * np.cos(t) + u * np.sin(t)) * r1 for t in ang]
    for k in range(seg): m.quad(A[k], A[k + 1], B[k + 1], B[k], col)
    if cap:
        for k in range(seg): m.tri(b, B[k], B[k + 1], capcol or col); m.tri(a, A[k + 1], A[k], capcol or col)


class Fr:
    """벽 한 면의 좌표: a = 밖에서 볼 때 왼→오른, t = 높이, d = 바깥쪽 (모두 미터)."""
    def __init__(self, p0, r, n):
        self.p0, self.r, self.n = np.array(p0, float), np.array(r, float), np.array(n, float)
    def P(self, a, t, d=0.0):
        return self.p0 + self.r * a + np.array([0.0, t, 0.0]) + self.n * d


def fquad(m, fr, a0, a1, t0, t1, d, col):
    m.quad(fr.P(a0, t0, d), fr.P(a1, t0, d), fr.P(a1, t1, d), fr.P(a0, t1, d), col)


def fbox(m, fr, a0, a1, t0, t1, d0, d1, col, top=None, bot=None, side=None, back=False):
    """면 좌표 상자. 뒷면(벽에 붙는 쪽)은 보통 빼요. bot=False 면 밑면도 빼요."""
    P = fr.P; sc = side or col
    m.quad(P(a0, t0, d1), P(a1, t0, d1), P(a1, t1, d1), P(a0, t1, d1), col)
    m.quad(P(a0, t0, d0), P(a0, t0, d1), P(a0, t1, d1), P(a0, t1, d0), sc)
    m.quad(P(a1, t0, d1), P(a1, t0, d0), P(a1, t1, d0), P(a1, t1, d1), sc)
    m.quad(P(a0, t1, d1), P(a1, t1, d1), P(a1, t1, d0), P(a0, t1, d0), top or col)
    if bot is not False: m.quad(P(a0, t0, d0), P(a1, t0, d0), P(a1, t0, d1), P(a0, t0, d1), bot or col)
    if back: m.quad(P(a0, t0, d0), P(a1, t0, d0), P(a1, t1, d0), P(a0, t1, d0), col)


def fprism(m, fr, pts, d0, d1, col, side=None):
    """면 좌표의 볼록 다각형(a, t)을 d0~d1 로 두께를 줘요 (글자 획)."""
    P = [np.array(p, float) for p in pts]; n = len(P); sc = side or col
    for k in range(1, n - 1):
        m.tri(fr.P(*P[0], d1), fr.P(*P[k], d1), fr.P(*P[k + 1], d1), col)
        m.tri(fr.P(*P[0], d0), fr.P(*P[k + 1], d0), fr.P(*P[k], d0), col)
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]
        m.quad(fr.P(*p, d0), fr.P(*q, d0), fr.P(*q, d1), fr.P(*p, d1), sc)


def fring(m, fr, ca, ct, ro, ri, d0, d1, col, seg=22):
    """면 좌표의 고리(ㅇ 받침)."""
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    O = [(ca + ro * np.cos(t), ct + ro * np.sin(t)) for t in ang]; I = [(ca + ri * np.cos(t), ct + ri * np.sin(t)) for t in ang]
    for k in range(seg):
        for d in (d0, d1):
            m.quad(fr.P(*O[k], d), fr.P(*O[k + 1], d), fr.P(*I[k + 1], d), fr.P(*I[k], d), col)
        m.quad(fr.P(*O[k], d0), fr.P(*O[k + 1], d0), fr.P(*O[k + 1], d1), fr.P(*O[k], d1), col)
        m.quad(fr.P(*I[k], d0), fr.P(*I[k + 1], d0), fr.P(*I[k + 1], d1), fr.P(*I[k], d1), col)


def fwall(m, fr, a0, a1, t0, t1, holes=(), col=None, pw=2.6, ph=1.9, seed=0, amt=0.03):
    """미장 벽면(칸마다 아주 조금 다른 색). holes=[(a0, a1, t0, t1)] 자리는 비워요."""
    col = col or C["wall"]
    aa = list(np.arange(a0, a1, pw)) + [a1]; tt = list(np.arange(t0, t1, ph)) + [t1]
    for h in holes: aa += [h[0], h[1]]; tt += [h[2], h[3]]
    aa = np.unique(np.round(np.clip(aa, a0, a1), 4)); tt = np.unique(np.round(np.clip(tt, t0, t1), 4))
    for i in range(len(aa) - 1):
        for j in range(len(tt) - 1):
            ac, tc = (aa[i] + aa[i + 1]) / 2, (tt[j] + tt[j + 1]) / 2
            if any(h[0] <= ac <= h[1] and h[2] <= tc <= h[3] for h in holes): continue
            k = int((ac - a0) / pw) * 131 + int(tc / ph) * 17 + seed * 7919
            fquad(m, fr, aa[i], aa[i + 1], tt[j], tt[j + 1], 0.0, tone(col, k, amt))


def opening(m, fr, a0, a1, t0, t1, depth, back=None, rev=None, floor=None):
    """벽에 뚫린 구멍의 안쪽 면(옆·위·아래)과 안쪽 끝 면."""
    rv = rev or C["rev"]; P = fr.P
    m.quad(P(a0, t0, 0), P(a0, t1, 0), P(a0, t1, -depth), P(a0, t0, -depth), rv)
    m.quad(P(a1, t0, 0), P(a1, t0, -depth), P(a1, t1, -depth), P(a1, t1, 0), rv)
    m.quad(P(a0, t1, 0), P(a1, t1, 0), P(a1, t1, -depth), P(a0, t1, -depth), tone(rv, 5, 0.25))
    m.quad(P(a0, t0, 0), P(a0, t0, -depth), P(a1, t0, -depth), P(a1, t0, 0), floor or rv)
    if back is not None: fquad(m, fr, a0, a1, t0, t1, -depth, back)


def glazing(m, fr, a0, a1, t0, t1, d, glass, frame=None, cols=1, rows=(), fw=0.07, fd=0.06, colsat=None):
    """유리(또는 어두운 안쪽)와 틀. cols = 세로 나눔 수, rows = 가로살 높이들."""
    frame = frame or C["alu"]
    fquad(m, fr, a0, a1, t0, t1, d, glass)
    fbox(m, fr, a0, a0 + fw, t0, t1, d, d + fd, frame, bot=False)
    fbox(m, fr, a1 - fw, a1, t0, t1, d, d + fd, frame, bot=False)
    fbox(m, fr, a0 + fw, a1 - fw, t0, t0 + fw, d, d + fd, frame, bot=False)
    fbox(m, fr, a0 + fw, a1 - fw, t1 - fw, t1, d, d + fd, frame, bot=False)
    for a in (colsat if colsat is not None else [a0 + (a1 - a0) * k / cols for k in range(1, cols)]):
        fbox(m, fr, a - fw / 2, a + fw / 2, t0 + fw, t1 - fw, d, d + fd, frame, bot=False)
    for t in rows:
        fbox(m, fr, a0 + fw, a1 - fw, t - fw / 2, t + fw / 2, d, d + fd, frame, bot=False)


def coping_ring(m, x0, x1, z0, z1, y0, y1, col, out=0.06, inn=0.28, sides="nsew"):
    """지붕 둘레 덮개(난간벽 윗면). sides 로 그릴 변을 골라요."""
    if "e" in sides: abox(m, x1 - inn, x1 + out, y0, y1, z0 - out, z1 + out, col)
    if "w" in sides: abox(m, x0 - out, x0 + inn, y0, y1, z0 - out, z1 + out, col)
    if "n" in sides: abox(m, x0 - out, x1 + out, y0, y1, z0 - out, z0 + inn, col)
    if "s" in sides: abox(m, x0 - out, x1 + out, y0, y1, z1 - inn, z1 + out, col)


def roof_fill(m, x0, x1, z0, z1, y, col, col2=None):
    """지붕면 (색이 천천히 바뀌는 방수 마감)."""
    n = max(1, int((z1 - z0) / 3.0))
    for k in range(n):
        za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        c = mix(col, col2 or col, _soft(x0 * 3, za * 3, 0.5)) if col2 else tone(col, k, 0.03)
        m.quad(np.array([x0, y, za]), np.array([x1, y, za]), np.array([x1, y, zb]), np.array([x0, y, zb]), c)


def pipe(m, u, w, y0, y1, col=None, r=0.065):
    tube(m, (u, y0, w), (u, y1, w), r, col or C["pipe"], seg=6, cap=False)
    abox(m, u - 0.1, u + 0.1, y0 - 0.02, y0 + 0.12, w - 0.1, w + 0.1, col or C["pipe"])   # 아래 끝 받침


# ── 본관 ───────────────────────────────────────────────────────────────────
def window_band(m, fr, a0, a1, tb, tw0, tw1, tt, groups=8, per=3, seed=0, DF=0.30):
    """2층 창틀 띠: 둘레 틀, 묶음 사이 넓은 기둥, 창 사이 얇은 지느러미 벽, 창 아래 들어간 판과 창턱, 흰 창틀."""
    ep, pil, fin, g0 = 0.30, 0.40, 0.17, -0.04
    fbox(m, fr, a0, a0 + ep, tb, tt, g0, DF, C["beige"])                                   # 양 끝 틀
    fbox(m, fr, a1 - ep, a1, tb, tt, g0, DF, C["beige"])
    fbox(m, fr, a0 + ep, a1 - ep, tw1, tt, g0, DF, C["beige"], bot=C["beige2"])            # 윗 틀
    fbox(m, fr, a0 - 0.02, a1 + 0.02, tb, tb + 0.10, g0, DF + 0.05, C["beige2"])           # 아래 턱
    inner = (a1 - a0) - 2 * ep; G = (inner - (groups - 1) * pil) / groups; W = (G - (per - 1) * fin) / per
    a = a0 + ep; k = 0
    for g in range(groups):
        for p in range(per):
            aw0, aw1 = a, a + W
            fquad(m, fr, aw0, aw1, tb + 0.10, tw0, 0.14, tone(C["sillp"], k, 0.05))         # 창 아래 들어간 판
            fbox(m, fr, aw0 - 0.01, aw1 + 0.01, tw0 - 0.07, tw0, 0.14, DF + 0.05, C["sill"])  # 창턱
            gl = tone(C["glass"] if (k * 7 + seed) % 3 else C["glass2"], k + seed, 0.12)
            glazing(m, fr, aw0, aw1, tw0, tw1, g0 - 0.02, gl, C["mull"], rows=[tw0 + (tw1 - tw0) * 0.47], fw=0.055)
            k += 1; a = aw1
            if p < per - 1:
                fbox(m, fr, a, a + fin, tb + 0.10, tw1, g0, DF, C["fin"]); a += fin
        if g < groups - 1:
            fbox(m, fr, a, a + pil, tb + 0.10, tw1, g0, DF + 0.02, tone(C["beige"], g, 0.03)); a += pil


def central_block(m):
    # 앞면(광장 쪽, 동쪽). 밖에서 보면 왼쪽이 남쪽(w 큰 쪽)이에요. a = CS - w.
    fr = Fr((EF, 0, CS), (0, 0, -1), (1, 0, 0))
    B0, B1 = 2.90, LC - 2.90                                      # 창틀 띠 (8묶음 × 3칸)
    holes = [(3.40, 5.26, 0.0, 2.55), (5.53, 10.60, 0.0, 2.58), (11.35, 13.10, 0.0, 2.58), (14.15, 15.90, 0.0, 2.58),
             (19.50, 21.35, 0.0, 2.95), (22.30, 23.95, 0.0, 2.95)]
    fwall(m, fr, 0.0, LC, 0.0, 3.75, holes, seed=1)
    fwall(m, fr, 0.0, B0, 3.75, 6.65, seed=2); fwall(m, fr, B1, LC, 3.75, 6.65, seed=3)
    fbox(m, fr, 0.0, LC, 0.0, 0.13, 0.0, 0.03, C["plinth"], bot=False)                       # 걸레받이
    # 1층: 왼쪽 출구 유리문
    opening(m, fr, 3.40, 5.26, 0.0, 2.55, 0.20, floor=C["plat"])
    glazing(m, fr, 3.40, 5.26, 0.0, 2.55, -0.20, C["dglass"], cols=2, rows=[2.15])
    # 편의점: 밝은 가게 안 + 진열대 + 주황 판 + 짙은 간판 띠
    opening(m, fr, 5.53, 10.60, 0.0, 2.58, 0.55, floor=C["plat"])
    fquad(m, fr, 5.53, 10.60, 0.0, 2.58, -0.55, C["interior"]); fquad(m, fr, 5.6, 7.7, 0.35, 1.55, -0.54, C["shelf"])
    fquad(m, fr, 9.1, 10.5, 0.35, 1.55, -0.54, C["shelf"])
    glazing(m, fr, 5.53, 10.60, 0.0, 2.58, -0.12, C["glass3"], colsat=[6.65, 9.0, 9.12], rows=[2.25])
    fbox(m, fr, 7.74, 8.88, 0.0, 2.58, -0.14, -0.02, C["orange"], bot=False)
    fbox(m, fr, 9.0, 9.14, 0.0, 2.58, -0.12, 0.0, C["orange"], bot=False)
    fbox(m, fr, 5.48, 10.65, 2.56, 3.14, 0.0, 0.24, C["char"])
    fbox(m, fr, 7.2, 9.3, 2.76, 2.94, 0.24, 0.26, C["white"], bot=False)
    # 역 정문: 두 칸, 안쪽으로 깊이 들어간 바람막이 + 파란 역 이름 띠
    for a0, a1 in ((11.35, 13.10), (14.15, 15.90)):
        opening(m, fr, a0, a1, 0.0, 2.58, 1.10, floor=C["plat2"])
        glazing(m, fr, a0, a1, 0.0, 2.58, -1.10, C["dark"], cols=2, rows=[2.2])
        fbox(m, fr, a0, a1, 0.0, 0.03, -1.1, 0.0, C["plat"], bot=False)
    fbox(m, fr, 10.95, 16.30, 2.56, 3.14, 0.0, 0.24, C["sblue"])
    tube(m, fr.P(11.35, 2.85, 0.24), fr.P(11.35, 2.85, 0.27), 0.18, C["yellow"], seg=12)     # 노선 동그라미
    fbox(m, fr, 11.7, 14.3, 2.75, 2.98, 0.24, 0.26, C["white"], bot=False)
    fbox(m, fr, 14.9, 16.05, 2.70, 3.00, 0.24, 0.26, C["white"], bot=False)
    # 오른쪽 문 두 개 (위에 들어간 광창)
    for a0, a1 in ((19.50, 21.35), (22.30, 23.95)):
        opening(m, fr, a0, a1, 0.0, 2.95, 0.28, floor=C["plat"])
        glazing(m, fr, a0, a1, 0.0, 2.95, -0.28, C["dglass"], cols=2, rows=[2.3])
    fbox(m, fr, 17.9, 18.55, 1.25, 1.75, 0.0, 0.03, C["white"], bot=False)                  # 안내문
    # 차양 (얇은 콘크리트 판, 앞 끝이 조금 두꺼워요)
    fbox(m, fr, 1.97, 25.55, 3.18, 3.40, 0.0, 1.31, C["canopy"], bot=C["soffit"])
    fbox(m, fr, 1.97, 25.55, 3.08, 3.40, 1.19, 1.31, C["canopy"], bot=C["soffit"])
    # 2층 창틀 띠
    window_band(m, fr, B0, B1, 3.75, 4.35, 6.35, 6.65, seed=3)
    # 선홈통: 1층은 벽에 붙어 내려오고, 2층은 기둥 앞으로 지나가요
    for a in (0.39, 5.40, 10.78, 16.38, 21.82, 26.86):
        on_band = B0 < a < B1
        if on_band:
            tube(m, fr.P(a, 3.42, 0.40), fr.P(a, 6.62, 0.40), 0.065, C["pipe"], seg=6, cap=False)
            fbox(m, fr, a - 0.11, a + 0.11, 6.42, 6.64, 0.30, 0.52, C["pipe"])
            tube(m, fr.P(a, 0.12, 0.10), fr.P(a, 3.18, 0.10), 0.065, C["pipe"], seg=6, cap=False)
        else:
            tube(m, fr.P(a, 0.12, 0.10), fr.P(a, 6.62, 0.10), 0.065, C["pipe"], seg=6, cap=False)
        fbox(m, fr, a - 0.09, a + 0.09, 0.0, 0.14, 0.0, 0.2, C["pipe"])

    # 뒷면(승강장 쪽, 서쪽): 승강장 높이에서 큰 유리 출입구, 지붕 위로 2층 띠창. a = w - CN.
    fw_ = Fr((WW, 0, CN), (0, 0, 1), (-1, 0, 0))
    wh = [(3.2, 7.4, PL, 3.9), (10.0, 17.4, PL, 3.9), (20.0, 24.2, PL, 3.9)]
    fwall(m, fw_, 0.0, LC, 0.9, 5.05, wh, seed=4)
    fwall(m, fw_, 0.0, 2.9, 5.05, 6.65, seed=5); fwall(m, fw_, LC - 2.9, LC, 5.05, 6.65, seed=6)
    for a0, a1, t0, t1 in wh:
        opening(m, fw_, a0, a1, t0, t1, 0.25, floor=C["plat"])
        glazing(m, fw_, a0, a1, t0, t1, -0.25, C["dglass"], cols=max(2, int((a1 - a0) / 1.2)), rows=[t0 + 2.3])
    window_band(m, fw_, 2.9, LC - 2.9, 5.05, 5.25, 6.35, 6.65, seed=11)
    for a in (2.6, 9.0, 18.5, 24.8):
        tube(m, fw_.P(a, 5.0, 0.12), fw_.P(a, 6.62, 0.12), 0.065, C["pipe"], seg=6, cap=False)

    # 북쪽 끝 면: 날개보다 위 + 앞으로 나온 부분. a = EF - u.
    fn = Fr((EF, 0, CN), (-1, 0, 0), (0, 0, -1)); dn = EF - NWE
    fwall(m, fn, 0.0, dn, 0.0, 4.32, seed=7)
    h2 = [(4.4, 5.6, 4.85, 6.05), (6.9, 8.1, 4.85, 6.05)]
    fwall(m, fn, 0.0, EF - WW, 4.32, 6.65, h2, seed=8)
    for a0, a1, t0, t1 in h2:
        opening(m, fn, a0, a1, t0, t1, 0.18); glazing(m, fn, a0, a1, t0, t1, -0.18, C["glass2"], C["mull"], rows=[5.4])
        fbox(m, fn, a0 - 0.05, a1 + 0.05, t0 - 0.08, t0, 0.0, 0.08, C["sill"])
    # 남쪽 끝 면: 부속 건물보다 위 + 앞으로 나온 부분. a = u - WW.
    fs = Fr((WW, 0, CS), (1, 0, 0), (0, 0, 1)); ds = SWE - WW
    hs = [(ds + 1.0, ds + 2.3, 4.45, 5.65), (ds + 1.1, ds + 2.2, 1.25, 2.2)]
    fwall(m, fs, ds, EF - WW, 0.0, 6.4, hs, seed=9)
    fwall(m, fs, 0.0, EF - WW, 6.4, 6.65, seed=10)
    for a0, a1, t0, t1 in hs:
        opening(m, fs, a0, a1, t0, t1, 0.18); glazing(m, fs, a0, a1, t0, t1, -0.18, C["glass2"], C["mull"], cols=2)
        fbox(m, fs, a0 - 0.05, a1 + 0.05, t0 - 0.08, t0, 0.0, 0.08, C["sill"])
    fbox(m, fs, ds, EF - WW, 0.0, 0.13, 0.0, 0.03, C["plinth"], bot=False)

    # 처마 띠(사방으로 돌아요) + 금속 덮개 + 지붕
    abox(m, EF - 0.25, EF + 0.36, 6.65, 7.62, CN - 0.05, CS + 0.05, C["beige"], bot=C["beige2"])
    abox(m, WW - 0.36, WW + 0.25, 6.65, 7.62, CN - 0.05, CS + 0.05, C["beige"], bot=C["beige2"])
    abox(m, WW - 0.36, EF + 0.36, 6.65, 7.62, CN - 0.22, CN + 0.25, C["beige"], bot=C["beige2"])
    abox(m, WW - 0.36, EF + 0.36, 6.65, 7.62, CS - 0.25, CS + 0.22, C["beige"], bot=C["beige2"])
    coping_ring(m, WW - 0.36, EF + 0.36, CN - 0.22, CS + 0.22, 7.62, H_C, C["coping"], out=0.05, inn=0.42)
    roof_fill(m, WW + 0.2, 0.6, CN + 0.2, CS - 0.2, R_C, C["roofw"], C["roof"])
    roof_fill(m, 0.6, EF - 0.2, CN + 0.2, CS - 0.2, R_C, C["roof2"], C["roof"])
    # 지붕 설비: 실외기, 점검구, 환기관, 모서리 등(스피커)
    for (u, w) in ((-2.6, -12.5), (-2.6, -10.6), (-2.6, 2.0), (-1.0, 6.6)):
        abox(m, u - 0.45, u + 0.45, R_C, R_C + 0.75, w - 0.5, w + 0.5, C["white"])
        tube(m, (u, R_C + 0.75, w), (u, R_C + 0.78, w), 0.3, C["dark"], seg=10)
    abox(m, -0.5, 0.9, R_C, R_C + 0.6, -6.0, -4.6, C["wall2"], top=C["steel"])
    for (u, w) in ((-3.8, -15.6), (-3.8, 8.6), (4.8, -15.9)):
        tube(m, (u, R_C, w), (u, R_C + 0.7, w), 0.07, C["steel"], seg=6)
    for w in (CS - 0.4, CN + 0.4):
        tube(m, (EF - 0.3, H_C, w), (EF - 0.3, H_C + 0.35, w), 0.04, C["steel"], seg=5, cap=False)
        tube(m, (EF - 0.35, H_C + 0.45, w), (EF - 0.1, H_C + 0.42, w), 0.17, C["wall2"], seg=10, r1=0.21)


# ── 지붕 위 '인천역' 글자 간판 ─────────────────────────────────────────────────
_s, _X, _H = 0.075, 0.44, 0.62          # 영문 획 굵기, 소문자 높이, 대문자 높이
LATIN = {   # 글자: (폭, [획 (a0, a1, t0, t1) 또는 ((a, t), (a, t), 굵기)])
    "I": (0.10, [(0.0, 0.1, 0.0, _H)]),
    "n": (0.30, [(0, _s, 0, _X), (0.30 - _s, 0.30, 0, _X - 0.07), (0, 0.27, _X - _s, _X), (0.22, 0.30, _X - 0.12, _X - 0.03)]),
    "c": (0.28, [(0, _s, 0.03, _X - 0.03), (0.03, 0.28, _X - _s, _X), (0.03, 0.28, 0, _s)]),
    "h": (0.30, [(0, _s, 0, _H), (0.30 - _s, 0.30, 0, _X - 0.07), (0, 0.27, _X - _s, _X), (0.22, 0.30, _X - 0.12, _X - 0.03)]),
    "e": (0.30, [(0, _s, 0.03, _X - 0.03), (0.03, 0.27, _X - _s, _X), (0.03, 0.30, 0, _s), (0, 0.30, 0.19, 0.19 + _s),
                 (0.30 - _s, 0.30, 0.19, _X - 0.04)]),
    "o": (0.30, [(0, _s, 0.03, _X - 0.03), (0.30 - _s, 0.30, 0.03, _X - 0.03), (0.03, 0.27, 0, _s), (0.03, 0.27, _X - _s, _X)]),
    "S": (0.32, [(0.03, 0.32, _H - _s, _H), (0, _s, 0.30, _H - 0.03), (0.03, 0.29, 0.28, 0.28 + _s), (0.32 - _s, 0.32, 0.03, 0.32),
                 (0, 0.29, 0, _s)]),
    "t": (0.20, [(0.05, 0.05 + _s, 0.03, 0.56), (0.0, 0.20, _X - _s, _X), (0.07, 0.20, 0, _s)]),
    "a": (0.30, [(0.30 - _s, 0.30, 0, _X - 0.03), (0.02, 0.27, _X - _s, _X), (0.03, 0.30, 0.2, 0.2 + _s), (0, _s, 0.03, 0.22),
                 (0.03, 0.30, 0, _s)]),
    "i": (0.10, [(0.0, 0.1, 0, _X), (0.0, 0.1, _X + 0.07, _X + 0.17)]),
    "仁": (0.50, [((0.20, 0.62), (0.02, 0.33), 0.08), (0.08, 0.08 + _s, 0.0, 0.42), (0.26, 0.48, 0.47, 0.47 + _s), (0.22, 0.50, 0.08, 0.08 + _s)]),
    "川": (0.50, [((0.07, 0.62), (0.02, 0.02), 0.08), (0.22, 0.22 + _s, 0.08, 0.56), (0.42, 0.42 + _s, 0.0, 0.62)]),
    "驛": (0.56, [(0.02, 0.02 + _s, 0.16, 0.62), (0.02, 0.24, 0.62 - _s, 0.62), (0.02, 0.22, 0.47, 0.47 + 0.05), (0.02, 0.22, 0.33, 0.33 + 0.05),
                 (0.18, 0.18 + 0.06, 0.04, 0.33), (0.02, 0.24, 0.16, 0.16 + 0.05), (0.29, 0.56, 0.62 - 0.06, 0.62), (0.29, 0.56, 0.47, 0.47 + 0.05),
                 (0.29, 0.29 + 0.05, 0.47, 0.62), (0.51, 0.56, 0.47, 0.62), (0.40, 0.45, 0.47, 0.62), (0.30, 0.55, 0.36, 0.36 + 0.05),
                 (0.28, 0.56, 0.24, 0.24 + 0.05), (0.40, 0.40 + 0.06, 0.0, 0.45), (0.30, 0.54, 0.12, 0.12 + 0.05)]),
}
SIGN_W0 = -3.45 + 3.875          # 간판 왼쪽 끝 w (본관 가운데에 맞춤, 폭 7.75 m)
def station_sign(m):
    us = EF + 0.62                                               # 기둥 중심 u (처마보다 앞)
    fr = Fr((us + 0.08, 0, SIGN_W0), (0, 0, -1), (1, 0, 0))     # a = SIGN_W0 - w
    W = 7.75
    for a in (1.275, 3.785, 6.495):                              # 세 기둥 (차양 위에서 간판 꼭대기까지)
        tube(m, fr.P(a, 3.40, -0.08), fr.P(a, 11.85, -0.08), 0.075, C["rail"], seg=8)
        fbox(m, fr, a - 0.16, a + 0.16, 3.40, 3.48, -0.24, 0.08, C["rail"])
        tube(m, fr.P(a, 11.6, -0.08), (EF - 3.2, R_C, SIGN_W0 - a), 0.05, C["rail"], seg=6, cap=False)   # 뒤로 버팀대
        tube(m, fr.P(a, 9.0, -0.08), (EF - 2.0, R_C, SIGN_W0 - a), 0.05, C["rail"], seg=6, cap=False)
        for t in (5.0, 6.5):                                      # 벽에 고정하는 쇠붙이
            fbox(m, fr, a - 0.05, a + 0.05, t, t + 0.1, -0.95, -0.08, C["rail"])
    for t in (9.70, 10.22, 10.90, 11.61, 8.28, 8.66):            # 가로 난간(글자 받침)
        tube(m, fr.P(-0.1, t, -0.12), fr.P(W + 0.1, t, -0.12), 0.035, C["rail"], seg=6)
    for a in (-0.1, W + 0.1):
        tube(m, fr.P(a, 8.2, -0.12), fr.P(a, 11.7, -0.12), 0.035, C["rail"], seg=6)
    B = C["blue"]; d0, d1 = -0.04, 0.16; y0 = 9.70
    def R(gl, a0, a1, t0, t1):                                   # 글자 상자 안 좌표 (왼쪽 아래 0,0)
        fprism(m, fr, [(gl + a0, y0 + t0), (gl + a1, y0 + t0), (gl + a1, y0 + t1), (gl + a0, y0 + t1)], d0, d1, B)
    def S(gl, p, q, wd):                                         # 비스듬한 획
        p, q = np.array(p, float), np.array(q, float); v = q - p; nrm = np.array([-v[1], v[0]]) / np.linalg.norm(v) * wd / 2
        pts = [p - nrm, q - nrm, q + nrm, p + nrm]
        fprism(m, fr, [(gl + x, y0 + y) for x, y in pts], d0, d1, B)
    # 인
    g = 0.0
    fring(m, fr, g + 0.60, y0 + 1.445, 0.58, 0.27, d0, d1, B)
    R(g, 1.46, 1.80, 0.57, 2.00); R(g, 0.14, 0.48, 0.0, 0.72); R(g, 0.14, 1.80, 0.0, 0.34)
    # 천
    g = 2.975
    R(g, 0.47, 0.73, 1.84, 2.05); R(g, 0.03, 1.16, 1.58, 1.86)
    S(g, (0.60, 1.62), (0.06, 0.80), 0.30); S(g, (0.60, 1.62), (1.13, 0.80), 0.30)
    R(g, 1.46, 1.80, 0.57, 2.03); R(g, 1.0, 1.47, 1.17, 1.47)
    R(g, 0.14, 0.48, 0.0, 0.72); R(g, 0.14, 1.80, 0.0, 0.34)
    # 역
    g = 5.95
    fring(m, fr, g + 0.57, y0 + 1.445, 0.58, 0.27, d0, d1, B)
    R(g, 1.46, 1.80, 0.88, 2.03); R(g, 1.08, 1.47, 1.49, 1.74); R(g, 1.08, 1.47, 1.03, 1.28)
    R(g, 0.14, 1.80, 0.50, 0.84); R(g, 1.46, 1.80, 0.0, 0.84)
    # 영문·한자 줄 (작은 글자 덩어리: Incheon Station 仁川驛)
    seq = []
    for word in ("Incheon", "Station", "仁川驛"):
        for ch in word: seq.append([ch, LATIN[ch][0], 0.13 if ord(ch) > 0x2e80 else 0.085])
        seq[-1][2] = 0.34
    k_ = W / (sum(c[1] + c[2] for c in seq) - seq[-1][2])           # 글줄을 간판 폭에 꼭 맞춰요
    a = 0.0; tb = 8.30
    for ch, wch, gap in seq:
        for st in LATIN[ch][1]:
            if len(st) == 4:
                a0, a1, t0, t1 = st
                fbox(m, fr, a + a0 * k_, a + a1 * k_, tb + t0, tb + t1, d0, d1 - 0.07, B, back=True)
            else:
                (pa, pt), (qa, qt), wd = st
                p_, q_ = np.array([a + pa * k_, tb + pt]), np.array([a + qa * k_, tb + qt]); v = q_ - p_
                nrm = np.array([-v[1], v[0]]) / np.linalg.norm(v) * wd / 2
                fprism(m, fr, [tuple(p_ - nrm), tuple(q_ - nrm), tuple(q_ + nrm), tuple(p_ + nrm)], d0, d1 - 0.07, B)
        a += (wch + gap) * k_


# ── 날개 건물 ──────────────────────────────────────────────────────────────
def wings(m):
    Hn, Ha, Hs = 4.15, 6.2, 3.95                                 # 벽 꼭대기(덮개 아래)
    # 북쪽 날개 앞면 a = CN - w
    fr = Fr((NWE, 0, CN), (0, 0, -1), (1, 0, 0)); Ln = CN - NN
    hn = [(3.05, 5.25, 1.30, 2.90), (8.40, 9.40, 0.0, 2.20)]
    fwall(m, fr, 0.0, Ln, 0.0, Hn, hn, seed=20)
    fbox(m, fr, 0.0, Ln, 0.0, 0.13, 0.0, 0.03, C["plinth"], bot=False)
    opening(m, fr, 3.05, 5.25, 1.30, 2.90, 0.15); fquad(m, fr, 3.05, 5.25, 1.30, 2.90, -0.15, C["dglass"])
    for k in range(1, 18):                                       # 쇠창살
        a = 3.05 + 2.2 * k / 18; fbox(m, fr, a - 0.02, a + 0.02, 1.30, 2.90, 0.0, 0.05, C["steel"], bot=False)
    for t in (1.35, 2.85): fbox(m, fr, 3.05, 5.25, t - 0.03, t + 0.03, 0.0, 0.06, C["steel"])
    fbox(m, fr, 2.98, 5.32, 1.22, 1.30, 0.0, 0.10, C["sill"])
    opening(m, fr, 8.40, 9.40, 0.0, 2.20, 0.10); fquad(m, fr, 8.40, 9.40, 0.0, 2.20, -0.10, C["door"])
    fbox(m, fr, 8.6, 9.2, 1.7, 1.95, -0.1, -0.07, C["steel"])
    pipe(m, NWE + 0.1, CN - 0.35, 0.0, Hn)
    # 북쪽 날개 뒤(승강장 쪽) a = w - NN
    fb = Fr((WW, 0, NN), (0, 0, 1), (-1, 0, 0))
    hb = [(1.6, 3.0, PL, 3.4), (4.8, 6.8, 2.1, 3.4), (8.0, 10.0, 2.1, 3.4)]
    fwall(m, fb, 0.0, Ln, 0.9, Hn, hb, seed=21)
    for a0, a1, t0, t1 in hb:
        opening(m, fb, a0, a1, t0, t1, 0.15); glazing(m, fb, a0, a1, t0, t1, -0.15, C["dglass"] if t0 < 2 else C["glass2"], cols=2)
    # 북쪽 끝(수인선 출입구 건물과 맞닿는 면) a = NWE - u
    fwall(m, Fr((NWE, 0, NN), (-1, 0, 0), (0, 0, -1)), 0.0, NWE - WW, 0.0, Hn, seed=22)
    coping_ring(m, WW, NWE, NN, CN, Hn, Hn + 0.17, C["coping"], sides="new")
    roof_fill(m, WW + 0.2, NWE - 0.2, NN + 0.2, CN, Hn - 0.3, C["roof"], C["roof2"])
    abox(m, -1.5, -0.4, Hn - 0.3, Hn + 0.45, -24.0, -23.0, C["white"]); abox(m, 0.6, 1.7, Hn - 0.3, Hn + 0.45, -24.0, -23.0, C["white"])

    # 남쪽 2층 부속 건물 a = SA_ - w
    fa = Fr((SWE, 0, SA_), (0, 0, -1), (1, 0, 0)); La = SA_ - CS
    ha = [(1.55, 2.95, 4.25, 5.45), (0.55, 1.35, 1.60, 2.20), (2.60, 3.70, 0.0, 2.25)]
    fwall(m, fa, 0.0, La, 0.0, Ha, ha, seed=23)
    fbox(m, fa, 0.0, La, 0.0, 0.13, 0.0, 0.03, C["plinth"], bot=False)
    for a0, a1, t0, t1 in ha[:2]:
        opening(m, fa, a0, a1, t0, t1, 0.16); glazing(m, fa, a0, a1, t0, t1, -0.16, C["glass2"], C["mull"], cols=2)
        fbox(m, fa, a0 - 0.05, a1 + 0.05, t0 - 0.08, t0, 0.0, 0.09, C["sill"])
    opening(m, fa, 2.60, 3.70, 0.0, 2.25, 0.12); glazing(m, fa, 2.60, 3.70, 0.0, 2.25, -0.12, C["dglass"], rows=[1.9])
    fbox(m, fa, 2.45, 3.85, 2.30, 2.40, 0.0, 0.7, C["canopy"])                              # 문 위 작은 차양
    pipe(m, SWE + 0.1, SA_ - 0.25, 0.0, Ha)
    fwall(m, Fr((WW, 0, CS), (0, 0, 1), (-1, 0, 0)), 0.0, La, 0.9, Ha, seed=24)
    fs2 = Fr((WW, 0, SA_), (1, 0, 0), (0, 0, 1))
    fwall(m, fs2, 0.0, SWE - WW, Hs, Ha, [(3.2, 4.6, 4.45, 5.45)], seed=25)
    opening(m, fs2, 3.2, 4.6, 4.45, 5.45, 0.15); glazing(m, fs2, 3.2, 4.6, 4.45, 5.45, -0.15, C["glass2"], C["mull"], cols=2)
    coping_ring(m, WW, SWE, CS, SA_, Ha, Ha + 0.2, C["beige"], sides="esw")
    roof_fill(m, WW + 0.2, SWE - 0.2, CS, SA_ - 0.2, Ha - 0.3, C["roof"], C["roof2"])

    # 남쪽 1층 날개 a = SS - w
    fsw = Fr((SWE, 0, SS), (0, 0, -1), (1, 0, 0)); Ls = SS - SA_
    hs = [(1.2, 2.8, 0.0, 2.45), (3.6, 6.0, 0.9, 2.45), (7.0, 8.6, 0.0, 2.45), (9.6, 12.4, 0.9, 2.45)]
    fwall(m, fsw, 0.0, Ls, 0.0, Hs, hs, seed=26)
    fbox(m, fsw, 0.0, Ls, 0.0, 0.13, 0.0, 0.03, C["plinth"], bot=False)
    for a0, a1, t0, t1 in hs:
        opening(m, fsw, a0, a1, t0, t1, 0.18, floor=C["plat"])
        if t0 == 0.0: glazing(m, fsw, a0, a1, t0, t1, -0.18, C["dglass"], cols=2, rows=[2.1])
        else:
            glazing(m, fsw, a0, a1, t0, t1, -0.18, C["glass2"], C["mull"], cols=3)
            fbox(m, fsw, a0 - 0.05, a1 + 0.05, t0 - 0.08, t0, 0.0, 0.08, C["sill"])
    fbox(m, fsw, 0.3, Ls - 0.3, 2.92, 3.10, 0.0, 0.95, C["canopy"], bot=C["soffit"])          # 앞 처마
    pipe(m, SWE + 0.1, SS - 0.2, 0.0, Hs); pipe(m, SWE + 0.1, SA_ + 0.3, 0.0, Hs)
    # 남쪽 끝 면 (남쪽 광장) a = u - WW
    fse = Fr((WW, 0, SS), (1, 0, 0), (0, 0, 1))
    fwall(m, fse, 0.0, SWE - WW, 0.0, Hs, [(3.0, 5.0, 1.0, 2.3)], seed=27)
    opening(m, fse, 3.0, 5.0, 1.0, 2.3, 0.16); glazing(m, fse, 3.0, 5.0, 1.0, 2.3, -0.16, C["glass2"], C["mull"], cols=2)
    fbox(m, fse, 0.0, SWE - WW, 0.0, 0.13, 0.0, 0.03, C["plinth"], bot=False)
    pipe(m, WW + 0.5, SS + 0.1, 0.0, Hs)
    # 남쪽 날개 뒤(승강장 쪽) a = w - SA_
    fwb = Fr((WW, 0, SA_), (0, 0, 1), (-1, 0, 0))
    hw = [(1.5, 5.5, PL, 3.3), (7.5, 9.0, PL, 3.3), (10.5, 12.5, 2.0, 3.3)]
    fwall(m, fwb, 0.0, Ls, 0.9, Hs, hw, seed=28)
    for a0, a1, t0, t1 in hw:
        opening(m, fwb, a0, a1, t0, t1, 0.18); glazing(m, fwb, a0, a1, t0, t1, -0.18, C["dglass"], cols=2)
    coping_ring(m, WW, SWE, SA_, SS, Hs, Hs + 0.16, C["coping"], sides="esw")
    roof_fill(m, WW + 0.2, SWE - 0.2, SA_, SS - 0.2, Hs - 0.3, C["roof"], C["roof2"])
    abox(m, -2.6, -1.4, Hs - 0.3, Hs + 0.5, 20.0, 21.0, C["white"]); abox(m, -2.6, -1.4, Hs - 0.3, Hs + 0.5, 24.5, 25.5, C["white"])


# ── 승강장·선로·지붕·전동차 ─────────────────────────────────────────────────
def platforms(m, rng):
    # 승강장 바닥 (뒤집힌 U 모양: 역 쪽 승강장 + 남쪽 끝 건널목 + 서쪽 섬식 승강장)
    def slab(u0, u1, w0, w1, faces):
        n = max(1, int((w1 - w0) / 4.0))
        for k in range(n):
            wa, wb = w0 + (w1 - w0) * k / n, w0 + (w1 - w0) * (k + 1) / n
            c = mix(C["plat"], C["plat2"], 0.5 * _soft(u0 * 2, wa * 2, 0.5))
            m.quad(np.array([u0, PL, wa]), np.array([u1, PL, wa]), np.array([u1, PL, wb]), np.array([u0, PL, wb]), c)
        if "w" in faces: abox(m, u0, u0 + 0.01, 0.0, PL, w0, w1, C["pface"], skip=("top", "bot", "xp", "zn", "zp"))
        if "e" in faces: abox(m, u1 - 0.01, u1, 0.0, PL, w0, w1, C["pface"], skip=("top", "bot", "xn", "zn", "zp"))
        if "n" in faces: abox(m, u0, u1, 0.0, PL, w0, w0 + 0.01, C["pface"], skip=("top", "bot", "xn", "xp", "zp"))
        if "s" in faces: abox(m, u0, u1, 0.0, PL, w1 - 0.01, w1, C["pface"], skip=("top", "bot", "xn", "xp", "zn"))
    slab(PA_W, WW, WN, 24.0, "w")                                 # 역 쪽 승강장(1·2번)
    slab(WW, -3.2, WN, NN, "e")                                   # 역 건물 북쪽: 수인선 건물 앞까지
    slab(PB_W, WW, 24.0, 31.0, "ws")                               # 남쪽 끝 건널목 (선로 끝을 건너요)
    slab(PB_W, PB_E, WN, 24.0, "we")                              # 서쪽 섬식 승강장(3번)
    # 가장자리 흰 선 + 노란 점자블록
    for u, sgn in ((PA_W, 1), (PB_E, -1)):
        abox(m, min(u, u + sgn * 0.12), max(u, u + sgn * 0.12), PL, PL + 0.02, WN, 24.0 - 0.0, C["edge"])
        uu = u + sgn * 0.75; abox(m, min(uu, uu + sgn * 0.3), max(uu, uu + sgn * 0.3), PL, PL + 0.025, WN, 23.0, C["tactile"])
    abox(m, PB_W, WW, PL, PL + 0.02, 24.0, 24.12, C["edge"])
    abox(m, PB_E + 0.6, PA_W - 0.6, PL, PL + 0.025, 24.75, 25.05, C["tactile"])
    # 바닥 판석 줄눈 (가로줄)
    for w in np.arange(WN + 1.5, 24.0, 3.0):
        for u0, u1 in ((PA_W + 1.2, WW - 0.2), (PB_W + 0.3, PB_E - 1.2)):
            abox(m, u0, u1, PL, PL + 0.008, w, w + 0.04, C["plat2"], skip=("bot",))

    # 선로 바닥 자갈
    n = 0
    for w in np.arange(WN, 23.0, 1.6):
        for u in np.arange(PB_E, PA_W - 0.01, 1.49):
            c = tone(mix(C["ballast"], C["ballast2"], rng.uniform(0, 1)), n, 0.06); n += 1
            m.quad(np.array([u, 0.14, w]), np.array([min(u + 1.49, PA_W), 0.14, w]),
                   np.array([min(u + 1.49, PA_W), 0.14, min(w + 1.6, 23.0)]), np.array([u, 0.14, min(w + 1.6, 23.0)]), c)
    abox(m, PB_E, PA_W, 0.0, 0.14, WN, WN + 0.01, C["ballast"], skip=("top", "bot", "xn", "xp", "zp"))
    abox(m, PB_E, PA_W, 0.0, 0.14, 22.99, 23.0, C["ballast"], skip=("top", "bot", "xn", "xp", "zn"))
    abox(m, PB_E, PA_W, 0.0, PL, 23.0, 24.0, C["pface"], skip=("bot", "xn", "xp", "zp"), top=C["plat2"])
    # 침목 + 레일 + 차막이
    WB = 20.4
    for uc in TRK:
        for w in np.arange(WN + 0.3, WB - 0.3, 0.62):
            abox(m, uc - 1.2, uc + 1.2, 0.14, 0.30, w - 0.12, w + 0.12, tone(C["sleeper"], int(w * 7), 0.05), skip=("bot",))
        for s in (-0.7175, 0.7175):
            abox(m, uc + s - 0.035, uc + s + 0.035, 0.30, 0.45, WN, WB + 0.4, C["railside"], top=C["railtop"], skip=("bot",))
        # 차막이: 두 기둥 + 완충기 + 가로보(빨강·흰 줄무늬 판) + 뒤로 버팀대
        for s in (-0.75, 0.75):
            abox(m, uc + s - 0.12, uc + s + 0.12, 0.30, 1.35, WB, WB + 0.3, C["dark"])
            tube(m, (uc + s, 1.0, WB), (uc + s, 1.0, WB - 0.45), 0.17, C["steel"], seg=10)
            tube(m, (uc + s, 1.0, WB - 0.45), (uc + s, 1.0, WB - 0.52), 0.24, C["dark"], seg=10)
            tube(m, (uc + s, 1.25, WB + 0.3), (uc + s, 0.3, WB + 2.0), 0.08, C["dark"], seg=6)
        abox(m, uc - 1.1, uc + 1.1, 1.05, 1.55, WB - 0.05, WB + 0.12, C["white"])
        for k in range(5):
            a = uc - 1.1 + 2.2 * (k + 0.25) / 5
            abox(m, a, a + 0.22, 1.05, 1.55, WB - 0.07, WB - 0.04, C["bstop"])

    # 승강장 안전문 (2026년 사진): 낮은 턱, 유리판, 기둥, 위 머리 상자
    for u, sgn in ((PA_W + 0.32, 1), (PB_E - 0.32, -1)):
        w = WN + 0.2
        while w < 19.0:
            w1 = min(w + 2.1, 19.0)
            abox(m, u - 0.06, u + 0.06, PL, PL + 0.12, w, w1, C["psdf"])
            m.quad(np.array([u, PL + 0.12, w + 0.05]), np.array([u, PL + 0.12, w1 - 0.05]), np.array([u, PL + 2.05, w1 - 0.05]),
                   np.array([u, PL + 2.05, w + 0.05]), tone(C["psdg"], int(w), 0.05))
            abox(m, u - 0.07, u + 0.07, PL, PL + 2.15, w1 - 0.06, w1 + 0.06, C["psdf"])
            w = w1
        abox(m, u - 0.06, u + 0.06, PL, PL + 2.15, WN + 0.14, WN + 0.26, C["psdf"])
        abox(m, u - 0.14, u + 0.14, PL + 2.05, PL + 2.42, WN + 0.2, 19.06, C["psdh"])
        abox(m, min(u - sgn * 0.15, u - sgn * 0.16), max(u - sgn * 0.15, u - sgn * 0.16), PL + 2.18, PL + 2.26, WN + 0.2, 19.06, C["cstripe"])

    # 서쪽 승강장(3번): 지붕 없음 → 가로등, 의자, 바깥쪽 난간
    for w in np.arange(WN + 4.0, 23.0, 9.0):
        tube(m, (-24.8, PL, w), (-24.8, PL + 4.6, w), 0.08, C["steel"], seg=8)
        abox(m, -25.6, -24.0, PL + 4.5, PL + 4.65, w - 0.18, w + 0.18, C["dark"], bot=C["white"])
    for w in np.arange(WN + 8.5, 20.0, 9.0):
        abox(m, -25.9, -25.5, PL + 0.38, PL + 0.45, w - 0.9, w + 0.9, C["wood"]); [abox(m, -25.86, -25.54, PL, PL + 0.38, w + e - 0.04, w + e + 0.04, C["dark"], skip=("bot",)) for e in (-0.7, 0.7)]
    for w in np.arange(WN, 31.0, 1.8):
        tube(m, (PB_W + 0.08, PL, w), (PB_W + 0.08, PL + 1.1, w), 0.03, C["alu"], seg=5, cap=False)
    tube(m, (PB_W + 0.08, PL + 1.1, WN), (PB_W + 0.08, PL + 1.1, 31.0), 0.035, C["alu"], seg=6)
    tube(m, (PB_W + 0.08, PL + 0.55, WN), (PB_W + 0.08, PL + 0.55, 31.0), 0.025, C["alu"], seg=5)


def platform_roof(m):
    """역 쪽 승강장 지붕: 가운데 둥근 기둥 한 줄 + 들보 + 얕은 박공 지붕(위는 흰 금속, 밑은 회색 골판)."""
    uc, ue0, ue1 = -9.2, -13.75, WW
    yr, ye0, ye1 = 5.18, 4.88, 4.90          # 지붕 윗면 높이: 용마루·서쪽 처마·동쪽 처마
    w0, w1 = WN + 0.3, 30.6
    def ytop(u): return yr + (ye0 - yr) * (uc - u) / (uc - ue0) if u < uc else yr + (ye1 - yr) * (u - uc) / (ue1 - uc)
    for w in np.linspace(w0 + 2.2, w1 - 4.6, 10):
        tube(m, (uc, PL, w), (uc, ytop(uc) - 0.55, w), 0.26, C["column"], seg=12)
        tube(m, (uc, PL, w), (uc, PL + 0.25, w), 0.32, C["cbeam"], seg=12)
        abox(m, uc - 0.3, uc + 0.3, ytop(uc) - 0.6, ytop(uc) - 0.45, w - 0.3, w + 0.3, C["cbeam"])
        m.beam((ue0 + 0.15, ytop(ue0) - 0.34, w), (uc, ytop(uc) - 0.36, w), 0.2, 0.32, C["cbeam"])
        m.beam((uc, ytop(uc) - 0.36, w), (ue1 - 0.05, ytop(ue1) - 0.34, w), 0.2, 0.32, C["cbeam"])
        abox(m, -12.9, -11.9, ytop(-12.4) - 0.9, ytop(-12.4) - 0.6, w + 3.0, w + 3.1, C["dark"])           # 매달린 안내판
        abox(m, -12.88, -11.92, ytop(-12.4) - 0.88, ytop(-12.4) - 0.62, w + 3.1, w + 3.11, C["yellow"])
    for u in (-12.6, -11.0, -7.4, -5.8):                         # 도리
        m.beam((u, ytop(u) - 0.2, w0), (u, ytop(u) - 0.2, w1), 0.1, 0.18, C["cbeam"])
    n = 12
    for k in range(n):
        wa, wb = w0 + (w1 - w0) * k / n, w0 + (w1 - w0) * (k + 1) / n
        for ua, ub in ((ue0, uc), (uc, ue1)):
            m.quad(np.array([ua, ytop(ua), wa]), np.array([ub, ytop(ub), wa]), np.array([ub, ytop(ub), wb]), np.array([ua, ytop(ua), wb]),
                   tone(C["cwhite"], k, 0.03))
            m.quad(np.array([ua, ytop(ua) - 0.12, wa]), np.array([ua, ytop(ua) - 0.12, wb]), np.array([ub, ytop(ub) - 0.12, wb]),
                   np.array([ub, ytop(ub) - 0.12, wa]), C["cunder"])
    for w in np.arange(w0 + 0.8, w1, 1.6):                       # 지붕 골(세로 줄)
        for ua, ub in ((ue0 + 0.05, uc), (uc, ue1 - 0.05)):
            m.quad(np.array([ua, ytop(ua) + 0.012, w]), np.array([ub, ytop(ub) + 0.012, w]),
                   np.array([ub, ytop(ub) + 0.012, w + 0.06]), np.array([ua, ytop(ua) + 0.012, w + 0.06]), C["psdf"])
    # 처마 끝 흰 판(서쪽) + 양 끝 박공 판
    abox(m, ue0 - 0.08, ue0, ye0 - 0.45, ye0 + 0.02, w0, w1, C["cwhite"], bot=C["cwhite"])
    for wa, wb in ((w0, NN), (CN, CS), (SA_, w1)):                    # 동쪽 처마 판 (날개 지붕 위로 보이는 곳)
        abox(m, ue1, ue1 + 0.07, ye1 - 0.32, ye1 + 0.02, wa, wb, C["cwhite"], bot=C["cwhite"])
    for w, sgn in ((w0, -1), (w1, 1)):
        m.quad(np.array([ue0, ye0 - 0.45, w]), np.array([uc, yr - 0.47, w]), np.array([uc, yr + 0.02, w]), np.array([ue0, ye0 + 0.02, w]), C["cwhite"])
        m.quad(np.array([uc, yr - 0.47, w]), np.array([ue1, ye1 - 0.45, w]), np.array([ue1, ye1 + 0.02, w]), np.array([uc, yr + 0.02, w]), C["cwhite"])
    # 승강장 위 의자·휴지통
    for w in np.arange(WN + 6.0, 20.0, 11.0):
        for k in range(3): abox(m, -10.62 + k * 0.17, -10.48 + k * 0.17, PL + 0.40, PL + 0.45, w - 1.0, w + 1.0, C["wood"])      # 긴 의자: 나무 널 셋과 쇠다리
        for e in (-0.8, 0.0, 0.8): abox(m, -10.58, -10.2, PL, PL + 0.40, w + e - 0.04, w + e + 0.04, C["dark"], skip=("bot",))
        abox(m, -8.2, -7.8, PL, PL + 0.85, w + 2.0, w + 2.4, C["steel"])


def catenary(m):
    """전차선 기둥(서쪽 승강장 위) + 선로 위로 뻗은 팔 + 전차선."""
    um = PB_E - 0.55
    for w in (13.0, -9.0, -31.0):
        abox(m, um - 0.14, um + 0.14, PL, PL + 6.4, w - 0.14, w + 0.14, C["steel"])
        tube(m, (um, PL + 6.0, w), (TRK[0] + 0.4, PL + 6.0, w), 0.06, C["steel"], seg=6)
        tube(m, (um, PL + 4.9, w), (TRK[0] + 1.0, PL + 5.95, w), 0.045, C["steel"], seg=6)
        for uc in TRK:
            tube(m, (uc, PL + 6.0, w), (uc, 5.35, w), 0.025, C["steel"], seg=4)
            abox(m, uc - 0.25, uc + 0.25, 5.3, 5.36, w - 0.04, w + 0.04, C["dark"])
    for uc in TRK:
        tube(m, (uc, 5.32, WN), (uc, 5.32, 15.0), 0.03, C["dark"], seg=4, cap=False)
        tube(m, (uc, 6.3, WN), (uc, 6.3, 13.0), 0.025, C["dark"], seg=4, cap=False)


def car(m, uc, wf, wr, cab_f=False, cab_r=False, panto=False):
    """전동차 한 칸: 앞 끝 wf, 뒤 끝 wr(북쪽). 양 끝은 앞머리(cab) 이거나 다음 칸과 잇는 통로 벽이에요."""
    hw = 1.56; yb, ys, yr_, yt = 1.05, 3.45, 3.85, 3.92; L = wf - wr
    sec = [(-hw, yb), (hw, yb), (hw, ys), (hw - 0.32, yr_), (-hw + 0.32, yr_), (-hw, ys)]
    P = lambda du, y, w: np.array([uc + du, y, w])
    cols = [C["bogie"], C["car"], C["car2"], C["croof"], C["car2"], C["car"]]
    for k in range(len(sec)):
        a, b = sec[k], sec[(k + 1) % len(sec)]
        m.quad(P(*a, wr), P(*b, wr), P(*b, wf), P(*a, wf), cols[k])
    for w, cc in ((wf, C["car"]), (wr, C["car2"])):
        for k in range(1, len(sec) - 1):
            q = [P(*sec[0], w), P(*sec[k], w), P(*sec[k + 1], w)]; m.tri(*(q if w == wf else q[::-1]), cc)
    abox(m, uc - 1.2, uc + 1.2, 0.55, yb, wr + 3.5, wf - 3.5, C["bogie"])            # 바닥 밑 기기
    for wb in (wr + 2.5, wf - 2.5):                          # 대차 + 바퀴
        abox(m, uc - 1.05, uc + 1.05, 0.42, 0.95, wb - 1.3, wb + 1.3, C["bogie"])
        for dw in (-0.95, 0.95):
            for s in (-0.72, 0.72): tube(m, (uc + s - 0.06, 0.88, wb + dw), (uc + s + 0.06, 0.88, wb + dw), 0.43, C["dark"], seg=10)
    # 옆면: 창 띠, 출입문 4개, 파란 띠, 문 위 빨간 표시
    for side in (-1, 1):
        fr = Fr((uc + side * (hw + 0.012), 0, wr if side > 0 else wf), (0, 0, 1 if side > 0 else -1), (side, 0, 0))
        doors = [L * f for f in (0.12, 0.37, 0.63, 0.88)]
        for dcen in doors:
            fquad(m, fr, dcen - 0.65, dcen + 0.65, 1.12, 3.0, 0.0, C["car2"])
            fquad(m, fr, dcen - 0.55, dcen - 0.05, 1.95, 2.8, 0.006, C["cwin"]); fquad(m, fr, dcen + 0.05, dcen + 0.55, 1.95, 2.8, 0.006, C["cwin"])
            fquad(m, fr, dcen - 0.5, dcen + 0.5, 3.08, 3.3, 0.0, C["cred"])
        spans = [(0.4, doors[0] - 0.85)] + [(doors[k] + 0.85, doors[k + 1] - 0.85) for k in range(3)] + [(doors[3] + 0.85, L - 0.4)]
        for s0, s1 in spans:
            fquad(m, fr, s0, s1, 2.05, 2.9, 0.0, C["cwin"])
            for p in np.arange(s0 + 1.3, s1 - 0.3, 1.3): fquad(m, fr, p - 0.05, p + 0.05, 2.05, 2.9, 0.004, C["car"])
            fquad(m, fr, s0, s1, 1.82, 1.96, 0.0, C["cstripe"])
    for w in (wr + 5.0, wf - 5.0): abox(m, uc - 0.9, uc + 0.9, yr_, yr_ + 0.35, w - 1.4, w + 1.4, C["psdh"])      # 지붕 냉방기
    if panto:                                                # 집전장치
        wp = wf - 10.0
        abox(m, uc - 0.5, uc + 0.5, yr_, yr_ + 0.25, wp - 0.8, wp + 0.8, C["dark"])
        tube(m, (uc, yr_ + 0.25, wp - 0.6), (uc, 4.75, wp + 0.4), 0.04, C["dark"], seg=5)
        tube(m, (uc, 4.75, wp + 0.4), (uc, 5.27, wp - 0.2), 0.035, C["dark"], seg=5)
        abox(m, uc - 0.8, uc + 0.8, 5.25, 5.3, wp - 0.25, wp - 0.15, C["dark"])
    # 앞머리: 큰 앞창, 행선 표시, 빨간 판, 파란 띠, 앞등 · 통로 벽: 이음 문과 주름 통로
    for w, sg, cab in ((wf, 1, cab_f), (wr, -1, cab_r)):
        ff = Fr((uc - hw * sg, 0, w + 0.012 * sg), (sg, 0, 0), (0, 0, sg))
        if not cab:
            fquad(m, ff, 0.12, 3.0, 1.82, 1.96, 0.0, C["cstripe"]); fquad(m, ff, 1.06, 2.06, 1.12, 3.1, 0.004, C["car"]); fquad(m, ff, 1.2, 1.92, 1.95, 2.85, 0.008, C["cwin"])
            abox(m, uc - 0.62, uc + 0.62, 1.1, 3.2, *sorted((w, w + 0.3 * sg)), C["bogie"]); continue
        fquad(m, ff, 0.25, 1.48, 2.3, 3.25, 0.0, C["cwin"]); fquad(m, ff, 1.64, 2.87, 2.3, 3.25, 0.0, C["cwin"])
        fquad(m, ff, 0.35, 2.77, 3.36, 3.66, 0.0, C["dark"]); fquad(m, ff, 1.2, 1.9, 3.43, 3.58, 0.004, C["orange"])
        fquad(m, ff, 0.12, 3.0, 1.32, 2.08, 0.0, C["cred"]); fquad(m, ff, 0.12, 3.0, 2.1, 2.24, 0.0, C["cstripe"])
        fquad(m, ff, 1.15, 1.97, 1.68, 1.8, 0.004, C["white"])
        for a in (0.45, 2.67):
            tube(m, ff.P(a, 1.55, 0.0), ff.P(a, 1.55, 0.05), 0.12, C["white"], seg=10)
        abox(m, uc - 0.3, uc + 0.3, 0.75, 1.1, *sorted((w, w + 0.5 * sg)), C["dark"])


CAR_L, CAR_GAP, TRAIN_W, TRAIN_N = 19.5, 0.6, 18.6, 2         # 한 칸 길이·틈, 앞머리 자리, 역 모형 안에 두는 칸 수(그 뒤는 둘레 동네의 station_north.py 가 이어 그려요)
def train(m, alone=False):
    """1호선 전동차(스테인리스 몸체, 파란 띠, 출입문 위 빨간 표시, 앞머리 빨간 판): 여덟 칸 가운데 앞 두 칸."""
    for k in range(TRAIN_N):
        wf = TRAIN_W - k * (CAR_L + CAR_GAP); car(m, TRK[0], wf, wf - CAR_L, cab_f=k == 0, cab_r=alone and k == TRAIN_N - 1, panto=k == 1)


# ── 광장: 돌 기관차 조형물 ─────────────────────────────────────────────────
def locomotive(m, rng):
    """'한국철도 탄생역' 돌 기관차(모갈 1호 모양). 앞(굴뚝)이 북쪽, 운전실이 남쪽이에요."""
    uc, wc = 11.0, -11.8
    u0, u1, w0, w1 = uc - 2.1, uc + 2.1, wc - 4.1, wc + 4.1
    # 쇠틀 화단 + 자갈 + 물결무늬 쇠울타리
    for (a, b, c, d) in ((u0, u1, w0, w0 + 0.08), (u0, u1, w1 - 0.08, w1), (u0, u0 + 0.08, w0, w1), (u1 - 0.08, u1, w0, w1)):
        abox(m, a, b, 0.0, 0.40, c, d, C["frame"])
    k = 0
    for u in np.arange(u0 + 0.08, u1 - 0.08, 0.42):
        for w in np.arange(w0 + 0.08, w1 - 0.08, 0.42):
            ua, wa = min(u + 0.42, u1 - 0.08), min(w + 0.42, w1 - 0.08)
            m.quad(np.array([u, 0.30, w]), np.array([ua, 0.30, w]), np.array([ua, 0.30, wa]), np.array([u, 0.30, wa]),
                   tone(C["gravel"], k, 0.16)); k += 1
    ring = [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
    for j in range(4):
        p, q = np.array(ring[j]), np.array(ring[(j + 1) % 4]); L = np.linalg.norm(q - p); dv = (q - p) / L
        nseg = int(L / 0.25)
        for hgt in (0.62, 0.82):
            for s in range(nseg):
                t0, t1 = s / nseg * L, (s + 1) / nseg * L
                y0_ = hgt + 0.07 * np.sin(t0 / 0.9 * 2 * np.pi + hgt * 9); y1_ = hgt + 0.07 * np.sin(t1 / 0.9 * 2 * np.pi + hgt * 9)
                a, b = p + dv * t0, p + dv * t1
                m.quad(np.array([a[0], y0_ - 0.025, a[1]]), np.array([b[0], y1_ - 0.025, b[1]]),
                       np.array([b[0], y1_ + 0.025, b[1]]), np.array([a[0], y0_ + 0.025, a[1]]), C["frame"])
        for t in np.arange(0.0, L + 0.01, 2.05):
            a = p + dv * t; tube(m, (a[0], 0.4, a[1]), (a[0], 0.95, a[1]), 0.03, C["frame"], seg=5)
    # 돌 받침
    G, G2 = C["granite"], C["granite2"]
    abox(m, uc - 0.85, uc + 0.85, 0.30, 0.62, wc - 3.15, wc + 3.15, G2)
    wf, wr = wc - 2.95, wc + 2.95                                 # 앞(북), 뒤(남)
    hu = 0.62                                                    # 몸 반폭
    # 바퀴 (큰 바퀴 셋 + 앞 작은 바퀴), 양쪽
    for (w, r) in ((wf + 1.85, 0.46), (wf + 3.0, 0.46), (wf + 4.15, 0.46), (wf + 0.5, 0.30)):
        for s in (-1, 1):
            tube(m, (uc + s * 0.5, 0.62 + r, w), (uc + s * 0.66, 0.62 + r, w), r, G, seg=16)
            tube(m, (uc + s * 0.66, 0.62 + r, w), (uc + s * 0.70, 0.62 + r, w), r * 0.32, G2, seg=10)
    for s in (-1, 1):                                            # 연결봉 + 실린더
        abox(m, uc + s * 0.72 - 0.03, uc + s * 0.72 + 0.03, 1.02, 1.12, wf + 1.85, wf + 4.15, G2)
        abox(m, min(uc + s * 0.5, uc + s * 0.78), max(uc + s * 0.5, uc + s * 0.78), 1.05, 1.45, wf + 0.35, wf + 1.15, G)
    abox(m, uc - hu, uc + hu, 0.85, 1.5, wf + 0.2, wr - 0.1, G2)                 # 틀
    abox(m, uc - 0.75, uc + 0.75, 1.5, 1.62, wf, wr, G)                          # 발판
    abox(m, uc - 0.85, uc + 0.85, 1.2, 1.6, wf - 0.2, wf, G2)                     # 앞 완충 보
    for s in (-0.55, 0.55):
        tube(m, (uc + s, 1.4, wf - 0.2), (uc + s, 1.4, wf - 0.42), 0.09, G, seg=8)
    # 보일러(눕힌 원통) + 연기실 + 굴뚝 + 증기돔·모래돔
    tube(m, (uc, 2.15, wf + 0.05), (uc, 2.15, wr - 1.7), 0.5, G, seg=18, capcol=G2)
    tube(m, (uc, 2.15, wf + 0.05), (uc, 2.15, wf + 0.75), 0.54, G2, seg=18)
    tube(m, (uc, 2.15, wf - 0.02), (uc, 2.15, wf + 0.05), 0.3, G, seg=14)
    tube(m, (uc, 2.55, wf + 0.42), (uc, 3.25, wf + 0.42), 0.17, G, seg=12, r1=0.2)
    tube(m, (uc, 3.25, wf + 0.42), (uc, 3.38, wf + 0.42), 0.25, G2, seg=12)
    for w in (wf + 1.75, wf + 2.85):
        tube(m, (uc, 2.5, w), (uc, 2.85, w), 0.26, G, seg=12, r1=0.2)
        tube(m, (uc, 2.85, w), (uc, 2.93, w), 0.2, G, seg=12, r1=0.08)
    # 물탱크(옆, 글자 판) + 운전실(아치 창) + 지붕
    for s in (-1, 1):
        abox(m, min(uc + s * 0.42, uc + s * 0.78), max(uc + s * 0.42, uc + s * 0.78), 1.62, 2.5, wf + 1.55, wr - 1.75, G)
        fr = Fr((uc + s * 0.78, 0, wf + 1.55 if s > 0 else wr - 1.75), (0, 0, 1 if s > 0 else -1), (s, 0, 0))
        fbox(m, fr, 0.15, 2.45, 1.78, 2.32, 0.0, 0.02, G2, bot=False)                                   # 글자 판
        for t in (2.42, 1.7):
            for a in np.arange(0.1, wr - 1.75 - wf - 1.55, 0.22):
                fbox(m, fr, a, a + 0.06, t, t + 0.06, 0.0, 0.035, G2, bot=False)                       # 리벳
    abox(m, uc - 0.78, uc + 0.78, 1.62, 3.05, wr - 1.75, wr, G)
    abox(m, uc - 0.9, uc + 0.9, 3.05, 3.17, wr - 1.95, wr + 0.12, G2)
    for s in (-1, 1):
        fr = Fr((uc + s * 0.78, 0, wr - 1.75 if s > 0 else wr), (0, 0, 1 if s > 0 else -1), (s, 0, 0))
        for a0 in (0.2, 1.0):
            fquad(m, fr, a0, a0 + 0.55, 2.05, 2.8, 0.01, G2)
            fprism(m, fr, [(a0 + 0.275 + 0.275 * np.cos(t), 2.8 + 0.2 * np.sin(t)) for t in np.linspace(0, np.pi, 7)], 0.0, 0.01, G2)
    fr = Fr((uc + 0.78, 0, wr + 0.01), (-1, 0, 0), (0, 0, 1))
    fquad(m, fr, 0.35, 1.21, 2.0, 2.75, 0.0, G2)


# ── 광장(지도 방향) ────────────────────────────────────────────────────────
PLAZA = [(-1.6, -28.2), (6.3, -28.1), (8.9, -27.9), (9.6, -37.3), (17.5, -36.7), (24.0, -37.0), (26.0, -35.0),
         (26.0, 18.0), (25.2, 24.5), (22.0, 31.0), (16.5, 36.5), (9.0, 39.8), (-3.0, 40.6), (-9.0, 39.2),
         (-10.2, 35.5), (-10.0, 31.0), (-8.4, 28.3)]


def earclip(poly):
    P = [np.array(p, float) for p in poly]; idx = list(range(len(P))); out = []
    area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    sgn = 1 if area > 0 else -1
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if cross(P[i0], P[i1], P[i2]) * sgn <= 1e-9: continue
            if any(cross(P[i0], P[i1], P[j]) * sgn > 0 and cross(P[i1], P[i2], P[j]) * sgn > 0 and cross(P[i2], P[i0], P[j]) * sgn > 0
                   for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); break
    out.append(tuple(idx)); return out


def wbox(m, x, z, y0, sx, h, sz, col, top=None):
    """지도 방향(동·남)에 맞춘 상자를 건물 축 좌표에 놓아요."""
    u, w = to_local(x, z); m.box((u, y0, w), (sx, h, sz), col, yaw=ANG, top=top)


def wtree(m, x, z, rng, **kw):
    u, w = to_local(x, z); tree(m, u, w, rng, **kw)


def plaza(m, rng):
    loc = [to_local(*p) for p in PLAZA]
    def pcol(p):
        x, z = to_world(*p); return mix(C["pave"], C["pave2"], 0.85 * _soft(x, z, 0.4))
    def sub(a, b, c, depth=0):
        L = max(np.linalg.norm(np.subtract(a, b)), np.linalg.norm(np.subtract(b, c)), np.linalg.norm(np.subtract(c, a)))
        if L > 3.0 and depth < 9:
            ab, bc, ca = tuple((np.add(a, b)) / 2), tuple((np.add(b, c)) / 2), tuple((np.add(c, a)) / 2)
            for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)): sub(*t, depth=depth + 1)
            return
        i0 = len(m.p); m.p += [np.array([q[0], 0.06, q[1]]) for q in (a, b, c)]
        m.c += [pcol(q) for q in (a, b, c)]; m.i += [i0, i0 + 1, i0 + 2]
    for a, b, c in earclip(loc): sub(loc[a], loc[b], loc[c])
    # 역 앞 밝은 화강석 띠 (출입구 앞)
    for u0, w0_, w1_ in ((EF, CN, CS), (NWE, NN + 0.2, CN), (SWE, CS, SS - 0.2)):
        abox(m, u0, u0 + 2.2, 0.06, 0.088, w0_, w1_, C["strip"], skip=("bot",))
    # 바깥 가장자리 돌 경계석 (건물 쪽 변은 빼요)
    for k in range(4, len(PLAZA) - 1):                            # 4→5 … 15→16 (수인선 건물·역 건물에 닿는 변은 빼요)
        p, q = np.array(to_local(*PLAZA[k])), np.array(to_local(*PLAZA[k + 1]))
        d = (q - p) / np.linalg.norm(q - p); n = np.array([d[1], -d[0]]) * 0.18
        for s in (1, -1):
            m.quad(np.array([p[0] + n[0] * s, 0.0, p[1] + n[1] * s]), np.array([q[0] + n[0] * s, 0.0, q[1] + n[1] * s]),
                   np.array([q[0] + n[0] * s, 0.14, q[1] + n[1] * s]), np.array([p[0] + n[0] * s, 0.14, p[1] + n[1] * s]), C["curb"])
        m.quad(np.array([p[0] + n[0], 0.14, p[1] + n[1]]), np.array([q[0] + n[0], 0.14, q[1] + n[1]]),
               np.array([q[0] - n[0], 0.14, q[1] - n[1]]), np.array([p[0] - n[0], 0.14, p[1] - n[1]]), tone(C["curb"], k, 0.06))
    # 정문 앞 회색으로 덧씌운 포장 자리 (사진 c10: 파란 선 오른쪽, 기관차 울타리 앞까지)
    abox(m, EF + 2.2, EF + 4.7, 0.06, 0.084, -7.4, -3.75, C["patch"], skip=("bot",))
    # 정문으로 이어지는 파란 안내선
    abox(m, EF + 1.35, 20.0, 0.06, 0.102, -3.45 - 0.25, -3.45 + 0.25, C["lineb"], skip=("bot",))
    # 북쪽 날개 앞 쇠난간 + 안내판
    ur = NWE + 1.25
    for w in np.arange(-19.6, NN + 0.1, -0.13):
        tube(m, (ur, 0.06, w), (ur, 1.05, w), 0.018, C["frame"], seg=4, cap=False)
    for y in (1.05, 0.15):
        abox(m, ur - 0.03, ur + 0.03, y - 0.03, y + 0.03, NN + 0.05, -19.6, C["frame"])
    for w in (-19.6, NN + 0.05):
        abox(m, NWE, ur, 1.02, 1.08, w - 0.03, w + 0.03, C["frame"])
    abox(m, NWE + 0.6, NWE + 0.75, 0.06, 2.0, -18.7, -18.0, C["char"])
    abox(m, NWE + 0.75, NWE + 0.77, 0.5, 1.85, -18.62, -18.08, C["white"])
    # 버스 정류장 (인천역(차이나타운), 도로 쪽을 봐요)
    bx, bz = 24.0, -12.0
    for dz in (-3.0, 0.0, 3.0):
        wbox(m, bx - 0.55, bz + dz, 0.06, 0.12, 2.6, 0.12, C["steel"])
    wbox(m, bx - 0.1, bz, 2.66, 1.9, 0.14, 6.8, C["psdh"], top=C["white"])
    wbox(m, bx - 0.62, bz, 0.35, 0.04, 2.2, 6.0, C["psdg"])
    wbox(m, bx - 0.25, bz + 1.0, 0.06, 0.45, 0.45, 2.8, C["wood"])
    wbox(m, bx - 0.55, bz - 3.6, 0.06, 0.25, 2.5, 0.6, C["sblue"])
    # 볼라드 (도로 쪽 가장자리)
    for z in np.arange(-33.5, 17.5, 1.7):
        if -16.5 < z < -7.5: continue
        u, w = to_local(25.45, z); tube(m, (u, 0.06, w), (u, 0.85, w), 0.11, C["curb"], seg=8, capcol=C["granite2"])
    # 가로등
    for (x, z) in ((19.5, -21.0), (20.0, 5.5), (13.5, 27.0), (1.5, 38.5), (19.0, -34.5)):
        u, w = to_local(x, z)
        tube(m, (u, 0.06, w), (u, 7.2, w), 0.1, C["steel"], seg=8, r1=0.07)
        tube(m, (u, 7.1, w), (u - 0.9, 7.25, w), 0.05, C["steel"], seg=6)
        abox(m, u - 1.35, u - 0.65, 7.1, 7.3, w - 0.2, w + 0.2, C["dark"], bot=C["white"])
    # 나무: 북동쪽 큰 느티나무, 남쪽 부속 건물 앞, 남쪽 광장 둥근 화단, 남동쪽 화단, 도로 쪽 가로수
    wtree(m, 15.5, -32.0, rng, kind="round", h=9.5, y0=0.06)
    wtree(m, 22.3, -33.4, rng, kind="dark", h=7.0, y0=0.06)
    wtree(m, 7.3, 14.7, rng, kind="round", h=7.5, y0=0.06)
    wtree(m, 24.6, -24.5, rng, kind="round", h=7.0, y0=0.06)
    wtree(m, 24.6, 9.0, rng, kind="round", h=7.0, y0=0.06)
    for (x, z) in ((7.3, 14.7), (24.6, -24.5), (24.6, 9.0), (15.5, -32.0), (22.3, -33.4)):     # 나무 밑 받침 틀
        wbox(m, x, z, 0.06, 1.6, 0.08, 1.6, C["frame"], top=C["soil"])
    cx, cz, r = 6.6, 35.4, 3.0                                   # 둥근 화단
    a = np.linspace(0, 2 * np.pi, 29)
    for k in range(28):
        p0 = to_local(cx + r * np.cos(a[k]), cz + r * np.sin(a[k])); p1 = to_local(cx + r * np.cos(a[k + 1]), cz + r * np.sin(a[k + 1]))
        q0 = to_local(cx + (r - 0.3) * np.cos(a[k]), cz + (r - 0.3) * np.sin(a[k])); q1 = to_local(cx + (r - 0.3) * np.cos(a[k + 1]), cz + (r - 0.3) * np.sin(a[k + 1]))
        m.quad(np.array([p0[0], 0.06, p0[1]]), np.array([p1[0], 0.06, p1[1]]), np.array([p1[0], 0.5, p1[1]]), np.array([p0[0], 0.5, p0[1]]), C["granite"])
        m.quad(np.array([p0[0], 0.5, p0[1]]), np.array([p1[0], 0.5, p1[1]]), np.array([q1[0], 0.5, q1[1]]), np.array([q0[0], 0.5, q0[1]]), C["curb"])
        cc = to_local(cx, cz); m.tri(np.array([cc[0], 0.42, cc[1]]), np.array([q0[0], 0.42, q0[1]]), np.array([q1[0], 0.42, q1[1]]), C["lawn"])
    wtree(m, cx, cz, rng, kind="round", h=6.5, y0=0.42)
    for k in range(5):
        aa = rng.uniform(0, 2 * np.pi); u, w = to_local(cx + np.cos(aa) * 1.9, cz + np.sin(aa) * 1.9)
        blob(m, u, 0.85, w, 0.6, SHRUB[k % 3], seg=6)
    for (x, z, sx, sz) in ((17.5, 27.0, 5.0, 3.0), (21.4, 20.5, 3.0, 5.0)):               # 남동쪽 화단
        wbox(m, x, z, 0.06, sx, 0.45, sz, C["granite"], top=C["soil"])
        wtree(m, x, z, rng, kind="round", h=6.0, y0=0.5)
        for k in range(4):
            u, w = to_local(x + rng.uniform(-sx / 2 + 0.5, sx / 2 - 0.5), z + rng.uniform(-sz / 2 + 0.5, sz / 2 - 0.5))
            blob(m, u, 0.85, w, 0.55, SHRUB[k % 3], seg=6)
    # 의자
    for (x, z) in ((10.5, 17.0), (3.0, 32.0), (11.0, 33.0)):
        wbox(m, x, z, 0.06, 1.8, 0.42, 0.5, C["wood"], top=tone(C["wood"], 2, 0.1))
    # 역 앞 자전거 (편의점 앞)
    u, w = EF + 1.6, CS - 7.0
    for dw in (-0.5, 0.5):
        tube(m, (u - 0.03, 0.4, w + dw), (u + 0.03, 0.4, w + dw), 0.34, C["orange"], seg=10, cap=False)
    tube(m, (u, 0.4, w - 0.5), (u, 0.85, w + 0.1), 0.03, C["orange"], seg=4); tube(m, (u, 0.85, w + 0.1), (u, 0.4, w + 0.5), 0.03, C["orange"], seg=4)
    tube(m, (u, 0.85, w + 0.1), (u, 0.95, w - 0.4), 0.03, C["orange"], seg=4)


SUN = np.array([-90.0, 130.0, 95.0]) / np.linalg.norm([-90.0, 130.0, 95.0])   # landmarks-3d.js 의 SUN_DIRECTION 과 같은 값


def save_sunward(m, path, name):
    """glbkit.save_small 로 저장하되, 굽기(bake.py)가 끝난 뒤 삼각형마다 감은 방향을 해 쪽으로 맞춥니다.
    glbkit 모양들은 감은 방향이 섞여 있어(상자 윗면이 아래를 보는 등) 게임이 계산한 법선이 바닥·지붕에서 아래를 봐요.
    그러면 그림자 지도의 '법선 쪽 밀기(normalBias)'가 표면 안쪽으로 밀려 넓은 광장·지붕에 빗금 무늬(그림자 여드름)가 생겨요.
    면은 양면 재질 + 면마다 평평한 음영이라 겉모습은 그대로이고, 굽기 결과(그늘 색)도 바꾸지 않습니다.
    glbkit.py 는 고치지 않고, 이 스크립트 안에서만 bake 함수를 잠깐 감쌉니다."""
    import bake as bake_mod
    orig = bake_mod.bake
    def bake_sunward(*a, **k):
        res = orig(*a, **k); T, C, gl = res[:3]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        flip = n @ SUN < 0
        T[flip] = T[flip][:, [0, 2, 1]]; C[flip] = C[flip][:, [0, 2, 1]]
        if len(res) > 3: N = res[3]; N[flip] = -N[flip][:, [0, 2, 1]]     # 모서리 법선도 같은 순서로, 뒤집은 면 쪽으로
        print(f"  해 쪽으로 뒤집은 삼각형 {int(flip.sum())} / {len(T)}")
        return (T, C, gl) + tuple(res[3:])
    bake_mod.bake = bake_sunward
    try:
        save_small(m, path, name)
    finally:
        bake_mod.bake = orig


def build():
    m = Mesh(); rng = np.random.default_rng(1899)
    central_block(m); station_sign(m); wings(m)
    platforms(m, rng); platform_roof(m); catenary(m); train(m, alone=True)
    for u0, u1 in ((PA_W, -3.2), (PB_W, PB_E)): abox(m, u0, u1, 0.0, PL, WN, WN + 0.01, C["pface"], skip=("top", "bot", "xn", "xp", "zp"))      # 지도용 모형은 여기서 끝나요
    locomotive(m, rng); plaza(m, rng)
    # 건물 축 좌표 → 지도 방향
    P = np.array(m.p, float); x = CA * P[:, 0] - SA * P[:, 2]; z = SA * P[:, 0] + CA * P[:, 2]
    P[:, 0], P[:, 2] = x, z; m.p = [p for p in P]
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "incheon-station", "incheon-station.glb")
    m = build()
    print("tris", len(m.i) // 3)
    save_sunward(m, out, "incheon-station")
