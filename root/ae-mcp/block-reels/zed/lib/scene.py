"""Runs inside Blender:  blender -b --factory-startup -P lib/scene.py -- <set>
Builds one set, the cast and props, then plays every shot of story.py that uses it, frame by frame, and saves work/<set>.blend."""
import bpy,sys,os,json,math; sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on(); HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
from mathutils import Vector as V,Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit as K,rig,cast,world,act,story
setname=sys.argv[-1]; WANT=set(map(int,os.environ['ONLY'].split(','))) if os.environ.get('ONLY') else None; cuts=json.load(open(ROOT+'/work/cuts.json',encoding='utf-8')); mine=[c for c in cuts if c['set']==setname]
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
class Shot:
    def __init__(s,cut,f): s.f=f; s.cut=cut; s.i=cut['i']; s.j=f-cut['a']-1; n=cut['b']-cut['a']; s.t=s.j/max(1,n-1); s.sec=s.j/30; s.length=n/30; s.poses={}; s.used=set(); s.shot=None; s.tints={}; s.sizes={}; s.heads={}; s.shapes={}; s.glows={}; s.key=WANT is None or f in WANT
    ease=staticmethod(ease)
    def w(s,word,nth=1):
        """second at which a word of this shot starts"""
        q=[x[1] for x in s.cut['words'] if ''.join(ch for ch in x[0].lower() if ch.isalnum())==word]; assert len(q)>=nth,(s.i,word,s.cut['words']); return q[nth-1]
    def green(s,name,face,R=None,L=None): s.tints[name]=(face,face if R is None else R,face if L is None else L)
    def ramp(s,a,b): return ease((s.sec-a)/(b-a))
    def pop(s,a,b): x=max(0,min(1,(s.sec-a)/(b-a))); return 1+2.34*(x-1)**3+1.34*(x-1)**2
    def arc(s,a,b): return math.sin(math.pi*max(0,min(1,(s.sec-a)/(b-a))))
    def sway(s,speed=3): return math.sin(s.f/30*speed)
    def _pose(s,name): bodies[name].scale=base[name]*s.sizes.get(name,1); p=s.poses.get(name) or rig.Pose(bodies[name]); s.poses[name]=p; return p
    def _rest(s,name,p,head,face,blink): p.q['head']=rig.E(*head); g=s.tints.setdefault(name,(0,0,0)) if story.CAST[name].get('turn') else None; n_,o_=face if isinstance(face,tuple) else (face,{}); face=(n_,{**o_,'gr':g[0]}) if g else face; act.note(name,s.f,s.i,face,blink); return p
    def act(s,name,at=(0,0),yaw=0,head=(0,0,0),face='plain',R=(-3,3,0),L=(-3,-3,0),lean=0,roll=0,up=0,blink=True):
        """up lifts the whole body: use a small hop to turn or shift, never twist planted feet"""
        p=s._pose(name); p.stand(at[0],at[1],yaw,lean,roll); p.loc.z=up; p.q['R']=rig.E(*R); p.q['L']=rig.E(*L); return s._rest(name,p,head,face,blink)
    def walk(s,name,start,yaw,distance,done,head=(0,0,0),face='plain',blink=True):
        p=s._pose(name); p.walk(start[0],start[1],yaw,distance*max(0,min(1,done)),distance); return s._rest(name,p,head,face,blink)
    def hold(s,name,side,prop,turn=(0,0,0),gap=.07):
        """stick a flat prop to the end of the hand block, its face pointing along the arm"""
        p=s.poses[name]; s.used.add(prop); o=props[prop]; o.location=p.hand(side,rig.HAND-gap/p.b.scale); o.rotation_quaternion=p.hand_turn(side)@rig.E(180,0,0)@rig.E(*turn)
    def place(s,prop,at,rot=(0,0,0),size=1):
        s.used.add(prop); props[prop].location=at; props[prop].rotation_quaternion=rig.E(*rot); props[prop].scale=size if isinstance(size,tuple) else (size,)*3
    def size(s,name,k):
        """{BRAND}: call BEFORE act: this character is k times its CAST size on this frame"""
        s.sizes[name]=k; bodies[name].scale=base[name]*k
    def shape(s,name,x=1,y=1,z=1):
        """{BRAND} 1 Jan: squash the whole body in its own axes; y=.05 = flat as paper"""
        s.shapes[name]=(x,y,z)
    def glow(s,name,k):
        """{BRAND} 1 Jan: the whole person shines, 0..1.3 (CAST needs turn = the light's colour); brings its own lamp and halo"""
        s.glows[name]=k; s.tints[name]=(min(1,.85*k),)*3
    def handw(s,name,side,z=None):
        """end of the hand in the world, also when the body is squashed"""
        p=s.poses[name]; h=p.hand(side,rig.HAND if z is None else z); a=s.shapes.get(name)
        if a: d=p.q['root'].inverted()@(h-p.loc); h=p.loc+p.q['root']@V((d.x*a[0],d.y*a[1],d.z*a[2]))
        return h
    def off(s,name,x,y,z):
        """{BRAND}: the head leaves the body: offset in torso space (studs)"""
        s.heads[name]=V((x,y,z))
    def fly(s,name,pos,yaw=0,head=(0,0,0),face='plain',blink=True):
        """{BRAND}: only the head, its centre at pos; the body waits far under the floor"""
        p=s._pose(name); p.stand(0,0,yaw); p.loc.z=-60; s.heads[name]=(p.q['root'].inverted()@(V(pos)-p.loc))/p.b.scale-V((0,0,4+cast.HC+.05)); return s._rest(name,p,head,face,blink)
    def line(s,prop,a,b,r=1):
        """a string (a stick 1 long) from a to b"""
        a,b=V(a),V(b); d=b-a; o=props[prop]; s.used.add(prop); o.location=a; o.rotation_quaternion=V((0,0,1)).rotation_difference(d.normalized()); o.scale=(r,r,d.length)
    def sit(s,name): p=s.poses[name]; p.q['LR']=rig.E(-86,0,0); p.q['LL']=rig.E(-86,0,0)
    def neck(s,name): p=s.poses[name]; return p.world((0,0,2.1))
    def chin(s,name): p=s.poses[name]; return p.world(V((0,0,2+cast.HC-.55))+s.heads.get(name,V((0,0,0))))
    def reach(s,name,side,target): s.poses[name].aim(side,target)
    def camera(s,pos,target,lens=45,push=.1,roll=0,focus=None,blur=1.0,shake=0):
        """eye-level portrait camera; push moves that share of the way to the target during the shot"""
        p,t=V(pos),V(target); p=p.lerp(t,ease(s.t)*push)
        if focus in s.poses: q=s.poses[focus]; f=q.world(V((0,0,2+cast.HC))+s.heads.get(focus,V((0,0,0))))+q.q['root']@q.q['torso']@q.q['head']@V((0,-cast.HB*q.b.scale,0))
        else: f=V(focus or t)
        if shake: t=t+V((0,0,.055*shake*math.sin(s.j*1.9)))
        cd=cam.data; cam.location=p; cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll)); cd.lens=lens; cd.dof.focus_distance=(f-p).length; cd.dof.aperture_fstop=blur; s.shot=True
        if s.key:
         for o,k in((cam,'location'),(cam,'rotation_quaternion'),(cd,'lens'),(cd.dof,'focus_distance'),(cd.dof,'aperture_fstop')): o.keyframe_insert(k,frame=s.f)
    def close(s):
        assert s.shot,f'shot {s.i} never called s.camera()'
        if not s.key: return
        for n,g in s.tints.items():
            b=bodies[n]; a,c=b.tint
            for q,m in b.skins.items():
                v=g[('face','R','L').index(q)]; col=K.lin(tuple(x+(y-x)*v for x,y in zip(a,c))); z=m.node_tree.nodes['Principled BSDF']
                for i in('Base Color','Emission Color'): z.inputs[i].default_value=col; z.inputs[i].keyframe_insert('default_value',frame=s.f)
        for n,b in bodies.items():
            e=b.j['root']; q_=b.scale if n in s.poses else base[n]; a_=s.shapes.get(n,(1,1,1)); e.scale=(q_*a_[0],q_*a_[1],q_*a_[2]); e.keyframe_insert('scale',frame=s.f); e=b.j['head']; e.location=HEAD0+s.heads.get(n,V((0,0,0))); e.keyframe_insert('location',frame=s.f)
            if n in s.poses: s.poses[n].key(s.f)
            else: b.j['root'].location=(0,0,-150); b.j['root'].keyframe_insert('location',frame=s.f)
        for n,(ms,lp,hl) in GL.items():
            k=s.glows.get(n,0) if n in s.poses else 0
            for m,b0 in ms: i=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; i.default_value=b0+k*(.55 if m.name.startswith('head_') else .55 if m.name.startswith('skin') else (.30 if 'Gramps' in m.name else .8) if m.name.startswith('hair') else 1.05); i.keyframe_insert('default_value',frame=s.f)
            lp.data.energy=1500*k; lp.data.keyframe_insert('energy',frame=s.f); c=s.poses[n].world((0,0,1.9)) if n in s.poses else V((0,0,-150)); lp.location=c; lp.keyframe_insert('location',frame=s.f)
            d=(c-cam.location).normalized(); hl.location=c+d*1.7 if k>.02 else V((0,0,-150)); hl.rotation_mode='QUATERNION'; hl.rotation_quaternion=d.to_track_quat('-Z','Y'); hl.scale=(.01+min(1.2,k)*b0_(n)*5.2,)*3
            for q in('location','rotation_quaternion','scale'): hl.keyframe_insert(q,frame=s.f)
        for n,o in props.items():
            if n not in s.used: o.location=(0,0,-150)
            o.keyframe_insert('location',frame=s.f); o.keyframe_insert('rotation_quaternion',frame=s.f); o.keyframe_insert('scale',frame=s.f)
