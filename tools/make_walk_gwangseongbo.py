"""강화 광성보 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진을 보고 모양을 맞춘 어림 모형이에요(실제 배치·거리와 다를 수 있어요).
- 안해루: 네모난 화강암 성문(홍예 문)과 총안 뚫린 여장, 위의 붉은 기둥·단청·팔작지붕 누각(앞 3칸·옆 2칸), 안쪽 돌계단, 양옆으로 이어지는 성벽
- 광성돈대: 둥근 돌담(높이 약 3 m)에 포좌 넷과 돌문, 안쪽 돌계단, 잔디 마당의 대포 세 문(홍이포·소포·불랑기)
- 손돌목돈대: 언덕 위 둥근 돈대(둘레 약 108 m, 포좌 셋)와 어재연 장군 '수(帥)'자기
- 용두돈대: 바다(염하)로 용머리처럼 뻗은 바위 능선 위 성벽길과 끝의 둥근 돈대·기념비
- 신미순의총(봉분 일곱 기와 곡장), 쌍충비각(홍살 비각), 소나무 숲, 해협을 오가는 배, 갈매기
움직이는 것(gwangseongbo-movers.glb): 수자기·깃발, 배 2척, 갈매기.
좌표: x = 동쪽(바다 쪽), z = 남쪽, 미터. 바다 높이 WY = 0.
사용: python make_walk_gwangseongbo.py ../assets/walk/gwangseongbo.glb
"""
import os, sys, numpy as np
os.environ.setdefault("FOLIAGE", "1"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, ribbon, smooth_path, foliage_on, bush_mark
from figures import standing_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR
from walkkit import (Rand, shade, tint, soft_t, tree, reeds, crowd_person, fishing_boat, gull_body, gull_wing, place, scaled,
                     cloth_flag, hanok_roof, hangul_text, tuft, wildflower, pavilion, castle_piece, castle_wall, cannon_big, cannon_small, chain_fence,
                     plaque, stele, mound, sujagi, GRANITE, PILLAR, DAN_G)

from dapdong_kit import M
import hanok_kit as K
import fortkit as FK
from hanok_kit import C, Face, box as hbox, put as hput, hall, tile_wall
rnd = Rand(21); SIGNS, TWODECK, NEARC, FENCES = [], [], [], []
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
def sign(t, x, y, z, yaw, w, h, s=None, **kw): SIGNS.append({"t": t, "at": sp(x, y, z), "yaw": round(float(yaw), 4), "w": w, "h": h, "bg": "#f1ead6", "fg": "#2a2a2a", **({"s": s} if s else {}), **kw})
def near_cam(o, d, half, a, b, dist, hold, both=True): NEARC.append({"at": [round(float(v), 2) for v in o], "dir": [round(float(v), 4) for v in d], "half": half, "from": a, "to": b, "dist": dist, "hold": hold, "grow": .5, **({"both": 1} if both else {})})
def info_board(x, z, yaw, t, s_, y=None, w=1.5, h=.95):
    """나무 안내판: 두 다리와 작은 지붕. yaw = 읽는 쪽(0 = +z)."""
    y = H(x, z) if y is None else y; q = Mesh(); W_, W2 = M("#6d4f35", "wood"), M("#7d5d40", "hwood")
    for a in (-w / 2 - .04, w / 2 + .04): hbox(q, a - .06, a + .06, -.4, 1.02 + h, -.06, .06, W_)
    hbox(q, -w / 2, w / 2, .78, .82 + h, -.04, .03, M("#5b4636", "plain"))
    for k_ in (-1, 1): FK.Q(q, V(-w / 2 - .22, .98 + h, k_ * .24), V(w / 2 + .22, .98 + h, k_ * .24), V(w / 2 + .22, 1.12 + h, 0), V(-w / 2 - .22, 1.12 + h, 0), C["tile2"], (0, 1, k_ * .3))
    hbox(q, -w / 2 - .2, w / 2 + .2, .94 + h, .99 + h, -.22, .22, W2); hput(m, q, x, y, z, -yaw)
    sign(t, x + .05 * math.sin(yaw), y + .80 + h / 2, z + .05 * math.cos(yaw), yaw, w - .04, h - .06, s_, bg="#f4efe2", fg="#4a3324", edge="#8a6a4a")
m = Mesh(); PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

WY = 0.0
X0, X1, Z0, Z1 = -220.0, 46.0, -112.0, 112.0
def xs(z): return 30.0 + 5.0 * np.sin(z / 23.0) + 3.0 * np.cos(z / 41.0)        # 바닷가 선
V = lambda x, y, z: np.array([x, y, z], float)
def sstep(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

FORTS = {"gwangseong": ((0.0, -35.0), 14.0), "sondolmok": ((5.0, 30.0), 17.2)}      # 손돌목돈대 둘레 약 108 m → 반지름 17.2 m
def raw(x, z):
    h = 4.0 + 2.2 * sstep(-20, -140, x) + 0.6 * np.sin(x / 17.0) * np.cos(z / 23.0)
    h += 6.0 * np.exp(-((x - 5) ** 2 + (z - 30) ** 2) / (2 * 15.0 ** 2))              # 손돌목 언덕
    h += 1.5 * np.exp(-((x + 60) ** 2 + (z + 50) ** 2) / (2 * 30.0 ** 2))
    return h
FLAT = [((-95.0, 0.0), 9.0, raw(-95, 0), 3.0), ((-30.0, 33.0), 9.0, raw(-30, 33) + 0.3, 3.0)]
for k, ((cx, cz), R) in FORTS.items(): FLAT.append(((cx, cz), R + 0.8, raw(cx, cz) + 1.2, 2.6))
GATES = {(0.0, -35.0): [np.pi], (5.0, 30.0): [np.pi, np.pi / 2]}                          # 돈대 문 자리: 문 앞은 길게 비탈져 걸어서 들어갈 수 있어요
def H(x, z):
    h = raw(x, z)
    for (cx, cz), R, hc, band in FLAT:
        r = np.hypot(x - cx, z - cz); w = 1 - sstep(R, R + band, r)
        for g in GATES.get((cx, cz), ()):
            u, v = (x - cx) * np.cos(g) + (z - cz) * np.sin(g), -(x - cx) * np.sin(g) + (z - cz) * np.cos(g)
            w = np.where((u > 0) & (r > R), np.maximum(w, np.clip(1 - (u - R) / 13.0, 0, 1) * (1 - sstep(2.6, 7.0, np.abs(v)))), w)
        h = h * (1 - w) + hc * w
    f = sstep(-2.0, 10.0, xs(z) - x)
    r_ = WY - 1.6 + (h - WY + 1.6) * f; return r_ if np.ndim(r_) else float(r_)

# ── 땅 (높낮이 있는 풀밭 · 바닷가 바위) ───────────────────────────────────
G = [hexcol(c) for c in ("#7ea259", "#789d55", "#83a75e", "#749a52")]
ROCK, ROCK2, SAND, MUD = glbkit.tagged(hexcol("#8a7f66"), 96), glbkit.tagged(hexcol("#7a705a"), 96), hexcol("#b8a98a"), hexcol("#6b5d4c")
STEP = 1.5
def ground_col(x, y, z):
    """땅 색: 갯벌 · 바위 · 모래 · 풀밭. 자리마다 정해져서 칸 경계 없이 부드럽게 이어져요(바둑판 없음)."""
    s = xs(z) - x
    if y < WY + 0.15: return MUD
    if s < 7.5: return glbkit.tagged(mix(ROCK, ROCK2, soft_t(x, z, 0.35)), 96)
    if s < 9.5: return SAND
    nz_ = np.sin(x * 0.11) + np.cos(z * 0.09) + 0.6 * np.sin((x + z) * 0.23) + 0.35 * np.sin(x * 0.7 + z * 1.3)
    t_ = float(np.clip((nz_ + 2.2) / 4.4, 0, 1))
    return glbkit.tagged(mix(hexcol("#86aa60"), hexcol("#6f9550"), t_) if t_ < 0.5 else mix(hexcol("#6f9550"), hexcol("#7da259"), (t_ - 0.5) * 2), 123)
gx = np.arange(X0, X1 + 0.01, STEP); gz = np.arange(Z0, Z1 + 0.01, STEP)
HG = np.array([[H(x, z) for x in gx] for z in gz])
for j in range(len(gz) - 1):
    for i in range(len(gx) - 1):
        ys = (HG[j, i], HG[j, i + 1], HG[j + 1, i + 1], HG[j + 1, i])
        if max(ys) < WY - 1.0: continue
        a, b, c, d = [np.array(p) for p in ((gx[i], ys[0], gz[j]), (gx[i + 1], ys[1], gz[j]), (gx[i + 1], ys[2], gz[j + 1]), (gx[i], ys[3], gz[j + 1]))]
        n = len(m.p); m.p += [a, b, c, d]; m.c += [ground_col(*q) for q in (a, b, c, d)]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]   # 꼭짓점마다 색
EDGE_Y = 0.3
for pts in ([(X0, z) for z in gz], [(x, Z0) for x in gx], [(x, Z1) for x in gx]):          # 모형 끝 흙벽
    for p, q in zip(pts[:-1], pts[1:]):
        ya, yb = H(*p), H(*q)
        if max(ya, yb) <= EDGE_Y: continue
        m.quad((p[0], ya, p[1]), (q[0], yb, q[1]), (q[0], EDGE_Y - 0.4, q[1]), (p[0], EDGE_Y - 0.4, p[1]), hexcol("#6a5a46"))
for _ in range(150):                                                                       # 바닷가 바위
    z = rnd.u(Z0 + 2, Z1 - 2); x = xs(z) + rnd.u(-7, 2)
    y = H(x, z); r = rnd.u(0.6, 2.0)
    ellipsoid(m, (x, y - r * 0.2, z), (r * rnd.u(0.8, 1.4), r * rnd.u(0.45, 0.8), r), rnd.u(0, 3), rnd.pick([ROCK, ROCK2, hexcol("#958a6e")]), n=8, k=5)

# ── 길 (흙길) ──────────────────────────────────────────────────────────
PATH, PATH2, FLAG_STONE = M("#c9b892", "stucco"), M("#b9a67c", "stucco"), M("#b4ae9f", "slab")
def GM(x, z):
    """땅 모형(세모 칸)의 진짜 높이: 길이 땅에 묻히거나 뜨지 않게 여기에 맞춰요"""
    u, v = np.clip((x - X0) / STEP, 0, len(gx) - 1.001), np.clip((z - Z0) / STEP, 0, len(gz) - 1.001); i, j = int(u), int(v); u, v = u - i, v - j; a, b, c, d = HG[j, i], HG[j, i + 1], HG[j + 1, i + 1], HG[j + 1, i]
    return float(a + (b - a) * u + (c - b) * v if u >= v else a + (d - a) * v + (c - d) * u)
RP = []                                                                                  # 부드럽게 이은 길 점들(나무·풀이 길을 피할 때 써요)
def road(pts, w=3.0, col=PATH, col2=PATH2, lift=0.09):
    """땅 높이를 따라가는 흙길: 가로로 네 줄, 옆은 땅속까지 내린 얇은 턱"""
    P = np.array(smooth_path(pts, n=max(8, int(sum(np.hypot(*(np.subtract(b, a))) for a, b in zip(pts[:-1], pts[1:])) / 0.9)))); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .05]]; RP.append(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; N = np.stack([-D[:, 1], D[:, 0]], 1); us = (-.5, -.17, .17, .5); b0 = len(m.p)
    for p, n in zip(P, N):
        for u in us: q = p + n * w * u; m.p.append(np.array([q[0], max(GM(*q), GM(*(q + D[0] * .4)), GM(*(q - D[0] * .4))) + lift - (.04 if abs(u) > .4 else 0), q[1]])); m.c.append(glbkit.tagged(mix(col, col2, soft_t(q[0], q[1], 0.4)), 111))
        for u in (-.5, .5): q = p + n * (w * u + .10 * np.sign(u)); m.p.append(np.array([q[0], GM(*q) - .25, q[1]])); m.c.append(shade(col, .25))
    for k in range(len(P) - 1):
        a, b = b0 + k * 6, b0 + k * 6 + 6
        for x0, x1 in ((0, 1), (1, 2), (2, 3), (4, 0), (3, 5)): m.i += [a + x0, a + x1, b + x1, a + x0, b + x1, b + x0]
    return P
road([(-218, 2), (-180, -1), (-150, 0), (-120, 1), (-100, 0), (-90, 0), (-70, 0), (-50, -2), (-44, -12), (-30, -30), (-13, -35)])   # 입구 → 안해루 → 광성돈대
road([(-50, -2), (-40, 8), (-34, 20), (-30, 26)])                                                         # → 신미순의총
road([(-40, 8), (-31, 16), (-24, 24), (-18, 29), (-8.0, 30)])                                             # → 손돌목돈대
road([(5, 43.0), (5, 51), (9, 56.5), (16, 58.6), (22, 58.5)])                                             # 손돌목 → 용두돈대
road([(-70, 0), (-76, -16), (-73, -38), (-59, -58), (-38, -74), (-16, -85), (4, -86), (14, -70), (17, -52), (17, -36), (19, -14), (21.5, 2), (21.5, 16), (26.0, 32), (21.5, 48), (16, 58.6)], w=2.2)      # 성벽 안쪽을 돌아 바닷가로 이어지는 산책길
road([(-70, 0), (-76, 16), (-73, 38), (-60, 57), (-40, 72), (-18, 83), (2, 88), (14, 78), (16, 58.6)], w=2.2)

for l_ in ([(-116, -112), (-117, -80), (-121, -42), (-122, -14), (-120.4, .6)], [(-120, 112), (-119, 80), (-122, 42), (-122, 14), (-120.4, 1.2)], [(9.4, -78.4), (10.6, -98), (11, -112)], [(8.2, 83.4), (7.6, 92), (8.5, 112)]): RP.append(np.array(smooth_path(l_, n=60)))      # 둘레 동네(make_town)가 덧붙이는 흙길: 나무·떨기가 길 위에 돋지 않게 비워요
# ── 안해루 (성문 + 누각) ─────────────────────────────────────────────────
GX, GZ = -95.0, 0.0; GY = H(GX, GZ)
GW, GD, GH = 14.0, 7.2, 5.4                     # 폭(z), 깊이(x), 높이
def anhaeru():
    """자기 좌표: u = 가로(바깥에서 볼 때 왼→오른), v = 바깥(+)·안(-). 바깥은 서쪽(-x)."""
    g = Mesh(); ring = [M("#c4bcab", "stone"), M("#b4ac9a", "stone"), M("#bcb4a2", "stone")]
    FK.arch_block(g, GW, GD, -1.2, GH, 3.2, 1.9, FK.S["wall"], ring, ringw=.5, vault=FK.S["core"])
    e = GD / 2; hw = GW / 2
    for k_ in (-1, 1): FK.slab(g, (-hw - .08, k_ * e), (hw + .08, k_ * e), (0, k_), -.02, .10, GH - .17, GH + .02, FK.S["trim"])        # 미석
    for k_ in (-1, 1): FK.slab(g, (k_ * hw, -e), (k_ * hw, e), (k_, 0), -.02, .10, GH - .17, GH + .02, FK.S["trim"], ends=False)
    nu = 5; wu = GW / nu
    for k in range(nu): FK.merlon(g, (hw - wu * (nu - 1 - k), e), (hw - wu * (nu - k), e), (0, 1), GH + .02, 1.05, .62, 3, k)            # 앞쪽 여장
    for k_ in (-1, 1): [FK.merlon(g, *( ((k_ * hw, a), (k_ * hw, b)) if k_ > 0 else ((k_ * hw, b), (k_ * hw, a)) ), (k_, 0), GH + .02, 1.05, .62, 1, k) for k, (a, b) in enumerate(((-e + .02, -.02), (.02, e - .66)))]
    for a, b in ((-hw + .66, 1.86),(3.3, hw - .66)): FK.slab(g, (a, -e), (b, -e), (0, -1), -.42, 0, GH + .02, GH + .52, FK.S["para"], FK.S["cap"])   # 안쪽 낮은 턱(계단 자리는 비워 둠)
    for sg in (-1, 1):                                                                                      # 활짝 연 문짝: 쇠못과 쇠띠
        q = Mesh(); hbox(q, -.06, .06, .05, 2.95, 0, 1.52, C["red2"]); [hbox(q, -.10, .10, y, y + .10, .02, 1.50, C["iron"]) for y in (.45, 1.2, 1.95, 2.65)]
        for y in (.75, 1.0, 1.5, 1.75, 2.25, 2.45):
            for z in (.25, .65, 1.05, 1.35): hbox(q, -.095, .095, y - .035, y + .035, z - .035, z + .035, C["iron"])
        hput(g, q, sg * 1.52, 0, -1.0, sg * .10)
    n = int(math.ceil(GH / .2)); rs = GH / n; run = .285; u_ = 2.0 + 1.3 + run * n                             # 안쪽 돌계단: 성문 몸체에 붙어 올라가요
    for k in range(n): hbox(g, u_ - run * (k + 1) - .02, u_ - run * k, -1.2, rs * (k + 1), -e - 1.5, -e - .01, FK.S["wall2"] if k % 2 else FK.S["wall"], FK.S["trim"])
    hbox(g, 1.9, u_ - run * n, -1.2, GH + .02, -e - 1.5, -e + .02, FK.S["wall"], FK.S["trim"])
    for a, b, ya, yb in ((u_, u_ - run * n, 0, GH), (u_ - run * n, 1.9, GH, GH)): g.beam(V(a, ya + .28, -e - 1.62), V(b, yb + .28, -e - 1.62), .24, .5, FK.S["trim2"])   # 옆막이 돌
    g.beam(V(1.86, GH + .28, -e - 1.7), V(1.86, GH + .28, -e), .24, .5, FK.S["trim2"])
    hput(m, g, GX, GY, GZ, math.pi / 2)
    p = Mesh(); xs, zs = (-4.5, -1.6, 1.6, 4.5), (-2.15, 0, 2.15)
    hall(p, xs, zs, .30, 2.85, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", rh=2.8, E=1.4, base=.28, pr=.18, baseout=.42, steps=(), lift=.66, step=.32)
    for a, b in (((-4.5, 2.15), (4.5, 2.15)), ((-4.5, -2.15), (-4.5, 2.15)), ((4.5, -2.15), (4.5, 2.15)), ((-4.5, -2.15), (-1.6, -2.15)), ((1.6, -2.15), (4.5, -2.15))):      # 붉은 난간
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n_ = int(L / .5); at = lambda k, y: (lambda q: V(q[0], .3 + y, q[1]))(a + (b - a) * k / n_)
        for y, t_ in ((.80, .09), (.42, .06), (.12, .09)): p.beam(at(0, y), at(n_, y), .07, t_, C["red"])
        for k in range(1, n_): p.beam(at(k, .04), at(k, .78), .05, .05, C["red2"])
        for k in range(n_): c_ = at(k + .5, .27); p.box((c_[0], c_[1] - .11, c_[2]), (.30, .22, .035) if a[1] == b[1] else (.035, .22, .30), C["teal"])
    hput(m, p, GX, GY + GH, GZ, math.pi / 2)
    bx = GX - 2.15 - .30; hq = Mesh(); hbox(hq, -.98, .98, 3.05, 3.78, 2.18, 2.26, M("#1f2225", "plain")); hput(m, hq, GX, GY + GH, GZ, math.pi / 2)
    sign("樓海按", GX - 2.27, GY + GH + 3.415, GZ, -math.pi / 2, 1.9, .68, bg="#1e2226", fg="#f3efe4", edge="#8d2f28", brush=1)      # 옛 현판: 오른쪽부터 읽어요(按海樓)
    TWODECK.append([GX, GZ, 12.0]); near_cam((GX, GZ), (1, 0), 3.4, -9.5, 9.5, 3.2, 3.2)
anhaeru()
# 성벽: 안해루 양옆에서 둘레를 감싸며 바닷가로
top = lambda x, z: H(x, z) + 3.4
def resample(pts, step=3.2, curve=True):
    P = np.array(smooth_path(pts, n=240) if curve else pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = max(2, int(round(d[-1] / step))); return np.array([[np.interp(t, d, P[:, i]) for i in (0, 1)] for t in np.linspace(0, d[-1], k + 1)])
for s in (-1, 1):
    pts = [(GX - 0.5, GZ + s * GW / 2), (-93, s * 22), (-86, s * 44), (-70, s * 66), (-48, s * 84), (-22, s * 98), (4, s * 106)]
    e_ = np.array(pts[-1], float); u_ = e_ - np.array(pts[-2]); u_ /= np.linalg.norm(u_); pts[-1] = tuple(e_ - u_ * 5.4)
    P_ = resample(pts); P_[0] = (GX - .9, GZ + s * (GW / 2 - .02)); FK.wall(m, P_, H, top, t=2.0, side=s)
    for j_, h_ in enumerate((3.2, 2.3, 1.5, .7)):                              # 바닷가 쪽 끝: 칼로 자른 듯 끝나지 않고, 허물어진 성벽처럼 층층이 낮아져요
        a_, b_ = e_ - u_ * (5.4 - 1.35 * j_), e_ - u_ * (5.4 - 1.35 * (j_ + 1)); FK.slab(m, a_, b_, np.array([-u_[1], u_[0]]) * s, -1.9 + .12 * j_, .1 - .14 * j_, min(H(*a_), H(*b_)) - .8, H(*a_) + h_, FK.S["wall2"], FK.S["core"])
    for _ in range(16):
        q_ = e_ + u_ * rnd.u(-4.0, .9) + np.array([-u_[1], u_[0]]) * rnd.pick((-1, 1)) * rnd.u(1.3, 2.6); m.box((q_[0], H(*q_) - .1, q_[1]), (rnd.u(.4, .8), rnd.u(.22, .42), rnd.u(.35, .6)), FK.STONES[rnd.i(6)], yaw=rnd.u(0, 3))

# ── 광성돈대 ──────────────────────────────────────────────────────────
DT_ = 2.8                                                                                 # 돈대 담 두께
def fort(c, R, gates, ports, stair):
    hc = H(*c); FK.dondae(m, c, R, H, hc, t=DT_, gates=gates, ports=ports, stair=stair); TWODECK.append([c[0], c[1], R + 1.0])
    for g in gates: near_cam((c[0] + (R - DT_ / 2) * np.cos(g), c[1] + (R - DT_ / 2) * np.sin(g)), (np.cos(g), np.sin(g)), 2.6, -6.5, 6.5, 3.0, 3.0)
    return hc
(c1, R1) = FORTS["gwangseong"]; HC1 = fort(c1, R1, [np.pi], [math.radians(a) for a in (-52, -18, 18, 52)], math.radians(95)); RI1 = R1 - DT_
for (a, b) in (((c1[0] - R1 - .6, c1[1]), (c1[0] + RI1 - .3, c1[1])), ((c1[0], c1[1] - RI1 + .3), (c1[0], c1[1] + RI1 - .3))):
    ribbon(m, [a, b], 2.0, HC1 + 0.06, FLAG_STONE, M("#a8a293", "slab"))                 # 십자 돌길
cannon_big(m, c1[0] + 4.6, HC1, c1[1] - 4.6, math.radians(18)); cannon_small(m, c1[0] + 4.8, HC1, c1[1] + 4.4, -math.radians(18), scale=1.05); cannon_big(m, c1[0] - 4.8, HC1, c1[1] + 4.6, 0.0, scale=.62)      # 홍이포 · 불랑기 · 소포
for (dx, dz, w, d, t_, s_) in ((4.6, -4.6, 4.2, 2.8, "홍이포", "무거운 쇠 대포 · 포구에 화약과 포탄을 넣어 쏴요"), (4.8, 4.4, 3.2, 2.2, "불랑기", "뒤쪽에 화약통을 갈아 끼워 빨리 쏘는 대포"), (-4.8, 4.6, 3.0, 2.2, "소포", "홍이포보다 작은 대포")):
    cx, cz = c1[0] + dx, c1[1] + dz
    chain_fence(m, [(cx - w / 2, cz - d / 2), (cx + w / 2, cz - d / 2), (cx + w / 2, cz + d / 2), (cx - w / 2, cz + d / 2)], lambda x, z: HC1)
    info_board(cx - w / 2 - .7, cz, -math.pi / 2, t_, s_, HC1, 1.1, .7)
info_board(c1[0] - R1 - 3.2, c1[1] - 3.4, -math.pi / 2, "광성돈대", "1679년(숙종 5년)에 쌓은 둥근 요새")
# ── 쌍충비각 (홍살 비각) ─────────────────────────────────────────────────
BX_, BZ_ = -44.0, -18.0; BY_ = H(BX_, BZ_); BA_ = -0.4
def bigak():
    g = Mesh(); xs, zs = (-2.2, 0, 2.2), (-1.35, 1.35)
    hall(g, xs, zs, .46, 2.35, ("sal",) * 2, ("sal",) * 2, ("sal",), ("sal",), "palace", rh=1.75, E=1.05, base=.45, pr=.15, baseout=.75, steps=((0, 2.2),), lift=.42, step=.30); st_ = Mesh()
    for k_ in (-1, 1):                                                                                      # 쌍충비 두 기
        hbox(st_, k_ * 1.05 - .52, k_ * 1.05 + .52, .46, .80, -.42, .42, M("#a7a197", "stone")); hbox(st_, k_ * 1.05 - .31, k_ * 1.05 + .31, .80, 2.18, -.13, .13, M("#6f6d69", "stone")); hbox(st_, k_ * 1.05 - .40, k_ * 1.05 + .40, 2.18, 2.42, -.20, .20, M("#96928a", "stone"))
    hput(m, g, BX_, BY_, BZ_, BA_); hput(m, st_, BX_, BY_, BZ_, BA_)
    q = lambda u, v: (BX_ + u * math.cos(BA_) - v * math.sin(BA_), BZ_ + u * math.sin(BA_) + v * math.cos(BA_)); x_, z_ = q(0, 1.42); hb = Mesh(); hbox(hb, -.74, .74, 2.44, 2.92, 1.62, 1.70, M("#1f2225", "plain")); hb.beam(V(-.6, 2.92, 1.62), V(-.6, 2.98, 1.3), .05, .05, C["iron"]); hb.beam(V(.6, 2.92, 1.62), V(.6, 2.98, 1.3), .05, .05, C["iron"]); hput(m, hb, BX_, BY_, BZ_, BA_)
    sign("閣碑忠雙", *(lambda p: (p[0], BY_ + 2.68, p[1]))(q(0, 1.712)), -BA_, 1.38, .42, bg="#1e2226", fg="#f3efe4", edge="#8d2f28", brush=1); x_, z_ = q(3.9, 2.2); info_board(x_, z_, -BA_, "쌍충비각", "어재연·어재순 형제를 기리는 비석 두 기", None, 1.3, .9)
bigak()

# ── 신미순의총 (봉분 일곱 기 · 곡장 · 비석) ──────────────────────────────
SX, SZ = -30.0, 33.0; SY = H(SX, SZ)
FK.slab(m, (SX - 7.6, SZ - 2.7), (SX + 7.6, SZ - 2.7), (0, -1), -.34, 0, SY - .6, SY + .17, FK.S["trim2"], FK.S["trim"])                 # 묘역 앞 장대석
for k in range(7):
    a = np.pi * (0.2 + 0.6 * k / 6); px, pz = SX - np.cos(a) * 6.0, SZ + 4.4 - np.sin(a) * 2.6
    FK.mound(m, px, SY, pz, 1.22, 1.0)
arc = [(SX + 8.5 * np.cos(a), SZ + 2.0 + 5.5 * np.sin(a)) for a in np.linspace(0.05 * np.pi, 0.95 * np.pi, 12)]
tile_wall(m, arc, lambda x, z: SY + .02, 1.05, .42, body=C["rubble"], step=1.8, capw=.34)              # 곡장 (기와 얹은 낮은 담)
FK.bi(m, SX, SY, SZ - 1.5, math.pi, h=1.75, w=.78); sign("辛未殉義塚", SX, SY + 1.36, SZ - 1.5 - .14, math.pi, .52, 1.5, bg="#74716c", fg="#e9e4d8", edge="#6b6863", vertical=1, brush=1); info_board(SX + 5.6, SZ - 3.6, math.pi, "신미순의총", "1871년 신미양요 때 숨진 병사들의 무덤 일곱 기")
hbx = lambda w_, y0_, y1_, d_, zc_, c_: FK.slab(m, (SX - w_ / 2, zc_), (SX + w_ / 2, zc_), (0, -1), -d_ / 2, d_ / 2, SY + y0_, SY + y1_, c_)
hbx(1.7, -.1, .14, 1.0, SZ + .1, M("#a19b8e", "stone")); hbx(1.5, .14, .42, .82, SZ + .1, M("#b3ad9f", "stone")); hbx(.5, -.1, .34, .42, SZ - .72, M("#a7a194", "stone"))          # 상석과 향로석
ribbon(m, [(SX, SZ - 4.6), (SX, SZ - 3.0)], 2.2, SY + .05, FLAG_STONE, M("#a8a293", "slab")); FK.slab(m, (SX - 1.1, SZ - 3.04), (SX + 1.1, SZ - 3.04), (0, -1), -.34, 0, SY - .4, SY + .09, FK.S["trim"])
for s in (-1, 1): FK.mangju(m, SX + s * 2.5, SY, SZ - 1.4)

# ── 손돌목돈대 · 수자기 ──────────────────────────────────────────────────
(c2, R2) = FORTS["sondolmok"]; HC2 = fort(c2, R2, [np.pi, np.pi / 2], [math.radians(a) for a in (-62, -22, 18)], math.radians(212)); RI2 = R2 - DT_
ribbon(m, [(c2[0] - R2 - .6, c2[1]), (c2[0], c2[1])], 2.0, HC2 + 0.06, FLAG_STONE, M("#a8a293", "slab"))
ribbon(m, [(c2[0], c2[1]), (c2[0], c2[1] + R2 + .6)], 2.0, HC2 + 0.06, FLAG_STONE, M("#a8a293", "slab"))
info_board(c2[0] - R2 - 3.0, c2[1] - 3.6, -math.pi / 2, "손돌목돈대", "둘레 108 m · 신미양요의 마지막 싸움터")
FPX, FPZ = c2[0] + 1.5, c2[1] - 1.5
m.box((FPX, HC2, FPZ), (1.2, 0.5, 1.2), GRANITE[1])
m.cyl((FPX, FPZ), 0.11, 0.08, HC2 + 0.5, HC2 + 11.0, hexcol("#6b4a32"), seg=8)
sphere(m, FPX, HC2 + 11.1, FPZ, 0.16, hexcol("#c9a24a"), seg=8, rings=4)
SUJA = build(sujagi, 4.0, 4.4)
PARTS.append(("sujagi", "sujagi", SUJA, (FPX, HC2 + 10.8, FPZ), 0.5, {"kind": "flag", "len": 4.0, "phase": 0.3}))
info_board(c2[0] - 3.4, c2[1] - 4.4, -math.pi / 2, "수자기", "장수를 뜻하는 帥(수) 자를 쓴 깃발", HC2, 1.2, .8)
# 담 위 오방색 깃발
BAN = {c: build(cloth_flag, 1.0, 1.6, [hexcol(c)] * 3, cols=4) for c in ("#c8312c", "#2f5f8f", "#e0b23a", "#f2efe6", "#2a2a2a")}
for k, (ang, col) in enumerate(zip(np.linspace(-1.2, 1.2, 5), BAN)):
    px, pz = c2[0] + (R2 - 1.0) * np.cos(ang), c2[1] + (R2 - 1.0) * np.sin(ang)
    m.cyl((px, pz), 0.05, 0.05, HC2 + 2.5, HC2 + 6.2, hexcol("#6b4a32"), seg=6)
    PARTS.append((f"ban{k}", f"ban{col}", BAN[col], (px, HC2 + 6.1, pz), rnd.u(-0.5, 0.5), {"kind": "flag", "len": 1.0, "phase": k * 1.1}))
for k, col in enumerate(("#c8312c", "#e0b23a")):                                         # 안해루 위 깃발
    px, pz = GX - 2.7, GZ + (-1 if k else 1) * 6.0
    m.cyl((px, pz), 0.05, 0.05, GY + GH, GY + GH + 4.5, hexcol("#6b4a32"), seg=6)
    PARTS.append((f"gban{k}", f"ban{col}", BAN[col], (px, GY + GH + 4.4, pz), 0.4, {"kind": "flag", "len": 1.0, "phase": k * 2.0}))

# ── 용두돈대 (바다로 뻗은 바위 능선 + 끝의 둥근 돈대) ─────────────────────────
SP = [(20.0, 58.5), (30.0, 60.0), (40.0, 59.0), (50.0, 61.5), (58.0, 62.5)]
SPS = smooth_path(SP, n=40); Y_END = 3.2
def spine_y(t): return H(*SP[0]) * (1 - t) + Y_END * t
TOPW = 3.2
rings = []
for k, p in enumerate(SPS):
    t = k / (len(SPS) - 1); q = SPS[min(k + 1, len(SPS) - 1)]; o = SPS[max(k - 1, 0)]
    d = np.subtract(q, o); d = d / np.linalg.norm(d); nrm = np.array([-d[1], d[0]]); y = spine_y(t)
    prof = [(-TOPW / 2 - 6.5, WY - 1.5), (-TOPW / 2 - 3.5, WY + 0.4), (-TOPW / 2 - 1.2, y - 0.9), (-TOPW / 2, y), (TOPW / 2, y),
            (TOPW / 2 + 1.2, y - 0.9), (TOPW / 2 + 3.5, WY + 0.4), (TOPW / 2 + 6.5, WY - 1.5)]
    rings.append(np.array([(p[0] + nrm[0] * v, h, p[1] + nrm[1] * v) for v, h in prof]))
RC = [ROCK2, ROCK, ROCK2, PATH, ROCK2, ROCK, ROCK2]
from figures import loft
loft(m, rings, lambda s, j: RC[j], closed=False)
for side in (-1, 1):                                                                      # 능선 위 성벽길 담
    Pw_ = np.array([(r_[3 if side < 0 else 4][0], r_[3 if side < 0 else 4][2]) for r_ in rings]); Yw_ = np.array([r_[3][1] for r_ in rings]); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Pw_, axis=0).T))]; n_ = int(round(d_[-1] / 3.0)); ts = np.linspace(0, d_[-1], n_ + 1)
    Q_ = np.array([[np.interp(t, d_, Pw_[:, i]) for i in (0, 1)] for t in ts]); Yq = np.interp(ts, d_, Yw_); fy_ = lambda x, z, Q_=Q_, Yq=Yq: float(Yq[np.argmin(np.hypot(Q_[:, 0] - x, Q_[:, 1] - z))])
    FK.wall(m, Q_, lambda x, z: fy_(x, z) - 1.0, fy_, t=.72, para=.92, pt=.58, batter=.04, side=side, unit=3.0, ibase=lambda x, z: fy_(x, z) + .3)
