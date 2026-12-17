"""자유공원의 세 모퉁이를 실제 모습대로 지어요.

- 무대 뒤 지하 화장실: 계단 · 꺼진 마당 · 둥근 덮개 · 난간, 그리고 벽돌 길 남쪽의 장애인 화장실
- 북쪽으로 내려가는 자유공원로: 돌 축대와 바위 화단, 낙엽색 흙 비탈, 동쪽 쇠 울타리, 흰 띠 두른 말뚝, 일방통행 표지
- 기념탑 광장의 북서 계단과 둥근 관목 쉼터, 북쪽 길가의 빨간 지붕 집
자리와 색은 2023-04-30 현장 사진, 2025년 4월 항공사진, 2025년 7월 거리뷰를 따랐고, 지하층 깊이·단 수·안쪽 모습은 어림이에요.
"""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from glbkit import Mesh, mix
from walkkit import shade, tint, place
from figures import sphere, lathe, ellipsoid, tube
from street_front import hexcol
import park_plaza as PLAZA_
import park_layout as L_
from park_layout import wc, WC_T, WC_F, WC_TOP, WC_FOOT, WC_END, WC_W, WC_COURT, WC_HOLE, WC_DOORS, HUT_C, HUT_L, HUT_D, HUT, _u, _v, RED_C, RED_T, RED_N, RED_A, RED_B, red_rect
from park_ground import ROAD, LANE, ss, side_strip, cut_stone, polys, KERB_W

V = lambda q, y: (float(q[0]), float(y), float(q[1]))
f_yaw = lambda o: math.atan2(float(o[0]), float(o[1]))
GRAN, GRAN2, GRAN3 = hexcol("#bdb8ad"), hexcol("#cbc6bb"), hexcol("#a9a499")
SOLIDS = []                                                                                            # 흙이 기대는 담 (도형, 높이)
CUTS = []                                                                                              # 땅을 뚫을 자리 (지형을 굳힌 다음 잘라요)


def ring_of(poly):
    """다각형 둘레를 '바깥이 오른쪽' 인 변들로."""
    P = np.array(shapely.geometry.polygon.orient(poly, 1.0).exterior.coords)
    return [(a, b) for a, b in zip(P[:-1], P[1:])]


# ───────────────────────── 지하 화장실 ─────────────────────────
N_STEP, RISE = 18, .165


