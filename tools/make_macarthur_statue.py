"""인천 자유공원 맥아더 장군 동상(1957, 김경승 작)을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

예전 모형은 사진 한 장으로 Tripo 가 만든 것이라 얼굴·뒷면이 뭉개져 있었어요. 사진을 보고 다시 만들었어요.

생김새 (사진 참고, 파일에 넣지 않음):
  - 위키미디어 공용 'Statue of Douglas MacArthur.jpg'(CC0), '맥아더 장군 동상 건립작업.jpg'(1957 제작 사진),
    신문·여행 기사 사진 여러 장(정면·옆 모습).
  - 청동상: 높이 약 12피트(3.7 m, Stars and Stripes 1957 사진 설명). 챙이 있는 높은 군모(앞이 솟은 정모, 챙에 잎 장식·모표),
    허리까지 오는 야전 점퍼(가슴 주머니 둘, 앞 단추, 젖힌 깃, 어깨 견장, 허리띠 위로 살짝 부푼 옷자락),
    통 넓은 바지(앞 주름), 구두. 오른손은 허리 앞에서 쌍안경을 쥐고, 왼손은 허리에 짚어 팔꿈치가 옆으로 벌어져 있어요.
    장미정원과 광장 너머 서북서쪽을 바라봐요.
  - 받침: 화강암 지대석(두 단) 위에 높은 네모 대석(돌을 쌓은 줄눈), 위에 처마돌과 두 단 받침. 정면에 국제연합(UN) 휘장과
    청동 명판. 앞에 검은 비석(설명문), 둘레에 검은 쇠 울타리, 뒤로 화강암 담과 청동 부조판.
  - 치수는 사진 속 동상 높이(3.7 m)를 잣대로 어림: 대석 너비 약 2.4 m, 높이 약 4.5 m, 받침 전체 약 6.3 m, 전체 약 10 m.
  - 자리: OpenStreetMap node 928023057 '맥아더장군동상' (ODbL) — 37.4747792, 126.6234603.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center. 먼저 '앞 = +x, 오른쪽 = +z' 로 만든 뒤 FACE 만큼 돌려요.
청동(동상·휘장·명판·부조)은 금속 재질로, 돌·쇠 울타리는 무광 재질로 따로 저장해요.

사용: python tools/make_macarthur_statue.py assets/macarthur-statue/macarthur-statue.glb
"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix, _pack, _write_packed
from figures import loft, flat, tube, sphere
from glbread import read_glb

# 장미정원과 광장(서북서, 방위 약 290°) 쪽을 봐요: 위성사진에서 동상 단의 앞변과 정면 사진으로 잰 각(2026-12-29, 예전에는 258°로 잘못 알았어요). 만든 좌표의 앞(+x)이 그쪽으로 가게 돌리는 각도.
FACE_BEARING = 290.2
_b = np.radians(FACE_BEARING); _fx, _fz = np.sin(_b), -np.cos(_b)          # 지도: x = 동, z = 남
YAW = float(np.arctan2(-_fz, _fx))                                          # (cos, -sin) = 앞 방향

BRONZE = hexcol("#34352d"); BRONZE_HI = hexcol("#43443a"); BRONZE_DK = hexcol("#25261f")
BRONZE_RELIEF = hexcol("#4e3726"); BRONZE_RELIEF_HI = hexcol("#573d2b")
GRANITE = hexcol("#cfcac0"); GRANITE_B = hexcol("#c4bfb4"); JOINT = hexcol("#8f8a80"); PAVE = hexcol("#bdb6aa"); PAVE_B = hexcol("#b0a99c")
BLACK_STONE = hexcol("#2a2b2e"); DARK_PANEL = hexcol("#a8a297"); CARVE = hexcol("#d6d1c7"); ENGRAVE = hexcol("#8d8f92"); IRON = hexcol("#26272a")
rng = np.random.default_rng(1957)


def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)


def gellip(m, c, ax, rad, col, seg=14, rings=8):
    """임의 방향 타원체. ax = (앞, 위, 옆) 단위 벡터 셋, rad = 반지름 셋."""
    c = np.asarray(c, float); A, Y, V = [nrm(a) for a in ax]
    th = np.linspace(-np.pi / 2, np.pi / 2, rings + 1); ph = np.linspace(0, 2 * np.pi, seg + 1)
    def P(t, f): return c + A * rad[0] * np.cos(t) * np.cos(f) + V * rad[2] * np.cos(t) * np.sin(f) + Y * rad[1] * np.sin(t)
    for a in range(rings):
        for j in range(seg):
            p00, p01, p10, p11 = P(th[a], ph[j]), P(th[a], ph[j + 1]), P(th[a + 1], ph[j]), P(th[a + 1], ph[j + 1])
            if a == 0: m.tri(p00, p11, p10, col)
            elif a == rings - 1: m.tri(p00, p01, p10, col)
            else: m.quad(p00, p01, p11, p10, col)


def ring(y, fo, ro, a, df, db, n=28, p=2.4, crease=0.0, tilt=0.0, droop=0.0):
    """몸통·머리 단면: 앞(+x)은 df, 뒤는 db, 옆(z)은 a. crease = 앞 가운데 주름 솟음, tilt = 앞쪽이 올라가는 정도."""
    out = []
    for k in range(n):
        f = 2 * np.pi * k / n; c, s = np.cos(f), np.sin(f)
        d = df if c >= 0 else db
        x = fo + d * np.sign(c) * abs(c) ** (2 / p) + crease * max(c, 0) ** 12
        z = ro + a * np.sign(s) * abs(s) ** (2 / p)
        out.append(np.array([x, y + tilt * c - droop * s * s, z]))
    return np.array(out)


def smooth_table(tab, n):
    """[(y, 값...)] 표를 n 개 단면으로 고르게 (선형 보간 뒤 이동 평균으로 꺾임을 지워요)."""
    tab = np.asarray(tab, float); ys = np.linspace(tab[0, 0], tab[-1, 0], n)
    cols = [np.interp(ys, tab[:, 0], tab[:, j]) for j in range(1, tab.shape[1])]
    out = []
    for col in cols:
        pad = np.r_[col[:1].repeat(2), col, col[-1:].repeat(2)]
        out.append(np.convolve(pad, np.ones(5) / 5, "valid"))
    return ys, np.array(out).T


def body_loft(m, tab, n_rings, col, ro=0.0, n=28, p=2.4, crease=0.0, cap_lo=True, cap_hi=True, wrinkle=None):
    ys, vals = smooth_table(tab, n_rings); R = []
    for y, (fo, a, df, db) in zip(ys, vals):
        w = 1.0 + (wrinkle(y) if wrinkle else 0.0)
        R.append(ring(y, fo, ro, a * w, df * w, db * w, n=n, p=p, crease=crease))
    loft(m, R, lambda s, j: col)
    if cap_lo: flat(m, list(R[0])[::-1], col)
    if cap_hi: flat(m, list(R[-1]), col)
    return ys, vals


def surf_x(tab, y, z, p=2.4):
    """몸통 표에서 높이 y, 옆 z 자리의 앞쪽 겉면 x."""
    ys, vals = smooth_table(tab, 200); fo, a, df, db = [np.interp(y, ys, vals[:, j]) for j in range(4)]
    t = min(abs(z) / a, 0.999); return fo + df * (1 - t ** p) ** (1 / p)


# ── 청동상 (사람 크기 1.86 m 로 만든 뒤 K 배) ──────────────────────────────────────
TORSO = [  # y, 앞뒤 가운데, 옆 반지름, 앞, 뒤
    (0.72, 0.000, 0.205, 0.116, 0.122), (0.80, 0.000, 0.204, 0.12, 0.126), (0.90, 0.000, 0.200, 0.124, 0.136), (0.975, 0.000, 0.188, 0.116, 0.12),
    (1.035, 0.004, 0.186, 0.122, 0.120), (1.07, 0.006, 0.191, 0.126, 0.121), (1.13, 0.006, 0.183, 0.120, 0.116),
    (1.22, 0.010, 0.186, 0.124, 0.122), (1.30, 0.015, 0.196, 0.130, 0.13), (1.38, 0.010, 0.206, 0.121, 0.129),
    (1.42, 0.003, 0.212, 0.112, 0.114), (1.45, 0.000, 0.203, 0.1, 0.106), (1.478, 0.000, 0.162, 0.084, 0.09), (1.50, 0.000, 0.09, 0.072, 0.072)]
HEAD = [
    (1.540, 0.072, 0.022, 0.012, 0.012), (1.552, 0.056, 0.050, 0.032, 0.034), (1.568, 0.030, 0.068, 0.060, 0.058),
    (1.592, 0.012, 0.070, 0.078, 0.065), (1.620, 0.002, 0.081, 0.086, 0.088), (1.650, 0.000, 0.084, 0.089, 0.106),
    (1.680, 0.000, 0.085, 0.089, 0.110), (1.710, 0.000, 0.084, 0.087, 0.110), (1.740, 0.000, 0.078, 0.080, 0.098),
    (1.770, 0.000, 0.062, 0.062, 0.080), (1.790, 0.000, 0.034, 0.035, 0.046), (1.800, 0.000, 0.004, 0.004, 0.004)]


def leg(m, side):
    """side = +1 오른다리(+z), -1 왼다리. 통 넓은 바지(앞 주름, 발목에서 접히는 주름) + 구두."""
    zc = lambda y: side * (0.1 + (0.88 - y) * 0.048)                  # 발이 어깨너비보다 조금 좁게 벌어져요
    xc = lambda y: 0.012 * np.exp(-((y - 0.5) / 0.12) ** 2)            # 무릎이 살짝 앞으로
    tab = [(0.065, 0.084, 0.098, 0.090), (0.11, 0.080, 0.090, 0.086), (0.30, 0.083, 0.090, 0.088), (0.50, 0.090, 0.097, 0.095),
           (0.70, 0.102, 0.108, 0.110), (0.88, 0.115, 0.122, 0.130)]
    ys, vals = smooth_table([(y, a, df, db) for y, a, df, db in tab], 34); R = []
    for y, (a, df, db) in zip(ys, vals):
        w = 1.0 + (0.06 * np.sin(y * 70) * np.exp(-((y - 0.13) / 0.06) ** 2))   # 발목 위 바지 주름
        r_ = ring(y, xc(y), zc(y), a * w, df * w, db * w, n=24, p=2.2, crease=0.007)
        if y < 0.09: r_[:, 0] += 0.012 * np.clip(np.cos(np.linspace(0, 2 * np.pi, 24, endpoint=False)), 0, 1)   # 구두 위로 처지는 바짓단
        R.append(r_)
    loft(m, R, lambda s, j: BRONZE); flat(m, list(R[0])[::-1], BRONZE)
    # 구두 (코가 살짝 바깥으로)
    yaw = -side * 0.14; f = np.array([np.cos(yaw), 0, -np.sin(yaw)]); v = np.array([np.sin(yaw), 0, np.cos(yaw)]); up = np.array([0, 1.0, 0])
    z0 = zc(0.05); base = np.array([0.0, 0.0, z0])
    gellip(m, base + f * 0.065 + up * 0.042, (f, up, v), (0.135, 0.046, 0.052), BRONZE_HI, seg=16, rings=8)     # 발등·앞코
    gellip(m, base - f * 0.04 + up * 0.05, (f, up, v), (0.07, 0.05, 0.05), BRONZE, seg=12, rings=6)              # 뒤꿈치
    sole = [base + f * u + v * w for u, w in [(-0.1, -0.048), (0.13, -0.05), (0.2, -0.03), (0.205, 0.0), (0.2, 0.03), (0.13, 0.052), (-0.1, 0.05)]]
    lo = [p + up * 0.0 for p in sole]; hi = [p + up * 0.022 for p in sole]
    for j in range(len(sole)):
        m.quad(lo[j], lo[(j + 1) % len(sole)], hi[(j + 1) % len(sole)], hi[j], BRONZE_DK)
    flat(m, hi, BRONZE_DK); flat(m, lo[::-1], BRONZE_DK)
    for k in range(3):                                                                                            # 구두끈 자리
        gellip(m, base + f * (0.05 + k * 0.025) + up * 0.085, (f, up, v), (0.008, 0.005, 0.03), BRONZE_DK, seg=8, rings=4)


def torso(m):
    body_loft(m, TORSO, 40, BRONZE, n=32, p=2.2)
    # 허리띠 (몸통보다 살짝 두껍게, 버클)
    for y0, y1, grow in [(0.985, 1.03, 0.012)]:
        ys, vals = smooth_table(TORSO, 200)
        def R_(y, g):
            fo, a, df, db = [np.interp(y, ys, vals[:, j]) for j in range(4)]
            return ring(y, fo, 0, a + g, df + g, db + g, n=32, p=2.2)
        loft(m, [R_(y0, 0.0), R_(y0, grow), R_(y1, grow), R_(y1, 0.0)], lambda s, j: BRONZE_DK)
    bx = surf_x(TORSO, 1.008, 0.0) + 0.012
    m.box((bx, 0.992, 0.0), (0.014, 0.034, 0.05), BRONZE_HI); m.box((bx + 0.006, 0.999, 0.0), (0.006, 0.02, 0.032), BRONZE_DK)
    # 점퍼 밑단: 허리띠 위로 부푼 옷자락 테
    ys, vals = smooth_table(TORSO, 200)
    fo, a, df, db = [np.interp(1.045, ys, vals[:, j]) for j in range(4)]
    hem = ring(1.045, fo, 0, a + 0.006, df + 0.006, db + 0.006, n=32, p=2.2)
    tube(m, list(hem) + [hem[0]], [0.006] * (len(hem) + 1), BRONZE, n=6)
    # 앞여밈 띠와 단추
    pts = [np.array([surf_x(TORSO, y, 0.0) + 0.002, y, 0.0]) for y in np.linspace(1.05, 1.38, 8)]
    tube(m, pts, [0.009] * len(pts), BRONZE, n=6)
    for y in (1.10, 1.18, 1.26, 1.34):
        gellip(m, (surf_x(TORSO, y, 0.0) + 0.009, y, 0.0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.006, 0.011, 0.011), BRONZE_HI, seg=10, rings=5)
    # 가슴 주머니 (덮개·단추, 가운데 주름)
    for side in (-1, 1):
        zc = side * 0.095; yc = 1.29
        x = surf_x(TORSO, yc, zc); dx = surf_x(TORSO, yc, zc + 0.01) - surf_x(TORSO, yc, zc - 0.01); yaw = np.arctan2(dx, 0.02)
        m.box((x - 0.004, 1.235, zc), (0.014, 0.098, 0.105), BRONZE, yaw=yaw)
        m.box((x + 0.001, 1.325, zc), (0.016, 0.034, 0.112), BRONZE, yaw=yaw)                     # 덮개
        gellip(m, (x + 0.01, 1.333, zc), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.005, 0.008, 0.008), BRONZE_HI, seg=8, rings=4)
    # 젖힌 깃 (V 자로 열린 앞섶) + 셔츠 깃
    for side in (-1, 1):
        def S(y, z, out=0.008): return np.array([surf_x(TORSO, y, z) + out, y, z])
        lap = [S(1.495, side * 0.045, 0.01), S(1.47, side * 0.115, 0.008), S(1.425, side * 0.105), S(1.375, side * 0.03), S(1.40, side * 0.018)]
        flat(m, lap, BRONZE)
        for a_, b_ in zip(lap, lap[1:] + lap[:1]):                                          # 깃 두께
            m.quad(a_, b_, b_ - np.array([0.012, 0, 0]), a_ - np.array([0.012, 0, 0]), BRONZE)
        sh = [S(1.51, side * 0.03, 0.03), S(1.475, side * 0.085, 0.022), S(1.445, side * 0.035, 0.02)]   # 셔츠 깃 끝
        flat(m, sh, BRONZE); flat(m, sh[::-1], BRONZE)
    # 목 둘레 깃 (뒤·옆으로 선 깃)
    R = []
    for y, g in [(1.47, 0.0), (1.495, 0.008), (1.52, 0.014)]:
        r_ = ring(y, -0.005, 0, 0.075 + g, 0.062 + g, 0.07 + g, n=24, p=2.2); R.append(r_[6:19])
    loft(m, R, lambda s, j: BRONZE, closed=False)
    # 어깨 견장
    for side in (-1, 1):
        a_ = np.array([0.0, 1.488, side * 0.07]); b_ = np.array([0.0, 1.452, side * 0.19])
        tube(m, [a_, b_], [0.016, 0.018], BRONZE_HI, n=6)
        gellip(m, a_ + np.array([0, 0.012, side * 0.012]), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.008, 0.006, 0.008), BRONZE_HI, seg=8, rings=4)
    # 등판 주름 (허리띠 위 뒤쪽)
    for z in (-0.08, -0.03, 0.03, 0.08):
        tube(m, [np.array([-0.118, 1.05, z]), np.array([-0.122, 1.12, z * 1.05])], [0.007, 0.002], BRONZE, n=5)


def sleeve(m, pts, radii):
    """소매: 점들을 지나는 굵기가 바뀌는 관 + 팔꿈치 주름 몇 줄."""
    P = [np.asarray(p, float) for p in pts]
    tube(m, P, radii, BRONZE, n=20)
    e = P[2]; d = nrm(P[3] - P[1])
    for k, t in enumerate((-0.03, 0.0, 0.03)):
        c = e + d * t
        up = np.array([0, 1.0, 0]); a = nrm(np.cross(d, up)); b = np.cross(a, d)
        gellip(m, c, (d, b, a), (0.008, radii[2] * 0.55, radii[2] * 0.55), BRONZE, seg=12, rings=5)
    cuff = P[-1]; d = nrm(P[-1] - P[-2])
    tube(m, [cuff - d * 0.02, cuff + d * 0.004], [radii[-1] + 0.006, radii[-1] + 0.006], BRONZE_HI, n=20)


def fist(m, wrist, fwd, up, side, grip=True):
    """주먹·손: 손등(타원체) + 손가락 네 마디 + 엄지. fwd = 손가락이 뻗는 쪽, up = 손등 쪽, side = 엄지 쪽."""
    fwd, up, side = nrm(fwd), nrm(up), nrm(side)
    palm = wrist + fwd * 0.045
    gellip(m, palm, (fwd, up, side), (0.05, 0.022, 0.042), BRONZE_HI, seg=14, rings=7)
    for k, s_ in enumerate((-0.027, -0.009, 0.009, 0.027)):
        base = palm + fwd * 0.045 + side * s_ - up * 0.003
        if grip:   # 손가락을 말아 쥔 모양
            mid = base + fwd * 0.018 - up * 0.022; tip = mid - fwd * 0.012 - up * 0.02
            tube(m, [base, mid, tip], [0.0105, 0.0098, 0.009], BRONZE_HI, n=8)
        else:      # 편 손가락 (살짝 굽혀)
            mid = base + fwd * 0.03 - up * 0.008; tip = mid + fwd * (0.024 - 0.004 * abs(k - 1.5)) - up * 0.012
            tube(m, [base, mid, tip], [0.0105, 0.0098, 0.0088], BRONZE_HI, n=8)
    t0 = palm + side * 0.04 - fwd * 0.01 - up * 0.008
    t1 = t0 + fwd * 0.03 + side * 0.012 - up * 0.012; t2 = t1 + fwd * 0.022 - side * 0.006 - up * (0.01 if grip else 0.0)
    tube(m, [t0, t1, t2], [0.013, 0.011, 0.0095], BRONZE_HI, n=8)


def binoculars(m, c, axis, across):
    """쌍안경: 대물렌즈 통 둘(아래로 넓어짐) + 접안 통 + 가운데 축."""
    axis, across = nrm(axis), nrm(across)
    for s_ in (-0.04, 0.04):
        o = c + across * s_
        tube(m, [o - axis * 0.055, o + axis * 0.08], [0.031, 0.034], BRONZE_HI, n=14)
        tube(m, [o + axis * 0.08, o + axis * 0.096], [0.037, 0.037], BRONZE, n=14)                 # 대물렌즈 테
        tube(m, [o + axis * 0.085, o + axis * 0.0925], [0.031, 0.031], BRONZE_DK, n=14)          # 렌즈 (들어간 어두운 판)
        tube(m, [o - axis * 0.085, o - axis * 0.055], [0.014, 0.017], BRONZE, n=12)                # 접안 통
        gellip(m, o + axis * 0.012 + across * (0.02 if s_ > 0 else -0.02), (axis, nrm(np.cross(across, axis)), across), (0.045, 0.012, 0.012), BRONZE, seg=10, rings=5)   # 프리즘 몸통
    tube(m, [c - axis * 0.06, c + axis * 0.03], [0.011, 0.011], BRONZE_HI, n=8)                    # 가운데 축


def arms(m):
    # 오른팔(+z): 팔꿈치를 굽혀 허리 앞에서 쌍안경을 쥐어요
    S = np.array([0.0, 1.41, 0.2]); E = np.array([-0.02, 1.115, 0.235]); W = np.array([0.17, 1.15, 0.075])
    gellip(m, np.array([0.0, 1.405, 0.18]), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.065, 0.055, 0.06), BRONZE, seg=16, rings=8)
    sleeve(m, [S, (S + E) / 2 + np.array([-0.012, 0, 0.012]), E, (E + W) / 2 + np.array([0.0, -0.012, 0.012]), W],
           [0.07, 0.064, 0.058, 0.054, 0.048])
    fwd = nrm(np.array([0.75, 0.05, -0.65])); up = nrm(np.array([0.05, 0.25, 1.0])); side = nrm(np.cross(up, fwd))
    fist(m, W + nrm(W - E) * 0.005, fwd, up, side if side[1] > 0 else -side, grip=True)
    binoculars(m, W + np.array([0.05, 0.085, -0.035]), np.array([0.12, 1.0, 0.0]), np.array([0.0, 0.0, 1.0]))
    # 왼팔(-z): 허리에 손을 짚어 팔꿈치가 옆·뒤로
    S = np.array([0.0, 1.41, -0.2]); E = np.array([-0.06, 1.13, -0.315]); W = np.array([-0.01, 1.04, -0.222])
    gellip(m, np.array([0.0, 1.405, -0.18]), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.065, 0.055, 0.06), BRONZE, seg=16, rings=8)
    sleeve(m, [S, (S + E) / 2 + np.array([-0.01, 0.01, -0.02]), E, (E + W) / 2 + np.array([0.0, 0.0, -0.018]), W],
           [0.07, 0.064, 0.058, 0.054, 0.048])
    # 손등이 바깥, 손가락은 엉덩이 뒤쪽으로 (허리를 짚은 손)
    fwd = nrm(np.array([-0.55, -0.75, 0.2])); up = nrm(np.array([0.0, 0.25, -1.0])); side = nrm(np.cross(fwd, up))
    fist(m, W + fwd * 0.005, fwd, up, side if side[0] > 0 else -side, grip=True)


def face_disp(y, f):
    """얼굴 겉면을 밀고 당기는 양 (m). f = 앞에서 잰 각도(라디안, +z 쪽이 +). 코·눈썹 뼈·눈두덩·광대·입술·턱을 머리 겉면에 새겨요."""
    g = lambda x, s_: np.exp(-(x / s_) ** 2); af = abs(f); d = 0.0
    if 1.619 < y < 1.70:                                                                   # 코: 콧등에서 코끝으로 솟고, 밑은 반듯하게 끊겨요
        h = 0.023 * g(y - 1.634, 0.017) + 0.008 * np.clip((1.70 - y) / 0.06, 0, 1) * (y > 1.634)
        d += h * g(f, 0.13 + 0.09 * g(y - 1.627, 0.01))
    d += 0.009 * g(y - 1.694, 0.008) * g(af - 0.36, 0.26)                                  # 눈썹 뼈
    d -= 0.01 * g(y - 1.672, 0.011) * g(af - 0.36, 0.15)                                   # 눈두덩
    d += 0.005 * g(y - 1.671, 0.005) * g(af - 0.36, 0.09)                                  # 눈꺼풀
    d += 0.006 * g(y - 1.646, 0.014) * g(af - 0.74, 0.24)                                  # 광대
    d -= 0.004 * g(y - 1.606, 0.016) * g(af - 0.86, 0.24)                                  # 볼 우묵
    d += 0.001 * g(y - 1.615, 0.012) * g(af - 0.4, 0.07)                                   # 팔자 주름
    d -= 0.002 * g(y - 1.597, 0.004) * g(af - 0.3, 0.06)                                   # 입꼬리 (굳게 다문 입)
    d += 0.006 * g(y - 1.605, 0.0055) * g(f, 0.3) + 0.005 * g(y - 1.593, 0.0055) * g(f, 0.26)   # 윗입술·아랫입술
    d -= 0.004 * g(y - 1.5995, 0.0022) * g(f, 0.32)                                        # 입 선
    d -= 0.004 * g(y - 1.584, 0.006) * g(f, 0.28)                                          # 아랫입술 밑 홈
    d += 0.009 * g(y - 1.556, 0.012) * g(f, 0.38)                                          # 턱
    d += 0.005 * g(y - 1.578, 0.015) * g(af - 1.25, 0.25)                                  # 턱 모서리
    return d


def head(m):
    ys, vals = smooth_table(HEAD, 64); R = []; n = 56
    for y, (fo, a, df, db) in zip(ys, vals):
        r_ = ring(y, fo, 0, a, df, db, n=n, p=2.05)
        for k in range(n):
            f = 2 * np.pi * k / n; f = f - 2 * np.pi if f > np.pi else f
            r_[k] += np.array([np.cos(f), 0.0, np.sin(f)]) * face_disp(y, f)
        R.append(r_)
    loft(m, R, lambda s, j: BRONZE); flat(m, list(R[0])[::-1], BRONZE)
    tube(m, [np.array([-0.012, 1.47, 0]), np.array([-0.006, 1.52, 0]), np.array([0.0, 1.585, 0])], [0.056, 0.055, 0.053], BRONZE, n=16)   # 목
    I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    gellip(m, (0.05, 1.53, 0), I, (0.012, 0.016, 0.013), BRONZE, seg=8, rings=5)                         # 울대
    for s in (-1, 1):                                                                                    # 귀 (바퀴 + 안쪽 우묵)
        gellip(m, (-0.006, 1.655, s * 0.082), I, (0.02, 0.03, 0.01), BRONZE, seg=12, rings=6)
        gellip(m, (-0.002, 1.655, s * 0.088), I, (0.011, 0.018, 0.004), BRONZE_DK, seg=8, rings=4)


def cap(m):
    """앞이 솟은 정모: 띠 → 위로 넓어지는 모자 몸 → 기울어진 꼭대기(가운데가 살짝 눌림) + 챙(잎 장식) + 턱끈 + 모표."""
    R = [ring(1.704, 0.002, 0, 0.09, 0.095, 0.106, n=32, p=2.2), ring(1.746, 0.002, 0, 0.092, 0.098, 0.109, n=32, p=2.2)]
    loft(m, R, lambda s, j: BRONZE_DK)
    tube(m, list(R[0]) + [R[0][0]], [0.004] * 33, BRONZE, n=5)
    C = [ring(1.746, 0.002, 0, 0.092, 0.098, 0.109, n=32, p=2.2),
         ring(1.772, 0.009, 0, 0.103, 0.12, 0.115, n=32, p=2.2, tilt=0.01),
         ring(1.795, 0.012, 0, 0.11, 0.122, 0.11, n=32, p=2.3, tilt=0.03, droop=0.04),
         ring(1.806, 0.014, 0, 0.108, 0.122, 0.105, n=32, p=2.3, tilt=0.04, droop=0.05)]
    loft(m, C, lambda s, j: BRONZE)
    top = C[-1]; ctr = np.array([0.02, 1.818, 0.0])
    tube(m, list(top) + [top[0]], [0.0025] * 33, BRONZE, n=6)                                            # 위 테두리 (가는 솔기)
    for j in range(len(top)):
        m.tri(ctr, top[j], top[(j + 1) % len(top)], BRONZE)
    # 챙 (앞쪽 반원, 아래로 기울어짐)
    inner, outer = [], []
    for k in range(-11, 12):
        f = k / 11 * np.radians(62); c, s = np.cos(f), np.sin(f)
        p0 = np.array([0.002 + 0.097 * c ** (2 / 2.2), 1.706, 0.092 * np.sign(s) * abs(s) ** (2 / 2.2)])
        out = nrm(np.array([c, 0, s * 0.8])) * (0.058 * c ** 0.6 + 0.004)
        inner.append(p0); outer.append(p0 + out + np.array([0, -0.045 * c ** 0.6, 0]))
    th = np.array([0, 0.007, 0])
    for j in range(len(inner) - 1):
        m.quad(inner[j], inner[j + 1], outer[j + 1], outer[j], BRONZE_DK)
        m.quad(inner[j] + th, outer[j] + th, outer[j + 1] + th, inner[j + 1] + th, BRONZE_HI)
        m.quad(outer[j], outer[j + 1], outer[j + 1] + th, outer[j] + th, BRONZE_DK)
    for j in range(3, len(inner) - 3, 2):                                                                 # 챙 위 잎 장식 (두 줄)
        for t in (0.62,):
            p = inner[j] * (1 - t) + outer[j] * t + th * 1.6
            d = nrm(outer[j] - inner[j])
            gellip(m, p, (d, (0, 1, 0), np.cross(d, (0, 1, 0))), (0.012, 0.0022, 0.004), BRONZE_HI, seg=8, rings=4)
    # 턱끈 (띠 앞쪽) + 양옆 단추
    strap = [ring(1.715, 0.002, 0, 0.0925, 0.0985, 0.106, n=32, p=2.2)[k] for k in list(range(25, 32)) + list(range(0, 8))]
    tube(m, strap, [0.0045] * len(strap), BRONZE_HI, n=5)
    for s in (-1, 1):
        gellip(m, (0.0, 1.716, s * 0.09), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.007, 0.007, 0.004), BRONZE_HI, seg=8, rings=4)
    # 모표: 독수리 (방패 몸 + 펼친 날개 + 머리)
    fx = 0.126; I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    gellip(m, (fx, 1.782, 0), I, (0.006, 0.016, 0.01), BRONZE_HI, seg=10, rings=5)
    for s in (-1, 1):
        d = nrm(np.array([0, 0.55, s * 1.0]))
        gellip(m, (fx - 0.004, 1.791, s * 0.02), ((1, 0, 0), d, np.cross((1, 0, 0), d)), (0.004, 0.022, 0.007), BRONZE_HI, seg=10, rings=4)
    gellip(m, (fx + 0.002, 1.8, 0), I, (0.005, 0.005, 0.005), BRONZE_HI, seg=8, rings=4)


def statue_base(m):
    """발 밑 청동 판 (모서리 둥근 판)."""
    pts = []
    for k in range(28):
        f = 2 * np.pi * k / 28; c, s = np.cos(f), np.sin(f)
        pts.append((0.02 + 0.33 * np.sign(c) * abs(c) ** 0.12, 0.29 * np.sign(s) * abs(s) ** 0.12))
    m.prism(pts, -0.055, 0.0, BRONZE, top=BRONZE)


def build_statue():
    m = Mesh()
    leg(m, 1); leg(m, -1); torso(m); arms(m); statue_base(m)
    h = Mesh(); head(h); cap(h)
    off = len(m.p); m.p += [p + np.array([0.0, -0.012, 0.0]) for p in h.p]; m.c += h.c; m.i += [i + off for i in h.i]
    return m


# ── 받침·명판·비석·울타리·담 (실제 크기, m) ─────────────────────────────────────────
SH_W, SH_D = 2.65, 2.65          # 대석 (앞뒤 = x, 옆 = z)
Y_SH0, Y_SH1 = 0.9, 5.4
K = 3.66 / 1.86                 # 사람 크기 → 동상 크기


def stone_box(m, c, size, col, gap=0.0):
    x, y, z = c; w, h, d = size
    m.box((x, y, z), (w - gap, h, d - gap), col)


def tone(col, k=0.03): return mix(col, rng.choice([np.zeros(3), np.ones(3)]), rng.uniform(0, k))


def pedestal(st, br):
    stone_box(st, (0.0, 0.15, 0.0), (3.8, 0.45, 3.8), GRANITE_B)                                  # 아래 지대석
    stone_box(st, (0.0, 0.6, 0.0), (3.2, 0.3, 3.2), GRANITE)                                    # 둘째 단
    st.box((0.0, 0.88, 0.0), (3.2 - 0.06, 0.02, 3.2 - 0.06), JOINT)
    # 대석: 8줄. 네 면 모두 좁은 돌·넓은 가운데 돌·좁은 돌 세 칸 (세로 줄눈 둘이 위아래로 곧게 이어져요)
    courses = 7; h = (Y_SH1 - Y_SH0) / courses
    st.box((0.0, Y_SH0, 0.0), (SH_W - 0.03, Y_SH1 - Y_SH0, SH_D - 0.03), JOINT)                  # 줄눈 속
    for i in range(courses):
        y0 = Y_SH0 + i * h
        st.box((0.0, y0 + 0.01, 0.0), (SH_W, h - 0.02, SH_D), tone(GRANITE))
    for sx in (1, -1):
        for zz in (-0.22 * SH_D, 0.22 * SH_D):
            st.box((sx * (SH_W / 2 + 0.002), Y_SH0, zz), (0.006, Y_SH1 - Y_SH0, 0.02), JOINT)
    for sz in (1, -1):
        for xx in (-0.22 * SH_W, 0.22 * SH_W):
            st.box((xx, Y_SH0, sz * (SH_D / 2 + 0.002)), (0.02, Y_SH1 - Y_SH0, 0.006), JOINT)
    # 얇은 덮개돌 하나 + 동상 받침돌 하나
    st.box((0.0, Y_SH1, 0.0), (SH_W + 0.02, 0.16, SH_D + 0.02), GRANITE_B)
    st.box((0.0, Y_SH1 + 0.16, 0.0), (1.85, 0.26, 1.85), GRANITE)
    top = Y_SH1 + 0.42
    # 정면 가운데 칸: 위 돌에 국제연합 휘장, 아래 돌에 세 줄 글 — 조금 짙은 돌 판에 얕게 새김
    fx = SH_W / 2; pw = 0.44 * SH_D - 0.04
    cy = Y_SH1 - 1.5 * h                                                                          # 위에서 둘째 단 가운데 돌 전체
    st.box((fx + 0.004, cy - (h - 0.02) / 2, 0.0), (0.008, h - 0.02, pw), DARK_PANEL)
    def circle(r, y0, x0, n=40): return [np.array([x0, y0 + r * np.sin(t), r * np.cos(t)]) for t in np.linspace(0, 2 * np.pi, n + 1)]
    for r in (0.22, 0.2):
        tube(st, circle(r, cy, fx + 0.009), [0.007] * 41, CARVE, n=5)
    for r in (0.06, 0.11, 0.155):
        tube(st, circle(r, cy + 0.012, fx + 0.009, 32), [0.0045] * 33, CARVE, n=4)
    for ang in np.linspace(0, np.pi, 4, endpoint=False):
        p0 = np.array([fx + 0.009, cy + 0.012, 0.0]); d = np.array([0, np.sin(ang), np.cos(ang)])
        tube(st, [p0 - d * 0.155, p0 + d * 0.155], [0.0045, 0.0045], CARVE, n=4)
    for t in np.linspace(0.15 * np.pi, 0.85 * np.pi, 9):                                         # 아래쪽 월계수 잎 (양쪽)
        for sgn in (-1, 1):
            c = np.array([fx + 0.01, cy - 0.185 * np.sin(t) * 0.9, sgn * 0.185 * np.cos(t * 0.5 + 0.2)])
            gellip(st, c, ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.004, 0.012, 0.022), CARVE, seg=6, rings=3)
    ty = Y_SH1 - 2.5 * h                                                                          # 셋째 단 가운데 돌 전체
    st.box((fx + 0.004, ty - (h - 0.02) / 2, 0.0), (0.008, h - 0.02, pw), DARK_PANEL)
    for yy, span in [(ty + 0.15, 0.7), (ty, 0.86), (ty - 0.15, 0.78)]:                            # 새긴 글줄 (가는 밝은 줄)
        z = -span / 2
        while z < span / 2 - 0.02:
            wl = min(rng.uniform(0.05, 0.16), span / 2 - z)
            st.box((fx + 0.009, yy - 0.025, z + wl / 2), (0.004, 0.05, wl), CARVE); z += wl + 0.03
    return top


def front_stone(st):
    """대석 앞(보는 사람의 오른쪽), 낮은 흰 화강암 블록 앞면에 박힌 검은 돌판 (새긴 글줄)."""
    x0, zc, Lz = 2.42, -2.25, 2.8; zp = -1.95
    st.box((x0, 0.15, zc), (0.9, 1.0, Lz), GRANITE)
    st.box((x0, 1.15, zc), (0.94, 0.07, Lz + 0.04), GRANITE_B)
    fx = x0 + 0.45
    st.box((fx + 0.01, 0.24, zp), (0.02, 0.9, 2.04), BLACK_STONE)
    for r in range(10):
        yy = 1.04 - r * 0.078; z = -0.92
        while z < 0.9:
            wl = min(rng.uniform(0.08, 0.3), 0.92 - z)
            st.box((fx + 0.022, yy, zp + z + wl / 2), (0.004, 0.024, wl), ENGRAVE); z += wl + 0.035


def fence_run(st, a, b, n):
    """검은 쇠 울타리 한 줄(위에서 본 두 점 a·b = (x, z)): 네모 기둥 n+1 개 + 위·아래 가로대 + 칸마다 십자(十) 테두리에 네 귀 작은 네모가 든 무늬 셋."""
    a, b = np.array(a, float), np.array(b, float); L_ = float(np.hypot(*(b - a))); d = (b - a) / L_; H = 0.95; y0, y1 = 0.3, 0.15 + H - 0.05
    T = lambda u, y: (a[0] + d[0] * u, y, a[1] + d[1] * u); yaw = float(np.arctan2(d[0], d[1]))
    posts = np.linspace(0, L_, n + 1)
    for u in posts:
        q = T(u, 0.15); st.box(q, (0.1, H + 0.08, 0.1), IRON, yaw); st.box((q[0], 0.15 + H + 0.08, q[2]), (0.14, 0.04, 0.14), IRON, yaw)
    for yy in (y0, y1):
        st.beam(T(0, yy), T(L_, yy), 0.035, 0.03, IRON)
    def bar(p, q): st.beam(T(*p), T(*q), 0.02, 0.02, IRON)
    ym = (y0 + y1) / 2; hh = (y1 - y0) / 2 - 0.04
    for a_, b_ in zip(posts, posts[1:]):
        L = b_ - a_ - 0.1; k_ = max(1, round(L / 0.8)); w = L / k_; zs = a_ + 0.05
        for k in range(k_):
            za, zb = zs + k * w + 0.04, zs + (k + 1) * w - 0.04; zm = (za + zb) / 2; ww = zb - za
            hy = hh / 3; hz = ww / 6
            cross = [(za, ym - hy), (zm - hz, ym - hy), (zm - hz, ym - hh), (zm + hz, ym - hh), (zm + hz, ym - hy), (zb, ym - hy),
                     (zb, ym + hy), (zm + hz, ym + hy), (zm + hz, ym + hh), (zm - hz, ym + hh), (zm - hz, ym + hy), (za, ym + hy)]
            for p, q in zip(cross, cross[1:] + cross[:1]):
                bar(p, q)
            q_ = ww * 0.11
            for sz in (-1, 1):                                                                     # 네 귀 작은 네모
                for sy in (-1, 1):
                    cz = zm + sz * (hz + (ww / 2 - hz) / 2); cy = ym + sy * (hy + (hh - hy) / 2)
                    sq = [(cz - q_, cy - q_), (cz + q_, cy - q_), (cz + q_, cy + q_), (cz - q_, cy + q_)]
                    for p, q in zip(sq, sq[1:] + sq[:1]):
                        bar(p, q)
            bar((za - 0.04, ym), (za, ym)); bar((zb, ym), (zb + 0.04, ym))


def fence(st):
    """단 앞변을 두른 울타리: 앞줄 다섯 칸, 북쪽 끝은 담까지 꺾이고, 남쪽은 조금 나온 뒤 담 끝까지 돌아가요(정면 사진과 위성사진)."""
    fence_run(st, (5.45, 3.95), (5.45, -7.95), 5); fence_run(st, (5.45, 3.95), (-1.6, 3.95), 3)
    fence_run(st, (6.15, -8.2), (6.15, -12.35), 2); fence_run(st, (6.15, -12.35), (-1.9, -12.35), 4)


def back_wall(st, br):
    """뒤쪽 화강암 담(정면 사진 두 장과 위성사진). 보는 사람 왼쪽(+z)은 짧고 낮은 담과 검은 판 둘, 그 끝에 거친 돌 토막. 오른쪽(-z)은 낮은 담 → 한 단 높은 담과 부조판 하나 → 앞으로 나온 높은 담 → 남쪽 끝까지 낮은 담."""
    x = -2.6
    def wall(z0, z1, H, cap=0.1):
        st.box((x, 0.15, (z0 + z1) / 2), (0.6, H, z1 - z0), GRANITE_B)
        for z in np.arange(z0 + 1.2, z1 - 0.1, 1.2):
            st.box((x + 0.302, 0.15, z), (0.006, H, 0.02), JOINT)
        st.box((x + 0.302, 0.15 + H * 0.5, (z0 + z1) / 2), (0.006, 0.02, z1 - z0), JOINT)
        st.box((x, 0.15 + H, (z0 + z1) / 2), (0.64, cap, z1 - z0 + 0.04), GRANITE)
    wall(1.2, 3.0, 1.3); wall(-2.9, 1.2, 1.45); wall(-8.6, -2.9, 1.85, cap=0.05); wall(-12.6, -10.4, 0.95)
    for z in (1.72, 2.5):                                                                          # 대석 왼쪽 검은 판 둘
        st.box((x + 0.302, 0.95, z), (0.012, 0.22, 0.6), BLACK_STONE)
    for r in range(4):                                                                             # 왼쪽 끝 거친 돌 토막
        for k in range(3):
            st.box((x - 0.1 + 0.02 * ((r + k) % 2), 0.15 + 0.38 * r, 3.24 + 0.5 * k), (0.62, 0.365, 0.485), tone(GRANITE_B))
    st.box((x + 0.75, 0.15, -9.5), (2.1, 2.05, 1.8), GRANITE_B); st.box((x + 0.75, 2.2, -9.5), (2.16, 0.07, 1.86), GRANITE)   # 앞으로 나온 높은 담
    for yy in (0.62, 1.1, 1.58):
        st.box((x + 0.75, yy, -9.5), (2.108, 0.018, 1.808), JOINT)
    st.box((x + 1.1, 1.35, -8.597), (0.6, 0.3, 0.012), BLACK_STONE)
    for zp in (-4.72, -7.28):                                                                      # 부조판 양옆 화강암 테 (담 면과 거의 같게)
        st.box((x + 0.01, 0.15, zp), (0.62, 1.86, 0.16), GRANITE)
    I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for zc in (-6.0,):
        y0, y1, Wd = 0.5, 1.92, 2.36
        br.box((x + 0.31, y0, zc), (0.05, y1 - y0, Wd), BRONZE_RELIEF)
        for yy in (y0, y1 - 0.05):
            br.box((x + 0.34, yy, zc), (0.03, 0.05, Wd), BRONZE_RELIEF_HI)
        for zz in (zc - Wd / 2 + 0.02, zc + Wd / 2 - 0.02):
            br.box((x + 0.34, y0, zz), (0.03, y1 - y0, 0.05), BRONZE_RELIEF_HI)
        bx = x + 0.36
        for k in range(3):                                                                         # 상륙정: 앞이 뾰족한 얇은 쐐기 + 파도
            zz = zc - 0.62 + k * 0.62; yb = y0 + 0.1 + 0.03 * k
            hull = [(zz - 0.27, yb), (zz + 0.18, yb), (zz + 0.3, yb + 0.1), (zz + 0.18, yb + 0.17), (zz - 0.27, yb + 0.17)]
            lo = [np.array([bx - 0.015, yv, zv]) for zv, yv in hull]; hi = [p + np.array([0.03, 0, 0]) for p in lo]
            for j in range(len(hull)):
                br.quad(lo[j], lo[(j + 1) % len(hull)], hi[(j + 1) % len(hull)], hi[j], BRONZE_RELIEF_HI)
            flat(br, hi, BRONZE_RELIEF_HI)
            tube(br, [np.array([bx, y0 + 0.07, zz - 0.3]), np.array([bx, y0 + 0.1, zz]), np.array([bx, y0 + 0.07, zz + 0.3])], [0.012, 0.015, 0.012], BRONZE_RELIEF_HI, n=5)
        for k in range(12):                                                                        # 앞으로 기울어 나아가는 병사들 (크기·높이 섞음)
            zz = zc - 0.85 + k * 0.155 + rng.uniform(-0.04, 0.04); sc = rng.uniform(0.75, 1.15); yb = y0 + 0.32 + rng.uniform(0, 0.22)
            lean = rng.uniform(0.15, 0.35)
            dirv = nrm(np.array([0.0, 1.0, lean]))
            hip = np.array([bx, yb + 0.14 * sc, zz])
            gellip(br, hip + dirv * 0.18 * sc, ((1, 0, 0), dirv, np.cross((1, 0, 0), dirv)), (0.04, 0.17 * sc, 0.055 * sc), BRONZE_RELIEF_HI, seg=8, rings=4)
            gellip(br, hip + dirv * 0.4 * sc + np.array([0.02, 0, 0]), I, (0.03, 0.048 * sc, 0.04 * sc), BRONZE_RELIEF_HI, seg=8, rings=4)
            tube(br, [hip, np.array([bx, yb - 0.02, zz + 0.09])], [0.022 * sc, 0.018 * sc], BRONZE_RELIEF_HI, n=5)      # 앞다리
            tube(br, [hip, np.array([bx, yb - 0.02, zz - 0.07])], [0.022 * sc, 0.018 * sc], BRONZE_RELIEF_HI, n=5)     # 뒷다리
            gun0 = hip + dirv * 0.22 * sc + np.array([0.03, 0, 0])
            tube(br, [gun0, gun0 + nrm(np.array([0, 0.5, 1.0])) * 0.32 * sc], [0.007, 0.007], BRONZE_RELIEF_HI, n=4)
        gellip(br, (bx, y1 - 0.27, zc + 0.55), I, (0.03, 0.16, 0.36), BRONZE_RELIEF_HI, seg=10, rings=5)   # 하늘의 연기 덩어리


DECK = 0.38                                                                                       # 단 높이(마당 바닥에서)
def plaza(st):
    """동상 단: 마당보다 한 단 높은 네모 판돌 바닥과 앞변의 화강석 턱. 여기서 y = 0.15 가 단 윗면이에요(아래는 땅속까지)."""
    for x0, x1, z0, z1 in ((-3.0, 5.75, -8.1, 4.6), (-3.0, 6.45, -12.7, -8.1)):
        st.box(((x0 + x1) / 2, -0.6, (z0 + z1) / 2), (x1 - x0, 0.73, z1 - z0), GRANITE_B)
        for x in np.arange(x0, x1 - 0.4, 0.9):
            for z in np.arange(z0, z1 - 0.01, 0.9):
                w = min(0.9, x1 - 0.36 - x); d = min(0.9, z1 - z)
                if w > 0.05: st.box((x + w / 2, 0.12, z + d / 2), (w - 0.02, 0.03, d - 0.02), PAVE if (int(x / 0.9) + int(z / 0.9)) % 2 else PAVE_B)
        for z in np.arange(z0, z1 - 0.01, 1.05):                                                   # 앞변 턱돌
            d = min(1.05, z1 - z); st.box((x1 - 0.17, -0.25, z + d / 2), (0.36, 0.415, d - 0.015), GRANITE)


def place(mesh, scale=1.0, lift=0.0):
    P = np.array(mesh.p, float) * scale; P[:, 1] += lift
    co, si = np.cos(YAW), np.sin(YAW)
    X = P[:, 0] * co + P[:, 2] * si; Z = -P[:, 0] * si + P[:, 2] * co
    P[:, 0], P[:, 2] = X, Z
    mesh.p = [p for p in P]
    return mesh


def bronze_material(path):
    """두 번째 메시(청동)의 재질을 금속 청동으로 바꿔 다시 씁니다 (BIN 은 그대로)."""
    js, bin_ = read_glb(path)
    js["materials"].append({"name": "bronze", "doubleSided": True,
                            "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.55, "roughnessFactor": 0.45}})
    for prim in js["meshes"][1]["primitives"]:
        prim["material"] = len(js["materials"]) - 1
    jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bin_)))
        f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
        f.write(struct.pack("<I4s", len(bin_), b"BIN" + bytes(1))); f.write(bin_)


def main(out):
    st, br = Mesh(), Mesh()
    plaza(st); top = pedestal(st, br); front_stone(st); fence(st); back_wall(st, br)
    statue = build_statue()
    place(statue, K, top + 0.055 * K)
    for p, c in zip(statue.p, statue.c): br.p.append(p); br.c.append(c)
    n0 = len(br.i); off = len(br.p) - len(statue.p)
    br.i += [i + off for i in statue.i]
    st.p = [p + np.array([0.0, DECK - 0.15, 0.0]) for p in st.p]; br.p = [p + np.array([0.0, DECK - 0.15, 0.0]) for p in br.p]      # 단 윗면이 마당에서 DECK 만큼
    place(st);
    # br 의 받침 쪽 청동(휘장·명판·부조)은 아직 돌리지 않았어요 — 동상 점은 이미 돌렸으니 그 앞부분만 돌려요
    P = np.array(br.p, float); nb = off
    co, si = np.cos(YAW), np.sin(YAW)
    X = P[:nb, 0] * co + P[:nb, 2] * si; Z = -P[:nb, 0] * si + P[:nb, 2] * co; P[:nb, 0], P[:nb, 2] = X, Z
    br.p = [p for p in P]
    packs = [_pack(st, "macarthur stone"), _pack(br, "macarthur bronze")]
    nodes = [{"name": "macarthur stone", "mesh": 0, "translation": packs[0][4].tolist(), "scale": [packs[0][5]] * 3},
             {"name": "macarthur bronze", "mesh": 1, "translation": packs[1][4].tolist(), "scale": [packs[1][5]] * 3}]
    for nm, pk in zip(("stone", "bronze"), packs):
        print(nm, "tris", sum(len(g) for g in pk[2]), "verts", len(pk[0]), "size", np.round(pk[6], 2))
    _write_packed(out, "macarthur-statue", packs, nodes, [0, 1])
    bronze_material(out)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "assets/macarthur-statue/macarthur-statue.glb")
