"""강화 광성보 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진을 보고 모양을 맞춘 어림 모형이에요(실제 배치·거리와 다를 수 있어요).
- 안해루: 네모난 화강암 성문(홍예 문)과 여장, 위의 붉은 기둥·단청·팔작지붕 누각, 양옆으로 이어지는 성벽
- 광성돈대: 둥근 돌담 안 잔디밭과 돌길, 홍이포·불랑기 대포, 쇠사슬 울타리와 안내판
- 손돌목돈대: 언덕 위 둥근 돈대와 어재연 장군 '수(帥)'자기
- 용두돈대: 바다(염하)로 용머리처럼 뻗은 바위 능선 위 성벽길과 끝의 둥근 돈대·기념비
- 신미순의총(봉분 일곱 기와 곡장), 쌍충비각(홍살 비각), 소나무 숲, 해협을 오가는 배, 갈매기
움직이는 것(gwangseongbo-movers.glb): 수자기·깃발, 배 2척, 갈매기.
좌표: x = 동쪽(바다 쪽), z = 남쪽, 미터. 바다 높이 WY = 0.
사용: python make_walk_gwangseongbo.py ../assets/walk/gwangseongbo.glb
"""
import os, sys, numpy as np
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, ribbon, smooth_path, foliage_on, bush_mark
from figures import standing_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR
from walkkit import (Rand, shade, tint, soft_t, tree, reeds, crowd_person, fishing_boat, gull_body, gull_wing, place, scaled,
                     cloth_flag, hanok_roof, hangul_text, tuft, wildflower, pavilion, castle_piece, castle_wall, cannon_big, cannon_small, chain_fence,
                     plaque, stele, mound, sujagi, GRANITE, PILLAR, DAN_G)

rnd = Rand(21)
m = Mesh(); PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

