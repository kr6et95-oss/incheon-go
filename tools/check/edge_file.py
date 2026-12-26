# 경계 자료(assets/walk/edges/<장면>.json) 읽고 쓰기: lines(장면) → 원래 자료, [(종류, 꼭짓점 [x, z, 왼쪽 y, 오른쪽 y], 적힌 차이값)]
import json,numpy as np
from objects import EDGES as D
def lines(s):
    J=json.load(open(D+s+".json")); q=0; out=[]; P=J["p"]
    for k,n in zip(J["k"],J["n"]):
        a=np.array(P[q:q+4*n]).reshape(-1,4).cumsum(0)*[.01,.01,.002,.002]; q+=4*n; out.append((k,a,P[q-4*n:q]))
    return J,out
def save(s,J,L): J["k"]=[l[0] for l in L]; J["n"]=[len(l[2])//4 for l in L]; J["p"]=[v for l in L for v in l[2]]; json.dump(J,open(D+s+".json","w"),separators=(",",":"))
