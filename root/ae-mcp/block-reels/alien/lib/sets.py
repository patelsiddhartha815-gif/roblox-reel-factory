"""alien: a night meadow with a UFO (field_dark), inside the UFO (ship_dark)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W,msets as M,jsets_star as J
from common import *; from rooms import *
def beam_mat(name,col,a,e):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=K.lin(col); em.inputs[1].default_value=e; mx.inputs[0].default_value=a; nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.use_transparent_shadow=True; return m
def field():
    m=mats(); sky(70,(70,190,180),(44,60,150),(18,14,64),-10,46,90); M.nightsky(170,9,40,66,6,48,.20); K.ball('moon',(4.2,.2,4.2),K.mat('glow_moon',(255,244,214),emit=1.3),loc=(-13,64,31)).visible_shadow=False
    K.box('ground',(160,120,.4),K.mat('grassn',(60,150,110),.95),loc=(0,40,-.2)); hl=K.mat('hill',(44,116,112),.95); [K.ball('hill',(a,6,b),hl,loc=(x,y,-.5)) for x,y,a,b in((-14,36,13,7),(12,40,15,9),(0,48,18,11))]
    house(m,6.6,17,.95,(255,170,140),'pur'); house(m,-8.4,19,1.0,(150,190,236),'red'); wn=K.mat('glow_win',(255,206,110),emit=1.6); [K.box('gw',(1.1,.08,1.1),wn,loc=(x+q,y-2.1*s,2.65*s),bev=.02) for x,y,s in((6.6,17,.95),(-8.4,19,1.0)) for q in(-1.9,1.9)]
    tr=K.mat('leafn',(40,130,110),.9); [(K.cyl('trunk',.3,3,m['DK'],loc=(x,y,1.5)),[K.ball('crown',(1.5*c,)*3,tr,loc=(x+a,y,4+b)) for a,b,c in((0,.4,1),(-.9,-.2,.7),(.9,-.1,.75))]) for x,y in((-5.2,10),(5.0,9),(10.5,14),(-12,14))]
    q=np.random.default_rng(3); g=K.mat('tuft',(84,186,130),.9); [K.new('tuft',[(x-.10,y,0),(x+.10,y,0),(x+.05*q.uniform(-2,2),y,q.uniform(.25,.5))],[(0,1,2)],g,smooth=False) for x,y in zip(q.uniform(-7,7,170),q.uniform(-7,8,170))]; [flower(x,y,0,q.uniform(.5,.9),m[c],.24) for x,y,c in((-3.0,1.2,'yel'),(-2.4,2.2,'pink'),(2.7,1.4,'cream'),(3.3,.4,'yel'),(-3.6,-.6,'cream'),(2.3,3,'pink'))]
    night(300,300,170,.10,.30,(.62,1,.80),(.50,.80,1)); W.area('beamlit',(0,-1.5,9),(0,-1,0),420,2.2,(.45,1,.62),False)
def ship():
    m=mats(); f=K.mat('sfloor',(70,64,120),.35,coat=.5); w=K.mat('swall',(86,78,150),.5,coat=.3); d=K.mat('sdark',(38,34,78),.5); gr=K.mat('glow_sg',(90,255,170),emit=2.6); pk=K.mat('glow_sp',(255,90,200),emit=2.4); cy=K.mat('glow_sc',(90,210,255),emit=2.2)
    K.cyl('fl',9,.3,f,loc=(0,0,-.15),seg=64); [K.cyl('ring',r_,.04,c,loc=(0,0,.01+.004*i),seg=64) for i,(r_,c) in enumerate(((3.4,cy),(3.25,f),(2.2,gr),(2.08,f)))]
    for i in range(15):
        a=pi*.02+i*pi*.96/14; x,y=8*cos(a),6.4*sin(a)-1; r_=math.atan2(6.4*cos(a),-8*sin(a)); K.box('pan',(1.95,.35,20),w if i%2 else d,loc=(x,y,10),rot=(0,0,r_),bev=.08); K.box('strip',(.12,.10,19),(gr,pk,cy)[i%3],loc=(x*.975,y*.97-.1,10),rot=(0,0,r_),bev=.03)
        if i%2: [K.ball('port',(.5,.12,.5),cy,loc=(x*.965,y*.96-.1,z),rot=(0,0,r_)) for z in(2.4,)]
    K.box('scr',(4.9,.3,3.5),d,loc=(0,4.6,8.2),bev=.14); K.box('scg',(4.5,.1,3.1),K.mat('glow_scr',(24,70,84),emit=.8),loc=(0,4.42,8.2),bev=.04); [K.box('scl',(4.5,.03,.03),K.mat('glow_scl',(50,130,130),emit=.9),loc=(0,4.35,6.8+.31*i),bev=.004,seg=1) for i in range(10)]
    for sd in(-1,1): K.box('cons',(1.9,1.2,2.0),d,loc=(sd*4.3,1.8,1.0),rot=(0,0,-sd*.5),bev=.12); [K.ball('btn',(.13,.13,.08),(gr,pk,cy)[(i+j)%3],loc=(sd*(3.8+.38*i),1.35+.10*i+.36*j,2.03)) for i in range(4) for j in range(2)]
    K.box('pad',(2.7,.24,6.2),K.mat('spad',(120,112,190),.4,coat=.5),loc=(0,1.05,3.2),bev=.12); K.cyl('lampc',1.4,.2,gr,loc=(0,-1,15),seg=40); night(330,340,190,.02,.34,(.70,1,.86),(1,.55,.9))
W.SETS.clear(); W.SETS.update(field_dark=field,ship_dark=ship)
def ufo():
    e=K.empty('PROP_ufo'); h=K.mat('ufoh',(176,184,214),.22,spec=.9,coat=1); d=K.mat('ufod',(74,70,120),.35,coat=.6); K.ball('disc',(3.6,3.6,.75),h,e); K.ball('low',(2.3,2.3,.75),d,e,(0,0,-.25)); K.ball('dome',(1.55,1.55,1.35),K.mat('ufog',(120,255,220),.05,coat=1,emit=.5),e,(0,0,.45)); K.cyl('ring',3.05,.16,d,e,(0,0,-.05),bev=.06,seg=64); K.cyl('emit',1.25,.2,K.mat('glow_ue',(150,255,180),emit=4),e,(0,0,-.95),seg=48)
    for i in range(14): a=2*pi*i/14; K.ball('ul',(.20,.20,.16),K.mat('glow_u%d'%(i%3),((255,90,190),(255,220,90),(90,220,255))[i%3],emit=3.2),e,(3.2*cos(a),3.2*sin(a),-.22))
    return e
def beam():
    e=K.empty('PROP_beam'); n=48
    for k_,(r0,r1,a,q) in enumerate(((1.1,2.6,.11,1.3),(.8,1.8,.10,1.7))):
        V=[(r0*cos(2*pi*i/n),r0*sin(2*pi*i/n),0) for i in range(n)]+[(r1*cos(2*pi*i/n),r1*sin(2*pi*i/n),-10) for i in range(n)]; o=K.new('cone',V,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],beam_mat('glow_beam%d'%k_,(120,255,160),a,q),e); o.visible_shadow=False
    o=K.cyl('spot',2.5,.02,K.mat('glow_spot',(130,255,170),emit=.8),e,(0,0,-9.97),seg=48); return e
def halo():
    e=K.empty('PROP_halo'); m=K.mat('hal',(200,206,232),.25,coat=.8); g=K.mat('glow_hal',(110,255,180),emit=3); K.roll('r',[(1.0*cos(t),.95*sin(t),0) for t in np.linspace(0,6.2831,50)],.10,.16,m,e,n=70,k=8); [K.ball('b',(.10,)*3,g,e,(1.06*cos(t),1.0*sin(t),0)) for t in np.arange(0,6.28,.52)]; K.roll('c',[(0,.7,.05),(.15,1.2,-.1),(.1,1.5,-.9)],.09,.09,m,e,n=30,k=8); return e
def pizza():
    e=K.empty('PROP_pizza'); c=K.mat('glow_pz',(255,196,80),emit=.9); K.new('p',[(-.95,0,.8),(.95,0,.8),(0,0,-1.1)],[(0,2,1)],c,e,smooth=False); K.roll('cr',[(-1.0,-.03,.85),(0,-.03,1.0),(1.0,-.03,.85)],.12,.12,K.mat('glow_pc',(206,120,50),emit=.8),e,n=20,k=8); [K.ball('pp',(.18,.05,.18),K.mat('glow_pp',(226,50,40),emit=.9),e,(x,-.05,z)) for x,z in((-.35,.45),(.38,.5),(.02,-.1))]; return e
def dog():
    e=K.empty('PROP_dog'); a=K.mat('glow_dg',(240,180,110),emit=.8); b=K.mat('glow_db',(130,74,40),emit=.7); k=K.mat('glow_dk',(30,20,24),emit=.2); K.box('h',(1.5,.1,1.3),a,e,bev=.05); [K.box('e',(.42,.12,.95),b,e,(sd*.86,-.03,.20),(0,sd*.2,0),bev=.05) for sd in(-1,1)]; [K.ball('y',(.13,.05,.16),k,e,(sd*.36,-.08,.18)) for sd in(-1,1)]; K.box('m',(.8,.12,.5),K.mat('glow_dm',(255,240,220),emit=.8),e,(0,-.03,-.32),bev=.05); K.ball('n',(.16,.06,.11),k,e,(0,-.12,-.16)); K.box('t',(.24,.06,.34),K.mat('glow_dt',(255,110,130),emit=.9),e,(0,-.12,-.58),bev=.05); return e
def youp():
    e=K.empty('PROP_you'); p=K.mat('glow_yp',(255,120,190),emit=1.3); o=text('YOU',1.35,K.mat('glow_yt',(255,255,255),emit=2.2),(0,0,0),depth=.04); o.parent=e; o.location=(0,-.08,.08); [K.box('b',s_,p,e,l,bev=.02) for s_,l in(((3.9,.06,.12),(0,0,1.15)),((3.9,.06,.12),(0,0,-1.05)),((.12,.06,2.3),(1.92,0,.05)),((.12,.06,2.3),(-1.92,0,.05)))]; return e
def puff():
    e=K.empty('PROP_pf'); K.ball('s',(.30,.22,.30),K.mat('glow_pf',(214,240,226),.95,emit=.35),e); return e
W.PROPS.clear(); W.PROPS.update(ufo=ufo,beam=beam,halo=halo,pizza=pizza,dog=dog,you=youp,**{f'p{i}':puff for i in range(8)},**{f'h{i}':J.heart for i in range(8)},**{f's{i}':J.star for i in range(4)})
