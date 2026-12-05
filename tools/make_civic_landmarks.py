"""2026-12-05 에 추가한 '오늘의 인천' 랜드마크 6곳의 단순한 3D 모델을 코드로 만듭니다. (AI 생성 아님)

문학경기장 · 인천시청 · 인천대공원 · 소래포구 · 인천항 갑문 · 경인아라뱃길(정서진)
알아볼 수 있을 만큼만 단순하게 만들었고, 치수와 배치는 공개 자료를 보고 잡은 어림값입니다.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽. 원점은 랜드마크 가운데입니다.
사용: python tools/make_civic_landmarks.py               → 6곳 모두 assets/<id>/<id>.glb 로 저장
      python tools/make_civic_landmarks.py munhak-stadium → 한 곳만
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, ground, blob, tree, ribbon, smooth_path, mix
from hanok import H, V, place, hall, bench, flowers, willow, reeds

C = {k: hexcol(v) for k, v in dict(
    grass="#7fae58", grass2="#6c9c4b", edge="#8d9a6a", pave="#c9c2b2", pave2="#b9b2a2", plaza="#d6d0c4", plaza2="#c4beb2",
    concrete="#b8b4ac", concrete2="#9e9a92", concrete3="#cfccc5", asphalt="#6b6f73", white="#f4f5f2", glass="#7fb0c8", glass2="#5f93ad",
    water="#4f8fb5", water2="#6aa6c8", sea="#4a86ad", mud="#8a7a62", mud2="#a08f72", steel="#5b6670", red="#c8463a", track="#b9573f",
    pitch="#5aa046", pitch2="#4e9440", line="#f4f4ee", seatA="#2f6fb3", seatB="#3f86c9", seatC="#e0a33a", roof="#f2f4f4", roof2="#e2e8ea",
    cable="#9aa4aa", yellow="#f2c23a", navy="#23385c", orange="#e0783a", hull="#f1f1ec", hull2="#3a6ea8", rust="#a5533a").items()}
SHRUB = ["#4f8f4a", "#5ea64c", "#6aa84f"]


def shrubs(m, rng, n, rmin, rmax, avoid=lambda x, z: False, hfun=None, ax=1.0, az=1.0):
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi); r = rng.uniform(rmin, rmax); x, z = r * np.cos(a) * ax, r * np.sin(a) * az
        if avoid(x, z): continue
        blob(m, x, (hfun(x, z) if hfun else 0) + 0.45, z, rng.uniform(0.8, 1.4), hexcol(SHRUB[rng.integers(0, 3)]), seg=6)


def flagpole(m, x, z, h=10.0, col=None, y0=0.0, w=2.6):
    m.cyl((x, z), 0.1, 0.07, y0, y0 + h, hexcol("#d9dcdf"), seg=6)
    m.quad(V(x, y0 + h - 0.2, z), V(x + w, y0 + h - 0.5, z + 0.2), V(x + w, y0 + h - 2.1, z + 0.2), V(x, y0 + h - 1.8, z), col or C["red"])


def lamp(m, x, z, h=5.0):
    m.cyl((x, z), 0.1, 0.08, 0, h, hexcol("#3d4448"), seg=6); m.box((x, h, z), (0.6, 0.22, 0.6), hexcol("#f4ecd0"))


def stad(R, L, na=20, ns=8):
    """육상 트랙 모양(긴 쪽이 남북 z). 반지름 R, 곧은 부분 절반 길이 L. 링마다 점 개수가 같아 위아래를 바로 이을 수 있음."""
    pts = []
    for k in range(ns): pts.append((R, L - 2 * L * k / ns))
    for k in range(na): a = np.pi * k / na; pts.append((R * np.cos(a), -L - R * np.sin(a)))
    for k in range(ns): pts.append((-R, -L + 2 * L * k / ns))
    for k in range(na): a = np.pi + np.pi * k / na; pts.append((R * np.cos(a), L - R * np.sin(a)))
    return pts


def band(m, ra, ya, rb, yb, L, col, cols=None, na=24, ns=12, Lb=None):
    """두 링 사이의 띠. L 은 안쪽 링, Lb 는 바깥 링의 곧은 부분 절반 길이 (없으면 L)."""
    A = stad(ra, L, na, ns); B = stad(rb, L if Lb is None else Lb, na, ns); n = len(A)
    for j in range(n):
        k = (j + 1) % n; c = cols(j) if cols else col
        m.quad(V(A[j][0], ya, A[j][1]), V(A[k][0], ya, A[k][1]), V(B[k][0], yb, B[k][1]), V(B[j][0], yb, B[j][1]), c)


# ── 인천문학경기장: 트랙을 품은 큰 그릇 + 돛처럼 부푼 흰 막 지붕과 돛대 ─────────────
def munhak_stadium(m, rng):
    L = 42.0
    def gcol(x, z, t):
        c = mix(C["plaza"], C["plaza2"], 0.5 + 0.5 * np.sin(x * 0.08 + z * 0.06))
        if t > 0.78: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.1 + z * 0.1))
        return mix(c, C["edge"], max(0, t - 0.9) / 0.1)
    ground(m, lambda th: 1.0 / np.sqrt((np.cos(th) / 165) ** 2 + (np.sin(th) / 175) ** 2), C["plaza"], C["edge"], rings=8, seg=72, colfun=gcol, drop=0.4)
    # 경기장 바닥: 축구장 + 트랙
    for k in range(10):
        z0 = -52.5 + 10.5 * k
        m.box((0, 0.05, z0 + 5.25), (68, 0.06, 10.5), C["pitch"] if k % 2 else C["pitch2"])
    for (x, z, w, d) in [(0, -52.5, 68, 0.25), (0, 52.5, 68, 0.25), (-34, 0, 0.25, 105), (34, 0, 0.25, 105), (0, 0, 68, 0.25)]:
        m.box((x, 0.11, z), (w, 0.02, d), C["line"])
    m.cyl((0, 0), 9.15, 9.15, 0.11, 0.13, C["line"], seg=32, cap=False)
    for s in (-1, 1):
        for (x, z, w, d) in [(0, s * 36, 40.3, 0.25), (-20.15, s * 44.25, 0.25, 16.5), (20.15, s * 44.25, 0.25, 16.5)]:
            m.box((x, 0.11, z), (w, 0.02, d), C["line"])
        for x in (-3.66, 3.66): m.box((x, 0.1, s * 53.5), (0.15, 2.44, 0.15), C["white"])
        m.box((0, 2.44, s * 53.5), (7.5, 0.15, 0.15), C["white"])
    band(m, 36.5, 0.04, 36.6, 0.04, L, C["pitch2"])
    band(m, 36.5, 0.04, 47.0, 0.04, L, C["track"])
    for r in np.arange(37.7, 47, 1.22): band(m, r, 0.06, r + 0.08, 0.06, L, C["line"])
    m.box((0, 0.03, 0), (73, 0.02, 10), C["pitch2"])
    # 관중석: 아래층과 위층, 계단처럼 한 줄씩. 바깥으로 갈수록 둥글게 (지도 윤곽: 약 250 × 258 m)
    R_OUT = 114.0
    def LL(r): return max(6.0, 42.0 - (r - 47.0) / (R_OUT - 47.0) * 36.0)
    def seat(j, base): return C["concrete3"] if j % 6 == 0 else base
    def ring(ra, ya, rb, yb, col=None, cols=None): band(m, ra, ya, rb, yb, LL(ra), col, cols=cols, Lb=LL(rb))
    r, y = 48.0, 1.2
    ring(47.0, 0.04, 48.0, 1.2, C["concrete2"])
    for k in range(10):
        ring(r, y, r, y + 0.9, C["concrete"])
        ring(r, y + 0.9, r + 2.2, y + 0.9, cols=lambda j: seat(j, C["seatA"] if (j // 6) % 2 else C["seatB"]))
        r += 2.2; y += 0.9
    ring(r, y, r + 4.0, y, C["concrete3"])                                            # 가운데 통로
    ring(r + 4.0, y, r + 4.0, y + 2.4, C["concrete2"]); r += 4.0; y += 2.4
    for k in range(18):
        ring(r, y, r, y + 1.1, C["concrete"])
        ring(r, y + 1.1, r + 2.1, y + 1.1, cols=lambda j: seat(j, C["seatC"] if (j // 6) % 3 == 0 else C["seatB"]))
        r += 2.1; y += 1.1
    Y_TOP = y + 1.5
    ring(r, y, R_OUT, Y_TOP, C["concrete3"])
    # 바깥벽: 기둥 사이로 유리
    P = stad(R_OUT, LL(R_OUT), 24, 12); n = len(P)
    for j in range(n):
        k = (j + 1) % n; a, b = P[j], P[k]
        col = C["glass2"] if j % 2 else C["glass"]
        m.quad(V(a[0], 0, a[1]), V(b[0], 0, b[1]), V(b[0], Y_TOP, b[1]), V(a[0], Y_TOP, a[1]), C["concrete3"] if j % 9 == 0 else col)
        m.beam((a[0], 0, a[1]), (a[0], Y_TOP + 0.5, a[1]), 1.0, 1.0, C["white"])
    for k in range(3):
        ring(R_OUT - 0.2, 6 + k * 8.5, R_OUT + 1.2, 6 + k * 8.5, C["white"])
    # 막 지붕: 돛처럼 볼록한 흰 천 조각을 돌아가며 얹음
    Rin, Rmid, Rroof = R_OUT - 42, R_OUT - 18, R_OUT + 9
    Yin, Ymid, Yout = Y_TOP + 13, Y_TOP + 9, Y_TOP + 5
    A, M_, B = stad(Rin, LL(Rin), 24, 12), stad(Rmid, LL(Rmid), 24, 12), stad(Rroof, LL(Rroof), 24, 12)
    for j in range(n):
        k = (j + 1) % n; sag = -1.6 if j % 2 else 1.4; c = C["roof"] if j % 2 else C["roof2"]
        mid = V((M_[j][0] + M_[k][0]) / 2, Ymid + sag, (M_[j][1] + M_[k][1]) / 2)
        quads = [(V(A[j][0], Yin, A[j][1]), V(A[k][0], Yin, A[k][1]), V(M_[k][0], Ymid, M_[k][1]), V(M_[j][0], Ymid, M_[j][1])),
                 (V(M_[j][0], Ymid, M_[j][1]), V(M_[k][0], Ymid, M_[k][1]), V(B[k][0], Yout, B[k][1]), V(B[j][0], Yout, B[j][1]))]
        for q in quads:
            m.tri(q[0], q[1], mid, c); m.tri(q[1], q[2], mid, c); m.tri(q[2], q[3], mid, c); m.tri(q[3], q[0], mid, c)
        if j % 3 == 0:
            m.beam((A[j][0], Yin, A[j][1]), (M_[j][0], Ymid, M_[j][1]), 0.6, 0.6, C["cable"])
            m.beam((M_[j][0], Ymid, M_[j][1]), (B[j][0], Yout, B[j][1]), 0.6, 0.6, C["cable"])
    band(m, Rin - 0.4, Yin - 0.5, Rin + 0.4, Yin + 0.3, LL(Rin), C["steel"])
    # 돛대 24개: 바깥으로 살짝 기운 기둥에서 지붕 안쪽 끝으로 줄을 당김
    for j in range(0, n, 3):
        a = P[j]; d = np.array(a) / max(np.hypot(*a), 1e-6)
        foot = (a[0] + d[0] * 6, a[1] + d[1] * 6); top = (a[0] + d[0] * 12, Y_TOP + 30, a[1] + d[1] * 12)
        m.beam((foot[0], 0, foot[1]), top, 1.4, 1.4, C["white"])
        m.cyl((top[0], top[2]), 0.9, 0.2, top[1], top[1] + 3, C["red"], seg=6)
        for dj in (-1, 0, 1):
            q = A[(j + dj) % n]; m.beam(top, (q[0], Yin, q[1]), 0.25, 0.25, C["cable"])
        q = B[j]; m.beam(top, (q[0], Yout, q[1]), 0.25, 0.25, C["cable"])
    # 광장: 나무, 가로등, 깃발
    for k in range(40):
        a = 2 * np.pi * k / 40 + 0.03; x, z = 152 * np.cos(a), 162 * np.sin(a)
        if abs(x) < 14 and z > 0: continue
        tree(m, x, z, rng, kind=["round", "dark", "cherry" if k % 5 == 0 else "round"][k % 3], h=rng.uniform(7, 9))
    for k in range(16):
        a = 2 * np.pi * k / 16; lamp(m, 140 * np.cos(a), 148 * np.sin(a), 6)
    for k, x in enumerate(np.linspace(-24, 24, 7)):
        flagpole(m, x, 142, h=11, col=hexcol(["#c8463a", "#2f6fb3", "#f2c23a", "#3f9a4a", "#2f6fb3", "#c8463a", "#f2c23a"][k]))
    ribbon(m, [(0, 136), (0, 175)], 14, 0.05, C["plaza2"])


# ── 인천시청: 5층 네모난 본관(가운데 안마당) + 담장을 허물고 만든 잔디 광장(인천애뜰) ──────
def city_hall(m, rng, floors=5, W=82.0, T=15.0, FH=4.0):
    """본관: 1985년 준공, 지상 5층, 높이 약 20 m (OpenStreetMap 윤곽 약 82 × 81 m). 원점은 본관 가운데, 앞(정문)은 남쪽."""
    def gcol(x, z, t):
        c = mix(C["plaza"], C["plaza2"], 0.5 + 0.5 * np.sin(x * 0.2 + z * 0.15))
        return mix(c, C["edge"], max(0, t - 0.88) / 0.12)
    ground(m, lambda th: 1.0 / np.sqrt((np.cos(th) / 100) ** 2 + (np.sin(th) / 125) ** 2), C["plaza"], C["edge"], rings=8, seg=64, colfun=gcol, drop=0.3)
    Ht = floors * FH; h = W / 2
    WALL, WALL2, WIN, ROOFC = hexcol("#ebe6dc"), hexcol("#d3cdc0"), hexcol("#6f97ab"), hexcol("#b9b4aa")
    wings = [((0, -h + T / 2), (W, T)), ((0, h - T / 2), (W, T)), ((-h + T / 2, 0), (T, W - 2 * T)), ((h - T / 2, 0), (T, W - 2 * T))]
    for (cx, cz), (w, d) in wings:
        m.box((cx, 0, cz), (w, Ht, d), WALL, top=ROOFC)
    for f in range(floors):                                                        # 층마다 창문 띠 (바깥 네 면)
        y = f * FH + 1.2
        for s in (1, -1):
            m.box((0, y, s * (h + 0.03)), (W - 3, 1.8, 0.04), WIN)
            m.box((s * (h + 0.03), y, 0), (0.04, 1.8, W - 3), WIN)
            m.box((0, y, s * (h - T - 0.03)), (W - 2 * T - 2, 1.8, 0.04), WIN)    # 안마당 쪽
            m.box((s * (h - T - 0.03), y, 0), (0.04, 1.8, W - 2 * T - 2), WIN)
    for x in np.arange(-h + 3, h - 2, 3.5):                                        # 앞면 세로 기둥 줄
        m.box((x, 0.6, h + 0.06), (0.5, Ht - 0.6, 0.25), WALL2)
    for (cx, cz), (w, d) in wings: m.box((cx, Ht - 0.2, cz), (w + 1.2, 0.8, d + 1.2), WALL2)   # 옥상 처마
    m.box((0, 0, h + 3.5), (30, FH * 1.5, 7), WALL2)                                  # 가운데 현관
    m.box((0, 0.2, h + 7.05), (16, FH * 1.15, 0.1), hexcol("#4f7d93"))
    m.box((0, FH * 1.5, h + 3.5), (34, 0.5, 9), hexcol("#c9c4b9"))
    m.box((0, Ht - 3.0, h + 0.1), (14, 1.8, 0.1), hexcol("#2f5f8a"))                # 이름판 자리
    for k in range(6):                                                              # 안마당 나무
        tree(m, -18 + k * 7.2, -6 + (k % 2) * 10, rng, kind="round", h=rng.uniform(6, 8))
    m.box((-h - 14, 0, -20), (24, 16, 34), hexcol("#e3ded3"), top=ROOFC)              # 옆 민원동
    for f in range(4): m.box((-h - 14, f * 4 + 1.2, -2.97), (21, 1.6, 0.05), WIN)
    # 인천애뜰: 잔디마당 + 바닥분수 + 둘레 나무 + 길
    for k, x0 in enumerate(np.arange(-48, 48, 8.0)):
        for j, z0 in enumerate(np.arange(54, 102, 8.0)):
            if abs(x0 + 4) < 4: continue
            m.box((x0 + 4, 0.0, z0 + 4), (8.02, 0.08, 8.02), C["grass"] if (k + j) % 2 else C["grass2"])
    for x in np.arange(-10, 10.1, 2.5):
        for z in np.arange(106, 116.1, 2.5):
            m.cyl((x, z), 0.18, 0.05, 0.02, 1.6 + 0.8 * np.sin(x + z), hexcol("#e6f2f6"), seg=5)
    m.box((0, 0.02, 111), (24, 0.03, 13), hexcol("#a9b7bd"))
    for z in np.arange(56, 102, 8):
        for s in (-1, 1): tree(m, s * 54, z, rng, kind="round", h=rng.uniform(7, 9))
    for x in np.arange(-44, 45, 11):
        tree(m, x, 104, rng, kind="dark" if int(x) % 2 else "round", h=rng.uniform(6.5, 8))
    ribbon(m, [(0, 48), (0, 124)], 6, 0.03, C["plaza2"])
    for s in (-1, 1):
        for z in (60, 78, 94): bench(m, s * 8.5, z, s * np.pi / 2)
    for k, x in enumerate((-7, 0, 7)):
        flagpole(m, x, 52, h=13, col=hexcol(["#2f6fb3", "#f4f5f2", "#3f9a4a"][k]))
    for k in range(10):
        a = rng.uniform(0, 2 * np.pi); flowers(m, 30 * np.cos(a), 78 + 18 * np.sin(a), rng, n=6, spread=1.0)
    shrubs(m, rng, 18, 72, 98, avoid=lambda x, z: (abs(x) < 12 and z > 0) or (abs(x) < 50 and abs(z) < 50))


# ── 인천대공원: 관모산 아래 호수와 분수, 벚꽃길, 정자 ─────────────────────────
def grand_park(m, rng):
    LX, LZ, LA, LB = 8.0, 6.0, 46.0, 28.0
    def hill(x, z):
        h = max(0.0, (-55 - z) * 0.55) * (1 + 0.15 * np.sin(x * 0.05))
        d = ((x - LX) / LA) ** 2 + ((z - LZ) / LB) ** 2
        if d < 1.0: h -= 1.6 * (1 - d) ** 0.4
        return h
    def gcol(x, z, t):
        d = ((x - LX) / LA) ** 2 + ((z - LZ) / LB) ** 2
        if d < 1.08: c = mix(C["mud2"], C["mud"], 0.4)
        elif z < -60: c = mix(hexcol("#3f7d3e"), hexcol("#5b9a4a"), 0.5 + 0.5 * np.sin(x * 0.07 + z * 0.09))
        else: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.12 + z * 0.1))
        if z > 88 and abs(x) < 22: c = mix(C["plaza"], C["plaza2"], 0.5 + 0.5 * np.sin(x))
        return mix(c, C["edge"], max(0, t - 0.88) / 0.12)
    ground(m, lambda th: 120 + 5 * np.sin(3 * th) + 3 * np.sin(5 * th + 1), C["grass"], C["edge"], rings=12, seg=72, hfun=hill, colfun=gcol, drop=0.4)
    th = np.linspace(0, 2 * np.pi, 49)                                             # 호수 물
    ring = [(LX + LA * 0.97 * np.cos(t), LZ + LB * 0.97 * np.sin(t)) for t in th[:-1]]
    for j in range(len(ring)):
        a, b = ring[j], ring[(j + 1) % len(ring)]
        m.tri(V(LX, -0.6, LZ), V(b[0], -0.6, b[1]), V(a[0], -0.6, a[1]), C["water"] if j % 2 else C["water2"])
    m.cyl((LX, LZ), 1.2, 0.3, -0.6, 14.0, hexcol("#eaf4f8"), seg=8)                 # 분수
    m.cyl((LX, LZ), 6.0, 1.0, -0.6, 4.0, hexcol("#d9ecf3"), seg=12)
    for k in range(8):
        a = 2 * np.pi * k / 8; m.beam((LX, 3, LZ), (LX + 9 * np.cos(a), -0.4, LZ + 9 * np.sin(a)), 0.35, 0.35, hexcol("#e6f2f6"))
    blob(m, LX - 26, -0.2, LZ + 8, 5.5, C["grass2"], seg=8)                          # 작은 섬과 버드나무
    willow(m, LX - 26, LZ + 8, rng, h=7.5, y0=0.4)
    bx = LX + 30                                                                    # 나무 다리
    for k in range(9):
        a0, a1 = np.pi * k / 9, np.pi * (k + 1) / 9
        z0, z1 = LZ - 16 * np.cos(a0), LZ - 16 * np.cos(a1); y0, y1 = 1.2 * np.sin(a0), 1.2 * np.sin(a1)
        m.quad(V(bx - 1.4, y0, z0), V(bx - 1.4, y1, z1), V(bx + 1.4, y1, z1), V(bx + 1.4, y0, z0), hexcol("#a8794e"))
        for s in (-1.4, 1.4): m.beam((bx + s, y0 + 0.9, z0), (bx + s, y1 + 0.9, z1), 0.08, 0.08, H["wood2"])
    place(m, lambda t: hall(t, nx=1, nz=1, kan=3.2, Hc=2.8, FY=0.5, dan=True, open_=True, rise=1.2, top=1.0, E=1.2), LX - 30, LZ - 30, 0.4)   # 정자
    # 벚꽃길: 정문에서 호수를 돌아 숲으로
    path = smooth_path([(0, 118), (0, 92), (-20, 60), (-52, 30), (-60, -10), (-40, -48), (-5, -62)], n=40)
    ribbon(m, path, 6.0, 0.06, C["pave"], hfun=hill)
    P = np.array(path)
    for k in range(1, len(P) - 1, 2):
        d = P[k + 1] - P[k - 1]; d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        for s in (-1, 1):
            x, z = P[k] + nrm * s * 6.5
            tree(m, x, z, rng, kind="cherry", h=rng.uniform(6, 7.5), y0=hill(x, z) - 0.1)
    ribbon(m, smooth_path([(14, 92), (40, 60), (62, 20), (60, -20)], n=20), 4.0, 0.06, C["pave"], hfun=hill)
    # 정문 광장
    for s in (-1, 1):
        m.box((s * 11, 0, 102), (3.0, 7.0, 3.0), hexcol("#c9c2b2"))
        m.box((s * 11, 7.0, 102), (3.6, 0.6, 3.6), hexcol("#7a8d5a"))
    m.box((0, 5.5, 102), (19, 1.6, 0.6), hexcol("#3f7d3e"))
    for k in range(8):
        flowers(m, rng.uniform(-18, 18), rng.uniform(90, 112), rng, n=8, spread=1.4)
    for s in (-1, 1):
        for z in (75, 50): bench(m, s * 10 + (-20 if z == 50 else 0), z, 0.0)
    # 잔디광장과 큰 나무들, 뒤쪽 산(관모산) 숲
    for x, z in [(55, 55), (70, 30), (-80, 40), (-85, 70), (75, 80), (-30, 95), (40, 98)]:
        tree(m, x, z, rng, kind=["round", "dark"][int(x) % 2], h=rng.uniform(8, 11), y0=hill(x, z))
    for _ in range(70):
        x = rng.uniform(-115, 115); z = rng.uniform(-120, -58)
        if x * x + z * z > 118 ** 2: continue
        tree(m, x, z, rng, kind=["dark", "round", "korpine"][rng.integers(0, 3)], h=rng.uniform(7, 10), y0=hill(x, z) - 0.3)
    shrubs(m, rng, 30, 60, 112, avoid=lambda x, z: z < -55 or (abs(x) < 25 and z > 80), hfun=hill)
    for k in range(10):
        a = rng.uniform(0, 2 * np.pi); x, z = LX + LA * 1.05 * np.cos(a), LZ + LB * 1.05 * np.sin(a)
        reeds(m, x, z, rng, n=6, y0=hill(x, z))


# ── 소래포구: 갯골에 기대 선 고깃배, 협궤 철교, 어시장 ────────────────────────────
def sorae_port(m, rng):
    def zc(x): return 3.0 * np.sin(x / 28.0)
    def hill(x, z):
        d = abs(z - zc(x))
        if d < 12: return -3.0
        if d < 44: return -3.0 + 3.0 * ((d - 12) / 32) ** 1.3
        return 0.0
    def gcol(x, z, t):
        d = abs(z - zc(x))
        if d < 44: c = mix(C["mud"], C["mud2"], 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.5))
        elif z < 0: c = mix(C["plaza"], C["plaza2"], 0.5 + 0.5 * np.sin(x * 0.2))
        else: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.2 + z * 0.3))
        return mix(c, C["edge"], max(0, t - 0.9) / 0.1)
    ground(m, lambda th: 1.0 / np.sqrt((np.cos(th) / 120) ** 2 + (np.sin(th) / 110) ** 2), C["plaza"], C["edge"], rings=16, seg=72, hfun=hill, colfun=gcol, drop=0.3)
    xs = np.linspace(-112, 112, 40)
    ribbon(m, [(x, zc(x)) for x in xs], 21, -2.6, C["water"], C["water2"])            # 물이 빠진 갯골의 물길
    for s in (-1, 1):                                                                  # 돌 호안
        for x in np.arange(-110, 111, 2.2):
            z = zc(x) + s * 45
            m.box((x, -0.6, z), (2.1, 0.9, 1.2), [C["concrete"], C["concrete2"], C["concrete3"]][rng.integers(0, 3)])
    # 고깃배: 갯벌에 기대 앉은 배와 물에 뜬 배, 깃발
    def boat(x, z, yaw, tilt, L=13.0, col=None, y0=-2.6):
        def b(t):
            t.prism([(-L / 2, 0), (-L / 2 + 1, -1.9), (L / 2 - 2.5, -1.9), (L / 2, 0), (L / 2 - 2.5, 1.9), (-L / 2 + 1, 1.9)], 0, 1.6, C["hull"], top=hexcol("#d9d4c6"))
            t.box((0, 0.3, 0), (L - 2, 0.35, 3.9), col or C["hull2"])
            t.box((-L / 2 + 3.2, 1.6, 0), (3.2, 2.2, 2.6), C["white"], top=col or C["hull2"])
            t.box((-L / 2 + 3.2, 2.6, 1.31), (2.4, 0.6, 0.02), C["glass"])
            t.cyl((L / 2 - 4, 0), 0.08, 0.06, 1.6, 7.5, hexcol("#d9dcdf"), seg=5)
            for k, c in enumerate(("#c8463a", "#f2c23a", "#2f6fb3")):
                t.quad(V(L / 2 - 4, 7.3 - k * 1.3, 0), V(L / 2 - 1.8, 7.0 - k * 1.3, 0), V(L / 2 - 1.8, 6.1 - k * 1.3, 0), V(L / 2 - 4, 6.4 - k * 1.3, 0), hexcol(c))
        def tilted(t):
            sub = Mesh(); b(sub)
            co, si = np.cos(tilt), np.sin(tilt)                                   # 배 길이 축(x)을 중심으로 기울임
            for i in range(0, len(sub.p), 3):
                q = [np.array([p[0], p[1] * co - p[2] * si, p[1] * si + p[2] * co]) for p in sub.p[i:i + 3]]
                t.tri(q[0], q[1], q[2], sub.c[i])
        place(m, tilted, x, z, yaw, y=y0)
    cols = [hexcol(c) for c in ("#2f6fb3", "#3f9a4a", "#c8463a", "#2f6fb3", "#e0783a", "#23385c")]
    spots = [(-90, -20, 0.1, 0.15), (-70, -23, -0.05, 0.18), (-52, 18, 3.1, -0.16), (-30, -1, 0.0, 0.0), (-12, 20, 3.2, -0.17),
             (8, -21, 0.05, 0.16), (60, 22, 3.0, -0.15), (78, -19, -0.1, 0.17), (96, 2, 0.1, 0.0), (-75, 26, 3.0, -0.15)]
    for k, (x, dz, yaw, tilt) in enumerate(spots):
        z = zc(x) + dz; y0 = hill(x, z) + (0.25 if tilt else 0.1)
        boat(x, z, yaw, tilt, L=rng.uniform(11, 15), col=cols[k % len(cols)], y0=y0)
    # 소래철교: 갯골을 남북으로 건너는 좁은 철교 (지금은 걷는 다리)
    BX = 34.0
    for z in np.arange(-60, 61, 12.0):
        zz = z + zc(BX) * 0
        m.box((BX, hill(BX, zz) - 0.5, zz), (2.2, 5.2 - hill(BX, zz) + 0.5, 2.2), C["concrete2"])
    m.box((BX, 4.6, 0), (3.4, 0.6, 126.5), C["steel"])                          # 길이 126.5 m
    m.box((BX, 5.2, 0), (2.6, 0.12, 126.5), hexcol("#8a6b4c"))
    for s in (-1, 1):
        m.box((BX + s * 0.42, 5.32, 0), (0.08, 0.1, 126.5), hexcol("#4a4f55"))
        m.beam((BX + s * 1.6, 6.3, -63), (BX + s * 1.6, 6.3, 63), 0.1, 0.1, C["rust"])
        for z in np.arange(-63, 63.1, 3.0): m.box((BX + s * 1.6, 5.2, z), (0.08, 1.1, 0.08), C["rust"])
        for z in np.arange(-60, 60.1, 6.0): m.beam((BX + s * 1.75, 4.6, z), (BX + s * 1.75, 3.2, z + 3), 0.18, 0.18, C["steel"])
    # 어시장: 새로 지은 큰 시장 건물 + 물가의 천막 가게
    MZ = -70.0
    m.box((-22, 0, MZ - 6), (64, 9, 22), hexcol("#ece8df"), top=hexcol("#c9d4db"))
    for k in range(8): m.box((-22 - 28 + k * 8, 9, MZ - 6), (7.2, 1.6, 22.4), hexcol("#3f78a8") if k % 2 else hexcol("#4f88b8"))
    m.box((-22, 0.3, MZ + 5.03), (56, 3.4, 0.05), C["glass"])
    m.box((-22, 5.4, MZ + 5.1), (20, 2.0, 0.08), hexcol("#c8463a"))
    awn = [hexcol(c) for c in ("#c8463a", "#f2c23a", "#2f6fb3", "#3f9a4a", "#e0783a")]
    for k, x in enumerate(np.arange(-80, 26, 7.5)):
        z = MZ + 16
        m.box((x, 0, z), (6.6, 2.4, 4.5), hexcol("#e9e4da"))
        m.quad(V(x - 3.6, 3.4, z - 2.4), V(x + 3.6, 3.4, z - 2.4), V(x + 3.6, 2.6, z + 3.4), V(x - 3.6, 2.6, z + 3.4), awn[k % 5])
        for j in range(3):
            c = [hexcol("#d9533f"), hexcol("#f2a6a0"), hexcol("#c9c2b2")][(k + j) % 3]
            m.cyl((x - 2 + j * 2, z + 3.0), 0.8, 0.9, 0, 0.6, hexcol("#3f86c9"), seg=8, top=c)
    for x in np.arange(-100, 101, 20): lamp(m, x, -48, 5.5)
    for x in np.arange(-100, 101, 25): lamp(m, x, 48, 5.5)
    for k in range(10):
        x = rng.uniform(-100, 100); tree(m, x, rng.uniform(55, 95), rng, kind=["round", "dark"][k % 2], h=rng.uniform(6, 8))
    for _ in range(6): reeds(m, rng.uniform(-100, 100), zc(0) + rng.uniform(30, 40) * rng.choice([-1, 1]), rng, n=7, y0=-1.0)
    # 꽃게 조형물 (광장)
    cx, cz = 40.0, -78.0
    m.cyl((cx, cz), 3.0, 3.0, 0, 0.6, C["concrete3"], seg=12)
    blob(m, cx, 2.0, cz, 2.2, hexcol("#d9533f"), seg=8)
    for s in (-1, 1):
        m.beam((cx + s * 1.6, 2.2, cz + 1.0), (cx + s * 3.6, 3.8, cz + 2.4), 0.5, 0.5, hexcol("#c8463a"))
        blob(m, cx + s * 3.8, 4.2, cz + 2.6, 0.8, hexcol("#d9533f"), seg=6)
        for k in range(3): m.beam((cx + s * 1.8, 1.6, cz - 1 + k), (cx + s * 3.6, 0.6, cz - 1.4 + k * 1.2), 0.25, 0.25, hexcol("#c8463a"))


# ── 인천항 갑문: 큰 갑거(5만 t급)와 작은 갑거(1만 t급), 사이의 관제탑 ─────────────────
def incheon_lock(m, rng):
    """원점 = 갑문 관제타워. x = 갑거 방향(서쪽 끝이 바다), 지도에서는 headingDeg 로 약 13° 돌려 놓음.
    OpenStreetMap 의 갑문 선분으로 잡은 배치: 큰 갑거는 관제탑 남쪽, 작은 갑거는 북쪽."""
    LA, WA, XA, ZA = 366.0, 36.0, 49.0, 23.5                                          # 큰 갑거: 길이, 너비, 가운데 x, z
    LB, WB, XB, ZB = 250.0, 20.0, -6.0, -25.5
    X0, X1, Z0, Z1 = -165.0, 265.0, -80.0, 80.0                                       # 콘크리트 땅
    DEEP = -13.0
    CON2, CON3 = C["concrete2"], C["concrete3"]
    def slab(x0, z0, x1, z1, col=CON3):
        if x1 - x0 > 0.1 and z1 - z0 > 0.1: m.box(((x0 + x1) / 2, DEEP, (z0 + z1) / 2), (x1 - x0, -DEEP, z1 - z0), CON2, top=col)
    za0, za1, zb0, zb1 = ZA - WA / 2, ZA + WA / 2, ZB - WB / 2, ZB + WB / 2
    xa0, xa1, xb0, xb1 = XA - LA / 2, XA + LA / 2, XB - LB / 2, XB + LB / 2
    slab(X0, Z0, X1, zb0); slab(X0, zb1, X1, za0); slab(X0, za1, X1, Z1)
    slab(xb1, zb0, X1, zb1)
    slab(xa1, za0, X1, za1) if xa1 < X1 else None
    # 물: 바다 쪽(서쪽)은 낮고, 안쪽 항구(동쪽)는 높게. 갑거 안은 배를 올리는 중
    def water(x0, z0, x1, z1, y, col): m.quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), col)
    water(-260, -110, X0, 110, -8.0, C["sea"])
    water(X1, -110, 340, 110, -1.5, C["water2"])
    water(X0, zb0, xb0, zb1, -8.0, C["sea"]); water(X0, za0, xa0, za1, -8.0, C["sea"])
    water(xa1, za0, X1 + 0.1, za1, -1.5, C["water2"])
    water(xa0, za0, xa1, za1, -4.5, C["water"])
    water(xb0, zb0, xb1, zb1, -1.6, C["water"])
    def gate(x, z0, z1, ytop=1.2):                                                    # 미닫이(롤링) 문: 빨강·하양 줄무늬 상자
        m.box((x, DEEP, (z0 + z1) / 2), (7.0, ytop - DEEP, z1 - z0), hexcol("#d9dcdf"), top=hexcol("#6b6f73"))
        for k in range(int((ytop - DEEP) // 2.4)):
            for sx in (3.52, -3.52): m.box((x + sx, DEEP + k * 2.4, (z0 + z1) / 2), (0.05, 1.2, z1 - z0), C["red"])
        for z in np.arange(z0 + 1, z1, 2.0): m.box((x, ytop, z), (0.08, 1.1, 0.08), C["yellow"])
    for x in (xa0 + 4, xa0 + 13, xa1 - 4, xa1 - 13): gate(x, za0, za1)                 # 끝마다 두 겹
    for x in (xb0 + 4, xb0 + 13, xb1 - 4, xb1 - 13): gate(x, zb0, zb1)
    for x, z in [(xa0 + 8, za1 + 5), (xa1 - 8, za1 + 5), (xb0 + 8, zb0 - 5), (xb1 - 8, zb0 - 5)]:   # 문을 움직이는 기계실
        m.box((x, 0, z), (16, 5.0, 6), hexcol("#e9e4da"), top=hexcol("#3f78a8"))
    def ship(x, z, L, Wd, y, cargo=True):
        m.prism([(x - L / 2, z - Wd / 2), (x + L / 2 - 14, z - Wd / 2), (x + L / 2, z), (x + L / 2 - 14, z + Wd / 2), (x - L / 2, z + Wd / 2)], y - 4, y + 7, hexcol("#2f3f55"), top=hexcol("#8a8f93"))
        m.box((x, y - 4, z), (L - 6, 2.2, Wd + 0.1), C["red"])
        m.box((x - L / 2 + 10, y + 7, z), (14, 13, Wd - 4), C["white"], top=hexcol("#d9dcdf"))
        m.box((x - L / 2 + 10, y + 17, z), (14.4, 1.6, Wd - 2), C["glass2"])
        m.box((x - L / 2 + 6, y + 20, z), (3, 6, 3), hexcol("#c8463a"))
        if cargo:
            cc = [hexcol(c) for c in ("#c8463a", "#2f6fb3", "#3f9a4a", "#e0a33a", "#6b6f73", "#e0783a")]
            for i, xx in enumerate(np.arange(x - L / 2 + 22, x + L / 2 - 16, 12.4)):
                for j, zz in enumerate(np.arange(z - Wd / 2 + 3, z + Wd / 2 - 2, 2.6)):
                    for k in range(2 + (i * 7 + j * 3) % 3): m.box((xx, y + 7 + k * 2.6, zz), (12.0, 2.5, 2.4), cc[(i + j + k) % 6])
    ship(XA + 10, ZA, 190, 30, -4.5)
    ship(XB - 10, ZB, 90, 15, -1.6, cargo=False)
    for k, xx in enumerate(np.arange(XB - 30, XB + 10, 6)):
        m.box((xx, 1.4, ZB), (5, 2.0, 9), hexcol(["#3f9a4a", "#e0a33a", "#3f78a8"][k % 3]))
    # 관제타워(원점)와 갑문홍보관
    m.box((0, 0, 0), (13, 4, 13), hexcol("#ece8df"))
    m.cyl((0, 0), 4.6, 4.0, 4, 26, hexcol("#ece8df"), seg=12)
    m.cyl((0, 0), 6.2, 6.2, 26, 30.5, C["glass2"], seg=12)
    m.cyl((0, 0), 6.8, 3.0, 30.5, 33, C["red"], seg=12)
    m.box((60, 0, -60), (34, 15, 18), hexcol("#ece8df"), top=hexcol("#b9b4aa"))
    for f in range(4): m.box((60, f * 3.6 + 1.2, -50.97), (30, 1.6, 0.05), C["glass"])
    # 계선주와 노란 안전선, 가로등
    for (x0, x1, z) in ((xa0, xa1, za0 - 1.2), (xa0, xa1, za1 + 1.2), (xb0, xb1, zb0 - 1.2), (xb0, xb1, zb1 + 1.2)):
        for x in np.arange(x0 + 20, x1 - 18, 16): m.cyl((x, z), 0.6, 0.5, 0, 1.0, hexcol("#3d4448"), seg=8)
        m.box(((x0 + x1) / 2, 0.02, z + (0.7 if z > 0 or (zb0 < z < 0 and z > ZB) else -0.7)), (x1 - x0 - 20, 0.03, 0.4), C["yellow"])
    for x in np.arange(-150, 251, 40):
        for z in (Z0 + 6, -4, Z1 - 6): lamp(m, x, z, 9)
    for x in np.arange(-140, 250, 24): tree(m, x, Z1 - 3, rng, kind="round", h=rng.uniform(6, 8))
    for k, x in enumerate((-110, -60, 150, 205)):
        m.box((x, 0, Z0 + 16), (36, 8, 14), hexcol(["#e3ded3", "#d6d1c6"][k % 2]), top=hexcol(["#3f78a8", "#6b8f5a"][k % 2]))


# ── 경인아라뱃길 정서진: 넓은 뱃길 가의 아라타워 + 조약돌 모양 노을종 ─────────────────────
def ara_waterway(m, rng):
    """원점 = 아라타워. x = 뱃길 방향(서쪽 끝이 서해), 지도에서는 headingDeg 로 약 -20° 돌려 놓음. 북쪽(-z)이 물."""
    WZ = -52.0                                                                         # 물가 선
    def hill(x, z): return 0.0 if z > WZ + 4 else -2.0
    def gcol(x, z, t):
        if z < WZ + 4: c = C["concrete2"]
        elif z < WZ + 14: c = mix(C["pave"], C["pave2"], 0.5 + 0.5 * np.sin(x * 0.4))
        elif abs(z - (WZ + 20)) < 3: c = hexcol("#5f7f9f")                            # 자전거길
        else: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.12 + z * 0.15))
        return mix(c, C["edge"], max(0, t - 0.9) / 0.1)
    place(m, lambda t: ground(t, lambda th: 1.0 / np.sqrt((np.cos(th) / 190) ** 2 + (np.sin(th) / 120) ** 2), C["grass"], C["edge"],
                                rings=10, seg=72, hfun=lambda x, z: hill(x - 90, z), colfun=lambda x, z, tt: gcol(x - 90, z, tt), drop=0.3), x=-90)
    for k, x0 in enumerate(np.arange(-290, 110, 40.0)):                                 # 넓은 뱃길 물 (북쪽으로)
        for j, z0 in enumerate(np.arange(-300, WZ - 0.1, 50.0)):
            m.quad(V(x0, -1.6, z0 + 50 if z0 + 50 < WZ else WZ), V(x0 + 40, -1.6, z0 + 50 if z0 + 50 < WZ else WZ), V(x0 + 40, -1.6, z0), V(x0, -1.6, z0),
                   C["water"] if (k + j) % 2 else mix(C["water"], C["water2"], 0.3))
    m.box((-90, -2.0, WZ), (380, 2.0, 1.2), C["concrete3"])                             # 물가 난간 벽
    for x in np.arange(-280, 100, 3.0): m.box((x, 0, WZ + 0.4), (0.08, 1.1, 0.08), hexcol("#5a5f63"))
    m.beam((-280, 1.1, WZ + 0.4), (100, 1.1, WZ + 0.4), 0.08, 0.08, hexcol("#5a5f63"))
    # 아라타워: 길쭉한 판 모양 23층 (약 76 m) + 꼭대기 전망대
    TW, TD, TH = 62.0, 18.0, 72.0
    m.box((0, 0, 0), (TW + 16, 8, TD + 14), hexcol("#e9e5dc"), top=hexcol("#b9c4c9"))     # 아래 넓은 층 (전시관)
    m.box((0, 0.5, (TD + 14) / 2 + 0.03), (TW + 10, 6, 0.05), C["glass"])
    m.box((0, 8, 0), (TW, TH - 8, TD), hexcol("#dfe6ea"), top=hexcol("#c5d0d6"))
    for f in range(3, 23):
        for s in (1, -1): m.box((0, f * 3.2 + 1.0, s * (TD / 2 + 0.03)), (TW - 2, 1.9, 0.04), C["glass"] if f % 2 else C["glass2"])
    for x in np.arange(-TW / 2 + 2, TW / 2 - 1, 6.0): m.box((x, 8, TD / 2 + 0.06), (0.5, TH - 8, 0.2), C["white"])
    m.box((0, TH, 0), (TW + 4, 5.5, TD + 4), C["glass2"], top=hexcol("#c5d0d6"))         # 23층 전망대
    m.box((0, TH + 5.5, 0), (TW + 5, 0.8, TD + 5), C["white"])
    m.box((-TW / 2 - 2, 8, 0), (4, TH - 2, 4), hexcol("#3f78a8"))                          # 세로 띠
    # 여객터미널과 유람선 부두
    m.box((-88, 0, -18), (40, 9, 22), hexcol("#ece8df"), top=hexcol("#3f78a8"))
    m.box((-88, 0.5, -6.97), (34, 6, 0.05), C["glass"])
    m.box((-88, 0, WZ - 9), (60, 1.0, 8), hexcol("#8a8f93"))
    def boat(x, z, L, col):
        m.prism([(x - L / 2, z - 4), (x + L / 2 - 6, z - 4), (x + L / 2, z), (x + L / 2 - 6, z + 4), (x - L / 2, z + 4)], -2.6, 0.8, C["hull"], top=hexcol("#d9d4c6"))
        m.box((x - 2, 0.8, z), (L - 12, 3.2, 6.4), C["white"], top=col)
        m.box((x - 2, 1.6, z + 3.22), (L - 14, 1.4, 0.05), C["glass2"]); m.box((x - 2, 1.6, z - 3.22), (L - 14, 1.4, 0.05), C["glass2"])
        m.box((x - 4, 4.0, z), (L - 22, 2.4, 5.6), C["white"], top=col)
        m.box((x, -2.0, z), (L - 2, 0.6, 8.1), col)
    boat(-88, WZ - 18, 44, hexcol("#2f6fb3"))
    boat(-10, WZ - 95, 36, hexcol("#c8463a"))
    for k in range(5):                                                                 # 요트
        x = 20 + k * 14; z = WZ - 40 - (k % 2) * 6
        m.prism([(x - 5, z - 1.4), (x + 4, z - 1.4), (x + 6, z), (x + 4, z + 1.4), (x - 5, z + 1.4)], -2.0, -0.6, C["white"])
        m.cyl((x, z), 0.1, 0.08, -0.6, 9.0, hexcol("#d9dcdf"), seg=5)
        m.quad(V(x + 0.1, 8.5, z), V(x + 0.1, 0.0, z), V(x + 4.2, 0.0, z), V(x + 0.1, 8.5, z), hexcol("#f4f5f2"))
    # 노을종: 조약돌 모양 둥근 고리 (가운데가 뚫린 납작한 돌) — 정서진 광장
    NX, NZ = -231.0, 67.0
    m.cyl((NX, NZ), 16, 16, 0, 0.4, C["pave2"], seg=24)
    a = np.linspace(0, 2 * np.pi, 33)
    for r_out, r_in, th_, col in ((8.0, 4.2, 1.6, hexcol("#8f7a62")),):
        for k in range(32):
            p = [(r_out * np.cos(a[k]) * 1.25, 1.0 + 6.0 + r_out * np.sin(a[k])), (r_out * np.cos(a[k + 1]) * 1.25, 7.0 + r_out * np.sin(a[k + 1])),
                 (r_in * np.cos(a[k + 1]) * 1.25, 7.0 + r_in * np.sin(a[k + 1])), (r_in * np.cos(a[k]) * 1.25, 7.0 + r_in * np.sin(a[k]))]
            for zz, flip in ((NZ - th_, 1), (NZ + th_, -1)):
                q = [V(NX + px, py, zz) for px, py in p]
                m.quad(*(q if flip > 0 else q[::-1]), col if k % 2 else hexcol("#9b8670"))
            for i0, i1 in ((0, 1), (3, 2)):
                m.quad(V(NX + p[i0][0], p[i0][1], NZ - th_), V(NX + p[i1][0], p[i1][1], NZ - th_), V(NX + p[i1][0], p[i1][1], NZ + th_), V(NX + p[i0][0], p[i0][1], NZ + th_), hexcol("#7d6a55"))
    m.box((NX, 0.4, NZ), (6, 0.6, 4.2), hexcol("#8f7a62"))
    # 산책로 나무, 가로등, 의자
    for x in np.arange(-270, 95, 16):
        if abs(x) < 46 or abs(x + 88) < 24: continue
        tree(m, x, WZ + 30, rng, kind="round", h=rng.uniform(6, 8))
    for x in np.arange(-270, 95, 30): lamp(m, x, WZ + 13, 5)
    for x in np.arange(-250, 80, 45): bench(m, x, WZ + 8, np.pi)
    for _ in range(20):
        x, z = rng.uniform(-270, 80), rng.uniform(WZ + 40, 100)
        if abs(x) < 50 and z < 30 or abs(x - NX) < 20 and abs(z - NZ) < 20: continue
        tree(m, x, z, rng, kind=["round", "dark"][rng.integers(0, 2)], h=rng.uniform(6, 8.5))


MODELS = {"munhak-stadium": munhak_stadium, "incheon-city-hall": city_hall, "incheon-grand-park": grand_park,
          "sorae-port": sorae_port, "incheon-lock": incheon_lock, "ara-waterway": ara_waterway}

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for k, (lid, fn) in enumerate(MODELS.items()):
        if len(sys.argv) > 1 and lid not in sys.argv[1:]: continue
        m = Mesh(); fn(m, np.random.default_rng(300 + k))
        os.makedirs(os.path.join(root, lid), exist_ok=True)
        save_small(m, os.path.join(root, lid, f"{lid}.glb"), lid)
