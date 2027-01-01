"""Draws one face picture for every frame the scene asked for (runs in normal Python, needs opencv)."""
import json,os,sys,glob; from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
import cv2, faceart as F, story
def one(a):
    n,f,p=a; cv2.setNumThreads(1); d=f'{ROOT}/work/faces/{n}'; cv2.imwrite(f'{d}/{int(f):04}.png',F.draw(F.look(story.CAST[n]),{k:v for k,v in p.items() if k in F.REST})[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]); return 1
def placeholder():
    """Blender needs one picture per character before the scene can be built."""
    for n in story.CAST:
        os.makedirs(f'{ROOT}/work/faces/{n}',exist_ok=True)
        if not os.path.exists(f'{ROOT}/work/faces/{n}/0001.png'): one((n,1,{}))
def main():
    J=[(n,f,p) for g in glob.glob(ROOT+'/work/notes/*.json') for n,d in json.load(open(g,encoding='utf-8')).items() for f,p in d.items()]
    with ProcessPoolExecutor(max(1,min(8,(os.cpu_count() or 2)-1))) as x: print(sum(x.map(one,J,chunksize=8)),'faces drawn')
def chart():
    """every expression of every character on one sheet: work/faces.png"""
    import numpy as np; rows=[]
    for n,c in story.CAST.items():
        ims=[]
        for k,e in F.E.items(): i=cv2.resize(F.draw(F.look(c),e),(480,269),interpolation=cv2.INTER_AREA).copy(); cv2.putText(i,f'{n} {k}',(12,28),cv2.FONT_HERSHEY_SIMPLEX,.7,(90,40,40),2,cv2.LINE_AA); ims.append(i)
        while len(ims)%5: ims.append(np.full_like(ims[0],255))
        rows+=[np.hstack(ims[r:r+5]) for r in range(0,len(ims),5)]
    cv2.imwrite(ROOT+'/work/faces.png',np.vstack(rows)[...,::-1]); print('work/faces.png')
if __name__=='__main__': {'placeholder':placeholder,'draw':main,'chart':chart}[sys.argv[1]]()