WY = 0.0
X0, X1, Z0, Z1 = -220.0, 46.0, -112.0, 112.0
def xs(z): return 30.0 + 5.0 * np.sin(z / 23.0) + 3.0 * np.cos(z / 41.0)        # 바닷가 선
V = lambda x, y, z: np.array([x, y, z], float)
def sstep(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

FORTS = {"gwangseong": ((0.0, -35.0), 12.0), "sondolmok": ((5.0, 30.0), 14.0)}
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
PATH, PATH2, FLAG_STONE = hexcol("#cdbf9e"), hexcol("#c3b493"), hexcol("#a9a49a")
def GM(x, z):
    """땅 모형(세모 칸)의 진짜 높이: 길이 땅에 묻히거나 뜨지 않게 여기에 맞춰요"""
    u, v = np.clip((x - X0) / STEP, 0, len(gx) - 1.001), np.clip((z - Z0) / STEP, 0, len(gz) - 1.001); i, j = int(u), int(v); u, v = u - i, v - j; a, b, c, d = HG[j, i], HG[j, i + 1], HG[j + 1, i + 1], HG[j + 1, i]
    return float(a + (b - a) * u + (c - b) * v if u >= v else a + (d - a) * v + (c - d) * u)
RP = []                                                                                  # 부드럽게 이은 길 점들(나무·풀이 길을 피할 때 써요)
def road(pts, w=3.0, col=PATH, col2=PATH2, lift=0.09):
    """땅 높이를 따라가는 흙길: 가로로 네 줄, 옆은 땅속까지 내린 얇은 턱"""
    P = np.array(smooth_path(pts, n=max(8, int(sum(np.hypot(*(np.subtract(b, a))) for a, b in zip(pts[:-1], pts[1:])) / 0.9)))); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .05]]; RP.append(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; N = np.stack([-D[:, 1], D[:, 0]], 1); us = (-.5, -.17, .17, .5); b0 = len(m.p)
    for p, n in zip(P, N):
        for u in us: q = p + n * w * u; m.p.append(np.array([q[0], max(GM(*q), GM(*(q + D[0] * .4)), GM(*(q - D[0] * .4))) + lift - (.04 if abs(u) > .4 else 0), q[1]])); m.c.append(mix(col, col2, soft_t(q[0], q[1], 0.4)))
        for u in (-.5, .5): q = p + n * (w * u + .10 * np.sign(u)); m.p.append(np.array([q[0], GM(*q) - .25, q[1]])); m.c.append(shade(col, .25))
    for k in range(len(P) - 1):
        a, b = b0 + k * 6, b0 + k * 6 + 6
        for x0, x1 in ((0, 1), (1, 2), (2, 3), (4, 0), (3, 5)): m.i += [a + x0, a + x1, b + x1, a + x0, b + x1, b + x0]
    return P
road([(-218, 2), (-180, -1), (-150, 0), (-120, 1), (-100, 0), (-90, 0), (-70, 0), (-50, -2), (-44, -12), (-30, -30), (-13, -35)])   # 입구 → 안해루 → 광성돈대
road([(-50, -2), (-40, 8), (-34, 20), (-30, 26)])                                                         # → 신미순의총
road([(-40, 8), (-31, 16), (-24, 24), (-18, 29), (-8.0, 30)])                                             # → 손돌목돈대
road([(5, 43.0), (5, 51), (9, 56.5), (16, 58.6), (22, 58.5)])                                             # 손돌목 → 용두돈대
road([(-70, 0), (-76, -16), (-73, -38), (-59, -58), (-38, -74), (-16, -85), (4, -86), (14, -70), (17, -52), (17, -36), (19, -14), (21.5, 2), (21.5, 16), (23.5, 32), (20, 48), (16, 58.6)], w=2.2)      # 성벽 안쪽을 돌아 바닷가로 이어지는 산책길
road([(-70, 0), (-76, 16), (-73, 38), (-60, 57), (-40, 72), (-18, 83), (2, 88), (14, 78), (16, 58.6)], w=2.2)

for l_ in ([(-116, -112), (-117, -80), (-121, -42), (-122, -14), (-120.4, .6)], [(-120, 112), (-119, 80), (-122, 42), (-122, 14), (-120.4, 1.2)], [(9.4, -78.4), (10.6, -98), (11, -112)], [(8.2, 83.4), (7.6, 92), (8.5, 112)]): RP.append(np.array(smooth_path(l_, n=60)))      # 둘레 동네(make_town)가 덧붙이는 흙길: 나무·떨기가 길 위에 돋지 않게 비워요
# ── 안해루 (성문 + 누각) ─────────────────────────────────────────────────
GX, GZ = -95.0, 0.0; GY = H(GX, GZ)
GW, GD, GH = 16.0, 8.0, 6.4                     # 폭(z), 깊이(x), 높이
AR, SPRING = 1.8, 2.7                           # 홍예 반지름, 홍예 시작 높이
def gate_block():
    for s in (-1, 1):                           # 양쪽 기둥 몸
        zc_ = GZ + s * (AR + (GW / 2 - AR) / 2)
        m.box((GX, GY - 0.6, zc_), (GD, GH + 0.6, GW / 2 - AR), GRANITE[0])
    n = 12
    for k in range(n):                          # 홍예 위 (반원 모양으로 비워 둠)
        z0, z1 = GZ - AR + 2 * AR * k / n, GZ - AR + 2 * AR * (k + 1) / n; zm = (z0 + z1) / 2
        yb = GY + SPRING + np.sqrt(max(0.0, AR ** 2 - (zm - GZ) ** 2))
        m.box((GX, yb, zm), (GD, GY + GH - yb, z1 - z0), GRANITE[0])
    for face in (-1, 1):                        # 앞뒤 면 돌 무늬 · 홍예석
        fx = GX + face * (GD / 2 + 0.02)
        for r in range(int(GH / 0.55)):
            y = GY + r * 0.55; off = 0.55 * (r % 2)
            z = GZ - GW / 2 + off - 0.55
            while z < GZ + GW / 2:
                z0, z1 = max(z, GZ - GW / 2), min(z + 1.15, GZ + GW / 2)
                zm = (z0 + z1) / 2
                if abs(zm - GZ) < AR + 0.2 and y < GY + SPRING + np.sqrt(max(0, AR ** 2 - min(AR, abs(zm - GZ)) ** 2)) + 0.2:
                    z += 1.15; continue
                m.box((fx, y + 0.02, zm), (0.06, 0.5, z1 - z0 - 0.05), GRANITE[(r + int(z * 3)) % 4])
                z += 1.15
        for k in range(11):                     # 홍예석 (부채꼴로 쌓은 돌)
            a0, a1 = np.pi * k / 11, np.pi * (k + 1) / 11
            p = lambda a, rr: (fx + face * 0.03, GY + SPRING + rr * np.sin(a), GZ + rr * np.cos(a))
            m.quad(p(a0, AR), p(a1, AR), p(a1, AR + 0.55), p(a0, AR + 0.55), GRANITE[2] if k % 2 else GRANITE[3])
        for s in (-1, 1): m.box((fx, GY, GZ + s * (AR + 0.27)), (0.08, SPRING, 0.55), GRANITE[2])
    for face in (-1, 1):                        # 옆면(성벽이 닿는 쪽)도 같은 돌로
        fz = GZ + face * (GW / 2 + 0.02)
        for r in range(int(GH / 0.55)):
            x = GX - GD / 2 - 0.55 * (r % 2)
            while x < GX + GD / 2:
                x0, x1 = max(x, GX - GD / 2), min(x + 1.15, GX + GD / 2)
                if x1 - x0 > .1: m.box(((x0 + x1) / 2, GY + r * 0.55 + 0.02, fz), (x1 - x0 - 0.05, 0.5, 0.06), GRANITE[(r + int(x * 3)) % 4])
                x += 1.15
    for s in (-1, 1):                           # 열린 나무 문짝
        m.box((GX + 1.2, GY, GZ + s * (AR - 0.12)), (1.8, SPRING + 1.1, 0.12), hexcol("#7a3b2a"))
        for k in range(4):
            for j in range(3): sphere(m, GX + 0.6 + j * 0.6, GY + 0.6 + k * 0.85, GZ + s * (AR - 0.2), 0.04, hexcol("#2a2a2a"), seg=5, rings=2)
    m.box((GX, GY + GH, GZ), (GD + 0.2, 0.25, GW + 0.2), hexcol("#a9a294"))           # 윗면
    ring = [(GX - GD / 2 + 0.4, GZ - GW / 2 + 0.4), (GX + GD / 2 - 0.4, GZ - GW / 2 + 0.4), (GX + GD / 2 - 0.4, GZ + GW / 2 - 0.4), (GX - GD / 2 + 0.4, GZ + GW / 2 - 0.4)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L = np.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(round(L / 2.2)))
        for k in range(n):
            p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); q = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
            castle_piece(m, p, q, GY + GH + 0.25, GY + GH + 0.25, thick=0.8, para=1.1, pthick=0.7, rnd=rnd)