YC = (62.5 + 0, 0)
c3 = (62.5, 63.0); R3 = 6.5
lathe(m, c3[0], c3[1], [(R3 + 4.0, WY - 1.5), (R3 + 2.6, WY + 0.6), (R3 + 1.0, Y_END - 0.9), (R3 + 0.6, Y_END)], ROCK, seg=18, cols=[ROCK2, ROCK, ROCK2])
m.cyl(c3, R3 + 0.6, R3 + 0.6, Y_END - 0.01, Y_END, PATH, seg=18)
for _ in range(16):
    a = rnd.u(0, 2 * np.pi); rr = R3 + rnd.u(2.5, 4.2)
    ellipsoid(m, (c3[0] + np.cos(a) * rr, WY + rnd.u(-0.2, 0.6), c3[1] + np.sin(a) * rr), (rnd.u(0.8, 1.8), rnd.u(0.5, 1.0), rnd.u(0.8, 1.5)), a, rnd.pick([ROCK, ROCK2]), n=8, k=5)
aa_ = np.linspace(math.pi + 1.75 / R3, 3 * math.pi - 1.75 / R3, 15); FK.wall(m, [(c3[0] + (R3 + .35) * math.cos(a), c3[1] + (R3 + .35) * math.sin(a)) for a in aa_], lambda x, z: Y_END - 1.6, lambda x, z: Y_END, t=1.1, para=1.0, pt=.62, batter=.05, side=-1, unit=2.8, ibase=lambda x, z: Y_END + .3)
for k in range(12):
    a0, a1 = 2 * np.pi * k / 12, 2 * np.pi * (k + 1) / 12
    P = lambda a, r_: (c3[0] + r_ * np.cos(a), Y_END + 0.04, c3[1] + r_ * np.sin(a))
    m.tri((c3[0], Y_END + 0.04, c3[1]), P(a0, R3 - 0.9), P(a1, R3 - 0.9), FLAG_STONE if k % 2 else M("#a8a293", "slab"))
