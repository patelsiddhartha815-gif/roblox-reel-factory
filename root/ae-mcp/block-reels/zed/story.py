"""ZED, episode 1 ({BRAND}, 1 Jan 2027, id zd). Our aura hero. In this town, you never wake up Zed: the street is built round the bed. The alarm-clock giant rings, breaks every window, takes the pillow. One eye opens. One finger. He hits snooze."""
import math,os,sys,json
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); from helpers import *; import vfx as X
Z=dict(voice='',caption='white')
import importlib.util as _u
_s=_u.spec_from_file_location('js','{ROOT}/ae-mcp/block-reels/jacket/story.py'); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); C0=_m.CAST
CAST={n:{**C0[n],'extras':[]} for n in('Bo','Pia','Teach','Uncle')}
CAST['Zed']=dict(**Z,scale=1.0,skin=(246,216,202),lashes='short',turn=(206,180,255),eyes=((70,20,190),(150,80,255),(226,196,255)),brow=(120,116,160),hair=dict(style='messy',dark=(128,126,176),mid=(216,218,246),light=(255,255,255)),top=dict(kind='jacket',colour=(24,22,36),yoke=(14,12,22),thread=(160,120,255),stripes=((160,120,255),(90,190,255))),shirt=(232,226,250),trousers=(36,34,54),boots=(255,178,206),soles=(255,236,244),extras=['mask','bunny'])
HIP=1.36
def sleep(s,n='Zed',roll=-9,head=(10,0,-4),face=('happy',dict(c=.25,w=.06,cat=.4,blush=.5)),pillow=True,blanket=True,br=1.0):
    b=sn(s.sec*1.7)*br; s.place('bed',(0,0,0)); seat(s,n,(0,1.05),HIP+.03*b,yaw=0,head=(head[0]+2*b,head[1]+roll,head[2]),face=face,R=(-24,6,0),L=(-24,-6,0),blink=False)
    if blanket: s.place('blanket',(0,0,.02*b))
    if pillow: s.place('pillow',(0,1.78,3.95),(-8,0,0),1.05)
def zzz(s,x=.9,y=.4,z=5.4,k=1.0):
    for i in range(3): t=(s.sec*.45+i/3)%1; s.place(f'z{i+1}',(x+1.3*t,y,z+2.0*t),(0,14*sn(s.sec*2+i),0),k*(.45+.7*t)*min(1,(1-t)*4,t*6)+.01)
CY=17.0
def giant(s,y=CY,x=0,z=0,rx=0,ry=0,rz=0,ring=0,ms=(1,.2),LH=None,RH=None,k=1.0):
    """the alarm clock; LH / RH = where its gloves are"""
    from mathutils import Vector as V; import rig
    j=ring*.16*sn(s.f*2.7); Q=rig.E(rx,ry+2.2*ring*sn(s.f*2.2),rz); O_=V((x+j,y,z)); P=lambda a,b,c:O_+Q@(V((a,b,c))*k); s.place('clock',tuple(O_),(rx,ry+2.2*ring*sn(s.f*2.2),rz),k); m=P(0,-1.62,7.15); s.place('mouth',tuple(m),(rx,ry,rz),(ms[0]*k,k,ms[1]*k)); h=P(.75*ring*sn(s.f*1.9),0,13.9); s.place('hammer',tuple(h),(rx,ry+28*ring*sn(s.f*1.9),rz),k)
    for i,(sd,H) in enumerate(((-1,LH),(1,RH))): a=P(sd*4.1,-.2,9.4); g=V(H) if H else P(sd*6.2,-.8,5.6+.3*sn(s.sec*2+i)); s.line(f'arm{i+1}',tuple(a),tuple(g),k); s.place(f'glv{i+1}',tuple(g),(-18 if H else 0,0,0),k*(1 if i else 1)*1.0)
def shk(s,k): return (k*sn(s.f*2.31),0,k*.8*sn(s.f*3.17+1))
def cam(s,p,t,lens,k=0,**o): a=shk(s,k); s.camera((p[0]+a[0],p[1],p[2]+a[2]),(t[0]+a[0]*1.6,t[1],t[2]+a[2]*1.6),lens=lens,**o)
SC=('shock',dict(mo=.85,iris=.5,wide=1,by=.09,r=.5))
def tip(s,n,x,y,yaw,d,o=0): s.walk(n,(x,y),yaw,d,s.t,head=(6,0,0),face=('plain',dict(o=1,wide=.4,by=.05,w=.05,c=-.1))); p=s.poses[n]; s.reach(n,'R' if yaw>0 else 'L',(p.loc.x+(.5 if yaw>0 else -.5),p.loc.y-1.05,3.75))
def s1(s):
    sleep(s); zzz(s); tip(s,'Bo',-4.3,4.4,74,3.0); tip(s,'Pia',4.4,5.6,-74,2.6,1); cam(s,(-.9+1.5*s.t,-12.6,4.9),(0,.6,3.5),37,push=.14,roll=1.5,focus='Zed',blur=2.6)
