"""송도 센트럴파크(해수 공원)의 서쪽 수로 구간을 코드로 만듭니다. (AI 생성 아님)

바닷물을 끌어온 수로의 서쪽 끝(웨스트보트하우스 부근)에서 동쪽으로 약 600m 를 지도의 실제 물길에 맞춰 만들었습니다.
수로 중심선과 폭은 지도(OpenStreetMap)의 물 영역을 재서 잡았고, 나머지는 어림값입니다.
- 땅보다 낮게 파인 물길(가운데 짙은 물), 계단식 돌 호안과 갓돌, 양쪽 산책로·잔디밭
- 웨스트보트하우스(물결 지붕)와 선착장·카약, 수상택시, 달 보트, 토끼섬, 분수, 물가 계단 테라스
- 트라이볼 물마당(지도 연못 모양)과 다리·물가 보행로 (사진 참고)
- 아치 다리 2개, 가로등·벤치·갈대·수련, 줄지은 벚나무와 숲, 꽃밭, 사슴 우리, 산책하는 시민
좌표: x = 동쪽, z = 남쪽 (미터), 원점 = 지도 위 기준점(웨스트보트하우스 부근).
배(카약·수상택시·달 보트)와 분수 물줄기는 '걸어 보기'에서 움직이도록 따로 central-park-movers.glb 에 노드 하나씩 저장합니다(2026-12-06).
지도에서는 두 파일을 함께 붙여 예전과 같은 모습으로 보이고, 걸어 보기(walk-3d.js)는 노드를 움직입니다.
movers 파일의 extras 에는 수로 중심선(canal)과 걸어 보기 장소(spots)도 들어 있어요.
사용: python3 tools/make_central_park.py assets/central-park/central-park.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, mix, save_parts, foliage_on, tree_mark, bush_mark
from figures import (standing_person, seated_person, paddle_arms, kayak_hull, canoe_shell, canoe_trim, moon_boat,
                     water_taxi, water_taxi_glass, family_boat, fountain_jet, deer as deer_model, rabbit as rabbit_model, sphere, lathe, HAIR, SKIN, HAIR_STYLES)
from walkkit import Rand, shade, soft_quad, soft_t, tree as wtree, reeds as wreeds, tuft, wildflower, add_walkers, bicycle, scaled
from figures import flat, ellipsoid
m = Mesh(); rng = np.random.default_rng(11); WR = Rand(77)
# 작은 꾸밈(나무·가로등·벤치·사람·풀·자전거)이 그린 삼각형 범위: 저장할 때 따로 모아 '가까이서만 그리는' 칸으로 담아요 (멀리 볼 때 가벼워요)
_M0 = m; PROP_RANGES = []
def _prop(fn):
    def g(*a, **k):
        mm = a[0] if a and isinstance(a[0], Mesh) else m
        n0 = len(mm.i); r = fn(*a, **k)
        if mm is _M0 and len(mm.i) > n0: PROP_RANGES.append((n0, len(mm.i)))
        return r
    return g
PARTS = []                                                        # 움직이는 조각: (이름, 모양 키, Mesh, 위치, yaw, extras)
def build(fn, *a):
    """fn 이 그리는 모양을 공원(m) 대신 새 Mesh 에 그려 돌려줍니다(제자리 기준 좌표로)."""
    global m
    keep, m = m, Mesh(); fn(*a); out = m; m = keep; return out
C = {k: hexcol(v) for k, v in dict(
    grass="#86b35d", grass2="#7aa853", deep="#2f7fa8", water="#4597bf", shallow="#6bb3cf", foam="#d9eef5",
    stone="#b9b2a4", stone2="#a39c8f", coping="#dcd6c9", path="#e2d8c2", path2="#d3c7ae", deck="#9a7350", deck2="#7e5c3f",
    white="#f4f2ee", roof="#e9e6df", glass="#8cc2d8", glass2="#a9d3e3", frame="#4e5a66", hull="#2a6ea6", stripe="#f2b134",
    trunk="#6b4f37", leaf="#3f8a42", leaf2="#5ea64c", leaf3="#7cbf5a", pink="#f2b5c8", pink2="#e898b2", pine="#2f6a3a",
    reed="#9cb85a", flowerR="#e2574c", flowerY="#f3c64b", flowerV="#9a6cc8", lamp="#3b4148", light="#fff2b0",
    bench="#a07a55", fence="#8b6a48", deer="#b07c4f", deer2="#8d5f3a", kayakR="#e4533f", kayakY="#f1c232").items()}

# ── 수로 중심선 (지도에서 잰 값: 경도·위도 → 기준점에서의 미터) ────────────
LON0, LAT0 = 126.63046, 37.39391; KX, KY = 88402.0, 110950.0
REAL = [(126.6287, 37.393955, 32), (126.6292, 37.39403, 33), (126.6296, 37.39408, 35), (126.6300, 37.39415, 37), (126.6304, 37.39421, 38),
        (126.6308, 37.39426, 39), (126.6312, 37.39434, 32), (126.6316, 37.39446, 24), (126.6320, 37.39452, 22), (126.6324, 37.39458, 22),
        (126.6328, 37.39465, 20), (126.6332, 37.39469, 18), (126.6336, 37.39475, 18), (126.6340, 37.39482, 20), (126.6344, 37.39484, 25),
        (126.6348, 37.39490, 27), (126.6352, 37.39496, 27), (126.6356, 37.39501, 28)]
ctrl = np.array([((lo - LON0) * KX, -(la - LAT0) * KY) for lo, la, _ in REAL]); wid = np.array([w for _, _, w in REAL], float)
d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ctrl, axis=0), axis=1))])
S = np.arange(0, d[-1] + 0.01, 4.0)
PX = np.interp(S, d, ctrl[:, 0]); PZ = np.interp(S, d, ctrl[:, 1]); HWs = np.interp(S, d, wid) / 2 + 1.0
for _ in range(4):                                                # 부드럽게
    PX[1:-1] = (PX[:-2] + 2 * PX[1:-1] + PX[2:]) / 4; PZ[1:-1] = (PZ[:-2] + 2 * PZ[1:-1] + PZ[2:]) / 4; HWs[1:-1] = (HWs[:-2] + 2 * HWs[1:-1] + HWs[2:]) / 4
TX, TZ = np.gradient(PX), np.gradient(PZ); L = np.hypot(TX, TZ); TX, TZ = TX / L, TZ / L
NX, NZ = -TZ, TX                                                  # 남쪽(+z) 을 향하는 법선
NS = len(S)
def at(i, dd):                                                    # i 번째 점에서 dd 만큼 떨어진 곳 (x, z)
    return np.array([PX[i] + NX[i] * dd, PZ[i] + NZ[i] * dd])
def near(x):                                                      # x 에 가장 가까운 중심선 번호
    return int(np.argmin(np.abs(PX - x)))
def yaw_at(i): return -np.arctan2(TZ[i], TX[i])
WY = -0.75
def band(f0, f1, y0, y1, col, col2=None, i0=0, i1=None):
    """f(i) = 중심에서 떨어진 거리(함수). 두 거리 사이의 띠를 수로를 따라 붙입니다."""
    i1 = NS - 1 if i1 is None else i1
    for i in range(i0, i1):
        a0, a1 = at(i, f0(i)), at(i + 1, f0(i + 1)); b1, b0 = at(i + 1, f1(i + 1)), at(i, f1(i))
        Q = (np.array([a0[0], y0, a0[1]]), np.array([a1[0], y0, a1[1]]), np.array([b1[0], y1, b1[1]]), np.array([b0[0], y1, b0[1]]))
        if col2 is not None: soft_quad(m, *Q, col, col2, 0.6)                    # 두 색을 번갈아 칠하면 바둑판처럼 보여서 부드러운 얼룩으로
        else: m.quad(*Q, col)
H = lambda off, s: (lambda i: s * (HWs[i] + off))

# ── 공원을 건너는 큰길 다리(호수1교): 그 위에는 나무·가로등·벤치·사람을 두지 않아요 (다리는 central_park_east.py 13) 이 놓아요) ──
import cp_osm as _cpo
_ROSM = _cpo.OSM(); _RA, _RB_, _RW = [], [], []
for _e in _ROSM.E:
    _t = _e.get("tags", {})
    if _e["type"] != "way" or _t.get("highway") not in ("primary", "secondary", "tertiary") or _t.get("bridge") != "yes": continue
    _p = np.array(_ROSM.rings(_e)[0])
    if _p[:, 0].max() < -250 or _p[:, 0].min() > 470 or _p[:, 1].max() < -260 or _p[:, 1].min() > 120: continue
    try: _w = float(_t["lanes"]) * 3.3 + 1.5 if "lanes" in _t else {"primary": 24, "secondary": 22, "tertiary": 15}[_t["highway"]]
    except ValueError: _w = 22.0
    for _a, _b in zip(_p[:-1], _p[1:]): _RA.append(_a); _RB_.append(_b); _RW.append(_w / 2)
for _e in _ROSM.E:                                                           # 수로를 건너는 보행교(GCF브릿지 등): 다리 끝에 가로등·나무가 붙지 않게
    _t = _e.get("tags", {})
    if _e["type"] != "way" or _t.get("highway") not in ("footway", "path", "cycleway") or not _t.get("bridge"): continue
    _p = np.array(_ROSM.rings(_e)[0])
    if _p[:, 0].max() < -250 or _p[:, 0].min() > 470: continue
    if not any(np.min(np.hypot(PX - q[0], PZ - q[1]) - HWs) < 0 for q in _p[:-1] + np.diff(_p, axis=0) * 0.5): continue
    _d = (_p[-1] - _p[0]) / max(np.linalg.norm(_p[-1] - _p[0]), 1e-6)
    _RA.append(_p[0] - _d * 3.0); _RB_.append(_p[-1] + _d * 3.0); _RW.append(1.8)
_RA, _RB_, _RW = np.array(_RA).reshape(-1, 2), np.array(_RB_).reshape(-1, 2), np.array(_RW)
del _ROSM
def on_road(q, pad=1.0):
    """(x, z) 가 공원을 건너는 큰길 다리 폭(+pad) 안인가요?"""
    if not len(_RA): return False
    q = np.asarray(q, float); d = _RB_ - _RA; u = np.clip(((q - _RA) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    return bool(np.any(np.hypot(*(q - (_RA + d * u[:, None])).T) < _RW + pad))

# ── 트라이볼 물마당 자리 (OpenStreetMap 연못 way 448332288 · 둘레 보행로, 기준점에서의 미터) ─────────
# 사진(항공·다리 위·물가)을 보면: 건물이 기운 네모 물마당 북쪽에 떠 있고, 남쪽 인도에서 긴 다리가 건물 허리 밑으로,
# 서쪽 인도에서 짧은 다리가 들어가요. 동쪽 물가는 넓은 보행로, 남서쪽 물가는 가는 난간이 있는 산책로예요.
TB_POND = np.array([(392.6, -85.8), (438.6, -3.6), (402.0, 33.9), (354.3, -51.4)])   # 북 · 동 · 남 · 서 모서리
TB_WY = -0.12                                                         # 물마당 물 높이 (수로보다 높고 들판보다 위)
TB_RIM = 0.8                                                          # 둘레 갓돌 폭
def _edge_line(P, k, d):
    """k 번째 변(P[k]→P[k+1])을 안쪽으로 d 만큼 민 직선 (점, 방향)."""
    a, b = P[k], P[(k + 1) % len(P)]; t = (b - a) / np.linalg.norm(b - a); c = P.mean(0)
    n = np.array([-t[1], t[0]]); n = n if np.dot(c - a, n) > 0 else -n
    return a + n * d, t
def _offset_poly(P, ds):
    """변마다 ds[k] 만큼 안쪽으로 민 볼록 다각형."""
    L = [_edge_line(P, k, ds[k]) for k in range(len(P))]; out = []
    for k in range(len(P)):
        (p1, t1), (p2, t2) = L[k - 1], L[k]
        A_ = np.array([[t1[0], -t2[0]], [t1[1], -t2[1]]]); u = np.linalg.solve(A_, p2 - p1); out.append(p1 + t1 * u[0])
    return np.array(out)
def _inside(P, x, z, pad=0.0):
    """볼록 다각형 P 안(pad 만큼 넓혀서)에 있나."""
    c = P.mean(0)
    for k in range(len(P)):
        a, b = P[k], P[(k + 1) % len(P)]; t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
        if np.dot(c - a, n) < 0: n = -n
        if np.dot(np.array([x, z]) - a, n) < -pad: return False
    return True
# 트라이볼 모형의 겉면 기둥 (tools/data/tribowl_cols.json): 나무·가로등·난간이 그릇 속으로 파고들지 않게 미리 비켜요
import json as _json, os as _os
_TBC = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "data", "tribowl_cols.json"), encoding="utf-8"))
_TBH = bytes.fromhex(_TBC["hex"])
def tb_hit(x, z, r, y0, y1):
    """(x, z) 둘레 r m, 높이 y0~y1 에 트라이볼 겉면이 있나 (2 m 칸, 넉넉히)."""
    g, W_, H_ = _TBC["cell"], _TBC["W"], _TBC["H"]
    i0, i1 = int(np.floor((x - r - _TBC["x0"]) / g)), int(np.floor((x + r - _TBC["x0"]) / g))
    j0, j1 = int(np.floor((z - r - _TBC["z0"]) / g)), int(np.floor((z + r - _TBC["z0"]) / g))
    for j in range(max(0, j0), min(H_ - 1, j1) + 1):
        for i in range(max(0, i0), min(W_ - 1, i1) + 1):
            k = (j * W_ + i) * 2; lo, hi = _TBH[k] / 10, _TBH[k + 1] / 10
            if _TBH[k] != 255 and lo - 0.3 < y1 and hi > y0: return True
    return False
TB_WATER = _offset_poly(TB_POND, [5.5, 0.0, 0.6, 0.0])                # 북동쪽은 보행로 폭만큼 물을 줄여요
TB_CLIP = _offset_poly(TB_WATER, [-TB_RIM - 0.3] * 4)                 # 나무·풀 자리를 비울 때 쓰는 넉넉한 물마당 둘레
TB_ABUT = _offset_poly(TB_WATER, [-TB_RIM] * 4)                       # 갓돌 바깥 끝: 다리 판은 여기서 물가와 나란히 잘라 시작해요
TB_RAILZ = _offset_poly(TB_WATER, [-TB_RIM * 0.5] * 4)                # 갓돌 가운데: 남서쪽 물가 난간 줄 = 다리 난간이 시작하는 줄
TB_LAWN = _offset_poly(TB_WATER, [-(TB_RIM - 0.02)] * 4)              # 잔디는 갓돌 바깥 끝에 딱 맞춰 잘라요 (계단 같은 들쭉날쭉 없이)
def _halfplanes(P):
    """볼록 다각형 P 의 변마다 (변 위 한 점, 안쪽을 보는 법선)."""
    c = P.mean(0); hs = []
    for k in range(len(P)):
        a, b = P[k], P[(k + 1) % len(P)]; t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
        hs.append((a, n if np.dot(c - a, n) > 0 else -n))
    return hs
HP_ABUT, HP_RAILZ, HP_LAWN = _halfplanes(TB_ABUT), _halfplanes(TB_RAILZ), _halfplanes(TB_LAWN)
def _hclip(poly, a, n):
    """볼록 다각형 poly(2D 점들)에서 (q - a)·n >= 0 쪽만 남겨요."""
    out = []
    for k in range(len(poly)):
        p, q = poly[k], poly[(k + 1) % len(poly)]; dp, dq = np.dot(p - a, n), np.dot(q - a, n)
        if dp >= 0: out.append(p)
        if (dp >= 0) != (dq >= 0): out.append(p + (q - p) * (dp / (dp - dq)))
    return out
def _clip_in(poly, hs):
    """poly 중 볼록 다각형(hs) 안에 드는 부분."""
    for a, n in hs:
        poly = _hclip(poly, a, n)
        if len(poly) < 3: return []
    return poly
def _clip_out(poly, hs):
    """poly 중 볼록 다각형(hs) 밖에 드는 부분을 겹치지 않는 볼록 조각들로 (k 번째 변 밖 ∩ 앞 변들 안)."""
    out = []
    for k, (a, n) in enumerate(hs):
        pc = _hclip(poly, a, -n)
        for a2, n2 in hs[:k]:
            if len(pc) < 3: break
            pc = _hclip(pc, a2, n2)
        if len(pc) >= 3: out.append(pc)
    return out
def _in_hs(q, hs):
    return all(np.dot(q - a, n) >= 0 for a, n in hs)
def _seg_in(p, q, hs):
    """선분 p→q 중 볼록 다각형(hs) 안에 드는 부분 (t0, t1). 없으면 None."""
    t0, t1 = 0.0, 1.0
    for a, n in hs:
        dp, dq = np.dot(p - a, n), np.dot(q - a, n)
        if dp < 0 and dq < 0: return None
        if dp < 0: t0 = max(t0, dp / (dp - dq))
        elif dq < 0: t1 = min(t1, dp / (dp - dq))
    return (t0, t1) if t1 > t0 + 1e-9 else None
LAWN_A, LAWN_B = hexcol("#7cab53"), hexcol("#8fbb63")                         # 잔디: 너무 형광이 아닌 자연스러운 초록, 둘레 들판과 같은 색
def lawn_col(x, z):
    """잔디 얼룩: 몇 m~수십 m 크기로 천천히 바뀌는 밝기(둘레 들판의 얼룩 무늬와 같은 느낌)."""
    n = 0.5 + 0.24 * np.sin(x * 0.11 + z * 0.07) + 0.16 * np.sin(x * 0.23 - z * 0.19 + 1.3) + 0.1 * np.sin(x * 0.47 + z * 0.41 + 2.1)
    return mix(LAWN_A, LAWN_B, float(np.clip(n, 0, 1)))
def lawn(f0, f1, y0, y1):
    """band 와 같지만 꼭짓점마다 잔디 얼룩 색을 칠해요."""
    for i in range(NS - 1):
        a0, a1 = at(i, f0(i)), at(i + 1, f0(i + 1)); b1, b0 = at(i + 1, f1(i + 1)), at(i, f1(i))
        P = [np.array([a0[0], y0, a0[1]]), np.array([a1[0], y0, a1[1]]), np.array([b1[0], y1, b1[1]]), np.array([b0[0], y1, b0[1]])]
        near_pond = any(_inside(TB_CLIP, q[0], q[2], 6.0) for q in P)
        for P_ in (_split_quad(P, 8) if near_pond else [P]):
            if near_pond:                                                                  # 트라이볼 물마당 자리는 갓돌 바깥 끝에 딱 맞춰 잘라내요
                q2 = [np.array([q[0], q[2]]) for q in P_]; ins = [_in_hs(q, HP_LAWN) for q in q2]
                if all(ins): continue
                if any(ins) or _clip_in(q2, HP_LAWN):                                       # 둘레선에 걸친 칸: 바깥 부분만
                    A_ = np.array([[q[0], q[2], 1.0] for q in P_]); cf = np.linalg.lstsq(A_, np.array([q[1] for q in P_]), rcond=None)[0]
                    for pc in _clip_out(q2, HP_LAWN):
                        n = len(m.p); m.p += [np.array([q[0], cf[0] * q[0] + cf[1] * q[1] + cf[2], q[1]]) for q in pc]
                        m.c += [lawn_col(q[0], q[1]) for q in pc]
                        for k_ in range(1, len(pc) - 1): m.i += [n, n + k_, n + k_ + 1]
                    continue
            n = len(m.p); m.p += P_; m.c += [lawn_col(q[0], q[2]) for q in P_]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]   # 꼭짓점마다 색: 칸 경계 없이 부드럽게
def _split_quad(P, k):
    """네 점 P 를 k×k 작은 네모로 나눠요(쌍선형)."""
    out = []
    for a in range(k):
        for b in range(k):
            def q(u, v): return (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v
            u0, u1, v0, v1 = a / k, (a + 1) / k, b / k, (b + 1) / k
            out.append([q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)])
    return out
for s in (-1, 1):
    band(lambda i: 0, H(-HWs.min() * 0.55, s) if False else (lambda i, s=s: s * HWs[i] * 0.45), WY - 0.02, WY - 0.02, C["deep"])
    band(lambda i, s=s: s * HWs[i] * 0.45, H(-1.5, s), WY - 0.02, WY, C["water"])
    band(H(-1.5, s), H(0, s), WY, WY, C["shallow"])
    band(H(0, s), H(0.6, s), WY - 0.1, -0.35, C["stone"], C["stone2"])
    band(H(0.6, s), H(1.0, s), -0.35, -0.35, C["stone2"])
    # (돌벽 H(1.0~1.4)·갓돌 H(1.4~2.0) 은 아래 canal_edge 가 화강암 블록으로 쌓아요)
    lawn(H(2.0, s), H(2.6, s), 0.02, 0.02)
    band(H(2.6, s), H(6.0, s), 0.04, 0.04, C["path"], C["path2"])
    for k in range(5): lawn(H(6.0 + 4 * k, s), H(10.0 + 4 * k, s), 0.0, 0.0)
    lawn(H(26, s), H(29, s), 0.0, -0.01)                                 # 둘레 동네 잔디와 같은 높이로 이어져요(예전에는 들판 밑으로 30 cm 내려 숨겼어요)
# 서쪽 끝(수로가 시작되는 곳) 돌 벽과 넓은 계단 광장
for k in range(-12, 13):
    q = at(0, k * (HWs[0] + 2) / 12) - np.array([TX[0], TZ[0]]) * 0.5
    m.box((q[0], WY, q[1]), (1.2, 0.9, (HWs[0] + 2) / 12 * 1.05), C["stone2"] if k % 2 else C["stone"], yaw=yaw_at(0))
for st in range(4):
    q0 = np.array([PX[0], PZ[0]]) - np.array([TX[0], TZ[0]]) * (2 + st * 1.6)
    m.box((q0[0], 0.02 + st * 0.0, q0[1]), (1.6, 0.1 + (3 - st) * 0.05, 2 * HWs[0] + 6), C["coping"] if st % 2 else C["path"], yaw=yaw_at(0))
# 물결
for _ in range(110):
    i = rng.integers(0, NS); q = at(i, rng.uniform(-0.85, 0.85) * HWs[i])
    m.box((q[0], WY + 0.005, q[1]), (rng.uniform(0.8, 2.2), 0.01, 0.12), C["foam"], yaw=yaw_at(i) + rng.uniform(-0.15, 0.15))

# ── 작은 도구 ───────────────────────────────────────────────
def blob(x, y, z, r, col, seg=6):
    ys = [-1, -0.55, 0.15, 0.75, 1]; rs = [0, 0.82, 1, 0.66, 0]
    for k in range(4):
        m.cyl((x, z), r * rs[k] + 1e-3, r * rs[k + 1] + 1e-3, y + r * ys[k], y + r * ys[k + 1], col, seg=seg, cap=False)
CHERRY = [hexcol(c) for c in ("#f4c1d0", "#eeaac0", "#f8d6df")]
LAMPS = []                                                        # 세운 가로등 자리 (나무가 가로등을 삼키지 않게)
def lamp_gap(q): return min((np.hypot(q[0] - a, q[1] - b) for a, b in LAMPS), default=99.0)
def tree(x, z, kind, simple=False):
    """나무 (walkkit): 둥근 나무·벚나무는 가지가 갈라지고 잎 덩이가 모인 모양. 소나무는 층층 원뿔(아래는 그늘색).
    트라이볼 그릇에 잎이 파고드는 자리면 심지 않아요(난수는 똑같이 써서 다른 나무 자리는 그대로)."""
    if tb_hit(x, z, 3.0, 0.0, 8.5) or lamp_gap((x, z)) < 2.2 or on_road((x, z), 3.0):
        if kind == "pine": rng.uniform(6, 8.5)
        else: wtree(Mesh(), x, z, WR, kind="round", leaves=CHERRY if kind == "cherry" else None, puffs=4 if simple else 7)
        return
    if kind == "pine":
        h = rng.uniform(6, 8.5)
        if foliage_on(): tree_mark(m, x, 0, z, h * 1.12, "pine"); return            # 걸어 보기: 잎이 달린 나무로
        m.cyl((x, z), 0.26, 0.18, 0, h * 0.35, C["trunk"], seg=14)                  # 14 조각: 40° 접힘 각도에서도 매끈하게
        for k in range(4):
            y0 = h * (0.2 + k * 0.17); rr = 2.4 * (1 - k * 0.21); col = C["pine"] if k % 2 else hexcol("#3a7a45")
            m.cyl((x, z), rr, rr * 0.9, y0 - 0.25, y0, shade(col, 0.3), seg=14, cap=False)
            m.cyl((x, z), rr, 0.05, y0, y0 + 2.2 * (1 - k * 0.12), col, seg=14)
        return
    wtree(m, x, z, WR, kind="round", leaves=CHERRY if kind == "cherry" else None, puffs=4 if simple else 7)
def lamp(x, z):
    """공원 가로등: 가늘어지는 검은 기둥, 위에 유리 등과 둥근 갓. 트라이볼 그릇 밑이면 세우지 않아요."""
    if tb_hit(x, z, 0.6, 0.0, 4.4) or on_road((x, z), 1.5): return
    LAMPS.append((x, z)); lamp_model(x, 0.0, z)
def lamp_model(x, y0, z):
    """가로등 모양 (서쪽·동쪽 같이 씀): 넓은 받침과 고리 띠, 가늘어지는 기둥, 쇠 살 네 개가 감싼 유리 등, 둥근 갓과 꼭지."""
    Y = lambda pr: [(r, y0 + h) for r, h in pr]
    lathe(m, x, z, Y([(0.17, 0.0), (0.17, 0.1), (0.125, 0.18), (0.1, 0.42), (0.085, 0.5), (0.065, 3.3), (0.08, 3.33), (0.08, 3.41), (0.05, 3.5)]), C["lamp"], seg=10)
    lathe(m, x, z, Y([(0.1, 3.45), (0.19, 3.6), (0.19, 3.95), (0.1, 4.04)]), C["light"], seg=12)
    lathe(m, x, z, Y([(0.05, 3.98), (0.3, 4.03), (0.28, 4.1), (0.04, 4.28)]), C["lamp"], seg=12)
    for k in range(4):
        a = k * np.pi / 2 + 0.4; c_, s_ = np.cos(a), np.sin(a)
        bar(m, (x + c_ * 0.105, y0 + 3.47, z + s_ * 0.105), (x + c_ * 0.2, y0 + 3.6, z + s_ * 0.2), 0.022, C["lamp"])
        bar(m, (x + c_ * 0.2, y0 + 3.6, z + s_ * 0.2), (x + c_ * 0.2, y0 + 3.98, z + s_ * 0.2), 0.022, C["lamp"])
    sphere(m, x, y0 + 4.31, z, 0.045, C["lamp"], seg=8, rings=4)
DR = np.random.default_rng(1234)                                  # 잔손질(벤치 살·돌 블록 색 등) 전용 난수: 다른 배치 난수(rng·WR)는 그대로
IRON = hexcol("#30353b"); WOODS = [hexcol(c) for c in ("#a8784c", "#9c6e45", "#b3845a", "#93683f")]
def _unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def bar(mm, a, b, w, col):
    """얇은 세로 살 (양면 네모 한 장, 삼각형 2개): 난간 살처럼 많이 세우는 것에 써요. a→b 는 세로 선, 판은 옆(w)으로 퍼져요."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; s = np.cross(d, [0.0, 1.0, 0.0])
    s = _unit(s if np.linalg.norm(s) > 1e-6 else np.cross(d, [1.0, 0.0, 0.0])) * (w / 2)
    mm.quad(a - s, a + s, b + s, b - s, col)
