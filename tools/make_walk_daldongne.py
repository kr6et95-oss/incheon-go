"""수도국산 달동네박물관 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-11)

지하 1층 상설전시실의 '1960~70년대 수도국산 달동네 골목' 재현 전시를 걸어 보는 어림 모형이에요.
자료(신문 기사·인천시 누리집)에서 확인한 것만 이름을 붙였어요:
  - 가게: 송현상회(구멍가게), 대지이발관, 연탄가게, 은율솜틀집 / 공동수도, 청산학원(야학당)
  - 낮은 슬레이트 지붕 집이 다닥다닥 붙은 좁은 골목, 전봇대·담벼락의 표어('오늘은 쥐 잡는 날'), 물지게 체험
가게들이 골목 어디에 있는지는 자료를 찾지 못해 자리는 어림으로 정했어요(게임 안 안내판에도 그렇게 적어요).
  - 전시실(40 m × 34 m): 들머리(박물관 바닥, 9 m) → 아랫골목 → 공동수도 마당 → 돌 축대 위 윗동네(높이 1.2 m, 계단 두 곳)
  - 벽은 해 질 녘 산동네 그림(겹겹이 집 그림자, 불 켜진 창, 커다란 달), 천장은 별이 있는 밤하늘
  - 진짜 골목 폭은 약 1 m 였지만, 미추가 걸어 다니고 카메라가 따라가도록 2.4 m 로 넓혔어요
묶음: walk(걷는 곳·부딪힘, 그늘 굽기) · walkin(가게 안, 굽지 않음) · hall(전시실 벽, 그림자 없음) · nowalk-detail · nowalk-mural · nowalk-ceil
좌표: 미터, x = 동쪽, y = 위, z = 남쪽. 원점 = 전시실 가운데 바닥.
사용: python3 tools/make_walk_daldongne.py assets/walk/daldongne.glb   (움직이는 조각은 같은 폴더의 daldongne-movers.glb)
"""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, save_tile_groups
from figures import standing_person, seated_person, sphere, lathe, SKIN, HAIR
from walkkit import Rand, shade, tint, add_walkers, place, stone_wall

H = hexcol
R = Rand(1965)
W, WI, HALL, D, MU, CE = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()
PARTS, SIGNS = [], []

X0, X1, Z0, Z1 = -20.0, 20.0, -15.0, 19.0     # 전시실(남쪽 9 m 는 박물관 들머리)
HALL_H = 12.5                                 # 천장 높이(카메라가 천장 위로 나가지 않게 높게)
TY = 1.2                                      # 윗동네 높이
TZ = -3.0                                     # 돌 축대(이 줄 북쪽이 윗동네)
LOBBY = 10.0                                  # 이 줄 남쪽은 전시실 들머리
STW, STE = (-16.4, -14.0), (14.0, 16.4)       # 계단 골목(서·동)
ST_Z0 = -0.2                                  # 계단 아래 끝 (TZ 까지 7단)

C = {k: H(v) for k, v in dict(
    alley="#a39c8e", alley2="#938c7e", lobby="#5f5a54", lobby2="#57534d", terr="#a09886", terr2="#8f8878", plaza="#aaa395", wet="#7d776c",
    stone="#948e82", stone2="#7f7a70", cap="#a9a397", curb="#7a756b", hall="#26242c", base="#7a7366", frame="#e6e0cf", frame2="#5a4636",
    glass="#2c363c", lit="#f2c86e", lit2="#e9b45a", iron="#2d2f33", sill="#b9b2a2", wood="#7a5a3d", wood2="#5e4430", wood3="#9a7650",
    slate="#8f9294", slate2="#7e8183", slate3="#a3a6a7", ridge="#6f7275", tin1="#8e4a38", tin1b="#7a3f30", tin2="#3e6b6e", tin2b="#355c5f",
    tin3="#6a6f58", tin3b="#5b604b", fascia="#4a4640", pipe="#9ea3a6", pipe2="#6d7174", coal="#2b2b2e", coaltop="#3d3d41", ash="#c9c2b5",
    ash2="#b5ad9f", tire="#1f1f22", brick="#9a5a44", onggi="#5a3826", onggi2="#6b4430", lid="#4a3020", pole="#6b5a48", wire="#1d1e21",
    lamp="#fff1c2", shadeg="#3d5a46", paper="#efe7d2", bucket="#a7adb1", basin="#c8552e", green="#4f8a3a", green2="#3f7a32", pot="#b5643c",
    mural0="#1b2140", mural1="#2a2748", mural2="#4d3858", mural3="#8a5368", mural4="#c8715c", mural5="#e3a062",
    hill1="#6a5070", hill2="#52425f", hill3="#4a4058", winm="#f0c36a", moon="#f4e8bc", halo="#8f6e7c", star="#efe6cc", ceil="#161b33",
).items()}
PLASTER = [H(c) for c in ("#ddd3bd", "#d2c7ae", "#e4dccb", "#c9c0aa", "#d8cdb4", "#cfc6b6")]
PAINT = [H(c) for c in ("#b9cdb1", "#e2c9a0", "#d6d1c3", "#d9b8a5", "#c4cfa6")]
DOORS = [H(c) for c in ("#6e4b35", "#4b6b4f", "#7a3b2e", "#626a6c", "#8a6a3e", "#55614a")]
ROOFS = {"slate": (C["slate"], C["slate2"]), "tin1": (C["tin1"], C["tin1b"]), "tin2": (C["tin2"], C["tin2b"]), "tin3": (C["tin3"], C["tin3b"])}


def bx(m, x0, x1, y0, y1, z0, z1, col, top=None):
    x0, x1 = min(x0, x1), max(x0, x1); z0, z1 = min(z0, z1), max(z0, z1)
    if x1 - x0 < 1e-4 or z1 - z0 < 1e-4 or y1 - y0 < 1e-4: return
    m.box(((x0 + x1) / 2, y0, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), col, top=top)

def jit(col, k=0.05): return np.clip(np.asarray(col, float) * (1 + R.u(-k, k)), 0, 1)

def sign(t, at, yaw, w, h, bg="#f1ead6", fg="#2a2a2a", s=None, edge=None):
    """게임이 그림판 글씨로 그려 세우는 글자판(walk-3d.js extras.signs). yaw: 판이 보는 쪽(0 = 남쪽 +z)."""
    d = {"t": t, "at": [round(float(v), 3) for v in at], "yaw": round(float(yaw), 4), "w": w, "h": h, "bg": bg, "fg": fg}
    if s: d["s"] = s
    if edge: d["edge"] = edge
    SIGNS.append(d)


SIGN_YAW = {"n": math.pi, "s": 0.0, "e": math.pi / 2, "w": -math.pi / 2}   # 글자판이 바깥을 보게
FIG_YAW = {"n": math.pi / 2, "s": -math.pi / 2, "e": 0.0, "w": math.pi}    # 사람이 바깥을 보게(figures: yaw 0 = +x)
class Front:
    """집의 앞면 좌표: s = 앞면을 따라(0~L), o = 바깥으로 나온 거리(집 안쪽은 음수, -Dp 가 뒷벽), y = 높이."""
    def __init__(self, x0, x1, z0, z1, side):
        self.x0, self.x1, self.z0, self.z1, self.side = x0, x1, z0, z1, side
        self.L = (x1 - x0) if side in "ns" else (z1 - z0)
        self.Dp = (z1 - z0) if side in "ns" else (x1 - x0)
    def P(self, s, o):
        if self.side == "n": return self.x0 + s, self.z0 - o
        if self.side == "s": return self.x0 + s, self.z1 + o
        if self.side == "w": return self.x0 - o, self.z0 + s
        return self.x1 + o, self.z0 + s
    def v(self, s, y, o): x, z = self.P(s, o); return np.array([x, y, z], float)
    def box(self, m, s0, s1, y0, y1, o0, o1, col, top=None):
        ax, az = self.P(s0, o0); bx_, bz = self.P(s1, o1); bx(m, ax, bx_, y0, y1, az, bz, col, top)


# ── 작은 물건들 ─────────────────────────────────────────────────────
BRIQ = Mesh()                                                        # 연탄 한 장(가운데 = 원점, 눕히거나 세워 씀)
BRIQ.cyl((0, 0), 0.075, 0.075, -0.07, 0.07, C["coal"], seg=8, top=C["coaltop"])
ASH = Mesh()                                                         # 다 탄 연탄재
ASH.cyl((0, 0), 0.075, 0.072, -0.07, 0.07, C["ash"], seg=8, top=C["ash2"])
for k in range(8): a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8; ASH.tri(np.array([0.0, -0.07, 0.0]), np.array([0.075 * math.cos(a1), -0.07, 0.075 * math.sin(a1)]), np.array([0.075 * math.cos(a0), -0.07, 0.075 * math.sin(a0)]), C["ash2"])

def coal_stack(m, x, y, z, nx, nz, nl, yaw=0.0, gap=0.158):
    c, s = math.cos(yaw), math.sin(yaw)
    for i in range(nx):
        for j in range(nz):
            for k in range(nl):
                u, v = (i - (nx - 1) / 2) * gap, (j - (nz - 1) / 2) * gap
                place(m, BRIQ, x + u * c + v * s, y + 0.07 + k * 0.141, z - u * s + v * c)

def ash_pile(m, x, y, z, n=14):
    for k in range(n):
        a, r = R.u(0, 2 * math.pi), R.u(0, 0.45); lay = R.chance(0.45)
        place(m, ASH, x + r * math.cos(a), y + (0.075 if lay else 0.07 + (0.14 if R.chance(0.25) else 0.0)), z + r * math.sin(a), yaw=R.u(0, 3.1), roll=(math.pi / 2 if lay else 0.0))

def onggi(m, x, y, z, k=1.0, lid=True, col=None):
    col = col if col is not None else jit(C["onggi"], 0.08)
    prof = [(0.0, y), (0.15 * k, y), (0.24 * k, y + 0.13 * k), (0.29 * k, y + 0.34 * k), (0.25 * k, y + 0.52 * k), (0.16 * k, y + 0.6 * k), (0.17 * k, y + 0.64 * k)]
    lathe(m, x, z, prof, col, seg=14)
    if lid: m.cyl((x, z), 0.2 * k, 0.05 * k, y + 0.63 * k, y + 0.72 * k, C["lid"], seg=14)
    else: m.cyl((x, z), 0.16 * k, 0.16 * k, y + 0.6 * k, y + 0.6 * k + 0.003, C["glass"], seg=14)

def bucket(m, x, y, z, col=None, r=0.17, h=0.3):
    col = col if col is not None else C["bucket"]
    m.cyl((x, z), r * 0.82, r, y, y + h, col, seg=12, cap=False); m.cyl((x, z), r * 0.82, r * 0.82, y, y + 0.004, col, seg=12)
    m.cyl((x, z), r * 0.85, r * 0.85, y + h * 0.75, y + h * 0.75 + 0.003, H("#7d97a6"), seg=12)            # 물

