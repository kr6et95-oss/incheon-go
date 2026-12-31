"""걸어 보기 장소(소래포구·광성보·차이나타운)를 코드로 만들 때 함께 쓰는 모양 도구. (AI 생성 아님, 2026-12-06)

좌표는 미터, x = 동쪽, y = 위, z = 남쪽. 모든 함수는 첫 인자로 그릴 Mesh(m)를 받아요.
모양은 인터넷 사진(소래철교·소래포구 어선·소래습지 풍차·광성보 돈대·차이나타운 패루 등)을 보고 맞췄어요.
"""
import math
import numpy as np
from glbkit import Mesh, hexcol, mix, leaf_clump, foliage_on, tree_mark, bush_mark, _Ghost, tagged
from figures import (sphere, lathe, loft, flat, tube, ellipsoid, superellipse, frame, standing_person, seated_person,
                     life_ring, SKIN, HAIR, HAIR_STYLES, EYE)

WHITE = np.array([1.0, 1.0, 1.0]); BLACK = np.zeros(3)
def shade(c, k): return mix(c, BLACK, k)
def tint(c, k): return mix(c, WHITE, k)


class Rand:
    """장소마다 같은 결과가 나오게 씨앗을 정한 난수."""
    def __init__(self, seed): self.r = np.random.default_rng(seed)
    def u(self, a=0.0, b=1.0): return float(self.r.uniform(a, b))
    def i(self, n): return int(self.r.integers(0, n))
    def pick(self, xs): return xs[self.i(len(xs))]
    def chance(self, p): return self.r.random() < p


# ── 땅 ──────────────────────────────────────────────────────────
def _tile_hash(x, z):
    """칸마다 0~1 사이 값을 하나씩: 바둑판 대신 돌마다 조금씩 다른 얼룩 색을 내요."""
    v = np.sin(x * 12.9898 + z * 78.233) * 43758.5453
    return float(v - np.floor(v)) ** 1.4


def soft_t(x, z, scale=1.0):
    """0~1 얼룩 값: 몇 m~수십 m 크기로 부드럽게 바뀌어요. 자리(x, z)로만 정해져서 이웃 칸과 끊김 없이 이어져요(바둑판 없음)."""
    x, z = x / scale, z / scale
    n = (0.5 + 0.22 * np.sin(x * 0.13 + z * 0.09) + 0.14 * np.sin(x * 0.29 - z * 0.23 + 1.3)
         + 0.09 * np.sin(x * 0.61 + z * 0.53 + 2.1) + 0.06 * np.sin(x * 1.37 - z * 1.19 + 0.4))
    return float(np.clip(n, 0, 1))


def vquad(m, a, b, c, d, colfn):
    """꼭짓점마다 colfn(x, z) 색을 칠한 네모. 칸 경계에서 색이 끊기지 않고 부드럽게 이어져요."""
    P = [np.asarray(q, float) for q in (a, b, c, d)]; n = len(m.p)
    m.p += P; m.c += [colfn(q[0], q[2]) for q in P]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]


def soft_quad(m, a, b, c, d, col, col2, scale=1.0):
    """두 색 사이를 부드러운 얼룩으로 칠한 네모 (바닥·길·돌판용)."""
    from glbkit import tags_of
    t = int(tags_of(np.asarray(col[:3], float))); g = (lambda v: v) if t == 255 else (lambda v: tagged(v, t))      # 재질 번호가 있는 색은 섞은 뒤에도 번호를 지켜요
    vquad(m, a, b, c, d, lambda x, z: g(mix(col, col2, soft_t(x, z, scale))))


def ground_rect(m, x0, x1, z0, z1, y, col, col2=None, step=None, yfun=None):
    """네모난 땅. step 을 주면 칸으로 나눠 두 색 사이를 부드러운 얼룩으로 칠해요(칸마다 끊기는 바둑판 없이). yfun(x, z) 로 높이를 바꿀 수 있어요."""
    if step is None:
        P = lambda x, z: np.array([x, y if yfun is None else yfun(x, z), z])
        m.quad(P(x0, z0), P(x1, z0), P(x1, z1), P(x0, z1), col); return
    xs = np.arange(x0, x1 + 1e-6, step); zs = np.arange(z0, z1 + 1e-6, step)
    if xs[-1] < x1 - 1e-6: xs = np.append(xs, x1)
    if zs[-1] < z1 - 1e-6: zs = np.append(zs, z1)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            P = lambda x, z: np.array([x, y if yfun is None else yfun(x, z), z])
            if col2 is None: m.quad(P(xs[i], zs[j]), P(xs[i + 1], zs[j]), P(xs[i + 1], zs[j + 1]), P(xs[i], zs[j + 1]), col)
            else: soft_quad(m, P(xs[i], zs[j]), P(xs[i + 1], zs[j]), P(xs[i + 1], zs[j + 1]), P(xs[i], zs[j + 1]), col, col2)


def skirt(m, pts, y_top, y_bot, col, col2=None):
    """땅 가장자리를 따라 아래로 내려가는 벽 (모형 끝이 떠 보이지 않게). pts = [(x, z), ...]"""
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        A, B = np.array([a[0], y_top, a[1]]), np.array([b[0], y_top, b[1]])
        m.quad(A, B, B + [0, y_bot - y_top, 0], A + [0, y_bot - y_top, 0], col2 if (col2 is not None and k % 2) else col)


