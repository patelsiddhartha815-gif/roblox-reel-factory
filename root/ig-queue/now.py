"""now.py <name> <master.mp4> <caption.txt> <thumb ms>: post ONE approved reel today as soon as its 1080 container is ready (waits up to 3 h for 1080). Only when the owner said to post it today. Refuses a used name or caption."""
import sys,json,os,datetime as d
H=os.path.dirname(os.path.abspath(__file__)); n,m,c,t=sys.argv[1:5]; p=os.path.join(H,'queue.json'); q=json.load(open(p,encoding='utf-8')); st=json.load(open(os.path.join(H,'state.json'),encoding='utf-8'))
cap=open(c,encoding='utf-8').read().strip(); assert os.path.exists(m),m; assert cap.count('#')==5; assert n not in st,'already in state'
for i in q: assert i['name']!=n; assert open(i['caption'],encoding='utf-8').read().strip().splitlines()[0]!=cap.splitlines()[0]
f=lambda k:(d.datetime.now()+d.timedelta(minutes=k)).strftime('%Y-%m-%d %H:%M'); s=f(3)
while any(i['slot']==s for i in q): s=(d.datetime.strptime(s,'%Y-%m-%d %H:%M')+d.timedelta(minutes=1)).strftime('%Y-%m-%d %H:%M')
q.append(dict(name=n,master=m,caption=c,thumb=int(t),slot=s,full_until=f(180),fast=1)); json.dump(q,open(p+'.t','w'),indent=1); os.replace(p+'.t',p); print(q[-1])