def pot_plant(m, x, y, z, k=1.0):
    m.cyl((x, z), 0.13 * k, 0.17 * k, y, y + 0.25 * k, C["pot"], seg=10, top=H("#5a4030"))
    for j in range(3): sphere(m, x + R.u(-0.07, 0.07) * k, y + (0.32 + 0.08 * j) * k, z + R.u(-0.07, 0.07) * k, 0.12 * k, jit(C["green"], 0.12), seg=7, rings=4)

def basin(m, x, y, z, col=None, r=0.34):
    col = col if col is not None else C["basin"]
    m.cyl((x, z), r * 0.85, r, y, y + 0.16, col, seg=14, cap=False); m.cyl((x, z), r * 0.85, r * 0.85, y, y + 0.004, col, seg=14)

def tire(m, x, y, z, r=0.3):
    m.cyl((x, z), r, r, y, y + 0.16, C["tire"], seg=12, top=H("#141416"))

def handcart(m, x, y, z, yaw, load=True):
    """리어카(손수레): 바퀴 둘 + 나무 짐칸 + 손잡이. 앞(손잡이 반대) = +x."""
    c_, s_ = math.cos(yaw), math.sin(yaw)
    def P(u, v): return x + u * c_ + v * s_, z - u * s_ + v * c_
    for v in (-0.62, 0.62):
        px, pz = P(0.0, v)
        ring = Mesh(); ring.cyl((0, 0), 0.32, 0.32, -0.04, 0.04, C["tire"], seg=14, top=H("#55585c"))
        place(m, ring, px, y + 0.32, pz, yaw=yaw + math.pi / 2, roll=math.pi / 2)
    cx, cz = P(0.0, 0.0); m.box((cx, y + 0.42, cz), (1.6, 0.06, 1.2), C["wood"], yaw=yaw)
    for v in (-0.6, 0.6):
        px, pz = P(0.0, v); m.box((px, y + 0.48, pz), (1.6, 0.28, 0.05), C["wood2"], yaw=yaw)
    px, pz = P(0.8, 0.0); m.box((px, y + 0.48, pz), (0.05, 0.28, 1.2), C["wood2"], yaw=yaw)
    for v in (-0.5, 0.5):
        a = P(-0.8, v); b = P(-1.9, v); m.beam((a[0], y + 0.5, a[1]), (b[0], y + 0.62, b[1]), 0.05, 0.05, C["iron"])
    a = P(-1.9, -0.5); b = P(-1.9, 0.5); m.beam((a[0], y + 0.62, a[1]), (b[0], y + 0.62, b[1]), 0.05, 0.05, C["iron"])
    if load:
        for i in range(3):
            for j in range(2):
                u, v = -0.45 + i * 0.45, -0.25 + j * 0.5; px, pz = P(u, v); coal_stack(m, px, y + 0.45, pz, 2, 2, 2, yaw=yaw)

def bench_low(m, x, y, z, yaw, L=1.6, d=0.36, hgt=0.42, col=None):
    col = col if col is not None else C["wood3"]; c_, s_ = math.cos(yaw), math.sin(yaw)
    m.box((x, y + hgt - 0.05, z), (L, 0.05, d), col, yaw=yaw)
    for u in (-L / 2 + 0.12, L / 2 - 0.12):
        m.box((x + u * c_, y, z - u * s_), (0.06, hgt - 0.05, d - 0.06), C["wood2"], yaw=yaw)

def pyeongsang(m, x, y, z, yaw, L=1.8, Dd=1.3):
    """평상: 낮고 넓은 나무 마루."""
    c_, s_ = math.cos(yaw), math.sin(yaw)
    m.box((x, y + 0.36, z), (L, 0.06, Dd), C["wood3"], yaw=yaw)
    for k in range(7): u = -L / 2 + (k + 0.5) * L / 7; m.box((x + u * c_, y + 0.42, z - u * s_), (0.02, 0.005, Dd - 0.04), C["wood2"], yaw=yaw)
    for u in (-L / 2 + 0.1, L / 2 - 0.1):
        for v in (-Dd / 2 + 0.1, Dd / 2 - 0.1):
            m.box((x + u * c_ + v * s_, y, z - u * s_ + v * c_), (0.1, 0.36, 0.1), C["wood2"], yaw=yaw)

def cat(m, x, y, z, yaw, col=None):
    col = col if col is not None else H("#c7843f"); c_, s_ = math.cos(yaw), math.sin(yaw)
    P = lambda u, h, v=0.0: (x + u * c_ + v * s_, y + h, z - u * s_ + v * c_)
    b = P(0.0, 0.14); sphere(m, b[0], b[1], b[2], 0.16, col, seg=9, rings=5, sy=0.75)
    hd = P(0.2, 0.25); sphere(m, hd[0], hd[1], hd[2], 0.1, col, seg=8, rings=5)
    for v in (-0.05, 0.05):
        e = P(0.22, 0.34, v); m.box(e, (0.04, 0.06, 0.035), col, yaw=yaw)
    t0, t1 = P(-0.15, 0.1), P(-0.32, 0.02, 0.12); m.beam(t0, t1, 0.035, 0.035, col)


def window(f, m, s, y, w=0.9, h=0.72, lit=False, bars=True, y_off=1.0):
    y0 = y + y_off
    f.box(m, s - 0.06, s + w + 0.06, y0 - 0.06, y0 + h + 0.06, 0.0, 0.03, C["frame"])
    f.box(m, s, s + w, y0, y0 + h, 0.03, 0.04, C["lit"] if lit else C["glass"])
    f.box(m, s + w / 2 - 0.02, s + w / 2 + 0.02, y0, y0 + h, 0.03, 0.05, C["frame"])
    if bars:
        for k in range(1, 6):
            ss = s + w * k / 6; f.box(m, ss - 0.011, ss + 0.011, y0 - 0.02, y0 + h + 0.02, 0.07, 0.09, C["iron"])
        f.box(m, s - 0.04, s + w + 0.04, y0 + h * 0.5 - 0.011, y0 + h * 0.5 + 0.011, 0.07, 0.09, C["iron"])
    f.box(m, s - 0.1, s + w + 0.1, y0 - 0.1, y0 - 0.04, 0.0, 0.1, C["sill"])

def door(f, m, s, y, col=None, w=0.86, panes=True):
    col = col if col is not None else R.pick(DOORS)
    f.box(m, s - 0.07, s + w + 0.07, y, y + 2.0, 0.0, 0.035, C["frame2"])
    f.box(m, s, s + w, y + 0.02, y + 1.92, 0.035, 0.06, col)
    if panes:
        for i in range(2):
            for j in range(2):
                f.box(m, s + 0.1 + i * 0.35, s + 0.41 + i * 0.35, y + 1.12 + j * 0.36, y + 1.42 + j * 0.36, 0.06, 0.07, C["glass"])
    f.box(m, s + w - 0.15, s + w - 0.08, y + 0.95, y + 1.02, 0.06, 0.1, H("#c9b26a"))
    f.box(m, s + w + 0.14, s + w + 0.4, y + 1.5, y + 1.6, 0.0, 0.03, H("#efe9da"))                       # 문패
    f.box(m, s - 0.12, s + w + 0.12, y, y + 0.12, 0.0, 0.22, C["curb"])                                      # 문턱 돌

def stovepipe(f, s, y, top):
    """연탄 난로 연통: 벽을 뚫고 나와 처마 위로 올라가요."""
    x, z = f.P(s, 0.16)
    D.beam(f.v(s, y + 1.6, -0.02), f.v(s, y + 1.6, 0.2), 0.12, 0.12, C["pipe"])
    D.cyl((x, z), 0.06, 0.06, y + 1.54, top, C["pipe"], seg=8)
    D.cyl((x, z), 0.13, 0.03, top, top + 0.12, C["pipe2"], seg=8)
    for yy in np.arange(y + 1.9, top, 0.6): D.cyl((x, z), 0.068, 0.068, yy, yy + 0.03, C["pipe2"], seg=8)

def roof(f, y, h, kind="slate", rise=0.7, oh=0.34, soh=0.2, lean=False, m=None, gable_col=None, weights=0):
    """지붕: 맞배(앞뒤 처마 → 가운데 마루) 또는 외쪽(앞이 높고 뒤가 낮음). 골판(슬레이트·함석) 줄무늬. 돌려주는 값: 마루 높이."""
    m = m or W
    c1, c2 = ROOFS[kind]; L, Dp = f.L, f.Dp
    if lean:
        k = rise / (Dp + 2 * oh); yb = y + h + 0.04 - k * oh                   # 뒤 처마(d = Dp + oh)
        prof = [(-oh, yb + rise), (Dp + oh, yb)]
    else:
        k = rise / (Dp / 2 + oh); ye = y + h + 0.04 - k * oh
        prof = [(-oh, ye), (Dp / 2, ye + rise), (Dp + oh, ye)]
    s0, s1 = -soh, L + soh; n = max(2, int(round((s1 - s0) / 0.15)))
    for i in range(n):
        sa, sb = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; col = c1 if i % 2 == 0 else c2
        for (da, ya), (db, yb_) in zip(prof[:-1], prof[1:]):
            m.quad(f.v(sa, ya, -da), f.v(sb, ya, -da), f.v(sb, yb_, -db), f.v(sa, yb_, -db), col)
    for (da, ya) in (prof[0], prof[-1]):                                         # 처마 끝 띠
        D.beam(f.v(s0, ya - 0.04, -da), f.v(s1, ya - 0.04, -da), 0.05, 0.07, C["fascia"])
    if not lean: D.beam(f.v(s0, prof[1][1] + 0.03, -prof[1][0]), f.v(s1, prof[1][1] + 0.03, -prof[1][0]), 0.16, 0.06, C["ridge"])
    gc = gable_col
    for s in (0.0, L):                                                           # 박공(삼각벽)·옆벽 윗부분
        if lean: m.quad(f.v(s, y + h, 0.0), f.v(s, y + h, -Dp), f.v(s, yb + k * oh, -Dp), f.v(s, yb + rise - k * oh, 0.0), gc)
        else: m.tri(f.v(s, y + h, 0.0), f.v(s, y + h, -Dp), f.v(s, prof[1][1] - 0.02, -Dp / 2), gc)
    for _ in range(weights):                                                     # 지붕 위 누름돌·벽돌·헌 타이어
        ss, dd = R.u(0.4, L - 0.4), R.u(0.2, Dp * (0.9 if lean else 0.4))
        yy = (prof[0][1] + (prof[1][1] - prof[0][1]) * (dd + oh) / (prof[1][0] + oh)) + 0.02
        p = f.v(ss, yy, -dd)
        if R.chance(0.5): tire(D, p[0], p[1] - 0.04, p[2], r=R.u(0.24, 0.3))
        else: D.box((p[0], p[1] - 0.02, p[2]), (0.22, 0.09, 0.11), C["brick"], yaw=R.u(0, 3))
    return max(p_[1] for p_ in prof)


