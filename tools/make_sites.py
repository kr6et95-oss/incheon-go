"""실제 터의 배치대로 다시 지은 랜드마크 (2026-12-23, AI 생성 아님).

건물 자리·크기는 OpenStreetMap 윤곽(ODbL), 마당·담장·길·숲은 항공사진을 눈으로 보고 잰 어림값이에요. 건물 높이와 세부 모양은 어림으로 만들었어요.
사용: FOLIAGE=2 python tools/make_sites.py [id ...]   → assets/<id>/<id>.glb
"""
import os, sys, numpy as np
os.environ.setdefault("FOLIAGE", "2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitekit import *
from glbkit import save_small, ribbon, smooth_path, _soft
from hanok import sammun, hongsalmun, stele, lantern, jangdok, bench, flowers, lotus_lanterns, reeds, cannon, fort_wall, arch_gate, big_tree

GINK, ZEL = "ginkgo", "zelkova"


# ── 인천도호부 관아(재현): 서쪽 객사 · 동쪽 동헌 · 남쪽 아문, 북쪽은 승학산 숲 ─────────────────
def incheon_dohobu(M, rng):
    m = Mesh(); BACK = -19.0
    def hf(x, z): return float(np.clip((BACK - z) * 0.42, 0, 15)) + (float(np.clip((x - 66) * 0.25, 0, 5)) if z < 30 else 0) * float(np.clip((30 - z) / 25, 0, 1))
    def cf(x, z):
        if 57.5 < z and -19 < x < 73: return C["yard"]
        return mix(C["grass2"], hexcol("#4f7434"), 0.6) if z < BACK - 1 else None
    land(m, 58, 64, hf, cf, cx=25, cz=17, n=6, wob=1.2, seed=1, reach=0.16)
    Y0, Y1, Y2 = 0.9, 1.3, 2.9                                                                     # 앞마당 · 안마당 · 윗마당
    plat(m, -19, 35.5, 72, 53.5, 0, Y0); rect(m, -19, 35.5, 72, 53.5, Y0 + 0.01, C["yard"], C["yard2"])
    plat(m, -13.6, 11.5, 25.6, 34.3, 0, Y1); plat(m, 25.6, 18.5, 64, 36.0, 0, Y1)
    plat(m, -13.6, -18, 25.6, 5.0, 0, Y2); plat(m, 25.6, -7, 64, 12.0, 0, Y2)
    # 초록 단(잔디 계단 두 층)과 가운데 돌계단
    for x0, x1, z0, z1, cx in ((-13.6, 25.6, 5.0, 11.8, 7.8), (25.6, 64, 12.0, 18.8, 45.4)):
        zz = (z0 + z1) / 2; ym = (Y1 + Y2) / 2
        plat(m, x0, z0, x1, zz, 0, ym + 0.4, top=C["grass"], courses=False); plat(m, x0, zz, x1, z1, 0, ym - 0.35, top=C["grass"], courses=False); steps(m, cx, z0, 4.4, Y1, Y2, 6.6, "s")
    for x0, z0, x1, z1, y in ((-13.6, -18, 25.6, 5, Y2), (25.6, -7, 64, 12, Y2), (-13.6, 11.8, 25.6, 34.3, Y1), (25.6, 18.8, 64, 36, Y1)): rect(m, x0 + 0.1, z0 + 0.1, x1 - 0.1, z1 - 0.1, y + 0.012, C["yard"], C["yard2"])
    for cx, za, zb, y in ((7.8, -3.4, 5, Y2), (7.8, 11.8, 29.4, Y1), (45.4, 9.4, 12, Y2), (45.4, 18.8, 30, Y1)):                      # 박석 길(가운데 검은 돌, 양옆 밝은 돌)
        rect(m, cx - 2.1, za, cx + 2.1, zb, y + 0.03, C["pave"], C["pave2"], 1.4)
    roofed(m, -6.2, -11.4, 3.6, -4.2, Y2, "s", "matbae", doors="front"); roofed(m, 13.6, -11.2, 23.1, -4.0, Y2, "s", "matbae", doors="front")   # 객사: 가운데 정청이 높고 양옆 익헌
    roofed(m, 2.6, -12.2, 14.6, -3.2, Y2, "s", "matbae", Hc=4.1, FY=0.8, doors="red", plaque=True)
    roofed(m, 34.4, -0.3, 53.8, 9.0, Y2, "s", "paljak", Hc=3.3, doors="front")                                                      # 동헌
    roofed(m, 1.4, 29.6, 13.2, 35.6, Y1 - 0.2, "s", "matbae", Hc=3.4, doors="red", plaque=True, FY=0.4)                                 # 삼문(객사 정문)
    roofed(m, 30.1, 30.4, 39.6, 35.3, Y1 - 0.2, "s", "matbae", FY=0.4); roofed(m, 48.0, 30.4, 57.3, 35.3, Y1 - 0.2, "s", "matbae", FY=0.4); roofed(m, 38.6, 29.6, 49.0, 35.8, Y1 - 0.2, "s", "matbae", Hc=3.9, doors="red", plaque=True, FY=0.4)   # 중문
    roofed(m, -14.6, 12.6, -9.4, 23.6, Y1, "e", "matbae"); roofed(m, -10.6, 12.5, -4.4, 17.4, Y1, "s", "matbae")                      # 공수(ㄱ자)
    roofed(m, 61.2, 23.4, 66.4, 29.4, Y1, "w", "matbae", doors="red", FY=0.3)
    # 아문: 이층 누각과 ㄷ자 곁채
    plat(m, 23, 38, 62, 53, 0, Y0 + 0.5); rect(m, 23.2, 38.2, 61.8, 52.8, Y0 + 0.515, C["yard"], C["yard2"]); ya = Y0 + 0.5
    roofed(m, 27.1, 40.6, 32.6, 50.4, ya, "e", "matbae"); roofed(m, 53.0, 40.6, 58.5, 50.4, ya, "w", "matbae"); roofed(m, 31.8, 43.4, 37.6, 48.2, ya, "s", "matbae"); roofed(m, 48.2, 43.4, 54.0, 48.2, ya, "s", "matbae")
    for x in np.linspace(38.4, 47.4, 4):
        for z in (43.2, 48.6): m.cyl((x, z), 0.26, 0.24, ya, ya + 3.4, H["pillar"], seg=8); m.box((x, ya, z), (0.8, 0.3, 0.8), C["stone"])
    m.box((42.9, ya + 3.3, 45.9), (10.4, 0.3, 6.8), H["wood2"]); m.box((42.9, ya, 45.9), (2.6, 3.2, 0.15), H["reddoor"])
    place(m, lambda t: hall(t, nx=3, nz=2, kan=3.0, kz=2.7, Hc=2.7, FY=0.15, roof="paljak", E=1.7, open_=True, base=False, plaque=True), 42.9, 45.9, 0, ya + 3.5)
    steps(m, 42.9, 53, 5.0, 0, ya, 2.6, "s"); steps(m, 7.8, 53.5, 5.0, 0, Y0, 2.0, "s")
    # 담장
    cwall(m, [(1.0, 33.9), (-13.6, 33.9), (-13.6, -18), (28.6, -18), (28.6, -7.2), (64, -7.2), (64, 23)], y=Y1); cwall(m, [(64, 29.6), (64, 35), (57.6, 35)], y=Y1); cwall(m, [(13.4, 33.9), (25.6, 33.9), (30, 34.6)], y=Y1); cwall(m, [(25.6, 33.9), (25.6, 23.5)], y=Y1); cwall(m, [(25.6, 20.5), (25.6, -18)], y=Y1)
    # 앞마당 서쪽: 돌마당과 작은 집, 하마비·선정비
    rect(m, -17, 57, 8, 68, 0.06, C["pave"], C["pave2"]); roofed(m, 10.6, 41.0, 19.4, 49.5, Y0, "s", "matbae", dan=False)
    for k in range(6): stele(m, -16 + k * 1.7, 50.2, h=float(rng.uniform(1.3, 1.8)), y0=Y0)
    for x in (37.4, 48.4): m.cyl((x, 55.4), 0.07, 0.05, 0, 8.5, H["wood2"], seg=6); m.quad(V(x, 8.3, 55.4), V(x + 2.4, 8.0, 55.6), V(x + 2.4, 6.3, 55.6), V(x, 6.6, 55.4), hexcol("#c8322d" if x < 40 else "#2a4f9a"))
    # 나무: 담 안 뒤뜰, 큰길가 가로수, 북쪽 숲
    row(m, (-9, -15.6), (22, -15.6), 6, "zelkova", 5.6, rng, Y2); row(m, (31, -4.6), (60, -4.6), 6, "redmaple", 4.6, rng, Y2); tree_mark(m, 18, Y0, 38.6, 5.2, "oldpine")
    row(m, (-15, 72), (72, 73), 13, "zelkova", 8.6, rng); row(m, (12, 65), (70, 66), 9, "plane", 7.4, rng)
    wood(m, rng, lambda x, z: z < -20.5 and (x - 25) ** 2 / 58 ** 2 + (z - 17) ** 2 / 70 ** 2 < 1.15, (-33, -52, 83, -20), 74, hfun=hf); wood(m, rng, lambda x, z: x > 67, (67, -20, 80, 52), 13, hfun=hf); wood(m, rng, lambda x, z: x < -21, (-31, -18, -21, 44), 16, hfun=hf)
    place(M, lambda t: (t.p.extend(m.p), t.c.extend(m.c), t.i.extend(m.i)), -26.8, -20.1)


# ── 인천향교: 숲 속 언덕의 전학후묘. 뒤 대성전, 앞 명륜당 ───────────────────────
def incheon_hyanggyo(M, rng):
    m = Mesh()
    def hf(x, z): return float(np.clip((30 - z) * 0.062, 0, 3.7)) + float(np.clip((-38 - z) * 0.5, 0, 9))
    land(m, 34, 44, hf, lambda x, z: C["yard2"] if (abs(x + 43.4) < 2.4 and z > 2) else mix(C["grass2"], hexcol("#55793a"), 0.4), cx=-46, cz=-10, n=4, wob=1.6, seed=3, reach=0.2)
    Y1, Y2 = 3.0, 4.3
    plat(m, -62, -24.5, -36, -11, 1.0, Y1); plat(m, -59, -38.5, -38.5, -24.3, 1.0, Y2); plat(m, -40.5, -31, -22, -9, 1.0, Y1 - 0.2); rect(m, -62, -24.3, -36.1, -5.6, Y1 + 0.012, C["yard"], C["yard2"]); rect(m, -58.8, -38, -38.6, -24.5, Y2 + 0.012, C["yard"], C["yard2"]); rect(m, -40, -30.6, -22.3, -9.3, Y1 - 0.18, C["yard"], C["yard2"])
    plat(m, -62, -11, -36, -5.4, 0.9, Y1)
    roofed(m, -54.2, -36.0, -42.2, -27.4, Y2, "s", "matbae", doors="red", plaque=True, Hc=3.2, FY=0.8)                                      # 대성전
    roofed(m, -62.9, -21.2, -58.4, -14.4, Y1, "e", "matbae"); roofed(m, -39.0, -21.8, -34.0, -13.4, Y1, "w", "matbae")                   # 동재 · 서재
    roofed(m, -57.5, -12.6, -43.4, -6.8, Y1, "s", "paljak", E=0.95, doors="front"); roofed(m, -41.3, -11.5, -32.0, -5.8, Y1 - 0.2, "s", "matbae")   # 명륜당 · 재실
    roofed(m, -29.2, -26.6, -23.8, -11.6, Y1 - 0.2, "w", "matbae"); roofed(m, -33.6, -29.0, -26.0, -24.4, Y1 - 0.2, "s", "matbae")          # 수복청(ㄱ자)
    steps(m, -48.2, -24.3, 3.6, Y1, Y2, 2.4, "s"); steps(m, -43.2, -5.4, 3.0, 1.6, Y1, 3.4, "s")
    roofed(m, -46.6, -1.2, -40.0, 2.8, 1.7, "s", "matbae", doors="red", FY=0.3)                                                            # 외삼문
    cwall(m, [(-46.8, 0.6), (-58, -1.4), (-64, -5), (-65, -24)], y=1.6, h=1.7); cwall(m, [(-40, 0.6), (-33, -2.4)], y=1.6, h=1.7); cwall(m, [(-60, -24.4), (-60, -39.4), (-37.8, -39.4), (-37.8, -24.4)], y=Y2 - 0.2, h=1.6)
    ribbon(m, smooth_path([(-43.4, 3), (-43.4, 14), (-44.4, 24), (-45, 33)], 20), 2.6, 0.05, C["brick"], mix(C["brick"], C["pave"], 0.4), hf)
    place(m, lambda t: hongsalmun(t, w=4.6, h=6.6), -44.8, 28.5, 0, hf(-44.8, 28.5)); stele(m, -40.6, 28.6, h=1.3, w=0.5, y0=hf(-40, 28), roof=False)
    for x, z, h, k in ((-39.6, -2.6, 12.5, GINK), (-63.6, -0.5, 11.5, GINK), (-34.6, 1.5, 10.5, ZEL), (-58.5, -22.6, 6.5, "oldpine")): tree_mark(m, x, hf(x, z), z, h, k)
    built = lambda x, z: -67 < x < -20.5 and -41 < z < 4.5 or abs(x + 44.2) < 3.4 and z > 0
    wood(m, rng, lambda x, z: not built(x, z) and ((x + 46) / 37) ** 2 + ((z + 10) / 48) ** 2 < 1.1, (-84, -58, -10, 38), 82, hfun=hf)
    place(M, lambda t: (t.p.extend(m.p), t.c.extend(m.c), t.i.extend(m.i)), 48.3, 31.6)


# ── 부평도호부청사: 부평초등학교 교정 모퉁이의 한옥 한 채, 어사대와 욕은지, 큰 은행나무 ─────────────
def bupyeong_dohobu(M, rng):
    m = Mesh(); land(m, 34, 40, None, lambda x, z: C["yard"] if (x + z * 0.45) > -9 and z > -14 else hexcol("#6f9a55"), cx=2, cz=2, n=4, seed=2, reach=0.14)
    Yw = -0.52                                                                                      # 터가 북서-남동으로 기울어 있어요
    def g(t):
        # 청사와 네모 잔디 마당
        plat(t, -9, -27, 9.5, -9.5, 0, 0.35, top=C["grass"]); cwall(t, [(-9.4, -9.5), (-9.4, -27.4), (13, -27.4)], h=1.5); cwall(t, [(-9.4, -9.5), (2, -9.5)], h=1.5)
        plat(t, 9.0, -27.0, 18.6, -8.0, 0, 1.15, top=C["stone"]); roofed(t, 9.3, -26.4, 18.3, -8.4, 1.15, "w", "paljak", Hc=3.0, FY=0.35, doors="front", plaque=True, dan=False)
        tree_mark(t, -1.5, 0.35, -19, 5.6, "oldpine"); steps(t, 9.0, -17.4, 3.2, 0.35, 1.15, 1.3, "w")
        # 어사대(돌 단)와 욕은지(네모 연못과 돌다리)
        rect(t, -6, 1.0, 12, 19, 0.05, C["stone"], C["stone2"]); 
        for a, b in (((-6, 1), (12, 1)), ((12, 1), (12, 19)), ((12, 19), (-6, 19)), ((-6, 19), (-6, 1))):
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); t.box((c[0], 0, c[1]), (abs(a[0] - b[0]) + 0.6, 0.55, abs(a[1] - b[1]) + 0.6), C["stone2"], top=C["stone"])
        rect(t, -5, 2.0, 11, 18, 0.2, C["water"]); fan(t, 3, 10, 4.0, 3.2, 0.62, C["grass"]); t.cyl((3, 10), 4.2, 4.0, 0, 0.6, C["stone2"], seg=18, cap=False); t.box((3, 0.55, 3.8), (1.5, 0.22, 6.0), C["stone"], top=C["stone"])
        for q in range(9): bush_mark(t, 3 + 2.6 * np.cos(q * 0.7), 0.6, 10 + 2.0 * np.sin(q * 0.7), 0.7, ("azalea", "shrub")[q % 2]) 
        tree_mark(t, 2.4, 0.6, 10.2, 4.4, "oldpine"); tree_mark(t, 4.6, 0.6, 9.0, 3.6, "redmaple")
        stele(t, -9.5, 2.5, h=1.5, w=0.9, roof=False); t.box((-10.5, 0, 6.5), (2.6, 0.7, 2.2), C["stone"])                                  # 어사대 돌
        fan(t, -6.5, -4.0, 2.6, 2.6, 0.06, C["pave2"]); 
        cwall(t, [(18.6, -8), (19.5, 14), (20, 24)], h=1.7); roofed(t, 13.6, 13, 18.6, 22, 0.05, "w", "matbae", dan=False)
    place(m, g, 0, 0, Yw)
    # 학교 운동장(초록 인조 잔디와 붉은 트랙), 은행나무(보호수)
    poly(m, [(-34, 34), (-34, -14), (-22, -32), (-14, -28), (-12, 40), (-22, 42)], 0.045, hexcol("#5b8f5c")); ribbon(m, [(-12.8, -26), (-13.2, 40)], 1.4, 0.06, hexcol("#a8523c")); ribbon(m, [(-24, -26), (-24.4, 38)], 0.12, 0.07, C["line"])
    for x, z, h in ((-9.8, 12.5, 15.5), (-8.0, 27, 12.0)): tree_mark(m, x, 0, z, h, GINK); m.cyl((x, z), 1.9, 1.9, 0, 0.35, C["stone2"], seg=16, top=C["soil"])
    row(m, (22, 30), (34, -2), 5, ZEL, 7.0, rng); row(m, (-2, 38), (20, 34), 4, "cherry", 6.2, rng); row(m, (-20, -36), (14, -36), 5, "plane", 7.0, rng)
    for k in range(3): bench(m, 17 - k * 5, 27 + k * 1.5, 0.2)
    M.p, M.c, M.i = m.p, m.c, m.i


