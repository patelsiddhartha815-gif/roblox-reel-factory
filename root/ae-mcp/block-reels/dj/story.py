"""DJ ({BRAND}, 2 Jan 2027, id dj). Trend sound DJ Waley Babu: in this town everybody does whatever the DJ does. He stops the record: they hang in the air. He scratches: they go back and forth. He sneezes: everybody sneezes. Only Grandma does not, and now she is the DJ."""
import math,os,sys,json
_H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(_H,'lib'),_H]; from helpers import *; from tmap import tau,B,strokes,END
import importlib.util as _u
_s=_u.spec_from_file_location('js','{ROOT}/ae-mcp/block-reels/jacket/story.py'); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); C0=_m.CAST
CAST={n:C0[n] for n in('Gran','Uncle','Teach','Pia')}
CAST['Sam']={**C0['Sam'],'extras':[],'top':dict(kind='sweater',colour=(60,150,230),stripes=((255,250,240),(255,206,80)))}
CAST['Bo']={**C0['Bo'],'extras':['shades'],'top':dict(kind='sweater',colour=(120,60,220),stripes=((90,255,220),(255,90,190)))}
try: DR=json.load(open(_H+'/work/t0.json'))['T0']
except Exception: DR=3.5
def rb(s): return ((s.f-1)/30-DR)/B
def cr(b): return math.tanh(2.4*math.cos(math.pi*b))/math.tanh(2.4)
def props_(): return sys.modules['__main__'].props
def joy(b,o=0): return ('happy',dict(mo=.25+.55*abs(sn(b*2.8+o)),cat=0,w=.115,c=.9))
SM=('smug',dict(c=1,w=.115,cat=.2)); GR=('happy',dict(happy=0,o=.8,c=1,w=.125,cat=0,mo=.35)); SH=('shock',dict(mo=.6,iris=.5,wide=1,by=.09))
def legs(s,n,lr=(0,0),ll=(0,0)):
    import rig; p=s.poses[n]; i=p.q['torso'].inverted(); p.q['LR']=i@rig.E(-lr[0],lr[1],0); p.q['LL']=i@rig.E(-ll[0],ll[1],0)
def dance(s,n,x,y,yaw=0,move='bhangra',b=None,face=None,k=1.0,z=0,blink=True,**h):
    b=tau(rb(s)) if b is None else b; c=cr(b)*k; hop=abs(math.sin(math.pi*b))*k; A=dict(R=(-3,3,0),L=(-3,-3,0),roll=0,lean=0,yw=0,lr=0,ll=0,up=.16*hop,hx=0,dx=0)
    if move=='bhangra': A.update(R=(-160+22*c,10,14),L=(-160-22*c,-10,-14),roll=7*c,lr=42*max(0,c),ll=42*max(0,-c),up=.24*hop,hx=10*c)
    if move=='point': A.update(R=(-172*max(0,c)-6,24*max(0,c)+4,0),L=(-172*max(0,-c)-6,-24*max(0,-c)-4,0),roll=11*c,hx=-10*c,dx=.16*c)
    if move=='pat': A.update(R=(-172,-24,0),L=(-30,-46,0),roll=6*c,hx=-6*c)
    if move=='slide': A.update(R=(-84,40*c,0),L=(-84,40*c,0),yw=26*c,roll=8*c,dx=.62*c,hx=8*c,up=.05*hop)
    if move=='kick': A.update(lr=52*max(0,c),ll=52*max(0,-c),R=(-40-60*max(0,-c),14,0),L=(-40-60*max(0,c),-14,0),up=.18*hop,lean=-4)
    if move=='clap': q=.5+.5*abs(c); A.update(R=(-172,26-34*q,0),L=(-172,-26+34*q,0),roll=5*c,up=.28*hop,hx=8*c)
    if move=='shoulder': A.update(R=(-18,20+18*c,0),L=(-18,-20+18*c,0),roll=11*c,hx=-10*c,dx=.12*c,yw=6*c)
    s.act(n,at=(x+A['dx']*k,y),yaw=yaw+A['yw'],head=(-5+7*hop,A['hx'],-.4*A['yw']),face=face or joy(b,x),R=tuple(k*q for q in A['R']),L=tuple(k*q for q in A['L']),lean=A['lean'],roll=A['roll'],up=A['up']+z,blink=blink); legs(s,n,(A['lr']*k,0),(A['ll']*k,0))
