#!/usr/bin/env python3
# 아바타 윗옷 공방: 티셔츠·후드티·교복·한복 저고리·패딩 …을 어깨에서 소매까지 이음매 없이 점토처럼 빚어 한 장으로 굳혀요 → assets/avatar/top*.bin
#   python3 -B tools/avatar_tops.py [이름…] [--vox 2.4]   이름: tee long hoodie hood jumper jeogori coat jacket puffer vest vestx sailor
# 선 자세는 팔을 REST 만큼 벌린 자세예요. 꼭짓점마다 팔을 얼마나 따라가는지(sw)를 함께 적어요. 모두 셈해서 만든 우리 모양이에요. 읽는 쪽: avatar-sculpt.js
import sys, math
import numpy as np
import avatar_sculpt as A
from avatar_sculpt import sst, mix, smin, ellip, Grid, finish, save, u8
SIZE, LEG, BODY, DEEP = 1.078, 0.72, 0.9, 1.15; HIPY = (0.2 * LEG + 0.18 * LEG + 0.0769) * SIZE; LOW = HIPY / SIZE - 0.455 * BODY + 0.012; PI = math.pi      # avatar-keeper.js 의 몸매와 같아요
REST = 0.50; SX, SY = 0.137 * SIZE, (0.752 * BODY + LOW) * SIZE; ELB = 0.135 * 0.92 * SIZE
fy = lambda y: (y * BODY + LOW) * SIZE      # 예전 몸 높이 → 새 몸매 높이
def bell(y): t = np.clip((y - 0.45) / 0.38, 0, 1); return 1.16 - 0.24 * t * t + 0.05 * np.sin(PI * t)
TORSO = [(0.133, 0.452), (0.137, 0.475), (0.139, 0.52), (0.143, 0.62), (0.148, 0.71), (0.143, 0.765), (0.118, 0.805), (0.068, 0.828), (0.001, 0.832)]
HOODIE = [(0.142, 0.447), (0.152, 0.5), (0.157, 0.62), (0.16, 0.71), (0.153, 0.77), (0.124, 0.81), (0.07, 0.83), (0.001, 0.834)]
JEOGORI = [(0.152, 0.58), (0.1535, 0.62), (0.156, 0.66), (0.153, 0.73), (0.145, 0.775), (0.119, 0.81), (0.068, 0.83), (0.001, 0.834)]
JACKET = [(0.168, 0.355), (0.168, 0.37), (0.166, 0.41), (0.154, 0.5), (0.149, 0.57), (0.155, 0.66), (0.158, 0.72), (0.15, 0.772), (0.122, 0.81), (0.072, 0.83), (0.001, 0.834)]
COAT = [(0.164, 0.47), (0.163, 0.5), (0.16, 0.6), (0.157, 0.68), (0.154, 0.73), (0.146, 0.775), (0.12, 0.81), (0.069, 0.83), (0.001, 0.834)]
PUFF = [(0.158, 0.44), (0.163, 0.47), (0.166, 0.53), (0.170, 0.62), (0.1705, 0.70), (0.164, 0.74), (0.148, 0.775), (0.12, 0.81), (0.069, 0.83), (0.001, 0.834)]
ARM = dict(short=[(0.061, -0.02), (0.0655, -0.05), (0.069, -0.075), (0.0715, -0.099)], long=[(0.0555, -0.02), (0.0575, -0.045), (0.0555, -0.085), (0.0525, -0.125), (0.0515, -0.16), (0.049, -0.2), (0.0470, -0.2415)],
    wide=[(0.062, -0.018), (0.0665, -0.045), (0.0645, -0.085), (0.0615, -0.125), (0.0625, -0.165), (0.0620, -0.192), (0.0520, -0.2115), (0.0505, -0.2435)], jacket=[(0.0595, -0.02), (0.062, -0.045), (0.0595, -0.085), (0.0565, -0.125), (0.0555, -0.16), (0.0545, -0.2), (0.0535, -0.2250), (0.0478, -0.2275), (0.0475, -0.2435)],
    han=[(0.060, -0.02), (0.069, -0.06), (0.079, -0.11), (0.0875, -0.155), (0.0905, -0.185), (0.088, -0.214)], puff=[(0.066, -0.02), (0.070, -0.05), (0.0685, -0.09), (0.0665, -0.13), (0.0645, -0.17), (0.0610, -0.2050), (0.0485, -0.2105), (0.0480, -0.2435)])
