"""트라이볼을 코드로 만듭니다(지도·걸어 보기 공용). (AI 생성 모형 아님, 2026-12-25)

왜 새로 만들었나: 예전 AI 모형(Rodin)은 그릇 밑동이 너무 굵고, 큰 그릇이 실제와 반대쪽(북서)에 놓였고, 판 이음매가 뭉개져 있었어요.
근거:
- 지붕 테두리와 연못, 그릇 밑을 지나는 길: OpenStreetMap(© OpenStreetMap contributors, ODbL) way 313555557(건물 98점)·448332288(연못)·314461625·1035324455(지붕 밑 보행로)
  → 큰 그릇은 동남쪽(반지름 약 25 m), 작은 그릇 둘은 북쪽(약 13 m)과 서쪽(약 11 m).
- 설계자 설명(ArchDaily 190720): 평평한 지붕과 굽은 바닥의 '역쉘', 네모난 연못 위에 뜬 모양, 긴 다리로 밑을 지나 들어감, 껍질 아래쪽은 노출 콘크리트·위쪽은 알루미늄 판.
- 밑동 굵기와 기울기, 판 나눔은 assets/tribowl-tripo/reference-sheet.png 의 정면·옆면 비율(밑동 : 지붕 테두리 ≈ 1 : 4). 치수는 어림이에요.
껍질은 '위에서 볼 때 자리마다 높이 하나'인 면이라, 자리 (x, z) → 바닥 높이 under(x, z) 로 셈해요. 걸어 보기의 다리·유리 현관(make_central_park.py)도 이 식을 불러 자리를 맞춰요.
좌표: 센트럴파크 장면과 같은 미터(x 동, z 남). 모형 파일은 (386.07, -38.21) 을 가운데로 옮겨 담아요. y = 0 은 둘레 땅.
사용: python -B tools/make_tribowl.py ../assets/tribowl/tribowl-code.glb
"""
import json, math, os, struct, sys, io
import numpy as np
import shapely
from shapely.geometry import Polygon, Point
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CX, CZ = 386.0733, -38.2112
_o = json.load(open(os.path.join(HERE, "ref", "central-park-osm.json")))
_g = next(e for e in _o["elements"] if e.get("id") == 313555557)["geometry"]; _k = 111320 * math.cos(math.radians(37.3942544))
OUT = np.array([[(q["lon"] - 126.6348253) * _k + CX, -(q["lat"] - 37.3942544) * 110950 + CZ] for q in _g])[:-1]
def _smooth(P, n=360, it=3):
    P = np.asarray(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[P, P[:1]], axis=0).T))]; Q = np.r_[P, P[:1]]; t = np.linspace(0, L[-1], n + 1)[:-1]; R = np.stack([np.interp(t, L, Q[:, i]) for i in (0, 1)], 1)
    for _ in range(it): R = (np.roll(R, 2, 0) + 4 * np.roll(R, 1, 0) + 6 * R + 4 * np.roll(R, -1, 0) + np.roll(R, -2, 0)) / 16
    return R
