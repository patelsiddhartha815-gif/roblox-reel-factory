"""zed: a street at dawn built round a bed (street_dark), the moon (moon_dark)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W,jsets as J,vfx
from common import *; from rooms import *
def street():
    m=mats((96,70,84)); sky(90,(255,176,120),(214,92,150),(58,34,120),-8,60,130); [cloud(x,80,z,s,(255,176,170)) for x,z,s in((-22,30,4.6),(20,24,4.0),(-9,44,3.6),(26,46,4.4))]; st=K.mat('glow_star',(255,240,210),emit=1.8); q=np.random.default_rng(4); [K.ball('star',(.16,)*3,st,loc=(q.uniform(-40,40),88,q.uniform(38,66))) for _ in range(70)]
    mn=K.mat('glow_moon',(255,240,220),.9,emit=.75); K.ball('moon',(6.5,1.0,6.5),mn,loc=(12,84,43)).visible_shadow=False; [K.ball('mcr',(r_,.2,r_),K.mat('glow_mcr',(226,200,196),.9,emit=.55),loc=(12+a,82.9,43+b)) for a,b,r_ in((-2.4,1.6,1.3),(1.8,2.6,.9),(.8,-2.2,1.5),(-2.6,-2.6,.8),(3.4,-.6,.8))]
    K.box('ground',(140,150,.4),K.mat('pave',(196,170,186),.92),loc=(0,46,-.2)); K.box('road',(9.5,150,.05),K.mat('road',(92,82,112),.92),loc=(0,46,.0)); [K.box('dash',(.26,1.8,.02),m['cream'],loc=(0,y,.035),bev=.005,seg=1) for y in np.arange(5,80,4.2)]; [K.box('kerb',(.4,150,.28),m['cream'],loc=(sd*4.9,46,.10),bev=.05) for sd in(-1,1)]
    C=((240,150,110),(150,120,210),(110,170,190),(230,170,90),(200,110,150),(120,180,140)); A=('red','teal','yel','pur','blue','red')
    for j,y in enumerate((12,23,35)): J.tall(m,-9.4,y,7.2,(11.5,14,12.4)[j],C[2*j],A[j],j+1); J.tall(m,9.4,y+1,7.2,(13,11.4,14)[j],C[2*j+1],A[j+3],j+7)
    for x,y in((-5.6,3.4),(5.6,3.4),(-5.6,18),(5.6,18)): K.cyl('lp',.10,6.2,m['ink'],loc=(x,y,3.1)); K.ball('lb',(.40,)*3,K.mat('glow_lb',(255,226,170),emit=2.4),loc=(x,y,6.4))
    for x,y,t,rz in((-4.0,-.4,'SHHH!',.25),(4.0,-.2,'QUIET',-.25)): K.cyl('sp',.07,3.0,m['steel'],loc=(x,y,1.5)); K.box('sg',(1.9,.12,.95),m['yel'],loc=(x,y-.06,3.0),rot=(0,0,rz),bev=.08); text(t,.46,m['ink'],(x+.04*rz,y-.15,3.0),(pi/2,0,rz))
    for x,y in((-3.1,-2.6),(3.1,-2.6),(-3.3,2.6),(3.3,2.6)): o=K.mat('cone',(255,120,40),.5); K.cyl('cb',.42,.08,o,loc=(x,y,.05)); K.new('cn',[(x+.30*cos(a),y+.30*sin(a),.08) for a in np.linspace(0,2*pi,20,endpoint=False)]+[(x,y,1.05)],[(i,(i+1)%20,20) for i in range(20)],o)
    night(420,430,230,1.5,.42,(1,.78,.62),(.72,.50,1)); O['sun'].data.color=(1,.62,.44); W.area('sk',(0,34,30),(0,8,0),5200,16,(.80,.50,1),False); W.area('fr',(0,2,12),(0,26,9),5200,10,(1,.74,.66),False)
def moon():
    sky(70,(40,30,90),(20,16,60),(8,6,30),-20,40,90); st=K.mat('glow_star',(255,240,210),emit=2.0); q=np.random.default_rng(8); [K.ball('star',(.13,)*3,st,loc=(q.uniform(-26,26),66,q.uniform(-6,44))) for _ in range(150)]
    g=K.mat('mgr',(214,206,226),.97); K.ball('ms',(15,15,15),g,loc=(0,6,-14.6)); d=K.mat('mcr2',(170,160,190),.97); q=np.random.default_rng(2)
    for x,y,r_ in((-3.4,1.5,1.2),(3.2,3.4,1.5),(1.9,-.6,.7),(-1.6,5.4,1.0),(-5.0,5.0,1.2)): z=-14.6+math.sqrt(max(0,225-x*x-(y-6)**2)); K.ball('cr',(r_,r_*.8,.10),d,loc=(x,y,z+.01)); K.roll('crr',[(x+r_*cos(t),y+r_*.8*sin(t),z+.05) for t in np.linspace(0,6.283,30)],.14,.12,g,n=40,k=8)
    K.ball('earth',(5.2,5.2,5.2),K.mat('glow_ea',(70,150,240),.6,emit=.35),loc=(8.5,46,15)); [K.ball('land',(a,1.2,b),K.mat('glow_el',(96,200,120),.8,emit=.3),loc=(8.5+x,41.6,15+z)) for x,z,a,b in((-1.6,1.4,1.7,1.1),(1.8,-.6,1.4,1.6),(-.6,-2.6,1.2,.7))]
    K.cyl('fpole',.05,6.2,K.mat('stl',(190,196,210),.3),loc=(-2.75,2.6,2.2)); K.box('flag',(1.5,.05,.95),K.mat('flg',(236,70,90),.7),loc=(-1.97,2.6,4.7),bev=.02); text('OOPS',.36,K.mat('flt',(255,250,240),.6),(-1.97,2.55,4.7)); night(420,520,200,.9,.20,(.80,.84,1),(.60,.70,1))
W.SETS.clear(); W.SETS.update(street_dark=street,moon_dark=moon)
def bed():
    e=K.empty('PROP_bed'); w=W.timber('bedw',(150,90,70)); b=lambda n,s,m_,l,**k:K.box(n,s,m_,e,l,**k); b('mat',(3.3,4.8,.62),K.mat('mattr',(250,244,250),.9,sheen=.3),(0,-.1,1.0),bev=.16,seg=5); b('fr',(3.6,5.0,.34),w,(0,-.1,.60),bev=.06); b('hb',(3.8,.34,3.5),w,(0,2.35,1.9),bev=.12); b('hbi',(3.0,.10,1.5),K.mat('hbi',(112,70,220),.8,sheen=.5),(0,2.15,2.7),bev=.10,seg=5); [b('lg',(.34,.34,.9),w,(x,y,.42),bev=.05) for x in(-1.6,1.6) for y in(-2.3,2.2)]
    [K.ball('kb',(.26,)*3,K.mat('gold',(255,190,46),.25,coat=.5),e,(x,2.35,3.75)) for x in(-1.75,1.75)]; return e
def blanket():
    e=K.empty('PROP_blanket'); m=K.mat('blk',(84,62,200),.9,sheen=.5); K.box('bk',(3.5,3.5,.95),m,e,(0,-.72,1.52),bev=.30,seg=6); K.box('bf',(3.54,.62,.99),K.mat('blf',(240,232,255),.9),e,(0,.86,1.54),bev=.22,seg=5); s=K.mat('glow_bst',(255,220,110),.5,emit=.5); q=np.random.default_rng(3)
    for _ in range(16): x,y=q.uniform(-1.4,1.4),q.uniform(-2.2,.4); K.cyl('st',.11,.02,s,e,(x,y,2.005),seg=5)
    for _ in range(12): x,z=q.uniform(-1.4,1.4),q.uniform(1.2,1.85); K.cyl('st',.11,.02,s,e,(x,-2.475,z),(pi/2,0,0),seg=5)
    return e
def pillow():
    e=K.empty('PROP_pillow'); K.box('pl',(2.2,.66,1.4),K.mat('plw',(255,250,255),.92,sheen=.5),e,bev=.30,seg=7); t=text('Zz',.62,K.mat('plt',(112,70,220),.7),(0,0,0)); t.parent=e; t.location=(0,-.345,0); return e
def dog(name,c,c2):
    def f():
        e=K.empty('PROP_'+name); a=K.mat('dg'+name,c,.9); d=K.mat('dk'+name,c2,.9); k=K.mat('dgk',(30,20,26),.3,coat=.6); b=lambda n,s,m_,l,r=(0,0,0),v=.10:K.box(n,s,m_,e,l,r,bev=v,seg=4); b('bd',(1.0,1.9,.95),a,(0,.5,1.1)); [b('lg',(.3,.32,.8),a,(x,y,.4)) for x in(-.32,.32) for y in(-.2,1.2)]; b('hd',(1.15,1.0,1.05),a,(0,-.75,1.95)); b('mz',(.62,.45,.48),K.mat('dgm',(255,244,230),.9),(0,-1.32,1.75)); K.ball('ns',(.15,.10,.11),k,e,(0,-1.56,1.90)); [K.ball('ey',(.10,.06,.13),k,e,(x,-1.25,2.12)) for x in(-.27,.27)]; [b('er',(.34,.16,.72),d,(x*.68,-.7,2.1),(0,x*.25,0)) for x in(-1,1)]; b('tl',(.18,.75,.18),d,(0,1.7,1.6),(.6,0,0),.06); return e
    return f
def bubble(name,t,w):
    def f():
        e=K.empty('PROP_'+name); m=K.mat('glow_bub',(255,255,255),.6,emit=.9); K.box('bb',(w,.06,.66),m,e,(0,.05,0),bev=.20,seg=6); K.new('bt',[(-.2,.04,-.3),(.12,.04,-.3),(-.24,.04,-.66)],[(0,1,2)],m,e,smooth=False); o=text(t,.34,K.mat('bubt',(50,34,70),.6),(0,0,0)); o.parent=e; o.location=(0,-.01,0); return e
    return f
def clock():
    """the alarm clock giant, feet at the origin, face to -Y, about 16 high"""
    e=K.empty('PROP_clock'); R=K.mat('ckr',(214,34,48),.22,spec=.7,coat=.9); G=K.mat('ckg',(255,190,60),.22,coat=.8,spec=.8); D=K.mat('ckd',(36,28,48),.4,coat=.5); F=K.mat('glow_ckf',(250,226,190),.85,emit=.06); cy=lambda n,r_,h,m_,l,rot=(pi/2,0,0),**k:K.cyl(n,r_,h,m_,e,l,rot,**k)
    cy('case',4.3,2.6,R,(0,0,8.4),bev=.35,seg=72); cy('rim',4.45,.5,G,(0,-1.25,8.4),bev=.16,seg=72); cy('dial',3.85,.14,F,(0,-1.50,8.4),seg=72)
    for i in range(12): a=i*pi/6; K.box('tk',(.20 if i%3 else .34,.08,.55 if i%3 else .8),D,e,(3.25*sin(a),-1.60,8.4+3.25*cos(a)),(0,a,0),bev=.03)
    for sd in(-1,1):
        K.ball('wh',(.95,.30,.80),K.mat('glow_cw',(255,250,236),.4,emit=.10),e,(sd*1.35,-1.55,9.4)); K.ball('ir',(.42,.16,.44),K.mat('glow_ci',(232,10,16),.35,emit=.8),e,(sd*1.20,-1.84,9.3)); K.box('br',(1.9,.22,.36),D,e,(sd*1.34,-1.86,10.0),(0,-sd*.42,0),bev=.10)
        K.ball('bell',(1.55,1.55,1.25),G,e,(sd*2.25,0,13.0),(0,sd*.42,0)); K.cyl('bp',.24,1.2,D,e,(sd*1.95,0,12.1),(0,sd*.42,0)); K.ball('bt',(.30,)*3,R,e,(sd*2.75,0,14.15)); K.cyl('leg',.62,4.6,D,e,(sd*1.9,0,2.6),(0,sd*.10,0),bev=.1); K.box('ft',(2.1,3.0,1.1),R,e,(sd*2.05,-.5,.55),bev=.35,seg=6)
    K.box('sn',(2.9,.5,1.0),K.mat('snr',(90,60,220),.3,coat=.8),e,(0,-1.65,5.75),bev=.20,seg=5); t=text('SNOOZE',.62,K.mat('glow_snt',(255,255,255),emit=1.4),(0,0,0),depth=.05); t.parent=e; t.location=(0,-1.96,5.75); return e
def mouth():
    """his shouting mouth"""
    e=K.empty('PROP_mouth'); K.ball('m',(1.35,.12,.75),K.mat('ckm',(70,8,20),.6),e); [K.box('t',(.36,.14,.34),K.mat('teeth',(255,252,240),.3,coat=.5),e,(-.72+.36*i,-.10,.46-.10*abs(i-2)*.6),bev=.06) for i in range(5)]; K.ball('tn',(.7,.10,.26),K.mat('tng',(240,80,100),.5),e,(0,-.10,-.42)); return e
def hammer():
    e=K.empty('PROP_hammer'); D=K.mat('ckd',(36,28,48),.4,coat=.5); K.cyl('hs',.16,2.0,D,e,(0,0,-1.0)); K.ball('hh',(.55,)*3,K.mat('ckg',(255,190,60),.22,coat=.8),e); return e
def arm(name):
    def f(): e=K.empty('PROP_'+name); K.cyl('a',.52,1,K.mat('ckd',(36,28,48),.4,coat=.5),e,(0,0,.5),bev=.0,seg=24); return e
    return f
def glove(name):
    def f(): e=K.empty('PROP_'+name); m=K.mat('glv',(255,250,244),.6,sheen=.3); K.ball('p',(1.15,.85,1.1),m,e); [K.ball('f',(.36,.36,.85),m,e,(-.85+.57*i,-.15,-1.15+.12*abs(i-1.5)),(.25,0,0)) for i in range(4)]; K.ball('th',(.36,.36,.75),m,e,(1.2,-.1,-.2),(0,-.7,0)); K.roll('cf',[(.95*cos(t),.75*sin(t),1.0) for t in np.linspace(0,6.283,24)],.22,.28,K.mat('ckr',(214,34,48),.22,coat=.9),e,n=30,k=8); return e
    return f
W.PROPS.clear(); W.PROPS.update(bed=bed,blanket=blanket,pillow=pillow,dog1=dog('dog1',(240,180,110),(150,92,50)),dog2=dog('dog2',(250,244,236),(70,60,76)),bub1=bubble('bub1','woof...',1.9),bub2=bubble('bub2','shhh!',1.5),clock=clock,mouth=mouth,hammer=hammer,arm1=arm('arm1'),arm2=arm('arm2'),glv1=glove('glv1'),glv2=glove('glv2'),z1=None,z2=None,z3=None,**vfx.PROPS)
def finger():
    e=K.empty('PROP_finger'); K.box('fg',(.28,.28,.95),K.mat('fing',(246,216,202),.62),e,(0,0,-.40),bev=.09,seg=5); return e
W.PROPS['finger']=finger
def zed_(i):
    def f(): e=K.empty(f'PROP_z{i}'); o=text('Z',.8,K.mat('glow_zz',(190,160,255),emit=2.0),(0,0,0),depth=.05); o.parent=e; return e
    return f
for i in(1,2,3): W.PROPS[f'z{i}']=zed_(i)
