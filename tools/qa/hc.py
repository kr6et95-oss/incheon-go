# holes.mjs 결과를 뭉쳐요: python3 hc.py 장소 [몇 개]  → 뭉치 목록 + view.mjs 용 시점 문자열(/tmp/hv.txt)
import json,sys,math
B=json.load(open(f'/home/claude/qa/{sys.argv[1]}.holes.json')); n=int(sys.argv[2]) if len(sys.argv)>2 else 40; C=[]
for p,bad in sorted(B,key=lambda b:-max(q[1] for q in b[1])):
    for k,c,x,y,z,v in sorted(bad,key=lambda q:-q[1]):
        for s in C:
            if math.hypot(s['x']-x,s['z']-z)<14: s['n']+=1; s['c']+=c; break
        else: C.append(dict(x=x,z=z,y=y,n=1,c=c,p=p,v=v,m=c))
C.sort(key=lambda s:-s['c']); print(sys.argv[1],'points',len(B),'clusters',len(C)); V=[]
for i,s in enumerate(C[:n]):
    print(i,'hole',(round(s['x']),round(s['z']),round(s['y'],1)),'n',s['n'],'px',s['c'],'from',s['p']); p=s['p']; V.append(f"{p[0]},{p[2]+1.5},{p[1]},{s['x']},{min(s['y'],p[2]+1.4)},{s['z']},75")
open('/tmp/hv.txt','w').write(';'.join(V))
