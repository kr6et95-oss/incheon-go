"""월미테마파크의 움직이는 놀이기구를 실제 자리와 크기로 다시 만들어 assets/walk/themepark-movers.glb 에 끼워 넣어요: python3 -B tools/wolmi_rides.py <옛 모형 폴더>
옛 movers 에서 바다열차·갈매기·디스코팡팡 그릇·드롭 좌석·회전목마는 그대로 가져오고(자리와 크기만 고침), 대관람차·곤돌라·바이킹·풍선비행·슈퍼점프는 새로 그려요.
멀리 보이는 어림 집·나무(blocks·groves)와 세운 차(cars) 가운데 새로 지은 구역에 든 것은 같은 월미도를 쓰는 네 장면에서 모두 빼요."""
import sys, os, json, struct, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "hand")]
import numpy as np
from shapely.geometry import Polygon, Point
import glbkit
from glbkit import Mesh, hexcol
from glbread import raw, read_glb, accessor
import wolmi_park_geo as G
BASE = sys.argv[1]; W = os.path.join(HERE, "..", "assets", "walk"); ZN = Polygon(G.ZONE).buffer(1.5); Y0 = .28
def js_of(p): b = raw(p); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[20 + n:]
def clean(e):
    for k in ("blocks", "groves", "cars"):
        if e.get(k): m = len(e[k]); e[k] = [q for q in e[k] if not ZN.contains(Point(q[0], q[1]))]; print("  ", k, m, "→", len(e[k]))
    return e
def put(p, js, rest): j = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * ((4 - len(j) % 4) % 4); open(p, "wb").write(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(rest)) + struct.pack("<I4s", len(j), b"JSON") + j + rest)
C = hexcol
def tube(m, a, b, r, c, n=6):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); P = [u * math.cos(t) + v * math.sin(t) for t in np.linspace(0, 2 * math.pi, n + 1)]
    for p, q in zip(P, P[1:]): m.quad(a + p * r, a + q * r, b + q * r, b + p * r, c)
def cone(m, x, z, y, r0, r1, h, c, n=16, caps=True):
    T = np.linspace(0, 2 * math.pi, n + 1); col = c if isinstance(c[0], (list, tuple, np.ndarray)) else [c]
    for i, (a, b) in enumerate(zip(T, T[1:])):
        p = lambda t, r, yy: np.array([x + r * math.cos(t), yy, z + r * math.sin(t)]); k = col[i % len(col)]
        if r0 > 1e-3: m.tri(p(a, r0, y), p(b, r1, y + h), p(b, r0, y), k); caps and m.tri(np.array([x, y, z]), p(a, r0, y), p(b, r0, y), k)
        if r1 > 1e-3: m.tri(p(a, r0, y), p(a, r1, y + h), p(b, r1, y + h), k); caps and m.tri(np.array([x, y + h, z]), p(b, r1, y + h), p(a, r1, y + h), k)
        if r1 <= 1e-3: m.tri(p(a, r0, y), np.array([x, y + h, z]), p(b, r0, y), k)
def wheel():
    """바퀴: 연분홍 테 두 겹(양쪽), 빨간 살 36, 가운데 통. 바퀴 축은 x"""
    m = Mesh(); R = G.WHEEL[3]; N = 36; P = lambda s, r, t: np.array([s * 1.15, r * math.sin(t), r * math.cos(t)]); T = np.linspace(0, 2 * math.pi, N + 1); rim, red = C("#e6b4bc"), C("#d63a48")
    for s in (-1, 1):
        for a, b in zip(T, T[1:]):
            mid = (a + b) / 2
            for r in (R, R - 1.5): tube(m, P(s, r, a), P(s, r, b), .11, rim, 6)
            tube(m, P(s, 1.0, a), P(s, R, a), .075, red, 5); tube(m, P(s, R - 1.5, a), P(s, R, b), .05, rim, 4)
            for r in (R * .36, R * .68): tube(m, P(s, r, a), P(s, r, b), .05, red, 4)
    for a, b in zip(T, T[1:]): tube(m, P(-1, R, a), P(1, R, a), .09, rim, 5); tube(m, P(-1, R * .68, a), P(1, R * .68, a), .05, red, 4); tube(m, P(-1, R, a), P(1, R - 1.5, b), .045, red, 4)
    for s0, s1, r in ((-1.5, 1.5, 1.0), (-2.0, 2.0, .55)):
        t_ = np.linspace(0, 2 * math.pi, 17)
        for a, b in zip(t_, t_[1:]): p = lambda s, t: np.array([s, r * math.sin(t), r * math.cos(t)]); m.quad(p(s0, a), p(s0, b), p(s1, b), p(s1, a), C("#b8283a")); [m.tri(np.array([s, 0, 0]), p(s, a), p(s, b), C("#e0606a")) for s in (s0, s1)]
    return m
