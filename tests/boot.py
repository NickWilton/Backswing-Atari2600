"""Boot the ROM, run N frames, screenshot: tests/boot.py ROM OUT frames..."""
import sys,collections; sys.path[:0]=['tests','tools/emu']
from a26 import *
a=Atari(sys.argv[1]); n=0
for i,f in enumerate(map(int,sys.argv[3:])):
    L=[]
    while n<f: a.run(1); n+=1; L.append(a.lines)
    a.png(f'{sys.argv[2]}{i}.png',4,2); print(f,sorted(collections.Counter(L).items())[:12])
