"""voice-local python tm.py: takes cut into the shots (zd = Sam, ze 1 = the clock, ze 2 = Zed) -> cuts.json, voice_n/c/z.npy, speech.wav. Without takes: rough times."""
import json,os,subprocess,wave,numpy as np,story
Q='{ROOT}/apps/qwen-tts/'; SR=48000; TX={k:open(f'{ROOT}/ae-mcp/story-reels-dec/scripts/{k}.txt',encoding='utf-8').read().split() for k in('zd','ze')}; PK={k:json.load(open(Q+f'sam/{k}/picks.json')) if os.path.exists(Q+f'sam/{k}/picks.json') else None for k in TX}; at={'zd':0,'ze':0}; C=[];V=[];a=0
if any(PK.values()): import soundfile as sf
for k,p in enumerate(story.PLAN):
    f,st,v,pad=p[:4]; ld=story.LEAD.get(k,0)
    if not v: n=round(pad*30); C.append(dict(i=k+1,a=a,b=a+n,who=story.LINES[k]['who'],set=st,words=[],text='')); a+=n; continue
    s,m=v; n0=at[s]; at[s]+=m; tx=TX[s][n0:n0+m]; pk=PK[s]; who='c' if (s,n0)==('ze',0) else 'z' if s=='ze' else 'n'
    if pk:
        fl=[(q,i) for q in range(len(pk)) for i in range(len(pk[str(q)]['w']))]; q,i=fl[n0]; e=fl[n0+m-1][1]; y,sr=sf.read(Q+pk[str(q)]['f']); w=pk[str(q)]['w']; lo=max((w[i-1][2]+w[i][1])/2 if i else 0,w[i][1]-.10); hi=min((w[e][2]+w[e+1][1])/2 if e+1<len(w) else len(y)/sr,w[e][2]+.22); z=y[int(lo*sr):int(hi*sr)].copy(); j=int(.006*sr); z[:j]*=np.linspace(0,1,j); z[-j:]*=np.linspace(1,0,j)
        t=max(.84,min(1.0,200/(60*m/(w[e][2]-w[i][1])))) if who=='n' else .80 if who=='c' else .86; pi=dict(n=0,c=-8,z=-3.5)[who]; sf.write('sound/_t.wav',z,sr,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i','sound/_t.wav','-af',f'aresample=48000,rubberband=tempo={t}:pitch={2**(pi/12):.5f}:pitchq=quality:transients=crisp','-c:a','pcm_f32le','sound/_u.wav'],check=True); u=sf.read('sound/_u.wav')[0]; W=[[x,(b-lo)/t+ld,(c-b)/t] for x,b,c in w[i:e+1]]
    else: u=None; W=[[x,.08+ld+j*.33,.28] for j,x in enumerate(tx)]
    V.append((who,a/30+ld,u)); b=a+round((W[-1][1]+W[-1][2]+pad)*30); C.append(dict(i=k+1,a=a,b=b,who=story.LINES[k]['who'],set=st,words=[[x[0],round(x[1],3),round(x[2],3)] for x in W],text=' '.join(x[0] for x in W))); a=b
os.makedirs('work',exist_ok=True); json.dump(C,open('work/cuts.json','w'),indent=1); Y={q:np.zeros(a*1600) for q in 'ncz'}
for q,t,u in V:
    if u is not None: i=int(t*SR); n=min(len(u),len(Y[q])-i); Y[q][i:i+n]+=u[:n]
[np.save(f'sound/voice_{q}.npy',y) for q,y in Y.items()]; y=Y['z']; f=wave.open('sound/speech.wav','w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y*.9,-1,1)*32767+np.random.default_rng(1).normal(0,3,len(y))).astype('<i2').tobytes()); f.close(); print(a,'frames',round(a/30,2),'s',[(c['i'],c['a']) for c in C])