def gondola(c):
    """곤돌라: 빛깔 있는 아랫몸과 둥근 지붕, 흰 창틀. 매단 점이 원점"""
    m, g = Mesh(), Mesh(); w, wh = C(c), C("#eef0ee"); B = lambda x0, x1, y0, y1, z0, z1, k: m.box(((x0 + x1) / 2, y0, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), k)
    B(-.85, .85, -2.45, -2.35, -.85, .85, C("#c9b38f")); B(-.95, .95, -2.5, -1.62, -.95, .95, w) if False else None
    for s in (-1, 1): B(*sorted((s * .9, s * .98)), -2.5, -1.62, -.98, .98, w); B(-.98, .98, -2.5, -1.62, *sorted((s * .9, s * .98)), w); B(*sorted((s * .9, s * 1.0)), -1.62, -1.54, -1.0, 1.0, wh); B(-1., 1., -1.62, -1.54, *sorted((s * .9, s * 1.)), wh)
    for a in (-.92, .92):
        for b in (-.92, .92): tube(m, (a, -1.55, b), (a * .96, -.42, b * .96), .05, wh, 5)
    for k in (-1, 1): B(-.8, .8, -2.35, -1.95, *sorted((k * .45, k * .88)), C("#f2efe6"))
    cone(m, 0, 0, -.45, 1.32, 1.18, .14, wh, 12); cone(m, 0, 0, -.31, 1.15, .7, .34, w, 12); cone(m, 0, 0, .03, .7, .12, .2, w, 12); tube(m, (0, .1, 0), (0, .62, 0), .07, C("#c9cdcf"), 6)
    for s in (-1, 1): g.quad(*[np.array(p) for p in ((s * .93, -1.54, -.88), (s * .93, -1.54, .88), (s * .9, -.45, .88), (s * .9, -.45, -.88))], C("#7fb6cf")); g.quad(*[np.array(p) for p in ((-.88, -1.54, s * .93), (.88, -1.54, s * .93), (.88, -.45, s * .9), (-.88, -.45, s * .9))], C("#7fb6cf"))
    return m, g
