"""거리 사진(카카오맵 로드뷰)을 눈으로 보고 적은 건물 겉모습 기록을 모아 data/looks_<이름>.json 으로 정리해요.
사진은 저장하지 않아요. 적는 것은 벽 색·재료·창 모양·간판 빛깔·층수뿐이에요(사람 이름·전화번호는 버려요).
쓰는 법: python3 looks.py <이름> <기록.jsonl …>
"""
import json, math, os, re, sys, collections
from shapely.geometry import Polygon
import real_town as RT
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda n: os.path.join(HERE, "data", n); HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
MATS = {"brick", "tile", "stone", "stucco", "panel", "metal", "wood", "glass", "pebble"}
BAD = re.compile(r"노래|주점|호프|맥주|소주|술|모텔|여관|유흥|단란|\bBAR\b|\bbar\b|비어|포차|마사지|안마|사주|궁합|\d{3,4}[- ]?\d{4}|임대|매매|주차")
COLW = {"검은": "#2a2c2e", "검푸른": "#2c3540", "짙은": "#3c3a38", "흰": "#eceae2", "초록": "#3f7d4a", "은색": "#b9bec1", "회색": "#8f9496", "빨간": "#b8302a", "붉은": "#8e4034", "파란": "#2f5fa8", "남색": "#27355e", "갈색": "#6e4a36", "밤색": "#54342a", "베이지": "#d6c8a8", "크림색": "#e2d8bc", "노란": "#e2c04a", "청록": "#3f8f8a", "주황": "#d87a34"}
def tags(t):
    """특징 글(note)에서 건물 도구가 만들 수 있는 것만 짧은 표로: 필로티·셔터·층 사이 띠·옥상 난간·담쟁이·1층 긴 처마·화분"""
    k = {}; col = lambda w: next((c for n, c in COLW.items() if n in w), None)
    if "필로티" in t: k["pil"] = 1
    m = re.search(r"셔터\s*(\d)칸", t); "셔터" in t and k.update(shut=int(m[1]) if m else 1)
    m = re.search(r"(?:층마다|층 사이(?:마다)?)[^,.]{0,10}?(\S*)\s*(?:돌띠|띠)(?!창)", t); m and k.update(band=col(m[0]) or "#d8d4c8")
    m = re.search(r"꼭대기[^,.]{0,6}?(\S+)\s*띠", t); m and k.update(cap=col(m[0]) or "#e4e2da")
    m = re.search(r"옥상[^,.]{0,12}난간", t); m and "띠" not in m[0] and k.update(rail=col(m[0]) or "#9aa0a2")
    if "담쟁이" in t: k["ivy"] = 1
    m = re.search(r"1층[^,.]{0,16}?(?:긴|이어진|납작|골판)[^,.]{0,4}처마", t); m and k.update(eave=col(m[0]) or "#8f9698")
    if "화분" in t: k["pot"] = 1
    m = re.search(r"(\S+)\s*(?:쇠창살|창살)", t); m and k.update(gril=col(m[0]) or "#d9dcdc")
    if "발코니" in t or "베란다" in t: k["balc"] = 1
    return k
def street_more(q, nt):
    """길 자리 하나의 덧붙임 표: 보도 색(wc), 가로수 종류(tr), 가로등(lp), 한쪽 색칠 보행로(hx = [색, 쪽]), 고원 건널목(cw), 볼라드(bl)"""
    k = {}
    if HEX.match(q.get("wcol") or "") and q.get("walk") in ("both", "one"): k["wc"] = q["wcol"]
    k["tr"] = "plane" if re.search("플라타너스|버즘", nt) else "ginkgo" if "은행나무" in nt else "zelkova" if "느티" in nt else ""
    k["lp"] = "wood" if re.search("나무무늬(아래기둥의)?가로등", nt) else "purple" if "자주색가로등" in nt else "twin" if re.search("두갈래옛날식가로등|두갈래(장식|옛)", nt) else "lantern" if re.search("등갓", nt) else "basket" if "꽃바구니" in nt else "black" if re.search("검은(장식)?가로등", nt) else ""
    m = re.search(r"(하늘색|초록)(?:육각)?벌집무늬", nt)
    if m: d = re.search(r"(동|서|남|북)(?:쪽|측)?(?:은|에|에는)?(?:하늘색|초록)", nt); k["hx"] = ["#7ec4d8" if m[1] == "하늘색" else "#3f9470", d[1] if d else "동"]
    if re.search("고원(식)?건널목", nt): k["cw"] = 1
    if re.search("(파랑|남색|파란)[^,.]{0,6}볼라드", nt): k["bl"] = "#2a4a8a"
    elif "볼라드" in nt: k["bl"] = "#2b2d30"
    return {a: b for a, b in k.items() if b}
