"""한옥·성곽 조각을 코드로 만드는 도우미. (AI 생성 아님, 2026-12-05)

glbkit.Mesh 위에서 씁니다. 좌표는 glbkit 과 같아요: x = 동쪽, y = 위, z = 남쪽(건물 앞).
- place(m, fn, x, z, yaw)   조각을 따로 만든 뒤 돌려서(yaw, 위에서 볼 때 반시계) 옮겨 붙임
- hall(...)                 기단 + 기둥 + 벽/문 + 팔작·맞배 지붕의 한옥 한 채
- sammun(...)               가운데가 솟은 삼문
- hongsalmun(...)           붉은 홍살문
- tile_wall(...)            기와를 얹은 담장
- fort_wall(...)            여장이 있는 돌 성벽, arch_gate(...) 무지개(아치) 문
- stele(...) lantern(...) big_tree(...) willow(...) cannon(...)
"""
import numpy as np
from glbkit import Mesh, hexcol, blob, mix, foliage_on, tree_mark

H = {k: hexcol(v) for k, v in dict(
    stone="#bdb6a6", stone2="#a8a192", stone3="#cfc8b9", stone4="#958c7b",
    wood="#7a4a32", wood2="#5c3523", pillar="#9a3d2c", plain="#8a6a4a", wall="#efe8d8", paper="#f4efe2", door="#9a6b45",
    reddoor="#a2412f", roof="#4a4f55", roof2="#3c4146", ridge="#2f3338", green="#3f7d6a", green2="#5a9c86",
    dark="#2b2a28", rafter="#7a3f2a", soffit="#3f7d6a", lime="#e9e4d8", plaque="#3b2c22", plaque2="#d9b25a", onggi="#6b3f26", onggi2="#4f2c1a", iron="#3a3d40", gold="#e8b923", gold2="#d9a01b", gold3="#f2cc4a").items()}

def V(x, y, z): return np.array([x, y, z], float)

def place(m, fn, x=0.0, z=0.0, yaw=0.0, y=0.0):
    """fn(t) 로 임시 Mesh t 에 만든 것을 yaw 만큼 돌리고 (x, y, z) 로 옮겨 m 에 붙입니다."""
    t = Mesh(); fn(t)
    co, si = np.cos(yaw), np.sin(yaw); n = len(m.p)
    for p in t.p:
        px, py, pz = p
        m.p.append(np.array([x + px * co + pz * si, y + py, z - px * si + pz * co]))
    m.c += t.c; m.i += [n + k for k in t.i]

def strip(m, a, b, w, col, up=0.06):
    """지붕 위 기와골: a→b 를 따라 살짝 띄운 얇은 띠 (삼각형 2개)."""
    a, b = np.array(a, float) + V(0, up, 0), np.array(b, float) + V(0, up, 0); d = b - a
    s = np.cross(d, V(0, 1, 0)); n = np.linalg.norm(s)
    s = V(w / 2, 0, 0) if n < 1e-6 else s / n * w / 2
    m.quad(a - s, b - s, b + s, a + s, col)

