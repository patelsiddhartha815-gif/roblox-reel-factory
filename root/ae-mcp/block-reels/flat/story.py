"""FLAT ({BRAND}, 2 Jan 2027, id fp). In this town, every time you lose rock paper scissors, you go flat. On Sundays something comes to play that has never lost: it only has two fingers, and scared people open their hands. Sam has both arms in plaster: two rocks."""
import math,os,sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); from helpers import *
Z=dict(voice='',scale=.95)
CAST={
 'Sam':dict(**Z,caption='white',skin=(250,212,186),lashes='short',eyes=((26,60,120),(60,130,220),(150,214,255)),brow=(84,52,34),hair=dict(style='messy',dark=(72,40,24),mid=(146,88,50),light=(224,160,100)),top=dict(kind='sweater',colour=(70,120,226),stripes=((255,250,240),(255,206,80))),trousers=(196,150,104),boots=(236,232,226),soles=(236,90,70)),
 'Bo':dict(**Z,caption='white',skin=(252,214,190),lashes='short',eyes=((30,80,60),(60,150,110),(170,236,200)),brow=(150,60,30),hair=dict(style='messy',dark=(150,50,24),mid=(236,116,56),light=(255,186,120)),top=dict(kind='sweater',colour=(110,196,90),stripes=((255,250,240),(255,214,80))),trousers=(64,90,160),boots=(240,236,230),soles=(90,170,130)),
 'Pia':dict(voice='',scale=.90,caption='white',skin=(198,140,104),lashes='long',eyes=((50,26,16),(120,68,36),(214,150,90)),brow=(40,24,24),hair=dict(style='ponytail',dark=(30,16,24),mid=(76,44,54),light=(156,100,104)),top=dict(kind='sweater',colour=(250,120,170),stripes=((255,250,240),(120,210,220))),trousers=(120,90,190),boots=(255,244,238),soles=(140,200,150)),
 'Mum':dict(voice='',scale=1.0,caption='white',skin=(250,210,188),lashes='long',eyes=((60,90,40),(130,170,70),(214,240,150)),brow=(110,56,40),hair=dict(style='bob',dark=(96,40,30),mid=(190,94,60),light=(250,176,120)),top=dict(kind='sweater',colour=(150,96,210),stripes=((255,250,240),(250,160,90))),trousers=(60,110,130),boots=(150,70,80),soles=(255,236,214)),
 'Dad':dict(voice='',scale=1.06,caption='white',skin=(244,200,172),lashes='short',eyes=((60,40,26),(140,92,54),(220,166,104)),brow=(70,44,30),hair=dict(style='messy',dark=(60,36,26),mid=(126,78,50),light=(200,142,96)),top=dict(kind='jacket',colour=(236,90,70),yoke=(180,50,54),thread=(255,226,150)),trousers=(80,90,140),boots=(120,80,60),soles=(220,200,170)),
 'Ivy':dict(voice='',scale=.92,caption='white',skin=(252,216,196),lashes='long',eyes=((90,40,110),(170,90,200),(236,180,255)),brow=(110,60,40),hair=dict(style='ponytail',dark=(110,60,30),mid=(214,140,70),light=(255,216,140)),top=dict(kind='sweater',colour=(255,196,70),stripes=((255,250,240),(236,80,110))),trousers=(190,80,120),boots=(255,244,238),soles=(140,120,220)),
 'Baby':dict(voice='',scale=.58,caption='white',skin=(255,220,200),lashes='short',eyes=((26,60,120),(60,130,220),(150,214,255)),brow=(150,100,60),hair=dict(style='messy',dark=(150,96,50),mid=(224,166,96),light=(255,224,160)),top=dict(kind='sweater',colour=(255,240,214),stripes=((250,120,150),(90,190,220))),trousers=(255,214,120),boots=(250,120,150),soles=(255,250,240)),
 'Teach':dict(voice='',scale=1.0,caption='white',skin=(226,176,146),lashes='long',eyes=((30,50,90),(70,110,180),(160,200,250)),brow=(40,36,46),hair=dict(style='bob',dark=(24,24,36),mid=(60,60,84),light=(130,134,170)),top=dict(kind='jacket',colour=(60,160,170),yoke=(36,110,130),thread=(255,236,190)),trousers=(56,54,76),boots=(60,44,50),soles=(200,180,170),extras=['glasses']),
 'It':dict(voice='',scale=1.30,caption='#FF6A5A',skin=(74,66,112),lashes='short',blush=(110,70,140),eyes=((150,60,0),(255,170,30),(255,240,140)),brow=(20,16,34),hair=dict(style='messy',dark=(8,6,18),mid=(26,22,46),light=(70,62,110)),top=dict(kind='jacket',colour=(44,38,70),yoke=(28,24,48),thread=(140,120,190)),trousers=(30,26,50),boots=(18,14,30),soles=(90,80,130)),
}
def smooth(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def flat(s,n,t0,thin=.045):
    """goes flat at second t0: one frame fat, then thin, with a paper wobble afterwards"""
    t=s.sec-t0
    if t<-.10: return 0
    if t<0: q=(t+.10)/.10; s.shape(n,1-.10*q,1+.25*q,1-.06*q); return 0
    q=min(1,t/.10); o=.16*math.exp(-t*7)*math.cos(t*24); s.shape(n,1+o,1-(1-thin)*q,1-o*.6); return 1
def gest(s,n,side,prop,k=.95,dy=-.30,dz=.38,roll=0,yaw=0):
    """emoji hand over the real one, palm to the camera"""
    h=s.handw(n,side); th=s.shapes.get(n,(1,1,1))[1]; s.place(prop,(h.x,h.y+dy*min(1,th+.15),h.z+dz),(0,roll,yaw),(k,k*max(.10,min(1,th)),k))
def up2(s,n,i,k=.95,wob=0,**kw):
    for side,j in(('R',0),('L',1)): gest(s,n,side,f'pa{i+j}',k,roll=(-8 if side=='R' else 8)+wob*sn(s.sec*17+j),**kw)
UP=dict(R=(-168,0,-16),L=(-168,0,16))
def castarms(s,n='Sam'): s.hold(n,'R','caR'); s.hold(n,'L','caL')
def claws(s,at,a,roll=0,k=1.0,y=0):
    """two long fingers, a = half opening in degrees"""
    s.place('pal',at,(0,roll,y),k); [s.place(p,(at[0]+k*q*.27*math.cos(math.radians(roll)),at[1]-.02*q,at[2]-k*q*.27*sn(math.radians(roll))+.02),(0,roll+q*a,y),k) for p,q in(('cl1',-1),('cl2',1))]
# ---------- day: how the game works ----------
def hook(s):
    T=.52; b=abs(sn(s.sec*math.pi/.26))*(s.sec<T) ; w=s.w('scissors'); d=s.sec-T; won=smooth(d/.25)
    s.act('Pia',at=(-1.28,-.1),yaw=12*(1-won*.3),head=(-4-4*won,6*sn(s.sec*7)*won,10*(1-won)),face='happy' if d>.12 else 'smug',R=(-8,0,0),L=(-62-40*b-88*won,0,8-26*won),up=.30*abs(sn(d*8))*won*math.exp(-max(0,d-1.2)))
    s.act('Bo',at=(1.28,-.1),yaw=-12+(66*sn(d*3.4)*math.exp(-d*.12) if d>0 else 0),head=(0,0,-8 if d<0 else 0),face='plain' if d<-.02 else ('shock',dict(mo=.55)),L=(-8,0,0),R=(-62-40*b-20*won,0,-8),blink=d<0)
    flat(s,'Bo',T); gest(s,'Pia','L','pa0',1.0,dz=.35); gest(s,'Bo','R','ro0',1.0,dz=.20)
    s.camera((.05,-13.6,5.0),(0,0,4.15),lens=47,push=.14,roll=-1.5,focus=(0,-1.4,4),blur=3.2)
def thin(s):
    w=s.w('flat'); q=smooth(s.sec/max(.3,w+.05)); y=-20+108*q if s.sec<w+1.05 else 88-50*smooth((s.sec-w-1.05)/.5); s.act('Bo',at=(0,0),yaw=y,head=(0,0,0),face=('shock',dict(mo=.35)) if s.sec<w+1.2 else 'flat',R=(-3,2,0),L=(-3,-2,0),up=.10+.10*sn(s.sec*5),blink=False,roll=5*sn(s.sec*4.2)); s.shape('Bo',1,.045,1)
    s.act('Pia',at=(-1.9,2.1),yaw=30,head=(0,8*sn(s.sec*3),0),face='stare' if s.sec>w else 'plain'); s.camera((.2,-10.6,4.8),(-.1,0,4.1),lens=47,push=.20,roll=1.5,focus='Bo',blur=2.4)
def mum(s):
    w=s.w('baby'); F=6.0; s.act('Mum',at=(F,3.02),yaw=0,head=(0,-7,0),face=('flat',dict(o=.55)) if s.sec>.5 else 'shock',R=(-150,0,-26),L=(-150,0,26),up=1.15-.16*smooth(s.sec/1.4),roll=3); s.shape('Mum',1,.05,1); up2(s,'Mum',0,.90,dy=-.16)
    for i,(x,z) in enumerate(((-1.35,7.15),(1.40,7.2),(-.80,3.35),(.85,3.30))): s.place(f'mg{i}',(F+x,2.82,z-.0),(0,0,0),1.15)
    j=.28*abs(sn(s.sec*9))*(s.sec>w-.1); s.act('Baby',at=(F+1.05,-.9),yaw=-12,head=(-8,8*sn(s.sec*6),6),face='happy' if s.sec>w-.1 else 'smug',L=(-10,0,0),R=(-155,0,-10),up=j); gest(s,'Baby','R','sc0',.78,dz=.34)
    s.camera((F+.3,-12.2,4.9),(F+.05,1,4.35),lens=45,push=.18,roll=1.5,focus=(F,2.4,5),blur=4.5)
def dad(s):
    w=s.w('bookmark'); s.place('book',(-.35,0,0),(0,0,-6)); s.act('Dad',at=(-.25,0),yaw=-6,head=(0,6*sn(s.sec*2.6),0),face='smile' if s.sec<w else ('smug',dict(o=.5)),R=(-160+10*sn(s.sec*7)*(s.sec>w),0,-20),L=(-160,0,20),up=1.02+.10*sn(s.sec*3),roll=4*sn(s.sec*2.2)); s.shape('Dad',1,.05,1); up2(s,'Dad',0,.95,dy=-.1)
    s.act('Sam',at=(2.75,-.6),yaw=-16,head=(-8,0,18),face='flat',R=(-6,3,0),L=(-6,-3,0)); castarms(s); s.camera((.2,-16.6,5.0),(.55,0,4.35),lens=47,push=.18,roll=-1.5,focus=(0,-.9,4),blur=4.0)
# ---------- dusk: it comes ----------
def itb(s,x,y,k=1.0,yaw=0,head=(0,0,0),face='creep',R=(-3,4,0),L=(-3,-4,0),up=0,lean=0,blink=False): s.size('It',k); s.act('It',at=(x,y),yaw=yaw,head=head,face=face,R=R,L=L,up=up,lean=lean,blink=blink); s.shape('It',.88,.88,1.34)
def comes(s):
    w=s.w('it'); st=s.sec*2.1; x=-.2+.35*sn(st*math.pi); y=33-3.2*s.sec; s.size('It',2.15); p=s.act('It',at=(x,y),yaw=5*sn(st*math.pi),head=(6,9*sn(s.sec*2.2),0),face=('creep',dict(o=1,wide=.4)),R=(-40+10*sn(st*math.pi),0,0),L=(-40-10*sn(st*math.pi),0,0),blink=False); s.shape('It',.80,.80,1.42)
    q=s.poses['It']; q.q['LR']=__import__('rig').E(24*sn(st*math.pi),0,0); q.q['LL']=__import__('rig').E(-24*sn(st*math.pi),0,0); a=14+13*abs(sn(s.sec*5.2)); h=s.handw('It','L'); claws(s,(h.x+.2,h.y-1.2,h.z+1.0),a,roll=8,k=2.0)
    s.camera((.4,-12.0,2.9),(0,10,6.4),lens=36,push=.14,roll=-2,focus='It',blur=9)
def line_(s,fat=None,y0=0,wind=1):
    """three people pegged to the washing line by their open hands"""
    s.place('rope',(0,y0,0)); k=0
    for i,(n,x) in enumerate((('Teach',-3.0),('Bo',0.0),('Pia',3.0))):
        u=0 if fat is None else fat[i]; sc=CAST[n]['scale']; sw=wind*(1-u)*16*sn(s.sec*2.6+i*.9); hop=max(0,u)*0; z=6.02-5.05*sc
        if u>0: z=max(0,z-(s.sec-s.T[i])**2*16) if hasattr(s,'T') else z
        s.act(n,at=(x,y0-.02-.25*u),yaw=sw,head=(2-8*u,6*sn(s.sec*2+i)*(1-u),0),face=(('happy',dict(mo=.5)) if u>.5 else ('shock',dict(mo=.3,o=.95))),R=(-178,0,-2),L=(-178,0,2),up=z,blink=i*.4+.3)
        pop=1+.22*math.exp(-max(0,s.sec-s.T[i])*7)*math.cos((s.sec-s.T[i])*22) if u>0 else 1; s.shape(n,2-pop if u>0 else 1,(.05+.95*u)*(pop if u>0 else 1),2-pop if u>0 else 1); up2(s,n,2*i,.80,dz=.05,dy=-.34*u)
        for sd in(-1,1):
            if k<6: s.place(f'pg{k}',(x+sd*.62,y0-.10,6.18),(0,8*sn(s.sec*3+k),0),1.15)
            k+=1
def never(s):
    w=s.w('never'); line_(s); s.size('It',1.9); s.act('It',at=(.6,11),yaw=8,head=(8,-14+10*s.ramp(w,w+.5),-6),face=('creep',dict(c=1.1)),R=(-20,0,0),L=(-20,0,0),blink=False); s.shape('It',.84,.84,1.40); s.camera((-.3,-20,4.6),(0,1,6.2),lens=42,push=.16,roll=1.5,focus='Bo',blur=8)
# ---------- at Sam's house ----------
def both(s):
    w=s.w('arms'); r=s.w('rock'); q=s.pop(w-.3,w-.05); k=s.arc(r-.05,r+.28); s.act('Sam',at=(0,-.6),yaw=0,head=(4-8*q,5*sn(s.sec*3),0),face='flat' if s.sec<r-.1 else ('smug',dict(c=-.2,by=.03)),R=(-20-112*q,0,-26+38*k),L=(-20-112*q,0,26-38*k),up=.10*k); castarms(s); s.camera((.1,-11.6,4.8),(0,-.6,4.3),lens=45,push=.18,roll=-1.5,focus=(0,-1.8,4.3),blur=2.6)
def knock(s):
    w=s.w('knocked'); j=sum(s.arc(w+.02+.20*i,w+.14+.20*i) for i in range(3)); s.place('door',(-1.86,5.15,0),(0,0,-2.2*j)); q=s.ramp(w,w+.3); s.act('Sam',at=(-1.45,-.5),yaw=-4+14*q,head=(0,0,-4+22*q),face='plain' if s.sec<w+.08 else 'shock',R=(-8,3,0),L=(-8-50*q,-3,0),up=.22*s.arc(w+.02,w+.22)); castarms(s); s.act('Ivy',at=(1.45,-.3),yaw=4-14*q,head=(0,0,4-22*q),face='plain' if s.sec<w+.12 else 'shock',up=.22*s.arc(w+.06,w+.26))
    s.camera((.1,-14.2,5.0),(0,0,4.6),lens=45,push=.18,roll=1.5,focus=(0,-.8,4.4),blur=3.6,shake=.8*j)
def chant(s):
    T=[s.w(k) for k in('rock','paper','scissors')]; b=max(s.arc(t-.16,t+.16) for t in T); last=s.sec>T[2]-.02; s.place('door',(-1.86,5.15,0),(0,0,-104)); itb(s,0,3.9,.94,head=(6-5*b,-10+4*sn(s.sec*2),0),face='creep',R=(-14,6,0),L=(-104-14*b,0,16),lean=7); h=s.handw('It','L'); a=(24 if s.sec-T[2]<.18 else 24-20*abs(sn((s.sec-T[2]-.18)*9))) if last else 5; claws(s,(h.x-.10,h.y-1.0,h.z+.30+.5*b),a,roll=-6,k=1.15)
    s.camera((.2,-11.5,3.5),(.45,4,5.3),lens=40,push=.20,roll=-2,focus='It',blur=3.4)
def hands(s):
    w=s.w('hands'); q=s.pop(w-.22,w+.06); s.act('Ivy',at=(0,-.2),yaw=-4,head=(-2,6*sn(s.sec*13)*.5,0),face=('shock',dict(mo=.5+.2*sn(s.sec*20))),R=(-30-134*q,0,-14),L=(-30-134*q,0,14),up=.05*abs(sn(s.sec*14))); q>.25 and up2(s,'Ivy',0,1.02,wob=5); s.camera((.1,-12.4,4.5),(0,0,4.8),lens=45,push=.20,roll=1.5,focus=(0,-.9,4.6),blur=2.6)
def paper(s):
    w=s.w('paper'); T=w+.10; c=smooth((s.sec-.1)/.5); t=s.sec-T; s.act('Ivy',at=(0,-.2),yaw=(0 if t<0 else 62*smooth(t/.35)+14*sn(t*4)),head=(0,0,0),face=('shock',dict(mo=.6)),**UP,up=0 if t<0 else .35*math.exp(-t*2)*abs(sn(t*5))+.05,roll=0 if t<0 else 7*sn(t*4),blink=False); f=flat(s,'Ivy',T); up2(s,'Ivy',0,1.02,wob=4*(t<0)); a=27*(1-smooth((t+.10)/.10)) if t<.2 else 27*smooth((t-.2)/.3); claws(s,(.9+1.2*(1-c)+1.6*smooth((t-.15)/.5),-3.4,2.2-1.2*(1-c)-1.4*smooth((t-.15)/.5)),a,roll=-17,k=.95); s.camera((-.1,-12.4,4.6),(0,0,4.7),lens=45,push=.16,roll=-1.5,focus=(0,-.9,4.6),blur=3.0,shake=.7*s.arc(T,T+.2))
def mine(s):
    w=s.w('up'); q=s.pop(w-.25,w+.05); s.act('Sam',at=(0,-.2),yaw=0,head=(-4,5*sn(s.sec*15)*.5,0),face=('burn',dict(o=1)) if s.sec>.2 else 'shock',R=(-40-118*q,0,-16),L=(-40-118*q,0,16),up=.05*abs(sn(s.sec*14))); castarms(s); s.act('Ivy',at=(-2.35,2.3),yaw=20+10*sn(s.sec*3),head=(0,0,0),face=('shock',dict(mo=.2)),**UP,up=.12+.08*sn(s.sec*4),blink=False,roll=-9); s.shape('Ivy',1,.05,1); up2(s,'Ivy',0,1.0); s.camera((.15,-11.0,4.5),(0,0,4.7),lens=45,push=.18,roll=1.5,focus=(0,-.9,4.6),blur=3.0)
def rocks(s):
    w=s.w('still'); T=s.w('rocks')+.06; t=s.sec-T; c=smooth(s.sec/max(.2,w)); s.act('Sam',at=(-1.0,0),yaw=42,head=(2,0,-16),face=('burn',dict(o=.3+.7*(t>.12))) if t<.3 else ('shock',dict(mo=.2)),R=(-30,0,-10),L=(-100,0,20),blink=False); s.reach('Sam','L',(2.6,-2.6,3.9)); castarms(s); n=.10*sn(t*40)*math.exp(-t*6) if t>0 else 0; a=30*(1-smooth((t+.12)/.12)) if t<0 else 11+10*abs(sn(t*12))*math.exp(-t*5); claws(s,(3.55-1.0*c+.9*smooth((t-.25)/.4)+n,-2.5,3.75),a,roll=-88,k=1.0)
    for i in range(7):
        if t>0: u=i*.9; s.place(f'ch{i}',(1.0+.9*t*1.6*sn(u*2.3),-3.3-.4*(i%3),3.9+t*(3.0+.7*math.cos(u*3))-7*t*t),(t*300+i*40,t*200,0),1.0)
    s.camera((.0,-12.8,4.5),(.05,-1,4.2),lens=47,push=.18,roll=-2,focus=(.5,-2.6,4),blur=3.2,shake=1.0*s.arc(T,T+.25))
def two(s):
    w=s.w('two'); itb(s,-.75,3.4,.92,yaw=10,head=(12,4*sn(s.sec*3),16),face=('stare',dict(o=1,wide=.5)) if s.sec<w else ('sad',dict(o=.9,wide=.2)),L=(-112,0,14),R=(-10,4,0),lean=4); h=s.handw('It','L'); a=18+8*sn(s.sec*6); claws(s,(h.x+.10,h.y-.7,h.z+.1),a,roll=6,k=1.25); s.place('door',(-1.86,5.15,0),(0,0,-104)); s.camera((.3,-11.8,4.6),(.25,3.4,6.1),lens=42,push=.16,roll=1.5,focus='It',blur=3.0)
def only(s):
    w=s.w('scissors'); T=w+.10; t=s.sec-T; itb(s,.35,3.4,.92,yaw=0 if t<0 else 54*smooth(t/.35)+12*sn(t*3.6),head=(8,0,0),face=('burn',dict(o=1)) if t<0 else ('shock',dict(mo=.5)),L=(-130,0,-10),R=(-10,4,0),up=0 if t<0 else .2*abs(sn(t*5))); flat(s,'It',T); x=s.shapes['It']; s.shape('It',x[0]*.88,x[1]*.88,x[2]*1.34); h=s.handw('It','L'); claws(s,(h.x+.1,h.y-.5,h.z+.1),14,roll=4,k=1.15); s.place('door',(-1.86,5.15,0),(0,0,-104))
    p=s.pop(T-.24,T-.02); s.act('Sam',at=(-1.55,-1.4),yaw=150,head=(-10,0,0),face='plain',R=(-60,0,0),L=(-70-20*p,0,0)); s.reach('Sam','R',(-.7,2.4,4.2+.6*p)); castarms(s); s.camera((.5,-15.4,5.0),(0,3,5.7),lens=42,push=.18,roll=-1.5,focus='It',blur=4.0,shake=.8*s.arc(T,T+.2))
def scared(s):
    w=s.w('open'); h=s.w('hands'); s.T=[h-.10,h+.10,h+.32]; line_(s,[smooth((s.sec-t)/.10) for t in s.T]); s.camera((-.3,-18.0,5.0),(0,0,4.3),lens=42,push=.18,roll=1.5,focus='Bo',blur=6)
def mat(s):
    import rig; from mathutils import Vector as V
    w=s.w('doormat'); k=abs(sn(s.sec*7.5)); s.size('It',.98); s.act('It',at=(0,0),yaw=0,head=(0,5*sn(s.sec*2),0),face=('flat',dict(o=.45 if k<.5 else .25,c=-.8)) if s.sec>.4 else 'flat',R=(-3,14,0),L=(-3,-14,0),blink=1.6); p=s.poses['It']; p.q['root']=rig.E(-90,0,0); p.loc=V((0,-6.3,.10)); s.shape('It',1.15,.05,1.10); s.place('wel',(0,-3.45,.24),(0,0,0),1.0)
    s.act('Sam',at=(.15+.13*sn(s.sec*15),1.9),yaw=-4,head=(18,6*sn(s.sec*3),0),face='happy' if s.sec>w-.1 else 'smug',R=(-10,6,0),L=(-10,-6,0),up=.16+.06*k); castarms(s); q=s.poses['Sam']; q.q['LR']=rig.E(20*sn(s.sec*15),0,0)
    s.act('Mum',at=(-2.5,3.3),yaw=12,head=(6,5*sn(s.sec*3),-4),face='smile',R=(-10,0,0),L=(-130-16*sn(s.sec*9),0,10)); s.act('Ivy',at=(2.6,3.2),yaw=-12,head=(6,-5*sn(s.sec*3.3),4),face='happy'); s.camera((.1,-13.5,13.5),(0,-1.3,1.6),lens=42,push=.10,roll=0,focus=(0,-.5,2.5),blur=9)
D_,N,L_,H,R_,P_='day','street_dark','street_day','hall_dark','room_dark','porch_day'
LINES=[
 dict(say='In this town, every time you lose rock paper scissors,',shot=hook,src=(0,0,9),set=D_,y=.83), dict(say='you go flat.',shot=thin,src=(0,10,12),set=D_,y=.84), dict(say='Mum lost to the baby.',shot=mum,src=(1,0,4),set=D_,y=.84), dict(say='Dad is a bookmark now.',shot=dad,src=(1,5,9),set=D_,y=.85),
 dict(say='And on Sundays, it comes to play.',shot=comes,src=(2,0,6),set=N,y=.84), dict(say='It has never lost.',shot=never,src=(2,7,10),set=N,y=.85), dict(say='I broke both my arms, so I can only do rock.',shot=both,src=(3,0,10),set=H,y=.82), dict(say='Then it knocked on our door.',shot=knock,src=(4,0,5),set=H,y=.84),
 dict(who='It',say='Rock, paper, scissors.',shot=chant,src=(5,0,2),girl='fp_it',st=-4.5,set=H,y=.84), dict(say='My sister put her hands up.',shot=hands,src=(6,0,5),set=R_,y=.84), dict(say='But open hands are paper.',shot=paper,src=(6,6,10),set=R_,y=.85), dict(say='I put mine up too.',shot=mine,src=(7,0,4),set=R_,y=.84), dict(say='But mine were still rocks.',shot=rocks,src=(7,5,9),set=R_,y=.84),
 dict(say='And it only has two fingers.',shot=two,src=(8,0,5),set=H,y=.84), dict(say='It can only do scissors.',shot=only,src=(8,6,10),set=H,y=.85), dict(say='It never lost, because scared people open their hands.',shot=scared,src=(9,0,8),set=L_,y=.85), dict(say="Now it's our doormat.",shot=mat,src=(10,0,3),set=P_,y=.86)]
PADS=(.10,1.25,.75,.62,.50,.75,.40,.75,.50,.75,.95,.65,.80,.62,1.0,.85,1.6)
for l,p in zip(LINES,PADS): l.setdefault('who','Narrator'); l['pad']=p
NARRATOR=dict(voice='',caption='white')
HIGHLIGHT={k:'#FFE21A' for k in('ROCK','PAPER','SCISSORS','FLAT','BABY','BOOKMARK','SUNDAYS','NEVER','LOST','BOTH','ARMS','KNOCKED','HANDS','STILL','ROCKS','TWO','FINGERS','ONLY','SCARED','OPEN','DOORMAT')}
WIDTH,HEIGHT,SAMPLES=1080,1920,20
TP={1:.94}
