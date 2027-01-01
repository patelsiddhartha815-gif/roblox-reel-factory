"""ig_queue.py: uploads and publishes the reels in queue.json, each EXACTLY ONCE, at its slot. Runs until every item is posted.
queue.json = [{name, master, caption, thumb ms, slot "YYYY-MM-DD HH:MM", full_until}]; state.json and log.txt are written here. A file named STOP = stop.
Measured 17 Dec 2026: rupload answers 400 (0 bytes kept) when Meta's processing takes too long, which depends on pixels x seconds: 1080x1920 passes
up to ~38 s, mostly fails at 50-60 s; 720x1280 passes at 60 s. It varies by hour, so: first a 720/810 backup container, then 1080/972/900 are tried
every 15 min until "full_until"; after that the widest container that worked is used.
Containers are uploaded ahead and live 24 h; at the slot only one tiny call is needed. An item whose master does not exist yet is simply waited for."""
import sys,os,json,time,http.client,subprocess,datetime as dt,msvcrt
sys.path.append('{ROOT}/tools')
try: import fullspeed; fullspeed.on()      # 29 Dec 2026: hidden jobs run in power saving mode, an encode took 5 minutes
except Exception: pass
H=os.path.dirname(os.path.abspath(__file__)); Q,ST,LOG=[os.path.join(H,x) for x in('queue.json','state.json','log.txt')]
lock=open(os.path.join(H,'lock'),'w')
try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
except OSError: sys.exit(0)            # another copy is running
_q=json.load(open(Q,encoding='utf-8')) if os.path.exists(Q) else []; _s=json.load(open(ST,encoding='utf-8')) if os.path.exists(ST) else {}
if os.path.exists(os.path.join(H,'STOP')) or all(_s.get(i['name'],{}).get('state')=='posted' for i in _q): sys.exit(0)   # nothing to post
sys.stdout=sys.stderr=open(os.path.join(H,'out.txt'),'w',encoding='utf-8')   # pythonw has no console
sys.path.insert(0,r'{HOME}\.claude\skills\polyframe-social\scripts'); sys.argv=['x','limit']
def say(*a): open(LOG,'a',encoding='utf-8').write(time.strftime('%d %H:%M:%S ')+' '.join(str(x) for x in a)+'\n')
for _ in range(200):                   # no internet at start: wait for it
    try: import ig_api as g; break
    except BaseException as e: say('waiting for Instagram',repr(e)[:120]); sys.modules.pop('ig_api',None); time.sleep(60)
jl=lambda p,d:json.load(open(p,encoding='utf-8')) if os.path.exists(p) else d
def save(s): json.dump(s,open(ST+'.t','w'),indent=1); os.replace(ST+'.t',ST)
c=g.cfg(); now=dt.datetime.now; ERR=(SystemExit,Exception); P=lambda s:dt.datetime.strptime(s,'%Y-%m-%d %H:%M')
LAD=[(1080,5.0),(972,4.6),(900,4.2),(810,3.8),(720,3.4)]   # width, Mbit/s
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True,creationflags=0x08000000).stdout)
def version(it,wd,br):
    o=os.path.join(H,f"{it['name']}_{wd}.mp4")
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(it['master']):
        vf=f'scale={wd}:{wd*16//9}:flags=lanczos,unsharp=3:3:.35' if wd<1080 else 'null'
        subprocess.run(['ffmpeg','-v','error','-y','-i',it['master'],'-vf',vf,'-c:v','libx264','-preset','slow','-b:v',f'{br}M','-maxrate',f'{br*1.5}M','-bufsize',f'{br*2}M','-g','60','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac_mf','-b:a','192k','-movflags','+faststart',o+'.t.mp4'],check=True,creationflags=0x08004000); os.replace(o+'.t.mp4',o)
    return o
first=lambda it:open(it['caption'],encoding='utf-8').read().strip().splitlines()[0]
def posted(it):
    for m in g.api(f"{c['ig_user_id']}/media",params={'fields':'caption,permalink,timestamp','limit':15}).get('data',[]):
        if (m.get('caption') or '').splitlines()[:1]==[first(it)]: return m['permalink']