def s2(s):
    sleep(s); s.place('dog1',(-1.35,-4.4,0),(0,0,40+3*sn(s.sec*9))); s.place('dog2',(1.35,-4.4,0),(0,0,-40-3*sn(s.sec*8))); w=s.w('dogs'); a=s.pop(w,w+.2)*(s.sec>w); b=s.pop(w+.45,w+.65)*(s.sec>w+.45); a>.02 and s.place('bub1',(-.95,-4.9,3.75),(0,0,0),.80*a); b>.02 and s.place('bub2',(1.05,-4.9,3.05),(0,0,0),.80*b); cam(s,(.2,-12.6,2.6),(0,-3.5,2.3),43,push=.16,roll=-2,focus=(0,-5,2),blur=2.0)
def s3(s):
    w=.5+.5*sn(s.sec*6); s.size('Uncle',.92); s.act('Uncle',at=(-.35,.6),yaw=8,head=(-4,0,6*sn(s.sec*3)),face=('happy',dict(happy=0,o=.92,mo=.25,c=.2,by=.09,bs=-.16,w=.10)),up=.35+.22*abs(sn(s.sec*2.2)),R=(-150-22*w,24,0),L=(-10,-16,0)); cam(s,(-1.4+1.2*s.t,-13.0,3.3),(.5,0,3.2),40,push=.18,roll=3,focus='Uncle',blur=3)
def s4(s):
    f=.62; t=min(1,s.sec/f); z=22*(1-t*t); q=s.sec>f; giant(s,z=z,ms=(.9,.18)); sleep(s); k=(1-min(1,(s.sec-f)/.7))*q
    for n,x,y,yw in(('Bo',-3.6,-.6,-150),('Pia',3.5,.2,160),('Teach',-3.0,5.0,-170)): s.act(n,at=(x,y),yaw=yw,head=(-26,0,0),face='shock',up=.5*s.arc(f,f+.35)*q,R=(-20-60*q,24,0),L=(-20-60*q,-24,0))
    X.puffs(s,f,0,CY-1,9,1.3,3.4); X.debris(s,f,0,CY-2,14,9,13,3.0); X.boom(s,f,0,CY-1,.1,13,.8,False); cam(s,(.6,-13.5,2.2),(0,8,7.6),29,.42*k,push=.06,roll=-2.5,focus=(0,10,7),blur=6)
def s5(s):
    a=min(1,s.sec/.12); giant(s,y=CY-3,ring=a,ms=(1.15,.55+.55*abs(sn(s.f*.9))),LH=(-6.6,9,13.5+.5*sn(s.f*1.7)),RH=(6.6,9,13.5-.5*sn(s.f*1.5)))
    for i in range(12): r=i*.5236+s.f*.05; d=4.6+(s.sec*9+i*1.3)%3.5; s.place(f't{i}',(d*1.15*math.sin(r),12.0,8.6+d*math.cos(r)),(0,math.degrees(r),0),(2.2,1,.55))
    cam(s,(-.8,-7.5,3.0),(0,10,9.0),27,.20,push=.12,roll=4,focus=(0,13,9),blur=9)
def s6(s):
    sleep(s,br=2); giant(s,ring=1,ms=(1.1,1.0)); e=.25
    for n,x,y,i in(('Bo',-2.9,-3.2,0),('Pia',2.9,-3.4,1)): t=max(0,s.sec-e); u=min(1,t/.9); s.act(n,at=(x*(1+.5*u),y-2.2*u),yaw=180*(1-u)+(-30 if x<0 else 30)*u,head=(0,0,0),face=SC,up=1.5*math.sin(math.pi*u),lean=18*u,R=(-150,30,0),L=(-150,-30,0))
    for i in range(20):
        t=s.sec-e-.02*(i%5)
        if t>0: sd=(-1,1)[i%2]; s.place(f'g{i}',(sd*(5.9-4.2*t*(.5+.5*((i*3)%5)/5)),-1.5+1.7*((i*7)%6)-3.5*t,5.0+2.4*((i*5)%4)/3+1.6*t-4.2*t*t),(t*420+i*50,t*260,i*40),1.5)
    cam(s,(.3,-15.0,3.6),(0,3,6.2),29,.17,push=.06,roll=-3,focus='Zed',blur=7)
