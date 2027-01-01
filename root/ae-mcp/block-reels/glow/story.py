"""GLOW ({BRAND}, 2 Jan 2027, id gl). In this town, you light up every time somebody thinks about you. Every night at nine Sam lights up and nobody knows who it is: Grandpa, who has forgotten Sam's name but still opens their book."""
import math,os,sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); from helpers import *
Z=dict(voice='',scale=.95); T_=dict(turn=(255,214,130),glow=True)
CAST={
 'Sam':dict(**Z,**T_,caption='white',skin=(250,212,186),lashes='short',eyes=((26,60,120),(60,130,220),(150,214,255)),brow=(84,52,34),hair=dict(style='messy',dark=(72,40,24),mid=(146,88,50),light=(224,160,100)),top=dict(kind='sweater',colour=(70,120,226),stripes=((255,250,240),(255,206,80))),trousers=(150,110,90),boots=(236,232,226),soles=(236,90,70)),
 'Bo':dict(**Z,caption='white',skin=(252,214,190),lashes='short',eyes=((30,80,60),(60,150,110),(170,236,200)),brow=(150,60,30),hair=dict(style='messy',dark=(150,50,24),mid=(236,116,56),light=(255,186,120)),top=dict(kind='sweater',colour=(110,196,90),stripes=((255,250,240),(255,214,80))),trousers=(64,90,160),boots=(240,236,230),soles=(90,170,130)),
 'Pia':dict(voice='',scale=.90,**T_,caption='white',skin=(198,140,104),lashes='long',eyes=((50,26,16),(120,68,36),(214,150,90)),brow=(40,24,24),hair=dict(style='ponytail',dark=(30,16,24),mid=(76,44,54),light=(156,100,104)),top=dict(kind='sweater',colour=(250,120,170),stripes=((255,250,240),(120,210,220))),trousers=(120,90,190),boots=(255,244,238),soles=(140,200,150)),
 'Mum':dict(voice='',scale=1.0,caption='white',skin=(250,210,188),lashes='long',eyes=((60,90,40),(130,170,70),(214,240,150)),brow=(110,56,40),hair=dict(style='bob',dark=(96,40,30),mid=(190,94,60),light=(250,176,120)),top=dict(kind='sweater',colour=(150,96,210),stripes=((255,250,240),(250,160,90))),trousers=(60,110,130),boots=(150,70,80),soles=(255,236,214)),
 'Teach':dict(voice='',scale=1.06,**T_,caption='white',skin=(226,176,146),lashes='long',eyes=((30,50,90),(70,110,180),(160,200,250)),brow=(40,36,46),hair=dict(style='bob',dark=(24,24,36),mid=(60,60,84),light=(130,134,170)),top=dict(kind='jacket',colour=(226,90,100),yoke=(180,60,80),thread=(255,236,190)),trousers=(56,54,76),boots=(60,44,50),soles=(200,180,170),extras=['glasses']),
 'Chef':dict(voice='',scale=1.06,**T_,caption='white',skin=(236,186,154),lashes='short',eyes=((60,40,26),(140,92,54),(220,166,104)),brow=(50,34,30),hair=dict(style='messy',dark=(36,26,30),mid=(84,62,60),light=(150,120,110)),top=dict(kind='jacket',colour=(232,70,60),yoke=(250,240,226),thread=(255,214,120)),trousers=(240,236,230),boots=(60,50,60),soles=(210,190,160)),
 'Gramps':dict(voice='',scale=1.04,**T_,caption='white',skin=(244,204,180),lashes='short',eyes=((40,70,100),(96,150,190),(190,226,250)),brow=(190,190,200),hair=dict(style='messy',dark=(130,130,146),mid=(204,204,216),light=(250,250,255)),top=dict(kind='sweater',colour=(84,150,110),stripes=((255,246,226),(214,160,90))),trousers=(110,90,84),boots=(150,90,70),soles=(170,110,84),extras=['glasses']),
}
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def breathe(s,k): return k*(1+.06*sn(s.sec*5))
def bub(s,p,x,y,z,t0,k=1.0): q=s.pop(t0,t0+.25) if s.sec>=t0 else 0; q>.02 and s.place(p,(x,y,z+.06*sn(s.sec*3)),(0,3*sn(s.sec*2.2),0),k*q)
# ---------- street ----------
def hook(s):
    w=s.w('light'); g=.35+.10*sn(s.sec*22)*(s.sec<w)+.80*s.pop(w-.1,w+.2)*(s.sec>w-.1); s.glow('Pia',g); s.act('Pia',at=(-1.1,-.3),yaw=10*sn(s.sec*2),head=(-6+6*sn(s.sec*3),6*sn(s.sec*4),0),face=('shock',dict(mo=.35)) if s.sec<w+.35 else 'happy',R=(-60-16*s.ramp(w,w+.3),0,-26),L=(-60-16*s.ramp(w,w+.3),0,-6),up=.5*s.arc(w-.05,w+.4)); s.act('Bo',at=(1.6,.9),yaw=-22,head=(0,0,-10),face='shock' if s.sec>w else 'plain',R=(-20,0,0),L=(-10-60*s.ramp(w,w+.3),0,0)); s.camera((-.1,-12.6,4.5),(.1,0,4.35),lens=45,push=.16,roll=-1.5,focus='Pia',blur=3.2)
