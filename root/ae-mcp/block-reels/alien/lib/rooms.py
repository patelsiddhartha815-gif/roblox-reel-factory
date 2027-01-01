"""{BRAND}: rooms used by several stories: classroom, living room with window, sunny yard with a house. Colours are arguments, so no two reels look alike."""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W
from common import *
def mats(dk=(150,98,70),wd=(240,196,140)):
    return dict(DK=W.timber('wood_dark',dk),WD=W.timber('wood',wd),trim=K.mat('trim',(255,240,218),.55),brass=K.mat('brass',(250,176,60),.28),yel=K.mat('yel',(255,200,70),.55),blue=K.mat('blue',(70,130,226),.5),cream=K.mat('cream',(255,240,214),.6),gold=K.mat('gold',(255,190,46),.25,coat=.5),red=K.mat('red',(226,60,62),.5),steel=K.mat('steel',(120,132,156),.35),chalk=K.mat('glow_chalk',(236,248,238),.9,emit=.55),chy=K.mat('glow_chalky',(255,226,120),.9,emit=.6),pur=K.mat('pur',(140,96,206),.55),teal=K.mat('teal',(38,130,140),.75,sheen=.3),pink=K.mat('pink',(250,140,170),.6),green=K.mat('green',(90,180,96),.7),ink=K.mat('ink',(34,30,40),.5))
def desk(m,x,y,w=2.3):
    K.box('top',(w,1.25,.16),m['WD'],loc=(x,y,2.42),bev=.05); K.box('front',(w-.14,.1,1.5),m['WD'],loc=(x,y-.42,1.62),bev=.03); [K.cyl('leg',.07,2.4,m['steel'],loc=(x+sx*(w/2-.14),y+sy,1.2)) for sx in(-1,1) for sy in(-.46,.46)]; K.box('bar',(w-.2,.08,.08),m['steel'],loc=(x,y-.46,.5))
def chair(m,x,y,col):
    K.box('seat',(1.5,1.3,.16),m[col],loc=(x,y,1.75),bev=.06); K.box('back',(1.5,.16,1.3),m[col],loc=(x,y+.62,3.25),bev=.07); [K.cyl('cl',.06,1.7,m['steel'],loc=(x+a,y+b,.85)) for a in(-.62,.62) for b in(-.5,.5)]; [K.cyl('cb',.05,2.0,m['steel'],loc=(x+a,y+.6,2.6)) for a in(-.6,.6)]
def shelf(m,x,y,z,n,seed):
    q=np.random.default_rng(seed); W.beam((x,y,z),(x+n*.27+.3,y,z),.7,.12,m['DK']); a=x+.15; cs=[m[k] for k in('red','blue','yel','pur','cream','teal')]
    for i in range(n): h=q.uniform(.75,1.15); w=q.uniform(.15,.27); K.box('book',(w,.5,h),cs[int(q.integers(6))],loc=(a+w/2,y-.02,z+.06+h/2),rot=(0,.12 if q.random()<.12 else 0,0),bev=.02); a+=w+.02
def clock(m,x,y,z,a=1.4,b=0,s=1):
    K.cyl('clock',.62*s,.14,m['red'],loc=(x,y,z),rot=(pi/2,0,0),bev=.04); K.cyl('dial',.52*s,.05,m['cream'],loc=(x,y-.09,z),rot=(pi/2,0,0)); [K.box('tick',(.035,.02,.1),m['ink'],loc=(x+.43*s*sin(t*pi/6),y-.125,z+.43*s*cos(t*pi/6)),rot=(0,t*pi/6,0),bev=.005) for t in range(12)]
    [K.box('hand',(.045,.02,l),m['ink'],loc=(x+l/2*sin(t),y-.135-.01*i,z+l/2*cos(t)),rot=(0,t,0),bev=.005) for i,(l,t) in enumerate(((.3*s,a),(.42*s,b)))]
def bunting(m,z,y=4.7,cols=('red','blue','cream','pur','yel')):
    w=[(x,y,z-.6*abs(sin(x*.5))) for x in np.linspace(-10,10,90)]; K.roll('string',w,.02,.02,m['trim'],n=160,k=6)
    for i,(x,y,z) in enumerate(w[2::4]): K.new('flag',[(x-.26,y-.02,z),(x+.26,y-.02,z),(x,y-.05,z-.6),(x-.26,y+.02,z),(x+.26,y+.02,z),(x,y+.01,z-.6)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],m[cols[i%5]],smooth=False)