def park_bench(mm, x, y, z, tdir, fdir):
    """공원 벤치 (사진처럼): 검은 주물 다리 틀 둘 + 나무 살 의자 4줄 + 뒤로 살짝 누운 등받이 3줄 + 팔걸이.
    tdir = 벤치 길이 방향, fdir = 앉는 사람이 바라보는 쪽. 의자 윗면은 예전 판(0.48 m)과 거의 같은 높이."""
    t, f = _unit([tdir[0], 0, tdir[1]]), _unit([fdir[0], 0, fdir[1]]); o = np.array([x, y, z], float)
    P = lambda u, v, h: o + t * u + f * v + np.array([0.0, h, 0.0])
    for k, v in enumerate((0.19, 0.08, -0.03, -0.14)):                          # 의자 살: 앞 → 뒤로 조금씩 낮아져요
        h = 0.445 - k * 0.006; c = WOODS[int(DR.integers(0, 4))]
        mm.beam(P(-0.92, v, h), P(0.92, v, h), 0.095, 0.034, c)
    for k in range(3):                                                         # 등받이 살
        v, h = -0.2 - k * 0.045, 0.56 + k * 0.13; c = WOODS[int(DR.integers(0, 4))]
        mm.beam(P(-0.92, v, h), P(0.92, v, h), 0.034, 0.085, c)
    for u in (-0.74, 0.74):                                                    # 주물 다리 틀
        mm.beam(P(u, 0.2, 0.0), P(u, 0.2, 0.43), 0.05, 0.05, IRON)               # 앞다리
        mm.beam(P(u, -0.16, 0.0), P(u, -0.19, 0.43), 0.05, 0.05, IRON)           # 뒷다리
        mm.beam(P(u, -0.19, 0.43), P(u, -0.3, 0.86), 0.045, 0.045, IRON)        # 등받이 받침
        mm.beam(P(u, 0.25, 0.415), P(u, -0.21, 0.415), 0.05, 0.035, IRON)       # 의자 받침
        mm.beam(P(u, 0.2, 0.43), P(u, 0.23, 0.63), 0.04, 0.04, IRON)            # 팔걸이 기둥
        mm.beam(P(u * 1.02, 0.27, 0.645), P(u * 1.02, -0.26, 0.66), 0.06, 0.035, IRON)   # 팔걸이
        mm.beam(P(u, 0.24, 0.0), P(u, -0.2, 0.0), 0.07, 0.03, IRON)             # 바닥 받침(발)
def picnic_mat(q, yaw, col, sitters, W_=3.2, D_=2.4, y0=0.0):
    """잔디밭 돗자리: 도톰한 테두리 + 깅엄(체크) 무늬 + 소풍 바구니·보온병·컵·과일 접시, 돗자리 밖에 벗어 둔 신발.
    크기·윗면 높이(3.2 × 2.4 m, 0.06 m)는 예전 판과 같아요. sitters = 앉은 사람 자리(x, z) — 그 둘레는 비워요."""
    co, si = np.cos(yaw), np.sin(yaw); U, V = np.array([co, -si]), np.array([si, co]); c0 = np.asarray(q, float)
    B_ = 0.12
    Lp = lambda u, v, y: np.array([*(c0 + U * u + V * v)[:1], y, *(c0 + U * u + V * v)[1:]])
    edge = shade(col, 0.28)
    for u, v, w, d in ((0, -(D_ - B_) / 2, W_, B_), (0, (D_ - B_) / 2, W_, B_), (-(W_ - B_) / 2, 0, B_, D_ - 2 * B_), ((W_ - B_) / 2, 0, B_, D_ - 2 * B_)):
        p = c0 + U * u + V * v; m.box((p[0], y0 + 0.02, p[1]), (w, 0.04, d), edge, yaw=yaw)          # 테두리 (윗면 0.06)
    light, white = mix(col, hexcol("#fbf7ee"), 0.55), hexcol("#f7f2e6")
    nu, nv = 8, 6; du, dv = (W_ - 2 * B_) / nu, (D_ - 2 * B_) / nv
    for a in range(nu):
        for b in range(nv):
            u0, v0 = -W_ / 2 + B_ + a * du, -D_ / 2 + B_ + b * dv
            cc = col if (a % 2 and b % 2) else (light if (a + b) % 2 else white)
            m.quad(Lp(u0, v0, y0 + 0.054), Lp(u0 + du, v0, y0 + 0.054), Lp(u0 + du, v0 + dv, y0 + 0.054), Lp(u0, v0 + dv, y0 + 0.054), cc)
    loc = [((np.asarray(s_, float) - c0) @ U, (np.asarray(s_, float) - c0) @ V) for s_ in sitters]
    free = [(u, v) for u, v in ((1.05, -0.68), (1.05, 0.68), (-1.05, 0.68), (-1.05, -0.68), (0.0, 0.78), (0.0, -0.78))
            if min(np.hypot(u - a, v - b) for a, b in loc) > 0.6]
    yy = y0 + 0.054
    if len(free) > 0:                                                          # 소풍 바구니 (뚜껑 + 손잡이)
        p = c0 + U * free[0][0] + V * free[0][1]; WK = hexcol("#c39557")
        m.box((p[0], yy, p[1]), (0.44, 0.2, 0.3), WK, yaw=yaw + 0.2)
        for k in range(3): m.box((p[0], yy + 0.04 + k * 0.055, p[1]), (0.452, 0.018, 0.312), shade(WK, 0.18), yaw=yaw + 0.2)   # 엮은 줄
        m.box((p[0], yy + 0.2, p[1]), (0.46, 0.035, 0.32), shade(WK, 0.08), yaw=yaw + 0.2)
        ua = np.array([np.cos(yaw + 0.2), 0, -np.sin(yaw + 0.2)]); ctr = np.array([p[0], yy + 0.235, p[1]])
        arc = [ctr + ua * 0.17 * np.cos(t) + np.array([0, 0.16 * np.sin(t), 0]) for t in np.linspace(0, np.pi, 6)]
        for a, b in zip(arc[:-1], arc[1:]): m.beam(a, b, 0.025, 0.025, shade(WK, 0.25))
    if len(free) > 1:                                                          # 보온병 + 컵 둘
        p = c0 + U * free[1][0] + V * free[1][1]
        lathe(m, p[0], p[1], [(0.05, yy), (0.055, yy + 0.02), (0.055, yy + 0.24), (0.04, yy + 0.26)], hexcol("#d4513f"), seg=10)
        m.cyl((p[0], p[1]), 0.045, 0.045, yy + 0.26, yy + 0.31, hexcol("#3a3f46"), seg=10)
        for k, (du_, dv_) in enumerate(((0.16, 0.05), (0.1, -0.13))):
            r_ = c0 + U * (free[1][0] + du_) + V * (free[1][1] + dv_)
            m.cyl((r_[0], r_[1]), 0.032, 0.038, yy, yy + 0.08, hexcol("#f4f4f0"), seg=8, top=hexcol("#8a5a35"))
    if len(free) > 2:                                                          # 과일 접시
        p = c0 + U * free[2][0] + V * free[2][1]
        m.cyl((p[0], p[1]), 0.13, 0.16, yy, yy + 0.02, hexcol("#f6f6f2"), seg=12)
        for k, fc_ in enumerate(("#e8463c", "#f2b134", "#7cbf4a", "#e8463c")):
            a = k * 1.7; sphere(m, p[0] + np.cos(a) * 0.065, yy + 0.055, p[1] + np.sin(a) * 0.065, 0.04, hexcol(fc_), seg=7, rings=4)
    for k, (a, b) in enumerate(loc):                                           # 벗어 둔 신발 (돗자리 가장자리 밖)
        side = 1 if abs(b) / (D_ / 2) > abs(a) / (W_ / 2) else 0
        if side: u, v, ang = a, np.sign(b or 1) * (D_ / 2 + 0.22), yaw
        else: u, v, ang = np.sign(a or 1) * (W_ / 2 + 0.22), b, yaw + np.pi / 2
        sc = [hexcol(c) for c in ("#f2f2f0", "#2f3b4c", "#c0392b", "#6b4f3a")][int(DR.integers(0, 4))]
        for j in (-1, 1):
            p = c0 + U * u + V * v + (U if side else V) * j * 0.085 + DR.uniform(-0.03, 0.03, 2)
            a2 = ang + DR.uniform(-0.15, 0.15)
            m.box((p[0], y0 + 0.025, p[1]), (0.1, 0.055, 0.25), sc, yaw=a2)
            m.box((p[0], y0, p[1]), (0.105, 0.025, 0.265), hexcol("#e9e6df"), yaw=a2)               # 밑창
def flower_bed(q, col):
    """둥근 꽃밭 (예전 원판 자리·크기 그대로): 화강암 둘레돌 + 흙 + 잎 덤불 위에 송이송이 핀 꽃."""
    x, z = float(q[0]), float(q[1])
    lathe(m, x, z, [(2.6, 0.0), (2.6, 0.26), (2.56, 0.3), (2.4, 0.3), (2.38, 0.2)], hexcol("#c9c3b6"), seg=28)
    lathe(m, x, z, [(2.39, 0.2), (2.39, 0.23), (2.1, 0.3), (1.5, 0.36), (0.7, 0.4), (0.02, 0.41)], hexcol("#4f8a3e"), seg=24,
          cols=[hexcol("#6b5340"), hexcol("#4a8239"), hexcol("#4f8a3e"), hexcol("#569443"), hexcol("#5a9a46")])    # 흙 가장자리 + 낮은 잎 둔덕
    def mound(r): return float(np.interp(r, [0, 0.7, 1.5, 2.1, 2.39], [0.41, 0.4, 0.36, 0.3, 0.23]))
    if foliage_on():                                                          # 걸어 보기: 네모난 덩어리 대신 잎과 꽃이 달린 꽃 덤불
        for r_, n_ in ((0.0, 1), (0.85, 6), (1.65, 11)):
            for k in range(n_): a = k * 2 * np.pi / n_ + r_; bush_mark(m, x + np.cos(a) * r_, mound(r_) - 0.04, z + np.sin(a) * r_, 0.47, "bed", 0.9)
    for k in range(46):                                                       # 꽃송이 (둔덕 위에 촘촘히)
        a, r = DR.uniform(0, 2 * np.pi), 2.1 * np.sqrt(DR.uniform(0.0, 1.0)); px, pz = x + np.cos(a) * r, z + np.sin(a) * r
        rr = DR.uniform(0.13, 0.2)
        foliage_on() or blob(px, mound(r) + rr * 0.35, pz, rr, mix(col, hexcol("#ffffff"), DR.uniform(0, 0.3)) if k % 5 else mix(C["leaf"], C["leaf2"], 0.5), seg=6)
