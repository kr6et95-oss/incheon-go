# 인천 버스 노선 자료 만들기 (공식 자료): 공공데이터포털 인천광역시 파일 3개 → data/bus.js
#   route-stops.csv  인천광역시_버스노선별 정류장 현황          (노선번호 · 정류소 차례)
#   route-nodes.csv  인천광역시_버스정보관리시스템 노선별경유노드현황 (노선이 지나는 길의 점 차례)
#   nodes.csv        인천광역시_버스정보관리시스템 노드현황        (점·정류소 좌표, 중부원점 TM · EPSG:5181)
# 쓰는 법: python tools/build_bus_gov.py <폴더>     — 세 파일 모두 로그인 없이 내려받을 수 있고, 이용허락 제한이 없어요.
import csv, io, json, math, os, re, sys
D = sys.argv[1]
def rows(name):
    b = open(os.path.join(D, name), "rb").read()
    for enc in ("utf-8-sig", "cp949"):
        try: t = b.decode(enc); break
        except UnicodeDecodeError: continue
    return list(csv.DictReader(io.StringIO(t)))
# 중부원점 TM(GRS80, 원점 38°N 127°E, 200000/500000) → 경위도
A, F = 6378137.0, 1 / 298.257222101; E2 = F * (2 - F); EP2 = E2 / (1 - E2)
def M(lat): return A * ((1 - E2 / 4 - 3 * E2**2 / 64 - 5 * E2**3 / 256) * lat - (3 * E2 / 8 + 3 * E2**2 / 32 + 45 * E2**3 / 1024) * math.sin(2 * lat) + (15 * E2**2 / 256 + 45 * E2**3 / 1024) * math.sin(4 * lat) - (35 * E2**3 / 3072) * math.sin(6 * lat))
M0 = M(math.radians(38))
SHIFT_E, SHIFT_N = 68.1, 305.2   # m
def tm(x, y):
    m = M0 + (y - 500000); mu = m / (A * (1 - E2 / 4 - 3 * E2**2 / 64 - 5 * E2**3 / 256)); e1 = (1 - math.sqrt(1 - E2)) / (1 + math.sqrt(1 - E2))
    p = mu + (3 * e1 / 2 - 27 * e1**3 / 32) * math.sin(2 * mu) + (21 * e1**2 / 16 - 55 * e1**4 / 32) * math.sin(4 * mu) + (151 * e1**3 / 96) * math.sin(6 * mu)
    n = A / math.sqrt(1 - E2 * math.sin(p) ** 2); t = math.tan(p) ** 2; c = EP2 * math.cos(p) ** 2; r = A * (1 - E2) / (1 - E2 * math.sin(p) ** 2) ** 1.5; d = (x - 200000) / n
    lat = p - (n * math.tan(p) / r) * (d * d / 2 - (5 + 3 * t + 10 * c - 4 * c * c - 9 * EP2) * d**4 / 24 + (61 + 90 * t + 298 * c + 45 * t * t - 252 * EP2 - 3 * c * c) * d**6 / 720)
    lon = math.radians(127) + (d - (1 + 2 * t + c) * d**3 / 6 + (5 - 2 * c + 28 * t - 3 * c * c + 8 * EP2 + 24 * t * t) * d**5 / 120) / math.cos(p)
    # 이 자료의 좌표는 옛 측지계(베셀) 기준이라 세계측지계와 일정하게 어긋나요 → OpenStreetMap 정류장 4천여 곳과 견주어 구한 값만큼 옮겨요(인천 안에서 오차 10 m 안팎)
    lat = math.degrees(lat) + SHIFT_N / 111320; lon = math.degrees(lon) + SHIFT_E / (111320 * math.cos(math.radians(lat)))
    return [round(lon, 5), round(lat, 5)]
K = math.cos(math.radians(37.5))
def dist(a, b): return math.hypot((a[0] - b[0]) * K, a[1] - b[1]) * 111320
def simplify(pts, tol):
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        i0, i1 = st.pop()
        if i1 - i0 < 2: continue
        ax, ay, bx, by = pts[i0][0] * K, pts[i0][1], pts[i1][0] * K, pts[i1][1]; L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-18; best, bi = 0, 0
        for i in range(i0 + 1, i1):
            px, py = pts[i][0] * K, pts[i][1]; t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2)); dd = math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)) * 111320
            if dd > best: best, bi = dd, i
        if best > tol: keep[bi] = True; st += [(i0, bi), (bi, i1)]
    return [p for p, k in zip(pts, keep) if k]
