"""python wpm.py <id> ..: words a minute of every picked paragraph (the owner's rule: 165-175, never over 182)"""
import sys,json
for i in sys.argv[1:]:
    P=json.load(open(f'{ROOT}/apps/qwen-tts/sam/{i}/picks.json')); n=d=0
    for k in sorted(P,key=int):
        w=P[k]['w']; m=len(w); s=w[-1][2]-w[0][1]; n+=m; d+=s; print(i,k,P[k]['f'],m,'words',round(s,2),'s',round(m/s*60),'wpm')
    print(i,'all',n,round(d,1),'s',round(n/d*60),'wpm')
