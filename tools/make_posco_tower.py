"""포스코타워-송도(옛 동북아무역타워, 높이 305 m, 68층, KPF 설계)를 코드로 만들어 GLB 로 저장합니다. (AI 생성 아님)

사진·자료를 보고 따른 점
- 바닥은 사다리꼴(공원 쪽 북서 변이 길고 남동 변이 짧음, 북·서 모서리는 비스듬히 깎임)이고 위로 갈수록
  삼각형으로 바뀝니다 (Arup: "trapezoid at the base which gradually transforms into a triangle at the top").
  그래서 겉면은 크고 작은 삼각형 유리면 여러 장으로 접혀 있습니다 (Dezeen: "a series of triangular planes").
  - 공원(북서)에서 보면 가운데에 꼭짓점이 위로 향한 큰 삼각형 면이 있고, 양옆은 거꾸로 선 삼각형 면입니다.
  - 꼭대기는 공원 쪽 가운데가 가장 높고(305 m), 남·동 모서리 쪽으로 비스듬히 내려가는 경사 지붕입니다.
  - 남동 면은 거의 곧게 서 있습니다.
- 겉면: 푸른 회색 유리 + 층마다 밖으로 튀어나온 은색 가로 차양(fin) + 가는 세로 창틀.
  접힌 모서리마다 밝은 금속 띠가 하얀 선처럼 보입니다.
- 꼭대기: 유리 벽이 지붕보다 높이 올라가 비스듬한 가림벽(크라운)이 되고, 안쪽 평평한 옥상에 기계실과 청소용 크레인이 있습니다.
- 아래: 높은 로비 유리층, 들어가는 곳 위 차양, 앞마당 포장·나무·국기 게양대.

바닥 윤곽은 OpenStreetMap 건물 외곽선입니다. 좌표 단위는 미터이고 x = 동쪽, y = 위, z = 남쪽이라
게임에서는 회전·크기 조절 없이 그대로 놓습니다. 꼭대기 삼각형의 정확한 위치·높이와 저층부는 사진을 보고 어림한 값입니다.

사용: python tools/make_posco_tower.py assets/posco-tower/posco-tower.glb
"""
import os, sys, itertools
import numpy as np
from glbkit import Mesh, hexcol, mix, tree

out_path = sys.argv[1] if len(sys.argv) > 1 else "posco-tower.glb"
m = Mesh(); rng = np.random.default_rng(11)
WALK = os.environ.get("POSCO_WALK") == "1"          # 걸어 보기(pc_landmarks.py): 로비와 65층의 유리는 비우고(그쪽에서 비치는 유리로 끼워요) 앞마당·차양은 빼요

# ── 1. 바닥(OSM)과 꼭대기 삼각형 ───────────────────────────────────────────
BASE = [np.array(p, float) for p in [(-2.6, 22.8), (11.1, 18.5), (33.9, -24.5), (10.2, -52.0), (-32.1, -30.7), (-35.4, -17.4)]]
def isect(p, d, q, e):
    t = np.linalg.solve(np.array([d, -e]).T, q - p)[0]; return p + d * t
N = isect(BASE[5], BASE[0] - BASE[5], BASE[2], BASE[1] - BASE[2])     # 깎이기 전 북쪽 모서리
W = isect(BASE[0], BASE[5] - BASE[0], BASE[3], BASE[4] - BASE[3])     # 깎이기 전 서쪽 모서리
E, S = BASE[2], BASE[3]
CEN = (N + E + S + W) / 4
def inward(p, k): return p + (CEN - p) * k
H_PEAK, H_BACK = 305.0, 284.0
TOP = [(inward((W + N) / 2, 0.12), H_PEAK),   # 공원 쪽 꼭짓점 (가장 높음)
       (inward(S, 0.08), H_BACK),
       (inward(E, 0.08), H_BACK)]

def V(p, y): return np.array([p[0], y, -p[1]])                         # (동, 북), 높이 → glTF

# ── 2. 바닥 육각형 + 꼭대기 삼각형의 볼록 껍질(옆면 = 접힌 유리면들) ─────────────
PTS = [V(p, 0.0) for p in BASE] + [V(p, h) for p, h in TOP]
PTS = np.array(PTS)
faces = {}
for i, j, k in itertools.combinations(range(len(PTS)), 3):
    n = np.cross(PTS[j] - PTS[i], PTS[k] - PTS[i]); ln = np.linalg.norm(n)
    if ln < 1e-6: continue
    n /= ln; d = PTS[i] @ n; s = PTS @ n - d
    if (s > 1e-4).any() and (s < -1e-4).any(): continue
    if (s > 1e-4).any(): n, d = -n, -d                                  # 바깥 방향 법선
    key = tuple(np.round(np.r_[n, d / 100], 3))
    faces.setdefault(key, set()).update(np.nonzero(np.abs(PTS @ n - d) < 1e-3)[0].tolist())
SIDES = []                                                              # (점들 반시계, 바깥 법선)
for key, idx in faces.items():
    n = np.array(key[:3]); n /= np.linalg.norm(n)
    if n[1] < -0.99: continue                                           # 바닥
    if n[1] > 0.5: continue                                             # 꼭대기 지붕면 (따로 만듦)
    P = PTS[sorted(idx)]; c = P.mean(0)
    a = P[0] - c; a /= np.linalg.norm(a); b = np.cross(n, a)
    ang = np.arctan2((P - c) @ b, (P - c) @ a); P = P[np.argsort(ang)]
    SIDES.append((P, n))