# ── 부평향교: 비스듬히 앉은 향교. 외삼문 → 명륜당 마당 → 내삼문 → 대성전 ───────────────────────
def bupyeong_hyanggyo(M, rng):
    m = Mesh(); land(m, 36, 40, lambda x, z: float(np.clip((-6 - (z * 0.8 + x * 0.6)) * 0.10, 0, 3.0)), lambda x, z: None, n=4, seed=4, reach=0.16)
    def g(t):                                                                                       # 안에서는 앞이 남쪽(+z). 실제로는 남동쪽을 봐요
        Y1, Y2 = 1.0, 3.0
        plat(t, -14, -6, 14, 14.5, 0, Y1); plat(t, -13, -30, 13, -12, 0, Y2); plat(t, -13, -12.2, 13, -6, 0, 2.0, top=C["grass"]); rect(t, -13.8, -5.8, 13.8, 14.3, Y1 + 0.012, C["yard"], C["yard2"]); rect(t, -12.8, -29.8, 12.8, -12.2, Y2 + 0.012, C["yard"], C["yard2"])
        roofed(t, -7.5, 18.0, 7.5, 24.0, 0.3, "s", "matbae", doors="red", plaque=True); roofed(t, -9.2, 7.6, 9.2, 14.6, Y1, "n", "paljak", E=1.0, Hc=3.1, doors="front")          # 외삼문 · 명륜당(마당을 봐요)
        roofed(t, -14.6, -5.4, -9.4, 5.6, Y1, "e", "matbae"); roofed(t, 9.4, -5.4, 14.6, 5.6, Y1, "w", "matbae")
        roofed(t, -4.6, -13.2, 4.6, -9.0, 2.2, "s", "matbae", doors="red"); roofed(t, -6.6, -28.6, 6.6, -19.6, Y2, "s", "matbae", doors="red", plaque=True, Hc=3.3, FY=0.9)
        steps(t, 0, -6, 3.0, Y1, 2.0, 1.8, "s"); steps(t, 0, 14.6, 3.0, 0, Y1, 2.0, "s"); rect(t, -1.0, -19.6, 1.0, -13.4, Y2 + 0.03, C["pave"], C["pave2"], 1.4); rect(t, -1.2, 24, 1.2, 33, 0.07, C["pave"], C["pave2"], 1.4)
        cwall(t, [(-8, 21), (-16.4, 21), (-16.4, -31.4), (16.4, -31.4), (16.4, 21), (8, 21)], h=1.8, y=0.3); roofed(t, 17.4, -2, 23.0, 9.6, 0.2, "w", "matbae", dan=False)
        for x, z, h in ((-10.4, -9.0, 13.5), (10.0, 17.4, 13.0), (-12.6, 17.0, 12.0)): tree_mark(t, x, 1.0, z, h, GINK)
        place(t, lambda q: hongsalmun(q, w=4.8, h=6.8), 0, 31.5); stele(t, 4.8, 31.5, h=1.2, w=0.5, roof=False); lantern(t, -3.0, -17.2, y0=Y2); jangdok(t, 20.5, 13.0, rng, n=7)
    a = 0.80; place(m, g, 0, 0, a)
    ca, sa = np.cos(a), np.sin(a); inside = lambda x, z: abs(x * ca - z * sa) < 25.5 and -33.5 < (x * sa + z * ca) < 36
    wood(m, rng, lambda x, z: not inside(x, z) and (x / 38) ** 2 + (z / 42) ** 2 < 1.05, (-40, -44, 40, 44), 24, hfun=lambda x, z: float(np.clip((-6 - (z * 0.8 + x * 0.6)) * 0.10, 0, 3.0)))
    M.p, M.c, M.i = m.p, m.c, m.i


