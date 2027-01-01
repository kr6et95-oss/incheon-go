#!/usr/bin/env python3
# 아바타 조각 공방: 머리카락·손·신발·바지를 점토처럼 빚어(거리장) 매끈한 모양 하나로 굳혀요 → assets/avatar/<이름>.bin
#   python3 -B tools/avatar_sculpt.py [이름…] [--vox 2.2]   이름: hair0 … hair11, tailL, tailS, bun, hands, shoes, pants …
# 모두 셈해서 만든 우리 모양이에요(사진·남의 캐릭터를 본뜨지 않았어요). 읽는 쪽: avatar-sculpt.js
import sys, os, json, struct, math
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
import fast_simplification
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "avatar"); PI = math.pi
HA, HB, HC = 0.172, 0.165, 0.16; AGG = 3; SHQ = 0.0016
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * 0.25
def ellip(P, c, r):
    q = (P - np.asarray(c)) / np.asarray(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.asarray(r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def headP(P):   # 볼이 도톰한 초롱 모양 머리 (avatar-keeper.js FACE.head 와 같아요)
    y = P[..., 1] / HB; z = P[..., 2] / HC; k = 1 + 0.045 * np.exp(-(((y + 0.38) / 0.34) ** 2)) * sst(-0.4, 0.5, z + 0.3) - 0.03 * sst(-0.7, -1.0, -np.abs(y)) * 0
    Q = P.copy(); Q[..., 0] = P[..., 0] / k; return ellip(Q, (0, 0, 0), (HA, HB, HC))

class Grid:
    def __init__(s, lo, hi, v):
        s.lo = np.array(lo, float); s.v = v; s.n = np.ceil((np.array(hi) - s.lo) / v).astype(int) + 1; s.ax = [s.lo[i] + np.arange(s.n[i]) * v for i in range(3)]
        s.f = np.full(s.n, 0.05, np.float32); s.best = np.full(s.n, 0.05, np.float32); s.id = np.full(s.n, -1, np.int16)
    def box(s, lo, hi):
        a = np.clip(np.floor((np.array(lo) - s.lo) / s.v).astype(int), 0, s.n - 1); b = np.clip(np.ceil((np.array(hi) - s.lo) / s.v).astype(int) + 1, 1, s.n)
        sl = tuple(slice(a[i], b[i]) for i in range(3)); P = np.stack(np.meshgrid(*[s.ax[i][sl[i]] for i in range(3)], indexing="ij"), -1); return sl, P
    def add(s, sl, d, k, i=-1):
        d = d.astype(np.float32); s.f[sl] = smin(s.f[sl], d, k); m = d < s.best[sl]; s.best[sl][m] = d[m]; s.id[sl][m] = i
    def at(s, P, f=None): return map_coordinates(s.f if f is None else f, ((P - s.lo) / s.v).T, order=1, mode="nearest")
    def grad(s, P, e=None):
        e = e or s.v * 0.75; G = np.stack([s.at(P + d) - s.at(P - d) for d in np.eye(3) * e], -1); return G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)

# ── 머리 가닥 ───────────────────────────────────────────────────────────────
class Strand:
    """가마에서 머리 겉면을 따라 흐르는 도톰한 가닥. a 방위(0 앞), e 높이각, w 반너비, d 두께"""
    def __init__(s, a0, a1, e0, e1, w, d=0.02, r0=1.05, r1=1.07, puff=0.05, tip=0.02, curl=0, drop=0, blunt=0.1, wave=0, wp=0, wr=None, root=0.5, ap=1.25, P=None, wf=15, key=None, via=None, vk=1.3, ns=72, sink=0.0):
        n = ns; t = np.linspace(0, 1, n); s.t = t; s.key = key
        if P is None:
            wr = abs(wave) * 0.45 if wr is None else wr; e = mix(e0, e1, t); sw = sst(0.3, 0.55, t); a = mix(a0, a1, t ** ap) + curl * sst(0.6, 1, t) + wave * np.sin(t * wf + wp) * sw
            r = mix(r0, r1, t) + puff * np.sin(PI * np.minimum(1, t * 1.1)) * 0.8 + tip * sst(0.72, 1, t) + wr * np.cos(t * wf + wp) * sw + wr * 2 * sst(0.72, 1, t); y0 = drop * t ** 1.6; r = r - sink * (1 - sst(0, 0.17, t))   # sink: 뿌리가 살갗 속에서 자라 나와요
            if via is not None:   # 공 겉면의 활꼴 길: 시작 → 거쳐 가는 쪽(via) → 끝. 정수리를 넘거나 귀 위를 지나 뒤로 빗은 머리
                dr = lambda a, e: np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); D = ((1 - t) ** 2)[:, None] * dr(a0, e0) + (2 * t * (1 - t) * vk)[:, None] * dr(*via) + (t ** 2)[:, None] * dr(a1, e1); D /= np.linalg.norm(D, axis=1, keepdims=True); e = np.arcsin(D[:, 1]); a = np.arctan2(D[:, 0], D[:, 2])
            C = np.stack([np.sin(a) * np.cos(e) * HA * r, np.sin(e) * HB * r - y0, np.cos(a) * np.cos(e) * HC * r], -1); N = np.stack([C[:, 0] / HA ** 2, (C[:, 1] + y0 * 0.9) / HB ** 2, C[:, 2] / HC ** 2], -1)
        else:
            from scipy.interpolate import CubicSpline
            P = np.array(P, float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; C = CubicSpline(q / q[-1], P)(t); N = C - np.array([0, C[:, 1].mean(), 0]) * [0, 1, 0]; N[:, 1] = 0
        T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = N - T * (N * T).sum(1, keepdims=True); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); S = np.cross(T, N)
        f = mix(root, 1, sst(0, 0.34, t)) * (1 - np.clip((t - 0.46) / 0.54, 0, 1) ** 2.0 * (1 - blunt)); s.W = w * f; s.D = d * (0.6 + 0.4 * f) * (1 - 0.62 * sst(0.72, 1, t)); s.C, s.T, s.N, s.S, s.w = C, T, N, S, w
        s.len = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); s.tree = cKDTree(C)
    def local(s, P):
        _, i = s.tree.query(P); i = np.clip(i, 1, len(s.t) - 2); v = P - s.C[i]; z = np.einsum("ij,ij->i", v, s.T[i]); h = s.len / (len(s.t) - 1); ti = np.clip(i + z / h, 0, len(s.t) - 1); j = np.minimum(ti.astype(int), len(s.t) - 2); g = (ti - j)[:, None]
        L = lambda A: A[j] * (1 - g) + A[j + 1] * g if A.ndim > 1 else A[j] * (1 - g[:, 0]) + A[j + 1] * g[:, 0]
        C, S, N, T = L(s.C), L(s.S), L(s.N), L(s.T); v = P - C; return np.einsum("ij,ij->i", v, S), np.einsum("ij,ij->i", v, N), np.einsum("ij,ij->i", v, T), L(s.W), L(s.D), ti / (len(s.t) - 1), T
    def sdf(s, P):
        x, y, z, W, D, t, _ = s.local(P); D = np.where(y > 0, D, D * 0.55)
        # 가닥 가운데가 살짝 솟은 단면 + 갈라진 결(큰 골 하나)
        D = D * (1 - 0.13 * np.exp(-((x / W - 0.28) / 0.1) ** 2) * sst(0.15, 0.4, t)); qx, qy, qz = x / W, y / D, z / np.minimum(W, D * 2.4); k0 = np.sqrt(qx ** 2 + qy ** 2 + qz ** 2); k1 = np.sqrt((qx / W) ** 2 + (qy / D) ** 2 + (qz / np.minimum(W, D * 2.4)) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    def bounds(s, m): r = np.maximum(s.W, s.D)[:, None] + m; return (s.C - r).min(0), (s.C + r).max(0)

class Curl:
    """동글게 말린 곱슬 한 덩이: 바람개비처럼 감긴 골"""
    def __init__(s, c, r, n, ph):
        s.C = np.array([c]); s.n = np.array(n) / np.linalg.norm(n); s.r = r; s.ph = ph; s.W = np.array([r]); s.D = s.W; s.tree = cKDTree(s.C); a = np.array([0, 1, 0]) if abs(s.n[1]) < 0.9 else np.array([1, 0, 0]); s.X = np.cross(a, s.n); s.X /= np.linalg.norm(s.X); s.Y = np.cross(s.n, s.X)
    def par(s, P): v = P - s.C[0]; x, y, z = v @ s.X, v @ s.Y, v @ s.n; rho = np.hypot(x, y) / s.r; return v, rho, np.arctan2(y, x), z
    def sdf(s, P): v, rho, f, z = s.par(P); return np.linalg.norm(v * 1, axis=-1) - s.r * (1 + 0.15 * np.sin(2 * f + 6.5 * rho + s.ph) * sst(0.02, 0.35, rho)) + np.maximum(0, z) * 0.12
    def local(s, P): v, rho, f, z = s.par(P); w = np.sin(0.5 * (2 * f + 6.5 * rho + s.ph)); T = np.cross(s.n, v); return w * 0.05, z, z, np.full(len(P), s.r), z, np.clip(0.35 + 0.6 * z / s.r, 0, 1), T
    def bounds(s, m): return s.C[0] - s.r - m, s.C[0] + s.r + m
def flow(P, w, n, prof, sw, d=0.02, twist=0.5, seed=5, lens=None):
    """길 P 를 따라 늘어진 머리 다발: 여러 가닥이 둘레에 놓여 함께 흘러요"""
    from scipy.interpolate import CubicSpline
    P = np.array(P, float); R = rnd(seed); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; cs = CubicSpline(q / q[-1], P); pf = CubicSpline(np.linspace(0, 1, len(prof)), prof); L = []
    for k in range(n):
        core = k == 0; a = k / max(1, n - 1) * 2 * PI + R.uniform(-0.15, 0.15); ln = 1 if core else R.uniform(0.8, 1.0); t = np.linspace(0, ln, 9); C = cs(t); T = cs(t, 1); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.cross(np.tile([0, 0, 1.0], (9, 1)) if abs(T[4][2]) < 0.8 else np.tile([1.0, 0, 0], (9, 1)), T); X /= np.linalg.norm(X, axis=1, keepdims=True); Z = np.cross(T, X); g = a + twist * t; m = 0 if core else 1
        off = (np.cos(g)[:, None] * X + np.sin(g)[:, None] * Z) * (w * pf(t) * m)[:, None]; s = Strand(0, 0, 0, 0, sw * (1.25 if core else 1), d=sw * 0.9 if core else d, P=C + off, blunt=0.05, root=0.42)
        if not core:
            from numpy import interp
            NN = np.stack([interp(s.t, np.linspace(0, 1, 9), off[:, i]) for i in range(3)], -1); NN = NN - s.T * (NN * s.T).sum(1, keepdims=True); s.N = NN / np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9); s.S = np.cross(s.T, s.N)
        L.append(s)
    return L

