"""jacket: one sunny street with colourful tall houses, a black limo, a red carpet between ropes (street_day)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W
from common import *; from rooms import *
def tall(m,x,y,w,h,col,aw,seed,sign=None):
    """a tall town house: bricks, windows with frames, cornice, striped awning, shop door"""
    f=y-2; c=K.mat('tw%d%d'%(col[0],col[1]),col,.88); c2=K.mat('tx%d%d'%(col[0],col[1]),[q*.88 for q in col],.9); K.box('tower',(w,4,h),c,loc=(x,y,h/2),bev=.04); q=np.random.default_rng(seed)
    for _ in range(int(w*h*.55)): K.box('brk',(q.uniform(.45,.8),.07,.22),c2,loc=(x+q.uniform(-w/2+.5,w/2-.5),f-.01,q.uniform(3.6,h-.6)),bev=.02,seg=1)
    K.box('corn',(w+.7,4.5,.45),m['cream'],loc=(x,y,h+.1),bev=.08); K.box('corn2',(w+.35,4.3,.3),m['trim'],loc=(x,y,h-.35),bev=.05); K.box('band',(w+.2,4.15,.3),m['trim'],loc=(x,y,3.7),bev=.05)
    [K.box('quoin',(.55,.2,.5),m['trim'],loc=(x+sd*(w/2-.2),f-.02,z),bev=.05) for sd in(-1,1) for z in np.arange(4.4,h-.8,1.1)]
    gl=K.mat('pane2',(255,214,130),.2,emit=.35); gb=K.mat('pane',(120,190,240),.15,emit=.18); n=2 if w<7 else 3
    for z in np.arange(5.7,h-1.2,3.0):
        for i in range(n):
            u=x+(i-(n-1)/2)*(w-1.6)/n*1.05; K.box('wf',(1.55,.16,2.0),m['trim'],loc=(u,f-.05,z),bev=.04); K.box('wi',(1.2,.1,1.65),gl if q.random()<.45 else gb,loc=(u,f-.12,z),bev=.01); K.box('wb',(.09,.06,1.65),m['trim'],loc=(u,f-.18,z),bev=.01); K.box('wb',(1.2,.06,.09),m['trim'],loc=(u,f-.18,z+.1),bev=.01); K.box('ws',(1.8,.4,.16),m['cream'],loc=(u,f-.15,z-1.08),bev=.04)
    K.box('shopw',(w-1.2,.12,2.3),gl,loc=(x,f-.05,1.9),bev=.02); K.box('door',(1.4,.16,2.9),m['blue'],loc=(x,f-.12,1.45),bev=.04); k=int(w/.7)
    for i in range(k): K.box('awn',(w/k,1.5,.10),m[aw] if i%2 else m['cream'],loc=(x-w/2+(i+.5)*w/k,f-.72,3.25),rot=(.42,0,0),bev=.03)
    if sign: K.box('sg',(w*.86,.2,1.25),m['cream'],loc=(x,f-.25,h-2.2 if h<11 else 9.0),bev=.08); text(sign,.74,m['red'],(x,f-.40,h-2.2 if h<11 else 9.0),depth=.04)
def street():
    m=mats(); sky(80,(196,230,255),(96,176,246),(36,104,214),-8,60,100); [cloud(x,70,z,s) for x,z,s in((-15,30,4.0),(13,37,4.4),(-4,47,3.6),(18,54,3.4),(-17,58,3.6))]
    K.box('ground',(90,90,.4),K.mat('pave',(232,220,204),.9),loc=(0,20,-.2)); K.box('road',(90,6.6,.05),K.mat('road',(110,108,122),.92),loc=(0,6.6,.0)); [K.box('dash',(1.6,.22,.02),m['cream'],loc=(x,9.0,.035),bev=.005,seg=1) for x in np.arange(-15,16,3.4)]; [K.box('kerb',(90,.35,.22),m['cream'],loc=(0,y,.08),bev=.05) for y in(3.2,10.2)]
    g=K.mat('grout',(206,192,176),.9); [K.box('gr',(.05,16,.012),g,loc=(x,-4.9,.006),bev=.002,seg=1) for x in np.arange(-10,10.1,1.6)]; [K.box('gr',(22,.05,.012),g,loc=(0,y,.006),bev=.002,seg=1) for y in np.arange(-12,3,1.6)]
    tall(m,0,15.5,8.4,12.6,(240,176,56),'red',1,'WELCOME, STAR!'); tall(m,-8.3,16,7.2,11.0,(96,186,120),'yel',2); tall(m,8.3,16,7.2,11.6,(160,120,220),'teal',3); tall(m,-16,17,7.4,13,(240,130,110),'blue',4); tall(m,16,17,7.4,12.4,(96,170,226),'pur',5)
    for x in(-4.4,4.4): K.cyl('lp',.10,6.4,m['ink'],loc=(x,11.4,3.2)); K.ball('lb',(.42,)*3,K.mat('glow_lb',(255,236,190),emit=1.2),loc=(x,11.4,6.6)); K.cyl('lt',.3,.2,m['ink'],loc=(x,11.4,6.15))
    gd=m['gold']; vr=K.mat('rope',(200,26,44),.7,sheen=.5)
    for sd in(-1,1):
        Y=[-5.6,-3.4,-1.2,1.0,3.0]
        for y in Y: K.cyl('post',.075,2.1,gd,loc=(sd*2.45,y,1.05)); K.ball('pball',(.17,)*3,gd,loc=(sd*2.45,y,2.2)); K.cyl('pbase',.34,.12,gd,loc=(sd*2.45,y,.06),bev=.04)
        for a,b in zip(Y,Y[1:]): K.roll('rp',[(sd*2.45,a+(b-a)*t,1.95-.62*4*t*(1-t)) for t in np.linspace(0,1,14)],.075,.075,vr,n=26,k=10)
    q=np.random.default_rng(8)
    for sd in(-1,1):          # balloons on both sides
        for i in range(5): x,y,z=sd*(4.9+q.uniform(-.5,.7)),1.6+q.uniform(-.6,.8),7.2+q.uniform(-1.1,1.3); c=('red','yel','blue','pur','teal')[i]; K.ball('bln',(.62,.62,.74),K.mat('bl_'+c,dict(red=(236,60,70),yel=(255,204,60),blue=(70,140,240),pur=(170,100,230),teal=(50,190,180))[c],.25,coat=.6),loc=(x,y,z)); K.roll('bst',[(x,y,z-.7),(x*.99,y,z-2),(sd*4.9,1.6,2.0)],.015,.015,m['cream'],n=12,k=5)
    O['sun'].data.energy=4.0; W.area('up',(-3,-5,18),(0,2,12),420,5,(1,.92,.80),False)

def limo():
    """long black car, its open doorway is at x -1.15..1.15; origin on the road under the doorway"""
    e=K.empty('PROP_limo'); bk=K.mat('limo',(16,17,24),.12,spec=.8,coat=1); gl=K.mat('limog',(40,66,104),.06,spec=.9,coat=1); ch=K.mat('chrome',(214,220,232),.16,spec=.9); rd=K.mat('limor',(176,20,40),.6,sheen=.4); ink=K.mat('tyre',(22,22,26),.8)
    b=lambda n,s,mm,l,**k:K.box(n,s,mm,e,l,**k)
    for x0,x1 in((-9.4,-1.15),(1.15,9.4)):
        c=(x0+x1)/2; w=x1-x0; b('lo',(w,3.2,1.75),bk,(c,1.6,1.45),bev=.14); xw0,xw1=(x0+1.6,x1) if x0<0 else (x0,x1-3.0); b('up',(xw1-xw0,2.8,1.55),bk,((xw0+xw1)/2,1.6,3.0),bev=.16); n=3 if x0<0 else 2
        for i in range(n): d=(xw1-xw0-.5)/n; b('gl',(d-.25,.08,1.0),gl,(xw0+.25+d*(i+.5),.17,3.05),bev=.03)
        b('ch',(w-.1,.08,.09),ch,(c,-.02,1.95),bev=.02); b('ch',(w-.4,.08,.12),ch,(c,-.02,.72),bev=.02)
    b('roof',(12.6,2.9,.28),bk,(-.6,1.6,3.92),bev=.1); b('sill',(2.4,3.0,.35),bk,(0,1.6,.75),bev=.05); b('floor',(2.3,2.6,.1),rd,(0,1.7,.95),bev=.02); b('back',(2.3,.2,3.0),rd,(0,3.0,2.4),bev=.04); [b('seat',(1.0,.9,1.0),rd,(x,2.4,1.5),bev=.16) for x in(-.62,.62)]; [b('jamb',(.09,.5,3.0),ch,(x,.22,2.35),bev=.02) for x in(-1.15,1.15)]; b('lampin',(1.4,.3,.08),K.mat('glow_lin',(255,226,170),emit=2.0),(0,1.6,3.75),bev=.02)
    for x in(-6.6,6.9): K.cyl('tyre',.95,.5,ink,e,(x,.15,.92),(pi/2,0,0),bev=.10,seg=40); K.cyl('rimw',.55,.54,ch,e,(x,.13,.92),(pi/2,0,0),bev=.04,seg=30)
    b('hl',(.14,.7,.4),K.mat('glow_hl',(255,246,210),emit=2.4),(9.42,.6,1.6),bev=.04); return e
def door():
    e=K.empty('PROP_door'); bk=K.mat('limo',(16,17,24),.12,spec=.8,coat=1); gl=K.mat('limog',(40,66,104),.06); ch=K.mat('chrome',(214,220,232),.16); K.box('d',(2.28,.16,3.0),bk,e,(0,-.05,2.35),bev=.06); K.box('dg',(1.7,.05,1.0),gl,e,(0,-.15,3.1),bev=.03); K.box('h',(.45,.10,.10),ch,e,(.7,-.17,2.2),bev=.03); K.box('ch',(2.2,.06,.09),ch,e,(0,-.14,1.95),bev=.02); return e
def carpet():
    e=K.empty('PROP_carpet'); K.box('c',(3.7,1,.05),K.mat('carpet',(186,4,18),.95,spec=.05),e,(0,-.5,.03),bev=.008); [K.box('e',(.14,1,.055),K.mat('carpetg',(255,196,60),.5),e,(sd*1.72,-.5,.032),bev=.008) for sd in(-1,1)]; return e
def roller():
    e=K.empty('PROP_roller'); K.cyl('r',.42,3.72,K.mat('carpet',(186,4,18),.95,spec=.05),e,(0,0,.42),(0,pi/2,0),bev=.05); [K.cyl('r2',.25,3.76,K.mat('carpetg',(255,196,60),.5),e,(0,0,.42),(0,pi/2,0),bev=.02)]; return e
def puff():
    e=K.empty('PROP_pf'); K.ball('s',(.30,.22,.30),K.mat('glow_pf',(255,250,246),.95,emit=.45),e); return e
def heart():
    e=K.empty('PROP_ht'); t=np.linspace(0,2*pi,40,endpoint=False); P=[(16*sin(a)**3/34,(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/34) for a in t]; n=len(P); K.new('h',[(x,-.09,z) for x,z in P]+[(x,.09,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],K.mat('glow_ht',(255,24,84),.3,coat=.4,emit=.22),e,smooth=False); return e
def star():
    e=K.empty('PROP_star'); m=K.mat('glow_star4',(255,255,250),emit=3.2); [K.new('s',[(-a,0,0),(0,0,-b),(a,0,0),(0,0,b)],[(0,1,2,3)],m,e,smooth=False) for a,b in((.62,.09),(.09,.62))]; K.ball('c',(.10,.04,.10),m,e); return e
def cam():
    e=K.empty('PROP_cam'); k=K.mat('camb',(34,34,44),.4); K.box('b',(1.0,.5,.7),k,e,bev=.08); K.cyl('l',.26,.4,K.mat('caml',(70,72,86),.3),e,(0,-.4,0),(pi/2,0,0),bev=.04); K.cyl('g',.18,.05,K.mat('camg',(80,130,190),.05,coat=1),e,(0,-.62,0),(pi/2,0,0)); K.box('f',(.4,.3,.3),K.mat('glow_cf',(255,255,240),emit=1.5),e,(0,-.05,.48),bev=.04); return e

