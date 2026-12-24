# ═══════════════════════════════════════════════════════════════════════════════
# 송도 센트럴파크 동쪽: 진짜 공원의 넓은 호수와 둘레 (make_central_park.py 가 exec 로 불러요 — 같은 이름들을 함께 씀)
#
# 원래 모형은 아트센터인천 ~ 트라이볼 사이 서쪽 수로(약 600 m)만 있었어요. 이 파일은 OpenStreetMap 자료
# (tools/ref/central-park-osm.json, © OpenStreetMap contributors, ODbL)로 그 동쪽의 넓은 호수·섬·산책로·정원을
# 실제 모양대로 붙여요. 땅·물·물가·길은 '들로네 삼각형 한 판'으로 만들어 서로 겹치지 않아요(깜빡임 없음).
# 서쪽(원래 모형)이 이미 덮은 땅은 비우고, 그 밑으로 60 cm 쯤 파고들어 틈이 생기지 않게 해요.
# ═══════════════════════════════════════════════════════════════════════════════
import cv2
import cp_osm
from cp_osm import Raster, contours, triangulate, grid_points, signed_dist, dist_out, poisson, resample, chaikin, earclip
from walkkit import Rand as _Rand
from glbkit import tagged as _tagged
OSMD = cp_osm.OSM(); HERE_ = os.path.dirname(os.path.abspath(cp_osm.__file__))
ER = np.random.default_rng(2026)                     # 동쪽 전용 난수 (서쪽 배치는 그대로)
EW = _Rand(515)
RX0, RZ0, RX1, RZ1 = 300.0, -240.0, 1262.0, 470.0
GR = Raster(RX0, RZ0, RX1, RZ1, 4.0)
RES = GR.res
def _ell(r_m): k = max(1, int(round(r_m * RES))); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))

# ── 1) 원래 모형이 덮은 바닥 (위를 보는 낮은 면) ───────────────────────────
_P = np.array(m.p, float); _I = np.array(m.i, int).reshape(-1, 3); _T = _P[_I]
_n = np.cross(_T[:, 1] - _T[:, 0], _T[:, 2] - _T[:, 0]); _L = np.linalg.norm(_n, axis=1)
_yc = _T[:, :, 1].mean(1)
_sel = (_L > 1e-9) & (np.abs(_n[:, 1]) > 0.85 * np.maximum(_L, 1e-9)) & (_yc > -1.3) & (_yc < 0.35) & (_T[:, :, 0].max(1) > RX0)
OLD = GR.blank()
for t in _T[_sel]: GR.fill(OLD, t[:, [0, 2]])
OLD = cv2.morphologyEx(OLD, cv2.MORPH_CLOSE, _ell(1.5))
OLD_IN = cv2.erode(OLD, _ell(0.6))                    # 새 땅은 원래 땅 밑으로 60 cm 파고들어요
del _P, _I, _T, _n, _L, _yc, _sel

# ── 2) 지도 자료 칠하기: 물, 공원, 정원, 길, 건물 ───────────────────────────
WATER_M = GR.blank()
_rel = OSMD.by_id[("relation", 18142289)]
for r in OSMD.rings(_rel, "outer"): GR.fill(WATER_M, r)
for r in OSMD.rings(_rel, "inner"): GR.fill(WATER_M, r, 0)
ISLETS = [r for r in OSMD.rings(_rel, "inner")]
PARK_M = GR.blank()
for r in OSMD.rings(OSMD.by_id[("relation", 8520267)], "outer"): GR.fill(PARK_M, r)
def _cen(e):
    c = OSMD.center(e); return c if c is not None else np.array([-1e9, -1e9])
for e in OSMD.E:
    t = e.get("tags", {})
    if e["type"] == "way" and t.get("leisure") in ("park", "garden", "playground") or t.get("tourism") == "zoo":
        c = _cen(e)
        if RX0 + 20 < c[0] < RX1 and RZ0 < c[1] < RZ1:
            for r in OSMD.rings(e): GR.fill(PARK_M, r)
REGION = ((PARK_M > 0) | (cv2.dilate(WATER_M, _ell(4.0)) > 0)) & (OLD_IN == 0)
REGION[:, : int((360 - RX0) * RES)] = False                                         # 서쪽 끝(철길 너머)은 원래 모형 몫
REGION = cv2.morphologyEx(REGION.astype(np.uint8) * 255, cv2.MORPH_OPEN, _ell(1.0)) > 0  # 원래 땅과의 틈새 부스러기는 버려요

NPOND = []; _npond, _npond_nb = 0, None                                                  # 공원 안 작은 연못들 (지도: natural=water) — 트라이볼 물마당은 서쪽 모형 몫
for e in OSMD.E:
    t = e.get("tags", {})
    if e["type"] != "way" or t.get("natural") != "water" or e["id"] == 448332288: continue
    r = OSMD.rings(e)[0]; c = np.mean(np.array(r), 0)
    if not (RX0 + 60 < c[0] < RX1 and RZ0 < c[1] < RZ1) or not GR.sample(PARK_M, [c[0]], [c[1]])[0]: continue
    _pm = GR.blank(); GR.fill(_pm, r)
    if _npond_nb is None:
        _npond_nb = GR.blank()
        for e2 in OSMD.E:
            if e2.get("tags", {}).get("name") in ("트라이볼", "G타워", "국립세계문자박물관", "인천도시역사관", "포스코타워-송도", "아트센터 인천", "송도컨벤시아"):
                for r2 in OSMD.rings(e2): GR.fill(_npond_nb, r2)
        _npond_nb = cv2.dilate(_npond_nb, _ell(3.0))
    if ((_pm > 0) & (_npond_nb > 0)).sum() > 0.15 * max(1, (_pm > 0).sum()): continue                 # 둘레 랜드마크 자리와 겹치면 빼요
    WATER_M[_pm > 0] = 255; _npond += 1; NPOND.append(r)
    REGION |= (cv2.dilate(_pm, _ell(4.0)) > 0) & (OLD_IN == 0)                                       # 공원 울타리 밖으로 걸친 연못도 통째로: 물이 공원 선에서 잘려 풀밭이 되던 것
print("east ponds", _npond); import json as _js; _js.dump([[[round(float(a), 1), round(float(b), 1)] for a, b in r] for r in NPOND + [list(q) for q in OSMD.rings(_rel, "outer")]], open(os.path.join(HERE_, "data", "songdo_wet.json"), "w"), separators=(",", ":"))   # 새 동네의 이음매 밑깔개가 물을 덮지 않게
SD = signed_dist(WATER_M, RES) - 1.0          # 물가선(얕은 물 끝)에서 잰 거리: 물 안 < 0 < 땅. 서쪽 수로와 같은 기준(지도 물선 +1 m)

# 정원·특별한 곳
NEIGHBOR_NAMES = ("트라이볼", "G타워", "국립세계문자박물관", "인천도시역사관", "포스코타워-송도", "아트센터 인천", "송도컨벤시아")
def _named(name):
    for e in OSMD.E:
        if e.get("tags", {}).get("name") == name: yield e
WOOD_M, GARDEN_M, DIRT_M, OPEN_M = GR.blank(), GR.blank(), GR.blank(), GR.blank()
for e in _named("산책정원"):
    for r in OSMD.rings(e): GR.fill(WOOD_M, r)
for e in _named("테라스정원"):
    for r in OSMD.rings(e): GR.fill(GARDEN_M, r)
for e in _named("꽃사슴정원"):
    for r in OSMD.rings(e): GR.fill(DIRT_M, r)
for e in _named("잔디광장"):
    for r in OSMD.rings(e): GR.fill(OPEN_M, r)
# 동북쪽 큰길을 따라 이어지는 숲 띠 (메타세쿼이아 길): 공원 바깥선에서 22 m 안쪽까지
_park_edge = dist_out((PARK_M == 0).astype(np.uint8) * 255, RES)
_X, _Z = np.meshgrid(RX0 + (np.arange(GR.W) + 0.5) / RES, RZ0 + (np.arange(GR.H) + 0.5) / RES)
_NE = ((1240 - 600) * (_Z + 200) - (330 + 200) * (_X - 600)) / np.hypot(640, 530)       # 동북쪽 큰길(센트럴로) 선에서 공원 안쪽으로 잰 거리
BELT_M = ((_park_edge < 22) & (PARK_M > 0) & (_NE < 40)).astype(np.uint8) * 255
del _X, _Z

# 길: 걷는 길·자전거길·광장·건물 자리
PATH_W = {"footway": 2.6, "path": 2.0, "steps": 3.0, "pedestrian": 5.0, "service": 4.0, "track": 3.0, "cycleway": 2.4}
PATH_M, CYCLE_M, PLAZA_M, BLD_M = GR.blank(), GR.blank(), GR.blank(), GR.blank()
EPATHS = []                                                                  # (점들, 종류, 폭, 다리인가) — 가로등·벤치·산책객에 써요
for e in OSMD.E:
    t = e.get("tags", {}); h = t.get("highway")
    if e["type"] != "way" or h not in PATH_W or t.get("footway") in ("sidewalk", "crossing"): continue
    pts = OSMD.rings(e)[0]
    if len(pts) < 2: continue
    mid = np.array(pts).mean(0)
    if not (RX0 < mid[0] < RX1 and RZ0 < mid[1] < RZ1): continue
    if not (GR.sample(PARK_M, [mid[0]], [mid[1]])[0] or (t.get("bridge") and GR.sample(WATER_M, [mid[0]], [mid[1]])[0])): continue
    closed = np.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.1
    if closed and (t.get("area") == "yes" or h == "pedestrian"):
        GR.fill(PLAZA_M, pts); continue
    w = float(t.get("width", PATH_W[h])) if str(t.get("width", "")).replace(".", "").isdigit() else PATH_W[h]
    GR.stroke(CYCLE_M if h == "cycleway" else PATH_M, pts, w)
    EPATHS.append((np.array(pts), h, w, bool(t.get("bridge")), t.get("name", "")))
EBLD = []                                                                    # (점들, 꼬리표, 이름)
EBLD_IDS = set()                                                             # 공원 모형이 맡은 건물 (둘레 도시에 또 세우지 않게)
for e in OSMD.E:
    t = e.get("tags", {})
    if "building" not in t or e["type"] != "way": continue
    c = _cen(e)
    if not (RX0 < c[0] < RX1 and RZ0 < c[1] < RZ1) or not GR.sample(PARK_M, [c[0]], [c[1]])[0]: continue
    if t.get("name") in NEIGHBOR_NAMES: continue
    r = OSMD.rings(e)[0]; _mr = cv2.minAreaRect(np.asarray(r, np.float32))
    if _mr[1][0] * _mr[1][1] < 700: GR.fill(BLD_M, cv2.boxPoints((_mr[0], (_mr[1][0] + 2.0, _mr[1][1] + 2.0), _mr[2])))        # 작은 건물은 네모로 서니 둘레 포장도 네모로(지도 윤곽 그대로 깔면 찢어진 종이처럼 삐져나와요)
    else: GR.fill(BLD_M, r)
    EBLD.append((np.array(r), t, t.get("name", ""))); EBLD_IDS.add(e["id"])
NEIGH_M = GR.blank()                                                         # 둘레 랜드마크(따로 세우는 모형) 자리: 나무·길을 비워요
for nm in NEIGHBOR_NAMES:
    for e in _named(nm):
        for r in OSMD.rings(e): GR.fill(NEIGH_M, r)
import json as _json
for _nm, _r in _json.load(open(os.path.join(HERE_, "data", "songdo_shut.json"))): GR.fill(NEIGH_M, _r)                    # 모형이 실제로 서는 자리(지도 윤곽과 25 m 어긋난 것도 있어요): neighbor_shut.py 가 모형을 잘라 재요
NEIGH_M = cv2.dilate(NEIGH_M, _ell(3.0))
NEIGH_D = dist_out(NEIGH_M, RES)                                             # 둘레 랜드마크 자리에서 떨어진 거리: 그 자리는 언덕 없이 평평하게

# ── 3) 칸마다 종류 ───────────────────────────────────────────────────────
K_WATER, K_SHORE, K_LAWN, K_PATH, K_PLAZA, K_CYCLE, K_GARDEN, K_BLD, K_DIRT, K_WOOD = range(1, 11)
CL = GR.blank()
CL[REGION] = K_LAWN
CL[REGION & (WOOD_M > 0)] = K_WOOD
CL[REGION & (GARDEN_M > 0)] = K_GARDEN
CL[REGION & (DIRT_M > 0)] = K_DIRT
CL[REGION & (CYCLE_M > 0)] = K_CYCLE
CL[REGION & (PATH_M > 0)] = K_PATH
CL[REGION & ((PLAZA_M > 0) | (BLD_M > 0) | (NEIGH_M > 0))] = K_PLAZA
CL[REGION & (BLD_M > 0)] = K_BLD
SH_W = 2.0                                                                   # 물가선 ~ 갓돌 바깥 끝
CL[REGION & (SD >= 0) & (SD < SH_W)] = K_SHORE
CL[REGION & (SD < 0)] = K_WATER
print("east classes", {k: int((CL == k).sum() / RES / RES) for k in range(1, 11)})

# 섬처럼 떨어진 작은 조각은 버리고, 호수에 닿은 큰 덩어리만 남겨요
_n, _lab, _st, _ = cv2.connectedComponentsWithStats((CL > 0).astype(np.uint8), 8)
_keep = [k for k in range(1, _n) if _st[k, cv2.CC_STAT_AREA] > 2000 * RES * RES]
CL[~np.isin(_lab, _keep)] = 0
REGION = CL > 0

# ── 4) 땅 높이: 동북쪽 정원은 낮은 언덕 (물가 15 m 안쪽은 평평하게) ─────────────
LAND0 = -0.015                                       # 원래 잔디(0.0)보다 살짝 낮게: 이음매에서 밑으로 들어가 깜빡이지 않아요
HILLS = [(1000.0, 248.0, 72.0, 4.2), (950.0, 236.0, 26.0, 1.2), (810.0, 6.0, 26.0, 2.4), (1002.0, 146.0, 24.0, 1.6), (740.0, -20.0, 40.0, 1.0)]
def terr(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float); h = np.zeros_like(x)
    for cx, cz, r, hh in HILLS:
        d = np.hypot(x - cx, z - cz) / r; h += hh * np.clip(1 - d * d, 0, 1) ** 2
    s = GR.sample(SD, x, z); f = np.clip((s - 4.0) / 16.0, 0, 1)
    gn = np.clip(GR.sample(NEIGH_D, x, z) / 14.0, 0, 1); h = h * gn * gn * (3 - 2 * gn)     # 박물관 같은 둘레 건물 바닥이 언덕에 묻히지 않게
    return LAND0 + h * f * f * (3 - 2 * f)
SH_S = [0.0, 0.6, 1.0, 1.4, 2.0]; SH_Y = [WY - 0.1, -0.35, -0.35, 0.08, 0.08]
def shore_y(s): return np.interp(s, SH_S, SH_Y)

