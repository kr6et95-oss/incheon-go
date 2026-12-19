"""답동성당(1937년 모습, 사적) 본체를 코드로 짓습니다. (AI 생성 아님, 2026-12-19 두 번째 판)

치수: 국가유산청 실측 도면(정면·배면·종단면·횡단면)을 눈으로 재고, 위키미디어 공용·인천투어 사진, 항공사진으로 맞췄어요.
      (도면·사진은 재는 데만 썼고 그림을 옮겨 담지 않았어요.) 십자가 끝 34.6 m, 몸통 길이 35.9 m + 다각형 제단부, 폭 15.8 m.
좌표: u = 정면(서쪽 벽 바깥면, u=0)에서 제단 쪽(동쪽), v = 남쪽(정면에서 볼 때 오른쪽), y = 위. y = 0 은 문 앞 화강석 단, 안쪽 바닥은 FLOOR.

build() → out(바깥), inner(안쪽·걷는 곳), ceil(천장·매단 등, 걷기 지도 밖), art(색유리 판), lamps(밤 불빛), spots(자리)
"""
import math
import numpy as np
from glbkit import Mesh
from dapdong_kit import *

FLOOR = 0.72                                       # 안쪽 바닥(문턱) — 문 앞 네 단 위
HW, T = 7.40, 0.50                                 # 옆벽 바깥면 반폭, 벽 두께 (부벽 끝 7.9)
EAVE, RIDGE = 8.85, 16.60                           # 처마 · 용마루 (지붕 45°: y = 16.6 − |v|)
GE = 35.85                                         # 동쪽 박공벽 바깥면
BAY = 3.49; EDGES = [round(GE - BAY * k, 2) for k in range(11)][::-1]        # 칸 금 u: 0.95 … 35.85
TALL = [2.62, 6.19, 9.67, 13.16, 16.65, 20.14, 27.12, 30.61]               # 긴 창 가운데 u
OCUL = [23.63, 34.10]                              # 둥근 창(문간·곁방 위)
COLS_U = EDGES[2:10]                               # 안쪽 기둥 u: 7.93 … 32.36
COL_V = 3.20                                       # 기둥 줄 |v|
CU, HPL, HPM, HPT, HR = 1.67, 2.77, 2.66, 2.55, 2.42        # 종탑 가운데 u, 모서리 기둥 바깥 반폭(아래·가운데·위), 오목한 벽 반폭
PW = 0.98                                          # 종탑 모서리 기둥 폭
TUR = (0.55, 6.60)                                 # 작은 탑 가운데 (u, |v|)
AC, AR = 38.60, 4.965                              # 제단부(반팔각) 중심 u, 외접 반지름
AE = 12.25                                         # 제단부 처마
APSE = [(AC + AR * math.cos(math.radians(a)), AR * math.sin(math.radians(a))) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)]
RING = [(32.40, -7.4), (32.40, -9.80), (42.0, -9.80), (47.60, -3.90), (47.60, 3.90), (42.0, 9.80), (32.40, 9.80), (32.40, 7.4)]   # 제단부를 두른 낮은 곁방
RE = 4.65                                          # 곁방 처마
LOFT, LOFT_U = 5.90, 11.42                          # 성가대석 바닥, 난간 u
SANCT = FLOOR + 0.54


# ═══════════════════════════ 바깥 ═══════════════════════════
def church_door(m, F, tc, w, y0, yt, d, opened=0):
    """두 짝 나무문: 세로 널 네 장씩 + 가운데 가로대. opened = 안으로 활짝 연 문."""
    h = w / 2; H = yt - y0
    for s in (-1, 1):
        if opened:                                                              # 안쪽으로 젖힌 문짝(문설주에 붙음)
            t = tc + s * (h - .05); a, b = sorted((t - .035, t + .035)); F.box(m, a, b, y0 + .03, yt - .03, d - h + .06, d - .02, COL["door"])
            for k in range(3):
                q = d - .12 - (h - .24) * k / 3; a2, b2 = sorted((t - s * .035, t - s * .055)); e = (h - .3) / 3
                for ya, yb in ((y0 + .25, y0 + H * .46), (y0 + H * .52, yt - .22)): F.box(m, a2, b2, ya, yb, q - e + .04, q - .03, COL["door2"])
            continue
        a, b = sorted((tc + s * .012, tc + s * (h - .01))); F.box(m, a, b, y0 + .02, yt, d - .06, d, COL["door"])
        pw = (b - a - .16) / 4
        for k in range(4):                                                       # 세로 널 홈
            ta = a + .08 + pw * k
            for ya, yb in ((y0 + .22, y0 + H * .45), (y0 + H * .53, yt - .16)): F.box(m, ta + .025, ta + pw - .025, ya, yb, d, d + .022, COL["door2"] if k % 2 else tint(COL["door2"], .07))
        F.box(m, a, b, y0 + H * .465, y0 + H * .515, d, d + .03, COL["door_fr"])
        hx = tc + s * .10; F.box(m, hx - .018, hx + .018, y0 + 1.0, y0 + 1.28, d + .02, d + .06, COL["iron"])
        for yy in (y0 + .35, y0 + H * .5, yt - .3): F.box(m, tc + s * (h - .02) - .03, tc + s * (h - .02) + .03, yy - .07, yy + .07, d, d + .035, COL["iron"])


def fanlight(m, F, tc, r, y, d, n=9):
    """문 위 부챗살창: 가로대 + 반원 안에 세로 살(나무)과 흐린 유리."""
    pts = [F.p(tc + r * math.cos(a), y + .13 + r * math.sin(a), d - .04) for a in np.linspace(0, math.pi, 17)] + [F.p(tc - r, y, d - .04), F.p(tc + r, y, d - .04)]
    fan(m, pts, COL["slat"]); F.box(m, tc - r, tc + r, y, y + .15, d - .05, d + .04, COL["transom"])
    for k in range(n + 1):
        t = tc - r + 2 * r * k / n; hh = math.sqrt(max(r * r - (t - tc) ** 2, 0.0))
        if hh > .06: F.box(m, t - .035, t + .035, y + .15, y + .13 + hh, d - .04, d + .03, COL["door"])
    arch_ring(m, F, tc, y + .13, r - .09, r, d - .05, d + .05, COL["door_fr"], 14)


def stone_window(m, F, o, ring, dep, mull=(2, 5), apron=None, n=5, glass_d=-.20):
    """돌 테를 두른 아치 창: 앞으로 나온 네모 돌판(위는 반원) + 안쪽 쇠시리 + 물결 앞치마."""
    c = COL["trim"]; h = o["w"] / 2; tc = o["t"]
    arch_ring(m, F, tc, o["ys"], h, h + ring, -.02, dep, c, 14, jamb=o["yb"], side=COL["trim_sh"])
    arch_ring(m, F, tc, o["ys"], h + ring, h + ring + .07, 0, dep * .5, COL["trim_sh"], 14, jamb=o["yb"])
    mould(m, F, tc, o["ys"], h + .015, dep * .5, .035, COL["trim2"], o["yb"], 12, 6)
    if apron is not None:
        F.box(m, tc - h - ring, tc + h + ring, o["yb"] - apron * .45, o["yb"], 0, dep, c, skip=("bottom",))
        scallop(m, F, tc - h - ring, tc + h + ring, o["yb"] - apron * .45, apron * .55, 0, dep, n, c)
    F.box(m, tc - h - .02, tc + h + .02, o["yb"] - .05, o["yb"] + .02, -.2, dep + .03, COL["trim2"])
    window_glass(m, F, o, glass_d, mull=mull)


def west_bays(o, mi, ART):
    """정면 양옆 칸: 옆문(아치 + 네모 테) · 아치 창 · 계단 무늬 박공."""
    F = front_at(0.0)
    rake = lambda t: RIDGE + .30 - abs(t - 20.0)
    for s in (-1, 1):
        a, b = sorted((20 + s * 2.45, 20 + s * 5.95)); tc = 20 + s * 4.28
        door = arch_op(tc, 1.60, FLOOR - .02, 3.16, sill=False); win = arch_op(tc, 1.08, 6.40, 8.46)
        wall(F, o, None, a, b, 0, rake, T + .2, [arch_op(tc, 2.18, FLOOR - .02, 3.16, sill=False, thk=.26), win], COL["brick"], None, COL["trim_sh"], inner=False)      # 바깥 구멍은 쇠시리만큼 넓게
        wall(F, o, mi, a, b, 0, 11.0, T + .2, [door, win], None, COL["plaster"], COL["trim_sh"], outer=False)
        lo, hi = tc - 1.42, tc + 1.42                                             # 아래 화강석(문설주 높이까지)과 네모 테 안 벽돌
        for x0, x1 in ((a, tc - 1.28), (tc + 1.28, b)): F.box(o, x0, x1, 0, 3.22, 0, .05, COL["ashlar"])
        for x0, x1 in ((a, lo), (hi, b)): F.box(o, x0, x1, 3.22, 4.86, 0, .05, COL["ashlar"])
        for x in (lo, hi): F.box(o, x - .08, x + .08, 3.22, 4.86, 0, .13, COL["trim"])
        F.box(o, a, b, 4.86, 5.02, 0, .13, COL["trim"], top=COL["moss"]); F.box(o, lo, hi, 4.80, 4.86, 0, .08, COL["trim_sh"])
        # 문 아치: 세 겹 쇠시리 (안쪽으로 물러나요)
        for r0, r1, d0, d1, c in ((.80, .93, -.26, -.14, COL["trim"]), (.93, 1.09, -.14, -.02, COL["trim2"]), (1.09, 1.28, -.02, .12, COL["trim"])):
            arch_ring(o, F, tc, 3.16, r0, r1, d0, d1, c, 16, jamb=0.0, side=COL["trim_sh"])
        mould(o, F, tc, 3.16, 1.09, .01, .045, COL["trim2"], .25, 16); mould(o, F, tc, 3.16, .93, -.12, .04, COL["trim2"], .25, 16)
        F.box(o, tc - 1.30, tc - .80, 3.06, 3.18, -.14, .15, COL["trim2"]); F.box(o, tc + .80, tc + 1.30, 3.06, 3.18, -.14, .15, COL["trim2"])
        church_door(o, F, tc, 1.60, FLOOR, 3.04, -.30, opened=1 if s > 0 else 0); fanlight(o, F, tc, .80, 3.04, -.30)
        F.box(o, tc - .80, tc + .80, 0, FLOOR, -T - .2, .0, COL["step"])            # 문턱 돌
        for k in range(3): F.box(o, tc - 1.28, tc + 1.28, 0, FLOOR * (3 - k) / 4, -.02, .30 * (k + 1), COL["step"])                 # 문 앞 세 단
        stone_window(o, F, win, .30, .10, mull=(1, 4), apron=.42, n=4); reveal_in(mi, F, win, -T - .204, -.25, COL["plaster"])
        ART.append(art_for(F, win, T + .2, "nave%d" % (1 if s < 0 else 4)))
        ta, tb = (20 + s * 5.80, 20 + s * 2.60)                                    # 비스듬한 갓돌(세 겹 쇠시리)과 매달린 돌 손가락: 작은 탑 → 종탑
        for (dy0, dy1, dd, c) in ((-.02, .16, .30, COL["moss"]), (-.20, -.02, .22, COL["trim"]), (-.42, -.20, .15, COL["trim2"])):
            p0, p1 = F.p(ta, rake(ta) + dy0, 0), F.p(tb, rake(tb) + dy0, 0)
            obox(o, p0 + V3(.45, 0, 0), V3(-.45 - dd, 0, 0), (0, dy1 - dy0, 0), p1 - p0, c)
        x0, x1 = sorted((ta, tb)); rake_fingers(o, F, x0, x1, lambda t: rake(t) - .42, 8, None, 0, .13, COL["trim2"], hang=.50)


def turret(o, s, LAMPS):
    """정면 양 끝 작은 팔각 탑: 쌓은 돌 아래몸 · 벽돌 몸 · 길쭉한 감실 · 돌 처마 · 흰 기둥 등탑."""
    cu, cv = TUR[0], s * TUR[1]; A = oct_ring(cu, cv, .90, 0); rot = math.pi / 8
    lathe_r(o, cu, cv, [(.98, -.3), (.98, .42), (.94, .50), (.92, 4.42), (.97, 4.46), (.97, 4.60), (.90, 4.72)],
            [COL["ashlar2"], COL["trim"], COL["ashlar"], COL["trim"], COL["trim2"], COL["moss"]], 8, rot)
    lathe_r(o, cu, cv, [(.885, 4.6), (.885, 11.12)], COL["brick"], 8, rot, ycap=False)
    for k in range(8):
        a, b = A[k], A[(k + 1) % 8]; F = WF((a[0], a[2]), (b[0], b[2]), (cu, cv)); nu, nv = F.n
        if nu > .5 or (nv * s < -.5 and nu > -.5): continue                          # 지붕·박공에 묻히는 면
        mid = nu < -.9 or abs(nv) > .9
        niche(o, F, F.L / 2, .40, 7.95 if mid else 8.25, 10.0, -.015, .055, COL["trim2"], COL["brick_dk"], peak=.26, rim=.10, brim=.035)
        scallop(o, F, 0, F.L, 10.95, .50, -.015, .07, 2, COL["trim"], pend=.34)
        F.box(o, 0, F.L, 10.93, 11.10, -.015, .07, COL["trim"])
    lathe_r(o, cu, cv, [(.93, 11.06), (1.02, 11.20), (1.02, 11.36), (1.12, 11.48), (1.12, 11.62), (.98, 11.70)], [COL["trim_sh"], COL["trim"], COL["trim_sh"], COL["trim2"], COL["moss"]], 8, rot)
    lantern(o, cu, cv, 11.74, 1.0, 1.42, .40, .30, ([(1.0, 0), (1.03, .14), (1.0, .32), (.86, .56), (.62, .76), (.36, .90), (.22, 1.0)], 1.50), .74, .115,
            [(.24, 0), (.20, .10), (.13, .30), (.11, .42), (.22, .50), (.24, .58), (.12, .68), (.04, .74)], cr_n=9)
    LAMPS.setdefault("turret", []).append([cu, 12.6, cv])
    F = side_at(s, HW); t0, t1 = 20 + .18, 20 + 1.0                                # 바깥 모서리 부벽(옆벽 쪽): 벽돌 + 돌 어깨 세 번
    F.box(o, t0, t1, -1.6, 4.6, 0, .58, COL["ashlar"]); setoff(o, F, t0, t1, 4.6, .58, .46, .24, COL["trim"])
    F.box(o, t0, t1, 4.6, 6.9, 0, .46, COL["brick"]); setoff(o, F, t0, t1, 6.9, .46, .30, .26, COL["trim"])
    F.box(o, t0, t1, 6.9, 8.6, 0, .30, COL["brick"]); setoff(o, F, t0, t1, 8.6, .30, .0, .34, COL["trim"])


