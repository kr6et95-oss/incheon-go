"""세워 둔 차 본보기 모형(assets/walk/parked.glb): 승용차·SUV·1톤 트럭·승합차. (AI 생성 아님, 2026-12-24)

둘레 동네(make_town.py)의 세워 둔 차를 한 대씩 굽지 않고, 자리·방향·빛깔만 적어 두면 walk-3d.js 가 이 모형을 여러 번 그려요.
칠한 몸통(-paint: 흰색으로 저장해 빛깔을 곱해요)과 나머지(-body)를 나눠 담고, 멀리서 쓰는 가벼운 꼴(pf-)도 함께 담아요.
사용: python make_parked.py ../assets/walk/parked.glb"""
import math, os, sys, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("GLB_BAKE", "1")
from glbkit import Mesh, hexcol, save_parts
from figures import tube
from walkkit import car, shade, tint
MARK = [.96, .48, .24]                                                        # 칠 표시: 이 비율의 색은 모두 몸통 칠(밝기만 남겨요)
GL, LT, TL, BK, MT = map(hexcol, ("#26343f", "#eef1ee", "#b3231f", "#1a1b1e", "#b9bdc3"))
def is_paint(c): return abs(c[1] / max(c[0], 1e-6) - .5) < .012 and abs(c[2] / max(c[0], 1e-6) - .25) < .012
def split(m):
    A, B = Mesh(), Mesh()
    for t in range(0, len(m.i), 3):
        q = m.i[t:t + 3]; p = is_paint(m.c[q[0]]); o = A if p else B; n = len(o.p); o.p += [m.p[k] for k in q]; o.c += [[min(1.0, m.c[k][0] / .96)] * 3 if p else list(m.c[k][:3]) for k in q]; o.i += [n, n + 1, n + 2]
    return A, B
def prof_body(m, P, w, col, belt, top, inn, xs=1):
    """옆모습 다각형 P(시계 반대 방향 x, y)를 폭 2w 로 세워요. belt 위로는 안쪽으로 inn 만큼 좁아지고 모서리는 둥글게 모를 죽여요."""
    wy = lambda y: w - max(0.0, (y - belt) / (top - belt)) ** 1.3 * inn; n = len(P); c = (sum(a for a, _ in P) / n, sum(b for _, b in P) / n); e = .05
    ins = [(a + (c[0] - a) * e / max(.3, math.hypot(a - c[0], b - c[1])), b + (c[1] - b) * e / max(.3, math.hypot(a - c[0], b - c[1]))) for a, b in P]
    for i in range(n):
        j = (i + 1) % n; (a0, b0), (a1, b1), (u0, v0), (u1, v1) = P[i], P[j], ins[i], ins[j]
        z0, z1 = wy(b0) - e, wy(b1) - e; m.quad((a0, b0, z0), (a0, b0, -z0), (a1, b1, -z1), (a1, b1, z1), col)
        for s in (1, -1): q = [(a0, b0, s * z0), (a1, b1, s * z1), (u1, v1, s * wy(v1)), (u0, v0, s * wy(v0))]; m.quad(*(q if s > 0 else q[::-1]), col)
    from shapely.geometry import Polygon
    import shapely
    for t in shapely.constrained_delaunay_triangles(Polygon(ins)).geoms:
        q = list(t.exterior.coords)[:3]; up = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]) > 0; q = q if up else q[::-1]
        m.tri(*[(a, b, wy(b)) for a, b in q], col); m.tri(*[(a, b, -wy(b)) for a, b in q[::-1]], col)
    return wy
def side_poly(m, pts, wy, col, off=.012):
    """옆면에 붙는 창·줄(볼록한 다각형)"""
    for s in (1, -1):
        Q = [(a, b, s * (wy(b) + off)) for a, b in (pts if s > 0 else pts[::-1])]
        for i in range(1, len(Q) - 1): m.tri(Q[0], Q[i], Q[i + 1], col)