RIM = _smooth(OUT); RIMP = Polygon(RIM)
# 그릇마다: 밑동 가운데, 밑동 반지름, 지붕 높이, 둘레 판 수
FEET = [dict(n="큰", c=(400.9, -18.0), r=5.2, h=17.6, m=80), dict(n="북", c=(386.4, -69.4), r=4.0, h=12.6, m=48), dict(n="서", c=(364.4, -47.0), r=3.7, h=12.0, m=42)]
CORE = (380.4, -42.4)                                                        # 세 그릇이 만나는 가운데의 콘크리트 원뿔 기둥(보행로 끝의 문 자리에서 어림)
def _ss(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _dists(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); D = np.stack([np.maximum(np.hypot(x - f["c"][0], z - f["c"][1]) - f["r"], 0) for f in FEET]); return D
def rim_dist(x, z):
    """지붕 테두리까지의 거리(안쪽 +, 바깥 -)."""
    p = shapely.points(np.asarray(x, float), np.asarray(z, float)); d = shapely.distance(shapely.linearrings(np.r_[RIM, RIM[:1]]), p); return np.where(shapely.contains(RIMP, p), d, -d)
def _bridge(D):
    s = np.sort(D, 0); return _ss(.42, .98, (s[0] + .6) / (s[1] + .6))       # 두 그릇에서 비슷하게 먼 곳(허리) = 1
def roof(x, z, D=None):
    """지붕 높이: 그릇마다 평평하고, 허리에서 매끈하게 이어져요."""
    D = _dists(x, z) if D is None else D; w = 1 / (D + .5) ** 4; w = w / w.sum(0); return sum(w[i] * f["h"] for i, f in enumerate(FEET))
def under(x, z):
    """바닥(껍질 밑면) 높이. 밑동 안은 땅 밑."""
    D = _dists(x, z); d1 = np.maximum(np.min(np.stack([np.hypot(np.asarray(x, float) - f["c"][0], np.asarray(z, float) - f["c"][1]) - f["r"] for f in FEET]), 0), -1.4); d2 = np.maximum(rim_dist(x, z), 0); s = d1 / np.maximum(np.maximum(d1, 0) + d2, 1e-6); b = _bridge(D); H = roof(x, z, D) - .55
    return -.55 + (H + .55) * s * (1 - .92 * b * (1 - s)) * (1 - .10 * np.sin(np.pi * np.clip(s, 0, 1)) * (1 - b))      # 그릇 옆은 살짝 안으로 휜 곧은 비탈
def contour(i, y, a0, a1, n):
    """i 번 그릇에서 방위각 a0~a1(도, x축에서 z쪽으로) 사이, 밑면이 높이 y 가 되는 점들(유리 현관 자리)."""
    c = np.array(FEET[i]["c"]); P = []
    for a in np.radians(np.linspace(a0, a1, n)):
        d = np.array([math.cos(a), math.sin(a)]); lo, hi = FEET[i]["r"], FEET[i]["r"] + 14
        for _ in range(40):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if under(*(c + d * mid)) < y else (lo, mid)
        P.append(tuple(c + d * lo))
    return P
def wall_r(i, a, ys):
    """방위각 a(라디안)에서 밑면 높이가 ys 가 되는 반지름들."""
    c = np.array(FEET[i]["c"]); d = np.array([math.cos(a), math.sin(a)]); R = np.linspace(FEET[i]["r"], FEET[i]["r"] + 14, 400); u = under(c[0] + d[0] * R, c[1] + d[1] * R); return [float(np.interp(y, u, R)) for y in ys]

# ── 그물 짜기: 촘촘한 네모 칸을 테두리·재료 경계에서 정확히 잘라요 ─────────────────────────
def _clip(tris, f):
    """tris (n,3,2) 를 f(x, z) >= 0 인 쪽만 남겨요(경계는 곧은 보간)."""
    out = []; v = f(tris[..., 0].ravel(), tris[..., 1].ravel()).reshape(-1, 3)
    for t, w in zip(tris, v):
        if (w >= 0).all(): out.append(t); continue
        if (w < 0).all(): continue
        P = []
        for i in range(3):
            j = (i + 1) % 3
            if w[i] >= 0: P.append(t[i])
            if (w[i] >= 0) != (w[j] >= 0): k = w[i] / (w[i] - w[j]); P.append(t[i] + (t[j] - t[i]) * k)
        for k in range(1, len(P) - 1): out.append(np.array([P[0], P[k], P[k + 1]]))
    return np.array(out)
def _grid(step):
    x0, z0, x1, z1 = RIMP.bounds; X, Z = np.arange(x0 - step, x1 + step, step), np.arange(z0 - step, z1 + step, step); T = []
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            a, b, c, d = (X[i], Z[j]), (X[i + 1], Z[j]), (X[i + 1], Z[j + 1]), (X[i], Z[j + 1]); T += [[a, b, c], [a, c, d]] if (i + j) % 2 else [[a, b, d], [b, c, d]]
    return np.array(T, float)
def near(x, z): return np.argmin(_dists(x, z), 0)
def panel_field(x, z):
    """+ 면 알루미늄 판, - 면 노출 콘크리트(그릇 아래쪽과 허리)."""
    D = _dists(x, z); y = under(x, z); s = np.sort(D, 0); b = (s[0] + .6) / (s[1] + .6); H = np.array([f["h"] for f in FEET])[np.argmin(D, 0)]; return np.minimum(y - H * .235, (.60 + .10 * _ss(0, 6, rim_dist(x, z)) * 0 - b) * 18)

def build():
    parts = {}
    def add(k, P, N, UV=None, C=None): d = parts.setdefault(k, [[], [], [], []]); d[0].append(np.asarray(P, float).reshape(-1, 3)); d[1].append(np.asarray(N, float).reshape(-1, 3)); d[2].append(np.zeros((len(d[0][-1]), 2)) if UV is None else np.asarray(UV, float).reshape(-1, 2)); d[3].append(np.ones((len(d[0][-1]), 3)) if C is None else np.asarray(C, float).reshape(-1, 3))
    T = _clip(_grid(.9), rim_dist)
    T = _clip(T, lambda x, z: under(x, z) + .9)                                   # 물 밑은 잘라요
    e = .05
    def nrm(x, z): gx, gz = (under(x + e, z) - under(x - e, z)) / (2 * e), (under(x, z + e) - under(x, z - e)) / (2 * e); n = np.stack([gx, -np.ones_like(gx), gz], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
    for kind, f in (("panel", panel_field), ("concrete", lambda x, z: -panel_field(x, z))):
        q = _clip(T, f); x, z = q[..., 0].ravel(), q[..., 1].ravel(); y = np.where(rim_dist(x, z) < .02, roof(x, z) - .55, under(x, z)); y = np.maximum(y, -.9); y[np.argmin(y)] = -.9; P = np.stack([x, y, z], -1); d_ = rim_dist(x, z); k_ = np.where(d_ < .3, .3, 0)       # 테두리 바로 옆의 법선은 조금 안쪽에서 재요
        cx, cz = q.mean(1)[:, 0], q.mean(1)[:, 1]; xi, zi = x + (np.repeat(cx, 3) - x) * (k_ > 0), z + (np.repeat(cz, 3) - z) * (k_ > 0); N = nrm(xi, zi)
        if kind == "panel":
            i = np.repeat(near(cx, cz), 3); c = np.array([f_["c"] for f_ in FEET])[i]; m_ = np.array([f_["m"] for f_ in FEET])[i]; a = np.arctan2(z - c[:, 1], x - c[:, 0]).reshape(-1, 3)
            a = np.where(a - a[:, :1] > math.pi, a - 2 * math.pi, np.where(a - a[:, :1] < -math.pi, a + 2 * math.pi, a)).ravel(); UV = np.stack([a / (2 * math.pi) * m_ / 8, y / .86 / 8], -1)
        else: UV = np.stack([(x + z * .35) / 6.0, (y + z * .2) / 6.0], -1)
        ao = np.clip(.55 + .45 * _ss(-.9, 6, y) * 1.0, 0, 1) if kind == "concrete" else np.clip(.80 + .20 * _ss(3, 12, y), 0, 1); add(kind, P[:, [0, 1, 2]], N, UV, np.repeat(ao[:, None], 3, 1))
    # 지붕 테두리: 바깥 옆판 0.55 m, 넓은 갓, 검은 홈, 안쪽 평지붕
    n = len(RIM); t = np.roll(RIM, -1, 0) - np.roll(RIM, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); o = np.stack([t[:, 1], -t[:, 0]], 1); sg = np.sign(np.mean(np.sum(o * (RIM - RIMP.centroid.coords[0]), 1))); o = o * sg
    yr = roof(RIM[:, 0], RIM[:, 1]); s_ = np.r_[0, np.cumsum(np.hypot(*(np.roll(RIM, -1, 0) - RIM).T))]
    def band(k, r0, y0, r1, y1, up, uv=8.0, col=1.0):
        A, B = RIM - o * r0, RIM - o * r1; ya, yb = (yr if r == 0 else roof(X[:, 0], X[:, 1]) for r, X in ((r0, A), (r1, B)))      # 안쪽은 그 자리의 지붕 높이에 맞춰요(오목한 모서리에서 틈이 벌어지지 않게)
        for i in range(n):
            j = (i + 1) % n; N = [np.array([o[q][0] * (1 - up), up, o[q][1] * (1 - up)]) for q in (i, j, j, i)]; Q = [(A[i][0], ya[i] + y0, A[i][1]), (A[j][0], ya[j] + y0, A[j][1]), (B[j][0], yb[j] + y1, B[j][1]), (B[i][0], yb[i] + y1, B[i][1])]; U = [(s_[i] / uv, 0), (s_[i + 1] / uv, 0), (s_[i + 1] / uv, .12), (s_[i] / uv, .12)]
            idx = [0, 1, 2, 0, 2, 3]; P3 = [np.array(Q[q]) for q in idx]; nn = np.cross(P3[1] - P3[0], P3[2] - P3[0]); idx = idx if nn @ N[0] > 0 else [0, 2, 1, 0, 3, 2]; add(k, [Q[q] for q in idx], [N[q] for q in idx], [U[q] for q in idx], np.full((6, 3), col))
    band("trim", 0, -.56, 0, 0, 0.0); band("trim", 0, 0, 1.15, 0, 1.0); band("dark", 1.15, 0, 1.15, -.13, 0.0); band("dark", 1.15, -.09, 1.36, -.09, 1.0, col=1.0)
    R = _clip(_grid(2.4), lambda x, z: rim_dist(x, z) - 1.05); x, z = R[..., 0].ravel(), R[..., 1].ravel(); y = roof(x, z) - .105; g = lambda q, w: (roof(q + .2, w) - roof(q - .2, w)) / .4; gz = lambda q, w: (roof(q, w + .2) - roof(q, w - .2)) / .4; N = np.stack([-g(x, z), np.ones_like(x), -gz(x, z)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True)
    P = np.stack([x, y, z], -1).reshape(-1, 3, 3); f_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1] < 0; P[f_] = P[f_][:, [0, 2, 1]]; add("roof", P.reshape(-1, 3), np.where(True, N, N), np.stack([P[..., 0].ravel() / 9.6, P[..., 2].ravel() / 9.6], -1))
    # 껍질에 난 작은 네모 환기창(참고 그림의 검은 네모)
    for i, a, hy in ((0, 35, 6.6), (0, 128, 7.4), (0, -20, 8.4), (1, -140, 5.0), (1, -40, 5.6), (2, 160, 4.8), (2, 80, 5.4)):
        f = FEET[i]; r = wall_r(i, math.radians(a), [hy, hy + .75]); d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s = np.array([-d[1], d[0]]) * .62; c = np.array(f["c"]); q = [(*(c + d * (rr + .06) + s * k), yy) for rr, yy, k in ((r[0], hy, -1), (r[0], hy, 1), (r[1], hy + .75, 1), (r[1], hy + .75, -1))]
        Q = [np.array([v[0], v[2], v[1]]) for v in q]; nn = np.cross(Q[1] - Q[0], Q[2] - Q[0]); idx = [0, 1, 2, 0, 2, 3] if nn[1] < 0 else [0, 2, 1, 0, 3, 2]; nn = nn / np.linalg.norm(nn) * (1 if nn[1] < 0 else -1); add("dark", [Q[v] for v in idx], [nn] * 6)
    # 지도용 연못 물(걸어 보기에서는 dry 로 빼고 장면의 물이 대신해요)
    W = np.array([(392.6, -85.8), (438.6, -3.6), (402.0, 33.9), (354.3, -51.4)]); Q = [np.array([p[0], -.10, p[1]]) for p in W]; nn = np.cross(Q[1] - Q[0], Q[2] - Q[0]); idx = [0, 1, 2, 0, 2, 3] if nn[1] > 0 else [0, 2, 1, 0, 3, 2]; add("water", [Q[v] for v in idx], [(0, 1, 0)] * 6, None, np.tile(np.array([.055, .15, .21]), (6, 1)))
    return {k: [np.concatenate(v) for v in d] for k, d in parts.items()}

def textures():
    from PIL import Image, ImageFilter
    r = np.random.default_rng(7); n = 1024; g = n // 8; v = np.repeat(np.repeat(r.normal(0, 1, (8, 8)), g, 0), g, 1); u = (np.arange(n) % g) / g; X, Y = np.meshgrid(u, u)
    base = 214 + v * 6.0 + (Y - .5) * -9 + (X - .5) * 3; edge = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)) * g      # 판마다 밝기가 조금씩 다르고, 위쪽이 살짝 밝아요
    streak = np.asarray(Image.fromarray((r.random((16, n)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), float) / 255; base += (streak - .5) * 7
    seam = np.clip(1.25 - edge / 2.4, 0, 1); hl = np.clip(1 - np.abs(edge - 5.0) / 1.8, 0, 1); p = base * (1 - .66 * seam) + 10 * hl; pan = np.stack([p * .985, p, p * 1.01], -1)
    m = 1024; f = np.zeros((m, m))
    for k, a in ((8, .42), (16, .26), (40, .18), (120, .12), (400, .08)): q = r.random((k, k)); q = np.pad(q, ((0, 1), (0, 1)), mode="wrap"); f += a * np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((m + m // k, m + m // k), Image.BICUBIC), float)[:m, :m] / 255
    c = 176 + (f - f.mean()) * 46; w = m // 3; yy, xx = np.mgrid[0:m, 0:m]; j = np.minimum(np.minimum(xx % w, w - xx % w), np.minimum(yy % (w // 2), w // 2 - yy % (w // 2))); c *= 1 - .16 * np.clip(1 - j / 2.2, 0, 1)      # 거푸집 이음매
    for cy in range(w // 8, m, w // 4):
        for cx in range(w // 6, m, w // 3): d = np.hypot(xx - cx, yy - cy); c *= 1 - .30 * np.clip(1 - np.abs(d - 3) / 2.4, 0, 1) - .10 * (d < 3)                        # 폼타이 구멍
    con = np.stack([c * 1.0, c * .992, c * .97], -1); out = {}
    for k, a in (("panel", pan), ("concrete", con)): b = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(b, "WEBP", quality=82, method=6); out[k] = b.getvalue()
    return out

def save(path):
    P = build(); T = textures(); bin_ = bytearray(); bv, acc, prim = [], [], []; mats, texs, imgs = [], [], []
    def view(b, tgt=None, st=None): 
        while len(bin_) % 4: bin_.append(0)
        o = len(bin_); bin_.extend(b); bv.append({"buffer": 0, "byteOffset": o, "byteLength": len(b), **({"target": tgt} if tgt else {}), **({"byteStride": st} if st else {})}); return len(bv) - 1
    for k in ("panel", "concrete"): imgs.append({"bufferView": view(T[k]), "mimeType": "image/webp"}); texs.append({"sampler": 0, "extensions": {"EXT_texture_webp": {"source": len(imgs) - 1}}})
    M = dict(panel=((.88, .945, 1.0), .34, .40, 0), concrete=((.88, .93, .985), 0.0, .86, 1), trim=((.52, .54, .56), .35, .42, None), roof=((.42, .45, .48), 0.0, .7, None), dark=((.03, .032, .036), 0.0, .6, None), water=((1, 1, 1), .1, .12, None))
    names = [k for k in M if k in P]; tris = 0
    for k in names:
        pos, nor, uv, col = P[k]; pos = pos - np.array([CX, 0, CZ]); key = np.round(np.c_[pos * 500, nor * 60, uv * 900, col * 60]).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); t = inv.reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; pos, nor, uv, col = pos[first], nor[first], uv[first], col[first]; tris += len(t)
        # 세모의 앞면이 법선 쪽을 보게
        f = np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]]); flip = np.sum(f * nor[t[:, 0]], 1) < 0; t[flip] = t[flip][:, [0, 2, 1]]
        a = {}
        q8 = lambda v, k, t: np.c_[np.round(np.clip(v, -1, 1) * k), np.full(len(v), 0 if t is np.int8 else 255)].astype(t)
        for nm, v, ty, ct in (("POSITION", pos.astype(np.float32), "VEC3", 5126), ("NORMAL", q8(nor, 127, np.int8), "VEC3", 5120), ("TEXCOORD_0", uv.astype(np.float32), "VEC2", 5126), ("COLOR_0", q8(col, 255, np.uint8), "VEC4", 5121)):
            if nm == "TEXCOORD_0" and M[k][3] is None: continue
            acc.append({"bufferView": view(v.tobytes(), 34962, 4 if ct != 5126 else None), "componentType": ct, "count": len(v), "type": ty, **({"normalized": True} if ct != 5126 else {}), **({"min": v.min(0).tolist(), "max": v.max(0).tolist()} if nm == "POSITION" else {})}); a[nm] = len(acc) - 1
        acc.append({"bufferView": view(t.astype(np.uint16).tobytes(), 34963), "componentType": 5123, "count": int(t.size), "type": "SCALAR"}); b, me, ro, tx = M[k]
        mats.append({"name": f"tribowl-{k}", "doubleSided": k in ("dark",), "pbrMetallicRoughness": {"baseColorFactor": [*b, 1], "metallicFactor": me, "roughnessFactor": ro, **({"baseColorTexture": {"index": tx}} if tx is not None else {})}}); prim.append({"attributes": a, "indices": len(acc) - 1, "material": len(mats) - 1})
    js = {"asset": {"version": "2.0", "generator": "make_tribowl.py"}, "extensionsUsed": ["EXT_texture_webp", "KHR_mesh_quantization"], "extensionsRequired": ["EXT_texture_webp", "KHR_mesh_quantization"], "scene": 0, "scenes": [{"nodes": list(range(len(prim)))}], "nodes": [{"mesh": i, "name": f"tribowl-{k}"} for i, k in enumerate(names)], "meshes": [{"primitives": [p]} for p in prim], "materials": mats, "textures": texs, "images": imgs, "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}], "accessors": acc, "bufferViews": bv, "buffers": [{"byteLength": len(bin_)}]}
    j = json.dumps(js, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    while len(bin_) % 4: bin_.append(0)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True); open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(bin_)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_)); print(path, os.path.getsize(path), "tris", tris)

def save_cols(path, cell=2.0):
    """둘레 물건이 그릇을 비켜 서게: 칸마다 [가장 낮은 면, 가장 높은 면] × 10."""
    x0, z0, x1, z1 = RIMP.bounds; x0, z0 = math.floor(x0) - 2, math.floor(z0) - 2; W, H = int((x1 - x0) / cell) + 3, int((z1 - z0) / cell) + 3; b = bytearray()
    for j in range(H):
        for i in range(W):
            X, Z = np.meshgrid(x0 + (i + np.linspace(.05, .95, 5)) * cell, z0 + (j + np.linspace(.05, .95, 5)) * cell); d = rim_dist(X.ravel(), Z.ravel()); k = d > 0
            if not k.any(): b += bytes([255, 0]); continue
            u = under(X.ravel()[k], Z.ravel()[k]); r = roof(X.ravel()[k], Z.ravel()[k]); b += bytes([int(np.clip(u.min() * 10, 0, 254)), int(np.clip(r.max() * 10, 0, 254))])
    json.dump(dict(note="tools/make_tribowl.py --cols 가 만든 표: 센트럴파크 장면 좌표에서 2 m 칸마다 트라이볼의 [가장 낮은 면, 가장 높은 면] 을 0.1 m 단위 16진수 두 자리씩(ff = 비어 있음)", cell=cell, x0=x0, z0=z0, W=W, H=H, hex=b.hex()), open(path, "w")); print(path, W, H)

if __name__ == "__main__":
    save(sys.argv[1] if len(sys.argv) > 1 else "tribowl-code.glb"); save_cols(os.path.join(HERE, "data", "tribowl_cols.json")) if "--cols" in sys.argv else None