def toilet(G, A):
    m, MD, SIGNS, bush = G["m"], G["MD"], G["SIGNS"], G["bush"]; w0, w1 = WC_W; yT = float(A.Y(*wc(WC_TOP, 1.24))[0]); yB = yT - N_STEP * RISE; run = (WC_FOOT - WC_TOP) / N_STEP
    tile, tile2, joint, dark, cap = map(hexcol, ("#d6d4ca", "#cbc9be", "#a9a79c", "#a5a299", "#d9d6cc")); steel = hexcol("#a3b5a6"); wood = [hexcol(c) for c in ("#8f8268", "#9a8c70", "#857960")]
    top = lambda q: max(float(A.Y(*q)[0]), float(G["H1"](*q)) + .1) + .30                               # 난간 밑 돌턱 윗선: 둘레 땅보다 30 cm 위
    # 계단: 화강석 디딤판, 까만 미끄럼막이, 위아래 노란 점자 블록
    c1, c2, ris = hexcol("#c7c3b8"), hexcol("#bcb8ad"), hexcol("#a8a499")
    for k in range(N_STEP):
        s0, s1 = WC_TOP + run * k, WC_TOP + run * (k + 1); y = yT - RISE * (k + 1); q = lambda s, w, y_=y: V(wc(s, w), y_)
        m.quad(q(s0, w1), q(s0, w0), q(s0, w0, y + RISE), q(s0, w1, y + RISE), ris); m.quad(q(s0, w0), q(s0, w1), q(s1, w1), q(s1, w0), c1 if k % 2 else c2)
        MD.quad(q(s0 + .03, w0 + .02, y + RISE + .004 - RISE), q(s0 + .03, w1 - .02, y + .004), q(s0 + .075, w1 - .02, y + .004), q(s0 + .075, w0 + .02, y + .004), hexcol("#3e4041")) if k else None
        MD.quad(*[q(s1 - a, w, y + .005) for a, w in ((.075, w0 + .02), (.075, w1 - .02), (.03, w1 - .02), (.03, w0 + .02))], hexcol("#3e4041"))
    yel = hexcol("#d9ad3a")
    for s0, s1, y in ((WC_TOP - .72, WC_TOP - .4, lambda q: float(A.Y(*q)[0]) + .012), (WC_FOOT + .3, WC_FOOT + .62, lambda q: yB + .008)): MD.quad(*[V(wc(s, w), y(wc(s, w))) for s, w in ((s0, w0 + .12), (s0, w1 - .22), (s1, w1 - .22), (s1, w0 + .12))], yel); [MD.quad(*[V(wc(s0 + .05 + i * .075 + a, w0 + .18 + j * .093 + b), y(wc(s0 + .05 + i * .075 + a, w0 + .18 + j * .093 + b)) + .006) for a, b in ((0, 0), (0, .045), (.035, .045), (.035, 0))], shade(yel, .2)) for i in range(4) for j in range(17)]
    # 바닥: 45 cm 미끄럼막이 타일
    fl = [hexcol(c) for c in ("#cbcdc3", "#c5c7bd", "#cfd1c7", "#c2c4ba")]
    for s0, s1, a, b in ((WC_FOOT, WC_END, w0, w1), (WC_FOOT, WC_COURT[1], w1, WC_COURT[2]), (*WC_COURT[:2], *WC_COURT[2:])):
        ni, nj = max(1, round((s1 - s0) / .9)), max(1, round((b - a) / .9))
        for i in range(ni):
            for j in range(nj): m.quad(*[V(wc(s0 + (s1 - s0) * (i + u) / ni, a + (b - a) * (j + v) / nj), yB) for u, v in ((0, 0), (0, 1), (1, 1), (1, 0))], fl[(i * 7 + j * 5) % 4])
        for i in range(int((s1 - s0) / .45) + 1): s = min(s1, s0 + i * .45); MD.quad(*[V(wc(s + d, w), yB + .004) for d, w in ((-.006, a), (-.006, b), (.006, b), (.006, a))], joint)
        for j in range(int((b - a) / .45) + 1): w = min(b, a + j * .45); MD.quad(*[V(wc(s, w + d), yB + .004) for d, s in ((-.006, s0), (-.006, s1), (.006, s1), (.006, s0))], joint)
    # 벽: 밝은 타일 + 허리 높이 파란 띠. 계단 어귀는 열려 있고, 무대 쪽 벽에는 여자·남자 화장실 어귀가 있어요
    P0 = np.array([wc(0, 0)]); S = lambda q: float((np.asarray(q) - wc(0, 0)) @ WC_T); W = lambda q: float(-(np.asarray(q) - wc(0, 0)) @ WC_F)
    def face(a, b, y0, ya, yb, o, band=True):
        """a→b 벽면 한 장(아래 y0, 위 ya·yb). o = 방 안쪽 방향."""
        t = (b - a) / np.hypot(*(b - a)) * .0165; a, b = a + np.asarray(o) * .016 - t, b + np.asarray(o) * .016 + t                                      # 포장 옆면보다 앞에: 같은 자리에 두 면이 겹치면 번쩍거려요
        m.quad(V(a, y0), V(b, y0), V(b, yb), V(a, ya), tile); L = float(np.hypot(*(b - a))); t = (b - a) / L; e = np.asarray(o) * .006
        for k in range(1, int(L / .6) + 1): q = a + t * k * .6 + e; k * .6 < L - .05 and MD.quad(V(q - t * .005, y0), V(q + t * .005, y0), V(q + t * .005, ya + (yb - ya) * k * .6 / L), V(q - t * .005, ya + (yb - ya) * k * .6 / L), joint)
        for h in np.arange(.3, max(ya, yb) - y0, .3):
            if y0 + h < min(ya, yb) - .04: MD.quad(V(a + e, y0 + h - .005), V(b + e, y0 + h - .005), V(b + e, y0 + h + .005), V(a + e, y0 + h + .005), joint)
        if band: MD.quad(V(a + e * 1.3, y0 + 1.2), V(b + e * 1.3, y0 + 1.2), V(b + e * 1.3, y0 + 1.35), V(a + e * 1.3, y0 + 1.35), hexcol("#4f86ad"))
    rails = []
    for a, b in ring_of(WC_HOLE):
        L = float(np.hypot(*(b - a))); t = (b - a) / L; o = np.array([t[1], -t[0]]); mid = (a + b) / 2                      # o = 구멍 바깥
        if S(mid) < WC_TOP + .05: continue                                                               # 내려가는 어귀
        stage_side = W(mid) < w0 + .05; stairs = min(S(a), S(b)) < WC_FOOT - .2 and W(mid) < w1 + .1
        if stage_side:                                                                                   # 무대 아래 벽: 화장실 어귀 두 곳을 비워요
            sa, sb = sorted((S(a), S(b))); [MD.beam(V(wc(sa + (sb - sa) * k / 6, w0 / 2 - .01), yT + .345), V(wc(sa + (sb - sa) * (k + 1) / 6, w0 / 2 - .01), yT + .345), w0 + .12, .05, cap) for k in range(6)]; cuts = [sa] + [v for d in WC_DOORS for v in d] + [sb]
            for i, (u, v) in enumerate(zip(cuts, cuts[1:])):
                p, q = wc(u, w0), wc(v, w0); hi = yT + .34
                if i % 2 == 0: [face(wc(u + (v - u) * k / 4, w0), wc(u + (v - u) * (k + 1) / 4, w0), yB - .1, hi, hi, -WC_F, u > WC_FOOT - .1) for k in range(4)] if i == 0 else face(p, q, yB - .1, hi, hi, -WC_F)
                else: face(p, q, yB + 2.15, hi, hi, -WC_F, False); room(G, u, v, yB, i == 1)
            continue
        n = max(1, int(L / 1.0)); pts = [a + t * L * k / n for k in range(n + 1)]; ys = [top(p + o * .16) for p in pts]
        for p, q, ya, yb in zip(pts, pts[1:], ys, ys[1:]): face(p, q, yB - .1, ya, yb, -o, not stairs)
        e = o * .3; p, q = a - t * .0, b + t * .0                                                      # 어두운 돌턱과 밝은 갓돌
        for p, q, ya, yb in zip(pts, pts[1:], ys, ys[1:]): m.quad(V(p + e, ya - 1.0), V(q + e, yb - 1.0), V(q + e, yb), V(p + e, ya), dark); m.quad(V(p, ya), V(q, yb), V(q + e, yb), V(p + e, ya), cap)
        for p, q, ya, yb in zip(pts, pts[1:], ys, ys[1:]): MD.beam(V(p + o * .15, ya + .025), V(q + o * .15, yb + .025), .38, .06, cap)
        for p, y in ((a, ys[0]), (b, ys[-1])): MD.box((p[0] + o[0] * .15, y - .3, p[1] + o[1] * .15), (.3, .33, .3), dark, yaw=f_yaw(o), top=cap)
        rails.append((a + o * .15, b + o * .15, ys[0] + .05, ys[-1] + .05))
    for a, b, ya, yb in rails:                                                                          # 난간: 회녹색 쇠틀에 나무빛 세로살을 번갈아 (사진 035)
        L = float(np.hypot(*(b - a))); t = (b - a) / L; n = max(1, round(L / 1.55)); yaw = f_yaw(np.array([-t[1], t[0]])); y_ = lambda s: ya + (yb - ya) * s / L
        for k in range(n + 1): q = a + t * L * k / n; m.box((q[0], y_(L * k / n) - .06, q[1]), (.085, 1.08, .085), steel, yaw=yaw, top=tint(steel, .2)); MD.box((q[0], y_(L * k / n) + 1.02, q[1]), (.12, .04, .12), tint(steel, .12), yaw=yaw)
        for h, th in ((.97, .07), (.82, .04), (.1, .05)): (m if h > .9 else MD).beam(V(a, ya + h), V(b, yb + h), .06, th, steel)
        for i in range(int(L / .165)): s = .09 + i * .165; s < L - .05 and abs((s * n / L + .5) % 1 - .5) * L / n > .07 and MD.box((*(a + t * s)[:1], y_(s) + .12, (a + t * s)[1]), (.085, .69, .022), wood[(i // 2) % 3] if i % 2 else steel, yaw=yaw)
        PLAZA_.FENCES.append([float(a[0]), float(a[1]), float(b[0]), float(b[1]), min(ya, yb) - .3, max(ya, yb) + 1.0])
    for w in (w0 + .10, w1 - .14):                                                                      # 계단 손잡이
        p0, p1 = wc(WC_TOP + .34, w), wc(WC_FOOT + .25, w); MD.beam(V(p0, yT + .82), V(p1, yB + .86), .045, .045, hexcol("#b9bfc1")); [MD.beam(V(p0 + (p1 - p0) * u, yT + .82 + (yB + .04 - yT) * u), V(p0 + (p1 - p0) * u + WC_F * (.06 if w < 1 else -.06), yT + .74 + (yB + .04 - yT) * u), .025, .025, hexcol("#8f9698")) for u in np.linspace(.04, .96, 6)]
    for w, o_ in ((w0 + .10, -.11), (w1 - .14, .15)):                                                  # 손잡이 양 끝은 벽으로 꺾어 맺어요
        for s_, y_e in ((WC_TOP + .34, yT + .82), (WC_FOOT + .25, yB + .86)): MD.beam(V(wc(s_, w), y_e), V(wc(s_, w + o_), y_e), .045, .045, hexcol("#b9bfc1")); MD.beam(V(wc(s_, w), y_e + .02), V(wc(s_, w), y_e - .16), .045, .045, hexcol("#b9bfc1"))
    for sgn_ in (1,): e0, e1 = wc(WC_TOP + .03, -.075), wc(WC_TOP + .03, w0 + .005); m.quad(V(e0, yT - .25), V(e1, yT - .25), V(e1, yT + .34), V(e0, yT + .34), hexcol("#c9c6bc")); e2 = wc(WC_TOP + 1.6, -.075); m.quad(V(e2, yT - .25), V(e0, yT - .25), V(e0, yT + .34), V(e2, yT + .34), hexcol("#c9c6bc"))      # 무대 쪽 갓돌 밑을 채워요
    for s in (-1, 1): q = wc(WC_TOP + .05, w1 + .15 if s > 0 else w0 - .02); MD.box((q[0], yT - .2, q[1]), (.1, 1.35, .1), steel, yaw=f_yaw(WC_T))
    # 둥근 덮개: 청록 투명판 · 갈빗대 · 기둥 (2025년 항공사진)
    s0, s1 = WC_TOP - .75, 2.0; prof = [(.06, 2.74), (.38, 2.93), (.8, 3.04), (1.25, 3.06), (1.7, 2.97), (2.1, 2.76), (2.42, 2.46), (2.6, 2.12)]; sheet_, sheet2, rib = hexcol("#35b09a"), hexcol("#45bfa8"), hexcol("#9db3a3"); nb = 12
    for i in range(nb):
        a, b = s0 + (s1 - s0) * i / nb, s0 + (s1 - s0) * (i + 1) / nb
        for (wa, ha), (wb, hb) in zip(prof, prof[1:]): m.quad(V(wc(a, wa), yT + ha), V(wc(b, wa), yT + ha), V(wc(b, wb), yT + hb), V(wc(a, wb), yT + hb), sheet_ if i % 2 else sheet2)
    for i in range(nb + 1):
        s = s0 + (s1 - s0) * i / nb
        for (wa, ha), (wb, hb) in zip(prof, prof[1:]): MD.beam(V(wc(s, wa), yT + ha - .03), V(wc(s, wb), yT + hb - .03), .05, .07, rib)
        if i % 2 == 0:
            q = wc(s, w1 + .15); yb_ = yT - .05 if s < WC_TOP else yB + .1 if WC_FOOT + .1 < s < WC_COURT[1] - .1 else top(q); m.box((q[0], yb_ - .1, q[1]), (.09, yT + 2.64 - yb_ + .1, .09), rib, yaw=f_yaw(WC_F)); MD.beam(V(q, yT + 2.05), V(wc(s, w1 - .55), yT + 2.82), .045, .045, rib)
            if s < -6.3: q = wc(s, .1); m.box((q[0], yT - .1, q[1]), (.09, 2.82, .09), rib, yaw=f_yaw(WC_F))
    for wa, ha in (prof[0], prof[3], prof[-1]): MD.beam(V(wc(s0, wa), yT + ha - .06), V(wc(s1, wa), yT + ha - .06), .06, .08, rib)
    # 꺼진 마당: 긴 걸상, 화분, 배수구, 벽등
    cs, cw = (WC_COURT[0] + WC_COURT[1]) / 2, (WC_COURT[2] + WC_COURT[3]) / 2; q = wc(cs, WC_COURT[3] - .55); PLAZA_.bench(m, MD, q, WC_F, yB)
    for s, w in ((WC_COURT[0] + .6, WC_COURT[3] - .6), (WC_COURT[1] - .6, WC_COURT[3] - .6), (WC_COURT[0] + .6, WC_COURT[2] + .55)): q = wc(s, w); lathe(m, q[0], q[1], [(.24, yB), (.3, yB + .06), (.4, yB + .42), (.45, yB + .55), (.45, yB + .6), (.37, yB + .6), (.36, yB + .52)], hexcol("#9a5f44"), seg=14); MD.cyl((q[0], q[1]), .37, .37, yB + .48, yB + .53, hexcol("#46382a"), seg=12); bush("hedge", q[0], q[1], yB + .45, .42, 1.5); [bush("bed", q[0] + .2 * math.cos(a), q[1] + .2 * math.sin(a), yB + .52, .17, 1.0, c) for a, c in ((0, "#e2557a"), (2.1, "#f5c21f"), (4.2, "#f4f1e8"))]
    q = wc(cs, cw - .6); MD.box((q[0], yB + .002, q[1]), (.42, .012, .42), hexcol("#7d8284"), yaw=f_yaw(WC_T)); [MD.box((*(q + WC_T * (k * .07 - .14))[:1], yB + .012, (q + WC_T * (k * .07 - .14))[1]), (.36, .006, .03), hexcol("#4e5254"), yaw=f_yaw(WC_T)) for k in range(5)]
    for q, o in ((wc(cs - 1.2, WC_COURT[3] - .02), WC_F), (wc(cs + 1.2, WC_COURT[3] - .02), WC_F), (wc(-.6, w0 + .02) * .5 + wc(.8, w0 + .02) * .5, -WC_F)): p = q + o * .07; MD.box((p[0], yB + 2.1, p[1]), (.5, .11, .1), hexcol("#f4efdc"), yaw=f_yaw(o)); G["GLOW"]["lamp"].append([round(float(p[0] + o[0] * .1), 2), round(yB + 2.15, 2), round(float(p[1] + o[1] * .1), 2)])
    sg = lambda q, o, y, w, h, t, bg, fg, **k: SIGNS.append(dict(dict(at=[float(q[0]), float(y), float(q[1])], yaw=f_yaw(o), w=w, h=h, t=t, bg=bg, fg=fg, edge=bg, atlas=True), **k))
    for i, ((a, b), t_, c) in enumerate(zip(WC_DOORS, ("여자", "남자"), ("#c2475f", "#2f6aa8"))): q = wc((a + b) / 2, w0 + .04); sg(q, -WC_F, yB + 2.42, .95, .34, t_, c, "#ffffff"); figure(MD, wc(b + .28 if i == 0 else a - .28, w0 + .012), -WC_F, yB + 1.62, hexcol(c), i == 0)
    q = wc(WC_TOP - .78, 1.35); sg(q, -WC_T, yT + 2.62, 1.7, .36, "공중화장실", "#1f6f63", "#ffffff", s="PUBLIC TOILET"); MD.box((q[0] + WC_T[0] * .03, yT + 2.42, q[1] + WC_T[1] * .03), (1.78, .42, .05), hexcol("#1b5a51"), yaw=f_yaw(-WC_T))
    CUTS.append(WC_HOLE.buffer(.12, join_style="mitre")); G["WC_FLOOR"] = yB; G["TOILET_AT"] = wc(-.6, 1.4)
    # 덮개와 난간 둘레의 산울타리 (사진 035: 장애인 화장실과 계단 사이)
    for s, w in [(s, WC_W[1] + .85) for s in np.arange(WC_TOP + .4, WC_COURT[0] - 1.0, .8)] + [(WC_COURT[0] - .75, w) for w in np.arange(WC_COURT[2] + .2, WC_COURT[3] + .6, .8)] + [(s, WC_COURT[3] + .85) for s in np.arange(WC_COURT[0] - .2, WC_COURT[1] + .6, .8)]:
        q = wc(s, w); HUT.distance(Point(q)) > .55 and bush("hedge", q[0], q[1], float(G["H1"](*q)), .62, 1.05, yaw=-math.atan2(WC_T[1], WC_T[0]))
    hut(G, A, sg)


def figure(M, q, o, y, c, lady):
    """화장실 그림표: 동그란 머리와 치마·바지 (벽에 붙은 납작한 조각)."""
    t = np.array([-o[1], o[0]]); P = lambda u, v, d=.004: V(q + t * u + o * d, y + v); wh = hexcol("#f4f3ee"); M.quad(P(-.17, -.3, .001), P(.17, -.3, .001), P(.17, .3, .001), P(-.17, .3, .001), wh); a = np.linspace(0, 2 * math.pi, 13)
    for u, v in zip(a, a[1:]): M.tri(P(0, .19), P(.055 * math.cos(u), .19 + .055 * math.sin(u)), P(.055 * math.cos(v), .19 + .055 * math.sin(v)), c)
    if lady: M.quad(P(-.035, .11), P(.035, .11), P(.12, -.1), P(-.12, -.1), c); [M.quad(P(x - .022, -.1), P(x + .022, -.1), P(x + .022, -.25), P(x - .022, -.25), c) for x in (-.04, .04)]
    else: M.quad(P(-.08, .11), P(.08, .11), P(.07, -.07), P(-.07, -.07), c); [M.quad(P(x - .027, -.07), P(x + .027, -.07), P(x + .027, -.25), P(x - .027, -.25), c) for x in (-.04, .04)]


def room(G, sa, sb, yB, lady):
    """화장실 어귀 안쪽: 짧은 앞방, 세면대와 거울, 안이 들여다보이지 않게 막은 가림벽."""
    m, MD = G["m"], G["MD"]; w0, d, h = WC_W[0], 1.62, 2.15; wall, floor, ceil = hexcol("#e3e2da"), hexcol("#b9bdb9"), hexcol("#eceae2"); p = lambda s, w, y: V(wc(s, w0 - w), yB + y); band = hexcol("#d98aa0" if lady else "#6fa0c8"); s0, s1 = sa, sb
    m.quad(p(s0, 0, 0), p(s1, 0, 0), p(s1, d, 0), p(s0, d, 0), floor); m.quad(p(s0, 0, h), p(s1, 0, h), p(s1, d, h), p(s0, d, h), ceil); m.quad(p(s0, 0, 0), p(s0, d, 0), p(s0, d, h), p(s0, 0, h), wall); m.quad(p(s1, 0, 0), p(s1, d, 0), p(s1, d, h), p(s1, 0, h), shade(wall, .05)); m.quad(p(s0, d, 0), p(s1, d, 0), p(s1, d, h), p(s0, d, h), tint(wall, .2))
    for s in (s0 + .006, s1 - .006): MD.quad(p(s, 0, 1.2), p(s, d, 1.2), p(s, d, 1.35), p(s, 0, 1.35), band)
    for s in (s0, s1): MD.beam(p(s, .0, 0), p(s, .0, h), .07, .07, hexcol("#8c9496"))
    MD.beam(p(s0, 0, h), p(s1, 0, h), .07, .07, hexcol("#8c9496")); c = (s0 + s1) / 2
    q = wc(c, w0 - d + .24); ya = f_yaw(-WC_F); m.box((q[0], yB + .72, q[1]), (s1 - s0 - .1, .1, .46), hexcol("#f1f0ea"), yaw=ya); MD.box((q[0], yB + .45, q[1]), (s1 - s0 - .2, .27, .3), hexcol("#b9b2a2"), yaw=ya)
    for u in (-.27, .27): a = wc(c + u, w0 - d + .22); MD.cyl((a[0], a[1]), .15, .15, yB + .805, yB + .826, hexcol("#dfe3e2"), seg=12); a = wc(c + u, w0 - d + .09); MD.beam(V(a, yB + .82), V(a, yB + .98), .025, .025, hexcol("#aeb6b8")); b = wc(c + u, w0 - d + .2); MD.beam(V(a, yB + .98), V(b, yB + .95), .025, .02, hexcol("#aeb6b8"))
    MD.quad(p(s0 + .12, d - .012, 1.08), p(s1 - .12, d - .012, 1.08), p(s1 - .12, d - .012, 1.9), p(s0 + .12, d - .012, 1.9), hexcol("#b7cdd4")); MD.quad(p(s0 + .2, d - .014, 1.2), p(s0 + .42, d - .014, 1.2), p(s0 + .62, d - .014, 1.84), p(s0 + .4, d - .014, 1.84), hexcol("#cfe0e5")); MD.quad(p(s0 + .25, .5, h - .01), p(s1 - .25, .5, h - .01), p(s1 - .25, .9, h - .01), p(s0 + .25, .9, h - .01), hexcol("#fffbe8"))


def hut(G, A, sg):
    """장애인 화장실(제물량로232번길 48): 비바람에 바랜 회색 나무 판벽, 쇠 기둥, 문 둘과 골진 셔터, 유리띠 지붕 (사진 035)."""
    T, D = Mesh(), Mesh(); L, W = HUT_L, HUT_D; yH = float(A.Y(*(HUT_C - _v * (W / 2 + .35)))[0]); wd = [hexcol(c) for c in ("#acafb1", "#a3a5a6", "#b4b5b3", "#9b9c9b", "#aaa79f")]; post, door, dk = hexcol("#7b8285"), hexcol("#5a4838"), hexcol("#5f666a"); rq = np.random.default_rng(48)
    T.box((0, -.9, 0), (L + .16, .98, W + .16), hexcol("#8f8c85"), top=hexcol("#a5a29a")); T.box((0, .05, 0), (L - .06, 2.75, W - .06), wd[0])
    for k in range(18):                                                                                # 가로 판벽: 판마다 조금씩 다른 빛깔, 아래는 물때로 더 짙어요
        y = .1 + k * .15; c = wd[int(rq.integers(5))]; c = shade(c, .16) if k < 2 else c
        for x, z, sx, sz in ((L / 2 - .02, 0, .03, W - .1), (-L / 2 + .02, 0, .03, W - .1), (0, W / 2 - .02, L - .1, .03)): D.box((x, y, z), (sx, .138, sz), c)
    for x in (-1, 1):
        for z in (-1, 1): T.box((x * (L / 2 - .02), -.05, z * (W / 2 - .02)), (.17, 2.92, .17), post)
    T.box((0, 2.82, 0), (L + .62, .24, W + .7), dk, top=hexcol("#8a9194")); D.box((0, 2.8, 0), (L + .5, .03, W + .58), hexcol("#c9c5ba"))
    T.box((.12, 3.06, .1), (L - .7, .56, W - 1.0), hexcol("#2b2b2d")); T.box((.12, 3.62, .1), (L - .1, .15, W - .4), post, top=hexcol("#5390af"))
    for k in range(6): D.box((-L / 2 + .65 + k * .62, 3.06, .1), (.045, .56, W - .97), post)
    for k in range(4): D.box((.12, 3.06, -W / 2 + .75 + k * .72), (L - .67, .56, .045), post)
    zf = -W / 2                                                                                       # 길 쪽 앞면: 문 - 셔터 - 문
    T.box((0, .05, zf + .02), (L - .2, 2.4, .05), shade(post, .1))
    for k in range(34): D.box((0, .1 + k * .066, zf - .012), (1.62, .034, .035), hexcol("#a08a6c") if k % 2 else hexcol("#927d60"))
    for s in (-1, 1):
        x = s * 1.36; D.box((x, .08, zf - .02), (.86, 2.12, .05), door); D.box((x, .16, zf - .05), (.7, 1.9, .012), tint(door, .1)); D.box((x - s * .3, .95, zf - .09), (.035, .42, .05), hexcol("#c9cdcd")); D.box((x, 1.62, zf - .06), (.26, .26, .012), hexcol("#3568b0"))
        for u in (-.84, .84): D.box((x + u * .53, .05, zf - .03), (.06, 2.2, .07), post)
        D.box((x, 1.7, zf - .07), (.05, .05, .006), hexcol("#f2f2ee")); D.box((x - .01, 1.655, zf - .07), (.03, .05, .006), hexcol("#f2f2ee"))
    for k in range(3): D.box((0, 2.36 + .015 * k, zf - .26 - k * .22), (L - .1, .035, .24), (hexcol("#c2c6c5"), hexcol("#b6bbba"), hexcol("#d0d3d1"))[k])     # 얇은 차양과 받침
    for x in (-1.8, -.6, .6, 1.8): D.beam((x, 2.32, zf), (x, 2.36, zf - .78), .04, .07, hexcol("#8f9698"))
    D.box((0, .0, zf - .55), (L + .1, .05, 1.0), hexcol("#b9b5aa"))
    x = L / 2; T.box((x, 1.22, -.35), (.07, .95, 1.05), hexcol("#1d1f21")); D.box((x + .04, 1.3, -.58), (.012, .79, .46), hexcol("#6f8790")); D.box((x + .04, 1.3, -.12), (.012, .79, .42), hexcol("#51666e")); D.box((x + .045, 1.22, -.35), (.02, .95, .04), hexcol("#2c2f31"))     # 동쪽 벽의 검은 창
    place(G["m"], T, HUT_C[0], yH, HUT_C[1], math.atan2(-_u[1], _u[0])); place(G["MD"], D, HUT_C[0], yH, HUT_C[1], math.atan2(-_u[1], _u[0])); E = lambda z, d=.06: HUT_C + _u * (L / 2 + d) + _v * z
    sg(E(-1.28), _u, yH + 2.02, .52, .42, "48", "#23408e", "#ffffff", s="제물량로232번길"); sg(E(-1.1), _u, yH + .98, .95, .62, "장애인 전용 화장실", "#eeeee8", "#2a3a7c"); sg(HUT_C + _u * (L / 2 - .2) - _v * .0 + _v * .1, _u, yH + 3.34, 1.1, .36, "TOILET", "#2b2b2d", "#dfe3de"); sg(HUT_C - _v * (W / 2 + .74) , -_v, yH + 2.52, .95, .22, "장애인 화장실", "#dfe3e6", "#24457e")
    q = wc(WC_TOP - 2.1, WC_W[1] + 1.15); o = -WC_T * .35 - WC_F * 0 + np.array([.94, -.1]) * .9; o = o / np.hypot(*o); G["m"].box((q[0], yH - .5, q[1]), (.07, 2.5, .07), hexcol("#93a493")); G["MD"].box((q[0] + o[0] * .04, yH + 1.2, q[1] + o[1] * .04), (1.12, .8, .05), hexcol("#f2eef2"), yaw=f_yaw(o)); sg(q + o * .075, o, yH + 1.6, 1.08, .76, "← 화장실", "#f2eef2", "#7a5aa8", s="TOILET")
    for a in np.arange(-L / 2 + .2, L / 2 + .3, .8): q = HUT_C + _u * a + _v * (W / 2 + .75); G["bush"]("hedge", q[0], q[1], float(G["H1"](*q)), .62, 1.1, yaw=-math.atan2(_u[1], _u[0]))
    for z in np.arange(.3, W / 2 + .5, .75): q = E(z, .7); G["bush"]("hedge", q[0], q[1], float(G["H1"](*q)), .55, 1.2, yaw=-math.atan2(_v[1], _v[0]))
    PLAZA_.FENCES.append([float(HUT_C[0]), float(HUT_C[1]), 1.6, yH - .5, yH + 3.0])


# ───────────────────────── 동쪽 벽돌 길의 남쪽 축대 ─────────────────────────
def garden_wall(G, A):
    """광장 동쪽 벽돌 길과 동상 마당 비탈 사이: 벚꽃길 북쪽과 같은 엇결 돌 축대. 높이는 뒤 비탈이 가파른 만큼이에요."""
    Q, ys = G["CORR"][1][:2]; T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    at = lambda s, d: np.array([np.interp(s, S_, Q[:, 0] + N[:, 0] * d), np.interp(s, S_, Q[:, 1] + N[:, 1] * d)]); g = np.arange(24, 118, 1.2); up = np.array([float(G["H"](*at(s, 7.6))[0]) - float(np.interp(s, S_, ys)) for s in g])
    h = np.clip((up - .9) * .42, 0, 1.45); h = np.convolve(np.pad(h, 4, mode="edge"), np.ones(9) / 9, "valid"); n_ = 0
    for k, (a, b) in enumerate(zip(g, g[1:])):
        hk = (h[k] + h[k + 1]) / 2; p, q = at(a, 3.43), at(b, 3.43); o = at(a, 4.4) - at(a, 3.4); o /= np.hypot(*o); poly = Polygon([p, q, q + o * .45, p + o * .45])
        if hk < .32 or A.S.distance(poly) < .03 or A.feet.distance(poly) < .1 or A.nearU.distance(poly) < .1: continue
        y0, y1 = float(A.Y(*at(a, 3.1))[0]), float(A.Y(*at(b, 3.1))[0]); G["PARKS_"].lattice_wall(G, p, q, y0 + h[k] - hk, y1 + h[k + 1] - hk, hk, o); SOLIDS.append((poly, lambda x, z, y=(y0 + y1) / 2 + hk - .07: y)); n_ += 1
        for c in (p, q, (p + q) / 2 + o * .5): i, j = int(c[0] - G["OX0"]), int(c[1] - G["OZ0"]); G["OCC"][j:j + 1, i:i + 1] = True
    G["PARKS_"].wall_ends(G); print("garden wall", n_, "max", round(float(h.max()), 2))


# ───────────────────────── 가파른 비탈 밑의 바위 축대 ─────────────────────────
BOULDERS = []
def stone(v): return np.array([v, v * .934, v * .747])                                                  # 자연석 색: walk-3d.js 가 이 빛깔비(초록 .86, 파랑 .52)를 보고 바위 결을 입혀요
ROCKS = [stone(v) for v in (.56, .50, .61, .53)]
def rock(m, c, r, yaw, col, rng):
    """각지고 넓적한 자연석: 고리마다 삐뚤게 깎고, 윗면은 평평하게, 면마다 밝기를 조금씩 달리해요."""
    n = int(rng.integers(6, 9)); co, si = math.cos(yaw), math.sin(yaw); ph = rng.uniform(0, 6.28); R = []
    for h, w in ((-.9, .82), (-.15, 1.0), (.45, .9), (.86, .6)):
        k = np.arange(n) / n * 2 * math.pi + ph + rng.uniform(-.12, .12, n); f = w * rng.uniform(.84, 1.13, n); x, z = np.cos(k) * f * r[0], np.sin(k) * f * r[2]; y = h * r[1] * (1 + rng.uniform(-.1, .1, n)) + x * ROCK_TILT * rng.uniform(.4, 1); R.append(np.c_[c[0] + co * x + si * z, c[1] + y, c[2] - si * x + co * z])
    tint_ = lambda: shade(col, float(rng.uniform(-.09, .13)))
    for a, b in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; m.quad(tuple(a[j]), tuple(a[i]), tuple(b[i]), tuple(b[j]), tint_())
    t = R[-1].mean(0) + [0, r[1] * .07, 0]
    for i in range(n): m.tri(tuple(R[-1][(i + 1) % n]), tuple(R[-1][i]), tuple(t), tint_())
ROCK_TILT = .12


def boulders(G, A):
    """산책길 바로 옆이 가파르게 솟은 곳에는 매끈한 흙벽 대신 큰 바위를 두 단으로 쌓아요 (기념탑 둘레의 바위 화단처럼)."""
    m, H1, r_ = G["m"], G["H1"], np.random.default_rng(61); st = ROCKS; busy = unary_union([A.S, A.feet, A.nearU, *[p for p, _ in SOLIDS]]); shapely.prepare(busy); n_, put = 0, []
    for Q, hw in [(t["Q"], t["hw"]) for t in A.thin] + [(G["CORR"][2][0], 2.15)]:
        Q = np.asarray(Q, float); T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        for s in np.arange(.8, S_[-1] - .6, 1.08):
            c = np.array([np.interp(s, S_, Q[:, 0]), np.interp(s, S_, Q[:, 1])]); t = np.array([np.interp(s, S_, T[:, 0]), np.interp(s, S_, T[:, 1])]); t /= np.hypot(*t) + 1e-9; y = float(np.ravel(A.H(*c))[0]) + .15
            for sd in (-1, 1):
                o = np.array([-t[1], t[0]]) * sd; up = float(H1(*(c + o * (hw + 3.4)))) - y
                if up < 2.1: continue
                for tier in range(1 + (up > 2.6)):
                    q = c + o * (hw + .86 + tier * .8 + r_.uniform(-.08, .14)) + t * (r_.uniform(-.14, .14) + tier * .4); rr = np.array([r_.uniform(.56, .86), r_.uniform(.42, .62), r_.uniform(.44, .6)])
                    if busy.distance(Point(q)) < .5 or G["PLAZOCC"][int(q[1] - G["OZ0"]), int(q[0] - G["OX0"])] and busy.distance(Point(q)) < .9 or any(math.hypot(q[0] - a, q[1] - b) < .7 for a, b in put[-12:]): continue
                    near_ = busy.distance(Point(q)); q = q + o * max(0., rr[2] + KERB_W + .12 - near_)                  # 경계석을 덮지 않게 물려 놓아요
                    put.append(q); rock(m, (float(q[0]), float(H1(*(q - o * .25))) + rr[1] * .12, float(q[1])), rr, math.atan2(-t[1], t[0]) + r_.uniform(-.3, .3), st[int(r_.integers(4))], r_); n_ += 1
    global BOULDERS
    BOULDERS = [tuple(q) for q in put]; print("boulder terraces", n_)


def surf(M, box_, up=.5):
    """이미 만든 면의 윗높이를 재는 자: surf(m, (x0, z0, x1, z1))(x, z) → 가장 높은 면의 높이(없으면 None)."""
    P = np.asarray(M.p, float); I = np.asarray(M.i).reshape(-1, 3); q = P[I]; k = (q[:, :, 0].max(1) > box_[0]) & (q[:, :, 0].min(1) < box_[2]) & (q[:, :, 2].max(1) > box_[1]) & (q[:, :, 2].min(1) < box_[3]); q = q[k]
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); L = np.linalg.norm(n, axis=1); q = q[(np.abs(n[:, 1]) > up * L) & (L > 1e-6)]; T = shapely.STRtree(shapely.polygons(q[:, [0, 1, 2, 0]][..., [0, 2]]))
    def at(x, z):
        r = None
        for t in T.query(Point(x, z), predicate="intersects"):
            a, b, c = q[t]; D = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(D) > 1e-9: u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / D; v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / D; y = u * a[1] + v * b[1] + (1 - u - v) * c[1]; r = y if r is None else max(r, y)
        return r
    return at


def low_wall(m, MD, pts, y, h=.5, w=.42, step=1.1, deep=.9):
    """비탈을 따라 매끈하게 이어지는 낮은 돌담: 네모돌 면과 앞으로 조금 나온 갓돌. y(x, z) = 발치 높이, 담은 pts 의 진행 방향 왼쪽으로 두꺼워져요(앞면 = pts)."""
    P = np.asarray(pts, float); S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g = np.linspace(0, S[-1], max(2, int(round(S[-1] / step)) + 1)); Q = np.c_[np.interp(g, S, P[:, 0]), np.interp(g, S, P[:, 1])]
    T = np.gradient(Q, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; Y = np.array([y(*q) for q in Q]); Y = np.convolve(np.r_[Y[0], Y[0], Y, Y[-1], Y[-1]], [.12, .22, .32, .22, .12], "valid"); wall, cap = cut_stone(.665), cut_stone(.77); B = Q + N * w
    for i in range(len(Q) - 1):
        a, b, c, d, ya, yb = Q[i], Q[i + 1], B[i + 1], B[i], Y[i], Y[i + 1]
        m.quad(V(a, ya - deep), V(b, yb - deep), V(b, yb + h), V(a, ya + h), wall); m.quad(V(c, yb - deep), V(d, ya - deep), V(d, ya + h), V(c, yb + h), wall); m.quad(V(a, ya + h), V(b, yb + h), V(c, yb + h), V(d, ya + h), cap)
        ao, bo, co, do = a - N[i] * .05, b - N[i + 1] * .05, c + N[i + 1] * .05, d + N[i] * .05; v = lambda q, e, t: V(q, e + h + t)
        m.quad(v(ao, ya, .09), v(bo, yb, .09), v(co, yb, .09), v(do, ya, .09), cap); m.quad(v(ao, ya, -.01), v(bo, yb, -.01), v(bo, yb, .09), v(ao, ya, .09), cap); m.quad(v(co, yb, -.01), v(do, ya, -.01), v(do, ya, .09), v(co, yb, .09), cap)
        if i: MD.quad(v(ao - N[i] * .002 - T[i] * .006, ya, 0.), v(ao - N[i] * .002 + T[i] * .006, ya, 0.), v(ao - N[i] * .002 + T[i] * .006, ya, .09), v(ao - N[i] * .002 - T[i] * .006, ya, .09), shade(cap, .35)); MD.quad(v(ao - T[i] * .006, ya, .0915), v(ao + T[i] * .006, ya, .0915), v(do + T[i] * .006, ya, .0915), v(do - T[i] * .006, ya, .0915), shade(cap, .3))      # 갓돌 이음
    for i, k in ((0, -1), (len(Q) - 1, 1)):                                                           # 양 끝은 조금 높은 네모 기둥으로 맺어요
        c = (Q[i] + B[i]) / 2; m.box((c[0], Y[i] - deep, c[1]), (.58, deep + h + .16, .58), wall, yaw=f_yaw(N[i])); m.box((c[0], Y[i] + h + .16, c[1]), (.7, .1, .7), cap, yaw=f_yaw(N[i]))
    return Q, B, N, Y


def dead_end(G, A):
    """장면 북쪽 끝에서 끝나는 벽돌 길과 숲길 계단: 길 끝 돌띠, 두 어귀를 잇는 마당 뒤로 화강석 낮은 담과 산울타리, 그 너머 나무로 맺어요."""
    m, MD, H1 = G["m"], G["MD"], G["H1"]; rq = np.random.default_rng(312); top = surf(m, (300, -162, 326, -148))
    E0, E1 = np.array([306.5, -158.72]), np.array([307.56, -152.86]); t = (E1 - E0) / np.hypot(*(E1 - E0)); o = np.array([-t[1], t[0]]); o = o if o[0] > 0 else -o; gr = np.linspace(0, np.hypot(*(E1 - E0)), 15); cap = cut_stone(.775)      # 벽돌 길이 끝나는 자리의 돌띠
    R = [(E0 + t * g_ - o * .34, E0 + t * g_ + o * .16) for g_ in gr]; Y = np.array([max(v for v in (top(*a_), top(*b_), top(*((a_ + b_) / 2)), float(H1(*b_)) + .12) if v is not None and v < float(H1(*b_)) + .6) + .016 for a_, b_ in R]); Y = np.maximum(Y, np.interp(gr, gr, np.convolve(np.r_[Y[0], Y, Y[-1]], [.25, .5, .25], "valid")))
    for (a0, b0), (a1, b1), y0, y1 in zip(R, R[1:], Y, Y[1:]): m.quad(V(a0, y0), V(b0, y0), V(b1, y1), V(a1, y1), cap); m.quad(V(a0, y0 - .3), V(a1, y1 - .3), V(a1, y1), V(a0, y0), cap); m.quad(V(b0, y0 - .5), V(b1, y1 - .5), V(b1, y1), V(b0, y0), cap)
    for (a0, b0), y0 in ((R[0], Y[0]), (R[-1], Y[-1])): m.quad(V(a0, y0 - .5), V(b0, y0 - .5), V(b0, y0), V(a0, y0), cap)
    c = E1 + t * .2 + o * .1; y = float(Y[-1]); m.box((c[0], y - .6, c[1]), (.46, 1.12, .46), cut_stone(.665), yaw=f_yaw(o)); m.box((c[0], y + .52, c[1]), (.56, .09, .56), cut_stone(.77), yaw=f_yaw(o))      # 어귀 모서리 돌기둥
    foot = lambda x, z: max(float(H1(x, z)), float(A.Y(x, z)[0]) if A.S.distance(Point(x, z)) < .8 else -99.)
    Q, B, N, Yw = low_wall(m, MD, [(306.2, -159.15), (310.5, -158.45), (314.6, -158.05), (318, -158.1), (321.9, -158.35)], foot)
    for a_, b_ in zip(np.linspace(0, len(Q) - 1, 22), range(22)): i = min(int(a_), len(Q) - 2); f = a_ - i; q = (B[i] + (B[i + 1] - B[i]) * f) + N[i] * .42; G["bush"]("hedge", q[0], q[1], float(np.interp(a_, range(len(Yw)), Yw)) - .12, .78, 1.5, yaw=-math.atan2(Q[i + 1][1] - Q[i][1], Q[i + 1][0] - Q[i][0]))
    for k, a_ in enumerate(np.linspace(.04, .98, 6)): i = int(a_ * (len(Q) - 1)); q = B[i] + N[i] * (1.5 + (k % 2) * .3); G["plant"](("zelkova", "pine", "maple")[k % 3], q[0], q[1], float(H1(*q)) - .1, 7.6 + 1.6 * rq.random())
    for e, d, hw in (((225.4, -154.9), (-.1, -1.), 3.0), ((236.4, -155.4), (0., -1.), 2.0), ((554.6, 83.1), (1., .0), 3.0)):      # 장면 끝에서 끊기는 마을 길: 차 막이 말뚝, 낮은 담, 산울타리로 맺어요
        r = min((r_ for r_ in G["ROADS"]), key=lambda r_: min(np.hypot(*(r_["P"][0] - e)), np.hypot(*(r_["P"][-1] - e)))); P = r["P"] if np.hypot(*(r["P"][-1] - e)) < np.hypot(*(r["P"][0] - e)) else r["P"][::-1]
        e = P[-1]; d = (P[-1] - P[-2]) / np.hypot(*(P[-1] - P[-2])); T_ = np.array([-d[1], d[0]]); e = e - d * .5; fy = lambda x, z: float(H1(x, z)) + .1
        q_, b_, n_, y_ = low_wall(m, MD, [e - T_ * (hw + .75), e, e + T_ * (hw + .75)], fy)
        for u in np.arange(-hw - .3, hw + .31, .78): c = e + d * .98 + T_ * u; G["bush"]("hedge", c[0], c[1], float(np.interp(u, np.linspace(-hw - .75, hw + .75, len(y_)), y_)) - .12, .78, 1.5, yaw=-math.atan2(T_[1], T_[0]))
        for u in np.linspace(-hw + .6, hw - .6, 4 if hw > 2.5 else 3): c = e - d * 1.1 + T_ * u; y = fy(*c); lathe(m, c[0], c[1], [(.13, y - .3), (.13, y + .68), (.16, y + .74), (.05, y + .87)], GRAN, seg=10)
        for u in (-hw * .62, hw * .62): c = e + d * 2.3 + T_ * u; G["plant"]("zelkova", c[0], c[1], float(H1(*c)) - .1, 7.4 + rq.random())
        PLAZA_.FENCES.append([float(q_[0][0]), float(q_[0][1]), float(q_[-1][0]), float(q_[-1][1]), float(y_.min()) - .5, float(y_.max()) + 1.7])
    PLAZA_.FENCES += [[float(p_[0]), float(p_[1]), float(q_[0]), float(q_[1]), float(min(y0, y1)) - .5, float(max(y0, y1)) + 1.7] for p_, q_, y0, y1 in zip(Q[::2], Q[2::2], Yw[::2], Yw[2::2])]


# ───────────────────────── 북쪽으로 내려가는 자유공원로 ─────────────────────────
def roadside(G, A):
    garden_wall(G, A); red_roofs(G, A); dead_end(G, A); m, MD, H1, bush = G["m"], G["MD"], G["H1"], G["bush"]; T = np.gradient(ROAD, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]                              # N: 진행 방향의 오른쪽(동쪽) … side > 0
    sgn = np.sign(T[:, 0] * N[:, 1] - T[:, 1] * N[:, 0]); N = N * sgn[:, None]; S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(ROAD, axis=0).T))]; at = lambda s, d: np.array([np.interp(s, S_, ROAD[:, 0] + N[:, 0] * d), np.interp(s, S_, ROAD[:, 1] + N[:, 1] * d)])
    zs = lambda z: float(S_[np.argmin(np.abs(ROAD[:, 1] - z) + 1e3 * (ROAD[:, 0] > 415))]); end = float(S_[-1]); rq = np.random.default_rng(88); wall, cap = cut_stone(.665), cut_stone(.77)
    free = lambda q, r=.3: float(A.feet.distance(Point(q))) > r + .1 and float(shapely.distance(Point(q), A.S)) > r
    yE = lambda s, d: float(A.Y(*at(s, d))[0]); st_ = ROCKS; rows = []
    # 서쪽: 네모돌 축대(60 cm) + 갓돌, 그 위로 바위와 관목, 나무 비탈 (거리뷰 2025-07)
    g = np.arange(zs(-13.2), end - 1.2, 1.5)
    for a, b in zip(g, g[1:]):
        p, q = at(a, -5.44), at(b, -5.44); o = (at(a, -6.5) - at(a, -5.5)); ok = free((p + q) / 2 + o * .2, .02) and free(p + o * .2, .02) and free(q + o * .2, .02)
        rows.append((a, b, ok))
        if not ok: continue
        SOLIDS.append((Polygon([at(a, -5.42), at(b, -5.42), at(b, -5.86), at(a, -5.86)]), lambda x, z, a=a, b=b: (yE(a, -5.2) + yE(b, -5.2)) / 2 + .5))
        t = (q - p) / np.hypot(*(q - p)); ya, yb = yE(a, -5.2), yE(b, -5.2); h = .62; o = o / np.hypot(*o); pb, qb = p + o * .42, q + o * .42
        m.quad(V(p, ya - .5), V(q, yb - .5), V(q, yb + h), V(p, ya + h), wall); m.quad(V(p, ya + h), V(q, yb + h), V(qb, yb + h), V(pb, ya + h), cap); m.quad(V(pb, ya - .5), V(qb, yb - .5), V(qb, yb + h), V(pb, ya + h), shade(wall, .1)); MD.beam(V(p + o * .2, ya + h + .03), V(q + o * .2, yb + h + .03), .5, .1, cap)
    for k, (a, b, ok) in enumerate(rows):                                                              # 축대가 끊기는 자리(길이 들어오는 어귀)는 끝기둥으로 마무리
        if not ok: continue
        for e_, nb in ((a, rows[k - 1][2] if k else False), (b, rows[k + 1][2] if k + 1 < len(rows) else False)):
            if not nb: o = at(e_, -6.5) - at(e_, -5.5); q = at(e_, -5.72); y = yE(e_, -5.2); m.box((q[0], y - .5, q[1]), (.56, 1.3, .56), wall, yaw=f_yaw(o), top=cap); e2_ = e_ + (.95 if e_ == a else -.95); q2_ = at(e2_, -5.60); m.box((q[0], y - .5, q[1]), (.68, .76, .68), wall, yaw=f_yaw(o), top=cap); m.box((q2_[0], yE(e2_, -5.2) - .5, q2_[1]), (1.5, .74, .44), wall, yaw=f_yaw(o), top=cap); MD.box((q[0], y + .78, q[1]), (.66, .08, .66), cap, yaw=f_yaw(o))
    for k, (a, b, ok) in enumerate(rows):
        if not ok: continue
        for j in range(2):
            s = a + (j + rq.uniform(.2, .8)) * .75; d = 6.35 + rq.uniform(-.1, .25); q = at(s, -d); h = rq.uniform(.34, .62); rr = (rq.uniform(.4, .66), h, rq.uniform(.32, .48)); rock(m, V(q, yE(s, -5.2) + .46 + h * .12), rr, rq.uniform(0, 3), st_[int(rq.integers(4))], rq)
        s = a + .7; d = 7.35 + rq.uniform(-.2, .5); q = at(s, -d); free(q, .8) and bush("hedge" if k % 5 == 0 else "bed", q[0], q[1], max(H1(*q), yE(s, -5.2) + .3) - .05, rq.uniform(.7, 1.0), rq.uniform(.75, 1.0), None)
    for k, s in enumerate(np.arange(zs(-17), end - 3, 5.6)):                                          # 길 위로 가지를 드리운 큰 나무들: 여름이면 나무 굴이 돼요 (거리뷰)
        for d in ((-8.0, 7.6) if k % 2 else (-9.6, 6.7)):
            q = at(s + rq.uniform(-.8, .8), d + rq.uniform(-.4, .4))
            if free(q, 1.6) and not G["BOCC"][int(q[1] - G["OZ0"]) - 1:int(q[1] - G["OZ0"]) + 2, int(q[0] - G["OX0"]) - 1:int(q[0] - G["OX0"]) + 2].any(): G["plant"]("zelkova" if k % 3 else "plane", q[0], q[1], float(H1(*q)) - .1, 13.2 + 2.2 * rq.random())
    # 축대 위 길등: 가는 기둥에서 길 쪽으로 팔을 뻗은 등 (밤 산책길이 캄캄하지 않게)
    si = hexcol("#4a5056")
    for s in np.arange(zs(-20), end - 6, 17.5):
        s = min((s + d_ for d_ in (0, 1.5, -1.5, 3, -3, 4.5, -4.5)), key=lambda v: (not free(at(v, -6.0), .5), abs(v - s))); q = at(s, -6.04)
        if not free(q, .4): continue
        y = yE(s, -5.2); o = at(s, -4) - at(s, -5); o = o / np.hypot(*o); lathe(m, q[0], q[1], [(.13, y + .2), (.13, y + .98), (.075, y + 1.1), (.05, y + 5.7)], si, seg=10)
        arm = [V(q, y + 5.6), V(q + o * .25, y + 6.0), V(q + o * .8, y + 6.2), V(q + o * 1.7, y + 6.24)]
        for a_, b_ in zip(arm, arm[1:]): MD.beam(a_, b_, .06, .06, si)
        hd = q + o * 1.95; MD.box((hd[0], y + 6.24, hd[1]), (.3, .1, .72), si, yaw=f_yaw(o)); MD.box((hd[0], y + 6.175, hd[1]), (.24, .04, .6), hexcol("#f6f1df"), yaw=f_yaw(o))
        G["GLOW"]["lamp"].append([round(float(hd[0]), 2), round(float(y + 6.1), 2), round(float(hd[1]), 2)])
    # 동쪽: 낮은 돌담 + 검은 쇠 울타리 (그 너머는 제물포고로 떨어지는 비탈)
    blk = hexcol("#23262a"); g = np.arange(zs(-11.5), end - .6, 2.0); prev = None; ends_ = []
    for a, b in zip(g, g[1:]):
        p, q = at(a, 4.84), at(b, 4.84); o = at(a, 5.9) - at(a, 4.9); o = o / np.hypot(*o)
        if not free((p + q) / 2 + o * .2, .02): prev = None; continue
        ya, yb = yE(a, 4.6), yE(b, 4.6); t = (q - p) / np.hypot(*(q - p)); pb, qb = p + o * .34, q + o * .34; h = .36; SOLIDS.append((Polygon([at(a, 4.82), at(b, 4.82), at(b, 5.17), at(a, 5.17)]), lambda x, z, y=(ya + yb) / 2: y + .05))
        m.quad(V(p, ya - .4), V(q, yb - .4), V(q, yb + h), V(p, ya + h), wall); m.quad(V(p, ya + h), V(q, yb + h), V(qb, yb + h), V(pb, ya + h), cap); m.quad(V(pb, ya - 1.5), V(qb, yb - 1.5), V(qb, yb + h), V(pb, ya + h), shade(wall, .12)); MD.beam(V(p + o * .17, ya + h + .03), V(q + o * .17, yb + h + .03), .42, .08, cap); m.quad(V(pb, ya - 1.5), V(p, ya - 1.5), V(p, ya + h), V(pb, ya + h), wall); m.quad(V(q, yb - 1.5), V(qb, yb - 1.5), V(qb, yb + h), V(q, yb + h), wall)
        c0, c1 = p + o * .17, q + o * .17; y0, y1 = ya + h + .06, yb + h + .06; m.box((c0[0], y0 - .06, c0[1]), (.06, 1.16, .06), blk, yaw=f_yaw(o)); sphere(MD, c0[0], y0 + 1.14, c0[1], .05, blk, seg=6, rings=4)
        for h_ in (.98, .84, .12): (m if h_ > .9 else MD).beam(V(c0, y0 + h_), V(c1, y1 + h_), .035, .035, blk)
        for k in range(1, 13): u = k / 13; c = c0 + (c1 - c0) * u; y = y0 + (y1 - y0) * u; MD.quad(V(c - t * .011, y + .05), V(c + t * .011, y + .05), V(c + t * .011, y + 1.06), V(c - t * .011, y + 1.06), blk)
        PLAZA_.FENCES.append([float(c0[0]), float(c0[1]), float(c1[0]), float(c1[1]), min(ya, yb) - .2, max(y0, y1) + 1.0]); ends_.append((c0, c1, y0, y1, o))
    for c0, c1, y0, y1, o in ends_:                                                                     # 울타리가 시작하고 끝나는 자리: 네모 돌기둥
        for c, y, other in ((c0, y0, 1), (c1, y1, 0)):
            if all(np.hypot(*(c - e_[other])) > .12 for e_ in ends_): m.box((c[0], y - 1.2, c[1]), (.46, 2.42, .46), cut_stone(.665), yaw=f_yaw(o), top=cut_stone(.77)); MD.box((c[0], y + 1.22, c[1]), (.56, .09, .56), cut_stone(.77), yaw=f_yaw(o))
    # 찻길 양옆 말뚝: 검은 몸에 흰 띠 둘
    def bollard(q, y, ya=0.0): MD.cyl((q[0], q[1]), .062, .058, y - .05, y + .86, blk, seg=8); MD.cyl((q[0], q[1]), .064, .05, y + .86, y + .9, shade(blk, .1), seg=8); MD.cyl((q[0], q[1]), .085, .075, y, y + .05, hexcol("#3a3d41"), seg=8); [MD.cyl((q[0], q[1]), .0655, .0655, y + h, y + h + .045, hexcol("#eceae4"), seg=8, cap=False) for h in (.68, .77)]
    zeb = zs(-146.5)
    for s in np.arange(zs(-12.5), end - 2, 2.7):
        for d in (-3.1, 3.1):
            q = at(s, d); abs(s - zeb) > 2.0 and bollard(q, yE(s, d))
    for q in ((403.15, 2.6), (402.85, 1.1), (403.05, -.5), (403.65, -2.1), (404.5, -3.6), (405.45, -5.1), (405.95, -6.8)): bollard(np.array(q), float(A.Y(*q)[0]))          # 광장 어귀 굽은 턱을 따라
    # 일방통행 표지, 갈색 길 안내판
    sign = lambda q, o, y, w, h, t, bg, fg, **k: G["SIGNS"].append(dict(dict(at=[float(q[0]), float(y), float(q[1])], yaw=f_yaw(o), w=w, h=h, t=t, bg=bg, fg=fg, edge=bg, atlas=True), **k)); grey = hexcol("#b4b9bb")
    q = np.array([404.75, -8.6]); y = float(A.Y(*q)[0]); o = np.array([.25, .97]); m.cyl((q[0], q[1]), .035, .035, y - .1, y + 2.95, grey, seg=8); b = q + o * .05; MD.box((b[0], y + 2.02, b[1]), (.64, .88, .03), hexcol("#1f5fae"), yaw=f_yaw(o)); t = np.array([o[1], -o[0]]); wh = hexcol("#f6f6f2"); P = lambda u, v: V(b + o * .02 + t * u, y + 2.58 + v); MD.quad(P(-.22, -.05), P(.06, -.05), P(.06, .05), P(-.22, .05), wh); MD.tri(P(.05, -.14), P(.24, 0), P(.05, .14), wh); sign(b + o * .022, o, y + 2.17, .58, .2, "일방통행", "#f6f6f2", "#1d2b4a")
    # 북쪽 끝(장면 끝): 차단 말뚝과 산울타리, 그 너머 나무
    e = at(end, 0); t = T[-1]
    for d in np.linspace(-2.4, 2.4, 4): q = e - t * .9 + N[-1] * d; lathe(m, q[0], q[1], [(.13, yE(end - .9, d) - .2), (.13, yE(end - .9, d) + .7), (.16, yE(end - .9, d) + .76), (.05, yE(end - .9, d) + .9)], GRAN, seg=10)
    for d in np.arange(-6.2, 6.3, .72): q = e + t * .75 + N[-1] * d; bush("hedge", q[0], q[1], float(H1(*q)), .75, 1.5, yaw=-math.atan2(N[-1][1], N[-1][0]))
    PLAZA_.FENCES.append([*map(float, e + t * .3 - N[-1] * 6), *map(float, e + t * .3 + N[-1] * 6), yE(end, 0) - .5, yE(end, 0) + 1.6])
    for d in (-5.2, -1.8, 1.8, 5.2): q = e + t * 2.7 + N[-1] * d; G["plant"]("zelkova", q[0], q[1], float(H1(*q)) - .1, 8.5)
    e = ROAD[int(np.argmin(np.abs(ROAD[:, 0] - 553.4) + 1e3 * (ROAD[:, 1] > 60)))]                       # 동쪽 끝
    for d in np.arange(-6.0, 6.1, .72): q = e + np.array([.9, .12]) + np.array([-.14, .99]) * d; bush("hedge", q[0], q[1], float(H1(*q)), .75, 1.5, yaw=math.pi / 2)
    for d in np.linspace(-2.4, 2.4, 4): q = e + np.array([-.7, 0.]) + np.array([-.14, .99]) * d; y = float(A.Y(*q)[0]); lathe(m, q[0], q[1], [(.13, y - .2), (.13, y + .7), (.16, y + .76), (.05, y + .9)], GRAN, seg=10)


