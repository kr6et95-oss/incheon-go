"""석정루·연오정 마당에서 기념탑 넓은터로 오르는 벽돌길의 바닥 무늬(구역 J5 와 J8 이 같이 써요). (2026-12-30)
블로그 사진 두 장(구글 이미지 미리보기): 베이지 벽돌 바탕, 가운데에서 2 m 떨어져 길을 따라가는 밤빛 두 줄, 그 사이 1.9 m 네모 두 칸이 붉은빛·베이지로 엇갈리고, 아래쪽에는 겹네모 무늬 칸이 밤빛 가로줄 사이에 들어 있어요."""
from handkit import *
LINE = [(274.4, -1.0), (276.4, -6.0), (278.2, -11.0), (280.3, -16.5), (282.9, -21.3), (286.0, -25.6), (289.1, -29.7), (293.8, -36.7), (296.0, -40.0)]
def curve_(P, n=40):
    P = np.array(P, float); Z = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); R = []
    for i in range(len(P) - 1):
        for t in np.arange(n) / n: a, b, c, d = Z[i:i + 4]; R.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return LineString(R + [P[-1]])
CL = curve_(LINE)
def cell(a0, a1, c0, c1):
    n = max(1, int(math.ceil((a1 - a0) / .6))); s = np.linspace(a0, a1, n + 1); L, R = [], []
    for v in s:
        p, q = (np.array(CL.interpolate(max(0, v + e)).coords[0]) for e in (-.4, .4)); t = (q - p) / np.hypot(*(q - p)); m = np.array([-t[1], t[0]]); o = np.array(CL.interpolate(max(0, v)).coords[0]); L.append(o + m * c0); R.append(o + m * c1)
    return Polygon(L + R[::-1]).buffer(0)
def side(d): return CL.parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1)
def brickpath(h, reg, on, panels=(3.0, 17.6), lift=.0):
    """panels: 겹네모 무늬 칸이 시작하는 거리(m)"""
    T = CL.length; br = [cell(0, T, c - .1, c + .1) for c in (-2.0, 2.0)]; rd = []; a, k = 0., 0; pn = sorted(panels)
    while a < T - .3:
        if pn and a >= pn[0] - .95:
            pn.pop(0); br += [cell(a, a + .2, -2.0, 2.0), cell(a + 3.2, a + 3.4, -2.0, 2.0)]; rd += [cell(a + .75, a + 2.65, -1.5, 1.5).difference(cell(a + .97, a + 2.43, -1.28, 1.28)), cell(a + 1.35, a + 2.05, -.35, .35).difference(cell(a + 1.5, a + 1.9, -.2, .2))]; a += 3.4; continue
        rd.append(cell(a, min(T, a + 1.9), *((-1.9, 0) if k % 2 else (0, 1.9)))); a += 1.9; k += 1
    U = lambda g: unary_union(g).intersection(reg)
    h.add("walk", U(br), on=on, col="#6b574e", mat="bpave", lift=lift); h.add("brickred", U(rd), on=on, col="#a5665a", mat="bpave", lift=lift); h.add("walk", reg, on=on, col="#b9aa94", mat="bpave", lift=lift)
