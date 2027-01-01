"""go.py <wait_render> <reel> ..: waits for that render and for each reel's FULL END, then renders one after another"""
import sys,time,subprocess; w,*R=sys.argv[1:]; B='{ROOT}/ae-mcp/block-reels/'
def L(p):
    try: return open(B+p,encoding='utf-8',errors='replace').read()
    except OSError: return ''
while 'RENDER END' not in L(w+'/work/render.log'): time.sleep(4)
for d in R:
    while 'FULL END' not in L(d+'/work/full.log'): time.sleep(4)
    subprocess.run(['cmd','/c',r'{ROOT}\ae-mcp\block-reels\rn.cmd',d])
