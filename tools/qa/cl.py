import json,sys
for s in sys.argv[1].split(','):
    d=json.load(open(f'/home/claude/qa/{s}.json'));C=d['clusters'];n=int(sys.argv[2]) if len(sys.argv)>2 else 14
    for t in ('roof','sink','float','low','pass'):
        R=[c for c in C if c['t']==t]
        if R: print(s,t,len(R),sum(c['n'] for c in R),[ (c['x'],c['y'],c['z'],c['n'],c['m']) for c in sorted(R,key=lambda c:-c['n'])[:n]])
