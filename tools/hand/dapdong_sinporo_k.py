"""신포로 동쪽 보도의 분홍·붉은 네모돌(40 cm): 세 구역이 함께 써요(신포문화의거리 끝, 35번길 모퉁이, 신포로)"""
import numpy as np, math
from cnkit import *
from shapely.geometry import Point
import shapely
from dapdong_sinporo_geo import X
PINK = "#c9b6aa"
def pink(h, s0, s1, a, b, lift=.036, seed=3, skip=None):
    """s0~s1 사이, o 가 a(s)~b(s) 인 띠에 줄눈과 섞인 빛깔(멀리서는 안 그려요)"""
    D = h.W.D; rg = np.random.default_rng(seed); K = PL("#a48f86"); Zb = h.Z.buffer(-.02); shapely.prepare(Zb); hh = lambda p, l: V(p[0], float(h.gy(*p)) + l, p[1]); f_ = lambda g, s: g(s) if callable(g) else g; ok = lambda *q: all(Zb.contains(Point(*X(*v))) and not (skip and skip(*v)) for v in q)
    def quad(s_, e_, o0, o1, c, l): D.quad(hh(X(s_, o1), l), hh(X(e_, o1), l), hh(X(e_, o0), l), hh(X(s_, o0), l), c)
    for s in np.arange(s0, s1 - .1, .4):
        lo, hi = f_(a, s), f_(b, s); n = int((hi - lo) / .4)
        for m in range(n + 1):
            o = lo + .4 * m; o1 = min(o + .4, hi)
            if o1 - o < .05 or not ok((s, o), (s + .4, o), (s + .4, o1), (s, o1)): continue
            quad(s + .007, s + .393, o - .006, o + .006, K, lift); quad(s - .007, s + .007, o, o1, K, lift)
            if rg.random() < .42: quad(s + .01, s + .39, o + .01, o1 - .01, PL(("#b08478", "#a8796c", "#d8c8bd", "#bfa79b")[int(rg.random() * 4)]), lift - .003)
