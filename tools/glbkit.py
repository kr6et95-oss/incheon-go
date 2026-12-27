"""코드로 랜드마크 모델을 만들 때 쓰는 작은 도구 모음. (AI 생성 아님)

좌표는 미터, x = 동쪽, y = 위, z = 남쪽입니다. 그래서 지도의 (동, 북) 은 (x, -z) 가 됩니다.
색은 꼭짓점 색(COLOR_0)으로 넣고, 면은 양면으로 그립니다.
"""
import json, os, struct
import numpy as np

class Mesh:
    def __init__(self):
        self.p, self.c, self.i = [], [], []
        self.people = []   # figures.py 가 그린 사람 기록 (게임이 진짜 3D 몸으로 바꿔 그려요 — split_people)

    def __setattr__(self, k, v):
        # 점 목록을 통째로 바꾸면(돌리기·다시 만들기) 사람 기록의 꼭짓점 번호가 맞지 않으니 버려요 (그 사람들은 굽힌 모양 그대로)
        if k in ("p", "c") and "people" in self.__dict__ and self.__dict__.get(k) is not v: self.__dict__["people"] = []
        object.__setattr__(self, k, v)

    def tri(self, a, b, c, col):
        n = len(self.p); self.p += [a, b, c]; self.c += [col] * 3; self.i += [n, n + 1, n + 2]

    def quad(self, a, b, c, d, col):
        self.tri(a, b, c, col); self.tri(a, c, d, col)

    def box(self, center, size, col, yaw=0.0, top=None):
        """center=(x, 바닥 y, z), size=(가로, 높이, 세로), yaw=라디안(위에서 볼 때 반시계)."""
        cx, y0, cz = center; w, h, d = size; co, si = np.cos(yaw), np.sin(yaw)
        def P(u, v, y): return np.array([cx + u * co + v * si, y, cz - u * si + v * co])
        k = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        lo = [P(u, v, y0) for u, v in k]; hi = [P(u, v, y0 + h) for u, v in k]
        for j in range(4):
            self.quad(lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j], col)
        self.quad(*hi, top if top is not None else col); self.quad(*lo, col)

    def prism(self, ring, y0, y1, col, top=None):
        """ring=[(x, z), ...] 볼록한 바닥 모양을 y0~y1 로 세웁니다."""
        n = len(ring); lo = [np.array([x, y0, z]) for x, z in ring]; hi = [np.array([x, y1, z]) for x, z in ring]
        for j in range(n):
            self.quad(lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j], col)
        cx = np.mean(hi, axis=0)
        for j in range(n):
            self.tri(cx, hi[j], hi[(j + 1) % n], top if top is not None else col)

    def cyl(self, center, r0, r1, y0, y1, col, seg=24, top=None, cap=True):
        cx, cz = center; a = np.linspace(0, 2 * np.pi, seg + 1)
        lo = [np.array([cx + r0 * np.cos(t), y0, cz + r0 * np.sin(t)]) for t in a]
        hi = [np.array([cx + r1 * np.cos(t), y1, cz + r1 * np.sin(t)]) for t in a]
        for j in range(seg):
            self.quad(lo[j], lo[j + 1], hi[j + 1], hi[j], col)
            if cap: self.tri(np.array([cx, y1, cz]), hi[j], hi[j + 1], top if top is not None else col)

    def beam(self, a, b, w, h, col):
        """a→b 를 잇는 네모 막대. w=가로 두께, h=세로 두께."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d)
        up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.95 else np.array([1.0, 0, 0])
        s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d)
        k = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        A = [a + s * w / 2 * i + u * h / 2 * j for i, j in k]; B = [b + s * w / 2 * i + u * h / 2 * j for i, j in k]
        for j in range(4):
            self.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], col)
        self.quad(*A, col); self.quad(*B, col)

    def save(self, path, name, compact=True):
        """2026-12-05부터는 save_small(그늘 굽기 포함)로 저장합니다. 예전 방식은 save_raw 를 쓰세요."""
        return save_small(self, path, name)

    def save_raw(self, path, name, compact=True):
        """compact=True: 법선 없이(뷰어가 면마다 평평하게 계산), 색은 1바이트씩, 인덱스 없이 저장해 파일을 절반 이하로 줄입니다."""
        P = np.array(self.p, np.float32); I = np.array(self.i, np.uint32).reshape(-1, 3)
        Cl = np.clip(np.array(self.c, float), 0, 1) ** 2.2  # sRGB → 선형
        if Cl.shape[1] == 3: Cl = np.concatenate([Cl, np.ones((len(Cl), 1))], 1)
        if compact:
            P = P[I.reshape(-1)]; Cl = Cl[I.reshape(-1)]
            Cb = np.round(Cl * 255).astype(np.uint8)
            chunks = [P.tobytes(), Cb.tobytes()]
            offs = np.cumsum([0] + [len(c) for c in chunks])
            attrs = {"POSITION": 0, "COLOR_0": 1}
            accessors = [{"bufferView": 0, "componentType": 5126, "count": len(P), "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()},
                         {"bufferView": 1, "componentType": 5121, "normalized": True, "count": len(P), "type": "VEC4"}]
            prim = {"attributes": attrs, "material": 0}
            views = [{"buffer": 0, "byteOffset": int(offs[j]), "byteLength": len(chunks[j]), "target": 34962} for j in range(2)]
            ntri = len(P) // 3
        else:
            C = Cl.astype(np.float32)
            n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            N = np.repeat(n, 3, axis=0).astype(np.float32)
            chunks = [P.tobytes(), N.tobytes(), C.tobytes(), I.tobytes()]
            offs = np.cumsum([0] + [len(c) for c in chunks])
            accessors = [
                {"bufferView": 0, "componentType": 5126, "count": len(P), "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()},
                {"bufferView": 1, "componentType": 5126, "count": len(N), "type": "VEC3"},
                {"bufferView": 2, "componentType": 5126, "count": len(C), "type": "VEC4"},
                {"bufferView": 3, "componentType": 5125, "count": int(I.size), "type": "SCALAR"}]
            prim = {"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "indices": 3, "material": 0}
            views = [{"buffer": 0, "byteOffset": int(offs[j]), "byteLength": len(chunks[j]), "target": 34963 if j == 3 else 34962} for j in range(4)]
            ntri = len(I)
        js = {
            "asset": {"version": "2.0", "generator": "glbkit.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": name, "mesh": 0}], "meshes": [{"primitives": [prim]}],
            "materials": [{"name": name, "doubleSided": True,
                           "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.0, "roughnessFactor": 0.85}}],
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": int(offs[-1])}],
        }
        jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4); bb = b"".join(chunks); bb += b"\0" * ((4 - len(bb) % 4) % 4)
        js["buffers"][0]["byteLength"] = int(offs[-1])
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)))
            f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
            f.write(struct.pack("<I4s", len(bb), b"BIN\x00")); f.write(bb)
        print(name, "tris", ntri, "bytes", 28 + len(jb) + len(bb), "size", (P.max(0) - P.min(0)).round(1))

def hexcol(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# ── 재질 번호 (2026-12-19) ─────────────────────────────────────────────
# 색만으로는 가릴 수 없는 재질(성당 벽돌·마름모 슬레이트·쌓은 돌 …)에 번호(1~254)를 붙여요. 번호는 색 값의 눈에 안 보이는 작은 자리에 숨겨
# 모형을 합치거나 옮겨도 따라다니고, 저장할 때 꼭짓점 색의 투명도 자리(보통 255)에 적혀요. 그리는 쪽(walk-3d.js)이 그 번호로 무늬를 골라요.
_TAGQ = 4096.0
def tagged(col, tag):
    r, g, b = (min(max(float(x), 0.0), 0.9995) for x in col[:3])
    return [(np.floor(r * _TAGQ) + 0.2 + tag / 256 * 0.6) / _TAGQ, (np.floor(g * _TAGQ) + 0.5) / _TAGQ, (np.floor(b * _TAGQ) + 0.5) / _TAGQ]


def tags_of(C):
    """색 (…,3) → 재질 번호 (…), 번호가 없으면 255."""
    C = np.asarray(C, float); f = C * _TAGQ; f = f - np.floor(f)
    t = np.round((f[..., 0] - 0.2) / 0.6 * 256)
    ok = (np.abs(f[..., 1] - 0.5) < 1e-5) & (np.abs(f[..., 2] - 0.5) < 1e-5) & (t >= 1) & (t <= 254) & (np.abs((f[..., 0] - 0.2) / 0.6 * 256 - t) < 1e-3)
    return np.where(ok, t, 255).astype(np.uint8)


# ── 자연스러운 바닥·나무·길을 위한 도우미 (2026-12-03 추가) ─────────────────
def mix(a, b, t):
    t = float(np.clip(t, 0, 1)); return [a[i] * (1 - t) + b[i] * t for i in range(3)]

def ground(m, rfun, col_in, col_out, rings=6, seg=48, y=0.0, hfun=None, colfun=None, drop=0.6):
    """가장자리가 들쭉날쭉한 둥근 땅. rfun(theta) = 가장자리 반지름. 가장자리는 drop 만큼 낮아지며 끝납니다.
    hfun(x, z) 로 높이를, colfun(x, z, t) 로 색을 바꿀 수 있습니다 (t = 가운데 0 → 가장자리 1)."""
    if map_foliage(): return _map_ground(m, rfun, col_in, col_out, rings, seg, y, hfun, colfun)
    th = np.linspace(0, 2 * np.pi, seg + 1)
    rs = np.linspace(0, 1, rings + 1) ** 0.8
    def P(i, j):
        r = rfun(th[j]) * rs[i]; x, z = r * np.cos(th[j]), r * np.sin(th[j])
        yy = y + (hfun(x, z) if hfun else 0) - (drop * max(0, (rs[i] - 0.85) / 0.15) if i == rings else 0)
        return np.array([x, yy, z])
    for i in range(rings):
        for j in range(seg):
            a, b, c, d = P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)
            cx, cz = (a[0] + c[0]) / 2, (a[2] + c[2]) / 2; t = (rs[i] + rs[i + 1]) / 2
            col = colfun(cx, cz, t) if colfun else mix(col_in, col_out, t ** 2)
            if i == 0: m.tri(a, c, d, col)
            else: m.quad(a, b, c, d, col)

def fade_col(col, keep):
    """지도 위 땅의 가장자리 색: keep 1 = 다 보임 → 0 = 다 흩어짐. landmarks-3d.js 가 재질 번호(221~251)를 읽어 풀숲처럼 흩어지게 해요."""
    return tagged(col, int(round(221 + 30 * float(np.clip(keep, 0, 1))))) if keep < 0.995 else col


def _map_ground(m, rfun, col_in, col_out, rings, seg, y, hfun, colfun, reach=0.24, skirt=5):
    """지도용 땅(FOLIAGE=2): 색을 꼭짓점마다 부드럽게 섞고, 바깥으로 한 겹 더 뻗어 지도 높이까지 내려가며 흩어져요."""
    n = max(rings * 2, 14); sg = seg * 2; th = np.linspace(0, 2 * np.pi, sg + 1); rs = list(np.linspace(0, 1, n + 1) ** 0.85) + [1 + reach * (k + 1) / skirt for k in range(skirt)]
    def P(i, j):
        t = rs[i]; R = rfun(th[j % sg]); x, z = R * t * np.cos(th[j % sg]), R * t * np.sin(th[j % sg]); k = min(1.0, max(0.0, (t - 1) / reach)); u = min(t, 1.0); hx, hz = R * u * np.cos(th[j % sg]), R * u * np.sin(th[j % sg])
        h = (hfun(hx, hz) if hfun else 0) * (1 - k * k * (3 - 2 * k)); c = colfun(hx, hz, u * 0.8) if colfun else mix(col_in, col_out, u * u * 0.8); return np.array([x, y + h + 0.05 * k, z]), c
    G = [[P(i, j) for j in range(sg + 1)] for i in range(len(rs))]
    for i in range(len(rs) - 1):
        keep = 1.0 if i < n else 1 - ((rs[i] + rs[i + 1]) / 2 - 1) / reach
        for j in range(sg):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]; b = len(m.p); m.p += [v[0] for v in q]; m.c += [fade_col(v[1], keep) for v in q]; m.i += [b, b + 2, b + 3] if i == 0 else [b, b + 1, b + 2, b, b + 2, b + 3]


class _Ghost:
    """모양은 버리고 꼭대기 높이만 재는 가짜 모형(나무 난수를 똑같이 쓰려고)."""
    def __init__(self): self.p = _Top(self); self.c = []; self.i = []; self.top = -1e9; self.people = []
    def see(self, *pts):
        for q in pts: self.top = max(self.top, float(q[1]))
    def tri(self, a, b, c, col): self.see(a, b, c)
    def quad(self, a, b, c, d, col): self.see(a, b, c, d)
    def cyl(self, center, r0, r1, y0, y1, col, **k): self.top = max(self.top, float(y1))
    def beam(self, a, b, w, h, col): self.see(a, b)
    def box(self, center, size, col, **k): self.top = max(self.top, float(center[1] + size[1] / 2))
class _Top(list):
    def __init__(self, g): super().__init__(); self.g = g
    def append(self, q): super().append(q); self.g.top = max(self.g.top, float(q[1]))
    def extend(self, qs):
        for q in qs: self.append(q)
    def __iadd__(self, qs): self.extend(qs); return self


def _foliage(col):
    """잎 색인가: 풀빛(노랑연두~청록) 또는 연분홍 벚꽃. 살색·주황(감)·빨강(조각)·갈색(자루)은 아니에요."""
    import colorsys
    h, l, sv = colorsys.rgb_to_hls(*[float(v) for v in col[:3]]); h *= 360
    return sv > 0.12 and (55 <= h <= 175 or (300 <= h <= 350 and l > 0.62))


def blob(m, x, y, z, r, col, seg=7, leafy=None):
    """둥근 덩이 (나뭇잎 덩어리, 덤불, 등 갓, 바위).
    2026-12-12: 잎·덤불(풀빛·벚꽃빛, 또는 leafy=True)은 울퉁불퉁 매끈한 잎 덩이로, 아주 밝은 덩이(등 갓)는 매끈한 공으로,
    나머지(바위·사람 머리·자루·감·조각)는 예전처럼 각진 다면체로 그려요."""
    c = np.asarray(col, float)
    leafy = _foliage(c) if leafy is None else leafy
    if leafy or c.min() > 0.78:
        sd = int(abs(np.sin(x * 12.9898 + y * 4.1414 + z * 78.233)) * 1e9)
        leaf_clump(m, (x, y + r * 0.05, z), (r * 1.0, r * 0.92, r * 1.0), (sd % 628) / 100, mix(col, [1, 1, 1], 0.07 if leafy else 0.0),
                   under=shade_(col, 0.3 if leafy else 0.12), seed=sd, n=max(9, int(1.5 * seg)), k=6, lump=1.0 if leafy else 0.0)
        return
    ys = [-1, -0.55, 0.15, 0.75, 1]; rs = [0, 0.82, 1, 0.66, 0]
    for k in range(4):
        m.cyl((x, z), r * rs[k] + 1e-3, r * rs[k + 1] + 1e-3, y + r * ys[k], y + r * ys[k + 1], col, seg=seg, cap=False)

TREE_COLS = {"round": ["#3f8a42", "#5ea64c", "#7cbf5a"], "dark": ["#2f6a3a", "#3f7e45", "#4f8f4a"],
             "cherry": ["#f2b5c8", "#e898b2", "#f6c6d4"], "autumn": ["#d9822b", "#e0a33a", "#c0562f"]}
def _trunk(m, a, b, r0, r1, col, n=9):
    """둥근 나무줄기: a(밑) → b(위)로 가늘어지는 원기둥. 아래는 살짝 어두운 색."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; L = np.linalg.norm(t); t /= L
    up = np.array([1.0, 0, 0]) if abs(t[1]) > 0.9 else np.array([0, 1.0, 0])
    u = np.cross(t, up); u /= np.linalg.norm(u); v = np.cross(t, u)
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = [a + t * L * s_ + (r0 + (r1 - r0) * s_) * (np.cos(ph)[:, None] * u + np.sin(ph)[:, None] * v) for s_ in (0.0, 0.5, 1.0)]
    cols = [shade_(col, 0.18), col, mix(col, [1, 1, 1], 0.05)]
    for q in range(2):
        A, B = rings[q], rings[q + 1]
        for j in range(n):
            j2 = (j + 1) % n; m.quad(A[j], B[j], B[j2], A[j2], cols[q])



