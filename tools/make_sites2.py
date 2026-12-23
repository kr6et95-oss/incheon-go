"""실제 배치대로 다시 지은 랜드마크 둘째 묶음 (2026-12-23, AI 생성 아님): 인천시청 · 화도진 · 영종진 태평루 · 소래포구 · 정서진 · 인천대공원.

물가 선·다리·큰 건물 자리는 OpenStreetMap(ODbL), 나머지 배치와 생김새는 항공사진과 사진을 눈으로 보고 어림으로 만들었어요.
사용: FOLIAGE=2 python tools/make_sites2.py [id ...]
"""
import os, sys, numpy as np
os.environ.setdefault("FOLIAGE", "2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sitekit import *
from glbkit import save_small, ribbon, smooth_path, _soft
from hanok import cannon, reeds, stele, lantern, jangdok, well
from walkkit import fishing_boat, Rand
hx = hexcol


def hall_front(t, L, D, H_, cols, depth):
    """시청 본관 한 면(남쪽 +z 을 보는 면): 안으로 들어간 창 벽 + 세로 기둥 + 넓게 내민 처마 두 겹."""
    WALL, DARK, GL = hx("#dcd6c8"), hx("#3f484e"), hx("#5b7484"); z = D / 2
    t.box((0, 0, z - depth), (L - 2 * depth + 1, H_, 0.3), hx("#c9c3b5"))
    for f in range(4): t.box((0, 1.0 + f * 3.7, z - depth + 0.2), (L - 2 * depth, 2.3, 0.2), GL)
    n = int(round((L - 2) / cols))
    for k in range(n + 1): x = -L / 2 + 1 + (L - 2) * k / n; t.box((x, 0, z - depth / 2 - 0.2), (1.15, H_, depth - 0.2), WALL)
    for k in range(n * 3): x = -L / 2 + 1 + (L - 2) * (k + 0.5) / (n * 3); t.box((x, 0.8, z - depth + 0.32), (0.18, H_ - 1, 0.16), hx("#aeb4b4"))


def incheon_city_hall(M, rng):
    """본관은 약 82 m 네모. 위층이 넓게 내밀고, 지붕은 가운데까지 덮였어요(안마당 없음). 앞은 타원 잔디광장(인천애뜰)."""
    m = Mesh(); PAVE, PAVE2, AS = hx("#c9c3b8"), hx("#b9b2a6"), C["asphalt"]
    def cf(x, z):
        if z < -52 or abs(x - 62) < 5 and z < 60: return AS
        if x < -42 and z < 52 and x > -92: return AS
        if ((x - 3.5) / 62) ** 2 + ((z - 88) / 44) ** 2 < 1: return mix(PAVE, PAVE2, _soft(x, z, 7))
        if z < 50: return mix(PAVE, PAVE2, _soft(x, z, 9))
        return None
    land(m, 116, 98, None, cf, cx=14, cz=34, n=6, wob=1.5, seed=2, reach=0.12, rings=18, seg=64)
    def main(t):
        W, H_ = 81.8, 15.4; G, GR, TOP = hx("#b7bcbd"), C["green"], hx("#cfcabd")
        for q in range(4): place(t, lambda u: hall_front(u, W, W, H_, 5.0, 4.0), 0, 0, q * np.pi / 2)
        t.box((0, 0, 0), (W - 8.4, H_, W - 8.4), hx("#bfb9ab")); 
        t.box((0, H_, 0), (W + 2.4, 0.8, W + 2.4), TOP); t.box((0, H_ + 0.8, 0), (W + 0.6, 2.5, W + 0.6), hx("#47545c")); 
        for q in range(4):
            def rib(u):
                for k in range(40): u.box((-W / 2 + 1 + k * (W - 2) / 39, H_ + 0.8, W / 2 + 0.4), (0.35, 2.5, 0.3), hx("#c9c4b7"))
            place(t, rib, 0, 0, q * np.pi / 2)
        t.box((0, H_ + 3.3, 0), (W + 4.6, 1.5, W + 4.6), TOP); t.box((0, H_ + 4.8, 0), (W + 3.4, 0.5, W + 3.4), hx("#bdb7a9"), top=GR)                     # 넓은 처마
        y = H_ + 5.3; r0, r1 = W / 2 - 3.5, W / 2 - 17
        for a in range(4):                                                                       # 금속 지붕 경사
            def sl(u): u.quad(V(-r0, y, r0), V(r0, y, r0), V(r1, y + 2.4, r1), V(-r1, y + 2.4, r1), mix(G, [0, 0, 0], 0.05 * (a % 2)))
            place(t, sl, 0, 0, a * np.pi / 2)
        t.box((0, y, -1), (2 * r1, 4.4, 2 * r1 - 8), hx("#a9aeb0"), top=hx("#c5cacb")); t.box((0, y, -24), (26, 3.4, 10), hx("#b4b8b8"), top=hx("#c5cacb")); 
        for k in range(8): t.box((-r1 + 4 + k * (2 * r1 - 8) / 7, y + 4.4, -1), (0.25, 0.18, 2 * r1 - 9), hx("#aeb3b4"))
        t.box((0, 0, W / 2 + 4), (24, 4.4, 9), hx("#d3cdbf"), top=TOP); t.box((0, 0.2, W / 2 + 8.55), (18, 3.4, 0.12), hx("#4f7384")); steps(t, 0, W / 2 + 8.6, 22, 0, 0.7, 2.4, "s"); t.box((0, H_ + 1.1, W / 2 + 0.62), (22, 1.5, 0.12), hx("#2f6fb3"))       # 현관과 이름판
        for x in (-17, 17): t.box((x, H_ - 9, W / 2 + 1.1), (2.0, 8.5, 0.12), hx("#2f6fb3" if x > 0 else "#4aa36a"))
    place(m, main, 9.1, -7.2, -0.11)
    # 의회 · 별관 · 옆 건물
    flat_block(m, [(77.2, -32.9), (71.9, 13.2), (117.4, 18.4), (122.7, -27.7)], 0, 15, hx("#d8d2c5"), C["green"], 4); 
    place(m, lambda t: (t.box((0, 15, 0), (19, 3.6, 26), hx("#cfd3d2"), top=hx("#6fa4c9")), t.box((-14, 15.1, 2), (6, 0.8, 10), hx("#2f4256"))), 97, -8, -0.11)
    m.box((63, 5.5, -10), (17, 3, 3.6), hx("#c9c4b9")); flat_block(m, [(86.8, -37.4), (90.8, -62), (131, -57.5), (123, -29)], 0, 27, hx("#dcd8cd"), hx("#aeb4b2"), 7, band=hx("#b9b3a5"))
    flat_block(m, [(-86.2, -55.6), (-43.2, -50.5), (-46.5, -23), (-89.5, -28.1)], 0, 9, hx("#cfcac0"), hx("#b9bcbb"), 2)
    for k in range(6): m.box((-66 + (k - 2.5) * 4.4, 9.1, -39 + 0), (3.9, 0.35, 15), hx("#33485c"), yaw=-0.11)
    flat_block(m, [(22.9, -63.5), (23.3, -55), (60.9, -56.8), (60.5, -65.2)], 0, 4, hx("#d5d0c4"), C["green"], 1); flat_block(m, [(-92, 53.5), (-96, 83), (-57, 90), (-53.4, 58)], 0, 34, hx("#dedad0"), hx("#a9b0ae"), 8, band=hx("#c2bcb0"))
    place(m, lambda t: t.box((0, 7, 0), (0.3, 21, 17), hx("#5d7fc0")), -53.4, 73, -0.11); place(m, lambda t: t.box((0, 34, 0), (18, 0.5, 14), hx("#33485c")), -74, 71, -0.11)
    # 주차장
    for z in (-14, 0, 14, 28): lot(m, rng, -84, z, -50, z + 5, 0.06, "z", 0.8)
    lot(m, rng, 60, -24, 65, 16, 0.06, "x", 0.8)
    for x in (-88, -80, -72, -64, -56): tree_mark(m, x, 0, 22, 5.5, "zelkova")
    # 인천애뜰: 타원 잔디, 반달 음악 분수, 둘레 길과 꽃밭
    fan(m, 3.5, 88, 41, 30, 0.07, hx("#d6cfc2")); fan(m, 3.5, 88, 37, 26, 0.09, hx("#8fa35a")); fan(m, 3.5, 88, 25, 17, 0.105, hx("#7f9c52"))
    for k in range(18): a = -1.5 + k * 3.0 / 17; m.box((-20 - 9 * np.cos(a), 0, 82 + 9 * np.sin(a)), (1.5, 0.55, 1.9), hx("#8a8d8b"), yaw=a)
    fan(m, -20.5, 82, 7.4, 8.6, 0.12, hx("#2f3d48"))
    fan(m, 55, 84, 9, 9, 0.08, hx("#d9b48e")); fan(m, 55, 84, 4, 4, 0.1, hx("#c9d3d2"))
    for a in np.linspace(0, 6.28, 26, endpoint=False): bush_mark(m, 55 + 11.5 * np.cos(a), 0, 84 + 11.5 * np.sin(a), 0.9, ("azalea", "shrub")[int(a * 4) % 2])
    for k in range(22): x = -26 + k * 3.2; (bush_mark(m, x, 0, 46.5 + (x - 9) * 0.11, 0.9, "shrub") if abs(x - 9) > 14 else None)
    for x in (-24, -17, 33, 40): tree_mark(m, x, 0, 46 + (x - 9) * 0.11, 4.6, "bonsai")
    for k, x in enumerate((-13, -9.4, -5.8)): m.cyl((x, 50), 0.09, 0.06, 0, 13.5, hx("#e4e6e6"), seg=8); m.quad(V(x, 13.2, 50), V(x + 3, 12.8, 50.3), V(x + 3, 10.9, 50.3), V(x, 11.2, 50), hx(("#f4f4f2", "#3f7fc0", "#3f9a5a")[k]))
    row(m, (-40, 50), (-48, 104), 8, "zelkova", 7.6, rng); row(m, (76, 66), (72, 112), 6, "zelkova", 7.6, rng); row(m, (-30, 124), (46, 126), 10, "plane", 8.2, rng); row(m, (-34, 116), (-22, 121), 2, "redmaple", 5.0, rng); row(m, (30, 122), (62, 114), 5, "cherry", 5.6, rng)
    row(m, (-94, -62), (-20, -66), 9, "plane", 7, rng); row(m, (62, 30), (66, 58), 4, "zelkova", 6.4, rng); row(m, (122, 22), (100, 60), 6, "zelkova", 7.5, rng); row(m, (-92, 100), (-52, 106), 6, "zelkova", 8, rng)
    M.p, M.c, M.i = m.p, m.c, m.i


def hwadojin(M, rng):
    """화도진(되살린 진영): 동헌 마당을 가운데로 행랑·내사·사랑채가 담장으로 나뉘어요. 자리는 항공사진을 보고 잰 어림값(x 동쪽, z 남쪽)."""
    m = Mesh(); s = 0.2167; X = lambda px: (px - 385) * s; Z = lambda py: (py - 325) * s; Y = 0.5
    yard = lambda x, z: X(280) < x < X(548) and Z(150) < z < Z(498) and not (x > X(440) and z < Z(268)); path = dist_line([(X(500), Z(498)), (X(520), 48), (X(560), 60)])
    def hf(x, z): return float(np.clip((X(250) - x) * 0.05, 0, 1.2)) * 0
    land(m, 40, 48, hf, lambda x, z: C["yard"] if yard(x, z) or path(x, z) < 2.4 else mix(C["grass2"], hexcol("#567a3a"), 0.4), cx=2, cz=2, n=4, seed=8, reach=0.18)
    plat(m, X(283), Z(156), X(440), Z(346), 0, Y); plat(m, X(287), Z(346), X(412), Z(490), 0, Y - 0.12); plat(m, X(400), Z(382), X(535), Z(492), 0, Y - 0.2); plat(m, X(440), Z(270), X(540), Z(384), 0, Y - 0.06)
    for q in ((283, 156, 440, 346, Y), (287, 346, 412, 490, Y - .12), (400, 382, 535, 492, Y - .2), (440, 270, 540, 384, Y - .06)): rect(m, X(q[0]) + .1, Z(q[1]) + .1, X(q[2]) - .1, Z(q[3]) - .1, q[4] + 0.012, hexcol("#d3b384"), hexcol("#c9a878"))
    roofed(m, X(299), Z(220), X(357), Z(316), Y, "e", "paljak", E=1.3, Hc=3.4, FY=0.9, doors="front", plaque=True)                          # 동헌
    roofed(m, X(313), Z(152), X(440), Z(182), Y, "s", "matbae", dan=False); roofed(m, X(320), Z(345), X(420), Z(378), Y - .1, "s", "matbae", dan=False)       # 행랑채 · 중문간채
    roofed(m, X(294), Z(392), X(372), Z(428), Y - .1, "s", "matbae", dan=False); roofed(m, X(294), Z(415), X(328), Z(470), Y - .1, "e", "matbae", dan=False)      # 내사(ㄱ자)
    roofed(m, X(402), Z(404), X(429), Z(476), Y - .2, "e", "matbae", dan=False); roofed(m, X(424), Z(268), X(452), Z(322), Y, "e", "matbae", dan=False)
    roofed(m, X(515), Z(286), X(546), Z(368), Y - .1, "w", "matbae", dan=False); roofed(m, X(468), Z(354), X(546), Z(387), Y - .1, "n", "matbae", dan=False)     # 사랑채(ㄴ자)
    for pts in ([(281, 354), (281, 152), (313, 152)], [(440, 160), (440, 268)], [(452, 272), (515, 272)], [(281, 360), (320, 360)], [(420, 362), (438, 362), (438, 322)], [(285, 372), (285, 494), (400, 494)], [(548, 388), (548, 494), (520, 494)], [(480, 494), (412, 494)], [(412, 476), (412, 494)]): cwall(m, [(X(a), Z(b)) for a, b in pts], h=1.8, y=0.2)
    place(m, lambda t: hall(t, nx=1, nz=1, kan=2.6, kz=2.4, Hc=2.8, FY=0.2, roof="matbae", doors="red", E=0.9), X(500), Z(494))                          # 남쪽 문
    for k in range(3): cannon(m, X(385) + k * 2.4, Z(214), np.pi / 2, y0=Y)
    jangdok(m, X(300), Z(484), rng, n=9, y0=Y - .1) if "y0" in jangdok.__code__.co_varnames else jangdok(m, X(300), Z(484), rng, n=9)
    well(m, X(480), Z(430))
    for x in (X(425), X(392)): m.cyl((x, Z(300)), 0.06, 0.05, Y, 7.5, H["wood2"], seg=6); m.quad(V(x, 7.3, Z(300)), V(x + 1.9, 7.0, Z(300)), V(x + 1.9, 5.4, Z(300)), V(x, 5.6, Z(300)), hexcol("#c8322d" if x > X(400) else "#e0b23a"))
    # 육각 정자와 숲
    cx, cz = X(247), Z(323); m.cyl((cx, cz), 3.0, 3.0, 0, 0.4, C["stone"], seg=6); [m.cyl((cx + 2.3 * np.cos(a), cz + 2.3 * np.sin(a)), 0.14, 0.14, 0.4, 3.1, H["pillar"], seg=6) for a in np.arange(6) * np.pi / 3]; m.cyl((cx, cz), 3.6, 0.1, 3.0, 5.0, H["roof"], seg=6); m.cyl((cx, cz), 0.3, 0.05, 4.9, 5.6, H["ridge"], seg=6)
    for x, z in ((432, 256), (520, 262)): tree_mark(m, X(x), 0, Z(z), 6, "cherry")
    wood(m, rng, lambda x, z: not (X(268) < x < X(560) and Z(140) < z < Z(505)) and path(x, z) > 3.5 and ((x - 2) / 44) ** 2 + ((z - 2) / 52) ** 2 < 1.1 and (x - cx) ** 2 + (z - cz) ** 2 > 22, (-46, -52, 48, 56), 62, kinds=("zelkova", "cherry", "blossom", "plane", "oldpine"))
    M.p, M.c, M.i = m.p, m.c, m.i


def yeongjongjin(M, rng):
    """영종진공원 태평루: 네모 돌마당 남쪽 끝의 누각, 둥근 돌광장과 세모 철쭉 화단, 붉은 산책로와 흰 여장, 그 아래 모래톱."""
    m = Mesh(); s = 0.186; X = lambda px: (px - 527) * s; Z = lambda py: (py - 300) * s
    walk = smooth_path([(X(q[0]), Z(q[1])) for q in ((0, 470), (170, 455), (300, 428), (440, 440), (560, 425), (650, 370), (690, 290), (680, 200), (620, 135), (500, 95), (340, 88))], 60); dw = dist_line(walk)
    shore = lambda x: Z(545) - (x - X(560)) * 0.36
    def hf(x, z): d = z - (shore(x) - 16); return -float(np.clip(d * 0.20, 0, 3.0)) + (0.0)
    def cf(x, z):
        d = z - shore(x)
        if d > 18: return hexcol("#8b8377")
        if d > -2: return hexcol("#dccdb0")
        if d > -9: return hexcol("#a9a488")
        return None
    land(m, 86, 58, lambda x, z: hf(x, z) + 3.0, cf, cx=-20, cz=0, n=4, seed=9, reach=0.16, rings=20, seg=60); Y = 3.0
    rect(m, X(442), Z(174), X(612), Z(390), Y + 0.06, C["pave"], C["pave2"], 3.0); plat(m, X(456), Z(300), X(598), Z(392), Y - 1, Y + 1.3, top=C["stone"]); steps(m, X(527), Z(300), 6, Y, Y + 1.3, 2.4, "n")
    # 태평루: 붉은 기둥 위 누마루(이층), 팔작지붕
    cx, cz = X(527), Z(346); y0 = Y + 1.3
    for x in np.linspace(-8, 8, 6):
        for z in np.linspace(-4.2, 4.2, 4): m.cyl((cx + x, cz + z), 0.30, 0.28, y0, y0 + 2.9, H["pillar"], seg=8); m.box((cx + x, y0, cz + z), (0.9, 0.35, 0.9), C["stone"])
    m.box((cx, y0 + 2.7, cz), (18.4, 0.35, 10.6), H["wood2"], top=hexcol("#8a5a3c")); place(m, lambda t: hall(t, nx=5, nz=3, kan=3.2, kz=2.8, Hc=3.2, FY=0.1, roof="paljak", E=2.2, rise=2.2, top=2.0, open_=True, base=False, plaque=True), cx, cz, 0, y0 + 3.0)
    steps(m, cx + 9.4, cz, 2.0, y0, y0 + 2.9, 4.6, "e")
    # 둥근 돌광장과 세모 화단 줄
    fan(m, X(262), Z(135), 15.4, 15.4, Y + 0.05, C["pave"], seg=40); 
    for k in range(-5, 6): h = np.sqrt(max(0, 15.2 ** 2 - (k * 2.8) ** 2)); m.box((X(262) + k * 2.8, Y + 0.05, Z(135)), (0.22, 0.03, 2 * h), hexcol("#7f8585")); m.box((X(262), Y + 0.05, Z(135) + k * 2.8), (2 * h, 0.03, 0.22), hexcol("#7f8585"))
    m.cyl((X(262), Z(135)), 2.4, 2.4, Y, Y + 0.5, C["stone"], seg=24); [m.box((X(262) + q, Y + 0.5, Z(135)), (0.9, 8.5, 1.5), hexcol("#cfcfca")) for q in (-0.9, 0.9)]                     # 추모비(두 돌기둥)
    for k in range(4):
        a, b, zz = X(205), X(272), Z(222) + k * 8.0; col = C["brick"]; m.beam(V(a, Y + 0.08, zz), V(b, Y + 0.08, zz + 7.4), 1.0, 0.1, col); m.beam(V(a, Y + 0.08, zz + 8.0), V(b, Y + 0.08, zz + 7.4), 1.0, 0.1, col)
        for q in range(9): t = q / 8; bush_mark(m, b - 1.5 - 3.8 * (1 - t), Y, zz + 1.2 + t * 4.6, 1.1, ("azalea", "azalea", "shrub")[(q + k) % 3])
    for x in (X(200), X(276)): m.beam(V(x, Y + 0.09, Z(218)), V(x, Y + 0.09, Z(430)), 1.2, 0.1, C["brick"])
    ribbon(m, walk, 4.0, Y + 0.05, hexcol("#c08a6c"), hexcol("#b57f62"), lambda x, z: 0)
    wall = smooth_path([(X(q[0]), Z(q[1])) for q in ((272, 452), (400, 456), (520, 456), (620, 420), (690, 362), (716, 300), (708, 200), (700, 155))], 46)
    for a, b in zip(wall, wall[1:]):                                                                     # 흰 여장(성가퀴)
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L = float(np.hypot(b[0] - a[0], b[1] - a[1])); yaw = -np.arctan2(b[1] - a[1], b[0] - a[0]); m.box((c[0], Y - 1.2, c[1]), (L + .1, 2.0, 0.8), C["stone2"], yaw=yaw); m.box((c[0], Y + 0.8, c[1]), (L * 0.82, 0.95, 0.55), hexcol("#e3dfd3"), yaw=yaw, top=hexcol("#f1eee6"))
    for k in range(3): cannon(m, X(640) + k * 1.6, Z(395) - k * 3.2, -0.7, y0=Y)
    for q in ((330, 320), (350, 300), (375, 365), (400, 395), (320, 400), (470, 135), (560, 130), (590, 110), (330, 370)): bush_mark(m, X(q[0]), Y, Z(q[1]), 1.8, ("azalea", "shrub")[q[0] // 10 % 2])
    for q in ((405, 170), (420, 215), (400, 260), (425, 285), (345, 200), (640, 230), (645, 270), (635, 310), (650, 190), (300, 60), (380, 50), (470, 45), (560, 40), (620, 70)): tree_mark(m, X(q[0]), Y, Z(q[1]), float(rng.uniform(6.5, 9)), "oldpine" if q[0] > 390 and q[1] > 100 else "zelkova")
    for x, z in ((-92, -10), (-84, 14), (-78, -26), (-70, 22), (-64, 4)): tree_mark(m, x, Y, z, 8, "cherry")
    for _ in range(16): x = rng.uniform(-70, 30); z = shore(x) + rng.uniform(-3, 5); m.box((x, 0.2 + hf(x, z) + 2.7, z), (rng.uniform(.8, 2.2), rng.uniform(.4, 1.0), rng.uniform(.7, 1.6)), hexcol("#8f877a"), yaw=x)
    M.p, M.c, M.i = m.p, m.c, m.i


SORAE_HOOK = None                                                                                      # make_map_from_walk.py 가 걸어보기의 어시장·역사관·꼬마기차를 넣어요
def sorae_port(M, rng):
    """소래포구: 넓은 갯골과 갯벌, 파란 지붕이 빽빽한 재래어시장, 장도포대지 언덕, 나란한 두 철교(콘크리트 수인선 · 붉은 옛 협궤 철교)."""
    m = Mesh(); R = Rand(7)
    W = [(-230, 318), (-149, 228), (-107, 181), (-79, 156), (-51, 131), (-47, 110), (-34, 98), (-13, 98), (5, 64), (15, 36), (14, 78), (10, 100), (26, 133), (62, 140), (95, 132), (110, 118), (104, 92), (112, 84), (135, 50), (147, 39), (163, 40), (153, 29), (182, -17), (193, -29), (209, -20), (217, -23), (276, -97), (282, -154), (301, -164)]
    E = [(334, -70), (307, -14), (309, 29), (298, 69), (270, 124), (264, 151), (257, 180), (228, 225), (190, 252), (132, 254), (125, 266), (149, 318)]
    ch = in_poly(W + E); dW, dE = dist_line(W), dist_line(E); mkt = in_poly([(38, 6), (101, -42), (137, -70), (181, -108), (222, -64), (206, -22), (186, -24), (152, 26), (108, 74), (76, 100), (58, 58), (36, 22)]); hill = in_poly([(19, 31), (33, 24), (66, 104), (40, 119), (26, 100), (14, 80)]); dh = dist_line([(24, 40), (34, 66), (44, 98)])
    gut = dist_line([(300, -120), (262, -20), (222, 60), (160, 128), (90, 190), (20, 240), (-90, 316)])
    def hf(x, z):
        if ch(x, z):
            d = min(dW(x, z), dE(x, z)); return -1.2 - 1.6 * min(1.0, d / 22)
        if hill(x, z): return 1.0 + 6.5 * max(0.0, 1 - (dh(x, z) / 15) ** 2)
        return 1.0 if not (x > 250 and z > -60) else 0.4
    MUD, MUD2, WAT = hx("#847a6c"), hx("#9a8f7e"), hx("#4f8ea6")
    def cf(x, z):
        if ch(x, z):
            g = gut(x, z) + 9 * np.sin(x * .05 + z * .03) ; w = float(np.clip((52 - g) / 7, 0, 1)); mud = mix(MUD, MUD2, _soft(x, z, 11)); return WAT if w > 0.5 else mud
        if hill(x, z): return hx("#5b7f3c")
        if mkt(x, z): return hx("#8c8a86")
        if x > 230 and z > -40 or z > 200: return hx("#8c8f55") if _soft(x, z, 9) > .45 else hx("#a39b62")
        return mix(hx("#a9a59b"), hx("#b9b4a8"), _soft(x, z, 8))
    terrain(m, -190, -190, 350, 330, 4.5, hf, cf, lambda x, z: min(oval(80, 70, 262, 252, .13)(x, z), (z - (-0.80 * x + 22)) / 14 if x < 190 else 9))
    # 시장: 길(남서-북동)에 나란한 좁은 지붕들
    yaw = np.arctan2(119, 150); u = np.array([np.cos(yaw), -np.sin(yaw)]); v = np.array([np.sin(yaw), np.cos(yaw)]); RO = [hx(c) for c in ("#3d6fae", "#4b86bd", "#3d6fae", "#a9b0b2", "#8f979a", "#5b8ccb", "#c9ccca", "#3a6aa0", "#b4553f", "#3f74ad")]
    b = np.array([36.0, 6.0]); 
    for i in range(22):
        j = 0.0
        while j < 118:
            w, d = 8.4, R.u(7, 13); c = b + u * (i * 9.3 + 5) + v * (j + d / 2 + 3); j += d + (1.0 if R.chance(.75) else 3.4)
            if not all(mkt(*(c + u * p + v * q)) for p in (-4, 4) for q in (-d / 2, d / 2)): continue
            h = R.u(3.2, 5.0) if R.chance(.8) else R.u(6.5, 10); col = R.pick(RO); m.box((c[0], 1.0, c[1]), (w, h, d), hx(("#d8d2c6", "#c9c3b6", "#b9b5ab")[R.i(3)]), yaw=yaw)
            y = 1.0 + h; rr = R.u(.7, 1.5); P = lambda p, q, k: V(*(lambda s_: (s_[0], y + k, s_[1]))(c + u * p + v * q)); m.quad(P(-w / 2 - .4, d / 2 + .4, 0), P(w / 2 + .4, d / 2 + .4, 0), P(w / 2 + .4, 0, rr), P(-w / 2 - .4, 0, rr), col); m.quad(P(w / 2 + .4, -d / 2 - .4, 0), P(-w / 2 - .4, -d / 2 - .4, 0), P(-w / 2 - .4, 0, rr), P(w / 2 + .4, 0, rr), mix(col, [0, 0, 0], .1))
            if R.chance(.5): q = c + v * (d / 2 + .9); m.box((q[0], 3.0, q[1]), (w * .9, .14, 1.9), hx(("#d8503f", "#f0b13c", "#3f8f6a", "#e9e6de", "#2f6fb3")[R.i(5)]), yaw=yaw)
    # 물가: 새 어시장 건물, 계단식 쉼터, 붉은 천막 줄, 잔교와 바지선
    qa, qb = np.array([112, 78.0]), np.array([180, -10.0]); d = (qb - qa) / np.linalg.norm(qb - qa); n = np.array([d[1], -d[0]]); n = n if n[0] < 0 else -n; yq = -np.arctan2(d[1], d[0]); c = (qa + qb) / 2 + n * 11; SORAE_HOOK and SORAE_HOOK(m, c, n, yq); SORAE_HOOK or m.box((c[0], 1, c[1]), (96, 7.6, 15), hx("#d9d6cd"), yaw=yq, top=hx("#a7adad"))
    for f in (() if SORAE_HOOK else (0, 1)): q = c - n * 7.6; m.box((q[0], 1.8 + f * 3.7, q[1]), (92, 2.4, .2), hx("#6f94a8"), yaw=yq)
    for k in range(5): q = c - n * (8.4 + k * 1.3); m.box((q[0], -1.6, q[1]), (98, 2.7 - k * .42 + .9, 1.4), C["concrete"] if k % 2 else hx("#b7b6b0"), yaw=yq)
    for k in range(24): t = k / 23; x, z = 186 + 44 * t, -30 - 34 * t; m.box((x, 1.0, z), (2.4, 2.5, 2.6), hx("#d2463a") if k % 3 else hx("#eeeae0"), yaw=-.65)
    deck(m, (163, 40), (196, 60), 2.4, .4, .3, hx("#8f8d86"), rail=hx("#c9cdd0"), ya=1.0); [m.box((x, -1.5, z), (13, 1.1, 8), hx("#3f7fb8"), yaw=.4, top=hx("#6f9fc4")) for x, z in ((202, 64), (222, 20), (228, 8))]; deck(m, (212, -16), (222, 14), 2.0, .2, .3, hx("#8f8d86"), rail=hx("#c9cdd0"), ya=1.0)
    HU = [None, hx("#eae5da"), hx("#f4f2ec")]; ST = [hx("#2c5fa8"), hx("#c8412f"), hx("#2f7a52"), hx("#e0a030")]
    for k in range(17):                                                                                    # 고깃배: 물가에 비스듬히 대고, 몇 척은 물길 위에
        t = k / 12; x, z, a = (128 + 74 * t + 12, 74 - 86 * t + 10, .75 + R.u(-.15, .15)) if k < 13 else ((230, -30, .9), (176, 98, .8), (118, 172, .6), (262, -80, 1.0))[k - 13]
        place(m, lambda q: fishing_boat(q, 0, HU[R.i(3)], ST[R.i(4)], L=R.u(9, 12.5), rnd=R, flags=k % 4 == 0), x, z, a, -1.35)
    # 장도포대지(언덕 숲)와 붉은 산책로
    wood(m, rng, lambda x, z: hill(x, z) and dh(x, z) < 12, (12, 20, 68, 120), 34, h=(6.5, 9.5), gap=4.0, hfun=hf, kinds=("oldpine", "oldpine", "zelkova", "pine")); ribbon(m, smooth_path([(8, 40), (12, 70), (9, 96), (20, 118), (44, 128)], 16), 5, .1, hx("#cc8a58"), None, lambda x, z: max(1.0, hf(x, z)) if not ch(x, z) else 1.0)
    # 옛 소래철교(걷는 다리): 돌 교각 위 붉은 철판 들보
    a, b2 = np.array([67.0, 106]), np.array([131.0, 264]); L = np.linalg.norm(b2 - a); du = (b2 - a) / L; yb = -np.arctan2(du[1], du[0]); RED = hx("#a5402f"); deck(m, a, b2, 3.2, 3.6, .25, hx("#9b9a90"), rail=RED)
    for s_ in (-1.5, 1.5): o = np.array([-du[1], du[0]]) * s_; q = (a + b2) / 2 + o; m.box((q[0], 2.3, q[1]), (L, 1.15, .3), RED, yaw=yb)
    for k in range(1, 9): q = a + du * L * k / 9; m.box((q[0], -3.2, q[1]), (2.2, 5.6, 4.2), hx("#a39d90"), yaw=yb); m.box((q[0], 1.9, q[1]), (2.8, .5, 4.8), hx("#bdb7a9"), yaw=yb)
    # 새 소래철교(수인선 복선 콘크리트 다리)와 땅 위 고가
    P = [(-62, 57), (-51, 70), (50, 208), (124, 309)]
    for p, q in zip(P, P[1:]):
        p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); e = (q - p) / l; ya = -np.arctan2(e[1], e[0]); deck(m, p, q, 10.4, 7.4, 1.9, hx("#8f8c84"), hx("#c5c3bb")); o = np.array([-e[1], e[0]])
        for s_ in (-5.1, 5.1): c = (p + q) / 2 + o * s_; m.box((c[0], 7.4, c[1]), (l, 1.2, .25), hx("#cfcdc5"), yaw=ya)
        for s_ in (-2.7, -1.2, 1.2, 2.7): c = (p + q) / 2 + o * s_; m.box((c[0], 7.42, c[1]), (l, .16, .14), hx("#6d5a4c"), yaw=ya)
        for k in range(int(l // 24) + 1): c = p + e * (k * 24 + 6); (m.box((c[0], -3, c[1]), (2.4, 8.6, 6.4), hx("#b9b7af"), yaw=ya), [m.box((c[0] + o[0] * s_, 8.4, c[1] + o[1] * s_), (.2, 6, .2), C["steel"]) for s_ in (-4.7, 4.7)], m.beam(V(c[0] - o[0] * 4.7, 14, c[1] - o[1] * 4.7), V(c[0] + o[0] * 4.7, 14, c[1] + o[1] * 4.7), .12, .12, C["steel"]))
    e = np.array([101.0, 138]) / np.linalg.norm([101, 138]); ya = -np.arctan2(e[1], e[0])
    for k in range(4): c = np.array([-20.0, 112]) + e * k * 20.2 + np.array([-e[1], e[0]]) * 1.95; m.box((c[0], 8.4, c[1]), (19.4, 2.9, 2.9), hx("#dfe3e4"), yaw=ya, top=hx("#b3b9bc")); m.box((c[0], 9.8, c[1]), (18.6, .9, 2.96), hx("#2f3f4c"), yaw=ya); m.box((c[0], 8.9, c[1]), (19.4, .4, 2.98), hx("#e0b23a"), yaw=ya)          # 지나가는 수인선 열차
    # 고속도로 다리 두 줄
    for p, q in (((318, -18), (264, -172)), ((336, -30), (286, -174))): deck(m, p, q, 15, 8.0, 1.8, C["asphalt"], hx("#c5c3bb"), rail=hx("#d5d7d8")); [m.box((p[0] + (q[0] - p[0]) * t, -3, p[1] + (q[1] - p[1]) * t), (3, 9.4, 11), hx("#b9b7af"), yaw=1.2) for t in (.1, .32, .54, .76, .95)]
    for _ in range(150):
        x, z = rng.uniform(130, 330), rng.uniform(-60, 310)
        if not ch(x, z) and x > 230 and dE(x, z) < 60 and oval(80, 70, 262, 252, .13)(x, z) > 1: reeds(m, x, z, rng, n=6, y0=hf(x, z), h=2.0)
    row(m, (22, 8), (100, -52), 8, "ginkgot", 6.5, rng, 1.0)
    M.p, M.c, M.i = m.p, m.c, m.i


def ara_waterway(M, rng):
    """경인아라뱃길 정서진: 아라타워, 고리 모양 여객터미널(아라리움)과 비스듬히 솟은 지붕, 갑문, 계단 광장과 습지, 풍력발전기, 서쪽 갯벌."""
    m = Mesh(); Q = [(-415, -14), (-394, -16), (-366, 6), (-328, 31), (-291, 53), (-158, 9), (114, -84), (97, -130)]; LK = [(-217, -322), (-197, -207), (-454, -115), (-475, -94)]
    quay = lambda x: np.interp(x, [-300, -291, -158, 114, 130], [52, 53, 9, -84, -88]); coast = dist_line([(-414, 43), (-371, 78), (-295, 155), (-229, 218), (-97, 343), (-28, 413), (10, 470)]); land_ = in_poly([(-415, 20), (-291, 53), (-158, 9), (114, -84), (170, -100), (300, 60), (300, 520), (20, 480), (-28, 413), (-97, 343), (-229, 218), (-295, 155), (-371, 78)])
    P1 = in_poly([(-175, 150), (-150, 148), (-128, 170), (-118, 205), (-140, 232), (-168, 214), (-178, 180)]); P2 = in_poly([(-40, 196), (-4, 198), (22, 214), (10, 226), (-28, 220)])
    mound = lambda x, z: max(0.0, 1 - ((x + 7) / 46) ** 2 - ((z - 275) / 40) ** 2); WAT = hx("#4a8098"); T0 = 2.4
    def hf(x, z):
        if P1(x, z) or P2(x, z): return T0 - 1.3
        if land_(x, z): return T0 + 3.4 * mound(x, z)
        return 0.0
    def cf(x, z):
        if P1(x, z) or P2(x, z): return hx("#46707c")
        if not land_(x, z): return mix(hx("#7d7568"), hx("#91887a"), _soft(x, z, 14)) if z > 60 else WAT
        if coast(x, z) < 12: return C["asphalt"] if coast(x, z) > 4 else hx("#a8a498")
        if z < quay(x) + 78 or (x + 190) ** 2 + (z - 120) ** 2 < 62 ** 2: return mix(hx("#c6c2b9"), hx("#d3cfc6"), _soft(x, z, 12))
        return hx("#87955a") if _soft(x, z, 13) > .5 else hx("#6f9150")
    terrain(m, -330, -190, 190, 440, 5.0, hf, cf, oval(-70, 125, 262, 312, .13))
    for a, b in zip([(-300, 52)] + Q[4:7], Q[4:7] + [(150, -96)]): d = np.array(b, float) - a; c = (np.array(a) + b) / 2; m.box((c[0], -.6, c[1]), (np.linalg.norm(d), T0 + .7, 1.6), hx("#b3b1a9"), yaw=-np.arctan2(d[1], d[0]))            # 안벽
    # 아라타워: 낮은 운영센터 + 위가 넓은 전망 층(높이 약 76 m)
    flat_block(m, [(-43, 11), (-41, 38), (34, 15), (44, -5), (38, -25), (0, -16)], T0, 12, hx("#e8e6df"), hx("#c5c9c8"), 3, glass=hx("#7fa3b8"))
    for x in (-4.2, 4.2):
        for z in (-4.2, 4.2): m.box((8 + x, T0 + 12, z), (2.0, 46, 2.0), hx("#eceae4"))
    m.box((8, T0 + 12, 0), (7.2, 46, 7.2), hx("#86a9bd")); 
    for k in range(9): m.box((8, T0 + 16 + k * 5, 0), (9.6, .5, 9.6), hx("#dddad2"))
    for y, w, h, col in ((58, 15, 2, "#e8e6df"), (60, 21, 4.2, "#6d95ab"), (64.2, 23, 1.0, "#eceae4"), (65.2, 19, 4.0, "#6d95ab"), (69.2, 21, 1.2, "#eceae4"), (70.4, 9, 3.4, "#d5d3cb")): m.box((8, T0 + y, 0), (w, h, w), hx(col))
    m.cyl((8, 0), .25, .1, T0 + 73, T0 + 82, C["steel"], seg=6)
    # 아라리움: 고리 벽, 가운데 둥근 잔디, 서쪽으로 치솟는 세모 지붕
    cx, cz, n = -98, 34, 44; A = np.linspace(0, 2 * np.pi, n + 1); ring = lambda r, a, y: V(cx + r * 1.16 * np.cos(a), y, cz + r * np.sin(a)); top = lambda a: 9.5 + 5.0 * max(0, np.cos(a - np.pi * .97)) ** 2
    for a, b in zip(A, A[1:]):
        k = int(a / (2 * np.pi) * n); m.quad(ring(26, a, T0), ring(26, b, T0), ring(28.5, b, T0 + top(b)), ring(28.5, a, T0 + top(a)), hx("#d9dcda") if k % 2 else hx("#cfd3d1")); m.quad(ring(15.5, a, T0), ring(15.5, b, T0), ring(17, b, T0 + top(b) - 1), ring(17, a, T0 + top(a) - 1), hx("#7d9fb0") if k % 3 else hx("#dfe1de")); m.quad(ring(28.5, a, T0 + top(a)), ring(28.5, b, T0 + top(b)), ring(17, b, T0 + top(b) - 1), ring(17, a, T0 + top(a) - 1), hx("#e6e6e0"))
        m.quad(ring(26.2, a, T0 + 1), ring(26.2, b, T0 + 1), ring(26.6, b, T0 + 4.2), ring(26.6, a, T0 + 4.2), hx("#55748a")); m.tri(V(cx, T0 + .15, cz), ring(15.5, a, T0 + .15), ring(15.5, b, T0 + .15), hx("#6fa04f")); m.quad(ring(9, a, T0 + .2), ring(9, b, T0 + .2), ring(11, b, T0 + .2), ring(11, a, T0 + .2), hx("#c9805a"))
    tip = V(cx - 47, T0 + 31, cz + 3)
    for s in (-1, 1): p, q = ring(27, np.pi * .97 + s * .62, T0 + 9), ring(24, np.pi * .97 + s * 1.05, T0 + 10); m.tri(tip, p, q, hx("#d8dcdc")); m.beam(p, tip, .8, .8, hx("#f0f0ec")); m.beam(q, tip, .6, .6, hx("#f0f0ec"))
    p, q = ring(27, np.pi * .97 - .62, T0 + 9), ring(27, np.pi * .97 + .62, T0 + 9)
    for k in range(9): t0, t1 = k / 9, (k + 1) / 9; m.quad(p + (tip - p) * t0, q + (tip - q) * t0, q + (tip - q) * t1, p + (tip - p) * t1, hx("#c3cacb") if k % 2 else hx("#e2e5e3"))
    for s in (-.5, .5): m.beam(V(cx - 33, T0, cz + s * 16), tip + V(4, -4, 0), .55, .55, hx("#d5d8d6"))
    flat_block(m, [(-66, 18), (-60, 52), (-46, 44), (-44, 20)], T0, 8, hx("#dedbd2"), hx("#c3c7c5"), 2)
    # 계단 광장 · 노을종 · 태양광 주차장 · 풍력발전기
    for k in range(7):
        r = 22 + k * 5.2
        for a in np.linspace(.5, 2.6, 15): m.box((-172 - r * np.cos(a) * 1.0, T0, 150 - r * np.sin(a)), (.9, .3 + k * .35, r * .16), hx("#bab7ae") if k % 2 else hx("#d5d2c9"), yaw=-a)
    for k in range(20): a = np.pi * k / 19; b = np.pi * (k + 1) / 19; m.beam(V(-262 + 5.5 * np.cos(a), T0 + 8 + 5.6 * np.sin(a), 128), V(-262 + 5.5 * np.cos(b), T0 + 8 + 5.6 * np.sin(b), 128), 1.6 + .6 * np.sin(a), 1.3, hx("#e4e6e4")) if k < 19 else None
    for s in (-1, 1): m.beam(V(-262 + s * 5.5, T0 + 8, 128), V(-262 + s * 3.2, T0, 128), 1.4, 1.2, hx("#e4e6e4"))
    m.cyl((-262, 128), 1.5, .5, T0 + 6.6, T0 + 9.6, hx("#b08a3f"), seg=14)
    for i in range(3):
        for j in range(4): x, z = -46 + j * 21 + i * 4, 76 + i * 13; lot(m, rng, x - 9.4, z - 2.5, x + 9.4, z + 2.5, T0 + .06, "z", .7); m.box((x, T0 + 3.1, z), (19, .25, 6.4), hx("#2c3f52"), yaw=.0); [m.box((x + q, T0, z), (.25, 3.1, .25), C["steel"]) for q in (-8, 0, 8)]
    x, z = -57, 350; m.cyl((x, z), 2.0, 1.1, T0, T0 + 62, hx("#eceeed"), seg=16); m.box((x, T0 + 61.5, z + 1.5), (3, 3, 7.5), hx("#e4e6e5")); m.cyl((x, z + 5.6), 1.3, 1.3, T0 + 62, T0 + 64, hx("#dfe1e0"), seg=10)
    for k in range(3): a = .4 + k * 2.094; m.beam(V(x, T0 + 63, z + 5.8), V(x + 13 * np.cos(a), T0 + 63 + 13 * np.sin(a), z + 5.8), 2.2, .5, hx("#f2f3f2")); m.beam(V(x + 13 * np.cos(a), T0 + 63 + 13 * np.sin(a), z + 5.8), V(x + 27 * np.cos(a), T0 + 63 + 27 * np.sin(a), z + 5.8), 1.2, .35, hx("#f2f3f2"))
    ribbon(m, smooth_path([(-240, 170), (-150, 250), (-90, 262), (-40, 236), (30, 240), (90, 300), (60, 360), (-20, 330), (-80, 300)], 50), 3.2, T0 + .08, hx("#d5c7a5"), None, lambda x, z: 3.4 * mound(x, z))
    # 유람선과 작은 배
    def ship(t): 
        t.prism([(-27, -5), (18, -5), (27, 0), (18, 5), (-27, 5)], 0, 3.2, hx("#f4f4f1")); t.box((-3, 3.2, 0), (40, 2.8, 8.6), hx("#f7f7f4")); t.box((-3, 3.9, 0), (38.5, 1.4, 8.8), hx("#3f5f74")); t.box((-5, 6, 0), (32, 2.6, 7.6), hx("#f7f7f4")); t.box((-5, 6.7, 0), (30.5, 1.3, 7.8), hx("#3f5f74")); t.box((6, 8.6, 0), (8, 2.4, 5.4), hx("#f7f7f4")); t.box((-12, 8.6, 0), (3, 3.4, 3), hx("#c8412f")); t.box((0, .0, 0), (45, 1.0, 10.1), hx("#2c5fa8"))
    place(m, ship, -30, -52, .33, .1); place(m, lambda t: fishing_boat(t, 0, L=10, rnd=Rand(3), flags=False), 60, -98, .3, .1)
    row(m, (-250, 80), (-150, 58), 7, "oldpine", 6.5, rng, T0); row(m, (-284, 178), (-110, 340), 15, "zelkova", 6.5, rng, T0); row(m, (-40, 128), (70, 128), 8, "zelkova", 6.5, rng, T0)
    wood(m, rng, lambda x, z: land_(x, z) and not P1(x, z) and not P2(x, z) and z > 190 and coast(x, z) > 18 and mound(x, z) < .05, (-200, 190, 140, 420), 70, h=(5, 8.5), gap=6, hfun=hf, kinds=("zelkova", "oldpine", "cherry", "plane"))
    for _ in range(130):
        x, z = rng.uniform(-190, 40), rng.uniform(140, 240)
        if not P1(x, z) and not P2(x, z) and min(abs(x + 150) / 40 + abs(z - 185) / 55, abs(x + 8) / 45 + abs(z - 210) / 24) < 1.25: reeds(m, x, z, rng, n=6, y0=T0, h=1.9)
    M.p, M.c, M.i = m.p, m.c, m.i


def incheon_grand_park(M, rng):
    """인천대공원 호수: 실제 물가 윤곽 그대로. 북동쪽 나무섬, 분수 셋, 서쪽 나무 데크와 둥근 광장, 북쪽 장미원, 둘레 벚꽃길과 숲."""
    m = Mesh(); LK = [(-165, -62), (-176, -42), (-175, -16), (-121, 28), (-77, 64), (-49, 78), (-39, 82), (-14, 68), (24, 53), (61, 47), (151, 27), (159, 13), (161, -8), (160, -39), (158, -70), (144, -82), (131, -88), (-43, -84), (-146, -78)]
    LS = smooth_path(LK + [LK[0]], 90); lake = in_poly(LS); dl = dist_line(LS); isl = lambda x, z: max(0.0, 1 - ((x - 118) / 37) ** 2 - ((z + 50) / 23) ** 2); road = dist_line(smooth_path([(-250, -48), (-200, -52), (-170, -94), (-60, -104), (60, -104), (150, -108), (184, -70), (184, 10), (160, 46), (60, 72), (-20, 92), (-60, 104), (-130, 52), (-196, -10), (-206, -44)], 80))
    def hf(x, z): return -.9 if lake(x, z) and isl(x, z) < .04 else .35 + 1.6 * isl(x, z) if isl(x, z) >= .04 else float(np.clip((z - 98) * .16, 0, 7)) * (x > -30) + float(np.clip((-128 - z) * .10, 0, 5)) * (x > -60)
    def cf(x, z):
        if lake(x, z) and isl(x, z) < .04: return hx("#47808f")
        if road(x, z) < 4.6: return hx("#b9a99a")
        if (x + 219) ** 2 + (z + 45) ** 2 < 19 ** 2: return hx("#cbb7a2")
        if -232 < x < -140 and 24 < z < 118 and abs((x + 190) * .62 - (z - 66) * .78) < 17: return hx("#a9aaa4")
        return mix(hx("#5f8f42"), hx("#4c7a37"), _soft(x, z, 15))
    terrain(m, -270, -230, 250, 180, 4.5, hf, cf, oval(-8, -24, 250, 196, .14))
    for a, b in zip(LS, LS[1:]):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L = float(np.hypot(b[0] - a[0], b[1] - a[1])); m.box((c[0], -1.2, c[1]), (L + .3, 1.65, 1.0), hx("#8f8a7d"), yaw=-np.arctan2(b[1] - a[1], b[0] - a[0]))
    for (x, z, r, h) in ((28, -34, 7, 13), (-60, -2, 4.5, 6), (-14, -22, 3.5, 5)):                                                  # 분수
        m.cyl((x, z), .6, .16, -.9, h, hx("#e3eef2"), seg=8)
        for k in range(12): a = k * .5236; m.beam(V(x, h * .55, z), V(x + r * .6 * np.cos(a), h * .5, z + r * .6 * np.sin(a)), .22, .16, hx("#dce9ee")); m.beam(V(x + r * .6 * np.cos(a), h * .5, z + r * .6 * np.sin(a)), V(x + r * np.cos(a), -.8, z + r * np.sin(a)), .16, .3, hx("#dce9ee"))
    # 서쪽·남쪽 물가 나무 데크
    WOOD = hx("#a07850"); D = [(-158, -66), (-168, -40), (-166, -16), (-114, 26), (-72, 58), (-44, 72)]
    for a, b in zip(D, D[1:]): deck(m, a, b, 4.2, .75, .25, WOOD, hx("#7d5b3a"), rail=hx("#8a6844"))
    for (x, z, w, d) in ((-150, -20, 13, 9), (-60, 58, 12, 10), (146, -20, 9, 26)): m.box((x, .4, z), (w, .35, d), WOOD, top=hx("#b08a5e")); m.box((x, .75, z), (w * .5, 2.7, d * .5), hx("#8a6844")) if w < 1 else None
    for z in (-30, -10): m.box((146, 3.4, z), (7, .25, 7), hx("#7d5b3a")); [m.box((146 + p, .7, z + q), (.25, 2.7, .25), hx("#7d5b3a")) for p in (-3, 3) for q in (-3, 3)]
    for k in range(6): place(m, lambda t: (t.prism([(-2.4, -.8), (1.6, -.8), (2.6, 0), (1.6, .8), (-2.4, .8)], 0, .6, hx(("#f2f2ee", "#f0c23c", "#e05a4a")[k % 3])), t.cyl((1.4, 0), .3, .25, .6, 1.9, hx("#f4f4f0"), seg=8)), -96 + k * 26, -40 + (k * 37) % 46, k, -.85)              # 오리배
    # 서쪽 둥근 광장, 북쪽 장미원과 온실, 어울큰마당(넓은 바닥), 환경미래관
    for r, c_ in ((14, "#d8c8b4"), (9.5, "#b98f72"), (5, "#dcd6ca")): fan(m, -219, -45, r, r, .42 + (14 - r) * .006, hx(c_)); 
    for a in np.linspace(0, 6.28, 14, endpoint=False): m.cyl((-219 + 11.8 * np.cos(a), -45 + 11.8 * np.sin(a)), .3, .3, .4, 3.2, hx("#dcd6ca"), seg=8)
    rect(m, -161, -203, -97, -141, .42, hx("#c79f84"), hx("#bd9478"))
    for i in range(4):
        for j in range(4):
            x, z = -153 + i * 16, -195 + j * 15.4
            if 0 < i < 3 and 0 < j < 3: continue
            m.box((x, .4, z), (12, .35, 11.4), hx("#6f9150")); [bush_mark(m, x + p, .7, z + q, .95, "azalea") for p in (-4, 0, 4) for q in (-3.6, 0, 3.6)]
    fan(m, -129, -172, 11, 11, .5, hx("#ddd3c4")); fan(m, -129, -172, 6, 6, .75, C["water"]); m.cyl((-129, -172), 6.4, 6.4, .4, .95, hx("#c9c4b9"), seg=24, cap=False); m.cyl((-129, -172), .5, .15, .5, 5, hx("#e3eef2"), seg=8)
    for a in np.linspace(0, 6.28, 20, endpoint=False): bush_mark(m, -129 + 13 * np.cos(a), .4, -172 + 13 * np.sin(a), .9, "azalea")
    m.box((-70, .4, -155), (42, 5.2, 13), hx("#dfe9e8"), top=hx("#b9d3d4")); m.quad(V(-91, 5.6, -148.4), V(-49, 5.6, -148.4), V(-49, 8.4, -155), V(-91, 8.4, -155), hx("#bcd6d8")); m.quad(V(-49, 5.6, -161.6), V(-91, 5.6, -161.6), V(-91, 8.4, -155), V(-49, 8.4, -155), hx("#a9c8cb")); place(m, lambda t: (t.box((0, .4, 0), (15, 6, 15), hx("#cfe0e0")), t.cyl((0, 0), 10, .4, 6.4, 11, hx("#b5cfd2"), seg=4)), -28, -156, .7)
    flat_block(m, [(44, 106), (82, 92), (88, 106), (68, 115), (75, 134), (57, 141)], 1.2, 9, hx("#c9b89a"), C["green"], 2); place(m, lambda t: t.box((0, 10.2, 0), (15, .4, 11), hx("#2f4a63")), 70, 104, .35)
    # 숲과 벚꽃길
    free = lambda x, z: not lake(x, z) and road(x, z) > 6.5 and dl(x, z) > 5 and not (-170 < x < -10 and -212 < z < -136) and (x + 219) ** 2 + (z + 45) ** 2 > 22 ** 2 and not (-238 < x < -134 and 18 < z < 124 and abs((x + 190) * .62 - (z - 66) * .78) < 20) and not (38 < x < 94 and 86 < z < 146) and oval(-8, -24, 250, 196, .14)(x, z) > .35
    wood(m, rng, free, (-262, -222, 246, 172), 430, h=(7.5, 12.5), gap=5.4, hfun=hf, kinds=("zelkova", "zelkova", "plane", "oldpine", "cherry", "pine"))
    for k, (a, b) in enumerate(zip(LS[::2], LS[2::2])):
        c = np.array(a); g = np.array([-6.0, -9.0]); d = c - g; d = d / np.linalg.norm(d); p = c + d * 8.5
        if free(*p) or dl(*p) > 5 and road(*p) > 5: tree_mark(m, float(p[0]), .35, float(p[1]), float(rng.uniform(6, 7.6)), "blossom" if k % 4 else "zelkova")
    wood(m, rng, lambda x, z: isl(x, z) > .12, (80, -76, 158, -26), 15, h=(6, 9), gap=5.5, hfun=hf, kinds=("zelkova", "plane", "oldpine"))
    M.p, M.c, M.i = m.p, m.c, m.i


SITES = {"incheon-city-hall": incheon_city_hall, "hwadojin": hwadojin, "yeongjongjin": yeongjongjin, "sorae-port": sorae_port, "ara-waterway": ara_waterway, "incheon-grand-park": incheon_grand_park}
if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for k in sys.argv[1:] or SITES:
        m = Mesh(); SITES[k](m, np.random.default_rng(20261223)); f = {"hwadojin": "hwadojin-site"}.get(k, k); save_small(m, f"{root}/{k}/{f}.glb", k)
