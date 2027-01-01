"""python tm.py: work/cuts.json + t0.json from Sam's word times (sound/sam.json) and the beats in story.PLAN"""
import json,os,wave,numpy as np
p='sound/sam.json'; T='In this town, everybody does whatever the DJ does.'.split(); W=json.load(open(p)) if os.path.exists(p) else [[w,.10+i*.30,.26] for i,w in enumerate(T)]; assert [w[0] for w in W]==T
DR=round((W[-1][1]+W[-1][2]+.16)*30)/30; os.makedirs('work',exist_ok=True); json.dump(dict(T0=DR),open('work/t0.json','w')); import story; from tmap import B
n1=len(story.SAY[0].split()); E=[W[n1][1]-.06]+[DR+e*B for _,e in story.PLAN[1:]]; C=[];a=0;k=0
for i,(e,L) in enumerate(zip(E,story.LINES),1):
    b=round(e*30); m=len(L['say'].split()); w=[[q[0],round(q[1]-a/30,3),q[2]] for q in W[k:k+m]]; k+=m; C.append(dict(i=i,a=a,b=b,who='Narrator',set=L['set'],words=w,text=L['say'])); a=b
json.dump(C,open('work/cuts.json','w'),indent=1); y=np.random.default_rng(1).normal(0,1500,a*1600).astype('<i2'); f=wave.open('sound/speech.wav','w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(y.tobytes()); f.close(); print(a,'frames',round(a/30,2),'s DR',DR,[c['a'] for c in C])