CW=(('Sam',-1.75,-4.4),('Pia',1.75,-4.4),('Teach',-2.35,-.2),('Uncle',2.35,-.2)); DX,DY,DZ=0,5.5,2.8
def phones(s,n='Bo'):
    """headphones sit on the head whatever it does"""
    import rig; from mathutils import Vector as V
    p=s.poses[n]; o=props_()['phones']; s.used.add('phones'); q=p.q['root']@p.q['torso']@p.q['head']; o.location=p.world(V((0,0,2.61))+p.q['head']@V((0,.02,.06))); o.rotation_quaternion=q; o.scale=(p.b.scale,)*3
def decks(s,a=None):
    a=tau(rb(s))*200 if a is None else a; [s.place(k,(sd*1.15,DY-1.75,DZ+2.50),(0,0,-a),1) for k,sd in(('rec0',-1),('rec1',1))]
def disco(s,b=None,on=1):
    b=tau(rb(s)) if b is None else b; k=int(math.floor(b+1e-3))%2; s.place(('ta','tb')[k],(0,0,.0))
    for i,x in enumerate((-4.6,-1.7,1.7,4.6)): on and s.place(f'b{i}',(x,8.4,14.5),(5+4*sn(b*.8+i),30*sn(b*math.pi/4+i*1.6),0),1)
def conf(s,z=9,y=-1,n=16,w=3.4,sp=.42,b=None):
    q=s.sec if b is None else b*B
    for i in range(n): t=(q*sp+i*.137)%1; s.place(f'c{i}',(w*sn(i*2.4)+.3*sn(q*3+i),y+1.6*sn(i*1.3),z*(1-t)+.1),(q*300+i*50,q*210,i*40),1)
def dj(s,move,b=None,face=None,n='Bo',**k): dance(s,n,DX,DY,0,move,b=b,face=face or (SM if n=='Bo' else GR),z=DZ+k.pop('z',0),**k); n=='Bo' and phones(s); decks(s)
def crowd(s,move,b=None,face=None,who=('Sam','Pia','Teach','Uncle'),z=0,**k):
    for n,x,y in CW: n in who and dance(s,n,x,y,0,move,b=b,face=face,z=z,**k)
WIDE=dict(lens=41,focus=(0,-2,4),blur=9)
# ---- shots
def hook1(s):
    dj(s,'point'); crowd(s,'point'); disco(s); conf(s,n=10); s.camera((0,-20.0,8.8),(0,-.4,4.75),push=.12,roll=-1,**WIDE)
def hook2(s):
    w=s.w('does')-.04; m='pat' if s.sec<w else 'shoulder'; b=rb(s); q=s.ramp(s.length-.34,s.length-.04); dj(s,m,k=1-.5*q); crowd(s,m,who=('Sam','Pia'),k=1-.5*q,face=joy(b)); disco(s); s.camera((.1,-19.4,8.4),(0,.6,5.1),lens=37,push=.08,roll=1,focus='Bo',blur=6)
