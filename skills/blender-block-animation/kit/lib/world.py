"""Sets, props, light and camera. A set is a function in SETS; a prop is a function in PROPS that returns one empty or object.
Build only what the camera sees, but build that densely, and never leave two planks or stones the same."""
import bpy,bmesh,math,os,numpy as np
from math import sin,cos,pi
from mathutils import Vector as V,Matrix,Quaternion,noise
import kit as K
r=np.random.default_rng(39)
# ---------- materials ----------
def timber(name,tint,rough=.72):
    """painted wood grain; every object gets its own brightness"""
    m=bpy.data.materials.get(name)
    if m: return m
    m=K.mat(name,(200,150,110),rough,spec=.3); nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=K.image(os.path.join(K.ASSETS,'wood_a.png')); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=K.lin(tint)
    h=N.new('ShaderNodeHueSaturation'); o=N.new('ShaderNodeObjectInfo'); q=N.new('ShaderNodeMapRange'); q.inputs[3].default_value=.72; q.inputs[4].default_value=1.22; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.03
    L(t.outputs[0],x.inputs[6]); L(o.outputs['Random'],q.inputs[0]); L(q.outputs[0],h.inputs['Value']); L(x.outputs[2],h.inputs['Color']); L(h.outputs[0],b.inputs['Base Color']); L(t.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
def snow():
    m=bpy.data.materials.get('snow')
    if m: return m
    m=K.mat('snow',(250,246,244),.62,spec=.22); nt=m.node_tree; N=nt.nodes; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=1.6; a.inputs['Detail'].default_value=7; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.16; bp.inputs['Distance'].default_value=.12
    nt.links.new(tc.outputs['Object'],a.inputs[0]); nt.links.new(a.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal']); return m
def worn():
    """last step of every set: soft mottling on each flat colour, or it looks like plastic"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith(('head_','hair_','cloth_','skin','sky','snow','glow','fleece','mount')): continue
        nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
        if not b or b.inputs['Base Color'].links: continue
        N=nt.nodes; L=nt.links.new; c=tuple(b.inputs['Base Color'].default_value); tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=1.7; a.inputs['Detail'].default_value=8; a.inputs['Roughness'].default_value=.62; L(tc.outputs['Object'],a.inputs['Vector']); q=N.new('ShaderNodeValToRGB'); e=q.color_ramp.elements
        soft=m.name.startswith(('boot','sole','clip','ear','cookie')); lo,hi=(.90,1.03) if soft else (.72,1.15); e[0].position=.30; e[1].position=.72; e[0].color=tuple(x*lo for x in c[:3])+(1,); e[1].color=tuple(min(1,x*hi+.006) for x in c[:3])+(1,); L(a.outputs[0],q.inputs[0]); L(q.outputs[0],b.inputs['Base Color'])
        g=N.new('ShaderNodeMapRange'); ro=b.inputs['Roughness'].default_value; g.inputs[3].default_value=min(1,ro+.22); g.inputs[4].default_value=max(.2,ro+.02); L(a.outputs[0],g.inputs[0]); L(g.outputs[0],b.inputs['Roughness'])
# ---------- parts ----------
def beam(p,q,depth,height,m,bev=.03):
    """bevelled timber from p to q with the grain running along it"""
    p,q=V(p),V(q); d=(q-p).normalized(); Ln=(q-p).length; s=V((0,1,0)); s=s-d*s.dot(d); s=s.normalized() if s.length>.05 else V((1,0,0)); u=s.cross(d).normalized()
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(Ln,depth,height),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,height*.3,depth*.3),segments=2,affect='EDGES'); uv=bm.loops.layers.uv.new('UVMap'); o1,o2=r.random(2)
    for f in bm.faces:
        n=f.normal
        for l in f.loops: c=l.vert.co; l[uv].uv=(c.x/6+o1,(c.z if abs(n.y)>.6 else c.y)/2.6+o2+(.37 if abs(n.z)>.6 else 0))
    o=K._from_bmesh('beam',bm,m,None,None,(0,0,0),(0,0,0)); M=Matrix((d,s,u)).transposed().to_4x4(); M.translation=(p+q)/2; o.matrix_world=M; o.modifiers.new('wn','WEIGHTED_NORMAL'); return o
def log(x0,x1,y,z,R,m):
    k=16; n=max(3,int((x1-x0)/1.2)); vs=[];uv=[];fs=[]; o=r.random()
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; g=R*(1+.05*noise.noise(V((x*.7,z*3,0))))
        for j in range(k+1): a=2*pi*j/k; vs.append((x,y+g*sin(a),z+g*cos(a))); uv.append((x/6+o,j/k*1.1))
    for i in range(n):
        for j in range(k): a=i*(k+1)+j; fs.append((a,a+1,a+k+2,a+k+1))
    K.new('log',vs,fs,m,None,uv)
def drift(A,B,C,D,thick,seed=0,n=(56,24),lip=.35):
    """soft snow over a quad: A front left, B front right, C back right, D back left"""
    A,B,C,D=map(V,(A,B,C,D)); nn=(B-A).cross(D-A).normalized(); nn=nn if nn.z>0 else -nn; X,Y=n; vs=[];fs=[]; lx=((B-A).length+(C-D).length)/2; ly=(D-A).length
    for j in range(Y+1):
        for i in range(X+1):
            u,v=i/X,j/Y; p=(A.lerp(B,u)).lerp(D.lerp(C,u),v); e=min(u*lx,(1-u)*lx,v*ly)/lip; k=math.sqrt(max(0,1-(1-min(1,e))**2)); g=noise.noise(p*.45+V((seed*9,0,0)))*.6+noise.noise(p*1.5+V((0,seed*5,0)))*.3; vs.append(p+nn*(thick*k*(1+g*.48)))
    for j in range(Y):
        for i in range(X): a=j*(X+1)+i; fs.append((a,a+1,a+X+2,a+X+1))
    return K.new('snow',vs,fs,snow())
def pile(x,y,z,sx,sy,h,seed=0): return drift((x-sx/2,y-sy/2,z),(x+sx/2,y-sy/2,z),(x+sx/2,y+sy/2,z),(x-sx/2,y+sy/2,z),h,seed,(16,12),min(sx,sy)*.4)
def spruce(seed,tiers=16,per=12,snowy=.82):
    q=np.random.default_rng(seed); vs=[];fs=[];mi=[]
    def branch(a,z,L,w,dz,k_):
        n=6; i0=len(vs); c,s=cos(a),sin(a)
        for i in range(n+1):
            t=i/n; ww=w*(sin(pi*min(1,t*.85+.12))**.8)*(1 if i%2 else .55)*(1-t*.55); rr=L*t; zz=z-.36*L*t**1.5+dz
            for k in(-1,0,1): vs.append((c*rr-s*k*ww,s*rr+c*k*ww,zz-abs(k)*ww*.42+(0 if k else .012)))
        for i in range(n):
            for k in(0,1): a0=i0+i*3+k; fs.append((a0,a0+3,a0+4,a0+1)); mi.append(k_)
    for t in range(tiers):
        f=t/(tiers-1); z=.10+.88*f; L=.198*(1-f)**.85+.012; m=max(5,int(per*(1-f*.55)))
        for b in range(m):
            a=2*pi*b/m+t*1.3+q.normal(0,.12); l=L*q.uniform(.78,1.12); branch(a,z,l,l*.30,0,0)
            if q.random()<snowy: branch(a,z,l*q.uniform(.80,.97),l*.235,.0085,1)
    k=len(vs)
    for i in range(8): a=2*pi*i/8; vs+=[(.014*cos(a),.014*sin(a),0),(.002*cos(a),.002*sin(a),1)]
    for i in range(8): j=(i+1)%8; fs.append((k+2*i,k+2*j,k+2*j+1,k+2*i+1)); mi.append(2)
    me=bpy.data.meshes.new('spruce'); me.from_pydata(vs,[],fs); [me.materials.append(m) for m in(K.mat('needle',(40,54,54),.8),snow(),timber('wood_dark',(118,100,98)))]; me.polygons.foreach_set('material_index',mi); return me
def forest(places,seed=50):
    trees=[spruce(seed+i) for i in range(3)]
    for x,y,z,h in places: o=K.link(bpy.data.objects.new('tree',trees[int(r.integers(3))]),loc=(x,y,z),rot=(0,0,r.uniform(0,6))); o.scale=(h,)*3
def outdoors():
    """sky card, hazy mountains, snow field"""
    n,ny=200,56; pk=[(x,r.uniform(104,141),r.uniform(16,54),r.uniform(16,28)) for x in range(-152,153,15)]+[(13,116,45,22),(-16,112,29,14)]; vs=[]
    for y in np.linspace(65,160,ny):
        for x in np.linspace(-175,175,n): q=V((x*.086,y*.075,1)); u=x+noise.noise(q)*2.3; z=max(h*math.exp(-(((u-a)/w)**2+((y-b)/w)**2)**.66) for a,b,h,w in pk); vs.append((x,y,z-5-abs(noise.noise(q))*10+noise.noise(q*3)*2.5))
    m=K.mat('mount',(226,228,238),.8,spec=.1); nt=m.node_tree; N=nt.nodes; mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.5; em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=K.lin((150,160,186)); out=N['Material Output']; nt.links.new(N['Principled BSDF'].outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])      # half haze: distance without fog
    K.new('mountains',vs,[(a,a+1,a+n+1,a+n) for j in range(ny-1) for a in range(j*n,(j+1)*n-1)],m)
    s=bpy.data.materials.new('sky'); s.use_nodes=True; nt=s.node_tree; N=nt.nodes; L=nt.links.new; em=N.new('ShaderNodeEmission'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.305; e[0].color=K.lin((254,222,194)); e[1].position=.68; e[1].color=K.lin((53,115,200)); e.new(.434).color=K.lin((139,197,244)); L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs[2],rp.inputs[0]); L(rp.outputs[0],em.inputs[0]); L(em.outputs[0],N['Material Output'].inputs[0])
    K.new('sky',[(-460,210,-115),(460,210,-115),(460,210,265),(-460,210,265)],[(0,1,2,3)],s).visible_shadow=False
    K.box('ground',(150,170,1.2),snow(),loc=(0,40,-1.0)); [K.ball('bank',(16,24,r.uniform(4,8)),snow(),loc=(x,32,-3)) for x in range(-65,66,9)]
# ---------- sets ----------
def porch():
    """a cabin porch in the snow; the floor is z=0, x -6..6, y -4..3"""
    WD=timber('wood',(228,221,217)); DK=timber('wood_dark',(118,100,98)); LG=timber('log',(150,120,108),.6); iron=K.mat('iron',(31,44,59),.35); glow=K.mat('glow',(255,214,140),.5,emit=1.5); lamp=K.mat('glow_lamp',(255,188,81),emit=4); red=K.mat('red',(204,40,38),.4,coat=.3); teal=K.mat('teal',(23,89,95),.6); cream=K.mat('cream',(255,239,204),.6)
    outdoors(); forest([(x,y,-.6,h) for x,y,h in((-8.4,6,13),(-10.5,1.5,10),(9.2,5,12),(12.4,2,9),(-13,8,15),(15,9,14),(8.2,-1.5,6.5))]+[(r.uniform(-60,60),r.uniform(16,60),-.8,r.uniform(8,18)) for _ in range(50)])
    for x in np.arange(-6.3,6.31,.6): beam((x,-4.4,-.126),(x,3.1,-.126),.585,.252,WD if int(x*5)%4 else LG,.018)
    beam((-6.6,-4.45,-.2),(6.6,-4.45,-.2),.2,.36,DK)
    for z in np.arange(.26,8.8,.5):                                                    # log wall with a window and a door left out of it
        spans=[(-7,-4.55),(-1.55,1.6),(4.2,7)] if 1.7<z<5.1 else [(-7,1.6),(4.2,7)] if z<5.6 else [(-7,7)]
        for a,b in spans: log(a,b,3.3,z,.275,LG)
    K.box('room',(3.1,.1,3.5),glow,loc=(-3.05,3.45,3.4)); K.box('sill',(3.5,.7,.16),DK,loc=(-3.05,3.0,1.68)); pile(-3.05,2.95,1.76,3.4,.62,.2,2)
    for x in(-4.6,-3.55,-2.55,-1.5): K.box('frame',(.18,.24,3.6),DK,loc=(x,3.12,3.4))
    for z in(1.7,3.4,5.1): K.box('frame',(3.3,.24,.18),DK,loc=(-3.05,3.10,z))
    for sd,x in((-1,-4.35),(1,-1.75)): K.roll('curtain',[(x,3.3,5.0),(x+sd*.05,3.28,4.0),(x+sd*.2,3.3,3.3)],.07,.24,red,lump=.012,n=30)
    for j in range(5): beam((1.86+j*.52,3.2,0),(1.86+j*.52,3.2,5.4),.2,.5,timber('door',(150,196,190)))
    for z in(1.0,4.3): K.box('hinge',(2.5,.1,.26),iron,loc=(2.9,3.05,z))
    K.cyl('knob',.13,.16,K.mat('brass',(250,172,55),.28),loc=(3.8,2.98,2.6),rot=(pi/2,0,0)); [beam((x,3.1,0),(x,3.1,5.6),.36,.3,DK) for x in(1.45,4.35)]; beam((1.3,3.1,5.6),(4.5,3.1,5.6),.36,.36,DK)
    K.roll('wreath',[(2.9+.55*cos(t),2.98,3.75+.55*sin(t)) for t in np.linspace(0,6.24,40)],.15,.17,K.mat('needle_wreath',(44,84,58),.9),lump=.10,n=120); K.ball('bow',(.2,.1,.14),red,loc=(2.9,2.80,3.2))
    for k in range(9): a=k*.7; K.ball('berry',(.055,)*3,red,loc=(2.9+.55*cos(a),2.80,3.75+.55*sin(a)))
    for x in(-6.2,6.2): beam((x,-4,0),(x,-4,7.1),.5,.5,DK); K.box('lantern',(.36,.36,.54),lamp,loc=(x*.93,-3.9,4.6)); [K.box('hood',(.56,.56,.12),iron,loc=(x*.93,-3.9,z)) for z in(4.93,4.27)]
    beam((-7,-4.1,7.1),(7,-4.1,7.1),.5,.5,DK); [beam((x,-4.6,7.45),(x,4.2,8.9),.2,.26,DK) for x in np.arange(-6.6,6.7,1.1)]; drift((-7.6,-5.0,7.5),(7.6,-5.0,7.5),(7.6,4.4,9.2),(-7.6,4.4,9.2),.8,8,(80,30),.55)
    w=[(x,-4.35,6.75-.45*abs(sin(x*.62))) for x in np.linspace(-6.2,6.2,60)]; K.roll('wire',w,.025,.025,iron,n=120,k=6); [K.ball('bulb',(.085,.085,.115),lamp,loc=(p[0],p[1],p[2]-.12)) for p in w[1::3]]
    for sd in(-1,1):                                                                  # rails, firewood, bench, crate, sled: the lived-in layer
        for y in(-3.9,-1.6,.8,3.0): beam((sd*6.3,y,0),(sd*6.3,y,2.1),.2,.2,DK); pile(sd*6.3,y,2.1,.36,.36,.15,int(y+9))
        for z in(1.0,1.9): beam((sd*6.3,-3.9,z),(sd*6.3,3.0,z),.12,.18,LG)
    beam((-5.6,2.35,.95),(-.9,2.35,.95),.85,.16,WD); [beam((x,2.35,0),(x,2.35,.9),.7,.2,DK) for x in(-5.2,-1.3)]; K.box('cushion',(1.5,.75,.26),teal,loc=(-4.6,2.3,1.16),bev=.12); K.box('cushion',(.95,.3,.9),cream,loc=(-2.0,2.45,1.5),rot=(-.25,0,.1),bev=.13)
    for j in range(4):
        for i in range(5-j): K.cyl('firewood',.2,1.1,LG,loc=(4.75+i*.41+j*.2,2.4,.2+j*.35),rot=(pi/2,0,0),bev=.03,seg=14)
    pile(5.6,2.4,1.42,1.2,.9,.16,5); K.box('crate',(1.0,1.0,.9),LG,loc=(-5.3,-2.6,.45),rot=(0,0,.2)); [K.box('slat',(1.08,1.08,.2),WD,loc=(-5.3,-2.6,z),rot=(0,0,.2)) for z in(.16,.46,.76)]; K.ball('mug',(.2,.2,.24),red,loc=(-5.3,-2.6,1.12))
    [K.ball('drift',(r.uniform(.8,2.0),r.uniform(.7,1.5),r.uniform(.3,.7)),snow(),loc=(sd*r.uniform(6.9,10),r.uniform(-9,4),-.45)) for sd in(-1,1) for _ in range(16)]
    [K.ball('drift',(r.uniform(.6,1.3),r.uniform(.5,.9),r.uniform(.25,.5)),snow(),loc=(x+r.uniform(-.2,.2),r.uniform(-5.5,-5.0),-.42)) for x in np.arange(-6.5,6.6,.75)]
SETS={'porch':porch}
# ---------- props ----------
def cookie():
    """flat disc with a bite out of it; its face looks along local +Z"""
    e=K.empty('PROP_cookie'); R,B=.46,.25; c=V((.30,.38)); ring=[]
    for a in np.linspace(0,2*pi,90,endpoint=False):
        p=V((R*cos(a),R*sin(a)))*(1+.02*sin(a*7)); d=p-c
        if d.length<B: k=.012*sin(a*40); p=c+(-c.normalized()).lerp(d.normalized(),.55).normalized()*(B+k)
        ring.append(p)
    n=len(ring); vs=[(p.x*s,p.y*s,z) for z,s in((-.06,.94),(-.03,1),(.03,1),(.06,.94)) for p in ring]+[(-.05,-.06,-.06),(-.05,-.06,.075)]; fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]+[((i+1)%n,i,4*n) for i in range(n)]+[(3*n+i,3*n+(i+1)%n,4*n+1) for i in range(n)]
    K.new('cookie',vs,fs,K.selflit(K.mat('cookie',(222,158,84),.85,spec=.2),.08),e); chip=K.mat('cookie_chip',(78,42,28),.45)
    for x,y in((-.24,.14),(-.02,-.02),(-.28,-.16),(.02,-.30),(.24,-.12),(-.06,.28),(-.14,-.04)): K.ball('chip',(.055,.05,.035),chip,e,(x,y,.07))
    return e
PROPS={'cookie':cookie}
# ---------- light and lens ----------
def area(name,p,t,e,size,colour,shadow=True):
    d=bpy.data.lights.new(name,'AREA'); d.energy=e; d.size=size; d.color=colour; d.use_shadow=shadow; return K.link(bpy.data.objects.new(name,d),loc=p,rot=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler())
def studio(width,height):
    """low warm sun, cool sky, and three soft lamps that follow nobody: key, shadowless fill, warm rim"""
    sc=bpy.context.scene; R=sc.render; ids=[i.identifier for i in R.bl_rna.properties['engine'].enum_items]; R.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in ids or bpy.app.version>=(5,0,0) else 'BLENDER_EEVEE_NEXT'; R.resolution_x=width; R.resolution_y=height; R.fps=30; R.image_settings.file_format='PNG'; R.image_settings.color_mode='RGB'; R.use_persistent_data=True
    e=sc.eevee; e.shadow_pool_size='1024'; e.shadow_ray_count=1; e.shadow_step_count=5; e.use_raytracing=True; e.ray_tracing_options.resolution_scale='4'; e.use_fast_gi=True; sc.view_settings.view_transform='Khronos PBR Neutral'
    w=sc.world=bpy.data.worlds.new('sky light'); w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.44,.574,.91,1); bg.inputs[1].default_value=.52
    d=bpy.data.lights.new('sun','SUN'); d.energy=4.3; d.color=(1,.83,.688); d.angle=.087; K.link(bpy.data.objects.new('sun',d),rot=V((.72,.48,-.618)).to_track_quat('-Z','Y').to_euler())
    area('key',(-4,-5,6.4),(0,0,2.7),400,5.2,(1,.74,.55)); area('fill',(2,-5,4.6),(0,0,3.2),200,4.8,(.67,.82,1),False); area('rim',(1,2.15,6.3),(0,0,3.4),380,3,(1,.68,.33),False)
    cd=bpy.data.cameras.new('camera'); cam=K.link(bpy.data.objects.new('camera',cd)); sc.camera=cam; cam.rotation_mode='QUATERNION'; cd.clip_start=.05; cd.clip_end=550; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=True; return cam
# ---------- 'Three Bells' harbor (own file) ----------
import harborset
SETS['harbor']=harborset.harbor; PROPS.update(harborset.PROPS)
