"""Flat: Sneaky Snitch (Kevin MacLeod). Paper flap when people go flat, magnets, steps, door knocks; the song goes slow and dark when the thing comes, stops dead on the clang, comes back for the people on the line and ends on its own last hit"""
from sfx3112 import *
import song27,json
D0=json.load(open('analysis/tl_fp.json')); F='{ROOT}/refs/incompetech/Sneaky_Snitch.mp3'
song27.use(F,D0['dur'],splice=D0['sentences'][15]['shot_s']-.05,last=131.70,gap=.66,start=.33,dark_start=40.0)
def b(c):
    H,B,w,sh,D,end=c.H,c.B,c.w,c.sh,c.D,c.end
    def fl(t,g=-8,r=1.0): H('flap',t,g,0,.5,rate=r); H('whoosh',t-.06,g-9,0,.3,rate=1.3)
    [H('cloth',.02+.26*k,-17,0,.2,rate=1.3) for k in range(2)]; fl(.54,-7); H('pop',.54,-10,rate=1.2); f=w(1,'flat'); H('flap',f+.28,-13,0,.5,rate=1.25); H('page',f+.7,-17,0,.5)
    m=w(2,'baby'); [H('mclick',sh(2)[0]+.12+.13*k,-15,rate=.9+.1*k) for k in range(3)]; H('giggle',m+.18,-17,0,.9,rate=1.25); d=w(3,'bookmark'); H('page',sh(3)[0]+.10,-14,0,.6); H('place',d+.30,-15)
    s0,s1=sh(4); t=s0+.20
    while t<s1-.1: H('stomp',t,-10,low=900); t+=.48
    H('deep',s0+.02,-10); H('flap',sh(5)[0]+.15,-17,0,.5,rate=.9); H('creak',sh(5)[0]+.35,-20,0,.8); B('night',s0,sh(5)[1],-34)
    r=w(6,'rock'); H('place',r+.30,-8,rate=.9); H('cloth',w(6,'arms')-.25,-18,0,.4); k=w(7,'knocked'); [H('knock',k+.04+.20*q,-7,.31,.52) for q in range(3)]; B('night',sh(7)[0],sh(8)[0],-35)
    H('creak',sh(8)[0]+.02,-15,0,.5,rate=.8); [H('whoosh',w(8,q)-.10,-17,0,.3,rate=.7) for q in('rock','paper','scissors')]; z=w(8,'scissors'); [H('mclick',z+.42+.22*q,-12,rate=.7) for q in range(3)]
    H('whoosh',w(9,'hands')-.22,-18,0,.3); H('cgasp',w(9,'hands')+.28,-19,0,.6) if False else None; p=w(10,'paper'); H('mclick',p+.42,-9,rate=.6); fl(p+.44,-7,.95); H('whoosh',w(11,'up')-.2,-18,0,.3)
    R=w(12,'rocks')+.06; H('place',R+.16,-3,rate=.75); H('crack',R+.17,-12,0,.5); H('deep',R+.16,-6); [H('mclick',R+.45+.13*q,-15,rate=1.3+.1*q) for q in range(3)]
    t2=w(13,'two'); H('stretch',t2+.30,-17,0,.4,rate=1.4); T=w(14,'scissors')+.10; fl(T+.20,-5,.75); H('deep',T+.22,-6); H('flap',T+.9,-14,0,.5,rate=.8)
    o=w(15,'open'); h=w(15,'hands'); [(H('pop',h+q,-8,rate=.9+.15*i),H('boots',h+q+.35,-14,0,.25)) for i,q in enumerate((-.10,.10,.32))]; H('birds',sh(15)[0],-25,0,2.5,fo=.8)
    a=sh(16)[0]; [H('cloth',a+.1+.21*q,-16,0,.2,rate=1.2) for q in range(int((D-.6-a)/.21))]; H('giggle',end(16)+.15,-17,0,.8); H('pop',D-.66,-9)
    n=sh(4)[0]
    return dict(fxg=-1.3,duck=(.30,.55),ds=.80,dive=[n],bright=[(0,0),(sh(3)[1]-.2,-1),(n-.02,-2),(n,-90),(sh(15)[0]-.06,-90),(sh(15)[0],0),(D,0)],
      dark=[(0,-90),(n+.3,-90),(n+.6,-4),(k-.1,-6),(z,-4),(R,-3),(R+.10,-90),(t2+.3,-90),(t2+.6,-8),(T,-4),(T+.15,-90),(D,-90)],silence=[],
      check=[('flat',.5,.9),('knock',k,k+.5),('clang',R+.14,R+.5),('thing flat',T+.18,T+.6),('end',D-.66,D-.2)])
run('fp',b,{'n':{},'sis':dict(g=-19,pan=.1,verb=(.9,.16,200,4000))},mus=1.0)
