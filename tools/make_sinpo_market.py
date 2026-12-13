"""신포국제시장(인천 중구 신포동, 1970년대 신포시장 → 2010년대 아케이드 지붕을 씌운 '신포국제시장')을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

만든 것 (실제 미터, 지도 방향 그대로):
  - 이 모델의 주인공은 아케이드 지붕이에요: 지도 카메라에서도 반원 지붕 세 줄이 가게 지붕들 위로 또렷이 솟아 보이게 했어요.
  - 아케이드 골목 셋: 북쪽 우현로49번길(약 164 m), 남쪽 우현로45번길(약 163 m), 둘을 잇는 남북 골목(약 37 m).
    골목 위에 반원(반지름 2.7 m) 아치 지붕 — 젖빛 흰 반투명 판, 1.9 m 마다 흰 아치 갈빗대, 길이 방향 흰 띠 셋,
    양쪽 처마 물받이(높이 6.6 m = 골목 가게 지붕선), 꼭대기(약 9.3 m) 아래 한 줄 등, 3.6 m 마다 분홍 둥근 기둥(머리 달린, 사진 그대로).
  - 정문: 남쪽 골목 동쪽 끝(우현로 쪽). 둥근 머리를 얹은 짙은 초록 기둥 둘 사이에 큰 베이지 네모 간판(글자 없이 줄무늬 판),
    그 아래 짙은 갈색 띠, 양옆 세로 흰 LED 막대 둘. 간판 꼭대기(7.3 m)가 아치 꼭대기보다 낮아 뒤로 반원 지붕이 솟아 보여요.
    정문 앞 마당에 '푸성귀전' 청동 조각(채소 바구니를 둔 상인 셋 — 앉은 둘, 선 하나, 화강석 받침). 다른 골목 끝은 작은 간판 틀.
  - 골목 양쪽 가게 건물: 폭 3.2~6.5 m, 깊이 9~15 m, 모두 2층(지붕선 6.8 m). 1층은 열린 가게(어두운 안쪽, 셔터 통, 파랑·초록·흰 간판 띠),
    골목 쪽 짧은 색 차양, 과일·채소 상자 줄(주황·빨강·노랑·초록 더미). 정문·북동쪽 끝엔 과일 좌판과 둥근 흰 등을 더 둠.
  - 둘레 시가지: 위성 사진처럼 촘촘한 1~3층 집·가게(정문 둘레 24 m 안은 2층까지). 아케이드가 돋보이게 벽·지붕 색을 흐리게 하고
    먼 집은 창·옥상 물건을 줄였어요. 지붕은 초록 방수 페인트·파란 함석·회색, 옥상에 물탱크·창고·실외기·파란 천막.
    길 쪽 건물은 1층 간판 띠·차양. 서쪽 제물량로166번길, 남쪽 우현로39번길, 동쪽 우현로 보도, 북쪽 공영주차장 길.
  - 땅: 길(아스팔트·중앙선), 가게 사이 좁은 틈(시멘트), 가장자리는 낮아지며 지도 바탕색으로 스며듦.

참고 자료 (치수·색은 사진·위성 사진을 보고 잡은 어림값):
  - 시장 구역·골목·길: OpenStreetMap — 신포국제시장 구역 way 472437327(landuse=retail), 아케이드 골목 way 472437323(우현로49번길),
    472437324(우현로45번길), 1540055896(남북 골목), 제물량로166번길 284359696, 우현로39번길 284189546, 우현로 보도 1541083731·1540055882,
    주차장 길 472437326 — © OpenStreetMap 기여자, ODbL. tools/ref/sinpo-market-osm.json (OSM API 0.6 map 으로 받아 overpass 'out geom' 꼴로 저장).
    구역 안에는 OSM 건물이 없어서, 가게 건물은 위성 사진의 지붕 무늬(작은 초록·파랑·회색 지붕)를 보고 크기·색을 골라 생성했어요.
  - 아케이드 폭(약 6 m)·길이·지붕 색: Esri World Imagery 위성 사진(눈으로만 참고, 모델에 넣지 않음).
  - 생김새(모양 참고만, 모델에 넣지 않음): 위키미디어 공용 "Sinpo-market.jpg"(Mming na, CC BY-SA 4.0) — 아치 지붕·갈빗대·분홍 기둥·과일 좌판·둥근 등,
    "Sinpo-market 191123001.jpg"(Jjw, CC BY-SA 4.0) — 정문 간판·LED 막대·초록 기둥.
좌표: 미터, x = 동쪽, y = 위, z = 남쪽. 원점 = data/world.js center [126.627273, 37.471401] (남북 골목 가운데 근처).
  경위도 → 미터: x = (lon - 126.627273) × 111320·cos(37.471401°), z = -(lat - 37.471401) × 110540.
사용: python tools/make_sinpo_market.py assets/sinpo-market/sinpo-market.glb
      (CROP="x,z,r" 를 주면 그 둘레만 잘라 저장 — 가까이 보는 렌더 확인용)
"""
import math, os, sys, json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, blob, _soft
from make_baedari import GridMesh, presplit, earclip as _earclip


def earclip(pts):
    return [t for t in _earclip(pts) if len(t) == 3]

H = hexcol
LAT0, LON0 = 37.471401, 126.627273
KX = 111320 * math.cos(math.radians(LAT0))
MAPBG = H("#fff5e7")

AHW = 2.7                   # 아치 반지름 (= 골목 가운데 → 처마)
Y_SP = 6.6                  # 아치 시작(처마) 높이 — 골목 가게(2층, 6.8 m) 지붕선과 맞춰 반원 지붕이 지붕들 위로 솟아 보이게
CROWN = Y_SP + AHW          # 꼭대기 ≈ 9.3
FRONT = 3.3                 # 골목 가운데 → 가게 앞면
RIB = 1.9                   # 갈빗대 간격
COLS = 3.6                  # 기둥 간격

