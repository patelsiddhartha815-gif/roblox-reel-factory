"""Voice first: the film's length, cuts and mouths all come from it.
For every line it uses, in this order: your own recording sound/in/01.wav (or .mp3 .m4a), else an online voice through edge-tts, else a hummed placeholder.
Writes sound/speech.wav and work/cuts.json. Lines that did not change are not made again."""
import asyncio,glob,json,os,subprocess as sp,sys,wave,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
import story
S=48000; D=ROOT+'/sound'
def read(p): return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-ar',str(S),'-ac','1','-f','f32le','-']),'<f4').copy()
def voiced(x): i=np.where(abs(x)>max(.0035,.03*abs(x).max()))[0]; return i[0]/S,i[-1]/S
def spread(text,a,b):
    """no word times known: share the voiced stretch out by word length"""
    w=text.split(); n=np.array([len(q)+2 for q in w],float); e=np.r_[0,np.cumsum(n)]/n.sum()*(b-a)+a; return [[q,round(e[i],3),round((e[i+1]-e[i])*.92,3)] for i,q in enumerate(w)]
def hum(text,v):
    out=[np.zeros(int(.1*S))]; words=[]; t=.1; f0=230*2**(v.get('pitch',0)/24)
    for w in text.split():
        d=.10+.045*len(w); x=np.arange(int(d*S))/S; ph=2*np.pi*f0*(x+.02*np.sin(9*x)); out+=[(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.sin(np.pi*x/d)**.6*.2,np.zeros(int(.05*S))]; words.append([w,round(t,3),round(d,3)]); t+=d+.05
    return np.concatenate(out),words
async def online(text,v,path):
    import edge_tts
    for k in range(3):
        try:
            w=[];a=bytearray()
            async for c in edge_tts.Communicate(text,v['voice'],rate=f"{v.get('rate',0):+}%",pitch=f"{v.get('pitch',0):+}Hz",boundary='WordBoundary').stream():
                if c['type']=='audio': a.extend(c['data'])
                if c['type']=='WordBoundary': w.append([c['text'],c['offset']/1e7,c['duration']/1e7])
            assert a and w; open(path,'wb').write(a); return w
        except Exception as e: err=e; await asyncio.sleep(1+k)
    raise err
def line(i,L):
    v=story.CAST.get(L['who'],story.NARRATOR); mine=[p for p in sorted(glob.glob(f'{D}/in/{i:02}.*')) if not p.endswith('.json')]
    if mine:
        x=read(mine[0]); t=f'{D}/in/{i:02}.json'; return x,(json.load(open(t,encoding='utf-8')) if os.path.exists(t) else spread(L['say'],*voiced(x))),'your recording'
    if not v.get('voice'): sys.exit(f'line {i}: sound/in/{i:02}.wav is missing ({BRAND}: our own local voices only, nothing goes online)')
    key=[L['say'],v['voice'],v.get('rate'),v.get('pitch')]; j=f'{D}/tts/{i:02}.json'; m=j[:-4]+'mp3'; os.makedirs(D+'/tts',exist_ok=True)
    if os.path.exists(j):
        c=json.load(open(j,encoding='utf-8'))
        if c['key']==key: return read(m),c['words'],'online voice (kept)'
    try: w=asyncio.run(online(L['say'],v,m)); json.dump(dict(key=key,words=w),open(j,'w',encoding='utf-8')); return read(m),w,'online voice'
    except Exception as e: print('  no online voice:',type(e).__name__,str(e)[:90]); return *hum(L['say'],v),'PLACEHOLDER HUM'
def main():
    cuts=[];audio=[];a=0; os.makedirs(D+'/in',exist_ok=True); os.makedirs(ROOT+'/work',exist_ok=True)
    for i,L in enumerate(story.LINES,1):
        x,w,how=line(i,L); st,en=voiced(x); shift=L.get('lead',.06)-st; w=[[q,round(t+shift,4),round(d,4)] for q,t,d in w]; end=max(en+shift,w[-1][1]+w[-1][2])+L.get('pad',.10); n=max(8,round(end*30)); b=a+n
        y=np.zeros(n*S//30); k=round(shift*S); q=x[max(0,-k):]; k=max(0,k); q=q[:len(y)-k]; y[k:k+len(q)]=q; loud=y[abs(y)>.007]; y*=.112/max(1e-6,np.sqrt(np.mean(loud**2))) if len(loud) else 1; y[-480:]*=np.linspace(1,0,480); audio.append(y)
        cuts.append(dict(i=i,a=a,b=b,who=L['who'],set=L.get('set','porch'),words=w,text=L['say'])); print(f'  shot {i}: frames {a+1}-{b}, {n/30:.2f} s, {how}'); a=b
    y=np.clip(np.concatenate(audio),-1,1); f=wave.open(D+'/speech.wav','w'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(S); f.writeframes((y*32767).astype('<i2').tobytes()); f.close()
    json.dump(cuts,open(ROOT+'/work/cuts.json','w',encoding='utf-8'),indent=1); print(f'  {a} frames, {a/30:.1f} s')
if __name__=='__main__': main()
