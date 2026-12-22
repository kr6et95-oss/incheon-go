"""무의도 해상관광탐방로(인천 중구 무의동, 하나개해수욕장 남쪽 호룡곡산 절벽 아래)를 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

바다 위 나무 데크 산책길을 OpenStreetMap 선 그대로(실제 미터, 지도 방향 그대로) 따라 만들었어요.
  - 데크: OSM way 1298669946(바다 위 본체, 약 816 m) → 1298669945 → 1298669942 → 1298669941(하나개 쪽 다리) 를 이은 약 976 m.
    폭 2.4 m, 바다(지도 물 높이 0) 위 약 3.2 m. 회갈색으로 바랜 가로 널, 양쪽 갈색 테두리 판, 아래 가운데 한 줄 둥근 회색 기둥(약 7 m 간격)과
    기둥머리 가로보·세로 거더, 높이 1.1 m 난간(네모 갈색 나무 기둥 + 나무 손잡이 + 은회색 철망 판), 주황 구명환(약 70 m 마다),
    바다 쪽으로 내민 쉼터 데크 네 곳(긴 의자·안내판, 글자 없음).
  - 뒤(뭍 쪽) 절벽 띠: OSM 해안선(way 22785996)을 발치로 삼아 호룡곡산 자락의 주황·적갈색 바위 절벽(결 무늬), 그 위 소나무 숲.
    산 전체가 아니라 데크 뒤 수십 m 띠만 만들고 뒤쪽은 낮춰 지도 숲으로 이어지게 했어요.
  - 이름난 바위(한국관광공사 소개: 사자바위·자매바위·해식동굴, 탐방로 안내 순서: 사자바위 → … → 망부석(자매바위) → 두꺼비바위 → 총석정 → 해식동굴 → 부처바위):
    북쪽 들머리 가까이 웅크린 사자 모양 바위, 가운데쯤 나란히 선 두 바위(자매바위)와 망부석, 남쪽에 두꺼비바위, 육각 기둥 바위(총석정),
    절벽 아래 아치 모양 해식동굴. 정확한 자리는 자료가 없어 안내 순서대로 어림했어요. 갯바위도 흩어 놓았어요.
  - 북쪽 하나개해변 들머리: 파란 철골 망루(감시탑)와 기둥 위 원두막 두 채(파란 벽, 빨간 틀) — 해변 안 자리는 어림.
  바다 물과 해변 모래는 지도에 맡기고 넣지 않았어요.

참고 자료:
  - 길·해안선·해변: OpenStreetMap way 1298669946, 1298669945, 1298669942, 1298669941, 1298669947, 22785996(해안선), 568437403(하나개해변),
    1055955317(갯벌) — © OpenStreetMap 기여자, ODbL. tools/ref/muuido-walkway-osm.json.
  - 생김새: 위키미디어 공용 "Muuido Banner.jpg"(flickr traveloriented, CC BY-SA 2.0: 파란 철골 탑·목재 데크 난간·주황 바위),
    "Cabana at Hanagae Beach, Muuido.jpg"(Ken Eckert, CC BY-SA 4.0: 파란 벽·빨간 틀 원두막). 해상 데크는 공용 사진이 없어
    한국관광공사 대한민국 구석구석 소개(바다 위 단주·나무 데크·철망 난간·구명환)와 위성 사진(Esri World Imagery, 눈으로만: 데크 선·쉼터·절벽 색)을 참고했어요.
  - 데크 폭·높이·기둥 간격은 어림값(공식 수치 없음).
좌표: 미터, x = 동쪽, y = 위(지도 물 높이 0), z = 남쪽. 원점 = 데크 전체 길이의 한가운데 = data/world.js center [126.40813, 37.37939].
  경위도 → 미터: x = (lon - 126.40813) × 111320·cos(37.3794°), z = -(lat - 37.37939) × 110540.
사용: python tools/make_muuido_walkway.py assets/muuido-walkway/muuido-walkway.glb
      (MUUI_CROP="x,z,r" 를 주면 그 둘레만 잘라 저장해요 — 가까이 보는 렌더 확인용)
"""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbkit import Mesh, save_small, save_tile_groups, hexcol, mix, _soft, leaf_clump, shade_, map_foliage, clump_mark
from figures import standing_person, SKIN, HAIR

H = hexcol
C = {k: H(v) for k, v in dict(
    plank="#9b8b77", plank2="#8c7d6a", plank3="#a99a85", gap="#5f5448", fascia="#6f4f37", fascia2="#5e422e",
    post="#6e4a32", post2="#5d3e2a", rail="#7d5639", mesh="#b9bfc3", mesh2="#a9afb4", meshf="#8e959a",
    pier="#a3a39e", pier2="#8f8f8a", girder="#5c6266", cap="#9a9a94",
    ring="#ef6c1f", ringw="#f4f1ea", bench="#8a6040", board="#3d5a7a", boardf="#6e4a32",
    rock1="#c2703c", rock2="#a3573a", rock3="#d49159", rock4="#8a7466", rock5="#6f5a4c", rockg="#7b7d78", wet="#4f4740",
    soil="#7d6a4f", grass="#6c8048", forest="#29492a", forest2="#41632f", forest3="#335529", pine1="#2f5a34", pine2="#3b6b3c", pine3="#466f3f", trunk="#8b4a2f",
    tower="#2d6fb8", tower2="#245c9c", towerw="#e9eef2", cab="#2f6db5", cab2="#2a62a3", cabr="#c4372b", cabroof="#3f86c8", win="#e9e6dc", glass="#9fb9c6",
    sand="#e3d2ae", shirt1="#e07a5f", shirt2="#3d5a80", shirt3="#81b29a",
).items()}
R = np.random.default_rng(2018)
MAPBG = H("#fff5e7")                                                         # 땅에 닿는 판의 바깥 끝이 스며드는 지도 바탕색 (make_baedari.MAPBG 와 같음)
LON0, LAT0 = 126.40813, 37.37939
KX, KY = 111320 * np.cos(np.radians(LAT0)), 110540.0
DECK_W, DECK_Y = 2.4, 3.2


def loc(g): return np.array([((p["lon"] - LON0) * KX, -(p["lat"] - LAT0) * KY) for p in g])   # (x, z)


OSM = json.load(open(os.path.join(HERE, "ref", "muuido-walkway-osm.json"), encoding="utf-8"))
WAYS = {e["id"]: e for e in OSM["elements"] if e["type"] == "way"}
CHAIN = []
for wid in (1298669946, 1298669945, 1298669942, 1298669941):
    pts = loc(WAYS[wid]["geometry"])
    for p in pts:
        if not CHAIN or np.linalg.norm(p - CHAIN[-1]) > 0.5: CHAIN.append(p)
CHAIN = np.array(CHAIN)
COAST = loc(WAYS[22785996]["geometry"])


def P3(xz, y): return np.array([xz[0], y, xz[1]], float)


def tile(s0, s1, y0, y1, col, rects):
    """한 면을 겹치지 않는 칸으로 (뒤 rect 가 앞 rect 를 덮어요) — 무늬를 몇 cm 띄워 겹치면 게임에서 깜빡여서요."""
    ys = sorted({y0, y1} | {v for r in rects for v in (r[2], r[3]) if y0 < v < y1}); cells = []
    for j in range(len(ys) - 1):
        ya, yb = ys[j], ys[j + 1]; yc = (ya + yb) / 2; rr = [r for r in rects if r[2] < yc < r[3]]
        ss = sorted({s0, s1} | {v for r in rr for v in (r[0], r[1]) if s0 < v < s1})
        for i in range(len(ss) - 1):
            sc = (ss[i] + ss[i + 1]) / 2; c = col
            for r in rr:
                if r[0] < sc < r[1]: c = r[4]
            cells.append((ss[i], ss[i + 1], ya, yb, c))
    return cells
def tone(col, k, amt=0.05):
    h = ((int(k) * 2654435761) & 0xffffffff) / 0xffffffff - 0.5
    return [float(np.clip(c * (1 + amt * h), 0, 1)) for c in col]
def dk(col, f=0.85): return [c * f for c in col]