def slice_poly(y):
    """높이 y 에서 탑을 수평으로 자른 볼록 다각형 (glTF x, z 평면, 바깥에서 볼 때 순서대로)."""
    pts = []
    for P, n in SIDES:
        for a, b in zip(P, np.roll(P, -1, 0)):
            if (a[1] - y) * (b[1] - y) < 0 or (abs(a[1] - y) < 1e-6):
                t = 0 if abs(b[1] - a[1]) < 1e-9 else (y - a[1]) / (b[1] - a[1]); q = a + (b - a) * t
                pts.append((q[0], q[2]))
    pts = np.unique(np.round(np.array(pts), 4), axis=0)
    c = pts.mean(0); ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0]); pts = pts[np.argsort(ang)]
    keep = []                                                            # 같은 줄 위의 점 지우기
    for k in range(len(pts)):
        p0, p1, p2 = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
        e1, e2 = p1 - p0, p2 - p1
        if abs(e1[0] * e2[1] - e1[1] * e2[0]) > 1e-3: keep.append(p1)
    return np.array(keep)

def offset_poly(poly, d):
    """볼록 다각형을 바깥으로 d 만큼 (모서리는 뾰족하게 이어서)."""
    n = len(poly); out = []
    c = poly.mean(0)
    def nrm(a, b):
        e = b - a; v = np.array([e[1], -e[0]]); v /= np.linalg.norm(v)
        return v if v @ ((a + b) / 2 - c) > 0 else -v
    for k in range(n):
        a, b, c2 = poly[k - 1], poly[k], poly[(k + 1) % n]
        n1, n2 = nrm(a, b), nrm(b, c2); m_ = n1 + n2; m_ /= np.linalg.norm(m_)
        out.append(b + m_ * d / max(m_ @ n1, 0.35))
    return np.array(out)

# ── 3. 색 ────────────────────────────────────────────────────────────────────
GLASS_LO, GLASS_HI = hexcol("#4a6d8f"), hexcol("#7c9fbd")               # 아래는 짙고 위로 갈수록 하늘빛
LOBBY = hexcol("#9cbdd0"); FIN = hexcol("#c3ccd3"); FIN_FRONT = hexcol("#d2d9de"); FIN_UNDER = hexcol("#7a8691")
MULL = hexcol("#93a9bd"); TRIM = hexcol("#b8c3cb"); STONE = hexcol("#cfcac0"); STONE2 = hexcol("#b9b3a7")
DECK = hexcol("#c9ccce"); PARAPET_IN = hexcol("#b4b9bc"); MECH = hexcol("#e4e6e6"); DARK = hexcol("#3c4650")
CANOPY = hexcol("#e6e9eb"); SOFFIT = hexcol("#6b9fd0"); SIGN = hexcol("#f7f8f8")

def glass_col(y, tint):
    t = np.clip((y - 12) / (H_PEAK - 12), 0, 1) ** 0.9
    c = mix(GLASS_LO, GLASS_HI, t); return [min(1, v * tint) for v in c]

def face_kind(P):
    nb = int((np.abs(P[:, 1]) < 1e-3).sum()); nt = len(P) - nb
    return nb, nt

# ── 4. 유리면: 접힌 삼각형마다 하늘 비침이 다르게 ───────────────────────────────
LOBBY_H = 12.0; FLOOR_H = (H_BACK - 4.0 - LOBBY_H) / 64; DECK0, DECK1 = LOBBY_H + FLOOR_H * 62, LOBBY_H + FLOOR_H * 63.4          # 65층 전망대의 바닥·유리 윗선(층 높이로 어림)
def add_poly_colored(P, colf):
    i0 = len(m.p)
    for q in P: m.p.append(q); m.c.append(colf(q))
    for k in range(1, len(P) - 1): m.i += [i0, i0 + k, i0 + k + 1]

def clip_poly_y(P, y0, y1):
    """평면 다각형을 y0 ≤ y ≤ y1 로 자릅니다."""
    def clip(P, y, keep_above):
        out = []
        for a, b in zip(P, np.roll(P, -1, 0)):
            ina = (a[1] >= y) if keep_above else (a[1] <= y); inb = (b[1] >= y) if keep_above else (b[1] <= y)
            if ina: out.append(a)
            if ina != inb:
                t = (y - a[1]) / (b[1] - a[1]); out.append(a + (b - a) * t)
        return np.array(out) if len(out) >= 3 else None
    P = clip(P, y0, True)
    return None if P is None else clip(P, y1, False)