def s7(s):
    q=s.ramp(.30,.85); sleep(s,roll=-9+26*q,head=(12,0,-26*q),face=('happy',dict(c=.35,w=.06,cat=.5,blush=.6))); giant(s,ring=1,ms=(1.1,1.0)); zzz(s,.8,-.2,5.1,.8)
    for i in range(10): t=(s.sec*1.1+i*.17)%1; s.place(f'g{i}',(3.0*sn(i*2.4),-1.6+.8*sn(i),7.2-6.4*t),(t*400+i*50,t*300,0),1.0)
    cam(s,(.25,-7.2,4.3),(0,.6,4.05),46,.035,push=.18,roll=2,focus='Zed',blur=1.6)
def s8(s):
    a=.35; b=s.w('took') if s.cut['words'] else .8; u=s.ramp(b-.05,b+.65); g=(.0+.3*u,2.2-.4*(1-u)+2.4*u,5.3+6.8*u) if s.sec>b-.05 else (0,2.2+2.0*(1-s.ramp(0,b-.05)),5.3+7.5*(1-s.ramp(0,b-.05)))
    giant(s,y=15.5,rx=7,ms=(1.1,.35),RH=g); sleep(s,pillow=u<.01,roll=-9+4*u,head=(10+16*s.pop(b+.15,b+.35)*(s.sec>b+.15),0,-4)); u>=.01 and s.place('pillow',(g[0],g[1]-.5,g[2]-1.3),(-8-20*u,14*sn(s.sec*5)*u,0),1.05); cam(s,(-.5,-11.6,3.4),(0,2.5,6.0),33,push=.08,roll=-1.5,focus='Zed',blur=4)
def s9(s):
    for i,(n,x,y) in enumerate((('Teach',0,1.5),('Bo',-1.75,-.3),('Pia',1.75,-.3))): d=.12*i; s.act(n,at=(x,y),yaw=0,head=(-3,5*sn(s.sec*22+i)*s.ramp(.2+d,.5+d),0),face=('shock',dict(mo=.9*s.ramp(.1+d,.35+d),iris=.42,wide=1,by=.1,r=.6)),R=(0,0,0),L=(0,0,0)); s.reach(n,'R',(x-.98,y-1.15,3.35 if n!='Teach' else 3.6)); s.reach(n,'L',(x+.98,y-1.15,3.35 if n!='Teach' else 3.6))
    cam(s,(.2,-10.4,4.4),(0,0,4.1),44,push=.22,roll=2,focus='Bo',blur=2.4)
def s10(s):
    o=s.pop(.55,.72)*(s.sec>.55); k=s.ramp(.55,1.1); s.glow('Zed',.28*k); sleep(s,pillow=False,roll=-4*(1-k),head=(6-4*k,0,0),face=('flat',dict(o=.02+.62*o,happy=0,c=-.12,w=.06,by=-.02,iris=1.15)),br=.4); k>.3 and X.bolts(s,0,.4,5.0,1.5,.34*k,2,4); cam(s,(.12,-3.7,4.28),(0,.6,4.20),47,.012*k,push=.22,roll=-3*k,focus='Zed',blur=.9)
def s11(s):
    u=s.ease(min(1,s.sec/2.3)); s.glow('Zed',.5+.25*u); s.act('Zed',at=(0,0),yaw=0,head=(10*(1-u),0,5*sn(s.sec*1.1)),face=('flat',dict(o=.62,c=-.10,w=.06,by=-.02)),up=.9+4.6*u,R=(-6,16+6*sn(s.sec*1.6),0),L=(-6,-16-6*sn(s.sec*1.6),0),blink=False); s.place('bed',(0,2.6*u,-.05*u),(5*u,0,0)); s.place('blanket',(2.9*u,1.2,.2+1.1*math.sin(math.pi*u)*1.6-.8*u),(0,46*u,20*u))
    X.aura(s,'Zed',min(1,s.sec/.5)*1.1,1.15,1.05); X.floaters(s,0,-.4,.15,14,1.25,6.5,4.4); k=s.pop(.05,.5); s.place('crack',(0,-.6,.05),(0,0,20),7.5*min(1,k)); X.bolts(s,0,-.2,6.0,2.6,1.0,3,5); X.boom(s,.05,0,-.4,.08,11,1.0,False); giant(s,y=CY+1,ms=(.7,.30+.1*sn(s.sec*14)),ring=.25,RH=(4.6,CY-3.5,8.6)); s.place('pillow',(4.6,CY-4.3,7.4),(-10,10*sn(s.sec*9),0),1.05)
    a=-34+48*s.t; r=math.radians(a); cam(s,(13.6*math.sin(r),-13.6*math.cos(r),1.5+1.0*s.t),(0,0,5.2+.7*u),31,.05,push=.05,roll=-5+7*s.t,focus='Zed',blur=3.4)