def stone_wall(m, a, b, y0, h, col, col2, block=1.2, thick=0.8, cap=None, rnd=None):
    """돌을 쌓은 벽: a→b 를 따라 돌덩이 줄을 엇갈려 쌓아요. cap 을 주면 위에 덮개돌."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d); u = d / L; yaw = -np.arctan2(u[1], u[0])
    rows = max(1, int(round(h / 0.45))); rh = h / rows
    for r in range(rows):
        off = (block / 2) * (r % 2); s = -off
        while s < L - 1e-3:
            e = min(L, s + block * (0.8 + 0.4 * (rnd.u() if rnd else 0.5))); s0 = max(0.0, s)
            c = a + u * (s0 + e) / 2
            col_ = col2 if ((r + int(s0 / block)) % 2) else col
            if rnd and rnd.chance(0.25): col_ = mix(col_, BLACK, 0.08)
            m.box((c[0], y0 + r * rh, c[1]), (e - s0 - 0.04, rh - 0.03, thick), col_, yaw=yaw)
            s = e
    if cap is not None:
        c = (a + b) / 2; m.box((c[0], y0 + h, c[1]), (L + 0.1, 0.18, thick + 0.12), cap, yaw=yaw)


RAILS = []                                                                    # 세운 난간의 자리(걸을 곳 지도에서 막을 줄): [x0, z0, x1, z1, 아래, 위]


def railing(m, pts, y, h, col, post=1.5, w=0.05, bars=2):
    """난간: 기둥 + 가로대. pts = [(x, z), ...]"""
    RAILS.extend([round(float(v), 2) for v in (*p, *q, y - .3, y + h + .2)] for p, q in zip(pts[:-1], pts[1:]))
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.hypot(*(b - a)); n = max(1, int(np.ceil(L / post)))
        for k in range(n + 1):
            p = a + (b - a) * k / n; m.beam((p[0], y, p[1]), (p[0], y + h, p[1]), w, w, col)
        for j in range(bars):
            yy = y + h * (1 - j * 0.45)
            m.beam((a[0], yy, a[1]), (b[0], yy, b[1]), w * 0.9, w * 0.9, col)


# ── 나무·풀·가로등 ───────────────────────────────────────────────
LEAF = [hexcol(c) for c in ("#3f8a42", "#5ea64c", "#7cbf5a")]
PINE = [hexcol(c) for c in ("#2f6a3a", "#3c7a45", "#285c33")]
TRUNK = hexcol("#6b4f37")


def blob(m, x, y, z, r, col, seg=6):
    ys = [-1, -0.55, 0.15, 0.75, 1]; rs = [0, 0.82, 1, 0.66, 0]
    for k in range(4):
        m.cyl((x, z), r * rs[k] + 1e-3, r * rs[k + 1] + 1e-3, y + r * ys[k], y + r * ys[k + 1], col, seg=seg, cap=False)


def _seed(x, z, j): return int(abs(np.sin(x * 12.9898 + z * 78.233 + j * 37.719)) * 1e9)


def tree(m, x, z, rnd, kind="round", y=0.0, scale=1.0, leaves=None, puffs=7):
    """나무: round(둥근 잎) · pine(소나무: 굽은 줄기와 층층 잎) · reed 는 따로."""
    if foliage_on() and m.__class__.__name__ != "_Ghost":
        g = _Ghost(); tree(g, x, z, rnd, kind, y, scale, leaves, puffs); col = np.mean(leaves, 0) if leaves is not None else None
        sort = "oldpine" if kind == "pine" else "zelkova" if col is None else "blossom" if col[0] > 0.8 and col[2] > 0.6 else "ginkgo" if col[0] > 0.7 and col[1] > 0.5 and col[2] < 0.45 else "maple" if col[0] > col[1] * 1.15 else ("zelkova", "plane", "cherry")[int(abs(x * 7 + z * 3)) % 3]
        if sort == "zelkova" and col is None: sort = ("zelkova", "plane", "cherry", "zelkova")[int(abs(x * 7 + z * 3)) % 4]
        tree_mark(m, x, y, z, float(np.clip((g.top - y) * (1.0 if kind == "pine" else 1.1 if scale >= 0.9 else 0.8), 2.2, 15.0)), sort); return
    k = scale
    if kind == "pine":                                               # 강화 해안 소나무: 붉은 줄기가 비스듬히 굽고 위에 납작한 잎 덩이
        h = rnd.u(7, 10) * k; lean = rnd.u(-0.8, 0.8); lz = rnd.u(-0.8, 0.8)
        pts = [np.array([x, y, z]), np.array([x + lean * 0.4, y + h * 0.4, z + lz * 0.4]), np.array([x + lean, y + h * 0.75, z + lz])]
        bark = hexcol("#8a5a3c")
        tube(m, pts, [0.26 * k, 0.2 * k, 0.12 * k], bark, n=6, cols=[shade(bark, 0.25), bark, tint(bark, 0.1)])
        # 층층 잎 덩이: 줄기 위쪽에서 가지가 뻗어 나가 끝마다 납작한 솔잎 구름이 얹혀요(아래는 그늘색).
        a0 = rnd.u(0, 2 * np.pi); npad = 5 + rnd.i(2)
        for j in range(npad):
            t = 0.55 + 0.42 * j / (npad - 1); a = a0 + j * 2.4 + rnd.u(-0.3, 0.3)
            stem = np.array([x + lean * t, y + h * t, z + lz * t])
            rr = rnd.u(1.1, 1.9) * k * (1.15 - 0.35 * j / (npad - 1)); d = rr * (0.75 if j < npad - 1 else 0.1)
            pad = stem + np.array([np.cos(a) * d, rnd.u(0.1, 0.5) * k, np.sin(a) * d])
            if j < npad - 1: tube(m, [stem, pad], [0.1 * k, 0.05 * k], bark, n=4)
            c = PINE[j % 3]
            leaf_clump(m, tuple(pad), (rr, rr * 0.34, rr * 0.85), a, tint(c, 0.05), under=shade(c, 0.34), seed=_seed(x, z, j), n=11, k=6, lump=0.8)
        return
    # 가로수(느티·벚나무 꼴): 살짝 굽은 줄기에서 가지 3개가 벌어지고, 잎 덩이 여러 개가 둥근 지붕처럼 모여요.
    # 덩이마다 아래쪽은 그늘색, 위는 햇빛 받은 밝은 색.
    LV = leaves if leaves is not None else LEAF
    h = rnd.u(5.5, 8) * k; r = rnd.u(2.0, 2.7) * k; base = LV[rnd.i(len(LV))]
    top = np.array([x + rnd.u(-0.3, 0.3) * k, y + h * 0.5, z + rnd.u(-0.3, 0.3) * k])
    tube(m, [np.array([x, y - 0.1, z]), np.array([x, y + h * 0.25, z]), top], [0.34 * k, 0.24 * k, 0.2 * k], TRUNK, n=9,
         cols=[shade(TRUNK, 0.15), TRUNK, tint(TRUNK, 0.06)])
    a0 = rnd.u(0, 2 * np.pi)
    for j in range(3):
        a = a0 + j * 2.1 + rnd.u(-0.3, 0.3)
        tip = top + np.array([np.cos(a) * r * 0.55, h * 0.18, np.sin(a) * r * 0.55])
        mid = top * 0.55 + tip * 0.45 + np.array([0, h * 0.03, 0])                                   # 가지가 살짝 휘어 올라가요
        tube(m, [top, mid, tip], [0.17 * k, 0.12 * k, 0.07 * k], TRUNK, n=7)
    cy = y + h * 0.74
    for j in range(puffs):
        if j == 0: cx, cz, yy, rr = x, z, cy + r * 0.3, r * 0.85
        else:
            a = a0 + j * 0.9 + rnd.u(-0.25, 0.25); d = r * rnd.u(0.5, 0.7)
            cx, cz, yy, rr = top[0] + np.cos(a) * d, top[2] + np.sin(a) * d, cy + rnd.u(-0.35, 0.25) * r, r * rnd.u(0.58, 0.74)
        c = mix(base, LV[(j + 1) % len(LV)], rnd.u(0, 0.5))
        leaf_clump(m, (cx, yy, cz), (rr, rr * 0.82, rr), rnd.u(0, np.pi), tint(c, 0.08), under=shade(c, 0.34), seed=_seed(x, z, j),
                   **({"n": 18, "k": 9} if j == 0 else {}))                                    # 가운데 큰 덩이는 더 둥글게(가까이서 잘 보여요)


def reeds(m, x, z, rnd, n=8, y=0.0, col=None, h=1.2):
    """갈대 무더기: 가는 줄기(엇갈린 두 장)와 끝의 이삭(엇갈린 두 장). 가볍게 납작한 판으로 만들어요."""
    if foliage_on() and m.__class__.__name__ != "_Ghost":                                  # 새 동네의 갈대밭과 같은 갈대 포기로(납작한 판이 섞여 보이지 않게)
        for j in range(max(1, int(round(n / 5)))): a = rnd.u(0, 2 * np.pi); r = rnd.u(0, .55) * (j > 0); q = rnd.u(.85, 1.15); bush_mark(m, x + np.cos(a) * r, y - .05, z + np.sin(a) * r, q, "reed", h * rnd.u(.95, 1.25) / q)
        return
    col = col if col is not None else hexcol("#c9b46a"); stem = hexcol("#9c9a5a")
    for _ in range(n):
        a = rnd.u(0, 2 * np.pi); r = rnd.u(0, 0.6); bx, bz = x + np.cos(a) * r, z + np.sin(a) * r
        hh = h * rnd.u(0.7, 1.2); tx, tz = bx + rnd.u(-0.25, 0.25), bz + rnd.u(-0.25, 0.25); w = 0.035
        m.tri((bx - w, y, bz), (bx + w, y, bz), (tx, y + hh, tz), stem); m.tri((bx, y, bz - w), (bx, y, bz + w), (tx, y + hh, tz), stem)
        hx, hz = tx + rnd.u(-0.1, 0.1), tz + rnd.u(-0.1, 0.1); e = 0.07
        m.quad((tx - e, y + hh, tz), (tx + e, y + hh, tz), (hx + e * 0.4, y + hh + 0.32, hz), (hx - e * 0.4, y + hh + 0.32, hz), col)
        m.quad((tx, y + hh, tz - e), (tx, y + hh, tz + e), (hx, y + hh + 0.32, hz + e * 0.4), (hx, y + hh + 0.32, hz - e * 0.4), col)


def lamp(m, x, z, y=0.0, col=None, light=None):
    col = col if col is not None else hexcol("#3b4148"); light = light if light is not None else hexcol("#fff2b0")
    m.cyl((x, z), 0.09, 0.07, y, y + 3.6, col, seg=6); m.box((x, y + 3.6, z), (0.45, 0.35, 0.45), light)
    m.box((x, y + 3.95, z), (0.6, 0.08, 0.6), col)


_BENCHW = tagged(hexcol("#a07a55"), 117)                                                    # 가로 나뭇결(벽돌로 잘못 읽지 않게 재질을 적어요)
def bench(m, x, z, yaw, y=0.0):
    R = frame(x, z, yaw)
    m.box((x, y + 0.42, z), (1.8, 0.07, 0.48), _BENCHW, yaw=yaw)
    bx, bz = R(0, -0.22); m.box((bx, y + 0.5, bz), (1.8, 0.4, 0.06), _BENCHW, yaw=yaw)
    for u in (-0.75, 0.75):
        lx, lz = R(u, 0); m.box((lx, y, lz), (0.08, 0.42, 0.45), hexcol("#3b4148"), yaw=yaw)


def crowd_person(m, x, z, yaw, rnd, y=0.0, **kw):
    """구경꾼 한 명 (옷·머리·자세를 골고루)."""
    shirts = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703", "#e9edf2", "#4a4e69"]
    pants = ["#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#c9b79c"]
    kid = rnd.chance(0.22); sc = rnd.u(0.68, 0.76) if kid else rnd.u(0.95, 1.05)
    style = rnd.pick(HAIR_STYLES)
    args = dict(skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(4)], scale=sc, pose=rnd.pick([0, 0, 1, 2, 2]), style=style,
                sleeve="long" if rnd.chance(0.45) else "short",
                skirt=bool(style in ("long", "pony") and rnd.chance(0.4)),
                bag=hexcol(rnd.pick(["#6b4f3a", "#2f2f35", "#c7a27c"])) if rnd.chance(0.3) else None)
    args.update(kw)
    standing_person(m, x, y, z, yaw, hexcol(rnd.pick(shirts)), hexcol(rnd.pick(pants)), **args)


# ── 바닷가 물건 ─────────────────────────────────────────────────
shade_ = lambda c: tagged([v * .72 for v in c[:3]], 116)
def buoy(m, x, y, z, col, r=0.28):
    sphere(m, x, y + r, z, r, tagged(col, 116), seg=16, rings=9); sphere(m, x, y + 2 * r, z, r * .26, shade_(col), seg=8, rings=4)
    m.cyl((x, z), 0.04, 0.04, y + 2 * r, y + 2 * r + 0.25, hexcol("#3a3a40"), seg=5)


def tire(m, c, axis_u, axis_v, r=0.32, tube_r=0.11):
    c, au, av = np.asarray(c, float), np.asarray(axis_u, float), np.asarray(axis_v, float)
    n = 10
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        p0 = c + r * (np.cos(a0) * au + np.sin(a0) * av); p1 = c + r * (np.cos(a1) * au + np.sin(a1) * av)
        m.beam(p0, p1, tube_r * 2, tube_r * 2, hexcol("#1f2023"))


def crab_trap(m, x, y, z, yaw, col):
    """통발: 둥근 그물 통 (초록·주황)."""
    R = frame(x, z, yaw)
    for u in (-0.3, 0.3):
        cx, cz = R(u, 0); m.cyl((cx, cz), 0.28, 0.28, y, y + 0.5, tagged(col, 116), seg=10, cap=True, top=tagged(shade(col, 0.45), 116))
        for h_ in (.02, .24, .46): m.cyl((cx, cz), 0.292, 0.292, y + h_, y + h_ + .025, tagged(shade(col, 0.5), 116), seg=10, cap=False)      # 그물 테
    m.beam(R3(R, -0.3, 0, y + 0.25), R3(R, 0.3, 0, y + 0.25), 0.4, 0.4, shade(col, 0.1))


def R3(R, u, v, y):
    px, pz = R(u, v); return np.array([px, y, pz])


def net_pile(m, x, y, z, col, r=0.8):
    """그물 더미: 접어 쌓은 주름진 무더기 + 오렌지·흰 뜸(부이)이 달린 줄 + 똬리 튼 밧줄. (2026-12-22 다시 만듦)"""
    s = x * 1.7 + z * 2.3; N, K = 26, 7; H0 = r * 0.62
    def P(i, j):
        t = j / K; a = 2 * np.pi * i / N; fold = 0.10 * np.sin(a * 7 + s + t * 5) + 0.06 * np.sin(a * 13 - s * 2 + t * 9) + 0.10 * np.sin(a * 2 + s)
        rad = r * (1.12 - 0.98 * t ** 1.5) * (1 + fold * (1 - t * 0.5)); lift = H0 * (np.sin(t * np.pi / 2) ** 0.8) * (1 + 0.14 * np.sin(a * 5 + s * 3) * (1 - t))
        return np.array([x + np.cos(a) * rad, y + lift - 0.02, z + np.sin(a) * rad * 0.86])
    G = [[P(i % N, j) for i in range(N)] for j in range(K + 1)]
    for j in range(K):
        for i in range(N):
            k = 0.5 + 0.5 * np.sin((2 * np.pi * i / N) * 7 + s + j / K * 5); c = mix(shade(col, 0.42), tint(col, 0.10), k * (0.55 + 0.45 * j / K))
            m.quad(G[j][i], G[j + 1][i], G[j + 1][(i + 1) % N], G[j][(i + 1) % N], c)
    pts = []
    for q in range(30):                                                                       # 뜸줄: 더미를 한 바퀴 반 감아요
        f = q / 29; a = s + f * 9.2; jj = 0.18 + 0.5 * f; i = (a / (2 * np.pi) * N) % N; i0 = int(i); w = i - i0; j = jj * K; j0 = min(K - 1, int(j)); v = j - j0
        p = (G[j0][i0 % N] * (1 - w) + G[j0][(i0 + 1) % N] * w) * (1 - v) + (G[j0 + 1][i0 % N] * (1 - w) + G[j0 + 1][(i0 + 1) % N] * w) * v; pts.append(p + np.array([0, 0.045, 0]))
    tube(m, pts, [0.016] * len(pts), hexcol("#e9e2cf"), n=5)
    for q in range(1, 30, 2): sphere(m, pts[q][0], pts[q][1] + 0.02, pts[q][2], 0.062, hexcol(["#f08a24", "#f4f1e6", "#f08a24", "#f2c230"][(q // 2) % 4]), seg=7, rings=4)
    cx, cz = x + np.cos(s) * r * 1.35, z + np.sin(s) * r * 1.2                                  # 똬리 튼 밧줄
    for k in range(3): tube(m, [(cx + np.cos(a) * (0.26 - 0.045 * k), y + 0.03 + 0.045 * k, cz + np.sin(a) * (0.26 - 0.045 * k)) for a in np.linspace(0, 2 * np.pi, 13)], [0.026] * 13, hexcol(["#3f79b8", "#4a86c4", "#3a6ea8"][k]), n=5)


# ── 고깃배 (소래포구 어선 사진 참고) ───────────────────────────────────
def fishing_boat(m, y0, hull=None, stripe=None, cabin=None, L=9.5, W=2.9, flags=True, rnd=None):
    """작은 연안 어선: 앞이 높이 들린 흰 배, 뱃전 색띠, 뒤쪽 조타실(창문), 돛대·레이더·깃발, 그물·부표·타이어.
    앞 = +x, y0 = 물높이. 오색 풍어기는 flags=True."""
    hull = hull if hull is not None else hexcol("#f4f2ec"); stripe = stripe if stripe is not None else hexcol("#2c5fa8")
    cabin = cabin if cabin is not None else hexcol("#f6f6f3")
    bottom = hexcol("#a8443a"); deck = hexcol("#c9c2b4")
    us = np.linspace(-L / 2, L / 2, 18); rings = []
    def half(u):
        if u > 0:
            t = u / (L / 2); return W / 2 * max(0.0, 1 - t ** 2.2) ** 0.55 + 0.02
        t = -u / (L / 2); return W / 2 * (1 - 0.18 * t ** 3)
    def sheer(u):
        t = u / (L / 2); return y0 + 0.9 + (0.55 * t ** 2 if t > 0 else 0.15 * t ** 2)
    for u in us:
        w = half(u); s = sheer(u); kb = y0 - 0.55 + (0.35 * max(0, u / (L / 2)) ** 3)
        rings.append(np.array([(u, kb, 0.0), (u, y0 - 0.35, w * 0.7), (u, y0 - 0.05, w * 0.97), (u, y0 + 0.05, w), (u, s - 0.25, w * 1.01),
                               (u, s, w * 1.02), (u, s, -w * 1.02), (u, s - 0.25, -w * 1.01), (u, y0 + 0.05, -w), (u, y0 - 0.05, -w * 0.97),
                               (u, y0 - 0.35, -w * 0.7)]))
    cols = [bottom, bottom, bottom, hull, stripe, deck, stripe, hull, bottom, bottom, bottom]
    loft(m, rings, lambda a, j: cols[j])
    flat(m, list(rings[0]), hull)                                                                       # 고물(뒷면)
    for v in (-1, 1):                                                                                  # 뱃전 테두리
        pts = [np.array([u, sheer(u) + 0.04, v * half(u) * 1.03]) for u in us]
        for a, b in zip(pts[:-1], pts[1:]): m.beam(a, b, 0.09, 0.08, tint(stripe, 0.1))
    for u in (-2.6, -1.2, 0.2, 1.6):                                                                   # 타이어 방현재
        for v in (-1, 1):
            tire(m, (u, sheer(u) - 0.45, v * (half(u) + 0.12)), (1, 0, 0), (0, 1, 0), r=0.26, tube_r=0.09)
    # 조타실
    cu = -1.9
    m.box((cu, sheer(cu) - 0.1, 0), (2.0, 1.35, 1.9), cabin, top=shade(cabin, 0.08))
    m.box((cu + 0.9, sheer(cu) + 0.5, 0), (0.24, 0.55, 1.6), hexcol("#4f7d96"))                         # 앞 창문
    for v in (-1, 1):
        m.box((cu + 0.1, sheer(cu) + 0.55, v * 0.96), (1.3, 0.45, 0.04), hexcol("#4f7d96"))
    m.box((cu, sheer(cu) + 1.25, 0), (2.3, 0.12, 2.1), shade(stripe, 0.1))                              # 지붕
    m.box((cu - 1.3, sheer(cu) - 0.1, 0), (0.6, 0.9, 1.7), shade(cabin, 0.05))                           # 뒤 창고
    # 돛대·레이더·등
    mu = cu + 0.4; top = sheer(cu) + 4.2
    m.cyl((mu, 0), 0.07, 0.05, sheer(cu) + 1.3, top, hexcol("#d9d9d4"), seg=6)
    m.beam((mu, top - 1.0, -0.8), (mu, top - 1.0, 0.8), 0.06, 0.06, hexcol("#d9d9d4"))
    m.box((mu - 0.1, sheer(cu) + 1.4, 0), (0.7, 0.12, 0.25), hexcol("#2a2d31"))                         # 레이더
    sphere(m, mu, top + 0.05, 0, 0.08, hexcol("#fff3b0"), seg=6, rings=3)
    if flags:                                                                                         # 오색 풍어기: 돛대 끝에서 뱃머리·고물로 이어진 줄
        cols5 = [hexcol(c) for c in ("#e63946", "#f2c230", "#2a9d8f", "#3f6fb5", "#f4f4f0")]
        for end in ((L / 2 - 0.2, sheer(L / 2) + 0.1), (-L / 2 + 0.2, sheer(-L / 2) + 0.1)):
            A, B = np.array([mu, top - 0.1, 0]), np.array([end[0], end[1], 0])
            for k in range(9):
                p = A + (B - A) * (k + 0.5) / 9
                m.tri(p, p + (B - A) / 9 * 0.8, p + (B - A) / 18 * 0.8 + np.array([0, -0.32, 0]), cols5[k % 5])
            m.beam(A, B, 0.015, 0.015, hexcol("#555555"))
    # 갑판 위: 그물·부표·윈치·상자
    net_pile(m, 1.5, sheer(1.5) - 0.05, 0.2, hexcol("#3d8a4a") if (rnd is None or rnd.chance(0.5)) else hexcol("#e07a2a"), r=0.7)
    for k in range(3):
        sphere(m, 2.6 + k * 0.35, sheer(2.6) + 0.15, -0.5 + k * 0.3, 0.17, hexcol("#f06a2a"), seg=8, rings=4)
    m.cyl((0.4, 0.0), 0.22, 0.22, sheer(0.4) - 0.05, sheer(0.4) + 0.45, hexcol("#3a6ea5"), seg=8)            # 윈치
    m.box((-0.3, sheer(-0.3) - 0.05, 0.7), (0.5, 0.3, 0.4), hexcol("#2f6db5"))                                # 상자


# ── 갈매기 ───────────────────────────────────────────────────────
GULL_W, GULL_G, GULL_K = hexcol("#f6f6f2"), hexcol("#a9b2ba"), hexcol("#2a2d31")


def gull_body(m):
    """갈매기 몸 (앞 = +x). 날개는 gull_wing 으로 따로 만들어 퍼덕여요."""
    ellipsoid(m, (0, 0, 0), (0.32, 0.12, 0.11), 0.0, GULL_W, n=8, k=6)
    sphere(m, 0.3, 0.06, 0, 0.09, GULL_W, seg=8, rings=4)
    m.beam((0.37, 0.05, 0), (0.5, 0.03, 0), 0.04, 0.035, hexcol("#f2c230"))
    for v in (-1, 1): sphere(m, 0.34, 0.09, v * 0.06, 0.015, GULL_K, seg=5, rings=2)
    flat(m, [(-0.28, 0.02, -0.07), (-0.48, 0.0, 0.0), (-0.28, 0.02, 0.07)], GULL_W)                       # 꼬리


def gull_wing(m, side):
    """날개 한쪽 (어깨 = 원점, 옆 = side*z). 끝은 검은 깃."""
    s = side
    flat(m, [(0.08, 0, 0), (0.12, 0, s * 0.3), (0.02, 0, s * 0.62), (-0.14, 0, s * 0.55), (-0.12, 0, 0)], GULL_G)
    flat(m, [(0.02, 0.003, s * 0.62), (-0.06, 0.003, s * 0.82), (-0.16, 0.003, s * 0.62), (-0.14, 0.003, s * 0.55)], GULL_K)


# ── 풍차 (소래습지생태공원 사진 참고) ──────────────────────────────────
WOOD_D, WOOD_L = hexcol("#5e4130"), hexcol("#7a5640")


def windmill_tower(m, x, y, z, yaw, h=9.0):
    """팔각 나무 풍차 탑: 아래가 넓고 위가 좁은 탑, 흰 테두리 창과 문, 지붕 모자, 둘레 발코니. 날개는 windmill_sails."""
    R = frame(x, z, yaw)
    m.cyl((x, z), 2.4, 2.3, y, y + 0.6, hexcol("#8f8a80"), seg=8)                                     # 돌 받침
    lathe(m, x, z, [(2.1, y + 0.6), (1.85, y + h * 0.45), (1.55, y + h * 0.8), (1.4, y + h)], tagged(WOOD_D, 110), seg=8,
          cols=[tagged(WOOD_D, 110), tagged(WOOD_L, 110), tagged(WOOD_D, 110)])
    m.cyl((x, z), 2.05, 2.05, y + h * 0.42, y + h * 0.42 + 0.12, hexcol("#3a2a20"), seg=8)            # 발코니
    for k in range(16):
        a = 2 * np.pi * k / 16; px, pz = x + 2.05 * np.cos(a), z + 2.05 * np.sin(a)
        m.beam((px, y + h * 0.42, pz), (px, y + h * 0.42 + 0.9, pz), 0.05, 0.05, hexcol("#3a2a20"))
    m.cyl((x, z), 2.05, 2.05, y + h * 0.42 + 0.9, y + h * 0.42 + 0.95, hexcol("#3a2a20"), seg=16, cap=False)
    lathe(m, x, z, [(1.6, y + h), (1.5, y + h + 0.8), (0.9, y + h + 1.7), (0.05, y + h + 2.2)], hexcol("#4a3326"), seg=8)  # 모자
    dx, dz = R(2.02, 0); m.box((dx, y + 0.6, dz), (0.12, 1.9, 1.0), hexcol("#f2efe6"), yaw=yaw)        # 문(흰 테)
    dx, dz = R(2.06, 0); m.box((dx, y + 0.66, dz), (0.12, 1.75, 0.8), hexcol("#4a3326"), yaw=yaw)
    for hh in (0.55, 0.75):
        r_ = 2.1 - (2.1 - 1.4) * hh
        for v in (-0.5, 0.5):
            wx, wz = R(r_ + 0.02, v); m.box((wx, y + h * hh, wz), (0.1, 0.8, 0.55), hexcol("#f2efe6"), yaw=yaw)
            wx, wz = R(r_ + 0.06, v); m.box((wx, y + h * hh + 0.08, wz), (0.1, 0.64, 0.4), hexcol("#2f3a44"), yaw=yaw)


def windmill_sails(m, length=6.0):
    """풍차 날개 네 개 (축 = x, 원점 = 가운데). 붉은 틀에 흰 격자 — 게임이 x 축으로 돌려요."""
    red, white = hexcol("#b8322a"), hexcol("#f2efe6")
    sphere(m, 0.1, 0, 0, 0.32, hexcol("#3a2a20"), seg=8, rings=4)
    m.beam((-0.4, 0, 0), (0.45, 0, 0), 0.22, 0.22, hexcol("#3a2a20"))
    for k in range(4):
        a = k * np.pi / 2; d = np.array([0, np.cos(a), np.sin(a)]); s = np.array([0, -np.sin(a), np.cos(a)])
        m.beam(d * 0.2, d * length, 0.14, 0.14, red)                                                  # 날개 살
        w0, w1 = 0.35, 1.1
        for t in np.linspace(1.2, length - 0.2, 8):                                                    # 가로 격자
            m.beam(d * t + s * w0 + [0.05, 0, 0], d * t + s * w1 + [0.05, 0, 0], 0.05, 0.05, red)
        m.beam(d * 1.2 + s * w1 + [0.05, 0, 0], d * (length - 0.2) + s * w1 + [0.05, 0, 0], 0.07, 0.07, red)
        flat(m, [d * 1.2 + s * w0 + [0.1, 0, 0], d * (length - 0.2) + s * w0 + [0.1, 0, 0],
                 d * (length - 0.2) + s * w1 + [0.1, 0, 0], d * 1.2 + s * w1 + [0.1, 0, 0]], white)


# ── 수인선 협궤열차 (꼬마 기차) ──────────────────────────────────────
def track(m, x0, x1, z, y=0.0, gauge=0.762):
    """협궤 철길 (궤간 762mm): 침목 + 레일 두 줄. x0→x1 방향."""
    for x in np.arange(x0, x1, 0.6):
        m.box((x, y, z), (0.18, 0.12, gauge + 0.6), hexcol("#5a4636"))
    for v in (-gauge / 2, gauge / 2):
        m.box(((x0 + x1) / 2, y + 0.12, z + v), (x1 - x0, 0.1, 0.06), hexcol("#6d6f73"))
    m.box(((x0 + x1) / 2, y - 0.05, z), (x1 - x0, 0.06, gauge + 1.2), hexcol("#8d877c"))                 # 자갈


def steam_loco(m, x, y, z, yaw=0.0):
    """협궤 증기기관차: 검은 보일러, 굴뚝·증기 돔, 뒤쪽 기관실, 붉은 바퀴, 앞 배장기와 전조등. 앞 = +x."""
    R = frame(x, z, yaw); P = lambda u, v, h: R3(R, u, v, y + h)
    black, red, brass = hexcol("#24262a"), hexcol("#b8322a"), hexcol("#c9a24a")
    m.box((x, y + 0.45, z), (5.2, 0.3, 1.5), black, yaw=yaw)                                          # 차대
    tube(m, [P(-0.6, 0, 1.35), P(2.3, 0, 1.35)], [0.62, 0.62], black, n=12)                          # 보일러
    tube(m, [P(2.3, 0, 1.35), P(2.55, 0, 1.35)], [0.66, 0.66], shade(black, 0.2), n=12)              # 연기실
    sphere(m, *P(2.58, 0, 1.35), 0.12, hexcol("#fff3b0"), seg=8, rings=4)                            # 전조등
    for u, h, r in ((2.0, 2.4, 0.2), (0.8, 2.15, 0.28)):                                             # 굴뚝·돔
        c = P(u, 0, 0); lathe(m, c[0], c[2], [(r, y + 1.8), (r * 0.9, y + h), (r * 1.3, y + h + 0.15)],
                             black if u > 1.5 else brass, seg=10)
    m.box(tuple(P(-1.6, 0, 0.6)), (1.8, 1.9, 1.7), black, yaw=yaw)                                    # 기관실
    m.box(tuple(P(-1.6, 0, 2.5)), (2.1, 0.12, 1.9), shade(black, 0.1), yaw=yaw)
    for v in (-1, 1):
        m.box(tuple(P(-1.4, v * 0.86, 1.6)), (0.7, 0.55, 0.03), hexcol("#4f7d96"), yaw=yaw)            # 기관실 창
        for u in (-1.6, -0.4, 0.8, 2.0):                                                             # 바퀴
            c = P(u, v * 0.68, 0.42); w = np.array([np.sin(yaw), 0, np.cos(yaw)]) * v
            tube(m, [c - w * 0.06, c + w * 0.06], [0.4, 0.4], red, n=12)
            sphere(m, *(c + w * 0.08), 0.08, black, seg=6, rings=3)
        m.beam(P(-1.6, v * 0.8, 0.42), P(2.0, v * 0.8, 0.42), 0.06, 0.08, hexcol("#8d8f93"))           # 연결봉
    flat(m, [P(2.65, -0.7, 0.1), P(3.2, 0, 0.05), P(2.65, 0.7, 0.1), P(2.65, 0, 0.6)], red)             # 배장기
    m.box(tuple(P(2.6, 0, 0.45)), (0.12, 0.35, 1.5), red, yaw=yaw)


def passenger_car(m, x, y, z, yaw=0.0, L=7.0):
    """협궤 객차: 아래 파랑·위 크림색, 창문 줄, 둥근 지붕, 양 끝 승강대."""
    R = frame(x, z, yaw); P = lambda u, v, h: R3(R, u, v, y + h)
    blue, cream, roof = hexcol("#2f5f8f"), hexcol("#efe6cf"), hexcol("#5a5e63")
    m.box((x, y + 0.45, z), (L, 0.25, 1.5), hexcol("#24262a"), yaw=yaw)
    m.box((x, y + 0.7, z), (L - 0.8, 0.8, 1.7), blue, yaw=yaw)
    m.box((x, y + 1.5, z), (L - 0.8, 0.9, 1.7), cream, yaw=yaw)
    for v in (-1, 1):
        for u in np.arange(-L / 2 + 1.0, L / 2 - 0.8, 0.9):
            m.box(tuple(P(u, v * 0.86, 1.55)), (0.6, 0.6, 0.03), hexcol("#4f7d96"), yaw=yaw)
    rings = []
    for u in (-L / 2 + 0.3, L / 2 - 0.3):
        rings.append(np.array([P(u, 0.95 * np.cos(a), 2.4 + 0.3 * np.sin(a)) for a in np.linspace(0, np.pi, 8)]))
    loft(m, rings, lambda a, j: roof, closed=False)
    for u in (-L / 2 + 0.2, L / 2 - 0.2):                                                            # 승강대 난간
        m.box(tuple(P(u, 0, 0.6)), (0.6, 0.08, 1.4), hexcol("#24262a"), yaw=yaw)
    for u in (-L / 2 + 1.2, L / 2 - 1.2):
        for v in (-1, 1):
            c = P(u, v * 0.68, 0.32); w = np.array([np.sin(yaw), 0, np.cos(yaw)]) * v
            tube(m, [c - w * 0.05, c + w * 0.05], [0.3, 0.3], hexcol("#24262a"), n=10)


# ── 어시장 좌판 ──────────────────────────────────────────────────
def fish(m, x, y, z, yaw, col, L=0.45):
    R = frame(x, z, yaw)
    ellipsoid(m, (x, y + 0.06, z), (L / 2, 0.06, 0.09), yaw, col, n=6, k=5, under=tint(col, 0.5))
    a, b, c = R3(R, -L / 2, 0, y + 0.06), R3(R, -L / 2 - 0.12, -0.08, y + 0.08), R3(R, -L / 2 - 0.12, 0.08, y + 0.08)
    flat(m, [a, b, c], shade(col, 0.15))


def crab(m, x, y, z, yaw, col=None):
    """꽃게: 납작한 등딱지, 옆으로 뻗은 다리(얇은 판), 앞의 집게 두 개."""
    col = col if col is not None else hexcol("#d9542f"); R = frame(x, z, yaw)
    ellipsoid(m, (x, y + 0.05, z), (0.11, 0.045, 0.16), yaw, col, n=8, k=4)
    for v in (-1, 1):
        for k in range(3):
            a = R3(R, -0.04 + k * 0.05, v * 0.12, y + 0.05); b = R3(R, -0.07 + k * 0.06, v * 0.27, y + 0.0)
            m.tri(a, a + np.array([0.0, 0.025, 0.0]), b, shade(col, 0.1))
        a = R3(R, 0.06, v * 0.1, y + 0.06); b = R3(R, 0.18, v * 0.16, y + 0.08)
        m.beam(a, b, 0.035, 0.035, col)


def basin(m, x, y, z, col, r=0.35, h=0.18):
    lathe(m, x, z, [(r * 0.8, y), (r, y + h), (r * 1.05, y + h + 0.02)], col, seg=10)
    m.cyl((x, z), r * 0.8, 0.01, y + 0.01, y + 0.01, shade(col, 0.2), seg=10, cap=False)


def market_stall(m, x, z, yaw, rnd, y=0.0, w=3.2, d=1.6):
    """어시장 좌판: 스테인리스 진열대에 얼음·생선·꽃게, 빨간·파란 대야, 위에 색 간판."""
    R = frame(x, z, yaw)
    steel, ice = hexcol("#b9c0c6"), hexcol("#dfeef3")
    m.box((x, y, z), (w, 0.8, d), steel, yaw=yaw, top=ice)
    for k in range(int(w / 0.5)):                                                                    # 생선 줄
        for j in range(2):
            fx, fz = R(-w / 2 + 0.3 + k * 0.5, -0.4 + j * 0.45)
            if rnd.chance(0.35):
                crab(m, fx, y + 0.8, fz, yaw + rnd.u(-0.5, 0.5))
            else:
                fish(m, fx, y + 0.8, fz, yaw + np.pi / 2 + rnd.u(-0.2, 0.2), rnd.pick([hexcol("#9fb0bb"), hexcol("#7a8c99"), hexcol("#c7cfd4")]))
    for k in range(3):                                                                               # 앞 대야
        bx, bz = R(-w / 2 + 0.5 + k * 1.0, d / 2 + 0.5)
        col = rnd.pick([hexcol("#d9342b"), hexcol("#2f6db5"), hexcol("#d9342b")])
        basin(m, bx, y, bz, col)
        if rnd.chance(0.7):
            for _ in range(3):
                crab(m, bx + rnd.u(-0.12, 0.12), y + 0.08, bz + rnd.u(-0.12, 0.12), rnd.u(0, 6))
    sx, sz = R(0, -d / 2 - 0.1)                                                                      # 간판 기둥·판
    for u in (-w / 2 + 0.1, w / 2 - 0.1):
        px, pz = R(u, -d / 2 - 0.1); m.beam((px, y, pz), (px, y + 2.6, pz), 0.07, 0.07, hexcol("#9aa1a8"))
    m.box((sx, y + 2.3, sz), (w, 0.55, 0.08), rnd.pick([hexcol("#f2c230"), hexcol("#2f6db5"), hexcol("#d9342b"), hexcol("#2a9d8f")]), yaw=yaw)
    m.box((sx, y + 2.42, sz), (w * 0.7, 0.3, 0.1), hexcol("#f8f6ee"), yaw=yaw)


def truck(m, x, z, yaw, col=None, y=0.0):
    """1톤 화물차: 세워 둔 차 본보기(make_parked.truck)와 같은 모형을 그 자리에 놓아요."""
    from make_parked import truck as body
    from glbkit import Mesh
    q = Mesh(); body(q, col if col is not None else hexcol("#2f6db5")); place(m, q, x, y, z, yaw)


# ── 옮겨 붙이기 · 깃발 ───────────────────────────────────────────────
def place(dst, src, x, y, z, yaw=0.0, roll=0.0, pitch=0.0, scale=1.0):
    """src 메시(제자리 기준)를 돌리고(roll = 앞뒤 축으로 기울기, pitch = 옆 축) 옮겨 dst 에 붙여요."""
    P = np.asarray(src.p, float) * scale
    if roll:
        c, s = np.cos(roll), np.sin(roll); y_, v_ = P[:, 1] * c - P[:, 2] * s, P[:, 1] * s + P[:, 2] * c; P[:, 1], P[:, 2] = y_, v_
    if pitch:
        c, s = np.cos(pitch), np.sin(pitch); u_, y_ = P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c; P[:, 0], P[:, 1] = u_, y_
    c, s = np.cos(yaw), np.sin(yaw)
    Q = np.stack([x + P[:, 0] * c + P[:, 2] * s, y + P[:, 1], z - P[:, 0] * s + P[:, 2] * c], 1)
    n = len(dst.p); dst.p += list(Q); dst.c += list(src.c); dst.i += [n + k for k in src.i]


def scaled(src, k):
    out = Mesh(); out.p = [np.asarray(p, float) * k for p in src.p]; out.c = list(src.c); out.i = list(src.i); return out


def cloth_flag(m, w, h, bands, cols=8):
    """깃발 천 (깃대 = 원점, 천은 +x 쪽, 위 = 0 에서 아래로 h). bands = 위에서부터 띠 색 목록. 물결치게 칸을 나눠요."""
    nb = len(bands)
    for i in range(cols):
        x0, x1 = w * i / cols, w * (i + 1) / cols
        for j, col in enumerate(bands):
            y0, y1 = -h * j / nb, -h * (j + 1) / nb
            m.quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), col)


# ── 한옥 지붕 · 누각 (광성보 안해루·비각 사진 참고) ───────────────────────────
TILE, TILE2, RIDGE = hexcol("#4a4e54"), hexcol("#575b62"), hexcol("#33363b")
DAN_G, DAN_R, DAN_B = hexcol("#2f8f6f"), hexcol("#b8352b"), hexcol("#2f6a8f")      # 단청 초록·주홍·파랑
PILLAR = hexcol("#a8322b")


def hanok_roof(m, cx, y_e, cz, L, D, yaw=0.0, rise=None, oh=1.3, tile=TILE, tile2=TILE2, under=DAN_G, ns=6, hip=False, curl=0.28, ridge=None, eave_c=None, ends=True):
    """팔작지붕: 처마 끝이 버선코처럼 들리고, 지붕면이 오목하게 휘어요. 용마루는 u(길이 L) 방향.
    (cx, y_e, cz) = 처마(기둥 윗선) 높이의 가운데. hip=True 면 우진각(합각 없음)."""
    R = frame(cx, cz, yaw); rise = rise if rise is not None else D * 0.5
    a, b = L / 2 + oh, D / 2 + oh; r = max(0.0, L / 2 - D * 0.25)
    pts = []
    for k in range(ns): pts.append((-a + 2 * a * k / ns, -b))
    for k in range(ns): pts.append((a, -b + 2 * b * k / ns))
    for k in range(ns): pts.append((a - 2 * a * k / ns, b))
    for k in range(ns): pts.append((-a, b - 2 * b * k / ns))
    def W(u, v, y): px, pz = R(u, v); return np.array([px, y, pz])
    eave, mid, rid, und = [], [], [], []
    for u, v in pts:
        corner = (abs(u) / a) * (abs(v) / b); lift = rise * curl * corner ** 5
        e = (u, y_e + lift - 0.25, v); rp = (float(np.clip(u, -r, r)), y_e + rise, 0.0)
        mx, mz = e[0] + (rp[0] - e[0]) * 0.45, e[2] + (rp[2] - e[2]) * 0.45
        eave.append(W(e[0], e[2], e[1])); mid.append(W(mx, mz, y_e + rise * 0.3 + lift * 0.3)); rid.append(W(rp[0], rp[2], rp[1]))
        und.append(W(u * (L / 2) / a, v * (D / 2) / b, y_e - 0.05))
    E, M, Rr, U = map(np.array, (eave, mid, rid, und))
    loft(m, [E, M, Rr], lambda s, j: tile if j % 2 else tile2)
    loft(m, [E - np.array([0, 0.14, 0]), U], lambda s, j: under)                     # 처마 밑(서까래 단청)
    for k in range(len(E)):                                                          # 처마 끝 기와 마구리
        m.beam(E[k], E[(k + 1) % len(E)], 0.14, 0.14, hexcol("#2c2f34") if eave_c is None else eave_c)
    if r > 0:
        RG = ridge if ridge is not None else RIDGE
        m.beam(W(-r - 0.3, 0, y_e + rise + 0.12), W(r + 0.3, 0, y_e + rise + 0.12), 0.4, 0.34, RG)  # 용마루
        m.beam(W(-r - 0.3, 0, y_e + rise - 0.04), W(r + 0.3, 0, y_e + rise - 0.04), 0.46, 0.08, hexcol("#e9e5da"))
        for s in (-1, 1):
            if ends: m.beam(W(s * (r + 0.2), 0, y_e + rise + 0.1), W(s * (r + 0.55), 0, y_e + rise + 0.55), 0.3, 0.3, RG)  # 취두(들린 끝)
            if not hip:                                                                # 합각(세모 벽)
                m.tri(W(s * (r - 0.02), -D * 0.27, y_e + rise * 0.55), W(s * (r - 0.02), D * 0.27, y_e + rise * 0.55), W(s * (r - 0.02), 0, y_e + rise - 0.05), hexcol("#7a3b2a"))
    else:
        sphere(m, *W(0, 0, y_e + rise + 0.1), 0.25, RIDGE, seg=8, rings=3)


def pavilion(m, x, y, z, yaw, L, D, nL=3, nD=2, col_h=3.0, rail=True, lattice=False, roof_kw=None, base=None):
    """누각·비각: 붉은 기둥(nL×nD 칸), 기둥 위 단청 띠(초록·주홍), 팔작지붕. (x, y, z) = 바닥 가운데."""
    R = frame(x, z, yaw)
    def W(u, v, h): px, pz = R(u, v); return np.array([px, y + h, pz])
    if base is not None:
        m.box((x, y - 0.6, z), (L + 1.0, 0.6, D + 1.0), base, yaw=yaw, top=mix(base, WHITE, 0.15))
    us = np.linspace(-L / 2, L / 2, nL + 1); vs = np.linspace(-D / 2, D / 2, nD + 1)
    cols = [(u, v) for u in us for v in vs if (abs(abs(u) - L / 2) < 1e-6 or abs(abs(v) - D / 2) < 1e-6)]
    for u, v in cols:
        c = W(u, v, 0); m.cyl((c[0], c[2]), 0.2, 0.17, y, y + col_h, PILLAR, seg=8)
        m.cyl((c[0], c[2]), 0.32, 0.3, y - 0.05, y + 0.12, hexcol("#bdb6a6"), seg=8)   # 주춧돌
    ring = [(-L / 2, -D / 2), (L / 2, -D / 2), (L / 2, D / 2), (-L / 2, D / 2)]
    for (u0, v0), (u1, v1) in zip(ring, ring[1:] + ring[:1]):
        m.beam(W(u0, v0, col_h - 0.25), W(u1, v1, col_h - 0.25), 0.28, 0.5, DAN_G)      # 창방
        m.beam(W(u0, v0, col_h + 0.12), W(u1, v1, col_h + 0.12), 0.32, 0.22, DAN_B)     # 평방
        m.beam(W(u0, v0, col_h - 0.45), W(u1, v1, col_h - 0.45), 0.3, 0.08, DAN_R)
        if lattice:                                                                 # 홍살(붉은 세로 살) 벽
            n = int(np.hypot(u1 - u0, v1 - v0) / 0.22)
            for k in range(1, n):
                t = k / n; p = W(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, 0.0)
                m.beam(p + np.array([0, 0.6, 0]), p + np.array([0, col_h - 0.5, 0]), 0.05, 0.05, PILLAR)
            m.beam(W(u0, v0, 0.6), W(u1, v1, 0.6), 0.12, 0.12, PILLAR)
            m.box(tuple((W(u0, v0, 0) + W(u1, v1, 0)) / 2), (np.hypot(u1 - u0, v1 - v0), 0.6, 0.12), PILLAR, yaw=yaw + (0 if abs(v1 - v0) < 1e-6 else np.pi / 2))
    if rail:                                                                        # 마루 난간 (닭다리 난간 느낌)
        for (u0, v0), (u1, v1) in zip(ring, ring[1:] + ring[:1]):
            m.beam(W(u0, v0, 0.75), W(u1, v1, 0.75), 0.08, 0.1, hexcol("#8a3a2a"))
            n = int(np.hypot(u1 - u0, v1 - v0) / 0.6)
            for k in range(1, n):
                t = k / n; p = W(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, 0.0)
                m.beam(p, p + np.array([0, 0.75, 0]), 0.06, 0.06, hexcol("#8a3a2a"))
    kw = dict(rise=D * 0.45 + 0.4, oh=1.2); kw.update(roof_kw or {})
    m.box((x, y + col_h + 0.23, z), (L + 0.5, 0.35, D + 0.5), DAN_G, yaw=yaw)          # 공포 띠
    hanok_roof(m, x, y + col_h + 0.6, z, L, D, yaw=yaw, **kw)


# ── 성벽 (돌을 쌓은 몸체 + 여장 + 총구멍) ───────────────────────────────────
GRANITE = [hexcol(c) for c in ("#cfc8b8", "#c2baa8", "#d8d2c4", "#b8b09f")]


def castle_piece(m, a, b, y0, y1, thick=1.6, para=1.4, pthick=0.8, rnd=None, para_side=0.0, holes=True):
    """성벽 한 토막: a→b (x, z). y0~y1 돌 몸체(세 켜, 엇갈림), 위에 여장(para 높이)과 덮개돌·총구멍."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d); u = d / L; yaw = -np.arctan2(u[1], u[0])
    nrm = np.array([-u[1], u[0]]); c = (a + b) / 2
    rows = max(2, int(round((y1 - y0) / 0.7))); rh = (y1 - y0) / rows
    m.box((c[0], y0, c[1]), (L + 0.02, y1 - y0, thick - 0.10), shade(GRANITE[1], 0.35), yaw=yaw)      # 속심: 돌 사이 줄눈으로 뒤가 비쳐 보이지 않게
    for r in range(rows):
        cuts = [0.0, 0.5, 1.0] if r % 2 == 0 else [0.0, 0.25, 0.75, 1.0]
        for k in range(len(cuts) - 1):
            s0, s1 = cuts[k] * L, cuts[k + 1] * L; p = a + u * (s0 + s1) / 2
            col = GRANITE[(r * 3 + k + (rnd.i(4) if rnd else 0)) % 4]
            m.box((p[0], y0 + r * rh, p[1]), (s1 - s0 - 0.03, rh - 0.03, thick), col, yaw=yaw)
    if para > 0:
        pc = c + nrm * para_side; pa_ = a + nrm * para_side
        prow = 2 if para > 0.9 else 1; ph = para / prow                    # 여장도 돌을 엇갈려 쌓아요
        m.box((pc[0], y1 - 0.05, pc[1]), (L + 0.02, para + 0.05, pthick - 0.08), shade(GRANITE[1], 0.3), yaw=yaw)   # 줄눈(안쪽 심)
        for r in range(prow):
            cuts = [0.0, 0.34, 0.67, 1.0] if r % 2 == 0 else [0.0, 0.17, 0.5, 0.83, 1.0]
            for k in range(len(cuts) - 1):
                s0, s1 = cuts[k] * (L - 0.14) + 0.07, cuts[k + 1] * (L - 0.14) + 0.07; p = pa_ + u * (s0 + s1) / 2
                col = GRANITE[(r * 5 + k + (rnd.i(4) if rnd else 0)) % 4]
                m.box((p[0], y1 + r * ph + 0.015, p[1]), (s1 - s0 - 0.035, ph - 0.03, pthick), col, yaw=yaw)
        m.box((pc[0], y1 + para, pc[1]), (L + 0.02, 0.16, pthick + 0.16), hexcol("#8f8a7f"), yaw=yaw)   # 덮개돌
        if holes:
            for s in (-1, 1):
                hp = pc + nrm * s * (pthick / 2 + 0.005)
                m.box((hp[0], y1 + para * 0.42, hp[1]), (0.34, 0.3, 0.02), hexcol("#2a2724"), yaw=yaw)


