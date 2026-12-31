"""구역 제물량로166번길 북쪽 토막: 35번길 네거리와 39번길 오거리 사이 — 답동성당 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진. 앞면·간판·바닥: 거리사진(2023년 7월, 이 토막의 가장 새 사진) 두 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지는 빼고, 음식 사진과 그림은 비슷한 빛깔 무늬로만). 어림한 것: 건물 뒷면과 지붕, 가게 안, 3층 창, 세워 둔 차."""
from dapdong_w35k import *
from baedari_x1 import arrow
import dapdong_w16_geo as G6
ZONE = [tuple(q) for q in G6.ZONE]; WH = "#e6e5df"; GONE = []
U = np.array((9.35, -18.85)) / math.hypot(9.35, 18.85); N_ = np.array((-U[1], U[0])); O = np.array((-338.45, 82.75))      # U: 북쪽으로, N_: 동쪽으로, O: 서쪽 집줄의 남쪽 끝
X = lambda s, d: tuple(O + U * s + N_ * d); YY = lambda x, z: float(np.interp(z, (70, 74, 78, 84, 88), (-21.24, -21.27, -21.35, -21.43, -21.4)))
CTL = [(*X(s, d), YY(*X(s, d)) - .008 * abs(d - 3.4)) for s in np.arange(-3, 9, 2.) for d in (.3, 1.8, 3.4, 5.2, 7.2)]
def build():
    import dapdong_w16n as HN
    h = Hand("w16", ZONE, CTL, seed=1361, join="dapdong_w16"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    A("sett", Pg([X(-4, .95), X(12, .95), X(12, 5.9), X(-4, 5.9)]), col="#9aa1a4", mat="slab", lift=.0); A("stone", Pg([X(-4, 5.9), X(12, 5.9), X(12, 9), X(-4, 9)]), col="#cdb998", mat="slab", lift=.02); A("stone", Pg([X(-4, -2), X(12, -2), X(12, .95), X(-4, .95)]), col="#c3b8a6", mat="slab", lift=.02)
    A("conc", Z.difference(h.used), col="#a9a7a1", lift=-.02); marks(h); h.bake(); y = YY(-333, 79); HN.boutique(h, y); HN.camino(h, y + .03); HN.zipp(h, y - .02); street(h); return h
def marks(h):
    P_ = h.paint; [P_(LineString([X(s, .95), X(s, 5.9)]).buffer(.02), "#5f676b", lift=.004, trim=False) for s in np.arange(-3.6, 9, .95)]; [P_(LineString([X(-3.6 + .95 * k, .95 + b), X(-3.6 + .95 * (k + 1), .95 + b)]).buffer(.018), "#5f676b", lift=.004, trim=False) for k in range(13) for b in np.arange(.5 + .45 * (k % 2), 4.9, .98)]
    [P_(LineString([X(-4, d), X(12, d)]).buffer(.03), "#7f7a70", lift=.022, trim=False) for d in (.93, 5.92)]; P_(Point(*X(1.6, 4.2)).buffer(.34), "#5f6466", lift=.012, trim=False); P_(Point(*X(1.6, 4.2)).buffer(.28), "#83888a", lift=.016, trim=False); arrow(h, X(5.4, 3.4), U, 2.6, WH)
def street(h):
    W, D = h.W, h.W.D; h.car(*X(3.4, 2.0), math.atan2(-U[1], U[0]), "sedan", "#1c1d20"); fr = Fr(X(-.15, .5), N_, -U)
    for x, z, c in ((*X(-1.0, 7.0), "#d8432e"),): nopark(h, x, z, .4, c=c)
    W.lines.append([*(round(float(v), 2) for v in X(3.0, 4.6)), round(math.atan2(U[1], U[0]), 3), 16.0])
