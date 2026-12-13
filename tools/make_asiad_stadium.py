"""인천아시아드주경기장(서해구 연희동, 2014 인천아시아경기대회 주경기장)을 코드로 만듭니다. (AI 생성 아님)

위에서 보면 쉼표(소맷자락) 모양 흰 지붕 두 장이 서로 반대로 휘어 감싸는 '바람개비'가 이 경기장의 얼굴이에요.
  - 서쪽 지붕: 서측 영구 관중석을 덮는 초승달 + 남쪽으로 약 250 m 뻗어 가며 낮아지는 꼬리.
  - 동쪽 지붕: 동쪽 가장자리를 덮는 초승달 + 북쪽으로 뻗어 가며 낮아지는 꼬리.
  - 서쪽 지붕 안쪽 가장자리에서 아래로 내려갔다 지붕 밑으로 말려 들어가는 흰 철골 격자(소맷자락), 동쪽 지붕 안쪽의 얕은 트러스,
    동쪽 지붕 위로 솟은 흰 마스트, 서측 관중석 맨 뒤에서 지붕을 받치는 Y자 기둥,
    지붕을 받치는 흰 원형 강관 기둥 다발(굵은 기둥 하나 + 각도가 다른 가는 관 1~3개, 꼬리 밑은 쌍기둥).
  - 서측 영구 관중석: 아래층·위층 2단, 짙은 회색(차콜) 좌석, 좁은 통로 계단, 층 사이 분홍·보라 띠, 스카이박스 유리 띠.
    바깥은 위층 밑면(비스듬한 회색 면)이 드러나고, 그 밑으로 들어간 흰 막(PTFE) 바깥벽·층 슬래브·출입구,
    위층 뒤 끝을 받치는 흰 기둥 줄. 관중석은 북쪽·남쪽 끝을 돌아 x = +18 m 에서 끝나요.
  - 지금 모습: 대회 때 동쪽 임시(가변) 관중석은 대회 뒤 철거했어요. 그래서 동쪽은 열려 있고, 그 자리를 잔디 언덕(공원)으로 만들었어요.
    동쪽 지붕은 OpenStreetMap 에 지금도 그려져 있어 그대로 두었어요(기둥이 잔디 언덕 위에 서요).
  - 경기장 안: 400 m 8레인 파란 트랙(2014 폐회식 사진에 파란 레인이 보여요), 천연잔디 축구장(105 × 68 m, 줄무늬·선·골대),
    트랙 밖 회색 둘레.
  - 둘레: 관중석 바깥 40 m·지붕 둘레 24 m 만 덮는 판(회색 광장 포장, 잔디밭, 서비스 도로, 동쪽 보행 데크, 가로수·가로등).
    먼 주차장·도로는 게임 지도가 그려 줘요. 판 가장자리 7 m 는 지도 바탕색으로 스며들어요.
  - 트랙·축구장의 선과 잔디 언덕 길은 바탕 면에서 오려 낸 같은 높이의 조각이라 겹쳐 뜬 면이 없어요(멀리서 깜빡이지 않게).

참고 자료 (치수·배치는 어림값):
  - 모양: OpenStreetMap (ODbL) — relation 8810136 (building=stadium, height=35), 지붕 way 543212485(서)·543212487(동),
    안쪽 개구부 way 633535370, 경기장 바닥 way 543015055, 바깥 윤곽 way 543212482,
    둘레: 주차장 way 543014473·543013603·543014474, 잔디 way 543015061·543018681·543014472, 보행 데크 way 543015053,
    서비스 도로·보도(highway=service/footway) 여러 개. 받은 파일: tools/ref/asiad-stadium-osm.json (Overpass, 2026-12-13).
  - 생김새: 위키미디어 공용 사진 (모양 참고용으로만 보고, 사진은 모델에 넣지 않았어요)
    "Incheon Asiad Main Stadium.jpg"(Republic of Korea, CC BY 2.0) — 북동쪽 높은 곳에서 본 지붕·기둥·좌석 색
    "Incheon Asiad Main Stadium 2014.jpg"(Korea.net, CC BY-SA 2.0) — 남쪽으로 낮아지는 서쪽 지붕 꼬리, 주차장
    "Incheon Asiad Stadium.jpg"(Jeon Han, CC BY-SA 2.0) — 둘레 배치
    "Incheon AsianGames Closing Ceremony 42 (15437523435).jpg"(Jeon Han / Korea.net, CC BY-SA 2.0) — 서측 관중석 안쪽·지붕 트러스·Y자 기둥
    "Incheon AsianGames Closing Ceremony 01.jpg"(Korea.net, Commons) — 트랙 색(파랑)
  - 높이: OSM height=35 m 는 공식 확인이 안 된 값이에요. 사진 비율로 위층 맨 뒤 약 30 m, 지붕 마루 약 37 m,
    꼬리 끝 약 7 m 로 잡았어요. 관중석 줄 수·단 높이도 사진을 보고 어림했어요.
  - 지금 동쪽 모습(임시 관중석 철거 뒤 잔디 언덕)은 공개 사진이 없어 설명 자료를 보고 어림했어요.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽. 원점은 data/world.js 에 넣을 center [126.666604, 37.547668] (경기장 바닥 가운데).
경도·위도 → 미터: x = (경도 - 126.666604) × 111320·cos(37.547668°), z = -(위도 - 37.547668) × 110540.
지도 방향 그대로 만들어서 게임에서는 돌리거나 크기를 바꾸지 않습니다(fit: "none").
사용: python tools/make_asiad_stadium.py assets/asiad-stadium/asiad-stadium.glb
  (그늘 굽기는 켜 두되 큰 면 나누기는 GLB_BAKE_LMAX=30 으로 줄여 파일을 600 KB 아래로 맞춰요. GLB_BAKE=0 이면 굽지 않아요.)
"""
import json, math, os, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, box, Point
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, leaf_clump, shade_, _soft, _trunk, smooth_path

LON0, LAT0 = 126.666604, 37.547668
KX, KZ = 111320 * math.cos(math.radians(LAT0)), 110540.0
HERE = os.path.dirname(os.path.abspath(__file__))

C = {k: hexcol(v) for k, v in dict(
    roof="#f3f5f4", roof2="#d5dcdf", roofb="#cdd2d5", roofe="#e1e5e6", truss="#f2f3f1", truss2="#dfe3e4", col="#f2f3f1", colb="#c9cbc8",
    seat="#484b53", seat2="#41444b", riser="#30333a", aisle="#8c8f94", conc="#cac9c4", conc2="#a7a8a4", conc3="#dcdbd6",
    purple="#6a3fc4", pink="#e0408f", soffit2="#c8cccc", glassL="#9aa8ad", board="#e8e9e6", glass="#4d6470", glass2="#3d525e", facade="#e6e8e5", facade2="#d2d6d5", membrane="#f1f3f2", membrane2="#e4e8e8",
    track="#2a66b0", apron="#8a8c8e", pitch="#4f9a3e", pitch2="#5aa647", dgrass="#78b356", line="#f4f4ee",
    grass="#7fae58", grass2="#6c9c4b", mound="#78a94f", mound2="#8cb85f", pave="#bdb8ae", pave2="#b4afa5", pave3="#a8a399",
    asphalt="#5c6065", asphalt2="#666a6f", mark="#ecece8", curb="#d9d7d1", soil="#7b6a52", rail="#9aa1a6", dark="#30353a",
    lamp="#e9eaea", pole="#8d949a", wood="#9a7a5c").items()}
CARS = [hexcol(c) for c in ("#f2f2f0", "#2b2d31", "#9ea4aa", "#c9ccd0", "#2f4f7f", "#a8322d", "#f2f2f0", "#5b6168")]


# ── OSM ─────────────────────────────────────────────────────────────────────
def xz(lon, lat): return ((lon - LON0) * KX, -(lat - LAT0) * KZ)

