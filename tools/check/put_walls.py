import json,sys,os
from objects import D_,EDGES
D=EDGES
for s in sys.argv[1:]:
    f=D+s+".json"; J=json.load(open(f)) if os.path.exists(f) else {"v":1,"k":[],"n":[],"p":[]}; J["w"]=[list(q) for q in dict.fromkeys(tuple(q) for d in os.environ.get("OBS",D_).split(":") if os.path.exists(f"{d}/{s}.walls") for q in json.load(open(f"{d}/{s}.walls")))]; json.dump(J,open(f,"w"),separators=(",",":")); print(s,len(J["w"]))