class Path:
    """꺾은선 + 맞춤(마이터) 옆선. at(s, o) = 길이 s 지점에서 진행 방향 오른쪽 o m (꺾인 곳은 이등분선으로)."""
    def __init__(self, P):
        self.P = np.asarray(P, float); n = len(self.P)
        d = np.diff(self.P, axis=0); self.Ls = np.linalg.norm(d, axis=1); self.D = d / self.Ls[:, None]
        self.L = np.r_[0, np.cumsum(self.Ls)]; self.len = float(self.L[-1])
        Nn = np.stack([-self.D[:, 1], self.D[:, 0]], 1)          # 오른쪽 법선 (x,z): 북쪽(0,-1) → 동쪽(1,0)
        self.M = np.zeros((n, 2)); self.Mk = np.ones(n)
        for i in range(n):
            if i == 0: m_ = Nn[0]
            elif i == n - 1: m_ = Nn[-1]
            else:
                m_ = Nn[i - 1] + Nn[i]; m_ /= np.linalg.norm(m_)
                self.Mk[i] = 1.0 / max(np.dot(m_, Nn[i]), 0.5)
            self.M[i] = m_
    def seg(self, s): return int(np.clip(np.searchsorted(self.L, s, side="right") - 1, 0, len(self.P) - 2))
    def at(self, s, o=0.0):
        k = self.seg(s); t = (s - self.L[k]) / self.Ls[k]
        a = self.P[k] + self.M[k] * self.Mk[k] * o; b = self.P[k + 1] + self.M[k + 1] * self.Mk[k + 1] * o
        return a + (b - a) * t
    def dir(self, s): return self.D[self.seg(s)]
    def nrm(self, s): d = self.dir(s); return np.array([-d[1], d[0]])


PATH = Path(CHAIN)
SL = PATH.len


def deck_y(s):
    """데크 윗면 높이: 바다 위 3.2 m, 남쪽 끝·북쪽 뭍 쪽은 낮게."""
    y = DECK_Y
    if s < 30: y = 1.4 + (DECK_Y - 1.4) * np.clip(s / 30, 0, 1)
    if s > 760: y = DECK_Y - (DECK_Y - 2.0) * np.clip((s - 760) / 40, 0, 1)
    if s > SL - 25: y = 2.0 - 1.2 * np.clip((s - (SL - 25)) / 25, 0, 1)
    return float(y)


def stations(step):
    """꺾인 곳을 꼭 넣은 일정 간격 지점들."""
    out = []
    for k in range(len(PATH.P) - 1):
        a, b = PATH.L[k], PATH.L[k + 1]; n = max(1, int(np.ceil((b - a) / step)))
        out += list(np.linspace(a, b, n, endpoint=False))
    return np.array(out + [SL])


# ── 데크 ────────────────────────────────────────────────────────────────────
def deck(m):
    hw = DECK_W / 2
    ss = stations(1.5)
    for i in range(len(ss) - 1):                                        # 가로 널 (조금씩 다른 회갈색)
        s0, s1 = ss[i], ss[i + 1]; y0, y1 = deck_y(s0), deck_y(s1)
        col = tone([C["plank"], C["plank2"], C["plank3"]][(i * 7) % 3], i * 13, 0.07)
        col = mix(col, H("#b4aca0"), 0.15 * _soft(s0 * 2, 0, 3))
        m.quad(P3(PATH.at(s0, -hw), y0), P3(PATH.at(s1, -hw), y1), P3(PATH.at(s1, hw), y1), P3(PATH.at(s0, hw), y0), col)
    ss = stations(3.0)
    for i in range(len(ss) - 1):                                        # 테두리 판 (양옆) + 밑면
        s0, s1 = ss[i], ss[i + 1]; y0, y1 = deck_y(s0), deck_y(s1)
        for o in (-hw - 0.04, hw + 0.04):
            a, b = PATH.at(s0, o), PATH.at(s1, o)
            m.quad(P3(a, y0 + 0.03), P3(b, y1 + 0.03), P3(b, y1 - 0.3), P3(a, y0 - 0.3), C["fascia"] if o > 0 else C["fascia2"])


def under(m):
    """가운데 한 줄 둥근 기둥(약 7 m) + 기둥머리 가로보 + 데크 밑 거더 두 줄."""
    ss = stations(7.0)
    for k, s in enumerate(ss):
        p = PATH.at(s); y = deck_y(s) - 0.62; d = PATH.dir(s); n = PATH.nrm(s)
        m.cyl((p[0], p[1]), 0.3, 0.27, -0.6, y, tone(C["pier"], k, 0.06), seg=5, cap=False)
        e = d * 0.17; y0, y1 = y - 0.05, y + 0.33                                            # 기둥머리 가로보 (밑면 + 양 옆면)
        A, B = p - n * 1.35, p + n * 1.35
        m.quad(P3(A - e, y0), P3(B - e, y0), P3(B + e, y0), P3(A + e, y0), dk(C["cap"], 0.8))
        m.quad(P3(A + e, y0), P3(B + e, y0), P3(B + e, y1), P3(A + e, y1), C["cap"])
        m.quad(P3(B - e, y0), P3(A - e, y0), P3(A - e, y1), P3(B - e, y1), C["cap"])
        m.quad(P3(A - e, y0), P3(A + e, y0), P3(A + e, y1), P3(A - e, y1), dk(C["cap"], 0.9)); m.quad(P3(B + e, y0), P3(B - e, y0), P3(B - e, y1), P3(B + e, y1), dk(C["cap"], 0.9))
    ss = stations(7.0)
    for i in range(len(ss) - 1):
        s0, s1 = ss[i], ss[i + 1]
        for o in (-0.75, 0.75):
            a, b = PATH.at(s0, o), PATH.at(s1, o); y0, y1 = deck_y(s0) - 0.3, deck_y(s1) - 0.3
            m.quad(P3(a, y0), P3(b, y1), P3(b, y1 - 0.34), P3(a, y0 - 0.34), C["girder"])


def railing(m, bays):
    """높이 1.1 m 난간: 네모 갈색 기둥(약 2.4 m), 나무 손잡이, 은회색 철망 판(테두리 + 가운데 살)."""
    hw = DECK_W / 2 - 0.08
    ss = stations(5.0)
    for side in (-1, 1):
        o = side * hw
        for i, s in enumerate(ss):
            if side < 0 and any(b0 + 0.2 < s < b1 - 0.2 for b0, b1 in bays): continue       # 쉼터 입구는 난간 없이
            p = PATH.at(s, o); y = deck_y(s); d = PATH.dir(s); n = PATH.nrm(s); e1, e2 = d * 0.065, n * 0.065
            cs = [p - e1 - e2, p + e1 - e2, p + e1 + e2, p - e1 + e2]
            for j in range(4):
                if j == 2: continue                                                # 절벽(동쪽)을 보는 옆면은 거의 안 보여 빼요
                m.quad(P3(cs[j], y), P3(cs[(j + 1) % 4], y), P3(cs[(j + 1) % 4], y + 1.22), P3(cs[j], y + 1.22), C["post"] if j % 2 else C["post2"])
            m.quad(*[P3(c_, y + 1.22) for c_ in cs], C["post2"])                     # 기둥 머리는 손잡이(1.12 m) 위로 10 cm 나와요 (겹친 면 없게)
        for i in range(len(ss) - 1):
            s0, s1 = ss[i], ss[i + 1]
            if side < 0 and any(b0 + 0.2 < (s0 + s1) / 2 < b1 - 0.2 for b0, b1 in bays): continue
            a, b = PATH.at(s0, o), PATH.at(s1, o); y0, y1 = deck_y(s0), deck_y(s1)
            dv = (b - a) / max(np.linalg.norm(b - a), 1e-6) * 0.07
            a2, b2 = a + dv, b - dv
            nn = np.array([-dv[1], dv[0]]) / 0.07
            col = C["mesh"] if side > 0 else C["mesh2"]                                       # 철망 판 (가운데 세로살 하나)
            m.quad(P3(a2, y0 + 0.14), P3(b2, y1 + 0.14), P3(b2, y1 + 0.96), P3(a2, y0 + 0.96), col)
            w = 0.075                                                                         # 손잡이 (윗면 + 바깥 옆면)
            pa, pb = P3(a, y0 + 1.12), P3(b, y1 + 1.12); off = np.array([nn[0], 0, nn[1]]) * w
            m.quad(pa - off, pb - off, pb + off, pa + off, C["rail"])
            so = off * (1 if side > 0 else -1)
            m.quad(pa + so, pb + so, pb + so - [0, 0.1, 0], pa + so - [0, 0.1, 0], dk(C["rail"], 0.82))