def boom(s): dj(s,'bhangra'); crowd(s,'bhangra'); disco(s); conf(s); s.camera((-1.2+2.4*s.t,-19.6,7.6),(0,-.4,4.8),push=.10,roll=2*sn(s.sec*2.4),**WIDE)
def djlean(s): dj(s,'shoulder',face=('smug',dict(c=1,w=.12,cat=.1,mo=.12*abs(cr(rb(s)))))); disco(s); s.camera((.5,-3.6,8.1),(0,DY,7.25),lens=42,push=.18,roll=-3,focus='Bo',blur=2.2)
def copy4(s): crowd(s,'shoulder',who=('Sam','Pia','Teach','Uncle')); disco(s); s.camera((-.4,-18.0,7.2),(0,-2.2,4.0),lens=41,push=.16,roll=3,focus='Sam',blur=4)
JUMP=dict(Sam=(1.55,13,(-30,58,0),(-30,-104,0),(30,24),(-30,-24)),Pia=(1.9,-16,(-160,22,0),(-20,-86,0),(-34,18),(44,-12)),Teach=(2.3,9,(-20,104,0),(-160,-24,0),(48,8),(-26,-26)),Uncle=(1.7,-12,(-84,30,0),(-84,-30,0),(20,30),(20,-30)))
def hang(s,n,x,y,q=1,face=SH,head=(0,0,0),yaw=0,**k):
    z,rl,R,L,a,b_=JUMP[n]; s.act(n,at=(x,y),yaw=yaw,roll=rl*q,head=tuple(head),face=face,R=tuple(v*q for v in R),L=tuple(v*q for v in L),up=z*q,blink=False); legs(s,n,tuple(v*q for v in a),tuple(v*q for v in b_))
def stopdj(s,q=1):
    import rig; s.act('Bo',at=(DX,DY),yaw=0,head=(14-16*s.ramp(.5,.9),6*s.ramp(.5,.9),0),face=SM,R=(-172*q,18,0),L=(-20,-10,0),up=DZ,blink=False); s.reach('Bo','L',(1.15,DY-1.6,DZ+2.75)); phones(s); decks(s,tau(8)*200)
def freeze1(s):
    q=s.pop(-.05,.13); stopdj(s,q); [hang(s,n,x,y,q,face=joy(8.4,x) if s.sec<.5 else SH) for n,x,y in CW]; disco(s,8); conf(s,b=8.0); s.camera((-2.6+4.8*s.ease(s.t),-19.6,6.2),(0,-.8,5.2),push=.06,roll=-1,**WIDE)
def freeze2(s):
    j=.012*sn(s.sec*34); hang(s,'Sam',-.1,-1.4,face=('shock',dict(mo=.12,r=.2,w=.09,iris=.45,wide=1,by=.10,c=-.6)),head=(0,9*sn(s.sec*5.2),0)); hang(s,'Pia',2.6,1.2); hang(s,'Teach',-2.6,2.2); t=(s.sec*.9)%1; s.place('d0',facep(s,'Sam',.50,.30-.75*t,.03),(0,0,0),2.0*min(1,t*6)+.01); disco(s,8); s.camera((.5,-8.3,5.2),(.12+j,-1.4,6.0),lens=44,push=.20,roll=4,focus='Sam',blur=1.8)
def land(s):
    d=s.ramp(0,.11); b=tau(rb(s)); dj(s,'clap')
    for n,x,y in CW:
        if s.sec<.12: hang(s,n,x,y,1-d,face=joy(b))
        else: dance(s,n,x,y,0,'clap')
    for i in range(8):
        a=i*.785; e=(s.sec-.10)/.5
        if 0<e<1: s.place(f'p{i}',(3.4*e*math.cos(a),-1.4+2.0*e*math.sin(a),.3+.5*e),size=(1.2+1.8*e)*(1-e)+.01)
    disco(s); conf(s); s.camera((.6,-19.8,8.0),(0,-.4,4.7),push=.12,roll=2,shake=2.2*s.arc(.09,.36),**WIDE)
def deck(s):
    k=float(strokes(rb(s))); s.act('Bo',at=(DX,DY),yaw=0,head=(22,6*(k-.5),0),face=SM,up=DZ,roll=4*(k-.5)); s.reach('Bo','R',(-1.05+.62*(k-.5),DY-2.0,DZ+2.62)); s.reach('Bo','L',(1.15,DY-1.7,DZ+2.62)); phones(s); decks(s,110*k); disco(s,10); s.camera((-1.5,-2.2,10.5),(-.25,DY-1.1,6.2),lens=40,push=.20,roll=-7,focus=(-1.0,DY-1.7,DZ+2.6),blur=3)
