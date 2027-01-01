"""python sh.py <reel>: sheet of the stills that exist"""
import glob,cv2,numpy as np,sys; d=sys.argv[1]; F=sorted(glob.glob(f'{ROOT}/ae-mcp/block-reels/{d}/work/still/*.png')); I=[cv2.resize(cv2.imread(f),(216,384)) for f in F]
for i,f in zip(I,F): cv2.putText(i,f[-9:-4],(4,16),0,.5,(0,255,255),1)
k=10; I+=[np.zeros_like(I[0])]*(-len(I)%k); cv2.imwrite(f'{ROOT}/ae-mcp/block-reels/{d}/work/prev.jpg',np.vstack([np.hstack(I[a:a+k]) for a in range(0,len(I),k)]),[1,88]); print(len(F))
