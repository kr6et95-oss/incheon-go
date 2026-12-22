from person import *
def A(w,f,p,hand='relax',**k): return dict(w=w,f=f,p=p,hand=hand,**k)
hang=lambda sx,z=.03: A((sx*.232,.872,z),(sx*.02,-1,.10),(-sx,0,-.25),pole=(sx*.22,0,-1))
FIG=dict(
 st_man=dict(top='jacket',arms=[hang(-1),hang(1,.05)]),
 st_coat=dict(top='coat',fem=1,arms=[A((-.205,1.13,.20),(.75,.25,.55),(.3,-.8,-.3),'grip'),A((.120,1.215,.265),(-.28,.78,.45),(-.5,.35,-.75),'phone')],phone=((.055,1.310,.335),(-.12,.45,-.88),(-.06,.9,.44)),bag='tote',bagside=-1,shoe='boot',legs='pants',stance=.085),
 st_strap=dict(top='jacket',arms=[A((-.145,1.18,.27),(.3,.75,.45),(.5,.35,-.75),'phone'),A((.225,1.735,.115),(-.05,1,.12),(-.1,.1,1),'grip',pole=(.7,-.2,.4))],phone=((-.075,1.275,.335),(.12,.45,-.88),(.06,.9,.44))),
 st_pack=dict(top='hoodie',arms=[A((-.128,1.175,.165),(.12,.96,-.05),(-.2,.1,-1),'grip'),A((.128,1.175,.165),(-.12,.96,-.05),(.2,.1,-1),'grip')],bag='pack',stance=.10),
 st_phone2=dict(top='puffer',arms=[A((-.105,1.135,.300),(.35,.70,.45),(.55,.45,-.7),'phone'),A((.105,1.135,.300),(-.35,.70,.45),(-.55,.45,-.7),'phone')],phone=((0,1.225,.375),(0,.52,-.85),(0,.85,.52))),
 st_skirt=dict(top='knit',fem=1,legs='skirt',shoe='dress',arms=[hang(-1,.02),A((.10,1.09,.20),(-.8,.35,.35),(-.2,-.75,-.5),'relax')],bag='tote',bagside=1,stance=.07,toe=6),
 st_pole=dict(top='puffer',arms=[A((.02,1.26,.33),(.28,.55,.70),(.9,-.1,-.25),'grip',pole=(-.6,-.7,0)),hang(1)]),
 st_old=dict(top='jacket',lean=9,arms=[hang(-1,.10),A((.20,.90,.24),(.0,-.35,.95),(0,-1,-.3),'grip')],cane=1),
 si_phone2=dict(sit=1,top='puffer',arms=[A((-.098,.265,.235),(.32,.55,.62),(.55,.45,-.7),'phone'),A((.098,.265,.235),(-.32,.55,.62),(-.55,.45,-.7),'phone')],phone=((0,.350,.320),(0,.60,-.80),(0,.80,.60)),knee=.135),
 si_lap=dict(sit=1,top='coat',fem=1,arms=[A((-.135,.300,.215),(.75,-.10,.55),(-.1,-1,.0)),A((.135,.305,.215),(-.75,-.10,.55),(.1,-1,.0))],bag='lap',knee=.075,foot=.065,shoe='boot'),
 si_pack=dict(sit=1,top='hoodie',arms=[A((-.165,.315,.270),(.85,.05,.35),(.35,-.2,-.9)),A((.165,.300,.275),(-.85,.05,.35),(-.35,-.2,-.9))],bag='lappack',knee=.120),
 si_knees=dict(sit=1,top='jacket',arms=[A((-.150,.215,.235),(.08,-.28,.95),(0,-1,-.2)),A((.150,.215,.235),(-.08,-.28,.95),(0,-1,-.2))],knee=.150,shoe='dress'),
 si_arms=dict(sit=1,top='jacket',lean=-9,arms=[A((-.100,.232,.205),(.86,-.16,.42),(0,-1,-.12)),A((.104,.268,.212),(-.88,-.14,.34),(0,-1,-.10))],knee=.140),
 si_skirt=dict(sit=1,top='knit',fem=1,legs='skirt',shoe='dress',arms=[A((-.120,.205,.190),(.80,-.15,.45),(0,-1,0)),A((.105,.335,.225),(-.30,.72,.5),(-.5,.4,-.75),'phone')],phone=((.045,.430,.300),(-.10,.5,-.86),(-.05,.86,.5)),knee=.055,foot=.045,slant=.05),
 si_shirt=dict(sit=1,top='shirt',arms=[A((-.110,.225,.215),(.45,-.2,.8),(0,-1,0)),A((.110,.235,.215),(-.55,-.2,.75),(0,-1,0))],knee=.12,shoe='dress'),
 drive=dict(sit=1,top='shirt',lean=-3,arms=[A((-.205,.395,.345),(.28,.55,.75),(.75,-.55,-.1),'grip'),A((.205,.395,.345),(-.28,.55,.75),(-.75,-.55,-.1),'grip')],knee=.16,footz=.52,shoe='dress'),
)
WALK=dict(w_man=dict(top='jacket',arms=[hang(-1),hang(1)]),w_coat=dict(top='coat',fem=1,arms=[hang(-1,.02),hang(1,.02)],bag='tote',shoe='boot',stance=.085),w_pack=dict(top='hoodie',arms=[hang(-1),hang(1)],bag='pack'),w_puff=dict(top='puffer',arms=[hang(-1,.02),hang(1,.02)]))
if __name__=='__main__':
    from mkhand import pack
    for k in sys.argv[1:]:
        t=time.time(); P=Person({**FIG,**WALK}[k]); m=P.build(True).bake(); pack(m,f'../f_{k}.json'); print(k,len(m['v']),len(m['t']),round(time.time()-t,1),'s neck',P.neck.round(3))

for _k in WALK: WALK[_k]['walk']=1