# ── 지붕 ─────────────────────────────────────────────────────────────
def roof_paljak(m, L, D, ye, E=1.4, lift=0.7, rise=1.5, top=1.4, tiles=15, gable=None, seg=8, plain=False):
    """L×D 건물 위 팔작지붕. ye = 처마 높이. 처마선은 가운데가 낮고 귀(모서리)로 갈수록 휘어 올라가며 바깥으로 살짝 뻗음."""
    yh, yr = ye + rise, ye + rise + top; sof = (H["soffit"], H["rafter"]) if not plain else (H["wood2"], H["wood"])
    ex, ez = L / 2 + E, D / 2 + E; hx, hz = max(L / 2 - 0.8, L * 0.3), D / 2 * 0.42
    us = np.linspace(-1, 1, 2 * seg + 1)
    def side(k, u):
        """k: 0=앞 1=동 2=뒤 3=서 쪽의 처마점과 내림마루 쪽 점."""
        cu = lift * abs(u) ** 2.2; out = 0.35 * u * u
        if k == 0: return V(u * ex, ye + cu, ez + out), V(u * hx, yh, hz)
        if k == 2: return V(-u * ex, ye + cu, -ez - out), V(-u * hx, yh, -hz)
        if k == 1: return V(ex + out, ye + cu + 0.1, -u * ez), V(hx, yh, -u * hz)
        return V(-ex - out, ye + cu + 0.1, u * ez), V(-hx, yh, u * hz)
    for k, col in ((0, H["roof"]), (1, H["roof2"]), (2, H["roof2"]), (3, H["roof"])):
        pts = [side(k, u) for u in us]
        for i in range(len(us) - 1):
            (e0, h0), (e1, h1) = pts[i], pts[i + 1]
            m.quad(e0, e1, h1, h0, col)
            m.beam(e0 + V(0, 0.05, 0), e1 + V(0, 0.05, 0), 0.24, 0.18, H["ridge"])          # 처마 끝 막새줄
            w0 = V(e0[0] * 0.8, ye - 0.15, e0[2] * 0.8); w1 = V(e1[0] * 0.8, ye - 0.15, e1[2] * 0.8)
            m.quad(e0 - V(0, 0.12, 0), e1 - V(0, 0.12, 0), w1, w0, sof[i % 2])   # 처마 밑 서까래
    r0, r1 = V(-hx, yr, 0), V(hx, yr, 0)
    hip = [V(-hx, yh, hz), V(hx, yh, hz), V(hx, yh, -hz), V(-hx, yh, -hz)]
    m.quad(hip[0], hip[1], r1, r0, H["roof"]); m.quad(hip[3], hip[2], r1, r0, H["roof2"])
    for s_, p, q, r in ((1, hip[1], hip[2], r1), (-1, hip[0], hip[3], r0)):
        m.tri(p + V(-s_ * 0.3, 0, 0), q + V(-s_ * 0.3, 0, 0), r + V(-s_ * 0.3, -0.1, 0), gable or H["wall"])
        for c in (p, q): m.beam(c + V(0, 0.05, 0), r + V(0, 0.05, 0), 0.26, 0.2, H["ridge"])
    for k in range(4):                                                               # 추녀마루 (모서리에서 내림마루 끝까지)
        e, _ = side(k, 1.0); hp = hip[[1, 2, 3, 0][k]]
        m.beam(e + V(0, 0.08, 0), hp + V(0, 0.06, 0), 0.3, 0.24, H["ridge"])
        m.beam(e + V(0, 0.18, 0), e + V(0, 0.55, 0) + (e - hp) * 0.08, 0.16, 0.16, H["ridge"])   # 귀 끝의 잡상 느낌
    for t in np.linspace(-0.9, 0.9, tiles):                                         # 기와골
        for k in (0, 2):
            e, h = side(k, t); c = V(h[0], yr + 0.02, 0)
            strip(m, e, h, 0.14, H["ridge"])
            if abs(t) * ex < hx: strip(m, h, c, 0.14, H["ridge"])
    m.beam(r0 + V(-0.4, 0.05, 0), r1 + V(0.4, 0.05, 0), 0.62, 0.3, H["lime"])         # 용마루 (흰 양성 + 검은 마루)
    m.beam(r0 + V(-0.4, 0.32, 0), r1 + V(0.4, 0.32, 0), 0.5, 0.3, H["ridge"])
    for p, sx in ((r0, -1), (r1, 1)):
        m.box((p[0] + sx * 0.2, p[1] + 0.2, 0), (0.5, 0.8, 0.5), H["ridge"])
        m.beam(p + V(sx * 0.3, 0.95, 0), p + V(sx * 0.65, 1.35, 0), 0.3, 0.3, H["ridge"])      # 취두
    return yr

def roof_matbae(m, L, D, ye, E=1.0, side=0.7, rise=1.8, tiles=11, gable=None, plain=False):
    """맞배지붕 (앞뒤 두 면 + 옆의 삼각 벽)."""
    yr = ye + rise; ex, ez = L / 2 + side, D / 2 + E; sof = (H["soffit"], H["rafter"]) if not plain else (H["wood2"], H["wood"])
    for s, col in ((1, H["roof"]), (-1, H["roof2"])):
        m.quad(V(-ex, ye, s * ez), V(ex, ye, s * ez), V(ex, yr, 0), V(-ex, yr, 0), col)
        m.beam(V(-ex, ye + 0.05, s * ez), V(ex, ye + 0.05, s * ez), 0.2, 0.16, H["ridge"])
        for t in np.linspace(-0.92, 0.92, tiles):
            strip(m, V(t * ex, ye + 0.05, s * ez), V(t * ex, yr + 0.03, 0), 0.14, H["ridge"])
        for i in range(8):
            x0, x1 = -ex + 2 * ex * i / 8, -ex + 2 * ex * (i + 1) / 8
            m.quad(V(x0, ye - 0.1, s * ez), V(x1, ye - 0.1, s * ez), V(x1, ye - 0.3, s * D / 2), V(x0, ye - 0.3, s * D / 2), sof[i % 2])
    for sx in (-1, 1):
        x = sx * (L / 2 + 0.05)
        m.tri(V(x, ye - 0.3, D / 2 + 0.1), V(x, ye - 0.3, -D / 2 - 0.1), V(x, yr - 0.15, 0), gable or H["wall"])
        for s in (1, -1): m.beam(V(sx * ex, ye + 0.05, s * ez), V(sx * ex, yr + 0.05, 0), 0.24, 0.2, H["ridge"])
    m.beam(V(-ex - 0.2, yr + 0.02, 0), V(ex + 0.2, yr + 0.02, 0), 0.52, 0.24, H["lime"])
    m.beam(V(-ex - 0.2, yr + 0.22, 0), V(ex + 0.2, yr + 0.22, 0), 0.42, 0.26, H["ridge"])
    return yr