C = {k: H(v) for k, v in dict(
    roofp="#e3eaea", roofp2="#d9e2e3", rib="#ffffff", gutter="#eef0ee", pink="#d98fa5", pink2="#c97d93", lamp="#fff4cf",
    floor="#b9b6ae", floor2="#aaa79f", drain="#7d7b76",
    gate="#e7dcc4", gate2="#d9cdb3", gateline="#c9bc9f", gateband="#3b2f28", gateband2="#5a4a3c", led="#fbfbff", ledf="#9aa0a8",
    post="#2f4a3a", post2="#24392d",
    shopin="#3a3633", shopin2="#4a4540", shutter="#9ea2a3", awn="#d8dde0",
    sky_blue="#2f6fb5", sgreen="#2e8b57", swhite="#f2f2ee", sred="#c8323a", syel="#e8c23a", steal="#2f8f8c", sorange="#e07b2c",
    win="#4d5f6b", win2="#5d7380", wframe="#e8e8e2", sill="#c9c6bd",
    asph="#5f6266", asph2="#55585c", lane="#f2f2ea", lane_y="#e8c23a", walk="#b3afa6", walk2="#a7a39a", gap="#8f8c85", curb="#cfccc4",
    tank_w="#e6e6e0", tank_b="#3d6fb0", tank_g="#7fa38a", tank_s="#bfc3c6", steel="#7b7f82", acbody="#e8e8e2", tarp="#2f63b0", tarp2="#3a7cc4",
    shed="#c9c9c2", shed2="#9fa7ad",
    fruit_o="#f08a24", fruit_r="#d8322f", fruit_y="#f2c53a", fruit_g="#7aa83a", crate="#2f7f5a", crate2="#c84d3a", table="#8a6a4a",
    car1="#f2f2f2", car2="#2b2d31", car3="#9aa2aa", car4="#8c2f33", carw="#30414d", tire="#222222",
    pole="#9a9a94", tree="#4f8a3f", tree2="#5d9848", trunk="#6a4b35",
).items()}
WALLS = [H(c) for c in ("#e9e2d2", "#d9d5cc", "#efe8da", "#cfc8bb", "#e3d7c3", "#d6cfc6", "#f1eee6", "#c8beb0", "#ded2cc", "#cdd3d5", "#b9a48e", "#a8705a")]
ROOFS = [H(c) for c in ("#5e9e7a", "#6aa886", "#4f8d6c", "#78b08f", "#4c72b8", "#5a82c4", "#3f64a8", "#8f928e", "#9a9c98", "#7f8a86", "#8f6a55", "#7c8f84")]
SIGNS = ["sky_blue", "sgreen", "swhite", "sky_blue", "sgreen", "swhite", "sred", "syel", "steal", "sorange"]


def V(x, y, z): return np.array([x, y, z], float)
def Hh(*a):
    h = 2166136261
    for v in a: h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    h ^= h >> 13; h = (h * 0x5bd1e995) & 0xffffffff; h ^= h >> 15
    return h / 0xffffffff
def tone(col, k, amt=0.05):
    f = 1 + amt * (Hh(k, 99) - 0.5) * 2; return [min(1.0, c * f) for c in col]
def dk(col, f): return [c * f for c in col]


def way(way_id):
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "sinpo-market-osm.json"), encoding="utf-8"))
    for e in d["elements"]:
        if e["type"] == "way" and e["id"] == way_id:
            return [((g["lon"] - LON0) * KX, -(g["lat"] - LAT0) * 110540) for g in e["geometry"]]
    raise KeyError(way_id)


def cut(line, s0, s1):
    """선 위 거리 s0 ~ s1 구간의 점들."""
    L = LineString(line); s1 = min(s1, L.length) if s1 > 0 else L.length + s1
    pts = [L.interpolate(s0).coords[0]]
    acc = 0.0
    for a, b in zip(line, line[1:]):
        acc += math.dist(a, b)
        if s0 < acc < s1: pts.append(b)
    pts.append(L.interpolate(s1).coords[0])
    return [tuple(p) for p in pts]


# ── 골목·길 (OSM) ────────────────────────────────────────────────────────────
_N = way(472437323); _S = way(472437324)
N_ARC = cut(_N[:6], 3.6, -2.4)              # 서쪽 끝 제물량로166번길 앞, 동쪽 끝 우현로 보도 앞
S_ARC = cut(_S[:3], 4.6, -0.2)
_C = way(1540055896)
C_ARC = cut(_C, AHW + 0.1, -(AHW + 0.1))
ARCS = [("N", N_ARC), ("S", S_ARC), ("C", C_ARC)]
ROAD_W = [(-68.0, -50.0)] + [p for p in way(284359696)[1:5]] + [(-118.0, 58.0)]
ROAD_S = [(70.0, 61.0)] + way(284189546)[1:4]
EAST_WALK = way(1541083732)[:2] + way(1541083731)[1:] + way(1540055882)[1:]
EAST_ROAD = way(1541083641)
ROAD_NS = way(472437326)

PC = np.array([6.0, 0.0]); PA, PB, PE = 112.0, 66.0, 3.2       # 땅판: 둥근 네모 (초타원)
def plate_r(th):
    c, s = abs(math.cos(th)), abs(math.sin(th))
    return 1.0 / ((c / PA) ** PE + (s / PB) ** PE) ** (1 / PE)


def plate_poly(f):
    return Polygon([(PC[0] + f * plate_r(t) * math.cos(t), PC[1] + f * plate_r(t) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 90, endpoint=False)])


def road_geoms():
    rw = LineString(ROAD_W).buffer(3.4, cap_style=2)
    rs = LineString(ROAD_S).buffer(3.2, cap_style=2)
    ew = LineString(EAST_WALK).buffer(2.4, cap_style=2)
    er = LineString(EAST_ROAD).buffer(7.5, cap_style=2)
    ns = LineString(ROAD_NS).buffer(2.8, cap_style=2)
    # 우현로 보도 동쪽은 모두 길(차도·광장)
    east = Polygon(EAST_WALK + [(140.0, 80.0), (160.0, -60.0)]).buffer(0)
    park = Polygon(way(469383355)).buffer(0)
    return dict(rw=rw, rs=rs, ew=ew, er=er, ns=ns, east=east, park=park)


GATE_ZONE = Point(*S_ARC[-1]).buffer(24.0)
ARC_LINES = unary_union([LineString(p) for _, p in ARCS])
def _ends():
    out = []
    for key, p in ARCS:
        if key == "C": continue
        for e, f in ((p[0], p[1]), (p[-1], p[-2])):
            d = np.array(e) - np.array(f); d /= np.linalg.norm(d)
            out.append(LineString([tuple(np.array(e) - d * 0.5), tuple(np.array(e) + d * 9.0)]).buffer(FRONT + 0.6, cap_style=2))
    return out
ARC_BUF = unary_union([LineString(p).buffer(FRONT - 0.02, cap_style=2) for _, p in ARCS] + _ends())     # 골목 + 끝에서 길까지 트인 마당


# ── 아케이드 ─────────────────────────────────────────────────────────────────
NA = 8
def arch_pt(c, nrm, phi, r=AHW):
    q = c + nrm * (r * math.cos(phi)); return V(q[0], Y_SP + r * math.sin(phi), q[1])


def near_other(p, me, d=AHW + 0.9):
    return any(LineString(q).distance(Point(p)) < d for k, q in ARCS if k != me)


