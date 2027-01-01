"""Runs inside Blender:  blender -b --factory-startup -P lib/scene.py -- <set>
Builds one set, the cast and props, then plays every shot of story.py that uses it, frame by frame, and saves work/<set>.blend."""
import bpy,sys,os,json,math; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
from mathutils import Vector as V,Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit as K,rig,cast,world,act,story
setname=sys.argv[-1]; cuts=json.load(open(ROOT+'/work/cuts.json',encoding='utf-8')); mine=[c for c in cuts if c['set']==setname]
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
class Shot:
    def __init__(s,cut,f): s.f=f; s.cut=cut; s.i=cut['i']; s.j=f-cut['a']-1; n=cut['b']-cut['a']; s.t=s.j/max(1,n-1); s.sec=s.j/30; s.length=n/30; s.poses={}; s.used=set(); s.shot=None
    ease=staticmethod(ease)
    def ramp(s,a,b): return ease((s.sec-a)/(b-a))
    def pop(s,a,b): x=max(0,min(1,(s.sec-a)/(b-a))); return 1+2.34*(x-1)**3+1.34*(x-1)**2
    def arc(s,a,b): return math.sin(math.pi*max(0,min(1,(s.sec-a)/(b-a))))
    def sway(s,speed=3): return math.sin(s.f/30*speed)
    def _pose(s,name): p=s.poses.get(name) or rig.Pose(bodies[name]); s.poses[name]=p; return p
    def _rest(s,name,p,head,face,blink): p.q['head']=rig.E(*head); act.note(name,s.f,s.i,face,blink); return p
    def act(s,name,at=(0,0),yaw=0,head=(0,0,0),face='plain',R=(-3,3,0),L=(-3,-3,0),lean=0,roll=0,up=0,blink=True):
        """up lifts the whole body: use a small hop to turn or shift, never twist planted feet"""
        p=s._pose(name); p.stand(at[0],at[1],yaw,lean,roll); p.loc.z=up; p.q['R']=rig.E(*R); p.q['L']=rig.E(*L); return s._rest(name,p,head,face,blink)
    def walk(s,name,start,yaw,distance,done,head=(0,0,0),face='plain',blink=True):
        p=s._pose(name); p.walk(start[0],start[1],yaw,distance*max(0,min(1,done)),distance); return s._rest(name,p,head,face,blink)
    def hold(s,name,side,prop,turn=(0,0,0),gap=.07):
        """stick a flat prop to the end of the hand block, its face pointing along the arm"""
        p=s.poses[name]; s.used.add(prop); o=props[prop]; o.location=p.hand(side,rig.HAND-gap/p.b.scale); o.rotation_quaternion=p.hand_turn(side)@rig.E(180,0,0)@rig.E(*turn)
    def place(s,prop,at,rot=(0,0,0),size=1.0): s.used.add(prop); props[prop].location=at; props[prop].rotation_quaternion=rig.E(*rot); props[prop].scale=(size,)*3
    def reach(s,name,side,target): s.poses[name].aim(side,target)
    def camera(s,pos,target,lens=45,push=.1,roll=0,focus=None,blur=1.0,shake=0):
        """eye-level portrait camera; push moves that share of the way to the target during the shot"""
        p,t=V(pos),V(target); p=p.lerp(t,ease(s.t)*push)
        if focus in s.poses: q=s.poses[focus]; f=q.world((0,0,2+cast.HC))+q.q['root']@q.q['torso']@q.q['head']@V((0,-cast.HB*q.b.scale,0))
        else: f=V(focus or t)
        if shake: t=t+V((0,0,.055*shake*math.sin(s.j*1.9)))
        cd=cam.data; cam.location=p; cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll)); cd.lens=lens; cd.dof.focus_distance=(f-p).length; cd.dof.aperture_fstop=blur; s.shot=True
        for o,k in((cam,'location'),(cam,'rotation_quaternion'),(cd,'lens'),(cd.dof,'focus_distance'),(cd.dof,'aperture_fstop')): o.keyframe_insert(k,frame=s.f)
    def close(s):
        assert s.shot,f'shot {s.i} never called s.camera()'
        for n,b in bodies.items():
            if n in s.poses: s.poses[n].key(s.f)
            else: b.j['root'].location=(0,0,-150); b.j['root'].keyframe_insert('location',frame=s.f)
        for n,o in props.items():
            if n not in s.used: o.location=(0,0,-150)
            o.keyframe_insert('location',frame=s.f); o.keyframe_insert('rotation_quaternion',frame=s.f); o.keyframe_insert('scale',frame=s.f)
cam=world.studio(story.WIDTH,story.HEIGHT); world.SETS[setname](); bodies={n:cast.actor(n,c) for n,c in story.CAST.items()}; props={n:fn() for n,fn in world.PROPS.items()}
for o in props.values(): o.rotation_mode='QUATERNION'
world.worn()
for c in mine:
    for f in range(c['a']+1,c['b']+1): s=Shot(c,f); story.LINES[c['i']-1]['shot'](s); s.close()
    print('  shot',c['i'],'posed',flush=True)
act.finish({n:b.head for n,b in bodies.items()},setname,cuts); K.hold_keys()
sc=bpy.context.scene; sc.frame_start=mine[0]['a']+1; sc.frame_end=mine[-1]['b']; sc.frame_set(sc.frame_start); bpy.ops.file.make_paths_absolute(); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/work/{setname}.blend'); print('  saved',setname,len(bpy.data.objects),'objects')