def bench(x, z, yaw):
    """물가 산책로 벤치: 수로 쪽을 바라봐요."""
    if on_road((x, z), 1.0): return
    i = int(np.argmin(np.hypot(PX - x, PZ - z))); s = 1.0 if (x - PX[i]) * NX[i] + (z - PZ[i]) * NZ[i] > 0 else -1.0
    park_bench(m, x, 0.0, z, (np.cos(yaw), -np.sin(yaw)), (-s * NX[i], -s * NZ[i]))
PANT_COLS = [hexcol(c) for c in ("#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#c9b79c")]
def person(x, z, col, y=0.0, sit=False, face=None):
    """산책하는 시민 (figures.standing_person). sit=True 면 돗자리·계단에 앉은 사람."""
    yaw = rng.uniform(0, 2 * np.pi) if face is None else np.arctan2(-(face[1] - z), face[0] - x) + rng.uniform(-0.3, 0.3); kid = rng.random() < 0.25; sc = rng.uniform(0.68, 0.76) if kid else rng.uniform(0.95, 1.05)
    skin, hair, pants = SKIN[rng.integers(0, 3)], HAIR[rng.integers(0, 4)], PANT_COLS[rng.integers(0, 5)]
    style = str(rng.choice(HAIR_STYLES)); sleeve = "long" if rng.random() < 0.4 else "short"
    if sit:
        seated_person(m, x, y, z, yaw, hexcol(col), pants, skin=skin, hair=hair, scale=sc, style=style, sleeve=sleeve)
    else:
        bag = hexcol(str(rng.choice(["#6b4f3a", "#2f2f35", "#c7a27c"]))) if rng.random() < 0.3 else None
        standing_person(m, x, y, z, yaw, hexcol(col), pants, skin=skin, hair=hair, scale=sc,
                        pose=int(rng.choice([0, 0, 1, 2, 2])), skirt=bool(style in ("long", "pony") and rng.random() < 0.5),
                        style=style, sleeve=sleeve, bag=bag)
# 큰길 다리 위(호수1교)에 놓일 사람·풀·자전거는 버리는 모형에 그려요 (난수는 그대로 써서 다른 자리는 바뀌지 않게)
wtree, tree, lamp, bench = _prop(wtree), _prop(tree), _prop(lamp), _prop(bench)
_person0, _wreeds0, _tuft0, _wildflower0, _bicycle0 = person, wreeds, tuft, wildflower, bicycle
def person(x, z, *a, **k):
    global m
    if not on_road((x, z), 0.6): return _person0(x, z, *a, **k)
    keep, m = m, Mesh(); _person0(x, z, *a, **k); m = keep
def wreeds(mm, x, z, *a, **k): return _wreeds0(Mesh() if on_road((x, z), 0.8) else mm, x, z, *a, **k)
def tuft(mm, x, y, z, *a, **k): return _tuft0(Mesh() if on_road((x, z), 0.5) else mm, x, y, z, *a, **k)
def wildflower(mm, x, y, z, *a, **k): return _wildflower0(Mesh() if on_road((x, z), 0.5) else mm, x, y, z, *a, **k)
def bicycle(mm, x, z, *a, **k): return _bicycle0(Mesh() if on_road((x, z), 0.8) else mm, x, z, *a, **k)
person, wreeds, tuft, wildflower, bicycle = _prop(person), _prop(wreeds), _prop(tuft), _prop(wildflower), _prop(bicycle)
# ── 배에 탄 사람·배 모양 (tools/figures.py, 2026-12-06 다시 만듦) ──────────────
PADDLE_BLADE = hexcol("#f2c230"); PANTS = hexcol("#2f3b4c")                # 사진처럼 노란 노 날, 검은 자루
CANOE_GLASS, CANOE_RIM, CANOE_SEAT = hexcol("#cdeaf2"), hexcol("#2c3036"), hexcol("#3a3f46")
def kayak_empty(col):
    """선착장에 묶인 빈 카약: 갑판 위에 노가 비스듬히 놓여 있어요."""
    kayak_hull(m, col, y0=WY)
    m.beam((-0.95, WY + 0.31, 0.16), (0.95, WY + 0.31, -0.16), 0.04, 0.04, hexcol("#2a2d31"))
    for u, v in ((-1.15, 0.2), (1.15, -0.2)):
        m.box((u, WY + 0.29, v), (0.42, 0.025, 0.15), PADDLE_BLADE, yaw=0.17)
def canoe_empty():
    """선착장에 묶인 빈 투명 카약의 테두리·좌석 (투명 몸통은 따로)."""
    canoe_trim(m, CANOE_RIM, CANOE_SEAT, WY)
    m.beam((-1.0, WY + 0.04, 0.12), (1.0, WY + 0.04, -0.12), 0.04, 0.04, hexcol("#2a2d31"))
    for u, v in ((-1.2, 0.15), (1.2, -0.15)):
        m.box((u, WY + 0.03, v), (0.42, 0.02, 0.16), PADDLE_BLADE, yaw=0.12)
CANOE_SEATS = (-0.8, 0.55)
def canoe_paddlers(riders):
    """두 사람이 탄 투명 카약: 테두리·좌석·사람(다리까지 비쳐 보여요). riders = [(옷색, 조끼색, 머리색, 머리모양, 모자), ...] 뒤→앞."""
    canoe_trim(m, CANOE_RIM, CANOE_SEAT, WY, seats=CANOE_SEATS)
    for u, (shirt, vest, hair, style, cap) in zip(CANOE_SEATS, riders):
        seated_person(m, u, WY + 0.03, 0.0, 0.0, shirt, PANTS, hair=hair, vest=vest, cap=cap, arms=None, legs="out", style=style)
def kayak_paddler(col, shirt, vest, hair, cap):
    """노 젓는 사람이 탄 카약 (노와 팔은 따로 움직이는 조각)."""
    kayak_hull(m, col, y0=WY, cockpit=-0.1)
    seated_person(m, -0.1, WY + 0.1, 0.0, 0.0, shirt, PANTS, hair=hair, vest=vest, cap=cap, arms=None, legs=False, style="short")
PADDLE_PIVOT = (-0.1, WY + 0.1 + 0.45, 0.0)                     # 노 젓는 팔이 도는 자리 (카약 기준: 앞, 높이, 옆)

# ── 산책로: 가로등, 벤치, 갈대, 수련, 시민, 자전거 ─────────────────
for i in range(0, NS, 6):
    for s in (-1, 1):
        q = at(i, s * (HWs[i] + 5.4)); lamp(q[0], q[1])
        if i % 12 == 0: q = at(i + 1 if i + 1 < NS else i, s * (HWs[i] + 6.8)); bench(q[0], q[1], yaw_at(i))
BRIDGE_X = (77,)                                                              # 서쪽 수로 보행교 (OpenStreetMap 자리). 트라이볼 앞 GCF브릿지 등은 central_park_east.py 가 지도대로 놓아요
def on_bridge(q, pad=1.2):
    """다리 바닥 위(+여유)인가요? 다리 폭 방향(수로 방향) 2.4 m, 길이 방향(가로지름) 물 폭 + 4.5 m."""
    for bx in BRIDGE_X:
        ib_ = near(bx); c_ = at(ib_, 0); d = np.asarray(q, float) - c_
        along = abs(d[0] * TX[ib_] + d[1] * TZ[ib_]); across = abs(-d[0] * TZ[ib_] + d[1] * TX[ib_])
        if along < 2.4 + pad and across < HWs[ib_] + 6.0 + pad: return True
    return False
for _ in range(70):                                                           # 물가 갈대 무리 (다리 위에는 두지 않아요)
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(2.1, 2.45)))
    n_, h_ = 5 + int(rng.integers(0, 4)), rng.uniform(0.9, 1.3)
    if on_bridge(q): continue
    wreeds(m, q[0], q[1], WR, n=n_, y=0.02, col=hexcol("#c9b46a"), h=h_)
for _ in range(60):
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] - rng.uniform(0.6, 3)))
    m.cyl((q[0], q[1]), rng.uniform(0.35, 0.6), 0.5, WY + 0.01, WY + 0.04, C["leaf2"] if rng.random() < 0.5 else C["leaf"], seg=6)
    if rng.random() < 0.3: blob(q[0], WY + 0.15, q[1], 0.16, hexcol("#f6a6c1"), seg=5)
COLS = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
for k in range(34):
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(3, 5.6))); person(q[0], q[1], COLS[k % 8])
# 자전거: 산책로 가 자전거 거치대에 세워 둔 공공자전거, 그 옆 사람
for k, x in enumerate((-90, 60, 170, 300)):
    i = near(x); s = 1 if k % 2 else -1; yw = yaw_at(i) + np.pi / 2
    for j in range(4):
        q = at(i, s * (HWs[i] + 6.6)) + np.array([TX[i], TZ[i]]) * (j * 0.75 - 1.1)
        bicycle(m, q[0], q[1], yw, col=hexcol(["#2f8f4f", "#2f6db5"][k % 2]), y=0.0, basket=True)
    q = at(i, s * (HWs[i] + 6.6)) + np.array([TX[i], TZ[i]]) * 2.2; person(q[0], q[1], COLS[(k + 3) % 8])

# ── 웨스트보트하우스 (남쪽 물가) + 선착장 + 카약 ────────────────────
ib = near(0); yb = yaw_at(ib); tb = np.array([TX[ib], TZ[ib]]); nb = np.array([NX[ib], NZ[ib]])
bc = at(ib, HWs[ib] + 14)
def B(u, v): return bc + tb * u + nb * v
m.box((bc[0], 0, bc[1]), (16, 0.25, 9), C["coping"], yaw=yb)
m.box((bc[0], 0.25, bc[1]), (14, 3.4, 7.2), C["glass"], yaw=yb, top=C["white"])
def _bpt(u, v, y): q = B(u, v); return np.array([q[0], y, q[1]])
for k in range(9):                                                   # 유리벽 세로 살: 네 면 모두 (앞면 자리는 그대로)
    q = B(-7 + k * 14 / 8, -3.62); m.box((q[0], 0.25, q[1]), (0.14, 3.4, 0.14), C["frame"], yaw=yb)
    q = B(-7 + k * 14 / 8, 3.62); m.box((q[0], 0.25, q[1]), (0.12, 3.4, 0.12), C["frame"], yaw=yb)
for u in (-7.02,):
    for v in np.linspace(-3.6, 3.6, 5)[1:-1]: q = B(u, v); m.box((q[0], 0.25, q[1]), (0.12, 3.4, 0.12), C["frame"], yaw=yb)
for yy, hh in ((0.25, 0.12), (2.5, 0.08)):                           # 문턱 틀 · 가로 살 (둘레를 한 바퀴)
    for v in (-3.63, 3.63): q = B(0, v); m.box((q[0], yy, q[1]), (14.1, hh, 0.1), C["frame"], yaw=yb)
    for u in (-7.03,): q = B(u, 0); m.box((q[0], yy, q[1]), (0.1, hh, 7.3), C["frame"], yaw=yb)
q = B(0, 0); m.box((q[0], 3.36, q[1]), (14.16, 0.3, 7.36), C["white"], yaw=yb)                       # 위 흰 띠 (처마 밑 테)
q = B(5.85, 0); m.box((q[0], 0.25, q[1]), (2.5, 3.42, 7.4), hexcol("#ecebe6"), yaw=yb)              # 동쪽 끝 흰 벽 (매표·창고)
for v in (-3.71, 3.71):                                              # 흰 벽의 작은 창 두 개
    for u in (5.2, 6.5): q = B(u, v); m.box((q[0], 1.3, q[1]), (0.75, 1.0, 0.04), C["glass2"], yaw=yb); m.box((q[0], 1.24, q[1]), (0.85, 0.06, 0.08), C["frame"], yaw=yb)
q = B(-0.875, -3.64)                                                 # 앞문: 양쪽으로 여는 유리문 (문 위 가로틀 + 가운데 틀 + 긴 손잡이)
q = B(-0.875, -3.64); m.box((q[0], 2.28, q[1]), (1.75, 0.1, 0.12), C["frame"], yaw=yb)
q = B(-0.875, -3.64); m.box((q[0], 0.25, q[1]), (0.07, 2.05, 0.1), C["frame"], yaw=yb)
for su in (-1, 1): q = B(-0.875 + su * 0.15, -3.7); m.box((q[0], 0.95, q[1]), (0.04, 0.8, 0.04), hexcol("#c9ccd0"), yaw=yb)
q = B(-0.875, -3.78); m.box((q[0], 2.6, q[1]), (3.4, 0.62, 0.08), hexcol("#1f5f8b"), yaw=yb)        # 간판: 파란 판 + 흰 배·물결 그림
for k in range(5): q = B(-2.1 + k * 0.32, -3.83); m.box((q[0], 2.72, q[1]), (0.2, 0.05, 0.02), hexcol("#9fd0e8"), yaw=yb)
q = B(-0.1, -3.83); m.box((q[0], 2.8, q[1]), (1.2, 0.14, 0.02), hexcol("#f7f7f2"), yaw=yb); q = B(-0.2, -3.83); m.box((q[0], 2.94, q[1]), (0.6, 0.14, 0.02), hexcol("#f7f7f2"), yaw=yb)
_ry = [3.75 + 0.5 * np.sin(k / 17 * np.pi * 1.5) for k in range(18)]
for k in range(18):
    q = B(-8.5 + k + 0.5, 0); y = _ry[k]
    m.box((q[0], y, q[1]), (1.05, 0.22, 10.2), C["roof"], yaw=yb)
    q = B(-8.5 + k + 0.5, 5.1); m.box((q[0], y - 0.06, q[1]), (1.05, 0.06, 0.06), shade(C["roof"], 0.3), yaw=yb)       # 지붕 끝 그림자 줄
    q = B(-8.5 + k + 0.5, -5.1); m.box((q[0], y - 0.06, q[1]), (1.05, 0.06, 0.06), shade(C["roof"], 0.3), yaw=yb)
for v in (-4.6, 4.6):                                                # 지붕 받침 보 (기둥을 이어요)
    for k in range(17): m.beam(_bpt(-8 + k, v, _ry[k] - 0.1), _bpt(-7 + k, v, _ry[k + 1] - 0.1), 0.16, 0.2, C["white"])
for u in (-8, 8):
    for v in (-4.6, 4.6): q = B(u, v); m.cyl((q[0], q[1]), 0.14, 0.14, 0, 3.8, C["white"], seg=12); m.cyl((q[0], q[1]), 0.2, 0.2, 0.25, 0.4, C["coping"], seg=12)
for u in (-3.3, 1.55):                                               # 문 양옆 화분 (돌 화분 + 둥근 관목)
    q = B(u, -4.15); m.box((q[0], 0.25, q[1]), (1.1, 0.5, 0.55), hexcol("#c7c1b4"), yaw=yb); m.box((q[0], 0.73, q[1]), (1.18, 0.06, 0.63), hexcol("#d8d2c6"), yaw=yb)
    for j in (-0.3, 0.05, 0.32): p_ = B(u + j, -4.15); blob(p_[0], 0.98, p_[1], 0.26 - abs(j) * 0.1, C["leaf"] if j else C["leaf2"], seg=8)
dc = at(ib, HWs[ib] - 1.0)                                          # 물 위로 나온 데크: 널빤지 + 테두리 + 말뚝 + 밧줄 난간
def _dpt(u, v, y): q = dc + tb * u + nb * v; return np.array([q[0], y, q[1]])
m.box((dc[0], -0.1, dc[1]), (16, 0.2, 3.6), shade(C["deck2"], 0.35), yaw=yb)                        # 널빤지 밑 (틈으로 보여요)
DECKW = [C["deck"], mix(C["deck"], C["deck2"], 0.35), mix(C["deck"], hexcol("#b58b62"), 0.5)]
for k in range(100):                                                 # 널빤지: 수로 방향으로 16 cm 마다, 1 cm 틈
    u0 = -8 + k * 0.16; cc = DECKW[int(DR.integers(0, 3))]
    m.quad(_dpt(u0 + 0.005, -1.8, 0.12), _dpt(u0 + 0.155, -1.8, 0.12), _dpt(u0 + 0.155, 1.8, 0.12), _dpt(u0 + 0.005, 1.8, 0.12), cc)
for v in (-1.8, 1.8):                                                # 옆 테두리 판
    m.quad(_dpt(-8.02, v * 1.008, 0.125), _dpt(8.02, v * 1.008, 0.125), _dpt(8.02, v * 1.008, -0.14), _dpt(-8.02, v * 1.008, -0.14), C["deck2"])
for u in (-8.02, 8.02): m.quad(_dpt(u, -1.82, 0.125), _dpt(u, 1.82, 0.125), _dpt(u, 1.82, -0.14), _dpt(u, -1.82, -0.14), C["deck2"])
for u in (-6.5, -2.5, 2.5, 6.5):                                     # 물속 말뚝
    q = dc + tb * u - nb * 1.98; m.cyl((q[0], q[1]), 0.13, 0.13, WY - 0.6, 0.5, shade(C["deck2"], 0.15), seg=10, top=shade(C["deck2"], 0.3))
for k in range(17):
    q = dc + tb * (-8 + k) - nb * 1.7; m.box((q[0], 0.12, q[1]), (0.06, 0.8, 0.06), C["deck2"])
    m.box((q[0], 0.92, q[1]), (0.09, 0.04, 0.09), shade(C["deck2"], 0.25))                              # 기둥 갓
    if k < 16 and k not in (7, 8):                                   # 밧줄 (가운데 두 칸은 배 타는 곳이라 비워요)
        rp = [_dpt(-8 + k + t, -1.7, 0.84 - 0.12 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 5)]
        for a, b in zip(rp[:-1], rp[1:]): m.beam(a, b, 0.025, 0.025, hexcol("#e3d6b8"))
_lr = dc + tb * -4.5 - nb * 1.74                                     # 구명환 (주황·흰 띠)
_ring = [np.array([_lr[0], 0.55, _lr[1]]) + np.array([tb[0], 0, tb[1]]) * 0.26 * np.cos(t) + np.array([0, 0.26 * np.sin(t), 0]) for t in np.linspace(0, 2 * np.pi, 13)]
for k, (a, b) in enumerate(zip(_ring[:-1], _ring[1:])): m.beam(a, b, 0.09, 0.09, hexcol("#f26a2e") if k % 3 else hexcol("#f4f2ee"))
for u in (-7.5, -0.5, 0.5, 7.5):                                     # 배 묶는 쇠 고리(클리트)
    q = dc + tb * u - nb * 1.45; m.box((q[0], 0.12, q[1]), (0.3, 0.06, 0.07), IRON, yaw=yb); m.box((q[0], 0.12, q[1]), (0.08, 0.1, 0.07), IRON, yaw=yb)