def ship():
    """바이킹 배(길이 13 m, 길이 쪽이 x): 보랏빛 몸통과 금빛 테, 걸상 여덟 줄. 축이 원점, 배 밑이 -18.6"""
    m = Mesh(); n = 16; Yb = -18.6; br, gd, sea = C("#4f2f9a"), C("#e6b83a"), C("#2a2c34"); X = np.linspace(-6.6, 6.6, n + 1); up = lambda x: 2.6 * abs(x / 6.6) ** 2.6; wd = lambda x: 1.45 * (1 - .72 * abs(x / 6.6) ** 3)
    for a, b in zip(X, X[1:]):
        for s in (-1, 1): q = lambda x, k: np.array([x, Yb + up(x) + (0, .55, 1.6)[k], s * wd(x) * (.35, .85, 1.)[k]]); m.quad(q(a, 0), q(b, 0), q(b, 1), q(a, 1), br); m.quad(q(a, 1), q(b, 1), q(b, 2), q(a, 2), C("#6a3fb8")); tube(m, q(a, 2), q(b, 2), .08, gd, 5); tube(m, q(a, 1), q(b, 1), .05, C("#b83a3a"), 4)
        p = lambda x, s: np.array([x, Yb + up(x), s * wd(x) * .35]); m.quad(p(a, -1), p(a, 1), p(b, 1), p(b, -1), br); d = lambda x, s: np.array([x, Yb + up(x) + .55, s * wd(x) * .85]); m.quad(d(a, -1), d(a, 1), d(b, 1), d(b, -1), sea)
    for k in range(8): x = (-5.0 + .95 * k) if k < 4 else (5.0 - .95 * (k - 4)); s = 1 if x < 0 else -1; y = Yb + up(x) + .55; m.box((x, y, 0), (.5, .42, 2 * wd(x) * .8), C("#b8303c")); m.box((x - s * .28, y + .3, 0), (.1, .6, 2 * wd(x) * .8), C("#8a2430")); tube(m, (x + s * .35, y + .85, -wd(x) * .8), (x + s * .35, y + .85, wd(x) * .8), .04, C("#d9dcde"), 5)
    for s in (-1, 1): cone(m, s * 6.5, 0, Yb + up(6.6) + 1.3, .28, .12, 1.5, gd, 8); cone(m, s * 6.9, 0, Yb + up(6.6) + 2.6, .4, .05, .7, C("#b83a3a"), 8)
    for z in (-1.35, 1.35):
        for x in (-3.4, 3.4): tube(m, (0, 0, z * .8), (x, Yb + 1.9, z), .14, C("#dfe3e6"), 6); tube(m, (x * .5, Yb / 2 + .9, z * .9), (-x * .5, Yb / 2 + .9, z * .9), .06, C("#dfe3e6"), 5)
    tube(m, (0, 0, -1.6), (0, 0, 1.6), .32, C("#b8303c"), 10); return m