OSM = {}
for e in json.load(open(os.path.join(HERE, "ref", "asiad-stadium-osm.json"), encoding="utf8"))["elements"]:
    if e["type"] == "way" and e.get("geometry"):
        OSM[e["id"]] = (np.array([xz(p["lon"], p["lat"]) for p in e["geometry"]]), e.get("tags", {}))


def ring_of(wid):
    P = OSM[wid][0]
    return P[:-1] if np.allclose(P[0], P[-1]) else P


def chain(wid, a, b, via):
    """닫힌 OSM 길(wid)에서 a 에 가장 가까운 점부터 b 에 가장 가까운 점까지, via 근처를 지나는 쪽으로 이은 점들."""
    P = ring_of(wid); n = len(P)
    near = lambda q: int(np.argmin(np.hypot(*(P - np.array(q)).T)))
    ia, ib, iv = near(a), near(b), near(via)
    fw = [(ia + k) % n for k in range((ib - ia) % n + 1)]
    bw = [(ia - k) % n for k in range((ia - ib) % n + 1)]
    return P[fw if iv in fw else bw]


def resample(L, step):
    L = np.asarray(L, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    t = np.linspace(0, s[-1], max(2, int(round(s[-1] / step)) + 1))
    return np.stack([np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])], 1)


def seg_dist(P, L):
    """점들(n,2)에서 꺾은선 L(m,2)까지 거리."""
    P = np.atleast_2d(np.asarray(P, float)); L = np.asarray(L, float); A, B = L[:-1], L[1:]; AB = B - A
    AP = P[:, None, :] - A[None]; t = np.clip((AP * AB).sum(-1) / np.maximum((AB * AB).sum(-1), 1e-9), 0, 1)
    D = AP - t[..., None] * AB
    return np.sqrt((D ** 2).sum(-1)).min(1)


def smooth(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


# ── 기본 도우미 ────────────────────────────────────────────────────────────
def V(x, y, z): return np.array([x, y, z], float)


def tone(col, k, amt=0.05):
    h = ((int(k) * 2654435761) & 0xffffffff) / 0xffffffff - 0.5
    return [min(1.0, c * (1 + amt * h)) for c in col]


def grid_tris(poly, cell):
    """shapely 다각형을 cell m 네모 칸으로 잘라 삼각형 [(3,2) 배열] 으로. 가운데 칸은 네모 두 개, 가장자리는 잘린 조각을 삼각형으로."""
    if poly.is_empty: return []
    x0, z0, x1, z1 = poly.bounds
    xs = np.arange(math.floor(x0 / cell) * cell, x1, cell); zs = np.arange(math.floor(z0 / cell) * cell, z1, cell)
    cells = [(x, z) for x in xs for z in zs]
    boxes = np.array([box(x, z, x + cell, z + cell) for x, z in cells], dtype=object)
    inter = shapely.intersection(boxes, poly)
    out = []
    for (x, z), g in zip(cells, inter):
        if g.is_empty or g.area < 1e-3: continue
        if abs(g.area - cell * cell) < 1e-6:
            a, b, c, d = (x, z), (x + cell, z), (x + cell, z + cell), (x, z + cell)
            out += [np.array([a, b, c]), np.array([a, c, d])]; continue
        parts = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
        for q in parts:
            if q.area < 1e-3: continue
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                out.append(np.array(t.exterior.coords)[:3])
    return out


def flat_poly(m, poly, y, col, cell=10.0, colfun=None, hfun=None):
    for t in grid_tris(poly, cell):
        P = [V(p[0], y + (hfun(p[0], p[1]) if hfun else 0.0), p[1]) for p in t]
        if colfun is None: m.tri(P[0], P[1], P[2], col)
        else:
            i0 = len(m.p); m.p += P; m.c += [colfun(p[0], p[2]) for p in P]; m.i += [i0, i0 + 1, i0 + 2]


def pipe(m, a, b, r0, col, n=6, r1=None):
    """a → b 둥근 관 (끝 뚜껑 없음: 땅·지붕에 묻혀요)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; d /= np.linalg.norm(d)
    up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); r1 = r0 if r1 is None else r1
    ang = np.linspace(0, 2 * np.pi, n + 1)
    A = [a + (s * np.cos(t) + u * np.sin(t)) * r0 for t in ang]; B = [b + (s * np.cos(t) + u * np.sin(t)) * r1 for t in ang]
    for k in range(n): m.quad(A[k], A[k + 1], B[k + 1], B[k], col)


def strut(m, a, b, r, col):
    """세모 단면 막대 (트러스 부재). 삼각형 6개."""
    pipe(m, a, b, r, col, n=3)


def plate_box(m, cx, cz, w, d, y0, h, col, yaw=0.0, top=None):
    m.box((cx, y0, cz), (w, h, d), col, yaw=yaw, top=top)


def ltree(m, x, z, rng, h=None, y0=0.0, kind=0, scale=1.0):
    """가벼운 가로수 (줄기 + 울퉁불퉁한 잎 덩이 하나). 삼각형 약 70개."""
    cols = [hexcol(c) for c in (("#4f8f46", "#64a650"), ("#3f7e45", "#558f4a"), ("#6aa84f", "#7fbb5c"))[kind % 3]]
    h = (h or rng.uniform(6.0, 8.0)) * scale; r = rng.uniform(1.6, 2.2) * scale
    _trunk(m, (x, y0 - 0.1, z), (x, y0 + h * 0.55, z), 0.2 * scale, 0.12 * scale, hexcol("#6b4f37"), n=4)
    sd = int(abs(math.sin(x * 12.9898 + z * 78.233)) * 1e9)
    leaf_clump(m, (x, y0 + h * 0.68, z), (r, r * 0.95, r), sd % 7, mix(cols[0], cols[1], rng.uniform(0, 1)),
               under=shade_(cols[0], 0.3), seed=sd, n=7, k=5)


def tall_lamp(m, x, z, h=12.0, y0=0.0, yaw=0.0):
    m.cyl((x, z), 0.16, 0.1, y0, y0 + h, C["pole"], seg=6, cap=False)
    ca, sa = math.cos(yaw), math.sin(yaw)
    for s in (-1, 1):
        ex, ez = x + ca * 1.2 * s, z - sa * 1.2 * s
        strut(m, (x, y0 + h - 0.3, z), (ex, y0 + h, ez), 0.08, C["pole"])
        m.box((ex, y0 + h - 0.15, ez), (0.9, 0.22, 0.45), C["lamp"], yaw=yaw)


# ── 경기장 그릇 (관중석 고리) ───────────────────────────────────────────────
FCX, FCZ = -2.0, 5.3          # 경기장 가운데 (OSM 경기장 바닥·개구부 가운데)
A0, B0, KB = 64.5, 99.2, 0.75  # 안쪽 개구부(way 633535370)에 맞춘 초타원: 반지름 x, z, 바깥으로 갈 때 z 가 커지는 비율
XC = 18.0                      # 서측 영구 관중석이 끝나는 x (북쪽·남쪽 끝을 돌아 여기서 잘림)
D0 = -2.0                      # 관중석 앞 벽 (개구부에서 d)


def se_p(d): return 2.6 - 0.006 * np.maximum(d, 0)


def ring_pt(th, d):
    A = A0 + d; B = B0 + KB * d; p = se_p(d); c, s = np.cos(th), np.sin(th)
    return FCX + A * np.sign(c) * np.abs(c) ** (2 / p), FCZ + B * np.sign(s) * np.abs(s) ** (2 / p)


def th_cut(d):
    A = A0 + d; p = se_p(d); r = np.clip((XC - FCX) / A, 0, 1)
    return np.arccos(r ** (p / 2))


def d_of(x, z):
    """점이 놓인 고리 d (초타원 고리를 이분법으로 찾음)."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); lo = np.full(x.shape, -80.0); hi = np.full(x.shape, 260.0)
    for _ in range(40):
        mid = (lo + hi) / 2; A = A0 + mid; B = B0 + KB * mid; p = se_p(mid)
        F = (np.abs(x - FCX) / A) ** p + (np.abs(z - FCZ) / B) ** p
        out = F > 1; lo = np.where(out, mid, lo); hi = np.where(out, hi, mid)
    return (lo + hi) / 2


def ring_poly(d, n=180):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); x, z = ring_pt(th, d); return Polygon(np.stack([x, z], 1))


