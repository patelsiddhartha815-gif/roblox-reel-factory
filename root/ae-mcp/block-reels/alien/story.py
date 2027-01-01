"""ALIEN ({BRAND}, 31 Dec 2026, id al). Eleven-second pick-up line reel: aliens take Sam, scan the brain for the most beautiful thing on Earth, find YOU, and are on their way. The green light at the end is the first frame again (loop)."""
import math,os,sys,json
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); from helpers import *
import importlib.util as _u
_s=_u.spec_from_file_location('js','{ROOT}/ae-mcp/block-reels/jacket/story.py'); _m=_u.module_from_spec(_s); _s.loader.exec_module(_m); Z=dict(voice='',caption='white')
CAST={'Sam':{**_m.CAST['Sam'],'extras':[],'top':dict(kind='sweater',colour=(60,150,230),stripes=((255,250,240),(255,206,80)))}}
AL=dict(**Z,scale=.72,skin=(122,226,146),lashes='short',eyes=((6,8,20),(24,30,60),(110,160,200)),brow=(122,226,146),blush=(255,130,190),boots=(90,80,150),soles=(150,255,190),trousers=(74,66,140))
CAST['Zip']={**AL,'hair':dict(style='antennas',dark=(70,170,100),mid=(110,214,136),light=(255,110,200)),'top':dict(kind='sweater',colour=(150,120,240),stripes=((150,255,190),(255,130,210)))}
CAST['Zap']={**AL,'scale':.66,'hair':dict(style='antennas',dark=(70,170,100),mid=(110,214,136),light=(255,226,90)),'top':dict(kind='sweater',colour=(70,180,200),stripes=((255,226,110),(255,255,255)))}
def float_(s,n,x,y,zc,rx,ry,rz=0):
    """body turns round its own middle in the air"""
    import rig; from mathutils import Vector as V
    p=s.poses[n]; Q=rig.E(0,0,rz)@rig.E(rx,ry,0); p.q['root']=Q; p.loc=V((x,y,zc))-Q@V((0,0,2.7*CAST[n].get('scale',1)))
def hearts(s,x,y,z,n=8,t0=0,sp=.8,spread=1.6,h=2.4,k=1.0):
    for i in range(n):
        t=((s.sec-t0)*sp+i*.137)%1
        if s.sec>=t0+i*.10: a=i*2.4; s.place(f'h{i}',(x+spread*sn(a)*(.4+t),y-.25*(i%3),z+h*t),(0,16*sn(s.sec*5+i),0),k*(.5+.2*(i%3))*min(1,t*6,(1-t)*5)+.01)
def took(s):
    z=3.4+2.6*s.ease(s.t); w=sn(s.sec*11); s.act('Sam',at=(0,-1),yaw=0,head=(-8,10*sn(s.sec*6),6*w),face=('shock',dict(mo=.95 if False else .7,r=.4,w=.10,iris=.5,wide=1,by=.09)),R=(-150+30*w,34,0),L=(-150-30*w,-34,0),blink=False); float_(s,'Sam',.25*sn(s.sec*2.6),-1,z,14*sn(s.sec*3.1),-16+26*sn(s.sec*2.2+.4),22*sn(s.sec*1.7)); p=s.poses['Sam']; import rig; p.q['LR']=rig.E(-30*w,0,0); p.q['LL']=rig.E(30*w,0,0)
    s.place('ufo',(0,-1,11.0+.12*sn(s.sec*5)),(3*sn(s.sec*2),3*sn(s.sec*2.6),s.sec*70)); s.place('beam',(0,-1,10.0),(0,0,s.sec*40)); s.camera((.9,-13.6,2.3),(0,-1,5.7),lens=30,push=.13,roll=3*sn(s.sec*2),focus='Sam',blur=4)
def al(s,n,x,y,yaw,face='happy',up=0,**k): s.act(n,at=(x,y),yaw=yaw,face=face,up=up,**k)
def scan(s):
    z=2.0*sn(s.sec*30); s.act('Sam',at=(0,.30),yaw=0,head=(0,z,z),face=('shock',dict(mo=.30,w=.09,iris=.42,wide=1,by=.09)),up=.35,R=(-4,14,0),L=(-4,-14,0),blink=False); h=facep(s,'Sam',0,.60,-.60); s.place('halo',(h.x,h.y,h.z+.02+.24*sn(s.sec*9)),(0,0,0),1.12)
    b=abs(sn(s.sec*8)); al(s,'Zip',-1.62,-1.5,28,('happy',dict(o=1,happy=0,wide=.6,mo=.3*b,cat=0,c=.9)),up=.15*b,head=(-10,6*sn(s.sec*7),-8)); s.reach('Zip','L',(-.75,-.4,4.2)); al(s,'Zap',1.62,-1.7,-30,('happy',dict(o=1,happy=0,wide=.6,mo=.3-.3*b,cat=0,c=.9)),up=.15-.15*b,head=(-12,-6*sn(s.sec*7),8)); s.reach('Zap','R',(.8,-.5,3.8))
    s.camera((-.3,-12.4,4.0),(0,0,4.0),lens=39,push=.16,roll=-2,focus='Sam',blur=2.6)