def scr(s):
    k=float(strokes(rb(s)))
    for n,x,y in CW: dance(s,n,x+.9*(k-.5),y,0,'slide',b=k,face=('shock',dict(mo=.3+.5*k,iris=.6,wide=.8,by=.07)))
    s.act('Bo',at=(DX,DY),yaw=0,head=(10,0,0),face=SM,up=DZ); s.reach('Bo','R',(-1.05+.62*(k-.5),DY-2.0,DZ+2.62)); s.reach('Bo','L',(1.15,DY-1.7,DZ+2.62)); phones(s); decks(s,110*k); disco(s,10+k); s.camera((0,-19.8,8.2),(0,-.4,4.75),push=.12,roll=5*(k-.5),**WIDE)
def solo(n,m,roll):
    def f(s): dance(s,n,0,-1.0,0,m,face=('happy',dict(mo=.6,cat=0,w=.12))); disco(s); conf(s,6.8,-1.5,12,1.9,.6); s.camera((.13*roll,-7.6,4.0),(0,-1,4.2),lens=45,push=.18,roll=roll,focus=n,blur=2)
    return f
def nose(s,face,back,mo=0,pos=(.2,-2.7,7.9),lens=44,roll=2,up=0):
    j=sn(s.f*2.1)*.6*back/20; s.act('Bo',at=(DX,DY),yaw=0,lean=-back*.5,head=(-back,j,j),face=face,R=(-20-back,16,0),L=(-20-back,-16,0),up=DZ+up,blink=False); u=s.shU; shades(s,'Bo',-.05,.36*u,-26*u); phones(s); decks(s,0); disco(s,22); s.camera(pos,(0,DY-.2,7.35),lens=lens,push=.16,roll=roll,focus='Bo',blur=2)
def shades(s,n,dy=0,dz=0,rx=0): s.sh[n]=(dy,dz,rx)
def itch(s):
    s.shU=s.pop(.42,.62); t=sn(s.sec*17); nose(s,('plain',dict(o=.62,mo=.05,x=.03*t,w=.07,c=-.3,cat=0,by=.02+.02*t)) ,6*s.ramp(.4,.9))
def aa1(s): s.shU=1; q=s.ease(s.t); nose(s,('sad',dict(o=.42-.34*q,mo=.35+.65*q,r=.25,w=.09+.05*q,cat=0,by=.09)),8+16*q,pos=(-.3,-1.5,7.8),lens=46,roll=-2)
def aa2(s):
    q=s.ease(s.t)
    for n,x,y in CW: s.act(n,at=(x*.95,y),yaw=0,lean=-9*q,head=(-8-18*q,sn(s.f*1.9+x)*1.0,0),face=('sad',dict(o=.42-.34*q,mo=.35+.65*q,r=.25,w=.09+.05*q,cat=0,by=.09)),R=(-20-24*q,16,0),L=(-20-24*q,-16,0),blink=False)
    disco(s,24); s.camera((.3,-17.4,6.2),(0,-2.6,4.2),lens=43,push=.16,roll=2.5,focus='Sam',blur=5)
def granq(s):
    u=s.pop(.42,.62); s.act('Gran',at=(0,-1.0),yaw=0,head=(4,0,7*s.ramp(.9,1.2)-7*s.ramp(1.4,1.6)),face=('flat',dict(o=.62,c=-.35,w=.08,by=.03*u)),R=(-4,5,0),L=(-4,-5,0)); shades(s,'Gran',-.10*u,-.27*u,-6*u); disco(s,26); s.camera((.3,-7.2,4.2),(0,-1,4.0),lens=46,push=.18,roll=0,focus='Gran',blur=1.8)