KAYAK = {"r": build(kayak_empty, C["kayakR"]), "y": build(kayak_empty, C["kayakY"]), "c": build(canoe_empty)}
CANOE_SHELL = build(lambda: canoe_shell(m, CANOE_GLASS, WY))
# 카약·카누 빌리는 곳은 동쪽 이스트보트하우스예요 (central_park_east.py). 웨스트보트하우스는 수상택시 타는 곳.

# ── 수상택시 ───────────────────────────────────────────────
TAXI_PEOPLE = [(-2.2, -0.42, hexcol("#e07a5f"), HAIR[1], "long"), (-2.2, 0.42, hexcol("#3f6fb5"), HAIR[0], "short"),
               (-1.45, 0.82, hexcol("#2a9d8f"), HAIR[3], "short"), (-0.7, -0.82, hexcol("#f2cc8f"), HAIR[2], "pony"),
               (-0.7, -0.42, hexcol("#6d597a"), HAIR[0], "short"), (0.05, 0.42, hexcol("#e9edf2"), HAIR[1], "bun"),
               (0.8, -0.82, hexcol("#81b29a"), HAIR[0], "short")]
TAXI = build(lambda: water_taxi(m, WY, TAXI_PEOPLE)); TAXI_GLASS = build(lambda: water_taxi_glass(m, WY))
for k, (x, side, rev) in enumerate([(-60, 6, False), (90, -5, True), (260, 3, False), (380, -4, True)]):
    i = near(x); q = at(i, side)
    PARTS.append((f"taxi-{k}", "taxi", TAXI, (q[0], 0, q[1]), yaw_at(i) + (np.pi if rev else 0), {"kind": "taxi", "i": i, "side": side, "rev": rev}))
    PARTS.append((f"taxi-{k}-glass", "taxi-glass", TAXI_GLASS, (q[0], 0, q[1]), yaw_at(i) + (np.pi if rev else 0),
                  {"kind": "glass", "boat": f"taxi-{k}", "pivot": [0, 0, 0]}))
VESTS = [hexcol("#25282d"), hexcol("#f28c28"), hexcol("#25282d"), hexcol("#e4533f")]      # 사진 속 구명조끼는 대부분 검은색
SHIRTS = [hexcol(c) for c in ("#3f6fb5", "#2a9d8f", "#6d597a", "#e9edf2", "#81b29a", "#e07a5f", "#f2cc8f")]
def paddle_part(name, boat, pivot, yaw, q, shirt, sleeve, phase):
    """노와 팔: 지도에서는 제자리에 보이도록 실제 자리에, 걸어 보기는 배에 붙여 노를 저어요."""
    pu, py, pv = pivot; c_, s_ = np.cos(yaw), np.sin(yaw)
    PARTS.append((name, name, build(lambda: paddle_arms(m, shirt, SKIN[0], PADDLE_BLADE, sleeve)),
                  (q[0] + pu * c_ + pv * s_, py, q[1] - pu * s_ + pv * c_), yaw,
                  {"kind": "paddle", "boat": boat, "pivot": [pu, py, pv], "phase": phase}))
def lane_safe(i, off, r):
    """수상택시는 수로 가운데에서 ±5 m 줄로 다녀요(central_park_east.py 14). 떠다니는 배(반지름 r, 출렁임 1.6 m)가 그 줄에 걸리지 않게
    가운데 띠나 물가 쪽 띠 가운데 가까운 곳으로 옮겨요."""
    lo_in, hi_out, wall = 5.0 - 1.3 - 1.6 - r, 5.0 + 1.3 + 1.6 + r, HWs[i] - 1.5 - r
    c = [float(np.clip(off, -lo_in, lo_in))] if lo_in > 0 else [0.0]
    if wall >= hi_out: c += [float(np.sign(off or 1) * np.clip(abs(off), hi_out, wall))]
    return min(c, key=lambda v: abs(v - off))
kk = 0
for k, (x, f, a, kind) in enumerate([(-110, -0.4, 0.2, "c"), (-100, -0.2, -0.1, "r"), (140, 0.3, 3.0, "c"), (200, -0.3, 0.1, "c"), (330, 0.2, 0.3, "y")]):
    i = near(x); q = at(i, lane_safe(i, f * HWs[i], 1.3)); yaw = yaw_at(i) + a
    if kind == "c":                                                         # 투명 카약에 두 사람
        riders = []
        for j in range(2):
            riders.append((SHIRTS[kk % 7], VESTS[kk % 4], HAIR[kk % 4], HAIR_STYLES[(kk * 3) % 5], hexcol("#f2f2f2") if kk % 3 == 1 else None)); kk += 1
        PARTS.append((f"kayak-{k}", f"canoe-{k}", build(canoe_paddlers, riders), (q[0], 0, q[1]), yaw, {"kind": "drift", "phase": k * 1.7}))
        PARTS.append((f"kayak-{k}-glass", "canoe-glass", CANOE_SHELL, (q[0], 0, q[1]), yaw, {"kind": "glass", "boat": f"kayak-{k}", "pivot": [0, 0, 0]}))
        for j, u in enumerate(CANOE_SEATS):
            paddle_part(f"paddle-{k}-{j}", f"kayak-{k}", (u, WY + 0.03 + 0.45, 0.0), yaw, q, riders[j][0], "long" if (k + j) % 2 else "short", k * 0.8 + j * 0.35)
    else:                                                                   # 1인 카약
        shirt, vest, hair = SHIRTS[kk % 7], VESTS[(kk + 1) % 4], HAIR[kk % 4]; kk += 1
        PARTS.append((f"kayak-{k}", f"kayak-paddler-{k}", build(kayak_paddler, C["kayakR"] if kind == "r" else C["kayakY"], shirt, vest, hair, None),
                      (q[0], 0, q[1]), yaw, {"kind": "drift", "phase": k * 1.7}))
        paddle_part(f"paddle-{k}", f"kayak-{k}", PADDLE_PIVOT, yaw, q, shirt, "short", k * 0.8)
def moonboat(outer, people):
    """문보트(송도 센트럴파크 사진 참고): 초승달 모양 배. 안쪽은 주황빛 나무, 받침배 위에 떠 있어요."""
    seat = moon_boat(m, WY, outer, hexcol("#d08a4e"), hexcol("#5d6670"))
    for v, shirt, sc, hair, style in people:
        seated_person(m, -0.12, seat + 0.01, v, 0.0, hexcol(shirt), PANTS, hair=hair, scale=sc, style=style, legs="up")
MOON_PEOPLE = [[(-0.3, "#e07a5f", 1.0, HAIR[1], "long"), (0.3, "#3f6fb5", 1.0, HAIR[0], "short")],
               [(-0.3, "#2a9d8f", 1.0, HAIR[3], "short"), (0.28, "#ffb703", 0.72, HAIR[2], "pony")],
               [(-0.3, "#6d597a", 1.0, HAIR[0], "bun"), (0.3, "#f2cc8f", 0.95, HAIR[1], "short")]]
for k, (x, f, col, rot) in enumerate([(-40, -0.55, "#f6eedb", 0.6), (-25, -0.2, "#fbe7a1", 2.4), (-50, 0.3, "#f7d6de", 4.0)]):
    i = near(x); q = at(i, lane_safe(i, f * HWs[i], 2.0))
    PARTS.append((f"moonboat-{k}", f"moonboat-{k}", build(moonboat, hexcol(col), MOON_PEOPLE[k]), (q[0], 0, q[1]), rot, {"kind": "drift", "phase": 2 + k * 2.3}))
# 패밀리보트 (흰 차양 페달 보트)
FAMILY = [[(-0.45, -0.3, hexcol("#3f6fb5"), 1.0, HAIR[0], "short"), (-0.45, 0.3, hexcol("#e07a5f"), 1.0, HAIR[1], "long"),
           (0.35, 0.0, hexcol("#ffb703"), 0.7, HAIR[2], "pony")],
          [(-0.45, -0.3, hexcol("#2a9d8f"), 1.0, HAIR[3], "short"), (-0.45, 0.3, hexcol("#f2cc8f"), 0.72, HAIR[0], "bun")]]
for k, (x, f, a) in enumerate([(60, 0.35, 0.4), (255, -0.3, 2.8)]):
    i = near(x); q = at(i, lane_safe(i, f * HWs[i], 2.0))
    PARTS.append((f"family-{k}", f"family-{k}", build(lambda k=k: family_boat(m, WY, hexcol("#f6f6f3"), FAMILY[k])),
                  (q[0], 0, q[1]), yaw_at(i) + a, {"kind": "drift", "phase": 5 + k * 1.9}))

# ── 토끼섬: 진짜 토끼섬은 동쪽 넓은 호수에 있어요 (central_park_east.py 가 지도 자리에 만들어요). 여기 자리 이름만 남겨 둬요.
ii = near(-75); ic = at(ii, -0.35 * HWs[ii])

# ── 분수: 물줄기가 줄지어 솟음 ─────────────────────────────────
for k, x in enumerate(np.arange(150, 230, 8)):
    i = near(x); h = 3.5 + 1.8 * np.sin(k * 1.3)
    R = 1.0 + 0.25 * h
    PARTS.append((f"jet-{k}", f"jet-{k}", build(lambda h=h, R=R: fountain_jet(m, h, R)), (PX[i], WY, PZ[i]), 0.0,
                  {"kind": "jet", "phase": k * 0.7, "h": round(float(h), 2), "R": round(float(R), 2)}))
    # (분수 아래 둥근 판은 뺐어요 — 걸어 보기에서 물보라·물결로 그려요)

# ── 수로 돌 호안: 사진처럼 화강암 블록을 두 켜로 엇갈려 쌓고(줄눈이 보여요), 위에는 앞으로 살짝 나온 갓돌 블록 ─────────
_FI = np.arange(NS, dtype=float)
def _cfr(f):
    """중심선 번호 f(소수도 됨)의 (중심 x·z, 남쪽 법선, 진행 방향, 반폭)."""
    c = np.array([np.interp(f, _FI, PX), np.interp(f, _FI, PZ)]); n = _unit([np.interp(f, _FI, NX), np.interp(f, _FI, NZ)])
    return c, n, np.array([n[1], -n[0]]), float(np.interp(f, _FI, HWs))
def _arc_f(off_fn, f0, f1, step):
    """f0~f1 구간을 물가에서 off_fn(f) 떨어진 선 위 길이 step 마다 나눈 f 값들."""
    ff = np.linspace(f0, f1, max(2, int((f1 - f0) * 40) + 1))
    pts = np.array([(lambda c, n, t, h: c + n * off_fn(f, h))(*_cfr(f)) for f in ff])
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    k = max(1, int(round(cum[-1] / step)))
    return np.interp(np.linspace(0, cum[-1], k + 1), cum, ff)
GRAN = [hexcol(c) for c in ("#bdb8ad", "#c8c3b8", "#b1ab9f", "#c3bdb0", "#aaa498")]; JOINT = hexcol("#6f6a61")
COPE = [hexcol(c) for c in ("#e0dbcf", "#d6d0c3", "#e6e1d6", "#d1cbbd")]
def _wpt(f, s, off, y):
    c, n, t, h = _cfr(f); q = c + n * s * (h + off); return np.array([q[0], y, q[1]])
def canal_edge(s, f0=0.0, f1=None):
    """수로 한쪽(s = 1 남쪽, -1 북쪽) 돌벽(중심에서 반폭+1.0 → +1.4, 높이 -0.35 → 0.08)과 갓돌(+1.37 → +2.06, 0.08)."""
    f1 = NS - 1 if f1 is None else f1
    W0, W1, Y0, Y1 = 1.0, 1.4, -0.35, 0.08
    wy = lambda o: Y0 + (Y1 - Y0) * (o - W0) / (W1 - W0)
    fs = _arc_f(lambda f, h: s * (h + 1.2), f0, f1, 0.6)
    for k in range(len(fs) - 1):                                               # 줄눈 색 뒷판 (블록 사이로 보여요)
        a, b = fs[k], fs[k + 1]
        Q = [_wpt(a, s, W0 - 0.05, wy(W0 - 0.05)), _wpt(b, s, W0 - 0.05, wy(W0 - 0.05)), _wpt(b, s, W1, Y1), _wpt(a, s, W1, Y1)]
        if s < 0: Q = Q[::-1]
        m.quad(*Q, JOINT)
    for course, (o0, o1) in enumerate(((W0 - 0.05, 1.2), (1.2, W1))):          # 두 켜: 아래 켜는 반 블록 엇갈려요
        sel = fs[course::2] if course == 0 else fs[1::2]
        for a, b in zip(sel[:-1], sel[1:]):
            ca, na, ta, ha = _cfr(a); cb, nb, tb_, hb = _cfr(b); col = GRAN[int(DR.integers(0, 5))]
            g = 0.013                                                           # 줄눈 반 폭
            def P(f, o, y, c_, n_, t_, h_, sgn):
                q = c_ + n_ * s * (h_ + o) + t_ * g * sgn
                return np.array([q[0], y, q[1]])
            lo, hi = o0 + 0.012, o1 - 0.012
            A = [P(a, lo, wy(lo), ca, na, ta, ha, 1), P(b, lo, wy(lo), cb, nb, tb_, hb, -1), P(b, hi, wy(hi), cb, nb, tb_, hb, -1), P(a, hi, wy(hi), ca, na, ta, ha, 1)]
            off = np.array([-s * na[0] * 0.009, 0.0085, -s * na[1] * 0.009])          # 벽면 법선 쪽(물 쪽 + 위)으로 1.2 cm 띄워요
            A = [q + off for q in A]
            if s < 0: A = A[::-1]
            m.quad(*A, col)
    fs2 = _arc_f(lambda f, h: s * (h + 1.6), f0, f1, 1.2)
    for a, b in zip(fs2[:-1], fs2[1:]):                                        # 갓돌 블록: 윗면 + 앞 턱 + 뒷면
        col = COPE[int(DR.integers(0, 4))]; g = 0.006
        ca, na, ta, ha = _cfr(a); cb, nb, tb_, hb = _cfr(b)
        def Q(c_, n_, t_, h_, o, y, sgn): q = c_ + n_ * s * (h_ + o) + t_ * g * sgn; return np.array([q[0], y, q[1]])
        T = [Q(ca, na, ta, ha, 1.37, Y1, 1), Q(cb, nb, tb_, hb, 1.37, Y1, -1), Q(cb, nb, tb_, hb, 2.06, Y1, -1), Q(ca, na, ta, ha, 2.06, Y1, 1)]
        F = [Q(ca, na, ta, ha, 1.37, Y1 - 0.11, 1), Q(cb, nb, tb_, hb, 1.37, Y1 - 0.11, -1), T[1], T[0]]
        Bk = [T[3], T[2], Q(cb, nb, tb_, hb, 2.06, -0.02, -1), Q(ca, na, ta, ha, 2.06, -0.02, 1)]
        for R in (T, F, Bk): m.quad(*(R if s > 0 else R[::-1]), col if R is T else shade(col, 0.12))
for s in (-1, 1): canal_edge(s)

# ── 남쪽 물가 계단 테라스: 블록을 엇갈려 깐 돌계단, 앞 모서리는 깎은 턱(코)과 그림자 줄, 양 끝은 옆면으로 막아요 ─────────
# 디딤판 높이·자리는 예전 상자와 똑같아요(걸을 곳 그대로). 상자 대신 이어진 계단이라 이음매 겹침·깜빡임이 없어요.
def terrace(i0, i1):
    f0, f1 = i0 - 2.05 / 4.0, (i1 - 1) + 2.05 / 4.0
    for st in range(4):
        oc = 1.2 - st * 0.9; of, ob = oc - 0.45, oc + 0.45; yt = WY + 0.1 + (3 - st) * 0.25
        ylow = (WY + 0.1 + (2 - st) * 0.25) if st < 3 else WY - 0.05                # 앞 면이 내려가는 곳 (아래 디딤판 / 물)
        fs = _arc_f(lambda f, h: h + oc, f0, f1, 1.15)
        sh = 0.5 if st % 2 else 0.0                                              # 켜마다 반 블록 엇갈림
        if sh:
            mid = (fs[:-1] + fs[1:]) / 2; fs = np.concatenate([[fs[0]], mid, [fs[-1]]])
        for a, b in zip(fs[:-1], fs[1:]):                                      # 줄눈 (디딤판보다 1.5 cm 낮은 짙은 판)
            m.quad(_wpt(a, 1, of + 0.04, yt - 0.015), _wpt(b, 1, of + 0.04, yt - 0.015), _wpt(b, 1, ob, yt - 0.015), _wpt(a, 1, ob, yt - 0.015), JOINT)
        for k, (a, b) in enumerate(zip(fs[:-1], fs[1:])):
            col = GRAN[int(DR.integers(0, 5))] if st % 2 == 0 else COPE[int(DR.integers(0, 4))]
            ca, na, ta, ha = _cfr(a); cb, nb, tb_, hb = _cfr(b)
            ga = 0.0 if k == 0 else 0.011; gb = 0.0 if k == len(fs) - 2 else 0.011
            def P(o, y, end, gap=False):                                       # 줄눈 틈은 디딤판에만 (앞면은 이어져 물이 비쳐 보이지 않게)
                c_, n_, t_, h_ = (ca, na, ta, ha) if end == 0 else (cb, nb, tb_, hb)
                q = c_ + n_ * (h_ + o) + (t_ * (ga if end == 0 else -gb) if gap else 0); return np.array([q[0], y, q[1]])
            m.quad(P(of + 0.045, yt, 0, 1), P(of + 0.045, yt, 1, 1), P(ob, yt, 1, 1), P(ob, yt, 0, 1), col)                # 디딤판
            m.quad(P(of, yt - 0.035, 0), P(of, yt - 0.035, 1), P(of + 0.045, yt, 1), P(of + 0.045, yt, 0), mix(col, hexcol("#f4f1ea"), 0.35))   # 깎은 모서리 (밝게)
            m.quad(P(of, yt - 0.075, 0), P(of, yt - 0.075, 1), P(of, yt - 0.035, 1), P(of, yt - 0.035, 0), col)          # 코 앞면
            m.quad(P(of + 0.035, yt - 0.075, 0), P(of + 0.035, yt - 0.075, 1), P(of, yt - 0.075, 1), P(of, yt - 0.075, 0), shade(col, 0.45))   # 코 밑 (그림자 줄)
            m.quad(P(of + 0.035, ylow - 0.02, 0), P(of + 0.035, ylow - 0.02, 1), P(of + 0.035, yt - 0.075, 1), P(of + 0.035, yt - 0.075, 0), shade(col, 0.18))   # 챌판 (조금 어둡게)
            if st == 0: m.quad(P(ob, yt, 0), P(ob, yt, 1), P(ob, -0.02, 1), P(ob, -0.02, 0), shade(col, 0.1))             # 맨 위 뒤 턱 (갓돌보다 2 cm 높아요)
        for f_, sg in ((f0, -1), (f1, 1)):                                     # 양 끝 옆면
            c_, n_, t_, h_ = _cfr(f_)
            E = lambda o, y: np.array([*(c_ + n_ * (h_ + o))[:1], y, *(c_ + n_ * (h_ + o))[1:]])
            m.quad(E(of, -1.1), E(ob, -1.1), E(ob, yt), E(of, yt), shade(GRAN[2], 0.1))