gate_block()
pavilion(m, GX, GY + GH + 0.25, GZ, -np.pi / 2, 9.6, 4.8, nL=3, nD=2, col_h=2.9, rail=True, roof_kw=dict(oh=1.4))
m.box((GX - 2.5, GY + GH + 3.2, GZ), (0.1, 0.9, 2.6), hexcol("#2a2a2a"))               # 현판(안해루)
m.box((GX - 2.56, GY + GH + 3.3, GZ), (0.04, 0.7, 2.3), hexcol("#f2efe6"))
# 성벽: 안해루 양옆에서 둘레를 감싸며 바닷가로
top = lambda x, z: H(x, z) + 3.6
for s in (-1, 1):
    pts = [(GX - 0.5, GZ + s * GW / 2), (-93, s * 22), (-86, s * 44), (-70, s * 66), (-48, s * 84), (-22, s * 98), (4, s * 106)]
    e_ = np.array(pts[-1], float); u_ = e_ - np.array(pts[-2]); u_ /= np.linalg.norm(u_); pts[-1] = tuple(e_ - u_ * 5.4)
    castle_wall(m, pts, H, top, thick=1.8, para=1.4, pthick=0.8, rnd=rnd, para_side=-0.45 * s * 0 + 0.0)
    for j_, h_ in enumerate((3.5, 2.5, 1.7, .8)):                              # 바닷가 쪽 끝: 칼로 자른 듯 끝나지 않고, 허물어진 성벽처럼 층층이 낮아져요
        a_, b_ = e_ - u_ * (5.4 - 1.35 * j_), e_ - u_ * (5.4 - 1.35 * (j_ + 1)); castle_piece(m, a_, b_, min(H(*a_), H(*b_)) - .6, H(*a_) + h_, thick=1.8, para=0, rnd=rnd, holes=False)
    for _ in range(9):
        q_ = e_ + u_ * rnd.u(-3.5, .9) + np.array([-u_[1], u_[0]]) * rnd.pick((-1, 1)) * rnd.u(1.2, 2.3); m.box((q_[0], H(*q_) - .1, q_[1]), (rnd.u(.4, .8), rnd.u(.22, .42), rnd.u(.35, .6)), GRANITE[rnd.i(4)], yaw=rnd.u(0, 3))