NW_DIR = np.array([-1.0, 0, -1.0]) / np.sqrt(2)
main_face = max(range(len(SIDES)), key=lambda i: SIDES[i][1] @ NW_DIR)   # 공원 쪽 가운데 큰 삼각형
for fi, (P, n) in enumerate(SIDES):
    nb, nt = face_kind(P)
    if fi == main_face: tint = 1.45                                       # 공원 쪽 큰 삼각형: 하늘을 가장 밝게 비춤
    elif nb >= 2 and nt >= 2: tint = 1.0                                 # 남동 사다리꼴 면
    elif nb >= 2 and np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) > 10000:
        tint = 1.25 if n[2] > 0 else 0.76                                 # 큰 선 삼각형: 남쪽 면은 밝게, 동북 면은 어둡게 (기본 시점에서 접힘이 보이도록)
    elif nb >= 2: tint = 0.95                                            # 모서리 깎인 작은 면
    else: tint = 0.7                                                    # 거꾸로 선 삼각형: 어둡게
    gs = 1 if nb == 1 else (-1 if nt == 1 else 1.7)                        # 거꾸로 선 면은 아래가, 선 면은 위가 조금 더 어둡게
    lo = clip_poly_y(P, 0, LOBBY_H)
    if lo is not None and not WALK: add_poly_colored(lo, lambda q: mix(hexcol("#5f7f94"), LOBBY, q[1] / LOBBY_H))
    for a_, b_ in (((LOBBY_H, DECK0), (DECK1, 400)) if WALK else ((LOBBY_H, 400),)):
        hi = clip_poly_y(P, a_, b_)
        if hi is not None: add_poly_colored(hi, lambda q, t=tint, g_=gs: glass_col(q[1], t * (1 + g_ * 0.12 * (q[1] / H_PEAK - 0.5))))

# ── 5. 층마다 은색 가로 차양 (자른 단면을 바깥으로 넓힌 고리) ──────────────────────
_R = [V(p, h) for p, h in TOP]; ROOF_N = np.cross(_R[1] - _R[0], _R[2] - _R[0]); ROOF_N /= np.linalg.norm(ROOF_N)
if ROOF_N[1] < 0: ROOF_N = -ROOF_N
def roof_y(x, z):
    """꼭대기 경사 지붕면(가림벽 윗선)의 높이."""
    return _R[0][1] - (ROOF_N[0] * (x - _R[0][0]) + ROOF_N[2] * (z - _R[0][2])) / ROOF_N[1]
def on_roof(p): return abs((p - _R[0]) @ ROOF_N) < 0.25
def ring(y, d, th, col_top, col_front, col_under):
    inner = slice_poly(y); outer = offset_poly(inner, d)
    for k in range(len(inner)):
        a0, a1 = inner[k], inner[(k + 1) % len(inner)]; b0, b1 = outer[k], outer[(k + 1) % len(outer)]
        mid = (a0 + a1) / 2
        if on_roof(np.array([mid[0], y, mid[1]])): continue                # 꼭대기 지붕면이 자른 선은 건너뜀
        if on_roof(np.array([a0[0], y, a0[1]])): b0 = a0 + (b0 - a0) * 0.15   # 지붕선에 닿는 끝은 차양을 접어 넣음
        if on_roof(np.array([a1[0], y, a1[1]])): b1 = a1 + (b1 - a1) * 0.15
        A0, A1, B0, B1 = (np.array([p[0], y, p[1]]) for p in (a0, a1, b0, b1))
        up = np.array([0, th, 0])
        m.quad(A0 + up, A1 + up, B1 + up, B0 + up, col_top)               # 윗면
        m.quad(B0, B1, B1 + up, B0 + up, col_front)                       # 앞면
        m.quad(A0, A1, B1, B0, col_under)                                 # 밑면 (그늘 줄)

FLOOR_H = (H_BACK - 4.0 - LOBBY_H) / 64                                  # 로비 위 64개 층 + 꼭대기 가림벽
ring(LOBBY_H - 1.2, 0.9, 1.5, FIN, FIN_FRONT, FIN_UNDER)                 # 로비 머리띠
y = LOBBY_H + FLOOR_H
while y < H_PEAK - 1.0:
    poly = slice_poly(y)
    if len(poly) < 3 or np.ptp(poly[:, 0]) < 3: break
    if WALK and DECK0 + .5 < y < DECK1 - .5: y += FLOOR_H; continue
    big = abs(((y - LOBBY_H) / FLOOR_H) % 16) < 0.5                       # 16층마다 피난·기계층: 조금 두꺼운 띠
    ring(y, 0.75 if big else 0.6, 0.8 if big else 0.42, FIN, FIN_FRONT, FIN_UNDER)
    y += FLOOR_H

# ── 6. 세로 창틀 (면을 따라 위로, 1.5 m 간격) ───────────────────────────────
def face_axes(n):
    h = np.cross([0, 1.0, 0], n); h /= np.linalg.norm(h); u = np.cross(n, h); u /= np.linalg.norm(u)
    return h, u                                                           # 바깥에서 볼 때 오른쪽, 위쪽
def mullions(P, n, step, y0, y1, w, off, col):
    h, u = face_axes(n)
    s = P @ h; s0, s1 = s.min(), s.max()
    for sv in np.arange(s0 + step * 0.5, s1, step):
        pts = []                                                          # 면 다각형과 선 h·p = sv 의 교점
        for a, b in zip(P, np.roll(P, -1, 0)):
            fa, fb = a @ h - sv, b @ h - sv
            if fa * fb < 0: pts.append(a + (b - a) * (fa / (fa - fb)))
        if len(pts) != 2: continue
        a, b = sorted(pts, key=lambda q: q[1])
        if b[1] <= y0 or a[1] >= y1: continue
        ta = max(0, (y0 - a[1]) / (b[1] - a[1])); tb = min(1, (y1 - a[1]) / (b[1] - a[1]))
        a2, b2 = a + (b - a) * ta, a + (b - a) * tb
        o = n * off; hw = h * w / 2
        m.quad(a2 - hw + o, a2 + hw + o, b2 + hw + o, b2 - hw + o, col)