def think(s):
    w=s.w('thinks'); g=1.1*s.pop(w-.05,w+.25)*(s.sec>w-.05); s.act('Bo',at=(-1.0,-1.2),yaw=14,head=(-10,8+3*sn(s.sec*2),8),face='soft',R=(-10,0,0)); s.reach('Bo','L',(-.55,-2.2,3.5)); bub(s,'bh',.45,-.6,7.1,.10,.95); s.glow('Pia',g); s.act('Pia',at=(1.75,3.6),yaw=-16,head=(0,0,-10+20*s.ramp(w,w+.4)),face='plain' if s.sec<w+.1 else 'shock',up=.3*s.arc(w,w+.35)); s.camera((.2,-12.6,4.6),(.15,0,4.9),lens=45,push=.14,roll=1.5,focus='Bo',blur=5)
def chef(s):
    g=1.25+.05*sn(s.sec*9); s.glow('Chef',g); s.act('Chef',at=(0,-.2),yaw=8*sn(s.sec*3),head=(-4,7*sn(s.sec*6),0),face='smug',L=(-10,0,-4),R=(-92,0,-16),up=.10*abs(sn(s.sec*6))); h=s.handw('Chef','R'); s.place('pizza',(h.x,h.y-.35,h.z+.45),(14,0,s.sec*120),.95); p=facep(s,'Chef',0,.0,.24); s.place('shd',(p.x,p.y,p.z),(0,7*sn(s.sec*6),8*sn(s.sec*3)),1.30); s.camera((.2,-11.4,4.2),(0,0,4.25),lens=45,push=.18,roll=-2,focus='Chef',blur=3.6)
def bopizza(s):
    w=s.w('pizza'); s.act('Bo',at=(-1.0,-1.3),yaw=14,head=(-10,8+4*sn(s.sec*4),8),face='happy' if s.sec>w-.5 else 'soft',R=(-10,0,0),L=(-30,0,0)); bub(s,'bp',.45,-.7,7.1,.15,.98); k=.45+.85*s.pop(.3,.6)*(s.sec>.3); s.glow('Chef',k+.10*sn(s.sec*16)); s.act('Chef',at=(1.9,4.4),yaw=-14,head=(0,6*sn(s.sec*7),0),face='happy',R=(-150,0,-10),L=(-150,0,10),up=.3*abs(sn(s.sec*6))); s.camera((.2,-12.6,4.6),(.15,0,4.9),lens=45,push=.14,roll=1.5,focus='Bo',blur=5)
def went(s):
    g=.28+.05*sn(s.sec*8); s.glow('Sam',g); s.walk('Sam',(.2,7.5),0,7.0,s.sec/max(1,s.length)*.9,head=(0,0,16*sn(s.sec*2.6)),face='plain'); s.camera((-.5,-9.8,3.6),(0,3,3.9),lens=42,push=.06,roll=-1.5,focus='Sam',blur=4)
def closer(s):
    k=s.ramp(.1,s.length-.5); g=.30+.95*k; s.glow('Sam',g); s.walk('Sam',(0,4.2),0,4.6,s.sec/max(1,s.length)*.95,head=(-4*k,0,6*sn(s.sec*2)),face='plain' if k<.4 else ('shock',dict(mo=.2))); s.camera((.4,-11.0,3.9),(0,0,4.2),lens=45,push=.10,roll=1.5,focus='Sam',blur=3.2)
