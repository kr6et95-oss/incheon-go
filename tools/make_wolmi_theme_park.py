"""월미테마파크(월미도 문화의거리 남쪽, 박물관역 옆 놀이공원)를 코드로 만듭니다. (AI 생성 아님)

1992년 '마이랜드'로 문을 열었고 2009년 월미테마파크로 새로 열었어요. 바다 쪽 산책로 옆의 대관람차가 월미도의 상징이에요.
  - 대관람차: 하늘색 강철. 바깥 테(두 겹 고리 사이 사다리꼴 이음), 가는 바퀴살, 앞뒤 두 쌍의 벌어진 다리(A자)와 가로대.
    바퀴 바깥에 지붕이 뾰족한 작은 집 모양 곤돌라(빨강·연두·파랑·하늘·노랑)를 매달았어요.
    크기는 사진(사람·곤돌라 크기)으로 어림했어요: 지름 약 30 m, 꼭대기 약 34 m. ('높이 115 m'라는 안내 글도 있지만
    사진과 맞지 않아 쓰지 않았어요.)
  - 하얀 격자 드롭 타워 두 개(꼭대기 분홍·파랑), 바이킹, 회전목마, 디스코팡팡(타가다), 매표소·간이 가게, 바닥 그림, 구경하는 사람들.
  - 디스코팡팡(타가다): 월미도의 명물. 기울어진 둥근 그릇·등받이 의자·탄 사람들, 그림 무대 벽, DJ 부스, '디스코팡팡' 글자판, 전등 기둥·스피커.
  - 바다를 마주한 산책로: 놀이공원 서쪽~북쪽 바닷가 약 430 m (돌 바닥, 난간, 두 갈래 둥근 등, 벤치, 그늘막, 화분 나무, 사람들, 테트라포드).
    산책로 안쪽~상가 앞(월미문화로 거리, 바다열차 아래)까지 돌 바닥을 이어 깔고 가로등·파라솔 자리·간식 수레·사람들을 놓았어요.
참고 자료 (치수·배치는 어림값):
  - 자리: OpenStreetMap way 307542459 (tourism=theme_park, 월미 테마파크, ODbL) 와 위성 사진의 그림자 자리.
  - 모양 참고 사진(모델에 넣지 않음): 위키미디어 공용 "월미놀이공원 대관람차.jpg"(공공누리 1유형),
    "Wolmi Sea Train.jpg"(공공누리 1유형, 드롭 타워·대관람차·박물관역), "Amusementparkwolmido.JPG"(퍼블릭 도메인).
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center (놀이공원 땅 가운데).
사용: python tools/make_wolmi_theme_park.py assets/wolmi-theme-park/wolmi-theme-park.glb  (넓어서 200 m 칸으로 나눠 저장)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix, save_tiles
from figures import flat, frame, lathe, sphere, seated_person, standing_person, SKIN, HAIR, HAIR_STYLES
from walkkit import Rand, crowd_person, lamp, bench, tree, soft_t, place, hangul_text, _GLYPHS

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
N_WHEEL0 = len(m.i)                              # 걸어 보기용 표시: 여기부터 도는 바퀴(바퀴 두 면·가로대·허브)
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
N_WHEEL1 = len(m.i)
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
GONDS = []                                       # 걸어 보기용 표시: 곤돌라마다 (시작, 끝, 매단 점)
for i, p in enumerate(ring_pts(WX, HUB, WZ, R + 0.25, N)):
    wall, roof = GCOL[i % len(GCOL)]; i0 = len(m.i)
    gondola(p + np.array([0, -1.05, 0]), C[wall], C[roof]); GONDS.append((i0, len(m.i), p.copy()))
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
    i0 = len(m.i)
    lathe(m, x, z, [(2.6, seat_y), (2.6, seat_y + 1.3)], C["dark"], seg=14)             # 좌석 고리
    for i in range(14):
        t = 2 * math.pi * i / 14
        m.box((x + 2.9 * math.cos(t), seat_y + 0.1, z + 2.9 * math.sin(t)), (0.6, 1.0, 0.6), C["seat" if i % 2 else "orange"])
    DROPS.append((i0, len(m.i), x, z, seat_y, H))
DROPS = []                                       # 걸어 보기용 표시: 오르내리는 좌석 고리
drop_tower(-9.0, -25.0, 44.0, "pink", 5.0)
drop_tower(-2.0, -27.5, 49.0, "blue", 31.0)

# ── 디스코팡팡 (타가다) — 월미도의 상징 놀이기구 ──────────────────────────────
# 둥근 그릇(지름 약 10 m)이 기울어진 채 튀어 오르고, 가장자리 등받이 의자에 빙 둘러앉아 버텨요.
# 뒤에는 그림을 그린 높은 무대 벽과 DJ 부스(DJ 가 말로 분위기를 띄우는 것이 월미도 디스코팡팡의 자랑),
# 꼭대기에 '디스코팡팡' 글자판·별 장식, 양옆에 색 전등 기둥과 스피커, 앞에는 구경꾼 난간.
# 모양 참고(모델에 넣지 않음): 위키미디어 공용 "Tagada, Wiener Prater 1.jpg"·"Tagadà.jpg".
BX, BZ = 6.4, -21.4                     # 그릇 가운데. 무대 벽은 동쪽, 그릇은 서쪽(산책로·관람차 쪽)으로 열려 있어요
DX, DZ = BX, BZ
BT = 0.12 + 1.0                         # 받침 무대 윗면 높이
TILT = 0.2                             # 그릇 기울기 (동쪽이 들림)
D = {k: hexcol(v) for k, v in dict(
    mag="#e62f8f", mag2="#c41f76", pink2="#ff6fb5", violet="#7a2fd0", deep="#3a1f9e", navy="#1f2a7a", fblue="#1f4fd0",
    fblue2="#2a6fe0", chrome="#d9dde0", chrome2="#b9bfc4", steel="#4a4f57", deck="#b9b3a9", deck2="#a9a397", lime="#9be03a",
    speaker="#232428", cone="#55585e", ball="#e4e7ea", ball2="#aeb4ba", star="#ffe14d", star2="#ff7a1f", white="#fbfbf6").items()}

def band(mm, cx, cz, r0, y0, r1, y1, seg, colf, a0=0.0, a1=2 * math.pi):
    """원(cx, cz) 둘레 띠. colf(i) 가 None 이면 그 칸은 비워요."""
    for i in range(seg):
        col = colf(i)
        if col is None: continue
        t0, t1 = a0 + (a1 - a0) * i / seg, a0 + (a1 - a0) * (i + 1) / seg
        P = lambda r, y, t: np.array([cx + r * math.cos(t), y, cz + r * math.sin(t)])
        mm.quad(P(r0, y0, t0), P(r0, y0, t1), P(r1, y1, t1), P(r1, y1, t0), col)

def star_pts(cx, cy, z, r_out, r_in, n, ph=math.pi / 2):
    return [np.array([cx + (r_out if j % 2 == 0 else r_in) * math.cos(ph + j * math.pi / n), cy + (r_out if j % 2 == 0 else r_in) * math.sin(ph + j * math.pi / n), z]) for j in range(2 * n)]

def face_yaw(t):
    """둘레 각 t 자리에 세운 판(앞 = 로컬 +z)이 그릇 가운데를 보게 하는 yaw."""
    return math.atan2(-math.cos(t), -math.sin(t))

def arcp(r, t, y=0.0): return np.array([BX + r * math.cos(t), y, BZ + r * math.sin(t)])

# 받침 무대: 둥근 단 + 노랑·분홍 무늬 옆판 + 노란 안전띠 + 앞 계단
SEGB = 40
band(m, BX, BZ, 6.4, 0.12, 6.4, BT, SEGB, lambda i: [C["yellow"], D["mag"], C["yellow"], D["violet"]][i % 4])
band(m, BX, BZ, 6.45, BT - 0.12, 6.45, BT, SEGB, lambda i: C["gold"])
band(m, BX, BZ, 6.4, BT, 5.9, BT, SEGB, lambda i: C["yellow"] if i % 2 else D["speaker"])
band(m, BX, BZ, 5.9, BT, 0.01, BT, SEGB, lambda i: D["deck"] if i % 2 else D["deck2"])
for k in range(5):                                                                  # 계단 (서쪽)
    h = BT - 0.12 - k * 0.2
    m.box((BX - 6.3 - k * 0.38, 0.12, BZ), (0.4, h, 3.4), D["deck2"] if k % 2 else D["deck"])
    m.box((BX - 6.3 - k * 0.38 - 0.19, 0.12 + h - 0.03, BZ), (0.05, 0.04, 3.4), C["yellow"])
for sz in (-1, 1):
    m.beam((BX - 8.0, 0.12 + 0.95, BZ + sz * 1.75), (BX - 6.2, BT + 0.95, BZ + sz * 1.75), 0.06, 0.06, D["chrome"])
    for xx, yy in ((BX - 8.0, 0.12), (BX - 6.2, BT)): m.beam((xx, yy, BZ + sz * 1.75), (xx, yy + 0.95, BZ + sz * 1.75), 0.06, 0.06, D["chrome"])
# 무대 위 은색 울타리 (계단 자리는 열어 둠)
GATE = math.radians(15)
fence_t = [t for t in np.linspace(math.pi + GATE, 3 * math.pi - GATE, 34)]
for t0, t1 in zip(fence_t[:-1], fence_t[1:]):
    a, b = arcp(5.75, t0), arcp(5.75, t1)
    for yy in (0.55, 1.05): m.beam(a + [0, BT + yy, 0], b + [0, BT + yy, 0], 0.05, 0.05, D["chrome"])
    m.beam(a + [0, BT, 0], a + [0, BT + 1.05, 0], 0.06, 0.06, D["chrome2"])
m.cyl((BX, BZ), 1.1, 0.9, BT, BT + 0.9, D["steel"], seg=14)                          # 가운데 기둥(튀어 오르게 하는 유압 받침)

# 그릇 (제자리에서 만들어 기울여 붙여요)
bw = Mesh(); SEG = 48; GAP = {23, 24, 25}                                           # 서쪽(앞) 한 칸은 타고 내리는 문
o = lambda c: (lambda i: c)
band(bw, 0, 0, 0.9, 0.0, 4.3, 0.55, SEG, o(D["steel"]))                             # 아래 받침 판
band(bw, 0, 0, 4.3, 0.55, 4.85, 0.78, SEG, o(D["navy"]))
band(bw, 0, 0, 4.85, 0.78, 4.95, 0.86, SEG, o(C["gold"]))
band(bw, 0, 0, 4.95, 0.86, 5.05, 1.34, SEG, lambda i: [C["yellow"], D["mag"], C["yellow"], D["violet"]][i % 4])   # 바깥 치마
for i in range(0, SEG, 2):                                                          # 치마의 둥근 전구
    t = 2 * math.pi * (i + 0.5) / SEG
    bw.box((5.08 * math.cos(t), 1.03, 5.08 * math.sin(t)), (0.12, 0.12, 0.12), C["white"] if i % 4 else C["lamp"])
band(bw, 0, 0, 5.05, 1.34, 5.0, 1.44, SEG, o(C["gold"]))
band(bw, 0, 0, 5.0, 1.44, 4.45, 1.44, SEG, o(D["mag2"]))                            # 가장자리 윗면
band(bw, 0, 0, 3.75, 0.95, 0.01, 0.95, SEG, lambda i: D["fblue"] if i % 2 else D["fblue2"])   # 바닥 (파랑 햇살 무늬)
flat(bw, star_pts(0, 0.0, 0, 2.0, 0.85, 8), C["yellow"]); bw.p[-48:] = [np.array([p[0], 0.97, p[1]]) for p in bw.p[-48:]]
flat(bw, [np.array([0.75 * math.cos(t), 0.98, 0.75 * math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], D["mag"])
for i in range(8):                                                                  # 바닥 둘레 별
    t = 2 * math.pi * i / 8 + 0.2; cx_, cz_ = 2.95 * math.cos(t), 2.95 * math.sin(t)
    pts = star_pts(cx_, cz_, 0, 0.42, 0.18, 5); flat(bw, [np.array([p[0], 0.965, p[1]]) for p in pts], C["white"] if i % 2 else C["yellow"])
seat_c = lambda i: None if i in GAP else (C["pink"] if i % 2 else D["pink2"])
band(bw, 0, 0, 3.75, 0.95, 3.75, 1.45, SEG, lambda i: None if i in GAP else D["mag"])        # 의자 앞판
band(bw, 0, 0, 3.75, 1.45, 4.3, 1.45, SEG, seat_c)                                           # 방석
band(bw, 0, 0, 4.28, 1.45, 4.3, 2.2, SEG, lambda i: None if i in GAP else (D["mag"] if i % 2 else D["mag2"]))   # 등받이 (칸마다 누빈 쿠션)
band(bw, 0, 0, 4.45, 1.44, 4.45, 2.2, SEG, lambda i: None if i in GAP else D["violet"])     # 등받이 뒤
band(bw, 0, 0, 4.3, 2.2, 4.45, 2.2, SEG, lambda i: None if i in GAP else D["mag2"])         # 등받이 윗면
for i in range(SEG):                                                                # 은색 손잡이 고리 + 받침대
    if i in GAP or (i + 1) % SEG in GAP: continue
    t0, t1 = 2 * math.pi * i / SEG, 2 * math.pi * (i + 1) / SEG
    a = np.array([4.37 * math.cos(t0), 2.55, 4.37 * math.sin(t0)]); b = np.array([4.37 * math.cos(t1), 2.55, 4.37 * math.sin(t1)])
    bw.beam(a, b, 0.07, 0.07, D["chrome"])
    if i % 3 == 0: bw.beam(np.array([4.37 * math.cos(t0), 2.2, 4.37 * math.sin(t0)]), a, 0.06, 0.06, D["chrome2"])
for i in sorted(GAP)[:1] + sorted(GAP)[-1:]:                                         # 문 양옆 기둥
    t = 2 * math.pi * (i + (0 if i == min(GAP) else 1)) / SEG
    bw.beam(np.array([4.37 * math.cos(t), 0.95, 4.37 * math.sin(t)]), np.array([4.37 * math.cos(t), 2.55, 4.37 * math.sin(t)]), 0.09, 0.09, D["chrome"])
SH = ["#3f6fb5", "#e07a5f", "#ffb703", "#e9edf2", "#2a9d8f", "#e63946", "#6d597a", "#81b29a", "#f2cc8f", "#222831"]
PA = ["#2f3b4c", "#4a5568", "#2b4a6b", "#c9b79c", "#1d1f22"]
for i in range(1, SEG, 2):                                                          # 빙 둘러앉은 사람들 (가운데를 봐요)
    if i in GAP or (i - 1) in GAP or (i + 1) in GAP or not rnd.chance(0.72): continue
    t = 2 * math.pi * (i + 0.5) / SEG
    seated_person(bw, 4.0 * math.cos(t), 1.45, 4.0 * math.sin(t), math.pi - t, hexcol(rnd.pick(SH)), hexcol(rnd.pick(PA)),
                  skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(4)], style=rnd.pick(HAIR_STYLES), scale=rnd.u(0.82, 1.0), sleeve="long" if rnd.chance(0.4) else "short")
for x, z, yaw in ((0.6, -0.4, 2.2), (-1.1, 0.9, 5.0)):                              # 가운데에서 버티는 용감한 두 사람
    crowd_person(bw, x, z, yaw, rnd, y=0.95)
N_BOWL0 = len(m.i); place(m, bw, BX, BT + 0.42, BZ, pitch=TILT); N_BOWL1 = len(m.i)   # 걸어 보기에서는 bw 를 따로 돌려요

# 무대 벽 (그릇 뒤 동쪽 반원) — 앞면은 분홍→보라→남색 그림, 뒷면은 철골
RA, A0, A1, NA = 7.7, math.radians(-80), math.radians(80), 32
def wall_h(t): return 6.3 + 2.4 * math.cos(t) ** 2
ts = np.linspace(A0, A1, NA + 1)
ROWS = [(0.12, 1.4, D["deep"]), (1.4, 2.6, D["mag"]), (2.6, 3.9, D["pink2"]), (3.9, 5.2, D["violet"]), (5.2, 9.0, D["deep"])]
for i in range(NA):
    t0, t1 = ts[i], ts[i + 1]
    for y0, y1, col in ROWS:
        h0, h1 = min(y1, wall_h(t0)), min(y1, wall_h(t1))
        if h0 <= y0 and h1 <= y0: continue
        c = mix(col, C["white"], 0.12) if (i // 3) % 2 else col
        m.quad(arcp(RA, t0, y0), arcp(RA, t1, y0), arcp(RA, t1, max(h1, y0)), arcp(RA, t0, max(h0, y0)), c)
    m.quad(arcp(RA + 0.35, t0, 0.12), arcp(RA + 0.35, t1, 0.12), arcp(RA + 0.35, t1, wall_h(t1)), arcp(RA + 0.35, t0, wall_h(t0)), C["white2"])
    m.quad(arcp(RA, t0, wall_h(t0)), arcp(RA, t1, wall_h(t1)), arcp(RA + 0.35, t1, wall_h(t1)), arcp(RA + 0.35, t0, wall_h(t0)), C["gold"])
    if i % 4 == 0:                                                                  # 뒤 철골 버팀대
        p = arcp(RA + 0.35, t0); q = arcp(RA + 1.3, t0)
        m.beam(p + [0, wall_h(t0) - 0.4, 0], q + [0, 0.12, 0], 0.14, 0.14, D["steel"]); m.beam(p + [0, 0.5, 0], q + [0, 0.5, 0], 0.12, 0.12, D["steel"])
for t0, t1 in zip(ts[:-1], ts[1:]):                                                 # 금색 물결 테두리 + 전구
    m.beam(arcp(RA - 0.05, t0, wall_h(t0) - 0.12), arcp(RA - 0.05, t1, wall_h(t1) - 0.12), 0.2, 0.24, C["gold"])
    m.beam(arcp(RA - 0.05, t0, 2.6), arcp(RA - 0.05, t1, 2.6), 0.14, 0.14, C["gold"])
    for k in range(2):
        t = t0 + (t1 - t0) * (k + 0.5) / 2; p = arcp(RA - 0.16, t, wall_h(t) - 0.12)
        m.box(p - [0, 0.09, 0], (0.16, 0.18, 0.16), [C["lamp"], C["red"], C["white"], D["lime"]][(int(t * 40) + k) % 4])
# 벽 그림: 큰 별·동그라미·번개 (벽 앞에 살짝 띄움)
deco = Mesh()
def wall_star(t, y, r, col, n=5, r2=0.45):
    s = Mesh(); flat(s, star_pts(0, 0, 0, r, r * r2, n), col); p = arcp(RA - 0.06, t); place(deco, s, p[0], y, p[2], yaw=face_yaw(t))
def wall_disc(t, y, r, col, lift=0.05):
    s = Mesh(); flat(s, [np.array([r * math.cos(a), r * math.sin(a), 0]) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], col)
    p = arcp(RA - lift, t); place(deco, s, p[0], y, p[2], yaw=face_yaw(t))
for t, y, r, col in ((-1.15, 4.6, 0.9, C["yellow"]), (-0.75, 3.1, 0.55, C["white"]), (-0.35, 6.2, 0.7, C["cyan"]), (0.42, 6.0, 0.75, C["yellow"]),
                     (0.8, 3.3, 0.6, C["cyan"]), (1.15, 4.8, 0.85, C["white"]), (-1.25, 2.0, 0.45, D["lime"]), (1.25, 1.9, 0.45, C["yellow"])):
    wall_star(t, y, r, col)
for t, y, r, col in ((-0.95, 5.6, 0.95, C["orange"]), (0.98, 5.7, 1.0, D["lime"]), (-0.55, 1.9, 0.6, C["cyan"]), (0.6, 1.9, 0.6, C["orange"])):
    wall_disc(t, y, r, col, 0.05); wall_disc(t, y, r * 0.62, D["deep"], 0.09); wall_disc(t, y, r * 0.35, C["white"], 0.13)
for i, t in enumerate(np.linspace(-1.2, 1.2, 13)):                                  # 음표 무늬 띠
    p = arcp(RA - 0.05, t); s = Mesh()
    s.box((0, 0, 0), (0.12, 0.7, 0.05), C["white"]); s.box((-0.12, -0.05, 0), (0.32, 0.22, 0.05), C["white"]); s.box((0.16, 0.5, 0), (0.25, 0.1, 0.05), C["white"])
    place(deco, s, p[0], 1.45 + (0.3 if i % 2 else 0.0), p[2], yaw=face_yaw(t))
place(m, deco, 0, 0, 0)

# DJ 부스 (벽 가운데에 튀어나온 유리 방) + DJ + 디스코볼
P0 = arcp(RA, 0.0)
m.box((P0[0] - 0.8, 3.2, P0[2]), (1.7, 0.3, 3.6), D["violet"])                     # 바닥판
for sz in (-1, 1): m.beam((P0[0] - 1.5, 0.12, P0[2] + sz * 1.6), (P0[0] - 1.5, 3.2, P0[2] + sz * 1.6), 0.18, 0.18, D["steel"])
m.box((P0[0] - 0.8, 3.5, P0[2] - 1.75), (1.7, 2.3, 0.12), D["mag2"]); m.box((P0[0] - 0.8, 3.5, P0[2] + 1.75), (1.7, 2.3, 0.12), D["mag2"])
m.box((P0[0] - 1.62, 3.5, P0[2]), (0.08, 0.9, 3.5), D["mag"])                      # 앞 낮은 벽
m.box((P0[0] - 1.62, 4.4, P0[2]), (0.05, 1.35, 3.4), C["glass"])                    # 유리창
m.box((P0[0] - 0.85, 5.8, P0[2]), (2.0, 0.2, 3.9), C["pink"]); m.box((P0[0] - 0.85, 6.0, P0[2]), (1.6, 0.15, 3.4), C["yellow"])
m.box((P0[0] - 1.15, 3.5, P0[2]), (0.55, 0.95, 2.4), D["speaker"])                  # 디제이 책상
for sz in (-0.6, 0.6): m.cyl((P0[0] - 1.15, P0[2] + sz), 0.2, 0.2, 4.45, 4.5, D["cone"], seg=12)
standing_person(m, P0[0] - 0.55, 3.5, P0[2] + 0.2, math.pi, hexcol("#111318"), hexcol("#1d1f22"), skin=SKIN[1], hair=HAIR[3], style="short", pose=1)
m.beam((P0[0] - 0.9, 5.1, P0[2] + 0.5), (P0[0] - 1.4, 4.95, P0[2] + 0.55), 0.04, 0.04, D["speaker"])     # 마이크
s = Mesh(); s.box((0, 0, 0), (2.6, 0.62, 0.1), C["red"]); s.box((0, 0.08, 0.06), (2.3, 0.46, 0.05), C["white"])
place(m, s, P0[0] - 1.72, 2.5, P0[2], yaw=face_yaw(0.0))                             # 부스 아래 이름판
m.beam((P0[0] - 0.2, wall_h(0) - 0.3, P0[2]), (P0[0] - 3.2, wall_h(0) - 0.3, P0[2]), 0.12, 0.12, D["steel"])  # 디스코볼 팔
m.beam((P0[0] - 3.2, wall_h(0) - 0.3, P0[2]), (P0[0] - 3.2, wall_h(0) - 0.9, P0[2]), 0.04, 0.04, D["steel"])
for k in range(6):                                                                  # 거울 조각 디스코볼
    y0_, y1_ = -1 + 2 * k / 6, -1 + 2 * (k + 1) / 6
    r0_, r1_ = math.sqrt(max(0.0, 1 - y0_ ** 2)) * 0.62 + 1e-3, math.sqrt(max(0.0, 1 - y1_ ** 2)) * 0.62 + 1e-3
    band(m, P0[0] - 3.2, P0[2], r0_, wall_h(0) - 1.55 + y0_ * 0.62, r1_, wall_h(0) - 1.55 + y1_ * 0.62, 14, lambda i, k=k: D["ball"] if (i + k) % 2 else D["ball2"])

# 꼭대기 글자판 '디스코팡팡' (노란 판, 살짝씩 기울여 춤추듯)
_GLYPHS.update({
    "디": [(0.1, 0.86, 0.56, 0.86), (0.1, 0.86, 0.1, 0.14), (0.1, 0.14, 0.6, 0.14), (0.8, 0.98, 0.8, 0.0)],
    "스": [(0.5, 0.97, 0.14, 0.5), (0.47, 0.76, 0.86, 0.5), (0.04, 0.2, 0.96, 0.2)],
    "코": [(0.16, 0.95, 0.8, 0.95), (0.8, 0.95, 0.8, 0.5), (0.2, 0.73, 0.8, 0.73), (0.5, 0.44, 0.5, 0.2), (0.04, 0.17, 0.96, 0.17)],
    "팡": [(0.06, 0.97, 0.6, 0.97), (0.2, 0.97, 0.2, 0.6), (0.46, 0.97, 0.46, 0.6), (0.04, 0.6, 0.62, 0.6),
           (0.8, 0.99, 0.8, 0.42), (0.8, 0.72, 0.97, 0.72), ("o", 0.5, 0.18, 0.17)],
})
for k, (ch, t) in enumerate(zip("디스코팡팡", np.radians([-46, -23, 0, 23, 46]))):
    L = Mesh(); hangul_text(L, ch, 1.35 * 1.4, [D["mag"], D["violet"], C["red"], D["mag"], D["violet"]][k], stroke=0.15, depth=0.14)
    L.p = [np.asarray(p, float) + np.array([-0.67 * 1.4, -0.67 * 1.4, 0.1]) for p in L.p]
    L.box((0, -0.95 * 1.4, 0), (1.9 * 1.4, 1.9 * 1.4, 0.14), C["yellow"])
    for (cx_, cy_, w_, h_) in ((0, 1.3, 2.76, 0.13), (0, -1.4, 2.76, 0.13), (-1.33, -1.33, 0.13, 2.7), (1.33, -1.33, 0.13, 2.7)):
        L.box((cx_, cy_, 0.02), (w_, h_, 0.16), C["red"])
    p = arcp(RA - 0.3, t); top = wall_h(t)
    m.beam(p + [0, top - 0.3, 0], p + [0, top + 0.85, 0], 0.12, 0.12, D["steel"])
    place(m, L, p[0], top + 2.25, p[2], yaw=face_yaw(t), pitch=(0.13 if k % 2 else -0.13))
# 양 끝 큰 햇살 별 (기둥 위)
for t in np.radians([-72, 72]):
    S = Mesh(); flat(S, star_pts(0, 0, 0, 1.55, 0.95, 12), D["star2"]); flat(S, star_pts(0, 0, 0.04, 1.05, 0.55, 12), D["star"])
    flat(S, [np.array([0.38 * math.cos(a), 0.38 * math.sin(a), 0.08]) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], C["red"])
    p = arcp(RA - 0.3, t); top = wall_h(t)
    m.beam(p + [0, top - 0.3, 0], p + [0, top + 1.2, 0], 0.14, 0.14, D["steel"])
    place(m, S, p[0], top + 1.9, p[2], yaw=face_yaw(t))

# 양옆 색 전등 기둥 + 스피커 탑
LC = [C["red"], C["orange"], C["yellow"], D["lime"], C["cyan"], C["blue"], D["violet"], C["pink"]]
for t in np.radians([-88, 88]):
    p = arcp(RA + 0.1, t)
    m.box((p[0], 0.12, p[2]), (0.55, 9.6, 0.55), D["steel"])
    for k in range(20):
        q = arcp(RA - 0.22, t, 0.0); m.box((q[0], 1.0 + k * 0.42, q[2]), (0.42, 0.3, 0.42), LC[k % len(LC)])
    for sx in (-0.5, 0.5):                                                          # 꼭대기 조명 통
        q = arcp(RA - 0.1, t + sx * 0.07, 9.7); m.beam(q, q + (arcp(0.0, 0) - q) * 0.06 + [0, -0.25, 0], 0.4, 0.4, D["speaker"])
for t in np.radians([-72, 72]):
    spk = Mesh()
    for j, (w_, h_) in enumerate(((1.1, 1.2), (1.1, 1.2), (0.9, 0.8))):
        y0_ = sum(hh for _, hh in ((1.1, 1.2), (1.1, 1.2), (0.9, 0.8))[:j])
        spk.box((0, y0_, 0), (w_, h_, 0.9), D["speaker"])
        for cy_ in ((0.32, 0.82) if h_ > 1 else (0.4,)):
            for cx_ in ((-0.25, 0.25) if h_ > 1 else (0.0,)):
                rr = 0.2 if h_ > 1 else 0.24
                flat(spk, [np.array([cx_ + rr * math.cos(a), y0_ + cy_ + rr * math.sin(a), 0.46]) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], D["cone"])
    p = arcp(RA - 0.9, t); place(m, spk, p[0], 0.12, p[2], yaw=face_yaw(t))

# 구경꾼 난간 (앞 반원, 계단 자리는 열어 둠) + 구경꾼
for a0, a1 in ((math.radians(108), math.radians(170)), (math.radians(190), math.radians(252))):
    tt = np.linspace(a0, a1, 12)
    for t0, t1 in zip(tt[:-1], tt[1:]):
        a, b = arcp(8.0, t0, 0.12), arcp(8.0, t1, 0.12)
        m.beam(a + [0, 1.05, 0], b + [0, 1.05, 0], 0.07, 0.07, C["yellow"]); m.beam(a + [0, 0.55, 0], b + [0, 0.55, 0], 0.05, 0.05, C["white"])
        m.beam(a, a + [0, 1.05, 0], 0.07, 0.07, C["yellow"])
    b = arcp(8.0, a1, 0.12); m.beam(b, b + [0, 1.05, 0], 0.07, 0.07, C["yellow"])
for t in np.radians([114, 126, 139, 150, 163, 197, 209, 222, 236, 246]):
    r = 8.5 + rnd.u(0, 0.8); p = arcp(r, t)
    crowd_person(m, p[0], p[2], math.pi - t + rnd.u(-0.3, 0.3), rnd, y=0.12)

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
N_SHIP0 = len(m.i)                               # 걸어 보기용 표시: 흔들리는 배(팔·몸통·좌석·방패·뱃머리)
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
N_SHIP1 = len(m.i)

# ── 회전목마 (줄무늬 천막 지붕 + 기둥 + 말) ─────────────────────────────────
KX_, KZ_ = -8.5, 3.0
N_CARO0 = len(m.i)                               # 걸어 보기용 표시: 도는 회전목마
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
N_CARO1 = len(m.i)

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
for x, z in ((-13.5, -4.0), (-13.5, 10.0), (13.5, 1.0), (13.5, 20.0), (-13.5, 28.0), (2.5, -31.0)): lamp(m, x, z, y=0.12)
for x, z, yaw in ((12.8, -10.5, math.pi / 2), (-3.0, 12.0, 0.0), (-13.0, 23.0, math.pi / 2), (6.0, 26.0, 0.0)): bench(m, x, z, yaw, y=0.12)
for x, z in ((-13.0, -18.0), (13.5, 28.5), (-2.0, 29.5), (13.8, -29.5)): tree(m, x, z, rnd, kind="round", y=0.12, scale=0.85)
# 사람들 (구경하는 사람·줄 선 사람)
spots = [(WX + rnd.u(-6, 6), rnd.u(18, 23)) for _ in range(8)] + [(rnd.u(-4, 13), rnd.u(-30, 30)) for _ in range(22)] + [(rnd.u(-13, -3), rnd.u(-20, -10)) for _ in range(6)]
for x, z in spots:
    if abs(x - KX_) ** 2 + (z - KZ_) ** 2 < 32 or math.hypot(x - DX, z - DZ) < 10.5 or (abs(x - VX) < 5 and abs(z - VZ) < 8): continue
    if abs(x - WX) < 5 and abs(z - WZ) < 11: continue
    crowd_person(m, x, z, rnd.u(0, 6.28), rnd, y=0.12)


# ── 바다를 마주한 산책로 (월미도 문화의거리 바닷가) ────────────────────────────
# 놀이공원 서쪽부터 북쪽으로 약 400 m, 바닷가(해안선)와 월미문화로 사이의 넓은 돌 바닥 길.
# 바다 쪽 난간, 두 갈래 둥근 등(가로등), 바다를 보는 벤치, 하얀 그늘막과 탁자, 화분 나무, 걷는 사람·바다 구경하는 사람,
# 물가에는 돌 축대와 테트라포드(파도막이). 바다열차 기둥이 서는 자리(선로 둘레)는 비워 둬요.
# 자리: OpenStreetMap 해안선 way 124113578·307563353, 월미문화로(보행자 길) way 231020887, 바다열차 선로 way 513111177 (ODbL).
# 모양 참고(모델에 넣지 않음): 위키미디어 공용 "Walmido promenade.jpg".
import json
_HERE = os.path.dirname(os.path.abspath(__file__))
LON0, LAT0 = 126.596567, 37.471462
KXm, KYm = 111320.0 * math.cos(math.radians(LAT0)), 110540.0
def _ways(fn):
    E = json.load(open(os.path.join(_HERE, "ref", fn), encoding="utf-8"))["elements"]
    return {e["id"]: np.array([((q["lon"] - LON0) * KXm, -(q["lat"] - LAT0) * KYm) for q in e["geometry"]]) for e in E if e["type"] == "way" and e.get("geometry")}
W1, W2 = _ways("wolmi-coast-osm.json"), _ways("wolmi-osm.json")
ROAD, TRACK = W1[231020887], W2[513111177]
def resample(P, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step)
    return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]
def smooth(P, k):
    if k < 2: return P
    pad = np.r_[np.repeat(P[:1], k, 0), P, np.repeat(P[-1:], k, 0)]; ker = np.ones(2 * k + 1) / (2 * k + 1)
    return np.c_[np.convolve(pad[:, 0], ker, "valid"), np.convolve(pad[:, 1], ker, "valid")]
def seg_dist(p, L):
    a, b = L[:-1], L[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-9), 0, 1)
    return np.hypot(*(a + ab * t[:, None] - p).T).min()
coast = np.vstack([W1[124113578], W1[307563353][1:]])
coast = coast[(coast[:, 1] > -345) & (coast[:, 1] < 34)]
SP = 2.0
CO = smooth(resample(coast, SP), 3)                                                 # 바닷가 선 (2 m 마다)
TG = np.gradient(CO, axis=0); TG /= np.linalg.norm(TG, axis=1)[:, None]
NR = np.c_[-TG[:, 1], TG[:, 0]]                                                     # 땅 쪽을 보는 법선 (길 쪽으로 맞춤)
mid = len(CO) // 2
if seg_dist(CO[mid] + NR[mid] * 5, ROAD) > seg_dist(CO[mid] - NR[mid] * 5, ROAD): NR = -NR
WD = np.array([np.clip(seg_dist(p, ROAD) - 3.0, 6.0, 22.0) for p in CO])
WD = np.convolve(np.r_[np.repeat(WD[:1], 6), WD, np.repeat(WD[-1:], 6)], np.ones(13) / 13, "valid")
IN = smooth(CO + NR * WD[:, None], 6)                                               # 안쪽 가장자리 (부드럽게)
# 산책로 안쪽 ~ 상가 앞까지 (월미문화로 거리, 바다열차 아래): 바닷가에서 땅 쪽으로 쏜 선이 처음 닿는 건물 벽 바로 앞까지 넓혀요.
# 건물 자리: OpenStreetMap building (ODbL), 내려받은 자료 tools/ref/wolmi-street-osm.json. 건물이 없으면 길(월미문화로) 너머 7 m 까지.
_SE = json.load(open(os.path.join(_HERE, "ref", "wolmi-street-osm.json"), encoding="utf-8"))["elements"]
_BLD = [np.array([((q["lon"] - LON0) * KXm, -(q["lat"] - LAT0) * KYm) for q in e["geometry"]]) for e in _SE if "building" in e.get("tags", {})]
_EA = np.array([P_[k] for P_ in _BLD for k in range(len(P_) - 1)]); _EB = np.array([P_[k + 1] for P_ in _BLD for k in range(len(P_) - 1)])
def ray_hit(o, d, A, B):
    e = B - A; den = d[0] * e[:, 1] - d[1] * e[:, 0]; w = A - o
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den; u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
    ok = (np.abs(den) > 1e-9) & (t > 0) & (u >= 0) & (u <= 1)
    return float(t[ok].min()) if ok.any() else np.inf
TB = np.array([ray_hit(CO[i], NR[i], _EA, _EB) for i in range(len(CO))])
TR = np.array([ray_hit(CO[i], NR[i], ROAD[:-1], ROAD[1:]) for i in range(len(CO))])
LIM = np.minimum(np.minimum(TB - 1.0, np.where(np.isfinite(TR), TR + 7.0, WD)), 60.0)
LIM = np.convolve(np.r_[np.repeat(LIM[:1], 4), LIM, np.repeat(LIM[-1:], 4)], np.ones(9) / 9, "valid")
LIM = np.minimum(LIM, TB - 0.8)
DIN = np.hypot(*(IN - CO).T)
IN2 = np.where((LIM > DIN + 1.0)[:, None], CO + NR * LIM[:, None], IN)          # 거리 바깥 가장자리 (상가 앞)
S = np.r_[0, np.cumsum(np.hypot(*np.diff(CO, axis=0).T))]
DY = 0.32                                                                           # 돌 바닥 높이
PV = {k: hexcol(v) for k, v in dict(pave="#d6ccbd", pave2="#cdc2b2", street="#c4bbaf", street2="#bbb1a4", edge="#9d968b", brick="#c39580", wall="#8e8a83", wall2="#7c7871",
      tp="#b6b3ab", tp2="#a4a199", tp3="#c3c0b8", rail="#2c4a7a", railw="#f2f2ee", bronze="#5e4630", globe="#ffe3a0", banner="#2d6fd0",
      banner2="#e0508a", tent="#f7f7f2", tent2="#e6e6e0", table="#f0ede6", planter="#a39b8e", wood="#a07a55").items()}
def ptin(i, f): return CO[i] * (1 - f) + IN[i] * f                                 # f = 0 바닷가 ~ 1 안쪽
NB = 6
for i in range(len(CO) - 1):                                                        # 돌 바닥 (칸 무늬 + 가로 벽돌 띠 + 바닷가 테두리)
    brick = int(S[i] // 2) % 6 == 0
    fs = [0.0, 0.07] + list(np.linspace(0.07, 1.0, NB + 1)[1:])
    for j in range(len(fs) - 1):
        a, b = ptin(i, fs[j]), ptin(i + 1, fs[j]); c, d = ptin(i + 1, fs[j + 1]), ptin(i, fs[j + 1])
        col = PV["edge"] if j == 0 else PV["brick"] if brick else (PV["pave"] if (i // 2 + j) % 2 else PV["pave2"])
        m.quad(np.array([a[0], DY, a[1]]), np.array([b[0], DY, b[1]]), np.array([c[0], DY, c[1]]), np.array([d[0], DY, d[1]]), col)
    a, b = CO[i], CO[i + 1]                                                         # 바다 쪽 돌 축대
    m.quad(np.array([a[0], DY, a[1]]), np.array([b[0], DY, b[1]]), np.array([b[0], -1.4, b[1]]), np.array([a[0], -1.4, a[1]]), PV["wall"] if int(S[i] // 3) % 2 else PV["wall2"])
    for j in range(3):                                                              # 거리 바닥 (조금 짙은 돌, 같은 벽돌 띠)
        f0, f1 = j / 3, (j + 1) / 3
        a, b = IN[i] + (IN2[i] - IN[i]) * f0, IN[i + 1] + (IN2[i + 1] - IN[i + 1]) * f0; c, d = IN[i + 1] + (IN2[i + 1] - IN[i + 1]) * f1, IN[i] + (IN2[i] - IN[i]) * f1
        col = PV["brick"] if brick else (PV["street"] if (i // 2 + j) % 2 else PV["street2"])
        m.quad(np.array([a[0], DY, a[1]]), np.array([b[0], DY, b[1]]), np.array([c[0], DY, c[1]]), np.array([d[0], DY, d[1]]), col)
    a, b = IN2[i], IN2[i + 1]                                                       # 안쪽 낮은 턱
    m.quad(np.array([a[0], DY, a[1]]), np.array([b[0], DY, b[1]]), np.array([b[0], 0.0, b[1]]), np.array([a[0], 0.0, a[1]]), PV["edge"])
for i in (0, len(CO) - 1):                                                          # 두 끝 마구리
    a, b = CO[i], IN2[i]; m.quad(np.array([a[0], DY, a[1]]), np.array([b[0], DY, b[1]]), np.array([b[0], 0.0, b[1]]), np.array([a[0], -1.4, a[1]]), PV["edge"])

def free(p, r=3.2):                                                                 # 바다열차 기둥 자리 피하기
    return seg_dist(np.asarray(p, float), TRACK) > r
# 테트라포드 (네 갈래 콘크리트 블록) — 축대 앞 물가에 한두 줄
TDIR = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float) / math.sqrt(3)
def tetrapod(c, R_, col):
    for d in TDIR:
        tip = c + R_ @ d * 0.95
        m.beam(c, tip, 0.46, 0.46, col)
def rand_rot():
    q = np.array([rnd.u(-1, 1) for _ in range(4)]); q /= np.linalg.norm(q); w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
s_ = 0.0
while s_ < S[-1]:
    i = int(np.searchsorted(S, s_)); i = min(i, len(CO) - 1)
    for off, yy in ((-1.1, 0.22), (-2.4, -0.05), (-3.6, -0.3)):
        if off < -3 and not rnd.chance(0.5): continue
        p = CO[i] + NR[i] * (off + rnd.u(-0.3, 0.3)) + TG[i] * rnd.u(-0.4, 0.4)
        tetrapod(np.array([p[0], yy + rnd.u(-0.15, 0.15), p[1]]), rand_rot(), PV[rnd.pick(["tp", "tp2", "tp3"])])
    s_ += rnd.u(1.3, 1.7)

# 바다 쪽 난간 (남색 기둥 + 하얀 손잡이)
RL = [ptin(i, 0.0) + NR[i] * 0.45 for i in range(len(CO))]
for i in range(len(RL) - 1):
    a, b = RL[i], RL[i + 1]
    m.beam((a[0], DY + 1.1, a[1]), (b[0], DY + 1.1, b[1]), 0.09, 0.07, PV["railw"])
    m.beam((a[0], DY + 0.55, a[1]), (b[0], DY + 0.55, b[1]), 0.04, 0.04, PV["rail"])
    if i % 2 == 0: m.beam((a[0], DY, a[1]), (a[0], DY + 1.1, a[1]), 0.07, 0.07, PV["rail"])

# 두 갈래 둥근 등 (청동 기둥 + 휜 팔 + 둥근 갓) 한 개를 만들어 놓고 복사
LMP = Mesh()
LMP.cyl((0, 0), 0.22, 0.17, 0.0, 0.5, PV["bronze"], seg=10); LMP.cyl((0, 0), 0.09, 0.07, 0.5, 4.4, PV["bronze"], seg=8)
for sg in (-1, 1):
    pts = [np.array([sg * 0.55 * math.sin(a), 3.9 + 0.55 * (1 - math.cos(a)) * 0.6 + 0.35 * math.sin(a), 0]) for a in np.linspace(0, math.pi / 2, 5)]
    for a, b in zip(pts[:-1], pts[1:]): LMP.beam(a, b, 0.06, 0.06, PV["bronze"])
    e = pts[-1]; sphere(LMP, e[0], e[1] - 0.05, 0, 0.21, PV["globe"], seg=10, rings=5)
    LMP.cyl((e[0], 0), 0.12, 0.05, e[1] + 0.13, e[1] + 0.24, PV["bronze"], seg=8)
sphere(LMP, 0, 4.55, 0, 0.17, PV["globe"], seg=10, rings=5); LMP.cyl((0, 0), 0.1, 0.02, 4.68, 4.85, PV["bronze"], seg=8)
BAN = [Mesh(), Mesh()]
for k, col in enumerate((PV["banner"], PV["banner2"])):
    BAN[k].beam((0.1, 3.35, 0), (0.62, 3.35, 0), 0.04, 0.04, PV["bronze"]); BAN[k].box((0.38, 2.05, 0), (0.5, 1.25, 0.03), col)
    BAN[k].box((0.38, 2.55, 0.0), (0.36, 0.42, 0.045), PV["railw"])

# 하얀 그늘막 (네 기둥 + 뾰족 천 지붕 + 물결 가장자리) + 둥근 탁자·의자
TENT = Mesh(); TW = 2.1
for sx in (-1, 1):
    for sz in (-1, 1): TENT.cyl((sx * (TW - 0.1), sz * (TW - 0.1)), 0.05, 0.05, 0.0, 2.55, PV["railw"], seg=6)
cor = [np.array([sx * TW, 2.55, sz * TW]) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
apex = np.array([0, 3.95, 0])
for k in range(4):
    a, b = cor[k], cor[(k + 1) % 4]; mid_ = (a + b) / 2 + np.array([0, 0.28, 0])
    for t0, t1 in ((0, 0.5), (0.5, 1.0)):
        pa = a + (b - a) * t0 if t0 == 0 else mid_; pb = mid_ if t1 == 0.5 else b
        TENT.tri(pa, pb, apex, PV["tent"] if k % 2 else PV["tent2"])
    for t in np.linspace(0, 1, 7)[:-1]:                                             # 물결 가장자리
        p0 = a + (b - a) * t; p1 = a + (b - a) * (t + 1 / 6); pm = (p0 + p1) / 2 + np.array([0, -0.22, 0])
        TENT.tri(p0, p1, pm, PV["tent2"])
TENT.cyl((0, 0), 0.04, 0.04, 3.95, 4.3, PV["railw"], seg=6)
TENT.cyl((0, 0), 0.06, 0.06, 0.0, 0.72, PV["edge"], seg=6); TENT.cyl((0, 0), 0.55, 0.55, 0.72, 0.76, PV["table"], seg=14)
for k in range(4):
    a = k * math.pi / 2 + 0.4; TENT.cyl((1.05 * math.cos(a), 1.05 * math.sin(a)), 0.2, 0.2, 0.0, 0.44, PV["table"], seg=10)

# 멀리서 보는 산책로 사람은 가벼운 모양으로 (삼각형 약 130개)
def mini_person(x, z, yaw, y=0.0, sit=False):
    k = rnd.u(0.7, 0.78) if rnd.chance(0.2) else rnd.u(0.95, 1.05); R_ = frame(x, z, yaw)
    sh, pa, sk, hr = hexcol(rnd.pick(SH)), hexcol(rnd.pick(PA)), SKIN[rnd.i(3)], HAIR[rnd.i(4)]
    def Q(u, v, h): px, pz = R_(u * k, v * k); return (px, y + h * k, pz)
    hip = 0.0 if sit else 0.86
    for v in (-0.09, 0.09):
        if sit:
            m.beam(Q(0.0, v, 0.06), Q(0.42, v, 0.08), 0.13 * k, 0.13 * k, pa); m.beam(Q(0.42, v, 0.08), Q(0.46, v, -0.36), 0.11 * k, 0.11 * k, pa)
        else:
            sw = rnd.u(-0.12, 0.12); m.beam(Q(0.0, v, hip), Q(sw, v, 0.02), 0.13 * k, 0.13 * k, pa)
    m.cyl((x, z), 0.16 * k, 0.2 * k, y + (hip + 0.0) * k, y + (hip + 0.55) * k, sh, seg=6)
    for v in (-0.23, 0.23): m.beam(Q(0.0, v, hip + 0.5), Q(0.06, v * 1.05, hip + 0.06), 0.09 * k, 0.09 * k, sh)
    sphere(m, x, y + (hip + 0.72) * k, z, 0.12 * k, sk, seg=6, rings=4)
    m.cyl((x, z), 0.125 * k, 0.1 * k, y + (hip + 0.74) * k, y + (hip + 0.86) * k, hr, seg=6)
# 놓기: 가로등·벤치·그늘막·화분 나무·사람
def yaw_to_sea(i): n = -NR[i]; return math.atan2(n[0], n[1])                       # 로컬 +v(앞)가 바다를 봐요
def yaw_walk(i, sg): t = TG[i] * sg; return -math.atan2(t[1], t[0])                 # 걷는 쪽 = (cos yaw, -sin yaw)
n_lamp = 0
for s0 in np.arange(6.0, S[-1] - 3, 15.0):
    i = int(np.searchsorted(S, s0)); p = ptin(i, 0.0) + NR[i] * 1.45
    if not free(p): continue
    yaw_t = -math.atan2(TG[i][1], TG[i][0])                                         # 두 팔이 길을 따라 벌어지게
    place(m, LMP, p[0], DY, p[1], yaw=yaw_t); n_lamp += 1
    if n_lamp % 2 == 0: place(m, BAN[(n_lamp // 2) % 2], p[0], DY, p[1], yaw=yaw_t + math.pi / 2)
    for k, ds in enumerate((-4.2, 4.2)):                                             # 등 사이 벤치 (바다를 봄)
        j = int(np.searchsorted(S, s0 + 7.5 + ds * 0.45)); j = min(j, len(CO) - 1); q = ptin(j, 0.0) + NR[j] * 2.6
        if free(q) and rnd.chance(0.8):
            bench(m, q[0], q[1], yaw_to_sea(j), y=DY)
            if rnd.chance(0.45):
                R_ = frame(q[0], q[1], yaw_to_sea(j)); sx_, sz_ = R_(rnd.u(-0.5, 0.5), 0.05)
                mini_person(sx_, sz_, yaw_to_sea(j) - math.pi / 2, y=DY + 0.45, sit=True)
for s0 in np.arange(18.0, S[-1] - 6, 26.0):                                         # 그늘막 (길이 넓은 곳)
    i = int(np.searchsorted(S, s0))
    if WD[i] < 10.5: continue
    for f_off in ((6.5,) if WD[i] < 16 else (6.5, 11.5)):
        p = ptin(i, 0.0) + NR[i] * f_off
        if not free(p, 4.2): continue
        yw = yaw_to_sea(i); place(m, TENT, p[0], DY, p[1], yaw=yw)
        for k in range(4):
            if not rnd.chance(0.5): continue
            a = k * math.pi / 2 + 0.4; cx_, cz_ = frame(p[0], p[1], yw)(1.05 * math.cos(a), 1.05 * math.sin(a))
            mini_person(cx_, cz_, -math.atan2(p[1] - cz_, p[0] - cx_), y=DY + 0.44, sit=True)
for s0 in np.arange(12.0, S[-1] - 4, 21.0):                                         # 화분 나무 (안쪽 가장자리)
    i = int(np.searchsorted(S, s0)); p = ptin(i, 1.0) - NR[i] * 1.8
    if WD[i] < 8 or not free(p): continue
    m.box((p[0], DY, p[1]), (1.9, 0.55, 1.9), PV["planter"], yaw=yaw_to_sea(i)); m.box((p[0], DY + 0.55, p[1]), (1.6, 0.04, 1.6), hexcol("#5b4a3a"), yaw=yaw_to_sea(i))
    tree(m, p[0], p[1], rnd, kind="round", y=DY + 0.55, scale=0.8)
for s0 in np.arange(3.0, S[-1] - 2, 2.4):                                           # 걷는 사람들
    if not rnd.chance(0.85): continue
    i = int(np.searchsorted(S, s0 + rnd.u(-1, 1))); i = min(max(i, 0), len(CO) - 1)
    f = rnd.u(0.18, 0.92); p = ptin(i, f) + TG[i] * rnd.u(-1, 1)
    if not free(p, 2.4): continue
    mini_person(p[0], p[1], yaw_walk(i, rnd.pick([1, -1])) + rnd.u(-0.25, 0.25), y=DY)
for s0 in np.arange(5.0, S[-1] - 2, 9.0):                                           # 난간에서 바다 구경
    if not rnd.chance(0.6): continue
    i = int(np.searchsorted(S, s0)); p = ptin(i, 0.0) + NR[i] * 0.95
    if not free(p, 2.4): continue
    mini_person(p[0], p[1], -math.atan2(-NR[i][1], -NR[i][0]) + rnd.u(-0.3, 0.3), y=DY)
for s0 in np.arange(20.0, S[-1] - 4, 34.0):                                        # 바다 보는 동전 망원경
    i = int(np.searchsorted(S, s0)); p = ptin(i, 0.0) + NR[i] * 1.0
    if not free(p): continue
    m.cyl((p[0], p[1]), 0.1, 0.08, DY, DY + 1.05, PV["rail"], seg=8)
    yw = yaw_to_sea(i); R_ = frame(p[0], p[1], yw); f0, f1 = R_(0, -0.18), R_(0, 0.32)
    m.beam((f0[0], DY + 1.25, f0[1]), (f1[0], DY + 1.32, f1[1]), 0.34, 0.3, PV["banner"])
    for sv in (-0.1, 0.1):
        e0, e1 = R_(sv, -0.2), R_(sv, -0.34); m.beam((e0[0], DY + 1.27, e0[1]), (e1[0], DY + 1.27, e1[1]), 0.08, 0.08, PV["rail"])

# ── 월미문화로 거리 채우기 (바다열차 아래 ~ 상가 앞): 가로등, 가게 앞 파라솔 자리, 간식 수레, 사람들 ──
def stp(i, f): return IN[i] + (IN2[i] - IN[i]) * f                                 # f = 0 산책로 쪽 ~ 1 상가 앞
SW_ = np.hypot(*(IN2 - IN).T)                                                       # 거리 너비
PAR = Mesh()                                                                        # 둥근 파라솔 + 탁자 + 의자 둘
PAR.cyl((0, 0), 0.04, 0.04, 0.0, 2.35, PV["railw"], seg=6); PAR.cyl((0, 0), 0.4, 0.4, 0.72, 0.76, PV["table"], seg=12)
PAR.cyl((0, 0), 0.05, 0.05, 0.0, 0.72, PV["edge"], seg=6)
for sx in (-0.75, 0.75): PAR.cyl((sx, 0), 0.19, 0.19, 0.0, 0.44, PV["table"], seg=8)
def parasol(x, z, yaw, c1, c2):
    place(m, PAR, x, DY, z, yaw=yaw); n_ = 12
    for k in range(n_):
        t0, t1 = 2 * math.pi * k / n_, 2 * math.pi * (k + 1) / n_
        m.tri(np.array([x, DY + 2.55, z]), np.array([x + 1.35 * math.cos(t0), DY + 2.0, z + 1.35 * math.sin(t0)]), np.array([x + 1.35 * math.cos(t1), DY + 2.0, z + 1.35 * math.sin(t1)]), c1 if k % 2 else c2)
CART = [Mesh(), Mesh(), Mesh()]                                                     # 간식 수레 (줄무늬 차양)
for k, (body, awn) in enumerate((("#ffd23a", "#e2413b"), ("#38c6e8", "#ff5f9e"), ("#7ccf3a", "#ff8a2a"))):
    cm = CART[k]; body, awn = hexcol(body), hexcol(awn)
    cm.box((0, 0.35, 0), (2.0, 0.75, 1.1), body); cm.box((0, 1.1, 0), (2.04, 0.06, 1.14), PV["railw"])
    for sx in (-0.75, 0.75): cm.box((sx, 0.0, 0.58), (0.5, 0.5, 0.08), hexcol("#2e3338"))                 # 바퀴
    for sx in (-0.95, 0.95):
        for sz in (-0.5, 0.5): cm.beam((sx, 1.1, sz), (sx, 2.2, sz), 0.04, 0.04, PV["railw"])
    for j in range(6):
        x0, x1 = -1.1 + 2.2 * j / 6, -1.1 + 2.2 * (j + 1) / 6
        cm.quad(np.array([x0, 2.2, -0.75]), np.array([x1, 2.2, -0.75]), np.array([x1, 2.45, 0.0]), np.array([x0, 2.45, 0.0]), awn if j % 2 else PV["railw"])
        cm.quad(np.array([x0, 2.45, 0.0]), np.array([x1, 2.45, 0.0]), np.array([x1, 2.2, 0.75]), np.array([x0, 2.2, 0.75]), awn if j % 2 else PV["railw"])
    cm.box((0, 1.16, 0), (1.6, 0.35, 0.7), hexcol("#f2f2ee"))
PCOL = [(PV["railw"], C["red"]), (PV["railw"], C["green"]), (PV["railw"], C["blue"]), (C["yellow"], C["orange"]), (PV["railw"], C["pink"])]
n_st = 0
for s0 in np.arange(4.0, S[-1] - 3, 2.0):
    i = int(np.searchsorted(S, s0)); i = min(i, len(CO) - 1)
    if SW_[i] < 4.5: continue
    yw = yaw_to_sea(i)
    if int(s0) % 22 == 4:                                                           # 가로등 (상가 쪽)
        p = stp(i, 1.0) - NR[i] * 1.6
        if free(p): place(m, LMP, p[0], DY, p[1], yaw=-math.atan2(TG[i][1], TG[i][0]))
    if int(s0) % 10 == 8 and np.isfinite(TB[i]) and SW_[i] > 7 and rnd.chance(0.7):  # 가게 앞 파라솔 자리
        p = stp(i, 1.0) - NR[i] * 2.6
        if free(p, 3.0):
            c1, c2 = rnd.pick(PCOL); parasol(p[0], p[1], yw, c1, c2)
            for sx in (-0.75, 0.75):
                if rnd.chance(0.55):
                    q = frame(p[0], p[1], yw)(sx, 0.0); mini_person(q[0], q[1], yw if sx < 0 else yw + math.pi, y=DY + 0.44, sit=True)
    if int(s0) % 46 == 20 and SW_[i] > 8:                                           # 간식 수레
        p = stp(i, 0.55)
        if free(p, 3.6): place(m, CART[n_st % 3], p[0], DY, p[1], yaw=-math.atan2(TG[i][1], TG[i][0])); n_st += 1; mini_person(*(p + NR[i] * 1.3), -math.atan2(-NR[i][1], -NR[i][0]), y=DY)
    for _ in range(1 if SW_[i] < 9 else 2):                                          # 걷는 사람들 (거리는 더 북적여요)
        if not rnd.chance(0.55): continue
        p = stp(i, rnd.u(0.1, 0.8)) + TG[i] * rnd.u(-1, 1)
        if free(p, 2.2): mini_person(p[0], p[1], yaw_walk(i, rnd.pick([1, -1])) + rnd.u(-0.3, 0.3), y=DY)
print("street carts", n_st)
print("promenade length", round(float(S[-1])), "m, lamps", n_lamp)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "wolmi-theme-park.glb"
    save_tiles(m, out, "wolmi-theme-park", tile=200.0)
    from map_lod import write_map_lod   # 지도용 가벼운 모형 wolmi-theme-park-map.glb (tools/map_lod.py) — world.js model.map 의 ?v= 도 올려 주세요
    write_map_lod(out)