def classroom(wall,board,lines,chairs=('blue','red'),flags=True,desks=True,ceil=None):
    """lines = [(text,size,x,z,'chalk'|'chy')]"""
    m=mats(); w=K.mat('wall',wall,.85,spec=.12); planks(m['WD'],m['DK'],10,-9,5.2); K.box('wall',(26,.3,13),w,loc=(0,5.3,6)); K.box('dado',(26,.14,2.6),m['WD'],loc=(0,5.06,1.3),bev=.02); K.box('rail',(26,.24,.18),m['trim'],loc=(0,5.0,2.65))
    K.box('board',(8.6,.12,4.6),K.mat('board',board,.8),loc=(0,5.02,5.6),bev=.02); [K.box('bf',(9.0,.3,.24),m['DK'],loc=(0,4.95,z)) for z in(3.25,7.95)]; [K.box('bf',(.24,.3,4.9),m['DK'],loc=(x,4.95,5.6)) for x in(-4.4,4.4)]; K.box('ledge',(8.6,.5,.1),m['trim'],loc=(0,4.75,3.15)); K.box('duster',(.7,.3,.22),m['blue'],loc=(1.1,4.6,3.3))
    [text(s,z_,m[c],(x,4.94,z)) for s,z_,x,z,c in lines]; clock(m,-3.3,5.03,9.0)
    if flags: bunting(m,10.0)
    shelf(m,-8.6,4.7,4.4,13,2); shelf(m,-8.6,4.7,6.1,13,4); shelf(m,5.2,4.7,4.4,12,6); shelf(m,5.2,4.7,6.1,9,8)
    if desks:
        desk(m,-1.25,-1.55); desk(m,1.25,-1.55); chair(m,-1.25,.55,chairs[0]); chair(m,1.25,.55,chairs[1]); [desk(m,x,1.6) for x in(-5.2,5.2)]
        [K.cyl('cup',.2,.42,q,loc=(x,-1.35,2.71),bev=.04) for x,q in((-2.15,m['pur']),(2.15,m['teal']))]; [K.cyl('pen',.035,.6,q,loc=(x+a,-1.35,3.05),rot=(.1,a*3,0)) for x in(-2.15,2.15) for a,q in((-.08,m['red']),(.02,m['yel']),(.1,m['steel']))]
    if ceil: K.box('ceil',(26,16,.3),m['cream'],loc=(0,-1,ceil+.15)); [W.beam((x,-8,ceil-.12),(x,5.2,ceil-.12),.4,.3,m['DK']) for x in(-6,-3,3,6)]
    O['sun'].data.energy=3.4; W.area('back',(0,2.0,min(9.0,(ceil or 99)-.5)),(0,5,5),320,4,(1,.86,.66),False); return m