# ── 광성돈대 ──────────────────────────────────────────────────────────
def fort_ring(c, R, gates, hc, para=1.5):
    """둥근 돈대 담: gates = 문 자리 각도(라디안) 목록. 안쪽 바닥 hc."""
    n = int(2 * np.pi * R / 2.2)
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; am = (a0 + a1) / 2
        if any(abs(np.angle(np.exp(1j * (am - g)))) < 1.6 / R for g in gates): continue
        p = (c[0] + R * np.cos(a0), c[1] + R * np.sin(a0)); q = (c[0] + R * np.cos(a1), c[1] + R * np.sin(a1))
        y0 = min(H(c[0] + (R + 1.5) * np.cos(am), c[1] + (R + 1.5) * np.sin(am)), hc) - 0.8
        castle_piece(m, p, q, y0, hc, thick=1.8, para=para, pthick=0.85, rnd=rnd)
        if any(abs(np.angle(np.exp(1j * (am + 2 * np.pi / n - g)))) < 1.6 / R for g in gates): continue
        da = np.pi / n; o_ = lambda a, w, y: V(q[0] + np.cos(a) * w, y, q[1] + np.sin(a) * w)      # 곧은 토막 사이 바깥쪽으로 벌어지는 쐐기 틈을 돌로 메워요
        for w, ya, yb, g_ in ((.9, y0, hc, 0), (.9, y0 + .7, y0 + 1.4, 1), (.425, hc - .05, hc + para, 2), (.505, hc + para, hc + para + .16, 3)):
            e_ = .012 if g_ == 1 else 0.; A, B = o_(a1 - da, w + e_, ya), o_(a1 + da, w + e_, ya); A2, B2 = o_(a1 - da, w + e_, yb), o_(a1 + da, w + e_, yb); C_ = hexcol("#8f8a7f") if g_ == 3 else GRANITE[(k + g_) % 4]; m.quad(B, A, A2, B2, C_); m.tri(V(q[0], yb, q[1]), B2, A2, C_)
    for g in gates:                                                                      # 문 옆 돌기둥
        for s in (-1, 1):
            a = g + s * 1.7 / R; px, pz = c[0] + R * np.cos(a), c[1] + R * np.sin(a)
            m.box((px, hc - 0.5, pz), (1.0, para + 0.9, 1.0), GRANITE[2], yaw=-a)
(c1, R1) = FORTS["gwangseong"]; HC1 = H(*c1)
fort_ring(c1, R1, [np.pi], HC1)
for (a, b) in (((c1[0] - R1 + 0.9, c1[1]), (c1[0] + R1 - 1.5, c1[1])), ((c1[0], c1[1] - R1 + 1.5), (c1[0], c1[1] + R1 - 1.5))):
    ribbon(m, [a, b], 2.0, HC1 + 0.06, FLAG_STONE, hexcol("#b3ada2"))                 # 십자 돌길