for P, n in SIDES:
    mullions(P, n, 1.5, LOBBY_H, DECK0 if WALK else H_PEAK, 0.12, 0.05, MULL); WALK and mullions(P, n, 1.5, DECK1, H_PEAK, 0.12, 0.05, MULL); WALK and mullions(P, n, 3.0, DECK0, DECK1, 0.10, 0.05, MULL)
    if not WALK: mullions(P, n, 1.8, 0.0, LOBBY_H - 1.2, 0.18, 0.06, hexcol("#dfe5e9"))  # 로비 유리벽 창틀

# ── 7. 접힌 모서리의 금속 띠 (가늘고 거의 평평하게) + 가림벽 윗선 ─────────────────
edges = {}
for fi, (P, n) in enumerate(SIDES):
    for a, b in zip(P, np.roll(P, -1, 0)):
        key = tuple(sorted([tuple(np.round(a, 3)), tuple(np.round(b, 3))]))
        edges.setdefault(key, []).append(n)
for key, ns in edges.items():
    a, b = np.array(key[0]), np.array(key[1])
    if abs(a[1] - b[1]) < 0.5 and max(a[1], b[1]) < 1: continue          # 바닥 변
    nn = np.sum(ns, axis=0); nn /= np.linalg.norm(nn)
    if len(ns) == 1:                                                      # 꼭대기 테두리(가림벽 윗선): 얇은 금속 덮개
        d = b - a; s = np.cross(d, nn); s /= np.linalg.norm(s)
        if s[1] < 0: s = -s
        m.quad(a - nn * 0.5, b - nn * 0.5, b + nn * 0.25, a + nn * 0.25, hexcol("#dfe4e7"))
        m.quad(a + nn * 0.25, b + nn * 0.25, b + nn * 0.25 - s * 0.7, a + nn * 0.25 - s * 0.7, hexcol("#dfe4e7"))
        continue
    lo, hi = (a, b) if a[1] < b[1] else (b, a)
    d = hi - lo; s = np.cross(d, nn); s /= np.linalg.norm(s)
    w = 0.3; o = nn * 0.18
    m.quad(lo - s * w / 2 + o, lo + s * w / 2 + o, hi + s * w / 2 + o, hi - s * w / 2 + o, TRIM)

# ── 8. 꼭대기: 경사 가림벽 바로 아래 계단식 옥상 4단 + 설비 + 항공장애등 ─────────────
TOPV = [V(p, h) for p, h in TOP]
tri2 = np.array([[q[0], q[2]] for q in TOPV]); tc = tri2.mean(0)
tri_in = tri2 + (tc - tri2) * (0.9 / np.linalg.norm(tc - tri2, axis=1))[:, None]   # 가림벽 두께만큼 안쪽
g = -np.array([ROOF_N[0], ROOF_N[2]]); g /= np.linalg.norm(g)              # 지붕이 높아지는 방향(꼭짓점 쪽)
def clip2(P, nrm, c):
    """2D 다각형에서 nrm·p >= c 쪽만 남김."""
    out = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        fa, fb = a @ nrm - c, b @ nrm - c
        if fa >= 0: out.append(a)
        if fa * fb < 0: out.append(a + (b - a) * (fa / (fa - fb)))
    return np.array(out) if len(out) >= 3 else None
sv = tri_in @ g; NB = 4; cuts = np.linspace(sv.min(), sv.max(), NB + 1)
terraces = []
for k in range(NB):
    Pk = clip2(tri_in, g, cuts[k]); Pk = None if Pk is None else clip2(Pk, -g, -cuts[k + 1])
    if Pk is None: continue
    yk = min(roof_y(p[0], p[1]) for p in Pk) - 3.2                        # 그 단의 가장 낮은 가림벽보다 3.2 m 아래
    terraces.append((Pk, yk))
    add_poly_colored(np.array([[p[0], yk, p[1]] for p in Pk])[::-1], lambda q: DECK)
    for a, b in zip(Pk, np.roll(Pk, -1, 0)):                              # 가림벽 안쪽 벽 / 단 사이 턱
        mid = (a + b) / 2; on_cut = abs(mid @ g - cuts[k + 1]) < 1e-3 or abs(mid @ g - cuts[k]) < 1e-3
        if on_cut:
            if abs(mid @ g - cuts[k + 1]) < 1e-3 and k + 1 < NB:          # 위 단으로 올라가는 턱
                continue
            continue
        ta, tb = roof_y(a[0], a[1]) - 0.3, roof_y(b[0], b[1]) - 0.3
        m.quad(np.array([a[0], yk, a[1]]), np.array([b[0], yk, b[1]]), np.array([b[0], tb, b[1]]), np.array([a[0], ta, a[1]]), PARAPET_IN)
for k in range(len(terraces) - 1):                                         # 단 사이 턱(세운 벽)
    Pk, yk = terraces[k]; Pn, yn = terraces[k + 1]
    seg = [p for p in Pk if abs(p @ g - cuts[k + 1]) < 1e-3]
    if len(seg) == 2:
        a, b = seg
        m.quad(np.array([a[0], yk, a[1]]), np.array([b[0], yk, b[1]]), np.array([b[0], yn, b[1]]), np.array([a[0], yn, a[1]]), PARAPET_IN)
