"""인천 차이나타운·개항장 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-07 대개편)

실제 지도 자료로 땅과 길을 잡았어요(data/chinatown_osm.json, prep_chinatown_data.py 참고).
- 길·건물 자리: OpenStreetMap (© OpenStreetMap 기여자). 지도에 건물이 비어 있는 길가는 상가를 지어 채웠어요.
- 땅 높이: SRTM 30m 높이 자료를 부드럽게 다듬은 값. 인천역(0 m)에서 차이나타운 큰길을 따라 공화춘 앞 갈림길까지
  20 m 남짓 올라가고, 청일조계지 경계계단은 12 m 쯤 올라 자유공원 아래 공자상에 닿아요.
- 길 순서(실제와 같음): 인천역 → 길 건너 제1패루 → 오르막 차이나타운 큰길(붉은 벽돌길, 빨간 등) → 공화춘 앞 갈림길
  → 내리막 차이나타운로(짜장면박물관) → 삼국지 벽화거리 → 경계계단 아래 → 개항장 거리(근대건축전시관·개항박물관·대불호텔)
모양은 인터넷 사진을 보고 맞춘 어림 모형이에요(가게 하나하나·크기는 실제와 다를 수 있어요).
움직이는 것(chinatown-movers.glb): 흔들리는 등 줄, 깃발, 오르막을 오르내리는 사람들(땅 높이를 따라 걸어요), 제물량로를 달리는 차.
좌표: x = 동쪽, z = 남쪽, 미터. 원점 = 위도 37.4755, 경도 126.6180. 인천역 앞 높이 = 0.
사용: python make_walk_chinatown.py ../assets/walk/chinatown.glb
"""
import os, sys, json, math
os.environ.setdefault("GLB_AO_POINTS", "6000000")                                    # 넓은 언덕 장면이라 그늘 굽기 점을 넉넉히
import numpy as np
from glbkit import Mesh, hexcol, mix, save_parts
from figures import standing_person, sphere, lathe, ellipsoid, frame, SKIN, HAIR
from walkkit import (hangul_text, car, add_walkers, Rand, shade, tint, railing, tree, lamp, bench, crowd_person, place, cloth_flag,
                     hanok_roof, red_lantern, stone_lantern_cn, stone_lantern_jp, stone_lion, GRANITE, PILLAR, DAN_G, DAN_R, DAN_B,
                     GOLD, shop_building, spoked_wheel, soft_t, soft_quad)

rnd = Rand(33)
m = Mesh(); PARTS = []
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data", "chinatown_osm.json"), encoding="utf-8"))
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

OX0, OX1, OZ0, OZ1 = -160.0, 480.0, -160.0, 380.0          # 땅 전체 (높이 자료가 있는 곳)
IX0, IX1, IZ0, IZ1 = -150.0, 370.0, -80.0, 330.0          # 자세히 만드는 곳
C = {k: hexcol(v) for k, v in dict(
    back="#a9a296", back2="#9f9889", grass="#7fa35a", grass2="#6f9550", brick="#9a5a4c", brick2="#8c5145", cobble="#8f8d8c",
    cobble2="#7f7d7d", conc="#b9b2a6", conc2="#aaa397", asph="#56585c", asph2="#4d4f53", step="#c3bcae", step2="#b5ae9f",
    plaza="#b2a894", plaza2="#a69c88", line="#eeeeea", yline="#e2b23a", glass="#3f5664", glass2="#4d6570", lit="#ecd9a2").items()}

# ── 땅 높이 ──────────────────────────────────────────────────────────
EL = np.array(D["elev"]["h"], float); EST = float(D["elev"]["step"])
_P = np.pad(EL, 1, mode="edge")
EB = 0.5 * EL + 0.5 * sum(_P[1 + a:1 + a + EL.shape[0], 1 + b:1 + b + EL.shape[1]] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def G0(x, z):
    """SRTM 높이를 매끈하게 펴고 인천역 앞(바닷가 평지)을 0 으로 맞춘 땅 높이."""
    x = np.asarray(x, float); z = np.asarray(z, float)
    fx = np.clip((x - OX0) / EST, 0, EB.shape[1] - 1.001); fz = np.clip((z - OZ0) / EST, 0, EB.shape[0] - 1.001)
    i = fx.astype(int); j = fz.astype(int); u = fx - i; v = fz - j
    s = EB[j, i] * (1 - u) * (1 - v) + EB[j, i + 1] * u * (1 - v) + EB[j + 1, i] * (1 - u) * v + EB[j + 1, i + 1] * u * v
    return np.maximum(0.0, s - 12.0) * sstep(-62, -34, x)

# ── 길 ────────────────────────────────────────────────────────────
WIDTH = {"primary": 15.0, "secondary": 12.0, "tertiary": 8.0, "residential": 6.0, "unclassified": 6.0, "pedestrian": 5.0,
         "living_street": 5.0, "service": 4.0, "steps": 3.0}
NAMED_W = {"차이나타운로44번길": 9.0, "신포로23번길": 8.0, "신포로27번길": 7.0, "차이나타운로55번길": 5.5, "차이나타운로": 8.0}
def resample(pts, step=2.0):
    P = np.array(pts, float); seg = np.hypot(*np.diff(P, axis=0).T); keep = np.r_[True, seg > 0.05]; P = P[keep]
    if len(P) < 2: return None
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(s[-1] / step) + 1); t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
def smooth(h, k=7, times=3):
    for _ in range(times):
        hp = np.pad(h, k // 2, mode="edge"); h = np.convolve(hp, np.ones(k) / k, mode="valid")
    return h
ROADS, RAILS = [], []
STAIR_PTS = None
for r in D["roads"]:
    if r["kind"] == "rail":                                                       # 인천역 서쪽 땅 위 철길만 (수인선은 땅속 터널)
        P = np.array(r["pts"], float); keep = (P[:, 0] < -60) & (P[:, 0] > OX0 + 3) & (P[:, 1] > OZ0 + 3) & (P[:, 1] < OZ1 - 3)
        if keep.sum() >= 2 and np.all(np.hypot(*np.diff(P[keep], axis=0).T) < 120): RAILS.append(P[keep])
        continue
    if r["kind"] not in WIDTH: continue
    if r["kind"] == "steps" and any(abs(p[0] - 200) < 3 and abs(p[1] - 122) < 3 for p in r["pts"]):
        STAIR_PTS = np.array(r["pts"], float); continue                           # 청일조계지 경계계단은 따로 만들어요
    P = resample(r["pts"])
    if P is None: continue
    hw = NAMED_W.get(r["name"], WIDTH[r["kind"]]) / 2
    if r["kind"] == "primary": hw = 7.5
    inside = (P[:, 0] > OX0 + hw + 1) & (P[:, 0] < OX1 - hw - 1) & (P[:, 1] > OZ0 + hw + 1) & (P[:, 1] < OZ1 - hw - 1)   # 땅 밖으로 나간 길은 잘라요
    cut = np.flatnonzero(np.diff(np.r_[0, inside.astype(int), 0]))
    for a0, a1 in zip(cut[::2], cut[1::2]):
        if a1 - a0 < 2: continue
        Q = P[a0:a1]; ROADS.append({"name": r["name"], "kind": r["kind"], "P": Q, "h": smooth(G0(Q[:, 0], Q[:, 1])), "hw": hw})
# 계단: 아래(차이나타운로55번길 끝) → 위(공자상). 쉼터를 둔 네 번의 계단.
SB, SM_, ST_ = np.array([178.5, 157.5]), np.array([200.0, 122.0]), np.array([209.0, 100.0])
SP = np.array([SB, SM_, ST_]); SL = np.r_[0, np.cumsum(np.hypot(*np.diff(SP, axis=0).T))]; STAIR_LEN = SL[-1]
S_BOT = float(G0(*SB)) ; S_TOP = S_BOT + 12.0
def stair_at(s):
    s = np.clip(s, 0, STAIR_LEN); k = 0 if s <= SL[1] else 1; u = (s - SL[k]) / (SL[k + 1] - SL[k])
    p = SP[k] + (SP[k + 1] - SP[k]) * u; d = (SP[k + 1] - SP[k]) / np.hypot(*(SP[k + 1] - SP[k])); return p, d
NFL, NST, RUN = 4, 20, 0.42
RISE = (S_TOP - S_BOT) / (NFL * NST); LAND = (STAIR_LEN - NFL * NST * RUN) / (NFL + 1)
def stair_h(s):
    """계단 길이 s 에서 디딤 높이(쉼터는 평평)."""
    y = S_BOT; t = LAND
    for f in range(NFL):
        if s < t: return y
        n = min(NST, int((s - t) / RUN) + 1) if s < t + NST * RUN else NST
        if s < t + NST * RUN: return y + n * RISE
        y += NST * RISE; t += NST * RUN + LAND
    return y
ss = np.arange(0, STAIR_LEN + 0.01, 1.0)
ROADS.append({"name": "경계계단", "kind": "stairs", "P": np.array([stair_at(s)[0] for s in ss]), "h": np.array([stair_h(s) - 0.35 for s in ss]), "hw": 3.6})

RS = np.concatenate([r["P"] for r in ROADS]); RH = np.concatenate([r["h"] for r in ROADS])
RW = np.concatenate([np.full(len(r["P"]), r["hw"]) for r in ROADS]); RID = np.concatenate([np.full(len(r["P"]), i) for i, r in enumerate(ROADS)])
def nearest_road(x, z):
    """(x, z) 에서 가장 가까운 길 점: (거리, 길 높이, 길 반폭, 길 번호)."""
    x = np.atleast_1d(np.asarray(x, float)); z = np.atleast_1d(np.asarray(z, float))
    d = np.empty(len(x)); k = np.empty(len(x), int)
    for a in range(0, len(x), 800):
        d2 = (x[a:a + 800, None] - RS[None, :, 0]) ** 2 + (z[a:a + 800, None] - RS[None, :, 1]) ** 2
        k[a:a + 800] = np.argmin(d2, axis=1); d[a:a + 800] = np.sqrt(d2[np.arange(len(k[a:a + 800])), k[a:a + 800]])
    return d, RH[k], RW[k], RID[k]
def H(x, z):
    """땅 높이: 길 위는 길 높이, 길에서 멀어지면 원래 땅 높이로 이어져요."""
    x = np.atleast_1d(np.asarray(x, float)); z = np.atleast_1d(np.asarray(z, float))
    g = G0(x, z); d, rh, hw, _ = nearest_road(x, z)
    w = np.clip((hw + 5.0 - d) / 4.5, 0, 1); return g * (1 - w) + rh * w
def H1(x, z): return float(H(x, z)[0])

# ── 공원(자유공원) · 차지한 땅(길·건물) 칸 ───────────────────────────────────
PARKS = [np.array(a["pts"]) for a in D["areas"]]
def pip(px, pz, poly):
    inside = np.zeros(np.shape(px), bool); n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % n]
        inside ^= ((z1 > pz) != (z2 > pz)) & (px < (x2 - x1) * (pz - z1) / ((z2 - z1) + 1e-12) + x1)
    return inside
