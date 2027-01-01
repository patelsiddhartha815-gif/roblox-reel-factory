"""One command for everything.   python run.py <step>
  doctor         is Blender, ffmpeg and every Python package here?
  voice          lines of story.py -> speech, word times, shot lengths
  cloth, faces   paint the clothes; draw a chart of every expression (work/faces.png)
  scene          build the sets, play the shots, draw the face for every frame, then measure feet, framing and captions
  still 12 80    render single frames small, as one sheet (work/still.jpg).  No numbers: start, middle and end of every shot
  render [n]     render all missing frames with n Blenders at once (default 2)
  finish         captions, glow, sound -> out/film.mp4
  sheet [shot]   ten rendered frames per shot on one picture (work/sheet.jpg)
  clean          forget rendered frames (do this after changing the scene)
  all            voice, cloth, scene, render, finish"""
# {BRAND}: OpenGL + SHIM_MCCOMPAT = the NVIDIA card; plain Blender 5.3 takes the Intel chip on this laptop (5x slower)
import glob,json,os,shutil,subprocess as sp,sys,time; from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); os.chdir(ROOT); PY=sys.executable
def blender():
    c=[os.environ.get('BLENDER',''),'{HOME}/Blender/blender-5.3.0-windows-x64/blender.exe']+sorted(glob.glob('C:/Program Files/Blender Foundation/Blender */blender.exe'),key=lambda p:[int(x) for x in p.split('Blender ')[-1].split('/')[0].split('\\')[0].split('.')],reverse=True)+['/Applications/Blender.app/Contents/MacOS/Blender',shutil.which('blender') or '']
    for p in c:
        if p and os.path.exists(p): return p
    sys.exit('Blender not found. Install it from blender.org, or set the BLENDER environment variable to the program file.')
def bl(args,log,show=()):
    os.makedirs('work/log',exist_ok=True); L=f'work/log/{log}.txt'
    with open(L,'w',encoding='utf-8') as f: rc=sp.run([blender(),'-b']+([] if os.environ.get('INTEL') else ['--gpu-backend','opengl'])+args,env={**os.environ,**({} if os.environ.get('INTEL') else {'SHIM_MCCOMPAT':'0x800000001'})},stdout=f,stderr=sp.STDOUT).returncode
    t=open(L,encoding='utf-8',errors='replace').read()
    for l in t.splitlines():
        if l.startswith(tuple(show)): print(l,flush=True)
    if rc: sys.exit(f'Blender stopped with an error, see {L}\n'+'\n'.join(t.splitlines()[-15:]))
def py(script,*a):
    if sp.run([PY,'lib/'+script,*a]).returncode: sys.exit(script+' failed')
def cuts():
    if not os.path.exists('work/cuts.json'): sys.exit('Run first: python run.py voice')
    return json.load(open('work/cuts.json',encoding='utf-8'))
def doctor():
    ok=True; b=blender(); v=sp.run([b,'--version'],capture_output=True,text=True).stdout.split('\n')[0]; print('Blender  ',v,'|',b)
    if int(v.split()[1].split('.')[0])<5: print('          made and tested on 5.2; older versions may not work')
    for t in('ffmpeg',): p=shutil.which(t); print(t.ljust(9),p or 'MISSING: install it and put it on PATH'); ok&=bool(p)
    for m,pkg,need in(('numpy','numpy',1),('scipy','scipy',1),('PIL','pillow',1),('cv2','opencv-python',1),('edge_tts','edge-tts',0)):
        try: __import__(m); print(pkg.ljust(9),'ok')
        except ImportError: print(pkg.ljust(9),('MISSING' if need else 'not installed (only needed for the online voice)')+f': {PY} -m pip install {pkg}'); ok&=not need
    print('ready' if ok else 'not ready'); ok or sys.exit(1)
def cloth():
    import story; py('cloth.py'); open('work/cloth/cast.txt','w',encoding='utf-8').write(repr(story.CAST))