def castle_wall(m, pts, base_fn, top_fn, piece=2.4, **kw):
    """pts 를 따라 성벽 토막을 이어요. base_fn(x, z) = 바닥, top_fn(x, z) = 몸체 윗면 높이."""
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.hypot(*(b - a)); n = max(1, int(round(L / piece)))
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            y0 = min(base_fn(*p), base_fn(*q)) - 0.6; y1 = max(top_fn(*p), top_fn(*q))
            castle_piece(m, p, q, y0, y1, **kw)


# ── 대포 (광성돈대 전시 대포 사진 참고) ──────────────────────────────────
IRON, CARR = hexcol("#26282b"), hexcol("#2f2a26")


def spoked_wheel(m, c, axis, r, col, spokes=10, rim=0.07):
    c, ax = np.asarray(c, float), np.asarray(axis, float); ax /= np.linalg.norm(ax)
    up = np.array([0, 1.0, 0]); s = np.cross(ax, up); s /= np.linalg.norm(s); t = np.cross(s, ax)
    n = 14
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        m.beam(c + r * (np.cos(a0) * s + np.sin(a0) * t), c + r * (np.cos(a1) * s + np.sin(a1) * t), rim * 2, rim * 1.4, col)
    for k in range(spokes):
        a = 2 * np.pi * k / spokes; m.beam(c, c + (r - rim) * (np.cos(a) * s + np.sin(a) * t), 0.05, 0.05, col)
    tube(m, [c - ax * 0.12, c + ax * 0.12], [0.11, 0.11], col, n=8)