def arcade(m, key, pts, rng):
    phis = np.linspace(0, math.pi, NA + 1)
    for si, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = np.array(a), np.array(b); L = float(np.linalg.norm(b - a)); d = (b - a) / L; nrm = np.array([-d[1], d[0]])
        ext0 = 0.25 if si > 0 else 0.0; ext1 = 0.25 if si < len(pts) - 2 else 0.0
        a2, b2 = a - d * ext0, b + d * ext1; L2 = L + ext0 + ext1
        # 지붕 판 (구간 전체를 갈빗대 칸마다 한 줄로)
        nb = max(1, int(round(L2 / RIB)))
        npn = max(1, int(round(nb / 3)))                                       # 판은 갈빗대 세 칸씩 한 장
        for k in range(npn):
            p0, p1 = a2 + d * (L2 * k / npn), a2 + d * (L2 * (k + 1) / npn)
            for j in range(NA):
                col = C["roofp"] if k % 2 else C["roofp2"]
                m.quad(arch_pt(p0, nrm, phis[j]), arch_pt(p1, nrm, phis[j]), arch_pt(p1, nrm, phis[j + 1]), arch_pt(p0, nrm, phis[j + 1]), col)
        # 갈빗대 (흰, 바깥으로 조금 솟음)
        for k in range(nb + 1):
            c = a2 + d * (L2 * k / nb)
            for j in range(NA):
                o0, o1 = arch_pt(c, nrm, phis[j], AHW + 0.15), arch_pt(c, nrm, phis[j + 1], AHW + 0.15)
                i0, i1 = arch_pt(c, nrm, phis[j], AHW - 0.08), arch_pt(c, nrm, phis[j + 1], AHW - 0.08)
                dd = V(d[0], 0, d[1]) * 0.1
                m.quad(o0 - dd, o1 - dd, o1 + dd, o0 + dd, C["rib"])                       # 갈빗대 윗면
                if 0 < j < NA - 1:                                                 # 옆면 (처마 가까운 거의 수직인 칸은 생략)
                    m.quad(i0 - dd, i1 - dd, o1 - dd, o0 - dd, C["rib"]); m.quad(i0 + dd, o0 + dd, o1 + dd, i1 + dd, C["rib"])
        # 길이 방향 흰 띠 셋 + 처마 물받이 + 가게까지 덮는 판
        for phi in (math.pi * 0.27, math.pi * 0.5, math.pi * 0.73):
            m.beam(arch_pt(a2, nrm, phi, AHW + 0.05), arch_pt(b2, nrm, phi, AHW + 0.05), 0.09, 0.05, C["rib"])
        for s in (-1, 1):
            e0 = a2 + nrm * s * (AHW + 0.05); e1 = b2 + nrm * s * (AHW + 0.05)
            m.beam(V(e0[0], Y_SP - 0.15, e0[1]), V(e1[0], Y_SP - 0.15, e1[1]), 0.32, 0.36, C["gutter"])
            f0 = a2 + nrm * s * (AHW + 0.2); f1 = b2 + nrm * s * (AHW + 0.2); g0 = a2 + nrm * s * (FRONT + 0.05); g1 = b2 + nrm * s * (FRONT + 0.05)
            m.quad(V(f0[0], Y_SP + 0.05, f0[1]), V(f1[0], Y_SP + 0.05, f1[1]), V(g1[0], Y_SP + 0.05, g1[1]), V(g0[0], Y_SP + 0.05, g0[1]), C["gutter"])
            m.quad(V(f0[0], Y_SP - 0.33, f0[1]), V(f1[0], Y_SP - 0.33, f1[1]), V(g1[0], Y_SP - 0.33, g1[1]), V(g0[0], Y_SP - 0.33, g0[1]), dk(C["gutter"], 0.8))
        # 꼭대기 등 줄 + 매단 둥근 등
        nl = max(1, int(L / 4.5))
        for k in range(nl):
            c = a + d * (L * (k + 0.5) / nl)
            m.box((c[0], CROWN - 0.22, c[1]), (0.8, 0.1, 0.22), C["lamp"], yaw=math.atan2(-d[1], d[0]))
        # 분홍 기둥 (양쪽, 3.6 m 마다)
        nc = max(1, int(round(L / COLS)))
        for k in range(nc + 1):
            c = a + d * (L * k / nc)
            for s in (-1, 1):
                p = c + nrm * s * (AHW - 0.05)
                if near_other(p, key): continue
                m.cyl((p[0], p[1]), 0.18, 0.18, 0.0, Y_SP - 0.5, C["pink"], seg=6, cap=False)
                m.cyl((p[0], p[1]), 0.18, 0.28, Y_SP - 0.5, Y_SP - 0.33, C["pink2"], seg=6, cap=False)
        # 바닥 (밝은 콘크리트 + 가운데 배수 줄)
        f0, f1 = a2 + nrm * FRONT, b2 + nrm * FRONT; g0, g1 = a2 - nrm * FRONT, b2 - nrm * FRONT
        m.quad(V(g0[0], 0.04, g0[1]), V(g1[0], 0.04, g1[1]), V(f1[0], 0.04, f1[1]), V(f0[0], 0.04, f0[1]), tone(C["floor"], si + ord(key), 0.03))
        m.beam(V(a2[0], 0.05, a2[1]), V(b2[0], 0.05, b2[1]), 0.25, 0.01, C["drain"])


def arch_end(m, p, d, big=False):
    """골목 끝 마감: 두꺼운 끝 갈빗대 + 짙은 초록 기둥 + 간판."""
    p = np.array(p); d = np.array(d) / np.linalg.norm(d); nrm = np.array([-d[1], d[0]]); yaw = math.atan2(-d[1], d[0])
    phis = np.linspace(0, math.pi, NA + 1)
    for j in range(NA):
        o0, o1 = arch_pt(p, nrm, phis[j], AHW + 0.15), arch_pt(p, nrm, phis[j + 1], AHW + 0.15)
        i0, i1 = arch_pt(p, nrm, phis[j], AHW - 0.2), arch_pt(p, nrm, phis[j + 1], AHW - 0.2)
        m.quad(i0, i1, o1, o0, C["rib"])
    if not big:
        for s in (-1, 1):
            q = p + nrm * s * (AHW - 0.05)
            m.box((q[0], 0.0, q[1]), (0.3, Y_SP, 0.3), C["post"], yaw=yaw)
        q = p + d * 0.2
        m.box((q[0], Y_SP - 1.55, q[1]), (0.14, 1.25, 4.2), C["gate"], yaw=yaw)          # 작은 간판 (글자 없이)
        m.box((q[0] + d[0] * 0.08, Y_SP - 1.75, q[1] + d[1] * 0.08), (0.06, 0.2, 4.4), C["gateband"], yaw=yaw)
        return
    # 정문 (사진): 둥근 머리를 얹은 짙은 초록 기둥 둘, 짙은 갈색 띠, 큰 베이지 네모 간판(글자 없이), 양옆 흰 LED 막대.
    # 간판 꼭대기(7.3 m)가 아치 꼭대기(9.3 m)보다 낮아, 간판 뒤로 반원 지붕이 솟아 보여요.
    q = p + d * 0.9; GW = 4.55                                                             # 기둥 사이 반폭
    for s in (-1, 1):
        c = q + nrm * s * GW
        m.cyl((c[0], c[1]), 0.36, 0.36, -0.1, 0.35, C["post2"], seg=10)                     # 받침
        m.cyl((c[0], c[1]), 0.24, 0.24, 0.35, 7.55, C["post"], seg=10, cap=False)
        m.cyl((c[0], c[1]), 0.24, 0.36, 7.55, 7.7, C["post2"], seg=10, cap=False)            # 둥근 머리
        m.cyl((c[0], c[1]), 0.36, 0.3, 7.7, 7.95, C["post"], seg=10, cap=False)
        m.cyl((c[0], c[1]), 0.3, 0.0, 7.95, 8.25, C["post"], seg=10, cap=False)
    m.box((q[0], 4.2, q[1]), (0.5, 0.75, 2 * GW), C["gateband"], yaw=yaw)                   # 아래 짙은 띠
    for k, w in enumerate((-3.0, -1.05, 1.05, 3.0)):                                       # 띠 안 밝은 칸 (글자 자리, 비움)
        c = q + d * 0.255 + nrm * w
        m.box((c[0], 4.38, c[1]), (0.02, 0.4, 1.5 if k in (0, 3) else 1.9), C["gate2"], yaw=yaw)
    m.box((q[0], 4.95, q[1]), (0.42, 2.35, 6.4), C["gate"], yaw=yaw)                       # 베이지 네모 간판
    for k in range(1, 8):                                                                 # 간판 가로 줄무늬
        c = q + d * 0.215
        m.box((c[0], 4.95 + k * 0.294 - 0.015, c[1]), (0.01, 0.03, 6.3), C["gateline"], yaw=yaw)
    for s in (-1, 1):                                                                     # LED 막대 (간판 양옆, 기둥 안쪽)
        c = q + nrm * s * 3.75
        m.box((c[0], 4.95, c[1]), (0.45, 2.4, 1.05), C["ledf"], yaw=yaw)
        for k in range(5):
            e = c + d * 0.23 + nrm * (-0.4 + k * 0.2)
            m.box((e[0], 5.05, e[1]), (0.02, 2.2, 0.11), C["led"], yaw=yaw)
    m.box((q[0], 7.3, q[1]), (0.5, 0.14, 2 * GW), C["gateband"], yaw=yaw)                  # 위 테
    # 간판 기둥과 아치 끝을 잇는 짧은 보 (간판이 아치 끝을 감싸 보이게)
    for s in (-1, 1):
        a0 = q + nrm * s * GW; a1 = p + nrm * s * (AHW + 0.1)
        m.beam(V(a0[0], 7.0, a0[1]), V(a1[0], Y_SP + 0.1, a1[1]), 0.18, 0.18, C["post"])