asin = lambda y: math.asin(max(-0.99, min(0.99, y)))
def rnd(seed): return np.random.RandomState(seed)
rootk = lambda a, lo: 0.42 + 0.46 * (abs(a - PI) / (PI - lo)) ** 2   # 옆머리와 만나는 가닥일수록 곧게 내려와 빈틈이 없게
def backs(L, R, y1, n, w, lo=1.62, r0=1.045, d=0.026, puff=0.055, jit=0.05, e0=1.2, **k):
    for i in range(n):
        t = i / (n - 1); a = mix(lo, 2 * PI - lo, t); y = y1 + R.uniform(-jit, jit); L.append(Strand(PI + (a - PI) * rootk(a, lo), a + R.uniform(-0.03, 0.03), e0, asin(y), w * R.uniform(0.9, 1.1), d=d, r0=r0, r1=r0 + 0.02, puff=puff * R.uniform(0.85, 1.15), **k))
def crown(L, R, n=9, w=0.034):   # 정수리 가마: 낮은 가닥이 소용돌이처럼 퍼져 빈틈을 덮어요
    for i in range(n): a = i / n * 2 * PI + 0.3; L.append(Strand(a - 0.35, a + 0.2, 1.52, 0.86 + R.uniform(-0.05, 0.05), w, d=0.013, r0=1.05, r1=1.07, puff=0.03, tip=-0.03, blunt=0.3, root=0.8))
def fringe(L, R, ys, w=0.033, a=0.86, sw=0.0, **k):   # 앞머리: 뾰족한 가닥들이 눈썹 위로 가지런히
    n = len(ys)
    for i, y in enumerate(ys): q = mix(-a, a, i / (n - 1)); L.append(Strand(q * 0.55 + sw * 0.4, q + sw * 0.1, 1.25, asin(y), w * R.uniform(0.94, 1.08), **{**dict(d=0.026, puff=0.075, tip=0.018, curl=0.05 * np.sign(q + 1e-9), blunt=0.14, r0=1.05), **k}))