# ── 한옥 한 채 ────────────────────────────────────────────────────────
def hall(m, nx=5, nz=2, kan=2.5, kz=None, Hc=3.0, FY=0.8, roof="paljak", dan=True, pillar=None, open_=False,
         doors="front", base=True, y0=0.0, E=1.4, rise=1.5, top=1.4, front_col=None, plaque=None, rail=None):
    """앞(남쪽 +z)을 보는 nx칸 × nz칸 한옥. 원점은 건물 가운데 바닥. 지붕 꼭대기 높이를 돌려줌."""
    kz = kz or kan; L, D = kan * nx, kz * nz; pillar = pillar or (H["pillar"] if dan else H["wood"])
    if base:
        m.box((0, y0, 0), (L + 2.2, FY * 0.55, D + 2.2), H["stone2"], top=H["stone3"])
        m.box((0, y0 + FY * 0.55, 0), (L + 1.3, FY * 0.45, D + 1.3), H["stone"], top=H["stone3"])
        for k in range(3):
            m.box((0, y0 + FY / 3 * k, D / 2 + 1.1 + 0.4 * (2 - k)), (2.2, FY / 3, 0.42), H["stone3"] if k % 2 else H["stone"])
    fy = y0 + FY
    m.box((0, fy - 0.08, 0), (L + 0.5, 0.1, D + 0.5), H["wood2"])
    xs = np.linspace(-L / 2, L / 2, nx + 1); zs = np.linspace(-D / 2, D / 2, nz + 1)
    pts = [(x, z) for x in xs for z in (zs[0], zs[-1])] + [(x, z) for z in zs[1:-1] for x in (xs[0], xs[-1])]
    for x, z in pts:
        m.cyl((x, z), 0.36, 0.36, fy - 0.1, fy + 0.06, H["stone2"], seg=6)
        m.cyl((x, z), 0.19, 0.17, fy, fy + Hc, pillar, seg=6)
    band = H["green"] if dan else H["wood2"]
    for z in (zs[0], zs[-1]):
        m.box((0, fy + Hc - 0.35, z), (L + 0.3, 0.36, 0.28), H["wood2"]); m.box((0, fy + Hc - 0.05, z), (L + 0.4, 0.22, 0.32), band)
        for i in range(nx):                                                         # 창방 단청 무늬 (가운데 붉은 띠 + 양끝 머리초)
            cx = (xs[i] + xs[i + 1]) / 2; sz = 1 if z > 0 else -1
            m.box((cx, fy + Hc - 0.3, z + sz * 0.15), (kan * 0.5, 0.26, 0.03), H["reddoor"] if dan else H["wood"])
            if dan:
                for ex_ in (-1, 1): m.box((cx + ex_ * kan * 0.36, fy + Hc - 0.32, z + sz * 0.16), (kan * 0.12, 0.3, 0.03), H["green2"])
        for x in xs:                                                                # 공포 (기둥 위 받침)
            m.box((x, fy + Hc + 0.12, z), (0.55, 0.22, 0.5), H["reddoor"] if dan else H["wood"])
            m.box((x, fy + Hc + 0.02, z), (0.35, 0.12, 0.6), H["green"] if dan else H["wood2"])
    for x in (xs[0], xs[-1]):
        m.box((x, fy + Hc - 0.35, 0), (0.28, 0.36, D + 0.3), H["wood2"]); m.box((x, fy + Hc - 0.05, 0), (0.32, 0.22, D + 0.4), band)
    if open_ and (rail if rail is not None else True):                                # 누각 난간
        for z in (zs[0], zs[-1]):
            for yy in (0.25, 0.75): m.box((0, fy + yy, z), (L, 0.08, 0.08), H["wood2"] if not dan else H["pillar"])
            for x in np.linspace(-L / 2, L / 2, nx * 4 + 1): m.box((x, fy, z), (0.06, 0.78, 0.06), H["wood2"])
        for x in (xs[0], xs[-1]):
            for yy in (0.25, 0.75): m.box((x, fy + yy, 0), (0.08, 0.08, D), H["wood2"] if not dan else H["pillar"])
    if not open_:
        if base: m.box((0, fy - 0.3, zs[-1] + 0.55), (L + 0.2, 0.22, 0.85), H["wood"], top=hexcol("#9a6a46"))   # 툇마루
        def panel(cx, z, w, s, door):
            if door:
                col = front_col or (H["reddoor"] if dan and doors == "red" else H["paper"])
                m.box((cx, fy, z), (w, Hc - 0.45, 0.1), col)
                for k in (1, 2, 3): m.box((cx - w / 2 + w * k / 4, fy, z + s * 0.06), (0.06, Hc - 0.45, 0.04), H["wood2"])
                if col is not H["reddoor"]:
                    for yy in np.linspace(fy + 0.3, fy + Hc - 0.7, 7): m.box((cx, yy, z + s * 0.06), (w - 0.1, 0.04, 0.03), H["door"])
                    m.box((cx, fy + 0.05, z + s * 0.07), (w, 0.28, 0.03), H["door"])        # 궁판
                else:
                    for yy in (fy + 0.5, fy + Hc - 1.0): m.box((cx, yy, z + s * 0.07), (w - 0.1, 0.06, 0.03), hexcol("#7a2e22"))
            else:
                m.box((cx, fy, z), (w, Hc - 0.4, 0.14), H["wall"]); m.box((cx, fy + 0.5, z + s * 0.02), (w, 0.12, 0.18), H["wood2"])
        for i in range(nx):
            cx, w = (xs[i] + xs[i + 1]) / 2, kan - 0.38
            panel(cx, zs[-1], w, 1, doors in ("front", "red", "all"))
            panel(cx, zs[0], w, -1, doors == "all")
        for x in (xs[0], xs[-1]):
            for j in range(nz):
                m.box((x, fy, (zs[j] + zs[j + 1]) / 2), (0.14, Hc - 0.4, kz - 0.38), H["wall"])
    ye = fy + Hc + 0.28
    if plaque if plaque is not None else roof == "paljak":                            # 현판
        pw = min(kan * 0.9, 2.2)
        m.box((0, fy + Hc + 0.25 - 0.75, zs[-1] + 0.35), (pw + 0.16, 0.86, 0.1), H["plaque2"])
        m.box((0, fy + Hc + 0.25 - 0.69, zs[-1] + 0.41), (pw, 0.74, 0.06), H["plaque"])
        for k in range(3):                                                           # 금빛 붓글씨처럼 보이는 획들
            cx_, cy_, u_ = -pw / 3 + k * pw / 3, fy + Hc - 0.15, pw * 0.1
            for a_, b_, w_ in (((-1, .95), (1, 1.05), .2), ((-.8, .35), (.8, .42), .16), ((-1.05, -.2), (1.05, -.12), .2), ((0, 1.3), (-.05, -.2), .2), ((-.1, -.2), (-1.05, -1.25), .19), ((.15, -.2), (1.1, -1.2), .24), ((-.55, -.75), (.6, -.7), .14)) if k != 1 else (((-.95, 1.0), (.95, 1.08), .18), ((-.75, 1.0), (-.8, -.1), .2), ((.75, 1.05), (.8, -.1), .2), ((-.75, .45), (.75, .5), .14), ((-.8, -.1), (.8, -.05), .18), ((-.35, -.1), (-1.0, -1.25), .2), ((.3, -.1), (.4, -1.1), .2), ((.4, -1.1), (1.1, -1.0), .2)):
                m.beam((cx_ + a_[0] * u_, cy_ + a_[1] * u_ * 1.15, zs[-1] + 0.45), (cx_ + b_[0] * u_, cy_ + b_[1] * u_ * 1.15, zs[-1] + 0.45), 0.02, w_ * u_ * 1.2, H["plaque2"])
    if roof == "paljak": return roof_paljak(m, L, D, ye, E=E, rise=rise, top=top, plain=not dan)
    return roof_matbae(m, L, D, ye, E=E * 0.8, rise=rise + 0.3, plain=not dan)