terrace(near(20), near(70))
for i in range(near(20), near(70)):
    if rng.random() < 0.5: q = at(i, HWs[i] + 0.3); person(q[0], q[1], COLS[rng.integers(0, 8)], y=WY + 0.375, sit=True, face=at(i, 0))

# ── 아치 다리 2개 ────────────────────────────────────────────
def _ease_b(u, e=0.35):
    u = float(np.clip(u, 0, 1)); v = 1.0 / (1 - e)
    if u < e: return v * u * u / (2 * e)
    if u > 1 - e: return 1 - v * (1 - u) ** 2 / (2 * e)
    return v * (e / 2 + u - e)
def bridge(i, W2=2.4):
    """수로를 건너는 보행교: 양 끝은 땅에서 부드럽게 오르고(갑자기 솟지 않게), 가운데 마루는 수상택시(±5 m 줄)가 지나갈 높이."""
    span = HWs[i] + 6.0; T_ = np.linspace(-1, 1, 41); top = (5.0 + 1.6 + 0.6) / span          # 마루: 택시 줄 + 배 폭 + 여유
    pts = [(at(i, t * span), 0.08 + 2.9 * _ease_b((1 - abs(t)) / (1 - top)) + 0.2 * (1 - t * t)) for t in T_]; tv = np.array([TX[i], TZ[i]]) * W2
    for k in range(len(T_) - 1):
        (a, ya), (b, yb_) = pts[k], pts[k + 1]
        A = [np.array([a[0] - tv[0], ya, a[1] - tv[1]]), np.array([a[0] + tv[0], ya, a[1] + tv[1]])]
        Bq = [np.array([b[0] - tv[0], yb_, b[1] - tv[1]]), np.array([b[0] + tv[0], yb_, b[1] + tv[1]])]
        m.quad(A[0], A[1], Bq[1], Bq[0], C["white"] if k % 2 else mix(C["white"], C["coping"], 0.55))          # 판: 1 m 쯤마다 줄눈 진 포장
    bridge_dress([p for p, _ in pts], [y for _, y in pts], np.array([TX[i], TZ[i]]), W2, 0.45)
BR_EDGE, BR_GIRDER, BR_UNDER, BR_RAIL, BR_HAND = hexcol("#ebe7de"), hexcol("#8f979e"), hexcol("#5f656b"), hexcol("#4a525a"), hexcol("#a5764a")
PIER = [hexcol("#c9c3b6"), hexcol("#d8d2c6")]
def rail_run(E, h=1.05, post=1.6, bal=0.13, col=None):
    """난간 한 줄 (사진의 보행교처럼): 촘촘한 세로 살 + 아래 가로대 + 기둥 + 나무 손잡이. E = 바닥 위 난간 줄의 점들 (x, y, z)."""
    E = [np.asarray(p, float) for p in E]; col = col or BR_RAIL; up = np.array([0.0, 1.0, 0.0])
    seg = [np.linalg.norm((b - a)[[0, 2]]) for a, b in zip(E[:-1], E[1:])]; cum = np.concatenate([[0], np.cumsum(seg)])
    at_s = lambda s_: np.array([np.interp(s_, cum, [p[k] for p in E]) for k in range(3)])
    for a, b in zip(E[:-1], E[1:]):
        m.beam(a + up * h, b + up * h, 0.085, 0.05, BR_HAND)                    # 나무 손잡이
        m.beam(a + up * (h - 0.08), b + up * (h - 0.08), 0.035, 0.03, col)     # 손잡이 밑 쇠 띠
        m.beam(a + up * 0.1, b + up * 0.1, 0.04, 0.035, col)                    # 아래 가로대
    n_p = max(1, int(round(cum[-1] / post)))
    for s_ in np.linspace(0, cum[-1], n_p + 1): p = at_s(s_); m.beam(p, p + up * (h - 0.02), 0.07, 0.07, col)
    for s_ in np.arange(bal * 0.5, cum[-1], bal):
        p = at_s(s_); bar(m, p + up * 0.1, p + up * (h - 0.08), 0.022, col)
def bridge_dress(C2, Y, side, hw, depth, pillars=True):
    """다리 판 옆·밑 손질 + 난간 + 끝 돌기둥. C2 = 다리 가운데 줄(x, z), Y = 판 높이, side = 옆 방향(2D 단위), hw = 반폭, depth = 옆면 깊이.
    옆면: 위는 밝은 콘크리트 띠(살짝 밖으로 나온 물끊기), 아래는 회색 쇠 거더, 밑면은 짙게."""
    side = _unit(side); S3 = np.array([side[0], 0.0, side[1]])
    P = lambda k, o, dy: np.array([C2[k][0], Y[k] + dy, C2[k][1]]) + S3 * o
    for k in range(len(C2) - 1):
        for sg in (-1, 1):
            o_e, o_g = sg * (hw + 0.03), sg * (hw - 0.03)
            Qs = [(P(k, o_e, 0.0), P(k + 1, o_e, 0.0), P(k + 1, o_e, -0.13), P(k, o_e, -0.13), BR_EDGE),        # 콘크리트 띠
                  (P(k, o_e, -0.13), P(k + 1, o_e, -0.13), P(k + 1, o_g, -0.13), P(k, o_g, -0.13), shade(BR_EDGE, 0.35)),   # 물끊기 밑
                  (P(k, o_g, -0.13), P(k + 1, o_g, -0.13), P(k + 1, o_g, -depth), P(k, o_g, -depth), BR_GIRDER),  # 거더
                  (P(k, sg * hw, 0.0), P(k + 1, sg * hw, 0.0), P(k + 1, o_e, 0.0), P(k, o_e, 0.0), BR_EDGE)]       # 판 끝 3 cm 이어 붙임
            for a, b, c, d, cc in Qs: m.quad(a, b, c, d, cc)
        m.quad(P(k, -(hw - 0.03), -depth), P(k + 1, -(hw - 0.03), -depth), P(k + 1, hw - 0.03, -depth), P(k, hw - 0.03, -depth), BR_UNDER)
    for sg in (-1, 1):
        E = [P(k, sg * (hw - 0.07), 0.0) for k in range(len(C2))]
        if pillars:                                                            # 끝 돌기둥 (갓 + 몸)
            for k in (0, len(C2) - 1):
                q = P(k, sg * (hw - 0.07), 0.0); yaw_ = -np.arctan2(side[1], side[0])
                m.box((q[0], q[1] - 0.05, q[2]), (0.34, 1.12, 0.34), PIER[0], yaw=yaw_)
                m.box((q[0], q[1] + 1.07, q[2]), (0.42, 0.09, 0.42), PIER[1], yaw=yaw_)
                sphere(m, q[0], q[1] + 1.2, q[2], 0.07, PIER[1], seg=8, rings=4)
            cut = lambda p0, p1: p0 + (p1 - p0) * (0.2 / max(np.linalg.norm((p1 - p0)[[0, 2]]), 0.2))
            E[0], E[-1] = cut(E[0], E[1]), cut(E[-1], E[-2])                      # 난간은 돌기둥 옆에서 시작
        rail_run(E)
for bx in BRIDGE_X: bridge(near(bx))

# ── 트라이볼 물마당 · 다리 · 둘레 보행로 (사진 참고: 밝은 콘크리트 다리, 가는 원기둥, 유리 난간) ─────────
TBC = {k: hexcol(v) for k, v in dict(deck="#e6e3dc", deck2="#dad6cd", fascia="#c9c4ba", under="#8f8c86", pier="#bcb7ad",
       rim="#d6d0c4", rim2="#c6c0b3", pave="#dcd6c9", pave2="#cdc6b7", walk="#cfc7b6", walk2="#c2baa8",
       steel="#5d636b", glass="#a9cdd9", water="#3f86ad").items()}
DECK_Y, LAND_Y = 0.08, 0.04    # 사진처럼 다리 판은 물 위로 아주 낮게(물보다 20 cm) — 물가 광장과 거의 같은 높이라 턱이 없어요
SLAB = 0.17                    # 다리 판 두께 (밑면이 물보다 3 cm 위)
RIM_Y = 0.065                  # 둘레 갓돌 윗면: 광장보다 4 cm 높고 다리 판보다 1.5 cm 낮아요 (다리가 갓돌 위에 얹혀요)
TERR_Y = LAND_Y - 0.015        # 물가 포장 마당 (위를 지나는 길보다 1.5 cm 낮게 — 낮은 눈높이에서 봐도 겹쳐 깜빡이지 않게)
V3 = lambda q, y: np.array([q[0], y, q[1]])
# 물: 물마당 네모 (물결은 걸어 보기에서 셰이더가 그려요 — extras.water2)
n0 = len(m.p); m.p += [np.array([x, TB_WY, z]) for x, z in TB_WATER]; m.c += [TBC["water"]] * 4; m.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]
# 둘레 갓돌: 변마다 물가 ~ 갓돌 바깥 끝(TB_ABUT) 사다리꼴. 모서리는 비스듬히 맞물려 겹치지 않아요(깜빡임 없이)
for k in range(4):
    a, b, ao, bo = TB_WATER[k], TB_WATER[(k + 1) % 4], TB_ABUT[k], TB_ABUT[(k + 1) % 4]
    soft_quad(m, V3(a, RIM_Y), V3(b, RIM_Y), V3(bo, RIM_Y), V3(ao, RIM_Y), TBC["rim"], TBC["rim2"], 2.0)
    m.quad(V3(a, TB_WY - 0.03), V3(b, TB_WY - 0.03), V3(b, RIM_Y), V3(a, RIM_Y), TBC["rim2"])
    m.quad(V3(ao, RIM_Y), V3(bo, RIM_Y), V3(bo, -0.3), V3(ao, -0.3), TBC["rim2"])

def _route_samples(pts, step=0.5):
    """꺾은선 pts 를 step m 마다 나눈 점 Q, 거리 S, 옆 방향 N."""
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    S_ = np.arange(0, cum[-1] + 1e-6, step)
    if S_[-1] < cum[-1] - 1e-3: S_ = np.append(S_, cum[-1])
    Q = np.stack([np.interp(S_, cum, P[:, 0]), np.interp(S_, cum, P[:, 1])], 1)
    T_ = np.gradient(Q, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)
    return S_, Q, N_, P

def soft_poly(poly, y, col, col2, scale):
    """볼록 다각형(2D 점들)을 높이 y 에 얼룩 색으로 칠해요."""
    n0 = len(m.p); m.p += [V3(q, y) for q in poly]; m.c += [mix(col, col2, soft_t(q[0], q[1], scale)) for q in poly]
    for k in range(1, len(poly) - 1): m.i += [n0, n0 + k, n0 + k + 1]

def tb_route(pts, w, col, col2, y=LAND_Y):
    """땅 위 보행로 한 줄 (낮은 포장길). 길끼리 겹치는 곳은 y 를 4 mm 씩 달리해 어느 길이 위인지 정해요(깜빡이지 않게).
    갈라지는 길은 끝이 이어지는 길 밑으로 들어가 가려지고, 두 길이 끝나며 만나는 곳은 tb_node 둥근 마당이 덮어요."""
    S_, Q, N_, _ = _route_samples(pts)
    L_, R_ = Q + N_ * (w / 2), Q - N_ * (w / 2)
    for j in range(len(S_) - 1):
        soft_quad(m, V3(L_[j], y), V3(L_[j + 1], y), V3(R_[j + 1], y), V3(R_[j], y), col, col2, 1.5)
        for E in (L_, R_): m.quad(V3(E[j], y), V3(E[j + 1], y), V3(E[j + 1], -0.3), V3(E[j], -0.3), TBC["fascia"])
    for j in (0, -1): m.quad(V3(L_[j], y), V3(R_[j], y), V3(R_[j], -0.3), V3(L_[j], -0.3), TBC["fascia"])

def tb_node(c, r, y, col, col2):
    """길 두 줄이 끝나며 만나는 자리의 둥근 마당. 네모난 길 끝 모서리가 풀밭으로 삐져나오지 않게 덮어요.
    60 cm 바둑판 칸을 원으로 잘라 채워요(가는 부채꼴 삼각형은 그늘 굽기에서 줄무늬가 생겨요)."""
    c = np.array(c, float); ang = np.linspace(0, 2 * np.pi, 41)[:-1]
    ring = [c + r * np.array([np.cos(t), np.sin(t)]) for t in ang]; hs = _halfplanes(np.array(ring))
    g = np.arange(-r, r + 0.6, 0.6)
    for x0 in g:
        for z0 in g:
            cell = [c + (x0, z0), c + (x0 + 0.6, z0), c + (x0 + 0.6, z0 + 0.6), c + (x0, z0 + 0.6)]
            pc = _clip_in(cell, hs)
            if pc: soft_poly(pc, y, col, col2, 1.5)
    for k in range(len(ring)):
        p, q = ring[k], ring[(k + 1) % len(ring)]; m.quad(V3(p, y), V3(q, y), V3(q, -0.3), V3(p, -0.3), TBC["fascia"])

def tb_bridge(pts, w, y=DECK_Y, rail_stop=None):
    """물 위 다리: 얇은 밝은 콘크리트 판(두께 SLAB) + 가는 둥근 쇠 난간 (사진).
    - 판은 갓돌 바깥 끝(TB_ABUT)에서 물가와 나란히 잘라 시작해요(갓돌 위에 얹혀요). 그 앞에 광장 쪽으로 30 cm 동안
      낮아지는 문턱을 달아 광장과 턱 없이 이어요. 땅 위로 길게 나온 판이나 비스듬히 삐져나온 끝이 없어요.
    - 난간은 갓돌 가운데 줄(TB_RAILZ: 남서쪽 물가 난간과 같은 줄)에서 시작하고, rail_stop(q) 가 True 인 곳에서 멈춰요
      (멈춘 자리 기둥은 그쪽 난간이 세워요).
    - 물 위에서 끝나는 쪽은 둥근 데크·그늘 마당 판 밑으로 들어가 가려져요."""
    col, col2 = TBC["deck"], TBC["deck2"]
    S_, Q, N_, P = _route_samples(pts)
    L_, R_ = Q + N_ * (w / 2), Q - N_ * (w / 2)
    for j in range(len(S_) - 1):                                               # 판 윗면 · 밑면
        poly = _clip_in([L_[j], L_[j + 1], R_[j + 1], R_[j]], HP_ABUT)
        if not poly: continue
        soft_poly(poly, y, col, col2, 1.5)
        n0 = len(m.p); m.p += [V3(q, y - SLAB) for q in poly]; m.c += [TBC["under"]] * len(poly)
        for k in range(1, len(poly) - 1): m.i += [n0, n0 + k + 1, n0 + k]
    cuts = {}
    for side, E in (("L", L_), ("R", R_)):                                     # 옆면, 그리고 갓돌 끝에서 잘린 자리
        segs = [(j, _seg_in(E[j], E[j + 1], HP_ABUT)) for j in range(len(S_) - 1)]
        segs = [(j, r) for j, r in segs if r is not None]
        for j, (t0, t1) in segs:
            a, b = E[j] + (E[j + 1] - E[j]) * t0, E[j] + (E[j + 1] - E[j]) * t1
            m.quad(V3(a, y), V3(b, y), V3(b, y - SLAB), V3(a, y - SLAB), TBC["fascia"])
        j0, (t0, _) = segs[0]; j1, (_, t1) = segs[-1]
        cuts[side] = (E[j0] + (E[j0 + 1] - E[j0]) * t0 if (j0 > 0 or t0 > 1e-6) else None,
                      E[j1] + (E[j1 + 1] - E[j1]) * t1 if (j1 < len(S_) - 2 or t1 < 1 - 1e-6) else None)
    for e, (out_dir, qa, qb) in enumerate(((P[0] - P[1], L_[0], R_[0]), (P[-1] - P[-2], L_[-1], R_[-1]))):
        pL, pR = cuts["L"][e], cuts["R"][e]; od = out_dir / np.linalg.norm(out_dir)
        if pL is None or pR is None:                                           # 물 위 끝: 막음판
            m.quad(V3(qa, y), V3(qb, y), V3(qb, y - SLAB), V3(qa, y - SLAB), TBC["fascia"]); continue
        sh = pR - pL; o = np.array([-sh[1], sh[0]]) / np.linalg.norm(sh)       # 물가와 나란한 잘린 끝 → 문턱 (다리 옆선을 따라 30 cm 깊이)
        ln = 0.3 / max(abs(np.dot(od, o)), 0.3); L2, R2 = pL + od * ln, pR + od * ln; yb = TERR_Y + 0.006
        soft_quad(m, V3(pL, y), V3(pR, y), V3(R2, yb), V3(L2, yb), col, col2, 1.5)
        for p, p2 in ((pL, L2), (pR, R2)): m.tri(V3(p, y), V3(p2, yb), V3(p, yb), TBC["fascia"])
    # 가는 둥근 쇠 난간: 기둥 1.5 m 쯤마다, 가로 파이프 두 줄
    hl = w / 2 - 0.1
    for sgn in (1, -1):
        E = Q + N_ * sgn * hl
        at = lambda s: np.array([np.interp(s, S_, E[:, 0]), np.interp(s, S_, E[:, 1])])
        ok = lambda s: _in_hs(at(s), HP_RAILZ) and not (rail_stop is not None and rail_stop(at(s)))
        fs = np.arange(0, S_[-1] + 1e-6, 0.05); oks = [ok(s) for s in fs]
        if not any(oks): continue
        i0 = oks.index(True); i1 = len(oks) - 1 - oks[::-1].index(True)
        def edge(lo_, hi_):                                                    # ok 가 바뀌는 자리 (lo_ 쪽이 ok)
            for _ in range(30):
                mid = (lo_ + hi_) / 2
                if ok(mid): lo_ = mid
                else: hi_ = mid
            return lo_
        s0 = edge(fs[i0], fs[i0 - 1]) if i0 > 0 else 0.0
        stopped = i1 < len(fs) - 1; s1 = edge(fs[i1], fs[i1 + 1]) if stopped else S_[-1]
        ss = [s0] + [s for s in S_ if s0 < s < s1] + [s1]
        for a_s, b_s in zip(ss[:-1], ss[1:]):
            a, b = at(a_s), at(b_s)
            if tb_hit(a[0], a[1], 0.3, 0.0, 1.3) or tb_hit(b[0], b[1], 0.3, 0.0, 1.3): continue
            for yy in (0.5, 1.02): m.beam(V3(a, y + yy), V3(b, y + yy), 0.045, 0.045, TBC["steel"])
        posts = np.linspace(s0, s1, max(1, int(round((s1 - s0) / 1.5))) + 1)
        for s in (posts[:-1] if stopped else posts):
            q = at(s)
            if not tb_hit(q[0], q[1], 0.3, 0.0, 1.3): m.cyl((q[0], q[1]), 0.035, 0.035, y, y + 1.05, TBC["steel"], seg=8)

