"""송도 인천도시역사관(옛 '컴팩스마트시티', 2009 인천세계도시축전 때 '인천도시계획관'으로 문을 연 건물)을 코드로 만듭니다. (AI 생성 아님)

사진과 항공사진을 보고 따라 만든 특징:
  - 지붕: 건물보다 사방으로 6 m 쯤 크게 튀어나온 얇은 판 지붕. 가운데가 살짝 낮은 '얕은 깔때기' 모양으로 접혀 있어(항공사진의 접힌 선)
    처마 끝은 얇고 높으며, 처마 밑면은 바깥쪽으로 올라가요. 북쪽 지붕면에 태양광 판이 있어요.
  - 긴 두 벽과 북쪽 벽: 짙은 회색 판에 굵은 흰 사선 띠가 칸마다 V 자로 모이는 '얼룩말 무늬' 차양벽(흰 띠와 회색이 반반쯤).
  - 남쪽 끝: 거의 검은 남색의 반사 유리 상자. 남쪽 유리벽은 위로 갈수록 바깥으로 기울어요. 유리와 무늬벽 사이에는 밝은 회색 기둥벽.
  - 정문(인천타워대로 쪽, 서남서): 유리 상자 1층을 따라 긴 캐노피, 그 위 남쪽 끝의 흰 간판 '인천도시역사관 / INCHEON URBAN HISTORY MUSEUM',
    캐노피 아래 유리 로비와 앞으로 튀어나온 철골 유리 현관.
  - 앞마당: 짙은 붉은 벽돌 광장과 노란 사선 줄, 낮은 갈색 상자 화분의 둥근 회양목, 남쪽 유리벽 앞의 얕은 연못, 길가 가로수.
위치·방향: Esri 항공사진의 지붕 윤곽(약 48 × 72 m, 긴 축이 북북서→남남동)에 맞췄습니다. 지붕의 접힌 꼭지점이 world.js 의 center 와 거의 같은 자리예요.
(OpenStreetMap 건물 윤곽은 같은 모양이지만 북서쪽으로 약 25 m 어긋나 있어 쓰지 않았고, world.js 에서 그 지도 건물을 숨깁니다.)
좌표: 미터, x = 동쪽, y = 위, z = 남쪽 (world.js center 기준).
사용: python tools/make_city_museum.py assets/city-museum/city-museum.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, mix, blob, tree, bush_mark

m = Mesh(); rng = np.random.default_rng(11)
H = hexcol

# ── 건물 좌표계: u = 긴 축(남남동 +), v = 짧은 축(동북동 + = 공원 쪽, - = 큰길 쪽) ─────────
R0 = np.array([7.45, -3.65])                       # 지붕 가운데 (동, 북)
A = np.array([0.494, -0.869]); A /= np.linalg.norm(A)
B = np.array([-A[1], A[0]]) * -1                     # (0.869, 0.494)
if B[0] < 0: B = -B

def P(u, y, v):
    e, n = R0 + A * u + B * v
    return np.array([e, y, -n])

def quad(a, b, c, d, col): m.quad(P(*a), P(*b), P(*c), P(*d), col)
def tri(a, b, c, col): m.tri(P(*a), P(*b), P(*c), col)

def box(u0, u1, v0, v1, y0, y1, col, top=None, skip_bottom=True):
    """건물 축에 맞춘 상자 (u0<u1, v0<v1)."""
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k in range(4):
        (ua, va), (ub, vb) = c[k], c[(k + 1) % 4]
        quad((ua, y0, va), (ub, y0, vb), (ub, y1, vb), (ua, y1, va), col)
    quad((u0, y1, v0), (u1, y1, v0), (u1, y1, v1), (u0, y1, v1), top or col)
    if not skip_bottom: quad((u0, y0, v0), (u1, y0, v1 * 0 + v0), (u1, y0, v1), (u0, y0, v1), col)

def wall_pt(face, s, y, off=0.0):
    """face 의 바깥 면 위 한 점. s = 면을 따라가는 거리(밖에서 볼 때 왼쪽→오른쪽), off = 바깥으로 띄우는 거리."""
    if face == "W":  return (U1 - s, y, VW - off)        # 큰길 쪽 (v-) : 밖에서 보면 남(u+)이 오른쪽... 아래 FACE 정의 참고
    if face == "E":  return (U0 + s, y, VE + off)
    if face == "N":  return (U0 - off, y, VW + s)
    raise ValueError(face)

# 몸체 윤곽 (지붕 끝보다 사방 약 6 m 안쪽)
U0, U1 = -30.0, 30.0            # 북쪽 벽, 남쪽 유리벽 아래
VW, VE = -18.0, 18.0             # 큰길 쪽 벽, 공원 쪽 벽
LEAN = 3.0                       # 남쪽 유리벽이 꼭대기에서 바깥으로 기우는 양
Y_SOF = 20.0                     # 벽이 끝나고 처마 밑면이 시작하는 높이 (밑면이 바깥으로 가파르게 올라가요)
RU, RV = 36.25, 24.15            # 지붕 반 길이·반 폭 (항공사진)
Y_EDGE_B, Y_EDGE_T = 23.95, 24.45  # 처마 끝 아래, 지붕 윗면이 처마에 닿는 높이
Y_PAR = 25.15                    # 지붕 둘레 턱(파라펫) 꼭대기: 처마 끝 띠는 Y_EDGE_B~Y_PAR (약 1.2 m)
APEX = (-8.4, -5.0); Y_APEX = 22.55
U_GLASS = 13.6                   # 여기부터 남쪽이 유리 상자
U_PIER = 9.6                     # 무늬벽과 유리 사이의 회색 기둥벽

WHITE, ZBACK, GREY, GREY2, PIERC = H("#f0efea"), H("#4a4e53"), H("#c2c5c6"), H("#9fa4a7"), H("#cfd1cf")
# 유리: 사진처럼 거의 검은 남색 반사 유리. (bake.glossy_mask 가 유리 재질로 잡도록 가장 밝은 채널이 0.38 을 넘게 둡니다)
GL_LO, GL_HI, GL_LIGHT = H("#29406a"), H("#304b76"), H("#4c6c98")
MULL, MULL2 = H("#5e6974"), H("#8b96a0")
ROOFS = [H("#9ea5ab"), H("#8d959b"), H("#a8afb4"), H("#929aa0"), H("#a3aaaf"), H("#8a9298")]   # 접힌 여섯 면, 면마다 조금씩 다른 밝기
SEAM, DRAIN, SOFF, RIB, FASCIA, PARIN = H("#7f878d"), H("#4f565c"), H("#d6dbe1"), H("#a3a9ae"), H("#eeefed"), H("#9aa1a6")
SOLAR, SOLAR2 = H("#243246"), H("#3b4c63")

# ── 얼룩말 무늬 차양벽 ───────────────────────────────────────────────────────
def zebra(face, s0, s1, y0, y1, depth=0.35):
    """짙은 회색 판(두께 depth) 위에 흰 사선 띠를 세 줄씩 V 자로 모아 붙입니다(사진의 갈매기 무늬). 판은 가는 틀로 칸이 나뉘어요."""
    a0, a1 = wall_pt(face, s0, y0, depth), wall_pt(face, s1, y0, depth)
    b1, b0 = wall_pt(face, s1, y1, depth), wall_pt(face, s0, y1, depth)
    quad(a0, a1, b1, b0, ZBACK)
    for s in (s0, s1):
        quad(wall_pt(face, s, y0, 0), wall_pt(face, s, y0, depth), wall_pt(face, s, y1, depth), wall_pt(face, s, y1, 0), GREY2)
    quad(wall_pt(face, s0, y1, 0), wall_pt(face, s1, y1, 0), wall_pt(face, s1, y1, depth), wall_pt(face, s0, y1, depth), GREY)
    quad(wall_pt(face, s0, y0, 0), wall_pt(face, s1, y0, 0), wall_pt(face, s1, y0, depth), wall_pt(face, s0, y0, depth), GREY2)
    cw, rh = 2.8, 2.7                                       # 판 한 칸 (가로, 세로): 높이에 7 줄
    nc = max(1, int(round((s1 - s0) / cw))); cw = (s1 - s0) / nc
    nr = max(1, int(round((y1 - y0 - 0.3) / rh))); rh = (y1 - y0 - 0.3) / nr
    off = depth + 0.03
    # 반 칸(0..1, 1 = 칸 가운데)마다 나란한 굵은 흰 사선 띠 세 줄: 위쪽은 바깥, 아래쪽은 가운데로 비껴 내려와 V 를 만들어요.
    # 띠 폭 0.18, 간격 0.28 → 흰 띠가 판의 절반쯤 (사진).  마지막 띠는 가운데 선에서 잘려 뾰족해져요.
    SH, SW_, SP = 0.36, 0.18, 0.28
    for i in range(nc):
        sa = s0 + i * cw
        def X(f, side): return sa + (f * cw / 2 if side == 0 else cw - f * cw / 2)
        for j in range(nr):
            ya, yb = y0 + 0.15 + j * rh + 0.08, y0 + 0.15 + (j + 1) * rh - 0.08    # 칸 위아래 틀
            for side in (0, 1):
                for k in range(3):
                    t0 = 0.04 + k * SP; t1 = t0 + SW_
                    b0_, b1_ = min(1.0, t0 + SH), min(1.0, t1 + SH)
                    if b1_ - b0_ < 0.01: b0_ = b1_ - 0.01
                    pts = [(X(b0_, side), ya), (X(b1_, side), ya), (X(t1, side), yb), (X(t0, side), yb)]
                    if side == 1: pts = [pts[1], pts[0], pts[3], pts[2]]
                    quad(*[wall_pt(face, x, y, off) for x, y in pts], WHITE)

# ── 몸체: 무늬벽 뒤 회색 벽 (속을 막는 상자) ───────────────────────────────────
# 무늬벽 판이 벽을 거의 다 가리므로, 판 위아래로 드러나는 띠만 그립니다 (속이 빈 상자 대신 — 파일을 가볍게)
for (y0, y1) in ((0.0, 0.32), (Y_SOF - 0.85, Y_SOF)):
    quad((U0, y0, VW), (U_PIER, y0, VW), (U_PIER, y1, VW), (U0, y1, VW), GREY)
    quad((U0, y0, VE), (U_PIER, y0, VE), (U_PIER, y1, VE), (U0, y1, VE), GREY)
    quad((U0, y0, VW), (U0, y0, VE), (U0, y1, VE), (U0, y1, VW), GREY)
# 큰길 쪽(서남서) 무늬벽: 북쪽 모서리 기둥 다음부터 회색 기둥벽 전까지
zebra("W", (U1 - U_PIER), (U1 - U0) - 1.4, 0.25, Y_SOF - 0.7)
zebra("E", 1.4, (U_PIER - U0), 0.25, Y_SOF - 0.7)
zebra("N", 1.4, (VE - VW) - 1.4, 0.25, Y_SOF - 0.7)
# 모서리 기둥(밝은 회색 판)
for uu, vv in ((U0, VW), (U0, VE)):
    su = 1 if uu == U0 else -1
    box(uu - 0.45, uu + 1.4, (vv - 0.45) if vv == VW else (vv - 1.4), (vv + 1.4) if vv == VW else (vv + 0.45), 0, Y_SOF, PIERC)
# 회색 기둥벽 (무늬벽과 유리 상자 사이, 지붕까지)
for vv, sg in ((VW, -1), (VE, 1)):
    v0, v1 = (vv - 0.55, vv + 0.4) if sg < 0 else (vv - 0.4, vv + 0.55)
    box(U_PIER, U_GLASS, v0, v1, 0, Y_SOF, PIERC)
    for k in range(1, 8):                                   # 판 이음 줄
        y = k * Y_SOF / 8
        box(U_PIER + 0.05, U_GLASS - 0.05, (v0 - 0.02) if sg < 0 else v1 - 0.02, (v0 + 0.02) if sg < 0 else v1 + 0.02, y - 0.04, y + 0.04, GREY2)
# 북쪽 벽 아래 관리용 문 두 개
for vv in (-6.0, 6.0):
    quad((U0 - 0.42, 0.05, vv - 1.6), (U0 - 0.42, 0.05, vv + 1.6), (U0 - 0.42, 3.4, vv + 1.6), (U0 - 0.42, 3.4, vv - 1.6), H("#4a5057"))

# ── 남쪽 유리 상자 ──────────────────────────────────────────────────────────
def south_u(y): return U1 + LEAN * y / Y_SOF            # 기울어진 남쪽 유리벽의 u
def gcol(i, j, salt=0):
    """아래는 짙고 위로 갈수록 살짝 밝아지는 남색, 가끔 하늘이 비친 밝은 칸."""
    if (i * 37 + j * 11 + salt * 7) % 23 == 0: return GL_LIGHT
    return mix(GL_LO, GL_HI, min(1.0, j / 7.0) * 0.8 + ((i * 5 + j * 3 + salt) % 4) * 0.05)
FLOORS = [0.0, 6.0, 11.2, 16.4, Y_SOF]
def glass_panels(corner_fn, n_s, rows, salt):
    """corner_fn(s, y) -> (u, y, v), s 는 0..1. rows = 칸 나누는 높이 목록."""
    for i in range(n_s):
        for j in range(len(rows) - 1):
            s0, s1 = i / n_s, (i + 1) / n_s; y0, y1 = rows[j], rows[j + 1]
            quad(corner_fn(s0, y0), corner_fn(s1, y0), corner_fn(s1, y1), corner_fn(s0, y1), gcol(i, j, salt))
def mullions(corner_fn, n_s, rows, out, w=0.13):
    """세로 멀리언(창살)과 가로 띠. out(s) = 바깥 방향 단위벡터 (u, v)."""
    for i in range(n_s + 1):
        s = i / n_s; a, b = np.array(corner_fn(s, rows[0])), np.array(corner_fn(s, rows[-1]))
        o = np.array(out); d = 0.16
        p0, p1 = a + [o[0] * d, 0, o[1] * d], b + [o[0] * d, 0, o[1] * d]
        m.beam(P(*p0), P(*p1), w, w * 1.4, MULL)
    for y in rows[1:-1]:
        a, b = np.array(corner_fn(0, y)), np.array(corner_fn(1, y)); o = np.array(out)
        m.beam(P(*(a + [o[0] * 0.12, 0, o[1] * 0.12])), P(*(b + [o[0] * 0.12, 0, o[1] * 0.12])), 0.1, 0.11, MULL)
    for y in FLOORS[1:-1]:                                    # 층 높이의 굵은 가로 띠 (사진의 밝은 줄)
        a, b = np.array(corner_fn(0, y)), np.array(corner_fn(1, y)); o = np.array(out)
        m.beam(P(*(a + [o[0] * 0.18, 0, o[1] * 0.18])), P(*(b + [o[0] * 0.18, 0, o[1] * 0.18])), 0.28, 0.2, MULL2)

ROWS = sorted(set([0.0, 3.0, 6.0, 8.6, 11.2, 13.8, 16.4, 19.0, Y_SOF]))
# 남쪽 벽 (기울어짐): s 0→1 = 서(v-) → 동(v+)
south = lambda s, y: (south_u(y), y, VW + (VE - VW) * s)
glass_panels(south, 19, ROWS, 1); mullions(south, 19, ROWS, (1, 0))
# 큰길 쪽 유리 (세로): s 0→1 = 북 → 남 (남쪽 끝은 기울어진 벽을 따라감)
# 옆면 창살은 곧게 서고, 기울어진 남쪽 모서리에서만 마지막 칸이 비스듬히 잘려요
side_u = lambda s, y: min(U_GLASS + (U1 + LEAN - U_GLASS) * s, south_u(y))
west = lambda s, y: (side_u(s, y), y, VW)
glass_panels(west, 10, ROWS, 2); mullions(west, 10, ROWS, (0, -1))
east = lambda s, y: (side_u(s, y), y, VE)
glass_panels(east, 10, ROWS, 3); mullions(east, 10, ROWS, (0, 1))
# 유리 모서리 기둥 (기울어진 모서리)
for vv in (VW, VE):
    m.beam(P(U1, 0, vv), P(south_u(Y_SOF), Y_SOF, vv), 0.32, 0.32, MULL)
# (유리는 불투명 재질이라 안쪽 바닥판·벽은 그리지 않아요)

# ── 정문: 캐노피 + 간판 + 출입문 ─────────────────────────────────────────────
CU0, CU1, CD = U_GLASS - 1.2, U1 - 0.6, 3.8
CY0, CY1 = 5.7, 6.5                                                                               # 캐노피 두께 0.8 m
box(CU0, CU1, VW - CD, VW, CY0, CY1, H("#e4e6e6"), top=H("#cfd3d5"))
quad((CU0, CY0 - 0.01, VW - CD), (CU1, CY0 - 0.01, VW - CD), (CU1, CY0 - 0.01, VW), (CU0, CY0 - 0.01, VW), H("#f4f4f2"))   # 밑면
for k in range(7):                                                                                 # 밑면 조명 줄
    uu = CU0 + 1.2 + k * (CU1 - CU0 - 2.4) / 6
    quad((uu - 0.07, CY0 - 0.02, VW - CD + 0.4), (uu + 0.07, CY0 - 0.02, VW - CD + 0.4), (uu + 0.07, CY0 - 0.02, VW - 0.3), (uu - 0.07, CY0 - 0.02, VW - 0.3), H("#fffbe8"))
SU0, SU1, SV = U_GLASS + 4.6, U1 - 0.9, VW - CD + 0.9           # 간판 상자 (사진: 캐노피 위 남쪽 끝)
SY0, SY1 = CY1, CY1 + 1.75
box(SU0, SU1, SV - 0.35, SV, SY0, SY1, H("#f3f3f1"))
LET = H("#262a2e"); FZ = SV - 0.37
def stroke(x0, y0, x1, y1, t, col=LET, z=None):
    """간판 앞면(u-y 평면)에 굵기 t 인 획 하나."""
    z = FZ if z is None else z
    p0, p1 = np.array([x0, y0]), np.array([x1, y1]); d = p1 - p0; L = np.linalg.norm(d)
    if L < 1e-6: return
    d = d / L; n = np.array([-d[1], d[0]]) * t / 2; e = d * t / 2
    q = [p0 - n - e, p1 - n + e, p1 + n + e, p0 + n - e]
    quad(*[(c[0], c[1], z) for c in q], col)
# 로고(검은 네모 속 흰 선)
LX = SU0 + 0.45
quad((LX, SY0 + 0.62, FZ), (LX + 1.0, SY0 + 0.62, FZ), (LX + 1.0, SY0 + 1.5, FZ), (LX, SY0 + 1.5, FZ), LET)
for (a0, b0, a1, b1) in ((0.12, 0.98, 0.88, 0.98), (0.3, 0.72, 0.3, 1.32), (0.7, 0.72, 0.7, 1.32)):
    stroke(LX + a0, SY0 + b0, LX + a1, SY0 + b1, 0.08, H("#f3f3f1"), FZ - 0.01)
def _ring(cx, cy, r, n=8):
    pts = [(cx + r * np.cos(2 * np.pi * (i + 0.5) / n), cy + r * 1.1 * np.sin(2 * np.pi * (i + 0.5) / n)) for i in range(n + 1)]
    return [(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) for i in range(n)]
GLYPHS = {   # 간판 글자 '인천도시역사관'을 획(선분)으로: 칸 안 좌표 0..1 (x 오른쪽, y 위)
    "인": _ring(0.3, 0.7, 0.19) + [(0.8, 0.97, 0.8, 0.38), (0.2, 0.3, 0.2, 0.05), (0.2, 0.05, 0.88, 0.05)],
    "천": [(0.24, 0.98, 0.4, 0.98), (0.1, 0.86, 0.52, 0.86), (0.31, 0.86, 0.08, 0.42), (0.31, 0.72, 0.52, 0.45), (0.8, 0.98, 0.8, 0.36), (0.58, 0.68, 0.8, 0.68),
           (0.24, 0.3, 0.24, 0.05), (0.24, 0.05, 0.9, 0.05)],
    "도": [(0.2, 0.95, 0.8, 0.95), (0.2, 0.95, 0.2, 0.56), (0.2, 0.56, 0.82, 0.56), (0.5, 0.44, 0.5, 0.2), (0.06, 0.17, 0.94, 0.17)],
    "시": [(0.36, 0.96, 0.1, 0.08), (0.34, 0.7, 0.62, 0.08), (0.83, 0.98, 0.83, 0.02)],
    "역": _ring(0.3, 0.74, 0.17) + [(0.83, 0.98, 0.83, 0.38), (0.6, 0.83, 0.83, 0.83), (0.6, 0.6, 0.83, 0.6), (0.18, 0.28, 0.83, 0.28), (0.83, 0.28, 0.83, 0.0)],
    "사": [(0.38, 0.96, 0.1, 0.08), (0.36, 0.7, 0.64, 0.08), (0.8, 0.98, 0.8, 0.02), (0.8, 0.52, 0.98, 0.52)],
    "관": [(0.14, 0.95, 0.55, 0.95), (0.55, 0.95, 0.55, 0.72), (0.34, 0.64, 0.34, 0.5), (0.06, 0.47, 0.64, 0.47), (0.82, 0.98, 0.82, 0.36), (0.82, 0.7, 0.97, 0.7),
           (0.24, 0.3, 0.24, 0.05), (0.24, 0.05, 0.92, 0.05)],
}
KX0 = LX + 1.4; gw = (SU1 - 0.4 - KX0) / 7
GY0, GH = SY0 + 0.66, 0.84
for k, ch in enumerate("인천도시역사관"):
    ua = KX0 + k * gw + gw * 0.08; cw_ = gw * 0.84
    for (x0, y0, x1, y1) in GLYPHS[ch]:
        stroke(ua + x0 * cw_, GY0 + y0 * GH, ua + x1 * cw_, GY0 + y1 * GH, 0.095 * GH)
# 영문 줄 'INCHEON URBAN HISTORY MUSEUM' (획 글꼴, 칸 0..1)
LAT = {
    "I": [(0.5, 0, 0.5, 1)], "N": [(0.1, 0, 0.1, 1), (0.1, 1, 0.9, 0), (0.9, 0, 0.9, 1)],
    "C": [(0.9, 1, 0.1, 1), (0.1, 1, 0.1, 0), (0.1, 0, 0.9, 0)], "H": [(0.1, 0, 0.1, 1), (0.9, 0, 0.9, 1), (0.1, 0.5, 0.9, 0.5)],
    "E": [(0.9, 1, 0.1, 1), (0.1, 1, 0.1, 0), (0.1, 0, 0.9, 0), (0.1, 0.5, 0.7, 0.5)], "O": [(0.1, 0, 0.1, 1), (0.1, 1, 0.9, 1), (0.9, 1, 0.9, 0), (0.9, 0, 0.1, 0)],
    "U": [(0.1, 1, 0.1, 0), (0.1, 0, 0.9, 0), (0.9, 0, 0.9, 1)], "R": [(0.1, 0, 0.1, 1), (0.1, 1, 0.9, 1), (0.9, 1, 0.9, 0.5), (0.9, 0.5, 0.1, 0.5), (0.4, 0.5, 0.9, 0)],
    "B": [(0.1, 0, 0.1, 1), (0.1, 1, 0.8, 1), (0.8, 1, 0.8, 0.5), (0.1, 0.5, 0.9, 0.5), (0.9, 0.5, 0.9, 0), (0.9, 0, 0.1, 0)],
    "A": [(0.1, 0, 0.5, 1), (0.5, 1, 0.9, 0), (0.28, 0.42, 0.72, 0.42)], "S": [(0.9, 1, 0.1, 1), (0.1, 1, 0.1, 0.5), (0.1, 0.5, 0.9, 0.5), (0.9, 0.5, 0.9, 0), (0.9, 0, 0.1, 0)],
    "T": [(0.05, 1, 0.95, 1), (0.5, 1, 0.5, 0)], "Y": [(0.1, 1, 0.5, 0.5), (0.9, 1, 0.5, 0.5), (0.5, 0.5, 0.5, 0)],
    "M": [(0.1, 0, 0.1, 1), (0.1, 1, 0.5, 0.45), (0.5, 0.45, 0.9, 1), (0.9, 1, 0.9, 0)],
}
TXT = "INCHEON URBAN HISTORY MUSEUM"; LW = (SU1 - 0.4 - KX0) / len(TXT); LY0, LH = SY0 + 0.24, 0.26
for k, ch in enumerate(TXT):
    for (x0, y0, x1, y1) in LAT.get(ch, []):
        xa = KX0 + k * LW + LW * 0.15; cw_ = LW * 0.7
        stroke(xa + x0 * cw_, LY0 + y0 * LH, xa + x1 * cw_, LY0 + y1 * LH, 0.045, H("#4d5358"))
# 캐노피 아래 1층 유리 로비: 유리 상자 1층 유리면(이미 있음) 앞에 내민 철골 유리 현관
STEEL, STEEL2 = H("#c9ced2"), H("#e2e5e7")                                   # 밝은 스테인리스 (사진)
VU0, VU1, VD, VH = U_GLASS + 6.0, U_GLASS + 12.0, 2.6, 3.7
for (a, b) in (((VU0, VW - VD), (VU1, VW - VD)), ((VU0, VW - VD), (VU0, VW)), ((VU1, VW - VD), (VU1, VW))):
    quad((a[0], 0.18, a[1]), (b[0], 0.18, b[1]), (b[0], VH, b[1]), (a[0], VH, a[1]), H("#3a5478"))
quad((VU0, VH, VW - VD), (VU1, VH, VW - VD), (VU1, VH, VW), (VU0, VH, VW), STEEL)                    # 현관 지붕
box(VU0 - 0.1, VU1 + 0.1, VW - VD - 0.1, VW, VH, VH + 0.3, STEEL)
for k in range(7):                                                                                   # 앞면 세로 철골
    uu = VU0 + k * (VU1 - VU0) / 6
    m.beam(P(uu, 0.18, VW - VD - 0.06), P(uu, VH, VW - VD - 0.06), 0.12, 0.12, STEEL)
for uu in (VU0, VU1):
    for t in (0.33, 0.66):
        m.beam(P(uu + (0.06 if uu == VU0 else -0.06) * -1, 0.18, VW - VD * t), P(uu + (0.06 if uu == VU0 else -0.06) * -1, VH, VW - VD * t), 0.1, 0.1, STEEL)
m.beam(P(VU0, 2.6, VW - VD - 0.06), P(VU1, 2.6, VW - VD - 0.06), 0.1, 0.1, STEEL)                    # 문 위 가로대
DM0, DM1 = (VU0 + VU1) / 2 - 1.6, (VU0 + VU1) / 2 + 1.6                                           # 자동문 두 짝
quad((DM0, 0.18, VW - VD - 0.09), (DM1, 0.18, VW - VD - 0.09), (DM1, 2.55, VW - VD - 0.09), (DM0, 2.55, VW - VD - 0.09), H("#5d7ea6"))
m.beam(P((DM0 + DM1) / 2, 0.18, VW - VD - 0.11), P((DM0 + DM1) / 2, 2.55, VW - VD - 0.11), 0.06, 0.06, STEEL2)
box(U_GLASS + 0.4, U_GLASS + 1.4, VW - 0.5, VW + 0.2, 0, CY0, PIERC)    # 캐노피 옆 회색 기둥

# ── 지붕 ─────────────────────────────────────────────────────────────────────
NW, NE, SE, SW = (-RU, -RV), (-RU, RV), (RU, RV), (RU, -RV)
NFOLD, WFOLD = (-RU, 6.3), (-14.5, -RV)                     # 항공사진의 접힌 선이 닿는 처마 자리
RING = [NW, NFOLD, NE, SE, SW, WFOLD]
def roof_h(u, v):
    """지붕 윗면 높이: 꼭지점(낮음)에서 처마(높음)로 곧게 올라가는 여섯 쪽 면."""
    ap = np.array(APEX); p = np.array([u, v])
    for k in range(len(RING)):
        a, b = np.array(RING[k]), np.array(RING[(k + 1) % len(RING)])
        M = np.array([a - ap, b - ap]).T
        try: s, t = np.linalg.solve(M, p - ap)
        except np.linalg.LinAlgError: continue
        if s >= -1e-6 and t >= -1e-6 and s + t <= 1 + 1e-6:
            return Y_APEX + (Y_EDGE_T - Y_APEX) * (s + t)
    return Y_EDGE_T
# 윗면: 접힌 여섯 면을 각각 고른 삼각형 격자로 나눠 그립니다(가늘고 긴 부채꼴 삼각형은 그늘 굽기에서 얼룩이 져요).
ap = np.array(APEX, float)
DISH = H("#6f777d")
def tri3(a, b, c, ca, cb, cc):
    """꼭짓점마다 색이 다른 삼각형 (glbkit Mesh 에 직접 넣어요)."""
    n0 = len(m.p); m.p += [P(*a), P(*b), P(*c)]; m.c += [ca, cb, cc]; m.i += [n0, n0 + 1, n0 + 2]
for k in range(len(RING)):
    e0, e1 = np.array(RING[k], float), np.array(RING[(k + 1) % len(RING)], float); col = ROOFS[k]
    NG = 7
    def G(i, j): q = ap + (e0 - ap) * i / NG + (e1 - e0) * j / NG; return (q[0], Y_APEX + (Y_EDGE_T - Y_APEX) * i / NG, q[1])
    def RC(i):                                                  # 꼭지점(배수구) 쪽은 조금 어둡게 → 얕은 접시 모양이 읽혀요
        t = min(1.0, i / (NG * 0.75)); t = t * t * (3 - 2 * t)
        return mix(mix(col, DISH, 0.55), col, t)
    for i in range(NG):
        # 바깥 두 줄(처마 띠)은 같은 삼각형을 세 번 겹쳐 그려요: 모양·색은 그대로지만, bake.py 가 평평한 면의 그늘을
        # 수평 위치(1.6 m 칸)로 평균낼 때 바로 아래 처마 밑 땅·캐노피·연못(그늘짐)보다 지붕 쪽 값이 훨씬 무겁게 들어가
        # 지붕 가장자리에 구름 같은 얼룩이 지지 않아요.
        for _ in range(3 if i >= NG - 2 else 1):
            for j in range(i + 1):
                tri3(G(i, j), G(i + 1, j), G(i + 1, j + 1), RC(i), RC(i + 1), RC(i + 1))
                if j < i: tri3(G(i, j), G(i + 1, j + 1), G(i, j + 1), RC(i), RC(i + 1), RC(i))
# 접힌 선: 짙은 골(물이 모이는 선) + 꼭지점의 배수구
for e in RING:
    a = np.array(APEX, float); b0 = np.array(e, float); d = b0 - a; L_ = np.linalg.norm(d); d /= L_; n = np.array([-d[1], d[0]]) * 0.09
    b = a + d * (L_ - 0.8)                                                     # 파라펫 안쪽에서 멈춰요
    quad((a[0] - n[0], Y_APEX + 0.04, a[1] - n[1]), (b[0] - n[0], roof_h(*b) + 0.04, b[1] - n[1]), (b[0] + n[0], roof_h(*b) + 0.04, b[1] + n[1]), (a[0] + n[0], Y_APEX + 0.04, a[1] + n[1]), SEAM)
quad((APEX[0] - 0.8, Y_APEX + 0.06, APEX[1] - 0.8), (APEX[0] + 0.8, Y_APEX + 0.06, APEX[1] - 0.8), (APEX[0] + 0.8, Y_APEX + 0.06, APEX[1] + 0.8), (APEX[0] - 0.8, Y_APEX + 0.06, APEX[1] + 0.8), DRAIN)
# 지붕 둘레 턱(파라펫): 안쪽 면(지붕 윗면 → Y_PAR), 윗면 덮개. 바깥 면은 아래 처마 끝 띠.
PW = 0.35
for (a, b) in ((NW, NE), (NE, SE), (SE, SW), (SW, NW)):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]])
    inward = n if np.dot(n, -(a + b) / 2) > 0 else -n
    a2, b2 = a + inward * PW + d * PW, b + inward * PW - d * PW
    quad((a2[0], Y_EDGE_T - 0.05, a2[1]), (b2[0], Y_EDGE_T - 0.05, b2[1]), (b2[0], Y_PAR, b2[1]), (a2[0], Y_PAR, a2[1]), PARIN)
    quad((a[0], Y_PAR, a[1]), (b[0], Y_PAR, b[1]), (b2[0], Y_PAR, b2[1]), (a2[0], Y_PAR, a2[1]), FASCIA)
# 태양광 판: 북동쪽 지붕면 (항공사진의 어두운 네모). 낮은 철골 받침 위에 남쪽으로 기울여 얹어요.
for r in range(5):
    u0 = -33.2 + r * 2.7
    for c in range(3):
        v0 = 7.6 + c * 4.6
        pts = [(u0, v0), (u0 + 2.2, v0), (u0 + 2.2, v0 + 4.2), (u0, v0 + 4.2)]
        ys = [roof_h(u, v) + 0.35 + (0.45 if u < u0 + 1 else 0.0) for u, v in pts]
        quad((pts[0][0], ys[0], pts[0][1]), (pts[1][0], ys[1], pts[1][1]), (pts[2][0], ys[2], pts[2][1]), (pts[3][0], ys[3], pts[3][1]), SOLAR if (r + c) % 2 else SOLAR2)
        for (pu, pv), py in zip(pts, ys):                                     # 네 귀퉁이 받침 다리
            m.beam(P(pu, roof_h(pu, pv), pv), P(pu, py - 0.02, pv), 0.08, 0.08, H("#7d858c"))
        for pv in (v0 + 0.3, v0 + 3.9):                                       # 받침 가로대
            m.beam(P(u0, ys[0] - 0.06, pv), P(u0 + 2.2, ys[1] - 0.06, pv), 0.07, 0.07, H("#7d858c"))
# 처마 끝 띠: 밑면 끝(Y_EDGE_B)에서 파라펫 꼭대기(Y_PAR)까지 약 1.2 m
for (a, b) in ((NW, NE), (NE, SE), (SE, SW), (SW, NW)):
    quad((a[0], Y_EDGE_B, a[1]), (b[0], Y_EDGE_B, b[1]), (b[0], Y_PAR, b[1]), (a[0], Y_PAR, a[1]), FASCIA)
    quad((a[0], Y_EDGE_B + 0.02, a[1]), (b[0], Y_EDGE_B + 0.02, b[1]), (b[0], Y_EDGE_B + 0.14, b[1]), (a[0], Y_EDGE_B + 0.14, a[1]), H("#b9bec1"))   # 아랫단 그늘 줄
# 처마 밑면: 벽 윗선(안) → 처마 끝(밖)으로 올라가는 네 장. 밝은 판 + 가는 짙은 골조 줄.
INNER = {"N": ((U0 - 0.45, VW - 0.45), (U0 - 0.45, VE + 0.45)), "E": ((U0 - 0.45, VE + 0.45), (south_u(Y_SOF), VE + 0.45)),
         "S": ((south_u(Y_SOF), VE + 0.45), (south_u(Y_SOF), VW - 0.45)), "W": ((south_u(Y_SOF), VW - 0.45), (U0 - 0.45, VW - 0.45))}
OUTER = {"N": (NW, NE), "E": (NE, SE), "S": (SE, SW), "W": (SW, NW)}
def lerp(a, b, t): return np.array(a, float) + (np.array(b, float) - np.array(a, float)) * t
for key in "NESW":
    (ia, ib), (oa, ob) = INNER[key], OUTER[key]
    n = max(4, int(np.linalg.norm(np.array(ob) - np.array(oa)) / 3.0))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pa, po = [lerp(ia, ib, t) for t in (t0, t1)], [lerp(oa, ob, t) for t in (t0, t1)]
        quad((pa[0][0], Y_SOF, pa[0][1]), (pa[1][0], Y_SOF, pa[1][1]), (po[1][0], Y_EDGE_B, po[1][1]), (po[0][0], Y_EDGE_B, po[0][1]), SOFF)
    # 골조 줄: 벽에 수직으로 3 m 마다. 모서리 쪽 세모 칸에서는 모서리 대각선에서 시작해요.
    ia_, ib_, oa_, ob_ = (np.array(x, float) for x in (ia, ib, oa, ob))
    dx = (ib_ - ia_) / np.linalg.norm(ib_ - ia_); Lin = np.linalg.norm(ib_ - ia_)
    nrm = np.array([-dx[1], dx[0]]); nrm = nrm if np.dot(nrm, oa_ - ia_) > 0 else -nrm
    D = np.dot(oa_ - ia_, nrm); xa, xb = np.dot(oa_ - ia_, dx), np.dot(ob_ - ia_, dx)     # 바깥 모서리의 x (xa<0, xb>Lin)
    for x0 in np.arange(np.ceil(xa / 3.0) * 3.0, xb, 3.0):
        if abs(x0) < 0.3 or abs(x0 - Lin) < 0.3: continue
        y0 = 0.0 if 0 <= x0 <= Lin else (D * x0 / xa if x0 < 0 else D * (x0 - Lin) / (xb - Lin))
        if D - y0 < 0.4: continue
        def SP(x, y): q = ia_ + dx * x + nrm * y; return (q[0], Y_SOF + (Y_EDGE_B - Y_SOF) * y / D - 0.03, q[1])
        quad(SP(x0 - 0.08, y0), SP(x0 + 0.08, y0), SP(x0 + 0.08, D), SP(x0 - 0.08, D), RIB)
# 벽 윗선과 처마 밑면이 만나는 곳의 띠 (그늘진 이음)
for key in "NESW":
    (ia, ib) = INNER[key]
    quad((ia[0], Y_SOF - 0.5, ia[1]), (ib[0], Y_SOF - 0.5, ib[1]), (ib[0], Y_SOF + 0.02, ib[1]), (ia[0], Y_SOF + 0.02, ia[1]), H("#7d858c"))

# ── 바닥: 광장·연못·화단·나무 ────────────────────────────────────────────────
PAVE, PAVE2, BRICK, BRICK2, LAWN, LAWN2, HEDGE, SOIL = (H("#d6d1c6"), H("#c8c2b5"), H("#8a5248"), H("#7b483f"),
                                                         H("#86b85e"), H("#78ab52"), H("#3f7f3c"), H("#7b5a44"))
def ground_rect(u0, u1, v0, v1, y, col, col2=None, step=4.0):
    nu, nv = max(1, int((u1 - u0) / step)), max(1, int((v1 - v0) / step))
    for i in range(nu):
        for j in range(nv):
            a0, a1 = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu
            b0, b1 = v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv
            c = col if col2 is None else mix(col, col2, 0.5 + 0.5 * np.sin(a0 * 0.37 + b0 * 0.53) * np.cos(a0 * 0.21 - b0 * 0.17))
            quad((a0, y, b0), (a1, y, b0), (a1, y, b1), (a0, y, b1), c)
# 둘레: 북쪽은 주차장·공원, 동쪽은 센트럴파크 산책길(공원 모형이 그림), 남쪽 바로 옆은 관광안내소(공원 모형이 그림)라
# 땅판은 건물 둘레와 큰길 쪽 광장만 깝니다.
GU0, GU1, GU1W, GV0, GV1 = -40.0, 36.0, 33.0, -45.0, 25.5
# 게임에서 센트럴파크 모형의 잔디는 지도 바닥보다 약 1.1 m 높게 서요(공원 모형의 가장 낮은 곳=호수 바닥이 지도 바닥에 맞춰지므로).
# 그래서 땅판 둘레를 지도 바닥까지 내려가는 비탈로 끝내, 이 모형의 가장 낮은 곳(=지도 바닥)에서 땅판 윗면까지 약 1.2 m 가 되게 합니다.
# → 땅판이 공원 잔디보다 조금 위에 와서 잔디에 덮이지 않아요.
SKIRT = 1.23
def rim(pts, y, w, col):
    """닫힌 윤곽 pts 바깥으로 지도 바닥까지 내려가는 비탈."""
    n = len(pts)
    for k in range(n):
        (ua, va), (ub, vb) = pts[k], pts[(k + 1) % n]
        d = np.array([ub - ua, vb - va]); d /= np.linalg.norm(d); o = np.array([d[1], -d[0]]) * w
        quad((ua, y, va), (ub, y, vb), (ub + o[0], y - SKIRT, vb + o[1]), (ua + o[0], y - SKIRT, va + o[1]), col)
# 건물 둘레 밝은 돌 (건물 밑은 비워 둡니다: 바닥 그늘을 고르게 펴는 bake 가 같은 자리의 지붕 그늘과 섞어 지붕에 얼룩이 생겨요)
for (u0, u1, v0, v1) in ((GU0, U0, -24.0, GV1), (U1, GU1, -24.0, GV1), (U0, U1, -24.0, VW), (U0, U1, VE, GV1)):
    ground_rect(u0, u1, v0, v1, 0.17, PAVE, PAVE2, 8.0)
ground_rect(GU0, GU1W, GV0, -24.0, 0.18, BRICK, BRICK2, 6.0)                  # 큰길 쪽 붉은 벽돌 광장
rim([(GU0, GV0), (GU1W, GV0), (GU1W, -24.0), (GU1, -24.0), (GU1, GV1), (GU0, GV1)][::-1], 0.17, 1.6, mix(PAVE2, H("#9fb98a"), 0.5))
for k in range(int((GU1W - GU0) / 6)):                                        # 광장 줄눈 (밝은 돌 띠)
    uu = GU0 + 3 + k * 6
    quad((uu - 0.12, 0.195, GV0 + 0.5), (uu + 0.12, 0.195, GV0 + 0.5), (uu + 0.12, 0.195, -36.9), (uu - 0.12, 0.195, -36.9), mix(BRICK, PAVE, 0.45))
ground_rect(GU0, GU1W, -36.9, -24.0, 0.19, mix(BRICK, PAVE, 0.12), mix(BRICK2, PAVE, 0.08), 6.0)                     # 건물 앞도 붉은 벽돌 (사진)
quad((GU0, 0.2, -24.0), (GU1W, 0.2, -24.0), (GU1W, 0.2, -22.6), (GU0, 0.2, -22.6), H("#a9a59d"))                       # 벽 밑 회색 돌 띠
# 노란 사선 줄 (사진: 길가에서 정문 쪽으로 비스듬히)
_y0, _y1 = np.array([U_GLASS - 14.0, GV0 + 2.0]), np.array([U_GLASS + 9.0, VW - CD - 0.6]); _d = _y1 - _y0; _d /= np.linalg.norm(_d); _n = np.array([-_d[1], _d[0]]) * 0.14
quad((_y0[0] - _n[0], 0.215, _y0[1] - _n[1]), (_y1[0] - _n[0], 0.215, _y1[1] - _n[1]), (_y1[0] + _n[0], 0.215, _y1[1] + _n[1]), (_y0[0] + _n[0], 0.215, _y0[1] + _n[1]), H("#d9a832"))
quad((GU0, 0.2, -44.6), (GU1W, 0.2, -44.6), (GU1W, 0.2, -41.8), (GU0, 0.2, -41.8), H("#b9b4aa"))                    # 길가 보도
# 남쪽 유리벽 발치의 얕은 연못: 유리가 물에 바로 닿아요 (사진 오른쪽 아래). 처마 아래에 들어가요.
PU0, PU1, PV0, PV1 = U1 + 0.15, 35.2, VW + 0.6, VE - 0.4
RIMC = H("#c9c4b8")
for (a0, a1, b0, b1) in ((PU0, PU1 + 0.45, PV0 - 0.45, PV0), (PU0, PU1 + 0.45, PV1, PV1 + 0.45), (PU1, PU1 + 0.45, PV0, PV1)):
    box(a0, a1, b0, b1, 0.0, 0.45, RIMC)
quad((PU0, 0.32, PV0), (PU1, 0.32, PV0), (PU1, 0.32, PV1), (PU0, 0.32, PV1), H("#6ea3c4"))
# 큰길 쪽 낮은 갈색 상자 화분 + 둥글게 다듬은 회양목 (사진)
def planter(u, v, lu=3.4, lv=1.3):
    box(u - lu / 2, u + lu / 2, v - lv / 2, v + lv / 2, 0.1, 0.85, H("#4f362c"), top=SOIL)
    for dx in (-lu / 4, lu / 4):
        c = P(u + dx, 0, v)
        m.cyl((c[0], c[2]), 0.48, 0.5, 0.8, 1.6, HEDGE, seg=8, cap=False)
        bush_mark(m, c[0], 1.15, c[2], .6, "hedge", 1.3)
for k in range(3):
    planter(U_GLASS - 2.0 + k * 4.0, VW - CD - 2.2)
for (u0, u1) in ((-36.0, -8.0), (-4.0, U_GLASS - 3.0)):              # 낮은 생울타리
    box(u0 + .2, u1 - .2, -26.95, -26.15, 0.06, 0.72, H("#33472a"), top=H("#3b5230"))                    # 속은 짙게, 겉은 늘푸른 회양목 잎(지도·걸어 보기의 잎 모형)
    for k in range(int((u1 - u0) / .85)):
        c = P(u0 + .45 + k * .85, 0, -26.55); bush_mark(m, c[0], .12, c[2], .66, "hedge", 1.25)
# 가로수 (보도 v≈-40)
for k in range(7):
    c = P(GU0 + 5 + k * 10.5, 0, -40.0)
    tree(m, c[0], c[2], rng, kind="round", h=rng.uniform(7.0, 8.5))
for (u, v) in ((-37, -16), (-37, 12)):
    c = P(u, 0, v); tree(m, c[0], c[2], rng, kind="dark", h=rng.uniform(6.5, 8))
# 광장 가로등
for k in range(6):
    uu = GU0 + 6 + k * 12
    m.beam(P(uu, 0.06, -33.5), P(uu, 7.5, -33.5), 0.16, 0.16, H("#5d646b"))
    m.beam(P(uu, 7.5, -33.5), P(uu, 7.5, -32.3), 0.14, 0.14, H("#5d646b"))
    box(uu - 0.3, uu + 0.3, -32.6, -31.9, 7.2, 7.45, H("#f3f1e4"))
# 키 큰 세로 이름표 (사진: 짙은 기둥, 꼭대기 노란 판)
box(U_GLASS - 6.0, U_GLASS - 5.3, -30.5, -29.6, 0.1, 4.4, H("#2d3338"))
box(U_GLASS - 6.06, U_GLASS - 5.24, -30.56, -29.54, 3.7, 4.35, H("#e3b23c"))
for k in range(5):
    box(U_GLASS - 6.03, U_GLASS - 5.27, -30.53, -30.5, 1.0 + k * 0.5, 1.25 + k * 0.5, H("#c9ccc8"))

OUT = sys.argv[1] if len(sys.argv) > 1 else "city-museum.glb"
m.save(OUT, "city-museum")

# 게임(landmarks-3d.js)은 지도 투영을 three 카메라 투영 행렬에 통째로 넣고 보기 행렬은 단위 행렬로 둬요.
# 그래서 반사광(specular)을 계산할 때 '눈'이 랜드마크 원점(땅 가운데)에 있는 것으로 계산돼, 원점을 등진 큰 벽(큰길 쪽
# 얼룩말 무늬벽)에 실제 시점과 상관없는 뿌연 빛 덩어리가 생겨요. 유리가 아닌 재질만 반사광을 끕니다
# (KHR_materials_specular 0 + KHR_materials_ior 1 → three 의 MeshPhysicalMaterial 반사 0). 유리는 반사를 그대로 둬요.
def _matte_patch(path):
    import json, struct
    b = open(path, "rb").read()
    magic, ver, _ = struct.unpack("<III", b[:12]); jlen, jtype = struct.unpack("<II", b[12:20])
    js = json.loads(b[20:20 + jlen]); rest = b[20 + jlen:]
    for mat in js.get("materials", []):
        if "glass" in mat.get("name", ""): continue
        mat.setdefault("extensions", {}).update({"KHR_materials_specular": {"specularFactor": 0.0}, "KHR_materials_ior": {"ior": 1.0}})
    used = js.setdefault("extensionsUsed", [])
    for e in ("KHR_materials_specular", "KHR_materials_ior"):
        if e not in used: used.append(e)
    j = json.dumps(js, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<III", magic, ver, 20 + len(j) + len(rest)) + struct.pack("<II", len(j), jtype) + j + rest)
_matte_patch(OUT)