# ── 가게·집 ──────────────────────────────────────────────────────────────────
class Lot:
    def __init__(self, poly, front=None, kind="bg"):
        self.poly = poly; self.front = front; self.kind = kind     # front = (a, b, outward normal) 앞면 선


def frontage_lots(line, side, rng, region, taken, kind, depth=(9.0, 15.0), off=FRONT, wid=(3.2, 6.5)):
    out = []
    for a, b in zip(line, line[1:]):
        a, b = np.array(a), np.array(b); L = float(np.linalg.norm(b - a)); d = (b - a) / L; nrm = np.array([-d[1], d[0]]) * side
        s = 0.0
        while s < L - 1.5:
            w = float(rng.uniform(*wid)); w = min(w, L - s); dep = float(rng.uniform(*depth))
            p0 = a + d * s + nrm * off; p1 = a + d * (s + w) + nrm * off
            q1 = p1 + nrm * dep; q0 = p0 + nrm * dep
            poly = Polygon([tuple(p0), tuple(p1), tuple(q1), tuple(q0)])
            g = poly.intersection(region)
            if taken is not None: g = g.difference(taken)
            g = biggest(g)
            if g is not None and g.area > 9.0 and g.distance(LineString([tuple(p0), tuple(p1)])) < 0.3:
                out.append(Lot(g, (p0, p1, nrm), kind))
                taken = g if taken is None else taken.union(g)
            s += w + (rng.uniform(0.0, 0.5) if rng.random() < 0.25 else 0.0)
    return out, taken


def biggest(g):
    if g.is_empty: return None
    if g.geom_type == "Polygon": p = g
    elif hasattr(g, "geoms"):
        ps = [x for x in g.geoms if x.geom_type == "Polygon"]
        if not ps: return None
        p = max(ps, key=lambda x: x.area)
    else: return None
    p = p.simplify(0.25)
    if p.is_empty or p.geom_type != "Polygon": return None
    return Polygon(p.exterior)


def make_lots(rng):
    R = road_geoms()
    region = plate_poly(0.78)
    for k in ("rw", "rs", "ew", "er", "ns", "east", "park"): region = region.difference(R[k])
    region = region.difference(ARC_BUF)
    lots = []; taken = None
    # 1) 아케이드 앞 가게 (양쪽)
    for key, pts in ARCS:
        for side in (1, -1):
            ls, taken = frontage_lots(pts, side, rng, region, taken, "arc")
            lots += ls
    # 2) 길 앞 가게
    for line, side_list, off in ((ROAD_W, (1, -1), 3.5), (ROAD_S, (1, -1), 3.3), (EAST_WALK, (1,), 2.5), (ROAD_NS, (1, -1), 2.9)):
        for side in side_list:
            ls, taken = frontage_lots(line, side, rng, region, taken, "road", depth=(8.0, 14.0), off=off, wid=(4.0, 8.0))
            lots += ls
    # 3) 나머지 채우기 (아케이드 방향으로 기운 격자, 칸마다 조금씩 다른 크기·틈)
    rest = region.difference(taken.buffer(0.35))
    ang = math.atan2(-(S_ARC[-1][1] - S_ARC[0][1]), S_ARC[-1][0] - S_ARC[0][0])
    minx, minz, maxx, maxz = region.bounds
    gx = 9.0; gz = 10.5
    for i in range(int((maxx - minx) / gx) + 4):
        for j in range(int((maxz - minz) / gz) + 4):
            x0 = minx - 10 + i * gx + rng.uniform(-0.4, 0.4); z0 = minz - 10 + j * gz + rng.uniform(-0.4, 0.4)
            w = gx - rng.uniform(0.5, 1.4); h = gz - rng.uniform(0.5, 1.6)
            cell = affinity.rotate(sbox(x0, z0, x0 + w, z0 + h), -math.degrees(ang), origin=(0, 0))
            g = biggest(cell.intersection(rest))
            if g is not None and g.area > 14.0: lots.append(Lot(g, None, "bg"))
    return lots, R


def ring_of(poly):
    pts = list(poly.exterior.coords)[:-1]
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a < 0: pts = pts[::-1]          # (x, z) 에서 반시계(= 위에서 볼 때 시계) 로 맞춤
    return pts


def water_tank(m, x, z, y, r, h, col):
    m.box((x, y, z), (r * 1.6, 0.42, r * 1.6), C["steel"])                    # 철 받침
    m.cyl((x, z), r, r, y + 0.42, y + 0.42 + h, col, seg=7, top=tone(col, 3, 0.1))


