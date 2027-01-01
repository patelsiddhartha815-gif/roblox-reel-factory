"""yt_replace.py <file> <caption.txt> <posted.json key> <old video id>: old (stuck) video is set private, NEVER deleted; new one uploads public with progress; posted.json is rewritten only after YouTube confirms the last byte"""
import sys,os,json,time
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import yt_api as y,yt_meta
from googleapiclient.http import MediaFileUpload
f,cap,key,old=sys.argv[1:5]; P=os.path.join(H,'posted.json'); p=json.load(open(P)); assert p[key]['id']==old
def lg(*a):
    s=time.strftime('%d %H:%M:%S ')+' '.join(map(str,a)); print(s,flush=True); open(os.path.join(H,'log.txt'),'a',encoding='utf-8').write(s+'\n')
s=y.service(); s.videos().update(part='status',body={'id':old,'status':{'privacyStatus':'private','selfDeclaredMadeForKids':False}}).execute(); lg(key,'old',old,'set private')
t,d,g=yt_meta.build(f,cap)
r=s.videos().insert(part='snippet,status',body={'snippet':{'title':t[:100],'description':d,'tags':g,'categoryId':'24'},'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False}},media_body=MediaFileUpload(f,chunksize=2*1024*1024,resumable=True,mimetype='video/mp4'))
a=None
while a is None:
    st,a=r.next_chunk(num_retries=5)
    if st: print(time.strftime('%H:%M:%S'),'%d %%'%(st.progress()*100),flush=True)
p=json.load(open(P)); p[key]={'id':a['id'],'slot':time.strftime('%Y-%m-%d %H:%M'),'privacy':'public','up':time.time(),'replaces':[old]}; json.dump(p,open(P+'.tmp','w'),indent=1); os.replace(P+'.tmp',P); lg(key,'UPLOADED',a['id'],a['status'])