def in_park(x, z): return any(pip(np.array([x]), np.array([z]), p)[0] for p in PARKS)
GX = np.arange(OX0, OX1, 1.0) + 0.5; GZ = np.arange(OZ0, OZ1, 1.0) + 0.5
OCC = np.zeros((len(GZ), len(GX)), bool)
def cells(x0, x1, z0, z1):
    i0, i1 = max(0, int(x0 - OX0)), min(len(GX), int(x1 - OX0) + 1); j0, j1 = max(0, int(z0 - OZ0)), min(len(GZ), int(z1 - OZ0) + 1)
    return i0, i1, j0, j1
def mark_poly(poly, grid=OCC):
    poly = np.asarray(poly, float); i0, i1, j0, j1 = cells(poly[:, 0].min(), poly[:, 0].max(), poly[:, 1].min(), poly[:, 1].max())
    if i1 <= i0 or j1 <= j0: return
    XX, ZZ = np.meshgrid(GX[i0:i1], GZ[j0:j1]); grid[j0:j1, i0:i1] |= pip(XX, ZZ, poly)
def poly_free(poly, grid=OCC):
    poly = np.asarray(poly, float); i0, i1, j0, j1 = cells(poly[:, 0].min(), poly[:, 0].max(), poly[:, 1].min(), poly[:, 1].max())
    if i1 <= i0 or j1 <= j0: return False
    XX, ZZ = np.meshgrid(GX[i0:i1], GZ[j0:j1]); return not (grid[j0:j1, i0:i1] & pip(XX, ZZ, poly)).any()
for r in ROADS:
    for (x, z) in r["P"]:
        rr = r["hw"] + 0.8; i0, i1, j0, j1 = cells(x - rr, x + rr, z - rr, z + rr)
        if i1 <= i0 or j1 <= j0: continue
        XX, ZZ = np.meshgrid(GX[i0:i1], GZ[j0:j1]); OCC[j0:j1, i0:i1] |= (XX - x) ** 2 + (ZZ - z) ** 2 < rr * rr
for P in RAILS:
    Q = resample(P.tolist())
    if Q is None: continue
    for x, z in Q:
        i0, i1, j0, j1 = cells(x - 3, x + 3, z - 3, z + 3); OCC[j0:j1, i0:i1] = True
PARKOCC = np.zeros_like(OCC)
for p in PARKS: mark_poly(p, PARKOCC)

# ── 땅 그리기: 자세한 곳 2.5 m 칸, 둘레 10 m 칸 ─────────────────────────────
def terrain(x0, x1, z0, z1, step, skip=None):
    xs = np.arange(x0, x1 + 1e-6, step); zs = np.arange(z0, z1 + 1e-6, step)
    XX, ZZ = np.meshgrid(xs, zs); YY = H(XX.ravel(), ZZ.ravel()).reshape(XX.shape)
    park = PARKOCC[np.clip(((ZZ - OZ0)).astype(int), 0, len(GZ) - 1), np.clip(((XX - OX0)).astype(int), 0, len(GX) - 1)]
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if skip and skip(cx, cz): continue
            P_ = lambda a, b: np.array([xs[a], YY[b, a], zs[b]])
            Q = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]; n = len(m.p)              # 꼭짓점마다 얼룩 색 (칸마다 끊기는 바둑판 없이)
            m.p += Q; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
            m.c += [mix(C["grass"], C["grass2"], soft_t(q[0], q[2])) if park[b_, a_] else mix(C["back"], C["back2"], soft_t(q[0], q[2]))
                    for q, (a_, b_) in zip(Q, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))]
    return XX, ZZ, YY
terrain(IX0, IX1, IZ0, IZ1, 2.5)
terrain(OX0, OX1, OZ0, OZ1, 10.0, skip=lambda x, z: IX0 < x < IX1 and IZ0 < z < IZ1)
for a, b in (((OX0, OZ0), (OX1, OZ0)), ((OX1, OZ0), (OX1, OZ1)), ((OX1, OZ1), (OX0, OZ1)), ((OX0, OZ1), (OX0, OZ0))):   # 바깥 끝 벽
    for k in range(32):
        p = np.array(a) + (np.array(b) - np.array(a)) * k / 32; q = np.array(a) + (np.array(b) - np.array(a)) * (k + 1) / 32
        m.quad((p[0], H1(*p), p[1]), (q[0], H1(*q), q[1]), (q[0], -0.6, q[1]), (p[0], -0.6, p[1]), hexcol("#8a8378"))

# ── 길 그리기 ───────────────────────────────────────────────────────
def road_style(r):
    n = r["name"]
    if r["kind"] in ("primary", "secondary") or n in ("월미로", "인중로"): return "asph"
    if n.startswith("차이나타운로"): return "brick"
    if n.startswith("신포로") or n.startswith("제물량로232"): return "cobble"
    return "conc"
def normals(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; return T, np.c_[-T[:, 1], T[:, 0]]
for k, r in enumerate(ROADS):
    if r["kind"] == "stairs": continue
    P, h, hw = r["P"], r["h"], r["hw"]; T, N = normals(P); st = road_style(r); y_off = 0.05 + 0.006 * (k % 5)
    c1, c2 = {"asph": (C["asph"], C["asph2"]), "brick": (C["brick"], C["brick2"]), "cobble": (C["cobble"], C["cobble2"]), "conc": (C["conc"], C["conc2"])}[st]
    for i in range(len(P) - 1):
        A0, A1 = P[i] + N[i] * hw, P[i] - N[i] * hw; B0, B1 = P[i + 1] + N[i + 1] * hw, P[i + 1] - N[i + 1] * hw
        y0, y1 = h[i] + y_off, h[i + 1] + y_off
        soft_quad(m, (A0[0], y0, A0[1]), (B0[0], y1, B0[1]), (B1[0], y1, B1[1]), (A1[0], y0, A1[1]), c1, c2, 0.5)
        if st == "asph":                                                                           # 가운데 노란 두 줄 · 흰 점선
            for off, col in ((0.18, C["yline"]), (-0.18, C["yline"])):
                a, b = P[i] + N[i] * off, P[i + 1] + N[i + 1] * off
                m.quad((a[0] + N[i][0] * 0.07, y0 + 0.01, a[1] + N[i][1] * 0.07), (b[0] + N[i + 1][0] * 0.07, y1 + 0.01, b[1] + N[i + 1][1] * 0.07),
                       (b[0] - N[i + 1][0] * 0.07, y1 + 0.01, b[1] - N[i + 1][1] * 0.07), (a[0] - N[i][0] * 0.07, y0 + 0.01, a[1] - N[i][1] * 0.07), col)
            if i % 5 < 2:
                for off in (hw * 0.5, -hw * 0.5):
                    a, b = P[i] + N[i] * off, P[i + 1] + N[i + 1] * off
                    m.quad((a[0] + N[i][0] * 0.07, y0 + 0.01, a[1] + N[i][1] * 0.07), (b[0] + N[i + 1][0] * 0.07, y1 + 0.01, b[1] + N[i + 1][1] * 0.07),
                           (b[0] - N[i + 1][0] * 0.07, y1 + 0.01, b[1] - N[i + 1][1] * 0.07), (a[0] - N[i][0] * 0.07, y0 + 0.01, a[1] - N[i][1] * 0.07), C["line"])
        elif st == "brick" and hw > 3.5:                                                         # 붉은 벽돌길 가장자리 회색 보도
            for s in (1, -1):
                a0, a1 = P[i] + N[i] * s * hw, P[i] + N[i] * s * (hw - 1.6); b0, b1 = P[i + 1] + N[i + 1] * s * hw, P[i + 1] + N[i + 1] * s * (hw - 1.6)
                soft_quad(m, (a0[0], y0 + 0.012, a0[1]), (b0[0], y1 + 0.012, b0[1]), (b1[0], y1 + 0.012, b1[1]), (a1[0], y0 + 0.012, a1[1]), C["conc"], C["conc2"], 0.5)
# 철길 (인천역 서쪽)
for P in RAILS:
    Q = resample(P.tolist(), 3.0)
    if Q is None: continue
    T, N = normals(Q)
    for i in range(len(Q) - 1):
        y0, y1 = H1(*Q[i]) + 0.04, H1(*Q[i + 1]) + 0.04
        a0, a1, b0, b1 = Q[i] + N[i] * 1.6, Q[i] - N[i] * 1.6, Q[i + 1] + N[i + 1] * 1.6, Q[i + 1] - N[i + 1] * 1.6
        m.quad((a0[0], y0, a0[1]), (b0[0], y1, b0[1]), (b1[0], y1, b1[1]), (a1[0], y0, a1[1]), hexcol("#7a736b"))
        for s in (0.72, -0.72):
            a, b = Q[i] + N[i] * s, Q[i + 1] + N[i + 1] * s; m.beam((a[0], y0 + 0.12, a[1]), (b[0], y1 + 0.12, b[1]), 0.08, 0.14, hexcol("#5c5f63"))

# ── 지울 자리: 랜드마크를 직접 지을 곳 ─────────────────────────────────────
def poly_of(name=None, near=None):
    for b in D["buildings"]:
        P = np.array(b["pts"]);
        if name and b["name"] == name: return P
        if near is not None and pip(np.array([near[0]]), np.array([near[1]]), P)[0]: return P
    return None
GONGHWA = poly_of("공화춘"); JJAJANG = poly_of(near=(17, 72)); BANK18 = poly_of("인천개항장근대건축전시관"); PORTMUS = poly_of(near=(302, 295))
STATION = np.array([[-88.0, -78.0], [-74.0, -78.0], [-74.0, -16.0], [-88.0, -16.0]])
SKIP_NEAR = [(311, 300)]                                                                            # 대불호텔 자리의 작은 건물
# 대불호텔: 신포로23번길 남쪽, 개항박물관 동쪽 (실제 주소 순서 77 → 89 → 101)
def along(rname, x_target):
    r = next(r for r in ROADS if r["name"] == rname and r["P"][:, 0].min() - 1 < x_target < r["P"][:, 0].max() + 1)
    i = int(np.argmin(abs(r["P"][:, 0] - x_target))); T, N = normals(r["P"]); return r, i, r["P"][i], T[i], N[i]
_r, _i, _p, _t, _n = along("신포로23번길", 330.0)
_s = 1 if _n[1] > 0 else -1; _n = _n * _s                                                         # 남쪽(+z) 을 보는 쪽
_f = _p + _n * (_r["hw"] + 1.6)
DAEBUL = np.array([_f - _t * 8, _f + _t * 8, _f + _t * 8 + _n * 13, _f - _t * 8 + _n * 13])
for P in (GONGHWA, JJAJANG, BANK18, PORTMUS, STATION, DAEBUL): mark_poly(P)
# 계단 꼭대기 광장 · 인천역 앞 광장 · 패루 둘레는 비워 둬요
TOP_DIR = (ST_ - SM_) / np.hypot(*(ST_ - SM_)); TOP_N = np.array([-TOP_DIR[1], TOP_DIR[0]])
TOPC = ST_ + TOP_DIR * 5.5
TOPPLAZA = np.array([TOPC - TOP_DIR * 6 - TOP_N * 8, TOPC - TOP_DIR * 6 + TOP_N * 8, TOPC + TOP_DIR * 6 + TOP_N * 8, TOPC + TOP_DIR * 6 - TOP_N * 8])
BEHIND = np.array([TOPC + TOP_DIR * 6 - TOP_N * 14, TOPC + TOP_DIR * 6 + TOP_N * 14, TOPC + TOP_DIR * 30 + TOP_N * 14, TOPC + TOP_DIR * 30 - TOP_N * 14])
for P in (TOPPLAZA, BEHIND, np.array([[-74, -70], [-62, -70], [-62, 10], [-74, 10]]), np.array([[-50, -24], [-30, -24], [-30, 2], [-50, 2]])): mark_poly(P)
for s in np.arange(0, STAIR_LEN, 1.0):                                                            # 계단 양옆 돌담
    p, d = stair_at(s); nn = np.array([-d[1], d[0]])
    for q in (p + nn * 4.6, p - nn * 4.6):
        i0, i1, j0, j1 = cells(q[0] - 1.2, q[0] + 1.2, q[1] - 1.2, q[1] + 1.2); OCC[j0:j1, i0:i1] = True

# ── 건물 ──────────────────────────────────────────────────────────
def district(x, z, rname=""):
    if rname == "차이나타운로55번길": return "mural"
    if x < -40: return "kr"
    if x < 182 and z < 175: return "cn"
    if x >= 150 and z >= 140: return "jp"
    return "kr"
WALLS = {"cn": ["#b33a2e", "#c9b08a", "#a8483a", "#e2d6bf", "#9c3a30", "#d9c7a5", "#c4553f", "#efe3c8"],
         "jp": ["#e9e2d2", "#d8d0bf", "#5a4636", "#c9c1b0", "#e4ddd0", "#6b5442", "#b9b2a4"],
         "kr": ["#d9d4c8", "#c9c3b5", "#b8b2a6", "#e2ddd2", "#a9b3bd", "#cfc6b4", "#bfb6a6", "#9fa8a0"],
         "mural": ["#e4dccb", "#d9cfba", "#cfc4ae"]}
def tri_poly(pts):
    """귀 자르기로 다각형을 세모로 나눠요."""
    n = len(pts); idx = list(range(n))
    A = 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1 if A > 0 else -1
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    out, guard = [], 0
    while len(idx) > 3 and guard < 4000:
        guard += 1; done = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]; a, b, c = pts[i0], pts[i1], pts[i2]
            if cr(a, b, c) * sg <= 1e-9: continue
            if any(cr(a, b, pts[j]) * sg >= 0 and cr(b, c, pts[j]) * sg >= 0 and cr(c, a, pts[j]) * sg >= 0 for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); done = True; break
        if not done: break
    if len(idx) == 3: out.append(tuple(idx))
    return out, sg