cam=world.studio(story.WIDTH,story.HEIGHT); world.SETS[setname](); bodies={n:cast.actor(n,c) for n,c in story.CAST.items()}; props={n:fn() for n,fn in world.PROPS.items()}
for o in props.values(): o.rotation_mode='QUATERNION'
base={n:b.scale for n,b in bodies.items()}; HEAD0=V((0,0,2+cast.HC+.05))
world.worn()
if setname.endswith('_dark'):      # {BRAND}: clothes and skin may not shine by themselves at night
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith(('cloth_','skin','hair_','head_','boot')): b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Emission Strength'].default_value*=.6 if m.name.startswith('head_') else .3
b0_=lambda n:base[n]
def halo(n,col):
    m=bpy.data.materials.new('glow_halo_'+n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; N.remove(N['Principled BSDF']); tc=N.new('ShaderNodeTexCoord'); gr=N.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.7; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.72; em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=K.lin(col); em.inputs[1].default_value=1.5; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader')
    L(tc.outputs['Object'],gr.inputs[0]); L(gr.outputs['Fac'],pw.inputs[0]); L(pw.outputs[0],mu.inputs[0]); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],N['Material Output'].inputs[0]); m.surface_render_method='BLENDED'; o=K.new('halo_'+n,[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],m); o.visible_shadow=False; return o
GL={}
for n,c in story.CAST.items():
    if c.get('glow'):
        col=c.get('turn',(255,214,120)); d=bpy.data.lights.new('lamp_'+n,'POINT'); d.energy=0; d.color=K.lin(col)[:3]; d.use_shadow=False; d.shadow_soft_size=.6; GL[n]=([(m,m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value) for m in bpy.data.materials if m.use_nodes and m.name.split('_')[0] in('head','skin','cloth','hair','boot') and n in m.name.split('_') and m.node_tree.nodes.get('Principled BSDF')],K.link(bpy.data.objects.new('lamp_'+n,d)),halo(n,col))
for c in mine:
    for f in range(c['a']+1,c['b']+1): s=Shot(c,f); story.LINES[c['i']-1]['shot'](s); s.close()
    print('  shot',c['i'],'posed',flush=True)
act.finish({n:b.head for n,b in bodies.items()},setname,cuts); K.hold_keys()
sc=bpy.context.scene; sc.frame_start=mine[0]['a']+1; sc.frame_end=mine[-1]['b']; sc.frame_set(sc.frame_start); bpy.ops.file.make_paths_absolute(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/work/{setname}.blend'); print('  saved',setname,len(bpy.data.objects),'objects')