# ── 5) 점 찍기 → 들로네 삼각형 ─────────────────────────────────────────────
# 종류의 경계를 다각형으로 만들어 서로 잘라 맞춰요: 갓돌·산책로 가장자리가 톱니나 검은 쐐기 틈 없이 매끈해요
from shapely.ops import unary_union as _uu
from shapely.geometry import Polygon as _Pg
REG_C = contours(REGION.astype(np.uint8), GR, step=1.0, min_len=10)
_edge = cv2.morphologyEx(CL, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
_dedge = dist_out(_edge.astype(np.uint8) * 255, RES)
_gp = [grid_points(np.isin(CL, [K_LAWN, K_WOOD, K_GARDEN, K_DIRT, K_PLAZA, K_BLD]).astype(np.uint8), GR, 3.2, _dedge, 1.0, seed=5),
       grid_points((CL == K_WATER).astype(np.uint8), GR, 6.0, _dedge, 2.5, seed=6), grid_points(np.isin(CL, [K_PATH, K_CYCLE]).astype(np.uint8), GR, 2.5, _dedge, 1.0, seed=7)]
SDs = cv2.GaussianBlur(np.clip(SD, -12, 12).astype(np.float32), (0, 0), 3.0)           # 물가선의 칸 계단을 0.75 m 번짐으로 다듬어요
_RGP = cp_osm.iso_polys(1.0 - REGION.astype(np.float32), GR, .5, 1.6)
_ZN, _cum = [], _Pg()
for lv, k in zip([0.0] + SH_S[1:], (K_WATER, K_SHORE, K_SHORE, K_SHORE, K_SHORE)):      # 물, 그리고 물가 단면이 꺾이는 줄마다
    g = _uu([cp_osm.iso_polys(SDs, GR, lv, 0, .07).intersection(_RGP), _cum]); _ZN.append((k, g.difference(_cum))); _cum = g
_kin = np.isin(CL, [K_WATER, K_SHORE])
for k in (K_BLD, K_CYCLE, K_PLAZA, K_PATH, K_DIRT, K_GARDEN, K_WOOD):
    _kin = _kin | (CL == k); g = cp_osm.iso_polys(1.0 - _kin.astype(np.float32), GR, .5, 1.5, .10, .8, 16.0 if k in (K_PATH, K_CYCLE) else 3.0).intersection(_RGP)      # 길 속의 작은 잔디 구멍은 메워요
    g = _uu([g, _cum]); g = _uu([g, g.buffer(.3, join_style=2).buffer(-.3, join_style=2).intersection(_RGP)]); _ZN.append((k, g.difference(_cum))); _cum = g      # 종류 사이의 실틈도 메워요
_ZN.append((K_LAWN, _RGP.difference(_cum)))
print("east zones", {k: round(sum(g.area for q, g in _ZN if q == k)) for k in range(1, 11)})
EV, ET, EK = cp_osm.zone_mesh(_ZN, np.vstack(_gp), 2.4)
print("east ground points", len(EV), "tris", len(ET))
del _edge, _gp

# ── 6) 삼각형 → 모형 (종류마다 높이·색) ─────────────────────────────────────
_vs = cp_osm.bilinear(GR, SDs, EV[:, 0], EV[:, 1])
for lv in SH_S: _vs[np.abs(_vs - lv) < .13] = lv                                 # 꺾이는 줄 위의 점은 그 줄의 높이에 꼭 맞춰요
_vt = terr(EV[:, 0], EV[:, 1])
CYC_A, CYC_B = hexcol("#c4836c"), hexcol("#b5755f")
WOOD_A, WOOD_B = hexcol("#5f8f45"), hexcol("#6e9a4c")
GARD_A, GARD_B = hexcol("#6f9a4e"), hexcol("#8aae5e")
DIRT_A, DIRT_B = hexcol("#b49b74"), hexcol("#a68d67")
def _vcol(k, x, z, s, sc):
    if k == K_WATER:
        d = -s; return mix(C["shallow"], C["water"], np.clip((d - 0.5) / 4, 0, 1)) if d < 4.5 else mix(C["water"], C["deep"], np.clip((d - 4.5) / 10, 0, 1))
    if k == K_SHORE: return mix(C["stone"], C["stone2"], soft_t(x, z, 0.6)) if sc < 1.4 else C["coping"]
    if k == K_LAWN: return lawn_col(x, z)
    if k == K_WOOD: return mix(WOOD_A, WOOD_B, soft_t(x, z, 1.5))
    if k == K_GARDEN: return mix(GARD_A, GARD_B, soft_t(x, z, 0.8))
    if k == K_DIRT: return mix(mix(DIRT_A, DIRT_B, soft_t(x, z, 0.7)), lawn_col(x, z), float(np.clip(soft_t(x + 50, z, 0.9) * 1.6 - 0.2, 0, 1)))   # 사슴이 밟아 군데군데 흙이 드러난 풀밭
    if k == K_PATH: return mix(C["path"], C["path2"], soft_t(x, z, 0.6))
    if k == K_CYCLE: return mix(CYC_A, CYC_B, soft_t(x, z, 0.6))
    return mix(TBC["pave"], TBC["pave2"], soft_t(x, z, 2.0))
_vedge = GR.sample(_dedge, EV[:, 0], EV[:, 1]).astype(float)                       # 꼭짓점이 다른 종류와 맞닿은 정도 (길 가장자리를 살짝 어둡게)
CURB = hexcol("#a69f90")
for t, k in zip(ET, EK):
    sc = float(_vs[t].mean())
    base = len(m.p)
    for v in t:
        x, z = EV[v]; s = _vs[v]
        if k == K_WATER: y = WY - 0.012
        elif k == K_SHORE: y = float(shore_y(np.clip(s, 0, SH_W)))
        else: y = float(_vt[v])
        col = _vcol(k, x, z, s, sc)
        if k in (K_PATH, K_CYCLE, K_PLAZA) and _vedge[v] < 0.35: col = mix(col, CURB, 0.3)               # 길 가장자리 돌 (턱처럼 보여요)
        m.p.append(np.array([x, y, z])); m.c.append(col)
    m.i += [base, base + 1, base + 2]
# 갓돌 바깥 턱(갓돌 0.08 ~ 잔디) 과 새 땅 둘레의 치마(밑으로 -0.35 까지): 낮은 눈높이에서 틈이 안 보이게
_eg = {}
for t, k in zip(ET, EK):
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): _eg.setdefault((min(a, b), max(a, b)), []).append((int(k), int(a), int(b)))
for (a, b), L_ in _eg.items():
    ks = [q[0] for q in L_]; A_, B_ = EV[a], EV[b]
    if len(L_) == 1:                                                                   # 새 땅의 둘레
        if ks[0] in (K_WATER, K_SHORE): continue                                       # 물속 둘레는 치마가 필요 없어요 (물 위로 솟아 가는 줄처럼 보였어요)
        k, a, b = L_[0]; A_, B_ = EV[a], EV[b]; ya, yb = float(_vt[a]), float(_vt[b]); m.quad(V3(B_, yb), V3(A_, ya), V3(A_, -0.35), V3(B_, -0.35), C["stone2"])
    elif (K_SHORE in ks) and any(k not in (K_WATER, K_SHORE) for k in ks):             # 갓돌 바깥 턱: 갓돌 쪽 세모의 변을 그대로 써서 틈이 없어요
        k, a, b = next(q for q in L_ if q[0] == K_SHORE); A_, B_ = EV[a], EV[b]; m.quad(V3(B_, float(shore_y(np.clip(_vs[b], 0, SH_W)))), V3(A_, float(shore_y(np.clip(_vs[a], 0, SH_W)))), V3(A_, float(_vt[a]) - .02), V3(B_, float(_vt[b]) - .02), C["coping"])
del _eg