# 둘레 보행로 — 길끼리 겹치는 곳은 높이를 8 mm 씩 달리해요 (4 mm 로는 낮은 눈높이에서 비스듬히 볼 때 깜빡여요).
# 위아래: 서쪽 물가 길 < 동쪽 보행로·광장 잇는 길 < 길가 인도·남동쪽 광장 < 길 끝 둥근 마당
# 동쪽 물가 넓은 보행로 (공원 남쪽 산책로 → 물마당 동쪽 → 남동쪽 광장)
tb_route([(393.7, -90.8), (406.2, -68.1), (422.2, -39.7), (441.1, -5.2), (455.5, 21.9), (453.5, 24.2)], 4.6, TBC["walk"], TBC["walk2"], LAND_Y)
# 서쪽 물가 길 (공원 → 서쪽 인도)
tb_route([(393.7, -90.8), (384.2, -82.8), (379.6, -78.9), (374.0, -74.1), (364.9, -66.5), (346.9, -50.7)], 3.0, TBC["walk"], TBC["walk2"], LAND_Y - 0.008)
# 길가 인도 (인천타워대로 쪽) 와 남동쪽 광장으로 잇는 길 (광장 안으로 2.5 m 들어가 끝 모서리가 광장 밑에 가려져요)
tb_route([(346.9, -50.7), (362.2, -19.0), (388.4, 31.9), (394.0, 42.9)], 3.6, TBC["pave"], TBC["pave2"], LAND_Y + 0.008)
tb_route([(388.4, 31.9), (402.4, 34.5), (404.85, 34.95)], 4.0, TBC["pave"], TBC["pave2"], LAND_Y)
tb_node((393.7, -90.8), 2.32, LAND_Y + 0.008, TBC["walk"], TBC["walk2"])     # 동쪽 보행로 · 서쪽 물가 길이 만나는 곳
tb_node((346.9, -50.7), 1.82, LAND_Y + 0.016, TBC["pave"], TBC["pave2"])     # 서쪽 물가 길 · 길가 인도가 만나는 곳
TB_PLAZA = [(439.0, -2.9), (453.5, 24.2), (418.2, 63.1), (402.4, 34.5)]
PLAZA_Y = LAND_Y + 0.008                                                       # 동쪽 보행로·잇는 길 끝이 광장 밑으로 들어가 가려지게 (8 mm 위)
soft_quad(m, *[V3(q, PLAZA_Y) for q in TB_PLAZA], TBC["pave"], TBC["pave2"], 2.0)
# 틈 메우기 (2026-12-07, 걸어 보기에서 찾은 풀밭 틈): 길과 판 사이에 남던 가는 풀 띠를 낮은 포장으로 채워요.
# 길·판보다 낮게(TERR_Y) 깔아서, 겹치는 곳은 위의 길·판이 덮고 틈만 포장으로 보여요.
def _pave4(pts, y=TERR_Y - 0.004):
    """포장 네모 한 장 (윗면이 위를 보게 돌림 — 뒷면은 안 그려져요)."""
    Qd = [V3(q, y) for q in pts]
    if np.cross(Qd[1] - Qd[0], Qd[2] - Qd[0])[1] < 0: Qd = Qd[::-1]
    soft_quad(m, *Qd, TBC["pave"], TBC["pave2"], 2.0)
def _fill_between(edge_a, edge_b, route, y=TERR_Y - 0.004):
    """직선 변 edge_a→edge_b 와 꺾은선 route(길 가운데 줄) 사이를 채워요. route 점을 변 위로 내려 사다리꼴을 만들어요."""
    ea, eb = np.array(edge_a, float), np.array(edge_b, float); L_ = np.linalg.norm(eb - ea); te = (eb - ea) / L_
    R_ = [np.array(q, float) for q in route]
    for qa, qb in zip(R_[:-1], R_[1:]):
        ua, ub = np.clip(np.dot(qa - ea, te), 0, L_), np.clip(np.dot(qb - ea, te), 0, L_)
        if ub - ua < 1e-3 and ua - ub < 1e-3: continue
        pa, pb = ea + te * ua, ea + te * ub
        _pave4([pa, pb, qb, qa], y)
# 동쪽: 보행로가 남동쪽 광장으로 꺾이는 곳 (광장 북동 변과 보행로 사이 60 cm 풀 띠)
_fill_between(TB_PLAZA[0], TB_PLAZA[1], [(441.1, -5.2), (455.5, 21.9)])
# 북서쪽: 물가 갓돌 바깥과 서쪽 물가 길 사이 (가는 풀 띠)
_fill_between(TB_ABUT[0], TB_ABUT[3], [(393.7, -90.8), (384.2, -82.8), (379.6, -78.9), (374.0, -74.1), (364.9, -66.5), (346.9, -50.7)])
# 길이 꺾이는 모서리에 남은 풀 틈 (북쪽 물가 쐐기, 그 서쪽 가는 틈, 남쪽 길 끝)
for _q4 in ([(379.0, -89.4), (389.6, -90.2), (384.6, -85.4), (382.4, -82.6)],
            [(368.3, -88.4), (374.4, -88.8), (374.0, -85.6), (369.0, -85.0)],
            [(392.0, 35.0), (396.5, 35.2), (394.6, 39.8), (393.0, 40.0)]):
    _pave4(_q4)
for k in range(4): a, b = TB_PLAZA[k], TB_PLAZA[(k + 1) % 4]; m.quad(V3(a, PLAZA_Y), V3(b, PLAZA_Y), V3(b, -0.3), V3(a, -0.3), TBC["pave2"])
# 남서쪽 물가 산책로 (가는 쇠 난간, 사진처럼 물가를 따라)
_sw_a, _sw_b = TB_WATER[2], TB_WATER[3]; _t = (_sw_b - _sw_a) / np.linalg.norm(_sw_b - _sw_a); _c = TB_WATER.mean(0)
_no = np.array([-_t[1], _t[0]]); _no = _no if np.dot(_sw_a - _c, _no) > 0 else -_no
# 물가에서 길가 인도까지 넓은 포장 마당 (항공 사진처럼 빈 풀밭 없이)
_terr = [TB_ABUT[2], TB_ABUT[3], np.array([346.9, -50.7]), np.array([362.2, -19.0]), np.array([388.4, 31.9])]
_tc = np.mean(_terr, 0)
for k in range(len(_terr)):
    a, b = _terr[k], _terr[(k + 1) % len(_terr)]; n0 = len(m.p)
    m.p += [V3(_tc, TERR_Y), V3(a, TERR_Y), V3(b, TERR_Y)]
    m.c += [mix(TBC["pave"], TBC["pave2"], soft_t(q[0], q[1], 2.0)) for q in (_tc, a, b)]; m.i += [n0, n0 + 1, n0 + 2]
    if k >= 1: m.quad(V3(a, TERR_Y), V3(b, TERR_Y), V3(b, -0.3), V3(a, -0.3), TBC["pave2"])
_L = np.linalg.norm(_sw_b - _sw_a)
# 이 물가를 지나 물 위로 나가는 다리 두 개: 남쪽 긴 다리(그릇 허리 밑 출입구로), 서쪽 다리(그릇 사이 아치 밑 둥근 데크로).
# 물가 난간은 다리가 지나는 자리(다리 난간 두 줄 사이)만 비워요. 끊긴 끝은 다리 난간 첫 기둥에서 만나요.
TB_S_BRIDGE = [(388.4, 31.9), (389.0, 18.1), (389.4, 3.7), (389.66, -1.7)]
TB_IN_BRIDGES = [[(359.0, -30.5), (371.0, -33.0)], [(437.0, -9.5), (415.0, -12.5), (404.0, -18.5), (397.0, -24.5)]]
def _pl_dist(q, pts):
    P = np.array(pts, float); best = 1e9
    for a, b in zip(P[:-1], P[1:]):
        d = b - a; t = np.clip(np.dot(q - a, d) / np.dot(d, d), 0, 1); best = min(best, np.linalg.norm(q - a - d * t))
    return best
_rl0 = _sw_a + _no * (TB_RIM * 0.5)
_on_br = lambda u: any(_pl_dist(_rl0 + _t * u, b) < hw for b, hw in ((TB_S_BRIDGE, 3.6 / 2 - 0.1), (TB_IN_BRIDGES[0], 3.0 / 2 - 0.1)))
_us = np.arange(0, _L, 0.05); _fl = [_on_br(u) for u in _us]; _edges = []
for i in range(1, len(_us)):
    if _fl[i] != _fl[i - 1]:
        lo_, hi_ = _us[i - 1], _us[i]
        for _ in range(30):
            mid = (lo_ + hi_) / 2
            if _on_br(mid) == _fl[i - 1]: lo_ = mid
            else: hi_ = mid
        _edges.append((lo_ + hi_) / 2)
_gapu = list(zip(_edges[0::2], _edges[1::2]))
def _free(u0, u1):
    """[u0, u1] 에서 다리 자리를 뺀 토막들."""
    out = [(u0, u1)]
    for g0, g1 in _gapu:
        out = [p for a, b in out for p in ((a, min(b, g0)), (max(a, g1), b)) if p[1] - p[0] > 1e-6]
    return out
for u in np.arange(1.0, _L - 0.9, 2.0):
    q = _rl0 + _t * u
    if tb_hit(q[0], q[1], 0.5, 0.0, 1.4): continue                          # 그릇이 물가까지 내려온 곳은 난간 없이
    if not _on_br(u): m.box((q[0], RIM_Y, q[1]), (0.05, 0.95, 0.05), TBC["steel"])
    u2 = min(u + 2.0, _L - 1.0); q2 = _rl0 + _t * u2
    if not tb_hit(q2[0], q2[1], 0.5, 0.0, 1.4):
        for a_u, b_u in _free(u, u2):
            for yy in (0.55, 1.03): m.beam(V3(_rl0 + _t * a_u, yy), V3(_rl0 + _t * b_u, yy), 0.04, 0.04, TBC["steel"])
# 동쪽 물가: 갓돌부터 보행로 바깥까지 한 판으로 포장 (풀밭 틈 없이)
_ne_a, _ne_b = TB_POND[0], TB_POND[1]; _nt = (_ne_b - _ne_a) / np.linalg.norm(_ne_b - _ne_a)
_nn = np.array([-_nt[1], _nt[0]]); _nn = _nn if np.dot(TB_POND.mean(0) - _ne_a, _nn) > 0 else -_nn      # 안쪽
_ne = [_ne_a - _nn * 1.2 - _nt * 2.0, _ne_b - _nn * 1.2 + _nt * 1.0, _ne_b + _nn * 5.0 + _nt * 1.0, _ne_a + _nn * 5.0 - _nt * 2.0]
soft_quad(m, *[V3(q, TERR_Y) for q in _ne], TBC["pave"], TBC["pave2"], 2.0)
m.quad(V3(_ne[0], TERR_Y), V3(_ne[1], TERR_Y), V3(_ne[1], -0.3), V3(_ne[0], -0.3), TBC["pave2"])
for u in np.arange(6.0, _L, 16.0):
    q = _sw_a + _t * u + _no * 5.6
    if abs(q[0] - 389.3) > 4.5: lamp(q[0], q[1])
# ── 트라이볼 출입구 (사진 참고) ────────────────────────────────────────────
# 진짜 트라이볼은 그릇(콘크리트) 밑동이 땅·물에 닿고, 그 아래쪽에 어두운 유리 로비 벽이 있어요. 다리는 얇은 밝은 콘크리트 판이
# 물 위로 낮게 그릇 밑까지 들어가고, 난간은 가는 둥근 쇠 파이프예요. 문짝만 따로 세운 상자는 없어요.
# 그래서: 그릇 아랫벽이 '문 높이(바닥 + 2.8 m)'가 되는 둘레선을 걸어 보기의 트라이볼 모형에 쏴서 재고(아래 점들),
# 그 선을 따라 바닥부터 그 높이까지 유리벽을 세워요. 유리 윗선이 콘크리트에 딱 닿아 틈 없이 이어져요.
# 그릇 벽은 위로 갈수록 바깥으로 벌어져서, 유리 위는 처마처럼 덮이고 유리 아래쪽으로 들어간 벽은 유리에 가려져요.
# 유리 앞에는 그릇 밑 그늘 마당(바닥판)을 깔아 다리·보행로와 잇고, 물 위 가장자리에는 가는 쇠 난간을 둘러요.
# 점: 각 그릇 밑동 가운데에서 4° 간격 (트라이볼 모형·자리가 바뀌면 다시 재야 해요)
# prof: 유리벽 양 끝에서 그릇 가운데 쪽으로 잰 벽까지 거리(바닥부터 30 cm 마다). 그릇 벽이 밑으로 갈수록 안쪽으로 들어가
#       유리 끝 뒤가 비어 보이므로, 그 틈을 벽 모양대로 유리 옆판으로 막아요(옆에서 봐도 유리가 떠 보이지 않게).
TB_ENTRIES = [
    dict(name="남쪽 긴 다리", c=(385.6, -11.82), y0=DECK_Y + 0.005, top=3.35,   # 마당 판이 다리 끝을 5 mm 위에서 덮어요   # top: 잰 높이 (그릇 벽이 이 높이일 때의 둘레선)
         water=True, door=(6, 8),
         pts=[(393.08, -5.51), (392.7, -4.93), (392.28, -4.37), (391.8, -3.84), (391.28, -3.36), (390.71, -2.91), (390.12, -2.5),
              (389.49, -2.11), (388.85, -1.75), (388.17, -1.4), (387.47, -1.09), (386.73, -0.81), (385.97, -0.57), (385.17, -0.38), (384.35, -0.23)],
         bridge=TB_S_BRIDGE, bw=3.6,
         prof=([7.6, 7.94, 8.25, 8.53, 8.79, 9.02, 9.23, 9.4, 9.52, 9.62, 9.72], [8.49, 8.94, 9.37, 9.77, 10.11, 10.4, 10.66, 10.88, 11.09, 11.3, 11.51])),
    dict(name="서쪽", c=(373.42, -52.75), y0=LAND_Y + 0.01, top=2.84, water=False, door=(5, 7),
         pts=[(362.76, -60.62), (363.37, -61.31), (363.99, -61.99), (364.63, -62.66), (365.28, -63.33), (365.95, -63.99), (366.67, -64.65),
              (367.41, -65.3), (368.2, -65.94), (369.03, -66.6), (369.92, -67.25), (370.87, -67.89), (371.88, -68.52)],
         prof=([11.52, 11.73, 11.95, 12.14, 12.33, 12.52, 12.69, 12.87, 13.03, 13.21], [12.39, 12.78, 13.18, 13.56, 13.95, 14.32, 14.69, 15.05, 15.41, 15.76])),
    dict(name="동쪽", c=(405.31, -37.26), y0=LAND_Y + 0.01, top=2.84, water=False, door=(6, 8),
         pts=[(412.85, -43.86), (413.3, -43.33), (413.72, -42.76), (414.09, -42.17), (414.43, -41.55), (414.72, -40.91), (414.95, -40.25),
              (415.12, -39.57), (415.25, -38.88), (415.32, -38.18), (415.36, -37.48), (415.32, -36.78), (415.23, -36.08), (415.08, -35.4), (414.89, -34.74)],
         prof=([7.52, 7.91, 8.27, 8.59, 8.89, 9.14, 9.36, 9.57, 9.77, 9.97], [7.77, 8.1, 8.43, 8.75, 9.05, 9.33, 9.55, 9.69, 9.79, 9.88])),
]
TBC.update(glass_lo=hexcol("#2b3d46"), glass_hi=hexcol("#5f7c8a"), frame=hexcol("#4f555c"), handle=hexcol("#c9ccd0"))

def vquad2(a, b, c, d, cols):
    """양면 네모 (유리처럼 안팎에서 다 보이게). cols: 꼭짓점 4개 색."""
    n0 = len(m.p); m.p += [a, b, c, d]; m.c += list(cols); m.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3, n0, n0 + 2, n0 + 1, n0, n0 + 3, n0 + 2]