def life_rings(m):
    """주황 구명환 (난간 기둥 사이, 흰 띠 넷) + 작은 보관대."""
    for k, s in enumerate(np.arange(45.0, SL - 40, 70.0)):
        side = 1 if k % 2 else -1
        p = PATH.at(s, side * (DECK_W / 2 + 0.04)); y = deck_y(s) + 0.6; d = PATH.dir(s); n = PATH.nrm(s) * side
        c = P3(p + n * 0.05, y); u = np.array([d[0], 0, d[1]]); v = np.array([0, 1.0, 0])
        nseg = 12; nv = np.array([n[0], 0, n[1]])
        for j in range(nseg):                                                            # 고리 (앞·뒤 판 + 바깥 테)
            a0, a1 = 2 * np.pi * j / nseg, 2 * np.pi * (j + 1) / nseg
            o0, o1 = (np.cos(a0) * u + np.sin(a0) * v), (np.cos(a1) * u + np.sin(a1) * v)
            col = C["ringw"] if j % 3 == 1 else C["ring"]
            m.quad(c + o0 * 0.2 + nv * 0.05, c + o1 * 0.2 + nv * 0.05, c + o1 * 0.34 + nv * 0.05, c + o0 * 0.34 + nv * 0.05, col)
            m.quad(c + o0 * 0.34 + nv * 0.05, c + o1 * 0.34 + nv * 0.05, c + o1 * 0.34 - nv * 0.03, c + o0 * 0.34 - nv * 0.03, dk(col, 0.85))
        b = p - n * 0.02; m.box((b[0], y + 0.32, b[1]), (0.5, 0.06, 0.12), C["post2"], yaw=float(np.arctan2(-d[1], d[0])))


def bays(m):
    """바다 쪽(왼쪽)으로 내민 쉼터 데크: 3.6 × 2.6 m, 난간·긴 의자·안내판(글자 없음)."""
    spans = []
    for s in (150.0, 395.0, 590.0, 705.0):
        s0, s1 = s - 1.8, s + 1.8; spans.append((s0, s1))
        d = PATH.dir(s); n = PATH.nrm(s); y = deck_y(s); hw = DECK_W / 2
        A, B = PATH.at(s0, -hw), PATH.at(s1, -hw); A2, B2 = A - n * 2.6, B - n * 2.6
        for k in range(9):                                                              # 널
            t0, t1 = k / 9, (k + 1) / 9
            m.quad(P3(A + (B - A) * t0, y), P3(A + (B - A) * t1, y), P3(A2 + (B2 - A2) * t1, y), P3(A2 + (B2 - A2) * t0, y), tone(C["plank"], k * 3, 0.07))
        for (a, b) in ((A, A2), (A2, B2), (B2, B)):                                      # 테두리·난간
            m.quad(P3(a, y + 0.02), P3(b, y + 0.02), P3(b, y - 0.3), P3(a, y - 0.3), C["fascia2"])
            L = np.linalg.norm(b - a); nn = int(np.ceil(L / 2.0))
            for j in range(nn + 1):
                q = a + (b - a) * j / nn; m.box((q[0], y, q[1]), (0.12, 1.12, 0.12), C["post"], top=C["post2"])
            m.quad(P3(a, y + 0.16), P3(b, y + 0.16), P3(b, y + 0.94), P3(a, y + 0.94), C["mesh"])
            m.beam(P3(a, y + 1.08), P3(b, y + 1.08), 0.14, 0.09, C["rail"])
        for q in (A2 + (B2 - A2) * 0.2, A2 + (B2 - A2) * 0.8):                           # 바깥 모서리 기둥
            m.cyl((q[0], q[1]), 0.26, 0.24, -0.6, y - 0.3, C["pier"], seg=8, cap=False)
        bc = (A + B) / 2 - n * 1.9; yaw = float(np.arctan2(-d[1], d[0]))                # 긴 의자 (바다를 봐요)
        m.box((bc[0], y + 0.42, bc[1]), (2.0, 0.06, 0.42), C["bench"], yaw=yaw)
        for u in (-0.8, 0.8):
            q = bc + d * u; m.box((q[0], y, q[1]), (0.08, 0.42, 0.38), C["post2"], yaw=yaw)
        q = bc + n * 0.25; m.box((q[0], y + 0.5, q[1]), (2.0, 0.4, 0.05), C["bench"], yaw=yaw)
        q = (A + B) / 2 - n * 0.15 + d * 1.2                                            # 안내판 (글자 없음)
        m.box((q[0], y, q[1]), (0.1, 1.0, 0.1), C["boardf"], yaw=yaw)
        m.box((q[0], y + 1.0, q[1]), (0.9, 0.6, 0.08), C["board"], yaw=yaw, top=C["boardf"])
    return spans


def end_steps(m):
    """남쪽 끝: 데크가 바위 기슭에 닿는 작은 콘크리트 터와 계단."""
    s = 0.0; p = PATH.at(s); d = PATH.dir(s); y = deck_y(s); yaw = float(np.arctan2(-d[1], d[0]))
    q = p - d * 2.2; m.box((q[0], 0.0, q[1]), (4.4, y, 3.4), H("#b9b4aa"), yaw=yaw, top=H("#a9a49a"))
    for k in range(6):
        q2 = p - d * (4.4 + k * 0.32); m.box((q2[0], 0.0, q2[1]), (0.34, y - 0.22 * (k + 1), 2.2), H("#aaa59b"), yaw=yaw)


# ── 바위 ─────────────────────────────────────────────────────────────────────
def rock(m, c, rad, yaw, seed, cols=None, n=9, k=6, flat=0.25, strata=True):
    """울퉁불퉁 각진 바위 덩이. c = 바닥 가운데 (x, y, z), rad = (앞뒤, 높이, 옆). 결(가로 띠) 색."""
    g = np.random.default_rng(seed); cols = cols or [C["rock1"], C["rock2"], C["rock3"], C["rock4"]]
    D = g.normal(size=(7, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); A = g.uniform(0.08, 0.3, 7)
    cy, sy = np.cos(yaw), np.sin(yaw); base = len(m.p); ph0 = g.uniform(0, 6.3)
    rows = []
    lat = np.linspace(-0.25, np.pi / 2, k)
    for ri, q in enumerate(lat):
        ring = []
        nn = n if ri < k - 1 else 1
        for j in range(nn):
            ph = ph0 + 2 * np.pi * j / n + (0.3 if ri % 2 else 0)
            d = np.array([np.cos(q) * np.cos(ph), np.sin(q), np.cos(q) * np.sin(ph)])
            b = 1.0 + (A * np.maximum(D @ d, 0) ** 2).sum() - 0.12 + g.uniform(-0.07, 0.07)
            u, h, v = d[0] * rad[0] * b, max(d[1], -0.1) * rad[1] * b, d[2] * rad[2] * b
            if ri == k - 1: u, v = u + g.uniform(-0.1, 0.1) * rad[0], v + g.uniform(-0.1, 0.1) * rad[2]
            p = np.array([c[0] + u * cy + v * sy, c[1] + max(h, -0.25 * rad[1]), c[2] - u * sy + v * cy])
            yy = h / max(rad[1], 1e-3)
            if strata: col = cols[int(abs(np.floor(yy * 3.2 + 0.6 * np.sin(ph * 2 + seed))) ) % len(cols)]
            else: col = cols[(j + ri) % len(cols)]
            col = tone(mix(col, C["wet"], 0.55 * np.clip(0.25 - yy, 0, 1) * (c[1] < 1.0)), seed * 31 + ri * 7 + j, 0.08)
            m.p.append(p); m.c.append(col); ring.append(len(m.p) - 1)
        rows.append(ring)
    for ri in range(k - 2):
        A_, B_ = rows[ri], rows[ri + 1]
        for j in range(n):
            a, b, c2, d2 = A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]
            m.i += [a, c2, b, a, d2, c2]
    top = rows[-1][0]; R_ = rows[-2]
    for j in range(n): m.i += [R_[j], top, R_[(j + 1) % n]]


def sea_rocks(m):
    """데크와 절벽 사이·데크 바깥 갯바위 (작은 것 많이, 큰 것 몇 개)."""
    g = np.random.default_rng(7)
    for k in range(30):
        s = g.uniform(20, 770); side = 1 if g.random() < 0.78 else -1
        dc = coast_dist(s)
        o = g.uniform(2.5, max(3.0, dc - 1.0)) if side > 0 else -g.uniform(3.0, 18.0)
        p = PATH.at(s, o); r = g.uniform(0.6, 2.4) * (0.6 if side < 0 else 1.0)
        rock(m, (p[0], -0.4 if side < 0 else 0.0, p[1]), (r * g.uniform(0.9, 1.6), r * g.uniform(0.5, 1.0), r), g.uniform(0, 6.3), 100 + k,
             cols=[C["rock4"], C["rock5"], C["rockg"], C["rock2"]], n=7, k=4)


