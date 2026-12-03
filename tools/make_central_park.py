"""송도 센트럴파크(해수 공원)의 일부를 코드로 만듭니다. (AI 생성 아님)

바닷물을 끌어온 긴 수로(낮게 파인 물길과 돌 호안), 서쪽 보트하우스와 선착장, 카약, 수상택시 2척,
아치 다리, 산책로·가로등·벤치, 여러 종류의 나무, 꽃밭, 작은 사슴 우리를 단순하게 나타냈습니다.
치수는 어림값입니다. 수로는 동서(x) 방향으로 흐르고, 원점은 모델 가운데입니다.
사용: python3 tools/make_central_park.py assets/central-park/central-park.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(11)
C = {k: hexcol(v) for k, v in dict(
    grass="#8cc063", grass2="#7db456", deep="#2f7fa8", water="#4597bf", shallow="#6bb3cf", foam="#d9eef5",
    stone="#b9b2a4", stone2="#a39c8f", coping="#dcd6c9", path="#e2d8c2", path2="#d3c7ae", deck="#9a7350", deck2="#7e5c3f",
    white="#f4f2ee", roof="#e9e6df", glass="#8cc2d8", glass2="#a9d3e3", frame="#4e5a66", hull="#2a6ea6", stripe="#f2b134",
    trunk="#6b4f37", leaf="#3f8a42", leaf2="#5ea64c", leaf3="#7cbf5a", pink="#f2b5c8", pink2="#e898b2", pine="#2f6a3a",
    reed="#9cb85a", flowerR="#e2574c", flowerY="#f3c64b", flowerV="#9a6cc8", lamp="#3b4148", light="#fff2b0",
    bench="#a07a55", fence="#8b6a48", deer="#b07c4f", deer2="#8d5f3a", kayakR="#e4533f", kayakY="#f1c232").items()}

# ── 수로 중심선과 단면 ─────────────────────────────────────────
X = np.linspace(-45, 45, 37)
HW = 27.0                                                        # 물 폭의 절반 (실제 수로 폭 약 55m)
def cz(x): return 0.8 * np.sin((x + 45) / 15.0)
def frame(x):
    dz = 0.8 / 15.0 * np.cos((x + 45) / 15.0); t = np.array([1.0, dz]); t /= np.linalg.norm(t)
    return np.array([x, cz(x)]), np.array([-t[1], t[0]])          # 중심점, 법선(남쪽 +z 쪽)
def ribbon(d0, d1, y0, y1, col, col2=None, xr=None):
    """중심선에서 d0~d1 만큼 떨어진 띠를 따라 붙입니다. y0, y1 = 그 두 곳의 높이."""
    for k in range(len(X) - 1):
        if xr and not (xr[0] <= X[k] < xr[1]): continue
        (p, n), (q, n2) = frame(X[k]), frame(X[k + 1])
        a = [p[0] + n[0] * d0, y0, p[1] + n[1] * d0]; b = [q[0] + n2[0] * d0, y0, q[1] + n2[1] * d0]
        c = [q[0] + n2[0] * d1, y1, q[1] + n2[1] * d1]; d = [p[0] + n[0] * d1, y1, p[1] + n[1] * d1]
        m.quad(*map(np.array, (a, b, c, d)), col2 if (col2 and k % 2) else col)
WY = -0.75                                                        # 물 높이 (땅보다 낮게)
for s in (-1, 1):
    ribbon(0, s * 8, WY - 0.02, WY - 0.02, C["deep"])             # 깊은 가운데
    ribbon(s * 8, s * (HW - 1.5), WY - 0.02, WY, C["water"])
    ribbon(s * (HW - 1.5), s * HW, WY, WY, C["shallow"])
    ribbon(s * HW, s * (HW + 0.6), WY - 0.1, -0.35, C["stone"], C["stone2"])   # 계단식 돌 호안
    ribbon(s * (HW + 0.6), s * (HW + 1.0), -0.35, -0.35, C["stone2"])
    ribbon(s * (HW + 1.0), s * (HW + 1.4), -0.35, 0.08, C["stone"], C["stone2"])
    ribbon(s * (HW + 1.4), s * (HW + 2.0), 0.08, 0.08, C["coping"])             # 갓돌
    ribbon(s * (HW + 2.0), s * (HW + 2.6), 0.02, 0.02, C["grass2"])
    ribbon(s * (HW + 2.6), s * (HW + 5.4), 0.04, 0.04, C["path"], C["path2"])  # 산책로
    ribbon(s * (HW + 5.4), s * (HW + 16), 0.0, 0.0, C["grass"])
for x in (-45, 45):                                               # 양 끝 막음
    p, n = frame(x)
    for s in (-1, 1):
        a, b = p + n * 0, p + n * s * (HW + 2)
        m.quad(np.array([a[0], WY, a[1]]), np.array([b[0], WY, b[1]]), np.array([b[0], 0.08, b[1]]), np.array([a[0], 0.08, a[1]]), C["stone2"])
# 물결 하이라이트
for _ in range(50):
    x = rng.uniform(-43, 43); p, n = frame(x); d = rng.uniform(-25, 25); L = rng.uniform(0.8, 2.2)
    c = p + n * d; m.box((c[0], WY + 0.005, c[1]), (L, 0.01, 0.12), C["foam"], yaw=rng.uniform(-0.15, 0.15))

# ── 작은 도구 ───────────────────────────────────────────────
def blob(x, y, z, r, col, seg=6):
    """낮은 다면체 공 (나뭇잎 덩어리)."""
    ys = [-1, -0.55, 0.15, 0.75, 1]; rs = [0, 0.82, 1, 0.66, 0]
    for k in range(4):
        m.cyl((x, z), r * rs[k] + 1e-3, r * rs[k + 1] + 1e-3, y + r * ys[k], y + r * ys[k + 1], col, seg=seg, cap=False)
def tree(x, z, kind):
    h = rng.uniform(5.5, 8)
    if kind == "pine":
        m.cyl((x, z), 0.28, 0.2, 0, h * 0.4, C["trunk"], seg=6)
        for k, (yy, rr) in enumerate([(0.3, 2.2), (0.5, 1.7), (0.7, 1.15), (0.86, 0.6)]):
            m.cyl((x, z), rr, 0.05, h * yy, h * yy + 1.9, C["pine"] if k % 2 else C["leaf"], seg=8)
        return
    m.beam((x, 0, z), (x + rng.uniform(-0.3, 0.3), h * 0.55, z + rng.uniform(-0.3, 0.3)), 0.38, 0.38, C["trunk"])
    cols = {"round": [C["leaf"], C["leaf2"], C["leaf3"]], "cherry": [C["pink"], C["pink2"], C["pink"]]}[kind]
    r = rng.uniform(1.8, 2.5)
    blob(x, h * 0.72, z, r, cols[0])
    for k in range(2):
        a = rng.uniform(0, 2 * np.pi); blob(x + np.cos(a) * r * 0.6, h * 0.72 + rng.uniform(-0.2, 0.6), z + np.sin(a) * r * 0.6, r * 0.7, cols[k + 1])
def lamp(x, z):
    m.cyl((x, z), 0.09, 0.07, 0, 3.6, C["lamp"], seg=6)
    m.box((x, 3.6, z), (0.45, 0.35, 0.45), C["light"]); m.box((x, 3.95, z), (0.6, 0.08, 0.6), C["lamp"])
def bench(x, z, yaw):
    m.box((x, 0.4, z), (1.8, 0.08, 0.5), C["bench"], yaw=yaw)
    m.box((x - 0.22 * np.sin(yaw), 0.48, z - 0.22 * np.cos(yaw)), (1.8, 0.45, 0.06), C["bench"], yaw=yaw)
    for u in (-0.75, 0.75): m.box((x + u * np.cos(yaw), 0, z - u * np.sin(yaw)), (0.08, 0.4, 0.45), C["lamp"], yaw=yaw)

# ── 산책로 가로등·벤치, 물가 갈대 ─────────────────────────────
for x in np.arange(-42, 44, 7.5):
    p, n = frame(x); yaw = -np.arctan2(n[0], -n[1])
    for s in (-1, 1):
        q = p + n * s * (HW + 5.0); lamp(q[0], q[1])
        if int(x) % 2 == 0: b = p + n * s * (HW + 6.2); bench(b[0] + 2, b[1], yaw if s > 0 else yaw + np.pi)
for _ in range(60):
    x = rng.uniform(-43, 43); p, n = frame(x); s = rng.choice([-1, 1]); q = p + n * s * rng.uniform(HW + 2.05, HW + 2.5)
    m.cyl((q[0], q[1]), 0.22, 0.02, 0, rng.uniform(0.7, 1.2), C["reed"], seg=5, cap=False)

# ── 서쪽 보트하우스 (물결 지붕) + 선착장 + 카약 ──────────────────
bx = -27; bz = cz(bx) + HW + 10.5                                # 남쪽 물가
m.box((bx, 0, bz), (15, 0.25, 8), C["coping"])
for k in range(8):                                               # 유리벽 + 창틀
    u = -6.5 + k * 13 / 7
    m.box((bx + u, 0.25, bz - 3.3), (0.12, 3.2, 0.12), C["frame"])
m.box((bx, 0.25, bz), (13, 3.2, 6.6), C["glass"], top=C["white"])
m.box((bx, 1.7, bz - 3.32), (13, 0.1, 0.05), C["frame"])
for k in range(16):                                              # 흰 지붕: 물결처럼 오르내리는 판
    u = -8 + k + 0.5; y = 3.55 + 0.45 * np.sin(k / 15 * np.pi * 1.5)
    m.box((bx + u, y, bz), (1.05, 0.22, 9.2), C["roof"])
for u in (-7.6, 7.6):
    for v in (-4.2, 4.2): m.cyl((bx + u, bz + v), 0.12, 0.12, 0, 3.6, C["white"], seg=6)
p, n = frame(bx); dz = p[1] + HW + 1.6
m.box((bx, -0.1, dz - 1.0), (14, 0.22, 3.2), C["deck"])             # 물 위로 나온 데크
for k in range(15): m.box((bx - 7 + k, 0.12, dz - 2.5), (0.06, 0.8, 0.06), C["deck2"])
m.beam((bx - 7, 0.95, dz - 2.5), (bx + 7, 0.95, dz - 2.5), 0.08, 0.08, C["deck2"])
for k in range(6): m.cyl((bx - 6.5 + k * 2.6, dz - 2.4), 0.15, 0.15, WY - 0.2, 0.3, C["deck2"], seg=6)
def kayak(x, z, yaw, col):
    c, s = np.cos(yaw), np.sin(yaw); R = lambda u, v: (x + u * c + v * s, z - u * s + v * c)
    ring = [R(-1.7, 0), R(-1.0, -0.32), R(1.0, -0.32), R(1.7, 0), R(1.0, 0.32), R(-1.0, 0.32)]
    m.prism(ring, WY - 0.05, WY + 0.25, col, top=col)
    m.cyl(R(0, 0), 0.22, 0.22, WY + 0.25, WY + 0.27, C["frame"], seg=6)
for k, col in enumerate([C["kayakR"], C["kayakY"], C["kayakR"], C["kayakY"]]):
    kayak(bx - 5 + k * 1.1, dz - 4.6, np.pi / 2 + 0.1 * k, col)

# ── 수상택시 ───────────────────────────────────────────────
def taxi(x, side):
    p, n = frame(x); dz_ = 0.8 / 15 * np.cos((x + 45) / 15); yaw = -np.arctan2(dz_, 1)
    c, s = np.cos(yaw), np.sin(yaw); q = p + n * side
    R = lambda u, v: (q[0] + u * c + v * s, q[1] - u * s + v * c)
    hull = [R(4.2, 0), R(3.2, -1.25), R(-3.0, -1.3), R(-3.4, -0.9), R(-3.4, 0.9), R(-3.0, 1.3), R(3.2, 1.25)]
    m.prism(hull, WY - 0.3, WY + 0.55, C["hull"], top=C["white"])
    m.prism([R(u * 1.02, v * 1.08) for u, v in [(4.2, 0), (3.2, -1.25), (-3.0, -1.3), (-3.4, -0.9), (-3.4, 0.9), (-3.0, 1.3), (3.2, 1.25)]],
            WY + 0.25, WY + 0.4, C["stripe"])
    cab = [R(2.0, 0), R(1.4, -0.95), R(-2.4, -0.95), R(-2.4, 0.95), R(1.4, 0.95)]
    m.prism(cab, WY + 0.55, WY + 1.0, C["white"])
    m.prism([R(u * 1.0, v * 1.0) for u, v in [(1.9, 0), (1.35, -0.93), (-2.35, -0.93), (-2.35, 0.93), (1.35, 0.93)]], WY + 1.0, WY + 1.85, C["glass2"])
    m.prism([R(u * 1.06, v * 1.12) for u, v in [(2.1, 0), (1.45, -1.0), (-2.5, -1.0), (-2.5, 1.0), (1.45, 1.0)]], WY + 1.85, WY + 2.05, C["white"])
    for k in range(5):                                           # 창틀
        u = 1.2 - k * 0.85
        for v in (-0.95, 0.95): m.box((R(u, v)[0], WY + 1.0, R(u, v)[1]), (0.07, 0.85, 0.07), C["frame"], yaw=yaw)
    for k in range(6):                                           # 뒤쪽 물살
        for v in (-1, 1):
            w = R(-3.8 - k * 1.1, v * (0.6 + k * 0.35)); m.box((w[0], WY + 0.01, w[1]), (1.0, 0.01, 0.22), C["foam"], yaw=yaw + v * 0.35)
taxi(-14, 8); taxi(26, -9)
for x, d, yaw, col in [(-30, -6, 0.2, C["kayakY"]), (-26, -3, -0.1, C["kayakR"]), (36, 12, 3.0, C["kayakR"]), (2, 16, 0.1, C["kayakY"])]:
    p, n = frame(x); q = p + n * d; kayak(q[0], q[1], yaw, col)   # 물 위의 카약

# ── 아치 다리 (매끈한 곡선 상판 + 난간) ─────────────────────────
BX = 12; p0, n0 = frame(BX); T = np.linspace(-1, 1, 25); W2 = 2.2
pts = [(p0 + n0 * t * (HW + 4.5), 4.2 * (1 - t * t) + 0.08) for t in T]
for k in range(len(T) - 1):
    (a, ya), (b, yb) = pts[k], pts[k + 1]; e = np.array([1.0, 0])
    A = [np.array([a[0] - W2, ya, a[1]]), np.array([a[0] + W2, ya, a[1]])]; B = [np.array([b[0] - W2, yb, b[1]]), np.array([b[0] + W2, yb, b[1]])]
    m.quad(A[0], A[1], B[1], B[0], C["white"])
    m.quad(A[0] - [0, 0.45, 0], A[1] - [0, 0.45, 0], B[1] - [0, 0.45, 0], B[0] - [0, 0.45, 0], C["coping"])
    for j in (0, 1):
        m.quad(A[j], B[j], B[j] - [0, 0.45, 0], A[j] - [0, 0.45, 0], C["coping"])
        m.beam(A[j] + [0, 1.0, 0], B[j] + [0, 1.0, 0], 0.1, 0.1, C["frame"])
        if k % 2 == 0: m.beam(A[j], A[j] + [0, 1.0, 0], 0.08, 0.08, C["frame"])
for t in (-1, 1):
    q = p0 + n0 * t * (HW + 4.5); m.box((q[0], 0, q[1]), (4.0, 0.12, 2.0), C["coping"])

# ── 꽃밭과 사슴 우리 ─────────────────────────────────────────
for x, z, col in [(-8, -38, C["flowerR"]), (-3, -40, C["flowerY"]), (2, -37.5, C["flowerV"]), (8, 38, C["flowerY"]), (14, 40, C["flowerR"])]:
    m.cyl((x, z), 2.2, 2.2, 0, 0.12, C["grass2"], seg=10); m.cyl((x, z), 1.8, 1.6, 0.1, 0.35, col, seg=10)
fx, fz, FW, FD = 33, -39, 10, 6
for k in range(11):
    for z_ in (fz - FD / 2, fz + FD / 2): m.box((fx - FW / 2 + k, 0, z_), (0.1, 1.1, 0.1), C["fence"])
for k in range(7):
    for x_ in (fx - FW / 2, fx + FW / 2): m.box((x_, 0, fz - FD / 2 + k), (0.1, 1.1, 0.1), C["fence"])
for y in (0.45, 0.95):
    m.box((fx, y, fz - FD / 2), (FW, 0.08, 0.06), C["fence"]); m.box((fx, y, fz + FD / 2), (FW, 0.08, 0.06), C["fence"])
    m.box((fx - FW / 2, y, fz), (0.06, 0.08, FD), C["fence"]); m.box((fx + FW / 2, y, fz), (0.06, 0.08, FD), C["fence"])
m.box((fx, 0.01, fz), (FW - 0.2, 0.02, FD - 0.2), C["path2"])
def deer(x, z, yaw):
    c, s = np.cos(yaw), np.sin(yaw); R = lambda u, v, y: (x + u * c + v * s, y, z - u * s + v * c)
    m.box((x, 0.75, z), (1.2, 0.55, 0.45), C["deer"], yaw=yaw)
    for u in (-0.45, 0.45):
        for v in (-0.15, 0.15): m.beam(R(u, v, 0), R(u, v, 0.8), 0.1, 0.1, C["deer2"])
    m.beam(R(0.5, 0, 1.1), R(0.8, 0, 1.75), 0.18, 0.18, C["deer"]); m.box(R(0.95, 0, 1.65), (0.45, 0.25, 0.25), C["deer"], yaw=yaw)
    for v in (-0.08, 0.08): m.beam(R(0.85, v, 1.9), R(0.75, v * 3, 2.4), 0.05, 0.05, C["deer2"])
deer(31, -39.5, 0.4); deer(35, -38, 2.6)

# ── 토끼섬: 수로 가운데의 작은 섬 (풀, 바위, 나무, 토끼) ────────────
ix, idd = -4, -11
ip, inn = frame(ix); ic = ip + inn * idd
_th = np.linspace(0, 2 * np.pi, 21)
_rr = [6.5 + 1.2 * np.sin(3 * a + 0.6) + 0.6 * np.sin(5 * a) for a in _th[:-1]]
for j in range(len(_rr)):
    a0, a1 = _th[j], _th[j + 1]; r0, r1 = _rr[j], _rr[(j + 1) % len(_rr)]
    A_ = np.array([ic[0] + r0 * np.cos(a0), WY, ic[1] + r0 * 0.75 * np.sin(a0)]); B_ = np.array([ic[0] + r1 * np.cos(a1), WY, ic[1] + r1 * 0.75 * np.sin(a1)])
    A2 = np.array([ic[0] + r0 * 0.85 * np.cos(a0), 0.15, ic[1] + r0 * 0.85 * 0.75 * np.sin(a0)]); B2 = np.array([ic[0] + r1 * 0.85 * np.cos(a1), 0.15, ic[1] + r1 * 0.85 * 0.75 * np.sin(a1)])
    m.quad(A_, B_, B2, A2, C["stone"] if j % 2 else C["stone2"])
    m.tri(np.array([ic[0], 0.5, ic[1]]), A2, B2, C["grass"] if j % 3 else C["grass2"])
for k in range(9):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(5.0, 6.8)
    blob(ic[0] + r * np.cos(a), WY + 0.3, ic[1] + r * 0.75 * np.sin(a), rng.uniform(0.5, 0.9), C["stone"] if k % 2 else C["stone2"])
for dx, dz, k in [(-1.5, -0.5, "cherry"), (2, 0.8, "round")]: tree(ic[0] + dx, ic[1] + dz, k)
def rabbit(x, z, yaw, col):
    c_, s_ = np.cos(yaw), np.sin(yaw)
    blob(x, 0.75, z, 0.42, col, seg=6); blob(x + 0.45 * c_, 1.05, z - 0.45 * s_, 0.26, col, seg=6)
    for v in (-0.09, 0.09): m.beam((x + 0.45 * c_ + v * s_, 1.2, z - 0.45 * s_ + v * c_), (x + 0.4 * c_ + v * s_, 1.75, z - 0.4 * s_ + v * c_), 0.08, 0.05, col)
for x, z, a, col in [(1, 2, 0.3, C["white"]), (-2.5, 2.2, 2.0, hexcol("#c9b49a")), (3.2, -1.8, 4.0, C["white"]), (0, -2.6, 1.0, hexcol("#8a6a4f"))]:
    rabbit(ic[0] + x, ic[1] + z, a, col)
# ── 분수: 수로 동쪽에 물줄기가 줄지어 솟음 ────────────────────────
for k, x in enumerate(np.arange(24, 44, 3.2)):
    p, n = frame(x); h = 3.5 + 1.8 * np.sin(k * 1.3)
    m.cyl((p[0], p[1]), 0.5, 0.06, WY, WY + h, C["foam"], seg=6, cap=False)
    blob(p[0], WY + h, p[1], 0.7, C["foam"], seg=6)
    m.cyl((p[0], p[1]), 2.0, 2.0, WY + 0.01, WY + 0.03, C["shallow"], seg=12)
# ── 남쪽 물가 계단 테라스 (물로 내려가는 돌 계단에 앉은 사람들) ─────────
for x in np.arange(2, 22, 2.0):
    p, n = frame(x)
    for st in range(4):
        q = p + n * (HW + 1.2 - st * 0.9)
        m.box((q[0], WY + 0.05 + (3 - st) * 0.25 - 0.4, q[1]), (2.05, 0.45, 0.9), C["coping"] if st % 2 else C["stone"], yaw=0)
# ── 달 모양 둥근 보트와 수련 ───────────────────────────────────
def moonboat(x, z, col):
    m.cyl((x, z), 1.3, 1.5, WY - 0.05, WY + 0.45, C["white"], seg=12, top=col)
    m.cyl((x, z), 1.55, 1.55, WY + 0.25, WY + 0.4, C["stripe"], seg=12, cap=False)
    blob(x, WY + 1.0, z, 0.35, hexcol("#f1c9a5"), seg=6); m.cyl((x, z), 0.35, 0.3, WY + 0.45, WY + 0.75, hexcol("#e07a5f"), seg=6)
for x, d, col in [(-14, -14, hexcol("#fff3b0")), (6, -16, hexcol("#bde0fe")), (-20, -6, hexcol("#ffc8dd"))]:
    p, n = frame(x); q = p + n * d; moonboat(q[0], q[1], col)
for _ in range(40):
    x = rng.uniform(-40, 40); p, n = frame(x); s_ = rng.choice([-1, 1]); q = p + n * s_ * rng.uniform(HW - 3, HW - 0.6)
    m.cyl((q[0], q[1]), rng.uniform(0.35, 0.6), 0.5, WY + 0.01, WY + 0.04, hexcol(["#4f8f4a", "#5ea64c"][rng.integers(0, 2)]), seg=7)
    if rng.random() < 0.3: blob(q[0], WY + 0.15, q[1], 0.16, hexcol("#f6a6c1"), seg=5)
# ── 산책하는 사람, 자전거, 돗자리 ───────────────────────────────
def person(x, z, col, y=0.0):
    m.cyl((x, z), 0.3, 0.26, y, y + 1.15, hexcol(col), seg=6); blob(x, y + 1.5, z, 0.28, hexcol("#f1c9a5"), seg=6)
for k in range(14):
    x = rng.uniform(-40, 40); p, n = frame(x); s_ = rng.choice([-1, 1]); q = p + n * s_ * rng.uniform(HW + 3, HW + 5)
    person(q[0], q[1], ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946"][k % 6])
for x in np.arange(4, 20, 2.0):
    if rng.random() < 0.6:
        p, n = frame(x); q = p + n * (HW + 0.3); person(q[0], q[1], ["#ffb703", "#219ebc", "#fb8500"][rng.integers(0, 3)], y=-0.3)
def bike(x, z, yaw, col):
    c_, s_ = np.cos(yaw), np.sin(yaw)
    for u in (-0.55, 0.55): m.cyl((x + u * c_, z - u * s_), 0.35, 0.35, 0.0, 0.08, C["lamp"], seg=8)
    m.beam((x - 0.55 * c_, 0.45, z + 0.55 * s_), (x + 0.55 * c_, 0.45, z - 0.55 * s_), 0.08, 0.08, hexcol(col)); person(x, z, col, y=0.35)
for k, x in enumerate([-30, -6, 18, 36]):
    p, n = frame(x); s_ = 1 if k % 2 else -1; q = p + n * s_ * (HW + 4.2); bike(q[0], q[1], 0.0, ["#e63946", "#2a9d8f"][k % 2])
for x, d, col in [(-36, 24, "#e76f51"), (-10, 25, "#2a9d8f"), (30, -24, "#f4a261"), (-20, -25, "#e9c46a")]:
    p, n = frame(x); q = p + n * d
    m.box((q[0], 0.02, q[1]), (3.2, 0.04, 2.4), hexcol(col), yaw=rng.uniform(-0.4, 0.4))
    person(q[0] - 0.6, q[1], "#457b9d", y=-0.5); person(q[0] + 0.7, q[1] + 0.3, "#ffb4a2", y=-0.5)
# ── 남쪽 산책로를 따라 줄지은 벚나무 ───────────────────────────
for x in np.arange(-42, 44, 6.5):
    p, n = frame(x); q = p + n * (HW + 7.0)
    if abs(q[0] - bx) < 10: continue
    tree(q[0], q[1], "cherry")
# ── 나무 ────────────────────────────────────────────────────
spots = []
while len(spots) < 32:
    x = rng.uniform(-44, 44); s = rng.choice([-1, 1]); d = rng.uniform(HW + 9.5, HW + 15.5)
    p, n = frame(x); q = p + n * s * d
    if abs(q[0] - bx) < 10 and q[1] > HW + 4: continue
    if abs(q[0] - fx) < 7 and abs(q[1] - fz) < 5: continue
    if any(np.hypot(q[0] - a, q[1] - b) < 3.6 for a, b, _ in spots): continue
    kind = rng.choice(["round", "round", "round", "cherry", "pine"]); spots.append((q[0], q[1], kind))
for x, z, k in spots: tree(x, z, k)
m.save(sys.argv[1] if len(sys.argv) > 1 else "central-park.glb", "central-park")