def leaf_clump(m, c, rad, yaw, col, under=None, seed=0, n=14, k=8, lump=1.0, top=None):
    """나무 잎 덩이 (2026-12-12): 울퉁불퉁한 둥근 덩이. 위는 햇빛 받은 밝은 색 → 아래는 그늘색으로 점마다 부드럽게 바뀌어요.
    rad = (앞뒤, 위아래, 옆) 반지름. 같은 seed 면 같은 모양. 법선을 부드럽게 넣으면(glbkit CREASE) 매끈한 잎 뭉치가 돼요."""
    if map_foliage() and lump > 0 and max(rad) > 0.34: clump_mark(m, c, rad, yaw, col); return
    g = np.random.default_rng(int(seed) & 0x7FFFFFFF)
    D = g.normal(size=(11, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); A = g.uniform(0.08, 0.2, 11) * lump   # 잎 뭉치가 여럿 모인 듯 울퉁불퉁
    ph0 = g.uniform(0, 2 * np.pi); f1, f2 = g.uniform(0, 2 * np.pi, 2)
    under = shade_(col, 0.3) if under is None else under
    top = mix(col, np.ones(3), 0.12) if top is None else top
    cy, sy = np.cos(yaw), np.sin(yaw)
    base = len(m.p)
    def vert(d):
        b = 1.0 + (A * np.maximum(D @ d, 0.0) ** 3).sum() - 0.5 * A.mean() + 0.035 * lump * np.sin(5 * np.arctan2(d[2], d[0]) + f1) * np.cos(4 * np.arcsin(np.clip(d[1], -1, 1)) + f2)
        u, h, v = d[0] * rad[0] * b, d[1] * rad[1] * b, d[2] * rad[2] * b
        m.p.append(np.array([c[0] + u * cy + v * sy, c[1] + h, c[2] - u * sy + v * cy]))
        t = np.clip((d[1] + 0.55) / 1.3, 0, 1); t = t * t * (3 - 2 * t)
        cc = np.asarray(mix(under, top, t), float) * (1 + g.uniform(-0.035, 0.035)); m.c.append(tuple(np.clip(cc, 0, 1)))
    vert(np.array([0.0, -1.0, 0.0]))
    lat = np.linspace(-np.pi / 2, np.pi / 2, k)[1:-1]
    for row, q in enumerate(lat):
        for j in range(n):
            ph = ph0 + 2 * np.pi * j / n + (0.5 * 2 * np.pi / n if (row % 2) else 0)
            vert(np.array([np.cos(q) * np.cos(ph), np.sin(q), np.cos(q) * np.sin(ph)]))
    vert(np.array([0.0, 1.0, 0.0]))
    R = len(lat); bot, tp = base, base + 1 + R * n; i_start = len(m.i)
    ring = lambda r, j: base + 1 + r * n + (j % n)
    for j in range(n): m.i += [bot, ring(0, j + 1), ring(0, j)]
    for r in range(R - 1):
        off = 1 if (r % 2) else 0                                           # 엇갈린 고리: 삼각형이 고르게
        for j in range(n):
            a, b2 = ring(r, j), ring(r, j + 1); c2, d2 = ring(r + 1, j + off), ring(r + 1, j + 1 + off)
            m.i += [a, b2, c2, b2, d2, c2]   # 반 칸 앞선 윗줄과 짧은 대각선으로 이어 접힘을 막아요
    for j in range(n): m.i += [tp, ring(R - 1, j), ring(R - 1, j + 1)]
    for q in range(i_start, len(m.i), 3): m.i[q + 1], m.i[q + 2] = m.i[q + 2], m.i[q + 1]   # 바깥을 보게 감아요


def shade_(c, k): return mix(c, np.zeros(3), k)


# ── 진짜 잎이 달린 나무(walk-foliage.js) 자리 표시 (2026-12-22) ──────────────────
# 환경 변수 FOLIAGE=1 이면 나무 모양 대신 특별한 색의 작은 세모(발치·꼭대기)와 가는 줄기 기둥(걸을 때 부딪히는 곳)만 심어요.
# 세모는 모형을 옮기거나 돌려도 따라다니고, 저장할 때 뽑아 장면 설명(extras.foliage)에 [x, y, z, 키, 종류] 로 적어요.
FOL_KINDS = ["zelkova", "pine", "cherry", "blossom", "maple", "redmaple", "ginkgo", "plane", "bonsai", "ginkgot", "oldpine", "willow"]
_FR, _FG = 0.98765432, 0.12345678
FOLIAGE = {"trees": [], "bushes": [], "clumps": []}
def clump_mark(m, c, rad, yaw, col):
    """잎 덩이 자리 표시: 가운데·위 끝·옆 끝. 앞의 두 점은 표시 색, 셋째 점은 잎 색."""
    x, y, z = (float(v) for v in c); k = len(m.p); w = (float(rad[0]) + float(rad[2])) / 2
    m.p += [np.array([x, y, z]), np.array([x, y + float(rad[1]), z]), np.array([x + w * np.cos(yaw), y, z - w * np.sin(yaw)])]
    m.c += [[_FR, _FG, 0.93], [_FR, _FG, 0.93], [float(v) for v in col[:3]]]; m.i += [k, k + 1, k + 2]


# FOLIAGE=2 (지도에 세우는 랜드마크): 나무 자리에 더해, 잎 덩이(leaf_clump)도 자리·크기·색만 적어 두고 그리는 쪽(landmarks-3d.js)이 진짜 잎 뭉치를 세워요.
def foliage_on(): return os.environ.get("FOLIAGE") in ("1", "2")
def map_foliage(): return os.environ.get("FOLIAGE") == "2"


def tree_mark(m, x, y, z, h, kind, post=False):                       # 줄기 기둥은 세우지 않아요(먼 나무가 사라지면 기둥만 말뚝처럼 남아요, post 는 옛 호출을 위해 남긴 이름): 부딪히는 자리는 walk-3d.js 가 나무 목록으로 막아요
    col = [_FR, _FG, 0.25 + FOL_KINDS.index(kind) / 100]
    m.tri((x, y, z), (x, y + h, z), (x + 0.013, y, z), col)


def bush_mark(m, x, y, z, r, kind="shrub", ratio=0.85):
    col = [_FR, _FG, 0.65 + ["azalea", "shrub", "hedge", "grass", "bed", "planter", "reed", "juniper"].index(kind) / 100]
    m.tri((x, y, z), (x, y + r * ratio, z), (x + r, y, z), col)


def take_foliage(mesh):
    """나무·덤불 표시를 뽑아 FOLIAGE 에 모으고, 표시를 뺀 모형을 돌려줘요."""
    if not len(mesh.i): return mesh
    C = np.asarray([c[:3] for c in mesh.c], float); hit = (np.abs(C[:, 0] - _FR) < 1e-7) & (np.abs(C[:, 1] - _FG) < 1e-7)
    if not hit.any(): return mesh
    I = np.asarray(mesh.i, np.int64).reshape(-1, 3); mine = hit[I].all(1); P = mesh.p
    leaf = hit[I[:, 0]] & hit[I[:, 1]] & ~hit[I[:, 2]] & (np.abs(C[I[:, 0], 2] - 0.93) < 1e-6)
    for a, b, c in I[leaf]:
        p, q, r = (np.asarray(P[k], float) for k in (a, b, c))
        FOLIAGE["clumps"].append([round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2), round(float(np.linalg.norm(r - p)), 2), round(float(np.linalg.norm(q - p)), 2), _hex(C[c])])
    for a, b, c in I[mine]:
        p, q, r = (np.asarray(P[k], float) for k in (a, b, c)); k = C[a, 2]; h = float(np.linalg.norm(q - p))
        if k < 0.6: FOLIAGE["trees"].append([round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2), round(h, 2), int(round((k - 0.25) * 100))])
        else:
            w = float(np.linalg.norm(r - p)); FOLIAGE["bushes"].append([round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2), round(w, 2), round(h / max(w, 1e-6), 2), int(round((k - 0.65) * 100))])
    out = Mesh(); out.p, out.c = mesh.p, mesh.c; out.i = I[~(mine | leaf)].ravel().tolist()
    if getattr(mesh, "people", None): out.people = mesh.people
    return out


