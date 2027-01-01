"""THE HARBOR for 'Three Bells': night dock, bell gantry, sea, ship, moon, lighthouse, town lights. Props: bell (pivot at its top), gull, wave (origin at its foot),
mug, flash, ring. Floor z=0 is the dock, x -9..9, y -4.5..4.5; the sea is at z=-3 and the camera stands on the -Y side."""
import bpy,bmesh,math,numpy as np
from math import sin,cos,pi
from mathutils import Vector as V
import kit as K,world as W
r=np.random.default_rng(71)
BELL_AT=(3.4,2.6,8.4)
def nodes_emit(m,base,em,strength):
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=K.lin(em); b.inputs['Emission Strength'].default_value=strength; return m
def night_sky():
    s=bpy.data.materials.new('sky_night'); s.use_nodes=True; nt=s.node_tree; N=nt.nodes; L=nt.links.new
    for n in list(N): N.remove(n)
    out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); rp=N.new('ShaderNodeValToRGB'); mr=N.new('ShaderNodeMapRange')
    mr.inputs[1].default_value=-115; mr.inputs[2].default_value=265; L(tc.outputs['Object'],sp.inputs[0]); L(sp.outputs['Z'],mr.inputs[0]); L(mr.outputs[0],rp.inputs[0])
    e=rp.color_ramp.elements; e[0].position=.0; e[0].color=K.lin((58,40,96)); e[1].position=1.0; e[1].color=K.lin((6,6,26)); m=rp.color_ramp.elements.new(.32); m.color=K.lin((40,30,84))
    L(rp.outputs[0],em.inputs[0]); em.inputs[1].default_value=1.0; L(em.outputs[0],out.inputs[0]); return s
def sea_mat():
    m=K.mat('sea_night',(10,26,62),.16,spec=.6); return m
def bell_mesh(name,m):
    prof=[(0,0),(1.2,0),(1.8,-.6),(2.2,-2.6),(3.0,-5.8),(4.0,-8.4),(4.7,-9.6),(4.7,-10.3),(4.2,-10.3),(3.5,-9.2),(2.8,-6.2),(1.8,-2.8),(1.0,-1.0),(0,-.8)]
    prof=[(x*.4,z*.4) for x,z in prof]; seg=40; vs=[];fs=[]
    for i,(rr,z) in enumerate(prof):
        for j in range(seg): a=2*pi*j/seg; vs.append((rr*cos(a),rr*sin(a),z))
    for i in range(len(prof)-1):
        for j in range(seg): a=i*seg+j; b=i*seg+(j+1)%seg; fs.append((a,b,b+seg,a+seg))
    return K.new(name,vs,fs,m)