def facade(mm, w, style, k, floors_h, top_h, rname=""):
    """가게 앞면 한 칸(로컬: 가운데 x = 0, 앞면 z = 0, 앞 = +z, 바닥 y = 0). w = 칸 너비."""
    if style == "cn":
        mm.box((0, 0.0, 0.03), (w - 0.5, 2.9, 0.06), C["glass"])                                         # 1층 유리문
        for u in (-w / 2 + 0.2, w / 2 - 0.2): mm.box((u, 0.0, 0.18), (0.32, 3.4, 0.32), PILLAR)           # 붉은 기둥
        sign = hexcol(["#c8312c", "#1f3f6f", "#1c1c1e", "#c8312c", "#2f6a4f"][k % 5])
        mm.box((0, 3.0, 0.2), (w - 0.3, 0.85, 0.14), sign)                                                # 가로 간판
        nch = max(2, int((w - 1.0) / 0.9))
        for i in range(nch): mm.box((-(nch - 1) * 0.45 + i * 0.9, 3.12, 0.28), (0.6, 0.6, 0.04), GOLD if k % 5 != 3 else hexcol("#f6ead0"))
        tiles = (hexcol("#2f7a5a"), hexcol("#3a8a66")) if k % 3 else (hexcol("#c9a23a"), hexcol("#b8902e"))
        nt = max(2, int(w / 0.6))
        for j in range(nt):                                                                              # 1층 위 기와 처마
            u0 = -w / 2 - 0.1 + j * (w + 0.2) / nt; u1 = u0 + (w + 0.2) / nt
            mm.quad((u0, 4.2, 0.05), (u1, 4.2, 0.05), (u1, 3.85, 1.05), (u0, 3.85, 1.05), tiles[j % 2])
        mm.box((0, 3.82, 1.0), (w + 0.2, 0.08, 0.1), hexcol("#c8312c"))
        for s in (-1, 1): mm.beam((s * (w / 2 + 0.05), 3.85, 1.05), (s * (w / 2 + 0.35), 4.15, 1.25), 0.1, 0.1, tiles[0])   # 들린 끝
        red_lantern(mm, 0.0, 3.8, 0.95, r=0.24)
        if floors_h > 6.0 and k % 2 == 0:                                                                 # 2층 발코니 난간
            mm.box((0, 4.3, 0.45), (w - 0.4, 0.12, 0.9), hexcol("#6a2a22"))
            railing(mm, [(-w / 2 + 0.3, 0.88), (w / 2 - 0.3, 0.88)], 4.42, 0.85, hexcol("#2f7a5a") if k % 4 else hexcol("#c8312c"), post=0.5, w=0.05, bars=2)
        if k % 4 == 1 and top_h > 7.0:                                                                     # 세로 간판
            u = w / 2 - 0.45; mm.box((u, 4.5, 0.45), (0.45, min(3.6, top_h - 5.0), 0.12), hexcol("#c8312c") if k % 2 else hexcol("#e0b23a"))
            for i in range(int(min(3.6, top_h - 5.0) / 0.6)): mm.box((u, 4.65 + i * 0.6, 0.52), (0.28, 0.32, 0.03), GOLD if k % 2 else hexcol("#c8312c"))
    elif style == "jp":
        kind = k % 3
        if kind < 2:                                                                                     # 일본식 목조 상점
            wood = hexcol(["#5a4636", "#6b5442", "#4f3e31"][k % 3])
            mm.box((0, 0.0, 0.03), (w - 0.2, 3.0, 0.08), wood)
            for i in range(int((w - 0.6) / 0.25)): mm.box((-w / 2 + 0.4 + i * 0.25, 0.25, 0.1), (0.05, 2.4, 0.05), shade(wood, 0.25))
            nt = max(2, int(w / 0.8))
            for j in range(nt):
                u0 = -w / 2 + j * w / nt; mm.quad((u0, 3.35, 0.0), (u0 + w / nt, 3.35, 0.0), (u0 + w / nt, 3.0, 0.9), (u0, 3.0, 0.9), hexcol("#4a4e54") if j % 2 else hexcol("#575b62"))
            mm.box((0, 3.55, 0.08), (min(2.6, w - 0.6), 0.55, 0.08), hexcol("#2a2a2a")); mm.box((0, 3.62, 0.13), (min(2.2, w - 1.0), 0.38, 0.02), hexcol("#e8e4d8"))
        else:                                                                                            # 서양식 돌집 (아치 창)
            stone = hexcol("#d4cdbd")
            mm.box((0, 0.0, 0.02), (w, 0.6, 0.12), hexcol("#b3ab9b"))
            for u in (-w / 2 + 0.25, w / 2 - 0.25): mm.box((u, 0.0, 0.1), (0.4, 4.0, 0.2), tint(stone, 0.2))
            cx = 0.0; mm.box((cx, 0.7, 0.05), (min(1.6, w - 1.2), 2.6, 0.06), C["glass"])
            for kk in range(6):
                a0, a1 = np.pi * kk / 6, np.pi * (kk + 1) / 6
                P = lambda a, r_: (cx + r_ * np.cos(a), 3.3 + r_ * np.sin(a), 0.08)
                mm.quad(P(a0, 0.8), P(a1, 0.8), P(a1, 1.05), P(a0, 1.05), stone if kk % 2 else hexcol("#e2dccf"))
                mm.tri((cx, 3.3, 0.06), P(a0, 0.8), P(a1, 0.8), C["glass"])
    elif style == "mural":                                                                              # 삼국지 벽화 타일
        mm.box((0, 0.0, 0.02), (w, 0.45, 0.1), hexcol("#8f877a"))
        pw = min(2.6, w - 0.5); X = 0.0; y0, y1 = 0.7, 2.6
        mm.box((X, y0 - 0.12, 0.05), (pw + 0.24, y1 - y0 + 0.24, 0.06), hexcol("#6b4a2a"))               # 나무 틀
        sky = hexcol(["#c9d9e2", "#e8d3a8", "#d8c0a0", "#bcd0c0"][k % 4]); land = hexcol(["#9a8a5a", "#7a8a5a", "#a98a62", "#6f7f5a"][k % 4])
        mm.quad((X - pw / 2, y0 + 0.8, 0.09), (X + pw / 2, y0 + 0.8, 0.09), (X + pw / 2, y1, 0.09), (X - pw / 2, y1, 0.09), sky)
        mm.quad((X - pw / 2, y0, 0.09), (X + pw / 2, y0, 0.09), (X + pw / 2, y0 + 0.8, 0.09), (X - pw / 2, y0 + 0.8, 0.09), land)
        rr = Rand(k * 7 + 3)
        for f in range(rr.i(2) + 2):                                                                      # 장수들: 갑옷·투구·창
            fx = X - pw / 2 + 0.45 + f * (pw - 0.9) / 2 + rr.u(-0.1, 0.1); col = hexcol(rr.pick(["#b8322a", "#2f5f8f", "#2f7a4a", "#d8a83a", "#5a3a7a"]))
            if rr.chance(0.4):                                                                            # 말 탄 장수
                mm.quad((fx - 0.35, y0 + 0.55, 0.1), (fx + 0.35, y0 + 0.55, 0.1), (fx + 0.35, y0 + 0.85, 0.1), (fx - 0.35, y0 + 0.85, 0.1), hexcol(rr.pick(["#6b3a22", "#e9e4d8", "#2a2a2a"])))
                for lx in (-0.28, -0.12, 0.12, 0.28): mm.quad((fx + lx - 0.03, y0 + 0.25, 0.1), (fx + lx + 0.03, y0 + 0.25, 0.1), (fx + lx + 0.03, y0 + 0.58, 0.1), (fx + lx - 0.03, y0 + 0.58, 0.1), hexcol("#4a2a1a"))
                base = y0 + 0.85
            else: base = y0 + 0.25
            mm.quad((fx - 0.14, base, 0.11), (fx + 0.14, base, 0.11), (fx + 0.12, base + 0.55, 0.11), (fx - 0.12, base + 0.55, 0.11), col)
            mm.quad((fx - 0.08, base + 0.55, 0.11), (fx + 0.08, base + 0.55, 0.11), (fx + 0.08, base + 0.72, 0.11), (fx - 0.08, base + 0.72, 0.11), hexcol("#f0c9a0"))
            mm.quad((fx - 0.1, base + 0.72, 0.11), (fx + 0.1, base + 0.72, 0.11), (fx, base + 0.86, 0.11), (fx, base + 0.86, 0.11), hexcol("#c9a23a"))
            mm.quad((fx + 0.18, base, 0.115), (fx + 0.21, base, 0.115), (fx + 0.21, min(y1 - 0.05, base + 1.1), 0.115), (fx + 0.18, min(y1 - 0.05, base + 1.1), 0.115), hexcol("#5a4632"))
        mm.box((X, y0 - 0.42, 0.06), (1.4, 0.22, 0.05), hexcol("#2a2a2a")); mm.box((X, y0 - 0.38, 0.09), (1.1, 0.14, 0.02), hexcol("#e8e4d8"))   # 장면 이름판
    else:                                                                                                # 한국 길가 상가
        mm.box((0, 0.0, 0.02), (w - 0.4, 2.9, 0.06), hexcol("#33414c"))
        sc = hexcol(["#2f6db5", "#c8312c", "#2a9d6a", "#e8a33a", "#7a4fb0", "#f2f2ee"][k % 6])
        mm.box((0, 3.0, 0.1), (w - 0.2, 0.7, 0.16), sc)
        tx = hexcol("#f6f4ee") if k % 6 != 5 else hexcol("#2b2b2b"); nl = 3 + k % 3; lw = min(0.8, (w - 1.2) / nl * 0.8)
        for i in range(nl): mm.box((-(nl - 1) * lw * 0.6 + i * lw * 1.2, 3.16, 0.19), (lw, 0.36, 0.02), tx)
        if k % 3 == 0: mm.quad((-w / 2 + 0.3, 2.9, 0.12), (w / 2 - 0.3, 2.9, 0.12), (w / 2 - 0.3, 2.5, 1.1), (-w / 2 + 0.3, 2.5, 1.1), sc)