def _with_foliage(extras):
    if not any(FOLIAGE.values()): return extras
    ex = dict(extras or {}); ex["foliage"] = {k: list(v) for k, v in FOLIAGE.items() if v}; print("foliage", {k: len(v) for k, v in FOLIAGE.items() if v})
    for v in FOLIAGE.values(): v.clear()
    return ex


def tree(m, x, z, rng, kind="round", h=None, y0=0.0, trunk="#6b4f37"):
    """둥근 나무(round/dark/cherry/autumn) 또는 소나무(pine)."""
    if foliage_on() and m.__class__.__name__ != "_Ghost":
        g = _Ghost(); tree(g, x, z, rng, kind, h, y0, trunk); hh = g.top - y0                        # 난수를 똑같이 써서 다른 물건 자리가 바뀌지 않게
        tree_mark(m, x, y0, z, float(np.clip(hh * 1.08, 4.0, 13.0)), {"pine": "pine", "korpine": "oldpine", "cherry": "blossom", "autumn": "maple", "dark": "plane"}.get(kind, "zelkova")); return
    h = h or rng.uniform(5.5, 8)
    if kind == "pine":
        _trunk(m, (x, y0 - 0.1, z), (x, y0 + h * 0.45, z), 0.24, 0.14, hexcol("#7a5638"))
        cols = [hexcol("#2f6a3a"), hexcol("#3d7a45")]
        for k, (yy, rr) in enumerate([(0.28, 2.3), (0.48, 1.8), (0.66, 1.25), (0.82, 0.7)]):   # 층층 원뿔: 아래 테두리는 그늘색으로 살짝 처지게
            m.cyl((x, z), rr, rr * 0.92, y0 + h * yy - 0.22, y0 + h * yy, shade_(cols[k % 2], 0.3), seg=14, cap=False)
            m.cyl((x, z), rr, 0.05, y0 + h * yy, y0 + h * yy + 2.0, cols[k % 2], seg=14)
        return
    if kind == "korpine":                                                 # 굽은 우리 소나무: 붉은 줄기 + 납작한 잎 덩이
        lx, lz = rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2)
        m.beam((x, y0, z), (x + lx * 0.5, y0 + h * 0.45, z + lz * 0.5), 0.45, 0.45, hexcol("#8b4a2f"))
        m.beam((x + lx * 0.5, y0 + h * 0.45, z + lz * 0.5), (x + lx, y0 + h * 0.8, z + lz), 0.35, 0.35, hexcol("#8b4a2f"))
        for k, (dx, dy, dz, r) in enumerate([(lx, 0.82, lz, 1.9), (lx * 0.3 + 1.2, 0.62, lz * 0.3, 1.4), (lx * 0.3 - 1.1, 0.68, lz * 0.3 - 0.4, 1.3)]):
            m.cyl((x + dx, z + dz), r, r * 0.8, y0 + h * dy, y0 + h * dy + 0.9, hexcol(["#2f6a3a", "#3d7a45", "#356f3e"][k]), seg=8)
        return
    tx, tz = x + rng.uniform(-0.3, 0.3), z + rng.uniform(-0.3, 0.3)
    tc = hexcol(trunk); sd = int(abs(np.sin(x * 12.9898 + z * 78.233)) * 1e9)
    _trunk(m, (x, y0 - 0.1, z), (tx, y0 + h * 0.62, tz), 0.24, 0.13, tc)
    cols = [hexcol(c) for c in TREE_COLS[kind]]; r = rng.uniform(1.8, 2.5)
    cy0 = y0 + h * 0.72
    leaf_clump(m, (x, cy0, z), (r, r * 0.86, r), sd % 7, mix(cols[0], [1, 1, 1], 0.06), under=shade_(cols[0], 0.32), seed=sd)
    for k in range(2):
        a = rng.uniform(0, 2 * np.pi); yy = cy0 + rng.uniform(-0.2, 0.6)
        leaf_clump(m, (x + np.cos(a) * r * 0.6, yy, z + np.sin(a) * r * 0.6), (r * 0.7, r * 0.62, r * 0.7), a, mix(cols[k + 1], [1, 1, 1], 0.06),
                   under=shade_(cols[k + 1], 0.32), seed=sd + 17 * (k + 1))

