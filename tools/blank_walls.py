"""창 하나 없이 길을 향해 선 큰 민벽을 찾아요: 걸을 수 있는 자리에서 눈높이로 광선을 쏘아 벽을 모으고, 벽마다 촘촘히 재어 정말 비었는지 봐요.
python3 blank_walls.py 자리.json 나갈.json a.bin [b.bin …]   (bin 은 glb_dump.mjs 로 푼 세모 목록)   → [[ax, az, bx, bz, nx, nz, 바닥y, 꼭대기y, [r,g,b,a]], …]"""
import sys, json, math, numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
pts = np.array(json.load(open(sys.argv[1])), np.float32)[:, [0, 2, 1]]; T, C, N, off = [], [], [], 0; bad = []
for f in sys.argv[3:]:
    t = np.fromfile(f, np.float32).reshape(-1, 3, 3); T.append(t); C.append(np.fromfile(f + ".col", np.uint8).reshape(-1, 4)); L = json.load(open(f + ".json")); b = np.zeros(len(t), bool)
    for nm, mt, o, k in L: b[o:o + k] = "facade" in mt or "glass" in mt or "detail" in nm or "fine" in nm
    bad.append(b)
T = np.concatenate(T); C = np.concatenate(C); bad = np.concatenate(bad); sc = rs.EmbreeScene(); TriangleMesh(sc, T.copy()); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; nn = np.cross(e1, e2); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
def cast(o, d, far=1e6): r = sc.run(np.asarray(o, np.float32), np.asarray(d, np.float32), np.full(len(o), far, np.float32), output=1); return r["primID"], r["tfar"]
an = np.arange(24) * 2 * math.pi / 24; D = np.stack([np.cos(an), 0 * an, np.sin(an)], 1); G = {}
for h in (1.5, 3.4):
    o = np.repeat(pts + [0, h, 0], 24, 0); d = np.tile(D, (len(pts), 1)); p, t = cast(o, d, 16.0); ok = (p >= 0); ok[ok] &= (np.abs(nn[p[ok], 1]) < .12) & ~bad[p[ok]]
    H = o[ok] + d[ok] * t[ok, None]; n = nn[p[ok]][:, [0, 2]]; n /= np.linalg.norm(n, axis=1, keepdims=True); n = np.where((n * d[ok][:, [0, 2]]).sum(1, keepdims=True) > 0, -n, n); gy = o[ok][:, 1] - h
    for q, m, g in zip(H, n, gy): a = math.atan2(m[1], m[0]); G.setdefault((round(math.degrees(a) / 3), round((q[0] * m[0] + q[2] * m[1]) / .12)), []).append((q[0], q[1], q[2], m[0], m[1], g))
print("벽 무리", len(G)); out = []
for v in G.values():
    v = np.array(v); n = v[:, 3:5].mean(0); n /= np.linalg.norm(n); u = np.array([-n[1], n[0]]); c = (v[:, 0] * n[0] + v[:, 2] * n[1]).mean(); s = v[:, 0] * u[0] + v[:, 2] * u[1]; o_ = np.argsort(s); s, g = s[o_], v[o_, 5]
    cut = np.r_[0, np.where(np.diff(s) > 3.0)[0] + 1, len(s)]
    for i, j in zip(cut[:-1], cut[1:]):
        s0, s1, y0 = s[i] - 6, s[j - 1] + 6, float(np.median(g[i:j])); S = np.arange(s0, s1, .4); Y = np.arange(y0 - 2.6, y0 + 11, .4)
        P = lambda ss, off_: np.stack([n[0] * (c + off_) + u[0] * ss, n[1] * (c + off_) + u[1] * ss], 1)
        ss, yy = np.meshgrid(S, Y); w = P(ss.ravel(), .8); o3 = np.stack([w[:, 0], yy.ravel(), w[:, 1]], 1); d3 = np.tile([-n[0], 0, -n[1]], (len(o3), 1)); p, t = cast(o3, d3, 1.6); fl = (p >= 0) & (np.abs(t - .8) < .035); fl[fl] &= ~bad[p[fl]] & (np.abs(nn[p[fl], 1]) < .12); F = fl.reshape(ss.shape); PI = p.reshape(ss.shape)
        w2 = P(S, .55); gp, gt = cast(np.stack([w2[:, 0], np.full(len(S), y0 + 2.2), w2[:, 1]], 1), np.tile([0, -1.0, 0], (len(S), 1)), 9.0); gy = np.where(gp >= 0, y0 + 2.2 - gt, np.nan)
        hi = np.zeros(len(S))                                                    # 칸마다: 땅 위 .6 m 부터 끊김 없이 빈 벽이 어디까지 이어지나
        for k in range(len(S)):
            if gy[k] != gy[k]: continue
            r = [q for q in range(len(Y)) if Y[q] > gy[k] + .5]; top = None
            for q in r:
                if not F[q, k]: break
                top = Y[q] + .2
            hi[k] = (top - gy[k]) if top else 0
        k = 0
        while k < len(S):
            if hi[k] < 2.7: k += 1; continue
            e = k
            while e + 1 < len(S) and hi[e + 1] >= 2.7 and abs(gy[e + 1] - gy[e]) < .5: e += 1
            if S[e] - S[k] >= 3.2:
                a, b = P(np.array([S[k] - .1, S[e] + .1]), 0); tp = float(np.min(hi[k:e + 1] + gy[k:e + 1])); m_ = PI[len(Y) // 2 - 1, (k + e) // 2]; m_ = m_ if m_ >= 0 else PI[:, (k + e) // 2].max()
                out.append([*map(float, (*a, *b, *n)), float(np.max(gy[k:e + 1])), tp, [int(q) for q in C[m_]]])
            k = e + 1
R = []
for q in sorted(out, key=lambda q: -math.hypot(q[2] - q[0], q[3] - q[1])):
    a, b = np.array(q[:2]), np.array(q[2:4]); L = np.linalg.norm(b - a); u = (b - a) / L
    if any(q[4] * r[4] + q[5] * r[5] > .95 and abs(np.dot(a - np.array(r[:2]), r[4:6])) < .3 and min(L, np.dot(np.array(r[2:4]) - a, u) if np.dot(np.array(r[2:4]) - np.array(r[:2]), u) > 0 else np.dot(np.array(r[:2]) - a, u)) - max(0, min(np.dot(np.array(r[:2]) - a, u), np.dot(np.array(r[2:4]) - a, u))) > .5 for r in R): continue
    R.append([round(v, 3) if not isinstance(v, list) else v for v in q])
json.dump(R, open(sys.argv[2], "w"), separators=(",", ":")); print("민벽", len(R), "모두", round(sum(math.hypot(q[2] - q[0], q[3] - q[1]) for q in R)), "m"); print([[round(v) for v in q[:4]] + [round(q[7] - q[6], 1)] + q[8] for q in R[:14]])
