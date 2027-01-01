"""DADI 2 ({BRAND}, 1 Jan 2027, id dg): the long story version (voice, gap beside Grandma = Grandpa's place, the dance in the middle). First version: Trend-song dance reel: Grandma's dance is contagious. Every new place takes one more person, at midnight the whole town dances; they all drop, she goes on."""
import math,os,sys,json
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); from helpers import *
P=.484; Z=dict(voice='',caption='white')      # one beat of the song, seconds
import importlib.util as _u
_s=_u.spec_from_file_location('js','{ROOT}/ae-mcp/block-reels/jacket/story.py'); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); C0=_m.CAST
CAST={n:C0[n] for n in('Gran','Bo','Uncle','Teach','Pia')}
CAST['Sam']={**C0['Sam'],'extras':[],'top':dict(kind='sweater',colour=(60,150,230),stripes=((255,250,240),(255,206,80)))}
_k=os.path.join(os.path.dirname(os.path.abspath(__file__)),'work/k.json'); KF=json.load(open(_k))['K'] if os.path.exists(_k) else 0      # frame offset of the song grid
def beat(s): return (s.f-1-KF)/30/P
def at(s,sec): return beat(s)-s.sec/P+sec/P
def cr(b): return math.tanh(2.4*math.cos(math.pi*b))/math.tanh(2.4)       # -1 / +1, hits exactly on the beat
JOY=lambda s,o=0:('happy',dict(mo=.25+.55*abs(sn(s.f*.21+o)),cat=0,w=.115,c=.9))
def dance(s,n,x,y,yaw=0,move='wave',o=0,face=None,k=1.0,head=0,z=0):
    """k = how much of the dance (0 stands still); o shifts the beat"""
    import rig
    b=beat(s)+o; c=cr(b)*k; hop=abs(math.sin(math.pi*b))*k; A=dict(R=(-3,3,0),L=(-3,-3,0),roll=0,lean=0,yw=0,lr=0,ll=0,up=.14*hop,hx=0,dx=0)
    if move=='bhangra': A.update(R=(-160+22*c,10,14),L=(-160-22*c,-10,-14),roll=7*c,lr=42*max(0,c),ll=42*max(0,-c),up=.20*hop,hx=10*c)
    if move=='wave': A.update(R=(-14,66+46*c,0),L=(-14,-66+46*c,0),roll=9*c,hx=-12*c,dx=.22*c)
    if move=='disco': A.update(R=(-95-65*c,34*max(0,c),-20+34*max(0,c)),L=(-24,-34,0),roll=6*c,yw=12*c,hx=6,dx=.12*c)
    if move=='twist': A.update(yw=30*c,R=(-62+34*c,0,-8),L=(-62-34*c,0,8),lean=3,up=.07*hop,hx=-6*c)
    if move=='kick': A.update(lr=52*max(0,c),ll=52*max(0,-c),R=(-40-60*max(0,-c),14,0),L=(-40-60*max(0,c),-14,0),up=.16*hop,lean=-4)
    if move=='clap': q=.5+.5*abs(c); A.update(R=(-172,26-34*q,0),L=(-172,-26+34*q,0),roll=5*c,up=.26*hop,hx=8*c)
    if move=='spin': t=(b/2)%1; e=t*t*(3-2*t); A.update(yw=360*e,R=(-20,84,0),L=(-20,-84,0),up=.22*hop)
    if move=='shoulder': A.update(R=(-18,20+18*c,0),L=(-18,-20+18*c,0),roll=10*c,hx=-9*c,dx=.10*c,yw=6*c)
    if move=='legs': A.update(lr=55*max(0,c),ll=55*max(0,-c),up=.14*hop,R=(-20,30,0),L=(-20,-30,0),hx=4*c)
    if move=='tired': A.update(R=(-30+26*c,16,0),L=(-30-26*c,-16,0),roll=7*c,lean=8,lr=16*max(0,c),ll=16*max(0,-c),up=.05*hop,hx=-7*c)
    s.act(n,at=(x+A['dx']*k,y),yaw=yaw+A['yw'],head=(-5+7*hop,A['hx']+head,-.4*A['yw'] if move!='spin' else 0),face=face or JOY(s,x),R=tuple(k*q for q in A['R']),L=tuple(k*q for q in A['L']),lean=A['lean'],roll=A['roll'],up=A['up']+z); p=s.poses[n]
    for q,a in(('LR',A['lr']),('LL',A['ll'])): p.q[q]=p.q['torso'].inverted()@rig.E(-a*k,0,0)