def ribbon(m, pts, w, y, col, col2=None, hfun=None):
    """점들을 잇는 폭 w 의 띠 (길, 물길). hfun(x, z) 를 주면 땅 높이를 따라갑니다."""
    P = np.array(pts, float); D = P[1:] - P[:-1]; D = D / np.maximum(np.linalg.norm(D, axis=1), 1e-6)[:, None]; N = np.stack([-D[:, 1], D[:, 0]], 1); E = []
    for k in range(len(P)):                          # 마디마다 폭 방향을 하나로: 굽이에서 칸 사이가 벌어지지 않고, 양 가장자리는 저마다 제 땅 높이를 따라요
        n = N[min(k, len(N) - 1)] + N[max(k - 1, 0)]; l = np.linalg.norm(n); n = N[min(k, len(N) - 1)] if l < .3 else n / l; n = n * min(1.6, 1 / max(.3, float(n @ N[min(k, len(N) - 1)]))) * w / 2; E.append((P[k] - n, P[k] + n))
    h = lambda q: y + (hfun(*q) if hfun else 0); V_ = lambda q: np.array([q[0], h(q), q[1]])
    for k in range(len(P) - 1):
        Q = [V_(E[k][0]), V_(E[k + 1][0]), V_(E[k + 1][1]), V_(E[k][1])]
        if col2 is None: m.quad(*Q, col); continue
        i0 = len(m.p); m.p += Q                     # col2 가 있으면 칸마다 번갈지 않고 꼭짓점마다 부드럽게 섞어요
        m.c += [mix(col, col2, _soft(q[0], q[2], 2.5)) for q in Q]; m.i += [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3]

