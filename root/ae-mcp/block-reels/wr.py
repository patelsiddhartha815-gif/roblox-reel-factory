"""blender -b work/<set>.blend -P wr.py -- <out> <samples> <step> a-b,a-b ..  16:9 pictures of a finished scene, in runs (prepared like lib/render.py); every <step>-th frame"""
import bpy,sys,os,time; sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on(); out,who,sm,st,rg=sys.argv[-5:]; st=int(st); os.makedirs(out,exist_ok=True); sc=bpy.context.scene; R=sc.render; R.resolution_x=1920; R.resolution_y=1080; R.resolution_percentage=100; sc.eevee.taa_render_samples=int(sm); t=time.time()
reel,sset=who.split(':'); sys.path[:0]=['{ROOT}/ae-mcp/block-reels',f'{ROOT}/ae-mcp/block-reels/{reel}',f'{ROOT}/ae-mcp/block-reels/{reel}/lib']
try:
    import bigtown; bigtown.dress(reel,sset)      # a whole town round every outdoor scene, the big school
except Exception as e: print('TOWN FAILED',repr(e),flush=True)
def moving(o): return bool(o.animation_data) or (o.parent and moving(o.parent)) or (o.data and getattr(o.data,'shape_keys',None))
dg=bpy.context.evaluated_depsgraph_get(); G={}
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.modifiers and not getattr(o.data,'shape_keys',None)]: m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=m
def single(o): return any(n.type in('OBJECT_INFO','TEX_COORD') for s in o.material_slots if s.material and s.material.use_nodes for n in s.material.node_tree.nodes)
for o in bpy.data.objects:
    if o.type=='MESH' and o.visible_shadow and not moving(o) and not single(o) and len(o.material_slots)==1: G.setdefault(o.material_slots[0].material.name,[]).append(o)
for g in G.values():
    if len(g)>1:
        with bpy.context.temp_override(active_object=g[0],object=g[0],selected_objects=g,selected_editable_objects=g): bpy.ops.object.join()
R.use_persistent_data=True; R.image_settings.file_format='JPEG'; R.image_settings.quality=96; R.use_file_extension=True; sc.frame_step=st; print('PREP',round(time.time()-t,1),flush=True)
def done(s,*a):
    f=s.frame_current; p=f'{out}/part_{os.getpid()}_{f:05}.jpg'
    if os.path.exists(p): os.replace(p,f'{out}/{f:05}.jpg')
bpy.app.handlers.render_write.append(done)
for r in rg.split(','):
    a,b=map(int,r.split('-')); F=[f for f in range(a,b+1,st) if not os.path.exists(f'{out}/{f:05}.jpg')]
    g=set(y-x for x,y in zip(F,F[1:])); sc.frame_step=2 if st==1 and len(F)>2 and min(g)>=2 else st      # only the pictures that are missing (1 Jan: the second round drew everything twice)
    if F: t=time.time(); sc.frame_start,sc.frame_end=F[0],b; R.filepath=f'{out}/part_{os.getpid()}_#####'; bpy.ops.render.render(animation=True); print('RUN',r,round((time.time()-t)/len(F),2),'s a picture',flush=True)
