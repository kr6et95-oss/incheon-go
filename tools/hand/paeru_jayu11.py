"""구역 J11: 야외무대 뒤 지하 화장실(계단, 파란 골판 덮개, 꺼진 마당)과 장애인 화장실, 그 앞을 지나는 제물량로232번길의 검은 점박이 판돌길. (2026-12-30)

자리와 높이: 하늘에서 비스듬히 찍은 보도사진(2023~2024년 봄, 광장 둥근 무늬·무대·트러스로 카메라 자리를 풀어 잼)과 위성사진(9배), 화장실 문 앞은 2023년 12월 준공 사진.
어림한 것: 계단의 단 수, 마당 바닥의 걸상과 초록 통의 자리, 나무 밑 산비탈의 높낮이, 북쪽 꽃밭의 바윗돌과 철쭉 자리.
비운 것: 꽃밭 앞 펼침막의 글씨(펼침막도 세우지 않음)."""
from cnkit import *
from glbkit import Mesh
from paeru_jayu1 import fence_, bench
from paeru_jayu2 import tw
from paeru_jayu4 import rockw
from paeru_jayu7 import sp, SO, ST, SNn, dots, rise
from jayu_zones import Z11
ZONE = Z11
FL, TOPW = 47.7, 50.72                                                          # 마당 바닥 · 문 쪽 벽 윗선(덮개가 닿는 줄)
CX0, CX1, CZ = 3.6, 10.0, -19.4                                                 # 꺼진 마당: x 북벽·남벽, z 서벽
S0, S1, ZE, ZW = .5, 5.3, -12.2, -14.35                                         # 계단: 윗단·아랫단 x, 동쪽 벽·서쪽 끝 z
DC = 7.3                                                                        # 문 두 짝의 가운데
CTL = [(386, 3, 50.2), (386, 6.5, 50.12), (382, 6.2, 50.3), (378.4, 5.9, 50.47), (376.2, 7.4, 50.57), (374, 3, 50.72), (370, 1.5, 50.85), (366, 0, 50.98), (363, -1, 51.05), (372, -3, 51.1), (378, -1.5, 50.9), (383, 0, 50.6), (366, 4, 50.9), (370.5, 5, 50.72)]
GONE = []

def P_(q): return Polygon([sp(*v) for v in q]).buffer(0)

