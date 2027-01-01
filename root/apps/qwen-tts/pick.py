"""voice-local env: pick.py <dir ek|cb> [part/parts]: word check + alignment of every chunk take -> <dir>/<f>.chk.json (resumable)"""
import sys,glob,json; from alignlib import *
d=sys.argv[1]; a,b=map(int,(sys.argv[2] if len(sys.argv)>2 else '0/1').split('/')); C=json.load(open('ek/chunks.json')) if os.path.exists('ek/chunks.json') else {k:v for k,v in re.findall(r"^'(c\d+)':\"(.*?)\"[,}]",open('gen_ek.py',encoding='utf-8').read(),re.M)}
for f in sorted(glob.glob(f'{d}/c??_?.wav'))[a::b]:
    o=f[:-4]+'.chk.json'
    if os.path.exists(o): continue
    y,sr=sf.read(f); t=C[os.path.basename(f)[:3]]; bad=check(y,sr,t)
    try: w=align(y,sr,t.split())
    except Exception as e: print(f,'align failed',e); w=None
    z=librosa.resample(y.astype('float32'),orig_sr=sr,target_sr=16000); f0=librosa.yin(z,fmin=70,fmax=420,sr=16000,frame_length=1024); r=librosa.feature.rms(y=z,frame_length=1024,hop_length=256)[0]; n=min(len(f0),len(r)); p=12*np.log2(f0[:n][r[:n]>r.max()*.12]); med=float(2**(np.median(p)/12))
    json.dump({'bad':bad,'words':w,'sec':len(y)/sr,'pitch':med,'spread':float(np.percentile(p,90)-np.percentile(p,10)),'score':float(np.mean([x[2] for x in w])) if w else 0},open(o,'w')); print(os.path.basename(f),'%.1fs pitch %.0f spread %.1f'%(len(y)/sr,med,np.percentile(p,90)-np.percentile(p,10)),'diffs',bad,flush=True)