def red_roofs(G, A):
    """북쪽 길가의 빨간 지붕 집 둘과 그 사이 둥근 지붕 어귀 (거리뷰 2025-07). 안쪽은 알 수 없어 겉모습만 지어요."""
    m, MD = G["m"], G["MD"]; y = 44.33 + .15; cream, base, tile, rid, fas, glass, fr = map(hexcol, ("#ead9ad", "#a98b74", "#c4625a", "#a94f49", "#efe7d4", "#3c5560", "#f2efe6")); rq = np.random.default_rng(31)
    for q in (RED_A, RED_B):
        a0, a1, b0, b1 = q; P = np.array(red_rect(*q).exterior.coords[:4]); c = P.mean(0); H_ = 2.9; O, oc = .75, []
        for p, r in zip(P, np.roll(P, -1, 0)):                                                         # 벽: 아래 벽돌 띠, 크림색 벽, 처마 밑 흰 띠
            L = float(np.hypot(*(r - p))); t = (r - p) / L; n = np.array([t[1], -t[0]]); n = n if n @ ((p + r) / 2 - c) > 0 else -n; w = lambda u, v, d=0.: V(p + t * u + n * d, y + v); fl = (lambda *k: k) if t[0] * n[1] - t[1] * n[0] > 0 else (lambda *k: k[::-1])
            m.quad(*fl(w(0, -.9), w(L, -.9), w(L, H_), w(0, H_)), cream); m.quad(*fl(w(0, -.9, .05), w(L, -.9, .05), w(L, .72, .05), w(0, .72, .05)), base); MD.quad(*fl(w(0, .72, .05), w(L, .72, .05), w(L, .72, 0), w(0, .72, 0)), tint(base, .3)); MD.beam(w(0, H_ - .14, .03), w(L, H_ - .14, .03), .08, .26, fas)
            for k in range(1, 5): MD.quad(*fl(w(0, .72 * k / 5 - .006, .054), w(L, .72 * k / 5 - .006, .054), w(L, .72 * k / 5 + .006, .054), w(0, .72 * k / 5 + .006, .054)), shade(base, .22))
            k_ = max(1, int(round((L - 1.0) / 1.9)))
            for k in range(k_):
                u = L * (k + .5) / k_; W, y0, y1 = .62, 1.08, 2.3
                if q is RED_A and n @ RED_N < -.9 and k == k_ // 2:                                     # 길 쪽 문
                    m.quad(*fl(w(u - .5, .02, .06), w(u + .5, .02, .06), w(u + .5, 2.2, .06), w(u - .5, 2.2, .06)), hexcol("#6b7f86")); [MD.beam(w(u + s * .52, .0, .07), w(u + s * .52, 2.24, .07), .08, .08, fr) for s in (-1, 1)]; MD.beam(w(u - .56, 2.24, .07), w(u + .56, 2.24, .07), .08, .09, fr); MD.quad(*fl(w(u - .4, 1.0, .07), w(u + .4, 1.0, .07), w(u + .4, 2.05, .07), w(u - .4, 2.05, .07)), glass); MD.beam(w(u + .36, .95, .1), w(u + .36, 1.2, .1), .03, .03, fas); MD.beam(w(u - .9, 2.42, .45), w(u + .9, 2.42, .45), .06, .9, tile); continue
                m.quad(*fl(w(u - W, y0, .012), w(u + W, y0, .012), w(u + W, y1, .012), w(u - W, y1, .012)), glass)
                for s in (-1, 1): MD.beam(w(u + s * W, y0, .035), w(u + s * W, y1, .035), .08, .07, fr)
                for v in (y0, y1): MD.beam(w(u - W - .04, v, .035), w(u + W + .04, v, .035), .07, .08, fr)
                MD.beam(w(u, y0, .03), w(u, y1, .03), .04, .05, fr); MD.beam(w(u - W - .1, y0 - .07, .08), w(u + W + .1, y0 - .07, .08), .2, .06, tint(base, .35))
                for g in range(1, 6): MD.beam(w(u - W + 2 * W * g / 6, y0, .055), w(u - W + 2 * W * g / 6, y1, .055), .018, .02, hexcol("#d8d3c6"))   # 흰 창살
        # 모임지붕: 기와 줄을 켜켜이 얹고 마루를 눌러요
        A0, A1, B0, B1 = a0 - O, a1 + O, b0 - O, b1 + O; la, lb = A1 - A0, B1 - B0; hw = min(la, lb) / 2; R = hw * .5; W_ = lambda a, b, h: V(RED_C + RED_T * a + RED_N * b, y + H_ + h); rows = 11
        m.quad(W_(A0, B0, -.02), W_(A1, B0, -.02), W_(A1, B1, -.02), W_(A0, B1, -.02), shade(fas, .12)); rect = lambda f: (A0 + hw * f, A1 - hw * f, B0 + hw * f, B1 - hw * f)
        for k in range(rows):
            f0, f1 = k / rows, (k + 1) / rows; u0, u1, v0, v1 = rect(f0); s0, s1, w0, w1 = rect(f1); h0, h1 = R * f0 + .1, R * f1 + .045
            for (p, q_), (r, s) in zip((((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))), (((s1, w0), (s0, w0)), ((s1, w1), (s1, w0)), ((s0, w1), (s1, w1)), ((s0, w0), (s0, w1)))):
                c_ = mix(tile, rid, float(rq.uniform(0, .45))); f = [W_(*p, h0), W_(*q_, h0), W_(*r, h1), W_(*s, h1)]; nrm = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); f = f if nrm[1] > 0 else f[::-1]; m.quad(*f, c_)
                lip = [W_(*p, h0 - (.1 if k == 0 else .055)), W_(*q_, h0 - (.1 if k == 0 else .055)), W_(*q_, h0), W_(*p, h0)]; cc = np.mean(lip, 0) - W_((A0 + A1) / 2, (B0 + B1) / 2, 0); nl = np.cross(np.subtract(lip[1], lip[0]), np.subtract(lip[3], lip[0])); MD.quad(*(lip if nl @ cc > 0 else lip[::-1]), fas if k == 0 else shade(tile, .28))
        e0, e1, e2, e3 = rect(1.0); ends = [W_(e0, e2, R + .1), W_(e1, e3, R + .1)]; MD.beam(ends[0], ends[1], .24, .16, rid); cor = [(A0, B0), (A1, B0), (A1, B1), (A0, B1)]
        for a, b in cor: MD.beam(W_(a, b, .16), min(ends, key=lambda e: float(np.linalg.norm(np.array(e) - np.array(W_(a, b, 0))))), .2, .13, rid)
        PLAZA_.FENCES.append([*map(float, (P[0] + P[3]) / 2), *map(float, (P[1] + P[2]) / 2), y - .4, y + 2.0])
    # 두 집 사이: 청록빛 둥근 지붕을 얹은 짧은 어귀
    a0, a1, b = RED_A[1] - .1, RED_B[0] + .1, -1.0; teal = hexcol("#5d9a92"); W_ = lambda a, b, h: V(RED_C + RED_T * a + RED_N * b, y + h); an = np.linspace(0, math.pi, 13); am, ar = (a0 + a1) / 2, (a1 - a0) / 2 + .12
    for u, v in zip(an, an[1:]):
        f = [W_(am - ar * math.cos(u), b - .9, 2.5 + .95 * math.sin(u)), W_(am - ar * math.cos(v), b - .9, 2.5 + .95 * math.sin(v)), W_(am - ar * math.cos(v), b + 2.6, 2.5 + .95 * math.sin(v)), W_(am - ar * math.cos(u), b + 2.6, 2.5 + .95 * math.sin(u))]; m.quad(*f, teal); m.quad(*f[::-1], shade(teal, .25)); MD.beam(f[0], f[1], .07, .07, hexcol("#dfe5e2"))
    m.quad(W_(a0, b + 1.6, -.3), W_(a1, b + 1.6, -.3), W_(a1, b + 1.6, 2.6), W_(a0, b + 1.6, 2.6), shade(cream, .18)); m.quad(W_(a1, b + 1.6, -.3), W_(a0, b + 1.6, -.3), W_(a0, b + 1.6, 2.6), W_(a1, b + 1.6, 2.6), shade(cream, .18)); MD.quad(W_(am - .5, b + 1.55, 0), W_(am + .5, b + 1.55, 0), W_(am + .5, b + 1.55, 2.15), W_(am - .5, b + 1.55, 2.15), glass); MD.quad(W_(am + .5, b + 1.55, 0), W_(am - .5, b + 1.55, 0), W_(am - .5, b + 1.55, 2.15), W_(am + .5, b + 1.55, 2.15), glass)
    for s in (a0 + .06, a1 - .06): MD.beam(W_(s, b - .85, 0), W_(s, b - .85, 2.55), .1, .1, hexcol("#dfe5e2"))
    # 집 앞 꽃밭: 낮은 관목과 소나무 (거리뷰)
    for k, (a, b) in enumerate(((-5.6, -4.6), (-4.4, -5.3), (-3.0, -4.7), (-1.7, -5.2), (-.4, -4.6), (-5.9, -2.6), (-5.8, -.6), (-5.8, 1.4), (-5.8, 3.4))):
        q = RED_C + RED_T * a + RED_N * b; A.S.distance(Point(q)) > .55 and G["bush"]("azalea" if k % 3 == 1 else "bed", q[0], q[1], float(G["H1"](*q)) - .05, .78, 1.0, "#e8408a" if k % 3 == 1 else None)
    q = RED_C + RED_T * -6.9 + RED_N * -2.6; G["plant"]("pine", q[0], q[1], float(G["H1"](*q)) - .1, 7.4)