def house(x0, x1, z0, z1, y, side, h=None, kind=None, wall=None, door_s=None, wins=None, lit=0.35, pipe=True, lean=None,
          deco=True, back_wins=False, weights=None, m=None):
    """보통 집: 벽 덩어리 + 아래 시멘트 띠 + 문·창(쇠창살) + 지붕 + 연통 + 문 앞 살림살이. 돌려주는 값: (Front, 마루 높이)."""
    m = m or W
    h = h if h is not None else R.u(2.35, 2.6)
    wall = wall if wall is not None else jit(R.pick(PLASTER) if R.chance(0.7) else R.pick(PAINT), 0.03)
    kind = kind or R.pick(["slate", "slate", "slate", "tin1", "tin2", "tin3"])
    lean = (kind != "slate" and R.chance(0.7)) if lean is None else lean
    bx(m, x0, x1, y, y + h, z0, z1, wall)
    f = Front(x0, x1, z0, z1, side); L = f.L
    for s_ in ("n", "s", "e", "w"):                                               # 아래 시멘트 띠(네 면)
        g = Front(x0, x1, z0, z1, s_); g.box(D, -0.03, g.L + 0.03, y, y + 0.3, 0.0, 0.025, C["base"])
    coin = R.chance(0.5)                                                                   # (문 자리를 정해 줘도 같은 순서로 뽑아 다른 집 모양이 그대로예요)
    ds = door_s if door_s is not None else (0.35 if coin else max(0.35, L - 1.25))
    door(f, D, ds, y)
    if wins is None:
        wins = [s for s in (ds + 1.25, ds - 1.3) if 0.3 < s < L - 1.2][:1 if L < 4.2 else 2]
        if L > 4.6 and len(wins) < 2: wins.append(L - 1.25 if ds < L / 2 else 0.35)
    for ws in wins: window(f, D, ws, y, lit=R.chance(lit))
    if back_wins:
        bk = Front(x0, x1, z0, z1, {"n": "s", "s": "n", "e": "w", "w": "e"}[side])
        for ws in (0.5, bk.L - 1.4):
            if bk.L > 2.2: window(bk, D, ws, y, w=0.8, h=0.6, lit=R.chance(lit), y_off=1.2)
    top = roof(f, y, h, kind=kind, rise=R.u(0.55, 0.85) if not lean else R.u(0.4, 0.6), lean=lean, m=m, gable_col=wall,
               weights=(R.i(3) if weights is None else weights))
    if pipe and R.chance(0.75):
        sp = min(L - 0.25, (wins[0] + 0.95) if wins else L - 0.3)
        stovepipe(f, sp, y, top + 0.45)
    if deco:
        dx = ds + 0.86 + 0.35
        r = R.u()
        if r < 0.35 and dx + 0.5 < L: coal_stack(m, *f.P(dx + 0.25, 0.32)[:1], y, f.P(dx + 0.25, 0.32)[1], 2, 2, R.i(4) + 3)
        elif r < 0.6 and dx + 0.4 < L: pot_plant(m, *f.P(dx + 0.15, 0.25)[:1], y, f.P(dx + 0.15, 0.25)[1]); pot_plant(m, *f.P(dx + 0.5, 0.22)[:1], y, f.P(dx + 0.5, 0.22)[1], k=0.8)
        elif r < 0.78 and ds - 0.6 > 0: px, pz = f.P(ds - 0.4, 0.3); basin(m, px, y, pz)
        if R.chance(0.4) and ds > 1.0: px, pz = f.P(ds - 0.65, 0.28); onggi(m, px, y, pz, k=0.7)
    return f, top


# ── 바닥·축대·계단 ─────────────────────────────────────────────────────────
from walkkit import ground_rect
ground_rect(W, X0, X1, TZ, LOBBY, 0.0, C["alley"], C["alley2"], step=1.0)               # 아랫동네 바닥(시멘트 골목)
ground_rect(W, X0, X1, LOBBY, Z1, 0.0, C["lobby"], C["lobby2"], step=2.0)               # 들머리(박물관 바닥)
D.box((0.0, 0.0, LOBBY), (X1 - X0, 0.012, 0.08), H("#c9b26a"))                          # 바닥 경계 놋쇠 띠
for xa, xb in ((X0, STW[0]), (STW[1], STE[0]), (STE[1], X1)):                           # 윗동네 마당(돌 축대 위)
    bx(W, xa, xb, 0.0, TY, Z0, TZ, C["stone2"])
ground_rect(W, X0, X1, Z0, TZ, TY + 0.001, C["terr"], C["terr2"], step=1.0)
stone_wall(D, (-4.4, TZ + 0.06), (4.4, TZ + 0.06), 0.0, TY, C["stone"], C["stone2"], block=0.9, thick=0.12, cap=C["cap"], rnd=R)   # 공동수도 마당 뒤 돌 축대
for xa in (STW, STE):                                                                   # 계단(7단, 단마다 높이 0.17 m)
    for k in range(7):
        za, zb = ST_Z0 - k * 0.4, ST_Z0 - (k + 1) * 0.4; yk = TY * (k + 1) / 7
        bx(W, xa[0], xa[1], 0.0, yk, za, zb, mix(C["stone"], C["cap"], 0.4 + 0.08 * (k % 2)))
        bx(D, xa[0], xa[1], yk, yk + 0.006, za - 0.03, za + 0.0, H("#6c675e"))           # 디딤판 앞 모서리
    cx_ = xa[0] + 0.18; D.beam((cx_, 0.95, ST_Z0 + 0.2), (cx_, TY + 0.95, TZ - 0.2), 0.05, 0.05, C["iron"])       # 손잡이
    for zz, yy in ((ST_Z0 + 0.2, 0.0), (TZ - 0.2, TY), ((ST_Z0 + TZ) / 2, TY / 2)): D.cyl((cx_, zz), 0.025, 0.025, yy, yy + 0.95, C["iron"], seg=6)

# 공동수도 마당: 물 빠지는 도랑과 젖은 자리
bx(D, -3.2, 3.2, 0.0, 0.004, TZ + 0.05, TZ + 0.35, C["wet"])
for k in range(12): D.box((-2.9 + k * 0.5, 0.004, TZ + 0.2), (0.32, 0.004, 0.2), C["iron"])
D.cyl((0.0, TZ + 0.9), 0.0, 1.1, 0.002, 0.004, C["wet"], seg=20)


# ── 집들 ─────────────────────────────────────────────────────────────────
TOPS = {}
south_row = [(-20.0, -15.6), (-15.6, -11.0), (-11.0, -6.6), (6.6, 11.2), (11.2, 15.6), (15.6, 20.0)]
for xa, xb in south_row: TOPS[(xa, "S")] = house(xa, xb, 4.8, LOBBY, 0.0, "n", back_wins=True, **({"kind": "slate", "lean": False} if xa == -15.6 else {}))[1]
for xa, xb, side in ((-20.0, -16.4, "e"), (-14.0, -11.4, "s"), (-6.0, -3.2, "s"), (3.2, 6.0, "s"), (11.4, 14.0, "s"), (16.4, 20.0, "w")):
    # 계단 옆 두 집: 문·창이 계단에 묻히지 않게 골목 쪽(남쪽 끝)에 문, 가운데 창
    house(xa, xb, TZ, 2.4, 0.0, side, **({"door_s": 5.4 - 1.25, "wins": [2.85]} if side in "ew" else {}))
for xa, xb, side in ((-20.0, -16.4, "e"), (-9.2, -4.4, "n"), (4.4, 9.2, "n"), (16.4, 20.0, "w")):
    house(xa, xb, -7.4, TZ, TY, side)
for xa, xb in ((-4.4, 0.0), (0.0, 4.4)):                                                 # 공동수도 마당 위 집(뒤로 물려 지어 앞에 장독 마당)
    house(xa, xb, -7.4, -4.4, TY, "n", back_wins=True, lean=False, kind="slate")
for xa, xb in ((-20.0, -15.0), (-15.0, -10.0), (-10.0, -4.5), (4.5, 10.0), (10.0, 15.0), (15.0, 20.0)):
    house(xa, xb, -14.8, -9.8, TY, "s")
f_w, _ = house(-14.0, -9.2, -7.4, TZ, TY, "n", door_s=2.2, wins=[0.4, 3.6], deco=False, kind="slate", lean=False)   # 물 배달 받는 집
f_c, _ = house(9.2, 14.0, -7.4, TZ, TY, "n", door_s=1.0, wins=[2.6], deco=False, kind="tin2", lean=True)            # 연탄 배달 받는 집

# 물 배달 받는 집: 문 옆 큰 물독(뚜껑) + 작은 장독들
px, pz = f_w.P(3.25, 0.35); onggi(W, px, TY, pz, k=1.25)
for k, (s_, o_) in enumerate(((3.9, 0.28), (4.4, 0.3))): px, pz = f_w.P(s_, o_); onggi(W, px, TY, pz, k=0.8 - 0.1 * k)
# 연탄 배달 받는 집: 문 옆 연탄 광(지붕 덮은 낮은 칸) — 연탄이 거의 바닥났어요
for s_ in (2.0, 3.6): f_c.box(W, s_, s_ + 0.08, TY, TY + 1.1, 0.0, 0.7, C["wood2"])
f_c.box(W, 1.95, 3.73, TY + 1.1, TY + 1.16, -0.05, 0.75, C["tin2"])
f_c.box(W, 2.08, 3.6, TY, TY + 0.02, 0.0, 0.66, H("#3a3735"))
px, pz = f_c.P(2.5, 0.35); coal_stack(W, px, TY, pz, 2, 2, 1)

# 공동수도 마당 위 장독 마당(빨랫줄·장독대·난간)
for x in np.arange(-4.2, 4.3, 1.4): D.cyl((x, TZ - 0.12), 0.03, 0.03, TY, TY + 0.85, C["iron"], seg=6)
D.beam((-4.25, TY + 0.85, TZ - 0.12), (4.25, TY + 0.85, TZ - 0.12), 0.04, 0.04, C["iron"]); D.beam((-4.25, TY + 0.45, TZ - 0.12), (4.25, TY + 0.45, TZ - 0.12), 0.03, 0.03, C["iron"])
for x in (-1.25, -0.65, 2.6, 3.3, 3.95):                                                  # 장독대(땅에 놓인 독 — 서쪽 돌판 장독대와 겹치지 않게)
    onggi(W, x, TY, -3.8 + R.u(-0.15, 0.15), k=R.u(0.75, 1.0))
bx(W, -3.9, -1.8, TY, TY + 0.12, -4.25, -3.4, C["cap"])
for x in (-3.6, -3.05, -2.45, -1.95): onggi(W, x, TY + 0.12, -3.85, k=R.u(0.55, 0.75), lid=R.chance(0.7))
for (a, b_) in (((-1.4, TY + 1.95, -3.7), (2.2, TY + 1.95, -3.7)),):                   # 빨랫줄
    D.beam(a, b_, 0.015, 0.015, C["wire"])
    for k, x in enumerate(np.arange(-1.2, 2.1, 0.48)):
        col = H(["#f2efe6", "#c84a3a", "#3f6fb5", "#e9c46a", "#f2efe6", "#6d9a5b", "#e8a0b0"][k % 7])
        lp = Mesh(); lp.box((0.0, -0.42, 0.0), (0.38, 0.42, 0.02), col); lp.box((0.0, -0.06, 0.0), (0.06, 0.06, 0.03), H("#d9b46a"))
        PARTS.append((f"laundry{k}", f"laundry{k % 7}", lp, (x, TY + 1.95, -3.7), 0.0, {"kind": "sway", "phase": k * 0.7}))