node = {}
for r in rows("nodes.csv"):
    try: x, y = float(r["X좌표"]), float(r["Y좌표"])
    except (ValueError, KeyError): continue
    if 100000 < x < 260000 and 380000 < y < 520000: node[r["노드아이디"]] = tm(x, y)
stops, path = {}, {}
for r in rows("route-stops.csv"): stops.setdefault((r["노선번호"].strip(), r["노선아이디"]), []).append((int(r["순번"]), r["정류소명"].strip(), r["정류소아이디"], r["상_하행"].strip()))
for r in rows("route-nodes.csv"): path.setdefault(r["노선아이디"], []).append((int(r["경로순번"]), r["노드아이디"]))
def kind(ref):   # 인천시 시내버스 유형별 색(광역 빨강 · 간선 파랑 · 지선/순환 초록 · 급행간선 보라)을 번호 모양으로 어림해요
    if re.match(r"^(M\d|\d{4})", ref): return "red"
    if "급행" in ref or re.match(r"^9\d$", ref): return "purple"
    if re.match(r"^[5-7]\d\d", ref) or re.search(r"[가-힣]", ref): return "green"
    return "blue"
out, miss = [], 0
for (ref, rid), ss in stops.items():
    # 원본 파일에서 '16-1' 같은 번호가 날짜('01월 16일')로 바뀌어 있어요 — 되돌려요
    m = re.match(r"^(\d\d)월 (\d\d)일$", ref)
    if m: a, b = int(m.group(1)), int(m.group(2)); ref = f"{b}-{a}" if b > 12 else f"{a}-{b}"
    m = re.match(r"^Jan-(\d\d)$", ref)   # '43-1' 처럼 날이 31을 넘는 번호는 'Jan-43'(1943년 1월)으로 바뀌어 있어요
    if m: ref = f"{m.group(1)}-1"
    ss.sort(); st = []
    for _, nm, sid, _ in ss:
        p = node.get(sid)
        if not p: miss += 1; continue
        if st and st[-1][0] == nm and dist(st[-1][1:], p) < 30: continue
        st.append([nm, p[0], p[1]])
    pts = [node[n] for _, n in sorted(path.get(rid, [])) if n in node] or [s[1:] for s in st]
    segs, cur = [], []
    for p in pts:   # 좌표가 튀는 곳(자료 빈 곳)은 선을 끊어요
        if cur and dist(cur[-1], p) > 2500: segs.append(cur); cur = []
        if not cur or cur[-1] != p: cur.append(p)
    if cur: segs.append(cur)
    segs = [simplify(s, 7) for s in segs if len(s) > 1]
    if len(st) < 2 or not segs: continue
    turn = next((i for i, x in enumerate(ss) if x[3] != ss[0][3]), None)   # 돌아오는 방향이 시작되는 곳 = 종점
    out.append({"ref": ref, "kind": kind(ref), "from": st[0][0], "to": (ss[turn - 1][1] if turn else st[-1][0]), "stops": st, "paths": segs})
def key(o):
    m = re.match(r"^(\D*)(\d+)", o["ref"]); return (0 if o["ref"][0].isdigit() else 1, int(m.group(2)) if m else 0, o["ref"])
out.sort(key=key)
js = "// INCHEON GO! — 인천 버스 노선 자료 (노선도 화면의 '버스' — 처음 열 때만 불러와요)\n// 자료: 인천광역시(공공데이터포털) 버스노선별 정류장 현황 · 버스정보관리시스템 노드현황 · 노선별경유노드현황. tools/build_bus_gov.py 로 만들어요 — 손으로 고치지 마세요.\n// stops: [정류장 이름, 경도, 위도] (기점부터 종점을 돌아 다시 오는 차례) · paths: 길을 따라가는 선 조각들\nwindow.INCHEON_GO_BUS = { source: \"인천광역시 공공데이터\", routes: [\n"
for o in out: js += json.dumps(o, ensure_ascii=False, separators=(",", ":")) + ",\n"
js += "] };\n"
# 여기서 만든 것은 정류장 순서와 굵은 길(교차로 점)까지예요. 실제 찻길 모양은 tools/build_bus_roads.py 가 이 파일을 받아 data/bus.js 로 만들어요.
open(sys.argv[2] if len(sys.argv) > 2 else "tools/ref/_scratch/bus-coarse.js", "w", encoding="utf-8").write(js)
print(len(out), "노선 /", len(stops), "· 좌표 없는 정류소", miss, "·", len(js.encode()), "bytes", file=sys.stderr)