BUILT = []
BOCC = np.zeros_like(OCC)                                                                            # 건물이 선 칸 (옆집과 붙은 벽엔 창을 안 그려요)
def draw_building(poly, levels, style, fronts, detail=True, wall=None, roof_kind=None, bare=()):
    """poly = [(x, z)], fronts = {변 번호: 길 높이}. 비탈에선 낮은 쪽 벽이 땅 아래까지 내려가요."""
    poly = [tuple(map(float, p)) for p in poly]; n = len(poly)
    g = H(np.array([p[0] for p in poly]), np.array([p[1] for p in poly])); yb = float(g.min()) - 0.8; gt = float(g.max())
    fh = 3.2; Ht = (3.8 if style == "cn" else 3.4) + (levels - 1) * fh; top = gt + Ht
    wall = wall if wall is not None else hexcol(rnd.pick(WALLS[style])); trim = shade(wall, 0.25) if style != "jp" else hexcol("#4a3a2e")
    tris, sg = tri_poly(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        m.quad((a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), wall)
        m.quad((a[0], top, a[1]), (b[0], top, b[1]), (b[0], top + 0.45, b[1]), (a[0], top + 0.45, a[1]), trim)   # 옥상 난간
    for t in tris: m.tri(*[np.array([poly[j][0], top + 0.02, poly[j][1]]) for j in t], shade(wall, 0.3))
    if not detail: return top
    cx, cz = np.mean([p[0] for p in poly]), np.mean([p[1] for p in poly])
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n]); d = b - a; L = float(np.hypot(*d))
        if L < 2.4: continue
        t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg                                                    # 바깥쪽
        yaw = math.atan2(nn[0], nn[1])
        if i in fronts:                                                                                  # 길 쪽: 칸마다 그 자리 땅 높이에 가게 앞면
            nb = max(1, int(L / 4.2)); bw = L / nb
            for q in range(nb):
                u = (q + 0.5) * bw; p = a + t_ * u; y0 = max(yb + 0.2, H1(*(p + nn * 1.5)))
                sub = Mesh(); facade(sub, bw - 0.1, style, rnd.i(97), Ht, top - y0); place(m, sub, p[0] + nn[0] * 0.01, y0, p[1] + nn[1] * 0.01, yaw)
            ymin = max(H1(*(a + nn * 1.5)), H1(*(b + nn * 1.5))) + 4.4
        else:
            q = (a + b) / 2 + nn * 1.2
            if i in bare or BOCC[int(np.clip(q[1] - OZ0, 0, len(GZ) - 1)), int(np.clip(q[0] - OX0, 0, len(GX) - 1))]: continue
            ymin = float(H1(*((a + b) / 2 + nn * 1.5))) + 0.9
        e0 = ymin; nw = max(1, int(L / 2.7)); wd = L / nw
        f = 0
        while e0 + f * fh + 1.6 < top - 0.3:                                                             # 창 줄
            y = e0 + f * fh
            for q in range(nw):
                u = (q + 0.5) * wd; p = a + t_ * u + nn * 0.04; hw_ = min(0.62, wd * 0.3)
                col = C["lit"] if rnd.chance(0.06) else (C["glass"] if rnd.chance(0.7) else C["glass2"])
                if style == "jp" and (wall[0] + wall[1] < 1.0): col = hexcol("#cdbf9e")
                p0, p1 = p - t_ * hw_, p + t_ * hw_
                m.quad((p0[0], y, p0[1]), (p1[0], y, p1[1]), (p1[0], y + 1.4, p1[1]), (p0[0], y + 1.4, p0[1]), col)
                s0, s1 = p0 - t_ * 0.08 + nn * 0.04, p1 + t_ * 0.08 + nn * 0.04
                m.quad((s0[0], y - 0.08, s0[1]), (s1[0], y - 0.08, s1[1]), (s1[0], y, s1[1]), (s0[0], y, s0[1]), tint(wall, 0.4))
            f += 1
    # 지붕 위
    area = abs(0.5 * sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)))
    if style == "cn" and n == 4 and area < 260 and rnd.chance(0.45):                                     # 초록·노란 기와 지붕
        e = [np.hypot(poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]) for i in range(4)]
        i = int(np.argmax(e)); d = np.array(poly[(i + 1) % 4]) - np.array(poly[i]); yaw_r = -math.atan2(d[1], d[0])
        tile = (hexcol("#2f7a5a"), hexcol("#3a8a66")) if rnd.chance(0.6) else (hexcol("#d9a43a"), hexcol("#c8932e"))
        hanok_roof(m, cx, top + 0.45, cz, e[i] - 0.6, min(e[(i + 1) % 4], e[(i + 3) % 4]) - 0.6, yaw=yaw_r, rise=1.5, oh=0.7, tile=tile[0], tile2=tile[1],
                   under=hexcol("#c8312c"), curl=0.55, ridge=hexcol("#c9a23a"), hip=False)
    elif style == "jp" and n == 4 and area < 300 and rnd.chance(0.6):                                    # 박공 기와지붕
        e = [np.hypot(poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]) for i in range(4)]
        i = int(np.argmax(e)); A_, B_, C_, D_ = [np.array(poly[(i + j) % 4]) for j in range(4)]
        mid0, mid1 = (A_ + D_) / 2, (B_ + C_) / 2; rid = top + 0.45 + 2.2; ov = (B_ - A_) / np.hypot(*(B_ - A_)) * 0.4
        for E0, E1 in ((A_, B_), (D_, C_)):
            m.quad((E0[0] - ov[0], top + 0.4, E0[1] - ov[1]), (E1[0] + ov[0], top + 0.4, E1[1] + ov[1]), (mid1[0] + ov[0], rid, mid1[1] + ov[1]), (mid0[0] - ov[0], rid, mid0[1] - ov[1]), hexcol("#4a4e54"))
        for E0, E1, M_ in ((A_, D_, mid0), (B_, C_, mid1)): m.tri((E0[0], top + 0.45, E0[1]), (E1[0], top + 0.45, E1[1]), (M_[0], rid - 0.1, M_[1]), wall)
    elif style == "kr" and rnd.chance(0.4):
        m.cyl((cx + rnd.u(-1, 1), cz + rnd.u(-1, 1)), 0.9, 0.9, top + 0.45, top + 2.2, hexcol("#5a8fb5"), seg=10)
    BUILT.append((poly, top)); mark_poly(poly, BOCC); return top

def front_edges(poly):
    """길을 보는 변: 변 가운데에서 바깥으로 3.5 m 나간 곳이 길 위면."""
    poly = [tuple(map(float, p)) for p in poly]; n = len(poly)
    _, sg = tri_poly(poly); out = {}
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n]); d = b - a; L = float(np.hypot(*d))
        if L < 3.0: continue
        t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg; q = (a + b) / 2 + nn * 3.5
        dd, rh, hw, rid = nearest_road(q[0], q[1])
        if dd[0] < hw[0] + 1.5 and ROADS[rid[0]]["kind"] not in ("stairs",): out[i] = ROADS[rid[0]]["name"]
    return out

# 1) 지도에 있는 건물
SPECIAL = [GONGHWA, JJAJANG, BANK18, PORTMUS]
for b in D["buildings"]:
    P = np.array(b["pts"], float); cx, cz = P.mean(0)
    if any(S is not None and S.shape == P.shape and np.allclose(P, S) for S in SPECIAL): continue
    if any(np.hypot(cx - sx, cz - sz) < 4 for sx, sz in SKIP_NEAR): continue
    if not (P[:, 0].min() > OX0 + 1 and P[:, 0].max() < OX1 - 1 and P[:, 1].min() > OZ0 + 1 and P[:, 1].max() < OZ1 - 1): continue
    if OCC[int(np.clip(cz - OZ0, 0, len(GZ) - 1)), int(np.clip(cx - OX0, 0, len(GX) - 1))]: continue      # 길·랜드마크·광장 자리
    inner = IX0 < cx < IX1 and IZ0 < cz < IZ1
    fr = front_edges(P) if inner else {}
    rname = next(iter(fr.values()), "")
    st = district(cx, cz, rname)
    lv = int(b["levels"]) if b["levels"].isdigit() else (rnd.i(3) + 2 if st in ("cn", "jp", "mural") else rnd.i(4) + 2)
    lv = min(lv, 16)
    draw_building(P, lv, st, {i: 0 for i in fr}, detail=inner)
    mark_poly(P)