def build():
    h = Hand("j11", ZONE, CTL, seed=2311, join="paeru_jayu11"); h.snap = 1; W, G, D = h.W, h.W.G, h.W.D; Pg = lambda q: Polygon(q).buffer(0)
    st = P_([(S0, ZE + .06), (S1, ZE + .06), (S1, ZW), (S0, ZW)]); pit = P_([(CX0, ZE + .1), (CX1, ZE + .1), (CX1, CZ), (CX0, CZ)]).difference(st)
    NK = [(361.4, -4.9), (363.0, -4.6), (368.0, -2.75), (372.3, -1.4), (376.5, .9), (380.2, 2.35), (383.7, 3.55), (386.7, 4.25)]                                  # 판돌길 북쪽 가장자리
    SK = [(361.0, .55), (362.6, 1.05), sp(-2.42, -21.6), sp(-2.42, -15.6), sp(-1.1, -15.15), sp(-.15, -14.75), sp(S0, ZW - .22), sp(S0, ZE + .1)]                      # 남쪽: 장애인 화장실 앞 → 덮개 어귀
    pave = Pg([*NK, (387, 8), (378.4, 6.2), (376.9, 6.4), sp(-.6, ZE + .1), sp(S0, ZE + .1), *SK[::-1][1:]]).intersection(h.Z)
    gt = 50.58; stl = h.level(st, lambda x, z: np.interp((np.asarray(x, float) - SO[0]) * ST[0] + (np.asarray(z, float) - SO[1]) * ST[1], [S0, S1], [gt, FL]) - .28, fit=False); pf = h.level(pit, FL, fit=False)
    pv = h.level(pave, [(386.5, 4.6, 50.18), (386, 6.6, 50.09), (382, 6.3, 50.29), (378.4, 6.0, 50.46), (376.1, 7.5, 50.58), sp(.3, -13.4) + (gt,), (374, 3, 50.7), (370, 1.5, 50.85), (366, -.5, 50.98), (363, -1.5, 51.05), (372.3, -1.2, 50.86), (378, 1.7, 50.6), (383, 3.6, 50.34), sp(-2.6, -18.5) + (50.74,)])
    grass = h.level(h.Z.intersection(Pg([*SK, sp(S0, ZE + .1), sp(15, ZE + .3), (360, 22), (359, .6)])).difference(unary_union([pave, st, pit])),
                    [sp(-2.2, -14.9) + (50.62,), sp(.6, -15) + (50.45,), sp(-1.6, -21.6) + (50.65,), sp(1.2, -21.4) + (50.3,), sp(1.2, -17.5) + (50.15,), sp(3.0, -15) + (49.5,), sp(3.0, -17.5) + (49.42,), sp(3.0, -19.8) + (49.5,), sp(6, -20) + (49.55,), sp(10.4, -20) + (49.45,), sp(10.5, -16) + (49.35,), sp(10.5, -12.8) + (49.3,), sp(12.4, -14) + (49.7,), sp(12.4, -18) + (49.8,), (363.5, 4, 51.0), (364.5, 8, 51.0), (365, 5.5, 50.95)])
    bedN = h.Z.difference(unary_union([pave, st, pit, grass]))
    # ── 바닥 ──
    h.add("stone", pit, on=pf, col="#b7bcc1", mat="slab", lift=.0); h.add("conc", st, on=stl, lift=-.04, walk=False)
    WN, WW, WS, WT = [sp(CX0, ZW), sp(CX0, CZ)], [sp(CX0, CZ), sp(CX1, CZ)], [sp(CX1, CZ), sp(CX1, ZE)], [sp(S0, ZW), sp(CX0, ZW)]
    dead = unary_union([LineString(q).buffer(.42, cap_style=3, join_style=2) for q in (WN, WW, WS, WT)]).difference(unary_union([pit, st, pave])); hutp = P_([(-2.42, -16.2), (.42, -16.2), (.42, -20.9), (-2.42, -20.9)])
    h.add("stone", pave, on=pv, col="#d2cfc6", mat="slab", lift=.0); h.add("conc", hutp.buffer(-.12), on=grass, lift=-.03, walk=False); h.used = h.used.union(dead)
    h.add("soil", grass.difference(dead), on=grass, col="#6e6a3a", mat="turf"); h.add("soil", bedN, col="#6b5a3e")
    for L in (NK, [q for q in SK[:2]]): h.paint(LineString(L).buffer(.12, cap_style=2, join_style=2), "#b9b5aa", lift=.02, trim=False)
    dots(h, pave.difference(LineString(NK).buffer(.3)))
    ye = P_([(-.25, -12.6), (.1, -12.6), (.1, -14.0), (-.25, -14.0)]); h.paint(ye, "#d9ad3a", lift=.012, trim=False)
    h.bake()
    # ── 계단 ──
    zc = (ZE + .06 + ZW) / 2; hi, lo = np.array(sp(S0, zc)), np.array(sp(S1, zc)); wd = ZE + .06 - ZW; n = 17; gt = h.gy(*sp(S0 - .2, zc)); h.flight(lo, hi, wd, FL, gt, n, "#c3c8cc", "slab", .35)
    for k in range(n): x = S1 - (S1 - S0) * k / n; y = FL + (gt - FL) * (k + 1) / n; a, b = sp(x - .05, ZE - .02), sp(x - .05, ZW + .03); D.beam(V(a[0], y + .003, a[1]), V(b[0], y + .003, b[1]), .05, .008, PL("#7f868b"))
    y_ = FL + .004; [D.quad(*[V(*(lambda c: (c[0], y_, c[1]))(sp(S1 + a, b))) for a, b in ((.3, ZE - .1), (.3, ZW + .1), (.62, ZW + .1), (.62, ZE - .1))], PL("#d9ad3a"))]
    # ── 담: 흰 시멘트 벽, 북쪽은 붉은 벽돌 갓 ──
    cr = "#e8e5dc"; gy_ = lambda L, d: (lambda v: h.gy(*(np.array(LineString(L).interpolate(v).coords[0]) + d)) + .1); O = np.array([ST[0], ST[1]])
    mid = sp(6.8, -17); h.wall(WN, 49.5, cr, mat="stucco", th=.3, side=-tw(WN, mid), y0=FL - .4, step=1.0); h.wall(WW, 49.66, cr, mat="stucco", th=.36, side=-tw(WW, mid), y0=FL - .4, step=1.0, capc="#efece4", caph=.06, capw=.02); h.wall(WS, 49.5, cr, mat="stucco", th=.36, side=-tw(WS, mid), y0=FL - .4, step=1.0, capc="#efece4", caph=.06, capw=.02)
    tp = lambda v: float(np.interp(v, [0, .5, 3.1], [gt + .22, gt + .16, 49.62])); h.wall(WT, tp, cr, mat="stucco", th=.24, side=-tw(WT, sp(2, -13)), y0=FL - .4, step=.6, capc="#d9d5ca", caph=.06, capw=.02)
    f = Fr(sp(CX0, ZW), SNn * -1.0, ST * -1.0)                                     # u: 서쪽으로, v: 북쪽(담 속)
    for k in range(int(5.2 / .105)): u = k * .105 - .02; f.box(D, u + .006, u + .1, 49.5, 49.575, -.03, .33, M(("#8f4a3c", "#9a5342", "#84443a")[k % 3], "stucco"), skip="b")
    for a, b in (WN, WW, WS, WT): fence_(h, a, b, 49.05, 51.2)
    # ── 문 쪽 벽: 1.0×.6 m 흰 판, 문 두 짝 ──
    fe = Fr(sp(DC, ZE - .05), ST, SNn * -1.0); u0, u1 = S0 - .1 - DC, CX1 - DC; wh = M("#e2e4e9", "stucco"); G.quad(fe.p(u0, FL - .3, 0), fe.p(u1, FL - .3, 0), fe.p(u1, TOPW + .1, 0), fe.p(u0, TOPW + .1, 0), wh); G.quad(fe.p(u0, TOPW + .1, 0), fe.p(u1, TOPW + .1, 0), fe.p(u1, TOPW + .1, -.24), fe.p(u0, TOPW + .1, -.24), M("#c9cdd1", "stucco")); h.walls.append(LineString([sp(S0 - .1, ZE), sp(CX1, ZE)])); fence_(h, sp(S0 - .1, ZE - .05), sp(CX1, ZE - .05), FL - .5, 50.4)
    jt = PL("#a9adb6"); stair_y = lambda u: FL + (gt - FL) * min(1, max(0, (S1 - DC - u) / (S1 - S0)))
    for k in range(-7, 4): u = k + .43; u0 < u < u1 and fe.box(D, u - .008, u + .008, stair_y(u), TOPW + .08, .0, .006, jt, skip="b")
    for k in range(6):
        y = FL - .05 + .61 * k + .04; ul = next((v for v in np.arange(u0, u1, .1) if stair_y(v) < y), u1); fe.box(D, ul, u1, y - .008, y + .008, .0, .006, jt, skip="b")
    ss, gl, tl = PL("#b4b8bb"), PL("#36403d"), M("#b8adb0", "stucco")
    for s in (-1, 1):                                                              # s=-1: 왼쪽(여자, 계단 쪽), 1: 오른쪽(남자)
        X = lambda a, b: (min(s * a, s * b), max(s * a, s * b)); fe.box(G, *X(.0, 1.93), FL + 2.0, FL + 2.17, .0, .13, ss, skip="d"); [fe.box(G, *X(a, b), FL, FL + 2.02, .0, .12, ss, skip="d") for a, b in ((.0, .085), (1.85, 1.93))]; fe.box(D, *X(.9, .97), FL, FL + 2.0, .0, .09, ss, skip="b"); fe.box(D, *X(.0, 1.93), FL + .0, FL + .05, .0, .1, ss, skip="b")
        fe.box(G, *X(.085, .9), FL + .04, FL + 2.0, .0, .05, tl, skip="d"); fe.box(D, *X(.485, .497), FL + .05, FL + 2.0, .05, .055, PL("#9c9094"), skip="b"); fe.box(D, *X(.085, .9), FL + 1.08, FL + 1.092, .05, .055, PL("#9c9094"), skip="b")
        fe.box(G, *X(.97, 1.85), FL + .05, FL + 2.0, .0, .035, gl, skip="d"); fe.box(D, *X(.97, 1.85), FL + .2, FL + 1.78, .035, .04, PL("#46504c"), skip="b"); fe.box(D, *X(1.78, 1.81), FL + .85, FL + 1.25, .04, .09, ss, skip="")
        wm = PL("#f4f5f3"); c = s * 1.17 if s < 0 else 1.6; z0, z1 = .042, .047; [D.tri(fe.p(c, FL + 1.56, z1), fe.p(c + .105 * math.cos(a), FL + 1.56 + .105 * math.sin(a), z1), fe.p(c + .105 * math.cos(b), FL + 1.56 + .105 * math.sin(b), z1), wm) for a, b in zip(np.linspace(0, 6.2832, 15), np.linspace(0, 6.2832, 15)[1:])]
        qd = lambda pts: D.quad(*[fe.p(c + a, FL + b, z1) for a, b in pts], wm)
        if s < 0: qd([(-.1, 1.42), (.1, 1.42), (.09, 1.05), (-.09, 1.05)][::-1]); qd([(-.21, .78), (.21, .78), (.1, 1.2), (-.1, 1.2)]); [qd([(e * .1 - .04, .35), (e * .1 + .04, .35), (e * .1 + .04, .8), (e * .1 - .04, .8)]) for e in (-.7, .7)]; [qd([(e * .1, 1.4), (e * .1, 1.3), (e * .25, .92), (e * .3, .96)] if e < 0 else [(e * .3, .96), (e * .25, .92), (e * .1, 1.3), (e * .1, 1.4)]) for e in (-1, 1)]
        else: qd([(-.13, .85), (.13, .85), (.14, 1.42), (-.14, 1.42)]); [qd([(e * .07 - .055, .33), (e * .07 + .055, .33), (e * .07 + .055, .88), (e * .07 - .055, .88)]) for e in (-1, 1)]; [qd([(e * .2 - .035, .9), (e * .2 + .035, .9), (e * .2 + .035, 1.4), (e * .2 - .035, 1.4)]) for e in (-1, 1)]
        a, b = X(1.98, 2.15); fe.box(D, a, b, FL + 1.47, FL + 1.64, .0, .015, PL("#d99a4e"), skip="b"); fe.box(D, a, b, FL + 1.28, FL + 1.45, .0, .015, PL("#2b2d30"), skip="b"); fe.box(D, (a + b) / 2 - .02, (a + b) / 2 + .02, FL + 1.31, FL + 1.41, .015, .02, PL("#eeeeea"), skip="b")
        fe.box(D, s * 1.45 - .12, s * 1.45 + .12, FL + 2.24, FL + 2.38, .0, .16, PL("#26282a"), skip=""); fe.box(D, s * 1.45 - .1, s * 1.45 + .1, FL + 2.235, FL + 2.245, .02, .15, PL("#fff6df"), skip=""); W.lamps.append([round(float(v), 2) for v in fe.p(s * 1.45, FL + 2.2, .3)])
    fe.box(G, -.56, .47, FL + 2.21, FL + 2.64, .0, .06, PL("#1f2228"), skip="d"); W.sign(fe, .14, FL + 2.46, .066, .56, .2, "화장실", ("#1f2228", "#f4f4f1"), bare=True); W.sign(fe, .14, FL + 2.3, .066, .56, .09, "Restroom | 洗手間", ("#1f2228", "#f4f4f1"), bare=True)
    fe.box(D, -.49, -.2, FL + 2.28, FL + 2.57, .06, .066, PL("#f4f4f1"), skip="b")
    for c, sk in ((-.415, 1), (-.275, 0)):
        k_ = PL("#1f2228"); fe.box(D, c - .02, c + .02, FL + 2.5, FL + 2.54, .066, .07, k_, skip="b"); D.quad(*[fe.p(c + a, FL + b, .07) for a, b in ((-.045 if sk else -.03, 2.38), (.045 if sk else .03, 2.38), (.02 if sk else .035, 2.49), (-.02 if sk else -.035, 2.49))], k_); [fe.box(D, c + e - .01, c + e + .01, FL + 2.3, FL + 2.39, .066, .07, k_, skip="b") for e in (-.015, .015)]
    fe.box(D, -.35, -.34, FL + 2.3, FL + 2.55, .066, .07, PL("#1f2228"), skip="b")
    zn = PL("#a9adad"); fe.box(G, .66, 1.02, FL + 2.45, TOPW, .0, .36, zn, skip="d"); fe.box(G, .62, 1.0, FL + 2.18, FL + 2.5, .0, .48, PL("#9ea2a3"), skip="d"); fe.box(D, .62, 1.0, FL + 2.17, FL + 2.19, .03, .46, PL("#4b4e50"), skip="b"); fe.box(D, 1.95, 2.1, FL + 2.2, TOPW, .0, .1, PL("#e9ebec"), skip="d"); q_ = fe.p(2.42, FL + 2.36, .08); D.cyl((q_[0], q_[2]), .07, .06, FL + 2.3, FL + 2.4, PL("#e8e9e7"), seg=10) if hasattr(D, "cyl") else None
    # 손잡이: 동쪽 벽의 스텐 봉
    p, q_ = fe.p(S0 + .25 - DC, gt + .86, .09), fe.p(S1 + .3 - DC, FL + .9, .09); D.beam(p, q_, .045, .045, ss); D.beam(q_, fe.p(S1 + .3 - DC, FL + .02, .09), .045, .045, ss); [D.beam(p + (q_ - p) * e, p + (q_ - p) * e + (fe.p(0, 0, -.09) - fe.p(0, 0, 0)), .025, .025, ss) for e in (.1, .35, .6, .85)] if isinstance(p, np.ndarray) else None
    w0 = fe.p(S0 + .1 - DC, gt + .86, 2.0); w1 = fe.p(S1 - DC, FL + .9, 2.0); D.beam(w0, w1, .045, .045, ss); D.beam(w1, fe.p(S1 - DC, FL + .02, 2.0), .045, .045, ss); [D.beam(fe.p(u, FL + (gt - FL) * (S1 - DC - u) / (S1 - S0) + .1, 2.0), fe.p(u, FL + (gt - FL) * (S1 - DC - u) / (S1 - S0) + .92, 2.0), .035, .035, ss) for u in np.linspace(CX0 + .1 - DC, S1 - .5 - DC, 2)]; fence_(h, sp(CX0, ZW), sp(S1, ZW), FL - .3, 49.6)
    canopy(h, gt)
    import handkit; J7_ = next((m for m in handkit.MATES if m.name == "j7"), None)                                    # 광장 구역과 만나는 줄: 같은 판돌로 실금을 덮어요
    if J7_:
        L = LineString([(385.9, 6.68), (378.4, 6.0), (376.9, 6.25), sp(-.7, ZE - .02)]); K = int(L.length / .5); Q = [np.array(L.interpolate(L.length * k / K).coords[0]) for k in range(K + 1)]; T_ = np.gradient(np.array(Q), axis=0); N_ = np.c_[-T_[:, 1], T_[:, 0]] / np.linalg.norm(T_, axis=1)[:, None]; Y = [max(h.gy(*q), J7_.gy(*q)) + .007 for q in Q]
        for k in range(K): a, b, a2, b2 = Q[k] + N_[k] * .06, Q[k + 1] + N_[k + 1] * .06, Q[k] - N_[k] * .06, Q[k + 1] - N_[k + 1] * .06; G.quad(*[V(p[0], y, p[1]) for p, y in ((a2, Y[k]), (b2, Y[k + 1]), (b, Y[k + 1]), (a, Y[k]))][::1 if cr2(b2 - a2, a - a2) < 0 else -1], M("#cfccc2", "slab"))
    L = LineString([(370.2, 21.64), (362.3, 18.3), (362.9, 12.5), (366.2, 5.6), (362.7, 3.6)]); K = int(L.length / .6); Q = [np.array(L.interpolate(L.length * k / K).coords[0]) for k in range(K + 1)]; T_ = np.gradient(np.array(Q), axis=0); N_ = np.c_[-T_[:, 1], T_[:, 0]] / np.linalg.norm(T_, axis=1)[:, None]; Y = [h.gy(*(q + n_ * .05)) + .012 for q, n_ in zip(Q, N_)]      # 옛 풀밭과 만나는 줄의 실금 덮기
    for k in range(K): a, b, a2, b2 = Q[k] + N_[k] * .1, Q[k + 1] + N_[k + 1] * .1, Q[k] - N_[k] * .1, Q[k + 1] - N_[k + 1] * .1; [G.quad(*[V(p[0], y, p[1]) for p, y in ((a2, Y[k]), (b2, Y[k + 1]), (b, Y[k + 1]), (a, Y[k]))][::1 if cr2(b2 - a2, a - a2) < 0 else -1], M("#6a6638", "turf"))]
    # ── 마당 살림: 초록 통, 흰 걸상 ──
    x, z = sp(4.05, -16.8); cone_(D, x, z, FL, .22, .26, .62, PL("#3f9a63"), n=12); cone_(D, x, z, FL + .62, .28, .2, .08, PL("#358554"), n=12); W.fences.append([round(x, 2), round(z, 2), .3, FL - .3, FL + 1.0])
    f = Fr(sp(7.4, -17.0), SNn, ST); [f.box(D, -.7, .7, FL + .42, FL + .46, -.24 + .1 * k, -.17 + .1 * k, PL("#eceae4"), skip="") for k in range(5)]; [f.box(D, a - .03, a + .03, FL, FL + .42, b - .03, b + .03, PL("#9aa0a4"), skip="") for a in (-.6, .6) for b in (-.18, .18)]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.7, 0), *f.uv(.7, 0))), FL - .3, FL + .9])
    x, z = sp(8.2, -16.2); D.cbox((x, FL + .006, z), (.42, .012, .42), PL("#6d7376"))
    hut(h, grass)
    # ── 앞길의 표지와 등기둥 ──
    x, z = sp(-2.2, -15.35); g = h.gy(x, z); cone_(D, x, z, g - .1, .05, .04, 3.6, PL("#33373b"), n=8); cone_(D, x, z, g + 3.45, .16, .1, .3, PL("#33373b"), n=8); cone_(D, x, z, g + 3.36, .13, .13, .1, PL("#f6efda"), n=8); W.lamps.append([round(x, 2), round(g + 3.3, 2), round(z, 2)]); W.fences.append([round(x, 2), round(z, 2), .12, round(g - .3, 2), round(g + 3, 2)])
    x, z = sp(-.95, -15.0); g = h.gy(x, z); cone_(D, x, z, g - .1, .035, .035, 2.4, PL("#93a493"), n=8); f = Fr((x, z), np.array([.12, -.99]) @ np.array([[0, -1], [1, 0]]), np.array([.55, -.83])); f = Fr((x, z), np.array([.83, .55]), np.array([.55, -.83])); f.box(D, -.55, .55, g + 1.35, g + 2.1, .035, .07, PL("#f2eef2"), skip=""); W.sign(f, 0, g + 1.83, .075, .95, .32, "← 화장실", ("#f2eef2", "#7a5aa8"), bare=True); W.sign(f, 0, g + 1.52, .075, .6, .2, "TOILET", ("#f2eef2", "#7a5aa8"), bare=True)
    # ── 꽃밭과 나무 ──
    q = np.random.default_rng(44); bi = bedN.buffer(-.7)
    for x, z, r in ((377.2, .2, .75), (378.6, .8, .8), (379.9, 1.3, .7), (383.4, 2.3, .75), (384.7, 2.9, .8), (385.6, 3.1, .6), (373.4, -2.3, .7), (371.6, -2.9, .65), (367.0, -4.2, .7)): bush_mark(D, x, h.gy(x, z) + .12, z, r, "azalea", .85)
    for x, z in h.scatter(bi, 1.5, 45, .1): q.uniform() < .7 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.4, .75), "shrub", .8)
    for x, z, s in ((375.2, -1.0, .8), (376.1, -.9, .6), (381.6, 1.2, .85), (382.5, 1.6, .55), (369.7, -3.6, .7), (365.4, -5.2, .75)): rockw(G, (x, z), s * .8, s * .6, h, q)
    h.tree(380.8, .6, 4.2, "cherry"); h.tree(374.0, -3.1, 7.5, "cherry"); h.tree(366.2, -5.2, 9.0, "zelkova")
    for x, z, H_, k in ((*sp(1.6, -22.2), 8.5, "cherry"), (*sp(11.6, -19.4), 9.0, "zelkova"), (*sp(12.6, -15.4), 4.5, "maple"), (*sp(6.5, -21.4), 9.5, "zelkova"), (363.8, 5.0, 10.0, "pine")): h.tree(x, z, H_, k)
    for x, z in h.scatter(grass.difference(unary_union([dead, hutp.buffer(1.4)])).intersection(P_([(-1, -21.6), (15, -21.6), (15, -30), (-1, -30)]).union(P_([(10.8, -12.6), (15, -12.6), (15, -30), (10.8, -30)]))), 1.7, 46, .4): q.uniform() < .6 and bush_mark(D, x, h.gy(x, z) + .08, z, q.uniform(.4, .8), "azalea" if q.uniform() < .3 else "shrub", .8)
    return h