SM=('smug',dict(c=1,w=.115,cat=.2)); GR=('happy',dict(happy=0,o=.8,c=1,w=.125,cat=0,mo=.35))
def caught(s,n,x,y,yaw,at,move,calm='flat',R=(-3,3,0),L=(-3,-3,0),head=(0,0,0)):
    """stands there until beat `at` (of the song), one beat of shock while an arm twitches, then dances"""
    b=beat(s)
    if b<at: s.act(n,at=(x,y),yaw=yaw,head=head,face=calm,R=R,L=L)
    elif b<at+1: t=b-at; j=sn(t*38)*(1-t*.4); s.act(n,at=(x,y),yaw=yaw*(1-t),head=(0,4*j,0),face=('shock',dict(mo=.75,iris=.5,wide=1,by=.09)),R=(-40-70*t+16*j,10,0),L=(-4,-6-10*abs(j),0),up=.05*abs(j))
    else: dance(s,n,x,y,0,move)
def conf(s,z=7.5,y=-1,n=16,w=3.0,sp=.42):
    for i in range(n): t=(s.sec*sp+i*.137)%1; s.place(f'c{i}',(w*sn(i*2.4)+.3*sn(s.sec*3+i),y+1.6*sn(i*1.3),z*(1-t)+.1),(s.sec*300+i*50,s.sec*210,i*40),1)
def room1(s):
    dance(s,'Gran',0,-.4,0,'wave' if beat(s)<2 else 'disco',face=SM); s.camera((.3*sn(s.sec*1.5),-8.6,3.9),(0,-.4,3.85),lens=42,push=.16,roll=2*sn(s.sec*2),focus='Gran',blur=2.0)
def room2(s):
    dance(s,'Gran',-1.25,-.3,0,'shoulder' if beat(s)<6 else 'bhangra',face=GR); caught(s,'Sam',1.35,.1,-34,5.0,'bhangra',R=(-62,0,-14),L=(-62,0,14),head=(16,0,0)); s.camera((.2,-12.2,4.3),(.05,0,3.75),lens=44,push=.18,roll=-2,focus='Sam',blur=2.6)
def cls(s):
    b=beat(s); m='kick' if b<11 else 'twist'; caught(s,'Teach',0,1.9,0,10.0,'twist',calm='mad',R=(-88,0,10),L=(-20,-20,0)); dance(s,'Gran',-2.0,-.6,0,m,face=GR); dance(s,'Sam',2.0,-.6,0,m); s.camera((.4*sn(s.sec),-14.4,5.0),(0,0,3.75),lens=40,push=.18,roll=2,focus='Teach',blur=3.4)
def day1(s):
    b=beat(s); m='wave' if b<16.95 else 'clap'; caught(s,'Bo',2.15,-.1,-30,16.0,'clap',calm=('mad',dict(gr=0)),R=(-70,0,30),L=(-70,0,-30))
    for i,(n,x,y) in enumerate((('Gran',0,-1.9),('Sam',-2.1,-.3),('Teach',1.05,2.4))): dance(s,n,x,y,0,m,face=GR if n=='Gran' else None)
    s.camera((.3,-14.2,7.0),(.05,0,3.7),lens=38,push=.20,roll=-2.5,focus='Gran',blur=3.6)
def solo(n,m,roll,lens=47):
    def f(s): dance(s,n,0,-1.0,0,m,face=SM if n=='Gran' else ('happy',dict(mo=.6,cat=0,w=.12))); conf(s,6.8,-1.5,16,1.8,.6); s.camera((.4*roll/3,-7.0,4.1),(0,-1,4.15),lens=lens,push=.18,roll=roll,focus=n,blur=1.8)
    return f