def cannon_big(m, x, y, z, yaw, scale=1.0):
    """홍이포: 길고 검은 쇠 포신(마디 테), 바퀴 두 개 달린 포가. 포구 = +u."""
    k = scale; R = frame(x, z, yaw)
    def P(u, v, h): px, pz = R(u * k, v * k); return np.array([px, y + h * k, pz])
    tube(m, [P(-1.25, 0, 0.92), P(-0.6, 0, 0.92), P(0.4, 0, 0.92), P(1.55, 0, 0.92)], [0.3 * k, 0.29 * k, 0.24 * k, 0.19 * k], IRON, n=12)
    for u, rr in ((-1.1, 0.33), (-0.55, 0.31), (0.1, 0.27), (1.45, 0.23)):
        tube(m, [P(u - 0.05, 0, 0.92), P(u + 0.05, 0, 0.92)], [rr * k, rr * k], shade(IRON, -0.0), n=12)
    sphere(m, *P(-1.42, 0, 0.92), 0.13 * k, IRON, seg=8, rings=4)                        # 뒤 꼭지
    for v in (-1, 1): tube(m, [P(-0.2, v * 0.28, 0.92), P(-0.2, v * 0.4, 0.92)], [0.07 * k, 0.07 * k], IRON, n=6)   # 포이
    ax = np.array([np.sin(yaw), 0, np.cos(yaw)])
    for v in (-1, 1):
        m.beam(P(-1.4, v * 0.32, 0.12), P(-0.05, v * 0.32, 0.88), 0.1 * k, 0.32 * k, CARR)   # 포가 옆판
        spoked_wheel(m, P(-0.2, v * 0.52, 0.62), ax, 0.62 * k, CARR)
    m.beam(P(-0.2, -0.6, 0.62), P(-0.2, 0.6, 0.62), 0.12 * k, 0.12 * k, CARR)            # 굴대
    m.beam(P(-1.4, -0.32, 0.15), P(-1.4, 0.32, 0.15), 0.18 * k, 0.18 * k, CARR)


def cannon_small(m, x, y, z, yaw, scale=1.0):
    """불랑기: 짧은 청동 포신을 나무 받침틀에 올린 작은 포."""
    k = scale; R = frame(x, z, yaw); wood, bronze = hexcol("#6b4a32"), hexcol("#4a4030")
    def P(u, v, h): px, pz = R(u * k, v * k); return np.array([px, y + h * k, pz])
    for v in (-1, 1):
        m.beam(P(-0.7, v * 0.25, 0.45), P(0.7, v * 0.25, 0.45), 0.1 * k, 0.12 * k, wood)
        for u in (-0.6, 0.6): m.beam(P(u, v * 0.3, 0.0), P(u, v * 0.25, 0.45), 0.08 * k, 0.08 * k, wood)
    for u in (-0.6, 0.6): m.beam(P(u, -0.3, 0.45), P(u, 0.3, 0.45), 0.08 * k, 0.08 * k, wood)
    tube(m, [P(-0.75, 0, 0.66), P(0.2, 0, 0.66), P(0.95, 0, 0.66)], [0.16 * k, 0.14 * k, 0.11 * k], bronze, n=10)
    m.box(tuple(P(-0.45, 0, 0.6)), (0.35 * k, 0.24 * k, 0.26 * k), shade(bronze, 0.2), yaw=yaw)   # 자포(약실)
    m.beam(P(-0.7, 0, 0.66), P(-1.25, 0, 0.82), 0.04 * k, 0.04 * k, wood)                      # 손잡이(포신 끝에 박혀 있어요)


def chain_fence(m, pts, y_fn, col=None, h=0.55):
    col = col if col is not None else hexcol("#2a2c2f")
    P = [np.asarray(p, float) for p in pts]
    for p in P: m.cyl((p[0], p[1]), 0.05, 0.05, y_fn(*p), y_fn(*p) + h, col, seg=6)
    for p, q in zip(P, P[1:] + P[:1]):
        a, b = np.array([p[0], y_fn(*p) + h - 0.05, p[1]]), np.array([q[0], y_fn(*q) + h - 0.05, q[1]])
        mid = (a + b) / 2 - np.array([0, 0.15, 0])
        m.beam(a, mid, 0.025, 0.025, col); m.beam(mid, b, 0.025, 0.025, col)


def plaque(m, x, y, z, yaw, col=None):
    """안내판: 기둥 둘 + 비스듬한 판."""
    col = col if col is not None else hexcol("#3d4a5a"); R = frame(x, z, yaw)
    for v in (-0.45, 0.45):
        px, pz = R(0, v); m.beam((px, y, pz), (px, y + 1.0, pz), 0.06, 0.06, hexcol("#5a5048"))
    a, b = R(0.05, -0.55), R(0.05, 0.55); c, d = R(-0.25, 0.55), R(-0.25, -0.55)
    m.quad((a[0], y + 0.9, a[1]), (b[0], y + 0.9, b[1]), (c[0], y + 1.35, c[1]), (d[0], y + 1.35, d[1]), col)
    a, b = R(0.0, -0.45), R(0.0, 0.45); c, d = R(-0.2, 0.45), R(-0.2, -0.45)
    m.quad((a[0], y + 0.96, a[1]), (b[0], y + 0.96, b[1]), (c[0], y + 1.28, c[1]), (d[0], y + 1.28, d[1]), hexcol("#e8e4d8"))


def stele(m, x, y, z, yaw, h=2.2, w=0.8, cap=True, col=None):
    """비석: 받침돌, 몸돌, 지붕돌."""
    col = col if col is not None else hexcol("#8d8a84")
    m.box((x, y, z), (w + 0.6, 0.4, 0.8), hexcol("#a7a197"), yaw=yaw)
    m.box((x, y + 0.4, z), (w, h, 0.28), col, yaw=yaw)
    if cap:
        m.box((x, y + 0.4 + h, z), (w + 0.4, 0.18, 0.6), shade(col, 0.15), yaw=yaw)
        hanok_roof(m, x, y + 0.6 + h, z, w * 0.6, 0.3, yaw=yaw, rise=0.3, oh=0.2, tile=shade(col, 0.2), tile2=shade(col, 0.25), under=col, ns=3, hip=True)


def mound(m, x, y, z, r, h, col=None):
    """봉분: 둥근 잔디 무덤."""
    col = col if col is not None else hexcol("#6f9a4f")
    for k in range(5):
        t0, t1 = k / 5, (k + 1) / 5
        r0, r1 = r * np.cos(t0 * np.pi / 2), r * np.cos(t1 * np.pi / 2)
        m.cyl((x, z), r0 + 1e-3, r1 + 1e-3, y + h * np.sin(t0 * np.pi / 2), y + h * np.sin(t1 * np.pi / 2), mix(col, BLACK, 0.04 * k), seg=14, cap=False)