stele(m, c3[0] + 1.5, Y_END + 0.04, c3[1], np.pi / 2, h=3.2, w=1.1, cap=False, col=M("#9a968e", "stone")); sign("강화전적지정화기념비", c3[0] + 1.5 - .15, Y_END + 2.02, c3[1], -np.pi / 2, .72, 2.9, bg="#9a968e", fg="#2c2a27", edge="#8c8880", vertical=1, brush=1)
info_board(c3[0] - 1.0, c3[1] + 3.6, math.pi, "용두돈대", "용머리처럼 바다로 뻗은 바위 위의 돈대", Y_END + .04, 1.3, .85)

# ── 소나무 숲 ─────────────────────────────────────────────────────────
ROADS = [[(-218, 2), (-180, -1), (-150, 0), (-70, 0), (-50, -2), (-44, -12), (-30, -30), (-13, -35)], [(-50, -2), (-40, 8), (-34, 20), (-30, 26)],
         [(-40, 8), (-31, 16), (-24, 24), (-18, 29), (-8.5, 30)], [(5, 46), (9, 56.5), (22, 58.5)], [(17, -50), (19, -14), (21.5, 2), (21.5, 16)]]
_RP = np.concatenate(RP); WALLP = [np.array([(GX - 0.5, GZ + s * GW / 2), (-93, s * 22), (-86, s * 44), (-70, s * 66), (-48, s * 84), (-22, s * 98), (4, s * 106)], float) for s in (-1, 1)]
def near_road(x, z, d=3.5):
    return bool(np.hypot(_RP[:, 0] - x, _RP[:, 1] - z).min() < d)