standing_person(W, 2.0, TY, -3.75, math.pi / 2 + 0.3, H("#d9cbb0"), H("#5a4a3c"), skin=SKIN[1], hair=HAIR[0], style="bun", skirt=True, pose=1)   # 빨래 너는 아주머니


# ── 1) 송현상회(구멍가게): 남쪽 줄 동쪽 모퉁이, 앞 = 북(아랫골목), 서쪽 벽이 들머리 길을 봐요 ─────────────
SX0, SX1, SZ0, SZ1 = 1.2, 6.6, 4.8, LOBBY
f = Front(SX0, SX1, SZ0, SZ1, "n"); hS = 2.9; wallS = H("#dcd3bf")
bx(W, SX0, SX1, 0.0, hS, SZ1 - 0.2, SZ1, wallS); bx(W, SX1 - 0.2, SX1, 0.0, hS, SZ0, SZ1, wallS); bx(W, SX0, SX0 + 0.2, 0.0, hS, SZ0, SZ1, wallS)
f.box(W, 0.0, f.L, 2.25, hS, -0.2, 0.0, wallS)                                           # 앞 위 벽(간판 자리)
for s_ in (0.0, f.L - 0.15): f.box(W, s_, s_ + 0.15, 0.0, 2.25, -0.15, 0.0, C["wood2"])  # 앞 기둥
f.box(W, 1.6, 1.75, 0.0, 2.25, -0.15, 0.0, C["wood2"])
for k, s_ in enumerate((0.15, 0.22)): f.box(D, s_, s_ + 0.7, 0.05, 2.2, -0.1 - 0.05 * k, -0.06 - 0.05 * k, C["frame"]); f.box(D, s_ + 0.06, s_ + 0.64, 0.12, 2.12, -0.1 - 0.05 * k, -0.07 - 0.05 * k, H("#9fb6bf"))   # 미닫이 유리문(한쪽으로 밀어 열어 둠)
roof(f, 0.0, hS, kind="tin1", rise=0.45, lean=True, gable_col=wallS, weights=1)
f.box(D, 0.3, f.L - 0.3, 2.3, 2.86, 0.02, 0.1, H("#e9e2cc"))                              # 간판 판
sign("송현상회", f.v(f.L / 2, 2.58, 0.105), SIGN_YAW["n"], f.L - 0.8, 0.48, bg="#e9e2cc", fg="#22356f")
for s_ in np.arange(0.0, f.L, 0.6): f.box(D, s_, s_ + 0.6, 2.3, 2.34, 0.0, 0.85, C["tin1"] if int(s_ / 0.6) % 2 == 0 else H("#e8e2d2"))   # 줄무늬 차양
# 가게 안: 선반·과자 봉지·라면 상자·유리 진열장·사탕 병·백열등
for k in range(3):
    yy = 0.5 + k * 0.55; f.box(WI, 0.3, f.L - 0.3, yy, yy + 0.04, -(f.Dp - 0.2), -(f.Dp - 0.75), C["wood3"])
    s_ = 0.4
    while s_ < f.L - 0.6:
        wb = R.u(0.14, 0.3); hb = R.u(0.18, 0.4)
        f.box(WI, s_, s_ + wb, yy + 0.04, yy + 0.04 + hb, -(f.Dp - 0.3), -(f.Dp - 0.6), H(R.pick(["#e04a3a", "#f2c230", "#3f6fb5", "#e8e2d2", "#2a8a5a", "#f08a3a", "#c84a8a", "#7a4a2a"])))
        s_ += wb + 0.03
for s_ in (0.25, 4.6):                                                                   # 옆 선반
    f.box(WI, s_, s_ + 0.5, 0.0, 1.8, -(f.Dp - 1.0), -1.0, C["wood2"])
    for yy in (0.5, 1.0, 1.45): f.box(WI, s_ + 0.03, s_ + 0.47, yy, yy + 0.28, -(f.Dp - 1.1), -1.1, H(R.pick(["#e04a3a", "#f2c230", "#3f6fb5", "#f08a3a"])))
f.box(WI, 1.9, 3.6, 0.0, 0.85, -1.9, -1.4, C["wood2"]); f.box(WI, 1.92, 3.58, 0.85, 0.88, -1.88, -1.42, H("#9fb6bf"))   # 진열장
for k, s_ in enumerate((2.1, 2.55, 3.0, 3.4)):
    px, pz = f.P(s_, -1.65); lathe(WI, px, pz, [(0.0, 0.88), (0.1, 0.88), (0.11, 1.12), (0.07, 1.16), (0.08, 1.2)], H("#a9cbd6"), seg=10)
    for j in range(5): sphere(WI, px + R.u(-0.05, 0.05), 0.92 + j * 0.035, pz + R.u(-0.05, 0.05), 0.03, H(R.pick(["#e04a3a", "#f2c230", "#3f9a5a", "#e87ab0"])), seg=5, rings=3)