def harbor():
    WD=W.timber('wood',(150,118,104)); DK=W.timber('wood_dark',(92,70,72)); IRON=K.mat('iron',(31,44,59),.35); LAMP=K.mat('glow_lamp',(255,178,70),emit=5)
    # lights: cold moon, warm lantern key, cool fill, teal rim
    sc=bpy.context.scene; w=sc.world; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.05,.055,.15,1); bg.inputs[1].default_value=.55
    O=bpy.data.objects; O['sun'].data.energy=1.7; O['sun'].data.color=(.6,.7,1.0); O['sun'].rotation_euler=V((.45,-.30,-.62)).to_track_quat('-Z','Y').to_euler()
    O['key'].data.energy=300; O['key'].data.color=(1,.66,.36); O['fill'].data.energy=190; O['fill'].data.color=(.52,.64,1); O['rim'].data.energy=420; O['rim'].data.color=(.42,.78,1)
    # dock planks (run along Y), edge beam, posts with lanterns
    for x in np.arange(-9.3,9.31,.62): W.beam((x,-4.6,-.126),(x,4.7,-.126),.585,.252,WD if int(x*5)%4 else DK,.02)
    W.beam((-9.6,-4.7,-.32),(9.6,-4.7,-.32),.3,.5,DK); W.beam((-9.6,4.8,-.32),(9.6,4.8,-.32),.3,.5,DK)
    for x in(-8.6,8.6): W.beam((x,-4.3,0),(x,-4.3,3.3),.42,.42,DK); K.box('lantern',(.36,.36,.46),LAMP,loc=(x,-4.3,3.55))
    W.beam((-8.6,-4.3,2.2),(8.6,-4.3,2.2),.14,.14,K.mat('rope',(190,160,110),.9)); 
    # bell gantry behind the right-hand side
    for x in(1.7,5.1): W.beam((x,2.6,0),(x,2.6,9.0),.5,.5,DK)
    W.beam((1.4,2.6,8.9),(5.4,2.6,8.9),.55,.5,DK); W.beam((1.9,2.6,7.2),(3.0,2.6,8.7),.18,.22,DK); W.beam((4.9,2.6,7.2),(3.8,2.6,8.7),.18,.22,DK)
    K.cyl('pin',.16,.9,IRON,loc=(3.4,2.6,8.55),rot=(0,pi/2,0))
    # sea, sky, moon, stars
    K.new('sea',[(-420,4.9,-3.0),(420,4.9,-3.0),(420,420,-3.0),(-420,420,-3.0)],[(0,1,2,3)],sea_mat())
    K.new('sea_front',[(-420,-260,-3.0),(420,-260,-3.0),(420,-4.85,-3.0),(-420,-4.85,-3.0)],[(0,1,2,3)],sea_mat())
    K.new('sky',[(-460,230,-115),(460,230,-115),(460,230,265),(-460,230,265)],[(0,1,2,3)],night_sky()).visible_shadow=False
    moon=K.mat('glow_moon',(255,244,214),.5,emit=6); K.ball('moon',(10,10,10),moon,loc=(-18,215,95)); K.ball('moonhalo',(15,15,15),K.selflit(K.mat('glow_halo',(120,130,200),.5,emit=.5),.5),loc=(-18,216,95)).visible_shadow=False
    st=K.mat('glow_star',(255,250,235),.5,emit=8)
    for _ in range(140): K.ball('star',(.35,.2,.35),st,loc=(r.uniform(-340,340),224,r.uniform(-20,245)))
    # ship (silhouette in the moonlight), lighthouse, town lights
    HW=W.timber('wood_ship',(70,52,54)); cream=K.mat('sail',(214,204,176),.9)
    K.box('hull',(26,7,4.6),HW,loc=(-26,62,-.4),bev=.9); K.box('deck',(24,6,1.0),HW,loc=(-26,62,2.3),bev=.2); K.box('stern',(6,7,5.5),HW,loc=(-36,62,2.6),bev=.5)
    for mx,mh in((-30,30),(-22,34)): K.cyl('mast',.55,mh,HW,loc=(mx,62,mh/2+2)); K.box('sail',(9,.3,mh*.55),cream,loc=(mx,61,mh*.52+2),bev=.1)
    K.box('lhb',(1,1,1),IRON,loc=(0,0,-200)); 
    for i in range(6): K.cyl('lh',6.4-i*.45,6.2,K.mat('lh_red',(190,38,30),.6) if i%2 else K.mat('lh_white',(226,220,206),.6),loc=(60,140,3.1+i*6.2))
    K.ball('lamp',(3.2,3.2,3.2),K.mat('glow_lh',(255,235,170),emit=12),loc=(60,140,41)); K.cyl('lhroof',4.6,2.6,IRON,loc=(60,140,44.5))
    win=K.mat('glow_win',(255,200,110),emit=6)
    for k in range(26): x=r.uniform(95,190); y=r.uniform(90,170); h=r.uniform(7,13); K.box('house',(r.uniform(8,13),8,h),K.mat('house_dark',(58,46,66),.8),loc=(x,y,h/2-1)); K.box('win',(1.6,.3,1.8),win,loc=(x+r.uniform(-3,3),y-4.1,h*.45))
    K.box('hill',(400,120,40),K.mat('hill_dark',(34,34,56),.9),loc=(150,190,-14),bev=6)
def bell():
    e=K.empty('PROP_bell',loc=(0,0,-150)); e.rotation_mode='QUATERNION'; brass=K.mat('brass',(226,158,48),.26,spec=.7,coat=.3); bell_mesh('bellbody',brass).parent=e
    K.ball('clapper',(.3,.3,.3),K.mat('iron',(31,44,59),.35),e,(0,0,-3.95)); K.cyl('crown',.42,.5,K.mat('iron',(31,44,59),.35),e,(0,0,.3)); K.box('band',(.1,.1,.1),K.mat('brass',(226,158,48)),e,(0,0,-200)); return e
