"""midnight: a plum living room on New Year's Eve with a height chart (room_dark), a snowy street with a clock tower (street_dark), a coral classroom in January (class_day)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W
from common import *; from rooms import *
def nightsky(stars=70,seed=4,x=16,y=21,z0=4,z1=20,big=.09):
    st=K.mat('glow_star',(255,240,190),emit=2.0); q=np.random.default_rng(seed); [K.ball('star',(big,)*3,st,loc=(q.uniform(-x,x),y,q.uniform(z0,z1))) for _ in range(stars)]
def room():
    m=living((150,66,120),(168,84,136),'teal','teal',outside=False); sky(24,(120,90,200),(60,50,160),(22,24,88)); nightsky(46,4,6,21,4,16)
    h=K.mat('hedgen',(210,220,246),.8); [bush(x,16,1.6,1.9,h,int(x*3)+40) for x in np.arange(-9,9.1,2.4)]
    bunting(m,9.4,4.6,('yel','cream','teal','red','cream')); g=K.mat('glow_bulb',(255,206,110),emit=3.2); w=[(x,4.55,8.3-.45*abs(sin(x*.62))) for x in np.linspace(-9,9,80)]; K.roll('wire',w,.02,.02,m['ink'],n=160,k=6); [K.ball('bulb',(.09,.09,.12),g,loc=(a,b,c-.12)) for a,b,c in w[1::3]]
    K.box('card',(3.3,.08,.9),m['gold'],loc=(-5.6,4.9,6.6),bev=.05); text('NEW YEAR',.5,m['ink'],(-5.6,4.84,6.6))
    night(360,190,190,.05,.26,(1,.82,.66),(1,.62,.50)); W.area('moonw',(0,6.5,6.0),(0,-1,2),80,2.4,(.55,.70,1),False)
def street():
    m=mats(); sky(70,(110,90,190),(50,48,150),(16,20,78),-10,50,90); nightsky(150,7,40,66,8,48,.22); K.box('ground',(160,120,.4),K.mat('snowg',(206,216,246),.85),loc=(0,40,-.2)); K.box('road',(160,5,.06),K.mat('road',(150,156,196),.9),loc=(0,4.5,.0))
    for x,y,s,c,r_ in((0,12,1.3,(255,196,140),'red'),(9.5,15,1.05,(150,190,236),'pur'),(-15,17,1.0,(240,160,170),'blue'),(5,30,.95,(230,200,160),'teal'),(-6,31,.95,(200,180,240),'red'),(16,30,.95,(180,220,200),'blue')): house(m,x,y,s,c,r_)
    sn=K.mat('snowr',(240,244,255),.7); [W.beam((x+q*3.7*s,y,4.55*s),(x+q*.1*s,y,7.86*s),5.06*s,.22*s,sn,.08) for x,y,s in((9.5,15,1.05),(-15,17,1.0),(5,30,.95),(-6,31,.95),(16,30,.95)) for q in(-1,1)]
    wn=K.mat('glow_win',(255,206,110),emit=1.5); [K.box('gw',(1.15*s,.08,1.15*s),wn,loc=(x+q*s,y-2.10*s,2.7*s),bev=.02) for x,y,s in((0,12,1.3),(9.5,15,1.05),(-15,17,1.0),(5,30,.95),(-6,31,.95),(16,30,.95)) for q in(-1.95,1.95)]
    b=K.mat('brickt',(176,96,96),.85); K.box('tower',(3.6,3.2,12),b,loc=(-7,14,6),bev=.08); K.box('tcap',(4.2,3.8,.5),m['cream'],loc=(-7,14,12.1),bev=.08); K.new('tr',[(-9.2,12,12.3),(-4.8,12,12.3),(-4.8,16,12.3),(-9.2,16,12.3),(-7,14,16)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m['teal'],smooth=False)
    K.cyl('dialr',1.62,.3,m['gold'],loc=(-7,12.35,9.4),rot=(pi/2,0,0),bev=.06,seg=48); K.cyl('dial',1.42,.1,K.mat('glow_dial',(255,244,214),emit=.75),loc=(-7,12.17,9.4),rot=(pi/2,0,0),seg=48); [K.box('tick',(.10 if t%3 else .16,.05,.30),m['ink'],loc=(-7+1.18*sin(t*pi/6),12.10,9.4+1.18*cos(t*pi/6)),rot=(0,t*pi/6,0),bev=.01) for t in range(12)]
    p=[(-4,8.2),(4.2,8.2)]; [(K.cyl('post',.10,5.6,m['ink'],loc=(x,y,2.8)),K.ball('lamp',(.34,.34,.42),K.mat('glow_lampp',(255,216,140),emit=3.4),loc=(x,y,5.8))) for x,y in p]; w=[(x,8.0,6.9-.8*abs(sin(x*.39))) for x in np.linspace(-12,12,120)]; K.roll('wire',w,.025,.025,m['ink'],n=200,k=6); [K.ball('bulb',(.12,.12,.16),K.mat('glow_b'+str(i%3),((255,206,110),(255,120,130),(130,220,255))[i%3],emit=2.8),loc=(a,b_,c-.16)) for i,(a,b_,c) in enumerate(w[1::4])]
    [K.ball('bank',(1.6,.9,.5),sn,loc=(x,8.8,0)) for x in(-9,-6.4,-3,2.6,5.6,8.4,11)]; night(420,300,240,.18,.34,(1,.84,.70),(1,.66,.44)); W.area('house',(0,6,9),(0,12,7),900,6,(1,.80,.62),False); W.area('tow',(-6,3,9),(-7,12,9),700,4,(1,.84,.66),False)
def klass(): classroom((255,164,132),(36,84,84),[('HAPPY',.95,0,7.1,'chy'),('NEW YEAR!',.95,0,6.0,'chalk'),('WHO GREW THE MOST?',.44,0,4.6,'chy')],('teal','yel'))

def chart():
    e=K.empty('PROP_chart'); K.box('bd',(1.35,.14,7.4),W.timber('bd_w',(255,226,170)),e,(0,0,3.75),bev=.05); ink=K.mat('inkc',(90,56,70),.6); [K.box('t',(.62 if i%2 else .34,.03,.05),ink,e,(-.66+(.31 if i%2 else .17),-.09,.5*i+.5),bev=.005,seg=1) for i in range(14)]
    for i in range(1,8): o=text(str(i),.40,ink,(0,0,0),(pi/2,0,0),.01); o.parent=e; o.location=(.32,-.09,i*.99+.02)
    return e
def mark(name,t,col,tc):
    def f():
        e=K.empty('PROP_'+name); K.box('b',(1.55,.10,.40),K.mat('mk_'+name,col,.5),e,(0,-.16,0),bev=.05); o=text(t,.25,K.mat('mkt_'+name,tc,.6),(0,0,0),(pi/2,0,0),.012); o.parent=e; o.location=(0,-.23,0); return e
    return f
def cup():
    e=K.empty('PROP_cup'); m=K.mat('cup',(250,250,246),.25,coat=.6); b=K.mat('cupb',(60,120,220),.3,coat=.5); n=40; R=[(.30,0),(.46,.12),(.56,.34),(.60,.56),(.55,.56),(.50,.34),(.40,.14),(.0,.12)]
    K.new('c',[(r*cos(2*pi*j/n),r*sin(2*pi*j/n),z) for r,z in R for j in range(n)],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(R)-1) for j in range(n)],m,e); K.roll('rim',[(.585*cos(t),.585*sin(t),.56) for t in np.linspace(0,6.29,50)],.03,.03,b,e,n=70,k=8); K.roll('h',[(.55*1,0,.46),(.86,0,.44),(.88,0,.20),(.47,0,.14)],.05,.05,m,e,n=30,k=8)
    K.cyl('sauc',.95,.06,m,e,(0,0,-.02),bev=.03,seg=48); [K.ball('dot',(.07,.03,.07),b,e,(.575*sin(a),-.575*cos(a),.36),(0,0,a)) for a in np.arange(-1.2,1.3,.4)]; K.cyl('tea',.47,.02,K.mat('tea',(190,110,50),.2,coat=.6),e,(0,0,.40)); return e
def table():
    e=K.empty('PROP_table'); w=W.timber('tab_w',(226,160,100)); K.box('t',(5.4,2.2,.18),w,e,(0,0,2.42),bev=.06); K.box('cl',(2.4,2.24,.02),K.mat('cloth_run',(236,84,96),.9),e,(0,0,2.52),bev=.005,seg=1); [K.box('l',(.22,.22,2.35),w,e,(sx*2.4,sy*.85,1.17),bev=.04) for sx in(-1,1) for sy in(-1,1)]; return e
def hand(name,l,w):
    def f(): e=K.empty('PROP_'+name); K.box('h',(w,.05,l),K.mat('inkh',(40,30,50),.5),e,(0,0,l/2-.12),bev=.02); K.ball('d',(.13,.06,.13),K.mat('goldh',(230,150,40),.3),e); return e
    return f
def fire(name,col,col2):
    def f():
        e=K.empty('PROP_'+name); a,b=K.mat('glow_'+name,col,emit=3.0),K.mat('glow2_'+name,col2,emit=3.0); n=46
        for i in range(n):
            z=1-2*(i+.5)/n; t=i*2.39996; q=math.sqrt(1-z*z); d=(q*cos(t),q*sin(t)*.5,z); K.roll('s',[tuple(x*.55 for x in d),tuple(x*(1.0 if i%2 else .78) for x in d)],.020,.020,a if i%3 else b,e,n=5,k=5).visible_shadow=False; K.ball('p',(.045,)*3,b if i%3 else a,e,tuple(x*(1.03 if i%2 else .80) for x in d)).visible_shadow=False
        return e
    return f
def crumb():
    e=K.empty('PROP_c'); K.box('c',(.7,.2,.5),K.mat('tile',(200,60,62),.6),e,bev=.05); return e
def hat():
    e=K.empty('PROP_hat'); n=24; m=[K.mat('ht0',(255,206,70),.5),K.mat('ht1',(236,70,110),.5)]; [K.new('h',[(.36*cos(a),.36*sin(a),0),(.36*cos(b),.36*sin(b),0),(0,0,.95)],[(0,1,2)],m[(i//3)%2],e,smooth=False) for i in range(n) for a,b in[(2*pi*i/n,2*pi*(i+1)/n)]]; K.ball('pp',(.12,)*3,m[1],e,(0,0,.97)); return e