def wheel(m, x, z, r=.34, w=.21, seg=16):
    s = 1 if z > 0 else -1; a, b = np.array([x, r, z - s * w]), np.array([x, r, z]); tube(m, [a, b], [r, r], BK, n=seg); tube(m, [b, b + np.array([0, 0, s * .012])], [r * .64, r * .60], MT, n=12)
    for k in range(6): t = k * math.pi / 3; m.box((x + r * .36 * math.cos(t), r + r * .36 * math.sin(t) - .035, z + s * .016), (.07, .07, .012), hexcol("#5b6066"))
def arch(m, x, wy, r=.40):
    for s in (1, -1):
        Q = [(x + r * math.cos(t), max(.26, .34 + r * math.sin(t))) for t in np.linspace(0, math.pi, 13)]
        for i in range(12): a, b = Q[i], Q[i + 1]; q = [(x, .30, s * (wy(.4) + .010)), (a[0], a[1], s * (wy(.4) + .010)), (b[0], b[1], s * (wy(.4) + .010))]; m.tri(*(q if s > 0 else q[::-1]), hexcol("#202226"))
def lamp(m, x, y, z, sx, h, w, col):
    for s in (1, -1): m.box((x, y, s * z), (.05, h, w), col)
def truck(m, col):
    """1톤 화물차: 앞이 납작한 운전실과 접이 난간을 두른 짐칸"""
    P = [(.98, .42), (2.36, .42), (2.42, .62), (2.40, 1.02), (2.22, 1.24), (1.84, 1.93), (1.74, 1.99), (1.06, 2.00), (.98, 1.94)]; wy = prof_body(m, P, .84, col, 1.1, 2.0, .10)
    side_poly(m, [(1.12, 1.20), (2.10, 1.20), (1.76, 1.84), (1.12, 1.86)], wy, GL); side_poly(m, [(1.60, 1.18), (1.635, 1.18), (1.635, 1.88), (1.60, 1.88)], wy, BK, .018); side_poly(m, [(1.12, 1.06), (1.30, 1.06), (1.30, 1.10), (1.12, 1.10)], wy, BK)
    m.quad((2.235, 1.27, .70), (2.235, 1.27, -.70), (1.885, 1.88, -.62), (1.885, 1.88, .62), GL); m.quad((.968, 1.35, -.60), (.968, 1.35, .60), (.968, 1.80, .58), (.968, 1.80, -.58), GL)
    lamp(m, 2.405, .74, .60, .05, .17, .30, LT); lamp(m, 2.42, .68, .82, .05, .08, .06, hexcol("#e08a2a")); m.box((2.41, .72, 0), (.04, .16, .78), hexcol("#30343a")); m.box((2.43, .42, 0), (.08, .22, 1.70), hexcol("#3a3d42")); m.box((2.48, .47, 0), (.02, .11, .50), hexcol("#f2f2ee"))
    for s in (1, -1): m.beam((2.12, 1.40, s * .80), (2.24, 1.52, s * 1.02), .03, .03, BK); m.box((2.26, 1.40, s * 1.04), (.06, .30, .17), BK); m.box((2.05, 1.115, s * .846), (.5, .02, .01), hexcol("#8a8f94"))
    BD, BD2 = hexcol("#b9bcbd"), hexcol("#8f9497"); m.box((-.86, .66, 0), (3.36, .10, 1.74), BD2)                                                             # 짐칸
    for s in (1, -1): m.box((-.86, .76, s * .85), (3.36, .36, .045), BD); [m.box((-2.3 + k * .72, .76, s * .878), (.05, .36, .02), BD2) for k in range(5)]
    m.box((-2.52, .76, 0), (.045, .36, 1.70), BD); m.box((.80, .76, 0), (.05, 1.02, 1.66), BD2); m.box((-.85, .44, 0), (3.2, .20, .80), BK); lamp(m, -2.55, .50, .66, .05, .12, .28, TL); m.box((-2.56, .48, 0), (.02, .11, .50), hexcol("#e9d26a"))
    for x in (1.66, -1.62): arch(m, x, wy, .39) if x > 0 else None; [wheel(m, x, s * .83, .33 if x > 0 else .30) for s in (1, -1)]
    m.box((-1.62, .60, 0), (.9, .06, 1.72), BK)
