"""월미도 네 장면(바다열차·전망대·갑문·놀이공원)의 둘레를 채우는 자료를 셈으로 만듭니다. (AI 생성 아님)

- 건물: OpenStreetMap 건물 자리(© OpenStreetMap contributors, ODbL) 가운데 네모에 가까운 것은 상자 자료(blocks)로 바꿔
  걸어 보기 엔진이 창·셔터·간판·색 지붕을 그려요(walk-3d.js makeBlocks). 모양이 복잡한 것은 지금처럼 모형으로 둬요.
- 건물은 실제 자료(realfar.py · 국토교통부 GIS건물통합정보)로 채워요. 그 자료가 없을 때만 길이 난 블록에 낮은 집·상가·아파트·창고를 어림으로 채워요.
- 부두 마당: 수출 자동차가 줄지어 선 야적장, 컨테이너 더미, 창고 (항공 사진을 눈으로 보고 느낌만 맞춘 어림 배치)
좌표는 바다열차 장면과 같아요(미터, 원점 월미공원역).
"""
import math, numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely.strtree import STRtree

LOW = ["b8866a", "d8d0bf", "a9604a", "c9c4ba", "e2d8c4", "9aa1a5", "d9cbb0", "bfae98"]
APT = ["e9e4d8", "dfe1e0", "e6ddcc", "f0eee8"]
SHED = ["cfd3d2", "b9c2c4", "d8d2c2", "a9b4ba", "c4bfae", "9fb0b8", "dfe0da"]
OFF = ["8fa9ba", "9db5bd", "a9b0b4"]

def rect_of(poly):
    """네모에 가까운 건물이면 (x, z, 가로, 세로, 방향°)"""
    r = poly.minimum_rotated_rectangle
    if r.geom_type != "Polygon" or r.area < 1 or poly.area / r.area < .80: return None
    a = np.array(r.exterior.coords)[:4]; e0, e1 = a[1] - a[0], a[2] - a[1]; L0, L1 = np.hypot(*e0), np.hypot(*e1)
    if L0 < L1: e0, L0, L1 = e1, L1, L0
    if L1 < 2.2: return None
    k = math.sqrt(poly.area / r.area); c = poly.centroid
    return round(c.x, 1), round(c.y, 1), round(L0 * k, 1), round(L1 * k, 1), round(math.degrees(math.atan2(-e0[1], e0[0])), 1)

