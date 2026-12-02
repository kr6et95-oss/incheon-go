"""수도국산 달동네박물관(2026년 증축·재개관 뒤의 모습)을 코드로 만듭니다. (AI 생성 아님)

재개관 뒤 사진을 눈으로 보고 따랐고, 평면은 지도 건물 윤곽(남쪽으로 뾰족한 쐐기 + 서쪽으로 둥근 벽)에 맞췄습니다.
- 남쪽 끝으로 뾰족하게 모이는 크림색 패널 벽(아래는 짙은 갈색 띠)과 그 안의 회색 콘크리트 벽
- 둥글게 휘는 크림색 낮은 건물(옛 박물관 자리), 지붕 잔디와 열쇠 구멍 모양 마당
- 회색 옹벽 위의 검은 데크와 흰 의자, 뒤쪽 잔디 단과 흰 난간 경사로
- 주황 벽돌 기둥 + 검은 유리의 2층 본관, 세로 살 흰 난간 띠, 바깥 계단 두 개, 맨 위 흰 다각형 탑
- 앞마당의 유리 엘리베이터, 뒤쪽 놀이터의 파란 그늘막
좌표: x = 남쪽(+), z = 서쪽(+, 사진을 찍은 쪽), 원점 = 카카오맵의 박물관 좌표. 높이는 어림값입니다.
사용: python3 tools/make_sudoguksan_museum.py assets/sudoguksan-museum/sudoguksan-museum.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh()
CREAM, CREAM2, JOINT, BROWN = hexcol("#e3d7ae"), hexcol("#d6ca9f"), hexcol("#c4b88e"), hexcol("#4d4034")
CONC, CONC2, WHITE, WHITE2, RIB = hexcol("#b7b6b0"), hexcol("#a5a49e"), hexcol("#f2f2ee"), hexcol("#dcdcd6"), hexcol("#c9c9c3")
BRICK, GLASS, DECK, LAWN, PAVE, RED = hexcol("#c26a2c"), hexcol("#1f2a33"), hexcol("#4b4743"), hexcol("#a89a62"), hexcol("#c9c6bd"), hexcol("#c8402f")
BLUE, SKY, EGLASS = hexcol("#3f7fc4"), hexcol("#9cc9e6"), hexcol("#9fd0c2")

def wall(a, b, y0, y1, col, th=0.5, base=None, joints=False, y1b=None):
    """a→b 를 잇는 곧은 벽. base=아래 짙은 띠 높이, joints=패널 줄눈, y1b=b 쪽 끝 높이(기울어진 윗선)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; n = np.array([d[1], -d[0]])
    y1b = y1 if y1b is None else y1b
    def ring(y, t):  # t=0 a 쪽, t=1 b 쪽
        p = a + (b - a) * t; return [np.array([p[0] + n[0] * s, y, p[1] + n[1] * s]) for s in (th / 2, -th / 2)]
    A0, B0, A1, B1 = ring(y0, 0), ring(y0, 1), ring(y1, 0), ring(y1b, 1)
    for s in (0, 1): m.quad(A0[s], B0[s], B1[s], A1[s], col)
    m.quad(A1[0], B1[0], B1[1], A1[1], CREAM2 if col is CREAM else col); m.quad(A0[0], A0[1], A1[1], A1[0], col); m.quad(B0[0], B0[1], B1[1], B1[0], col)
    if base:
        for s in (th / 2 + 0.04, -th / 2 - 0.04):
            p, q = a + n * s, b + n * s; m.quad(np.array([p[0], y0, p[1]]), np.array([q[0], y0, q[1]]), np.array([q[0], y0 + base, q[1]]), np.array([p[0], y0 + base, p[1]]), BROWN)
    if joints:
        for s in (th / 2 + 0.03, -th / 2 - 0.03):
            for t in np.arange(2.4, L, 2.4):
                p = a + d * t + n * s; top = y1 + (y1b - y1) * t / L
                m.beam((p[0], y0 + (base or 0), p[1]), (p[0], top, p[1]), 0.07, 0.07, JOINT)
            for y in np.arange(y0 + (base or 0) + 1.3, min(y1, y1b), 1.3):
                p, q = a + n * s, b + n * s; m.beam((p[0], y, p[1]), (q[0], y, q[1]), 0.07, 0.07, JOINT)

def poly(ring, y0, y1, side, top):
    """볼록하지 않아도 되는 낮은 덩어리: 옆면 + 부채꼴 윗면(가운데 점 기준)."""
    lo = [np.array([x, y0, z]) for x, z in ring]; hi = [np.array([x, y1, z]) for x, z in ring]; n = len(ring)
    for j in range(n): m.quad(lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j], side)
    c = np.mean(hi, axis=0)
    for j in range(n): m.tri(c, hi[j], hi[(j + 1) % n], top)

