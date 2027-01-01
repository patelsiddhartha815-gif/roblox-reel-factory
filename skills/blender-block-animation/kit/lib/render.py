"""blender -b work/<set>.blend -P lib/render.py -- <absolute out folder> <scale %> <samples> 1,2,3   Frames already on disk are skipped."""
import bpy,sys,os,time; out,pc,sm,fr=sys.argv[-4:]; os.makedirs(out,exist_ok=True); sc=bpy.context.scene; sc.render.resolution_percentage=int(pc); sc.eevee.taa_render_samples=int(sm)
for f in map(int,fr.split(',')):
    p=f'{out}/{f:05}.png'
    if os.path.exists(p): continue
    sc.frame_set(f); sc.render.filepath=p+'.part.png'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.part.png',p); print('FRAME',f,round(time.time()-t,2),flush=True)