def s12(s):
    s.glow('Zed',.62); s.act('Zed',at=(0,0),yaw=-8,head=(4,3,4*sn(s.sec*1.5)),face=('flat',dict(o=.60,c=-.05,w=.075,by=-.02)),up=5.5+.10*sn(s.sec*2.2),R=(-6,16,0),L=(-6,-16,0),blink=False); X.aura(s,'Zed',1.1,1.25,1.25,0,False); X.bolts(s,0,.5,10.4,2.0,.55,3,5); X.floaters(s,0,1.4,-3,14,1.0,10.5,4.4); cam(s,(-.5,-6.3,9.0),(0,0,9.75),45,.02,push=.18,roll=4,focus='Zed',blur=1.3)
def press(s,y,q,up=2.55):
    """Zed in front of the clock, his right hand on the button: q 0..1"""
    s.act('Zed',at=(-1.0,y),yaw=180,head=(-4,0,-6),face=('flat',dict(o=.6)),up=up,R=(-6,18,0),L=(-6,-18,0)); p=s.poses['Zed']; B=(.10,CY-2.45,5.78); a=p.world((-1.5,0,1.55)); low=(a.x+.4,a.y-.3,a.z-1.6); s.reach('Zed','R',tuple(l+(c-l)*q for l,c in zip(low,B))); import rig; h=p.hand('R',rig.HAND+.02); s.used.add('finger'); o=PR('finger'); o.location=h; o.rotation_quaternion=p.hand_turn('R'); o.scale=(1,1,1)
def PR(n): import sys as _y; return _y.modules['__main__'].props[n]
def s13(s):
    u=s.ease(min(1,s.sec/(s.length-.12))); s.glow('Zed',.55); press(s,1.5+(CY-2.45-1.75-1.5)*u,s.ramp(.25,s.length-.20),2.3+.25*u); X.aura(s,'Zed',1.1,1.2,1.15,0,True); X.floaters(s,0,7,-4,10,1.0,9,6.0); giant(s,ms=(.62,.22),ring=.10,RH=(6.6,CY-2,8.0)); s.place('pillow',(6.6,CY-2.8,6.8),(-10,0,0),1.05)
    cam(s,(4.5+.7*u,.5+(CY-9.4-.5)*u,4.0+2.4*u),(-.3,CY-3.0,6.3),32,.02+.04*u,push=.02,roll=-5,focus=(0,CY-2.4,5.8),blur=3)
def s14(s):
    s.glow('Zed',.9); press(s,CY-2.45-1.75,1); giant(s,ms=(.7,.9),RH=(6.6,CY-2,8.0)); X.boom(s,-.04,0,CY-2.2,5.75,9,.55); X.bolts(s,0,CY-3,7.5,3.6,1.5,1,5); cam(s,(5.0,CY-8.6,6.3),(-.2,CY-2.6,6.2),34,.35,push=0,roll=-5,focus=(0,CY-2.2,5.8),blur=4)
def s15(s):
    t=s.sec; u=1-math.exp(-t*1.15); gy=CY+70*u*s.t+4*u; gz=3+30*u; s.glow('Zed',.8*(1-.4*s.t)); s.act('Zed',at=(0,3.6),yaw=180,head=(-10,0,0),face='flat',up=.02,R=(-4,10,0),L=(-4,-10,0)); s.reach('Zed','L',(.9,0.2,5.0-1.6*s.ramp(1.1,1.8)))
    giant(s,y=gy,z=gz,rx=38*t,rz=10*t,ms=(1.1,1.1),LH=(-8-4*t,gy-4,gz+12),RH=(8+4*t,gy-4,gz+12)); X.boom(s,0,0,5.5,.1,30,1.5); X.boom(s,.35,0,5.5,.1,26,1.3,False) if t>1.5 else None; X.debris(s,0,0,6.5,14,13,7,2.5,.75,1.6); X.puffs(s,0,0,11,12,1.5,2.3); s.place('crack',(0,5.0,.05),(0,0,0),11); X.aura(s,'Zed',.9*(1-.5*s.t),1.0,1.0); s.place('bed',(-3.9,7.2,0),(0,0,14)); X.bolts(s,0,8,6,5,1.2*(1-s.t),3,5)
    for i in range(8): r=i*.785+.3; s.place(f't{i}',(7.0*math.sin(r),9,8+7.0*math.cos(r)),(0,math.degrees(r),0),(2.4,1,1.8*(1-s.t)+.01))
    cam(s,(.6,-9.0,1.7),(0,9,7.0+3.0*s.ease(s.t)),27,.34*math.exp(-t*2.2),push=.05,roll=-3+4*s.t,focus='Zed',blur=5)
