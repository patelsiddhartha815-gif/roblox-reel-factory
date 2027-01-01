"""{BRAND}: parts shared by our own sets (living rooms, gardens, classrooms). Floor z=0, camera on the -Y side."""
import bpy,math,os,numpy as np
from math import sin,cos,pi
import kit as K,world as W
O=bpy.data.objects
def text(s,size,m,loc,rot=(pi/2,0,0),depth=.012,align='CENTER'):
    c=bpy.data.curves.new('text','FONT'); c.body=s; c.size=size; c.align_x=align; c.align_y='CENTER'; c.extrude=depth; c.font=bpy.data.fonts.load(os.path.join(K.ASSETS,'Montserrat-ExtraBold.ttf'),check_existing=True); c.materials.append(m)
    t=K.link(bpy.data.objects.new('text',c),loc=loc,rot=rot); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); o=K.link(bpy.data.objects.new('text',me),loc=loc,rot=rot); bpy.data.objects.remove(t); return o
def sky(y,lo,mid,hi,z0=-6,z1=26,w=60):
    m=bpy.data.materials.new('sky'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; em=N.new('ShaderNodeEmission'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.18; e[0].color=K.lin(lo); e[1].position=.75; e[1].color=K.lin(hi); e.new(.42).color=K.lin(mid)
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],N['Material Output'].inputs[0]); o=K.new('sky',[(-w,y,z0),(w,y,z0),(w,y,z1),(-w,y,z1)],[(0,1,2,3)],m); o.visible_shadow=False; u=K.new('sky_top',[(-w,y,z1-.05),(w,y,z1-.05),(w,y,z1+90),(-w,y,z1+90)],[(0,1,2,3)],K.mat('glow_skytop',hi,1,spec=0,emit=1)); u.visible_shadow=False; u.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1); return o
def cloud(x,y,z,s,col=(255,250,246)):
    m=K.mat('glow_cloud',col,.9,emit=.55)
    for a,b,c in((0,0,1),(-1.1,-.15,.7),(1.1,-.12,.74),(.5,.35,.7),(-.5,.32,.66),(1.9,-.3,.42),(-1.9,-.3,.4)): K.ball('cloud',(s*c,s*.4,s*c*.72),m,loc=(x+a*s,y,z+b*s)).visible_shadow=False
def hole_wall(x0,x1,z1,y,th,m,hx0,hx1,hz0,hz1):
    """a wall with one opening"""
    for a,b,c,d in((x0,hx0,0,z1),(hx1,x1,0,z1),(hx0,hx1,0,hz0),(hx0,hx1,hz1,z1)):
        if b-a>.01 and d-c>.01: K.box('wall',(b-a,th,d-c),m,loc=((a+b)/2,y,(c+d)/2),bev=.004,seg=1)
def planks(m1,m2,x=10,y0=-9,y1=5.2,w=.9):
    r=np.random.default_rng(3)
    for i,a in enumerate(np.arange(-x,x+.1,w)):
        c=y0-r.uniform(0,3)
        while c<y1: L=r.uniform(3.2,5.6); W.beam((a,c,-.1),(a,min(c+L-.03,y1),-.1),w-.03,.2,m1 if r.random()<.6 else m2,.014); c+=L
def flower(x,y,z,h,m,s=.32,leaf=(70,150,80)):
    g=K.mat('stem',leaf,.7); K.roll('stem',[(x,y,z),(x+.04,y,z+h*.5),(x,y-.03,z+h)],.035,.035,g,n=14,k=6)
    for a in range(6): K.ball('petal',(s*.42,s*.16,s*.42),m,loc=(x+s*.62*cos(a*pi/3),y-.05,z+h+s*.62*sin(a*pi/3)))
    K.ball('heart',(s*.36,s*.2,s*.36),K.mat('heart',(120,70,34),.8),loc=(x,y-.1,z+h)); K.ball('leaf',(.2,.05,.09),g,loc=(x+.18,y,z+h*.45),rot=(0,-.5,0))
def bush(x,y,z,s,m,seed=0):
    r=np.random.default_rng(seed)
    for _ in range(9): K.ball('bush',(s*r.uniform(.38,.58),)*3,m,loc=(x+r.uniform(-.7,.7)*s,y+r.uniform(-.3,.3)*s,z+r.uniform(.1,.75)*s))
def frame(x,y,z,w,h,m,pic,mat2):
    K.box('frame',(w,.12,h),m,loc=(x,y,z),bev=.04); K.box('pic',(w-.2,.04,h-.2),mat2,loc=(x,y-.06,z),bev=.005); pic and pic(x,y-.09,z)
def night(key=150,rim=520,fill=60,sun=.10,bg=.13,keycol=(.36,.52,1),rimcol=(.45,.65,1)):
    O['sun'].data.energy=sun; O['sun'].data.color=(.5,.65,1); O['key'].data.energy=key; O['key'].data.color=keycol; O['key'].data.size=2.2; O['fill'].data.energy=fill; O['rim'].data.energy=rim; O['rim'].data.color=rimcol; b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[1].default_value=bg; b.inputs[0].default_value=(.2,.32,.8,1)
def drops(col,n,size=(.05,.05,.085),emit=.25):
    """n little drops as props d0..dn"""
    def one(i):
        def f(): e=K.empty(f'PROP_d{i}'); K.ball('drop',size,K.mat('glow_drop',col,.1,spec=.8,coat=1,emit=emit),e); return e
        return f
    return {f'd{i}':one(i) for i in range(n)}