def canopy(h, gt):
    """파란 골판 덮개 두 토막: 활처럼 살짝 굽은 판과 잿빛 갈빗대. 계단 위는 비탈지고 문 앞은 거의 평평해요"""
    G, D, W = h.W.G, h.W.D, h.W; zE, zW = ZE + .1, ZW - .45; E = lambda x: float(np.interp(x, [-.45, .6, 5.4], [gt + 2.42, gt + 2.3, TOPW + .5])) if x <= 5.4 else float(np.interp(x, [5.4, 10.2], [TOPW + .2, TOPW + .02])); K = 8
    prof = [(zE + (zW - zE) * k / K, .32 * math.sin(math.pi * (k / K) ** .85) - .3 * (k / K)) for k in range(K + 1)]; p = lambda x, k, d=0., e=None: V(*(lambda q, y: (q[0], y, q[1]))(sp(x, prof[k][0]), (E(x) if e is None else e) + prof[k][1] + d)); rb = PL("#939ba0"); up, dn = [M(c, "tarp" if "tarp" in MATS_ else "plain") for c in ("#2f69bb", "#5fb0ff")]
    for x0, x1, n in ((-.45, 5.4, 6), (5.401, 10.2, 5)):
        X = np.linspace(x0, x1, n + 1)
        for i, (a, b) in enumerate(zip(X, X[1:])):
            c = up if i % 2 else M("#2458a6", "plain")
            for k in range(K): G.quad(p(b, k), p(a, k), p(a, k + 1), p(b, k + 1), c); G.quad(p(a, k, -.012), p(b, k, -.012), p(b, k + 1, -.012), p(a, k + 1, -.012), dn)
        for i, a in enumerate(X):
            w = .07 if i in (0, n) else .045
            for k in range(K): D.beam(p(a, k, .0), p(a, k + 1, .0), w, w + .02, rb)
        [D.beam(p(x0 + .55, k, .02), p(x0 + .55, k + 1, .02), .06, .06, PL("#a9b1b5")) for k in range(K)]
        for k in (0, 3, 6, K): [D.beam(p(a, k, -.05), p(b, k, -.05), .05, .06, rb) for a, b in zip(X, X[1:])]
    for x in (-.3, 1.7, 3.45, 5.45, 7.8, 10.05):
        c = sp(x, ZW - .12); yb = FL if x > CX0 and x < CX1 else h.gy(*sp(x, ZW - .12)) if x < S0 else None; yb = yb if yb is not None else (49.5 if x > CX1 else float(np.interp(x - S0, [0, .5, 3.1], [gt + .22, gt + .16, 49.62])))
        t = E(x) - .22; G.box((c[0], yb - .1, c[1]), (.08, t - yb + .1, .08), rb) if hasattr(G, "box") else None; W.fences.append([round(c[0], 2), round(c[1], 2), .1, round(yb - .3, 2), round(yb + 1.6, 2)])