def style(H):
    L, R = [], rnd(H * 7 + 3); base = dict(front=lambda a: 0.5 + 0 * a, burn=-0.25, ear=0.17, nape=-0.66)
    if H == 0:      # 짧은 머리: 왼쪽 가르마에서 오른쪽으로 쓸어 넘긴 앞머리, 정수리에 뻗친 잔머리
        base["front"] = lambda a: 0.46 - 0.1 * np.sin(a)
        for a, y, w in [(-0.3, 0.42, 0.036), (-0.62, 0.34, 0.036), (-0.9, 0.16, 0.034), (0.62, 0.42, 0.034)]: L.append(Strand(a * 0.82, a, 1.34, asin(y), w, d=0.022, r0=1.03, r1=1.045, puff=0.045, tip=0, blunt=0.2, root=0.7))   # 속가닥: 가르마 밑으로 살갗이 비치지 않게
        for a, y, w in [(-1.0, 0.1, 0.034), (-0.78, 0.2, 0.038), (-0.5, 0.27, 0.041), (-0.2, 0.33, 0.042), (0.1, 0.38, 0.041), (0.38, 0.4, 0.038), (0.62, 0.36, 0.033)]: L.append(Strand(a * 0.3 + 0.9, a, 1.16, asin(y), w, d=0.03, puff=0.088, tip=0.034, curl=-0.2, blunt=0.08))
        L.append(Strand(0.98, 0.84, 1.12, asin(0.2), 0.032, d=0.024, puff=0.07, tip=0.03, curl=0.12, blunt=0.08))
        for s in (-1, 1):
            for a, y, w, q in [(1.0, -0.06, 0.03, 0.9), (1.1, -0.24, 0.026, 0.92), (1.26, 0.0, 0.034, 0.9), (1.42, 0.1, 0.036, 0.88), (1.6, 0.06, 0.037, 0.86), (1.78, -0.1, 0.036, 0.86)]: L.append(Strand((a * q if s < 0 else 0.92 + (a - 0.9) * 0.45) * s, a * s, 1.16, asin(y), w, d=0.024, puff=0.062, tip=0.016, blunt=0.1, root=0.66))
        backs(L, R, -0.66, 10, 0.037, puff=0.055, jit=0.05, blunt=0.06, tip=0.022); backs(L, R, -0.38, 9, 0.037, lo=1.75, r0=1.068, d=0.024, puff=0.07, jit=0.07, blunt=0.06, tip=0.04); crown(L, R, 8)
        L += [Strand(2.5, 0.55, 1.32, 1.0, 0.018, d=0.014, puff=0.1, tip=0.13, blunt=0.04), Strand(2.9, 1.7, 1.28, 0.94, 0.016, d=0.013, puff=0.09, tip=0.1, blunt=0.04), Strand(3.5, 4.6, 1.3, 0.98, 0.015, d=0.012, puff=0.09, tip=0.09, blunt=0.04)]
    elif H in (1, 2, 11):   # 단발 · 긴 머리 · 긴 물결: 가지런한 앞머리, 볼을 감싸는 옆머리, 두 겹 뒷머리
        base.update(front=lambda a: 0.52 - 0.12 * sst(0.6, 1.0, np.abs(a)), burn=-0.5, ear=-0.6, nape=-0.8)
        fringe(L, R, [0.22, 0.31, 0.355, 0.33, 0.375, 0.34, 0.36, 0.3, 0.21])
        dr = {1: 0.055, 2: 0.225, 11: 0.25}[H]; wv = 0.13 if H == 11 else 0; tp = -0.055 if H == 1 else -0.01; ex = dict(wave=wv, wp=0.6) if wv else {}
        for s in (-1, 1):
            for a, k, w, y in [(1.0, 0.62, 0.026, -0.5), (1.16, 0.86, 0.034, -0.62), (1.36, 1, 0.038, -0.68), (1.58, 1, 0.038, -0.7)]: L.append(Strand(a * s * 0.72, a * s * 1.02, 1.12, asin(y), w, d=0.027, puff=0.07, tip=tp, drop=dr * k, blunt=0.14 if H == 1 else 0.07, **({"wave": wv * s, "wp": a * 1.5} if wv else {})))
        bw = dict(wave=wv * 0.62, wr=wv * 0.5) if wv else {}
        for i, (n, w, r0, k, dd) in enumerate([(10, 0.041, 1.04, 1.0, 0.03), (9, 0.04, 1.07, 0.9, 0.026)]):
            for q in range(n): t = q / (n - 1); a = mix(1.66, 2 * PI - 1.66, t); L.append(Strand(PI + (a - PI) * rootk(a, 1.66), a + R.uniform(-0.03, 0.03), 1.3, asin(-0.93 if H > 1 else -0.9), w * R.uniform(0.94, 1.1), d=dd, r0=r0, r1=r0 + 0.02, puff=0.07, tip=tp, drop=dr * k * R.uniform(0.93, 1.06), blunt=0.2 if H == 1 else 0.1, **({**bw, "wp": 1 + 0.5 * (q % 2)} if wv else {})))
        crown(L, R, 10)
    elif H in (4, 9):       # 양갈래 · 땋은 양갈래: 가운데 가르마에서 귀 뒤로 모은 머리
        base.update(front=lambda a: 0.52 - 0.12 * sst(0.6, 1.0, np.abs(a)), burn=-0.2, ear=-0.1, nape=-0.62); fringe(L, R, [0.23, 0.31, 0.355, 0.33, 0.375, 0.34, 0.36, 0.3, 0.22])
        for s in (-1, 1):
            for a, y, w in [(1.02, -0.3, 0.02), (1.14, -0.08, 0.03), (1.34, 0.0, 0.036), (1.52, -0.02, 0.036)]: L.append(Strand(a * 0.72 * s, a * s, 1.12, asin(y), w, d=0.024, puff=0.06, tip=0.0, blunt=0.3 if a > 1.1 else 0.08))
            for k, (e0, w, vy) in enumerate([(1.42, 0.036, 0.9), (1.16, 0.038, 0.72), (0.9, 0.039, 0.5), (0.62, 0.039, 0.3), (0.34, 0.038, 0.1), (0.06, 0.037, -0.1), (-0.22, 0.035, -0.3), (-0.5, 0.032, -0.48)]): L.append(Strand((PI - 0.03) * s, 1.7 * s, e0, 0.05 - 0.035 * k, w, d=0.025, r0=1.045, r1=1.065, puff=0.05, tip=0.0, blunt=0.5, root=0.72, via=(2.5 * s, vy * 0.9), ap=1))
            for e0, w, vy in [(1.5, 0.034, 1.05), (1.45, 0.033, 0.85)]: L.append(Strand(0.5 * s, 1.56 * s, e0, 0.08, w, d=0.024, r0=1.045, r1=1.065, puff=0.05, tip=0, blunt=0.5, root=0.72, via=(1.5 * s, vy)))
        crown(L, R, 8)
    elif H in (3, 6):       # 묶은 머리 · 올림 머리: 이마와 목덜미에서 묶은 자리로 곧게 빗어 올렸어요
        base.update(front=lambda a: 0.56 - 0.14 * sst(0.5, 1.05, np.abs(a)), burn=-0.1, ear=0.16, nape=-0.64); te = 0.5 if H == 3 else 1.06; 
        tip = (PI, te)
        for i in range(13): a = mix(-1.56, 1.56, i / 12); q = abs(a) / 1.56; e0 = asin(0.56 - 0.5 * q ** 1.7); L.append(Strand(a, PI + 0.16 * np.sign(a + 1e-9) * q, e0, te + 0.16 * (1 - q) - 0.1 * q, 0.034, d=0.026, r0=1.045, r1=1.065, puff=0.05 + 0.055 * (1 - q), tip=0, blunt=0.5, root=0.72, sink=0.1, via=(a + np.sign(a + 1e-9) * (0.25 + 0.6 * q), mix(1.45, 0.42 if H == 3 else 0.75, q ** 1.2))))
        for i in range(11): a = mix(1.68, 2 * PI - 1.68, i / 10); q = (a - PI) / (PI - 1.68); L.append(Strand(a, PI + 0.14 * q, asin(-0.06 - 0.6 * max(0, 1 - q * q) ** 0.8), te - 0.1, 0.033, d=0.024, r0=1.04, r1=1.065, puff=0.04, tip=0, blunt=0.5, root=0.4, sink=0.15, via=(PI + q * 0.95, 0.1 if H == 3 else 0.5)))
        for s in (-1, 1): L += [Strand(0.72 * s, 1.0 * s, asin(0.52), asin(-0.24), 0.0135, d=0.012, puff=0.05, tip=0.03, curl=0.1 * s, blunt=0.06), Strand(0.82 * s, 1.14 * s, asin(0.42), asin(-0.02), 0.011, d=0.010, puff=0.05, tip=0.03, curl=-0.06 * s, blunt=0.06)]
        L += [Strand(-0.1, -0.34, asin(0.6), asin(0.36), 0.012, d=0.011, puff=0.05, tip=0.05, curl=-0.1, blunt=0.06), Strand(0.06, 0.24, asin(0.6), asin(0.4), 0.010, d=0.010, puff=0.05, tip=0.05, curl=0.1, blunt=0.06)]
    elif H == 8:            # 댕기머리: 가운데 가르마, 귀 위를 지나 목덜미로 곱게 빗어 내린 머리
        base.update(front=lambda a: 0.6 - 0.2 * sst(0.1, 0.9, np.abs(a)), burn=-0.05, ear=0.1, nape=-0.66)
        for s in (-1, 1):
            for a0, e0, va, ve, e1, w in [(0.03, 0.62, 1.5, 0.3, -0.5, 0.03), (0.03, 0.76, 1.55, 0.44, -0.54, 0.034), (0.03, 0.92, 1.62, 0.56, -0.58, 0.036), (0.03, 1.1, 1.72, 0.66, -0.62, 0.037), (0.05, 1.3, 1.86, 0.74, -0.64, 0.038), (0.2, 1.5, 2.1, 0.76, -0.66, 0.038), (3.0, 1.34, 2.4, 0.66, -0.67, 0.038), (3.08, 1.08, 2.7, 0.4, -0.67, 0.037), (3.1, 0.76, 2.92, 0.1, -0.67, 0.035)]: L.append(Strand(a0 * s, 3.02 * s, e0, e1, w, d=0.022, r0=1.05, r1=1.055, puff=0.03, tip=-0.008, blunt=0.36, root=0.74, via=(va * s, ve)))
            L.append(Strand(0.66 * s, 1.08 * s, asin(0.46), asin(-0.2), 0.009, d=0.008, puff=0.03, tip=0.03, curl=0.08 * s, blunt=0.06))
    elif H == 10:           # 가르마 머리: 이마 가운데에서 양쪽으로 둥글게 갈라져 내려오는 앞머리
        base["front"] = lambda a: 0.62 - 0.3 * sst(0.05, 0.85, np.abs(a))
        for s in (-1, 1):
            for a0, a1, y, w, pf in [(0.05, 0.42, 0.36, 0.032, 0.115), (0.08, 0.64, 0.22, 0.036, 0.12), (0.14, 0.86, 0.08, 0.037, 0.115), (0.24, 1.04, -0.04, 0.034, 0.1), (0.6, 1.2, -0.14, 0.03, 0.075), (0.95, 1.38, -0.02, 0.033, 0.065), (1.15, 1.58, 0.06, 0.034, 0.062)]: L.append(Strand(a0 * s, a1 * s, 1.2, asin(y), w, d=0.028, puff=pf, tip=0.045, curl=0.2 * s, blunt=0.08))
        backs(L, R, -0.64, 11, 0.036, puff=0.07, jit=0.05, blunt=0.07, tip=0.026); backs(L, R, -0.36, 9, 0.037, lo=1.72, r0=1.07, d=0.024, puff=0.085, jit=0.07, blunt=0.06, tip=0.045); crown(L, R, 8)
    elif H == 5:            # 곱슬: 크고 작은 동그란 곱슬이 겹겹이
        base.update(front=lambda a: 0.5 + 0 * a, burn=-0.06, ear=0.12, nape=-0.5); n = 62
        for k in range(n):
            y = 1 - (k + 0.5) / n * 1.56; r = math.sqrt(max(0, 1 - y * y)); a = k * 2.39996; q = math.atan2(math.sin(a), math.cos(a)); aa = abs(q); lim = 0.42 if aa < 0.95 else mix(0.42, -0.02, sst(0.95, 1.2, aa)) if aa < 1.25 else 0.14 if aa < 1.85 else -0.56
            if y < lim: continue
            u = np.array([math.sin(a) * r, y, math.cos(a) * r]); rr = 0.041 + 0.011 * ((k * 7) % 5) / 4; L.append(Curl(u * [HA, HB, HC] * (1.085 + 0.045 * ((k * 3) % 4) / 3), rr, u / [HA, HB, HC], k * 1.7))
        for i in range(8): a = mix(-0.92, 0.92, i / 7); e = asin(0.46 + 0.03 * math.sin(i * 2.2)); u = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); L.append(Curl(u * [HA, HB, HC] * 1.09, 0.0295 + 0.005 * (i % 2), u / [HA, HB, HC], i * 2.1))
    return L, base