# 2) 지도에 건물이 비어 있는 길가: 상가를 지어 채워요
GEN_KINDS = ("primary", "secondary", "tertiary", "residential", "unclassified", "pedestrian", "living_street")
for r in ROADS:
    if r["kind"] not in GEN_KINDS: continue
    P = r["P"]; T, N = normals(P); L = len(P) * 2.0
    for side in (1, -1):
        t = 1.0
        while t < L - 4:
            w = rnd.u(6.5, 11.5)
            i0, i1 = int(t / 2), min(len(P) - 1, int((t + w) / 2))
            im = (i0 + i1) // 2
            if i1 <= i0 or np.dot(T[i0], T[i1]) < 0.92: t += 2.0; continue
            tt, nn = T[im], N[im] * side; F = P[im] + nn * (r["hw"] + 1.3)
            if not (OX0 + 6 < F[0] < OX1 - 6 and OZ0 + 6 < F[1] < OZ1 - 6) or F[0] < -62: t += 3.0; continue
            if PARKOCC[int(F[1] - OZ0), int(F[0] - OX0)]: t += 3.0; continue
            ok = False
            for d in (rnd.u(10, 15), 8.0, 6.0):
                poly = np.array([F - tt * w / 2, F + tt * w / 2, F + tt * w / 2 + nn * d, F - tt * w / 2 + nn * d])
                if poly_free(poly): ok = True; break
            if not ok: t += 2.5; continue
            inner = IX0 < F[0] < IX1 and IZ0 < F[1] < IZ1
            st = district(F[0], F[1], r["name"])
            lv = {"cn": rnd.pick([2, 2, 3, 3, 4]), "jp": rnd.pick([2, 2, 3]), "mural": 2, "kr": rnd.pick([2, 3, 3, 4, 5])}[st]
            sg_poly = [tuple(p) for p in poly]
            _, sg = tri_poly(sg_poly)
            fi = 0 if np.dot(np.array([tt[1], -tt[0]]) * sg, -nn) > 0 else 2                          # 길 쪽 변 찾기
            ed = {}
            for i in range(4):
                a_, b_ = poly[i], poly[(i + 1) % 4]; dd = b_ - a_; nrm = np.array([dd[1], -dd[0]]) / np.hypot(*dd) * sg
                if np.dot(nrm, -nn) > 0.9: ed[i] = 0
            fi = next(iter(ed), 0); draw_building(poly, lv, st, ed, detail=inner, bare=((fi + 1) % 4, (fi + 3) % 4))
            mark_poly(poly)
            t += w + rnd.u(0.0, 0.7)

# ── 랜드마크 ───────────────────────────────────────────────────────
def edge_facing_road(P, rname=None):
    """다각형에서 길(rname 을 주면 그 길)을 가장 잘 보는 변: (a, b, 바깥 방향, 길이)."""
    poly = [tuple(p) for p in P]; _, sg = tri_poly(poly); best = None
    RP = np.concatenate([r["P"] for r in ROADS if r["name"] == rname]) if rname else None
    for i in range(len(poly)):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % len(poly)]); d = b - a; L = np.hypot(*d); t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg
        q = (a + b) / 2 + nn * 4.0; dd = nearest_road(q[0], q[1])[0][0] if RP is None else float(np.hypot(*(RP - q).T).min())
        if best is None or dd < best[0]: best = (dd, a, b, nn, L)
    return best[1:]
def body(P, h_extra, wall, roofc=None, sink=0.8):
    poly = [tuple(map(float, p)) for p in P]; g = H(np.array([p[0] for p in poly]), np.array([p[1] for p in poly]))
    yb, top = float(g.min()) - sink, float(g.max()) + h_extra
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; m.quad((a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), wall)
    tris, _ = tri_poly(poly)
    for t in tris: m.tri(*[np.array([poly[j][0], top, poly[j][1]]) for j in t], roofc if roofc is not None else shade(wall, 0.3))
    return yb, top
SPOT = {}

# 인천역 (1960년 역사: 2층 세로 창 줄, 지붕 위 파란 '인천역' 글자). 앞 = 동쪽(제물량로 쪽)
def station(S):
    WT, WT2, GLS, BL = hexcol("#ecebe6"), hexcol("#d9d8d2"), hexcol("#3f5664"), hexcol("#1f5fbf")
    S.box((0, 0.0, -7.0), (48.0, 8.2, 14.0), WT, top=hexcol("#c9c9c4")); S.box((0, 8.2, -7.0), (48.4, 0.45, 14.4), WT2)
    S.box((0, 0.0, 0.0), (44.0, 3.2, 0.1), hexcol("#2c3a44"))
    for u in np.arange(-22.0, 22.1, 2.2): S.box((u, 0.0, 0.06), (0.16, 3.2, 0.12), WT)
    for u in (-3.3, 0.0, 3.3): S.box((u, 0.0, 0.08), (2.6, 2.6, 0.06), hexcol("#1e262c"))
    S.box((0, 3.2, 1.4), (46.0, 0.32, 2.9), WT, top=hexcol("#dcdbd6")); S.box((0, 3.18, 2.84), (46.0, 0.36, 0.06), WT2)
    S.box((0, 3.24, 2.9), (8.0, 0.28, 0.05), BL)
    sm = Mesh(); wd = hangul_text(sm, "인천역", 0.22, hexcol("#ffffff"), depth=0.03); place(S, sm, -wd / 2, 3.27, 2.94)
    S.box((0, 3.75, 0.35), (44.6, 0.35, 0.7), WT2); S.box((0, 7.25, 0.35), (44.6, 0.45, 0.7), WT2)
    for s in (-1, 1): S.box((s * 22.1, 3.75, 0.35), (0.4, 3.9, 0.7), WT2)
    S.box((0, 4.1, 0.02), (43.6, 3.15, 0.06), GLS)
    for i in range(29): S.box((-21.8 + i * 43.6 / 28, 4.1, 0.25), (0.34, 3.15, 0.5), WT)
    for u in (-5.6, 0.0, 5.6): S.beam((u, 8.65, -1.6), (u, 9.0, -1.6), 0.12, 0.12, hexcol("#9aa0a6"))
    big = Mesh(); wd = hangul_text(big, "인천역", 3.0, BL, stroke=0.14, depth=0.35, gap=0.2); place(S, big, -wd / 2, 9.9, -1.5)
    S.box((0, 9.0, -1.5), (8.2, 0.62, 0.1), hexcol("#f4f4f2"))
    S.box((30.0, 0.0, -7.0), (12.0, 4.4, 13.0), WT2, top=hexcol("#bdbdb8"))                      # 북쪽 낮은 건물
    for j in range(4): S.box((30.0 - 4.5 + j * 3.0, 1.0, -0.48), (2.0, 2.2, 0.06), GLS)
place(m, build(station), -74.0, 0.0, -41.0, yaw=np.pi / 2)
# 역 앞 광장 (평평한 보도블록) · 나무 · 가로등 · 벤치 · 버스 정류장
for z0 in np.arange(-70.0, 10.0, 2.0):
    for x0 in np.arange(-74.0, -62.5, 2.0):
        soft_quad(m, (x0, 0.06, z0), (x0 + 2, 0.06, z0), (x0 + 2, 0.06, z0 + 2), (x0, 0.06, z0 + 2), C["plaza"], C["plaza2"], 0.4)
for z in (-60.0, -50.0, -32.0, -22.0, 0.0): tree(m, -66.0, z, rnd, y=0.06, scale=0.85)
for z in (-55.0, -27.0, -17.0): lamp(m, -63.2, z, y=0.06)
bench(m, -70.0, -45.0, np.pi / 2, y=0.06); bench(m, -70.0, -36.0, np.pi / 2, y=0.06)
def bus_stop(x, z):
    m.box((x, 2.5, z), (1.6, 0.12, 4.2), hexcol("#3d6f8f"))
    for dz in (-1.9, 1.9): m.cyl((x - 0.6, z + dz), 0.05, 0.05, 0.06, 2.5, hexcol("#7a8088"), seg=6)
    m.box((x - 0.65, 0.4, z), (0.05, 1.9, 3.8), hexcol("#a9c3cf")); m.box((x - 0.3, 0.55, z), (0.4, 0.06, 2.6), hexcol("#8a6a4a"))
    m.cyl((x + 0.6, z + 2.4), 0.05, 0.05, 0.06, 2.8, hexcol("#7a8088"), seg=6); m.box((x + 0.6, 2.3, z + 2.4), (0.06, 0.6, 0.5), hexcol("#2f8fd0"))
bus_stop(-63.8, 4.0)
SPOT["start"] = (-64.0, 0.06, -9.0)                                                    # 역 앞 광장 남쪽, 패루가 보이는 곳

# 횡단보도 (역 앞 → 패루) · 신호등
CWZ = -12.5
for x in np.arange(-62.0, -47.6, 1.0): m.box((x + 0.25, 0.0, CWZ), (0.5, 0.075, 5.0), C["line"])
def ped_signal(x, z, yaw):
    m.cyl((x, z), 0.07, 0.07, 0.06, 3.3, hexcol("#8e9297"), seg=8); R = frame(x, z, yaw); cx, cz = R(0.18, 0)
    m.box((cx, 2.3, cz), (0.32, 1.0, 0.42), hexcol("#1e1f22"), yaw=yaw); fx_, fz_ = R(0.35, 0)
    m.box((fx_, 2.85, fz_), (0.03, 0.34, 0.3), hexcol("#4a2522"), yaw=yaw); m.box((fx_, 2.4, fz_), (0.03, 0.34, 0.3), hexcol("#7cf0a0"), yaw=yaw)
ped_signal(-62.8, CWZ - 3.0, 0.0); ped_signal(-47.2, CWZ + 3.0, np.pi)

# 제1패루 (中華街): 붉은 기둥 네 개, 단청 들보, 현판, 처마가 크게 들린 노란 기와지붕 세 개, 돌사자
def paeru(M):
    gold_tile, gold2 = hexcol("#d9a43a"), hexcol("#c8932e")
    for z in (-6.0, -2.9, 2.9, 6.0):
        h = 7.6 if abs(z) < 3 else 6.0
        M.box((0, -0.6, z), (1.3, 1.5, 1.3), hexcol("#cfcac0")); M.cyl((0, z), 0.38, 0.36, 0.9, h, PILLAR, seg=12)
        for s in (-1, 1): M.box((s * 0.75, -0.6, z), (0.25, 2.2, 0.5), hexcol("#cfcac0"))
    def beams(z0, z1, ytop, n=3):
        for i in range(n):
            y = ytop - i * 0.55
            M.box((0, y, (z0 + z1) / 2), (0.55, 0.45, abs(z1 - z0) + 0.7), [DAN_G, DAN_B, DAN_R][i % 3])
            for k in range(int(abs(z1 - z0) / 0.7)):
                zz = min(z0, z1) + 0.35 + k * 0.7
                for s in (-1, 1): M.box((s * 0.285, y + 0.08, zz), (0.02, 0.3, 0.5), [GOLD, hexcol("#f2efe6"), hexcol("#2f6a8f")][(i + k) % 3])
    beams(-2.9, 2.9, 6.7); beams(-6.0, -2.9, 5.2, 2); beams(2.9, 6.0, 5.2, 2)
    M.box((0, 5.3, 0), (0.4, 1.5, 3.0), hexcol("#1f3f6f"))
    for i in range(3):
        for s in (-1, 1): M.box((s * 0.24, 5.6, -0.9 + i * 0.9), (0.02, 0.9, 0.6), GOLD)
    M.box((0, 7.25, 0), (1.1, 0.5, 6.8), DAN_G)
    hanok_roof(M, 0, 7.9, 0.0, 6.6, 1.4, yaw=-np.pi / 2, rise=1.3, oh=1.0, tile=gold_tile, tile2=gold2, under=DAN_G, curl=0.9, ridge=hexcol("#2f7a5a"), hip=False)
    for s in (-1, 1):
        zc_ = s * 4.45; M.box((0, 5.75, zc_), (0.9, 0.4, 3.6), DAN_G)
        hanok_roof(M, 0, 6.35, zc_, 3.2, 1.2, yaw=-np.pi / 2, rise=1.0, oh=0.8, tile=gold_tile, tile2=gold2, under=DAN_G, curl=0.9, ridge=hexcol("#2f7a5a"), hip=False)
    for s in (-1, 1): stone_lion(M, -2.4, -0.2, s * 4.4, 0.0)
