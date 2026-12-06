"""아트센터인천(콘서트홀, 2018 개관)을 코드로 만듭니다. (AI 생성 아님)

설계 디자인캠프문박 디엠피(박승홍). 지상 7층, 높이 42.8 m, 겉은 주황빛 컬러노출콘크리트와 유리.
'지휘봉을 든 손' 모양: 꼭대기 덩어리가 북동쪽(광장 쪽) 유리 로비 위로 손바닥처럼 크게 튀어나와 있고,
그 밑면은 마름모 무늬 어두운 타일, 유리벽은 큰 삼각형 면으로 접혀 있어요.
바다(서·남쪽)를 보는 면은 단단한 주황 벽에 가로 루버 띠와 큰 창, 남동 모서리에 위아래로 트인 유리 틈이 있어요.
둘레: 서·남쪽 바닷가 호안(흰 난간벽 + 돌 쌓은 비탈), 산책길과 잔디, 건물 앞마당, 북쪽 광장의 둥근 화단, 동쪽 화단.
나머지 땅은 지도 바탕이 그대로 보이게 비워 둬요.

참고 자료 (치수·배치는 어림값):
  - 건물 바닥 모양·높이: OpenStreetMap way 376714091 (ODbL), 바닷가 선: way 367287220
  - 생김새: 설계사 공개 사진(월간 SPACE 2018년 1월호 기사), 위성 사진(지붕 모양·천창 위치)
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.62612, 37.39323].
사용: python tools/make_art_center.py assets/art-center/art-center.glb
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, tree, blob, _soft

H = 42.8                      # 지붕 끝 높이 (설계 자료)
C = {k: hexcol(v) for k, v in dict(
    oran="#cf8057", rev="#ad6543", soffit="#545e5c", sline="#8b9591",
    glass="#8ec0c8", glass2="#79adba", glass3="#a7d0d5", mull="#3f484e", floor="#d4d6d2",
    roof="#d9d8d2", roof2="#c4c3bd", coping="#ebe9e3", dark="#4b4e4d", louvb="#3a3b3a", louv="#cdb3a2",
    pave="#e9e4da", pave2="#dcd6ca", path="#efeae0", lawn="#8fb55c", lawn2="#7fa64f", bed="#7b6a52",
    wall="#e8e4db", wood="#9a7a5c", steel="#6d7479").items()}
ROCKS = [hexcol(c) for c in ("#bdb8ad", "#aaa59a", "#cfcabf", "#9d988d", "#c4bdb0")]
SHRUB = [hexcol(c) for c in ("#4f8f4a", "#5ea64c", "#6aa84f")]


def P3(xz, y): return np.array([xz[0], y, xz[1]], float)
def L2(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def tone(col, k, amt=0.04):
    h = ((k * 2654435761) & 0xffffffff) / 0xffffffff - 0.5
    return [min(1.0, c * (1 + amt * h)) for c in col]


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
    """다각형 바닥(높이 y). colf(x, z) → 색."""
    for a, b, c in earclip(poly):
        pa, pb, pc = poly[a], poly[b], poly[c]
        cx, cz = (pa[0] + pb[0] + pc[0]) / 3, (pa[1] + pb[1] + pc[1]) / 3
        m.tri(P3(pa, y), P3(pb, y), P3(pc, y), colf(cx, cz))


# ── 벽 한 면: 판(패널) 무늬 + 창·루버 구멍 ─────────────────────────────────────────
def face(m, Q, ops=(), pw=3.0, ph=3.0, col=None, seed=0):
    """Q = (아래 왼쪽, 아래 오른쪽, 위 왼쪽, 위 오른쪽) — 밖에서 볼 때. 네 점이 한 평면이 아니어도 돼요(쌍선형).
    ops = [(s0, s1, t0, t1, 종류, 옵션)] — s 는 왼→오른, t 는 아래→위 (0~1).
      종류: win(유리창) · band(띠창) · louv(가로 루버) · vlouv(세로 루버) · door(어두운 출입구)"""
    col = col or C["oran"]
    P00, P10, P01, P11 = [np.asarray(q, float) for q in Q]
    def B(s, t): return (1 - s) * (1 - t) * P00 + s * (1 - t) * P10 + (1 - s) * t * P01 + s * t * P11
    W = (np.linalg.norm(P10 - P00) + np.linalg.norm(P11 - P01)) / 2
    Hh = (np.linalg.norm(P01 - P00) + np.linalg.norm(P11 - P10)) / 2
    n = np.cross(P10 - P00, P01 - P00) + np.cross(P11 - P01, P11 - P10); n /= np.linalg.norm(n)
    ss = list(np.linspace(0, 1, max(1, int(round(W / pw))) + 1)); tt = list(np.linspace(0, 1, max(1, int(round(Hh / ph))) + 1))
    for o in ops: ss += [o[0], o[1]]; tt += [o[2], o[3]]
    ss = np.unique(np.round(ss, 5)); tt = np.unique(np.round(tt, 5))
    for i in range(len(ss) - 1):
        for j in range(len(tt) - 1):
            sc, tc = (ss[i] + ss[i + 1]) / 2, (tt[j] + tt[j + 1]) / 2
            if any(o[0] <= sc <= o[1] and o[2] <= tc <= o[3] for o in ops): continue
            k = int(sc * W / pw) * 131 + int(tc * Hh / ph) * 17 + seed * 7919
            m.quad(B(ss[i], tt[j]), B(ss[i + 1], tt[j]), B(ss[i + 1], tt[j + 1]), B(ss[i], tt[j + 1]), tone(col, k))
    for o in ops:
        s0, s1, t0, t1, kind = o[:5]; opt = o[5] if len(o) > 5 else {}
        d = opt.get("depth", {"win": 0.45, "band": 0.35, "louv": 0.9, "vlouv": 0.7, "door": 0.8}[kind])
        R = [B(s0, t0), B(s1, t0), B(s1, t1), B(s0, t1)]; K = [r - n * d for r in R]
        for a in range(4):
            m.quad(R[a], R[(a + 1) % 4], K[(a + 1) % 4], K[a], C["rev"] if a != 0 else tone(C["rev"], 3, 0.2))
        def Bk(s, t): return B(s, t) - n * d
        w_ = W * (s1 - s0); h_ = Hh * (t1 - t0)
        if kind in ("win", "band", "door"):
            gc = C["dark"] if kind == "door" else tone(C["glass"] if (seed + int(s0 * 10)) % 2 else C["glass2"], seed + int(t0 * 50), 0.1)
            m.quad(K[0], K[1], K[2], K[3], gc)
            mw = opt.get("mw", 1.6 if kind != "band" else 1.9); mh = opt.get("mh", 2.1)
            nv = max(1, int(round(w_ / mw))); nh = max(1, int(round(h_ / mh)))
            for a in range(1, nv):
                s = s0 + (s1 - s0) * a / nv
                m.beam(Bk(s, t0) + n * 0.05, Bk(s, t1) + n * 0.05, 0.12, 0.1, C["mull"])
            if kind != "band":
                for a in range(1, nh):
                    t = t0 + (t1 - t0) * a / nh
                    m.beam(Bk(s0, t) + n * 0.05, Bk(s1, t) + n * 0.05, 0.1, 0.12, C["mull"])
        elif kind == "louv":
            m.quad(K[0], K[1], K[2], K[3], C["louvb"])
            gap = opt.get("gap", 0.55); nl = max(2, int(h_ / gap))
            for a in range(nl):
                t = t0 + (t1 - t0) * (a + 0.6) / nl
                fa, fb = B(s0, t) - n * 0.08, B(s1, t) - n * 0.08          # 앞 끝(조금 아래로 기울어요)
                ba, bb = B(s0, t + 0.22 / Hh) - n * (d - 0.05), B(s1, t + 0.22 / Hh) - n * (d - 0.05)
                lc = tone(C["louv"], a + seed, 0.05)
                m.quad(fa, fb, bb, ba, lc)
                dn = np.array([0, -0.09, 0]); m.quad(fa, fb, fb + dn, fa + dn, lc)
        elif kind == "vlouv":
            m.quad(K[0], K[1], K[2], K[3], hexcol("#6a625b"))
            gap = opt.get("gap", 0.7); nl = max(2, int(w_ / gap))
            for a in range(nl):
                s = s0 + (s1 - s0) * (a + 0.5) / nl
                m.quad(B(s, t0) - n * 0.06, B(s, t1) - n * 0.06, Bk(s + 0.12 / W, t1) + n * 0.05, Bk(s + 0.12 / W, t0) + n * 0.05,
                       tone(C["louv"], a, 0.05))


# ── 평면 (OSM 바닥 모양 = 꼭대기 덩어리 테두리) ─────────────────────────────────
A, B_, Cc, D, E, F = (-17.6, -44.8), (32.4, -37.3), (37.5, 4.2), (22.1, 40.8), (-29.6, 39.4), (-38.5, -4.5)
N1 = L2(A, B_, 0.42)                                  # 북쪽 면: 여기서 동쪽은 유리 로비
def _u(p, q): v = np.subtract(q, p); return v / np.linalg.norm(v)
SLOT = 3.2                                            # 남동 모서리의 위아래로 트인 유리 틈
D1 = tuple(np.add(D, -_u(Cc, D) * SLOT)); D2 = tuple(np.add(D, _u(D, E) * SLOT))
Di = tuple(np.add(D1, np.subtract(D2, D)))
CEN = (-2.0, 0.0)


def inset(p, dist, q=CEN):
    v = np.subtract(q, p); return tuple(np.add(p, v / np.linalg.norm(v) * dist))


def body(m):
    """바다 쪽 단단한 몸통 (C → D1 → [유리 틈] → D2 → E → F → A → N1).
    꼭짓점마다 땅·접힘·꼭대기 세 높이의 자리가 따로 있어, 면이 비스듬히 접히며 모가 난 덩어리가 돼요.
    접힘 높이도 꼭짓점마다 달라 접힌 금이 비스듬히 지나가요(남쪽·남서쪽 면)."""
    top = dict(C=Cc, D1=D1, Di=Di, D2=D2, E=E, F=F, A=A, N1=N1)
    fold = dict(top); grd = dict(top)
    fy = dict(C=9.0, D1=9.0, Di=9.0, D2=5.0, E=17.0, F=12.0, A=8.0, N1=8.0)          # 접힘 높이
    sN = np.array([0.027, 1.0]); sN /= np.linalg.norm(sN)                          # 남쪽 면 바깥 방향
    wN = np.array([-0.98, 0.2]); wN /= np.linalg.norm(wN)                          # 남서쪽 면 바깥 방향
    grd["D2"] = tuple(np.add(D2, -sN * 2.2))                                       # 남쪽 면 아래: 안으로 비스듬히
    fold["E"] = tuple(np.add(E, (-3.2, 2.0)))                                      # 남서 모서리: 중간이 밖으로 불룩
    grd["E"] = tuple(np.add(E, (2.6, -3.8)))
    fold["F"] = tuple(np.add(F, (-3.4, 0.4))); grd["F"] = tuple(np.add(F, (-1.4, 0.2)))
    fold["A"] = tuple(np.add(A, (-1.2, -0.8)))
    up = {  # 접힘~꼭대기 (s 왼→오른, t 아래→위, 밖에서 볼 때)
        ("C", "D1"): [(0.40, 0.56, 0.64, 0.92, "win", dict(mw=1.4)), (0.1, 0.52, 0.38, 0.46, "band"),
                      (0.18, 0.28, 0.08, 0.18, "win"), (0.54, 0.64, 0.08, 0.18, "win")],
        ("D2", "E"): [(0.16, 0.6, 0.8, 0.95, "win", dict(mw=1.5, mh=2.6)), (0.1, 0.6, 0.42, 0.62, "louv"),
                      (0.7, 0.88, 0.48, 0.56, "band")],
        ("E", "F"): [(0.14, 0.8, 0.6, 0.86, "louv"), (0.86, 0.94, 0.16, 0.8, "win", dict(mw=1.0))],
        ("F", "A"): [(0.1, 0.19, 0.1, 0.9, "vlouv"), (0.3, 0.62, 0.52, 0.76, "louv"), (0.7, 0.78, 0.2, 0.92, "win", dict(mw=1.0))],
        ("A", "N1"): [(0.12, 0.7, 0.66, 0.8, "band"), (0.12, 0.7, 0.4, 0.48, "band")],
    }
    lo = {  # 땅~접힘
        ("C", "D1"): [(0.08, 0.6, 0.0, 0.42, "win", dict(mw=2.0))],
        ("D2", "E"): [(0.04, 0.8, 0.0, 0.36, "band", dict(mw=2.2))],
        ("E", "F"): [(0.22, 0.72, 0.36, 0.66, "louv"), (0.76, 0.9, 0.0, 0.3, "door")],
        ("F", "A"): [(0.62, 0.8, 0.0, 0.55, "door")],
        ("A", "N1"): [(0.5, 0.92, 0.0, 0.5, "win", dict(mw=2.0))],
    }
    ring = ["C", "D1", "D2", "E", "F", "A", "N1"]
    def band(pa, pb, ya, yb, qa, qb, za, zb, ops, seed):
        """아래 두 점(pa@ya, pb@yb) 과 위 두 점(qa@za, qb@zb) 사이 면."""
        a, b = np.array(qa, float), np.array(qb, float); mid = (a + b) / 2
        nout = mid - np.array(CEN); right = np.array([nout[1], -nout[0]])
        if np.dot(b - a, right) < 0: pa, pb, ya, yb, qa, qb, za, zb = pb, pa, yb, ya, qb, qa, zb, za
        face(m, (P3(pa, ya), P3(pb, yb), P3(qa, za), P3(qb, zb)), ops, pw=3.6, ph=4.4, seed=seed)
    for k in range(len(ring) - 1):
        p, q = ring[k], ring[k + 1]
        if p == "D1":                                   # 유리 틈 (두 면)
            for a, b in (("D1", "Di"), ("Di", "D2")):
                glz = [(0.0, 1.0, 0.0, 1.0, "win", dict(depth=0.08, mw=1.2, mh=3.0))]
                band(grd[a], grd[b], 0, 0, fold[a], fold[b], fy[a], fy[b], glz, k)
                band(fold[a], fold[b], fy[a], fy[b], top[a], top[b], H, H, glz, k)
            continue
        band(grd[p], grd[q], 0, 0, fold[p], fold[q], fy[p], fy[q], lo.get((p, q), ()), k * 3)
        band(fold[p], fold[q], fy[p], fy[q], top[p], top[q], H, H, up.get((p, q), ()), k * 3 + 1)
    return top


# ── 북동쪽 유리 로비 + 그 위로 튀어나온 '손바닥' ────────────────────────────────
#   꼭짓점 0(N1 쪽 끝) · 1 · 2(B 모서리) · 3 · 4 · 5(C 쪽 끝). 유리는 땅에서 안으로 깊이 들어가 있고
#   위로 갈수록 밖으로 기울어요. 네모 칸마다 대각선으로 접어 큰 삼각형 유리면이 엇갈려요.
GL_OUT = [N1, L2(A, B_, 0.72), B_, L2(B_, Cc, 0.42), L2(B_, Cc, 0.8), Cc]        # 테두리(손바닥 끝)
GL_TOP = [(3.2, -38.4), (16.8, -35.6), (27.4, -31.0), (31.2, -18.0), (33.4, -4.6), (32.6, 2.8)]   # 높이 Y_TOP
GL_BOT = [(2.6, -35.2), (15.4, -32.4), (17.8, -19.6), (27.6, -15.2), (26.4, -4.0), (29.6, 2.2)]   # 땅 (안·밖 번갈아)
Y_TOP = 27.0
Y_SO = [Y_TOP + 0.6, 33.4, 35.8, 33.8, 31.2, Y_TOP + 0.6]                        # 손바닥 끝 밑면 높이 (바깥으로 갈수록 높아요)


def _tri_lines(m, T, normal_out, planes, w, col, off=0.05):
    """삼각형 T(3점)를 평면들(법선 nv, 값 c: nv·x = c)로 잘라 선(막대)을 그려요."""
    for nv, cs in planes:
        dvals = T @ nv
        for c in cs:
            pts = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                da, db = dvals[a] - c, dvals[b] - c
                if (da < 0) != (db < 0) and abs(da - db) > 1e-9:
                    pts.append(T[a] + (T[b] - T[a]) * (da / (da - db)))
            if len(pts) == 2 and np.linalg.norm(pts[1] - pts[0]) > 0.05:
                m.beam(pts[0] + normal_out * off, pts[1] + normal_out * off, w, w * 0.8, col)


def lobby(m):
    inside = np.array([5.0, 12.0, -12.0])                                       # 로비 안쪽 한 점
    for k in range(len(GL_BOT) - 1):
        b0, b1, t0, t1 = P3(GL_BOT[k], 0), P3(GL_BOT[k + 1], 0), P3(GL_TOP[k], Y_TOP), P3(GL_TOP[k + 1], Y_TOP)
        tris = [(b0, b1, t1), (b0, t1, t0)] if k % 2 == 0 else [(b0, b1, t0), (b1, t1, t0)]
        d = b1 - b0; d[1] = 0; d /= np.linalg.norm(d)
        for i, (a, b, c) in enumerate(tris):
            T = np.array([a, b, c]); nn = np.cross(b - a, c - a); nn /= np.linalg.norm(nn)
            if np.dot(nn, T.mean(0) - inside) < 0: nn = -nn
            sky = 0.5 + 0.5 * nn[1]
            gc = mix(C["glass2"], C["glass3"], 0.15 + 0.6 * sky + 0.12 * ((k * 2 + i) % 3))
            m.tri(a, b, c, gc)
            _tri_lines(m, T, nn, [(np.array([0, 1.0, 0]), [6.5, 13.0, 19.5])], 0.36, C["floor"])            # 층 바닥판
            _tri_lines(m, T, nn, [(np.array([0, 1.0, 0]), [3.25, 9.75, 16.25, 22.75])], 0.1, C["mull"])
            _tri_lines(m, T, nn, [(d, list(np.dot(b0, d) + np.arange(-21.0, 60, 2.4)))], 0.12, C["mull"])
            for e0, e1 in ((a, b), (b, c), (c, a)):                                        # 접힌 금: 굵은 틀
                m.beam(e0 + nn * 0.08, e1 + nn * 0.08, 0.3, 0.26, C["mull"])
    # 유리 양 끝을 몸통 모서리(N1, C)와 잇는 주황 벽
    for k, ec in ((0, N1), (len(GL_BOT) - 1, Cc)):
        q0, q1 = P3(ec, 0), P3(ec, Y_SO[k]); g0, g1 = P3(GL_BOT[k], 0), P3(GL_TOP[k], Y_TOP)
        m.quad(q0, g0, g1, q1, tone(C["oran"], 77 + k, 0.03))
    # 손바닥 밑면 (어두운 타일 + 마름모 줄눈)
    so = [P3(GL_OUT[k], Y_SO[k]) for k in range(len(GL_OUT))]; si = [P3(GL_TOP[k], Y_TOP) for k in range(len(GL_TOP))]
    diag1, diag2 = np.array([1.0, 0, 1.0]) / np.sqrt(2), np.array([1.0, 0, -1.0]) / np.sqrt(2)
    for k in range(len(so) - 1):
        for T in (np.array([si[k], si[k + 1], so[k + 1]]), np.array([si[k], so[k + 1], so[k]])):
            nn = np.cross(T[1] - T[0], T[2] - T[0])
            if np.linalg.norm(nn) < 1e-6: continue
            nn /= np.linalg.norm(nn); nn = nn if nn[1] < 0 else -nn
            m.tri(*T, tone(C["soffit"], k, 0.05))
            _tri_lines(m, T, nn, [(diag1, list(np.arange(-80, 80, 2.6))), (diag2, list(np.arange(-80, 80, 2.6)))], 0.09, C["sline"], off=0.04)
    # 손바닥 바깥 면 (밑면 끝 → 지붕)
    for k in range(len(GL_OUT) - 1):
        p, q = GL_OUT[k], GL_OUT[k + 1]
        face(m, (P3(p, Y_SO[k]), P3(q, Y_SO[k + 1]), P3(p, H), P3(q, H)), pw=3.6, ph=4.4, seed=40 + k)
        m.beam(P3(p, Y_SO[k] - 0.05), P3(q, Y_SO[k + 1] - 0.05), 0.25, 0.25, C["rev"])


# ── 지붕 ──────────────────────────────────────────────────────────────────────
def roof(m):
    ring = [A, N1, B_, Cc, D1, Di, D2, E, F]
    RY = H - 0.9
    fill(m, ring, RY, lambda x, z: mix(C["roof"], C["roof2"], 0.35 * _soft(x, z, 0.6)))
    # 난간벽 (안쪽 면 + 윗면 테두리)
    cen = np.array(CEN)
    for k in range(len(ring)):
        p, q = np.array(ring[k]), np.array(ring[(k + 1) % len(ring)])
        pi, qi = np.array(inset(p, 0.45)), np.array(inset(q, 0.45))
        m.quad(P3(p, H), P3(q, H), P3(qi, H), P3(pi, H), C["coping"])
        m.quad(P3(pi, H), P3(qi, H), P3(qi, RY), P3(pi, RY), C["roof2"])
    # 가운데 움푹한 설비 마당 (격자 덮개)
    x0, x1, z0, z1 = -17.5, 0.5, -15.0, 4.5
    m.box(((x0 + x1) / 2, RY - 0.6, (z0 + z1) / 2), (x1 - x0, 0.62, z1 - z0), C["dark"])
    for k in range(6): m.box((x0 + 1 + k * 3.2, RY, (z0 + z1) / 2), (0.3, 0.5, z1 - z0 - 0.6), C["steel"])
    for k in range(3): m.box(((x0 + x1) / 2, RY, z0 + 2 + k * 7.5), (x1 - x0 - 0.6, 0.5, 0.3), C["steel"])
    for (cx, cz) in ((-12.0, -9.0), (-5.0, -1.0)): m.box((cx, RY - 0.6, cz), (3.5, 2.4, 2.4), C["coping"])
    # 동쪽의 긴 천창 (로비를 밝히는 유리 지붕, 북쪽이 살짝 동쪽으로)
    a, b = np.array((26.5, -27.5)), np.array((21.0, 22.0)); v = (b - a) / np.linalg.norm(b - a); w = np.array([v[1], -v[0]])
    Ls = np.linalg.norm(b - a)
    for k in range(14):
        t0, t1 = k / 14, (k + 1) / 14
        half = 3.0 * np.sin(np.pi * (t0 + t1) / 2) ** 0.4 + 0.6
        p0, p1 = a + v * Ls * t0, a + v * Ls * t1
        ridge0, ridge1 = P3(p0, RY + 1.6), P3(p1, RY + 1.6)
        h0 = 3.0 * np.sin(np.pi * t0) ** 0.4 + 0.6; h1 = 3.0 * np.sin(np.pi * t1) ** 0.4 + 0.6
        for sgn in (1, -1):
            m.quad(P3(p0 + w * sgn * h0, RY + 0.4), P3(p1 + w * sgn * h1, RY + 0.4), ridge1, ridge0, C["glass"] if sgn > 0 else C["glass2"])
            m.beam(P3(p0 + w * sgn * h0, RY + 0.4), ridge0, 0.12, 0.12, C["mull"])
        m.quad(P3(p0 + w * h0, RY), P3(p1 + w * h1, RY), P3(p1 + w * h1, RY + 0.4), P3(p0 + w * h0, RY + 0.4), C["coping"])
        m.quad(P3(p0 - w * h0, RY), P3(p1 - w * h1, RY), P3(p1 - w * h1, RY + 0.4), P3(p0 - w * h0, RY + 0.4), C["coping"])
    m.beam(P3(a, RY + 1.6), P3(b, RY + 1.6), 0.18, 0.18, C["mull"])
    # 서쪽 작은 천창, 남쪽 설비 루버 상자, 실외기
    m.box((-30.0, RY, 4.0), (2.6, 0.9, 11.0), C["glass2"]); m.box((-30.0, RY + 0.9, 4.0), (2.8, 0.12, 11.2), C["mull"])
    m.box((-12.0, RY, 24.0), (22.0, 2.0, 5.0), C["coping"])
    for k in range(9): m.box((-12.0, RY + 0.3 + k * 0.18, 26.55), (21.6, 0.06, 0.12), C["steel"])
    for (cx, cz) in ((-3.0, -19.0), (0.5, -19.0), (8.0, 14.0), (12.0, 14.0), (-26.0, -16.0)):
        m.box((cx, RY, cz), (2.6, 1.4, 1.6), C["coping"]); m.box((cx, RY + 1.4, cz), (1.2, 0.08, 1.2), C["dark"])


# ── 둘레: 호안·산책길·잔디·광장·화단·나무 ──────────────────────────────────────
W_TOE = [(-48.0, -66.0), (-48.7, -31.4), (-50.4, 38.4), (-58.9, 39.8), (-57.9, 68.1), (-56.5, 70.6), (-53.8, 71.7), (-49.7, 71.5), (62.0, 59.4)]
PAR = [(-41.5, -66.0), (-42.4, 31.5), (-51.6, 33.2), (-51.0, 61.0), (-47.6, 64.0), (62.0, 52.4)]   # 흰 난간벽 (바다 쪽 땅 끝)


def _seg_dist(p, a, b):
    a, b, p = np.array(a), np.array(b), np.array(p); t = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1)
    return np.linalg.norm(p - (a + (b - a) * t))


def poly_dist(p, L): return min(_seg_dist(p, L[k], L[k + 1]) for k in range(len(L) - 1))


def rock(m, x, y, z, r, rng):
    """낮은 다면체 바위 (납작하고 모가 난)."""
    ph = (1 + 5 ** 0.5) / 2
    V0 = np.array([(-1, ph, 0), (1, ph, 0), (-1, -ph, 0), (1, -ph, 0), (0, -1, ph), (0, 1, ph), (0, -1, -ph), (0, 1, -ph),
                   (ph, 0, -1), (ph, 0, 1), (-ph, 0, -1), (-ph, 0, 1)], float)
    V0 /= np.linalg.norm(V0[0]); V0 *= rng.uniform(0.75, 1.15, (12, 1)); V0[:, 1] *= rng.uniform(0.45, 0.7)
    a = rng.uniform(0, np.pi); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Vt = V0 @ R.T * r + np.array([x, y, z])
    Fi = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
          (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    col = ROCKS[rng.integers(0, len(ROCKS))]
    Vt[:, 1] = np.maximum(Vt[:, 1], 0.0)            # 지도는 땅·물이 높이 0 이라 그 아래로는 내려가지 않게 (게임이 가장 낮은 점을 0 에 맞춰요)
    for f in Fi:
        if Vt[list(f), 1].max() < 0.03: continue
        m.tri(Vt[f[0]], Vt[f[1]], Vt[f[2]], tone(col, int(rng.integers(0, 999)), 0.08))


def site(m, rng):
    # 건물 둘레 앞마당만 돌로 깔아요 (나머지 땅은 지도 바탕이 그대로 보여 경계가 튀지 않게)
    def pave(x, z):
        return tone(mix(C["pave"], C["pave2"], 0.5 * _soft(x, z, 0.5)), int(x // 3) * 31 + int(z // 3) * 7, 0.03)
    fill(m, round_offset(BODY_RING, 7.0), 0.04, pave)
    # 산책길 (난간벽 안쪽을 따라)
    from glbkit import ribbon
    path = []
    for k in range(len(PAR) - 1):
        a, b = np.array(PAR[k]), np.array(PAR[k + 1]); n = int(np.linalg.norm(b - a) / 2) + 1
        for t in np.linspace(0, 1, n, endpoint=False): path.append(a + (b - a) * t)
    path.append(np.array(PAR[-1]))
    P = np.array(path); off = []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); nrm = np.array([d[1], -d[0]])
        q = P[i] + nrm * 3.4
        if np.hypot(*(q - np.array(CEN))) > np.hypot(*(P[i] - nrm * 3.4 - np.array(CEN))): q = P[i] - nrm * 3.4
        off.append(q)
    off = np.array(off)
    # 모서리를 부드럽게 (짧은 이동 평균)
    sm = off.copy()
    for _ in range(6): sm[1:-1] = (sm[:-2] + sm[1:-1] * 2 + sm[2:]) / 4
    ribbon(m, sm, 5.0, 0.07, C["path"], hexcol("#d8d1c3"))
    # 잔디 띠 (산책길 안쪽 ~ 건물 2.5 m 앞, 서·남쪽) — 산책길을 따라가는 띠라 가장자리가 매끈해요
    nin = []
    for i in range(len(sm)):
        d = sm[min(i + 1, len(sm) - 1)] - sm[max(i - 1, 0)]; d /= np.linalg.norm(d); nrm = np.array([d[1], -d[0]])
        if np.hypot(*(sm[i] + nrm - np.array(CEN))) > np.hypot(*(sm[i] - nrm - np.array(CEN))): nrm = -nrm
        nin.append(nrm)
    def lawn_w(q):
        return float(np.clip(poly_dist(q, BODY_RING + [BODY_RING[0]]) - 3.0 - 4.5, 0.0, 9.0)) if not inside_body(*q) else 0.0
    LW = [lawn_w(sm[i]) if sm[i][1] > -56 else 0.0 for i in range(len(sm))]
    for _ in range(3): LW[1:-1] = [(LW[i - 1] + 2 * LW[i] + LW[i + 1]) / 4 for i in range(1, len(LW) - 1)]
    for i in range(len(sm) - 1):
        if LW[i] < 0.3 and LW[i + 1] < 0.3: continue
        a0, a1 = sm[i] + nin[i] * 3.0, sm[i + 1] + nin[i + 1] * 3.0
        b0, b1 = sm[i] + nin[i] * (3.0 + LW[i]), sm[i + 1] + nin[i + 1] * (3.0 + LW[i + 1])
        col = mix(C["lawn"], C["lawn2"], _soft(*sm[i], 0.7))
        m.quad(P3(a0, 0.09), P3(a1, 0.09), P3(b1, 0.09), P3(b0, 0.09), col)
    # 흰 난간벽
    for k in range(len(PAR) - 1):
        a, b = np.array(PAR[k]), np.array(PAR[k + 1]); d = (b - a) / np.linalg.norm(b - a); nrm = np.array([d[1], -d[0]]) * 0.25
        for s in (1, -1):
            m.quad(P3(a + nrm * s, 0), P3(b + nrm * s, 0), P3(b + nrm * s, 1.05), P3(a + nrm * s, 1.05), C["wall"])
        m.quad(P3(a + nrm, 1.05), P3(b + nrm, 1.05), P3(b - nrm, 1.05), P3(a - nrm, 1.05), tone(C["wall"], 5, 0.1))
    # 돌 비탈 (난간벽 바깥 → 물가)
    for k in range(len(PAR) - 1):
        a, b = np.array(PAR[k]), np.array(PAR[k + 1]); Lk = np.linalg.norm(b - a); d = (b - a) / Lk; nrm = np.array([d[1], -d[0]])
        if np.dot(nrm, a - np.array(CEN)) < 0: nrm = -nrm
        for t in np.arange(0, Lk, 1.25):
            base = a + d * t
            width = max(2.0, poly_dist(base, W_TOE) + 0.6)
            for u in np.arange(0.5, width, 1.15):
                p = base + nrm * (u + rng.uniform(-0.3, 0.3)) + d * rng.uniform(-0.4, 0.4)
                y = 0.75 * (1 - u / width) - 0.1
                rock(m, p[0], y, p[1], rng.uniform(0.55, 0.85), rng)
    # 비탈 밑바닥(돌 사이 틈이 비치지 않게)
    for k in range(len(PAR) - 1):
        a, b = np.array(PAR[k]), np.array(PAR[k + 1]); d = (b - a) / np.linalg.norm(b - a); nrm = np.array([d[1], -d[0]])
        if np.dot(nrm, a - np.array(CEN)) < 0: nrm = -nrm
        wa, wb = poly_dist(a, W_TOE), poly_dist(b, W_TOE)
        m.quad(P3(a + nrm * 0.25, 0.6), P3(b + nrm * 0.25, 0.6), P3(b + nrm * (wb + 0.4), 0.02), P3(a + nrm * (wa + 0.4), 0.02), hexcol("#8e897e"))
    # 북쪽 광장: 둥근 화단(나무), 긴 의자
    for (cx, cz, r) in ((-24.0, -57.0, 3.6), (-4.0, -59.5, 3.2), (16.0, -57.5, 3.6), (38.0, -55.0, 3.0)):
        a = np.linspace(0, 2 * np.pi, 25)
        for k in range(24):
            p0, p1 = (cx + r * np.cos(a[k]), cz + r * np.sin(a[k])), (cx + r * np.cos(a[k + 1]), cz + r * np.sin(a[k + 1]))
            m.quad(P3(p0, 0.0), P3(p1, 0.0), P3(p1, 0.55), P3(p0, 0.55), C["wall"])
            q0, q1 = (cx + (r - 0.35) * np.cos(a[k]), cz + (r - 0.35) * np.sin(a[k])), (cx + (r - 0.35) * np.cos(a[k + 1]), cz + (r - 0.35) * np.sin(a[k + 1]))
            m.quad(P3(p0, 0.55), P3(p1, 0.55), P3(q1, 0.55), P3(q0, 0.55), C["coping"])
            m.tri(P3((cx, cz), 0.5), P3(q0, 0.5), P3(q1, 0.5), C["bed"])
        tree(m, cx, cz, rng, kind="round", h=rng.uniform(6.5, 8.0), y0=0.5)
        for k in range(4):
            aa = rng.uniform(0, 2 * np.pi); blob(m, cx + np.cos(aa) * r * 0.55, 0.85, cz + np.sin(aa) * r * 0.55, 0.7, SHRUB[k % 3], seg=6)
    for (cx, cz, yaw) in ((-14.0, -52.0, 0.0), (6.0, -53.0, 0.1), (27.0, -50.5, 0.15)):
        m.box((cx, 0.0, cz), (4.0, 0.45, 0.9), C["wood"], yaw=yaw)
    # 동쪽 화단 (원형 광장 쪽)
    for z in np.arange(-36.0, 30.0, 7.5):
        x = 52.0 + 2.0 * np.sin(z * 0.2)
        m.box((x, 0.0, z), (5.0, 0.45, 5.6), C["wall"]); m.box((x, 0.45, z), (4.4, 0.06, 5.0), C["bed"])
        tree(m, x, z, rng, kind="round" if int(z) % 3 else "autumn", h=rng.uniform(5.5, 7.0), y0=0.5)
    # 서·남쪽 잔디 위 나무 (산책길 따라)
    for k in range(0, len(sm), 5):
        q = sm[k]
        for side in (1,):
            d = sm[min(k + 1, len(sm) - 1)] - sm[max(k - 1, 0)]; d /= np.linalg.norm(d); nrm = np.array([d[1], -d[0]])
            p = q + nrm * 4.6
            if np.hypot(*(p - np.array(CEN))) > np.hypot(*(q - np.array(CEN))): p = q - nrm * 4.6
            if inside_body(p[0], p[1], 3.5) or p[1] < -60: continue
            tree(m, p[0], p[1], rng, kind=["round", "round", "dark", "cherry"][k // 5 % 4], h=rng.uniform(5.0, 6.8), y0=0.09)
    # 가로등
    for k in range(3, len(sm), 9):
        q = sm[k]; m.cyl((q[0], q[1]), 0.09, 0.07, 0, 4.2, hexcol("#3d4448"), seg=6); m.box((q[0], 4.2, q[1]), (0.5, 0.18, 0.5), hexcol("#f4ecd0"))


def in_poly(p, poly):
    x, z = p; ins = False
    for i in range(len(poly)):
        (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % len(poly)]
        if (z1 > z) != (z2 > z) and x < x1 + (z - z1) * (x2 - x1) / (z2 - z1): ins = not ins
    return ins


BODY_RING = [A, B_, Cc, D, E, F]


def round_offset(poly, r, step=12):
    """볼록 다각형을 r 만큼 밖으로 넓히고 모서리를 둥글게."""
    P = [np.array(p, float) for p in poly]; n = len(P); cen = np.mean(P, 0); out = []
    def nrm(a, b):
        d = (b - a) / np.linalg.norm(b - a); v = np.array([d[1], -d[0]])
        return v if np.dot(v, (a + b) / 2 - cen) > 0 else -v
    for k in range(n):
        n0, n1 = nrm(P[k - 1], P[k]), nrm(P[k], P[(k + 1) % n])
        a0, a1 = np.arctan2(n0[1], n0[0]), np.arctan2(n1[1], n1[0])
        da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
        for t in np.linspace(0, 1, max(2, int(abs(da) / np.radians(step)) + 2)):
            a = a0 + da * t; out.append(tuple(P[k] + r * np.array([np.cos(a), np.sin(a)])))
    return out
def inside_body(x, z, margin=0.0):
    if in_poly((x, z), BODY_RING): return True
    return poly_dist((x, z), BODY_RING + [BODY_RING[0]]) < margin


def build():
    m = Mesh(); rng = np.random.default_rng(11)
    body(m); lobby(m); roof(m); site(m, rng)
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "art-center", "art-center.glb")
    m = build()
    print("tris", len(m.i) // 3)
    save_small(m, out, "art-center")