LINE=(('Gran',0,-2.6,0),('Sam',-2.05,-.9,0),('Teach',2.05,-.9,0),('Bo',-2.25,2.2,1.5),('Uncle',0,2.4,1.5),('Pia',2.25,2.2,1.5))      # x, y, height of the stage
def fires(s,t0=0):
    for i,(x,y,z,k,d) in enumerate(((-4.6,16,14.5,3.3,0),(4.8,17,16.5,3.8,.45),(.4,18,20,4.2,.85))): t=((s.sec-t0-d)/1.35)%1; s.sec>=t0+d and s.place(f'f{i+1}',(x+.8*sn(int((s.sec-t0-d)/1.35)*2.1),y,z-.8*t*t),(0,20*i,0),k*(1-(1-min(1,t*2.2))**3)*(1 if t<.72 else max(.01,1-(t-.72)/.28)))
def night1(s):
    b=beat(s); m='bhangra' if b<26 else 'wave' if b<28 else 'spin' if b<30 else 'clap'; fires(s); conf(s,8,-1,16,3.6)
    for n,x,y,z in LINE: dance(s,n,x,y,0,m,face=GR if n=='Gran' else None,z=z)
    s.camera((1.2*sn(s.sec*.9),-16.4,5.8),(0,0,4.9),lens=36,push=.22,roll=1.5*sn(s.sec*1.4),focus='Gran',blur=5)
def drop(s):
    import rig; b=beat(s)-32; fires(s,-.6); conf(s,8,-1,16,3.6,.3); dance(s,'Gran',0,-2.6,0,'disco',face=GR)
    for i,(n,x,y,z) in enumerate(LINE[1:]):
        a=.10+.16*i; q=s.ramp(a,a+.34)**2; s.act(n,at=(x,y),yaw=0,head=(0,0,0),face=('sad',dict(o=.3,mo=.4)),R=(-8,20+40*q,0),L=(-8,-20-40*q,0)); p=s.poses[n]; p.q['root']=rig.E(-86*q,0,0); p.loc.z=z+.52*q
    s.camera((.2,-15.4,7.4),(0,-.4,3.6),lens=37,push=.20,roll=-1.5,focus='Gran',blur=4)

def shades(s,n,dy=0,dz=0,rx=0): s.sh[n]=(dy,dz,rx)
UP=(0,-70,0)                                                  # no glasses: they wait under the floor, at the drop they fall onto her nose
def ringat(s,x,y,k=1.0,z=0): s.place('ring',(x,y,z),(0,0,0),k*(1+.05*sn(s.sec*7)))
# ---- the story
def a1(s):
    w=s.w('contagious'); dance(s,'Gran',.7,-1.2,0,'disco' if s.sec<w-.2 else 'wave',face=SM); caught(s,'Pia',-1.95,.2,30,at(s,w-.15),'bhangra',calm='plain'); s.camera((.1,-12.0,4.3),(-.45,-.3,3.8),lens=42,push=.22,roll=2,focus='Gran',blur=2.4)
def a2(s):
    f=s.w('feet'); go=s.sec>f-.15; dance(s,'Gran',2.0,1.4,0,'wave',face=GR); 
    if not go: s.act('Uncle',at=(-.35,-.8),yaw=-26*(1-s.ramp(.1,.5)),head=(0,0,-20),face='flat')
    else: dance(s,'Uncle',-.35,-.8,0,'legs',face=('shock',dict(mo=.7,iris=.5,wide=1,by=.09)))
    s.camera((-.6,-10.6,2.2),(.1,-.4,3.35),lens=41,push=.16,roll=-3,focus='Uncle',blur=2.4)
def cl(s,k):
    dance(s,'Gran',-2.05,-.5,0,'kick',face=GR); dance(s,'Sam',2.05,-.3,0,'kick')
def a3(s):
    cl(s,0); t=s.w('fight'); s.act('Teach',at=(0,1.5),yaw=0,head=(-3,5*sn(s.sec*17)*(s.sec>t),0),face=('mad',dict(o=.6)),R=(-60,0,34),L=(-60,0,-34)); s.camera((.3,-13.0,4.9),(0,.4,3.95),lens=42,push=.24,roll=-2,focus='Teach',blur=2.8)