def building(m, lot, rng, union_all, idx):
    pts = ring_of(lot.poly); n = len(pts)
    far = lot.kind == "bg" and ARC_LINES.distance(lot.poly) > 22.0
    near_gate = GATE_ZONE.distance(lot.poly) < 1.0
    if lot.kind == "arc": fl = 2                                                  # 골목 가게: 2층 (지붕선 6.8 m = 아치 처마)
    elif lot.kind == "road": fl = rng.choice([1, 2, 2, 3, 3])
    else: fl = rng.choice([1, 2, 2, 2, 3])
    if near_gate: fl = min(fl, 2)                                                  # 정문 둘레는 낮게 (지도 카메라에서 정문이 가리지 않게)
    h = 3.4 + (fl - 1) * 2.95 + 0.45
    wall = tone(WALLS[int(rng.integers(len(WALLS)))], idx, 0.04)
    roofc = tone(ROOFS[int(rng.integers(len(ROOFS)))], idx * 3, 0.05)
    if lot.kind != "arc":                                                          # 뒷 시가지는 흐리게 (아케이드가 주인공)
        wall = mix(wall, H("#cbc6bc"), 0.5); roofc = mix(roofc, H("#a3a69f"), 0.6 if far else 0.45)
    # 낮은 함석 박공 지붕 (네모에 가까운 1~2층 집 일부)
    mrr = lot.poly.minimum_rotated_rectangle
    gable = fl <= 2 and lot.kind != "arc" and lot.poly.area / max(mrr.area, 1e-6) > 0.9 and rng.random() < 0.35
    # 벽
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        m.quad(V(p[0], -0.3, p[1]), V(q[0], -0.3, q[1]), V(q[0], h, q[1]), V(p[0], h, p[1]), tone(wall, idx * 7 + i, 0.03))
    # 옥상
    if gable:
        rc = list(mrr.exterior.coords)[:4]
        e0, e1 = math.dist(rc[0], rc[1]), math.dist(rc[1], rc[2])
        if e0 < e1: rc = rc[1:] + rc[:1]
        A, B, Cc, D = [np.array(p) for p in rc]            # A-B 긴 변
        ridge0, ridge1 = (A + D) / 2, (B + Cc) / 2; rh = h + 0.12 * math.dist(A, D) + 0.3
        ov = 0.25
        for (p0, p1) in ((A, B), (D, Cc)):
            m.quad(V(p0[0], h, p0[1]), V(p1[0], h, p1[1]), V(ridge1[0], rh, ridge1[1]), V(ridge0[0], rh, ridge0[1]), roofc)
        m.tri(V(A[0], h, A[1]), V(ridge0[0], rh, ridge0[1]), V(D[0], h, D[1]), wall)
        m.tri(V(B[0], h, B[1]), V(Cc[0], rh, Cc[1]), V(ridge1[0], rh, ridge1[1]), wall)
        m.beam(V(ridge0[0], rh + 0.03, ridge0[1]), V(ridge1[0], rh + 0.03, ridge1[1]), 0.22, 0.08, dk(roofc, 0.85))
        top = None
    else:
        for a, b, c in earclip(pts):
            m.tri(V(pts[a][0], h, pts[a][1]), V(pts[b][0], h, pts[b][1]), V(pts[c][0], h, pts[c][1]), roofc)
        if lot.kind != "bg" and rng.random() < 0.6:                                     # 난간 턱 (윗면 띠)
            inner = lot.poly.buffer(-0.22, join_style=2)
            if not inner.is_empty and inner.geom_type == "Polygon" and len(inner.exterior.coords) == n + 1:
                ip = ring_of(inner)
                for i in range(n):
                    p, q = pts[i], pts[(i + 1) % n]
                    m.quad(V(p[0], h + 0.35, p[1]), V(q[0], h + 0.35, q[1]), V(q[0], h, q[1]), V(p[0], h, p[1]), tone(wall, idx, 0.06))
        top = h
    # 바깥으로 열린 벽의 창 (뒤·옆 이웃과 붙은 벽은 창 없음)
    for i in range(n):
        p, q = np.array(pts[i]), np.array(pts[(i + 1) % n]); L = float(np.linalg.norm(q - p))
        if L < 2.2: continue
        d = (q - p) / L; out = np.array([d[1], -d[0]])                         # 반시계 고리 → 바깥 = 오른쪽
        mid = (p + q) / 2
        if lot.front is not None and abs(out @ lot.front[2]) > 0.9 and np.linalg.norm(mid - (lot.front[0] + lot.front[1]) / 2) < L * 0.6 + 1.0:
            shopfront(m, p, q, d, out, fl, h, rng, idx, lot.kind); continue
        probe = Point(*(mid + out * 1.2))
        if union_all.contains(probe): continue
        if far:                                                                  # 먼 뒷집: 창 한 줄만 (흐린 색)
            if L > 4.0:
                yb = 1.3 + (fl - 1) * 2.95; a0 = p + d * 0.8 + out * 0.02; a1 = q - d * 0.8 + out * 0.02
                m.quad(V(a0[0], yb, a0[1]), V(a1[0], yb, a1[1]), V(a1[0], yb + 1.0, a1[1]), V(a0[0], yb + 1.0, a0[1]), C["win2"])
            continue
        nw = max(1, int(L / 2.6))
        for f in range(fl):
            yb = 1.0 + f * 2.95 + (0.3 if f == 0 else 0.0)
            if nw >= 3 and Hh(idx, i, f) < 0.5:                                  # 넓은 벽: 띠창 한 줄 (가벼움)
                a0 = p + d * 0.7 + out * 0.02; a1 = q - d * 0.7 + out * 0.02
                m.quad(V(a0[0], yb, a0[1]), V(a1[0], yb, a1[1]), V(a1[0], yb + 1.2, a1[1]), V(a0[0], yb + 1.2, a0[1]), C["win"] if f % 2 else C["win2"])
                continue
            for k in range(nw):
                if Hh(idx, i, f, k) < 0.25: continue
                c = p + d * (L * (k + 0.5) / nw) + out * 0.02; ww = min(1.3, L / nw - 0.6)
                a0 = c - d * ww / 2; a1 = c + d * ww / 2
                m.quad(V(a0[0], yb, a0[1]), V(a1[0], yb, a1[1]), V(a1[0], yb + 1.25, a1[1]), V(a0[0], yb + 1.25, a0[1]), C["win"] if (f + k) % 2 else C["win2"])
    # 옥상 잡동사니
    if top is not None:
        pin = lot.poly.buffer(-0.9)
        if not pin.is_empty and pin.area > 2.0:
            cx, cz = pin.representative_point().coords[0]; minx, minz, maxx, maxz = pin.bounds
            for t in range(0 if far else int(rng.integers(0, 2) if lot.kind == "bg" else rng.integers(1, 3))):
                for _ in range(6):
                    x, z = rng.uniform(minx, maxx), rng.uniform(minz, maxz)
                    if pin.contains(Point(x, z)): break
                else: continue
                r = rng.random()
                if r < 0.16:
                    col = [C["tank_w"], C["tank_b"], C["tank_g"], C["tank_s"]][int(rng.integers(4))]
                    water_tank(m, x, z, top, float(rng.uniform(0.45, 0.8)), float(rng.uniform(0.9, 1.5)), col)
                elif r < 0.62:
                    w = rng.uniform(1.6, 3.0); dd = rng.uniform(1.4, 2.5)
                    m.box((x, top, z), (w, 2.1, dd), C["shed"] if rng.random() < 0.5 else C["shed2"], yaw=rng.uniform(0, 3.14),
                          top=[C["tarp"], C["tank_g"], C["shed2"]][int(rng.integers(3))])
                elif r < 0.82:
                    for k in range(int(rng.integers(1, 3))):
                        m.box((x + k * 0.9, top, z), (0.8, 0.6, 0.32), C["acbody"])
                else:
                    w = rng.uniform(1.5, 3.2); dd = rng.uniform(1.2, 2.6)
                    m.box((x, top, z), (w, 0.05, dd), C["tarp"] if rng.random() < 0.6 else C["tarp2"], yaw=rng.uniform(0, 3.14))