def hairline(a, b):   # 이마선 → 구레나룻 → 귀 위 → 목덜미 (높이는 머리 반지름 1 기준)
    aa = np.abs(a); f = b["front"](np.clip(a, -0.9, 0.9)); r = np.where(aa < 0.9, f, 0); m = lambda x, y, lo, hi: x + (y - x) * sst(lo, hi, aa)
    r = np.where((aa >= 0.9) & (aa < 1.12), m(f, b["burn"], 0.9, 1.12), r); r = np.where((aa >= 1.12) & (aa < 1.22), b["burn"], r); r = np.where((aa >= 1.22) & (aa < 1.46), m(b["burn"], b["ear"], 1.22, 1.46), r)
    r = np.where((aa >= 1.46) & (aa < 1.8), b["ear"], r); return np.where(aa >= 1.8, m(b["ear"], b["nape"], 1.8, 2.5), r)

def hair(H, v):
    L, base = style(H); m = 0.02; B = [s.bounds(m) for s in L]; lo = np.minimum(np.min([b[0] for b in B], 0), [-0.2, -0.19, -0.2]); hi = np.maximum(np.max([b[1] for b in B], 0), [0.2, 0.2, 0.2]); G = Grid(lo, hi, v)
    sl, P = G.box(lo, hi); a = np.arctan2(P[..., 0] / HA, P[..., 2] / HC); cut = (hairline(a, base) * HB - P[..., 1]) * 0.8; d = ellip(P, (0, 0, 0), (HA * 1.045, HB * 1.045, HC * 1.045)); d = np.maximum(d, cut); G.add(sl, d, 0.006, -2)   # 머리 껍질
    for i, s in enumerate(L):
        sl, P = G.box(*B[i]); sh = P.shape[:3]; Q = P.reshape(-1, 3); near, _ = s.tree.query(Q, distance_upper_bound=max(s.W.max(), s.D.max()) + 0.016); ok = np.isfinite(near); d = np.full(len(Q), 0.05); d[ok] = s.sdf(Q[ok]); G.add(sl, d.reshape(sh), 0.011 if isinstance(s, Curl) else 0.0055, i)
    return G, L
def finish(G, tris, head=True, L=None, drop_in=0.006):
    """굳히기: 겉면을 뽑아 세모를 줄이고, 다시 겉면에 붙여 결·그늘을 적어요"""
    V, F, _, _ = marching_cubes(G.f, 0.0, spacing=(G.v,) * 3); V = V + G.lo; F = F[:, ::-1] if True else F
    if head:   # 머리 속에 묻힌 세모는 빼요
        hd = headP(V); F = F[(hd[F] > -drop_in).any(1)]
    # 떨어져 나온 부스러기 빼기
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(V); _, lab = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(n, n)), directed=False); cnt = np.bincount(lab[F[:, 0]], minlength=lab.max() + 1); F = F[cnt[lab[F[:, 0]]] > 60]
    use = np.unique(F); re = np.full(n, -1); re[use] = np.arange(len(use)); V, F = V[use], re[F]
    for _ in range(4):
        if len(F) <= tris * 1.04: break
        V, F = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int64), 1 - tris / len(F), agg=AGG)
    V = V.astype(float)
    for _ in range(2): g = G.grad(V); V -= g * np.clip(G.at(V), -G.v, G.v)[:, None] * 0.8
    N = G.grad(V, G.v * 1.1)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); flip = (fn * N[F].sum(1)).sum(1) < 0
    if flip.mean() > 0.5: F = F[:, ::-1]
    return V, F, N
def shade(G, V, N, head=True, span=(0.006, 0.014, 0.028, 0.05), k=1.0):
    """가까운 겉면이 가리는 만큼 그늘(0~1). 머리 살갗도 같이 가려요"""
    o = np.zeros(len(V)); w = 1.0
    for h in span:
        p = V + N * h; d = G.at(p); d = np.minimum(d, headP(p)) if head else d; o += w * np.clip((h - d) / h, 0, 1); w *= 0.62
    return np.clip(1 - o * 0.42 * k, 0.12, 1)
