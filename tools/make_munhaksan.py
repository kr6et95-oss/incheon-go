"""문학산 꼭대기(산성 터, 봉수대, 전망 데크, 표지석)를 코드로 만듭니다. (AI 생성 아님)

부드럽게 솟은 봉우리와 평평한 꼭대기 마당, 곡선으로 휘어 도는 문학산성 돌 성벽(여장과 문), 둥근 봉수대(불과 연기),
가장자리에 달린 나무 전망 데크, 표지석, 꼭대기로 오르는 굽은 흙길, 산기슭을 덮은 숲과 바위를 나타냈습니다.
지형은 어림값이고 실제 산 높이(213m)보다 훨씬 낮게 줄였습니다. 원점은 봉우리 가운데입니다.
사용: python3 tools/make_munhaksan.py assets/munhaksan/munhaksan.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(6)
C = {k: hexcol(v) for k, v in dict(g1="#5f9445", g2="#7fae58", g3="#93bf68", edge="#8d9a6a", soil="#c4ad84", plaza="#d8ccb0",
    st1="#bdb4a2", st2="#a69d8b", st3="#cfc7b6", st4="#958c7b", cap="#8f877a", wood="#9a7350", wood2="#6e5036", mark="#7f7c76",
    fire="#f08a2c", fire2="#ffd166", smoke="#e6e3dc", rock="#8f877a", rock2="#a39b8c").items()}
TOP, R0 = 10.0, 11.0
def hgt(x, z):
    r = np.hypot(x, z)
    if r < R0: return TOP
    return TOP * np.exp(-((r - R0) / 20.0) ** 2 * 1.2) + 0.6 * np.sin(x * 0.2) * np.sin(z * 0.17) * min(1, (r - R0) / 10)
def gcol(x, z, t):
    r = np.hypot(x, z)
    if r < R0 - 0.5: return mix(C["plaza"], C["soil"], 0.5 + 0.5 * np.sin(x * 0.7 + z * 0.5))
    c = mix(C["g3"], C["g1"], min(1, (r - R0) / 25)); c = mix(c, C["g2"], 0.5 + 0.5 * np.sin(x * 0.35 - z * 0.27))
    return mix(c, C["edge"], max(0, t - 0.75) / 0.25)
ground(m, lambda th: 52 + 6 * np.sin(3 * th + 0.4) + 4 * np.sin(5 * th + 2), C["g2"], C["edge"], rings=12, seg=64, hfun=hgt, colfun=gcol, drop=0.5)
# 문학산성: 꼭대기 둘레를 반 넘게 감싸는 돌 성벽 (여장, 남쪽에 문)
RW, HW = R0 + 1.5, 2.6
angs = np.linspace(-0.3 * np.pi, 1.25 * np.pi, 46)
for k in range(len(angs) - 1):
    a0, a1 = angs[k], angs[k + 1]; am = (a0 + a1) / 2
    if 0.42 * np.pi < am < 0.58 * np.pi: continue              # 문 자리
    p0 = np.array([RW * np.cos(a0), RW * np.sin(a0)]); p1 = np.array([RW * np.cos(a1), RW * np.sin(a1)])
    c = (p0 + p1) / 2; L = np.linalg.norm(p1 - p0) + 0.05; yaw = -np.arctan2(p1[1] - p0[1], p1[0] - p0[0])
    yb = hgt(c[0] * 1.08, c[1] * 1.08) - 0.8
    for r in range(3):
        m.box((c[0], yb + r * HW / 3, c[1]), (L, HW / 3 - 0.04, 1.6 + 0.08 * (r % 2)), [C["st1"], C["st2"], C["st3"]][(k + r) % 3], yaw=yaw)
    if k % 2 == 0: m.box((c[0], yb + HW, c[1]), (L * 0.8, 0.9, 0.9), C["st3"], yaw=yaw, top=C["cap"])
for s in (-1, 1):                                                # 문 양쪽 기둥 돌
    a = 0.5 * np.pi + s * 0.085 * np.pi; m.box((RW * np.cos(a), TOP - 1, RW * np.sin(a)), (1.8, HW + 1.4, 1.8), C["st4"])
# 봉수대: 둥근 돌 굴뚝 + 불 + 연기
bx, bz = -4, -3
m.cyl((bx, bz), 2.6, 2.2, TOP, TOP + 1.4, C["st2"], seg=14, top=C["st3"])
m.cyl((bx, bz), 1.7, 1.4, TOP + 1.4, TOP + 3.8, C["st1"], seg=14, top=C["st4"])
m.cyl((bx, bz), 1.1, 0.2, TOP + 3.8, TOP + 5.3, C["fire"], seg=8); m.cyl((bx, bz), 0.7, 0.1, TOP + 3.9, TOP + 5.8, C["fire2"], seg=8)
for k, (dx, dy, r) in enumerate([(0.3, 7.2, 1.3), (0.9, 8.8, 1.6), (1.8, 10.6, 1.9), (3.0, 12.4, 2.1)]):
    blob(m, bx + dx, TOP + dy, bz - dx * 0.4, r, C["smoke"], seg=7)
# 표지석과 꼭대기 마당 둘레 돌
m.box((4, TOP, -4), (1.6, 0.5, 1.0), C["st2"]); m.box((4, TOP + 0.5, -4), (1.0, 2.0, 0.6), C["mark"])
for k in range(10):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(3, 8); blob(m, r * np.cos(a), TOP + 0.2, r * np.sin(a), rng.uniform(0.3, 0.6), C["rock2"], seg=5)
# 전망 데크 (북동쪽 가장자리에서 밖으로 내민 나무 마루 + 난간)
da = -0.25 * np.pi; dx, dz = np.cos(da), np.sin(da)
for k in range(5):
    r = R0 - 1 + k * 1.6; c = (r * dx, r * dz)
    m.box((c[0], TOP + 0.2, c[1]), (1.65, 0.2, 5.0), C["wood"] if k % 2 else C["wood2"], yaw=-da)
    if r > R0: m.box((c[0], hgt(*c) - 0.3, c[1]), (0.3, TOP + 0.5 - hgt(*c), 0.3), C["wood2"])
for s in (-1, 1):
    p0 = np.array([(R0 - 1) * dx, (R0 - 1) * dz]) + s * 2.4 * np.array([-dz, dx]); p1 = p0 + 7.0 * np.array([dx, dz])
    m.beam((p0[0], TOP + 1.3, p0[1]), (p1[0], TOP + 1.3, p1[1]), 0.12, 0.12, C["wood2"])
    for t in np.linspace(0, 1, 5): q = p0 + (p1 - p0) * t; m.box((q[0], TOP + 0.4, q[1]), (0.1, 0.95, 0.1), C["wood2"])
pe = np.array([(R0 + 6) * dx, (R0 + 6) * dz]) ; ne = np.array([-dz, dx])
m.beam((pe[0] - ne[0] * 2.4, TOP + 1.3, pe[1] - ne[1] * 2.4), (pe[0] + ne[0] * 2.4, TOP + 1.3, pe[1] + ne[1] * 2.4), 0.12, 0.12, C["wood2"])
# 꼭대기로 오르는 굽은 흙길 (남쪽 문 → 산기슭)
pts = smooth_path([(0, RW + 0.5), (6, 18), (14, 24), (12, 34), (2, 42), (-6, 52)], n=40)
ribbon(m, pts, 2.2, 0.08, C["soil"], hfun=hgt)
# 숲: 산기슭에 촘촘히 (길과 꼭대기는 피함)
placed = []
while len(placed) < 70:
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(R0 + 5, 50); x, z = r * np.cos(a), r * np.sin(a)
    if min(np.hypot(p[0] - x, p[1] - z) for p in pts) < 3.5: continue
    if abs(np.arctan2(z, x) - da) < 0.25 and r < R0 + 10: continue
    if any(np.hypot(px - x, pz - z) < 4.2 for px, pz in placed): continue
    placed.append((x, z)); tree(m, x, z, rng, kind=rng.choice(["korpine", "round", "dark", "round", "autumn" if rng.random() < 0.2 else "dark"]), y0=hgt(x, z) - 0.2)
for _ in range(14):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(R0 + 3, 40); x, z = r * np.cos(a), r * np.sin(a)
    blob(m, x, hgt(x, z), z, rng.uniform(0.8, 1.8), C["rock"] if rng.random() < 0.5 else C["rock2"], seg=5)
m.save(sys.argv[1] if len(sys.argv) > 1 else "munhaksan.glb", "munhaksan")