def on_terrace(k, frac_g, frac_side):
    Pk, yk = terraces[k]; c = Pk.mean(0); side = np.array([-g[1], g[0]])
    return np.array([c[0] + side[0] * frac_side, yk, c[1] + side[1] * frac_side]), yk
# 가장 넓은 아래 두 단: 흰 기계실 상자 + 둥근 물탱크, 위 단: 청소 크레인
p0, y0_ = on_terrace(0, 0, -4.0)
m.box((p0[0], y0_, p0[2]), (8, 4.5, 15), MECH, yaw=float(np.arctan2(-g[1], g[0])), top=hexcol("#eef0f0"))
for dv in (-4.5, 0.0, 4.5):                                                  # 기계실 위 환기 팬 3개
    m.cyl((p0[0] + dv * g[1], p0[2] - dv * g[0]), 1.3, 1.3, y0_ + 4.5, y0_ + 5.3, hexcol("#9aa1a6"), seg=10, top=DARK)
p1, y1_ = on_terrace(1, 0, 3.5)
for dx in (-2.6, 2.6):
    m.cyl((p1[0] + dx * g[1], p1[2] - dx * g[0]), 2.0, 2.0, y1_, y1_ + 3.6, hexcol("#d9dcdc"), seg=14, top=hexcol("#c9cdcf"))
p1b, _ = on_terrace(1, 0, -5.0)
m.box((p1b[0], y1_, p1b[2]), (5, 3.0, 6), MECH, yaw=float(np.arctan2(-g[1], g[0])))
for k in range(3): m.box((p1b[0] - 1.5 + k * 1.6, y1_ + 3.0, p1b[2]), (1.2, 0.8, 1.2), DARK)
if len(terraces) > 2:                                                       # 청소용 크레인(BMU)
    p2, y2_ = on_terrace(2, 0, 0)
    m.box((p2[0], y2_, p2[2]), (3, 2.5, 3), hexcol("#e8e8e4"))
    m.beam((p2[0], y2_ + 2.5, p2[2]), (p2[0], y2_ + 6.5, p2[2]), 1.0, 1.0, hexcol("#e8e8e4"))
    side = np.array([-g[1], g[0]])
    m.beam((p2[0] - side[0] * 2.5, y2_ + 6.5, p2[2] - side[1] * 2.5), (p2[0] + side[0] * 4, y2_ + 6.9, p2[2] + side[1] * 4), 0.7, 0.8, hexcol("#e8e8e4"))
tip = V(TOP[0][0], H_PEAK)                                                 # 꼭짓점 항공장애등
m.beam(tip, tip + np.array([0, 3.0, 0]), 0.35, 0.35, hexcol("#d8dde0"))
m.box((tip[0], H_PEAK + 3.0, tip[2]), (0.9, 0.7, 0.9), hexcol("#e0332e"))
for p, h in TOP[1:]:
    q = V(p, h); m.box((q[0], h + 0.25, q[2]), (0.6, 0.5, 0.6), hexcol("#e0332e"))

# ── 9. 꼭대기 아래 하얀 글자 "posco INTERNATIONAL" (꼭짓점 양쪽 면) ──────────────
def arc(cx, cy, rx, ry, a0, a1, n=10):
    return [(cx + rx * np.cos(a), cy + ry * np.sin(a)) for a in np.linspace(np.radians(a0), np.radians(a1), n)]
LOWER = {   # 소문자 (x높이 1, 둥근 로고 글꼴 느낌) — 획 목록, 폭
    "p": ([arc(0.5, 0.5, 0.42, 0.5, 180, 540, 28), [(0.08, 1.0), (0.08, -0.55)]], 0.95),
    "o": ([arc(0.48, 0.5, 0.42, 0.5, 0, 360, 28)], 0.95),
    "c": ([arc(0.48, 0.5, 0.42, 0.5, 40, 320, 24)], 0.9),
    "s": ([arc(0.42, 0.75, 0.32, 0.25, 20, 270, 14) + arc(0.42, 0.25, 0.32, 0.25, 90, -160, 14)], 0.8),
}
CAPS = {    # 대문자 (높이 1)
    "I": ([[(0.15, 0), (0.15, 1)]], 0.3), "N": ([[(0, 0), (0, 1), (0.62, 0), (0.62, 1)]], 0.8),
    "T": ([[(0, 1), (0.66, 1)], [(0.33, 1), (0.33, 0)]], 0.8), "E": ([[(0.55, 1), (0, 1), (0, 0), (0.55, 0)], [(0, 0.5), (0.45, 0.5)]], 0.72),
    "R": ([[(0, 0), (0, 1), (0.42, 1)] + arc(0.42, 0.75, 0.2, 0.25, 90, -90, 6) + [(0.0, 0.5)], [(0.3, 0.5), (0.6, 0)]], 0.76),
    "A": ([[(0, 0), (0.34, 1), (0.68, 0)], [(0.13, 0.38), (0.55, 0.38)]], 0.82), "O": ([arc(0.38, 0.5, 0.38, 0.5, 0, 360, 24)], 0.9),
    "L": ([[(0, 1), (0, 0), (0.52, 0)]], 0.66),
}
def word(text, font, size, stroke, gap):
    """글자 획을 (u, v) 선분 목록으로 (왼쪽 아래가 원점). 돌려주는 값: 선분들, 전체 폭."""
    segs, x = [], 0.0
    for ch in text:
        strokes, w = font[ch]
        for st in strokes:
            segs.append(([(x + a[0] * size, a[1] * size) for a in st], stroke))
        x += w * size + gap
    return segs, x - gap
