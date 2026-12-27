"""둘레 동네를 만드는 도구: 셰이더가 창을 그리는 벽(facade), 건물 종류, 길거리 물건, 그늘 계산, 저장. (AI 생성 아님, 2026-12-24)

make_town.py 가 실제 지도(OpenStreetMap)의 길·건물 자리에 이 도구로 동네를 세워요. 좌표는 장면 미터(x, y 위, z).
벽은 칸(창 하나) 수와 모양 번호만 적고, 창·유리·가게 속은 walk-town.js 가 그려요 — 벽 한 장이 삼각형 두 개라 동네가 넓어도 가벼워요."""
import math, os, sys
import numpy as np
from shapely.geometry import Point as _Pt
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.prepared import prep
from shapely.ops import triangulate
import mapbox_earcut as _ec
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import glbkit
from glbkit import Mesh, hexcol as H, tagged, tags_of, mesh_corner_normals, tree_mark, bush_mark
from dapdong_kit import M

ST = dict(plain=0, home=1, villa=2, shopup=3, aptf=4, aptb=5, glass=6, school=7, ware=8, shop=9, shutter=10, door=11, old=12, church=13, gate=14, wide=15, hanok=16)
SASH = dict(white=0, brown=1, black=2, silver=3, wood=4, green=5)
def V(x, y, z): return np.array([x, y, z], float)
def shade(c, k): return _keep(c, [float(v) * (1 - k) for v in c[:3]])
def tint(c, k): return _keep(c, [float(v) * (1 - k) + k for v in c[:3]])
def _keep(a, c):
    t = int(tags_of(a)); return c if t == 255 else tagged(c, t)


class Rnd:
    def __init__(s, seed): s.r = np.random.default_rng(seed)
    def u(s, a=0., b=1.): return float(s.r.uniform(a, b)) if b > a else (a + b) / 2
    def i(s, n): return int(s.r.integers(0, n))
    def pick(s, L): return L[s.i(len(L))]
    def ch(s, p): return s.r.random() < p


# ── 벽 모음 ──────────────────────────────────────────────────────────────────
class Facades:
    """벽 한 장 = 네 점 + 창 칸(u, v) + 칸 크기 + 모양. near: 가까이서만 그릴지"""
    def __init__(s): s.P, s.C, s.UV, s.S = [], [], [], []
    def quad(s, a, b, y0, y1, col, st=0, cw=3.0, ch=2.9, v0=0.0, seed=0, sash=0, opt=1, u0=0.0, n=None):
        """a → b (x, z) 로 선 벽, 바깥에서 볼 때 a 가 왼쪽. y0·y1 은 수 하나 또는 (a 쪽, b 쪽)."""
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < .02: return
        ya0, yb0 = y0 if isinstance(y0, tuple) else (y0, y0); ya1, yb1 = y1 if isinstance(y1, tuple) else (y1, y1)
        st = ST[st] if isinstance(st, str) else st
        if L < 1.08 and st not in (0, 9, 15, 17, 18): st = 0                      # 집 현관문은 너비가 꼭 1.15 m 예요: 이 기준에 걸려 문이 민벽이 되지 않게
        n = n or max(1, int(round(L / cw))); w = L / n; ym = max(ya0, yb0); f = lambda y, base: v0 + (y - base) / ch
        base = min(ya0, yb0)
        s.P.append([[a[0], ya0, a[1]], [b[0], yb0, b[1]], [b[0], yb1, b[1]], [a[0], ya1, a[1]]]); s.C.append(col)
        s.UV.append([[u0, f(ya0, base), w, ch], [u0 + n, f(yb0, base), w, ch], [u0 + n, f(yb1, base), w, ch], [u0, f(ya1, base), w, ch]]); s.S.append([st, seed % 251, SASH[sash] if isinstance(sash, str) else sash, opt])


def ring_cw(poly):
    """바깥 고리 점들을 '바깥에서 볼 때 왼쪽 → 오른쪽' 차례로"""
    c = np.array(poly.exterior.coords)[:-1]; a2 = np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
    return c if a2 < 0 else c[::-1]                       # 바깥 법선 = (-tz, tx)


def out_n(a, b): t = np.array([b[0] - a[0], b[1] - a[1]], float); t /= np.linalg.norm(t) + 1e-12; return np.array([-t[1], t[0]]), t


def cap(m, poly, y, col, hf=None):
    """평평한 윗면(다각형). hf(x, z) 를 주면 높이를 따라가요."""
    if poly.is_empty: return
    for p in ([poly] if poly.geom_type == "Polygon" else [g for g in poly.geoms if g.geom_type == "Polygon"]):
        rs = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]; v = np.concatenate(rs); e = np.cumsum([len(r) for r in rs]).astype(np.uint32)
        I = _ec.triangulate_float64(v[:, :2].astype(np.float64), e).reshape(-1, 3); n = len(m.p)
        for q in v: m.p.append(V(q[0], y if hf is None else hf(q[0], q[1]) + y, q[1])); m.c.append(col)
        for a, b, c in I:
            A, B, C_ = v[a], v[b], v[c]; up = (B[1] - A[1]) * (C_[0] - A[0]) - (B[0] - A[0]) * (C_[1] - A[1]); m.i += [n + a, n + b, n + c] if up > 0 else [n + a, n + c, n + b]


def obb(poly):
    """둘러싼 네모: (가운데, 긴 쪽 단위벡터, 긴 길이, 짧은 길이)"""
    r = np.array(poly.minimum_rotated_rectangle.exterior.coords)[:4]; e1, e2 = r[1] - r[0], r[2] - r[1]; l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
    return (r.mean(0), e1 / max(l1, 1e-9), l1, l2) if l1 >= l2 else (r.mean(0), e2 / max(l2, 1e-9), l2, l1)


def cone_(m, x, z, y, r0, r1, h, col, n=8):
    """원통·원뿔: 옆면과 윗면(가는 기둥은 윗면을 빼요)"""
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; b = len(m.p); m.p += [V(x + r0 * math.cos(t), y, z + r0 * math.sin(t)) for t in a] + [V(x + r1 * math.cos(t), y + h, z + r1 * math.sin(t)) for t in a]; m.c += [col] * (2 * n)
    for i in range(n): j = (i + 1) % n; m.i += [b + i, b + n + i, b + n + j, b + i, b + n + j, b + j]
    if r1 >= .1 or r1 > .05 and r1 < r0 * .5: m.p.append(V(x, y + h, z)); m.c.append(col); [m.i.extend([b + n + i, b + 2 * n, b + n + (i + 1) % n]) for i in range(n)]


class Fr:
    """돌린 네모 틀: x 는 t 쪽(오른쪽), z 는 바깥(n) 쪽"""
    def __init__(s, o, t, n=None): s.o = np.asarray(o, float); s.t = np.asarray(t, float); s.n = np.array([-s.t[1], s.t[0]]) if n is None else np.asarray(n, float)
    def uv(s, x, z): q = s.o + s.t * x + s.n * z; return float(q[0]), float(q[1])
    def p(s, x, y, z): q = s.o + s.t * x + s.n * z; return V(q[0], y, q[1])
    def yaw(s): return math.atan2(-s.t[1], s.t[0])           # 로컬 +x → t
    def face(s): return math.atan2(s.n[0], s.n[1])           # 간판처럼 +z 를 보는 판의 rotation.y
    def box(s, m, x0, x1, y0, y1, z0, z1, col, top=None, skip="d"):
        """상자. skip: 안 그릴 면 — d 바닥 · b 뒤(벽에 붙은 쪽) · t 위"""
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3: return
        p = [s.p(x, y, z) for y in (y0, y1) for x, z in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]
        m.quad(p[0], p[1], p[5], p[4], col); m.quad(p[1], p[2], p[6], p[5], col); m.quad(p[3], p[0], p[4], p[7], col)
        if "b" not in skip: m.quad(p[2], p[3], p[7], p[6], col)
        if "t" not in skip: m.quad(p[4], p[5], p[6], p[7], col if top is None else top)
        if "d" not in skip: m.quad(p[3], p[2], p[1], p[0], col)
    def quad(s, m, pts, col): m.quad(*[s.p(*q) for q in pts], col)


# ── 색 ──────────────────────────────────────────────────────────────────────
BRICK = [M(c, "brick") for c in ("#8d4c3a", "#96543f", "#7f4536", "#a05f45", "#87503c")]
BRICK2 = [M(c, "rust") for c in ("#7a5344", "#8a6552", "#6d4a3f", "#94705a")]
STUC = [M(c, "stucco") for c in ("#e6dfcf", "#dcd6c8", "#efe9dc", "#d3cfc4", "#e2d3b8", "#cfd3d2", "#d9c7ad", "#c9c2b2", "#e9e4da")]
TILEW = [M(c, "gtile") for c in ("#cfcdc4", "#bdbab0", "#d8d2c2", "#b7b2a6", "#c9bda6")] + [M(c, "rtile") for c in ("#d9cdb2", "#cbbd9f", "#c6b79c", "#b99c80")]
PANEL = [M(c, "panel") for c in ("#c3c2bc", "#aeb1b1", "#d2cec4", "#9a9c9d", "#b8ad9e")] + [M(c, "vpanel") for c in ("#7f868b", "#5e656b", "#a9aeb0")]
PAINT = [M(c, "stucco") for c in ("#c9d8d4", "#e8cfc0", "#d7dcc0", "#c5cfdd", "#ead9a8", "#d9b9a4")]
CONC = M("#aaa79f", "stucco"); COPE = M("#c9c6bd", "stone"); URE = [M(c, "stucco") for c in ("#6b9b7d", "#5f9072", "#7aa68a", "#84a08c")]; ROOFC = [M(c, "stucco") for c in ("#a19f97", "#b3b0a6", "#8f8e88")]
TILER = [M(c, "tiles") for c in ("#96503e", "#84453a", "#4d6a87", "#5a7490", "#5f6467", "#775041", "#5a7d69", "#a5604a", "#6b6f70")]
SLATE = [M(c, "tiles") for c in ("#8c8b86", "#7d7f80", "#99958b")]
METAL = [M(c, "rib") for c in ("#8fa3ad", "#b4bbb9", "#6d8597", "#a7b19f", "#c9c6b8")]
PL = lambda c: M(c, "plain")
SIGNC = [("#c8332c", "#ffffff"), ("#1f5fa8", "#ffffff"), ("#f4f2ea", "#1e2a38"), ("#2e7d4f", "#ffffff"), ("#f1c232", "#3a2210"), ("#22262b", "#f3e7c6"), ("#ffffff", "#c8332c"), ("#e27a26", "#ffffff"), ("#5a3a26", "#f7e9cf"), ("#0f6f78", "#ffffff"), ("#f8f6f0", "#2e7d4f"), ("#7a2436", "#ffe9c9"), ("#ece6d6", "#5a3a26")]
SHOPN = ["분식", "김밥", "칼국수", "만두", "치킨", "통닭", "족발", "국밥", "해장국", "순대국", "중화요리", "돈가스", "커피", "찻집", "빵집", "떡집", "꽈배기", "과일", "채소", "반찬", "정육점", "생선", "건어물", "쌀상회", "슈퍼", "편의점", "마트", "약국", "의원", "치과", "한의원", "안경", "시계", "금은방", "사진관", "미용실", "이발관", "세탁소", "수선", "옷가게", "신발", "가방", "이불", "한복", "꽃집", "문구", "서점", "완구", "철물", "전기", "조명", "인테리어", "부동산", "열쇠 도장", "휴대폰", "컴퓨터", "자전거", "화장품", "그릇", "가구", "도배 장판", "호프", "식당", "횟집", "고기집", "죽집", "아이스크림", "여행사", "인쇄", "표구", "악기", "낚시", "페인트"]
UPN = ["피아노 학원", "태권도", "영어 학원", "수학 학원", "미술 학원", "당구장", "노래연습장", "PC방", "만화카페", "세무사", "법무사", "건축사", "치과", "한의원", "내과", "안과", "피부과", "요가", "헬스", "독서실", "기원", "스터디카페", "인쇄 기획", "여행사", "사진 스튜디오", "공방", "보험", "회계", "설계 사무소", "미용 학원"]


# 업종마다 가게 속이 달라요(walk-town.js 의 kd): 0 선반 · 1 책 · 3 옷걸이 · 4 식당 · 5 찻집 · 6 거울(미용실) · 7 흰 벽과 접수대 · 8 정육 진열장 · 9 빵·떡·반찬 진열장 · 10 생선 진열장 · 11 금은·안경 진열장 · 12 연장 벽
KD = {}
for _k, _L in {0: "슈퍼 편의점 마트 쌀상회 완구 철물 전기 조명 페인트 화장품 그릇 악기 낚시 건어물 과일 채소 기념품 잡화 참기름 젓갈 한약재 와인 수예 생활용품", 1: "서점 문구 만화카페 도서관", 3: "옷가게 신발 가방 이불 한복 세탁소 수선 세탁 양품 모자 원단", 4: "분식 김밥 칼국수 만두 치킨 통닭 족발 국밥 해장국 순대국 중화요리 돈가스 호프 식당 횟집 고기집 죽집 조개구이 회센터 해물칼국수 꽃게탕 물회 파전 핫도그 닭꼬치 와플 파스타 스테이크 초밥 쌀국수 브런치 샐러드 맥주 국수 떡볶이 쫄면 순대 튀김 빈대떡", 5: "커피 찻집 카페 아이스크림 빙수 솜사탕", 6: "미용실 이발관 헤어 네일 요가 필라테스", 7: "약국 의원 치과 한의원 안과 부동산 여행사 휴대폰 은행 컴퓨터 사진관 인쇄 인테리어 학원 펜션 민박 호텔 모텔 오락실 사격장 노래연습장", 8: "정육점", 9: "빵집 떡집 꽈배기 반찬 베이커리 닭강정 공갈빵 찹쌀떡 어묵 한과 에그타르트 호떡", 10: "생선 수산", 11: "시계 금은방 안경", 12: "자전거 표구 가구 꽃집"}.items():
    for _n in _L.split(): KD[_n] = _k
def kd_of(n):
    """업종 표에 없는 가게는 이름에 든 말로 알아내요"""
    if n in KD: return KD[n]
    for k, ws in ((9, "김치 떡 빵 찐빵 방앗간 인삼"), (5, "카페 커피 다방 아이스크림 막걸리"), (4, "식당 국수 국밥 갈비 찌개 구이 횟집 튀김 찜 탕 중국집 한정식 포장마차 회"), (10, "새우젓 얼음"), (12, "철물 농기구 농약 수리 전파사"), (3, "의류 소창 화문석"), (1, "문구 인쇄"), (7, "학원 태권도 공방"), (0, "매점 음반 음악사 응원")):
        if any(w in n for w in ws.split()): return k
    return 0
KD.update({"열쇠 도장": 12, "도배 장판": 0, "포토 스튜디오": 7, "바다 카페": 5, "바다뷰 식당": 4})
MARKETN = ["닭강정"] * 5 + ["공갈빵"] * 2 + ["만두"] * 3 + ["쫄면", "찹쌀떡", "찹쌀떡", "어묵", "어묵", "꽈배기", "에그타르트", "호떡", "튀김", "순대", "빈대떡", "분식", "분식", "칼국수", "횟집", "생선", "생선", "건어물", "건어물", "반찬", "반찬", "채소", "채소", "과일", "과일", "정육점", "떡집", "한과", "젓갈", "참기름", "족발", "옷가게", "옷가게", "수선", "신발", "그릇", "이불", "한복", "잡화", "양품", "모자", "꽃집"]
TOWERN = ["한빛빌딩", "누리타워", "가온빌딩", "미래타워", "다온빌딩", "해오름타워", "새길빌딩", "이룸센터"]; PUBN = ["복지회관", "문화의집", "보건지소", "작은 도서관", "평생학습관", "주민센터", "생활문화센터", "청소년 문화의집"]
MENU = {4: ["백반 8,000", "김밥 3,000", "칼국수 7,000", "만두 5,000", "오늘의 메뉴", "제육 9,000"], 5: ["커피 2,500", "생과일 주스", "팥빙수", "디저트"], 9: ["갓 구웠어요", "오늘 만든 떡", "포장 됩니다"], 0: ["할인 판매", "새로 들어온 물건", "영업 중"], 3: ["세일", "여름옷 정리", "수선 됩니다"], 6: ["커트 · 파마", "예약 받아요"], 7: ["상담 환영", "영업 중"], 10: ["오늘 들어온 생선", "산지 직송"], 8: ["한우 국거리", "삼겹살"], 1: ["새 책", "문구 할인"], 11: ["시계 수리", "안경 맞춤"], 12: ["수리합니다", "영업 중"]}
NCOL = {n: (SIGNC[(i * 7) % len(SIGNC)], SIGNC[(i * 7 + 4) % len(SIGNC)]) for i, n in enumerate(SHOPN + UPN + sorted(set(MARKETN) - set(SHOPN)))}