def octa(n): n = n / np.abs(n).sum(1, keepdims=True); x, y = n[:, 0], n[:, 1]; m = n[:, 2] < 0; sx, sy = np.where(x >= 0, 1, -1), np.where(y >= 0, 1, -1); X = np.where(m, (1 - np.abs(y)) * sx, x); Y = np.where(m, (1 - np.abs(x)) * sy, y); return np.stack([X, Y], 1)
def strandwise(V, F, N, L, G):
    """세모마다 한 가닥으로 정해 결 좌표(가로 u, 뿌리→끝 t)를 적어요. 가닥이 바뀌는 곳은 꼭짓점을 나눠요"""
    C = V[F].mean(1); D = np.full((len(F), len(L)), 9.0)
    for i, s in enumerate(L):
        d, _ = s.tree.query(C, distance_upper_bound=s.W.max() + 0.03); ok = np.isfinite(d)
        if ok.any(): D[ok, i] = s.sdf(C[ok])
    fid = np.where(D.min(1) < 0.012, D.argmin(1), -1); key = {}; I = np.zeros_like(F); vs, ids = [], []
    for f in range(len(F)):
        for c in range(3):
            k = (F[f, c], fid[f])
            if k not in key: key[k] = len(vs); vs.append(k[0]); ids.append(k[1])
            I[f, c] = key[k]
    vs, ids = np.array(vs), np.array(ids); tv, tn = np.zeros(len(V)), np.zeros(len(V)); u = np.zeros(len(vs)); t = np.zeros(len(vs)); T = np.tile([0.0, -1, 0], (len(vs), 1)); P = V[vs]
    for i, s in enumerate(L):
        m = ids == i
        if m.any(): x, y, z, W, _, tt, TT = s.local(P[m]); u[m] = x / 0.08; t[m] = tt; T[m] = TT
    np.add.at(tv, vs, t); np.add.at(tn, vs, 1)   # 뿌리→끝 값은 이웃 가닥과 섞어 이음매에서 빛깔이 튀지 않게
    m = ids < 0; u[m] = np.arctan2(P[m, 0], P[m, 2]) * 0.17 / 0.08 * 0.3; t[m] = np.clip(0.5 - P[m, 1] / 0.4, 0, 1); tv[:] = 0; np.add.at(tv, vs, t); E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; tv /= np.maximum(tn, 1)
    for _ in range(3): a = np.zeros(len(V)); b = np.zeros(len(V)); np.add.at(a, E[:, 0], tv[E[:, 1]]); np.add.at(b, E[:, 0], 1); np.add.at(a, E[:, 1], tv[E[:, 0]]); np.add.at(b, E[:, 1], 1); tv = 0.5 * tv + 0.5 * a / np.maximum(b, 1)
    t = tv[vs]; return vs, I, np.clip(u, -1, 1), t, T, ids

def order(F, n):   # 그리는 차례를 모아 번호 차이를 작게 (파일이 작아져요)
    seen = np.full(n, -1); c = 0; key = F.min(1); F = F[np.argsort(key, kind="stable")]
    for v in F.ravel():
        if seen[v] < 0: seen[v] = c; c += 1
    return seen[F], np.argsort(seen)[n - c:] if c < n else np.argsort(seen)
def pack(parts, extra=None):
    """조각들 → 한 파일. 머리말(JSON) + 자리 int16×3 · 방향 int8×2 · 덧값 uint8×k · 번호(차이를 지그재그 가변 길이로)"""
    head, blob = [], b""
    for name, V, F, N, X in parts:
        if not name.startswith("head"): F, perm = order(F, len(V)); V, N = V[perm], N[perm]; X = {k: x[perm] for k, x in X.items()}   # 얼굴은 미리 차례를 정해 둬요(머리카락 그늘과 짝)
        lo, hi = V.min(0), V.max(0); s = np.maximum(hi - lo, 1e-6)
        q = np.round((V - lo) / s * 65535).astype("<u2"); a = q.T.copy(); a[:, 1:] = (q.T[:, 1:].astype(int) - q.T[:, :-1]) & 0xffff; nn = np.round(octa(N) * 127).astype(np.int8); ix = F.ravel().astype(np.int64); dl = np.diff(np.r_[0, ix]); zz = (dl << 1) ^ (dl >> 63); out = bytearray()
        for z in zz:
            z = int(z)
            while z > 127: out.append(z & 127 | 128); z >>= 7
            out.append(z)
        h = dict(n=name, v=len(V), i=len(ix), lo=[round(float(x), 6) for x in lo], s=[round(float(x), 6) for x in s], x=[], at=len(blob)); blob += a.astype("<u2").tobytes() + nn.T.tobytes()
        for k, x in X.items(): h["x"].append([k, x.shape[1] if x.ndim > 1 else 1, str(x.dtype)]); blob += (x.T if x.ndim > 1 else x).tobytes()
        h["il"] = len(out); blob += bytes(out); head.append(h)
        if len(blob) % 2: blob += b"\0"
    for k, a in (extra or {}).items(): head.append(dict(n="@" + k, v=len(a), i=0, at=len(blob))); blob += a.tobytes() + b"\0" * (len(blob + a.tobytes()) % 2)
    j = json.dumps(head, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); return b"AVS1" + struct.pack("<I", len(j)) + j + blob
def save(name, parts, extra=None):
    os.makedirs(OUT, exist_ok=True); b = pack(parts, extra); open(os.path.join(OUT, name + ".bin"), "wb").write(b); print(name, [(p[0], len(p[1]), len(p[2])) for p in parts], round(len(b) / 1024), "KB", flush=True)
u8 = lambda x: np.round(np.clip(x, 0, 1) * 255).astype(np.uint8)
HEADS = None
def scalp(G):   # 이 머리 모양이 얼굴과 귀에 드리우는 그늘
    global HEADS
    if HEADS is None: v = np.load(os.path.join("/tmp", "avatar_head.npz")); HEADS = [(v["V" + k], v["N" + k]) for k in ("head", "headB")]
    out = []
    for V, N in HEADS:
        o = np.zeros(len(V)); w = 1.0; U = np.array([0, 0.55, 0.25])
        for h in (0.008, 0.018, 0.034, 0.055): d = G.at(V + N * h + U * h * 0.9); o += w * np.clip((h - d) / h, 0, 1); w *= 0.7
        out.append(u8(np.clip(o * 0.34, 0, 0.85)))
    return out
def hairpart(name, G, L, tris, head=True):
    V, F, N = finish(G, tris, head, L); vs, I, u, t, T, ids = strandwise(V, F, N, L, G); ao = shade(G, V, N, head)[vs]; return (name, V[vs], I, N[vs], dict(ao=u8(ao), hair=np.stack([u8(u * 0.5 + 0.5), u8(t), (ids % 251 + 1).astype(np.uint8)], 1)))
def strands(L, v, k=0.0045):
    B = [s.bounds(0.014) for s in L]; lo, hi = np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0); G = Grid(lo, hi, v)
    for i, s in enumerate(L):
        sl, P = G.box(*B[i]); Q = P.reshape(-1, 3); near, _ = s.tree.query(Q, distance_upper_bound=max(s.W.max(), s.D.max()) + 0.014); ok = np.isfinite(near); d = np.full(len(Q), 0.05); d[ok] = s.sdf(Q[ok]); G.add(sl, d.reshape(P.shape[:3]), k, i)
    return G