# ── 절벽 띠 ──────────────────────────────────────────────────────────────────
def _ray_coast(p, n, maxd=80.0):
    best = maxd
    A, B = COAST[:-1], COAST[1:]
    d = B - A
    den = n[0] * d[:, 1] - n[1] * d[:, 0]
    ok = np.abs(den) > 1e-9
    w = A - p
    t = np.where(ok, (w[:, 0] * d[:, 1] - w[:, 1] * d[:, 0]) / np.where(ok, den, 1), -1)
    u = np.where(ok, (w[:, 0] * n[1] - w[:, 1] * n[0]) / np.where(ok, den, 1), -1)
    hit = ok & (t > 0) & (u >= 0) & (u <= 1)
    if hit.any(): best = min(best, float(t[hit].min()))
    return best


_CS = np.arange(0.0, SL + 3.0, 3.0)
_SP = Path(np.array([PATH.at(s) for s in np.arange(0.0, SL, 12.0)] + [PATH.at(SL)]))      # 꺾임을 덜어낸 중심선 (절벽 띠 뼈대)
_SPL = _SP.len


def _sp_s(s): return s / SL * _SPL


_DC = np.array([_ray_coast(_SP.at(_sp_s(s)), _SP.nrm(_sp_s(s))) for s in _CS])
LAND_S0, LAND_S1 = 27.0, 773.0                                               # 이 앞뒤로는 데크가 뭍(남쪽 끝 바위턱, 북쪽 하나개 곶) 위를 지나요
_DC[_CS < LAND_S0] = 3.0; _DC[_CS > LAND_S1] = 4.0
_DC = np.array([np.median(_DC[max(0, i - 3):i + 4]) for i in range(len(_DC))])
_DC = np.convolve(np.pad(_DC, 3, mode="edge"), np.ones(7) / 7, mode="valid")


def coast_dist(s): return float(np.interp(s, _CS, _DC))


CLIFF_S0, CLIFF_S1 = 4.0, 845.0


def cliff_h(s):
    """절벽 높이(어림): 8~22 m 로 천천히 바뀌고 양 끝은 낮아져요."""
    h = 13 + 5 * np.sin(s / 61.0 + 0.7) + 3.5 * np.sin(s / 23.0 + 2.1) + 2.0 * np.sin(s / 9.0)
    e = min(np.clip((s - CLIFF_S0) / 40, 0, 1), np.clip((CLIFF_S1 - s) / 95, 0, 1))
    return float(max(2.0, h) * (0.06 + 0.94 * e ** 0.9))


T_PROF = np.array([-3.0, -1.0, 0.0, 0.5, 1.3, 2.2, 3.1, 4.0, 5.2, 7.0, 9.0, 11.5, 14.5, 18.0, 22.5, 30.0, 46.0])
PINE_L, PINE_M, PINE_D = H("#41672f"), H("#2c4c27"), H("#18301b")             # 소나무 숲 지붕: 햇빛 받은 잎 / 보통 / 그늘진 틈


def cliff_dc(s):
    """절벽 발치(해안선)까지 거리 + 튀어나온 등·들어간 골 (절벽과 너럭바위가 같은 선을 써서 이음매가 꼭 맞아요)."""
    return coast_dist(s) + 1.8 * np.sin(s / 13.0 + 0.4) + 1.0 * np.sin(s / 4.7 + 1.9)


def taper(s):
    """절벽 띠 양 끝: 높이가 0 으로 줄고 색은 지도 바탕색으로 (옆면 벽 없이)."""
    return float(np.clip(min((s - CLIFF_S0) / 28.0, (CLIFF_S1 - s) / 34.0), 0, 1))


def canopy(s, t):
    """덩어리진 솔숲 지붕 높이(0~1): 크고 작은 둥근 덩이가 모였다 흩어졌다."""
    a = 0.5 + 0.5 * np.sin(s / 4.3 + t * 0.71) * np.sin(s / 2.6 - t * 1.13 + 1.0)
    b = 0.5 + 0.5 * np.sin(s / 9.7 + t * 0.37 + 2.0)
    return float(np.clip(0.65 * a + 0.35 * b, 0, 1))


def crown(m, c, r, h, col, rot):
    """우산 모양 소나무 잎 덩이 하나 (오각 낮은 뿔대, 13 면): 옆은 그늘색, 위는 밝게."""
    ring0 = [np.array([c[0] + r * np.cos(rot + 2 * np.pi * k / 5), c[1], c[2] + r * np.sin(rot + 2 * np.pi * k / 5)]) for k in range(5)]
    ring1 = [np.array([c[0] + 0.55 * r * np.cos(rot + 0.3 + 2 * np.pi * k / 5), c[1] + h, c[2] + 0.55 * r * np.sin(rot + 0.3 + 2 * np.pi * k / 5)]) for k in range(5)]
    for k in range(5): m.quad(ring0[k], ring0[(k + 1) % 5], ring1[(k + 1) % 5], ring1[k], shade_(col, 0.3))
    for k in range(1, 4): m.tri(ring1[0], ring1[k], ring1[k + 1], col)
FACE_J = 9                                                                  # 이 칸까지는 바위 벽 (각진 면, 면마다 한 색)


def cliff_cols(s, y, k):
    """바위 벽 색: 주황·녹슨 적갈색·옅은 황갈 결 띠 + 세로 틈(어둡게) + 물 닿는 아래(젖은 검갈색)."""
    band = np.sin(y * 1.1 + 0.9 * np.sin(s * 0.09) + 0.4 * np.sin(s * 0.31)) * 0.5 + 0.5
    c = mix(C["rock1"], C["rock2"], band ** 1.4)
    c = mix(c, C["rock3"], 0.6 * max(0.0, np.sin(s * 0.05 + y * 0.35 + 1.0)) ** 2)
    c = mix(c, C["rock4"], 0.45 * _soft(s * 2.5, y * 5, 1.0) ** 2)
    if ((int(s / 2.5) * 7919 + k * 31) % 11) < 2: c = dk(c, 0.72)                 # 세로 틈
    if y < 1.5: c = mix(c, C["wet"], 0.55 * (1.5 - y) / 1.5 + 0.15)
    return tone(c, int(s * 13) + k * 7, 0.07)