def tower_faces():
    """종탑 네 면의 틀(오목한 벽 면 기준): (이름, WF, 가운데 t)"""
    return [("w", front_at(CU - HR), 20.0), ("n", side_at(-1, HR), 20.0 + CU), ("s", side_at(1, HR), 20.0 + CU), ("e", back_at(CU + HR), 20.0)]


def portal_zone(o, F, tc, dp):
    """정문: 네 겹으로 물러나는 아치와 가는 기둥 · 막힌 아케이드 · 양옆 쌓은 돌 기둥."""
    BD, TR, T2, TS = COL["brick_dk"], COL["trim"], COL["trim2"], COL["trim_sh"]
    for r0, r1, d0, d1, c in ((.95, 1.10, -.46, -.30, TR), (1.10, 1.26, -.30, -.14, T2), (1.26, 1.42, -.14, .02, TR), (1.42, 1.60, .02, .20, T2)):
        arch_ring(o, F, tc, 3.85, r0, r1, d0, d1, c, 20, jamb=0.0, side=TS)
    for r, d in ((1.10, -.26), (1.26, -.10), (1.42, .06)): mould(o, F, tc, 3.85, r, d, .055, T2, None, 20, 8)
    for s in (-1, 1):
        for r, d in ((1.11, -.25), (1.27, -.09), (1.43, .07)): p = F.p(tc + s * r, 0, d); colonnette(o, p[0], p[2], .30, 3.80, .058, T2, 8)
        a, b = sorted((tc + s * .95, tc + s * 1.62)); F.box(o, a, b, 3.76, 3.90, -.30, .23, T2); F.box(o, a, b, 0, .30, -.30, .23, COL["ashlar2"])
    arch_ring(o, F, tc, 3.85, 1.60, 1.72, .02, .27, TR, 20, side=TS)
    church_door(o, F, tc, 1.90, FLOOR, 3.66, -.50, opened=1); fanlight(o, F, tc, .95, 3.66, -.50, 11)
    for k in range(3): F.box(o, tc - 1.60, tc + 1.60, 0, FLOOR * (3 - k) / 4, -.3, .30 * (k + 1) + .02, COL["step"])
    F.box(o, tc - .95, tc + .95, 0, FLOOR, -1.25, .0, COL["step"])
    # 막힌 아케이드: 돌 갈비 일곱 사이 벽돌 홈 여섯 (정문 아치 위로 내려와요)
    ys_ = lambda t: 3.85 + math.sqrt(max(1.68 ** 2 - (t - tc) ** 2, 0.0))
    F.box(o, tc - 1.62, tc + 1.62, 7.22, 7.36, 0, .25, TR, top=COL["moss"]); F.box(o, tc - 1.62, tc + 1.62, 7.02, 7.22, 0, .17, T2)
    n = 6; sp_ = 3.10 / n
    for k in range(n + 1): t = tc - 1.55 + sp_ * k; F.box(o, t - .085, t + .085, ys_(t) - .05, 7.04, 0, .15, TR)
    for k in range(n):
        t = tc - 1.55 + sp_ * (k + .5); r = sp_ / 2 - .085; yb = min(ys_(t - r), ys_(t + r)) - .04; ya = 6.62
        o.quad(F.p(t - r, yb, .02), F.p(t + r, yb, .02), F.p(t + r, 7.04, .02), F.p(t - r, 7.04, .02), BD)
        g = lambda x: ya + .30 * (1 - abs(x - t) / r)
        for j in range(4):                                                        # 홈 위 뾰족한 머리
            x0, x1 = t - r + 2 * r * j / 4, t - r + 2 * r * (j + 1) / 4
            o.quad(F.p(x0, g(x0), .10), F.p(x1, g(x1), .10), F.p(x1, 7.04, .10), F.p(x0, 7.04, .10), T2); o.quad(F.p(x0, g(x0), .02), F.p(x1, g(x1), .02), F.p(x1, g(x1), .10), F.p(x0, g(x0), .10), TS)
    for s in (-1, 1):                                                            # 양옆 쌓은 돌 기둥(비스듬한 갓) · 그 옆 낮은 돌 띠
        a, b = sorted((tc + s * 1.60, tc + s * 2.50)); F.box(o, a, b, -.3, .5, -.4, dp + .32, COL["ashlar2"], top=COL["moss"]); F.box(o, a + .03, b - .03, .5, 4.75, -.4, dp + .24, COL["ashlar"])
        F.box(o, a, b, 4.66, 4.75, 0, dp + .28, TR); o.quad(F.p(a, 4.75, dp + .28), F.p(b, 4.75, dp + .28), F.p(b, 5.35, dp), F.p(a, 5.35, dp), COL["moss"])
        for t in (a, b): o.quad(F.p(t, 4.75, 0), F.p(t, 4.75, dp + .28), F.p(t, 5.35, dp), F.p(t, 5.35, 0), TR)
        niche(o, F, tc + s * 2.05, .74, 5.72, 8.02, dp - .02, dp + .15, T2, BD, peak=.50, rim=.14, brim=.11)                         # 돌기둥 위 감실
        F.box(o, *sorted((tc + s * 1.66, tc + s * 2.44)), 5.30, 5.74, dp, dp + .17, TR)
        a, b = sorted((tc + s * 2.50, tc + s * 3.02)); F0 = front_at(0.0); F0.box(o, a, b, 0, 4.60, 0, .35, COL["ashlar"]); setoff(o, F0, a, b, 4.60, .35, .0, .42, TR)
        Fs = side_at(s, HPL); Fs.box(o, 20 + CU - HPL, 20.0, 0, 4.75, -.3, .01, COL["ashlar"])                                           # 정면보다 나온 탑 옆면


def rose_window(o, F, tc, yc):
    TR, T2, TS = COL["trim"], COL["trim2"], COL["trim_sh"]
    ring_band(o, F, tc, yc, 1.15, 1.62, 0, .14, TR, 36); ring_band(o, F, tc, yc, 1.30, 1.36, .14, .165, T2, 36)
    fan(o, [F.p(tc + 1.15 * math.cos(a), yc + 1.15 * math.sin(a), -.22) for a in np.linspace(0, 2 * math.pi, 37)[:-1]], COL["glass"])
    P = lambda r, x: (tc + r * math.cos(x), yc + r * math.sin(x)); h = math.pi / 8
    for k in range(8):                                                           # 여덟 꽃잎: 마름모로 갈라지는 돌살
        a = math.pi / 2 + k * math.pi / 4
        for (r0, a0, r1, a1) in ((.20, a, .62, a + h * .92), (.20, a, .62, a - h * .92), (.62, a + h * .92, 1.15, a), (.62, a - h * .92, 1.15, a), (.62, a + h * .92, .62, a + h * 1.08)):
            x0, y0 = P(r0, a0); x1, y1 = P(r1, a1); tube(o, [F.p(x0, y0, -.13), F.p(x1, y1, -.13)], .038, T2, 5)
    ring_band(o, F, tc, yc, .13, .23, -.20, -.07, T2, 16); ring_band(o, F, tc, yc, 1.08, 1.16, -.2, -.05, T2, 32)
    A = np.linspace(math.radians(-4), math.radians(184), 25)                        # 위를 덮는 물끊기 아치
    for a0, a1 in zip(A[:-1], A[1:]):
        q = [F.p(tc + r * math.cos(x), yc + r * math.sin(x), d) for d in (0, .12) for r, x in ((1.80, a0), (2.02, a0), (2.02, a1), (1.80, a1))]
        o.quad(q[4], q[5], q[6], q[7], TR); o.quad(q[1], q[2], q[6], q[5], TR); o.quad(q[0], q[4], q[7], q[3], TS)
    for s in (-1, 1): F.box(o, tc + s * 1.91 - .17, tc + s * 1.91 + .17, yc - .34, yc - .12, 0, .16, TR)


def tower(o, mi, ART, LAMPS):
    B, BD, TR, T2, TS = COL["brick"], COL["brick_dk"], COL["trim"], COL["trim2"], COL["trim_sh"]
    F = front_at(CU - HR); tc = 20.0                                               # 오목한 앞벽 u = −0.75
    portal = arch_op(tc, 1.90, FLOOR - .02, 3.85, sill=False); pair = [arch_op(tc + s * .72, .95, 8.40, 10.62) for s in (-1, 1)]; rose = dict(kind="circle", t=tc, yc=13.40, r=1.15)
    wall(F, o, None, tc - HR, tc + HR, 0, 12.0, 1.25, [arch_op(tc, 2.84, FLOOR - .02, 3.85, sill=False, thk=.46)] + pair, B, None, TS, seg=16, inner=False)
    wall(F, o, mi, tc - HR, tc + HR, 0, 12.0, 1.25, [portal] + pair, None, COL["plaster"], TS, seg=16, outer=False)
    wall(F, o, None, tc - HR, tc + HR, 12.0, 14.95, .4, [rose], B, None, TS, inner=False)
    portal_zone(o, F, tc, HPL - HR)
    # ── 쌍 아치 창 ──
    for op in pair: window_glass(o, F, op, -.24, mull=(1, 5)); mould(o, F, op["t"], op["ys"], .49, .06, .04, T2, 8.40, 12, 6)
    for x0, x1, d0 in ((tc - 1.52, tc - 1.195, 0), (tc + 1.195, tc + 1.52, 0), (tc - .245, tc + .245, -.2)): F.box(o, x0, x1, 8.38, 10.62, d0, .12, TR)
    for s in (-1, 1): arch_ring(o, F, tc + s * .72, 10.62, .475, .80, 0, .12, TR, 16, side=TS); arch_ring(o, F, tc + s * .72, 10.62, .80, .88, 0, .17, T2, 16, side=TS)
    o.tri(F.p(tc - .30, 10.62, .118), F.p(tc + .30, 10.62, .118), F.p(tc, 10.95, .118), TR)
    F.box(o, tc - 1.56, tc + 1.56, 8.22, 8.40, 0, .17, T2); scallop(o, F, tc - 1.52, tc + 1.52, 8.22, .30, 0, .12, 7, TR)
    ART.append(art_for(F, pair[0], 1.25, "nave2")); ART.append(art_for(F, pair[1], 1.25, "nave5"))
    rose_window(o, F, tc, 13.40)

    # ── 네 면: 모서리 기둥 · 종 창 · 처마 ──
    for nm, Fk, t0 in tower_faces():
        yb0 = 4.75 if nm == "w" else 11.0
        for hp, ya, yb, yn in ((HPL, yb0, 14.95, None), (HPM, 14.95, 19.45, 16.75), (HPT, 19.45, 22.0, 21.25)):
            for s in (-1, 1):
                a, b = sorted((t0 + s * hp, t0 + s * (hp - PW))); d = hp - HR
                Fk.box(o, a, b, ya, yb, -.02, d, B, skip=("bottom",))
                if yn is None: continue
                hq = HPL if hp == HPM else HPM; d0 = hq - HR; a2, b2 = sorted((t0 + s * hq, t0 + s * (hp - PW + .02)))          # 비스듬한 돌 어깨 + 감실
                Fk.box(o, a2, b2, ya - .02, ya + .14, 0, d0 + .02, T2)
                o.quad(Fk.p(a2, ya + .14, d0 + .02), Fk.p(b2, ya + .14, d0 + .02), Fk.p(b2, ya + .36, d), Fk.p(a2, ya + .36, d), COL["moss"])
                for t in (a2, b2): o.quad(Fk.p(t, ya + .14, 0), Fk.p(t, ya + .14, d0 + .02), Fk.p(t, ya + .36, d), Fk.p(t, ya + .36, 0), TR)
                niche(o, Fk, (a + b) / 2, .56, ya + .30, yn, d - .02, d + .10, T2, BD, peak=.36, rim=.11, brim=.08)
        bel = [arch_op(t0 + s * .62, .76, 17.02, 19.46) for s in (-1, 1)]
        if nm != "w": wall(Fk, o, None, t0 - HR, t0 + HR, 11.0, 14.95, .3, (), B, None, TS, inner=False)
        wall(Fk, o, None, t0 - HR, t0 + HR, 14.95, 22.0, .42, bel, B, None, TS, inner=False)
        for op in bel: louvers(o, Fk, op, -.14); mould(o, Fk, op["t"], op["ys"], .395, .04, .035, T2, 17.0, 12, 6)
        for s in (-1, 1): arch_ring(o, Fk, t0 + s * .62, 19.46, .38, .70, 0, .12, TR, 14, side=TS); Fk.box(o, *sorted((t0 + s * 1.00, t0 + s * 1.32)), 16.95, 19.46, 0, .12, TR)
        Fk.box(o, t0 - .24, t0 + .24, 16.95, 19.50, -.1, .12, TR); o.tri(Fk.p(t0 - .30, 19.46, .118), Fk.p(t0 + .30, 19.46, .118), Fk.p(t0, 19.84, .118), TR)
        Fk.box(o, t0 - 1.36, t0 + 1.36, 16.84, 17.0, 0, .16, T2); scallop(o, Fk, t0 - 1.32, t0 + 1.32, 16.84, .42, 0, .12, 6, TR)
        dd = HPT - HR + .05; hh = HPT + .05
        Fk.box(o, t0 - hh, t0 + hh, 22.0, 22.32, -.1, dd, B); scallop(o, Fk, t0 - hh, t0 + hh, 22.34, .42, dd - .12, dd + .06, 11, TR); Fk.box(o, t0 - hh - .06, t0 + hh + .06, 22.32, 22.62, 0, dd + .06, TR)
        for s in (-1, 1): p = Fk.p(t0 + s * .62, 18.2, .25); LAMPS.setdefault("belfry", []).append([float(p[0]), 18.2, float(p[2])])
    # 처마 돌림띠 세 켜 → 비스듬한 갓 → 등탑
    for h, ya, yb, c, tp in ((HPT + .20, 22.62, 22.76, TS, None), (HPT + .34, 22.76, 22.98, T2, None), (HPT + .26, 22.98, 23.10, TR, COL["moss"])): ubox(o, CU - h, CU + h, ya, yb, -h, h, c, top=tp)
    sq_to_oct(o, CU, 0, HPT + .22, 23.10, 2.12, 23.82, COL["moss"])
    for k in range(4):                                                            # 네 귀 작은 돌 공
        a = math.pi / 4 + k * math.pi / 2; r_ = 2.36 * math.sqrt(2); lathe_r(o, CU + r_ * math.cos(a), r_ * math.sin(a), [(.20, 23.08), (.20, 23.30), (.12, 23.38)], TR, 8)
    top = lantern(o, CU, 0, 23.96, 2.16, 2.42, .74, .52, ([(1.0, 0), (1.01, .10), (.98, .24), (.90, .42), (.74, .61), (.53, .77), (.34, .89), (.235, .95), (.215, 1.0)], 3.55), 1.70, .185,
                  [(.23, 0), (.20, .05), (.17, .22), (.125, .42), (.15, .55), (.205, .75), (.215, .92), (.17, 1.10), (.11, 1.20), (.10, 1.32), (.13, 1.38), (.06, 1.46)], cr_n=12)
    lattice_cross(o, CU, 0, top - .05, 34.6 - top)
    LAMPS["bell"] = [CU, 25.2, 0.0]; LAMPS["cross"] = [CU, 34.4, 0.0]
    for k in range(4): a = k * math.pi / 2 + math.pi / 4; LAMPS.setdefault("tower", []).append([CU + 1.2 * math.cos(a), 24.2, 1.2 * math.sin(a)])