# ── 원인재: 네모 담장 안 여섯 채. 청기와 지붕들 사이 검은 기와의 원인재, 남동쪽은 승기천 둔치 ──────────
def woninjae(M, rng):
    m = Mesh(); land(m, 42, 40, None, lambda x, z: C["yard"] if abs(x * 0.66 + z * 0.75 + 2) < 24 and abs(x * 0.75 - z * 0.66 + 1) < 21 else None, n=4, seed=5, reach=0.14)
    GR = {"roof": hexcol("#4f7f72"), "roof2": hexcol("#41705f"), "ridge": hexcol("#35584d")}
    def green(fn):                                                                                  # 청기와
        old = {k: H[k] for k in GR}; H.update(GR); fn(); H.update(old)
    a = np.arctan2(-0.753, 0.658) * -1 - np.pi / 2                                                  # 터의 긴 변 방향(북동-남서)
    def g(t, B=((-23.2, -12.4, 22.0, 13.0, "e", 1, 0.4), (-18.8, 8.1, 9.5, 13.2, "e", 1, 0.0), (-3.1, -10.4, 9.7, 13.2, "s", 1, 0.0), (-4.2, 21.0, 9.9, 11.9, "n", 1, 0.0), (8.8, -5.0, 13.0, 6.8, "s", 0, 0.5), (25.3, -9.9, 13.0, 9.6, "w", 1, 0.0), (8.8, 15.0, 8.8, 5.6, "w", 1, 0.0))): pass
    # 건물은 저마다 OSM 윤곽 가운데·크기로(모두 약 41도 돌아앉음)
    yaw = np.radians(49.0)
    def put(cx, cz, w, d, face, blue=True, y=0.35, **kw):
        turn = {"se": 0.0, "ne": np.pi / 2, "nw": np.pi, "sw": -np.pi / 2}[face]
        def b(t): t.box((0, 0, 0), (w + 0.6, y, d + 0.6), C["stone2"], top=C["stone"]); roofed(t, -w / 2, -d / 2, w / 2, d / 2, y, "s", kw.pop("roof", "paljak"), **kw)
        f = lambda: place(m, b, cx, cz, yaw + turn); green(f) if blue else f()
    put(-23.2, -12.4, 21.6, 13.0, "se", y=0.7, Hc=3.6, doors="front", plaque=True); put(-18.8, 8.1, 11.9, 8.0, "ne", roof="matbae"); put(-3.0, -10.4, 13.2, 8.2, "sw", roof="matbae"); put(-4.2, 21.0, 11.9, 8.6, "nw", roof="matbae")
    put(8.8, -5.0, 13.0, 6.8, "nw", blue=False, y=0.9, dan=False, doors="front", plaque=True); put(25.2, -9.9, 13.8, 9.8, "nw", roof="paljak"); put(8.9, 15.0, 9.2, 5.6, "nw", roof="matbae")
    W = [(-18.2, -30.5), (-41.9, -1.8), (-1.8, 31.5), (41.9, -14.7), (34.8, -19.6), (22, -19), (12, -15.8), (5.2, -18.7), (-1.8, -24.6), (-18.2, -30.5)]
    cwall(m, W[:3], h=1.8); cwall(m, [(-1.8, 31.5), (15, 14.2)], h=1.8); cwall(m, [(19, 10), (41.9, -14.7)], h=1.8); cwall(m, W[3:], h=1.5)
    place(m, lambda t: sammun(t, w=2.0, Hc=2.7), 17, 12.1, np.radians(46)); jangdok(m, 24.5, -2.0, rng, n=10)
    # 승기천 둔치: 자전거길과 물길 어림
    ribbon(m, smooth_path([(-8, 44), (12, 33), (30, 16), (50, -8)], 24), 3.4, 0.06, C["pave"], C["pave2"])
    for x, z, h, k in ((-30, -20, 9, "oldpine"), (-38, 5, 8.5, "oldpine"), (-26, 20, 9, "oldpine"), (-8, 32, 9, ZEL), (2, 4, 6.0, "oldpine"), (0.5, 9.5, 4.6, "redmaple")): tree_mark(m, x, 0, z, h, k)
    ins = in_poly(W); wood(m, rng, lambda x, z: not ins(x, z) and (x + z) < 26 and (x / 44) ** 2 + (z / 42) ** 2 < 1.1 and not (x > -20 and z < -24), (-46, -44, 46, 44), 40, kinds=("oldpine", "oldpine", "zelkova", "pine"))
    M.p, M.c, M.i = m.p, m.c, m.i


