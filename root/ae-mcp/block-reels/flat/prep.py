"""voice-local env python prep.py [tempo]: Sam's paragraphs + girl takes (story line has girl='folder') -> sound/in/NN.wav + NN.json (word times) for every shot, then lib/voice.py makes speech.wav and cuts.json"""
import sys,json,glob,os,subprocess,numpy as np,soundfile as sf
sys.path[:0]=['.','{ROOT}/apps/qwen-tts']; os.chdir(os.path.dirname(os.path.abspath(__file__))); import story
from alignlib import align,check
T=float(sys.argv[1]) if len(sys.argv)>1 else 1.05; Q='{ROOT}/apps/qwen-tts/'; L=[l.strip() for l in open('{ROOT}/ae-mcp/story-reels-dec/scripts/fp.txt',encoding='utf-8')]
P=json.load(open(Q+'sam/fp/picks.json')); seq=[(p,a) for p in range(len(P)) for a in range(len(P[str(p)]['w']))]; at={}; n=0
for i,l in enumerate(L):
    for j,_ in enumerate(l.split()): at[i,j]=seq[n]; n+=1
assert n==len(seq)
def best(i,t,g):
    r=[]
    for f in sorted(glob.glob(Q+f'sam/{g}/{i}_*.wav')):
        y,sr=sf.read(f); d=check(y,sr,t); w=align(y,sr,t.split()); r.append((len(d),-np.mean([x[2] for x in w]),f,y,sr,w)); print(os.path.basename(f),d,round(-r[-1][1],2),round(len(y)/sr,2))
    r.sort(key=lambda q:q[:2]); print(' ->',os.path.basename(r[0][2])); return r[0][3:]
sis={}; os.makedirs('sound/in',exist_ok=True); prev=None
for k,s in enumerate(story.LINES,1):
    i,a,b=s['src']; ws=L[i].split()[a:b+1]
    if s.get('girl'):
        y,sr,w=best(i,L[i].strip('"'),s['girl']); w=[[q[0],q[1]] for q in w]; st=s.get('st',1.5); prev=None
    else:
        p,x=at[i,a]; s.setdefault('tp',getattr(story,'TP',{}).get(p,1)); e=at[i,b][1]; q=P[str(p)]; y,sr=sf.read(Q+q['f']); W=q['w']; lo=max((W[x-1][2]+W[x][1])/2 if x else 0,W[x][1]-.10); hi=min((W[e][2]+W[e+1][1])/2 if e+1<len(W) else len(y)/sr,W[e][2]+.25); w=[[z[1]-lo,z[2]-lo] for z in W[x:e+1]]; y=y[int(lo*sr):int(hi*sr)]; st=0
    f=int(.006*sr); y=y.copy(); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); sf.write('sound/_t.wav',y,sr,subtype='FLOAT')
    subprocess.run(['ffmpeg','-v','error','-y','-i','sound/_t.wav','-af',f'aresample=48000,rubberband=tempo={T*s.get("tp",1)}:pitch={2**(st/12):.5f}:pitchq=quality:transients=crisp','-c:a','pcm_f32le',f'sound/in/{k:02}.wav'],check=True)
    json.dump([[z.strip('"'),u/T/s.get('tp',1),(v-u)/T/s.get('tp',1)] for z,(u,v) in zip(ws,w)],open(f'sound/in/{k:02}.json','w'))
os.remove('sound/_t.wav'); print('PREP END')