def inner_bank(c, R, hc, gates, n=56, h=.66, w=1.75):
    """담 안쪽 흙 비탈: 총구멍 아래까지만 쌓고, 문 옆에서는 칼로 자른 듯 끊기지 않게 서서히 낮아져요"""
    P = lambda a, r_, y: V(c[0] + r_ * np.cos(a), y, c[1] + r_ * np.sin(a)); f = lambda a: float(sstep(.16, .52, min(abs(np.angle(np.exp(1j * (a - g)))) for g in gates))); g_ = hexcol("#8aa865")
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; f0, f1 = f(a0), f(a1)
        if max(f0, f1) < .02: continue
        rr = R - .9; A = [P(a, r_, hc + .02 + h * v * e) for a, e in ((a0, f0), (a1, f1)) for r_, v in ((rr, 1.0), (rr - w * .4, .72), (rr - w * (.25 + .75 * e), 0.0))]
        for q in ((0, 3, 4, 1), (1, 4, 5, 2)): m.quad(*[A[v] for v in q], g_)
inner_bank(c1, R1, HC1, [np.pi])
cannon_big(m, c1[0] - 3.5, HC1, c1[1] - 3.5, 0.6)
cannon_big(m, c1[0] + 3.5, HC1, c1[1] + 3.0, -0.3, scale=0.9)
cannon_small(m, c1[0] + 4.0, HC1, c1[1] - 4.0, 0.2); cannon_small(m, c1[0] - 4.0, HC1, c1[1] + 4.0, -0.5)
for (dx, dz, w, d) in ((-3.5, -3.5, 3.8, 2.6), (3.5, 3.0, 3.6, 2.4), (4.0, -4.0, 2.4, 1.6), (-4.0, 4.0, 2.4, 1.6)):
    cx, cz = c1[0] + dx, c1[1] + dz
    chain_fence(m, [(cx - w / 2, cz - d / 2), (cx + w / 2, cz - d / 2), (cx + w / 2, cz + d / 2), (cx - w / 2, cz + d / 2)], lambda x, z: HC1)
    plaque(m, cx - w / 2 - 0.6, HC1, cz, np.pi)
# ── 쌍충비각 (홍살 비각) ─────────────────────────────────────────────────
BX_, BZ_ = -44.0, -18.0; BY_ = H(BX_, BZ_)
m.box((BX_, BY_ - 0.4, BZ_), (6.0, 0.62, 4.6), hexcol("#b3ab9b"))
pavilion(m, BX_, BY_ + 0.22, BZ_, 0.4, 4.4, 2.8, nL=2, nD=1, col_h=2.7, rail=False, lattice=True)
for s in (-1, 1): stele(m, BX_ + s * 0.9 * np.cos(0.4), BY_ + 0.22, BZ_ - s * 0.9 * np.sin(0.4), 0.4, h=1.6, w=0.6, cap=True)

# ── 신미순의총 (봉분 일곱 기 · 곡장 · 비석) ──────────────────────────────
SX, SZ = -30.0, 33.0; SY = H(SX, SZ)
m.box((SX, SY - 0.5, SZ + 1.0), (16, 0.55, 9), hexcol("#7fa35a"), top=hexcol("#86aa60"))
for k in range(7):
    a = np.pi * (0.2 + 0.6 * k / 6); px, pz = SX - np.cos(a) * 6.0, SZ + 4.4 - np.sin(a) * 2.6
    mound(m, px, SY + 0.05, pz, 1.25, 1.0)
    m.cyl((px, pz), 1.3, 1.3, SY + 0.02, SY + 0.22, hexcol("#bdb6a6"), seg=14, cap=False)
arc = [(SX + 8.5 * np.cos(a), SZ + 2.0 + 5.5 * np.sin(a)) for a in np.linspace(0.05 * np.pi, 0.95 * np.pi, 12)]
for p, q in zip(arc[:-1], arc[1:]):                                                     # 곡장 (기와 얹은 낮은 담)
    castle_piece(m, p, q, SY - 0.3, SY + 1.2, thick=0.6, para=0, rnd=rnd)
    m.beam((p[0], SY + 1.35, p[1]), (q[0], SY + 1.35, q[1]), 0.9, 0.3, hexcol("#4a4e54"))