def cliff(m):
    """해안선(발치)에서 뭍 쪽으로: 낮은 갯바위 턱 → 거의 선 주황·적갈색 바위 벽(턱·결·틈이 있는 각진 면) → 숲 덮인 등성이 → 뒤로 낮아짐.
    벽 칸은 면마다 한 색이라 각지게(바위처럼), 숲 칸은 꼭짓점마다 색이라 부드럽게 보여요."""
    ss = np.arange(CLIFF_S0, CLIFF_S1 + 0.1, 3.8); g = np.random.default_rng(3)
    nt = len(T_PROF); grid = np.zeros((len(ss), nt, 3)); cols = np.zeros((len(ss), nt, 3)); CV = np.zeros((len(ss), nt))
    for i, s in enumerate(ss):
        sp = _sp_s(s); base = _SP.at(sp); n = _SP.nrm(sp); dd = _SP.dir(sp)
        dc = cliff_dc(s); tp = taper(s); sea = LAND_S0 < s < LAND_S1                          # sea: 앞에 너럭바위 턱이 있는 바다 구간
        Hc = cliff_h(s) * (1 + 0.14 * np.sin(s / 7.3))
        wf = T_PROF[FACE_J] * (0.75 + 0.5 * _soft(s, 0, 1.2))
        ledge = 0.35 + 0.3 * np.sin(s / 17.0)                                   # 중간 턱 높이 비율
        for j, t in enumerate(T_PROF):
            jit = g.uniform(-0.45, 0.45) if 0 < j < nt - 1 else 0.0
            tt = t * (wf / T_PROF[FACE_J] if 0 < t <= T_PROF[FACE_J] else 1.0) + jit
            if j == 0: y = 0.3 if sea else 0.03                                    # 너럭바위 턱 끝과 꼭 같은 높이 (이음매)
            elif t <= 0: y = (0.35 + 0.2 * (t + 3.0) / 3.0 + g.uniform(0.0, 0.15)) if sea else 0.03 + 0.25 * (t + 3.0) / 3.0
            elif j <= FACE_J:
                u = j / FACE_J
                f = u ** 0.75 + 0.1 * np.sin(u * np.pi * 2.0) * (u < 0.95)
                if abs(u - ledge) < 0.12: f = ledge ** 0.75                     # 턱 (평평)
                y = 0.5 + Hc * f * (1 + g.uniform(-0.06, 0.06))
            else:                                                                 # 숲: 땅 높이 + 덩어리진 솔숲 지붕
                if t <= 23: yg = 0.5 + Hc + (t - T_PROF[FACE_J]) * 0.22 * min(1.0, Hc / 9)
                else: yg = 0.5 + Hc + (23 - T_PROF[FACE_J]) * 0.22 * min(1.0, Hc / 9) - (t - 23) * (Hc + 0.5 + 3.5 * min(1.0, Hc / 9)) / 23.0   # 뒤로 완만하게 낮아져요
                cv = canopy(s, t) if j < nt - 1 else 0.0
                cv = 0.45 * cv + 0.55 * g.random() if j < nt - 1 else 0.0               # 꼭짓점마다 다른 높이 → 나무 한 그루 크기의 울룩불룩한 덩이
                CV[i, j] = cv
                y = yg + ((1.0 if j == FACE_J + 1 else 1.2) + 4.0 * cv) * min(1.0, Hc / 5) * (j < nt - 1)
            if t > 0: y = 0.03 + (y - 0.03) * tp
            y = max(y, 0.03)                                                     # 땅(지도) 바로 위 3 cm — 지도 면과 같은 높이로 겹치지 않게
            q = base + n * (dc + tt) + (dd * g.uniform(-0.45, 0.45) if j > 0 else 0.0)
            grid[i, j] = (q[0], y, q[1])
            if t <= 0: c = mix(C["wet"], C["rock5"], 0.4 + 0.6 * g.random())
            elif j <= FACE_J: c = cliff_cols(s, y, j)
            else:                                                                 # 솔숲 지붕: 솟은 덩이는 밝게, 틈은 짙게 (꼭짓점 색이라 부드럽게)
                cv = CV[i, j]; c = mix(PINE_D, PINE_M, min(1.0, cv * 2.0)) if cv < 0.5 else mix(PINE_M, PINE_L, (cv - 0.5) * 2.0)
            fb = float(np.clip((t - 34.0) / 12.0, 0, 1)) if t > 0 else 0.0                    # 뒤쪽 끝·양 끝은 지도 바탕색으로 스며들어요
            cols[i, j] = mix(tone(c, i * 17 + j, 0.06), MAPBG, max(fb, 1.0 - tp) ** 1.2)
    for i in range(len(ss) - 1):
        for j in range(nt - 1):
            a, b, c2, d = grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]
            i0 = len(m.p); m.p += [a, b, c2, d]
            if 1 <= j < FACE_J:                                                  # 바위 벽: 면마다 한 색 (각진 면)
                cc = mix(cliff_cols(ss[i] + 1.2, (a[1] + c2[1]) / 2, j), MAPBG, (1.0 - min(taper(ss[i]), taper(ss[i + 1]))) ** 1.2); m.c += [cc] * 4
            else: m.c += [cols[i, j], cols[i + 1, j], cols[i + 1, j + 1], cols[i, j + 1]]
            m.i += [i0, i0 + 2, i0 + 1, i0, i0 + 3, i0 + 2]
    # (양 끝은 높이가 0 으로 줄어 옆면 벽이 없어요)
    # 벽에서 튀어나온 바위 덩이 (울퉁불퉁한 옆모습)
    for i in range(1, len(ss) - 1, 8):
        s = ss[i] + g.uniform(-1, 1); j = int(g.integers(1, FACE_J - 1))
        if taper(s) < 0.6: continue
        a = grid[i, j]; Hc = cliff_h(s); r = g.uniform(1.2, 2.6) * (0.6 + 0.4 * min(1.0, Hc / 12))
        rock(m, (a[0], max(-0.4, a[1] - r * 0.6), a[2]), (r * g.uniform(1.0, 1.6), r * g.uniform(0.8, 1.4), r), g.uniform(0, 6.3), 3000 + i,
             cols=[C["rock1"], C["rock2"], C["rock3"], C["rock4"]], n=7, k=4)
    # 절벽 꼭대기 솔숲: 숲 지붕 자체가 덩어리진 잎 덩이(위 격자)이고, 벼랑 끝엔 붉은 줄기의 우산 소나무가 바다 쪽으로 기울어 늘어서요.
    for i in range(0, len(ss) - 1):
        s = ss[i]; Hc = cliff_h(s); tp = taper(s)
        if Hc * tp < 3.0: continue
        n = _SP.nrm(_sp_s(s)); dd = _SP.dir(_sp_s(s)); edge = grid[i, FACE_J]; back = grid[i, FACE_J + 1]
        for k in range(2 if i % 2 == 0 else 1):                               # 벼랑 끝 우산 소나무 1~2 그루
            q = edge + (back - edge) * g.uniform(0.1, 0.8) + np.array([dd[0], 0, dd[1]]) * g.uniform(-1.6, 1.6)
            th = g.uniform(3.8, 6.5) * min(1.0, Hc / 8); lean = -np.array([n[0], 0, n[1]]) * g.uniform(0.6, 1.8)
            top = q + np.array([0, th, 0]) + lean
            if k == 0 and i % 2 == 0: m.beam(q, top, 0.26, 0.26, C["trunk"])
            crown(m, top, g.uniform(2.0, 3.0), g.uniform(0.9, 1.4), [PINE_M, PINE_L, C["pine2"]][int(g.integers(3))], g.uniform(0, 6.3))
        if True:                                                              # 숲 안쪽에 솟은 소나무 덩이 (지붕 결을 깨요)
            j = int(g.integers(FACE_J + 2, nt - 3)); q = grid[i, j]
            crown(m, q + np.array([0, g.uniform(0.2, 0.8), 0]), g.uniform(2.2, 3.2), g.uniform(0.9, 1.3), [PINE_M, PINE_L][int(g.integers(2))], g.uniform(0, 6.3))
        if i % 6 == 0 and tp > 0.8:                                           # 턱 위 덤불
            jj = int(round(FACE_J * (0.35 + 0.3 * np.sin(s / 17.0)))); q = grid[i, jj]
            leaf_clump(m, (q[0], q[1], q[2]), (1.3, 0.8, 1.3), g.uniform(0, 6), H("#557d3c"), seed=int(s * 10), n=8, k=5)
    return grid, ss


