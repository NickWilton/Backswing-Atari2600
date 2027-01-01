"""Find the routines that overrun a blanking interval: tests/late.py hole x z"""
import sys,os,bisect,collections; sys.path[:0]=['tests','tools/emu']
from a26 import *; from view import sym
PIC0=32; PIC1=233
S=sym(); z=lambda n:S[n]-0x80
# symbol lookup per bank from the listing
syms={}
bank=0
import re
src={}
for l in open('build/ntsc.lst',errors='ignore'):
    m=re.match(r'-------\s+FILE\s+(\S+)',l)
    if m: cur=m.group(1)
def files():
    import glob
    B={'boot':0,'render':1,'golfer':2,'physics':3,'course':4,'hud':5,'rules':6,'fixed':7,'kernel':7}
    for f in glob.glob('src/*.asm'):
        b=B.get(os.path.basename(f)[:-4])
        if b is None: continue
        for l in open(f):
            m=re.match(r'([A-Za-z]\w+)\b(?!\s*(=|ds\b))',l)
            if m and S.get(m.group(1),0)>=0xf000: syms.setdefault(b,[]).append((S[m.group(1)],m.group(1)))
    for b in syms: syms[b].sort()
files()
def name(pc,b):
    if pc>=0xfa00: b=7
    t=syms.get(b,[]); i=bisect.bisect(t,(pc,'~'))-1
    return t[i][1] if i>=0 else hex(pc)
def sample(a,nlines):
    out=[]
    for _ in range(nlines):
        n=a.lib.a26_step_line(); out.append((n,(a.lib.a26_pc()&0xfff)|0xf000,a.lib.a26_peek_zp(S['zBank'])))
    return out

def scenario(b,hole,pos):
    """title, one view, aim, a full swing and the next view"""
    from views import place
    b.busy_done(); b.booted=1; b.run(150); place(b,hole,*pos); b.until(lambda:b.z('zBusy')==0,500); b.run(20); b.tap('FIRE',2); b.run(70)
    b.tap('LEFT',6); b.tap('UP'); b.run(20); b.tap('DOWN'); b.run(70)
    b.swing(56); b.busy_done(); b.run(30)
class Trace(Exception): pass
def play(a):
    """list of (frame, lines), or the line-by-line trace of frame number `at`"""
    spec,at=a; from bot import Bot
    q=spec.split(':'); b=Bot(sys.argv[1]); run0=b.run
    def run(n=1):
        for _ in range(n):
            if len(b.lines)==at: b.tr=sample(b.a,290); raise Trace
            run0(1)
    b.run=run
    try: scenario(b,int(q[0]),list(map(float,q[1:])))
    except Trace:
        tr=b.tr; e=next(i for i in range(1,len(tr)) if tr[i][0]<tr[i-1][0]); N=[name(pc,bk) for n,pc,bk in tr[:e]]
        pic=next((i for i,x in enumerate(N) if x in('Picture','SkyLoop')),0); out=[]
        for lab,seg in (('vbl',N[:pic]),('ovs',N[PIC1-8:])):
            s=[]
            for x in seg:
                if not s or s[-1][0]!=x: s.append([x,0])
                s[-1][1]+=1
            out.append(lab+' '+' '.join(f'{x}{"*%d"%c if c>1 else ""}' for x,c in s))
        return spec,at,e,pic,out
    except TimeoutError as e: return spec,'timeout',str(e),len(b.lines)
    return spec,[(i,n) for i,n in enumerate(b.lines) if n!=262 and i>3]
if __name__=='__main__':
    from multiprocessing import get_context
    tol=int(os.environ.get('TOL','1'))
    with get_context('spawn').Pool(8,maxtasksperchild=1) as p:
        R=p.map(play,[(s,-1) for s in sys.argv[2:]],chunksize=1); J=[]
        for r in R:
            if r[1]=='timeout': print(r); continue
            print(r[0],collections.Counter(n for _,n in r[1])); J+=[(r[0],i) for i,n in r[1] if abs(n-262)>tol]
        for r in p.map(play,J[:40],chunksize=1): print(*r[:4]); [print('    ',x[-260:]) for x in r[4]] if len(r)>4 else None