def aa3(s): s.shU=1; q=s.ease(s.t); nose(s,('sad',dict(o=.05,mo=1,r=.2,w=.155,cat=0,by=.11,bs=-.12)),26+10*q,pos=(.1,-.2,7.8),lens=46,roll=3+3*q)
def choo(s):
    q=s.pop(-.03,.10); s.act('Bo',at=(DX,DY),yaw=0,lean=20*q-6*s.ramp(.4,.65),head=(30*q-46*s.ramp(.38,.62),0,0),face=('mad',dict(o=.02,mo=1.0,w=.13,cat=0,by=-.02)) if s.sec<.42 else ('shock',dict(mo=.5)),R=(-20+70*q,30*q,0),L=(-20+70*q,-30*q,0),up=DZ,blink=False); shades(s,'Bo',-.05,.36,-26); decks(s,0); disco(s,0)
    m=facep(s,'Bo',0,-.3,.1); s.place('phones',(m.x+.9*s.sec*3,m.y-3.2*s.sec*2,m.z+1.1+4.2*s.sec-9*s.sec**2),(s.sec*500,s.sec*300,0),.97)
    for i in range(8):
        t=(s.sec-.02*i)/.62
        if 0<t<1: a=i*2.4; s.place(f'p{i}',(m.x+sn(a)*2.6*t,m.y-.5-4.6*t,m.z-.2+math.cos(a)*1.7*t-.3*t),size=(.5+1.3*t)*min(1,(1-t)*2)+.01)
    s.camera((-.4,-4.4,7.5),(0,DY-1,7.1),lens=40,push=.05,roll=-3,focus='Bo',blur=2.4,shake=2.6*s.arc(0,.5))
def tumble(s,n,x,y,q,sd,z=1.7):
    """blown backwards, lands on the back"""
    import rig; e=q*q*(3-2*q); s.act(n,at=(x,y),yaw=0,head=(0,0,0),face=('shock',dict(mo=.95,r=.7,w=.10,iris=.45,wide=1,by=.09)),R=(-60*(1-q)-8,18+52*q,0),L=(-60*(1-q)-8,-18-52*q,0),blink=False); p=s.poses[n]; p.q['root']=rig.E(0,0,sd*14*q)@rig.E(-86*e,0,0); p.loc.z=.52*e+z*math.sin(math.pi*q); p.loc.y=y+1.6*e; p.loc.x=x+sd*.5*e; legs(s,n,(34*(1-abs(2*q-1)),6),(34*(1-abs(2*q-1)),-6))
def burst(s,t0=0):
    for i in range(16):
        t=(s.sec-t0)/1.5
        if 0<=t<1: a=i*2.4; s.place(f'c{i}',((1.2+3*t)*sn(a)*(1+.3*(i%3)),1.5-3.5*t+math.cos(a)*1.5,5+5.5*t-9.5*t*t+.8*math.cos(i*1.7)),(s.sec*500+i*50,s.sec*300,i*40),1.3)
def fly(s):
    b=rb(s)
    if s.sec<.20: [s.act(n,at=(x,y),yaw=0,lean=18*s.pop(-.03,.08),head=(26*s.pop(-.03,.08),0,0),face=('mad',dict(o=.02,mo=1,w=.13,cat=0)),R=(30,26,0),L=(30,-26,0),blink=False) for n,x,y in CW]
    else: [tumble(s,n,x,y,min(1,max(0,(s.sec-.20-.05*i)/.58)),-1 if x<0 else 1) for i,(n,x,y) in enumerate(CW)]
    s.act('Gran',at=(0,-2.4),yaw=0,head=(0,0,0),face=('flat',dict(o=.62,c=-.35,w=.08)),R=(-4,5,0),L=(-4,-5,0)); burst(s); disco(s)
    for i in range(8):
        t=(s.sec-.03*i)/.7
        if 0<t<1: a=i*.785; s.place(f'p{i}',(3.6*t*math.cos(a),-1+2.4*t*math.sin(a),2.6+.8*t),size=(1.0+2.2*t)*(1-t)+.01)
    s.camera((.4,-19.6,8.0),(0,-.8,4.4),push=.12,roll=-2,shake=2.0*s.arc(.05,.5),**WIDE)
def alone(s):
    for i,(n,x,y) in enumerate(CW): tumble(s,n,x,y,1,-1 if x<0 else 1)
    l=s.ramp(.10,.28)-2*s.ramp(.42,.62); s.act('Gran',at=(0,-2.4),yaw=0,head=(4,0,-34*l),face=('smile',dict(c=.9,w=.10)) if s.sec>.62 else ('flat',dict(o=.6,c=-.2)),R=(-4,5,0),L=(-4,-5,0)); disco(s); s.camera((-.3,-15.4,8.4),(0,-1.6,3.1),lens=41,push=.16,roll=1.5,focus='Gran',blur=5)