def s16(s):
    f=.62; u=min(1,s.sec/f); q=s.sec>f; k=.20; gx,gy,gz=(7.5-4.7*u,26-20.4*u,13-10.6*u) if not q else (2.8,5.6,2.4); giant(s,x=gx,y=gy,z=gz-.9*q,rx=40-70*u if not q else -24,rz=-200*(1-u)+14,ms=(1.0,.9 if not q else .25),k=.40)
    s.size('Uncle',.92); s.act('Uncle',at=(-1.3,.8),yaw=34 if q else 20,head=(-10*(not q),0,18),face=SC if s.sec<f+.55 else ('happy',dict(mo=.3)),up=.35+.9*s.arc(f,f+.45),R=(-150*q,20,0),L=(-20,-18,0)); q and s.sec>f+.6 and s.reach('Uncle','L',(.4,-.2,4.3)); X.boom(s,f,2.6,4.6,.6,12,1.0,False); X.puffs(s,f,2.6,4.2,5.0,1.4,1.7); X.debris(s,f,2.6,4.6,14,6,3.4,1.2,.8,.8); cam(s,(-1.2,-13.6,3.8),(.9,2,3.3),36,.28*s.arc(f-.02,f+.5)*q,push=.10,roll=-3,focus='Uncle',blur=5)
def s17(s):
    sleep(s); zzz(s); d=s.ramp(.1,.6); [s.place(f'g{i}',(3.2*sn(i*2.4),-1.2-.9*((i*3)%4),.06),(90,0,i*40),1.2) for i in range(12)]
    for n,x,y,yw in(('Bo',-3.3,-.9,38),('Pia',3.3,-.9,-38),('Teach',-3.2,3.6,60)): s.act(n,at=(x,y),yaw=yw,head=(6,0,0),face=('happy',dict(happy=0,o=.9,c=.5,by=.07,bs=-.12)),lean=6*s.arc(.3,1.0))
    s.reach('Bo','R',(-3.0,-2.0,3.7)); s.reach('Pia','L',(3.0,-2.0,3.7)); s.place('crack',(0,-.6,.05),(0,0,20),6.5); cam(s,(.9-1.5*s.t,-12.9,5.2),(0,.5,3.4),39,push=.14,roll=-1.5,focus='Zed',blur=3)
def s18(s):
    sleep(s,face=('happy',dict(c=.5,w=.06,cat=.5,blush=.7))); zzz(s,.7,0,5.0,.8); k=s.ramp(.55,.8)*(.6+.4*sn(s.f*1.3)); s.place('k0',(-1.55,40,15.5),(0,0,0),.01+9*k); s.place('b0',(-1.55,40,15.5),(0,0,0),.01); cam(s,(.2,-7.9,4.0),(-.1,.8,4.35),42,push=.20,roll=1.5,focus='Zed',blur=1.8)
D_,M_='street_dark','moon_dark'
# (shot, set, voice: script + number of words, pause after | seconds when nobody speaks)
PLAN=[(s1,D_,('zd',8),.35),(s2,D_,('zd',5),.55),(s3,M_,('zd',12),.35),(s4,D_,('zd',5),.50,),(s5,D_,('ze',4),.25),(s6,D_,('zd',4),.30),(s7,D_,('zd',4),.45),(s8,D_,('zd',5),.75),(s9,D_,None,1.15),(s10,D_,None,1.55),(s11,D_,None,2.9),(s12,D_,('ze',3),.55),(s13,D_,None,1.7),(s14,D_,None,.30),(s15,D_,None,2.5),(s16,M_,None,2.1),(s17,D_,('zd',3),.75),(s18,D_,('zd',6),.0)]
LEAD={3:.55,4:.16,11:.35,16:.35}      # seconds before the words start
LINES=[dict(say='',shot=p[0],set=p[1],who='Zed' if i==11 else 'Narrator',y=.80,pad=0) for i,p in enumerate(PLAN)]
NARRATOR=dict(voice='',caption='white'); HIGHLIGHT={k:'#C9A6FF' for k in('ZED','WHISPER','MOON','WINDOW','PILLOW','SNOOZE','FIVE','MINUTES')}; HIGHLIGHT.update({'WAKE':'#FF3B30','UP!':'#FF3B30','UP':'#FF3B30','CAME':'#FF3B30'})
WIDTH,HEIGHT,SAMPLES=1080,1920,20