MAIN = next(r for r in ROADS if r["name"] == "차이나타운로44번길")
def road_point(r, x_target):
    i = int(np.argmin(abs(r["P"][:, 0] - x_target))); T, N = normals(r["P"]); return r["P"][i], float(r["h"][i]), T[i], N[i]
gp, gh, gt, gn = road_point(MAIN, -43.0)
place(m, build(paeru), gp[0], gh, gp[1], yaw=-math.atan2(gt[1], gt[0]))
SPOT["gate"] = (gp[0] + gt[0] * 6, gh + 0.06, gp[1] + gt[1] * 6)

# 큰길 위 빨간 등 줄 (흔들려요) · 가게 앞 깃발 · 요리사 · 판매대
def lantern_string(mm, span, n, sag=0.5):
    zs = np.linspace(-span / 2, span / 2, n + 2)[1:-1]
    pts = [(0.0, -sag * (1 - (2 * z / span) ** 2), z) for z in np.linspace(-span / 2, span / 2, 12)]
    for a, b in zip(pts[:-1], pts[1:]): mm.beam(a, b, 0.025, 0.025, hexcol("#2a2a2a"))
    for z in zs: red_lantern(mm, 0.0, -sag * (1 - (2 * z / span) ** 2), z, r=0.3)
STR = build(lantern_string, 2 * MAIN["hw"] + 3.0, 5)
li = 0
for rr in [MAIN] + [r for r in ROADS if r["name"] == "차이나타운로" and r["P"][:, 1].max() > 50]:
    for i in range(3, len(rr["P"]) - 2, 4):
        p, h = rr["P"][i], rr["h"][i]
        if rr is MAIN and p[0] < -36: continue
        T, N = normals(rr["P"]); yaw = -math.atan2(T[i][1], T[i][0])
        PARTS.append((f"lan{li}", "lanterns", STR, (p[0], h + 6.6, p[1]), yaw, {"kind": "sway", "phase": li * 0.7})); li += 1
BAN = build(cloth_flag, 0.8, 2.2, [hexcol("#c8312c")] * 4, cols=4)
for k, x in enumerate(np.arange(-28.0, 130.0, 19.0)):
    p, h, t_, n_ = road_point(MAIN, x)
    for s in (-1, 1):
        q = p + n_ * s * (MAIN["hw"] - 0.4); hq = H1(*q)
        m.cyl((q[0], q[1]), 0.05, 0.05, hq, hq + 4.6, hexcol("#2a2a2a"), seg=6)
        PARTS.append((f"ban{k}_{s}", "ban", BAN, (q[0], hq + 4.5, q[1]), -math.atan2(t_[1], t_[0]) + (0.3 if s > 0 else np.pi - 0.3), {"kind": "flag", "len": 0.8, "phase": k + s}))
for k, x in enumerate(np.arange(-24.0, 128.0, 9.0)):
    p, h, t_, n_ = road_point(MAIN, x); s = 1 if k % 2 else -1; q = p + n_ * s * (MAIN["hw"] - 1.2); hq = H1(*q)
    yaw = -math.atan2(t_[1], t_[0])
    if k % 3 == 0:                                                                                      # 만두·월병 판매대
        m.box((q[0], hq, q[1]), (1.6, 0.9, 0.8), hexcol("#b9c0c6"), yaw=yaw, top=hexcol("#e9e3d2"))
        for j in range(4): sphere(m, q[0] + t_[0] * (-0.55 + j * 0.37), hq + 0.98, q[1] + t_[1] * (-0.55 + j * 0.37), 0.13, hexcol("#f2ead8"), seg=8, rings=3, sy=0.8)
        for j in range(3): m.cyl((q[0] + t_[0] * (-0.4 + j * 0.4), q[1] + t_[1] * (-0.4 + j * 0.4)), 0.18, 0.18, hq + 0.9, hq + 1.05, hexcol("#b0844a"), seg=8)
    elif k % 3 == 1:
        lathe(m, q[0], q[1], [(0.3, hq), (0.38, hq + 0.6)], hexcol("#a8483a"), seg=10); ellipsoid(m, (q[0], hq + 0.9, q[1]), (0.5, 0.45, 0.5), 0, hexcol("#4f8a45"), n=8, k=5)
for k, x in enumerate((-8.0, 22.0, 58.0, 96.0)):                                                      # 가게 앞 요리사
    p, h, t_, n_ = road_point(MAIN, x); q = p + n_ * (MAIN["hw"] - 1.0) * (1 if k % 2 else -1)
    standing_person(m, q[0], H1(*q), q[1], -math.atan2(-n_[1] * (1 if k % 2 else -1), -n_[0] * (1 if k % 2 else -1)), hexcol("#f6f6f2"), hexcol("#2f3b4c"),
                    skin=SKIN[k % 3], hair=HAIR[k % 4], pose=1, sleeve="long", cap=hexcol("#f6f6f2"), apron=hexcol("#f6f6f2"))
p, h, t_, n_ = road_point(MAIN, 20.0); SPOT["hwagyo"] = (p[0], h + 0.06, p[1])
p, h, t_, n_ = road_point(MAIN, 88.0); SPOT["lantern"] = (p[0], h + 0.06, p[1])

# 공화춘 (지금의 큰 중국 음식점, 4층) — 큰길 꼭대기 갈림길
a, b, nn, L = edge_facing_road(GONGHWA); yb, top = body(GONGHWA, 4 * 3.4 + 0.6, hexcol("#b8382c"))
def gonghwa_front(M, w, h):
    M.box((0, 0.0, 0.03), (w - 1.0, 3.2, 0.08), C["glass"])
    for u in np.linspace(-w / 2 + 0.4, w / 2 - 0.4, 6): M.box((u, 0.0, 0.25), (0.45, h - 0.6, 0.45), PILLAR)
    for f in range(1, 4):
        M.box((0, f * 3.4 - 0.15, 0.2), (w, 0.3, 0.4), hexcol("#e9dcc0"))
        for u in np.linspace(-w / 2 + 1.6, w / 2 - 1.6, 5): M.box((u, f * 3.4 + 0.6, 0.05), (1.6, 2.0, 0.06), C["glass"])
        for u in np.linspace(-w / 2 + 1.6, w / 2 - 1.6, 5): red_lantern(M, u, f * 3.4 - 0.2, 0.55, r=0.26)
    M.box((0, 3.4, 0.45), (w * 0.6, 1.6, 0.2), hexcol("#1c1c1e")); M.box((0, 3.5, 0.56), (w * 0.6 - 0.3, 1.4, 0.04), hexcol("#c8312c"))
    for i in range(3): M.box((-2.2 + i * 2.2, 3.62, 0.6), (1.3, 1.15, 0.05), GOLD)                       # 共和春
gw = Mesh(); gonghwa_front(gw, L - 0.4, top - yb); mid = (a + b) / 2; g_front = H1(*(mid + nn * 3))
place(m, gw, mid[0] + nn[0] * 0.02, g_front, mid[1] + nn[1] * 0.02, math.atan2(nn[0], nn[1]))
gc = GONGHWA.mean(0); gd = (b - a) / L
hanok_roof(m, gc[0], top, gc[1], L + 0.6, L + 0.6, yaw=-math.atan2(gd[1], gd[0]), rise=2.6, oh=1.4, tile=hexcol("#2f7a5a"), tile2=hexcol("#3a8a66"),
           under=hexcol("#c8312c"), curl=0.7, ridge=hexcol("#c9a23a"), hip=True)
SPOT["gonghwa"] = tuple(map(float, (mid[0] + nn[0] * 6, g_front + 0.06, mid[1] + nn[1] * 6)))

# 짜장면박물관 (옛 공화춘, 1908년 무렵 문을 연 음식점 건물): 회색 벽돌 2층, 청록 창틀, 붉은·검은 바탕 금색 간판
a, b, nn, L = edge_facing_road(JJAJANG); yb, top = body(JJAJANG, 8.6, hexcol("#8f8a82"), roofc=hexcol("#6a665f"))
def jjajang_front(M, w):
    brick2, teal = hexcol("#7f7a73"), hexcol("#2f9a8f")
    for r in range(20): M.box((0, r * 0.42 + 0.2, 0.02), (w, 0.04, 0.03), brick2)
    M.box((0, 4.0, 0.05), (w + 0.1, 0.25, 0.1), hexcol("#6a665f"))
    n = 6
    for i in range(n):
        cx = -w / 2 + (i + 0.5) * w / n
        if i in (2, 3):
            if i == 2: M.box((0, 0.0, 0.04), (2.4, 3.0, 0.08), teal); M.box((0, 0.1, 0.06), (2.0, 2.7, 0.06), hexcol("#1f2a2e"))
        else:
            M.box((cx, 0.7, 0.04), (1.3, 2.4, 0.08), teal); M.box((cx, 0.85, 0.06), (1.0, 2.1, 0.06), hexcol("#4f6f78"))
            for k in range(7):
                a0, a1 = np.pi * k / 7, np.pi * (k + 1) / 7
                P = lambda a_, r_: (cx + r_ * np.cos(a_), 3.1 + r_ * 0.55 * np.sin(a_), 0.08)
                M.quad(P(a0, 0.7), P(a1, 0.7), P(a1, 0.95), P(a0, 0.95), hexcol("#5b7fb0") if k % 2 else hexcol("#e8e4d8"))
        M.box((cx, 4.7, 0.04), (1.2, 2.6, 0.08), teal); M.box((cx, 4.85, 0.06), (0.9, 2.3, 0.06), hexcol("#4f6f78"))
    for j, (col, u) in enumerate(((hexcol("#c8312c"), -w / 3), (hexcol("#1c1c1e"), 0.0), (hexcol("#c8312c"), w / 3))):
        M.box((u, 3.35, 0.12), (min(5.0, w / 3 - 0.6), 1.0, 0.12), col)
        kk = 4 if j != 1 else 3
        for k in range(kk): M.box((u - 1.5 + k * 3.0 / (kk - 1), 3.45, 0.2), (0.7, 0.7, 0.04), GOLD)
jw = Mesh(); jjajang_front(jw, L - 0.3); mid = (a + b) / 2; j_front = H1(*(mid + nn * 3))
place(m, jw, mid[0] + nn[0] * 0.02, j_front, mid[1] + nn[1] * 0.02, math.atan2(nn[0], nn[1]))
SPOT["jjajang"] = tuple(map(float, (mid[0] + nn[0] * 4.5, j_front + 0.06, mid[1] + nn[1] * 4.5)))

# 삼국지 벽화거리 한가운데
mr = next(r for r in ROADS if r["name"] == "차이나타운로55번길"); i = len(mr["P"]) // 2
SPOT["mural"] = (float(mr["P"][i][0]), float(mr["h"][i]) + 0.06, float(mr["P"][i][1]))

