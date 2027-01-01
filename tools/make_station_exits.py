"""역마다 실제 출구 번호와 자리 → data/station-exits.js: python3 -B tools/make_station_exits.py
자리와 번호: OpenStreetMap 의 지하철 출입구(railway=subway_entrance·train_station_entrance, 2027-01-02 내려받음 → tools/data/osm_exits.txt, "위도 −37, 경도 −126 을 10만 배,번호").
번호 맞춤: 카카오맵 역 안내의 출구 목록과 하나하나 견줘 같은 것만 넣었어요(아래 KAKAO). 번호와 자리의 짝은 열다섯 역을 지도에서 눈으로 견줬어요.
둘 중 한쪽에만 있거나 어긋나는 출구는 넣지 않거나(부평 8·17번, 인천대입구 3번), 지도에서 다른 출구 자리를 기준으로 재서 넣고 어림으로 적었어요(FIT).
역 번호를 확인하지 못한 역(인천공항 터미널·자기부상철도·월미바다열차)은 빼요 → 게임에서는 '북쪽·남쪽'으로만 알려 줘요."""
import json, math, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
KAKAO = {n: r.split() for n, r in (l.split(": ") for l in """인천: 1 2 3
동인천: 1 2 3 4
도원: 1 2 3
제물포: 1 2
도화: 1 2 3 4
주안: 1 2 3 4 5 6
간석: 1 2
동암: 1 2
백운: 1 2 3
부평: 1 2 3 4 5 6 7
부개: 1 2
송내: 1 2 3
송도달빛축제공원: 1 2 3 4
국제업무지구: 1 2 3 5
센트럴파크: 1 2 3 4
인천대입구: 1 2 4 5
지식정보단지: 1 2 3 4
테크노파크: 1 2 3 4
캠퍼스타운: 1 2 3 4
동막: 1 2 3 4
동춘: 1 2 3 4 5 6
원인재: 1 2 3 4 5 6
신연수: 1 2 3 4
선학: 1 2 3 4
문학경기장: 1 2
인천터미널: 1 2 3 4 5 6
예술회관: 1 2 3 4 5 6 7 8 9 10 11
인천시청: 1 2 3 4 5 6 7 8 9
간석오거리: 1 2 3 4 5 6 7 8 9
부평삼거리: 1 2 3 4
동수: 1 2 3 4
부평시장: 1 2 3 4
부평구청: 1 2 3 4 5 6 7 8 9
갈산: 1 2 3 4
작전: 1 2 3 4 5 6 7 8
경인교대입구: 1 2 3 4 5 6
계산: 1 2 3 4 5 6
임학: 1 2 3 4
박촌: 1 2 3 4
귤현: 1
계양: 1
아라: 1 2 3 4 5 6 7 8
신검단중앙: 1 2 3 4
검단호수공원: 1 2 3 4
운연: 1
인천대공원: 1 2 3
남동구청: 1 2 3 4
만수: 1 2 3 4
모래내시장: 1 2 3 4
석천사거리: 1 2 3 4
석바위시장: 1 2
시민공원: 1 2
주안국가산단: 1 2
가재울: 1 2 3 4
인천가좌: 1 2
서부여성회관: 1 2
석남: 1 2 3 4 5 6 7 8
가정중앙시장: 1 2
가정: 1 2 3 4 5 6 7 8
서해구청: 1 2 3 4
아시아드경기장: 1 2 3 4
검바위: 1 2 3 4
검암: 1 2 3
독정: 1 2 3
완정: 1 2 3 4
마전: 1 2 3
검단사거리: 1 2 3
왕길: 1 2
검단오류: 1 2
신포: 1 2 3 4 5 6
숭의: 1 2 3 4
인하대: 1 2 3 4 5 6 7
송도: 1
연수: 1 2 3 4
남동인더스파크: 1 2
호구포: 1 2
인천논현: 1 2 3 4
소래포구: 1 2
월곶: 1
산곡: 1 2 3 4 5 6 7
굴포천: 1 2 3 4 5 6 7 8
삼산체육관: 1 2 3 4 5
상동: 1 2 3 4 5 6 7 8
공항화물청사: 1 2
운서: 1 2
영종: 1 2
청라국제도시: 1 2""".split("\n"))}
# 지도에서 다른 출구 자리를 기준으로 잰 것(위도, 경도) — 10~30 m 쯤 어긋날 수 있어요
DOOR = {"인천": {"1": (37.47588, 126.61711)}}                                             # 걷는 장면에서 거리사진과 맞춰 둔 진짜 문 자리
FIT = {"부평": {"4": (37.48976, 126.72424)}, "국제업무지구": {"3": (37.40092, 126.62930)}, "지식정보단지": {"1": (37.37795, 126.64523)}, "굴포천": {"7": (37.50754, 126.73158)},
       "석남": {"2": (37.50637, 126.67670), "5": (37.50626, 126.67312), "6": (37.50652, 126.67316)}}
