"""slowcheck.py <script id> <video> : words heard in the finished video, words a minute, decode errors"""
import os; os.environ["HF_HUB_OFFLINE"]="1"
import sys,subprocess,re,difflib,numpy as np
from faster_whisper import WhisperModel
k,f=sys.argv[1:3]; n=lambda s:re.sub(r"[^a-z0-9]","",s.lower()); r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True); y=np.frombuffer(r.stdout,np.float32).copy()
err=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','null','-'],capture_output=True,text=True).stderr
T=[n(w) for w in open(f'{ROOT}/ae-mcp/story-reels-dec/scripts/{k}.txt',encoding='utf-8').read().split() if n(w)]
W=[z for s in WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4).transcribe(y,word_timestamps=True,beam_size=3)[0] for z in s.words]; w=[n(z.word) for z in W]
m=difflib.SequenceMatcher(a=T,b=w,autojunk=False); print(os.path.basename(f),'decode',err or 'clean','heard %.0f%%'%(100*sum(b.size for b in m.get_matching_blocks())/len(T)),'%.0f wpm'%(len(T)/(len(y)/16000)*60),[(' '.join(T[a:b]),' '.join(w[c:d])) for o,a,b,c,d in m.get_opcodes() if o!='equal'][:8])