def shelf(m):
    """데크와 절벽 사이 썰물 때 드러나는 너럭바위·모래 턱 (위성 사진의 옅은 황회색 띠). 물 높이 바로 위, 안쪽 가장자리는 들쭉날쭉."""
    g = np.random.default_rng(21); ss = [v for v in np.arange(CLIFF_S0, CLIFF_S1 + 0.1, 3.8) if LAND_S0 < v < LAND_S1]   # 절벽 격자와 같은 줄
    cols3 = [H("#a89b84"), H("#8f8677"), H("#776e62"), H("#b3a68e")]
    rows = []
    for s in ss:
        sp = _sp_s(s); base = _SP.at(sp); n = _SP.nrm(sp); dc = cliff_dc(s) - 3.0       # 절벽 발치 첫 줄(t = -3)과 꼭 같은 자리에서 끝나요
        t0 = DECK_W / 2 + 2.2 + 1.6 * (0.5 + 0.5 * np.sin(s / 11.0 + 1.3)) + g.uniform(0, 1.2)
        t0 = max(DECK_W / 2 + 0.5, min(t0, dc - 0.8))
        ts = np.linspace(t0, dc, 4)
        row = []
        for k, t in enumerate(ts):
            y = (-0.25 if k == 0 else 0.12 + 0.12 * g.random()) if k < 3 else 0.3
            q = base + n * t; row.append((np.array([q[0], y, q[1]]), tone(cols3[(k + int(s / 7)) % 4], int(s) * 3 + k, 0.08)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for k in range(3):
            (a, ca), (b, cb), (c_, cc), (d, cd) = rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]
            i0 = len(m.p); m.p += [a, b, c_, d]; m.c += [ca, cb, cc, cd]; m.i += [i0, i0 + 2, i0 + 1, i0, i0 + 3, i0 + 2]


def pine(m, x, y0, z, g, h=8.0, lean=np.zeros(2)):
    """바닷가 소나무: 붉은 갈색 줄기(살짝 기운) + 납작한 잎 층 2~3 개."""
    lx, lz = lean[0] * h + g.uniform(-0.8, 0.8), lean[1] * h + g.uniform(-0.8, 0.8)
    top = np.array([x + lx, y0 + h * 0.78, z + lz]); mid = np.array([x + lx * 0.4, y0 + h * 0.4, z + lz * 0.4])
    m.beam((x, y0, z), top, 0.26, 0.26, C["trunk"])
    for k, (fy, r) in enumerate(((0.66, 2.5), (0.9, 1.7))):
        cx, cz = x + lx * (fy / 0.78), z + lz * (fy / 0.78); cy = y0 + h * fy
        col = [C["pine1"], C["pine2"], C["pine3"]][(k + int(x)) % 3]
        rr = r * g.uniform(0.85, 1.25); ox, oz = g.uniform(-0.4, 0.4), g.uniform(-0.4, 0.4)
        if map_foliage(): clump_mark(m, (cx + ox, cy + 0.3, cz + oz), (rr, 0.95, rr), 0.0, col); continue
        m.cyl((cx + ox, cz + oz), rr, rr * 0.5, cy, cy + 1.0, col, seg=6, top=mix(col, [1, 1, 1], 0.08))
        if k == 0: m.cyl((cx + ox, cz + oz), rr * 0.55, rr, cy - 0.45, cy, shade_(col, 0.3), seg=4, cap=False)


# ── 이름난 바위 ────────────────────────────────────────────────────────────────
def shore_pt(s, frac):
    """데크(s)에서 해안선까지 frac 비율 자리."""
    dc = coast_dist(s); return PATH.at(s, dc * frac)


def lion_rock(m):
    """사자바위 (북쪽 들머리 가까이): 북서쪽 바다를 보고 엎드린 사자 — 낮은 바위 받침, 긴 몸통·엉덩이, 크게 솟은 갈기 가슴,
    앞으로 내민 머리(주둥이·귀), 앞으로 뻗은 두 앞발. 뒤 절벽보다 밝은 황갈색이라 따로 보여요."""
    s = 728.0; p = shore_pt(s, 0.52); K = 1.3; F = PATH.dir(s) * 0.8 - PATH.nrm(s) * 0.6   # K: 크기 배율, 앞(F) = 들머리(북쪽)와 바다 사이를 봐요
    yaw = float(np.arctan2(-F[1], F[0])); side = np.array([-F[1], F[0]])
    def L(u, v): q = p + (F * u + side * v) * K; return q
    def RK(q, y, rad, *a, **kw): rock(m, (q[0], y * K if y > 0 else y, q[1]), tuple(r * K for r in rad), *a, **kw)
    tan = [H("#c99257"), H("#b97a45"), H("#d6a66c")]
    q = L(-1.0, 0); RK(q, -0.5, (5.8, 1.2, 3.0), yaw, 900, cols=[C["rock4"], C["rock5"]], n=10, k=4)      # 받침 바위
    q = L(-2.6, 0); RK(q, 0.4, (4.6, 3.0, 2.6), yaw, 901, cols=tan, n=11, k=6)                          # 몸통
    q = L(-5.6, 0.2); RK(q, 0.4, (2.2, 3.4, 2.5), yaw, 902, cols=tan, n=9, k=6)                         # 엉덩이
    q = L(0.4, 0); RK(q, 0.5, (2.2, 3.4, 2.6), yaw, 903, cols=tan, n=11, k=6)                           # 가슴
    q = L(1.5, 0); RK(q, 1.6, (1.1, 3.2, 2.9), yaw, 911, cols=[H("#a8683b"), H("#94592f"), H("#b97a45")], n=11, k=6)   # 갈기 (머리 뒤 둥근 테)
    q = L(2.7, 0); RK(q, 2.9, (1.6, 2.0, 1.65), yaw, 904, cols=tan, n=10, k=6)                          # 머리
    q = L(4.1, 0); RK(q, 2.9, (1.0, 1.05, 1.0), yaw, 905, cols=[H("#d6a66c"), H("#c99257")], n=8, k=5)   # 주둥이
    for v in (-0.9, 0.9):
        q = L(2.4, v); RK(q, 4.6, (0.45, 0.7, 0.4), yaw, 906 + int(v > 0), cols=tan, n=6, k=3)          # 귀
        q = L(3.4, v * 1.6); RK(q, 0.3, (2.2, 0.9, 0.75), yaw, 908 + int(v > 0), cols=tan, n=7, k=4)    # 앞발
    q = L(-7.4, -1.0); RK(q, 1.0, (1.6, 0.7, 0.6), yaw + 0.6, 910, cols=tan, n=6, k=3)                  # 꼬리


def sister_rocks(m):
    """자매바위 (가운데쯤): 나란히 선 비슷한 두 바위 기둥 + 망부석 하나."""
    s = 430.0; p = shore_pt(s, 0.45); d = PATH.dir(s)
    for k, (u, hh, r) in enumerate(((-2.6, 9.5, 2.2), (2.4, 8.6, 2.0))):
        q = p + d * u
        rock(m, (q[0], -0.4, q[1]), (r * 1.1, hh * 0.6, r), 0.4 + k, 950 + k, cols=[C["rock2"], C["rock1"], C["rock4"]], n=9, k=6)
        rock(m, (q[0], hh * 0.45, q[1]), (r * 0.8, hh * 0.45, r * 0.75), 1.1 + k, 960 + k, cols=[C["rock1"], C["rock3"], C["rock2"]], n=9, k=6)
    q = shore_pt(470.0, 0.5)
    rock(m, (q[0], -0.4, q[1]), (1.8, 4.5, 1.6), 0.2, 970, cols=[C["rock4"], C["rock2"]], n=8, k=6)
    rock(m, (q[0], 3.6, q[1]), (1.1, 3.2, 1.0), 0.9, 971, cols=[C["rock1"], C["rock3"]], n=8, k=5)


def toad_rock(m):
    """두꺼비바위: 넓적하게 엎드린 덩이 + 둥근 눈두덩 둘."""
    s = 330.0; p = shore_pt(s, 0.55); d = PATH.dir(s)
    rock(m, (p[0], -0.4, p[1]), (4.2, 2.8, 3.4), 0.3, 980, cols=[C["rock4"], C["rock1"], C["rock5"]], n=10, k=6)
    for v in (-1.0, 1.0):
        q = p + d * 1.8 + PATH.nrm(s) * v * 1.1 - PATH.nrm(s) * 1.2
        rock(m, (q[0], 1.6, q[1]), (0.9, 1.3, 0.9), v, 981 + int(v > 0), cols=[C["rock1"], C["rock4"]], n=7, k=4)


def columns_and_cave(m, grid, ss):
    """총석정(육각 바위 기둥 무리)과 해식동굴(절벽 발치의 아치 입구, 안은 어둡게)."""
    g = np.random.default_rng(11)
    s = 255.0; base = shore_pt(s, 0.8); d = PATH.dir(s); n = PATH.nrm(s)
    k = 0                                                                  # 육각 기둥 (벌집처럼 촘촘히, 가운데가 높게 계단처럼)
    for iu in range(-5, 6):
        for iv in range(-2, 3):
            u = iu * 1.08 + (0.54 if iv % 2 else 0.0); v = iv * 0.94
            if (u / 6.0) ** 2 + (v / 2.6) ** 2 > 1.0: continue
            q = base + d * u + n * (v + 0.8)
            h = 1.2 + 7.5 * np.exp(-(u * u) / 14 - (v - 1.0) ** 2 / 6) * g.uniform(0.75, 1.05)
            col = tone(mix(C["rock4"], C["rock2"], 0.25 + 0.5 * g.random()), k, 0.06); k += 1
            m.cyl((q[0], q[1]), 0.6, 0.56, -0.4, h, col, seg=6, top=mix(col, C["rock3"], 0.5))
    # 해식동굴: 절벽 발치 (s ≈ 205) 에 아치 입구
    s = 205.0; i = int(np.argmin(np.abs(ss - s))); dc = coast_dist(s)
    sp = _sp_s(s); c0 = _SP.at(sp) + _SP.nrm(sp) * (dc + 0.6); dd = _SP.dir(sp); nn = _SP.nrm(sp)
    W, Hc, Rr = 3.2, 2.4, 3.2                                                    # 반폭, 벽 높이, 아치 반지름
    def F(u, y, t): q = c0 + dd * u + nn * t; return np.array([q[0], y, q[1]])
    ang = np.linspace(0, np.pi, 11)
    arch = [(W * np.cos(a), Hc + Rr * 0.8 * np.sin(a)) for a in ang]            # 오른쪽 → 왼쪽
    outline = [(W, -0.4)] + arch + [(-W, -0.4)]
    # 입구 둘레 바위 테 (바깥으로 1.6 m 두꺼운 테, 앞으로 살짝 나온 아치)
    for k in range(len(outline) - 1):
        (u0, y0), (u1, y1) = outline[k], outline[k + 1]
        def out(u, y):
            r = np.hypot(u, max(y - Hc, 0) / 0.8); f_ = (r + 1.8) / max(r, 1e-3) if y > Hc else 1.0
            return (u * f_ if y > Hc else u + np.sign(u) * 1.8, Hc + (y - Hc) * f_ + 0.6 if y > Hc else y)
        o0, o1 = out(u0, y0), out(u1, y1)
        col = tone(mix(C["rock2"], C["rock1"], k / len(outline)), k, 0.1)
        m.quad(F(u0, y0, -0.8), F(u1, y1, -0.8), F(o1[0], o1[1], -0.3), F(o0[0], o0[1], -0.3), col)
        m.quad(F(u0, y0, -0.8), F(u1, y1, -0.8), F(u1, y1, 3.5), F(u0, y0, 3.5), dk(C["rock5"], 0.55))     # 굴 안쪽 벽 (어둡게)
    back = [F(u, y, 3.5) for u, y in arch]; cb = F(0, Hc * 0.6, 3.6)
    for k in range(len(back) - 1): m.tri(cb, back[k], back[k + 1], H("#1f1a17"))
    m.quad(F(W, -0.4, 3.5), F(W, Hc, 3.5), F(-W, Hc, 3.5), F(-W, -0.4, 3.5), H("#1f1a17"))
    m.quad(F(W, -0.3, -0.8), F(-W, -0.3, -0.8), F(-W, -0.3, 3.5), F(W, -0.3, 3.5), H("#3a3430"))       # 굴 바닥 (젖은 자갈)
    for k in range(4):                                                     # 입구 앞 무너진 바위
        q = c0 - nn * g.uniform(1.0, 3.5) + dd * g.uniform(-3, 3)
        rock(m, (q[0], -0.4, q[1]), (g.uniform(0.6, 1.3),) * 3, g.uniform(0, 6), 990 + k, cols=[C["rock4"], C["rock5"], C["rock2"]], n=7, k=4)
    # 부처바위: 동굴 남쪽, 둥근 머리를 얹은 서 있는 바위
    q = shore_pt(165.0, 0.6)
    rock(m, (q[0], -0.4, q[1]), (2.0, 5.0, 1.7), 0.5, 995, cols=[C["rock1"], C["rock2"], C["rock4"]], n=9, k=6)
    rock(m, (q[0], 4.3, q[1]), (1.2, 1.5, 1.15), 0.5, 996, cols=[C["rock3"], C["rock1"]], n=8, k=5)


# ── 하나개해변 들머리 ────────────────────────────────────────────────────────────
TOWER_XZ = np.array([118.0, -468.0])
CABANAS = [(np.array([166.0, -428.0]), -1.45), (np.array([171.0, -447.0]), -1.55), (np.array([161.0, -409.0]), -1.35)]   # 창이 바다(서쪽)를 보게


def watch_tower(m):
    """파란 철골 망루: 네 다리(위로 좁아짐)·X 가새·층계, 꼭대기 흰 난간 망대와 지붕 (해변 감시탑)."""
    x, z = TOWER_XZ; Ht = 11.0; b0, b1 = 1.5, 0.75
    legs = []
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a = np.array([x + sx * b0, 0.0, z + sz * b0]); b = np.array([x + sx * b1, Ht, z + sz * b1]); legs.append((a, b))
        m.beam(a, b, 0.16, 0.16, C["tower"])
        m.box((a[0], 0.0, a[2]), (0.5, 0.3, 0.5), H("#b9b4aa"))
    for lv in (0.0, 0.2, 0.4, 0.6, 0.8):                                  # 층마다 가로대 + X 가새
        for k in range(4):
            (a0, b0_), (a1, b1_) = legs[k], legs[(k + 1) % 4]
            p0, p1 = a0 + (b0_ - a0) * lv, a1 + (b1_ - a1) * lv
            q0, q1 = a0 + (b0_ - a0) * (lv + 0.2), a1 + (b1_ - a1) * (lv + 0.2)
            m.beam(p0, p1, 0.09, 0.09, C["tower2"])
            m.beam(p0, q1, 0.06, 0.06, C["tower"]); m.beam(p1, q0, 0.06, 0.06, C["tower"])
    for k in range(17):                                                    # 가운데 사다리
        y = 0.4 + k * 0.62; m.box((x, y, z - b0 + (b0 - b1) * y / Ht + 0.1), (0.6, 0.05, 0.22), C["tower2"])
    m.box((x, Ht, z), (3.2, 0.22, 3.2), C["tower2"])                         # 망대 바닥
    W = 1.35; yb, yt = Ht + 0.22, Ht + 2.3                                   # 망대 방: 파란 허리벽 + 사방 유리창 + 흰 창틀
    cs = [np.array([x + a_, 0, z + b_]) for a_, b_ in ((-W, -W), (W, -W), (W, W), (-W, W))]
    for k in range(4):
        pa, pb = cs[k], cs[(k + 1) % 4]
        m.quad(pa + [0, yb, 0], pb + [0, yb, 0], pb + [0, yb + 1.0, 0], pa + [0, yb + 1.0, 0], C["tower"])
        m.quad(pa + [0, yb + 1.0, 0], pb + [0, yb + 1.0, 0], pb + [0, yt, 0], pa + [0, yt, 0], C["glass"])
        for t in (0.0, 0.5):
            q = pa + (pb - pa) * t; m.beam(q + [0, yb + 1.0, 0], q + [0, yt, 0], 0.07, 0.07, C["towerw"])
        m.beam(pa + [0, yb + 1.0, 0], pb + [0, yb + 1.0, 0], 0.07, 0.07, C["towerw"])
    for k in range(4):                                                      # 바깥 둘레 난간
        pa, pb = cs[k] * 1 + (cs[k] - [x, 0, z]) * 0.15, cs[(k + 1) % 4] + (cs[(k + 1) % 4] - [x, 0, z]) * 0.15
        m.beam(pa + [0, yb + 0.95, 0], pb + [0, yb + 0.95, 0], 0.06, 0.06, C["towerw"])
    top = np.array([x, yt + 1.0, z])                                         # 네모뿔 지붕 (처마 넓게)
    rs = [np.array([x + a_, yt, z + b_]) for a_, b_ in ((-1.9, -1.9), (1.9, -1.9), (1.9, 1.9), (-1.9, 1.9))]
    for k in range(4): m.tri(rs[k], rs[(k + 1) % 4], top, C["tower"] if k % 2 else C["tower2"])
    m.quad(*rs, C["tower2"])
    m.cyl((x, z), 0.04, 0.04, yt + 1.0, yt + 2.2, C["towerw"], seg=5)
    m.quad(np.array([x, yt + 2.2, z]), np.array([x + 0.7, yt + 2.1, z]), np.array([x + 0.7, yt + 1.7, z]), np.array([x, yt + 1.8, z]), H("#e04a3a"))


def cabana(m, c, yaw):
    """기둥 위 원두막 (사진 2): 빨간 기둥·틀, 파란 판벽, 흰 틀 창, 파란 골함석 외쪽 지붕, 앞 툇마루."""
    co, si = np.cos(yaw), np.sin(yaw); W, D, h0, Hh = 3.4, 3.0, 0.75, 2.3
    def L(u, v, y): return np.array([c[0] + u * co + v * si, y, c[1] - u * si + v * co])
    for u in (-W / 2, W / 2):
        for v in (-D / 2, D / 2 + 0.9):
            m.beam(L(u, v, 0.0), L(u, v, h0), 0.14, 0.14, C["cabr"])
    m.box((c[0], h0, c[1]), (W + 0.1, 0.16, D + 0.1), C["cabr"], yaw=yaw)                            # 바닥 틀
    q = L(0, D / 2 + 0.45, 0); m.box((q[0], h0, q[2]), (W, 0.12, 0.9), C["cabr"], yaw=yaw)              # 툇마루
    yb, yt = h0 + 0.16, h0 + 0.16 + Hh                                                                  # 판벽 (세로 판 줄눈은 칸 색으로)
    for (ua, va, ub, vb) in ((W / 2, -D / 2, -W / 2, -D / 2), (-W / 2, -D / 2, -W / 2, D / 2), (W / 2, D / 2, W / 2, -D / 2)):
        nb = 6
        for k in range(nb):
            pa = (ua + (ub - ua) * k / nb, va + (vb - va) * k / nb); pb = (ua + (ub - ua) * (k + 1) / nb, va + (vb - va) * (k + 1) / nb)
            m.quad(L(pa[0], pa[1], yb), L(pb[0], pb[1], yb), L(pb[0], pb[1], yt), L(pa[0], pa[1], yt), C["cab"] if k % 2 else C["cab2"])
    m.quad(L(-W / 2, -D / 2, yt), L(W / 2, -D / 2, yt), L(W / 2, D / 2, yt), L(-W / 2, D / 2, yt), C["cab2"])
    rects = []
    for (u0, u1) in ((-W / 2 + 0.3, -0.1), (0.1, W / 2 - 0.3)):                                        # 앞 창: 흰 틀 + 베이지 블라인드 (앞벽과 같은 면의 칸)
        rects += [(u0, u1, h0 + 1.0, h0 + 2.05, C["win"]), (u0 + 0.07, u1 - 0.07, h0 + 1.08, h0 + 1.97, H("#d8cdb4")), ((u0 + u1) / 2 - 0.03, (u0 + u1) / 2 + 0.03, h0 + 1.08, h0 + 1.97, C["win"])]
    for (u0, u1, y0, y1, col) in [r for r in tile(-W / 2, W / 2, yb, yt, C["cab"], rects)]:
        m.quad(L(u0, D / 2, y0), L(u1, D / 2, y0), L(u1, D / 2, y1), L(u0, D / 2, y1), col)
    for u in (-W / 2, W / 2):                                                                          # 빨간 모서리 틀
        for v in (-D / 2, D / 2):
            m.beam(L(u, v, h0), L(u, v, h0 + Hh + 0.16), 0.1, 0.1, C["cabr"])
    yr0, yr1 = h0 + Hh + 0.5, h0 + Hh + 0.1                                                              # 외쪽 지붕 (앞이 높게)
    n = 10
    for k in range(n):
        u0, u1 = -W / 2 - 0.25 + (W + 0.5) * k / n, -W / 2 - 0.25 + (W + 0.5) * (k + 1) / n
        m.quad(L(u0, D / 2 + 1.0, yr0), L(u1, D / 2 + 1.0, yr0), L(u1, -D / 2 - 0.3, yr1), L(u0, -D / 2 - 0.3, yr1), C["cabroof"] if k % 2 else dk(C["cabroof"], 0.92))
    m.beam(L(-W / 2 - 0.25, D / 2 + 1.0, yr0 - 0.05), L(W / 2 + 0.25, D / 2 + 1.0, yr0 - 0.05), 0.08, 0.14, C["cabr"])
    for u in (-W / 2, W / 2): m.beam(L(u, D / 2 + 0.9, h0), L(u, D / 2 + 0.95, yr0), 0.08, 0.08, C["cabr"])
    for u in (-W / 2 + 0.2, W / 2 - 0.2):                                                               # 툇마루 받침 가새
        m.beam(L(u, D / 2, 0.1), L(u, D / 2 + 0.85, h0), 0.06, 0.06, C["cabr"])


def beach_patch(m):
    """하나개해변 남쪽 끝 모래 (망루·원두막·데크 끝 아래만, 가장자리는 지도 높이로 내려가요) + 데크 옆 갯바위 무더기(사진 3)."""
    g = np.random.default_rng(31); cx, cz, rx, rz = 150.0, -428.0, 62.0, 58.0
    nseg, rings = 18, 5; ctr = len(m.p); m.p.append(np.array([cx, 0.14, cz])); m.c.append(H("#dcc9a0"))   # 마지막 고리 = 7 m 바깥, 지도 바탕색
    idx = []
    for r in range(1, rings + 1):
        row = []
        for k in range(nseg):
            a = 2 * np.pi * k / nseg; f = r / rings * (1 + 0.12 * np.sin(3 * a + 1) if r == rings else r / rings)
            wob = 1 + 0.12 * np.sin(3 * a + 1)
            if r < rings: rr_ = (r / (rings - 1)) * wob; ex = 0.0
            else: rr_ = wob; ex = 7.0
            y = 0.06 + 0.08 * (1 - min(1.0, r / (rings - 1)) ** 2) if r < rings else 0.05
            m.p.append(np.array([cx + (rx * rr_ + ex) * np.cos(a), y, cz + (rz * rr_ + ex) * np.sin(a)]))
            cc = tone(mix(H("#dcc9a0"), H("#cdb88c"), g.random()), r * 31 + k, 0.04)
            m.c.append(MAPBG if r == rings else cc); row.append(len(m.p) - 1)
        idx.append(row)
    for k in range(nseg): m.i += [ctr, idx[0][(k + 1) % nseg], idx[0][k]]
    for r in range(rings - 1):
        A, B = idx[r], idx[r + 1]
        for k in range(nseg):
            a, b, c_, d = A[k], A[(k + 1) % nseg], B[(k + 1) % nseg], B[k]
            m.i += [a, b, c_, a, c_, d]
    for k in range(16):                                                       # 갯바위 무더기 (회갈색 큰 돌)
        s = SL - 40 + k * 2.2 + g.uniform(-0.8, 0.8); p = PATH.at(s, -(DECK_W / 2 + 1.6 + g.uniform(0, 2.5)))
        r = g.uniform(0.6, 1.2)
        rock(m, (p[0], 0.0, p[1]), (r * 1.3, r * 0.8, r), g.uniform(0, 6.3), 4000 + k, cols=[H("#7d7466"), H("#6a6258"), H("#8e8578")], n=6, k=4)


def beach_gate(m):
    """데크 북쪽 끝에서 해변으로 내려가는 계단과 작은 터."""
    s = SL; p = PATH.at(s); d = PATH.dir(s); y = deck_y(s); yaw = float(np.arctan2(-d[1], d[0]))
    for k in range(4):
        q = p + d * (0.4 + k * 0.35); m.box((q[0], 0.0, q[1]), (0.35, max(0.15, y - 0.2 * (k + 1)), DECK_W), C["plank2"], yaw=yaw)


def people(m):
    spots = [(PATH.at(640.0, -0.3), 0.0, "#e07a5f", "#3a3f4b", 2), (PATH.at(642.0, 0.4), 0.0, "#3d5a80", "#2e3440", 2),
             ][:1]
    for k, (p, _, shirt, pants, pose) in enumerate(spots):
        s = [640.0, 642.0, 395.0][k]; d = PATH.dir(s); yaw = float(np.arctan2(-d[1], d[0])) + (np.pi if k == 1 else 0) + (np.pi / 2 if k == 2 else 0)
        standing_person(m, p[0], deck_y(s), p[1], yaw, H(shirt), H(pants), skin=SKIN[k], hair=HAIR[k], pose=pose,
                        style=("short", "long", "short")[k], cap=H("#f2efe6") if k == 0 else None)


def build():
    m = Mesh()
    spans = bays(m)
    deck(m); under(m); railing(m, spans); life_rings(m); end_steps(m); beach_gate(m)
    grid, ss = cliff(m)
    shelf(m); sea_rocks(m); lion_rock(m); sister_rocks(m); toad_rock(m); columns_and_cave(m, grid, ss)
    beach_patch(m); watch_tower(m)
    for c, yaw in CABANAS: cabana(m, c, yaw)
    return m                                                                    # 사람은 1 km 짜리 모형에서 안 보여 넣지 않았어요


def crop(m, spec):
    cx, cz, r = (float(v) for v in spec.split(","))
    I = np.asarray(m.i).reshape(-1, 3); P = np.asarray(m.p, float)
    cen = P[I].mean(1); keep = np.hypot(cen[:, 0] - cx, cen[:, 2] - cz) < r
    m.i = I[keep].ravel().tolist(); m.people = []
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "muuido-walkway", "muuido-walkway.glb")
    m = build()
    print("deck length", round(SL, 1), "tris", len(m.i) // 3)
    P = np.asarray(m.p, float); print("bounds x", P[:, 0].min().round(1), P[:, 0].max().round(1), "z", P[:, 2].min().round(1), P[:, 2].max().round(1), "y", P[:, 1].max().round(1))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if os.environ.get("MUUI_CROP"):
        m = crop(m, os.environ["MUUI_CROP"]); save_small(m, out, "muuido-walkway")
    else:
        import bake as _bk
        from make_baedari import presplit
        _sub = _bk.subdivide                                                 # 1 km 짜리라 그늘 굽기 칸을 16 m 로 (칸 저장은 5 m 로 정해 둬서 용량이 커져요)
        _bk.subdivide = lambda T, C, lmax, max_tris, N=None: _sub(T, C, max(lmax, 16.0), max_tris, N)
        presplit(m, lmax=16.0); print("presplit tris", len(m.i) // 3)        # 긴 면을 미리 반씩 나눠 굽기 단계가 네 조각으로 쪼개지 않게
        save_tile_groups([(m, "muuido-walkway", 200.0)], out, "muuido-walkway")