def granup(s):
    q=s.pop(.0,.24); g=s.pop(B-.06,B+.14)*(s.sec>B-.06); s.act('Gran',at=(DX,DY),yaw=0,head=(10-18*g,-6*g,0),face=('smug',dict(c=1,w=.12,cat=.1,mo=.25*g)),R=(-8-164*g,18*g,0),L=(-20,-10,0),up=DZ-2.6*(1-q)); s.reach('Gran','L',(1.15,DY-1.6,DZ+2.75)); decks(s); p=facep(s,'Gran',.34,.05,.2); s.place('s0',p,(0,80*s.sec,0),1.5*s.arc(B-.05,B+.40)+.01); disco(s); s.camera((-.5,-3.4,6.9),(0,DY,7.05),lens=41,push=.20,roll=3,focus='Gran',blur=2.2)
def fin(s):
    b=rb(s); e=b>=END-.02
    m='bhangra' if b<END-2 else 'clap'
    for n,x,y in(*CW,('Bo',0,-2.2)):
        if e: g=s.pop(s.length-1.22*B-.04,s.length-1.22*B+.12); s.act(n,at=(x,y),yaw=0,head=(-10,-6,0),face=('happy',dict(mo=.9,cat=0,w=.12)),R=(-172,22*g,0),L=(-30,-40*g,0),roll=9*g,up=.0)
        else: dance(s,n,x,y,0,m)
    if e: g=s.pop(s.length-1.22*B-.04,s.length-1.22*B+.12); s.act('Gran',at=(DX,DY),yaw=0,head=(-8,-6,0),face=GR,R=(-172,22*g,0),L=(-30,-40*g,0),roll=9*g,up=DZ)
    else: dance(s,'Gran',DX,DY,0,m,face=GR,z=DZ)
    decks(s); disco(s,min(b,END)); conf(s); s.camera((0,-20.4,9.0),(0,-.4,4.8),push=.12,roll=1,**WIDE)
S='party_dark'
PLAN=[(hook1,None),(hook2,0),(boom,4),(djlean,6),(copy4,8),(freeze1,10),(freeze2,12),(land,14),(deck,16),(scr,18),(solo('Pia','shoulder',3),19),(solo('Uncle','bhangra',-3),20),(solo('Teach','point',3),21),(solo('Sam','clap',-3),22),(itch,24),(aa1,26),(aa2,28),(granq,30.5),(aa3,32),(choo,33.5),(fly,36),(alone,38),(granup,40),(fin,END+1.22)]
SAY=['In this town, everybody','does whatever the DJ does.']
CAPS=[[(0,'DJ'),(1,'JO'),(2,'KARE'),(4,'SAB','n'),(5,'WAHI'),(6,'KARE'),7.9],[(8.3,'DJ'),(8.8,'NE'),(9.3,'ROKA'),(10,'SAB','n'),(10.6,'FREEZE'),11.95],[(14,'SCRATCH!'),17.9],[(22.3,'DJ'),(22.8,'KO'),(23.4,'CHHEENK','n'),(24.4,'AAYI'),25.9],[(26,'AA...'),(30.5,'AAAA...'),31.95],[(32,'CHHOO!'),35.6],[(36,'SIRF'),(36.6,'DADI'),(37.1,'BACHI','n'),37.95],[(38,'AB'),(38.5,'DJ'),(39,'DADI','n'),46]]
CAPS=[[tuple([w[0]*B]+list(w[1:])) for w in g[:-1]]+[g[-1]*B] for g in CAPS]
SAYS=SAY+['']*(len(PLAN)-2)
LINES=[dict(say=t,shot=f,set=S,who='Narrator',y=.80,pad=0) for (f,_),t in zip(PLAN,SAYS)]
NARRATOR=dict(voice='',caption='white'); HIGHLIGHT={k:'#FFE21A' for k in('TOWN','EVERYBODY','WHATEVER','DJ')}; TINT={11:'purple',12:'none',13:'red',14:'none',20:'none'}
WIDTH,HEIGHT,SAMPLES=1080,1920,20
