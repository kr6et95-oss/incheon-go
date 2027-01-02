"""경동사거리 구역이 함께 쓰는 것: 한 집의 다른 앞면을 Fa 처럼 다루는 틀"""
from cnkit import *
import baedari_book as BB
from dapdong_ae1 import Fa
def wallface(h, a, poly, p, q, lm):
    """집 a(Fa)의 벽 p→q 를 앞면으로 다루는 틀: 너비는 거리사진에서 잰 lm 에 맞춰요"""
    p, q = np.array(p, float), np.array(q, float); L = math.dist(p, q); c = BB.Pg(poly).representative_point(); f = Fr(tuple((p + q) / 2), (q - p) / L)
    if f.n @ (f.o - np.array((c.x, c.y))) < 0: f = Fr(f.o, -f.t)
    b = object.__new__(Fa); b.__dict__.update(h=h, W=h.W, G=h.W.G, D=h.W.D, f=f, L=L, k=L / lm, g=a.g, base=a.g, top=a.top); b.p = BB.P(h, f, L, 0, lm * 100, gy=b.g, sc=.01); b.p.s = b.k / 100; return b
def disc1(D, f, u, y, r, z, c, n=18):
    """벽에 붙은 동그라미: 앞쪽만 그려요"""
    [D.tri(f.p(u, y, z), f.p(u + r * math.cos(a), y + r * math.sin(a), z), f.p(u + r * math.cos(b), y + r * math.sin(b), z), PL(c)) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]