# ---------- class ----------
def teacher(s):
    w=s.w('glows'); s.glow('Teach',.15+1.05*s.pop(w-.08,w+.2)*(s.sec>w-.08)); s.act('Teach',at=(.95,2.6),yaw=5*sn(s.sec*2),head=(2,5*sn(s.sec*3),0),face='smug' if s.sec>w+.2 else 'plain',R=(-6,10,0),L=(-6,-10,0),up=1.5)
    for n,x,y,o in(('Bo',-1.55,-2.0,0),('Sam',1.35,-2.3,2)): s.act(n,at=(x,y),yaw=(-1 if x>0 else 1)*12,head=(-4,7*sn(s.sec*9+o),0),face=('shock',dict(mo=.15+.1*sn(s.sec*12+o))),**(dict(R=(-20,0,0),L=(-20,0,0))),up=.03*abs(sn(s.sec*22+o)))
    s.camera((-.2,-14.6,6.6),(0,0,4.9),lens=45,push=.18,roll=1.5,focus='Teach',blur=3.6)
# ---------- Sam's room ----------
def nine(s):
    w=s.w('light'); g=1.0*s.pop(w-.10,w+.2)*(s.sec>w-.10); s.glow('Sam',g); s.act('Sam',at=(-.05,.2),yaw=-10*(1-s.ramp(w,w+.4)),head=(0,0,-26*(1-s.ramp(w-.1,w+.2))),face='plain' if s.sec<w else ('shock',dict(mo=.3)),R=(-8-52*s.ramp(w,w+.35),0,-10),L=(-8-52*s.ramp(w,w+.35),0,10),up=.35*s.arc(w-.06,w+.34)); s.camera((-.2,-13.0,4.9),(-1.1,0,4.75),lens=44,push=.16,roll=-1.5,focus='Sam',blur=4)
def who(s):
    w=s.w('who'); s.glow('Sam',breathe(s,.95)); s.act('Sam',at=(0,0),yaw=0,head=(12-14*s.ramp(w-.2,w+.15),0,0),face='down' if s.sec<w-.2 else ('burn',dict(o=.95)),R=(-20,0,0),L=(-20,0,0)); [s.reach('Sam',q,(sx*.95,-2.3,3.5+.08*sn(s.sec*4+sx))) for q,sx in(('R',-1),('L',1))]; bub(s,'bq',.45,-.9,6.85,w-.05,.72); s.camera((.1,-9.8,4.9),(.15,0,4.75),lens=45,push=.16,roll=1.5,focus='Sam',blur=2.6)
def mumsleep(s):
    seat(s,'Mum',(-4.9,1.1),1.75,head=(10+3*sn(s.sec*2.4),0,-14),face=('soft',dict(o=0,mo=.12+.1*sn(s.sec*2.4))),blink=False); s.glow('Sam',breathe(s,.8)); s.act('Sam',at=(-2.35,.2),yaw=-40,head=(6,0,-18),face='flat',R=(-20,0,0),L=(-20,0,0))
    for i in range(3): t=(s.sec*.6+i/3)%1; s.place(f'z{i+1}',(-4.3+.9*t,-.6,5.3+1.7*t),(0,12*sn(s.sec*3+i),0),.45+.55*t)
    s.camera((-3.3,-12.0,4.6),(-3.65,0,4.0),lens=45,push=.18,roll=-1.5,focus='Mum',blur=3.2)
# ---------- Grandpa ----------
def bookat(s,n='Gramps',dz=0,k=.78,x=None):
    p=s.poses[n]; q=p.loc; s.place('book',(q.x if x is None else x,q.y-2.15,q.z+2.55+dz),(-38,0,0),k)
def read(s,n,dx=.55):
    p=s.poses[n].loc; [s.reach(n,q,(p.x+sx*dx*1.6,p.y-2.2,p.z+2.5)) for q,sx in(('R',-1),('L',1))]
