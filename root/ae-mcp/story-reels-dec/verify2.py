import os; os.environ.setdefault("HF_HUB_OFFLINE","1")   # 26 Dec: the model lookup online hung for 12 minutes
import subprocess,json,re,difflib,numpy as np,soundfile as sf
from faster_whisper import WhisperModel
DB=lambda x:20*np.log10(x+1e-9); n=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
def rd(f,sr=48000,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac',str(ch),'-ar',str(sr),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch)
def spec(x):
    X=np.abs(np.fft.rfft(x.mean(1)))**2; f=np.fft.rfftfreq(len(x),1/48000); return [round(float(10*np.log10(X[(f>=a)&(f<b)].sum()/X.sum())),1) for a,b in((20,60),(60,120),(120,250),(250,500),(500,2000),(2000,5000),(5000,10000),(10000,20000))]
def lra(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return re.findall(r'I:\s+(-?[\d.]+)',r)[-1],re.findall(r'LRA:\s+([\d.]+)',r)[-1],re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1]
v=rd('ref/sep2/htdemucs/nomus/vocals.wav'); m=rd('ref/music_aligned.wav')*10**(-.6/20); x=rd('ref/sfx_residual.wav'); a=np.abs(v).max(1)>.04; q=min(len(v),len(m),len(x)); a=a[:q]; r=lambda z:DB(np.sqrt((z[:q][a]**2).mean()))
print('REF  I/LRA/TP',lra('ref/ref.wav'),'spec',spec(rd('ref/ref.wav')),'voice-music while speaking %.1f voice-sfx %.1f'%(r(v)-r(m),r(v)-r(x)))
M=WhisperModel('small.en',device='cpu',compute_type='int8')
import sys
for k in sys.argv[1:] or ['rb1','rb2','rb3','mc1','mc2']:
    f=f'renders/{k}_m.mp4'; err=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','null','-'],capture_output=True,text=True).stderr; y=rd(f,16000,1)[:,0].copy()
    w=[(n(z.word),z.start) for s in M.transcribe(y,word_timestamps=True,beam_size=5)[0] for z in s.words]; T=[(n(z['w']),z['s']) for s in json.load(open(f'analysis/tl_{k}.json'))['sentences'] for z in s['words']]
    sm=difflib.SequenceMatcher(a=[t[0] for t in T],b=[z[0] for z in w],autojunk=False); c=sum(b.size for b in sm.get_matching_blocks())
    md=[subprocess.run(['ffmpeg','-v','error','-i',g,'-map','0:v','-c','copy','-f','md5','-'],capture_output=True,text=True).stdout for g in(f,f'renders/{k}_v.mp4')]
    print(k,'decode',err or 'clean','picture identical',md[0]==md[1],lra(f),'spec',spec(rd(f)),'words %.0f%%'%(100*c/len(T)),[(' '.join(t[0] for t in T[p:q_]),' '.join(z[0] for z in w[s:e])) for o,p,q_,s,e in sm.get_opcodes() if o!='equal'])
