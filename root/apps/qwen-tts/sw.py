"""sw.py <id> <paragraph> <take>: use another take of one paragraph (word times are measured again)"""
import sys,json,soundfile as sf; id_,p,t=sys.argv[1:4]; sys.argv=['sam.py','x',id_]
from alignlib import *
L=[l.strip() for l in open(f'{ROOT}/ae-mcp/story-reels-dec/scripts/{id_}.txt',encoding='utf-8') if l.strip()]; k=json.load(open(f'sam/{id_}/picks.json')); T=[a for a,_,_ in k[p]['w']]; f=f'sam/{id_}/p{p}_{t}.wav'; y,sr=sf.read(f); w=align(y,sr,T); k[p]=dict(f=f,w=[[a,x[0],x[1]] for a,x in zip(T,w)]); json.dump(k,open(f'sam/{id_}/picks.json','w')); print('swapped',f,round(60*len(T)/(w[-1][1]-w[0][0])),'wpm')
