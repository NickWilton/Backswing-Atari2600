"""Silence when nothing happens, and every event makes its sound.  tests/sound.py ROM
   Prints (first frame, length, loudness) of each stretch of sound."""
import sys; sys.path[:0]=['tests','tools/emu']
from multiprocessing import get_context
import numpy as np
def env(b):
    x=np.concatenate(b.a.audio)[::2].astype(float); b.a.audio.clear(); r=31440//60; e=[x[i:i+r].std() for i in range(0,len(x)-r+1,r)]; out=[]; on=None
    for i,v in enumerate(e+[0]):
        if v>60 and on is None: on=i
        if v<=60 and on is not None: out.append((on,i-on,int(max(e[on:i])))); on=None
    return out
def one(a):
    rom,what=a; from bot import Bot; from views import place
    b=Bot(rom,audio=True); spec={'aim':(1,),'drive':(1,),'putt':(9,36,501,2),'splash':(3,0,60,1),'birds':(1,)}[what]
    place(b,*spec); b.until(lambda:b.z('zBusy')==0,500); b.run(30); b.tap('FIRE',2); b.run(50); b.a.audio.clear()
    if what=='aim': b.run(40); r=env(b); b.tap('DOWN',4); b.run(20); return what,'idle',r,'click',env(b)
    if what=='birds': b.run(3600); r=env(b); return what,'in 60 s',len(r),r[:6]
    b.swing({'drive':60,'putt':52,'splash':30}[what]); b.until(lambda:b.z('zBusy')==1 or b.p1('gDone')==1,1500); return what,env(b)
if __name__=='__main__':
    with get_context('spawn').Pool(5,maxtasksperchild=1) as p:
        for r in p.imap(one,[(sys.argv[1],w) for w in ('aim','drive','putt','splash','birds')]): print(*r)