# ── 용궁사: 백운산 기슭의 절. 큰 대웅보전, 연등 줄, 나란한 느티나무 두 그루, 네모 연못 ───────────────────
def yonggungsa(M, rng):
    m = Mesh()
    def hf(x, z): return float(np.clip((-24 - x) * 0.30, 0, 11)) + float(np.clip((-42 - z) * 0.22, 0, 5))
    inside = in_poly([(-28, 26), (-34, -48), (30, -52), (64, -50), (64, 12), (24, 30), (-10, 38)])
    land(m, 58, 52, hf, lambda x, z: C["yard"] if inside(x, z) and x < 28 else C["pave2"] if inside(x, z) else mix(C["grass2"], hexcol("#4f7434"), 0.6), cx=8, cz=-6, n=4, wob=2.0, seed=6, reach=0.16)
    Y2 = 1.7; plat(m, -22, -46, 21, -13.4, 0, Y2); rect(m, -21.8, -45.8, 20.8, -13.6, Y2 + 0.012, C["yard"], C["yard2"]); plat(m, -33, -26, -23.4, 1.0, 0, Y2 + 0.5)
    roofed(m, -20.2, -38.2, -6.0, -16.9, Y2, "e", "paljak", E=1.7, Hc=4.4, FY=1.2, doors="front", plaque=True, rise=2.0, top=2.0)                      # 대웅보전
    roofed(m, -30.8, -22.0, -25.0, -15.2, Y2 + 0.5, "e", "paljak", E=0.9, doors="red"); roofed(m, -31.4, -8.9, -25.9, -2.1, Y2 + 0.5, "e", "matbae", doors="red")         # 관음전 · 칠성각
    roofed(m, -12.4, -7.0, -1.6, 7.0, 0.2, "w", "paljak", E=1.0, doors="all", dan=False); roofed(m, -16.0, 22.4, 1.6, 34.8, 0.1, "n", "matbae", dan=False)                       # 요사채 · 남쪽 큰 채
    m.box((7.4, 0, -5.4), (6, 0.3, 6), C["stone"]); roofed(m, 2.4, 10.4, 7.4, 16.4, 0.1, "w", "matbae", dan=False)
    m.box((23.5, 0, 12.0), (12, 0.7, 12), C["stone2"], top=C["stone"]); place(m, lambda t: hall(t, nx=1, nz=1, kan=3.6, kz=3.6, Hc=3.2, FY=0.3, open_=True, E=1.3, rise=1.1, top=0.8, rail=False), 23.5, 12.0, 0, 0.7); m.cyl((23.5, 12.0), 0.75, 0.55, 1.9, 3.5, hexcol("#6b6a4a"), seg=14)   # 범종각
    steps(m, -14, -13.4, 4.0, 0, Y2, 2.6, "s"); steps(m, 14, -30, 0.1, Y2 - 0.1, Y2, 0.2, "s"); steps(m, 21, -27, 3.0, 0, Y2, 2.4, "e")
    # 줄지어 단 연등(대웅보전 동쪽 마당)
    cols = ["#e9547a", "#f2c84b", "#e8743a", "#7fbf6a", "#5aa0d8", "#f0f0ea"]
    for i in range(15):
        z = -43 + i * 1.75; m.beam(V(-3.6, Y2 + 2.9, z), V(18.6, Y2 + 2.9, z), 0.04, 0.04, hexcol("#666a66"))
        for k in range(18): m.cyl((-3 + k * 1.24, z), 0.22, 0.22, Y2 + 2.35, Y2 + 2.75, hexcol(cols[(i // 2) % 6]), seg=6)
    for x in (-3.6, 7.5, 18.6):
        for z in (-43.4, -31, -18): m.cyl((x, z), 0.06, 0.06, Y2, Y2 + 3.0, C["steel"], seg=6)
    # 주차장과 연못
    lot(m, rng, 33.4, -40, 38.6, -10, 0.05, "x", 0.7); lot(m, rng, 43, -38, 48, -12, 0.05, "x", 0.5); rect(m, 38.6, -44, 43, 14, 0.05, C["asphalt"], C["asphalt2"]); rect(m, 28, -46, 33.4, 2, 0.05, C["pave"], C["pave2"])
    for q in ((55.2, 0, -21.6, 11.6, 1.4), (55.2, 0, -1.9, 11.6, 1.4)): m.box((q[0], 0, q[2]), (q[3], 0.6, q[4]), C["stone2"], top=C["stone"])
    for x in (50.0, 60.4): m.box((x, 0, -11.8), (1.4, 0.6, 21.0), C["stone2"], top=C["stone"])
    rect(m, 50.6, -21, 59.8, -2.6, 0.22, C["water"]); 
    for k in range(16): fan(m, rng.uniform(52, 58.6), rng.uniform(-19.5, -4), 0.55, 0.5, 0.25, hexcol("#6fa35a"), seg=8)
    # 느티나무 두 그루(나이 1300년으로 전해져요)
    for x, z, h in ((8.6, 3.6, 17.0), (3.2, -17.6, 14.5)): tree_mark(m, x, 0 if z > -13 else Y2, z, h, ZEL); m.cyl((x, z), 2.6, 2.6, 0 if z > -13 else Y2, (0 if z > -13 else Y2) + 0.4, C["stone2"], seg=18, top=C["soil"]); m.cyl((x, z), 1.0, 0.7, 0, 3.6, hexcol("#7a6a58"), seg=10)
    lantern(m, -3.4, -27.6, y0=Y2, h=2.6); lantern(m, -3.4, -23.2, y0=Y2, h=2.6); jangdok(m, 4.6, 24.5, rng, n=14)
    cwall(m, [(-23, -46.5), (21.6, -46.5), (21.6, -30)], h=1.4, y=Y2)
    wood(m, rng, lambda x, z: not in_poly([(-34, 30), (-36, -49), (30, -53), (66, -52), (66, 14), (26, 33), (-10, 40)])(x, z) and ((x - 8) / 62) ** 2 + ((z + 6) / 56) ** 2 < 1.08, (-54, -62, 72, 50), 88, hfun=hf)
    M.p, M.c, M.i = m.p, m.c, m.i


# ── 능허대: 연못 한가운데 숲 언덕과 정자(옮겨 다시 세운 능허대) ─────────────────────────────
def neungheodae(M, rng):
    m = Mesh(); POND = [(-28, 3.5), (-40.4, -19.6), (-31.8, -34.5), (-17.8, -40.4), (0.9, -37.1), (17.2, -37.8), (25.3, -39.7), (33.6, -29.3), (33.6, -16.5), (28.6, -9.4), (25.1, -6.3)]
    HILL = [(25.1, -6.3), (17.7, -14.8), (13.9, -20.5), (5.9, -21.2), (2.8, -32.1), (-7.6, -35), (-20.7, -34.7), (-29.9, -28.1), (-32.5, -20), (-24, -13.2), (-20.2, -7.5), (-18.8, 1.5), (-28, 3.5)]
    pond, hill = in_poly(POND + [(10, 6)]), in_poly(HILL + [(-14, 14), (18, 14)])
    def hf(x, z):
        k = max(0.0, 1 - ((x + 4) / 27) ** 2 - ((z + 12) / 22) ** 2); return 6.4 * k ** 0.8 if hill(x, z) else 0.0
    def cf(x, z): return hexcol("#4d7a38") if hill(x, z) else hexcol("#c9713f") if z < -38 and x < 34 and z > -52 else None
    land(m, 50, 52, hf, cf, cx=-6, cz=-12, n=4, wob=1.5, seed=7, reach=0.14, rings=24, seg=60)
    # 물: 언덕을 두른 연못(가장자리 돌)
    P = smooth_path(POND, 40)
    from glbkit import Mesh as _M
    W = [(x, z) for x, z in P]; cx, cz = -3.0, -22.0
    H2 = smooth_path(HILL[::-1], 60); 
    for k in range(len(H2) - 1):                                                                    # 언덕 가장자리에서 연못 바깥 가장자리까지 물 띠
        a, b = np.array(H2[k]), np.array(H2[k + 1]); near = lambda p: min(W, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2); t0, t1 = k / (len(H2) - 1), (k + 1) / (len(H2) - 1); o0, o1 = P[min(len(P) - 1, int(round(t0 * (len(P) - 1))))], P[min(len(P) - 1, int(round(t1 * (len(P) - 1))))]
        m.quad(V(a[0], 0.10, a[1]), V(b[0], 0.10, b[1]), V(o1[0], 0.10, o1[1]), V(o0[0], 0.10, o0[1]), C["water"])
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; m.beam(V(a[0], 0.18, a[1]), V(b[0], 0.18, b[1]), 0.9, 0.5, C["stone2"]);
        if k % 3 == 0: m.box((a[0], 0, a[1]), (1.3, 0.75, 1.0), hexcol("#a39b8c"), yaw=k)
    ribbon(m, smooth_path([(-46, 2), (-44, -26), (-32, -42), (0, -44), (28, -46), (41, -30), (41, -10), (32, 0)], 40), 3.2, 0.07, hexcol("#c9713f"), hexcol("#b9633a"))
    poly(m, [(-44, -58), (-14, -58), (-16, -44), (-30, -42), (-42, -34)], 0.055, hexcol("#c47a50")); poly(m, [(30, -14), (46, -16), (46, 0), (34, 0)], 0.055, hexcol("#c9713f"))
    for x, z in ((-18, -37.6), (22, -28)):                                                            # 분수
        for q in range(9): a = q * 0.7; m.beam(V(x, 0.2, z), V(x + 1.3 * np.cos(a), 1.9, z + 1.3 * np.sin(a)), 0.09, 0.05, hexcol("#dfeaf0")); m.beam(V(x + 1.3 * np.cos(a), 1.9, z + 1.3 * np.sin(a)), V(x + 2.4 * np.cos(a), 0.2, z + 2.4 * np.sin(a)), 0.05, 0.08, hexcol("#dfeaf0"))
    for x, z, s in ((20, -31, 1.5), (27, -26, 1.1), (-30, -30, 1.3), (14, -27.5, 1.2)): m.box((x, 0, z), (2.4 * s, 1.2 * s, 1.6 * s), hexcol("#9a9284"), yaw=x)
    def pav(t, r=3.0, hh=2.9):                                                                        # 육각 정자
        t.cyl((0, 0), r + 0.9, r + 0.9, 0, 0.7, C["stone2"], seg=6, top=C["stone"]); P6 = [(r * np.cos(k * np.pi / 3), r * np.sin(k * np.pi / 3)) for k in range(6)]; ro = r + 1.5; y = 0.7 + hh
        for k, (x, z) in enumerate(P6):
            t.cyl((x, z), 0.17, 0.16, 0.7, y, H["pillar"], seg=8); x2, z2 = P6[(k + 1) % 6]; t.beam(V(x, y - 0.12, z), V(x2, y - 0.12, z2), 0.2, 0.3, H["green"]); 
            if k != 1: t.beam(V(x, 1.5, z), V(x2, 1.5, z2), 0.08, 0.08, H["pillar"]); t.beam(V(x, 1.1, z), V(x2, 1.1, z2), 0.06, 0.06, H["pillar"])
            e0, e1 = V(ro * x / r, y + 0.25, ro * z / r), V(ro * x2 / r, y + 0.25, ro * z2 / r); mid = (e0 + e1) / 2 - V(0, 0.32, 0); top = V(0, y + 2.6, 0); h0, h1 = V(x * 0.42, y + 1.35, z * 0.42), V(x2 * 0.42, y + 1.35, z2 * 0.42)
            for p, q, u, w in ((e0, mid, (h0 + h1) / 2, h0), (mid, e1, h1, (h0 + h1) / 2)): t.quad(p, q, u, w, H["roof"])
            t.tri(h0, h1, top, H["roof2"]); t.beam(e0, h0, 0.22, 0.2, H["ridge"]); t.beam(h0, top, 0.2, 0.2, H["ridge"]); t.quad(e0, mid, V(x, y, z), V(x, y, z), H["soffit"])
        t.cyl((0, 0), 0.28, 0.05, y + 2.5, y + 3.3, H["ridge"], seg=8)
    ytop = hf(-4, -12); place(m, pav, -4, -12, 0.2, ytop - 0.2); place(m, lambda t: pav(t, 2.4, 2.6), 31.5, -11.5, 0.5, 0.05)
    for k in range(18): t = k / 18; x, z = -17 + 12 * t, 6 - 15 * t; m.box((x, 0, z), (2.2, hf(x, z) + 0.12, 1.1), C["stone"] if k % 2 else C["stone2"], yaw=0.9)            # 언덕 오르는 돌계단
    stele(m, 34, -20, h=1.5, w=0.9, roof=False)
    wood(m, rng, lambda x, z: hill(x, z) and (x + 4) ** 2 + (z + 12) ** 2 > 30 and abs((x + 17) * 0.78 + (z - 6) * 0.62) > 2.0 and not (x - 25) ** 2 + (z + 8) ** 2 < 10, (-34, -36, 26, 15), 44, h=(6.5, 10.5), gap=3.8, hfun=hf, kinds=("zelkova", "oldpine", "cherry", "plane", "blossom"))
    wood(m, rng, lambda x, z: z > 14 or x < -47 and z < 2 or x > 38 and z < -34, (-54, -62, 42, 38), 46, h=(6, 9))
    for k in range(26): a = k * 0.25; bush_mark(m, 41 + rng.uniform(-3, 3) - (k % 2) * 82, 0, -34 + k * 1.4, 0.8, ("azalea", "shrub")[k % 2])
    M.p, M.c, M.i = m.p, m.c, m.i


SITES = {"incheon-dohobu": incheon_dohobu, "incheon-hyanggyo": incheon_hyanggyo, "bupyeong-dohobu": bupyeong_dohobu, "bupyeong-hyanggyo": bupyeong_hyanggyo, "woninjae": woninjae, "yonggungsa": yonggungsa, "neungheodae": neungheodae}
if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for k in sys.argv[1:] or SITES:
        m = Mesh(); SITES[k](m, np.random.default_rng(20261223)); os.makedirs(f"{root}/{k}", exist_ok=True); save_small(m, f"{root}/{k}/{k}.glb", k)