def tb_entry(E):
    P = np.array(E["pts"], float); C_ = np.array(E["c"], float); y0, top = E["y0"], E["top"]; n = len(P)
    # 바깥쪽(그릇 밖) 법선: 선의 수직 방향 중 가운데에서 먼 쪽
    T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)
    N_ *= np.sign(np.sum((P - C_) * N_, axis=1))[:, None]
    depth = 3.4 if E["water"] else 4.2
    Q = P + N_ * depth
    # 1) 그늘 마당 바닥판 (다리와 같은 밝은 콘크리트) + 바깥 옆면
    for j in range(n - 1):
        c1, c2 = (TBC["deck"], TBC["deck2"]) if E["water"] else (TBC["walk"], TBC["walk2"])     # 땅 위는 둘레 보행로와 같은 빛깔(따로 뜬 판처럼 보이지 않게)
        soft_quad(m, V3(P[j], y0), V3(P[j + 1], y0), V3(Q[j + 1], y0), V3(Q[j], y0), c1, c2, 1.5)
        lo = y0 - SLAB if E["water"] else -0.3
        m.quad(V3(Q[j], y0), V3(Q[j + 1], y0), V3(Q[j + 1], lo), V3(Q[j], lo), TBC["fascia"])
    for j in (0, n - 1):
        lo = y0 - SLAB if E["water"] else -0.3
        m.quad(V3(P[j], y0), V3(Q[j], y0), V3(Q[j], lo), V3(P[j], lo), TBC["fascia"])
    if E["water"]:
        for j in range(n - 1): m.quad(V3(P[j], y0 - SLAB), V3(P[j + 1], y0 - SLAB), V3(Q[j + 1], y0 - SLAB), V3(Q[j], y0 - SLAB), TBC["under"])
    # 2) 유리벽: 바닥부터 콘크리트에 닿는 높이까지, 아래는 짙고 위로 갈수록 하늘빛이 비쳐요
    gl = P + N_ * 0.02
    for j in range(n - 1):
        vquad2(V3(gl[j], y0), V3(gl[j + 1], y0), V3(gl[j + 1], top), V3(gl[j], top),
               [TBC["glass_lo"], TBC["glass_lo"], TBC["glass_hi"], TBC["glass_hi"]])
    # 유리 옆판: 유리 끝(세로선)과 그릇 벽(prof) 사이를 막아요
    for end, prof in ((0, E["prof"][0]), (n - 1, E["prof"][1])):
        u = (P[end] - C_) / np.linalg.norm(P[end] - C_); rE = np.linalg.norm(P[end] - C_)
        ys = [y0 + 0.3 * i for i in range(len(prof))]; ys[-1] = top
        for i in range(len(prof) - 1):
            r0, r1 = min(prof[i], rE) - 0.12, min(prof[i + 1], rE) - 0.12
            A, B = C_ + u * rE, C_ + u * r0; B2, A2 = C_ + u * r1, C_ + u * rE
            col_a, col_b = mix(TBC["glass_lo"], TBC["glass_hi"], (ys[i] - y0) / (top - y0)), mix(TBC["glass_lo"], TBC["glass_hi"], (ys[i + 1] - y0) / (top - y0))
            vquad2(V3(A, ys[i]), V3(B, ys[i]), V3(B2, ys[i + 1]), V3(A2, ys[i + 1]), [col_a, col_a, col_b, col_b])
        m.box(((C_ + u * rE)[0], y0, (C_ + u * rE)[1]), (0.08, top - y0, 0.08), TBC["frame"])                     # 모서리 기둥
    fr = P + N_ * 0.06
    d0, d1 = E["door"]                                                         # 문: d0 ~ d1 점 사이 (양쪽으로 여는 유리문 두 짝)
    for j in range(n):
        if j % 2 == 0 or j in (d0, d1): m.box((fr[j][0], y0, fr[j][1]), (0.07, top - y0, 0.07), TBC["frame"])   # 세로 살
    for j in range(n - 1):
        m.beam(V3(fr[j], y0 + 0.04), V3(fr[j + 1], y0 + 0.04), 0.08, 0.08, TBC["frame"])                       # 밑틀
    for j in range(d0, d1):
        m.beam(V3(fr[j], y0 + 2.25), V3(fr[j + 1], y0 + 2.25), 0.07, 0.07, TBC["frame"])                       # 문 위 가로틀
    mid = d0 + (d1 - d0) // 2
    m.box((fr[mid][0], y0, fr[mid][1]), (0.07, 2.25, 0.07), TBC["frame"])                                       # 두 짝 사이
    for s in (-1, 1):                                                                                           # 손잡이 (긴 세로 막대)
        q = P[mid] + N_[mid] * 0.12 + T_[mid] * s * 0.18; m.box((q[0], y0 + 0.6, q[1]), (0.05, 1.0, 0.05), TBC["handle"])
    # 3) 물 위 가장자리 난간: 가는 둥근 쇠 파이프 (다리가 닿는 곳은 비워요)
    if not E["water"]: return
    br = np.array(E["bridge"], float); ba, bb = br[-2], br[-1]; bt = (bb - ba) / np.linalg.norm(bb - ba)
    lat = E["bw"] / 2 - 0.1                                                    # 다리 난간이 지나는 옆 거리 (tb_bridge 와 같은 자리)
    def inb(q):                                                                # 다리가 테라스에 닿는 띠 안쪽이면 음수
        v = q - bb; along = np.dot(v, bt)
        return abs(v[0] * bt[1] - v[1] * bt[0]) - lat if along < 1.0 else 1.0
    R = Q - N_ * 0.15
    edge = [R[0] + (P[0] - Q[0]) * k / 4 for k in range(4, 0, -1)] + list(R) + [R[-1] + (P[-1] - Q[-1]) * k / 4 for k in range(1, 5)]
    for j in range(len(edge) - 1):
        a_, b_ = edge[j], edge[j + 1]; fa, fb = inb(a_), inb(b_)
        if fa < 0 and fb < 0: continue
        if fa < 0 or fb < 0:                                                   # 다리 난간 선에서 딱 잘라 그 자리에 기둥 (두 난간이 이어져 보이게)
            lo_, hi_ = (0.0, 1.0)
            for _ in range(30):
                t_ = (lo_ + hi_) / 2; q_ = a_ + (b_ - a_) * t_
                if (inb(q_) < 0) == (fa < 0): lo_ = t_
                else: hi_ = t_
            cut = a_ + (b_ - a_) * hi_
            if fa < 0: a_ = cut
            else: b_ = cut
            m.cyl((cut[0], cut[1]), 0.035, 0.035, y0, y0 + 1.05, TBC["steel"], seg=8)
        for yy in (y0 + 0.5, y0 + 1.02): m.beam(V3(a_, yy), V3(b_, yy), 0.045, 0.045, TBC["steel"])
        if j % 2 == 0 and fa >= 0: m.cyl((a_[0], a_[1]), 0.035, 0.035, y0, y0 + 1.05, TBC["steel"], seg=8)

for E in TB_ENTRIES:
    if E["water"]:
        # 다리 끝은 그늘 마당 바깥 가장자리(그릇 가운데에서 잰 거리)에서 15 cm 안쪽까지: 5 mm 위 마당 판 밑으로 들어가 가려져요
        br = [np.array(q, float) for q in E["bridge"]]; C_ = np.array(E["c"]); a_, b_ = br[-2], br[-1]
        P = np.array(E["pts"], float); r_out = np.linalg.norm(P[len(P) // 2] - C_) + 3.4 - 0.15
        tt = np.linspace(0, 1, 400); seg = [a_ + (b_ - a_) * t for t in tt]
        k = next(i for i, q in enumerate(seg) if np.linalg.norm(q - C_) <= r_out)
        tb_bridge([tuple(q) for q in br[:-1]] + [tuple(seg[k])], E["bw"])
    tb_entry(E)
# 세 그릇이 만나는 가운데 밑 (사진: 그릇 사이 아치 밑이 높게 트여 있고, 가운데에 천장에서 물까지 내려오는 콘크리트
# 원뿔 기둥이 서 있어요). AI 트라이볼 모델의 이 천장은 tools/tribowl_vault.py 로 2.1 m → 약 5.8 m 둥근 천장으로 올렸어요.
# 기둥: 아래는 좁고 위로 갈수록 부드럽게 벌어져 천장에 녹아들어요. 천장 위로 0.8 m 더 올려 틈 없이 박아요.
TB_CORE, TB_SOFFIT = (387.5, -35.5), 5.8
_cy = np.linspace(TB_WY - 0.3, TB_SOFFIT + 0.8, 60)
_cr = [1.35 + 4.3 * np.clip((y - (TB_WY - 0.3)) / (TB_SOFFIT - (TB_WY - 0.3)), 0, 1.14) ** 2.6 for y in _cy]
_cc0, _cc1 = hexcol("#c3c1bb"), hexcol("#a7a9ab")                             # 아래는 밝은 노출 콘크리트, 위는 그늘진 빛깔
_ca = np.linspace(0, 2 * np.pi, 57)                                            # 고리마다 꼭짓점 색을 매겨 띠 없이 부드럽게
_ring = lambda k: [np.array([TB_CORE[0] + _cr[k] * np.cos(t), _cy[k], TB_CORE[1] + _cr[k] * np.sin(t)]) for t in _ca]
for k in range(len(_cy) - 1):
    A_, B_ = _ring(k), _ring(k + 1); ca_, cb_ = mix(_cc0, _cc1, k / (len(_cy) - 1)), mix(_cc0, _cc1, (k + 1) / (len(_cy) - 1))
    for j in range(56):
        n0 = len(m.p); m.p += [A_[j], A_[j + 1], B_[j + 1], B_[j]]; m.c += [ca_, ca_, cb_, cb_]
        m.i += [n0, n0 + 2, n0 + 1, n0, n0 + 3, n0 + 2]                         # 바깥을 보는 면
# 기둥 둘레 둥근 데크 (물 위, 다리와 같은 높이·빛깔) + 가는 쇠 난간. 다리 두 개가 아치를 지나 여기로 들어와요:
#   서쪽: 남서 광장 → 서쪽·남쪽 그릇 사이 아치,  남동쪽: 동쪽 물가 길 → 남쪽·동쪽 그릇 사이 아치
TB_RING = 5.5                                                                  # TB_IN_BRIDGES 는 위 남서쪽 물가 난간에서 정해요
RING_Y = DECK_Y + 0.005                                                        # 다리 끝이 데크 밑으로 들어가 가려지게 5 mm 위
_cv = np.array(TB_CORE); _rin = _cr[int(np.searchsorted(_cy, DECK_Y))] - 0.05
_rr = TB_RING - 0.15                                                           # 데크 난간 둘레
_ra = np.linspace(0, 2 * np.pi, 73)
for k in range(72):
    t0, t1 = _ra[k], _ra[k + 1]; u0, u1 = np.array([np.cos(t0), np.sin(t0)]), np.array([np.cos(t1), np.sin(t1)])
    soft_quad(m, V3(_cv + u0 * _rin, RING_Y), V3(_cv + u1 * _rin, RING_Y), V3(_cv + u1 * TB_RING, RING_Y), V3(_cv + u0 * TB_RING, RING_Y),
              TBC["deck"], TBC["deck2"], 1.5)
    m.quad(V3(_cv + u0 * TB_RING, RING_Y), V3(_cv + u1 * TB_RING, RING_Y), V3(_cv + u1 * TB_RING, RING_Y - SLAB), V3(_cv + u0 * TB_RING, RING_Y - SLAB), TBC["fascia"])
    m.quad(V3(_cv + u0 * _rin, RING_Y - SLAB), V3(_cv + u1 * _rin, RING_Y - SLAB), V3(_cv + u1 * TB_RING, RING_Y - SLAB), V3(_cv + u0 * TB_RING, RING_Y - SLAB), TBC["under"])
_gaps = []
for br in TB_IN_BRIDGES:                                                       # 다리 끝은 데크 밑으로 60 cm 들어가요. 난간은 데크 난간 둘레에서 멈춰요
    a_ = np.array(br[-1], float); d_ = (_cv - a_) / np.linalg.norm(_cv - a_); end = _cv - d_ * (TB_RING - 0.6)
    tb_bridge(br + [tuple(end)], 3.0, rail_stop=lambda q: np.linalg.norm(q - _cv) < _rr)
    _gaps.append((np.arctan2(-d_[1], -d_[0]), np.arcsin((1.5 - 0.1) / (TB_RING - 0.15))))
def _in_gap(t):
    return any(abs(np.arctan2(np.sin(t - g), np.cos(t - g))) < w for g, w in _gaps)
_rt = np.linspace(0, 2 * np.pi, 97)
for k in range(96):                                                            # 난간: 다리가 닿는 곳은 비우고, 끝은 다리 난간과 한 기둥에서 만나요
    t0, t1 = _rt[k], _rt[k + 1]
    if _in_gap(t0) and _in_gap(t1): continue
    if _in_gap(t0) or _in_gap(t1):
        lo_, hi_ = (t0, t1) if _in_gap(t0) else (t1, t0)
        for _ in range(30):
            tm = (lo_ + hi_) / 2
            if _in_gap(tm): lo_ = tm
            else: hi_ = tm
        t0, t1 = (hi_, t1) if _in_gap(t0) else (t0, hi_)
        q = _cv + np.array([np.cos(hi_), np.sin(hi_)]) * _rr; m.cyl((q[0], q[1]), 0.035, 0.035, RING_Y, RING_Y + 1.05, TBC["steel"], seg=8)
    a_, b_ = _cv + np.array([np.cos(t0), np.sin(t0)]) * _rr, _cv + np.array([np.cos(t1), np.sin(t1)]) * _rr
    for yy in (0.5, 1.02): m.beam(V3(a_, RING_Y + yy), V3(b_, RING_Y + yy), 0.045, 0.045, TBC["steel"])
    if k % 4 == 0 and not _in_gap(_rt[k]): m.cyl((a_[0], a_[1]), 0.035, 0.035, RING_Y, RING_Y + 1.05, TBC["steel"], seg=8)
# 길가 가로수
_sd = np.array([(346.9, -50.7), (362.2, -19.0), (388.4, 31.9)])
for k in range(len(_sd) - 1):
    a, b = _sd[k], _sd[k + 1]; t = (b - a) / np.linalg.norm(b - a); nrm = np.array([-t[1], t[0]])
    for u in np.arange(4.0, np.linalg.norm(b - a), 9.0):
        q = a + t * u - nrm * 3.4
        if lamp_gap(q) < 4.3:                                       # 잎이 가로등 갓을 덮지 않게 줄을 따라 조금 비켜 심어요
            for du in (1.5, -1.5, 3.0, -3.0, 4.5, -4.5):
                if lamp_gap(q + t * du) >= 4.3: q = q + t * du; break
        if not _inside(TB_CLIP, q[0], q[1], 3.0) and abs(q[0] - 389.0) > 5.0: tree(q[0], q[1], "round", simple=True)

# ── 꽃밭과 사슴 우리 (북쪽 잔디밭) ──────────────────────────────
for x, f, col in [(-60, -22, "flowerR"), (-40, -24, "flowerY"), (40, 20, "flowerV"), (110, 22, "flowerY"), (230, -22, "flowerR"), (300, 20, "flowerV")]:
    i = near(x); q = at(i, np.sign(f) * (HWs[i] + abs(f)))
    if on_road(q, 3.0): continue
    flower_bed(q, C[col])
ifp = near(250); fc = at(ifp, -(HWs[ifp] + 19)); yf = yaw_at(ifp); tf = np.array([TX[ifp], TZ[ifp]]); nf = np.array([NX[ifp], NZ[ifp]])
FW, FD = 12, 7
corners = [fc + tf * u + nf * v for u, v in [(-FW / 2, -FD / 2), (FW / 2, -FD / 2), (FW / 2, FD / 2), (-FW / 2, FD / 2)]]
# (사슴 정원은 진짜 자리인 동쪽 호숫가 꽃사슴정원으로 옮겼어요 — central_park_east.py. 여기 자리 값은 나무·풀 배치에만 써요)

# ── 나무: 남쪽 산책로의 벚나무 줄, 북쪽 둥근 나무 줄, 잔디밭 숲 ─────────
for i in range(1, NS, 3):
    q = at(i, HWs[i] + 8.0)
    if np.linalg.norm(q - bc) < 12 or _inside(TB_CLIP, q[0], q[1], 7.0): continue
    tree(q[0], q[1], "cherry", simple=(i % 2 == 0))
    q = at(i, -(HWs[i] + 8.0)); tree(q[0], q[1], "round", simple=True)
spots = []
while len(spots) < 70:
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(12, 25)))
    if np.linalg.norm(q - bc) < 12 or np.linalg.norm(q - fc) < 9 or _inside(TB_CLIP, q[0], q[1], 7.0): continue
    if any(np.hypot(q[0] - a, q[1] - b) < 5 for a, b in spots): continue
    spots.append((q[0], q[1])); tree(q[0], q[1], rng.choice(["round", "round", "pine", "cherry"]), simple=len(spots) % 3 != 0)
# 잔디밭 풀 포기·들꽃 (걸음은 막지 않게 낮게)
GT = [hexcol(c) for c in ("#7bb158", "#93c46a", "#6aa24c", "#a3cf78")]
FLW = [hexcol(c) for c in ("#f7f3e8", "#f3d24a", "#e8a1c0", "#f7f3e8")]
for _ in range(1600):
    i = int(rng.integers(0, NS)); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(6.6, 25.5)))
    if np.linalg.norm(q - bc) < 12 or np.linalg.norm(q - fc) < 9 or _inside(TB_CLIP, q[0], q[1], 5.0): continue
    if rng.random() < 0.13: wildflower(m, q[0], 0.0, q[1], WR, FLW[int(rng.integers(0, 4))], n=2 + int(rng.integers(0, 3)))
    else:
        for _ in range(1 + int(rng.integers(0, 3))): tuft(m, q[0] + rng.uniform(-0.3, 0.3), 0.0, q[1] + rng.uniform(-0.3, 0.3), WR, GT[int(rng.integers(0, 4))])
# 잔디밭 돗자리 소풍
for x, f, col in [(-90, 20, "#e76f51"), (-20, 26, "#2a9d8f"), (70, -20, "#f4a261"), (180, 20, "#e9c46a"), (280, 24, "#e76f51")]:
    i = near(x); q = at(i, np.sign(f) * (HWs[i] + abs(f)))
    if not on_road(q, 2.5): picnic_mat(q, yaw_at(i), hexcol(col), [(q[0] - 0.6, q[1]), (q[0] + 0.7, q[1] + 0.3)])
    person(q[0] - 0.6, q[1], "#457b9d", y=0.04, sit=True); person(q[0] + 0.7, q[1] + 0.3, "#ffb4a2", y=0.04, sit=True)