def near_wall(x, z, d=3.6):
    for pts in WALLP:
        for a, b in zip(pts[:-1], pts[1:]):
            ab = b - a; t = np.clip(np.dot([x, z] - a, ab) / np.dot(ab, ab), 0, 1)
            if np.hypot(*(a + ab * t - [x, z])) < d: return True
    return False
def blocked(x, z):
    if xs(z) - x < 9: return True
    if abs(x - GX) < 9 and abs(z - GZ) < 12: return True
    for (cx, cz), R in FORTS.values():
        if np.hypot(x - cx, z - cz) < R + 3: return True
    if abs(x - SX) < 11 and abs(z - SZ - 1) < 8: return True
    if np.hypot(x - BX_, z - BZ_) < 5: return True
    return near_road(x, z) or near_wall(x, z)
trees = []
while len(trees) < 200:
    x, z = rnd.u(X0 + 2, X1 - 2), rnd.u(Z0 + 2, Z1 - 2)
    if blocked(x, z) or any(np.hypot(x - a, z - b) < 4.2 for a, b in trees): continue
    trees.append((x, z)); tree(m, x, z, rnd, kind="pine" if rnd.chance(0.82) else "round", y=H(x, z) - 0.1, scale=rnd.u(0.85, 1.2))
for k in range(8):                                                                         # 용두 능선 옆 바위 위 소나무
    t = rnd.u(0.15, 0.8); i = int(t * (len(SPS) - 1)); p = rings[i][1]
    tree(m, p[0], p[2], rnd, kind="pine", y=p[1] + 0.3, scale=0.7)
