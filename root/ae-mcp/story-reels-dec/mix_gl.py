"""Glow: Heartwarming (Kevin MacLeod). A soft glass shimmer when somebody lights up; night air and steps in the street; the song goes slow and far away for Grandpa's room; comes back when Sam reads and ends on its own last chord, on Grandpa's light"""
from sfx3112 import *
import song27,json
D0=json.load(open('analysis/tl_gl.json')); F='{ROOT}/refs/incompetech/Heartwarming.mp3'; S0=D0['sentences']
song27.use(F,D0['dur'],splice=S0[16]['shot_s']-.05,last=60.15,gap=1.75,start=.30,dark_start=20.0)
def b(c):
    H,B,w,sh,D,end=c.H,c.B,c.w,c.sh,c.D,c.end
    def up(t,g=-12,r=1.0): H('on',t,g-4,rate=1.2*r); H('bell',t+.03,g,0,1.1,rate=1.25*r,fo=.8); H('whoosh',t-.10,g-9,0,.4,rate=.8)
    B('night',0,sh(1)[1],-35); [H('flick',.05+.22*k,-20,.25,.45) for k in range(2)]; up(w(0,'light')+.02,-10); H('pop',sh(1)[0]+.12,-15,rate=1.2); up(w(1,'thinks'),-14,1.12)
    up(w(2,'glows'),-13,.94); H('gasp',w(2,'glows')+.45,-22); p=w(3,'pizza'); up(sh(3)[0]+.08,-15,1.05); [H('boots',sh(3)[0]+.2+.5*k,-20,0,.25) for k in range(3)]
    B('clockt' if False else 'night',sh(4)[0],sh(6)[1],-37); n=w(4,'nine'); [H('mclick',sh(4)[0]+.15+.5*k,-19,rate=.7+.1*(k%2)) for k in range(int((w(4,'light')-sh(4)[0]-.2)/.5))]; up(w(4,'light'),-10,1.0); H('pop',w(5,'who'),-16,rate=.9); H('breath',sh(6)[0]+.1,-19,0,1.1,rate=.6,fo=.4)
    H('pop',sh(7)[0]+.17,-15,rate=1.2); up(sh(7)[0]+.42,-15,1.05)
    for i,g in((8,-20),(9,-18)):
        a,z=sh(i); t=a+.15
        while t<z-.1: H('boots',t,g,0,.25); t+=.46
    B('night',sh(8)[0],sh(10)[1],-34); q=sh(9); [H('bell',q[0]+.3+(q[1]-q[0]-.5)*k/4,-19+1.5*k,0,.7,rate=1.0+.08*k,fo=.5) for k in range(4)]; H('page',w(10,'window')+.45,-20,0,.6)
    H('pop',sh(11)[0]+.17,-18,rate=.8); H('pop',w(12,'forgot')-.08,-17,rate=.75); H('sigh',w(12,'name')+.5,-22); H('deep',sh(13)[0]+.1,-16); [H('mclick',sh(13)[0]+.2+.5*k,-18,rate=.7+.1*(k%2)) for k in range(int((sh(14)[1]-sh(13)[0]-.3)/.5))]
    H('page',w(14,'nine')-.1,-15,0,.6); H('page',sh(15)[0]+.15,-16,0,.6); H('cloth',sh(16)[0]+.1,-18,0,.5); H('page',w(16,'read')-.1,-16,0,.6); L=w(17,'lit'); up(L+.10,-9,.84); up(L+.34,-12,1.0); H('giggle',L+1.0,-22,0,.9,rate=.9)
    g=sh(11)[0]; R=sh(16)[0]
    return dict(fxg=-1.3,duck=(.30,.50),ds=.80,dive=[],bright=[(0,0),(sh(8)[0],-1),(sh(9)[0],-1),(w(10,'window'),0),(g-.3,-3),(g+.3,-90),(R-.5,-90),(R+.1,5),(sh(17)[0],5),(L,3),(D,2)],
      dark=[(0,-90),(g-.3,-90),(g+.4,-5),(w(15,'opens'),-4),(R-.1,-5),(R+.4,-90),(D,-90)],silence=[],
      check=[('light',w(0,'light'),w(0,'light')+.5),('nine',w(4,'light'),w(4,'light')+.4),('lit',L+.1,L+.6),('end',D-1.7,D-1.0),('tail',D-.5,D-.05)])
run('gl',b,{'n':{}},mus=1.0)