# ── 동쪽: 진짜 공원의 넓은 호수·섬·정원 (OpenStreetMap 모양, tools/central_park_east.py) ──────────
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "central_park_east.py"), encoding="utf-8").read())
out = sys.argv[1] if len(sys.argv) > 1 else "central-park.glb"
from glbkit import save_tiles
_pm = np.zeros(len(m.i) // 3, bool)
for a_, b_ in PROP_RANGES: _pm[a_ // 3: b_ // 3] = True
_I = np.asarray(m.i, np.int64).reshape(-1, 3)
MG, MPR = Mesh(), Mesh(); MG.p = MPR.p = m.p; MG.c = MPR.c = m.c; MG.i = _I[~_pm].ravel().tolist(); MPR.i = _I[_pm].ravel().tolist()
MG.people = MPR.people = m.people                                                      # 사람 기록은 같은 점 목록을 쓰니 그대로 (glbkit.split_people)
print("park split: ground tris", len(MG.i) // 3, "props tris", len(MPR.i) // 3)
from glbkit import save_tile_groups
save_tile_groups([(MG, "central-park", 160.0), (MPR, "central-park-props", 120.0)], out, "central-park")
_bk = os.environ.get("GLB_BAKE"); os.environ["GLB_BAKE"] = "0"                        # 도시 배경·잔손질은 그늘 굽기 없이 (작은 것·먼 것이라 빠르게)
save_tiles(MD, os.path.join(os.path.dirname(out) or ".", "central-park-detail.glb"), "central-park-detail", tile=200.0)
def cut_city():
    """둘레 도시의 땅판을 새 동네(make_town.py songdo)의 경계 선을 따라 반듯하게 잘라요: 경계에 걸친 큰 삼각형이 새 동네 잔디 위로 검은 띠처럼 비어져 나오던 것(2026-12-24)"""
    import json, shapely; from shapely.geometry import Polygon, box; from shapely.ops import unary_union; import chinatown_cut as CUT_
    fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "town_edge_songdo.json"); E = json.load(open(fn)); kp = unary_union([Polygon(k[0], k[1:]).buffer(0) for k in E["keep"]])
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_town.py"), encoding="utf-8").read(); i = src.index("def cfg_songdo"); j = src.index("out=[", i); ring = eval(src[j + 4:src.index("]", j) + 1])
    Pm, Im = np.asarray(m.p, float), np.asarray(m.i, np.int64).reshape(-1, 3); a_, b_, c_ = Pm[Im[:, 0]], Pm[Im[:, 1]], Pm[Im[:, 2]]; n_ = np.cross(b_ - a_, c_ - a_); cen = (a_ + b_ + c_) / 3      # 공원 모형이 제 바닥을 깐 곳에서는 도시 땅판을 겹쳐 두지 않아요
    near = (np.abs(n_[:, 1]) / (np.linalg.norm(n_, axis=1) + 1e-12) > .8) & (np.abs(cen[:, 1]) < 1.2) & shapely.dwithin(shapely.points(cen[:, 0], cen[:, 2]), kp.boundary, 16.); g_ = shapely.polygons(np.stack([a_[near][:, [0, 2]], b_[near][:, [0, 2]], c_[near][:, [0, 2]]], 1)); own = unary_union(g_[shapely.area(g_) > 1e-4]).buffer(.05).buffer(-.03)
    K_ = box(-9000, -9000, 9000, 9000).difference(unary_union([Polygon(ring).buffer(0).difference(kp).buffer(.02, join_style=2), own])); shapely.prepare(K_)
    P, C, I = np.asarray(MC.p, float), np.asarray([v[:3] for v in MC.c], float), np.asarray(MC.i, np.int64).reshape(-1, 3); A, B, D = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(B - A, D - A); flat = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12) > .8
    low = np.maximum.reduce([A[:, 1], B[:, 1], D[:, 1]]) < 1.2; inv = shapely.contains_xy(K_, P[:, 0], P[:, 2])[I]; g = shapely.polygons(np.stack([A[:, [0, 2]], B[:, [0, 2]], D[:, [0, 2]]], 1)); ok = shapely.area(g) > 1e-6
    st = flat & low & ok & shapely.intersects(g, K_.boundary); gone = flat & low & ~inv.any(1) & ~st
    q, c, t = CUT_._clip(P, C, I[st], K_); T_ = I[~st & ~gone]; MC.p = np.concatenate([P, q]); MC.c = np.concatenate([C, c]); MC.i = np.concatenate([T_, t + len(P)]).ravel(); print("city ground cut", int(st.sum()), "gone", int(gone.sum()), "->", len(t))
cut_city()
save_tiles(MC, os.path.join(os.path.dirname(out) or ".", "central-park-city.glb"), "central-park-city", tile=400.0)
if _bk is None: os.environ.pop("GLB_BAKE")
else: os.environ["GLB_BAKE"] = _bk

# ── 걸어 보기 장소 (x, y, z): 출발점과 기억 조각 자리 ─────────────────────
def spot(q, y=0.1): return [round(float(q[0]), 2), y, round(float(q[1]), 2)]
ibr = near(77)
SPOTS = {
    "start": spot(at(near(-120), HWs[near(-120)] + 4)),
    "intake": spot(np.array([PX[0], PZ[0]]) - np.array([TX[0], TZ[0]]) * 6),
    "boathouse": spot(at(ib, HWs[ib] + 4.5)),
    "rabbit": spot(at(ii, -(HWs[ii] + 4))),
    "bridge": spot(at(ibr, 0), 3.3),
    "deer": spot(fc + nf * (FD / 2 + 2.5)),
    "fountain": spot(at(near(190), HWs[near(190)] + 4)),
    "fish": spot(at(near(45), HWs[near(45)] + 4)),
    "canoe": spot(at(near(145), -(HWs[near(145)] + 4))),
    "lawn": spot(at(near(74), -(HWs[near(74)] + 15))),
    "landfill": spot(at(near(342), HWs[near(342)] + 4)),
}
# 동쪽 호수의 진짜 자리로 옮긴 곳 (토끼섬·사슴 정원·이스트보트하우스·잔디광장) + 새 자리 (한옥·정자·게일브릿지)
for _k, _q in EAST_SPOTS.items(): SPOTS[_k] = spot(_q, 2.7 if _k == "gale" else 0.1)
# 산책로를 걷는 사람들 (팔다리를 흔들며 오가요)
WALK = []
for k in range(12):
    i = int(rng.integers(4, NS - 8)); s = 1 if k % 2 else -1; q = at(i, s * (HWs[i] + min(rng.uniform(3.4, 5.2), 4.5)))   # 가로등(5.4 m) 줄에 닿지 않게
    WALK.append((float(q[0]), float(q[1]), float(yaw_at(i)), 20.0))
# 더 북적이게: 출발점 둘레·다리 둘레·트라이볼 앞 길 (위 12명 자리는 그대로, 뒤에 덧붙여요)
LR = np.random.default_rng(23)
for x in (-150, -136, -118, -102, -84, -62, -30, 12, 108, 132, 228, 318):
    i = near(x); s_ = 1 if LR.random() < 0.5 else -1; q = at(i, s_ * (HWs[i] + LR.uniform(3.5, 4.5)))
    back = x > 300 or (x > -100 and LR.random() < 0.5)                    # 끝자락에선 공원 안쪽으로 걸어 들어와요
    WALK.append((float(q[0]), float(q[1]), float(yaw_at(i) + (np.pi if back else 0.0)), 22.0))
def seg_walk(a, b, off=0.0, frac=(0.08, 0.92), back=False):
    a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); t_ = (b - a) / L_; n_ = np.array([-t_[1], t_[0]])
    p0 = a + t_ * L_ * frac[0] + n_ * off; Lw = L_ * (frac[1] - frac[0])
    if back: p0, t_ = p0 + t_ * Lw, -t_
    return (float(p0[0]), float(p0[1]), float(-np.arctan2(t_[1], t_[0])), float(Lw))
WALK += [seg_walk((406.2, -68.1), (422.2, -39.7), 0.9), seg_walk((422.2, -39.7), (441.1, -5.2), -0.9, back=True),
         seg_walk((393.7, -90.8), (406.2, -68.1), 0.6, back=True), seg_walk((384.2, -82.8), (346.9, -50.7), 0.0, (0.1, 0.85)),
         seg_walk((362.2, -19.0), (388.4, 31.9), 0.7), seg_walk((362.2, -19.0), (388.4, 31.9), -0.7, (0.3, 0.95), back=True)]
WALK += EAST_WALK                                                             # 동쪽 호수 둘레 길 (central_park_east.py)
add_walkers(PARTS, WALK, WR, y=0.04)
# 잔디밭 위를 낮게 나는 까치 — 날개를 퍼덕이며 빙빙 돌아요
def magpie_body(mm):
    K, W, B = hexcol("#1d1f24"), hexcol("#f2f2ee"), hexcol("#2a3c5c")
    ellipsoid(mm, (0, 0, 0), (0.22, 0.09, 0.08), 0.0, K, n=8, k=6)
    ellipsoid(mm, (-0.02, -0.03, 0), (0.12, 0.06, 0.075), 0.0, W, n=8, k=5)
    sphere(mm, 0.2, 0.05, 0, 0.065, K, seg=8, rings=4)
    mm.beam((0.25, 0.04, 0), (0.33, 0.035, 0), 0.025, 0.02, hexcol("#222222"))
    flat(mm, [(-0.18, 0.02, -0.035), (-0.5, 0.05, 0.0), (-0.18, 0.02, 0.035)], B)
def magpie_wing(mm, side):
    s = side; K, W = hexcol("#1d1f24"), hexcol("#f2f2ee")
    flat(mm, [(0.06, 0, 0), (0.08, 0, s * 0.18), (0.0, 0, s * 0.4), (-0.1, 0, s * 0.34), (-0.08, 0, 0)], K)
    flat(mm, [(0.02, 0.003, s * 0.12), (0.04, 0.003, s * 0.24), (-0.04, 0.003, s * 0.26), (-0.05, 0.003, s * 0.13)], W)
MB = scaled(build(lambda: magpie_body(m)), 1.3); MW = {v: scaled(build(lambda v=v: magpie_wing(m, v)), 1.3) for v in (-1, 1)}
for k, (x, f, r, h) in enumerate([(-110, -18, 9, 5.5), (40, 20, 11, 6.5), (200, -20, 10, 6.0), (300, 22, 12, 7.0)]):
    i = near(x); q = at(i, np.sign(f) * (HWs[i] + abs(f)))
    PARTS.append((f"mag{k}", "magpie", MB, (q[0], 0.0, q[1]), 0.0, {"kind": "fly", "r": r, "h": h, "speed": 0.42 + 0.06 * (k % 2), "phase": k * 0.8}))
    for v in (-1, 1):
        PARTS.append((f"mag{k}w{v}", f"mwing{v}", MW[v], (q[0], 0.0, q[1]), 0.0, {"kind": "flap", "boat": f"mag{k}", "pivot": [0.03, 0.05, 0.08 * v], "phase": k + (np.pi if v < 0 else 0)}))
# ── 땅의 새와 물고기 ─────────────────────────────────────────────
# 비둘기·참새: 길과 잔디에서 모이를 쪼다가, 미추가 가까이 오면 무리째 날아올라 한 바퀴 돌고 내려앉아요(peck, 날개 wings).
# 숭어: 수로에서 가끔 물 위로 뛰어올라요(leap) — 진짜 센트럴파크 수로에 숭어·우럭·망둑어가 살아요.
BR = np.random.default_rng(31)
def pigeon_body(mm):
    G, G2, D = hexcol("#8f949e"), hexcol("#aeb2ba"), hexcol("#5d626b")
    ellipsoid(mm, (0, 0.16, 0), (0.16, 0.085, 0.085), 0.0, G, n=9, k=6, under=G2)
    ellipsoid(mm, (0.1, 0.215, 0), (0.06, 0.06, 0.065), 0.0, hexcol("#6c8a78"), n=8, k=5)     # 목: 초록·보랏빛 깃
    sphere(mm, 0.15, 0.265, 0, 0.052, hexcol("#737985"), seg=8, rings=5)
    for v in (-1, 1):
        sphere(mm, 0.18, 0.275, v * 0.035, 0.012, hexcol("#e07b2a"), seg=5, rings=3)            # 주황 눈
        ellipsoid(mm, (-0.02, 0.19, v * 0.06), (0.11, 0.04, 0.03), 0.0, hexcol("#a3a8b1"), n=7, k=4)   # 접은 날개
        mm.beam((-0.04, 0.2, v * 0.085), (0.04, 0.2, v * 0.085), 0.012, 0.03, D)                       # 날개 줄무늬
        mm.beam((0.01, 0.085, v * 0.03), (0.02, 0.0, v * 0.03), 0.016, 0.016, hexcol("#c4554c"))       # 빨간 다리
    mm.beam((0.195, 0.265, 0), (0.235, 0.255, 0), 0.018, 0.016, hexcol("#3b3b3b"))
    flat(mm, [(-0.13, 0.18, -0.045), (-0.3, 0.15, -0.06), (-0.3, 0.15, 0.06), (-0.13, 0.18, 0.045)], D)
def pigeon_wings(mm):
    for v in (-1, 1):
        flat(mm, [(0.07, 0, 0), (0.06, 0.03, v * 0.2), (-0.03, 0.08, v * 0.4), (-0.12, 0.05, v * 0.28), (-0.1, 0, 0)], hexcol("#9ba0aa"))
        flat(mm, [(-0.03, 0.081, v * 0.4), (-0.1, 0.08, v * 0.47), (-0.15, 0.06, v * 0.36), (-0.12, 0.051, v * 0.28)], hexcol("#4d525a"))
def sparrow_body(mm):
    B, L = hexcol("#8a6a4a"), hexcol("#d8c9ac")
    ellipsoid(mm, (0, 0.075, 0), (0.075, 0.045, 0.042), 0.0, B, n=8, k=5, under=L)
    sphere(mm, 0.065, 0.118, 0, 0.032, hexcol("#7b4a2c"), seg=8, rings=5)
    for v in (-1, 1):
        sphere(mm, 0.072, 0.11, v * 0.024, 0.016, hexcol("#f2eee4"), seg=6, rings=3)             # 하얀 뺨
        sphere(mm, 0.084, 0.122, v * 0.022, 0.006, hexcol("#111111"), seg=4, rings=2)
        mm.beam((0.0, 0.045, v * 0.018), (0.008, 0.0, v * 0.018), 0.008, 0.008, hexcol("#9a7a62"))
        ellipsoid(mm, (-0.012, 0.09, v * 0.03), (0.05, 0.022, 0.018), 0.0, hexcol("#6e4e33"), n=6, k=4)   # 접은 날개(줄무늬)
    sphere(mm, 0.08, 0.095, 0, 0.018, hexcol("#2a2522"), seg=6, rings=3)                          # 검은 턱
    mm.beam((0.092, 0.12, 0), (0.112, 0.116, 0), 0.012, 0.012, hexcol("#3a3530"))
    flat(mm, [(-0.06, 0.085, -0.02), (-0.13, 0.1, -0.025), (-0.13, 0.1, 0.025), (-0.06, 0.085, 0.02)], hexcol("#5b4430"))
def sparrow_wings(mm):
    for v in (-1, 1):
        flat(mm, [(0.035, 0, 0), (0.03, 0.015, v * 0.09), (-0.02, 0.035, v * 0.17), (-0.06, 0.02, v * 0.11), (-0.05, 0, 0)], hexcol("#7a5a3c"))
def mullet(mm):
    ellipsoid(mm, (0, 0, 0), (0.26, 0.062, 0.052), 0.0, hexcol("#6c7c88"), n=10, k=7, under=hexcol("#dfe6ea"))
    flat(mm, [(-0.23, 0, 0), (-0.37, 0.075, 0), (-0.32, 0, 0), (-0.37, -0.075, 0)], hexcol("#7d8b95"))        # 갈라진 꼬리
    flat(mm, [(-0.02, 0.055, 0), (-0.09, 0.1, 0), (-0.11, 0.05, 0)], hexcol("#6c7c88"))                      # 등지느러미
    for v in (-1, 1): sphere(mm, 0.19, 0.012, v * 0.032, 0.012, hexcol("#202428"), seg=5, rings=3)
PB, PW = scaled(build(lambda: pigeon_body(m)), 1.25), scaled(build(lambda: pigeon_wings(m)), 1.25)
SB, SW = scaled(build(lambda: sparrow_body(m)), 1.6), scaled(build(lambda: sparrow_wings(m)), 1.6)
FISH = scaled(build(lambda: mullet(m)), 1.5)
def flock(name, sp, c, n, rad, y):
    body, wings, piv = (PB, PW, [0.0, 0.27, 0.0]) if sp == "pigeon" else (SB, SW, [0.0, 0.15, 0.0])
    for k in range(n):
        a, r = BR.uniform(0, 2 * np.pi), rad * np.sqrt(BR.uniform(0.05, 1)); x, z = c[0] + np.cos(a) * r, c[1] + np.sin(a) * r
        nm = f"{name}-{k}"; ph = float(BR.uniform(0, 6))
        PARTS.append((nm, f"{sp}-body", body, (x, y, z), float(BR.uniform(-np.pi, np.pi)), {"kind": "peck", "sp": sp, "flock": name, "phase": ph}))
        PARTS.append((nm + "w", f"{sp}-wings", wings, (x, y + piv[1], z), 0.0, {"kind": "wings", "boat": nm, "pivot": piv, "freq": 13 if sp == "pigeon" else 20, "phase": ph}))
for k, (x, f, n) in enumerate([(-108, 4.0, 6), (128, 4.2, 5), (196, -4.2, 5), (-30, 4.3, 4)]):
    i = near(x); flock(f"pigeon{k}", "pigeon", at(i, np.sign(f) * (HWs[i] + abs(f))), n, 1.4, 0.04)
flock("pigeon4", "pigeon", np.array([426.0, 26.0]), 6, 2.2, 0.04)                                  # 트라이볼 앞 물마당 광장
for k, (sp, c, n, rad) in enumerate(EAST_FLOCKS): flock(f"e{sp}{k}", sp, np.asarray(c, float), n, rad, 0.04 if sp == "pigeon" else 0.03)
for k, (x, f) in enumerate([(-96, 10.5), (-58, -10.5), (62, -10.5), (238, 10.5), (300, -10.5)]):
    i = near(x); flock(f"sparrow{k}", "sparrow", at(i, np.sign(f) * (HWs[i] + abs(f))), 4, 1.0, 0.03)
for k, x in enumerate([-132, -74, 2, 38, 52, 112, 186, 262, 330]):
    i = near(x); q = at(i, BR.uniform(-0.5, 0.5) * (HWs[i] - 1.5))
    PARTS.append((f"mullet{k}", "mullet", FISH, (q[0], WY, q[1]), float(yaw_at(i) + (np.pi if BR.random() < 0.5 else 0.0)), {"kind": "leap", "r": 6.0, "phase": float(k * 1.37 + BR.uniform(0, 1))}))
for k, (x, z, yw) in enumerate(EAST_FISH):
    PARTS.append((f"emullet{k}", "mullet", FISH, (x, WY, z), yw, {"kind": "leap", "r": 7.0, "phase": float(k * 1.91 + 0.3)}))
# 체험: 수상택시 타는 곳(웨스트보트하우스 데크·이스트보트하우스 데크), 카약 빌리는 곳, 밤 불빛, 불꽃놀이 자리 (central_park_east.py)
FUN = {"water": WATER_BITS, "taxiStops": [[round(float(dc[0]), 1), round(float(dc[1]), 1)], [round(float(_dk[0]), 1), round(float(_dk[1]), 1)]],
       "kayak": {"dock": [round(float(_dk[0]), 1), round(float(_dk[1]), 1)], "start": [round(float((_dk + _dir * 9)[0]), 1), round(float((_dk + _dir * 9)[1]), 1)]},
       "lights": {"shore": _shore_lights + [[[round(float(q[0]), 1), round(float(q[1]), 1)] for q in (at(i, sd * (HWs[i] + 1.7)) for i in range(0, near(430), 1))] for sd in (-1, 1)],
                  "trees": _tree_lights}, "fireworks": _fw}
extras = {"water": WY, "water2": TB_WY, "spots": SPOTS, "taxi": TAXI_ROUTE, "sound": SOUND_MAP, "fun": FUN,
          "cityBox": [-560, -1200, 1890, 660],                                 # 둘레 도시 모형이 있는 곳: 먼 빌딩 숲은 이 밖에만
          "sway": 1.5,                                                         # 잎·풀이 바람에 살랑여요(걸어 보기 셰이더)
          "cell": 0.7,                                                         # 걸을 곳 칸 크기(공원 전체가 넓어서 0.7 m)
          "ground": {"y": -0.3, "color": "#78a453", "mottle": 1, "holes": FIELD_HOLES, "noCanal": 1},   # 둘레 들판 = 공원 잔디와 같은 색·얼룩, 물 자리는 구멍
          "canal": {"x": PX.round(2).tolist(), "z": PZ.round(2).tolist(), "hw": HWs.round(2).tolist()}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "central-park-movers.glb"), "central-park movers", extras)
# 지도에서 멀리 볼 때 쓰는 가벼운 모형 central-park-map.glb (움직이는 조각까지 합쳐 줄임, tools/map_lod.py) — world.js model.map 의 ?v= 도 올려 주세요
from map_lod import write_map_lod
write_map_lod(out, [os.path.join(os.path.dirname(out) or ".", "central-park-movers.glb")])