for k in range(4):                                                                       # 라면 상자 더미(가게 앞)
    px, pz = f.P(4.2 + (k % 2) * 0.52, -0.55 - (k // 2) * 0.05); WI.box((px, (k // 2) * 0.34, pz), (0.5, 0.33, 0.38), H("#e0782a"), top=H("#f0a04a"))
for k in range(3):                                                                       # 병 상자(가게 앞)
    px, pz = f.P(0.5 + k * 0.44, 0.35); W.box((px, k // 2 * 0.0, pz), (0.42, 0.26, 0.32), H("#e9b425"))
    for i in range(3):
        for j in range(2):
            bq = f.P(0.5 + k * 0.44 - 0.13 + i * 0.13, 0.35 - 0.07 + j * 0.14); W.cyl(bq, 0.03, 0.03, 0.26, 0.48, H("#4a2a1a"), seg=6, top=H("#c9b26a"))
px, pz = f.P(2.3, 0.75); bench_low(W, px, 0.0, pz, 0.0, L=1.4)                           # 가게 앞 평상 의자
seated_person(W, *f.P(2.0, 0.75)[:1], 0.42, f.P(2.0, 0.75)[1], FIG_YAW["n"], H("#e9e2cc"), H("#5a4a3c"), skin=SKIN[1], hair=H("#8a8a8a"), style="bun", sleeve="long")   # 가게 할머니
px, pz = f.P(2.7, -1.5); WI.cyl((px, pz), 0.008, 0.008, 2.0, 2.6, C["wire"], seg=4); sphere(WI, px, 1.95, pz, 0.07, C["lamp"], seg=6, rings=4)
# 서쪽 벽(들머리 길 쪽) 창
fw_ = Front(SX0, SX1, SZ0, SZ1, "w"); window(fw_, D, 1.6, 0.0, w=1.4, lit=True); window(fw_, D, 3.5, 0.0, w=0.9, lit=False)


# ── 2) 대지이발관: 남쪽 줄 서쪽 모퉁이, 앞 = 북 ───────────────────────────────────────
BX0, BX1 = -6.6, -1.2
f = Front(BX0, BX1, 4.8, LOBBY, "n"); hB = 2.75; wallB = H("#e4dccb")
bx(W, BX0, BX1, 0.0, hB, LOBBY - 0.2, LOBBY, wallB); bx(W, BX0, BX0 + 0.2, 0.0, hB, 4.8, LOBBY, wallB); bx(W, BX1 - 0.2, BX1, 0.0, hB, 4.8, LOBBY, wallB)
f.box(W, 0.0, f.L, 2.2, hB, -0.2, 0.0, wallB); f.box(W, 0.0, 0.9, 0.0, 2.2, -0.2, 0.0, wallB); f.box(W, 2.2, f.L, 0.0, 0.9, -0.2, 0.0, wallB)
f.box(D, 0.9, 0.96, 0.0, 2.2, -0.2, 0.0, C["frame2"]); f.box(D, 2.2, 3.5, 0.0, 0.06, -0.34, -0.26, C["frame2"])   # 미닫이 유리문: 옆 유리창 뒤로 밀어 열어 둔 모습(문틀 + 레일)
for s_ in (2.2, 3.3, 4.4): f.box(D, s_, s_ + 0.05, 0.9, 2.2, -0.2, 0.0, C["frame2"])
f.box(D, 2.2, f.L, 2.17, 2.22, -0.2, 0.0, C["frame2"])
roof(f, 0.0, hB, kind="slate", rise=0.75, gable_col=wallB, weights=0)
f.box(D, 0.3, f.L - 0.3, 2.28, 2.8, 0.02, 0.1, H("#f4f1e6"))
sign("대지이발관", f.v(f.L / 2, 2.54, 0.105), SIGN_YAW["n"], f.L - 0.8, 0.46, bg="#f4f1e6", fg="#1d3f8f")
# 이발소 기둥(빨강·하양·파랑 줄무늬가 빙글빙글): 움직이는 조각
POLE = Mesh(); seg_, rings_ = 14, 18
for j in range(rings_):
    for i in range(seg_):
        a0, a1 = 2 * math.pi * i / seg_, 2 * math.pi * (i + 1) / seg_; y0, y1 = 0.7 * j / rings_, 0.7 * (j + 1) / rings_
        band = int(math.floor(((i + 0.5) / seg_ * 3 + (y0 + y1) / 2 * 4.3) % 3)); col = [H("#d8302a"), H("#f4f2ec"), H("#2449a8")][band]
        r_ = 0.09; POLE.quad(np.array([r_ * math.cos(a0), y0, r_ * math.sin(a0)]), np.array([r_ * math.cos(a1), y0, r_ * math.sin(a1)]),
                            np.array([r_ * math.cos(a1), y1, r_ * math.sin(a1)]), np.array([r_ * math.cos(a0), y1, r_ * math.sin(a0)]), col)
ppx, ppz = BX1 - 0.25, 4.8 - 0.2
PARTS.append(("barberpole", "barberpole", POLE, (ppx, 1.25, ppz), 0.0, {"kind": "turn", "speed": 1.6}))
D.cyl((ppx, ppz), 0.12, 0.12, 1.18, 1.25, H("#c9ced2"), seg=12, top=H("#dfe3e6")); D.cyl((ppx, ppz), 0.12, 0.06, 1.95, 2.08, H("#c9ced2"), seg=12)
D.beam((ppx, 1.6, ppz), (ppx, 1.6, ppz + 0.2), 0.04, 0.04, C["iron"])
# 안: 이발 의자·손님·이발사·거울·선반·대기 의자·난로
MW = BX0 + 0.2                                                                            # 서쪽 안벽: 거울과 선반
bx(WI, MW, MW + 0.02, 1.0, 1.9, 6.0, 9.4, H("#e3eaeb")); bx(WI, MW, MW + 0.2, 0.85, 0.95, 5.9, 9.5, C["wood3"])
for k in range(9): WI.cyl((MW + 0.1, 6.1 + k * 0.38), 0.035, 0.035, 0.95, 1.12 + 0.04 * (k % 3), H(R.pick(["#3f9a5a", "#c84a3a", "#e9c46a", "#7a4aa0", "#f2efe6"])), seg=6)
for k, cz in enumerate((6.9, 8.6)):                                                       # 이발 의자(서쪽 거울을 봐요) + 흰 보자기 손님 + 이발사
    sx = -5.3
    WI.cyl((sx, cz), 0.28, 0.32, 0.0, 0.12, H("#c9ced2"), seg=12); WI.cyl((sx, cz), 0.08, 0.08, 0.12, 0.42, H("#9ea3a6"), seg=8)
    WI.box((sx, 0.42, cz), (0.56, 0.12, 0.56), H("#8a2a2a")); WI.box((sx + 0.26, 0.54, cz), (0.1, 0.7, 0.56), H("#8a2a2a")); WI.box((sx + 0.28, 1.24, cz), (0.08, 0.16, 0.22), H("#f2efe6"))
    for v in (-0.28, 0.28): WI.box((sx, 0.54, cz + v), (0.5, 0.22, 0.06), H("#c9ced2"))
    WI.box((sx - 0.5, 0.2, cz), (0.3, 0.04, 0.4), H("#c9ced2"))
    seated_person(WI, sx - 0.02, 0.48, cz, math.pi, H("#f4f4f0"), H("#3a3a40"), skin=SKIN[k], hair=HAIR[k], sleeve="long")
    WI.cyl((sx - 0.05, cz), 0.34, 0.3, 0.9, 1.4, H("#f4f4f0"), seg=12, cap=False)
    standing_person(WI, sx + 0.7, 0.0, cz + 0.35, math.pi - 0.35, H("#f4f4f0"), H("#4a4e58"), skin=SKIN[(k + 1) % 3], hair=HAIR[3 - k], sleeve="long", scale=1.0 - 0.02 * k)
bench_low(WI, BX1 - 0.55, 0.0, 8.4, math.pi / 2, L=1.8); seated_person(WI, BX1 - 0.55, 0.42, 8.1, math.pi, H("#6b5a48"), H("#3a3a40"), skin=SKIN[1], hair=HAIR[0], sleeve="long")
WI.box((BX1 - 0.95, 0.9, 8.1), (0.04, 0.32, 0.42), H("#efe9da"))                       # 신문 보는 손님
WI.cyl((BX1 - 0.6, 6.0), 0.2, 0.2, 0.0, 0.6, H("#3a3735"), seg=10, top=H("#55504c")); WI.cyl((BX1 - 0.6, 6.0), 0.06, 0.06, 0.6, 2.75, C["pipe"], seg=8)   # 연탄 난로
px, pz = -4.0, 7.7; WI.cyl((px, pz), 0.008, 0.008, 2.05, 2.75, C["wire"], seg=4); sphere(WI, px, 2.0, pz, 0.07, C["lamp"], seg=6, rings=4)
window(Front(BX0, BX1, 4.8, LOBBY, "e"), D, 1.8, 0.0, w=1.2, lit=True)


# ── 3) 연탄가게: 가운데 아랫줄 동쪽, 앞 = 남(아랫골목) ─────────────────────────────────────
CX0, CX1 = 6.0, 11.4
f = Front(CX0, CX1, TZ, 2.4, "s"); hC = 2.6; wallC = H("#cfc6b6")
bx(W, CX0, CX1, 0.0, hC, TZ, TZ + 0.2, wallC); bx(W, CX0, CX0 + 0.2, 0.0, hC, TZ, 2.4, wallC); bx(W, CX1 - 0.2, CX1, 0.0, hC, TZ, 2.4, wallC)
f.box(W, 0.0, f.L, 2.1, hC, -0.2, 0.0, wallC)
for s_ in (0.0, 2.6, f.L - 0.14): f.box(W, s_, s_ + 0.14, 0.0, 2.1, -0.14, 0.0, C["wood2"])
roof(f, 0.0, hC, kind="tin3", rise=0.45, lean=True, gable_col=wallC, weights=2)
bx(WI, CX0 + 0.2, CX1 - 0.2, 0.0, 0.006, TZ + 0.2, 2.4, H("#3b3836"))                  # 까만 연탄 가루 바닥
f.box(D, 0.3, f.L - 0.3, 2.14, 2.56, 0.02, 0.1, H("#f2c230"))
sign("연탄", f.v(f.L / 2, 2.35, 0.105), SIGN_YAW["s"], 2.6, 0.38, bg="#f2c230", fg="#1d1d1d", s="연탄 팝니다")
for k in range(5):                                                                       # 안쪽 연탄 벽(천장까지)
    px, pz = f.P(0.75 + k * 0.92, -(f.Dp - 0.45)); coal_stack(WI, px, 0.0, pz, 5, 1, 12)
for k in range(2):
    px, pz = f.P(0.8 + k * 0.92, -2.4); coal_stack(WI, px, 0.0, pz, 5, 1, 8)
px, pz = f.P(4.2, -1.4); coal_stack(WI, px, 0.0, pz, 4, 3, 6)
px, pz = f.P(3.4, 0.55); coal_stack(W, px, 0.0, pz, 3, 2, 4)                            # 가게 앞에도 조금
handcart(W, 18.2, 0.0, 3.0, 0.0)                                                        # 연탄 실은 리어카(동쪽 골목 막다른 끝 — 계단 가는 길을 막지 않게)
# 연탄장수: 지게에 연탄을 지고 서 있어요
JX, JZ = CX0 + 2.0, 1.25
standing_person(WI, JX, 0.0, JZ, -math.pi / 2 + 0.35, H("#6b5a48"), H("#3d3a36"), skin=SKIN[2], hair=HAIR[0], sleeve="long", cap=H("#3a3a40"))
for v in (-0.18, 0.18):                                                                  # 지게(등 뒤)
    WI.beam((JX + v, 0.15, JZ - 0.35), (JX + v * 0.7, 1.75, JZ - 0.3), 0.05, 0.05, C["wood"])
WI.beam((JX - 0.2, 0.55, JZ - 0.42), (JX + 0.2, 0.55, JZ - 0.42), 0.04, 0.04, C["wood"])
coal_stack(WI, JX, 0.6, JZ - 0.52, 2, 1, 6)
ash_pile(W, 19.3, 0.0, 3.1, n=16)                                                       # 골목 끝 연탄재


# ── 4) 은율솜틀집: 가운데 아랫줄 서쪽, 앞 = 남 ──────────────────────────────────────────
MX0, MX1 = -11.4, -6.0
f = Front(MX0, MX1, TZ, 2.4, "s"); hM = 2.65; wallM = H("#e2c9a0")
bx(W, MX0, MX1, 0.0, hM, TZ, TZ + 0.2, wallM); bx(W, MX0, MX0 + 0.2, 0.0, hM, TZ, 2.4, wallM); bx(W, MX1 - 0.2, MX1, 0.0, hM, TZ, 2.4, wallM)
f.box(W, 0.0, f.L, 2.15, hM, -0.2, 0.0, wallM); f.box(W, 0.0, 1.1, 0.0, 2.15, -0.2, 0.0, wallM)
window(f, D, 0.15, 0.0, w=0.8, lit=True)
for s_ in (1.1, f.L - 0.14): f.box(W, s_, s_ + 0.14, 0.0, 2.15, -0.14, 0.0, C["wood2"])
roof(f, 0.0, hM, kind="slate", rise=0.7, gable_col=wallM, weights=1)
f.box(D, 0.3, f.L - 0.3, 2.2, 2.62, 0.02, 0.1, H("#f4efe0"))
sign("은율솜틀집", f.v(f.L / 2, 2.41, 0.105), SIGN_YAW["s"], f.L - 0.8, 0.38, bg="#f4efe0", fg="#7a2a2a")
bx(WI, MX0 + 0.2, MX1 - 0.2, 0.0, 0.006, TZ + 0.2, 2.4, H("#cfc5b2"))
# 솜틀기: 짙은 초록 기계 몸통 + 큰 바퀴 + 벨트 + 솜이 나오는 판
MCX, MCZ = -9.4, -0.9
WI.box((MCX, 0.0, MCZ), (1.7, 1.0, 0.95), H("#3f5a46"), top=H("#4f6a56")); WI.box((MCX + 0.95, 0.55, MCZ), (0.3, 0.1, 0.9), H("#c9ced2"))
wheel_ = Mesh(); wheel_.cyl((0, 0), 0.5, 0.5, -0.04, 0.04, H("#2d3a32"), seg=20, top=H("#3f5a46"))
for k in range(6): a = k * math.pi / 3; wheel_.beam((0, 0.0, 0), (0.45 * math.cos(a), 0.0, 0.45 * math.sin(a)), 0.05, 0.05, H("#2d3a32"))
place(WI, wheel_, MCX - 0.4, 1.1, MCZ + 0.52, yaw=0.0, roll=math.pi / 2)
WI.beam((MCX - 0.4, 1.55, MCZ + 0.5), (MCX + 0.5, 0.95, MCZ + 0.5), 0.06, 0.02, H("#2a2a2a")); WI.beam((MCX - 0.4, 0.65, MCZ + 0.5), (MCX + 0.5, 0.75, MCZ + 0.5), 0.06, 0.02, H("#2a2a2a"))
for k in range(9): sphere(WI, MCX + 1.25 + R.u(-0.15, 0.35), 0.18 + R.u(0, 0.4), MCZ + R.u(-0.45, 0.45), R.u(0.16, 0.26), H("#f6f4ee"), seg=7, rings=4)   # 부푼 솜
for k in range(5):                                                                       # 다 튼 솜이불 더미
    col = H(R.pick(["#e8a0b0", "#9fc0e0", "#f2d68a", "#f6f4ee", "#b8d8a8"]))
    WI.box((-7.0, k * 0.16, 0.9), (1.3, 0.15, 0.9), col, top=tint(col, 0.2))
for k in range(4):
    col = H(R.pick(["#e8a0b0", "#9fc0e0", "#f2d68a", "#f6f4ee"])); WI.box((-10.6, k * 0.16, 0.6), (1.0, 0.15, 0.8), col, top=tint(col, 0.2))
for k in range(6): sphere(WI, -7.2 + R.u(-0.4, 0.4), 0.15, -2.2 + R.u(-0.3, 0.3), R.u(0.18, 0.28), H("#efece4"), seg=7, rings=4)   # 뭉친 헌 솜
standing_person(WI, -7.9, 0.0, 0.1, math.pi + 0.3, H("#cfc5b2"), H("#4a4e58"), skin=SKIN[1], hair=HAIR[2], sleeve="long", apron=H("#8a8a7a"))   # 솜트는 아저씨
for k in range(5): sphere(D, -8.6 + R.u(-1.2, 1.2), R.u(1.3, 2.0), -0.8 + R.u(-1, 1), 0.03, H("#f6f4ee"), seg=4, rings=2)   # 날리는 솜털
px, pz = -8.6, 0.2; WI.cyl((px, pz), 0.008, 0.008, 2.0, 2.6, C["wire"], seg=4); sphere(WI, px, 1.95, pz, 0.07, C["lamp"], seg=6, rings=4)


# ── 5) 공동수도: 마당 가운데, 돌 축대 앞 ────────────────────────────────────────────────
TPX, TPZ = 0.0, TZ + 0.75
W.box((TPX, 0.0, TPZ), (0.36, 1.05, 0.36), H("#a8a397"), top=H("#b8b3a7"))
W.box((TPX, 0.0, TPZ + 0.55), (1.3, 0.28, 0.75), H("#9d988c")); W.box((TPX, 0.24, TPZ + 0.55), (1.1, 0.05, 0.55), H("#6f8691"))   # 물받이(시멘트 통)
D.beam((TPX, 0.88, TPZ + 0.18), (TPX, 0.88, TPZ + 0.42), 0.06, 0.06, H("#c9a64a")); D.beam((TPX, 0.88, TPZ + 0.42), (TPX, 0.7, TPZ + 0.45), 0.05, 0.05, H("#c9a64a"))
D.box((TPX, 0.95, TPZ + 0.3), (0.16, 0.05, 0.05), H("#c9a64a"))
D.box((TPX, 0.66, TPZ + 0.185), (0.34, 0.16, 0.01), H("#e8e2d4"))
sign("공동수도", (TPX, 0.74, TPZ + 0.195), 0.0, 0.32, 0.12, bg="#e8e2d4", fg="#24405f")
for k, (x, z, col) in enumerate(((-0.95, TPZ + 0.35, None), (-1.4, TPZ + 0.5, None), (0.9, TPZ + 0.95, H("#c8552e")), (1.35, TPZ + 0.3, None))):
    bucket(W, x, 0.0, z, col=col)
basin(W, -1.1, 0.0, TPZ + 1.25, r=0.4)
YKX, YKZ = 1.55, TZ + 0.3                                                                 # 물지게(축대에 기대 세움)
D.beam((YKX - 0.6, 0.98, YKZ), (YKX + 0.6, 0.98, YKZ), 0.06, 0.05, C["wood"])
for v in (-0.28, 0.28):                                                                   # 받침대: 가위 다리 둘에 멜대를 걸쳐 두었어요
    for w in (-1, 1): D.beam((YKX + v, 0.0, YKZ + w * 0.24), (YKX + v, 1.06, YKZ - w * 0.05), 0.045, 0.045, C["wood"])
D.beam((YKX - 0.28, 0.42, YKZ + 0.12), (YKX + 0.28, 0.42, YKZ + 0.12), 0.035, 0.035, C["wood"])
for v in (-0.52, 0.52):
    D.beam((YKX + v, 0.96, YKZ), (YKX + v, 0.34, YKZ + 0.08), 0.014, 0.014, C["wire"]); bucket(D, YKX + v, 0.0, YKZ + 0.08, r=0.15, h=0.32)
# 물 받으러 줄 선 사람들
standing_person(W, -1.9, 0.0, TPZ + 0.75, 0.15, H("#d9cbb0"), H("#4a4e58"), skin=SKIN[0], hair=HAIR[1], style="bun", skirt=True, sleeve="long")
bucket(W, -1.55, 0.0, TPZ + 0.95, col=H("#3f6fb5"))
standing_person(W, -2.6, 0.0, TPZ + 1.2, 0.1, H("#c84a3a"), H("#3a3a40"), skin=SKIN[1], hair=HAIR[0], scale=0.72, style="pony")
pyeongsang(W, 2.35, 0.0, 0.6, 0.0, L=1.6, Dd=1.1)                                       # 평상과 할머니
seated_person(W, 2.25, 0.42, 0.65, -math.pi / 2, H("#efe7d2"), H("#6b5a48"), skin=SKIN[2], hair=H("#9a9a9a"), style="bun", legs="out", sleeve="long")
# 딱지치기 하는 아이 둘
standing_person(W, -2.2, 0.0, 1.55, 0.6, H("#e9b425"), H("#2f3b4c"), skin=SKIN[0], hair=HAIR[0], scale=0.7)
standing_person(W, -1.35, 0.0, 1.15, math.pi + 0.6, H("#3f6fb5"), H("#6b4f3a"), skin=SKIN[1], hair=HAIR[3], scale=0.68, pose=1)
for k in range(3): D.box((-1.75 + R.u(-0.2, 0.2), 0.004, 1.35 + R.u(-0.2, 0.2)), (0.14, 0.01, 0.14), H(R.pick(["#e04a3a", "#3f6fb5", "#f2c230"])), yaw=R.u(0, 3))
# 담벼락 표어(확인한 표어 하나만 글씨로, 나머지는 빛바랜 종이)
PX = 3.2 - 0.02
D.box((PX, 1.3, 0.4), (0.02, 0.5, 1.3), H("#f3ecd5"))
sign("오늘은 쥐 잡는 날", (PX - 0.016, 1.55, 0.4), SIGN_YAW["w"], 1.22, 0.42, bg="#f3ecd5", fg="#b0262b")
for (y_, z_, w_, h_, col) in ((1.1, -1.2, 0.6, 0.8, "#e9dcc0"), (1.9, -0.6, 0.5, 0.5, "#d8c9a8"), (1.0, 1.5, 0.55, 0.7, "#e3d3b5")):
    D.box((PX, y_, z_), (0.02, h_, w_), H(col))
for (y_, z_, w_, h_, col) in ((1.2, -1.5, 0.6, 0.75, "#e9dcc0"), (1.0, 1.2, 0.5, 0.6, "#d8c9a8")):
    D.box((-3.2 + 0.02, y_, z_), (0.02, h_, w_), H(col))


# ── 6) 청산학원(야학당): 윗동네 북쪽 줄 가운데, 앞 = 남(윗골목) ──────────────────────────────
QX0, QX1, QZ0, QZ1 = -4.5, 4.5, -14.8, -9.8
f = Front(QX0, QX1, QZ0, QZ1, "s"); hQ = 2.8; wallQ = H("#d6d1c3")
bx(W, QX0, QX1, TY, TY + hQ, QZ0, QZ0 + 0.2, wallQ); bx(W, QX0, QX0 + 0.2, TY, TY + hQ, QZ0, QZ1, wallQ); bx(W, QX1 - 0.2, QX1, TY, TY + hQ, QZ0, QZ1, wallQ)
f.box(W, 0.0, f.L, TY + 2.2, TY + hQ, -0.2, 0.0, wallQ); f.box(W, 0.0, f.L, TY, TY + 0.85, -0.2, 0.0, wallQ)
for s_ in (0.0, 1.8, 3.6, 5.4, 7.2, f.L - 0.12): f.box(W, s_, s_ + 0.12, TY + 0.85, TY + 2.2, -0.2, 0.0, C["wood2"])
for s_ in (0.12, 1.92, 5.52, 7.32): f.box(D, s_, s_ + 1.68, TY + 0.85, TY + 0.9, -0.2, 0.02, C["wood2"])
roof(f, TY, hQ, kind="slate", rise=0.85, gable_col=wallQ, weights=0)
f.box(D, 2.6, 6.4, TY + 2.24, TY + 2.76, 0.02, 0.1, H("#e9e2cc"))
sign("청산학원", f.v(4.5, TY + 2.5, 0.105), SIGN_YAW["s"], 3.4, 0.44, bg="#e9e2cc", fg="#2a2a2a", s="야학")
# 안: 칠판·교탁·긴 책상과 걸상·학생들·선생님·연탄 난로·백열등
bx(WI, -2.2, 2.2, TY + 0.85, TY + 2.15, QZ0 + 0.2, QZ0 + 0.26, H("#2f4a3a")); bx(WI, -2.3, 2.3, TY + 0.8, TY + 0.86, QZ0 + 0.2, QZ0 + 0.34, C["wood3"])
sign("가 갸 거 겨 고 교", (0.0, TY + 1.55, QZ0 + 0.265), 0.0, 4.0, 1.1, bg="#2f4a3a", fg="#efeee4", s="1 + 1 = 2", edge="#2f4a3a")
WI.box((-2.8, TY, QZ0 + 1.1), (0.9, 0.85, 0.5), C["wood3"])
standing_person(WI, -1.6, TY, QZ0 + 0.95, -math.pi / 2, H("#efe7d2"), H("#3a3a40"), skin=SKIN[0], hair=HAIR[0], sleeve="long", pose=1)   # 선생님
for row, zz in enumerate((QZ0 + 2.2, QZ0 + 3.3)):
    for x_ in (-2.2, 1.0):
        WI.box((x_ + 0.6, TY + 0.62, zz), (2.2, 0.05, 0.45), C["wood3"]); WI.box((x_ + 0.6, TY, zz - 0.18), (2.1, 0.62, 0.04), C["wood2"])
        bench_low(WI, x_ + 0.6, TY, zz + 0.5, 0.0, L=2.1, hgt=0.42)
        for k, dx in enumerate((-0.4, 0.5, 1.3)):
            if (row + k + int(x_ > 0)) % 4 == 3: continue
            seated_person(WI, x_ + dx, TY + 0.42, zz + 0.45, math.pi / 2, H(R.pick(["#6b5a48", "#4a4e58", "#efe7d2", "#3f5a46", "#7a3b2e"])), H("#3a3a40"),
                          skin=SKIN[R.i(3)], hair=HAIR[R.i(4)], style=R.pick(["short", "short", "bun", "pony"]), sleeve="long", scale=R.u(0.85, 0.95))
            WI.box((x_ + dx, TY + 0.675, zz + 0.05), (0.26, 0.02, 0.18), H("#f4f1e6"))
WI.cyl((3.2, QZ0 + 2.7), 0.22, 0.22, TY, TY + 0.65, H("#3a3735"), seg=12, top=H("#55504c")); WI.cyl((3.2, QZ0 + 2.7), 0.06, 0.06, TY + 0.65, TY + 2.2, C["pipe"], seg=8)
WI.beam((3.2, TY + 2.2, QZ0 + 2.7), (3.2, TY + 2.2, QZ0 + 0.2), 0.12, 0.12, C["pipe"])
for x_ in (-1.0, 1.8): WI.cyl((x_, QZ0 + 2.6), 0.008, 0.008, TY + 2.15, TY + hQ, C["wire"], seg=4); sphere(WI, x_, TY + 2.1, QZ0 + 2.6, 0.07, C["lamp"], seg=6, rings=4)


# ── 전봇대·전깃줄·가로등 ─────────────────────────────────────────────────────────────────
POLES = [(-12.6, 0.0, 4.62, -1), (-1.5, 0.0, 2.58, 1), (8.0, 0.0, 4.62, -1), (17.5, 0.0, 2.58, 1), (-17.8, TY, -9.62, 1), (-6.2, TY, -7.58, -1), (6.0, TY, -9.62, 1), (17.8, TY, -7.58, -1)]
for x, y, z, dz in POLES:                                                                # dz: 골목 쪽(+1 남, -1 북)
    D.cyl((x, z), 0.13, 0.1, y, y + 7.2, C["pole"], seg=8, top=H("#5a4a3a"))
    D.box((x, y + 6.6, z), (1.5, 0.1, 0.1), C["pole"])
    for dx in (-0.6, 0.0, 0.6): D.cyl((x + dx, z), 0.03, 0.03, y + 6.7, y + 6.82, H("#e8e2d4"), seg=6)
    sz = z + 0.75 * dz; D.beam((x, y + 3.6, z), (x, y + 3.6, sz), 0.04, 0.04, C["iron"])
    D.cyl((x, sz), 0.28, 0.06, y + 3.45, y + 3.62, C["shadeg"], seg=10); sphere(D, x, y + 3.42, sz, 0.08, C["lamp"], seg=6, rings=4)
    D.box((x, y + 1.3, z + 0.135 * dz), (0.3, 0.42, 0.02), H(R.pick(["#e9dcc0", "#d8c9a8", "#efe7d2"])))   # 기둥에 붙은 종이
def wire(a, b, sag=0.45, n=8):
    a, b = np.asarray(a, float), np.asarray(b, float)
    pts = [a + (b - a) * t + np.array([0.0, -sag * 4 * t * (1 - t), 0.0]) for t in np.linspace(0, 1, n + 1)]
    for p, q in zip(pts[:-1], pts[1:]): D.beam(p, q, 0.022, 0.022, C["wire"])
for i, j in ((0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7)):
    (xa, ya, za, _), (xb, yb, zb, _) = POLES[i], POLES[j]
    for dx in (-0.6, 0.6): wire((xa + dx, ya + 6.78, za), (xb + dx, yb + 6.78, zb), sag=0.6)
for (x, y, z), (hx, hz, hy) in (((-12.6, 0.0, 4.62), (-13.0, 4.8, 2.6)), ((8.0, 0.0, 4.62), (9.0, 4.8, 2.6)), ((-1.5, 0.0, 2.58), (-3.6, 2.4, 2.5)),
                                 ((-6.2, TY, -7.58), (-7.0, -7.4, TY + 2.5)), ((6.0, TY, -9.62), (7.5, -9.8, TY + 2.6)), ((17.5, 0.0, 2.58), (18.4, 2.4, 2.5))):
    wire((x, y + 6.0, z), (hx, hy, hz), sag=0.35, n=6)                                    # 집으로 들어가는 선


# ── 골목 살림살이 더 ─────────────────────────────────────────────────────────────────
ash_pile(W, -19.3, 0.0, 2.85, n=12); ash_pile(W, 18.8, TY, -8.0, n=10); ash_pile(W, -19.2, TY, -8.9, n=8)
handcart(W, -18.4, 0.0, 4.0, math.pi, load=False)
for x, z, y in ((-13.0, 4.55, 0.0), (-8.0, -7.65, TY), (13.0, -9.55, TY)): pot_plant(W, x, y, z); pot_plant(W, x + 0.45, y, z, k=0.8)
for x, z in ((-19.4, -9.2), (-5.4, -9.6), (19.2, -8.6)): basin(W, x, TY, z)
cat(D, -13.3, TOPS[(-15.6, "S")] + 0.06, 7.4, math.pi * 0.85)                            # 지붕 위 고양이
cat(D, 2.95, 0.42, 0.3, math.pi * 0.6, col=H("#2a2a2c"))                                 # 평상 위 까만 고양이


# ── 들머리(박물관 바닥): 안내판·들어가는 문·관람객 ────────────────────────────────────────
bx(W, -6.4, -3.6, 0.0, 2.4, 11.1, 11.22, H("#3a3d44"))
sign("수도국산 달동네박물관", (-5.0, 1.92, 11.23), 0.0, 2.6, 0.7, bg="#2b2f36", fg="#f2e7c9", s="상설전시실 · 1960~70년대 달동네 골목")
sign("이 골목은 자료를 보고 어림해 꾸민 장면이에요", (-5.0, 1.2, 11.23), 0.0, 2.6, 0.5, s="가게 자리는 실제 전시와 다를 수 있어요", bg="#2b2f36", fg="#cfc6b0")
for x in (-6.6, -3.4): W.cyl((x, 11.6), 0.04, 0.05, 0.0, 0.95, H("#c9b26a"), seg=8); sphere(W, x, 0.98, 11.6, 0.06, H("#c9b26a"), seg=6, rings=3)
for k, (x, z, yaw, sh, pa, kk) in enumerate(((-7.3, 12.3, math.pi / 2 - 0.5, "#3f6fb5", "#2f3b4c", 1.0), (-6.7, 12.6, math.pi / 2 - 0.4, "#e07a5f", "#4a5568", 0.96), (-7.0, 11.9, math.pi / 2 - 0.6, "#f2cc8f", "#2b4a6b", 0.7))):
    standing_person(W, x, 0.0, z, yaw, H(sh), H(pa), skin=SKIN[k % 3], hair=HAIR[k % 4], scale=kk, bag=H("#6b4f3a") if k == 0 else None, style="long" if k == 1 else "short", pose=1 if k == 2 else 0)
bx(D, -1.8, 1.8, 2.9, 3.5, LOBBY - 0.08, LOBBY + 0.06, H("#2b2f36"))                     # 골목 들어가는 문 위 현판
for x in (-1.75, 1.6): bx(D, x, x + 0.15, 0.0, 2.95, LOBBY - 0.02, LOBBY + 0.1, H("#2b2f36"))
sign("수도국산 달동네", (0.0, 3.2, LOBBY + 0.065), 0.0, 3.4, 0.55, bg="#2b2f36", fg="#f2e7c9", s="1960~70년대")
bx(HALL, -1.42, 1.42, 0.0, 2.8, Z1 - 0.16, Z1 - 0.12, H("#8f8778"))                      # 들어온 문(남쪽 벽): 문틀 · 두 짝 문 · 창 · 손잡이
for s_ in (-1, 1):
    a_, b_ = sorted((s_ * 0.02, s_ * 1.28)); bx(HALL, a_, b_, 0.04, 2.66, Z1 - 0.21, Z1 - 0.16, H("#6f4f3a")); q0, q1 = sorted((s_ * 0.34, s_ * 1.02))
    bx(D, q0 - 0.05, q1 + 0.05, 1.25, 2.35, Z1 - 0.225, Z1 - 0.21, H("#b9ad96")); bx(D, q0, q1, 1.30, 2.30, Z1 - 0.235, Z1 - 0.225, H("#f2d79a")); bx(D, (q0 + q1) / 2 - 0.02, (q0 + q1) / 2 + 0.02, 1.30, 2.30, Z1 - 0.245, Z1 - 0.235, H("#b9ad96")); bx(D, q0, q1, 1.78, 1.82, Z1 - 0.245, Z1 - 0.235, H("#b9ad96"))
    bx(D, q0 - 0.05, q1 + 0.05, 0.30, 1.05, Z1 - 0.225, Z1 - 0.21, H("#7d5b43")); D.beam((s_ * 0.13, 0.95, Z1 - 0.29), (s_ * 0.13, 1.35, Z1 - 0.29), 0.035, 0.035, H("#d9c27a")); [D.beam((s_ * 0.13, yy, Z1 - 0.29), (s_ * 0.13, yy, Z1 - 0.20), 0.025, 0.025, H("#d9c27a")) for yy in (0.98, 1.32)]
bx(D, -0.62, 0.62, 2.92, 3.28, Z1 - 0.2, Z1 - 0.1, H("#1f7a4a")); sign("나가는 곳", (0.0, 3.1, Z1 - 0.205), math.pi, 1.16, 0.32, bg="#1f8a52", fg="#ffffff")
for x in (-14.0, -10.0, 8.0, 12.0): bench_low(W, x, 0.0, 15.8, 0.0, L=2.2)
for x in (-16.0, 16.0): pot_plant(W, x, 0.0, 18.4, k=1.6)


# ── 전시실 벽(부딪힘)·벽 그림(해 질 녘 산동네)·천장(별 밤하늘) ─────────────────────────────
T = 0.3
bx(HALL, X0 - T, X0, 0.0, HALL_H, Z0 - T, Z1 + T, C["hall"]); bx(HALL, X1, X1 + T, 0.0, HALL_H, Z0 - T, Z1 + T, C["hall"])
bx(HALL, X0, X1, 0.0, HALL_H, Z0 - T, Z0, C["hall"]); bx(HALL, X0, X1, 0.0, HALL_H, Z1, Z1 + T, C["hall"])
SKY = [(0.0, C["mural4"]), (2.6, C["mural5"]), (4.6, C["mural4"]), (6.4, C["mural3"]), (8.0, C["mural2"]), (9.8, C["mural1"]), (HALL_H, C["mural0"])]
WALLS = [((X0, Z1), (X0, Z0), (1.0, 0.0)), ((X0, Z0), (X1, Z0), (0.0, 1.0)), ((X1, Z0), (X1, Z1), (-1.0, 0.0)), ((X1, Z1), (X0, Z1), (0.0, -1.0))]
def mpt(a, b, n_, t, y, off): return np.array([a[0] + (b[0] - a[0]) * t + n_[0] * off, y, a[1] + (b[1] - a[1]) * t + n_[1] * off])
for wi, (a, b, n_) in enumerate(WALLS):
    Lw = math.hypot(b[0] - a[0], b[1] - a[1]); nseg = max(1, int(Lw / 4))
    for i in range(nseg):
        t0, t1 = i / nseg, (i + 1) / nseg
        for (ya, ca), (yb, cb) in zip(SKY[:-1], SKY[1:]):
            n0 = len(MU.p); MU.p += [mpt(a, b, n_, t0, ya, 0.015), mpt(a, b, n_, t1, ya, 0.015), mpt(a, b, n_, t1, yb, 0.015), mpt(a, b, n_, t0, yb, 0.015)]
            MU.c += [ca, ca, cb, cb]; MU.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]
    base_y = TY if wi == 1 else (0.0 if wi == 3 else None)
    for li, (col, off, hlo, hhi, wmin, wmax) in enumerate(((C["hill1"], 0.06, 4.4, 6.4, 1.4, 2.6), (C["hill2"], 0.08, 3.4, 5.1, 1.2, 2.2), (C["hill3"], 0.1, 2.6, 4.0, 1.1, 2.0))):
        s = 0.0
        while s < Lw - 0.3:
            w_ = min(R.u(wmin, wmax), Lw - s); t0, t1 = s / Lw, min(1.0, (s + w_ + 0.17) / Lw)                 # 이웃 집과 살짝 겹쳐 하늘이 실금으로 비치지 않게
            hh = R.u(hlo, hhi) + 0.6 * math.sin(s * 0.21 + li + wi)                       # 산비탈처럼 높낮이
            MU.quad(mpt(a, b, n_, t0, 0.0, off), mpt(a, b, n_, t1, 0.0, off), mpt(a, b, n_, t1, hh, off), mpt(a, b, n_, t0, hh, off), col)
            MU.tri(mpt(a, b, n_, t0 - 0.06 / Lw, hh, off), mpt(a, b, n_, t1 + 0.06 / Lw, hh, off), mpt(a, b, n_, (t0 + t1) / 2, hh + R.u(0.25, 0.5), off), shade(col, 0.15))
            if li == 2:                                                                   # 맨 앞줄 집: 밋밋한 벽이 되지 않게 돌 축대·처마·문·창틀을 그려 넣어요
                q_ = lambda ta, tb, ya, yb, c_, o_=0.004: MU.quad(mpt(a, b, n_, ta, ya, off + o_), mpt(a, b, n_, tb, ya, off + o_), mpt(a, b, n_, tb, yb, off + o_), mpt(a, b, n_, ta, yb, off + o_), c_)
                f_ = lambda u: t0 + (t1 - t0) * u; hb = 0.55 + 0.25 * math.sin(s * 1.7); q_(t0, t1, hh - 0.14, hh, shade(col, 0.45)); q_(t0, t1, 0.0, hb, mix(col, H("#6f675f"), 0.45))
                for rr in range(3): [q_(f_((kk + 0.5 * (rr % 2)) / 5), f_((kk + 0.5 * (rr % 2)) / 5) + 0.02 / Lw, hb * rr / 3, hb * (rr + 1) / 3, shade(col, 0.35), 0.006) for kk in range(5)]; q_(t0, t1, hb * (rr + 1) / 3 - 0.02, hb * (rr + 1) / 3, shade(col, 0.35), 0.006)
                dv, kz = (0.12, 0.62) if int(s * 3) % 2 else (0.66, 0.12); q_(f_(dv), f_(dv) + 0.62 / Lw, hb, hb + 1.45, mix(col, H("#7a5a44"), 0.55)); q_(f_(dv) + 0.05 / Lw, f_(dv) + 0.57 / Lw, hb + 0.75, hb + 1.35, mix(col, C["winm"], 0.55), 0.006)
                q_(f_(kz) - 0.05 / Lw, f_(kz) + 0.55 / Lw, hb + 0.62, hb + 1.22, mix(col, H("#a89a86"), 0.5)); q_(f_(kz), f_(kz) + 0.5 / Lw, hb + 0.67, hb + 1.17, C["winm"] if int(s * 7) % 3 else shade(col, 0.3), 0.006); q_(f_(kz) + 0.235 / Lw, f_(kz) + 0.265 / Lw, hb + 0.67, hb + 1.17, mix(col, H("#a89a86"), 0.5), 0.008)
            for k in range(R.i(3)):                                                       # 불 켜진 작은 창
                if R.chance(0.6):
                    tw = t0 + (t1 - t0) * R.u(0.2, 0.75); yw = hh - R.u(0.6, 1.4)
                    MU.quad(mpt(a, b, n_, tw, yw, off + 0.005), mpt(a, b, n_, tw + 0.22 / Lw, yw, off + 0.005), mpt(a, b, n_, tw + 0.22 / Lw, yw + 0.26, off + 0.005), mpt(a, b, n_, tw, yw + 0.26, off + 0.005), C["winm"] if li > 0 else mix(C["winm"], col, 0.4))
            s += w_ + R.u(0.0, 0.15)
    for k in range(int(Lw * 1.2)):                                                       # 별
        t = R.u(0.02, 0.98); y = R.u(8.2, HALL_H - 0.3); sz = R.u(0.04, 0.1)
        MU.quad(mpt(a, b, n_, t, y, 0.03), mpt(a, b, n_, t + sz / Lw, y, 0.03), mpt(a, b, n_, t + sz / Lw, y + sz, 0.03), mpt(a, b, n_, t, y + sz, 0.03), C["star"])
# 달: 북쪽 벽(윗동네 지붕 너머로 보여요) — 둥근 달 + 달무리
MX, MY, MZ = 7.5, 8.2, Z0 + 0.036                                                      # 산동네 집 그림(0.06~)보다 뒤, 하늘보다 앞
for r0, r1, col, off in ((2.0, 3.2, C["halo"], 0.0), (0.0, 2.05, C["moon"], 0.008)):
    for k in range(40):
        a0, a1 = 2 * math.pi * k / 40, 2 * math.pi * (k + 1) / 40
        p = lambda r, a: np.array([MX + r * math.cos(a), MY + r * math.sin(a), MZ + off])
        if r0 == 0.0: MU.tri(p(0, 0), p(r1, a0), p(r1, a1), col)
        else: MU.quad(p(r0, a0), p(r0, a1), p(r1, a1), p(r1, a0), col)
for (dx, dy, r) in ((-0.6, 0.4, 0.35), (0.5, -0.5, 0.45), (0.3, 0.8, 0.2)):              # 달 무늬
    for k in range(16):
        a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
        MU.tri(np.array([MX + dx, MY + dy, MZ + 0.015]), np.array([MX + dx + r * math.cos(a0), MY + dy + r * math.sin(a0), MZ + 0.015]),
               np.array([MX + dx + r * math.cos(a1), MY + dy + r * math.sin(a1), MZ + 0.015]), H("#e5d7a6"))
CE.quad(np.array([X0, HALL_H, Z0]), np.array([X1, HALL_H, Z0]), np.array([X1, HALL_H, Z1]), np.array([X0, HALL_H, Z1]), C["ceil"])
for k in range(220):
    x, z, sz = R.u(X0 + 0.5, X1 - 0.5), R.u(Z0 + 0.5, Z1 - 0.5), R.u(0.05, 0.13)
    CE.quad(np.array([x, HALL_H - 0.02, z]), np.array([x + sz, HALL_H - 0.02, z]), np.array([x + sz, HALL_H - 0.02, z + sz]), np.array([x, HALL_H - 0.02, z + sz]), C["star"])


# ── 움직이는 사람(골목을 오가요) ─────────────────────────────────────────────────────────
add_walkers(PARTS, [(-12.0, 3.6, 0.0, 22.0), (0.55, 9.2, math.pi / 2, 4.0)], R, y=0.0, prefix="walker", ground=True)
add_walkers(PARTS, [(-12.5, -8.85, 0.0, 9.5), (3.0, -8.4, 0.0, 9.0)], R, y=TY, prefix="walkerU", ground=True)


# ── 자리·글자판·설정 ─────────────────────────────────────────────────────────────────
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
SPOTS = {
    "start": sp(1.2, 0.0, 11.8),
    "f-name": sp(-5.0, 0.0, 12.0),
    "f-shop": sp(4.4, 0.0, 3.7),
    "f-barber": sp(-4.2, 0.0, 3.7),
    "f-alley": sp(-15.2, 0.0, 3.4),
    "f-tap": sp(0.0, 0.0, -0.6),
    "f-coal": sp(9.8, 0.0, 3.4),
    "f-cotton": sp(-9.4, 0.0, 3.4),
    "f-school": sp(0.0, TY, -8.6),
    "f-moon": sp(15.2, TY, -5.2),
    "c-water": sp(1.4, 0.0, -1.0), "c-water-to": sp(-11.2, TY, -8.9),
    "c-coal": sp(6.2, 0.0, 3.4), "c-coal-to": sp(11.8, TY, -8.9),
    "p-stairs": sp(-15.2, TY, -5.6), "p-plaza": sp(-0.2, 0.0, 3.4),
}
# 가게 들여다보기: 골목에서 버튼을 누르면 미추 눈높이(1인칭)로 가게 안을 봐요. 화면을 누르거나 12초가 지나면 그만 봐요
PEEK = [  # id, 버튼, 서는 자리(가게 앞 — 골목을 오가는 사람과 겹치지 않게), 보는 방향(+z = 남), 가는 말, 보는 말
    ("peek-barber", "💈 이발소 안 들여다보기", sp(-3.9, 0.0, 4.5), [-0.45, 0, 1], "이발소 창문으로 가 볼게!", "거울 앞 의자에 손님이 앉아 있어. 이발사 아저씨 가위 소리가 들릴 것 같아!"),
    ("peek-shop", "🍬 구멍가게 안 들여다보기", sp(4.6, 0.0, 4.5), [0, 0, 1], "구멍가게 앞으로 가 볼게!", "알사탕 병, 병 상자, 선반 가득한 물건! 할머니는 가게 앞에 앉아 계셔."),
    ("peek-coal", "⚫ 연탄가게 안 들여다보기", sp(7.4, 0.0, 2.7), [0, 0, -1], "연탄가게 앞으로 가 볼게!", "벽까지 쌓인 연탄! 연탄장수 아저씨가 지게를 지고 서 있어."),
    ("peek-cotton", "🧶 솜틀집 안 들여다보기", sp(-8.0, 0.0, 2.7), [0, 0, -1], "솜틀집 앞으로 가 볼게!", "바퀴 달린 솜틀 기계! 뭉친 솜을 넣으면 폭신하게 다시 펴 줘."),
    ("peek-school", "📖 야학당 안 들여다보기", sp(0.0, TY, -8.3), [0, 0, -1], "야학당 창문으로 가 볼게!", "낮에 일한 사람들이 밤에 모여 공부하던 교실이야. 칠판에 '가 갸 거 겨'!"),
]
for pid, lab, at_, lk, go, hint in PEEK: SPOTS[pid] = at_
SEATS = [{"id": pid, "label": lab, "board": pid, "at": pid, "look": lk, "tilt": -0.1, "dur": 12, "near": 2.0, "quick": True,
          "go": go, "hint": hint + " (화면을 누르면 그만 봐요)", "done": "다 봤다! 골목 구경 계속하자."}
         for pid, lab, at_, lk, go, hint in PEEK]
extras = {"seats": SEATS, "water": -50.0, "minWalkY": -0.5, "cell": 0.5, "spots": SPOTS, "ground": False, "backdrop": "none",
          "camCollide": True, "camMax": 10.0, "dusk": 0.42, "signs": SIGNS}


def save_all(out):
    groups = [(W, "daldongne-walk", "1"), (WI, "daldongne-walkin", "0"), (HALL, "daldongne-hall", "0"),
              (D, "daldongne-nowalk-detail", "1"), (MU, "daldongne-nowalk-mural", "0"), (CE, "daldongne-nowalk-ceil", "0")]
    bake = {n: b for _, n, b in groups}
    p0 = glbkit._pack
    def tuned(mesh, name):
        os.environ["GLB_BAKE"] = bake.get(name.rsplit(" ", 1)[0], "1"); os.environ["GLB_AO_POINTS"] = "700000"
        return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, 200.0) for m, n, _ in groups if len(m.i)], out, "daldongne-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "daldongne-movers.glb"), "daldongne movers", extras)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "daldongne.glb"
    for n_, m_ in (("walk", W), ("walkin", WI), ("hall", HALL), ("detail", D), ("mural", MU), ("ceil", CE)): print("tris", n_, len(m_.i) // 3)
    save_all(out)
    print("spots", SPOTS); print("signs", len(SIGNS))