# 관중석 단면 (d, y): 앞 벽 → 아래층 → 통로·스카이박스 → 위층 앞 띠(보라·분홍) → 위층 → 맨 뒤 난간 → 바깥 파사드
LOW_N, LOW_RUN, LOW_RISE = 10, 2.4, 1.02
UP_N, UP_RUN, UP_RISE = 11, 2.3, 1.04
def stand_profile():
    P = [(D0, 0.0, None), (D0, 1.0, "board"), (D0, 2.2, "boardb")]
    d, y = D0, 2.2
    for i in range(LOW_N):
        P.append((d + LOW_RUN, y, ("tread", "low", i))); d += LOW_RUN
        P.append((d, y + LOW_RISE, ("riser", "low", i))); y += LOW_RISE
    dL, yL = d, y
    P += [(dL + 1.6, yL, "walk"), (dL + 1.6, yL + 0.3, "conc"), (dL + 1.6, yL + 3.0, "glass"), (dL + 1.6, yL + 3.6, "conc")]
    dU = dL - 1.2                                           # 위층 앞이 아래층 위로 1.2 m 내밀어요
    P += [(dU, yL + 3.6, "soffit"), (dU, yL + 4.6, "pink"), (dU, yL + 6.2, "purple")]
    d, y = dU, yL + 6.2
    for i in range(UP_N):
        P.append((d + UP_RUN, y, ("tread", "up", i))); d += UP_RUN
        P.append((d, y + UP_RISE, ("riser", "up", i))); y += UP_RISE
    dT, yT = d, y
    P += [(dT, yT + 1.4, "conc"), (dT + 1.2, yT + 1.4, "conc3")]
    dF = dT + 1.2; dF2 = dT - 7.0                           # 위층 뒤 끝(dF)과 그 밑으로 들어간 바깥벽(dF2)
    P.append((dF, yT - 1.6, "membrane"))                    # 맨 위 흰 막 띠
    P.append((dF2, 15.6, "soffit2"))                         # 위층 밑면 (비스듬한 회색 면, 밖에서 보여요)
    for yy, c in ((15.0, "conc"), (9.6, "membrane"), (8.6, "glass2"), (4.6, "membrane"), (0.0, "glassL")):
        P.append((dF2, yy, c))
    return P, dL, yL, dU, dT, yT, dF, dF2

PROF, D_L, Y_L, D_U, D_T, Y_T, D_F, D_F2 = stand_profile()


def stand_height(d):
    """d 고리에서 관중석 윗면 높이 (지붕 아래 틈 계산용)."""
    d = np.asarray(d, float)
    low = 2.2 + np.clip((d - D0) / LOW_RUN, 0, LOW_N) * LOW_RISE
    up = Y_L + 6.2 + np.clip((d - D_U) / UP_RUN, 0, UP_N) * UP_RISE
    h = np.where(d < D0, 0.0, np.where(d < D_U, low, up))
    return np.where(d > D_F, 0.0, np.where(d > D_T, Y_T + 1.4, h))


def c_samples(n):
    """C자 관중석 가운데 고리(d = 22)를 둘레 길이로 고르게 나눈 비율 u (0 = 남쪽 끝, 1 = 북쪽 끝)."""
    dm = 22.0; t0 = th_cut(dm); th = np.linspace(t0, 2 * np.pi - t0, 2000); x, z = ring_pt(th, dm)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
    return np.interp(np.linspace(0, s[-1], n), s, (th - t0) / (2 * np.pi - 2 * t0))


def c_point(u, d):
    t0 = th_cut(d); th = t0 + u * (2 * np.pi - 2 * t0); return ring_pt(th, d)