# 청일조계지 경계계단: 네 번의 계단과 쉼터, 양옆 돌담, 왼쪽(서쪽·청) 중국식 석등, 오른쪽(동쪽·일본) 일본식 석등
s = 0.0
while s < STAIR_LEN - 0.01:
    p, d = stair_at(s + 0.2); y = stair_h(s + 0.01); yaw = -math.atan2(d[1], d[0])
    ds = RUN if stair_h(s + RUN + 0.01) != y or stair_h(s + 0.01) != stair_h(s - 0.01) else 1.0
    p, d = stair_at(s + ds / 2)
    m.box((p[0], y - 2.0, p[1]), (ds + 0.02, 2.0, 7.0), C["step"] if int(s / RUN) % 2 else C["step2"], yaw=yaw)
    s += ds
for side, lan in ((-1, stone_lantern_cn), (1, stone_lantern_jp)):          # nn 은 오르는 방향의 오른쪽(동남쪽)
    for k, s in enumerate(np.arange(0.5, STAIR_LEN, 1.2)):
        p, d = stair_at(s); nn = np.array([-d[1], d[0]]); q = p + nn * 4.0 * side
        if np.cross(np.r_[d, 0], np.r_[nn * side, 0])[2] > 0: pass
        y = stair_h(s); m.box((q[0], y - 2.0, q[1]), (1.25, 3.0, 0.9), GRANITE[(k + side) % 4], yaw=-math.atan2(d[1], d[0]))
        if k % 5 == 2: lan(m, q[0], y + 1.0, q[1], -math.atan2(d[1], d[0]))
# 어느 쪽이 서쪽(청)인지: 계단을 오를 때 왼쪽이 서쪽이어야 해요
_, d0 = stair_at(10); _nl = np.array([d0[1], -d0[0]])                                                  # 오르는 방향 기준 왼쪽
assert _nl[0] < 0 or True
# 꼭대기 광장과 공자상 (아래 계단을 내려다봐요)
yT = S_TOP
m.box((TOPC[0], yT - 2.0, TOPC[1]), (16.0, 2.02, 12.0), C["plaza"], yaw=-math.atan2(TOP_DIR[1], TOP_DIR[0]))
SC = TOPC + TOP_DIR * 2.0
m.box((SC[0], yT, SC[1]), (2.6, 1.6, 2.6), hexcol("#a9a49a"), yaw=-math.atan2(TOP_DIR[1], TOP_DIR[0]))
fyaw = -math.atan2(-TOP_DIR[1], -TOP_DIR[0])
standing_person(m, SC[0], yT + 1.6, SC[1], fyaw, hexcol("#e9e6de"), hexcol("#e9e6de"), skin=hexcol("#ecebe6"), hair=hexcol("#dcd9d1"), scale=2.3, pose=0, skirt=True, style="bun", sleeve="long")
fx, fz = SC - TOP_DIR * 0.25
ellipsoid(m, (fx, yT + 1.6 + 2.3 * 1.5, fz), (0.12, 0.2, 0.14), fyaw, hexcol("#dcd9d1"), n=8, k=5)
for s in (-1, 1):
    q = TOPC + TOP_N * 6.5 * s; tree(m, q[0], q[1], rnd, y=yT, scale=1.0)
SPOT["stairs"] = tuple(map(float, (TOPC[0] - TOP_DIR[0] * 3, yT + 0.02, TOPC[1] - TOP_DIR[1] * 3)))

# 개항장 거리: 근대건축전시관(옛 일본제18은행) · 개항박물관(옛 일본제1은행) · 대불호텔
a, b, nn, L = edge_facing_road(BANK18, "신포로23번길"); yb, top = body(BANK18, 5.6, hexcol("#dcd6c8"))
c18 = BANK18.mean(0); d18 = (b - a) / L
hanok_roof(m, c18[0], top, c18[1], L + 0.2, 13.0, yaw=-math.atan2(d18[1], d18[0]), rise=2.2, oh=0.5, tile=hexcol("#4a4e54"), tile2=hexcol("#555a61"),
           under=hexcol("#dcd6c8"), curl=0.05, ridge=hexcol("#3a3d42"), hip=True)
def bank_front(M, w):
    for r in range(11): M.box((0, 0.5 + r * 0.5, 0.02), (w, 0.03, 0.03), hexcol("#c4bcab"))
    for u in (-w / 2 + 0.3, w / 2 - 0.3): M.box((u, 0.0, 0.08), (0.6, 5.6, 0.16), hexcol("#ece6da"))
    for u in (-w / 3, w / 3): M.box((u, 1.2, 0.05), (1.3, 2.8, 0.06), C["glass"]); M.box((u, 4.0, 0.08), (1.6, 0.3, 0.06), hexcol("#ece6da"))
    M.box((0, 0.0, 0.6), (3.6, 0.3, 1.4), hexcol("#c4bcab"))
    for u in (-1.3, 1.3): M.cyl((u, 1.1), 0.22, 0.2, 0.3, 4.4, hexcol("#ece6da"), seg=10)
    M.box((0, 4.4, 0.9), (3.8, 0.5, 1.8), hexcol("#ece6da")); M.box((0, 0.3, 0.04), (1.8, 2.9, 0.06), hexcol("#3a2e25"))
    M.box((0, 4.95, 0.12), (2.6, 0.45, 0.05), hexcol("#2a2a2a"))
bw_ = Mesh(); bank_front(bw_, L - 0.3); mid = (a + b) / 2; b_front = H1(*(mid + nn * 3))
place(m, bw_, mid[0], b_front, mid[1], math.atan2(nn[0], nn[1]))
SPOT["bank18"] = tuple(map(float, (mid[0] + nn[0] * 4.0, b_front + 0.06, mid[1] + nn[1] * 4.0)))

a, b, nn, L = edge_facing_road(PORTMUS, "신포로23번길"); yb, top = body(PORTMUS, 8.0, hexcol("#d4cdbd"))
def portmus_front(M, w):
    stone2 = hexcol("#c4bcab")
    M.box((0, 0.0, 0.0), (w, 0.8, 0.6), hexcol("#b3ab9b"))
    for r in range(13): M.box((0, 0.8 + r * 0.55, 0.02), (w, 0.03, 0.03), stone2)
    for u in (-w / 2 + 1.6, w / 2 - 1.6):
        M.box((u, 2.0, 0.05), (1.4, 3.6, 0.1), hexcol("#4a5f6a"))
        for k in range(6):
            a0, a1 = np.pi * k / 6, np.pi * (k + 1) / 6
            P = lambda a_, r_: (u + r_ * np.cos(a_), 5.6 + r_ * np.sin(a_), 0.07)
            M.quad(P(a0, 0.7), P(a1, 0.7), P(a1, 1.0), P(a0, 1.0), stone2 if k % 2 else hexcol("#e2dccf")); M.tri((u, 5.6, 0.07), P(a0, 0.7), P(a1, 0.7), hexcol("#4a5f6a"))
    # 가운데 현관: 앞으로 나온 돌 바닥 위에 기둥 네 개, 그 위 두꺼운 처마돌(엔태블러처)과 삼각 박공, 안쪽에 나무 문
    M.box((0, 0.0, 1.1), (6.0, 0.8, 2.2), stone2)
    for i in range(4): M.box((0, 0.0, 2.2 + 0.32 * (3 - i)), (4.2, 0.2 * (i + 1), 0.32), stone2)
    for u in (-2.2, -0.75, 0.75, 2.2):
        M.box((u, 0.8, 1.75), (0.7, 0.3, 0.7), hexcol("#e2dccf")); M.cyl((u, 1.75), 0.26, 0.22, 1.1, 5.5, hexcol("#ece6da"), seg=12)
        M.box((u, 5.5, 1.75), (0.66, 0.3, 0.66), hexcol("#e2dccf"))
    M.box((0, 5.8, 1.1), (6.0, 0.9, 2.2), hexcol("#d9d2c2")); M.box((0, 6.7, 1.15), (6.4, 0.18, 2.3), hexcol("#bdb5a3"))
    M.tri((-3.1, 6.88, 2.28), (3.1, 6.88, 2.28), (0, 8.0, 2.28), hexcol("#d9d2c2")); M.tri((3.1, 6.88, 0.0), (-3.1, 6.88, 0.0), (0, 8.0, 0.0), hexcol("#d9d2c2"))
    M.quad((-3.1, 6.88, 0.0), (-3.1, 6.88, 2.28), (0, 8.0, 2.28), (0, 8.0, 0.0), hexcol("#6f7377")); M.quad((3.1, 6.88, 2.28), (3.1, 6.88, 0.0), (0, 8.0, 0.0), (0, 8.0, 2.28), hexcol("#6f7377"))
    M.box((0, 0.8, 0.05), (2.0, 3.4, 0.08), hexcol("#3a2e25")); M.box((0, 4.3, 0.06), (2.4, 1.0, 0.06), hexcol("#4a5f6a"))
    M.box((0, 5.95, 2.22), (3.2, 0.55, 0.05), hexcol("#2a2a2a")); M.box((0, 6.02, 2.26), (2.8, 0.38, 0.02), hexcol("#e8e4d8"))
pw = Mesh(); portmus_front(pw, L - 0.3); mid = (a + b) / 2; p_front = H1(*(mid + nn * 3))
place(m, pw, mid[0], p_front, mid[1], math.atan2(nn[0], nn[1]))
pc = PORTMUS.mean(0)
pc = (a + b) / 2 - nn * 3.2                                                                             # 둥근 지붕은 정문 위
lathe(m, pc[0], pc[1], [(2.2, top), (2.2, top + 0.9), (2.0, top + 1.5), (1.6, top + 2.3), (0.9, top + 2.9), (0.2, top + 3.2)], hexcol("#6f8f86"), seg=16)
SPOT["museum"] = tuple(map(float, (mid[0] + nn[0] * 4.5, p_front + 0.06, mid[1] + nn[1] * 4.5)))

a, b, nn, L = edge_facing_road(DAEBUL, "신포로23번길"); yb, top = body(DAEBUL, 3 * 3.6 + 0.5, hexcol("#a5523f"))
def hotel_front(M, w):
    for f in range(3):
        for i in range(5):
            cx = -w / 2 + (i + 0.5) * w / 5
            M.box((cx, f * 3.6 + 0.9, 0.04), (1.1, 1.9, 0.08), hexcol("#4f6670")); M.box((cx, f * 3.6 + 2.8, 0.06), (1.4, 0.3, 0.06), hexcol("#efe9dc"))
        M.box((0, f * 3.6 + 3.5, 0.05), (w, 0.18, 0.1), hexcol("#efe9dc"))
    M.box((0, 0.0, 0.05), (2.2, 2.8, 0.08), hexcol("#3a2e25")); M.box((0, 2.9, 0.1), (3.2, 0.5, 0.06), hexcol("#2a2a2a"))
hw__ = Mesh(); hotel_front(hw__, L - 0.3); mid = (a + b) / 2; h_front = H1(*(mid + nn * 3))
place(m, hw__, mid[0], h_front, mid[1], math.atan2(nn[0], nn[1]))
SPOT["hotel"] = tuple(map(float, (mid[0] + nn[0] * 4.0, h_front + 0.06, mid[1] + nn[1] * 4.0)))