for _ in range(50):
    x, z = rnd.u(X0 + 2, X1 - 2), rnd.u(Z0 + 2, Z1 - 2)
    if blocked(x, z): continue
    if foliage_on():
        q = (rnd.u(0.6, 1.2), rnd.u(0.35, 0.6), rnd.u(0.6, 1.1), rnd.u(0, 3), rnd.pick(["a", "b", "c"])); bush_mark(m, x, H(x, z) - 0.08, z, q[0] * 0.95, "azalea" if q[4] == "a" else "shrub", 0.8); continue
    ellipsoid(m, (x, H(x, z), z), (rnd.u(0.6, 1.2), rnd.u(0.35, 0.6), rnd.u(0.6, 1.1)), rnd.u(0, 3), hexcol(rnd.pick(["#5e8a45", "#6e9a4e", "#557d3f"])), n=8, k=4)   # 덤불

# 풀 포기 · 들꽃: 무리 지어 자라게(잡음 값이 높은 곳에 많이)
GT = [hexcol(c) for c in ("#6f9a48", "#86ad5c", "#5f8a3f", "#93b86a")]
FL = [hexcol(c) for c in ("#f4f1e6", "#f0d23a", "#c99ad8", "#f4f1e6")]
n_t = 0
while n_t < 3200:
    x, z = rnd.u(X0 + 1, X1 - 1), rnd.u(Z0 + 1, Z1 - 1)
    if xs(z) - x < 10 or near_road(x, z, 2.2) or blocked(x, z) and not near_road(x, z, 3.5): continue
    if np.sin(x * 0.13 + 1) + np.cos(z * 0.11) + 0.7 * np.sin((x - z) * 0.3) < rnd.u(-1.2, 2.2): continue
    n_t += 1; y = H(x, z) - 0.02
    if rnd.chance(0.12): wildflower(m, x, y, z, rnd, FL[rnd.i(4)], n=2 + rnd.i(3))
    else:
        for _ in range(1 + rnd.i(3)): tuft(m, x + rnd.u(-0.3, 0.3), y, z + rnd.u(-0.3, 0.3), rnd, GT[rnd.i(4)])

