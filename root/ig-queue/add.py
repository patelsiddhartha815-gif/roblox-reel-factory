"""add.py <name> <master.mp4> <caption.txt> <thumb ms> "YYYY-MM-DD HH:MM": put one approved reel in queue.json (refuses a used name, slot, or caption first line) and print the queue"""
import sys,json,os,datetime as d
H=os.path.dirname(os.path.abspath(__file__)); n,m,c,t,s=sys.argv[1:6]; p=os.path.join(H,'queue.json'); q=json.load(open(p,encoding='utf-8')); at=d.datetime.strptime(s,'%Y-%m-%d %H:%M')
cap=open(c,encoding='utf-8').read().strip(); L=cap.splitlines()[0]; assert os.path.exists(m),m; assert cap.count('#')==5,'use 5 hashtags'; assert at>d.datetime.now(),'slot is in the past'
DAY=('12:00','14:00','19:00')   # the owner, 26 Dec 2026: three a day on Instagram, also one in the evening. --any = he asked for another time
if '--any' not in sys.argv:
    assert s[11:] in DAY,'allowed slots since 26 Dec: 12:00 14:00 19:00 (three a day)'; assert sum(i['slot'][:10]==s[:10] for i in q)<3,'three reels on this day already: use the next day'
for i in q:
    assert i['name']!=n,'name used'; assert i['slot']!=s,'slot used by '+i['name']; assert open(i['caption'],encoding='utf-8').read().strip().splitlines()[0]!=L,'caption already used'
q.append(dict(name=n,master=m.replace('\\','/'),caption=c.replace('\\','/'),thumb=int(t),slot=s,full_until=(at-d.timedelta(minutes=90)).strftime('%Y-%m-%d %H:%M'))); json.dump(q,open(p+'.t','w'),indent=1); os.replace(p+'.t',p); [print(i['slot'],i['name']) for i in q[-8:]]