def a4(s):
    w=s.w('two'); cl(s,1); caught(s,'Teach',0,1.5,0,at(s,w-.15),'twist',calm=('mad',dict(o=.75,tilt=.05)),R=(-60,0,34),L=(-60,0,-34),head=(-3,6*sn(s.sec*30)*s.ramp(0,.5),0)); s.camera((-.2,-11.4,4.6),(0,.6,4.0),lens=43,push=.20,roll=2.5,focus='Teach',blur=2.4)
def a5(s):
    g=s.w('gap'); dance(s,'Gran',1.15,-1.9,0,'wave',face=GR); k=s.pop(g-.05,g+.2)*(s.sec>g-.05); k>.02 and ringat(s,-1.15,-1.9,1.15*k)
    for n,x,y,o in(('Sam',-2.55,1.6,0),('Teach',0,2.3,0),('Pia',2.5,1.7,0)): dance(s,n,x,y,0,'wave')
    s.camera((-.1,-14.6,6.2),(0,-.6,3.2),lens=39,push=.20,roll=-1.5,focus='Gran',blur=4)
def a6(s):
    ringat(s,.75,-1.7,1.1); s.act('Sam',at=(-1.25,.2),yaw=22,head=(12*s.ramp(.1,.4),0,14),face=('plain',dict(o=.96,c=-.3,by=.04))); dance(s,'Gran',3.0,-1.5,0,'wave',face=GR); s.camera((-.2,-10.6,5.6),(-.1,-.4,3.1),lens=43,push=.18,roll=2,focus='Sam',blur=2.4)
def a7(s):
    ringat(s,0,-2.6,1.1); w=s.w('she') if any(q[0].lower()=='she' for q in s.cut['words']) else .8
    for i,(n,x,y,z) in enumerate(LINE[1:]): l=s.ramp(w+.1*i,w+.1*i+.4); s.act(n,at=(x,y),yaw=0,head=(5*l,0,(-1)**i*10*l),face=('sad',dict(o=.86,by=.06,bs=-.2)) if s.sec>w else ('plain',dict(o=.92,c=0)),up=z,R=(-3,3,0),L=(-3,-3,0))
    s.camera((.2,-16.2,6.0),(0,0,4.6),lens=37,push=.18,roll=0,focus=(0,-1,2),blur=5)
def hold(s,n,face,head,k=.52,dz=0):
    s.act(n,at=(.55,0),yaw=-6,head=head,face=face); shades(s,n,*UP); c=(.45,-1.75,2.75+dz); s.place('photo',c,(-28,0,-6),k); s.reach(n,'R',(c[0]-.85,c[1]+.1,c[2]-.05)); s.reach(n,'L',(c[0]+.85,c[1]+.1,c[2]-.05))
def a8(s):
    q=s.ramp(.1,.9); hold(s,'Gran',('sad',dict(o=.86,gz=-.8,by=.06,bs=-.2,blush=.6)),(15,0,3*sn(s.sec*1.6))); tears(s,'Gran',0,.7,0,1.3); s.walk('Sam',(-3.4,2.9),42,1.5,q,face=('plain',dict(by=.05,bs=-.12,c=-.2))); s.camera((.1,-11.6,4.7),(-.25,0,3.7),lens=43,push=.22,roll=-1,focus='Gran',blur=2.4)
def a9(s):
    s.act('Gran',at=(.55,3.2),yaw=0,head=(24,0,0),face=('sad',dict(o=.86))); shades(s,'Gran',*UP); s.place('photo',(-.05,-2.2,4.25),(-6,1.5*sn(s.sec*1.5),3),.86); s.camera((.25,-9.2,4.35),(-.10,-2.2,4.2),lens=46,push=.13,roll=1,focus=(0,-2.4,4.2),blur=2.0)
