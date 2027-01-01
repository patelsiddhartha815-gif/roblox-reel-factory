"""yt_daily.py [--dry]: TWO YouTube Shorts a day, 13:00 and 19:30 IST (the owner, 26 Dec 2026: "yt pe 2, ek din me ek shaam me"). Old one-per-48-h version: yt_daily_48h.py
19:30 IST = 9 in the morning in New York, 2 in the afternoon in London. Runs at 23:30 and fills the free slots of today and tomorrow, best reel in the evening slot.
Instagram is the test: score = share that did not skip x average part watched (max 1.2). A reel needs 8 h and 300 views on IG first.
posted.json: every master uploads once; a slot already in it (also from yt_add.py, e.g. a long episode) counts as filled; "held" = uploaded, private, waiting for its turn."""
import sys,os,json,time,subprocess,urllib.request,urllib.parse,datetime as dt
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
SLOTS,MIN_AGE_H,MIN_VIEWS=('19:30','13:00'),8,300   # best reel gets the first one
SKIP={'gray-block-2','block-jacket','block-dadi','block-alien','block-dadi-story'}   # and every name that starts with trend- : Instagram trend reels (claimed songs, Hindi) never go to YouTube (the owner, 31 Dec)
OWN=os.path.join(H,'stories.json')   # [{name,master,caption}] English stories made ONLY for YouTube, no Instagram test needed   # part 2 of a story whose part 1 is not on this channel
IGQ=r'{ROOT}\ig-queue\queue.json'; IGS=r'{ROOT}\ig-queue\state.json'; POST=os.path.join(H,'posted.json'); LOG=os.path.join(H,'log.txt'); DRY='--dry' in sys.argv
F='%Y-%m-%d %H:%M'
def lg(*a):
    s=' '.join(str(x) for x in a); print(s)
    if not DRY: open(LOG,'a',encoding='utf-8').write(time.strftime('%d %H:%M:%S ')+s+'\n')
def load(p): return json.load(open(p,encoding='utf-8'))
def save(p): json.dump(p,open(POST+'.tmp','w'),indent=1); os.replace(POST+'.tmp',POST)
C=load(os.path.join(os.path.expanduser('~'),'.polyframe','ig.json'))
def ig(path,**k):
    k['access_token']=C['token']
    try: return json.load(urllib.request.urlopen('https://%s/v24.0/%s?%s'%(C.get('host','graph.facebook.com').replace('https://','').strip('/'),path,urllib.parse.urlencode(k)),timeout=40))
    except Exception as e: raise RuntimeError('ig %s %s'%(path.split('/')[-1],getattr(e,'code',type(e).__name__))) from None   # never log the url: it holds the token
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,creationflags=0x08000000).stdout)
def free_slots(posted):
    use=[v['slot'] for v in posted.values() if v.get('slot') and not v.get('held')]; out=[]
    for k in ((0,) if '--today' in sys.argv else (0,1)):
        day=(dt.date.today()+dt.timedelta(days=k)).isoformat(); room=len(SLOTS)-sum(u.startswith(day) for u in use)
        o=[f'{day} {h}' for h in SLOTS if f'{day} {h}' not in use and dt.datetime.strptime(f'{day} {h}',F)>dt.datetime.now()+dt.timedelta(minutes=45)]
        out+=o[:max(0,room)]
    return out
def ranking(posted):
    q=load(IGQ); st=load(IGS); med={m['permalink'].rstrip('/').split('/')[-1]:m for m in ig(str(C['ig_user_id'])+'/media',fields='id,permalink,timestamp',limit=100)['data']}; R=[]
    for it in q:
        k=key(it['master'],posted); p=posted.get(k)
        if it['name'] in SKIP or it['name'].startswith('trend-') or (p and not p.get('held')) or not (os.path.exists(it['master']) or p): continue
        m=med.get((st.get(it['name'],{}).get('url') or '').rstrip('/').split('/')[-1])
        if not m: continue
        age=(dt.datetime.now(dt.timezone.utc)-dt.datetime.strptime(m['timestamp'],'%Y-%m-%dT%H:%M:%S%z')).total_seconds()/3600
        try: d={x['name']:x['values'][0]['value'] for x in ig(m['id']+'/insights',metric='views,ig_reels_avg_watch_time,reels_skip_rate')['data']}
        except RuntimeError as e: lg(it['name'],e); continue
        new='_block_' in it['master']      # 29 Dec: new Blender reels may go up the same evening (19:00 post, 23:30 run)
        if age<(4 if new else MIN_AGE_H) or d['views']<(100 if new else MIN_VIEWS): continue
        w=d['ig_reels_avg_watch_time']/1000; R.append((round((1-d['reels_skip_rate']/100)*min(1.2,w/(dur(it['master']) if os.path.exists(it['master']) else 38)),3),it,d['views'],round(d['reels_skip_rate'],1),round(w,1)))
    for it in (load(OWN) if os.path.exists(OWN) else []):
        p=posted.get(key(it['master'],posted))
        if os.path.exists(it['master']) and not (p and not p.get('held')): R.append((.75,it,0,0,0))
    return sorted(R,key=lambda r:('_block_' not in r[1]['master'],'_SAM' not in slow(r[1]['master']),-r[0]))      # 29 Dec: reels from the Blender skill first (the owner)      # 28 Dec: reels in Sam's voice first, old fast voice only when nothing else is left