HZ = {"han": [(0.90, 0.0), (0.84, -0.06), (0.78, -0.11), (0.75, -0.155), (0.74, -0.19), (0.75, -0.215)]}
def nrm(d, v):   # 거리장의 기울기를 1 로 고르게
    g = np.gradient(d, v); return d / np.clip(np.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2), 0.35, 4)
def prof(P, pts, zs, v, off=0.0):
    yo = (P[..., 1] / SIZE - LOW) / BODY; p = np.array(pts)[::1]; r = np.interp(yo, p[:, 1], p[:, 0]); k = bell(yo) * SIZE; rx = r * k + off; e = zs * DEEP; d = np.hypot(P[..., 0], P[..., 2] / e) - rx
    return nrm(np.maximum(d, (yo - p[-1, 1]) * BODY * SIZE - off), v), yo
RESTS = dict(short=0.50, long=0.50, wide=0.66, jacket=0.58, han=0.92, puff=0.72)      # 소매가 넓을수록 팔을 더 벌리고 빚어요(겨드랑이가 붙지 않게). avatar.js REST_OF 와 같아요
def armq(P, s):   # 팔(s: -1 왼쪽 1 오른쪽) 기준 자리: 어깨가 원점, 아래(-y)로 뻗어요
    c, n = math.cos(REST * s), math.sin(REST * s); x, y = P[..., 0] - SX * s, P[..., 1] - SY; return x * c + y * n, -x * n + y * c, P[..., 2]
def sleeve(P, s, kind, v, off=0.0, bump=None):
    x, y, z = armq(P, s); p = np.array(ARM[kind])[::-1]; r = np.interp(y, p[:, 1], p[:, 0]) + off
    if kind in HZ: q = np.array(HZ[kind])[::-1]; zs = np.interp(y, q[:, 1], q[:, 0]); dx = s * 0.16 * np.maximum(0, r - 0.06)
    else: zs, dx = 1.0, 0.0
    if bump is not None: r = r + bump(x, y, z)
    y0 = -0.03; side = np.hypot(x + dx, z / zs) - r; r0 = np.interp(y0, p[:, 1], p[:, 0]) + off; ball = np.sqrt((x + dx) ** 2 + (z / zs) ** 2 + ((y - y0) * 1.05) ** 2) - r0; d = np.where(y < y0, side, ball); L = -p[0, 1]; return nrm(np.maximum(d, -y - L), v), (x + dx, y, z / zs), L, p[0, 0] + off
GR = lambda t, w: np.exp(-(t / w) ** 2)      # 얕은 골
def pulls(P, yA=0.606, a=0.0034, n=7.0, rad=0.052, xA=0.150):   # 겨드랑이에서 부챗살처럼 퍼지는 옷주름
    o = np.zeros(P.shape[:-1])
    for s in (-1, 1):
        u, w = (xA - P[..., 0] * s), P[..., 1] - yA; r = np.hypot(u, w); an = np.arctan2(w, u); o += a * np.exp(-((r - rad) / 0.036) ** 2) * np.sin(an * n + 0.9 * s + np.sign(P[..., 2]) * 1.3 + r * 40) * sst(-0.02, 0.03, u) * sst(0.03, 0.07, np.abs(P[..., 2]))
    return o
def slouch(P, y0, a=0.0030, h=0.026, f=300.0):   # 밑단 위에 잡히는 가로 주름(옆구리가 깊어요)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; an = np.arctan2(x, z); return a * np.exp(-((y - y0) / h) ** 2) * np.sin(y * f + 1.5 * np.sin(an * 2 + 0.5) + 0.8 * np.sin(an * 3 + 2)) * (0.30 + 0.70 * np.abs(np.sin(an)) ** 1.5)
def creases(q, a=0.0036, cuff=None):   # 팔꿈치 안쪽과 소맷부리 위의 주름
    x, y, z = q; an = np.arctan2(x, z); o = a * np.exp(-((y + ELB) / 0.026) ** 2) * np.sin(y * 290 + 1.7 * np.sin(an + 0.6)) * (0.45 + 0.55 * np.cos(an))
    if cuff: o = o + a * 0.75 * np.exp(-((y - cuff) / 0.015) ** 2) * np.sin(y * 300 + 1.5 * np.sin(an * 2 + 1.1))
    return o
