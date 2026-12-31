import sys; from objects import *
s=sys.argv[1]; g=Ob(s); f=[q for q in floating(g) if q["d"]<30 and max(q["size"])>.12 and q["low"]>-3]; floating(g,.32); G2=g.grp.copy(); dia=np.linalg.norm(g.hi-g.lo,axis=1); big=(dia>=45)|(g.area>=400); an=np.zeros(g.nc,bool); np.logical_or.at(an,G2,big); f=[q for q in f if q["low"]<1.6 or not an[G2[q["comp"]]]]; print("모두",len(f))
json.dump(f,open(f"{D_}/{s}.float","w")); f.sort(key=lambda q:-q["area"])
for q in f[:int(sys.argv[2])]: i=np.flatnonzero(g.comp==q["comp"])[0]; print(q["at"],"밑",q["low"],"크기",q["size"],"넓이",q["area"],"거리",q["d"],"조각",q["n"],g.name(q["comp"]),g.C[i].tolist())