try: from dapdong_kit import MAT as MATS_
except Exception: MATS_ = {}

def hut(h, grass):
    """장애인 화장실: 길 쪽은 비바람에 바랜 회색 널벽에 문 둘과 셔터(2023년 현장 사진), 뒤쪽은 베이지 판벽에 작은 흰 창 둘과 에어컨 바깥 틀(하늘에서 찍은 사진)"""
    import park_corner as PC
    class A: Y = staticmethod(lambda *q: [0.])
    T, D_ = Mesh(), Mesh(); rec = []; old = PC.place, PC.PLAZA_.FENCES, PC.PLAZA_; PC.place = lambda dst, src, *a, **k: rec.append(src); G_ = dict(m=Mesh(), MD=Mesh(), H1=lambda *q: 0., bush=lambda *a, **k: None); nf = len(PC.PLAZA_.FENCES)
    try: PC.hut(G_, A, lambda *a, **k: None)
    finally: PC.place = old[0]; del PC.PLAZA_.FENCES[nf:]
    W = h.W; HC, u, v = np.array(sp(-1.0, -18.55)), np.array([.932, .362]), np.array([-.362, .932]); sx, sz = 4.6 / PC.HUT_L, 2.8 / PC.HUT_D; g = h.gy(*(HC - v * 1.9)) + .02; X = lambda a, y, b: V(*(lambda q: (q[0], g + y, q[1]))(HC + u * a * sx + v * b * sz)); L2, W2 = 2.3, 1.4
    for m, dst in zip(rec, (W.G, W.D)):
        o = len(dst.p); Pm = np.array(m.p, float); I = np.asarray(m.i).reshape(-1, 3); I = I[Pm[I][:, :, 1].min(1) < 3.04]; dst.p += [X(*map(float, q)) for q in m.p]; dst.c += [M([float(e) for e in q[:3]], "plain") for q in m.c]; dst.i += [o + int(k) for k in I.ravel()]
    f = Fr(HC + v * (W2 + .0), u * -1.0, v); bg = M("#c9bda9", "stucco"); lo = -1.4                              # 뒤(남쪽) 벽: 베이지 판
    f.box(W.G, -L2 + .02, L2 - .02, g + .06, g + 2.74, -.03, .035, bg, skip="d"); f.box(W.G, -L2 - .1, L2 + .1, g + lo, g + .07, -.2, .1, M("#a7a49b", "stucco"), skip="d")
    [f.box(W.D, a - .01, a + .01, g + .07, g + 2.74, .035, .042, PL("#aa9e8b"), skip="b") for a in np.arange(-L2 + .92, L2, .92)]; [f.box(W.G, e * (L2 - .02) - .05, e * (L2 - .02) + .05, g + .05, g + 2.8, -.02, .06, PL("#6d655c"), skip="d") for e in (-1, 1)]
    for a in (-1.35, 1.2): f.box(W.D, a - .3, a + .3, g + 1.85, g + 2.25, .035, .07, PL("#f0f1ee"), skip="b"); [f.box(W.D, a + e - .11, a + e + .11, g + 1.92, g + 2.18, .07, .075, PL("#5b666c"), skip="b") for e in (-.14, .14)]
    for a in (-1.25, .75):
        q = f.uv(a, .42); y = h.gy(*q); f.box(W.G, a - .4, a + .4, y + .1, y + .72, .22, .52, M("#e3e4e0", "stucco"), skip=""); f.box(W.D, a - .3, a + .14, y + .18, y + .64, .52, .53, PL("#5a6165"), skip="b"); [f.box(W.D, a - .3, a + .14, y + .2 + .08 * k, y + .212 + .08 * k, .53, .54, PL("#c9cdce"), skip="b") for k in range(6)]; [f.box(W.D, a + e - .04, a + e + .04, y - .1, y + .1, .24, .5, PL("#8d9294"), skip="") for e in (-.3, .3)]
    W.fences.append([*(round(float(e), 2) for e in (*f.uv(-1.7, .4), *f.uv(1.2, .4))), round(g - 1.6, 2), round(g + .9, 2)]); fw = Fr(HC - u * L2, v, u * -1.0); fw.box(W.G, -W2 + .02, W2 - .02, g + .06, g + 2.74, -.03, .035, bg, skip="d")
    o_ = .3; R = [(-L2 - o_, -W2 - .35), (L2 + o_, -W2 - .35), (L2 + o_, W2 + .3), (-L2 - o_, W2 + .3)]; bl = M("#2c6cb0", "stucco"); y0, y1 = g + 3.84, g + 3.14                       # 파란 골판 지붕
    q = [HC + u * a + v * b for a, b in R]; Y = [y0, y0, y1, y1]; W.G.quad(*[V(c[0], y, c[1]) for c, y in zip(q[::-1], Y[::-1])], bl); W.G.quad(*[V(c[0], y - .1, c[1]) for c, y in zip(q, Y)], PL("#4c5156"))
    for i in range(4): a, b, ya, yb = q[i], q[(i + 1) % 4], Y[i], Y[(i + 1) % 4]; W.G.quad(V(b[0], yb - .14, b[1]), V(a[0], ya - .14, a[1]), V(a[0], ya + .02, a[1]), V(b[0], yb + .02, b[1]), PL("#565b60")); W.G.quad(V(a[0], ya - .14, a[1]), V(b[0], yb - .14, b[1]), V(b[0], yb + .02, b[1]), V(a[0], ya + .02, a[1]), PL("#565b60"))
    rf = lambda b: y0 + (y1 - y0) * (b + W2 + .35) / (2 * W2 + .65) - .12; dk = PL("#23272b"); Y3 = g + 3.05; Q3 = lambda a, b, y: V(*(lambda c: (c[0], y, c[1]))(HC + u * a + v * b)); va, vb, ua = -W2 + .12, W2 - .1, L2 - .22        # 지붕 밑 유리띠: 길 쪽이 높고 뒤로 갈수록 낮아져요
    W.G.quad(Q3(ua, va, Y3), Q3(-ua, va, Y3), Q3(-ua, va, rf(va)), Q3(ua, va, rf(va)), dk); [(W.G.quad(*[Q3(e * ua, b, y) for b, y in ((va, Y3), (vb, Y3), (vb, rf(vb)), (va, rf(va)))][::e], dk)) for e in (1, -1)]; W.G.quad(Q3(-ua, vb, Y3), Q3(ua, vb, Y3), Q3(ua, vb, rf(vb)), Q3(-ua, vb, rf(vb)), PL("#565b60"))
    for k in range(8): a = -ua + 2 * ua * k / 7; W.D.beam(Q3(a, va - .02, Y3), Q3(a, va - .02, rf(va)), .05, .05, PL("#7b8285"))
    for k in range(1, 26): a = -L2 - o_ + (2 * L2 + 2 * o_) * k / 26; c, d = HC + u * a + v * (-W2 - .35), HC + u * a + v * (W2 + .3); W.D.beam(V(c[0], y0 + .012, c[1]), V(d[0], y1 + .012, d[1]), .05, .02, bl)
    fe = Fr(HC + u * L2, v * -1.0, u); W.sign(fe, .95, g + 2.2, .06, .5, .4, "48", ("#23408e", "#ffffff"), sub="제물량로232번길"); W.sign(fe, .62, g + 1.28, .06, .95, .6, "장애인 전용 화장실", ("#eeeee8", "#2a3a7c")); fn = Fr(HC - v * (W2 + .62), u, v * -1.0); W.sign(fn, 0, g + 2.62, .02, .95, .22, "장애인 화장실", ("#dfe3e6", "#24457e"), bare=True)
    c = [HC + u * a + v * b for a, b in ((-L2, -W2), (L2, -W2), (L2, W2), (-L2, W2))]; W.fences += [[*(round(float(e), 2) for e in (*c[i], *c[(i + 1) % 4])), round(g - 1.4, 2), round(g + 3, 2)] for i in range(4)]
