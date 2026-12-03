"""부평도호부청사(옛 부평도호부 관아의 내아)를 코드로 만듭니다. (AI 생성 아님)

부평초등학교 운동장 한쪽에 남은 앞면 6칸·옆면 2칸의 팔작지붕 기와집입니다.
- 장대석 기단 위의 나무 기둥, 흰 벽과 띠살문, 처마 끝이 살짝 들린 팔작지붕
- 긴 돌로 단을 쌓은 네모난 연못, 노랗게 물든 큰 은행나무, 줄지어 선 선정비(돌비석)
- 학교 운동장 흙바닥과 낮은 담장
치수는 어림값입니다. 건물 앞(남쪽)이 +z, 원점은 건물 가운데입니다.
사용: python3 tools/make_bupyeong_dohobu.py assets/bupyeong-dohobu/bupyeong-dohobu.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(21)
C = {k: hexcol(v) for k, v in dict(grass="#7fae58", grass2="#6c9c4b", field="#c9b48e", field2="#bfa883", stone="#bdb6a6", stone2="#a8a192",
    stone3="#cfc8b9", wood="#7a4a32", wood2="#5c3523", wall="#efe8d8", door="#9a6b45", paper="#f4efe2", roof="#4a4f55", roof2="#3c4146",
    ridge="#2f3338", rafter="#6b3d29", green="#3f7d6a", water="#5f8fa6", water2="#7aa9bd", gold="#e8b923", gold2="#d9a01b", gold3="#f2cc4a",
    fence="#d8d2c4", fence2="#b9b2a3", path="#d7cdb6").items()}

# 땅: 잔디 마당 + 남동쪽은 학교 운동장 흙바닥
def gcol(x, z, t):
    c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.4))
    if x > 14 or z > 16: c = mix(C["field"], C["field2"], 0.5 + 0.5 * np.sin(x * 0.7))
    return mix(c, hexcol("#9a9a7a"), max(0, t - 0.85) / 0.15)
ground(m, lambda th: 36 + 3 * np.sin(3 * th) + 2 * np.sin(5 * th + 1), C["grass"], C["grass2"], rings=8, seg=56, colfun=gcol, drop=0.3)
ribbon(m, smooth_path([(0, 5), (0, 10), (-2, 16), (-6, 24), (-8, 32)], n=14), 2.2, 0.04, C["path"])

# ── 기단 (장대석 두 단) ─────────────────────────────────────────────────
KAN, NX, NZ = 2.6, 6, 2
L, D = KAN * NX, KAN * NZ                    # 15.6 x 5.2
m.box((0, 0, 0), (L + 2.4, 0.45, D + 2.4), C["stone2"], top=C["stone3"])
m.box((0, 0.45, 0), (L + 1.4, 0.35, D + 1.4), C["stone"], top=C["stone3"])
for k in range(3):                            # 가운데 돌계단
    m.box((0, 0.27 * k, D / 2 + 1.5 + 0.45 * (2 - k)), (2.4, 0.27, 0.45), C["stone3"] if k % 2 else C["stone"])
FY = 0.8                                     # 마루 높이
m.box((0, FY - 0.05, 0), (L + 0.6, 0.12, D + 0.6), C["wood2"])

# ── 기둥과 벽 ─────────────────────────────────────────────────────────
H = 3.1
xs = np.linspace(-L / 2, L / 2, NX + 1); zs = np.linspace(-D / 2, D / 2, NZ + 1)
for x in xs:
    for z in (zs[0], zs[-1]):
        m.cyl((x, z), 0.42, 0.42, FY - 0.05, FY + 0.12, C["stone2"], seg=8)        # 주춧돌
        m.cyl((x, z), 0.2, 0.18, FY, FY + H, C["wood"], seg=8)
for z in zs[1:-1]:
    for x in (xs[0], xs[-1]):
        m.cyl((x, z), 0.2, 0.18, FY, FY + H, C["wood"], seg=8)
# 창방(기둥 위 가로 부재)과 녹색 단청 띠
for z in (zs[0], zs[-1]):
    m.box((0, FY + H - 0.35, z), (L + 0.3, 0.38, 0.3), C["wood2"])
    m.box((0, FY + H - 0.05, z), (L + 0.4, 0.22, 0.34), C["green"])
for x in (xs[0], xs[-1]):
    m.box((x, FY + H - 0.35, 0), (0.3, 0.38, D + 0.3), C["wood2"])
    m.box((x, FY + H - 0.05, 0), (0.34, 0.22, D + 0.4), C["green"])
# 앞면: 가운데 두 칸은 대청(띠살 분합문), 양옆은 방(흰 벽 + 띠살 창)
def tti_door(x0, x1, z, y0, y1, col):
    w = x1 - x0; m.box(((x0 + x1) / 2, y0, z), (w, y1 - y0, 0.08), col)
    for k in range(1, 4):                                                       # 문짝 나눔
        m.box((x0 + w * k / 4, y0, z + 0.05), (0.06, y1 - y0, 0.04), C["wood2"])
    for yy in np.linspace(y0 + 0.2, y1 - 0.2, 7):                              # 띠살
        m.box(((x0 + x1) / 2, yy, z + 0.06), (w - 0.1, 0.04, 0.03), C["door"])
    m.box(((x0 + x1) / 2, y0, z + 0.06), (w, 0.08, 0.04), C["wood2"]); m.box(((x0 + x1) / 2, y1 - 0.08, z + 0.06), (w, 0.08, 0.04), C["wood2"])
for i in range(NX):
    x0, x1 = xs[i] + 0.2, xs[i + 1] - 0.2
    for z, s in ((zs[-1], 1), (zs[0], -1)):
        if s == 1 and i in (2, 3):
            tti_door(x0, x1, z, FY + 0.05, FY + H - 0.45, C["paper"])
        else:
            m.box(((x0 + x1) / 2, FY, z), (x1 - x0, H - 0.4, 0.14), C["wall"])
            m.box(((x0 + x1) / 2, FY + 0.55, z), (x1 - x0, 0.12, 0.18), C["wood2"])       # 하인방
            if (i + (s == -1)) % 2 == 0:
                cx = (x0 + x1) / 2; tti_door(cx - 0.6, cx + 0.6, z + s * 0.05, FY + 0.9, FY + 2.2, C["paper"])
for x in (xs[0], xs[-1]):
    for j in range(NZ):
        m.box((x, FY, (zs[j] + zs[j + 1]) / 2), (0.14, H - 0.4, KAN - 0.4), C["wall"])
        m.box((x, FY + 0.55, (zs[j] + zs[j + 1]) / 2), (0.18, 0.12, KAN - 0.4), C["wood2"])
# 쪽마루
m.box((0, FY - 0.3, D / 2 + 0.55), (L + 0.2, 0.18, 0.8), C["wood"])

# ── 팔작지붕 ───────────────────────────────────────────────────────────
E = 1.5; ye = FY + H + 0.15; yh = ye + 1.7; yr = yh + 1.6; lift = 0.55
ex, ez = L / 2 + E, D / 2 + E
hx, hz = L / 2 - 0.9, D / 2 * 0.42
def V(x, y, z): return np.array([x, y, z], float)
eave = [V(-ex, ye + lift, ez), V(ex, ye + lift, ez), V(ex, ye + lift, -ez), V(-ex, ye + lift, -ez)]
emid = [V(0, ye, ez), V(ex, ye + 0.1, 0), V(0, ye, -ez), V(-ex, ye + 0.1, 0)]
hip = [V(-hx, yh, hz), V(hx, yh, hz), V(hx, yh, -hz), V(-hx, yh, -hz)]
# 아래 우진각 부분: 처마선이 가운데로 갈수록 살짝 내려가는(곡선) 모양
for a, b, mid, ha, hb, col in ((eave[0], eave[1], emid[0], hip[0], hip[1], C["roof"]), (eave[2], eave[3], emid[2], hip[2], hip[3], C["roof2"]),
                                (eave[1], eave[2], emid[1], hip[1], hip[2], C["roof2"]), (eave[3], eave[0], emid[3], hip[3], hip[0], C["roof"])):
    hm = (ha + hb) / 2
    m.quad(a, mid, hm, ha, col); m.quad(mid, b, hb, hm, col)
    m.beam(a + V(0, 0.08, 0), mid + V(0, 0.08, 0), 0.25, 0.18, C["ridge"]); m.beam(mid + V(0, 0.08, 0), b + V(0, 0.08, 0), 0.25, 0.18, C["ridge"])
# 위 맞배 부분 + 합각(삼각 벽)
r0, r1 = V(-hx, yr, 0), V(hx, yr, 0)
m.quad(hip[0], hip[1], r1, r0, C["roof"]); m.quad(hip[3], hip[2], r1, r0, C["roof2"])
for s, (p, q) in ((1, (hip[1], hip[2])), (-1, (hip[0], hip[3]))):
    r = r1 if s == 1 else r0
    m.tri(p + V(-s * 0.3, 0, 0), q + V(-s * 0.3, 0, 0), r + V(-s * 0.3, -0.1, 0), C["wall"])
    m.beam(p + V(0, 0.05, 0), r + V(0, 0.05, 0), 0.3, 0.22, C["ridge"]); m.beam(q + V(0, 0.05, 0), r + V(0, 0.05, 0), 0.3, 0.22, C["ridge"])
# 기와골 (지붕 위 줄)
for t in np.linspace(-0.92, 0.92, 15):
    for z, s in ((1, 1), (-1, -1)):
        a = V(t * ex, ye + lift * abs(t) ** 3 + 0.05, s * ez); b = V(t * hx, yh + 0.05, s * hz); c = V(t * hx, yr + 0.02, 0)
        m.beam(a, b, 0.12, 0.1, C["ridge"])
        if abs(t) * ex < hx: m.beam(b, c, 0.12, 0.1, C["ridge"])
m.beam(r0 + V(-0.5, 0.1, 0), r1 + V(0.5, 0.1, 0), 0.55, 0.45, C["ridge"])        # 용마루
for p in (r0, r1): m.box((p[0], p[1] + 0.2, 0), (0.5, 0.9, 0.5), C["ridge"])   # 취두
# 서까래 끝
for x in np.linspace(-L / 2 - 0.8, L / 2 + 0.8, 26):
    for s in (1, -1): m.beam(V(x, ye - 0.15, s * (D / 2 + 0.1)), V(x, ye + 0.15 + lift * (abs(x) / ex) ** 3, s * (ez - 0.15)), 0.14, 0.14, C["rafter"])

# ── 네모난 연못 (긴 돌로 단을 쌓음) ─────────────────────────────────────
PX, PZ, PW, PD = -14.0, 12.0, 8.0, 6.0
def rim(cx, cz, w, d, t, y0, h, col, top):
    m.box((cx, y0, cz - d / 2 - t / 2), (w + 2 * t, h, t), col, top=top); m.box((cx, y0, cz + d / 2 + t / 2), (w + 2 * t, h, t), col, top=top)
    m.box((cx - w / 2 - t / 2, y0, cz), (t, h, d), col, top=top); m.box((cx + w / 2 + t / 2, y0, cz), (t, h, d), col, top=top)
rim(PX, PZ, PW, PD, 0.8, -0.4, 0.75, C["stone"], C["stone3"])
rim(PX, PZ, PW + 1.6, PD + 1.6, 0.5, -0.2, 0.4, C["stone2"], C["stone"])
m.box((PX, -0.5, PZ), (PW, 0.55, PD), C["water"], top=C["water2"])
for k in range(5): blob(m, PX - 2.5 + k * 1.3, 0.08, PZ + rng.uniform(-2, 2), 0.35, hexcol("#5e9a4c"), seg=5)   # 연잎
for x0 in np.arange(PX - PW / 2 - 0.8, PX + PW / 2 + 0.8, 1.2):              # 장대석 이음매
    for zz in (PZ - PD / 2 - 0.8, PZ + PD / 2 + 0.8): m.box((x0, 0.29, zz), (0.05, 0.03, 0.8), C["stone2"])

# ── 큰 은행나무 (가을빛) ───────────────────────────────────────────────
GX, GZ = 13.0, 9.0
m.cyl((GX, GZ), 1.0, 0.75, 0, 7.5, hexcol("#6e5a45"), seg=10)
for dx, dz, dy in ((2.2, 0.5, 6.5), (-1.8, 1.4, 7.5), (0.6, -2.0, 8.5)):
    m.beam((GX, 5.5, GZ), (GX + dx, dy, GZ + dz), 0.5, 0.5, hexcol("#6e5a45"))
for k, (dx, dy, dz, r) in enumerate([(0, 11.5, 0, 4.6), (2.6, 9.2, 0.6, 3.6), (-2.6, 9.6, 1.2, 3.5), (0.8, 13.6, -0.8, 3.0), (-1.4, 8.0, -2.2, 3.0), (2.0, 7.6, 2.4, 2.6)]):
    blob(m, GX + dx, dy, GZ + dz, r, [C["gold"], C["gold2"], C["gold3"]][k % 3], seg=7)
for _ in range(40):                                                            # 떨어진 은행잎
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(1.5, 7); x, z = GX + r * np.cos(a), GZ + r * np.sin(a)
    m.cyl((x, z), rng.uniform(0.25, 0.5), 0.1, 0.02, 0.06, C["gold3"], seg=5)
m.cyl((GX, GZ), 2.0, 2.0, 0, 0.35, C["stone2"], seg=12, top=hexcol("#8a7a5c"))   # 둘레 돌

# ── 선정비 (돌비석들이 줄지어 섬) ─────────────────────────────────────
for k in range(9):
    x = -16 + k * 1.6; z = -9.0 + 0.15 * np.sin(k)
    h = rng.uniform(1.4, 2.1)
    m.box((x, 0, z), (1.0, 0.35, 0.7), C["stone2"])
    m.box((x, 0.35, z), (0.7, h, 0.25), [C["stone"], C["stone3"], hexcol("#9f9a8f")][k % 3])
    if k % 3 == 0: m.box((x, 0.35 + h, z), (0.95, 0.3, 0.45), C["stone2"])            # 지붕돌

# ── 낮은 담장 (학교 운동장 쪽) ─────────────────────────────────────────
for x0, x1, z in ((-20, 6, 20.0),):
    m.box(((x0 + x1) / 2, 0, z), (x1 - x0, 1.2, 0.4), C["fence"], top=C["fence2"])
for z0, z1, x in ((-14, 20, 20.0),):
    m.box((x, 0, (z0 + z1) / 2), (0.4, 1.2, z1 - z0), C["fence"], top=C["fence2"])
# 나무와 덤불
for x, z, k in [(-22, -2, "round"), (-24, -14, "dark"), (-6, -16, "round"), (8, -16, "dark"), (22, -12, "round"), (-26, 10, "dark")]:
    tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8))
for _ in range(16):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(12, 26); x, z = r * np.cos(a), r * np.sin(a)
    if (abs(x - PX) < 6 and abs(z - PZ) < 5) or (abs(x - GX) < 5 and abs(z - GZ) < 5) or abs(x) < 4: continue
    blob(m, x, 0.4, z, rng.uniform(0.6, 1.1), hexcol(["#4f8f4a", "#5ea64c", "#6aa84f"][rng.integers(0, 3)]), seg=6)
# 안내판
m.box((4.5, 0, 9.5), (0.15, 1.1, 0.15), C["wood2"]); m.box((4.5, 1.0, 9.5), (1.6, 1.0, 0.12), hexcol("#4b3a2a"))
m.save(sys.argv[1] if len(sys.argv) > 1 else "bupyeong-dohobu.glb", "bupyeong-dohobu")
