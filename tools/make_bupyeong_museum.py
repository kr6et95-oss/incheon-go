"""부평역사박물관(2007년 3월 개관, 부평문화원과 한 건물)을 코드로 만듭니다. (AI 생성 아님)

지상 2층·지하 1층. 동서로 긴 건물(약 66 × 21 m)이 남쪽 굴포로를 보고 서 있어요. 서쪽부터:
  - 서쪽 끝 계단탑(높이 약 13.2 m): 베이지 판넬, 꼭대기에 '부평역사박물관' 글자와 둥근 표지,
    북서 모서리의 세로 유리띠와 위쪽 가로 띠창, 가로로 튀어나온 차양 두 줄, 1층 차고 문
  - 서관(문화원·농경문화실): 1층은 흰 콘크리트 기둥과 보(열주) 뒤로 깊은 회랑과 짙은 나무 벽·창,
    2층은 짙은 회색 금속판(세로 줄눈)에 구리빛 점무늬 네모판, 그 위 짙은 나무 띠, 동쪽 끝은 나무 벽과 세로 창.
    지붕 위로 얇은 흰 판 지붕이 역삼각 받침 9개(3 m 간격)에 얹혀 남쪽으로 튀어나와 있고, 받침 사이 판에 틈이 있어요.
  - 가운데 현관 탑(약 14.4 m): 노출콘크리트 틀 안에 청록 유리 커튼월, 위로 튀어나온 지붕판, 서쪽 기둥의 담쟁이,
    1층 유리문과 콘크리트 차양. 앞에 분홍 철골 퍼걸러.
  - 동관(기획전시실·부평역사실): 2층을 짙은 유리 회랑이 남·동·북쪽으로 둘러싸고, 가운데 높은 상자 지붕에 태양광 판.
둘레: 남쪽 붉은 벽돌 광장(밝은 줄 무늬), 현관 앞 화강석 바닥(팔각 무늬·노란 점자 블록), 국기 게양대 셋과 가로등,
열주에 걸린 현수막 틀, 동관 앞 잔디 정원과 굽은 길, 길가 가로수, 서쪽 주차장 끝(장애인 주차 칸·화단·소나무),
북쪽 산책길 띠와 무늬 광장 일부. 나머지 땅은 지도 바탕이 그대로 보이게 비워 둬요.

참고 자료 (치수·배치는 어림값):
  - 건물 위치·바닥 모양: OpenStreetMap way 468244481 '부평역사박물관' (ODbL). 지도 묶음 건물 id 69134220 은 OpenFreeMap 타일 번호예요.
  - 지붕 모양·동관 회랑·퍼걸러·광장 무늬: 카카오맵 스카이뷰(위성 사진)를 보고 OSM 과 맞춰 어림
  - 생김새·재료·색: 위키미디어 공용 사진 "부평역사박물관.jpg"(Narubaru7, CC BY 4.0), 한국관광공사 관광정보 사진,
    카카오맵 장소 사진(방문자 블로그), 박물관 누리집 층별 안내도(portal.icbp.go.kr/bphm)
  - 층수·준공: 건축물대장(지상 2층·지하 1층, 2007-01-25 사용승인)
  사진은 모양을 보는 데만 썼고 모델에 넣지 않았어요. 북쪽·동쪽 면은 사진이 없어 남쪽 재료를 이어 어림했어요.

좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.737809, 37.51217].
건물은 긴 축이 동쪽에서 북쪽으로 19.5° 돌아가 있어(방위 70.5°), 아래에서는 건물 축 좌표 (u, v) 로 만든 뒤
마지막에 지도 좌표로 돌려요: u = 건물을 따라 동북동쪽, v = 건물 앞(남남동)쪽.
사용: python tools/make_bupyeong_museum.py assets/bupyeong-museum/bupyeong-museum.glb
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, tree, blob, ribbon, smooth_path, _soft

TH = np.radians(-19.53)                         # 건물 긴 축 (OSM 남쪽 면 방향)
DU = np.array([np.cos(TH), np.sin(TH)])         # u 방향의 (x, z)
DV = np.array([-DU[1], DU[0]])                  # v 방향의 (x, z)

C = {k: hexcol(v) for k, v in dict(
    beige="#cdc6b7", beige_g="#8b857a", white="#e7e5df", white2="#d2cfc7", soffit="#dcd9d1", wtop="#c9c6be",
    char="#393e42", char_g="#222629", wood="#4f3427", wood_g="#241913", cap="#4a3a30",
    perf="#3a2c24", perf_f="#7a5a40", dot="#b88b5e",
    conc="#b6b5af", conc_g="#868680", conc2="#a4a39d", stain="#7d7e79",
    tglass="#74bdc8", tglass2="#5ea7b7", wglass="#5f9ea6", sglass="#86b7ae", dglass="#40596a",
    mull="#a3aaad", mull_d="#2d3236", frame="#ebebe7", garage="#6d7173", door="#2f3437",
    roof="#a2a59f", roof2="#93968f", croof="#c5c1b8", eroof="#4e5855", coping="#dad7cf",
    solar="#2e4f7a", sframe="#c2c6c9", ac="#e4e6e4", fan="#4c5154",
    brick="#a65d48", brick_l="#bb8a74", gran="#d0d0cb", gran_d="#8e9194", gran2="#bebfba",
    pink="#c2607a", lawn="#86ad5c", lawn2="#74a04e", path="#d6d4cc", stamp="#b1afa9", stamp2="#9f9d97",
    hblue="#2f7fd0", line="#f2f2ee", tact="#e2b13a", curb="#cbc9c2", bed="#6e5c47",
    navy="#26314f", maroon="#7b2b37", fblue="#3b6fb6", led="#2a2a2e", vine="#5a7c37", vine2="#6d9143",
    steel="#a3a9ad", lamp="#2f3437", fence="#e3e6e6", blue="#3d78b4", rubber="#2a2a2a").items()}
SHRUB = [hexcol(c) for c in ("#4f8f4a", "#5ea64c", "#46803f")]

# ── 평면 (u, v) 와 높이 ────────────────────────────────────────────────────────
U_W, U_T = -30.0, -26.4          # 계단탑 서쪽 면 / 동쪽 면(= 서관 2층 서쪽 면)
U_C0, U_C1 = 1.0, 10.2           # 현관 탑 서쪽 면 / 동쪽 면
U_E = 36.0                       # 동관 동쪽 끝
V_N = -12.6                      # 북쪽 면 (서관·동관)
V_TS = 2.4                       # 계단탑 남쪽 면
V_S1 = 3.3                       # 서관 1층 벽 (회랑 안쪽)
V_S2 = 5.9                       # 서관 2층 남쪽 면
V_P = 6.3                        # 열주(흰 보·기둥) 바깥 면
V_CN, V_CG, V_CF = -13.8, 6.6, 9.2   # 현관 탑 북쪽 면 / 유리벽 / 콘크리트 틀 앞 끝
V_ES = 8.6                       # 동관 남쪽 면 (2층 유리 회랑)
Y1 = 5.3                         # 2층 바닥선 = 열주 위
YC = 8.7                         # 금속판 위 끝 = 나무 띠 아래
YP, YR = 10.9, 10.2              # 서관 난간 위 / 지붕 면
YS0, YS1 = 11.2, 11.55           # 판 지붕 아래 / 위
YT = 13.2                        # 계단탑
YK = 14.0                        # 현관 탑 벽 위 (지붕판 14.0 ~ 14.45)
YE, YEB = 11.3, 12.9             # 동관 회랑 지붕 / 가운데 상자
BRK = [-24.8 + 3.0 * k for k in range(9)]   # 판 지붕 받침 자리 (u)


def P(u, y, v): return np.array([u, y, v], float)
def tone(col, k, amt=0.04):
    h = ((int(k) * 2654435761) & 0xffffffff) / 0xffffffff - 0.5
    return [min(1.0, max(0.0, c * (1 + amt * h))) for c in col]
def Wq(a, b, y0, y1):
    """벽 한 면: 밖에서 볼 때 a 가 왼쪽, b 가 오른쪽 (a, b = (u, v))."""
    return (P(a[0], y0, a[1]), P(b[0], y0, b[1]), P(a[0], y1, a[1]), P(b[0], y1, b[1]))


def rect(m, u0, u1, v0, v1, y, col):
    m.quad(P(u0, y, v0), P(u1, y, v0), P(u1, y, v1), P(u0, y, v1), col)


def slab(m, u0, u1, v0, v1, y0, y1, top, side=None, bot=None):
    """두께 있는 판 (위·아래·네 옆)."""
    side = side or top; bot = bot or side
    rect(m, u0, u1, v0, v1, y1, top); rect(m, u0, u1, v0, v1, y0, bot)
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        m.quad(P(a[0], y0, a[1]), P(b[0], y0, b[1]), P(b[0], y1, b[1]), P(a[0], y1, a[1]), side)


# ── 벽 한 면: 판넬 줄눈 + 창·문 구멍 ───────────────────────────────────────────
def clad(m, Q, ops=(), pw=1.8, ph=0.6, col=None, gcol=None, seed=0, out=0.04, gap=0.03, amt=0.05):
    """Q = (아래 왼쪽, 아래 오른쪽, 위 왼쪽, 위 오른쪽) — 밖에서 볼 때.
    판넬(pw × ph)마다 색을 조금씩 바꾸고, gcol 을 주면 판넬을 out 만큼 앞으로 내고 사이에 줄눈(gcol)을 남겨요.
    ops = [(s0, s1, t0, t1, 종류, 옵션)] — s 는 왼→오른, t 는 아래→위 (0~1). 종류: win · gdoor · garage · door"""
    P00, P10, P01, P11 = [np.asarray(q, float) for q in Q]
    def B(s, t): return (1 - s) * (1 - t) * P00 + s * (1 - t) * P10 + (1 - s) * t * P01 + s * t * P11
    W = np.linalg.norm(P10 - P00); Hh = np.linalg.norm(P01 - P00)
    n = np.cross(P10 - P00, P01 - P00); n /= np.linalg.norm(n)
    def joints(L, p):
        k = list(np.arange(0, L - p * 0.3, p)) + [L]
        return [round(x / L, 5) for x in k]
    js, jt = joints(W, pw), joints(Hh, ph)
    ss = sorted(set(js + [round(o[0], 5) for o in ops] + [round(o[1], 5) for o in ops]))
    tt = sorted(set(jt + [round(o[2], 5) for o in ops] + [round(o[3], 5) for o in ops]))
    JS, JT = set(js), set(jt); gs, gt = gap / 2 / W, gap / 2 / Hh; o_ = n * out
    for i in range(len(ss) - 1):
        for j in range(len(tt) - 1):
            s0, s1, t0, t1 = ss[i], ss[i + 1], tt[j], tt[j + 1]
            sc, tc = (s0 + s1) / 2, (t0 + t1) / 2
            if any(o[0] <= sc <= o[1] and o[2] <= tc <= o[3] for o in ops): continue
            c = tone(col, int(sc * W / pw) * 131 + int(tc * Hh / ph) * 17 + seed * 7919, amt)
            if gcol is None:
                m.quad(B(s0, t0), B(s1, t0), B(s1, t1), B(s0, t1), c); continue
            m.quad(B(s0, t0), B(s1, t0), B(s1, t1), B(s0, t1), gcol)
            a0 = s0 + (gs if s0 in JS else 0); a1 = s1 - (gs if s1 in JS else 0)
            b0 = t0 + (gt if t0 in JT else 0); b1 = t1 - (gt if t1 in JT else 0)
            m.quad(B(a0, b0) + o_, B(a1, b0) + o_, B(a1, b1) + o_, B(a0, b1) + o_, c)
    for o in ops: opening(m, B, n, W, Hh, o, out if gcol is not None else 0.0, seed)
    return B, n


def opening(m, B, n, W, Hh, o, out, seed):
    s0, s1, t0, t1, kind = o[:5]; opt = o[5] if len(o) > 5 else {}
    d = opt.get("depth", dict(win=0.22, gdoor=0.3, garage=0.2, door=0.25)[kind])
    R = [B(s0, t0) + n * out, B(s1, t0) + n * out, B(s1, t1) + n * out, B(s0, t1) + n * out]
    K = [r - n * (d + out) for r in R]
    rc = opt.get("rev", C["conc2"])
    for a in range(4):
        m.quad(R[a], R[(a + 1) % 4], K[(a + 1) % 4], K[a], rc if a != 0 else tone(rc, 3, 0.25))
    def Bk(s, t): return B(s, t) - n * d
    w_, h_ = W * (s1 - s0), Hh * (t1 - t0)
    if kind in ("win", "gdoor"):
        gc = opt.get("g", C["wglass"]); fc = opt.get("f", C["frame"])
        nv = max(1, int(round(w_ / opt.get("mw", 1.2)))); nh = max(1, int(round(h_ / opt.get("mh", 1.5))))
        for a in range(nv):
            for b in range(nh):
                sa, sb = s0 + (s1 - s0) * a / nv, s0 + (s1 - s0) * (a + 1) / nv
                ta, tb = t0 + (t1 - t0) * b / nh, t0 + (t1 - t0) * (b + 1) / nh
                m.quad(Bk(sa, ta), Bk(sb, ta), Bk(sb, tb), Bk(sa, tb), tone(gc, seed * 13 + a * 7 + b * 29, opt.get("gamt", 0.1)))
        fw = opt.get("fw", 0.07)
        for a in range(nv + 1):
            s = s0 + (s1 - s0) * a / nv; m.beam(Bk(s, t0) + n * 0.04, Bk(s, t1) + n * 0.04, fw, 0.07, fc)
        for b in range(nh + 1):
            t = t0 + (t1 - t0) * b / nh; m.beam(Bk(s0, t) + n * 0.04, Bk(s1, t) + n * 0.04, 0.07, fw, fc)
        if kind == "win" and opt.get("sill", False):
            m.quad(R[0] + n * 0.08, R[1] + n * 0.08, K[1], K[0], C["coping"])
    elif kind == "garage":
        m.quad(K[0], K[1], K[2], K[3], C["garage"])
        for k in range(1, int(h_ / 0.5)):
            t = t0 + (t1 - t0) * k / int(h_ / 0.5); m.beam(Bk(s0, t) + n * 0.02, Bk(s1, t) + n * 0.02, 0.04, 0.05, hexcol("#5a5e60"))
    else:
        m.quad(K[0], K[1], K[2], K[3], opt.get("g", C["door"]))


def lap_wood(m, a, b, y0, y1, ops=(), seed=0):
    """짙은 나무 가로 판 (판마다 색이 조금씩 달라요)."""
    return clad(m, Wq(a, b, y0, y1), ops, pw=4.2, ph=0.19, col=C["wood"], gcol=C["wood_g"], seed=seed, out=0.035, gap=0.03, amt=0.16)


def char_metal(m, a, b, y0, y1, seed=0):
    """짙은 회색 금속판 (세로 줄눈 0.5 m)."""
    return clad(m, Wq(a, b, y0, y1), (), pw=0.5, ph=y1 - y0 + 0.01, col=C["char"], gcol=C["char_g"], seed=seed, out=0.035, gap=0.045, amt=0.05)


def beige(m, a, b, y0, y1, ops=(), seed=0):
    return clad(m, Wq(a, b, y0, y1), ops, pw=1.8, ph=0.6, col=C["beige"], gcol=C["beige_g"], seed=seed, out=0.04, gap=0.028, amt=0.035)


def concrete(m, a, b, y0, y1, ops=(), seed=0):
    return clad(m, Wq(a, b, y0, y1), ops, pw=1.8, ph=0.9, col=C["conc"], gcol=C["conc_g"], seed=seed, out=0.02, gap=0.018, amt=0.07)


def perf_panel(m, c, right, nrm, w=2.1, h=2.1, y0=5.8, nd=9):
    """구리빛 점무늬 네모판. c=(u, v) 벽 위 가운데, right=벽을 따라 오른쪽, nrm=바깥."""
    R = np.array([right[0], 0, right[1]], float); N = np.array([nrm[0], 0, nrm[1]], float); Y = np.array([0, 1.0, 0])
    o = P(c[0], y0, c[1]) - R * w / 2
    def Q(a, b, f): return o + R * a + Y * b + N * f
    m.quad(Q(0, 0, 0.12), Q(w, 0, 0.12), Q(w, h, 0.12), Q(0, h, 0.12), C["perf"])       # 앞판
    for (a0, b0, a1, b1) in ((0, 0, w, 0), (w, 0, w, h), (w, h, 0, h), (0, h, 0, 0)):     # 옆 두께
        m.quad(Q(a0, b0, 0.0), Q(a1, b1, 0.0), Q(a1, b1, 0.12), Q(a0, b0, 0.12), C["perf_f"])
    fw = 0.09                                                                             # 테두리
    for (a0, b0, a1, b1) in ((0, 0, w, fw), (0, h - fw, w, h), (0, fw, fw, h - fw), (w - fw, fw, w, h - fw)):
        m.quad(Q(a0, b0, 0.135), Q(a1, b0, 0.135), Q(a1, b1, 0.135), Q(a0, b1, 0.135), C["perf_f"])
    sp = (w - 2 * fw - 0.1) / nd; ds = sp * 0.62
    for i in range(nd):
        for j in range(nd):
            a = fw + 0.05 + sp * (i + 0.5); b = fw + 0.05 + sp * (j + 0.5); r = ds / 2
            col = tone(C["dot"], i * 31 + j * 7, 0.12)
            pts = [Q(a + r * np.cos(t), b + r * np.sin(t), 0.14) for t in np.linspace(0, 2 * np.pi, 7)[:-1]]
            m.tri(pts[0], pts[1], pts[2], col); m.tri(pts[0], pts[2], pts[3], col)
            m.tri(pts[0], pts[3], pts[4], col); m.tri(pts[0], pts[4], pts[5], col)


def letters(m, u0, v, y0, h, n, col, right=(1, 0), nrm=(0, 1), seed=0, gapk=0.18):
    """글자 자리를 작은 획 묶음(한 글자에 획 3~4개)으로 나타내요. 실제 글자는 넣지 않아요."""
    R = np.array([right[0], 0, right[1]], float); N = np.array([nrm[0], 0, nrm[1]], float); Y = np.array([0, 1.0, 0])
    rng = np.random.default_rng(seed); cw = h * 0.95
    for k in range(n):
        base = P(u0, y0, v) + R * (k * cw * (1 + gapk)) + N * 0.07
        strokes = [(0.05, 0.1, 0.22, 0.9), (0.3, 0.55, 0.95, 0.68)]               # 왼쪽 세로획 + 오른쪽 윗획
        strokes.append((0.55, 0.62, 0.7, 0.95) if rng.random() < 0.6 else (0.3, 0.1, 0.95, 0.24))
        if rng.random() < 0.7: strokes.append((0.72, 0.28, 0.86, 0.9))
        for (a0, b0, a1, b1) in strokes:
            q = [base + R * a0 * cw + Y * b0 * h, base + R * a1 * cw + Y * b0 * h, base + R * a1 * cw + Y * b1 * h, base + R * a0 * cw + Y * b1 * h]
            m.quad(*q, col)
            m.quad(q[0], q[1], q[1] - N * 0.05, q[0] - N * 0.05, col); m.quad(q[3], q[2], q[2] - N * 0.05, q[3] - N * 0.05, col)


def disc(m, c, y, r, col, right=(1, 0), nrm=(0, 1), f=0.08, seg=14, ring=None):
    R = np.array([right[0], 0, right[1]], float); N = np.array([nrm[0], 0, nrm[1]], float); Y = np.array([0, 1.0, 0])
    o = P(c[0], y, c[1]) + N * f
    pts = [o + R * r * np.cos(t) + Y * r * np.sin(t) for t in np.linspace(0, 2 * np.pi, seg + 1)]
    for k in range(seg):
        m.tri(o, pts[k], pts[k + 1], col); m.quad(pts[k], pts[k + 1], pts[k + 1] - N * f, pts[k] - N * f, ring or col)


# ── 서쪽 계단탑 ──────────────────────────────────────────────────────────────
def tower(m):
    Wd = V_TS - V_N                                                     # 서쪽 면 너비 15 m
    def sv(v): return (v - V_N) / Wd
    def ty(y): return y / YT
    gl = dict(g=C["sglass"], f=C["mull"], mw=1.25, mh=1.6, depth=0.18, rev=C["beige_g"])
    small = dict(g=C["wglass"], f=C["frame"], mw=0.75, mh=1.0, depth=0.16, sill=True, rev=C["beige_g"])
    ops = [(0.0, 0.075, ty(0.45), ty(10.3), "win", gl),                 # 북서 모서리 세로 유리띠 (계단)
           (0.0, 0.47, ty(10.3), ty(11.6), "win", dict(gl, mw=1.75, mh=1.3)),   # 위쪽 가로 띠창
           (0.42, 0.52, ty(5.3), ty(5.85), "win", small), (0.42, 0.52, ty(6.55), ty(7.0), "win", small),
           (0.42, 0.52, ty(7.7), ty(8.15), "win", small),
           (0.53, 0.6, 0.0, ty(2.4), "door"), (0.66, 0.875, 0.0, ty(3.0), "garage")]
    beige(m, (U_W, V_N), (U_W, V_TS), 0, YT, ops, seed=1)                # 서쪽 면 (글자 면)
    # 남쪽 면 (계단탑이 서관 2층보다 3.5 m 뒤로 물러나 있어요) · 북쪽 면 (유리띠가 모서리를 감아요)
    beige(m, (U_W, V_TS), (U_T, V_TS), 0, YT, [(0.3, 0.55, 0.0, ty(2.3), "door")], seed=2)
    beige(m, (U_T, V_N), (U_W, V_N), 0, YT, [(0.72, 1.0, ty(0.45), ty(11.6), "win", gl)], seed=3)
    beige(m, (U_T, V_TS), (U_T, V_N), YP - 0.1, YT, seed=4)              # 서관 지붕 위로 보이는 동쪽 면
    # 지붕 (난간 + 덮개)
    rect(m, U_W + 0.3, U_T - 0.3, V_N + 0.3, V_TS - 0.3, YT - 0.45, C["roof"])
    for (a, b) in (((U_W, V_N), (U_T, V_N)), ((U_T, V_N), (U_T, V_TS)), ((U_T, V_TS), (U_W, V_TS)), ((U_W, V_TS), (U_W, V_N))):
        a, b = np.array(a), np.array(b); c = np.array([(U_W + U_T) / 2, (V_N + V_TS) / 2])
        ai, bi = a + np.sign(c - a) * 0.3, b + np.sign(c - b) * 0.3
        m.quad(P(a[0], YT, a[1]), P(b[0], YT, b[1]), P(bi[0], YT, bi[1]), P(ai[0], YT, ai[1]), C["coping"])
        m.quad(P(ai[0], YT, ai[1]), P(bi[0], YT, bi[1]), P(bi[0], YT - 0.45, bi[1]), P(ai[0], YT - 0.45, ai[1]), C["beige"])
    m.box((U_W + 1.6, YT - 0.45, V_N + 4.0), (1.4, 0.9, 1.6), C["coping"])                  # 지붕 출입 상자
    m.beam(P(U_W + 0.5, YT, V_N + 9.0), P(U_W + 0.5, YT + 1.4, V_N + 9.0), 0.05, 0.05, C["steel"])   # 피뢰침
    m.box((U_W + 0.2, YT, V_TS - 0.4), (0.25, 0.25, 0.3), C["frame"])                      # 감시 카메라
    # 가로 차양 두 줄: 서쪽 면에서 1 m 튀어나와 남서 모서리를 돌아 남쪽 면으로 이어져요
    for (y, s0, wrap) in ((8.45, 0.22, True), (4.0, 0.26, False)):
        v0 = V_N + Wd * s0
        slab(m, U_W - 1.0, U_W, v0, V_TS + 1.0, y, y + 0.24, C["wtop"], C["white"], C["soffit"])
        if wrap: slab(m, U_W, U_T, V_TS, V_TS + 1.0, y, y + 0.24, C["wtop"], C["white"], C["soffit"])
    # 글자 '부평역사박물관'(일곱 글자 자리) + 둥근 표지
    letters(m, U_W - 0.02, V_N + Wd * 0.36, 11.72, 0.78, 7, C["navy"], right=(0, 1), nrm=(-1, 0), seed=5)
    disc(m, (U_W - 0.02, V_N + Wd * 0.305), 12.1, 0.42, C["white"], right=(0, 1), nrm=(-1, 0), ring=C["beige_g"])
    disc(m, (U_W - 0.04, V_N + Wd * 0.305), 12.1, 0.3, hexcol("#d8d3c6"), right=(0, 1), nrm=(-1, 0), f=0.1)
    m.beam(P(U_T - 0.15, 0, V_TS + 0.12), P(U_T - 0.15, YT - 0.3, V_TS + 0.12), 0.12, 0.12, C["steel"])   # 빗물관


# ── 서관 (열주 + 금속판 2층 + 나무 띠) ──────────────────────────────────────────
PIERS = [-29.55, -25.9, -20.0, -14.0, -8.2, -2.6, 0.5]


def west_wing(m):
    # 1층: 회랑 안쪽 짙은 나무 벽과 큰 창 (밖에서 보면 왼쪽 = 서쪽)
    L = U_C0 - U_T
    def su(u): return (u - U_T) / L
    win = dict(g=C["wglass"], f=C["frame"], mw=1.1, mh=1.4, depth=0.18, rev=C["wood_g"])
    ops = [(su(-24.4), su(-21.4), 0.12, 0.85, "win", win), (su(-18.8), su(-15.2), 0.12, 0.85, "win", win),
           (su(-12.8), su(-9.4), 0.12, 0.85, "win", win), (su(-7.4), su(-4.2), 0.12, 0.85, "win", win),
           (su(-2.2), su(0.3), 0.0, 0.85, "gdoor", dict(g=C["wglass"], f=C["mull"], mw=1.25, mh=1.7, depth=0.25))]
    lap_wood(m, (U_T, V_S1), (U_C0, V_S1), 0, 4.0, ops, seed=10)
    beige(m, (U_T, V_TS), (U_T, V_S1), 0, 4.0, seed=11)
    # 회랑 천장 (흰 판) + 바닥
    rect(m, U_W, U_C0, V_S1, V_P, 4.0, C["soffit"]); rect(m, U_W, U_T, V_TS, V_S1, 4.0, C["soffit"])
    # 2층 남쪽 면: 서쪽은 금속판 + 나무 띠, 동쪽 끝은 나무 벽과 세로 창 세 개
    UX = -7.5
    char_metal(m, (U_T, V_S2), (UX, V_S2), Y1, YC, seed=12)
    lap_wood(m, (U_T, V_S2), (UX, V_S2), YC, YP, seed=13)
    L2 = U_C0 - UX
    tall = dict(g=C["wglass"], f=C["frame"], mw=0.9, mh=1.4, depth=0.2, rev=C["wood_g"], sill=True)
    ops2 = [((u - UX) / L2, (u + 0.9 - UX) / L2, (6.0 - Y1) / (YP - Y1), (8.8 - Y1) / (YP - Y1), "win", tall) for u in (-5.9, -4.1, -2.3)]
    lap_wood(m, (UX, V_S2), (U_C0, V_S2), Y1, YP, ops2, seed=14)
    for u in (-22.0, -15.7, -10.2): perf_panel(m, (u, V_S2), (1, 0), (0, 1))
    # 2층 서쪽 면 (계단탑 앞으로 나온 부분)
    char_metal(m, (U_T, V_TS), (U_T, V_S2), Y1, YC, seed=15)
    lap_wood(m, (U_T, V_TS), (U_T, V_S2), YC, YP, seed=16)
    perf_panel(m, (U_T, (V_TS + V_S2) / 2), (0, 1), (-1, 0), w=2.0)
    # 북쪽 면: 1층 베이지 판넬(작은 창·문), 2층 금속판 + 나무 띠
    LN = U_C0 - U_T
    def sn(u): return (U_C0 - u) / LN                                      # 북쪽 면은 밖에서 볼 때 동→서
    nwin = dict(g=C["wglass"], f=C["frame"], mw=1.0, mh=0.8, depth=0.18, sill=True, rev=C["beige_g"])
    beige(m, (U_C0, V_N), (U_T, V_N), 0, Y1, [(sn(-3.0), sn(-6.4), 0.42, 0.62, "win", nwin), (sn(-8.0), sn(-10.2), 0.42, 0.62, "win", nwin),
                                             (sn(-16.0), sn(-22.8), 0.36, 0.62, "win", dict(nwin, mw=1.7)), (sn(-12.0), sn(-13.6), 0.0, 0.48, "door")], seed=17)
    char_metal(m, (U_C0, V_N), (U_T, V_N), Y1, YC, seed=18)
    lap_wood(m, (U_C0, V_N), (U_T, V_N), YC, YP, seed=19)
    for u in (-21.0, -13.0, -5.0): perf_panel(m, (u, V_N), (-1, 0), (0, -1))
    m.box(((U_T + U_C0) / 2, Y1 - 0.25, V_N - 0.15), (LN, 0.25, 0.3), C["white2"])      # 층 사이 흰 띠
    # 지붕: 난간 안쪽 면 + 덮개(짙은 갈색 금속)
    rect(m, U_T + 0.3, U_C0, V_N + 0.3, V_S2 - 0.3, YR, C["roof"])
    for (a, b, nx) in (((U_T, V_N), (U_C0, V_N), (0, 1)), ((U_T, V_S2), (U_C0, V_S2), (0, -1)), ((U_T, V_TS), (U_T, V_S2), (1, 0))):
        o = np.array(nx) * 0.3
        m.quad(P(a[0], YP, a[1]), P(b[0], YP, b[1]), P(b[0] + o[0], YP, b[1] + o[1]), P(a[0] + o[0], YP, a[1] + o[1]), C["cap"])
        m.quad(P(a[0] + o[0], YP, a[1] + o[1]), P(b[0] + o[0], YP, b[1] + o[1]), P(b[0] + o[0], YR, b[1] + o[1]), P(a[0] + o[0], YR, a[1] + o[1]), C["roof2"])
    # 지붕 위 설비: 태양광 판 세 줄, 흰 실외기 여섯, 배기 상자, 지붕 출입구
    for r in range(3):
        v0 = -7.1 + r * 1.95
        for k in range(17):
            u0 = -23.0 + k * 1.0
            a, b = P(u0 + 0.03, YR + 1.05, v0), P(u0 + 0.97, YR + 1.05, v0)
            c, d = P(u0 + 0.97, YR + 0.45, v0 + 1.6), P(u0 + 0.03, YR + 0.45, v0 + 1.6)
            m.quad(d, c, b, a, tone(C["solar"], k * 7 + r * 3, 0.12))
        m.beam(P(-23.0, YR + 0.45, v0 + 1.6), P(-6.0, YR + 0.45, v0 + 1.6), 0.06, 0.06, C["sframe"])
        m.beam(P(-23.0, YR + 1.05, v0), P(-6.0, YR + 1.05, v0), 0.06, 0.06, C["sframe"])
        for u in (-22.6, -17.0, -11.5, -6.4):
            m.beam(P(u, YR, v0 + 0.1), P(u, YR + 1.0, v0 + 0.1), 0.08, 0.08, C["steel"])
            m.beam(P(u, YR, v0 + 1.5), P(u, YR + 0.45, v0 + 1.5), 0.08, 0.08, C["steel"])
    for k in range(6):
        u = -18.7 + k * 1.15
        m.box((u, YR, -10.6), (0.95, 1.25, 2.4), C["ac"], top=hexcol("#d4d7d6"))
        for dv in (-0.55, 0.55): m.cyl((u, -10.6 + dv), 0.34, 0.34, YR + 1.25, YR + 1.29, C["fan"], seg=10)
    for (u, v) in ((-5.0, -8.6), (-3.2, -8.6)):
        m.box((u, YR, v), (1.2, 0.9, 1.2), hexcol("#7d8285")); m.cyl((u, v), 0.35, 0.35, YR + 0.9, YR + 1.2, C["fan"], seg=8)
    m.box((-0.8, YR, -1.0), (1.4, 1.0, 1.8), C["coping"])
    for (u, v) in ((-25.0, -11.5), (-12.0, -11.8), (-2.5, -11.6)): m.cyl((u, v), 0.1, 0.1, YR, YR + 0.7, C["steel"], seg=6)


def portico(m):
    """1층 흰 콘크리트 열주: 깊은 보 + 네모 기둥, 동쪽 보에는 간판 글자, 기둥 사이 현수막 틀."""
    for (u0, u1, yb) in ((U_W, -14.0, 4.1), (-14.0, U_C0, 3.55)):
        slab(m, u0, u1, V_P - 0.8, V_P, yb, Y1, C["wtop"], C["white"], C["soffit"])
    slab(m, U_W, U_W + 0.8, V_TS, V_P - 0.8, 4.1, Y1, C["wtop"], C["white"], C["soffit"])       # 서쪽으로 감아 돈 보
    rect(m, U_T, U_C0, V_S2, V_P - 0.8, Y1 + 0.005, C["wtop"])
    rect(m, U_W + 0.8, U_T, V_TS, V_P - 0.8, Y1, C["wtop"])                          # 서쪽 칸 위 (계단탑 앞)
    for u in PIERS:
        w = 0.85 if u not in (PIERS[0], PIERS[-1]) else 0.9
        top = 4.1 if u < -14.0 else 3.55
        slab(m, u - w / 2, u + w / 2, V_P - 0.85, V_P, 0.0, top, C["white"], tone(C["white"], int(u * 10), 0.03))
    # 간판: 파란 꽃 표지 + '부평문화원', 자줏빛 표지 + '부평역사박물관', 전광판
    disc(m, (-13.0, V_P), 4.75, 0.42, C["fblue"], f=0.07)
    for k in range(5): disc(m, (-13.0 + 0.28 * np.cos(k * 1.2566), V_P), 4.75 + 0.28 * np.sin(k * 1.2566), 0.17, hexcol("#5f8fd0"), f=0.09, seg=8)
    letters(m, -12.35, V_P, 4.42, 0.64, 5, C["navy"], seed=7)
    disc(m, (-8.0, V_P), 4.75, 0.38, C["maroon"], f=0.07)
    letters(m, -7.45, V_P, 4.42, 0.64, 7, C["navy"], seed=8)
    m.box((-1.0, 4.35, V_P + 0.08), (3.0, 0.75, 0.16), C["led"])
    m.box((-0.3, 4.62, V_P + 0.17), (1.9, 0.18, 0.02), hexcol("#d7643a"))
    disc(m, (-2.25, V_P + 0.16), 4.72, 0.26, C["white"], f=0.04, seg=10)
    # 현수막 틀 (흰 틀 + 색 천 + 글자 줄)
    for (u0, u1, col) in ((-13.35, -8.85, hexcol("#7cc4ae")), (-7.55, -3.25, hexcol("#f0e6ea")), (-1.95, -0.1, hexcol("#dcdce6"))):
        y0, y1 = 1.55, 3.45
        m.box(((u0 + u1) / 2, y0, V_P + 0.1), (u1 - u0, y1 - y0, 0.06), col)
        for y in (y0, y1): m.beam(P(u0, y, V_P + 0.16), P(u1, y, V_P + 0.16), 0.07, 0.07, C["frame"])
        for u in (u0, u1): m.beam(P(u, 0.0, V_P + 0.16), P(u, y1 + 0.1, V_P + 0.16), 0.07, 0.07, C["frame"])
        tc = hexcol("#3d4a6a") if col[0] > 0.8 else hexcol("#ffffff")
        for k, (a, b, yy) in enumerate(((0.1, 0.75, 2.95), (0.1, 0.55, 2.6), (0.1, 0.85, 2.15), (0.1, 0.4, 1.85))):
            m.quad(P(u0 + (u1 - u0) * a, yy, V_P + 0.14), P(u0 + (u1 - u0) * b, yy, V_P + 0.14),
                   P(u0 + (u1 - u0) * b, yy + 0.16, V_P + 0.14), P(u0 + (u1 - u0) * a, yy + 0.16, V_P + 0.14), tc if k != 0 else hexcol("#c2405a"))
    # 서쪽 두 칸의 흰 철망 울타리 (바닥은 파란 고무판)
    for (u0, u1) in ((PIERS[0] + 0.45, PIERS[1] - 0.45), (PIERS[1] + 0.45, PIERS[2] - 0.45)):
        v = V_P - 0.4
        for y in (0.05, 1.5): m.beam(P(u0, y, v), P(u1, y, v), 0.05, 0.05, C["fence"])
        for u in np.arange(u0, u1 + 0.01, 0.3): m.beam(P(u, 0.0, v), P(u, 1.5, v), 0.03, 0.03, C["fence"])
    rect(m, U_W, U_T, V_TS, V_P - 0.4, 0.055, C["blue"])


def canopy(m):
    """얇은 흰 판 지붕과 역삼각 받침. 받침 사이 판에 하늘이 보이는 틈이 있어요."""
    VO0, VO1, VE = V_S2 + 0.25, V_S2 + 1.45, V_S2 + 2.5       # 틈 앞뒤 / 판 앞 끝
    gaps = [(BRK[k] + 0.75, BRK[k + 1] - 0.75) for k in range(len(BRK) - 1)]
    us = sorted(set([-27.4, U_T, 0.6] + [g for gg in gaps for g in gg]))
    for i in range(len(us) - 1):
        u0, u1 = us[i], us[i + 1]; uc = (u0 + u1) / 2
        hole = any(a <= uc <= b for a, b in gaps)
        vs = [V_TS if u1 <= U_T + 1e-6 else 1.0, VO0, VO1, VE] if hole else [V_TS if u1 <= U_T + 1e-6 else 1.0, VE]
        for j in range(len(vs) - 1):
            if hole and j == 1: continue
            rect(m, u0, u1, vs[j], vs[j + 1], YS1, C["wtop"]); rect(m, u0, u1, vs[j], vs[j + 1], YS0, C["soffit"])
        if hole:                                                       # 틈 안쪽 면
            for (a, b) in (((u0, VO0), (u1, VO0)), ((u0, VO1), (u1, VO1))):
                m.quad(P(a[0], YS0, a[1]), P(b[0], YS0, b[1]), P(b[0], YS1, b[1]), P(a[0], YS1, a[1]), C["white"])
            for u in (u0, u1): m.quad(P(u, YS0, VO0), P(u, YS0, VO1), P(u, YS1, VO1), P(u, YS1, VO0), C["white"])
    for (a, b) in (((-27.4, VE), (0.6, VE)), ((0.6, VE), (0.6, 1.0)), ((0.6, 1.0), (U_T, 1.0)), ((U_T, 1.0), (U_T, V_TS)),
                   ((U_T, V_TS), (-27.4, V_TS)), ((-27.4, V_TS), (-27.4, VE))):
        m.quad(P(a[0], YS0, a[1]), P(b[0], YS0, b[1]), P(b[0], YS1, b[1]), P(a[0], YS1, a[1]), C["white"])
    # 받침: 위는 넓고(1.0 m) 아래로 갈수록 좁아져 벽에 붙어요 (옆에서 보면 삼각형)
    for u in BRK:
        t = [P(u - 0.5, YS0, V_S2 - 0.1), P(u + 0.5, YS0, V_S2 - 0.1), P(u + 0.5, YS0, V_S2 + 2.25), P(u - 0.5, YS0, V_S2 + 2.25)]
        b = [P(u - 0.15, 9.4, V_S2 - 0.1), P(u + 0.15, 9.4, V_S2 - 0.1), P(u + 0.15, 9.4, V_S2 + 0.2), P(u - 0.15, 9.4, V_S2 + 0.2)]
        for k in range(4): m.quad(t[k], t[(k + 1) % 4], b[(k + 1) % 4], b[k], C["white"] if k != 2 else C["white2"])
        m.quad(*b, C["soffit"])
    for u in BRK[::2]:                                                # 지붕 위 작은 받침 기둥 (판 안쪽)
        m.box((u, YR, 2.0), (0.3, YS0 - YR, 0.3), C["white2"])


# ── 가운데 현관 탑 ────────────────────────────────────────────────────────────
def stains(m, Bn, n, seed, lmax=4.0, skip=(), dark=(0.35, 0.7)):
    """노출콘크리트 빗물 얼룩: 벽 꼭대기에서 아래로 흘러내린 짙은 줄 (위는 진하고 아래로 옅고 가늘어져요)."""
    B, nrm = Bn; r = np.random.default_rng(seed)
    W = np.linalg.norm(B(1, 0) - B(0, 0)); Hh = np.linalg.norm(B(0, 1) - B(0, 0)); o = nrm * 0.035
    for _ in range(n):
        s = r.uniform(0.04, 0.96)
        if any(a - 0.03 <= s <= b + 0.03 for a, b in skip): continue
        w = r.uniform(0.12, 0.45) / W; L = r.uniform(0.8, lmax) / Hh; t1 = 1.0 - r.uniform(0.0, 0.02); tm = t1 - L * 0.45; t0 = max(0.0, t1 - L)
        k = r.uniform(*dark); c1 = mix(C["conc"], C["stain"], k); c2 = mix(C["conc"], C["stain"], k * 0.45)
        m.quad(B(s - w, tm) + o, B(s + w, tm) + o, B(s + w, t1) + o, B(s - w, t1) + o, c1)
        m.quad(B(s - w * 0.55, t0) + o, B(s + w * 0.55, t0) + o, B(s + w, tm) + o, B(s - w, tm) + o, c2)


def core(m, rng):
    LV = V_CG - V_CN
    def sv(v): return (v - V_CN) / LV
    slit = dict(g=C["tglass"], f=C["mull"], mw=1.2, mh=1.0, depth=0.3)
    w_ = concrete(m, (U_C0, V_CN), (U_C0, V_CG), 0, YK, [(sv(5.0), sv(6.35), 5.4 / YK, 13.4 / YK, "win", slit)], seed=20)   # 서쪽 면
    stains(m, w_, 12, 60, lmax=2.6, skip=[(sv(5.0), sv(6.35))])
    e_ = concrete(m, (U_C1, V_CG), (U_C1, V_CN), 0, YK, seed=21)                                                  # 동쪽 면
    stains(m, e_, 12, 61, lmax=2.2)
    LN = U_C1 - U_C0
    nops = [(0.3, 0.66, 0.0, 3.0 / YK, "gdoor", dict(g=C["wglass"], f=C["mull"], mw=1.1, mh=1.5, depth=0.3)),
            (0.33, 0.63, 4.2 / YK, 12.8 / YK, "win", dict(g=C["tglass"], f=C["mull"], mw=1.0, mh=1.05, depth=0.25))]
    n_ = concrete(m, (U_C1, V_CN), (U_C0, V_CN), 0, YK, nops, seed=22)                                            # 북쪽 면
    stains(m, n_, 10, 62, lmax=6.0, skip=[(0.3, 0.66)])
    slab(m, U_C0 + 2.6, U_C0 + 7.0, V_CN - 1.8, V_CN, 3.2, 3.55, C["wtop"], C["conc"], C["conc2"])                # 북쪽 출입 차양
    # 남쪽: 콘크리트 틀(서쪽 기둥 · 동쪽 넓은 기둥) + 안쪽 유리 커튼월
    UJ0, UJ1 = U_C0 + 1.1, U_C1 - 1.7
    concrete(m, (U_C0, V_CF), (UJ0, V_CF), 0, YK, seed=23)                 # 서쪽 기둥 앞면 · 안쪽 면 · 바깥 면
    concrete(m, (UJ0, V_CF), (UJ0, V_CG), 0, YK, seed=25)
    concrete(m, (U_C0, V_CG), (U_C0, V_CF), 0, YK, seed=27)
    f_ = concrete(m, (UJ1, V_CF), (U_C1, V_CF), 0, YK, seed=24)            # 동쪽 넓은 기둥 앞면 · 안쪽 면 · 바깥 면
    stains(m, f_, 5, 63, lmax=7.0)
    i_ = concrete(m, (UJ1, V_CG), (UJ1, V_CF), 0, YK, seed=26)
    stains(m, i_, 5, 64, lmax=5.0)
    o_ = concrete(m, (U_C1, V_CF), (U_C1, V_CG), 0, YK, seed=28)
    stains(m, o_, 5, 65, lmax=6.0)
    concrete(m, (UJ0, V_CG), (UJ1, V_CG), 4.2, 5.0, seed=30)               # 유리벽 아래 띠
    # 커튼월: 1.07 m × 1.0 m 칸, 위로 갈수록 하늘빛이 밝아요
    nx, ny, y0 = 6, 9, 5.0
    for i in range(nx):
        for j in range(ny):
            u0 = UJ0 + (UJ1 - UJ0) * i / nx; u1 = UJ0 + (UJ1 - UJ0) * (i + 1) / nx
            ya = y0 + (YK - y0) * j / ny; yb = y0 + (YK - y0) * (j + 1) / ny
            col = mix(C["tglass2"], C["tglass"], 0.3 + 0.6 * j / ny + 0.15 * ((i * 7 + j * 3) % 3) / 2)
            m.quad(P(u0, ya, V_CG), P(u1, ya, V_CG), P(u1, yb, V_CG), P(u0, yb, V_CG), col)
    for i in range(nx + 1):
        u = UJ0 + (UJ1 - UJ0) * i / nx; m.beam(P(u, y0, V_CG + 0.06), P(u, YK, V_CG + 0.06), 0.09, 0.12, C["mull"])
    for j in range(ny + 1):
        y = y0 + (YK - y0) * j / ny; m.beam(P(UJ0, y, V_CG + 0.06), P(UJ1, y, V_CG + 0.06), 0.12, 0.08, C["mull"])
    # 1층: 콘크리트 차양 + 유리문 + 둥근 기둥 + 알림판
    slab(m, UJ0, UJ1, V_CG - 1.0, V_CF, 4.2, 4.7, C["wtop"], C["conc"], C["conc2"])
    rect(m, UJ0, UJ1, V_CG - 1.0, V_CG, 4.2, C["conc2"])
    concrete(m, (UJ0, V_CG - 1.0), (UJ1, V_CG - 1.0), 0, 4.2,
             [(0.1, 0.9, 0.0, 3.5 / 4.2, "gdoor", dict(g=hexcol("#4f7f86"), f=C["mull"], mw=1.25, mh=1.75, depth=0.25))], seed=29)
    for u in (UJ0, UJ1): m.quad(P(u, 0, V_CG - 1.0), P(u, 0, V_CG), P(u, 4.2, V_CG), P(u, 4.2, V_CG - 1.0), C["conc2"])
    rect(m, UJ0, UJ1, V_CG - 1.0, V_CG, 4.69, C["conc2"])
    m.cyl((UJ0 + 0.9, V_CF - 0.7), 0.3, 0.3, 0.0, 4.2, C["conc"], seg=12, cap=False)
    m.box((UJ1 + 0.85, 0.5, V_CF + 0.05), (1.2, 1.4, 0.12), C["pink"])       # 알림판 (퍼걸러와 같은 분홍 틀)
    m.box((UJ1 + 0.85, 0.65, V_CF + 0.12), (1.0, 1.1, 0.02), hexcol("#f3f1ea"))
    # 지붕판 (사방으로 조금, 남쪽 유리 위로 크게 튀어나와요)
    slab(m, U_C0 - 0.3, U_C1 + 0.3, V_CN - 0.3, V_CF + 0.3, YK, YK + 0.45, C["croof"], C["white2"], C["conc2"])
    m.box((U_C0 + 2.5, YK + 0.45, V_CN + 4.0), (1.4, 0.8, 1.6), C["coping"])
    for (u, v) in ((U_C0 + 6.5, V_CN + 3.0), (U_C0 + 6.5, -2.0)): m.cyl((u, v), 0.25, 0.25, YK + 0.45, YK + 1.0, C["steel"], seg=8)
    # 담쟁이: 서쪽 기둥 앞면 전체와 서쪽 면 위쪽
    def ivy(pts_fn, n, seed):
        r = np.random.default_rng(seed)
        for k in range(n):
            a, b, s = pts_fn(r)
            col = mix(C["vine"], C["vine2"], r.random())
            m.quad(*[q for q in s(a, b, r.uniform(0.35, 0.75), r.uniform(0.3, 0.6))], col)
    def front(r):
        u = r.uniform(U_C0 - 0.05, UJ0 + 0.1); y = r.uniform(4.6, 13.4) if r.random() < 0.85 else r.uniform(1.0, 4.6)
        return u, y, lambda a, b, w, h: (P(a - w / 2, b - h / 2, V_CF + 0.06), P(a + w / 2, b - h / 2, V_CF + 0.06), P(a + w / 2, b + h / 2, V_CF + 0.06), P(a - w / 2, b + h / 2, V_CF + 0.06))
    def side(r):
        v = r.uniform(1.5, V_CF + 0.05); y = r.uniform(YP + 0.1, 13.6) if v < V_CG else r.uniform(5.0, 13.6)
        return v, y, lambda a, b, w, h: (P(U_C0 - 0.06, b - h / 2, a - w / 2), P(U_C0 - 0.06, b - h / 2, a + w / 2), P(U_C0 - 0.06, b + h / 2, a + w / 2), P(U_C0 - 0.06, b + h / 2, a - w / 2))
    ivy(front, 70, 31); ivy(side, 80, 32)


# ── 동관 (2층 짙은 유리 회랑 + 가운데 높은 상자) ────────────────────────────────
def east_wing(m):
    V1S = V_ES - 1.0                                                     # 1층 남쪽 벽 (회랑 밑으로 1 m 들어감)
    LS = U_E - U_C1
    def su(u): return (u - U_C1) / LS
    gl = dict(g=hexcol("#4d7880"), f=C["mull"], mw=1.4, mh=1.6, depth=0.2)
    concrete(m, (U_C1, V1S), (U_E - 1.0, V1S), 0, Y1, [(su(10.6), su(16.2), 0.0, 0.72, "win", gl), (su(18.0), su(19.6), 0.0, 0.52, "door")], seed=40)
    concrete(m, (U_E - 1.0, V1S), (U_E - 1.0, V_N + 1.0), 0, Y1, [(0.62, 0.7, 0.0, 0.5, "door")], seed=41)
    concrete(m, (U_E - 1.0, V_N + 1.0), (U_C1, V_N + 1.0), 0, Y1, seed=42)
    rect(m, U_C1, U_E, V1S, V_ES, Y1 - 0.3, C["soffit"]); rect(m, U_E - 1.0, U_E, V_N, V1S, Y1 - 0.3, C["soffit"])
    rect(m, U_C1, U_E - 1.0, V_N, V_N + 1.0, Y1 - 0.3, C["soffit"])
    for u in (11.0, 17.4, 23.8, 30.2, U_E - 0.45):                       # 회랑을 받치는 기둥
        m.box((u, 0, V_ES - 0.45), (0.8, Y1 - 0.3, 0.8), C["conc"])
    for v in (-6.0, 1.5): m.box((U_E - 0.45, 0, v), (0.8, Y1 - 0.3, 0.8), C["conc"])
    for u in (17.4, 26.0): m.box((u, 0, V_N + 0.45), (0.8, Y1 - 0.3, 0.8), C["conc"])
    # 2층 유리 회랑 (남·동·북): 아래 콘크리트 띠, 위 덮개 띠
    ring = [((U_C1, V_ES), (U_E, V_ES)), ((U_E, V_ES), (U_E, V_N)), ((U_E, V_N), (U_C1, V_N))]
    for k, (a, b) in enumerate(ring):
        clad(m, Wq(a, b, Y1 - 0.3, Y1 + 0.35), pw=3.2, ph=1.0, col=C["conc"], gcol=C["conc_g"], seed=43 + k, out=0.02, gap=0.02)
        clad(m, Wq(a, b, 10.8, YE + 0.2), pw=3.2, ph=1.0, col=C["conc"], gcol=C["conc_g"], seed=46 + k, out=0.02, gap=0.02)
        L = np.hypot(b[0] - a[0], b[1] - a[1]); nx_ = max(1, int(round(L / 1.6)))
        dvec = (np.array(b) - np.array(a)) / L; nout = np.array([-dvec[1], dvec[0]])
        for i in range(nx_):
            p0 = np.array(a) + dvec * L * i / nx_; p1 = np.array(a) + dvec * L * (i + 1) / nx_
            for j, (ya, yb) in enumerate(((Y1 + 0.35, 8.0), (8.0, 10.8))):
                col = mix(C["dglass"], hexcol("#5f8090"), 0.15 + 0.35 * j + 0.2 * ((i * 5 + j) % 3) / 2)
                m.quad(P(p0[0], ya, p0[1]), P(p1[0], ya, p1[1]), P(p1[0], yb, p1[1]), P(p0[0], yb, p0[1]), col)
            q = p0 + nout * 0.05
            m.beam(P(q[0], Y1 + 0.35, q[1]), P(q[0], 10.8, q[1]), 0.07, 0.1, C["mull_d"])
        for y in (Y1 + 0.35, 8.0, 10.8):
            pa, pb = np.array(a) + nout * 0.05, np.array(b) + nout * 0.05
            m.beam(P(pa[0], y, pa[1]), P(pb[0], y, pb[1]), 0.1, 0.07, C["mull_d"])
    # 회랑 지붕 (짙은 금속) + 바깥 덮개
    IU0, IU1, IV0, IV1 = 12.0, 32.6, -8.6, 4.2
    for (u0, u1, v0, v1) in ((U_C1, U_E, V_N, IV0), (U_C1, U_E, IV1, V_ES), (U_C1, IU0, IV0, IV1), (IU1, U_E, IV0, IV1)):
        rect(m, u0, u1, v0, v1, YE, C["eroof"])
    for (a, b, nx) in (((U_C1, V_ES), (U_E, V_ES), (0, -1)), ((U_E, V_ES), (U_E, V_N), (-1, 0)), ((U_E, V_N), (U_C1, V_N), (0, 1))):
        o = np.array(nx) * 0.35
        m.quad(P(a[0], YE + 0.2, a[1]), P(b[0], YE + 0.2, b[1]), P(b[0] + o[0], YE + 0.2, b[1] + o[1]), P(a[0] + o[0], YE + 0.2, a[1] + o[1]), C["coping"])
        m.quad(P(a[0] + o[0], YE + 0.2, a[1] + o[1]), P(b[0] + o[0], YE + 0.2, b[1] + o[1]), P(b[0] + o[0], YE, b[1] + o[1]), P(a[0] + o[0], YE, a[1] + o[1]), C["conc2"])
    # 가운데 높은 상자 (부평역사실) + 태양광 판
    for k, (a, b) in enumerate((((IU0, IV1), (IU1, IV1)), ((IU1, IV1), (IU1, IV0)), ((IU1, IV0), (IU0, IV0)), ((IU0, IV0), (IU0, IV1)))):
        concrete(m, a, b, YE, YEB, seed=50 + k)
    rect(m, IU0 + 0.3, IU1 - 0.3, IV0 + 0.3, IV1 - 0.3, YEB - 0.35, C["croof"])
    for (a, b, nx) in (((IU0, IV0), (IU1, IV0), (0, 1)), ((IU1, IV0), (IU1, IV1), (-1, 0)), ((IU1, IV1), (IU0, IV1), (0, -1)), ((IU0, IV1), (IU0, IV0), (1, 0))):
        o = np.array(nx) * 0.3
        m.quad(P(a[0], YEB, a[1]), P(b[0], YEB, b[1]), P(b[0] + o[0], YEB, b[1] + o[1]), P(a[0] + o[0], YEB, a[1] + o[1]), C["coping"])
        m.quad(P(a[0] + o[0], YEB, a[1] + o[1]), P(b[0] + o[0], YEB, b[1] + o[1]), P(b[0] + o[0], YEB - 0.35, b[1] + o[1]), P(a[0] + o[0], YEB - 0.35, a[1] + o[1]), C["conc2"])
    yb = YEB - 0.35
    for r in range(6):
        v0 = IV0 + 0.5 + r * 2.0
        for k in range(15):
            u0 = 16.8 + k * 1.03
            m.quad(P(u0, yb + 0.35, v0 + 1.6), P(u0 + 0.98, yb + 0.35, v0 + 1.6), P(u0 + 0.98, yb + 0.95, v0), P(u0, yb + 0.95, v0), tone(C["solar"], k * 11 + r * 5, 0.12))
        m.beam(P(16.8, yb + 0.35, v0 + 1.6), P(32.2, yb + 0.35, v0 + 1.6), 0.06, 0.06, C["sframe"])
        m.beam(P(16.8, yb + 0.95, v0), P(32.2, yb + 0.95, v0), 0.06, 0.06, C["sframe"])
        for u in (17.0, 24.5, 32.0): m.beam(P(u, yb, v0 + 0.1), P(u, yb + 0.95, v0 + 0.1), 0.08, 0.08, C["steel"])
    for (u, v) in ((11.0, -5.2), (11.0, -2.8)):
        m.box((u, YE, v), (0.9, 1.0, 1.8), C["ac"]); m.cyl((u, v), 0.3, 0.3, YE + 1.0, YE + 1.04, C["fan"], seg=8)


# ── 퍼걸러 (분홍 철골) ─────────────────────────────────────────────────────────
def pergola(m):
    """사진(남쪽·남동쪽): 각관 기둥 2줄×3, 줄마다 위 가로보(양옆으로 2 m 튀어나옴 + 바깥으로 뻗은 가새)와
    아래 묶음보, 기둥 줄 위로 긴 보, 줄 사이 가운데 가로보. 촘촘한 서까래는 없어요."""
    pc = C["pink"]; ua, ub = U_C0 + 0.35, U_C1 - 0.75; um = (ua + ub) / 2; rows = (9.9, 14.6, 19.3)
    cols = [(u, v) for v in rows for u in (ua, ub)]
    for (u, v) in cols: m.box((u, 0, v), (0.3, 5.3, 0.3), pc)
    for u in (ua, ub): m.box((u, 5.0, 14.6), (0.24, 0.3, rows[2] - rows[0] + 1.4), pc)          # 긴 보 (기둥 줄 위)
    for v in rows:
        m.box((um, 5.0, v), (ub - ua + 4.2, 0.3, 0.22), pc)                                         # 위 가로보 (양옆으로 튀어나옴)
        m.box((um, 4.25, v), (ub - ua, 0.26, 0.2), pc)                                              # 아래 묶음보
        for (u, du) in ((ua, -1.6), (ub, 1.6)): m.beam(P(u, 3.75, v), P(u + du, 5.02, v), 0.14, 0.14, pc)   # 바깥 가새
    for v in ((rows[0] + rows[1]) / 2, (rows[1] + rows[2]) / 2):
        m.box((um, 5.0, v), (ub - ua, 0.3, 0.2), pc)                                                # 줄 사이 가로보
    m.box((um, 5.06, 14.6), (0.2, 0.24, rows[2] - rows[0]), pc)                                     # 가운데 긴 보
    for (u, v) in cols: m.box((u, 0, v), (0.5, 0.12, 0.5), C["steel"])


# ── 둘레 ──────────────────────────────────────────────────────────────────────
def grid_fill(m, u0, u1, v0, v1, y, step, colf):
    us = np.linspace(u0, u1, max(1, int(round((u1 - u0) / step))) + 1)
    vs = np.linspace(v0, v1, max(1, int(round((v1 - v0) / step))) + 1)
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            rect(m, us[i], us[i + 1], vs[j], vs[j + 1], y, colf((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2, i, j))


def octagon(m, c, r, y, col):
    a = np.linspace(0, 2 * np.pi, 9) + np.pi / 8
    pts = [P(c[0] + r * np.cos(t), y, c[1] + r * np.sin(t)) for t in a]
    for k in range(8): m.tri(P(c[0], y, c[1]), pts[k], pts[k + 1], col)


def site(m, rng):
    # 남쪽 붉은 벽돌 광장: 4.6 m 마다 밝은 벽돌 줄
    LU = [-27.2 + 4.6 * k for k in range(7)]; LV = [10.6, 14.9]
    def brick(u, v, i, j):
        if any(abs(u - a) < 0.25 for a in LU) or any(abs(v - b) < 0.25 for b in LV): return tone(C["brick_l"], i * 7 + j, 0.04)
        return tone(mix(C["brick"], hexcol("#b8705a"), _soft(u, v, 0.6)), i * 131 + j * 17, 0.07)
    us = sorted(set([-30.6, 1.0] + [a + s for a in LU for s in (-0.25, 0.25)] + list(np.arange(-30.6, 1.0, 1.2))))
    vs = sorted(set([V_P, 18.2] + [b + s for b in LV for s in (-0.25, 0.25)] + list(np.arange(V_P, 18.2, 1.2))))
    us = [x for x in us if -30.6 <= x <= 1.0]; vs = [x for x in vs if V_P <= x <= 18.2]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            if us[i + 1] - us[i] < 0.05 or vs[j + 1] - vs[j] < 0.05: continue
            rect(m, us[i], us[i + 1], vs[j], vs[j + 1], 0.03, brick((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2, i, j))
    for a in LU:
        for b in LV:
            a_ = np.linspace(0, 2 * np.pi, 13)
            for k in range(12):
                p0, p1 = (a + 0.55 * np.cos(a_[k]), b + 0.55 * np.sin(a_[k])), (a + 0.55 * np.cos(a_[k + 1]), b + 0.55 * np.sin(a_[k + 1]))
                q0, q1 = (a + 0.4 * np.cos(a_[k]), b + 0.4 * np.sin(a_[k])), (a + 0.4 * np.cos(a_[k + 1]), b + 0.4 * np.sin(a_[k + 1]))
                m.quad(P(p0[0], 0.05, p0[1]), P(p1[0], 0.05, p1[1]), P(q1[0], 0.05, q1[1]), P(q0[0], 0.05, q0[1]), C["brick_l"])
    # 회랑 바닥 (밝은 돌)
    grid_fill(m, U_W, U_C0, V_S1, V_P, 0.03, 1.5, lambda u, v, i, j: tone(C["gran"], i * 7 + j * 3, 0.04))
    # 현관 앞 화강석 바닥: 밝은 판석 + 짙은 띠 + 팔각 무늬 둘 + 노란 점자 블록
    def gran(u, v, i, j):
        if (i % 4 == 0) or (j % 5 == 0): return tone(C["gran_d"], i + j, 0.05)
        return tone(mix(C["gran"], C["gran2"], 0.5 * _soft(u, v, 0.4)), i * 31 + j * 7, 0.05)
    grid_fill(m, U_C0, U_C1 + 0.8, V_CF, 18.2, 0.03, 0.9, gran)
    grid_fill(m, U_C0 + 1.1, U_C1 - 1.7, V_CG - 1.0, V_CF, 0.03, 1.0, lambda u, v, i, j: tone(C["gran"], i + j * 5, 0.04))
    um = (U_C0 + U_C1) / 2 - 0.3
    for vc in (12.0, 16.4):
        octagon(m, (um, vc), 1.75, 0.055, hexcol("#8a4a3a")); octagon(m, (um, vc), 1.5, 0.065, hexcol("#e9dcc6"))
        for i in range(-2, 3):
            for j in range(-1, 2):
                if (i + j) % 2 == 0 and abs(i) + abs(j) < 3:
                    rect(m, um + i * 0.5 - 0.25, um + i * 0.5 + 0.25, vc + j * 0.5 - 0.25, vc + j * 0.5 + 0.25, 0.075, hexcol("#b96f55"))
    rect(m, um - 2.6, um - 2.0, V_CF, 18.2, 0.055, C["tact"]); rect(m, U_C0, U_C1 + 0.8, 17.0, 17.6, 0.055, C["tact"])
    # 동관 앞: 화강석 띠 + 잔디 정원 + 굽은 길 + 덤불·나무·바위
    grid_fill(m, U_C1 + 0.8, U_E + 0.3, V_ES, 10.4, 0.03, 1.2, lambda u, v, i, j: tone(C["gran"], i * 5 + j, 0.04))
    rect(m, U_C1 + 0.8, U_E + 0.3, 10.4, 10.6, 0.08, C["curb"])
    grid_fill(m, U_C1, U_E, V_ES - 1.0, V_ES, 0.03, 1.2, lambda u, v, i, j: tone(C["gran"], i * 3 + j, 0.04))
    grid_fill(m, U_C1 + 0.8, U_E + 0.3, 10.6, 18.2, 0.07, 1.8, lambda u, v, i, j: mix(C["lawn"], C["lawn2"], _soft(u, v, 0.5)))
    walk = smooth_path([(U_C1 + 0.8, 15.2), (16.0, 14.0), (22.0, 13.0), (28.0, 12.6), (U_E + 0.3, 11.6)], n=24)
    ribbon(m, walk, 1.6, 0.1, C["path"], hexcol("#c6c3ba"))
    for u in np.arange(U_C1 + 1.6, U_E, 1.3):
        blob(m, u + rng.uniform(-0.2, 0.2), 0.55, 11.2 + rng.uniform(-0.15, 0.15), rng.uniform(0.55, 0.7), SHRUB[int(rng.integers(0, 3))], seg=6)
    for (u, v) in ((19.0, 16.5), (29.5, 16.0)): tree(m, u, v, rng, kind="round", h=rng.uniform(6.0, 7.0), y0=0.07)
    tree(m, 14.6, 17.0, rng, kind="cherry", h=5.5, y0=0.07)
    for (u, v) in ((24.5, 15.6), (25.4, 16.1), (33.2, 14.6)): blob(m, u, 0.25, v, 0.5, hexcol("#e9e6dc"), seg=6)
    # 동쪽 벽돌 길, 동관 둘레 띠
    grid_fill(m, U_E + 0.3, U_E + 2.8, -18.0, 10.4, 0.03, 1.4, lambda u, v, i, j: tone(C["brick"], i * 3 + j * 5, 0.07))
    grid_fill(m, U_E, U_E + 0.3, V_N, V_ES, 0.03, 1.4, lambda u, v, i, j: C["gran"])
    # 북쪽: 건물 둘레 돌길 + 벽돌 띠 + 무늬 광장 일부
    grid_fill(m, -31.5, U_E + 0.3, -16.4, V_N, 0.03, 1.5, lambda u, v, i, j: tone(C["gran"], i * 11 + j, 0.05))
    grid_fill(m, -12.0, U_E + 2.8, -18.0, -16.4, 0.03, 1.4, lambda u, v, i, j: tone(C["brick"], i * 3 + j, 0.07))
    def plaza(u, v, i, j):
        if u < 4.0:
            a, b = (u + 20.0) % 3.0, (v + 30.0) % 3.0
            ring_ = (0.35 < a < 0.75 or 2.25 < a < 2.65) and 0.35 < b < 2.65 or (0.35 < b < 0.75 or 2.25 < b < 2.65) and 0.35 < a < 2.65
            return hexcol("#9c9ea0") if ring_ else tone(hexcol("#d6d5cf"), i + j, 0.03)
        return tone(hexcol("#d8d7d1") if (int((u - 4) // 6) + int((v + 30) // 6)) % 2 else hexcol("#c4c3bd"), i * 7 + j, 0.03)
    grid_fill(m, -14.0, U_E + 0.3, -24.0, -18.0, 0.03, 0.4, plaza)
    # 서쪽: 주차장 끝(찍힌 무늬 콘크리트, 주차선, 장애인 칸 둘), 화단, 표지판, 가로등
    def stamp(u, v, i, j): return tone(mix(C["stamp"], C["stamp2"], _soft(u * 2.3, v * 2.3, 0.4)), i * 13 + j * 7, 0.05)
    grid_fill(m, -39.0, -30.6, -15.0, 12.6, 0.03, 0.9, stamp)
    for v in np.arange(-14.6, 4.4, 2.5): rect(m, -39.0, -34.0, v - 0.06, v + 0.06, 0.05, C["line"])
    rect(m, -39.0, -34.0, 4.6, 10.6, 0.05, C["hblue"])
    for (v0, v1) in ((4.6, 4.72), (7.0, 7.12), (8.2, 8.32), (10.48, 10.6)): rect(m, -39.0, -34.0, v0, v1, 0.06, C["line"])
    for k in range(5): m.quad(P(-38.6 + k * 0.9, 0.06, 7.12), P(-38.2 + k * 0.9, 0.06, 7.12), P(-37.6 + k * 0.9, 0.06, 8.2), P(-38.0 + k * 0.9, 0.06, 8.2), C["line"])
    for vc in (5.85, 9.35):                                             # 휠체어 표시 (흰 점 + 원)
        a_ = np.linspace(0, 2 * np.pi, 11)
        for k in range(10):
            p0, p1 = (-36.0 + 0.7 * np.cos(a_[k]), vc + 0.7 * np.sin(a_[k])), (-36.0 + 0.7 * np.cos(a_[k + 1]), vc + 0.7 * np.sin(a_[k + 1]))
            q0, q1 = (-36.0 + 0.52 * np.cos(a_[k]), vc + 0.52 * np.sin(a_[k])), (-36.0 + 0.52 * np.cos(a_[k + 1]), vc + 0.52 * np.sin(a_[k + 1]))
            m.quad(P(p0[0], 0.065, p0[1]), P(p1[0], 0.065, p1[1]), P(q1[0], 0.065, q1[1]), P(q0[0], 0.065, q0[1]), C["line"])
        rect(m, -36.3, -35.7, vc - 0.15, vc + 0.15, 0.065, C["line"])
    for v in np.arange(-13.4, 10.6, 2.5):                               # 차 막이 (검정·노랑)
        m.box((-33.9, 0.03, v), (0.25, 0.14, 1.6), C["rubber"]); m.box((-33.9, 0.17, v), (0.27, 0.02, 0.5), C["tact"])
    m.box((-32.0, 0.0, -5.2), (3.6, 0.32, 14.8), C["curb"])               # 화단 (낮은 턱)
    rect(m, -33.6, -30.4, -12.5, 2.1, 0.33, C["bed"])
    for k in range(16):
        v = -12.0 + k * 0.92
        blob(m, -32.0 + rng.uniform(-0.8, 0.8), 0.75, v + rng.uniform(-0.2, 0.2), rng.uniform(0.45, 0.65), SHRUB[k % 3], seg=6)
    tree(m, -32.3, -8.5, rng, kind="round", h=4.5, y0=0.33); tree(m, -31.6, 0.4, rng, kind="round", h=4.2, y0=0.33)
    m.beam(P(-32.6, 0, 3.6), P(-32.6, 2.6, 3.6), 0.08, 0.08, C["steel"]); m.box((-32.6, 1.95, 3.6), (0.06, 0.7, 0.6), C["hblue"], yaw=0)
    m.box((-32.55, 2.05, 3.6), (0.06, 0.25, 0.25), C["line"])
    lamp_post(m, -33.4, -2.6)
    for (u, v) in ((-35.5, -19.5), (-33.0, -21.8), (-37.5, -16.8), (-25.5, -19.8)):
        tree(m, u, v, rng, kind="korpine", h=rng.uniform(7.0, 8.5), y0=0.0)
    # 길가 가로수 (남쪽 보도)
    for u in (-27.0, -20.6, -14.2, -7.8, -1.6, 12.6, 19.0, 25.4, 31.8):
        tree(m, u + rng.uniform(-0.3, 0.3), 20.4 + rng.uniform(-0.3, 0.3), rng, kind="round", h=rng.uniform(7.0, 8.2), y0=0.0)
    # 열주 앞 좁은 화단과 나무
    rect(m, -25.4, -14.6, V_P, V_P + 0.9, 0.06, C["bed"])
    for u in np.arange(-25.0, -14.6, 1.1): blob(m, u, 0.35, V_P + 0.45, 0.4, SHRUB[int(u) % 3], seg=6)
    tree(m, -21.8, 7.4, rng, kind="round", h=6.5, y0=0.03)
    # 국기 게양대 셋 (태극기 + 흰 깃발 둘), 쌍등 가로등, 노랑·검정 난간
    for k, (u, h) in enumerate(((-19.6, 10.6), (-16.2, 10.0), (-12.8, 10.0))):
        m.cyl((u, 7.7), 0.07, 0.05, 0.0, h, C["steel"], seg=8); m.cyl((u, 7.7), 0.11, 0.11, h, h + 0.15, hexcol("#d8c060"), seg=8)
        f0 = P(u + 0.07, h - 0.15, 7.7)
        m.quad(f0, f0 + P(0.5, -0.05, 0.12), f0 + P(0.45, -1.5, 0.18), f0 + P(0, -1.45, 0), C["white"])
        if k == 0:
            m.quad(f0 + P(0.18, -0.55, 0.06), f0 + P(0.32, -0.56, 0.09), f0 + P(0.31, -0.72, 0.1), f0 + P(0.17, -0.71, 0.06), hexcol("#c8323c"))
            m.quad(f0 + P(0.17, -0.71, 0.06), f0 + P(0.31, -0.72, 0.1), f0 + P(0.3, -0.88, 0.1), f0 + P(0.16, -0.87, 0.06), hexcol("#2f4f9a"))
        else:
            m.quad(f0 + P(0.15, -0.6, 0.06), f0 + P(0.33, -0.61, 0.09), f0 + P(0.32, -0.85, 0.1), f0 + P(0.14, -0.84, 0.06), C["fblue"] if k == 1 else C["maroon"])
    lamp_post(m, -9.4, 7.8, double=True)
    for v in (9.0, 12.2, 15.4):
        for (a, b) in ((v - 1.1, v + 1.1),):
            m.beam(P(-30.9, 0, a), P(-30.9, 0.75, a), 0.07, 0.07, C["tact"]); m.beam(P(-30.9, 0, b), P(-30.9, 0.75, b), 0.07, 0.07, C["tact"])
            for t in range(4):
                c0, c1 = a + (b - a) * t / 4, a + (b - a) * (t + 1) / 4
                m.beam(P(-30.9, 0.75, c0), P(-30.9, 0.75, c1), 0.08, 0.08, C["tact"] if t % 2 == 0 else C["rubber"])


def lamp_post(m, u, v, double=False):
    m.cyl((u, v), 0.09, 0.07, 0.0, 4.4, C["lamp"], seg=8)
    if double:
        for du in (-0.55, 0.55):
            m.beam(P(u, 4.2, v), P(u + du, 4.35, v), 0.05, 0.05, C["lamp"])
            m.cyl((u + du, v), 0.05, 0.3, 4.0, 4.32, hexcol("#3a3f42"), seg=8); m.cyl((u + du, v), 0.12, 0.12, 3.85, 4.0, hexcol("#f5efd8"), seg=8)
    else:
        m.box((u, 4.0, v), (0.36, 0.5, 0.36), hexcol("#f2ebd2")); m.cyl((u, v), 0.3, 0.03, 4.5, 4.8, C["lamp"], seg=8)


def build():
    m = Mesh(); rng = np.random.default_rng(15)
    tower(m); west_wing(m); portico(m); canopy(m); core(m, rng); east_wing(m); pergola(m); site(m, rng)
    # 건물 축 좌표 (u, y, v) → 지도 좌표 (x, y, z)
    # 덤불·바위 아랫부분이 땅(높이 0) 아래로 내려가지 않게 눌러 둬요 (게임이 가장 낮은 점을 0 에 맞춰요)
    m.p = [np.array([p[0] * DU[0] + p[2] * DV[0], max(p[1], 0.0), p[0] * DU[1] + p[2] * DV[1]]) for p in m.p]
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "bupyeong-museum", "bupyeong-museum.glb")
    m = build()
    print("tris", len(m.i) // 3)
    save_small(m, out, "bupyeong-museum")
