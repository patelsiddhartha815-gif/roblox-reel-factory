"""voice-local env: python swap.py <id> <paragraph> <take>: use another take, word times made new"""
import sys,json,soundfile as sf; sys.path.insert(0,'{ROOT}/apps/qwen-tts'); from alignlib import align,check
i,p,t=sys.argv[1:]; Q='{ROOT}/apps/qwen-tts/'; J=Q+f'sam/{i}/picks.json'; P=json.load(open(J)); f=f'sam/{i}/p{p}_{t}.wav'; y,sr=sf.read(Q+f); T=[w[0] for w in P[p]['w']]
w=align(y,sr,T); print(P[p]['f'],P[p]['w'][:2]); print(w[:2]); P[p]={**P[p],'f':f,'w':[[a]+[float(x) for x in b[:len(P[p]['w'][0])-1]] for a,b in zip(T,w)]}; print(P[p]['w'][-2:],check(y,sr,' '.join(T))); json.dump(P,open(J,'w'))