class Top:
    """몸통 + 두 소매. hem: 밑단 높이(새 몸매), cuff/hemw: 소맷부리·밑단 단의 너비, k: 어깨와 소매가 섞이는 너비"""
    def __init__(s, body, zs, arm, hem, v, lo=None, hi=None, k=0.036, hemw=0.016, cuffw=0.014, roll=0.0022, seam=0.0015, fold=1.0, disp=None, abump=None, tuck=None, arms=True, aoff=0.0, boff=0.0, hollow=0.0085, cuffroll=None):
        global REST; REST = RESTS[arm]; W_ = SX + 0.26 * math.sin(REST) + 0.075; lo = lo or (-W_, hem - 0.016, -0.205); hi = hi or (W_, 0.79, 0.205); G = Grid(lo, hi, v); _, P = G.box(lo, hi); s.G = G; dB, yo = prof(P, body, zs, v, boff); y = P[..., 1]; s.P = P
        fl = sst(0.62, 0.55, y); t = dB - slouch(P, hem + hemw + 0.024, 0.0028 * fold) - (pulls(P) * fold if arms else 0); dS = np.full(dB.shape, 0.5); q = None; d = dB.copy(); cut = np.full(dB.shape, 9.0)
        if arms:
            for sd in (-1, 1):
                e, q, L, rE = sleeve(P, sd, arm, v, aoff, abump); m = (P[..., 0] * sd > 0); cr = roll if cuffroll is None else cuffroll
                e = e - np.where(m, creases(q, 0.0030 * fold, -L + cuffw + 0.020 if L > 0.15 else None) * sst(-L + cuffw - 0.001, -L + cuffw + 0.008, q[1]), 0)
                e = e - cr * sst(-L + cuffw + 0.0012, -L + cuffw - 0.0012, q[1]) + 0.0016 * GR(q[1] + L - cuffw, 0.0016)
                rim = np.stack([e + 0.004, (-L - q[1]) + 0.004], -1); e2 = np.linalg.norm(np.maximum(rim, 0), axis=-1) + np.minimum(rim.max(-1), 0) - 0.004; e = np.where(q[1] < -L + 0.03, e2, e)
                h = np.hypot(q[0], q[2]) - (rE - hollow); cut = np.where(m, np.minimum(cut, np.maximum(h, q[1] + L - 0.016)), cut); dS = np.where(m, e, dS)
            s.sm = dS; None
        if disp is not None: t = t - disp(P, yo, dB, dS)
        t = t - roll * sst(hem + hemw + 0.0012, hem + hemw - 0.0012, y) + (0.0016 * GR(y - hem - hemw, 0.0016) if hemw else 0)
        rim = np.stack([t + 0.004, (hem - y) + 0.004], -1); e2 = np.linalg.norm(np.maximum(rim, 0), axis=-1) + np.minimum(rim.max(-1), 0) - 0.004; t = np.where(y < hem + 0.03, e2, t)
        if hollow: t = np.maximum(t, -np.maximum(dB + hollow + 0.002, y - hem - 0.020))      # 밑단 속은 비워요
        d = smin(t, dS, k) + seam * GR(dB - dS, 0.0017) * sst(0.60, 0.635, y); d = np.maximum(d, -cut)      # 진동 둘레 바느질 골(겨드랑이 밑은 접혀서 안 보여요)
        s.rest = REST; s.hem = hem; s.dB, s.dS = dB, dS; G.f[...] = d.astype(np.float32); s.v = v
    def part(s, name, tris, span=(0.006, 0.014, 0.028, 0.045), k=1.0, keep=None, w0=0.020, rest=1.0):
        G = s.G; V, F, N = finish(G, tris, False)
        if keep is not None: F = F[keep(V[F].mean(1))]; use = np.unique(F); re = np.full(len(V), -1); re[use] = np.arange(len(use)); V, N, F = V[use], N[use], re[F]
        o = np.zeros(len(V)); w = 1.0
        for h in span: o += w * np.clip((h - G.at(V + N * h)) / h, 0, 1); w *= 0.62
        o += 0.9 * np.clip(0.5 - 0, 0, 1) * 0      # (머리와 팔이 드리우는 그늘은 avatar.js 가 입힐 때 더해요)
        global REST; REST = s.rest; b, a = G.at(V, s.dB.astype(np.float32)), G.at(V, s.dS.astype(np.float32)); sd = np.where(V[:, 0] > 0, 1, -1); yq = np.where(sd > 0, armq(V, 1)[1], armq(V, -1)[1]); wb = mix(w0, 0.0055, sst(0.025, 0.070, -yq)); W = sst(-wb, wb, b - a); E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
        for _ in range(3): q = np.zeros(len(V)); c = np.zeros(len(V)); np.add.at(q, E[:, 0], W[E[:, 1]]); np.add.at(c, E[:, 0], 1); np.add.at(q, E[:, 1], W[E[:, 0]]); np.add.at(c, E[:, 1], 1); W = 0.5 * W + 0.5 * q / np.maximum(c, 1)
        K = sst(-ELB + 0.034, -ELB - 0.032, yq); return (name, V, F, N, dict(occ=u8(np.clip(o * 0.42 * k, 0, 0.9)), sw=np.stack([u8(W * rest), u8(K)], 1)))
