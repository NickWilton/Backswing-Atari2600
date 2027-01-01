"""Lowest stack address used: paint the free end of the stack, play, look at what is left."""
import sys; sys.path[:0]=['tests','tools/emu','course','tools']
from multiprocessing import get_context
import numpy as np
def one(a):
    rom,hn=a; import round as R, bot
    low=[0x100]; ini=bot.Bot.__init__
    def init(s,*k,**w):
        ini(s,*k,**w); lo=s.S['STACKLO']
        s.a.run(5)
        def f(b):
            z=b.a.zp; m=z[lo-0x80:lo-0x80+20]
            for i,v in enumerate(m):
                if v!=0x5A: low[0]=min(low[0],lo+i); break
            # repaint only the part that no live frame can use
            z[lo-0x80:low[0]-0x80]=0x5A
        s.a.zp[lo-0x80:lo-0x80+6]=0x5A; low[0]=0x100
        s.onframe=f
    bot.Bot.__init__=init
    r=R.hole((rom,hn,1,1,None)); return hn,r[2],hex(low[0])
if __name__=='__main__':
    rom=sys.argv[1]
    with get_context('spawn').Pool(8,maxtasksperchild=1) as p: print(p.map(one,[(rom,h) for h in (1,4,7,11,13,16)],chunksize=1))