def scene(check=True,only=None):
    """{BRAND}: sets are built side by side (3 Blenders, no GPU work); ONLY=frames poses and draws just those"""
    py('faces.py','placeholder'); only or shutil.rmtree('work/notes',ignore_errors=True)   # 30 Dec: a rebuild of ONE set keeps the notes of the others, or their faces are deleted (pink heads)
    import story; now=repr(story.CAST); mark='work/cloth/cast.txt'
    if not os.path.exists(mark) or open(mark,encoding='utf-8').read()!=now: cloth()
    S=only or sorted({c['set'] for c in cuts()})
    with ThreadPoolExecutor(2) as p: list(p.map(lambda s:bl(['--factory-startup','--python-exit-code','1','-P','lib/scene.py','--',s],'scene_'+s,['  saved']),S))
    py('faces.py','draw')
    if check:
        with ThreadPoolExecutor(2) as p: list(p.map(lambda s:bl([f'work/{s}.blend','--python-exit-code','1','-P','lib/check.py'],'check_'+s,['CHECK']),S))
    if os.path.isdir('work/frames'): print('  note: rendered frames from before this change are still there. python run.py clean removes them.')
def prev(*shots):
    """prev [shot ..]: quick look: poses only two frames of every (or the named) shot, then one small sheet"""
    C=[c for c in cuts() if not shots or str(c['i']) in shots]; n=[f for c in C for f in ((c['a']+max(2,int((c['b']-c['a'])*.12))),c['a']+int((c['b']-c['a'])*.80))]; os.environ['ONLY']=','.join(map(str,n)); t=time.time(); scene(False,sorted({c['set'] for c in C})); print('  scene',round(time.time()-t),'s',flush=True); still(*n); print('  all',round(time.time()-t),'s')
def frames(want,out,scale,samples,workers):
    jobs=[]
    for s in sorted({c['set'] for c in cuts()}):
        F=[f for c in cuts() if c['set']==s for f in range(c['a']+1,c['b']+1) if f in want and not os.path.exists(f'{out}/{f:05}.png')]; k=max(1,-(-len(F)//workers)) if len(F)<workers*60 else 250; jobs+=[(s,F[i:i+k]) for i in range(0,len(F),k)]
    t=time.time(); total=sum(len(j[1]) for j in jobs); done=[0]
    def go(j): bl(['--factory-startup',f'work/{j[0]}.blend','--python-exit-code','1','-P','lib/render.py','--',f'{ROOT}/{out}',str(scale),str(samples),','.join(map(str,j[1]))],f'render_{j[1][0]}'); done[0]+=len(j[1]); print(f'  {done[0]}/{total} frames, {time.time()-t:.0f} s',flush=True)
    with ThreadPoolExecutor(workers) as p: list(p.map(go,jobs))
def tile(rows,dst,w=270):
    from PIL import Image,ImageDraw; import story; h=round(w*story.HEIGHT/story.WIDTH); o=Image.new('RGB',(w*max(map(len,rows)),h*len(rows)),'white')
    for y,r in enumerate(rows):
        for x,(p,t) in enumerate(r): i=Image.open(p).convert('RGB').resize((w,h)); ImageDraw.Draw(i).text((5,4),t,fill='yellow',stroke_width=2,stroke_fill='black'); o.paste(i,(x*w,y*h))
    o.save(dst,quality=90); print(' ',dst)
def still(*n):
    C=cuts(); shutil.rmtree('work/still',ignore_errors=True); rows=[[int(x) for x in n][i:i+6] for i in range(0,len(n),6)] or [[c['a']+1,(c['a']+c['b'])//2,c['b']] for c in C]; frames({f for r in rows for f in r},'work/still',int(os.environ.get('PCT','50')),16,1 if os.environ.get('INTEL') else 2); tile([[(f'work/still/{f:05}.png',str(f)) for f in r] for r in rows],'work/still.jpg',360)
def render(n=2): import story; frames(set(range(1,cuts()[-1]['b']+1)),'work/frames',100,story.SAMPLES,int(n))
def sheet(shot=None): tile([[(f'work/frames/{f:05}.png',f"{c['i']}: {f}") for f in [c['a']+1+round((c['b']-c['a']-1)*k/9) for k in range(10)]] for c in cuts() if not shot or c['i']==int(shot)],'work/sheet.jpg')
def clean(): shutil.rmtree('work/frames',ignore_errors=True); print('  rendered frames removed')
def all_(n=2): py('voice.py'); scene(); clean(); render(n); py('finish.py')
if __name__=='__main__':
    a=sys.argv[1:]; S=dict(doctor=doctor,voice=lambda:py('voice.py'),cloth=cloth,faces=lambda:(os.makedirs('work',exist_ok=True),py('faces.py','chart')),scene=scene,prev=prev,still=still,render=render,finish=lambda:py('finish.py'),sheet=sheet,clean=clean,all=all_)
    if not a or a[0] not in S: sys.exit(__doc__)
    S[a[0]](*a[1:])
