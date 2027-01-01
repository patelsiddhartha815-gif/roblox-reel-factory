"""dj: night block party in the colourful street: DJ stage with speakers, light floor, moving light beams (party_dark)"""
import bpy,math,numpy as np
from math import sin,cos,pi
import kit as K,world as W,jsets as J,msets as M
from common import *; from rooms import *
def beam_mat(name,col,a,e):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=K.lin(col); em.inputs[1].default_value=e; mx.inputs[0].default_value=a; nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; m.use_transparent_shadow=True; return m
COL=((255,70,170),(70,210,255),(255,206,70),(150,90,255))
def party():
    m=mats(); sky(80,(150,80,190),(66,44,150),(16,16,66),-10,60,100); M.nightsky(120,9,44,76,16,62,.22); K.box('ground',(120,120,.4),K.mat('paven',(92,86,130),.8),loc=(0,30,-.22))
    J.tall(m,0,17.5,8.4,14.6,(240,176,56),'red',1); J.tall(m,-8.3,18,7.2,12.4,(96,186,120),'yel',2); J.tall(m,8.3,18,7.2,13.2,(160,120,220),'teal',3); J.tall(m,-16,19,7.4,15,(240,130,110),'blue',4); J.tall(m,16,19,7.4,14,(96,170,226),'pur',5)
    f=K.mat('floorb',(26,24,44),.25,coat=.6); K.box('floor',(13.2,11.4,.10),f,loc=(0,-1.9,-.06),bev=.03)
    d=K.mat('stgd',(44,38,74),.45,coat=.3); K.box('stage',(9.0,4.6,DZ),d,loc=(0,5.7,DZ/2),bev=.06); [K.ball('stb',(.12,)*3,K.mat('glow_stb%d'%(i%3),COL[i%3],emit=3.2),loc=(-4.2+.6*i,3.36,DZ-.28)) for i in range(15)]; [K.box('stl',(8.7,.05,.07),K.mat('glow_stl',(90,220,255),emit=2.4),loc=(0,3.37,z),bev=.01) for z in(.35,DZ-.75)]
    b=K.mat('booth',(30,26,52),.35,coat=.5); K.box('booth',(4.3,1.5,2.36),b,loc=(0,DY-1.55,DZ+1.18),bev=.08); K.box('btop',(4.6,1.7,.12),K.mat('btop',(70,64,110),.3,coat=.6),loc=(0,DY-1.6,DZ+2.40),bev=.04); g=K.mat('glow_dj',(255,226,90),emit=2.6); text('DJ',1.55,g,(0,DY-2.34,DZ+1.15),depth=.05)
    for s_,l in(((4.0,.05,.09),(0,0,2.18)),((4.0,.05,.09),(0,0,.16)),((.09,.05,2.05),(-1.98,0,1.17)),((.09,.05,2.05),(1.98,0,1.17))): K.box('bf',s_,K.mat('glow_bf',(255,80,180),emit=2.6),loc=(l[0],DY-2.33,DZ+l[2]),bev=.01)
    K.box('mix',(.7,1.1,.08),K.mat('mixr',(24,22,34),.4),loc=(0,DY-1.7,DZ+2.50),bev=.02); [K.ball('knob',(.06,.06,.05),K.mat('glow_k%d'%(i%3),COL[i%3],emit=2),loc=(-.2+.2*(i%3),DY-2.05+.26*(i//3),DZ+2.57)) for i in range(9)]
    sp=K.mat('spk',(34,32,46),.6); co=K.mat('spc',(70,68,92),.4,coat=.4); ck=K.mat('spk2',(18,18,26),.5)
    for sd in(-1,1):
        for z,h in((DZ,3.0),(DZ+3.05,2.5)):
            K.box('speaker',(1.75,1.5,h),sp,loc=(sd*3.45,5.6,z+h/2),bev=.08); r_=.62 if h==3.0 else .52; K.cyl('cone',r_,.10,co,loc=(sd*3.45,4.83,z+h*.38),rot=(pi/2,0,0),seg=40,bev=.03); K.ball('dome',(r_*.42,.14,r_*.42),ck,loc=(sd*3.45,4.78,z+h*.38)); K.cyl('ring',r_+.08,.06,K.mat('glow_sr%d'%(sd>0),COL[sd>0],emit=2.2),loc=(sd*3.45,4.86,z+h*.38),rot=(pi/2,0,0),seg=40); K.cyl('cone2',.24,.10,co,loc=(sd*3.45,4.83,z+h*.80),rot=(pi/2,0,0),seg=30,bev=.02)
        K.cyl('truss',.13,15,m['steel'],loc=(sd*5.6,8.4,7.5)); K.cyl('trussb',.13,15,m['steel'],loc=(sd*5.0,8.4,7.5)); [K.box('tr',(.7,.07,.07),m['steel'],loc=(sd*5.3,8.4,z),rot=(0,.6*(1 if int(z)%2 else -1),0),bev=.02,seg=1) for z in np.arange(1,15,1.0)]
    K.box('trt',(11.6,.2,.2),m['steel'],loc=(0,8.4,14.9),bev=.04); K.box('trt',(11.6,.2,.2),m['steel'],loc=(0,8.4,14.3),bev=.04)
    w=[(x,3.4,11.8-1.1*abs(sin(x*.45))) for x in np.linspace(-12,12,120)]; K.roll('wire',w,.025,.025,m['ink'],n=200,k=6); [K.ball('bulb',(.13,.13,.17),K.mat('glow_b'+str(i%4),COL[i%4],emit=2.8),loc=(a,b_,c-.17)) for i,(a,b_,c) in enumerate(w[1::5])]
    night(520,420,260,.16,.34,(1,.86,.74),(1,.52,.86)); W.area('front',(0,-9.5,7.5),(0,-4,3.4),420,4.5,(1,.86,.76),False); W.area('djl',(0,.6,10.5),(0,5.5,7.1),520,3.0,(1,.88,.78),False); W.area('djr',(0,9.5,10.9),(0,5.5,7.3),420,2.4,(.55,.75,1),False); W.area('hous',(0,8,10),(0,17,9),1100,8,(.80,.62,1),False); W.area('back',(0,2.6,8.5),(0,1,3.5),260,4,(1,.55,.85),False)
DY,DZ=5.5,2.8
W.SETS.clear(); W.SETS.update(party_dark=party)
def tiles(k):
    def f():
        e=K.empty(f'PROP_t{k}')
        for i in range(8):
            for j in range(7):
                on=(i+j+k)%2==0; c=COL[(i*2+j*3+k)%4]; K.box('t',(1.5,1.5,.06),K.mat(('glow_tn%d' if on else 'glow_tf%d')%((i*2+j*3+k)%4),c if on else tuple(q*.42 for q in c),.3,emit=1.25 if on else .22,coat=.3),e,(-5.6+1.6*i,-6.7+1.6*j,.01),bev=.03,seg=1)
        return e
    return f
def lightbeam(i):
    def f():
        e=K.empty(f'PROP_b{i}'); n=32; r0,r1,L=.14,1.7,15; V=[(r0*cos(2*pi*q/n),r0*sin(2*pi*q/n),0) for q in range(n)]+[(r1*cos(2*pi*q/n),r1*sin(2*pi*q/n),-L) for q in range(n)]; o=K.new('cone',V,[(q,(q+1)%n,(q+1)%n+n,q+n) for q in range(n)],beam_mat(f'glow_beam{i}',COL[i],.10,1.5),e); o.visible_shadow=False
        K.cyl('can',.34,.8,K.mat('can',(30,30,40),.4),e,(0,0,.35),bev=.05); K.ball('lamp',(.26,.26,.12),K.mat(f'glow_lamp{i}',COL[i],emit=5),e,(0,0,-.06)); return e
    return f
def record(c):
    def f():
        e=K.empty('PROP_rec'); K.cyl('plate',.86,.06,K.mat('plate',(150,150,176),.25,coat=.6),e,(0,0,0),bev=.02,seg=56); K.cyl('v',.80,.05,K.mat('vinyl',(16,16,22),.22,coat=.8),e,(0,0,.05),bev=.01,seg=56); [K.cyl('gr',r_,.052,K.mat('vin%d'%(i%2),((30,30,40),(14,14,18))[i%2],.25,coat=.6),e,(0,0,.051+.0006*i),seg=56) for i,r_ in enumerate((.72,.66,.58,.52,.44,.38))]
        K.cyl('lab',.30,.056,K.mat('glow_lab%d'%c[0],c,.5,emit=.7),e,(0,0,.056),seg=40); K.box('mark',(.10,.44,.01),K.mat('glow_mk',(255,255,255),emit=1.4),e,(0,.54,.082),bev=.003,seg=1); K.cyl('pin',.03,.12,K.mat('plate',(150,150,176)),e,(0,0,.10)); return e
    return f
def phones():
    e=K.empty('PROP_phones'); a=K.mat('ph1',(28,26,42),.35,coat=.5); g=K.mat('glow_ph',(80,240,220),emit=2.0)
    for sd in(-1,1): K.cyl('cup',.36,.24,a,e,(sd*1.0,0,-.04),(0,pi/2,0),bev=.05,seg=40); K.cyl('ringp',.25,.05,g,e,(sd*1.13,0,-.04),(0,pi/2,0),bev=.01,seg=40); K.cyl('pad',.32,.14,K.mat('ph2',(80,74,110),.8),e,(sd*.86,0,-.04),(0,pi/2,0),bev=.05,seg=40)
    K.roll('band',[(1.02*sin(t),.0,1.06*cos(t)) for t in np.linspace(-pi*.46,pi*.46,40)],.05,.11,a,e,n=60); return e
def conf(i):
    e=K.empty(f'PROP_c{i}'); K.box('cf',(.20,.03,.12),K.mat('glow_cf%d'%(i%5),((255,206,70),(255,90,140),(90,210,255),(130,240,140),(255,255,255))[i%5],.5,emit=.8),e,bev=.005,seg=1); return e
W.PROPS.clear(); W.PROPS.update(ta=tiles(0),tb=tiles(1),rec0=record((255,80,180)),rec1=record((80,220,255)),phones=phones,s0=J.star,**{f'b{i}':lightbeam(i) for i in range(4)},**{f'c{i}':(lambda i=i:conf(i)) for i in range(16)},**{f'p{i}':J.puff for i in range(8)},**drops((150,210,255),1,(.06,.06,.10),.5))
