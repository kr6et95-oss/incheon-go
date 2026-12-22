"""2026-12-05 에 추가한 새 랜드마크 11곳의 단순한 3D 모델을 코드로 만듭니다. (AI 생성 아님)

카드 그림과 data/world.js 의 facts, docs/new-landmarks-notes.md 를 보고 '알아볼 수 있을 만큼만' 단순하게 만들었어요.
치수와 배치는 모두 어림값입니다. 앞(정문 쪽)이 남쪽(+z), 원점은 랜드마크 가운데입니다. (덕진진만 앞이 동쪽 +x)
사용: python tools/make_new_landmarks.py            → 11곳 모두 assets/<id>/<id>.glb 로 저장
      python tools/make_new_landmarks.py woninjae   → 한 곳만
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, ground, blob, tree, ribbon, smooth_path, mix
from hanok import H, V, place, hall, sammun, hongsalmun, tile_wall, fort_wall, arch_gate, stele, lantern, big_tree, willow, cannon, roof_paljak, jangdok, bench, reeds, flowers, lotus_lanterns, well, persimmon

C = {k: hexcol(v) for k, v in dict(grass="#7fae58", grass2="#6c9c4b", edge="#8d9a6a", yard="#d9ccaf", yard2="#cdbf9f", path="#d7cdb6",
    pave="#c9c2b2", pave2="#b9b2a2", dirt="#b9a47e", rock="#8f877a", rock2="#a39b8c", rock3="#7a7266", sand="#d8c9a0",
    water="#5f9fbf", water2="#7ab6d0", foam="#e8f2f4", leaf="#c9a63a", flag="#c8322d", flag2="#2a4f9a", white="#f2f0ea").items()}
SHRUB = ["#4f8f4a", "#5ea64c", "#6aa84f"]

def lawn(m, R, wob=(2.5, 1.5), seed=0, yard=None, hfun=None, drop=0.4):
    """둥근 잔디 땅. yard=(x0, z0, x1, z1) 안은 흙 마당 색."""
    def gcol(x, z, t):
        c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.31 + z * 0.37 + seed))
        if yard and yard[0] < x < yard[2] and yard[1] < z < yard[3]: c = mix(C["yard"], C["yard2"], 0.5 + 0.5 * np.sin(x * 0.7))
        return mix(c, C["edge"], max(0, t - 0.82) / 0.18)
    ground(m, lambda th: R + wob[0] * np.sin(3 * th + seed) + wob[1] * np.sin(5 * th + 1 + seed), C["grass"], C["edge"],
           rings=8, seg=56, hfun=hfun, colfun=gcol, drop=drop)

def shrubs(m, rng, n, rmin, rmax, avoid=lambda x, z: False, hfun=None):
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi); r = rng.uniform(rmin, rmax); x, z = r * np.cos(a), r * np.sin(a)
        if avoid(x, z): continue
        blob(m, x, (hfun(x, z) if hfun else 0) + 0.35, z, rng.uniform(0.6, 1.1), hexcol(SHRUB[rng.integers(0, 3)]), seg=6)

def paving(m, x0, z0, x1, z1, y=0.02, step=1.6):
    """얇은 박석(돌판) 길. 줄마다 색을 조금씩 바꿈."""
    n = max(1, int(abs(z1 - z0) // step))
    for k in range(n):
        za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        m.box(((x0 + x1) / 2, 0, (za + zb) / 2), (abs(x1 - x0), y + 0.04 * (k % 2), abs(zb - za) - 0.06), C["pave"] if k % 2 else C["pave2"])

def pavers(m, x0, z0, x1, z1, rng, step=1.4, y=0.03):
    """마당에 깐 박석: 크기는 같고 색이 조금씩 다른 돌판 (윗면만)."""
    for x in np.arange(x0, x1 - 0.1, step):
        for z in np.arange(z0, z1 - 0.1, step):
            c = mix(C["pave"], C["pave2"], rng.uniform(0, 1)); g = 0.08
            xa, xb, za, zb = x + g, min(x + step, x1) - g, z + g, min(z + step, z1) - g
            m.quad(V(xa, y, zb), V(xb, y, zb), V(xb, y, za), V(xa, y, za), c)

def walls_rect(m, x0, z0, x1, z1, gate_w, h=2.0, gate_side="s"):
    """네모난 담장. 남쪽(gate_side='s') 가운데에 gate_w 너비의 틈을 둠."""
    g = gate_w / 2
    tile_wall(m, (x0, z0), (x1, z0), h); tile_wall(m, (x0, z0), (x0, z1), h); tile_wall(m, (x1, z0), (x1, z1), h)
    tile_wall(m, (x0, z1), (-g, z1), h); tile_wall(m, (g, z1), (x1, z1), h)

def flagpole(m, x, z, h=8.0, col=None, y0=0.0):
    m.cyl((x, z), 0.08, 0.06, y0, y0 + h, H["wood2"], seg=6)
    m.quad(V(x, y0 + h - 0.2, z), V(x + 2.2, y0 + h - 0.5, z + 0.2), V(x + 2.2, y0 + h - 1.9, z + 0.2), V(x, y0 + h - 1.7, z), col or C["flag"])

def sign(m, x, z, yaw=0.0):
    def s(t):
        for sx in (-0.7, 0.7): t.box((sx, 0, 0), (0.14, 1.1, 0.14), H["wood2"])
        t.box((0, 0.9, 0), (1.7, 1.0, 0.12), hexcol("#4b3a2a")); t.box((0, 1.0, 0.07), (1.4, 0.8, 0.03), hexcol("#e8e2d4"))
    place(m, s, x, z, yaw)


# ── 인천도호부 관아 (문학경기장 옆 재현 관아) ─────────────────────────────
def incheon_dohobu(m, rng):
    """삼문을 지나 흙마당, 가운데가 솟은 객사(정청 + 좌우 날개), 마당 양옆의 긴 건물, 둘레 담장."""
    def hill(x, z): return max(0.0, (-21 - z) * 0.45)                                     # 뒤로 문학산 자락이 솟음
    lawn(m, 36, seed=1, yard=(-18, -16, 18, 14), hfun=hill)
    walls_rect(m, -18, -16, 18, 14, 9.2)
    pavers(m, -11.5, -3.5, 11.5, 12.5, rng, step=1.6)
    for sx in (-1, 1): flagpole(m, sx * 6.5, 16.0, h=7.5, col=C["flag"] if sx < 0 else C["flag2"])
    for k in range(5): stele(m, -16 + k * 1.6, 18.5, h=rng.uniform(1.3, 1.8), w=0.7)                       # 선정비 줄
    stele(m, 4.2, 21.0, h=1.2, w=0.5, roof=False)                                                       # 하마비
    big_tree(m, 23, 17, rng, r=4.2, h=12, cols=(H["gold"], H["gold2"], H["gold3"]))
    for _ in range(30):
        x, z = 23 + rng.uniform(-5, 5), 17 + rng.uniform(-5, 5); m.cyl((x, z), rng.uniform(0.2, 0.4), 0.08, 0.02, 0.06, H["gold3"], seg=5)
    for sx in (-1, 1): bench(m, sx * 9.0, 22.0, 0.0)
    place(m, lambda t: sammun(t, w=2.8, Hc=3.0), 0, 14)
    paving(m, -1.3, 12.4, 1.3, -3.6)
    place(m, lambda t: hall(t, nx=3, nz=2, kan=2.6, Hc=3.4, FY=1.0, doors="red", rise=1.6, top=1.5), 0, -9)       # 정청 (가운데, 높게)
    for sx in (-1, 1):                                                                                              # 좌우 날개 (낮게)
        place(m, lambda t: hall(t, nx=3, nz=2, kan=2.4, Hc=2.7, FY=0.8, rise=1.2, top=1.1, E=1.2), sx * 7.6, -9)
    for sx in (-1, 1):                                                                                              # 마당 양옆 건물
        place(m, lambda t: hall(t, nx=4, nz=2, kan=2.4, kz=2.0, Hc=2.6, FY=0.6, roof="matbae", dan=False), sx * 12.8, 3.0, -sx * np.pi / 2)
    for x, z, k in [(-24, -12, "korpine"), (-26, 4, "round"), (24, -14, "korpine"), (25, 6, "round"), (-12, 24, "round"), (14, 23, "korpine"),
                    (0, -24, "dark"), (-14, -24, "korpine"), (13, -24, "dark")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8), y0=hill(x, z) - 0.1)
    for _ in range(8):
        x = rng.uniform(-30, 30); z = rng.uniform(-34, -26)
        if x * x + z * z < 34 ** 2: tree(m, x, z, rng, kind=["korpine", "dark"][rng.integers(0, 2)], h=rng.uniform(7, 9), y0=hill(x, z) - 0.2)
    shrubs(m, rng, 16, 21, 31, avoid=lambda x, z: z > 15 and abs(x) < 18, hfun=hill)
    sign(m, 6.5, 19)
    ribbon(m, smooth_path([(0, 16), (0, 24), (-3, 30), (-5, 37)], n=10), 3.0, 0.04, C["path"])


# ── 인천향교 (홍살문 → 외삼문 → 명륜당 → 높은 단 위의 대성전) ─────────────────
def incheon_hyanggyo(m, rng):
    lawn(m, 33, seed=2, yard=(-13, -19, 13, 11))
    place(m, hongsalmun, 0, 21)
    stele(m, -5.5, 20, h=1.3, w=0.55, roof=False)                                       # 하마비
    paving(m, -1.2, 29, 1.2, 12.6)
    walls_rect(m, -13, -19, 13, 11, 8.8)
    place(m, lambda t: sammun(t, w=2.6, Hc=2.8), 0, 11)
    paving(m, -1.1, 9.8, 1.1, 5.0)
    place(m, lambda t: hall(t, nx=5, nz=2, kan=2.4, Hc=2.9, FY=0.7, dan=False, roof="paljak", rise=1.3, top=1.2), 0, 1.5)   # 명륜당
    for sx in (-1, 1):                                                                                     # 동재·서재
        place(m, lambda t: hall(t, nx=3, nz=1, kan=2.2, kz=2.4, Hc=2.4, FY=0.5, dan=False, roof="matbae"), sx * 10.2, 6.0, -sx * np.pi / 2)
    pavers(m, -7.5, 5.2, 7.5, 9.8, rng)
    big_tree(m, -9.8, -3.5, rng, r=3.0, h=10, cols=(H["gold"], H["gold2"], H["gold3"]))
    m.box((0, 0, -13.5), (24.0, 1.4, 11.0), H["stone2"], top=C["yard"])                     # 뒤쪽 높은 단 (전학후묘)
    for k in range(4): m.box((0, 0.35 * k, -7.6 + 0.45 * (3 - k)), (3.0, 0.35, 0.45), H["stone3"] if k % 2 else H["stone"])
    place(m, lambda t: hall(t, nx=3, nz=2, kan=2.8, Hc=3.2, FY=0.8, doors="red", y0=1.4, rise=1.5, top=1.3), 0, -13.5)       # 대성전
    for x, z, k in [(-20, -6, "korpine"), (20, -8, "korpine"), (-18, 14, "round"), (18, 14, "round"), (-8, -24, "dark"), (8, -25, "dark"),
                    (-24, 6, "round"), (24, 4, "dark")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8))
    big_tree(m, -9, 17, rng, r=3.6, h=11, cols=(H["gold"], H["gold2"], H["gold3"]))     # 은행나무
    for _ in range(40):
        x, z = rng.uniform(-15, 15), rng.uniform(12, 24)
        if abs(x) > 1.6: m.cyl((x, z), rng.uniform(0.2, 0.4), 0.08, 0.02, 0.06, H["gold3"], seg=5)
    for sx in (-1, 1): lantern(m, sx * 2.2, 15.5, h=1.6)
    shrubs(m, rng, 12, 16, 29, avoid=lambda x, z: abs(x) < 4)


# ── 원인재 (높은 돌 축대 위의 재실, 좌우 곁채, 소나무) ──────────────────────
def woninjae(m, rng):
    lawn(m, 32, seed=3, yard=(-14, -14, 14, 12))
    walls_rect(m, -14, -14, 14, 12, 3.4, h=1.9)
    place(m, lambda t: sammun(t, w=2.4, Hc=2.6, raised=True, col=H["door"]), 0, 12)
    pavers(m, -9.0, 0.2, 9.0, 10.8, rng, step=1.5)
    m.box((0, 0, -6), (20, 1.3, 9.0), H["stone2"], top=C["yard2"])                       # 축대
    for sx in (-1, 1): stele(m, sx * 4.5, 16.5, h=1.7, w=0.75)                            # 비석 한 쌍
    for sx in (-1, 1): bench(m, sx * 10.0, 19.0, 0.3 * sx)
    flowers(m, -6.5, 21, rng, n=10, spread=1.5); flowers(m, 7.0, 21.5, rng, n=10, spread=1.5)
    for sx in (-1, 1): lantern(m, sx * 3.0, -1.0, h=1.5, y0=1.3)
    for x0 in np.arange(-9.6, 9.7, 1.6):
        for yy in (0.15, 0.7): m.box((x0 + (0.8 if yy > 0.5 else 0), yy, -1.48), (1.45, 0.45, 0.04), H["stone3"])
    for k in range(4): m.box((0, 0.33 * k, -0.9 + 0.45 * (3 - k)), (3.0, 0.33, 0.45), H["stone3"] if k % 2 else H["stone"])
    place(m, lambda t: hall(t, nx=5, nz=2, kan=2.4, Hc=2.9, FY=0.8, dan=False, y0=1.3, rise=1.4, top=1.3), 0, -6.5)   # 재실 본채
    for sx in (-1, 1):
        place(m, lambda t: hall(t, nx=3, nz=1, kan=2.3, kz=2.6, Hc=2.5, FY=0.5, dan=False, roof="matbae"), sx * 9.8, 5.0, -sx * np.pi / 2)
    for x, z in [(-22, -8), (-20, 8), (21, -10), (22, 6), (-9, -22), (8, -22), (-26, -1), (0, -25)]:
        tree(m, x, z, rng, kind="korpine", h=rng.uniform(7, 9.5))
    shrubs(m, rng, 14, 17, 29, avoid=lambda x, z: abs(x) < 4 and z > 0)
    ribbon(m, smooth_path([(0, 14), (1, 22), (4, 33)], n=8), 2.4, 0.04, C["path"])


# ── 영종진 (바닷가 돌성 + 무지개 문 위의 태평루) ──────────────────────────
def yeongjongjin(m, rng):
    def hill(x, z): return 0.0
    lawn(m, 36, seed=4)
    Hw = 4.4
    fort_wall(m, [(-27, 6), (-15, -1), (-3.0, -3.0)], Hw=Hw, rng=rng)
    fort_wall(m, [(3.0, -3.0), (15, -1), (27, 6)], Hw=Hw, rng=rng)
    arch_gate(m, 0, -3.0, 0.0, Hw=Hw, T=4.6, w=3.2)
    for sx in (-1, 1): m.box((sx * 2.6, Hw, -3.0), (0.8, 0.9, 4.6), H["stone3"])
    place(m, lambda t: hall(t, nx=3, nz=2, kan=1.9, kz=1.6, Hc=2.6, FY=0.25, base=False, open_=True, y0=Hw, rise=1.1, top=1.0, E=1.1), 0, -3.0)  # 태평루
    for k in range(9): m.box((-9.0 + 0.6 * k, 0, -7.5 - 0.0), (0.6, 0.5 * (k + 1), 2.2), H["stone3"] if k % 2 else H["stone"])   # 성 위로 오르는 계단 (안쪽)
    paving(m, -1.3, 14, 1.3, -1.0); paving(m, -1.3, -5.0, 1.3, -14)
    for k in range(18):                                                                      # 성 바깥(남쪽) 바닷가 바위
        a = rng.uniform(0.35, np.pi - 0.35); r = rng.uniform(29, 35); x, z = r * np.cos(a), r * np.sin(a)
        blob(m, x, -0.2, z, rng.uniform(1.0, 2.4), [C["rock"], C["rock2"], C["rock3"]][k % 3], seg=6)
    for x in (-12, 12): flagpole(m, x, -6.5, h=8.5, col=C["flag"] if x < 0 else C["flag2"])
    flagpole(m, 2.2, -4.6, h=3.0, y0=Hw + 3.6, col=hexcol("#f2d25a"))
    for k, x in enumerate((-8.0, -4.5, 4.5, 8.0)): cannon(m, x, 6.0 + abs(x) * 0.1, -np.pi / 2, y0=0.0)     # 성문 앞 옛 대포 (전시)
    pavers(m, -5.0, -1.0, 5.0, 3.0, rng, step=1.2)
    def museum(t):                                                                           # 영종역사관 (낮은 현대 건물)
        t.box((0, 0, 0), (12.0, 4.2, 7.0), hexcol("#e9e4da"), top=hexcol("#b8b2a6"))
        t.box((0, 0.6, 3.52), (8.0, 2.6, 0.06), hexcol("#7fa3b8"))
        t.box((0, 4.2, 0), (12.6, 0.3, 7.6), hexcol("#6b6f73"))
        t.box((0, 3.3, 3.6), (4.0, 0.6, 0.1), hexcol("#4b3a2a"))
    place(m, museum, 15.0, -20.0, 0.25)
    for sx in (-1, 1): bench(m, sx * 7.0, -12.0, np.pi)
    flowers(m, -6, 12, rng, n=10, spread=2.0); flowers(m, 7, 12, rng, n=10, spread=2.0)
    for x, z, k in [(-22, -16, "korpine"), (20, -18, "korpine"), (-6, -26, "round"), (8, -27, "korpine"), (-28, -4, "pine"), (28, -6, "round")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8.5))
    shrubs(m, rng, 14, 12, 28, avoid=lambda x, z: z > 0 or abs(x) < 4)
    sign(m, 5.0, 9.0)


# ── 용궁사 (언덕 위 법당 + 천 년 느티나무 두 그루) ────────────────────────
def yonggungsa(m, rng):
    def hill(x, z):
        t = np.clip((1.5 - z) / 4.0, 0, 1); base = 2.0 * t * t * (3 - 2 * t)             # 앞(남)은 평지, z<-2.5 는 2 m 높은 터
        return base + max(0.0, (-16 - z) * 0.35)                                            # 절 뒤는 산비탈
    lawn(m, 36, seed=5, hfun=hill, yard=(-13, -15, 13, -2))
    m.box((0, -0.2, -0.6), (26, 2.2, 1.0), H["stone2"], top=H["stone"])                    # 터를 받친 돌 축대
    for k in range(6): m.box((0, 0.36 * k, 0.4 + 0.45 * (5 - k)), (3.2, 0.36, 0.45), H["stone3"] if k % 2 else H["stone"])
    place(m, lambda t: hall(t, nx=3, nz=2, kan=2.6, Hc=3.1, FY=0.8, doors="front", y0=2.0, rise=1.5, top=1.4), 0, -9)     # 관음전
    place(m, lambda t: hall(t, nx=3, nz=2, kan=2.3, Hc=2.6, FY=0.5, dan=False, roof="matbae", y0=2.0), -10.5, -8.5, np.pi / 2)   # 요사채
    place(m, lambda t: hall(t, nx=1, nz=1, kan=2.6, Hc=2.6, FY=0.6, y0=2.0, rise=1.1, top=1.0, E=1.0), 9.5, -6.5)           # 작은 전각
    for sx in (-1, 1): lantern(m, sx * 2.8, -4.2, y0=2.0)
    lotus_lanterns(m, (-11.5, 0, 10.0), (11.5, 0, 10.0), 6.2, n=12)                          # 느티나무 사이 연등 줄
    lotus_lanterns(m, (-6.0, 2.0, -4.0), (6.0, 2.0, -4.0), 3.6, n=7)
    jangdok(m, -11.0, -14.5, rng, y0=2.0)
    for x0, x1 in ((-13, -3.0), (3.0, 13)): tile_wall(m, (x0, -15.5), (x1, -15.5), 1.6)         # 뒷담 (가운데는 비움)
    for sx in (-1, 1):
        for k in range(10):                                                                  # 느티나무 둘레 낮은 울타리
            a0, a1 = 2 * np.pi * k / 10, 2 * np.pi * (k + 1) / 10
            m.beam((sx * 11.5 + 3.4 * np.cos(a0), 0.6, 10 + 3.4 * np.sin(a0)), (sx * 11.5 + 3.4 * np.cos(a1), 0.6, 10 + 3.4 * np.sin(a1)), 0.08, 0.08, H["wood2"])
            m.box((sx * 11.5 + 3.4 * np.cos(a0), 0, 10 + 3.4 * np.sin(a0)), (0.1, 0.7, 0.1), H["wood2"])
    for sx in (-1, 1): bench(m, sx * 5.0, 18.0, 0.0)
    for sx in (-1, 1): big_tree(m, sx * 11.5, 10.0, rng, r=5.6, h=14.0)                     # 느티나무 두 그루 (길 양옆)
    for sx in (-1, 1): m.cyl((sx * 11.5, 10.0), 2.4, 2.4, 0, 0.45, H["stone2"], seg=12, top=hexcol("#8a7a5c"))
    paving(m, -1.4, 34, 1.4, 3.3)
    for _ in range(28):                                                                      # 뒷산 숲
        x = rng.uniform(-32, 32); z = rng.uniform(-34, -17)
        if x * x + z * z > 35 ** 2: continue
        tree(m, x, z, rng, kind=["korpine", "dark", "round"][rng.integers(0, 3)], h=rng.uniform(6.5, 9), y0=hill(x, z) - 0.2)
    shrubs(m, rng, 18, 12, 30, avoid=lambda x, z: abs(x) < 4 or z < 0, hfun=hill)


# ── 물치도(작약도) (숲이 우거진 무인도, 동서 약 500 m) ───────────────────────
def mulchido(m, rng):
    A, B = 235.0, 118.0
    def rr(th): return 1.0 / np.sqrt((np.cos(th) / A) ** 2 + (np.sin(th) / B) ** 2) * (1 + 0.06 * np.sin(3 * th + 0.7) + 0.04 * np.sin(7 * th))
    def nd(x, z): return np.sqrt((x / A) ** 2 + (z / B) ** 2)
    def hill(x, z):
        d = nd(x, z)
        h = 30 * max(0, 1 - d * d) ** 0.7 * (1 + 0.2 * np.sin(x * 0.02 + 1) * np.cos(z * 0.03))
        return h - 2.0 * max(0, d - 0.85) / 0.15
    def gcol(x, z, t):
        if t > 0.9: return mix(C["rock2"], C["rock"], 0.5 + 0.5 * np.sin(x * 0.2 + z * 0.3))
        return mix(hexcol("#3f7d3e"), hexcol("#5b9a4a"), 0.5 + 0.5 * np.sin(x * 0.05 + z * 0.08))
    ground(m, rr, C["grass"], C["rock"], rings=9, seg=72, hfun=hill, colfun=gcol, drop=0.0)
    for k in range(70):                                                                     # 갯바위
        th = rng.uniform(0, 2 * np.pi); r = rr(th) * rng.uniform(0.94, 1.03); x, z = r * np.cos(th), r * np.sin(th)
        blob(m, x, rng.uniform(-1.5, 0.5), z, rng.uniform(3, 7), [C["rock"], C["rock2"], C["rock3"]][k % 3], seg=5)
    cols = [hexcol(c) for c in ("#2f6a3a", "#3f7e45", "#4f8f4a", "#5e9c4c", "#356f3e")]
    for _ in range(150):                                                                    # 숲 (큰 덩어리 나무)
        d = np.sqrt(rng.uniform(0, 0.78)); th = rng.uniform(0, 2 * np.pi); x, z = d * A * np.cos(th), d * B * np.sin(th)
        if (x - 200) ** 2 + z * z < 40 ** 2: continue                                     # 등대 자리는 비움
        r = rng.uniform(7, 12); blob(m, x, hill(x, z) + r * 0.55, z, r, cols[rng.integers(0, 5)], seg=5)
    for _ in range(40):                                                                    # 소나무 (뾰족한 숲)
        d = np.sqrt(rng.uniform(0.05, 0.7)); th = rng.uniform(0, 2 * np.pi); x, z = d * A * np.cos(th), d * B * np.sin(th); y = hill(x, z)
        if (x - 200) ** 2 + z * z < 40 ** 2: continue
        m.beam((x, y, z), (x, y + 6, z), 1.2, 1.2, hexcol("#7a5638"))
        for k, (yy, rad) in enumerate(((4, 6.5), (8, 5.0), (12, 3.2))): m.cyl((x, z), rad, 0.3, y + yy, y + yy + 6, hexcol(["#2f6a3a", "#3d7a45", "#2f6a3a"][k]), seg=6)
    for k in range(36):                                                                    # 남쪽 바위 절벽
        th = rng.uniform(0.3, 2.8); r = rr(th) * 0.93; x, z = r * np.cos(th), r * np.sin(th)
        m.box((x, -1.0, z), (rng.uniform(8, 14), hill(x, z) + rng.uniform(3, 7), rng.uniform(5, 8)), [C["rock"], C["rock2"], C["rock3"]][k % 3], yaw=-th + np.pi / 2)
    for k in range(60):                                                                    # 바위에 부서지는 물보라
        th = rng.uniform(0, 2 * np.pi); r = rr(th) * rng.uniform(1.0, 1.06); x, z = r * np.cos(th), r * np.sin(th)
        m.cyl((x, z), rng.uniform(2, 5), rng.uniform(1, 3), -0.3, 0.2, C["foam"], seg=6)
    for k in range(14):                                                                    # 북쪽 작은 모래밭
        th = -np.pi / 2 + rng.uniform(-0.5, 0.5); r = rr(th) * rng.uniform(0.95, 1.0); x, z = r * np.cos(th), r * np.sin(th)
        m.cyl((x, z), rng.uniform(8, 14), rng.uniform(6, 10), -0.4, 0.6, C["sand"], seg=8)
    LX, LZ = 205.0, 0.0; y = max(hill(LX, LZ), 1.0)                                       # 동쪽 끝 바위 위 작은 흰 등대
    m.cyl((LX, LZ), 6.0, 5.0, -0.5, y, C["rock2"], seg=10, top=C["rock"])
    S = 1.5                                                                                 # 멀리서도 보이게 조금 크게
    m.cyl((LX, LZ), 2.4 * S, 1.8 * S, y - 1, y + 9 * S, C["white"], seg=12)
    m.cyl((LX, LZ), 2.3 * S, 2.3 * S, y + 9 * S, y + 10.5 * S, hexcol("#c8322d"), seg=12)
    m.cyl((LX, LZ), 1.4 * S, 1.4 * S, y + 10.5 * S, y + 12.5 * S, hexcol("#dfe9ee"), seg=12)
    m.cyl((LX, LZ), 1.8 * S, 0.2, y + 12.5 * S, y + 14.0 * S, hexcol("#c8322d"), seg=12)
    m.cyl((LX, LZ), 3.0 * S, 3.0 * S, y + 9.0 * S, y + 9.3 * S, hexcol("#555a5e"), seg=12)   # 등대 난간
    for k in range(3): m.box((LX - 0.9 + k * 0.9, y + (1 + k * 2.6) * S, LZ + 2.0 * S), (0.7, 1.0, 0.2), hexcol("#7fa3b8"))


# ── 연무당 옛터 (작은 비석만 남은 자리) ───────────────────────────────────
def yeonmudang(m, rng):
    lawn(m, 17, wob=(1.2, 0.8), seed=6)
    m.box((0, 0, 0), (9.0, 0.12, 8.0), C["pave2"], top=C["pave"])                           # 박석 마당
    for x0 in np.arange(-4.0, 4.1, 1.0): m.box((x0, 0.12, 0), (0.03, 0.01, 8.0), C["pave2"])
    m.box((0, 0.12, -0.5), (2.2, 0.4, 2.2), H["stone2"], top=H["stone"])                    # 두 단 받침
    m.box((0, 0.52, -0.5), (1.5, 0.45, 1.5), H["stone"], top=H["stone3"])
    m.box((0, 0.97, -0.5), (0.62, 2.6, 0.62), H["stone3"])                                   # 네모 기둥 비석
    m.box((0, 3.57, -0.5), (0.74, 0.18, 0.74), H["stone2"]); m.cyl((0, -0.5), 0.42, 0.05, 3.75, 4.05, H["stone2"], seg=4)
    for k in range(5): m.box((0, 2.9 - k * 0.38, -0.17), (0.3, 0.2, 0.02), hexcol("#6f685c"))   # 새긴 글줄 느낌
    for x, z in [(-3.6, 3.2), (-1.2, 3.2), (1.2, 3.2), (3.6, 3.2), (-3.6, -3.6), (3.6, -3.6)]:   # 낮은 돌 말뚝과 줄
        m.box((x, 0.1, z), (0.25, 0.75, 0.25), H["stone"])
    for (a, b) in [((-3.6, 3.2), (-1.2, 3.2)), ((1.2, 3.2), (3.6, 3.2)), ((-3.6, -3.6), (3.6, -3.6)), ((-3.6, -3.6), (-3.6, 3.2)), ((3.6, -3.6), (3.6, 3.2))]:
        m.beam((a[0], 0.7, a[1]), (b[0], 0.7, b[1]), 0.05, 0.05, hexcol("#5a5a5a"))
    sign(m, 2.6, 5.4, 0.3)
    for sx in (-1, 1): flowers(m, sx * 2.6, -0.5, rng, n=7, spread=0.6, y0=0.12)
    for x in np.arange(-4.4, 4.5, 1.1):                                                      # 뒤쪽 낮은 생울타리
        blob(m, x, 0.45, -5.0, 0.6, hexcol(SHRUB[int(x * 7) % 3]), seg=6)
    for sx in (-1, 1): bench(m, sx * 6.2, 1.5, -sx * np.pi / 2)
    m.box((0, 0.12, 1.3), (1.2, 0.35, 0.5), H["stone3"])                                     # 앞 표지돌
    m.box((0, 0.3, 1.56), (0.9, 0.12, 0.02), hexcol("#6f685c"))
    for x, z, k in [(-8, -6, "round"), (8, -7, "korpine"), (-10, 5, "round"), (10, 6, "round"), (0, -11, "dark")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 7.5))
    shrubs(m, rng, 10, 6.5, 14, avoid=lambda x, z: abs(x) < 5 and abs(z) < 5)
    ribbon(m, [(0, 4.0), (0, 17.5)], 2.0, 0.03, C["path"])


# ── 덕진진 (공조루가 선 무지개 문 + 바닷가 남장포대 + 경고비) — 앞이 동쪽(+x) ─────
def deokjinjin(m, rng):
    def hill(x, z): return max(0.0, (-8 - x) * 0.12)                                      # 서쪽으로 조금씩 높아짐
    def gcol(x, z, t):
        c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.35))
        if x > 24: c = mix(C["sand"], C["rock2"], 0.4)
        return mix(c, C["edge"], max(0, t - 0.82) / 0.18)
    ground(m, lambda th: 38 + 2.5 * np.sin(3 * th) + 1.5 * np.sin(5 * th + 1), C["grass"], C["edge"], rings=8, seg=56, hfun=hill, colfun=gcol, drop=0.5)
    Hw = 4.6; yaw = np.pi / 2                                                                # 성벽은 남북으로, 문은 동쪽을 봄
    fort_wall(m, [(-3, -30), (-0.5, -16), (0, -2.9)], Hw=Hw, rng=rng)
    fort_wall(m, [(0, 2.9), (-0.5, 14), (-4, 26)], Hw=Hw, rng=rng)
    arch_gate(m, 0, 0, yaw, Hw=Hw, T=4.8, w=3.4)
    for sz in (-1, 1): m.box((0, Hw, sz * 2.8), (4.8, 0.9, 0.8), H["stone3"])
    place(m, lambda t: hall(t, nx=3, nz=2, kan=2.1, kz=1.7, Hc=2.6, FY=0.25, base=False, open_=True, y0=Hw, rise=1.2, top=1.1, E=1.2), 0, 0, yaw)  # 공조루
    ribbon(m, smooth_path([(2.5, 0), (10, 2), (16, 8), (22, 14)], n=10), 3.0, 0.04, C["path"])
    ribbon(m, [(-2.5, 0), (-30, 0)], 3.0, 0.04, C["path"], hfun=hill)
    # 남장포대: 바다(동쪽)를 향해 둥글게 굽은 낮은 포대, 대포 세 문
    cx, cz, R = 18.0, 18.0, 10.0
    arc = [(cx + R * np.cos(a), cz + R * np.sin(a)) for a in np.linspace(-1.3, 1.6, 9)]
    m.prism([(cx - 1.5 + (R - 2.6) * np.cos(a), cz + (R - 2.6) * np.sin(a)) for a in np.linspace(-1.3, 1.6, 9)] + [(cx - 3, cz)], 0, 0.6, H["stone2"], top=C["yard"])
    fort_wall(m, arc, Hw=1.4, T=1.8, rng=rng)
    for a in (-0.6, 0.15, 0.9):
        cannon(m, cx + (R - 3.0) * np.cos(a), cz + (R - 3.0) * np.sin(a), -a, y0=0.6)
    stele(m, 9.5, 10.0, h=1.9, w=0.9, yaw=np.pi / 2)                                       # 경고비
    for k in range(4):                                                                       # 경고비 둘레 돌 말뚝과 줄
        a0, a1 = np.pi / 2 * k + np.pi / 4, np.pi / 2 * (k + 1) + np.pi / 4
        p0 = (9.5 + 1.8 * np.cos(a0), 10 + 1.8 * np.sin(a0)); p1 = (9.5 + 1.8 * np.cos(a1), 10 + 1.8 * np.sin(a1))
        m.box((p0[0], 0, p0[1]), (0.22, 0.7, 0.22), H["stone"]); m.beam((p0[0], 0.6, p0[1]), (p1[0], 0.6, p1[1]), 0.05, 0.05, hexcol("#5a5a5a"))
    for k in range(9): m.box((-3.0 - 0.6 * k, 0, -8.5 - 0.0), (0.6, Hw - 0.5 * k, 2.2), H["stone3"] if k % 2 else H["stone"])   # 성 위로 오르는 계단 (안쪽)
    for sx in (-1, 1): bench(m, 12.0, sx * 5.0, np.pi / 2)
    for k in range(24):                                                                      # 동쪽 바닷가 바위
        th = rng.uniform(-1.2, 1.2); r = rng.uniform(30, 39); x, z = r * np.cos(th), r * np.sin(th)
        blob(m, x, -0.3, z, rng.uniform(1.0, 2.4), [C["rock"], C["rock2"], C["rock3"]][k % 3], seg=6)
    flagpole(m, -1.0, -7.0, h=4.0, y0=Hw, col=C["flag"])
    for x, z, k in [(-16, -14, "korpine"), (-20, 8, "korpine"), (-12, 22, "round"), (-26, -4, "pine"), (-10, -28, "korpine"), (8, -22, "round"),
                    (-28, 14, "korpine"), (12, -12, "round")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8.5), y0=hill(x, z) - 0.1)
    shrubs(m, rng, 12, 10, 26, avoid=lambda x, z: x > 4 and z > 4 or abs(z) < 4, hfun=hill)
    sign(m, 6.0, -5.0, np.pi / 2)


# ── 용흥궁 (단청 없는 소박한 기와집 + 비각, 돌담) ──────────────────────────
def yongheunggung(m, rng):
    lawn(m, 30, seed=8, yard=(-14, -13, 14, 12))
    walls_rect(m, -14, -13, 14, 12, 3.0, h=2.1)
    place(m, lambda t: sammun(t, w=2.2, Hc=2.6, raised=True, col=H["door"]), 0, 12)
    place(m, lambda t: hall(t, nx=5, nz=2, kan=2.3, kz=2.2, Hc=2.7, FY=0.6, dan=False, rise=1.3, top=1.2, E=1.3), -1.0, -6.0)   # 안채
    place(m, lambda t: hall(t, nx=3, nz=1, kan=2.3, kz=2.6, Hc=2.5, FY=0.45, dan=False, roof="matbae"), -9.0, 5.0, np.pi / 2)  # 행랑채
    def bigak(t):                                                                            # 비각: 비석을 덮은 작은 집
        hall(t, nx=1, nz=1, kan=2.4, Hc=2.4, FY=0.4, dan=False, open_=True, rise=1.0, top=0.9, E=1.0)
        stele(t, 0, 0, h=1.5, w=0.6, y0=0.4, roof=False)
        for sx in (-1, 1): t.box((sx * 1.2, 0.4, 0), (0.06, 1.0, 2.4), H["wood2"])         # 옆 난간
    place(m, bigak, 8.0, 5.5)
    paving(m, -1.0, 10.8, 1.0, -1.8)
    for x, z, k in [(-20, -6, "round"), (20, -4, "dark"), (-18, 18, "round"), (19, 16, "autumn"), (-6, -20, "korpine"), (8, -20, "round")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8))
    persimmon(m, 10.0, -9.0, rng)
    jangdok(m, 9.5, -2.5, rng)
    well(m, -10.5, -3.0)
    m.box((-7.0, 0, -9.8), (0.8, 2.2, 0.8), hexcol("#a8794e")); m.box((-7.0, 2.2, -9.8), (1.0, 0.25, 1.0), H["roof2"])   # 굴뚝
    pavers(m, -5.0, -1.0, 5.0, 3.0, rng, step=1.0)
    flowers(m, 4.5, 8.5, rng, n=8, spread=1.0)
    shrubs(m, rng, 10, 16, 27)
    ribbon(m, smooth_path([(0, 13.5), (0, 20), (-6, 30)], n=8), 2.6, 0.04, C["path"])


# ── 굴포천 (다시 열린 도심 물길: 돌 둑, 징검다리, 작은 보, 버드나무, 산책로) ────
def gulpocheon(m, rng):
    A, B = 16.0, 50.0
    def xc(z): return 2.2 * np.sin(z / 13.0)
    def hill(x, z):
        d = abs(x - xc(z))
        return -1.3 if d < 3.6 else (-1.3 + 1.3 * (d - 3.6) / 2.4 if d < 6.0 else 0.0)
    def gcol(x, z, t):
        d = abs(x - xc(z))
        if d < 3.6: c = mix(hexcol("#a39a85"), hexcol("#8d8572"), 0.5 + 0.5 * np.sin(z))
        elif d < 6.0: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(z * 0.9))
        elif 9.2 < abs(x) < 11.8: c = mix(C["pave"], C["pave2"], 0.5 + 0.5 * np.sin(z * 2.2))
        else: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.4 + z * 0.3))
        return mix(c, C["edge"], max(0, t - 0.88) / 0.12)
    ground(m, lambda th: 1.0 / np.sqrt((np.cos(th) / A) ** 2 + (np.sin(th) / B) ** 2), C["grass"], C["edge"], rings=12, seg=64, hfun=hill, colfun=gcol, drop=0.3)
    zs = np.linspace(-B + 2, B - 2, 44)
    ribbon(m, [(xc(z), z) for z in zs], 6.6, -1.0, C["water"])                 # 물
    for s in (-1, 1):                                                                       # 돌 둑
        for z in np.arange(-B + 3, B - 3, 1.4):
            blob(m, xc(z) + s * (3.7 + rng.uniform(-0.2, 0.3)), -0.9, z, rng.uniform(0.6, 0.95), [C["rock2"], hexcol("#b5ad9c"), C["rock"]][rng.integers(0, 3)], seg=5)
    for k in range(6):                                                                      # 징검다리
        z = -14 + rng.uniform(-0.2, 0.2); x = xc(-14) - 2.75 + k * 1.1
        m.box((x, -1.2, z), (0.8, 0.5, 0.8), H["stone3"], top=hexcol("#d9d3c4"))
    zw = 10.0                                                                               # 작은 보 (물이 넘쳐흐름)
    m.box((xc(zw), -1.3, zw), (7.4, 0.75, 1.0), H["stone2"], top=H["stone3"])
    m.box((xc(zw), -1.2, zw + 0.9), (7.0, 0.5, 0.8), C["foam"])
    for k in range(8): blob(m, xc(zw) - 3 + k * 0.85, -0.95, zw + 1.6, 0.35, C["foam"], seg=5)
    zb = -32.0; bx = xc(zb)                                                                 # 아치 보행교
    for k in range(10):
        a0, a1 = np.pi * k / 10, np.pi * (k + 1) / 10
        x0, x1 = bx - 7 * np.cos(a0), bx - 7 * np.cos(a1); y0, y1 = 1.4 * np.sin(a0), 1.4 * np.sin(a1)
        m.quad(V(x0, y0 + 0.05, zb - 1.3), V(x1, y1 + 0.05, zb - 1.3), V(x1, y1 + 0.05, zb + 1.3), V(x0, y0 + 0.05, zb + 1.3), hexcol("#e6e2d8"))
        for s in (-1.3, 1.3): m.beam((x0, y0 + 1.0, zb + s), (x1, y1 + 1.0, zb + s), 0.08, 0.1, hexcol("#6b6f73"))
        for s in (-1.3, 1.3): m.box((x0, y0, zb + s), (0.06, 1.0, 0.06), hexcol("#6b6f73"))
    m.box((bx, -1.3, zb), (7.4, 0.12, 2.6), hexcol("#d7d2c6"))
    for s in (-1, 1):                                                                       # 버드나무와 들꽃
        for z in np.arange(-40, 42, 16.0):
            willow(m, s * 7.6 + rng.uniform(-0.4, 0.4), z + rng.uniform(-2, 2) + (8 if s > 0 else 0), rng, h=rng.uniform(6.5, 8))
        for _ in range(14):
            z = rng.uniform(-40, 40); x = xc(z) + s * rng.uniform(4.3, 5.6)
            blob(m, x, hill(x, z) + 0.2, z, rng.uniform(0.35, 0.6), hexcol(["#e98bb1", "#f2d25a", "#b48be0", "#6aa84f", "#6aa84f"][rng.integers(0, 5)]), seg=5)
    for s in (-1, 1):                                                                       # 산책로 가로등
        for z in np.arange(-36, 40, 18.0):
            x = s * 12.4; m.cyl((x, z), 0.08, 0.08, 0, 3.6, hexcol("#3d4448"), seg=6); m.box((x, 3.6, z), (0.5, 0.2, 0.5), hexcol("#f4ecd0"))
    sign(m, -12.8, 4.0, np.pi / 2)
    for k in range(16):                                                                     # 물가 갈대
        z = -44 + k * 5.6 + rng.uniform(-1, 1); s = 1 if k % 2 else -1; x = xc(z) + s * 4.6
        reeds(m, x, z, rng, n=7, y0=hill(x, z))
    for z in (-22, 2, 26):                                                                  # 산책로 의자
        for s in (-1, 1): bench(m, s * 12.5, z + s * 3, -s * np.pi / 2)
    zd = 22.0; dx = xc(zd) + 5.0                                                            # 물가 나무 데크
    m.box((dx, -0.2, zd), (3.0, 0.25, 5.0), hexcol("#a8794e"), top=hexcol("#b98a5c"))
    for k in range(6): m.box((dx + 1.45, 0.05, zd - 2.4 + k * 0.96), (0.08, 0.8, 0.08), H["wood2"])
    m.box((dx + 1.45, 0.8, zd), (0.1, 0.08, 5.0), H["wood2"])
    for k in range(10):                                                                     # 물고기
        z = rng.uniform(-40, 40); x = xc(z) + rng.uniform(-2, 2)
        m.box((x, -0.98, z), (0.18, 0.06, 0.5), hexcol(["#f08a3a", "#e9e4d8", "#4a4f55"][k % 3]), yaw=rng.uniform(0, np.pi))


# ── 부평향교 (외삼문 → 명륜당 → 높은 단 위 대성전과 동무·서무, 은행나무) ─────
def bupyeong_hyanggyo(m, rng):
    lawn(m, 34, seed=10, yard=(-14, -21, 14, 12))
    walls_rect(m, -14, -21, 14, 12, 8.8)
    place(m, lambda t: sammun(t, w=2.6, Hc=2.8), 0, 12)
    paving(m, -1.1, 10.6, 1.1, 5.6)
    place(m, lambda t: hall(t, nx=5, nz=2, kan=2.4, Hc=2.8, FY=0.7, dan=False, rise=1.3, top=1.2), 0, 2.0)                    # 명륜당
    for sx in (-1, 1):                                                                       # 동재·서재
        place(m, lambda t: hall(t, nx=3, nz=1, kan=2.2, kz=2.4, Hc=2.4, FY=0.5, dan=False, roof="matbae"), sx * 11.2, 6.2, -sx * np.pi / 2)
    pavers(m, -7.5, 5.8, 7.5, 10.6, rng)
    stele(m, -5.5, 17.0, h=1.3, w=0.55, roof=False)                                          # 하마비
    m.box((0, 0, -14.3), (27.0, 1.4, 13.0), H["stone2"], top=C["yard"])                       # 뒤쪽 높은 단
    for k in range(4): m.box((0, 0.35 * k, -7.4 + 0.45 * (3 - k)), (3.0, 0.35, 0.45), H["stone3"] if k % 2 else H["stone"])
    place(m, lambda t: hall(t, nx=3, nz=2, kan=2.8, Hc=3.2, FY=0.8, doors="red", y0=1.4, rise=1.5, top=1.3), 0, -15.5)    # 대성전
    for sx in (-1, 1):                                                                       # 동무·서무
        place(m, lambda t: hall(t, nx=3, nz=1, kan=2.3, kz=2.4, Hc=2.4, FY=0.4, roof="matbae", y0=1.4, doors="red"), sx * 9.6, -13.5, -sx * np.pi / 2)
    gold = (H["gold"], H["gold2"], H["gold3"])
    for x, z, r, h in [(-9.5, 7.0, 3.6, 12), (9.5, 7.5, 3.4, 11.5), (-20, 18, 3.0, 10), (19, -6, 3.2, 11)]:
        big_tree(m, x, z, rng, r=r, h=h, cols=gold)
    for _ in range(70):                                                                      # 떨어진 은행잎
        x, z = rng.uniform(-24, 24), rng.uniform(-4, 26)
        if abs(x) < 2: continue
        m.cyl((x, z), rng.uniform(0.25, 0.5), 0.08, 0.02, 0.06, H["gold3"], seg=5)
    for x, z, k in [(-22, -10, "korpine"), (22, -16, "korpine"), (-8, -27, "dark"), (8, -27, "round"), (24, 10, "round")]:
        tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8))
    shrubs(m, rng, 10, 18, 30, avoid=lambda x, z: abs(x) < 4)
    ribbon(m, smooth_path([(0, 13.5), (0, 22), (3, 35)], n=8), 2.8, 0.04, C["path"])


MODELS = {"incheon-dohobu": incheon_dohobu, "incheon-hyanggyo": incheon_hyanggyo, "woninjae": woninjae, "yeongjongjin": yeongjongjin,
          "yonggungsa": yonggungsa, "mulchido": mulchido, "yeonmudang": yeonmudang, "deokjinjin": deokjinjin,
          "yongheunggung": yongheunggung, "gulpocheon": gulpocheon, "bupyeong-hyanggyo": bupyeong_hyanggyo}

for _k in ("incheon-dohobu", "incheon-hyanggyo", "woninjae", "yeongjongjin", "yonggungsa", "mulchido", "deokjinjin", "gulpocheon", "bupyeong-hyanggyo"): MODELS.pop(_k)   # 2026-12-23 에 make_sites*.py 로 새로 지었어요: 여기서 다시 돌려 옛 모형으로 덮어쓰지 않게 빼요

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for k, (lid, fn) in enumerate(MODELS.items()):
        if len(sys.argv) > 1 and lid not in sys.argv[1:]: continue
        m = Mesh(); fn(m, np.random.default_rng(100 + k))
        os.makedirs(os.path.join(root, lid), exist_ok=True)
        save_small(m, os.path.join(root, lid, f"{lid}.glb"), lid)