# ───────────────────────── 광장 북쪽 어귀 ─────────────────────────
def side_rest(G, A):
    """숲속 돌계단 옆 갈래의 발치: 비탈 위쪽에 기대앉는 걸상, 아래쪽 가장자리에는 자연석을 둘러 흙을 잡아요."""
    c, d = G["SIDE_REST"]; n = np.array([-d[1], d[0]]); n = n if G["H1"](*(c + n * 3)) > G["H1"](*(c - n * 3)) else -n; y = float(A.Y(*c)[0]); rq = np.random.default_rng(38)
    PLAZA_.bench(G["m"], G["MD"], c + n * 1.35, -n, y)
    for k, a in enumerate(np.linspace(-1.15, 1.75, 8)):
        o = -n * math.cos(a) + d * math.sin(a); q = c + o * (2.1 + .62 + rq.uniform(-.05, .12)); r = rq.uniform(.44, .62)
        if A.S.distance(Point(q)) < .42: continue
        rock(G["m"], (q[0], y - .22, q[1]), (r, r * .72, r * .8), float(rq.uniform(0, 6.2)), ROCKS[k % 4], rq); BOULDERS.append((float(q[0]), float(q[1])))
        p = c + o * 3.75; k % 2 and G["bush"]("azalea" if k % 4 == 1 else "shrub", p[0], p[1], float(G["H1"](*p)) - .1, .95, .85, "#d8447f" if k % 4 == 1 else None)


