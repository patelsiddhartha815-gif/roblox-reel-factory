"""sound/speech.wav + work/cuts.json -> story-reels-dec/assets/gl_vo_{n,sis}.wav and analysis/tl_gl.json (one 'sentence' per shot) for mix_gl.py"""
import json,re,sys,numpy as np,soundfile as sf; R='{ROOT}/ae-mcp/story-reels-dec/'; sys.path.insert(0,'.'); import story; C=json.load(open('work/cuts.json')); y,sr=sf.read('sound/speech.wav'); assert sr==48000
o={'n':np.zeros(len(y)),'sis':np.zeros(len(y))}; S=[]
for c in C:
    a,b=c['a']/30,c['b']/30; k='sis' if story.LINES[c['i']-1].get('girl') else 'n'; o[k][int(a*sr):int(b*sr)]=y[int(a*sr):int(b*sr)]; W=[dict(w=w,s=round(a+t,3),e=round(a+t+d,3)) for w,t,d in c['words']]; S.append(dict(i=c['i']-1,text=c['text'],s=W[0]['s'],e=W[-1]['e'],words=W,pre=.2,shot_s=a,shot_e=b))
[sf.write(R+f'assets/gl_vo_{k}.wav',v,sr,subtype='FLOAT') for k,v in o.items()]; json.dump(dict(dur=C[-1]['b']/30,sentences=S),open(R+'analysis/tl_gl.json','w')); print('dur',C[-1]['b']/30)