def a10(s):
    w=s.w('stood'); q=s.ramp(w-.25,w+.30); ringat(s,-1.35,-.4,1.2,.07); s.walk('Sam',(-3.33,1.51),46,2.75,q,face=('soft',dict(c=.8,o=.85)),head=(0,0,20*q))
    if s.sec>w+.35: s.act('Sam',at=(-1.35,-.4),yaw=46*(1-s.ramp(w+.35,w+.6)),head=(0,0,16),face=('smile',dict(c=1)),up=.12*s.arc(w+.35,w+.6))
    l=s.ramp(w+.1,w+.5); s.act('Gran',at=(1.45,-.2),yaw=-14*l,head=(12*(1-l),0,-18*l),face=('sad',dict(o=.86,by=.06,bs=-.2)) if s.sec<w+.3 else ('soft',dict(o=.95,c=.95,by=.05,blush=.85))); shades(s,'Gran',*UP); s.camera((.1,-12.2,4.5),(.0,-.2,3.6),lens=41,push=.12,roll=1,focus='Gran',blur=2.6)
def d1(s):
    b=beat(s); l=1-min(1,s.sec/.24); m='bhangra' if b<12 else 'spin'; dance(s,'Gran',1.35,-.3,0,m,face=GR); shades(s,'Gran',0,2.4*l*l,0); dance(s,'Sam',-1.35,-.3,0,m); s.camera((.3*sn(s.sec*1.4),-12.0,4.2),(0,-.2,3.8),lens=44,push=.18,roll=-2,focus='Gran',blur=2.6); conf(s,7,-1,16,2.6,.5)
def e1(s):
    fires(s,-.8); conf(s,8,-1,16,3.4)
    for n,x,y,z in LINE: dance(s,n,x*(1.27 if y<0 else 1.1),-1.4 if y<0 else y,0,'wave',face=GR if n=='Gran' else None,z=z)
    s.camera((-.6,-15.4,5.6),(0,0,4.7),lens=36,push=.22,roll=-1.5,focus='Gran',blur=5)
def e2(s):
    fires(s,-.3); conf(s,8,-1,16,3.4,.3); T=('sad',dict(o=.03,mo=.34,c=-.6,by=.07,bs=-.18))
    for n,x,y,z in LINE: dance(s,n,x*(1.27 if y<0 else 1.1),-1.4 if y<0 else y,0,'disco' if n=='Gran' else 'tired',face=GR if n=='Gran' else T,z=z)
    s.camera((.4,-14.6,5.4),(0,0,4.6),lens=36,push=.16,roll=2,focus='Gran',blur=5)
R_,C_,D_,N_='room_dark','class_day','street_day','sq_dark'
# story shots: (shot, set, words, pause after); the dance: (shot, set, end in beats of the first version's grid)
TALK=[(a1,D_,7,.22),(a2,D_,7,.45),(a3,C_,6,.22),(a4,C_,4,.80),(a5,D_,9,.20),(a6,D_,3,.45),(a7,N_,8,.55),(a8,R_,6,.25),(a9,R_,4,.65),(a10,R_,5,.95)]
DANCE=[(d1,R_,14),(day1,D_,20),(solo('Gran','disco',3),N_,21),(solo('Sam','bhangra',-3),N_,22),(solo('Teach','twist',3),N_,23),(solo('Bo','clap',-3),N_,24),(night1,N_,32)]
TAIL=[(e1,N_,5,.12),(e2,N_,4,0)]
SHOTS=[(f,st) for f,st,*_ in TALK+DANCE+TAIL]
WHIP={11:1,12:-1,16:-1}; PUNCH=(13,14,15,16); FLASH=(11,17)      # by shot number
CAPS=[[(17,'BO'),(17.6,'TOO!'),19.8],[(24.1,'THE'),(24.6,'WHOLE'),(25.2,'TOWN!','n'),28]]
CAPS=[[tuple([w[0]*P]+list(w[1:])) for w in g[:-1]]+[g[-1]*P] for g in CAPS]
YC=[.80]*10+[.80]*7+[.82,.82]
LINES=[dict(say='',shot=f,set=st,who='Narrator',y=y,pad=0) for (f,st),y in zip(SHOTS,YC)]
NARRATOR=dict(voice='',caption='white'); HIGHLIGHT={k:'#FFE21A' for k in("GRANDMA'S",'DANCE','CONTAGIOUS','FEET','FIGHT','TWO','SECONDS','GAP',"DIDN'T","GRANDPA'S",'PHOTO','HIS','STOOD','NOBODY','STOP')}; TINT={}
WIDTH,HEIGHT,SAMPLES=1080,1920,20
