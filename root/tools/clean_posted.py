"""clean_posted.py [--go]: the owner, 1 Jan 2027: "jaise-jaise video upload hote jaaye, tu usko delete kar diya kar". Deletes local files of reels that are posted EVERYWHERE they have to go (Instagram post seen + YouTube upload, or Instagram only for trend- reels), 12 h after the last post:
the master, its upload copies in ig-queue, the silent/work videos in renders, the preview in samples and the rendered pictures (work/frames). Kept: captions, scripts, voices, sound mixes, .blend scenes (a few MB each, needed for the wide films). Without --go it only lists."""
import os,sys,json,glob,time,re,shutil
sys.path.insert(0,'{ROOT}/yt-queue'); from yt_daily import key; import yt_meta
GO='--go' in sys.argv; J=lambda p:json.load(open(p,encoding='utf-8')); q=J('{ROOT}/ig-queue/queue.json'); s=J('{ROOT}/ig-queue/state.json'); P=J('{ROOT}/yt-queue/posted.json'); own=J('{ROOT}/yt-queue/stories.json') if os.path.exists('{ROOT}/yt-queue/stories.json') else []; now=time.time(); B='{ROOT}/ae-mcp/block-reels'; S='{ROOT}/story-reels-dec'; R='{ROOT}/ae-mcp/story-reels-dec/renders'
IGONLY={'block-jacket','block-dadi'}; HOLD=re.compile(r'minute-late|white-hill|sky-rope|one_too_many'); FOLD={'block-jealous':'green','trend-dadi':'dadi2','trend-alien':'alien','trend-lightning':'lightning','trend-dj':'dj','block-stare':'blink'}
waiting=set(); done=[]
for i in q+[dict(o,ytonly=1) for o in own]:
    n=i['name']; k=key(i['master'],P); ig=s.get(n,{}).get('state')=='posted'; yt=k in P and not P[k].get('held'); t=s.get(n,{}).get('t') or 0; slot=P.get(k,{}).get('slot')
    if slot: t=max(t,time.mktime(time.strptime(slot,'%Y-%m-%d %H:%M')))
    ok=(yt if i.get('ytonly') else ig and (yt or n in IGONLY or n.startswith('trend-'))) and now-t>12*3600
    (done.append(i) if ok else waiting.add(os.path.basename(i['master'])))
F=[]
for i in done:
    m=i['master']; n=i['name']
    if HOLD.search(m) or os.path.basename(m) in waiting: continue
    c=[m]+glob.glob(f'{ROOT}/ig-queue/{n}_[0-9]*.mp4')+glob.glob(re.sub(r'_(SAM|STUDIO|SLOW)\.mp4$','_*.mp4',m)); c+=glob.glob(f"{S}/samples/{os.path.basename(m)[:3]}*.mp4"); v=next((v for k,v in yt_meta.MAP.items() if k in os.path.basename(m)),None)
    if v: c+=glob.glob(f'{R}/{v}_*.mp4')
    d=FOLD.get(n,n.split('-',1)[-1]); fr=f'{B}/{d}/work/frames'; os.path.isdir(fr) and c.append(fr); F+=[x for x in dict.fromkeys(c) if os.path.exists(x)]
for i in q:      # the rendered pictures go as soon as the finished video is out on Instagram (the master stays until YouTube has it)
    n=i['name']; d=FOLD.get(n,n.split('-',1)[-1]); fr=f'{B}/{d}/work/frames'
    if s.get(n,{}).get('state')=='posted' and now-(s[n].get('t') or now)>12*3600 and n.startswith(('block-','trend-')) and os.path.isdir(fr): F.append(fr)
tot=0
for x in dict.fromkeys(F):
    z=sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(x) for f in fs) if os.path.isdir(x) else os.path.getsize(x); tot+=z; print(f'{z/1e6:8.0f} MB',x)
    if GO: shutil.rmtree(x) if os.path.isdir(x) else os.remove(x)
print(('deleted' if GO else 'would delete'),len(set(F)),f'items, {tot/1e9:.1f} GB')
