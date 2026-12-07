"""송도 센트럴파크 '걸어 보기'에 더 세울 산책객 길 (2026-12-07).

공원 안 산책로(OpenStreetMap 의 footway·path·pedestrian·cycleway, 다리·계단·보도 제외)를 곧은 토막으로 잘라
산책객이 오갈 줄 [x, z, yaw, 길이] 를 assets/central-park/crowd-lines.json 에 적어요.
walk-3d.js 의 addCrowd 가 이 줄마다 모형의 산책객을 복사해 세우고, 실제로 걸을 수 없는 줄(공원 밖 도시 등)은 그때 빼요.
좌표는 make_central_park.py · cp_osm.py 와 같은 기준(웨스트보트하우스 근처, x = 동쪽 m, z = 남쪽 m).
yaw 는 add_walkers 와 같아요: 걷는 쪽 = (cos yaw, -sin yaw).

지도 자료 © OpenStreetMap contributors (ODbL 1.0). 원본: tools/ref/central-park-osm.json
사용: python tools/make_park_crowd.py
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref", "central-park-osm.json")
OUT = os.path.join(HERE, "..", "assets", "central-park", "crowd-lines.json")
LON0, LAT0, KX, KY = 126.63046, 37.39391, 88402.0, 110950.0   # cp_osm.py 와 같아요
KINDS = {"footway", "path", "pedestrian", "cycleway"}
SPACING = 34.0    # 산책로를 따라 이만큼마다 한 줄
SEG = (12.0, 30.0)  # 한 줄 길이 (가장 짧게, 가장 길게)
TURN = 0.35       # 이보다 많이 꺾이면(약 20°) 줄을 끊어요


def P(q): return ((q["lon"] - LON0) * KX, -(q["lat"] - LAT0) * KY)


def main():
    E = json.load(open(REF, encoding="utf-8"))["elements"]
    rng = np.random.default_rng(1207)
    lines = []
    for e in E:
        t = e.get("tags", {})
        if e["type"] != "way" or t.get("highway") not in KINDS or not e.get("geometry"): continue
        if t.get("footway") in ("sidewalk", "crossing") or t.get("bridge") or t.get("tunnel") or t.get("area") == "yes": continue
        pts = np.array([P(q) for q in e["geometry"]])
        if len(pts) < 2: continue
        # 곧은 토막(크게 꺾이지 않는 이음)으로 나눠요
        runs, cur = [], [pts[0]]
        for i in range(1, len(pts)):
            if len(cur) >= 2:
                a, b = cur[-1] - cur[-2], pts[i] - cur[-1]
                if np.linalg.norm(a) > 0.01 and np.linalg.norm(b) > 0.01:
                    turn = abs(np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b))
                    if turn > TURN: runs.append(np.array(cur)); cur = [cur[-1]]
            cur.append(pts[i])
        runs.append(np.array(cur))
        carry = rng.uniform(0, SPACING)          # 길마다 시작 자리를 흩어요
        for run in runs:
            seg_len = np.linalg.norm(np.diff(run, axis=0), axis=1); L = seg_len.sum()
            if L < SEG[0]: carry -= L; continue
            a, b = run[0], run[-1]; d = b - a; Ld = np.linalg.norm(d)
            if Ld < SEG[0] or Ld < 0.9 * L: continue   # 휘어진 토막은 건너뛰어요
            u = d / Ld; s = max(0.0, carry % SPACING)
            while s + SEG[0] <= Ld:
                ln = min(SEG[1], Ld - s - 0.5)
                if ln < SEG[0]: break
                p0 = a + u * s
                if rng.random() < 0.5: p0, uu = p0 + u * ln, -u      # 반은 반대쪽에서 출발
                else: uu = u
                lines.append([round(float(p0[0]), 2), round(float(p0[1]), 2), round(float(-np.arctan2(uu[1], uu[0])), 3), round(float(ln), 1)])
                s += SPACING
            carry = s - Ld
    json.dump({"note": "센트럴파크 산책객 줄 [x, z, yaw, len] — tools/make_park_crowd.py, 지도 자료 © OpenStreetMap contributors (ODbL)", "lines": lines},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("lines", len(lines), "->", os.path.relpath(OUT))


if __name__ == "__main__":
    main()