def _soft(x, z, scale=1.0):
    """0~1 사이로 천천히 바뀌는 얼룩 (바둑판 대신 쓰는 부드러운 색 변화)."""
    x, z = x / scale, z / scale
    n = (0.5 + 0.22 * np.sin(x * 0.13 + z * 0.09) + 0.14 * np.sin(x * 0.29 - z * 0.23 + 1.3)
         + 0.09 * np.sin(x * 0.61 + z * 0.53 + 2.1) + 0.06 * np.sin(x * 1.37 - z * 1.19 + 0.4))
    return float(np.clip(n, 0, 1))

def smooth_path(pts, n=40):
    """꺾인 점들을 부드러운 곡선 점들로 (Catmull-Rom)."""
    P = np.array(pts, float); P = np.vstack([P[0], P, P[-1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // (len(P) - 3)), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return out


# ── 작은 GLB 로 저장 (2026-12-05 추가) ───────────────────────────────────
_T0 = __import__("time").time()
CREASE_DEG = float(os.environ.get("GLB_CREASE", 40))   # 이 각도보다 덜 꺾인 이웃 면끼리는 부드럽게 이어 칠해요 (0 이면 예전처럼 면마다 평평하게)


def corner_normals(T, crease=None):
    """삼각형 모서리마다 법선 (n,3,3). 같은 자리를 나눠 쓰는 이웃 면 가운데 crease 도보다 덜 꺾인 면들의 법선을 (넓이만큼) 모아 평균 내요.
    둥근 몸통·잎 덩이·언덕은 매끈하게, 상자 모서리·지붕 꺾임·계단은 각지게 남아요."""
    crease = CREASE_DEG if crease is None else crease
    T = np.asarray(T, float); n = len(T)
    cr = np.broadcast_to(np.asarray(crease, float), (n,))                     # 삼각형마다 다른 꺾임 각도도 돼요(두 면 가운데 작은 쪽을 써요)
    crease = float(cr.max()) if n else 0.0
    fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])                     # 길이 = 넓이 × 2
    ln = np.linalg.norm(fn, axis=1); fh = fn / np.maximum(ln, 1e-12)[:, None]
    deg = ln < 1e-9; fh[deg] = (0.0, 1.0, 0.0)                                   # 넓이 없는 삼각형: 이웃을 잇는 다리가 되지 않게 (아래 M)
    if crease <= 0 or n == 0: return np.repeat(fh[:, None, :], 3, 1)
    cth = np.cos(np.radians(crease)); cthf = np.cos(np.radians(cr))
    V = T.reshape(-1, 3); lo = V.min(0); q = np.round((V - lo) / 2e-4).astype(np.int64)
    _, gid = np.unique(q, axis=0, return_inverse=True); gid = gid.reshape(-1)
    face = np.repeat(np.arange(n), 3)
    order = np.argsort(gid, kind="stable"); gs = gid[order]
    starts = np.flatnonzero(np.r_[True, gs[1:] != gs[:-1]]); sizes = np.diff(np.r_[starts, len(gs)])
    out = np.repeat(fh, 3, 0).copy()
    for sz in np.unique(sizes):
        if sz == 1: continue
        st = starts[sizes == sz]; idx = order[st[:, None] + np.arange(sz)[None, :]]      # (G, sz) 모서리 번호
        for c0 in range(0, len(idx), max(1, 4_000_000 // (sz * sz))):
            I = idx[c0:c0 + max(1, 4_000_000 // (sz * sz))]
            F = face[I]; Nh = fh[F]; Nw = fn[F]                                          # (g, sz, 3)
            Cf = cthf[F]; M = (np.einsum("gik,gjk->gij", Nh, Nh) > np.maximum(Cf[:, :, None], Cf[:, None, :])).astype(np.float32)   # 이웃 면이 덜 꺾였으면 1
            D = deg[F]; M[D[:, :, None] | D[:, None, :]] = 0; M[:, np.arange(sz), np.arange(sz)] = 1
            for _ in range(int(np.ceil(np.log2(max(sz, 2))))):                            # 덜 꺾인 면끼리 이어진 무리 전체를 한 묶음으로 (한 점에 법선 하나)
                M = (np.einsum("gij,gjk->gik", M, M) > 0).astype(np.float32)
            S = np.einsum("gij,gjk->gik", M, Nw)
            L = np.linalg.norm(S, axis=2, keepdims=True)
            out[I] = np.where(L > 1e-12, S / np.maximum(L, 1e-12), Nh)
    return out.reshape(n, 3, 3)


SOFT_DEG = 75.0   # 색이 꼭짓점마다 다른 면(잎 덩이·줄기·땅처럼 결이 있는 것)은 이만큼 꺾여도 매끈하게


def mesh_corner_normals(P, I, C):
    """모형(점·삼각형·색)의 모서리 법선. 한 삼각형 안에서 색이 꼭짓점마다 다르면(잎·나무줄기·언덕) SOFT_DEG, 한 색 면(상자·지붕)은 CREASE_DEG."""
    I = np.asarray(I, np.int64).reshape(-1, 3); T = np.asarray(P, float)[I]
    Cc = np.asarray(C, float)[I][..., :3]
    soft = np.ptp(Cc, axis=1).max(1) > 1e-3
    return corner_normals(T, np.where(soft, SOFT_DEG, CREASE_DEG))


def _pack(mesh, name):
    """GLB_PACK_CACHE=폴더 이면 같은 모양(점·색·삼각형이 같음)의 손질 결과를 파일로 남겨 다음에 다시 써요.
    GLB_PACK_BUDGET=초 이면 그 시간을 넘긴 뒤 새로 손질해야 할 때 멈춰요(나머지는 다음 실행에서) — 시간 제한이 있는 곳에서 큰 모형을 여러 번에 나눠 만들 때."""
    cache = os.environ.get("GLB_PACK_CACHE")
    if cache:
        import hashlib, pickle, time
        h = hashlib.md5(); h.update(np.asarray(mesh.p, np.float64).tobytes()); h.update(np.asarray(mesh.c, np.float64).tobytes()); h.update(np.asarray(mesh.i, np.int64).tobytes())
        from bake import BAKE_VERSION
        h.update(os.environ.get("GLB_BAKE_LMAX", "").encode()); h.update(BAKE_VERSION.encode()); h.update(f"n3{CREASE_DEG}s{SOFT_DEG}".encode())
        if getattr(mesh, "cn", None) is not None: h.update(np.asarray(mesh.cn, np.float32).tobytes())
        fn = os.path.join(cache, h.hexdigest() + ".pkl")
        if os.path.exists(fn):
            with open(fn, "rb") as f: return pickle.load(f)
        bud = float(os.environ.get("GLB_PACK_BUDGET", 0) or 0)
        if bud and time.time() - _T0 > bud: raise SystemExit(f"PACK_BUDGET {name}")
        out = _pack_now(mesh, name); os.makedirs(cache, exist_ok=True)
        with open(fn, "wb") as f: pickle.dump(out, f)
        return out
    return _pack_now(mesh, name)


def _pack_now(mesh, name):
    """bake.py 로 손질한 뒤 같은 자리·같은 색·같은 법선 꼭짓점을 묶고 위치를 16비트 정수로 줄입니다.
    돌려주는 값: (위치 int16 (n,3), 색 uint8 (n,4), 삼각형 묶음 [보통, 유리], 재질 번호, 가운데, 눈금, 크기, 법선 int8 (n,4) 또는 None)."""
    from bake import bake
    N0 = None
    if CREASE_DEG > 0:      # 법선은 굽기(잘게 나누기) 전의 삼각형으로 구해 나눈 점까지 이어 받아요. 칸으로 나눈 모형은 전체에서 구한 값(mesh.cn)을 써서 칸 경계에 줄이 안 생겨요
        N0 = getattr(mesh, "cn", None)
        if N0 is None: N0 = mesh_corner_normals(mesh.p, mesh.i, mesh.c)
    tg = {}; kw = {"N": N0} if N0 is not None else {}
    if (tags_of(mesh.c) != 255).any(): kw["tags_out"] = tg                      # 재질 번호가 있는 모형만
    res = bake(mesh.p, mesh.i, mesh.c, name, **kw)
    T, C, gl = res[:3]; NT = res[3] if len(res) > 3 else None
    P = T.reshape(-1, 3); I = np.arange(len(P), dtype=np.int64)
    Cl = np.clip(C.reshape(-1, 3), 0, 1) ** 2.2
    Cb = np.concatenate([np.round(Cl * 255).astype(np.uint8), np.repeat(tg["tags"], 3).reshape(-1, 1) if tg else np.full((len(Cl), 1), 255, np.uint8)], 1)      # 넷째 자리 = 재질 번호(없으면 255)
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; step = max((hi - lo).max() / 2, 1e-6) / 32767
    Q = np.round((P - c) / step).astype(np.int16)
    cols = [Q.view(np.uint16).astype(np.uint64)[:, :1] << np.uint64(48) | Q.view(np.uint16).astype(np.uint64)[:, 1:2] << np.uint64(32)
            | Q.view(np.uint16).astype(np.uint64)[:, 2:3] << np.uint64(16), Cb.view(np.uint32).astype(np.uint64)]
    Nb = None
    if NT is not None:
        Nn = NT.reshape(-1, 3); Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
        Nb = np.concatenate([np.round(Nn * 127).astype(np.int8), np.zeros((len(P), 1), np.int8)], 1)
        cols.append(Nb.view(np.uint32).astype(np.uint64))
    key = np.concatenate(cols, 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1); Qu, Cu = Q[first], Cb[first]; idx = inv[I]
    tri = idx.reshape(-1, 3); Qt = Qu[tri]                                       # 16비트로 줄였더니 두 점이 겹친 삼각형(법선만 달라도)은 버려요
    ok = ~((Qt[:, 0] == Qt[:, 1]).all(1) | (Qt[:, 1] == Qt[:, 2]).all(1) | (Qt[:, 0] == Qt[:, 2]).all(1))
    tri, gl = tri[ok], gl[ok]
    groups = [g for g in (tri[~gl], tri[gl]) if len(g)]
    mats = [0, 1] if len(groups) == 2 else ([1] if gl.all() else [0])
    return Qu, Cu, groups, mats, c, step, hi - lo, (Nb[first] if Nb is not None else None)


def _write_packed(path, name, packs, nodes, scene_nodes, extras=None):
    """packs: _pack 결과 목록(메시 하나씩). nodes: glTF 노드 목록(메시 번호는 packs 순서)."""
    chunks, views, accessors, meshes = [], [], [], []
    def add_view(b, stride=None, target=34962):
        off = sum(len(x) for x in chunks); b += bytes((4 - len(b) % 4) % 4); chunks.append(b)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": target}
        if stride: v["byteStride"] = stride
        views.append(v); return len(views) - 1
    for pk in packs:
        Qu, Cu, groups, mats, c, step, size = pk[:7]; Nu = pk[7] if len(pk) > 7 else None
        nv = len(Qu); itype, ict = (np.uint16, 5123) if nv < 65536 else (np.uint32, 5125)
        Pb = np.concatenate([Qu, np.zeros((nv, 1), np.int16)], 1).tobytes()           # 꼭짓점마다 8바이트 (4바이트 맞춤)
        accessors.append({"bufferView": add_view(Pb, 8), "componentType": 5122, "count": nv, "type": "VEC3", "min": Qu.min(0).tolist(), "max": Qu.max(0).tolist()})
        accessors.append({"bufferView": add_view(Cu.tobytes(), 4), "componentType": 5121, "normalized": True, "count": nv, "type": "VEC4"})
        pa, ca = len(accessors) - 2, len(accessors) - 1; prims = []
        attrs = {"POSITION": pa, "COLOR_0": ca}
        if Nu is not None:                                                          # 법선: 1바이트씩 (KHR_mesh_quantization), 4바이트 맞춤
            accessors.append({"bufferView": add_view(np.ascontiguousarray(Nu, np.int8).tobytes(), 4), "componentType": 5120, "normalized": True, "count": nv, "type": "VEC3"})
            attrs["NORMAL"] = len(accessors) - 1
        for an, arr in (pk[8].items() if len(pk) > 8 else ()):                       # 둘레 동네(townkit)의 벽 칸 자료: _FAC int16 넷, _FAS uint8 넷
            arr = np.ascontiguousarray(arr); accessors.append({"bufferView": add_view(arr.tobytes(), arr.shape[1] * arr.itemsize), "componentType": 5122 if arr.dtype == np.int16 else 5121, "count": nv, "type": "VEC4"}); attrs[an] = len(accessors) - 1
        for k, g in enumerate(groups):
            # 인덱스 길이를 실제 바이트로 적어야 해서 채우기 전 길이를 따로 둡니다.
            b = g.astype(itype).tobytes(); vi = add_view(b, None, 34963); views[vi]["byteLength"] = len(b)
            accessors.append({"bufferView": vi, "componentType": ict, "count": int(g.size), "type": "SCALAR"})
            prims.append({"attributes": dict(attrs), "indices": len(accessors) - 1, "material": mats[k]})
        meshes.append({"primitives": prims})
    bb = b"".join(chunks)
    js = {
        "asset": {"version": "2.0", "generator": "glbkit.py save_small + bake.py"}, "scene": 0, "scenes": [{"nodes": scene_nodes}],
        "extensionsUsed": ["KHR_mesh_quantization"], "extensionsRequired": ["KHR_mesh_quantization"],
        "nodes": nodes, "meshes": meshes,
        "materials": [{"name": name, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.0, "roughnessFactor": 0.85}},
                      {"name": name + " glass", "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.15, "roughnessFactor": 0.18}}] + ([{"name": name + " facade", "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.0, "roughnessFactor": 0.85}}] if any(len(pk) > 8 for pk in packs) else []),
        "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(bb)}],
    }
    if extras: js["scenes"][0]["extras"] = extras
    jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)))
        f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
        f.write(struct.pack("<I4s", len(bb), b"BIN" + bytes(1))); f.write(bb)
    if os.environ.get("GLB_MESHOPT", "1") != "0":                                  # meshopt 압축 (tools/meshopt_enc.py)
        from meshopt_enc import compress_file
        compress_file(path)