def slab(m, c, d, out, w, y0, y1, dep, col):
    """앞·위·양끝만 있는 얇은 상자 (뒤·밑은 벽에 붙어 안 보임) — 간판용."""
    a0, a1 = c - d * w / 2, c + d * w / 2; b0, b1 = a0 + out * dep, a1 + out * dep
    m.quad(V(b0[0], y0, b0[1]), V(b1[0], y0, b1[1]), V(b1[0], y1, b1[1]), V(b0[0], y1, b0[1]), col)
    m.quad(V(a0[0], y1, a0[1]), V(b0[0], y1, b0[1]), V(b1[0], y1, b1[1]), V(a1[0], y1, a1[1]), dk(col, 0.92))
    m.quad(V(a0[0], y0, a0[1]), V(b0[0], y0, b0[1]), V(b0[0], y1, b0[1]), V(a0[0], y1, a0[1]), dk(col, 0.85))
    m.quad(V(b1[0], y0, b1[1]), V(a1[0], y0, a1[1]), V(a1[0], y1, a1[1]), V(b1[0], y1, b1[1]), dk(col, 0.85))


def shopfront(m, p, q, d, out, fl, h, rng, idx, kind):
    """가게 앞면: 열린 1층(어두운 안쪽·셔터 통·간판 띠) + 위층 창 + 세로 간판."""
    L = float(np.linalg.norm(q - p)); o = out * 0.03
    def Q(s0, s1, y0, y1, col, off=0.03):
        a, b = p + d * s0 + out * off, p + d * s1 + out * off
        m.quad(V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1]), col)
    Q(0.25, L - 0.25, 0.0, 2.55, C["shopin"] if idx % 3 else C["shopin2"])                   # 열린 가게 안
    Q(0.25, L - 0.25, 2.55, 2.85, C["shutter"])                                            # 셔터 통
    sc = C[SIGNS[int(rng.integers(len(SIGNS)))]]
    c = p + d * (L / 2); yaw = math.atan2(-d[1], d[0])                                    # 간판 띠 (튀어나온 상자)
    slab(m, c, d, out, L - 0.2, 2.9, 3.65, 0.3, sc)
    wc = C["swhite"] if sc is not C["swhite"] else C["sky_blue"]
    e = c + out * 0.31; w2 = (L - 0.2) * 0.55                                              # 글자 자리 (비움)
    m.quad(V(e[0] - d[0] * w2 / 2, 3.07, e[1] - d[1] * w2 / 2), V(e[0] + d[0] * w2 / 2, 3.07, e[1] + d[1] * w2 / 2),
           V(e[0] + d[0] * w2 / 2, 3.47, e[1] + d[1] * w2 / 2), V(e[0] - d[0] * w2 / 2, 3.47, e[1] - d[1] * w2 / 2), mix(sc, wc, 0.55))
    if kind == "road" and rng.random() < 0.55:                                             # 길 쪽: 차양
        ac = [C["sred"], C["sky_blue"], C["sgreen"], C["sorange"], C["awn"]][int(rng.integers(5))]
        a0, a1 = p + d * 0.2 + out * 0.3, p + d * (L - 0.2) + out * 0.3
        b0, b1 = a0 + out * 1.3, a1 + out * 1.3
        m.quad(V(a0[0], 2.75, a0[1]), V(a1[0], 2.75, a1[1]), V(b1[0], 2.3, b1[1]), V(b0[0], 2.3, b0[1]), ac)
    if kind == "arc":                                                                      # 골목 안: 짧은 차양 + 과일·채소 상자 좌판
        ac = [C["sred"], C["sky_blue"], C["sgreen"], C["sorange"], C["syel"], C["awn"]][int(rng.integers(6))]
        a0, a1 = p + d * 0.2 + out * 0.3, p + d * (L - 0.2) + out * 0.3
        b0, b1 = a0 + out * 0.9, a1 + out * 0.9
        m.quad(V(a0[0], 2.85, a0[1]), V(a1[0], 2.85, a1[1]), V(b1[0], 2.45, b1[1]), V(b0[0], 2.45, b0[1]), ac)
        if rng.random() < 0.8:
            g = [C["crate"], C["crate2"], C["table"]][int(rng.integers(3))]
            fc = C[["fruit_o", "fruit_r", "fruit_y", "fruit_g", "fruit_o", "fruit_r"][int(rng.integers(6))]]
            e = p + d * (L / 2) + out * 0.6
            m.box((e[0], 0.0, e[1]), (L - 0.7, 0.7, 0.75), g, yaw=yaw, top=fc)                     # 상자 줄 (윗면 = 과일 색)
            for k in range(2):                                                                   # 소복한 더미 둘
                fc2 = C[["fruit_o", "fruit_r", "fruit_y", "fruit_g"][int(rng.integers(4))]]
                e2 = p + d * (L * (0.3 + 0.4 * k)) + out * 0.6
                m.cyl((e2[0], e2[1]), 0.32, 0.08, 0.7, 0.93, fc2, seg=5, cap=False)
    for f in range(1, fl):                                                                 # 위층 창
        yb = 3.4 + (f - 1) * 2.95 + 0.75
        nw = max(1, int(L / 2.4))
        for k in range(nw):
            cc = (L * (k + 0.5) / nw); ww = min(1.5, L / nw - 0.5)
            Q(cc - ww / 2, cc + ww / 2, yb, yb + 1.3, C["win"] if (f + k) % 2 else C["win2"], 0.03)
        if kind == "road" and f == 1 and rng.random() < 0.5:                              # 2층 간판 (벽에 붙인 판)
            Q(0.2, L - 0.2, yb + 1.45, yb + 2.05, C[SIGNS[int(rng.integers(len(SIGNS)))]], 0.06)
    if fl >= 2 and rng.random() < 0.4:                                                     # 세로 간판
        e = p + d * (0.35 if rng.random() < 0.5 else L - 0.35) + out * 0.45
        m.box((e[0], 3.6, e[1]), (0.18, min(h - 4.0, 3.6) if h > 5.0 else 1.2, 0.75), C[SIGNS[int(rng.integers(len(SIGNS)))]], yaw=yaw + math.pi / 2)


