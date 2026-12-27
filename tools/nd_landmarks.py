"""내동 성공회성당(1956) 걸어 보기 장면의 땅 높이와 자리: make_town.py naedong 과 make_walk_naedong.py 가 함께 써요. (AI 생성 아님, 2026-12-27)

자리·윤곽: 국토교통부 건물 자료, 길: OpenStreetMap(ODbL), 땅 높이: Copernicus GLO-30 에 거리 사진(2025-07)에서 읽은 높이 차이를 얹음.
좌표 = 지도 좌표(x 동쪽 m, z 남쪽 m). 성당 좌표: u = 후진(북동) → 종탑(남서), v = 동쪽 옆, y = 위.
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from townkit import V, M, Fr, PL, ring_cw, out_n, shade, tint
import bd_landmarks as BD
from bd_landmarks import sstep, polys
HERE = BD.HERE
OUT = [(690, 96), (742, -44), (850, -62), (1010, -58), (1160, -52), (1178, 60), (1166, 128), (1010, 214), (948, 322), (840, 346), (722, 296), (690, 190)]
WALK = [(706, 100), (752, -28), (852, -46), (1010, -42), (1146, -36), (1162, 60), (1150, 116), (1000, 200), (938, 306), (842, 330), (734, 284), (706, 188)]
# ── 성당 좌표 ─────────────────────────────────────────────────────────────────────
A_, B_, O_ = np.array([-.453, .891]), np.array([.891, .453]), np.array([842.2, 156.05]); FL = 29.15; YARD = 29.0
W = lambda u, v: tuple(float(q) for q in O_ + A_ * u + B_ * v)
def UV(x, z): d = np.array([x, z], float) - O_; return float(d @ A_), float(d @ B_)
KEEP = [(813.6, 192.9), (815.2, 185.4), (819.2, 165.8), (820.6, 156.4), (819.3, 149.6), (824.6, 151.2), (833.8, 147.4), (835.5, 144.0), (846.0, 143.8), (852.5, 147.0), (857.8, 152.5), (857.6, 157.0), (855.2, 163.5), (852.6, 168.9), (847.8, 177.8), (845.2, 183.2), (842.4, 189.6), (834.2, 184.0), (821.2, 202.0), (816.4, 196.5)]
WEST = LineString([(813.6, 192.9), (815.2, 185.4), (819.2, 165.8), (820.6, 156.4), (819.3, 149.6)]); GATE = np.array([815.0, 194.7])
def yard_y(x, z):
    """마당: 성당 둘레는 평평하고, 서쪽 담 밑과 정문 쪽으로 비스듬히 올라가요"""
    x, z = np.asarray(x, float), np.asarray(z, float)
    if x.shape == (): d = WEST.distance(Point(float(x), float(z))); g = math.hypot(float(x) - GATE[0], float(z) - GATE[1]); return YARD + max(1.45 * float(sstep(5.2, .4, d)), 1.75 * float(sstep(17, 1.0, g)))
    return np.array([float(yard_y(a, b)) for a, b in zip(x.ravel(), z.ravel())]).reshape(x.shape)
CTL = [(812.4, 137.5, 29.6), (815.2, 146.8, 30.1), (816.9, 156.5, 30.45), (815.5, 165.7, 30.6), (811.6, 185.2, 30.8), (810.0, 197.3, 30.75), (801.5, 204.5, 31.1), (789.9, 221.0, 30.7), (786.7, 229.1, 30.2), (823.1, 207.1, 28.9), (829.5, 213.5, 27.4), (836.4, 226.4, 25.0), (845.6, 245.6, 22.6), (851.0, 265.4, 21.2),
       (859.1, 167.9, 26.1), (866.0, 166.9, 25.5), (880.9, 169.9, 23.5), (910.2, 178.6, 20.4), (916.6, 180.3, 20.0), (892.3, 203.3, 21.4), (864.8, 245.7, 21.6), (799.4, 107.8, 27.4), (788.3, 86.4, 25.6), (824.0, 141.0, 30.0), (850.0, 183.0, 27.0), (828.0, 200.0, 29.2), (850.8, 112.5, 21.5), (857.9, 145.6, 24.6), (846.0, 135.0, 25.8)]
class Site:
    def __init__(s, HB, D):
        s.OUT, s.WALK = OUT, WALK; P2 = lambda q: [tuple(p) for p in q]; h = BD.Heights.__new__(BD.Heights)
        from scipy.ndimage import gaussian_filter as gf
        h.HB = HB; h.g = gf(HB.gnd, .8); P = np.array(CTL, float); h.P = P[:, :2]; d = P[:, 2] - HB.val(h.g, P[:, 0], P[:, 1]); r = np.linalg.norm(h.P[:, None] - h.P[None], axis=-1); h.k = 26.0; h.w = np.linalg.solve(np.exp(-r / h.k) + np.eye(len(P)) * .03, d); s.H = h
        s.roads = [(k, P2(r), {}) for k, r in D["roads"] if len(r) > 1]; s.areas = [(k, P2(a)) for k, a in D["areas"] if len(a) > 3]; s.buildings = [(k, n, h_, l, P2(r)) for k, n, h_, l, r in D["buildings"]]
        s.R = json.load(open(os.path.join(HERE, "data", "real_harbor.json"), encoding="utf-8"))["b"]; s.poly = lambda i: Polygon(s.R[i][7]).buffer(0); s.yard = Polygon(KEEP).buffer(0); s.keep = [s.yard]
        own = [12485, 12483, 12486, 12487]; s.nobuild = unary_union([s.poly(i).buffer(-.5) for i in own]); s.solid = unary_union([s.poly(i) for i in own]); s.nopole = unary_union([s.yard.buffer(1.0), Point(814.5, 195.5).buffer(8.5)]); s.trees = []
    def base(s, x, z): return s.H(np.asarray(x, float), np.asarray(z, float))