def sammun(m, w=2.8, Hc=3.0, raised=True, col=None, d=2.4):
    """가운데 칸이 솟은 삼문 (나무 문짝 세 개). 원점은 가운데 바닥, 앞이 +z."""
    col = col or H["reddoor"]
    for i, (x, hh) in enumerate(((-w, Hc), (0, Hc + (0.8 if raised else 0)), (w, Hc))):
        m.box((x, 0, 0), (w + 0.1, 0.25, d), H["stone"], top=H["stone3"])
        for sx in (-1, 1):
            for sz in (-1, 1): m.cyl((x + sx * w / 2, sz * d / 2 * 0.7), 0.16, 0.15, 0.25, 0.25 + hh, H["pillar"], seg=6)
        m.box((x, 0.25, 0), (w - 0.35, hh - 0.35, 0.12), col)
        m.box((x, 0.25, 0.08), (0.06, hh - 0.35, 0.04), H["wood2"])
        if col is H["reddoor"]: taegeuk(m, x, 0.25 + hh * 0.62, 0.11, min(0.55, w * 0.18))
        for sx in (-1, 1): m.cyl((x + sx * w * 0.06, 0.12), 0.05, 0.05, 0.25 + hh * 0.4, 0.25 + hh * 0.43, H["gold2"], seg=4)   # 문고리
        m.box((x, 0.25 + hh - 0.35, 0), (w + 0.3, 0.32, d * 0.72), H["green"])
        def r(t, L=w, D=d * 0.7, y=0.25 + hh): roof_matbae(t, L, D, y, E=0.7, side=0.25 if (raised and i != 1) else 0.5, rise=1.2, tiles=7)
        place(m, r, x, 0)

