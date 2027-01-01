"""31 Dec 2026: load() = the usual Chatterbox on the NVIDIA card, or, when a game / Blender holds the card's memory, only the word model there and the sound model on the CPU (with everything on a full 6 GB card one clip hung for 5 minutes)"""
import torch,subprocess
def load(force=None):
    from chatterbox.tts import ChatterboxTTS
    free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).split()[0])/1024     # torch's own number is wrong on Windows
    low=free<4.2 if force is None else force; print('free VRAM %.1f GB, low memory mode %s'%(free,low),flush=True)
    if not low: return ChatterboxTTS.from_pretrained(device='cuda')
    torch.set_num_threads(8); m=ChatterboxTTS.from_pretrained(device='cpu'); m.t3.to('cuda'); f=m.t3.inference
    def inf(t3_cond,text_tokens,**k): return f(t3_cond=t3_cond.to(device='cuda'),text_tokens=text_tokens.to('cuda'),**k).cpu()
    m.t3.inference=inf; return m
