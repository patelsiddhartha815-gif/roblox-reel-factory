"""Block body (Roblox R6 sizes): torso 2x1x2, limbs 1x1x2, hip at z=2. Pure maths, so hands and feet can be solved without asking Blender."""
import math
from mathutils import Vector as V, Euler, Quaternion
import kit as K
rad=math.radians
def E(x,y,z): return Euler((rad(x),rad(y),rad(z))).to_quaternion()
SHOULDER={'R':V((-1.5,0,1.55)),'L':V((1.5,0,1.55))}; HIP={'R':V((-.5,0,0)),'L':V((.5,0,0))}
HAND=-1.60                          # far end of the hand block, measured down the arm from the shoulder
HEEL,TOE,LEG=.56,-.56,2.0           # sole corners and leg length, measured from the hip joint
class Body:
    """the empties a character hangs on"""
    def __init__(s,name,head_z,scale=1.0):
        import bpy
        s.name=name; s.scale=scale; s.col=bpy.data.collections.new('CHAR_'+name); bpy.context.scene.collection.children.link(s.col); s.j={}
        for n,p,loc in(('root',None,(0,0,0)),('torso','root',(0,0,2)),('head','torso',(0,0,2+head_z)),('R','torso',SHOULDER['R']),('L','torso',SHOULDER['L']),('LR','torso',HIP['R']),('LL','torso',HIP['L'])):
            e=K.empty(f'{name}_{n}',s.j.get(p),loc,s.col); e.rotation_mode='QUATERNION'; s.j[n]=e
        s.j['root'].scale=(scale,)*3
class Pose:
    """one frame of one character"""
    def __init__(s,body): s.b=body; s.loc=V((0,0,0)); s.yaw=0; s.lift={'R':0,'L':0}; s.q={k:Quaternion() for k in('root','torso','head','R','L','LR','LL')}
    def stand(s,x,y,yaw,lean=0,roll=0):
        s.loc=V((x,y,0)); s.yaw=yaw; s.q['root']=E(0,0,yaw); s.q['torso']=E(lean,roll,0); s.q['LR']=s.q['LL']=s.q['torso'].inverted()      # legs stay straight while the body leans
    def world(s,p):
        """point given in torso space -> world"""
        return s.loc+s.q['root']@((V((0,0,2))+s.q['torso']@V(p))*s.b.scale)
    def hand(s,side,z=HAND): return s.world(SHOULDER[side]+s.q[side]@V((0,0,z)))
    def hand_turn(s,side): return s.q['root']@s.q['torso']@s.q[side]
    def aim(s,side,target,twist=0):
        """point the stiff arm at a world position"""
        d=(s.q['root']@s.q['torso']).inverted()@((V(target)-s.world(SHOULDER[side]))/s.b.scale); s.q[side]=V((0,0,-1)).rotation_difference(d.normalized())@Quaternion((0,0,1),rad(twist))
    def walk(s,x,y,yaw,travel,total,swing=19,lean=3):
        """`travel` studs into a walk of `total` studs from (x,y). Each sole rolls heel to toe over a fixed spot, so planted feet
        do not slide, and the walk ends with both feet flat under the hips. Ease `travel` yourself to start and stop softly."""
        A=rad(swing); k=s.b.scale
        def ahead(t):      # how far the hip has moved past the middle of the planted foot when the leg is at angle t (+ = leg in front)
            c=HEEL if t>0 else TOE; return -(LEG*math.sin(t)-c*math.cos(t))-c      # rolls on the heel corner, then on the toe corner
        def high(t): c=HEEL if t>0 else TOE; return LEG*math.cos(t)+c*math.sin(t)
        step=(ahead(-A)-ahead(A)); left=(total-travel)/k/step; u=.5+math.ceil(total/k/step)-left; n=int(u+1e-9); want=ahead(A)+(u-n)*step; lo,hi=-A,A
        for _ in range(40):
            m=(lo+hi)/2
            if ahead(m)<want: hi=m
            else: lo=m
        t=(lo+hi)/2; stand,sw=(('R','L') if n%2==0 else ('L','R')); s.stand(x,y,yaw,lean); f=s.q['root']@V((0,-1,0)); s.loc=V((x,y,0))+f*travel; s.loc.z=(high(t)-2)*k
        s.q['L'+stand]=s.q['torso'].inverted()@E(-math.degrees(t),0,0); s.q['L'+sw]=s.q['torso'].inverted()@E(math.degrees(t),0,0); s.lift[sw]=.20*math.sin(math.pi*(u-n))*min(1,left/.3); left<1e-6 and s.stand(s.loc.x,s.loc.y,yaw,lean*0); s.q['R']=E(math.degrees(t)*(1 if stand=='R' else -1)*1.2,3,0); s.q['L']=E(math.degrees(t)*(-1 if stand=='R' else 1)*1.2,-3,0)
    def key(s,f):
        for k,q in s.q.items(): e=s.b.j[k]; e.rotation_quaternion=q; e.keyframe_insert('rotation_quaternion',frame=f)
        s.b.j['root'].location=s.loc; s.b.j['root'].keyframe_insert('location',frame=f)
        for k in('R','L'): e=s.b.j['L'+k]; e.location=HIP[k]+V((0,0,s.lift[k])); e.keyframe_insert('location',frame=f)