class Town:
    def __init__(s, seed=7, near=None):
        s.F, s.FN = Facades(), Facades()                                       # 벽(걷는 곳 지도에 들어감 / 먼 배경)
        s.G, s.GN, s.D = Mesh(), Mesh(), Mesh()                                # 땅·지붕·큰 물건 / 먼 배경 / 가까이서만 그리는 잔손질
        s.R = Rnd(seed); s.signs, s.lamps, s.shopglow, s.fences, s.cars, s.lines = [], [], [], [], [], []; s.nb = 0; s.walls = []; s.solid = []; s.raster = []
        s.pilfloor = {}; s.inside = {}
        s.parked = []; s.road = None; s.walkway = None; s.hf = None; s.near = near                                                          # near(x, z) → 0 자세히 · 1 조금 · 2 먼 곳
    # ── 작은 물건 ──
    def sign(s, fr, x, y, z, w, h, t, col, vertical=False, back=False, sub=None, bare=False):
        if t in NCOL: col = NCOL[t][int(abs(x * 7 + y * 3)) % 2] if not sub else col
        bg, fg = col; q = fr.p(x, y, z); asp = round(math.log(w / h) / .16); it = {"at": [round(float(q[0]), 2), round(float(q[1]), 2), round(float(q[2]), 2)], "yaw": round(fr.face() + (math.pi if back else 0), 3), "w": round(w, 2), "h": round(h, 2), "t": t, "bg": bg, "fg": fg, "atlas": 1, "edge": "rgba(0,0,0,.18)", "k": f"{t}|{bg}|{asp}|{1 if vertical else 0}" + (f"|{sub}" if sub else "")}
        if vertical: it["vertical"] = 1
        if sub: it["s"] = sub
        if bare: it["bare"] = 1; it["k"] = "bare|" + it["k"] + "|" + fg        # 벽에 붙인 낱글자: 바탕판이 없어요
        s.signs.append(it)
    def ac(s, m, fr, x, y, z=.0):
        """벽에 매단 실외기"""
        c = PL(s.R.pick(("#e4e3dc", "#d6d5cd", "#c9c9c4"))); fr.box(m, x - .4, x + .4, y, y + .56, z + .06, z + .40, c, skip="b"); fr.quad(m, [(x - .33, y + .06, z + .405), (x + .13, y + .06, z + .405), (x + .13, y + .50, z + .405), (x - .33, y + .50, z + .405)], PL("#5b5e60")); fr.quad(m, [(x - .3, y - .05, z), (x - .3, y - .05, z + .42), (x + .3, y - .05, z + .42), (x + .3, y - .05, z)], PL("#8d8f8e"))
    def tank(s, m, x, z, y, kind=None):
        """옥상 물탱크: 노랑·파랑 플라스틱 통이나 스테인리스 통"""
        k = s.R.i(4) if kind is None else kind; r = s.R.u(.62, .9)
        fr = Fr((x, z), (1, 0)); fr.box(m, -r * .72, r * .72, y, y + .36, -r * .72, r * .72, PL("#8f908c"))
        if k == 3: cone_(m, x, z, y + .36, r, r, 1.45, PL("#c9cdce")); cone_(m, x, z, y + 1.81, r, .1, .25, PL("#b7bcbe"))
        else: c = PL(("#e0b53a", "#3f73b0", "#e9e7df")[k]); cone_(m, x, z, y + .36, r * .92, r, 1.05, c); cone_(m, x, z, y + 1.41, r, .15, .33, tint(c, .1))
    def stairhead(s, F, m, fr, x, z, y, col, seed, w=2.7, d=3.0, h=2.35):
        q = [fr.uv(x - w / 2, z - d / 2), fr.uv(x + w / 2, z - d / 2), fr.uv(x + w / 2, z + d / 2), fr.uv(x - w / 2, z + d / 2)]; pol = Polygon(q); r = ring_cw(pol)
        for k in range(4): F.quad(r[k], r[(k + 1) % 4], y, y + h, col, "gate" if k == 0 else "plain", cw=w, ch=h, seed=seed)
        cap(m, pol.buffer(.12, join_style=2), y + h, s.R.pick(ROOFC)); return pol
    def flat_roof(s, F, m, poly, y, col, det, seed, par=.85, clutter=True, green=None):
        """평지붕: 난간벽(바깥·안쪽·갓) + 옥탑·물탱크·실외기·화분·빨랫줄"""
        R = s.R; r = ring_cw(poly); n = len(r)
        for k in range(n): F.quad(r[k], r[(k + 1) % n], y, y + par, col, 0, ch=2.9, v0=4, seed=seed)
        rc = R.pick(URE) if (R.ch(.55) if green is None else green) else R.pick(ROOFC)
        if det >= 2: cap(m, poly, y + par * .55, rc); return
        inn = poly.buffer(-.18, join_style=2)
        if inn.is_empty or inn.geom_type != "Polygon": cap(m, poly, y + par, rc); return
        cap(m, inn, y + .02, rc); cap(m, poly.difference(inn), y + par, COPE)
        ri = ring_cw(inn)
        for k in range(len(ri)): F.quad(ri[(k + 1) % len(ri)], ri[k], y, y + par, shade(col, .06), 0, v0=4, seed=seed)
        if det >= 2 or not clutter: return
        c, t, L, W = obb(poly); fr = Fr(c, t)
        if min(L, W) > 6.5:
            sx, sz = R.pick((-1, 1)) * (L / 2 - 2.3), R.pick((-1, 1)) * (W / 2 - 2.4)
            if inn.contains(Point(fr.uv(sx, sz)).buffer(1.7)):
                pol = s.stairhead(F, m, fr, sx, sz, y + .02, R.pick((col, STUC[2], CONC)), seed)
                if R.ch(.5): q = pol.centroid; s.tank(m, q.x, q.y, y + 2.4)
        for _ in range(R.i(3) + (1 if L * W > 90 else 0)):
            x, z = R.u(-L / 2 + 1.3, L / 2 - 1.3), R.u(-W / 2 + 1.3, W / 2 - 1.3); q = fr.uv(x, z)
            if not inn.contains(Point(q).buffer(1.0)): continue
            k = R.i(6)
            if k < 2: s.tank(m, q[0], q[1], y)
            elif k == 2: s_ = Fr(q, t); [s_.box(m, -.45 + j * 1.0, .45 + j * 1.0, y + .1, y + .8, -.2, .2, PL("#d9d8d0")) for j in range(1 + R.i(3))]
            elif k == 3 and det == 0:                                          # 빨랫줄
                s_ = Fr(q, t)
                for e in (-1.4, 1.4): s_.box(s.D, e - .02, e + .02, y, y + 1.7, -.02, .02, PL("#9aa0a2"))
                for j in range(5): w = R.u(.3, .5); x0 = -1.2 + j * .5; s_.quad(s.D, [(x0, y + 1.65 - R.u(.5, .9), 0), (x0 + w, y + 1.65 - R.u(.5, .9), .02), (x0 + w, y + 1.65, 0), (x0, y + 1.65, 0)], PL(R.pick(("#e9e6dc", "#7f9cc0", "#c26a5a", "#d9c06a", "#8fae8c", "#4c5563"))))
            elif k == 4 and det == 0:                                          # 옥상 화분·텃밭 상자
                s_ = Fr(q, t)
                for j in range(3): s_.box(m, -.9 + j * .65, -.4 + j * .65, y, y + .32, -.22, .22, PL(R.pick(("#7a4a34", "#3f3f3d", "#8a5c40")))); bq = s_.uv(-.65 + j * .65, 0); bush_mark(m, bq[0], y + .3, bq[1], .24, "shrub", 1.1)
            else: s_ = Fr(q, t); s_.box(m, -.9, .9, y, y + 1.7, -.7, .7, PL(R.pick(("#b9bcb6", "#7d9aa8", "#a7a79e"))), top=PL("#8a9296"))
    def tile_roof(s, m, poly, y, col, rise=None, over=.45, hip=True, wall=None, F=None, seed=0):
        """모임지붕(hip) 또는 박공지붕: 네모에 가까운 집에. 처마가 over 만큼 나와요."""
        c, t, L, W = obb(poly); fr = Fr(c, t); a, b = L / 2 + over, W / 2 + over; h = rise or W * .28; e = y - over * h / (W / 2) * .5; rr = max(.05, (L - W) / 2 + over * .3) if hip else a
        A, B, C_, D_ = (-a, e, -b), (a, e, -b), (a, e, b), (-a, e, b); P, Q = (-rr, y + h, 0), (rr, y + h, 0)
        fr.quad(m, [B, A, P, Q], col); fr.quad(m, [D_, C_, Q, P], col)
        if hip: m.tri(fr.p(*A), fr.p(*D_), fr.p(*P), shade(col, .04)); m.tri(fr.p(*C_), fr.p(*B), fr.p(*Q), shade(col, .04))
        elif F is not None:
            for sx in (-1, 1):
                p0, p1 = fr.uv(sx * L / 2, -sx * -W / 2), fr.uv(sx * L / 2, sx * -W / 2); g = [fr.p(sx * L / 2, y, -W / 2), fr.p(sx * L / 2, y, W / 2), fr.p(sx * L / 2, y + h * .98, 0)]; m.tri(*g, wall)
        und = PL("#cfcabd")
        for u, v in ((A, B), (B, C_), (C_, D_), (D_, A)): fr.quad(m, [u, v, (v[0], v[1] - .16, v[2]), (u[0], u[1] - .16, u[2])], und)
        fr.quad(m, [(-a, e - .16, -b), (a, e - .16, -b), (a, e - .16, b), (-a, e - .16, b)], shade(und, .3))
        fr.box(m, -rr, rr, y + h - .02, y + h + .13, -.11, .11, shade(col, .25))
    def pipes(s, m, fr, L, y0, y1):
        """벽을 타고 내려오는 빗물관과 노란 가스관"""
        R = s.R
        side = R.pick((-1, 1))                                               # 창을 가로지르지 않게: 빗물관은 한쪽 모서리, 가스관은 반대쪽 모서리
        if R.ch(.75): x = side * (L / 2 - .25); fr.box(m, x - .05, x + .05, y0, y1, .0, .1, PL(R.pick(("#8f8f8a", "#5a4a40", "#c9c7bf"))), skip="bdt")
        if R.ch(.45): x = -side * (L / 2 - .28); fr.box(m, x - .025, x + .025, y0 + .3, y1 - 1.0, .02, .07, PL("#d8a92e"), skip="bdt"); fr.box(m, x - .15, x + .17, y0 + .9, y0 + 1.25, .02, .2, PL("#c9c6bc"), skip="b")
    # ── 건물 ──
    def ground_glass(s, F, m, a, b, y0, h, wall, seed, sash, det):
        """사무실·관공서의 1층: 유리벽, 전시창, 띠창, 돌벽을 번갈아 두고 기둥으로 나눠요(똑같은 액자 유리벽이 수십 m 이어지지 않게)"""
        a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); wide = lambda p, q, l, sd: F.quad(p, q, y0, y0 + h, wall, "wide" if l > 3 else 0, cw=2.6, ch=h, seed=sd, sash=SASH[sash] + 64, opt=max(1, int(round(l / 2.6))))
        if L < 12 or det >= 2: return wide(a, b, L, seed)
        n = max(2, int(round(L / 8.5))); R = Rnd(seed * 7 + 5); nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn); last = None
        for j in range(n):
            p, q = a + (b - a) * j / n, a + (b - a) * (j + 1) / n; kd = R.pick([k_ for k_ in ("glass", "glass", "glass", "wide", "shopup", "solid") if k_ != last or k_ == "glass"]); last = kd
            if kd == "wide": wide(p, q, L / n, seed + j * 3)
            elif kd == "solid": F.quad(p, q, y0, y0 + h, shade(wall, .07), "home", cw=4.2, ch=h, seed=seed + j, sash=sash)
            else: F.quad(p, q, y0, y0 + h, wall, kd, cw=1.7 if kd == "glass" else 3.0, ch=h, seed=seed + j * 5, sash=sash)
            if j: x = L * j / n - L / 2; fr.box(m, x - .26, x + .26, y0 - .1, y0 + h - .12, .0, .16, shade(wall, .12), skip="bd")
    def doorat(s, p):
        """드나드는 문 자리: 그 앞에는 의자·항아리·오토바이를 놓지 않아요"""
        if not hasattr(s, "doors"): s.doors = []
        s.doors.append((float(p[0]), float(p[1])))
    # ── 실제 가게 이름과 벽 재료(make_town.py 의 RK: 건축물대장 구조·지은 해, 상가정보) ──
    real = None; real_only = False
    GENERIC = (("과일", "과일"), ("채소", "채소"), ("정육", "정육점"), ("수산물", "생선"), ("건어물", "건어물"), ("반찬", "반찬"), ("떡", "떡집"), ("빵", "빵집"), ("도넛", "빵집"), ("카페", "카페"), ("찻집", "찻집"), ("아이스크림", "아이스크림"), ("빙수", "빙수"), ("치킨", "치킨"), ("김밥", "김밥"), ("만두", "만두"), ("분식", "분식"), ("중국", "중화요리"), ("중식", "중화요리"), ("국수", "칼국수"), ("칼국수", "칼국수"), ("횟집", "횟집"), ("해산물", "횟집"), ("족발", "족발"), ("미용", "미용실"), ("이용", "이발관"), ("네일", "네일"), ("약국", "약국"), ("의원", "의원"), ("치과", "치과"), ("한의", "한의원"), ("안경", "안경"), ("시계", "금은방"), ("의류", "옷가게"), ("한복", "한복"), ("신발", "신발"), ("가방", "가방"), ("세탁", "세탁소"), ("꽃", "꽃집"), ("화초", "꽃집"), ("서점", "서점"), ("문구", "문구"), ("철물", "철물"), ("슈퍼", "슈퍼"), ("편의점", "편의점"), ("마트", "마트"), ("휴대폰", "휴대폰"), ("화장품", "화장품"), ("부동산", "부동산"), ("학원", "학원"), ("교습", "학원"), ("음식", "식당"), ("한식", "식당"), ("일식", "초밥"), ("서양식", "파스타"))
    def generic(s, mid, small):
        """업종 이름 → 가게 속과 앞 물건을 고르는 갈래(글씨로는 쓰지 않아요)"""
        for w, g in s.GENERIC:
            if w in small: return g
        for w, g in s.GENERIC:
            if w in mid: return g
        return ""
    def real_begin(s):
        """이 건물의 1층 가게와 위층 가게(이름 있는 것만)를 층별로 나눠 둬요"""
        r = s.real; s.shop1, s.shopup = [], []; s.look = getattr(r, "look", None) if r is not None else None
        if r is None: return
        for nm, mid, small, fl, x, z in r.shops:
            it = (nm, s.generic(mid, small))
            if fl.isdigit() and int(fl) > 1: s.shopup.append((int(fl), *it))
            elif fl in ("", "1"): s.shop1.append(it)
        s.shop1.sort(key=lambda q: not q[0])
        g = (s.look or {}).get("signs") or {}
        if g:                                                                   # 거리 사진에서 본 간판이 상가 자료보다 먼저예요(자료에는 없지만 사진에 보이는 간판도)
            z = lambda n: n.replace(" ", ""); same = lambda a_, b_: len(z(a_)) > 1 and len(z(b_)) > 1 and (z(a_) in z(b_) or z(b_) in z(a_)); up = {q[1] for q in s.shopup}
            seen = [q for q in s.shop1 if q[0] and any(same(q[0], n) for n in g)]; more = [(n, s.generic(n, n)) for n in g if not any(same(n, q[0]) for q in s.shop1 if q[0]) and not any(same(n, u) for u in up)][:4]
            s.shop1 = seen + more + [q for q in s.shop1 if q not in seen]
    LMAT = dict(brick="brick", tile="gtile", stone="panel", stucco="stucco", panel="panel", metal="rib", wood="wood", glass="panel", pebble="ashlar")
    def lw(s, wall, up=False):
        """거리 사진을 보고 적어 둔 벽(looks.py): 있으면 그 색과 재료로"""
        k = s.look
        if not k: return wall
        c, m = (k.get("w2") or k.get("w"), k.get("m2") or k.get("m")) if up else (k.get("w"), k.get("m")); return M(c, s.LMAT.get(m, "stucco")) if c else wall
    def tag(s, k): return ((s.look or {}).get("x") or {}).get(k)
    def lwin(s, up): return {"strip": "shopup", "punched": "home", "curtain": "glass", "few": "plain"}.get((s.look or {}).get("win"), up)
    def lsash(s, sash): v = (s.look or {}).get("sash"); return {"dark": "black"}.get(v, v) if v in ("white", "silver", "dark", "brown", "black", "green") else sash
    def lsign(s, name, col):
        """그 가게 간판의 실제 바탕색·글자색을 적어 두었으면 그대로"""
        g = (s.look or {}).get("signs") or {}; n = name.replace(" ", "")
        for k, v in g.items():
            q = k.replace(" ", "")
            if len(q) > 1 and len(n) > 1 and (q == n or q in n or n in q): return tuple(v)
        return col
    def lroof(s, F, m, poly, H, wall, W):
        """거리 사진에서 경사지붕으로 보인 집"""
        v = (s.look or {}).get("roof") or ""
        if ":" not in v or poly.area / max(1e-6, obb(poly)[2] * obb(poly)[3]) < .8: return False
        k, c = v.split(":", 1); s.tile_roof(m, poly, H, M(c, "tiles" if k == "tile" else "rib"), rise=max(.8, W * .2), over=.35, hip=k == "tile", wall=wall, F=F); return True
    def realhf(s, floors, h0, hf):
        """건축물대장의 높이가 있으면 층 높이를 거기에 맞춰요(말이 되는 범위에서만)"""
        r = s.real
        return float(min(4.6, max(2.6, (r.hh - h0 - .4) / (floors - 1)))) if r is not None and r.hh > 4 and floors > 1 and 2.3 < r.hh / floors < 6 else hf
    def wallpick(s, default):
        """실제 건물은 건축물대장의 구조와 지은 해에 맞는 재료 가운데서 골라요(색은 자료에 없어 어림이에요)"""
        r = s.real
        if r is None or not r.struct: return default
        t = r.struct; new = r.year >= 2005
        if any(w in t for w in ("벽돌", "연와", "블록", "블럭", "조적")): return (BRICK, BRICK, BRICK2, STUC, TILEW, BRICK, PAINT)
        if "석" in t and "석면" not in t: return ([M("#b8b0a2", "ashlar"), M("#a9a294", "ashlar")],)
        if "목" in t: return (STUC, PAINT)
        if "철골철근" in t or "콘크리트" in t: return (PANEL, STUC, PANEL, BRICK) if new else (TILEW, STUC, BRICK, TILEW)
        if "철골" in t or "조립" in t or "판넬" in t or "컨테이너" in t: return (PANEL, METAL)
        return default
    def fresh(s, names):
        """바로 앞에 쓴 이름을 피해 골라요(같은 간판이 나란히 붙지 않게)"""
        q = getattr(s, "used_", []); n = s.R.pick(names)
        for _ in range(6):
            if n not in q: break
            n = s.R.pick(names)
        s.used_ = (q + [n])[-6:]; return n
    def shopfront(s, F, fr, L, y0, h0, wall, seed, det, market=False, entr=True, hf=None, lift=.05):
        """1층 가게 줄: 유리 가게·셔터·드나드는 문 + 간판 + 차양. fr: 벽 가운데(바깥을 보는 틀), L: 벽 길이"""
        if det < 2: s.aprons = getattr(s, "aprons", []) + [[tuple(fr.uv(-L / 2 - .3, -.3)), tuple(fr.uv(L / 2 + .3, -.3)), tuple(fr.uv(L / 2 + .3, 2.7)), tuple(fr.uv(-L / 2 - .3, 2.7))]]      # 가게 앞은 풀밭이 아니라 포장한 바닥
        R = s.R; x = -L / 2; units = []; ew = 1.5 if entr and L > 7.5 else 0; ex = R.pick((0, 1))
        sl_ = 0.0 if hf is None else abs(hf(*fr.uv(-L / 2 + .3, .4)) - hf(*fr.uv(L / 2 - .3, .4))) / max(L, 1.0)     # 앞길의 기울기
        rest = L - ew; n = max(1, int(round(rest / (R.u(3.6, 5.4) if sl_ < .07 else R.u(2.7, 3.4)))))
        if s.real is not None: m_ = min(len(s.shop1), max(1, int(rest / 2.5))); n = max(m_, int(round(rest / 6.5)), 1); named_ = [s.shop1.pop(0) for _ in range(m_)]; at_ = sorted(R.i(97) * 0 + int((j + .5) * n / max(1, m_)) for j in range(m_)); names_ = [None] * n; [names_.__setitem__(a_, q_) for a_, q_ in zip(at_, named_)]
        w = rest / n; order = [("e", ew)] if ew and ex == 0 else []
        order += [("s", w)] * n; order += [("e", ew)] if ew and ex == 1 else []
        for kind, ww in order:
            a, b = fr.uv(x, 0), fr.uv(x + ww, 0); g = .16 if ww > 2 else .05; pa, pb = fr.uv(x + g, 0), fr.uv(x + ww - g, 0); yt = y0 + h0
            if hf is not None: e0_, em_, e1_ = (hf(*fr.uv(x + v_, .3)) for v_ in (g, ww / 2, ww - g)); gf_ = max(em_, max(e0_, e1_) - .38) + lift
            yb = y0 if hf is None else min(gf_, yt - 2.35) if gf_ > y0 else gf_           # 비탈길: 가게마다 문 앞 길 높이에 바닥을 맞춰요(높은 쪽은 조금 묻히고 낮은 쪽은 받침이 보여요). 길이 건물 바닥보다 높으면 문턱도 올려요
            ys_ = yb - .6 if hf is None else min([yb] + [hf(*fr.uv(x + ww * k_ / 2, e_)) for k_ in range(3) for e_ in (.0, .3)]) - .45      # 받침은 가장 낮은 땅 밑까지: 가파른 길가 가게의 낮은 쪽이 떠 보이지 않게
            if hf is not None and gf_ > yt - 2.55:                             # 비탈 위쪽이라 가게가 땅에 묻히는 칸: 가게 대신 벽으로 막아요
                F.quad(a, b, ys_, yt, wall, 0, ch=2.9, seed=seed); x += ww; continue
            F.quad(a, pa, ys_, yt, wall, 0, ch=2.9, seed=seed); F.quad(pb, b, ys_, yt, wall, 0, ch=2.9, seed=seed); F.quad(pa, pb, ys_, yb, shade(CONC, .1), 0, seed=seed); hh = yt - yb; hg = min(hh, 3.7)
            if hh > hg + .05: F.quad(pa, pb, yb + hg, yt, wall, 0, v0=1, ch=2.9, seed=seed)
            if kind == "e": s.doorat(fr.uv(x + ww / 2, 0)); F.quad(pa, pb, yb, yb + hg, wall, "door", cw=ww, ch=hg, seed=seed + 7, sash=R.pick(("silver", "black", "brown")))
            else:
                shut = R.ch(.13 if not market else .06); nc = max(1, int(round((ww - 2 * g) / 1.45))); rn_ = None
                if s.real is not None: q_ = names_.pop(0); rn_ = q_[0] if q_ else ""; nm = q_[1] if q_ else ""; shut = q_ is None and R.ch(.3 if not s.look else .85 if s.tag("shut") else .10)      # 자료에 없는 칸은 이름 없는 가게로
                elif s.real_only: nm = rn_ = ""
                else: nm = s.fresh(MARKETN if market else SHOPN)
                F.quad(pa, pb, yb, yb + hg, wall if not shut else M("#8c8f8f", "plain"), "shutter" if shut else "shop", n=nc if not shut else 1, ch=hg, seed=seed + len(units) * 13 + 3, sash=SASH[R.pick(("silver", "black", "silver", "white", "wood", "brown"))] + (0 if shut else 8 * (kd_of(nm) + 1)), opt=nc)
                units.append((x + g, x + ww - g, shut, yb, hg, nm, rn_))
            x += ww
        if det >= 2: return
        for x0, x1, shut, yb, hg, t, rn_ in units:
            col = s.lsign(rn_ or t or "", R.pick(SIGNC)); hs = R.u(.62, .86); ys = yb + hg - hs - .06; wd = x1 - x0; pc = PL(col[0])
            
            if rn_ == "": fr.box(s.D if det else s.G, x0 - .04, x1 + .04, ys + hs - .16, ys + hs, .02, .10, PL("#8d8f8e"), skip="b")           # 이름을 모르는 가게: 간판 없이 문틀 위 띠만
            else: fr.box(s.D if det else s.G, x0 - .04, x1 + .04, ys, ys + hs, .02, .16, shade(pc, .12) if R.ch(.8) else PL("#d9d6cc"), skip="b"); s.sign(fr, (x0 + x1) / 2, ys + hs / 2, .172, wd * .98, hs * .94, rn_ or t, col)
            awn = not shut and rn_ != "" and R.ch(.30 if not market else .6); awn = awn if not s.look else bool(s.look.get("awn")) and not shut; q = fr.p((x0 + x1) / 2, ys - (.75 if awn else .1), .5); s.shopglow.append([round(float(v), 2) for v in q])
            if awn:                    # 접이식 차양
                ac = R.pick(("#c8453a", "#2f6b4a", "#2d5b8c", "#d9b03c", "#e8e4d8", "#7a4a34")) if not s.look else s.look["awn"]; d = R.u(.8, 1.25); y = ys - .04; k = max(2, int(wd / .55)); c1, c2 = PL(ac), PL("#efeade") if R.ch(.6) else PL(ac)
                for j in range(k): u0, u1 = x0 + wd * j / k, x0 + wd * (j + 1) / k; cc = c1 if j % 2 else c2; fr.quad(s.D, [(u0, y - .42, d), (u1, y - .42, d), (u1, y, .05), (u0, y, .05)], cc); fr.quad(s.D, [(u0, y - .62, d), (u1, y - .62, d), (u1, y - .42, d), (u0, y - .42, d)], cc)
            if det == 0:
                yg = (lambda u, v: hf(*fr.uv(u, v)) + .02) if hf is not None else (lambda u, v: yb - lift + .02)
                hh_ = [yg(u, v) for u in (x0, (x0 + x1) / 2, x1) for v in (.4, 1.2)]; tilt_ = max(hh_) - min(hh_)                                             # 비탈진 보도에는 평상·진열대를 놓지 않아요(땅에 묻히거나 떠요)
                if not shut and (rn_ is None or t) and R.ch(.38 if not market else .9) and tilt_ < .32: s.goods(fr, x0, x1, yg, t, market)
                if not shut and rn_ and len(rn_) < 8 and R.ch(.2): s.stand_sign(fr, x1 - .4, .62, yg(x1 - .4, .62), rn_)      # 세움 간판에도 그 가게 이름만
    def stand_sign(s, fr, x, z, y, txt):
        """불 들어오는 세로 입간판: 받침·테두리·앞뒤 글씨"""
        R = s.R; m = s.D; c = R.pick(("#22262b", "#8d9296", "#5a3a26")); hh = R.u(1.05, 1.3); fr.box(m, x - .27, x + .27, y, y + .1, z - .2, z + .2, PL("#3a3d40")); fr.box(m, x - .24, x + .24, y + .1, y + hh, z - .09, z + .09, PL(c)); col = R.pick(SIGNC)
        f2 = Fr(fr.uv(x, z), fr.t, fr.n); s.sign(f2, 0, y + .1 + (hh - .1) / 2, .1, .42, hh - .22, txt.replace(" ", ""), col, vertical=True); s.sign(f2, 0, y + .1 + (hh - .1) / 2, -.1, .42, hh - .22, txt.replace(" ", ""), col, vertical=True, back=True)
        q = fr.uv(x, z); s.fences.append([round(q[0], 2), round(q[1], 2), .3, round(y - .5, 2), round(y + 2, 2)])
    def goods(s, fr, x0, x1, yg, t, market=False):
        """가게 앞 물건: 업종마다 달라요. yg(u, v) = 그 자리의 바닥 높이. 앞줄에는 울타리를 두어 뚫고 지나가지 않아요."""
        R = s.R; m = s.D; W_ = x1 - x0; y0 = max(yg(x0, .6), yg(x1, .6)) - .02; HP = lambda c: M(c, "heap"); dep = 1.0
        def tray(a, b, z0, z1, y, h, body, top, tilt=.0, lip=.03):              # 물건을 담은 상자: 윗면은 heap 재질(둥근 알갱이)
            fr.box(m, a, b, y, y + h, z0, z1, body, skip="dbt"); fr.quad(m, [(a, y + h + tilt, z0), (b, y + h + tilt, z0), (b, y + h, z1), (a, y + h, z1)][::-1], top)
            if tilt: fr.quad(m, [(a, y + h, z0), (b, y + h, z0), (b, y + h + tilt, z0), (a, y + h + tilt, z0)], body); m.tri(fr.p(b, y + h, z1), fr.p(b, y + h, z0), fr.p(b, y + h + tilt, z0), body); m.tri(fr.p(a, y + h, z0), fr.p(a, y + h, z1), fr.p(a, y + h + tilt, z0), body)
        def table(a, b, z0, z1, h, col):
            fr.box(m, a, b, y0 + h - .05, y0 + h, z0, z1, col); [fr.box(m, u - .025, u + .025, y0 - .4, y0 + h - .05, v - .025, v + .025, PL("#6c7174")) for u in (a + .05, b - .05) for v in (z0 + .05, z1 - .05)]
        cut = lambda w: np.linspace(x0 + .08, x1 - .08, max(2, int((W_ - .16) / w) + 1))
        if t in ("과일", "채소", "슈퍼", "마트"):
            P = ["#d9742a", "#c8372e", "#e6bf3a", "#8d3a54", "#e8913a", "#b8c24a", "#d8536a"] if t == "과일" else ["#6f9a3c", "#4f7a34", "#e9e4d2", "#d9742a", "#8aa84a", "#7a4a78", "#c8372e", "#c9b27a"]; X = cut(.7)
            for k in range(len(X) - 1):
                bd = PL(R.pick(("#3f7f5a", "#d8d4c6", "#a3563f", "#8a6a48", "#3d6ea8"))); [tray(X[k] + .02, X[k + 1] - .02, .22 + r_ * .5, .70 + r_ * .5, y0, .62 - .22 * r_, bd, HP(R.pick(P)), .14) for r_ in range(2)]
            dep = 1.24
        elif t in ("생선", "횟집", "수산", "회센터", "조개구이", "꽃게탕"):
            if t == "생선" or R.ch(.3):
                X = cut(.85)
                for k in range(len(X) - 1):
                    tray(X[k] + .02, X[k + 1] - .02, .25, 1.1, y0 + .38, .22, PL("#eef0ee"), HP("#dfe9ee"), .12); fc = PL(R.pick(("#8f9aa3", "#b9c2c8", "#6f7b86", "#c98a7a")))
                    for i in range(5): u = X[k] + .12 + (X[k + 1] - X[k] - .24) * (i + .5) / 5; z = .42 + .1 * (i % 2); yy = y0 + .74 - (z - .25) * .14; fr.quad(m, [(u - .05, yy, z + .22), (u, yy + .02, z + .42), (u + .05, yy, z + .22), (u, yy + .035, z)], fc); fr.quad(m, [(u, yy + .02, z + .04), (u + .05, yy + .02, z - .06), (u, yy + .03, z - .02), (u - .05, yy + .02, z - .06)], shade(fc, .15))
                fr.box(m, x0 + .1, x1 - .1, y0, y0 + .38, .3, 1.05, PL("#5f7f9a"), skip="db"); dep = 1.12
            else:                                                              # 수조
                n = max(1, int(W_ / 1.5))
                for k in range(n):
                    a, b = x0 + .1 + (W_ - .2) * k / n, x0 + .1 + (W_ - .2) * (k + 1) / n - .06; fr.box(m, a, b, y0, y0 + .5, .2, .95, PL("#3f4a52")); fr.box(m, a, b, y0 + .5, y0 + 1.15, .2, .95, PL("#8fc3d2"), top=PL("#c9e4ea")); [fr.box(m, a - .01, b + .01, y0 + v, y0 + v + .04, .19, .97, PL("#c9cdcc")) for v in (.5, 1.13)]
                    for i in range(4): u = R.u(a + .2, b - .2); v = y0 + R.u(.62, 1.0); fr.quad(m, [(u - .13, v, .962), (u, v - .05, .962), (u + .13, v, .962), (u, v + .05, .962)], PL(R.pick(("#4b5a63", "#c46a4a", "#6d7f88"))))
                dep = 1.0
        elif kd_of(t) == 9 or t in ("만두", "분식", "튀김", "순대", "치킨", "통닭", "족발", "빈대떡", "쫄면", "김밥", "핫도그", "떡볶이"):
            table(x0 + .06, x1 - .06, .22, .98, .82, PL("#c9cdcd")); fr.box(m, x0 + .06, x1 - .06, y0 + .1, y0 + .74, .92, .96, PL(R.pick(("#c8332c", "#e8a33a", "#f1ede2", "#2e7d4f", "#d9742a"))), skip="b"); X = cut(.62)
            for k in range(len(X) - 1):
                u = (X[k] + X[k + 1]) / 2; q = fr.uv(u, .58); r_ = R.i(3)
                if t == "만두" or t == "찹쌀떡" and r_ == 0:                        # 찜통
                    for i in range(2 + R.i(3)): cone_(m, q[0], q[1], y0 + .82 + i * .15, .25, .25, .14, PL("#c9a878" if i % 2 else "#b8945f"), n=9); top = y0 + .96 + i * .15
                    G_ = [V(q[0] + .22 * math.cos(a), top + .005, q[1] + .22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; b_ = len(m.p); m.p += [V(q[0], top + .02, q[1])] + G_; m.c += [HP("#efe9da")] * 9; [m.i.extend([b_, b_ + 1 + (i + 1) % 8, b_ + 1 + i]) for i in range(8)]
                elif t in ("닭강정", "튀김", "치킨", "통닭", "꽈배기", "호떡", "핫도그") and r_ == 0:   # 튀김 솥
                    cone_(m, q[0], q[1], y0 + .82, .2, .29, .2, PL("#2b2d2f"), n=10); G_ = [V(q[0] + .27 * math.cos(a), y0 + .985, q[1] + .27 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]; b_ = len(m.p); m.p += [V(q[0], y0 + .99, q[1])] + G_; m.c += [HP("#b06a2c")] * 11; [m.i.extend([b_, b_ + 1 + (i + 1) % 10, b_ + 1 + i]) for i in range(10)]
                else:
                    c = {"닭강정": ("#b5421f", "#a83a1c", "#c25a26"), "튀김": ("#d8a04a", "#c98a3a"), "반찬": ("#b8402c", "#5f8a3c", "#c98a3a", "#7a4a34", "#e0d6b8"), "젓갈": ("#b8402c", "#a8543c"), "떡집": ("#efe6d6", "#a8c48a", "#e8b0b8", "#8a6a4a"), "찹쌀떡": ("#f2ede2", "#e9e0cf"), "어묵": ("#d9b27a", "#c99a5a"), "공갈빵": ("#d9a860", "#cf9a50"), "빈대떡": ("#c99a4a",), "분식": ("#c8372e", "#b8402c", "#d8a04a"), "떡볶이": ("#c8372e",), "순대": ("#4a2f2a", "#5a3a30"), "족발": ("#7a4028", "#8a5030"), "쫄면": ("#c8472e", "#e0c060"), "김밥": ("#2f3a30", "#e9e4d2")}.get(t, ("#d9a860", "#c98a4a", "#e6c890", "#a8683a"))
                    tray(X[k] + .03, X[k + 1] - .03, .3, .9, y0 + .82, .07, PL("#d9dcdc"), HP(R.pick(c)), .05)
            if R.ch(.6): fr.box(m, x0 + .06, x1 - .06, y0 + 1.42, y0 + 1.44, .5, .98, PL("#dfe6e8"), skip=""); [fr.box(m, u - .012, u + .012, y0 + .82, y0 + 1.42, .94, .97, PL("#a9aeb0")) for u in (x0 + .08, x1 - .08)]
        elif t in ("건어물", "쌀상회", "참기름", "한약재", "정육점", "잡화", "젓갈") and t != "정육점":
            X = cut(.66)
            for k in range(len(X) - 1):
                for r_ in range(2):
                    q = fr.uv((X[k] + X[k + 1]) / 2, .5 + r_ * .55); hh = .5 - .14 * r_; cone_(m, q[0], q[1], y0 - .05, .25, .27, hh, PL(R.pick(("#d8cdb0", "#c9b88f", "#e6e0d0", "#8f6b45"))), n=8); G_ = [V(q[0] + .26 * math.cos(a), y0 - .05 + hh, q[1] + .26 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; b_ = len(m.p); m.p += [V(q[0], y0 + .03 + hh, q[1])] + G_; m.c += [HP(R.pick(("#c9a06a", "#8a5a3a", "#e6dcc2", "#a8703a", "#5f4a3a", "#d8b878")))] * 9; [m.i.extend([b_, b_ + 1 + (i + 1) % 8, b_ + 1 + i]) for i in range(8)]
            dep = 1.35
        elif kd_of(t) == 3 and t not in ("신발", "가방", "세탁소", "세탁"):
            for zz in (.55,) if not market else (.45, .95):                      # 옷걸이
                a, b = x0 + .15, x1 - .15; fr.box(m, a, b, y0 + 1.5, y0 + 1.53, zz - .015, zz + .015, PL("#b9bdbf"), skip=""); [fr.box(m, u - .015, u + .015, y0, y0 + 1.5, zz - .015, zz + .015, PL("#b9bdbf")) for u in (a, b)]; [fr.box(m, u - .02, u + .02, y0, y0 + .04, zz - .25, zz + .25, PL("#8d9296")) for u in (a, b)]
                u = a + .1
                while u < b - .08: h = R.u(.62, 1.05); c = PL(R.pick(("#7f9cc0", "#c26a5a", "#e9e6dc", "#4c5563", "#d9c06a", "#8fae8c", "#b48aa8", "#2b2f36", "#d98a6a", "#5f7f8a"))); fr.quad(m, [(u, y0 + 1.48, zz + .02), (u, y0 + 1.36, zz + .2), (u, y0 + 1.48 - h, zz + .22), (u, y0 + 1.48 - h, zz - .2)], c); fr.quad(m, [(u, y0 + 1.48, zz + .02), (u, y0 + 1.48 - h, zz - .2), (u, y0 + 1.36, zz - .18), (u, y0 + 1.48, zz + .02)], c); u += R.u(.09, .15)
            dep = .8 if not market else 1.2
        elif t in ("신발", "가방", "양품", "모자", "그릇", "완구", "생활용품", "철물", "화장품", "문구", "서점", "기념품", "수예"):
            for r_ in range(3):                                                # 층층이 놓은 진열대
                z0, z1, hh = .2 + r_ * .3, .5 + r_ * .3, .85 - r_ * .27; fr.box(m, x0 + .1, x1 - .1, y0 - .1, y0 + hh, z0, z1, PL("#e4e0d4"), skip="b"); u = x0 + .16
                while u < x1 - .3:
                    w = R.u(.14, .26); c = PL(R.pick(("#2b2f36", "#8a5a3a", "#e9e6dc", "#c8332c", "#3d6ea8", "#d9b03c", "#8fae8c", "#b48aa8", "#c9cdcc")))
                    if t == "그릇": q = fr.uv(u + .1, (z0 + z1) / 2); cone_(m, q[0], q[1], y0 + hh, .06, .1, R.u(.06, .22), PL(R.pick(("#f2f1ec", "#dfe6ea", "#c9cdcd", "#e9d9c0", "#8fb0c8"))), n=8)
                    else: fr.box(m, u, u + w, y0 + hh, y0 + hh + R.u(.07, .2), z0 + .05, z1 - .05, c)
                    u += w + .06
            dep = 1.12
        elif t == "꽃집" or R.ch(.45):
            n = 9 if t == "꽃집" else 3 + R.i(3)
            for j in range(n): xx = x0 + .25 + (W_ - .5) * ((j % 5) + .5) / 5; zz = .42 + .4 * (j // 5); q = fr.uv(xx, zz); yy = yg(xx, zz); cone_(m, q[0], q[1], yy, .13, .18, .32, PL(R.pick(("#8a4b34", "#3f4245", "#d9d4c6", "#a86a4a"))), n=7); bush_mark(m, q[0], yy + .28, q[1], R.u(.13, .2), "azalea" if t == "꽃집" and R.ch(.6) else "shrub", 1.2)
            dep = .7
        elif R.ch(.5):
            c = PL(R.pick(("#2f6db0", "#c8332c", "#3c8a55"))); dep = 1.0         # 플라스틱 의자
            x0_ = x0
            for j in range(2): y0 = yg(x0_ + .7 + j * 1.1, .7); fr.box(m, x0 + .5 + j * 1.1, x0 + .92 + j * 1.1, y0 + .38, y0 + .43, .5, .92, c); fr.box(m, x0 + .5 + j * 1.1, x0 + .92 + j * 1.1, y0 + .43, y0 + .82, .5, .54, c); [fr.box(m, x0 + .5 + j * 1.1 + a, x0 + .54 + j * 1.1 + a, y0 - .1, y0 + .38, b_, b_ + .04, c) for a in (0, .38) for b_ in (.5, .88)]
            x1 = min(x1, x0 + 2.2)
        else: y0 = yg(x0 + 1.1, .8); fr.box(m, x0 + .3, min(x1, x0 + 2.0), y0 + .32, y0 + .42, .3, 1.35, PL("#b98a55")); [fr.box(m, x0 + .35 + a, x0 + .43 + a, y0 - .1, y0 + .32, b_, b_ + .08, PL("#7a5736")) for a in (0, 1.5) for b_ in (.35, 1.2)]; dep = 1.4; x1 = min(x1, x0 + 2.0)
        A_, B_ = fr.uv(x0, dep), fr.uv(x1, dep); s.fences.append([round(A_[0], 2), round(A_[1], 2), round(B_[0], 2), round(B_[1], 2), round(y0 - 1, 2), round(y0 + 2, 2)])
    def steps(s, fr, x, w, ytop, ybot, z0=0.0, col=None):
        """문 앞 디딤돌 계단: 문턱(ytop)에서 길(ybot)까지"""
        col = col or COPE; g_ = lambda z: min(s.hf(*fr.uv(x + e, z)) for e in (-w / 2, 0, w / 2)) if s.hf is not None else ybot
        d = ytop - min(ybot, g_(z0 + .9) if s.hf is not None else ybot); n = max(1, int(math.ceil(d / .19))); r_ = d / n
        if s.hf is not None and s.walkway is not None and n * .27 > 1.1:        # 문턱이 높은데 바로 앞이 보도·골목이면: 길을 막고 내려오는 대신 벽을 따라 옆으로 내려오는 계단
            q_ = [k_ for k_ in np.arange(.5, n * .27 + .3, .25) if s.walkway.contains(_Pt(*fr.uv(x, z0 + k_)))]
            if q_:
                dp = max(.85, min(1.25, q_[0] + .55)); hg = lambda u: max(s.hf(*fr.uv(u, z0 + .2)), s.hf(*fr.uv(u, z0 + dp))); lg = lambda u: min(s.hf(*fr.uv(u, z0 + .05)), s.hf(*fr.uv(u, z0 + dp)))
                sg = max((1, -1), key=lambda q: hg(x + q * (w / 2 + 1.6))); fr.box(s.G, x - w / 2 - .1, x + w / 2 + .1, lg(x) - .5, ytop, z0, z0 + dp, col); u = x + sg * (w / 2 + .1); y = ytop
                for i in range(30):
                    y -= .185; c0, c1 = sorted((u, u + sg * .28))
                    if y - lg((c0 + c1) / 2) < .05: break
                    fr.box(s.G, c0, c1, lg((c0 + c1) / 2) - .5, y, z0, z0 + dp, col); u += sg * .28
                zr = z0 + dp - .06; c = PL("#8f979c"); P_ = [(x - sg * (w / 2), ytop), (x + sg * (w / 2 + .1), ytop), (u, y + .185)]                       # 바깥쪽 난간
                for (u0, v0_), (u1, v1_) in zip(P_[:-1], P_[1:]):
                    for h_ in (.9, .5): s.G.beam(fr.p(u0, v0_ + h_, zr), fr.p(u1, v1_ + h_, zr), .045, .045, c)
                for u0, v0_ in P_: s.G.beam(fr.p(u0, v0_ - .05, zr), fr.p(u0, v0_ + .9, zr), .05, .05, c)
                e0, e1 = fr.uv(P_[0][0], zr), fr.uv(P_[1][0], zr); s.fences.append([round(float(v), 2) for v in (*e0, *e1)] + [round(ytop - 1, 2), round(ytop + 1.4, 2)]); return
        for i in range(26):                                                     # 땅이 앞으로 더 내려가면 단을 더 놓고, 밑면은 늘 땅속까지: 비탈에서 계단이 공중에 뜨지 않아요
            y = ytop - i * r_; z = z0 + i * .27; gy = min(g_(z), g_(z + .5))
            if i and y - gy < .06 or i and s.road is not None and s.road.contains(_Pt(*fr.uv(x, z + .2))): break
            fr.box(s.G, x - w / 2, x + w / 2, min(gy, ybot if s.hf is None else gy) - .4, y, z, z + .27 + (.35 if i == 0 else 0), col)
    def door_at(s, fr, L, ytop, w=1.7):
        """벽을 따라 문턱 차이가 가장 작은 자리(길이 가장 높은 곳)를 골라요: (x, 그 자리 길 높이)"""
        if s.hf is None or L < w + 1.6: return 0.0, ytop - .25
        X = np.linspace(-L / 2 + w / 2 + .7, L / 2 - w / 2 - .7, 5); best = min(X, key=lambda x: (abs(max(0, ytop - s.hf(*fr.uv(x, .6)))) // .12, abs(x))); return float(best), float(s.hf(*fr.uv(best, .6)))
    def wall_door(s, F, fr, L, y0, y1, xd, wd, wall, st, cw, ch, seed, sash, door, hd=2.3, v0=0, dsash="brown", doff=.03, dy=0.0):
        """창이 있는 벽에 문 하나: 문이 놓이는 칸은 창 없이 비워요"""
        s.doorat(fr.uv(xd, 0))
        g = wd / 2 + .3; xs = [(-L / 2, xd - g, st), (xd - g, xd + g, 0), (xd + g, L / 2, st)]
        for i, (a, b, k) in enumerate(xs):
            if b - a > .05: F.quad(fr.uv(a, 0), fr.uv(b, 0), y0, y1, wall, k if b - a > 1.7 else 0, cw=cw, ch=ch, seed=seed + i, sash=sash, v0=v0)
        F.quad(fr.uv(xd - wd / 2, doff), fr.uv(xd + wd / 2, doff), y0 + dy, y0 + dy + hd, wall, door, n=1, ch=hd, seed=seed + 5, sash=dsash)
    def building(s, poly, y0, kind, floors, fronts, seed, det=0, ylo=None, zone="town"):
        """poly: 바닥 모양, y0: 1층 바닥, fronts[k]: 고리 k 번째 변이 보는 길(0 없음·1 골목·2 큰길·3 시장), ylo: 가장 낮은 땅"""
        s.real_begin(); R = s.R; far = det >= 2; F = s.FN if det >= 2 else s.F; m = s.GN if det >= 2 else s.G; r = ring_cw(poly); n = len(r); ylo = y0 if ylo is None else ylo; s.nb += 1
        Ls = [math.hypot(*(r[(k + 1) % n] - r[k])) for k in range(n)]; main = max(range(n), key=lambda k: (fronts[k], Ls[k])); hf = 2.9
        if kind == "shop":
            old = floors <= 3 and R.ch(.5) if s.real is None or not s.real.year else s.real.year < 1990; wall = s.lw(R.pick(R.pick(s.wallpick((BRICK, STUC, TILEW, TILEW, PANEL, BRICK2, STUC, PAINT if old else PANEL))))); side = wall if R.ch(.55) or s.look else R.pick((STUC[3], CONC, BRICK[4], STUC[7])); h0 = R.u(3.45, 3.95) if zone != "market" else 3.45; hf = s.realhf(floors, h0, R.u(3.0, 3.35) if zone != "market" else 2.95); sash = R.pick(("silver", "black", "white", "brown", "silver")); up = "old" if old else R.pick(("shopup", "shopup", "shopup", "home", "villa"))
            if floors >= 5 and R.ch(.3): up = "glass"; sash = "silver"
            H_ = y0 + h0 + (floors - 1) * hf; up, sash, wup = s.lwin(up), s.lsash(sash), s.lw(wall, True)
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; f = fronts[k]; c = wall if f else side; L = Ls[k]
                sf = f and L > 2.6 and not (f == 1 and k != main and R.ch(.22))
                if ylo < y0 - .02 and not (sf and det < 2): s.base(F, a, b, ylo - .4, y0, seed, c, "home", 3.1, 3.1, sash)
                nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn)
                if sf: s.shopfront(F, fr, L, y0, h0, c, seed + k * 31, det, market=f == 3, hf=s.hf if det < 2 else None, lift=.17 if f == 2 else .06)
                else: F.quad(a, b, y0, y0 + h0, c, "home" if (L > 3 and R.ch(.5) or L > 5) and det < 3 else "plain", cw=3.1, ch=h0, seed=seed + k, sash=sash)
                if floors > 1: F.quad(a, b, y0 + h0, H_, wup if s.look else c, up if f else ("home" if R.ch(.8) or L > 5 else "plain"), cw=R.u(2.5, 3.3) if f and up != "glass" else 1.6 if f else 3.2, ch=hf, v0=1, seed=seed + k * 7, sash=sash)
                if det == 0 and f and floors > 1:
                    for fl in range(1, floors):
                        if s.real is not None or s.real_only:
                            up_ = [q for q in s.shopup if q[0] == fl + 1 and q[1]] if s.real is not None else []
                            if up_ and L > 3.2: q = up_[0]; s.shopup.remove(q); col = s.lsign(q[1], R.pick(SIGNC)); w = min(L - .8, max(2.0, len(q[1]) * .5 + .6)); xx = R.u(-L / 2 + w / 2 + .3, L / 2 - w / 2 - .3); yy = y0 + h0 + (fl - 1) * hf + .36; (s.hf is None or yy - max(s.hf(*fr.uv(xx + e_, .5)) for e_ in (-w / 2, 0, w / 2)) > 2.3) and (fr.box(s.D, xx - w / 2, xx + w / 2, yy - .3, yy + .3, .02, .12, shade(PL(col[0]), .1), skip="b"), s.sign(fr, xx, yy, .13, w * .97, .56, q[1], col))
                            elif R.ch(.35): s.ac(s.D, fr, R.u(-L / 2 + .7, L / 2 - .7), y0 + h0 + (fl - 1) * hf + .1)
                        elif R.ch(.40) and L > 4.5: w = min(L - .8, R.u(2.4, 4.2)); col = R.pick(SIGNC); xx = R.u(-L / 2 + w / 2 + .3, L / 2 - w / 2 - .3); yy = y0 + h0 + (fl - 1) * hf + .36; nm_ = R.pick(UPN); (s.hf is None or yy - max(s.hf(*fr.uv(xx + e_, .5)) for e_ in (-w / 2, 0, w / 2)) > 2.3) and (fr.box(s.D, xx - w / 2, xx + w / 2, yy - .3, yy + .3, .02, .12, shade(PL(col[0]), .1), skip="b"), s.sign(fr, xx, yy, .13, w * .97, .56, nm_, col))      # 비탈 위쪽 벽: 땅에 닿는 2층 간판은 달지 않아요
                        elif R.ch(.35): s.ac(s.D, fr, R.u(-L / 2 + .7, L / 2 - .7), y0 + h0 + (fl - 1) * hf + .1)
                    vn_ = ([q[1] for q in s.shopup if 2 <= len(q[1]) <= 8] or [q[0] for q in (s.real.shops if s.real is not None else []) if 2 <= len(q[0]) <= 6 and q[3] in ("", "1")]) if s.real is not None else None
                    if (vn_ is None and not s.real_only or vn_) and R.ch(.45) and L > 4 and zone != "market":                                    # 벽에서 튀어나온 세로 간판
                        col = R.pick(SIGNC); tx_ = R.pick(vn_) if vn_ else ""; col = s.lsign(tx_, col) if tx_ else col; hh = min((floors - 1) * hf - .3, R.u(1.8, 3.4)); xs = R.pick((-1, 1)) * (L / 2 - .45); yb = y0 + h0 + .25; yb = max(yb, s.hf(*fr.uv(xs, .6)) + 2.5) if s.hf is not None else yb; hh = max(1.2, min(hh, H_ + .6 - yb)); fr.box(s.D, xs - .1, xs + .1, yb, yb + hh, .18, .98, PL(col[0]), skip=""); t2 = Fr(fr.uv(xs, .58), -fr.n, fr.t)
                        tx = tx_.replace(" ", "") if vn_ else R.pick([q for q in SHOPN + UPN if 2 <= len(q) <= 4 and " " not in q]); s.sign(t2, 0, yb + hh / 2, .105, .76, hh * .96, tx, col, vertical=True); s.sign(t2, 0, yb + hh / 2, -.105, .76, hh * .96, tx, col, vertical=True, back=True)
                elif det == 0 and not f and L > 4: s.pipes(s.D, fr, L, y0, H_); (R.ch(.5) and s.ac(s.D, fr, R.u(-L / 2 + 1, L / 2 - 1), y0 + h0 + .2))
            s.lroof(F, m, poly, H_, wup, obb(poly)[3]) or s.flat_roof(F, m, poly, H_, wup, det, seed); top = H_ + .85
        elif kind == "villa":
            wall = s.lw(R.pick(R.pick(s.wallpick((BRICK, BRICK, STUC, PANEL, BRICK2, TILEW)))), True); w2 = R.pick((wall, STUC[2], PANEL[0], wall)) if not s.look else wall; h0 = 2.7; hf = s.realhf(floors, h0, 2.85); sash = R.pick(("white", "brown", "black", "white")); pil = det == 0 and Ls[main] > 8 and (R.ch(.7) if not s.look else bool(s.tag("pil"))) and n <= 6; H_ = y0 + h0 + (floors - 1) * hf; wg_ = s.lw(wall) if s.look else wall; sash = s.lsash(sash)
            pd_ = 0
            if pil:                                                            # 1층 주차장은 건물 모양 안에 다 들어갈 때만(얇거나 비뚤어진 집에서 옆벽 밖으로 상자가 튀어나오던 것)
                a, b = r[main], r[(main + 1) % n]; nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn); L = Ls[main]; in_ = prep(Polygon(r).buffer(.12))
                pd_ = next((d_ for d_ in (5.2, 4.7, 4.2) if all(in_.contains(Point(*fr.uv(sg * (L / 2 - .1), -d_))) for sg in (-1, 1)) and in_.contains(Point(*fr.uv(0, -d_ - .25)))), 0); pil = pd_ > 0
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; f = fronts[k]; L = Ls[k]; nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn)
                if ylo < y0 - .02 and not (pil and k == main): s.base(F, a, b, ylo - .4, y0, seed, wall, "home", 3.0, 2.9, sash)
                if pil and k == main:                                          # 1층 주차장(필로티)
                    d = pd_; nb = max(2, int(round(L / 3.6)))
                    for j in range(nb + 1): xx = -L / 2 + .2 + (L - .4) * j / nb; fr.box(m, xx - .2, xx + .2, y0, y0 + h0, -.42, -.02, STUC[3])
                    yl, yr = (y0, y0) if s.hf is None else (min(y0, s.hf(*fr.uv(-L / 2 + .3, .4)) + .03), min(y0, s.hf(*fr.uv(L / 2 - .3, .4)) + .03)); yx = lambda x: yl + (yr - yl) * (x + L / 2) / L
                    for j in range(nb + 1): xx = -L / 2 + .2 + (L - .4) * j / nb; fr.box(m, xx - .2, xx + .2, yx(xx) - .3, y0 + .01, -.42, -.02, STUC[3])
                    aa, bb = fr.uv(-L / 2, -d), fr.uv(L / 2, -d); F.quad(aa, bb, (yl - .1, yr - .1), y0 + h0, shade(STUC[3], .2), 0, seed=seed); j_ = R.i(nb); xa = -L / 2 + .2 + (L - .4) * (j_ + .5) / nb; F.quad(fr.uv(xa - .85, -d + .03), fr.uv(xa + .85, -d + .03), yx(xa), yx(xa) + 2.5, shade(STUC[3], .2), "door", n=1, ch=2.5, seed=seed, sash="silver")
                    for sg in (-1, 1): e0, e1 = fr.uv(sg * (L / 2 - .2), -d), fr.uv(sg * (L / 2 - .2), 0); (F.quad(e0, e1, min(yl, yr) - .2, y0 + h0, shade(STUC[3], .12), 0, seed=seed) if sg < 0 else F.quad(e1, e0, min(yl, yr) - .2, y0 + h0, shade(STUC[3], .12), 0, seed=seed)); fr.box(m, sg * (L / 2 - .1) - .1, sg * (L / 2 - .1) + .1, min(yl, yr) - .2, y0 + h0, -.12, .0, STUC[3], skip="db")
                    fr.quad(m, [(-L / 2, y0 + h0 - .02, 0), (L / 2, y0 + h0 - .02, 0), (L / 2, y0 + h0 - .02, -d), (-L / 2, y0 + h0 - .02, -d)], shade(STUC[2], .15)); fr.quad(m, [(-L / 2, yl + .02, 0), (L / 2, yr + .02, 0), (L / 2, yr + .02, -d), (-L / 2, yl + .02, -d)], M("#8d8d88", "stucco")); [fr.quad(m, [(xx - .05, yx(xx) + .035, -.3), (xx + .05, yx(xx) + .035, -.3), (xx + .05, yx(xx) + .035, -4.9), (xx - .05, yx(xx) + .035, -4.9)], PL("#e6e5de")) for xx in [-L / 2 + .2 + (L - .4) * j / nb for j in range(nb + 1)]]
                    F.quad(a, b, y0 + h0 - .45, y0 + h0, wall, 0, v0=1, seed=seed)
                    for j in range(nb):
                        if R.ch(.45): q = fr.uv(-L / 2 + .2 + (L - .4) * (j + .5) / nb, -2.7); s.cars.append([q[0], yx(-L / 2 + .2 + (L - .4) * (j + .5) / nb) + .03, q[1], fr.yaw() + math.pi / 2])
                elif f and k == main and L > 3.4 and det < 2:
                    xx, yb = s.door_at(fr, L, y0); s.wall_door(F, fr, L, y0, y0 + h0, xx, 1.6, wg_, "home", 3.0, h0, seed + k, sash, "door", 2.55, dsash="silver"); fr.box(m, xx - 1.0, xx + 1.0, y0 + 2.6, y0 + 2.74, .0, .95, STUC[3]); (y0 - yb > .1 and s.steps(fr, xx, 1.7, y0, yb))
                else: F.quad(a, b, y0, y0 + h0, (wg_ if s.look else wall) if f else (wg_ if s.look else w2), "home" if L > 2.6 else "plain", cw=3.0, ch=h0, seed=seed + k, sash=sash)
                F.quad(a, b, y0 + h0, H_, wall if f or k == main else w2, ("villa" if (f or k == main or R.ch(.3)) and L > 5 else "home") if not s.look else (s.lwin("home") if not s.tag("balc") or L < 5 else "villa"), cw=3.3 if f else 3.1, ch=hf, v0=1, seed=seed + k * 5, sash=sash)
                if det == 0: s.pipes(s.D, fr, L, y0, H_); [s.ac(s.D, fr, R.u(-L / 2 + .7, L / 2 - .7), y0 + h0 + j * hf + .05) for j in range(floors - 1) if L > 4 and R.ch(.3)]
            s.lroof(F, m, poly, H_, wall, obb(poly)[3]) or s.flat_roof(F, m, poly, H_, wall, det, seed, par=1.0); top = H_ + 1
        elif kind in ("house", "house2"):
            fl = 2 if kind == "house2" else 1; wall = s.lw(R.pick(R.pick(s.wallpick((BRICK, BRICK, STUC, PAINT, BRICK2))))); sash = s.lsash(R.pick(("brown", "white", "white", "brown", "black"))); h0 = 2.95; H_ = y0 + .3 + h0 + (fl - 1) * 2.8
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; s.base(F, a, b, ylo - .4, y0 + .3, seed); L = Ls[k]
                if k == main and det < 2 and L > 2.2:
                    nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn); xx, yb = s.door_at(fr, L, y0 + .3, 1.2); s.wall_door(F, fr, L, y0 + .3, y0 + .3 + h0, xx, 1.15, wall, "home", 2.9, h0, seed + k * 3, sash, "gate", 2.2, dsash=R.pick(("wood", "brown", "silver"))); fr.box(m, xx - .85, xx + .85, y0 + 2.62, y0 + 2.72, .0, .75, COPE); (y0 + .3 - yb > .1 and s.steps(fr, xx, 1.4, y0 + .3, yb))
                    if det == 0 and fronts[k] and R.ch(.5): s.pots(fr, -L / 2 + .3, xx - .9)
                    if det == 0 and fronts[k] and R.ch(.5): s.pots(fr, xx + .9, L / 2 - .3)
                else: F.quad(a, b, y0 + .3, y0 + .3 + h0, wall, "home" if L > 2.4 else "plain", cw=2.9, ch=h0, seed=seed + k * 3, sash=sash, v0=0)
                if fl > 1: F.quad(a, b, y0 + .3 + h0, H_, (wall if R.ch(.8) else STUC[2]) if not s.look else s.lw(wall, True), ("villa" if k == main and L > 5 else "home") if not s.look else s.lwin("home"), cw=3.0, ch=2.8, v0=1, seed=seed + k * 11, sash=sash)
            c, t, L, W = obb(poly)
            if s.look and ":" in (s.look.get("roof") or "") and s.lroof(F, m, poly, H_, wall, W): top = H_ + W * .28
            elif not s.look and poly.area / (L * W) > .93 and R.ch(.46): s.tile_roof(m, poly, H_, R.pick(TILER), hip=True); top = H_ + W * .28
            else: cap(m, poly.buffer(.35, join_style=2), H_ + .16, R.pick(URE + ROOFC)); s._band(F, poly.buffer(.35, join_style=2), H_ - .06, H_ + .16, COPE); s.flat_roof(F, m, poly, H_ + .16, wall, max(det, 1) if det else 0, seed, par=.55); top = H_ + .7
        elif kind == "shack":                                                  # 슬레이트·함석 지붕의 낮은 옛집
            wall = s.lw(R.pick(R.pick((STUC, PAINT, BRICK2)))); H_ = y0 + R.u(2.5, 2.9)
            for k in range(n): F.quad(r[k], r[(k + 1) % n], ylo - .3, H_, wall, "home" if Ls[k] > 2.4 else "plain", cw=2.7, ch=H_ - ylo + .3, seed=seed + k, sash=R.pick(("wood", "brown", "white")))
            s.look and s.lroof(F, m, poly, H_, wall, obb(poly)[3]) or s.tile_roof(m, poly, H_, R.pick(SLATE + TILER[2:5]), rise=max(.8, obb(poly)[3] * .2), over=.35, hip=False, wall=wall, F=F); top = H_ + 1.2
        elif kind == "apt":
            wall = M(R.pick(("#e6e1d5", "#ece8de", "#dcd9d0", "#e3ded6")), "stucco"); acc = M(R.pick(("#b98a6a", "#8fa4ad", "#9fae95", "#c2a27c")), "stucco"); wall = s.lw(wall, True); acc = acc if not s.look else shade(wall, .16); hf = 2.8; H_ = y0 + floors * hf + .4; c, t, L, W = obb(poly); lng = []
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; nn, tt = out_n(a, b); LL = Ls[k]; longs = LL > W * 1.15 or (LL > 8 and max(Ls) <= W * 1.15); front = longs and (nn[1] > .05 or (abs(nn[1]) <= .05 and nn[0] < 0))
                s.base(F, a, b, ylo - .6, y0 + .4, seed); F.quad(a, b, y0 + .4, H_, wall, "aptf" if front else "aptb" if longs else "plain", cw=3.6 if front else 3.0, ch=hf, seed=seed + k, sash="white" if front else "silver")
                if not longs and LL > 6 and det < 3: fr = Fr((a + b) / 2, tt, nn); F.quad(fr.uv(-LL / 2, .02), fr.uv(-LL / 2 + 1.4, .02), y0 + .4, H_, acc, 0, v0=1, seed=seed); lng.append((fr, LL))
            for fr, LL in lng[:2] if s.real is None and not s.real_only or s.real is not None and any(c_.isdigit() for c_ in s.real.dong) else []: s.sign(fr, .5, H_ - 4.2, .06, min(5.5, LL * .5), 3.4, ("".join(c_ for c_ in s.real.dong if c_.isdigit()) if s.real is not None else str(100 + seed % 9 + 1)), ("#e6e1d5", "#3f4a55"))
            s.flat_roof(F, m, poly, H_, wall, max(1, det), seed, par=1.2, clutter=False, green=False); fr = Fr(c, t); k_ = max(1, int(L / 22))
            for j in range(k_): xx = -L / 2 + L * (j + .5) / k_; s.stairhead(F, m, fr, xx, 0, H_, wall, seed, w=5.5, d=min(W - 1, 5), h=3.6)
            top = H_ + 4
        elif kind in ("tower", "aptt"):                                        # 새 도시의 높은 건물: tower 유리 사무실 · aptt 고층 아파트
            c, t, L, W = obb(poly); apt = kind == "aptt"; hf = 2.95 if apt else 3.85; pf = 0 if floors < 7 else (1 if apt else 2) + (1 if poly.area > 1200 else 0); h0 = 4.6; yp = y0 + (h0 + (pf - 1) * 4.2 if pf else 0); H_ = yp + max(1, floors - pf) * hf
            wall = M(R.pick(("#e9e8e3", "#dfe0dc", "#e6e1d6", "#d6dadb", "#ece9e1")), "stucco") if apt else R.pick([M(c_, "panel") for c_ in ("#7d8f9b", "#5f7685", "#8b979b", "#6d7f78", "#4f606c", "#9aa4a6")]); acc = M(R.pick(("#7f8b93", "#a58a72", "#5d6f7c", "#8d7f72", "#6f8791")), "stucco"); pod = R.pick(PANEL[:5])
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; LL = Ls[k]; nn, tt = out_n(a, b); fr = Fr((a + b) / 2, tt, nn)
                if ylo < y0 - .02: s.base(F, a, b, ylo - .5, y0, seed)
                if pf:
                    if fronts[k] and LL > 5 and det < 3 and apt: s.shopfront(F, fr, LL, y0, h0, pod, seed + k * 31, max(det, 1), hf=None)
                    elif apt:                                      # 살림집 아파트의 1층: 돌판 벽과 창, 기둥, 라인마다 드나드는 문(똑같은 유리벽이 끝없이 이어지지 않게)
                        F.quad(a, b, y0, y0 + h0, pod, "aptb" if LL > 5 else 0, cw=3.3, ch=h0, seed=seed + k * 5, sash="silver")
                        if LL > 9 and det < 3:
                            nl_ = max(1, int(round(LL / 26)))
                            s.doorx = []
                            for j_ in range(nl_): u0_, u1_ = -LL / 2 + LL * j_ / nl_, -LL / 2 + LL * (j_ + 1) / nl_; s.entrance(F, np.array(fr.uv(u0_, 0)), np.array(fr.uv(u1_, 0)), y0, h0, pod, seed + j_, name=None)
                            if det < 2: [fr.box(m, x_ - .28, x_ + .28, y0 - .1, y0 + h0 - .3, .0, .16, shade(pod, .10), skip="bd") for x_ in np.arange(-LL / 2 + .3, LL / 2, max(5.5, LL / max(1, round(LL / 6.6)))) if all(math.dist(fr.uv(x_, 0), q_) > 2.9 for q_ in s.doorx)]
                    else:
                        s.ground_glass(F, m, a, b, y0, h0, pod, seed + k, "black", det)
                        if LL > 9 and det < 2: s.entrance(F, a, b, y0, h0, pod, seed, name=(s.pubname if s.real is not None or s.real_only else TOWERN[seed % len(TOWERN)]) if fronts[k] and not apt else None)
                    if pf > 1: F.quad(a, b, y0 + h0, yp, pod, "aptb" if apt else "glass", cw=3.3 if apt else 1.7, ch=4.2, v0=1, seed=seed + k, sash="silver")
                if not apt: F.quad(a, b, yp, H_, wall, "glass", cw=R.pick((1.5, 1.7)), ch=hf, v0=1, seed=seed + k * 3, sash=R.pick(("silver", "black")))
                elif LL > 13:                                                  # 가운데는 베란다 창, 양 끝은 짙은 띠와 작은 창
                    e = min(3.4, LL * .16); p1, p2 = fr.uv(-LL / 2 + e, 0), fr.uv(LL / 2 - e, 0); F.quad(a, p1, yp, H_, acc, "home", cw=e, ch=hf, v0=1, seed=seed + k, sash="silver"); F.quad(p1, p2, yp, H_, wall, "aptf", cw=3.5, ch=hf, v0=1, seed=seed + k * 3, sash="silver"); F.quad(p2, b, yp, H_, acc, "home", cw=e, ch=hf, v0=1, seed=seed + k + 9, sash="silver")
                else: F.quad(a, b, yp, H_, wall if LL > 5 else acc, "aptb" if LL > 5 else "home", cw=3.0, ch=hf, v0=1, seed=seed + k * 3, sash="silver")
                if det < 3 and pf and LL > 8: fr.box(m, -LL / 2, LL / 2, yp - .35, yp + .1, .0, .7 if fronts[k] else .25, COPE, skip="b")
            s.flat_roof(F, m, poly, H_, shade(wall, .06), max(1, det), seed, par=1.5, clutter=False, green=False); fr = Fr(c, t); q = poly.buffer(-min(4.0, W * .22), join_style=2)
            if q.geom_type == "Polygon" and q.area > 30: rr = ring_cw(q); hh = 4.5 if floors < 30 else 8.5; [F.quad(rr[k], rr[(k + 1) % len(rr)], H_, H_ + hh, shade(wall, .1), 0, v0=2, seed=seed) for k in range(len(rr))]; cap(m, q, H_ + hh, R.pick(ROOFC)); top = H_ + hh
            else: top = H_ + 1.5
            if floors > 25: m.cyl((c[0], c[1]), .12, .08, top, top + 6, PL("#c9cdcc"), seg=6); s.lamps_red = getattr(s, "lamps_red", []) + [[c[0], top + 6, c[1]]]
        elif kind == "school":
            wall = R.pick((M("#e7dcc6", "stucco"), M("#d9c3a6", "stucco"), BRICK[3], M("#e9e6dc", "stucco"))); wall = s.lw(wall, True); hf = 3.4; H_ = y0 + floors * hf
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; s.base(F, a, b, ylo - .6, y0, seed, wall, "school", 3.9, hf, "white"); F.quad(a, b, y0, H_, wall, "school" if Ls[k] > 9 else "home" if Ls[k] > 4 else "plain", cw=3.9, ch=hf, seed=seed + k, sash="white")
            if det < 3:                                                        # 현관: 긴 벽마다 유리문과 차양(문 없는 상자가 되지 않게)
                ds_ = s.door_sides(r, Ls, [Ls[q] > 16 for q in range(n)], y0)
                for k in ds_:
                    if Ls[k] < 9: continue
                    nn, tt = out_n(r[k], r[(k + 1) % n]); fr = Fr((np.array(r[k]) + np.array(r[(k + 1) % n])) / 2, tt, nn); xe_, yd_ = s.door_at(fr, Ls[k], y0, 3.4); ye_ = yd_ + .3 if s.hf is not None and y0 - yd_ > 1.2 else y0; fr.box(m, xe_ - 3.0, xe_ + 3.0, ye_ - .3, ye_ + 3.35, .0, .10, shade(wall, .16), skip="bd"); s.entrance(F, np.array(fr.uv(-Ls[k] / 2, .10)), np.array(fr.uv(Ls[k] / 2, .10)), ye_, hf, wall, seed + k)      # 비탈의 학교: 한 층 높이 계단 대신 땅 높이 층에 현관을 내요
            s.flat_roof(F, m, poly, H_, wall, max(1, det), seed, clutter=False); top = H_ + .8
        elif kind == "church":
            wall = R.pick((BRICK[0], BRICK[3], STUC[2])); H_ = y0 + max(2, floors) * 3.2; c, t, L, W = obb(poly)
            for k in range(n): F.quad(r[k], r[(k + 1) % n], ylo - .5, H_, wall, "church" if Ls[k] > 4 else 0, cw=3.4, ch=(H_ - ylo + .5) / max(1, floors - 1), seed=seed + k, sash="white")
            if poly.area / (L * W) > .8: s.tile_roof(m, poly, H_, TILER[4], rise=W * .33, hip=False, wall=wall, F=F)
            else: s.flat_roof(F, m, poly, H_, wall, 1, seed, clutter=False)
            fr = Fr(c, t); q = [fr.uv(L / 2 - 4, -2), fr.uv(L / 2, -2), fr.uv(L / 2, 2), fr.uv(L / 2 - 4, 2)]; tw = Polygon(q); rr = ring_cw(tw); yt = H_ + 7
            for k in range(4): F.quad(rr[k], rr[(k + 1) % 4], y0, yt, wall, "church", cw=4, ch=4.2, seed=seed, sash="white")
            cc = tw.centroid; m.cyl((cc.x, cc.y), 2.5, .06, yt, yt + 5.5, PL("#5b6468"), seg=4); m.box((cc.x, yt + 5.3, cc.y), (.16, 2.2, .16), PL("#d23b30")); fr2 = Fr((cc.x, cc.y), fr.t); fr2.box(m, -.62, .62, yt + 6.6, yt + 6.76, -.08, .08, PL("#d23b30")); s.lamps_red = getattr(s, "lamps_red", []) + [[cc.x, yt + 6.7, cc.y]]; top = yt + 7
        elif kind == "ware":
            wall = s.lw(R.pick(METAL + [CONC])); H_ = y0 + (min(s.real.hh, 32) if s.real is not None and s.real.hh > 2.6 else max(3.2 if s.real is not None else 4.5, floors * 3.2)); c, t, L, W = obb(poly)
            for k in range(n): f = fronts[k]; F.quad(r[k], r[(k + 1) % n], ylo - .4, H_, wall, "shutter" if f and Ls[k] < 9 and R.ch(.6) else "ware" if Ls[k] > 5 else 0, cw=4.5, ch=H_ - ylo + .4, seed=seed + k, sash="silver")
            if poly.area / (L * W) > .92: s.tile_roof(m, poly, H_, R.pick(METAL), rise=W * .14, over=.3, hip=False, wall=wall, F=F)
            else: s.flat_roof(F, m, poly, H_, wall, 1, seed, par=.5, clutter=False)
            top = H_ + 2
        elif kind == "public":                                                 # 관공서·큰 병원·공연장
            wall = s.lw(R.pick(PANEL[:5] + [STUC[2]]), True); hf = 3.7; H_ = y0 + floors * hf
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; s.base(F, a, b, ylo - .5, y0, seed, wall, "home", 3.2, hf, "silver"); s.ground_glass(F, m, a, b, y0, hf, wall, seed + k, "silver", det) if fronts[k] else F.quad(a, b, y0, y0 + hf, wall, "shopup", cw=3.4, ch=hf, seed=seed + k, sash=SASH["silver"] + 64, opt=max(1, int(round(Ls[k] / 2.4))))
                if det < 2 and Ls[k] > 5 and k in s.door_sides(r, Ls, [bool(fronts[q]) or q == main and not max(fronts) for q in range(n)], y0): s.entrance(F, r[k], r[(k + 1) % n], y0, hf, wall, seed, name=(getattr(s, "pubname", None) or None) if k == main or getattr(s, "pubname", None) else None)
                if floors > 1: F.quad(a, b, y0 + hf, H_, wall, "shopup", cw=3.4, ch=hf, v0=1, seed=seed + k * 3, sash="black")
            s.flat_roof(F, m, poly, H_, wall, det, seed); top = H_ + 1
        elif kind == "hanok":                                                  # 한옥: 기단 · 나무 기둥 벽 · 기와지붕
            top = s.hanok(F, m, poly, y0, ylo, r, fronts, seed)
        elif kind == "tank":                                                   # 저장 탱크: 둥근 강판 몸통, 이음 띠, 낮은 원뿔 지붕, 사다리와 난간
            c = np.array(poly.centroid.coords[0]); r_ = math.sqrt(poly.area / math.pi); H_ = y0 + min(max(6.5, floors * 3.1), 15.0); col = R.pick(("#dfe2df", "#d5dad8", "#e6e2d6", "#c9d2d3")); n_ = 40 if det < 2 else 18; top = H_ + r_ * .16
            ring_ = [c + r_ * np.array([math.cos(2 * math.pi * k / n_), math.sin(2 * math.pi * k / n_)]) for k in range(n_)]; T_ = M(col, "stucco")
            for k in range(n_):
                a, b = ring_[k], ring_[(k + 1) % n_]; q_ = [V(b[0], ylo - .4, b[1]), V(a[0], ylo - .4, a[1]), V(a[0], H_, a[1]), V(b[0], H_, b[1])]; m.quad(*q_, T_); m.tri(V(a[0], H_, a[1]), V(c[0], top, c[1]), V(b[0], H_, b[1]), M(shade(PL(col), .12), "plain"))
            cone_(m, c[0], c[1], ylo - .3, r_ + .35, r_ + .35, y0 - ylo + .55, M("#b4b0a6", "stone"), n=n_)
            if det < 3:
                for y_ in np.arange(y0 + 2.2, H_ - .4, 2.2): cone_(m, c[0], c[1], y_, r_ + .035, r_ + .035, .07, shade(PL(col), .16), n=n_)
                cone_(m, c[0], c[1], H_ - .12, r_ + .09, r_ + .09, .18, shade(PL(col), .22), n=n_)
            if det < 2:
                an = R.u(0, 6.28); st_ = PL("#8b9196")
                for k in range(int((H_ - y0) / .34)): p_ = [c + (r_ + .22) * np.array([math.cos(an + e_ / r_), math.sin(an + e_ / r_)]) for e_ in (-.24, .24)]; m.beam(tuple(V(p_[0][0], y0 + .3 + k * .34, p_[0][1])), tuple(V(p_[1][0], y0 + .3 + k * .34, p_[1][1])), .03, .03, st_)
                for e_ in (-.24, .24): p_ = c + (r_ + .22) * np.array([math.cos(an + e_ / r_), math.sin(an + e_ / r_)]); m.beam(tuple(V(p_[0], y0, p_[1])), tuple(V(p_[0], H_ + .9, p_[1])), .05, .05, st_)
                for k in range(0, n_, 2):
                    a, b = c + (ring_[k] - c) * .97, c + (ring_[(k + 2) % n_] - c) * .97; m.beam(tuple(V(a[0], H_, a[1])), tuple(V(a[0], H_ + .95, a[1])), .04, .04, st_); m.beam(tuple(V(a[0], H_ + .93, a[1])), tuple(V(b[0], H_ + .93, b[1])), .04, .04, st_)
        elif kind == "roof":                                                   # 기둥 위 지붕만(주유소·주차장)
            s.aprons = getattr(s, "aprons", []) + [[tuple(q) for q in list(poly.buffer(3.4, join_style=2).exterior.coords)[:-1]]]      # 지붕 밑과 둘레는 포장한 바닥(주유소가 잔디밭에 선 듯 보이지 않게)
            H_ = y0 + 4.6; cap(m, poly, H_ + .5, PL("#dfe2e0")); s._band(F, poly, H_, H_ + .5, PL(R.pick(("#2f6db0", "#c8453a", "#e3e4e0")))); cap(m, poly, H_, PL("#c9cbc8"))
            c, t, L, W = obb(poly); fr = Fr(c, t)
            for sx in (-1, 1):
                for sz in (-1, 1): q = fr.uv(sx * L * .36, sz * W * .32); m.cyl(q, .18, .18, y0 - .3, H_, PL("#d3d5d2"), seg=8)
            if L > 9 and W > 6 and poly.area > 80:                              # 주유소: 섬 위 주유기와 가격판
                for sx in (-1, 1) if L > 14 else (0,):
                    fr.box(m, sx * L * .2 - 2.6, sx * L * .2 + 2.6, y0 - .2, y0 + .17, -.55, .55, PL("#c9c7be"))
                    for u in (-1.2, 1.2): fr.box(m, sx * L * .2 + u - .42, sx * L * .2 + u + .42, y0 + .17, y0 + 1.75, -.24, .24, PL("#e9ebea"), top=PL("#2f6db0")); [fr.box(s.D, sx * L * .2 + u - .3, sx * L * .2 + u + .3, y0 + 1.12, y0 + 1.5, z_ - .01, z_ + .01, PL("#1f2a33"), skip="") for z_ in (-.25, .25)]; [fr.box(s.D, sx * L * .2 + u + e - .05, sx * L * .2 + u + e + .05, y0 + .6, y0 + 1.05, .25, .33, PL(c_)) for e, c_ in ((-.2, "#c8332c"), (.2, "#2e7d4f"))]
                    q = fr.uv(sx * L * .2, 0); s.fences.append([round(float(q[0]), 2), round(float(q[1]), 2), 1.5, round(y0 - 1, 2), round(y0 + 3, 2)])
                f2 = Fr(fr.uv(L / 2 + .8, W / 2 + .4), fr.t); f2.box(m, -.12, .12, y0 - .2, y0 + 4.4, -.12, .12, PL("#d3d5d2")); f2.box(m, -.75, .75, y0 + 2.5, y0 + 4.4, -.1, .1, PL("#f4f4f0"), skip=""); [s.sign(f2, 0, y0 + 3.45, .11 if not bk else -.11, 1.4, 1.7, "주유소", ("#f7f7f3", "#1f5fa8"), sub="휘발유 · 경유 · 세차", back=bk) for bk in (False, True)]
            top = H_ + .5
        if s.look and s.look.get("x") and det < 2 and kind in ("shop", "villa", "house", "house2", "public", "tower"): s.extras(F, m, r, fronts, Ls, y0, H_, max(1, floors), det, locals().get("h0", 3.4), seed)
        if kind != "roof" and not locals().get("pil"): s.inside[len(s.raster)] = y0            # 벽으로 닫힌 건물: 안쪽 바닥은 들어갈 수 없는 자리
        if locals().get("pil"): s.pilfloor[len(s.raster)] = min(y0, locals().get("yl", y0), locals().get("yr", y0))                  # 1층이 트인 주차장: 그 밑의 땅이 바닥 위로 솟지 않게(make_town.py ground)
        s.raster.append((np.array(poly.exterior.coords), top)); return top
    def hanok(s, F, m, poly, y0, ylo, r, fronts, seed):
        """한옥 한 채: 다듬은 돌 기단, 나무 기둥 사이 흰 회벽과 인방, 앞은 세살문과 툇마루, 뒤·옆은 띠살창, 처마 끝이 들린 팔작 기와지붕"""
        from walkkit import hanok_roof
        c, t, L, W = obb(poly); fr = Fr(c, t); n = len(r); go = 0.0
        for k in range(n): a_, b_ = np.array(r[k]), np.array(r[(k + 1) % n]); go += (1.0 if fronts[k] else 0.0) * float(((a_ + b_) / 2 - np.asarray(c)) @ fr.n) * math.dist(a_, b_)
        if abs(go) < 1e-6 and s.hf is not None: go = float(s.hf(*fr.uv(0, -W / 2 - 2)) - s.hf(*fr.uv(0, W / 2 + 2)))                       # 길이 없으면 앞이 트인(낮은) 쪽을 봐요
        if go < 0: t = -np.asarray(t); fr = Fr(c, t)
        A_, B_ = max(2.2, L / 2 - 1.0), max(1.5, W / 2 - 1.35); b0 = y0 + .45; H_ = b0 + 2.7; WD, WD2, PLS = M("#5b3d28", "plain"), M("#6d4a31", "hwood"), M("#ece5d6", "stucco"); st = M("#aba596", "ashlar"); z0 = -.35
        fr.box(m, -A_ - .55, A_ + .55, ylo - .3, b0, z0 - B_ - .5, z0 + B_ + 1.35, st, top=M("#c4bdae", "stone"))
        nb = max(3, int(round(2 * A_ / 2.5))); nb += 1 - nb % 2; ns = max(1, int(round(2 * B_ / 2.6))); X = np.linspace(-A_, A_, nb + 1); Z = np.linspace(z0 - B_, z0 + B_, ns + 1); mid = nb // 2; ob = 0 if nb < 5 else 1
        C = [fr.uv(-A_, z0 + B_), fr.uv(A_, z0 + B_), fr.uv(A_, z0 - B_), fr.uv(-A_, z0 - B_)]; rr = ring_cw(Polygon(C)); [F.quad(rr[k], rr[(k + 1) % 4], b0 - .02, H_, PLS, 0, seed=seed + k) for k in range(4)]
        F2 = Fr(fr.uv(0, z0 + B_), fr.t, fr.n); F3 = Fr(fr.uv(0, z0 - B_), -fr.t, -fr.n); F4 = Fr(fr.uv(A_, z0), -fr.n, fr.t); F5 = Fr(fr.uv(-A_, z0), fr.n, -fr.t)
        def bay(f, x0, x1, kind):
            f.box(m, x0, x1, b0, b0 + .16, .0, .09, WD, skip="b"); f.box(m, x0, x1, H_ - .24, H_ + .02, .0, .11, WD, skip="b"); f.box(m, x0, x1, H_ - .62, H_ - .52, .0, .06, WD, skip="b"); g = .16
            a_, b_ = x0 + g, x1 - g; w = b_ - a_
            if kind == "door": lo, hi = b0 + .16, H_ - .62
            elif kind == "win": lo, hi = b0 + .72, H_ - .62; f.box(m, x0, x1, b0 + .60, b0 + .72, .0, .08, WD, skip="b")
            elif kind == "small": k_ = min(.55, w / 2 - .05); a_, b_ = (x0 + x1) / 2 - k_, (x0 + x1) / 2 + k_; lo, hi = b0 + 1.0, H_ - .72
            else: f.box(m, x0, x1, b0 + 1.02, b0 + 1.12, .0, .06, WD, skip="b"); return
            for u0, u1 in ((a_ - .07, a_), (b_, b_ + .07)): f.box(m, u0, u1, lo - .05, hi + .05, .0, .08, WD, skip="b")
            f.box(m, a_ - .07, b_ + .07, hi, hi + .07, .0, .08, WD, skip="b"); f.box(m, a_ - .07, b_ + .07, lo - .07, lo, .0, .10, WD, skip="b")
            F.quad(f.uv(a_, .035), f.uv(b_, .035), lo, hi, WD2, "hanok", n=max(1, int(round((b_ - a_) / 1.15))), ch=hi - lo, seed=seed + int(a_ * 10))
        for i in range(nb): bay(F2, X[i], X[i + 1], "door" if abs(i - mid) <= ob else "win"); bay(F3, X[i], X[i + 1], "small" if i % 2 else "wall")
        for i in range(ns): z_ = Z - z0; bay(F4, z_[i], z_[i + 1], "small" if i == ns // 2 else "wall"); bay(F5, z_[i], z_[i + 1], "small" if i == ns // 2 else "wall")
        for x in X:
            for z in (z0 - B_, z0 + B_): q = fr.uv(x, z); m.cyl(q, .20, .20, b0, b0 + .14, M("#b9b2a2", "stone"), seg=8); m.cyl(q, .135, .125, b0 + .1, H_ + .03, WD, seg=8)
        for z in Z[1:-1]:
            for x in (-A_, A_): q = fr.uv(x, z); m.cyl(q, .13, .12, b0, H_ + .03, WD, seg=8)
        x0, x1 = X[mid - ob], X[mid + ob + 1]; e = z0 + B_                                                                    # 툇마루와 섬돌
        fr.box(m, x0, x1, b0 + .30, b0 + .38, e + .05, e + .85, WD2, skip=""); [fr.box(m, x - .05, x + .05, b0, b0 + .3, e + .68, e + .78, WD) for x in np.linspace(x0 + .1, x1 - .1, 2 + 2 * ob)]
        xc = (X[mid] + X[mid + 1]) / 2; fr.box(m, xc - .55, xc + .55, b0 - .02, b0 + .17, e + .92, e + 1.28, M("#b5ae9f", "stone")); yq = y0 - .02
        if s.hf is not None: yq = min(y0, float(s.hf(*fr.uv(xc, e + 1.6))))
        k_ = 0
        while b0 - .22 * (k_ + 1) > yq + .05 and k_ < 9: k_ += 1; fr.box(m, xc - .8, xc + .8, yq - .4, b0 - .22 * k_, e + 1.35 + .30 * (k_ - 1), e + 1.35 + .30 * k_, st, top=M("#c4bdae", "stone"))
        cx, cz = fr.uv(0, z0); T1, T2 = M("#5a5e61", "tiles"), M("#53575a", "tiles"); rise = B_ * 2 * .46
        hanok_roof(m, cx, H_ + .06, cz, 2 * A_ + .3, 2 * B_ + .3, math.atan2(-fr.t[1], fr.t[0]), rise=rise, oh=1.12, tile=T1, tile2=T2, under=M("#8a6a50", "wood"), ridge=M("#3c4043", "plain"), eave_c=M("#3f4346", "plain"))
        return H_ + rise
    def base(s, F, a, b, ylo, y0, seed, wall=None, st=None, cw=3.2, hf=3.0, sash="silver"):
        """비탈에 선 건물의 밑받침: 땅 위로 한 층 넘게 드러나면 창이 있는 층을 더 내리고, 남는 낮은 턱은 쌓은 돌로(민무늬 콘크리트 벽이 되지 않게)"""
        y1 = y0
        if s.hf is not None:
            P = [np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u for u in np.linspace(.02, .98, 7)]; nn, _ = out_n(a, b); G_ = [s.hf(*(q + nn * .3)) for q in P]; lo = min(G_)
            if wall is not None and math.dist(a, b) > 4:
                n = int((y0 - max(G_) - .3) // hf)
                if n > 0: y1 = y0 - n * hf; F.quad(a, b, y1, y0, wall, st, cw=cw, ch=hf, v0=0, seed=seed + 3, sash=sash)
            F.quad(a, b, ylo, y1, M("#a8a296", "ashlar") if y1 - lo > .8 else shade(CONC, .1), 0, seed=seed); return
        F.quad(a, b, ylo, y0, shade(CONC, .1), 0, seed=seed)
    def door_sides(s, r, Ls, want, y0):
        """드나드는 문을 낼 벽: 앞땅이 문턱보다 2.2 m 넘게 낮은 벽은 빼고, 모두 낮으면 가장 덜 낮은 벽 하나"""
        if s.hf is None: return {k for k in range(len(r)) if want[k]}
        dr = {}
        for k in range(len(r)):
            if Ls[k] > 5: a, b = np.array(r[k]), np.array(r[(k + 1) % len(r)]); nn, t = out_n(a, b); dr[k] = y0 - s.door_at(Fr((a + b) / 2, t, nn), Ls[k], y0, 3.4)[1]
        ok = {k for k in dr if want[k] and dr[k] < 2.2}; return ok or ({min(dr, key=dr.get)} if dr else set())
    def entrance(s, F, a, b, y0, h, wall, seed, yb=None, name=None):
        """큰 건물의 드나드는 곳: 유리문 두 짝·차양·계단"""
        nn, t = out_n(a, b); fr = Fr((np.array(a) + np.array(b)) / 2, t, nn); L = math.dist(a, b); xx, yb = s.door_at(fr, L, y0, 3.4) if yb is None else (0.0, yb if s.hf is None else min(yb, s.hf(*fr.uv(0, .8)))); m = s.G
        s.doorx = getattr(s, "doorx", []) + [tuple(fr.uv(xx, 0))]
        s.doorat(fr.uv(xx, 0))
        if s.hf is not None and y0 - yb > 1.7: y0 = yb + .15                    # 문턱이 한 길 넘게 높으면 계단을 쌓지 않고 땅 높이 층에 문을 내요
        F.quad(fr.uv(xx - 1.8, .05), fr.uv(xx + 1.8, .05), y0, y0 + 2.9, shade(wall, .1), "door", n=2, ch=2.9, seed=seed + 9, sash="black"); dp = next((q for q in (1.7, 1.35, 1.0) if s.road is None or not any(s.road.contains(_Pt(*fr.uv(xx + e, q + .15))) for e in (-2.2, 0, 2.2))), .75)                     # 차양과 기둥이 찻길 위로 나가지 않게
        fr.box(m, xx - 2.4, xx + 2.4, y0 + 2.95, y0 + 3.2, .0, dp, PL("#8b9196")); [fr.box(m, xx + e - .07, xx + e + .07, min(yb, s.hf(*fr.uv(xx + e, dp - .18)) if s.hf is not None else yb) - .2, y0 + 2.95, dp - .25, dp - .11, PL("#a9aeb0")) for e in (-2.2, 2.2) if dp > .8]; (y0 - yb > .1 and s.steps(fr, xx, 4.2, y0, yb))
        if name: s.sign(fr, xx, y0 + 3.52, dp + .02, min(4.4, .62 * len(name) + .5), .56, name, ("#f4f2ea", "#2f3f4c"))
    def extras(s, F, m, r, fronts, Ls, y0, H_, floors, det, h0, seed):
        """거리 사진의 특징: 층 사이 띠, 꼭대기 띠, 옥상 난간, 담쟁이, 1층 긴 처마, 화분, 창살"""
        n = len(r); D = s.D if det else m; hf = (H_ - y0 - h0) / max(1, floors - 1) if floors > 1 else 0
        for k in range(n):
            a, b = r[k], r[(k + 1) % n]; L = Ls[k]
            if L < 1.2: continue
            nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn); f = fronts[k]
            if s.tag("band") and floors > 1: [fr.box(D, -L / 2, L / 2, y0 + h0 + j * hf - .12, y0 + h0 + j * hf + .14, 0, .09, M(s.tag("band"), "stone"), skip="b") for j in range(floors - 1)]
            if s.tag("cap"): fr.box(D, -L / 2, L / 2, H_ - .1, H_ + .55, 0, .07, M(s.tag("cap"), "stucco"), skip="b")
            if s.tag("rail"):
                c = PL(s.tag("rail")); y = H_ + .85; [fr.box(s.D, -L / 2, L / 2, y + h_, y + h_ + .05, -.14, -.09, c) for h_ in (.25, .55, .95)]; [fr.box(s.D, x - .025, x + .025, y - .1, y + 1.0, -.14, -.09, c, skip="d") for x in np.linspace(-L / 2 + .1, L / 2 - .1, max(2, int(L / 1.6) + 1))]
            if not f: continue
            if s.tag("eave") and L > 3: c = M(s.tag("eave"), "rib"); fr.box(D, -L / 2, L / 2, y0 + h0 - .12, y0 + h0 + .06, 0, 1.5, c); fr.box(D, -L / 2, L / 2, y0 + h0 - .2, y0 + h0 + .1, 1.46, 1.56, PL("#c9cdce"), skip="b")
            if s.tag("pot") and det == 0 and L > 3: s.pots(fr, -L / 2 + .4, -L / 2 + min(L * .4, 2.6))
            if s.tag("gril") and det == 0 and L > 4:
                c = PL(s.tag("gril")); y = y0 + h0 + .75 if floors > 1 else y0 + .95
                for x0 in np.arange(-L / 2 + 1.0, L / 2 - 1.8, 3.1): [fr.box(s.D, x0 + i * .17 - .012, x0 + i * .17 + .012, y, y + 1.3, .10, .125, c, skip="b") for i in range(9)]; [fr.box(s.D, x0 - .02, x0 + 1.38, y + h_, y + h_ + .03, .02, .13, c) for h_ in (.0, .65, 1.28)]
            if s.tag("ivy"):
                for x in np.arange(-L / 2 + .5, L / 2 - .2, 1.0):
                    for y in np.arange(y0 + .5, y0 + min(H_ - y0, R_h := 3.0 + (hash((round(x, 1), seed)) % 7) * .5), 1.0): q = fr.uv(x, -.2); bush_mark(m, q[0], y, q[1], .72, "shrub", 1.05)
    def pots(s, fr, x0, x1):
        """집 앞에 줄지어 놓은 화분과 고무 대야"""
        R = s.R; x = x0 + .15; m = s.D
        while x < x1 - .1:
            q = fr.uv(x, .24); y = (s.hf(*q) if s.hf else 0) + .03; k = R.i(6)
            if k == 0: cone_(m, q[0], q[1], y, .22, .26, .2, PL(R.pick(("#b0402f", "#8a4030"))), n=9); bush_mark(m, q[0], y + .16, q[1], .17, "shrub", 1.0)
            elif k < 5: r_ = R.u(.1, .16); cone_(m, q[0], q[1], y, r_ * .8, r_, r_ * 1.9, PL(R.pick(("#8a4b34", "#a86a4a", "#3f4245", "#d9d4c6", "#5f7f8a"))), n=7); bush_mark(m, q[0], y + r_ * 1.7, q[1], R.u(.1, .19), R.pick(("shrub", "shrub", "azalea")), 1.3)
            x += R.u(.36, .75)
    def _band(s, F, poly, y0, y1, col):
        r = ring_cw(poly)
        for k in range(len(r)): F.quad(r[k], r[(k + 1) % len(r)], y0, y1, col, 0, v0=4)
    def lot_wall(s, pts, hf, h, col, det=0, gate=None, seed=0):
        """집 담: 꺾은선 pts. gate = (몇 번째 변, 자리 0~1, 너비)"""
        for k in range(len(pts) - 1):
            a, b = np.array(pts[k], float), np.array(pts[k + 1], float); L = np.linalg.norm(b - a)
            if L < .5: continue
            s.walls.append((tuple(a), tuple(b))); t = (b - a) / L; nn = np.array([-t[1], t[0]]); segs = [(0, L)]
            if gate and gate[0] == k and L > gate[2] + .8:
                g0 = np.clip(gate[1] * L, .3, L - gate[2] - .3); segs = [(0, g0), (g0 + gate[2], L)]; fr = Fr(a + t * (g0 + gate[2] / 2), t, nn); w = gate[2]; yy = hf(*fr.uv(0, 0)); s.doorat(fr.uv(0, 0))
                gc = PL(s.R.pick(("#2f5f49", "#6b4630", "#3a4a5c", "#8a3b30", "#4b4f52", "#b0a58c")))
                for x in (-w / 2, w / 2): fr.box(s.G, x - .16, x + .16, yy - .3, yy + 2.25, -.16, .16, col)
                for x0, x1 in ((-w / 2 + .16, -.01), (.01, w / 2 - .16)): fr.box(s.G, x0, x1, yy + .05, yy + 1.9, -.04, .04, gc); fr.box(s.D, x0 + .1, x1 - .1, yy + .3, yy + .9, .04, .055, tint(gc, .12)); fr.box(s.D, x0 + .1, x1 - .1, yy + 1.05, yy + 1.7, .04, .055, tint(gc, .12))
                fr.box(s.G, -w / 2 - .35, w / 2 + .35, yy + 2.25, yy + 2.42, -.45, .45, s.R.pick(TILER))
            for u0, u1 in segs:
                n = max(1, int(math.ceil((u1 - u0) / 4)))
                for j in range(n):
                    p, q = a + t * (u0 + (u1 - u0) * j / n), a + t * (u0 + (u1 - u0) * (j + 1) / n); yp, yq = hf(*p), hf(*q); w = nn * .08
                    s.F.quad(p + w, q + w, (yp - .3, yq - .3), (yp + h, yq + h), col, 0, ch=2.9, seed=seed); s.F.quad(q - w, p - w, (yq - .3, yp - .3), (yq + h, yp + h), col, 0, ch=2.9, seed=seed)
                    w2 = nn * .12; s.G.quad(V(*(p + w2)[:1], yp + h, (p + w2)[1]), V((q + w2)[0], yq + h, (q + w2)[1]), V((q - w2)[0], yq + h, (q - w2)[1]), V((p - w2)[0], yp + h, (p - w2)[1]), COPE)
    # ── 길거리 물건 ──
    def pole(s, x, z, y, yaw, big=True, lamp=False):
        """콘크리트 전봇대: 가로대·애자·변압기·골목등"""
        m = s.G; cone_(m, x, z, y - .3, .17, .12, 9.9, M("#b3afa5", "stucco"), n=7); fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); D = s.D
        for yy, w in ((9.2, .95), (8.5, .75)): fr.box(D, -w, w, y + yy, y + yy + .09, -.05, .05, PL("#8a8d8c")); [fr.box(D, d - .04, d + .04, y + yy + .09, y + yy + .27, -.04, .04, PL("#d9d6cc")) for d in (-w + .08, 0, w - .08)]
        if big and s.R.ch(.4): q = fr.uv(.42, 0); cone_(D, q[0], q[1], y + 6.7, .27, .27, 1.0, PL("#a5aaa8"), n=7); cone_(D, q[0], q[1], y + 7.7, .27, .02, .06, PL("#a5aaa8"), n=7); fr.box(D, -.1, .4, y + 7.2, y + 7.3, -.05, .05, PL("#7d8180"))
        fr.box(D, -.2, .2, y + 1.5, y + 2.2, .14, .2, PL("#e3c23c")); fr.box(D, -.2, .2, y + 5.0, y + 5.35, .1, .32, PL("#6d7072"))
        if lamp: q = fr.p(0, y + 5.7, 1.1); fr.box(D, -.03, .03, y + 5.75, y + 5.82, .1, 1.1, PL("#8b8f90")); fr.box(D, -.13, .13, y + 5.66, y + 5.76, .85, 1.35, PL("#d9dcda")); s.lamps.append([round(float(v), 2) for v in q])
        s.fences.append([round(x, 2), round(z, 2), .2, round(y - 1, 2), round(y + 4, 2)])
    def wire(s, a, b, sag=.5, w=.018, col="#1c1d1f", n=4, rope=False):
        a, b = np.asarray(a, float), np.asarray(b, float); c = PL(col); P = [a + (b - a) * k / n - V(0, 4 * sag * (k / n) * (1 - k / n), 0) for k in range(n + 1)]; h = np.array([b[2] - a[2], 0, a[0] - b[0]]); h = h / (np.linalg.norm(h) + 1e-9) * w * .75; h2 = V(0, w, 0) - h * .3; h = h + V(0, w * .75, 0)
        for p, q in zip(P[:-1], P[1:]): s.D.quad(p - h, q - h, q + h, p + h, c); rope and s.D.quad(p - h2, q - h2, q + h2, p + h2, c)
    def lamp_real(s, x, z, y, yaw, kind):
        """거리 사진에서 본 가로등 꼴: wood(나무무늬 아래기둥+구 깃발) · purple(자주색 두 갈래 장식) · twin(검은 두 갈래) · lantern(네모 등갓) · basket(꽃바구니) · black"""
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); m, D = s.G, s.D; s.fences.append([round(x, 2), round(z, 2), .2, round(y - 1, 2), round(y + 4, 2)]); lp = lambda q: s.lamps.append([round(float(v), 2) for v in q])
        def flag(yy, sg, col, txt):
            fr.box(D, *sorted((sg * .1, sg * .62)), yy - .02, yy + .02, -.02, .02, PL("#c9cdcc"), skip=""); a, b = sorted((sg * .12, sg * .6)); fr.box(D, a, b, yy - 1.45, yy - .02, -.012, .012, PL(col), skip=""); s.sign(fr, (a + b) / 2, yy - .75, .016, .34, 1.1, txt, (col, "#ffffff" if col != "#f2f2f2" else "#5a3a8a"), vertical=True); s.sign(fr, (a + b) / 2, yy - .75, -.016, .34, 1.1, txt, (col, "#ffffff" if col != "#f2f2f2" else "#5a3a8a"), vertical=True, back=True)
        def arm(h, sg, L, c): fr.box(D, *sorted((0, sg * L)), y + h - .05, y + h + .02, -.035, .035, c, skip=""); fr.box(D, *sorted((sg * (L - .45), sg * (L + .22))), y + h - .1, y + h, -.13, .13, PL("#c9cdcc"), skip=""); lp(fr.p(sg * (L - .1), y + h - .16, 0))
        if kind == "wood":
            c = PL("#8d9396"); cone_(m, x, z, y, .15, .14, 2.5, M("#7a4e30", "wood"), n=9); cone_(m, x, z, y + 2.5, .16, .16, .1, PL("#3a3c3e"), n=9); cone_(m, x, z, y + 2.6, .1, .065, 5.4, c, n=7); arm(8.0, 1, 1.7, c); flag(5.6, -1, "#f2f2f2", "제물포구"); flag(5.6, 1, "#5a3a8a", "제물포구")
        elif kind == "purple":
            c = PL("#5c3246"); cone_(m, x, z, y, .2, .15, .7, c, n=8); cone_(m, x, z, y + .7, .1, .065, 7.5, c, n=7); cone_(m, x, z, y + 3.0, .13, .13, .12, c, n=8); arm(8.0, 1, 1.9, c); arm(5.2, -1, 1.0, c)
            for sg, L, h in ((1, 1.6, 7.9), (-1, .85, 5.1)):                       # 휘어 받치는 장식 살
                P = [fr.p(sg * L * math.sin(t), y + h - L * .55 * (1 - math.sin(t)) - .05, 0) for t in np.linspace(0, math.pi / 2, 6)]; [D.beam(a, b, .035, .035, c) for a, b in zip(P, P[1:])]
        elif kind in ("twin", "lantern"):
            c = PL("#1f2224"); hh = 5.4 if kind == "twin" else 4.0; cone_(m, x, z, y, .19, .13, .6, c, n=8); cone_(m, x, z, y + .6, .075, .055, hh - .6, c, n=7)
            for sg in ((-1, 1) if kind == "twin" else (0,)):
                e = sg * .62; q = fr.p(e, y + hh, 0)
                if sg: P = [fr.p(sg * .62 * t, y + hh - .55 + .45 * math.sin(t * math.pi / 2) + .1, 0) for t in np.linspace(0, 1, 5)]; [D.beam(a, b, .035, .035, c) for a, b in zip(P, P[1:])]
                fr.box(D, e - .15, e + .15, y + hh + .02, y + hh + .42, -.15, .15, PL("#f3ead0"), skip=""); fr.box(D, e - .2, e + .2, y + hh + .42, y + hh + .5, -.2, .2, c, skip=""); fr.box(D, e - .11, e + .11, y + hh + .5, y + hh + .62, -.11, .11, c, skip=""); [fr.box(D, e + a - .015, e + a + .015, y + hh, y + hh + .42, b - .015, b + .015, c, skip="") for a in (-.15, .15) for b in (-.15, .15)]; lp(q + V(0, .2, 0))
        else:
            c = PL("#1f2224" if kind == "black" else "#8d9396"); cone_(m, x, z, y, .2, .15, .5, c, n=7); cone_(m, x, z, y, .1, .065, 8.0, c, n=7); arm(7.9, 1, 1.8, c)
            if kind == "basket":
                flag(6.0, 1, "#5a3a8a", "제물포구")
                for sg in (-1, 1): q = fr.p(sg * .42, y + 3.0, 0); cone_(m, q[0], q[2], q[1] - .3, .12, .3, .3, PL("#4a3a2c"), n=8); [cone_(D, q[0] + .2 * math.cos(a), q[2] + .2 * math.sin(a), q[1] - .06 + .05 * (i % 2), .13, .05, .2, PL(("#c23a7a", "#d85a94", "#5f8a3c")[i % 3]), n=6) for i, a in enumerate(np.linspace(0, 6.28, 8)[:-1])]
    def street_lamp(s, x, z, y, yaw, h=8.4, arm=1.9, col="#5d6467", low=None, real=None):
        if real: return s.lamp_real(x, z, y, yaw, real)
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); m = s.G; c = PL(col); (low and cone_(m, x, z, y, .125, .115, 2.3, PL(low), n=7)); cone_(m, x, z, y, .11, .07, h, c, n=7); cone_(m, x, z, y, .2, .15, .5, c, n=7)
        fr.box(s.D, 0, arm, y + h - .06, y + h + .02, -.035, .035, c); fr.box(s.D, arm - .45, arm + .25, y + h - .1, y + h, -.13, .13, PL("#c9cdcc")); q = fr.p(arm - .1, y + h - .16, 0); s.lamps.append([round(float(v), 2) for v in q]); s.fences.append([round(x, 2), round(z, 2), .2, round(y - 1, 2), round(y + 4, 2)])
    def car(s, x, y, z, yaw, kind=None, col=None, det=0):
        """세워 둔 차: 비탈에서는 땅을 따라 기울이고, 너무 가파르거나 옆으로 기운 자리에는 세우지 않아요"""
        c_, s_ = math.cos(yaw), -math.sin(yaw); k = 0.0
        if s.hf is not None:
            a, b = float(s.hf(x + c_ * 1.4, z + s_ * 1.4)), float(s.hf(x - c_ * 1.4, z - s_ * 1.4)); e, f = float(s.hf(x - s_ * .8, z + c_ * .8)), float(s.hf(x + s_ * .8, z - c_ * .8)); k = (a - b) / 2.8
            if abs(k) > .17 or abs(e - f) / 1.6 > .10: return False
            y = max(y - .02, (a + b) / 2) + .02 if abs(y - (a + b) / 2) < .4 else y
        kd = kind or s.R.pick(("sedan", "sedan", "suv", "suv", "truck", "van")); col = col or s.R.pick(("#e8e8e4", "#e8e8e4", "#e4e5e3", "#1d1f22", "#2b2e33", "#8f9499", "#b9bdc0", "#4a5560", "#7a1f22", "#23406b", "#c9c2b2")) if kd != "truck" else col or s.R.pick(("#e8e8e4", "#2f62a8", "#e8e8e4", "#3f6db0"))
        s.parked.append([round(float(x), 2), round(float(y), 3), round(float(z), 2), round(float(yaw), 3), round(k, 3), dict(sedan=0, suv=1, hatch=1, truck=2, van=3)[kd], col])      # 모양은 assets/walk/parked.glb 를 walk-3d.js 가 여러 번 그려요
        hl, w = dict(sedan=2.32, suv=2.28, hatch=2.28, truck=2.55, van=2.52)[kd], .9; r = [(x + a * c_ - b * s_, z + a * s_ + b * c_) for a, b in ((-hl, -w), (hl, -w), (hl, w), (-hl, w))]
        s.fences += [[*(round(float(v), 2) for v in (*r[i], *r[(i + 1) % 4])), round(float(y) - .5, 2), round(float(y) + 1.6, 2)] for i in range(4)]
        return True
    def _car(s, x, y, z, yaw, kind=None, col=None, det=0):
        """가벼운 자동차(바퀴·유리·등·번호판): 앞이 로컬 +x"""
        R = s.R; k = kind or R.pick(("sedan", "sedan", "suv", "hatch", "truck", "van")); c = PL(col or R.pick(("#e8e8e4", "#e8e8e4", "#1d1f22", "#2b2e33", "#8f9499", "#b9bdc0", "#4a5560", "#7a1f22", "#23406b", "#c9c2b2"))); m = s.D; fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); gl, bk = H("#4c5f6b"), PL("#17181a")
        prof = dict(sedan=((2.28, .92, .55), [(-1.55, .94), (-.95, 1.43), (.35, 1.44), (1.12, .97)]), suv=((2.3, 1.02, .62), [(-2.15, 1.04), (-1.85, 1.70), (.35, 1.70), (1.1, 1.06)]), hatch=((1.95, .95, .55), [(-1.85, .98), (-1.5, 1.50), (.3, 1.50), (1.05, 1.0)]), van=((2.4, 1.0, .5), [(-2.35, 1.0), (-2.3, 1.95), (1.0, 1.95), (1.75, 1.05)]), truck=((2.5, .95, .5), [(.55, .95), (.6, 1.95), (1.7, 1.93), (2.15, 1.05)]))[k]
        (hl, hb, _), cab = prof; w = .88
        if k == "truck": body = [(-hl, .62), (-hl, .95), (.5, .95), (.55, .95), (2.15, 1.0), (hl, .72), (hl, .34), (-hl, .55)]
        else: body = [(-hl + .02, .42), (-hl - .02, .72), (-hl + .08, hb), (cab[3][0] + .05, hb + .02), (hl - .25, hb - .16), (hl, .62), (hl - .04, .30), (-hl + .1, .30)]
        def ext(P, w0, w1, col_, top=None, cl=False):
            n = len(P); C_ = [(p[0], p[1], w0) for p in P]; D_ = [(p[0], p[1], -w0) for p in P]
            fr.p; base = len(m.p); [m.p.append(fr.p(a, y + b, zz)) for a, b, zz in C_ + D_]; m.c += [col_] * (2 * n)
            for i in range(1, n - 1): m.i += [base, base + i, base + i + 1, base + n, base + n + i + 1, base + n + i]
            for i in range(n):
                j = (i + 1) % n; fr.quad(m, [(q[0], y + q[1], q[2]) for q in (C_[i], D_[i], D_[j], C_[j])], col_)
        ext(body[::-1], w, w, c)
        A = [(cab[0][0], cab[0][1], w - .02), (cab[1][0], cab[1][1], w - .20), (cab[2][0], cab[2][1], w - .20), (cab[3][0], cab[3][1], w - .02)]; B = [(a, b, -z_) for a, b, z_ in A]; Y_ = lambda q: (q[0], y + q[1], q[2])
        fr.quad(m, [Y_(A[1]), Y_(A[2]), Y_(B[2]), Y_(B[1])], c)
        for q0, q1, q2, q3 in ((A[0], A[3], A[2], A[1]), (B[3], B[0], B[1], B[2]), (A[3], B[3], B[2], A[2]), (B[0], A[0], A[1], B[1])): fr.quad(m, [Y_(q0), Y_(q1), Y_(q2), Y_(q3)], gl)
        for sg, Q in ((1, A), (-1, B)):                                         # 기둥(필러)
            for xx in ((-.35,) if k != "truck" else ()): fr.quad(m, [(xx, y + cab[0][1], sg * (w - .005)), (xx + .1, y + cab[0][1], sg * (w - .005)), (xx + .1, y + cab[1][1] - .02, sg * (w - .19)), (xx, y + cab[1][1] - .02, sg * (w - .19))], bk)
        if k == "truck": fr.box(m, -hl, .45, y + .95, y + 1.0, -w, w, PL("#8b8f90")); [fr.box(m, -hl, .45, y + 1.0, y + 1.32, sg * w - .03, sg * w + .03, c) for sg in (-1, 1)]; fr.box(m, -hl, -hl + .05, y + 1.0, y + 1.32, -w, w, c)
        for xx in (-hl * .62, hl * .62):
            for sg in (-1, 1):
                q = [fr.p(xx + .33 * math.cos(a), y + .33 + .33 * math.sin(a), sg * (w + .012)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]; b = len(m.p); m.p += [fr.p(xx, y + .33, sg * (w + .012))] + q; m.c += [bk] * 11
                for i in range(10): m.i += [b, b + 1 + i, b + 1 + (i + 1) % 10]
                q = [fr.p(xx + .2 * math.cos(a), y + .33 + .2 * math.sin(a), sg * (w + .02)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; b = len(m.p); m.p += [fr.p(xx, y + .33, sg * (w + .02))] + q; m.c += [PL("#a9adb0")] * 9
                for i in range(8): m.i += [b, b + 1 + i, b + 1 + (i + 1) % 8]
        fr.box(m, -hl * .95, hl * .95, y + .16, y + .32, -w + .12, w - .12, bk)
        for sg in (-1, 1): fr.box(m, hl - .16, hl + .015, y + .60, y + .74, sg * .62 - .17, sg * .62 + .17, PL("#eef0ee")); fr.box(m, -hl - .03, -hl + .1, y + .66, y + .82, sg * .64 - .15, sg * .64 + .15, PL("#a3221d"))
        for e in (hl + .012, -hl - .03): fr.box(m, e - .012, e + .012, y + .42, y + .53, -.26, .26, PL("#f2f2ee"))
        c_, s_ = math.cos(yaw), -math.sin(yaw); r = [(x + a * c_ - b * s_, z + a * s_ + b * c_) for a, b in ((-hl, -w), (hl, -w), (hl, w), (-hl, w))]
        s.fences += [[*(round(v, 2) for v in (*r[i], *r[(i + 1) % 4])), round(y - .5, 2), round(y + 1.6, 2)] for i in range(4)]
    # ── 길 시설 ──
    def disc(s, m, fr, x, y, z, r, col, n=9, out=1):
        """틀의 바깥(+z)을 보는 동그라미"""
        b = len(m.p); m.p += [fr.p(x, y, z)] + [fr.p(x + r * math.cos(a), y + r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; m.c += [col] * (n + 1); [m.i.extend([b, b + 1 + i, b + 1 + (i + 1) % n]) for i in range(n)]
    def signal(s, x, z, y, face, arm, L=5.2, name=None, walk=None):
        """신호등: 길 위로 뻗은 팔 끝의 세 눈 신호등과 길 이름판. face = 신호등이 보는 쪽, arm = 팔이 뻗는 쪽(둘 다 단위벡터), walk = 보행 신호등이 보는 쪽"""
        m = s.G; c = PL("#7d868c"); dk = PL("#24282b"); face, arm = np.asarray(face, float), np.asarray(arm, float); cone_(m, x, z, y - .2, .15, .10, 6.7, c, n=8); cone_(m, x, z, y, .24, .2, .5, PL("#5d6467"), n=8)
        fa = Fr((x, z), arm); fa.box(m, 0, L, y + 5.9, y + 6.02, -.06, .06, c, skip=""); fa.box(m, 0, 1.6, y + 5.2, y + 5.26, -.03, .03, c, skip=""); t = np.array([face[1], -face[0]]); f = Fr(np.array([x, z]) + arm * (L - .75), t, face)      # t: face 를 보고 섰을 때 오른쪽 → 글씨가 바로 보여요
        f.box(m, -.64, .64, y + 5.72, y + 6.2, .07, .27, dk, skip=""); f.box(s.D, -.78, .78, y + 5.58, y + 6.34, .05, .07, dk, skip="")
        for i, q in enumerate(("#ff4a3a", "#7a5a1c", "#1f5a3a")): s.disc(s.D, f, (-.42 + .42 * i) , y + 5.96, .285, .155, PL(q)); f.box(s.D, -.42 + .42 * i - .17, -.42 + .42 * i + .17, y + 6.12, y + 6.15, .27, .47, dk, skip="")
        if name: f2 = Fr(np.array([x, z]) + arm * min(2.3, L * .42), t, face); f2.box(s.D, -.95, .95, y + 5.5, y + 5.95, .07, .11, PL("#1d4fa0"), skip=""); s.sign(f2, 0, y + 5.725, .118, 1.84, .4, name, ("#1d4fa0", "#ffffff"))
        if walk is not None:
            w = np.asarray(walk, float); f3 = Fr((x, z), np.array([w[1], -w[0]]), w); f3.box(m, -.19, .19, y + 2.35, y + 3.1, .12, .32, dk, skip=""); s.disc(s.D, f3, 0, y + 2.92, .33, .12, PL("#431b18")); s.disc(s.D, f3, 0, y + 2.55, .33, .12, PL("#35d084"))      # 차 신호가 빨강이라 보행 신호는 초록만 켜 둬요
        s.fences.append([round(x, 2), round(z, 2), .25, round(y - 1, 2), round(y + 4, 2)])
    def bus_stop(s, x, z, y, t, n, name="버스 정류소"):
        """버스 정류소: 유리 벽 지붕 쉼터와 둥근 표지. n = 찻길 쪽, y = 바닥"""
        m = s.G; D = s.D; fr = Fr((x, z), t, n); c = PL("#4d565c"); L = 1.9
        for u in (-L, 0, L): fr.box(m, u - .05, u + .05, y - .2, y + 2.45, -.62, -.52, c)
        for u in (-L, L): fr.box(m, u - .04, u + .04, y - .2, y + 2.45, .3, .38, c)
        fr.box(m, -L - .2, L + .2, y + 2.45, y + 2.57, -.75, .75, PL("#dfe3e2"), top=PL("#7d8a90"), skip=""); fr.box(m, -L - .2, L + .2, y + 2.3, y + 2.52, .72, .78, PL("#1f6fb0"), skip=""); s.sign(fr, 0, y + 2.41, .79, 2.6, .2, name, ("#1f6fb0", "#ffffff"))
        for u in (-L * .75, -L * .25, L * .25, L * .75): fr.quad(D, [(u - .44, y + .35, -.56), (u + .44, y + .35, -.56), (u + .44, y + 2.2, -.56), (u - .44, y + 2.2, -.56)], PL("#a9c4cc")); fr.box(D, u - .45, u + .45, y + .3, y + .36, -.58, -.54, c); fr.box(D, u - .45, u + .45, y + 2.18, y + 2.24, -.58, -.54, c)
        fr.box(m, -1.5, 1.5, y + .42, y + .48, -.42, -.04, PL("#9a6b43")); [fr.box(m, u - .04, u + .04, y, y + .42, -.38, -.08, c) for u in (-1.3, 0, 1.3)]
        q = fr.uv(L + 1.1, .35); cone_(m, q[0], q[1], y - .1, .05, .05, 2.75, PL("#8d9296"), n=7); f2 = Fr(q, n, -t); s.disc(D, f2, 0, y + 2.6, .04, .3, PL("#1f6fb0"), n=14); f3 = Fr(q, -n, t); s.disc(D, f3, 0, y + 2.6, .04, .3, PL("#1f6fb0"), n=14); [s.sign(f_, 0, y + 2.6, .05, .42, .24, "버스", ("#1f6fb0", "#ffffff")) for f_ in (f2, f3)]
        A, B = fr.uv(-L, -.57), fr.uv(L, -.57); s.fences.append([*(round(v, 2) for v in (*A, *B)), round(y - 1, 2), round(y + 3, 2)]); s.fences.append([round(q[0], 2), round(q[1], 2), .15, round(y - 1, 2), round(y + 3, 2)]); s.lamps.append([round(v, 2) for v in (*fr.p(0, y + 2.4, 0),)])
    def kerb_item(s, x, z, y, t, n, k):
        """보도 위 작은 시설: 0 배전함 · 1 소화전 · 2 쓰레기통 · 3 긴 의자 · 4 자전거 거치대 · 5 우체통 · 6 큰 화분"""
        fr = Fr((x, z), t, n); m = s.G; D = s.D; R = s.R; r = .45
        if k == 0: c = PL(R.pick(("#8f9a94", "#a9aca4", "#7f8a86"))); fr.box(m, -.5, .5, y, y + .12, -.26, .26, CONC); fr.box(m, -.46, .46, y + .12, y + 1.35, -.22, .22, c); [fr.box(D, a, a + .4, y + .22, y + 1.25, .22, .235, tint(c, .1)) for a in (-.43, .03)]; fr.box(D, -.3, -.08, y + .75, y + 1.05, .235, .24, PL("#e6c23a"))
        elif k == 1: c = PL("#c8332c"); cone_(m, x, z, y, .13, .12, .62, c, n=9); cone_(m, x, z, y + .62, .15, .04, .16, c, n=9); fr.box(m, -.24, .24, y + .42, y + .54, -.05, .05, c, skip=""); cone_(m, x, z, y, .19, .17, .07, c, n=9); r = .3
        elif k == 2: [(fr.box(m, a - .25, a + .25, y, y + .82, -.22, .22, PL(c)), fr.box(m, a - .28, a + .28, y + .82, y + .92, -.25, .25, PL("#3a3f42")), fr.box(D, a - .15, a + .15, y + .60, y + .70, .22, .23, PL("#1b1d1f"))) for a, c in ((-.3, "#3f7f5a"), (.3, "#4a78a8"))]; r = .6
        elif k == 3: c = PL("#9a6b43"); [fr.box(m, -.85, .85, y + .42, y + .46, a, a + .12, c) for a in (-.24, -.08, .08)]; [fr.box(m, -.85, .85, y + b, y + b + .11, -.32, -.28, c) for b in (.56, .74)]; [(fr.box(m, a - .04, a + .04, y, y + .43, -.3, .2, PL("#3f4447")), fr.box(m, a - .028, a + .028, y + .40, y + .85, -.28, -.24, PL("#3f4447"))) for a in (-.65, .65)]; r = .7   # 등받이를 붙드는 세로대까지(등받이만 떠 있지 않게)
        elif k == 4:
            for a in (-.9, -.3, .3, .9): [fr.box(D, a - .02, a + .02, y, y + .72, b - .02, b + .02, PL("#b9bdbf")) for b in (-.3, .3)]; fr.box(D, a - .02, a + .02, y + .70, y + .74, -.3, .3, PL("#b9bdbf"), skip="")
            for a in (-.6, .0): s.bicycle(*fr.uv(a, 0), y, math.atan2(-n[1], n[0])) if R.ch(.8) else None
            r = 1.0
        elif k == 5: c = PL("#c62f28"); fr.box(m, -.24, .24, y + .35, y + 1.15, -.2, .2, c); fr.box(m, -.26, .26, y + 1.15, y + 1.25, -.22, .22, shade(c, .1)); fr.box(m, -.1, .1, y, y + .35, -.1, .1, PL("#3a3f42")); fr.box(D, -.17, .17, y + .95, y + 1.0, .2, .21, PL("#1b1d1f")); s.sign(fr, 0, y + .7, .205, .36, .2, "우편", ("#c62f28", "#ffffff")); r = .35
        else: fr.box(m, -.75, .75, y, y + .5, -.35, .35, M("#b9b5aa", "stone")); [bush_mark(m, *(lambda q: (q[0], y + .42, q[1]))(fr.uv(a, 0)), .34, R.pick(("azalea", "shrub")), 1.0) for a in (-.45, 0, .45)]; r = .75
        s.fences.append([round(x, 2), round(z, 2), r, round(y - 1, 2), round(y + 2, 2)])
    def wheel(s, m, fr, x, y, r, w=.05, n=11, hub="#a9adb0"):
        c = PL("#1b1c1e"); a = np.linspace(0, 2 * math.pi, n + 1)
        for u, v in zip(a[:-1], a[1:]):
            for z in (-w / 2, w / 2): fr.quad(m, [(x + r * math.cos(u), y + r + r * math.sin(u), z), (x + r * math.cos(v), y + r + r * math.sin(v), z), (x + r * .8 * math.cos(v), y + r + r * .8 * math.sin(v), z), (x + r * .8 * math.cos(u), y + r + r * .8 * math.sin(u), z)], c)
            fr.quad(m, [(x + r * math.cos(u), y + r + r * math.sin(u), -w / 2), (x + r * math.cos(v), y + r + r * math.sin(v), -w / 2), (x + r * math.cos(v), y + r + r * math.sin(v), w / 2), (x + r * math.cos(u), y + r + r * math.sin(u), w / 2)], c)
        for u in np.linspace(0, math.pi, 4)[:-1]: ca, sa = math.cos(u), math.sin(u); fr.quad(m, [(x - r * .8 * ca + .008 * sa, y + r - r * .8 * sa - .008 * ca, 0), (x + r * .8 * ca + .008 * sa, y + r + r * .8 * sa - .008 * ca, 0), (x + r * .8 * ca - .008 * sa, y + r + r * .8 * sa + .008 * ca, 0), (x - r * .8 * ca - .008 * sa, y + r - r * .8 * sa + .008 * ca, 0)], PL(hub))
    def bar(s, m, p, q, w, col): s.G.beam(p, q, w, w, col) if m is s.G else m.beam(p, q, w, w, col)
    def bicycle(s, x, z, y, yaw, col=None):
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); D = s.D; c = PL(col or s.R.pick(("#3d6ea8", "#c8332c", "#e9e6dc", "#2b2f36", "#4f8a6a", "#e0b03a"))); [s.wheel(D, fr, u, y, .32) for u in (-.5, .5)]; P = lambda u, v, w=0: tuple(fr.p(u, y + v, w))
        for a, b in (((-.5, .32), (-.12, .30)), ((-.12, .30), (-.24, .80)), ((-.22, .74), (.36, .78)), ((-.12, .30), (.38, .72)), ((-.5, .32), (-.23, .74)), ((.5, .32), (.36, .92))): D.beam(P(*a), P(*b), .035, .035, c)
        D.beam(P(.34, .95, -.24), P(.34, .95, .24), .03, .03, PL("#2b2d2f")); fr.box(D, -.36, -.12, y + .80, y + .86, -.07, .07, PL("#1b1c1e")); fr.box(D, .40, .68, y + .70, y + .92, -.15, .15, PL("#8a7a5c"), skip="t")
    def scooter(s, x, z, y, yaw, col=None):
        """배달 오토바이"""
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); D = s.D; c = PL(col or s.R.pick(("#c8332c", "#2b2f36", "#e9e6dc", "#3d6ea8", "#4b5b52"))); dk = PL("#24272a"); [s.wheel(D, fr, u, y, .25, .10, 10) for u in (-.6, .62)]; P = lambda u, v, w=0: tuple(fr.p(u, y + v, w))
        fr.box(D, -.80, -.10, y + .38, y + .66, -.15, .15, c, skip=""); fr.box(D, -.72, .02, y + .66, y + .76, -.14, .14, dk); fr.box(D, -.12, .34, y + .22, y + .32, -.16, .16, dk, skip=""); fr.quad(D, [(.30, y + .26, -.17), (.30, y + .26, .17), (.46, y + .86, .14), (.46, y + .86, -.14)], c); fr.quad(D, [(.36, y + .26, -.17), (.36, y + .26, .17), (.52, y + .86, .14), (.52, y + .86, -.14)], c); D.beam(P(.62, .25), P(.46, .95), .06, .06, PL("#a9adb0")); D.beam(P(.44, .98, -.32), P(.44, .98, .32), .035, .035, dk); fr.box(D, .46, .56, y + .78, y + .94, -.10, .10, PL("#eef0ee"), skip="")
        if s.R.ch(.7): fr.box(D, -1.02, -.58, y + .78, y + 1.2, -.22, .22, PL(s.R.pick(("#c8332c", "#e9e6dc", "#2f6db0"))), skip="")
        s.fences.append([round(x, 2), round(z, 2), .45, round(y - .5, 2), round(y + 1.8, 2)])
    def alley_item(s, x, z, y, t, n, k):
        """골목 벽 앞 살림살이. n = 벽에서 길 쪽. 0 오토바이 · 1 자전거 · 2 가스통 · 3 쓰레기봉투 · 4 플라스틱 상자 · 5 장독 · 6 폐지 손수레 · 7 의자"""
        fr = Fr((x, z), t, n); m = s.D; R = s.R; r = .4; yaw = fr.yaw()
        if k == 0: s.scooter(x, z, y, yaw + R.u(-.15, .15) + (math.pi if R.ch(.5) else 0)); return
        if k == 1: s.bicycle(x, z, y, yaw + R.u(-.1, .1) + (math.pi if R.ch(.5) else 0)); r = .35
        elif k == 2:
            for j in range(2): q = fr.uv(-.2 + .4 * j, -.05); c = PL("#8f9894"); cone_(m, q[0], q[1], y, .17, .17, .9, c, n=9); cone_(m, q[0], q[1], y + .9, .17, .06, .14, c, n=9); cone_(m, q[0], q[1], y + 1.02, .1, .1, .12, PL("#6d7672"), n=7)
        elif k == 3:
            for j in range(3 + R.i(3)): q = fr.uv(R.u(-.5, .5), R.u(-.15, .15)); rr = R.u(.18, .28); c = PL(R.pick(("#e9e4ea", "#f0ede4", "#d8b8c4", "#dfe6da", "#3a3d40"))); cone_(m, q[0], q[1], y, rr * .9, rr, rr * .7, c, n=7); cone_(m, q[0], q[1], y + rr * .7, rr, rr * .2, rr * .7, shade(c, .05), n=7); cone_(m, q[0], q[1], y + rr * 1.4, rr * .2, rr * .3, .06, c, n=5)
            r = .5
        elif k == 4: [fr.box(m, -.25 + R.u(-.03, .03), .25, y + .3 * j, y + .3 * j + .27, -.18, .18, PL(R.pick(("#c8332c", "#2f6db0", "#e0b03a", "#3f8a5a")))) for j in range(2 + R.i(3))]
        elif k == 5:
            for j in range(3): q = fr.uv(-.42 + .42 * j, R.u(-.06, .06)); rr = (.2, .24, .17)[j]; c = M("#5a3a2c", "plain"); cone_(m, q[0], q[1], y, rr * .62, rr, rr * 1.1, c, n=9); cone_(m, q[0], q[1], y + rr * 1.1, rr, rr * .72, rr * .8, c, n=9); cone_(m, q[0], q[1], y + rr * 1.9, rr * .82, rr * .1, rr * .28, shade(c, .15), n=9)
            r = .6
        elif k == 6:
            fr.box(m, -.8, .8, y + .42, y + .48, -.32, .32, PL("#6d7478")); [s.wheel(m, Fr(fr.uv(0, a), fr.t, fr.n), -.1, y, .26, .06, 9) for a in (-.36, .36)]; m.beam(tuple(fr.p(.8, y + .45, -.25)), tuple(fr.p(1.35, y + .8, -.25)), .035, .035, PL("#6d7478")); m.beam(tuple(fr.p(.8, y + .45, .25)), tuple(fr.p(1.35, y + .8, .25)), .035, .035, PL("#6d7478")); m.beam(tuple(fr.p(1.35, y + .8, -.25)), tuple(fr.p(1.35, y + .8, .25)), .035, .035, PL("#6d7478")); yy = y + .48
            for j in range(4): h = R.u(.12, .24); fr.box(m, -.75 + R.u(0, .1), .7 - R.u(0, .1), yy, yy + h, -.3, .3, PL(R.pick(("#b08a5c", "#a27c4e", "#c0a070")))); yy += h
            r = .75
        else: c = PL(R.pick(("#2f6db0", "#c8332c", "#8a5a3a", "#3c8a55"))); fr.box(m, -.21, .21, y + .40, y + .45, -.21, .21, c); fr.box(m, -.21, .21, y + .45, y + .86, -.21, -.17, c); [fr.box(m, a, a + .04, y, y + .40, b, b + .04, c) for a in (-.21, .17) for b in (-.21, .17)]; r = .3
        s.fences.append([round(x, 2), round(z, 2), r, round(y - .5, 2), round(y + 1.6, 2)])
    def figure(s, x, z, y, face, col, hat=None, pose="stand", h=1.62, tone=("#8a6a48", "#6f5236")):
        """청동 느낌의 사람 모양(어림한 우리 모형): 치마나 두루마기 자락, 몸통, 팔, 머리. pose: stand · sit · bow"""
        m = s.G; c, d = PL(col), PL(tone[1]); f = np.asarray(face, float); fr = Fr((x, z), np.array([f[1], -f[0]]), f); k = h / 1.62; sit = pose == "sit"; b = y; H0 = .42 * k if sit else .86 * k; lean = .16 if pose == "bow" else .05
        P = lambda a, u, w=0.: fr.uv(a, w); prof = ([(.40, 0), (.42, .16), (.34, .36), (.22, .44)] if sit else [(.27, 0), (.25, .3), (.20, .62), (.165, .86)])
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]): q = fr.uv(0, 0); cone_(m, q[0], q[1], b + y0 * k, r0 * k, r1 * k, (y1 - y0) * k, c, n=10)
        q0 = np.array(fr.p(0, b + H0, 0)); q1 = np.array(fr.p(0, b + H0 + .52 * k, lean)); n = 10; rs = ((.17, 0), (.20, .4), (.205, .75), (.11, 1.0))
        for (r0, t0), (r1, t1) in zip(rs[:-1], rs[1:]): o = q0 + (q1 - q0) * t0; e = q0 + (q1 - q0) * t1; cone_(m, o[0], o[2], o[1], r0 * k, r1 * k, e[1] - o[1], c, n=n)
        hd = q1 + np.array([f[0] * .04, .15 * k, f[1] * .04]); sk = PL(tone[0])
        for (r0, a0), (r1, a1) in zip(((.055, -.12), (.10, -.06), (.115, .02), (.095, .09)), ((.10, -.06), (.115, .02), (.095, .09), (.02, .135))): cone_(m, hd[0], hd[2], hd[1] + a0 * k, r0 * k, r1 * k, (a1 - a0) * k, sk, n=9)
        for sg in (-1, 1):
            sh = np.array(fr.p(sg * .20 * k, b + H0 + .44 * k, lean * .8)); el = np.array(fr.p(sg * .27 * k, b + H0 + .20 * k, lean + .12)); hn = np.array(fr.p(sg * .13 * k, b + H0 + .16 * k, lean + .36)); m.beam(tuple(sh), tuple(el), .10 * k, .10 * k, c); m.beam(tuple(el), tuple(hn), .085 * k, .085 * k, c); m.box((hn[0], hn[1] - .04, hn[2]), (.09, .08, .09), sk)
        if hat == "cone": cone_(m, hd[0], hd[2], hd[1] + .05 * k, .30 * k, .02, .20 * k, d, n=12)
        elif hat == "bun": cone_(m, hd[0], hd[2], hd[1] + .06 * k, .10 * k, .06 * k, .12 * k, d, n=8); q = hd - np.array([f[0], 0, f[1]]) * .09; cone_(m, q[0], q[2], q[1] + .02, .065, .05, .10, d, n=7)
        elif hat == "wrap": cone_(m, hd[0], hd[2], hd[1] + .0 * k, .125 * k, .13 * k, .07 * k, PL("#a98a5c"), n=9); cone_(m, hd[0], hd[2], hd[1] + .07 * k, .13 * k, .03, .09 * k, PL("#a98a5c"), n=9)
        s.fences.append([round(float(x), 2), round(float(z), 2), .38, round(y - 1, 2), round(y + 2.2, 2)])
    def cone(s, x, z, y): cone_(s.D, x, z, y + .03, .19, .04, .70, PL("#e0562b"), n=6); cone_(s.D, x, z, y + .34, .137, .107, .14, PL("#f2f2ee"), n=6); Fr((x, z), (1, 0)).box(s.D, -.2, .2, y, y + .04, -.2, .2, PL("#c94a24"))
    def barricade(s, x, z, y, yaw, w=1.8):
        """길 끝의 공사 가림대(주황·흰 줄무늬)"""
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); m = s.G
        for sx in (-1, 1): fr.box(m, sx * (w / 2 - .12) - .03, sx * (w / 2 - .12) + .03, y, y + 1.05, -.03, .03, PL("#d9dad6")); fr.box(m, sx * (w / 2 - .12) - .04, sx * (w / 2 - .12) + .04, y, y + .06, -.35, .35, PL("#8a8d8c"))
        for yy in (.55, .85):
            n = 5
            for k in range(n): a, b = -w / 2 + w * k / n, -w / 2 + w * (k + 1) / n; c = PL("#e0662b" if k % 2 == 0 else "#f3f2ec"); fr.quad(m, [(a, y + yy, .035), (b, y + yy, .035), (b, y + yy + .2, .035), (a, y + yy + .2, .035)], c); fr.quad(m, [(b, y + yy, -.035), (a, y + yy, -.035), (a, y + yy + .2, -.035), (b, y + yy + .2, -.035)], c)


# ── 그늘(하늘이 얼마나 보이는지): 높이 그림에서 여러 방향의 지평선을 재요 ─────────────────────
class Sky:
    def __init__(s, x0, z0, x1, z1, cell=.6):
        s.x0, s.z0, s.c = x0, z0, cell; s.W, s.H = int((x1 - x0) / cell) + 1, int((z1 - z0) / cell) + 1; s.h = np.zeros((s.H, s.W), np.float32)
    def ground(s, hf):
        X, Z = np.meshgrid(s.x0 + (np.arange(s.W) + .5) * s.c, s.z0 + (np.arange(s.H) + .5) * s.c); s.h[:] = hf(X, Z)
    def add(s, ring, top):
        from PIL import Image, ImageDraw
        R = np.asarray(ring); x0, z0 = np.floor((R.min(0) - [s.x0, s.z0]) / s.c).astype(int) - 1; x1, z1 = np.ceil((R.max(0) - [s.x0, s.z0]) / s.c).astype(int) + 1; x0, z0 = max(0, x0), max(0, z0); x1, z1 = min(s.W, x1), min(s.H, z1)
        if x1 <= x0 or z1 <= z0: return
        im = Image.new("L", (x1 - x0, z1 - z0), 0); ImageDraw.Draw(im).polygon([((p[0] - s.x0) / s.c - x0 - .5, (p[1] - s.z0) / s.c - z0 - .5) for p in R], fill=1); k = np.asarray(im, bool); a = s.h[z0:z1, x0:x1]; a[k] = np.maximum(a[k], top)
    def ao(s, P, N, dirs=12, steps=(.8, 1.7, 3.2, 6.0, 11.0, 20.0, 34.0)):
        """점 P (n, 3)·법선 N → 0(가림)~1(트임)"""
        P = P.astype(np.float32); out = np.zeros(len(P), np.float32); tot = np.zeros(len(P), np.float32); up = np.clip(N[:, 1], 0, 1); P = P + N.astype(np.float32) * .12
        for k in range(dirs):
            a = 2 * math.pi * (k + .37) / dirs; dx, dz = math.cos(a), math.sin(a); hor = np.zeros(len(P), np.float32)
            for d in steps:
                i = np.clip(((P[:, 0] + dx * d - s.x0) / s.c).astype(np.int32), 0, s.W - 1); j = np.clip(((P[:, 2] + dz * d - s.z0) / s.c).astype(np.int32), 0, s.H - 1); hor = np.maximum(hor, (s.h[j, i] - P[:, 1] - .05) / d)
            sn = hor / np.sqrt(1 + hor * hor); side = np.clip(N[:, 0] * dx + N[:, 2] * dz, 0, 1)
            w = up * 1.0 + (1 - up) * side; v = up * (1 - sn * sn) + (1 - up) * side * (1 - sn); out += v; tot += w
        return np.where(tot > 1e-3, out / np.maximum(tot, 1e-3), .55)


# ── 저장: 칸으로 나눠 16비트 정수로 ─────────────────────────────────────────────
def _quant(P):
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; st = max((hi - lo).max() / 2, 1e-6) / 32767; return np.round((P - c) / st).astype(np.int16), c, st, hi - lo


def fit_walls(F, hf, G=None):
    """벽을 땅에 맞춰 손봐요: ① 뒤쪽 땅이 창보다 높은 층은 창 없는 벽으로 ② 비탈 아래쪽에 드러난 높은 기초 벽은 쌓은 돌로"""
    n1 = n2 = 0; keep = {ST[k] for k in ("home", "villa", "shopup", "aptf", "aptb", "school", "old", "ware", "church")}; stone = M("#a8a296", "ashlar"); P, UV, S, C = F.P, F.UV, F.S, F.C
    for i in range(len(P)):
        p = P[i]; a, b = np.array([p[0][0], p[0][2]]), np.array([p[1][0], p[1][2]]); L = np.linalg.norm(b - a)
        if L < 1.6 or abs(p[0][1] - p[1][1]) > .02 or abs(p[2][1] - p[3][1]) > .02: continue
        nn, t = out_n(a, b); y0, y1 = p[0][1], p[2][1]; g = [hf(*(a + t * L * u + nn * .45)) for u in (.12, .5, .88)]; u0, v0, w, ch = UV[i][0]
        if S[i][0] in keep and ch > .5:
            k = int(math.floor((max(g) - y0 - .75) / ch)) + 1                    # 땅에 잠긴 층 수
            if max(g) - y0 < .75 or k < 1: continue
            ym = y0 + k * ch; n1 += 1
            if ym >= y1 - .3: S[i] = [0, *S[i][1:]]; continue
            Q = [[p[0][0], ym, p[0][2]], [p[1][0], ym, p[1][2]]]; vm = v0 + k; P.append([p[0], p[1], Q[1], Q[0]]); C.append(C[i]); UV.append([UV[i][0], UV[i][1], [UV[i][2][0], vm, w, ch], [UV[i][3][0], vm, w, ch]]); S.append([0, *S[i][1:]])
            P[i] = [Q[0], Q[1], p[2], p[3]]; UV[i] = [[UV[i][0][0], vm, w, ch], [UV[i][1][0], vm, w, ch], UV[i][2], UV[i][3]]
        elif S[i][0] == 0 and L > 2.5 and C[i][:3] == CONC[:3] and y1 - min(g) > 1.3: C[i] = stone; n2 += 1
    return n1, n2


def pack_facades(F, sky, tile, prefix, packs, nodes, bright=1.0):
    if not F.P: return 0
    P = np.asarray(F.P, float); C = np.asarray([c[:3] for c in F.C], float); T = tags_of(C); UV = np.asarray(F.UV, float); S = np.asarray(F.S, np.uint8); cen = P.mean(1); kx, kz = np.floor(cen[:, 0] / tile).astype(int), np.floor(cen[:, 2] / tile).astype(int)
    e1, e2 = P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]; N = np.cross(e1, e2); bad = np.linalg.norm(N, axis=1) < 1e-9; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    for a, b in sorted(set(zip(kx.tolist(), kz.tolist()))):
        k = np.nonzero((kx == a) & (kz == b) & ~bad)[0]
        if not len(k): continue
        p = P[k].reshape(-1, 3); nn = np.repeat(N[k], 4, 0); A = sky.ao(p + nn * .25 + np.array([0, .15, 0]), nn); sh = (.42 + .58 * np.clip(A, 0, 1) ** .8) * bright; col = np.clip(np.repeat(C[k], 4, 0), 0, 1) ** 2.2 * sh[:, None]
        Q, c, st, size = _quant(p); Cb = np.concatenate([np.round(np.clip(col, 0, 1) * 255).astype(np.uint8), np.repeat(T[k], 4)[:, None]], 1); Nb = np.concatenate([np.round(nn * 127).astype(np.int8), np.zeros((len(p), 1), np.int8)], 1)
        uv = UV[k].reshape(-1, 4); U = np.round(np.stack([uv[:, 0] * 200, uv[:, 1] * 200, uv[:, 2] * 100, uv[:, 3] * 100], 1)).clip(-32767, 32767).astype(np.int16); o = np.arange(len(k)) * 4; I = np.stack([o, o + 1, o + 2, o, o + 2, o + 3], 1).reshape(-1, 3)
        packs.append((Q, Cb, [I], [2], c, st, size, Nb, {"_FAC": U, "_FAS": np.repeat(S[k], 4, 0)})); nodes.append({"name": f"{prefix}-{a}_{b}", "mesh": len(packs) - 1, "translation": c.tolist(), "scale": [st] * 3})
    return len(P) * 2