def side_walls(o, mi, ART):
    """긴 옆벽: 쌓은 돌 밑동 · 아치 창 여덟 · 둥근 창 둘 · 부벽 열 · 벽돌 이빨 처마 · 물받이."""
    B, TR, T2, TS = COL["brick"], COL["trim"], COL["trim2"], COL["trim_sh"]; PL = COL["plaster"]
    X = lambda u: u + 20.0
    for s in (-1, 1):
        F = side_at(s, HW)
        ops = [arch_op(X(u), 1.70, 2.17, 5.98) for u in TALL] + [dict(kind="circle", t=X(u), yc=6.10, r=.72) for u in OCUL]
        wall(F, o, mi, X(.6), X(GE), -1.6, EAVE, T, ops, B, PL, B, seg=14)
        for a, b in ((.6, 21.75), (25.55, 32.4)):                                    # 밑동: 쌓은 화강석 + 비스듬한 턱
            F.box(o, X(a), X(b), -1.6, 1.18, 0, .13, COL["ashlar2"]); o.quad(F.p(X(a), 1.18, .13), F.p(X(b), 1.18, .13), F.p(X(b), 1.34, 0), F.p(X(a), 1.34, 0), COL["moss"])
        for k, u in enumerate(TALL):
            op = ops[k]; t = X(u)
            arch_ring(o, F, t, 5.98, .85, 1.08, 0, .07, TR, 18, side=TS); arch_ring(o, F, t, 5.98, 1.08, 1.15, 0, .03, TS, 18)
            for q in (-1, 1): F.box(o, t + q * .985 - .16, t + q * .985 + .16, 5.80, 6.00, 0, .09, T2)                            # 아치 받침돌
            F.box(o, t - 1.02, t + 1.02, 1.97, 2.17, -.05, .17, T2, top=COL["moss"]); F.box(o, t - .92, t + .92, 1.90, 1.97, 0, .10, TS)
            window_glass(o, F, op, -.26, mull=(2, 6)); reveal_in(mi, F, op, -T - .004, -.30, PL)
            ART.append(art_for(F, op, T, "nave%d" % ((k * (1 if s < 0 else 5) + (3 if s > 0 else 0)) % 6)))
        for k, u in enumerate(OCUL):
            op = ops[len(TALL) + k]
            reveal_in(mi, F, op, -T - .004, -.26, PL)
            ring_band(o, F, X(u), 6.10, .72, .98, 0, .09, TR, 28); ring_band(o, F, X(u), 6.10, .98, 1.06, 0, .04, TS, 28); ring_band(o, F, X(u), 6.10, .68, .74, -.2, -.06, T2, 24); window_glass(o, F, op, -.22)
            for j in range(4): a = j * math.pi / 4; tube(o, [F.p(X(u) - .7 * math.cos(a), 6.10 - .7 * math.sin(a), -.2), F.p(X(u) + .7 * math.cos(a), 6.10 + .7 * math.sin(a), -.2)], .018, COL["glass_fr"], 4)
            ART.append(art_for(F, op, T, "ocu%d" % (k + (2 if s > 0 else 0))))
        for j, u in enumerate(EDGES[1:]):                                              # 부벽: 칸 금마다. 아래는 깊고 위로 갈수록 얇아져요(비스듬한 돌 어깨)
            lo = 4.9 if 21.0 < u < 26.0 else 5.1 if u > 32.3 else -1.6                    # 문간·곁방 지붕 위에서부터
            t0, t1 = X(u) - .34, X(u) + .34
            if lo < 0: F.box(o, t0 - .05, t1 + .05, lo, 1.18, 0, .64, COL["ashlar2"]); setoff(o, F, t0 - .04, t1 + .04, 1.18, .60, .52, .16, COL["trim"], lip=.06)
            F.box(o, t0, t1, max(lo, 1.2), 5.80, 0, .52, B); setoff(o, F, t0, t1, 5.80, .52, .30, .44, TR)
            F.box(o, t0, t1, 5.80, 7.55, 0, .30, B); setoff(o, F, t0, t1, 7.55, .30, 0.0, .46, TR)
        a, b = X(1.35), X(GE)                                                          # 처마: 돌띠 · 벽돌 이빨 · 돌띠 · 나온 돌림띠 · 물받이
        F.box(o, a, b, 8.02, 8.14, 0, .08, TR); dentils(o, F, a + .05, b, 8.14, .20, 0, .11, B, .26, .13); F.box(o, a, b, 8.34, 8.46, 0, .15, TR); F.box(o, a, b, 8.46, 8.64, 0, .26, T2); F.box(o, a, b, 8.64, 8.78, 0, .36, TR)
        tube(o, [F.p(a, 8.86, .44), F.p(b, 8.86, .44)], .085, COL["gutter"], 7)
        for u in EDGES[1:-1:2]:                                                        # 검은 홈통
            t = X(u) + .46; lo = 5.2 if 21 < u < 26 or u > 32 else .1
            tube(o, [F.p(t, 8.8, .44), F.p(t, 8.45, .30), F.p(t, 8.1, .12), F.p(t, lo, .16)], .05, COL["pipe"], 6); F.box(o, t - .13, t + .13, 8.38, 8.62, .20, .46, COL["pipe"])


def porches(o):
    """북쪽·남쪽 문간(박공 지붕). 남쪽은 옆에 요즘 지은 흰 단층 방이 붙어 있어요."""
    B, TR, T2, MS = COL["brick"], COL["trim"], COL["trim2"], COL["moss"]; uc, hw = OCUL[0], 1.95; ye, yr = 3.15, 4.85; V1 = 10.45
    for s in (-1, 1):
        F = side_at(s, V1); t = uc + 20; ops = [arch_op(t + q * .62, .62, 1.25, 2.30) for q in (-1, 1)]
        top = lambda x: ye + (yr - ye) * (1 - abs(x - t) / hw)
        wall(F, o, None, t - hw, t + hw, -1.6, top, .35, ops, B, None, B, tops=(t,), inner=False)
        for op in ops: arch_ring(o, F, op["t"], op["ys"], .31, .46, 0, .06, TR, 10); window_glass(o, F, op, -.15, mull=(1, 3)); F.box(o, op["t"] - .42, op["t"] + .42, 1.13, 1.25, 0, .10, T2)
        F.box(o, t - hw, t + hw, -1.6, .9, 0, .10, COL["ashlar2"], top=MS)
        for q in (-1, 1):
            a, b = sorted((t + q * (hw - .42), t + q * (hw + .10))); F.box(o, a, b, -1.6, 2.5, 0, .26, B); setoff(o, F, a, b, 2.5, .26, 0, .3, TR)
            p0, p1 = F.p(t + q * (hw + .28), ye - .16, 0), F.p(t, yr + .10, 0); n_ = V3(F.n[0], 0, F.n[1]); obox(o, p0 - n_ * .3, n_ * .46, (0, .20, 0), p1 - p0, T2)      # 비탈 갓돌 + 돌 손가락
            x0, x1 = sorted((t + q * hw, t)); rake_fingers(o, F, x0, x1, lambda x: top(x) - .02, 5, None, 0, .10, TR, hang=.34)
            Fs = WF((uc + q * hw, s * HW), (uc + q * hw, s * V1), (uc, s * 9)); dop = [arch_op(1.5, 1.25, .12, 2.15, sill=False)] if q < 0 else []                        # 옆벽(서쪽에 문 하나)
            wall(Fs, o, None, 0, Fs.L, -1.6, ye, .3, dop, B, None, B, inner=False); Fs.box(o, 0, .80, -1.6, .9, 0, .08, COL["ashlar2"], top=MS); Fs.box(o, 2.2, Fs.L, -1.6, .9, 0, .08, COL["ashlar2"], top=MS); Fs.box(o, 0, Fs.L, ye - .22, ye - .02, 0, .12, TR)
            for op in dop:
                arch_ring(o, Fs, 1.5, 2.15, .625, .82, 0, .08, TR, 12, jamb=.1); fan(o, opening_shape(op, -.2, Fs, 10), COL["door2"]); Fs.box(o, 1.49, 1.51, .12, 2.7, -.2, -.16, COL["iron"])
                for k in range(2): Fs.box(o, .75, 2.25, -1.6, .12 - .15 * k, 0, .35 + .32 * k, COL["step"])
            e0, e1 = V3(uc + q * (hw + .25), ye - .22, s * HW), V3(uc + q * (hw + .25), ye - .22, s * (V1 - .12)); r0, r1 = V3(uc, yr + .02, s * HW), V3(uc, yr + .02, s * (V1 - .12)); roof_quad(o, e0, e1, r0, r1, COL["roof"])
        ball(o, *F.p(t, yr + .42, -.07), .11, T2, 8, 5); F.box(o, t - .10, t + .10, yr + .12, yr + .34, -.17, .03, T2)
    W_ = M("#e9e8e3", "plain"); u0, u1, v0, v1, yt = 25.75, 32.3, 7.42, 10.9, 3.05                     # 남쪽에 덧지은 흰 단층 방
    ubox(o, u0, u1, -1.6, yt, v0, v1, W_, top=M("#8d8f8f", "plain")); ubox(o, u0 - .12, u1 + .12, yt, yt + .16, v0, v1 + .14, M("#c9cac7", "plain")); F = side_at(1, v1)
    for k in range(4):
        t = 20 + u0 + .85 + 1.62 * k; F.box(o, t - .62, t + .62, .95, 2.35, 0, .03, COL["glass"])
        for (a, b, ya, yb) in ((t - .66, t + .66, 2.33, 2.40), (t - .66, t + .66, .90, .97), (t - .66, t - .60, .9, 2.4), (t + .60, t + .66, .9, 2.4), (t - .02, t + .02, .95, 2.35)): F.box(o, a, b, ya, yb, 0, .06, COL["white"])


