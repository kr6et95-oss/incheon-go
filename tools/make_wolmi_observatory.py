"""월미전망대(월미산 꼭대기의 유리 전망대)를 코드로 만듭니다. (AI 생성 아님)

사진(위키미디어 공용 "월미전망대.jpg", 모양만 보고 모델에 넣지 않음)을 보고 큰 짜임을 따랐어요:
  - 아래는 짙은 색 기둥(가운데 몸통), 그 둘레를 감아 오르는 바깥 계단(하얀 난간)
  - 위로 갈수록 넓어지는 거꾸로 선 원뿔 모양 유리 몸통(20면, 세로 창살·가로 띠), 안에는 가운데 나선 계단과 층 바닥
  - 꼭대기는 유리 난간을 두른 옥상 전망 마당과 둥근 유리 카페, 그 위 흰 차양 지붕과 기둥
  - 맨 위에 비스듬히 걸린 커다란 흰 고리(달 모양)와 바퀴살, 오른쪽의 작은 갈고리 모양 장식
치수는 사진 속 사람·난간 크기로 어림했어요(유리 몸통 아래 지름 약 10 m·위 약 14 m, 차양 지붕까지 약 22 m).
좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 원점은 전망대 가운데 광장 바닥.
  - 지도용: python tools/make_wolmi_observatory.py assets/wolmi-observatory/wolmi-observatory.glb
  - 걸어 보기(tools/make_walk_observatory.py)는 tower() 로 걷는 곳·보기만 하는 곳·유리를 따로 받아 써요.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix

K = {k: hexcol(v) for k, v in dict(
    glass="#8cc9db", glass2="#6fb3c9", steel="#e9eef0", steel2="#cfd8dc", white="#f7f8f6", cream="#ece4d0", cream2="#d9cfb8",
    core="#3d4248", core2="#2f3338", floor="#cfd3d2", floor2="#bfc5c4", deck="#c9c2b2", deck2="#b8b09f", stair="#e6e9e8", tread="#9ea5a8",
    poster="#2f7fbf", poster2="#3aa7a0", red="#d83a2e", lamp="#fff3c8", plaza="#d8d2c4", plaza2="#c9c2b2", plaza3="#b9b1a0", wood="#a07a55",
    pole="#5a6066", scope="#3f6fb5", scope2="#2c3e50").items()}

Y0, Y1, Y2, Y3 = 7.8, 13.0, 18.5, 21.5          # 입구층 · 가운데층 · 옥상(카페) · 카페 지붕
CB, CT = 7.55, 18.5                              # 유리 원뿔 아래·위 높이
R_CORE, R_WELL = 1.8, 2.8                        # 가운데 기둥 · 계단 구멍 반지름
NF = 20                                          # 원뿔 면 수
def rc(y): return 5.2 + (7.2 - 5.2) * (y - CB) / (CT - CB)     # 원뿔 반지름 (높이 y)
def P(r, a, y): return np.array([r * math.cos(a), y, r * math.sin(a)])

def annulus(mm, r0, r1, y, a0, a1, n, colf, down=False):
    for i in range(n):
        t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        q = (P(r0, t0, y), P(r1, t0, y), P(r1, t1, y), P(r0, t1, y))
        mm.quad(*(q[::-1] if down else q), colf(i))
def band(mm, r0, y0, r1, y1, n, col, a0=0.0, a1=2 * math.pi):
    for i in range(n):
        t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        mm.quad(P(r0, t0, y0), P(r0, t1, y0), P(r1, t1, y1), P(r1, t0, y1), col)
def wedge(mm, r0, r1, a0, a1, y_top, th, col, top=None):
    """부채꼴 디딤판 (윗면 y_top, 두께 th)."""
    A = [P(r0, a0, y_top), P(r1, a0, y_top), P(r1, a1, y_top), P(r0, a1, y_top)]
    B = [p - np.array([0, th, 0]) for p in A]
    mm.quad(*A, top or col); mm.quad(*B[::-1], col)
    for j in range(4): mm.quad(A[j], B[j], B[(j + 1) % 4], A[(j + 1) % 4], col)
def rail_along(mm, pts, h, col, post_every=3, w=0.06):
    for k in range(len(pts) - 1):
        mm.beam(pts[k] + [0, h, 0], pts[k + 1] + [0, h, 0], w, w, col)
        if k % post_every == 0: mm.beam(pts[k], pts[k] + [0, h, 0], 0.045, 0.045, col)
    mm.beam(pts[-1], pts[-1] + [0, h, 0], 0.045, 0.045, col)

STAIR_IN = {}                                    # 안쪽 나선 계단 자료 (걸어 보기에서 조각 자리 잡을 때 써요)
EXT = {}
def tower(W, V, G):
    """W: 걷는 곳(바닥·계단·기둥) · V: 보기만(창살·띠·지붕·고리·난간) · G: 유리(걸어 보기에서 비치게)."""
    # ── 가운데 기둥(아래 몸통): 짙은 색, 안내판 ──
    V.cyl((0, 0), R_CORE, R_CORE, 0.0, CB, K["core"], seg=24, cap=False)
    for a, col in ((0.3, K["poster"]), (0.75, K["poster2"]), (3.6, K["poster"])):
        c = P(R_CORE + 0.04, a, 0.5); V.box((c[0], 0.5, c[2]), (0.9, 1.9, 0.06), col, yaw=-a + math.pi / 2)
    d = P(R_CORE + 0.03, 2.2, 0.0); V.box((d[0], 0.0, d[2]), (1.1, 2.3, 0.06), K["core2"], yaw=-2.2 + math.pi / 2)   # 문
    # 원뿔 밑면(아래에서 보이는 천장)
    annulus(V, R_CORE, rc(CB), CB - 0.02, 0, 2 * math.pi, NF, lambda i: K["steel2"], down=True)
    V.cyl((0, 0), R_CORE + 0.2, R_CORE + 0.2, CB - 0.35, CB, K["steel"], seg=24, cap=False)
    # ── 층 바닥: 입구층·가운데층은 계단 구멍(R_WELL)을 둔 둥근 고리, 옥상은 카페까지 ──
    tile = lambda i: K["floor"] if i % 2 else K["floor2"]
    # 입구층: 계단 구멍 안쪽(계단 밑)은 보기만 해요 — 걷는 지도에서 한 칸에 층이 너무 많아지지 않게
    annulus(W, R_WELL, rc(Y0) - 0.06, Y0, 0, 2 * math.pi, 40, tile); annulus(V, 0.42, R_WELL, Y0, 0, 2 * math.pi, 40, tile)
    annulus(W, R_WELL, rc(Y1) - 0.06, Y1, 0, 2 * math.pi, 40, tile)
    annulus(W, R_WELL, 7.12, Y2, 0, 2 * math.pi, 48, lambda i: K["deck"] if i % 2 else K["deck2"])
    for y in (Y1, Y2):                                                             # 바닥판 아래면·두께
        annulus(V, R_WELL, rc(y) - 0.06 if y < Y2 else 7.12, y - 0.32, 0, 2 * math.pi, 40, lambda i: K["steel2"], down=True)
        band(V, R_WELL, y - 0.32, R_WELL, y, 40, K["white"])
    # ── 가운데 나선 계단 (입구층 → 가운데층 → 옥상), 하얀 철골 + 회색 디딤판 ──
    rise1, n1 = (Y1 - Y0) / 27, 27; rise2, n2 = (Y2 - Y1) / 29, 29; da = math.radians(13.0)
    a = 0.0; y = Y0; steps = []
    for rise, n in ((rise1, n1), (rise2, n2)):
        for k in range(n):
            y += rise
            # 걷는 쪽은 얇은 디딤판만(옆면이 벽으로 잡히지 않게), 두께와 가운데 쪽은 보기만
            wedge(W, 1.2, R_WELL - 0.04, a, a + da * 1.04, y, 0.03, K["stair"], top=K["tread"])
            wedge(V, 1.2, R_WELL - 0.04, a, a + da * 1.04, y - 0.035, 0.07, K["stair"])
            wedge(V, 0.42, 1.2, a, a + da * 1.04, y, 0.1, K["stair"], top=K["tread"])
            steps.append((a + da / 2, y)); a += da
    STAIR_IN.update(steps=steps, da=da)
    V.cyl((0, 0), 0.4, 0.4, Y0 - 0.3, Y2 + 1.0, K["steel"], seg=12)
    pts = [P(R_WELL - 0.1, s[0], s[1]) for s in steps]
    rail_along(V, pts, 0.95, K["white"], post_every=2)
    for y in (Y1, Y2):                                                              # 계단 구멍 둘레 유리 난간 (계단이 닿는 쪽은 열어 둬요)
        a_end = [s for s in steps if abs(s[1] - y) < 0.12][0][0] if any(abs(s[1] - y) < 0.12 for s in steps) else steps[-1][0]
        for i in range(36):
            t0, t1 = 2 * math.pi * i / 36, 2 * math.pi * (i + 1) / 36
            mid = (t0 + t1) / 2; dd = math.atan2(math.sin(mid - a_end), math.cos(mid - a_end))
            if -0.9 < dd < 0.5: continue
            G.quad(P(R_WELL + 0.05, t0, y), P(R_WELL + 0.05, t1, y), P(R_WELL + 0.05, t1, y + 1.0), P(R_WELL + 0.05, t0, y + 1.0), K["glass"])
            V.beam(P(R_WELL + 0.05, t0, y + 1.0), P(R_WELL + 0.05, t1, y + 1.0), 0.05, 0.05, K["white"])
    # ── 바깥 계단: 광장에서 입구층까지 기둥 둘레를 감아 올라가요 ──
    ne = 41; rise_e = Y0 / ne; dae = math.radians(7.4); a0e = math.radians(150.0); r0e, r1e = 5.75, 7.0
    ext = []
    for k in range(ne):
        ak = a0e + k * dae; yk = (k + 1) * rise_e
        wedge(W, r0e, r1e, ak, ak + dae * 1.05, yk, 0.14, K["stair"], top=K["tread"]); ext.append((ak + dae / 2, yk))
        if k % 6 == 3: V.beam(P((r0e + r1e) / 2, ak, 0.0), P((r0e + r1e) / 2, ak, yk - 0.14), 0.22, 0.22, K["steel2"])
    ae = a0e + ne * dae
    wedge(W, rc(Y0) + 0.02, r1e, ae, ae + math.radians(14), Y0, 0.25, K["stair"], top=K["tread"])      # 문 앞 마당 (입구층과 이어져요)
    V.beam(P((4.95 + r1e) / 2, ae + math.radians(7), 0.0), P((4.95 + r1e) / 2, ae + math.radians(7), Y0 - 0.25), 0.3, 0.3, K["steel2"])
    EXT.update(start=a0e, end=ae, r=(r0e + r1e) / 2)
    for rr in (r0e + 0.05, r1e - 0.05):
        pts = [P(rr, s[0], s[1]) for s in ext] + [P(rr, ae + math.radians(12), Y0)]
        rail_along(V, pts, 1.0, K["white"], post_every=2)
        rail_along(V, pts, 0.5, K["white"], post_every=99, w=0.04)
    for k in range(0, ne - 1, 2):                                                    # 바깥쪽 유리 난간 판
        (aa, ya), (ab, yb) = ext[k], ext[k + 2] if k + 2 < ne else ext[-1]
        G.quad(P(r1e - 0.05, aa, ya + 0.1), P(r1e - 0.05, ab, yb + 0.1), P(r1e - 0.05, ab, yb + 0.95), P(r1e - 0.05, aa, ya + 0.95), K["glass"])
    # ── 유리 원뿔: 20면 유리, 세로 창살, 가로 띠 ──
    hs = [CB, 10.3, Y1 - 0.35, Y1 + 0.02, 15.7, CT]
    for f in range(NF):
        t0, t1 = 2 * math.pi * f / NF, 2 * math.pi * (f + 1) / NF
        for y0_, y1_ in zip(hs[:-1], hs[1:]):
            if abs(y0_ - (Y1 - 0.35)) < 1e-6: continue                              # 가운데층 바닥 띠 자리
            G.quad(P(rc(y0_), t0, y0_), P(rc(y0_), t1, y0_), P(rc(y1_), t1, y1_), P(rc(y1_), t0, y1_), K["glass"] if f % 2 else K["glass2"])
        V.beam(P(rc(CB) + 0.04, t0, CB), P(rc(CT) + 0.04, t0, CT), 0.16, 0.16, K["steel"])
    for y in (10.3, 15.7):
        for f in range(NF):
            t0, t1 = 2 * math.pi * f / NF, 2 * math.pi * (f + 1) / NF
            V.beam(P(rc(y) + 0.05, t0, y), P(rc(y) + 0.05, t1, y), 0.1, 0.12, K["steel"])
    band(V, rc(Y1 - 0.38) + 0.06, Y1 - 0.38, rc(Y1 + 0.02) + 0.06, Y1 + 0.02, NF, K["white"])          # 가운데층 띠
    band(V, rc(CB) + 0.06, CB - 0.3, rc(CB + 0.25) + 0.06, CB + 0.25, NF, K["white"])                    # 아래 띠
    band(V, 7.25, CT - 0.35, 7.25, CT + 0.02, NF * 2, K["white"])                                      # 옥상 가장자리 띠
    annulus(V, rc(CT) + 0.02, 7.25, CT + 0.02, 0, 2 * math.pi, NF * 2, lambda i: K["white"])
    # 옥상 유리 난간
    for i in range(48):
        t0, t1 = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
        G.quad(P(7.15, t0, Y2), P(7.15, t1, Y2), P(7.15, t1, Y2 + 1.15), P(7.15, t0, Y2 + 1.15), K["glass"])
        V.beam(P(7.15, t0, Y2 + 1.15), P(7.15, t1, Y2 + 1.15), 0.08, 0.08, K["steel"])
        if i % 3 == 0: V.beam(P(7.15, t0, Y2), P(7.15, t0, Y2 + 1.15), 0.06, 0.06, K["steel"])
    # ── 옥상 카페: 둥근 유리 + 창살, 계산대·탁자, 빨간 달 무늬 ──
    for i in range(24):
        t0, t1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
        G.quad(P(4.1, t0, Y2), P(4.1, t1, Y2), P(4.1, t1, Y3), P(4.1, t0, Y3), K["glass2"])
        V.beam(P(4.12, t0, Y2), P(4.12, t0, Y3), 0.1, 0.1, K["steel"])
    V.cyl((0, 0), 4.15, 4.15, Y3 - 0.3, Y3, K["white"], seg=24, cap=False)
    a_c = 1.0; c = P(3.3, a_c, Y2); V.box((c[0], Y2, c[2]), (2.2, 1.0, 0.6), K["cream2"], yaw=-a_c + math.pi / 2, top=K["wood"])
    for a_t in (2.6, 3.4, 4.3, 5.2):
        c = P(3.2, a_t, Y2); V.cyl((c[0], c[2]), 0.05, 0.05, Y2, Y2 + 0.72, K["pole"], seg=6); V.cyl((c[0], c[2]), 0.42, 0.42, Y2 + 0.72, Y2 + 0.76, K["white"], seg=10)
    try:
        from shapely.geometry import Point
        import shapely
        moon = Point(0, 0).buffer(0.62, 24).difference(Point(0.26, 0.14).buffer(0.55, 24))
        a_m = 0.55; ex = np.array([-math.sin(a_m), 0, math.cos(a_m)]); n_ = np.array([math.cos(a_m), 0, math.sin(a_m)]); base = P(4.16, a_m, Y2 + 2.25)
        for tr in shapely.constrained_delaunay_triangles(moon).geoms:
            q = list(tr.exterior.coords)[:3]; V.tri(*[base + ex * u + np.array([0, v, 0]) + n_ * 0.01 for u, v in q], K["red"])
    except Exception:
        pass
    # ── 차양 지붕·기둥·불빛 ──
    W.cyl((0, 0), 4.6, 4.9, Y3, Y3 + 0.45, K["cream"], seg=40, top=K["white"])      # 걷는 쪽에 넣어 카메라가 지붕 위로 뚫고 나가지 않게
    annulus(V, 0.0, 4.6, Y3 - 0.01, 0, 2 * math.pi, 40, lambda i: K["cream2"], down=True)
    for i in range(20):
        c = P(4.88, 2 * math.pi * i / 20, Y3 + 0.2); V.box((c[0], Y3 + 0.12, c[2]), (0.18, 0.18, 0.18), K["lamp"])
    V.cyl((0, 0), 0.28, 0.16, Y3 + 0.45, Y3 + 4.4, K["steel"], seg=10)
    # ── 꼭대기 달 고리: 비스듬히(왼쪽이 높게) 걸린 넓은 흰 고리 + 바퀴살 ──
    RC, TL, CY = 6.1, math.radians(24.0), Y3 + 2.1
    def ring_pt(phi, dr=0.0, dn=0.0):
        x, z = (RC + dr) * math.cos(phi), (RC + dr) * math.sin(phi)
        p = np.array([x * math.cos(TL), CY - x * math.sin(TL), z]); n = np.array([math.sin(TL), math.cos(TL), 0.0])
        return p + n * dn
    phis = np.linspace(math.radians(95), math.radians(300), 42)
    for p0, p1 in zip(phis[:-1], phis[1:]):
        for (ra, na), (rb, nb) in (((-0.38, 0.16), (0.38, 0.16)), ((0.38, -0.16), (-0.38, -0.16)), ((0.38, 0.16), (0.38, -0.16)), ((-0.38, -0.16), (-0.38, 0.16))):
            V.quad(ring_pt(p0, ra, na), ring_pt(p1, ra, na), ring_pt(p1, rb, nb), ring_pt(p0, rb, nb), K["cream"])
    for e in (phis[0], phis[-1]):
        V.quad(ring_pt(e, -0.38, 0.16), ring_pt(e, 0.38, 0.16), ring_pt(e, 0.38, -0.16), ring_pt(e, -0.38, -0.16), K["cream2"])
    hub = np.array([0, Y3 + 3.6, 0])
    for phi in np.radians([135, 185, 235, 280]): V.beam(hub, ring_pt(phi, -0.35), 0.16, 0.16, K["white"])
    # 오른쪽 작은 갈고리 장식
    hc = np.array([5.25, Y3 + 0.55, 1.6]); hr = 0.85
    hp = [hc + np.array([hr * math.cos(t), hr * math.sin(t), 0]) for t in np.linspace(math.radians(-110), math.radians(160), 14)]
    for p0, p1 in zip(hp[:-1], hp[1:]): V.beam(p0, p1, 0.32, 0.3, K["cream"])
    V.beam(P(4.7, math.atan2(1.6, 5.25), Y3 + 0.2), hp[0], 0.2, 0.2, K["cream2"])

def plaza(W, V, rnd=None, r_out=17.0, gap=None):
    """꼭대기 광장: 둥근 돌 바닥(가운데 기둥 자리 빼고), 가장자리 낮은 담과 난간."""
    for j, (r0, r1) in enumerate(zip(np.linspace(R_CORE, r_out, 9)[:-1], np.linspace(R_CORE, r_out, 9)[1:])):
        annulus(W if r0 > 2.9 else V, r0, r1, 0.0, 0, 2 * math.pi, 48, lambda i, j=j: [K["plaza"], K["plaza2"]][(i + j) % 2] if j % 3 else K["plaza3"])
    if gap is None: band(V, r_out, -1.2, r_out, 0.45, 64, K["plaza3"]); annulus(V, r_out, r_out + 0.35, 0.45, 0, 2 * math.pi, 64, lambda i: K["plaza2"])
    for i in range(64):
        t0, t1 = 2 * math.pi * i / 64, 2 * math.pi * (i + 1) / 64
        if gap is not None:                                                    # 산책로로 나가는 어귀는 담과 난간을 틔워요
            if gap[0] < (t0 + t1) / 2 < gap[1]: band(V, r_out, -1.2, r_out, -0.02, 1, K["plaza3"], t0, t1); continue
            band(V, r_out, -1.2, r_out, 0.45, 1, K["plaza3"], t0, t1); band(V, r_out + 0.35, -1.2, r_out + 0.35, 0.45, 1, K["plaza3"], t0, t1); annulus(V, r_out, r_out + 0.35, 0.45, t0, t1, 1, lambda i: K["plaza2"])
        V.beam(P(r_out + 0.18, t0, 1.25), P(r_out + 0.18, t1, 1.25), 0.07, 0.07, K["pole"])
        if i % 2 == 0: V.beam(P(r_out + 0.18, t0, 0.45), P(r_out + 0.18, t0, 1.25), 0.06, 0.06, K["pole"])

def telescope(mm, x, z, yaw, y=0.0):
    """동전 망원경: 기둥 + 몸통 + 쌍안 대롱 (앞 = 바라보는 쪽 yaw)."""
    fx, fz = math.cos(yaw), -math.sin(yaw)
    mm.cyl((x, z), 0.09, 0.09, y, y + 1.05, K["pole"], seg=8)
    mm.box((x, y + 1.05, z), (0.36, 0.36, 0.36), K["scope"], yaw=yaw)
    for s in (-0.09, 0.09):
        a = np.array([x - fz * s, y + 1.24, z + fx * s]); mm.beam(a - np.array([fx, 0, fz]) * 0.25, a + np.array([fx, 0.15, fz]) * 0.45, 0.11, 0.11, K["scope2"])

if __name__ == "__main__":
    # 지도용: 광장을 산꼭대기 둥근 마당(높이 0.5) 위에 올리고, 둘레 숲·벤치·사람을 둬요
    from glbkit import ground, blob, tree as _tree, ribbon, smooth_path
    m = Mesh(); V = Mesh(); G = Mesh()
    tower(m, V, G); plaza(m, V, r_out=11.3)
    for mm in (V, G): n = len(m.p); m.p += mm.p; m.c += mm.c; m.i += [i + n for i in mm.i]
    m.p = [np.asarray(p, float) + np.array([0, 0.5, 0]) for p in m.p]
    m.cyl((0, 0), 11.5, 11.0, -1.0, 0.5, K["plaza3"], seg=40, top=None, cap=False)
    import figures as FG
    _rng2 = np.random.default_rng(99)
    def person(x, z, col, y=0.0):
        k = int(abs(x * 7.3 + z * 3.1)) % 9                                      # 걸어 보기의 이웃 장소에서 가까이 보여서, 걸어 보기 사람과 같은 모양으로
        FG.standing_person(m, x, y, z, np.arctan2(-z, x) + (k - 4) * .12, hexcol(col), hexcol(["#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#c9b79c"][k % 5]), skin=FG.SKIN[k % 3], hair=FG.HAIR[k % 4], scale=.72 if k == 2 else 1.0, pose=1 if k == 5 else 0, style=FG.HAIR_STYLES[k % len(FG.HAIR_STYLES)], sleeve="long", skirt=k in (3, 7))
    def bench(x, z, yaw=0.0):
        m.box((x, 0.9, z), (1.8, 0.08, 0.5), hexcol("#a07a55"), yaw=yaw); m.box((x, 0.5, z), (1.6, 0.4, 0.35), hexcol("#3b4148"), yaw=yaw)
    PCOL = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
    def _h(x, z):
        r = np.hypot(x, z); return 0.0 if r < 12 else -min(4.0, ((r - 12) / 20) ** 1.5 * 4)
    def _c(x, z, t):
        r = np.hypot(x, z)
        if r < 12.5: return hexcol("#d8d2c4")
        return mix(mix(hexcol("#6f9e4c"), hexcol("#8fbb63"), 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.4)), hexcol("#8d9a6a"), max(0, t - 0.8) / 0.2)
    ground(m, lambda th: 34 + 3 * np.sin(3 * th + 1) + 2 * np.sin(7 * th), hexcol("#7fae58"), hexcol("#8d9a6a"), rings=10, seg=56, hfun=_h, colfun=_c, y=-0.05, drop=0.6)
    ribbon(m, smooth_path([(0, 11.5), (4, 18), (12, 22), (18, 30)], n=16), 2.4, 0.02, hexcol("#d8cfb8"), hfun=_h)
    _sp = []
    while len(_sp) < 26:
        a = _rng2.uniform(0, 2 * np.pi); r = _rng2.uniform(15, 31); x, z = r * np.cos(a), r * np.sin(a)
        if any(np.hypot(x - p, z - q) < 4.5 for p, q in _sp) or (abs(np.arctan2(z, x) - 1.2) < 0.25 and r < 26): continue
        _sp.append((x, z)); _tree(m, x, z, _rng2, kind=_rng2.choice(["korpine", "round", "dark", "cherry"]), y0=_h(x, z) - 0.1)
    for a in np.linspace(0, 2 * np.pi, 7)[:-1]: bench(10.0 * np.cos(a + 0.3), 10.0 * np.sin(a + 0.3), -(a + 0.3) + np.pi / 2)
    for k in range(8):
        a = _rng2.uniform(0, 2 * np.pi); r = _rng2.uniform(8.5, 10.5); person(r * np.cos(a), r * np.sin(a), PCOL[k], y=0.5)
    m.save(sys.argv[1] if len(sys.argv) > 1 else "wolmi-observatory.glb", "wolmi-observatory")
