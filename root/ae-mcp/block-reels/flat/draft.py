"""rough timing before the real voice exists: work/cuts.json + a quiet sound/speech.wav, only for previews"""
import json,os,wave,numpy as np,story
os.makedirs('work',exist_ok=True); os.makedirs('sound',exist_ok=True); C=[];a=0
for i,L in enumerate(story.LINES,1):
    t=.06; w=[]
    for q in L['say'].split(): d=.10+.045*len(q); w.append([q,round(t,3),round(d,3)]); t+=d+.06
    n=max(8,round((t+L['pad'])*30)); C.append(dict(i=i,a=a,b=a+n,who=L['who'],set=L['set'],words=w,text=L['say'])); a+=n
json.dump(C,open('work/cuts.json','w'),indent=1); y=(np.random.default_rng(1).normal(0,2500,a*1600)).astype('<i2'); f=wave.open('sound/speech.wav','w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(48000); f.writeframes(y.tobytes()); f.close(); print(a,'frames',round(a/30,1),'s')