def balloon():
    """풍선비행: 노란 네모 기둥과 주황 공, 별 달린 파란 팔 여덟, 알록달록 풍선과 바구니. 원점은 밑단 위"""
    m = Mesh(); ye, bl = C("#e6cf3a"), C("#27459a"); m.box((0, 0, 0), (.62, 7.0, .62), ye); [m.box((s * .2, .2, .32), (.1, 6.6, .03), C("#3a3d42")) for s in (-1, 1)]; [m.box((s * .2, .2, -.35), (.1, 6.6, .03), C("#3a3d42")) for s in (-1, 1)]
    def ball(c, r, cs, n=16, k=10, sy=1., tail=0.):
        q = lambda i, j: np.array([c[0] + r * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), c[1] + r * sy * math.cos(math.pi * j / k) - (tail * max(0., -math.cos(math.pi * j / k)) ** 3), c[2] + r * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n)])
        for i in range(n):
            for j in range(k): a, b, d, e = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1); col = C(cs[(i // 2) % len(cs)]); j > 0 and m.tri(a, b, d, col); j < k - 1 and m.tri(a, d, e, col)
    ball((0, 7.75, 0), .95, ("#e8502a", "#e8502a", "#f07a2a")); [ball((.95 * math.sin(p) * math.cos(a), 7.75 + .95 * math.cos(p), .95 * math.sin(p) * math.sin(a)), .07, ("#f4d23a",), 6, 4) for p in (.6, 1.1, 1.6, 2.1) for a in np.linspace(0, 6.2832, 9)[:-1] + p]
    BC_ = (("#e0362c", "#f4d23a"), ("#2f8fd0", "#3fae4a"), ("#f4d23a", "#e0508a"), ("#3fae4a", "#e0362c"), ("#7a4fc0", "#2f6fd0"), ("#e8702a", "#f4d23a"), ("#2f6fd0", "#8fd6e8"), ("#e0508a", "#7a4fc0")); BK = ("#e0362c", "#3fae4a", "#e0508a", "#2f8fd0", "#7a4fc0", "#e8702a", "#2f6fd0", "#d8352c")
    for k in range(8):
        t = k * math.pi / 4; d = np.array([math.cos(t), 0, math.sin(t)]); e = d * 3.05; A = lambda r, y: d * r + np.array([0, y, 0]); tube(m, A(.3, 6.5), A(3.05, 6.5), .13, bl, 6); tube(m, A(.3, 5.5), A(2.5, 6.4), .09, bl, 5); t2 = t + math.pi / 4; tube(m, A(2.9, 6.5), np.array([math.cos(t2) * 2.9, 6.5, math.sin(t2) * 2.9]), .07, bl, 5)
        for s in (1.0, 1.7, 2.4): p = d * s; m.box((p[0], 6.62, p[2]), (.16, .03, .16), C("#f2f2ee"))
        ball((e[0], 7.9, e[2]), .78, BC_[k], 14, 9, 1.12, .25); tube(m, A(3.05, 6.5), A(3.05, 7.0), .05, C("#d9dcde"), 5); cone(m, e[0], e[2], 3.55, .55, .8, .28, C("#efd9a0"), 12); cone(m, e[0], e[2], 3.83, .8, .86, .42, C("#f4e6bc"), 12); cone(m, e[0], e[2], 4.25, .9, .9, .16, C(BK[k]), 12)
        for a in range(4): q = np.array([math.cos(a * 1.5708 + .785), 0, math.sin(a * 1.5708 + .785)]); tube(m, e + q * .78 + np.array([0, 4.4, 0]), e + q * .5 + np.array([0, 6.45, 0]), .03, C("#e6e8ea"), 4)
        for a in range(6): q = np.array([math.cos(a * 1.0472), 0, math.sin(a * 1.0472)]); tube(m, e + q * .86 + np.array([0, 4.4, 0]), e + q * .86 + np.array([0, 4.72, 0]), .025, C("#e6e8ea"), 4)
    return m
def jump():
    """슈퍼점프: 전구 박힌 은빛 쇠그물 팔 여덟과 둥글둥글한 탈것. 원점은 단 위"""
    m = Mesh(); cone(m, 0, 0, .5, 1.5, 1.1, .8, C("#e05fb8"), 14); cone(m, 0, 0, 1.3, 1.1, .5, .7, C("#f0c83a"), 14); cone(m, 0, 0, 2.0, .5, .1, .5, C("#e0483a"), 12); gy = C("#c4c9cc")
    def blob(c, d, n, r, cs, sy):
        K, N = 7, 12; q = lambda i, j: np.array(c) + n * (r[0] * math.sin(math.pi * j / K) * math.cos(2 * math.pi * i / N)) + d * (r[1] * math.sin(math.pi * j / K) * math.sin(2 * math.pi * i / N)) + np.array([0, sy * math.cos(math.pi * j / K), 0])
        for i in range(N):
            for j in range(K): a, b, e, f = q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1); col = C(cs[min(len(cs) - 1, j * len(cs) // K)]); j > 0 and m.tri(a, b, e, col); j < K - 1 and m.tri(a, e, f, col)
    for k in range(8):
        t = k * math.pi / 4; d, n = np.array([math.cos(t), 0, math.sin(t)]), np.array([-math.sin(t), 0, math.cos(t)]); h = .9 + .9 * (k % 2) + .35 * (k % 3); P = lambda r, s, u: d * r + n * s * .3 + np.array([0, 1.15 + (h - 1.15) * (r - .9) / 3.9 + u, 0])
        for s in (-1, 1): tube(m, P(.9, s, .18), P(4.8, s, .18), .055, gy, 5); tube(m, P(.9, s, -.2), P(4.8, s, -.2), .055, gy, 5)
        for q in range(8): a, b = .9 + 3.9 * q / 8, .9 + 3.9 * (q + 1) / 8; [tube(m, P(a, s, -.2), P(b, s, .18), .03, gy, 4) for s in (-1, 1)]; [m.box(tuple(P((a + b) / 2, s * 1.15, .2)), (.09, .09, .09), C(("#f0a03a", "#e0483a", "#f4e04a")[q % 3])) for s in (-1, 1)]
        c0, c1, c2 = (("#e0508a", "#f4d23a", "#5fbfe8"), ("#f4d23a", "#8fd04a", "#e0508a"), ("#e0358a", "#f0c83a", "#b8d83a"), ("#5fbfe8", "#e0508a", "#f4d23a"))[k % 4]; e = d * 5.55 + np.array([0, h + .25, 0]); blob(e, d, n, (1.05, .85), (c2, c0, c1, c1), .62); blob(e + np.array([0, .42, 0]) + d * .25, d, n, (.85, .5), (c0, c0, c2), .34); m.box(tuple(e + np.array([0, .32, 0]) - d * .25), (.5, .2, .5), C("#2a2c30"))
        for s in (-1, 1): blob(e + n * s * .5 + d * .55 + np.array([0, .62, 0]), d, n, (.2, .2), ("#f4f4f0", "#2f6fd0", "#f4f4f0"), .2)
        tube(m, e + n * .7 + np.array([0, .75, 0]) - d * .2, e - n * .7 + np.array([0, .75, 0]) - d * .2, .05, C("#e6e8ea"), 5)
    return m
def main():
    for f in ("observatory-movers", "seatrain-movers", "lock-movers"):
        src = os.path.join(BASE, f + ".glb"); p = os.path.join(W, f + ".glb")
        if not os.path.exists(src): import shutil; shutil.copy(p, src)
        js, rest = js_of(src); print(f); clean(js["scenes"][0]["extras"])
        if f == "seatrain-movers": import wolmi_mus_geo as GM; sp = js["scenes"][0]["extras"]["spots"]; at = lambda s, t: [GM.ST(s, t)[0], 11.25, GM.ST(s, t)[1]]; sp["land-museum"], sp["f-museum"] = at(11., -6.4), at(1.5, -4.4)      # 새로 지은 박물관역 승강장
        put(p, js, rest)
    js, bin_ = read_glb(os.path.join(BASE, "themepark-movers.glb")); js0, _ = js_of(os.path.join(BASE, "themepark-movers.glb")); cache = {}; packs, nodes, top, of = [], [], [], {}; par = {q["name"]: q for q in js["nodes"] if q.get("name")}
    def old(mi):
        """옛 메시 하나를 다시 쓸 수 있는 묶음으로"""
        pr = js["meshes"][mi]["primitives"]; A = pr[0]["attributes"]; Q, Cc = accessor(js, bin_, A["POSITION"], cache), accessor(js, bin_, A["COLOR_0"], cache); N = accessor(js, bin_, A["NORMAL"], cache) if "NORMAL" in A else None; I = [accessor(js, bin_, p["indices"], cache).reshape(-1, 3).astype(np.int64) for p in pr]; return Q.astype(np.int16), Cc.astype(np.uint8), I, [p.get("material", 0) for p in pr], N
    def keep(name, pos=None, yaw=None, k=1., col=None, extras=None, rename=None):
        q = par[name]; ch = js["nodes"][q["children"][0]]; key = (ch["mesh"], col is not None)
        if key not in of:
            Q, Cc, I, mt, N = old(ch["mesh"]); Cc = col(Cc.copy()) if col else Cc; Nb = None
            if N is not None: Nb = (np.round(N * 127).astype(np.int8) if N.dtype.kind == "f" else N.astype(np.int8)); Nb = np.concatenate([Nb, np.zeros((len(Nb), 4 - Nb.shape[1]), np.int8)], 1) if Nb.shape[1] < 4 else Nb
            packs.append((Q, Cc, I, mt, np.array(ch["translation"]), ch["scale"][0], None, Nb)); of[key] = len(packs) - 1
        add(rename or name, of[key], [v * k for v in ch["translation"]], ch["scale"][0] * k, pos or q["translation"], q.get("rotation", [0, 0, 0, 1]) if yaw is None else [0, math.sin(yaw / 2), 0, math.cos(yaw / 2)], extras or q.get("extras"))
    def add(name, mi, t, s, pos, rot, ex): nodes.append({"mesh": mi, "translation": [float(v) for v in t], "scale": [s] * 3}); nodes.append({"name": name, "children": [len(nodes) - 1], "translation": [float(v) for v in pos], "rotation": [float(v) for v in rot], "extras": ex}); top.append(len(nodes) - 1)
    def new(name, key, mesh, pos, ex, yaw=0.):
        if key not in of: packs.append(glbkit._pack(mesh, "themepark " + key)); of[key] = len(packs) - 1
        pk = packs[of[key]]; add(name, of[key], pk[4], pk[5], pos, [0, math.sin(yaw / 2), 0, math.cos(yaw / 2)], ex)
    [keep(q["name"]) for q in js["nodes"] if q.get("name") and not q["name"].startswith("tp-")]
    x, z, H, R = G.WHEEL; yw = .097; new("tp-wheel", "wheel", wheel(), (x, H, z), {"kind": "spin", "speed": round(2 * math.pi / 75, 5)}, yw); GC_ = ("#e0b02a", "#2f9e98", "#d8352c", "#6a4fc0")
    for i in range(36):
        t = 2 * math.pi * i / 36; loc = np.array([0., R * math.sin(t), R * math.cos(t)]); loc[1] -= 0.; w = np.array([math.cos(yw) * loc[0] + math.sin(yw) * loc[2], loc[1], -math.sin(yw) * loc[0] + math.cos(yw) * loc[2]]); c = GC_[i % 4]; m, g = gondola(c); hang = [round(float(v), 3) for v in loc]
        new(f"tp-gond{i}", "gond" + c, m, (x + w[0], H + w[1], z + w[2]), {"kind": "upright", "boat": "tp-wheel", "pivot": hang}, yw); new(f"tp-gond{i}g", "gondglass", g, (x + w[0], H + w[1], z + w[2]), {"kind": "glass", "boat": f"tp-gond{i}", "pivot": [0, 0, 0]}, yw)
    keep("tp-bowl", (G.TAGADA[0], 2.05, G.TAGADA[1])); new("tp-ship", "ship", ship(), (G.SHIP[0], Y0 + 21.5, G.SHIP[1]), {"kind": "swing", "amp": .72, "period": 8.4}, math.pi / 2)
    def blue(Cc): r, g, b = (Cc[:, i].astype(int) for i in range(3)); m = (r > 90) & (g < r * .45) & (b < r * .45); Cc[m, 0], Cc[m, 1], Cc[m, 2] = (r[m] * .18).astype(np.uint8), (r[m] * .42).astype(np.uint8), np.minimum(255, r[m] * .9).astype(np.uint8); return Cc
    keep("tp-carousel", (G.CARO[0], .3, G.CARO[1]), None, .66, blue); dr = sorted(n for n in par if n.startswith("tp-drop")); e = dict(par[dr[0]]["extras"], lo=1.6, hi=64., phase=0); keep(dr[0], (G.TOWER[0], par[dr[0]]["translation"][1], G.TOWER[1]), .45, 1.15, None, e)
    new("tp-balloon", "balloon", balloon(), (G.OCTO[0], Y0 + 1.0, G.OCTO[1]), {"kind": "turn", "speed": .45}); new("tp-jump", "jump", jump(), (G.JUMP[0], Y0 + .86, G.JUMP[1]), {"kind": "turn", "speed": .35})
    ex = js0["scenes"][0]["extras"]; clean(ex); ex["signs"] = [s for s in ex["signs"] if not ZN.contains(Point(s["at"][0], s["at"][2]))]; S = ex["seats"]; S[0].update(parts=[f"tp-gond{i}" for i in range(36)], local=[0, -2.72, 0]); b = G.B; at = lambda p, y=.28: [p[0], y, p[1]]
    ex["spots"] = {"start": at(b(690, 545)), "board-wheel": at(b(952, 362)), "board-disco": at(b(1008, 250)), "f-myland": at(b(648, 330)), "f-wheel": at(b(900, 400)), "f-wheel-top": [x, round(H + R - 3.1, 2), z], "f-disco": at(b(1006, 205)), "f-viking": at(b(992, 262)), "f-drop": at(b(852, 556)), "f-sea": at(b(452, 250)), "f-museum": at((-911.5, 668.0)), "f-light": [-993.8, 1.08, 821.6]}
    p = os.path.join(W, "themepark-movers.glb"); glbkit._write_packed(p, "themepark movers", packs, nodes, top, ex); print("저장", p, os.path.getsize(p) // 1024, "KB", "메시", len(packs), "세모", sum(len(i) for k in packs for i in k[2]))
if __name__ == "__main__": main()
