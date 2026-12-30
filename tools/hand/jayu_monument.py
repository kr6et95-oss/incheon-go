"""한미수교 100주년 기념탑: 여덟 장의 날, 꺼진 마당과 담, 북쪽 높은 마당과 조각, 북서쪽 나가는 계단. (2026-12-30, 구역 J8 이 불러 써요)

자리: 비탈길이 마당에 닿는 곳을 원점으로, a = 마당 안쪽(북서), b = 오른쪽(북동)인 틀에서 쟀어요. 위성사진에서 날의 밑동과 꼭대기를, OSM(way 1541064683·…691·…690)에서 마당 바깥줄과 나가는 계단을,
신문·블로그·여행 누리집 사진 열 장(구글 이미지 미리보기, 저장하지 않음)에서 담·단·조각 받침의 자리를 맞췄어요. 날 네 쌍이 네모의 네 변에 두 장씩 서서 가운데 하늘로 모여요.
높이: 비탈길 사진 석 장의 소실점(기울기 11~14 %)과 카카오 자전거 고도(광장 57 · 넓은터 65 · 기념탑 67)로 마당을 별 그림 갈림목보다 약 4 m 위에 두었어요. 날 높이는 공식 수치가 없어 사진 각도로 셈한 어림(서쪽 21 m, 동쪽 18.6 m)이에요.
어림한 것: 날 밑동의 정확한 폭, 나무에 가린 남쪽 담의 굽이, 북서쪽 디딤터와 계단의 단 수, 담 뒤 떨기나무 자리. 명판의 글은 읽히지 않아 줄로만 나타냈어요. 조각은 굵은 고리가 얽힌 생김새만 단순하게 나타냈어요."""
from cnkit import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
O = np.array([332.4, -51.2]); A, B = np.array([-.69, -.7238]), np.array([.7238, -.69]); ab = lambda a, b: tuple(map(float, O + A * a + B * b))
YC, YT, YB, HW = 60.1, 60.55, 61.95, 2.0                                       # 마당 · 북쪽 높은 마당 · 담 뒤 땅 · 담 높이(갓돌까지)
SIDE = dict(SE=lambda p, t: ab(13 - p, 2.85 + t), NE=lambda p, t: ab(13 - t, 2.85 + p), NW=lambda p, t: ab(13 + p, 2.85 - t), SW=lambda p, t: ab(13 + t, 2.85 - p))
AW, AW2, AE, AE2 = (324.5, -62.8, 21.0), (322.3, -62.7, 19.5), (325.3, -62.75, 18.6), (328.2, -62.7, 17.3)
BLADES = [("SE", 14.4, .2, 4.9, AE), ("SE", 14.4, 5.4, 10.4, AE2), ("NE", 13.7, -.8, 3.8, AE), ("NE", 13.3, 4.4, 9.1, AE2), ("NW", 14.6, 2.0, 6.3, AW), ("NW", 14.4, 6.7, 10.9, AW2), ("SW", 13.4, -1.2, 3.6, AW), ("SW", 13.0, 4.1, 8.9, AW2)]
# 마당 바깥줄(담의 앞면)과 남쪽 담
SWL = [ab(0, -1.85), ab(1.0, -6.5), ab(5.2, -9.6), ab(9.0, -9.2), ab(11.5, -7.6), ab(11.5, -4.5), ab(25.6, -4.5), ab(25.6, 1.55), ab(29.0, 1.55)]
NEL = [ab(0, 1.85), ab(.5, 1.95), ab(.5, 10.3), ab(14.5, 10.3), ab(14.5, 13.9), (337.5, -76.1)]
NWL = [(337.5, -76.1), (333.9, -80.6), (315.4, -80.0)]                          # 북쪽 낮은 담
ST_B, ST_T = (306.5, -86.9), (308.7, -82.2)                                    # 나가는 계단: 아래 · 위
PAD = [(315.4, -80.0), (311.0, -83.2), (309.9, -82.8), (307.2, -81.5), (305.0, -80.3), (305.2, -75.0), ab(29.0, 1.55)]
COURT = Polygon([ab(-.6, -1.6), *SWL[:8], ab(19.5, 1.5), ab(11.9, 1.5), ab(11.9, 10.3), *NEL[:3][::-1], ab(-.6, 1.6)]).buffer(0)
TERR = Polygon([ab(11.9, 1.5), ab(19.5, 1.5), ab(25.6, 1.5), ab(29.0, 1.55), *PAD[::-1][1:-1], *NWL[::-1], ab(14.5, 13.9), ab(14.5, 10.3), ab(11.9, 10.3)]).buffer(0)
STEP_ = [Polygon([ab(19.5, 1.5), ab(25.6, 1.5), ab(25.6, 2.55), ab(19.5, 2.55)]), Polygon([ab(11.9, 5.5), ab(12.95, 5.5), ab(12.95, 10.3), ab(11.9, 10.3)])]      # 단이 놓이는 자리(바닥은 마당 높이)
COURT, TERR = unary_union([COURT, *STEP_]).buffer(.005).buffer(-.005), TERR.difference(unary_union(STEP_))
FOOT = [Polygon([SIDE[s](p + .22, t0 - .25), SIDE[s](p + .22, t1 + .25), SIDE[s](p - 1.4, t1 + .25), SIDE[s](p - 1.4, t0 - .25)]) for s, p, t0, t1, _ in BLADES]
def hx(c): return [int(c[i:i + 2], 16) for i in (1, 3, 5)]
def mx(a, b, k, j=0.): return "#%02x%02x%02x" % tuple(int(np.clip((p + (q - p) * k) * (1 + j), 0, 255)) for p, q in zip(hx(a), hx(b)))
def face(G, D, P0, P1, T0, T1, rg, base, var, rows, cols, line=None, diag=False, stag=False, w=.03):
    """밑변 P0–P1 에서 꼭대기 T0–T1 로 좁아지는 판: 칸마다 빛깔을 조금씩 달리하고, line 이면 줄눈(가로·세로, diag 면 엇갈린 빗줄)"""
    P0, P1, T0, T1 = (np.array(v, float) for v in (P0, P1, T0, T1)); n = np.cross(P1 - P0, T0 - P0); n /= np.linalg.norm(n); ts = np.linspace(0, 1, rows + 1) ** .92; pt = lambda a, t: (P0 + (P1 - P0) * a) * (1 - t) + (T0 + (T1 - T0) * a) * t
    for j in range(rows):
        t0, t1 = ts[j], ts[j + 1]; rowc = rg.uniform(0, .8); m = max(1, cols if j < rows * .7 else cols // 2); e = np.linspace(0, 1, m + 1); e = np.r_[0, np.clip(e[1:-1] + (.5 / m if stag and j % 2 else 0), 0, 1), 1] if stag else e
        for u, v in zip(e, e[1:]): c = PL(mx(base, var, min(1, max(0, rowc * .5 + rg.uniform(0, .6))), rg.uniform(-.07, .07))); G.quad(V(*pt(u, t0)), V(*pt(v, t0)), V(*pt(v, t1)), V(*pt(u, t1)), c)
    if not line: return
    c = PL(line)
    def seg(a, b): d = b - a; s = np.cross(n, d / (np.linalg.norm(d) + 1e-9)) * w / 2; o = n * .02; D.quad(V(*(a - s + o)), V(*(b - s + o)), V(*(b + s + o)), V(*(a + s + o)), c)
    for j in range(1, rows): seg(pt(0, ts[j]), pt(1, ts[j]))
    if diag:
        for k in range(1, cols): seg(pt(k / cols, 0), pt(k / cols, .95))
        for j in range(rows - 2):
            for k in range(cols): a0, a1 = (k / cols, (k + 1) / cols) if (j + k) % 2 == 0 else ((k + 1) / cols, k / cols); seg(pt(a0, ts[j]), pt(a1, ts[j + 1]))
def blades(h):
    """날: 마당 쪽은 짙은 녹흑색 판에 흰 줄눈, 바깥쪽은 바랜 구리판(옅은 풀빛·청록), 옆은 좁은 청록 면"""
    G, D = h.W.G, h.W.D; rg = np.random.default_rng(1982)
    for i, (s, p, t0, t1, (x, z, H)) in enumerate(BLADES):
        f = SIDE[s]; y = YB - .5; P = lambda p_, t_, yy=y: np.array([f(p_, t_)[0], yy, f(p_, t_)[1]]); I0, I1, X0, X1 = P(p - 1.15, t0), P(p - 1.15, t1), P(p, t0), P(p, t1); cen = np.array(ab(13, 2.85)); tip = np.array([x, YC + H, z]); out = (X0 + X1) / 2 - (I0 + I1) / 2; out /= np.linalg.norm(out); lat = (X1 - X0) / np.linalg.norm(X1 - X0)
        TI0, TI1, TX0, TX1 = tip - lat * .05, tip + lat * .05, tip + out * .16 - lat * .05, tip + out * .16 + lat * .05; west = s in ("NW", "SW"); inner = lambda q, r, a, b: (q, r, a, b) if np.cross(r - q, a - q) @ -out > 0 else (r, q, b, a); outer = lambda q, r, a, b: (q, r, a, b) if np.cross(r - q, a - q) @ out > 0 else (r, q, b, a)
        face(G, D, *inner(I0, I1, TI0, TI1), rg, "#23322c", "#30463e", 24, 6, "#93a59c", True); face(G, D, *outer(X0, X1, TX0, TX1), rg, "#93bba4" if west else "#a8bd9c", "#bfd2b6" if west else "#cdd5b4", 20, 5, "#7f9180", stag=True, w=.035)
        for q0, q1, a, b, dr in ((I0, X0, TI0, TX0, -lat), (I1, X1, TI1, TX1, lat)): v = (q0, q1, a, b) if np.cross(q1 - q0, a - q0) @ dr > 0 else (q1, q0, b, a); face(G, D, *v, rg, "#6c9988", "#a3b9a6", 14, 1, "#3f7466", w=.03)
        g = FOOT[i]; c = M("#bdb8ad", "stone"); fr = Fr(np.array(f(p - .59, (t0 + t1) / 2)), np.array([lat[0], lat[2]]), np.array([out[0], out[2]])); fr.box(G, -(t1 - t0) / 2 - .25, (t1 - t0) / 2 + .25, YB - .6, YB + .1, -.81, .81, c, skip="")
def bronze(h, x, z, y, s=1.0, yaw=.6):
    """굵은 고리가 얽힌 검은 청동 조각(높이 약 2 m)"""
    G = h.W.G; k = 16; c0, c1, c2 = "#26282a", "#3c4043", "#6d7376"; cs, sn = math.cos(yaw), math.sin(yaw); o = lambda p: V(x + s * (p[0] * cs + p[2] * sn), y + s * p[1], z + s * (-p[0] * sn + p[2] * cs))
    def limb(P, n=9):
        P = np.array(P, float); Z = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); R = []
        for i in range(len(P) - 1):
            for t in np.arange(n) / n: a, b, c, d = Z[i:i + 4]; R.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        R = np.array(R + [P[-1]]); cap = []
        for e, t, sg in ((R[0], R[0] - R[1], 1), (R[-1], R[-1] - R[-2], -1)): t = t[:3] / np.linalg.norm(t[:3]); cap.append([np.r_[e[:3] + t * e[3] * math.sin(a), e[3] * math.cos(a)] for a in ((1.45, 1.1, .7, .35) if sg > 0 else (.35, .7, 1.1, 1.45))])
        R = np.vstack([cap[0], R, cap[1]]); T = np.gradient(R[:, :3], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (.3, .2, 1.)); rows = []
        for p, d in zip(R, T): u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); rows.append([p[:3] + p[3] * (math.cos(a) * u + math.sin(a) * v) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
        for P_, Q_ in zip(rows, rows[1:]):
            for j in range(k): q = (P_[j], P_[(j + 1) % k], Q_[(j + 1) % k], Q_[j]); nn = np.cross(q[1] - q[0], q[3] - q[0]); up = nn[1] / (np.linalg.norm(nn) + 1e-9); G.quad(*[o(p) for p in q], PL(mx(c1, c2, up) if up > 0 else mx(c1, c0, -up)))
    limb([(-.70, 1.10, .0, .20), (-.62, 1.55, .0, .24), (-.20, 1.86, -.02, .25), (.30, 1.74, -.06, .26), (.52, 1.30, -.08, .30), (.40, .86, -.08, .34)])
    limb([(-.36, 1.16, .28, .20), (.02, 1.02, .32, .30), (.42, .80, .30, .36), (.80, .50, .24, .32), (1.02, .30, .16, .28)])
    limb([(-.92, .98, .04, .24), (-.98, .62, .05, .26), (-.72, .36, .06, .34), (-.28, .36, .04, .38), (.16, .38, -.04, .36), (.60, .32, -.12, .30)])
def levels(h):
    ct = h.level(COURT.intersection(h.Z), YC, fit=False); tr = h.level(TERR.difference(COURT).intersection(h.Z), YT, fit=False); return ct, tr
def floors(h, ct, tr):
    h.add("stone", tr, on=tr, col="#bab6ad", mat="sqslab"); h.add("stone", ct, on=ct, col="#a9a69e", mat="sqslab")
def build(h, tw):
    from paeru_jayu1 import hedge
    G, D, W = h.W.G, h.W.D, h.W; GR, CP = "#b9b4aa", "#bdb9ae"; ctr = ab(13, 2.85)
    out_ = lambda L: tw(L, ctr) * -1
    def wal(L, top, y0, th=.4, to=None): h.wall(L, top, GR, mat="gran", th=th, side=tw(L, to) if to else out_(L), y0=y0, capc=CP, capw=.05, caph=.16, step=1.3)
    L = LineString(SWL); d5 = L.project(Point(SWL[7])); wal(SWL[:8], lambda v: YC + HW - .16 - .3 * float(np.clip(1 - v / 2.5, 0, 1)), YC - .5); wal(SWL[7:], YC + HW - .16, YC - .5); wal(NEL[:3], lambda v: YC + HW - .16 - .3 * float(np.clip(1 - v / 2.5, 0, 1)), YC - .5); wal(NEL[2:4], YC + HW - .16, YC - .5); wal(NEL[3:5], YC + HW - .16, YC - .5); wal(NEL[4:], [YC + HW - .16, YT + .9], YT - .5)
    wal(NWL, YT + .42, YT - .5, .35); q = PAD[::-1]; wal([q[0], q[1]], [YC + HW - .16, YT + 1.0], YT - .6, .35, (309, -71)); wal([q[1], q[2], q[3]], YT + .4, YT - .6, .3); wal([PAD[0], PAD[1]], YT + .42, YT - .6, .35)
    # 단: 왼쪽 세 단, 오른쪽 세 단, 튀어나온 받침
    for a, b, w in ((ab(22.55, 1.5), ab(22.55, 2.55), 6.1), (ab(11.9, 7.9), ab(12.95, 7.9), 4.8)): f_ = h.flight(a, b, w, YC, YT, 3, col="#b3afa6", mat="sqslab"); [f_.box(D, -w / 2, w / 2, YC + .15 * (k + 1) - .03, YC + .15 * (k + 1) + .004, .35 * k - .006, .35 * k + .06, PL("#cfcbc1"), skip="") for k in range(3)]
    bl = Fr(np.array(ab(15.7, 4.0)), A, B); h.walls += [LineString([ab(11.9, 1.5), ab(19.5, 1.5)]), LineString([ab(11.9, 1.5), ab(11.9, 5.5)]), LineString([ab(11.9, 5.5), ab(12.95, 5.5)]), LineString([ab(19.5, 1.5), ab(19.5, 2.55)])]
    gc = M("#b4b0a6", "stone"); bl.box(G, -3.8, 3.8, YC - .4, YT + .015, -2.5, 1.5, gc, skip=""); s = Fr(np.array(ab(17.1, 4.5)), A, B); s.box(G, -1.35, 1.35, YT, YT + .16, -1.35, 1.35, M("#c2beb4", "stone"), skip=""); bronze(h, *ab(17.1, 4.5), YT + .14, 1.0, 1.0); c = ab(17.1, 4.5); W.fences.append([round(c[0], 2), round(c[1], 2), .95, round(YT, 2), round(YT + 2, 2)])
    # 명판 둘: 검은 돌판에 글줄
    for (a, b), t, n in ((ab(25.6, -2.6), B, -A), (ab(8.6, 10.3), A, -B)):
        f = Fr(np.array((a, b)), t if cr2(t, n) > 0 else -t, n); y = YC + 1.05; f.box(G, -1.27, 1.27, y - .55, y + .55, -.02, .035, M("#4b4e50", "stone"), skip="b")
        for k in (-1, 1):
            f.box(D, k * .63 - .59, k * .63 + .59, y - .5, y + .5, .03, .05, PL("#1f2325"), skip="b"); f.box(D, k * .63 - .16, k * .63 + .16, y + .34, y + .42, .05, .056, PL("#8c9396"), skip="b")
            for j in range(9): w = .5 - .12 * ((j * 7 + k) % 3 == 0) * 1.0; f.box(D, k * .63 - .5, k * .63 - .5 + 2 * w * (1 if j < 8 else .5), y + .22 - j * .075, y + .235 - j * .075, .05, .055, PL("#7d8487"), skip="b")
    # 나가는 계단(북서)
    h.flight(ST_B, ST_T, 3.0, 57.8, YT, 17, col="#b5b1a7", mat="stone"); t = np.array(ST_T) - np.array(ST_B); t /= np.hypot(*t); m = np.array([-t[1], t[0]])
    for k in (-1, 1): Lk = [tuple(np.array(ST_B) - t * .25 + m * k * 1.5), tuple(np.array(ST_T) + m * k * 1.5)]; l_ = LineString(Lk).length; h.wall(Lk, lambda v, l_=l_: 57.8 + (YT - 57.8) * min(1, max(0, v / l_)) + .16, M("#b0aca2", "stucco"), y0=56.6, th=.28, side=tw(LineString(Lk), ST_B if 0 else tuple((np.array(ST_B) + np.array(ST_T)) / 2 + m * k * 4)), step=.8)
    for k in (-1, 1): P_ = [tuple(np.array(ST_B) + m * k * 1.55), tuple(np.array(ST_T) + m * k * 1.55)]; h.rail(P_, .95, "#8f979b", 1.7, 2, .05, y=lambda v: 57.8 + (YT - 57.8) * min(1, v / 5.1))
    blades(h)
    # 담 위 뒤쪽의 회양목 줄(사진)
    off = lambda L, d: list(LineString(L).parallel_offset(d, "left" if Point(LineString(L).parallel_offset(d, "left").centroid).distance(Point(ctr)) > LineString(L).centroid.distance(Point(ctr)) else "right", join_style=2).coords)
    for L_ in (SWL[1:5], [ab(12.8, -4.5), ab(25.0, -4.5)], [ab(.5, 4.0), ab(.5, 10.3)], NEL[2:4], NWL): hedge(h, off(L_, .85), .62, .5, .46, "shrub")
