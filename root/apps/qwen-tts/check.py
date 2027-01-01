"""voice-local env: word check + liveliness of samples/*.wav and the old ek voice"""
import os,sys,glob,re,difflib; os.environ['HF_HOME']='{ROOT}/apps/voice-local/hf'
import numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
src=open('{ROOT}/apps/qwen-tts/design.py',encoding='utf-8').read(); T=re.search(r'T="""(.*?)"""',src,re.S)[1]
nz=lambda s:[re.sub(r"[^a-z0-9]",'',x) for x in s.lower().replace('mr.','mister').replace('three','3').replace('four','4').replace('five','5').replace('two','2').replace('one ','1 ').split() if re.sub(r"[^a-z0-9]",'',x)]
W=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:] or sorted(glob.glob('{ROOT}/apps/qwen-tts/samples/?_*_?.wav')):
    y,sr=sf.read(f); y=y if y.ndim==1 else y.mean(1); z=librosa.resample(y,orig_sr=sr,target_sr=16000).astype('float32')
    h=' '.join(s.text for s in W.transcribe(z,beam_size=5)[0]); a,b=nz(T),nz(h); sm=difflib.SequenceMatcher(a=a,b=b,autojunk=False)
    bad=[(' '.join(a[p:q]),' '.join(b[s:e])) for o,p,q,s,e in sm.get_opcodes() if o!='equal']
    f0,v,_=librosa.pyin(z,fmin=60,fmax=420,sr=16000,frame_length=1024); p=12*np.log2(f0[v&~np.isnan(f0)]); r=librosa.feature.rms(y=z,frame_length=800,hop_length=400)[0]; r=20*np.log10(r[r>r.max()*.03])
    print(os.path.basename(f),'%.1fs'%(len(y)/sr),'pitch',round(2**(np.median(p)/12)),'Hz | pitch spread %.1f st (5-95%% %.1f) | loudness spread %.1f dB | words/s %.2f'%(p.std(),np.percentile(p,95)-np.percentile(p,5),r.std(),len(b)/(len(y)/sr)),'| diffs',bad,flush=True)