def save_small(mesh, path, name):
    """저장 전에 tools/bake.py 로 손질(큰 면 나누기·그늘 굽기·유리 나누기)한 뒤,
    같은 자리·같은 색 꼭짓점을 하나로 묶고(인덱스), 위치를 16비트 정수로 줄여(KHR_mesh_quantization) 저장하고, meshopt 방식으로 압축합니다.
    법선은 넣지 않아 뷰어가 면마다 평평하게 칠합니다. 재질은 두 가지: 0 = 보통(무광), 1 = 유리·물(반짝임)."""
    mesh, pm, tk, marks = split_people(take_foliage(mesh))
    pk = _pack(mesh, name); Qu, Cu, groups, mats, c, step, size = pk[:7]
    print(name, "tris", sum(len(g) for g in groups), "verts", len(Qu), "size", size.round(1))
    packs, nodes = [pk], [{"name": name, "mesh": 0, "translation": c.tolist(), "scale": [step] * 3}]
    if marks:
        pp, pn = _people_packs([(pm, tk)], name)
        for q, nd in zip(pp, pn): packs.append(q); nd["mesh"] = len(packs) - 1; nodes.append(nd)
        print(name, "people", len(marks))
    _write_packed(path, name, packs, nodes, list(range(len(nodes))), _with_foliage(_with_people(None, marks)))


