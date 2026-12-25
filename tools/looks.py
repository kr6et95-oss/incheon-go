"""거리 사진(카카오맵 로드뷰)을 눈으로 보고 적은 건물 겉모습 기록을 모아 data/looks_<이름>.json 으로 정리해요.
사진은 저장하지 않아요. 적는 것은 벽 색·재료·창 모양·간판 빛깔·층수뿐이에요(사람 이름·전화번호는 버려요).
쓰는 법: python3 looks.py <이름> <기록.jsonl …>
"""
import json, os, re, sys, collections
from shapely.geometry import Polygon
import real_town as RT
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda n: os.path.join(HERE, "data", n); HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
MATS = {"brick", "tile", "stone", "stucco", "panel", "metal", "wood", "glass", "pebble"}
BAD = re.compile(r"노래|주점|호프|맥주|소주|술|모텔|여관|유흥|단란|\bBAR\b|\bbar\b|비어|포차|마사지|안마|사주|궁합|\d{3,4}[- ]?\d{4}|임대|매매|주차")
def main():
    key = sys.argv[1]; J = json.load(open(D(f"real_{key}.json"), encoding="utf-8"))["b"]; B, ST = {}, []; n = 0
    for f in sys.argv[2:]:
        for l in open(f, encoding="utf-8"):
            l = l.strip()
            if not l: continue
            try: q = json.loads(l)
            except ValueError: print("버린 줄", l[:80]); continue
            if "stop" in q: ST.append({k: q[k] for k in q if k in ("stop", "trees", "walk", "wcol", "pole", "lamp", "note")} | {"plan": os.path.basename(f)[4:-6]}); continue
            if "id" not in q or not 0 <= int(q["id"]) < len(J) or q.get("c", 1) < .6 or not HEX.match(q.get("w") or ""): continue
            n += 1; i = int(q["id"]); k = {"w": q["w"], "m": q.get("m") if q.get("m") in MATS else "stucco"}
            if HEX.match(q.get("w2") or "") and q["w2"] != q["w"]: k["w2"] = q["w2"]; k["m2"] = q.get("m2") if q.get("m2") in MATS else k["m"]
            for a in ("win", "sash", "roof"): k.update({a: q[a]} if q.get(a) else {})
            if HEX.match(q.get("awn") or ""): k["awn"] = q["awn"]
            sg = {a.strip(): v for a, v in (q.get("signs") or {}).items() if isinstance(v, list) and len(v) == 2 and all(HEX.match(c or "") for c in v) and 1 < len(a.strip()) < 16 and not BAD.search(a) and not RT.person(a) and RT.shop_ok(a, "소매", "", "")}
            if sg: k["signs"] = sg
            if q.get("fl"): k["fl"] = int(q["fl"])
            if i in B and "signs" in B[i]: k["signs"] = {**B[i]["signs"], **k.get("signs", {})}
            B[i] = k
    out = []
    for i, k in sorted(B.items()): c = Polygon(J[i][7]).buffer(0).representative_point(); out.append([round(c.x, 1), round(c.y, 1), k])
    PL = {}; st = []
    for q in ST:                                                                  # 길 자리: 가로수가 있는지, 전봇대가 있는지
        n_, k_ = q["plan"].rsplit("_", 1); f = os.path.join(os.environ.get("LOOK", "/home/claude/look"), f"plan_{n_}_{k_}.json")
        if q["plan"] not in PL: PL[q["plan"]] = json.load(open(f)) if os.path.exists(f) else []
        if isinstance(q.get("stop"), int) and q["stop"] < len(PL[q["plan"]]): x, z = PL[q["plan"]][q["stop"]][:2]; st.append([x, z, q.get("trees") or "", 1 if q.get("pole") else 0])
    json.dump({"note": "거리 사진(2025년 무렵)을 눈으로 보고 적은 색과 재료. 사진은 들어 있지 않아요", "b": out, "st": st}, open(D(f"looks_{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    dif = [(i, J[i][3], k["fl"]) for i, k in B.items() if k.get("fl") and J[i][3] and k["fl"] != J[i][3]]; print(key, "적은 건물", len(B), "(줄", n, ") 길 자리", len(ST), "· 재료", dict(collections.Counter(k["m"] for k in B.values())), "· 층수가 자료와 같음", sum(1 for i, k in B.items() if k.get("fl") and k["fl"] == J[i][3]), "다름", len(dif), dif[:12]); print("가로수", dict(collections.Counter(s.get("trees") for s in ST)), "보도", dict(collections.Counter(s.get("walk") for s in ST)))
if __name__ == "__main__": main()
