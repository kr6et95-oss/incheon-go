"""인천국제공항 제1여객터미널을 코드로 만듭니다. (AI 생성 아님)

OpenStreetMap 지도에 보이는 건물 윤곽을 따라 중심선을 잡았습니다: 초승달처럼 휜 본관(길이 약 1km)과
활주로 쪽으로 뻗은 탑승동 두 갈래. 지붕은 가운데가 솟은 둥근 은빛 지붕, 옆면은 유리로 단순하게 표현했습니다.
좌표는 랜드마크 중심 기준 미터(동, 북)이고, 높이는 본관 약 33m 로 잡았습니다.
사용: python3 tools/make_icn_terminal.py assets/icn-terminal/icn-terminal.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); ROOF, ROOF2, GLASS, BASE, RIB = hexcol("#dfe6ea"), hexcol("#c5d0d6"), hexcol("#6fb4c9"), hexcol("#b8c0c4"), hexcol("#f4f7f8")
MAIN = [(327, 65), (225, 55), (102, 25), (-20, -37), (-123, -108), (-215, -210), (-286, -313), (-311, -364)]
PIER_N = [(-41, 40), (-50, 150), (-62, 260), (-72, 362)]
PIER_W = [(-150, -70), (-250, -30), (-360, 30), (-460, 76)]

def resample(pts, step):
    pts = np.array(pts, float); seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1))
    out = np.stack([np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])], 1)
    for _ in range(3): out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return out

def hall(line, width, height, step=18.0, taper=True):
    c = resample(line, step); n = len(c); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.stack([-d[:, 1], d[:, 0]], 1)
    prof = [(-0.5, 0.0), (-0.5, 0.42), (-0.36, 0.72), (-0.18, 0.93), (0, 1.0), (0.18, 0.93), (0.36, 0.72), (0.5, 0.42), (0.5, 0.0)]
    rings = []
    for j in range(n):
        f = 1.0
        if taper:
            e = min(j, n - 1 - j) / 4.0; f = 0.55 + 0.45 * min(1.0, e)
        rings.append([np.array([c[j, 0] + side[j, 0] * u * width * f, v * height * (0.75 + 0.25 * f), -(c[j, 1] + side[j, 1] * u * width * f)]) for u, v in prof])
    for j in range(n - 1):
        for k in range(len(prof) - 1):
            col = GLASS if k in (0, 7) else (ROOF if (j % 2 == 0) else ROOF2)
            m.quad(rings[j][k], rings[j][k + 1], rings[j + 1][k + 1], rings[j + 1][k], col)
        if j % 3 == 0:  # 지붕 갈빗대
            for k in range(1, 7): m.beam(rings[j][k] * [1, 1.01, 1], rings[j][k + 1] * [1, 1.01, 1], 1.6, 1.0, RIB)
    for r in (rings[0], rings[-1]):
        cen = np.mean(r, axis=0)
        for k in range(len(prof) - 1): m.tri(cen, r[k], r[k + 1], GLASS)

hall(MAIN, 125, 33)
hall(PIER_N, 62, 20)
hall(PIER_W, 62, 20)
# 본관 앞(주차장 쪽) 교통센터: 낮고 둥근 유리 지붕
m.cyl((95, 150), 95, 95, 0, 9, BASE, seg=36, top=hexcol("#aeb7bb"))
m.cyl((95, 150), 80, 28, 9, 24, GLASS, seg=36, top=ROOF)
# 관제탑 (높이 약 100m)
m.cyl((250, 190), 6, 5, 0, 82, hexcol("#e6e9ea"), seg=12); m.cyl((250, 190), 9, 11, 82, 90, GLASS, seg=12); m.cyl((250, 190), 11.5, 7, 90, 95, RIB, seg=12); m.cyl((250, 190), 0.6, 0.3, 95, 104, RIB, seg=6)
# 탑승동 옆에 서 있는 비행기와 탑승교 (지도에서 공항임을 알아보기 쉽게)
WHITE, BLUE, NAVY, GREY, ENG = hexcol("#f5f7f8"), hexcol("#4f86c6"), hexcol("#23385c"), hexcol("#9aa4aa"), hexcol("#cfd5d8")
def plane(e, n, head, L=64.0):
    """e, n = 기수 위치(동, 북), head = 기수 방향(라디안, 동쪽 0 · 북쪽 +)."""
    d = np.array([np.cos(head), np.sin(head)]); s_ = np.array([-d[1], d[0]])
    P = lambda u, v, y: np.array([e + d[0] * u + s_[0] * v, y, -(n + d[1] * u + s_[1] * v)])
    y0 = 4.5; R = L * 0.055
    m.beam(P(-2, 0, y0), P(-L * 0.9, 0, y0 + 0.6), R * 2, R * 2, WHITE)                         # 동체
    m.beam(P(0, 0, y0 - 0.3), P(-3, 0, y0), R * 1.4, R * 1.5, WHITE)                            # 기수
    m.beam(P(-L * 0.9, 0, y0 + 0.6), P(-L, 0, y0 + 1.6), R * 1.0, R * 1.2, WHITE)              # 꼬리 끝
    m.beam(P(-4, 0, y0 + R * 0.6), P(-L * 0.85, 0, y0 + R * 0.6 + 0.4), R * 2.05, R * 0.5, BLUE)  # 창문 띠
    for v in (-1, 1):                                                                           # 날개
        m.quad(P(-L * 0.38, v * R, y0 - R * 0.6), P(-L * 0.58, v * R, y0 - R * 0.6), P(-L * 0.68, v * L * 0.48, y0 + 0.8), P(-L * 0.6, v * L * 0.48, y0 + 0.8), GREY)
        ex = P(-L * 0.42, v * L * 0.16, y0 - R * 1.4); ex2 = P(-L * 0.52, v * L * 0.16, y0 - R * 1.4)
        m.beam(ex, ex2, R * 1.1, R * 1.1, ENG)
        m.quad(P(-L * 0.86, v * R * 0.6, y0 + 0.8), P(-L * 0.97, v * R * 0.6, y0 + 1.6), P(-L * 1.0, v * L * 0.18, y0 + 2.6), P(-L * 0.94, v * L * 0.18, y0 + 2.4), GREY)
    m.quad(P(-L * 0.80, 0, y0 + R), P(-L * 0.99, 0, y0 + R + 0.8), P(-L * 1.0, 0, y0 + L * 0.2), P(-L * 0.93, 0, y0 + L * 0.2), NAVY)   # 꼬리 날개
    for u in (-L * 0.08, -L * 0.5):                                                             # 바퀴
        m.box(tuple(P(u, 0, 0)), (1.6, y0 - R, 1.6), NAVY)
def gate_planes(line, side_sign):
    c = resample(line, 1.0); seg_len = np.linalg.norm(np.diff(c, axis=0), axis=1); s_cum = np.concatenate([[0], np.cumsum(seg_len)])
    for t in np.arange(70, s_cum[-1] - 40, 85):
        i = np.searchsorted(s_cum, t); p = c[i]; d = c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]; d /= np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]]) * side_sign
        nose = p + nrm * 40; head = np.arctan2(-nrm[1], -nrm[0])
        plane(nose[0], nose[1], head)
        a = p + nrm * 30; b = p + nrm * 38                                                       # 탑승교
        m.beam((a[0], 6, -a[1]), (b[0], 6, -b[1]), 3.2, 3.0, hexcol("#c9d0d4"))
        m.box((b[0], 0, -b[1]), (1.2, 5, 1.2), GREY)
for ln in (PIER_N, PIER_W):
    gate_planes(ln, 1); gate_planes(ln, -1)
m.save(sys.argv[1] if len(sys.argv) > 1 else "icn-terminal.glb", "icn-terminal")
