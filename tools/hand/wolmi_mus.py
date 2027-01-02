"""구역 월미도 남쪽 끝: 국립인천해양박물관과 안마당, 물놀이 못과 둥근 나무 정자, 바닷가 길과 등대길 어귀, 주차장 — 월미도 장면(원점 월미공원역). (2027-01-02)
자리: 카카오맵 하늘사진(가장 큰 확대) 석 장에서 쟀어요(±50 cm). 생김새: 2024~2025년 보도 사진과 월미로 거리사진 두 곳(2025년 7월).
어림한 것: 마당 바닥의 짙고 옅은 무늬, 나무 키, 세운 차, 물가 계단의 높이. 기관 표지와 행사 걸개는 옮기지 않았어요."""
from wolmi_park import *
import wolmi_mus_geo as GM
ZONE = [tuple(q) for q in GM.ZONE]; _g = lambda s, t, y: (*GM.ST(s, t), y); GONE = [([GM.ST(*q) for q in ((26, 7.6), (50, 7.6), (50, 24), (26, 24))], [_g(28, 9, .3), _g(48, 9, .3), _g(28, 20, 3.4)])] + [(list(LineString([(q[0], q[2]) for q in GM.RAILZ[a:b]]).buffer(3.3, cap_style=2).exterior.coords), [(-900, 450, .1), (-700, 450, .1), (-800, 800, .1)]) for a, b in ((0, 120),)]
OVER = []                                                                                 # 옛 바다열차 길과 역은 걷고 wolmi_stn 이 새로 지어요
CTL = [(x, z, Y0) for x in np.arange(-1020, -730, 20.) for z in np.arange(580, 850, 20.) if GM.st((x, z))[1] < -24 or GM.st((x, z))[0] > 72] + [(*GM.ST(s, t), float(np.interp(t, (-21, -12, -5, 12), (Y0, .17, .1, .1)))) for s in np.arange(-52, 71, 7.) for t in (-21, -16, -11, -6, 0, 6, 12)]
def build():
    import handkit, wolmi_mus_b as MB, wolmi_mus_y as MY, wolmi_stn as MR
    h = Hand("wmus", ZONE, CTL, seed=1601, join="wolmi_mus"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    sh = GM.SHORE; sea = Pg([(-1000, 560)] + sh + [(-700, sh[-1][1] + 2.), (-700, 860), (-1030, 860), (-1030, 700)]).buffer(0); sea = sea.union(Pg(GM.BR0).buffer(.1).difference(Pg([(-960, 700), (-925, 700), (-925, 714.5), (-960, 714.5)]))) ; h.sea = sea; W.seaZ = sea.intersection(Z); h.used = h.used.union(W.seaZ)
    br = Pg(GM.BR0).buffer(0); h.used = h.used.union(br); ramp = Pg(GM.RAMP).buffer(0); h.used = h.used.union(ramp)
    full = Pg(GM.SEAW + [GM.NEC] + GM.UP).buffer(0)
    MR.ground(h, A); gr = lambda p, **k: A("lawn", p, **{**dict(col="#8b9a50", mat="turf", lift=.05), **k})
    [gr(q) for q in GM.GRS[:3] + GM.LAWE]; gr(GM.GRS[3], col="#8f7a4c"); gr(GM.LAWS, col="#93994f", walk=False); gr(GM.WLAW, col="#93994f", walk=False); [gr(q) for q in GM.LAWNW[:2]]; gr(GM.LAWNW[2]); gr(GM.LAWB); gr(GM.LAWN_); gr(GM.ISI); A("lawn", Pg(GM.WBED).difference(full.buffer(-.5)), col="#8a7a50", mat="turf", lift=.05, walk=False)
    ring = Pg(GM.ISO).buffer(0); A("stone", ring.difference(ring.buffer(-.9)), col="#8b9094", mat="stucco", lift=.0); A("stone", ring, col="#cfcdc4", mat="stucco", lift=.0)
    A("stone", Pg(GM.POOL).buffer(0), col="#58a8b8", mat="stucco", lift=-.06); A("lot", Pg(GM.LOTP).buffer(0), col="#6b6c6e", mat="asph", lift=-.09)
    dk = dict(col="#8f979d", mat="bpave", lift=.0); lt = dict(col="#c9c8c1", mat="bpave", lift=.0); mid = dict(col="#a9aeb0", mat="bpave", lift=.0)
    MY.paving(h, A, dk, lt, mid, full); h.kerbed(("walk", "lawn", "stone", "wblock", "sett"), ("lot", "road"), gutter=0)
    A("wblock", Z.difference(h.used), **mid); MY.lot(h); MR.marks(h); h.bake(); h.late(); MY.shore(h); MB.museum(h); MY.yard(h); MY.bridge(h); MY.trees(h); MY.folks(h); MR.street(h); MR.yardN(h); MR.gate_(h); MR.tower(h)
    h2 = Hand("wstn", [(-1000, 400), (-640, 400), (-640, 840), (-1000, 840)], [(-1000, 400, .1), (-640, 400, .1), (-640, 840, .1), (-1000, 840, .1), (-800, 600, .1)], seed=1602); zz = [h] + [q for q in handkit.MATES if q.name == "wpark"]; own = lambda x, z: next((q for q in zz if q.Z.contains(Point(float(x), float(z)))), None)
    h2.inz = lambda x, z: own(x, z) is not None; h2.gy = lambda x, z: (lambda q: q.gy(x, z) if q else .1)(own(x, z)); h2.hf = lambda x, z: h2.gy(x, z) if np.ndim(x) == 0 else np.zeros(np.shape(x)) + .1; h2.W.hf = h2.hf; h2.W.real_only = True; MR.rail(h2); MR.station(h2); h.extra = [h2]; return h