def junction(G, A):
    m, MD, H1, bush, SIGNS = G["m"], G["MD"], G["H1"], G["bush"], G["SIGNS"]; grey, dk = hexcol("#b4b9bb"), hexcol("#3b3735"); Y = lambda q: float(A.Y(*q)[0]); sign = lambda q, o, y, w, h, t, bg, fg, **k: SIGNS.append(dict(dict(at=[float(q[0]), float(y), float(q[1])], yaw=f_yaw(o), w=w, h=h, t=t, bg=bg, fg=fg, edge=bg, atlas=True), **k))
    # 벽돌 길과 색칠한 길 사이 쐐기 풀밭: 둥글게 다듬은 산울타리와 기둥들 (거리뷰 2025-07)
    tip, w_ = np.array([395.6, 1.5]), np.array([-.955, -.295])
    for k, (a, b, r, h) in enumerate(((1.1, 0, .62, 1.1), (2.6, .2, .85, 1.2), (4.2, -.2, 1.0, 1.15), (5.9, .3, .95, 1.1), (7.6, -.3, 1.05, 1.1), (9.4, .3, .95, 1.05), (11.4, -.2, 1.0, 1.1))): q = tip + w_ * a + np.array([.295, -.955]) * b; bush("hedge" if k == 0 else "bed", q[0], q[1], H1(*q) - .05, r, h, None)
    o = np.array([.97, .24]); q = tip + w_ * .15 + np.array([-.1, .35]); y = H1(*q); m.cyl((q[0], q[1]), .05, .045, y - .3, y + 4.6, grey, seg=10); MD.beam(V(q, y + 4.3), V(q + [-.4, 1.5], y + 4.45), .04, .04, grey); c = q + np.array([-.42, 1.55]); sphere(MD, c[0], y + 4.28, c[1], .13, hexcol("#2c2f33"), seg=10, rings=6); MD.cyl((c[0], c[1]), .14, .12, y + 4.3, y + 4.42, hexcol("#e6e8e7"), seg=10)     # 금연 표지와 감시 카메라
    b = q + o * .06; t = np.array([o[1], -o[0]]); R = lambda r, a, d=.0: V(b + o * d + t * r * math.cos(a), y + 2.95 + r * math.sin(a)); an = np.linspace(0, 2 * math.pi, 21)
    for u, v in zip(an, an[1:]): MD.tri(V(b, y + 2.95), R(.27, u), R(.27, v), hexcol("#f4f3ee")); MD.quad(R(.27, u, .006), R(.27, v, .006), R(.21, v, .006), R(.21, u, .006), hexcol("#c8342c"))
    MD.quad(*[V(b + o * .008 + t * u, y + 2.95 + v) for u, v in ((-.17, .13), (-.13, .17), (.17, -.13), (.13, -.17))], hexcol("#c8342c")); MD.quad(*[V(b + o * .004 + t * u, y + 2.95 + v) for u, v in ((-.14, -.03), (.12, -.03), (.12, .02), (-.14, .02))], hexcol("#3a3a3a")); sign(b, o, y + 2.5, .5, .16, "금연공원", "#f4f3ee", "#c8342c")
    q = tip + w_ * 1.9 + np.array([.12, -.4]); y = H1(*q); m.cyl((q[0], q[1]), .16, .12, y - .5, y + 7.6, hexcol("#8f8d86"), seg=10); MD.box((q[0] + .1, y + 2.3, q[1] + .12), (.42, .62, .26), hexcol("#d7d9d5"), yaw=.3); MD.box((q[0] + .1, y + 1.4, q[1] + .12), (.34, .42, .22), hexcol("#c4c7c3"), yaw=.3); MD.beam(V(q, y + 7.0), V(q + [.9, .3], y + 7.15), .05, .05, grey); MD.box((q[0] + 1.0, y + 7.05, q[1] + .33), (.5, .09, .2), hexcol("#e9ebe8"), yaw=-.3)      # 전봇대와 상자
    q = tip + w_ * 3.2 + np.array([.25, -.75]); y = H1(*q); iron = hexcol("#7f9298"); lathe(m, q[0], q[1], [(.2, y - .2), (.2, y + .25), (.11, y + .38), (.13, y + .75), (.075, y + .9), (.06, y + 3.7)], iron, seg=10)
    for s in (-1, 1): e_ = q + np.array([.2, .98]) * s * .85; MD.beam(V(q, y + 3.35), V(e_, y + 3.7), .045, .05, iron); MD.cyl((e_[0], e_[1]), .24, .1, y + 3.62, y + 3.78, iron, seg=12); sphere(MD, e_[0], y + 3.58, e_[1], .15, hexcol("#f6f1df"), seg=10, rings=6); G["GLOW"]["lamp"].append([round(float(e_[0]), 2), round(y + 3.55, 2), round(float(e_[1]), 2)])
    b = q + o * .1 - t * .0; sign(b, o, y + 2.95, .95, .26, "자유공원로", "#1f5fae", "#ffffff"); MD.box((q[0] + o[0] * .08, y + 2.8, q[1] + o[1] * .08), (1.0, .3, .02), hexcol("#1f5fae"), yaw=f_yaw(o))
    q = tip + w_ * 4.6 + np.array([.35, -1.0]); y = H1(*q); m.box((q[0], y - .2, q[1]), (.09, 2.5, .09), dk, yaw=f_yaw(o)); b = q + o * .07; m.box((b[0], y + 1.35, b[1]), (.72, 1.25, .07), dk, yaw=f_yaw(o)); sign(b + o * .045, o, y + 2.3, .62, .4, "자유공원", "#3b3735", "#e9e2d0", s="1888년에 만든 우리나라 첫 서양식 공원"); sign(b + o * .045, o, y + 1.7, .62, .62, "공중화장실 20m", "#4a4541", "#e9e2d0", s="◀ 무대 뒤 계단 아래")
    # 안내판 단: 검은 글돌과 낮은 화단, 화강석 걸상
    q = np.array([394.4, -8.9]); y = Y(q) + .16; o2 = np.array([.55, .83]); ya = f_yaw(o2); B = Mesh(); B.box((0, -.1, 0), (1.55, .42, .75), GRAN, top=GRAN2); B.quad((-.62, .32, .24), (.62, .32, .24), (.62, 1.06, -.06), (-.62, 1.06, -.06), hexcol("#26282b")); B.quad((.62, .32, -.28), (-.62, .32, -.28), (-.62, 1.06, -.16), (.62, 1.06, -.16), hexcol("#3a3d41")); B.quad((-.62, 1.06, -.06), (.62, 1.06, -.06), (.62, 1.06, -.16), (-.62, 1.06, -.16), hexcol("#505459"))
    for s in (-1, 1): e_ = [(s * .62, .32, .24), (s * .62, 1.06, -.06), (s * .62, 1.06, -.16), (s * .62, .32, -.28)]; B.quad(*e_, hexcol("#33363a"))
    for k in range(7): v = .42 + k * .085; B.beam((-.5, v, .24 - (v - .32) * .405 + .006), (.5 - .16 * (k % 3), v, .24 - (v - .32) * .405 + .006), .014, .022, hexcol("#c3bfae"))
    place(m, B, q[0], y, q[1], ya)
    back = [np.array(p) for p in ((391.7, -7.6), (393.75, -10.25), (398.6, -12.02), (403.3, -11.25))]
    u_ = (back[2] - back[1]) / np.hypot(*(back[2] - back[1]))
    for a, b in ((back[0], back[1]), (back[1], back[1] + u_ * .64), (back[1] + u_ * 2.86, back[2]), (back[2], back[3])):      # 단 뒤의 낮은 돌담과 관목(돌계단 자리는 비워요)
        L = float(np.hypot(*(b - a))); t = (b - a) / L; n = np.array([t[1], -t[0]]); n = n if n[1] < 0 else -n; k_ = max(1, int(L / 1.1))
        for k in range(k_):
            p, q = a + t * L * k / k_, a + t * L * (k + 1) / k_; c = (p + q) / 2 + n * .22; y = Y((p + q) / 2) + .16; m.box((c[0], y - .7, c[1]), (L / k_ + .004, 1.16, .36), cut_stone(.665), yaw=f_yaw(n), top=cut_stone(.77)); MD.box((c[0], y + .46, c[1]), (L / k_ + .004, .07, .44), cut_stone(.77), yaw=f_yaw(n)); c = (p + q) / 2 + n * 1.15; A.S.distance(Point(c)) > .95 and bush("bed" if k % 3 else "hedge", c[0], c[1], max(H1(*c), y - .1) - .05, .8, 1.05, None)
    for q in ((399.6, -10.7),): PLAZA_.bench(m, MD, np.array(q), np.array([-.2, .98]), Y(q) + .16, 1.5)
    # 글돌 뒤 돌계단과 높은 받침 위의 검은 빗돌 (사진 034)
    a, b = back[1], back[2]; t = (b - a) / np.hypot(*(b - a)); n = np.array([t[1], -t[0]]); n = n if n[1] < 0 else -n; c0 = a + t * 1.75; y = Y(c0) + .16; St = Mesh(); ya = f_yaw(-n)
    for k in range(4): St.box((0, -.6, -.06 - k * .34), (1.7, .6 + .16 * (k + 1), .36), cut_stone(.71 if k % 2 else .68), top=cut_stone(.79))
    St.box((0, -.6, -2.0), (1.7, 1.24, 1.3), cut_stone(.70), top=cut_stone(.76)); St.box((0, .6, -2.2), (1.15, .42, .62), GRAN, top=GRAN2); St.box((0, 1.02, -2.2), (.92, 1.02, .2), hexcol("#2b2e32")); [St.box((s * .57, 1.02, -2.2), (.2, 1.12, .34), GRAN, top=GRAN2) for s in (-1, 1)]; St.box((0, 2.04, -2.2), (1.36, .16, .42), GRAN2)
    for k in range(6): St.box((-.04 * (k % 3), 1.2 + k * .12, -2.096), (.66 - .08 * (k % 3), .022, .006), hexcol("#b9bcbe"))
    for s in (-1, 1): St.box((s * .98, -.6, -1.2), (.26, 1.5, 2.9), cut_stone(.665), top=cut_stone(.77))
    place(m, St, c0[0], y, c0[1], ya); tube(MD, [V(c0 + t * -.8 - n * .12, y - .1), V(c0 + t * -.8 - n * .12, y + .95)], [.035, .035], hexcol("#a9afb2"), n=8); SOLIDS.append((Polygon([c0 + t * u + n * v for u, v in ((-1.1, .1), (1.1, .1), (1.1, 2.64), (-1.1, 2.64))]), lambda x, z, y=y + .5: y)); stair_gap = (c0, t, n)