def save_parts(parts, path, name, extras=None):
    """움직이는 조각(배·분수 물줄기 등)을 노드 하나씩 저장합니다. 게임이 노드를 따로 움직일 수 있어요.
    parts: [(이름, 모양 키, Mesh(제자리 기준 좌표), (x, y, z), yaw, extras)] — 모양 키가 같으면 메시를 한 번만 저장합니다.
    노드마다: 부모 노드(이름·위치·회전·extras) 아래에 압축용 자식 노드(가운데·눈금)가 붙습니다."""
    packs, mesh_of, nodes, top = [], {}, [], []
    for pname, key, mesh, pos, yaw, ex in parts:
        if key not in mesh_of:
            lit, old = key.endswith("Night"), os.environ.get("GLB_BAKE")                                # 밤에 빛나는 조각에는 그늘을 굽지 않아요
            if lit: os.environ["GLB_BAKE"] = "0"
            packs.append(_pack(mesh, f"{name} {key}")); mesh_of[key] = len(packs) - 1
            if lit: os.environ.pop("GLB_BAKE"); old is None or os.environ.update(GLB_BAKE=old)
        pk = packs[mesh_of[key]]
        nodes.append({"mesh": mesh_of[key], "translation": pk[4].tolist(), "scale": [pk[5]] * 3})
        parent = {"name": pname, "children": [len(nodes) - 1], "translation": [float(v) for v in pos],
                  "rotation": [0.0, float(np.sin(yaw / 2)), 0.0, float(np.cos(yaw / 2))]}
        if ex: parent["extras"] = ex
        nodes.append(parent); top.append(len(nodes) - 1)
    print(name, "parts", len(parts), "meshes", len(packs))
    _write_packed(path, name, packs, nodes, top, extras)


def _pack_args(a): return _pack(*a)


# ── 배경 사람: 굽힌 모양을 따로 떼어 '사람 칸' 노드로, 자리·옷차림은 extras.people 로 ─────────────────
PEOPLE_TILE = 24.0   # 게임은 가까운 칸의 굽힌 사람을 숨기고 그 자리에 진짜 3D 몸을 세워요 (먼 칸은 굽힌 모양 그대로)


def _hex(c): return "#%02x%02x%02x" % tuple(int(round(max(0, min(1, float(v))) * 255)) for v in c[:3])


def split_people(mesh, tile=PEOPLE_TILE):
    """mesh 에서 사람 삼각형을 뗍니다. 돌려주는 값: (사람 뺀 Mesh, 사람 Mesh, 사람 삼각형마다 칸 이름, 사람 표시 목록).
    사람 기록이 없거나 맞지 않으면 (mesh, None, None, [])."""
    def ok(r):   # 자리 표시 점 3개가 그대로인지 (위 점은 발 가운데 바로 위, 앞 점까지의 두 배 거리) — 아니면 그 사람은 굽힌 모양 그대로
        if r["a"] + 3 > len(mesh.p) or r["v1"] > r["a"]: return False
        b, f, u = (np.asarray(mesh.p[r["a"] + j], float) for j in range(3)); du, df = u - b, f - b
        return abs(np.linalg.norm(du) - 2 * np.linalg.norm(df)) < 1e-3 * max(1.0, np.linalg.norm(du)) and np.hypot(du[0], du[2]) < 1e-4 and abs(df[1]) < 1e-4
    recs = [r for r in getattr(mesh, "people", []) if ok(r)]
    if not recs or not len(mesh.i): return mesh, None, None, []
    owner = np.full(len(mesh.p), -1, np.int64)
    for n, r in enumerate(recs): owner[r["v0"]:r["v1"]] = n
    I = np.asarray(mesh.i, np.int64).reshape(-1, 3); o = owner[I]
    mine = (o[:, 0] >= 0) & (o[:, 0] == o[:, 1]) & (o[:, 0] == o[:, 2])
    if not mine.any() or mine.all(): return mesh, None, None, []   # 사람뿐인 모형은 그대로 (빈 모형을 저장하지 않게)
    P = mesh.p; marks, keys = [], {}
    for n in sorted(set(o[mine, 0].tolist())):
        r = recs[n]; b, f, u = (np.asarray(P[r["a"] + j], float) for j in range(3))
        k = float(np.linalg.norm(u - b)) / 0.5; yaw = float(np.arctan2(-(f[2] - b[2]), f[0] - b[0]))
        key = f"{int(np.floor(b[0] / tile))}_{int(np.floor(b[2] / tile))}"; keys[n] = key
        A = r["attrs"]
        marks.append([id(r), 1 if r["kind"] == "sit" else 0, round(float(b[0]), 3), round(float(b[1]), 3), round(float(b[2]), 3), round(yaw, 3), round(k, 3), key,
                      _hex(A["shirt"]), _hex(A["pants"]), _hex(A["hair"]), _hex(A["skin"]), A.get("style", "short"), 1 if A.get("sleeve") == "long" else 0,
                      1 if A.get("skirt") else 0, _hex(A["bag"]) if A.get("bag") is not None else "", _hex(A["cap"]) if A.get("cap") is not None else "", int(A.get("pose", 0) or 0),
                      *[_hex(A[q]) if A.get(q) is not None else "" for q in ("apron", "boots", "vest")]])
    main = Mesh(); main.p, main.c = mesh.p, mesh.c; main.i = I[~mine].ravel().tolist()
    pm = Mesh(); pm.p, pm.c = mesh.p, mesh.c; pm.i = I[mine].ravel().tolist()
    tri_keys = [keys[n] for n in o[mine, 0].tolist()]
    return main, pm, tri_keys, marks