# ── 입구: 매표소 · '광성보' 표지석 ───────────────────────────────────────
def ticket_booth(x, z):
    """매표소: 흰 회벽에 나무 기둥, 앞에 작은 창, 기와 맞배지붕."""
    y = H(x, z); g = Mesh(); hall(g, (-2.1, 0, 2.1), (-1.5, 1.5), .30, 2.35, ("win4", "win4"), ("wall", "wall"), ("wall",), ("door2",), "house", roof="matbae", rh=1.35, E=.9, base=.28, pr=.13, round_=False, dan=False, ends=None, baseout=.55, steps=(), lift=.22, step=.32); hput(m, g, x, y, z, math.pi / 2)
    hb = Mesh(); hbox(hb, -.62, .62, 2.42, 2.80, 1.58, 1.64, M("#3a2a22", "plain")); hput(m, hb, x, y, z, math.pi / 2); sign("매 표 소", x - 1.66, y + 2.61, z, -math.pi / 2, 1.18, .34, bg="#f1ead6", fg="#3a2a22", edge="#6b4a32")
ticket_booth(-128.0, 8.5)
def name_stone(x, z):
    y = H(x, z)
    ellipsoid(m, (x + 0.2, y + 0.9, z), (0.7, 1.25, 2.1), 0.0, hexcol("#a39d92"), n=10, k=6, under=hexcol("#8a8478"))
    sign("광성보", x - .62, y + 1.02, z, -math.pi / 2, 2.5, .86, bg="#a39d92", fg="#2a2624", brush=1, noedge=1)
    for k in range(5): ellipsoid(m, (x + rnd.u(-1, 1.2), y, z + rnd.u(-2.6, 2.6)), (0.5, 0.3, 0.5), rnd.u(0, 3), hexcol("#7f9a5a"), n=7, k=4)