def village_kerbs(G, A):
    """공원 둘레 마을 길(시멘트·벽돌·돌 바닥)의 가장자리: 납작한 화강석 경계석. 다른 길·계단·마당과 만나는 곳은 비워 둬요."""
    m, H1, ROADS = G["m"], G["H1"], G["ROADS"]; rd = [(int(nm[2:]), p, lf) for p, lf, nm in A.near if nm.startswith("찻길")]; wide = lambda r: G["road_style"](r) == "sett" and r["hw"] > 3
    U = unary_union([p for k, p, _ in rd if not wide(ROADS[k])]); stop = [A.S.buffer(.4), A.feet.buffer(.4), *[p.buffer(.4) for p, _, nm in A.near if not nm.startswith("찻길")], *[p.buffer(.3) for k, p, _ in rd if wide(ROADS[k])]]; near = {k for k, *_ in rd}
    for k, r in enumerate(ROADS):
        P = r["P"]; L = LineString(P)
        if L.distance(U) > 4: continue
        if k not in near: stop.append(L.buffer(r["hw"] + .4, cap_style="flat" if r["kind"] not in ("steps", "stairs") else "square")); continue
        for e, i in ((0, 1), (-1, -2)): t = (P[e] - P[i]) / np.hypot(*(P[e] - P[i])); n = np.array([-t[1], t[0]]) * (r["hw"] + .3); stop.append(Polygon([P[e] - n - t * .12, P[e] + n - t * .12, P[e] + n + t * .5, P[e] - n + t * .5]))      # 길 끝을 가로막지 않아요
    for a in ("PALE_YARD", "ROAD_YARD", "PARK_SQUARE"): stop.append(Polygon(G[a]).buffer(.3))
    hz = G["hill_z"]; kn = [(x0, x1) for (x0, h0), (x1, h1) in zip(G["HILL_KNOTS"], G["HILL_KNOTS"][1:]) if h0 == h1 and x0 < 225 < x1][0]; gate = box(kn[0], hz(225) - 6.8, kn[1], hz(225) + 6.8).union(Polygon([(x, hz(x) - w) for x, w in ((208, 5.2), (216, 5.95), (kn[0], 6.65))] + [(x, hz(x) + w) for x, w in ((kn[0], 6.65), (216, 5.95), (208, 5.2))])); gate = gate.buffer(0); stop.append(gate)      # 선린문 앞 넓은 계단과 앞마당: 길 턱이 가로질러 튀어나오지 않게 가장자리에서 딱 끊어요
    stop = unary_union(stop); shapely.prepare(stop); area = box(216, -158, 557, 139); top, face = cut_stone(.75), hexcol("#a8a398"); W, n_, len_ = .17, 0, 0.
    for p in polys(U.simplify(.05)):
        for ring in (p.exterior, *p.interiors):
            R = np.array(shapely.segmentize(ring, .9).coords)[:-1]; cut = []
            for c0, c1 in zip(R, np.roll(R, -1, 0)):
                cut.append(c0); x_ = LineString([c0, c1]).intersection(gate.boundary) if gate.distance(Point(c0)) < 1.5 else None
                if x_ is not None and not x_.is_empty: cut += [g for g in sorted((np.array(g.coords[0]) for g in getattr(x_, "geoms", [x_])), key=lambda g: np.hypot(*(g - c0))) if min(np.hypot(*(g - c0)), np.hypot(*(g - c1))) > .04]
            R = np.array(cut); n = len(R)
            if n < 4: continue
            if not ring.is_ccw: R = R[::-1]
            if ring is not p.exterior: R = R[::-1]
            e = np.roll(R, -1, 0) - R; e /= np.maximum(np.hypot(*e.T), 1e-9)[:, None]; N = np.c_[e[:, 1], -e[:, 0]]; nv = N + np.roll(N, 1, 0); nv /= np.maximum(np.hypot(*nv.T), .5)[:, None]; nv *= (1 / np.maximum((nv * N).sum(1), .6))[:, None]; mid = (R + np.roll(R, -1, 0)) / 2
            lf = np.array([max([l for k, q, l in rd if q.distance(Point(c)) < .06] or [.06]) for c in R]); y = np.array([float(H1(*c)) for c in R]) + lf; on = ~shapely.contains_xy(stop, *(mid + N * .05).T) & shapely.contains_xy(area, *mid.T); el = np.hypot(*(np.roll(R, -1, 0) - R).T)
            if not on.any(): continue
            for a in np.flatnonzero(on & ~np.roll(on, 1)):
                k, l = a, 0.
                while on[k % n] and k < a + n: l += el[k % n]; k += 1
                if l < 1.4: on[np.arange(a, k) % n] = False
            for i in np.flatnonzero(on):
                j = (i + 1) % n; a, b, oa, ob = R[i], R[j], R[i] + nv[i] * W, R[j] + nv[j] * W; s0, s1 = not on[i - 1], not on[j]; oa = a + N[i] * W if s0 else oa; ob = b + N[i] * W if s1 else ob; h = .13; n_ += 1; len_ += el[i]
                q = lambda c, v: V(c, v); m.quad(q(a, y[i] - .05), q(b, y[j] - .05), q(b, y[j] + h), q(a, y[i] + h), face); m.quad(q(a, y[i] + h), q(b, y[j] + h), q(ob, y[j] + h), q(oa, y[i] + h), top); m.quad(q(ob, y[j] + h), q(oa, y[i] + h), q(oa, y[i] - .6), q(ob, y[j] - .6), face)
                if s0: m.quad(q(oa, y[i] + h), q(a, y[i] + h), q(a, y[i] - .6), q(oa, y[i] - .6), face)
                if s1: m.quad(q(b, y[j] + h), q(ob, y[j] + h), q(ob, y[j] - .6), q(b, y[j] - .6), face)
    print("village kerbs", n_, "length", round(float(len_)))


