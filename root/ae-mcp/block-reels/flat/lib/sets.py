"""flat: a powder-blue kitchen with a cherry floor (day), a red-dusk street with a washing line (street_dark) and the same street in the morning (street_day), a green hall with the front door (hall_dark), the living room opposite (room_dark), the front step (porch_day)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W
from common import *; from rooms import *
O=bpy.data.objects
def tiles(a,b,s=2.0,y0=-9,y1=5.2):
    for i,x in enumerate(np.arange(-10,10.1,s)):
        for j,y in enumerate(np.arange(y0,y1,s)): K.box('tile',(s-.05,s-.05,.2),a if (i+j)%2 else b,loc=(x,y+s/2,-.1),bev=.03,seg=2)
FX=6.0
def day():
    m=mats((206,80,80),(255,214,170)); w=K.mat('wall',(132,200,244),.85,spec=.12); dt=K.mat('dots',(236,248,255),.85); tiles(K.mat('t1',(250,244,236),.35,coat=.3),K.mat('t2',(226,70,84),.35,coat=.3)); x0,x1,z0,z1=-1.9,1.9,4.1,7.7; hole_wall(-13,13,13,5.3,.4,w,x0,x1,z0,z1)
    for i,x in enumerate(np.arange(-9.3,9.4,.95)):
        for z in np.arange(3.6+.5*(i%2),12,1.0):
            if not(x0-.5<x<x1+.5 and z0-.5<z<z1+.5): K.ball('dot',(.13,.02,.13),dt,loc=(x,5.09,z))
    [K.box('frame',(.26,.6,z1-z0+.5),m['trim'],loc=(x,5.15,(z0+z1)/2)) for x in(x0,x1)]; [K.box('frame',(x1-x0+.5,.6,.26),m['trim'],loc=(0,5.15,z)) for z in(z0,z1)]; K.box('mid',(.14,.3,z1-z0),m['trim'],loc=(0,5.2,(z0+z1)/2)); K.box('sill',(x1-x0+1.1,1.0,.2),m['trim'],loc=(0,4.95,z0-.05))
    [K.cyl('pot',.26,.46,m[c],loc=(x,4.75,z0+.3),bev=.05) for x,c in((-1.3,'yel'),(1.3,'teal'))]; [flower(x,4.75,z0+.5,.8,m[c],.28) for x,c in((-1.3,'red'),(1.3,'pink'))]
    sky(26,(255,244,214),(150,216,250),(60,140,228)); cloud(-4,24,13,1.9); cloud(5.5,24.5,16,1.5); K.box('ground',(60,18,.4),K.mat('grass',(120,196,90),.9),loc=(0,15,-.2)); h=K.mat('hedge',(70,150,84),.9); [bush(x,16,2.4,2.2,h,int(x*3)+40) for x in np.arange(-9,9.1,2.4)]
    # counter, cupboards
    for x in(-6.4,-4.4,-2.4,2.4): K.box('cup',(1.94,1.5,2.9),m['red'],loc=(x,4.4,1.45),bev=.05); K.box('cd',(1.6,.1,2.2),K.mat('red2',(244,98,98),.5),loc=(x,3.62,1.5),bev=.05); K.cyl('kn',.09,.14,m['brass'],loc=(x+.6,3.52,2.3),rot=(pi/2,0,0))
    K.box('top',(7.6,1.8,.22),m['cream'],loc=(-4.9,4.35,3.0),bev=.05); K.box('top',(2.2,1.8,.22),m['cream'],loc=(2.4,4.35,3.0),bev=.05); K.box('sink',(4.4,1.5,2.9),m['red'],loc=(0,4.4,1.3),bev=.05)
    K.ball('kett',(.5,.45,.5),m['teal'],loc=(-3.2,4.2,3.6)); K.cyl('kl',.12,.16,m['brass'],loc=(-3.2,4.2,4.15)); K.box('toast',(1.1,.6,.8),m['yel'],loc=(-5.0,4.2,3.5),bev=.14); [K.box('shelf',(2.6,.6,.12),m['WD'],loc=(-5.0,4.9,z)) for z in(5.6,7.3)]
    q=np.random.default_rng(3); [K.cyl('jar',.24,q.uniform(.5,.85),m[c],loc=(-6.0+.5*i,4.8,z+.45),bev=.05) for z in(5.6,7.3) for i,c in enumerate(('pink','teal','cream','yel','blue'))]
    # fridge: Mum hangs on it
    f=K.mat('fridge',(255,206,70),.3,coat=.5); K.box('fr',(3.9,1.9,8.3),f,loc=(FX,4.1,4.15),bev=.30,seg=6); K.box('frl',(3.92,1.94,.07),K.mat('gap',(150,104,40),.6),loc=(FX,4.1,7.15),bev=.01); K.box('frh',(.16,.22,1.7),m['steel'],loc=(FX-1.65,2.98,5.9),bev=.06); K.box('frh',(.16,.22,.6),m['steel'],loc=(FX-1.65,2.98,7.65),bev=.06)
    O['sun'].data.energy=3.6; W.area('back',(0,2.2,8.6),(0,5,4),300,4,(1,.90,.74),False); W.area('frl2',(FX,-4,7),(FX,4,4),240,4,(1,.90,.78),False)
    for p,c in(((FX-4,-5,6.4),(1,.74,.55)),): W.area('key2',p,(FX,1,3),330,5,c)
def book():
    """a giant book standing at the origin, 3.5 high, open top with pages"""
    e=K.empty('PROP_book'); c=K.mat('cover',(56,92,200),.5,coat=.3); p=K.mat('pages',(255,244,220),.9); g=K.mat('gold',(255,190,46),.25,coat=.5)
    for y in(-.82,.82): K.box('c',(4.1,.20,3.6),c,e,(0,y,1.8),bev=.06)
    K.box('sp',(.26,1.84,3.6),c,e,(-2.02,0,1.8),bev=.08); [K.box('pg',(3.75,.075,3.34),p,e,(.10,y,1.70),bev=.01,seg=1) for y in np.linspace(-.66,.66,13) if abs(y)>.07]
    for s,z,sz in(('HOW TO',2.55,.62),('WIN',1.55,1.15)): t=text(s,sz,g,(0,0,0),(pi/2,0,0),.03); t.parent=e; t.location=(.1,-.95,z)
    [K.box('ln',(3.3,.04,.09),g,e,(.1,-.94,z),bev=.01) for z in(.6,3.15)]; return e
HS=((-4.6,8,1.0,(236,150,120),'teal'),(4.7,12,1.05,(240,196,110),'pur'),(-4.9,19,1.1,(150,180,220),'red'),(5.0,25,1.2,(220,150,190),'blue'))
def street(dark):
    m=mats((96,70,84))
    if dark: sky(70,(255,150,84),(214,62,88),(66,22,84),-6,40,120); [cloud(x,64,z,s,(226,96,104)) for x,z,s in((-16,24,3.4),(15,31,4.0),(-4,40,3.0))]; K.ball('sunb',(5.5,.1,5.5),K.mat('glow_sb',(255,206,110),emit=1.6),loc=(-3.5,67,10))
    else: sky(70,(255,240,206),(146,214,250),(56,140,232),-6,40,120); [cloud(x,64,z,s) for x,z,s in((-16,24,3.4),(15,31,4.0),(-4,40,3.0))]
    K.box('ground',(140,130,.4),K.mat('grass',(96,104,92) if dark else (120,200,96),.9),loc=(0,34,-.2)); K.box('road',(4.4,130,.06),K.mat('road',(120,84,110) if dark else (200,190,196),.9),loc=(0,34,.02)); [K.box('ln',(.22,1.4,.02),m['cream'],loc=(0,y,.07)) for y in np.arange(4,60,3)]
    for x,y,s,c,r_ in HS: house(m,x,y,s,c,r_)
    if dark: g=K.mat('glow_win',(255,206,110),emit=2.4); [K.box('w',(1.22*s,.06,1.22*s),g,loc=(x+q*1.95*s,y-2.13*s,2.7*s),bev=.02) for x,y,s,c,r_ in HS for q in(-1,1)]
    h=K.mat('hedge',(66,84,80) if dark else (70,160,90),.9); [bush(x,y,0,1.1,h,int(abs(x*3+y))) for x,y in((-7.4,4.6),(7.2,8),(3.4,6.6),(-3.4,14.0),(3.2,19),(-8,13))]
    f=W.timber('fencew',(236,206,170)); [K.box('fp',(.30,.16,1.7),f,loc=(x,4.6,.85),bev=.05) for x in np.arange(-9,9.1,1.0) if abs(x)>2.6]; [K.box('fr',(6.4,.10,.18),f,loc=(sd*5.9,4.72,z),bev=.03) for sd in(-1,1) for z in(.5,1.2)]
    if dark: night(430,420,230,.5,.40,(1,.70,.52),(1,.42,.30)); O['sun'].data.color=(1,.5,.4); W.area('sk',(0,30,26),(0,8,0),5200,14,(1,.46,.42),False); W.area('fr',(0,2,12),(0,22,9),5600,10,(1,.66,.60),False); W.area('fl',(0,-9,8),(0,2,4),420,7,(1,.80,.70),False)
    else: O['sun'].data.energy=3.8
LZ=6.15
def rope():
    """washing line between two posts at y=0"""
    e=K.empty('PROP_rope'); w=W.timber('pst',(190,130,96)); [K.box('p',(.36,.36,7.2),w,e,(sd*5.2,.2,3.6),bev=.06) for sd in(-1,1)]; K.roll('r',[(x,0,LZ+.10*(x/5.2)**2) for x in np.linspace(-5.2,5.2,30)],.05,.05,K.mat('rp',(255,244,220),.8),e,n=50,k=8); return e
def peg():
    e=K.empty('PROP_peg'); c=K.mat('pegm',(240,70,80),.5); [K.box('a',(.11,.16,.62),c,e,(sd*.075,0,-.06),(0,sd*.07,0),bev=.03) for sd in(-1,1)]; return e
GW=(42,122,100); GS=(54,142,116)
def hall():
    m=mats((120,70,74),(206,140,110)); w=K.mat('wall',GW,.85,spec=.12); w2=K.mat('wall2',GS,.85); planks(m['WD'],m['DK'],10,-9,8); hole_wall(-13,13,22,5.3,.4,w,-1.9,1.9,-.1,7.6); [K.box('st',(.5,.04,21),w2,loc=(x,5.09,10),bev=.004,seg=1) for x in np.arange(-9.1,9.2,1.3) if abs(x)>2.3]
    [K.box('df',(.36,.7,7.9),m['trim'],loc=(q*2.06,5.1,3.9),bev=.06) for q in(-1,1)]; K.box('df',(4.5,.7,.40),m['trim'],loc=(0,5.1,7.75),bev=.06); [K.box('dado',(7,.14,2.4),m['trim'],loc=(sd*5.75,5.04,1.2),bev=.02) for sd in(-1,1)]
    sky(60,(255,150,84),(214,62,88),(66,22,84),-6,34,90); K.ball('sunb',(4.0,.1,4.0),K.mat('glow_sb',(255,206,110),emit=1.4),loc=(1.5,58,7)); K.box('gr',(60,50,.3),K.mat('grass',(96,104,92),.9),loc=(0,34,-.25)); house(m,-7.5,24,1.1,(236,150,120),'teal'); house(m,8.0,28,1.1,(240,196,110),'pur')
    frame(-3.9,5.0,6.2,1.7,2.0,m['gold'],None,m['pink']); frame(4.0,5.0,6.6,1.6,1.3,m['gold'],None,m['blue']); frame(4.1,5.0,4.6,1.3,1.5,m['gold'],None,m['yel'])
    K.cyl('us',.42,1.5,m['blue'],loc=(3.1,4.3,.75),bev=.06); [K.cyl('um',.06,2.4,m[c],loc=(3.1+a,4.3,1.6),rot=(0,a*.5,0)) for a,c in((-.15,'red'),(.16,'yel'))]; K.cyl('lf',.45,.1,m['brass'],loc=(-3.3,4.1,.05)); K.cyl('lp',.05,4.2,m['brass'],loc=(-3.3,4.1,2.1)); K.cyl('sh',.60,.85,K.mat('glow_shade',(255,206,130),emit=2.0),loc=(-3.3,4.1,4.4),bev=.08)
    for i,c in enumerate(('red','cream','yel')): K.cyl('rug',2.9-.4*i,.05,m[c],loc=(0,-.6,.02+.015*i),bev=.02,seg=64)
    night(460,300,240,.05,.30,(1,.80,.58),(1,.46,.34)); W.area('itf',(1.5,-5,8.5),(0,4,6.5),260,3,(.86,.74,1),False); W.area('out',(0,12,6),(0,4,3.5),900,5,(1,.48,.40),True); W.area('wl',(0,1.5,8.8),(0,5.3,5),220,4,(1,.84,.62),False)
def door():
    """hinge on the left"""
    e=K.empty('PROP_door'); d=W.timber('doorw',(232,96,84)); K.box('d',(3.72,.24,7.5),d,e,(1.86,0,3.76),bev=.06); p=W.timber('doorp',(250,124,104)); [K.box('p',(1.35,.08,a),p,e,(x,-.14,z),bev=.05) for x in(1.0,2.72) for a,z in((3.0,5.5),(2.6,2.1))]; b=K.mat('brass',(250,176,60),.28); K.ball('k',(.2,)*3,b,e,(3.35,-.3,3.5)); K.box('pl',(.34,.06,.8),b,e,(3.35,-.15,3.5),bev=.04); return e
def room():
    m=living(GW,GS,'red','yel',win=False,outside=False); [frame(x,5.0,z,w_,h,m['gold'],None,m[c]) for x,z,w_,h,c in((-1.5,6.8,1.5,1.8,'pink'),(.6,7.3,1.4,1.1,'blue'),(2.2,6.5,1.3,1.6,'teal'))]; shelf(m,-1.8,4.75,4.3,12,5)
    night(430,420,230,.05,.28,(1,.80,.58),(1,.50,.36)); W.area('wl',(0,1.8,8.8),(0,5.3,5),240,4,(1,.84,.62),False); W.area('front',(3.5,-6,5),(0,0,4),170,3,(1,.56,.44),False)
def porch():
    m=mats((150,98,76),(232,186,140)); sky(50,(255,244,214),(150,216,250),(60,140,228)); K.box('ground',(90,70,.4),K.mat('grass',(120,200,96),.9),loc=(0,10,-.62)); b=K.mat('board',(255,226,150),.8)
    for j,z in enumerate(np.arange(.2,13,.62)):
        for a,c in((-13,-2.0),(2.0,13)) if z<7.5 else ((-13,13),): W.beam((a,5.3,z),(c,5.3,z),.34,.58,b if j%2 else K.mat('board2',(250,214,132),.8))
    [K.box('df',(.4,.6,7.7),m['trim'],loc=(q*2.0,5.1,3.8),bev=.06) for q in(-1,1)]; K.box('df',(4.6,.7,.45),m['trim'],loc=(0,5.1,7.7),bev=.06)
    for i,y in enumerate(np.arange(-8.6,5,.95)): W.beam((-9,y,-.12),(9,y,-.12),.92,.24,m['WD'] if i%3 else m['DK'])
    for sd in(-1,1): K.cyl('pot',.75,1.3,K.mat('pot',(236,120,70),.7),loc=(sd*3.6,3.6,.65),bev=.08); [flower(sd*3.6+a,3.6,1.2,1.2+b,m[c],.42) for a,b,c in((-.4,.3,'red'),(.35,.7,'yel'),(0,1.3,'pink'))]; K.box('pane',(2.2,.1,2.6),K.mat('pane',(170,220,250),.2,emit=.35),loc=(sd*6.0,5.0,5.0)); [K.box('pf',(2.6,.2,.24),m['trim'],loc=(sd*6.0,4.95,z)) for z in(3.6,6.4)]; [K.box('pf',(.24,.2,3.0),m['trim'],loc=(sd*6.0+q,4.95,5.0)) for q in(-1.2,1.2)]
    K.ball('bell',(.16,)*3,m['brass'],loc=(2.75,4.9,3.6)); O['sun'].data.energy=3.8; O['key'].location=(-4,-7,9)
W.SETS.clear(); W.SETS.update(day=day,street_dark=lambda:street(1),street_day=lambda:street(0),hall_dark=hall,room_dark=room,porch_day=porch)
# ---------- hands like the emoji: palm to the camera, fingers up ----------
def hand(kind):
    def f():
        e=K.empty('PROP_'+kind); y=K.selflit(K.mat('hnd',(255,196,44),.45,spec=.4,coat=.25),.14); d=K.selflit(K.mat('hnd2',(232,150,24),.5),.10); B=lambda s,p,r=(0,0,0),m=y,b=.10:K.box('h',s,m,e,p,r,bev=b,seg=5)
        K.cyl('cuff',.50,.30,K.mat('cuff',(236,62,80),.5),e,(0,0,-.66),bev=.08)
        if kind[:2]=='ro': B((1.12,.86,1.02),(0,0,0),b=.20); [B((.265,.34,.62),(-.405+.27*i,-.44,.16)) for i in range(4)]; B((.78,.30,.28),(.12,-.66,-.26),(0,-.18,0)); [B((.03,.05,.5),(-.27+.27*i,-.60,.16),m=d,b=.01) for i in range(3)]
        else:
            B((1.08,.50,.98),(0,0,0),b=.18)
            if kind[:2]=='pa': [B((.25,.38,l),(-.41+.275*i,0,.42+l/2),(0,a,0)) for i,(l,a) in enumerate(((.74,-.12),(.92,-.04),(.90,.04),(.70,.14)))]; B((.27,.36,.74),(.72,-.02,.14),(0,.82,0)); K.box('ln',(.62,.03,.05),d,e,(0,-.255,.10),(0,.2,0),bev=.01); K.box('ln',(.5,.03,.05),d,e,(-.04,-.255,-.12),(0,.35,0),bev=.01)
            else: [B((.27,.38,1.12),(sx*.30,0,.90),(0,sx*.26,0)) for sx in(-1,1)]; [B((.25,.32,.46),(x,-.34,.16)) for x in(.12,.40)]; B((.66,.28,.26),(.05,-.50,-.12),(0,.25,0))
        return e
    return f
def cast(side):
    """a plaster cast over hand and forearm, with drawings; local +z runs along the arm to the fist"""
    def f():
        e=K.empty('PROP_ca'+side); p=K.selflit(K.mat('plaster',(246,244,238),.95,spec=.1),.16); g=K.mat('gauze',(214,212,214),.95); K.box('b',(1.30,1.30,1.95),p,e,(0,0,-.55),bev=.30,seg=7)
        for i,z in enumerate((-1.28,-.94,-.60,-.26,.06)): K.roll('w',[(.665*cos(t)*(abs(cos(t))**9+abs(sin(t))**9)**(-1/9),.665*sin(t)*(abs(cos(t))**9+abs(sin(t))**9)**(-1/9),z+.05*sin(t+i)) for t in np.linspace(0,6.4,70)],.022,.034,g,e,n=110,k=6)
        for fy,rz in((-.668,0),(.668,pi)):
            sg=1 if fy<0 else -1; r=K.mat('dr',(236,50,70),.6); b=K.mat('db',(50,110,226),.6); k=K.mat('ink',(34,30,40),.5)
            for a in(-1,1): K.ball('ht',(.13,.02,.13),r,e,(sg*(-.28+a*.095),fy,-.22));
            K.box('ht',(.19,.03,.19),r,e,(sg*-.28,fy,-.31),(0,pi/4,0),bev=.01)
            K.roll('sm',[(sg*.22+.21*cos(t),fy,-.72+.21*sin(t)) for t in np.linspace(0,6.283,30)],.02,.02,k,e,n=40,k=6); [K.ball('ey',(.03,.02,.04),k,e,(sg*.22+a*.075,fy,-.66)) for a in(-1,1)]; K.roll('mo',[(sg*.22+.11*cos(t),fy,-.74+.10*sin(t)) for t in np.linspace(pi+.2,2*pi-.2,12)],.016,.016,k,e,n=14,k=6)
            [K.box('st',(.34,.03,.07),b,e,(sg*-.26,fy,-1.02),(0,a,0),bev=.01) for a in(0,pi/3,2*pi/3)]
        return e
    return f
def claw():
    """one long finger with a round tip and a nail, root at the origin, pointing up"""
    e=K.empty('PROP_cl'); m=K.selflit(K.mat('clw',(150,132,206),.5,spec=.4,coat=.2),.20); K.box('a',(.42,.42,1.5),m,e,(0,0,.62),bev=.17,seg=6); K.box('b',(.38,.39,1.45),m,e,(0,0,1.85),bev=.18,seg=6); K.ball('kn',(.25,.25,.20),m,e,(0,0,1.25)); K.box('n',(.25,.06,.36),K.mat('nail',(255,214,120),.25,coat=.6),e,(0,-.185,2.30),bev=.06,seg=4); return e
def palm(): e=K.empty('PROP_pal'); K.box('p',(1.0,.62,.95),K.selflit(K.mat('clw',(150,132,206),.5,spec=.4,coat=.2),.20),e,(0,0,-.35),bev=.22,seg=6); return e
def magnet(c,k):
    def f(): e=K.empty('PROP_mg'); K.cyl('m',.24,.14,K.mat('mg'+str(k),c,.35,coat=.5),e,(0,0,0),(pi/2,0,0),bev=.05); return e
    return f
def welcome():
    e=K.empty('PROP_wel'); t=text('WELCOME',.50,K.mat('wl',(255,214,90),.7,emit=.12),(0,0,0),(0,0,0),.02); t.parent=e; t.location=(0,0,0); return e
def chip(): e=K.empty('PROP_ch'); K.box('c',(.2,.12,.16),K.selflit(K.mat('plaster',(246,244,238),.95,spec=.1),.16),e,(0,0,0),bev=.03); return e
W.PROPS.clear(); W.PROPS.update(book=book,rope=rope,door=door,caR=cast('R'),caL=cast('L'),cl1=claw,cl2=claw,pal=palm,wel=welcome,sc0=hand('sc0'),ro0=hand('ro0'),**{f'pa{i}':hand(f'pa{i}') for i in range(8)},**{f'pg{i}':peg for i in range(6)},**{f'mg{i}':magnet(c,i) for i,c in enumerate(((236,60,76),(60,130,230),(90,190,110),(250,140,60)))},**{f'ch{i}':chip for i in range(7)})