def make_tailL(v):   # 묶은 머리: 묶은 자리에서 솟았다가 등 뒤로 늘어지는 다발
    L = flow([[0, 0.088, -0.150], [0, 0.112, -0.196], [0, 0.082, -0.245], [0, -0.01, -0.268], [0, -0.115, -0.255], [0, -0.2, -0.222], [0.004, -0.245, -0.198]], 0.04, 12, [0.08, 0.42, 0.9, 1.0, 0.9, 0.62, 0.3], 0.025, 0.018, 0.6); G = strands(L, v); save("tailL", [hairpart("tail", G, L, 3000, False)])
def make_tailS(v):   # 양갈래(+x 쪽). 반대쪽은 뒤집어 써요
    L = flow([[0.158, 0.02, 0.0], [0.196, 0.034, -0.002], [0.224, 0.0, -0.005], [0.228, -0.075, -0.006], [0.214, -0.15, -0.002], [0.198, -0.215, 0.004], [0.192, -0.245, 0.008]], 0.032, 10, [0.22, 0.52, 0.92, 1.0, 0.85, 0.55, 0.28], 0.021, 0.015, 0.7, 8); G = strands(L, v); save("tailS", [hairpart("tail", G, L, 2400, False)])
def make_bun(v):   # 똥머리: 굵은 가닥을 빙글빙글 감아 올렸어요
    L = []; ax = np.array([0, 0.9, -0.44]); ax /= np.linalg.norm(ax); X = np.array([1.0, 0, 0]); Z = np.cross(ax, X); c = np.array([0, 0.176, -0.088])
    for k in range(3):
        t = np.linspace(0, 1, 26); a = k * 2 * PI / 3 + t * 2.35 * PI; r = 0.0475 * (1 - 0.78 * t ** 1.5); h = -0.014 + 0.05 * t ** 0.9; P = c + (np.cos(a) * r)[:, None] * X + (np.sin(a) * r)[:, None] * Z + h[:, None] * ax; s = Strand(0, 0, 0, 0, 0.0205, d=0.0165, P=P, blunt=0.4, root=0.8); N = s.C - c - ((s.C - c) @ ax)[:, None] * ax * 0.55; N -= s.T * (N * s.T).sum(1, keepdims=True); s.N = N / np.linalg.norm(N, axis=1, keepdims=True); s.S = np.cross(s.T, s.N); L.append(s)
    G = strands(L, v * 0.8); sl, P = G.box(G.lo, G.lo + G.v * G.n); G.add(sl, ellip(P, c + ax * 0.006, (0.041, 0.034, 0.041)), 0.004); save("bun", [hairpart("bun", G, L, 2200, False)])
def make_braid(v):   # 세 가닥 땋기(곧은 한 줄, 길이 1 · 굵기 1 로 적어요). 놓는 길은 avatar.js 가 휘어요
    r, ln, n = 0.031, 0.37, 9.5; L = []
    for k in range(3): t = np.linspace(-0.02, 1.02, 240); w = t * n * PI / 1.5 + k * 2 * PI / 3; P = np.stack([0.60 * r * np.sin(w), -ln * t, 0.36 * r * np.sin(2 * w)], -1); s = Strand(0, 0, 0, 0, r * 0.56, d=r * 0.46, P=P, blunt=0.9, root=0.9, ns=360); N = np.tile([0, 0, 1.0], (len(s.t), 1)); L.append(s)
    L2 = []
    for s in L:   # 촘촘한 길로 다시
        s.N = np.stack([s.C[:, 0] * 0.4, 0 * s.C[:, 0], s.C[:, 2]], -1) + np.array([0, 0, 1e-4]); s.N -= s.T * (s.N * s.T).sum(1, keepdims=True); s.N /= np.linalg.norm(s.N, axis=1, keepdims=True); s.S = np.cross(s.T, s.N); s.D = s.D * 0 + r * 0.44; s.W = s.W * 0 + r * 0.5; s.sdf = (lambda q: lambda P: np.linalg.norm(P - q.C[q.tree.query(P)[1]], axis=1) - r * 0.45)(s)
    G = strands(L, 0.0015, 0.0022); name, V, F, N, X = hairpart("braid", G, L, 3400, False); V = V / [r, ln, r]; save("braid", [(name, V, F, N, X)])
# ── 손·신발·바지·얼굴 (모두 새 몸매의 실제 치수) ──────────────────────────────────────────
def cap(P, a, b, r0, r1=None):   # 굵기가 변하는 둥근 막대
    a, b = np.array(a, float), np.array(b, float); r1 = r0 if r1 is None else r1; d = b - a; h = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - mix(r0, r1, h)
def chain(P, pts, rs, k=0.002):
    o = None
    for i in range(len(pts) - 1): d = cap(P, pts[i], pts[i + 1], rs[i], rs[i + 1]); o = d if o is None else smin(o, d, k)
    return o
def rbox(P, c, h, r): q = np.abs(P - np.array(c)) - (np.array(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def field(lo, hi, v, f):
    G = Grid(lo, hi, v); sl, P = G.box(lo, hi); G.f[...] = f(P).astype(np.float32); return G
def solid(name, G, tris, span=(0.004, 0.009, 0.018, 0.03), k=1.0, extra=None, keep=None):
    V, F, N = finish(G, tris, False)
    if keep is not None: F = F[keep(V[F].mean(1))]; use = np.unique(F); re = np.full(len(V), -1); re[use] = np.arange(len(use)); V, N, F = V[use], N[use], re[F]
    o = np.zeros(len(V)); w = 1.0; A = extra or G
    for h in span: d = A.at(V + N * h); o += w * np.clip((h - d) / h, 0, 1); w *= 0.62
    return (name, V, F, N, dict(occ=u8(np.clip(o * 0.42 * k, 0, 0.9))))
def hand(kind, v):   # 왼손(+x 팔). 손바닥은 뒤·안쪽, 엄지는 앞·안쪽
    X = [-0.0222, -0.0074, 0.0074, 0.0215]; R4 = [0.0102, 0.0108, 0.0105, 0.0094]; LN = [0.030, 0.0345, 0.032, 0.0245]; Y = [-0.160, -0.163, -0.162, -0.157]
    def f(P):
        d = rbox(P, (0, -0.144, 0), (0.0325, 0.0265, 0.0185), 0.0165); d = smin(d, cap(P, (0, -0.088, 0), (0, -0.130, 0), 0.0305, 0.0290), 0.016)
        for i in range(4):
            x, r, l, y = X[i], R4[i], LN[i], Y[i]
            if kind == "open": c = chain(P, [(x, y, 0.001), (x * 1.06, y - l * 0.52, 0.0), (x * 1.08, y - l * 0.98, -0.0065)], [r, r * 0.98, r * 0.86], 0.002)
            else: c = chain(P, [(x, y + 0.002, 0.009), (x, y - 0.0135, -0.001), (x, y - 0.0085, -0.0165), (x, y + 0.006, -0.0195)], [r * 1.06, r * 1.08, r * 1.02, r * 0.95], 0.002)
            d = smin(d, c, 0.0062 if i == 0 else 0.0052)
        t = chain(P, [(-0.0235, -0.131, 0.003), (-0.0365, -0.150, 0.0055), (-0.0395, -0.1665, 0.0045)], [0.0125, 0.0115, 0.0098], 0.003) if kind == "open" else chain(P, [(-0.0245, -0.133, 0.001), (-0.0315, -0.1525, -0.0125), (-0.0125, -0.1595, -0.0285)], [0.0125, 0.0116, 0.0102], 0.003)
        return np.maximum(smin(d, t, 0.008), P[..., 1] + 0.094)
    G = field((-0.062, -0.222, -0.048), (0.048, -0.082, 0.04), v, f); n, V, F, N, A = solid("hand" + kind, G, 2400, (0.003, 0.006, 0.012), 0.9); th = 0.72; c, q = math.cos(th), math.sin(th); M = np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]]); return (n, V @ M.T, F, N @ M.T, A)