# ───────────────────────── 기념탑 광장 계단 ─────────────────────────
def monument(G, A):
    m, MD, H1, bush = G["m"], G["MD"], G["H1"], G["bush"]; J = G["JPK"]; y0 = G["Y_MON"] - J.GND + J.PLZ; yw = G["Y_MON"] + .42; g1, g2, ris, wl = J.C["gran"], J.C["gran2"], shade(J.C["gran2"], .12), cut_stone(.73)
    for a, b, d, run in G["MON_STEPS"]:
        y1 = float(A.Y(*((a + b) / 2 + d * (run + .02)))[0]); n = int(round((y1 - y0) / .185)); rise = (y1 - y0) / n; tr = run / (n - 1); w = b - a; nw = max(2, int(np.hypot(*w) / 1.2)); t = w / np.hypot(*w)
        for k in range(n):
            s = tr * k; yb, yt = y0 + rise * k, y0 + rise * (k + 1); p, q = a + d * s, b + d * s; m.quad(V(p, yb), V(q, yb), V(q, yt), V(p, yt), ris)
            if k < n - 1:
                e = d * tr
                for i in range(nw): u, v = p + w * i / nw, p + w * (i + 1) / nw; m.quad(V(u, yt), V(v, yt), V(v + e, yt), V(u + e, yt), g1 if (i + k) % 2 else tint(g1, .08))
                MD.beam(V(p - d * .012, yt - .02), V(q - d * .012, yt - .02), .03, .045, tint(g2, .16))
        for p, o in ((a, -t), (b, t)):                                                                  # 흙을 막는 옆담과 끝기둥: 광장 담과 같은 높이
            c0, c1 = p, p + d * (run + .5); k_ = 3; th = .36
            for i in range(k_): u, v = c0 + (c1 - c0) * i / k_, c0 + (c1 - c0) * (i + 1) / k_; c = (u + v) / 2 + o * th / 2; m.box((c[0], y0 - .4, c[1]), (float(np.hypot(*(v - u))) - .01, yw - y0 + .4, th), wl if i % 2 else shade(wl, .05), yaw=f_yaw(o), top=g1)
            c = (c0 + c1) / 2 + o * th / 2; m.box((c[0], yw, c[1]), (float(np.hypot(*(c1 - c0))) + .04, .09, th + .12), g1, yaw=f_yaw(o), top=tint(g1, .12)); e = c1 + o * th / 2; m.box((e[0], y0 - .4, e[1]), (.62, yw - y0 + .58, .62), g2, yaw=f_yaw(d), top=g1); MD.box((e[0], yw + .18, e[1]), (.72, .08, .72), tint(g1, .1), yaw=f_yaw(d))
            e = c0 + o * th / 2; m.box((e[0], y0 - .4, e[1]), (.56, yw - y0 + .58, .56), g2, yaw=f_yaw(d), top=g1); MD.box((e[0], yw + .18, e[1]), (.66, .08, .66), tint(g1, .1), yaw=f_yaw(d))
            PLAZA_.FENCES.append([*map(float, c0 + o * .18), *map(float, c1 + o * .18), y0 - .3, yw])
        CUTS.append(Polygon([a - t * .3 - d * .02, b + t * .3 - d * .02, b + t * .3 + d * (run + .06), a - t * .3 + d * (run + .06)]))
    # 북서 쉼터: 둥글게 다듬은 관목과 걸상 (사진 009)
    M = G["MON"]; nw = next(v for v in A.vis if v.contains(Point(310.5, -75.5))) if any(v.contains(Point(310.5, -75.5)) for v in A.vis) else None
    if nw is not None:
        ring = LineString(nw.exterior.coords) if nw.geom_type == "Polygon" else LineString(max(nw.geoms, key=lambda g: g.area).exterior.coords); c = np.array([310.5, -76.5])
        for s in np.arange(0, ring.length, 1.7):
            p = np.array(ring.interpolate(s).coords[0]); o = p - c; o = o / np.hypot(*o); q = p + o * 1.05
            if A.S.distance(Point(q)) < .75 or A.feet.distance(Point(q)) < 1 or G["NW_STEPS"].distance(Point(q)) < 1.2 or max(abs(q - M)) < 12.9: continue
            bush("bed", q[0], q[1], H1(*q) - .05, .85, 1.05, None)
        for q, o in (((306.3, -77.6), (.95, .3)), ((310.0, -82.2), (.3, .95))): q = np.array(q); A.S.contains(Point(q)) and PLAZA_.bench(m, MD, q, np.array(o) / np.hypot(*o), float(A.Y(*q)[0]), 1.6)