def van(m, col):
    """승합차: 코가 짧고 지붕이 긴 차"""
    P = [(-2.46, .36), (2.40, .36), (2.50, .58), (2.44, .92), (2.10, 1.10), (1.36, 1.80), (1.10, 1.93), (.40, 1.98), (-2.10, 1.96), (-2.36, 1.84), (-2.52, 1.05), (-2.52, .60)]; wy = prof_body(m, P, .91, col, 1.05, 1.98, .15)
    for q in ([(1.20, 1.14), (1.86, 1.14), (1.24, 1.74), (1.20, 1.76)], [(.22, 1.14), (1.12, 1.14), (1.12, 1.80), (.22, 1.83)], [(-1.02, 1.14), (.14, 1.14), (.14, 1.83), (-1.02, 1.83)], [(-2.24, 1.16), (-1.10, 1.14), (-1.10, 1.83), (-2.10, 1.78)]): side_poly(m, q, wy, GL)
    for a in (.18, -1.06): side_poly(m, [(a - .008, .46), (a + .008, .46), (a + .008, 1.12), (a - .008, 1.12)], wy, BK)
    side_poly(m, [(-1.0, 1.05), (.12, 1.05), (.12, 1.07), (-1.0, 1.07)], wy, BK); [side_poly(m, [(a, .98), (a + .16, .98), (a + .16, 1.02), (a, 1.02)], wy, MT, .03) for a in (.30, -.16)]
    m.quad((2.075, 1.135, .74), (2.075, 1.135, -.74), (1.385, 1.79, -.66), (1.385, 1.79, .66), GL); m.quad((-2.525, 1.18, -.70), (-2.525, 1.18, .70), (-2.385, 1.78, .64), (-2.385, 1.78, -.64), GL)
    lamp(m, 2.45, .72, .66, .05, .16, .36, LT); m.box((2.47, .60, 0), (.05, .22, .86), hexcol("#23262a")); m.box((2.50, .36, 0), (.06, .18, 1.70), hexcol("#2c2f33")); m.box((2.54, .46, 0), (.02, .11, .50), hexcol("#f2f2ee")); lamp(m, -2.53, .92, .80, .05, .46, .10, TL); m.box((-2.55, .62, 0), (.02, .11, .50), hexcol("#f2f2ee")); m.box((-2.54, .36, 0), (.06, .18, 1.74), hexcol("#2c2f33"))
    for s in (1, -1): m.box((1.72, 1.16, s * 1.02), (.12, .15, .20), BK)
    for x in (1.58, -1.50): arch(m, x, wy, .41); [wheel(m, x, s * .90, .34) for s in (1, -1)]
def far(kind):
    import townkit as K
    D = Mesh(); T = types.SimpleNamespace(R=K.Rnd(3), D=D, fences=[]); K.Town._car(T, 0.0, 0.0, 0.0, 0.0, kind=kind, col="#ff00fe"); PK = K.PL("#ff00fe")
    D.c = [MARK if np.allclose(np.asarray(c[:3], float), np.asarray(PK[:3], float), atol=.01) else [float(v) for v in c[:3]] for c in D.c]; return D
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "parked.glb"; PARTS = []
    for kd in ("sedan", "suv", "truck", "van"):
        m = Mesh()
        if kd in ("sedan", "suv"): car(m, kd, MARK)
        else: (truck if kd == "truck" else van)(m, MARK)
        f = far(kd)
        for pre, q in (("pk", m), ("pf", f)):
            a, b = split(q); print(pre, kd, "paint", len(a.i) // 3, "body", len(b.i) // 3)
            for nm, o in (("paint", a), ("body", b)): PARTS.append((f"{pre}-{kd}-{nm}", f"{pre}-{kd}-{nm}", o, (0, 0, 0), 0.0, None))
    save_parts(PARTS, out, "parked")
