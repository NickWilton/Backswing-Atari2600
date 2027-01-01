"""Which frame types run long? tests/kinds.py ROM frames [skip]"""
import sys,collections; sys.path[:0]=['tests','tools/emu']
from a26 import *; from view import sym
S=sym(); z=lambda n:S[n]-0x80
a=Atari(sys.argv[1]); N=int(sys.argv[2]); K=collections.Counter(); lo=[]
for i in range(N):
    a.run(1); k=(a.lines,int(a.zp[z('zBusy')]),int(a.zp[z('zBank')]))
    K[k]+=1
    if a.lines!=262 and i>150: lo.append((i,)+k+(int(a.zp[z('zPose')]),))
for k,v in sorted(K.items()): print(k,v,end='; ')
print('\n',lo[:40])
