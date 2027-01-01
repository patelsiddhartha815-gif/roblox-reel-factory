"""{BRAND} 31 Dec: small helpers for shots (needs Blender only when called)"""
import math
sn=math.sin
def facep(s,n,x,z,out=.05):
    """a point on the face of n: x sideways, z height from the head centre (studs)"""
    from mathutils import Vector as V
    p=s.poses[n]; return p.world(V((0,0,2.61))+s.heads.get(n,V((0,0,0)))+p.q['head']@V((x,-.61-out,z)))
def tears(s,n,k=0,rate=.8,t0=0,size=1.5):
    """two running tears a side, props d<k>..d<k+3>"""
    for i in range(4):
        sd=(-1,1)[i%2]; t=(s.sec*rate+(i//2)/2+.22*(sd>0))%1
        if s.sec>=t0: s.place(f'd{k+i}',facep(s,n,sd*(.36+.05*t),-.17-.36*t,.03),(0,0,0),size*min(1,t*5+.1))
def notes(s,x,y,z,n=3,k=1.3,dx=1.3,dz=1.7,t0=0,sp=.55):
    for i in range(n):
        t=((s.sec-t0)*sp+i/n)%1
        if s.sec>=t0+i*.12: s.place(f'n{i+1}',(x+dx*t+.25*sn(t*7+i),y,z+dz*t),(0,14*sn(s.sec*4+i),0),k*min(1,t*5,(1-t)*5)+.01)
def sing(s,a=1,sp=1.0,o=0): return max(0,(abs(sn(s.f*.40*sp+o))*.7+.3*abs(sn(s.f*.61*sp+1+o)))*a)
def talk(s,face='plain',a=1,sp=1.0,**k):
    m=abs(sn(s.f*.55*sp))*.7+.3*abs(sn(s.f*.83*sp+1)); return (face,dict(mo=max(0,m*a-.08),cat=0,w=.085+.03*sn(s.f*.37*sp),c=.3,**k))
def seat(s,n,at,hip,yaw=0,**k):
    """sit with the hip at that height (legs straight out, Roblox way)"""
    import story; sc=story.CAST[n].get('scale',1)*s.sizes.get(n,1); s.act(n,at=at,yaw=yaw,up=hip-2*sc,**k); s.sit(n)
def prone(s,n,x,y,z=.60,yaw=0,head=(0,0,0),face='plain',R=(-150,0,14),L=(-150,0,-14),blink=True):
    """lying on the belly, head towards the camera; (x,y) = the head"""
    import story,rig; sc=story.CAST[n].get('scale',1)*s.sizes.get(n,1); s.act(n,at=(0,0),yaw=yaw,head=head,face=face,R=R,L=L,blink=blink); p=s.poses[n]; p.q['root']=rig.E(0,0,yaw)@rig.E(90,0,0); p.q['head']=rig.E(-90,0,0)@rig.E(*head)
    from mathutils import Vector as V; d=p.q['root']@V((0,0,4.61*sc)); p.loc=V((x,y,z))-d
NIGHTS=0