# ── 과일 좌판·등 (정문·북동쪽 끝) ────────────────────────────────────────────
def fruit_stalls(m, rng):
    for (pts, s0, s1) in ((S_ARC, -22.0, -1.0), (N_ARC, -24.0, -3.0), (N_ARC, 2.0, 16.0)):
        Lf = LineString(pts); s0 = Lf.length + s0 if s0 < 0 else s0; s1 = Lf.length + s1 if s1 < 0 else s1
        s = s0
        while s < s1:
            p = np.array(Lf.interpolate(s).coords[0]); p2 = np.array(Lf.interpolate(s + 0.5).coords[0]); d = (p2 - p) / np.linalg.norm(p2 - p)
            nrm = np.array([-d[1], d[0]]); yaw = math.atan2(-d[1], d[0])
            for side in (1, -1):
                if rng.random() < 0.3: continue
                c = p + nrm * side * (FRONT - 1.05); w = rng.uniform(1.6, 2.6)
                m.box((c[0], 0.0, c[1]), (w, 0.62, 1.0), C["table"], yaw=yaw)
                m.box((c[0], 0.62, c[1]), (w - 0.1, 0.16, 0.9), C["crate2"] if rng.random() < 0.5 else C["crate"], yaw=yaw)
                for k in range(int(w / 0.8)):                                     # 과일 더미 (주황·빨강·노랑)
                    e = c + d * (-w / 2 + 0.45 + k * 0.8) - nrm * side * 0.05
                    col = C[["fruit_o", "fruit_r", "fruit_o", "fruit_y", "fruit_g", "fruit_r"][int(rng.integers(6))]]
                    m.cyl((e[0], e[1]), 0.36, 0.1, 0.78, 1.0, col, seg=5)
                l = c - nrm * side * 0.2
                m.cyl((l[0], l[1]), 0.21, 0.21, 2.15, 2.5, C["lamp"], seg=6)                 # 둥근 흰 등
            s += rng.uniform(4.2, 6.0)


# ── '푸성귀전' 청동 조각 (상인과 채소 바구니) ──────────────────────────────────
BRONZE = H("#6f5534"); BRONZE2 = H("#86693f"); BRONZE3 = H("#5a4429")


def vendor(m, c, f, s, rng, seated=True):
    """쪼그려 앉은 상인 한 사람 (청동): 몸·머릿수건·팔·바구니. c = 자리, f = 앞 방향, s = 옆 방향."""
    def P(a, b, y): q = c + f * a + s * b; return V(q[0], y, q[1])
    yaw = math.atan2(-s[1], s[0])
    y0 = 0.4                                                                         # 받침돌 위
    if seated:
        m.box((c[0] + f[0] * 0.12, y0, c[1] + f[1] * 0.12), (0.5, 0.32, 0.5), BRONZE3, yaw=yaw)    # 접은 다리·치마
        m.cyl((c[0], c[1]), 0.2, 0.15, y0 + 0.25, y0 + 0.75, BRONZE, seg=7)              # 몸
        hy = y0 + 0.75
    else:
        for b in (-0.1, 0.1): m.beam(P(0, b, y0), P(0, b, y0 + 0.75), 0.12, 0.12, BRONZE3)
        m.cyl((c[0], c[1]), 0.22, 0.16, y0 + 0.7, y0 + 1.35, BRONZE, seg=7)
        hy = y0 + 1.35
    m.cyl((c[0], c[1]), 0.07, 0.07, hy, hy + 0.08, BRONZE, seg=6)                        # 목
    m.cyl((c[0], c[1]), 0.1, 0.13, hy + 0.06, hy + 0.2, BRONZE2, seg=7, cap=False)       # 얼굴·머리
    m.cyl((c[0], c[1]), 0.13, 0.0, hy + 0.2, hy + 0.34, BRONZE2, seg=7, cap=False)       # 머릿수건
    for b in (-1, 1):                                                                # 팔: 바구니 쪽으로
        m.beam(P(0.0, b * 0.17, hy - 0.08), P(0.3, b * 0.12, hy - 0.4), 0.08, 0.08, BRONZE)
    bq = c + f * 0.55
    m.cyl((bq[0], bq[1]), 0.24, 0.3, y0, y0 + 0.25, BRONZE3, seg=8)                     # 바구니
    for k in range(4):                                                               # 담긴 채소 덩이
        a = k * 1.57 + rng.uniform(0, 0.5); e = bq + np.array([math.cos(a), math.sin(a)]) * 0.12
        m.cyl((e[0], e[1]), 0.1, 0.03, y0 + 0.25, y0 + 0.4, BRONZE2, seg=5)


def sculpture(m, rng):
    """정문 앞마당 '푸성귀전' 청동 조각: 화강석 낮은 받침 위에 앉은 상인 둘·선 상인 하나와 채소 바구니."""
    e = np.array(S_ARC[-1]); d = e - np.array(S_ARC[-2]); d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
    c = e + d * 4.2 - nrm * 2.6                                                      # 정문 바깥, 골목 남쪽 가장자리 (길을 막지 않게)
    yaw = math.atan2(-d[1], d[0])
    m.box((c[0], 0.0, c[1]), (2.6, 0.4, 1.6), H("#a9a69e"), yaw=yaw, top=H("#b8b5ad"))  # 받침돌
    f = nrm.copy()                                                                   # 골목 가운데를 보게
    vendor(m, c - d * 0.75 - f * 0.25, f, d, rng)
    vendor(m, c + d * 0.55 - f * 0.3, f, d, rng)
    vendor(m, c - d * 0.05 + f * 0.45, -d, f, rng, seated=False)


# ── 땅·길·차 ─────────────────────────────────────────────────────────────────
def ground(m, R):
    th = np.linspace(0, 2 * math.pi, 73); rs = np.concatenate([np.linspace(0, 0.86, 6), np.linspace(0.9, 1.0, 4)])
    def col(x, z, t):
        base = mix(C["gap"], C["walk2"], 0.4 * _soft(x * 1.5, z * 1.5, 0.7))
        return mix(base, MAPBG, float(np.clip((t - 0.86) / 0.14, 0, 1)) ** 1.3 * 0.92)
    def P(i, j):
        r = plate_r(th[j]) * rs[i]; x, z = PC[0] + r * math.cos(th[j]), PC[1] + r * math.sin(th[j])
        y = -(0.9 * ((rs[i] - 0.86) / 0.14) ** 1.5 if rs[i] > 0.86 else 0)
        return V(x, y, z), rs[i]
    for i in range(len(rs) - 1):
        for j in range(len(th) - 1):
            q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]
            n0 = len(m.p)
            for p, t in q: m.p.append(p); m.c.append(col(p[0], p[2], t))
            if i == 0: m.i += [n0, n0 + 2, n0 + 3]
            else: m.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]
    clip = plate_poly(0.9)
    def paint(geom, y, colf):
        g = geom.intersection(clip)
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            if p.is_empty or p.geom_type != "Polygon": continue
            p = Polygon(p.exterior).simplify(0.2)
            if p.is_empty or p.geom_type != "Polygon": continue
            pts = ring_of(p)
            for a, b, c in earclip(pts):
                cx = (pts[a][0] + pts[b][0] + pts[c][0]) / 3; cz = (pts[a][1] + pts[b][1] + pts[c][1]) / 3
                m.tri(V(pts[a][0], y, pts[a][1]), V(pts[b][0], y, pts[b][1]), V(pts[c][0], y, pts[c][1]), colf(cx, cz))
    asph = lambda x, z: mix(C["asph"], C["asph2"], _soft(x * 2, z * 2, 0.6))
    paint(unary_union([R["east"], R["er"]]), 0.025, asph)
    paint(unary_union([R["rw"], R["rs"], R["ns"]]), 0.03, asph)
    paint(R["park"], 0.03, asph)
    paint(R["ew"], 0.06, lambda x, z: mix(C["walk"], C["curb"], 0.3 * _soft(x * 3, z * 3, 0.5)))
    # 길 가운데 선 / 차선
    def dashes(line, y, col, w=0.15, on=3.0, off=3.0, solid=False):
        Ls = LineString(line); s = 0.0
        while s < Ls.length - 0.5:
            a = Ls.interpolate(s).coords[0]; b = Ls.interpolate(min(Ls.length, s + (Ls.length if solid else on))).coords[0]
            if clip.contains(Point(a)) and clip.contains(Point(b)):
                m.beam(V(a[0], y, a[1]), V(b[0], y, b[1]), w, 0.01, col)
            s += (Ls.length if solid else on + off)
    dashes(ROAD_W, 0.045, C["lane"], on=2.5, off=4.0)
    dashes(ROAD_S, 0.045, C["lane"], on=2.5, off=4.0)
    for off in (-1.7, 1.7):
        dashes(LineString(EAST_ROAD).parallel_offset(off * 2.0, "left").coords, 0.04, C["lane"], on=3.0, off=5.0)
    dashes(EAST_ROAD, 0.04, C["lane_y"], w=0.25, solid=True)
    # 우현로 보도 연석
    ln = LineString(EAST_WALK).parallel_offset(2.4, "left")
    dashes(list(ln.coords), 0.12, C["curb"], w=0.25, solid=True)