def stands(m, rng):
    ub = c_samples(36); us_l, isA = [], []
    for k in range(len(ub)):                                   # 통로 계단: 두 칸마다 좁은 띠(칸의 16%)를 끼워 넣어요
        us_l.append(ub[k]); isA.append(False)
        if k + 1 < len(ub) and k % 2 == 1: us_l.append(ub[k] + 0.16 * (ub[k + 1] - ub[k])); isA[-1] = True; isA.append(False)
    us = np.array(us_l); nU = len(us)
    pts = [np.stack(c_point(us, d), 1) for d, y, c in PROF]
    aisle = lambda k: isA[k]
    def colof(key, k, j):
        if isinstance(key, tuple):
            kind, tier, i = key
            if aisle(k): return tone(C["aisle"] if kind == "tread" else C["conc2"], i)
            base = C["seat"] if kind == "tread" else C["riser"]
            if kind == "tread" and (i + (k // 3)) % 2: base = C["seat2"]
            return tone(base, k * 31 + i, 0.06)
        if key == "board": return C["board"] if (k // 2) % 2 else C["conc3"]
        if key == "boardb": return C["conc2"]
        if key == "walk": return C["conc"]
        if key == "soffit": return C["conc2"]
        if key == "soffit2": return C["soffit2"]
        if key == "glassL": return C["glassL"]
        if key == "glass": return C["glass"]
        if key == "glass2": return C["glass2"]
        if key == "facade": return C["facade"] if k % 2 else mix(C["facade"], C["facade2"], 0.45)
        if key == "membrane": return C["membrane"] if k % 2 else C["membrane2"]
        return C.get(key, C["conc"])
    for j in range(1, len(PROF)):
        key = PROF[j][2]
        if key is None: continue
        ya, yb = PROF[j - 1][1], PROF[j][1]; A, B = pts[j - 1], pts[j]
        for k in range(nU - 1):
            m.quad(V(A[k, 0], ya, A[k, 1]), V(A[k + 1, 0], ya, A[k + 1, 1]), V(B[k + 1, 0], yb, B[k + 1, 1]), V(B[k, 0], yb, B[k, 1]), colof(key, k, j))
    # 끝 벽 (x = XC 평면): 단면 다각형을 채워요
    sec = Polygon([(d, y) for d, y, c in PROF] + [(D0, 0.0)]).buffer(0)
    tris = shapely.constrained_delaunay_triangles(sec)
    for u, col in ((0.0, C["facade2"]), (1.0, C["facade2"])):
        for t in tris.geoms:
            q = np.array(t.exterior.coords)[:3]
            P3 = [V(c_point(u, dd)[0], yy, c_point(u, dd)[1]) for dd, yy in q]
            m.tri(P3[0], P3[1], P3[2], col)
    # 층 띠 (파사드에서 1.2 m 나온 흰 슬래브 3개)
    for yy in (9.6, 15.6):
        a, b = np.stack(c_point(ub, D_F2), 1), np.stack(c_point(ub, D_F2 + 1.3), 1)
        for k in range(len(ub) - 1):
            m.quad(V(a[k, 0], yy, a[k, 1]), V(a[k + 1, 0], yy, a[k + 1, 1]), V(b[k + 1, 0], yy, b[k + 1, 1]), V(b[k, 0], yy, b[k, 1]), C["facade"])
            m.quad(V(b[k, 0], yy, b[k, 1]), V(b[k + 1, 0], yy, b[k + 1, 1]), V(b[k + 1, 0], yy - 0.7, b[k + 1, 1]), V(b[k, 0], yy - 0.7, b[k, 1]), C["facade2"])
    # 위층 뒤 끝을 받치는 흰 기둥 줄 (바깥벽 앞 회랑)
    for k in range(1, len(ub) - 1):
        x0, z0 = c_point(ub[k], D_F - 1.0)
        m.cyl((float(x0), float(z0)), 0.55, 0.45, 0.0, Y_T - 2.6, C["col"], seg=6, cap=False)
    # 맨 뒤 난간 위 유리 바람막이 띠와 통로 입구(어두운 구멍)
    for i in (3, 7, 11):
        for k in range(0, len(ub) - 2, 3):
            u0, u1 = ub[k], ub[k + 1]
            d0 = D0 + LOW_RUN * i; y0 = 2.2 + LOW_RISE * i
            a0, a1 = np.array(c_point(u0, d0 + 0.05)), np.array(c_point(u1, d0 + 0.05))
            mid0, mid1 = a0 * 0.65 + a1 * 0.35, a0 * 0.35 + a1 * 0.65
            m.quad(V(mid0[0], y0 + 0.02, mid0[1]), V(mid1[0], y0 + 0.02, mid1[1]), V(mid1[0], y0 + LOW_RISE * 0.98, mid1[1]), V(mid0[0], y0 + LOW_RISE * 0.98, mid0[1]), C["dark"])
    # 출입구: 1층 큰 문 + 차양
    for k in (3, 9, 17, 26, 32):
        x0, z0 = c_point(ub[k], D_F2 + 0.1); x1, z1 = c_point(ub[k + 1], D_F2 + 0.1)
        yaw = -math.atan2(z1 - z0, x1 - x0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        nx, nz = np.array(c_point((ub[k] + ub[k + 1]) / 2, D_F2 + 4)) - np.array([cx, cz]); nn = np.hypot(nx, nz); nx, nz = nx / nn, nz / nn
        m.box((cx + nx * 0.1, 0.0, cz + nz * 0.1), (7.0, 4.2, 0.3), C["dark"], yaw=yaw)
        m.box((cx + nx * 0.4, 5.0, cz + nz * 0.4), (6.0, 1.3, 0.2), C["purple"], yaw=yaw)    # 간판틀 (글자 없음)
    return ub


# ── 경기장 바닥: 축구장 + 400 m 8레인 트랙 ─────────────────────────────────
def stad(R, L, na=20, ns=1):
    pts = []
    for k in range(ns): pts.append((R, L - 2 * L * k / ns))
    for k in range(na): a = np.pi * k / na; pts.append((R * np.cos(a), -L - R * np.sin(a)))
    for k in range(ns): pts.append((-R, -L + 2 * L * k / ns))
    for k in range(na): a = np.pi + np.pi * k / na; pts.append((R * np.cos(a), L - R * np.sin(a)))
    return [(FCX + x, FCZ + z) for x, z in pts]


TR_R, TR_L = 36.5, 42.195
TR_OUT = TR_R + 8 * 1.22 + 0.3


def field(m):
    def band(ra, rb, y, col):
        A, B = stad(ra, TR_L), stad(rb, TR_L); n = len(A)
        for j in range(n):
            k = (j + 1) % n
            m.quad(V(A[j][0], y, A[j][1]), V(A[k][0], y, A[k][1]), V(B[k][0], y, B[k][1]), V(B[j][0], y, B[j][1]), col)
    # 트랙 밖 둘레 (붉은 고무 바닥, 관중석 앞·잔디 언덕 앞까지)
    apron = ring_poly(5.0).difference(Polygon(stad(TR_OUT, TR_L)))
    flat_poly(m, apron, 0.03, C["apron"], cell=30.0)
    # 트랙: 레인과 흰 선을 같은 높이에서 번갈아 이어 붙여요 (겹쳐 띄우면 멀리서 깜빡여요)
    rs = [TR_R + k * 1.22 for k in range(9)]
    band(TR_R - 0.3, rs[0] - 0.05, 0.06, C["track"])
    for k in range(9):
        band(rs[k] - 0.05, rs[k] + 0.05, 0.06, mix(C["line"], C["track"], 0.35))    # 멀리서 반짝이지 않게 살짝 푸른 흰 선
        band(rs[k] + 0.05, rs[k + 1] - 0.05 if k < 8 else TR_OUT, 0.06, C["track"])
    # 반원 안 잔디(D 구역)
    PB = box(FCX - 34.5, FCZ - 53, FCX + 34.5, FCZ + 53)
    inner = Polygon(stad(TR_R - 0.3, TR_L)).difference(PB)
    flat_poly(m, inner, 0.05, C["dgrass"], cell=30.0)
    # 축구장: 줄무늬 잔디에서 흰 선 자리를 오려 내고, 선은 같은 높이의 따로 된 조각으로
    R = lambda x, z, w, d: box(FCX + x - w / 2, FCZ + z - d / 2, FCX + x + w / 2, FCZ + z + d / 2)
    lines = [R(*q) for q in [(0, -52.5, 68, 0.25), (0, 52.5, 68, 0.25), (-34, 0, 0.25, 105), (34, 0, 0.25, 105), (0, 0, 68, 0.25)]]
    for s in (-1, 1):
        lines += [R(*q) for q in [(0, s * 36, 40.3, 0.25), (-20.15, s * 44.25, 0.25, 16.5), (20.15, s * 44.25, 0.25, 16.5),
                                  (0, s * 47.0, 18.3, 0.25), (-9.15, s * 49.75, 0.25, 5.5), (9.15, s * 49.75, 0.25, 5.5)]]
    lines.append(Point(FCX, FCZ).buffer(9.27, 8).difference(Point(FCX, FCZ).buffer(9.03, 8)))
    LP = shapely.union_all(lines).intersection(PB)
    for k in range(14):
        z0 = FCZ - 53 + 106 / 14 * k; z1 = z0 + 106 / 14
        flat_poly(m, box(FCX - 34.5, z0, FCX + 34.5, z1).difference(LP), 0.06, C["pitch"] if k % 2 else C["pitch2"], cell=500.0)
    flat_poly(m, LP, 0.06, C["line"], cell=500.0)
    for s in (-1, 1):
        zg = FCZ + s * 53.2
        for x in (-3.66, 3.66): m.box((FCX + x, 0.06, zg), (0.14, 2.44, 0.14), C["line"])
        m.box((FCX, 2.44, zg), (7.46, 0.14, 0.14), C["line"])
        for x in (-3.66, 3.66): m.beam((FCX + x, 2.44, zg), (FCX + x, 0.1, zg + s * 2.0), 0.05, 0.05, C["rail"])
        m.quad(V(FCX - 3.66, 2.44, zg), V(FCX + 3.66, 2.44, zg), V(FCX + 3.66, 0.1, zg + s * 2.0), V(FCX - 3.66, 0.1, zg + s * 2.0), mix(C["line"], C["pitch"], 0.55))
    # 동쪽 잔디 언덕 앞 낮은 담 (트랙 둘레를 막아요)
    th0 = th_cut(5.0); th = np.linspace(-th0, th0, 40); x, z = ring_pt(th, 5.0)
    for k in range(len(th) - 1):
        a, b = V(x[k], 0, z[k]), V(x[k + 1], 0, z[k + 1])
        m.quad(a, b, b + V(0, 1.1, 0), a + V(0, 1.1, 0), C["board"] if k % 2 else C["conc3"])
        m.quad(a + V(0, 1.1, 0), b + V(0, 1.1, 0), b + V(0.0, 1.1, 0) + (V(x[k + 1], 0, z[k + 1]) - V(FCX, 0, FCZ)) * 0.006,
               a + V(0, 1.1, 0) + (V(x[k], 0, z[k]) - V(FCX, 0, FCZ)) * 0.006, C["conc2"])


# ── 지붕 두 장 ──────────────────────────────────────────────────────────────
W_ROOF, E_ROOF = 543212485, 543212487
IW = chain(W_ROOF, (20.6, -128.1), (22.2, 127.6), (-64.0, -21.6))         # 서쪽 지붕 안쪽 가장자리 (초승달)
OW = chain(W_ROOF, (24.5, -137.1), (21.5, 387.8), (-136.7, -10.1))       # 서쪽 지붕 바깥 가장자리 + 꼬리 서쪽 변
TW = chain(W_ROOF, (31.1, 384.8), (-32.9, 135.1), (14.7, 246.1))         # 서쪽 꼬리 동쪽 변
IWF = chain(W_ROOF, (20.6, -128.1), (31.1, 384.8), (-64.0, -21.6))       # 안쪽 전체 (초승달 + 남쪽 끝 + 꼬리 동쪽 변)
IE = chain(E_ROOF, (65.9, 114.3), (-29.1, -352.7), (95.0, 10.1))         # 동쪽 지붕 안쪽 가장자리 + 꼬리 서쪽 변
OE = chain(E_ROOF, (84.6, 140.4), (-22.5, -353.8), (147.7, 13.3))        # 동쪽 지붕 바깥 가장자리 + 꼬리 동쪽 변
W_TIP, E_TIP = 7.0, 7.0


def west_h(P):
    P = np.atleast_2d(P); dI, dO = seg_dist(P, IW), seg_dist(P, OW); t = dI / np.maximum(dI + dO, 1e-6)
    hc = np.where(t < 0.35, 31.5 + 5.5 * np.sin(np.clip(t / 0.35, 0, 1) * np.pi / 2), 37.0 - 4.0 * (np.clip(t - 0.35, 0, 1) / 0.65) ** 1.4)
    u = np.clip((P[:, 1] - 125.0) / (388.0 - 125.0), 0, 1); ht = W_TIP + (33.0 - W_TIP) * (1 - u) ** 1.12
    w = smooth(105.0, 170.0, P[:, 1]) * (1 - smooth(-30.0, 5.0, P[:, 0]) * smooth(158.0, 138.0, P[:, 1]))   # 남쪽 끝 띠(x > 0)는 초승달 높이 그대로
    return (1 - w) * hc + w * ht


def west_t(P):
    P = np.atleast_2d(P); dI, dO = seg_dist(P, IW), seg_dist(P, OW); return dI / np.maximum(dI + dO, 1e-6)


def east_h(P):
    P = np.atleast_2d(P); dI, dO = seg_dist(P, IE), seg_dist(P, OE); t = dI / np.maximum(dI + dO, 1e-6)
    hc = 30.5 + 2.4 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.8 - 0.8 * t
    v = np.clip((-P[:, 1] - 120.0) / (354.0 - 120.0), 0, 1); ht = E_TIP + (31.0 - E_TIP) * (1 - v) ** 1.12
    w = smooth(95.0, 160.0, -P[:, 1])
    return (1 - w) * hc + w * ht


def east_t(P):
    P = np.atleast_2d(P); dI, dO = seg_dist(P, IE), seg_dist(P, OE); return dI / np.maximum(dI + dO, 1e-6)


def roof_thick(h, t):
    """지붕 두께: 높은 곳(관중석 위)은 두껍고 꼬리 끝·가장자리는 얇게."""
    return (0.9 + 1.9 * np.clip((h - 9) / 26, 0, 1)) * (0.78 + 0.22 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.5)


def roof_slab(m, wid, hfun, tfun, cell=9.0):
    poly = Polygon(ring_of(wid)).buffer(0)
    tris = grid_tris(poly, cell)
    T = np.array(tris); V2 = T.reshape(-1, 2)
    uniq, inv = np.unique(np.round(V2, 4), axis=0, return_inverse=True)
    H = hfun(uniq); TT = tfun(uniq); TH = roof_thick(H, TT)
    Hv, THv = H[inv.reshape(-1)].reshape(-1, 3), TH[inv.reshape(-1)].reshape(-1, 3)
    for k, t in enumerate(T):
        top = [V(t[i, 0], Hv[k, i], t[i, 1]) for i in range(3)]; bot = [V(t[i, 0], Hv[k, i] - THv[k, i], t[i, 1]) for i in range(3)]
        m.tri(top[0], top[1], top[2], C["roof"]); m.tri(bot[0], bot[2], bot[1], C["roofb"])
    # 가장자리 띠 (위 흰 테두리 + 아래 회색)
    B = np.array(poly.exterior.segmentize(5.0).coords)
    H = hfun(B); TH = roof_thick(H, tfun(B))
    for k in range(len(B) - 1):
        a, b = B[k], B[k + 1]
        m.quad(V(a[0], H[k], a[1]), V(b[0], H[k + 1], b[1]), V(b[0], H[k + 1] - TH[k + 1], b[1]), V(a[0], H[k] - TH[k], a[1]), C["roofe"])
    return poly


def roof_seams(m, inner, outer, hfun, step, tfun, top_only=True):
    """지붕 윗면의 가로 이음 줄 (바깥 가장자리에서 가장 가까운 안쪽 점까지, 지붕면을 따라 얇은 띠)."""
    S = resample(outer, step)[1:-1]
    for s in S:
        Q = resample(inner, 1.0); j = int(np.argmin(np.hypot(*(Q - s).T))); q = Q[j]
        L = np.hypot(*(q - s));
        if L < 4: continue
        n = max(2, int(L / 10)); pts = np.array([s + (q - s) * f for f in np.linspace(0.02, 0.98, n + 1)])
        H = hfun(pts) + 0.06
        d = (q - s) / L; nn = np.array([-d[1], d[0]]) * 0.5
        for k in range(n):
            a, b = pts[k], pts[k + 1]
            m.quad(V(a[0] - nn[0], H[k], a[1] - nn[1]), V(b[0] - nn[0], H[k + 1], b[1] - nn[1]), V(b[0] + nn[0], H[k + 1], b[1] + nn[1]), V(a[0] + nn[0], H[k], a[1] + nn[1]), C["roof2"])


def inward(L, poly, k):
    """꺾은선 L 의 k 번째 점에서 다각형 안쪽을 보는 수평 방향."""
    a, b = L[max(k - 1, 0)], L[min(k + 1, len(L) - 1)]; d = (b - a) / max(np.hypot(*(b - a)), 1e-6); n = np.array([-d[1], d[0]])
    return n if poly.contains(Point(*(L[k] + n * 3.0))) else -n


def lip_truss(m, edge, poly, hfun, tfun, depth_max, step=5.0, curl=True):
    """지붕 안쪽 가장자리의 흰 철골 격자.
    curl=True (서쪽): 가장자리 밑에서 아래로 내려갔다가 지붕 밑으로 말려 들어가는 소맷자락 모양(반지름 R, 120°).
    위 첫 마디는 흰 판으로 덮고, 나머지는 둥근 갈비 + 길이 방향 줄 + 엇갈린 빗장으로 된 열린 격자예요.
    curl=False (동쪽): 얕은 세모 트러스."""
    E = resample(edge, step); n = len(E); rings = []
    for k in range(n):
        p = E[k]; back = inward(E, poly, k); h = float(hfun(p[None])[0]); th = float(roof_thick(np.array([h]), tfun(p[None]))[0])
        dd = float(d_of(p[0], p[1])); clear = h - th - float(stand_height(dd)) - 2.0
        R = float(np.clip(min(depth_max, clear), 1.5, depth_max))
        pts = []
        for a in (np.radians([0, 30, 60, 90, 120, 150]) if curl else np.radians([0, 45, 90])):
            if curl: w, y = R * 0.55 * (1 - math.cos(a)), (h - th) - R * 0.72 * math.sin(a)
            else: w, y = R * 0.8 * a / (np.pi / 2), (h - th) - R * math.sin(a * 2) * 0.5
            pts.append(V(p[0] + back[0] * w, y, p[1] + back[1] * w))
        rings.append(pts)
    for k in range(n):
        R_ = rings[k]
        for i in range(len(R_) - 1): strut(m, R_[i], R_[i + 1], 0.8 if curl else 0.3, C["truss"])      # 둥근 갈비 (굵게)
        if k + 1 < n:
            Q = rings[k + 1]
            for i in range(1, len(R_)):                                                               # 길이 방향 줄
                strut(m, R_[i], Q[i], (0.7 if i == len(R_) - 1 else 0.5) if curl else 0.3, C["truss"])
            if curl:                                     # 칸마다 빗장 하나씩만 (엇갈려서, 사이가 뚫려 보이게)
                for i in range(1, len(R_) - 1):
                    if (i + k) % 2 == 0: strut(m, R_[i], Q[i + 1], 0.34, C["truss"])
            else:
                for i in range(1, len(R_) - 1):
                    if (i + k) % 2: strut(m, R_[i], Q[i + 1], 0.17, C["truss"])
                    else: strut(m, R_[i + 1], Q[i], 0.17, C["truss"])


def roof_columns(m, line, poly, hfun, tfun, step, ground, rng, style="bundle", inset=3.0, skip=lambda x, z: False, phase=0.0):
    """지붕을 받치는 비스듬한 흰 원형 강관 기둥 다발. line 을 따라 step m 마다."""
    L = resample(line, 1.0); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    for k_, ss in enumerate(np.arange(step * (0.5 + phase), s[-1] - step * 0.3, step)):
        k = int(np.searchsorted(s, ss)); k = min(max(k, 1), len(L) - 2)
        p = L[k]; inn = inward(L, poly, k); d = L[k + 1] - L[k - 1]; d /= np.linalg.norm(d)
        top = p + inn * inset
        h = float(hfun(top[None])[0]); th = float(roof_thick(np.array([h]), tfun(top[None]))[0]); yt = h - th + 0.2
        if style == "bundle":
            foot = top + inn * (0.07 * h)            # 발이 지붕 안쪽에 있어서 굵은 기둥이 바깥으로 살짝 기울어요
        else:
            foot = p - inn * (2.5 + 0.06 * h)
            if poly.contains(Point(*foot)) and not poly.buffer(-1.0).contains(Point(*foot)): foot = p - inn * 4.0
        if skip(*foot) or skip(*top): continue
        yg = ground(*foot)
        if style == "bundle":                       # 굵은 기둥 하나 + 서로 다른 각도의 가는 관 1~3개 (사진의 동쪽 지붕 기둥)
            r = 0.85 if h > 20 else 0.62
            m.cyl((float(foot[0]), float(foot[1])), 1.5, 1.2, yg - 0.2, yg + 0.7, C["colb"], seg=6)
            pipe(m, V(foot[0], yg, foot[1]), V(top[0], yt, top[1]), r, C["col"], n=7)
            nsub = (1, 2, 3, 2)[k_ % 4]
            for j in range(nsub):
                sgn = (1, -1, 1)[j] * (1 if k_ % 2 else -1)
                tp = top + d * sgn * (0.16 + 0.09 * j) * h - inn * (1.5 * j)
                fb = foot + d * sgn * 0.6 + inn * 0.4 * j
                pipe(m, V(fb[0], yg, fb[1]), V(tp[0], float(hfun(tp[None])[0]) - th + 0.2, tp[1]), r * (0.5 + 0.08 * j), C["col"], n=6)
        elif style == "pair":                       # 꼬리 밑: 두 개가 살짝 벌어진 쌍기둥
            r = 0.62 if h > 15 else 0.48
            for sgn in (-1, 1):
                fb = foot + d * sgn * 1.0
                pipe(m, V(fb[0], yg, fb[1]), V(top[0] + d[0] * sgn * 3.0, yt, top[1] + d[1] * sgn * 3.0), r, C["col"], n=6)
            m.cyl((float(foot[0]), float(foot[1])), 1.6, 1.4, yg - 0.2, yg + 0.5, C["colb"], seg=6)
        else:                                       # 하나짜리 큰 기둥 (동쪽 지붕 안쪽)
            m.cyl((float(foot[0]), float(foot[1])), 1.2, 1.0, yg - 0.2, yg + 0.6, C["colb"], seg=6)
            pipe(m, V(foot[0], yg, foot[1]), V(top[0], yt, top[1]), 0.95, C["col"], n=8)
            for sgn in (-1, 1):                     # 꼭대기에서 갈라지는 가지
                tp = top + d * sgn * 6.0; ht = float(hfun(tp[None])[0]) - th + 0.2
                pipe(m, V(top[0] - inn[0] * 0.0, yt - 6.0, top[1]), V(tp[0], ht, tp[1]), 0.35, C["col"], n=6)


def back_struts(m, us):
    """서측 관중석 맨 뒤에서 지붕 밑까지 오르는 Y자 흰 기둥 (사진에서 위층 뒤로 보이는 줄)."""
    for k in range(2, len(us) - 2, 3):
        x0, z0 = c_point(us[k], D_T + 0.6); p = np.array([x0, z0])
        if not POLY_W.contains(Point(*p)): continue
        h = float(west_h(p[None])[0]); th = float(roof_thick(np.array([h]), west_t(p[None]))[0])
        y0 = Y_T + 1.4; y1 = h - th
        if y1 - y0 < 1.0: continue
        mid = V(x0, y0 + (y1 - y0) * 0.45, z0)
        pipe(m, V(x0, y0, z0), mid, 0.45, C["col"], n=6)
        for f in (-0.012, 0.012):
            x1, z1 = c_point(us[k] + f, D_T + 3.0)
            pipe(m, mid, V(x1, y1 + 0.2, z1), 0.32, C["col"], n=6)


def top_truss(m, rng):
    """동쪽 지붕 위로 솟은 흰 마스트 (사진 오른쪽 위): 14 m 마다 높이 5 m. 사선 케이블은 위에서 보면 철조망처럼 보여서 뺐어요."""
    L = []
    for p in resample(OE, 2.0):
        Q = resample(IE, 2.0); j = int(np.argmin(np.hypot(*(Q - p).T))); L.append(p + (Q[j] - p) * 0.3)
    L = np.array(L); L = L[(L[:, 1] < 25) & (L[:, 1] > -205)]
    L = resample(L, 14.0); H = east_h(L)
    for k in range(len(L)):
        b = V(L[k][0], H[k], L[k][1]); t = V(L[k][0], H[k] + 5.2, L[k][1])
        pipe(m, b, t, 0.3, C["col"], n=5, r1=0.2)


# ── 땅: 경기장 둘레만 덮는 판 + OSM 잔디·도로 + 동쪽 잔디 언덕 ──────────────────
# 판은 관중석 바깥 40 m, 두 지붕(꼬리 포함) 둘레 24 m, 동쪽 데크·잔디 언덕만 덮어요. 먼 주차장·도로는 게임 지도가 그려 줘요.
# 가장자리 7 m 는 지도 바탕색(#fff5e7)으로 스며들고, 맨 끝은 1.8 m 낮아져요 (make_baedari.py 의 MAPBG 와 같은 색).
MAPBG = hexcol("#fff5e7")
POLY_W = Polygon(ring_of(W_ROOF)).buffer(0)
POLY_E = Polygon(ring_of(E_ROOF)).buffer(0)
MOUND_R = 66.0
MOUND_POLY = ring_poly(MOUND_R).intersection(box(XC, -400, 400, 400)).difference(ring_poly(5.0)).buffer(-6).buffer(6)
PLATE = shapely.union_all([ring_poly(D_F2 + 40.0), POLY_W.buffer(24.0), POLY_E.buffer(24.0),
                           Polygon(OSM[543015053][0]).buffer(0).buffer(8.0), MOUND_POLY.buffer(12.0)]).buffer(35.0).buffer(-35.0).simplify(1.5)
FADE = 7.0
INNER = PLATE.buffer(-FADE)
MID = PLATE.buffer(-1.5)                         # 맨 끝 낭떠러지 띠의 안쪽 선
_PEXT = PLATE.exterior


def edge_t(x, z):
    """판 가장자리 0 m 에서 1, 안쪽 FADE m 에서 0."""
    pt = Point(x, z)
    if not PLATE.contains(pt): return 1.0
    return max(0.0, 1.0 - _PEXT.distance(pt) / FADE)


def plate_h(x, z):
    """가장자리 띠에서 살짝 내려가다 맨 끝 1.5 m 에서 1.8 m 까지 뚝 떨어져요 (지도 바탕색이라 게임에선 안 보이고,
    모형 바닥이 깊어서 미리보기 바닥판과 멀리서 깜빡이지 않아요)."""
    t = edge_t(x, z); return -0.2 * t - 1.6 * float(smooth(0.78, 1.0, t))


def faded(col, x, z): return mix(col, MAPBG, edge_t(x, z) ** 1.1)


def mound_h(x, z):
    """동쪽 잔디 언덕 (철거한 임시 관중석 자리): 트랙 쪽에서 동쪽으로 오르다 바깥에서 내려가는 부드러운 언덕 몇 개."""
    if x < XC - 1: return 0.0
    d = float(d_of(x, z))
    if d > MOUND_R + 2: return 0.0
    env = smooth(6.0, 30.0, d) * smooth(MOUND_R, MOUND_R - 16.0, d) * smooth(XC, XC + 26.0, x)
    bumps = 1.0 + 0.32 * math.sin(z * 0.045 + 0.7) * math.sin(x * 0.07 + 0.4) + 0.18 * math.sin(z * 0.11 - x * 0.05)
    return max(0.0, 6.0 * env * bumps)


def ground_h(x, z): return mound_h(x, z) + plate_h(x, z)


MOUND_PATHS = [smooth_path(path, n=60) for path in (
    [(XC + 6, -122), (52, -104), (78, -58), (86, -6), (80, 46), (62, 96), (XC + 6, 130)],
    [(128, -52), (100, -24), (96, 22), (122, 58)], [(86, -6), (100, -24)], [(80, 46), (96, 22)])]


def ground(m, rng):
    """땅을 겹치지 않는 조각으로 나눠 깔아요 (겹치면 멀리서 깜빡이니까).
    언덕 산책길 > 잔디 언덕 > 주차장 > 도로 > 보도 > 잔디 > 보행 광장 > 바탕 포장.
    조각마다 가장자리 띠(INNER 바깥)를 따로 잘라, 띠 안쪽 선에 꼭짓점이 생기게 해서 색이 정확히 7 m 에 걸쳐 스며들어요."""
    taken = ring_poly(5.0).union(ring_poly(D_F2 + 0.3).intersection(box(-400, -400, XC, 400)))
    def put(g, col, cell, colfun=None, y=0.0):
        nonlocal taken
        g = g.intersection(PLATE).difference(taken).buffer(0)
        if g.is_empty: return g
        taken = taken.union(g)
        cf = lambda x, z: faded(colfun(x, z) if colfun else col, x, z)
        for part in (g.intersection(INNER), g.intersection(MID).difference(INNER), g.difference(MID)):
            flat_poly(m, part, y, None, cell=cell, colfun=cf, hfun=ground_h)
        return g
    paths = shapely.union_all([LineString(P).buffer(1.6, quad_segs=2) for P in MOUND_PATHS])
    put(paths, hexcol("#d8cdb4"), 500.0, y=0.05)
    put(MOUND_POLY, None, 12.0, colfun=lambda x, z: mix(C["mound"], C["mound2"], _soft(x * 1.3, z, 1.6)), y=0.03)
    for wid in (543014473, 543013603, 543014474):
        put(Polygon(ring_of(wid)).buffer(0), C["asphalt"], 40.0, y=0.02)
    roads = {"service": [], "footway": [], "residential": []}
    for wid, (P, tg) in OSM.items():
        hw = tg.get("highway")
        if hw in roads: roads[hw].append(LineString(P).buffer({"service": 3.3, "footway": 1.5, "residential": 3.5}[hw], cap_style=2))
    put(shapely.union_all(roads["service"] + roads["residential"]), C["asphalt2"], 60.0, y=0.02)
    put(shapely.union_all(roads["footway"]), C["pave3"], 60.0, y=0.02)
    grass = shapely.union_all([Polygon(ring_of(w)).buffer(0) for w in (543015061, 543018681, 543014472, 543018689, 543018690) if w in OSM])
    put(grass, None, 32.0, colfun=lambda x, z: mix(C["grass"], C["grass2"], _soft(x, z, 2.0)), y=0.03)
    peds = [Polygon(P).buffer(0) for wid, (P, tg) in OSM.items() if tg.get("highway") == "pedestrian" and tg.get("area") == "yes" and tg.get("layer") is None]
    put(shapely.union_all(peds), None, 30.0, colfun=lambda x, z: mix(C["pave2"], C["pave3"], _soft(x + 40, z, 1.5) * 0.7), y=0.01)
    rest = PLATE.difference(taken).buffer(0)
    for part in (rest.intersection(INNER), rest.intersection(MID).difference(INNER), rest.difference(MID)):
        for t in grid_tris(part, 24.0):
            P = [V(p[0], ground_h(p[0], p[1]), p[1]) for p in t]; cx, cz = t.mean(0)
            k = int(math.floor(cx / 24.0)) * 7919 + int(math.floor(cz / 24.0)) * 104729     # 24 m 판마다 살짝 다른 포장 색
            i0 = len(m.p); m.p += P; m.c += [faded(tone(mix(C["pave"], C["pave2"], _soft(p[0], p[2], 3.0)), k, 0.05), p[0], p[2]) for p in P]
            m.i += [i0, i0 + 1, i0 + 2]


def plaza_trees(m, rng):
    """잔디밭·광장의 어린 나무 줄 (사진 왼쪽 아래 잔디 언덕), 도로 가 가로수."""
    n = 0
    for wid in (543015061, 543018681, 543014472):
        g = Polygon(ring_of(wid)).buffer(0).intersection(INNER.buffer(-4)).difference(ring_poly(D_F + 6)).difference(MOUND_POLY.buffer(3))
        if g.is_empty: continue
        x0, z0, x1, z1 = g.bounds
        for x in np.arange(x0 + 6, x1, 17.0):
            for z in np.arange(z0 + 6, z1, 17.0):
                xx, zz = x + rng.uniform(-2, 2), z + rng.uniform(-2, 2)
                if g.buffer(-3).contains(Point(xx, zz)) and n < 34 and _soft(xx, zz, 2.0) > 0.42:
                    ltree(m, xx, zz, rng, h=rng.uniform(5.5, 7.5), y0=0.05, kind=n % 3); n += 1
    # 동쪽 서비스 도로 (way 543013581) 가 가로수
    P = resample(OSM[543013581][0], 18.0)
    for k, p in enumerate(P):
        for s in (1,):
            q = p + np.array([s * 6.0, 0])
            if INNER.buffer(-3).contains(Point(*q)) and not POLY_E.buffer(2).contains(Point(*q)) and not MOUND_POLY.buffer(2).contains(Point(*q)):
                ltree(m, float(q[0]), float(q[1]), rng, h=rng.uniform(6, 7.5), y0=0.05, kind=1)
    # 잔디 언덕 위 나무 몇 그루
    for k in range(12):
        for _ in range(20):
            x, z = rng.uniform(XC + 26, 138), rng.uniform(-150, 150)
            if MOUND_POLY.buffer(-4).contains(Point(x, z)) and float(d_of(x, z)) > 22: break
        ltree(m, x, z, rng, h=rng.uniform(6, 8.5), y0=ground_h(x, z), kind=k % 3)
    # 서쪽 광장 가로등
    for th in np.linspace(0.45, 2 * np.pi - 0.45, 12):
        x, z = ring_pt(th, 86.0)
        if INNER.contains(Point(x, z)) and not MOUND_POLY.buffer(2).contains(Point(x, z)):
            tall_lamp(m, float(x), float(z), 9.0, 0.03, yaw=th)


def deck(m):
    """동쪽 보행 데크 (OSM way 543015053, layer=3): 도로 쪽에서 경기장으로 이어지는 2층 높이 다리."""
    g = Polygon(OSM[543015053][0]).buffer(0); Y = 7.5
    for t in grid_tris(g, 12.0):
        P = [V(p[0], Y, p[1]) for p in t]; m.tri(P[0], P[1], P[2], C["conc3"]); m.tri(*(V(p[0], Y - 1.0, p[2]) for p in P[::-1]), C["conc2"])
    B = np.array(g.exterior.segmentize(8.0).coords)
    for k in range(len(B) - 1):
        a, b = B[k], B[k + 1]
        m.quad(V(a[0], Y - 1.0, a[1]), V(b[0], Y - 1.0, b[1]), V(b[0], Y, b[1]), V(a[0], Y, a[1]), C["facade"])
        m.quad(V(a[0], Y + 0.1, a[1]), V(b[0], Y + 0.1, b[1]), V(b[0], Y + 1.2, b[1]), V(a[0], Y + 1.2, a[1]), mix(C["glass"], C["facade"], 0.5))
        m.beam((a[0], Y + 1.2, a[1]), (b[0], Y + 1.2, b[1]), 0.12, 0.12, C["rail"])
    x0, z0, x1, z1 = g.bounds
    for x in np.arange(x0 + 6, x1 - 2, 14.0):
        for z in (z0 + 4, z1 - 4):
            if g.buffer(-0.5).contains(Point(x, z)): m.cyl((float(x), float(z)), 0.6, 0.6, 0.0, Y - 1.0, C["col"], seg=8, cap=False)
    # 데크에서 잔디 언덕으로 내려가는 계단
    for k in range(10):
        m.box((x0 - 1.0 - k * 1.0, 0.0, (z0 + z1) / 2), (1.0, Y - k * 0.75, 3.6), C["conc3"])


def smoothed(hraw, poly, sigma=7.0, step=5.0):
    """지붕 높이를 부드럽게: 다각형 안 5 m 격자점 + 가장자리 점의 높이를 가우스 가중 평균 (가장자리 거리 계산에서 생기는 물결을 없애요)."""
    x0, z0, x1, z1 = poly.bounds
    G = np.array([(x, z) for x in np.arange(x0, x1, step) for z in np.arange(z0, z1, step)])
    G = G[shapely.contains_xy(poly, G[:, 0], G[:, 1])]
    S = np.vstack([G, resample(np.array(poly.exterior.coords), step * 0.8)]); H = hraw(S)
    def f(P):
        P = np.atleast_2d(np.asarray(P, float)); out = np.empty(len(P))
        for a in range(0, len(P), 2000):
            D2 = ((P[a:a + 2000, None, :] - S[None]) ** 2).sum(-1); W = np.exp(-D2 / (sigma * sigma))
            out[a:a + 2000] = (W @ H) / np.maximum(W.sum(1), 1e-9)
        return out
    return f


west_h = smoothed(west_h, POLY_W)
east_h = smoothed(east_h, POLY_E)


def build():
    m = Mesh(); rng = np.random.default_rng(2014); cnt = [0]
    def mark(name):
        n = len(m.i) // 3; print(f"  {name:14s} {n - cnt[0]:6d}"); cnt[0] = n
    ground(m, rng); mark("ground")
    field(m); mark("field")
    us = stands(m, rng); mark("stands")
    roof_slab(m, W_ROOF, west_h, west_t)
    roof_slab(m, E_ROOF, east_h, east_t); mark("roof slabs")
    lip_truss(m, IW, POLY_W, west_h, west_t, 11.0, step=7.0, curl=True)
    lip_truss(m, IE[IE[:, 1] > -140], POLY_E, east_h, east_t, 3.5, step=10.0, curl=False)
    top_truss(m, rng)
    back_struts(m, us); mark("trusses")
    in_bowl = lambda x, z: float(d_of(x, z)) < D_F + 3 and x < XC + 2
    roof_columns(m, OW[OW[:, 1] < 140], POLY_W, west_h, west_t, 19.0, ground_h, rng, "bundle", inset=3.0, skip=in_bowl)
    roof_columns(m, OW[OW[:, 1] >= 140], POLY_W, west_h, west_t, 24.0, ground_h, rng, "pair", inset=2.5)
    roof_columns(m, TW[TW[:, 1] >= 150], POLY_W, west_h, west_t, 24.0, ground_h, rng, "pair", inset=2.5, phase=0.5)
    roof_columns(m, OE, POLY_E, east_h, east_t, 19.0, ground_h, rng, "bundle", inset=3.0)
    roof_columns(m, IE[IE[:, 1] > -135], POLY_E, east_h, east_t, 32.0, ground_h, rng, "single", inset=4.0, phase=0.3)
    roof_columns(m, IE[IE[:, 1] <= -135], POLY_E, east_h, east_t, 24.0, ground_h, rng, "pair", inset=2.5, phase=0.5); mark("columns")
    plaza_trees(m, rng); mark("trees/lamps")
    deck(m); mark("deck")
    return m


SUN = np.array([-90.0, 130.0, 95.0]) / np.linalg.norm([-90.0, 130.0, 95.0])   # landmarks-3d.js 의 SUN_DIRECTION 과 같은 값


def save_sunward(m, path, name):
    """make_incheon_station.py 와 같은 방법: 굽기 뒤 삼각형 감은 방향을 해 쪽으로 맞춰 그림자 여드름을 막아요 (겉모습은 그대로)."""
    import bake as bake_mod
    orig = bake_mod.bake
    def bake_sunward(*a, **k):
        res = orig(*a, **k); T, Cc, gl = res[:3]
        # 지붕 윗면(넓고 둥근 흰 면)은 그늘 굽기가 얼룩처럼 보여서 아주 옅게만 남겨요: 색 비율로 지붕 윗면 꼭짓점을 찾아요
        # 흰 기둥·트러스도 그늘을 절반만 (사진에서 지붕 밑 기둥이 하얗게 보여요)
        Cf = Cc.reshape(-1, 3); ratio = Cf / np.maximum(Cf[:, 1:2], 1e-6)
        for key, keep in (("roof", 0.14), ("col", 0.45)):
            R0 = np.array(C[key], float); sel = (np.abs(ratio - R0 / R0[1]).max(1) < 4e-4) & (Cf[:, 1] > 0.2)
            sh = np.clip((Cf[sel, 1] / R0[1]) ** 2.2, 0, 1)
            Cf[sel] = (R0[None] ** 2.2 * ((1 - keep) + keep * sh)[:, None]) ** (1 / 2.2)
        Cc[...] = Cf.reshape(Cc.shape)
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flip = n @ SUN < 0
        T[flip] = T[flip][:, [0, 2, 1]]; Cc[flip] = Cc[flip][:, [0, 2, 1]]
        if len(res) > 3: N = res[3]; N[flip] = -N[flip][:, [0, 2, 1]]
        return (T, Cc, gl) + tuple(res[3:])
    bake_mod.bake = bake_sunward
    try: save_small(m, path, name)
    finally: bake_mod.bake = orig


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "asiad-stadium", "asiad-stadium.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    os.environ.setdefault("GLB_BAKE_LMAX", "30")     # 830 m 짜리 큰 모형: 잘게 나누기를 줄여 파일 크기를 지켜요
    m = build()
    P = np.array(m.p); print("tris", len(m.i) // 3, "x", P[:, 0].min().round(1), P[:, 0].max().round(1), "z", P[:, 2].min().round(1), P[:, 2].max().round(1), "ymax", P[:, 1].max().round(1))
    if os.environ.get("ASIAD_PREVIEW"):                      # 미리보기 전용: mv.html 의 바닥판을 40 m 아래로 (최종본에는 없음)
        m.tri(V(0, -40, 0), V(0.01, -40, 0), V(0, -40, 0.01), C["pave"])
    save_sunward(m, out, "asiad-stadium")