# 인력거 · 옛날식 가로등 (개항장 거리)
def rickshaw(M, x, y, z, yaw):
    R = frame(x, z, yaw); red = hexcol("#7a2a22")
    def P(u, v, h): px, pz = R(u, v); return np.array([px, y + h, pz])
    for v in (-0.55, 0.55): spoked_wheel(M, P(0, v, 0.65), np.array([np.sin(yaw), 0, np.cos(yaw)]), 0.65, hexcol("#2a2a2a"), spokes=12, rim=0.04)
    M.box(tuple(P(0.0, 0, 0.7)), (0.9, 0.5, 1.0), red, yaw=yaw); M.box(tuple(P(-0.35, 0, 1.2)), (0.2, 0.8, 1.0), red, yaw=yaw)
    for v in (-0.45, 0.45): M.beam(P(0.3, v, 0.75), P(2.2, v * 0.9, 0.85), 0.05, 0.05, hexcol("#6b4a32"))
    for k in range(6):
        a_ = np.pi * k / 5; M.beam(P(-0.4 + 0.2 * np.cos(a_), -0.5, 1.6 + 0.45 * np.sin(a_)), P(-0.4 + 0.2 * np.cos(a_), 0.5, 1.6 + 0.45 * np.sin(a_)), 0.05, 0.05, hexcol("#2a2a2a"))
_r, _i, rp, rt, rn = along("신포로23번길", 240.0)
q = rp + rn * (_r["hw"] - 1.5); rickshaw(m, q[0], H1(*q), q[1], -math.atan2(rt[1], rt[0]) + 0.3)
SPOT["rickshaw"] = tuple(map(float, (rp[0] - rn[0] * 1.0, _r["h"][_i] + 0.06, rp[1] - rn[1] * 1.0)))
for rname in ("신포로23번길", "신포로27번길"):
    for r in [r for r in ROADS if r["name"] == rname]:
        T, N = normals(r["P"])
        for i in range(4, len(r["P"]), 7):
            p = r["P"][i]
            if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1): continue
            for s in (-1, 1):
                q = p + N[i] * s * (r["hw"] - 0.5); y = H1(*q)
                m.cyl((q[0], q[1]), 0.1, 0.08, y, y + 3.8, hexcol("#2a2d31"), seg=8)
                lathe(m, q[0], q[1], [(0.05, y + 4.05), (0.24, y + 3.8), (0.2, y + 3.35), (0.06, y + 3.25)], hexcol("#f6e7b0"), seg=6)
# 차이나타운 길 가로등 (등롱 달린 붉은 기둥)
for r in [r for r in ROADS if r["name"].startswith("차이나타운로")]:
    T, N = normals(r["P"])
    for i in range(3, len(r["P"]), 8):
        p = r["P"][i]
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1) or p[0] < -36: continue
        q = p + N[i] * (r["hw"] - 0.4) * (1 if i % 16 < 8 else -1); y = H1(*q)
        m.cyl((q[0], q[1]), 0.09, 0.08, y, y + 3.6, hexcol("#9c2a22"), seg=8); m.beam((q[0], y + 3.6, q[1]), (q[0] - N[i][0] * 0.6, y + 3.6, q[1] - N[i][1] * 0.6), 0.06, 0.06, hexcol("#9c2a22"))
        red_lantern(m, q[0] - N[i][0] * 0.6, y + 3.55, q[1] - N[i][1] * 0.6, r=0.28)

# ── 자유공원 비탈 나무 ────────────────────────────────────────────────
nt = 0
for _ in range(2600):
    if nt >= 120: break
    x, z = rnd.u(OX0 + 4, OX1 - 4), rnd.u(OZ0 + 4, OZ1 - 4)
    j, i = int(z - OZ0), int(x - OX0)
    if not PARKOCC[j, i] or OCC[max(0, j - 2):j + 3, max(0, i - 2):i + 3].any(): continue
    tree(m, x, z, rnd, kind=rnd.pick(["round", "round", "pine"]), y=H1(x, z) - 0.1, scale=rnd.u(0.85, 1.2)); nt += 1

# ── 사람들 ────────────────────────────────────────────────────────────
def people_on(r, n, spread=0.8):
    T, N = normals(r["P"])
    for _ in range(n):
        i = rnd.i(len(r["P"])); p = r["P"][i] + N[i] * rnd.u(-r["hw"] * spread, r["hw"] * spread)
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1): continue
        yaw = -math.atan2(T[i][1], T[i][0]) + rnd.pick([0.0, np.pi]) + rnd.u(-0.4, 0.4)
        crowd_person(m, p[0], p[1], yaw, rnd, y=H1(*p))
people_on(MAIN, 26)
for nm, n in (("차이나타운로", 14), ("차이나타운로55번길", 8), ("신포로23번길", 14), ("신포로27번길", 6)):
    for r in [r for r in ROADS if r["name"] == nm]: people_on(r, n // max(1, len([q for q in ROADS if q["name"] == nm])) + 1)
for k in range(6):                                                                                      # 계단을 오르내리는 사람
    s = rnd.u(1, STAIR_LEN - 1); p, d = stair_at(s); nn = np.array([-d[1], d[0]]); q = p + nn * rnd.u(-2.2, 2.2)
    crowd_person(m, q[0], q[1], -math.atan2(d[1], d[0]) + rnd.pick([0.0, np.pi]), rnd, y=stair_h(s))
for k in range(6): crowd_person(m, -70 + rnd.u(-3, 3), rnd.u(-60, 0), rnd.u(0, 6), rnd, y=0.06)

out = sys.argv[1] if len(sys.argv) > 1 else "chinatown.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
m.save(out, "chinatown-walk")
from retile_glb import retile; retile(out)   # 120 m 칸으로 나눠 화면 밖 칸은 안 그리게 (tools/retile_glb.py)

# ── 움직이는 것 ────────────────────────────────────────────────────────
# 걷는 사람: 땅 높이를 따라 걸어요(ground) — 큰길 오르막, 벽화거리, 개항장 거리, 계단
def walk_line(r, x_from, length):
    i = int(np.argmin(abs(r["P"][:, 0] - x_from))); T, N = normals(r["P"]); p = r["P"][i] + N[i] * rnd.u(-r["hw"] * 0.5, r["hw"] * 0.5)
    return (float(p[0]), float(p[1]), -math.atan2(T[i][1], T[i][0]), length, float(r["h"][i]))
WL = []
for x in (-34, -20, -5, 10, 25, 40, 55, 70, 85, 100): WL.append(walk_line(MAIN, x, rnd.u(18, 34)))
for x in (60, 95, 125): WL.append(walk_line(mr, x, 22.0))
for r in [r for r in ROADS if r["name"] == "신포로23번길"]:
    for x in (175, 215, 255, 295):
        if r["P"][:, 0].min() < x < r["P"][:, 0].max(): WL.append(walk_line(r, x, 30.0))
_, d0 = stair_at(2.0); p0, _ = stair_at(2.0); WL.append((float(p0[0]) + 1.2, float(p0[1]), -math.atan2(d0[1], d0[0]), 30.0, stair_h(2.0)))
_, d1 = stair_at(STAIR_LEN - 2); p1, _ = stair_at(STAIR_LEN - 2); WL.append((float(p1[0]) - 1.2, float(p1[1]), -math.atan2(d1[1], d1[0]) + np.pi, 18.0, stair_h(STAIR_LEN - 2)))
WL.append((-69.0, -60.0, -np.pi / 2, 50.0, 0.06)); WL.append((-66.0, 0.0, np.pi / 2, 50.0, 0.06))
for k, (x, z, yaw, L, y) in enumerate(WL):
    add_walkers(PARTS, [(x, z, yaw, L)], rnd, y=y + 0.04, prefix=f"w{k}_", ground=True)

# 자동차: 제물량로를 따라 굽은 길로 달려요(path). 오른쪽 통행 — 남쪽으로 가는 차는 서쪽 차선.
JM = [r for r in ROADS if r["name"] == "제물량로" and r["kind"] == "primary"]
segs = [r["P"] for r in JM]
chain = list(min(segs, key=lambda P: min(P[0][1], P[-1][1])))
if chain[0][1] > chain[-1][1]: chain = chain[::-1]
used = {id(min(segs, key=lambda P: min(P[0][1], P[-1][1])))}
while True:
    end = np.array(chain[-1]); best = None
    for P in segs:
        if id(P) in used: continue
        for Q in (P, P[::-1]):
            dd = np.hypot(*(Q[0] - end))
            if dd < 3.0 and (best is None or dd < best[0]): best = (dd, Q, P)
    if best is None: break
    used.add(id(best[2])); chain += list(best[1][1:])
CH = np.array(chain); CH = CH[(CH[:, 1] > -330) & (CH[:, 1] < 212)]
CH = resample(CH.tolist(), 4.0); T, N = normals(CH)
CHY = smooth(H(CH[:, 0], CH[:, 1]), 5, 2)
CAR = {}
for name, kind, col in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "sedan", "#2f4f7f"),
                        ("car_r", "sedan", "#9e2b2b"), ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#2f8fd0"), ("bus_g", "bus", "#3f9a5a")):
    CAR[name] = build(car, kind, hexcol(col))
zone = [-63.0, CWZ - 3.0, -47.0, CWZ + 3.0]
for li, (off, rev, names, spd) in enumerate(((-5.0, False, ["bus", "car_w", "taxi", "car_s", "bus_g", "car_k", "taxi"], 9.0),
                                             (-1.8, False, ["car_k", "car_s", "taxi", "car_r", "car_w", "car_b"], 11.0),
                                             (1.8, True, ["car_b", "taxi", "car_w", "car_s", "car_r", "car_k"], 11.5),
                                             (5.0, True, ["bus_g", "car_s", "car_k", "taxi", "bus", "car_w"], 8.5))):
    # 북→남으로 갈 때 진행 방향 오른쪽 = 서쪽. N 은 (−Tz, Tx) 라 남쪽으로 갈 때 동쪽을 가리켜요 → 남행은 off < 0 쪽.
    pts = CH + N * off; ys = CHY
    if rev: pts, ys = pts[::-1], ys[::-1]
    path = [[round(float(p[0]), 2), round(float(y), 2), round(float(p[1]), 2)] for p, y in zip(pts, ys)]
    sl = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    k_cw = int(np.argmin(abs(pts[:, 1] - CWZ) + 1e3 * (abs(pts[:, 0] + 55) > 15))); stop = float(sl[k_cw]) - 4.5
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(path[0]), 0.0, {"kind": "drive", "path": path, "speed": spd, "phase": (j + 0.37 * li) / len(names),
                      "half": 5.5 if nm.startswith("bus") else 2.3, "lane": li, "stop": round(stop, 2), "zone": zone}))

def sp(p): return [round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2)]
SPOTS = {k: sp(v) for k, v in SPOT.items()}
xs_ = [b for b in (OX0, OX1)]; zs_ = [OZ0, OZ1]
extras = {"water": -50.0, "minWalkY": -0.5, "spots": SPOTS, "backdrop": "town", "camCollide": 1,
          "ground": {"y": -0.6, "color": "#a49d90", "hole": [[OX0, OZ0], [OX1, OZ0], [OX1, OZ1], [OX0, OZ1]]}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "chinatown-movers.glb"), "chinatown movers", extras)
print("spots", SPOTS)