# ───────────────────────── 땅 뚫기 ─────────────────────────
def cut_ground(G, hole):
    """지형을 굳히고 색까지 정한 다음: 포장 둘레 흙 띠와 계단, 꺼진 마당 자리의 땅을 도려내요. 남는 조각의 높이는 원래 세모 그대로예요."""
    m = G["m"]; I = m.i; n_ = [0, 0]; J_ = np.asarray(I).reshape(-1, 3); ok = np.zeros(len(J_), bool); hole = unary_union([hole, *CUTS]); shapely.prepare(hole)
    for g0, g1 in ((G["ground_start"], G["ground_end"]), G.get("MON_EDGE", (0, 0))): ok |= ((J_ >= g0) & (J_ < g1)).all(1)
    idx = np.flatnonzero(ok) * 3; Q = np.asarray(m.p, float)[J_[ok]]; tri = shapely.polygons(Q[:, [0, 1, 2, 0]][..., [0, 2]]); good = shapely.area(tri) > 1e-6; inside = shapely.contains(hole, tri) & good; part = shapely.intersects(hole, tri) & good & ~inside
    for k in idx[inside]: k = int(k); I[k + 1] = I[k + 2] = I[k]; n_[0] += 1
    for t in np.flatnonzero(part):
        k = int(idx[t]); q = Q[t]; b = tri[t].bounds; rest = tri[t].difference(shapely.clip_by_rect(hole, b[0] - .2, b[1] - .2, b[2] + .2, b[3] + .2))
        if tri[t].area - rest.area < 1e-5: continue
        c = [np.asarray(m.c[I[k + j]], float) for j in range(3)]; B = np.linalg.inv(np.c_[q[:, [0, 2]], np.ones(3)]); I[k + 1] = I[k + 2] = I[k]; n_[1] += 1
        for g in getattr(rest, "geoms", [rest]):
            if g.geom_type != "Polygon" or g.area < 1e-5: continue
            for t_ in shapely.constrained_delaunay_triangles(g).geoms:
                w = np.array([[x, z, 1.] for x, z in t_.exterior.coords[:3]]) @ B; i = len(m.p); m.p += [np.array([x, float(w[j] @ q[:, 1]), z]) for j, (x, z) in enumerate(t_.exterior.coords[:3])]; m.c += [c[0] * w[j, 0] + c[1] * w[j, 1] + c[2] * w[j, 2] for j in range(3)]
                v = np.cross(m.p[i + 1] - m.p[i], m.p[i + 2] - m.p[i]); m.i += [i, i + 1, i + 2] if v[1] > 0 else [i, i + 2, i + 1]
    print("ground triangles removed", n_[0], "trimmed", n_[1])


def occupy(G, A):
    """새 포장·계단·화장실 자리에는 나무와 사람이 서지 않게 표시해요."""
    OCC, OX, OZ = G["OCC"], G["OX0"], G["OZ0"]; nr = ROAD[(ROAD[:, 1] < -10) & (ROAD[:, 0] < 415)]; g = unary_union([unary_union([A.S, A.feet, WC_HOLE, HUT, red_rect(*RED_A), red_rect(*RED_B)]).buffer(.9), side_strip(nr, 0, 6.6), side_strip(nr, 0, -8.2)]); x0, z0, x1, z1 = g.bounds; X, Z = np.meshgrid(np.arange(math.floor(x0), math.ceil(x1)) + .5, np.arange(math.floor(z0), math.ceil(z1)) + .5); k = shapely.contains_xy(g, X.ravel(), Z.ravel()); i, j = (X.ravel()[k] - OX).astype(int), (Z.ravel()[k] - OZ).astype(int); ok = (i >= 0) & (j >= 0) & (i < OCC.shape[1]) & (j < OCC.shape[0]); OCC[j[ok], i[ok]] = True
