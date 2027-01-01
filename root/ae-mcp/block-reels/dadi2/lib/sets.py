"""dadi: New Year living room (room_dark), classroom (class_day), the colourful street (street_day), the snowy square at midnight (sq_dark)"""
import kit as K,world as W,jsets as J,msets as M,rooms as R
from common import *
from math import sin,cos,pi
def klass(): R.classroom((255,164,132),(36,84,84),[('HAPPY',.95,0,7.1,'chy'),('NEW YEAR!',.95,0,6.0,'chalk'),('2027',.8,0,4.7,'chy')],desks=False)
def square():
    M.street(); w=W.timber('stage',(214,130,80)); K.box('stg',(7.6,3.0,1.5),w,loc=(0,2.4,.75),bev=.06); K.box('stf',(7.6,.10,1.0),K.mat('stf',(200,30,60),.8),loc=(0,.86,.78),bev=.03); [K.ball('stb',(.11,)*3,K.mat('glow_stb',(255,214,120),emit=3.0),loc=(x,.80,1.32)) for x in [-3.5+.5*i for i in range(15)]]
W.SETS.clear(); W.SETS.update(room_dark=M.room,class_day=klass,street_day=J.street,sq_dark=square)
W.PROPS.clear(); W.PROPS.update(f1=M.fire('f1',(255,196,70),(255,250,220)),f2=M.fire('f2',(255,90,140),(255,210,220)),f3=M.fire('f3',(90,210,255),(230,250,255)),**{f'c{i}':(lambda i=i:conf(i)) for i in range(16)},ring=lambda:ring(),**drops((150,214,255),4,(.055,.045,.085),.45),photo=lambda:photo(),**{f's{i}':J.star for i in range(4)})
def conf(i):
    e=K.empty(f'PROP_c{i}'); K.box('cf',(.20,.03,.12),K.mat('glow_cf%d'%(i%5),((255,206,70),(255,90,140),(90,210,255),(130,240,140),(255,255,255))[i%5],.5,emit=.8),e,bev=.005,seg=1); return e

def ring():
    e=K.empty('PROP_ring'); m=K.mat('glow_ring',(255,236,150),emit=1.6); K.roll('r',[(.98*cos(t),.80*sin(t),.05) for t in np.linspace(0,6.2831,60)],.055,.02,m,e,n=80,k=8); K.cyl('d',.92,.012,K.mat('glow_ringd',(255,240,180),emit=.55),e,(0,0,.03),bev=.002,seg=48); return e
def photo():
    """Grandma and Grandpa dancing side by side, in a gold frame; faces -Y, centre = origin"""
    e=K.empty('PROP_photo'); b=lambda n,s_,c,l,r=(0,0,0),v=.03,em=0:K.box(n,s_,K.mat('ph_%d_%d_%d'%c,c,.7,emit=em),e,l,r,bev=v)
    K.box('fr',(3.1,.18,2.6),K.mat('ph_gold',(255,190,60),.25,coat=.6),e,(0,.06,0),bev=.08); b('bg',(2.7,.05,2.2),(255,214,150),(0,-.05,0)); b('fl',(2.7,.06,.45),(200,130,80),(0,-.06,-.88)); [K.ball('lb',(.05,)*3,K.mat('glow_phb',(255,250,210),emit=1.5),e,(x,-.09,.86-.10*abs(sin(x*3)))) for x in np.arange(-1.2,1.21,.3)]
    for x,body,legs,hair,skin,s_ in((.55,(255,70,130),(110,70,160),(255,250,250),(240,196,170),1),(-.55,(60,140,90),(80,64,52),(176,176,186),(232,184,150),1.08)):
        k=s_; y=-.13; b('tor',(.46*k,.10,.46*k),body,(x,y,-.10)); [b('leg',(.21*k,.10,.44*k),legs,(x+q*.12*k,y,-.55),(0,q*-.10,0)) for q in(-1,1)]; b('hd',(.36*k,.12,.34*k),skin,(x,y,.32*k),v=.05); b('hr',(.42*k,.14,.15*k),hair,(x,y-.005,.50*k),v=.05); [b('hs',(.07*k,.14,.26*k),hair,(x+q*.20*k,y,.36*k),v=.02) for q in(-1,1)]
        out=1 if x>0 else -1; b('arm',(.18*k,.10,.46*k),body,(x+out*.40*k,y,.22*k),(0,out*.55,0)); b('arm',(.18*k,.10,.40*k),body,(x-out*.31*k,y,-.02*k),(0,out*.95,0)); [b('ey',(.045,.03,.075),(40,30,40),(x+q*.085,y-.07,.34*k),v=.01) for q in(-1,1)]; K.roll('sm',[(x+a*.09,y-.075,.23*k+.05*a*a) for a in np.linspace(-1,1,9)],.012,.012,K.mat('ph_mo',(150,40,60),.6),e,n=14,k=6)
        if out<0: b('mu',(.22,.04,.06),(150,150,160),(x,y-.075,.265*k),v=.015)
    return e
