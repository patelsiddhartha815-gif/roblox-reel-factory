"""blender -b work/<set>.blend -P lib/render.py -- <absolute out folder> <scale %> <samples> 1,2,3   Frames already on disk are skipped.
{BRAND}: the still set is baked and joined first and runs of frames go out as one animation, so Blender does not rebuild 640 objects for every frame."""
import bpy,sys,os,time; sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on(); out,pc,sm,fr=sys.argv[-4:]; os.makedirs(out,exist_ok=True); sc=bpy.context.scene; sc.render.resolution_percentage=int(pc); sc.eevee.taa_render_samples=int(sm)
F=[f for f in map(int,fr.split(',')) if not os.path.exists(f'{out}/{f:05}.png')]; t=time.time()
def moving(o): return bool(o.animation_data) or (o.parent and moving(o.parent)) or (o.data and getattr(o.data,'shape_keys',None))
if F:
    dg=bpy.context.evaluated_depsgraph_get(); G={}
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.modifiers and not getattr(o.data,'shape_keys',None)]:
        m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=m
    # objects whose material reads the object's own random number or object coordinates must stay single; the rest is joined by material
    def single(o): return any(n.type in('OBJECT_INFO','TEX_COORD') for s in o.material_slots if s.material and s.material.use_nodes for n in s.material.node_tree.nodes)
    for o in bpy.data.objects:
        if o.type=='MESH' and o.visible_shadow and not moving(o) and not single(o) and len(o.material_slots)==1: G.setdefault(o.material_slots[0].material.name,[]).append(o)
    for g in G.values():
        if len(g)>1:
            with bpy.context.temp_override(active_object=g[0],object=g[0],selected_objects=g,selected_editable_objects=g): bpy.ops.object.join()
    sc.render.use_persistent_data=True; print('PREP',len(bpy.data.objects),'objects',round(time.time()-t,1),flush=True)
runs=[]
for f in F: runs[-1].append(f) if runs and runs[-1][-1]==f-1 else runs.append([f])
T=[time.time()]
def done(s,*a):
    f=s.frame_current; p=f'{out}/part_{os.getpid()}_{f:05}.png'
    if os.path.exists(p): os.replace(p,f'{out}/{f:05}.png')
    print('FRAME',f,round(time.time()-T[0],2),flush=True); T[0]=time.time()
bpy.app.handlers.render_write.append(done)
for r in runs: sc.frame_start,sc.frame_end=r[0],r[-1]; sc.render.filepath=f'{out}/part_{os.getpid()}_#####'; bpy.ops.render.render(animation=True)
