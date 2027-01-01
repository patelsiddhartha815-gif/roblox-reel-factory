"""yt_add.py <master.mp4> <caption.txt> "<YYYY-MM-DD HH:MM IST slot>": upload one reel to YouTube as a Short,
scheduled public at the slot (uploads private now, YouTube makes it public at that time). First caption line = title.
Logs to yt_queue/log.txt and records the video id in posted.json so the same master is never uploaded twice."""
import sys,os,json,time
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import yt_api as y, yt_meta
master,capf,slot=sys.argv[1],sys.argv[2],sys.argv[3]
POST=os.path.join(H,'posted.json'); LOG=os.path.join(H,'log.txt')
def lg(*a): open(LOG,'a',encoding='utf-8').write(time.strftime('%d %H:%M:%S ')+' '.join(str(x) for x in a)+'\n')
posted=json.load(open(POST,encoding='utf-8')) if os.path.exists(POST) else {}
key=os.path.basename(master)
if key in posted: lg(key,'already uploaded',posted[key]['id']); print('skip, already uploaded',posted[key]['id']); sys.exit(0)
title,desc,tags=yt_meta.build(master,capf)
lg(key,'uploading slot',slot)
resp=y.upload(master,title,desc,tags,publish_at_ist=slot,made_for_kids=False)
vid=resp['id']; st=resp.get('status',{})
posted[key]={'id':vid,'slot':slot,'privacy':st.get('privacyStatus'),'publishAt':st.get('publishAt'),'up':time.time()}
json.dump(posted,open(POST,'w'),indent=1)
lg(key,'UPLOADED',vid,'privacy',st.get('privacyStatus'),'publishAt',st.get('publishAt'))
print('UPLOADED https://youtube.com/watch?v='+vid,'privacy',st.get('privacyStatus'),'publishAt',st.get('publishAt'))
