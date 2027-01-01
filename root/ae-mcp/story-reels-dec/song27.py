"""1 Jan 2027: a mix with its own song instead of TEMPOREX. use(file, tail_from, hit): call before mixd.run.
music(dur,speed,dark): bright = the song from `start`; from reel second `splice` on it is the song's own ending, its last hit lands `gap` s before the end of the reel. dark = the same song slow, soft, with a room behind it."""
import numpy as np, mix2 as X2
SR=48000
def use(file,D,splice=None,last=None,gap=.5,start=0.0,dark_start=0.0,sp=1.0):
    def music(dur,speed,dark):
        s=X2.load(file); n=int(dur*SR)
        def cut(t0,v,m): i=t0*SR+np.arange(m)*v; i=np.clip(i,0,len(s)-1); return np.stack([np.interp(i,np.arange(len(s)),s[:,c]) for c in(0,1)],1)
        if dark:
            y=X2.lp(cut(dark_start,speed,n).astype(np.float32),4200); w=np.zeros_like(y)
            for d,g in((.061,.34),(.113,.27),(.187,.2),(.29,.14),(.43,.09)): k=int(d*SR); w[k:]+=y[:-k][:,::-1]*g
            y=y+X2.lp(w,2400)
        else:
            y=cut(start,sp,n)
            if splice is not None: a=int(splice*SR); t0=last-(D-gap-splice)*sp; z=cut(t0,sp,n-a); f=int(.03*SR); r=np.linspace(0,1,f)[:,None]; z[:f]=z[:f]*r+y[a:a+f]*(1-r); y[a:]=z
        return y/np.sqrt((y[:int(D*SR)]**2).mean())
    X2.music=music