name_stone(-127.0, -7.0)

# ── 사람들 ────────────────────────────────────────────────────────────
for pts in ROADS:
    for k in range(4 if len(pts) > 3 else 2):
        i = rnd.i(len(pts) - 1); t = rnd.u(0.1, 0.9); a, b = np.array(pts[i], float), np.array(pts[i + 1], float); p = a + (b - a) * t
        d = b - a; yaw = -np.arctan2(d[1], d[0]) + (np.pi if rnd.chance(0.5) else 0); nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        p = p + nrm * rnd.u(-0.8, 0.8)
        if abs(p[0] - GX) < 6 or p[0] < -154.5: continue                          # -156 밖은 새로 만든 동네 바닥(높이가 달라요): 허리까지 묻히지 않게
        crowd_person(m, p[0], p[1], yaw, rnd, y=GM(*p) + 0.08)
for k in range(4): crowd_person(m, c1[0] + rnd.u(-6, 6), c1[1] + rnd.u(-6, 6) * 0 + rnd.pick([-6.5, 6.5]), rnd.u(0, 6), rnd, y=HC1)
for k in range(3): crowd_person(m, c2[0] - rnd.u(3, 7), c2[1] + rnd.u(-5, 5), rnd.u(0, 6), rnd, y=HC2)
crowd_person(m, c3[0] - 2.5, c3[1] + 2.0, 0.0, rnd, y=Y_END + 0.04, pose=1)
crowd_person(m, 44.0, 59.4, 0.0, rnd, y=spine_y(0.6) + 0.0)

