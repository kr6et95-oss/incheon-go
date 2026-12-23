"""개항장 거리의 지도 모형 둘(인천개항박물관 · 대불호텔 전시관과 생활사 전시관)을 걸어보기 장면과 같은 코드로 만듭니다. (AI 생성 아님, 2026-12-23)

tools/chinatown_port.py 의 museum() · hotel() 을 평평한 땅 위에 그대로 불러 써서, 지도에서 보던 건물과 걸어가서 만나는 건물이 같아요.
좌표: 미터, x = 동쪽, y = 위, z = 남쪽. 원점은 data/world.js 의 center (아래 CENTER).
사용: python tools/make_port_map.py            → assets/open-port-museum/open-port-museum-map.glb, assets/daebul-hotel/daebul-hotel-map.glb
"""
import ast, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault("GLB_BAKE_LMAX", "3")
from glbkit import Mesh, save_small, hexcol, mix, _soft, bush_mark
from walkkit import place, shade, tint
import figures
import chinatown_port as PORT

def helpers():
    """걸어보기 코드(make_walk_chinatown.py)를 돌리지 않고 작은 도우미 함수만 빌려 와요."""
    G = dict(np=np, math=math, Mesh=Mesh, hexcol=hexcol, mix=mix, shade=shade, tint=tint, place=place)
    want = {"slab", "win_frame", "disc"}; tree = ast.parse(open(os.path.join(HERE, "make_walk_chinatown.py"), encoding="utf-8").read())
    exec(compile(ast.Module([n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in want], []), "helpers", "exec"), G); return G

def ground(M, corners, y=.03, rim=2.6):
    """거리 돌바닥: 네모 판석. 가장자리는 지도 바탕색으로 스며들어요."""
    s0, s1, t0, t1 = corners; st = 1.3; bg = hexcol("#fff5e7"); g1, g2 = hexcol("#bdb9b0"), hexcol("#a7a49c")
    for i in range(int(round((s1 - s0) / st))):
        for j in range(int(round((t1 - t0) / st))):
            a, b = s0 + i * st, t0 + j * st; k = min(a - s0, s1 - a - st, b - t0, t1 - b - st); f = max(0.0, 1 - k / rim) ** 1.4 * .85; c = mix(mix(g1, g2, .2 + .6 * abs(math.sin(i * 12.9 + j * 78.2))), bg, f)
            q = [PORT.xz(a + u, b + v) for u, v in ((0, 0), (st, 0), (st, st), (0, st))]; M.quad(*[(float(p[0]), y - .06 * f, float(p[1])) for p in q][::-1], c)

def make(kind):
    G = helpers(); m, SIGNS, SPOT = Mesh(), [], {}
    G.update(m=m, MD=m, H1=lambda x, z: 0.0, SIGNS=SIGNS, SPOT=SPOT, bush=lambda k, x, z, y, r, ratio=.85, *a, **kw: bush_mark(m, x, y, z, r, k, ratio=ratio))
    if kind == "museum":
        D = json.load(open(os.path.join(HERE, "data", "chinatown_osm.json"), encoding="utf-8")); P = next(np.array(b["pts"], float) for b in D["buildings"] if np.hypot(*(np.mean(b["pts"], 0) - np.array([227, 246]))) < 4)
        def edge(P_, _):                                                                              # 신포로23번길(북동쪽)을 보는 변
            for a, b in zip(P_, np.roll(P_, -1, 0)):
                t = (b - a) / np.hypot(*(b - a)); n = np.array([t[1], -t[0]]); n = n if n @ ((a + b) / 2 - P_.mean(0)) > 0 else -n
                if n @ -PORT.T > .9: return a, b, n, float(np.hypot(*(b - a)))
        G["edge_facing_road"] = edge; PORT.museum(G, P); s, t = PORT.st(P[:, 0], P[:, 1]); ground(m, (s.min() - 4.2, s.max() + 4.2, t.min() - 9.4, t.max() + 2.6))
    else: PORT.hotel(G); ground(m, (6.6, 40.4, -3.9, 26.0))
    return m

CENTER = {"museum": (126.620603, 37.47327), "hotel": (126.619879, 37.473648)}
def main():
    for kind, out in (("museum", "open-port-museum/open-port-museum-map.glb"), ("hotel", "daebul-hotel/daebul-hotel-map.glb")):
        if len(sys.argv) > 1 and kind not in sys.argv[1:]: continue
        m = make(kind); c = ((CENTER[kind][0] - 126.618) * 88340, (37.4755 - CENTER[kind][1]) * 110980); m.p = [np.array([p[0] - c[0], max(0.0, p[1]), p[2] - c[1]]) for p in m.p]      # 땅속 기단은 지도 바닥에서 잘라요
        P = np.asarray(m.p); print(kind, "tris", len(m.i) // 3, "box", P.min(0).round(1), P.max(0).round(1)); save_small(m, os.path.join(HERE, "..", "assets", out), kind)
if __name__ == "__main__": main()