def apse_and_ring(o, mi, ART):
    """반팔각 제단부(면마다 좁은 창 셋)와 그 둘레 낮은 곁방."""
    B, TR, T2, TS, MS = COL["brick"], COL["trim"], COL["trim2"], COL["trim_sh"], COL["moss"]; n_ = 0
    for k in range(5):
        F = WF(APSE[k], APSE[k + 1], (AC, 0)); tm = F.L / 2
        ops = [arch_op(tm + (j - 1) * .96, .66, 6.45, 10.28) for j in range(3)]
        wall(F, o, mi, 0, F.L, 4.6, AE, .46, ops, B, COL["apse"], TS, seg=10)
        for op in ops: arch_ring(o, F, op["t"], op["ys"], .33, .475, 0, .08, TR, 12, side=TS); window_glass(o, F, op, -.22, mull=(1, 7)); reveal_in(mi, F, op, -.464, -.26, COL["apse"], 10); ART.append(art_for(F, op, .46, "apse%d" % (n_ % 3))); n_ += 1
        for j in range(4): t = tm + (j - 1.5) * .96; F.box(o, t - .15, t + .15, 6.40, 10.28, 0, .07, TR); F.box(o, t - .17, t + .17, 10.16, 10.32, 0, .11, T2)
        F.box(o, tm - 1.60, tm + 1.60, 6.24, 6.45, 0, .14, T2, top=MS); scallop(o, F, tm - 1.56, tm + 1.56, 6.24, .26, 0, .09, 8, TR)
        for t0, t1 in ((-.02, .30), (F.L - .30, F.L + .02)): F.box(o, t0, t1, 4.6, 11.3, 0, .12, B); F.box(o, t0, t1, 11.3, 11.42, 0, .16, TR)
        F.box(o, -.04, F.L + .04, 11.42, 11.56, 0, .12, TR); scallop(o, F, 0, F.L, 11.44, .30, 0, .10, 9, TR)
        dentils(o, F, .05, F.L, 11.56, .20, 0, .13, B, .26, .13); F.box(o, -.08, F.L + .08, 11.76, 11.92, 0, .22, T2); F.box(o, -.14, F.L + .14, 11.92, 12.10, 0, .36, TR)
        tube(o, [F.p(-.2, 12.16, .44), F.p(F.L + .2, 12.16, .44)], .08, COL["gutter"], 7)
    for s in (-1, 1): side_at(s, 4.587).box(o, GE + 20 - .1, 56.72, 4.6, AE, -.4, 0, B)                    # 몸통 박공벽 ↔ 제단부 사이 짧은 벽
    for k in range(len(RING) - 1):                                                                       # 낮은 곁방
        F = WF(RING[k], RING[k + 1], (40.0, 0)); L = F.L; nw = max(1, int(round(L / 3.3))) if L > 3 else 0; cs = [L * (j + .5) / nw for j in range(nw)]; ops = []
        for c in cs: ops += [arch_op(c + q * .44, .58, 2.55, 3.72) for q in (-1, 1)] + [arch_op(c, 1.15, .05, .12)]
        wall(F, o, None, 0, L, -3.4, RE, .35, ops, B, None, B, inner=False)
        for c in cs:
            for q in (-1, 1):
                op = arch_op(c + q * .44, .58, 2.55, 3.72); arch_ring(o, F, op["t"], op["ys"], .29, .43, 0, .07, TR, 10); window_glass(o, F, op, -.14, mull=(1, 2))
                for j in range(4): x = op["t"] - .21 + .14 * j; F.box(o, x - .012, x + .012, 2.5, 3.9, .03, .055, COL["iron"])                   # 쇠창살
                for yy in (2.9, 3.4): F.box(o, op["t"] - .28, op["t"] + .28, yy, yy + .025, .03, .055, COL["iron"])
            F.box(o, c - .92, c + .92, 2.38, 2.55, 0, .15, T2, top=MS); op = arch_op(c, 1.15, .05, .12); window_glass(o, F, op, -.15, mull=(3, 0)); arch_ring(o, F, c, .12, .575, .74, 0, .07, TR, 12)      # 반달 지하 창
        F.box(o, 0, L, -3.4, -.15, 0, .14, COL["ashlar2"]); o.quad(F.p(0, -.15, .14), F.p(L, -.15, .14), F.p(L, .0, 0), F.p(0, .0, 0), MS)
        if L > 3:
            for t0, t1 in ((0, .45), (L - .45, L)): F.box(o, t0, t1, -3.4, 4.0, 0, .20, B); setoff(o, F, t0, t1, 4.0, .20, 0, .26, TR)
        F.box(o, -.05, L + .05, 4.12, 4.24, 0, .10, TR); dentils(o, F, .05, L, 4.24, .17, 0, .10, B, .25, .12); F.box(o, -.10, L + .10, 4.41, RE, 0, .24, T2)


def roof_quad(m, e0, e1, r0, r1, col, edge=True, th=.14):
    """지붕 한 면(처마 e0-e1, 마루 r0-r1) + 처마 두께."""
    m.quad(e0, e1, r1, r0, col)
    if edge: d = V3(0, th, 0); m.quad(e0, e1, e1 - d, e0 - d, COL["gutter"])


def roofs(o):
    R = COL["roof"]; ov = .36; B, TR, T2, MS = COL["brick"], COL["trim"], COL["trim2"], COL["moss"]
    for s in (-1, 1):
        for a, b in ((.42, 1.5), (1.5, GE - .25)):                                     # 몸통
            v = (5.75 if a < 1 else HW + ov); roof_quad(o, V3(a, RIDGE - v, s * v), V3(b, RIDGE - v, s * v), V3(a, RIDGE, 0), V3(b, RIDGE, 0), R, edge=a > 1)
        v = 5.047; roof_quad(o, V3(GE - .25, RIDGE - v + .62, s * v), V3(AC, RIDGE - v + .62, s * v), V3(GE - .25, RIDGE + .05, 0), V3(AC, RIDGE + .05, 0), R)
        for u in (9.67, 16.65, 23.63, 30.61):                                            # 작은 세모 지붕창
            vv = 4.75; y0 = RIDGE - vv; w, h = .62, .62; a, b, c = V3(u - w, y0, s * vv), V3(u + w, y0, s * vv), V3(u, y0 + h, s * vv); bk = V3(u, y0 + h, s * (vv - h))
            o.tri(a, b, c, COL["louver"]); o.tri(a, c, bk, R); o.tri(b, c, bk, R)
            for p, q in ((a, c), (c, b)): tube(o, [p + V3(0, .02, s * .03), q + V3(0, .02, s * .03)], .05, COL["trim_sh"], 4)
            for k in range(3): yy = y0 + .12 + .15 * k; ww = w * (1 - (yy - y0) / h); tube(o, [V3(u - ww, yy, s * (vv + .02)), V3(u + ww, yy, s * (vv + .02))], .02, COL["iron"], 4)
        for u in (12.9, 33.2):                                                           # 굴뚝
            v0, v1 = sorted((s * 6.93, s * 7.5)); ubox(o, u - .42, u + .42, 8.95, 11.25, v0, v1, B); ubox(o, u - .52, u + .52, 11.25, 11.45, v0 - .1, v1 + .1, TR, top=MS); ubox(o, u - .46, u + .46, 10.85, 10.97, v0 - .05, v1 + .05, TR)
            for q in (-.2, .2): lathe_r(o, u + q, (v0 + v1) / 2, [(.11, 11.45), (.09, 11.85)], M("#9a5138", "plain"), 8)
    ubox(o, .42, GE - .3, RIDGE - .07, RIDGE + .13, -.15, .15, COL["ridge"]); ubox(o, GE, AC, RIDGE - .02, RIDGE + .18, -.14, .14, COL["ridge"])                 # 용마루
    F = back_at(GE); rk = lambda t: RIDGE + .30 - abs(t - 20.0)                              # 동쪽 박공벽과 갓돌
    ts = np.array([-7.4, -6, -4.6, -3.2, -1.6, 0, 1.6, 3.2, 4.6, 6, 7.4]) + 20
    for a, b in zip(ts[:-1], ts[1:]):
        m_ = abs((a + b) / 2 - 20); lo = 13.05 if m_ < 3.2 else 10.45 if m_ < 4.6 else 4.86
        for d in (0.0, -.42): o.quad(F.p(a, lo, d), F.p(b, lo, d), F.p(b, rk(b) - .1, d), F.p(a, rk(a) - .1, d), B)
    for a, b in ((20 - HW - .3, 20.0), (20.0, 20 + HW + .3)):
        p0, p1 = F.p(a, rk(a) - .12, .14), F.p(b, rk(b) - .12, .14); obox(o, p0, V3(-.70, 0, 0), (0, .24, 0), p1 - p0, MS); p0, p1 = F.p(a, rk(a) - .34, .07), F.p(b, rk(b) - .34, .07); obox(o, p0, V3(-.56, 0, 0), (0, .24, 0), p1 - p0, TR)
    for s in (-1, 1): ubox(o, GE - .55, GE + .14, 8.35, 9.0, *sorted((s * (HW - .1), s * (HW + .42))), TR)
    ubox(o, GE - .42, GE + .02, RIDGE + .25, RIDGE + .62, -.22, .22, T2); p = V3(GE - .2, RIDGE + .62, 0)
    ubox(o, p[0] - .06, p[0] + .06, p[1], p[1] + 1.25, -.07, .07, T2); ubox(o, p[0] - .06, p[0] + .06, p[1] + .74, p[1] + .88, -.40, .40, T2)
    rr = (AR * math.cos(math.pi / 8) + .46) / math.cos(math.pi / 8); ap = V3(AC, RIDGE + .05, 0); ya = RIDGE - 5.047 + .62      # 제단부 지붕: 다섯 면이 꼭대기로 모여요
    E = [V3(AC + rr * math.cos(math.radians(a)), ya, rr * math.sin(math.radians(a))) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)]; E[0] = V3(AC, ya, -5.047); E[-1] = V3(AC, ya, 5.047)
    for k in range(5):
        o.tri(E[k], E[k + 1], ap, R); d = V3(0, .14, 0); o.quad(E[k], E[k + 1], E[k + 1] - d, E[k] - d, COL["gutter"])
        if k: tube(o, [ap + V3(0, .05, 0), E[k] + V3(0, .06, 0)], .075, COL["ridge"], 5)
    lathe_r(o, AC, 0, [(.22, RIDGE), (.18, RIDGE + .35), (.08, RIDGE + .55), (.12, RIDGE + .7), (.02, RIDGE + 1.0)], COL["lead"], 8)
    top_y = 6.0; c = np.array([40.0, 0.0]); Q = []                                          # 곁방 지붕: 벽에 기댄 한쪽 경사
    for p in RING[1:-1]: d = np.array(p) - c; d = d / np.linalg.norm(d) * .38; Q.append(V3(p[0] + d[0], RE + .02, p[1] + d[1]))
    for s in (-1, 1):
        q = Q if s < 0 else Q[::-1]; a, b, e = q[0] - V3(.1, 0, 0), q[1], q[2]; bx = b[0] - 1.6
        W1, W2, W3 = V3(32.3, 5.00, s * 7.4), V3(GE, 5.00, s * 7.4), V3(bx, 5.24, s * 7.4); A0, A1, A2 = V3(GE, top_y, s * 4.6), V3(APSE[1][0], top_y, s * 4.587), V3(APSE[2][0], top_y, s * 1.9); m1 = V3(GE, RE + .02, a[2])
        roof_quad(o, a, m1, W1, W2, R); roof_quad(o, m1, b, W2, W3, R); o.quad(W2, W3, A1, A0, R); roof_quad(o, b, e, W3, A2, R); o.tri(W3, A1, A2, R)
        tube(o, [b + V3(0, .06, 0), W3 + V3(0, .06, 0), A1 + V3(0, .05, 0)], .07, COL["ridge"], 5); tube(o, [e + V3(0, .06, 0), A2 + V3(0, .05, 0)], .07, COL["ridge"], 5)
        ubox(o, 32.15, 32.45, RE - .3, 5.3, *sorted((s * 7.4, s * 10.1)), TR)
        for p0, p1 in ((a, b), (b, e)): tube(o, [p0 + V3(0, -.05, 0), p1 + V3(0, -.05, 0)], .07, COL["gutter"], 6)
        ubox(o, 41.4, 42.1, 4.4, 7.6, *sorted((s * 7.0, s * 7.6)), B); ubox(o, 41.3, 42.2, 7.6, 7.78, *sorted((s * 6.9, s * 7.7)), TR)                     # 곁방 굴뚝
    roof_quad(o, Q[2], Q[3], V3(APSE[2][0], top_y, -1.9), V3(APSE[3][0], top_y, 1.9), R); tube(o, [Q[2] + V3(0, -.05, 0), Q[3] + V3(0, -.05, 0)], .07, COL["gutter"], 6)


def build_exterior(o, mi, ART, LAMPS):
    west_bays(o, mi, ART)
    for s in (-1, 1): turret(o, s, LAMPS)
    tower(o, mi, ART, LAMPS); side_walls(o, mi, ART); porches(o); apse_and_ring(o, mi, ART); roofs(o)


# ═══════════════════════════ 안쪽 ═══════════════════════════
NV, NS = 3.0, FLOOR + 9.2                              # 신자석 둥근 천장 반지름, 시작 높이
AV0, AV1, AS = 3.42, 6.90, 8.18                         # 옆 복도 안쪽·바깥 |v|, 옆 천장 시작 높이
CW = 35.35                                             # 제단 아치 벽(신자석 쪽 면) u
SU, SV = 33.20, 5.20                                   # 제단 단이 시작되는 u, 단의 반폭
TW1 = 4.44                                             # 종탑 안쪽 벽(신자석 쪽 면) u
ARCH_Y = FLOOR + 7.5                                   # 기둥 머리 위(아치 시작)