HEM = 0.392
def crew(P, yo):   # 목둘레가 안으로 오목하게
    return 0
def make_tee(v): save("topTee", [Top(TORSO, 0.78, "short", HEM, v, hemw=0.014, cuffw=0.013).part("top", 7200)])
def make_long(v): save("topLong", [Top(TORSO, 0.78, "long", HEM, v, hemw=0.016, cuffw=0.0245).part("top", 8200)])
def pocket(P, yo, dB, dS):   # 캥거루 주머니: 가운데가 이어진 한 장, 양옆은 손이 들어가는 비스듬한 입구
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; top, bot = 0.518, 0.432; side = 0.088 - 0.034 * sst(bot + 0.018, top, y); m = np.maximum(np.maximum(x - side, y - top), bot - y); lip = GR(m + 0.0035, 0.0028); return (0.0060 * sst(0.0016, -0.0016, m) + 0.0022 * lip - 0.0012 * GR(m + 0.0085, 0.0012)) * (z > 0.03)
def make_hoodie(v): save("topHoodie", [Top(HOODIE, 0.80, "wide", HEM - 0.004, v, hemw=0.030, cuffw=0.0275, roll=-0.0022, cuffroll=0.0, k=0.042, fold=1.15, disp=pocket).part("top", 9200)])
def make_jumper(v):
    def line(P, yo, dB, dS): x, y, z = P[..., 0], P[..., 1], P[..., 2]; return (0.0020 * sst(0.0195, 0.0165, np.abs(x - 0.004)) - 0.0014 * GR(np.abs(x - 0.004) - 0.0185, 0.0014)) * (z > 0.02) * sst(0.425, 0.43, y)      # 앞단
    save("topJumper", [Top(HOODIE, 0.80, "wide", HEM - 0.004, v, hemw=0.030, cuffw=0.0275, roll=-0.0022, cuffroll=0.0, k=0.042, fold=1.05, disp=line, seam=0.0019).part("top", 8600)])
def make_jeogori(v):
    def hemline(P, yo, dB, dS): return 0
    T = Top(JEOGORI, 0.80, "han", fy(0.605), v, hemw=0.0, cuffw=0.0, roll=0.0, k=0.040, fold=0.75, seam=0.0011, lo=(-0.42, 0.44, -0.205), hi=(0.42, 0.79, 0.205), hollow=0.007); save("topJeogori", [T.part("top", 7600)])
def make_coat(v):
    T = Top(COAT, 0.82, "han", fy(0.475), v, hemw=0.0, cuffw=0.0, roll=0.0, k=0.040, fold=0.55, seam=0.0011, lo=(-0.42, 0.36, -0.215), hi=(0.42, 0.79, 0.215), hollow=0.007); save("topCoat", [T.part("top", 7600)])