def taegeuk(m, x, y, z, r, seg=12):
    """앞(+z)을 보는 세운 태극 원 (위 붉은색, 아래 파란색)."""
    for k in range(seg):
        a0, a1 = 2 * np.pi * k / seg, 2 * np.pi * (k + 1) / seg
        col = hexcol("#c8322d") if np.sin((a0 + a1) / 2 + 0.4 * np.cos((a0 + a1) / 2 * 2)) > 0 else hexcol("#2a4f9a")
        m.tri(V(x, y, z), V(x + r * np.cos(a0), y + r * np.sin(a0), z), V(x + r * np.cos(a1), y + r * np.sin(a1), z), col)

def hongsalmun(m, w=6.0, h=7.5):
    """붉은 홍살문. 원점은 가운데 바닥, 문이 z 축(남북)으로 지나가게 x 방향으로 섬."""
    red = H["pillar"]
    for sx in (-1, 1):
        m.box((sx * w / 2, 0, 0), (0.8, 0.6, 0.8), H["stone"], top=H["stone3"])
        m.cyl((sx * w / 2, 0), 0.2, 0.18, 0.6, h, red, seg=10)
    for y in (h - 1.4, h - 0.3): m.box((0, y, 0), (w + 0.8, 0.25, 0.25), red)
    for k in range(13):
        x = -w / 2 + 0.4 + k * (w - 0.8) / 12
        m.box((x, h - 1.4, 0), (0.07, 2.0, 0.07), red)
        m.cyl((x, 0), 0.08, 0.0, h + 0.6, h + 0.95, red, seg=4)
    m.cyl((0, 0), 0.08, 0.08, h - 0.3, h + 1.3, red, seg=6)
    m.cyl((0, 0), 0.38, 0.38, h + 1.2, h + 1.45, hexcol("#c8322d"), seg=12, top=hexcol("#2a4f9a"))   # 태극 느낌