def pack_mesh(m, sky, tile, prefix, packs, nodes, soft_ground=True):
    if not len(m.i): return 0
    from bake import glossy_mask
    P = np.asarray(m.p, float); I = np.asarray(m.i, np.int64).reshape(-1, 3); C = np.asarray([c[:3] for c in m.c], float); tg = tags_of(C)
    tri = P[I]; n_ = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ok = np.linalg.norm(n_, axis=1) > 1e-8; I, tri = I[ok], tri[ok]; CN = mesh_corner_normals(P, I, m.c); cen = tri.mean(1); kx, kz = np.floor(cen[:, 0] / tile).astype(int), np.floor(cen[:, 2] / tile).astype(int)
    lin = np.clip(C, 0, 1) ** 2.2; tt = tg[I[:, 0]]; gl = glossy_mask(C[I].mean(1)) & (tt == 255)
    for a, b in sorted(set(zip(kx.tolist(), kz.tolist()))):
        k = np.nonzero((kx == a) & (kz == b))[0]; p = P[I[k]].reshape(-1, 3); nn = CN[k].reshape(-1, 3); nn = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; A = np.clip(sky.ao(p, nn), 0, 1); up = nn[:, 1] > .85; sh = np.where(up, .50 + .50 * A ** 1.15, .40 + .60 * A)
        col = lin[I[k]].reshape(-1, 3) * sh[:, None]; Q, c, st, size = _quant(p); Cb = np.concatenate([np.round(np.clip(col, 0, 1) * 255).astype(np.uint8), np.repeat(tt[k], 3)[:, None]], 1); Nb = np.concatenate([np.round(nn * 127).astype(np.int8), np.zeros((len(p), 1), np.int8)], 1)
        _, fi, inv = np.unique(np.concatenate([Q, Cb, Nb], 1).astype(np.int32), axis=0, return_index=True, return_inverse=True); T_ = inv.reshape(-1, 3); g = gl[k]; gs = [x for x in (T_[~g], T_[g]) if len(x)]; mt = [0, 1] if len(gs) == 2 else [1] if g.all() else [0]
        packs.append((Q[fi], Cb[fi], gs, mt, c, st, size, Nb[fi])); nodes.append({"name": f"{prefix}-{a}_{b}", "mesh": len(packs) - 1, "translation": c.tolist(), "scale": [st] * 3})
    return len(I)