def fill_env(LAND, PARK, TL, inner, osm_polys, avoid, seed=77):
    """(blocks, cars, groves) — 빈 땅 채우기. avoid: 비울 다각형들."""
    rng = np.random.default_rng(seed); blocks, cars, groves = [], [], []
    solid = [p.buffer(3.0) for p in osm_polys]; tree = STRtree(solid); land = prep(LAND.buffer(-9)); bad = prep(unary_union([PARK.buffer(18), TL.buffer(15)] + list(avoid)))
    inner_d = lambda x, z: inner.distance(Point(x, z)); near_osm = STRtree(osm_polys)
    def ok(g):
        return land.contains(g) and not bad.intersects(g) and not any(solid[i].intersects(g) for i in tree.query(g))
    def quad(x, z, w, d, yaw):
        a = math.radians(yaw); c, s = math.cos(a), math.sin(a); return Polygon([(x + u * c + v * s, z - u * s + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
    def put(x, z, w, d, h, ty, cols, yaw):
        if ok(quad(x, z, w + 1, d + 1, yaw)): blocks.append([round(x, 1), round(z, 1), round(w, 1), round(d, 1), round(h, 1), ty, int(rng.integers(1, 98)), str(rng.choice(cols)), yaw]); return True
        return False
    lots = {"n": 0}
    def yard(x, z, w, d, yaw, kind, y=0.0):
        """부두 마당 한 칸: car 자동차 줄 · box 컨테이너 · shed 창고"""
        a = math.radians(yaw); c, s = math.cos(a), math.sin(a); at = lambda u, v: (x + u * c + v * s, z - u * s + v * c)
        if kind == "shed": put(x, z, w * .82, d * .62, rng.uniform(8, 12), 5, SHED, yaw); return
        if kind == "box":
            for u in np.arange(-w / 2 + 18, w / 2 - 16, 40):
                for v in (-d / 4, d / 4):
                    q = at(u, v); n = int(rng.integers(1, 5)); k = int(rng.integers(2, 4))
                    if rng.random() < .85 and ok(quad(*q, 12.2 * k, d * .36, yaw)): blocks.append([round(q[0], 1), round(q[1], 1), round(12.2 * k, 1), round(2.5 * int(d * .36 / 2.5), 1), round(2.6 * n, 1), 6, int(rng.integers(1, 98)), "ffffff", yaw])
            return
        col = int(rng.choice([0, 0, 1, 2]))
        for v in np.arange(-d / 2 + 4, d / 2 - 3, 5.4):                                                          # 앞뒤로 붙여 세운 줄
            if rng.random() < .3: col = int(rng.choice([0, 0, 0, 1, 1, 2, 2, 3, 4, 6, 5, 8]))
            us = [u for u in np.arange(-w / 2 + 3, w / 2 - 2, 2.55) if ok(Point(*at(u, v)).buffer(2.4))]; k = 0
            while k < len(us):                                                                                      # 이어진 자리는 한 줄로 묶어요: [첫 차 x, z, 줄 방향°, 대수, 색]
                e = k
                while e + 1 < len(us) and us[e + 1] - us[e] < 2.6: e += 1
                q = at(us[k], v); cars.append([round(q[0], 1), round(q[1], 1), yaw, e - k + 1, col, y]); lots["n"] += e - k + 1; k = e + 1
    # ① 부두 마당과 ② 시내 블록: 부두 방향(약 -25°)으로 기울인 격자
    def grid(ang, x0, z0, x1, z1, W, D, road, test, fn):
        a = math.radians(ang); c, s = math.cos(a), math.sin(a); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; R = math.hypot(x1 - x0, z1 - z0) / 2
        for i in range(-int(R / W) - 1, int(R / W) + 2):
            for j in range(-int(R / D) - 1, int(R / D) + 2):
                u, v = i * W, j * D; x, z = cx + u * c + v * s, cz - u * s + v * c
                if x0 < x < x1 and z0 < z < z1 and test(x, z): fn(x, z, W - road, D - road, ang)
    def quay(x, z, w, d, yaw):
        g = quad(x, z, w, d, yaw)
        if not land.contains(g.centroid): return
        p = rng.random()
        kind = "car" if p < .16 else "box" if p < .62 else "shed" if p < .92 else ""
        if kind == "car" and lots["n"] > 3400: kind = "box"
        if kind: yard(x, z, w, d, yaw, kind)
    def export(x, z, w, d, yaw):                                                                        # 갑문 둘레 수출 자동차 야적장
        if rng.random() < .8: yard(x, z, w, d, yaw, "car")
    grid(-72.0, 95, 640, 330, 1010, 62, 46, 13, lambda x, z: 12 < inner_d(x, z), export)
    grid(-12.7, -590, 985, -60, 1140, 64, 40, 12, lambda x, z: True, export)
    grid(-12.7, -640, 1330, -160, 1500, 64, 42, 13, lambda x, z: True, export)
    is_quay = lambda x, z: 24 < inner_d(x, z) < 150
    grid(-25.5, 380, 700, 2000, 2090, 74, 40, 12, lambda x, z: is_quay(x, z), quay)
    grid(-25.5, -330, 1380, 380, 2090, 74, 40, 12, lambda x, z: is_quay(x, z), quay)
    def town(x, z, w, d, yaw):
        a = math.radians(yaw); c, s = math.cos(a), math.sin(a); at = lambda u, v: (x + u * c + v * s, z - u * s + v * c); p = rng.random(); hill = math.hypot(x - 1423, z - 133)
        if hill < 165: return                                                                                   # 자유공원 언덕은 숲으로
        if p < .055: groves.append([round(x), round(z), 20, 7, 14]); return
        if p < .17 and w > 50:
            hh = 34 + int(rng.integers(0, 8)) * 5.7
            for v in (-d / 2 + 8, d / 2 - 8): put(*at(0, v), w * .8, 12.5, hh, 0, APT, yaw)
            return
        if p < .22: put(*at(0, 0), 26, 20, rng.uniform(24, 58), 1, OFF, yaw); return
        villa = rng.random() < .30; u = -w / 2
        while u < w / 2 - 8:
            bw = rng.uniform(9, 17) * (1.25 + max(0.0, math.hypot(x, z - 400) - 1000) / 900)
            for v in (-1, 1):
                bd = rng.uniform(.34, .44) * d; q = at(u + bw / 2, v * (d / 2 - bd / 2))
                if rng.random() < .93: put(*q, bw - .8, bd, (.9 + 2.8 * int(rng.integers(3, 5))) if villa else 3.3 + 3.05 * int(rng.integers(0, 5)) + .6, 4 if villa else 2, LOW, yaw)
            u += bw
    def works(x, z, w, d, yaw):
        p = rng.random()
        if p < .72: put(x, z, w * rng.uniform(.6, .92), d * rng.uniform(.5, .8), rng.uniform(7, 13), 5, SHED, yaw)
        elif p < .85: yard(x, z, w, d, yaw, "box")
        else: town(x, z, w, d, yaw)
    empty = lambda x, z: near_osm.geometries is not None and all(osm_polys[i].distance(Point(x, z)) > 6 for i in near_osm.query(Point(x, z).buffer(30)))
    grid(-25.5, 760, -480, 2250, 2100, 78, 48, 11, lambda x, z: inner_d(x, z) > 150 and empty(x, z), town)          # 중구 시내
    grid(18.0, 1150, -1600, 2350, -480, 78, 48, 11, lambda x, z: empty(x, z), works)                              # 북쪽 공장 지대
    grid(-32.0, -900, 1400, 380, 2150, 80, 50, 12, lambda x, z: inner_d(x, z) > 150 and empty(x, z), works)        # 연안부두 쪽
    groves += [[1423, 133, 170, 46, 120], [1380, 60, 110, 30, 90], [1500, 205, 105, 28, 90]]                       # 자유공원 언덕(응봉산)
    print("cars", lots["n"], "rows", len(cars)); return blocks, cars, groves