def make_jacket(v):
    def tail(P, yo, dB, dS):   # 앞이 여며진 자락과 뒤트임
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; f = (z > 0.02) * (0.0018 * sst(-0.0165, -0.0185, -x - 0.0) * 0 + 0.0020 * sst(0.0175, 0.0150, -(x + 0.0)) * (x > -0.0175) * (x < 0.0) - 0.0015 * GR(x + 0.0165, 0.0013)) * sst(0.60, 0.585, y); b = (z < -0.02) * (-0.0022 * GR(x, 0.0018)) * sst(0.47, 0.455, y); return f + b - 0.0022 * np.exp(-((y - 0.505) / 0.03) ** 2)
    T = Top(JACKET, 0.80, "jacket", fy(0.372), v, hemw=0.0, cuffw=0.0, roll=0.0, k=0.030, fold=0.55, seam=0.0019, lo=(-0.36, 0.292, -0.225), hi=(0.36, 0.79, 0.225), disp=tail, hollow=0.008); save("topJacket", [T.part("top", 8600)])
def quilt(y, an, p, ph=0.0):   # 누빈 줄 사이가 볼록, 줄 가까이는 잔주름
    t = (y + ph) / p; f = np.abs(np.sin(PI * t)); return 0.0115 * (f ** 0.62 - 0.55) + 0.0016 * np.sin(an * 34 + 3 * np.sin(np.floor(t) * 2.1)) * (1 - f) ** 1.5 * f ** 0.25 * 1.6 + 0.0011 * np.sin(an * 17 + np.floor(t) * 1.7) * f
def make_puffer(v):
    def q(P, yo, dB, dS): an = np.arctan2(P[..., 0], P[..., 2] / 0.92); zp = (1 - 0.97 * sst(0.0105, 0.0060, np.abs(P[..., 0]))) * 1.0; zp = np.where(P[..., 2] > 0.02, zp, 1.0); return (quilt(P[..., 1], an, 0.0545, -0.396) * sst(0.006, 0.022, dS) * zp + np.where(P[..., 2] > 0.02, 0.0030 * sst(0.0052, 0.0034, np.abs(P[..., 0])), 0)) * sst(0.742, 0.722, P[..., 1])
    def ab(x, y, z): return quilt(y, np.arctan2(x, z), 0.0520, 0.208) * 0.86 * sst(-0.2085, -0.2045, y)
    T = Top(PUFF, 0.84, "puff", fy(0.452), v, hemw=0.0, cuffw=0.0, roll=0.0, k=0.022, fold=0.12, seam=0.0, disp=q, abump=ab, lo=(-0.39, 0.37, -0.23), hi=(0.39, 0.80, 0.23), hollow=0.012); G, P = T.G, T.P
    a = np.arctan2(P[..., 0], P[..., 2]); yc = 0.747; R = np.hypot(P[..., 0], P[..., 2] * 1.06); tor = np.hypot(R - 0.083, (P[..., 1] - yc) * 0.86) - 0.0265 - 0.0011 * np.sin(a * 26); G.f[...] = smin(G.f, tor.astype(np.float32), 0.006); save("topPuffer", [T.part("top", 10500)])      # 높은 목깃
def make_vest(v):   # 교복 조끼: 앞은 V 로 깊게, 소매 구멍은 둥글게
    T = Top(TORSO, 0.78, "long", HEM - 0.002, v, hemw=0.020, cuffw=0.02, roll=-0.0016, boff=0.0048, aoff=-0.004, fold=0.55, seam=0.0, k=0.030); G, P = T.G, T.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    ve = np.where(z > 0, (y - 0.588) - np.abs(x) * 1.62, (y - 0.742)); hole = (T.dB - T.dS) + 0.013; cut = np.maximum(ve * 0.52, hole); inner = prof(P, TORSO, 0.78, v, -0.004)[0]; d = G.f - 0.0022 * sst(0.0125, 0.0095, -cut) + 0.0012 * GR(cut + 0.0115, 0.0013); q = np.stack([d + 0.003, cut + 0.003], -1); d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 0.003; G.f[...] = np.maximum(d, -inner).astype(np.float32); T.cut = cut; save("topVest", [T.part("top", 6400, keep=lambda C: G.at(C, inner.astype(np.float32)) > 0.0012, rest=0.55)])