def stroke_quads(m, a, b, w, z, col, seg=0.3):
    """깃발 글자 획: (x, y) a→b 를 폭 w 의 띠로 (깃발 물결을 따라가게 잘게 나눠요). z = 천에서 띄운 거리."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.hypot(*d); u = d / L; n = np.array([-u[1], u[0]]) * w / 2
    k = max(1, int(np.ceil(L / seg)))
    for i in range(k):
        p, q = a + d * i / k, a + d * (i + 1) / k
        for zz in (z, -z):
            m.quad((p[0] - n[0], p[1] - n[1], zz), (q[0] - n[0], q[1] - n[1], zz), (q[0] + n[0], q[1] + n[1], zz), (p[0] + n[0], p[1] + n[1], zz), col)


def sujagi(m, w=4.0, h=4.4):
    """어재연 장군 수(帥)자기: 누런 삼베 바탕에 검은 '帥' 자. 깃대 = 원점, 천은 +x."""
    cloth_flag(m, w, h, [hexcol("#e6d9b8")] * 6, cols=10)
    K = hexcol("#1c1c1e"); s = 0.065 * w; Z = 0.02
    X = lambda t: t * w; Y = lambda t: -t * h
    S = lambda x0, y0, x1, y1, ww=s: stroke_quads(m, (X(x0), Y(y0)), (X(x1), Y(y1)), ww, Z, K)
    S(0.28, 0.08, 0.2, 0.17, s * 0.8)                                               # 왼쪽 위 삐침
    S(0.2, 0.17, 0.2, 0.88)                                                         # 왼쪽 세로
    S(0.2, 0.2, 0.42, 0.2); S(0.42, 0.2, 0.42, 0.48); S(0.2, 0.48, 0.42, 0.48)      # 위 네모
    S(0.2, 0.53, 0.42, 0.53); S(0.42, 0.53, 0.42, 0.86); S(0.2, 0.86, 0.44, 0.86)   # 아래 네모
    S(0.53, 0.32, 0.53, 0.8); S(0.53, 0.32, 0.9, 0.32); S(0.9, 0.32, 0.9, 0.74); S(0.9, 0.74, 0.84, 0.69, s * 0.7)  # 巾
    S(0.715, 0.08, 0.715, 0.96)                                                     # 가운데 세로 (맨 위에 가로획을 더하면 '스승 사(師)'가 돼요: 帥 는 수건 건(巾) 위에 획이 없어요)


# ── 차이나타운 · 개항장 (사진 참고: 패루, 공화춘 건물, 청일조계지 계단 석등) ─────────────
LANTERN_R, GOLD = hexcol("#d8272b"), hexcol("#e0b23a")


def red_lantern(m, x, y, z, r=0.32, *, segments=10):
    """빨간 등롱: 둥근 몸, 위아래 금색 테, 아래 술. (x, y, z) = 매단 고리."""
    m.beam((x, y, z), (x, y - 0.18, z), 0.02, 0.02, hexcol("#2a2a2a"))
    m.cyl((x, z), r * 0.45, r * 0.5, y - 0.26, y - 0.18, GOLD, seg=8)
    sphere(m, x, y - 0.26 - r * 0.85, z, r, LANTERN_R, seg=segments, rings=segments // 2, sy=0.85)
    m.cyl((x, z), r * 0.5, r * 0.45, y - 0.26 - r * 1.7, y - 0.26 - r * 1.62, GOLD, seg=8)
    m.beam((x, y - 0.26 - r * 1.7, z), (x, y - 0.26 - r * 1.7 - 0.3, z), 0.06, 0.06, GOLD)


def _square(m, x, z, yaw, prof, col):
    """네모 단면을 차례로 이은 돌. prof = [(반 너비, 높이), ...]."""
    R = frame(x, z, yaw); rings = [[np.array([R(u * w, v * w)[0], h, R(u * w, v * w)[1]]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, h in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(4): m.quad(a[(k + 1) % 4], a[k], b[k], b[(k + 1) % 4], col)
    m.quad(*rings[-1][::-1], col)


def stone_lantern_cn(m, x, y, z, yaw=0.0, col=None):
    """중국식 석등(경계계단 사진): 잘록한 굽, 꽃을 새긴 네모 기둥, 창 뚫린 등집, 네 귀가 들린 지붕, 양파 꼴 꼭지."""
    col = col if col is not None else hexcol("#d3d0c7"); dk, mid = hexcol("#6d6a64"), shade(col, .12); R = frame(x, z, yaw)
    _square(m, x, z, yaw, [(.36, y), (.36, y + .14), (.25, y + .22), (.22, y + .3), (.29, y + .38), (.29, y + .44)], col)
    _square(m, x, z, yaw, [(.23, y + .44), (.22, y + 1.12)], col); _square(m, x, z, yaw, [(.22, y + 1.12), (.3, y + 1.2), (.3, y + 1.28), (.2, y + 1.3)], col)
    _square(m, x, z, yaw, [(.22, y + 1.3), (.22, y + 1.68)], mid)
    for a in range(4):                                                                 # 면마다: 새김 판과 꽃, 등집 창
        ca, sa = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); f = lambda d, v, h: np.array([R(d * ca - v * sa, d * sa + v * ca)[0], y + h, R(d * ca - v * sa, d * sa + v * ca)[1]])
        for q, c in (([f(.245, -.15, .56), f(.245, .15, .56), f(.24, .15, 1.0), f(.24, -.15, 1.0)], mid), ([f(.24, -.1, 1.38), f(.24, .1, 1.38), f(.24, .1, 1.62), f(.24, -.1, 1.62)], dk)): m.quad(*q, c); m.quad(*q[::-1], c)
        for t in range(5): b = t * 1.2566; sphere(m, *f(.25, .075 * math.cos(b), .78 + .075 * math.sin(b)), .045, col, seg=6, rings=4)
    E = []                                                                             # 오목한 네 귀 지붕
    for a in range(4):
        for t in range(4):
            u, v = [(-1 + t / 2, -1), (1, -1 + t / 2), (1 - t / 2, 1), (-1, 1 - t / 2)][a]; E.append((u, v, (abs(u) * abs(v)) ** 4))
    ring = lambda w, h, lift: [np.array([R(u * w * (1 + .06 * c), v * w * (1 + .06 * c))[0], y + h + lift * c, R(u * w * (1 + .06 * c), v * w * (1 + .06 * c))[1]]) for u, v, c in E]
    rs = [ring(.2, 1.66, 0), ring(.46, 1.7, .13), ring(.47, 1.78, .16), ring(.27, 1.92, .05), ring(.12, 2.12, 0)]
    for a, b in zip(rs, rs[1:]):
        for i in range(16): m.quad(a[(i + 1) % 16], a[i], b[i], b[(i + 1) % 16], col)
    lathe(m, x, z, [(.15, y + 2.1), (.15, y + 2.15), (.07, y + 2.2), (.13, y + 2.3), (.11, y + 2.4), (.015, y + 2.52)], col, seg=10)


def stone_lantern_jp(m, x, y, z, yaw=0.0, col=None):
    """일본식 석등(가스가 형): 연꽃 굽 두 단, 둥근 기둥과 가락지, 육각 등집, 끝이 말린 육각 지붕과 보주."""
    col = col if col is not None else hexcol("#d8d5cc"); dk = hexcol("#6d6a64")
    lathe(m, x, z, [(.4, y), (.4, y + .12), (.34, y + .16), (.3, y + .26), (.2, y + .3)], col, seg=12)
    lathe(m, x, z, [(.15, y + .3), (.145, y + .66), (.19, y + .69), (.19, y + .76), (.145, y + .79), (.15, y + 1.14)], col, seg=12)
    lathe(m, x, z, [(.16, y + 1.12), (.3, y + 1.2), (.36, y + 1.28), (.36, y + 1.34), (.22, y + 1.36)], col, seg=12)
    for k in range(8): a = k * np.pi / 4; sphere(m, x + .27 * np.cos(a), y + 1.22, z + .27 * np.sin(a), .085, shade(col, .06), seg=6, rings=4)
    m.cyl((x, z), .22, .22, y + 1.36, y + 1.7, col, seg=6, cap=False)
    for k in range(6):
        a = k * np.pi / 3 + np.pi / 6
        if k % 2 == 0: m.box((x + .19 * np.cos(a), y + 1.42, z + .19 * np.sin(a)), (.03, .22, .14), dk, yaw=-a)
    lathe(m, x, z, [(.22, y + 1.68), (.48, y + 1.73), (.5, y + 1.83), (.3, y + 1.9), (.13, y + 2.04)], col, seg=6)
    for k in range(6): a = k * np.pi / 3; sphere(m, x + .49 * np.cos(a), y + 1.86, z + .49 * np.sin(a), .06, col, seg=6, rings=4)
    lathe(m, x, z, [(.14, y + 2.02), (.16, y + 2.08), (.07, y + 2.13), (.14, y + 2.24), (.12, y + 2.34), (.015, y + 2.48)], col, seg=10)


def stone_lion(m, x, y, z, yaw, col=None):
    """돌사자: 받침돌 위에 앉은 사자 (갈기·앞발·공)."""
    col = col if col is not None else hexcol("#cfcac0"); R = frame(x, z, yaw)
    def P(u, v, h): px, pz = R(u, v); return (px, y + h, pz)
    m.box((x, y, z), (1.1, 0.8, 0.8), hexcol("#a9a49a"), yaw=yaw)
    ellipsoid(m, P(-0.1, 0, 1.15), (0.42, 0.38, 0.3), yaw, col, n=10, k=6)
    sphere(m, *P(0.22, 0, 1.65), 0.3, col, seg=10, rings=5)                                  # 머리
    for k in range(10):
        a = 2 * np.pi * k / 10; sphere(m, *P(0.12, 0.27 * np.cos(a), 1.65 + 0.27 * np.sin(a)), 0.1, shade(col, 0.08), seg=6, rings=3)   # 갈기
    for v in (-0.15, 0.15):
        tube(m, [P(0.2, v, 0.8), P(0.25, v, 1.25)], [0.08, 0.08], col, n=6)
        sphere(m, *P(0.38, v * 0.6, 1.7), 0.05, hexcol("#3a3a3a"), seg=5, rings=2)
    sphere(m, *P(0.42, 0, 1.55), 0.09, shade(col, 0.1), seg=6, rings=3)                    # 코·입
    sphere(m, *P(0.32, 0.25, 0.92), 0.13, col, seg=8, rings=4)                              # 공


# ── 글자 간판 · 자동차 (인천역 앞길) ─────────────────────────────────────
# 한글 글자를 굵은 막대로 세워요. 글자 칸은 (0,0)~(1,1), 위가 y. 앞면은 +z 쪽, depth 만큼 두께.
_GLYPHS = {
    "문": [(0.26, 0.98, 0.74, 0.98), (0.26, 0.66, 0.74, 0.66), (0.26, 0.98, 0.26, 0.66), (0.74, 0.98, 0.74, 0.66), (0.04, 0.48, 0.96, 0.48), (0.5, 0.48, 0.5, 0.3), (0.2, 0.26, 0.2, 0.04), (0.2, 0.04, 0.84, 0.04)],
    "학": [(0.28, 1.0, 0.28, 0.94), (0.06, 0.88, 0.5, 0.88), ("o", 0.28, 0.6, 0.16), (0.72, 0.99, 0.72, 0.4), (0.72, 0.7, 0.92, 0.7), (0.14, 0.28, 0.8, 0.28), (0.8, 0.28, 0.8, 0.0)],
    "산": [(0.3, 0.98, 0.08, 0.52), (0.25, 0.84, 0.52, 0.52), (0.72, 0.99, 0.72, 0.36), (0.72, 0.68, 0.92, 0.68), (0.18, 0.3, 0.18, 0.05), (0.18, 0.05, 0.86, 0.05)],
    "인": [("o", 0.3, 0.68, 0.2), (0.72, 0.97, 0.72, 0.36), (0.18, 0.32, 0.18, 0.05), (0.18, 0.05, 0.86, 0.05)],
    "천": [(0.3, 0.99, 0.3, 0.91), (0.08, 0.88, 0.52, 0.88), (0.3, 0.86, 0.08, 0.45), (0.28, 0.72, 0.52, 0.47),
           (0.76, 0.99, 0.76, 0.36), (0.56, 0.67, 0.76, 0.67), (0.18, 0.32, 0.18, 0.05), (0.18, 0.05, 0.86, 0.05)],
    "역": [("o", 0.3, 0.7, 0.2), (0.76, 0.99, 0.76, 0.4), (0.56, 0.82, 0.76, 0.82), (0.56, 0.6, 0.76, 0.6),
           (0.14, 0.3, 0.82, 0.3), (0.82, 0.3, 0.82, 0.0)],
    "어": [("o", 0.3, 0.5, 0.22), (0.80, 0.99, 0.80, 0.02), (0.58, 0.5, 0.80, 0.5)],
    "린": [(0.08, 0.95, 0.52, 0.95), (0.52, 0.95, 0.52, 0.76), (0.10, 0.76, 0.52, 0.76), (0.10, 0.76, 0.10, 0.54), (0.10, 0.54, 0.56, 0.54), (0.80, 0.99, 0.80, 0.36), (0.2, 0.32, 0.2, 0.05), (0.2, 0.05, 0.88, 0.05)],
    "이": [("o", 0.32, 0.5, 0.24), (0.82, 0.99, 0.82, 0.02)],
    "보": [(0.24, 0.96, 0.24, 0.48), (0.76, 0.96, 0.76, 0.48), (0.24, 0.72, 0.76, 0.72), (0.24, 0.48, 0.76, 0.48), (0.5, 0.48, 0.5, 0.12), (0.04, 0.1, 0.96, 0.1)],
    "호": [(0.38, 0.99, 0.62, 0.99), (0.18, 0.83, 0.82, 0.83), ("o", 0.5, 0.54, 0.17), (0.5, 0.34, 0.5, 0.12), (0.04, 0.1, 0.96, 0.1)],
}


def hangul_text(m, text, size, col, stroke=0.13, depth=0.18, gap=0.18):
    """한글 글자 줄(_GLYPHS 에 있는 글자만). 왼쪽 아래 = 원점, 글자는 +x 로 늘어서요."""
    w = stroke * size
    for n, ch in enumerate(text):
        ox = n * size * (1 + gap)
        for s in _GLYPHS[ch]:
            if s[0] == "o":                                                         # ㅇ: 동그라미
                _, cx, cy, r = s; k = 14
                for j in range(k):
                    a0, a1 = 2 * np.pi * j / k, 2 * np.pi * (j + 1) / k
                    m.beam((ox + (cx + r * np.cos(a0)) * size, (cy + r * np.sin(a0) * 1.05) * size, 0),
                           (ox + (cx + r * np.cos(a1)) * size, (cy + r * np.sin(a1) * 1.05) * size, 0), depth, w, col)
            else:
                x0, y0, x1, y1 = s; d = np.array([x1 - x0, y1 - y0]); d /= np.linalg.norm(d)
                e = d * stroke * 0.5                                                 # 획 끝을 반 획만큼 늘려 이음매를 메워요
                m.beam((ox + (x0 - e[0]) * size, (y0 - e[1]) * size, 0), (ox + (x1 + e[0]) * size, (y1 + e[1]) * size, 0), depth, w, col)
    return len(text) * size * (1 + gap) - gap * size


_CAR = {  # 옆모습: (x, 어깨 높이, 반폭) · 창 아랫선(뒤, 앞) · 지붕(뒤, 앞, 높이)
    "sedan": dict(body=[(-2.33, .80, .70), (-2.27, .93, .80), (-2.08, 1.0, .87), (-1.62, 1.01, .90), (-.4, .965, .91), (.95, .94, .905), (1.5, .89, .895), (1.95, .80, .865), (2.2, .70, .80), (2.31, .58, .70)],
                  cab=(-1.72, 1.12), roof=(-1.0, .22, 1.45)),
    "suv": dict(body=[(-2.28, .86, .74), (-2.24, 1.02, .83), (-2.1, 1.07, .89), (-1.6, 1.075, .92), (-.4, 1.05, .93), (.95, 1.03, .925), (1.5, 1.0, .915), (1.95, .93, .885), (2.18, .82, .83), (2.28, .64, .74)],
                cab=(-2.16, 1.16), roof=(-1.85, .36, 1.68)),
}


def _modern_car(m, kind, col):
    """승용차·SUV: 어깨가 둥근 몸통을 단면으로 이어 만들고, 기울어진 창·기둥·등·바퀴살·손잡이·거울을 얹어요(앞 = +x)."""
    S = _CAR["suv" if kind == "suv" else "sedan"]; GL, LT, TL, BK, MT = map(hexcol, ("#26343f", "#eef1ee", "#b3231f", "#1a1b1e", "#b9bdc3")); xs = np.array([b[0] for b in S["body"]])
    belt = lambda x: float(np.interp(x, xs, [b[1] for b in S["body"]])); half = lambda x: float(np.interp(x, xs, [b[2] for b in S["body"]])); lo = lambda x: .23 + .1 * max(0., (abs(x) - 1.9) / .4)
    st = sorted(set(xs.tolist() + [-1.2, .3]))
    def ring(x):
        h, w, b = belt(x), half(x), lo(x); H = [(0., h + .025), (.55 * w, h + .018), (.84 * w, h - .006), (.94 * w, h - .05), (.985 * w, h - .15), (w, .60 * h + .02), (.985 * w, .42), (.94 * w, b + .05), (.84 * w, b), (0., b)]
        return [np.array([x, y, z]) for z, y in H] + [np.array([x, y, -z]) for z, y in H[-2:0:-1]]
    R = [ring(x) for x in st]; n = len(R[0])
    for A, B in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; m.quad(A[i], A[j], B[j], B[i], BK if i in (7, 8, 9, 10) else col)
    for A, f in ((R[0], -1), (R[-1], 1)):
        c = sum(A) / n
        for i in range(n): j = (i + 1) % n; m.tri(*((c, A[j], A[i]) if f < 0 else (c, A[i], A[j])), col)
    def skin(x, v, s, off=.012):                                                            # 몸통 겉면 위의 점: 단면 x, 둘레 v(0=가운데 위, 4.5=어깨 아래)
        A = ring(x); i = int(v); q = A[i] + (A[i + 1] - A[i]) * (v - i); e_ = max(.006, off * 1.6); return np.array([q[0] + (e_ if x > 2 else -e_ if x < -1.9 else 0), q[1] + off * (.6 if v < 4 else .1), (q[2] + off * 1.5) * s])
    def patch(X, V, s, c):
        X = sorted(set(X) | {float(x) for x in st if min(X) < x < max(X)}); V = sorted(set(V) | {float(v) for v in range(10) if min(V) < v < max(V)})      # 몸통이 꺾이는 마디마다 나눠 겉면에 붙여요
        for x0, x1 in zip(X, X[1:]):
            for v0, v1 in zip(V, V[1:]): q = [skin(x0, v0, s), skin(x0, v1, s), skin(x1, v1, s), skin(x1, v0, s)]; m.quad(*(q if s > 0 else q[::-1]), c)
    # 지붕칸: 어깨에서 안으로 기울어 올라가는 몸통색 껍데기 위에 유리를 덧대요
    (b0, b1), (r0, r1, top) = S["cab"], S["roof"]; wb, wt = half(0) * .86, half(0) * .655
    def P(x, t, s): return np.array([x, belt(x) * (1 - t) + top * t - (.03 * t if abs(s) == 1 else 0), s * (wb + (wt - wb) * t ** 1.25)])
    ex = lambda t: (b0 + (r0 - b0) * t ** .8, b1 + (r1 - b1) * t ** .92); T = (0., .34, .68, .9, 1.)
    for t0, t1 in zip(T, T[1:]):
        (a0, c0), (a1, c1) = ex(t0), ex(t1)
        for s in (-1, 1):
            for k in range(5):
                f0, f1 = k / 5, (k + 1) / 5; q = [P(a0 + (c0 - a0) * f0, t0, s), P(a0 + (c0 - a0) * f1, t0, s), P(a1 + (c1 - a1) * f1, t1, s), P(a1 + (c1 - a1) * f0, t1, s)]; m.quad(*(q if s > 0 else q[::-1]), col)
        for x0, x1, s in ((c0, c1, 1), (a0, a1, -1)): q = [P(x0, t0, 1), P(x0, t0, -1), P(x1, t1, -1), P(x1, t1, 1)]; m.quad(*(q if s > 0 else q[::-1]), col)
    zz = (-1, -.6, 0, .6, 1); cr = lambda x, z: np.array([x, top - (.03 if abs(z) == 1 else 0) + .03 * (1 - z * z) + .018 * (1 - z * z) * (1 - ((x - (r0 + r1) / 2) / ((r1 - r0) / 2)) ** 2), z * wt]); X = np.linspace(r0, r1, 5)
    for x0, x1 in zip(X, X[1:]):
        for z0, z1 in zip(zz, zz[1:]): m.quad(cr(x0, z1), cr(x1, z1), cr(x1, z0), cr(x0, z0), col)
    for x, s in ((r1, 1), (r0, -1)):                                                        # 지붕 앞뒤 끝: 곧은 창틀과 볼록한 지붕 사이를 메워요
        for z0, z1 in zip(zz[1:], zz[2:]): m.tri(*((cr(x, -1), cr(x, z1), cr(x, z0)) if s < 0 else (cr(x, -1), cr(x, z0), cr(x, z1))), col)
    g0, g1 = .06, .93
    def knot(v, K): i = min(max(int(np.searchsorted(K, v, "right")) - 1, 0), len(K) - 2); return K[i], K[i + 1], (v - K[i]) / (K[i + 1] - K[i])
    def shell(f, t, s):                                                                      # 실제로 그린 면 위의 점: 유리가 곡면 밑으로 파묻혀 조각나지 않게 해요
        t0, t1, u = knot(t, T); f0, f1, w = knot(f, (0, .2, .4, .6, .8, 1.)); g = lambda f_, t_: P(ex(t_)[0] + (ex(t_)[1] - ex(t_)[0]) * f_, t_, s)
        return (g(f0, t0) * (1 - w) + g(f1, t0) * w) * (1 - u) + (g(f0, t1) * (1 - w) + g(f1, t1) * w) * u
    tr = [g0, .34, .68, .9, g1]
    for s in (-1, 1):                                                                       # 옆 창: 앞문·뒷문·쪽창 (사이는 기둥)
        (a0, c0), (a1, c1) = ex(g0), ex(g1); cuts = ((.045, .30), (.325, .60), (.625, .955)) if kind != "suv" else ((.03, .24), (.265, .58), (.605, .955))
        for f0, f1 in cuts:
            fs = [f0] + [f for f in (.2, .4, .6, .8) if f0 + .02 < f < f1 - .02] + [f1]; rows = [[shell(f, t, s) + (0, .002, s * .012) for f in fs] for t in tr]
            for A, B in zip(rows, rows[1:]):
                for k in range(len(fs) - 1): q = [A[k], A[k + 1], B[k + 1], B[k]]; m.quad(*(q if s > 0 else q[::-1]), GL)
        m.beam(P(a0 + .06, .03, s) + (0, 0, s * .012), P(c0 - .05, .03, s) + (0, 0, s * .012), .014, .02, MT)
        for x, lean in ((.98, -.14), (-.12, 0), (-1.12, .16)):                              # 문 틈
            L_ = [skin(x + lean * max(0, v - 5.5), v, s, .003) for v in (2.6, 3.2, 4, 4.6, 5, 5.6, 6.2, 7)]
            for p, q in zip(L_, L_[1:]): m.beam(p, q, .014, .012, shade(col, .6))
        for x in (-.2, -1.12): m.box((x, belt(x) - .17, s * (half(x) * .985 + .008)), (.17, .028, .02), shade(col, .12))
        m.box((.98, belt(.98) + .05, s * (wb + .09)), (.11, .12, .17), col); m.beam((-1.0, .30, s * .9), (1.0, .30, s * .9), .03, .07, BK)
        xf, xr = xs[-1], xs[0]
        patch((1.90, 2.0, 2.2, xf), (3.45, 4, 4.55), s, LT); patch((1.84, 1.90), (3.45, 4, 4.45), s, shade(LT, .45)); patch((2.24, xf), (2.35, 3, 3.45), s, LT)     # 앞등: 모서리를 얇게 감싸요
        z0, z1 = .46, half(xf) * .95; y0, y1 = belt(xf) - .17, belt(xf) - .055; q = [np.array([xf + .022, y, s * z]) for y, z in ((y0, z0 + .05), (y0, z1), (y1, z1 - .02), (y1, z0))]; m.quad(*(q if s > 0 else q[::-1]), LT)
        patch((xr, -2.27, -2.14, -2.06), (3.3, 4, 4.14), s, TL); patch((-2.06, -2.03), (3.3, 4, 4.12), s, shade(TL, .55)); z0, z1 = .46, half(xr) * .97; y0, y1 = belt(xr) - .175, belt(xr) - .075      # 뒷등: 모서리를 가늘게 감싼 띠
        for a_, b_, c_, d_ in ((z0 + .03, z0 + .13, .018, hexcol("#e9e4da")), (z0 + .16, z1 - .05, .03, tint(TL, .28))): q = [np.array([xr - .042, y, s * z]) for y, z in ((y0 + .02, a_), (y0 + .02, b_), (y0 + .02 + c_ + .025, b_), (y0 + .02 + c_ + .025, a_))]; m.quad(*(q if s < 0 else q[::-1]), d_)      # 후진등과 밝은 속띠
        q = [np.array([xr - .024, y, s * z]) for y, z in ((y0, z0), (y0, z1), (y1, z1 - .02), (y1, z0))]; m.quad(*(q if s < 0 else q[::-1]), TL)
    for x, s in ((1, 1), (0, -1)):                                                           # 앞유리와 뒷유리
        rows = [[shell(x, t, z) * (1, 1, .9) + (s * .012, .01, 0) for z in (1, -1)] for t in (g0 + .02, .34, .68, .9, .915)]
        for A, B in zip(rows, rows[1:]): q = [A[0], A[1], B[1], B[0]]; m.quad(*(q if s > 0 else q[::-1]), GL)
    xf, xr = xs[-1], xs[0]
    m.box((xf - .02, .40, 0), (.07, .15, 1.0), BK); m.box((xf + .02, .42, 0), (.03, .11, .50), hexcol("#f3f3ee"))
    m.box((xr + .02, .36, 0), (.07, .12, 1.1), BK); m.box((xr - .005, .62, 0), (.03, .11, .50), hexcol("#f3f3ee")); m.box((xr + .03, .77 if kind != "suv" else .83, 0), (.03, .03, .8), shade(TL, .25))
    if kind == "taxi": m.box(((r0 + r1) / 2, top + .02, 0), (.3, .13, .62), hexcol("#f4f1e0"), top=hexcol("#f0a83a"))
    for u in (1.43, -1.42):                                                                  # 바퀴집과 바퀴: 다섯 갈래 휠
        for s in (-1, 1):
            r, w = .335, half(u); z = s * (w + .004); A = [np.array([u + .42 * np.cos(a), .335 + .42 * np.sin(a), z]) for a in np.linspace(-.1, np.pi + .1, 12)]; c = np.array([u, .30, z])
            for p, q in zip(A, A[1:]): m.tri(*((c, p, q) if s > 0 else (c, q, p)), BK)
            o = s * (w + .016); tube(m, [np.array([u, r, o - s * .2]), np.array([u, r, o - s * .02]), np.array([u, r, o])], [r, r, r * .93], hexcol("#222326"), n=16)
            D = [np.array([u + r * .66 * np.cos(a), r + r * .66 * np.sin(a), o + s * .003]) for a in np.arange(16) * np.pi / 8]; c = np.array([u, r, o + s * .003])
            for i in range(16): m.tri(*((c, D[i], D[(i + 1) % 16]) if s > 0 else (c, D[(i + 1) % 16], D[i])), hexcol("#3a3c40"))
            for k in range(5): a = k * 1.2566 + .3; m.beam((u, r, o + s * .012), (u + r * .64 * np.cos(a), r + r * .64 * np.sin(a), o + s * .012), .05, .014, hexcol("#c3c7cc"))
            for i in range(16): a0, a1 = i * np.pi / 8, (i + 1) * np.pi / 8; m.beam((u + r * .66 * np.cos(a0), r + r * .66 * np.sin(a0), o + s * .01), (u + r * .66 * np.cos(a1), r + r * .66 * np.sin(a1), o + s * .01), .018, .022, hexcol("#c3c7cc"))


def plainly(f):
    """만든 물건의 색에 "무늬 없음"(116)이라고 적어 둬요: 흰 차 지붕에 돌판 줄눈이 그려지지 않게"""
    def g(m, *a, **k):
        from glbkit import tagged, tags_of
        n = len(m.c); r = f(m, *a, **k); C_ = np.asarray([v[:3] for v in m.c[n:]], float)
        if len(C_): T_ = tags_of(C_); m.c[n:] = [tagged(c, 116) if t == 255 else v for c, t, v in zip(C_, T_, m.c[n:])]
        return r
    return g
@plainly
def car(m, kind="sedan", col=None):
    """자동차(앞 = +x, 바닥 = 0). kind: sedan(승용차) · suv · taxi(지붕 표시등) · bus(시내버스) · school(어린이 버스)."""
    WH, GL, LT, TL = hexcol("#1d1e21"), hexcol("#36495a"), hexcol("#f4f1e0"), hexcol("#c22a24")
    if kind == "school": return _bus(m, col if col is not None else hexcol("#f2c230"), L=6.9, W=2.05, H=2.62, school=True)
    if kind != "bus": return _modern_car(m, kind, col if col is not None else hexcol("#c9ccd0"))
    return _bus(m, col if col is not None else hexcol("#2f8fd0"))


def _bus(m, col, L=11.0, W=2.5, H=3.12, school=False):
    """시내버스(저상) · 어린이 버스(school): 바퀴 자리를 둥글게 도려낸 옆판, 창 기둥, 앞·가운데 문(오른쪽 = +z), 굽은 앞유리, 행선판, 거울, 지붕 에어컨"""
    GL, FR, DK, WHT = hexcol("#2d3f4e"), hexcol("#17191c"), hexcol("#1c1e21"), hexcol("#eef0ef"); k = H / 3.12; r = 0.48 * k; R_ = r + 0.13; y0, yb, yw, yt = 0.30 * k, 1.20 * k, 2.42 * k, 2.80 * k; X0, X1 = -L / 2, L / 2; low = shade(col, 0.18); wx = (L * 0.29, -L * 0.27); fc = X1 - 0.24
    Q = lambda s, z, x0, x1, a, b, c: m.quad(*[(x, y, s * z) for x, y in ((x0, a), (x1, a), (x1, b), (x0, b))][::s], c)
    for s in (-1, 1):
        z = W / 2; cut = sorted([(w - R_, w + R_) for w in wx]); x = X0 + 0.10
        for a, b in cut + [(fc, fc)]:
            Q(s, z, x, a, y0, yb, col); Q(s, z + 0.004, x, a, y0, y0 + 0.16, low); x = b
        for w in wx:                                                                 # 바퀴 자리
            n = 12; P = [(w + R_ * np.cos(np.pi * t / n), r + R_ * np.sin(np.pi * t / n)) for t in range(n + 1)]
            for (xa, ya), (xb, yb_) in zip(P, P[1:]):
                m.quad(*[(x_, y_, s * z) for x_, y_ in ((xb, yb_), (xa, ya), (xa, yb), (xb, yb))][::s], col); m.quad((xa, ya, s * z), (xb, yb_, s * z), (xb, yb_, s * (z - 0.42)), (xa, ya, s * (z - 0.42)), DK)
                m.quad(*[(x_, y_, s * (z + 0.012)) for x_, y_ in ((xa, ya), (xb, yb_), (w + (xb - w) * 1.07, r + (yb_ - r) * 1.07), (w + (xa - w) * 1.07, r + (ya - r) * 1.07))][::-s], FR)
            for e in (-1, 1): m.quad((w + e * R_, y0, s * z), (w + e * R_, r, s * z), (w + e * R_, r, s * (z - 0.42)), (w + e * R_, y0, s * (z - 0.42)), DK)
            Q(s, z - 0.42, w - R_, w + R_, y0, r + R_, DK); zc = s * (z - 0.17)
            tube(m, [np.array([w, r, zc - 0.13]), np.array([w, r, zc + 0.13])], [r, r], hexcol("#232427"), n=18); zf = zc + s * 0.13
            for ra, rb, c_, o in ((0.0, r * 0.62, hexcol("#b9bdc2"), 0.012), (0.0, r * 0.30, hexcol("#6f757b"), 0.03)):
                for t in range(14): a0, a1 = 2 * np.pi * t / 14, 2 * np.pi * (t + 1) / 14; m.tri(*[(w, r, zf + s * o), (w + rb * np.cos(a0), r + rb * np.sin(a0), zf + s * o * 0.6), (w + rb * np.cos(a1), r + rb * np.sin(a1), zf + s * o * 0.6)][::s], c_)
        Q(s, z + 0.005, X0 + 0.10, fc, yb - 0.17, yb - 0.09, hexcol("#2a2c2f") if school else WHT)            # 띠
        Q(s, z - 0.03, X0 + 0.10, fc, yb, yw, GL); n = max(4, int(round((L - 1.2) / 1.35))); xs = np.linspace(X0 + 0.42, fc - 0.55, n + 1)
        for x in xs: Q(s, z + 0.002, x - 0.045, x + 0.045, yb, yw, FR if not school else col)
        Q(s, z + 0.002, X0 + 0.10, X0 + 0.42, yb, yw, col); Q(s, z + 0.002, X0 + 0.10, fc, yb, yb + 0.05, FR); Q(s, z + 0.002, X0 + 0.10, fc, yw - 0.06, yw, FR)
        for a, b in zip(xs[:-1], xs[1:]): Q(s, z - 0.02, a, b, yw - 0.42 * k, yw - 0.39 * k, FR)                                       # 여닫는 윗창
        Q(s, z, X0 + 0.10, fc, yw, yt, col if school else WHT); m.quad(*[(X0 + 0.10, yt, s * z), (fc, yt, s * z), (fc, H, s * (z - 0.26)), (X0 + 0.10, H, s * (z - 0.26))][::s], col if school else hexcol("#e3e6e6"))
        if s > 0:                                                                    # 문: 앞문, (시내버스만) 가운데 문
            for a, b in ((fc - 1.12 * k, fc - 0.06),) + (() if school else ((-0.72, 0.56),)):
                Q(s, z + 0.014, a, b, y0 + 0.06, yw + 0.06, FR); h_ = (a + b) / 2
                for u, v in ((a + 0.06, h_ - 0.025), (h_ + 0.025, b - 0.06)): Q(s, z + 0.022, u, v, y0 + 0.16, yw - 0.02, hexcol("#5d7483")); Q(s, z + 0.05, u + 0.02, u + 0.05, y0 + 0.75, y0 + 1.35, hexcol("#d9b23a"))
            if not school: Q(s, z + 0.012, fc - 2.9, fc - 1.4, yw + 0.06, yt - 0.05, FR); [Q(s, z + 0.018, fc - 2.8 + e, fc - 2.8 + e + 0.12 + 0.05 * (q % 3), yw + 0.12, yt - 0.11, hexcol("#f0a83a")) for q, e in enumerate(np.arange(0, 1.2, 0.2))]
    m.quad((X0 + 0.10, H, W / 2 - 0.26), (fc, H, W / 2 - 0.26), (fc, H, -W / 2 + 0.26), (X0 + 0.10, H, -W / 2 + 0.26), col if school else hexcol("#eceeee"))
    m.quad((X0 + 0.1, y0, -W / 2), (fc, y0, -W / 2), (fc, y0, W / 2), (X0 + 0.1, y0, W / 2), DK)
    # 앞: 가운데 판과 비스듬한 모서리 두 장(굽은 앞유리처럼)
    F = [(fc, -W / 2), (X1, -W / 2 + 0.42), (X1, W / 2 - 0.42), (fc, W / 2)]; B = [(X0 + 0.10, W / 2), (X0, W / 2 - 0.16), (X0, -W / 2 + 0.16), (X0 + 0.10, -W / 2)]
    def face(P, a, b, c, o=0.0):
        for (xa, za), (xb, zb) in zip(P[:-1], P[1:]):
            e = np.array([zb - za, -(xb - xa)]); e = e / (np.linalg.norm(e) + 1e-9) * o; m.quad((xb + e[0], a, zb + e[1]), (xa + e[0], a, za + e[1]), (xa + e[0], b, za + e[1]), (xb + e[0], b, zb + e[1]), c)
    ys = 1.02 * k; face(F, y0, ys, col); face(F, y0, y0 + 0.24, low, 0.02); face(F, ys, yw + 0.02, GL); face(F, ys, ys + 0.07, FR, 0.006); face(F, yw + 0.02, yt, FR if not school else col); face(B, y0, yt, col); face(B, y0, y0 + 0.24, low, 0.02); face(B, yb - 0.17, yb - 0.09, hexcol("#2a2c2f") if school else WHT, 0.005); face(F, yb - 0.17 - 0.1, yb - 0.09 - 0.1, hexcol("#2a2c2f") if school else WHT, 0.005)
    for P, x_ in ((F, fc), (B, X0 + 0.10)):                                                                # 앞뒤 지붕 모서리
        for (xa, za), (xb, zb) in zip(P[:-1], P[1:]): g = lambda x, z: (x - np.sign(x) * 0.16, H, z * (W / 2 - 0.26) / (W / 2)); m.quad((xb, yt, zb), (xa, yt, za), g(xa, za), g(xb, zb), col if school else hexcol("#e3e6e6"))
        for (xa, za), (xb, zb) in zip(P[:-1], P[1:]): m.tri((x_, H, 0), g(xa, za), g(xb, zb), col if school else hexcol("#eceeee"))
    for s in (-1, 1):
        for y_, w_, c_ in ((0.62 * k, 0.34, hexcol("#f6f3e6")), (0.42 * k, 0.24, hexcol("#f0a83a"))): m.box((X1 + 0.008, y_, s * (W / 2 - 0.62)), (0.03, 0.15 * k, w_), c_)
        m.box((X0 - 0.008, 0.62 * k, s * (W / 2 - 0.34)), (0.03, 0.42 * k, 0.17), hexcol("#c22a24")); m.box((X0 - 0.010, 0.62 * k, s * (W / 2 - 0.56)), (0.03, 0.18 * k, 0.16), hexcol("#f0a83a")); m.box((X0 - 0.010, 0.84 * k, s * (W / 2 - 0.56)), (0.03, 0.18 * k, 0.16), hexcol("#f1efe8"))
        m.beam((fc + 0.10, yt - 0.10, s * (W / 2 - 0.10)), (X1 + 0.30, yt - 0.22, s * (W / 2 + 0.16)), 0.05, 0.05, FR); m.box((X1 + 0.30, yt - 0.80 * k, s * (W / 2 + 0.17)), (0.09, 0.55 * k, 0.24), FR); m.box((X1 + 0.252, yt - 0.76 * k, s * (W / 2 + 0.17)), (0.01, 0.46 * k, 0.19), hexcol("#a9bcc8"))
        a, b = (0.12, 0.92) if s > 0 else (-0.92, -0.12); m.beam((X1 + 0.03, ys + 0.10, a * 0.9), (X1 + 0.03, ys + 0.62 * k, b * 0.75), 0.025, 0.025, FR)                          # 창닦개
    m.box((X1 + 0.012, 0.36 * k, 0), (0.02, 0.17 * k, 0.52), hexcol("#f4f4ee")); m.box((X0 - 0.012, 0.50 * k, 0), (0.02, 0.17 * k, 0.52), hexcol("#f4f4ee")); m.box((X0 - 0.006, 1.42 * k, 0), (0.03, 0.88 * k, W - 0.75), GL)
    for q in range(5): m.box((X0 - 0.012, (0.78 + 0.075 * q) * k, 0), (0.02, 0.035, W - 1.5), DK)
    if school:
        for x_, yw_ in ((X1 + 0.02, np.pi / 2), (X0 - 0.02, -np.pi / 2)):
            m.box((x_, yt - 0.33 * k, 0), (0.03, 0.30 * k, W - 0.72), hexcol("#fbfaf4")); t_ = Mesh(); w_ = hangul_text(t_, "어린이보호", 0.21 * k, hexcol("#1d1e21"), stroke=0.028, depth=0.02, gap=0.05); place(m, t_, x_ + np.sign(x_) * 0.018, yt - 0.285 * k, -np.sign(x_) * -w_ / 2, yaw=yw_)
            for s in (-1, 1): m.box((x_ - np.sign(x_) * 0.10, yt + 0.10, s * (W / 2 - 0.44)), (0.12, 0.14, 0.24), hexcol("#d8342b") if s > 0 else hexcol("#f0a83a"))
    else:
        m.box((X1 + 0.010, yw + 0.09, 0), (0.02, yt - yw - 0.16, W - 1.05), hexcol("#0f1012")); [m.box((X1 + 0.022, yw + 0.14, e), (0.01, yt - yw - 0.26, 0.09 + 0.05 * (q % 3)), hexcol("#f0a83a")) for q, e in enumerate(np.arange(-0.58, 0.6, 0.19))]
        m.box((X0 + 2.3, H - 0.01, 0), (2.6, 0.24, W - 0.9), hexcol("#dfe3e3"), top=hexcol("#cfd4d4")); m.box((1.4, H - 0.01, 0), (3.2, 0.17, W - 0.8), hexcol("#e6e9e9"), top=hexcol("#d6dada"))


# ── 풀 포기 · 들꽃 (걸음을 막지 않게 키를 0.28 m 아래로) ─────────────────────
def tuft(m, x, y, z, rnd, col, h=0.26, n=4):
    """풀 포기: 가는 잎 n 장이 바깥으로 살짝 벌어져요. 아래는 그늘색."""
    dark = shade(col, 0.3)
    for k in range(n):
        a = rnd.u(0, 2 * np.pi); lean = rnd.u(0.05, 0.14); w = 0.035; hh = h * rnd.u(0.7, 1.0)
        bx, bz = x + np.cos(a) * 0.04, z + np.sin(a) * 0.04; px, pz = -np.sin(a) * w, np.cos(a) * w
        tip = (bx + np.cos(a) * lean, y + hh, bz + np.sin(a) * lean)
        m.tri((bx - px, y, bz - pz), (bx + px, y, bz + pz), tip, mix(dark, col, rnd.u(0.6, 1.0)))


def wildflower(m, x, y, z, rnd, col, n=3):
    """들꽃 몇 송이: 초록 줄기 끝에 납작한 꽃잎 판(+자로 두 장)."""
    stem = hexcol("#5b8a3e")
    for k in range(n):
        bx, bz = x + rnd.u(-0.15, 0.15), z + rnd.u(-0.15, 0.15); hh = rnd.u(0.16, 0.25); e = 0.06
        m.tri((bx - 0.015, y, bz), (bx + 0.015, y, bz), (bx, y + hh, bz), stem)
        m.quad((bx - e, y + hh - 0.02, bz), (bx, y + hh + 0.02, bz - e * 0.3), (bx + e, y + hh - 0.02, bz), (bx, y + hh + 0.02, bz + e * 0.3), col)
        m.quad((bx, y + hh - 0.02, bz - e), (bx - e * 0.3, y + hh + 0.02, bz), (bx, y + hh - 0.02, bz + e), (bx + e * 0.3, y + hh + 0.02, bz), col)
        m.box((bx, y + hh - 0.01, bz), (0.03, 0.03, 0.03), hexcol("#f0c43a"))


_GLYPHS.update({
    "광": [(0.1, 0.93, 0.46, 0.93), (0.46, 0.93, 0.42, 0.64), (0.3, 0.6, 0.3, 0.5), (0.05, 0.48, 0.6, 0.48),
           (0.76, 0.99, 0.76, 0.4), (0.76, 0.7, 0.94, 0.7), ("o", 0.45, 0.18, 0.16)],
    "성": [(0.3, 0.96, 0.08, 0.5), (0.27, 0.75, 0.5, 0.5), (0.78, 0.99, 0.78, 0.42), (0.56, 0.72, 0.78, 0.72), ("o", 0.45, 0.18, 0.16)],
    "보": [(0.25, 0.95, 0.25, 0.45), (0.75, 0.95, 0.75, 0.45), (0.25, 0.72, 0.75, 0.72), (0.25, 0.45, 0.75, 0.45),
           (0.5, 0.45, 0.5, 0.22), (0.05, 0.2, 0.95, 0.2)],
})


# ── 염전 도구 (사진 참고: 소래습지 염전의 나무 수차 · 소금 수레) ─────────────────
def water_wheel(m, r=1.3, w=1.1, n=14):
    """나무 수차(무자위): 사람이 날개를 밟아 돌려 바닷물을 퍼 올려요. 축 = x, 가운데 = 원점."""
    wood, wood2 = hexcol("#7a5a3c"), hexcol("#8f6c48")
    m.beam((-w / 2 - 0.35, 0, 0), (w / 2 + 0.35, 0, 0), 0.16, 0.16, shade(wood, 0.2))           # 굴대
    for s in (-1, 1):
        x = s * w * 0.38
        for k in range(n):                                                                # 바퀴 테
            a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
            m.beam((x, r * 0.72 * np.sin(a0), r * 0.72 * np.cos(a0)), (x, r * 0.72 * np.sin(a1), r * 0.72 * np.cos(a1)), 0.07, 0.09, wood)
        for k in range(0, n, 2):                                                          # 바퀴살
            a = 2 * np.pi * k / n; m.beam((x, 0, 0), (x, r * 0.72 * np.sin(a), r * 0.72 * np.cos(a)), 0.06, 0.06, wood)
    for k in range(n):                                                                    # 날개 판
        a = 2 * np.pi * (k + 0.5) / n; c, s_ = np.cos(a), np.sin(a)
        p0, p1 = np.array([0, r * 0.45 * s_, r * 0.45 * c]), np.array([0, r * s_, r * c])
        m.beam(p0 + [-w / 2, 0, 0], p0 + [w / 2, 0, 0], 0.05, 0.05, wood)
        a_ = np.array([0, s_, c]); t_ = np.array([0, c, -s_]) * 0.03
        for (u0, u1) in ((-w / 2, w / 2),):
            m.quad(p0 + [u0, 0, 0] + t_, p0 + [u1, 0, 0] + t_, p1 + [u1, 0, 0] + t_, p1 + [u0, 0, 0] + t_, wood2 if k % 2 else wood)


def water_wheel_frame(m, x, y, z, yaw, r=1.3, w=1.1):
    """수차 받침: 양옆 기둥에 굴대가 걸리고, 위로 손잡이 막대(밟는 사람이 잡아요)."""
    wood = hexcol("#6a4e34"); R = frame(x, z, yaw)
    for s in (-1, 1):
        px, pz = R(s * (w / 2 + 0.3), 0)
        m.beam((px, y, pz), (px, y + r + 0.15, pz), 0.14, 0.14, wood)                      # 굴대 기둥
        hx, hz = R(s * (w / 2 + 0.15), -0.55)
        m.beam((hx, y, hz), (hx, y + 2 * r + 1.25, hz), 0.08, 0.08, wood)                  # 손잡이 기둥
    a, b = R(-(w / 2 + 0.15), -0.55), R(w / 2 + 0.15, -0.55)
    m.beam((a[0], y + 2 * r + 1.15, a[1]), (b[0], y + 2 * r + 1.15, b[1]), 0.07, 0.07, wood)


def salt_cart(m, x, y, z, yaw, full=True):
    """나무 소금 수레: 바퀴 하나, 손잡이 둘, 위에 흰 소금."""
    wood = hexcol("#8a6a4a"); R = frame(x, z, yaw)
    P = lambda u, v, h: np.array([R(u, v)[0], y + h, R(u, v)[1]])
    m.box(tuple(P(0, 0, 0.35)), (1.2, 0.35, 0.8), wood, yaw=yaw, top=shade(wood, 0.1))
    if full: ellipsoid(m, tuple(P(0, 0, 0.7)), (0.55, 0.2, 0.36), yaw, hexcol("#f4f3ee"), n=8, k=4)
    for v in (-0.3, 0.3): m.beam(tuple(P(-0.5, v, 0.45)), tuple(P(-1.5, v * 1.2, 0.6)), 0.05, 0.05, wood)
    w0, w1 = P(0.75, -0.06, 0.25), P(0.75, 0.06, 0.25)
    tube(m, [w0, w1], [0.25, 0.25], hexcol("#4a3a2c"), n=10)
    for v in (-0.3, 0.3): m.beam(tuple(P(0.55, v, 0.0)), tuple(P(0.55, v, 0.35)), 0.05, 0.05, wood)


# ── 걸어 다니는 사람 (몸 · 팔 둘 · 다리 둘을 따로 만들어 게임이 흔들어요) ─────────────
def walker_parts(shirt, pants, skin=None, hair=None, style="short", sleeve="short", cap=None, bag=None, k=1.0, lite=False):
    """앞 = +x. body 는 발바닥 = 원점, arm/leg 는 어깨·엉덩이 관절 = 원점(아래로 뻗음).
    돌려주는 값: (body, arm, leg) — 팔·다리는 한 짝만 만들고 양쪽에 같이 써요.
    lite=True: 게임이 불러오면서 아바타 몸(NPC)으로 바꿔 끼우는 산책객용 — 바뀌기 전 자리표라 가볍게만 만들어요."""
    from figures import torso, head, arm as arm_, limb, SHOE, shoe as shoe_, sphere
    skin = SKIN[0] if skin is None else skin; hair = HAIR[0] if hair is None else hair
    body = Mesh()
    torso(body, 0.0, 0.0, 0.86 * k, k, shirt, pants, collar=mix(shirt, WHITE, 0.5))
    body.cyl((0.0, 0.0), 0.055 * k, 0.055 * k, 1.45 * k, 1.53 * k, skin, seg=8, cap=False)
    if lite:
        sphere(body, 0.0, 1.65 * k, 0.0, 0.13 * k, skin, seg=10, rings=6)
        sphere(body, -0.015 * k, 1.69 * k, 0.0, 0.14 * k, hair, seg=10, rings=6, sy=0.85)
    else:
        head(body, 0.0, 1.65 * k, 0.0, 0.0, skin, hair, r=0.12 * k, style=style, cap=cap)
    if bag is not None:
        body.beam((0.02 * k, 1.4 * k, 0.2 * k), (-0.02 * k, 0.98 * k, -0.2 * k), 0.03 * k, 0.03 * k, bag)
        body.box((0.0, 0.92 * k, -0.24 * k), (0.26 * k, 0.22 * k, 0.08 * k), bag)
    arm = Mesh(); arm_(arm, np.zeros(3), np.array([0.0, -0.25, 0.04]) * k, np.array([0.04, -0.49, 0.03]) * k, k, shirt, skin, sleeve)
    leg = Mesh()
    hip, knee, foot = np.zeros(3), np.array([0.0, -0.4, 0.0]) * k, np.array([0.0, -0.78, 0.0]) * k
    limb(leg, hip, knee, 0.13 * k, pants, joint=pants); limb(leg, knee, foot, 0.11 * k, pants)
    if lite: leg.box((0.05 * k, -0.848 * k, 0.0), (0.26 * k, 0.08 * k, 0.11 * k), SHOE)
    else: shoe_(leg, 0.05 * k, -0.86 * k, 0.0, 0.0, k, SHOE)
    return body, arm, leg


WALK_SHIRTS = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
WALK_PANTS = ["#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#c9b79c"]


def add_walkers(PARTS, paths, rnd, y=0.0, prefix="walker", ground=False):
    """paths = [(x, z, yaw, len), ...]: 그 자리에서 yaw 쪽으로 len m 를 오가며 걸어요(끝에서 돌아섬).
    PARTS 에 몸(cruise)과 팔·다리(stride, 몸에 붙음)를 넣어요. ground=True 면 걸으면서 땅 높이(언덕·계단)를 따라가요."""
    kinds = {}
    for n, (x, z, yaw, L) in enumerate(paths):
        kid = rnd.chance(0.2); k = rnd.u(0.7, 0.76) if kid else rnd.u(0.95, 1.04)
        sh, pa = rnd.i(len(WALK_SHIRTS)), rnd.i(len(WALK_PANTS)); key = f"{prefix}{sh}_{pa}_{int(kid)}"
        if key not in kinds:
            kinds[key] = walker_parts(hexcol(WALK_SHIRTS[sh]), hexcol(WALK_PANTS[pa]), skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(4)],
                                      style=rnd.pick(HAIR_STYLES), sleeve=rnd.pick(["short", "long"]),
                                      bag=hexcol(rnd.pick(["#6b4f3a", "#2f2f35", "#c7a27c"])) if rnd.chance(0.3) else None, k=k, lite=True)
        body, arm, leg = kinds[key]; spd = rnd.u(0.9, 1.3) * (0.85 if kid else 1.0); name = f"{prefix}{n}"
        freq = spd / (0.75 * k) * np.pi                                                   # 걸음 빠르기에 맞춘 팔다리 흔들기
        PARTS.append((name, key + "b", body, (x, y, z), yaw, {"kind": "cruise", "len": L, "speed": spd, "phase": rnd.u(0, 2), "steady": 1, **({"ground": 1} if ground else {})}))
        c_, s_ = np.cos(yaw), np.sin(yaw)
        at_ = lambda pv: [x + pv[0] * c_ + pv[2] * s_, y + pv[1], z - pv[0] * s_ + pv[2] * c_]   # 지도에서는 제자리(관절 자리)에 보여요
        for s in (-1, 1):
            PARTS.append((f"{name}l{s}", key + "l", leg, at_([0.0, 0.86 * k, 0.09 * s * k]), yaw, {"kind": "stride", "boat": name, "pivot": [0.0, 0.86 * k, 0.09 * s * k],
                                                                       "speed": freq, "amp": 0.42, "phase": 0 if s > 0 else np.pi}))
            PARTS.append((f"{name}a{s}", key + "a" + ("r" if s > 0 else "l"), arm if s > 0 else mirror_z(arm), at_([0.0, 1.39 * k, 0.21 * s * k]), yaw,
                          {"kind": "stride", "boat": name, "pivot": [0.0, 1.39 * k, 0.21 * s * k], "speed": freq, "amp": 0.35, "phase": np.pi if s > 0 else 0}))


def mirror_z(src):
    """z 를 뒤집은 복사본 (왼팔 ↔ 오른팔). 면 방향도 맞게 뒤집어요."""
    out = Mesh(); out.p = [np.array([p[0], p[1], -p[2]]) for p in src.p]; out.c = list(src.c)
    out.i = [v for t in range(0, len(src.i), 3) for v in (src.i[t], src.i[t + 2], src.i[t + 1])]
    return out


def bicycle(m, x, z, yaw, col=None, y=0.0, basket=False):
    """자전거(앞 = +x): 가는 바퀴살, 삼각 뼈대, 안장, 손잡이. basket=True 면 앞 바구니(공공자전거)."""
    col = col if col is not None else hexcol("#2f6db5"); R = frame(x, z, yaw); dark = hexcol("#1f2023"); r = 0.34
    P = lambda u, h, v=0.0: np.array([R(u, v)[0], y + h, R(u, v)[1]])
    for u in (-0.52, 0.52):
        c = P(u, r); n = 16
        for k in range(n):
            a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
            m.beam(P(u + r * np.cos(a0), r + r * np.sin(a0)), P(u + r * np.cos(a1), r + r * np.sin(a1)), 0.045, 0.05, dark)
        for k in range(6):
            a = np.pi * k / 6; m.beam(P(u - r * 0.9 * np.cos(a), r - r * 0.9 * np.sin(a)), P(u + r * 0.9 * np.cos(a), r + r * 0.9 * np.sin(a)), 0.012, 0.012, hexcol("#b8bcc2"))
    rh, bb, st, hb, ht, fh = P(-0.52, r), P(0.0, 0.3), P(-0.16, 0.82), P(0.4, 0.66), P(0.36, 0.86), P(0.52, r)
    for a, b in ((rh, bb), (rh, st), (bb, st), (bb, hb), (st, ht), (hb, fh), (hb, ht)): m.beam(a, b, 0.045, 0.045, col)
    m.beam(st, P(-0.19, 0.92), 0.03, 0.03, dark); m.box(tuple(P(-0.2, 0.92)), (0.26, 0.06, 0.12), dark, yaw=yaw)   # 안장
    m.beam(ht, P(0.33, 1.0), 0.03, 0.03, dark); m.beam(P(0.33, 1.0, -0.28), P(0.33, 1.0, 0.28), 0.03, 0.03, dark)  # 손잡이
    if basket: m.box(tuple(P(0.62, 0.78)), (0.3, 0.22, 0.36), hexcol("#c9ccd0"), yaw=yaw)


# ── 길가 상가 건물 (찻길을 멀리까지 늘릴 때 양옆에 세워요) ───────────────────────
SHOP_WALLS = [hexcol(c) for c in ("#d9cfbd", "#c9bca6", "#e6e1d6", "#b9a48a", "#a5644b", "#cfc6b8", "#bfc4c6", "#d6c7a8", "#9c5a44", "#e2d9c4")]
SHOP_SIGNS = [hexcol(c) for c in ("#c8322a", "#2f62a8", "#e9b425", "#2a8a5a", "#e07a2a", "#6d4fa0", "#1f8fb0", "#f2efe6")]


def shop_building(m, w, d, floors, rnd, wall=None, roofline=True):
    """한국 길가 상가 건물: 1층 유리 가게와 간판 띠, 위층 창 줄(에어컨 실외기), 옥상 난간과 물탱크.
    앞 = 로컬 +z (z = 0 이 앞면), 뒤로 d, 가운데 x = 0, 바닥 y = 0."""
    wall = wall if wall is not None else rnd.pick(SHOP_WALLS)
    H = 3.8 + (floors - 1) * 3.0
    m.box((0, 0, -d / 2), (w, H, d), wall, top=shade(wall, 0.15))
    m.box((0, 0, 0.02), (w - 0.4, 3.0, 0.06), hexcol("#33414c"))                       # 1층 유리
    for x in np.arange(-w / 2 + 0.2, w / 2 - 0.1, 2.0): m.box((x, 0, 0.06), (0.08, 3.0, 0.04), hexcol("#c9ccd0"))
    sc = rnd.pick(SHOP_SIGNS); m.box((0, 3.0, 0.1), (w - 0.2, 0.75, 0.16), sc)        # 간판 띠
    txt = hexcol("#f6f4ee") if sc[0] + sc[1] + sc[2] < 1.9 else hexcol("#2b2b2b")
    nl = rnd.i(3) + 3; lw = min(0.9, (w - 1.2) / nl * 0.8)
    for k in range(nl):                                                                # 간판 글씨(굵은 띠)
        m.box((-(nl - 1) * lw * 0.6 + k * lw * 1.2, 3.18, 0.19), (lw, 0.38, 0.02), txt)
    if rnd.chance(0.4):                                                                # 천 차양
        m.quad((-w / 2 + 0.3, 2.95, 0.12), (w / 2 - 0.3, 2.95, 0.12), (w / 2 - 0.3, 2.55, 1.2), (-w / 2 + 0.3, 2.55, 1.2), rnd.pick(SHOP_SIGNS))
    n = max(1, int(w / 2.4)); gap = w / n
    for f in range(1, floors):
        y = 3.8 + (f - 1) * 3.0 + 0.8
        for k in range(n):
            x = -w / 2 + gap * (k + 0.5)
            m.box((x, y - 0.06, 0.0), (gap * 0.62 + 0.12, 1.52, 0.06), tint(wall, 0.35))
            m.box((x, y, 0.03), (gap * 0.62, 1.4, 0.05), hexcol("#3a4652") if rnd.chance(0.85) else hexcol("#e9d9a8"))
            m.box((x, y + 0.68, 0.06), (gap * 0.62, 0.04, 0.03), tint(wall, 0.35))
            if rnd.chance(0.3): m.box((x + gap * 0.2, y - 0.75, 0.25), (0.75, 0.55, 0.45), hexcol("#e9e9e4"))   # 실외기
        if rnd.chance(0.25) and f == 1:                                                # 세로 돌출 간판
            m.box((w / 2 - 0.5, 4.0, 0.6), (0.3, min(6.0, (floors - 1) * 3.0), 1.0), rnd.pick(SHOP_SIGNS))
    if roofline:
        m.box((0, H, -d / 2), (w, 0.6, d), shade(wall, 0.08), top=shade(wall, 0.2))
        if rnd.chance(0.5): m.cyl((rnd.u(-w / 3, w / 3), -d * 0.6), 0.9, 0.9, H, H + 1.8, hexcol("#5a8fb5"), seg=10)
        if rnd.chance(0.3): m.box((0, H + 0.6, -d * 0.4), (w * 0.4, 2.2, 3.0), shade(wall, 0.1))   # 계단실
    return H


def street_row(m, rnd, pos_fn, t0, t1, yaw_fn, floors=(2, 5), width=(7.0, 13.0), depth=(10.0, 16.0), gap=(0.0, 1.5), skip=None):
    """pos_fn(t) = (x, z) 앞면 가운데 자리, yaw_fn(t) = 돌림(로컬 +z 가 길 쪽). t 는 길이(m) 단위로 t0~t1."""
    t = t0
    while t < t1:
        w = rnd.u(*width)
        tc = t + w / 2
        if tc > t1: break
        if skip is None or not skip(tc):
            b = Mesh(); shop_building(b, w, rnd.u(*depth), rnd.i(floors[1] - floors[0] + 1) + floors[0], rnd)
            x, z = pos_fn(tc); place(m, b, x, 0.0, z, yaw_fn(tc))
        t += w + rnd.u(*gap)


def light_person(m, x, z, yaw, rnd, y=0.0, sit=False, shirts=None, pants=None):
    """둘레에 많이 세우는 사람: 삼각형 500개쯤이지만 몸·팔다리·머리 모양이 둥글고 겉옷·머리 모양이 저마다 달라요."""
    kid = rnd.chance(0.2); k = rnd.u(0.70, 0.78) if kid else rnd.u(0.95, 1.05); R_ = frame(x, z, yaw)
    sh = shirts if shirts is not None else hexcol(rnd.pick(["#3f6fb5", "#c65f4a", "#5f9a83", "#d9b36c", "#5d4a68", "#a83440", "#2a7f78", "#e2b23a", "#dfe3e6", "#474b63", "#2f3440", "#7a8a5a", "#b7a48c", "#8a5a6a"]))
    pa = pants if pants is not None else hexcol(rnd.pick(["#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#b9a88c", "#25282e"])); sk, hr = SKIN[rnd.i(3)], HAIR[rnd.i(4)]; shoe = hexcol(rnd.pick(["#f2f2ee", "#2a2c30", "#7a5a40"]))
    def Q(u, v, h): px, pz = R_(u * k, v * k); return np.array([px, y + h * k, pz])
    v0_ = len(m.p)
    hip = 0.02 if sit else 0.72; lean = rnd.u(-.02, .03); sw = rnd.u(-.10, .10)
    for s in (-1, 1):                                                                          # 다리와 신발
        if sit: P = [Q(0.0, s * .09, hip + .08), Q(.40, s * .10, hip + .09), Q(.43, s * .10, hip - .36)]
        else: P = [Q(0.0, s * .085, hip), Q(.02 + s * sw * .5, s * .09, .39), Q(-.02 + s * sw, s * .095, .07)]
        tube(m, P, [.085 * k, .066 * k, .048 * k], pa, n=6); e = P[-1] - np.array([0, .03 * k, 0]); o = Q(.05, 0, 0) - Q(0, 0, 0); ellipsoid(m, e + o, (.115 * k, .045 * k, .05 * k), yaw, shoe, n=7, k=4)
    long_ = rnd.chance(.45); top_ = 1.0 if not long_ else 1.12                                       # 몸통: 허리·가슴·어깨가 있는 둥근 몸(겨울 겉옷은 도톰하게)
    ring = [(-.10 if long_ else -.02, .155 * top_, .120 * top_), (.10, .135 * top_, .105 * top_), (.30, .170 * top_, .118 * top_), (.44, .172 * top_, .100 * top_), (.505, .085, .065), (.53, .050, .050)]
    loft(m, [[Q(lean * h_ + b_ * np.cos(a), a_ * np.sin(a), hip + h_) for a in np.linspace(0, 2 * np.pi, 9)[:-1]] for h_, a_, b_ in ring], lambda s, j: sh)
    for s in (-1, 1):                                                                          # 팔과 손
        a = rnd.u(-.12, .16); up = rnd.chance(.10) and not sit
        P = [Q(lean * .44, s * .185, hip + .44), Q(.04 + a * .5, s * .235, hip + .20), Q(.10 + a, s * .215, hip - .02)] if not up else [Q(0, s * .185, hip + .44), Q(.14, s * .25, hip + .30), Q(.24, s * .20, hip + .52)]
        tube(m, P, [.055 * k * top_, .045 * k * top_, .036 * k], sh, n=5); ellipsoid(m, P[-1], (.036 * k, .045 * k, .036 * k), yaw, sk, n=5, k=3)
    hc = Q(lean * .7 + .02, 0, hip + .73); tube(m, [Q(lean * .5, 0, hip + .50), hc], [.046 * k, .046 * k], sk, n=6)
    ellipsoid(m, hc, (.158 * k, .185 * k, .155 * k), yaw, sk, n=10, k=8)
    st = rnd.i(4); back = Q(-.030, 0, .036) - Q(0, 0, 0)                                        # 머리카락: 짧은 머리·단발·묶은 머리
    ellipsoid(m, hc + back, (.170 * k, .180 * k, .170 * k), yaw, hr, n=10, k=7)
    if st == 1: ellipsoid(m, hc + Q(-.100, 0, -.070) - Q(0, 0, 0), (.095 * k, .185 * k, .150 * k), yaw, hr, n=8, k=5)
    if st == 2: ellipsoid(m, hc + Q(-.205, 0, .02) - Q(0, 0, 0), (.065 * k, .120 * k, .060 * k), yaw, hr, n=6, k=4)
    for s in (-1, 1): e = hc + Q(.150, s * .058, -.005) - Q(0, 0, 0); m.box((e[0], e[1] - .016 * k, e[2]), (.014 * k, .034 * k, .024 * k), hexcol("#23201f"), yaw=yaw)
    if getattr(m, "people", None) is not None:                                                # 가까이 가면 귀여운 3D 사람으로 바뀌게 자리·옷차림을 적어 둬요(figures._people_mark 와 같은 꼴)
        v1 = len(m.p); c, s_ = np.cos(yaw), np.sin(yaw); m.p += [np.array([x, y, z], float), np.array([x + .25 * k * c, y, z - .25 * k * s_], float), np.array([x, y + .5 * k, z], float)]; m.c += [list(shoe)] * 3
        m.people.append({"kind": "sit" if sit else "stand", "v0": v0_, "v1": v1, "a": v1, "attrs": dict(shirt=sh, pants=pa, hair=hr, skin=sk, style=("short", "long", "pony", "short")[st], sleeve="long" if long_ else "short", skirt=False, bag=None, cap=None, pose=0)})


def taegukgi(m, w=2.1, x0=0.0, y0=0.0):
    """바람에 나부끼는 태극기(가로 3 : 세로 2). (x0, y0) = 깃대 쪽 아래 귀퉁이, +x 로 펼쳐져요. 건은 깃대 위쪽, 곤은 대각선 아래쪽."""
    h = w * 2 / 3; D = h / 2; R = D / 2; cx, cy = w / 2, h / 2; th = np.arctan2(2, 3); WT_, RD, BL, BK = hexcol("#f8f8f5"), hexcol("#cd2e3a"), hexcol("#0047a0"), hexcol("#17181a")
    def P(x, y, o): return np.array([x0 + x, y0 + y - .05 * x * x / w, .10 * np.sin(x * 4.6 / w + .4) * (x / w) + o])
    def poly(pts, col, o):
        c = np.mean(pts, 0)
        for a, b in zip(pts, pts[1:] + pts[:1]): m.tri(P(*c, o), P(*a, o), P(*b, o), col); m.tri(P(*c, -o), P(*b, -o), P(*a, -o), col)
    n = 10
    for k in range(n): a, b = w * k / n, w * (k + 1) / n; m.quad(P(a, 0, 0), P(b, 0, 0), P(b, h, 0), P(a, h, 0), WT_); m.quad(P(b, 0, 0), P(a, 0, 0), P(a, h, 0), P(b, h, 0), WT_)
    e = np.array([np.cos(th), -np.sin(th)]); f = np.array([np.sin(th), np.cos(th)]); C = np.array([cx, cy]); pt = lambda u, v: tuple(C + e * u + f * v)      # e: 대각선(왼쪽 위 → 오른쪽 아래)
    arc = lambda c, r, a0, a1, q: [pt(c + r * np.cos(a), r * np.sin(a)) for a in np.linspace(a0, a1, q)]
    poly(arc(0, R, 0, np.pi, 13), RD, .012); poly(arc(0, R, np.pi, 2 * np.pi, 13), BL, .012); poly(arc(-R / 2, R / 2, 0, 2 * np.pi, 15)[:-1], RD, .018); poly(arc(R / 2, R / 2, 0, 2 * np.pi, 15)[:-1], BL, .018)
    for sx, sy, bars in ((-1, 1, (1, 1, 1)), (1, -1, (0, 0, 0)), (1, 1, (0, 1, 0)), (-1, -1, (1, 0, 1))):                                      # 건 ☰ · 곤 ☷ · 감 ☵ · 리 ☲
        d = np.array([sx * np.cos(th), sy * np.sin(th)]); t = np.array([-d[1], d[0]])
        for j, full in enumerate(bars):
            r0 = D * .75 + j * D / 8; q = C + d * r0
            for a, b in (((-.25, .25),) if full else ((-.25, -.021), (.021, .25))): poly([tuple(q + t * a * D), tuple(q + t * b * D), tuple(q + t * b * D + d * D / 12), tuple(q + t * a * D + d * D / 12)], BK, .012)


# ── 글자: 획을 이어 붙인 어림 글자 대신, 게임이 진짜 글꼴로 그리는 글자판(extras.signs, bare = 바탕 없음)으로 ─────────────
def letters(signs, text, x, y, z, yaw, size, col, depth=.05, **kw):
    """(x, z) 가운데, 글자 아래 끝 y, 글자 높이 size(m). yaw 쪽(+z 를 yaw 만큼 돌린 쪽)에서 읽어요. 벽에서 depth 만큼 앞으로 띄워요."""
    w = sum(.32 if ch == " " else .66 if ord(ch) < 256 else .96 for ch in text) * size; h = size / .66; f = "#%02x%02x%02x" % tuple(int(round(max(0, min(1, float(v))) * 255)) for v in np.asarray(col)[:3])
    signs.append({"t": text, "at": [round(float(x + np.sin(yaw) * depth), 3), round(float(y + size * .47), 3), round(float(z + np.cos(yaw) * depth), 3)], "yaw": round(float(yaw), 4), "w": round(w / .9, 3), "h": round(h, 3), "bg": "#000000", "fg": f, "bare": 1, **kw}); return w
