"""포스코타워-송도 걸어 보기 장면의 움직이는 것(컨벤시아대로의 차)과 자리 이름을 만듭니다. (AI 생성 아님, 2026-12-27)

탑·로비·65층·길·건물은 make_town.py posco(+ pc_landmarks.py)이 만들어요.
사용: python -B tools/make_walk_posco.py            → assets/walk/posco.glb, assets/walk/posco-movers.glb
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pc_landmarks as PC
from pc_landmarks import st, SD, HSW, HNE, HD, D65, DC, SCOPES
from glbkit import Mesh, hexcol, save_parts
from walkkit import car
PARTS = []; OUTD = os.path.join(HERE, "..", "assets", "walk")
def build(fn, *a, **k): m = Mesh(); fn(m, *a, **k); return m
CAR = {n: build(car, k, hexcol(c)) for n, k, c in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "suv", "#3d5a78"), ("taxi", "taxi", "#d98a3a"), ("bus_g", "bus", "#3f8a4f"), ("bus_b", "bus", "#2f62a8"))}
lane = lambda s, t0, t1: [[round(p[0], 2), .02, round(p[1], 2)] for t in np.linspace(t0, t1, 60) for p in [st(s, t)]]
K0, K1, KS, KN = PC.K0, PC.K1, PC.KS, PC.KN; L = []
for i, (s, up, names, spd) in enumerate(((K1 + 1.7, 1, ["car_w", "car_k", "car_s"], 13.0), (K1 + 5.0, 1, ["car_b", "taxi", "car_w"], 12.0), (K1 + 8.4, 1, ["bus_g", "car_s"], 10.5), (K0 - 1.7, -1, ["car_s", "car_b", "car_k"], 13.0), (K0 - 4.9, -1, ["taxi", "car_w", "car_s"], 12.0), (K0 - 8.2, -1, ["car_k", "bus_b"], 10.5))):
    p = lane(s, *((-258, 240) if up > 0 else (240, -258)))
    for j, nm in enumerate(names): PARTS.append((f"drv{i}_{j}", nm, CAR[nm], tuple(p[0]), 0.0, {"kind": "drive", "path": p, "speed": spd, "phase": (j + .29 * i) / len(names), "lane": i, "half": 5.6 if nm.startswith("bus") else 2.4}))
sp = lambda p, y=.05: [round(float(p[0]), 2), round(float(y), 2), round(float(p[1]), 2)]; T = D65 + .06; sw, nw, ne = SD["sw"][0], SD["nw"][0], SD["ne"][0]
dk = lambda q, d: tuple(np.array(q) + (DC - q) / np.linalg.norm(DC - q) * d); V_ = PC._v; far = lambda u: np.array(V_[PC._far(u)])
SPOTS = {"start": sp(sw.uv(27.0, 21.0)), "look": sp(sw.uv(22.0, 0), 14.0),
         "f-plaza": sp(sw.uv(16.0, 9.5)), "f-shape": sp(st(-36.0, -46.0)), "f-lobby": sp(sw.uv(23.0, -4.2)), "f-map": sp(PC.SD["nw"][0].uv(24.5, -6.2)), "f-lift": sp(HNE.uv(0, 1.6)), "f-deck": sp(HD.uv(0, 2.4), T), "f-sea": sp(dk(far((-.2, 1)), 8.0), T), "f-park": sp(dk(far((-1, -1)), 9.0), T), "f-flags": sp(st(-60.5, -4.0), .18), "f-convensia": sp(PC.a3([(405, 165)])[0]), "f-hotel": sp(ne.uv(29.0, 9.0)), "f-gate": sp(st(-93.0, 26.0)),
         "n-plaza": sp(sw.uv(33.0, 13.0)), "n-lobby": sp(HSW.uv(-5.2, 3.6)), "n-deck": sp(dk(far((1, 0)), 8.5), T), "n-convensia": sp(PC.a3([(440, 185)])[0]), "n-park": sp(st(-92.0, 38.0)),
         "y-1994": sp(st(-36.0, 20.0)), "y-2006": sp(sw.uv(8.0, 12.0)), "y-2008": sp(PC.b3([(500, 60)])[0]), "y-2009": sp(st(-94.5, 14.0)) if False else sp(st(-93.5, -30.0)), "y-2014": sp(PC.SD["nw"][0].uv(36.0, -5.0)), "y-65": sp(HD.uv(-6.0, 3.2), T),
         "c-bag": sp(ne.uv(21.0, 11.4)), "c-bag-to": sp(HNE.uv(-4.6, 2.4)), "c-doc": sp(PC.a3([(355, 215)])[0]), "c-doc-to": sp(PC.SD["nw"][0].uv(29.5, -8.6)),
         "p-up": sp(sw.uv(40.0, 19.0)), "p-flags": sp(st(-60.5, 9.0), .18), "p-deck": sp(dk(far((-1, -1)), 12.5), T), "p-convensia": sp(PC.b3([(560, 20)])[0]),
         "scope-park": sp(dk(far((-1, -1)), 7.0), T), "scope-park-at": sp(dk(far((-1, -1)), 5.2), T), "scope-sea": sp(dk(far((-.2, 1)), 6.2), T), "scope-sea-at": sp(dk(far((-.2, 1)), 4.2), T)}
u = lambda q: [round(float(v), 3) for v in (lambda d: (d[0], 0, d[1]))((far(q) - DC) / np.linalg.norm(far(q) - DC))]
SEATS = [{"id": "scopePark", "label": "🔭 망원경으로 공원 보기", "board": "scope-park", "at": "scope-park-at", "near": 5, "look": u((-1, -1)), "tilt": -.3, "dur": 40, "hint": "저 아래 물길이 센트럴파크야! 화면을 밀어서 둘러봐.", "done": "다 봤어? 다른 쪽 창문도 가 보자!"},
         {"id": "scopeSea", "label": "🔭 망원경으로 바다 쪽 보기", "board": "scope-sea", "at": "scope-sea-at", "near": 5, "look": u((-.2, 1)), "tilt": -.16, "dur": 40, "hint": "바다를 메워 만든 땅이 바둑판처럼 펼쳐져 있어!", "done": "와, 바다가 도시가 되다니!"}]
extras = {"water": -60.0, "minWalkY": -4.0, "spots": SPOTS, "seats": SEATS, "backdrop": ["hills"], "hillList": PC.hills(), "fogAt": [700, 7000], "camFar": 12000}
A, B = PC.LIFT_A, PC.LIFT_B
if __name__ == "__main__":
    m = Mesh(); q = st(-31.0, -30.0); m.box((q[0], -.2, q[1]), (.2, .2, .2), hexcol("#6b5a42")); m.save(os.path.join(OUTD, "posco.glb"), "posco-walk"); save_parts(PARTS, os.path.join(OUTD, "posco-movers.glb"), "posco movers", extras)
    print("spots", len(SPOTS), "parts", len(PARTS)); print("doors a", sp(A, .07), "b", sp(B, T))