stele(m, SX, SY + 0.05, SZ - 1.6, 0.0, h=1.9, w=0.9, cap=True)
m.box((SX, SY + 0.05, SZ - 0.6), (1.6, 0.45, 0.8), hexcol("#a7a197"))                 # 상석
m.box((SX, SY - 0.3, SZ - 2.8), (3.2, 0.35, 1.0), hexcol("#b3ab9b"))                   # 계단
for s in (-1, 1): m.box((SX + s * 2.2, SY + 0.05, SZ - 1.4), (0.35, 1.3, 0.35), hexcol("#a7a197"))   # 망주석

# ── 손돌목돈대 · 수자기 ──────────────────────────────────────────────────
(c2, R2) = FORTS["sondolmok"]; HC2 = H(*c2)
fort_ring(c2, R2, [np.pi, np.pi / 2], HC2)
inner_bank(c2, R2, HC2, [np.pi, np.pi / 2])
ribbon(m, [(c2[0] - R2 + 0.9, c2[1]), (c2[0], c2[1])], 2.0, HC2 + 0.06, FLAG_STONE, hexcol("#b3ada2"))
ribbon(m, [(c2[0], c2[1]), (c2[0], c2[1] + R2 - 0.9)], 2.0, HC2 + 0.06, FLAG_STONE, hexcol("#b3ada2"))
FPX, FPZ = c2[0] + 1.5, c2[1] - 1.5
m.box((FPX, HC2, FPZ), (1.2, 0.5, 1.2), GRANITE[1])
m.cyl((FPX, FPZ), 0.11, 0.08, HC2 + 0.5, HC2 + 11.0, hexcol("#6b4a32"), seg=8)
sphere(m, FPX, HC2 + 11.1, FPZ, 0.16, hexcol("#c9a24a"), seg=8, rings=4)
SUJA = build(sujagi, 4.0, 4.4)
PARTS.append(("sujagi", "sujagi", SUJA, (FPX, HC2 + 10.8, FPZ), 0.5, {"kind": "flag", "len": 4.0, "phase": 0.3}))
plaque(m, c2[0] - 2.5, HC2, c2[1] + 3.0, np.pi / 2)
# 담 위 오방색 깃발
BAN = {c: build(cloth_flag, 1.0, 1.6, [hexcol(c)] * 3, cols=4) for c in ("#c8312c", "#2f5f8f", "#e0b23a", "#f2efe6", "#2a2a2a")}
for k, (ang, col) in enumerate(zip(np.linspace(-1.2, 1.2, 5), BAN)):
    px, pz = c2[0] + (R2 + 0.0) * np.cos(ang), c2[1] + (R2 + 0.0) * np.sin(ang)
    m.cyl((px, pz), 0.05, 0.05, HC2 + 1.6, HC2 + 4.6, hexcol("#6b4a32"), seg=6)
    PARTS.append((f"ban{k}", f"ban{col}", BAN[col], (px, HC2 + 4.5, pz), rnd.u(-0.5, 0.5), {"kind": "flag", "len": 1.0, "phase": k * 1.1}))
for k, col in enumerate(("#c8312c", "#e0b23a")):                                         # 안해루 위 깃발
    px, pz = GX + 3.2, GZ + (-1 if k else 1) * 6.5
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
    for k in range(0, len(SPS) - 1, 2):
        k2 = min(k + 2, len(SPS) - 1)
        p, q = rings[k][3 if side < 0 else 4], rings[k2][3 if side < 0 else 4]
        pa, qa = (p[0], p[2]), (q[0], q[2])
        castle_piece(m, pa, qa, min(p[1], q[1]) - 1.4, max(p[1], q[1]), thick=0.7, para=1.1, pthick=0.6, rnd=rnd)