def car(m, x, z, yaw, col):
    m.box((x, 0.22, z), (4.3, 0.75, 1.75), col, yaw=yaw)
    m.box((x - 0.2 * math.cos(yaw), 0.97, z + 0.2 * math.sin(yaw)), (2.3, 0.6, 1.6), C["carw"], yaw=yaw, top=col)
    for su in (-1.35, 1.35):
        for sv in (-0.8, 0.8):
            px = x + su * math.cos(yaw) + sv * math.sin(yaw); pz = z - su * math.sin(yaw) + sv * math.cos(yaw)
            m.box((px, 0.0, pz), (0.6, 0.45, 0.22), C["tire"], yaw=yaw)


def street_props(m, rng):
    cols = [C["car1"], C["car2"], C["car3"], C["car4"], C["car1"], C["car3"]]
    for (line, off, n, s0) in ((ROAD_W, 2.0, 5, 8.0), (ROAD_S, -2.0, 6, 10.0), (EAST_ROAD, 4.5, 4, 95.0)):
        Ls = LineString(line)
        for k in range(n):
            s = s0 + k * rng.uniform(9.0, 16.0)
            if s > Ls.length - 3: break
            a = np.array(Ls.interpolate(s).coords[0]); b = np.array(Ls.interpolate(s + 1.0).coords[0]); d = (b - a) / np.linalg.norm(b - a)
            nrm = np.array([-d[1], d[0]]); p = a + nrm * off
            if not plate_poly(0.82).contains(Point(*p)): continue
            car(m, p[0], p[1], math.atan2(-d[1], d[0]), cols[int(rng.integers(len(cols)))])
    # 우현로 보도 가로수·전봇대
    Ls = LineString(EAST_WALK)
    for k in range(9):
        s = 6.0 + k * 10.5
        if s > Ls.length: break
        a = np.array(Ls.interpolate(s).coords[0]); b = np.array(Ls.interpolate(s + 1).coords[0]); d = (b - a) / np.linalg.norm(b - a)
        p = a + np.array([-d[1], d[0]]) * 1.3
        if not plate_poly(0.85).contains(Point(*p)) or ARC_BUF.distance(Point(*p)) < 2.5: continue
        if k % 2 == 0:
            m.cyl((p[0], p[1]), 0.15, 0.12, 0.0, 3.2, C["trunk"], seg=6)
            blob(m, p[0], 4.4, p[1], 1.7, C["tree"] if k % 4 else C["tree2"], seg=7)
        else:
            m.cyl((p[0], p[1]), 0.17, 0.14, 0.0, 9.0, C["pole"], seg=6)
            m.box((p[0], 8.2, p[1]), (1.6, 0.12, 0.12), C["pole"], yaw=math.atan2(-d[1], d[0]) + math.pi / 2)
    # 버스 정류장 '신포시장' (OSM 정류장 자리 가까이, 보도 위)
    a = np.array(Ls.interpolate(Ls.project(Point(69.6, 28.3))).coords[0]); b = np.array(Ls.interpolate(Ls.project(Point(69.6, 28.3)) + 1).coords[0])
    d = (b - a) / np.linalg.norm(b - a); nrm = np.array([-d[1], d[0]]); c = a + nrm * 0.6; yaw = math.atan2(-d[1], d[0])
    m.box((c[0], 2.45, c[1]), (4.2, 0.12, 1.6), C["sky_blue"], yaw=yaw)
    for su in (-1.9, 1.9):
        e = c + d * su - nrm * 0.6; m.cyl((e[0], e[1]), 0.06, 0.06, 0.0, 2.45, C["steel"], seg=6)
    e = c - nrm * 0.7; m.box((e[0], 0.4, e[1]), (4.0, 1.9, 0.05), C["win2"], yaw=yaw)


def build():
    rng = np.random.default_rng(1970)
    lots, R = make_lots(rng)
    union_all = unary_union([l.poly for l in lots]).buffer(0.3)
    m = Mesh()                                      # 큰 평면은 굽기 단계가 필요한 만큼 나눠요
    for key, pts in ARCS: arcade(m, key, pts, rng)
    arch_end(m, S_ARC[-1], np.array(S_ARC[-1]) - np.array(S_ARC[-2]), big=True)
    arch_end(m, S_ARC[0], np.array(S_ARC[0]) - np.array(S_ARC[1]))
    arch_end(m, N_ARC[0], np.array(N_ARC[0]) - np.array(N_ARC[1]))
    arch_end(m, N_ARC[-1], np.array(N_ARC[-1]) - np.array(N_ARC[-2]))
    fruit_stalls(m, rng)
    sculpture(m, rng)
    for k, lot in enumerate(lots): building(m, lot, rng, union_all, k)
    street_props(m, rng)
    print("lots", len(lots), "tris", len(m.i) // 3)
    g = Mesh(); ground(g, R)
    n0 = len(m.p); m.p = list(m.p) + list(g.p); m.c = list(m.c) + list(g.c); m.i = list(m.i) + [n0 + i for i in g.i]
    crop = os.environ.get("CROP")
    if crop:
        cx, cz, cr = map(float, crop.split(","))
        P = np.array(m.p, float); I = np.array(m.i).reshape(-1, 3); cen = P[I].mean(1)
        keep = np.hypot(cen[:, 0] - cx, cen[:, 2] - cz) < cr; m.i = I[keep].ravel().tolist()
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "sinpo-market", "sinpo-market.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    m = build()
    print("tris", len(m.i) // 3)
    os.environ.setdefault("GLB_BAKE_LMAX", "5.0")          # 넓은 판을 굽기 단계가 너무 잘게 나누지 않게 (파일 크기)
    save_small(m, out, "sinpo-market")