def sign_on_face(fi, anchor_top, peak_left):
    P, n = SIDES[fi]; h, u = face_axes(n)
    s_tip = tip @ h
    s1, w1 = word("posco", LOWER, 4.0, 0.85, 0.8)
    s2, w2 = word("INTERNATIONAL", CAPS, 2.0, 0.4, 0.5)
    width = max(w1, w2)
    s_left = s_tip + 4.0 if peak_left else s_tip - 4.0 - width
    # 글 상자가 가림벽 윗선 아래에 들어가도록: 글 상자 양 끝에서 윗선 높이를 재서 낮은 쪽 기준
    def top_at(sv):
        pts = []
        for a, b in zip(P, np.roll(P, -1, 0)):
            fa, fb = a @ h - sv, b @ h - sv
            if fa * fb < 0: pts.append(a + (b - a) * (fa / (fa - fb)))
        return max(p[1] for p in pts) if pts else 0
    ytop = min(top_at(s_left + 0.5), top_at(s_left + width - 0.5)) - anchor_top
    org_s = s_left
    def at(uu, vv):                                                       # 면 위의 점: 가로 s, 높이 y
        y = ytop - 7.2 + vv
        base = P[0] + h * (org_s + uu - P[0] @ h)
        t = (y - base[1]) / u[1]; q = base + u * t
        return q + n * 0.75
    for segs, dy in ((s1, 3.2), (s2, 0.0)):
        for pts, st in segs:                                              # 획을 이음매 없는 띠로 (모서리는 꺾어 맞춤)
            Q = [np.array(at(a[0], a[1] + dy)) for a in pts]
            closed = np.linalg.norm(Q[0] - Q[-1]) < 1e-3
            L = []
            for k in range(len(Q)):
                dp = Q[k] - Q[k - 1] if (k > 0 or closed) else None
                if k == 0 and closed: dp = Q[0] - Q[-2]
                dn = Q[k + 1] - Q[k] if k + 1 < len(Q) else (Q[1] - Q[0] if closed else None)
                ds = [v / np.linalg.norm(v) for v in (dp, dn) if v is not None and np.linalg.norm(v) > 1e-6]
                t_ = ds[0] if len(ds) == 1 else ds[0] + ds[1]; t_ /= np.linalg.norm(t_)
                sd = np.cross(n, t_); sd /= np.linalg.norm(sd)
                scale = st / 2 / max(0.5, abs(sd @ np.cross(n, ds[0]) / np.linalg.norm(np.cross(n, ds[0]))))
                q = Q[k]
                if not closed and k == 0: q = q - ds[0] * st / 2
                if not closed and k == len(Q) - 1: q = q + ds[-1] * st / 2
                L.append((q - sd * scale, q + sd * scale))
            for (a0, a1), (b0, b1) in zip(L[:-1], L[1:]): m.quad(a0, a1, b1, b0, SIGN)
# 꼭짓점을 낀 두 면(서쪽에서 보이는 면, 동쪽에서 보이는 면)
for fi, (P, n) in enumerate(SIDES):
    has_tip = any(np.linalg.norm(p - tip) < 1e-3 for p in P); nb, nt = face_kind(P)
    if has_tip and nb == 1 and nt == 2:                                   # 거꾸로 선 삼각형 = 꼭짓점과 낮은 모서리를 잇는 큰 면
        h, u = face_axes(n)
        other = [p for p in P if p[1] > 1 and np.linalg.norm(p - tip) > 1e-3][0]
        sign_on_face(fi, 4.6 if WALK else 12.5, (tip @ h) < (other @ h))