def screen(s):
    d=s.w('beautiful')-.10; y=s.w('earth')-.02; c=(0,4.05,8.25); g=s.sec>=y; k=lambda a:s.pop(a,a+.2)
    if s.sec<d: s.place('pizza',c,(0,8*sn(s.sec*7),0),1.15*k(-.1))
    elif not g: s.place('dog',c,(0,8*sn(s.sec*7),0),1.1*k(d))
    else: s.place('you',c,(0,3*sn(s.sec*6),0),1.0*k(y)+.05*abs(sn(s.sec*9))); hearts(s,0,3.4,9.3,8,y+.05,1.0,2.6,2.2,1.5)
    s.act('Sam',at=(0,.30),yaw=0,head=(-4,0,14*sn(s.sec*2)),face=('smile',dict(blush=.95,c=.9,by=.03)) if g else ('plain',dict(o=.95,by=.04)),up=.35); q=facep(s,'Sam',0,.60,-.60); s.place('halo',(q.x,q.y,q.z),(0,0,0),1.12)
    j=.45*abs(sn((s.sec-y)*9))*g
    for n,x,sd,o in(('Zip',-1.9,1,0),('Zap',1.9,-1,.5)): t=s.ramp(y+.1,y+.35); al(s,n,x,-1.6,sd*(168-110*t),('shock',dict(mo=.8,wide=1)) if g and s.sec<y+.4 else ('happy',dict(mo=.5,cat=0,w=.12)) if g else 'plain',up=j,head=(-22*(1-t),0,0),R=(-160*g,0,10*g),L=(-160*g,0,-10*g))
    s.camera((.3,-13.2,5.0),(0,1.5,6.35),lens=37,push=.14,roll=1.5,focus=(0,4,8),blur=6)
def land(s):
    f=.24; t=min(1,s.sec/f); q=s.sec>f; r=s.ramp(f+.16,f+.45); s.act('Sam',at=(0,-1.2),yaw=0,head=(18*(1-r)*q,0,-6*r),face=('shock',dict(mo=.6)) if not q else ('happy',dict(happy=0,o=.9,c=.35,w=.09,cat=0,by=.07,bs=-.18,blush=.8)),up=6.5*(1-t*t),lean=12*(1-r)*q,R=(-20-40*r,20+34*r,0),L=(-20-40*r,-20-34*r,0))
    for i in range(8):
        a=i*.785; e=(s.sec-f)/.55
        if 0<e<1: s.place(f'p{i}',(2.4*e*math.cos(a),-1.2+1.6*e*math.sin(a),.25+.5*e),size=(1+1.7*e)*(1-e)+.01)
    s.place('ufo',(3.0,16,13.5+.2*sn(s.sec*4)),(8,-10,s.sec*70)); s.camera((-.3,-11.6,3.6),(0,-1.2,3.5),lens=40,push=.20,roll=-2,focus='Sam',blur=3,shake=1.6*s.arc(f,f+.25))
def you(s):
    w=s.cut['words']; y=w[-1][1]; e=y+w[-1][2]; L=s.length; g=s.pop(y-.05,y+.16)*(s.sec>y-.05); up=s.ramp(L-1.15,L-.75); a=s.ease(min(1,s.sec/(L-.35)))
    s.act('Sam',at=(-.25,-1.6),yaw=6,head=(-2-20*up,-9*g*(1-up),-5+3*sn(s.sec*2.2)),face=('smug',dict(c=1,w=.115,cat=.2,o=.74,blush=.8)) if s.sec>e else ('smile',dict(c=.8,o=.9)),lean=5*g,R=(-20,16,0),L=(-14,-14,0),up=.05*abs(sn(s.sec*6.4))*(s.sec>e))
    if g>.02 and up<.95: s.reach('Sam','L',(.42-.2*g,-6.5,3.35+.3*up))
    s.sec>e and hearts(s,.1,-1.4,5.0,8,e,.62,1.7,2.4,1.05); s.place('ufo',(3.2-3.0*a,26-22*a,15.5-3.4*a+.25*sn(s.sec*3)),(10-6*a,-12*(1-a),s.sec*80),1+.0*a); b=s.ramp(L-1.25,L-.95); b>.01 and s.place('beam',(3.2-3.0*a,26-22*a,14.5-3.4*a),(-22*b,0,s.sec*40),(b,b,1.2))
    s.camera((.35,-9.6,3.8),(.0,-1.5,4.65),lens=38,push=.16,roll=1.5,focus='Sam',blur=2.6)
F_,S_='field_dark','ship_dark'
TALK=[(took,F_,5,.25),(scan,S_,4,.10),(screen,S_,8,.75),(land,F_,2,.25),(you,F_,7,3.0)]
LINES=[dict(say='',shot=f,set=st,who='Sam' if i>2 else 'Narrator',y=.82,pad=0) for i,(f,st,*_) in enumerate(TALK)]
NARRATOR=dict(voice='',caption='white'); HIGHLIGHT={k:'#FFE21A' for k in('ALIENS','BRAIN','BEAUTIFUL','EARTH','SORRY','WAY','YOU')}; CAPS=[]; TINT={}
WIDTH,HEIGHT,SAMPLES=1080,1920,20