def tile_wall(m, a, b, h=2.0, t=0.55, stone=True):
    """a=(x,z) → b 를 잇는 기와 얹은 담장."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); yaw = -np.arctan2(d[1], d[0]); c = (a + b) / 2
    m.box((c[0], 0, c[1]), (L, h, t), H["stone2"] if stone else H["wall"], yaw=yaw, top=H["stone"])
    if stone:
        for k in range(int(L // 1.2)):
            q = a + d * (k + 0.5) / max(1, int(L // 1.2))
            m.box((q[0], 0.4 + (k % 3) * 0.45, q[1]), (0.7, 0.32, t + 0.05), [H["stone"], H["stone4"], H["stone3"]][k % 3], yaw=yaw)
    u = d / L; n_ = np.array([-u[1], u[0]]); hw = t / 2 + 0.35
    A, B = a - u * 0.1, b + u * 0.1
    for sgn, col in ((1, H["roof"]), (-1, H["roof2"])):
        o = n_ * hw * sgn
        m.quad(V(A[0] + o[0], h + 0.05, A[1] + o[1]), V(B[0] + o[0], h + 0.05, B[1] + o[1]), V(B[0], h + 0.42, B[1]), V(A[0], h + 0.42, A[1]), col)
    m.beam(V(A[0], h + 0.45, A[1]), V(B[0], h + 0.45, B[1]), 0.22, 0.16, H["ridge"])
    m.box((c[0], h - 0.02, c[1]), (L, 0.1, t + 0.1), H["lime"], yaw=yaw)

def fort_wall(m, pts, Hw=4.0, T=2.2, rng=None, gap=None, cap=True):
    """돌 성벽 (여장 포함). pts=[(x,z),...]. gap=(구간번호, 시작 m, 끝 m) 은 문 자리."""
    rng = rng or np.random.default_rng(0)
    cols = [H["stone"], H["stone2"], H["stone3"], H["stone4"]]
    for si in range(len(pts) - 1):
        a, b = np.array(pts[si], float), np.array(pts[si + 1], float); L = np.linalg.norm(b - a); d = (b - a) / L; yaw = -np.arctan2(d[1], d[0])
        rows = 4; rh = Hw / rows
        for r in range(rows):
            t = -(0.0 if r % 2 == 0 else 0.7)
            while t < L:
                t1 = min(L, t + rng.uniform(1.1, 1.8)); t0 = max(0.0, t); mid = (t0 + t1) / 2
                if not (gap and gap[0] == si and gap[1] < mid < gap[2] and r < 3):
                    c = a + d * mid
                    m.box((c[0], r * rh, c[1]), (t1 - t0 + 0.04, rh - 0.04, T + rng.uniform(-0.05, 0.1)), cols[rng.integers(0, 4)], yaw=yaw)
                t = t1
        if cap:
            n = max(1, int(L // 2.4))
            for k in range(n):
                c = a + d * (k + 0.5) * L / n
                m.box((c[0], Hw, c[1]), (L / n * 0.8, 1.0, 0.7), H["stone3"], yaw=yaw, top=H["stone2"])
                m.box((c[0], Hw + 0.35, c[1]), (0.28, 0.28, 0.76), H["dark"], yaw=yaw)              # 총구멍
            mid_ = (a + b) / 2; m.box((mid_[0], Hw - 0.12, mid_[1]), (L, 0.14, T + 0.2), H["stone3"], yaw=yaw)   # 미석 (여장 아래 띠돌)

def arch_gate(m, x, z, yaw, Hw=4.0, T=2.4, w=3.4):
    """성벽 틈에 넣는 무지개(아치) 문. (x, z) 는 문 가운데, yaw 는 성벽 방향."""
    def g(t):
        for k in range(11):
            a = np.pi * k / 10
            t.box((w / 2 * 1.05 * np.cos(a), Hw * 0.55 + w / 2 * 0.7 * np.sin(a), 0), (0.55, 0.55, T + 0.2), H["stone3"], yaw=-a + np.pi / 2)
        for sx in (-1, 1): t.box((sx * (w / 2 + 0.3), 0, 0), (0.6, Hw * 0.58, T + 0.2), H["stone4"])
        t.box((0, Hw * 0.62, 0), (w + 1.6, Hw * 0.38 + 0.02, T + 0.15), H["stone2"])
        t.box((0, 0, -0.1), (w, Hw * 0.6, 0.12), H["dark"])
    place(m, g, x, z, yaw)

def stele(m, x, z, h=1.8, w=0.7, yaw=0.0, y0=0.0, roof=True, col=None):
    """받침돌 + 몸돌 (+ 지붕돌) 비석."""
    def s(t):
        t.box((0, 0, 0), (w * 1.6, 0.45, w * 1.0), H["stone2"], top=H["stone"])
        t.box((0, 0.45, 0), (w, h, w * 0.32), col or H["stone3"])
        if roof:
            t.box((0, 0.45 + h, 0), (w * 1.35, 0.22, w * 0.7), H["stone2"])
            t.box((0, 0.67 + h, 0), (w * 1.0, 0.18, w * 0.45), H["stone4"])
    place(m, s, x, z, yaw, y0)

def lantern(m, x, z, h=2.2, y0=0.0):
    """돌 석등."""
    s = H["stone3"]
    m.box((x, y0, z), (0.8, 0.3, 0.8), H["stone2"]); m.cyl((x, z), 0.16, 0.16, y0 + 0.3, y0 + h * 0.5, s, seg=8)
    m.cyl((x, z), 0.42, 0.3, y0 + h * 0.5, y0 + h * 0.58, s, seg=8)
    m.box((x, y0 + h * 0.58, z), (0.5, h * 0.22, 0.5), hexcol("#d7d0bf")); m.box((x, y0 + h * 0.66, z), (0.52, h * 0.08, 0.2), hexcol("#4a463f"))
    m.cyl((x, z), 0.62, 0.05, y0 + h * 0.8, y0 + h, s, seg=8)

def big_tree(m, x, z, rng, r=5.0, h=12.0, cols=("#3f7a3a", "#4f8f45", "#5e9c4c"), trunk="#5e4a38", y0=0.0):
    """줄기가 굵고 가지가 넓게 퍼진 큰 나무 (느티나무·은행나무)."""
    tc = hexcol(trunk)
    m.cyl((x, z), r * 0.22, r * 0.16, y0, y0 + h * 0.45, tc, seg=10)
    for k in range(4):
        a = k * np.pi / 2 + rng.uniform(-0.4, 0.4)
        m.beam((x, y0 + h * 0.4, z), (x + np.cos(a) * r * 0.6, y0 + h * 0.66, z + np.sin(a) * r * 0.6), r * 0.1, r * 0.1, tc)
    C = [hexcol(c) if isinstance(c, str) else c for c in cols]
    blob(m, x, y0 + h * 0.8, z, r * 0.8, C[0], seg=7)
    for k in range(5):
        a = k * 2 * np.pi / 5 + rng.uniform(-0.3, 0.3)
        blob(m, x + np.cos(a) * r * 0.62, y0 + h * 0.7 + rng.uniform(-0.4, 0.8), z + np.sin(a) * r * 0.62, r * 0.55, C[(k + 1) % 3], seg=6)

def willow(m, x, z, rng, h=7.0, y0=0.0):
    """버드나무: 약간 기운 줄기, 연두색 잎 덩이, 아래로 늘어진 가는 가지들."""
    if foliage_on(): tree_mark(m, x, y0, z, h * 1.15, "willow"); m = Mesh()                # 걸어 보기: 늘어진 가지는 walk-foliage.js 가 심어요(난수 순서는 그대로 써요)
    tc = hexcol("#6b5a40"); lx, lz = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
    top = (x + lx, y0 + h * 0.7, z + lz); m.beam((x, y0, z), top, 0.4, 0.4, tc)
    blob(m, top[0], y0 + h * 0.84, top[2], 2.6, hexcol("#8fbf5a"), seg=6)
    blob(m, top[0] + 1.0, y0 + h * 0.76, top[2] - 0.6, 1.7, hexcol("#9fcf6a"), seg=5)
    for k in range(12):
        a = k * 2 * np.pi / 12 + rng.uniform(-0.2, 0.2); r0 = rng.uniform(1.2, 1.8); r1 = r0 + rng.uniform(0.5, 0.9)
        p0 = (top[0] + np.cos(a) * r0, y0 + h * 0.8, top[2] + np.sin(a) * r0)
        p1 = (top[0] + np.cos(a) * r1, y0 + h * rng.uniform(0.4, 0.55), top[2] + np.sin(a) * r1)
        m.beam(p0, p1, 0.45, 0.16, hexcol(["#9fcf6a", "#86b852", "#a8d672"][k % 3]))

def cannon(m, x, z, yaw, y0=0.0):
    """나무 수레 위의 옛 대포 (앞 = 돌린 뒤의 +x)."""
    wd, wd2, ir = hexcol("#7a5838"), hexcol("#5e4329"), H["iron"]
    def c(t):
        t.box((0, 0.35, 0), (1.8, 0.3, 0.9), wd)
        for u in (-0.5, 0.5):
            for v in (-0.55, 0.55):                                                       # 세운 나무 바퀴 (팔각)
                a = np.linspace(0, 2 * np.pi, 9)
                rim = [(u + 0.34 * np.cos(q), 0.34 + 0.34 * np.sin(q)) for q in a]
                for k in range(8):
                    (x0, y0_), (x1, y1_) = rim[k], rim[k + 1]
                    t.quad(V(x0, y0_, v - 0.06), V(x1, y1_, v - 0.06), V(x1, y1_, v + 0.06), V(x0, y0_, v + 0.06), wd2)
                    for s in (-0.06, 0.06): t.tri(V(u, 0.34, v + s), V(x0, y0_, v + s), V(x1, y1_, v + s), wd2)
        t.beam((-0.9, 0.85, 0), (1.4, 1.0, 0), 0.4, 0.4, ir); t.beam((1.3, 1.0, 0), (1.5, 1.01, 0), 0.52, 0.52, ir)
    place(m, c, x, z, yaw, y0)


# ── 살림·풍경 소품 (2026-12-05 품질 보강) ──────────────────────────────
def jangdok(m, x, z, rng, n=9, y0=0.0):
    """장독대: 돌 단 위에 크기가 다른 옹기 항아리들."""
    m.box((x, y0, z), (3.4, 0.35, 2.2), H["stone2"], top=H["stone3"])
    for k in range(n):
        px, pz = x - 1.25 + (k % 4) * 0.83 + rng.uniform(-0.1, 0.1), z - 0.6 + (k // 4) * 0.6
        if abs(pz - z) > 1.0: continue
        r = rng.uniform(0.28, 0.4) * (1.2 if k // 4 == 0 else 0.9); y = y0 + 0.35
        m.cyl((px, pz), r * 0.6, r, y, y + r * 0.9, H["onggi"], seg=8, cap=False)
        m.cyl((px, pz), r, r * 0.55, y + r * 0.9, y + r * 1.7, H["onggi"], seg=8, cap=False)
        m.cyl((px, pz), r * 0.62, r * 0.62, y + r * 1.7, y + r * 1.85, H["onggi2"], seg=8)

def bench(m, x, z, yaw=0.0, col=None):
    def b(t):
        for sx in (-0.7, 0.7): t.box((sx, 0, 0), (0.12, 0.42, 0.4), hexcol("#5a5a5a"))
        t.box((0, 0.42, 0), (1.8, 0.08, 0.45), col or hexcol("#a8794e"))
        t.box((0, 0.5, -0.2), (1.8, 0.35, 0.06), col or hexcol("#a8794e"))
    place(m, b, x, z, yaw)

def reeds(m, x, z, rng, n=9, y0=0.0, h=1.6):
    """갈대 한 무더기: 가는 줄기와 연한 이삭."""
    for k in range(n):
        dx, dz = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6); hh = h * rng.uniform(0.7, 1.1); lean = rng.uniform(-0.25, 0.25)
        m.beam((x + dx, y0, z + dz), (x + dx + lean, y0 + hh, z + dz), 0.05, 0.05, hexcol("#8a9a55"))
        m.beam((x + dx + lean, y0 + hh, z + dz), (x + dx + lean * 1.3, y0 + hh + 0.35, z + dz), 0.12, 0.12, hexcol("#d8c79a"))

def flowers(m, x, z, rng, n=8, spread=1.2, y0=0.0, cols=("#e98bb1", "#f2d25a", "#b48be0", "#f08a5d", "#ffffff")):
    for k in range(n):
        px, pz = x + rng.uniform(-spread, spread), z + rng.uniform(-spread, spread)
        m.beam((px, y0, pz), (px, y0 + 0.35, pz), 0.05, 0.05, hexcol("#5e9c4c"))
        blob(m, px, y0 + 0.42, pz, rng.uniform(0.12, 0.2), hexcol(cols[rng.integers(0, len(cols))]), seg=5)

def lotus_lanterns(m, a, b, h, n=9, rng=None):
    """두 점 사이에 줄을 걸고 매단 연등."""
    a, b = np.array(a, float), np.array(b, float)
    pts = [a + (b - a) * k / n - V(0, np.sin(np.pi * k / n) * 0.8, 0) + V(0, h, 0) for k in range(n + 1)]
    for k in range(n): m.beam(pts[k], pts[k + 1], 0.03, 0.03, hexcol("#555555"))
    cols = ["#e9547a", "#f2c84b", "#e9547a", "#7fbf6a", "#f08a5d", "#5aa0d8"]
    for k in range(1, n):
        p = pts[k]; blob(m, p[0], p[1] - 0.35, p[2], 0.28, hexcol(cols[k % len(cols)]), seg=6)

def well(m, x, z):
    """돌 우물."""
    m.cyl((x, z), 0.75, 0.75, 0, 0.7, H["stone2"], seg=10, top=H["dark"])
    for sx in (-1, 1): m.box((x + sx * 0.8, 0, z), (0.12, 1.8, 0.12), H["wood2"])
    m.box((x, 1.75, z), (1.8, 0.12, 0.12), H["wood2"])

def persimmon(m, x, z, rng, h=6.5, y0=0.0):
    """감나무: 주황 감이 달린 가을 나무."""
    m.beam((x, y0, z), (x + 0.3, y0 + h * 0.55, z), 0.35, 0.35, hexcol("#5e4a38"))
    for k, (dx, dy, dz, r) in enumerate([(0, 0.8, 0, 2.0), (1.2, 0.7, 0.4, 1.4), (-1.0, 0.72, -0.5, 1.4)]):
        blob(m, x + dx, y0 + h * dy, z + dz, r, hexcol(["#7a9a3a", "#c0862f", "#8aa040"][k]), seg=6)
    for _ in range(12):
        a = rng.uniform(0, 2 * np.pi); r = rng.uniform(1.4, 2.1)
        blob(m, x + np.cos(a) * r, y0 + h * 0.78 + rng.uniform(-0.8, 0.6), z + np.sin(a) * r, 0.16, hexcol("#f07a1a"), seg=5)