# 앞마당과 차양은 지도 모형에만 (걸어 보기에서는 pc_landmarks.py 가 실제 배치대로 만들어요)
foot = slice_poly(0.0)
def yard():
    # ── 10. 아래: 실제 대지 모양에 맞춘 앞마당 ─────────────────────────────────────
    def face_frame(p0, p1):
        """바닥 변 p0→p1 (동, 북) 의 가운데, 바깥 방향, 변 방향 (glTF x,z)."""
        a, b = V(p0, 0), V(p1, 0); mid = (a + b) / 2; t = (b - a) / np.linalg.norm(b - a)
        o = np.array([t[2], 0, -t[0]]); c = V(CEN, 0)
        if o @ (mid - c) < 0: o = -o
        return mid, o, t, np.linalg.norm(b - a)
    def flat(pts, yv, col):
        add_poly_colored(np.array([[p[0], yv, p[2]] for p in pts]), lambda q: col)
    def slab(pts, y0, y1, col, top=None):
        P0 = [np.array([p[0], y0, p[2]]) for p in pts]; P1 = [np.array([p[0], y1, p[2]]) for p in pts]
        for k in range(len(pts)): m.quad(P0[k], P0[(k + 1) % len(pts)], P1[(k + 1) % len(pts)], P1[k], col)
        add_poly_colored(np.array(P1), lambda q: top or col)

    # (1) 둘레 화강석 포장 10 m + 연석
    plaza = offset_poly(foot, 10.0)
    for k in range(len(plaza)):
        a, b = plaza[k], plaza[(k + 1) % len(plaza)]; fa, fb = foot[k], foot[(k + 1) % len(foot)]
        m.quad(np.array([fa[0], 0.06, fa[1]]), np.array([fb[0], 0.06, fb[1]]), np.array([b[0], 0.06, b[1]]), np.array([a[0], 0.06, a[1]]), STONE)
        m.quad(np.array([a[0], 0.0, a[1]]), np.array([b[0], 0.0, b[1]]), np.array([b[0], 0.06, b[1]]), np.array([a[0], 0.06, a[1]]), STONE2)
    for r in (3.5, 7.0):                                                     # 포장 줄눈
        rp = offset_poly(foot, r)
        for k in range(len(rp)):
            a, b = rp[k], rp[(k + 1) % len(rp)]; d = b - a; L = np.linalg.norm(d); nn = np.array([d[1], -d[0]]) / L * 0.1
            m.quad(np.array([a[0] - nn[0], 0.07, a[1] - nn[1]]), np.array([b[0] - nn[0], 0.07, b[1] - nn[1]]),
                   np.array([b[0] + nn[0], 0.07, b[1] + nn[1]]), np.array([a[0] + nn[0], 0.07, a[1] + nn[1]]), STONE2)

    # 건물 발치의 어두운 띠 (벽과 땅이 만나는 곳)
    ci, co_ = offset_poly(foot, 0.0), offset_poly(foot, 1.6)
    for k in range(len(ci)):
        a, b, c_, d_ = ci[k], ci[(k + 1) % len(ci)], co_[(k + 1) % len(co_)], co_[k]
        m.quad(*(np.array([p[0], 0.068, p[1]]) for p in (a, b, c_, d_)), hexcol("#8f897e"))

    def joints(mid, o, t, half, r0, r1):
        """광장 확장부의 포장 줄눈: 둘레 포장의 줄과 같은 결로 이어지게."""
        for r_ in np.arange(r0 + 3.5, r1, 3.5):
            w_ = half * (1 - 0.1 * (r_ - r0) / (r1 - r0))
            flat([mid - t * w_ + o * (r_ - 0.1), mid + t * w_ + o * (r_ - 0.1), mid + t * w_ + o * (r_ + 0.1), mid - t * w_ + o * (r_ + 0.1)], 0.07, STONE2)
        for s_ in np.arange(-half + 3.5, half, 3.5):
            flat([mid + t * (s_ - 0.1) + o * r0, mid + t * (s_ + 0.1) + o * r0, mid + t * (s_ + 0.1) * 0.9 + o * r1, mid + t * (s_ - 0.1) * 0.9 + o * r1], 0.07, STONE2)
    def plaza_ext(mid, o, t, L, r1):
        ext = [mid - t * L * 0.55 + o * 10, mid + t * L * 0.55 + o * 10, mid + t * L * 0.5 + o * r1, mid - t * L * 0.5 + o * r1]
        flat(ext, 0.06, STONE)
        for a, b in zip(ext[1:], ext[2:] + ext[:1]):
            m.quad(np.array([a[0], 0, a[2]]), np.array([b[0], 0, b[2]]), np.array([b[0], 0.06, b[2]]), np.array([a[0], 0.06, a[2]]), STONE2)
        joints(mid, o, t, L * 0.52, 10, r1)

    # (2) 공원 쪽(북서): 공원으로 이어지는 넓은 광장 + 화단 두 줄(가운데는 길)
    mid, o, t, L = face_frame(BASE[5], BASE[0])
    plaza_ext(mid, o, t, L, 26)
    for side in (-1, 1):
        for k in range(3):
            c = mid + t * side * (9 + k * 8) + o * 17
            pl = [c - t * 3.2 - o * 2.2, c + t * 3.2 - o * 2.2, c + t * 3.2 + o * 2.2, c - t * 3.2 + o * 2.2]
            slab(pl, 0.06, 0.55, STONE2, top=hexcol("#6f9a4f"))
            tree(m, c[0], c[2], rng, kind="round" if k != 1 else "cherry", h=rng.uniform(5.5, 7), y0=0.55)

    # (3) 남동(호텔 쪽): 차가 들어와 내려주는 U자 찻길 + 가운데 화단
    mid, o, t, L = face_frame(E, S)
    def stadium(c, t, o, half, r, n=12):
        """길쭉한 둥근 고리 모양 (가운데 c, 긴 방향 t, 반지름 r)."""
        pts = []
        for sgn in (1, -1):
            for a in np.linspace(-np.pi / 2, np.pi / 2, n):
                pts.append(c + t * sgn * (half + r * np.cos(a)) + o * sgn * r * np.sin(a))
        return pts
    cS = mid + o * 19.0; HALF = L * 0.24
    outer, inner = stadium(cS, t, o, HALF, 9.5), stadium(cS, t, o, HALF, 3.6)
    for k in range(len(outer)):                                                 # 섬을 한 바퀴 도는 둥근 U자 찻길
        a, b, c_, d_ = outer[k], outer[(k + 1) % len(outer)], inner[(k + 1) % len(inner)], inner[k]
        m.quad(*(np.array([p[0], 0.08, p[2]]) for p in (a, b, c_, d_)), hexcol("#74787b"))
        m.quad(np.array([a[0], 0.0, a[2]]), np.array([b[0], 0.0, b[2]]), np.array([b[0], 0.08, b[2]]), np.array([a[0], 0.08, a[2]]), STONE2)
    midl = stadium(cS, t, o, HALF, 6.55, 16)
    for k in range(0, len(midl), 2):                                            # 가운데 점선
        a, b = midl[k], midl[(k + 1) % len(midl)]; d = b - a; d /= np.linalg.norm(d); nn = np.cross([0, 1.0, 0], d) * 0.12
        flat([a - nn, b - nn, b + nn, a + nn], 0.09, hexcol("#e9e6d8"))
    slab(inner, 0.0, 0.45, STONE2, top=hexcol("#78a453"))
    for s_ in (-0.6, 0.0, 0.6):
        p = cS + t * HALF * s_; tree(m, p[0], p[2], rng, kind="dark", h=rng.uniform(5, 6.5), y0=0.45)

    # (4) 북동: 잔디 띠와 나무 줄
    mid, o, t, L = face_frame(BASE[1], E)
    lawn = [mid - t * L * 0.5 + o * 10, mid + t * L * 0.5 + o * 10, mid + t * L * 0.45 + o * 16, mid - t * L * 0.45 + o * 16]
    slab(lawn, 0.0, 0.2, STONE2, top=hexcol("#7fae58"))
    for s_ in np.linspace(-0.4, 0.4, 6):
        p = mid + t * L * s_ + o * 13; tree(m, p[0], p[2], rng, kind="round", h=rng.uniform(5.5, 7.5), y0=0.2)

    # (5) 남서: 국기 게양대 줄 + 큰 입구
    mid, o, t, L = face_frame(S, BASE[4])
    plaza_ext(mid, o, t, L, 24)                                                 # 큰 입구 앞 광장 (차양 끝까지 포장)
    FLAGS = ["#c8102e", "#003478", "#ffffff", "#ffcd00", "#009b3a", "#0055a4", "#e03c31", "#00247d"]
    for k, fc in enumerate(FLAGS):
        q = mid + t * (-16.8 + k * 4.8) + o * 21.0
        m.cyl((q[0], q[2]), 0.09, 0.07, 0.06, 9.0, hexcol("#e4e8ea"), seg=6, cap=False)
        m.quad(q + np.array([0, 7.2, 0]) + t * 0.1, q + np.array([0, 7.2, 0]) + t * 2.3, q + np.array([0, 8.8, 0]) + t * 2.3, q + np.array([0, 8.8, 0]) + t * 0.1, hexcol(fc))
    for s_ in (-0.42, 0.42):
        p = mid + t * L * s_ + o * 12; tree(m, p[0], p[2], rng, kind="round", h=6.0, y0=0.06)

    # ── 11. 들어가는 곳: 접힌 쐐기 모양 차양 (끝으로 갈수록 솟고, 밑면은 푸른 조명) ───────
    def wedge(p0, p1, width, depth, y_wall, y_tip, tip_w, rise=0.8):
        mid, o, t, L = face_frame(p0, p1)
        up = np.array([0, 1.0, 0])
        A = mid - t * width / 2 + up * y_wall; B = mid + t * width / 2 + up * y_wall       # 벽 쪽 양 끝
        R0 = mid + o * 0.6 + up * (y_wall + rise)                                           # 벽 쪽 등마루
        C = mid + o * depth - t * tip_w / 2 + up * (y_tip - 0.6); D = mid + o * depth + t * tip_w / 2 + up * (y_tip - 0.6)
        R1 = mid + o * (depth + 1.5) + up * y_tip                                          # 끝 등마루 (가장 높음)
        th = np.array([0, 0.5, 0])
        for a, b, c in ((A, R0, R1), (A, R1, C), (R0, B, D), (R0, D, R1)):              # 윗면 두 장(접힘)
            m.tri(a + th, b + th, c + th, CANOPY)
            m.tri(a, c, b, SOFFIT)                                                         # 밑면: 푸른 조명
        for a, b in ((A, C), (C, R1), (R1, D), (D, B)):                                    # 날 끝 테두리
            m.quad(a, b, b + th, a + th, hexcol("#f2f4f5"))
        for q in (C + up * -(y_tip - 0.6), D + up * -(y_tip - 0.6)):                      # 끝을 받치는 비스듬한 가는 기둥
            top_ = q + up * (y_tip - 0.8); bot = q - o * 2.5
            m.beam(tuple(bot), tuple(top_), 0.35, 0.35, hexcol("#c9d0d5"))
        m.quad(mid - t * width * 0.3 + o * 0.5 + up * 0.08, mid + t * width * 0.3 + o * 0.5 + up * 0.08,
               mid + t * width * 0.3 + o * (depth - 2) + up * 0.08, mid - t * width * 0.3 + o * (depth - 2) + up * 0.08, hexcol("#8f897f"))
    wedge(S, BASE[4], 28, 14, 6.5, 10.5, 5)     # 남서 큰 입구 (사진 속 접힌 쐐기 차양)
    wedge(BASE[5], BASE[0], 18, 9, 6.0, 8.0, 4, rise=0.5)  # 공원 쪽 입구
    wedge(E, S, 16, 8, 5.5, 6.6, 4, rise=0.35)  # 호텔 입구 (낮고 납작한 쐐기)
if not WALK: yard(); m.save(out_path, "posco-tower")
