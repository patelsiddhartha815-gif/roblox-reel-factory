"""Mesh and material helpers for Blender. 1 unit = 1 stud. Characters face -Y, the camera stands on the -Y side."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ASSETS=os.path.join(ROOT,'assets'); WORK=os.path.join(ROOT,'work')

# ---------- materials ----------
def lin(c):
    """0-255 sRGB -> linear RGBA"""
    return tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)+(1,)
def image(path,data=False,sequence=False):
    i=bpy.data.images.load(path,check_existing=not sequence)
    if data: i.colorspace_settings.name='Non-Color'
    if sequence: i.source='SEQUENCE'
    return i
def mat(name,col=(200,200,200),rough=.6,spec=.35,emit=0,coat=0,sheen=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    return m
def selflit(m,strength=.10):
    """A little self light. Skin and cloth stay clean in shadow, the way Roblox's flat ambient light does it."""
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; bc=b.inputs['Base Color']; e=b.inputs['Emission Color']
    if bc.links: nt.links.new(bc.links[0].from_socket,e)
    else: e.default_value=bc.default_value
    b.inputs['Emission Strength'].default_value=strength; return m

# ---------- meshes ----------
def link(o,parent=None,col=None,loc=(0,0,0),rot=(0,0,0)):
    (col or bpy.context.scene.collection).objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def new(name,verts,faces,m,parent=None,uvs=None,smooth=True,col=None,loc=(0,0,0),rot=(0,0,0)):
    """object from raw vertices and faces; uvs is one (u,v) per vertex"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],[tuple(f) for f in faces]); me.validate(clean_customdata=False); me.update()
    if uvs is not None:
        l=me.uv_layers.new(name='UVMap'); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uvs,float)[vi].ravel())
    if m: me.materials.append(m)
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return link(bpy.data.objects.new(name,me),parent,col,loc,rot)
def _from_bmesh(name,bm,m,parent,col,loc,rot):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return link(bpy.data.objects.new(name,me),parent,col,loc,rot)
def box(name,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),bev=.05,seg=3,col=None):
    """Bevelled box. Bevel everything: the lit edge is half of what makes it look good."""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.47),segments=seg,profile=.5,affect='EDGES')
    o=_from_bmesh(name,bm,m,parent,col,loc,rot); o.modifiers.new('wn','WEIGHTED_NORMAL').keep_sharp=True; return o
def cyl(name,r,h,m,parent=None,loc=(0,0,0),rot=(0,0,0),bev=.015,seg=32,col=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=h); bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>1],offset=min(bev,h*.35),segments=2,affect='EDGES')
    return _from_bmesh(name,bm,m,parent,col,loc,rot)
def ball(name,size,m,parent=None,loc=(0,0,0),rot=(0,0,0),col=None):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=1); o=_from_bmesh(name,bm,m,parent,col,loc,rot); o.scale=size; return o
def outline(w,d,r,k=5):
    """rounded rectangle, from the back centre (+Y) round to the front centre (-Y) at half way"""
    pts=[(0,d/2)]; cs=((-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270),(w/2-r,d/2-r,0))
    for i,(cx,cy,a0) in enumerate(cs):
        for j in range(k+1): a=math.radians(a0+90*j/k); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
        if i==0: pts+=[(-w/2,d/2-r-(d-2*r)*t) for t in(.33,.67)]
        if i==1: pts+=[(-w/2+r+(w-2*r)*t,-d/2) for t in(.17,.33,.5,.67,.83)]
        if i==2: pts+=[(w/2,-d/2+r+(d-2*r)*t) for t in(.33,.67)]
    return np.array(pts+[(0,d/2)])
def garment(name,w,d,z0,z1,m,parent,r=.07,bev=.05,wrinkle=.006,n=18,col=None):
    """Closed cloth block from z1 (top) to z0. u runs once round the body (0 back, .5 front), v up. Paint textures for that strip."""
    p=outline(w,d,r); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; s/=s[-1]; M=len(p); V=[];UV=[];F=[]
    rows=[(z1-bev+bev*math.cos(math.radians(a)),bev*(1-math.sin(math.radians(a)))) for a in(0,25,50,75)]+[(z,0) for z in np.linspace(z1-bev,z0,n)]
    for z,ins in rows:
        v=(z1-z)/(z1-z0); sx=(w/2-ins)/(w/2); sy=(d/2-ins)/(d/2)
        for (x,y),u in zip(p,s):
            q=Vector((x*sx,y*sy,z)); nn=Vector((x/w,y/d,0)).normalized(); g=noise.noise(Vector((x*1.3,y*1.3,z*2.6)))+.5*noise.noise(Vector((x*3,y*3,z*6))); V.append(q+nn*g*wrinkle*min(1,v*6+.2)); UV.append((u,1-v))
    R=len(rows)
    for i in range(R-1):
        for j in range(M-1): a=i*M+j; F.append((a,a+M,a+M+1,a+1))
    c=len(V); V.append(Vector((0,0,z1))); UV.append((.5,.99)); F+=[(j,j+1,c) for j in range(M-1)]
    c=len(V); V.append(Vector((0,0,z0))); UV.append((.5,.01)); b=(R-1)*M; F+=[(b+j+1,b+j,c) for j in range(M-1)]
    return new(name,V,F,m,parent,UV,col=col)
def roll(name,path,out,up,m,parent=None,col=None,lump=0,k=16,n=80,uv=(6,1)):
    """soft roll along a path (scarf, fleece collar, headband, wire): `out` and `up` are its half thicknesses"""
    P=[Vector(p) for p in path]; L=np.r_[0,np.cumsum([(b-a).length for a,b in zip(P,P[1:])])]; L/=L[-1]; A=np.array([tuple(p) for p in P]); Q=[Vector([np.interp(t,L,A[:,i]) for i in range(3)]) for t in np.linspace(0,1,n)]
    for _ in range(6): Q=[Q[0]]+[(Q[i-1]+Q[i]*2+Q[i+1])/4 for i in range(1,n-1)]+[Q[-1]]
    vs=[];uvs=[];fs=[]
    for i,p in enumerate(Q):
        t=(Q[min(i+1,n-1)]-Q[max(i-1,0)]).normalized(); o=Vector((p.x,p.y,0)); o=o if o.length>1e-4 else Vector((0,-1,0)); o=o-t*o.dot(t); o=(o if o.length>1e-4 else t.orthogonal()).normalized(); w=o.cross(t).normalized(); e=min(i,n-1-i)/(n*.06); g=min(1,.25+.75*math.sqrt(min(1,e))) if e<1 else 1
        for j in range(k+1):
            a=2*math.pi*j/k; q=p+o*math.cos(a)*out*g+w*math.sin(a)*up*g
            if lump: q=q+(o*math.cos(a)+w*math.sin(a))*lump*(noise.noise(q*5.5)+.6*noise.noise(q*11))
            vs.append(q); uvs.append((j/k*uv[1],i/(n-1)*uv[0]))
    for i in range(n-1):
        for j in range(k): a=i*(k+1)+j; fs.append((a,a+1,a+k+2,a+k+1))
    fs+=[tuple(range(k))[::-1],tuple((n-1)*(k+1)+j for j in range(k))]; return new(name,vs,fs,m,parent,uvs,col=col)
def empty(name,parent=None,loc=(0,0,0),col=None):
    e=link(bpy.data.objects.new(name,None),parent,col,loc); e.empty_display_size=.2; return e

# ---------- animation ----------
def fcurves(action):
    """Blender 4.4+ keeps curves in layers; Action.fcurves is gone in 5.x"""
    if hasattr(action,'layers') and len(action.layers):
        for l in action.layers:
            for s in l.strips:
                for bag in s.channelbags: yield from bag.fcurves
    elif hasattr(action,'fcurves'): yield from action.fcurves
def hold_keys():
    """Every frame has its own key, so nothing may be interpolated in between."""
    for ac in bpy.data.actions:
        for fc in fcurves(ac):
            for k in fc.keyframe_points: k.interpolation='CONSTANT'