def gull():
    e=K.empty('PROP_gull'); w=K.mat('gull_white',(244,242,236),.8); K.ball('gbody',(.62,.42,.40),w,e,(0,0,.0)); K.ball('ghead',(.26,.26,.26),w,e,(0,-.42,.34)); K.cyl('gbeak',.08,.36,K.mat('gull_beak',(244,150,30),.5),e,(0,-.72,.32),(pi/2,0,0),seg=10)
    K.ball('gtail',(.30,.26,.14),w,e,(0,.55,.08)); [K.ball('geye',(.045,.045,.045),K.mat('gull_eye',(10,10,14),.3),e,(sd*.17,-.6,.42)) for sd in(-1,1)]
    cone=K.cyl('ghat',.16,.42,K.mat('hat_blue',(52,84,190),.7),e,(0,-.42,.70),(.2,0,0),seg=8); return e
def wave():
    """a wall of water: foot at z=0, crest curls over towards -Y. Extruded along x."""
    H=44.0; nu,nx=40,60; vs=[];fs=[]
    m=K.mat('wave_water',(10,58,92),.12,spec=.8); nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.35; add=N.new('ShaderNodeMath'); add.operation='ADD'; add.inputs[1].default_value=0
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=36; mr.inputs[2].default_value=44; mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'
    mix.inputs[6].default_value=K.lin((14,84,132)); mix.inputs[7].default_value=K.lin((132,186,208))
    L(tc.outputs['Object'],sp.inputs[0]); L(tc.outputs['Object'],ns.inputs[0]); L(sp.outputs['Z'],add.inputs[0]); L(ns.outputs[0],add.inputs[1]); L(add.outputs[0],mr.inputs[0]); L(mr.outputs[0],mix.inputs[0])
    L(mix.outputs[2],b.inputs['Base Color']); L(mix.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.22
    for i in range(nu+1):
        u=i/nu; z=H*u; y=-16*max(0,(u-.55)/.45)**2.2+3.0*sin(u*3.0); 
        for j in range(nx+1):
            x=-46+92*j/nx; ripple=.55*sin(x*.31+u*6.0)+.35*sin(x*.83-u*9.0); vs.append((x,y+ripple*(.4+u),z))
    for i in range(nu):
        for j in range(nx): a=i*(nx+1)+j; fs.append((a,a+1,a+nx+2,a+nx+1))
    o=K.new('wave',vs,fs,m); e=K.empty('PROP_wave',loc=(0,0,-150)); o.parent=e; e.rotation_mode='QUATERNION'; return e
def mug():
    e=K.empty('PROP_mug',loc=(0,0,-150)); e.rotation_mode='QUATERNION'; c=K.mat('mug_enamel',(236,96,64),.3,spec=.5); cream=K.mat('mug_cream',(240,230,204),.4)
    K.cyl('mugbody',.42,.62,c,e,(0,0,.31),seg=24); K.cyl('mugband',.43,.10,cream,e,(0,0,.40),seg=24); K.cyl('tea',.36,.02,K.selflit(K.mat('tea',(120,58,18),.1),.6),e,(0,0,.62),seg=24)
    K.roll('mughandle',[(.42,0,.50),(.66,0,.46),(.70,0,.30),(.56,0,.14),(.42,0,.12)],.05,.05,c,e,n=30,k=8); return e
def flash():
    e=K.empty('PROP_flash',loc=(0,0,-150)); e.rotation_mode='QUATERNION'; m=K.mat('glow_flash',(255,246,220),.5,emit=30)
    K.ball('flashcore',(1,1,1),m,e); [K.cyl('spike',.05,5.0,m,e,(0,0,0),rot=(pi/2,0,a),seg=6) for a in np.linspace(0,pi,5,endpoint=False)]; return e
def ring():
    e=K.empty('PROP_ring',loc=(0,0,-150)); e.rotation_mode='QUATERNION'; m=K.mat('glow_ring',(160,220,255),.5,emit=10)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=False,segments=64,radius1=1.0,radius2=1.0,depth=.06); o=K._from_bmesh('ringband',bm,m,e,None,(0,0,0),(pi/2,0,0)); o.scale=(1,1,1); return e
PROPS={'bell':bell,'gull':gull,'wave':wave,'mug':mug,'flash':flash,'ring':ring}
