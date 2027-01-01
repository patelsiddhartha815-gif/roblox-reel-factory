"""one clock for picture and sound: r = real beats after the drop -> beat of the song that is heard and danced"""
import numpy as np
B=.44444; S0=85.52                      # 135 BPM; song second of the drop (DJ Waley Babu sped up, 2nd half)
END=44.0                                # last hit
def strokes(r):
    """scratch, r 14..18: two slow strokes, then four fast ones -> 0..1 record position"""
    u=np.clip(np.asarray(r,float)-14,0,4); ph=np.where(u<2,u,2+(u-2)*2); return .5-.5*np.cos(2*np.pi*ph)
def tau(r):
    r=np.asarray(r,float); t=np.where(r<8,r,np.where(r<12,8.0,np.where(r<14,r-4,np.where(r<18,10+.62*strokes(r),r)))); return t if t.ndim else float(t)