def main():
    key = sys.argv[1]; J = json.load(open(D(f"real_{key}.json"), encoding="utf-8"))["b"]; B, ST, AT = {}, [], []; n = 0
    for f in sys.argv[2:]:
        for l in open(f, encoding="utf-8"):
            l = l.strip()
            if not l: continue
            try: q = json.loads(l)
            except ValueError: print("버린 줄", l[:80]); continue
            if "stop" in q: ST.append({k: q[k] for k in q if k in ("stop", "trees", "walk", "wcol", "pole", "lamp", "note")} | {"plan": os.path.basename(f)[4:-6]}); continue
            if q.get("drop"): B.pop(int(q["id"]), None); continue                       # 번호를 잘못 맞춘 줄 지우기
            if q.get("standing"): B.pop(int(q["id"]), None)                              # 가림막 안에 아직 서 있는 집: 모습은 그대로 두고 가림막도 쳐요
            elif q.get("gone") and 0 <= int(q.get("id", -1)) < len(J): B[int(q["id"])] = {"gone": 2 if q["gone"] == "fence" else max(1, B.get(int(q["id"]), {}).get("gone", 1))}; continue      # 헐렸거나 공사 중인 집
            if "tree" in q and str(q.get("id", "")).isdigit() and int(q["id"]) < len(J): c = Polygon(J[int(q["id"])][7]).centroid; AT.append([round(c.x, 1), round(c.y, 1), "both" if q["tree"] else "none", 1 if q.get("pole") else 0])
            if "id" not in q or not 0 <= int(q["id"]) < len(J) or q.get("c", 1) < .58 or not HEX.match(q.get("w") or ""): continue
            n += 1; i = int(q["id"]); k = {"w": q["w"], "m": q.get("m") if q.get("m") in MATS else "stucco"}
            if k["m"] == "stone" and re.search("자연석|돌담|막돌|거친 돌|돌집", q.get("note") or ""): k["m"] = "pebble"      # 다듬지 않은 돌
            if HEX.match(q.get("w2") or "") and q["w2"] != q["w"]: k["w2"] = q["w2"]; k["m2"] = q.get("m2") if q.get("m2") in MATS else k["m"]
            for a in ("win", "sash", "roof"): k.update({a: q[a]} if q.get(a) else {})
            if HEX.match(q.get("awn") or ""): k["awn"] = q["awn"]
            sg = {a.strip(): v for a, v in (q.get("signs") or {}).items() if isinstance(v, list) and len(v) == 2 and all(HEX.match(c or "") for c in v) and 1 < len(a.strip()) < 16 and not BAD.search(a) and not RT.person(a) and RT.shop_ok(a, "소매", "", "")}
            if sg: k["signs"] = sg
            if q.get("st") in ("terrace", "cn"): k["st"] = q["st"]                       # 특별한 짜임(차이나타운 마루집)
            if q.get("note") and tags(q["note"]): k["x"] = tags(q["note"])
            if q.get("standing"): k["gone"] = 3
            if q.get("fl"): k["fl"] = int(q["fl"])
            if q.get("c", 1) < .66: k["lo"] = 1                                         # 번호가 옆집과 바뀌었을 수도 있는 줄: 더 나은 기록이 없을 때만 쓰고, '확인한 몫'에는 넣지 않아요
            if i in B and (B[i].get("gone") in (1, 2) or k.get("lo") and not B[i].get("lo")): continue
            if i in B and B[i].get("lo") and not k.get("lo"): del B[i]
            if i in B and "signs" in B[i]: k["signs"] = {**B[i]["signs"], **k.get("signs", {})}
            B[i] = k
    out = []
    for i, k in sorted(B.items()): c = Polygon(J[i][7]).buffer(0).representative_point(); out.append([round(c.x, 1), round(c.y, 1), k])
    PL = {}; st = []
    for q in ST:                                                                  # 길 자리: 가로수가 있는지, 전봇대가 있는지
        n_, k_ = q["plan"].rsplit("_", 1); f = os.path.join(os.environ.get("LOOK", "/home/claude/look"), f"plan_{n_}_{k_}.json")
        if q["plan"] not in PL: PL[q["plan"]] = json.load(open(f)) if os.path.exists(f) else []
        if isinstance(q.get("stop"), int) and q["stop"] < len(PL[q["plan"]]): x, z, hd = PL[q["plan"]][q["stop"]][:3]; nt = (q.get("note") or "").replace(" ", ""); med = "g" if re.search("화단분리대|중앙화단|가운데화단", nt) else "o" if "차선봉" in nt else "y" if re.search("노란(중앙분리)?난간", nt) else "k" if re.search("중앙(분리)?(난간|가드레일)|가운데(검은)?난간", nt) else ""; st.append([x, z, q.get("trees") or "", 1 if q.get("pole") else 0, med, 2 if re.search("붉은노면띠|붉은띠|붉은구간|띠노면", nt) else 1 if re.search("_(bd|sh)\\d", q["plan"]) and re.search("(빨간|자줏빛)노면(?!글씨)", nt) or re.search("붉은노면|버스전용붉은|붉은도로|붉은어린이|붉은차도", nt) else 0, hd, "r" if re.search("붉은(전통|기둥|옛)?(문양)?가로등|붉은전통문양가로등|붉은기둥가로등", nt) else "b" if re.search("(파란|청록|하늘색)(색)?가로등", nt) else ""] + ([street_more(q, nt)] if re.search("_(bd|sh)\\d", q["plan"]) else []))      # 가운데 난간(k 검정·y 노랑·o 주황 봉)과 붉은 노면
    for pn, L_ in PL.items():                                                     # 몇 자리씩 건너뛰며 본 길: 앞뒤 자리가 같으면 사이도 같게 채워요
        got = {q["stop"]: r for q, r in zip([q for q in ST if q["plan"] == pn and isinstance(q.get("stop"), int) and q["stop"] < len(L_)], [r for q, r in zip([q for q in ST if isinstance(q.get("stop"), int) and q["stop"] < len(PL[q["plan"]])], st) if q["plan"] == pn])}
        for i in range(len(L_)):
            if i in got: continue
            a_ = next((j for j in range(i - 1, max(-1, i - 5), -1) if j in got), None); b_ = next((j for j in range(i + 1, min(len(L_), i + 5)) if j in got), None)
            if a_ is None or b_ is None: continue
            if any(math.dist(L_[j][:2], L_[j + 1][:2]) > 45 or abs(math.sin(math.radians(L_[j][2] - L_[j + 1][2]))) > .5 for j in range(a_, b_)): continue
            A_, B_ = got[a_], got[b_]; N_ = A_ if i - a_ <= b_ - i else B_; st.append([*L_[i][:2], N_[2] if A_[2] != B_[2] else A_[2], N_[3], A_[4] if A_[4] == B_[4] else "", A_[5] if A_[5] == B_[5] else 0, L_[i][2], N_[7]])
    st += AT
    W = [[int(q["wcol"][i:i + 2], 16) for i in (1, 3, 5)] for q in ST if HEX.match(q.get("wcol") or "")]; wc = "#" + "".join("%02x" % int(min(255, sorted(v)[len(v) // 2] * 1.06)) for v in zip(*W)) if len(W) > 8 else ""      # 보도 색의 가운뎃값
    json.dump({"note": "거리 사진(2025년 무렵)을 눈으로 보고 적은 색과 재료. 사진은 들어 있지 않아요", "wcol": wc, "b": out, "st": st}, open(D(f"looks_{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    dif = [(i, J[i][3], k["fl"]) for i, k in B.items() if k.get("fl") and J[i][3] and k["fl"] != J[i][3]]; print(key, "적은 건물", len(B), "(줄", n, ") 길 자리", len(ST), "· 재료", dict(collections.Counter(k.get("m", "헐림") for k in B.values())), "· 층수가 자료와 같음", sum(1 for i, k in B.items() if k.get("fl") and k["fl"] == J[i][3]), "다름", len(dif), dif[:12]); print("가로수", dict(collections.Counter(s.get("trees") for s in ST)), "보도", dict(collections.Counter(s.get("walk") for s in ST)))
if __name__ == "__main__": main()