js = "globalThis.window=globalThis;" + open(os.path.join(ROOT, "data", "transit.js"), encoding="utf-8").read() + ";const o={};for(const l of globalThis.INCHEON_GO_TRANSIT.lines)for(const s of l.stations)o[s[0]]??=[s[2],s[1]];process.stdout.write(JSON.stringify(o))"
AT = json.loads(subprocess.run(["node", "-"], input=js, capture_output=True, text=True, check=True).stdout)
D = lambda a, b: math.hypot((a[1] - b[1]) * 88300, (a[0] - b[0]) * 111320)
la, lo = AT["가정"]                                                                     # 가정: 위성사진에서 역 표시를 가운데로 잰 자리(동 m, 북 m)
FIT["가정"] = {k: (la + y / 111320, lo + x / 88300) for k, (x, y) in {"1": (74, 19), "2": (73, -51), "3": (30, -53), "4": (-32, -52), "5": (-107, -37), "6": (-101, 28), "7": (-28, 30), "8": (33, 30)}.items()}
P = sorted({(37 + int(q[0]) / 1e5, 126 + int(q[1]) / 1e5, q[2]) for q in (w.split(",") for w in open(os.path.join(HERE, "data", "osm_exits.txt")).read().split())}); N = {}
for a, b, r in P:
    d, n = min((D((a, b), AT[k]), k) for k in KAKAO)
    if d < 420 and r and not (n == "석남" and r == "2"): N.setdefault(n, {}).setdefault(r, (a, b))
out, miss = {}, []
for n, want in KAKAO.items():
    have = dict(N.get(n, {})); have.update({k: v for k, v in FIT.get(n, {}).items() if k not in have or n == "가정"}); have.update(DOOR.get(n, {})); gone = [k for k in want if k not in have]; miss += [(n, gone)] if gone else []
    out[n] = [[k, round(have[k][1], 5), round(have[k][0], 5), *([1] if k in FIT.get(n, {}) else [])] for k in want if k in have]
print("역", len(out), "출구", sum(map(len, out.values())), "못 찾은 것", miss, "역 이름 밖", [k for k in KAKAO if k not in AT])
body = ",\n".join(f'  "{n}": {json.dumps(v, ensure_ascii=False, separators=(",", ":"))}' for n, v in out.items())
open(os.path.join(ROOT, "data", "station-exits.js"), "w", encoding="utf-8").write("// 역마다 실제 출구 번호와 자리 [번호, 경도, 위도, (1 = 지도에서 어림으로 잰 자리)]. tools/make_station_exits.py 가 만들어요\n// © OpenStreetMap contributors (ODbL) · 번호는 카카오맵 역 안내의 출구 목록과 견줘 맞는 것만 넣었어요(2027-01-02)\nwindow.INCHEON_GO_EXITS = {\n" + body + "\n};\n")