def key(m,posted):
    b=os.path.basename(m)   # x_SLOW.mp4 (the owner 27 Dec: too fast) and x_SAM.mp4 (Sam's voice) are the SAME reel as x_STUDIO.mp4 / x.mp4: never upload it twice
    b=b.replace('_SLOW.mp4','_SAM.mp4')
    for o in (b.replace('_SAM.mp4','_STUDIO.mp4'),b.replace('_SAM.mp4','.mp4')):
        if o in posted: return o
    return b.replace('_SAM.mp4','_STUDIO.mp4')
def slow(m):
    for x in ('_SAM.mp4','_STUDIO.mp4','_SLOW.mp4','.mp4'):
        if m.endswith(x): s=m[:-len(x)]; break
    return next((s+x for x in ('_SAM.mp4','_SLOW.mp4') if os.path.exists(s+x)),m)
def hold():      # HOLD_UNTIL.txt "YYYY-MM-DD HH:MM": the nightly run waits (better versions are being rendered); --go ignores it
    f=os.path.join(H,'HOLD_UNTIL.txt')
    return os.path.exists(f) and '--go' not in sys.argv and time.strftime(F)<open(f).read().strip()
def net(minutes=40):      # 28 Dec: wait for the internet instead of losing the night's Shorts
    import socket
    for n in range(minutes*2):
        try:
            for h in ('oauth2.googleapis.com','www.googleapis.com','graph.facebook.com'): socket.create_connection((h,443),8).close()
            return True
        except OSError: time.sleep(30)
    lg('no internet for',minutes,'min'); return False
def main():
    bad=[x for x in sys.argv[1:] if x not in('--dry','--today','--go')]
    if bad: sys.exit('unknown option '+' '.join(bad)+' (only --dry, --today). Nothing done.')      # 29 Dec: --help started a real upload
    if not net(): return
    if hold(): lg('yt_daily: on hold until',open(os.path.join(H,'HOLD_UNTIL.txt')).read().strip()); return
    posted=load(POST); sl=free_slots(posted); lg('yt_daily free slots',', '.join(sl) or 'none')
    if not (sl or DRY): return
    R=ranking(posted)
    for r in R[:8]: lg('  score',r[0],r[1]['name'],'views',r[2],'skip',r[3],'watch',r[4],'(on YouTube, held)' if posted.get(key(r[1]['master'],posted),{}).get('held') else '')
    for slot,r in zip(sl,R): lg('  plan',slot,r[1]['name'],os.path.basename(slow(r[1]['master'])))
    if len(R)<len(sl): lg('only',len(R),'reels ready for',len(sl),'slots')
    if DRY: return
    import yt_api as y,yt_meta
    for slot,r in zip(sl,R):
        it=r[1]; k=key(it['master'],posted)
        try:
            if posted.get(k,{}).get('held'):
                a=y.service().videos().update(part='status',body={'id':posted[k]['id'],'status':{'privacyStatus':'private','publishAt':y.ist_to_utc(slot),'selfDeclaredMadeForKids':False}}).execute(); vid=posted[k]['id']
            else:
                t,ds,tg=yt_meta.build(it['master'],it['caption']); a=y.upload(slow(it['master']),t,ds,tg,publish_at_ist=slot,made_for_kids=False); vid=a['id']
            posted=load(POST); posted[k]={'id':vid,'slot':slot,'privacy':a['status'].get('privacyStatus'),'publishAt':a['status'].get('publishAt'),'up':time.time(),'ig_score':r[0]}; save(posted); lg(k,'SCHEDULED',vid,slot)
        except Exception as e:
            lg(k,'ERROR',repr(e)[:200]); return   # stop at the first error: never risk a double upload
if __name__=='__main__': main()
