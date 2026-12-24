# sp.py scene "x,z x,z ..." -> PTS with old y hints
import sys,json,math
P=json.load(open(f'/home/claude/qa/tour/{sys.argv[1]}/points.json')); o=[]
for a in sys.argv[2].split():
    v=[float(q) for q in a.split(",")]
    if len(v)<3: p=min(P,key=lambda p:math.hypot(p[0]-v[0],p[1]-v[1])); v=v[:2]+[p[2]]
    o.append(",".join(map(str,v)))
print(";".join(o))
