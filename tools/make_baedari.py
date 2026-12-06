"""배다리 헌책방 골목(인천 동구 금곡로)을 코드로 만듭니다. (AI 생성 아님)

금곡로 양쪽의 옛 가게 집들과 그 사이 길을 실제 미터 좌표로 만들었어요.
  북쪽 줄(서 → 동, 모두 남쪽 길을 봐요):
    대창서림·집현전(금곡로 3, 3-1: 빨간 차양, '책' 불빛 간판, 길가 지붕 아래 책장) · 4층 갈색 벽돌 사진관(5)
    · 검은 벽돌 아벨서점(5-1: 회색 차양, 유리문 안 가득한 책장) · [뒤쪽 여인숙 골목으로 들어가는 좁은 길]
    · 2층 문구점(7-1 서쪽)과 그 뒤 3층 집(7) · 3층 붉은 벽돌 가게(7-1 동쪽)
    · 노란 한미서점(9: 노란 2층 앞면, 위 회색 골함석 벽, 세 칸짜리 1층, 둥근 등, 실외기, 빨간 우편함)
    · 회색 돌판 3층 삼성서림(9-1: 꼭대기 한자 띠, 모서리 시계) · 분홍 간판 띠 2층 모퉁이 집(11)
  남쪽 줄: 금곡로 4·6·8·8-1·21 의 2~3층 옛 가게 집들 (사진이 적어 둘레 옛 가게 집들을 본떠 어림했어요)
  길: 아스팔트(가운데 노란 겹줄, 북쪽 가장자리 노란 줄), 보도 블록과 연석, 전봇대·전깃줄, 깃발 단 가로등, CCTV 기둥,
      밖에 내놓은 책 더미·책장·리어카, 손수레, 입간판, 화분. 사람 몇 명.
  뒷면(여인숙 골목 쪽)과 옆면·옥상(물탱크·난간·옥탑·철골 지붕)까지 모두 마감했어요.
  길 양 끝과 뒷골목 바닥은 지도 바탕색으로 서서히 바뀌어 지도에 스며들어요.

참고 자료 (치수·색은 어림값):
  - 건물 바닥 모양·주소: OpenStreetMap way 1366760072~1366760076, 1524876425~1524876427, 1524876435~1524876438,
    1371019274, 금곡로 way 37399500 (© OpenStreetMap 기여자, ODbL)
  - 생김새(모양 참고만 했어요): 한국관광공사 사진(한미서점·아벨서점 앞면, 번지판 '9'·'5-1'),
    서울시 '내 손안에 서울' 2016 기사 사진(집현전·아벨 옆 책방·길가 책장), 굿모닝인천 2022 기사 사진(집현전 빨간 차양),
    위키미디어 공용 '드라마 도깨비 한미서점1·2.jpg'(메이, CC BY-SA 1.0), 브런치 글 사진(한미서점 옆 회색 돌판 건물)
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.63665, 37.47266].
사용: python tools/make_baedari.py assets/baedari/baedari.glb
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, blob, _soft
from figures import standing_person, HAIR, SKIN

C = {k: hexcol(v) for k, v in dict(
    # 한미서점
    yel="#f1cf3c", yel2="#dfba2e", yel3="#f6dc63", metal="#8f969a", metal2="#7d8488", navy="#22344a",
    # 벽돌·돌·회벽
    brick="#8c4b37", brick2="#7a3f2e", dbrick="#433c39", dbrick2="#35302e", pbrick="#7b5545", pbrick2="#6a4639",
    stone="#bab7af", stone2="#a8a59d", joint="#8e8b84", plaster="#e4ddcd", plaster2="#d3cbba", cement="#a9a69f", cement2="#9b988f",
    tile="#dcd8cf", tile2="#cbc6bb", mint="#b9d0c0", pink="#e3a39b", pinkd="#c98278", cream="#efe6cf",
    # 창·문·셔터
    glass="#9fc0cc", glass2="#7fa1ae", glass3="#b6d1d8", alu="#b9bdbe", wframe="#eeeeea", dframe="#3c3f42", bframe="#5b3a26",
    interior="#2b2622", interior2="#3a332c", shelf="#a7784c", shut="#a9adab", shut2="#9a9e9c", shutbox="#8d9190", rail="#7e8281",
    door="#6b4a34", door2="#4e3526", sill="#cfcbc2", curtain="#e9dfc6", curtain2="#d7c3a3",
    # 간판·차양
    red="#b8322b", red2="#9c2822", white="#f4f2ec", blue="#22395c", green="#3f7b55", ochre="#c99a3a", grey="#6f7478",
    # 지붕
    roof="#b5b2aa", roof2="#a3a098", roofg="#6f9b7a", roofg2="#88a78c", cope="#d6d3cb", corr="#868c8f", corr2="#73797c", gcorr="#5f8a6a", gcorr2="#527a5c",
    rcorr="#9a5a44", rcorr2="#874c38", steel="#6d7479", tank="#e6e1d2", tank2="#d4cfbf", stank="#c9cdd0", btank="#4f86b5",
    # 길
    asph="#5f6266", asph2="#55585c", yline="#e2b33c", wline="#ecebe6", walk="#c8c3b9", walk2="#b9b3a8", curb="#a5a29b",
    conc="#b4b0a8", conc2="#a6a29a", man="#45484b", grate="#3a3c3e",
    # 기둥·전선
    pole="#a7a59e", pole2="#8f8d86", wire="#2c2e30", lamp="#3d4448", cctv="#c8452f", flag="#c8323a", flag2="#f1ede4",
    # 물건
    wood="#9a6b42", wood2="#7d5434", cart="#3f6db0", sack="#f0eee8", pot="#a5573a", plant="#4f8a43", plant2="#6aa84f",
    acbody="#e8e8e3", acfan="#4a4e52", gas="#e4b93a", meter="#c9ccc8", mailbox="#c0332b").items()}
BOOKS = [hexcol(c) for c in ("#b03a2e", "#27405f", "#d9a531", "#3d7a52", "#efe9d8", "#7a4b8c", "#c46a2d", "#2f5d5a",
                             "#8e2f3c", "#e3d3a8", "#4b4a46", "#a33b5e")]
MAPBG = hexcol("#fff5e7")                     # 길 끝이 스며드는 색: 게임 조명(푸른 하늘빛·그늘)을 받으면 지도 바탕(#f8f4f0)에 가깝게 보여요
rng = np.random.default_rng(7)


def P3(xz, y): return np.array([xz[0], y, xz[1]], float)
def tone(col, k, amt=0.04):
    h = ((int(k) * 2654435761) & 0xffffffff) / 0xffffffff - 0.5
    return [float(np.clip(c * (1 + amt * h), 0, 1)) for c in col]
def dk(col, f=0.82): return [c * f for c in col]


# ── 다각형 도우미 ─────────────────────────────────────────────────────────────
def earclip(poly):
    """오목한 다각형(x, z)을 삼각형 인덱스로 나눕니다."""
    P = [np.array(p, float) for p in poly]; idx = list(range(len(P))); out = []
    area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    sgn = 1 if area > 0 else -1
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if cross(P[i0], P[i1], P[i2]) * sgn <= 1e-9: continue
            if any(cross(P[i0], P[i1], P[j]) * sgn > 0 and cross(P[i1], P[i2], P[j]) * sgn > 0 and cross(P[i2], P[i0], P[j]) * sgn > 0
                   for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); break
    out.append(tuple(idx)); return out


def fill(m, poly, y, colf):
    for a, b, c in earclip(poly):
        pa, pb, pc = poly[a], poly[b], poly[c]
        m.tri(P3(pa, y), P3(pb, y), P3(pc, y), colf((pa[0] + pb[0] + pc[0]) / 3, (pa[1] + pb[1] + pc[1]) / 3))


def area2(ring):
    return sum(ring[i][0] * ring[(i + 1) % len(ring)][1] - ring[(i + 1) % len(ring)][0] * ring[i][1] for i in range(len(ring)))


def offset_poly(ring, t):
    """다각형을 안쪽으로 t 만큼 줄여요 (모서리는 맞춤 꺾임)."""
    P = [np.array(p, float) for p in ring]; n = len(P); sg = 1 if area2(ring) > 0 else -1; out = []
    for i in range(n):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % n]
        d0 = (p1 - p0) / np.linalg.norm(p1 - p0); d1 = (p2 - p1) / np.linalg.norm(p2 - p1)
        n0 = sg * np.array([-d0[1], d0[0]]); n1 = sg * np.array([-d1[1], d1[0]])
        mm = n0 + n1; mm /= np.linalg.norm(mm)
        out.append(tuple(p1 + mm * t / max(np.dot(mm, n0), 0.35)))
    return out


def edges_out(ring):
    """다각형 변마다 (밖에서 볼 때 왼쪽, 오른쪽) 순서로 돌려줘요."""
    sg = 1 if area2(ring) > 0 else -1; out = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        out.append((a, b) if sg < 0 else (b, a))
    return out


# ── 벽 한 면 좌표계 ───────────────────────────────────────────────────────────
class Fr:
    """a(왼쪽) → b(오른쪽)는 밖에서 볼 때. s = a 에서 오른쪽으로 m, y = 높이, o = 벽에서 바깥으로 m."""
    def __init__(self, a, b):
        self.a = np.array(a, float); v = np.array(b, float) - self.a
        self.L = float(np.linalg.norm(v)); self.d = v / self.L; self.n = np.array([-self.d[1], self.d[0]])
        self.yaw = float(np.arctan2(-self.d[1], self.d[0]))
    def xz(self, s, o=0.0): return self.a + self.d * s + self.n * o
    def p(self, s, y, o=0.0):
        q = self.xz(s, o); return np.array([q[0], y, q[1]])
    def quad(self, m, s0, s1, y0, y1, o, col):
        m.quad(self.p(s0, y0, o), self.p(s1, y0, o), self.p(s1, y1, o), self.p(s0, y1, o), col)
    def box(self, m, s0, s1, y0, y1, o0, o1, col, top=None):
        c = self.xz((s0 + s1) / 2, (o0 + o1) / 2)
        m.box((c[0], y0, c[1]), (s1 - s0, y1 - y0, o1 - o0), col, yaw=self.yaw, top=top)
    def beam(self, m, A, B, w, h, col): m.beam(self.p(*A), self.p(*B), w, h, col)


def disc(m, c, u, v, r, col, seg=10):
    pts = [c + (u * np.cos(t) + v * np.sin(t)) * r for t in np.linspace(0, 2 * np.pi, seg + 1)]
    for k in range(seg): m.tri(c, pts[k], pts[k + 1], col)


def tube(m, a, b, r, col, seg=8, caps=True):
    """a → b 방향 둥근 막대 (바퀴·물탱크 눕힌 것 등)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d)
    u = np.cross(d, [0, 1.0, 0]) if abs(d[1]) < 0.9 else np.cross(d, [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    A = [a + (u * np.cos(t) + v * np.sin(t)) * r for t in ang]; B = [b + (u * np.cos(t) + v * np.sin(t)) * r for t in ang]
    for k in range(seg): m.quad(A[k], A[k + 1], B[k + 1], B[k], col)
    if caps:
        for k in range(seg): m.tri(a, A[k + 1], A[k], col); m.tri(b, B[k], B[k + 1], col)


def wall(m, f, y0, y1, col, holes=(), cw=1.0, ch=0.5, amt=0.05, seed=0, s0=0.0, s1=None, rev=None):
    """벽 면. holes = [(s0, s1, y0, y1, 깊이)] 는 창·문 자리라 비워 두고 둘레에 안쪽 옆면을 붙여요.
    칸마다 색을 조금씩 달리해 벽돌·돌판·회벽 얼룩이 보여요."""
    s1 = f.L if s1 is None else s1
    ss = set(np.round(np.append(np.arange(s0, s1, cw), s1), 4)); yy = set(np.round(np.append(np.arange(y0, y1, ch), y1), 4))
    for h in holes: ss |= {round(h[0], 4), round(h[1], 4)}; yy |= {round(h[2], 4), round(h[3], 4)}
    base = set(np.round(np.append(np.arange(s0, s1, cw), s1), 4))
    yy = sorted(v for v in yy if y0 - 1e-6 <= v <= y1 + 1e-6)
    for j in range(len(yy) - 1):                     # 줄마다 그 높이에 걸린 창 가장자리만 나눠 면 수를 줄여요
        yc = (yy[j] + yy[j + 1]) / 2
        hs = [h for h in holes if h[2] < yc < h[3]]
        ss = set(base)
        for h in hs: ss |= {round(h[0], 4), round(h[1], 4)}
        ss = sorted(v for v in ss if s0 - 1e-6 <= v <= s1 + 1e-6)
        for i in range(len(ss) - 1):
            sc = (ss[i] + ss[i + 1]) / 2
            if any(h[0] < sc < h[1] for h in hs): continue
            f.quad(m, ss[i], ss[i + 1], yy[j], yy[j + 1], 0, tone(col, int(sc / cw * 1.7 + 3) * 131 + int(yc / ch) * 17 + seed * 7919, amt))
    rc = rev or dk(col, 0.8)
    for h in holes:
        a0, a1, b0, b1, dep = h[:5]
        if a0 < s0 - 1e-6 or a1 > s1 + 1e-6 or b0 < y0 - 1e-6 or b1 > y1 + 1e-6 or dep <= 0: continue
        for (sa, ya, sb, yb) in ((a0, b0, a1, b0), (a1, b0, a1, b1), (a1, b1, a0, b1), (a0, b1, a0, b0)):
            m.quad(f.p(sa, ya), f.p(sb, yb), f.p(sb, yb, -dep), f.p(sa, ya, -dep), rc)


# ── 창·문·가게 앞면 ─────────────────────────────────────────────────────────────
def window(m, f, s0, s1, y0, y1, dep=0.16, frame=None, panes=2, grille=None, sill=None, curtain=None, seed=0, top=0, vbars=None):
    """미닫이 창: 안쪽 유리(일부는 커튼), 알루미늄 틀·가운데 살, 창턱, (있으면) 방범창 살."""
    frame = frame or C["alu"]; w = s1 - s0
    for k in range(panes):
        a, b = s0 + w * k / panes, s0 + w * (k + 1) / panes
        if curtain is not None and (k + seed) % 2 == 0: col = tone(curtain, seed * 7 + k, 0.06)
        else: col = tone(C["glass"] if (seed + k) % 3 else C["glass2"], seed * 11 + k, 0.06)
        f.quad(m, a, b, y0, y1, -dep, col)
    t = 0.06; o0, o1 = -dep, -dep + 0.07
    f.box(m, s0, s1, y0, y0 + t, o0, o1, frame); f.box(m, s0, s1, y1 - t, y1, o0, o1, frame)
    f.box(m, s0, s0 + t, y0, y1, o0, o1, frame); f.box(m, s1 - t, s1, y0, y1, o0, o1, frame)
    for k in range(1, panes):
        s = s0 + w * k / panes; f.box(m, s - 0.035, s + 0.035, y0, y1, o0, o1 + 0.02, frame)
    if top:                                                                          # 위쪽 채광 칸
        f.box(m, s0, s1, y1 - top - 0.03, y1 - top + 0.03, o0, o1, frame)
    if sill is not False:
        f.box(m, s0 - 0.06, s1 + 0.06, y0 - 0.07, y0, -0.02, 0.07, sill or C["sill"])
    if grille is not None:                                                           # 방범창
        gap = 0.13; n = max(2, int(w / gap))
        for k in range(n + 1):
            s = s0 + 0.03 + (w - 0.06) * k / n; f.quad(m, s - 0.012, s + 0.012, y0 + 0.02, y1 - 0.02, 0.09, grille)
        for y in (y0 + 0.04, y1 - 0.06, (y0 + y1) / 2): f.box(m, s0, s1, y, y + 0.03, 0.06, 0.1, grille)
        for s in (s0, s1): f.box(m, s - 0.02, s + 0.02, y0, y1, 0.0, 0.1, grille)


def door(m, f, s0, s1, y0, y1, col, dep=0.14, frame=None, glass=False, handle=None, panel=True):
    frame = frame or dk(col, 0.7)
    f.quad(m, s0, s1, y0, y1, -dep, col)
    if glass:
        f.quad(m, s0 + 0.12, s1 - 0.12, y0 + (y1 - y0) * 0.45, y1 - 0.12, -dep + 0.01, C["glass2"])
    elif panel:
        for (a, b) in ((0.15, 0.45), (0.55, 0.88)):
            f.quad(m, s0 + 0.12, s1 - 0.12, y0 + (y1 - y0) * a, y0 + (y1 - y0) * b, -dep + 0.012, tone(col, 5, 0.12))
    f.box(m, s0, s1, y1 - 0.06, y1, -dep, -dep + 0.06, frame)
    f.box(m, s0, s0 + 0.06, y0, y1, -dep, -dep + 0.06, frame); f.box(m, s1 - 0.06, s1, y0, y1, -dep, -dep + 0.06, frame)
    hs = s1 - 0.14 if (s1 - s0) < 1.2 else (s0 + s1) / 2 + 0.06
    f.box(m, hs - 0.02, hs + 0.02, y0 + 0.95, y0 + 1.1, -dep, -dep + 0.06, handle or C["alu"])


def shop(m, f, s0, s1, y0, y1, dep=0.42, frame=None, kick=0.45, doors=(), books=True, transom=0.36, mull=0.95,
         back=None, goods=None, seed=0):
    """가게 앞면: 안쪽 어두운 바탕에 책장(칸마다 책 묶음 색), 앞쪽 틀·세로살·아래 굽판·위 채광 유리, 문짝."""
    frame = frame or C["alu"]; back = back or C["interior"]; r = np.random.default_rng(seed + 101)
    f.quad(m, s0, s1, y0, y1, -dep, back)
    top = y1 - transom
    def in_door(s): return any(a - 0.02 <= s <= b + 0.02 for a, b in doors)
    if books:
        yb = y0 + kick
        while yb < top - 0.3:
            f.box(m, s0 + 0.02, s1 - 0.02, yb - 0.03, yb, -dep, -dep + 0.3, tone(C["shelf"], int(yb * 10), 0.08))  # 선반
            s = s0 + 0.04
            while s < s1 - 0.08:
                w = r.uniform(0.12, 0.42); e = min(s + w, s1 - 0.04)
                if not in_door((s + e) / 2):
                    h = r.uniform(0.2, 0.31); col = tone(BOOKS[r.integers(len(BOOKS))], int(r.integers(999)), 0.12)
                    f.quad(m, s, e, yb, min(yb + h, top - 0.02), -dep + 0.27, col)
                s = e + r.uniform(0.0, 0.04)
            yb += 0.38
        for k in range(int((s1 - s0) / 1.1) + 1):                                          # 책장 세로판
            s = s0 + 0.04 + k * 1.1
            if s < s1 - 0.05 and not in_door(s): f.box(m, s, s + 0.035, y0 + kick - 0.05, top, -dep, -dep + 0.3, C["shelf"])
    elif goods is not None:
        for k in range(int((s1 - s0) / 0.35)):
            s = s0 + 0.1 + k * 0.35
            if not in_door(s): f.quad(m, s, s + 0.28, y0 + kick + 0.1 + (k % 3) * 0.12, y0 + kick + 0.55 + (k % 2) * 0.3, -dep + 0.25,
                                      tone(goods[k % len(goods)], k, 0.1))
    for a, b in doors:                                                                     # 문짝 (아래 막힘판 + 유리)
        f.quad(m, a, b, y0, top, -0.16, C["interior2"])
        f.box(m, a, b, y0, y0 + 0.18, -0.18, -0.1, frame)
        f.box(m, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, y0 + 0.9, y0 + 1.2, -0.12, -0.05, C["steel"])
    fo0, fo1 = -0.2, -0.1
    f.box(m, s0, s1, y0, y0 + kick, fo0 - 0.04, fo1, tone(frame, 3, 0.06))                # 굽판
    f.box(m, s0, s1, top - 0.04, top + 0.04, fo0, fo1, frame)
    f.box(m, s0, s1, y1 - 0.06, y1, fo0, fo1, frame)
    f.quad(m, s0, s1, top + 0.04, y1 - 0.06, fo0 + 0.02, C["glass3"])                      # 위 채광 유리
    n = max(1, int(round((s1 - s0) / mull)))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n; f.box(m, s - 0.035, s + 0.035, y0, y1, fo0, fo1, frame)
    for a, b in doors:
        for s in (a, b): f.box(m, s - 0.035, s + 0.035, y0, y1, fo0, fo1, frame)


def shutter(m, f, s0, s1, y0, y1, low=None, col=None, col2=None, box=True):
    """말아 올리는 셔터: 위에 상자, 양옆 레일, 내려온 만큼 골 무늬 판 (low = 셔터 아래 끝 높이)."""
    col, col2 = col or C["shut"], col2 or C["shut2"]
    if box: f.box(m, s0 - 0.06, s1 + 0.06, y1, y1 + 0.34, 0.0, 0.3, C["shutbox"])
    lo = y0 if low is None else low; y = y1; k = 0
    while y > lo + 1e-6:
        yb = max(lo, y - 0.1); f.quad(m, s0, s1, yb, y, 0.07, col if k % 2 == 0 else col2); y = yb; k += 1
    f.box(m, s0, s1, max(0.0, lo - 0.04), lo + 0.02, 0.04, 0.11, C["rail"])      # 바닥 아래로는 내려가지 않게
    for s in (s0 - 0.06, s1): f.box(m, s, s + 0.06, y0, y1, 0.0, 0.1, C["rail"])


def sign(m, f, s0, s1, y0, y1, col, o=0.0, dep=0.13, edge=None, marks=(), inset=0.05):
    """간판판: 테두리 상자 + 앞 판(색) + 무늬 칸(글자 대신 색 덩어리)."""
    f.box(m, s0, s1, y0, y1, o, o + dep, edge or dk(col, 0.75))
    f.quad(m, s0 + inset, s1 - inset, y0 + inset, y1 - inset, o + dep + 0.004, col)
    for (u0, u1, v0, v1, c) in marks:
        f.quad(m, s0 + (s1 - s0) * u0, s0 + (s1 - s0) * u1, y0 + (y1 - y0) * v0, y0 + (y1 - y0) * v1, o + dep + 0.008, c)


def psign(m, f, s, y0, y1, w, col, edge=None, o0=0.15, th=0.2, marks=()):
    """벽에서 길 쪽으로 튀어나온 세로 간판 (양면)."""
    edge = edge or dk(col, 0.7)
    c = f.xz(s, o0 + w / 2); m.box((c[0], y0, c[1]), (th, y1 - y0, w), edge, yaw=f.yaw)
    for sg in (-1, 1):
        ss = s + sg * (th / 2 + 0.005)
        m.quad(f.p(ss, y0 + 0.05, o0 + 0.05), f.p(ss, y0 + 0.05, o0 + w - 0.05), f.p(ss, y1 - 0.05, o0 + w - 0.05), f.p(ss, y1 - 0.05, o0 + 0.05), col)
        for (v0, v1, c2) in marks:
            yy0, yy1 = y0 + (y1 - y0) * v0, y0 + (y1 - y0) * v1; s2 = s + sg * (th / 2 + 0.01)
            m.quad(f.p(s2, yy0, o0 + 0.08), f.p(s2, yy0, o0 + w - 0.08), f.p(s2, yy1, o0 + w - 0.08), f.p(s2, yy1, o0 + 0.08), c2)
    for y in (y0 + 0.15, y1 - 0.15): f.beam(m, (s, y, 0.0), (s, y, o0 + 0.02), 0.05, 0.05, C["steel"])


def awning(m, f, s0, s1, ytop, D, drop, col, col2=None, val=0.26, stripe=0.55, arms=True, cheeks=False, boxed=True):
    """천 차양: 벽(ytop)에서 앞으로 D 나와 drop 만큼 내려오고, 앞에 드림(val)."""
    n = max(1, int(round((s1 - s0) / stripe))) if col2 is not None else 1
    for k in range(n):
        a, b = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n; c = col if (col2 is None or k % 2 == 0) else col2
        m.quad(f.p(a, ytop, 0.03), f.p(b, ytop, 0.03), f.p(b, ytop - drop, D), f.p(a, ytop - drop, D), c)
        m.quad(f.p(a, ytop - drop, D), f.p(b, ytop - drop, D), f.p(b, ytop - drop - val, D), f.p(a, ytop - drop - val, D), dk(c, 0.93))
    if cheeks:
        for s in (s0, s1): m.tri(f.p(s, ytop, 0.03), f.p(s, ytop - drop, D), f.p(s, ytop - drop - val, D), dk(col, 0.88))
    if arms:
        for s in (s0 + 0.25, s1 - 0.25): f.beam(m, (s, ytop - 0.85, 0.04), (s, ytop - drop - 0.03, D - 0.06), 0.035, 0.035, C["steel"])
    f.beam(m, (s0, ytop - drop - 0.02, D - 0.02), (s1, ytop - drop - 0.02, D - 0.02), 0.04, 0.04, C["steel"])
    if boxed: f.box(m, s0 - 0.03, s1 + 0.03, ytop - 0.04, ytop + 0.12, 0.0, 0.17, C["shutbox"])


def ac(m, f, s, y, w=0.78, h=0.58, dep=0.28, o=0.06):
    """에어컨 실외기 (받침 위)."""
    f.box(m, s - w / 2, s + w / 2, y, y + h, o, o + dep, C["acbody"])
    disc(m, f.p(s - w * 0.1, y + h / 2, o + dep + 0.006), np.array([f.d[0], 0, f.d[1]]), np.array([0, 1.0, 0]), h * 0.36, C["acfan"], seg=10)
    f.box(m, s + w * 0.28, s + w * 0.44, y + 0.08, y + h - 0.08, o + dep, o + dep + 0.01, C["meter"])
    for ss in (s - w / 2 + 0.06, s + w / 2 - 0.06): f.beam(m, (ss, y - 0.02, 0.0), (ss, y - 0.02, o + dep), 0.035, 0.035, C["steel"])


def pipe(m, f, s, y0, y1, col=None, o=0.07, w=0.08):
    f.beam(m, (s, y0, o), (s, y1, o), w, w, col or C["cement2"])


def gaspipe(m, f, s0, s1, y, drops=(), meter=True):
    """벽을 따라가는 노란 가스관 (한국 옛 건물에 흔해요)."""
    f.beam(m, (s0, y, 0.06), (s1, y, 0.06), 0.045, 0.045, C["gas"])
    for s in drops:
        f.beam(m, (s, y, 0.06), (s, 0.9, 0.06), 0.045, 0.045, C["gas"])
        if meter: f.box(m, s - 0.16, s + 0.16, 1.0, 1.32, 0.02, 0.17, C["meter"])


def lamp_globe(m, f, s, y, o=0.45):
    f.beam(m, (s, y + 0.25, 0.0), (s, y + 0.25, o), 0.04, 0.04, C["dframe"]); f.beam(m, (s, y + 0.25, o), (s, y + 0.12, o), 0.03, 0.03, C["dframe"])
    q = f.p(s, y, o); blob(m, q[0], q[1], q[2], 0.17, C["white"], seg=8)


def floor_band(m, f, y, col, s0=0.0, s1=None, h=0.16, o=0.06):
    f.box(m, s0, f.L if s1 is None else s1, y, y + h, 0.0, o, col)


def books_pile(m, x, z, y, yaw, n, r, w=0.42, d=0.3, tied=True):
    """끈으로 묶은 헌책 더미 (책 묶음을 층층이)."""
    h = 0.0
    for k in range(n):
        hh = r.uniform(0.18, 0.26); col = tone(BOOKS[r.integers(len(BOOKS))], int(r.integers(999)), 0.1)
        m.box((x, y + h, z), (w * r.uniform(0.85, 1.0), hh, d * r.uniform(0.85, 1.0)), col, yaw=yaw + r.uniform(-0.12, 0.12), top=tone(C["cream"], k, 0.1))
        if tied: m.box((x, y + h + 0.01, z), (0.03, hh, d + 0.02), C["white"], yaw=yaw)
        h += hh
    return h


def bookshelf_out(m, f, s0, s1, y0, h, dep, r, o=0.02, rows=4):
    """벽에 붙여 내놓은 나무 책장 (칸마다 책)."""
    wd = C["wood"]
    f.box(m, s0, s1, y0, y0 + 0.08, o, o + dep, wd)
    for s in (s0, s1 - 0.05): f.box(m, s, s + 0.05, y0, y0 + h, o, o + dep, wd)
    f.quad(m, s0, s1, y0, y0 + h, o + 0.01, C["wood2"])
    for k in range(rows):
        yb = y0 + 0.08 + k * (h - 0.1) / rows
        f.box(m, s0, s1, yb - 0.025, yb, o, o + dep, wd)
        s = s0 + 0.06
        while s < s1 - 0.1:
            w = r.uniform(0.1, 0.3); e = min(s + w, s1 - 0.06)
            f.box(m, s, e, yb, yb + r.uniform(0.18, (h - 0.1) / rows - 0.04), o + 0.03, o + dep - 0.03, tone(BOOKS[r.integers(len(BOOKS))], int(r.integers(999)), 0.1))
            s = e + 0.01
    f.box(m, s0, s1, y0 + h - 0.03, y0 + h, o, o + dep, wd)


# ── 옥상 ─────────────────────────────────────────────────────────────────────
def flat_roof(m, ring, Hr, par, col=None, parcol=None, cope=None, t=0.22):
    """평지붕: 바닥(Hr), 난간벽 안쪽 면, 덮개돌. 난간벽 바깥 면은 벽(wall)이 Hr+par 까지 올라가 만들어요."""
    inner = offset_poly(ring, t); col = col or C["roof"]
    fill(m, inner, Hr, lambda x, z: tone(mix(col, C["roof2"], 0.5 * _soft(x * 3, z * 3, 0.6)), int(x * 2) * 7 + int(z * 2) * 13, 0.04))
    for k in range(len(ring)):
        p, q, pi, qi = ring[k], ring[(k + 1) % len(ring)], inner[k], inner[(k + 1) % len(ring)]
        m.quad(P3(p, Hr + par), P3(q, Hr + par), P3(qi, Hr + par), P3(pi, Hr + par), cope or C["cope"])
        m.quad(P3(pi, Hr + par), P3(qi, Hr + par), P3(qi, Hr), P3(pi, Hr), parcol or C["plaster2"])
    return inner


def water_tank(m, x, z, y, r=0.6, h=1.3, col=None, stand=0.5):
    """옥상 물탱크: 철 받침 위 원통, 뚜껑, 관."""
    col = col or C["tank"]
    for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        m.box((x + dx * r * 0.62, y, z + dz * r * 0.62), (0.07, stand, 0.07), C["steel"])
    m.box((x, y + stand - 0.06, z), (r * 1.5, 0.06, r * 1.5), C["steel"])
    m.cyl((x, z), r, r, y + stand, y + stand + h, col, seg=14, top=tone(col, 3, 0.1))
    for yy in (0.3, 0.7): m.cyl((x, z), r + 0.015, r + 0.015, y + stand + h * yy, y + stand + h * yy + 0.05, dk(col, 0.88), seg=14, cap=False)
    m.cyl((x, z), r * 0.32, r * 0.32, y + stand + h, y + stand + h + 0.07, dk(col, 0.85), seg=10)
    m.beam((x + r, y + stand + 0.2, z), (x + r + 0.25, y + stand + 0.2, z), 0.06, 0.06, C["steel"])
    m.beam((x + r + 0.25, y + stand + 0.2, z), (x + r + 0.25, y + 0.02, z), 0.06, 0.06, C["steel"])


def railing(m, pts, y, h=1.0, col=None, step=1.2, closed=False):
    col = col or C["steel"]; P = [np.array(p, float) for p in pts] + ([np.array(pts[0], float)] if closed else [])
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; L = np.linalg.norm(b - a); n = max(1, int(L / step))
        for i in range(n + 1):
            q = a + (b - a) * i / n; m.box((q[0], y, q[1]), (0.05, h, 0.05), col)
        m.beam(P3(a, y + h), P3(b, y + h), 0.05, 0.05, col); m.beam(P3(a, y + h * 0.5), P3(b, y + h * 0.5), 0.03, 0.03, col)


def stair_hut(m, x, z, y, w, d, h, yaw, wallc, door_col, roofc=None):
    """옥상 계단실: 작은 상자 + 문 + 처마 판."""
    m.box((x, y, z), (w, h, d), wallc, yaw=yaw, top=roofc or C["cope"])
    co, si = np.cos(yaw), np.sin(yaw)
    def L(u, v): return (x + u * co + v * si, z - u * si + v * co)
    a, b = L(-w / 2, d / 2 + 0.01), L(w / 2, d / 2 + 0.01); f = Fr(a, b)
    door(m, f, w * 0.3, w * 0.3 + 0.85, y, y + 1.95, door_col, dep=-0.005, panel=True)
    c = L(0, 0.15); m.box((c[0], y + h, c[1]), (w + 0.3, 0.1, d + 0.5), roofc or C["cope"], yaw=yaw)


def styro_boxes(m, x, z, y, yaw, n, r):
    """옥상 텃밭 스티로폼 상자 (흰 상자 + 푸른 잎)."""
    co, si = np.cos(yaw), np.sin(yaw)
    for k in range(n):
        u = k * 0.62; px, pz = x + u * co, z - u * si
        m.box((px, y, pz), (0.55, 0.3, 0.4), C["white"], yaw=yaw, top=hexcol("#7a5b3e"))
        blob(m, px, y + 0.42, pz, 0.2, C["plant2"] if k % 2 else C["plant"], seg=6)


def steel_gable(m, a, b, c, d, y, rise, col, col2, posts=True):
    """평지붕 위에 덧씌운 철골 박공 지붕 (골함석). a-b-c-d 는 바닥 네모(a-b 가 용마루와 나란한 변)."""
    a, b, c, d = [np.array(p, float) for p in (a, b, c, d)]
    ra, rb = (a + d) / 2, (b + c) / 2; yt = y + rise
    L = np.linalg.norm(b - a); n = max(2, int(L / 0.22))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; cc = col if k % 2 == 0 else col2
        for e0, e1 in ((a, b), (d, c)):
            p0, p1 = e0 + (e1 - e0) * t0, e0 + (e1 - e0) * t1; r0, r1 = ra + (rb - ra) * t0, ra + (rb - ra) * t1
            m.quad(P3(p0, y), P3(p1, y), P3(r1, yt), P3(r0, yt), cc)
    m.beam(P3(ra, yt + 0.03), P3(rb, yt + 0.03), 0.12, 0.08, dk(col, 0.8))
    for e0, e1 in ((a, b), (d, c)): m.beam(P3(e0, y - 0.05), P3(e1, y - 0.05), 0.08, 0.1, dk(col, 0.75))
    if not posts:
        for e0, e1 in ((a, d), (b, c)): m.tri(P3(e0, y), P3(e1, y), P3((e0 + e1) / 2, yt), dk(col, 0.9))
    if posts:
        for p in (a, b, c, d): m.beam(P3(p, y - 0.9), P3(p, y), 0.08, 0.08, C["steel"])
        for e0, e1 in ((a, d), (b, c)):                                                       # 박공 끝 트러스
            r = (e0 + e1) / 2; m.beam(P3(e0, y), P3(r, yt), 0.06, 0.06, C["steel"]); m.beam(P3(e1, y), P3(r, yt), 0.06, 0.06, C["steel"])
            m.beam(P3(r, y), P3(r, yt), 0.05, 0.05, C["steel"]); m.beam(P3(e0, y), P3(e1, y), 0.06, 0.06, C["steel"])


# ── 건물 바닥 모양 (OSM, 앞면이 맞닿게 조금 다듬음) ─────────────────────────────
B3 = [(-53.8, -3.4), (-43.35, -1.0), (-43.4, -11.0), (-53.8, -13.4)]
B5 = [(-43.35, -1.0), (-30.65, 1.25), (-29.9, -7.2), (-41.0, -8.6)]
B5_1 = [(-30.65, 1.25), (-23.0, 2.3), (-22.1, -6.8), (-29.9, -7.2)]
B7W = [(-20.2, 2.7), (-11.5, 3.38), (-11.25, -1.55), (-19.7, -2.0)]
B7 = [(-19.7, -2.0), (-12.4, -1.65), (-12.4, -8.15), (-19.2, -8.2)]
B7E = [(-11.5, 3.38), (-4.5, 4.2), (-3.6, -7.7), (-10.8, -8.1)]
B9 = [(-4.5, 4.2), (4.5, 4.62), (4.05, -7.25), (-3.6, -7.7)]
B9_1 = [(4.5, 4.62), (14.75, 1.75), (14.6, -5.4), (4.1, -6.1)]
B11 = [(14.75, 1.75), (26.3, -1.5), (26.3, -5.3), (14.9, -5.4)]
S4 = [(-51.9, 16.3), (-49.1, 10.2), (-36.8, 14.0), (-37.7, 22.0), (-42.0, 29.0), (-46.7, 25.3)]
S6 = [(-36.8, 14.0), (-26.1, 14.9), (-27.3, 31.4), (-33.9, 30.9), (-37.2, 29.0)]
S8 = [(-26.1, 14.9), (-16.2, 15.9), (-15.9, 37.5), (-27.3, 39.9)]
S8_1 = [(-16.2, 15.9), (-5.5, 16.8), (-4.5, 31.9), (-15.4, 33.3)]
S21 = [(-1.7, 17.7), (1.6, 17.7), (4.0, 19.6), (7.3, 28.6), (-0.7, 31.4), (-3.1, 22.9)]
NORTH_FRONT = [(-53.8, -3.4), (-43.35, -1.0), (-30.65, 1.25), (-23.0, 2.3), (-20.2, 2.7), (-11.5, 3.38), (-4.5, 4.2),
               (4.5, 4.62), (14.75, 1.75), (26.3, -1.5)]
SOUTH_FRONT = [(4.0, 19.6), (1.6, 17.7), (-1.7, 17.7), (-5.5, 16.8), (-16.2, 15.9), (-26.1, 14.9), (-36.8, 14.0), (-49.1, 10.2), (-51.9, 16.3)]


def front_of(ring, i):
    """ring 의 i 번째 변을 밖에서 본 Fr 로."""
    return Fr(*edges_out(ring)[i])


def sides(m, ring, skip, Htop, col, cw=1.6, ch=1.0, amt=0.05, seed=0, deco=None):
    """skip 에 없는 변을 막힌 벽(+ deco 로 창 등)으로 마감합니다. deco(i, f) 가 (구멍 목록, 그리는 함수) 를 돌려줘요."""
    for i, (a, b) in enumerate(edges_out(ring)):
        if i in skip: continue
        f = Fr(a, b)
        holes, after = deco(i, f) if deco else ((), None)
        wall(m, f, 0.0, Htop, col, holes, cw=cw, ch=ch, amt=amt, seed=seed + i)
        if after: after(f)


def back_windows(m, f, floors, col_frame=None, grille=None, seed=0, start=0.9, gap=2.6, w=1.2, h=1.1, door_at=None, skip_ground=False):
    """뒷면·옆면 창 (층마다) — 구멍 목록과 그리는 함수."""
    holes, items = [], []
    for k, (y0, y1) in enumerate(floors):
        if k == 0 and skip_ground: continue
        s = start + (seed % 3) * 0.3
        while s + w < f.L - 0.5:
            wy0 = y0 + (y1 - y0) * 0.35; wy1 = min(wy0 + h, y1 - 0.35)
            if k == 0 and door_at is not None and abs(s - door_at) < 1.6:
                s += gap; continue
            holes.append((s, s + w, wy0, wy1, 0.16)); items.append((s, s + w, wy0, wy1, k))
            s += gap + (seed * 7 + k * 3) % 3 * 0.4
    if door_at is not None and floors:
        holes.append((door_at, door_at + 0.95, 0.0, 2.05, 0.14))
    def draw(_f):
        for i, (a, b, y0, y1, k) in enumerate(items):
            window(m, f, a, b, y0, y1, frame=col_frame, grille=grille if k == 0 or (i + seed) % 3 == 0 else None,
                   curtain=C["curtain"] if (i + seed) % 2 else None, seed=seed + i)
        if door_at is not None: door(m, f, door_at, door_at + 0.95, 0.0, 2.05, C["door"] if seed % 2 else C["grey"])
    return holes, draw


# ── 북쪽 줄 ───────────────────────────────────────────────────────────────────
def b3_daechang_jiphyeonjeon(m):
    """금곡로 3·3-1: 서쪽 대창서림(길가 철 지붕 아래 책장, 빨간 우체통), 동쪽 집현전(빨간 차양, 나무살 윗벽, '책' 불빛 간판)."""
    H, par = 6.9, 0.5; f = front_of(B3, 0); L = f.L; mid = 5.2
    r = np.random.default_rng(31)
    holes = [(0.35, mid - 0.35, 0.0, 2.75, 0.45), (mid + 0.3, L - 0.3, 0.0, 2.8, 0.45),
             (0.8, 2.2, 4.0, 5.3, 0.16), (2.9, 4.3, 4.0, 5.3, 0.16)]
    wall(m, f, 0.0, H + par, C["tile"], holes, s1=mid, cw=0.6, ch=0.3, amt=0.05, seed=3)                  # 대창: 옛 흰 타일
    wall(m, f, 0.0, 3.35, C["pbrick"], [h for h in holes if h[0] > mid], s0=mid, cw=0.5, ch=0.25, amt=0.12, seed=4)   # 집현전 1층 옆 벽돌 타일
    # 집현전 윗벽: 세로 나무살
    f.quad(m, mid, L, 3.35, H + par, -0.02, C["wood2"])
    for k, s in enumerate(np.arange(mid + 0.05, L - 0.05, 0.16)):
        f.box(m, s, s + 0.1, 3.35, H + par, -0.02, 0.05, tone(C["wood"], k, 0.12))
    floor_band(m, f, 3.3, C["cement"], s1=mid)
    shop(m, f, 0.35, mid - 0.35, 0.0, 2.75, doors=[(2.1, 3.0)], frame=C["alu"], seed=31)
    shop(m, f, mid + 0.3, L - 0.3, 0.0, 2.8, doors=[(mid + 2.2, mid + 3.1)], frame=C["dframe"], seed=32)
    for k, (a, b) in enumerate(((0.8, 2.2), (2.9, 4.3))):
        window(m, f, a, b, 4.0, 5.3, frame=C["alu"], grille=C["wframe"], curtain=C["curtain2"], seed=k)
    sign(m, f, 0.3, mid - 0.3, 2.95, 3.55, C["white"], o=0.05, marks=[(0.06, 0.2, 0.15, 0.85, C["blue"]), (0.26, 0.9, 0.3, 0.7, C["navy"])])
    awning(m, f, mid + 0.15, L - 0.15, 3.2, 1.15, 0.45, C["red"], val=0.32, boxed=False, arms=False, cheeks=True)
    psign(m, f, mid + 0.4, 3.6, 4.4, 0.65, C["white"], edge=C["wood2"], marks=[(0.2, 0.8, C["red"])])            # '책' 불빛 간판
    sign(m, f, mid + 1.2, L - 0.4, 3.62, 3.95, C["red2"], o=0.06, dep=0.06, marks=[(0.1, 0.9, 0.35, 0.65, C["cream"])])
    # 대창: 길가로 내민 철 지붕(골함석) + 기둥 + 아래 책장
    for k in range(int((mid - 0.2) / 0.2)):
        s0 = 0.1 + k * 0.2; cc = C["corr"] if k % 2 == 0 else C["corr2"]
        m.quad(f.p(s0, 3.25, 0.0), f.p(s0 + 0.2, 3.25, 0.0), f.p(s0 + 0.2, 2.95, 1.9), f.p(s0, 2.95, 1.9), cc)
    for s in (0.2, mid - 0.3):
        f.box(m, s, s + 0.08, 0.14, 2.95, 1.8, 1.88, C["steel"])
    f.beam(m, (0.1, 2.93, 1.84), (mid - 0.1, 2.93, 1.84), 0.08, 0.1, C["steel"])
    bookshelf_out(m, f, 0.4, 2.0, 0.14, 1.7, 0.32, r, o=0.02)
    bookshelf_out(m, f, 3.1, mid - 0.45, 0.14, 1.7, 0.32, r, o=0.02)
    q = f.xz(1.2, 1.5); m.box((q[0], 0.14, q[1]), (0.5, 0.55, 0.45), C["wood"], yaw=f.yaw, top=C["wood2"])         # 책 상자 단
    for k in range(3): books_pile(m, *f.xz(0.95 + k * 0.32, 1.5), 0.69, f.yaw, 2, r, w=0.28, d=0.36, tied=False)
    # 빨간 우체통 (연석 가까이)
    q = f.xz(4.6, 1.75); m.box((q[0], 0.14, q[1]), (0.12, 0.7, 0.12), C["dframe"], yaw=f.yaw)
    m.box((q[0], 0.84, q[1]), (0.48, 0.62, 0.4), C["mailbox"], yaw=f.yaw); m.cyl((q[0], q[1]), 0.25, 0.22, 1.46, 1.56, C["mailbox"], seg=10)
    # 집현전 길가 헌책 묶음
    for k, s in enumerate(np.arange(mid + 0.6, L - 0.6, 0.62)):
        if mid + 2.0 < s < mid + 3.3: continue
        books_pile(m, *f.xz(s, 0.45 + (k % 2) * 0.35), 0.14, f.yaw, 3 + k % 3, r)
    q = f.xz(mid + 3.9, 0.9); m.box((q[0], 0.14, q[1]), (0.9, 0.7, 0.5), C["wood2"], yaw=f.yaw, top=C["wood"])
    for k in range(4): books_pile(m, *f.xz(mid + 3.6 + k * 0.2, 0.9), 0.84, f.yaw, 1, r, w=0.18, d=0.3, tied=False)
    ac(m, f, mid - 0.9, 5.7); ac(m, f, mid + 1.0, 5.85, w=0.7)
    pipe(m, f, mid, 0.0, H + par, col=C["cement2"]); gaspipe(m, f, 0.2, mid - 0.2, 3.62, drops=())
    # 옆면·뒷면
    def deco(i, ff):
        if i == 1: return back_windows(m, ff, [(3.3, H)], seed=5, start=3.0)
        if i == 2: return back_windows(m, ff, [(0, 3.3), (3.3, H)], grille=C["alu"], seed=6, start=1.2, door_at=4.0)
        if i == 3: return back_windows(m, ff, [(0, 3.3), (3.3, H)], seed=7, start=1.5, skip_ground=True)
        return (), None
    sides(m, B3, {0}, H + par, C["cement"], seed=30, deco=deco)
    inner = flat_roof(m, B3, H, par, parcol=C["plaster2"])
    steel_gable(m, (-52.6, -5.0), (-45.0, -3.2), (-45.3, -10.6), (-52.8, -12.2), H + 0.9, 1.2, C["corr"], C["corr2"])
    water_tank(m, -51.6, -11.3, H, r=0.55, h=1.1, col=C["tank"])


def b5_photo_studio(m):
    """금곡로 5: 4층 갈색 벽돌 사진관 (긴 창, 튀어나온 세로 간판, 1층 두 가게)."""
    H, par = 12.4, 0.7; f = front_of(B5, 0); L = f.L
    fl = [(0, 3.5), (3.5, 6.5), (6.5, 9.4), (9.4, H)]
    holes = [(0.35, 5.6, 0.0, 2.8, 0.42), (6.2, L - 0.4, 0.0, 2.8, 0.42)]
    wins = []
    for k, (y0, y1) in enumerate(fl[1:]):
        for (a, b) in ((0.8, 3.6), (4.4, 7.2), (8.0, 10.8)) if k < 2 else ((0.8, 3.2), (4.4, 6.4), (8.0, 10.8)):
            wins.append((a, b, y0 + 0.85, y1 - 0.45)); holes.append((a, b, y0 + 0.85, y1 - 0.45, 0.18))
    wall(m, f, 0.0, H + par, C["pbrick"], holes, cw=0.45, ch=0.22, amt=0.13, seed=51)
    for y in (3.45, 6.45, 9.35): floor_band(m, f, y, C["cement"], h=0.14, o=0.04)
    f.box(m, 0.0, L, H + par - 0.12, H + par + 0.05, -0.05, 0.08, C["cope"])
    for i, (a, b, y0, y1) in enumerate(wins):
        window(m, f, a, b, y0, y1, frame=C["wframe"], panes=3, curtain=C["curtain"] if i % 3 == 1 else None, seed=i + 3, top=0.35)
    shop(m, f, 0.35, 5.6, 0.0, 2.8, doors=[(4.2, 5.2)], books=False, goods=[C["cream"], C["ochre"], C["white"], C["grey"]], seed=51)
    shop(m, f, 6.2, L - 0.4, 0.0, 2.8, doors=[(6.5, 7.5)], books=False, goods=[C["white"], C["blue"], C["cream"]], frame=C["dframe"], seed=52)
    awning(m, f, 0.3, 5.65, 3.2, 0.9, 0.4, hexcol("#2e5a5a"), hexcol("#e9e6dc"), stripe=0.6, val=0.25)
    sign(m, f, 6.1, L - 0.3, 2.98, 3.42, C["navy"], o=0.04, marks=[(0.08, 0.7, 0.3, 0.7, C["glass3"]), (0.76, 0.94, 0.25, 0.75, C["white"])])
    psign(m, f, L - 0.6, 4.2, 8.6, 0.75, C["white"], edge=C["grey"], marks=[(0.05, 0.25, C["green"]), (0.3, 0.95, C["navy"])])
    ac(m, f, 4.0, 3.75); ac(m, f, 7.6, 6.7); ac(m, f, 3.95, 9.6, w=0.7)
    pipe(m, f, 0.15, 0.0, H + par); pipe(m, f, L - 0.15, 0.0, H + par)
    gaspipe(m, f, 0.3, L - 0.3, 3.3, drops=(5.9,))
    def deco(i, ff):
        if i == 1: return back_windows(m, ff, fl[3:], seed=51, start=1.6, w=1.0)
        if i == 2: return back_windows(m, ff, fl, grille=C["alu"], seed=52, start=1.0, door_at=2.0)
        if i == 3: return back_windows(m, ff, fl[2:], seed=53, start=1.8, w=1.0, h=1.0)
        return (), None
    sides(m, B5, {0}, H + par, C["pbrick2"], cw=0.9, ch=0.45, amt=0.1, seed=50, deco=deco)
    flat_roof(m, B5, H, par, col=C["roofg"], parcol=C["cement"])                 # 초록 방수 페인트 옥상
    railing(m, offset_poly(B5, 0.3)[:2], H + par, h=0.9)
    stair_hut(m, -38.0, -5.6, H, 2.6, 2.4, 2.4, Fr(B5[0], B5[1]).yaw, C["plaster"], C["grey"])
    water_tank(m, -34.0, -5.8, H, r=0.7, h=1.4, col=C["btank"])
    styro_boxes(m, -41.0, -2.6, H, Fr(B5[0], B5[1]).yaw, 5, rng)
    m.box((-34.5, H, -1.6), (1.6, 0.05, 0.05), C["steel"]); m.box((-35.3, H, -1.6), (0.05, 1.5, 0.05), C["steel"]); m.box((-33.7, H, -1.6), (0.05, 1.5, 0.05), C["steel"])
    m.beam((-35.3, H + 1.45, -1.6), (-33.7, H + 1.45, -1.6), 0.03, 0.03, C["steel"])                    # 빨랫줄 받침


def b5_1_abel(m):
    """금곡로 5-1 아벨서점: 검은 벽돌 3층, 1층은 가운데 돌기둥 양쪽으로 책장이 가득한 유리문, 회색 차양, 흰 간판 띠."""
    H, par = 9.6, 0.6; f = front_of(B5_1, 0); L = f.L
    holes = [(0.25, 3.55, 0.0, 2.85, 0.45), (4.05, L - 0.45, 0.0, 2.85, 0.45),
             (0.7, 3.4, 4.25, 5.75, 0.18), (4.2, 7.0, 4.25, 5.75, 0.18), (0.9, 3.0, 7.1, 8.5, 0.18), (4.4, 6.6, 7.1, 8.5, 0.18)]
    wall(m, f, 3.6, H + par, C["dbrick"], [h for h in holes if h[2] > 3], cw=0.42, ch=0.2, amt=0.16, seed=55)
    wall(m, f, 0.0, 3.6, C["plaster"], [h for h in holes if h[2] < 1], cw=0.8, ch=0.6, amt=0.04, seed=56)
    f.box(m, 3.55, 4.05, 0.0, 2.95, 0.0, 0.08, C["stone2"])                                             # 가운데 돌기둥
    f.box(m, L - 0.45, L, 0.0, H + par, 0.0, 0.1, C["white"])                                           # 오른쪽 흰 기둥
    shop(m, f, 0.25, 3.55, 0.0, 2.85, doors=[(1.4, 2.35)], frame=C["alu"], seed=55, mull=1.1)
    shop(m, f, 4.05, L - 0.45, 0.0, 2.85, doors=[], frame=C["alu"], seed=56, mull=1.1)
    for i, (a, b, y0, y1, _) in enumerate(holes[2:]):
        window(m, f, a, b, y0, y1, frame=C["bframe"], panes=2, curtain=C["curtain"] if i % 2 else None, seed=i + 9, sill=C["cement"])
    awning(m, f, 0.1, L - 0.35, 3.05, 1.05, 0.32, C["grey"], val=0.22)
    sign(m, f, 0.1, 1.45, 3.15, 3.85, C["white"], o=0.04, marks=[(0.04, 0.42, 0.08, 0.92, C["blue"]), (0.45, 0.96, 0.08, 0.92, C["red"])])
    sign(m, f, 1.6, 5.4, 3.3, 3.65, C["cream"], o=0.03, dep=0.06, marks=[(0.1, 0.9, 0.3, 0.7, C["dbrick2"])])
    sign(m, f, 5.6, L - 0.5, 3.15, 3.85, C["white"], o=0.04, marks=[(0.1, 0.9, 0.55, 0.75, C["navy"]), (0.2, 0.8, 0.25, 0.42, C["grey"])])
    for s in (0.6, 4.2): f.beam(m, (s, 3.95, 0.0), (s, 3.85, 0.4), 0.05, 0.05, C["dframe"]); q = f.p(s, 3.82, 0.42); m.box((q[0], q[1] - 0.12, q[2]), (0.22, 0.14, 0.16), C["dframe"], yaw=f.yaw)
    pipe(m, f, L - 0.25, 0.0, H + par, col=C["cement"]); pipe(m, f, L - 0.6, 0.0, 3.4, col=C["cement"], w=0.05)
    ac(m, f, 7.0, 6.3, w=0.7)
    r = np.random.default_rng(55)
    for k, s in enumerate(np.arange(0.5, L - 0.7, 0.55)):                                              # 차양 아래 헌책 더미
        if 1.3 < s < 2.4: continue
        books_pile(m, *f.xz(s, 0.35 + (k % 2) * 0.3), 0.14, f.yaw, 2 + k % 3, r)
    q = f.xz(3.8, 1.45); m.box((q[0], 0.14, q[1]), (0.12, 1.6, 0.45), C["white"], yaw=f.yaw + 0.25)     # 세워 둔 간판
    f.box(m, 3.72, 3.88, 0.6, 1.6, 1.25, 1.3, C["red"])
    def deco(i, ff):
        if i == 1: return back_windows(m, ff, [(0, 3.5), (3.5, 6.6), (6.6, H)], grille=C["alu"], seed=57, start=0.9, door_at=3.0)
        if i == 2: return back_windows(m, ff, [(3.5, 6.6), (6.6, H)], seed=58, start=2.0, w=1.0)
        return (), None
    sides(m, B5_1, {0}, H + par, C["dbrick2"], cw=0.9, ch=0.4, amt=0.12, seed=54, deco=deco)
    flat_roof(m, B5_1, H, par, parcol=C["cement"])
    water_tank(m, -25.0, -4.6, H, r=0.55, h=1.2, col=C["stank"])
    for x, z in ((-28.0, -5.6), (-27.0, -5.5)): m.box((x, H, z), (0.8, 0.6, 0.35), C["acbody"])


def b7_west_and_back(m):
    """금곡로 7-1 서쪽(2층 흰 타일 문구점, 셔터 반쯤 내림)과 뒤의 3층 집(7)."""
    H, par = 6.6, 0.5; f = front_of(B7W, 0); L = f.L
    holes = [(0.3, 3.9, 0.0, 2.7, 0.42), (4.5, L - 0.35, 0.0, 2.7, 0.42), (0.9, 3.3, 3.9, 5.2, 0.16), (5.0, 7.6, 3.9, 5.2, 0.16)]
    wall(m, f, 0.0, H + par, C["tile"], holes, cw=0.5, ch=0.25, amt=0.05, seed=71)
    floor_band(m, f, 3.25, C["mint"], h=0.5, o=0.06)
    shop(m, f, 0.3, 3.9, 0.0, 2.7, doors=[(2.7, 3.6)], books=False, goods=[C["red"], C["ochre"], C["blue"], C["green"], C["white"], C["pink"]], seed=71)
    shop(m, f, 4.5, L - 0.35, 0.0, 2.7, doors=[(5.0, 5.9)], books=True, frame=C["dframe"], seed=72)
    shutter(m, f, 4.5, L - 0.35, 0.0, 2.7, low=1.9)
    awning(m, f, 0.2, 4.0, 3.2, 0.8, 0.35, C["green"], C["white"], stripe=0.5, val=0.22)
    sign(m, f, 4.4, L - 0.25, 3.3, 3.7, C["white"], o=0.08, marks=[(0.1, 0.65, 0.25, 0.75, C["red"])])
    for i, (a, b) in enumerate(((0.9, 3.3), (5.0, 7.6))):
        window(m, f, a, b, 3.9, 5.2, frame=C["alu"], grille=C["wframe"], curtain=C["curtain"], seed=i + 20)
    ac(m, f, 4.2, 4.1, w=0.7); gaspipe(m, f, 0.2, L - 0.2, 2.95, drops=(4.25,)); pipe(m, f, 0.12, 0.0, H + par)
    q = f.xz(1.0, 0.55)                                                                                  # 문구점 앞 진열대
    m.box((q[0], 0.14, q[1]), (1.4, 0.75, 0.5), C["wood"], yaw=f.yaw, top=C["wood2"])
    for k in range(6): f.box(m, 0.4 + k * 0.22, 0.58 + k * 0.22, 0.89, 1.05 + (k % 3) * 0.06, 0.35, 0.75, tone(BOOKS[k * 2 % len(BOOKS)], k, 0.1))
    def deco(i, ff):
        if i == 3: return back_windows(m, ff, [(3.3, H)], seed=73, start=1.0, w=1.0)
        return (), None
    sides(m, B7W, {0}, H + par, C["tile2"], cw=1.2, ch=0.8, seed=70, deco=deco)
    flat_roof(m, B7W, H, par, parcol=C["tile2"])
    styro_boxes(m, -18.6, 1.2, H, f.yaw, 4, rng)
    for k in range(3): m.cyl((-14.5 + k * 0.7, 1.6), 0.22, 0.18, H, H + 0.35, C["pot"], seg=8); blob(m, -14.5 + k * 0.7, H + 0.55, 1.6, 0.26, C["plant"], seg=6)
    # 뒤 3층 집 (7)
    H7, par7 = 9.4, 0.5
    def deco7(i, ff):
        fl = [(0, 3.1), (3.1, 6.2), (6.2, H7)]
        if i == 0: return back_windows(m, ff, fl[2:], seed=74, start=1.2, w=1.3)
        return back_windows(m, ff, fl if i != 1 else fl[1:], grille=C["alu"], seed=75 + i, start=1.0, w=1.1, door_at=2.4 if i == 2 else None)
    sides(m, B7, set(), H7 + par7, C["plaster2"], cw=1.4, ch=0.9, seed=76, deco=deco7)
    for i, (a, b) in enumerate(edges_out(B7)):
        floor_band(m, Fr(a, b), 6.1, C["cement"], h=0.14, o=0.05)
    flat_roof(m, B7, H7, par7, parcol=C["plaster"])
    water_tank(m, -17.6, -6.6, H7, r=0.6, h=1.25, col=C["tank2"])
    stair_hut(m, -14.4, -4.8, H7, 2.2, 2.2, 2.3, f.yaw, C["plaster"], C["door"])


def b7_east(m):
    """금곡로 7-1 동쪽: 3층 붉은 벽돌 (흰 창틀, 층 띠, 1층 나무틀 가게, 흰 현수막 간판)."""
    H, par = 9.5, 0.55; f = front_of(B7E, 0); L = f.L
    holes = [(0.3, L - 0.35, 0.0, 2.8, 0.42), (0.8, 3.1, 4.0, 5.6, 0.18), (3.9, 6.2, 4.0, 5.6, 0.18), (0.8, 3.1, 7.0, 8.5, 0.18), (3.9, 6.2, 7.0, 8.5, 0.18)]
    wall(m, f, 0.0, H + par, C["brick"], holes, cw=0.42, ch=0.2, amt=0.15, seed=81)
    for y in (3.3, 6.35): floor_band(m, f, y, C["cement"], h=0.18, o=0.05)
    f.box(m, 0.0, L, H + par - 0.1, H + par + 0.05, -0.05, 0.08, C["cope"])
    shop(m, f, 0.3, L - 0.35, 0.0, 2.8, doors=[(0.6, 1.55)], frame=C["bframe"], seed=81, mull=0.8)
    for i, (a, b, y0, y1, _) in enumerate(holes[1:]):
        window(m, f, a, b, y0, y1, frame=C["wframe"], panes=2, curtain=C["curtain2"] if i % 2 == 0 else None, seed=i + 30, top=0.3)
    sign(m, f, 0.25, L - 0.3, 2.95, 3.3, C["cream"], o=0.04, dep=0.08, marks=[(0.05, 0.6, 0.2, 0.8, C["green"])])
    sign(m, f, L - 2.1, L - 0.25, 3.45, 4.1, C["white"], o=0.02, dep=0.02, inset=0.0, marks=[(0.1, 0.9, 0.35, 0.65, C["red"])])  # 흰 현수막
    psign(m, f, 0.4, 3.9, 5.8, 0.6, C["white"], edge=C["red2"], marks=[(0.1, 0.9, C["red"])])
    ac(m, f, L - 0.75, 6.75, w=0.72); ac(m, f, 3.5, 3.6)
    pipe(m, f, 0.15, 0.0, H + par); gaspipe(m, f, 0.2, L - 0.2, 3.1, drops=(L - 0.5,))
    for k in range(3): q = f.xz(2.2 + k * 0.55, 0.35); m.cyl((q[0], q[1]), 0.2, 0.16, 0.14, 0.5, C["pot"], seg=8); blob(m, q[0], 0.75, q[1], 0.27, C["plant"] if k % 2 else C["plant2"], seg=6)
    def deco(i, ff):
        fl = [(0, 3.3), (3.3, 6.4), (6.4, H)]
        if i == 1: return back_windows(m, ff, fl[2:], seed=82, start=2.0, w=1.0)
        if i == 3: return back_windows(m, ff, fl[1:], seed=83, start=4.5, w=1.0)
        if i == 2: return back_windows(m, ff, fl, grille=C["alu"], seed=84, start=1.0, door_at=3.0)
        return (), None
    sides(m, B7E, {0}, H + par, C["brick2"], cw=0.9, ch=0.4, amt=0.12, seed=80, deco=deco)
    flat_roof(m, B7E, H, par, parcol=C["cement"])
    railing(m, offset_poly(B7E, 0.25)[:2], H + par, h=0.8)
    # 옥탑방 (초록 골함석 지붕)
    hx = [(-9.9, -3.6), (-5.2, -3.1), (-4.9, -7.0), (-9.6, -7.4)]
    wall_ring = hx
    for i, (a, b) in enumerate(edges_out(wall_ring)):
        ff = Fr(a, b); hl = [(1.0, 2.2, 0.9 + H, 2.0 + H, 0.12)] if i in (0, 2) else []
        wall(m, ff, H, H + 2.4, C["plaster"], hl, cw=1.2, ch=0.8, seed=85 + i)
        for (a0, a1, y0, y1, _) in hl: window(m, ff, a0, a1, y0, y1, grille=C["wframe"], seed=86 + i)
        if i == 3: door(m, ff, 1.4, 2.3, H, H + 1.95, C["grey"], dep=-0.01)
    steel_gable(m, (-10.1, -3.3), (-4.9, -2.8), (-4.6, -7.3), (-9.9, -7.7), H + 2.4, 0.5, C["gcorr"], C["gcorr2"], posts=False)


def b9_hanmi(m):
    """금곡로 9 한미서점: 노란 2층 앞면 + 위 회색 골함석 벽. 1층 세 칸(남색 문·진열창 / 회색 틀 유리 책방 문 / 노란 벽 작은 창과 엽서 꽂이)."""
    f = front_of(B9, 0); L = f.L; r = np.random.default_rng(9)
    YT, MT = 5.0, 6.15                                     # 노란 앞면 꼭대기, 회색 골함석 벽 꼭대기
    piers = [(0.0, 0.42), (2.5, 3.05), (5.5, 5.95), (L - 0.45, L)]
    bays = [(0.42, 2.5), (3.05, 5.5), (5.95, L - 0.45)]
    holes = [(0.62, 1.5, 0.0, 2.15, 0.16), (1.6, 2.4, 0.4, 2.15, 0.2), (3.05, 5.5, 0.0, 2.42, 0.38), (6.55, 8.0, 1.45, 1.98, 0.14)]
    wall(m, f, 0.0, 2.8, C["yel"], holes, cw=0.7, ch=0.6, amt=0.03, seed=91)
    for a, b in piers: f.box(m, a, b, 0.0, 2.8, 0.0, 0.1, C["yel"])                                    # 1층 기둥
    for a, b in bays: f.box(m, a, b, 2.47, 2.77, 0.0, 0.2, C["shutbox"])                              # 셔터 상자(셔터는 다 올림)
    f.box(m, -0.05, L + 0.05, 2.8, 3.05, -0.1, 0.32, C["yel2"], top=C["yel"])                          # 층 사이 노란 처마 띠
    wall(m, f, 3.05, YT, C["yel"], (), cw=0.9, ch=0.65, amt=0.035, seed=92)
    for a, b in piers: f.box(m, a + 0.02, b - 0.02, 3.05, YT, 0.0, 0.1, C["yel3"])                       # 2층 벽기둥
    f.box(m, -0.04, L + 0.04, YT - 0.12, YT + 0.02, -0.22, 0.14, C["yel2"])
    # 회색 골함석 윗벽 (조금 뒤로)
    n = int(L / 0.16)
    for k in range(n):
        s0, s1 = k * L / n, (k + 1) * L / n
        f.quad(m, s0, s1, YT - 0.1, MT, -0.18, C["metal"] if k % 2 == 0 else C["metal2"])
    f.box(m, 0.0, L, MT - 0.04, MT + 0.04, -0.3, -0.12, C["metal2"])
    for s in (0.0, L): f.box(m, s - 0.02, s + 0.02, YT - 0.1, MT, -0.3, -0.16, C["metal2"])
    # 1층 칸 1: 남색 문 + 흰 틀 진열창(화분·꼬마전구)
    door(m, f, 0.62, 1.5, 0.0, 2.15, C["navy"], dep=0.16, frame=C["dframe"], glass=True)
    f.quad(m, 0.42, 0.62, 0.0, 2.45, -0.005, C["yel"]); f.quad(m, 1.5, 1.6, 0.0, 2.45, -0.005, C["yel"])
    shop(m, f, 1.6, 2.4, 0.4, 2.15, dep=0.2, frame=C["dframe"], kick=0.05, transom=0.25, books=False, mull=1.0, seed=2)
    for k in range(4):
        f.box(m, 1.7 + k * 0.17, 1.82 + k * 0.17, 0.45, 0.62 + (k % 2) * 0.1, -0.2, -0.08, C["pot"])
        q = f.p(1.76 + k * 0.17, 0.75, -0.12); blob(m, q[0], q[1], q[2], 0.1, C["plant2"], seg=5)
    f.beam(m, (1.62, 1.95, -0.1), (2.38, 1.85, -0.1), 0.02, 0.02, C["cream"])
    # 칸 2: 회색 틀 유리 책방 문 (안쪽 책장)
    shop(m, f, 3.05, 5.5, 0.0, 2.42, dep=0.38, doors=[(3.7, 4.55)], frame=C["metal2"], kick=0.62, transom=0.3, mull=0.62, seed=93)
    # 칸 3: 노란 벽 + 작은 창 + 엽서 꽂이
    f.quad(m, 5.95, L - 0.45, 0.0, 2.45, 0.0, C["yel"])
    window(m, f, 6.55, 8.0, 1.45, 1.98, dep=0.14, frame=C["dframe"], panes=3, sill=False, seed=4)
    f.box(m, 6.5, 7.45, 0.55, 1.4, 0.0, 0.05, C["wood2"])
    for i in range(6):
        for j in range(5):
            f.quad(m, 6.56 + j * 0.18, 6.7 + j * 0.18, 0.6 + i * 0.13, 0.71 + i * 0.13, 0.055, tone(BOOKS[(i * 5 + j * 3) % len(BOOKS)], i * 9 + j, 0.1))
    # 빨간 우편함·번지판·계량기·실외기·둥근 등·작은 간판
    f.box(m, 5.6, 5.88, 1.25, 1.62, 0.1, 0.3, C["mailbox"]); f.box(m, 5.62, 5.86, 1.62, 1.68, 0.08, 0.32, C["red2"])
    f.box(m, L - 0.4, L - 0.08, 1.85, 2.15, 0.1, 0.13, C["white"]); f.quad(m, L - 0.33, L - 0.15, 1.9, 2.1, 0.135, C["navy"])
    for k, y in enumerate((1.55, 1.95)): f.box(m, 0.05, 0.36, y, y + 0.3, 0.1, 0.24, C["meter"])
    f.beam(m, (0.2, 2.3, 0.18), (0.2, 4.4, 0.18), 0.03, 0.03, C["wire"])
    ac(m, f, 1.1, 3.25, w=0.85, h=0.6)
    lamp_globe(m, f, 5.75, 4.05)
    sign(m, f, 7.0, 8.0, 3.95, 4.35, C["yel3"], o=0.1, dep=0.02, edge=C["white"], inset=0.03, marks=[(0.1, 0.9, 0.4, 0.6, C["dframe"])])
    f.beam(m, (0.0, 3.3, 0.2), (L, 3.45, 0.2), 0.025, 0.025, C["wire"])                                 # 벽을 따라가는 전선
    # 앞에 놓인 것들: 파란 손수레, 입간판(칠판), 흰 자루, 화분
    q = f.xz(5.0, 0.95); yw = f.yaw
    m.box((q[0], 0.18, q[1]), (0.5, 0.05, 0.36), C["cart"], yaw=yw)
    for v in (-0.2, 0.2): a = f.p(5.0 + v, 0.2, 0.8); b = f.p(5.0 + v, 1.35, 0.95); m.beam(a, b, 0.04, 0.04, C["cart"])
    f.beam(m, (4.8, 1.35, 0.95), (5.2, 1.35, 0.95), 0.04, 0.04, C["cart"])
    for v in (-0.22, 0.22): a = f.p(5.0 + v - 0.03, 0.24, 1.0); tube(m, a, a + np.array([f.d[0], 0, f.d[1]]) * 0.06, 0.1, C["dframe"], seg=8)
    aframe(m, *f.xz(0.7, 1.15), f.yaw + 0.2)
    for k in range(2): q = f.xz(8.3 + k * 0.45, 0.5); blob(m, q[0], 0.5, q[1], 0.36, C["sack"], seg=6)
    for k in range(3): q = f.xz(6.3 + k * 0.4, 0.3); m.cyl((q[0], q[1]), 0.16, 0.13, 0.14, 0.42, C["pot"], seg=8); blob(m, q[0], 0.58, q[1], 0.2, C["plant"], seg=5)
    # 뒷면 (여인숙 골목 쪽): 2층 회벽, 창·뒷문·관, 그 위 회색 골함석 외쪽 지붕
    fb = front_of(B9, 2); HB = 5.3
    hl, draw = back_windows(m, fb, [(0, 2.8), (2.8, HB)], grille=C["alu"], seed=95, start=1.0, w=1.1, h=0.9, door_at=5.5)
    wall(m, fb, 0.0, HB, C["plaster"], hl, cw=1.2, ch=0.8, seed=96); draw(fb)
    gaspipe(m, fb, 0.3, fb.L - 0.3, 2.6, drops=(5.3,)); pipe(m, fb, 0.2, 0.0, HB)
    ac(m, fb, 3.6, 2.95, w=0.7)
    for i in (1, 3):                                       # 옆면 (이웃보다 낮아 대부분 가려져요)
        a, b = edges_out(B9)[i]; ff = Fr(a, b)
        wall(m, ff, 0.0, HB, C["plaster2"], (), cw=1.6, ch=1.0, seed=97 + i)
    # 외쪽 지붕: 앞 골함석 벽 꼭대기(MT) → 뒤(HB)로 낮아져요
    fa, fb2 = f.xz(0.0, -0.25), f.xz(L, -0.25); ba, bb = np.array(B9[3]), np.array(B9[2])
    nk = int(L / 0.2)
    for k in range(nk):
        t0, t1 = k / nk, (k + 1) / nk
        p0, p1 = fa + (fb2 - fa) * t0, fa + (fb2 - fa) * t1; q0, q1 = ba + (bb - ba) * t0, ba + (bb - ba) * t1
        m.quad(P3(p0, MT), P3(p1, MT), P3(q1, HB + 0.05), P3(q0, HB + 0.05), C["corr"] if k % 2 == 0 else C["corr2"])
    for (pa, qa_) in ((fa, ba), (fb2, bb)):                # 지붕 양 끝 박공 삼각 벽
        m.tri(P3(pa, HB), P3(pa, MT), P3(qa_, HB), C["metal2"])
    m.beam(P3(ba, HB + 0.08), P3(bb, HB + 0.08), 0.12, 0.12, C["steel"])


def b9_1_samsung(m):
    """금곡로 9-1 삼성서림: 3층 회색 돌판 (큰 창, 꼭대기 한자 판 띠, 오른쪽 위 둥근 시계, 1층 나무 게시판과 책장)."""
    H, par = 9.9, 0.75; f = front_of(B9_1, 0); L = f.L; r = np.random.default_rng(91)
    holes = [(0.35, 4.6, 0.0, 2.8, 0.42), (5.2, L - 0.4, 0.0, 2.8, 0.42),
             (0.6, 4.4, 4.0, 5.9, 0.2), (5.4, 9.6, 4.0, 5.9, 0.2), (0.6, 4.4, 7.0, 8.6, 0.2), (5.4, 9.6, 7.0, 8.6, 0.2)]
    wall(m, f, 0.0, H + par, C["stone"], holes, cw=0.62, ch=0.42, amt=0.06, seed=101)
    for y in np.arange(0.42, H + par, 0.42): f.box(m, 0.0, L, y - 0.012, y + 0.012, 0.0, 0.006, C["joint"])   # 돌판 줄눈
    for y in (3.35, 6.45): floor_band(m, f, y, C["stone2"], h=0.22, o=0.07)
    f.box(m, 0.0, L, H + par - 0.12, H + par + 0.05, -0.05, 0.1, C["stone2"])
    for k in range(4):                                                                                   # 한자 판 (글자 대신 어두운 네모)
        s = 1.4 + k * 1.35; f.box(m, s, s + 0.9, 9.05, 9.95, 0.0, 0.05, C["stone2"]); f.quad(m, s + 0.18, s + 0.72, 9.2, 9.8, 0.055, C["grey"])
    q = f.p(L - 0.55, 9.5, 0.12); disc(m, q, np.array([f.d[0], 0, f.d[1]]), np.array([0, 1.0, 0]), 0.42, C["white"], seg=16)   # 시계
    disc(m, q + np.array([f.n[0], 0, f.n[1]]) * 0.01, np.array([f.d[0], 0, f.d[1]]), np.array([0, 1.0, 0]), 0.05, C["dframe"], seg=6)
    f.beam(m, (L - 0.55, 9.5, 0.14), (L - 0.55, 9.8, 0.14), 0.03, 0.03, C["dframe"]); f.beam(m, (L - 0.55, 9.5, 0.14), (L - 0.35, 9.45, 0.14), 0.03, 0.03, C["dframe"])
    f.box(m, L - 1.05, L - 0.05, 8.98, 10.02, 0.0, 0.1, C["stone2"])
    for i, (a, b, y0, y1, _) in enumerate(holes[2:]):
        window(m, f, a, b, y0, y1, frame=C["dframe"], panes=4, curtain=C["curtain"] if i == 3 else None, seed=i + 40, top=0.4)
    shop(m, f, 0.35, 4.6, 0.0, 2.8, doors=[(3.4, 4.35)], frame=C["dframe"], seed=101)
    shop(m, f, 5.2, L - 0.4, 0.0, 2.8, doors=[(5.5, 6.4)], frame=C["wood2"], seed=102)
    f.box(m, 0.5, 2.3, 0.7, 2.2, -0.1, -0.02, C["wood"])                                               # 나무 게시판(종이 몇 장)
    for k in range(5): f.quad(m, 0.6 + k * 0.33, 0.88 + k * 0.33, 1.2 + (k % 2) * 0.35, 1.6 + (k % 2) * 0.35, -0.015, C["cream"] if k % 2 else C["white"])
    sign(m, f, 0.3, L - 0.3, 2.95, 3.35, C["white"], o=0.05, marks=[(0.2, 0.75, 0.2, 0.8, C["blue"])])
    psign(m, f, 0.25, 3.7, 6.9, 0.62, C["white"], edge=C["dframe"], marks=[(0.05, 0.3, C["blue"]), (0.35, 0.95, C["dframe"])])
    for s in (2.0, 7.0): ac(m, f, s, 6.05, w=0.72)
    pipe(m, f, L - 0.15, 0.0, H + par, col=C["stone2"]); gaspipe(m, f, 0.2, L - 0.2, 3.15, drops=(4.85,))
    # 서 있는 흰 세로 간판, 책 리어카
    q = f.xz(0.2, 1.35); m.box((q[0], 0.14, q[1]), (0.4, 2.1, 0.12), C["white"], yaw=f.yaw - 0.15)
    for k in range(4): f.box(m, 0.08, 0.32, 0.5 + k * 0.42, 0.82 + k * 0.42, 1.43, 1.45, C["dframe"])
    cart_books(m, *f.xz(7.0, 1.0), f.yaw + 0.08, r)
    def deco(i, ff):
        fl = [(0, 3.3), (3.3, 6.4), (6.4, H)]
        if i == 2: return back_windows(m, ff, fl, grille=C["alu"], seed=103, start=1.0, door_at=6.0)
        if i in (1, 3): return back_windows(m, ff, fl[2:], seed=104 + i, start=2.0, w=1.0)
        return (), None
    sides(m, B9_1, {0}, H + par, C["cement"], cw=1.4, ch=0.9, seed=100, deco=deco)
    flat_roof(m, B9_1, H, par, col=C["roofg"], parcol=C["stone2"])
    water_tank(m, 11.6, -3.6, H, r=0.75, h=1.5, col=C["tank"])
    stair_hut(m, 7.0, -2.8, H, 2.2, 2.4, 2.4, f.yaw, C["stone"], C["grey"])
    m.box((9.5, H, -0.6), (0.06, 2.8, 0.06), C["steel"]); m.beam((9.0, H + 2.5, -0.6), (10.0, H + 2.5, -0.6), 0.03, 0.03, C["steel"])  # 안테나
    q = np.array([12.8, H + 0.9, -0.2]); disc(m, q, np.array([1.0, 0, 0]), np.array([0, 0.7, 0.7]), 0.35, C["white"], seg=12)
    m.beam((12.8, H, -0.6), q, 0.04, 0.04, C["steel"])


def b11_corner(m):
    """금곡로 11: 2층 모퉁이 집 (위 짙은 벽돌, 분홍 간판 띠, 1층 나무 문·청록 덧문 가게들). 동쪽 면은 11번길을 봐요."""
    H, par = 6.7, 0.45; f = front_of(B11, 0); L = f.L; r = np.random.default_rng(11)
    holes = [(0.3, 3.6, 0.0, 2.7, 0.42), (4.0, 7.4, 0.0, 2.7, 0.42), (7.8, L - 0.3, 0.0, 2.7, 0.42),
             (1.0, 2.6, 4.4, 5.6, 0.16), (5.0, 6.6, 4.4, 5.6, 0.16), (8.6, 10.2, 4.4, 5.6, 0.16)]
    wall(m, f, 3.9, H + par, C["brick2"], [h for h in holes if h[2] > 3], cw=0.42, ch=0.2, amt=0.15, seed=111)
    wall(m, f, 0.0, 3.9, C["cream"], [h for h in holes if h[2] < 1], cw=0.8, ch=0.6, seed=112)
    f.box(m, -0.05, L + 0.05, 2.95, 3.85, 0.0, 0.25, C["pinkd"])                                         # 분홍 간판 띠
    f.quad(m, 0.0, L, 3.0, 3.8, 0.255, C["pink"])
    for s0, w in ((1.2, 1.4), (5.4, 1.1), (8.6, 1.6)): f.quad(m, s0, s0 + w, 3.25, 3.55, 0.26, C["pinkd"])
    f.box(m, -0.05, L + 0.05, 2.85, 2.97, 0.0, 0.55, C["cream"])                                        # 짧은 처마
    door(m, f, 0.3, 1.25, 0.0, 2.7, C["wood2"], dep=0.4, glass=True)
    shop(m, f, 1.25, 3.6, 0.0, 2.7, doors=[], books=False, goods=[C["wood"], C["cream"], C["ochre"]], frame=C["wood2"], kick=0.6, seed=111)
    shop(m, f, 4.0, 7.4, 0.0, 2.7, doors=[(4.2, 5.1)], frame=hexcol("#4b8a74"), seed=113)
    shop(m, f, 7.8, L - 0.3, 0.0, 2.7, doors=[(L - 1.3, L - 0.4)], books=False, goods=[C["white"], C["mint"], C["glass3"]], frame=C["alu"], seed=114)
    for s in (4.05, 6.95): f.box(m, s, s + 0.4, 1.2, 2.3, 0.0, 0.05, hexcol("#4b8a74"))                # 청록 덧문
    for i, (a, b, y0, y1, _) in enumerate(holes[3:]):
        window(m, f, a, b, y0, y1, frame=C["alu"], grille=C["alu"], curtain=C["curtain"], seed=i + 50)
    for k, s in enumerate((2.0, 6.0, 9.6)): q = f.p(s, 5.95, 0.02); m.quad(q, q + np.array([0.4 * f.d[0], 0, 0.4 * f.d[1]]), q + np.array([0.4 * f.d[0], 0.4, 0.4 * f.d[1]]), q + np.array([0, 0.4, 0]), C["white"])
    # 앞의 의자·칠판·화분·화분대
    q = f.xz(0.8, 0.9); m.box((q[0], 0.14, q[1]), (0.45, 0.45, 0.45), C["white"], yaw=f.yaw); m.box((q[0], 0.59, q[1]), (0.45, 0.5, 0.06), C["white"], yaw=f.yaw)
    aframe(m, *f.xz(2.1, 0.7), f.yaw - 0.15)
    for k in range(5): q = f.xz(7.7 + k * 0.42, 0.35 + (k % 2) * 0.25); m.cyl((q[0], q[1]), 0.2, 0.15, 0.14, 0.48, C["dframe"] if k % 2 else C["pot"], seg=8); blob(m, q[0], 0.66, q[1], 0.22, C["plant"], seg=5)
    q = f.xz(L - 0.8, 0.8); m.box((q[0], 0.14, q[1]), (0.8, 0.9, 0.5), C["wood"], yaw=f.yaw, top=C["wood2"])
    for k in range(3): books_pile(m, *f.xz(L - 1.05 + k * 0.25, 0.8), 1.04, f.yaw, 1, r, w=0.2, d=0.34, tied=False)
    gaspipe(m, f, 0.2, L - 0.2, 2.75, drops=()); pipe(m, f, L - 0.12, 0.0, H + par)
    # 동쪽 면 (11번길): 창 + 셔터 차고 + 가스관
    fe = front_of(B11, 1)
    hl = [(0.4, 1.6, 4.4, 5.5, 0.16), (2.2, 3.2, 4.4, 5.5, 0.16)]
    wall(m, fe, 3.9, H + par, C["brick2"], hl, cw=0.42, ch=0.2, amt=0.15, seed=115)
    wall(m, fe, 0.0, 3.9, C["cream"], (), cw=0.8, ch=0.6, seed=116)
    f2 = fe; f2.box(m, -0.05, f2.L + 0.05, 2.95, 3.85, 0.0, 0.25, C["pinkd"]); f2.quad(m, 0.0, f2.L, 3.0, 3.8, 0.255, C["pink"])
    for i, (a, b, y0, y1, _) in enumerate(hl): window(m, fe, a, b, y0, y1, grille=C["alu"], seed=i + 60)
    shutter(m, fe, 0.5, 3.3, 0.0, 2.5)
    def deco(i, ff):
        if i == 2: return back_windows(m, ff, [(0, 3.3), (3.3, H)], grille=C["alu"], seed=117, start=1.2, door_at=4.0)
        return (), None
    sides(m, B11, {0, 1}, H + par, C["cement"], cw=1.4, ch=0.9, seed=110, deco=deco)
    flat_roof(m, B11, H, par, col=C["roofg2"], parcol=C["cement"])
    for x, z in ((18.0, -3.6), (19.0, -3.5), (22.6, -3.3)): m.box((x, H, z), (0.8, 0.6, 0.35), C["acbody"])
    styro_boxes(m, 23.5, -2.6, H, f.yaw, 3, rng)


def aframe(m, x, z, yaw, h=1.0, w=0.55):
    """접이식 입간판(칠판): 나무 틀 두 장이 ㅅ자로 서 있어요."""
    co, si = np.cos(yaw), np.sin(yaw)
    def L(u, v, y): return np.array([x + u * co + v * si, y, z - u * si + v * co])
    for sg in (-1, 1):
        m.quad(L(-w / 2, sg * 0.28, 0.14), L(w / 2, sg * 0.28, 0.14), L(w / 2, 0.0, 0.14 + h), L(-w / 2, 0.0, 0.14 + h), C["wood"])
        k = 0.012 * sg
        m.quad(L(-w / 2 + 0.06, sg * 0.24 + k, 0.3), L(w / 2 - 0.06, sg * 0.24 + k, 0.3), L(w / 2 - 0.06, sg * 0.04 + k, 0.14 + h - 0.12),
               L(-w / 2 + 0.06, sg * 0.04 + k, 0.14 + h - 0.12), C["interior"])
        for t in (0.35, 0.55): m.quad(L(-0.15, sg * (0.28 - 0.28 * t) + 2 * k, 0.14 + h * t), L(0.17, sg * (0.28 - 0.28 * t) + 2 * k, 0.14 + h * t),
                                      L(0.17, sg * (0.28 - 0.28 * (t + 0.05)) + 2 * k, 0.14 + h * (t + 0.05)),
                                      L(-0.15, sg * (0.28 - 0.28 * (t + 0.05)) + 2 * k, 0.14 + h * (t + 0.05)), C["white"])


def cart_books(m, x, z, yaw, r):
    """헌책을 실은 리어카 (배다리 책방은 리어카 책방에서 시작했어요)."""
    co, si = np.cos(yaw), np.sin(yaw)
    def L(u, v, y): return np.array([x + u * co + v * si, y, z - u * si + v * co])
    m.box((x, 0.62, z), (1.9, 0.08, 0.95), C["wood"], yaw=yaw)
    for v in (-0.47, 0.47): m.box((x + v * si, 0.7, z + v * co), (1.9, 0.25, 0.05), C["wood2"], yaw=yaw)
    for u in (-0.95, 0.95): m.box((x + u * co, 0.7, z - u * si), (0.05, 0.25, 0.95), C["wood2"], yaw=yaw)
    vd = np.array([si, 0.0, co])
    for v in (-0.56, 0.56):                                                    # 바퀴 (축이 옆 방향)
        c = L(0.1, v, 0.48); tube(m, c - vd * 0.05, c + vd * 0.05, 0.34, C["dframe"], seg=12)
        tube(m, c - vd * 0.06, c + vd * 0.06, 0.08, C["steel"], seg=6)
    m.beam(L(0.1, -0.6, 0.48), L(0.1, 0.6, 0.48), 0.05, 0.05, C["steel"])
    for v in (-0.4, 0.4): m.beam(L(0.95, v, 0.66), L(1.7, v, 0.85), 0.05, 0.05, C["steel"])
    m.beam(L(1.7, -0.42, 0.85), L(1.7, 0.42, 0.85), 0.05, 0.05, C["steel"])
    m.beam(L(-0.85, 0, 0.6), L(-0.85, 0, 0.14), 0.06, 0.06, C["steel"])
    for i in range(4):
        for j in range(2):
            px, pz = x + (-0.7 + i * 0.45) * co + (-0.22 + j * 0.44) * si, z - (-0.7 + i * 0.45) * si + (-0.22 + j * 0.44) * co
            books_pile(m, px, pz, 0.66, yaw, 1 + (i + j) % 3, r, w=0.36, d=0.3, tied=False)


# ── 남쪽 줄 (북쪽을 봐요) ─────────────────────────────────────────────────────
def south_building(m, ring, fi, H, par, wallc, sidec, floors, ground, upper, seed, roof_extra=None, band=None, skip=(), roofc=None):
    """남쪽 줄 가게 집 한 채. ground(f) 가 1층 앞면을, upper 는 위층 창 목록 [(s0, s1)] 이에요."""
    f = front_of(ring, fi); L = f.L
    holes = list(ground.get("holes", []))
    for (y0, y1) in floors[1:]:
        for (a, b) in upper:
            if b < L - 0.3: holes.append((a, b, y0 + 0.9, y1 - 0.5, 0.18))
    wall(m, f, 0.0, H + par, wallc, holes, cw=0.45 if ground.get("brick") else 0.8, ch=0.22 if ground.get("brick") else 0.55,
         amt=0.14 if ground.get("brick") else 0.05, seed=seed)
    for (y0, _) in floors[1:]: floor_band(m, f, y0 - 0.1, band or C["cement"], h=0.16, o=0.05)
    f.box(m, 0.0, L, H + par - 0.1, H + par + 0.04, -0.04, 0.08, C["cope"])
    k = 0
    for (y0, y1) in floors[1:]:
        for (a, b) in upper:
            if b < L - 0.3:
                window(m, f, a, b, y0 + 0.9, y1 - 0.5, frame=ground.get("frame", C["alu"]), grille=C["wframe"] if (k + seed) % 3 == 0 else None,
                       curtain=C["curtain"] if (k + seed) % 2 else None, seed=seed + k)
            k += 1
    ground["draw"](f)
    def deco(i, ff):
        if i == fi: return (), None
        if ff.L > 6 and (i - fi) % len(ring) in (2, len(ring) - 2, len(ring) // 2):
            return back_windows(m, ff, floors, grille=C["alu"], seed=seed + i, start=1.3, door_at=2.0 if i % 2 else None)
        return (), None
    sides(m, ring, {fi} | set(skip), H + par, sidec, cw=1.5, ch=1.0, seed=seed + 5, deco=deco)
    inner = flat_roof(m, ring, H, par, col=roofc, parcol=sidec)
    if roof_extra: roof_extra(inner)


def south_row(m):
    r = np.random.default_rng(44)
    # S4: 배다리 쪽 2층 흰 타일 집 (철물점 셔터 + 작은 다방)
    def g4(f):
        shutter(m, f, 0.5, 4.2, 0.0, 2.6)
        shop(m, f, 4.8, 8.6, 0.0, 2.7, doors=[(7.5, 8.4)], books=False, goods=[C["cream"], C["red"], C["wood"]], frame=C["bframe"], seed=41)
        shop(m, f, 9.2, f.L - 0.4, 0.0, 2.7, doors=[], books=False, goods=[C["grey"], C["white"], C["ochre"]], seed=42)
        sign(m, f, 0.4, 4.3, 3.0, 3.5, C["cream"], o=0.05, marks=[(0.1, 0.8, 0.3, 0.7, C["red2"])])
        sign(m, f, 4.7, f.L - 0.3, 3.0, 3.5, C["ochre"], o=0.05, marks=[(0.15, 0.7, 0.3, 0.7, C["wood2"])])
        awning(m, f, 9.1, f.L - 0.3, 2.95, 0.85, 0.35, C["green"], val=0.2)
        ac(m, f, 6.0, 3.7); gaspipe(m, f, 0.2, f.L - 0.2, 2.9, drops=(4.5,))
        for k in range(3): q = f.xz(9.6 + k * 0.5, 0.4); m.cyl((q[0], q[1]), 0.2, 0.15, 0.14, 0.48, C["pot"], seg=8); blob(m, q[0], 0.66, q[1], 0.24, C["plant"], seg=5)
    south_building(m, S4, 1, 6.6, 0.5, C["tile"], C["tile2"], [(0, 3.3), (3.3, 6.6)],
                   dict(holes=[(4.8, 8.6, 0.0, 2.7, 0.42), (9.2, 12.4, 0.0, 2.7, 0.42)], draw=g4), [(0.9, 2.9), (4.0, 6.0), (7.2, 9.2), (10.2, 12.0)], seed=141,
                   roof_extra=lambda inner: (water_tank(m, -45.0, 22.0, 6.6, r=0.6, h=1.2, col=C["btank"]), styro_boxes(m, -41.5, 17.0, 6.6, 0.3, 4, rng)))
    fw = front_of(S4, 0)                                   # 배다리 쪽(서북) 면: 창
    # S6: 3층 붉은 벽돌 (2층 스테인드글라스 카페)
    def g6(f):
        shop(m, f, 0.4, 4.8, 0.0, 2.75, doors=[(0.6, 1.5)], books=False, goods=[C["white"], C["cream"], C["grey"]], frame=C["dframe"], seed=61)
        shop(m, f, 5.4, f.L - 0.4, 0.0, 2.75, doors=[(f.L - 1.4, f.L - 0.5)], books=True, frame=C["wood2"], seed=62)
        sign(m, f, 0.3, f.L - 0.3, 2.95, 3.35, C["white"], o=0.04, marks=[(0.05, 0.4, 0.2, 0.8, C["green"]), (0.55, 0.9, 0.2, 0.8, C["red"])])
        psign(m, f, f.L - 0.4, 3.8, 5.6, 0.55, C["cream"], edge=C["wood2"], marks=[(0.15, 0.85, C["red2"])])
        for k in range(8):                                 # 2층 카페 창의 색유리 조각
            f.quad(m, 1.0 + (k % 4) * 0.55, 1.45 + (k % 4) * 0.55, 4.45 + (k // 4) * 0.45, 4.85 + (k // 4) * 0.45, -0.17, [C["red"], C["ochre"], C["green"], C["glass"]][(k + k // 4) % 4])
        ac(m, f, 7.6, 3.6); pipe(m, f, 0.12, 0.0, 10.2)
    south_building(m, S6, 0, 9.6, 0.55, C["brick"], C["brick2"], [(0, 3.3), (3.3, 6.4), (6.4, 9.6)],
                   dict(holes=[(0.4, 4.8, 0.0, 2.75, 0.42), (5.4, 10.3, 0.0, 2.75, 0.42)], draw=g6, brick=True, frame=C["wframe"]),
                   [(0.9, 3.2), (4.2, 6.2), (7.0, 9.4)], seed=161, band=C["cement"], roofc=C["roofg"],
                   roof_extra=lambda inner: (water_tank(m, -31.0, 27.0, 9.6, r=0.65, h=1.3), stair_hut(m, -32.5, 20.5, 9.6, 2.4, 2.4, 2.4, 0.1, C["plaster"], C["door"])))
    # S8: 2층 민트 회벽 문구점 + 철골 박공 지붕
    def g8(f):
        shop(m, f, 0.4, 5.0, 0.0, 2.7, doors=[(3.9, 4.8)], books=False, goods=[C["red"], C["ochre"], C["blue"], C["green"], C["pink"], C["white"]], seed=81)
        shutter(m, f, 5.6, f.L - 0.4, 0.0, 2.6, low=0.95)
        shop(m, f, 5.6, f.L - 0.4, 0.0, 0.95, doors=[], books=False, kick=0.2, transom=0.1, seed=82)
        awning(m, f, 0.3, 5.1, 3.0, 1.0, 0.4, C["red"], C["white"], stripe=0.5, val=0.22)
        sign(m, f, 5.5, f.L - 0.3, 3.05, 3.5, C["blue"], o=0.05, marks=[(0.1, 0.9, 0.35, 0.65, C["white"])])
        q = f.xz(1.2, 0.7); m.box((q[0], 0.14, q[1]), (1.6, 0.8, 0.55), C["wood"], yaw=f.yaw, top=C["wood2"])
        for k in range(7): f.box(m, 0.5 + k * 0.2, 0.66 + k * 0.2, 0.94, 1.1 + (k % 3) * 0.05, 0.5, 0.85, tone(BOOKS[k % len(BOOKS)], k, 0.1))
        ac(m, f, 7.5, 3.7); gaspipe(m, f, 0.2, f.L - 0.2, 2.9, drops=(5.3,))
    south_building(m, S8, 0, 6.5, 0.45, C["mint"], C["plaster2"], [(0, 3.3), (3.3, 6.5)],
                   dict(holes=[(0.4, 5.0, 0.0, 2.7, 0.42), (5.6, 9.5, 0.0, 0.95, 0.42)], draw=g8), [(1.0, 3.0), (4.0, 6.0), (7.0, 9.0)], seed=181,
                   roof_extra=lambda inner: steel_gable(m, (-25.4, 16.3), (-24.2, 38.3), (-17.0, 36.9), (-17.2, 16.9), 7.4, 1.6, C["rcorr"], C["rcorr2"]))
    # S8-1: 2층 베이지 벽돌 공방 (큰 셔터 + 유리문)
    def g81(f):
        shutter(m, f, 0.5, 4.6, 0.0, 2.8)
        shop(m, f, 5.2, f.L - 0.4, 0.0, 2.75, doors=[(5.4, 6.3)], books=False, goods=[C["glass3"], C["red"], C["ochre"], C["green"]], frame=C["dframe"], seed=83)
        sign(m, f, 0.4, f.L - 0.3, 3.05, 3.5, C["dframe"], o=0.05, marks=[(0.1, 0.45, 0.3, 0.7, C["ochre"]), (0.6, 0.9, 0.3, 0.7, C["white"])])
        ac(m, f, 3.0, 3.8); pipe(m, f, f.L - 0.12, 0.0, 7.0)
        aframe(m, *f.xz(6.8, 0.7), f.yaw + 0.1)
    south_building(m, S8_1, 0, 6.6, 0.45, hexcol("#b69a7c"), C["cement"], [(0, 3.3), (3.3, 6.6)],
                   dict(holes=[(5.2, 10.3, 0.0, 2.75, 0.42)], draw=g81, brick=True, frame=C["dframe"]), [(1.0, 3.6), (4.6, 7.0), (8.0, 10.0)], seed=191, roofc=C["roofg2"],
                   roof_extra=lambda inner: (water_tank(m, -9.0, 27.0, 6.6, r=0.6, h=1.2, col=C["stank"]), railing(m, [(-15.0, 30.0), (-5.0, 29.0)], 7.05, h=0.8)))
    # S21: 3층 회색 타일 모퉁이 집 (편의점 같은 가게 + 위층 사무실)
    def g21(f):
        shop(m, f, 0.3, f.L - 0.3, 0.0, 2.8, doors=[(0.5, 1.4)], books=False, goods=[C["white"], C["ochre"], C["red"], C["glass3"]], frame=C["alu"], seed=211)
        sign(m, f, 0.2, f.L - 0.2, 3.0, 3.45, C["green"], o=0.05, marks=[(0.1, 0.9, 0.3, 0.7, C["white"])])
    south_building(m, S21, 0, 9.6, 0.5, C["tile2"], C["cement"], [(0, 3.3), (3.3, 6.4), (6.4, 9.6)],
                   dict(holes=[(0.3, 3.0, 0.0, 2.8, 0.42)], draw=g21), [(0.5, 2.8)], seed=211, skip=(1, 2),
                   roof_extra=lambda inner: (stair_hut(m, 1.5, 26.0, 9.6, 2.2, 2.4, 2.4, 0.3, C["plaster"], C["grey"]), water_tank(m, 3.8, 22.5, 9.6, r=0.6, h=1.3, col=C["tank"])))
    # S21 의 동쪽 면(513번길)과 북동 모서리 면: 가게·창
    for i in (1, 2):
        f = front_of(S21, i)
        hl = [(0.3, f.L - 0.3, 0.0, 2.7, 0.42)] + [(0.6, f.L - 0.6, y, y + 1.4, 0.16) for y in (4.2, 7.3)] if f.L > 2.5 else []
        wall(m, f, 0.0, 10.1, C["tile2"], hl, cw=0.8, ch=0.55, seed=212 + i)
        if hl:
            shop(m, f, 0.3, f.L - 0.3, 0.0, 2.7, doors=[(0.5, 1.4)] if i == 2 else [], books=False, goods=[C["cream"], C["red"], C["white"]], seed=213 + i)
            for y in (4.2, 7.3): window(m, f, 0.6, f.L - 0.6, y, y + 1.4, panes=3 if f.L > 4 else 2, seed=214 + i)
        f.box(m, 0.0, f.L, 3.0, 3.45, 0.0, 0.18, C["green"]); f.box(m, 0.0, f.L, 9.95, 10.14, -0.04, 0.08, C["cope"])


# ── 길: 보도·연석·차도·선·맨홀, 뒷골목 ───────────────────────────────────────
def offset_line(pts, w, side_of):
    """꺾은선을 한쪽으로 w 만큼 띄운 선 (꼭짓점은 맞춤 꺾임). side_of(d) 가 바깥 방향 단위벡터를 돌려줘요."""
    P = [np.array(p, float) for p in pts]; out = []
    for i in range(len(P)):
        ds = []
        if i > 0: ds.append((P[i] - P[i - 1]) / np.linalg.norm(P[i] - P[i - 1]))
        if i < len(P) - 1: ds.append((P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i]))
        ns = [side_of(d) for d in ds]; mm = sum(ns); mm /= np.linalg.norm(mm)
        out.append(P[i] + mm * w / max(np.dot(mm, ns[0]), 0.5))
    return out


def fade_t(x, x0, x1, L=6.0):
    """x 가 x0 ~ x1 바깥으로 나간 만큼 0 → 1 (길 양 끝이 지도로 스며드는 정도)."""
    t = max(0.0, (x0 - x) / L, (x - x1) / L)
    return min(1.0, t) ** 1.1


def fade(col, x, x0, x1, z=None, z0=None, z1=None):
    """x 가 x0 → x1 바깥으로 갈수록 지도 바탕색으로 (양 끝)."""
    return mix(col, MAPBG, fade_t(x, x0, x1))


def vquad(m, ps, cols):
    """꼭짓점마다 색이 다른 네모(부드러운 색 넘김용). 칸이 작아 따로 나누지 않아요."""
    n = len(m.p); m.p += [tuple(np.asarray(q, float)) for q in ps]; m.c += list(cols); m.i += [n, n + 1, n + 2, n, n + 2, n + 3]


def strip(m, A, B, y, colf, step=1.0, rows=1, yB=None, fadet=None):
    """선 A(꺾은선)와 선 B 사이 띠를 칸으로 채워요. colf(x, z, i, j) = 칸 색,
    fadet(x, z) 가 있으면 꼭짓점마다 그만큼 지도 바탕색으로 부드럽게 넘겨요."""
    yB = y if yB is None else yB
    for k in range(len(A) - 1):
        a0, a1, b0, b1 = A[k], A[k + 1], B[k], B[k + 1]
        n = max(1, int(np.linalg.norm(a1 - a0) / step))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            for j in range(rows):
                u0, u1 = j / rows, (j + 1) / rows
                def Q(t, u): return (a0 + (a1 - a0) * t) * (1 - u) + (b0 + (b1 - b0) * t) * u
                p00, p10, p11, p01 = Q(t0, u0), Q(t1, u0), Q(t1, u1), Q(t0, u1)
                cx, cz = (p00 + p11) / 2
                ya, yb_ = y + (yB - y) * u0, y + (yB - y) * u1
                col = colf(cx, cz, k * 1000 + i, j)
                if fadet is None: m.quad(P3(p00, ya), P3(p10, ya), P3(p11, yb_), P3(p01, yb_), col)
                else: vquad(m, [P3(p00, ya), P3(p10, ya), P3(p11, yb_), P3(p01, yb_)],
                            [mix(col, MAPBG, fadet(q[0], q[1])) for q in (p00, p10, p11, p01)])


def street(m):
    YW, YR = 0.14, 0.03                                    # 보도 윗면, 차도 높이
    # 북쪽 보도: 건물 앞선 → 2.1 m 앞 연석. 서·동 끝은 몇 m 더 이어져요.
    nf = [(-60.0, -4.9)] + NORTH_FRONT + [(30.0, -2.5)]
    nc = offset_line(nf, 2.1, lambda d: np.array([-d[1], d[0]]))          # 남쪽(길 쪽)
    def walkcol(x, z, k, j):
        return tone(mix(C["walk"], C["walk2"], 0.35 * _soft(x, z, 0.4)), k * 7 + j * 3 + int(x * 3), 0.05)
    walkfade = lambda x, z: fade_t(x, -54.5, 27.5)
    strip(m, [np.array(p) for p in nf], nc, YW, walkcol, step=0.9, rows=3, fadet=walkfade)
    # 남쪽 보도
    sf = [(-49.1, 10.2), (-36.8, 14.0), (-26.1, 14.9), (-16.2, 15.9), (-5.5, 16.8), (-1.7, 17.7), (1.6, 17.7), (4.0, 19.6)]
    sc = offset_line(sf, 2.0, lambda d: np.array([d[1], -d[0]]))          # 북쪽(길 쪽)
    strip(m, [np.array(p) for p in sf], sc, YW, walkcol, step=0.9, rows=3, fadet=walkfade)
    # 연석 (보도 가장자리 띠, 조금 밝게)
    for line, sgn in ((nc, 1), (sc, -1)):
        for k in range(len(line) - 1):
            a, b = line[k], line[k + 1]; d = (b - a) / np.linalg.norm(b - a); nrm = np.array([-d[1], d[0]]) * sgn * 0.18
            ca, cb = fade(C["curb"], a[0], -54.5, 27.5), fade(C["curb"], b[0], -54.5, 27.5)
            vquad(m, [P3(a, YW + 0.01), P3(b, YW + 0.01), P3(b - nrm, YW + 0.01), P3(a - nrm, YW + 0.01)], [ca, cb, cb, ca])
            da, db = mix(dk(C["curb"], 0.88), MAPBG, fade_t(a[0], -54.5, 27.5)), mix(dk(C["curb"], 0.88), MAPBG, fade_t(b[0], -54.5, 27.5))
            vquad(m, [P3(a, YW + 0.01), P3(b, YW + 0.01), P3(b, YR), P3(a, YR)], [da, db, db, da])
    # 차도: x 를 따라 1 m 마다 북쪽 연석 ~ 남쪽 연석(남쪽 줄이 끝나는 동쪽은 금곡로 중심선 + 4.3 m)
    def zline(line, x):
        xs = [p[0] for p in line]; zs = [p[1] for p in line]; return float(np.interp(x, xs, zs))
    s_east = [np.array(p) for p in ((7.0, 16.0), (12.0, 14.6), (18.0, 13.3), (26.0, 10.8), (34.0, 8.3))]
    sline = [np.array((-60.0, 6.0)), np.array((-54.0, 7.6))] + [p for p in sc] + s_east
    nline = list(nc)
    xs = np.arange(-60.0, 34.01, 1.0)
    def asph(x, z):
        c = mix(C["asph"], C["asph2"], 0.6 * _soft(x * 2, z * 2, 0.5)); return tone(c, int(x * 3) * 5 + int(z * 2), 0.03)
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        n0, n1 = zline(nline, x0), zline(nline, x1); s0, s1 = zline(sline, x0), zline(sline, x1)
        f0, f1 = fade_t(x0, -54.0, 27.0), fade_t(x1, -54.0, 27.0)
        for j in range(6):
            u0, u1 = j / 6, (j + 1) / 6
            za0, za1 = n0 + (s0 - n0) * u0, n1 + (s1 - n1) * u0; zb0, zb1 = n0 + (s0 - n0) * u1, n1 + (s1 - n1) * u1
            c = asph((x0 + x1) / 2, (za0 + zb1) / 2); c0, c1 = mix(c, MAPBG, f0), mix(c, MAPBG, f1)
            vquad(m, [P3((x0, za0), YR), P3((x1, za1), YR), P3((x1, zb1), YR), P3((x0, zb0), YR)], [c0, c1, c1, c0])
    # 513번길 들머리 (남동쪽으로, 끝은 지도로 스며듦)
    a0, a1 = np.array((5.6, 17.6)), np.array((12.5, 14.5)); dd = np.array((0.36, 0.93))
    for k in range(8):
        t0, t1 = k * 1.2, (k + 1) * 1.2
        c0, c1 = (mix(C["asph"], MAPBG, min(1, max(0, (t - 3) / 6)) ** 1.1) for t in (t0, t1))
        for j in range(4):                                # 폭 7.5 m 를 네 칸으로
            u0, u1 = j / 4, (j + 1) / 4
            p0, p1 = a0 + (a1 - a0) * u0 + dd * t0, a0 + (a1 - a0) * u1 + dd * t0
            q0, q1 = a0 + (a1 - a0) * u0 + dd * t1, a0 + (a1 - a0) * u1 + dd * t1
            vquad(m, [P3(p0, YR - 0.005), P3(p1, YR - 0.005), P3(q1, YR - 0.005), P3(q0, YR - 0.005)], [c0, c0, c1, c1])
    # 차선: 가운데 노란 겹줄, 북쪽 가장자리 노란 실선, 남쪽 흰 선 / 횡단보도
    def lane(off_fn, w, col, x0=-55.0, x1=27.0, dash=None, y=YR + 0.012):
        xs2 = np.arange(x0, x1, 0.8)
        for i in range(len(xs2) - 1):
            if dash and int((xs2[i] - x0) / dash[0]) % 2: continue
            za, zb = off_fn(xs2[i]), off_fn(xs2[i + 1])
            ca, cb = mix(col, MAPBG, fade_t(xs2[i], -51.0, 25.0, 4.0)), mix(col, MAPBG, fade_t(xs2[i + 1], -51.0, 25.0, 4.0))
            vquad(m, [P3((xs2[i], za - w / 2), y), P3((xs2[i + 1], zb - w / 2), y), P3((xs2[i + 1], zb + w / 2), y), P3((xs2[i], za + w / 2), y)], [ca, cb, cb, ca])
    mid = lambda x: (zline(nline, x) + zline(sline, x)) / 2
    lane(lambda x: mid(x) - 0.11, 0.12, C["yline"]); lane(lambda x: mid(x) + 0.11, 0.12, C["yline"])
    lane(lambda x: zline(nline, x) + 0.3, 0.12, C["yline"], x1=24.0)
    lane(lambda x: zline(sline, x) - 0.35, 0.12, C["wline"], x1=3.0, dash=(3.0,))
    for k in range(7):                                    # 횡단보도 (11번길 앞)
        x = 17.2 + k * 0.95
        za, zb = zline(nline, x) + 0.2, zline(sline, x) - 0.2
        m.quad(P3((x, za), YR + 0.013), P3((x + 0.5, za), YR + 0.013), P3((x + 0.5, zb), YR + 0.013), P3((x, zb), YR + 0.013), C["wline"])
    for x in (-38.0, -14.0, 9.0):                         # 맨홀
        z = mid(x) + 1.6; m.cyl((x, z), 0.34, 0.34, YR, YR + 0.015, C["man"], seg=12)
    for x in (-45.0, -27.0, -8.0, 12.0):                  # 빗물받이 (연석 옆)
        z = zline(nline, x) + 0.3; m.box((x, YR, z), (0.9, 0.02, 0.35), C["grate"])
    # 뒷골목(여인숙 골목) 바닥: 북쪽 줄 뒤 2 m 콘크리트 + 들머리 골목 (끝은 지도로 스며듦)
    back = [np.array(p) for p in ((-23.2, -7.0), (-19.2, -8.3), (-10.8, -8.2), (-3.6, -7.8), (4.05, -7.35), (14.6, -5.5), (26.3, -5.4), (31.0, -5.6))]
    bo = [p + np.array([0.0, -2.2]) for p in back]
    def concf(x, z, k, j):
        return tone(mix(C["conc"], C["conc2"], 0.5 * _soft(x, z, 0.5)), k * 5 + j, 0.04)
    def concfade(x, z):                                   # 동·서 끝과 뒤쪽 가장자리로 갈수록 지도색
        zb = float(np.interp(x, [p[0] for p in back], [p[1] for p in back]))
        t = max(0.0, (x - 24.0) / 6.0, (-21.0 - x) / 3.0) + 0.42 * max(0.0, zb - z)
        return min(1.0, t) ** 1.1
    strip(m, back, bo, 0.02, concf, step=1.2, rows=2, fadet=concfade)
    al = [np.array(p) for p in ((-23.0, 2.3), (-22.9, 0.0), (-22.1, -6.8))]; ar = [np.array(p) for p in ((-20.2, 2.7), (-19.9, 0.0), (-19.7, -2.0))]
    m.quad(P3(al[0], 0.03), P3(ar[0], 0.03), P3(ar[2], 0.03), P3(al[2], 0.03), C["conc"])
    m.quad(P3(al[2], 0.03), P3(ar[2], 0.03), P3((-19.2, -8.3), 0.03), P3((-22.1, -9.0), 0.03), C["conc"])
    return nc, sc, nline, sline


# ── 전봇대·전깃줄·가로등·CCTV ────────────────────────────────────────────────
def utility_pole(m, x, z, yaw, h=10.6, trans=False, stripes=False):
    m.cyl((x, z), 0.2, 0.14, 0.0, h, C["pole"], seg=10, top=C["pole2"])
    if stripes:
        for k in range(4): m.cyl((x, z), 0.205, 0.2, 0.3 + k * 0.4, 0.5 + k * 0.4, C["yline"] if k % 2 == 0 else C["wire"], seg=10, cap=False)
    co, si = np.cos(yaw), np.sin(yaw)
    ends = []
    for y, w in ((h - 0.5, 1.9), (h - 1.3, 1.5)):
        a, b = (x - w / 2 * co, z + w / 2 * si), (x + w / 2 * co, z - w / 2 * si)
        m.beam((a[0], y, a[1]), (b[0], y, b[1]), 0.1, 0.1, C["steel"])
        for t in (0.0, 0.5, 1.0):
            px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            m.cyl((px, pz), 0.05, 0.04, y + 0.05, y + 0.22, C["white"], seg=6); ends.append(np.array([px, y + 0.2, pz]))
    if trans:
        m.cyl((x + 0.45 * si, z + 0.45 * co), 0.3, 0.3, h - 3.4, h - 2.3, C["grey"], seg=12, top=C["steel"])
        m.beam((x, h - 2.85, z), (x + 0.3 * si, h - 2.85, z + 0.3 * co), 0.08, 0.08, C["steel"])
    m.box((x + 0.21 * si, 2.4, z + 0.21 * co), (0.3, 0.45, 0.04), C["white"], yaw=yaw)                    # 번호판
    return ends


def wire(m, a, b, sag=0.35, n=8, w=0.035):
    a, b = np.array(a, float), np.array(b, float); prev = a
    for k in range(1, n + 1):
        t = k / n; q = a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0])
        m.beam(prev, q, w, w, C["wire"]); prev = q


def street_lamp(m, x, z, yaw, flags=True, toward=1):
    """깃발 단 가로등 (짙은 회색 기둥, 길 쪽으로 뻗은 팔)."""
    m.cyl((x, z), 0.1, 0.08, 0.14, 7.2, C["lamp"], seg=8)
    co, si = np.cos(yaw), np.sin(yaw)
    for sg in (toward,):
        ex, ez = x + sg * 1.1 * si, z + sg * 1.1 * co
        m.beam((x, 6.9, z), (ex, 7.3, ez), 0.07, 0.07, C["lamp"])
        m.box((ex, 7.05, ez), (0.5, 0.18, 0.24), C["lamp"], yaw=yaw); m.box((ex, 6.98, ez), (0.4, 0.07, 0.18), C["cream"], yaw=yaw)
    if flags:
        for k, (y0, col) in enumerate(((3.6, C["flag"]), (3.6, C["flag2"]))):
            sg = 1 if k == 0 else -1; px, pz = x + sg * 0.12 * co, z - sg * 0.12 * si
            ox, oz = px + sg * 0.75 * co, pz - sg * 0.75 * si
            m.beam((px, y0 + 1.6, pz), (ox, y0 + 1.6, oz), 0.03, 0.03, C["steel"])
            m.quad(np.array([px, y0, pz]), np.array([ox, y0 + 0.1, oz]), np.array([ox, y0 + 1.6, oz]), np.array([px, y0 + 1.6, pz]), col)
            m.quad(np.array([px, y0 + 0.4, pz]), np.array([ox, y0 + 0.5, oz]), np.array([ox, y0 + 0.75, oz]), np.array([px, y0 + 0.65, pz]), C["white"] if k == 0 else C["flag"])


def cctv_pole(m, x, z, yaw):
    m.cyl((x, z), 0.12, 0.1, 0.14, 6.4, C["cctv"], seg=8, top=C["cctv"])
    co, si = np.cos(yaw), np.sin(yaw)
    m.beam((x, 6.0, z), (x - 1.0 * co, 6.1, z + 1.0 * si), 0.08, 0.08, C["cctv"])
    m.box((x - 1.0 * co, 5.75, z + 1.0 * si), (0.5, 0.35, 0.28), C["cctv"], yaw=yaw)
    for sg in (-1, 1):
        cx, cz = x + sg * 0.25 * si, z + sg * 0.25 * co
        m.box((cx, 6.15, cz), (0.18, 0.16, 0.32), C["white"], yaw=yaw + sg * 0.6)
        blob(m, cx, 6.05, cz, 0.1, C["dframe"], seg=6)
    m.box((x + 0.13 * si, 2.6, z + 0.13 * co), (0.35, 0.6, 0.05), C["yline"], yaw=yaw)
    m.quad(np.array([x, 4.2, z]), np.array([x + 0.6 * co, 4.25, z - 0.6 * si]), np.array([x + 0.6 * co, 5.2, z - 0.6 * si]), np.array([x, 5.2, z]), C["flag"])


def poles_and_wires(m, nc, sc):
    def on(line, x, back):
        xs = [p[0] for p in line]; zs = [p[1] for p in line]; z = float(np.interp(x, xs, zs)); return x, z + back
    npos = [on(nc, x, -0.45) for x in (-48.0, -28.6, -8.6, 3.9, 21.5)]
    spos = [on(sc, x, 0.45) for x in (-41.0, -20.5, -2.6)]
    nend, send = [], []
    for k, (x, z) in enumerate(npos): nend.append(utility_pole(m, x, z, -0.12, trans=(k == 2), stripes=(k == 3)))
    for k, (x, z) in enumerate(spos): send.append(utility_pole(m, x, z, -0.08, h=10.2, trans=(k == 1), stripes=(k == 0)))
    for ends in (nend, send):
        for k in range(len(ends) - 1):
            for j in (0, 2, 3, 5): wire(m, ends[k][j], ends[k + 1][j], sag=0.45)
        wire(m, ends[0][0] + np.array([-7.0, 0.3, -1.4]), ends[0][0], sag=0.3)
        wire(m, ends[-1][5], ends[-1][5] + np.array([7.0, 0.2, -1.6]), sag=0.3)
    for a, b in ((nend[1][1], send[1][1]), (nend[2][4], send[2][4])):        # 길 건너는 줄
        wire(m, a, b, sag=0.55)
    # 집으로 들어가는 인입선
    drops = [(nend[0][1], (-50.0, 6.2, -3.0)), (nend[1][4], (-27.0, 7.1, 1.6)), (nend[2][1], (-9.0, 6.4, 3.4)), (nend[3][4], (2.0, 4.6, 4.5)),
             (nend[3][1], (9.0, 7.0, 3.1)), (nend[4][4], (20.0, 5.9, -0.2)), (send[0][4], (-42.0, 6.0, 13.0)), (send[1][1], (-21.0, 6.0, 15.2)), (send[2][1], (-1.0, 7.5, 17.9))]
    for a, b in drops: wire(m, a, b, sag=0.25, n=5, w=0.03)
    street_lamp(m, *on(nc, -36.0, -0.35), -0.15); street_lamp(m, *on(nc, 12.0, -0.35), 0.25)
    street_lamp(m, *on(sc, -12.0, 0.35), -0.1, flags=False, toward=-1)
    cctv_pole(m, *on(nc, 5.6, -0.35), -0.2)
    for x in (8.0, 9.6, 11.2):                            # 노란 U자 말뚝
        px, pz = on(nc, x, -0.35)
        m.beam((px - 0.3, 0.14, pz), (px - 0.3, 0.8, pz), 0.07, 0.07, C["yline"]); m.beam((px + 0.3, 0.14, pz), (px + 0.3, 0.8, pz), 0.07, 0.07, C["yline"])
        m.beam((px - 0.3, 0.8, pz), (px + 0.3, 0.8, pz), 0.07, 0.07, C["yline"])
    for x in (-15.0, 16.5):                               # 보도 화분대
        px, pz = on(nc, x, -0.6); m.box((px, 0.14, pz), (1.2, 0.45, 0.5), C["cement"], top=hexcol("#6b5640"))
        blob(m, px - 0.3, 0.75, pz, 0.32, C["plant"], seg=6); blob(m, px + 0.3, 0.72, pz, 0.28, C["plant2"], seg=6)


def people(m):
    """길을 걷거나 책을 고르는 사람 몇 명."""
    spots = [((-25.5, 3.6), 1.75, "#3f6fb5", "#2e3440", 2), ((-24.0, 3.9), -1.4, "#e07a5f", "#3a3f4b", 0),
             ((-1.2, 6.0), 1.6, "#81b29a", "#2f3a45", 0), ((6.4, 5.6), 3.0, "#f2cc8f", "#4a4e69", 2),
             ((-44.0, 0.2), 2.0, "#6d597a", "#2b2d42", 2), ((-12.0, 14.9), -1.6, "#2a9d8f", "#3d405b", 2),
             ((16.0, 2.7), 0.4, "#e63946", "#264653", 0)]
    for k, ((x, z), yaw, shirt, pants, pose) in enumerate(spots):
        standing_person(m, x, 0.14, z, yaw, hexcol(shirt), hexcol(pants), skin=SKIN[k % len(SKIN)], hair=HAIR[k % len(HAIR)],
                        pose=pose, style=("short", "long", "short", "pony", "short", "bun", "long")[k],
                        bag=hexcol("#7a5b3e") if k in (1, 4) else None)


class GridMesh(Mesh):
    """긴 네모 면(띠·난간·전선·기둥 옆면)을 처음부터 2 m 안쪽 칸으로 나눠 그려요.
    굽기 단계가 가늘고 긴 삼각형을 잘게 쪼개며 용량을 낭비하지 않게 하려는 것."""
    LIM = 2.0

    def quad(self, a, b, c, d, col):
        a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
        lu = max(np.linalg.norm(b - a), np.linalg.norm(c - d)); lv = max(np.linalg.norm(d - a), np.linalg.norm(c - b))
        nu, nv = max(1, int(np.ceil(lu / self.LIM - 1e-6))), max(1, int(np.ceil(lv / self.LIM - 1e-6)))
        while np.hypot(lu / nu, lv / nv) > 2.12:                          # 칸 대각선도 짧게
            if lu / nu >= lv / nv: nu += 1
            else: nv += 1
        if nu == 1 and nv == 1:
            Mesh.quad(self, a, b, c, d, col); return
        def P(u, v): return (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
        for i in range(nu):
            for j in range(nv):
                u0, u1, v0, v1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                Mesh.quad(self, P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1), col)


def presplit(m, lmax=2.15):
    """긴 삼각형을 가장 긴 변의 가운데에서 둘로 나눠(필요한 만큼만) 굽기 단계가 전선·기둥 같은
    가늘고 긴 면을 네 조각씩 잘게 쪼개느라 용량을 쓰지 않게 해요."""
    T = np.asarray(m.p, float)[np.asarray(m.i).reshape(-1, 3)]
    Cc = np.asarray(m.c, float)[np.asarray(m.i).reshape(-1, 3)]
    for _ in range(14):
        L = np.stack([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1),
                      np.linalg.norm(T[:, 0] - T[:, 2], axis=1)], 1)
        k = L.argmax(1); big = L.max(1) > lmax
        if not big.any(): break
        keepT, keepC = [T[~big]], [Cc[~big]]
        for e in range(3):
            sel = big & (k == e)
            if not sel.any(): continue
            a, b, c = e, (e + 1) % 3, (e + 2) % 3                 # 변 a→b 를 나눠요
            t, q = T[sel], Cc[sel]
            mt, mc = (t[:, a] + t[:, b]) / 2, (q[:, a] + q[:, b]) / 2
            for first in (True, False):
                nt, nc = t.copy(), q.copy()
                if first: nt[:, b], nc[:, b] = mt, mc
                else: nt[:, a], nc[:, a] = mt, mc
                keepT.append(nt); keepC.append(nc)
        T, Cc = np.concatenate(keepT), np.concatenate(keepC)
    m.p = [tuple(v) for v in T.reshape(-1, 3)]; m.c = [tuple(v) for v in Cc.reshape(-1, Cc.shape[-1])]
    m.i = list(range(len(m.p)))
    return m


def build():
    m = GridMesh()
    b3_daechang_jiphyeonjeon(m); b5_photo_studio(m); b5_1_abel(m); b7_west_and_back(m); b7_east(m)
    b9_hanmi(m); b9_1_samsung(m); b11_corner(m); south_row(m)
    nc, sc, nline, sline = street(m)
    poles_and_wires(m, nc, sc); people(m)
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "baedari", "baedari.glb")
    m = build()
    print("tris", len(m.i) // 3)
    presplit(m)
    print("presplit tris", len(m.i) // 3)
    save_small(m, out, "baedari")