def living(wall,wall2,curtain,sofa='teal',win=True,outside=True,ceil=None,furniture=True):
    m=mats((140,92,74),(236,200,166)); w=K.mat('wall',wall,.85,spec=.12); w2=K.mat('wall2',wall2,.8,spec=.12); planks(m['WD'],m['DK']); x0,x1,z0,z1=-1.75,1.75,3.55,7.35
    if win: hole_wall(-13,13,12,5.3,.4,w,x0,x1,z0,z1)
    else: K.box('wall',(26,.4,12),w,loc=(0,5.3,6))
    for x in np.arange(-9,9.1,1.0):
        cut=win and x0-.3<x<x1+.3; K.box('stripe',(.42,.03,3.9 if cut else 8.6),w2,loc=(x,5.09,9.85 if cut else 7.1),bev=.004,seg=1)
    K.box('dado',(26,.14,2.7),m['trim'],loc=(0,5.06,1.35),bev=.02); K.box('rail',(26,.24,.2),m['trim'],loc=(0,5.0,2.75)); [K.box('panel',(1.5,.06,1.8),m['cream'],loc=(x,4.97,1.35),bev=.05) for x in np.arange(-8.2,8.3,1.82)]
    if win:
        [K.box('frame',(.24,.6,z1-z0+.4),m['trim'],loc=(x,5.15,(z0+z1)/2)) for x in(x0,x1)]; K.box('frame',(x1-x0+.4,.6,.24),m['trim'],loc=(0,5.15,z1)); K.box('sill',(x1-x0+1.0,1.0,.2),m['trim'],loc=(0,4.95,z0)); K.cyl('rod',.06,5.4,m['brass'],loc=(0,4.7,z1+.55),rot=(0,pi/2,0)); [K.cyl('curtain',.17,4.5-.05*(q%2),m[curtain],loc=(sd*(2.0+.24*q),4.72+.06*(q%2),5.65),bev=.05,seg=20) for sd in(-1,1) for q in range(3)]
    if outside:
        sky(26,(255,236,206),(150,214,250),(64,140,224)); cloud(-4.5,24,14,1.9); cloud(5.5,24.5,17,1.5); K.box('ground',(60,18,.4),K.mat('grass',(120,196,90),.9),loc=(0,15,-.2)); h=K.mat('hedge',(70,150,84),.9); [bush(x,16,2.2,2.2,h,int(x*3)+40) for x in np.arange(-9,9.1,2.4)]
    if furniture:
        W.beam((-5.6,4.75,5.0),(-2.9,4.75,5.0),.8,.16,m['DK']); [K.cyl('vase',.2+.05*i,.6+.15*i,m[c],loc=(-5.2+.75*i,4.65,5.4+.07*i),bev=.08) for i,c in enumerate(('red','cream','teal'))]
        K.box('sofa',(4.4,1.9,1.1),m[sofa],loc=(4.9,3.6,.95),bev=.25,seg=5); K.box('sofa_b',(4.4,.7,2.0),m[sofa],loc=(4.9,4.4,2.0),bev=.28,seg=5); K.box('cush',(1.1,.4,1.1),m['yel'],loc=(3.7,3.5,1.95),rot=(-.2,.2,0),bev=.18,seg=5); K.box('arm',(.6,1.9,1.7),m[sofa],loc=(2.7,3.6,1.2),bev=.22,seg=5)
        K.cyl('lamp_f',.5,.1,m['brass'],loc=(-3.3,3.9,.05)); K.cyl('lamp_p',.05,4.0,m['brass'],loc=(-3.3,3.9,2.0)); K.cyl('shade',.62,.85,K.mat('glow_shade',(255,214,150),emit=1.6),loc=(-3.3,3.9,4.2),bev=.08)
        K.cyl('pot',.55,.9,K.mat('pot',(236,120,70),.7),loc=(-5.0,3.6,.45),bev=.06); [flower(-5.0+a,3.6,.8,2.0+b,m['yel'] if a<0 else m['red'],.4) for a,b in((-.3,.2),(.25,.7),(0,1.2))]; frame(4.6,5.0,6.0,1.7,1.9,m['gold'],None,m['blue']); frame(-4.3,5.0,7.6,1.3,1.1,m['gold'],None,m['pink'])
    for i,c in enumerate(('teal','yel','cream')): K.cyl('rug',2.9-.4*i,.05,m[c],loc=(0,.2,.02+.015*i),bev=.02,seg=64)
    if ceil: K.box('ceil',(26,16,.3),m['cream'],loc=(0,-1,ceil+.15)); [W.beam((x,-8,ceil-.12),(x,5.2,ceil-.12),.4,.3,m['DK']) for x in(-5,-2.5,2.5,5)]
    O['sun'].data.energy=3.4; W.area('back',(0,2.2,min(8.8,(ceil or 99)-.5)),(0,5,4),300,4,(1,.82,.62),False); return m
def house(m,x,y,s=1,wall=(250,214,170),roof='red',sign=None):
    b=lambda n,d,mm,p,**k:K.box(n,tuple(q*s for q in d),mm,loc=(x+p[0]*s,y+p[1]*s,p[2]*s),**k); b('house',(6.2,4,4.6),K.mat('house'+str(wall[0]),wall,.85),(0,0,2.3)); [W.beam((x+q*3.8*s,y,4.3*s),(x,y,7.6*s),5*s,.4*s,m[roof]) for q in(-1,1)]; g=K.mat('gable'+str(wall[0]),wall,.85); K.new('gable',[(x-3.1*s,y-2*s,4.5*s),(x+3.1*s,y-2*s,4.5*s),(x,y-2*s,7.2*s)],[(0,1,2)],g,smooth=False)
    b('hdoor',(1.3,.1,2.5),m['blue'],(0,-2.05,1.25)); gl=K.mat('pane',(170,220,250),.2,emit=.35); [(b('winf',(1.5,.1,1.5),m['trim'],(q,-2.02,2.7)),b('win',(1.2,.1,1.2),gl,(q,-2.06,2.7))) for q in(-1.95,1.95)]; b('chim',(.7,.7,1.8),m['DK'],(1.9,.4,6.7))
    if sign: b('sign',(3.4,.14,.9),m['cream'],(0,-2.12,4.1)); text(sign,.62*s,m['ink'],(x,y-2.2*s,4.1*s))