def make_vestx(v):   # 탐험대 조끼: 앞이 지퍼로 열리는 얇은 조끼, 주머니 넷
    def pk(P, yo, dB, dS):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; o = np.zeros(x.shape)
        for cx, cy, w, h in ((-0.080, 0.478, 0.031, 0.026), (0.080, 0.478, 0.031, 0.026), (-0.077, 0.592, 0.023, 0.018)):
            m = np.maximum(np.abs(x - cx) - w, np.abs(y - cy) - h); o = o + 0.0055 * sst(0.0012, -0.0012, m); fl = np.maximum(np.abs(x - cx) - w - 0.0015, np.abs(y - cy - h * 0.72) - h * 0.34); o = o + 0.0028 * sst(0.001, -0.001, fl)
        return (o - 0.0020 * GR(x, 0.0016)) * (z > 0.03)
    T = Top(TORSO, 0.78, "short", HEM - 0.002, v, hemw=0.012, cuffw=0.02, roll=0.0, boff=0.0060, aoff=-0.004, fold=0.5, seam=0.0, k=0.030, disp=pk); G, P = T.G, T.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    ve = np.where(z > 0, (y - 0.672) - np.abs(x) * 0.98, (y - 0.742)); cut = np.maximum(ve * 0.7, (T.dB - T.dS) + 0.011); inner = prof(P, TORSO, 0.78, v, -0.004)[0]; d = G.f - 0.0018 * sst(0.0085, 0.0065, -cut) + 0.0010 * GR(cut + 0.0075, 0.0012); q = np.stack([d + 0.003, cut + 0.003], -1); d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - 0.003; G.f[...] = np.maximum(d, -inner).astype(np.float32); save("topVestx", [T.part("top", 7800, keep=lambda C: G.at(C, inner.astype(np.float32)) > 0.0012, rest=0.5)])
def make_hood(v):   # 등에 늘어진 모자: 목을 감싼 도톰한 테가 뒤로 가며 주머니처럼 처져요
    lo, hi = (-0.145, 0.60, -0.235), (0.145, 0.80, 0.125); G = Grid(lo, hi, v); _, P = G.box(lo, hi); x, y, z = P[..., 0], P[..., 1], P[..., 2]; a = np.arctan2(x, z); bk = sst(0.9, 2.6, np.abs(a))
    R = np.hypot(x, z * 1.02); yc = 0.741 + 0.004 * bk; rc = 0.0845 + 0.016 * bk; tube = np.hypot(R - rc, (y - yc) * mix(1.0, 0.82, bk)) - mix(0.0175, 0.027, bk) - 0.0016 * np.sin(a * 9 + 1.0) * bk
    bag = ellip(P, (0, 0.706, -0.118), (0.108, 0.056, 0.058)); bag = smin(bag, ellip(P, (0, 0.668, -0.140), (0.070, 0.048, 0.040)), 0.05); bag = bag - 0.0030 * np.sin(y * 150 + 2.2 * np.cos(x * 22) + 0.5) * sst(0.70, 0.66, y) * sst(-0.10, -0.15, z) + 0.0016 * GR(x, 0.0018) * (z < -0.1)
    d = smin(tube, bag, 0.034); hol = ellip(P, (0, 0.768, -0.084), (0.080, 0.050, 0.056)); d = np.maximum(d, -hol - 0.0); d = np.maximum(d, -(np.hypot(x, z * 1.02) - 0.058)); G.f[...] = nrm(d, v).astype(np.float32); V, F, N = finish(G, 4200, False); o = np.zeros(len(V)); w = 1.0
    for h in (0.006, 0.014, 0.028, 0.045): o += w * np.clip((h - G.at(V + N * h)) / h, 0, 1); w *= 0.62
    save("topHood", [("hood", V, F, N, dict(occ=u8(np.clip(o * 0.42, 0, 0.9))))])
def main(a):
    v = 0.0024
    if "--vox" in a: i = a.index("--vox"); v = float(a[i + 1]) / 1000; a = a[:i] + a[i + 2:]
    A.AGG = 4
    for n in a: globals()["make_" + n](v)
if __name__ == "__main__": main(sys.argv[1:])