YC = (62.5 + 0, 0)
c3 = (62.5, 63.0); R3 = 6.5
lathe(m, c3[0], c3[1], [(R3 + 4.0, WY - 1.5), (R3 + 2.6, WY + 0.6), (R3 + 1.0, Y_END - 0.9), (R3 + 0.6, Y_END)], ROCK, seg=18, cols=[ROCK2, ROCK, ROCK2])
m.cyl(c3, R3 + 0.6, R3 + 0.6, Y_END - 0.01, Y_END, PATH, seg=18)
for _ in range(16):
    a = rnd.u(0, 2 * np.pi); rr = R3 + rnd.u(2.5, 4.2)
    ellipsoid(m, (c3[0] + np.cos(a) * rr, WY + rnd.u(-0.2, 0.6), c3[1] + np.sin(a) * rr), (rnd.u(0.8, 1.8), rnd.u(0.5, 1.0), rnd.u(0.8, 1.5)), a, rnd.pick([ROCK, ROCK2]), n=8, k=5)
fort_ring(c3, R3, [np.pi], Y_END, para=1.3)
for k in range(12):
    a0, a1 = 2 * np.pi * k / 12, 2 * np.pi * (k + 1) / 12
    P = lambda a, r_: (c3[0] + r_ * np.cos(a), Y_END + 0.04, c3[1] + r_ * np.sin(a))
    m.tri((c3[0], Y_END + 0.04, c3[1]), P(a0, R3 - 0.9), P(a1, R3 - 0.9), FLAG_STONE if k % 2 else hexcol("#b3ada2"))
stele(m, c3[0] + 1.5, Y_END + 0.04, c3[1], np.pi / 2, h=3.2, w=1.1, cap=False, col=hexcol("#9a968e"))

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
    y = H(x, z); L, D = 4.2, 3.0
    m.box((x, y - 0.3, z), (D + 0.6, 0.45, L + 0.6), hexcol("#b9b2a2"))                              # 기단
    m.box((x, y + 0.15, z), (D, 2.6, L), hexcol("#efe9dc"))
    for u in (-L / 2, 0, L / 2):
        for v in (-D / 2, D / 2): m.box((x + v, y + 0.15, z + u), (0.22, 2.6, 0.22), hexcol("#7a4e32"))
    m.box((x - D / 2 - 0.02, y + 1.1, z), (0.06, 0.9, 1.6), hexcol("#4f6a78")); m.box((x - D / 2 - 0.05, y + 1.05, z), (0.4, 0.06, 1.8), hexcol("#7a4e32"))
    m.box((x - D / 2 - 0.03, y + 2.3, z), (0.05, 0.36, 1.4), hexcol("#3a2a22"))                       # 현판
    hanok_roof(m, x, y + 2.75, z, L, D, yaw=np.pi / 2, rise=1.0, oh=0.7, curl=0.3)
ticket_booth(-128.0, 8.5)
def name_stone(x, z):
    y = H(x, z)
    ellipsoid(m, (x + 0.2, y + 0.9, z), (0.7, 1.25, 2.1), 0.0, hexcol("#a39d92"), n=10, k=6, under=hexcol("#8a8478"))
    m.box((x - 0.4, y + 0.55, z), (0.16, 1.2, 3.0), hexcol("#bdb8ae"))
    tx = Mesh(); wd = hangul_text(tx, "광성보", 0.78, hexcol("#2a2624"), stroke=0.14, depth=0.05, gap=0.2)
    place(m, tx, x - 0.49, y + 0.72, z - wd / 2, yaw=-np.pi / 2)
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
m.save(out, "gwangseongbo-walk")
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

def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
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
extras = {"water": WY, "minWalkY": 0.3, "spots": SPOTS, "backdrop": "hills",
          "ground": {"y": EDGE_Y - 0.05, "color": "#6f9450", "hole": hole},
          "sea": {"rect": [10.0, -700.0, 900.0, 700.0], "y": WY, "color": "#5d8597"}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "gwangseongbo-movers.glb"), "gwangseongbo movers", extras)
print("spots", SPOTS)
