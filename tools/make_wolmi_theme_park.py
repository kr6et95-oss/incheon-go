"""월미테마파크(월미도 문화의거리 남쪽, 박물관역 옆 놀이공원)를 코드로 만듭니다. (AI 생성 아님)

1992년 '마이랜드'로 문을 열었고 2009년 월미테마파크로 새로 열었어요. 바다 쪽 산책로 옆의 대관람차가 월미도의 상징이에요.
  - 대관람차: 하늘색 강철. 바깥 테(두 겹 고리 사이 사다리꼴 이음), 가는 바퀴살, 앞뒤 두 쌍의 벌어진 다리(A자)와 가로대.
    바퀴 바깥에 지붕이 뾰족한 작은 집 모양 곤돌라(빨강·연두·파랑·하늘·노랑)를 매달았어요.
    크기는 사진(사람·곤돌라 크기)으로 어림했어요: 지름 약 30 m, 꼭대기 약 34 m. ('높이 115 m'라는 안내 글도 있지만
    사진과 맞지 않아 쓰지 않았어요.)
  - 하얀 격자 드롭 타워 두 개(꼭대기 분홍·파랑), 바이킹, 회전목마, 디스코팡팡(타가다), 매표소·간이 가게, 바닥 그림, 구경하는 사람들.
참고 자료 (치수·배치는 어림값):
  - 자리: OpenStreetMap way 307542459 (tourism=theme_park, 월미 테마파크, ODbL) 와 위성 사진의 그림자 자리.
  - 모양 참고 사진(모델에 넣지 않음): 위키미디어 공용 "월미놀이공원 대관람차.jpg"(공공누리 1유형),
    "Wolmi Sea Train.jpg"(공공누리 1유형, 드롭 타워·대관람차·박물관역), "Amusementparkwolmido.JPG"(퍼블릭 도메인).
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center (놀이공원 땅 가운데).
사용: python tools/make_wolmi_theme_park.py assets/wolmi-theme-park/wolmi-theme-park.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix
from figures import flat, frame, lathe
from walkkit import Rand, crowd_person, lamp, bench, tree, soft_t

m = Mesh(); rnd = Rand(1992)
C = {k: hexcol(v) for k, v in dict(
    steel="#a6e2f7", steel2="#8ad4f0", steel3="#cdeffa", hub="#7cc6e8", ground="#cfe3d8", ground2="#bdd8cc", paint="#f2d36b", paint2="#f29bb5",
    curb="#9a9f9f", white="#f6f6f2", white2="#dfe3e3", pink="#ff5f9e", blue="#2f7fe0", red="#e2413b", yellow="#ffd23a", green="#7ccf3a",
    cyan="#38c6e8", purple="#8a5fd1", orange="#ff8a2a", wood="#9b6a43", wood2="#7c5233", dark="#2e3338", glass="#4f8aa5", seat="#e8462f",
    roof="#e6e9ea", gold="#f2c14e", fence="#5fb6d6", lamp="#fff2b0", brick="#c98b6b")
.items()}

def ring_pts(cx, cy, cz, r, n, plane="yz", ph0=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + ph0
    return [np.array([cx, cy + r * math.sin(t), cz + r * math.cos(t)]) for t in a]

# ── 바닥: 연한 하늘색 칠 + 그림 무늬, 가장자리 턱 ────────────────────────────
X0, X1, Z0, Z1 = -15.5, 15.5, -32.0, 32.0
for x in np.arange(X0, X1, 2.0):
    for z in np.arange(Z0, Z1, 2.0):
        c = mix(C["ground"], C["ground2"], soft_t(x, z, 1.6))
        m.quad(np.array([x, 0.12, z]), np.array([x + 2, 0.12, z]), np.array([x + 2, 0.12, z + 2]), np.array([x, 0.12, z + 2]), c)
for a, b in (((X0, Z0), (X1, Z0)), ((X1, Z0), (X1, Z1)), ((X1, Z1), (X0, Z1)), ((X0, Z1), (X0, Z0))):
    m.beam((a[0], 0.06, a[1]), (b[0], 0.06, b[1]), 0.3, 0.24, C["curb"])
for k in range(9):                                                         # 바닥에 그린 별·동그라미
    x, z = rnd.u(-12, 12), rnd.u(-28, 28); r = rnd.u(0.8, 1.6); col = C[rnd.pick(["paint", "paint2", "white"])]
    pts = [np.array([x + r * (1 if j % 2 == 0 else 0.45) * math.cos(j * math.pi / 5), 0.13, z + r * (1 if j % 2 == 0 else 0.45) * math.sin(j * math.pi / 5)]) for j in range(10)]
    flat(m, pts, col)

# ── 대관람차 ──────────────────────────────────────────────────────────
WX, WZ, HUB, R = 3.0, 2.0, 18.6, 14.6           # 바퀴 면은 남북(z) 방향, 바퀴 축은 동서(x)
DEP = 1.3                                        # 바퀴 두 면 사이 반폭
N = 28
def wheel_plane(xp):
    outer = ring_pts(xp, HUB, WZ, R, N * 3); inner = ring_pts(xp, HUB, WZ, R - 0.9, N * 3)
    for i in range(N * 3):
        j = (i + 1) % (N * 3)
        m.beam(outer[i], outer[j], 0.22, 0.22, C["steel"]); m.beam(inner[i], inner[j], 0.16, 0.16, C["steel"])
        m.beam(outer[i], inner[i], 0.1, 0.1, C["steel3"])
        if i % 2 == 0: m.beam(outer[i], inner[j], 0.07, 0.07, C["steel3"])
    hub_r = 1.3
    for i in range(N * 2):                                                   # 바퀴살: 허브 → 안쪽 고리 (엇갈려 꼬인 모양)
        a = 2 * math.pi * i / (N * 2); b = a + (0.18 if i % 2 else -0.18)
        p0 = np.array([xp, HUB + hub_r * math.sin(a), WZ + hub_r * math.cos(a)]); p1 = np.array([xp, HUB + (R - 0.9) * math.sin(b), WZ + (R - 0.9) * math.cos(b)])
        m.beam(p0, p1, 0.05, 0.05, C["steel3"])
    mid = ring_pts(xp, HUB, WZ, R * 0.55, N)                                 # 가운데 보조 고리
    for i in range(N): m.beam(mid[i], mid[(i + 1) % N], 0.08, 0.08, C["steel3"])
for xp in (WX - DEP, WX + DEP): wheel_plane(xp)
for i, (pa, pb) in enumerate(zip(ring_pts(WX - DEP, HUB, WZ, R, N), ring_pts(WX + DEP, HUB, WZ, R, N))):
    m.beam(pa, pb, 0.16, 0.16, C["steel2"])                                  # 두 면을 잇는 가로대(곤돌라 축)
def xcyl(x0, x1, y, z, r, col, seg=16):
    a = np.linspace(0, 2 * np.pi, seg + 1)
    for i in range(seg):
        p = [np.array([x, y + r * math.sin(t), z + r * math.cos(t)]) for x, t in ((x0, a[i]), (x1, a[i]), (x1, a[i + 1]), (x0, a[i + 1]))]
        m.quad(*p, col)
    flat(m, [np.array([x0, y + r * math.sin(t), z + r * math.cos(t)]) for t in a[:-1]], col)
    flat(m, [np.array([x1, y + r * math.sin(t), z + r * math.cos(t)]) for t in a[:-1]], col)
xcyl(WX - DEP - 1.2, WX + DEP + 1.2, HUB, WZ, 0.55, C["hub"])                 # 축
xcyl(WX - DEP - 0.25, WX - DEP + 0.25, HUB, WZ, 1.35, C["steel2"]); xcyl(WX + DEP - 0.25, WX + DEP + 0.25, HUB, WZ, 1.35, C["steel2"])
for xs, xl in ((WX - DEP - 1.0, WX - DEP - 3.2), (WX + DEP + 1.0, WX + DEP + 3.2)):   # A자 다리 (바깥으로 벌어짐)
    top = np.array([xs, HUB, WZ])
    for dz in (-10.5, 10.5):
        foot = np.array([xl, 0.12, WZ + dz]); m.beam(foot, top, 0.75, 0.75, C["steel"])
        m.cyl((xl, WZ + dz), 0.9, 0.9, 0.12, 0.6, C["curb"], seg=10)
    m.beam(np.array([xs + (xl - xs) * 0.62, HUB * 0.38, WZ - 6.5]), np.array([xs + (xl - xs) * 0.62, HUB * 0.38, WZ + 6.5]), 0.45, 0.45, C["steel"])
    m.beam(np.array([xs + (xl - xs) * 0.25, HUB * 0.75, WZ - 2.6]), np.array([xs + (xl - xs) * 0.25, HUB * 0.75, WZ + 2.6]), 0.35, 0.35, C["steel"])
m.beam(np.array([WX - DEP - 3.0, 3.0, WZ]), np.array([WX + DEP + 3.0, 3.0, WZ]), 0.4, 0.4, C["steel2"])   # 앞뒤 다리 잇는 아래 가로대
# 곤돌라: 작은 집 모양 (벽 색·지붕 색을 번갈아)
GCOL = [("red", "yellow"), ("green", "red"), ("blue", "yellow"), ("cyan", "blue"), ("yellow", "red"), ("pink", "cyan"), ("purple", "yellow")]
def gondola(c, wall, roof):
    x, y, z = c; w, d, h = 1.5, 1.35, 1.45
    m.box((x, y - h, z), (w, h * 0.42, d), wall)                                   # 아랫벽
    for (u0, u1) in ((-w / 2, w / 2),):
        m.box((x, y - h + h * 0.42, z), (w, 0.08, d), C["white"])
    for sx in (-1, 1):                                                              # 창 기둥
        for sz in (-1, 1): m.beam((x + sx * (w / 2 - 0.06), y - h * 0.58, z + sz * (d / 2 - 0.06)), (x + sx * (w / 2 - 0.06), y - 0.12, z + sz * (d / 2 - 0.06)), 0.1, 0.1, wall)
    m.box((x, y - h * 0.58, z), (w - 0.14, h * 0.46, d - 0.14), C["glass"])        # 창
    m.box((x, y - 0.14, z), (w + 0.1, 0.1, d + 0.1), C["white"])
    for sx in (-1, 1):                                                              # 뾰족 지붕 (양쪽 비탈)
        m.quad(np.array([x - (w / 2 + 0.12), y - 0.05, z + sx * (d / 2 + 0.15)]), np.array([x + (w / 2 + 0.12), y - 0.05, z + sx * (d / 2 + 0.15)]),
               np.array([x + (w / 2 + 0.12), y + 0.6, z]), np.array([x - (w / 2 + 0.12), y + 0.6, z]), roof)
    for sx in (-1, 1):
        m.tri(np.array([x + sx * (w / 2 + 0.12), y - 0.05, z - (d / 2 + 0.15)]), np.array([x + sx * (w / 2 + 0.12), y - 0.05, z + (d / 2 + 0.15)]), np.array([x + sx * (w / 2 + 0.12), y + 0.6, z]), wall)
    m.beam((x, y + 0.6, z), (x, y + 1.1, z), 0.12, 0.12, C["steel2"])
for i, p in enumerate(ring_pts(WX, HUB, WZ, R + 0.25, N)):
    wall, roof = GCOL[i % len(GCOL)]
    gondola(p + np.array([0, -1.05, 0]), C[wall], C[roof])
# 타는 곳: 보라 지붕 + 줄무늬 벽 + 난간
m.box((WX, 0.12, WZ + R + 3.8), (5.5, 0.6, 5.0), C["white2"])
for x0 in np.arange(WX - 2.6, WX + 2.7, 0.65):
    m.box((x0, 0.72, WZ + R + 6.2), (0.32, 2.2, 0.08), C["cyan" if int((x0 - WX) * 2) % 2 else "white"])
m.box((WX, 2.9, WZ + R + 4.3), (6.6, 0.3, 4.6), C["purple"]); m.box((WX, 3.2, WZ + R + 4.3), (5.6, 0.5, 3.6), C["pink"])
for z in np.arange(WZ - 9, WZ + 10, 1.5):
    for x in (WX - 4.8, WX + 4.8):
        m.beam((x, 0.12, z), (x, 1.15, z), 0.05, 0.05, C["fence"])
for x in (WX - 4.8, WX + 4.8):
    m.beam((x, 1.15, WZ - 9), (x, 1.15, WZ + 9), 0.07, 0.07, C["fence"]); m.beam((x, 0.65, WZ - 9), (x, 0.65, WZ + 9), 0.05, 0.05, C["fence"])

# ── 드롭 타워 두 개 (하얀 격자 + 색 꼭대기 + 좌석 고리) ──────────────────────
def drop_tower(x, z, H, cap, seat_y):
    a = 1.25
    corners = [(x - a, z - a), (x + a, z - a), (x + a, z + a), (x - a, z + a)]
    for cx, cz in corners: m.beam((cx, 0.12, cz), (cx, H, cz), 0.22, 0.22, C["white"])
    for y in np.arange(0.12, H - 1, 2.2):
        for i in range(4):
            (ax_, az_), (bx_, bz_) = corners[i], corners[(i + 1) % 4]
            m.beam((ax_, y, az_), (bx_, y, bz_), 0.1, 0.1, C["white2"])
            m.beam((ax_, y, az_), (bx_, y + 2.2, bz_), 0.07, 0.07, C["white2"])
    m.box((x, 0.12, z), (5.0, 0.8, 5.0), C["curb"])
    lathe(m, x, z, [(2.2, H), (2.4, H + 0.8), (2.0, H + 2.4), (1.0, H + 3.0), (0.01, H + 3.3)], C[cap], seg=12)
    for i in range(12):                                                               # 꼭대기 장식 띠
        t = 2 * math.pi * i / 12; m.box((x + 2.42 * math.cos(t), H + 0.2, z + 2.42 * math.sin(t)), (0.3, 0.5, 0.3), C["yellow" if i % 2 else "white"])
    lathe(m, x, z, [(2.6, seat_y), (2.6, seat_y + 1.3)], C["dark"], seg=14)             # 좌석 고리
    for i in range(14):
        t = 2 * math.pi * i / 14
        m.box((x + 2.9 * math.cos(t), seat_y + 0.1, z + 2.9 * math.sin(t)), (0.6, 1.0, 0.6), C["seat" if i % 2 else "orange"])
drop_tower(-9.0, -25.0, 44.0, "pink", 5.0)
drop_tower(-2.0, -27.5, 49.0, "blue", 31.0)

# ── 디스코팡팡 (둥근 그릇 + 가장자리 의자 + 뒤 무대 벽) ───────────────────────
DX, DZ = 9.5, -22.0
lathe(m, DX, DZ, [(5.4, 0.12), (5.6, 0.9), (4.9, 1.3), (0.01, 1.0)], C["red"], seg=28, cols=[C["red"], C["yellow"], C["purple"]])
for i in range(24):
    t = 2 * math.pi * i / 24
    if math.cos(t) > 0.75: continue
    m.box((DX + 4.6 * math.cos(t), 1.3, DZ + 4.6 * math.sin(t)), (0.7, 0.5, 0.7), C["blue"])
m.box((DX + 5.6, 0.12, DZ), (0.6, 5.5, 9.5), C["purple"]); m.box((DX + 5.25, 2.2, DZ), (0.1, 2.4, 7.0), C["yellow"])
m.box((DX + 3.0, 4.6, DZ), (5.2, 0.25, 10.0), C["pink"])

# ── 바이킹 (빨간 A자 받침 + 배) ───────────────────────────────────────────
VX, VZ, VH = -8.5, 19.0, 10.5
for dz in (-2.5, 2.5):
    for sx in (-1, 1): m.beam((VX + sx * 4.2, 0.12, VZ + dz), (VX, VH, VZ + dz), 0.45, 0.45, C["red"])
m.beam((VX, VH, VZ - 2.8), (VX, VH, VZ + 2.8), 0.6, 0.6, C["dark"])
sw = 0.28                                                                             # 한쪽으로 들린 모습
def ship_pt(u, v, y):
    yy = y - VH; uu = u
    c, s = math.cos(sw), math.sin(sw)
    return np.array([VX + uu * c - yy * s, VH + uu * s + yy * c, VZ + v])
for sg in (-1, 1): m.beam(ship_pt(sg * 1.2, 0, VH), ship_pt(sg * 3.5, 0, 3.0), 0.3, 0.3, C["dark"])
hull_u = np.linspace(-6.5, 6.5, 14)
def hull_ring(u):
    k = 1 - (u / 6.8) ** 2; top = 3.0 + 1.6 * (u / 6.5) ** 4
    return [ship_pt(u, -1.6 * k - 0.15, top), ship_pt(u, -1.4 * k, 1.9 + 0.3 * (1 - k)), ship_pt(u, 0, 1.4 + 0.8 * (1 - k)), ship_pt(u, 1.4 * k, 1.9 + 0.3 * (1 - k)), ship_pt(u, 1.6 * k + 0.15, top)]
rings = [hull_ring(u) for u in hull_u]
for a in range(len(rings) - 1):
    for j in range(4):
        m.quad(rings[a][j], rings[a + 1][j], rings[a + 1][j + 1], rings[a][j + 1], C["wood"] if j in (0, 3) else C["wood2"])
for u in np.arange(-5.0, 5.1, 1.2):                                                  # 좌석 줄
    p = ship_pt(u, 0, 2.3); m.box((p[0], p[1], p[2]), (0.45, 0.5, 2.6), C["dark"])
for j, u in enumerate(np.linspace(-6.0, 6.0, 9)):                                    # 방패 무늬
    for v in (-1.75, 1.75):
        p = ship_pt(u, v, 3.1); m.box((p[0], p[1] - 0.3, p[2]), (0.6, 0.6, 0.1), C["yellow" if j % 2 else "blue"])
m.beam(ship_pt(6.4, 0, 3.4), ship_pt(7.4, 0, 6.0), 0.35, 0.35, C["gold"])              # 뱃머리 장식

# ── 회전목마 (줄무늬 천막 지붕 + 기둥 + 말) ─────────────────────────────────
KX_, KZ_ = -8.5, 3.0
m.cyl((KX_, KZ_), 5.0, 5.0, 0.12, 0.55, C["white2"], seg=24)
m.cyl((KX_, KZ_), 0.45, 0.45, 0.55, 4.0, C["gold"], seg=10)
for i in range(16):
    t0, t1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
    col = C["red"] if i % 2 else C["white"]
    p = lambda r, y, t: np.array([KX_ + r * math.cos(t), y, KZ_ + r * math.sin(t)])
    m.tri(p(0.01, 6.2, t0), p(5.4, 4.2, t0), p(5.4, 4.2, t1), col)
    m.quad(p(5.4, 4.2, t0), p(5.4, 3.6, t0), p(5.4, 3.6, t1), p(5.4, 4.2, t1), C["gold"] if i % 2 else C["blue"])
lathe(m, KX_, KZ_, [(0.4, 6.2), (0.15, 6.9), (0.01, 7.0)], C["gold"], seg=8)
for i in range(12):
    t = 2 * math.pi * i / 12; r = 3.6 if i % 2 else 2.4; x, z = KX_ + r * math.cos(t), KZ_ + r * math.sin(t); y = 1.1 + 0.4 * (i % 3)
    m.beam((x, 0.55, z), (x, 3.7, z), 0.06, 0.06, C["gold"])
    yaw = -t + math.pi / 2; R_ = frame(x, z, yaw); col = C[["white", "pink", "yellow", "cyan"][i % 4]]
    def Q(u, v, h): px, pz = R_(u, v); return (px, h, pz)
    m.beam(Q(-0.45, 0, y), Q(0.45, 0, y), 0.36, 0.42, col)                             # 몸
    m.beam(Q(0.4, 0, y + 0.15), Q(0.62, 0, y + 0.6), 0.2, 0.22, col)                   # 목
    m.beam(Q(0.58, 0, y + 0.62), Q(0.85, 0, y + 0.52), 0.18, 0.2, col)                 # 머리
    for su in (-0.35, 0.35):
        m.beam(Q(su, 0, y - 0.1), Q(su + 0.12, 0, y - 0.6), 0.08, 0.08, col)           # 다리

# ── 매표소·간이 가게·간판·가로등·벤치·나무 ─────────────────────────────────
def kiosk(x, z, yaw, col, roofc):
    m.box((x, 0.12, z), (3.2, 2.6, 2.4), col, yaw=yaw); R_ = frame(x, z, yaw)
    fx, fz = R_(0, 1.21); m.box((fx, 1.0, fz), (2.4, 1.1, 0.05), C["glass"], yaw=yaw)
    for sv in (-1, 1):
        a, b = R_(-1.8, sv * 0.2), R_(1.8, sv * 0.2)
        m.quad(np.array([a[0], 3.3, a[1]]), np.array([b[0], 3.3, b[1]]), np.array([b[0] + (R_(1.8, sv * 1.6)[0] - b[0]), 2.6, b[1] + (R_(1.8, sv * 1.6)[1] - b[1])]),
               np.array([a[0] + (R_(-1.8, sv * 1.6)[0] - a[0]), 2.6, a[1] + (R_(-1.8, sv * 1.6)[1] - a[1])]), roofc)
kiosk(12.0, 8.0, -math.pi / 2, C["yellow"], C["red"]); kiosk(12.0, 14.0, -math.pi / 2, C["white"], C["blue"])
kiosk(-12.5, -12.0, math.pi / 2, C["pink"], C["white"]); kiosk(11.5, -6.5, -math.pi / 2, C["cyan"], C["yellow"])
# 동쪽 입구 문 + 간판 (월미테마파크)
gz = 24.0
for dz in (-3.2, 3.2): m.cyl((15.2, gz + dz), 0.35, 0.35, 0.12, 5.4, C["purple"], seg=10)
m.box((15.2, 4.6, gz), (0.5, 1.4, 7.8), C["pink"]); m.box((15.5, 4.85, gz), (0.06, 0.9, 6.6), C["white"])
for k in range(5): m.box((15.55, 5.0, gz - 2.6 + k * 1.3), (0.05, 0.6, 0.9), C[["red", "yellow", "green", "blue", "purple"][k]])
lathe(m, 15.2, gz - 3.2, [(0.6, 5.4), (0.01, 6.6)], C["yellow"], seg=8); lathe(m, 15.2, gz + 3.2, [(0.6, 5.4), (0.01, 6.6)], C["yellow"], seg=8)
for x, z in ((-13.5, -4.0), (-13.5, 10.0), (13.5, 1.0), (13.5, 20.0), (-13.5, 28.0), (8.0, -30.0)): lamp(m, x, z, y=0.12)
for x, z, yaw in ((12.8, -14.5, math.pi / 2), (-3.0, 12.0, 0.0), (-13.0, 23.0, math.pi / 2), (6.0, 26.0, 0.0)): bench(m, x, z, yaw, y=0.12)
for x, z in ((-13.0, -18.0), (13.5, 28.5), (-2.0, 29.5), (13.8, -29.5)): tree(m, x, z, rnd, kind="round", y=0.12, scale=0.85)
# 사람들 (구경하는 사람·줄 선 사람)
spots = [(WX + rnd.u(-6, 6), rnd.u(18, 23)) for _ in range(8)] + [(rnd.u(-4, 13), rnd.u(-30, 30)) for _ in range(22)] + [(rnd.u(-13, -3), rnd.u(-20, -10)) for _ in range(6)]
for x, z in spots:
    if abs(x - KX_) ** 2 + (z - KZ_) ** 2 < 32 or (abs(x - DX) < 6 and abs(z - DZ) < 6) or (abs(x - VX) < 5 and abs(z - VZ) < 8): continue
    if abs(x - WX) < 5 and abs(z - WZ) < 11: continue
    crowd_person(m, x, z, rnd.u(0, 6.28), rnd, y=0.12)

m.save(sys.argv[1] if len(sys.argv) > 1 else "wolmi-theme-park.glb", "wolmi-theme-park")