def window(s):
    w=s.w('window'); s.glow('Sam',.62); s.glow('Gramps',0); s.act('Sam',at=(-1.75,-2.6),yaw=200,head=(-4,0,-6),face='plain',R=(-6,4,0),L=(-6-90*s.ramp(w-.3,w+.1)*0,-4,0)); seat(s,'Gramps',(.75,3.0),3.0,head=(20+3*sn(s.sec*1.6),0,-4),face='soft'); read(s,'Gramps'); bookat(s,dz=.25); s.camera((.5,-13.4,4.7),(.1,0,5.0),lens=44,push=.22,roll=1.5,focus='Gramps',blur=5)
def forgets(s):
    w=s.w('everything'); s.glow('Gramps',0); s.act('Gramps',at=(-.9,-1.0),yaw=-14+28*s.ramp(w-.2,w+.5),head=(0,8*sn(s.sec*2.4),-24+48*s.ramp(w-.3,w+.5)),face=('sad',dict(o=.9,c=-.3)),R=(-10,0,0)); h=(.15,-2.0,5.0); s.reach('Gramps','L',(1.15,-1.7,5.9)); bub(s,'bq',-.25,-.9,7.6,.15,.9); s.camera((.1,-14.2,5.2),(-.2,0,4.75),lens=42,push=.16,roll=-1.5,focus='Gramps',blur=5)
def name(s):
    w=s.w('forgot'); s.glow('Gramps',0); s.glow('Sam',0); s.act('Gramps',at=(1.2,-.6),yaw=-26,head=(6,7*sn(s.sec*2.2),-10),face=('sad',dict(o=.9,c=-.2))); s.act('Sam',at=(-1.3,-1.1),yaw=26,head=(-8+20*s.ramp(w,w+.7),0,12-10*s.ramp(w,w+.7)),face='soft' if s.sec<w else ('sad',dict(o=.7)),R=(-10,0,0),L=(-50*(1-s.ramp(w,w+.5))-6,0,0)); bub(s,'bq',-.15,-.9,7.2,w-.1,.85); s.camera((.2,-15.0,5.1),(.05,0,4.8),lens=45,push=.18,roll=1.5,focus='Sam',blur=3.6)
def stopped(s):
    s.glow('Gramps',0); seat(s,'Gramps',(1.45,1.2),1.85,head=(6+8*s.ramp(.6,1.4),0,-30+6*sn(s.sec)),face=('sad',dict(o=.7)),R=(-36,0,0),L=(-36,0,0)); s.camera((-.1,-14.8,5.0),(.35,0,4.2),lens=44,push=.20,roll=-1.0,focus='Gramps',blur=4)
def nine2(s):
    w=s.w('nine'); s.glow('Gramps',0); seat(s,'Gramps',(-1.45,1.2),1.85,yaw=0,head=(-8+4*s.ramp(w,w+.3),-6,-22+22*s.ramp(w,w+.3)),face='plain' if s.sec<w else 'soft',R=(-30,0,0),L=(-30,0,0)); q=s.ramp(w-.3,w+.1); s.place('book',(-1.45,-1.0,3.20+.25*q),(-38,0,0),.8); read(s,'Gramps'); s.camera((-1.6,-12.8,5.0),(-2.0,0,5.0),lens=43,push=.16,roll=1.5,focus='Gramps',blur=5)
def ours(s):
    s.glow('Gramps',0); s.act('Gramps',at=(0,2.6),yaw=0,head=(24,4*sn(s.sec*1.6),0),face='soft',R=(-60,0,-6),L=(-60,0,6),up=.55); s.place('book',(0,-1.1,3.05),(-24,0,1.5*sn(s.sec*1.5)),1.15); [s.reach('Gramps',q,(sx*2.1,-.9,3.1)) for q,sx in(('R',-1),('L',1))]; s.camera((.1,-9.6,5.6),(0,-.4,4.0),lens=45,push=.20,roll=-1.5,focus=(0,-1.2,3.4),blur=3.2)
def both(s,g,gs,fg,fs,hg=(18,0,0),hs=(18,0,0)):
    s.glow('Gramps',g); s.glow('Sam',gs); seat(s,'Gramps',(1.12,1.0),1.85,yaw=-4,head=hg,face=fg,R=(-50,0,0),L=(-40,0,6)); seat(s,'Sam',(-1.20,1.0),1.85,yaw=4,head=hs,face=fs,R=(-40,0,-6),L=(-50,0,0)); s.place('book',(-.05,-1.25,2.50),(-46,0,0),.90); s.reach('Sam','R',(-1.75,-1.2,2.35)); s.reach('Gramps','L',(1.75,-1.2,2.35)); s.reach('Sam','L',(-.55,-1.5,2.1)); s.reach('Gramps','R',(.55,-1.5,2.1))