FL = -0.0829   # 발목(원점)에서 바닥까지
def shoe_fields(v):
    lo, hi = (-0.088, FL - 0.006, -0.115), (0.088, 0.032, 0.148)
    foot = lambda P, g=0: smin(smin(np.hypot(P[..., 0] * 0.97, P[..., 2] - 0.064) - 0.0655 - g, np.hypot(P[..., 0], P[..., 2] - 0.01) - 0.0575 - g, 0.05), np.hypot(P[..., 0], P[..., 2] + 0.043) - 0.0565 - g, 0.05)   # 발바닥 본
    def body(P):
        d = smin(ellip(P, (0, -0.056, 0.064), (0.0665, 0.0415, 0.0665)), ellip(P, (0, -0.044, 0.008), (0.062, 0.054, 0.078)), 0.03); d = smin(d, ellip(P, (0, -0.040, -0.041), (0.0575, 0.056, 0.0535)), 0.03); return d
    def up(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = np.maximum(body(P), FL + 0.018 - y); ring = np.hypot(np.hypot(x / 1.02, (z + 0.012) / 1.1) - 0.0475, y - 0.0035) - 0.0115; d = smin(d, ring, 0.014); d = np.maximum(d, -np.maximum(np.hypot(x / 1.0, (z + 0.012) / 1.1) - 0.040, -0.012 - y))   # 발목 둘레는 도톰하게, 안은 비워요
        q = np.stack([x, (y - 0.004) * math.cos(0.72) + (z - 0.046) * math.sin(0.72), -(y - 0.004) * math.sin(0.72) + (z - 0.046) * math.cos(0.72)], -1); d = smin(d, rbox(q, (0, 0, 0), (0.0235, 0.006, 0.027), 0.0055), 0.006)   # 혀
        for s_ in (-1, 1): e = cap(P, (0.0255 * s_, 0.006, 0.030), (0.0285 * s_, -0.020, 0.066), 0.0075, 0.0065); d = smin(d, e, 0.007)   # 끈 구멍 둘레
        # 앞코·옆판을 나누는 바느질 골
        for zz, sl in ((0.05, 0.35),): d = d + 0.0016 * np.exp(-((z - zz + sl * np.abs(x)) / 0.0016) ** 2) * (y > -0.05)
        return d
    def sole(P):
        y = P[..., 1]; g = foot(P, 0.0035 - 0.002 * np.abs(y - FL - 0.012) / 0.012); h = np.abs(y - (FL + 0.0135)) - 0.0135; q = np.stack([g + 0.005, h + 0.005], -1); d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 0.005
        d = d + 0.0015 * np.exp(-((y - FL - 0.0125) / 0.0013) ** 2)   # 밑창 둘레 줄
        ang = np.arctan2(P[..., 0], P[..., 2] - 0.05); toe = np.maximum(np.maximum(body(P) - 0.0036, 0.072 - 0.2 * np.abs(P[..., 0]) - P[..., 2]), y + 0.0345 - 0.00 * ang); toe = np.maximum(toe, FL + 0.004 - y); return smin(d, toe, 0.004)   # 앞코를 감싼 고무
    def heel(P): return np.maximum(np.maximum(body(P) - 0.0042, P[..., 2] + 0.052 + 0.25 * (P[..., 1] + 0.03)), np.maximum(-0.0105 * 0 + P[..., 1] + 0.0125, FL + 0.024 - P[..., 1]))
    return lo, hi, up, sole, heel, body
def make_body(v):
    parts = [hand("open", 0.0011), hand("fist", 0.0011)]; lo, hi, up, sole, heel, bd = shoe_fields(v); q = SHQ; GU, GS, GH = (field(lo, hi, q, f) for f in (up, sole, heel)); A = field(lo, hi, q * 1.5, lambda P: np.minimum(np.minimum(up(P), sole(P)), P[..., 1] - FL + 0.002))
    parts += [solid("shoeUp", GU, 2200, extra=A), solid("shoeSole", GS, 1700, extra=A), solid("shoeHeel", GH, 500, extra=A)]
    # 끈: 신발 등을 따라 건너가는 네 줄과 나비매듭
    def top(x, z):
        y = np.linspace(0.03, -0.06, 700); d = up(np.stack([np.full(700, x), y, np.full(700, z)], -1)); i = np.argmax(d < 0); return y[i]
    L = []
    for z, w in ((0.0665, 0.027), (0.0555, 0.0275), (0.0445, 0.027), (0.0335, 0.026)):
        xs = np.linspace(-w, w, 9); L.append([(x, top(x, z - 0.004 * math.cos(x / w * 1.5)) + 0.0022 - 0.0035 * (abs(x) / w) ** 6, z - 0.004 * math.cos(x / w * 1.5)) for x in xs])
    k = (0, top(0, 0.030) + 0.0045, 0.030)
    for s in (-1, 1): L.append([(k[0] + s * a, k[1] + b, k[2] + c) for a, b, c in [(0.002, 0, 0), (0.012, 0.0085, 0.002), (0.0235, 0.007, 0.006), (0.0245, -0.0005, 0.0095), (0.014, -0.0015, 0.007), (0.002, 0, 0.001)]]); L.append([(k[0] + s * a, k[1] + b, k[2] + c) for a, b, c in [(0.001, 0, 0.001), (0.009, -0.001, 0.012), (0.0155, -0.0075, 0.0215)]])
    def lace(P):
        o = np.full(P.shape[:-1], 0.05)
        for pts in L:
            pts = np.array(pts); m = 0.012; a, b = pts.min(0) - m, pts.max(0) + m; I = ((P > a) & (P < b)).all(-1); Q = P[I]; d = np.full(len(Q), 0.05)
            for i in range(len(pts) - 1): d = np.minimum(d, cap(Q, pts[i], pts[i + 1], 0.0031))
            o[I] = smin(o[I], d, 0.0015)
        return smin(o, ellip(P, k, (0.0052, 0.0045, 0.005)), 0.002)
    GL = field((-0.036, -0.045, 0.006), (0.036, 0.042, 0.082), 0.0011, lace); parts.append(solid("shoeLace", GL, 1500, (0.002, 0.005, 0.01), extra=A))
    parts += trousers(v); save("body", parts)
HX, HY, KY = 0.0819, 0.3778, 0.2381   # 엉덩관절 자리와 무릎 높이(내 캐릭터의 선 자세)
def trousers(v):
    def leg(P, y1, r0, r1, flare=0.0):
        o = None
        for s in (-1, 1):
            x, y, z = P[..., 0] - s * HX, P[..., 1], P[..., 2]; t = np.clip((0.37 - y) / (0.37 - y1), 0, 1); r = mix(r0, r1, t) + flare * t ** 3; d = np.hypot(x + s * 0.002, z * 1.02 + 0.002) - r
            if y1 < 0.2:   # 긴바지: 무릎 뒤와 발목 위에 접힌 주름
                a = np.arctan2(x * s, z); d = d - 0.0032 * np.exp(-((y - 0.132) / 0.020) ** 2) * np.sin(y * 330 + 1.6 * np.sin(a * 2 + 0.5)) - 0.0026 * np.exp(-((y - KY) / 0.018) ** 2) * np.sin(y * 300 + 1.8 * np.sin(a + 2.2)) * (0.6 - 0.4 * np.cos(a)) - 0.0013 * np.exp(-((y - 0.318) / 0.014) ** 2) * np.sin(y * 260 + a * 2.2) * sst(-0.2, 0.9, np.cos(a))
            d = np.maximum(d, y - 0.385); o = d if o is None else smin(o, d, 0.012)
        return o
    def hips(P): d = ellip(P, (0, 0.392, -0.003), (0.1665, 0.088, 0.1375)); return np.maximum(d, P[..., 1] - 0.452)
    def seams(P, d, front=True):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; c = np.exp(-(x / 0.0016) ** 2) * sst(0.30, 0.325, y); d = d + 0.0017 * c
        for s in (-1, 1): d = d + 0.0016 * np.exp(-(((x * s - 0.118) * 0.8 + (y - 0.395) * 0.55) / 0.0016) ** 2) * (z > 0.0) * sst(0.345, 0.36, y)   # 주머니 입구
        return d
    out = []
    def make(name, y1, r0, r1, flare, k, tris, hem, extra_cut=0.0125):
        def f(P):
            y = P[..., 1]; d = smin(hips(P), leg(P, y1, r0, r1, flare), k); d = seams(P, d); d = d - 0.0024 * sst(y1 + hem + 0.0012, y1 + hem - 0.0012, y); q = np.stack([d + 0.004, (y1 - y) + 0.004], -1); d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 0.004   # 밑단은 둥글게
            hole = None
            for s in (-1, 1): h = np.hypot(P[..., 0] - s * HX, P[..., 2] * 1.02) - (mix(r0, r1, 1) + flare - 0.0085); hole = h if hole is None else np.minimum(hole, h)
            return np.maximum(d, -np.maximum(hole, y - y1 - extra_cut))
        G = field((-0.19, y1 - 0.012, -0.165), (0.19, 0.46, 0.165), 0.0022, f); out.append(solid(name, G, tris, (0.006, 0.014, 0.03, 0.05), 1.0))
    make("shorts", 0.266, 0.0865, 0.0905, 0.003, 0.026, 2600, 0.014); make("pants", 0.1, 0.0825, 0.0755, 0.0, 0.03, 4200, 0.0); return out
def head_f(P, ears=True):
    d = headP(P); d = smin(d, ellip(P, (0, -0.0475, 0.1525), (0.0108, 0.0088, 0.0105)), 0.011)   # 코: 얼굴에서 부드럽게 솟아요
    if ears:
        for s in (-1, 1):
            Q = P - np.array([s * 0.1765, -0.018, -0.006]); a = 0.22 * s; X = Q[..., 0] * math.cos(a) + Q[..., 2] * math.sin(a); Z = -Q[..., 0] * math.sin(a) + Q[..., 2] * math.cos(a); y = Q[..., 1]; q = np.stack([X, y, Z], -1); e = ellip(q, (0, 0, 0), (0.0135, 0.0335, 0.0235)); dish = ellip(q, (s * 0.0115, 0.003, 0.0035), (0.0085, 0.0215, 0.0135)); e = -smin(-e, dish, 0.005); e = smin(e, ellip(q, (s * 0.0045, -0.004, 0.0105), (0.0055, 0.010, 0.0055)), 0.004); d = smin(d, e, 0.010)
    return d
def make_head(v):
    parts = []
    for name, e, n in (("head", True, 5200), ("headB", False, 3600)):
        G = field((-0.205, -0.19, -0.185), (0.205, 0.19, 0.185), 0.0021, lambda P: head_f(P, e)); _, V, F, N, A = solid(name, G, n, (0.003, 0.007, 0.014), 1.1); x, y, z = V.T; t = 0.75 * np.exp(-((x / 0.014) ** 2 + ((y + 0.047) / 0.011) ** 2)) * (z > 0.1) + (0.7 * sst(0.170, 0.184, np.abs(x)) * (np.abs(y + 0.018) < 0.045) if e else 0) + 0.28 * sst(-0.05, -0.15, y) * sst(0.15, 0.0, z); A["tint"] = u8(t); F, perm = order(F, len(V)); V, N = V[perm], N[perm]; A = {k: q[perm] for k, q in A.items()}; parts.append((name, V, F, N, A))
    np.savez("/tmp/avatar_head.npz", **{k + p[0]: a for p in parts for k, a in (("V", p[1]), ("N", p[3]))}); save("head", parts)
def make_folk(v):   # 친구와 동네 사람: 같은 모양을 세모를 줄여 한 파일로. 결은 빛깔(shade)로만 적어요
    global AGG, SHQ; AGG = 7; SHQ = 0.0031; P = []; v = 0.003
    def hp(name, G, L, tris, head=True):
        V, F, N = finish(G, tris, head, L); _, I, u, t, T, ids = strandwise(V, F, N, L, G); ao = shade(G, V, N, head); tt = np.zeros(len(V)); tt[_] = t; s = mix(0.84, 1.13, sst(0.02, 0.95, tt)) * mix(0.42, 1.0, sst(0.1, 0.92, ao)); P.append((name, V, F, N, dict(shade=u8(s / 1.3))))
    for H, n in ((0, 2300), (1, 2400), (2, 2600), (3, 2200), (4, 2300), (5, 2800), (6, 2200), (8, 2100), (10, 2300), (11, 2900)): G, L = hair(H, v); hp("hair%d" % H, G, L, n)
    keep = {}; g = globals(); old, oh = g["save"], g["hairpart"]
    g["save"] = lambda name, parts, extra=None: keep.update({(p[0] if name in ("body", "head") else name): p for p in parts})
    def hl(name, G, L, tris, head=True): n0 = len(P); hp(name, G, L, {"tail": 800, "bun": 600, "braid": 1300}[name], head); return P.pop()
    g["hairpart"] = hl
    for f in (make_tailL, make_tailS, make_bun, make_braid): f(0.0026 if f is not make_bun else 0.003)
    for k in ("tailL", "tailS", "bun", "braid"): P.append((k,) + keep[k][1:])
    real = g["solid"]; T = dict(handopen=760, handfist=620, shoeUp=620, shoeSole=420, shoeHeel=120, shoeLace=360, shorts=400, pants=400, head=1700, headB=1200)
    g["solid"] = lambda name, G, tris, *a, **k: real(name, G, T[name], *a, **k); make_body(0.0022); make_head(0.0022); g["save"], g["hairpart"], g["solid"] = old, oh, real
    for k in ("handopen", "handfist", "shoeUp", "shoeSole", "shoeHeel", "shoeLace", "head", "headB"):
        n, V, F, N, X = keep[k]; s = 1 - 0.5 * X["occ"] / 255.0; X2 = dict(shade=u8(s / 1.3));
        if "tint" in X: X2["tint"] = X["tint"]
        P.append((n, V, F, N, X2))
    save("folk", P); os.path.exists("/tmp/avatar_head.npz") and os.remove("/tmp/avatar_head.npz")   # 얼굴 본은 make_head 로 다시 만들어요
def main(a):
    v = 2.2
    if "--vox" in a: i = a.index("--vox"); v = float(a[i + 1]); a = a[:i] + a[i + 2:]
    v /= 1000
    for n in a:
        if n.startswith("hair"): H = int(n[4:]); G, L = hair(H, v); A = scalp(G); save(n, [hairpart("hair", G, L, {2: 7600, 11: 8600, 1: 7000}.get(H, 6400))], dict(head=A[0], headB=A[1]))
        else: globals()["make_" + n](v)
if __name__ == "__main__": main(sys.argv[1:])