def upload(it,f):
    cap=open(it['caption'],encoding='utf-8').read().strip(); B=open(f,'rb').read()
    cid=g.api(f"{c['ig_user_id']}/media",'POST',params={'upload_type':'resumable'},data={'media_type':'REELS','caption':cap,'thumb_offset':str(it['thumb'])})['id']; t=time.time()
    h=http.client.HTTPSConnection('rupload.facebook.com',timeout=200); h.request('POST',f'/ig-api-upload/v24.0/{cid}',body=B,headers={'Authorization':'OAuth '+c['token'],'offset':'0','file_size':str(len(B)),'Content-Type':'application/octet-stream'}); r=h.getresponse(); a=r.read().decode(errors='replace')
    say(it['name'],'upload',os.path.basename(f),len(B)//10**6,'MB ->',r.status,round(time.time()-t),'s')
    if r.status!=200: return None
    for _ in range(40):
        s=g.api(cid,params={'fields':'status_code'}).get('status_code')
        if s=='FINISHED': return cid
        if s in('ERROR','EXPIRED'): say(it['name'],'container',s); return None
        time.sleep(8)
say('start'); nexttry={}
while not os.path.exists(os.path.join(H,'STOP')):
    q=jl(Q,[]); s=jl(ST,{}); left=0
    for it in q:
        n=it['name']; x=s.setdefault(n,{'state':'new'})
        if x['state']=='posted': continue
        left+=1
        g_=f"{os.path.basename(it['master'])} {int(os.path.getmtime(it['master']))}" if os.path.exists(it['master']) else None     # 28 Dec 2026: another master (Sam's voice) = every uploaded copy of the old one is forgotten
        if g_ and x['state'] in('new','ready') and x.get('sig')!=g_:
            if x.get('backup') or x.get('cid'): say(n,'new master, old copies dropped')
            x.clear(); x.update(state='new',sig=g_); save(s)
        try:
            if x['state']=='publishing':        # stopped in the middle: look, never repeat blindly
                u=posted(it)
                if u: x.update(state='posted',url=u); say(n,'POSTED',u)
                elif time.time()-x['t']>600: x['state']='ready' if x.get('cid') else 'new'; say(n,'was not published, ready again')
                save(s); continue
            if x['state']=='ready' and time.time()-x['up']>22*3600: x['state']='new'; x.pop('cid',None)
            bk=x.get('backup')
            if bk and time.time()-bk['up']>22*3600: bk=x['backup']=None
            if x['state']=='new' and bk and now()>=P(it['full_until']):      # time is up: the best container we have wins
                x.update(state='ready',cid=bk['cid'],up=bk['up'],width=bk['w']); say(n,'uses',bk['w'],'slot',it['slot']); save(s)
            due=any(j['name']!=n and (s.get(j['name'],{}).get('state')in('ready','publishing') or (s.get(j['name'],{}).get('state')=='new' and s[j['name']].get('backup'))) and now()>=P(j['slot'])-dt.timedelta(minutes=40) for j in q)   # 27 Dec 2026: a slow encode (a game was running) held the 12:00 post back 8 minutes; 29 Dec: the same with a reel that only had its backup yet
            if x['state']=='new' and os.path.exists(it['master']) and time.time()>nexttry.get(n,0) and not due:
                u=posted(it)
                if u: x.update(state='posted',url=u); say(n,'already posted',u); save(s); continue
                k=x['tries']=x.get('tries',0)+1
                if not bk: wd,br=LAD[-1] if k%2 else LAD[-2]                  # first a safe small one ...
                else: up=[l for l in LAD if l[0]>bk['w'] and (l[0]==1080 or not it.get('fast'))]; wd,br=up[k%len(up)] # ... then keep trying the bigger ones
                save(s); cid=upload(it,version(it,wd,br)); nexttry[n]=time.time()+((60 if cid and not bk else 600) if it.get('fast') else 900 if bk or cid else 120)
                if cid:
                    say(n,'container ok',wd); x['backup']=dict(cid=cid,w=wd,up=time.time())
                    if wd==1080: x.update(state='ready',cid=cid,up=time.time(),width=wd); say(n,'READY',wd,'slot',it['slot'])
                save(s)
            if x['state']=='ready' and now()>=P(it['slot']):
                u=posted(it)
                if u: x.update(state='posted',url=u); say(n,'already posted',u); save(s); continue
                x.update(state='publishing',t=time.time()); save(s)
                try: r=g.api(f"{c['ig_user_id']}/media_publish",'POST',data={'creation_id':x['cid']}); say(n,'publish answered',r)
                except ERR as e: say(n,'publish problem',e)
                time.sleep(12); u=posted(it)
                if u: x.update(state='posted',url=u); say(n,'POSTED',u)
                save(s)
        except ERR as e: say(n,'problem',repr(e)[:300]); nexttry[n]=time.time()+180; save(s)
    if q and not left: say('all posted'); break
    time.sleep(20)
say('end')