def _people_packs(pieces, prefix):
    """pieces: [(사람 Mesh, 삼각형마다 칸 이름)] → (packs, nodes). 칸마다 노드 하나 (이름 {prefix}-people-{칸}).
    전처럼 걷기 지도에서는 장애물(사람을 뚫고 지나가지 않게). 그늘 굽기는 점을 줄여 가볍게 해요."""
    by = {}
    for pm, tk in pieces:
        I = np.asarray(pm.i, np.int64).reshape(-1, 3)
        for t, key in zip(I, tk): by.setdefault(key, []).append((pm, t))
    packs, nodes = [], []
    old, oldp = os.environ.get("GLB_BAKE"), os.environ.get("GLB_AO_POINTS"); os.environ["GLB_BAKE"] = "1"; os.environ["GLB_AO_POINTS"] = "40000"
    try:
        for key in sorted(by):
            sub = Mesh(); idx = {}
            for pm, t in by[key]:
                for v in t:
                    kk = (id(pm), int(v))
                    if kk not in idx: idx[kk] = len(sub.p); sub.p.append(pm.p[v]); sub.c.append(pm.c[v])
                    sub.i.append(idx[kk])
            pk = _pack_now(sub, f"{prefix} people {key}"); packs.append(pk)
            nodes.append({"name": f"{prefix}-people-{key}", "mesh": -1, "translation": pk[4].tolist(), "scale": [pk[5]] * 3})
    finally:
        for k_, v_ in (("GLB_BAKE", old), ("GLB_AO_POINTS", oldp)):
            if v_ is None: os.environ.pop(k_, None)
            else: os.environ[k_] = v_
    print(prefix, "people tiles", len(packs), "tris", sum(sum(len(g) for g in pk[2]) for pk in packs))
    return packs, nodes


def _with_people(extras, marks, tile=PEOPLE_TILE):
    if not marks: return extras
    ex = dict(extras or {}); ex["people"] = [m[1:] for m in marks]; ex["peopleTile"] = tile; return ex


def save_tile_groups(groups, path, name, extras=None):
    """여러 모형을 각자 칸 크기로 나눠 한 파일에 저장해요. groups: [(Mesh, 노드 이름 머리, 칸 크기 m)].
    예: 땅·물·다리(멀리까지 보임)와 나무·가로등·사람(가까이만 그림)을 같은 파일에 따로 담아요."""
    packs, nodes, pieces, marks = [], [], [], []
    split = []
    for mesh, prefix, tile in groups:
        mesh, pm, tk, mk = split_people(take_foliage(mesh))
        if mk: pieces.append((pm, tk)); seen = {x[0] for x in marks}; marks += [x for x in mk if x[0] not in seen]   # 같은 점 목록을 나눠 쓴 모형(공원 땅·소품)에서 두 번 세지 않게
        split.append((mesh, prefix, tile))
    groups = split
    allP = np.concatenate([np.asarray(g[0].p, float) for g in groups if len(g[0].i)])
    ext = float(np.ptp(allP[:, [0, 2]], axis=0).max()); old = os.environ.get("GLB_BAKE_LMAX")
    os.environ["GLB_BAKE_LMAX"] = str(max(4.0, min(8.0, ext / 160)))
    for mesh, prefix, tile in groups:
        if not len(mesh.i): continue
        P = np.asarray(mesh.p, float); I = np.asarray(mesh.i, np.int64).reshape(-1, 3); Cc = mesh.c
        CN = mesh_corner_normals(P, I, Cc) if CREASE_DEG > 0 else None
        cen = P[I].mean(1); ix = np.floor(cen[:, 0] / tile).astype(np.int64); iz = np.floor(cen[:, 2] / tile).astype(np.int64)
        for kx, kz in sorted(set(zip(ix.tolist(), iz.tolist()))):
            sel = np.nonzero((ix == kx) & (iz == kz))[0]; tri = I[sel]; used, inv = np.unique(tri.ravel(), return_inverse=True)
            sub = Mesh(); sub.p = [P[u] for u in used]; sub.c = [Cc[u] for u in used]; sub.i = inv.tolist()
            if CN is not None: sub.cn = CN[sel]
            pk = _pack(sub, f"{prefix} {kx},{kz}"); packs.append(pk)
            nodes.append({"name": f"{prefix}-{kx}_{kz}", "mesh": len(packs) - 1, "translation": pk[4].tolist(), "scale": [pk[5]] * 3})
        print(prefix, "tiles", sum(1 for n in nodes if n["name"].startswith(prefix + "-")))
    if old is None: os.environ.pop("GLB_BAKE_LMAX", None)
    else: os.environ["GLB_BAKE_LMAX"] = old
    print(name, "tiles", len(packs), "tris", sum(sum(len(g) for g in pk[2]) for pk in packs))
    if marks:
        pp, pn = _people_packs(pieces, name)
        for q, nd in zip(pp, pn): packs.append(q); nd["mesh"] = len(packs) - 1; nodes.append(nd)
        print(name, "people", len(marks))
    _write_packed(path, name, packs, nodes, list(range(len(nodes))), _with_foliage(_with_people(extras, marks)))


def save_tiles(mesh, path, name, tile=160.0, extras=None):
    """넓은 모형(공원 전체 등)을 tile m 네모 칸으로 나눠 칸마다 따로 손질·압축해 노드 여러 개로 저장합니다.
    - 위치를 16비트 정수로 줄일 때 칸이 작으면 눈금이 촘촘해져요(1.4 km 한 덩어리면 2 cm, 160 m 칸이면 2.5 mm).
    - 칸마다 따로 그려서, 화면 밖 칸은 뷰어가 건너뛰어요(frustum culling).
    삼각형은 무게중심이 든 칸으로 가요."""
    mesh = take_foliage(mesh)
    P = np.asarray(mesh.p, float); I = np.asarray(mesh.i, np.int64).reshape(-1, 3); Cc = mesh.c
    cen = P[I].mean(1); CN = mesh_corner_normals(P, I, Cc) if CREASE_DEG > 0 else None
    ix = np.floor(cen[:, 0] / tile).astype(np.int64); iz = np.floor(cen[:, 2] / tile).astype(np.int64)
    keys = sorted(set(zip(ix.tolist(), iz.tolist())))
    packs, nodes = [], []
    ext = float(np.ptp(P[:, [0, 2]], axis=0).max()); old = os.environ.get("GLB_BAKE_LMAX")
    os.environ["GLB_BAKE_LMAX"] = str(max(4.0, min(8.0, ext / 160)))
    subs = []
    for kx, kz in keys:
        sel = np.nonzero((ix == kx) & (iz == kz))[0]
        tri = I[sel]; used, inv = np.unique(tri.ravel(), return_inverse=True)
        sub = Mesh(); sub.p = [P[u] for u in used]; sub.c = [Cc[u] for u in used]; sub.i = inv.tolist()
        if CN is not None: sub.cn = CN[sel]
        subs.append((sub, f"{name} {kx},{kz}"))
    results = [_pack(*a) for a in subs]
    for (kx, kz), pk in zip(keys, results):
        packs.append(pk)
        nodes.append({"name": f"{name}-{kx}_{kz}", "mesh": len(packs) - 1, "translation": pk[4].tolist(), "scale": [pk[5]] * 3})
    if old is None: os.environ.pop("GLB_BAKE_LMAX", None)
    else: os.environ["GLB_BAKE_LMAX"] = old
    print(name, "tiles", len(packs), "tris", sum(sum(len(g) for g in pk[2]) for pk in packs))
    _write_packed(path, name, packs, nodes, list(range(len(nodes))), _with_foliage(extras))