out = sys.argv[1] if len(sys.argv) > 1 else "gwangseongbo.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
print("tris", len(m.i) // 3); m.save(out, "gwangseongbo-walk")
from retile_glb import retile; retile(out)   # 120 m 칸으로 나눠 화면 밖 칸은 안 그리게 (tools/retile_glb.py)

# ── 움직이는 것: 해협을 오가는 배, 갈매기 ──────────────────────────────────
B1 = build(lambda mm: fishing_boat(mm, 0.0, stripe=hexcol("#2c5fa8"), rnd=rnd))
B2 = build(lambda mm: fishing_boat(mm, 0.0, stripe=hexcol("#b8322a"), rnd=rnd, flags=False))
PARTS.append(("ship0", "ship0", B1, (95.0, WY, -150.0), -np.pi / 2, {"kind": "cruise", "len": 300.0, "speed": 3.0, "phase": 0.3}))
PARTS.append(("ship1", "ship1", B2, (150.0, WY, 160.0), np.pi / 2, {"kind": "cruise", "len": 320.0, "speed": 2.4, "phase": 1.1}))
GB = scaled(build(gull_body), 1.4); GW = {s: scaled(build(gull_wing, s), 1.4) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(55, 40, 16, 12), (70, -20, 20, 14), (45, 80, 12, 10), (90, 10, 18, 16)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, WY, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": 0.25 + 0.05 * (k % 2), "phase": k * 0.41}))
    for s in (-1, 1):
        PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, WY, z), 0.0, {"kind": "flap", "boat": f"gull{k}", "pivot": [0.03, 0.06, 0.1 * s], "phase": k + (np.pi if s < 0 else 0)}))

SPOTS = {
    "start": sp(-140.0, H(-140, 0) + 0.12, 0.0),
    "gate": sp(-103.0, H(-103, 0) + 0.12, 0.0),
    "cannon": sp(c1[0] - 1.0, HC1 + 0.06, c1[1] + 0.0),
    "graves": sp(SX, H(SX, SZ - 4.2) + 0.12, SZ - 4.2),
    "flag": sp(c2[0] - 4.0, HC2 + 0.06, c2[1] + 0.0),
    "yongdu": sp(c3[0] - 2.0, Y_END + 0.04, c3[1] - 2.0),
    "stone": sp(-122.0, H(-122, -3) + 0.12, -3.0),
    "ssangchung": sp(-47.0, H(-47, -11.5) + 0.12, -11.5),
    "sondol": sp(22.5, H(22.5, 3) + 0.12, 3.0),
    "battle": sp(7.5, H(7.5, 49) + 0.12, 49.0),
}
SEA = [X1 - 6, -700.0, 900.0, 700.0]
coast_n = [[round(float(xs(z) + 6), 2), float(z)] for z in np.arange(Z0, -700.0 - 1, -40.0)]
coast_s = [[round(float(xs(z) + 6), 2), float(z)] for z in np.arange(700.0, Z1 - 1, -40.0)]
hole = [[X0, Z0], [X1, Z0]] + coast_n[1:] + [[900.0, -700.0], [900.0, 700.0]] + coast_s[:-1] + [[X1, Z1], [X0, Z1]]
extras = {"signs": SIGNS, "twoDeck": [[round(float(a), 2) for a in t] for t in TWODECK], "camNear": NEARC, "water": WY, "minWalkY": 0.3, "spots": SPOTS, "backdrop": "hills",
          "ground": {"y": EDGE_Y - 0.05, "color": "#6f9450", "hole": hole},
          "sea": {"rect": [10.0, -700.0, 900.0, 700.0], "y": WY, "color": "#5d8597"}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "gwangseongbo-movers.glb"), "gwangseongbo movers", extras)
print("spots", SPOTS)