def reveal_in(m, F, op, d0, d1, col, n=14):
    """구멍 둘레 안쪽을 다른 색으로 덮어요 (바깥은 벽돌, 안은 회벽)."""
    e = .012
    if op["kind"] == "circle": pts = [(op["t"] + (op["r"] - e) * math.cos(a), op["yc"] + (op["r"] - e) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
    else: h = op["w"] / 2 - e; pts = [(op["t"] - h, op["yb"] + e), (op["t"] + h, op["yb"] + e)] + [(op["t"] + h * math.cos(a), op["ys"] + h * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)] + [(op["t"] - h, op["yb"] + e)]
    for (a, ya), (b, yb) in zip(pts[:-1], pts[1:]): m.quad(F.p(a, ya, d0), F.p(b, yb, d0), F.p(b, yb, d1), F.p(a, ya, d1), col)


def statue(m, u, y, v, yaw, robe, mantle=None, h=1.5, pose="open", halo=None, base=None, hair=None, skin=None, beard=True):
    """성상: 세로 주름이 잡힌 긴 옷 · 어깨부터 흘러내리는 망토 · 얼굴과 머리 · 손. yaw = 바라보는 쪽(+u 에서 반시계)."""
    mantle = robe if mantle is None else mantle; skin = COL["skin"] if skin is None else skin; hair = M("#5a3a26", "plain") if hair is None else hair
    c, s_ = math.cos(yaw), math.sin(yaw); k = h / 1.5
    P = lambda f, side, yy: V3(u + (f * c + side * s_) * k, y + yy * k, v + (-f * s_ + side * c) * k)
    if base is not None: lathe_r(m, u, v, [(.34 * k, y - .16 * k), (.34 * k, y - .03 * k), (.30 * k, y + .001)], base, 10)
    prof = [(.225, 0), (.205, .15), (.178, .45), (.158, .75), (.140, .90), (.150, 1.02), (.158, 1.13), (.105, 1.22), (.052, 1.27)]; n = 30
    fold = lambda a, yy: 1 + (.15 * max(0.0, 1 - yy / 1.15) + .02) * math.cos(a * 10 + math.sin(yy * 3.1) * .9)                # 세로 주름: 골은 어둡게, 마루는 밝게
    ring = lambda r, yy: [P(r * fold(a, yy) * .82 * math.cos(a) + .012 * math.sin(yy * 4), r * fold(a, yy) * math.sin(a), yy) for a in np.linspace(0, 2 * math.pi, n + 1)]
    R = [ring(r, yy) for r, yy in prof]; dk, lt = shade(robe, .20), tint(robe, .10); md, ml = shade(mantle, .22), tint(mantle, .08)
    for i, (a, b) in enumerate(zip(R[:-1], R[1:])):
        for j in range(n): f = fold(2 * math.pi * (j + .5) / n, prof[i][1]); m.quad(a[j], a[j + 1], b[j + 1], b[j], dk if f < .985 else lt if f > 1.03 else robe)
    tube(m, [P(.125 * math.cos(a) * 1.0, .150 * math.sin(a), .915) for a in np.linspace(0, 2 * math.pi, 15)], .014 * k, dk, 5)              # 허리띠
    A = np.linspace(-2.05, 2.05, 22); rows = []                                    # 망토: 앞이 벌어진 덮개(주름), 자락이 비스듬히 흘러요
    for yy, r in ((1.235, .115), (1.15, .185), (.95, .205), (.65, .225), (.35, .25), (.10, .27)):
        rows.append([P(-r * .92 * math.cos(a) * (1 + .09 * (1.25 - yy) * math.cos(a * 8)), r * math.sin(a) * (1 + .09 * (1.25 - yy) * math.cos(a * 8)), yy + .16 * (abs(a) / 2.05) ** 4 * (yy < .2) + .05 * (yy < .2) * math.sin(a)) for a in A])
    for a, b in zip(rows[:-1], rows[1:]):
        for j in range(len(A) - 1): f = math.cos((A[j] + A[j + 1]) * 4); m.quad(a[j], a[j + 1], b[j + 1], b[j], md if f < -.35 else ml if f > .45 else mantle)
    hd = P(.02, 0, 1.38); ball(m, *hd, .082 * k, skin, 12, 8); ball(m, *P(-.022, 0, 1.40), .093 * k, hair, 12, 8); ball(m, *P(-.05, 0, 1.32), .085 * k, hair, 10, 6); ball(m, *P(.104, 0, 1.375), .014 * k, skin, 5, 4)
    if beard: ball(m, *P(.052, 0, 1.322), .040 * k, hair, 8, 5)                                          # 수염
    for side in (-1, 1):
        sh = P(0, side * .15, 1.15)
        if pose == "open": el, ha = P(.10, side * .27, .95), P(.21, side * .37, 1.02)
        elif pose == "cross": el, ha = P(.0, side * .36, 1.24), P(.0, side * .62, 1.32)
        elif pose == "pray": el, ha = P(.10, side * .19, .93), P(.20, side * .025, 1.10)
        else: el, ha = P(.08, side * .21, .93), P(.19, side * .07, .98)
        tube(m, [sh, el, ha], .052 * k, robe if pose != "cross" else skin, 7); ball(m, *ha, .036 * k, skin, 6, 4)
        if pose == "open": w0, w1 = P(-.02, side * .12, 1.0), P(-.05, side * .20, .55); m.quad(sh, el, w1, w0, mantle); m.tri(el, P(.12, side * .30, .72), w1, mantle)                    # 넓은 소매
    if halo is not None:
        a1 = np.array([s_, 0, c]); hc = P(-.06, 0, 1.42)
        for t in np.linspace(0, 2 * math.pi, 13)[:-1]: d = math.cos(t) * a1 + math.sin(t) * np.array([0, 1.0, 0]); tube(m, [hc + d * .12 * k, hc + d * .19 * k], .010 * k, halo, 3)
        tube(m, [hc + .15 * k * (math.cos(t) * a1 + math.sin(t) * np.array([0, 1.0, 0])) for t in np.linspace(0, 2 * math.pi, 17)], .011 * k, halo, 4)


def angel(m, u, y, v, yaw, col, h=1.0):
    """무릎 꿇은 천사: 옷 · 두 날개 · 모은 손."""
    c, s_ = math.cos(yaw), math.sin(yaw); k = h; P = lambda f, side, yy: V3(u + (f * c + side * s_) * k, y + yy * k, v + (-f * s_ + side * c) * k)
    for (r, y0, f) in (((.26, .20), (0, .24), -.06), ((.20, .15), (.22, .62), .0), ((.15, .06), (.60, .80), .03)): q = P(f, 0, 0); lathe_r(m, q[0], q[2], [(r[0] * k, y + y0[0] * k), (r[1] * k, y + y0[1] * k)], col, 10)
    ball(m, *P(.06, 0, .88), .075 * k, COL["skin"], 8, 6); ball(m, *P(.035, 0, .90), .085 * k, COL["gold2"], 8, 6)
    for side in (-1, 1):
        tube(m, [P(.03, side * .13, .72), P(.16, side * .13, .56), P(.24, side * .015, .68)], .038 * k, col, 6)
        out = [(.10, .28), (.17, .42), (.235, .62), (.275, .84), (.265, 1.04), (.20, 1.16), (.13, 1.10), (.08, .95), (.05, .76)]       # 날개: 깃 세 겹
        for q, (g, c_) in enumerate(((1.0, COL["white"]), (.78, COL["lace"]), (.55, COL["cream"]))):
            w = [P(-.10 - .55 * side * 0 - a * .55 + .012 * q, side * (a * g + .02), .78 + (b - .78) * g) for a, b in out]; c0 = P(-.07 + .012 * q, side * .04, .74)
            for a, b in zip(w[:-1], w[1:]): m.tri(c0, a, b, c_ if q % 2 == 0 else shade(c_, .08))


def pew(m, u, v0, v1, y=FLOOR, kneel=True):
    """긴 나무 의자(제단 쪽 = +u 를 봐요): 등받이 · 앉는 판 · 둥근 어깨의 양끝 판 · 무릎 받침 · 책 놓는 턱."""
    W, D = COL["pew"], COL["pew2"]; e = .055
    ubox(m, u + .02, u + .46, y + .42, y + .46, v0 + e, v1 - e, W); ubox(m, u + .42, u + .47, y + .36, y + .42, v0 + e, v1 - e, COL["pew3"])
    obox(m, (u - .015, y + .46, v0 + e), (.035, 0, 0), (-.07, .50, 0), (0, 0, v1 - v0 - 2 * e), W); ubox(m, u - .17, u - .03, y + .94, y + .98, v0 + e, v1 - e, D)
    ubox(m, u + .10, u + .125, y + .14, y + .42, v0 + e, v1 - e, COL["pew3"]); ubox(m, u - .20, u - .06, y + .60, y + .625, v0 + e, v1 - e, COL["pew3"])
    if kneel: ubox(m, u - .36, u - .20, y + .13, y + .19, v0 + .12, v1 - .12, COL["kneel"])
    pts = [(u - .19, 0), (u + .47, 0), (u + .47, .50), (u + .44, .60), (u + .36, .65), (u + .18, .66), (u + .07, .72), (u - .02, .92), (u - .07, 1.04), (u - .13, 1.08), (u - .19, 1.04)]
    for vv in (v0, v1 - e):
        for (a, b) in zip(pts, pts[1:] + pts[:1]): m.quad(V3(a[0], y + a[1], vv), V3(b[0], y + b[1], vv), V3(b[0], y + b[1], vv + e), V3(a[0], y + a[1], vv + e), D)
        for vz in (vv, vv + e):
            c0 = V3(u + .10, y + .35, vz)
            for (a, b) in zip(pts, pts[1:] + pts[:1]): m.tri(c0, V3(a[0], y + a[1], vz), V3(b[0], y + b[1], vz), W)


def globe3(m, u, y, v, top, r=.155):
    """검은 봉에 매단 흰 공 셋(은빛 받침)."""
    lathe_r(m, u, v, [(.014, y + .1), (.014, top)], COL["iron"], 5, ycap=False); lathe_r(m, u, v, [(.07, top - .10), (.02, top)], COL["iron"], 8)
    lathe_r(m, u, v, [(.02, y - .12), (.055, y - .06), (.07, y + .02), (.05, y + .12), (.02, y + .22)], COL["chrome"], 10)
    for k in range(3):
        a = math.pi / 6 + k * 2 * math.pi / 3; d = V3(math.cos(a), 0, math.sin(a)); c = V3(u, y, v)
        tube(m, [c + d * .05, c + d * .18 + V3(0, -.05, 0), c + d * .30 + V3(0, .0, 0)], .016, COL["chrome"], 5); q = c + d * .33
        lathe_r(m, q[0], q[2], [(.05, y - .01), (.075, y + .03)], COL["chrome"], 8); ball(m, q[0], y + .03 + r, q[2], r, COL["white"], 12, 8)


def station(m, F, t, y, n):
    """십자가의 길: 짙은 나무를 깎은 네잎 모양 틀 + 부조 + 작은 십자가."""
    D, D2 = M("#3b271c", "plain"), M("#553a28", "plain"); rx, ry = .34, .47; N = 28
    out = [(rx * (1 + .10 * math.cos(4 * a)) * math.cos(a), ry * (1 + .08 * math.cos(4 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, N + 1)]
    for (x0, y0), (x1, y1) in zip(out[:-1], out[1:]):
        q = lambda x, yy, f, d: F.p(t + x * f, y + yy * f, d)
        m.quad(q(x0, y0, 1, .02), q(x1, y1, 1, .02), q(x1, y1, .97, .10), q(x0, y0, .97, .10), D); m.quad(q(x0, y0, .97, .10), q(x1, y1, .97, .10), q(x1, y1, .80, .06), q(x0, y0, .80, .06), D2)
        m.tri(q(x0, y0, .80, .055), q(x1, y1, .80, .055), F.p(t, y, .055), M("#8a7255", "plain"))
    r = np.random.default_rng(n)
    for k in range(4):                                                            # 부조 속 사람들
        x = -.15 + .10 * k + r.uniform(-.02, .02); hh = r.uniform(.28, .40); c = M(("#c9b48c", "#a88f6a", "#b8a27c", "#94795a")[k], "plain")
        F.box(m, t + x - .035, t + x + .035, y - .26, y - .26 + hh, .05, .095, c); p = F.p(t + x, y - .26 + hh + .035, .085); ball(m, *p, .033, c, 6, 4)
    F.box(m, t - .02, t + .02, y - .10, y + .30, .06, .085, D); F.box(m, t - .16, t + .16, y + .12, y + .16, .06, .085, D)
    F.box(m, t - .02, t + .02, y + ry + .02, y + ry + .26, .02, .06, D); F.box(m, t - .08, t + .08, y + ry + .14, y + ry + .18, .02, .06, D)


def organ(m, uc, vc, w, y, hgt, n, front=.55):
    """파이프 오르간 한 채(동쪽을 봐요): 나무 몸통 + 은빛 관."""
    u0, u1 = uc, uc + front; ubox(m, u0, u1, y, y + 1.5, vc - w / 2, vc + w / 2, COL["wains"], top=COL["wains2"]); ubox(m, u0, u0 + .3, y + 1.5, y + hgt * .62, vc - w / 2, vc + w / 2, COL["wains2"])
    for s in (-1, 1): ubox(m, u0, u1 + .02, y + 1.5, y + hgt * .80, *sorted((vc + s * (w / 2 - .07), vc + s * w / 2)), COL["wains"])
    ubox(m, u1 - .10, u1 + .05, y + 1.42, y + 1.56, vc - w / 2 - .03, vc + w / 2 + .03, COL["pew2"]); r = (w - .22) / n / 2 * .92
    for k in range(n):
        vv = vc - w / 2 + .11 + (w - .22) * (k + .5) / n; hh = (hgt - 1.6) * (.62 + .38 * math.cos((k + .5 - n / 2) / n * math.pi)); yb = y + 1.60
        lathe_r(m, u1 - .06, vv, [(.018, yb), (r, yb + .28), (r, yb + hh), (r * .82, yb + hh + .01)], [COL["organ2"], COL["organ"], COL["organ2"]], 10)
        ubox(m, u1 - .06 + r * .8, u1 - .06 + r * 1.02, yb + .34, yb + .44, vv - r * .6, vv + r * .6, COL["dark"])


def _nave_shell(mi, mc):
    """바닥 · 기둥과 아치 벽 · 둥근 천장 · 옆 복도 천장 · 종탑 안쪽."""
    PL, PL2, PS, CO, C2, CA = COL["plaster"], COL["plaster2"], COL["plaster_sh"], COL["column"], COL["column2"], COL["capital"]
    fl = lambda a, b, v0, v1, c=COL["terrazzo"], y=FLOOR: mi.quad(V3(a, y, v0), V3(b, y, v0), V3(b, y, v1), V3(a, y, v1), c)
    for s in (-1, 1):
        fl(TW1, SU, *sorted((s * .78, s * AV1))); fl(TW1, SU, *sorted((s * .70, s * .78)), COL["terr_dk"]); fl(.7, TW1, *sorted((s * 3.0, s * AV1))); fl(SU, CW, *sorted((s * SV, s * AV1)))
    fl(TW1, SU, -.70, .70); fl(.5, TW1, -2.0, 2.0)
    # 종탑 아랫방: 양옆 두꺼운 벽, 신자석으로 난 아치 문, 다락 위 큰 아치
    for s in (-1, 1): ubox(mi, .5, TW1, FLOOR - .1, NS + NV, *sorted((s * 2.0, s * 3.02)), PL)
    F = back_at(TW1)                                                               # 신자석을 보는 벽 면 (t = v + 20)
    ops = [arch_op(20.0, 2.10, FLOOR, FLOOR + 2.75, sill=False), arch_op(20.0, 2.70, LOFT, 9.55, sill=False)]
    wall(F, mi, mi, 17.0, 23.0, FLOOR - .05, lambda t: NS + math.sqrt(max(NV * NV - (t - 20) ** 2, 0.0)), .35, ops, PL, PL, PS, seg=14, tops=tuple(np.linspace(17.2, 22.8, 15)))
    arch_ring(mi, F, 20.0, FLOOR + 2.75, 1.05, 1.22, -.36, .06, COL["wains"], 16, jamb=FLOOR); arch_ring(mi, F, 20.0, 9.55, 1.35, 1.55, 0, .06, PL2, 18, jamb=LOFT)
    for s in (-1, 1):                                                              # 활짝 열어 둔 방풍문
        a, b = sorted((s * 1.06, s * 1.11)); ubox(mi, TW1 + .02, TW1 + .98, FLOOR + .02, FLOOR + 2.6, a, b, COL["door"])
        for k in range(2): y0 = FLOOR + .25 + 1.25 * k; ubox(mi, TW1 + .17, TW1 + .83, y0, y0 + (.75 if k == 0 else .95), *sorted((s * 1.045, s * 1.125)), COL["door2"] if k == 0 else COL["slat"])
    mc.quad(V3(.5, 12.1, -2.0), V3(TW1, 12.1, -2.0), V3(TW1, 12.1, 2.0), V3(.5, 12.1, 2.0), PS)
    mc.quad(V3(.5, LOFT - .5, -2.0), V3(TW1, LOFT - .5, -2.0), V3(TW1, LOFT - .5, 2.0), V3(.5, LOFT - .5, 2.0), PL2); mi.quad(V3(.5, LOFT, -2.0), V3(TW1, LOFT, -2.0), V3(TW1, LOFT, 2.0), V3(.5, LOFT, 2.0), COL["pew3"])
    # 기둥: 매끈한 회색 밑동(1 m) + 옅은 몸 + 깎은 머리
    for u in COLS_U:
        for s in (-1, 1):
            v = s * COL_V; ubox(mi, u - .44, u + .44, FLOOR, FLOOR + .10, v - .44, v + .44, C2)
            lathe_r(mi, u, v, [(.42, FLOOR + .10), (.42, FLOOR + .16), (.365, FLOOR + .24), (.355, FLOOR + 1.02), (.325, FLOOR + 1.06), (.315, FLOOR + 1.12), (.315, FLOOR + 3.2), (.285, ARCH_Y - .52), (.33, ARCH_Y - .50), (.33, ARCH_Y - .45), (.295, ARCH_Y - .43),
                                (.31, ARCH_Y - .34), (.36, ARCH_Y - .24), (.43, ARCH_Y - .15)], [C2, C2, C2, C2, CO, CO, CO, CA, CA, CA, CA, CA, CA], 20, ycap=False)
            for (h, ya, yb) in ((.40, -.15, -.10), (.45, -.10, -.0)): ubox(mi, u - h, u + h, ARCH_Y + ya, ARCH_Y + yb, v - h, v + h, CA)
    # 아치 벽(신자석 쪽 |v| 3.0 · 옆 복도 쪽 3.42)
    ed = [TW1] + COLS_U + [CW]
    for s in (-1, 1):
        F = WF((0.0, s * NV), (40.0, s * NV), (20, s * 20.0)); G = side_at(s, AV0)       # F: 신자석을 보는 면 (t = u)
        ops = []
        for a, b in zip(ed[:-1], ed[1:]): a2, b2 = a + (.31 if a > 5 else .18), b - (.31 if b < CW - .1 else .18); ops.append(arch_op((a2 + b2) / 2, b2 - a2, ARCH_Y, ARCH_Y, sill=False))
        wall(F, mi, mi, TW1, CW, ARCH_Y, NS + .02, AV0 - NV, ops, PL, PL, PS, seg=16)
        for op in ops:
            for FF, t in ((F, op["t"]), (G, op["t"] + 20)): arch_ring(mi, FF, t, ARCH_Y, op["w"] / 2, op["w"] / 2 + .17, 0, .045, PL2, 18)
        F.box(mi, TW1, CW, NS - .20, NS - .02, 0, .10, PL2); F.box(mi, TW1, CW, NS - .02, NS + .06, 0, .16, PL2)
        for uu, w in ((TW1 + .09, .18), (CW - .09, .18)): ubox(mi, uu - w / 2, uu + w / 2, FLOOR, ARCH_Y, *sorted((s * NV, s * AV0)), PL); ubox(mi, uu - w / 2 - .05, uu + w / 2 + .05, ARCH_Y - .16, ARCH_Y, *sorted((s * (NV - .05), s * (AV0 + .05))), CA)
    # 신자석 둥근 천장 + 가로 띠
    n = 20; A = np.linspace(0, math.pi, n + 1); q = lambda u, a, r=NV: V3(u, NS + r * math.sin(a), r * math.cos(a))
    for a, b in zip(ed[:-1], ed[1:]):
        for k in range(n): mc.quad(q(a, A[k]), q(b, A[k]), q(b, A[k + 1]), q(a, A[k + 1]), PL2 if 3 < k < n - 4 else PL)
    for u in COLS_U:
        for k in range(n):
            a0, a1 = A[k], A[k + 1]; r = NV - .07; mc.quad(q(u - .16, a0, r), q(u + .16, a0, r), q(u + .16, a1, r), q(u - .16, a1, r), PL)
            for d in (-.16, .16): mc.quad(q(u + d, a0, r), q(u + d, a1, r), q(u + d, a1), q(u + d, a0), PS)
    # 옆 복도: 둥근 천장 + 가로 아치 + 바깥벽 기둥띠
    vr, vm = (AV1 - AV0) / 2, (AV1 + AV0) / 2; n = 12; A = np.linspace(0, math.pi, n + 1)
    for s in (-1, 1):
        g = lambda u, a, r=vr: V3(u, AS + r * math.sin(a), s * (vm + r * math.cos(a)))
        for a, b in zip([.7] + ed[:-1], ed):
            uc, ru = (a + b) / 2, (b - a) / 2 - .16; nu = 14; U_ = [a] + [uc - ru * math.cos(x) for x in np.linspace(0, math.pi, nu + 1)] + [b]
            hv = lambda u, x: max(AS + vr * math.sin(x), AS + .04 + (1.62 - .40 * (1 + math.cos(x)) / 2) * math.sqrt(max(1 - ((u - uc) / ru) ** 2, 0.0)) if abs(u - uc) < ru else 0.0)
            pt = lambda u, x: V3(u, hv(u, x), s * (vm + vr * math.cos(x)))
            for u0, u1 in zip(U_[:-1], U_[1:]):
                for k in range(n): mc.quad(pt(u0, A[k]), pt(u1, A[k]), pt(u1, A[k + 1]), pt(u0, A[k + 1]), PL2 if 2 < k < n - 3 else PL)
                mc.quad(V3(u0, AS - .1, s * AV1), V3(u1, AS - .1, s * AV1), pt(u1, 0.0), pt(u0, 0.0), PL)                       # 바깥벽 위 반달 벽
        for u in [TW1] + COLS_U:
            for k in range(n):
                a0, a1 = A[k], A[k + 1]; r = vr - .12; mc.quad(g(u - .16, a0, r), g(u + .16, a0, r), g(u + .16, a1, r), g(u - .16, a1, r), PL)
                for d in (-.16, .16): mc.quad(g(u + d, a0, r), g(u + d, a1, r), g(u + d, a1), g(u + d, a0), PS)
        mi.quad(V3(.7, FLOOR, s * 3.02), V3(TW1, FLOOR, s * 3.02), V3(TW1, 11, s * 3.02), V3(.7, 11, s * 3.02), PL)
        W = WF((0.0, s * AV1), (40.0, s * AV1), (20, s * 20.0))                             # 바깥벽 안쪽 면 (t = u)
        for u in [TW1] + COLS_U:
            W.box(mi, u - .22, u + .22, FLOOR + 1.46, AS - .12, 0, .11, PL2); W.box(mi, u - .28, u + .28, AS - .30, AS - .10, 0, .17, CA); W.box(mi, u - .25, u + .25, AS - .42, AS - .36, 0, .14, CA)
        wt = FLOOR + 1.42
        for a, b in zip([.72] + ed[:-1], ed):                                         # 징두리 판벽: 틀 + 판
            W.box(mi, a, b, FLOOR, wt, .005, .045, COL["wains"], skip=("f3",)); m_ = max(2, int(round((b - a) / .62))); w = (b - a) / m_
            for k in range(m_): W.box(mi, a + w * k + .07, a + w * (k + 1) - .07, FLOOR + .26, wt - .20, .045, .062, COL["wains2"])
            W.box(mi, a, b, wt, wt + .06, 0, .085, COL["wains2"]); W.box(mi, a, b, FLOOR, FLOOR + .14, .045, .07, COL["wains2"])


def _sanctuary(mi, mc, LAMPS):
    """제단부: 단 · 남청색 벽과 반기둥 · 갈빗대 천장 · 옛 제대와 감실 탑 · 새 제대 · 주교좌 · 매단 등."""
    Y, AP, AP2, PL, PL2, CA = SANCT, COL["apse"], COL["apse2"], COL["plaster"], COL["plaster2"], COL["capital"]; MB, M2, W, G, CR = COL["marble"], COL["marble2"], COL["white"], COL["gold"], COL["carpet"]
    for k in range(3): ubox(mi, SU + .30 * k - .6, SU + .30 * (k + 1) - .59, FLOOR - .02, FLOOR + .18 * (k + 1), -SV, SV, MB, top=CR); ubox(mi, SU + .30 * k - .62, SU + .30 * k - .57, FLOOR + .18 * (k + 1) - .035, FLOOR + .18 * (k + 1) + .004, -SV, SV, M2)
    u0 = SU + .30
    mi.quad(V3(u0, Y, -SV), V3(CW, Y, -SV), V3(CW, Y, SV), V3(u0, Y, SV), CR)
    for s in (-1, 1): mi.quad(V3(SU - .6, FLOOR, s * SV), V3(CW, FLOOR, s * SV), V3(CW, Y, s * SV), V3(SU - .6, Y, s * SV), MB)
    ri = AR * math.cos(math.pi / 8) - .46; V = [(AC + ri / math.cos(math.pi / 8) * math.cos(math.radians(a)), ri / math.cos(math.pi / 8) * math.sin(math.radians(a))) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)]
    fan(mi, [V3(CW, Y, -ri)] + [V3(a, Y, b) for a, b in V] + [V3(CW, Y, ri)], CR)
    # 제단 아치 벽: 옆 복도 동쪽 끝 벽 + 아치 두께
    F = front_at(CW)
    for s in (-1, 1):
        a, b = sorted((20 + s * 2.95, 20 + s * AV1)); F.box(mi, a, b, FLOOR - .02, NS + .5, -.45, 0, PL); F.box(mi, *sorted((20 + s * SV, 20 + s * AV1)), FLOOR, FLOOR + 1.42, 0, .05, COL["wains"])
        F.box(mi, *sorted((20 + s * 2.95, 20 + s * 3.35)), Y, NS - .25, 0, .12, PL2); F.box(mi, *sorted((20 + s * 2.88, 20 + s * 3.42)), NS - .25, NS + .02, -.5, .18, CA)
        mi.quad(V3(CW + .5, Y, s * 2.95), V3(CW + .5, Y, s * ri), V3(CW + .5, AE, s * ri), V3(CW + .5, AE, s * 2.95), AP)
        mi.quad(V3(CW + .5, Y, s * (ri + .05)), V3(V[0][0], Y, s * (ri + .05)), V3(V[0][0], AE + .3, s * (ri + .05)), V3(CW + .5, AE + .3, s * (ri + .05)), AP)
    n = 22; A = np.linspace(0, math.pi, n + 1)
    for k in range(n):
        for r0, r1, ua, ub, c in ((2.95, 2.95, CW, CW + .5, PL2), (2.95, 3.12, CW - .08, CW - .08, PL2), (3.12, 3.12, CW - .08, CW, PL2)):
            p = lambda r, a, u: V3(u, NS + r * math.sin(a), r * math.cos(a)); mc.quad(p(r0, A[k], ua), p(r0, A[k + 1], ua), p(r1, A[k + 1], ub), p(r1, A[k], ub), c)
        y_ = lambda a: V3(CW + .5, NS + 2.95 * math.sin(a), 2.95 * math.cos(a)); t_ = lambda a: V3(CW + .5, max(AE, NS + 2.95 * math.sin(a)) + 1.6, 2.95 * math.cos(a)); mc.quad(y_(A[k]), y_(A[k + 1]), t_(A[k + 1]), t_(A[k]), AP)
    # 다섯 면: 판벽 · 벽 · 모서리 반기둥 · 박공 갈빗대 · 꼭대기로 모이는 갈빗대
    cap, pk, top = 10.75, 12.15, V3(AC, 14.35, 0)
    for k in range(5):
        F = WF(V[k], V[k + 1], (V[k][0] + V[k + 1][0] - AC, V[k][1] + V[k + 1][1]))        # 안쪽을 보는 면
        L = F.L; F.box(mi, 0, L, Y, 4.62, -.02, .0, AP); F.box(mi, 0, L, Y, Y + 1.85, 0, .06, COL["wains"]); F.box(mi, 0, L, Y + 1.85, Y + 1.95, 0, .12, COL["wains2"])
        for j in range(4):
            a, b = L * (j + .08) / 4, L * (j + .92) / 4; F.box(mi, a, b, Y + .18, Y + .72, .06, .085, COL["wains2"]); op = arch_op((a + b) / 2, b - a - .12, Y + .85, Y + 1.35, sill=False); fan(mi, opening_shape(op, .075, F, 8), COL["wains2"])
            arch_ring(mi, F, (a + b) / 2, Y + 1.35, (b - a) / 2 - .07, (b - a) / 2, .06, .10, COL["pew3"], 8, jamb=Y + .85)
    Vc = [(AC + ri * 1.055 * math.cos(math.radians(a)), ri * 1.055 * math.sin(math.radians(a))) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5)]
    for (a, b) in Vc:
        lathe_r(mi, a, b, [(.30, Y), (.30, Y + .22), (.235, Y + .34), (.225, cap - .55), (.27, cap - .53), (.27, cap - .46), (.235, cap - .44), (.26, cap - .30), (.35, cap - .12), (.37, cap - .10), (.37, cap)], [COL["column2"], COL["column2"], COL["column"], CA, CA, CA, CA, CA, CA, CA], 14)
    rib = lambda k, t: V3(*(lambda b: (b[0] + (top[0] - b[0]) * (1 - math.cos(t * math.pi / 2)), cap + (top[1] - cap) * math.sin(t * math.pi / 2), b[1] * math.cos(t * math.pi / 2)))(Vc[k]))
    T_ = np.linspace(0, 1, 9)
    for k in range(5):
        md = V3((V[k][0] + V[k + 1][0]) / 2, pk, (V[k][1] + V[k + 1][1]) / 2); ridge = lambda t: md * (1 - t) + top * t + V3(0, .55 * math.sin(math.pi * t), 0)
        for kk in (k, k + 1):
            for t0, t1 in zip(T_[:-1], T_[1:]):
                for f0, f1 in ((0, .5), (.5, 1)): a0, a1, b0, b1 = rib(kk, t0), rib(kk, t1), ridge(t0), ridge(t1); mc.quad(a0 + (b0 - a0) * f0, a0 + (b0 - a0) * f1, a1 + (b1 - a1) * f1, a1 + (b1 - a1) * f0, AP2)
            e = V3(Vc[kk][0], cap + .02, Vc[kk][1]); tube(mc, [e, md + V3(0, .03, 0)], .10, PL2, 6)
            d = (md - e); mc.tri(V3(V[kk][0], cap - .1, V[kk][1]), V3(md[0], cap - .1, md[2]), md, AP)                                   # 박공 안쪽 벽
        tube(mc, [ridge(t) + V3(0, -.02, 0) for t in T_], .035, PL2, 4)
    for k in range(6): tube(mc, [rib(k, t) for t in T_], .10, PL2, 6)
    for s in (-1, 1): mc.quad(V3(CW + .5, cap, s * ri), V3(Vc[0][0], cap, s * ri), rib(0 if s < 0 else 5, .5), V3(CW + .5, 13.2, s * 2.2), AP2); mc.quad(V3(CW + .5, 13.2, s * 2.2), rib(0 if s < 0 else 5, .5), top, V3(CW + .5, 14.2, 0), AP2)
    ball(mc, top[0], top[1] - .1, 0, .26, PL2, 10, 6)
    # 옛 제대(흰 돌) + 고딕 감실 탑 + 예수 성심상 + 천사 둘
    H = 41.1; ubox(mi, H - 1.1, H + .9, Y, Y + .18, -2.3, 2.3, MB, top=CR); ubox(mi, H - .8, H + .9, Y + .18, Y + .36, -2.0, 2.0, MB, top=CR); y0 = Y + .36
    ubox(mi, H - .30, H + .55, y0, y0 + .98, -1.55, 1.55, MB); ubox(mi, H - .38, H + .6, y0 + .98, y0 + 1.06, -1.65, 1.65, W); Fh = front_at(H - .30)
    for j in range(5):                                                             # 앞면 아치 다섯 칸
        t = 20 + (j - 2) * .60; op = arch_op(t, .40, y0 + .16, y0 + .56, sill=False); fan(mi, opening_shape(op, .012, Fh, 8), COL["gold2"] if j == 2 else M2); arch_ring(mi, Fh, t, y0 + .56, .20, .26, 0, .05, W, 10, jamb=y0 + .14)
        for q_ in (-.30, .30): p = Fh.p(t + q_, 0, .04); colonnette(mi, p[0], p[2], y0 + .06, y0 + .62, .030, W, 6)
    ubox(mi, H, H + .55, y0 + 1.06, y0 + 1.40, -1.45, 1.45, MB); y1 = y0 + 1.06
    for s in (-1, 1):
        for vv in (.75, 1.0, 1.25): lathe_r(mi, H + .18, s * vv, [(.055, y1 + .34), (.03, y1 + .40), (.02, y1 + .74), (.045, y1 + .78)], G, 8); lathe_r(mi, H + .18, s * vv, [(.016, y1 + .78), (.016, y1 + 1.12)], W, 6)
        angel(mi, H - .02, y1, s * 1.78, math.pi + s * .5, COL["pink"] if s > 0 else COL["teal"], .95)
        ubox(mi, H - .2, H + .3, Y + .36, y1, *sorted((s * 1.56, s * 2.02)), MB)
    Fs = front_at(H - .12); ubox(mi, H - .12, H + .42, y1, y1 + 1.15, -.36, .36, W)          # 감실: 금빛 문
    op = arch_op(20, .40, y1 + .22, y1 + .66, sill=False); fan(mi, opening_shape(op, .012, Fs, 10), G); arch_ring(mi, Fs, 20, y1 + .66, .20, .27, 0, .05, W, 12, jamb=y1 + .18); F_ = Fs; F_.box(mi, 19.985, 20.015, y1 + .34, y1 + .68, .012, .03, COL["gold2"]); F_.box(mi, 19.92, 20.08, y1 + .52, y1 + .55, .012, .03, COL["gold2"])
    o4 = math.pi / 4
    for (q_, h0, hh) in ((.36, 1.15, .75), (.62, .34, 1.25)):                         # 작은 첨탑들
        for s in (-1, 1): lathe_r(mi, H + .12, s * q_, [(.085, y1 + h0), (.085, y1 + h0 + hh * .45), (.11, y1 + h0 + hh * .47), (.01, y1 + h0 + hh)], W, 4, o4); ball(mi, H + .12, y1 + h0 + hh + .03, s * q_, .03, G, 6, 4)
    gable_cap(mi, Fs, 20, y1 + 1.15, .86, .10, 0, .10, W, .62); lathe_r(mi, H + .15, 0, [(.40, y1 + 1.15), (.40, y1 + 1.30), (.28, y1 + 1.34), (.28, y1 + 1.95), (.36, y1 + 2.0)], [W, MB, W, W], 4, o4)
    gable_cap(mi, Fs, 20, y1 + 1.95, .60, .08, -.02, .05, W, .45)
    Ft = front_at(H - .06); op = arch_op(20, .26, y1 + 1.42, y1 + 1.70, sill=False); fan(mi, opening_shape(op, .02, Ft, 8), COL["gold2"])
    for s in (-1, 1): lathe_r(mi, H + .15, s * .34, [(.06, y1 + 1.35), (.06, y1 + 2.1), (.005, y1 + 2.6)], W, 4, o4)
    lathe_r(mi, H + .15, 0, [(.24, y1 + 2.0), (.18, y1 + 2.12), (.18, y1 + 2.30), (.24, y1 + 2.36)], MB, 12)
    statue(mi, H + .15, y1 + 2.36, 0, math.pi, COL["cream"], COL["red"], h=1.45, pose="open", halo=G)
    # 벽 받침 위 성모상(북)·요셉상(남)
    for s, ro, ma, po in ((-1, COL["mary"], COL["teal"], "open"), (1, M("#c9a878", "plain"), COL["joseph"], "hold")):
        vx, vz = Vc[1] if s < 0 else Vc[4]; d = np.array([vx - AC, vz]); d /= np.linalg.norm(d); a_, b_ = AC + d[0] * (ri - .42), d[1] * (ri - .42); ya = math.atan2(d[1], -d[0]); a_ += .55
        lathe_r(mi, a_, b_, [(.10, 3.55), (.22, 3.80), (.36, 4.0), (.38, 4.12)], COL["wains2"], 10); statue(mi, a_, 4.12, b_, math.pi + (.35 if s < 0 else -.35), ro, ma, h=1.5, pose=po, halo=None, hair=COL["white"] if s < 0 else None, beard=s > 0)
    # 새 제대: 나무 탁자 + 흰 레이스 보 + 긴 초 둘
    T0 = 36.9; ubox(mi, T0, T0 + .95, Y + .92, Y + 1.0, -1.35, 1.35, COL["pew2"]); ubox(mi, T0 + .12, T0 + .83, Y, Y + .92, -1.1, 1.1, COL["pew2"]); Fa = front_at(T0 + .12)
    for j in range(4): t = 20 - .81 + .54 * j; op = arch_op(t, .38, Y + .14, Y + .55, sill=False); fan(mi, opening_shape(op, .012, Fa, 8), COL["pew3"]); arch_ring(mi, Fa, t, Y + .55, .19, .24, 0, .035, COL["pew"], 10, jamb=Y + .12)
    ubox(mi, T0 - .02, T0 + .97, Y + 1.0, Y + 1.015, -1.40, 1.40, COL["lace"])
    for (a, b) in ((T0 - .025, T0 - .015), (T0 + .965, T0 + .975)): ubox(mi, a, b, Y + .78, Y + 1.0, -1.40, 1.40, COL["lace"])
    scallop(mi, front_at(T0 - .02), 18.6, 21.4, Y + .80, .10, 0, .01, 20, COL["lace"], pend=.5)
    for vv in (-1.75, 1.75): lathe_r(mi, T0 + .4, vv, [(.14, Y), (.10, Y + .05), (.025, Y + .10), (.025, Y + .85), (.07, Y + .90)], COL["brass"], 10); lathe_r(mi, T0 + .4, vv, [(.045, Y + .9), (.045, Y + 1.75)], W, 8); LAMPS.setdefault("candle", []).append([T0 + .4, Y + 1.82, vv])
    obox(mi, (T0 + .35, Y + 1.02, -.22), (.30, .06, 0), (-.02, .03, 0), (0, 0, .44), W)                             # 미사 책
    # 독서대 둘(밝은 나무), 감실 등, 주교좌와 둥근 문장판
    for s in (-1, 1): ubox(mi, SU + .55, SU + .95, Y, Y + 1.08, *sorted((s * 2.1, s * 2.65)), M("#c08a4a", "hwood")); obox(mi, (SU + .40, Y + 1.06, min(s * 2.05, s * 2.70)), (.56, .20, 0), (0, .035, 0), (0, 0, .65), M("#b27c3e", "hwood"))
    lathe_r(mi, 40.6, 2.35, [(.10, Y), (.03, Y + .06), (.02, Y + 1.5), (.08, Y + 1.55)], COL["brass"], 8); ball(mi, 40.6, Y + 1.66, 2.35, .075, COL["red"], 8, 6); LAMPS.setdefault("red", []).append([40.6, Y + 1.66, 2.35])
    B, vc = COL["wains2"], 4.25; u1 = CW - .05
    ubox(mi, u1 - .75, u1, Y, Y + .14, vc - .55, vc + .55, B); ubox(mi, u1 - .65, u1 - .05, Y + .14, Y + .52, vc - .36, vc + .36, B); ubox(mi, u1 - .62, u1 - .10, Y + .52, Y + .60, vc - .32, vc + .32, M("#33202a", "plain")); ubox(mi, u1 - .12, u1 - .02, Y + .52, Y + 1.75, vc - .38, vc + .38, B)
    ubox(mi, u1 - .14, u1 - .11, Y + .62, Y + 1.66, vc - .30, vc + .30, M("#33202a", "plain")); gable_cap(mi, front_at(u1 - .12), 20 + vc, Y + 1.75, .80, .10, 0, .06, COL["pew2"], .16); ubox(mi, u1 - .145, u1 - .135, Y + 1.10, Y + 1.40, vc - .12, vc + .12, COL["gold2"])
    for s in (-1, 1): ubox(mi, u1 - .62, u1 - .05, Y + .78, Y + .84, *sorted((vc + s * .33, vc + s * .41)), COL["pew2"]); ubox(mi, u1 - .62, u1 - .55, Y + .14, Y + .80, *sorted((vc + s * .34, vc + s * .40)), B)
    Fp = front_at(CW); ring_band(mi, Fp, 20 + vc, Y + 2.65, .42, .46, 0, .05, COL["brass"], 28); fan(mi, [Fp.p(20 + vc + .42 * math.cos(a), Y + 2.65 + .42 * math.sin(a), .03) for a in np.linspace(0, 2 * math.pi, 29)[:-1]], M("#4a4c55", "plain"))
    Fp.box(mi, 20 + vc - .13, 20 + vc + .13, Y + 2.50, Y + 2.78, .03, .045, COL["gold"]); fan(mi, [Fp.p(20 + vc + .13 * math.cos(a), Y + 2.50 + .12 * math.sin(a), .045) for a in np.linspace(math.pi, 2 * math.pi, 9)], COL["gold"])
    for s in (-1, 1): tube(mi, [Fp.p(20 + vc + s * x, Y + 2.65 + yy, .045) for x, yy in ((.02, .28), (.14, .26), (.22, .16), (.20, .02), (.22, -.14))], .012, COL["gold"], 4); ubox(mi, SU + .9, SU + 1.4, Y, Y + .45, *sorted((s * 3.8, s * 4.3)), COL["pew2"])
    tube(mi, [Fp.p(20 + vc, Y + 2.28, .045), Fp.p(20 + vc, Y + 2.98, .045)], .011, COL["gold"], 4)
    # 가운데 매단 등: 은빛 줄기 + 흰 원통 갓 열여덟
    lu, ly = 38.3, 8.35; lathe_r(mc, lu, 0, [(.016, ly + .9), (.016, 14.3)], COL["iron"], 5, ycap=False); lathe_r(mc, lu, 0, [(.05, ly - .55), (.22, ly - .42), (.20, ly - .30), (.07, ly - .18), (.10, ly + .45), (.17, ly + .60), (.17, ly + .72), (.04, ly + .9)], COL["chrome"], 12)
    for (n, r, dy) in ((10, 1.15, -.12), (8, .68, .22)):
        for k in range(n):
            a = 2 * math.pi * k / n + dy; d = V3(math.cos(a), 0, math.sin(a)); c = V3(lu, ly, 0); e = c + d * r + V3(0, dy, 0)
            tube(mc, [c + d * .12 + V3(0, -.2, 0), c + d * r * .55 + V3(0, dy - .28, 0), c + d * r * .9 + V3(0, dy - .18, 0), e], .014, COL["chrome"], 5); lathe_r(mc, e[0], e[2], [(.05, e[1]), (.085, e[1] + .03), (.085, e[1] + .30), (.0, e[1] + .30)], [COL["chrome"], W, W], 10)
    LAMPS.setdefault("in", []).append([lu, ly, 0.0])


def _loft(mi, mc):
    """성가대석(다락)과 파이프 오르간, 북쪽 옆 복도의 곧은 계단(줄로 막아 둠)."""
    PL, PL2, W1, W2 = COL["plaster"], COL["plaster2"], COL["wains"], COL["wains2"]
    ubox(mi, TW1, LOFT_U + .15, LOFT - .42, LOFT, -NV - .02, NV + .02, PL2, top=COL["pew3"]); Fl = back_at(LOFT_U + .15)
    for d0, d1, ya, yb, c in ((0, .10, -.46, -.34, PL2), (0, .06, -.34, .02, PL), (0, .12, .02, .10, PL2)): Fl.box(mi, 17.0, 23.0, LOFT + ya, LOFT + yb, d0, d1, c)
    Fl.box(mi, 17.0, 23.0, LOFT + .10, LOFT + .98, -.12, .0, W1); Fl.box(mi, 17.0, 23.0, LOFT + .98, LOFT + 1.08, -.18, .07, W2)                     # 난간: 아치 무늬 나무 판
    for k in range(12): t = 17.25 + .5 * k; op = arch_op(t, .30, LOFT + .24, LOFT + .64, sill=False); fan(mi, opening_shape(op, .012, Fl, 8), W2); arch_ring(mi, Fl, t, LOFT + .64, .15, .19, 0, .03, COL["pew2"], 8, jamb=LOFT + .22)
    for s in (-1, 1): ubox(mi, TW1, LOFT_U, LOFT + .02, LOFT + 1.0, *sorted((s * 2.92, s * 3.0)), W1) if s > 0 else [ubox(mi, a, b, LOFT + .02, LOFT + 1.0, -3.0, -2.92, W1) for a, b in ((TW1, 8.7), (10.1, LOFT_U))]
    for s in (-1, 1): organ(mi, TW1 + .15, s * 2.05, 1.35, LOFT, 5.0, 9)
    ubox(mi, 6.2, 6.8, LOFT, LOFT + 1.1, -.75, .75, W1, top=W2); ubox(mi, 6.8, 7.0, LOFT + .72, LOFT + .78, -.65, .65, COL["white"]); ubox(mi, 7.15, 7.5, LOFT + .45, LOFT + .5, -.55, .55, COL["pew2"])
    for s in (-.5, .5): ubox(mi, 7.2, 7.45, LOFT, LOFT + .45, s - .04, s + .04, COL["pew2"])
    n = 28; r, t = (LOFT - FLOOR) / n, .265; x0 = 8.75 - t * n                                      # 계단: 서쪽에서 올라 동쪽 참으로
    for k in range(n): ubox(mi, x0 + t * k, x0 + t * (k + 1) + .02, FLOOR + r * max(0, k - 1.4), FLOOR + r * (k + 1), -4.75, -3.72, COL["wains2"], top=COL["pew3"])
    ubox(mi, 8.75, 10.15, LOFT - .22, LOFT, -4.75, -3.0, COL["wains2"], top=COL["pew3"])
    for vv in (-4.72, -3.75):
        for k in range(0, n, 2): p = V3(x0 + t * (k + .5), FLOOR + r * (k + 1), vv); tube(mi, [p, p + V3(0, .92, 0)], .016, COL["iron"], 4)
        tube(mi, [V3(x0 + t * .5, FLOOR + r + .92, vv), V3(x0 + t * (n - .5), LOFT + .92, vv)], .032, COL["pew2"], 6)
    for a, b in ((V3(8.75, LOFT, -4.72), V3(10.12, LOFT, -4.72)), (V3(10.12, LOFT, -4.72), V3(10.12, LOFT, -3.45))):
        tube(mi, [a + V3(0, .95, 0), b + V3(0, .95, 0)], .032, COL["pew2"], 6)
        for k in range(6): p = a + (b - a) * k / 5; tube(mi, [p, p + V3(0, .95, 0)], .016, COL["iron"], 4)
    for vv in (-4.78, -3.68): lathe_r(mi, x0 - .35, vv, [(.15, FLOOR), (.13, FLOOR + .04), (.025, FLOOR + .06), (.025, FLOOR + .92), (.05, FLOOR + .98)], COL["brass"], 8)             # 막아 둔 줄
    tube(mi, [V3(x0 - .35, FLOOR + .9 - .18 * math.sin(math.pi * q), -4.78 + 1.1 * q) for q in np.linspace(0, 1, 9)], .022, COL["red"], 6)


def build_interior(mi, mc, ART, LAMPS, SPOTS):
    _nave_shell(mi, mc); _sanctuary(mi, mc, LAMPS); _loft(mi, mc)
    # 긴 의자: 가운데 통로 양옆 넓은 줄 (기둥 자리는 비켜 나뉘어요)
    rows = np.arange(8.55, 31.6, .97)
    for u in rows:
        hit = any(abs(u + .14 - c) < .80 for c in COLS_U)
        for s in (-1, 1):
            if s < 0 and u < 10.4: spans = ((.92, 2.65),)                                       # 북쪽 뒤는 계단 자리
            else: spans = ((.92, 2.68), (3.72, 5.30)) if hit else ((.92, 5.30),)
            for a, b in spans: pew(mi, float(u), *sorted((s * a, s * b)))
    for s in (-1, 1): ubox(mi, rows[-1] + .95, rows[-1] + 1.02, FLOOR, FLOOR + .86, *sorted((s * .92, s * 2.68)), COL["pew"]); ubox(mi, rows[-1] + .78, rows[-1] + 1.04, FLOOR + .86, FLOOR + .90, *sorted((s * .90, s * 2.70)), COL["pew2"])
    # 매단 등: 기둥과 기둥 사이 (아치 한가운데)
    ed = COLS_U
    for a, b in zip(ed[:-1], ed[1:]):
        for s in (-1, 1): u = (a + b) / 2; globe3(mc, u, FLOOR + 3.75, s * COL_V, ARCH_Y + 1.42); LAMPS.setdefault("in", []).append([u, FLOOR + 3.9, s * COL_V])
    for s in (-1, 1): globe3(mc, 2.6, FLOOR + 3.5, s * 5.1, AS + 1.70); LAMPS["in"].append([2.6, FLOOR + 3.7, s * 5.1])
    globe3(mc, 2.45, FLOOR + 3.2, 0.0, LOFT - .5); LAMPS["in"].append([2.45, FLOOR + 3.3, 0.0]); LAMPS["in"].append([8.0, FLOOR + 3.6, 0.0]); globe3(mc, 8.0, FLOOR + 3.6, 0.0, LOFT - .42)
    n = 0
    for s in (-1, 1):                                                             # 십자가의 길: 북쪽 앞에서 뒤로 1~7, 남쪽 뒤에서 앞으로 8~14
        W = WF((0.0, s * AV1), (40.0, s * AV1), (20, s * 20.0)); us = [u for u in COLS_U if not (s < 0 and u < 5)][:8]; us = [u for u in us if u > 8 or s > 0][:7] if s > 0 else us[1:][::-1]
        V_ = AV1 - .11; W = WF((0.0, s * V_), (40.0, s * V_), (20, s * 20.0))
        for u in us: n += 1; station(mi, W, u, FLOOR + 3.15, n); ubox(mi, u - .07, u + .07, FLOOR + 2.40, FLOOR + 2.52, *sorted((s * (AV1 - .13), s * (AV1 - .11))), COL["brass"])
    for s in (-1, 1):                                                             # 성수대 · 앞쪽 옆 탁자 · 게시판
        lathe_r(mi, TW1 + .55, s * 1.75, [(.20, FLOOR), (.16, FLOOR + .08), (.07, FLOOR + .18), (.06, FLOOR + .72), (.20, FLOOR + .84), (.25, FLOOR + .98), (.21, FLOOR + .98), (.05, FLOOR + .90)], [COL["marble2"], COL["marble2"], COL["marble"], COL["marble2"], COL["marble2"], COL["marble"], COL["glass"]], 14)
        ubox(mi, 34.5, 35.2, FLOOR, FLOOR + .92, *sorted((s * 5.75, s * 6.6)), COL["pew2"], top=COL["pew"])
    W = WF((0.0, 6.9), (40.0, 6.9), (20, 20.0)); W.box(mi, 1.0, 1.65, FLOOR + 1.55, FLOOR + 2.4, 0, .05, COL["pew2"]); W.box(mi, 1.06, 1.59, FLOOR + 1.61, FLOOR + 2.34, .05, .055, M("#cdbf9a", "plain"))
    W = WF((0.0, -6.9), (40.0, -6.9), (20, -20.0)); W.box(mi, 4.0, 4.08, FLOOR + 1.5, FLOOR + 1.9, 0, .04, COL["pew2"])
    SPOTS.update(altar=(31.9, FLOOR, 0.0), nave=(19.0, FLOOR, 0.0), inside=(5.6, FLOOR, 0.0), pew=(19.28, FLOOR, 1.8), windows=(16.65, FLOOR, -6.0), door=(-3.4, 0.0, 0.0))


def build():
    out, inner, ceil = Mesh(), Mesh(), Mesh(); ART, LAMPS, SPOTS = [], {}, {}
    build_exterior(out, inner, ART, LAMPS); build_interior(inner, ceil, ART, LAMPS, SPOTS)
    return dict(out=out, inner=inner, ceil=ceil, art=ART, lamps=LAMPS, spots=SPOTS)


if __name__ == "__main__":
    R = build()
    for k in ("out", "inner", "ceil"): print(k, "tris", len(R[k].i) // 3)
    print("art", len(R["art"]), "lamps", {k: len(v) if isinstance(v[0], list) else 1 for k, v in R["lamps"].items()}, "spots", R["spots"])
