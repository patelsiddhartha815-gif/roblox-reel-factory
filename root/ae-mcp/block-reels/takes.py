"""voice-local env: python takes.py <id>: words a minute of EVERY take (pick one near 170 with pick.txt's clean diffs), then swap.py"""
import soundfile as sf,json,sys,os
Q='{ROOT}/apps/qwen-tts/sam/'; sys.path.insert(0,'{ROOT}/apps/qwen-tts'); from alignlib import align
i=sys.argv[1]; P=json.load(open(Q+i+'/picks.json'))
for k in sorted(P,key=int):
    T=[w[0] for w in P[k]['w']]; o=[]
    for t in range(12):
        f=Q+f'{i}/p{k}_{t}.wav'
        if os.path.exists(f): y,sr=sf.read(f); w=align(y,sr,T); o.append((t,round(len(T)/(w[-1][1]-w[0][0])*60)))
    print(i,k,P[k]['f'][-8:],o,flush=True)
