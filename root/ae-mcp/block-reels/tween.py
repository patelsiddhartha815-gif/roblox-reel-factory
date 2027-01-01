"""tween.py: the picture half way between two pictures of the same shot (optical flow both ways), for 60 frames a second"""
import cv2,numpy as np
def mid(a,b):
    h,w=a.shape[:2]; k=3; ga,gb=[cv2.resize(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY),(w//k,h//k),interpolation=cv2.INTER_AREA) for x in(a,b)]; D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    f=D.calc(ga,gb,None); r=D.calc(gb,ga,None); f=cv2.resize(cv2.GaussianBlur(f,(0,0),1.2),(w,h))*k; r=cv2.resize(cv2.GaussianBlur(r,(0,0),1.2),(w,h))*k; y,x=np.mgrid[0:h,0:w].astype(np.float32)
    A=cv2.remap(a,x-f[...,0]*.5,y-f[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); B=cv2.remap(b,x-r[...,0]*.5,y-r[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    e=np.abs(A-B).max(2); m=(A+B)/2; bad=cv2.GaussianBlur(np.clip((e-42)/40,0,1),(0,0),3)[...,None]; return np.clip(m*(1-bad)+A*bad,0,255).astype(np.uint8)