# ── 둘레 들판(걸어 보기, 높이 -0.3)에 낼 물 구멍: 서쪽 수로 + 동쪽 호수를 한 번에 (겹치는 구멍 없이) ──────
_HR = Raster(-220.0, -280.0, 1270.0, 480.0, 1.0)
_hm = _HR.blank()
for r in OSMD.rings(_rel, "outer"): _HR.fill(_hm, r)
_band = [at(i, HWs[i] + 2.0) for i in range(NS)] + [at(i, -(HWs[i] + 2.0)) for i in range(NS - 1, -1, -1)]
_HR.fill(_hm, _band)
for r in NPOND: _HR.fill(_hm, r)                                             # 작은 연못에도 구멍: 들판 판이 물을 덮어 마른 연못처럼 보이던 것
_hm = cv2.dilate(_hm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
_cs, _ = cv2.findContours(_hm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
FIELD_HOLES = []
for c in _cs:
    if cv2.contourArea(c) < 400: continue
    a = cv2.approxPolyDP(c, 0.6, True)[:, 0, :]
    FIELD_HOLES.append([[round(float(x), 1), round(float(z), 1)] for x, z in _HR.world(a + 0.5)])
print("field holes", len(FIELD_HOLES), [len(h) for h in FIELD_HOLES])

# ═══ 7) 다리: 지도에 다리로 적힌 길 (게일브릿지·스트롤링가든 브릿지 등) ═════════════════
import hanok as _hk
BR_COP = 0.35                                                                # 다리 판 옆면(갓돌) 두께: 밑으로 지나는 배와 부딪치지 않게 얇게
def _bease(u, e=0.35):
    """0→1 비탈: 처음·끝은 기울기 0에서 부드럽게 (다리 끝이 첫 칸에서 갑자기 솟지 않게)."""
    u = float(np.clip(u, 0, 1)); v = 1.0 / (1 - e)
    if u < e: return v * u * u / (2 * e)
    if u > 1 - e: return 1 - v * (1 - u) ** 2 / (2 * e)
    return v * (e / 2 + u - e)
def _bprof(u, aL, aR):
    """다리 판 높이 모양: 양 끝 비탈(aL·aR 비율) + 가운데 평평한 마루, 그 위에 살짝 둥근 아치."""
    p_ = _bease(u / aL) if u < aL else (_bease((1 - u) / aR) if u > 1 - aR else 1.0)
    return p_, 0.15 * np.sin(np.pi * u)
def arch_bridge(a, b, w=3.2, rise=None, col=None, aL=0.4, aR=0.4):
    """a→b 를 잇는 낮은 아치 보행교. 양 끝은 땅 높이에서 부드럽게 오르고, 가운데는 배가 지나갈 만큼 높아요. 흰 판 + 돌 옆면 + 난간."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L_ = np.linalg.norm(d); t_ = d / L_; n_ = np.array([-t_[1], t_[0]])
    ya, yb = float(terr(*a)), float(terr(*b)); rise = rise if rise is not None else min(2.2, 0.8 + L_ * 0.03)
    N_ = max(10, int(L_ / 1.0)); us = np.linspace(0, 1, N_ + 1)
    ys = [ya + (yb - ya) * u + 0.06 + rise * _bprof(u, aL, aR)[0] + _bprof(u, aL, aR)[1] for u in us]
    for k in range(N_):
        p0, p1 = a + d * us[k], a + d * us[k + 1]; y0_, y1_ = ys[k], ys[k + 1]
        A = [V3(p0 - n_ * w / 2, y0_), V3(p0 + n_ * w / 2, y0_)]; B_ = [V3(p1 - n_ * w / 2, y1_), V3(p1 + n_ * w / 2, y1_)]
        m.quad(A[0], A[1], B_[1], B_[0], col or (C["white"] if k % 2 else mix(C["white"], C["coping"], 0.55)))   # 1 m 쯤마다 줄눈 진 판
    bridge_dress([a + d * u for u in us], ys, n_, w / 2, BR_COP)               # 옆면(콘크리트 띠 + 거더)·밑면·촘촘한 살 난간·끝 돌기둥
    return ys
def _extend_to_land(a, b, need=2.6):
    """다리 끝이 물가 갓돌 바깥(땅)에 닿을 때까지 늘려요."""
    a, b = np.asarray(a, float), np.asarray(b, float); t_ = (b - a) / np.linalg.norm(b - a)
    for _ in range(40):
        if GR.sample(SD, [a[0]], [a[1]])[0] >= need: break
        a = a - t_ * 0.5
    for _ in range(40):
        if GR.sample(SD, [b[0]], [b[1]])[0] >= need: break
        b = b + t_ * 0.5
    return a, b
def _wet_len(pts):
    """길이 물 위를 지나는 길이(m). 지도에 '다리'로 적혔어도 물을 건너지 않으면(다리 끝 계단·고가 보행로 이음 길) 땅 길로 둬요."""
    P_ = np.asarray(pts, float); seg = np.linalg.norm(np.diff(P_, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    ss = np.arange(0, cum[-1] + 0.01, 0.5); q = np.stack([np.interp(ss, cum, P_[:, 0]), np.interp(ss, cum, P_[:, 1])], 1)
    return float((GR.sample(SD, q[:, 0], q[:, 1]) < 0).sum() * 0.5)
EBRIDGES = []                                                                # 물을 건너는 다리만 (다리 판은 수상택시 길을 안 뒤에 놓아요 — 14) 끝)
for pts, h, w, br, nm in EPATHS:
    if not br or _wet_len(pts) < 3.0: continue
    a, b = _extend_to_land(pts[0], pts[-1], need=4.5)                        # 물가에서 2 m 더 땅 쪽까지: 비탈이 길어져 덜 가팔라요
    if np.linalg.norm(b - a) < 4: continue
    EBRIDGES.append((a, b, nm))
print("east bridges", [(nm, round(float(np.linalg.norm(b - a)), 1)) for a, b, nm in EBRIDGES])

# ═══ 8) 건물: 경원재(한옥 호텔)·정자·이스트보트하우스·안내소 ═══════════════════════
def _rect(r):
    (cx, cz), (w_, d_), ang = cv2.minAreaRect(np.asarray(r, np.float32))
    yaw = -np.radians(ang)
    if w_ < d_: w_, d_ = d_, w_; yaw -= np.pi / 2
    return cx, cz, w_, d_, yaw
def _offset_ring(P_, d):
    """반시계(넓이 +) 다각형을 d 만큼 바깥(+)·안(-)으로 민 꼭짓점들."""
    n = len(P_); out = []
    for i in range(n):
        a, b, c = P_[i - 1], P_[i], P_[(i + 1) % n]
        e1 = (b - a) / max(np.linalg.norm(b - a), 1e-6); e2 = (c - b) / max(np.linalg.norm(c - b), 1e-6)
        n1, n2 = np.array([e1[1], -e1[0]]), np.array([e2[1], -e2[0]]); nb = n1 + n2
        nb = nb / max(np.linalg.norm(nb), 1e-6); out.append(b + nb * d / max(0.45, float(nb @ n1)))
    return np.array(out)
def _shelter(ring, yaw):
    """쉼터(퍼걸러)를 지도 모양 그대로: 둘레를 따라 3.4 m 마다 기둥, 그 위에 같은 모양의 얇은 지붕과 나무 살.
    물가에 걸친 쉼터(호숫가 굽은 그늘막 등)는 물가 데크 위에 세워요 — 기둥이 물에 빠지지 않게."""
    P_ = np.asarray(ring, float)
    if np.hypot(*(P_[0] - P_[-1])) < 1e-6: P_ = P_[:-1]
    if 0.5 * np.sum(P_[:, 0] * np.roll(P_[:, 1], -1) - np.roll(P_[:, 0], -1) * P_[:, 1]) < 0: P_ = P_[::-1]
    (_, _), (w_, d_), _ = cv2.minAreaRect(P_.astype(np.float32))
    area = abs(0.5 * np.sum(P_[:, 0] * np.roll(P_[:, 1], -1) - np.roll(P_[:, 0], -1) * P_[:, 1]))
    boxy = area > 0.82 * w_ * d_ and max(w_, d_) < 2.6 * min(w_, d_)                 # 네모난 작은 쉼터
    sds = [float(GR.sample(SD, [q[0]], [q[1]])[0]) for q in np.vstack([P_, _offset_ring(P_, 0.6)])]
    y0 = max(float(terr(q[0], q[1])) for q in P_)
    if min(sds) < SH_W + 0.3:                                                    # 물가 갓돌·물에 걸쳐요: 데크를 깔아요
        D_ = _offset_ring(P_, 0.6); yd = max(y0, 0.08) + 0.12
        for a, b, c in earclip([tuple(q) for q in D_]): m.tri(V3(D_[a], yd), V3(D_[b], yd), V3(D_[c], yd), C["deck"])
        for a, b in zip(D_, np.roll(D_, -1, 0)): m.quad(V3(a, yd), V3(b, yd), V3(b, WY - 0.3), V3(a, WY - 0.3), C["deck2"])
        y0 = yd
    PH, RT = 2.7, 0.16                                                           # 기둥 높이, 지붕 판 두께
    I_ = _offset_ring(P_, -0.35); per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([I_, I_[:1]]), axis=0), axis=1))])
    n_p = max(4, int(np.ceil(per[-1] / 3.4)))
    for s_ in np.linspace(0, per[-1], n_p, endpoint=False):
        k = min(int(np.searchsorted(per, s_, side="right") - 1), len(I_) - 1); a, b = I_[k], I_[(k + 1) % len(I_)]
        q = a + (b - a) * ((s_ - per[k]) / max(per[k + 1] - per[k], 1e-6)); m.box((q[0], y0, q[1]), (0.2, PH, 0.2), C["frame"])
        m.box((q[0], y0, q[1]), (0.36, 0.22, 0.36), hexcol("#c7c1b4")); m.box((q[0], y0 + 0.22, q[1]), (0.3, 0.04, 0.3), hexcol("#d6d0c3"))   # 기둥 받침돌
        e_ = (b - a) / max(np.linalg.norm(b - a), 1e-6)
        for sg in (-1, 1):                                                       # 테두리 보를 받치는 버팀대
            m.beam(V3(q, y0 + PH - 0.7), V3(q + e_ * sg * 0.55, y0 + PH - 0.18), 0.09, 0.09, C["frame"])
    for a, b in zip(I_, np.roll(I_, -1, 0)): m.beam(V3(a, y0 + PH - 0.1), V3(b, y0 + PH - 0.1), 0.14, 0.2, C["frame"])     # 기둥을 잇는 테두리 보
    Rf = _offset_ring(P_, 0.3); roof, slat = (hexcol("#8c7a66"), hexcol("#a08c74")) if boxy else (hexcol("#e9e4d8"), hexcol("#d6d0c3"))
    for a, b, c in earclip([tuple(q) for q in Rf]):
        m.tri(V3(Rf[a], y0 + PH + RT), V3(Rf[b], y0 + PH + RT), V3(Rf[c], y0 + PH + RT), roof); m.tri(V3(Rf[a], y0 + PH), V3(Rf[b], y0 + PH), V3(Rf[c], y0 + PH), shade(roof, 0.25))
    for a, b in zip(Rf, np.roll(Rf, -1, 0)): m.quad(V3(a, y0 + PH + RT), V3(b, y0 + PH + RT), V3(b, y0 + PH), V3(a, y0 + PH), shade(roof, 0.1))
    if not boxy: return                                                          # 굽은·긴 그늘막은 매끈한 흰 지붕 (항공사진처럼)
    co, si = np.cos(yaw), np.sin(yaw); U = np.array([co, -si]); Vv = np.array([si, co])   # 살: 짧은 쪽으로 걸쳐 긴 쪽을 따라 0.6 m 마다
    pu, pv = Rf @ U, Rf @ Vv
    for u in np.arange(pu.min() + 0.3, pu.max(), 0.6):
        xs = []
        for (u0, v0), (u1, v1) in zip(zip(pu, pv), zip(np.roll(pu, -1), np.roll(pv, -1))):
            if (u0 - u) * (u1 - u) < 0: xs.append(v0 + (v1 - v0) * (u - u0) / (u1 - u0))
        xs.sort()
        for v0, v1 in zip(xs[0::2], xs[1::2]):
            if v1 - v0 < 0.4: continue
            a, b = U * u + Vv * (v0 + 0.1), U * u + Vv * (v1 - 0.1); m.beam(V3(a, y0 + PH + RT + 0.07), V3(b, y0 + PH + RT + 0.07), 0.08, 0.14, slat)
HANOK_ZONE = (540, 730, 150, 320)                                             # 경원재 앰배서더 (한옥 호텔 여러 채)
CITY_BLD = []                                                                 # 높은 건물은 둘레 도시 모형으로 (걷는 땅에는 넣지 않아요)
for r, t, nm in EBLD:
    cx, cz, w_, d_, yaw = _rect(r)
    levels = float(t.get("building:levels", 0) or 0); hgt = float(str(t.get("height", "0")).split()[0] or 0) if str(t.get("height", "0")).split()[0].replace(".", "").isdigit() else 0.0
    inz = HANOK_ZONE[0] < cx < HANOK_ZONE[1] and HANOK_ZONE[2] < cz < HANOK_ZONE[3]
    if t.get("building") == "hotel" and inz and w_ * d_ < 1400:
        nx = max(2, int(round(w_ / 3.2))); nz = max(1, int(round(d_ / 3.6))); kan = w_ / nx * 0.78; kz = d_ / nz * 0.72
        _hk.place(m, lambda tm, nx=nx, nz=nz, kan=kan, kz=kz: _hk.hall(tm, nx=nx, nz=nz, kan=kan, kz=kz, Hc=3.0, FY=0.7, dan=False, roof="paljak", doors="all"),
                  cx, cz, yaw, y=float(terr(cx, cz)))
        continue
    if t.get("amenity") == "shelter" and not nm.endswith("정"):                   # 이름 없는 쉼터(퍼걸러): 지도 모양 그대로
        _shelter(r, yaw); continue
    if nm.endswith("정"):                                                          # 이름 있는 정자 (명경정·송하정·청명정)
        _hk.place(m, lambda tm: _hk.hall(tm, nx=1, nz=1, kan=min(4.2, max(2.6, w_ * 0.7)), Hc=2.6, FY=0.55, open_=True, roof="paljak", dan=True),
                  cx, cz, yaw, y=float(terr(cx, cz)))
        continue
    if nm == "이스트 보트 하우스" or t.get("amenity") == "boat_rental":
        EAST_BOAT = (cx, cz, w_, d_, yaw)
        y0 = float(terr(cx, cz))
        def _bh(tm, w_=w_, d_=d_):
            tm.box((0, 0, 0), (w_, 0.3, d_), C["coping"]); tm.box((0, 0.3, 0), (w_ - 3, 4.2, d_ - 4), C["glass"], top=C["white"])
            for k in range(int(w_ / 2.5) + 1):
                x = -w_ / 2 + 1.5 + k * (w_ - 3) / max(1, int(w_ / 2.5)); tm.box((x, 0.3, -(d_ - 4) / 2), (0.16, 4.2, 0.16), C["frame"]); tm.box((x, 0.3, (d_ - 4) / 2), (0.16, 4.2, 0.16), C["frame"])
            gw, gd = w_ - 3, d_ - 4
            for k in range(int(gd / 2.2) + 1):                                    # 옆면 세로 살
                z_ = -gd / 2 + k * gd / max(1, int(gd / 2.2))
                for sx in (-1, 1): tm.box((sx * gw / 2, 0.3, z_), (0.14, 4.2, 0.14), C["frame"])
            for yy, hh in ((0.3, 0.14), (2.75, 0.09)):                            # 문턱 틀 · 가로 살 (둘레 한 바퀴)
                for sz in (-1, 1): tm.box((0, yy, sz * (gd / 2 + 0.01)), (gw + 0.1, hh, 0.12), C["frame"])
                for sx in (-1, 1): tm.box((sx * (gw / 2 + 0.01), yy, 0), (0.12, hh, gd + 0.1), C["frame"])
            for sx in (-1, 1):
                for sz in (-1, 1): tm.cyl((sx * (w_ / 2 - 0.35), sz * (d_ / 2 - 0.35)), 0.13, 0.13, 0.3, 4.5, C["white"], seg=12)   # 처마 받침 기둥
            tm.box((0, 4.5, 0), (w_ + 1.6, 0.35, d_ + 1.2), C["roof"]); tm.box((0, 4.85, 0), (w_ * 0.5, 0.9, d_ * 0.4), C["white"])
            tm.box((0, 4.42, 0), (w_ + 1.68, 0.14, d_ + 1.28), shade(C["roof"], 0.25))                          # 지붕 테 (그림자 띠)
            tm.box((0, 5.05, 0), (w_ * 0.5 + 0.04, 0.4, d_ * 0.4 + 0.04), C["glass2"])                          # 위층 띠창
            tm.box((0, 5.75, 0), (w_ * 0.5 + 0.3, 0.1, d_ * 0.4 + 0.3), shade(C["roof"], 0.1))                 # 위층 갓
            fz = gd / 2 + 0.06
            tm.box((0, 3.25, fz + 0.02), (w_ * 0.42, 0.8, 0.08), hexcol("#1f5f8b"))                             # 간판: 파란 판 + 흰 배·물결
            tm.box((-0.3, 3.55, fz + 0.07), (1.6, 0.16, 0.02), hexcol("#f7f7f2")); tm.box((-0.45, 3.71, fz + 0.07), (0.8, 0.16, 0.02), hexcol("#f7f7f2"))
            for k in range(6): tm.box((-1.5 + k * 0.6, 3.35, fz + 0.07), (0.36, 0.06, 0.02), hexcol("#9fd0e8"))
            tm.box((0, 0.3, fz), (0.08, 2.4, 0.1), C["frame"]); tm.box((0, 2.66, fz), (2.4, 0.1, 0.1), C["frame"])   # 앞문 (두 짝) + 손잡이
            for sx in (-1, 1): tm.box((sx * 0.16, 1.0, fz + 0.06), (0.05, 0.9, 0.05), hexcol("#c9ccd0"))
            for sx in (-1, 1):                                                     # 문 양옆 돌 화분 + 관목
                tm.box((sx * 2.6, 0.3, fz + 0.75), (1.2, 0.55, 0.6), hexcol("#c7c1b4")); tm.box((sx * 2.6, 0.83, fz + 0.75), (1.28, 0.06, 0.68), hexcol("#d8d2c6"))
                for j in (-0.32, 0.0, 0.32):
                    for kk in range(4): tm.cyl((sx * 2.6 + j, fz + 0.75), 0.001 + 0.27 * [0, 0.82, 1, 0.66, 0][kk] * (1 - abs(j) * 0.5), 0.001 + 0.27 * [0, 0.82, 1, 0.66, 0][kk + 1] * (1 - abs(j) * 0.5), 1.1 + 0.27 * [-1, -0.55, 0.15, 0.75, 1][kk], 1.1 + 0.27 * [-1, -0.55, 0.15, 0.75, 1][kk + 1], C["leaf"] if j else C["leaf2"], seg=8, cap=False)
        _hk.place(m, _bh, cx, cz, yaw, y=y0)
        continue
    if w_ * d_ > 700 or levels > 4 or hgt > 14:
        CITY_BLD.append((r, t, nm)); continue
    # 작은 건물(관리동·화장실·매점·안내소): 낮은 현대식 상자 + 처마
    hh = 3.6 if "안내" not in nm else 4.5; y0 = float(terr(cx, cz))
    def _small(tm, w_=w_, d_=d_, hh=hh, glass="안내" in nm):
        tm.box((0, 0, 0), (w_, 0.2, d_), C["coping"])
        tm.box((0, 0.2, 0), (w_ - 0.6, hh, d_ - 0.6), C["glass"] if glass else hexcol("#d9d2c3"), top=C["white"])
        tm.box((0, hh + 0.2, 0), (w_ + 0.8, 0.3, d_ + 0.8), hexcol("#7b6a58"))
        tm.box((0, hh + 0.14, 0), (w_ + 0.86, 0.1, d_ + 0.86), hexcol("#5e5044"))                               # 처마 밑 그림자 띠
        tm.box((0, hh + 0.5, 0), (w_ + 0.5, 0.12, d_ + 0.5), hexcol("#8d7c69"))                                 # 지붕 위 낮은 턱
        bw, bd = w_ - 0.6, d_ - 0.6
        tm.box((0, 0.2, 0), (bw + 0.06, 0.32, bd + 0.06), hexcol("#a39c8f"))                                     # 걸레받이 (돌 띠)
        if glass:                                                                                                # 안내소: 유리벽 세로 살 + 가로 살
            for sz in (-1, 1):
                for k in range(int(bw / 1.3) + 1): tm.box((-bw / 2 + k * bw / max(1, int(bw / 1.3)), 0.2, sz * (bd / 2 + 0.01)), (0.1, hh, 0.1), C["frame"])
                tm.box((0, 2.4, sz * (bd / 2 + 0.01)), (bw + 0.1, 0.08, 0.1), C["frame"])
            for sx in (-1, 1):                                                                                   # 옆면도 앞면처럼
                for k in range(int(bd / 1.3) + 1): tm.box((sx * (bw / 2 + 0.01), 0.2, -bd / 2 + k * bd / max(1, int(bd / 1.3))), (0.1, hh, 0.1), C["frame"])
                tm.box((sx * (bw / 2 + 0.01), 2.4, 0), (0.1, 0.08, bd + 0.1), C["frame"])
            tm.box((0, 0.52, bd / 2 + 0.03), (0.08, 2.0, 0.08), C["frame"]); tm.box((0, 2.5, bd / 2 + 0.06), (2.0, 0.5, 0.06), hexcol("#1f5f8b"))
            tm.box((0, 2.65, bd / 2 + 0.1), (0.2, 0.2, 0.02), hexcol("#f7f7f2"))                                  # 'i' 안내 표시
        else:                                                                                                    # 벽돌빛 건물: 높은 띠창 + 문틀 + 문 위 작은 차양
            wins = [(0.0, bw - 1.0, -1)]                                                                       # 뒷면: 긴 띠창 하나
            if bw > 4.0: wins += [(sx * (0.95 + (bw / 2 - 1.35) / 2), bw / 2 - 1.35, 1) for sx in (-1, 1)]   # 앞면: 문 양옆
            wins += [(sx * (bw / 2 + 0.01), min(bd - 1.4, 2.0), 0) for sx in (-1, 1)]                       # 옆면: 작은 창
            for cx_, ww, sz in wins:
                if ww < 0.7: continue
                if sz == 0:                                                                                      # 옆면 창 (x 쪽 벽)
                    sx = np.sign(cx_); tm.box((cx_, 1.4, 0), (0.04, 0.75, ww), C["glass2"])
                    for yy_, hh_ in ((1.34, 0.07), (2.15, 0.06)): tm.box((cx_ + sx * 0.02, yy_, 0), (0.08, hh_, ww + 0.12), C["frame"])
                    continue
                tm.box((cx_, 1.4, sz * (bd / 2 + 0.01)), (ww, 0.75, 0.04), C["glass2"])
                tm.box((cx_, 1.34, sz * (bd / 2 + 0.03)), (ww + 0.12, 0.07, 0.08), C["frame"])
                tm.box((cx_, 2.15, sz * (bd / 2 + 0.03)), (ww + 0.12, 0.06, 0.08), C["frame"])
            tm.box((0, 0.2, bd / 2 + 0.03), (1.4, 2.3, 0.06), _tagged(hexcol("#6b4f3a"), 110))
            tm.box((0, 0.2, bd / 2 + 0.05), (1.56, 2.4, 0.04), hexcol("#4a3a2c"))                                    # 문틀
            tm.box((0, 0.2, bd / 2 + 0.07), (1.4, 2.3, 0.02), _tagged(hexcol("#6b4f3a"), 110))
            tm.box((0.5, 1.05, bd / 2 + 0.1), (0.05, 0.3, 0.05), hexcol("#c9ccd0"))                                    # 손잡이
            tm.box((0, 2.75, bd / 2 + 0.45), (2.0, 0.08, 0.9), hexcol("#7b6a58"))                                      # 문 위 차양
            for sx in (-1, 1): tm.beam((sx * 0.9, 2.79, bd / 2 + 0.85), (sx * 0.9, 2.2, bd / 2 + 0.03), 0.05, 0.05, C["frame"])
    _hk.place(m, _small, cx, cz, yaw, y=y0)
print("east buildings: city", len(CITY_BLD))

# ═══ 9) 가로등·벤치 (길을 따라) ═════════════════════════════════════════════
def _walk_poly(pts, step):
    P_ = np.asarray(pts, float); seg = np.linalg.norm(np.diff(P_, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    for s_ in np.arange(step * 0.5, cum[-1], step):
        k = min(np.searchsorted(cum, s_) - 1, len(seg) - 1); k = max(k, 0); u = (s_ - cum[k]) / max(seg[k], 1e-6)
        q = P_[k] + (P_[k + 1] - P_[k]) * u; t_ = (P_[k + 1] - P_[k]) / max(seg[k], 1e-6)
        yield q, t_, np.array([-t_[1], t_[0]])
def _clear(q, r=1.0):
    k = GR.sample(CL, [q[0]], [q[1]])[0]
    return k in (K_LAWN, K_WOOD, K_GARDEN) and GR.sample(SD, [q[0]], [q[1]])[0] > 3.0 and GR.sample(NEIGH_M, [q[0]], [q[1]])[0] == 0
def elamp(x, z):
    """가로등 (서쪽과 같은 모양). 언덕에서도 땅에 서요."""
    y0 = float(terr(x, z)); LAMPS.append((x, z)); lamp_model(x, y0, z)          # 모양은 make_central_park.py 의 lamp_model
elamp = _prop(elamp)
_lamp_n0 = len(LAMPS); EBENCH = []
for pts, h, w, br, nm in EPATHS:
    if br or h == "steps": continue
    side = 1
    for q, t_, n_ in _walk_poly(pts, 32.0):
        p_ = q + n_ * side * (w / 2 + 0.7); side = -side
        if _clear(p_) and lamp_gap(p_) > 11: elamp(p_[0], p_[1])
    for q, t_, n_ in _walk_poly(pts, 38.0):
        s_ = 1 if ER.random() < 0.5 else -1; p_ = q + n_ * s_ * (w / 2 + 0.9)
        if not _clear(p_) or lamp_gap(p_) < 2.0 or any(np.hypot(p_[0] - a, p_[1] - b) < 8 for a, b, _ in EBENCH): continue
        yb = float(np.arctan2(-n_[1] * s_, n_[0] * s_))                        # 앉는 쪽이 길을 봐요
        y0 = float(terr(*p_)); park_bench(m, p_[0], y0, p_[1], t_, -n_ * s_)       # 나무 살 벤치 (길 쪽을 봐요)
        EBENCH.append((p_[0], p_[1], yb))
print("east lamps", len(LAMPS) - _lamp_n0, "benches", len(EBENCH))

# ═══ 9-2) 공원 곳곳 (지도에 적힌 자리 그대로): 조각품·송도 글자 조형물·놀이터·음수대·자판기·숲속 도서관·공공자전거·돌탑·작은 연못 ══════
# 조각품은 지도 이름에서 떠올린 단순한 모양이에요(실제 작품을 본뜬 것이 아니에요). 사진 명소·스탬프 자리로도 써요.
DETAIL_CLEAR = []                                                            # (x, z, 반지름): 나무를 비켜 심을 자리
DETAIL_SPOTS = {}                                                            # 이름 → (x, z): 체험(스탬프·사진 명소)에서 써요
def _bankd(q):
    """물가에서 잰 거리 (물 위 < 0): 동쪽 호수는 지도 물선, 서쪽 수로는 중심선."""
    if q[0] > PX.max() or (RX0 < q[0] < RX1 and RZ0 < q[1] < RZ1 and REGION[int((q[1] - RZ0) * RES), int((q[0] - RX0) * RES)]):
        return float(GR.sample(SD, [q[0]], [q[1]])[0])
    return float(np.min(np.hypot(PX - q[0], PZ - q[1]) - HWs))
def _dry(q, need=4.5):
    """물가에 너무 붙은 자리는 물에서 먼 쪽으로 옮겨요."""
    q = np.asarray(q, float)
    for _ in range(40):
        if _bankd(q) >= need: break
        g = np.array([_bankd(q + [0.5, 0]) - _bankd(q - [0.5, 0]), _bankd(q + [0, 0.5]) - _bankd(q - [0, 0.5])])
        q = q + (g / max(np.linalg.norm(g), 1e-6)) * 0.5
    return q
def _gy(x, z):
    """땅 높이: 동쪽 새 땅은 언덕 높이, 서쪽 원래 땅은 0."""
    if RX0 < x < RX1 and RZ0 < z < RZ1 and REGION[int((z - RZ0) * RES), int((x - RX0) * RES)]: return float(terr(x, z))
    return 0.0
BRONZE, STEEL, GRANITE = hexcol("#8a6a45"), hexcol("#b8bec4"), hexcol("#a7a29a")
def _plinth(x, z, y, w=1.6, h=0.5, col=None): m.box((x, y, z), (w, h, w), col or GRANITE); return y + h
def art_faces(x, z, y):                                                     # 둥글게 선 얼굴 판 다섯
    yy = _plinth(x, z, y, 3.2, 0.3)
    for k in range(5):
        a = k / 5 * 2 * np.pi; q = (x + np.cos(a) * 1.0, z + np.sin(a) * 1.0)
        m.cyl(q, 0.09, 0.09, yy, yy + 0.5, STEEL, seg=8); m.cyl(q, 0.2, 0.2, yy, yy + 0.05, STEEL, seg=10)      # 받침에 꽂은 짧은 쇠기둥
        ellipsoid(m, (q[0], yy + 1.3, q[1]), (0.18, 1.0, 0.55), -a + np.pi / 2, [BRONZE, hexcol("#c9a46a"), hexcol("#6f8f9a"), hexcol("#b5654a"), hexcol("#d9cfa8")][k])
def art_grove(x, z, y):                                                     # 소리 숲: 키가 다른 가는 쇠기둥과 작은 원판
    for k in range(11):
        a = k * 2.4; r = 0.4 + 0.18 * k; q = (x + np.cos(a) * r, z + np.sin(a) * r); h = 2.0 + (k * 37 % 11) * 0.22
        m.cyl(q, 0.035, 0.035, y, y + h, STEEL, seg=6); m.cyl(q, 0.16, 0.16, y + h, y + h + 0.03, hexcol("#d9a441"), seg=8)
def art_stack(x, z, y, col=None):                                           # 엇갈려 쌓은 덩어리 (추상)
    yy = _plinth(x, z, y, 1.4, 0.4)
    for k in range(5): m.box((x, yy + k * 0.42, z), (1.1 - k * 0.12, 0.4, 0.5), col or hexcol("#c4552e"), yaw=k * 0.45)
def art_arc(x, z, y, col=None):                                             # 걸음을 닮은 고리 (추상)
    yy = _plinth(x, z, y, 1.8, 0.3); c = col or hexcol("#3f6fb5")
    for k in range(14):
        a0, a1 = np.pi * k / 14, np.pi * (k + 1) / 14
        m.beam((x + np.cos(a0) * 1.1, yy + np.sin(a0) * 1.6, z), (x + np.cos(a1) * 1.1, yy + np.sin(a1) * 1.6, z), 0.22, 0.22, c)
def art_sphere(x, z, y):
    yy = _plinth(x, z, y, 1.2, 0.8); sphere(m, x, yy + 0.6, z, 0.6, STEEL, seg=14, rings=8)
def art_gift(x, z, y):                                                      # 선물 상자 + 리본
    m.box((x, y, z), (1.6, 1.4, 1.6), hexcol("#e05a6a")); m.box((x, y, z), (1.64, 1.42, 0.3), hexcol("#f3c64b")); m.box((x, y, z), (0.3, 1.42, 1.64), hexcol("#f3c64b"))
    for s_ in (-1, 1): ellipsoid(m, (x + s_ * 0.35, y + 1.6, z), (0.35, 0.2, 0.12), 0.0, hexcol("#f3c64b"))
def art_sails(x, z, y):                                                     # 함께 나아가는 돛 두 장
    yy = _plinth(x, z, y, 2.6, 0.25, hexcol("#d6d0c3"))
    for s_, c in ((-0.5, hexcol("#2f7fa8")), (0.55, hexcol("#f2f0e8"))):
        for k in range(8):
            h0, h1 = k * 0.42, (k + 1) * 0.42; w0, w1 = 1.3 * (1 - k / 8) ** 0.8, 1.3 * (1 - (k + 1) / 8) ** 0.8
            m.quad(np.array([x + s_ - 0.1, yy + h0, z - w0 / 2]), np.array([x + s_ - 0.1, yy + h0, z + w0 / 2]), np.array([x + s_ + 0.1, yy + h1, z + w1 / 2]), np.array([x + s_ + 0.1, yy + h1, z - w1 / 2]), c)
def art_monument(x, z, y):                                                  # 기념비: 3단 받침 + 비석
    yy = y
    for k, w in enumerate((3.0, 2.3, 1.6)): m.box((x, yy, z), (w, 0.3, w), GRANITE if k % 2 == 0 else hexcol("#bdb7ab")); yy += 0.3
    m.box((x, yy, z), (0.9, 3.2, 0.5), hexcol("#8f8a80")); m.box((x, yy + 3.2, z), (1.0, 0.18, 0.6), GRANITE)
def art_tree(x, z, y):                                                      # 쇠로 만든 나무
    m.cyl((x, z), 0.16, 0.1, y, y + 2.6, STEEL, seg=8)
    for k in range(7):
        a = k * 0.9; L_ = 1.0 + (k % 3) * 0.3; p0 = np.array([x, y + 1.6 + k * 0.15, z]); p1 = p0 + np.array([np.cos(a) * L_, 0.8 + (k % 2) * 0.4, np.sin(a) * L_])
        m.beam(p0, p1, 0.06, 0.06, STEEL); m.cyl((p1[0], p1[2]), 0.32, 0.32, p1[1], p1[1] + 0.05, [hexcol("#6aa955"), hexcol("#f3c64b"), hexcol("#e2574c")][k % 3], seg=10)
def art_hug(x, z, y):                                                       # 안아 주는 두 사람 (둥근 덩어리)
    yy = _plinth(x, z, y, 1.6, 0.35)
    for s_, c in ((-1, hexcol("#d9cfa8")), (1, BRONZE)):
        ellipsoid(m, (x + s_ * 0.28, yy + 0.95, z), (0.42, 0.95, 0.32), 0.0, c); sphere(m, x + s_ * 0.2, yy + 2.05, z, 0.26, c, seg=10, rings=6)
def art_cat(x, z, y):                                                       # 기지개 켜는 고양이: 앞은 낮게, 엉덩이는 높게
    yy = _plinth(x, z, y, 2.4, 0.3); c = hexcol("#e9e4d8")
    for k in range(9):
        u = -0.9 + k * 0.22; h = 0.35 + 0.5 * (k / 8) ** 1.5; sphere(m, x + u, yy + h, z, 0.28 - 0.04 * abs(k - 5) / 5, c, seg=8, rings=5)
    sphere(m, x - 1.15, yy + 0.3, z, 0.26, c, seg=8, rings=5)
    for s_ in (-1, 1): m.cyl((x - 1.2, z + s_ * 0.12), 0.07, 0.01, yy + 0.48, yy + 0.66, c, seg=4)
    for k in range(6): sphere(m, x + 0.95 + k * 0.08, yy + 0.95 + k * 0.16, z, 0.07, c, seg=6, rings=4)
LETTERS = {"S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."], "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
           "N": ["#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#...#", "#...#"], "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
           "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."]}
def art_sign(x, z, y, yaw):                                                 # 'SONGDO' 큰 글자 조형물 (사진 명소)
    cs, word = 0.3, "SONGDO"; W_ = len(word) * 6 * cs; t_ = np.array([np.cos(yaw), -np.sin(yaw)])
    cols = [_tagged(hexcol(c), 116) for c in ("#e2574c", "#f3a03c", "#f3c64b", "#5aa95a", "#3f8fd2", "#8a63c9")]                       # 색칠한 판이라고 적어 둬요(파랑·보라 글자를 유리창으로 잘못 알아보던 것)
    m.box((x, y, z), (W_ + 0.8, 0.25, 1.4), GRANITE, yaw=yaw)
    for li, ch in enumerate(word):
        for r_, row in enumerate(LETTERS[ch]):
            for c_, b in enumerate(row):
                if b != "#": continue
                u = -W_ / 2 + li * 6 * cs + (c_ + 0.5) * cs + 0.5 * cs; q = np.array([x, z]) + t_ * u
                m.box((q[0], y + 0.25 + (6 - r_) * cs, q[1]), (cs, cs, 0.45), cols[li], yaw=yaw)
ARTS = {"Faces of the Global Village": art_faces, "Grove of Sound": art_grove, "Hercoa": lambda x, z, y: art_stack(x, z, y), "Passos": lambda x, z, y: art_arc(x, z, y),
        "The Songdo Tudors": lambda x, z, y: art_arc(x, z, y, hexcol("#b5654a")), "Beautiful Gift": art_gift, "Cruising Together": art_sails, "Partners for Freedom": art_monument,
        "Songdo Tree #1": art_tree, "Hug Me": art_hug, "Cat Stretching": art_cat}
ART_KO = {"Faces of the Global Village": "지구촌의 얼굴들", "Grove of Sound": "소리의 숲", "Hercoa": "헤르코아", "Passos": "파소스", "The Songdo Tudors": "송도 튜더스",
          "Beautiful Gift": "아름다운 선물", "Cruising Together": "함께 나아가기", "Partners for Freedom": "자유를 위한 동반자", "Songdo Tree #1": "송도 나무 1",
          "Hug Me": "포옹", "Cat Stretching": "기지개를 켜는 고양이", "Songdo Sign": "SONGDO 글자 조형물"}
_park_path = None
for e in OSMD.E:
    t = e.get("tags", {})
    if e["type"] != "node" or not (t.get("tourism") in ("artwork", "attraction") or t.get("historic") == "monument"): continue
    q = OSMD.center(e)
    if q is None or not (300 < q[0] < 1262 and -240 < q[1] < 470) or not GR.sample(PARK_M, [q[0]], [q[1]])[0]: continue
    nm = t.get("name:en") or t.get("name") or ""
    q = _dry(q); y = _gy(*q)
    if nm == "Songdo Sign": art_sign(q[0], q[1], y, 0.6 + np.pi)
    else: ARTS.get(nm, art_sphere)(q[0], q[1], y)
    DETAIL_CLEAR.append((q[0], q[1], 4.0 if nm != "Songdo Sign" else 7.5)); DETAIL_SPOTS[ART_KO.get(nm, nm or "조각품")] = (float(q[0]), float(q[1]))
print("east artworks", len(DETAIL_SPOTS))
# 놀이터: 고무 바닥 + 미끄럼틀 탑 + 그네 + 시소 + 흔들 말
for e in OSMD.E:
    t = e.get("tags", {})
    if e["type"] != "way" or t.get("leisure") != "playground": continue
    r = np.array(OSMD.rings(e)[0]); c = r[:-1].mean(0)
    if not (RX0 < c[0] < RX1 and RZ0 < c[1] < RZ1): continue
    y0 = max(float(terr(q[0], q[1])) for q in r) + 0.03; F_ = _offset_ring(r[:-1] if 0.5 * np.sum(r[:-1, 0] * np.roll(r[:-1, 1], -1) - np.roll(r[:-1, 0], -1) * r[:-1, 1]) > 0 else r[:-1][::-1], -0.3)
    for a, b, cc in earclip([tuple(q) for q in F_]):
        m.tri(V3(F_[a], y0), V3(F_[b], y0), V3(F_[cc], y0), hexcol("#d9774a") if (a + b) % 3 else hexcol("#5aa36a"))
    for a, b in zip(F_, np.roll(F_, -1, 0)): m.quad(V3(a, y0), V3(b, y0), V3(b, y0 - 0.3), V3(a, y0 - 0.3), hexcol("#b9b2a4"))
    (cx, cz), (w_, d_), ang = cv2.minAreaRect(r.astype(np.float32)); yaw = -np.radians(ang); U = np.array([np.cos(yaw), -np.sin(yaw)]); Vv = np.array([np.sin(yaw), np.cos(yaw)])
    P_ = lambda u, v: np.array([cx, cz]) + U * u + Vv * v
    q = P_(-w_ * 0.2, 0)                                                         # 미끄럼틀 탑
    for su in (-1, 1):
        for sv in (-1, 1): m.box((q[0] + su * 1.0, y0, q[1] + sv * 1.0), (0.16, 2.6, 0.16), hexcol("#3f6fb5"))
    m.box((q[0], y0 + 1.5, q[1]), (2.3, 0.14, 2.3), hexcol("#f3c64b")); m.cyl((q[0], q[1]), 1.7, 0.05, y0 + 2.6, y0 + 3.6, hexcol("#e2574c"), seg=4)
    s0 = q + U * 1.15
    for k in range(10):                                                          # 미끄럼판
        a_, b_ = s0 + U * k * 0.38, s0 + U * (k + 1) * 0.38; ya_, yb_ = y0 + 1.55 - k * 0.15, y0 + 1.55 - (k + 1) * 0.15
        m.quad(V3(a_ - Vv * 0.4, ya_), V3(b_ - Vv * 0.4, yb_), V3(b_ + Vv * 0.4, yb_), V3(a_ + Vv * 0.4, ya_), hexcol("#f2b134"))
    for k in range(6): st = q - U * (1.2 + k * 0.32); m.box((st[0], y0 + k * 0.25, st[1]), (0.3, 0.06, 0.8), hexcol("#5aa36a"), yaw=yaw)   # 계단
    g0 = P_(w_ * 0.22, -d_ * 0.18)                                               # 그네: 기둥 A 모양 둘, 가로대, 의자 둘
    for sv in (-1.6, 1.6):
        c_ = g0 + Vv * sv
        for su in (-0.8, 0.8): m.beam(V3(c_ + U * su, y0), V3(c_, y0 + 2.4), 0.1, 0.1, hexcol("#e2574c"))
    m.beam(V3(g0 - Vv * 1.6, y0 + 2.4), V3(g0 + Vv * 1.6, y0 + 2.4), 0.1, 0.1, hexcol("#e2574c"))
    for sv in (-0.7, 0.7):
        c_ = g0 + Vv * sv; m.beam(V3(c_ - Vv * 0.25, y0 + 2.4), V3(c_ - Vv * 0.25, y0 + 0.5), 0.03, 0.03, STEEL); m.beam(V3(c_ + Vv * 0.25, y0 + 2.4), V3(c_ + Vv * 0.25, y0 + 0.5), 0.03, 0.03, STEEL)
        m.box((c_[0], y0 + 0.45, c_[1]), (0.35, 0.05, 0.6), hexcol("#3a3f46"), yaw=yaw)
    sq = P_(w_ * 0.2, d_ * 0.22); m.box((sq[0], y0, sq[1]), (0.3, 0.4, 0.3), hexcol("#3a3f46")); m.box((sq[0], y0 + 0.4, sq[1]), (3.2, 0.1, 0.3), hexcol("#3f8fd2"), yaw=yaw)   # 시소
    for k, col in enumerate(("#f29bb7", "#5aa36a")):                             # 흔들 말
        h_ = P_(-w_ * 0.05 + k * 2.2, d_ * 0.3); m.cyl((h_[0], h_[1]), 0.06, 0.06, y0, y0 + 0.45, STEEL, seg=6); ellipsoid(m, (h_[0], y0 + 0.65, h_[1]), (0.4, 0.22, 0.18), yaw, hexcol(col)); sphere(m, h_[0] + U[0] * 0.4, y0 + 0.9, h_[1] + U[1] * 0.4, 0.15, hexcol(col), seg=8, rings=5)
    DETAIL_CLEAR.append((cx, cz, max(w_, d_) / 2 + 2)); DETAIL_SPOTS["놀이터"] = (float(cx), float(cz))
# 음수대 · 자판기 · 숲속 도서관 · 공공자전거
for e in OSMD.E:
    t = e.get("tags", {}); am = t.get("amenity")
    if e["type"] != "node" or am not in ("drinking_water", "vending_machine", "library", "bicycle_rental"): continue
    q = OSMD.center(e)
    if q is None or not (RX0 < q[0] < RX1 and RZ0 < q[1] < RZ1): continue
    q = _dry(q, 3.5); y = _gy(*q)
    if am == "drinking_water":
        m.cyl((q[0], q[1]), 0.16, 0.13, y, y + 0.85, STEEL, seg=8); m.cyl((q[0], q[1]), 0.3, 0.24, y + 0.85, y + 0.95, STEEL, seg=10); m.cyl((q[0] + 0.12, q[1]), 0.025, 0.025, y + 0.95, y + 1.05, hexcol("#5b6670"), seg=5)
    elif am == "vending_machine":
        m.box((q[0], y, q[1]), (1.0, 1.85, 0.8), hexcol("#c8323c")); m.box((q[0], y + 0.9, q[1] + 0.41), (0.75, 0.75, 0.02), hexcol("#e8eef2")); m.box((q[0], y + 0.15, q[1] + 0.41), (0.6, 0.25, 0.02), hexcol("#2a2d33"))
    elif am == "library":
        def _lib(tm):
            tm.box((0, 0, 0), (4.6, 0.25, 3.6), C["deck"]); tm.box((0, 0.25, -0.2), (4.2, 2.4, 3.0), hexcol("#b98b5e"))
            for k in range(5): tm.box((-1.6 + k * 0.8, 0.5, 1.32), (0.62, 1.6, 0.1), [hexcol(c) for c in ("#e2574c", "#3f8fd2", "#f3c64b", "#5aa36a", "#8a63c9")][k])   # 책꽂이(앞 유리 안)
            tm.box((0, 0.5, 1.37), (3.6, 1.7, 0.04), C["glass"])
            for s_ in (-1, 1): tm.quad(np.array([-2.5, 2.65, s_ * 1.9]), np.array([2.5, 2.65, s_ * 1.9]), np.array([2.5, 3.6, 0]), np.array([-2.5, 3.6, 0]), hexcol("#6b4f3a"))
        _hk.place(m, _lib, q[0], q[1], 0.4, y=y)
    else:
        for k in range(6): bicycle(m, q[0] + k * 0.75, q[1], np.pi / 2, col=hexcol("#2f8f4f"), y=y, basket=True)
        m.box((q[0] - 1.5, y, q[1]), (1.0, 2.0, 0.8), hexcol("#2f8f4f")); m.box((q[0] - 1.5, y + 1.2, q[1] + 0.41), (0.7, 0.5, 0.02), hexcol("#e8eef2"))
    DETAIL_CLEAR.append((q[0], q[1], 3.0))
    if am == "library": DETAIL_SPOTS["숲속 도서관"] = (float(q[0]), float(q[1]))
# 돌탑 (지도: man_made=cairn, 높이 2 m)
for e in OSMD.E:
    t = e.get("tags", {})
    if e["type"] != "way" or t.get("man_made") != "cairn": continue
    c = np.array(OSMD.rings(e)[0])[:-1].mean(0); y = _gy(*c); H_ = float(t.get("height", 2) or 2)
    for k in range(7):
        rr = 1.5 * (1 - k / 7) + 0.25; n_ = max(1, int(6 * (1 - k / 7)))
        for j in range(n_):
            a = j / n_ * 2 * np.pi + k; sphere(m, c[0] + np.cos(a) * rr * 0.7, y + k * H_ / 7 + 0.15, c[1] + np.sin(a) * rr * 0.7, rr * 0.55, mix(hexcol("#9b958b"), hexcol("#c4beb2"), (j * 7 % 5) / 5), seg=6, rings=4, sy=0.6)
    DETAIL_CLEAR.append((c[0], c[1], 4.0)); DETAIL_SPOTS["돌탑"] = (float(c[0]), float(c[1]))
# 수상택시 타는 곳 표지판 (파란 판에 흰 배 그림) — 서쪽 데크 옆, 동쪽은 14) 에서
def taxi_sign(q, yaw, y=0.04):
    t_ = np.array([np.cos(yaw), -np.sin(yaw)])
    for s_ in (-0.75, 0.75): p_ = q + t_ * s_; m.cyl((p_[0], p_[1]), 0.05, 0.05, y, y + 2.5, C["frame"], seg=6)
    m.box((q[0], y + 1.6, q[1]), (1.8, 0.9, 0.08), hexcol("#1f5f8b"), yaw=yaw)
    for u_, v_, w_, h_ in ((0, 1.55, 1.92, 0.06), (0, 2.5, 1.92, 0.06), (-0.93, 1.55, 0.06, 1.01), (0.93, 1.55, 0.06, 1.01)):   # 흰 테두리
        p_ = q + t_ * u_; m.box((p_[0], y + v_, p_[1]), (w_, h_, 0.1), hexcol("#eef0f2"), yaw=yaw)
    for s_ in (-0.75, 0.75): p_ = q + t_ * s_; sphere(m, p_[0], y + 2.52, p_[1], 0.07, C["frame"], seg=8, rings=4)
    for d_ in (-0.05, 0.05):
        n_ = np.array([np.sin(yaw), np.cos(yaw)]) * d_; c_ = q + n_
        m.box((c_[0], y + 1.85, c_[1]), (1.0, 0.16, 0.02), hexcol("#f7f7f2"), yaw=yaw); m.box((c_[0], y + 2.01, c_[1]), (0.5, 0.18, 0.02), hexcol("#f7f7f2"), yaw=yaw)
        for k in range(5): w_ = c_ + t_ * (-0.6 + k * 0.3); m.box((w_[0], y + 1.68, w_[1]), (0.18, 0.04, 0.02), hexcol("#9fd0e8"), yaw=yaw)
taxi_sign(at(ib, HWs[ib] + 2.4) + tb * 9.5, yb)

# ═══ 10) 나무 ═════════════════════════════════════════════════════════════
# 실제 공원처럼: 산책정원(언덕 숲)은 소나무·참나무가 빽빽, 동북쪽 큰길 쪽은 메타세쿼이아 줄, 호수 둘레는 벚나무·버드나무,
# 잔디밭은 드문드문 느티나무. 잔디광장은 비워 둬요. 길·물가·건물·가로등과는 떨어져요.
from glbkit import tree_mark, foliage_on
def _cheap_round(x, z, y0, s=1.0, cols=None):
    cols = cols or [hexcol("#4f8f45"), hexcol("#5e9c4c"), hexcol("#6aa955")]
    h = ER.uniform(4.5, 6.5) * s
    if foliage_on():                                                                       # 걸어 보기: 잎이 달린 나무로(난수는 똑같이 써서 자리는 그대로)
        for k in range(3): ER.uniform(0, 2 * np.pi); ER.uniform(1.4, 2.1); None if k == 0 else ER.uniform(0.7, 1.3)
        tree_mark(m, x, y0, z, h * 1.32, ("zelkova", "plane", "zelkova", "maple")[int(abs(x * 3.1 + z * 1.7)) % 4]); return
    m.cyl((x, z), 0.22 * s, 0.16 * s, y0, y0 + h * 0.55, C["trunk"], seg=5)
    for k in range(3):
        a = ER.uniform(0, 2 * np.pi); r = ER.uniform(1.4, 2.1) * s; d = 0.0 if k == 0 else ER.uniform(0.7, 1.3) * s
        blob(x + np.cos(a) * d, y0 + h * (0.72 + 0.12 * (k == 0)), z + np.sin(a) * d, r, cols[k % len(cols)], seg=5)
def _cheap_pine(x, z, y0, s=1.0):
    h = ER.uniform(6.5, 9.5) * s
    if foliage_on(): tree_mark(m, x, y0, z, h, "pine" if int(abs(x * 2.3 + z)) % 5 else "oldpine"); return
    m.cyl((x, z), 0.2 * s, 0.14 * s, y0, y0 + h * 0.4, hexcol("#7a4f36"), seg=5)
    for k in range(3):
        yb = y0 + h * (0.3 + k * 0.2); rr = (2.0 - k * 0.5) * s
        m.cyl((x, z), rr, 0.05, yb, yb + h * 0.32, shade(C["pine"], 0.1 * k) if k % 2 else hexcol("#3a7a45"), seg=7)
def _metaseq(x, z, y0):
    h = ER.uniform(12, 17)
    if foliage_on(): tree_mark(m, x, y0, z, h * .86, "ginkgot"); return
    m.cyl((x, z), 0.28, 0.12, y0, y0 + h * 0.9, hexcol("#7b4a33"), seg=5)
    m.cyl((x, z), 2.0, 0.6, y0 + h * 0.18, y0 + h * 0.62, hexcol("#5f8f3e"), seg=8)
    m.cyl((x, z), 1.5, 0.05, y0 + h * 0.55, y0 + h * 1.02, hexcol("#6f9f48"), seg=8)
_cheap_round, _cheap_pine, _metaseq = _prop(_cheap_round), _prop(_cheap_pine), _prop(_metaseq); _hk.willow = _prop(_hk.willow)
_far = dist_out(np.isin(CL, [K_LAWN, K_WOOD, K_GARDEN]).astype(np.uint8) == 0, RES) if False else None
_bad = (~np.isin(CL, [K_LAWN, K_WOOD, K_GARDEN])).astype(np.uint8) * 255
_dpath0 = dist_out(np.isin(CL, [K_PATH, K_CYCLE, K_PLAZA]).astype(np.uint8) * 255, RES)
_dbad = dist_out(_bad, RES)
TREE_OK = ((_dbad > 2.2) & (SD > 4.5) & (OPEN_M == 0) & (NEIGH_M == 0)).astype(np.uint8)
for x, z in LAMPS:
    if RX0 < x < RX1 and RZ0 < z < RZ1: cv2.circle(TREE_OK, (int((x - RX0) * RES), int((z - RZ0) * RES)), int(3.5 * RES), 0, -1)
for x, z, _ in EBENCH: cv2.circle(TREE_OK, (int((x - RX0) * RES), int((z - RZ0) * RES)), int(2.0 * RES), 0, -1)
for x, z, r_ in DETAIL_CLEAR:
    if RX0 < x < RX1 and RZ0 < z < RZ1: cv2.circle(TREE_OK, (int((x - RX0) * RES), int((z - RZ0) * RES)), int(r_ * RES), 0, -1)
_zones = [("wood", (TREE_OK > 0) & (WOOD_M > 0), 6.5), ("belt", (TREE_OK > 0) & (BELT_M > 0) & (WOOD_M == 0), 7.0),
          ("shore", (TREE_OK > 0) & (SD < 16) & (BELT_M == 0) & (WOOD_M == 0), 11.0),
          ("lawn", (TREE_OK > 0) & (SD >= 16) & (BELT_M == 0) & (WOOD_M == 0), 17.0)]
ETREES = []
_used = GR.blank()
for name, zm, r in _zones:
    zm = zm & (_used == 0)
    pts = poisson(zm.astype(np.uint8), GR, r, ER)
    for x, z in pts:
        y0 = float(terr(x, z)); ETREES.append((x, z, name))
        cv2.circle(_used, (int((x - RX0) * RES), int((z - RZ0) * RES)), int(r * 0.8 * RES), 255, -1)
        u = ER.random()
        if name == "wood":
            if u < 0.55: _cheap_pine(x, z, y0)
            else: _cheap_round(x, z, y0, ER.uniform(0.9, 1.25))
        elif name == "belt":
            if u < 0.7: _metaseq(x, z, y0)
            else: _cheap_round(x, z, y0)
        elif name == "shore":
            if u < 0.45: wtree(m, x, z, EW, kind="round", leaves=CHERRY, puffs=4, y=y0)
            elif u < 0.65: _hk.willow(m, x, z, ER, h=ER.uniform(6, 8), y0=y0)
            else: wtree(m, x, z, EW, kind="round", puffs=4, y=y0)
        else:
            near_path = GR.sample(_dpath0, [x], [z])[0] < 9
            if u < 0.55: (wtree(m, x, z, EW, kind="round", puffs=5, y=y0) if near_path else _cheap_round(x, z, y0, ER.uniform(1.0, 1.3)))
            elif u < 0.8: _cheap_pine(x, z, y0, 1.1)
            else: wtree(m, x, z, EW, kind="round", leaves=CHERRY, puffs=4, y=y0)
print("east trees", {n: sum(1 for t in ETREES if t[2] == n) for n, _, _ in _zones}, "zone px", {n: int(z_.sum()) for n, z_, _ in _zones})

# ═══ 11) 물가 갈대 (길과 먼 물가 몇 곳) · 꽃밭 · 사슴 정원 · 토끼섬 ═══════════════════
_dpath = dist_out(np.isin(CL, [K_PATH, K_CYCLE, K_PLAZA, K_BLD]).astype(np.uint8) * 255, RES)
_rc = contours((REGION & (SD < SH_W + 0.6)).astype(np.uint8), GR, step=2.2, min_len=20)
_nre = 0
for c in _rc:
    for k, q in enumerate(c):
        if soft_t(q[0], q[1], 3.0) < 0.55 or GR.sample(_dpath, [q[0]], [q[1]])[0] < 4.0 or not REGION[int((q[1] - RZ0) * RES), int((q[0] - RX0) * RES)]: continue
        if GR.sample(CL, [q[0]], [q[1]])[0] not in (K_LAWN, K_WOOD, K_SHORE): continue
        wreeds(m, q[0], q[1], EW, n=5 + int(ER.integers(0, 4)), y=float(terr(*q)) + 0.02, col=hexcol("#c9b46a"), h=ER.uniform(0.9, 1.4)); _nre += 1
print("east reeds", _nre)
# 테라스정원·작은 정원: 낮은 꽃 무리
FLC = [hexcol(c) for c in ("#e2574c", "#f3c64b", "#9a6cc8", "#f29bb7", "#f7f3e8", "#ef8a3c")]
_gp = poisson(((CL == K_GARDEN) & (_dbad > 0.5)).astype(np.uint8), GR, 2.2, ER)
for x, z in _gp:
    y0 = float(terr(x, z)); c = FLC[int(ER.integers(0, len(FLC)))]
    m.cyl((x, z), 0.9, 0.8, y0, y0 + 0.28, hexcol("#5f8f3e"), seg=7); m.cyl((x, z), 0.75, 0.55, y0 + 0.28, y0 + 0.42, c, seg=7)
# 꽃사슴정원: 나무 울타리 + 사슴 + 작은 우리
def gable_hut(x, y0, z, w, d, hw, rise, wall, roof, door=None):
    """박공지붕 작은 나무집 (x 방향 용마루, 앞 = +z): 세로 널 무늬 벽, 처마가 나온 지붕, 박공 세모, 어두운 문 구멍.
    밑에는 돌 받침을 물가 비탈 아래까지 내려 집이 떠 보이지 않게 해요."""
    m.box((x, y0 - 1.2, z), (w + 0.24, 1.26, d + 0.24), hexcol("#b5ae9f"), top=hexcol("#c9c3b6"))
    m.box((x, y0, z), (w, hw, d), wall)
    for k in range(int(w / 0.4)):                                            # 세로 널 줄
        u = -w / 2 + (k + 1) * w / (int(w / 0.4) + 1)
        for sz in (-1, 1): m.box((x + u, y0, z + sz * (d / 2 + 0.005)), (0.03, hw, 0.02), shade(wall, 0.25))
    ov, t = 0.25 * (w / 4) ** 0.5 + 0.08, 0.06 + 0.04 * (w / 4)
    for sz in (-1, 1):                                                       # 지붕 두 쪽 (윗면 + 두께)
        A, B = np.array([x - w / 2 - ov, y0 + hw - 0.05, z + sz * (d / 2 + ov)]), np.array([x + w / 2 + ov, y0 + hw - 0.05, z + sz * (d / 2 + ov)])
        R0, R1 = np.array([x - w / 2 - ov, y0 + hw + rise, z]), np.array([x + w / 2 + ov, y0 + hw + rise, z])
        m.quad(A, B, R1, R0, roof); m.quad(A - [0, t, 0], B - [0, t, 0], B, A, shade(roof, 0.3))
        for e0, e1 in ((A, R0), (B, R1)): m.quad(e0 - [0, t, 0], e1 - [0, t, 0], e1, e0, shade(roof, 0.3))
    for sx in (-1, 1):                                                       # 박공 세모 벽
        m.tri(np.array([x + sx * w / 2, y0 + hw, z - d / 2]), np.array([x + sx * w / 2, y0 + hw, z + d / 2]), np.array([x + sx * w / 2, y0 + hw + rise - 0.03, z]), wall)
    m.beam((x - w / 2 - ov, y0 + hw + rise + 0.02, z), (x + w / 2 + ov, y0 + hw + rise + 0.02, z), 0.1, 0.08, shade(roof, 0.2))   # 용마루
    if door:
        dw, dh = door; m.box((x, y0, z + d / 2 + 0.01), (dw, dh, 0.03), hexcol("#2a2520"))
        m.box((x, y0 + dh, z + d / 2 + 0.02), (dw + 0.12, 0.06, 0.05), shade(wall, 0.35))
DEER_SPOTS = []
for e in _named("꽃사슴정원"):
    r = np.array(OSMD.rings(e)[0]); r = resample(chaikin(r, 1), 2.0)
    for a, b in zip(r, np.roll(r, -1, 0)):
        ya, yb = float(terr(*a)), float(terr(*b))                               # 사진처럼 둥근 통나무 기둥 + 가로대 셋 (나뭇결 빛깔이 조금씩 달라요)
        fc_ = mix(C["fence"], hexcol("#a88660"), DR.uniform(0, 0.4))
        lathe(m, a[0], a[1], [(0.075, ya - 0.05), (0.075, ya + 1.15), (0.06, ya + 1.22), (0.02, ya + 1.25)], fc_, seg=8)
        for yy in (0.3, 0.65, 1.0): m.beam((a[0], ya + yy, a[1]), (b[0], yb + yy, b[1]), 0.06, 0.08, mix(C["fence"], hexcol("#a88660"), DR.uniform(0, 0.4)))
    c = np.array(OSMD.center(e)); DEER_SPOTS.append(c)
if DEER_SPOTS:
    dc_ = DEER_SPOTS[0]
    for k, (dx, dz, a, kw) in enumerate([(-4, -2, 0.4, dict(antlers=True)), (3, 1, 2.6, dict(scale=0.92, graze=True)), (0, -6, 1.4, dict(scale=0.9)),
                                         (6, -4, 4.2, dict(scale=0.62, col=hexcol("#b77a48"))), (-7, 3, 5.0, dict(graze=True)), (8, 5, 0.9, dict(scale=0.95))]):
        q = dc_ + [dx, dz]
        if GR.sample(DIRT_M, [q[0]], [q[1]])[0]: deer_model(m, q[0], float(terr(*q)), q[1], a, **kw)
    q = dc_ + [-10, 6]
    if GR.sample(DIRT_M, [q[0]], [q[1]])[0]:
        y0 = float(terr(*q)); gable_hut(q[0], y0, q[1], 4.0, 3.0, 2.0, 1.0, hexcol("#8a6a4a"), hexcol("#5a4636"), door=(1.6, 1.7))      # 사슴 쉼터 (박공지붕 나무 헛간)
# 토끼섬 (지도의 섬 '토끼섬'): 토끼 여러 마리 + 작은 토끼집
RABBIT_C = None
for e in _named("토끼섬"):
    RABBIT_C = np.array(OSMD.center(e))
if RABBIT_C is not None:
    _ri = 0
    for k in range(40):
        q = RABBIT_C + ER.uniform(-9, 9, 2)
        if GR.sample(CL, [q[0]], [q[1]])[0] not in (K_LAWN, K_WOOD) or GR.sample(SD, [q[0]], [q[1]])[0] < 2.6: continue
        rabbit_model(m, q[0], float(terr(*q)) + 0.01, q[1], ER.uniform(0, 6.28), [C["white"], hexcol("#c9b49a"), hexcol("#8a6a4f"), C["white"]][_ri % 4], scale=1.8)
        _ri += 1
        if _ri >= 8: break
    gable_hut(RABBIT_C[0] + 2, float(terr(*RABBIT_C)), RABBIT_C[1] - 1, 1.6, 1.2, 0.75, 0.45, hexcol("#c79a6a"), hexcol("#9a3d2c"), door=(0.36, 0.4))   # 토끼집
    print("rabbits", _ri)
# 잔디광장: 돗자리 소풍 (사람이 앉아 있어요)
for e in _named("잔디광장"):
    cc = np.array(OSMD.center(e))
    for k in range(7):
        q = cc + ER.uniform(-26, 26, 2)
        if GR.sample(CL, [q[0]], [q[1]])[0] != K_LAWN: continue
        y0 = float(terr(*q)); a = ER.uniform(0, 3.14)
        picnic_mat(q, a, hexcol(["#e76f51", "#2a9d8f", "#f4a261", "#e9c46a", "#457b9d"][k % 5]),
                   [(q[0] - 0.6 * np.cos(a), q[1] + 0.6 * np.sin(a)), (q[0] + 0.6 * np.cos(a), q[1] - 0.6 * np.sin(a))], 3.0, 2.3, y0)   # 깅엄 돗자리 + 소풍 짐
        person(q[0] - 0.6 * np.cos(a), q[1] + 0.6 * np.sin(a), COLS[int(ER.integers(0, 8))], y=y0 + 0.04, sit=True)
        person(q[0] + 0.6 * np.cos(a), q[1] - 0.6 * np.sin(a), COLS[int(ER.integers(0, 8))], y=y0 + 0.04, sit=True)

# ═══ 12) 기억 조각 자리 (진짜 자리로) ══════════════════════════════════════════
_ISL = GR.blank()
for r in ISLETS: GR.fill(_ISL, r)
_NOGO = cv2.dilate(((_ISL > 0) | (DIRT_M > 0) | (CL == K_BLD)).astype(np.uint8) * 255, _ell(2.0)) > 0
_WALKABLE = (np.isin(CL, [K_PATH, K_PLAZA, K_LAWN, K_CYCLE]) & (SD > 2.6) & ~_NOGO).astype(np.uint8)
def near_walk(q, prefer_path=True):
    """q 에 가장 가까운 걸을 수 있는 칸(길 우선)."""
    q = np.asarray(q, float); best = None
    for mask in ([(CL == K_PATH) & (SD > 2.6) & ~_NOGO] if prefer_path else []) + [_WALKABLE > 0]:
        ys, xs = np.nonzero(mask)
        if not len(xs): continue
        X = RX0 + (xs + 0.5) / RES; Z = RZ0 + (ys + 0.5) / RES; d = (X - q[0]) ** 2 + (Z - q[1]) ** 2; k = int(np.argmin(d))
        if best is None or d[k] < best[0] * 0.6: best = (d[k], np.array([X[k], Z[k]]))
    return best[1]
EAST_SPOTS = {}
if RABBIT_C is not None: EAST_SPOTS["rabbit"] = near_walk(RABBIT_C)
if DEER_SPOTS: EAST_SPOTS["deer"] = near_walk(DEER_SPOTS[0])
if "EAST_BOAT" in globals(): EAST_SPOTS["canoe"] = near_walk(np.array(EAST_BOAT[:2]))
for e in _named("잔디광장"): EAST_SPOTS["lawn"] = near_walk(OSMD.center(e), prefer_path=False)
for e in _named("송하정"): EAST_SPOTS["pavilion"] = near_walk(OSMD.center(e))
_hz = np.array([(HANOK_ZONE[0] + HANOK_ZONE[1]) / 2, (HANOK_ZONE[2] + HANOK_ZONE[3]) / 2]); EAST_SPOTS["hanok"] = near_walk(_hz)
for a, b, nm in EBRIDGES:
    if nm == "게일브릿지": EAST_SPOTS["gale"] = (a + b) / 2
print("east spots", {k: [round(float(v[0]), 1), round(float(v[1]), 1)] for k, v in EAST_SPOTS.items()})

# ═══ 13) 둘레 도시 (걸어 보기 배경, 따로 저장: central-park-city.glb) ═══════════════════════
# 지도 속 진짜 건물 자리·높이(height, building:levels)로 아파트·빌딩을 세우고, 큰길·인도·건널목을 깔아요.
# 걷는 땅(공원 모형)에는 넣지 않아요 — 공원 밖은 보기만 해요. 창문 무늬는 걸어 보기 셰이더가 그려요.
from glbkit import Mesh as _Mesh, tree_mark, foliage_on
MC = _Mesh()
CX0, CZ0, CX1, CZ1 = -560.0, -1200.0, 1890.0, 660.0
CR = Raster(CX0, CZ0, CX1, CZ1, 1.0)
_P = np.array(m.p, float); _I = np.array(m.i, int).reshape(-1, 3); _T = _P[_I]
_n = np.cross(_T[:, 1] - _T[:, 0], _T[:, 2] - _T[:, 0]); _L = np.linalg.norm(_n, axis=1); _yc = _T[:, :, 1].mean(1)
_sel = (_L > 1e-9) & (np.abs(_n[:, 1]) > 0.8 * np.maximum(_L, 1e-9)) & (_yc > -1.3) & (_yc < 0.2)
COVER = CR.blank()
for t in _T[_sel]: CR.fill(COVER, t[:, [0, 2]])
COVER = cv2.morphologyEx(COVER, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
del _P, _I, _T, _n, _L, _yc, _sel
CITY_IN = cv2.erode(COVER, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))      # 도시 땅은 공원 땅 밑으로 1 m 들어가요
ROAD_W = {"motorway": 26, "trunk": 26, "primary": 24, "secondary": 22, "tertiary": 15, "unclassified": 9, "residential": 10, "service": 6, "living_street": 7,
          "primary_link": 8, "secondary_link": 8, "tertiary_link": 7, "trunk_link": 8}
ROAD_M, SIDE_M, GRASS_M, CWAT_M, BLOCK_M = CR.blank(), CR.blank(), CR.blank(), CR.blank(), CR.blank()
CROADS, CROSS = [], []
for e in OSMD.E:
    t = e.get("tags", {})
    if e["type"] == "way" and t.get("highway") in ROAD_W and t.get("area") != "yes":
        pts = OSMD.rings(e)[0]
        if len(pts) < 2: continue
        try: w = float(t["lanes"]) * 3.3 + 1.5 if "lanes" in t else ROAD_W[t["highway"]]
        except ValueError: w = ROAD_W[t["highway"]]
        w = min(w, 34.0); CR.stroke(ROAD_M, pts, w); CROADS.append((np.array(pts), w, t))
    elif e["type"] == "way" and t.get("footway") == "sidewalk": CR.stroke(SIDE_M, OSMD.rings(e)[0], 3.0)
    elif e["type"] == "way" and t.get("footway") == "crossing": CROSS.append(np.array(OSMD.rings(e)[0]))
    if t.get("landuse") in ("grass", "meadow", "greenfield", "village_green") or t.get("leisure") in ("park", "garden", "pitch", "playground") or t.get("natural") in ("grassland", "wood", "scrub"):
        for r in OSMD.rings(e, "outer"): CR.fill(GRASS_M, r)
    if t.get("landuse") in ("residential", "commercial", "retail", "education", "construction"):
        for r in OSMD.rings(e, "outer"): CR.fill(BLOCK_M, r)
    if t.get("natural") == "water" and e["id"] != 18142289:
        for r in OSMD.rings(e, "outer"): CR.fill(CWAT_M, r)
C_ROAD, C_SIDE, C_BLOCK, C_GRASS, C_WATER = 1, 2, 3, 4, 5
CCL = CR.blank(); CCL[:] = C_SIDE
CCL[BLOCK_M > 0] = C_BLOCK; CCL[GRASS_M > 0] = C_GRASS; CCL[CWAT_M > 0] = C_WATER; CCL[SIDE_M > 0] = C_SIDE; CCL[ROAD_M > 0] = C_ROAD
CCL[CITY_IN > 0] = 0
_dcov = dist_out(COVER, 1.0)
CCL[_dcov > 650] = 0                                                                    # 공원에서 650 m 밖은 들판·먼 빌딩 숲(걸어 보기 배경)이 맡아요
_cp = []
for k in (C_ROAD, C_BLOCK, C_GRASS, C_WATER):
    for c in contours((CCL == k).astype(np.uint8), CR, step=4.0, min_len=10, smooth=1): _cp.append(c)
for c in contours((CCL > 0).astype(np.uint8), CR, step=3.0, min_len=10, smooth=1): _cp.append(c)
_ce = cv2.morphologyEx(CCL, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
_cde = dist_out(_ce.astype(np.uint8) * 255, 1.0)
_cp.append(grid_points((CCL > 0).astype(np.uint8), CR, 20.0, _cde, 4.0, seed=9))
CV, CT, CK = triangulate(np.vstack(_cp), CR, CCL, keep=[1, 2, 3, 4, 5]); del _cp
ROAD_A, ROAD_B = hexcol("#5b5f66"), hexcol("#666a71"); SIDE_A, SIDE_B = hexcol("#c9c3b6"), hexcol("#bdb6a8")
BLK_A, BLK_B = hexcol("#cfc9bc"), hexcol("#c2bbad"); CG_A, CG_B = hexcol("#7da657"), hexcol("#8db462")
for t, k in zip(CT, CK):
    base = len(MC.p)
    for v in t:
        x, z = CV[v]
        col = {C_ROAD: (ROAD_A, ROAD_B, 2.0), C_SIDE: (SIDE_A, SIDE_B, 1.0), C_BLOCK: (BLK_A, BLK_B, 2.0), C_GRASS: (CG_A, CG_B, 1.5), C_WATER: (C["water"], C["shallow"], 3.0)}[k]
        MC.p.append(np.array([x, -0.28 if k == C_WATER else (-0.05 if k == C_ROAD else -0.03), z])); MC.c.append(mix(col[0], col[1], soft_t(x, z, col[2])))
    MC.i += [base, base + 1, base + 2]
print("city ground tris", len(CT))
# 차선: 넓은 길 가운데 흰 점선 (공원 둘레 300 m 안만)
for pts, w, t in CROADS:
    if w < 9: continue
    for q, t_, n_ in _walk_poly(pts, 7.0):
        if not (CX0 < q[0] < CX1 and CZ0 < q[1] < CZ1) or CR.sample(_dcov, [q[0]], [q[1]])[0] > 300 or CR.sample(CITY_IN, [q[0]], [q[1]])[0]: continue
        for off in ([0.0] if w < 16 else [-w / 4, 0.0, w / 4]):
            c0 = q + n_ * off; a, b = c0 - t_ * 1.6, c0 + t_ * 1.6; s0 = n_ * (0.09 if off else 0.12)
            MC.quad(V3(a - s0, -0.04), V3(b - s0, -0.04), V3(b + s0, -0.04), V3(a + s0, -0.04), hexcol("#f2f0e8") if off else hexcol("#f2c94c"))
for pts in CROSS:                                                                        # 건널목 줄무늬
    if len(pts) < 2: continue
    a, b = pts[0], pts[-1]; L_ = np.linalg.norm(b - a)
    if L_ < 3 or CR.sample(_dcov, [a[0]], [a[1]])[0] > 300: continue
    t_ = (b - a) / L_; n_ = np.array([-t_[1], t_[0]])
    for s_ in np.arange(0.5, L_ - 0.4, 1.0):
        c0 = a + t_ * s_; p0, p1 = c0 - t_ * 0.25, c0 + t_ * 0.25
        MC.quad(V3(p0 - n_ * 1.6, -0.035), V3(p1 - n_ * 1.6, -0.035), V3(p1 + n_ * 1.6, -0.035), V3(p0 + n_ * 1.6, -0.035), hexcol("#f2f0e8"))
# 건물
APT = [hexcol(c) for c in ("#ece7dd", "#e2ddd2", "#dcd8cf", "#e9e1d0", "#d6dbe0", "#e4e6e8")]
GLASSY = [hexcol(c) for c in ("#a9bccb", "#97adbf", "#b8c6d0", "#8fa6b8")]
WARM = [hexcol(c) for c in ("#d8cfc0", "#cbbfae", "#e0d6c6")]
def _bheight(t):
    for key in ("height", "building:height"):
        v = str(t.get(key, "")).split()[0] if t.get(key) else ""
        try:
            if v: return float(v)
        except ValueError: pass
    try:
        if t.get("building:levels"): return float(t["building:levels"]) * 3.1 + 1.0
    except ValueError: pass
    return {"apartments": 72.0, "commercial": 22.0, "office": 40.0, "hotel": 55.0, "school": 15.0, "kindergarten": 8.0, "retail": 10.0, "public": 14.0,
            "hospital": 30.0, "industrial": 12.0, "house": 7.0, "construction": 30.0}.get(t.get("building"), 12.0)
_nb = 0
def _bld(ring, t):
    global _nb
    ring = [tuple(q) for q in ring]
    if len(ring) > 3 and np.hypot(ring[0][0] - ring[-1][0], ring[0][1] - ring[-1][1]) < 0.01: ring = ring[:-1]
    if len(ring) < 3: return
    h = _bheight(t); typ = t.get("building")
    pal = APT if typ in ("apartments", "residential", "house") else GLASSY if typ in ("office", "commercial") and h > 25 else WARM
    col = pal[int(abs(hash(str(ring[0]))) % len(pal))]; roof = shade(col, 0.18)
    y0 = -0.05
    for a, b in zip(ring, ring[1:] + ring[:1]):
        MC.quad(np.array([a[0], y0, a[1]]), np.array([b[0], y0, b[1]]), np.array([b[0], h, b[1]]), np.array([a[0], h, a[1]]), col)
    for i0, i1, i2 in cp_osm.earclip(ring):
        MC.tri(np.array([ring[i0][0], h, ring[i0][1]]), np.array([ring[i1][0], h, ring[i1][1]]), np.array([ring[i2][0], h, ring[i2][1]]), roof)
    if h > 30:                                                                              # 옥상 기계실
        c = np.mean(np.array(ring), 0); MC.box((c[0], h, c[1]), (6.0, 3.0, 5.0), shade(col, 0.1))
    _nb += 1
_neigh_names = set(NEIGHBOR_NAMES)
PARK_C = CR.blank()                                                          # 공원 경계 (공원 안 작은 건물은 키를 낮게)
for r in OSMD.rings(OSMD.by_id[("relation", 8520267)], "outer"): CR.fill(PARK_C, r)
for e in OSMD.E:
    t = e.get("tags", {})
    if "building" not in t or t.get("name") in _neigh_names: continue
    if e["id"] in EBLD_IDS: continue                                             # 공원 안 건물(한옥 호텔·쉼터·안내소)은 공원 모형이 세웠어요 — 큰 것만 아래 CITY_BLD 로
    rr = OSMD.rings(e, "outer") if e["type"] == "relation" else OSMD.rings(e)
    for r in rr:
        c = np.mean(np.array(r), 0)
        if not (CX0 < c[0] < CX1 and CZ0 < c[1] < CZ1): continue
        if CR.sample(COVER, [c[0]], [c[1]])[0] or CR.sample(_dcov, [c[0]], [c[1]])[0] > 700: continue      # 공원 안 낮은 건물은 공원 모형이 이미 세웠어요
        if CR.sample(PARK_C, [c[0]], [c[1]])[0] and not any(k in t for k in ("height", "building:height", "building:levels")):
            t = dict(t, height="4.5")                                          # 공원 안 정자·매점 같은 건물: 높이가 안 적혀 있으면 단층으로 (12 m 탑처럼 솟지 않게)
        _bld(r, t)
for r, t, nm in CITY_BLD: _bld(r.tolist(), t)
print("city buildings", _nb)
# 공원을 가로지르는 큰길(호수1교 등): 공원 모형 안에서는 아스팔트 띠. 물을 건너는 길은 진짜처럼 다리가 돼요 —
# 물가 양쪽 산책로까지는 판이 높이 떠서(밑으로 산책로·수상택시가 지나가요), 그 바깥은 흙을 쌓은 비탈이 공원 밖 큰길까지 이어져
# 길 높이에서 끊김 없이 만나요(이어지는 지도 길을 따라 비탈을 늘여요).
RB_H, RB_SLAB, RB_OPEN, RB_E, RB_G = 4.0, 0.4, 6.6, 0.15, 0.07              # 판 윗면 높이, 판 두께, 물가에서 이만큼까지 밑이 뚫림, 비탈 끝 부드럽게, 비탈 기울기
RB_YC = -0.03                                                                # 공원 밖 큰길(-0.05) 바로 위: 비탈 끝이 길에 겹쳐 내려앉아요
def _bank(q):
    """물가에서 잰 거리 (물 위 < 0). 서쪽 수로는 수로 중심선으로, 동쪽 호수는 지도 물선으로."""
    if q[0] > PX.max() and RX0 < q[0] < RX1 and RZ0 < q[1] < RZ1: return float(GR.sample(SD, [q[0]], [q[1]])[0])
    return float(np.min(np.hypot(PX - q[0], PZ - q[1]) - HWs))
def _ease(u, e=RB_E):
    u = float(np.clip(u, 0, 1)); v = 1.0 / (1 - e)
    if u < e: return v * u * u / (2 * e)
    if u > 1 - e: return 1 - v * (1 - u) ** 2 / (2 * e)
    return v * (e / 2 + u - e)
_MAJOR = ("secondary", "tertiary", "primary")
def _plen(P_): return float(np.sum(np.linalg.norm(np.diff(P_, axis=0), axis=1)))
def _follow(end, prev, used, need=80.0):
    """다리 끝에서 같은 쪽으로 이어지는 큰길들 (멀어지는 차례로)."""
    out, L_ = [], 0.0
    while L_ < need:
        nxt = None
        for j, (P2, w2, t2) in enumerate(CROADS):
            if j in used or t2.get("highway") not in _MAJOR: continue
            for Q in (P2, P2[::-1]):
                if np.hypot(*(Q[0] - end)) < 0.5:
                    d0 = (end - prev) / np.linalg.norm(end - prev); d1 = (Q[1] - Q[0]) / max(np.linalg.norm(Q[1] - Q[0]), 1e-6)
                    if d0 @ d1 > 0.8: nxt = (j, Q, w2)
        if nxt is None: break
        j, Q, w2 = nxt; used.add(j); out.append((Q, w2)); L_ += _plen(Q); prev, end = Q[-2], Q[-1]
    return out
RB_DECKS = []                                                                 # (중심점들, 반폭) — 가로수를 비켜 심을 때 써요
def _crosses(Pb, t):
    """물을 건너는 다리 길인가 (공원 땅 위에서 물 위를 지나요)."""
    if t.get("bridge") != "yes" or t.get("highway") not in _MAJOR: return False
    cb = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pb, axis=0), axis=1))])
    for s_ in np.arange(0.5, cb[-1], 1.0):
        q = np.array([np.interp(s_, cb, Pb[:, 0]), np.interp(s_, cb, Pb[:, 1])])
        if CR.sample(COVER, [q[0]], [q[1]])[0] and _bank(q) < 0: return True
    return False
_chain_used = set()                                                          # 다리 비탈이 이어 덮는 길 (따로 납작하게 깔지 않아요)
for bi, (pts, w, t) in enumerate(CROADS):
    Pb = np.asarray(pts, float)
    if len(Pb) < 2 or not _crosses(Pb, t): continue
    u_ = {bi}; _follow(Pb[0], Pb[1], u_); _follow(Pb[-1], Pb[-2], u_); _chain_used |= (u_ - {bi})
RB_UNDER, RB_FASCIA, RB_PIER = hexcol("#8f8c86"), hexcol("#c9c4ba"), hexcol("#bcb7ad")
for bi, (pts, w, t) in enumerate(CROADS):
    if t.get("highway") not in _MAJOR or bi in _chain_used: continue
    Pb = np.asarray(pts, float)
    # 길이 공원 땅을 지나나 · 물을 건너나 (다리인 길만 늘여 이어요)
    cum_b = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pb, axis=0), axis=1))])
    if cum_b[-1] < 1.0: continue
    _mb = [np.array([np.interp(s_, cum_b, Pb[:, 0]), np.interp(s_, cum_b, Pb[:, 1])]) for s_ in np.arange(0.5, cum_b[-1], 1.0)]
    if not any(CR.sample(COVER, [q[0]], [q[1]])[0] for q in _mb): continue
    crosses = _crosses(Pb, t)
    parts = [(Pb, w)]
    if crosses:
        used = {bi}
        before = _follow(Pb[0], Pb[1], used); after = _follow(Pb[-1], Pb[-2], used)
        parts = [(Q[::-1], w2) for Q, w2 in reversed(before)] + [(Pb, w)] + after
    V, WS = [parts[0][0][0]], []
    for Q, w2 in parts:
        for q in Q[1:]: V.append(q); WS.append(w2)
    P_ = np.array(V); WS = np.array(WS); cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))])
    def _pos(s_):
        k = int(np.clip(np.searchsorted(cum, s_) - 1, 0, len(P_) - 2)); d = P_[k + 1] - P_[k]; L_ = max(np.linalg.norm(d), 1e-6)
        return P_[k] + d * ((s_ - cum[k]) / L_), d / L_, WS[k]
    def _nrm(s_):
        t_ = _pos(s_)[1]; return np.array([-t_[1], t_[0]])
    ss = np.arange(0.0, cum[-1] - 0.5, 1.0); n_s = len(ss)
    mids = [_pos(s_ + 0.5)[0] for s_ in ss]
    cov = np.array([bool(CR.sample(COVER, [q[0]], [q[1]])[0]) for q in mids])
    t0 = t1 = -1; yprof = lambda s_: 0.09; draw = cov.copy()
    if crosses:
        bank = np.array([_bank(q) if c else 99.0 for q, c in zip(mids, cov)])
        bank_w = np.array([min(_bank(q + _nrm(s_ + 0.5) * _pos(s_ + 0.5)[2] / 2), _bank(q - _nrm(s_ + 0.5) * _pos(s_ + 0.5)[2] / 2), b_) if c else 99.0
                           for q, s_, b_, c in zip(mids, ss, bank, cov)])            # 길이 비스듬히 건너도 판 밑 어디서나 산책로가 뚫리게
        top = [k for k in range(n_s) if bank_w[k] < RB_OPEN]; t0, t1 = min(top), max(top)
        s_t0, s_t1 = ss[t0], ss[t1] + 1.0
        Lr = (RB_H - RB_YC) / RB_G
        s_r0, s_r1 = max(1.0, s_t0 - Lr), min(cum[-1] - 1.0, s_t1 + Lr)
        def yprof(s_, s_r0=s_r0, s_r1=s_r1, s_t0=s_t0, s_t1=s_t1):
            if s_ <= s_t0: return RB_YC + (RB_H - RB_YC) * _ease((s_ - s_r0) / (s_t0 - s_r0))
            if s_ >= s_t1: return RB_YC + (RB_H - RB_YC) * _ease((s_r1 - s_) / (s_r1 - s_t1))
            return RB_H
        draw = np.array([(s_r0 <= s_ + 0.5 <= s_r1) for s_ in ss])
        print("road bridge", t.get("name", ""), "len", round(cum[-1], 1), "open", round(s_t0, 1), round(s_t1, 1), "ramps", round(s_t0 - s_r0, 1), round(s_r1 - s_t1, 1),
              "avg grade %", round(100 * (RB_H - RB_YC) / min(s_t0 - s_r0, s_r1 - s_t1), 1))
    for k in range(n_s):
        if not draw[k]: continue
        (p0, t_, wk), (p1, _, _) = _pos(ss[k]), _pos(ss[k] + 1.0 + 0.02); n_ = np.array([-t_[1], t_[0]])
        y0, y1 = yprof(ss[k]), yprof(ss[k] + 1.0)
        if cov[k]: y0, y1 = max(y0, 0.09), max(y1, 0.09)
        m.quad(V3(p0 - n_ * wk / 2, y0), V3(p1 - n_ * wk / 2, y1), V3(p1 + n_ * wk / 2, y1), V3(p0 + n_ * wk / 2, y0), mix(ROAD_A, ROAD_B, soft_t(mids[k][0], mids[k][1], 2.0)))
        if wk >= 9 and (ss[k] % 7.0) < 3.0:                                   # 차선 (도시 길과 같은 점선)
            for off in ([0.0] if wk < 16 else [-wk / 4, 0.0, wk / 4]):
                hw_ = 0.09 if off else 0.12; c0, c1 = p0 + n_ * off, p1 + n_ * off
                m.quad(V3(c0 - n_ * hw_, y0 + 0.012), V3(c1 - n_ * hw_, y1 + 0.012), V3(c1 + n_ * hw_, y1 + 0.012), V3(c0 + n_ * hw_, y0 + 0.012), hexcol("#f2f0e8") if off else hexcol("#f2c94c"))
        if t0 < 0: continue
        RB_DECKS.append((mids[k], wk / 2))
        open_ = t0 <= k <= t1
        if open_:
            m.quad(V3(p0 - n_ * wk / 2, y0 - RB_SLAB), V3(p1 - n_ * wk / 2, y1 - RB_SLAB), V3(p1 + n_ * wk / 2, y1 - RB_SLAB), V3(p0 + n_ * wk / 2, y0 - RB_SLAB), RB_UNDER)
        for sd_ in (-1, 1):
            e0, e1 = p0 + n_ * sd_ * wk / 2, p1 + n_ * sd_ * wk / 2
            if open_: m.quad(V3(e0, y0), V3(e1, y1), V3(e1, y1 - RB_SLAB), V3(e0, y0 - RB_SLAB), RB_FASCIA)
            elif max(y0, y1) > 0.0: m.quad(V3(e0, y0), V3(e1, y1), V3(e1, -0.15), V3(e0, -0.15), mix(C["stone"], C["stone2"], soft_t(e0[0], e0[1], 1.5)))
            if max(y0, y1) > 0.5:
                m.beam(V3(e0, y0 + 1.05), V3(e1, y1 + 1.05), 0.1, 0.1, C["frame"])
                if k % 2 == 0: m.beam(V3(e0, y0), V3(e0, y0 + 1.05), 0.08, 0.08, C["frame"])
    if t0 < 0: continue
    for s_ in (ss[t0], ss[t1] + 1.0):                                         # 다리 밑 양쪽 끝: 흙 쌓은 비탈을 막는 벽
        q, t_, wk = _pos(s_); n_ = np.array([-t_[1], t_[0]]); L_, R_ = q - n_ * wk / 2, q + n_ * wk / 2
        m.quad(V3(L_, -0.4), V3(R_, -0.4), V3(R_, RB_H - RB_SLAB), V3(L_, RB_H - RB_SLAB), RB_PIER)
    wt = _pos((ss[t0] + ss[t1]) / 2)[2]
    for off in np.arange(-wt / 2 + 1.6, wt / 2 - 1.5, 4.8):                       # 물가 갓돌 위 기둥 (기둥마다 제 자리의 물가에: 물·산책로는 비켜서)
        bk = [_bank(_pos(s_)[0] + _nrm(s_) * off) for s_ in np.arange(ss[t0], ss[t1] + 1.01, 0.5)]
        for j in range(len(bk) - 1):
            if (bk[j] - 1.7) * (bk[j + 1] - 1.7) > 0: continue
            s_ = ss[t0] + 0.5 * (j + (1.7 - bk[j]) / (bk[j + 1] - bk[j])); c_ = _pos(s_)[0] + _nrm(s_) * off
            m.cyl((c_[0], c_[1]), 0.5, 0.5, -0.4, RB_H - RB_SLAB, RB_PIER, seg=12)
RB_C = np.array([c for c, _ in RB_DECKS]).reshape(-1, 2); RB_R = np.array([r for _, r in RB_DECKS])
# 가로수: 공원 둘레 150 m 안 큰길 양옆
_ntree = 0
for pts, w, t in CROADS:
    if w < 8: continue
    for q, t_, n_ in _walk_poly(pts, 13.0):
        for s_ in (-1, 1):
            p_ = q + n_ * s_ * (w / 2 + 1.6)
            if not (CX0 < p_[0] < CX1 and CZ0 < p_[1] < CZ1) or CR.sample(_dcov, [p_[0]], [p_[1]])[0] > 150: continue
            if CR.sample(CCL, [p_[0]], [p_[1]])[0] in (0, C_ROAD, C_WATER): continue
            if len(RB_C) and np.any(np.hypot(RB_C[:, 0] - p_[0], RB_C[:, 1] - p_[1]) < RB_R + 3.5): continue     # 다리 비탈 옆은 비워요
            x, z = p_
            if foliage_on(): tree_mark(MC, x, -0.05, z, 6.2 + (abs(x * 3.7 + z * 1.9) % 2.4), ("zelkova", "ginkgo", "plane", "zelkova")[_ntree % 4], post=False); _ntree += 1; continue      # 걸어 보기: 잎이 달린 나무 자리만 적어요
            MC.cyl((x, z), 0.2, 0.15, -0.05, 2.6, C["trunk"], seg=5)
            g = [hexcol("#4f8f45"), hexcol("#5e9c4c")]
            for k_ in range(2):
                r_ = 1.6 - 0.3 * k_; yy = 3.4 + 1.1 * k_
                for j in range(4):
                    pass
                MC.cyl((x, z), r_ * 0.6, r_, yy - 1.0, yy, g[k_], seg=6); MC.cyl((x, z), r_, r_ * 0.4, yy, yy + 1.1, g[k_], seg=6)
            _ntree += 1
if foliage_on():                                                                          # 걸어 보기: 아파트 단지·빈 터·잔디에도 나무를 심어요 (건물·길에서 떨어진 자리)
    BLD_M = CR.blank()
    for e in OSMD.E:
        if "building" in e.get("tags", {}):
            for r in (OSMD.rings(e, "outer") if e["type"] == "relation" else OSMD.rings(e)): CR.fill(BLD_M, r)
    _dbl, _drd, _rg = dist_out(BLD_M, 1.0), dist_out(ROAD_M, 1.0), np.random.default_rng(404); _put = {}; _nb2 = 0
    for _ in range(16000):
        x, z = _rg.uniform(CX0 + 5, CX1 - 5), _rg.uniform(CZ0 + 5, CZ1 - 5); S1 = lambda M: CR.sample(M, [x], [z])[0]; k_, d_ = S1(CCL), S1(_dcov)
        if k_ not in (C_SIDE, C_BLOCK, C_GRASS) or d_ > 260 or d_ < 3 or S1(_dbl) < 4.5 or S1(_drd) < 3.2: continue
        if len(RB_C) and np.any(np.hypot(RB_C[:, 0] - x, RB_C[:, 1] - z) < RB_R + 3.5): continue
        g_ = (int(x // 8), int(z // 8)); gap = 6.5 if k_ == C_GRASS else 9.5
        if any((x - a) ** 2 + (z - b) ** 2 < gap * gap for i in range(-2, 3) for j in range(-2, 3) for a, b in _put.get((g_[0] + i, g_[1] + j), [])): continue
        _put.setdefault(g_, []).append((x, z)); tree_mark(MC, x, -0.05, z, _rg.uniform(4.8, 8.6), ("zelkova", "pine", "cherry", "plane", "oldpine", "maple")[int(_rg.integers(0, 6))], post=False); _nb2 += 1
        if _nb2 >= 900: break
    print("city block trees", _nb2)
print("city trees", _ntree)
# ═══ 14) 움직이는 것들 (동쪽) ════════════════════════════════════════════════
import heapq
# 수상택시 길: 웨스트보트하우스 → 서쪽 수로 가운데 → 호수 가운데(물가에서 가장 먼 줄, 토끼섬을 돌아) → 이스트보트하우스 앞에서 돌아 → 반대쪽 차선으로 되돌아와요
_lw = cv2.resize((WATER_M > 0).astype(np.uint8), (GR.W // 4, GR.H // 4), interpolation=cv2.INTER_NEAREST)   # 1 칸 = 1 m
_lw[:, : int(430 - RX0)] = 0
_D = cv2.distanceTransform(_lw, cv2.DIST_L2, 5)
def _lake_path(a, b):
    H_, W_ = _D.shape; ai = (int(a[1] - RZ0), int(a[0] - RX0)); bi = (int(b[1] - RZ0), int(b[0] - RX0))
    dist = np.full(_D.shape, np.inf); prev = -np.ones(_D.shape, np.int64); dist[ai] = 0; pq = [(0.0, ai)]
    while pq:
        d0, (j, i) = heapq.heappop(pq)
        if (j, i) == bi: break
        if d0 > dist[j, i]: continue
        for dj, di, c in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            nj, ni = j + dj, i + di
            if not (0 <= nj < H_ and 0 <= ni < W_) or _D[nj, ni] < 3.0: continue
            nd = d0 + c * (1.0 + 60.0 / (_D[nj, ni] + 1.0) ** 1.5)
            if nd < dist[nj, ni]: dist[nj, ni] = nd; prev[nj, ni] = j * W_ + i; heapq.heappush(pq, (nd, (nj, ni)))
    out = []; k = bi[0] * W_ + bi[1]
    while k >= 0: j, i = divmod(int(k), W_); out.append((RX0 + i + 0.5, RZ0 + j + 0.5)); k = prev[j, i] if (j, i) != ai else -1
    return np.array(out[::-1])
_eb = np.array(EAST_BOAT[:2]) if "EAST_BOAT" in globals() else np.array([1150.0, 380.0])
_wy, _wx = np.nonzero(_D > 7); _k = np.argmin((RX0 + _wx - _eb[0]) ** 2 + (RZ0 + _wy - _eb[1]) ** 2); LAKE_END = np.array([RX0 + _wx[_k] + 0.5, RZ0 + _wy[_k] + 0.5])
_lp = _lake_path((PX[-1], PZ[-1]), LAKE_END)
_lp = resample(chaikin(_lp[::3], 3, closed=False), 4.0, closed=False)
_ib0 = near(-14)
CENTER = np.vstack([np.stack([PX[_ib0:], PZ[_ib0:]], 1), _lp[1:]])
CENTER = resample(chaikin(CENTER, 2, closed=False), 4.0, closed=False)
def _lane(P_, side):
    T_ = np.gradient(P_, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)
    out = []
    for q, n_ in zip(P_, N_):
        off = 5.0
        while off > 1.0:
            p_ = q + n_ * side * off
            if GR.sample(SD, [p_[0]], [p_[1]])[0] < -4.0 if RX0 < p_[0] < RX1 else True: break
            off -= 0.5
        out.append(q + n_ * side * off)
    return np.array(out), T_
_go, _Tg = _lane(CENTER, -1.0)
_back, _ = _lane(CENTER[::-1], -1.0)
def _uturn(p0, p1, c):
    a0 = np.arctan2(p0[1] - c[1], p0[0] - c[0]); a1 = np.arctan2(p1[1] - c[1], p1[0] - c[0]); r = np.hypot(*(p0 - c))
    da = (a1 - a0) % (2 * np.pi)
    if da > np.pi: da -= 2 * np.pi
    return np.array([c + r * np.array([np.cos(a0 + da * u), np.sin(a0 + da * u)]) for u in np.linspace(0.1, 0.9, 7)])
TAXI_ROUTE = np.vstack([_go, _uturn(_go[-1], _back[0], CENTER[-1]), _back, _uturn(_back[-1], _go[0], CENTER[0])])
TAXI_ROUTE = [[round(float(x), 2), round(float(z), 2)] for x, z in TAXI_ROUTE]
print("taxi route points", len(TAXI_ROUTE), "length", round(float(np.sum(np.linalg.norm(np.diff(np.array(TAXI_ROUTE), axis=0), axis=1))), 0))

# 보행교 판: 수상택시가 밑으로 지나는 자리는 지붕·안테나(물 위 약 2.6 m)보다 높게 솟아요
TAXI_CLR = 2.2                                                               # 다리 판 밑면이 땅(0)보다 이만큼 위 (물보다 2.95 m)
def _bridge_rise(a, b):
    """수상택시가 밑으로 지나는 자리(배 폭 포함)는 평평한 마루 안에 들도록 비탈 비율을 정하고, 마루 높이를 맞춰요."""
    d = b - a; L_ = float(np.linalg.norm(d)); ya, yb = float(terr(*a)), float(terr(*b))
    R_ = np.array(TAXI_ROUTE); hits = []
    for p0, p1 in zip(R_[:-1], R_[1:]):
        M_ = np.array([[d[0], -(p1 - p0)[0]], [d[1], -(p1 - p0)[1]]])
        if abs(np.linalg.det(M_)) < 1e-9: continue
        u, v = np.linalg.solve(M_, p0 - a)
        if 0 <= u <= 1 and 0 <= v <= 1: hits.append(float(u))
    if not hits: return min(2.2, 0.8 + L_ * 0.03), 0.4, 0.4, []
    m_ = 1.6 / L_ + 0.03
    aL = float(np.clip(min(hits) - m_, 0.18, 0.45)); aR = float(np.clip(1 - max(hits) - m_, 0.18, 0.45)); need = 1.0
    for u in hits:
        for du in np.linspace(-1.6 / L_, 1.6 / L_, 7):                       # 배 폭만큼 양옆도
            uu = float(np.clip(u + du, 0.02, 0.98)); p_, cr = _bprof(uu, aL, aR)
            if p_ > 0.05: need = max(need, (TAXI_CLR + BR_COP - 0.06 - cr - (ya + (yb - ya) * uu)) / p_)
    return min(need, 5.0), aL, aR, [round(h, 2) for h in hits]
for a, b, nm in EBRIDGES:
    r_, aL, aR, h_ = _bridge_rise(a, b); arch_bridge(a, b, w=3.4 if nm else 2.4, rise=r_, aL=aL, aR=aR)
    L_ = float(np.linalg.norm(b - a))
    print("east bridge", nm or "-", "len", round(L_, 1), "rise", round(r_, 2), "ramps m", round(aL * L_, 1), round(aR * L_, 1), "taxi at u", h_)

# 이스트보트하우스 선착장: 물 위 데크 + 묶어 둔 카약·카누·투명 카약
if "EAST_BOAT" in globals():
    _c = np.array(EAST_BOAT[:2]); _wq = LAKE_END; _dir = (_wq - _c) / np.linalg.norm(_wq - _c); _nrm = np.array([-_dir[1], _dir[0]])
    s_ = 0.0
    while GR.sample(SD, [(_c + _dir * s_)[0]], [(_c + _dir * s_)[1]])[0] > -0.5 and s_ < 80: s_ += 0.5
    _dk = _c + _dir * (s_ + 3.0); _dy = -np.arctan2(_dir[1], _dir[0])
    _ts = _c + _dir * max(s_ - 2.5, 0.0) + _nrm * 8.0; taxi_sign(_ts, _dy + np.pi / 2, y=float(terr(*_ts)))      # 수상택시 타는 곳 표지판
    m.box((_dk[0], -0.1, _dk[1]), (9.0, 0.2, 14.0), shade(C["deck2"], 0.35), yaw=_dy)                     # 널빤지 밑 (틈으로 보여요)
    _DP = lambda u, v, y: np.array([*(_dk + _dir * u + _nrm * v)[:1], y, *(_dk + _dir * u + _nrm * v)[1:]])
    _DW = [C["deck"], mix(C["deck"], C["deck2"], 0.35), mix(C["deck"], hexcol("#b58b62"), 0.5)]
    for k in range(56):                                                       # 널빤지: 16 cm 마다 1 cm 틈
        u0 = -4.5 + k * 0.16; m.quad(_DP(u0 + 0.005, -7.0, 0.12), _DP(u0 + 0.155, -7.0, 0.12), _DP(u0 + 0.155, 7.0, 0.12), _DP(u0 + 0.005, 7.0, 0.12), _DW[int(DR.integers(0, 3))])
    for v in (-7.02, 7.02): m.quad(_DP(-4.52, v, 0.125), _DP(4.52, v, 0.125), _DP(4.52, v, -0.14), _DP(-4.52, v, -0.14), C["deck2"])
    for u in (-4.52, 4.52): m.quad(_DP(u, -7.02, 0.125), _DP(u, 7.02, 0.125), _DP(u, 7.02, -0.14), _DP(u, -7.02, -0.14), C["deck2"])
    for v in (-5.0, 0.0, 5.0):                                                 # 물속 말뚝
        q = _dk + _dir * 4.7 + _nrm * v; m.cyl((q[0], q[1]), 0.13, 0.13, WY - 0.6, 0.5, shade(C["deck2"], 0.15), seg=10, top=shade(C["deck2"], 0.3))
    for u in np.linspace(-6.5, 6.5, 14):
        for s2 in (-1, 1):
            q = _dk + _nrm * u + _dir * s2 * 4.4; m.box((q[0], 0.12, q[1]), (0.06, 0.8, 0.06), C["deck2"]); m.box((q[0], 0.92, q[1]), (0.09, 0.04, 0.09), shade(C["deck2"], 0.25))
    for v in (-4.0, 0.0, 4.0):                                                 # 배 묶는 클리트
        q = _dk + _dir * 4.1 + _nrm * v; m.box((q[0], 0.12, q[1]), (0.07, 0.06, 0.3), IRON, yaw=_dy); m.box((q[0], 0.12, q[1]), (0.07, 0.1, 0.08), IRON, yaw=_dy)
    for k, ck in enumerate("rcycrcy"):
        q = _dk + _dir * 6.6 + _nrm * (-6.0 + k * 2.0); yw = _dy + np.pi / 2 + 0.08 * k
        PARTS.append((f"kayak-dock-{k}", f"kayak-{ck}", KAYAK[ck], (q[0], 0, q[1]), yw, {"kind": "bob", "phase": k * 0.9}))
        if ck == "c": PARTS.append((f"kayak-dock-{k}-glass", "canoe-glass", CANOE_SHELL, (q[0], 0, q[1]), yw, {"kind": "glass", "boat": f"kayak-dock-{k}", "pivot": [0, 0, 0]}))
# 호수에서 노 젓는 카약·투명 카누 (이스트보트하우스에서 빌린 배)
_kk = 50
for k, (u, side, kind) in enumerate([(0.93, 0.5, "c"), (0.86, -0.4, "r"), (0.78, 0.3, "y"), (0.66, -0.5, "c"), (0.55, 0.45, "r")]):
    j = int(u * (len(_lp) - 1)); q0 = _lp[j]; t_ = _lp[min(j + 1, len(_lp) - 1)] - _lp[max(j - 1, 0)]; t_ /= np.linalg.norm(t_); n_ = np.array([-t_[1], t_[0]])
    dmax = float(_D[int(q0[1] - RZ0), int(q0[0] - RX0)]); q = q0 + n_ * side * max(0.0, dmax - 8.0); yaw = -np.arctan2(t_[1], t_[0]) + ER.uniform(-0.6, 0.6)
    if kind == "c":
        riders = [(SHIRTS[(_kk + j) % 7], VESTS[(_kk + j) % 4], HAIR[(_kk + j) % 4], HAIR_STYLES[(_kk * 3 + j) % 5], None) for j in range(2)]; _kk += 2
        PARTS.append((f"ekayak-{k}", f"ecanoe-{k}", build(canoe_paddlers, riders), (q[0], 0, q[1]), yaw, {"kind": "drift", "phase": k * 1.3 + 0.5}))
        PARTS.append((f"ekayak-{k}-glass", "canoe-glass", CANOE_SHELL, (q[0], 0, q[1]), yaw, {"kind": "glass", "boat": f"ekayak-{k}", "pivot": [0, 0, 0]}))
        for j, uu in enumerate(CANOE_SEATS): paddle_part(f"epaddle-{k}-{j}", f"ekayak-{k}", (uu, WY + 0.03 + 0.45, 0.0), yaw, q, riders[j][0], "long" if (k + j) % 2 else "short", k * 0.8 + j * 0.35)
    else:
        shirt, vest, hair = SHIRTS[_kk % 7], VESTS[(_kk + 1) % 4], HAIR[_kk % 4]; _kk += 1
        PARTS.append((f"ekayak-{k}", f"ekayak-paddler-{k}", build(kayak_paddler, C["kayakR"] if kind == "r" else C["kayakY"], shirt, vest, hair, None), (q[0], 0, q[1]), yaw, {"kind": "drift", "phase": k * 1.3 + 0.5}))
        paddle_part(f"epaddle-{k}", f"ekayak-{k}", PADDLE_PIVOT, yaw, q, shirt, "short", k * 0.8)

# 산책객 자리: 지도 길에서 곧은 토막 (원래 걷는 사람 방식: 그 줄을 오가요)
EAST_WALK = []
_segs = []
for pts, h, w, br, nm in EPATHS:
    if br or h in ("steps",): continue
    P_ = np.asarray(pts)
    for a, b in zip(P_[:-1], P_[1:]):
        L_ = np.linalg.norm(b - a)
        if L_ >= 16: _segs.append((L_, a, b, w))
_segs.sort(key=lambda s: -s[0])
for L_, a, b, w in _segs:
    if len(EAST_WALK) >= 22: break
    mid = (a + b) / 2
    if any(np.hypot(mid[0] - x, mid[1] - z) < 45 for x, z, _, _ in EAST_WALK): continue
    t_ = (b - a) / L_; n_ = np.array([-t_[1], t_[0]]); off = ER.uniform(-0.4, 0.4) * w / 2
    p0 = a + t_ * 1.5 + n_ * off
    if ER.random() < 0.5: p0, t_ = b - t_ * 1.5 + n_ * off, -t_
    EAST_WALK.append((float(p0[0]), float(p0[1]), float(-np.arctan2(t_[1], t_[0])), float(min(L_ - 3.0, 40.0))))
# 새·물고기 자리
EAST_FLOCKS = []
for nm, sp, n, rad in [("잔디광장", "pigeon", 7, 3.0), ("테라스정원", "sparrow", 5, 1.2), ("송하정", "sparrow", 4, 1.0)]:
    for e in _named(nm): EAST_FLOCKS.append((sp, near_walk(OSMD.center(e)), n, rad))
EAST_FLOCKS.append(("pigeon", EAST_SPOTS["hanok"] + [4, -3], 5, 1.8))
if "canoe" in EAST_SPOTS: EAST_FLOCKS.append(("pigeon", EAST_SPOTS["canoe"] + [-5, -6], 6, 2.0))
EAST_FISH = []
for u in np.linspace(0.08, 0.92, 9):
    j = int(u * (len(_lp) - 1)); q = _lp[j] + ER.uniform(-6, 6, 2); t_ = _lp[min(j + 1, len(_lp) - 1)] - _lp[max(j - 1, 0)]
    EAST_FISH.append((float(q[0]), float(q[1]), float(-np.arctan2(t_[1], t_[0]) + (np.pi if ER.random() < 0.5 else 0))))
print("east movers: walkers", len(EAST_WALK), "flocks", len(EAST_FLOCKS), "fish", len(EAST_FISH))

# ═══ 15) 잔손질 (컴퓨터에서만 불러요: central-park-detail.glb) — 풀 포기·들꽃·덤불·물가 바위·수련 잎 ═══════════════
MD = _Mesh()
_keep_m = m; m = MD                                                                  # 아래 도구들이 m 에 그려서 잠깐 바꿔 끼워요
_lawnish = np.isin(CL, [K_LAWN, K_WOOD, K_GARDEN]) & (_dbad > 0.6)
_ys, _xs = np.nonzero(_lawnish)
_n_t = int(len(_xs) / RES / RES / 45)
for k in ER.choice(len(_xs), size=min(_n_t, 6000), replace=False):
    x, z = RX0 + (_xs[k] + ER.random()) / RES, RZ0 + (_ys[k] + ER.random()) / RES; y0 = float(terr(x, z))
    if ER.random() < 0.12: wildflower(m, x, y0, z, EW, FLW[int(ER.integers(0, 4))], n=2 + int(ER.integers(0, 3)))
    else:
        for _ in range(1 + int(ER.integers(0, 3))): tuft(m, x + ER.uniform(-0.3, 0.3), y0, z + ER.uniform(-0.3, 0.3), EW, GT[int(ER.integers(0, 4))])
# 덤불: 길 가장자리·건물 둘레 (낮은 초록 덩이)
_shrub_ok = (np.isin(CL, [K_LAWN, K_GARDEN]) & (_dbad > 0.9) & (_dbad < 2.6) & (SD > 4) & (NEIGH_M == 0)).astype(np.uint8)
_sp = poisson(_shrub_ok, GR, 9.0, ER, limit=900)
SHR = [hexcol(c) for c in ("#4f8a3e", "#5d9846", "#467d38", "#6aa24c")]
for x, z in _sp:
    if soft_t(x, z, 2.5) < 0.45: continue
    y0 = float(terr(x, z)); c = SHR[int(ER.integers(0, 4))]
    for j in range(3):
        blob(x + ER.uniform(-0.6, 0.6), y0 + 0.35, z + ER.uniform(-0.6, 0.6), ER.uniform(0.45, 0.75), mix(c, SHR[(j + 1) % 4], 0.3), seg=5)
# 물가 바위 (갈대 없는 곳 군데군데)
ROCK = [hexcol(c) for c in ("#9c968a", "#8b857a", "#aaa397")]
for c in _rc:
    for k, q in enumerate(c[::3]):
        if soft_t(q[0] + 40, q[1], 2.0) < 0.62 or GR.sample(_dpath, [q[0]], [q[1]])[0] < 3.0: continue
        for j in range(2 + int(ER.integers(0, 2))):
            p_ = q + ER.uniform(-0.8, 0.8, 2); r_ = ER.uniform(0.25, 0.6)
            m.cyl((p_[0], p_[1]), r_, r_ * 0.55, -0.42, -0.42 + r_ * 0.9, ROCK[int(ER.integers(0, 3))], seg=5)
# 수련 잎: 물가 가까운 잔잔한 물 위
LILY = [hexcol("#4d8a3c"), hexcol("#5c9a45")]
_lily = ((SD < -1.5) & (SD > -7) & (cv2.resize(_D, (GR.W, GR.H), interpolation=cv2.INTER_NEAREST) < 9)).astype(np.uint8)
_lp_ = poisson(_lily, GR, 3.0, ER, limit=500)
for x, z in _lp_:
    if soft_t(x - 60, z, 3.0) < 0.6: continue
    for j in range(3 + int(ER.integers(0, 4))):
        p_ = np.array([x, z]) + ER.uniform(-1.4, 1.4, 2); r_ = ER.uniform(0.25, 0.45)
        m.cyl((p_[0], p_[1]), r_, r_, WY + 0.012, WY + 0.022, LILY[j % 2], seg=7)
        if ER.random() < 0.15: m.cyl((p_[0], p_[1]), 0.08, 0.05, WY + 0.022, WY + 0.12, hexcol("#f3b5cf"), seg=5)
m = _keep_m
print("detail tris", len(MD.i) // 3)

# ═══ 16) 소리 지도 (걸어 보기: 서 있는 자리의 물가·사람·큰길·숲 정도, 10 m 칸, 0~9 글자) ═══════════════
_SR = Raster(-220.0, -280.0, 1270.0, 480.0, 0.5)                                       # 2 m 칸으로 재고 10 m 칸으로 줄여요
def _sr_dist(fillfn):
    mk = _SR.blank(); fillfn(mk); return dist_out(mk, 0.5)
def _fw(mk):
    for r in OSMD.rings(_rel, "outer"): _SR.fill(mk, r)
    for r in OSMD.rings(_rel, "inner"): _SR.fill(mk, r, 0)
def _fc(mk):
    for e in OSMD.E:
        t = e.get("tags", {})
        if (t.get("highway") == "pedestrian" and t.get("area") == "yes") or t.get("leisure") == "playground" or ("building" in t and e["type"] == "way"):
            c = OSMD.center(e)
            if c is not None and -220 < c[0] < 1270 and -280 < c[1] < 480:
                for r in OSMD.rings(e): _SR.fill(mk, r)
    _SR.fill(mk, TB_PLAZA)
def _fr(mk):
    for pts, w, t in CROADS: _SR.stroke(mk, pts.tolist(), w)
def _ff(mk):
    for x, z, nm in ETREES:
        if nm in ("wood", "belt"): cv2.circle(mk, (int((x + 220) * 0.5), int((z + 280) * 0.5)), 6, 255, -1)
_dw, _dc, _dr, _df = _sr_dist(_fw), _sr_dist(_fc), _sr_dist(_fr), _sr_dist(_ff)
def _chan(v):
    v = cv2.resize(v.astype(np.float32), (149, 76), interpolation=cv2.INTER_AREA)
    return "".join(str(int(np.clip(round(x * 9), 0, 9))) for x in v.ravel())
SOUND_MAP = {"x0": -220, "z0": -280, "cell": 10, "w": 149, "h": 76,
             "water": _chan(np.clip(1 - (_dw - 2) / 22, 0, 1)), "crowd": _chan(np.clip(1 - _dc / 35, 0, 1)),
             "city": _chan(np.clip(1 - (_dr - 8) / 70, 0, 1)), "forest": _chan(np.clip(1 - _df / 18, 0, 1))}
print("sound map", {k: (v[:12] if isinstance(v, str) else v) for k, v in SOUND_MAP.items()})

# ═══ 17) 체험 자료 (걸어 보기): 물 지도(카약), 수상택시 타는 곳, 밤 불빛, 불꽃 자리 ═══════════════
import base64 as _b64
_wm2 = _HR.blank()
for r in OSMD.rings(_rel, "outer"): _HR.fill(_wm2, r)
for r in OSMD.rings(_rel, "inner"): _HR.fill(_wm2, r, 0)
_wm2 = cv2.erode(_wm2, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))           # 물가에서 2 m 안쪽만 (카약이 돌 둔치에 올라가지 않게)
_wm2 = cv2.resize(_wm2, (_HR.W // 2, _HR.H // 2), interpolation=cv2.INTER_NEAREST) > 0
WATER_BITS = {"x0": -220.0, "z0": -280.0, "cell": 2.0, "w": int(_wm2.shape[1]), "h": int(_wm2.shape[0]),
              "b64": _b64.b64encode(np.packbits(_wm2.ravel()).tobytes()).decode()}
# 밤 불빛: 호숫가를 따라 줄 전구, 호숫가 나무에 감은 전구 (송도 불빛축제 느낌)
_shore_lights = []
for c in contours((REGION & (SD < SH_W + 0.4)).astype(np.uint8), GR, step=2.5, min_len=40):
    seg = [[round(float(x), 1), round(float(z), 1)] for x, z in c]; _shore_lights.append(seg)
_tree_lights = [[round(float(x), 1), round(float(terr(x, z)) + 4.6, 1), round(float(z), 1)] for x, z, nm in ETREES if nm == "shore"][:160]
# 불꽃 자리: 호수 가운데 줄에서 고르게
_fw = [[round(float(q[0]), 1), round(float(q[1]), 1)] for q in _lp[::12]] + [[round(float(PX[i]), 1), round(float(PZ[i]), 1)] for i in range(0, NS, 14)]
print("fun: water", WATER_BITS["w"], "x", WATER_BITS["h"], "shore strings", len(_shore_lights), "tree lights", len(_tree_lights), "fireworks", len(_fw))