def ribband(cx, y, cz, w, h, d):
    """세로 살이 촘촘한 흰 난간 띠."""
    m.box((cx, y, cz), (w, h, d), WHITE2, top=PAVE)
    for x in np.arange(cx - w / 2 + 0.3, cx + w / 2, 0.6):
        m.box((x, y, cz + d / 2 + 0.05), (0.22, h, 0.12), WHITE); m.box((x, y, cz - d / 2 - 0.05), (0.22, h, 0.12), WHITE)
    for z in np.arange(cz - d / 2 + 0.3, cz + d / 2, 0.6):
        m.box((cx + w / 2 + 0.05, y, z), (0.12, h, 0.22), WHITE); m.box((cx - w / 2 - 0.05, y, z), (0.12, h, 0.22), WHITE)

def storey(cx, y, cz, w, d, h):
    """검은 유리 + 주황 벽돌 기둥 층."""
    m.box((cx, y, cz), (w, h, d), GLASS)
    for x in np.linspace(cx - w / 2, cx + w / 2, int(w // 4.2) + 1):
        for z in (cz + d / 2 + 0.05, cz - d / 2 - 0.05): m.box((x, y, z), (1.3, h, 0.5), BRICK)
    for z in np.linspace(cz - d / 2, cz + d / 2, int(d // 4.2) + 1):
        for x in (cx + w / 2 + 0.05, cx - w / 2 - 0.05): m.box((x, y, z), (0.5, h, 1.3), BRICK)
    for x in np.arange(cx - w / 2 + 1.05, cx + w / 2, 1.05): m.box((x, y, cz + d / 2 + 0.03), (0.06, h, 0.06), hexcol("#59636b"))

def stair(a, b, w, rail=WHITE, accent=None):
    a, b = np.array(a, float), np.array(b, float); n = 14; d = b - a; hd = np.array([d[0], 0, d[2]]); L = np.linalg.norm(hd); hd /= L; side = np.array([hd[2], 0, -hd[0]])
    yaw = np.arctan2(-hd[2], hd[0])
    for k in range(n):
        p = a + d * (k + 0.5) / n; m.box((p[0], p[1] - 0.25, p[2]), (L / n + 0.03, 0.5, w), PAVE, yaw=yaw)
    m.quad(*(np.array(q) for q in (a + side * w / 2 - [0, 0.6, 0], a - side * w / 2 - [0, 0.6, 0], b - side * w / 2 - [0, 0.6, 0], b + side * w / 2 - [0, 0.6, 0])), WHITE2)
    for s, col in ((w / 2, rail), (-w / 2, accent or rail)):
        m.beam(a + side * s + [0, 0.45, 0], b + side * s + [0, 0.45, 0], 0.16, 1.5, col)

# ── 1. 남쪽으로 뾰족한 쐐기 벽 ─────────────────────────────────────────
T, A, R = (25.5, -7.5), (-5.5, 14.0), (5.0, -11.5)
wall(A, T, 0, 7.0, CREAM, base=1.1, joints=True)
d = np.array(T) - np.array(A); d /= np.linalg.norm(d)                                   # 끝의 비스듬한 뱃머리
tip0, tip1 = np.array([T[0], 1.1, T[1]]), np.array([T[0] + d[0] * 2.6, 7.0, T[1] + d[1] * 2.6])
m.tri(np.array([T[0], 7.0, T[1]]), tip0, tip1, CREAM); m.tri(np.array([T[0], 7.0, T[1]]), tip1, tip0, CREAM)
wall(R, T, 0, 6.2, CONC, th=0.45, y1b=5.0)
poly([A, T, R, (-2.0, 2.0)], 0, 0.35, PAVE, PAVE)                                       # 벽 사이 마당
for k in range(6): m.box((3.0, 0.35 + 0.5 * k, -2.0 - 0.9 * k), (5.0, 0.5, 0.95), PAVE, yaw=np.radians(35))

# ── 2. 둥글게 휘는 크림색 낮은 건물 (옛 박물관) ────────────────────────
OUT = [(-5.5, 14.0), (-10, 15.8), (-14, 17.0), (-19, 17.6), (-27, 18.0), (-33, 17.8), (-37, 16.4), (-40, 14.2), (-43, 11.0), (-45, 7.0), (-46, 1.0), (-46, -5.0)]
ring = OUT + [(-34, -5.0), (-6, 2.0)]
poly(ring, 0, 6.6, CREAM, LAWN)
for a, b in zip(OUT[:-1], OUT[1:]): wall(a, b, 0, 7.4, CREAM, th=0.4, base=1.1, joints=True)
LOW = [(x + (x + 24) * 0.07 + 0.0, z + 3.0) for x, z in OUT[1:9]]                       # 앞의 낮은 둥근 단
poly(LOW + [(x, z) for x, z in OUT[8:0:-1]], 0, 2.8, CREAM, hexcol("#8a8f62"))
for a, b in zip(LOW[:-1], LOW[1:]): wall(a, b, 0, 3.0, CREAM, th=0.3, base=0.9)
m.box((-24.0, 3.4, 18.35), (9.0, 2.0, 0.25), BROWN, yaw=np.radians(-2)); m.box((-24.0, 4.0, 18.5), (7.0, 0.5, 0.08), WHITE, yaw=np.radians(-2))   # 간판
m.cyl((-13.0, 9.5), 3.6, 3.6, 6.6, 6.72, PAVE, seg=24); m.cyl((-13.0, 9.5), 1.3, 1.3, 6.72, 7.0, CONC, seg=16, top=CONC2)   # 열쇠 구멍 마당
m.box((-9.2, 6.6, 9.0), (6.0, 0.13, 3.0), PAVE, yaw=np.radians(8)); m.box((-9.5, 6.6, 12.0), (7.0, 0.5, 0.4), CONC, yaw=np.radians(22))
m.box((-46.2, 0, 1.0), (0.3, 3.4, 7.0), GLASS); m.box((-46.5, 3.4, 1.0), (1.6, 0.25, 8.0), WHITE)                           # 서북쪽 출입구
# 왼쪽 흰 덩어리
poly([(-46, -5), (-46, 4), (-44.5, 8), (-41, 10), (-36, 10), (-36, -5)], 6.6, 10.6, WHITE, PAVE)
for z in (0.0, 3.0): m.box((-46.1, 7.6, z), (0.2, 1.8, 0.9), GLASS)
m.box((-41, 7.2, 10.1), (2.2, 2.6, 0.2), BRICK)

# ── 3. 회색 옹벽 + 검은 데크 + 흰 의자 ────────────────────────────────
DK = [(-36, -5.0), (-36, 3.5), (-8, 3.5), (3.0, -8.0), (-10, -8.0)]
poly(DK, 6.6, 9.0, CONC, DECK)
wall((-36, 3.5), (-8, 3.5), 6.6, 9.9, CONC, th=0.4); wall((-8, 3.5), (3.0, -8.0), 6.6, 9.9, CONC, th=0.4)
for i in range(6):
    for j in range(3):
        x, z = -22 + i * 2.1 + j * 0.5, 1.6 - j * 1.9
        m.box((x, 9.0, z), (1.0, 0.45, 1.0), WHITE); m.box((x, 9.45, z - 0.4), (1.0, 0.5, 0.2), WHITE)
for x in np.arange(-34, -8, 2.0): m.beam((x, 9.9, 3.5), (x, 10.9, 3.5), 0.06, 0.06, hexcol("#6c7377"))
m.beam((-36, 10.9, 3.5), (-8, 10.9, 3.5), 0.07, 0.07, hexcol("#6c7377"))

# ── 4. 뒤쪽 잔디 단과 흰 난간 경사로 ───────────────────────────────────
BK = [(-41, -21.5), (-28, -20.5), (-10, -17.5), (4, -13.5), (8, -12.5), (25.5, -7.5)]
poly([(-10, -8.0), (3.0, -8.0), (5.0, -11.5), (4, -13.5), (-10, -17.5)], 0, 8.8, CONC, LAWN)
HB = [11.0, 10.6, 9.9, 8.6, 7.6, 5.2]
for (a, b), h0, h1 in zip(zip(BK[:-1], BK[1:]), HB[:-1], HB[1:]):
    wall(a, b, 0, h0, WHITE2, th=0.45, y1b=h1)
    pa, pb = np.array([a[0], h0 + 0.9, a[1]]), np.array([b[0], h1 + 0.9, b[1]]); m.beam(pa, pb, 0.08, 0.08, WHITE)
    for t in np.linspace(0, 1, 6): p = pa + (pb - pa) * t; m.beam(p - [0, 0.9, 0], p, 0.08, 0.08, WHITE)
wall((-46, -5.0), (-41, -21.5), 0, 9.0, WHITE2, th=0.45)

# ── 5. 본관: 주황 기둥 + 검은 유리 2층, 흰 난간 띠, 옥상 탑 ────────────
poly([(-41, -21), (-10, -17.3), (-10, -8.0), (-36, -5.0), (-45, -5.0)], 0, 9.0, WHITE2, DECK)   # 1층 받침
storey(-24.5, 9.0, -13.0, 25, 10.5, 4.3)
ribband(-24.5, 13.3, -13.0, 28.4, 1.7, 13.4)
storey(-29.5, 15.0, -13.5, 15, 9.0, 4.0)
ribband(-29.5, 19.0, -13.5, 18.0, 1.6, 12.0)
for x in np.arange(-38, -21, 1.6): m.beam((x, 20.6, -7.6), (x, 21.6, -7.6), 0.05, 0.05, hexcol("#7e8a90"))   # 옥상 유리 난간
m.beam((-38.4, 21.6, -7.6), (-20.6, 21.6, -7.6), 0.06, 0.06, hexcol("#7e8a90"))
# 탑: 아래는 곧고 위는 앞·뒤가 안으로 기우는 흰 다면체
x0, x1, zf, zb = -35.0, -26.0, -9.6, -17.4
m.box(((x0 + x1) / 2, 20.6, (zf + zb) / 2), (x1 - x0, 2.6, zf - zb), WHITE)
P = lambda x, y, z: np.array([x, y, z])
y0, y1, zf2, zb2, xa, xb = 23.2, 27.4, -11.6, -16.2, x0 + 0.8, x1 - 0.8
m.quad(P(x0, y0, zf), P(x1, y0, zf), P(xb, y1, zf2), P(xa, y1, zf2), hexcol("#fbfbf8")); m.quad(P(x1, y0, zb), P(x0, y0, zb), P(xa, y1, zb2), P(xb, y1, zb2), WHITE2)
m.quad(P(x1, y0, zf), P(x1, y0, zb), P(xb, y1, zb2), P(xb, y1, zf2), WHITE); m.quad(P(x0, y0, zb), P(x0, y0, zf), P(xa, y1, zf2), P(xa, y1, zb2), WHITE)
m.quad(P(xa, y1, zf2), P(xb, y1, zf2), P(xb, y1, zb2), P(xa, y1, zb2), RIB)
for k in range(7): m.box((x0 - 0.06, 21.0 + k * 0.75, -13.5), (0.15, 0.4, 5.0), RIB)   # 왼쪽 면 루버
m.box((-31.5, 20.6, zf + 0.06), (1.2, 2.3, 0.12), GLASS); m.box((-28.6, 21.4, zf + 0.06), (0.9, 1.3, 0.12), GLASS)
for x in np.arange(x0 + 1.5, x1, 1.5): m.beam((x, y0, zf + 0.02), (x + (((xa + xb) / 2 - x) * 0.09), y1, zf2 + 0.02), 0.05, 0.05, RIB)

# ── 6. 바깥 계단 두 개 ─────────────────────────────────────────────────
stair((-14.0, 9.0, -5.6), (-33.0, 15.0, -5.6), 2.6, accent=RED)                       # 데크 → 2층 테라스
m.box((-36.0, 14.7, -6.2), (6.0, 0.3, 4.2), PAVE)
stair((-39.6, 15.0, -7.0), (-39.6, 20.6, -19.0), 2.6)                                 # 2층 → 옥상
for p in ((-36.5, -4.2), (-39.6, -13.0), (-24.0, -4.2)): m.beam((p[0], 6.6, p[1]), (p[0], 14.6 if p[0] > -39 else 17.5, p[1]), 0.4, 0.4, WHITE)

# ── 7. 앞마당 유리 엘리베이터, 뒤쪽 놀이터 파란 그늘막 ─────────────────
m.box((-19.0, 0, 27.0), (7.5, 5.6, 5.5), EGLASS, top=hexcol("#c9e6dc"), yaw=np.radians(12))
for sx in (-3.6, 0, 3.6):
    for sz in (-2.7, 2.7):
        c, s = np.cos(np.radians(12)), np.sin(np.radians(12)); m.beam((-19 + sx * c + sz * s, 0, 27 - sx * s + sz * c), (-19 + sx * c + sz * s, 5.7, 27 - sx * s + sz * c), 0.16, 0.16, hexcol("#7f9a92"))
for k in range(4):
    x = 12.0 + k * 3.6; z = -19.0 + k * 1.2
    for dz in (-2.6, 2.6): m.beam((x, 0, z + dz), (x, 3.6, z + dz), 0.22, 0.22, BLUE)
    m.beam((x, 3.6, z - 2.6), (x, 3.6, z + 2.6), 0.22, 0.22, BLUE)
    if k < 3: m.quad(P(x, 3.75, z - 2.6), P(x, 3.75, z + 2.6), P(x + 3.6, 3.75, z + 3.8), P(x + 3.6, 3.75, z - 1.4), SKY)
m.save(sys.argv[1] if len(sys.argv) > 1 else "sudoguksan-museum.glb", "sudoguksan-museum")