def reads(s):
    both(s,0,breathe(s,.68),'soft',talk(s,'plain',.8,o=.6),hg=(16,0,-4),hs=(14+3*sn(s.sec*2.4),0,6*sn(s.sec*1.8))); s.camera((-.2,-13.2,5.0),(0,0,4.35),lens=45,push=.20,roll=1.5,focus='Sam',blur=4)
def litup(s):
    w=s.w('lit'); g=1.15*smooth((s.sec-w+.05)/.55); q=s.ramp(w+.35,w+.85); both(s,g,.68+.37*min(1,g),'soft' if s.sec<w+.1 else 'happy',('shock',dict(mo=.15)) if w<s.sec<w+.55 else ('happy' if s.sec>=w+.55 else 'soft'),hg=(14-14*s.ramp(w,w+.3),0,-26*q),hs=(12-14*s.ramp(w,w+.3),0,26*q)); s.camera((.1,-12.6,5.0),(0,0,4.35),lens=45,push=.18,roll=0,focus='Gramps',blur=4)
S_,C_,B_,W_,G_='street_dark','class_dark','bed_dark','win_dark','gramps_dark'
LINES=[
 dict(say='In this town, you light up',shot=hook,src=(0,0,5),set=S_,y=.84), dict(say='every time somebody thinks about you.',shot=think,src=(0,6,11),set=S_,y=.84), dict(say='My teacher glows before every test.',shot=teacher,src=(1,0,5),set=C_,y=.86), dict(say='The pizza man never goes dark.',shot=chef,src=(1,6,11),set=S_,y=.85),
 dict(say='And every night at nine, I light up too.',shot=nine,src=(2,0,8),set=B_,y=.84), dict(say='Nobody knew who it was.',shot=who,src=(2,9,13),set=B_,y=.84), dict(say='Mum was asleep.',shot=mumsleep,src=(3,0,2),set=B_,y=.84), dict(say='And Bo only thinks about pizza.',shot=bopizza,src=(3,3,8),set=S_,y=.84),
 dict(say='So one night, I went looking.',shot=went,src=(4,0,5),set=S_,y=.85), dict(say='The closer I got, the brighter I got.',shot=closer,src=(4,6,13),set=S_,y=.85), dict(say="It was Grandpa's window.",shot=window,src=(5,0,3),set=W_,y=.85),
 dict(say='Grandpa forgets everything now.',shot=forgets,src=(6,0,3),set=G_,y=.85), dict(say='He even forgot my name.',shot=name,src=(6,4,8),set=G_,y=.85), dict(say='So we stopped visiting.',shot=stopped,src=(6,9,12),set=G_,y=.85),
 dict(say='But every night at nine,',shot=nine2,src=(7,0,4),set=G_,y=.85), dict(say='he still opens our book.',shot=ours,src=(7,5,9),set=G_,y=.88), dict(say='So I sat down and read to him.',shot=reads,src=(8,0,7),set=G_,y=.86), dict(say='And Grandpa lit up.',shot=litup,src=(8,8,11),set=G_,y=.86)]
PADS=(.25,.50,.40,.55,.50,.87,1.13,.60,.35,.60,1.0,.45,.75,.90,.60,.95,.70,2.4)
for l,p in zip(LINES,PADS): l.setdefault('who','Narrator'); l['pad']=p
NARRATOR=dict(voice='',caption='white')
HIGHLIGHT={k:'#FFD23A' for k in('LIGHT','UP','THINKS','GLOWS','TEST','PIZZA','NEVER','NINE','NOBODY','WHO','ASLEEP','CLOSER','BRIGHTER',"GRANDPA'S",'WINDOW','FORGETS','EVERYTHING','FORGOT','NAME','STOPPED','STILL','BOOK','READ','GRANDPA','LIT')}
WIDTH,HEIGHT,SAMPLES=1080,1920,20
TP={4:.86}
