"""word times on CPU (wav2vec2 forced alignment) + whisper check; import from the voice-local env"""
import os,re,difflib; os.environ['HF_HOME']=os.environ['TORCH_HOME']='{ROOT}/apps/voice-local/hf'
import torch,torchaudio,numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
torch.set_num_threads(4)
_B=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H; _A=_B.get_model(); _lab={c:i for i,c in enumerate(_B.get_labels())}; _W=None
def align(y,sr,ws):
    x=torch.tensor(librosa.resample(y.astype('float32'),orig_sr=sr,target_sr=16000))[None]
    with torch.inference_mode(): em=torch.log_softmax(_A(x)[0],-1)
    T=[];own=[]
    for i,w in enumerate(ws):
        for c in re.sub(r"[^A-Z']",'',w.upper()): T.append(_lab[c]); own.append(i)
        if i<len(ws)-1: T.append(_lab['|']); own.append(-1)
    al,sc=torchaudio.functional.forced_align(em,torch.tensor([T])); sp=torchaudio.functional.merge_tokens(al[0],sc[0].exp()); r=len(y)/sr/em.shape[1]; o={}
    for s,i in zip(sp,own):
        if i>=0: a,b,c=o.get(i,(1e9,0,[])); o[i]=(min(a,s.start*r),max(b,s.end*r),c+[s.score])
    return [(o[i][0],o[i][1],float(np.mean(o[i][2]))) for i in range(len(ws))]
NUM=dict(zip('1 2 3 4 5 6 7 11'.split(),'one two three four five six seven eleven'.split()))
nz=lambda s:[x for x in (NUM.get(z,z) for z in (re.sub(r'[^a-z0-9]','',q) for q in re.sub(r'\bmr\.?\b','mister',s.lower().replace('-',' ')).split())) if x]
def check(y,sr,t):
    global _W
    if _W is None: _W=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
    h=' '.join(s.text for s in _W.transcribe(librosa.resample(y.astype('float32'),orig_sr=sr,target_sr=16000),beam_size=5)[0]); a,b=nz(t),nz(h)
    return [(' '.join(a[p:q]),' '.join(b[s:e])) for o,p,q,s,e in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_opcodes() if o!='equal' and ''.join(a[p:q])!=''.join(b[s:e])]
