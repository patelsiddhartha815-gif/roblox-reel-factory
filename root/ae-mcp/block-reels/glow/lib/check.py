"""blender -b work/<set>.blend -P lib/check.py   Measures what eyes miss: feet under the floor, sliding feet, heads out of frame, captions over faces."""
import bpy,sys,os,json,math; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
import story,numpy as np; from bpy_extras.object_utils import world_to_camera_view as view; from mathutils import Vector as V
sc=bpy.context.scene; cam=sc.camera; name=os.path.basename(bpy.data.filepath)[:-6]; bad=[]; low=0; slip=(0,0,''); 
P={n:([o for o in bpy.data.objects if o.name.startswith('sole') and o.parent.name.startswith(n+'_')],bpy.data.objects['head_'+n],bpy.data.objects[n+'_root']) for n in story.CAST}
pts=lambda o:np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
for c in json.load(open(ROOT+'/work/cuts.json',encoding='utf-8')):
    if c['set']!=name: continue
    was={}; y=story.LINES[c['i']-1].get('y',.63); hid={}; cap=set()
    for f in range(c['a']+1,c['b']+1):
        sc.frame_set(f)
        for n,(soles,head,root) in P.items():
            if root.location.z<-50: continue
            for o in soles:
                q=pts(o); i=q[:,2].argmin(); z=q[i,2]; low=min(low,z)
                if z<.004:
                    k=(n,o.name)
                    if k in was: j,old=was[k]; d=math.dist(q[j,:2],old); slip=max(slip,(d,f,n)) if q[j,2]<.004 else slip
                    was[k]=(i,q[i,:2])
                else: was.pop((n,o.name),None)
            b=[view(sc,cam,head.matrix_world@V(v)) for v in head.bound_box]; x0,x1=min(p.x for p in b),max(p.x for p in b); y0,y1=1-max(p.y for p in b),1-min(p.y for p in b)
            if x1<0 or x0>1: continue
            if x0<-.02 or x1>1.02 or y0<-.02: hid[n]=hid.get(n,0)+1
            talking=any(f-1-c['a']>=w[1]*30-1 and f-1-c['a']<=(w[1]+w[2])*30+2 for w in c['words'])
            if talking and y0<y+.02 and y1>y+.0 and x1>.2 and x0<.8 and y1-(y-.025)>.012: cap.add(n)
    hid=[n for n,k in hid.items() if k>.4*(c['b']-c['a'])]
    if hid: bad.append(f"shot {c['i']}: head of {', '.join(sorted(hid))} is cut off by the frame edge for much of the shot")
    if cap: bad.append(f"shot {c['i']}: caption touches the face of {', '.join(sorted(cap))} (change y in LINES)")
print('CHECK lowest sole point',round(float(low),4),'(floor is 0)'); print('CHECK largest slide of a planted foot in one frame',round(float(slip[0]),4),'studs, frame',slip[1],slip[2]); print('CHECK '+('\nCHECK '.join(bad) if bad else 'framing and captions clear'))
