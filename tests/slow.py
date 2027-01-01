"""Every blanking interval that ends late, and the code that was running: tests/slow.py ROM specs...
   Samples the program counter once a line through a whole shot (see late.py)."""
import sys,os,collections; sys.path[:0]=['tests','tools/emu']
from late import name,scenario,S
import late
class Line:
    def __init__(s,b): s.b=b; s.prev=[]; s.C=collections.Counter(); s.H=collections.Counter(); s.lim=int(os.environ.get('LIM','3')); s.n=0
    def run(s,n=1):
        b=s.b; L=b.a.lib; zb=S['zBank']
        for _ in range(n):
            last=-1; seq=s.prev; k=0; L.a26_begin()
            while 1:
                ln=L.a26_step_line(); nm=name((L.a26_pc()&0xfff)|0xf000,L.a26_peek_zp(zb)); k+=1
                if nm=='Picture' and seq and seq[-1]!='Picture': s.check(seq,'V'); seq=[]
                seq.append(nm)
                if ln<last: s.check(seq[:-1],'O'); seq=[]; break
                last=ln
                if k>400: break
            L.a26_end(); s.prev=seq; s.n+=1; b.lines.append(last+1)
    def check(s,seq,w):
        t=seq[-16:]
        if len(t)<16: return
        # on time = the last thing we see is FrameStep waiting
        # (VSYNC itself is part of FrameStep and takes three lines)
        k=0
        while k<len(t) and t[-1-k]=='FrameStep': k+=1
        if w=='V' and k>1: return
        if w=='O': s.H[k]+=1
        if w=='O' and k>s.lim: return
        out=[]
        for x in t:
            if out and out[-1][0]==x: out[-1][1]+=1
            else: out.append([x,1])
        s.C[w+' '+' '.join(f'{a}*{c}' if c>1 else a for a,c in out[-5:])]+=1
def one(a):
    rom,spec=a; from bot import Bot
    q=spec.split(':'); b=Bot(rom); l=Line(b); b.run=l.run
    try: scenario(b,int(q[0]),list(map(float,q[1:]))); b.tap('FIRE',2); b.run(60); b.swing(50); b.busy_done()
    except TimeoutError as e: return spec,l.C,l.n,'timeout'
    return spec,l.C,l.n,collections.Counter(x for x in b.lines if x!=262),sorted(l.H.items())
if __name__=='__main__':
    from multiprocessing import get_context
    with get_context('spawn').Pool(8,maxtasksperchild=1) as p: R=p.map(one,[(sys.argv[1],s) for s in sys.argv[2:]],chunksize=1)
    T=collections.Counter()
    for r in R: print(r[0],'frames',r[2],*r[3:]); T.update(r[1])
    for k,c in T.most_common(45): print(c,k)
